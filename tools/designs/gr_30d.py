"""Grow sheet 30, rows 7 and 8: gym, athletics and archery things."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


@piece("uneven_bars")
def uneven_bars():
    # high bar 2.5 m, low bar 1.7 m, 2.4 m long, 1.4 m apart; guy cables to floor plates
    G, D, W = "#a9adb2", "#3c3f44", "#c99a5b"
    X, ZH, ZL = 1.2, -.7, .7
    frame, caps, cables, wood = [], [], [], []
    for z, h, n in ((ZH, 2.5, "hi"), (ZL, 1.7, "lo")):
        wood.append(rod(f"bar_{n}", [-X, h, z], [X, h, z], .028, W))
        frame += [rod(f"post_{n}", [X, .03, z], [X, h*.62, z], .046, G, mirror="x"),
                  rod(f"inner_{n}", [X, h*.6, z], [X, h-.02, z], .034, G, mirror="x"),
                  cyl(f"collar_{n}", [X, h*.62, z], .056, .08, D, round=.15, mirror="x"),
                  box(f"head_{n}", [X, h, z], [.11, .1, .11], G, round=.25, mirror="x")]
        cables += [rod(f"cable_{n}", [X, h-.02, z], [1.78, .02, z+(.2 if z > 0 else -.2)], .022, D, round_=1, mirror="x"),
                   cyl(f"anchor_{n}", [1.78, .015, z+(.2 if z > 0 else -.2)], .07, .03, D, round=.2, mirror="x")]
    frame += [rod("floor_side", [X, .04, -.98], [X, .04, .98], .048, G, mirror="x"),
              rod("floor_back", [-X, .04, ZH], [X, .04, ZH], .042, G),
              rod("tie", [X, .92, ZH], [X, .92, ZL], .03, G, mirror="x")]
    caps += [box("foot", [X, .03, .98], [.12, .06, .12], D, round=.2, mirror="xz")]
    return "Uneven bars: two wooden rails at 2.5 and 1.7 m on steel uprights, floor frame and four guy cables", [
        layer("Steel", "steel", frame, hollow=True), layer("Steel_cable", "steel", cables), layer("Rubber", "rubber", caps), layer("Wood", "lumber", wood, finish="varnished")], {"setting": ["school"]}


@piece("vaulting_box")
def vaulting_box():
    # gym vaulting box 1.4 x .75 m at the foot, 1.1 m high: five tiers with hand slots and a leather top
    cols = ["#c28a4c", "#cd9a5a", "#b98045", "#c99354", "#b57a41"]
    H0, H = .045, .182
    def half_x(y): return .70-(y-H0)/(5*H)*.14
    def half_z(y): return .37-(y-H0)/(5*H)*.15
    wood = []
    for i in range(5):
        y0, y1 = H0+i*H, H0+(i+1)*H-.008
        a, b, c, d = half_x(y0), half_x(y1), half_z(y0), half_z(y1)
        side = poly("ends", [(-c, y0), (c, y0), (d, y1), (-d, y1)], -.8, .8, cols[i])
        side["rotate"] = [0, 90, 0]; side["mode"] = "intersect"
        e = (a+b)/2
        wood.append(grp(f"tier{i}", [poly("long", [(-a, y0), (a, y0), (b, y1), (-b, y1)], -.5, .5, cols[i]), side,
                                     box("slot", [e, (y0+y1)/2+.005, .09], [.12, .045, .1], "#4a2f1c", round=.45, mode="sub", mirror="xz"),
                                     box("joint", [e-.055, (y0+y1)/2, half_z((y0+y1)/2)], [.012, .3, .014], "#6e4626", mode="sub", mirror="xz")]))
    wood.append(box("core", [0, H0+2.5*H, 0], [.9, 5*H-.03, .32], "#6e4626"))
    wood.append(box("foot", [.64, .03, .31], [.13, .06, .11], "#c28a4c", round=.1, mirror="xz"))
    top = H0+5*H-.008
    leather = [box("pad", [0, top+.068, 0], [1.19, .15, .48], "#9a4f2e", round=.4),
               box("welt", [0, top+.022, 0], [1.205, .022, .495], "#7c3d24", round=.3)]
    return "Vaulting box: five stacked wooden tiers with hand slots, padded leather top", [layer("Wood", "lumber", wood, hollow=True, finish="varnished"), layer("Leather_top", "leather", leather)], {"setting": ["school"]}


@piece("climbing_wall")
def climbing_wall():
    # freestanding bouldering panel 1.7 m wide, 2.6 m high on a 2.3 x 1.5 m crash mat, two props behind
    GREY, MAT = "#c3c4c0", "#4b4e53"
    W2, T, Y0 = .85, .09, .12
    yaw = 7
    panels, holds = [], {"red": [], "blue": [], "yellow": [], "green": []}
    hex_ = {"red": "#c9483f", "blue": "#3f74b8", "yellow": "#e5bd3a", "green": "#4f9a5a"}
    def jug(n, c):  # rounded lip with a finger scoop
        return [ball("body", [0, 0, .012], [.14, .10, .09], c), ball("scoop", [0, .045, .055], [.10, .06, .06], c, mode="sub", blend=.012)]
    def pinch(n, c): return [box("body", [0, 0, .022], [.065, .15, .07], c, round=.75), ball("waist", [.05, 0, .05], [.05, .09, .06], c, mode="sub", blend=.012)]
    def crimp(n, c): return [box("body", [0, 0, .016], [.17, .055, .06], c, round=.6), box("edge", [0, .034, .03], [.13, .03, .025], c, mode="sub", blend=.008)]
    def knob(n, c): return [lathe("body", [0, 0, 0], [[.062, 0], [.052, .028], [.028, .05], [.012, .056]], c), cyl("bolt", [0, .06, 0], .013, .022, c, mode="sub")]
    forms = [jug, pinch, crimp, knob]
    spots = {-1: [(-.22, 2.42, 0, "red", 0), (.2, 2.34, 2, "blue", 15), (-.02, 2.1, 1, "yellow", -30), (-.28, 1.9, 3, "blue", 0), (.22, 1.86, 0, "red", -20),
                  (-.08, 1.62, 2, "yellow", 25), (.26, 1.46, 3, "blue", 0), (-.24, 1.3, 1, "red", 40), (.08, 1.2, 0, "yellow", 10), (-.04, .9, 3, "green", 0),
                  (.25, .76, 2, "green", -15), (-.25, .68, 0, "red", 20), (.02, .42, 1, "yellow", -50), (-.22, .3, 2, "yellow", 0), (.24, .32, 3, "red", 0)],
             1: [(.18, 2.45, 3, "blue", 0), (-.18, 2.24, 0, "green", 30), (.24, 2.05, 1, "red", -25), (-.12, 1.82, 3, "green", 0), (.08, 1.62, 2, "green", -10),
                 (.22, 1.34, 0, "yellow", -30), (-.2, 1.14, 1, "red", 15), (.14, .95, 2, "blue", 20), (-.1, .72, 3, "yellow", 0), (.24, .58, 1, "red", -40), (-.06, .38, 0, "yellow", 0)]}
    for s in (-1, 1):
        at = [s*(W2/2)*math.cos(math.radians(yaw)), 0, (W2/2)*math.sin(math.radians(yaw))-.05]
        rot = [0, s*yaw, 0]
        panels.append(grp(f"panel{s}", [box("sheet", [0, Y0+1.3, 0], [W2+.012, 2.6, T], GREY, round=.04),
                                         box("bolthole", [0, Y0+1.3, T/2], [.035, .035, .03], "#8b8c88", round=1, mode="sub", repeat=lin(4, 6, 1, .2, .46, 0))], at=at, rotate=rot))
        per = {k: [] for k in holds}
        for j, (x, y, f, col, turn) in enumerate(spots[s]):
            kids = forms[f]("h", hex_[col])
            if f == 3:
                kids = [grp("tip", kids, rotate=[90, 0, 0])]
            per[col].append(grp(f"hold{j}", up(kids, 1.15), at=[x, y+.05, T/2-.004], rotate=[0, 0, turn]))
        for k, v in per.items():
            holds[k].append(grp(f"side{s}", v, at=at, rotate=rot))
    mat = [box("mat", [0, Y0/2, .12], [2.3, Y0, 1.55], MAT, round=.25), box("stitch", [0, Y0, .12], [2.14, .02, 1.39], MAT, round=.1, mode="sub"),
           box("top", [0, Y0-.012, .12], [2.1, .024, 1.35], "#55585e")]
    props = [rod("prop", [.66, 1.8, -.07], [.66, Y0, -.62], .05, "#a8763f", mirror="x"),
             rod("sill", [.66, Y0+.03, -.64], [.66, Y0+.03, .02], .045, "#a8763f", mirror="x"),
             rod("brace", [-.66, .85, -.39], [.66, .85, -.39], .035, "#a8763f")]
    return "Climbing wall: two grey panels angled to each other with coloured bolt-on holds, propped on a crash mat", [
        layer("Plywood", "plywood", panels, hollow=True, finish="painted"), layer("Wood", "lumber", props), layer("Foam", "foam", mat)] + [
        layer(f"Plastic_{k}", "plastic", v) for k, v in holds.items()], {"setting": ["school"]}


@piece("climbing_rope")
def climbing_rope():
    # coiled climbing rope, coil .62 m long and .2 m wide, rope 24 mm thick, lying flat with a wrapped waist
    C, C2 = "#c2ab86", "#b09872"
    r, a = .0125, .29
    lanes = [(.000, 0), (.024, 0), (.048, 0), (.036, .022), (.012, .022), (.024, .043)]
    def half(x): return .42+.58*min(1, (abs(x)/(a*.75)))**1.6
    pts, n = [], 15
    for k, (dz, y) in enumerate(lanes):
        for i in range(n):
            f = i/n; t = 2*math.pi*f
            d2, y2 = lanes[(k+1) % len(lanes)]
            w = max(0, (f-.75)/.25)
            off, h = dz+(d2-dz)*w, y+(y2-y)*w
            ct, st = math.cos(t), math.sin(t)
            x = (a-(.048-off)*.9)*math.copysign(abs(ct)**.8, ct)
            z = (.035+off*1.35)*math.copysign(abs(st)**.75, st)*half(x)*1.02
            pts.append([x, r+h+.004*math.sin(3*t+k), z, r])
    pts.append(pts[0][:])
    coil = [spl("coil", pts, C)]
    wrap, turns = [], 6
    for i in range(turns*8+1):
        t = 2*math.pi*i/8
        wrap.append([-.062+.124*i/(turns*8), .034+.043*math.sin(t), .072*math.cos(t), r])
    wrap = [[wrap[0][0]-.05, .012, wrap[0][2]+.03, r]]+wrap+[[.11, .014, .09, r]]
    return "Climbing rope: a long coil of thick rope bound round its middle", [layer("Rope", "rope", coil+[spl("wrap", wrap, C2)])], {"setting": ["school"]}


@piece("carabiner")
def carabiner():
    # locking carabiner 11 cm high, 11 mm bar, standing; gate on the right with a screw sleeve
    A, A2 = "#c6cacf", "#aeb3ba"
    def p(x, y, r=5.6): return [x/1000, y/1000, 0, r/1000]
    body = [p(9, 17), p(5, 9), p(-3, 6), p(-12, 9), p(-17, 17), p(-19, 28), p(-22, 55), p(-25, 80), p(-25, 93), p(-18, 104), p(-5, 109), p(10, 108), p(22, 102), p(27, 92), p(27.5, 83), p(25, 75, 5)]
    frame = [fine("frame", [spl("loop", body, A), ball("boss", [.009, .017, 0], .0135, A)], 10)]
    u = (16/58.8, 56.6/58.8)
    def along(d): return [(9+u[0]*d)/1000, (17+u[1]*d)/1000, 0]
    ang = -math.degrees(math.atan2(16, 56.6))
    sleeve = grp("sleeve", [cyl("barrel", [0, 0, 0], .0085, .025, A2, round=.12),
                            box("knurl", [0, 0, .0085], [.0013, .019, .002], A2, mode="sub"),
                            grp("knurls", [box(f"k{i}", [.0085*sn(i*30), 0, .0085*cs(i*30)], [.0012, .019, .0022], A2, rotate=[0, i*30, 0]) for i in range(12)], mode="sub"),
                            cyl("lip", [0, .0135, 0], .0075, .004, A2, round=.2), cyl("lip2", [0, -.0135, 0], .0072, .004, A2, round=.2)], at=along(35), rotate=[0, 0, ang])
    gate = [fine("gatebar", [rod("bar", along(0), along(61), .0048, A, round_=1)], 10), fine("sl", [sleeve], 10),
            cyl("pin", [.009, .017, 0], .0032, .0145, "#83888f", axis="z", round=.2)]
    return "Carabiner: aluminium loop, gate with knurled screw sleeve", [layer("Aluminium", "aluminium", frame, rough=.3), layer("Aluminium_gate", "aluminium", gate, rough=.35)], {
        "mount": "held", "parts": {"gate": part(["Aluminium_gate"], "hinge", [.009, .017, 0], [0, 0, 1])}}


@piece("javelin")
def javelin():
    # 2.6 m javelin lying along x, 30 mm thick at the cord grip
    y = .021
    def turned(n, prof, c): return lathe(n, [0, y, 0], prof, c, axis="x")
    shaft = [turned("shaft", [[.006, -1.3], [.010, -1.08], [.0155, -.5], [.017, 0], [.0155, .5], [.0125, 1.02]], "#c9ced4")]
    head = [turned("head", [[.0128, 1.0], [.0118, 1.1], [.0045, 1.29], [.002, 1.3]], "#8f959d")]
    grip = [turned("cord", [[.0185, -.09], [.021, -.08], [.021, .08], [.0185, .09]], "#9a6a3e"),
            grp("turns", [box(f"g{i}", [-.066+i*.022, y, 0], [.005, .06, .06], "#7a5030") for i in range(7)], mode="seam", blend=.0025)]
    return "Javelin: long tapered metal spear with a steel point and a cord grip", [layer("Aluminium", "aluminium", shaft, hollow=True), layer("Steel", "steel", head), layer("Rope_grip", "rope", grip)], {"mount": "held", "setting": ["arena"]}


@piece("discus")
def discus():
    # discus 22 cm across, 45 mm thick, lying flat
    wood = [grp("wood", [lathe("lens", [0, 0, 0], [[.03, .001], [.06, .004], [.092, .0095], [.092, .0355], [.06, .041], [.03, .044]], "#8a4f2c"),
                         torus("r1", [0, .0432, 0], .052, .0016, "#6d3c20", mode="sub"), torus("r2", [0, .0402, 0], .068, .0016, "#6d3c20", mode="sub")])]
    rim = [grp("rim", [lathe("band", [0, 0, 0], [[.096, .007], [.108, .016], [.11, .0225], [.108, .029], [.096, .038]], "#bfc3c8"),
                       cyl("bore", [0, .022, 0], .089, .06, "#bfc3c8", mode="sub")])]
    plate = [grp("plate", [cyl("disc", [0, .0225, 0], .033, .045, "#c9cdd2", round=.06), torus("dimple", [0, .045, 0], .009, .0022, "#8f949b", mode="sub")])]
    return "Discus: varnished wooden faces, steel rim and centre plates", [layer("Wood", "lumber", wood, finish="varnished"), layer("Steel_rim", "steel", rim, hollow=False), layer("Steel_plate", "steel", plate)], {"mount": "held", "setting": ["arena"]}


@piece("shot_put")
def shot_put():
    # 12 cm iron shot resting on a small steel ring
    ball_ = [ball("shot", [0, .063, 0], .12, "#a9a9a8")]
    base = [torus("ring", [0, .009, 0], .04, .009, "#6f7072")]
    return "Shot put: solid iron ball on its ring", [layer("Iron", "iron", ball_, rough=.42, metal=.7), layer("Steel", "steel", base)], {"mount": "held", "setting": ["arena"]}


@piece("hurdle")
def hurdle():
    # athletics hurdle 1.07 m high, 1.2 m wide, feet .7 m long pointing back
    G, D, W, K = "#a9adb2", "#35373b", "#ecece6", "#404249"
    X = .56
    tube = [box("foot", [X, .025, -.33], [.045, .035, .7], G, round=.15, mirror="x"),
            box("cross", [0, .025, 0], [2*X+.045, .035, .045], G, round=.15),
            box("outer", [X, .32, 0], [.042, .6, .042], G, round=.15, mirror="x"),
            box("inner", [X, .8, 0], [.028, .46, .028], G, round=.15, mirror="x"),
            box("clamp", [X, .61, 0], [.058, .05, .058], D, round=.3, mirror="x")]
    caps = [box("cap", [X, .025, -.68], [.055, .045, .05], D, round=.3, mirror="x")]
    Y = 1.032
    def seg(n, x0, x1, c, t=.026, h=.07): return bx(n, x0, x1, Y-h/2, Y+h/2, .022-t/2, .022+t/2, c)
    white = [seg("mid", -.385, .385, W), seg("end_l", -.6, -.505, W), seg("end_r", .505, .6, W)]
    black = [seg("band_l", -.505, -.385, K, .029, .072), seg("band_r", .385, .505, K, .029, .072)]
    return "Hurdle: steel U base, telescopic uprights, white top board with two black bands", [layer("Steel", "steel", tube, hollow=True), layer("Rubber", "rubber", caps),
        layer("Wood", "lumber", white, finish="painted"), layer("Wood_band", "lumber", black, finish="painted")], {"setting": ["arena"]}


@piece("starting_blocks")
def starting_blocks():
    # sprint starting blocks: .9 m rail along x with ratchet teeth, two foot wedges facing +x
    A, A2, R_ = "#b7bcc2", "#9a9fa6", "#64666a"
    rail = [box("web", [.02, .009, 0], [.86, .018, .075], A, round=.1),
            box("wall", [.04, .026, .03], [.66, .045, .012], A, round=.15, mirror="z"),
            box("tooth", [.05, .04, 0], [.016, .022, .062], A2, round=.2, repeat=lin(17, 1, 1, .04, 0, 0)),
            grp("end_plates", [box("p0", [-.43, .007, 0], [.1, .014, .2], A, round=.08), box("p1", [.45, .007, 0], [.09, .014, .12], A, round=.08),
                               cyl("hole0", [-.45, .007, .07], .012, .05, A, mode="sub"), cyl("hole1", [-.45, .007, -.07], .012, .05, A, mode="sub"),
                               cyl("hole2", [.47, .007, 0], .012, .05, A, mode="sub")])]
    metal, pads = [], []
    for i, (x, s) in enumerate(((-.29, 1), (-.02, -1))):
        z0, z1 = (.045, .155) if s > 0 else (-.155, -.045)
        metal.append(grp(f"wedge{i}", [poly("cheek", [(x-.03, .012), (x+.175, .012), (x+.182, .045), (x+.03, .212), (x-.008, .212)], z0, z1, A),
                                        cyl("eye", [x+.005, .085, (z0+z1)/2], .028, .24, A, axis="z", mode="sub")]))
        metal += [cyl(f"axle{i}", [x+.06, .032, s*.035], .012, .1, A2, axis="z"), cyl(f"knob{i}", [x+.005, .18, s*.158], .019, .016, A2, axis="z", round=.3)]
        ang = math.degrees(math.atan2(.167, -.152))
        ux, uy = cs(ang), sn(ang)
        cx, cy = (x+.182+x+.03)/2, (.045+.212)/2
        pads.append(box(f"pad{i}", [cx+uy*.008, cy-ux*.008, (z0+z1)/2], [.245, .024, .125], R_, round=.3, rotate=[0, 0, ang]))
    return "Starting blocks: toothed rail with two angled rubber foot pads", [layer("Aluminium", "aluminium", rail+metal, rough=.4), layer("Rubber", "rubber", pads)], {"setting": ["arena"]}


@piece("finish_line")
def finish_line():
    # two posts 1.25 m high, 2.4 m apart, a sagging checkered tape between them
    G, W, K = "#aab0b6", "#f0efe9", "#2a2b2f"
    X = 1.2
    posts = [lathe("base", [X, 0, 0], [[.17, 0], [.17, .022], [.15, .036], [.05, .045], [.035, .07]], G, mirror="x"),
             cyl("post", [X, .65, 0], .028, 1.2, G, mirror="x"), ball("cap", [X, 1.255, 0], [.072, .05, .072], G, mirror="x")]
    Y, sag, N = 1.13, .075, 20
    def h(x): return Y-sag*(1-(x/X)**2)
    white, black = [], []
    for i in range(N):
        x0, x1 = -X+2*X*i/N, -X+2*X*(i+1)/N
        y0, y1 = h(x0), h(x1); L = math.hypot(x1-x0, y1-y0); a = math.degrees(math.atan2(y1-y0, x1-x0))
        cx, cy = (x0+x1)/2, (y0+y1)/2
        white.append(box(f"w{i}", [cx, cy, 0], [L+.004, .13, .016], W, rotate=[0, 0, a]))
        dy = .0325 if i % 2 else -.0325
        black.append(box(f"k{i}", [cx-sn(a)*dy, cy+cs(a)*dy, 0], [L, .065, .022], K, rotate=[0, 0, a]))
    sleeve = [cyl("sleeve", [X, Y, 0], .038, .15, W, round=.1, mirror="x")]
    return "Finish line: a checkered tape stretched between two weighted posts", [layer("Steel", "steel", posts, hollow=True), layer("Cloth_tape", "cloth", white+sleeve), layer("Cloth_check", "cloth", black)], {"setting": ["arena"]}


@piece("relay_baton")
def relay_baton():
    # relay baton 29 cm long, 4 cm thick, thin open tube
    C = "#c5cad0"
    tube = grp("tube", [cyl("skin", [0, 0, 0], .02, .29, C, axis="x", round=.06), cyl("bore", [0, 0, 0], .0165, .32, "#85898f", axis="x", mode="sub")], at=[0, .02, 0], rotate=[0, 55, 0])
    return "Relay baton: a smooth open aluminium tube", [layer("Aluminium", "aluminium", [tube], rough=.32)], {"mount": "held", "setting": ["arena"]}


@piece("stopwatch")
def stopwatch():
    # mechanical stopwatch: case 62 mm across, 86 mm high with crown and ring
    S_, D, K, F = "#c3c7cc", "#8e939a", "#26272a", "#f4f2ea"
    cy = .032
    case = [grp("case", [cyl("body", [0, cy, 0], .032, .02, S_, axis="z", round=.45), cyl("well", [0, cy, .0105], .0272, .008, D, axis="z", mode="sub")]),
            torus("bezel", [0, cy, .0087], .0292, .0025, S_, axis="z"),
            cyl("stem", [0, .066, 0], .0042, .01, S_), torus("bow", [0, .0775, 0], .0095, .0021, S_, axis="z"),
            cyl("neck_l", [-.0222, .0544, 0], .0032, .01, S_, rotate=[0, 0, 45]), cyl("cap_l", [-.0264, .0586, 0], .0049, .006, S_, rotate=[0, 0, 45], round=.3),
            cyl("neck_r", [.0222, .0544, 0], .0032, .01, S_, rotate=[0, 0, -45])]
    button = [cyl("crown", [0, .0722, 0], .0062, .0064, D, round=.2), cyl("cap_r", [.0264, .0586, 0], .0049, .006, D, rotate=[0, 0, -45], round=.3)]
    dial = [cyl("face", [0, cy, .0058], .0275, .0022, F, axis="z")]
    ticks = []
    for i in range(60):
        a = i*6; big = i % 5 == 0
        r0, r1 = (.0205 if big else .0232), .0258
        rm = (r0+r1)/2
        ticks.append(box(f"t{i}", [rm*sn(a), cy+rm*cs(a), .0071], [.0012 if big else .0006, r1-r0, .001], K, rotate=[0, 0, -a]))
    ticks.append(torus("sub", [0, cy+.0112, .0069], .0072, .0005, K, axis="z"))
    ticks += [box(f"s{i}", [.0055*sn(i*45), cy+.0112+.0055*cs(i*45), .0071], [.0006, .0022, .001], K, rotate=[0, 0, -i*45]) for i in range(8)]
    ticks.append(rod("small_hand", [0, cy+.0112, .0078], [-.0022, cy+.0152, .0078], .0006, K))
    hand = [rod("needle", [-.0065*sn(52), cy-.0065*cs(52), .0088], [.0225*sn(52), cy+.0225*cs(52), .0088], .0008, K, round_=1),
            cyl("hub", [0, cy, .0078], .0027, .0034, K, axis="z", round=.3)]
    return "Stopwatch: round steel case with crown, ring and side buttons, white dial with ticks and a sweep hand", [
        layer("Stainless_steel", "stainless_steel", case, rough=.25, metal=.8), layer("Steel_button", "steel", button), layer("Enamel_dial", "enamel", dial),
        layer("Enamel_marks", "enamel", ticks), layer("Steel_hand", "steel", hand, finish="painted")], {
        "mount": "held", "parts": {"hand": part(["Steel_hand"], "spin", [0, cy, .0083], [0, 0, 1]), "button": part(["Steel_button"], "slide", [0, .072, 0], [0, 1, 0])}}


@piece("whistle")
def whistle():
    # referee whistle 6 cm long: round chamber, flat mouthpiece to the left, slot on top, split ring behind
    C, IN = "#c9ccd1", "#55595f"
    def u(*v): return [q/100 for q in v]
    body = grp("body", [cyl("drum", u(.8, 1.45, 0), .0145, .022, C, axis="z", round=.16),
                        poly("mouth", [(-.038, .0182), (.004, .0142), (.008, .029), (-.038, .0272)], -.0092, .0092, C, soft=.0015),
                        cyl("chamber", u(.8, 1.45, 0), .0112, .0176, IN, axis="z", mode="sub"),
                        box("slot", u(-.25, 2.95, 0), u(.95, 1.5, 1.36), IN, mode="sub"),
                        box("windway", u(-2.6, 2.3, 0), u(3.0, .28, 1.36), IN, mode="sub"),
                        box("lip", u(-3.0, 2.76, 0), u(.35, .12, .8), IN, round=1, mode="sub"),
                        torus("rim_f", u(.8, 1.45, 1.13), .0105, .0007, IN, axis="z", mode="sub")])
    lug = [box("lug", u(1.95, 2.55, 0), u(.6, .55, .7), C, round=.35, rotate=[0, 0, -45])]
    ring_ = [torus("ring", u(2.55, 2.75, 0), .0075, .001, "#a9adb3", axis="z")]
    return "Whistle: polished steel referee whistle with a ring", [layer("Stainless_steel", "stainless_steel", [grp("yaw", [fine("w", [body]+lug, 10)], rotate=[0, 62, 0])], rough=.22, metal=.85),
        layer("Steel_ring", "steel", [grp("yaw", [fine("r", ring_, 10)], rotate=[0, 62, 0])])], {"mount": "held"}


@piece("podium")
def podium():
    # winners' podium 1.86 m wide, .62 deep: middle .66 high, left .46, right .36
    BODY, TRIM, W = "#d9dad6", "#959aa1", "#b9804b"
    base = [bx("base", -.96, .96, 0, .05, -.35, .35, W, round=.06)]
    body, trim, tops = [], [], []
    for n, x0, x1, h in (("second", -.9, -.3, .46), ("first", -.3, .3, .68), ("third", .3, .9, .36)):
        top = h-.04
        body.append(grp(n, [bx("shell", x0+.004, x1-.004, .045, top, -.29, .29, BODY),
                            bx("panel_f", x0+.04, x1-.04, .085, top-.035, .276, .32, BODY, mode="sub"),
                            bx("panel_b", x0+.04, x1-.04, .085, top-.035, -.32, -.276, BODY, mode="sub")]))
        trim += [bx(f"{n}_cl", x0+.002, x0+.03, .048, top, .272, .296, TRIM, round=.2), bx(f"{n}_cr", x1-.03, x1-.002, .048, top, .272, .296, TRIM, round=.2)]
        trim += [ball(f"{n}_r{i}{j}", [x, y, .296], .014, TRIM) for i, x in enumerate((x0+.016, x1-.016)) for j, y in enumerate((.075, top-.02))]
        tops.append(bx(f"{n}_top", x0-.012 if n != "third" else x0, x1+.012 if n != "second" else x1, top-.002, h, -.315, .315, W, round=.12))
    return "Winners' podium: three steps with wooden tops, the middle one highest", [layer("Plywood", "plywood", body, hollow=True, finish="painted"),
        layer("Aluminium", "aluminium", trim), layer("Wood", "lumber", base+tops, finish="varnished")], {"setting": ["arena"]}


@piece("archery_target")
def archery_target():
    # 1.22 m straw boss with five colour rings on a three legged wooden stand, 1.8 m high
    W, W2, STRAW = "#b98a55", "#9c7043", "#d4b376"
    cy, tilt = 1.06, -10
    def T(n, kids): return grp(n, kids, at=[0, cy, 0], rotate=[tilt, 0, 0])
    boss = [T("boss", [cyl("straw", [0, 0, 0], .63, .14, STRAW, axis="z", round=.22),
                       torus("bind", [0, 0, .068], .617, .006, STRAW, axis="z", mode="sub")])]
    rings = []
    for k, (n, c, r) in enumerate((("white", "#efece2", .595), ("black", "#33343a", .476), ("blue", "#4f9fd0", .357), ("red", "#d0473d", .238), ("yellow", "#eec540", .119))):
        rings.append(layer(f"Paper_{n}", "paper", [T(n, [cyl("disc", [0, 0, .068+k*.0028], r, .012, c, axis="z")])]))
    def W_(x, ly, lz):  # a point of the tilted frame, in the world
        a = math.radians(tilt)
        return [x, cy+ly*math.cos(a)-lz*math.sin(a), ly*math.sin(a)+lz*math.cos(a)]
    apex = W_(0, .7, -.1)
    wood = [rod("leg_l", W_(-.055, .71, -.1), W_(-.46, -1.055, -.1), .034, W),
            rod("leg_r", W_(.055, .71, -.1), W_(.46, -1.055, -.1), .034, W),
            rod("back", apex, [0, .03, -.78], .032, W2),
            rod("cross", W_(-.43, -.66, -.095), W_(.43, -.66, -.095), .03, W2),
            rod("peg_l", W_(-.33, -.575, -.11), W_(-.33, -.575, .11), .022, W2),
            rod("peg_r", W_(.33, -.575, -.11), W_(.33, -.575, .11), .022, W2),
            box("head", apex, [.19, .13, .09], W2, round=.3, rotate=[tilt, 0, 0])]
    return "Archery target: straw boss with coloured rings on a three legged wooden stand", [layer("Straw", "straw", boss), layer("Wood", "lumber", wood)]+rings, {"setting": ["camp"]}


run(__file__)
