"""REDO39: igloo, camping tent, birthday cake, french fries, sushi, jelly beans; potted flower, maple leaf, coral, boomerang, flyswatter, frisbee.
Usage: python tools/designs/redo39.py name ...   (writes the candidate)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo17 import P, r5, bx, cylx, cyly, cylz, oval, rod, sweep, torus

FUN, DIRS = {}, {}
def design(path, c="c02"):
    def f(fn):
        DIRS[fn.__name__] = path; FUN[fn.__name__] = (c, fn); return fn
    return f
def tags(n, mats, parts=None, hollow=(), painted=(), **extra):
    m = json.loads((ROOT/DIRS[n]/"meta.json").read_text(encoding="utf-8"))["tags"]
    t = {k: m[k] for k in ("schema", "is", "aka", "setting", "mount", "sockets", "parts") if k in m}
    t["layers"] = {}
    for k, v in mats.items():
        d = dict(m.get("layers", {}).get(k, {})); d["material"] = v
        if k in hollow: d["hollow"] = True
        if k in painted: d["finish"] = ["painted"]
        t["layers"][k] = d
    if parts: t["parts"] = parts
    t.update(extra)
    return t
def pk(n, shapes, rough=.7, metal=0): return L(n, shapes, rough, metal)
def cm(n, shapes, rough=.7, metal=0, k=.01): return L(n, [grp(n+"_cm", shapes, size=k)], rough, metal)

# ====================================================================== IGLOO
SN, SN_J, SN_IN = "#eef5fb", "#aac6e0", "#b9cfe2"
@design("everyday/architecture/buildings/igloo", "c03")
def igloo():
    R, H, D, W = 1.86, 2.10, .055, .028
    rng = random.Random(8)
    rr = lambda y: R*math.sqrt(max(0, 1-(y/H)**2))
    th = [0, 12, 24, 36, 48, 60, 73]
    ys = [H*math.sin(math.radians(t)) for t in th]
    dome = ball("dome", [0, 0, 0], [2*R, 2*H, 2*R], SN)
    joints = []
    for i, y in enumerate(ys[1:], 1):      # bed joints
        yy = y + rng.uniform(-.008, .008)
        joints.append(cyl(f"bed{i}", P(0, yy, 0), rr(yy)+.25, W, SN_J))
    for i, (a, b) in enumerate(zip(ys, ys[1:])):     # upright joints, offset course to course
        rm = rr((a+b)/2); n = max(5, round(2*math.pi*rm/.55)); off = (i % 2)*.5 + rng.uniform(-.08, .08)
        r0, r1 = max(.12, rr(b)-.25), rr(a)+.2
        for k in range(n):
            ang = (k+off+rng.uniform(-.09, .09))*360/n; s, c = math.sin(math.radians(ang)), math.cos(math.radians(ang))
            m = (r0+r1)/2
            joints.append(box(f"up{i}_{k}", P(m*s, (a+b)/2, m*c), P(W, b-a+.01, r1-r0), SN_J, rotate=[0, r5(ang), 0]))
    # cap block joint and keep only the skin
    joints.append(ball("keep", [0, 0, 0], [2*(R-D), 2*(H-D), 2*(R-D)], SN_J, mode="sub"))
    body = grp("body", [dome, grp("joints", joints, mode="sub", blend=.012)])
    # tunnel
    TR, SP, DR, Z1 = .70, .46, .48, 2.66
    def arch(n, r, z0, z1, hh, c, **k): return grp(n, [bx("o", -r, r, -.2, hh, z0, z1, c), cylz("a", z0, z1, r, c, y=hh)], **k)
    seg = [(1.30, 1.90), (1.90, 2.28), (2.28, Z1)]
    tj = [bx("t_bed1", -1, 1, .23-W/2, .23+W/2, 1.3, 2.8, SN_J), bx("t_bed2", -1, 1, SP-W/2, SP+W/2, 1.3, 2.8, SN_J),
          bx("t_ring1", -1, 1, -.2, 1.4, 1.90-W/2, 1.90+W/2, SN_J), bx("t_ring2", -1, 1, -.2, 1.4, 2.28-W/2, 2.28+W/2, SN_J)]
    for i, (z0, z1) in enumerate(seg):
        for k, a in enumerate(((-54, -18, 18, 54) if i % 2 == 0 else (-36, 0, 36))):
            s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
            tj.append(box(f"v{i}_{k}", P(.66*s, SP+.66*c, (z0+z1)/2+(.03 if i == 2 else 0)), P(W, .5, z1-z0+(.06 if i == 2 else 0)), SN_J, rotate=[0, 0, r5(-a)]))
    tj += [bx("legj", -1, 1, -.1, .23, 2.09, 2.09+W, SN_J), arch("keep", TR-D, 1.0, 2.75, SP, SN_J, mode="sub")]
    face = [box(f"face{k}", P(.6*math.sin(math.radians(a)), SP+.6*math.cos(math.radians(a)), Z1), P(W, .36, .07), SN_J, rotate=[0, 0, -a]) for k, a in enumerate((-54, -18, 18, 54))]
    face += [bx(f"facel{sx}", *sorted((sx*.3, sx*.9)), .23-W/2, .23+W/2, Z1-.035, Z1+.05, SN_J) for sx in (1, -1)]
    tunnel = grp("tunnel", [arch("shell", TR, 1.25, Z1, SP, SN), grp("tj", tj, mode="sub", blend=.012), grp("fj", face, mode="sub", blend=.01)])
    snow = [body, tunnel]
    # soft snow heaped at the foot
    drifts = []
    for i in range(14):
        a = math.radians(32+i*22.6+rng.uniform(-5, 5)); r = R-.02+rng.uniform(-.04, .04)
        drifts.append(oval(f"drift{i}", P(r*math.sin(a), 0, r*math.cos(a)), rng.uniform(.85, 1.1), rng.uniform(.16, .24), rng.uniform(.42, .55), SN, rotate=[0, r5(math.degrees(a)), 0], blend=.07))
    drifts += [oval(f"dd{s}", P(s*.72, 0, 2.14), .46, .2, .8, SN, blend=.06) for s in (1, -1)]
    snow.append(grp("drifts", drifts, blend=.05))
    snow += [grp("hollow", [ball("h", [0, 0, 0], [2*(R-.30), 2*(H-.30), 2*(R-.30)], SN_IN)], mode="sub"),
             arch("door", DR, .5, 2.72, SP, SN_IN, mode="sub"),
             bx("floor_cut", -4, 4, -3, 0, -4, 4, SN, mode="sub")]
    about = ("Igloo: a smooth snow dome cut by sunken joints into seven level courses of blocks with offset upright joints and a crown block; an arched entrance tunnel of the same blocks, "
             "open into the hollow inside, soft snow heaped at the foot.")
    return about, tags("igloo", {"Snow": "snow"}, hollow=["Snow"]), [pk("Snow", snow, .6)]

# ====================================================================== CAMPING TENT
@design("everyday/props/camp/camping_tent", "c03")
def camping_tent():
    RX, H, RZ = 1.60, 1.40, 1.68
    BX, BZ = 1.13, 1.19
    TAN, TAN_D, GRN, GRN_D, BASE, POLE, BLK = "#dccd9f", "#b7a676", "#67904a", "#3f6432", "#33475a", "#c9ced4", "#22262b"
    def dome(n, g, c, **k):
        """Round top, flat-ish sides that sag a little between the corners."""
        kids = [S("cylinder", "front_arc", [0, 0, 0], [2*(BX+g), 4.0, 2*(H+g)], c, axis="z"),
                S("cylinder", "side_arc", [0, 0, 0], [2*(H+g), 4.0, 2*(BZ+g)], c, axis="x", mode="intersect", blend=.26)]
        for j, (ax, az, sx, sz) in enumerate(((1, 0, .6, 1.3), (-1, 0, .6, 1.3), (0, -1, 1.3, .6))):
            d = (BX if ax else BZ)*.86+g+.3-.04
            kids.append(oval(f"sag{j}", P(ax*d, .66, az*d), sx, .9, sz, c, mode="sub", blend=.10))
        kids.append(bx("ground", -2, 2, -2, 0, -2, 2, c, mode="sub"))
        return grp(n, kids, **k)
    def arch(n, w, sp, top, z0, z1, c, y0=.075, **k):
        return grp(n, [bx("o", -w, w, y0, sp, z0, z1, c), S("cylinder", "a", P(0, sp, (z0+z1)/2), P(2*w, z1-z0, 2*(top-sp)), c, axis="z")], **k)
    DW, DS, DT = .50, .40, .98
    door = lambda **k: arch("door", DW, DS, DT, .4, 2.0, GRN_D, mode="sub", **k)
    shell = [grp("cloth", [dome("outer", 0, TAN), dome("inner", -.035, TAN_D, mode="sub"), door()]),
             # green lower walls
             grp("lower", [dome("o", .008, GRN), dome("i", -.02, GRN, mode="sub"), bx("top", -3, 3, .56, 3, -3, 3, GRN, mode="sub"),
                           arch("dcut", DW+.02, DS, DT+.02, .4, 2.0, GRN, y0=0, mode="sub")]),
             # bathtub floor edge
             grp("tub", [dome("o", .018, BASE), dome("i", -.02, BASE, mode="sub"), bx("top", -3, 3, .14, 3, -3, 3, BASE, mode="sub"),
                         arch("dcut", DW+.02, DS, DT, .4, 2.0, BASE, y0=.075, mode="sub")]),
             # binding round the door
             grp("binding", [dome("o", .014, BLK), dome("i", -.02, BLK, mode="sub"), arch("in", DW+.04, DS, DT+.04, .4, 2.0, BLK, y0=.075, mode="intersect"), door()]),
             bx("sheet", -.98, .98, 0, .035, -1.04, 1.04, BASE, round=.25),
             bx("mat", -.72, -.10, .03, .10, -.80, .55, "#d8652f", round=.5),
             grp("mat_ribs", [bx("r", -.73, -.09, .085, .115, -.006, .006, "#a94a1e")], at=[0, 0, -.12], repeat=lin(1, 1, 8, 0, 0, .15), mode="sub"),
             bx("pillow", -.64, -.18, .08, .18, -.78, -.52, "#f0e6cf", round=.7),
             bx("bag", .15, .70, .03, .15, -.75, .35, "#3e6fa8", round=.6)]
    # rain fly: a rounded cap following the dome, hem lifted between the poles
    fly = grp("fly", [dome("o", .085, GRN_D), dome("i", .045, GRN_D, mode="sub"), bx("hem", -3, 3, -1, .93, -3, 3, GRN_D, mode="sub"),
                      cylx("sx", -3, 3, .40, GRN_D, y=.80, mode="sub"), cylz("sz", -3, 3, .40, GRN_D, y=.80, mode="sub")])
    edge = grp("fly_edge", [dome("o", .095, TAN_D), dome("i", .05, TAN_D, mode="sub"), bx("hem", -3, 3, -1, .93, -3, 3, TAN_D, mode="sub"),
                            bx("above", -3, 3, .97, 3, -3, 3, TAN_D, mode="sub"),
                            cylx("sx", -3, 3, .40, TAN_D, y=.80, mode="sub"), cylz("sz", -3, 3, .40, TAN_D, y=.80, mode="sub")])
    def pt(sx, sz, t, g):
        a = math.radians(t)
        return (sx*(BX+g)*math.cos(a), max((H+g)*math.sin(a), .02), sz*(BZ+g)*math.cos(a))
    PG = .045
    def pole(n, sz):
        pts = [(*pt(-1, -sz, t, PG), .019) for t in range(0, 90, 6)] + [(0, H+PG+.008, 0, .019)] + [(*pt(1, sz, t, PG), .019) for t in range(84, -1, -6)]
        return {"name": n, "points": [P(*q) for q in pts], "color": POLE, "blend": 0, "curvature": 1}
    poles = [pole("pole_a", 1), pole("pole_b", -1), ball("hub", [0, H+PG+.02, 0], [.11, .055, .11], BLK),
             grp("feet", [grp("f", [cyl("foot", P(pt(1, 1, 0, PG)[0], .035, pt(1, 1, 0, PG)[2]), .04, .07, BLK, round=.3)], mirror="x")], mirror="z")]
    clips, ropes, pegs = [], [], []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        for j, t in enumerate((14, 31)):
            clips.append(rod(f"clip{i}{j}", pt(sx, sz, t, PG), pt(sx, sz, t, -.09), .018, BLK))
        a = pt(sx, sz, 37, PG); b = (sx*1.24, .10, sz*1.30)
        ropes.append(rod(f"guy{i}", a, b, .013, "#ece6d4"))
        pegs += [rod(f"peg{i}", (sx*1.23, .12, sz*1.29), (sx*1.29, .012, sz*1.35), .019, POLE), ball(f"eye{i}", P(sx*1.235, .105, sz*1.295), .055, BLK)]
    # back window of mesh and a zip
    mesh = grp("window", [dome("o", .006, "#4a4f45"), dome("i", -.02, "#4a4f45", mode="sub"), oval("w", (0, .82, -1.2), .80, .46, 1.0, "#4a4f45", mode="intersect")])
    bars = grp("bars", [dome("o", .012, TAN_D), dome("i", -.02, TAN_D, mode="sub"), oval("w", (0, .82, -1.2), .80, .46, 1.0, TAN_D, mode="intersect"),
                        grp("gaps", [bx("g", -.5, .5, -.042, .042, -2.5, 0, TAN_D, mode="add")], at=[0, .82, 0], repeat=lin(1, 4, 1, 0, .105, 0), mode="sub")])
    zipper = bx("zip", -.006, .006, DT, 1.6, .0, 2.0, BLK, mode="seam", blend=.016)
    shell[0] = grp("cloth_z", [shell[0], zipper])
    shell += [mesh, bars]
    # door flap rolled and tied at the side of the opening
    def zf(x, y):
        return (BZ)*math.sqrt(max(0, 1-(y/H)**2))
    path = [(x, y, zf(x, y)+.025, r) for x, y, r in ((.55, .09, .06), (.585, .28, .075), (.575, .46, .072), (.50, .68, .064), (.36, .86, .054), (.18, .98, .042), (.02, 1.02, .022))]
    flap = [{"name": "roll", "points": [P(*q) for q in path], "color": GRN, "blend": 0, "curvature": 1},
            {"name": "roll_edge", "points": [P(p[0]-.03, p[1]-.006, p[2]+.035, p[3]*.45) for p in path], "color": TAN, "blend": 0, "curvature": 1}]
    for j, (k, a) in enumerate(((1, 0), (3, 28))):
        x, y, z, r = path[k]
        flap.append(grp(f"tie{j}", [torus("loop", [0, 0, 0], r+.008, .016, BLK, "y")], at=P(x, y, z+.006), rotate=[0, 0, a]))
    layers = {"Synthetic": shell+[fly, edge], "Aluminium_poles": poles+clips+pegs, "Synthetic_flap": flap, "Rope": ropes}
    mats = {"Synthetic": "synthetic", "Aluminium_poles": "aluminium", "Synthetic_flap": "synthetic", "Rope": "rope"}
    parts = {"flap": {"layers": ["Synthetic_flap"], "joint": "hinge", "pivot": [.55, .4, 1.15], "axis": [0, 1, 0]}}
    about = ("Dome tent: two poles crossing at the top in smooth arcs, rounded cloth panels sagging a little between them, green lower walls, bathtub floor, hollow with sleeping mat, pillow and bag, "
             "arched open door with the flap rolled aside and tied, mesh back window, rounded rain fly, clips, guy ropes and pegs.")
    return about, tags("camping_tent", mats, parts), [pk(k, v, .7 if "Alu" not in k else .3, .4 if "Alu" in k else 0) for k, v in layers.items()]

# ====================================================================== BIRTHDAY CAKE (cm)
@design("food/props/food/birthday_cake")
def birthday_cake():
    PINK, PINK_D, CREAM, CREAM_D, BREAD, PLATE, PLATE_B = "#f27ca9", "#d95c8d", "#f9e6d2", "#eccfb4", "#d9a35a", "#f4f2ee", "#8fb7d6"
    rng = random.Random(4)
    plate = [lathe("plate", [0, .8, 0], [[0, -.8], [8.4, -.8], [9.4, -.5], [14.0, .25], [14.6, .55], [14.1, .8], [13.0, .5], [12.0, .2], [0, .2]][:1]+[[8.4, -.79], [9.4, -.55], [14.4, .55]], PLATE)]
    plate = [cyl("foot", [0, .25, 0], 8.5, .5, PLATE, round=.2), lathe("dish", [0, .8, 0], [[9, -.45], [11.5, -.25], [13.6, .1], [14.6, .55]], PLATE),
             cyl("well", [0, 1.55, 0], 12.6, 1.0, PLATE, mode="sub", round=.3), torus("rim_line", [0, 1.28, 0], 13.7, .14, PLATE_B, "y")]
    base = 1.0; top = 10.4; RC = 10.3
    bread = [cyl("sponge", [0, (base+top-1)/2, 0], RC-.5, top-1-base, BREAD, round=.05)]
    cream = [cyl("coat", [0, (base+top-.6)/2, 0], RC, top-.6-base, CREAM, round=.08),
             grp("comb", [torus("l", [0, 0, 0], RC+.02, .09, CREAM_D, "y")], at=[0, 3.4, 0], repeat=lin(1, 3, 1, 0, 1.35, 0), mode="sub")]
    cream = [grp("side", [cream[0], cream[1]])]
    cream += [grp("beads", [oval("b", (0, 0, 0), 2.2, 1.5, 1.9, CREAM, blend=.25), oval("tip", (.5, .45, 0), 1.0, .9, .9, CREAM, blend=.35)], at=[0, base+.55, 0], repeat=rad(32, RC+.15, "y"))]
    # pink icing: a thick cap with drips of different length
    icing = [cyl("cap", [0, top-.2, 0], RC+.42, 1.7, PINK, round=.42)]
    a = 0
    while a < 355:
        ln = rng.uniform(1.0, 5.2); w = rng.uniform(.45, .72); an = math.radians(a)
        x, z = (RC+.05)*math.sin(an), (RC+.05)*math.cos(an)
        icing.append(grp(f"drip{int(a)}", [rod("run", (x, top-.4, z), (x, top-.6-ln, z), w, PINK), ball("end", P(x, top-.6-ln, z), w*2.35, PINK, blend=.35)], blend=.5))
        a += rng.uniform(17, 29)
    # piped rosettes round the top edge
    roses = []
    TY = top+.62
    for i in range(10):
        an = math.radians(i*36+18); x, z = 8.55*math.sin(an), 8.55*math.cos(an)
        kids = [cyl("pad", [0, .1, 0], 1.35, .5, PINK_D, round=.5)]
        for j in range(7):
            b = math.radians(j*360/7+i*11)
            kids.append(oval(f"p{j}", (.78*math.sin(b), .42, .78*math.cos(b)), .72, .8, 1.5, "#f9a8c6", rotate=[0, r5(math.degrees(b)+52), 0], blend=.08))
        kids += [oval("mid", (0, .75, 0), 1.0, 1.2, 1.0, "#fcc3d8", blend=.15), oval("tip", (.12, 1.35, 0), .42, .8, .42, "#fcc3d8", blend=.25)]
        roses.append(grp(f"rose{i}", kids, at=P(x, TY, z)))
    berries = []
    for i in range(10):
        an = math.radians(i*36); x, z = 8.7*math.sin(an), 8.7*math.cos(an)
        berries.append(ball(f"cherry{i}", P(x, TY+.62, z), 1.35, "#c8243c"))
        berries.append(ball(f"dimple{i}", P(x, TY+1.45, z), .55, "#8d1426", mode="sub"))
    # candles with spiral stripes and wicks
    COLS = [("#4aa8e8", "#ffffff"), ("#ffd23f", "#ffffff"), ("#7ccf6b", "#ffffff"), ("#b98ae6", "#ffffff"), ("#ff8a3d", "#ffffff")]
    wax, socks = [], {}
    CH, CR = 6.6, .52
    for i, (c, s) in enumerate(COLS):
        an = math.radians(i*72); x, z = 4.6*math.sin(an), 4.6*math.cos(an)
        y0 = top+.45; y1 = y0+CH
        kids = [cyl("stick", P(x, (y0+y1)/2, z), CR, CH, c, round=.12), ball("cup", P(x, y1+.05, z), [.55, .4, .55], c, mode="sub")]
        for start in (0, 180):
            seg = 22
            for k in range(seg):
                t0, t1 = k/seg, (k+1)/seg
                p = lambda t: (x+(CR-.05)*math.sin(math.radians(start+t*640)), y0+.3+t*(CH-.6), z+(CR-.05)*math.cos(math.radians(start+t*640)))
                if start == 0: kids.append(rod(f"s{k}", p(t0), p(t1), .15, s))
        kids.append(rod("wick", (x, y1-.3, z), (x+.14, y1+.75, z), .13, "#3a2c22"))
        wax.append(grp(f"candle{i}", kids))
        socks[f"flame_{i+1}"] = {"for": "fire", "at": [r5((x+.14)/100), r5((y1+.8)/100), r5(z/100)], "size": .012}
    drops = []
    SPR = ["#4aa8e8", "#ffd23f", "#ffffff", "#7ccf6b", "#b98ae6"]
    n = 0
    while n < 34:
        r = math.sqrt(rng.uniform(0, 1))*7.0; an = rng.uniform(0, 6.283); x, z = r*math.sin(an), r*math.cos(an)
        if any(math.hypot(x-4.6*math.sin(math.radians(i*72)), z-4.6*math.cos(math.radians(i*72))) < 1.0 for i in range(5)): continue
        d = rng.uniform(0, 6.283)
        icing.append(rod(f"sp{n}", (x, top+.66, z), (x+.55*math.sin(d), top+.66, z+.55*math.cos(d)), .17, SPR[n % 5])); n += 1
    mats = {"Ceramic_plate": "ceramic", "Bread": "bread", "Sugar_cream": "sugar", "Sugar_icing": "sugar", "Wax_candles": "wax", "Fruit_berries": "fruit"}
    about = ("Birthday cake: sponge coated in cream with comb lines and a piped bead border, a thick pink icing cap with drips of different length, ten piped rosettes, cherries, sprinkles, "
             "five unlit candles with spiral stripes and wicks, on a footed plate.")
    return about, tags("birthday_cake", mats, sockets=socks), [cm("Ceramic_plate", plate, .2), cm("Bread", bread, .8), cm("Sugar_cream", cream, .5), cm("Sugar_icing", icing+roses, .35),
                                                              cm("Wax_candles", wax, .45), cm("Fruit_berries", berries, .25)]

# ====================================================================== FRENCH FRIES (cm)
@design("food/props/food/french_fries")
def french_fries():
    BLUE, BLUE_L, BLUE_D, WHITE = "#2a6fc4", "#4b8edb", "#1b4d8c", "#eef1f5"
    FR = ["#f2c14e", "#eab13a", "#f6cd62", "#e3a232"]
    HB, BW, BD, TW, TD = 8.2, 5.8, 4.0, 9.4, 6.2
    cone = r5(1-BW/TW)
    def tub(n, g, c, y0, y1, **k):
        w0 = BW+(TW-BW)*y0/HB+2*g; w1 = BW+(TW-BW)*y1/HB+2*g
        d0 = BD+(TD-BD)*y0/HB+2*g
        return box(n, P(0, (y0+y1)/2, 0), P(w1, y1-y0, d0*w1/w0), c, rotate=[180, 0, 0], cone=r5(1-w0/w1), round=.14, **k)
    carton = [tub("outer", 0, BLUE, 0, HB),
              tub("inner", -.28, BLUE_D, .35, HB+1.5, mode="sub"),
              # front scooped low, back higher and curved
              S("cylinder", "front_scoop", [0, HB+2.2, 3.5], [11.0, 7.0, 7.6], BLUE_L, axis="z", mode="sub"),
              S("cylinder", "back_scoop", [0, HB+3.4, -3.5], [12.0, 7.0, 7.6], BLUE_L, axis="z", mode="sub")]
    band = grp("band", [tub("o", .10, WHITE, 0, HB), tub("i", -.15, WHITE, -.5, HB+1, mode="sub"), bx("keep", -9, 9, 2.0, 2.75, -9, 9, WHITE, mode="intersect")])
    band2 = grp("band2", [tub("o", .10, WHITE, 0, HB), tub("i", -.15, WHITE, -.5, HB+1, mode="sub"), bx("keep", -9, 9, 1.2, 1.55, -9, 9, WHITE, mode="intersect")])
    foot = grp("foot", [tub("o", .12, BLUE_D, 0, HB), tub("i", -.15, BLUE_D, -.5, HB+1, mode="sub"), bx("keep", -9, 9, 0, .45, -9, 9, BLUE_D, mode="intersect")])
    rng = random.Random(12)
    fries = []
    k = 0
    for row, z in enumerate((-1.75, -.6, .55, 1.6)):
        n = (7, 7, 7, 6)[row]
        for i in range(n):
            u = -1+2*(i+.5)/n + rng.uniform(-.06, .06)
            x = u*2.7; zz = z+rng.uniform(-.25, .25)
            top = (13.8 if row < 2 else 12.2) - 1.0*abs(u) + rng.uniform(-1.7, 1.1) - (1.2 if row == 3 else 0)
            lean_x = u*rng.uniform(1.2, 3.2) + rng.uniform(-2.0, 2.0); lean_z = (z*rng.uniform(.4, 1.0)) + rng.uniform(-1.5, 1.5)
            a = (x*.75, 1.2, zz*.7); f = (HB-1.2)/(top-1.2)
            bxx = x+lean_x; bz = zz+lean_z
            bxx = a[0]+(max(-3.8, min(3.8, a[0]+(bxx-a[0])*f))-a[0])/f
            bz = a[2]+(max(-2.1, min(2.1, a[2]+(bz-a[2])*f))-a[2])/f
            b = (bxx, top, bz)
            t = rng.uniform(.74, .86); col = FR[k % 4]; yaw = rng.uniform(0, 90)
            pts = [a, b]
            if k % 4 == 1:      # a bent one
                m = tuple(a[j]+(b[j]-a[j])*.62 for j in range(3))
                m = (m[0]-lean_x*.12, m[1], m[2]-.15)
                b = (b[0]+rng.choice((-1, 1))*rng.uniform(1.6, 2.4), b[1]-.9, b[2])
                pts = [a, m, b]
            for s, (p, q) in enumerate(zip(pts, pts[1:])):
                d = [q[j]-p[j] for j in range(3)]; ln = math.sqrt(sum(v*v for v in d))
                rz = -math.degrees(math.atan2(d[0], d[1])); rx = math.degrees(math.asin(d[2]/ln))
                mid = [(p[j]+q[j])/2 for j in range(3)]
                fries.append(box(f"fry{k}_{s}", P(*mid), P(t, ln+(t*.5 if len(pts) > 2 else 0), t), col, rotate=[r5(rx), 0, r5(rz)], round=.22))
            k += 1
    about = ("French fries: about thirty square-cut fries of different length standing and leaning every way, some bent, in a blue carton with thick walls, a scooped front and a higher back, two plain white bands.")
    return about, tags("french_fries", {"Cardboard": "cardboard", "Vegetable": "vegetable"}), [cm("Cardboard", carton+[band, band2, foot], .6), cm("Vegetable", fries, .65)]

# ====================================================================== SUSHI (cm)
@design("food/props/food/sushi")
def sushi():
    RICE, RICE2, RICE3 = "#f6f2e6", "#fffdf4", "#e9e3d2"
    SAL, SAL_D, FAT, PRAWN, PR_ST, TAIL = "#f4763f", "#d95a2a", "#ffd9bd", "#f6d7c2", "#ea6a3c", "#d8432a"
    NORI, NORI_D = "#2e4a36", "#1b2e22"
    rng = random.Random(6)
    rice, fish, weed, veg = [], [], [], []
    def grains(tag, centre, a, b, c, n, ymin=-.25):
        cx, cy, cz = centre; out = []
        for i in range(n):
            yy = 1-(1-ymin)*(i+.5)/n; an = i*2.399963; s = math.sqrt(1-yy*yy)
            u = (s*math.sin(an), yy, s*math.cos(an))
            sq = lambda v: math.copysign(abs(v)**.7, v)
            out.append(oval(f"{tag}{i}", (cx+a*sq(u[0]), cy+b*sq(u[1]), cz+c*sq(u[2])), .66, .36, .40, (RICE, RICE2, RICE3)[i % 3],
                            rotate=[r5(rng.uniform(-30, 30)), r5(rng.uniform(0, 180)), r5(rng.uniform(-30, 30))], blend=.06))
        return out
    def nigiri(tag, x, yaw):
        core = [oval("core", (0, 1.05, 0), 3.0, 2.1, 6.0, RICE, blend=0), box("belly", [0, .72, 0], [2.55, 1.3, 4.7], RICE, round=.7, blend=.35)]
        return grp(tag, core+grains(tag, (0, 1.05, 0), 1.33, .95, 2.75, 70, -.75)+[bx("flat", -4, 4, -2, .04, -5, 5, RICE, mode="sub")], at=[x, 0, 0], rotate=[0, yaw, 0])
    def slab(n, grow, c, **k):
        """A slice draped over the rice: thick in the middle, its ends drooping."""
        g = grow
        return grp(n, [oval("top", (0, 1.68, 0), 3.35+2*g, 1.75+2*g, 6.9+2*g, c),
                       oval("under", (0, .92, 0), 3.3-2*g, 2.1-2*g, 5.6-2*g, c, mode="sub", blend=.15),
                       bx("low", -4, 4, -2, 1.0-g, -6, 6, c, mode="sub", blend=.2)], **k)
    def stripes(tag, c, w, pitch, ang, n):
        return grp(tag, [slab("s", .045, c), grp("cuts", [box("k", [0, 2.2, 0], [7, 3.6, w], c, rotate=[0, ang, 0])], at=[0, 0, 0], repeat=lin(1, 1, n, 0, 0, pitch), mode="intersect")])
    # salmon
    n1 = nigiri("nig_a", -3.3, 4)
    sal = grp("salmon", [slab("meat", 0, SAL), stripes("fat", FAT, .13, .95, 34, 6)], at=[-3.3, 0, 0], rotate=[0, 4, 0])
    # tuna: a deep red slice with thin pale sinews
    n2 = nigiri("nig_b", 0, -3)
    pr = grp("tuna", [slab("meat", 0, "#c22a35"), stripes("sinew", "#e8787c", .07, 1.15, -28, 5)], at=[0, 0, 0], rotate=[0, -3, 0])
    fish += [sal, pr]; rice += [n1, n2]
    # maki standing on its cut face
    MX, MH, MR = 3.7, 2.9, 2.15
    weed = [grp("nori", [cyl("o", [MX, MH/2, 0], MR, MH, NORI, round=.14), cyl("i", [MX, MH/2, 0], MR-.22, MH+1, NORI_D, mode="sub"),
                         box("lap", [MX+MR*.72, MH/2, MR*.69], [.06, MH+.2, .5], NORI_D, rotate=[0, 46, 0], mode="seam", blend=.12)])]
    core = [cyl("rice_core", [MX, (MH-.35)/2+.05, 0], MR-.2, MH-.4, RICE)]
    k = 0
    for ring_r, n in ((1.72, 17), (1.22, 12), (.75, 7)):
        for i in range(n):
            a = 2*math.pi*(i+.3*ring_r)/n
            x, z = MX+ring_r*math.sin(a), ring_r*math.cos(a)
            if ring_r < 1: continue
            core.append(oval(f"mk{k}", (x, MH-.28+rng.uniform(-.05, .05), z), .66, .40, .42, (RICE, RICE2, RICE3)[k % 3],
                             rotate=[r5(rng.uniform(-18, 18)), r5(rng.uniform(0, 180)), r5(rng.uniform(-18, 18))], blend=.05)); k += 1
    hole = bx("fill_hole", MX-1.0, MX+1.0, MH-1.2, MH+1, -.95, .95, RICE3, mode="sub")
    rice.append(grp("maki_rice", core+[hole]))
    fish.append(grp("tuna", [box("t", [MX-.36, MH-.55, -.2], [1.15, 1.0, 1.25], "#e0463f", rotate=[0, 14, 0], round=.3)]))
    veg = [box("avocado", [MX+.52, MH-.58, .18], [.85, .95, 1.35], "#b9d96a", rotate=[0, -10, 0], round=.45),
           box("cucumber", [MX-.3, MH-.56, .68], [1.15, .98, .55], "#6fae4a", rotate=[0, 8, 0], round=.25),
           box("cuke_in", [MX-.3, MH-.05, .68], [.85, .2, .25], "#cfe8a0", rotate=[0, 8, 0], round=.3)]
    mats = {"Rice": "rice", "Fish": "fish", "Seaweed": "seaweed", "Vegetable_filling": "vegetable"}
    t = tags("sushi", mats)
    about = ("Sushi: a salmon nigiri with fat stripes and a tuna nigiri with pale sinews, both slices draped over rice made of flattened grains, and a maki standing on end with nori wrap, rice ring and tuna, avocado and cucumber.")
    return about, t, [cm("Rice", rice, .6, k=.012), cm("Fish", fish, .3, k=.012), cm("Seaweed", weed, .45, k=.012), cm("Vegetable_filling", veg, .4, k=.012)]

# ====================================================================== JELLY BEANS (cm)
@design("food/props/food/jelly_beans")
def jelly_beans():
    GLASS, GLINT, RED, RED_D = "#d3ecf4", "#ffffff", "#d92f2a", "#a81f1d"
    COLS = ["#e8323a", "#f6861f", "#ffd21f", "#4cb648", "#2f7fd8", "#8d48c2", "#f36aa8", "#f6f1e6", "#26a7a0"]
    R = 6.3; rng = random.Random(21)
    prof = [(5.2, 0), (6.1, .35), (R, 1.3), (R, 13.2), (6.0, 14.2), (4.9, 15.2), (4.7, 16.8)]
    def lay_(n, p, c, **k):
        mid = (p[0][1]+p[-1][1])/2
        return lathe(n, [0, r5(mid), 0], [[r5(r), r5(y-mid)] for r, y in p], c, **k)
    glass = [lay_("jar", prof, GLASS), lay_("inside", [(4.6, .8)]+[(r-.55, y) for r, y in prof[2:-1]]+[(4.15, 16.0), (4.15, 17.4)], GLASS, mode="sub"),
             torus("lip", [0, 15.55, 0], 4.82, .28, GLASS, "y")]
    beans = []
    def bean(i, pos, rot):
        col = COLS[(i*4+rng.randrange(3)) % len(COLS)]
        return grp(f"bean{i}", [oval("a", (-.5, 0, 0), 2.05, 1.7, 1.7, col, rotate=[0, 0, -16]), oval("b", (.5, 0, 0), 2.05, 1.7, 1.7, col, rotate=[0, 0, 16], blend=.45)], at=P(*pos), rotate=[r5(v) for v in rot])
    i = 0
    # the wall of beans seen through the glass: rows, each bean turned its own way
    for row in range(9):
        y = 1.6+row*1.43
        rw = R-.62 if y < 13.0 else R-.62-(y-13.0)*.9
        n = int(2*math.pi*rw/2.2)
        for k in range(n):
            a = (k+(row % 2)*.5+rng.uniform(-.14, .14))*360/n
            s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
            rr = rw+rng.uniform(-.06, .05)
            beans.append(bean(i, (rr*s, y+rng.uniform(-.2, .2), rr*c), (0, a, rng.uniform(-90, 90)))); i += 1
    # top of the heap
    for r_, n in ((3.3, 9), (1.7, 5), (0, 1)):
        for k in range(n):
            a = 2*math.pi*k/n+r_
            beans.append(bean(i, (r_*math.sin(a), 13.9+(3.3-r_)*.28+rng.uniform(-.15, .15), r_*math.cos(a)), (rng.uniform(-30, 30), rng.uniform(0, 180), rng.uniform(-30, 30)))); i += 1
    beans.append(cyl("core", [0, 7.4, 0], R-1.2, 12.6, "#c9566a", round=.2))
    lid = [cyl("skirt", [0, 17.55, 0], 5.5, 2.3, RED, round=.16), cyl("hollow", [0, 16.7, 0], 4.75, 2.0, RED_D, mode="sub"),
           grp("grips", [box("g", [0, 0, 0], [.34, 1.9, .34], RED_D, rotate=[0, 45, 0], round=.3)], at=[0, 17.5, 0], repeat=rad(40, 5.5, "y")),
           lay_("top", [(5.2, 18.5), (4.8, 19.0), (3.0, 19.45), (0, 19.6)], RED),
           torus("top_ring", [0, 19.2, 0], 3.7, .2, RED_D, "y"),
           cyl("knob", [0, 19.85, 0], 1.25, .9, RED, round=.5)]
    about = ("Glass jar full of jelly beans: kidney-shaped beans in many colours lying every way, showing just through the glass, a lipped neck and a red screw lid with grip ridges.")
    t = tags("jelly_beans", {"Glass": "clear_glass", "Sugar": "sugar", "Metal_lid": "steel"}, painted=["Metal_lid"])
    return about, t, [cm("Glass", glass, .05, .1), cm("Sugar", beans, .2), cm("Metal_lid", lid, .25, .3)]


# ====================================================================== POTTED FLOWER (cm)
def V3(*v): return [r5(q) for q in v]
def spline(n, pts, c, blend=0, **k): return {"name": n, "points": [V3(*q) for q in pts], "color": c, "blend": blend, "curvature": 1, **k}
@design("everyday/props/nature/potted_flower")
def potted_flower():
    TC, TC_D, TC_L, SOIL, SOIL_L = "#c4683f", "#a2512f", "#d37d52", "#4a3226", "#67493a"
    LEAF, LEAF2, VEIN, STEM = "#3f8a37", "#4d9c40", "#7fbf55", "#4c8c38"
    PET, PET2, PET_D, DISC, GRAIN, GRAIN2 = "#e8416f", "#f56a92", "#c92e5a", "#e59a1e", "#f7c935", "#b86a14"
    rng = random.Random(9)
    pot = [lathe("saucer", [0, 1.3, 0], [[9.8, -1.3], [10.4, -.9], [11.6, .8], [11.8, 1.3]], TC_D),
           cyl("saucer_well", [0, 2.4, 0], 10.7, 2.0, TC, mode="sub", round=.2),
           grp("pot", [lathe("body", [0, 9.0, 0], [[7.0, -7.9], [7.4, -7.0], [9.7, 6.0]], TC),
                       cyl("rim", [0, 16.6, 0], 10.7, 3.6, TC_L, round=.18),
                       cyl("hollow", [0, 17.0, 0], 9.3, 5.0, TC_D, mode="sub", round=.1),
                       torus("groove", [0, 7.0, 0], 8.55, .14, TC_D, "y")])]
    soil = [cyl("earth", [0, 13.6, 0], 8.9, 3.4, SOIL, round=.1)]
    for i in range(34):
        r = 7.9*math.sqrt((i+.5)/34); a = i*2.399963
        soil.append(oval(f"crumb{i}", (r*math.sin(a), 15.15+rng.uniform(-.15, .15), r*math.cos(a)), rng.uniform(1.3, 2.6), rng.uniform(.9, 1.5), rng.uniform(1.2, 2.3), SOIL_L if i % 3 == 0 else SOIL, rotate=[r5(rng.uniform(-20, 20)), r5(rng.uniform(0, 180)), r5(rng.uniform(-20, 20))], blend=.25))
    stem_pts = [(0, 14.5, -.6, .95), (-.7, 21, -1.2, .8), (.3, 28, -1.3, .72), (0, 33.5, -.2, .7), (0, 35.6, .9, .9)]
    leaves = [spline("stem", stem_pts, STEM), spline("bud_stem", [(-.6, 20, -1.1, .55), (-3.6, 25, -.4, .48), (-4.6, 29.5, .2, .48)], STEM, .2),
              oval("bud", (-4.7, 30.8, .3), 2.4, 3.4, 2.4, LEAF, rotate=[0, 0, 12]),
              grp("sepals", [oval("s", (0, 0, 0), .9, 2.6, .9, LEAF2, rotate=[0, 0, 0])], at=[-4.75, 31.6, .3], repeat=rad(5, .9, "y")),
              oval("neck", (0, 35.3, .5), 3.6, 3.0, 3.6, LEAF)]
    def leaf(n, base, yaw, elev, ln, wd, col):
        """Pointed leaf along local +z from its stalk, folded along the midrib, its tip drooping."""
        kids = []
        half = ln/2
        for part, z0, tilt in (("in", ln*.02, 0),):
            R_ = (wd*wd/4+half*half)/wd
            blade = grp("blade", [S("cylinder", "l", [r5(wd/2-R_), 0, half+1.2], [2*R_, 1.0, 2*R_], col),
                                  S("cylinder", "r", [r5(R_-wd/2), 0, half+1.2], [2*R_, 1.0, 2*R_], col, mode="intersect")])
            kids.append(blade)
        kids.append(rod("stalk", (0, 0, -1.5), (0, 0, 2.4), .55, STEM))
        kids.append(rod("midrib", (0, .42, 1.5), (0, .42, ln*.93), .3, VEIN))
        for k, t in enumerate((.3, .48, .66)):
            for sg in (1, -1):
                w = wd*.30*(1-abs(t-.45))
                kids.append(rod(f"v{k}{sg}", (0, .42, 1.2+ln*t), (sg*w, .40, 1.2+ln*(t+.15)), .2, VEIN))
        return grp(n, kids, at=V3(*base), rotate=[r5(-elev), r5(yaw), 0])
    for i, (y, yaw, elev, ln, wd) in enumerate(((18.0, 55, 16, 11.2, 5.6), (18.6, -65, 20, 10.8, 5.3), (19.2, 170, 32, 9.6, 4.8), (23.5, 110, 30, 10.0, 4.8), (24.5, -125, 34, 9.6, 4.6), (27.5, 25, 26, 8.6, 4.1), (29.0, -40, 36, 7.8, 3.8))):
        leaves.append(leaf(f"leaf{i}", (math.sin(math.radians(yaw))*.6-.3, y, math.cos(math.radians(yaw))*.6-1.0), yaw, elev, ln, wd, LEAF if i % 2 else LEAF2))
    # the bloom, facing up and forward
    def petal(n, a, inner, col):
        r0 = 2.6 if inner else 3.0; ln = 6.6 if inner else 8.6; wd = 3.0 if inner else 3.9; el = 24 if inner else 5
        kids = [oval("p", (0, 0, ln/2), wd, 1.25, ln, col), box("root", [0, 0, ln*.2], [wd*.5, .7, ln*.4], PET_D, round=.8, blend=.3),
                rod("groove", (-.42, .62, ln*.2), (-.42, .66, ln*.70), .2, PET_D, mode="sub", blend=.15),
                rod("groove2", (.42, .62, ln*.2), (.42, .66, ln*.70), .2, PET_D, mode="sub", blend=.15)]
        return grp(n, [grp("tip", kids, at=[0, 0, r0-1.4], rotate=[-el, 0, 0])], at=[0, .6 if inner else 0, 0], rotate=[0, r5(a), 0])
    bloom = [petal(f"out{i}", i*360/14+rng.uniform(-3, 3), False, PET if i % 2 else PET2) for i in range(14)]
    bloom += [petal(f"in{i}", i*360/11+13+rng.uniform(-4, 4), True, PET2 if i % 2 else "#fa85a8") for i in range(11)]
    bloom.append(cyl("base", [0, -.1, 0], 3.2, 1.6, PET_D, round=.6))
    bloom.append(oval("disc", (0, 1.25, 0), 7.0, 2.8, 7.0, DISC))
    for i in range(48):
        r = 3.1*math.sqrt((i+.5)/48); a = i*2.399963
        y = 1.25+1.4*math.sqrt(max(0, 1-(r/3.5)**2))
        bloom.append(ball(f"g{i}", V3(r*math.sin(a), y, r*math.cos(a)), .85, GRAIN2 if r < 1.2 else GRAIN))
    flower = [grp("head", bloom, at=[0, 36.3, 1.4], rotate=[42, 0, 0])]
    about = ("Potted flower: one big bloom with two rows of grooved petals round a domed, grained centre, a bent stem with pointed veined leaves and a bud, crumbled soil, a rimmed terracotta pot on its saucer.")
    mats = {"Terracotta": "terracotta", "Soil": "soil", "Leaf": "leaf", "Flower_petals": "flower"}
    return about, tags("potted_flower", mats), [cm("Terracotta", pot, .8), cm("Soil", soil, .95), cm("Leaf", leaves, .65), cm("Flower_petals", flower, .55)]

# ====================================================================== MAPLE LEAF (cm)
def tri(n, a, b, c_, t, col, grow=.05):
    pts = [a, b, c_]
    if (b[0]-a[0])*(c_[1]-a[1])-(b[1]-a[1])*(c_[0]-a[0]) < 0: pts = [a, c_, b]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; B = 60
    kids = [bx("stock", min(xs)-.2, max(xs)+.2, min(ys)-.2, max(ys)+.2, -t/2, t/2, col)]
    for i, (p, q) in enumerate(zip(pts, pts[1:]+pts[:1])):
        du, dv = q[0]-p[0], q[1]-p[1]; l = math.hypot(du, dv); nu, nv = -dv/l, du/l
        u, v = (p[0]+q[0])/2+nu*(B/2-grow), (p[1]+q[1])/2+nv*(B/2-grow)
        kids.append(box(f"e{i}", V3(u, v, 0), [B, B, B], col, rotate=[0, 0, r5(math.degrees(math.atan2(nv, nu)))], mode="intersect"))
    return grp(n, kids)
@design("everyday/props/nature/maple_leaf")
def maple_leaf():
    RED, ORANGE, VEIN, STALK = "#ea4a1e", "#ff8c1c", "#f9a03c", "#a8421f"
    W1, W2, W3 = "#b07a45", "#8a5a30", "#c99359"
    C = (0, 2.0)
    # right half of the outline, counter-clockwise from the foot to the tip
    lower = [(0, -.3), (2.1, -1.0), (3.0, -.7), (5.4, -2.3), (4.9, -.5), (6.2, .2), (4.4, .9)]
    side = [(4.4, .9), (6.6, 2.4), (8.8, 2.3), (8.0, 3.8), (9.9, 5.9), (7.5, 5.6), (7.2, 7.4), (5.3, 5.9), (2.5, 4.8)]
    top = [(2.5, 4.8), (3.0, 7.8), (5.0, 8.8), (3.1, 9.4), (3.1, 11.6), (1.5, 10.8), (0, 14.0)]
    TH = .95
    def lobe(n, pts, rot, veins):
        rel = lambda p: (p[0]-C[0], p[1]-C[1])
        kids = [tri(f"t{i}", (0, 0), rel(a), rel(b), TH, RED, .07) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        sc = .62
        kids += [tri(f"in{i}", (0, 0), tuple(v*sc for v in rel(a)), tuple(v*sc for v in rel(b)), TH+.14, ORANGE, .05) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        for i, (p, q, r0) in enumerate(veins):
            a, b = rel(p), rel(q)
            for sg in (1, -1):
                kids.append(rod(f"v{i}{sg}", (a[0], a[1], sg*(TH/2+.02)), (b[0], b[1], sg*(TH/2-.04)), r0*.55, VEIN))
        return grp(n, kids, at=V3(C[0], C[1], 0), rotate=rot)
    lobes = [lobe("basal", lower, [-9, -4, 0], [((0, 2), (5.0, -1.8), .24), ((2.2, .4), (3.2, -.6), .16), ((2.8, -.1), (5.0, .0), .16)]),
             lobe("side", side, [0, -13, 0], [((0, 2), (9.3, 5.6), .3), ((3.6, 3.4), (8.0, 2.7), .18), ((5.2, 4.1), (6.9, 6.7), .18), ((2.0, 2.8), (5.6, 1.9), .18)]),
             ]
    halves = grp("halves", lobes, mirror="x")
    top_full = []
    rel = lambda p: (p[0]-C[0], p[1]-C[1])
    tp = lobe("top", top, [9, 0, 0], [((.0, 2), (.0, 13.4), .34), ((0, 6.0), (4.4, 8.6), .2), ((0, 8.2), (2.7, 11.1), .18)])
    blade = [halves, grp("top_half", [tp], mirror="x")]
    blade.append(cyl("heart", [0, 2.0, 0], .9, TH+.1, ORANGE, axis="z", round=.3))
    leaves = [grp("blade", blade, at=[0, 7.4, 0]),
              spline("stalk", [(0, 9.8, 0, .55), (0, 7.2, .05, .52), (.35, 4.6, .15, .48), (-.1, 1.6, 0, .55)], STALK)]
    wood = [grp("base", [box("block", [0, 1.1, 0], [10.5, 2.2, 5.0], W1, round=.3),
                         box("step", [0, 2.35, 0], [6.4, .7, 3.4], W3, round=.4),
                         box("groove", [0, .75, 0], [12, .18, 6], W2, mode="seam", blend=.16),
                         grp("grain", [box("g", [0, 2.2, 0], [9.4, .14, .14], W2)], at=[0, 0, 0], repeat=lin(1, 1, 3, 0, 0, 1.45), mode="sub"),
                         torus("socket", [0, 2.68, 0], .85, .22, W2, "y")])]
    about = ("Autumn maple leaf standing in a small wooden base: five pointed, toothed lobes curled a little forward and back, an orange heart in the red blade, raised veins on both faces, a curved stalk.")
    return about, tags("maple_leaf", {"Leaf": "leaf", "Wood": "wood"}), [cm("Leaf", leaves, .6), cm("Wood", wood, .7)]

# ====================================================================== CORAL
@design("everyday/props/nature/coral")
def coral():
    PINK, PINK_L, ORG, ORG_L, PUR, PUR_L, YEL, YEL_D = "#e9567c", "#f794ab", "#f07a24", "#f9a84a", "#8a4bb8", "#b07ad8", "#f0c233", "#c3901c"
    R1, R2, R3, R4 = "#7d746c", "#948a7e", "#685f59", "#a89c8a"
    rng = random.Random(17)
    rock = [oval("core", (0, .06, 0), 1.0, .36, .72, R1),
            oval("l1", (-.32, .10, .10), .46, .30, .42, R2, blend=.05), oval("l2", (.34, .07, .12), .48, .24, .40, R3, blend=.05),
            oval("l3", (.10, .12, -.20), .55, .32, .36, R2, blend=.05), oval("l4", (-.12, .05, .26), .42, .22, .30, R4, blend=.04)]
    for i in range(14):
        a = i*2.399963; r = .42+.1*rng.random()
        rock.append(oval(f"stone{i}", (r*math.sin(a)*1.1, rng.uniform(.0, .08), r*math.cos(a)*.75), rng.uniform(.14, .24), rng.uniform(.09, .15), rng.uniform(.13, .2), (R1, R2, R3, R4)[i % 4], rotate=[r5(rng.uniform(-30, 30)), r5(rng.uniform(0, 180)), r5(rng.uniform(-30, 30))], blend=.025))
    for i in range(26):
        u, a = rng.uniform(.25, .9), rng.uniform(0, 6.28)
        x, z = .48*u*math.sin(a), .34*u*math.cos(a)
        rock.append(ball(f"pit{i}", V3(x, .06+.18*math.sqrt(max(0, 1-(x/.5)**2-(z/.36)**2)), z), rng.uniform(.025, .055), R3, mode="sub", blend=.015))
    for i in range(9):
        a = i*40+rng.uniform(-12, 12); s_, c_ = math.sin(math.radians(a)), math.cos(math.radians(a))
        rock.append(box(f"facet{i}", V3(.80*s_, .27+rng.uniform(-.02, .05), .62*c_), [.42, .42, .42], (R2, R1, R4)[i % 3], rotate=[r5(rng.uniform(-30, 30)), r5(a+rng.uniform(-20, 20)), r5(rng.uniform(-30, 30))], mode="sub", blend=.07))
    rock.append(bx("floor", -1, 1, -1, 0, -1, 1, R3, mode="sub"))
    corals = []
    def norm(v):
        l = math.sqrt(sum(x*x for x in v)); return [x/l for x in v]
    def branch(n, p, d, ln, r, depth, col, tip, out, zs=1.0):
        d = norm(d)
        bend = [rng.uniform(-.25, .25), rng.uniform(0, .25), rng.uniform(-.25, .25)*zs]
        m = [p[i]+d[i]*ln*.5+bend[i]*ln*.22 for i in range(3)]
        d2 = norm([d[0]+bend[0]*.5, d[1]+bend[1]+.2, d[2]+bend[2]*.5])
        q = [m[i]+d2[i]*ln*.5 for i in range(3)]
        out.append(spline(n, [(*p, r*1.08), (*m, r*.95), (*q, r*.86)], col, .022))
        if depth == 0:
            out.append(ball(n+"t", V3(*q), r*1.96, tip, blend=.012)); return
        side = norm([rng.uniform(-1, 1), rng.uniform(-.1, .4), rng.uniform(-1, 1)*zs])
        for k, sg in enumerate((1, -1)):
            nd = [d2[i]+sg*side[i]*rng.uniform(.55, .8) for i in range(3)]
            nd[1] = max(nd[1], .15)
            branch(f"{n}{k}", q, nd, ln*rng.uniform(.68, .86), r*.82, depth-1-(1 if k and depth > 1 and rng.random() < .3 else 0), col, tip, out, zs)
    # pink staghorn, the tallest, behind the middle
    st = []
    for i, d in enumerate(((-.5, 1, .15), (.1, 1, -.1), (.55, .9, .2))):
        branch(f"pk{i}", [-.02+.05*(i-1), .18, -.10], d, .26, .046, 2, PINK, PINK_L, st)
    corals.append(grp("staghorn", st))
    # orange tube sponges / fingers to the right front
    fg = []
    for i, (x, z, h, lx_, lz) in enumerate(((.30, .12, .30, .05, .02), (.40, .06, .42, .10, -.02), (.34, -.04, .36, .0, -.05), (.45, .16, .22, .12, .07), (.24, .05, .22, -.05, .06), (.42, -.08, .26, .12, -.08))):
        r = .048 if h > .25 else .042
        fg.append(spline(f"tube{i}", [(x, .08, z, r*.9), (x+lx_*.35, .08+h*.55, z+lz*.35, r*.88), (x+lx_, .10+h, z+lz, r*1.08)], ORG, .02))
        fg.append(torus(f"lip{i}", [x+lx_, .10+h+.012, z+lz], r*.82, r*.32, ORG_L, "y"))
        fg.append(cyl(f"mouth{i}", V3(x+lx_, .10+h+.02, z+lz), r*.62, .12, "#8c3a10", mode="sub", round=.2))
    corals.append(grp("tubes", fg))
    # purple sea fan to the left, flat in a plane turned a little
    fan = [spline("trunk", [(0, -.06, 0, .045), (0, .10, 0, .030)], PUR)]
    ends = []
    def fb(n, a, p, ln, r, depth):
        q = [p[0]+ln*math.sin(a), p[1]+ln*math.cos(a), 0]
        m = [(p[0]+q[0])/2+rng.uniform(-.015, .015), (p[1]+q[1])/2, 0]
        fan.append(spline(n, [(*p, r), (*m, r*.93), (*q, r*.87)], PUR, .012))
        if depth == 0:
            fan.append(ball(n+"t", V3(*q), r*2.2, PUR_L, blend=.008)); return
        for k, sg in enumerate((1, -1)):
            fb(f"{n}{k}", a*.8+sg*rng.uniform(.3, .45), q, ln*.84, r*.85, depth-1)
    for i, a in enumerate((-.7, 0, .7)):
        fb(f"f{i}", a, [0, .09, 0], .13, .021, 2)
    for k, (rr_, a0, a1) in enumerate(((.17, -.95, .95), (.27, -.85, .85))):
        pts = [(rr_*math.sin(a0+(a1-a0)*j/6), .09+rr_*math.cos(a0+(a1-a0)*j/6)+(.012 if j % 2 else -.008), 0, .0115) for j in range(7)]
        fan.append(spline(f"web{k}", pts, PUR_L, .008))
    corals.append(grp("fan", fan, at=[-.34, .20, -.04], rotate=[0, 24, 8]))
    # low orange antler at the back right
    lo = []
    for i, d in enumerate(((.4, 1, -.5), (-.3, 1, -.6))):
        branch(f"og{i}", [.22, .14, -.18], d, .17, .033, 2, ORG, ORG_L, lo)
    corals.append(grp("antler", lo))
    # yellow brain coral in front, winding grooves over the dome
    cx_, cy, cz = -.10, .17, .24; RX, RY, RZ = .19, .15, .17
    brain = [oval("dome", (cx_, cy, cz), 2*RX, 2*RY, 2*RZ, YEL)]
    def surf(x, z): 
        u = 1-((x)/RX)**2-((z)/RZ)**2
        return (cx_+x, cy+RY*math.sqrt(max(.03, u)), cz+z)
    for i in range(9):
        z0 = -.15+i*.0375
        half = RX*math.sqrt(max(.05, 1-(z0/RZ)**2))*.97
        pts = []
        for j in range(9):
            x = -half+2*half*j/8
            z = z0+.017*math.sin(j*2.2+i*1.9)+rng.uniform(-.005, .005)
            if (x/RX)**2+(z/RZ)**2 > .97: z *= .9
            pts.append((*surf(x, z), .0105))
        brain.append(spline(f"groove{i}", pts, YEL_D, .007, mode="sub"))
    brain.append(bx("flat", -1, 1, -.5, .05, -1, 1, YEL_D, mode="sub"))
    corals.append(grp("brain", brain))
    corals.append(bx("floor", -1, 1, -1, .02, -1, 1, PINK, mode="sub"))
    about = ("Coral clump on a pitted rock: pink staghorn forking with rounded tips, a cluster of orange tube corals with hollow mouths, a purple sea fan, a low orange antler coral and a yellow brain coral with winding grooves.")
    return about, tags("coral", {"Limestone": "limestone", "Stone": "stone"}), [pk("Limestone", corals, .65), pk("Stone", rock, .9)]

# ====================================================================== BOOMERANG
@design("everyday/props/toys/boomerang")
def boomerang():
    WOOD, DARK, CREAM, RED, TEAL = "#b9773c", "#6b3d1c", "#f1dfb6", "#c2402c", "#2f8a86"
    TA, E, TB = (-.215, .10), (-.005, -.125), (.225, .075)
    def along(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
    path = [along(TA, E, .62*i/14) for i in range(14)]
    p0, p1 = along(TA, E, .62), along(TB, E, .62)
    for i in range(20):
        t = i/20
        path.append(tuple((1-t)**2*p0[j]+2*t*(1-t)*E[j]+t*t*p1[j] for j in range(2)))
    path += [along(E, TB, .38+.62*i/14) for i in range(15)]
    dist = [0]
    for a, b in zip(path, path[1:]): dist.append(dist[-1]+math.dist(a, b))
    fine, fd = [], []
    for k, (a, b) in enumerate(zip(path, path[1:])):
        m = max(1, int(math.dist(a, b)/.0075)+1)
        for i in range(m):
            fine.append(along(a, b, i/m)); fd.append(dist[k]+(dist[k+1]-dist[k])*i/m)
    fine.append(path[-1]); fd.append(dist[-1]); L_ = dist[-1]
    W = lambda s: .046+.012*math.sin(math.pi*s/L_)
    TT = .0095
    def disc(i, g, col, n):
        w = W(fd[i])+2*g
        return oval(n, (fine[i][0], .0006, fine[i][1]), w, 2*(TT+g), w, col, blend=.004)
    body = [disc(i, 0, WOOD, f"d{i}") for i in range(len(fine))]
    def band(n, s0, s1, col, g):
        i0 = min(range(len(fine)), key=lambda i: abs(fd[i]-(s0+s1)/2))
        (x0, z0), (x1, z1) = fine[max(0, i0-1)], fine[min(len(fine)-1, i0+1)]
        yaw = math.degrees(math.atan2(x1-x0, z1-z0))
        near = [disc(i, g, col, f"b{i}") for i in range(len(fine)) if abs(fd[i]-fd[i0]) < .045]
        near.append(box("cut", [r5(fine[i0][0]), 0, r5(fine[i0][1])], [.09, .06, r5(s1-s0)], col, rotate=[0, r5(yaw), 0], mode="intersect"))
        return grp(n, near)
    for k, s in enumerate((.045, L_-.045)):
        sg = 1 if k == 0 else -1
        for j, (off, wid, col) in enumerate(((0, .020, RED), (.022, .007, CREAM), (.033, .012, TEAL), (.048, .007, DARK))):
            c_ = s+sg*off
            body.append(band(f"stripe{k}{j}", c_-wid/2, c_+wid/2, col, .0005+.0001*j))
    body.append(band("elbow_a", L_/2-.040, L_/2-.031, DARK, .0005))
    body.append(band("elbow_b", L_/2+.031, L_/2+.040, DARK, .0005))
    body.append(bx("flat", -.5, .5, -.2, 0, -.5, .5, DARK, mode="sub"))
    about = ("Wooden boomerang: a bent wing with an aerofoil section, flat below and domed above, rounded tips, flush painted stripes near both ends and two thin rings at the elbow.")
    return about, tags("boomerang", {"Plywood": "plywood"}), [pk("Plywood", body, .45)]

# ====================================================================== FLYSWATTER (cm)
@design("everyday/props/household/flyswatter")
def flyswatter():
    GR, GR_D, BL, BL_D, ST = "#46b04a", "#2e8234", "#2b6fd0", "#1c4c96", "#aeb6bf"
    PY, PW, PH = 37.6, 13.0, 13.6
    y0, y1 = PY-PH/2, PY+PH/2
    paddle = [box("plate", [0, PY, 0], [PW, PH, .9], GR, round=0),
              ]
    def rsq(n, w, h, t, r, col, **k):
        return grp(n, [bx("v", -w/2+r, w/2-r, -h/2, h/2, -t/2, t/2, col), bx("h", -w/2, w/2, -h/2+r, h/2-r, -t/2, t/2, col),
                       grp("corner", [cylz("c", -t/2, t/2, r, col, x=w/2-r, y=h/2-r)], mirror="xy")], at=[0, PY, 0], **k)
    plate = [rsq("face", PW, PH, .8, 2.4, GR),
             grp("holes", [box("h", [0, 0, 0], [.95, .95, 4], GR_D, round=0)], at=[0, PY+.1, 0], repeat=lin(7, 7, 1, 1.5, 1.55, 0), mode="sub"),
             grp("rim", [rsq("o", PW+.1, PH+.1, 1.25, 2.45, GR), rsq("i", PW-1.7, PH-1.7, 3, 1.7, GR, mode="sub")]),
             grp("neck_tab", [tri("a", (-3.0, y0+.15), (3.0, y0+.15), (.9, y0-2.6), .86, GR), tri("b", (-3.0, y0+.15), (.9, y0-2.6), (-.9, y0-2.6), .86, GR),
                              bx("s", -.95, .95, y0-4.0, y0-1.8, -.62, .62, GR, round=.5, blend=.7)])]
    neck = []
    for k, ph in enumerate((0, math.pi)):
        pts = [(math.sin(ph+i*math.pi/4)*.42, 23.6+i*(y0-3.0-23.6)/24, math.cos(ph+i*math.pi/4)*.42) for i in range(25)]
        neck += [rod(f"w{k}_{i}", a, b, .34, ST) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    neck += [cyl("ferrule", [0, 23.8, 0], .98, 1.8, ST, round=.25), cyl("ferrule2", [0, y0-3.4, 0], .9, 1.3, ST, round=.3)]
    handle = [cyl("shaft", [0, 17.0, 0], .66, 13.4, BL, round=.3),
              lathe("grip", [0, 8.5, 0], [[.7, -4.6], [1.25, -3.8], [1.05, -1.0], [1.3, 2.6], [1.1, 3.9], [.68, 4.6]], BL),
              grp("ridges", [torus("r", [0, 0, 0], 1.22, .17, BL_D, "y")], at=[0, 8.5, 0], repeat=lin(1, 5, 1, 0, 1.2, 0), mode="sub"),
              cyl("collar", [0, 23.0, 0], .92, .8, BL_D, round=.3),
              torus("loop", [0, 2.1, 0], 1.55, .55, BL, "z"), cyl("root", [0, 3.9, 0], .9, .9, BL_D, round=.3)]
    about = ("Fly swatter: square green paddle with rounded corners, a raised rim and rows of square holes, a twisted steel wire neck with ferrules, a long thin blue handle with a ridged grip and a hanging loop.")
    mats = {"Plastic": "plastic", "Steel": "steel"}
    return about, tags("flyswatter", mats), [cm("Plastic", plate+handle, .35), cm("Steel", neck, .3, .5)]

# ====================================================================== FRISBEE (cm)
@design("everyday/props/toys/frisbee")
def frisbee():
    OR, OR_D, OR_L = "#f47a1f", "#c95a0e", "#ff9642"
    disc = [lathe("shell", [0, 2.0, 0], [[13.1, -2.0], [13.65, -1.5], [13.75, -.4], [13.6, .7], [13.1, 1.55], [12.25, 1.8], [11.45, 1.4], [11.0, .9], [8.0, 1.2], [4.0, 1.4], [0, 1.5]][::1], OR)]
    disc[0]["profile"] = sorted(disc[0]["profile"], key=lambda q: q[1])
    disc = [grp("shell", [cyl("body", [0, 1.6, 0], 13.7, 3.2, OR, round=.06)])]
    def turned(n, pts, c, **k):
        """Solid of revolution from (r, y) rings, built from a lathe whose heights rise."""
        mid = (pts[0][1]+pts[-1][1])/2
        return lathe(n, [0, r5(mid), 0], [[r, r5(y-mid)] for r, y in pts], c, **k)
    dish = turned("dish", [(12.9, 0), (13.6, .45), (13.75, 1.4), (13.5, 2.5), (13.0, 3.1)], OR)
    crown = turned("crown", [(11.7, 3.4), (8.0, 3.85), (4.0, 4.1), (0, 4.2)], OR)
    disc = [dish, cyl("fill", [0, 1.5, 0], 12.9, 3.0, OR), cyl("top_clear", [0, 4.4, 0], 11.6, 2.7, OR, mode="sub"),
            cyl("lip_in", [0, 3.9, 0], 13.2, 1.3, OR, mode="sub"), cyl("deck", [0, 2.9, 0], 11.7, 1.02, OR), crown,
            torus("bead", [0, 2.95, 0], 12.35, .72, OR, "y"),
            turned("hollow", [(12.3, -1.0), (12.3, 1.4), (11.6, 2.0), (8.0, 2.4), (4.0, 2.65), (0, 2.75)], OR_D, mode="sub")]
    for i, r in enumerate((9.9, 9.1, 8.3, 7.5)):
        u = [(0, 4.2), (4.0, 4.1), (8.0, 3.85), (11.7, 3.4)]
        y = next(a[1]+(b[1]-a[1])*(r-a[0])/(b[0]-a[0]) for a, b in zip(u, u[1:]) if a[0] <= r <= b[0])
        disc.append(torus(f"ring{i}", [0, y+.04, 0], r, .15, OR_L, "y")); disc[-1]["mode"] = "sub"
    disc.append(torus("centre_ring", [0, 4.17, 0], 3.2, .15, OR_D, "y")); disc[-1]["mode"] = "sub"
    about = ("Orange flying disc: a shallow domed top with fine concentric rings, a rounded rolled rim, hollow underneath.")
    return about, tags("frisbee", {"Plastic": "plastic"}), [cm("Plastic", disc, .3)]


def count(l): return sum(count(s["children"]) if "children" in s else 1 for s in l)
def write(name):
    c, fn = FUN[name]
    about, tg, layers = fn()
    p = ROOT/DIRS[name]/"candidates"/f"{c}.json"
    p.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float), encoding="utf-8")
    print(name, c, sum(count(l["shapes"]) for l in layers), "shapes")

if __name__ == "__main__":
    for n in sys.argv[1:]: write(n)
