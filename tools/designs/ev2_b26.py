"""EV2 b26: twenty dishes, real size. Designed in centimetres inside a group of size .01.
Usage: python tools/designs/ev2_b26.py [type ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FOOD = ROOT / "food/props/food"
r3 = lambda v: [round(float(q), 3) for q in v]
sin, cos, rd, pi = math.sin, math.cos, math.radians, math.pi


def E(n, at, size, c, rot=None, blend=0, **k):
    """Ellipsoid of the given full sizes."""
    if rot: k["rotate"] = r3(rot)
    return ball(n, r3(at), r3(size), c, blend=blend, **k)


def C(n, a, b, r, c, round_=.6, blend=0, **k):
    return {"name": n, "brush": "cylinder", "from": r3(a), "to": r3(b), "radius": round(r, 3), "color": c, "round": round_, "blend": blend, **k}


def spl(n, pts, c, blend=0, **k):
    return {"name": n, "points": [r3(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}


def cm(n, shapes, rough=.7, metal=0):
    return L(n, [grp(n + "_cm", shapes, size=.01)], rough, metal)


def plate(R, color="#eeeae2", line="#c9a47a", at=(0, 0, 0)):
    """Shallow plate of radius R; the floor of the well is at y = .6."""
    kids = [grp("plate", [lathe("dish", [0, 0, 0], [[R*.6, 0], [R*.7, .15], [R*.92, .85], [R, 1.45], [R*.99, 1.7]], color),
                          lathe("well", [0, 0, 0], [[R*.68, .6], [R*.76, .68], [R*.955, 1.45], [R*1.02, 2.3]], color, mode="sub")])]
    if line: kids.append(grp("rim_line", [cyl("o", [0, 1.68, 0], R*.995, .22, line), cyl("i", [0, 1.68, 0], R*.952, 1, line, mode="sub")]))
    return grp("plate_all", kids, at=list(at))


def bowl(n, R, H, color, lip=None, th=.55, at=(0, 0, 0), foot=.55):
    """Open round bowl, radius R, height H."""
    kids = [grp("shell", [lathe("outer", [0, 0, 0], [[R*foot, 0], [R*(foot+.2), H*.1], [R*.93, H*.45], [R*.995, H*.8], [R, H]], color),
                          lathe("inner", [0, 0, 0], [[R*foot*.85, th], [R*(foot+.18), th+H*.1], [R*.93-th, H*.5], [R-th, H*.85], [R-th*.8, H+1]], color, mode="sub")])]
    if lip: kids.append(torus("lip", [0, H, 0], R-th*.45, th*.42, lip))
    return grp(n, kids, at=list(at))


def torus(n, at, major, minor, c, axis="y", **k):
    return {"preset": "torus", "name": n, "at": r3(at), "major": round(major, 3), "minor": round(minor, 3), "axis": axis, "color": c, "blend": k.pop("blend", 0), **k}


def tags(is_, aka, mats, sockets=None, setting=("kitchen",), mount="surface", hollow=()):
    lay = {n: {"material": m} for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if sockets: t["sockets"] = sockets
    return t


CAND = "c01"


def write(name, about, tg, layers):
    p = FOOD / name / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{CAND}.json", "w"), indent=1)
    print(name, CAND, "written")


def scatter(rnd, n, rx, rz, mind, tries=4000):
    """n points spread irregularly in an ellipse, not closer than mind."""
    out = []
    for _ in range(tries):
        if len(out) >= n: break
        x, z = rnd.uniform(-rx, rx), rnd.uniform(-rz, rz)
        if (x/rx)**2 + (z/rz)**2 > 1 or any((x-a)**2 + (z-b)**2 < mind*mind for a, b in out): continue
        out.append((x, z))
    return out


# ------------------------------------------------------------------ arepa
def arepa():
    rnd = random.Random(5)
    DOUGH, DOUGH2, TOAST, TOAST2 = "#fbd680", "#f5c568", "#b86c24", "#e29c40"
    R = 6.0
    bottom = lathe("bottom", [0, 0, 0], [[R*.78, 0], [R*.93, .2], [R*.99, .8], [R*.97, 1.4], [R*.86, 1.9], [R*.5, 2.0]], DOUGH2)
    TY = 3.0
    prof = [[R*.80, 0], [R*.95, .2], [R*1.0, .75], [R*.95, 1.4], [R*.80, 1.95], [R*.5, 2.3], [0, 2.38]]
    top = [lathe("top", [0, TY, 0], prof, "#ffdc88")]
    # griddle marks: thin skins of a slightly larger dome, one per blotch
    spots = [(-2.9, -1.6, 2.1, 1.3, 30), (-.6, -3.2, 2.4, 1.1, -8), (2.4, -2.2, 1.8, 1.4, 50), (-3.3, 1.2, 1.3, 1.9, 0), (-.9, -.5, 2.6, 1.6, 20),
             (2.9, .9, 2.0, 1.2, -35), (.7, 2.3, 2.3, 1.3, 12), (-2.0, 3.1, 1.4, 1.0, -30), (3.0, 2.9, 1.1, .8, 40), (.9, -1.5, 1.0, .8, 0), (4.3, -.9, .9, 1.4, 0), (-4.4, -.3, .8, 1.1, 0)]
    for i, (x, z, a, b, ang) in enumerate(spots):
        for k, (f, c, lift) in enumerate([(1.3, TOAST2, .02), (.62, TOAST, .045)]):
            if k and i % 3 == 2: continue
            top.append(grp(f"mark{i}_{k}", [lathe("skin", [0, TY, 0], [[r, y + (lift if r > 0 else lift+.01)] for r, y in prof], c)]
                           + [grp("clip", [E("a", [x, TY+2.3, z], [a*f, 3.2, b*f], c, rot=[0, ang, 0]),
                                           E("b", [x+a*.38*cos(rd(ang*3)), TY+2.3, z+b*.42*sin(rd(ang*3+40))], [b*f*.75, 3.2, a*f*.55], c, rot=[0, ang+50, 0])], mode="intersect")]))
    bread = [bottom, grp("top_bun", top, at=[.1, 0, -.15], rotate=[-2, 0, 3])]
    CH, CH2, CH3 = "#ffe680", "#fff3b4", "#ffd450"
    cheese = [lathe("fill", [0, 2.45, 0], [[R*.83, -.7], [R*.9, 0], [R*.8, .7]], CH)]
    for i in range(46):
        a = i/46*2*pi + rnd.uniform(-.08, .08)
        rr = R*rnd.uniform(.86, .98)
        y = 2.45 + rnd.uniform(-.42, .45)
        d = a + rnd.choice([-1, 1])*rnd.uniform(.5, 1.25)
        l = rnd.uniform(.9, 1.8)
        p0 = (sin(a)*rr - sin(d)*l, y + rnd.uniform(-.2, .3), cos(a)*rr - cos(d)*l)
        p2 = (sin(a)*rr + sin(d)*l, y + rnd.uniform(-.55, .15), cos(a)*rr + cos(d)*l)
        p1 = (sin(a)*(rr+.3), y + .1, cos(a)*(rr+.3))
        cheese.append(spl(f"shred{i}", [(*p0, .2), (*p1, .23), (*p2, .19)], [CH, CH2, CH, CH3][i % 4]))
    write("arepa", "Arepa: two plump griddled corn cakes with brown toasted blotches on top, filled with a ruffle of shredded white-yellow cheese hanging out all round.",
          tags("arepa", ["corn cake", "arepas", "stuffed arepa"], {"Bread": "bread", "Cheese": "cheese"}),
          [cm("Bread", bread, .75), cm("Cheese", cheese, .5)])


# ------------------------------------------------------------------ baked potato
def baked_potato():
    rnd = random.Random(8)
    SKIN, SKIN2, FLESH, FL2 = "#c48e4e", "#94632f", "#ffd870", "#ffe696"
    body = [E("tuber", [0, 3.9, 0], [14.0, 7.8, 9.6], SKIN),
            E("end_a", [-3.2, 3.8, .3], [8.0, 7.4, 8.8], SKIN, blend=1.6),
            E("end_b", [3.4, 4.1, -.2], [7.6, 7.6, 8.6], SKIN, blend=1.6),
            E("split", [0, 8.6, .3], [12.6, 6.0, 6.2], FL2, mode="sub", blend=.5),
            grp("patches", [E("patch", [x, y, z], [a, b, c], "#b07a3c") for x, y, z, a, b, c in [(-4.6, 2.9, 2.9, 3.4, 2.4, 2.6), (2.6, 5.0, 3.6, 3.0, 2.2, 2.2), (4.2, 2.6, -3.0, 3.6, 2.6, 2.4), (-2.6, 4.8, -3.6, 3.2, 2.4, 2.2)]]),
            grp("eyes", [E("eye", [x, y, z], [.7, .35, .45], SKIN2, rot=[30, a, 0]) for x, y, z, a in [(-4.2, 4.6, 4.25, 20), (2.2, 2.2, 4.3, -15), (4.9, 5.0, 3.4, 40), (-1.0, 3.3, -4.65, 0), (-5.6, 2.8, -2.9, 60), (3.8, 3.0, -3.9, -30), (-6.6, 4.6, 1.6, 75), (6.6, 3.4, 1.0, 80)]], mode="sub")]
    flesh = [E("flesh", [0, 5.5, .2], [12.0, 3.2, 6.6], FLESH), E("lip_a", [-2.0, 6.3, 2.5], [5.0, 1.7, 2.1], FL2, rot=[20, -8, 0], blend=.5), E("lip_b", [1.5, 6.4, -2.3], [6.0, 1.7, 2.0], FL2, rot=[-20, 6, 0], blend=.5), E("lip_c", [3.8, 6.0, 2.3], [3.6, 1.6, 1.8], FLESH, rot=[20, 12, 0], blend=.5)]
    for i, (x, z, d) in enumerate([(-4.3, .5, 2.0), (-2.6, -1.3, 2.2), (-.6, 1.4, 2.3), (1.6, -1.5, 2.1), (3.2, 1.0, 2.2), (4.3, -.5, 1.8)]):
        flesh.append(E(f"fluff{i}", [x, 6.6, z], [d, 1.5, d*.85], FL2 if i % 2 else FLESH, rot=[rnd.uniform(-20, 20), rnd.uniform(0, 180), 0], blend=.45))
    W = "#f7f4ea"
    cream = [E("mound", [-.1, 7.35, -.1], [6.6, 2.3, 4.5], W),
             E("swirl", [-.9, 8.2, .1], [3.8, 1.6, 2.8], W, blend=.6),
             E("top", [.7, 8.35, -.3], [2.6, 1.3, 2.0], W, blend=.6),
             spl("drip", [(.8, 7.6, 1.5, .85), (1.4, 6.9, 3.0, .6), (1.7, 5.9, 4.25, .42), (1.75, 4.8, 4.62, .52)], W, blend=.5),
             spl("drip2", [(-1.6, 7.6, -1.5, .7), (-2.2, 6.8, -3.0, .5), (-2.4, 5.9, -4.1, .48)], W, blend=.5)]
    cheese = []
    CH = ["#f7b32b", "#f9c440", "#ee9f1e"]
    for i, (x, z, a) in enumerate([(-4.6, 1.0, 30), (-4.2, -1.0, -50), (-3.4, 2.0, 75), (-2.9, -2.1, 10), (-3.6, .2, -10), (-1.6, 2.5, -30), (-.8, -2.6, 55), (.9, 2.5, 80), (1.9, -2.3, -65), (3.2, 2.0, 15), (3.6, -1.6, 40),
                                    (4.3, .7, -40), (4.6, -.7, 70), (2.8, .2, -80), (-2.4, 1.2, 50), (2.2, 1.6, -20), (-1.6, -1.6, -75), (-5.2, .1, 85), (5.0, .1, 5), (.2, 2.9, 25)]):
        y = 7.25 + (1.0 if abs(x) < 2.5 and abs(z) < 1.7 else .35 if abs(x) < 3.6 else 0) + rnd.uniform(-.15, .2)
        dx, dz = cos(rd(a))*1.15, sin(rd(a))*1.15
        cheese.append(spl(f"shred{i}", [(x-dx, y-rnd.uniform(0, .35), z-dz, .2), (x, y+.35, z, .23), (x+dx, y-rnd.uniform(-.25, .5), z+dz, .18)], CH[i % 3]))
    herbs = []
    for i, (x, z) in enumerate(scatter(rnd, 22, 2.7, 1.8, .62)):
        ux, uz = x - .1, z
        y = 7.35 + 1.15*math.sqrt(max(0, 1 - (ux/3.3)**2 - (uz/2.25)**2))
        if ((x+.9)/1.9)**2 + ((z-.1)/1.4)**2 < 1: y = max(y, 8.2 + .8*math.sqrt(1 - ((x+.9)/1.9)**2 - ((z-.1)/1.4)**2))
        if ((x-.7)/1.3)**2 + ((z+.3)/1.0)**2 < 1: y = max(y, 8.35 + .65*math.sqrt(1 - ((x-.7)/1.3)**2 - ((z+.3)/1.0)**2))
        herbs.append(C(f"chive{i}", [x-.22, y+.08, z], [x+.22, y+.12+rnd.uniform(-.08, .08), z+rnd.uniform(-.25, .25)], .2, ["#4f8a24", "#6ca52f", "#3f7a1f"][i % 3], .3))
    write("baked_potato", "Baked potato split along the top: russet skin with a few eyes, fluffy yellow flesh, a soft dollop of sour cream running down the sides, cheese shreds and chopped chives.",
          tags("baked_potato", ["jacket potato", "potato", "loaded potato", "spud"], {"Vegetable": "vegetable", "Cream": "cheese", "Cheese": "cheese", "Herb": "herb"}),
          [cm("Vegetable", [grp("potato", body), grp("inside", flesh)], .8), cm("Cream", cream, .35), cm("Cheese", cheese, .5), cm("Herb", herbs, .7)])


# ------------------------------------------------------------------ boiled egg
def boiled_egg():
    WH, YK, YK2 = "#fbf8ee", "#f7b223", "#e89312"
    R = 7.0
    dish = bowl("dish", R, 2.0, "#edeae3", "#dcd5c8", th=.5)
    def half(n, at, rot):
        # cut face is the x y plane at z = 0, facing +z; the egg lies behind it
        white = grp("white", [E("egg", [0, 0, 0], [5.3, 7.0, 4.8], WH), E("broad", [0, -.7, 0], [5.4, 5.4, 4.9], WH, blend=1.2),
                              box("cut", [0, 0, 5], [9, 10, 10], "#fffdf4", mode="sub", round=0),
                              E("cup", [0, -.55, 0], [3.35, 3.5, 2.0], YK, mode="sub")])
        yolk = grp("yolk", [E("y", [0, -.55, -.22], [3.45, 3.6, 1.1], YK), E("dimple", [.25, -.3, .46], [.8, 1.2, .4], YK2, rot=[0, 0, 25], mode="sub", blend=.3),
                            E("heart", [.1, -.5, -.02], [2.0, 2.2, .55], "#f6a81a")])
        return grp(n, [white, yolk], at=at, rotate=rot)
    eggs = [half("left", [-2.5, 3.9, -1.4], [-30, 20, 9]), half("right", [2.5, 3.2, 1.3], [-50, -16, -16])]
    write("boiled_egg", "Hard-boiled egg cut in half: two glossy white halves with orange-yellow yolks leaning in a small cream bowl.",
          tags("boiled_egg", ["hard-boiled egg", "egg", "halved egg"], {"Ceramic": "ceramic", "Food": "food"}),
          [cm("Ceramic", [dish], .3), cm("Food", eggs, .45)])


# ------------------------------------------------------------------ churros
def churros():
    rnd = random.Random(4)
    DO, DO2, DO3 = "#f79a38", "#ee8a2e", "#ffb250"
    def stick(n, a, b, c, r=1.7):
        v = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(q*q for q in v)); u = [q/l for q in v]
        rx, rz = math.degrees(math.asin(max(-1, min(1, u[2])))), math.degrees(math.atan2(-u[0], u[1]))
        kids = [cyl("core", [0, 0, 0], r*.86, l, c, round=.5)]
        ridge = cyl("ridge", [r*.78, 0, 0], r*.29, l-.15, DO3, round=1, repeat=rad(8, r*.0 + 0), blend=.12)
        ridge.pop("repeat"); ridge["at"] = [0, 0, 0]
        kids.append(grp("ridges", [cyl("rib", [0, 0, 0], r*.28, l-.2, DO3, round=1)], repeat=rad(8, r*.8), blend=.12))
        return grp(n, kids, at=r3([(p+q)/2 for p, q in zip(a, b)]), rotate=r3([rx, 0, rz]))
    bread = [stick("back", [-10.0, 2.3, .8], [7.4, 3.4, -6.0], DO2),
             stick("front", [-4.4, 2.3, 6.8], [2.6, 7.0, -7.2], DO)]
    bread.append(stick("third", [-9.6, 2.2, -3.2], [3.0, 2.2, -8.0], DO, 1.55))
    pot_at = [5.2, .6, 2.6]
    ramekin = [grp("ramekin", [lathe("outer", [0, 0, 0], [[3.0, 0], [3.3, .3], [3.75, 3.4], [3.8, 3.8]], "#f4f1ea"),
                               lathe("inner", [0, 0, 0], [[2.6, .55], [3.25, 3.4], [3.3, 5]], "#f4f1ea", mode="sub"),
                               grp("flutes", [C("flute", [0, .35, 0], [0, 3.1, 0], .22, "#e2ded4")], repeat=rad(24, 3.55), mode="sub")], at=pot_at)]
    ramekin.append(torus("lip", [pot_at[0], pot_at[1]+3.8, pot_at[2]], 3.55, .28, "#f4f1ea"))
    choc = [grp("sauce", [cyl("body", [0, 1.8, 0], 2.95, 2.6, "#4a2112", round=.1), torus("swirl", [.2, 3.15, .1], 1.5, .22, "#5e2c18", blend=.3),
                          E("peak", [-.2, 3.05, -.1], [1.3, .55, 1.0], "#6b341c", blend=.3)], at=pot_at)]
    write("churros", "Churros: three ridged golden fried sticks crossed on a speckled cream plate beside a fluted white ramekin of thick chocolate dip.",
          tags("churros", ["churro", "churros with chocolate", "spanish doughnut"], {"Ceramic": "ceramic", "Bread": "dough", "Chocolate": "chocolate"}),
          [cm("Ceramic", [plate(12.5, "#ece3d6", "#c59a72")] + ramekin, .3), cm("Bread", bread, .65), cm("Chocolate", choc, .25)])


# ------------------------------------------------------------------ curry
def curry():
    rnd = random.Random(12)
    R = 12.0
    dish = bowl("dish", R, 5.0, "#e8e2d6", "#c49a70", th=.65, foot=.58)
    SA, SA2 = "#f59a14", "#ffb026"
    # thick sauce fills the left of the bowl, rice heaped on the right
    sauce = [lathe("sauce", [0, 0, 0], [[R*.55, .6], [R*.73, 1.2], [R*.9-.5, 2.7], [R*.95-.5, 3.25]], SA),
             E("eddy", [-4.5, 3.1, 1.5], [6.5, .8, 5.0], SA2, blend=.5), E("eddy2", [-2.5, 3.05, -4.5], [5.0, .7, 4.0], SA2, blend=.5),
             E("dark", [-6.0, 3.05, -2.5], [3.4, .65, 4.0], "#c46a0c", blend=.5)]
    chunks = []
    MEAT = ["#e09a2a", "#cf821c", "#eaa936"]
    for i, (x, z, a) in enumerate([(-5.8, 2.6, 20), (-2.9, 4.6, -35), (-.6, 6.6, 10), (-4.6, -.6, 60), (-1.9, 1.6, -5), (-7.5, -.3, 30), (.8, 4.0, 45), (-2.6, 7.2, 70)]):
        chunks.append(box(f"chunk{i}", [x, 3.55, z], [3.5, 2.6, 2.8], MEAT[i % 3], round=.75, rotate=[rnd.randint(-15, 15), a, rnd.randint(-15, 15)]))
    veg = []
    for i, (x, z) in enumerate([(-6.4, -3.9), (-3.0, -3.0), (-7.0, 1.9), (-3.9, 2.4), (-.9, 4.5), (-4.6, -5.8)]):
        veg.append(box(f"carrot{i}", [x, 3.55, z], [1.5, 1.2, 1.4], "#e2580f", round=.55, rotate=[rnd.randint(-20, 20), rnd.randint(0, 90), rnd.randint(-20, 20)]))
    for i, (x, z) in enumerate([(-4.9, 4.6), (-5.6, .6), (-1.8, -1.6), (-1.6, 8.0), (-3.3, .2), (-7.6, -2.4), (-3.8, -4.6)]):
        veg.append(E(f"pea{i}", [x, 3.55, z], [1.0, .9, 1.0], ["#7a9a20", "#8aa826"][i % 2]))
    RI, RI2 = "#fffdf4", "#f2ecdc"
    rice = [E("heap", [4.4, 3.2, -1.6], [11.0, 7.8, 13.6], RI), E("heap2", [2.9, 3.3, -5.0], [8.0, 6.6, 8.0], RI, blend=1.5), E("heap3", [5.8, 3.1, 2.6], [8.0, 6.4, 8.0], RI, blend=1.5),
            lathe("inside_bowl", [0, 0, 0], [[R*.56, .6], [R*.75, 1.3], [R-1.0, 3.3], [R-.75, 4.6], [R*.6, 11]], RI, mode="intersect")]
    grains = []
    k = 0
    def top_y(x, z):
        best = None
        for cx, cy, cz, sx, sy, sz in [(4.4, 3.2, -1.6, 11.0, 7.8, 13.6), (2.9, 3.3, -5.0, 8.0, 6.6, 8.0), (5.8, 3.1, 2.6, 8.0, 6.4, 8.0)]:
            q = 1 - ((x-cx)/(sx/2))**2 - ((z-cz)/(sz/2))**2
            if q > 0:
                y = cy + sy/2*math.sqrt(q); best = y if best is None else max(best, y)
        return best
    for gx in range(-1, 14):
        for gz in range(-17, 14):
            x, z = gx*.95 + rnd.uniform(-.3, .3), gz*.95 + rnd.uniform(-.3, .3)
            y = top_y(x, z)
            if y is None or y < 3.6 or x*x + z*z > (R-1.3)**2: continue
            k += 1
            grains.append(E(f"grain{k}", [x, y-.05, z], [1.25, .72, .66], RI if k % 4 else RI2, rot=[rnd.randint(-30, 30), rnd.randint(0, 180), rnd.randint(-30, 30)]))
    leaf = []
    ly = 7.05
    for i, a in enumerate((-70, 0, 70, 140, 215)):
        leaf.append(E(f"leaf{i}", [3.6 + sin(rd(a))*.9, ly, -1.8 + cos(rd(a))*.9], [1.2, .42, 1.9], ["#3f8a22", "#57a02c"][i % 2], rot=[-8, a, 0]))
        leaf += [E(f"lobe{i}{s}", [3.6 + sin(rd(a+s*22))*1.35, ly-.02, -1.8 + cos(rd(a+s*22))*1.35], [.55, .34, .9], "#4c9526", rot=[-8, a+s*30, 0]) for s in (-1, 1)]
    leaf.append(E("knot", [3.6, ly-.15, -1.8], [1.0, .6, 1.0], "#3f8a22"))
    write("curry", "Curry with rice in a wide cream bowl: thick golden sauce with soft chunks of chicken, carrot and peas beside a fluffy heap of white rice with a sprig of parsley.",
          tags("curry", ["curry with rice", "curry rice", "chicken curry"], {"Ceramic": "ceramic", "Food": "food", "Rice": "rice", "Herb": "herb"}),
          [cm("Ceramic", [dish], .3), cm("Food", [grp("sauce", sauce), grp("pieces", chunks + veg)], .35), cm("Rice", [grp("mound", rice), grp("grains", grains)], .8), cm("Herb", leaf, .6)])


# ------------------------------------------------------------------ dumplings
def dumplings():
    R, H = 11.0, 6.2
    WOOD, WOOD2, WOOD3, SLAT = "#ffd497", "#eab672", "#ffdfae", "#edc284"
    ring = lambda n, ro, ri, y0, y1, c, e=.25: grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=e), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+2, c, mode="sub")])
    steamer = [ring("base", R, R-.8, 0, 3.2, WOOD), ring("upper", R, R-.8, 3.05, H, WOOD),
               ring("band_mid", R+.18, R-.3, 2.75, 3.5, WOOD3), ring("band_top", R+.18, R-.6, H-.9, H, WOOD3),
               ring("band_foot", R+.15, R-.3, 0, .7, WOOD2),
               cyl("floor", [0, 2.4, 0], R-.5, .8, SLAT),
               box("slat", [0, 2.8, 0], [.22, .3, 2*R], WOOD2, mode="sub", repeat=lin(9, 1, 1, 2.1, 0, 0)),
               grp("pins", [E("pin", [x, y, math.sqrt((R+.2)**2 - x*x)], [.55, .55, .5], "#8a5a2a") for x, y in [(5.4, 3.1), (6.6, 1.6)]])]
    DU, DU2 = "#fff5dc", "#f2dfb8"
    buns = []
    for i, (x, z, a) in enumerate([(-.3, -5.0, 0), (-5.2, .2, 25), (5.2, -.3, -20), (.2, 4.9, 10)]):
        kids = [E("body", [0, 2.0, 0], [8.0, 4.6, 8.0], DU), E("shoulder", [0, 3.2, 0], [5.6, 3.8, 5.6], DU, blend=1.2),
                lathe("peak", [0, 4.6, 0], [[2.0, -.6], [1.1, .5], [.62, 1.3], [.75, 1.75], [.45, 2.0]], DU, blend=.7),
                grp("pleats", [spl("g", [(.55, 6.4, .1, .17), (1.75, 5.2, .6, .26), (3.15, 3.9, 1.15, .14)], DU2, mode="sub", blend=.35)], repeat=rad(11, 0)),
                cyl("pucker", [0, 6.75, 0], .34, .9, DU2, mode="sub", round=1, blend=.2),
                box("foot", [0, -3, 0], [12, 6.6, 12], DU, mode="sub")]
        kids[3] = grp("pleats", [grp("one", [spl("g", [(.6, 6.35, 0, .17), (1.85, 5.15, .45, .27), (3.2, 3.8, 1.0, .12)], DU2)], rotate=[0, k*36 + 7, 0]) for k in range(10)], mode="sub", blend=.3)
        buns.append(grp(f"bun{i}", [grp("b", kids, size=1.1)], at=[x, 2.55, z], rotate=[0, a, 0]))
    write("dumplings", "Four pleated steamed dumplings, gathered to a twisted tip, in a round two-tier bamboo steamer basket.",
          tags("dumplings", ["gyoza", "baozi", "soup dumplings", "dim sum"], {"Bamboo": "bamboo", "Bread": "dough"}),
          [cm("Bamboo", steamer, .65), cm("Bread", buns, .5)])


# ------------------------------------------------------------------ empanada
def empanada():
    rnd = random.Random(2)
    DO, DO2, BR, BR2 = "#ffbc52", "#ffd375", "#db872c", "#efa33e"
    body = [E("dome", [0, .9, -1.6], [15.0, 6.2, 13.0], DO),
            E("belly", [0, 1.5, -.6], [11.0, 5.4, 7.6], DO2, blend=1.5),
            E("brim", [0, .75, -.9], [15.6, 1.7, 13.2], DO, blend=.5),
            E("fold", [0, .5, 3.0], [22.0, 16.0, 19.0], DO, mode="intersect", blend=1.2),
            box("floor", [0, -3, 0], [24, 6, 24], DO, mode="sub")]
    crimp = []
    n = 19
    for i in range(n):
        t = rd(-102 + 204*i/(n-1))
        x, z = 7.55*sin(t), -.9 + 6.45*cos(t)
        tang = math.degrees(math.atan2(-(-6.45*sin(t)), 7.55*cos(t)))
        crimp.append(E(f"crimp{i}", [x, .85, z], [2.1, 1.6, 1.15], BR2 if i % 2 else DO, rot=[0, tang+38, 0], blend=.4))
    for i, (x, y, z, a, b, c) in enumerate([(-2.6, 3.8, -.4, 3.6, 1.1, 2.6), (1.4, 4.0, -1.6, 4.4, .9, 2.8), (3.6, 3.0, 1.2, 2.6, 1.1, 2.2), (-4.4, 2.6, 1.0, 2.2, .9, 1.8), (.2, 3.5, 2.0, 1.6, .8, 1.2)]):
        body.insert(3, E(f"brown{i}", [x, y, z], [a, b, c], BR2 if i % 2 else BR, rot=[0, i*40, 0], blend=.5))
    for i, (x, y, z) in enumerate([(-1.2, 4.35, .6), (2.4, 4.0, .0), (-3.4, 3.4, -2.0)]):
        body.insert(8, E(f"blister{i}", [x, y, z], [1.5, .6, 1.3], BR, blend=.45))
    write("empanada", "Empanada: a golden half-moon pastry, puffed and browned on top, sealed along the curved side with a twisted rope crimp.",
          tags("empanada", ["pasty", "turnover", "meat pie"], {"Bread": "bread"}),
          [cm("Bread", [grp("pastry", body), grp("crimp", crimp)], .55)])


# ------------------------------------------------------------------ enchiladas
def enchiladas():
    rnd = random.Random(6)
    TO, TO2, SAU, SAU2, MEAT, MEAT2 = "#f7cd72", "#e6a848", "#c8401a", "#de5a20", "#a5541c", "#c0702a"
    tort, sauce, meat, cream, herb = [], [], [], [], []
    yaw = 76
    for i, (cx, cz) in enumerate([(-3.6, -.8), (3.4, .8)]):
        L_ = 17.0
        roll = grp(f"roll{i}", [cyl("roll", [0, 0, 0], 2.9, L_, TO, axis="x", round=.25), E("sag", [0, -.5, 0], [L_-1, 5.0, 6.4], TO, blend=.8),
                                cyl("mouth_a", [-L_/2, 0, 0], 2.25, 3.0, TO2, axis="x", mode="sub", round=.2), cyl("mouth_b", [L_/2, 0, 0], 2.25, 3.0, TO2, axis="x", mode="sub", round=.2),
                                grp("flap", [box("seam", [0, 2.3, 2.0], [L_+1, .22, .5], TO2, rotate=[40, 0, 0])], mode="sub")])
        coat = grp(f"coat{i}", [grp("skin", [cyl("o", [0, 0, 0], 3.12, L_-3.4, SAU, axis="x", round=.25), E("s2", [0, -.4, 0], [L_-4, 5.6, 6.8], SAU, blend=.8)]),
                                grp("keep", [box("top", [0, 3.4, 0], [L_-4.6, 5.6, 8], SAU), E("t1", [-L_/2+3, 1.2, 1.4], [3.6, 3.6, 5], SAU), E("t2", [L_/2-3, 1.6, -1.0], [3.4, 3.4, 5.5], SAU),
                                             E("t3", [.8, .2, 2.4], [3.2, 3.8, 4], SAU)], mode="intersect"),
                                E("patch_a", [-2.4, 3.0, .9], [4.0, .5, 2.4], SAU2), E("patch_b", [3.0, 3.0, -.8], [3.4, .5, 2.6], "#e8781e")])
        fill = []
        for sx in (-1, 1):
            fill.append(cyl(f"plug{sx}", [sx*(L_/2-1.7), 0, 0], 2.3, 1.4, MEAT, axis="x", round=.4))
            for k in range(11):
                a, r = k*2.4, .55 + 1.45*((k % 5)/4)
                fill.append(E(f"crumb{sx}{k}", [sx*(L_/2 - .8 + rnd.uniform(-.2, .5)), sin(a)*r, cos(a)*r], [1.2, 1.1, 1.2], MEAT2 if k % 2 else MEAT, rot=[k*31, k*17, 0]))
        zig = []
        pts = []
        for k in range(9):
            x = -5.6 + k*1.4
            z = 2.35 if k % 2 else -2.35
            pts.append((x + (.5 if k % 2 else -.1), 3.15 - .85*(abs(z)/2.6)**2 - .05, z*.93, .32))
            if k < 8: pts.append((x + .9, 3.22, 0, .36))
        for k in range(len(pts)-1):
            zig.append(C(f"cream{k}", pts[k][:3], pts[k+1][:3], .34, "#fbf6e8", 1))
        greens = [E(f"leaf{k}", [x, 3.35 + .25*(k % 2), z], [.9, .4, .6], ["#4f9428", "#6cae34"][k % 2], rot=[0, rnd.randint(0, 180), rnd.randint(-15, 15)]) for k, (x, z) in
                  enumerate(scatter(rnd, 9, 3.6, 1.4, .8))]
        for dst, k in ((tort, roll), (sauce, coat), (meat, grp(f"fill{i}", fill)), (cream, grp(f"zig{i}", zig)), (herb, grp(f"greens{i}", greens))):
            dst.append(grp(f"place{i}", [k], at=[cx, 3.55, cz], rotate=[0, yaw, 0]))
    for i, (x, z, a, b) in enumerate([(8.6, 3.6, 3.4, 2.8), (9.4, .2, 2.4, 2.2), (-.2, 0, 4.0, 14.0), (7.4, 6.6, 2.0, 1.8)]):
        sauce.append(E(f"puddle{i}", [x, .68, z], [a, .55, b], SAU, rot=[0, yaw-90 if b > 10 else 20, 0]))
    write("enchiladas", "Two rolled enchiladas on a plate, open ends full of spiced minced meat, covered in red sauce with zigzags of white crema and chopped coriander.",
          tags("enchiladas", ["enchilada", "mexican rolls", "tortilla rolls"], {"Ceramic": "ceramic", "Bread": "bread", "Food": "food", "Meat": "meat", "Cream": "cheese", "Herb": "herb"}),
          [cm("Ceramic", [plate(14.0, "#e8e2d8", "#c89464")], .3), cm("Bread", tort, .7), cm("Food", sauce, .35), cm("Meat", meat, .8), cm("Cream", cream, .35), cm("Herb", herb, .7)])


# ------------------------------------------------------------------ falafel
def falafel():
    rnd = random.Random(9)
    BR = ["#c87a2a", "#b86c22", "#d88c34", "#d08228"]
    balls, herbs = [], []
    for i, (x, y, z, d) in enumerate([(-6.6, 3.2, .2, 6.2), (-1.6, 3.3, -5.2, 5.9), (-.9, 3.3, 4.6, 6.3), (-2.6, 7.5, -.4, 6.4)]):
        kids = [E("ball", [0, 0, 0], [d, d*.9, d], BR[i % 3])]
        for k in range(34):
            yy = 1 - 2*(k+.5)/34; rr = math.sqrt(1 - yy*yy); a = k*2.39996 + i
            s = rnd.uniform(.8, 1.3)
            kids.append(E(f"lump{k}", [cos(a)*rr*d*.45, yy*d*.40, sin(a)*rr*d*.45], [s, s*.85, s], BR[rnd.randrange(4)], rot=[rnd.randint(0, 90), rnd.randint(0, 90), 0], blend=.3))
        balls.append(grp(f"falafel{i}", kids, at=[x, y, z]))
    for i, (x, y, z) in enumerate([(-2.6, 10.45, -.4), (-.9, 6.25, 4.6)]):
        for k, (dx, dz) in enumerate(scatter(rnd, 9 if i == 0 else 5, 1.5, 1.3, .6)):
            herbs.append(C(f"sprig{i}_{k}", [x+dx-.4, y-.15*(dx*dx+dz*dz)*.6, z+dz], [x+dx+.4, y+.05-.15*(dx*dx+dz*dz)*.6, z+dz+rnd.uniform(-.5, .5)], .2, ["#8aac2a", "#a8bc34", "#6c9424"][k % 3], .6))
    at = [6.0, .6, 1.4]
    cup = [bowl("cup", 4.3, 3.6, "#f0ede6", "#e2dccf", th=.45, at=at, foot=.72)]
    dip = [grp("tahini", [cyl("body", [0, 1.75, 0], 3.55, 2.5, "#f4e6c0", round=.1), E("swirl", [.4, 3.0, -.3], [4.2, .5, 3.4], "#fbf0d2", blend=.3)], at=at)]
    for k, (dx, dz) in enumerate([(0, 0), (.7, .4), (-.5, .7), (.2, -.8), (1.1, -.3)]):
        herbs.append(E(f"fleck{k}", [at[0]+dx, at[1]+3.2, at[2]+dz], [.7, .3, .45], "#5c8c22", rot=[0, k*50, 0]))
    write("falafel", "Four crisp brown falafel balls heaped on a plate with chopped herbs, beside a small bowl of creamy tahini sauce.",
          tags("falafel", ["falafel balls", "chickpea balls", "felafel"], {"Ceramic": "ceramic", "Food": "food", "Food_tahini": "food", "Herb": "herb"}),
          [cm("Ceramic", [plate(12.5, "#eae6de", "#cbb08c")] + cup, .3), cm("Food", balls, .85), cm("Food_tahini", dip, .35), cm("Herb", herbs, .7)])


# ------------------------------------------------------------------ fish and chips
def fish_and_chips():
    rnd = random.Random(11)
    BAT = ["#e99a2a", "#f4b040", "#d8861e"]
    CH = ["#fbc84c", "#f3b73a", "#ffd565"]
    paper = [grp("sheet", [box("mid", [0, 1.0, 0], [23, .28, 22], "#f4f1ea", round=.2),
                           box("flap_back", [0, 1.95, -12.6], [23, .25, 4.6], "#fbf9f3", rotate=[24, 0, 0]),
                           box("flap_front", [0, 1.7, 12.5], [23, .25, 4.2], "#fbf9f3", rotate=[-20, 0, 0]),
                           box("flap_r", [13.2, 1.8, 0], [4.4, .25, 22], "#fbf9f3", rotate=[0, 0, 22])], at=[0, .12, 0], rotate=[0, 9, 0])]
    paper = [grp("sheet", [box("mid", [0, 1.05, 0], [21, .3, 20], "#f4f1ea"),
                           box("flap_back", [0, 1.9, -12.0], [21, .3, 4.6], "#fbf9f3", rotate=[22, 0, 0]),
                           box("flap_front", [0, 1.9, 12.0], [21, .3, 4.6], "#fbf9f3", rotate=[-22, 0, 0])], rotate=[0, 28, 0])]
    paper.append(box("rest", [0, .75, 0], [16, .4, 15], "#f4f1ea", rotate=[0, 28, 0]))
    chips = []
    def chip(x, y, z, l, yaw, tilt=0, c=0):
        chips.append(box(f"chip{len(chips)}", [x, y, z], [l, 1.8, 1.85], CH[c % 3], round=.45, rotate=[0, yaw, tilt]))
    for i, (x, z, l, yaw) in enumerate([(-7.6, -3.2, 11, 62), (-5.6, -6.4, 10, 20), (-1.6, -8.0, 11, -8), (-9.0, 1.6, 9, 38), (-3.4, -4.8, 12, 48), (3.4, -8.0, 9, 14), (-7.0, 5.6, 8, 12), (-1.0, -6.0, 10, 70), (2.6, 7.6, 10, -35), (8.6, 2.4, 8, 55)]):
        chip(x, 2.1, z, l, yaw, 0, i)
    for i, (x, y, z, l, yaw, t) in enumerate([(-6.4, 3.8, -3.4, 11, 15, 5), (-4.0, 4.0, -5.8, 10, 58, -7), (-7.4, 3.8, .2, 9, 75, 6), (-1.0, 4.0, -7.0, 10, -22, 5), (1.6, 3.8, -6.4, 9, 40, -8), (-5.4, 3.7, 2.6, 8, -15, 8),
                                              (-5.0, 5.5, -4.0, 11, 40, 8), (-2.0, 5.7, -5.8, 10, 12, -10), (-6.0, 5.4, -1.2, 9, 68, 9), (-3.0, 7.0, -5.0, 9, 52, 14), (1.0, 5.3, -6.8, 8, 65, -6)]):
        chip(x, y, z, l, yaw, t, i+1)
    fish = [E("tail", [8.0, .2, 0], [8.0, 2.6, 4.6], BAT[0]), E("mid", [2.6, .4, .2], [10.0, 3.8, 7.6], BAT[0], blend=1.6),
            E("head", [-3.6, .3, 0], [10.6, 3.6, 8.6], BAT[0], blend=1.6), E("end", [-7.4, .1, .4], [5.4, 2.8, 6.4], BAT[0], blend=1.4)]
    for k, (x, z) in enumerate(scatter(rnd, 46, 10.6, 3.9, 1.35)):
        h = 1.75 if x < 4 else 1.25
        w = 4.1 if x < 3 else 3.0
        y = .3 + h*math.sqrt(max(0, 1 - (x/12.0)**2 - (z/(w+1.0))**2))
        s = rnd.uniform(1.1, 2.0)
        fish.append(E(f"crisp{k}", [x, y-.2, z], [s, s*.55, s*.85], BAT[rnd.randrange(3)], rot=[rnd.randint(-20, 20), rnd.randint(0, 180), rnd.randint(-20, 20)], blend=.35))
    fillet = [grp("fillet", fish, at=[1.2, 4.3, 2.4], rotate=[0, 33, 0], size=1.08)]
    # lemon wedge lying on its rind side, cut face up and forward
    def wedge():
        # half a lens, cut face up: rind, then pith and pulp standing a hair proud of it
        def cap(n, w, d, depth, lift, c):
            return grp(n, [E("e", [0, 0, 0], [w, depth, d], c), box("top", [0, 5 + lift, 0], [12, 10, 12], c, mode="sub")])
        kids = [cap("rind", 8.8, 6.2, 7.0, 0, "#f8d21e"), cap("pith", 8.0, 5.4, 6.6, .12, "#fcf6d4"), cap("pulp", 7.0, 4.5, 6.2, .26, "#f8e260")]
        kids.append(grp("rays", [C(f"ray{k}", [0, .22, 0], [x*3.0, .22, z*1.9], .15, "#fcf6d4", 1) for k, (x, z) in enumerate([(cos(rd(a)), sin(rd(a))) for a in (15, 65, 115, 165, 215, 325)])]))
        return grp("lemon", kids, at=[7.6, 3.9, 7.4], rotate=[30, 24, 0])
    write("fish_and_chips", "Fish and chips: a long golden battered fillet over a heap of thick chips on a sheet of white paper on a plate, with a wedge of lemon.",
          tags("fish_and_chips", ["fish and fries", "fried fish", "chippy tea"], {"Ceramic": "ceramic", "Paper": "paper", "Vegetable": "vegetable", "Fish": "fish", "Fruit": "fruit"}),
          [cm("Ceramic", [plate(15.5, "#e8e0d2", "#b98a58")], .3), cm("Paper", paper, .8), cm("Vegetable", chips, .6), cm("Fish", fillet, .6), cm("Fruit", [wedge()], .35)])


# ------------------------------------------------------------------ fried chicken
def fried_chicken():
    rnd = random.Random(21)
    C1, C2, C3 = "#ffa832", "#ffc04a", "#e88c22"
    # drumstick lying: knuckle at -x, thick meat at +x, rising a little
    core = [E("meat", [3.2, 3.6, 0], [8.0, 6.6, 6.8], C1), E("butt", [5.0, 3.8, -.4], [5.4, 6.0, 6.2], C1, blend=1.2),
            E("neck", [.2, 3.0, 0], [6.0, 4.4, 4.4], C1, blend=1.6),
            spl("shank", [(.5, 2.9, 0, 1.75), (-2.6, 2.2, 0, 1.15), (-5.4, 1.7, 0, .95)], C1, blend=1.0),
            E("knob_a", [-5.9, 2.0, .6], [2.0, 1.8, 1.6], C3, blend=.7), E("knob_b", [-5.9, 1.5, -.6], [2.0, 1.7, 1.5], C3, blend=.7),
            E("cuff", [-3.9, 1.9, 0], [2.2, 2.5, 2.7], C1, blend=.6)]
    crust = []
    def skin(cx, cy, cz, ax, ay, az, n, s0, s1, key):
        for k in range(n):
            yy = 1 - 2*(k+.5)/n; rr = math.sqrt(1 - yy*yy); a = k*2.39996
            x, y, z = cx + cos(a)*rr*ax*.47, cy + yy*ay*.45, cz + sin(a)*rr*az*.47
            if y < 1.0: continue
            s = rnd.uniform(s0, s1)
            crust.append(E(f"{key}{k}", [x, y, z], [s*1.15, s*.7, s], [C1, C2, C1, C3][rnd.randrange(4)], rot=[rnd.randint(-45, 45), rnd.randint(0, 180), rnd.randint(-45, 45)], blend=.3))
    skin(3.6, 3.7, -.1, 8.4, 6.7, 6.9, 75, .9, 1.7, "f")
    skin(.2, 3.0, 0, 5.6, 4.4, 4.4, 16, .7, 1.2, "g")
    for k, (x, y, z) in enumerate([(-1.8, 3.4, .5), (-3.2, 3.0, -.6), (-3.8, 1.9, 1.0), (-2.2, 2.0, -1.3), (-4.6, 2.3, .4)]):
        crust.append(E(f"s{k}", [x, y, z], [.9, .55, .8], C2, rot=[0, k*50, 20], blend=.3))
    for k, (x, y, z, a, b, c, rz, ry) in enumerate([(1.6, 6.0, 1.6, 3.8, 1.1, 2.6, 22, 30), (4.4, 6.5, -1.2, 3.4, 1.0, 2.8, -12, -20), (2.0, 4.2, 3.2, 3.6, 2.6, 1.0, 30, 10), (5.6, 4.4, 2.0, 2.8, 2.4, 1.1, -25, 60), (3.0, 4.8, -3.2, 3.4, 2.4, 1.0, 15, -15), (7.0, 4.6, -.8, 1.1, 3.0, 2.8, 20, 0)]):
        crust.append(E(f"flap{k}", [x, y, z], [a, b, c], C2 if k % 2 else C1, rot=[0, ry, rz], blend=.35))
    write("fried_chicken", "Fried chicken drumstick in a craggy golden batter crust, thick meaty end tapering to the knuckle of the bone.",
          tags("fried_chicken", ["chicken leg", "drumstick", "chicken drumstick"], {"Meat": "poultry"}),
          [cm("Meat", [grp("leg", core + crust, rotate=[0, 62, 0])], .55)])


# ------------------------------------------------------------------ guacamole
def guacamole():
    rnd = random.Random(31)
    G, G2, G3 = "#92bc34", "#aacc48", "#7aa628"
    CHIP, CHIP2 = "#ffd052", "#fbba3c"
    at = [0, 1.5, 0]
    dish = [plate(13.0, "#e6dfd0", "#c59a6c"), bowl("bowl", 7.2, 6.4, "#f1ede4", "#ded7c8", th=.6, at=[0, .6, 0], foot=.62)]
    dip = [cyl("body", [0, 4.0, 0], 5.9, 4.6, G, round=.2), E("mound", [0, 6.1, 0], [12.0, 3.4, 12.0], G, blend=.4)]
    for i, (x, z) in enumerate(scatter(rnd, 17, 4.4, 4.4, 1.9)):
        y = 6.1 + 1.6*math.sqrt(max(0, 1 - (x*x + z*z)/36))
        dip.append(E(f"lump{i}", [x, y-.2, z], [rnd.uniform(2.0, 3.0), 1.0, rnd.uniform(1.5, 2.4)], [G2, G, G3][i % 3], rot=[0, rnd.randint(0, 180), rnd.randint(-15, 15)], blend=.5))
    dip.append(spl("furrow", [(-3.6, 7.7, 1.0, .35), (-1.0, 8.0, 3.2, .5), (2.4, 7.8, 2.4, .5), (3.4, 7.7, -.4, .3)], G, mode="sub", blend=.4))
    bits = [box(f"tom{i}", [x, 6.1 + 1.6*math.sqrt(max(0, 1-(x*x+z*z)/36)) + .1, z], [.8, .7, .8], ["#c84a20", "#d89a3a"][i % 2], round=.4, rotate=[20, i*37, 15])
            for i, (x, z) in enumerate([(-1.8, -1.4), (1.4, -2.8), (2.9, 1.2), (-2.9, 2.2), (.4, 1.0), (-.6, 3.8), (3.8, -1.8)])]
    def chip(n, at, yaw, tilt, roll=0, s=6.6, c=CHIP):
        # triangle in the x z plane, apex toward +z, with a few toasted flecks
        kids = [S("prism", "tri", [0, 0, 0], [s, s*.95, .55], c, round=.08, rotate=[90, 0, 0])]
        kids += [E(f"fleck{k}", [x*s/6, .27, z*s/6], [.55, .14, .45], "#d8922a") for k, (x, z) in enumerate([(-.8, -1.4), (.9, -.6), (-.1, .9)])]
        return grp(n, kids, at=at, rotate=[tilt, yaw, roll])
    chips = []
    for i in range(14):
        a = i*360/14 + rnd.uniform(-5, 5)
        r = 8.4 + rnd.uniform(-.3, .5)
        # apex points outward, neighbours overlapping
        chips.append(chip(f"ring{i}", [sin(rd(a))*r, 1.25 + (i % 2)*.45, cos(rd(a))*r], a, -7 + rnd.uniform(-3, 3), rnd.uniform(-6, 6), 7.6, CHIP if i % 3 else CHIP2))
    for i in range(10):
        a = i*36 + 13 + rnd.uniform(-7, 7)
        chips.append(chip(f"up{i}", [sin(rd(a))*7.7, 2.45 + (i % 2)*.3, cos(rd(a))*7.7], a + rnd.uniform(-22, 22), -15, rnd.uniform(-9, 9), 6.6, CHIP2 if i % 3 == 0 else CHIP))
    chips.append(chip("dipper", [4.4, 9.6, -2.6], 125, -48, 0, 7.6))
    chips.append(chip("dipper2", [-3.4, 8.4, -4.0], 215, -62, 0, 5.4, CHIP2))
    write("guacamole", "Guacamole: a cream bowl of chunky green avocado dip with bits of tomato, on a plate ringed with triangular corn tortilla chips, two of them stuck in the dip.",
          tags("guacamole", ["guac", "nachos and dip", "avocado dip", "chips and dip"], {"Ceramic": "ceramic", "Food": "food", "Vegetable": "vegetable", "Bread": "bread"}),
          [cm("Ceramic", dish, .3), cm("Food", dip, .5), cm("Vegetable", bits, .5), cm("Bread", chips, .75)])


# ------------------------------------------------------------------ ham
def ham():
    rnd = random.Random(14)
    GLAZE, GLAZE2, PINK, PINK2, FAT = "#c8501a", "#de6a22", "#ffaaa4", "#ffc4bc", "#fff0e2"
    # joint lying along x: cut face toward -x (turned toward the front by the yaw)
    def joint(n, c, g=0, **k):
        return grp(n, [E("a", [0, 0, 0], [17.0+g, 13.0+g, 13.0+g], c), E("b", [-4.0, -.2, 0], [13.0+g, 13.6+g, 13.4+g], c, blend=1.5),
                       E("c", [4.6, -.6, 0], [10.0+g, 10.6+g, 11.0+g], c, blend=2.0),
                       box("cut", [-17.5+g*.0, 0, 0], [24.0, 20, 20], c, mode="sub", round=.04),
                       box("floor", [0, -15.2, 0], [30, 20, 20], c, mode="sub", round=.04)], **k)
    meat = joint("meat", GLAZE)
    lines = [grp("scores", [grp(f"s{sgn}{k}", [box("g", [k*2.7, 0, 0], [.36, 24, 24], "#8e3008")], rotate=[0, sgn*42, 0]) for sgn in (1, -1) for k in range(-3, 4)]
                 + [box("low", [0, -6.4, 0], [30, 12, 30], "#6a2004", mode="sub")], mode="sub")]
    meat["children"] += lines
    # skin of pink on the cut face, rimmed by fat
    def cap(n, c, g, x):
        j = joint(n, c, g); j["children"] = [k for k in j["children"] if k["name"] != "cut"]
        return grp(n + "_cap", [j, box("slab", [x, 0, 0], [.7, 30, 30], c, mode="intersect")])
    face = [cap("rim", FAT, -.2, -5.45), cap("pink", PINK, -1.6, -5.65)]
    for i, (y, z, a, b, ang) in enumerate([(1.8, -1.0, 4.6, 3.6, 20), (-2.0, 2.2, 3.4, 2.8, -30), (.2, 3.4, 2.2, 3.0, 0)]):
        face.append(E(f"tone{i}", [-6.0, y, z], [.22, a, b], PINK2 if i % 2 else "#ea8884", rot=[ang, 0, 0]))
    for i, pts in enumerate([[(3.8, -2.6), (1.0, -.4), (.6, 2.4)], [(.8, -.2), (-2.6, -.6), (-3.6, 1.6)], [(2.6, 1.8), (1.0, 4.0)]]):
        for k in range(len(pts)-1):
            face.append(C(f"marble{i}{k}", [-6.05, *pts[k]], [-6.05, *pts[k+1]], .16, FAT, 1))
    body = [grp("joint", [meat] + face, at=[1.8, 6.2, -2.8], rotate=[0, 74, 0])]
    def slice_(n, at, rot, w, h):
        return grp(n, [E("crust", [0, 0, 0], [w, 2.6, h], GLAZE2), box("flat", [0, 0, 0], [w+1, 1.15, h+1], GLAZE2, mode="intersect", round=.3),
                       grp("fat", [E("o", [0, .55, 0], [w-.8, .5, h-.8], FAT)]), grp("pk", [E("o", [0, .66, 0], [w-1.9, .5, h-1.9], PINK)]),
                       C("m1", [-2.6, .92, -.8], [.2, .92, .5], .14, FAT, 1), C("m2", [.2, .92, .5], [2.4, .92, -.6], .14, FAT, 1)], at=at, rotate=rot)
    body.append(slice_("slice", [-3.4, 1.55, 7.8], [0, 14, 0], 11.5, 8.6))
    platter = grp("platter", [grp("dish", [box("o", [0, .9, 0], [36.0, 1.8, 24.0], "#f3efe8", bevel=.85, round=.25),
                                           box("well", [0, 2.0, 0], [33.0, 1.8, 21.2], "#f3efe8", bevel=.85, round=.25, mode="sub")])], at=[-.6, 0, 1.6], rotate=[0, 22, 0])
    write("ham", "Glazed ham on a white oval platter: a dark amber joint scored in diamonds, cut to show pink marbled meat rimmed with fat, one slice lying in front.",
          tags("ham", ["glazed ham", "christmas ham", "roast ham", "gammon"], {"Ceramic": "ceramic", "Meat": "pork"}),
          [cm("Ceramic", [platter], .25), cm("Meat", body, .35)])


# ------------------------------------------------------------------ hummus
def hummus():
    rnd = random.Random(17)
    H1, H2, H3 = "#ffe6ae", "#fff0c2", "#f6da98"
    dish = [bowl("bowl", 9.0, 6.2, "#e8e1d2", "#c8b490", th=.65, foot=.56)]
    dip = [lathe("fill", [0, 0, 0], [[4.6, .8], [6.8, 1.9], [8.0, 4.0], [8.15, 5.2], [6.0, 5.5]], H1),
           torus("wave", [-.2, 5.35, .1], 6.1, .95, H2, blend=.7),
           torus("groove", [0, 6.0, 0], 4.3, .75, H1, mode="sub", blend=.6),
           E("centre", [.2, 5.3, .1], [5.6, 1.5, 5.4], H2, blend=.5)]
    for i, a in enumerate(range(0, 360, 45)):
        dip.append(E(f"whip{i}", [sin(rd(a))*6.7, 5.55, cos(rd(a))*6.7], [2.6, .9, 1.3], [H2, H3][i % 2], rot=[0, a+25, 0], blend=.55))
    oil = [grp("pool", [torus("ring", [0, 5.45, 0], 4.1, .85, "#e8b814"), E("lobe", [-2.6, 5.45, 2.6], [3.4, 1.5, 2.6], "#e8b814", blend=.6),
                        E("shine", [3.0, 5.5, -2.4], [2.2, 1.4, 2.2], "#f4cc30", blend=.6)])]
    peas = []
    for i, (x, y, z) in enumerate([(-1.5, 6.55, -.4), (.2, 6.55, -1.5), (1.7, 6.55, -.5), (-.8, 6.55, 1.2), (.9, 6.55, 1.1), (.1, 7.6, -.1), (-1.9, 6.45, 1.5)]):
        peas.append(E(f"pea{i}", [x, y, z], [1.75, 1.6, 1.65], ["#ffd27e", "#ffdc8e", "#f6c470"][i % 3], rot=[0, i*50, 15]))
    def pita(n, at, yaw, tilt, R=8.0):
        half = 26
        kids = [cyl("disc", [0, 0, 0], R, .75, "#ffe4ac", round=.4)]
        for sg in (1, -1):
            kids.append(grp(f"side{sg}", [box("cut", [sg*R, 0, 0], [2*R, 3, 4*R], "#f4d9a2")], rotate=[0, sg*half, 0], mode="sub"))
        kids.append(box("back", [0, 0, -R], [4*R, 3, 2*R], "#f4d9a2", mode="sub"))
        spots = [(-.6, 2.6, .9), (.9, 3.9, 1.2), (-1.4, 5.0, 1.0), (.3, 5.8, .8), (1.9, 6.2, .9), (-.1, 1.5, .6), (-2.2, 6.4, .8), (.8, 7.2, .7)]
        for k, (x, z, d) in enumerate(spots):
            kids.append(E(f"spot{k}", [x, 0, z], [d*1.2, .84, d], "#d89a48", rot=[0, k*47, 0]))
        return grp(n, kids, at=at, rotate=[tilt, yaw, 0])
    # apex low in the dip, the wide end leaning out over the back right rim
    bread = [pita("pita_a", [3.0, 5.0, -2.2], 112, -46), pita("pita_b", [2.4, 5.0, -3.4], 148, -52, 7.6)]
    write("hummus", "Hummus in a wide cream bowl, swirled into a ridge and a ring of golden olive oil, whole chickpeas in the middle and two toasted pita wedges leaning in.",
          tags("hummus", ["humous", "chickpea dip", "hummus and pita"], {"Ceramic": "ceramic", "Food": "food", "Food_oil": "food", "Food_chickpeas": "vegetable", "Bread": "bread"}),
          [cm("Ceramic", dish, .3), cm("Food", dip, .6), cm("Food_oil", oil, .15), cm("Food_chickpeas", peas, .55), cm("Bread", bread, .75)])


# ------------------------------------------------------------------ kebab
def kebab():
    rnd = random.Random(19)
    WOOD = "#e8b878"
    Y = 2.7
    stick = [C("skewer", [-15.6, Y, 0], [16.6, Y, 0], .38, WOOD, .4),
             lathe("point", [0, 0, 0], [[.3, 0], [.02, 2.2]], WOOD)]
    stick[1] = grp("point", [lathe("tip", [0, 0, 0], [[.38, -1.1], [.05, 1.2]], WOOD)], at=[-16.6, Y, 0], rotate=[0, 0, 90])
    meat, pep, onion = [], [], []
    def cube(n, x, roll):
        col = ["#a8561e", "#8e441a", "#bc7028"][int(abs(x)*1.7 + (x > 0)) % 3]
        kids = [box("lump", [0, 0, 0], [4.2, 4.6, 4.6], col, round=.42),
                grp("char", [box("skin", [0, 0, 0], [4.26, 4.66, 4.66], "#62290c", round=.42),
                             grp("bars", [box("bar", [dx, 0, 0], [.28, 7, 7], "#62290c", rotate=[24, 0, 14]) for dx in (-1.0, .9)], mode="intersect")])]
        for k, (dx, dy, dz, c) in enumerate([(.4, 1.8, .5, "#d27a2c"), (-.7, 1.75, -.9, "#6e3010"), (.6, -.4, 1.9, "#d27a2c"), (-.5, .8, 1.85, "#6e3010"), (-.4, -.6, -1.9, "#d27a2c"), (.7, .6, -1.85, "#6e3010"), (.3, -1.8, .3, "#6e3010")]):
            flat = [1.6, 1.6, 1.6]; ax = max(range(3), key=lambda q: abs((dx, dy, dz)[q])); flat[ax] = .9; flat[(ax+1) % 3] = 1.3
            kids.append(E(f"sear{k}", [dx, dy, dz], flat, c, rot=[0, 0, 0], blend=.3))
        return grp(n, kids, at=[x, Y, 0], rotate=[roll, rnd.randint(-6, 6), rnd.randint(-5, 5)])
    for i, (x, r) in enumerate([(-8.2, 8), (-2.9, -14), (.5, 18), (8.2, 4), (11.0, -10)]):
        if i < 5: meat.append(cube(f"meat{i}", [-11.0, -5.6, 0, 5.6, 11.0][i], r))
    for i, (x, r) in enumerate([(-8.3, 12), (8.3, -8)]):
        pep.append(grp(f"pepper{i}", [box("slab", [0, 0, 0], [1.3, 5.2, 5.1], "#ff3a18", round=.55), E("bulge", [0, .2, 0], [1.7, 4.2, 4.0], "#ff4c22", blend=.5)], at=[x, Y, 0], rotate=[r, i*8-4, 7]))
    for i, (x, r) in enumerate([(-2.8, -6), (2.8, 10)]):
        kids = [cyl("disc", [0, 0, 0], 2.55, 1.6, "#8a3a86", axis="x", round=.6)]
        kids += [torus(f"ring{k}", [s*.55, 0, 0], rr, .22, "#f0dcee", axis="x") for k, (s, rr) in enumerate([(-1, 1.5), (1, 1.5), (-1, .7), (1, .7)])]
        kids += [torus("band", [0, 0, 0], 2.35, .25, "#f0dcee", axis="x")]
        onion.append(grp(f"onion{i}", kids, at=[x, Y, 0], rotate=[r, 0, -6]))
    yaw = 92
    turn = lambda n, k: grp(n, k, rotate=[0, yaw, 0])
    write("kebab", "Shish kebab: seared cubes of meat, red pepper and red onion threaded on a pointed wooden skewer.",
          tags("kebab", ["shish kebab", "skewer", "kabob", "souvlaki"], {"Meat": "meat", "Vegetable_pepper": "vegetable", "Vegetable_onion": "vegetable", "Wood": "bamboo"}, setting=("kitchen", "home")),
          [cm("Meat", [turn("cubes", meat)], .5), cm("Vegetable_pepper", [turn("peppers", pep)], .3), cm("Vegetable_onion", [turn("onions", onion)], .35), cm("Wood", [turn("stick", stick)], .6)])


# ------------------------------------------------------------------ mashed potatoes
def mashed_potatoes():
    rnd = random.Random(23)
    M, M2, M3 = "#fdf0b8", "#fff6cc", "#f6e4a2"
    mound = [lathe("base", [0, 0, 0], [[8.6, .55], [8.9, 1.5], [7.6, 3.0], [5.6, 4.1], [2.5, 4.6], [0, 4.7]], M)]
    # soft folds round the foot and the shoulder, left by the spoon
    for i in range(11):
        a = i*360/11 + rnd.uniform(-8, 8)
        for k, (r0, y0, r1, y1, th) in enumerate([(8.0, 1.5, 6.9, 3.0, 1.15), (6.2, 3.6, 4.9, 4.7, 1.0)]):
            a0 = a + k*17
            pt = lambda r, y, d, t: (sin(rd(a0+d))*r, y, cos(rd(a0+d))*r, t)
            mound.append(spl(f"fold{i}_{k}", [pt(r0, y0 - .5, -24, .35), pt((r0+r1)/2 + .3, (y0+y1)/2, 0, th), pt(r1, y1, 26, .28)], [M2, M, M3][(i+k) % 3], blend=.45))
    mound.append(E("well", [.2, 6.2, .3], [8.2, 3.6, 7.6], M3, mode="sub", blend=.7))
    mound += [spl("crest", [(-5.2, 4.3, -1.2, .5), (-4.4, 5.6, -3.4, 1.0), (-1.6, 5.2, -4.9, .4)], M2, blend=.6),
              spl("peak", [(-2.8, 4.8, -3.6, .9), (-2.2, 6.4, -3.6, .45), (-1.4, 6.9, -3.2, .2)], M2, blend=.5)]
    melt = [E("pool", [.3, 4.35, .4], [6.4, .75, 5.8], "#ffd95a", blend=0), E("run", [2.6, 4.35, 2.3], [2.6, .65, 2.0], "#ffd95a", blend=.5)]
    butter = [box("pat", [.2, 5.35, .1], [3.5, 1.45, 3.2], "#fff27c", round=.35, rotate=[3, 24, -3])]
    write("mashed_potatoes", "Mashed potatoes: a soft swirled cream mound on a plate, a hollow on top with melted butter and a square pat of butter in it.",
          tags("mashed_potatoes", ["mash", "mashed potato", "potato puree"], {"Ceramic": "ceramic", "Food": "vegetable", "Butter_melt": "butter", "Butter": "butter"}),
          [cm("Ceramic", [plate(12.0, "#e8e3d8", "#c4ae8a")], .3), cm("Food", mound, .65), cm("Butter_melt", melt, .15), cm("Butter", butter, .35)])


# ------------------------------------------------------------------ paella
def paella():
    rnd = random.Random(25)
    IRON, RED = "#34353a", "#b4261c"
    R = 17.0
    pan = [grp("pan", [lathe("outer", [0, 0, 0], [[R*.84, 0], [R*.9, .5], [R, 4.6]], IRON), lathe("inner", [0, 0, 0], [[R*.82, .7], [R*.88, 1.2], [R-.55, 4.6], [R-.4, 6]], "#45464c", mode="sub")]),
           torus("lip", [0, 4.55, 0], R-.3, .38, IRON)]
    handles = [spl("handle", [(16.6, 3.6, -5.2, .55), (20.0, 4.5, -4.2, .6), (20.9, 4.7, 0, .6), (20.0, 4.5, 4.2, .6), (16.6, 3.6, 5.2, .55)], RED),
               cyl("boss_a", [16.8, 3.6, -5.2], .9, 1.2, RED, axis="x", round=.4), cyl("boss_b", [16.8, 3.6, 5.2], .9, 1.2, RED, axis="x", round=.4)]
    handles = [grp("handles", [grp("one", handles), grp("two", handles, rotate=[0, 180, 0])], rotate=[0, 28, 0])]
    Y1, Y2, Y3 = "#f6b614", "#ffcc2a", "#e89c0c"
    rice = [lathe("bed", [0, 0, 0], [[R*.83, .6], [R*.9, 1.6], [R*.93, 2.7], [R*.6, 3.2], [0, 3.35]], Y1)]
    k = 0
    for gx in range(-13, 14):
        for gz in range(-13, 14):
            x, z = gx*1.15 + (gz % 2)*.57 + rnd.uniform(-.35, .35), gz*1.15 + rnd.uniform(-.35, .35)
            d = math.hypot(x, z)
            if d > 15.3: continue
            k += 1
            if k % 4 == 3: continue
            y = 3.3 - .6*(d/15.3)**2
            rice.append(E(f"grain{k}", [x, y, z], [1.1, .7, .65], [Y1, Y2, Y2, Y3][rnd.randrange(4)], rot=[rnd.randint(-15, 15), rnd.randint(0, 180), rnd.randint(-15, 15)]))
    shells, flesh = [], []
    def mussel(i, x, z, yaw):
        # two long pointed valves opened in a V, the pointed hinge toward +x
        def valve(nm, rot, dy):
            v = grp(nm, [E("out", [-4.2, 0, 0], [9.4, 2.6, 4.6], "#232a36"), E("tip", [-1.6, 0, 0], [3.8, 1.5, 2.2], "#232a36", blend=1.0),
                         E("hollow", [-4.5, .8, 0], [8.2, 2.2, 3.7], "#5a6478", mode="sub"), box("half", [-4.5, 5.2, 0], [14, 10, 8], "#5a6478", mode="sub")], at=[0, dy, 0])
            return grp(nm + "_hinge", [v], rotate=rot)
        shells.append(grp(f"mussel{i}", [grp("pair", [valve("low", [0, 0, -4], 0), valve("lid", [-62, 0, -26], 0)])], at=[x, 4.5, z], rotate=[0, yaw, 0]))
        flesh.append(grp(f"inside{i}", [E("body", [-4.6, -.15, 0], [5.0, 1.6, 2.6], "#f08a2c"), E("lip", [-5.6, .35, .2], [2.4, 1.0, 1.6], "#ffb04a", blend=.3)], at=[x, 4.5, z], rotate=[0, yaw, 0]))
    for i, (cx, cz, yaw) in enumerate([(-8.6, -4.0, -24), (5.4, -8.6, 215), (-8.4, 6.4, 24), (10.0, 2.2, 168)]):
        mussel(i, cx + 4.5*cos(rd(yaw)), cz - 4.5*sin(rd(yaw)), yaw)
    def shrimp(n, at, yaw, f=1.0):
        pts = [(-3.0, 0, 1.4, .55), (-2.4, .1, -1.6, .95), (.4, .25, -2.7, 1.3), (2.8, .25, -1.0, 1.6), (2.9, .2, 1.7, 1.45)]
        col = "#f8784a"
        body = [spl("body", pts, col), E("head", [2.6, .2, 2.3], [2.8, 2.4, 2.8], col, blend=.6)]
        body += [torus(f"seg{i}", [x, y, z], r*1.0, .15, "#ffc4a0", axis="x") for i, (x, y, z, r) in enumerate([(-2.0, .15, -2.1, 1.0), (1.6, .25, -2.2, 1.45)])]
        body[-2] = grp("s0", [torus("t", [0, 0, 0], 1.0, .16, "#ffc4a0", axis="x")], at=[-1.5, .15, -2.2], rotate=[0, 35, 0])
        body[-1] = grp("s1", [torus("t", [0, 0, 0], 1.45, .16, "#ffc4a0", axis="x")], at=[1.7, .25, -2.2], rotate=[0, -40, 0])
        body += [E(f"tail{s}", [-3.1 + s*.55, 0, 2.3], [.9, .45, 2.2], "#e8441e", rot=[0, s*28, 0], blend=.2) for s in (-1, 1)]
        return grp(n, [grp("b", body, size=f)], at=at, rotate=[0, yaw, 0])
    prawns = [shrimp("big", [1.8, 4.5, 6.4], 25, 1.25), shrimp("back", [-.6, 4.3, -8.6], 160, 1.0), shrimp("side", [3.8, 4.2, -2.4], -70, .85)]
    pep, peas = [], []
    for i, (x, z) in enumerate(scatter(rnd, 13, 12.5, 12.5, 4.2)):
        pep.append(box(f"pep{i}", [x, 3.65, z], [2.3, .9, 1.1], ["#d8341a", "#e8481e"][i % 2], round=.5, rotate=[rnd.randint(-10, 10), rnd.randint(0, 180), rnd.randint(-10, 10)]))
    for i, (x, z) in enumerate(scatter(rnd, 16, 13, 13, 3.0)):
        peas.append(E(f"pea{i}", [x, 3.55, z], [1.05, 1.0, 1.05], ["#6c9c24", "#84b030"][i % 2]))
    write("paella", "Paella in a wide black pan with two red handles: saffron yellow rice with mussels in their shells, curled prawns, red pepper and peas.",
          tags("paella", ["seafood paella", "spanish rice", "paella pan"], {"Iron": "steel", "Iron_handles": "steel", "Rice": "rice", "Shell": "shell", "Fish": "fish", "Vegetable": "vegetable"}),
          [cm("Iron", pan, .4, .5), L("Iron_handles", [grp("h_cm", handles, size=.01)], .35, .3), cm("Rice", rice, .7), cm("Shell", shells, .25), cm("Fish", flesh + prawns, .35), cm("Vegetable", pep + peas, .45)])


# ------------------------------------------------------------------ ramen
def ramen():
    rnd = random.Random(27)
    R, H = 11.0, 10.0
    W, W2 = "#ede8de", "#d8d0c0"
    dish = [grp("shell", [lathe("foot", [0, 0, 0], [[4.6, 0], [4.9, 1.0], [4.4, 1.2]], W2),
                          lathe("outer", [0, 0, 0], [[4.2, .8], [7.4, 2.4], [9.7, 5.0], [10.75, 7.8], [R, H]], W),
                          lathe("inner", [0, 0, 0], [[3.4, 2.0], [6.8, 3.3], [9.0, 5.6], [10.1, 8.0], [R-.45, H+1]], "#e6dfd0", mode="sub")]),
            torus("lip", [0, H, 0], R-.25, .34, W2)]
    N, N2, N3 = "#f4cc6a", "#ffdc80", "#eab850"
    noodles = [lathe("nest", [0, 0, 0], [[6.0, 3.0], [8.9, 5.8], [9.6, 7.3], [6.0, 7.9], [0, 8.1]], "#d29a3a")]
    for i in range(22):
        z = -7.5 + 15.0*((i*7) % 22)/21 + rnd.uniform(-.4, .4)
        x0 = math.sqrt(max(1, 86 - z*z))*.95
        ph = rnd.uniform(0, 6)
        pts = [(-x0 + 2*x0*k/4, 8.0 + .55*sin(ph + k*1.9) + .5*(1 - (z/9.5)**2), z + 1.1*sin(ph + k*1.6), .3) for k in range(5)]
        noodles.append(grp(f"n{i}", [spl("noodle", pts, [N, N2, N, N3][i % 4])], rotate=[0, (-22, 14, 4)[i % 3], 0]))
    pork, fat = [], []
    def chashu(n, at, rot, w):
        pork.append(grp(n, [cyl("rind", [0, 0, 0], w, 1.0, "#8c4a20", round=.5), cyl("meat", [0, .12, 0], w-.45, 1.0, "#d8917a", round=.3)], at=at, rotate=rot))
        fat.append(grp(n + "_f", [spl("swirl", [(-w*.55, .58, .5, .2), (-.2, .62, w*.55, .24), (w*.55, .6, .1, .2), (.3, .6, -w*.4, .14)], "#f8e0cc"), E("eye", [-.6, .58, -.5], [1.8, .24, 1.3], "#b86a50"), E("streak", [.9, .62, .8], [2.4, .2, .5], "#f8e0cc", rot=[0, 40, 0])], at=at, rotate=rot))
    chashu("slice_back", [-4.6, 9.1, -1.2], [12, 0, -8], 3.5)
    chashu("slice_front", [-4.7, 9.6, 2.6], [20, 0, -12], 3.7)
    def egg_half():
        white = grp("white", [E("egg", [0, 0, 0], [5.2, 3.6, 6.4], "#fdf6e4"), box("cut", [0, 5, 0], [9, 10, 10], "#fdf6e4", mode="sub"),
                              E("cup", [0, 0, .2], [2.9, 1.6, 3.1], "#ffa814", mode="sub")])
        yolk = grp("yolk", [E("y", [0, -.15, .2], [2.95, .8, 3.15], "#ffa814"), E("soft", [0, .2, .2], [1.6, .35, 1.8], "#ff8408")])
        return grp("egg_half", [white, yolk], at=[5.2, 10.1, 1.4], rotate=[30, -22, 10])
    nori = [box("sheet_a", [.6, 11.6, -6.6], [5.4, 8.6, .45], "#34502a", rotate=[-16, 14, -7], round=.15),
            box("sheet_b", [5.0, 11.0, -5.4], [5.2, 8.0, .45], "#446234", rotate=[-18, -20, 9], round=.15)]
    herbs = [E("heart", [.4, 9.3, .6], [1.6, 1.0, 1.6], "#4a8a24")]
    for i in range(11):
        a = i*33 + 10
        d = 1.5 + (i % 3)*.35
        herbs.append(E(f"leaf{i}", [.4 + sin(rd(a))*d, 9.25 + (i % 2)*.45, .6 + cos(rd(a))*d], [.85, .35, 2.3], ["#4f9428", "#66aa30", "#3c7a1e"][i % 3], rot=[-14, a, 0]))
    write("ramen", "Ramen bowl: wavy noodles with two rolled pork slices, half a soft egg, two sheets of nori and a sprig of greens; the game fills in the broth.",
          tags("ramen", ["noodle soup", "ramen bowl", "noodles"], {"Ceramic": "ceramic", "Food_noodles": "food", "Meat": "pork", "Meat_fat": "pork", "Food_egg": "food", "Vegetable_nori": "seaweed", "Herb": "herb"},
               sockets={"broth": {"for": "stew", "at": [0, .078, 0], "size": .19}}),
          [cm("Ceramic", dish, .3), cm("Food_noodles", noodles, .45), cm("Meat", pork, .5), cm("Meat_fat", fat, .45), cm("Food_egg", [egg_half()], .35), cm("Vegetable_nori", nori, .6), cm("Herb", herbs, .6)])


# ------------------------------------------------------------------ sausages
def sausages():
    rnd = random.Random(29)
    SK, DARK, HI = "#c25e22", "#6e2a0a", "#c4662a"
    links = []
    for i, (cx, cz, lift) in enumerate([(-4.9, -1.6, 0), (.2, .1, .05), (5.2, 1.9, 0)]):
        def body(nm, col, grow=0.0):
            r = 1.95 + grow
            return grp(nm, [spl("s", [(-6.8, 0, -.7, r*.95), (-3.4, 0, .25, r), (0, 0, .7, r), (3.4, 0, .25, r), (6.8, 0, -.7, r*.95)], col)])
        marks = grp("marks", [body("skin", DARK, .025), grp("bars", [box("bar", [x, 1.6, 0], [.55, 3.0, 8.0], DARK, rotate=[0, 36, 0]) for x in (-4.6, -2.0, .6, 3.2, 5.6)], mode="intersect")])
        knots = [E(f"knot{s}", [s*8.55, -.1, -1.05], [.9, .9, .9], "#7a3410", blend=.45) for s in (-1, 1)]
        shine = E("warm", [0, 1.45, 1.2], [9.0, 1.2, 1.4], HI, blend=.2) if False else None
        links.append(grp(f"sausage{i}", [body("casing", [SK, "#cc6a28", "#b8581e"][i])] + knots + [marks], at=[cx, 2.55 + lift, cz], rotate=[0, 70, 0]))
    links = [grp("row", links, size=.89, at=[0, .28, 0])]
    write("sausages", "Three plump grilled sausages with dark griddle stripes lying side by side on a plate.",
          tags("sausages", ["sausage", "bangers", "bratwurst", "hot sausages"], {"Ceramic": "ceramic", "Meat": "pork"}),
          [cm("Ceramic", [plate(11.6, "#eae4d6", "#c49862")], .3), cm("Meat", links, .28)])


# ------------------------------------------------------------------ scrambled eggs
def scrambled_eggs():
    rnd = random.Random(33)
    Y = ["#ffd844", "#ffdc50", "#ffd440", "#ffe260"]
    curds = [E("bed", [0, 1.6, 0], [14.6, 2.2, 11.8], Y[0])]
    def height(x, z): return 1.2 + 3.6*max(0, 1 - (x/8.6)**2 - (z/7.0)**2)
    for i, (x, z) in enumerate(scatter(rnd, 40, 7.6, 6.1, 1.85)):
        y = height(x, z)
        c = Y[rnd.randrange(4)]
        a, b = rnd.uniform(2.4, 3.6), rnd.uniform(1.8, 2.7)
        kids = [E("a", [0, 0, 0], [a, rnd.uniform(1.5, 2.2), b], c)]
        for k in range(3):
            kids.append(E(f"b{k}", [rnd.uniform(-1.1, 1.1), rnd.uniform(-.1, .65), rnd.uniform(-.9, .9)], [rnd.uniform(1.1, 1.9), rnd.uniform(.9, 1.4), rnd.uniform(1.0, 1.7)], c, blend=.35))
        curds.append(grp(f"curd{i}", kids, at=[x, max(1.9, y-.1), z], rotate=[rnd.randint(-18, 18), rnd.randint(0, 180), rnd.randint(-18, 18)], blend=.3))
    herbs = []
    for i, (x, z) in enumerate([(-1.0, -.6), (-.1, -1.2), (.3, .3), (1.3, -.5), (-1.7, .7), (2.8, 1.3), (-3.2, -1.8), (.8, 2.4), (-.3, -2.8)]):
        y = height(x, z) + .7
        herbs.append(grp(f"sprig{i}", [E("l", [0, 0, 0], [1.2, .5, .7], ["#3f8a22", "#5aa030"][i % 2]), E("m", [.3, 0, .4], [.6, .45, .9], "#4a9426", blend=.15)], at=[x, y, z], rotate=[rnd.randint(-15, 15), rnd.randint(0, 180), 0]))
    write("scrambled_eggs", "Scrambled eggs: a soft heap of yellow curds with chopped parsley on a white plate.",
          tags("scrambled_eggs", ["eggs", "scramble", "breakfast eggs"], {"Ceramic": "ceramic", "Food": "food", "Herb": "herb"}),
          [cm("Ceramic", [plate(12.2, "#f7f5f0", None)], .3), cm("Food", curds, .45), cm("Herb", herbs, .6)])


ALL = {f.__name__: f for f in (arepa, baked_potato, boiled_egg, churros, curry, dumplings, empanada, enchiladas, falafel, fish_and_chips, fried_chicken, guacamole, ham, hummus, kebab, mashed_potatoes, paella, ramen, sausages, scrambled_eggs)}

if __name__ == "__main__":
    for n in (sys.argv[1:] or ALL):
        ALL[n]()
