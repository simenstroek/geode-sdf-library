"""Grow sheet 30, rows 3 and 4: golf, ball sports, sticks and rackets."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

HELD = {"mount": "held", "setting": ["arena"]}
SPORT = {"setting": ["arena"]}
BLACK, WHITE, STEEL = "#2e3034", "#ecebe6", "#b9bec4"

def cylz(n, at, rx, ry, depth, c, **k):
    """Oval disc facing +z."""
    return S("cylinder", n, at, [2*rx, depth, 2*ry], c, axis="z", **k)
def chord(pts, v, i):
    """Crossings of a closed outline (x, y) with the line coordinate i == v: the other coordinate's lowest and highest."""
    hit = [a[1-i]+(b[1-i]-a[1-i])*(v-a[i])/(b[i]-a[i]) for a, b in zip(pts, pts[1:]+pts[:1]) if (a[i]-v)*(b[i]-v) <= 0 and a[i] != b[i]]
    return (min(hit), max(hit)) if len(hit) > 1 else None
def strings(pts, step, t, c):
    """Square grid of threads filling an outline, in the plane z = 0."""
    out = []
    for i in (0, 1):
        lo, hi = min(p[i] for p in pts), max(p[i] for p in pts); mid = (lo+hi)/2; n = int((hi-lo)/2/step)
        for k in range(-n, n+1):
            v = mid+k*step; h = chord(pts, v, i)
            if not h or h[1]-h[0] < step: continue
            a, b = [0, 0, 0], [0, 0, 0]; a[i] = b[i] = v; a[1-i], b[1-i] = h
            out.append(rod(f"s{i}_{k+n}", a, b, t, c))
    return out
def loop(n, pts, r, c):
    return grp(n, [rod(f"{n}{i}", (*a, 0), (*b, 0), r, c, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1]))])
def wraps(y0, y1, r, c, step=.022, tilt=12):
    """Raised turns of tape on a grip."""
    return [grp(f"wrap{i}", [torus("t", [0, 0, 0], r, .0022, c)], at=[0, y0+i*step, 0], rotate=[0, 0, tilt]) for i in range(int((y1-y0)/step)+1)]


@piece("tennis_net")
def tennis_net():
    # 12.8 m between posts, 1.07 m high at the posts, 0.914 m in the middle
    G, C, N = "#2f8a5c", "#f4f3ee", "#4d7a63"
    X, lo = 6.4, .07
    top = lambda x: .90+.13*x/X
    step = .11
    net = [rod(f"v{i}", [step*(i+.5), lo, 0], [step*(i+.5), top(step*(i+.5)), 0], .015, N, mirror="x") for i in range(int(X/step))]
    net += [rod(f"h{k}", [-X, y, 0], [X, y, 0], .015, N) for k, y in enumerate([.18+.11*k for k in range(7)])]
    net += [rod(f"h_top{k}", [(y-.90)/.13*X, y, 0], [X, y, 0], .015, N, mirror="x") for k, y in enumerate([.95])]
    band = [rod("band", [0, top(0), 0], [X, top(X), 0], .048, C, round_=.6, mirror="x"),
            bx("strap", -.03, .03, lo-.05, top(0), -.022, .022, C)]
    foot = [bx("hem", -X, X, lo-.025, lo+.025, -.018, .018, G),
            cyl("post", [X+.05, .535, 0], .085, 1.07, G, round=.25, mirror="x"), cyl("cap", [X+.05, 1.085, 0], .1, .05, G, round=.5, mirror="x"),
            cyl("flange", [X+.05, .025, 0], .14, .05, G, round=.3, mirror="x")]
    wind = [cyl("drum", [X+.135, .72, 0], .05, .09, STEEL, axis="x"), rod("axle", [X+.11, .72, 0], [X+.21, .72, 0], .02, STEEL),
            rod("crank", [X+.2, .72, 0], [X+.2, .61, .06], .018, STEEL, round_=1), rod("knob", [X+.2, .61, .05], [X+.2, .61, .13], .024, STEEL, round_=1),
            cyl("buckle", [0, .2, .024], .03, .02, STEEL, axis="z")]
    return "Tennis net 12.8 m: green posts with a winder, white tape on top dipping to a centre strap, square mesh", [
        layer("Rope", "rope", net), layer("Cloth_tape", "canvas", band), layer("Steel", "steel", foot, finish="painted"), layer("Steel_winder", "steel", wind)], SPORT


@piece("golf_ball")
def golf_ball():
    # 43 mm, dimpled
    R, rd, deep, C = .0214, .0037, .00072, "#f2f2ee"
    q = R+rd-deep
    kids = [ball("ball", [0, R, 0], 2*R, C)]
    for i, (lat, n) in enumerate([(0, 22), (18, 21), (-18, 21), (36, 18), (-36, 18), (54, 13), (-54, 13), (72, 7), (-72, 7)]):
        kids.append(grp(f"ring{i}", [ball("d", [q*cs(lat), q*sn(lat), 0], 2*rd, C, mode="sub")], at=[0, R, 0], repeat=rad(n, 0), mode="sub"))
    kids.append(ball("pole", [0, R+q, 0], 2*rd, C, mode="sub"))
    return "Golf ball 43 mm with rings of real dimples", [layer("Plastic", "plastic", [grp("golf", kids)])], SPORT


@piece("golf_club")
def golf_club():
    # driver 1.14 m, head 12.5 cm, lie 60 degrees
    H, G = "#34373d", "#26272a"
    dx = -.27
    def bulb(n, c, t=0, **k):
        return grp(n, [ball("crown", [dx, .036, -.008], [.158-t, .090-t, .132-t], c), ball("heel", [dx+.042, .040, .004], [.070-t, .068-t, .084-t], c, blend=.014)], **k)
    head = grp("head", [bulb("form", H), bx("sole", dx-.1, dx+.1, 0, .12, -.1, .1, H, mode="intersect", blend=.008), bx("face_cut", dx-.1, dx+.1, -.01, .12, -.1, .036, H, mode="intersect", blend=.005)])
    face = [grp("face", [bulb("plate", "#d3d6da", .006), bx("slab", dx-.1, dx+.1, .006, .12, .030, .041, "#d3d6da", mode="intersect", blend=.002)])]
    face += [bx(f"line{i}", dx-.028, dx+.028, y-.0017, y+.0017, .038, .0425, "#777d83") for i, y in enumerate((.024, .037, .050))]
    d = (cs(60), sn(60))
    at = lambda s: [dx+.042+d[0]*s, .045+d[1]*s, -.006]
    shaft = [rod("hosel", at(-.012), at(.075), .0115, "#24262a", round_=.3), rod("ferrule", at(.072), at(.095), .0095, "#e8e8e8"), rod("shaft", at(.06), at(.86), .0065, STEEL)]
    grip = [rod("grip", at(.82), at(1.08), .0125, G, round_=.3), rod("grip_top", at(.95), at(1.09), .0142, G, round_=.6), rod("collar", at(.815), at(.832), .014, "#e8e8e8")]
    return "Driver: black rounded head with a silver face, long steel shaft, rubber grip", [
        layer("Steel_head", "steel", [head], finish="painted"), layer("Steel", "stainless_steel", face+shaft), layer("Rubber", "rubber", grip)], HELD


@piece("golf_bag")
def golf_bag():
    # cart bag 85 cm, clubs to 1.15 m
    N, C, D = "#56658c", "#f1ead8", "#383c46"
    body = shell("tube", [[.140, .06], [.158, .2], [.150, .5], [.168, .83]], .018, N, floor=.03)
    pockets = [box("low", [0, .27, .140], [.23, .27, .11], N, round=.7), box("mid", [0, .54, .142], [.17, .18, .07], N, round=.7),
               box("side", [.148, .38, 0], [.075, .38, .19], N, round=.7)]
    panel = grp("panel", [lathe("skin", [0, 0, 0], [[.165, .2], [.156, .5], [.174, .79]], C), lathe("in", [0, 0, 0], [[.14, .1], [.14, .5], [.15, .9]], C, mode="sub"),
                          box("strip", [.040, .5, .15], [.21, .9, .3], C, rotate=[0, 0, -9], mode="intersect", blend=.012)])
    trim = [panel, box("flap", [0, .385, .192], [.185, .045, .024], C, round=.6), box("flap2", [0, .615, .175], [.135, .035, .02], C, round=.6)]
    zips = [torus("zip", [-.04, .29, .196], .045, .0055, D, axis="z"), rod("pull", [-.04, .338, .198], [-.015, .31, .202], .006, STEEL, round_=1)]
    black = [shell("base", [[.165, 0], [.168, .06], [.15, .11]], .025, D, floor=.05), ring("rim", .80, .86, .182, .148, D),
             bx("div_x", -.155, .155, .79, .845, -.008, .008, D), bx("div_z", -.008, .008, .79, .845, -.155, .155, D)]
    strap = [bent("strap", [(-.15, .80, .03), (-.245, .72, .05), (-.255, .45, .06), (-.215, .30, .05), (-.14, .24, .04)], .022, "#46527a", f=.09),
             bent("handle", [(-.07, .83, -.165), (-.06, .72, -.215), (.06, .72, -.215), (.07, .83, -.165)], .017, "#46527a", f=.05),
             ball("ring_a", [-.165, .80, .03], .038, STEEL), ball("ring_b", [-.147, .245, .04], .038, STEEL)]
    shafts, heads = [], []
    for i, (bxx, bz, tx, tz, ty, big) in enumerate([(-.06, -.05, -.16, -.06, 1.13, 1), (.01, -.08, -.03, -.12, 1.08, 0), (.07, -.04, .09, -.05, 1.06, 0),
                                               (.08, .04, .15, .03, .99, 0), (-.06, .05, -.13, .07, .98, 0), (.0, .0, .025, .02, 1.02, 0)]):
        shafts.append(rod(f"shaft{i}", [bxx*.6, .05, bz*.6], [tx, ty, tz], .007, STEEL))
        s = -1 if tx < 0 else 1
        if big: heads.append(ball(f"wood{i}", [tx-.025, ty+.012, tz+.01], [.14, .085, .11], "#9aa0a8", rotate=[0, 0, 12]))
        else:
            heads.append(box(f"iron{i}", [tx+s*.036, ty+.01, tz], [.10, .062, .032], "#dde0e4", round=.7, rotate=[0, 0, s*24]))
            heads.append(rod(f"hosel{i}", [tx, ty-.03, tz], [tx+s*.01, ty+.01, tz], .013, "#dde0e4", round_=.5))
    return "Golf bag: navy tube bag with cream panel, front pockets, shoulder strap, divided top and six clubs", [
        layer("Leather", "leather", [body]+pockets, hollow=True), layer("Leather_trim", "leather", trim, hollow=True), layer("Plastic", "plastic", black+zips[:1]),
        layer("Leather_strap", "leather", strap[:2]), layer("Steel", "stainless_steel", strap[2:]+zips[1:]+shafts+heads)], SPORT


@piece("golf_flag_hole")
def golf_flag_hole():
    # round piece of green 1.3 m, hole 10.8 cm, flagstick 2.13 m
    G, E, W, R = "#6f9e3f", "#8a6440", "#eeeeea", "#d8382f"
    hole = lambda c: cyl("hole", [0, .06, 0], .066, .09, c, mode="sub")
    turf = [cyl("turf", [0, .05, 0], .66, .04, G, round=.5), hole(G)]
    soil = [cyl("soil", [0, .018, 0], .645, .036, E, round=.3), hole(E)]
    cup = [ring("liner", .015, .074, .072, .052, W), cyl("floor", [0, .022, 0], .062, .014, "#55595a")]
    pole = [rod("pole", [0, .02, 0], [0, 2.14, 0], .012, W), rod("base", [0, .02, 0], [0, .42, 0], .016, W), ball("tip", [0, 2.14, 0], .035, W)]
    flag, n, L = [], 10, .50
    z = lambda x: .045*math.sin(x/L*2*math.pi)*(x/L)**.5
    for i in range(n):
        a, b = L*i/n, L*(i+1)/n; m = (a+b)/2
        h = .34-.07*m/L; y = 1.94-.035*(m/L)**2
        flag.append(box(f"f{i}", [.008+m, y, (z(a)+z(b))/2], [math.hypot(b-a, z(b)-z(a))+.008, h, .022], R, round=.2,
                        rotate=[0, round(-math.degrees(math.atan2(z(b)-z(a), b-a)), 2), round(-4*m/L, 2)]))
    return "Golf hole: a round of putting green with the cup, white flagstick and waving red flag", [
        layer("Grass", "grass", turf), layer("Soil", "soil", soil), layer("Plastic", "plastic", cup), layer("Steel", "steel", pole, finish="painted"), layer("Cloth", "cloth", flag)], SPORT


@piece("baseball_base")
def baseball_base():
    # 38 cm square cushion, 8 cm thick, on three ground stakes and a fourth
    W = "#ecebe4"
    y0, y1 = .12, .20
    pad = grp("pad", [bx("cushion", -.19, .19, y0, y1, -.19, .19, W, round=.35),
                      grp("seams", [bx("sx", -.172, .172, y1-.004, y1+.02, -.003, .003, W), bx("sz", -.003, .003, y1-.004, y1+.02, -.172, .172, W)], mode="sub"),
                      grp("frame", [bx("o", -.163, .163, y1-.004, y1+.02, -.163, .163, W), bx("i", -.157, .157, y1-.03, y1+.04, -.157, .157, W, mode="sub")], mode="sub"),
                      grp("side", [bx("o", -.2, .2, y0+.022, y0+.028, -.2, .2, W), bx("i", -.186, .186, y0, y1, -.186, .186, W, mode="sub")], mode="sub")])
    spikes = [lathe("spike", [.135, 0, .135], [[.001, 0], [.012, .035], [.012, .125]], "#a9aeb4", mirror="xz"),
              cyl("washer", [.135, .117, .135], .022, .014, "#a9aeb4", mirror="xz")]
    return "Baseball base: white padded square with stitched seams on four metal stakes", [layer("Rubber", "rubber", [pad], rough=.55), layer("Steel", "steel", spikes)], SPORT


@piece("hockey_puck")
def hockey_puck():
    # 76 mm across, 25.4 mm thick
    B = "#5c5f66"
    puck = grp("puck", [lathe("disc", [0, 0, 0], [[.0345, 0], [.0381, .0035], [.0381, .0219], [.0345, .0254]], B),
                        torus("lip", [0, .0254, 0], .031, .0009, B, mode="sub"),
                        ring("band", .0055, .0199, .045, .0373, B, mode="sub")])
    knurl = grp("knurl", [box("k", [.037, .0127, 0], [.0018, .015, .002], B)], repeat=rad(56, 0))
    return "Ice hockey puck: black rubber, bevelled edges, knurled side band", [layer("Rubber", "rubber", [puck, knurl], rough=.6)], SPORT


@piece("hockey_goal")
def hockey_goal():
    # 1.83 x 1.22 m mouth, 1.0 m deep at the ice, 0.5 m at the top
    RED, W = "#cf2f2c", "#e9e9e4"
    X, H, r = .915, 1.22, .03
    prof = [(-.50, H), (-.66, 1.05), (-.72, .72), (-.78, .38), (-1.02, .08)]   # (z, y) down the back
    def back(y):
        for (z0, a), (z1, b) in zip(prof, prof[1:]):
            if b <= y <= a: return z1+(z0-z1)*(y-b)/(a-b)
        return prof[-1][0]
    def height(z):
        if z >= prof[0][0]: return H
        for (z0, a), (z1, b) in zip(prof, prof[1:]):
            if z1 <= z <= z0: return b+(a-b)*(z-z1)/(z0-z1)
        return .05
    t = .008
    net = []
    for i in range(1, 20):   # over the top and down the back
        x = -X+i*2*X/20
        path = [(x, H, 0)]+[(x, y, z) for z, y in prof]
        net += [rod(f"d{i}_{k}", a, b, t, W, round_=1) for k, (a, b) in enumerate(zip(path, path[1:]))]
    for k, z in enumerate((-.1, -.2, -.3, -.4)): net.append(rod(f"top{k}", [-X, H, z], [X, H, z], t, W))
    for k in range(12):
        y = .13+k*.095
        net.append(rod(f"bk{k}", [-X, y, back(y)], [X, y, back(y)], t, W))
        net.append(rod(f"sh{k}", [X, y, 0], [X, y, back(y)], t, W, mirror="x"))
    for k in range(1, 11):
        z = -k*.095
        net.append(rod(f"sv{k}", [X, .03, z], [X, height(z), z], t, W, mirror="x"))
    edge = [bent("edge", [(X, H, -.02)]+[(X, y, z) for z, y in prof]+[(X, .04, -1.0)], .022, W, f=.08, mirror="x"),
            rod("back_top", [-X, H, -.50], [X, H, -.50], .022, W, round_=1), rod("strut", [0, H, -.50], [0, .04, -.93], .025, W, round_=1),
            bent("skirt", [(X, .085, -.04), (X, .085, -.75), (.66, .085, -1.0), (-.66, .085, -1.0), (-X, .085, -.75), (-X, .085, -.04)], .04, W, f=.18)]
    frame = [rod("post", [X, 0, 0], [X, H, 0], r, RED, round_=.3, mirror="x"), bent("bar", [(X, H-.08, 0), (X, H, 0), (-X, H, 0), (-X, H-.08, 0)], r, RED, f=.07),
             bent("base", [(X, r, 0), (X, r, -.75), (.66, r, -1.02), (-.66, r, -1.02), (-X, r, -.75), (-X, r, 0)], r, RED, f=.2)]
    return "Ice hockey goal: red tube frame, deep rounded base, white net over top, back and sides", [
        layer("Steel", "steel", frame, finish="painted", hollow=True), layer("Rope", "rope", net), layer("Cloth", "canvas", edge)], SPORT


@piece("hockey_mask")
def hockey_mask():
    # 21 x 28 cm moulded face guard
    C, D = "#e6e2d6", "#35373b"
    def egg(n, t, **k):
        return grp(n, [ball("upper", [0, .165, 0], [.21-t, .23-t, .165-t], C), ball("chin", [0, .083, 0], [.158-t, .166-t, .156-t], C, blend=.05)], **k)
    nose = spl("nose", [[0, .185, .074, .006], [0, .150, .083, .009], [0, .122, .086, .013]], C, blend=.018)
    brow = spl("brow", [[-.07, .192, .058, .006], [-.035, .202, .075, .007], [0, .192, .079, .007], [.035, .202, .075, .007], [.07, .192, .058, .006]], C, blend=.015)
    cuts = [ball("eye", [.040, .166, .08], [.05, .034, .18], C, mode="sub", mirror="x")]
    holes = [(.016, .094), (.046, .093), (.0, .070), (.030, .068), (.014, .046), (.044, .046), (.0, .026), (.022, .246), (.056, .232), (.020, .220), (.076, .200), (.070, .125)]
    for i, (x, y) in enumerate(holes):
        cuts.append(ball(f"hole{i}", [x, y, .08], [.014, .014, .18], C, mode="sub", **({"mirror": "x"} if x else {})))
    shell_ = grp("mask", [egg("outer", 0), nose, brow, egg("inner", .013, mode="sub"), bx("front", -.2, .2, -.1, .4, .004, .2, C, mode="intersect", blend=.004), *cuts])
    tabs = [box("tab_hi", [.102, .172, .009], [.018, .045, .018], D, round=.4, mirror="x"), box("tab_lo", [.077, .082, .009], [.018, .04, .018], D, round=.4, rotate=[0, 0, -24]),
            box("tab_lo2", [-.077, .082, .009], [.018, .04, .018], D, round=.4, rotate=[0, 0, 24]), box("tab_top", [0, .277, .012], [.044, .018, .024], D, round=.4)]
    return "Goalie face mask: plain moulded white shell with eye openings and breathing holes, black strap tabs", [
        layer("Plastic", "plastic", [shell_]), layer("Plastic_tabs", "plastic", tabs)], {"mount": "held", "setting": ["arena"], "sockets": {"worn": {"fits": "head", "at": [0, .155, 0], "size": .19}}}


@piece("field_hockey_stick")
def field_hockey_stick():
    # 95 cm, J-shaped head
    WD, D, G = "#bd7f42", BLACK, "#e4dac2"
    path = [(0, .235), (0, .085), (.008, .048), (.032, .030), (.064, .030), (.090, .046), (.100, .075), (.100, .095)]
    head = grp("head", [rod(f"j{i}", (*a, 0), (*b, 0), .029, WD, round_=1) for i, (a, b) in enumerate(zip(path, path[1:]))]+[bx("flat", -.1, .2, -.05, .3, -.016, .016, WD, mode="intersect", blend=.006)])
    wood = [head, rod("band", [0, .42, 0], [0, .575, 0], .0175, "#cf9350")]
    tape = [grp("black", [rod("b", [0, .17, 0], [0, .425, 0], .027, D), bx("flat", -.05, .05, 0, .5, -.018, .018, D, mode="intersect", blend=.006)]),
            rod("ring", [0, .57, 0], [0, .60, 0], .0188, D)]
    grip = [rod("grip", [0, .595, 0], [0, .93, 0], .0175, G)]+wraps(.61, .91, .0172, G, step=.026, tilt=18)
    cap = [rod("cap", [0, .925, 0], [0, .95, 0], .0195, "#8d6b45", round_=.5)]
    return "Field hockey stick: flat hooked wooden head, black taped lower shaft, wrapped grip", [
        layer("Lumber", "lumber", wood+cap, finish="varnished"), layer("Rubber", "rubber", tape), layer("Cloth", "cloth", grip)], HELD


@piece("cricket_bat")
def cricket_bat():
    # 96 cm: blade 56 x 10.8 cm, flat face to +z, spine behind
    W, WD, G = "#e3c08c", "#a8733c", "#7a5233"
    # back of the blade: two flat planes meeting in a ridge
    def side(n, s):
        a = 20*s
        return box(n, [s*.2*sn(20)+0, .3, -.040+.2*cs(20)], [.6, .9, .4], W, rotate=[0, a, 0], mode="intersect", blend=.006)
    blade = grp("blade", [bx("stock", -.054, .054, 0, .61, -.040, .012, W), side("plane_r", 1), side("plane_l", -1),
                          grp("swell_hi", [bx("k", -.1, .1, -.5, .5, 0, .3, W)], at=[0, .40, -.040], rotate=[8, 0, 0], mode="intersect", blend=.02),
                          grp("swell_lo", [bx("k", -.1, .1, -.5, .5, 0, .3, W)], at=[0, .14, -.040], rotate=[-7, 0, 0], mode="intersect", blend=.02),
                          poly("outline", [(-.036, 0), (.036, 0), (.054, .022), (.054, .545), (.018, .60), (-.018, .60), (-.054, .545), (-.054, .022)], -.06, .03, W, soft=.01, mode="intersect", blend=.01)])
    splice = [poly("splice", [(-.007, .41), (.007, .41), (.024, .598), (-.024, .598)], .004, .0135, WD)]
    handle = [rod("neck", [0, .56, -.006], [0, .66, -.006], .0185, BLACK, round_=.3)]
    grip = [rod("grip", [0, .645, -.006], [0, .93, -.006], .0175, G), grp("turns", wraps(.66, .915, .0172, G, step=.023, tilt=14), at=[0, 0, -.006]),
            rod("knob", [0, .93, -.006], [0, .962, -.006], .022, "#a8774a", round_=.5)]
    return "Cricket bat: pale willow blade with a ridged back, V splice and wrapped handle", [
        layer("Lumber", "lumber", [blade, *splice], finish="varnished"), layer("Rubber_neck", "rubber", handle), layer("Rubber", "rubber", grip)], HELD


@piece("cricket_ball")
def cricket_ball():
    # 72 mm, red leather, raised seam with rows of white stitches
    R, RED, W = .036, "#a92a27", "#efe6d2"
    def row(n, h, slant):
        rr = math.sqrt(R*R-h*h)
        return grp(n, [box("s", [rr+.0001, h, 0], [.0016, .0011, .0036], W, round=.5, rotate=[slant, 0, 0])], repeat=rad(46, 0))
    seam = [torus("ridge", [0, 0, 0], R-.0006, .0016, "#8f201f"), grp("g1", [torus("g", [0, .0052, 0], R-.0004, .0007, RED)])]
    ball_ = grp("ball", [ball("b", [0, 0, 0], 2*R, RED), torus("groove", [0, .0105, 0], math.sqrt(R*R-.0105**2), .0006, RED, mode="sub")])
    turn = dict(at=[0, R+.001, 0], rotate=[8, -20, -38])
    leather = [grp("leather", [ball_, seam[0]], **turn)]
    stitches = [grp("stitches", [row("r1", .0030, 38), row("r2", -.0030, -38), row("r3", .0075, 38), row("r4", -.0075, -38)], **turn)]
    return "Cricket ball: polished red leather with a raised seam and white stitching", [layer("Leather", "leather", leather, rough=.3, finish="polished"), layer("Cotton", "cotton", stitches)], SPORT


@piece("badminton_racket")
def badminton_racket():
    # 67 cm: small round-oval head 22 x 28 cm, long thin shaft
    BL, W = "#4a5fae", "#e9e9e6"
    cy, a, b = .528, .108, .137
    out = [(a*math.cos(2*math.pi*i/30), cy+b*math.sin(2*math.pi*i/30)) for i in range(30)]
    frame = [loop("frame", out, .0062, BL), rod("tee", [0, .365, 0], [0, .395, 0], .0085, BL, round_=.6)]
    shaft = [rod("shaft", [0, .2, 0], [0, .39, 0], .0048, STEEL), lathe("cone", [0, 0, 0], [[.0135, .19], [.006, .235]], BL)]
    grip = [rod("grip", [0, .004, 0], [0, .195, 0], .0125, BLACK), rod("butt", [0, 0, 0], [0, .016, 0], .0155, BLACK, round_=.4)]+wraps(.028, .182, .0124, BLACK)
    return "Badminton racket: light blue oval head, thin steel shaft, wrapped black grip, square stringing", [
        layer("Aluminium", "aluminium", frame, finish="painted"), layer("Steel", "steel", shaft), layer("Plastic", "plastic", strings(out, .019, .0022, W)), layer("Rubber", "rubber", grip)], HELD


@piece("squash_racket")
def squash_racket():
    # 68.5 cm: long teardrop head 21.5 cm wide running down into an open throat
    F, D, W = "#dfe1e4", BLACK, "#eeeeea"
    half = [(0, .678), (.050, .670), (.088, .645), (.106, .598), (.106, .545), (.092, .480), (.068, .420), (.038, .360), (.016, .300), (.008, .235)]
    out = half+[(-x, y) for x, y in half[::-1][1:-1]]
    cy = .375
    bed = [(x*.98, y) for x, y in half[:7]]+[(.046, cy), (-.046, cy)]+[(-x*.98, y) for x, y in half[1:7][::-1]]
    frame = [loop("frame", out, .0078, F), rod("bridge", [-.05, cy, 0], [.05, cy, 0], .0068, F, round_=1)]
    tips = [grp(f"guard{i}", [rod("g", (*a, 0), (*b, 0), .0088, D, round_=1)], mirror="x") for i, (a, b) in enumerate(zip(half[:3], half[1:3]))]
    shaft = [lathe("neck", [0, 0, 0], [[.015, .18], [.0115, .25], [.008, .285]], F)]
    grip = [rod("grip", [0, .004, 0], [0, .19, 0], .0145, D), rod("butt", [0, 0, 0], [0, .018, 0], .018, D, round_=.4)]+wraps(.03, .175, .0143, D, step=.026, tilt=16)
    return "Squash racket: long teardrop head with an open throat, black bumper and grip, square stringing", [
        layer("Aluminium", "aluminium", frame+shaft, finish="painted"), layer("Plastic", "plastic", tips), layer("Plastic_strings", "plastic", strings(bed, .019, .0022, "#c9ccd2")), layer("Rubber", "rubber", grip)], HELD


@piece("shuttlecock")
def shuttlecock():
    # 85 mm: cork 26 mm, 16 goose feathers opening to 66 mm
    C, W, D = "#efe9da", "#f4f2ea", "#2f3236"
    cork = [lathe("cork", [0, 0, 0], [[.001, 0], [.0075, .0017], [.0115, .006], [.0132, .0125], [.0132, .021]], C)]
    band = [lathe("band", [0, 0, 0], [[.0136, .0165], [.0136, .0235], [.0118, .025]], D)]
    r0, y0, r1, y1 = .0108, .022, .0322, .084
    tilt = math.degrees(math.atan2(r1-r0, y1-y0)); L = math.hypot(r1-r0, y1-y0)
    vane = poly("vane", [(-.0026, L*.42), (.0026, L*.42), (.0072, L*.68), (.0066, L*.90), (0, L*1.04), (-.0066, L*.90), (-.0072, L*.68)], -.0006, .0006, W)
    feather = grp("feather", [grp("lean", [rod("quill", [0, 0, 0], [0, L*.92, 0], .00095, W), grp("flat", [vane], rotate=[0, 97, 0])], at=[r0, y0, 0], rotate=[0, 0, -tilt])], repeat=rad(16, 0))
    def thread(n, f): return torus(n, [0, y0+(y1-y0)*f, 0], r0+(r1-r0)*f, .0009, W)
    return "Shuttlecock: rounded cork with a dark band and sixteen feathers tied by two threads", [
        layer("Cork", "cork", cork), layer("Cloth_band", "cloth", band), layer("Feather", "feather", [feather]), layer("Cotton", "cotton", [thread("t1", .16), thread("t2", .34)])], SPORT


@piece("ping_pong_paddle")
def ping_pong_paddle():
    # 26 cm: blade 15.2 x 16 cm, flared handle
    W, WD, RED = "#e6c38e", "#b98250", "#e24642"
    cy = .180
    keep = lambda c, y: bx("above", -.1, .1, y, .4, -.05, .05, c, mode="intersect", blend=.003)
    blade = [grp("blade", [cylz("b", [0, cy, 0], .076, .081, .008, W), keep(W, .103)]),
             poly("neck", [(-.015, .085), (.015, .085), (.040, .125), (-.040, .125)], -.0042, .0042, W)]
    red = [grp("red", [cylz("r", [0, cy, .0055], .0745, .0795, .0045, RED, round=.3), keep(RED, .120)])]
    black = [grp("black", [cylz("r", [0, cy, -.0055], .0745, .0795, .0045, BLACK, round=.3), keep(BLACK, .120)])]
    handle = [grp("handle", [lathe("h", [0, 0, 0], [[.0165, 0], [.018, .006], [.0128, .035], [.0128, .075], [.0165, .10], [.012, .122]], WD),
                             bx("flat", -.05, .05, -.01, .2, -.012, .012, WD, mode="intersect", blend=.006)])]
    return "Table tennis paddle: red and black rubber on a wooden blade, flared wooden handle", [
        layer("Plywood", "plywood", blade), layer("Lumber", "lumber", handle, finish="varnished"), layer("Rubber", "rubber", red+black)], HELD


run(__file__)
