"""Grow sheet 30, rows 5 and 6: balls, rings, lanes and gym things."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

TUBE = "#a6abb0"; BLACK = "#3a3c41"; DARK = "#5a5d63"; PAD = "#484a52"


def caps(n, x, z, w=.07, h=.075, d=.09, **k):
    return bx(n, x-w/2, x+w/2, 0, h, z-d/2, z+d/2, BLACK, round=.012, **k)


@piece("ping_pong_ball")
def ping_pong_ball():
    # 40 mm
    C = "#f4f2ea"
    s = [ball("ball", [0, .02, 0], .04, C), bx("join", -.03, .03, .0196, .0204, -.03, .03, "#e4e1d7", mode="seam", blend=.00018)]
    return "Table tennis ball 40 mm, white, fine join line", [layer("Plastic", "plastic", s, hollow=True)], {"mount": "surface"}


@piece("rugby_ball")
def rugby_ball():
    # 29 cm long, 19 cm across; lies on its side, laces up and to the front
    L, R, C = .145, .095, "#ad5a30"
    r_at = lambda x: R*max(1-(x/L)**2, 0)**.72
    xs = [-L, -.142, -.132, -.115, -.092, -.064, -.032, 0, .032, .064, .092, .115, .132, .142, L]
    body = [lathe("body", [0, R, 0], [[max(r_at(x), .004), x] for x in xs], C, axis="x"),
            grp("panels", [bx("a", -.16, .16, -.0014, .0014, -.11, .11, "#74371c")], at=[0, R, 0], rotate=[-22, 0, 0], mode="seam", blend=.0022),
            grp("panels2", [bx("b", -.16, .16, -.0014, .0014, -.11, .11, "#74371c")], at=[0, R, 0], rotate=[68, 0, 0], mode="seam", blend=.0022)]
    A = math.radians(38)
    def on(x, a, out=0): r = r_at(x)+out; return [x, R+r*math.cos(a), r*math.sin(a)]
    T = "#e3d4b0"; laces = []
    for i, (a, b) in enumerate(zip([-.064, -.032, 0, .032], [-.032, 0, .032, .064])):
        laces.append(rod(f"spine{i}", on(a, A, .0012), on(b, A, .0012), .0032, T, round_=1))
    for i in range(7):
        x = -.054+i*.018
        laces += [rod(f"st{i}a", on(x, A-.21, .0006), on(x, A, .0048), .0038, T, round_=1), rod(f"st{i}b", on(x, A, .0048), on(x, A+.21, .0006), .0038, T, round_=1)]
    return "Rugby ball 29 cm: four leather panels, laced on top", [layer("Leather", "leather", body, hollow=True), layer("Cotton_lace", "cotton", laces)]


@piece("kettlebell")
def kettlebell():
    # 16 kg cast iron: 21 cm bell, 29 cm high
    C = "#6c6f74"
    prof = [[.062, 0], [.072, .004], [.092, .024], [.103, .052], [.106, .086], [.101, .122], [.086, .154], [.062, .179], [.035, .193], [.004, .198]]
    body = [lathe("bell", [0, 0, 0], prof, C),
            spl("handle", [[.060, .138, 0, .028], [.087, .206, 0, .0195], [.085, .264, 0, .018], [.048, .295, 0, .018], [0, .298, 0, .018]], C, blend=.018, mirror="x"),
            bx("flat", -.2, .2, .0, .25, .097, .2, "#595c61", mode="sub", blend=.004)]
    return "Kettlebell, one iron casting: round bell, flat foot and face, arched handle", [layer("Cast_iron", "cast_iron", body, rough=.45)]


@piece("exercise_ball")
def exercise_ball():
    # 65 cm, a little flat where it rests
    C = "#55a0de"; R = .325
    s = [ball("ball", [0, R-.008, 0], 2*R, C),
         grp("ribs", [bx("rib", -.4, .4, -.0025, .0025, -.4, .4, "#4389c6", repeat=lin(1, 13, 1, 0, .046, 0))], at=[0, R, 0], rotate=[14, 0, 0], mode="seam", blend=.0038),
         bx("floor", -.4, .4, -.1, 0, -.4, .4, C, mode="sub")]
    valve = [cyl("plug", [0, R*2-.012, .03], .018, .012, "#3a78ad", round=.3, rotate=[6, 0, 0])]
    return "Gym ball 65 cm with moulded ribs", [layer("Plastic", "plastic", s+valve, hollow=True, rough=.3)]


@piece("yoga_mat")
def yoga_mat():
    # 61 cm wide, 12 mm thick, rolled from the far end
    C, D = "#a574c8", "#6c468c"; R, zc, T, W = .088, -.36, .013, .305
    s = [bx("sheet", -W, W, 0, T, zc, .50, C, round=.004), cyl("roll", [0, R, zc], R, 2*W, C, axis="x", round=.06),
         cyl("core", [0, R, zc], .022, 1, D, axis="x", mode="sub", round=0)]
    pts = []; phi = 0.0
    while True:
        r = R-.0145-.0175*phi/(2*math.pi)
        if r < .030: break
        pts.append([W, R-r*math.cos(phi), zc-r*math.sin(phi)]); phi += math.radians(24)
    pts = [[W, R-(R-.0145)*math.cos(q), zc-(R-.0145)*math.sin(q)] for q in (math.radians(-22),)] + pts
    s.append(grp("spiral", [rod(f"g{i}", a, b, .0042, D, round_=1, mirror="x") for i, (a, b) in enumerate(zip(pts, pts[1:]))], mode="sub"))
    return "Yoga mat, 61 cm wide, partly rolled from one end in a tight spiral", [layer("Foam", "foam", s, rough=.85)]


@piece("balance_beam")
def balance_beam():
    # 5 m long, top at 1.25 m, 10 cm wide, 16 cm deep
    W = "#dcae74"
    beam = [bx("beam", -2.46, 2.46, 1.09, 1.25, -.06, .06, W, round=.03)]
    ends = [bx("end", 2.45, 2.51, 1.085, 1.255, -.064, .064, "#777b80", round=.012, mirror="x")]
    frame = [rod("leg", [2.05, .08, 0], [1.6, 1.10, 0], .048, TUBE, mirror="x"),
             rod("fork", [1.80, .65, 0], [2.08, 1.10, 0], .036, TUBE, mirror="x"),
             rod("foot", [2.05, .045, -.5], [2.05, .045, .5], .042, TUBE, mirror="x"),
             bx("shoe", 1.5, 1.7, 1.05, 1.095, -.05, .05, TUBE, mirror="x"),
             bx("shoe2", 1.98, 2.18, 1.05, 1.095, -.05, .05, TUBE, mirror="x")]
    feet = [caps("cap", 2.05, .53, .13, .09, .12, mirror="xz")]
    return "Balance beam 5 m: padded wooden beam on two forked steel legs", [layer("Wood", "lumber", beam), layer("Steel", "steel", frame+ends, hollow=True, finish="painted"), layer("Rubber", "rubber", feet)]


@piece("pommel_horse")
def pommel_horse():
    # body 1.6 m long, top at 1.15 m, two pommels 12 cm high
    C = "#c87c40"
    body = [bx("body", -.8, .8, .77, 1.15, -.175, .175, C, round=.7),
            bx("belly", -.9, .9, .6, .835, -.3, .3, C, mode="sub", blend=.02),
            grp("seam_ends", [bx("e", .66, .668, .7, 1.3, -.3, .3, "#83461d")], mode="seam", blend=.006, mirror="x"),
            bx("welt", -.9, .9, .915, .923, -.3, .3, "#83461d", mode="seam", blend=.006)]
    G = "#c9c6bd"
    grips = [grp("pommel", [bent("arch", [(-.085, 1.13, 0), (-.085, 1.285, 0), (.085, 1.285, 0), (.085, 1.13, 0)], .026, G, f=.07, seg=5),
                            cyl("base", [.085, 1.152, 0], .038, .022, G, mirror="x", round=.3)], at=[.22, 0, 0])]
    other = [grp("pommel2", [bent("arch", [(-.085, 1.13, 0), (-.085, 1.285, 0), (.085, 1.285, 0), (.085, 1.13, 0)], .026, G, f=.07, seg=5),
                             cyl("base", [.085, 1.152, 0], .038, .022, G, mirror="x", round=.3)], at=[-.22, 0, 0])]
    frame = [rod("leg", [.66, .06, 0], [.46, .85, 0], .040, TUBE, mirror="x"),
             rod("strut", [.62, .2, 0], [.66, .85, 0], .030, TUBE, mirror="x"),
             bx("plate", .38, .74, .815, .845, -.09, .09, TUBE, round=.008, mirror="x"),
             rod("foot", [.66, .035, -.44], [.66, .035, .44], .033, TUBE, mirror="x")]
    feet = [caps("cap", .66, .46, .1, .07, .1, mirror="xz")]
    return "Pommel horse: leather body, two arched pommels, two splayed steel stands", [layer("Leather", "leather", body, hollow=True), layer("Wood_pommels", "lumber", grips+other, finish="painted"), layer("Steel", "steel", frame, hollow=True, finish="painted"), layer("Rubber", "rubber", feet)]


@piece("gymnastics_rings")
def gymnastics_rings():
    # rings 23.5 cm outside, 2.9 cm thick, 50 cm apart, hung by 70 cm straps from a ceiling rail
    W, S_ = "#e6bd85", "#dccba6"
    rings = [torus("ring", [.25, .1175, 0], .1025, .015, W, axis="z", mirror="x")]
    straps = [bx("loop", .228, .272, .188, .262, -.022, .022, S_, round=.008, mirror="x"),
              bx("strap", .231, .269, .24, .92, -.006, .006, S_, mirror="x"),
              bx("stitch", .229, .271, .29, .315, -.010, .010, "#a8936d", round=.003, mirror="x")]
    metal = [bx("buckle", .221, .279, .60, .665, -.012, .012, "#8d9196", round=.005, mirror="x"),
             bx("slot", .236, .264, .618, .647, -.05, .05, "#8d9196", mode="sub"),
             bx("web", .231, .269, .595, .67, -.007, .007, "#8d9196", mirror="x"),
             bx("hanger", .222, .278, .905, .95, -.018, .018, "#8d9196", round=.008, mirror="x"),
             rod("rail", [-.36, .96, 0], [.36, .96, 0], .022, "#55585d"),
             bx("plate", .31, .39, .955, 1.0, -.05, .05, "#55585d", round=.008, mirror="x")]
    return "Gymnastics rings: two wooden rings on webbing straps with buckles, from a ceiling rail", [layer("Wood", "lumber", rings, finish="varnished", rough=.4), layer("Canvas", "canvas", straps), layer("Steel", "steel", metal)], {"mount": "ceiling"}


@piece("volleyball_net")
def volleyball_net():
    # net 9.5 m wide, top at 2.43 m, 1 m deep; posts 10.6 m apart
    N, WH = "#5b6066", "#f4f0e6"
    threads = [bx("v", -.025, .025, 1.45, 2.40, -.022, .022, N, repeat=lin(31, 1, 1, .305, 0, 0)),
               bx("h", -4.7, 4.7, 1.89, 1.93, -.018, .018, N, repeat=lin(1, 3, 1, 0, .235, 0))]
    bands = [bx("top", -4.75, 4.75, 2.35, 2.45, -.035, .035, WH, round=.012), bx("bot", -4.75, 4.75, 1.41, 1.48, -.028, .028, WH, round=.01),
             bx("side", 4.68, 4.77, 1.41, 2.45, -.03, .03, WH, round=.01, mirror="x")]
    ant = [cyl("antenna", [4.56, 2.31, .05], .028, 1.82, WH, mirror="x", round=0)]
    red = [cyl("mark", [4.56, 2.56, .05], .034, .17, "#c0392f", repeat=lin(1, 3, 1, 0, .34, 0), mirror="x", round=0)]
    posts = [cyl("post", [5.3, 1.3, 0], .085, 2.56, TUBE, mirror="x", round=.02), cyl("base", [5.3, .03, 0], .2, .06, DARK, mirror="x", round=.2),
             cyl("capk", [5.3, 2.585, 0], .1, .05, DARK, mirror="x", round=.3)]
    ropes = [rod("r_top", [4.72, 2.41, 0], [5.3, 2.50, 0], .017, DARK, mirror="x"), rod("r_mid", [4.72, 1.95, 0], [5.3, 1.95, 0], .017, DARK, mirror="x"),
             rod("r_bot", [4.72, 1.445, 0], [5.3, 1.36, 0], .017, DARK, mirror="x")]
    return "Volleyball net on two steel posts: coarse square mesh, white bands, two antennae", [
        layer("Rope", "rope", threads+ropes), layer("Canvas", "canvas", bands), layer("Plastic", "plastic", ant+red), layer("Steel", "steel", posts, hollow=True)]


@piece("bowling_lane")
def bowling_lane():
    # foul line to head pin 18.29 m, lane 1.07 m, gutters 23 cm, pins 38 cm; player at +z
    W, W2, G = "#d9ab69", "#a9743f", "#53575d"
    Z0, Z1, H = -9.8, 9.6, .25
    lane = [bx("lane", -.535, .535, 0, H, Z0, Z1, W),
            bx("board", -.004, .004, H-.006, H+.02, Z0-1, Z1+1, "#b4854a", mode="sub", repeat=lin(7, 1, 1, .134, 0, 0)),
            bx("foul", -.6, .6, H-.008, H+.02, 9.02, 9.07, "#4a3424", mode="sub")]
    marks = []
    for i in range(-3, 4):
        z = 4.6+abs(i)*.33
        marks.append(S("prism", f"arrow{i+3}", [i*.134, H-.002, z], [.12, .016, .45], "#4a3424", rotate=[0, 180, 0]))
    gutter = [bx("gutter", .53, .775, 0, H-.02, Z0, Z1, G, mirror="x"), cyl("channel", [.6525, H+.02, -.1], .112, Z1-Z0+.4, "#3d4046", axis="z", mode="sub", round=0, mirror="x")]
    rails = [bx("rail", .77, .88, 0, H+.06, Z0, Z1, W2, round=.015, mirror="x")]
    deck = [bx("side", .775, .88, 0, 1.18, -10.35, -9.0, W2, round=.02, mirror="x"),
            bx("back", -.8, .8, 0, 1.12, -10.35, -10.22, W2),
            bx("floor", -.8, .8, 0, .12, -10.3, -9.75, W2)]
    hood = [bx("roof", -.9, .9, 1.14, 1.27, -10.37, -8.98, "#8a8f95", round=.025),
            bx("curtain", -.78, .78, .12, 1.15, -10.23, -10.17, "#222427"),
            bx("lip", -.78, .78, .98, 1.15, -9.06, -9.0, "#33363b")]
    prof = [[.028, 0], [.044, .025], [.060, .11], [.052, .17], [.026, .235], [.023, .26], [.033, .31], [.030, .355], [.004, .383]]
    pins, red = [], []
    for row in range(4):
        for k in range(row+1):
            x, z = (k-row/2)*.3048, -8.69-row*.264
            pins.append(lathe(f"pin{row}{k}", [x, H-.002, z], prof, "#f3f0e8"))
            red.append(cyl(f"neck{row}{k}", [x, H+.252, z], .0285, .025, "#bf3b30", round=0))
    return "Bowling lane: boarded lane with seven arrows, two gutters, side rails, ten pins under the pinsetter hood", [
        layer("Wood", "lumber", lane, finish="varnished", rough=.3), layer("Wood_marks", "lumber", marks), layer("Plastic", "plastic", gutter), layer("Wood_rails", "lumber", rails+deck),
        layer("Steel", "steel", hood, hollow=True, finish="painted"), layer("Plastic_pins", "plastic", pins+red, hollow=True)]


@piece("boxing_ring")
def boxing_ring():
    # platform 7.3 m, 1 m high; 6.1 m between the ropes; posts to 2.55 m
    RED, BLUE, WH, SK = "#bf3a34", "#2f57a8", "#e9e6de", "#2c2e31"
    P_, H, Q = 3.65, 1.0, 3.34
    top = [bx("floor", -P_+.04, P_-.04, H-.12, H, -P_+.04, P_-.04, "#f1e9d6", round=.03),
           bx("hem", -3.06, 3.06, H-.012, H+.03, -3.06, 3.06, "#b9b09c", mode="seam", blend=.02)]
    skirt = [bx("skirt", -P_, P_, .0, H-.09, -P_, P_, SK, round=.04),
             grp("pleat_x", [bx("p", -.02, .02, -.05, H-.2, P_-.03, P_+.1, "#1d1f21", repeat=lin(6, 1, 1, 1.2, 0, 0))], mode="sub", blend=.05, mirror="z"),
             grp("pleat_z", [bx("q", P_-.03, P_+.1, -.05, H-.2, -.02, .02, "#1d1f21", repeat=lin(1, 1, 6, 0, 0, 1.2))], mode="sub", blend=.05, mirror="x")]
    posts, pads = [], {"red": [], "blue": [], "white": []}
    ys = [H+.42, H+.72, H+1.02, H+1.32]
    for i, (sx, sz, col, key) in enumerate([(-1, 1, BLUE, "blue"), (1, -1, RED, "red"), (1, 1, WH, "white"), (-1, -1, WH, "white")]):
        c = {"blue": BLUE, "red": RED, "white": "#c3c7cc"}[key]
        posts += [cyl(f"post{i}", [sx*Q, 1.3, sz*Q], .085, 2.56, c, round=.03), cyl(f"foot{i}", [sx*Q, .06, sz*Q], .13, .12, DARK, round=.2)]
        for j, y in enumerate(ys):
            posts.append(rod(f"tie{i}{j}", [sx*Q, y, sz*Q], [sx*3.05, y, sz*3.05], .03, "#565a60"))
        pads[key].append(cyl(f"pad{i}", [sx*3.04, H+.87, sz*3.04], .14, .22, col, round=.45, repeat=lin(1, 4, 1, 0, .3, 0)))
    rope = lambda n, y, c: [rod(n+"x", [-3.05, y, 3.05], [3.05, y, 3.05], .034, c, mirror="z"), rod(n+"z", [3.05, y, -3.05], [3.05, y, 3.05], .034, c, mirror="x")]
    spacers = [bx("sx", -.03, .03, ys[0], ys[-1], 3.02, 3.08, WH, repeat=lin(2, 1, 1, 2.0, 0, 0), mirror="z"),
               bx("sz", 3.02, 3.08, ys[0], ys[-1], -.03, .03, WH, repeat=lin(1, 1, 2, 0, 0, 2.0), mirror="x")]
    return "Boxing ring: raised canvas platform with dark skirt, four posts, four ropes a side, blue and red corner pads", [
        layer("Canvas", "canvas", top, hollow=True), layer("Cloth_skirt", "canvas", skirt, hollow=True), layer("Steel", "steel", posts, hollow=True, finish="painted"),
        layer("Rubber_red", "rubber", rope("top", ys[3], RED), rough=.6), layer("Rubber_white", "rubber", rope("mid", ys[2], WH)+rope("mid2", ys[1], WH)+spacers, rough=.6), layer("Rubber_blue", "rubber", rope("low", ys[0], BLUE), rough=.6),
        layer("Foam_red", "foam", pads["red"]), layer("Foam_blue", "foam", pads["blue"]), layer("Foam_white", "foam", pads["white"])]


@piece("wrestling_ring")
def wrestling_ring():
    # raised padded wrestling square 6 m, 45 cm high, no ropes
    BL, CR, RD = "#3f6cb8", "#f3ecda", "#c94a40"; H = .45
    sides = [bx("block", -3, 3, 0, H, -3, 3, BL, round=.09),
             bx("well", -2.8, 2.8, H-.04, H+.2, -2.8, 2.8, BL, mode="sub"),
             grp("cx", [bx("j", -.008, .008, -.1, H-.1, 2.9, 3.1, "#22407a", repeat=lin(3, 1, 1, 1.5, 0, 0))], mode="sub", blend=.012, mirror="z"),
             grp("cz", [bx("k", 2.9, 3.1, -.1, H-.1, -.008, .008, "#22407a", repeat=lin(1, 1, 3, 0, 0, 1.5))], mode="sub", blend=.012, mirror="x")]
    mat = [bx("mat", -2.805, 2.805, H-.1, H-.008, -2.805, 2.805, CR, round=.015)]
    marks = [ring("outer", H-.04, H+.004, 2.05, 1.91, RD), ring("inner", H-.04, H+.004, .52, .42, RD)]
    corners = [cyl("cap", [2.9, H-.005, 2.9], .06, .03, "#c3c7cc", round=.4, mirror="xz")]
    return "Wrestling ring: low padded square with blue edge, pale mat and two red circles, no ropes", [
        layer("Foam", "foam", sides, hollow=True, rough=.6), layer("Canvas", "canvas", mat, hollow=True), layer("Canvas_marks", "canvas", marks), layer("Steel", "steel", corners)]


@piece("weight_bench")
def weight_bench():
    # adjustable bench 1.35 m; seat at .45 m, back raised 48 degrees; seat toward -x
    A = 48; u = (cs(A), sn(A)); n = (-sn(A), cs(A)); H0 = (-.14, .47)
    def at(s, o=0): return [H0[0]+u[0]*s+n[0]*o, H0[1]+u[1]*s+n[1]*o]
    c = at(.45)
    back = [box("pad", [c[0], c[1], 0], [.84, .085, .29], PAD, rotate=[0, 0, A], round=.35),
            grp("split", [box("s", at(.62)+[0], [.008, .3, .5], "#1f2023", rotate=[0, 0, A])], mode="seam", blend=.008)]
    bk = at(.45, -.065)
    plate = [box("spine_b", [bk[0], bk[1], 0], [.68, .05, .07], TUBE, rotate=[0, 0, A], round=.01)]
    seat = [box("seat", [-.39, .46, 0], [.40, .09, .28], PAD, rotate=[0, 0, 4], round=.4)]
    j = at(.5, -.07)
    frame = [rod("rail", [-.34, .27, 0], [.60, .075, 0], .036, TUBE),
             rod("front", [-.58, .06, 0], [-.34, .27, 0], .036, TUBE),
             rod("front2", [-.34, .27, 0], [-.14, .42, 0], .036, TUBE),
             rod("seatpost", [-.34, .27, 0], [-.43, .42, 0], .028, TUBE),
             bx("seatplate", -.52, -.28, .395, .425, -.06, .06, TUBE, round=.008),
             cyl("pivot", [-.12, .43, 0], .028, .14, DARK, axis="z"),
             rod("prop", [j[0], j[1], 0], [.42, .11, 0], .024, TUBE),
             cyl("pin", [j[0], j[1], 0], .022, .12, DARK, axis="z"),
             bx("teeth", .18, .5, .09, .135, -.025, .025, DARK, round=.006),
             bx("notch", -.01, .012, .115, .16, -.05, .05, DARK, mode="sub", repeat=lin(5, 1, 1, .06, 0, 0)),
             rod("foot_f", [-.58, .05, -.23], [-.58, .05, .23], .034, TUBE), rod("foot_r", [.60, .05, -.27], [.60, .05, .27], .034, TUBE)]
    frame[-3]["at"] = [.34, .1375, 0]
    feet = [caps("cf", -.58, .245, .09, .085, .07, mirror="z"), caps("cr", .60, .285, .09, .085, .07, mirror="z")]
    return "Adjustable weight bench: seat and raised two-part back pad on a steel frame", [
        layer("Leather", "leather", seat), layer("Leather_back", "leather", back), layer("Steel_back", "steel", plate, hollow=True, finish="painted"), layer("Steel", "steel", frame, hollow=True, finish="painted"), layer("Rubber", "rubber", feet)], {
        "parts": {"back": part(["Leather_back", "Steel_back"], "hinge", [-.12, .43, 0], [0, 0, 1])}}


@piece("exercise_bike")
def exercise_bike():
    # spin bike 1.15 m long, 1.2 m high; saddle toward -x, handlebar toward +x
    FX, FY, CX, CY = .26, .36, -.14, .34
    frame = [rod("foot_r", [-.50, .055, -.25], [-.50, .055, .25], .036, TUBE), rod("foot_f", [.52, .055, -.25], [.52, .055, .25], .036, TUBE),
             rod("rear", [-.50, .06, 0], [CX, CY, 0], .038, TUBE),
             rod("low", [CX, CY-.04, 0], [.50, .07, 0], .028, TUBE, mirror=None),
             rod("seat_tube", [CX, CY, 0], [-.30, .74, 0], .036, TUBE),
             rod("main", [CX, CY, 0], [.34, .80, 0], .044, TUBE),
             rod("top", [-.235, .58, 0], [.25, .72, 0], .028, TUBE),
             rod("head", [.355, .72, 0], [.315, .93, 0], .046, TUBE),
             rod("fork", [.35, .76, 0], [FX, FY, .056], .024, TUBE, mirror="z"),
             rod("fork2", [.52, .07, 0], [.36, .76, 0], .030, TUBE),
             cyl("axle", [FX, FY, 0], .024, .15, DARK, axis="z"),
             cyl("bb", [CX, CY, 0], .045, .13, TUBE, axis="z"),
             rod("seatpost", [-.29, .72, 0], [-.335, .85, 0], .024, DARK),
             rod("seatslide", [-.40, .855, 0], [-.27, .855, 0], .022, DARK),
             rod("stem", [.32, .91, 0], [.29, 1.04, 0], .028, DARK)]
    wheel = [grp("disc", [cyl("d", [0, 0, 0], .212, .05, "#4a4d52", axis="z", round=.08),
                          cyl("face", [0, 0, .035], .17, .05, "#56595e", axis="z", mode="sub", round=0, mirror="z")], at=[FX, FY, 0])]
    wheel[0]["children"][1]["at"] = [0, 0, .038]
    rim = [torus("rim", [FX, FY, 0], .222, .024, "#c6cacd", axis="z"), cyl("hub", [FX, FY, 0], .05, .085, "#b9bdc1", axis="z", round=.2)]
    wheel[0]["children"].append(cyl("slot", [0, 0, 0], .03, .2, "#56595e", axis="z", mode="sub", repeat=rad(5, .11, "z")))
    guard = [grp("guard", [cyl("g1", [CX, CY, .075], .13, .04, BLACK, axis="z", round=.2), cyl("g2", [FX, FY, .075], .065, .04, BLACK, axis="z", round=.2),
                           poly("belt", [(CX, CY-.128), (FX, FY-.063), (FX, FY+.063), (CX, CY+.128)], .056, .094, BLACK)]),
             cyl("spacer", [CX, CY, .05], .05, .03, BLACK, axis="z")]
    red = [torus("redring", [CX, CY, .096], .085, .009, "#c23b32", axis="z"), ball("knob", [.255, .80, 0], .058, "#c23b32"), rod("knobpin", [.255, .80, 0], [.30, .775, 0], .014, "#c23b32")]
    crank = [cyl("shaft", [CX, CY, 0], .022, .34, DARK, axis="z"),
             rod("arm_r", [CX, CY, .15], [CX+.07, CY-.15, .15], .018, DARK, round_=1),
             rod("arm_l", [CX, CY, -.15], [CX-.07, CY+.15, -.15], .018, DARK, round_=1),
             rod("pin_r", [CX+.07, CY-.15, .14], [CX+.07, CY-.15, .22], .012, DARK),
             rod("pin_l", [CX-.07, CY+.15, -.14], [CX-.07, CY+.15, -.22], .012, DARK)]
    pedals = [bx("ped_r", CX+.02, CX+.12, CY-.168, CY-.132, .17, .25, BLACK, round=.008),
              bx("ped_l", CX-.12, CX-.02, CY+.132, CY+.168, -.25, -.17, BLACK, round=.008)]
    saddle = [ball("rear_s", [-.385, .892, 0], [.14, .065, .19], BLACK), rod("nose", [-.37, .893, 0], [-.215, .888, 0], .026, BLACK, round_=1, blend=.045)]
    bars = [rod("cross", [.29, 1.04, -.21], [.29, 1.04, .21], .020, BLACK, round_=1),
            bent("horn", [(.29, 1.04, .21), (.40, 1.045, .21), (.50, 1.12, .19), (.60, 1.19, .19)], .020, BLACK, f=.06, mirror="z"),
            bent("loop", [(.29, 1.04, .08), (.19, 1.07, .08), (.17, 1.11, .08)], .019, BLACK, f=.05, mirror="z")]
    feet = [caps("cr", -.50, .27, .11, .09, .08, mirror="z"), caps("cf", .52, .27, .11, .09, .08, mirror="z")]
    return "Exercise bike: steel frame, heavy front flywheel, belt guard, pedals, saddle and horned handlebar", [
        layer("Steel", "steel", frame, hollow=True, finish="painted"), layer("Steel_flywheel", "cast_iron", wheel, hollow=True), layer("Aluminium_rim", "aluminium", rim, hollow=True),
        layer("Plastic", "plastic", guard, hollow=True), layer("Plastic_red", "plastic", red), layer("Steel_crank", "steel", crank), layer("Plastic_pedals", "plastic", pedals),
        layer("Leather", "leather", saddle), layer("Rubber_bars", "rubber", bars), layer("Rubber", "rubber", feet)], {
        "parts": {"flywheel": part(["Steel_flywheel", "Aluminium_rim"], "spin", [FX, FY, 0], [0, 0, 1]), "crank": part(["Steel_crank", "Plastic_pedals"], "spin", [CX, CY, 0], [0, 0, 1])}}


@piece("rowing_machine")
def rowing_machine():
    # 2.4 m long, 1.1 m to the monitor; rear leg at -x, flywheel at +x
    AL, FX, FY = "#b4b8bd", .86, .55
    rail = [bx("rail", -1.14, .34, .30, .385, -.04, .04, AL, round=.012), bx("track", -1.10, .30, .38, .40, -.024, .024, "#6d7178", round=.006)]
    frame = [rod("rear_leg", [-1.08, .33, 0], [-1.20, .06, 0], .034, AL), rod("rear_brace", [-.90, .32, 0], [-1.17, .12, 0], .024, AL),
             rod("rear_foot", [-1.20, .045, -.26], [-1.20, .045, .26], .034, AL),
             rod("beam", [.28, .34, 0], [.86, .50, 0], .045, DARK),
             rod("front_leg", [.84, .50, 0], [1.06, .06, 0], .04, AL), rod("front_brace", [.62, .42, 0], [1.02, .12, 0], .024, AL),
             rod("front_foot", [1.06, .045, -.36], [1.06, .045, .36], .036, AL)]
    house = [grp("house", [cyl("drum", [0, 0, 0], .265, .17, "#c9ccd0", axis="z", round=.12),
                           cyl("well", [0, 0, .11], .175, .09, "#3b3d42", axis="z", mode="sub", round=0),
                           cyl("well2", [0, 0, -.11], .175, .09, "#3b3d42", axis="z", mode="sub", round=0),
                           grp("vents", [bx("v", -.015, .015, .19, .235, -.12, .12, "#44464b")], mode="sub", blend=.008, repeat=rad(9, 0, "z"))], at=[FX, FY, 0])]
    house[0]["children"].pop()
    house[0]["children"].append(grp("vent_ring", [torus("v", [0, 0, .085], .22, .008, "#55585e", axis="z")], mode="sub"))
    wheel = [cyl("fan", [FX, FY, 0], .178, .10, "#4a4d53", axis="z", round=.05), cyl("boss", [FX, FY, .06], .06, .04, "#222327", axis="z", round=.3),
             cyl("boss2", [FX, FY, -.06], .06, .04, "#222327", axis="z", round=.3)]
    wheel[0:1] = [grp("fanring", [wheel[0], cyl("groove", [FX, FY, .05], .145, .02, "#2b2d31", axis="z", mode="sub", round=0), cyl("middle", [FX, FY, .05], .10, .022, "#4a4d53", axis="z")])]
    plates = [box("plate", [.30, .36, .15], [.055, .30, .14], BLACK, rotate=[0, 0, -40], mirror="z", round=.015),
              cyl("axlef", [.30, .345, 0], .022, .24, BLACK, axis="z"),
              box("heel", [.21, .28, .15], [.05, .05, .15], BLACK, rotate=[0, 0, -40], mirror="z", round=.01)]
    seat = [box("pad", [-.38, .455, 0], [.30, .055, .24], BLACK, round=.025), bx("carriage", -.47, -.29, .39, .435, -.065, .065, DARK, round=.01),
            cyl("roller", [-.44, .40, 0], .022, .15, DARK, axis="z", repeat=lin(2, 1, 1, .12, 0, 0))]
    seat[-1] = cyl("roller", [-.38, .40, .07], .022, .03, DARK, axis="z", mirror="z")
    handle = [rod("grip", [.47, .62, -.23], [.47, .62, .23], .022, BLACK, round_=1), rod("chain", [.47, .62, 0], [.70, .58, 0], .012, DARK),
              bx("hook", .45, .49, .44, .60, -.02, .02, DARK, round=.008), bx("hookbase", .45, .55, .41, .46, -.02, .02, DARK)]
    arm = [bent("arm", [(.74, .74, 0), (.60, .88, 0), (.57, 1.01, 0)], .022, BLACK, f=.08),
           bx("neck", .68, .80, .70, .78, -.035, .035, BLACK, round=.012)]
    mon = [grp("monitor", [bx("case", -.028, .028, -.085, .085, -.10, .10, BLACK, round=.015),
                           bx("recess", -.05, -.018, -.05, .066, -.075, .075, BLACK, mode="sub")], at=[.56, 1.06, 0], rotate=[0, 0, -18])]
    screen = [grp("screen", [bx("glass", -.026, -.012, -.049, .065, -.074, .074, "#526b58")], at=[.56, 1.06, 0], rotate=[0, 0, -18])]
    feet = [caps("cr", -1.20, .28, .09, .075, .07, mirror="z"), caps("cf", 1.06, .38, .09, .08, .07, mirror="z")]
    return "Rowing machine: long rail, sliding seat, two foot plates, handle, fan flywheel drum and monitor on an arm", [
        layer("Aluminium", "aluminium", rail+frame, hollow=True), layer("Plastic", "plastic", house, hollow=True), layer("Steel_flywheel", "steel", wheel, hollow=True),
        layer("Plastic_plates", "plastic", plates, hollow=True), layer("Rubber_seat", "rubber", seat), layer("Rubber_handle", "rubber", handle), layer("Steel_arm", "steel", arm+mon, hollow=True, finish="painted"),
        layer("Plastic_screen", "plastic", screen, rough=.15), layer("Rubber", "rubber", feet)], {
        "parts": {"flywheel": part(["Steel_flywheel"], "spin", [FX, FY, 0], [0, 0, 1]), "seat": part(["Rubber_seat"], "slide", [-.38, .4, 0], [1, 0, 0]), "handle": part(["Rubber_handle"], "loose")}}


@piece("elliptical_machine")
def elliptical_machine():
    # cross trainer 1.7 m long, 1.65 m high; drive wheel at -x, console mast at +x
    WX, WY, MX = -.52, .40, .52
    frame = [rod("spine", [-.72, .09, 0], [.72, .09, 0], .048, DARK),
             rod("foot_r", [-.72, .055, -.30], [-.72, .055, .30], .042, TUBE), rod("foot_f", [.72, .055, -.33], [.72, .055, .33], .042, TUBE),
             rod("mast", [.68, .09, 0], [MX, 1.15, 0], .050, TUBE), rod("mast2", [MX, 1.14, 0], [.47, 1.34, 0], .036, TUBE),
             cyl("pivot", [.55, .98, 0], .032, .36, DARK, axis="z"),
             rod("stand", [-.38, .09, 0], [WX, WY, 0], .05, DARK), rod("stand2", [-.68, .09, 0], [WX, WY, 0], .04, DARK)]
    shell_ = [cyl("case", [WX, WY, 0], .285, .15, "#90959c", axis="z", round=.2),
              poly("nose", [(WX, .09), (-.10, .09), (-.16, .24), (WX+.1, WY+.19)], -.065, .065, "#90959c", soft=.02),
              cyl("recess", [WX, WY, .10], .215, .07, "#5a5e65", axis="z", mode="sub", round=0),
              cyl("recess2", [WX, WY, -.10], .215, .07, "#5a5e65", axis="z", mode="sub", round=0)]
    disc = [cyl("disc", [WX, WY, 0], .20, .15, "#b7bbc0", axis="z", round=.08), cyl("cap", [WX, WY, .085], .05, .03, DARK, axis="z", round=.3, mirror="z")]
    crank, pedals, plates, parts = [], {}, {}, {}
    handles = {}
    for name, s, a in (("right", 1, -35), ("left", -1, 145)):
        px, py = WX+.11*cs(a), WY+.11*sn(a)
        crank += [rod(f"arm_{name}", [WX, WY, s*.11], [px, py, s*.11], .024, TUBE, round_=1), cyl(f"pin_{name}", [px, py, s*.14], .022, .09, DARK, axis="z")]
        lx = .50 + (.07 if s > 0 else -.07); ly = .34
        pedals[name] = [rod(f"link_{name}", [px, py, s*.17], [lx, ly, s*.17], .024, TUBE, round_=1)]
        t = .50; qx, qy = px+(lx-px)*t, py+(ly-py)*t; ang = math.degrees(math.atan2(ly-py, lx-px))
        plates[name] = [box(f"tread_{name}", [qx, qy+.045, s*.17], [.34, .035, .13], BLACK, rotate=[0, 0, round(ang, 2)], round=.012),
                        box(f"lip_{name}", [qx-.15*cs(ang), qy-.15*sn(ang)+.07, s*.17], [.03, .05, .13], BLACK, rotate=[0, 0, round(ang, 2)], round=.01),
                        box(f"riser_{name}", [qx, qy+.018, s*.17], [.10, .04, .06], BLACK, rotate=[0, 0, round(ang, 2)])]
        top = .42 + (-.05 if s > 0 else .06)
        handles[name] = [rod(f"low_{name}", [lx, ly, s*.17], [.55, .98, s*.19], .024, TUBE, round_=1),
                         bent(f"up_{name}", [(.55, .98, s*.19), (top+.04, 1.30, s*.23), (top+.09, 1.52, s*.23)], .024, TUBE, f=.1),
                         cyl(f"boss_{name}", [.55, .98, s*.19], .04, .06, TUBE, axis="z")]
        handles[name+"_grip"] = [rod(f"grip_{name}", [top+.075, 1.455, s*.23], [top+.105, 1.63, s*.23], .030, BLACK, round_=1)]
    bars = [rod("cross", [.49, 1.21, -.13], [.49, 1.21, .13], .020, BLACK, round_=1),
            bent("fixed", [(.49, 1.21, .13), (.36, 1.20, .13), (.29, 1.30, .13)], .022, BLACK, f=.08, mirror="z")]
    console = [grp("console", [bx("case", -.035, .035, -.11, .11, -.16, .16, BLACK, round=.025),
                               bx("recess", -.06, -.022, -.06, .075, -.11, .11, BLACK, mode="sub")], at=[.45, 1.40, 0], rotate=[0, 0, 28])]
    screen = [grp("screen", [bx("glass", -.03, -.016, -.059, .074, -.109, .109, "#4f6670")], at=[.45, 1.40, 0], rotate=[0, 0, 28])]
    feet = [caps("cr", -.72, .32, .11, .09, .08, mirror="z"), caps("cf", .72, .35, .11, .09, .08, mirror="z")]
    layers = [layer("Steel", "steel", frame, hollow=True, finish="painted"), layer("Plastic", "plastic", shell_, hollow=True), layer("Aluminium_wheel", "aluminium", disc, hollow=True),
              layer("Steel_crank", "steel", crank), layer("Plastic_console", "plastic", console, hollow=True), layer("Plastic_screen", "plastic", screen, rough=.15),
              layer("Rubber_bars", "rubber", bars), layer("Rubber", "rubber", feet)]
    for name, s in (("right", 1), ("left", -1)):
        layers += [layer(f"Steel_pedal_{name}", "steel", pedals[name], hollow=True, finish="painted"), layer(f"Plastic_tread_{name}", "plastic", plates[name]),
                   layer(f"Steel_handle_{name}", "steel", handles[name], hollow=True, finish="painted"), layer(f"Rubber_grip_{name}", "rubber", handles[name+"_grip"])]
        parts[f"pedal_{name}"] = part([f"Steel_pedal_{name}", f"Plastic_tread_{name}"], "loose")
        parts[f"handle_{name}"] = part([f"Steel_handle_{name}", f"Rubber_grip_{name}"], "hinge", [.55, .98, s*.19], [0, 0, 1])
    parts["wheel"] = part(["Aluminium_wheel", "Steel_crank"], "spin", [WX, WY, 0], [0, 0, 1])
    return "Elliptical cross trainer: drive wheel, two pedal arms, two swinging handles, fixed bar and blank console", layers, {"parts": parts}


run(__file__)
