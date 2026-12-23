"""KR03, Korean props: drums, zither, burner, lantern, candlestick, gong, clothing.
Usage: python tools/designs/kr03.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl


def R(v): return [round(float(x), 4) for x in v]
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": 0, **k}
def cr(pts, m=20):
    """Catmull-Rom through (radius, height) points, resampled to m points with rising heights: a smooth lathe profile."""
    q = [pts[0], *pts, pts[-1]]; out = []
    n = len(pts)-1
    for j in range(m):
        u = j/(m-1)*n; i = min(int(u), n-1); t = u-i; a, b, c, d = q[i:i+4]
        out.append([.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)])
    keep = [out[0]]
    for p in out[1:]:
        if p[1] > keep[-1][1]+.001: keep.append(p)
    return [[round(max(0, r), 4), round(y, 4)] for r, y in keep]
def spec(about, is_, aka, mount, layers, lt, **k):
    return about, {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": lt, **k}, layers


# ---------------------------------------------------------------- janggu
def drum_janggu():
    W, WD, H, HD, C, LE = "#7d3f24", "#5a2b18", "#e0cb9c", "#b89a66", "#c9ab72", "#6d3a22"
    cy, X = .238, .285
    half = [(.048, 0), (.052, .03), (.085, .06), (.135, .095), (.158, .14), (.160, .19), (.150, .235), (.140, .285)]
    prof = [[r, -y] for r, y in half[:0:-1]] + [[r, y] for r, y in half]
    wood = [lathe("body", [0, cy, 0], prof, W, axis="x"),
            cyl("knob", [0, cy, 0], .078, .05, W, axis="x", round=.5, blend=.012),
            grp("turnings", [cyl("o", [0, 0, 0], .3, .012, WD, axis="x"), cyl("i", [0, 0, 0], .1535, .1, WD, axis="x", mode="sub")], at=[.165, cy, 0], mirror="x", mode="sub")]
    skin = [grp("head", [cyl("hoop", [X, cy, 0], .228, .03, HD, axis="x", round=.35),
                         cyl("face", [X+.012, cy, 0], .205, .022, H, axis="x", round=.2),
                         cyl("dish", [X+.033, cy, 0], .165, .022, "#ead9b0", axis="x", mode="sub")], mirror="x")]
    def P(side, a): return (side*(X+.006), cy+.218*math.cos(a), .218*math.sin(a))
    cords, sleeves, hooks = [], [], []
    for i in range(6):
        a = math.radians(i*60+8)
        for j, b in enumerate((a-math.radians(30), a+math.radians(30))):
            p, q = P(1, a), P(-1, b)
            cords.append(rod(f"cord{i}_{j}", p, q, .0075, C))
            if j == 0:
                m = [(u+v)/2 for u, v in zip(p, q)]; d = [(v-u)*.055 for u, v in zip(p, q)]
                sleeves.append(rod(f"sleeve{i}", [u-v for u, v in zip(m, d)], [u+v for u, v in zip(m, d)], .0155, LE, round=.3))
        for side, t in ((1, a), (-1, a+math.radians(30))):
            hooks.append(ball(f"hook{i}_{side}", list(P(side, t)), .03, "#3b302a"))
    return spec("Janggu lying on its two heads' hoops, waist along x. Mass: a turned lathe body (two bowls, narrow waist) with a knob. Cut: turned grooves. "
                "Added: two wide hoop heads (mirrored) with sunk skins, 12 laced cords in a zigzag, leather tension sleeves, iron hooks.",
                "drum", ["janggu", "hourglass drum", "korean drum"], "ground",
                [L("Wood", wood, .35), L("Rawhide", skin, .75), L("Rope", cords, .9), L("Leather", sleeves, .7), L("Metal", hooks, .4, 1)],
                {"Wood": {"material": "lumber", "finish": ["lacquered"], "hollow": True}, "Rawhide": {"material": "rawhide"},
                 "Rope": {"material": "rope"}, "Leather": {"material": "leather"}, "Metal": {"material": "iron"}})


# ---------------------------------------------------------------- buk
def drum_buk():
    W, WD, H, HD, C, B = "#9a5a2c", "#5f3218", "#e2cda0", "#b59762", "#5a3522", "#8a6d3a"
    cy, Z = .268, .13
    prof = cr([(.212, -.13), (.236, -.075), (.246, 0), (.236, .075), (.212, .13)], 17)
    wood = [lathe("barrel", [0, cy, 0], prof, W, axis="z"),
            box("stave", [0, cy, 0], [.006, .6, .4], WD, mode="seam", blend=.004, repeat=rad(7, 0, "z"))]
    skin = [grp("head", [cyl("wrap", [0, cy, Z], .252, .036, HD, axis="z", round=.4),
                         cyl("face", [0, cy, Z+.01], .228, .03, H, axis="z", round=.2),
                         cyl("groove_o", [0, cy, Z+.03], .203, .012, HD, axis="z", mode="sub")], mirror="z"),
            cyl("centre", [0, cy, Z+.019], .196, .006, H, axis="z", mirror="z")]
    def P(z, a): return (.257*math.cos(a), cy+.257*math.sin(a), z)
    n = 11; cords = []
    for i in range(n):
        a = -math.pi/2+i*2*math.pi/n; b = a+math.pi/n; c = a+2*math.pi/n
        cords += [rod(f"up{i}", P(Z-.008, a), P(-Z+.008, b), .0078, C), rod(f"dn{i}", P(-Z+.008, b), P(Z-.008, c), .0078, C)]
    pegs = [grp(f"pegs{s}", [ball("peg", [0, 0, 0], .026, B)], at=[0, cy, s*(Z+.022)], repeat=rad(18, .236, "z")) for s in (1, -1)]
    ringb = [grp("pull", [cyl("o", [0, 0, 0], .046, .014, B, axis="x"), cyl("i", [0, 0, 0], .030, .05, B, axis="x", mode="sub")], at=[.256, cy-.02, 0], mirror="x"),
             ball("boss", [.245, cy+.022, 0], .034, B, mirror="x")]
    return spec("Buk barrel drum standing on its laced rims, a head facing front. Mass: a lathe barrel. Cut: stave joints, a groove round each skin. "
                "Added: two hide heads wrapped over the rims (mirrored), zigzag rope lacing, rings of brass tacks, two ring pulls.",
                "drum", ["buk", "barrel drum", "korean drum"], "ground",
                [L("Wood", wood, .35), L("Rawhide", skin, .75), L("Rope", cords, .9), L("Brass", pegs+ringb, .3, 1)],
                {"Wood": {"material": "lumber", "finish": ["varnished"], "hollow": True}, "Rawhide": {"material": "rawhide"},
                 "Rope": {"material": "rope"}, "Brass": {"material": "brass"}})


# ---------------------------------------------------------------- gayageum
def zither_gayageum():
    W, WD, T, S_, BR, RD = "#9c5a30", "#52261a", "#b9814a", "#eee4c4", "#5a2a18", "#a63a2b"
    top = .15
    board = grp("board", [box("slab", [0, .105, 0], [1.5, .09, .36], W, round=.08),
                          cyl("crown", [0, top-.5, 0], .5, 1.6, W, axis="x", mode="intersect")])
    wood = [board,
            box("soundboard_line", [0, top, .148], [1.40, .1, .008], WD, mode="seam", blend=.006, mirror="z"),
            box("foot_tail", [-.55, .034, 0], [.07, .068, .30], WD, round=.15),
            box("foot_head", [.55, .034, 0], [.07, .068, .30], WD, round=.15),
            # head end: dark cap, bridge and tuning pegs
            box("head_cap", [.708, .112, 0], [.09, .10, .375], WD, round=.3),
            cyl("head_bridge", [.60, .156, 0], .024, .35, WD, axis="z", round=.2),
            # tail end: the curved ram's-ear end
            cyl("tail_roll", [-.71, .135, 0], .055, .385, WD, axis="z", round=.3),
            cyl("tail_bore", [-.71, .135, 0], .022, .5, "#2b140d", axis="z", mode="sub"),
            cyl("tail_bridge", [-.615, .155, 0], .022, .35, WD, axis="z", round=.2)]
    zs = [-.125+i*.05 for i in range(6)]
    strings, bridges, knots = [], [], []
    for i, z in enumerate(zs):
        x = .30-.155*i                       # movable bridges march diagonally
        h = .232
        bridges.append(grp(f"anjok{i}", [box("leg", [0, .178, 0], [.075, .07, .026], BR, cone=.6),
                                         box("gap", [0, .14, 0], [.032, .036, .06], BR, mode="sub"),
                                         box("cap", [0, .218, 0], [.024, .022, .03], "#dccfae", round=.3)], at=[x, 0, z]))
        strings += [rod(f"a{i}", (-.69, .185, z), (-.615, .180, z), .0075, S_), rod(f"b{i}", (-.615, .180, z), (x, h, z), .0075, S_),
                    rod(f"c{i}", (x, h, z), (.60, .183, z), .0075, S_), rod(f"d{i}", (.60, .183, z), (.668, .158, z), .0075, S_)]
        knots += [ball(f"knot{i}", [.645 if i % 2 else .675, .165, z], [.042, .036, .036], BR), ball(f"peg{i}", [.70, .168, z], [.026, .05, .026], "#dccfae")]
    silk = [spl("tassel_cord", [(.62, .12, .172, .011), (.63, .10, .195, .011), (.63, .08, .200, .011)], RD),
            lathe("tassel", [.63, .048, .200], [[0, -.048], [.028, -.044], [.020, -.005], [.010, .02], [.018, .032], [0, .045]], RD)]
    return spec("Gayageum lying on its two feet, long side along x. Mass: a long board with a crowned top (slab cut by a big cylinder). Cut: side seams, hollow tail roll. "
                "Added: feet, head cap, two fixed bridges, the rolled tail end, six movable goose-foot bridges set diagonally, six chunky strings (for twelve), knots, pegs, a tassel.",
                "zither", ["gayageum", "string instrument", "korean harp"], "ground",
                [L("Wood", wood, .4), L("Wood_bridges", bridges+knots, .5), L("Silk", strings, .6), L("Silk_tassel", silk, .8)],
                {"Wood": {"material": "lumber", "finish": ["varnished"]}, "Wood_bridges": {"material": "lumber"},
                 "Silk": {"material": "silk"}, "Silk_tassel": {"material": "silk"}})


# ---------------------------------------------------------------- incense burner
def incense_burner_brass():
    B, BD, BL = "#b08d3f", "#6f5522", "#c6a452"
    body = [lathe("bowl", [0, 0, 0], cr([(.001, .062), (.075, .070), (.115, .10), (.128, .14), (.118, .175), (.103, .192), (.102, .205)], 18), B),
            cyl("lip", [0, .207, 0], .128, .016, BL, round=.4),
            cyl("band", [0, .148, 0], .1305, .010, BL, round=.4),
            cyl("mouth", [0, .22, 0], .092, .09, BD, mode="sub")]
    legs = grp("legs", [spl("leg", [(0, .098, -.014, .030), (0, .066, .018, .027), (0, .034, .012, .017), (0, .016, .020, .019)], B),
                        ball("knee", [0, .090, .006], [.058, .05, .05], BL, blend=.008),
                        ball("toe", [0, .014, .028], [.046, .028, .05], B, blend=.006)], at=[0, 0, 0], repeat=rad(3, .092))
    handles = grp("handle", [ball("mask", [.128, .152, 0], [.040, .052, .058], BL),
                             ball("ear", [.132, .178, .018], [.018, .022, .018], BL),
                             ball("ear2", [.132, .178, -.018], [.018, .022, .018], BL),
                             grp("ring", [cyl("o", [0, 0, 0], .040, .013, B, axis="x", round=.4), cyl("i", [0, 0, 0], .027, .05, B, axis="x", mode="sub")], at=[.149, .116, 0])], mirror="x")
    lid = [lathe("dome", [0, 0, 0], cr([(.110, .214), (.113, .228), (.102, .252), (.078, .272), (.046, .285), (.001, .290)], 16), B),
           cyl("flange", [0, .219, 0], .119, .012, BL, round=.4),
           cyl("collar", [0, .288, 0], .034, .014, BL, round=.3),
           lathe("finial", [0, 0, 0], [[.016, .290], [.012, .305], [.025, .319], [.026, .330], [.017, .343], [.005, .356], [0, .362]], BL),
           grp("holes", [ball("hole", [0, 0, 0], [.028, .034, .09], "#241a0c")], at=[0, .254, 0], repeat=rad(9, .088), mode="sub")]
    return spec("Brass incense burner on three curved legs. Mass: a turned bulbous bowl and a domed lid (lathes). Cut: the open mouth, a ring of pierced holes. "
                "Added: legs (radial), lip and belly bands, two lion-mask ring handles (mirrored), lid flange and lotus-bud knob.",
                "incense_burner", ["censer", "incense pot", "brazier"], "surface",
                [L("Brass", body+[legs, handles], .3, 1), L("Brass_lid", lid, .3, 1)],
                {"Brass": {"material": "brass", "hollow": True}, "Brass_lid": {"material": "brass"}},
                sockets={"smoke": {"for": "smoke", "at": [0, .27, .1], "size": .03}},
                parts={"lid": {"layers": ["Brass_lid"], "joint": "loose"}})


# ---------------------------------------------------------------- stone lantern
def lantern_stone():
    C, CL, CD = "#9c9a8f", "#aeac9f", "#6c6a62"
    def oct_(n, y, r, h, c=C, **k): return S("polygon", n, [0, y, 0], [2*r, h, 2*r], c, points=8, **k)
    def petals(n, y, rr, sy, c=CL): return grp(n, [ball("petal", [0, 0, 0], [.17, sy, .12], c)], at=[0, y, 0], repeat=rad(8, rr))
    st = [oct_("step", .09, .50, .18, CD), oct_("step2", .22, .43, .10),
          petals("low_lotus", .29, .27, .14), oct_("base_drum", .34, .25, .14),
          oct_("shaft", .76, .165, .78), oct_("shaft_ring_lo", .43, .20, .08, CL), oct_("shaft_ring_mid", .76, .185, .06, CL), oct_("shaft_ring_hi", 1.11, .20, .08, CL),
          petals("up_lotus", 1.19, .25, .15), oct_("table", 1.27, .38, .12, CL),
          grp("fire_box", [oct_("shell", 1.53, .28, .42), oct_("chamber", 1.53, .19, .30, CD, mode="sub"),
                           box("window_z", [0, 1.53, 0], [.17, .24, .8], CD, mode="sub"), box("window_x", [0, 1.53, 0], [.8, .24, .17], CD, mode="sub")]),
          grp("roof", [lathe("sweep", [0, 0, 0], cr([(.56, 1.72), (.54, 1.76), (.38, 1.82), (.24, 1.90), (.17, 2.00), (.15, 2.02)], 16), C),
                       oct_("eight", 1.87, .55, .6, C, mode="intersect")]),
          grp("eave_tips", [ball("tip", [0, 0, 0], [.07, .075, .17], CL, rotate=[0, 0, 0])], at=[0, 1.775, 0], repeat=rad(8, .50)),
          grp("ridges", [rod("ridge", (0, 2.00, .13), (0, 1.795, .50), .026, CL, round=.5)], repeat=rad(8, 0)),
          oct_("neck", 2.04, .14, .08, CL),
          petals("cap_lotus", 2.085, .085, .07),
          lathe("bud", [0, 0, 0], cr([(.08, 2.08), (.125, 2.14), (.11, 2.20), (.055, 2.25), (.02, 2.29), (.001, 2.31)], 14), C)]
    for s in st:
        if s["name"] in ("step", "step2", "table"): pass
    st.insert(3, box("chip", [.47, .18, .22], [.16, .12, .16], CD, mode="sub", rotate=[30, 40, 35]))
    return spec("Octagonal Korean stone lantern: stepped base, lotus, eight-sided shaft with ring collars, lotus and table, open fire box, sweeping eight-sided roof, lotus bud. "
                "Mass: stacked octagonal prisms; the roof is a concave lathe clipped by an octagon. Cut: chamber and four windows, a chip. Repeats: petals, eave tips, ridges (radial).",
                "lantern", ["stone lantern", "temple lantern", "garden lamp"], "ground",
                [L("Stone", st, .9)], {"Stone": {"material": "granite", "finish": ["carved"], "condition": ["weathered"]}},
                sockets={"flame": {"for": "fire", "at": [0, 1.38, 0], "size": .1}}, style=["sacred_buddhist"], setting=["shrine", "garden"])


# ---------------------------------------------------------------- candlestick
def candlestick_brass():
    B, BL, BD = "#b08d3f", "#c6a452", "#7a5f28"
    s = [lathe("foot", [0, 0, 0], cr([(.108, 0), (.110, .016), (.094, .024), (.082, .034), (.070, .055), (.045, .066), (.040, .078), (.024, .092), (.019, .108)], 22), B),
         cyl("foot_rim", [0, .012, 0], .114, .016, BL, round=.4),
         cyl("stem", [0, .22, 0], .016, .25, B),
         cyl("ring_a", [0, .112, 0], .031, .012, BL, round=.5),
         ball("knop_low", [0, .140, 0], [.054, .042, .054], B, blend=.004),
         ball("knop_mid", [0, .215, 0], [.072, .068, .072], B, blend=.006),
         cyl("ring_b", [0, .255, 0], .028, .011, BL, round=.5),
         cyl("ring_c", [0, .175, 0], .028, .011, BL, round=.5),
         ball("knop_high", [0, .295, 0], [.050, .040, .050], B, blend=.004),
         cyl("ring_d", [0, .330, 0], .030, .011, BL, round=.5),
         lathe("cup", [0, 0, 0], cr([(.018, .335), (.040, .350), (.085, .366), (.096, .385), (.098, .412)], 14), B),
         cyl("cup_lip", [0, .412, 0], .105, .012, BL, round=.4),
         cyl("cup_hollow", [0, .418, 0], .088, .07, BD, mode="sub", round=.1),
         lathe("pricket", [0, 0, 0], [[.020, .380], [.020, .392], [.011, .398], [.008, .44], [.001, .456]], BL)]
    return spec("Brass candlestick, all turned: a wide moulded foot, a stem with three knops and rings, a wide deep drip dish with an empty pricket. Lathes round one axis; cut: the dish hollow.",
                "candlestick", ["candle holder", "pricket", "candle stand"], "surface",
                [L("Brass", s, .28, 1)], {"Brass": {"material": "brass", "finish": ["polished"]}})


# ---------------------------------------------------------------- gong
def gong_stand():
    W, WD, B, BD, BL = "#8a4a2a", "#5a2d18", "#a8873c", "#74591f", "#c2a150"
    X = .34
    wood = [grp("side", [box("post", [X, .52, 0], [.065, .94, .065], W, round=.1),
                         box("foot", [X, .045, 0], [.095, .09, .40], W, round=.2),
                         box("foot_scoop", [X, -.01, 0], [.2, .06, .17], WD, mode="sub", round=.6),
                         cyl("foot_step", [X, .10, 0], .065, .09, W, axis="x", round=.2),
                         box("brace", [X, .135, 0], [.066, .07, .17], W, round=.15)], mirror="x"),
            box("stretcher", [0, .155, 0], [.70, .055, .04], W, round=.1),
            box("top_beam", [0, .975, 0], [.80, .075, .075], W, round=.12),
            spl("beam_end", [(.34, .975, 0, .037), (.41, .978, 0, .036), (.45, 1.0, 0, .033), (.475, 1.035, 0, .026)], W, mirror="x"),
            box("beam_cap", [0, 1.018, 0], [.34, .02, .082], WD, round=.3),
            box("joint", [X, .93, 0], [.085, .03, .085], WD, mirror="x", round=.2)]
    cy = .555
    gong = [cyl("disc", [0, cy, 0], .268, .048, B, axis="z", round=.3),
            cyl("well", [0, cy, .026], .232, .022, B, axis="z", mode="sub"),
            cyl("ring_o", [0, cy, .012], .150, .012, BL, axis="z"),
            cyl("ring_i", [0, cy, .012], .136, .05, BL, axis="z", mode="sub"),
            ball("boss", [0, cy, .010], [.125, .125, .07], BL, blend=.006),
            cyl("back_well", [0, cy, -.040], .232, .05, BD, axis="z", mode="sub"),
            grp("lugs", [cyl("lug", [0, 0, 0], .027, .03, B, axis="z"), cyl("hole", [0, 0, 0], .010, .1, BD, axis="z", mode="sub")], at=[.125, cy+.262, 0], mirror="x")]
    cords = [rod("cord", (.125, cy+.262, 0), (.095, .955, 0), .011, "#b0905c", mirror="x"),
             rod("cord_cross", (-.103, .895, 0), (.103, .895, 0), .011, "#b0905c"),
             cyl("loop", [.095, .975, 0], .05, .026, "#b0905c", axis="x", mirror="x", round=.3)]
    return spec("Gong hung in a wooden frame. Frame: two posts on scooped feet, a stretcher and a top beam with upturned ends (one side, mirrored). "
                "Gong: a disc with a turned rim, sunk face, raised ring and boss, two lugs; hung by two cords looped over the beam.",
                "gong", ["jing", "korean gong", "gong stand"], "ground",
                [L("Wood", wood, .45), L("Brass", gong, .32, 1), L("Rope", cords, .9)],
                {"Wood": {"material": "lumber", "finish": ["lacquered"]}, "Brass": {"material": "brass"}, "Rope": {"material": "rope"}})


# ---------------------------------------------------------------- gat
def hat_gat():
    K, KL, KD, SK = "#2a2a2e", "#46464d", "#1c1c20", "#232327"
    by = .235
    crown = [lathe("crown", [0, 0, 0], [[.118, by], [.112, by+.04], [.096, by+.175], [.091, by+.196], [.080, by+.204], [0, by+.206]], K),
             cyl("crown_band", [0, by+.018, 0], .122, .024, KL, round=.3),
             cyl("top_edge", [0, by+.19, 0], .096, .010, KL, round=.5)]
    brim = [cyl("brim", [0, by, 0], .252, .016, K),
            grp("rim", [cyl("o", [0, by, 0], .262, .022, KL, round=.4), cyl("i", [0, by, 0], .244, .1, KL, mode="sub")]),
            cyl("bore", [0, by, 0], .10, .1, KD, mode="sub")]
    ties = [spl("tie", [(.155, by-.006, .02, .0115), (.148, .165, .06, .011), (.095, .085, .11, .011), (.012, .040, .125, .013)], SK, mirror="x"),
            ball("knot", [0, .038, .126], [.050, .042, .042], SK),
            spl("bow", [(.008, .040, .128, .011), (.055, .068, .132, .011), (.092, .048, .132, .011), (.060, .026, .132, .011), (.010, .034, .130, .011)], SK, mirror="x"),
            spl("tail", [(.006, .032, .128, .012), (.035, .016, .135, .011), (.066, .011, .140, .011)], SK, mirror="x")]
    return spec("Gat: a wide thin brim with a rolled edge, a tall slightly tapered flat-topped crown with a band, and two chin ribbons hanging to a bow (lowest point). Mirror x.",
                "hat", ["gat", "scholar hat", "horsehair hat"], "held",
                [L("Horsehair", crown+brim, .55), L("Silk", ties, .7)],
                {"Horsehair": {"material": "fibre", "finish": ["lacquered"]}, "Silk": {"material": "silk"}})


# ---------------------------------------------------------------- winter hood
def hood_winter():
    C, CB, CI = "#34343c", "#474751", "#1d1d22"
    outer = cr([(.205, 0), (.168, .08), (.142, .18), (.140, .27), (.134, .32), (.108, .375), (.064, .42), (.022, .45), (.001, .462)], 22)
    inner = cr([(.188, -.03), (.149, .08), (.124, .18), (.121, .27), (.112, .32), (.084, .37), (.040, .405), (.001, .42)], 20)
    def opening(): return [box("face_cut", [0, .075, .2], [.175, .34, .25], CI, mode="sub", round=.0),
                           cyl("face_top", [0, .235, .2], .0875, .25, CI, axis="z", mode="sub")]
    s = [lathe("shell", [0, 0, 0], outer, C),
         grp("band", [lathe("ring", [0, 0, 0], [[.151, .272], [.152, .30], [.146, .338]], CB),
                      box("slab", [0, .305, 0], [.5, .066, .5], CB, mode="intersect")]),
         lathe("hollow", [0, 0, 0], inner, CI, mode="sub"),
         *opening(),
         cyl("hem_arch", [0, -.075, 0], .165, .7, CI, axis="z", mode="sub"),
         box("side_slit", [.2, .03, -.015], [.16, .22, .012], CI, mode="sub", mirror="x", rotate=[0, 0, 0]),
         box("crown_seam", [0, .42, 0], [.006, .2, .4], CI, mode="seam", blend=.006),
         box("crown_seam2", [0, .42, 0], [.4, .2, .006], CI, mode="seam", blend=.006),
         box("flap_seam", [.082, .12, -.12], [.006, .29, .14], CI, mode="seam", blend=.006, mirror="x")]
    return spec("Winter hood standing on the points of its flaps: a pointed crown, a forehead band, an open face and a long flared neck flap. "
                "Mass: one lathe shell hollowed by a second lathe (cloth thickness). Cut: face opening with round top, arched hem leaving two pointed tails, side slits, crown seams.",
                "hood", ["winter hat", "cloth hood", "cowl"], "held",
                [L("Cloth", s, .92)], {"Cloth": {"material": "silk"}})


# ---------------------------------------------------------------- straw sandals
def sandals_straw():
    A, B, D = "#cdb06a", "#dcc47f", "#8d7440"
    def ell(n, y, w, l, h, c, **k): return S("cylinder", n, [0, y, 0], [w, h, l], c, **k)
    sole = [ell("sole", .022, .21, .56, .044, A, round=.3),
            grp("weave", [box("g", [0, .05, 0], [.3, .026, .009], D, round=.3)], at=[0, 0, -.045], repeat=lin(nz=13, sz=.030), mode="sub")]
    rim = [grp("rim", [ell("o", .042, .226, .574, .034, B, round=.6), ell("i", .042, .176, .515, .2, B, mode="sub")])]
    cap = [grp("cap", [ball("dome", [0, .030, .165], [.214, .17, .255], A),
                       ball("inside", [0, .030, .145], [.158, .118, .24], D, mode="sub"),
                       box("floor", [0, .13, .165], [.4, .2, .4], A, mode="intersect"),
                       box("back_cut", [0, .13, -.02], [.4, .3, .22], D, mode="sub", rotate=[-20, 0, 0]),
                       ball("toe_hole", [0, .060, .29], [.052, .050, .07], D, mode="sub")])]
    strands = []
    for i, x in enumerate((-.085, -.058, -.030, 0, .030, .058, .085)):
        k = math.sqrt(1-(x/.110)**2)
        strands.append(spl(f"strand{i}", [(x*.30, .060+.02*k, .292, .011), (x*.75, .040+.072*k, .250, .0115), (x, .034+.084*k, .175, .0115), (x*1.02, .036+.078*k, .105, .0115)], B))
    lip = [spl("cap_edge", [(.104, .045, .095, .015), (.075, .100, .100, .015), (0, .122, .105, .015), (-.075, .100, .100, .015), (-.104, .045, .095, .015)], B)]
    cords = [spl("side_cord", [(.085, .105, .10, .0125), (.104, .100, -.03, .0125), (.100, .128, -.17, .0125), (.072, .155, -.248, .0125)], B, mirror="x"),
             spl("heel_top", [(.072, .155, -.248, .0135), (.040, .160, -.278, .0135), (0, .162, -.285, .0135), (-.040, .160, -.278, .0135), (-.072, .155, -.248, .0135)], B),
             rod("post_mid", (.098, .035, -.035), (.104, .104, -.035), .012, A, mirror="x"),
             rod("post_heel", (.068, .035, -.225), (.084, .145, -.228), .012, A, mirror="x"),
             rod("post_back", (0, .035, -.268), (0, .160, -.284), .0135, A)]
    shoe = sole+rim+cap+strands+lip+cords
    pair = [grp(f"shoe{i}", shoe, at=[x, 0, z], rotate=[0, a, 0]) for i, (x, z, a) in enumerate(((-.110, -.02, -1.0), (.110, .025, 1.0)))]
    return spec("A pair of jipsin, side by side and just touching. Each: an elliptical twisted-straw sole with cross weave grooves and a raised edge rope, a hollow toe cap with fanned strands, "
                "a thick cap edge, side cords rising to a heel loop on short posts.",
                "sandals", ["jipsin", "straw shoes", "shoes"], "surface",
                [L("Straw", pair, .95)], {"Straw": {"material": "straw"}}, scale=2)


# ---------------------------------------------------------------- namaksin
def clogs_namaksin():
    A, D, I = "#9c6431", "#4a2c17", "#7a4a26"
    shoe = [ball("hull", [0, .150, -.01], [.212, .19, .55], A),
            ball("heel", [0, .145, -.165], [.205, .17, .22], A, blend=.03),
            spl("toe", [(0, .110, .16, .062), (0, .125, .235, .040), (0, .165, .280, .022), (0, .205, .292, .012)], A, .05),
            box("trim", [0, .268, -.06], [.4, .2, .8], A, mode="sub", blend=.012),
            box("flat_sole", [0, 0, 0], [.4, .15, .9], D, mode="sub", blend=.012),
            ball("hollow", [0, .178, -.088], [.158, .17, .335], I, mode="sub", blend=.006),
            grp("block", [box("tooth", [0, .042, .135], [.150, .084, .070], A, round=.08)]),
            box("tooth_back", [0, .042, -.165], [.150, .084, .080], A, round=.08),
            box("tooth_splay", [0, -.02, -.015], [.3, .07, .17], D, mode="sub", round=.9),
            grp("flower", [cyl("o", [0, 0, 0], .044, .2, D), cyl("i", [0, 0, 0], .033, .4, D, mode="sub")], at=[0, .25, .14], mode="seam", blend=.008),
            grp("petals", [cyl("p", [0, 0, 0], .016, .2, D)], at=[0, .25, .14], repeat=rad(5, .020), mode="seam", blend=.006),
            box("welt", [0, .112, 0], [.5, .008, .9], D, mode="seam", blend=.006)]
    pair = [grp(f"clog{i}", shoe, at=[x, 0, z], rotate=[0, a, 0]) for i, (x, z, a) in enumerate(((-.104, -.015, -.5), (.104, .02, .5)))]
    return spec("A pair of namaksin standing on their two heel blocks each. Mass: a boat-shaped carved body (ellipsoids) with an upturned pointed toe, flat top and sole. "
                "Cut: the foot hollow, the arch between the blocks, a carved flower on the toe and a welt line.",
                "clogs", ["namaksin", "wooden shoes", "rain shoes"], "surface",
                [L("Wood", pair, .35)], {"Wood": {"material": "lumber", "finish": ["carved", "varnished"]}}, scale=2)


DIRS = {"drum_janggu": "instruments", "drum_buk": "instruments", "zither_gayageum": "instruments", "incense_burner_brass": "religious",
        "lantern_stone": "lighting", "candlestick_brass": "lighting", "gong_stand": "instruments", "hat_gat": "clothing",
        "hood_winter": "clothing", "sandals_straw": "clothing", "clogs_namaksin": "clothing"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/kr03/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or DIRS:
        d = ROOT / "korean/props" / DIRS[t] / t / "candidates"
        d.mkdir(parents=True, exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
