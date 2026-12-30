"""Sheet 13 rows 5-6: nightlight, chime, dreamcatcher, plants, flowers, wall hanging, pictures, map, mirror."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

def leaf(n, base, a, b, th, c, tilt, yaw, roll=0, rib=None, sharp=False):
    """Broad pointed leaf: base point, half width a, half length b, tipped tilt from upright towards yaw."""
    kids = [almond("blade", [0, b, 0], a, b, th, c)]
    if sharp:
        L = 2*b
        kids = [poly("blade", [(-.14*a, -.008), (.14*a, -.008), (.8*a, .16*L), (a, .36*L), (.66*a, .66*L), (.14*a, .97*L), (-.14*a, .97*L), (-.66*a, .66*L), (-a, .36*L), (-.8*a, .16*L)], -th/2, th/2, c)]
    if rib: kids.append(rod("rib", [0, 0, th*.45], [0, b*1.55, th*.45], th*.3, rib, round_=1))
    return grp(n, [grp("turn", kids, rotate=[0, roll, 0])], at=P(*base), rotate=[tilt, yaw, 0])
def disc(n, x, y, w, h, z0, z1, c, **k):
    """Flat oval facing +z."""
    return S("cylinder", n, P(x, y, (z0+z1)/2), P(w, z1-z0, h), c, axis="z", **k)
def frame(W, H, fw, d, c, c2, y0=0):
    """Wall frame with a raised outer and inner lip; opening W-2fw by H-2fw, back at z=0."""
    cy = y0+H/2
    def ringb(n, w, h, b, z0, z1, col):
        return grp(n, [bx("o", -w/2, w/2, cy-h/2, cy+h/2, z0, z1, col, round=.004), bx("i", -w/2+b, w/2-b, cy-h/2+b, cy+h/2-b, -.1, .2, col, mode="sub")])
    return [ringb("face", W, H, fw, 0, d*.7, c), ringb("lip", W, H, fw*.3, d*.4, d, c2), ringb("inner", W-1.5*fw, H-1.5*fw, fw*.25, d*.4, d*.88, c2)]
def win(n, kids, w, y0, y1):
    """Keeps inlays inside the picture opening."""
    return grp(n, kids+[bx("window", -w/2, w/2, y0, y1, -.1, .2, "#000000", mode="intersect")])

@piece("nightlight")
def nightlight():
    # plug-in night light, 7 cm wide, 13 cm high, 6 cm deep; back flat on the wall
    W, W2, L = "#eceae4", "#c9c6bd", "#fdf0cf"
    plate = [bx("plate", -.042, .026, 0, .068, 0, .009, W, round=.004)]
    body = [bx("neck", -.02, .022, .012, .056, .006, .022, W2, round=.004), lathe("housing", [.006, 0, .037], [[.022, .008], [.027, .016], [.029, .058]], W),
            bx("switchrim", -.005, .021, .024, .044, .058, .067, W2, round=.002), bx("switch", -.001, .017, .028, .040, .062, .070, W, round=.002)]
    dome = [lathe("dome", [.006, 0, .037], [[.028, .058], [.029, .085], [.028, .104], [.022, .119], [.012, .128], [.001, .131]], L)]
    return "Plug-in night light: wall plate, rounded housing with rocker switch, frosted dome", [layer("Plastic", "plastic", plate+body), layer("Lamp", "lamp", dome, rough=.5)], {"mount": "wall", "setting": ["home"]}

@piece("wind_chime")
def wind_chime():
    # 68 cm long, top disc 17 cm; hangs from the ring at the top
    W, W2, B, C = "#a4713f", "#c08a50", "#c39a52", "#4a3a2e"
    wood = [lathe("top", [0, 0, 0], [[.078, .545], [.086, .552], [.086, .562], [.078, .569]], W),
            cyl("striker", [0, .30, 0], .030, .022, W, round=.25),
            grp("sail", [lathe("tail", [0, 0, 0], [[.014, 0], [.030, .012], [.032, .03], [.02, .075], [.012, .095]], W2)], size=1)]
    wood[-1] = grp("sail", [disc("round", 0, .032, .064, .064, -.007, .007, W2), poly("neck", [(-.031, .037), (.031, .037), (.012, .10), (-.012, .10)], -.007, .007, W2)])
    cords = [rod("hang", [0, .66, 0], [.066, .565, 0], .0038, C, mirror="x"), rod("hang2", [0, .66, 0], [0, .565, .066], .0038, C, mirror="z"),
             rod("middle", [0, .09, 0], [0, .55, 0], .004, C), torus("loop", [0, .668, 0], .011, .004, C, axis="z")]
    tubes = []
    for i, ln in enumerate([.27, .30, .24, .32, .26, .29, .23, .31]):
        a = i*45+22.5; x, z = .058*sn(a), .058*cs(a); y1 = .505; y0 = y1-ln
        cords.append(rod(f"cord{i}", [x, y1-.01, z], [x, .55, z], .0034, C))
        tubes.append(grp(f"tube{i}", [cyl("t", [x, (y0+y1)/2, z], .0125, ln, B), cyl("bore", [x, y0, z], .008, .05, "#7a5c2c", mode="sub"), torus("band", [x, y1-.035, z], .0125, .0022, "#8d6b30")]))
    return "Wind chime: wooden disc, eight bronze tubes of different length, striker and wooden sail", [layer("Wood", "lumber", wood), layer("Bronze", "bronze", tubes, rough=.3), layer("Rope", "rope", cords)], {"mount": "ceiling", "setting": ["garden"]}

def feather(n, x, y, ang, ln):
    """Feather hanging from (x, y), leaning ang degrees."""
    a, b = ln*.19, ln/2
    g = [almond("vane", [0, -b-.008, 0], a, b, .006, "#d9cbb4", round=.3),
         grp("tip", [almond("t", [0, -b-.008, 0], a*1.03, b*1.01, .0072, "#8a5c37", round=.3), bx("low", -.1, .1, -ln-.05, -ln*.64, -.02, .02, "#8a5c37", mode="intersect")]),
         grp("nick", [box("cut", [a*.8, -ln*.5, 0], [a*.9, .007, .05], "#d9cbb4", rotate=[0, 0, 40]), box("cut2", [-a*.8, -ln*.72, 0], [a*.9, .007, .05], "#d9cbb4", rotate=[0, 0, -40])], mode="sub"),
         rod("quill", [0, .004, .0025], [0, -ln*.82, .0025], .0025, "#7a5435", round_=1)]
    return grp(n, g, at=P(x, y, 0), rotate=[0, 0, ang])

@piece("dreamcatcher_small")
def dreamcatcher_small():
    # hoop 18 cm, 46 cm from loop to feather tips
    W, T, C = "#9a6a42", "#c9a878", "#7d5636"
    cy, R = .35, .09
    hoop = [torus("hoop", [0, cy, 0], R, .0068, W, axis="z")]
    hoop.append(grp("wraps", [box("w", [0, 0, 0], [.004, .020, .03], C, rotate=[0, 0, 20])], at=[0, cy, 0], repeat=rad(26, R, "z"), mode="seam", blend=.0016))
    web = [torus("mid", [0, cy, 0], .045, .0024, T, axis="z"), torus("eye", [0, cy, 0], .014, .0028, T, axis="z")]
    pt = lambda r, a: [r*sn(a), cy+r*cs(a), 0]
    for i in range(10):
        a = i*36
        web += [rod(f"a{i}", pt(R, a-18), pt(.062, a), .0022, T), rod(f"b{i}", pt(R, a+18), pt(.062, a), .0022, T),
                rod(f"c{i}", pt(.062, a), pt(.045, a+18), .0022, T), rod(f"d{i}", pt(.062, a), pt(.045, a-18), .0022, T),
                rod(f"e{i}", pt(.045, a+18), pt(.014, a), .0022, T), rod(f"f{i}", pt(.045, a-18), pt(.014, a), .0022, T)]
    cords = [rod("top", [.004, cy+R, 0], [.004, cy+R+.065, 0], .003, C, mirror="x"), torus("knot", [0, cy+R+.012, 0], .007, .004, C, axis="z")]
    feathers = []
    for i, (x, top, end, ang) in enumerate([(-.064, cy-.064, .215, -16), (0, cy-R, .175, 0), (.064, cy-.064, .215, 16)]):
        cords += [torus(f"ring{i}", [x, top-.016, 0], .011, .0032, C, axis="z"), rod(f"drop{i}", [x, top-.026, 0], [x, end, 0], .0028, C)]
        feathers += [feather(f"f{i}", x, end, ang, .15), feather(f"g{i}", x, end+.006, ang+(24 if ang >= 0 else -24), .105)]
    return "Dreamcatcher: wrapped hoop, star web, three drops with feathers", [layer("Wood", "lumber", hoop), layer("Rope", "rope", web+cords), layer("Feather", "feather", feathers)], {"mount": "wall", "setting": ["home"]}

@piece("potted_plant")
def potted_plant():
    # terracotta pot 18 cm across, the plant 42 cm high
    T, T2, S_, G1, G2, ST = "#b9693f", "#a85a34", "#4f3626", "#3f8a3a", "#5aa544", "#54813a"
    pot = [lathe("saucer", [0, 0, 0], [[.075, 0], [.092, .006], [.096, .022], [.088, .023]], T2),
           shell("pot", [[.058, .012], [.064, .03], [.082, .15], [.092, .152], [.093, .178]], .009, T, floor=.012)]
    soil = [cyl("soil", [0, .150, 0], .077, .022, S_, round=.3)]
    stems, leaves = [], []
    rows = [(8, 0, .215, .085, 72, .042, .072), (6, 25, .275, .060, 50, .040, .070), (4, 60, .325, .030, 30, .034, .062), (1, 0, .345, 0, 6, .026, .045)]
    for k, (m, off, y, r, tilt, a, b) in enumerate(rows):
        for i in range(m):
            q = off+i*360/m; x, z = r*sn(q), r*cs(q)
            stems.append(rod(f"s{k}_{i}", [x*.15, .15, z*.15], [x, y, z], .0046, ST, round_=1))
            leaves.append(leaf(f"l{k}_{i}", [x, y, z], a*.92, b*1.08, .008, G1 if (i+k) % 2 else G2, tilt+(i % 2)*10, q, roll=(i % 3-1)*20, rib="#82bb5a", sharp=True))
    return "Pothos-like plant in a terracotta pot with saucer", [layer("Terracotta", "terracotta", pot), layer("Soil", "soil", soil), layer("Leaf", "leaf", stems+leaves, rough=.55)], {"is": "potted_plant", "setting": ["home"]}

@piece("hanging_plant")
def hanging_plant():
    # 75 cm from the top ring to the lowest vine; pot 20 cm
    CER, ROPE, G1, G2, ST = "#ded3bd", "#c2a379", "#3f7f34", "#5b9b42", "#56763a"
    y0 = .24
    pot = [shell("pot", [[.052, y0], [.082, y0+.02], [.105, y0+.075], [.100, y0+.13], [.092, y0+.155]], .011, CER, floor=.014)]
    soil = [cyl("soil", [0, y0+.135, 0], .085, .024, "#4f3626", round=.3)]
    cords = [torus("top", [0, .74, 0], .017, .006, ROPE, axis="z"), ball("knot", [0, .715, 0], [.034, .03, .034], ROPE), ball("under", [0, y0-.006, 0], .042, ROPE),
             lathe("tassel", [0, 0, 0], [[.030, .10], [.022, .15], [.008, .215], [.013, .235]], ROPE),
             grp("strands", [box("cut", [0, 0, 0], [.005, .09, .006], ROPE)], at=[0, .125, 0], repeat=rad(10, .028), mode="sub")]
    for i in range(4):
        q = 45+i*90; u = lambda r, y, d=0: [r*sn(q+d), y, r*cs(q+d)]
        cords += [rod(f"up{i}", [0, .715, 0], u(.112, y0+.13), .0062, ROPE, round_=1), rod(f"l{i}", u(.112, y0+.13), u(.114, y0+.08, 45), .0062, ROPE, round_=1),
                  rod(f"r{i}", u(.112, y0+.13), u(.114, y0+.08, -45), .0062, ROPE, round_=1), rod(f"dl{i}", u(.114, y0+.08, 45), u(.068, y0+.006), .0062, ROPE, round_=1),
                  rod(f"dr{i}", u(.114, y0+.08, -45), u(.068, y0+.006), .0062, ROPE, round_=1), rod(f"in{i}", u(.068, y0+.006), [0, y0-.006, 0], .0062, ROPE, round_=1),
                  ball(f"n{i}", u(.113, y0+.13), .022, ROPE)]
    leaves = []
    for k, (m, off, y, r, tilt) in enumerate([(9, 0, y0+.16, .085, 95), (7, 20, y0+.19, .060, 60), (5, 0, y0+.215, .030, 40), (1, 0, y0+.23, 0, 5)]):
        for i in range(m):
            q = off+i*360/m; x, z = r*sn(q), r*cs(q)
            leaves += [rod(f"s{k}_{i}", [0, y0+.13, 0], [x, y, z], .0046, ST), leaf(f"l{k}_{i}", [x, y, z], .027, .052, .009, G1 if (i+k) % 2 else G2, tilt+(i % 2)*14, q, roll=(i % 3-1)*25, sharp=True)]
    for v, (q, end, out) in enumerate([(100, .02, .19), (-95, .06, .20), (70, .20, .155), (-55, .14, .16), (180, .10, .17)]):
        u = lambda r, y, d=0: (r*sn(q+d), y, r*cs(q+d))
        pts = [u(.05, y0+.155), u(.125, y0+.165), u(out*.86, y0+.06), u(out*.8, (y0+end)/2, 9), u(out, end, -5)]
        leaves.append(bent(f"vine{v}", pts, .0045, ST, f=.04))
        for j, p in enumerate([pts[2], pts[3], pts[4]]+[tuple((pts[2][t]+pts[3][t])/2 for t in range(3)), tuple((pts[3][t]+pts[4][t])/2 for t in range(3))]):
            leaves.append(leaf(f"v{v}_{j}", p, .017, .033, .009, G2 if j % 2 else G1, 120 if j % 2 else 100, q+(65 if j % 2 else -65), sharp=True))
    return "Trailing plant in a cream pot in a knotted rope hanger", [layer("Ceramic", "ceramic", pot, finish="glazed"), layer("Soil", "soil", soil), layer("Rope", "rope", cords), layer("Leaf", "leaf", leaves, rough=.55)], {"mount": "ceiling", "setting": ["home"]}

@piece("terrarium")
def terrarium():
    # brass and glass terrarium 28 cm across, 23 cm high, front panes open
    BR, GL, G1, G2, G3 = "#b8964e", "#cfe3e4", "#6fa287", "#80ae55", "#3f7448"
    rings = [(.085, .006), (.142, .095), (.092, .226)]
    def pt(k, i): r, y = rings[k]; a = 30+60*i; return [r*sn(a), y, r*cs(a)]
    frame_ = []
    for i in range(6):
        for k in range(3): frame_.append(rod(f"h{k}_{i}", pt(k, i), pt(k, i+1), .0042, BR, round_=1))
        frame_ += [rod(f"lo{i}", pt(0, i), pt(1, i), .0042, BR, round_=1), rod(f"hi{i}", pt(1, i), pt(2, i), .0042, BR, round_=1)]
    def solid(n, inset, y0, y1, c):
        kids = [bx("stock", -.16, .16, y0, y1, -.16, .16, c)]
        for i in range(6):
            a = 60*i
            for k in (0, 1):
                (r0, h0), (r1, h1) = rings[k], rings[k+1]; d0, d1 = r0*cs(30), r1*cs(30)
                e = -math.degrees(math.atan2(d1-d0, h1-h0)); B = .7
                nx, ny, nz = cs(e)*sn(a), sn(e), cs(e)*cs(a); m = d0*sn(a), h0, d0*cs(a)
                off = inset+B/2
                kids.append(box(f"p{k}_{i}", P(m[0]-nx*off, m[1]-ny*off, m[2]-nz*off), [B, B, B], c, rotate=[round(-e, 3), a, 0], mode="intersect"))
        return grp(n, kids)
    glass = [grp("pane", [solid("out", 0, .004, .226, GL), solid("in", .0036, .008, .24, GL) | {"mode": "sub"}, bx("open", -.2, .2, .012, .3, -.005, .2, GL, mode="sub")])]
    gravel = [solid("bed", .005, .007, .060, "#8a7a68"), grp("top", [solid("t", .006, .055, .068, "#cdbfa8")])]
    for i, (x, z, c) in enumerate([(-.07, .07, "#e0d6c2"), (.03, .095, "#b3a48d"), (.08, .05, "#ddd2bd"), (-.02, .08, "#a8987f"), (.07, -.04, "#e0d6c2"), (-.09, .0, "#b3a48d")]):
        gravel.append(ball(f"pebble{i}", [x, .070, z], [.026, .017, .022], c))
    plants = []
    def rosette(n, x, z, s, c, c2):
        for k, (m, tilt, ln) in enumerate([(8, 68, 1), (6, 42, .85), (4, 18, .62)]):
            for i in range(m):
                q = k*27+i*360/m
                plants.append(leaf(f"{n}{k}_{i}", [x, .068+k*.006, z], .017*s, .031*s*ln, .009*s, c if k % 2 == 0 else c2, tilt, q))
    rosette("a", -.052, .035, 1.15, G1, "#8dbb9c"); rosette("b", .062, .025, .95, G2, "#97c268")
    for i, (tilt, q, h) in enumerate([(3, 0, .14), (22, 40, .12), (24, 130, .11), (26, 220, .12), (22, 310, .11), (40, 80, .08), (40, 265, .085)]):
        L = h; plants.append(grp(f"spike{i}", [lathe("s", [0, 0, 0], [[.009, 0], [.008, L*.45], [.0016, L]], G3)], at=[.008, .062, -.04], rotate=[tilt, q, 0]))
    return "Geometric terrarium: brass-framed glass with gravel, two rosettes and a spiky succulent", [layer("Brass", "brass", frame_), layer("Glass", "clear_glass", glass), layer("Gravel", "gravel", gravel), layer("Leaf", "leaf", plants, rough=.6)], {"mount": "surface", "setting": ["home"]}

def tulip(n, p, c, tilt, yaw):
    cup = grp("cup", [lathe("body", [0, 0, 0], [[.007, 0], [.021, .008], [.028, .026], [.025, .048], [.017, .064]], c),
                      lathe("hole", [0, 0, 0], [[.004, .024], [.017, .036], [.018, .08]], c, mode="sub"),
                      grp("notches", [box("v", [0, 0, 0], [.022, .022, .022], c, rotate=[0, 0, 45])], at=[0, .068, 0], repeat=rad(3, .022), mode="sub"),
                      grp("seams", [box("g", [0, 0, 0], [.0028, .06, .006], c)], at=[0, .042, 0], repeat=rad(3, .0285), mode="seam", blend=.002)], at=P(*p), rotate=[tilt, yaw, 0])
    return cup

@piece("flower_vase")
def flower_vase():
    # ribbed vase 16 cm across, 22 cm high, tulips to 50 cm
    V, V2, ST, G = "#a9c6b4", "#cfc4ac", "#5c8a3c", "#4f8a3e"
    vase = [shell("vase", [[.048, 0], [.06, .012], [.082, .06], [.084, .095], [.068, .15], [.040, .188], [.040, .202], [.052, .22]], .008, V, floor=.012),
            grp("ribs", [rod("r", [0, 0, 0], [0, .15, 0], .0045, V)], at=[0, .025, 0], repeat=rad(20, .0855), mode="sub", blend=.006),
            torus("lip", [0, .216, 0], .048, .006, V2), torus("foot", [0, .009, 0], .053, .007, V2)]
    stems, heads, leaves = [], [], []
    spots = [(-.150, .330, .05, "#e58aa8"), (-.140, .390, -.01, "#d9769c"), (-.085, .450, .02, "#b77cc0"), (-.030, .480, -.03, "#f0d060"), (.035, .500, .0, "#e4635a"),
             (.095, .470, -.02, "#f0d060"), (.140, .430, .03, "#a87ac4"), (.165, .365, .0, "#d85a6c"), (.140, .305, .07, "#f0d060"), (-.040, .365, .095, "#ee7b32"),
             (.060, .395, .08, "#ee8f86"), (.005, .415, .03, "#e8a6c4"), (-.075, .34, -.07, "#e4635a"), (.07, .36, -.08, "#e58aa8")]
    for i, (x, y, z, c) in enumerate(spots):
        yaw = math.degrees(math.atan2(x, z)); tilt = min(55, math.degrees(math.atan2(math.hypot(x, z), y-.12)))
        u = [x*.3, .22+(y-.22)*.3, z*.3]
        stems += [rod(f"s{i}", [-x*.08, .03, -z*.08], [x*.12, .215, z*.12], .0046, ST, round_=1), rod(f"t{i}", [x*.12, .215, z*.12], [x, y, z], .0046, ST, round_=1)]
        heads.append(tulip(f"h{i}", [x, y-.008, z], c, tilt, yaw))
    for i, (yaw, tilt, b) in enumerate([(80, 52, .085), (-85, 48, .09), (20, 38, .08), (150, 40, .085), (-30, 30, .10), (200, 45, .08), (45, 24, .10)]):
        leaves.append(leaf(f"leaf{i}", [.015*sn(yaw), .195, .015*cs(yaw)], .022, b, .007, G, tilt, yaw, roll=15, rib="#74a552"))
    return "Ribbed glazed vase with a bunch of tulips", [layer("Ceramic", "ceramic", vase, finish="glazed"), layer("Flower", "flower", heads, rough=.6), layer("Leaf", "leaf", stems+leaves, rough=.55)], {"mount": "surface", "setting": ["home"]}

@piece("artificial_flowers")
def artificial_flowers():
    # silk hydrangeas in a cream pot, 34 cm wide, 37 cm high
    CER, TR, G, G2 = "#e3dac6", "#bda67a", "#477a3a", "#5a8f46"
    pot = [lathe("saucer", [0, 0, 0], [[.06, 0], [.075, .006], [.078, .018], [.072, .02]], CER),
           shell("pot", [[.048, .012], [.075, .03], [.090, .08], [.086, .125], [.072, .148], [.078, .165]], .009, CER, floor=.014),
           torus("band", [0, .136, 0], .0815, .0042, TR), torus("lip", [0, .162, 0], .074, .0055, TR), torus("low", [0, .042, 0], .0815, .0042, TR)]
    motif = [leaf("m0", [0, .065, .089], .008, .022, .004, TR, 0, 0)]
    for i, s in enumerate((-1, 1)): motif += [leaf(f"m{i+1}", [0, .068, .0885], .008, .020, .004, TR, 0, 0) | {"rotate": [0, 0, 50*s]}, ball(f"md{i}", [.028*s, .10, .0855], [.014, .014, .007], TR)]
    heads = [("a", (-.095, .275, .015), .062, "#a3addc", "#c2c8ee"), ("b", (0, .315, -.025), .068, "#e9ead2", "#f4f2e2"), ("c", (.092, .272, .01), .064, "#e4e7c6", "#f2f1da"),
             ("d", (.0, .235, .075), .060, "#eff0dc", "#dfe3bc"), ("e", (-.02, .255, -.085), .060, "#b8c0e0", "#d4d6ea")]
    fl, stems = [], []
    for n, o, r, c, c2 in heads:
        dark = "#8f98c0" if int(c[5:], 16) > int(c[1:3], 16) else "#d0d4ac"
        fl.append(ball(f"{n}core", list(o), 1.75*r, dark))
        N = 20
        for i in range(N):
            uy = 1-1.65*(i+.5)/N; q = i*137.508; tilt = math.degrees(math.acos(uy)); h = math.sqrt(1-uy*uy)
            p = [o[0]+r*.96*h*sn(q), o[1]+r*.96*uy, o[2]+r*.96*h*cs(q)]; col = c2 if i % 3 else c
            fl.append(grp(f"{n}{i}", [grp("petals", [ball("p", [.0095, 0, 0], [.019, .009, .0165], col)], repeat=rad(4, 0))],
                          at=P(*p), rotate=[round(tilt, 2), round(q % 360, 2), 0]))
        stems.append(rod(f"st{n}", [o[0]*.2, .13, o[2]*.2], list(o), .0055, G))
    for i, (yaw, tilt, y, rr) in enumerate([(75, 95, .185, .065), (-80, 100, .18, .065), (30, 110, .18, .06), (-35, 105, .185, .06), (130, 80, .19, .06), (-135, 75, .19, .06), (180, 90, .19, .06), (105, 60, .20, .07), (-108, 62, .20, .07)]):
        stems += [rod(f"ls{i}", [0, .13, 0], [rr*sn(yaw), y, rr*cs(yaw)], .0048, G), leaf(f"lf{i}", [rr*sn(yaw), y, rr*cs(yaw)], .042, .056, .008, G if i % 2 else G2, tilt, yaw, rib="#7ca85a")]
    return "Silk hydrangeas in a cream pot with saucer", [layer("Ceramic", "ceramic", pot+motif, finish="glazed"), layer("Cloth_flower", "silk", fl, rough=.75), layer("Cloth_leaf", "silk", stems, rough=.7)], {"mount": "surface", "setting": ["home"]}

@piece("wall_hanging")
def wall_hanging():
    # macrame 44 cm wide, 74 cm from nail to fringe tips; back against the wall
    C1, C2, C3, C4, W = "#ddd0b6", "#cbbb9c", "#b8956c", "#8d8a80", "#b98a55"
    rodw = [rod("dowel", [-.215, .565, .016], [.215, .565, .016], .012, W), ball("end", [.218, .565, .016], .032, W, mirror="x")]
    cords = [rod("string", [.17, .565, .016], [0, .73, .012], .0045, C2, mirror="x"), ball("nail", [0, .73, .010], .018, W),
             grp("loops", [torus("l", [0, .565, .016], .0135, .0055, C1, axis="x")], repeat=lin(15, 1, 1, .022, 0, 0))]
    body = [bx("panel", -.165, .165, .215, .555, .004, .016, C1, round=.003),
            grp("ridges", [box("g", [0, 0, .016], [.004, .05, .007], C1)], at=[0, .525, 0], repeat=lin(15, 1, 1, .022, 0, 0), mode="sub")]
    def band(n, y, c, d=.013, m=16, step=.0212):
        return grp(n, [ball("k", [0, y, .0165], [.021, d*1.7, .012], c)], repeat=lin(m, 1, 1, step, 0, 0))
    body += [band("b0", .492, C2), band("b1", .475, C4), band("b2", .458, C2), band("b3", .300, C4), band("b4", .283, C2), band("b5", .266, C3)]
    for n, y, c in (("v1", .445, C2), ("v2", .375, C3)):
        body += [poly(n, [(0, y-.085), (.165, y), (-.165, y)], .012, .021, c), rod(n+"a", [-.162, y, .021], [0, y-.083, .021], .0065, C1), rod(n+"b", [.162, y, .021], [0, y-.083, .021], .0065, C1)]
    strands = grp("strands", [rod("s", [0, .0, .010], [0, .235, .010], .0068, C1, round_=1)], repeat=lin(25, 1, 1, .0135, 0, 0))
    fringe = [grp("fringe", [strands, poly("cut", [(0, .0), (.178, .11), (.178, .25), (-.178, .25), (-.178, .11)], -.02, .05, C1, mode="intersect")]),
              rod("vl", [-.162, .222, .017], [0, .13, .017], .009, C2), rod("vr", [.162, .222, .017], [0, .13, .017], .009, C2)]
    return "Macrame wall hanging on a dowel: knot bands, two pointed flaps, V fringe", [layer("Wood", "lumber", rodw), layer("Cotton", "cotton", cords+body+fringe)], {"mount": "wall", "setting": ["home"], "aka": ["tapestry"]}

@piece("poster")
def poster():
    # A2 poster 42 x 59 cm, taped at the corners, one corner curled
    PA, TP = "#f2efe6", "#a9a79c"
    sheet = [bx("sheet", -.21, .21, 0, .59, 0, .006, PA), poly("corner", [(.12, -.01), (.23, -.01), (.23, .10)], -.05, .05, PA, mode="sub"),
             poly("flap", [(.12, 0), (.21, .09), (.135, .082)], .006, .013, "#dcd8cc"), rod("curl", [.122, .003, .006], [.208, .089, .006], .007, "#e8e4da", round_=1)]
    art = [bx("sky", -.17, .17, .20, .54, .004, .0072, "#f0d8a8"), disc("sun", .06, .42, .11, .11, .005, .0084, "#dd7a45"),
           win("hills", [disc("h1", -.09, .17, .36, .30, .005, .0096, "#6f9a86"), disc("h2", .12, .14, .34, .27, .006, .0108, "#3f6c68")], .34, .20, .54),
           bx("title", -.13, .13, .135, .165, .004, .0084, "#3f6c68"), bx("line", -.09, .09, .095, .11, .004, .0084, "#dd7a45")]
    tape = [box(f"tape{i}", [x, y, .0095], [.095, .032, .007], TP, rotate=[0, 0, a]) for i, (x, y, a) in enumerate([(-.195, .575, 45), (.195, .575, -45), (-.195, .015, -45)])]
    return "Poster taped to the wall: sun over hills, one corner curled", [layer("Paper", "paper", sheet+art), layer("Plastic", "plastic", tape)], {"mount": "wall", "setting": ["home"]}

@piece("photo")
def photo():
    # framed photograph 24 x 29 cm: a landscape
    mat = [bx("mat", -.105, .105, .015, .275, .001, .011, "#efe9da"), bx("bevel", -.073, .073, .052, .238, .006, .020, "#d5ccb8", mode="sub")]
    mat += [bx("print", -.069, .069, .056, .234, .001, .0075, "#a9cbe0")]
    art = [disc("sun", .03, .195, .030, .030, .006, .0085, "#f4e3a0"),
           win("hills", [disc("m1", -.035, .075, .17, .15, .006, .0092, "#7f9fa8"), disc("m2", .055, .06, .15, .14, .006, .0100, "#5f8a62"), disc("m3", -.02, .045, .24, .09, .006, .0108, "#8aab55")], .138, .056, .234)]
    return "Framed landscape photograph with a wide mat", [layer("Wood", "oak", frame(.24, .29, .02, .025, "#cfa977", "#d9b888")), layer("Paper", "paper", mat+art)], {"mount": "wall", "setting": ["home"], "aka": ["photograph"]}

def bust(n, x, y, s, z, hair, skin, cloth, long_=False):
    """Head and shoulders without a face: y = bottom of the shoulders, s = head height."""
    g = [disc(f"{n}sh", x, y+.20*s, 2.0*s, 1.5*s, z-.004, z+.0012, cloth), disc(f"{n}nk", x, y+1.0*s, .34*s, .6*s, z-.003, z+.0018, skin)]
    if long_: g.append(disc(f"{n}hb", x, y+1.32*s, 1.05*s, 1.45*s, z-.004, z+.0006, hair))
    g += [disc(f"{n}hr", x, y+1.62*s, .90*s, .95*s, z-.003, z+.0024, hair), disc(f"{n}hd", x, y+1.45*s, .72*s, .92*s, z-.003, z+.0032, skin),
          win(f"{n}fr", [disc("f", x-.12*s, y+1.93*s, .85*s, .36*s, z-.003, z+.0040, hair, rotate_=0) if False else disc("f", x-.10*s, y+1.90*s, .80*s, .34*s, z-.003, z+.0040, hair)], 2, 0, 1)]
    return g

@piece("family_photo")
def family_photo():
    # silver frame 33 x 26 cm: five people, shoulders up, in a park
    mat = [bx("mat", -.145, .145, .02, .24, .001, .010, "#f1eee6"), bx("sky", -.118, .118, .047, .213, .001, .0108, "#cfe2e6")]
    scen = [disc(f"tree{i}", x, y, w, w*.9, .006, .0112+i*.0001, c) for i, (x, y, w, c) in enumerate([(-.085, .155, .075, "#7fa35c"), (.09, .165, .085, "#6f9452"), (-.02, .17, .06, "#97b670")])]
    scen.append(bx("grass", -.118, .118, .047, .115, .006, .0118, "#9ab55e"))
    ppl = []
    ppl += bust("dad", -.052, .055, .050, .0135, "#4a3524", "#d9a883", "#6f93b8")
    ppl += bust("mum", .052, .055, .050, .0135, "#5a3826", "#e2b591", "#b9a3ad", True)
    ppl += bust("kid1", .003, .075, .036, .0160, "#8a6238", "#e6bb97", "#c9734f")
    ppl += bust("kid2", -.028, .047, .034, .0185, "#6e4a2c", "#eac29f", "#e8e4da")
    ppl += bust("kid3", .030, .047, .034, .0205, "#4f3826", "#dcab85", "#4f7a6a")
    art = [win("picture", scen+ppl, .236, .047, .213)]
    return "Framed family photo: two grown-ups and three children in a park", [layer("Silver", "silver", frame(.33, .26, .022, .028, "#b9b6ae", "#d6d3cb"), rough=.4), layer("Paper", "paper", mat+art)], {"mount": "wall", "setting": ["home"]}

@piece("portrait_painting")
def portrait_painting():
    # oil portrait in a gilded frame 52 x 64 cm
    G1, G2 = "#b58c3a", "#d0aa52"
    gold = frame(.52, .64, .065, .045, G1, G2)
    orn = []
    for i, (x, y) in enumerate([(-.232, .028+0), (.232, .028), (-.232, .612), (.232, .612)]):
        orn += [ball(f"c{i}", [x, y, .040], [.052, .052, .022], G2), ball(f"ca{i}", [x+(.045 if x < 0 else -.045), y, .040], [.05, .028, .018], G1), ball(f"cb{i}", [x, y+(.045 if y < .3 else -.045), .040], [.028, .05, .018], G1)]
    for i, (x, y, w, h) in enumerate([(0, .028, .10, .040), (0, .612, .10, .040), (-.232, .32, .040, .10), (.232, .32, .040, .10)]):
        orn.append(ball(f"m{i}", [x, y, .041], [w, h, .020], G2))
    orn.append(grp("beads", [ball("b", [0, .075, .034], [.014, .014, .012], G2)], repeat=lin(17, 1, 1, .022, 0, 0)))
    orn.append(grp("beads2", [ball("b", [0, .565, .034], [.014, .014, .012], G2)], repeat=lin(17, 1, 1, .022, 0, 0)))
    bg = [bx("canvas", -.198, .198, .062, .578, .001, .014, "#453a28"), disc("light", .01, .34, .27, .38, .008, .0148, "#5d4d30")]
    z = .019
    her = [disc("dress", 0, .085, .34, .28, .010, z, "#6e2a26"), disc("shawl", .09, .09, .15, .25, .010, z+.0014, "#8b7336"),
           poly("neckline", [(-.06, .20), (0, .14), (.06, .20), (.05, .24), (-.05, .24)], .010, z+.0022, "#d6ab88"), rod("trimr", [.0, .141, z+.0016], [.052, .192, z+.0016], .0034, "#cdbf9c"), rod("triml", [.0, .141, z+.0016], [-.052, .192, z+.0016], .0034, "#cdbf9c"),
           disc("neck", -.005, .262, .060, .12, .010, z+.0036, "#d6ab88"), disc("bun", .055, .405, .085, .09, .010, z+.0010, "#4a3122"),
           disc("hair", -.008, .375, .148, .182, .010, z+.0044, "#54382a"), disc("head", -.008, .355, .106, .150, .010, z+.0056, "#e0b794"),
           disc("sweepl", -.043, .415, .085, .045, .010, z+.0068, "#54382a"), disc("sweepr", .027, .415, .085, .045, .010, z+.0076, "#54382a")]
    art = [win("picture", her, .396, .062, .578)]
    return "Oil portrait of a woman in an ornate gilded frame", [layer("Wood", "lumber", gold+orn, rough=.35, metal=.75, finish="gilded"), layer("Canvas", "canvas", bg+art, rough=.6, finish="painted")], {"mount": "wall", "setting": ["home"]}

@piece("self_portrait_of_a_dog")
def dog():
    # walnut frame 42 x 50 cm: a golden dog's head and chest
    fr = frame(.42, .50, .045, .034, "#5a3a26", "#70492e")
    F, F2, F3, K = "#d9a95c", "#b98a44", "#efd5a0", "#2a211c"
    bg = [bx("canvas", -.168, .168, .042, .458, .001, .012, "#8aa6a0")]
    z = .017
    d = [disc("chest", 0, .065, .22, .25, .008, z, F), disc("bib", 0, .085, .11, .17, .008, z+.0012, F3), disc("neck", 0, .19, .16, .15, .008, z+.0018, F),
         disc("earl", -.098, .272, .072, .165, .008, z+.0028, F2, rotate=[0, 0, -22]) if False else almond("earl", [-.096, .265, .0145], .042, .088, .015, F2, rotate=[0, 0, -28]),
         almond("earr", [.096, .265, .0145], .042, .088, .0152, F2, rotate=[0, 0, 28]),
         disc("head", 0, .295, .19, .20, .008, z+.0060, F), disc("muzzle", 0, .248, .115, .095, .008, z+.0078, F3),
         disc("mouth", 0, .218, .070, .048, .008, z+.0092, K), disc("tongue", 0, .198, .040, .056, .008, z+.0104, "#df7f86"),
         disc("lip", 0, .236, .086, .036, .008, z+.0116, F3), disc("nose", 0, .268, .052, .036, .008, z+.0132, K), bx("philtrum", -.003, .003, .235, .262, .008, z+.0126, K),
         disc("eyel", -.042, .322, .026, .028, .008, z+.0100, K), disc("eyer", .042, .322, .026, .028, .008, z+.0100, K),
         disc("browl", -.044, .347, .040, .014, .008, z+.0086, F3, ), disc("browr", .044, .347, .040, .014, .008, z+.0086, F3),
         bx("collar", -.075, .075, .150, .170, .008, z+.0042, "#34506e", round=.004), disc("tag", 0, .140, .026, .026, .008, z+.0140, "#c9a24a")]
    return "Framed painting of a smiling golden dog", [layer("Wood", "lumber", fr, finish="varnished"), layer("Canvas", "canvas", bg+[win("picture", d, .336, .042, .458)], finish="painted")], {"mount": "wall", "setting": ["home"], "aka": ["dog portrait"], "depicts": "dog"}

@piece("map")
def map_():
    # framed world map 100 x 66 cm, land shapes only
    fr = [grp("frame", [bx("o", -.50, .50, 0, .66, 0, .024, "#c8aa7a", round=.004), bx("i", -.478, .478, .022, .638, -.1, .1, "#c8aa7a", mode="sub")])]
    sheet = [bx("sea", -.481, .481, .019, .641, .001, .012, "#e6e0c8"), bx("border", -.452, .452, .05, .61, .009, .02, "#d5ccae", mode="sub"), bx("ocean", -.446, .446, .056, .604, .005, .0125, "#cfdcd4")]
    # coastlines as longitude, latitude
    lands = [("#d8a870", [(-166, 66), (-156, 71), (-125, 70), (-95, 72), (-82, 68), (-94, 60), (-82, 53), (-78, 62), (-65, 60), (-56, 52), (-66, 45), (-76, 36), (-81, 26), (-85, 30), (-97, 27), (-95, 18), (-88, 21), (-83, 10), (-78, 8), (-92, 14), (-106, 21), (-113, 31), (-123, 38), (-124, 48), (-135, 58), (-152, 60), (-164, 56)]),
             ("#a9b878", [(-78, 8), (-72, 12), (-60, 9), (-50, 1), (-35, -7), (-40, -22), (-48, -27), (-57, -37), (-66, -45), (-68, -55), (-74, -50), (-71, -20), (-81, -5)]),
             ("#c9d8a8", [(-72, 77), (-40, 82), (-20, 78), (-24, 70), (-43, 60), (-53, 68)]),
             ("#dcbc74", [(-17, 15), (-10, 30), (-5, 36), (10, 37), (20, 31), (33, 31), (43, 12), (51, 12), (40, -4), (40, -16), (33, -27), (27, -34), (18, -34), (12, -17), (9, 3), (-8, 5)]),
             ("#dcbc74", [(44, -17), (50, -15), (47, -25), (43, -23)]),
             ("#d99a7e", [(-9, 37), (-9, 43), (-1, 44), (-4, 48), (8, 54), (12, 54), (22, 55), (30, 60), (22, 60), (18, 57), (6, 58), (5, 62), (15, 69), (28, 71), (45, 68), (58, 69), (58, 52), (48, 45), (40, 43), (28, 42), (23, 37), (19, 42), (13, 45), (17, 40), (12, 43), (3, 43), (-1, 37)]),
             ("#d99a7e", [(-5, 50), (1, 51), (-2, 58), (-6, 57)]), ("#d99a7e", [(-23, 64), (-14, 64), (-15, 67), (-22, 66)]),
             ("#dfb28c", [(58, 69), (72, 73), (104, 77), (140, 73), (178, 69), (178, 64), (163, 60), (156, 51), (155, 58), (140, 58), (140, 51), (128, 39), (126, 34), (122, 39), (121, 30), (108, 21), (109, 12), (103, 2), (98, 9), (94, 17), (88, 22), (80, 14), (77, 8), (73, 19), (67, 25), (57, 26), (59, 21), (44, 12), (35, 29), (36, 36), (27, 37), (28, 42), (40, 43), (48, 45), (58, 52)]),
             ("#dfb28c", [(131, 31), (140, 35), (145, 44), (140, 42), (137, 37)]),
             ("#c4b06a", [(114, -22), (122, -17), (131, -11), (136, -15), (142, -11), (153, -26), (150, -37), (140, -38), (131, -32), (115, -35)]),
             ("#c4b06a", [(173, -35), (178, -38), (170, -46), (167, -45)]),
             ("#c4b06a", [(96, 5), (106, -6), (102, -4)]), ("#c4b06a", [(109, 2), (117, 7), (116, -4), (110, -3)]), ("#c4b06a", [(131, -1), (147, -6), (150, -10), (138, -8)]), ("#c4b06a", [(120, 18), (126, 8), (121, 12)])]
    def convex(q):
        """Cut a coastline into convex plates: clip triangles, then join them while they stay convex."""
        cr = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
        q, out = q[:], []
        while len(q) > 3:
            ears = [i for i in range(len(q)) if cr(q[i-1], q[i], q[(i+1) % len(q)]) > 0 and not any(all(cr(*e, r) >= 0 for e in ((q[i-1], q[i]), (q[i], q[(i+1) % len(q)]), (q[(i+1) % len(q)], q[i-1]))) for r in q if r not in (q[i-1], q[i], q[(i+1) % len(q)]))]
            i = ears[0]; out.append([q[i-1], q[i], q[(i+1) % len(q)]]); q.pop(i)
        out.append(q); again = True
        while again:
            again = False
            for a in out:
                for b in out:
                    if a is b or again: continue
                    for i in range(len(a)):
                        u, v = a[i], a[(i+1) % len(a)]
                        if v in b and b[(b.index(v)+1) % len(b)] == u:
                            j = b.index(v); m = a[(i+1) % len(a):]+a[:(i+1) % len(a)] if i+1 < len(a) else a[:]
                            m = m+[b[(j+2+t) % len(b)] for t in range(len(b)-2)]
                            if all(cr(m[t-2], m[t-1], m[t]) > 0 for t in range(len(m))): out.remove(a); out.remove(b); out.append(m); again = True; break
                if again: break
        return out
    land = [poly(f"land{k}_{j}", [(x*.00243, .283+y*.0037) for x, y in q], .008, .0152+.00004*k, c) for k, (c, p) in enumerate(lands) for j, q in enumerate(convex(p))]
    rose = [disc("rose", -.33, .12, .075, .075, .008, .0140, "#b9a47c"), disc("rosei", -.33, .12, .052, .052, .008, .0152, "#e6e0c8"),
            poly("n", [(-.338, .12), (-.33, .088), (-.322, .12), (-.33, .152)], .008, .0168, "#8d6a48"), poly("e", [(-.362, .12), (-.33, .112), (-.298, .12), (-.33, .128)], .008, .0172, "#8d6a48")]
    return "Framed world map: coloured continents on a pale sea", [layer("Wood", "oak", fr), layer("Paper", "paper", sheet+land+rose, finish="printed")], {"mount": "wall", "setting": ["home"], "aka": ["world map"]}

@piece("hanging_mirror_round")
def mirror_():
    # round mirror 46 cm on a leather strap, 72 cm from peg to rim
    BR, LE = "#b98f4e", "#8a5a36"
    fr = [torus("rim", [0, .236, .022], .222, .014, BR, axis="z"), cyl("back", [0, .236, .008], .222, .014, "#8c6b3c", axis="z"),
          ball("stud", [.198, .345, .030], .032, BR, mirror="x")]
    glass = [cyl("glass", [0, .236, .019], .214, .012, "#dfe6e8", axis="z")]
    strap = [rod("strap", [.205, .348, .030], [.012, .712, .018], .0085, LE, round_=1, mirror="x"), torus("loop", [0, .714, .018], .016, .0078, LE, axis="z")]
    peg = [cyl("peg", [0, .730, .016], .014, .032, BR, axis="z", round=.2)]
    return "Round mirror in a brass rim on a leather strap", [layer("Brass", "brass", fr+peg), layer("Glass_mirror", "mirror_glass", glass), layer("Leather", "leather", strap)], {"mount": "wall", "setting": ["home"]}

run(__file__)
