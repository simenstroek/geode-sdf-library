"""Grow sheet 17, rows 5 and 6: fishing and snow things, sails, a bungee cord."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


def yaw(n, kids, a, **k): return grp(n, kids, rotate=[0, a, 0], **k)


@piece("fishing_reel")
def fishing_reel():
    # spinning reel: 14 cm high, 17 cm long. spool toward -x, crank on +z
    D, G, L_, K, S_ = "#737a83", "#d9b25a", "#b4bac0", "#3b3e43", "#d0d4d8"
    ax = .066
    body = [ball("gear", [.012, ax, 0], [.066, .058, .040], D),
            poly("neck", [(-.030, ax-.022), (.0, ax-.024), (.0, ax+.024), (-.030, ax+.022)], -.013, .013, D, soft=.005, blend=.006),
            poly("stem", [(.004, ax+.015), (.030, ax+.018), (.004, .134), (-.012, .134)], -.006, .006, D, soft=.003, blend=.008),
            bx("foot", -.042, .036, .132, .141, -.009, .009, D, round=.5),
            cyl("boss", [.015, ax-.004, .021], .016, .012, D, axis="z", round=.2),
            cyl("rotor", [-.026, ax, 0], .030, .016, D, axis="x", round=.25)]
    spool = [cyl("lip_back", [-.038, ax, 0], .034, .007, G, axis="x", round=.3), cyl("lip_front", [-.070, ax, 0], .034, .009, G, axis="x", round=.3),
             torus("rim", [-.0745, ax, 0], .022, .0032, G, axis="x")]
    line = [cyl("line", [-.054, ax, 0], .027, .028, L_, axis="x", round=0)] + [torus(f"wind{i}", [x, ax, 0], .027, .0019, L_, axis="x") for i, x in enumerate((-.061, -.054, -.047))]
    cap = [cyl("drag", [-.078, ax, 0], .016, .010, K, axis="x", round=.35), cyl("dot", [-.084, ax, 0], .006, .005, K, axis="x", round=.3)]
    bail = [bent("bail", [(-.030, ax+.024, .020), (-.066, ax+.042, .010), (-.082, ax+.030, -.016), (-.064, ax-.004, -.040), (-.030, ax-.022, -.022)], .0026, S_, f=.018, seg=4),
            cyl("roller", [-.030, ax+.024, .022], .006, .010, S_, axis="z", round=.3), cyl("pin", [-.030, ax-.022, -.022], .005, .010, S_, axis="z", round=.3)]
    crank = [cyl("axle", [.015, ax-.004, .032], .006, .016, S_, axis="z"), bent("arm", [(.015, ax-.004, .040), (.040, ax-.014, .046), (.060, .022, .048)], .0045, S_, f=.02),
             cyl("knobpin", [.060, .022, .056], .004, .016, S_, axis="z")]
    knob = [cyl("knob", [.060, .022, .072], .0135, .028, K, axis="z", round=.7), cyl("waist", [.060, .022, .064], .010, .012, K, axis="z")]
    kids = lambda s: [yaw("y", s, 35)]
    return "Spinning reel 14 cm: foot and stem, gear body, gold rimmed spool wound with line, wire bail, crank with round knob", [
        layer("Aluminium", "aluminium", kids(body), finish="painted"), layer("Brass", "brass", kids(spool)), layer("Nylon", "plastic", kids(line)),
        layer("Plastic", "plastic", kids(cap)), layer("Steel", "stainless_steel", kids(bail)), layer("Steel_crank", "stainless_steel", kids(crank)), layer("Rubber_knob", "rubber", kids(knob))], {
        "mount": "held", "parts": {"crank": part(["Steel_crank", "Rubber_knob"], "spin", [.015*cs(35)+.02*sn(35), ax-.004, -.015*sn(35)+.02*cs(35)], [sn(35), 0, cs(35)])}}


@piece("tackle_box")
def tackle_box():
    # .42 wide, .28 high with handle, .22 deep
    Gn, Gd, C, Cl, K, O = "#5d7f63", "#4a6a51", "#e6dcc0", "#d9dfe0", "#2b2d2f", "#c99a3f"
    base = [bx("tub", -.20, .20, 0, .125, -.105, .105, Gn, round=.14),
            bx("belt", -.206, .206, .103, .128, -.111, .111, Gn, round=.2),
            bx("foot", .11, .17, -.0, .012, .07, .108, Gd, round=.3, mirror="xz"),
            bx("rib", .105, .117, .025, .09, .101, .109, Gd, round=.4, mirror="x")]
    lid = [bx("top", -.205, .205, .132, .215, -.110, .110, C, round=.28), bx("skirt", -.208, .208, .130, .150, -.113, .113, C, round=.2),
           bx("well", .095, .178, .205, .26, -.082, .082, C, mode="sub", round=.1, mirror="x"),
           bx("deck", -.085, .085, .206, .225, -.085, .085, C, round=.35)]
    clear = [bx("flap", .099, .174, .204, .220, -.078, .078, Cl, round=.3, mirror="x")]
    handle = [bent("handle", [(-.075, .222, 0), (-.072, .268, 0), (.072, .268, 0), (.075, .222, 0)], .0125, Gd, f=.022),
              bx("lug", .060, .090, .215, .236, -.020, .020, Gd, round=.3, mirror="x")]
    latch = [bx("plate", -.030, .030, .095, .160, .108, .121, K, round=.25), bx("tongue", -.020, .020, .075, .105, .112, .128, K, round=.4),
             cyl("pin", [0, .15, .118], .006, .068, K, axis="x")]
    badge = [bx("badge", .11, .165, .045, .068, .103, .1085, O, round=.15)]
    return "Tackle box 42 cm: green tub, cream lid with two clear topped trays, carrying handle and front latch", [
        layer("Plastic", "plastic", base, hollow=True), layer("Plastic_lid", "plastic", lid, hollow=True), layer("Plastic_clear", "plastic", clear), layer("Plastic_handle", "plastic", handle),
        layer("Plastic_latch", "plastic", latch), layer("Brass", "brass", badge)], {
        "setting": ["harbour"], "parts": {"lid": part(["Plastic_lid", "Plastic_clear", "Plastic_handle"], "hinge", [0, .13, -.112], [1, 0, 0])}}


@piece("bait_bucket")
def bait_bucket():
    # 30 cm across, 34 cm high white pail with a hatch in the lid and a wire bail hung to the front
    W, W2, Gr, S_ = "#eceeec", "#dfe3e2", "#8fa0a8", "#a7adb2"
    pail = [shell("pail", [[.122, 0], [.130, .010], [.150, .292]], .007, W, floor=.012),
            torus("band1", [0, .258, 0], .149, .006, W), torus("band2", [0, .288, 0], .151, .0065, W),
            cyl("boss", [.151, .235, 0], .016, .016, W, axis="x", round=.3, mirror="x")]
    lid = [lathe("lid", [0, 0, 0], [[.155, .290], [.160, .300], [.156, .316], [.138, .318], [.130, .330], [.05, .334]], W2),
           bx("hatch_hole", -.062, .062, .312, .36, .0, .095, W2, mode="sub", round=.3)]
    flap = [bx("flap", -.055, .055, .308, .319, .008, .087, Gr, round=.3), bx("tab", -.022, .022, .316, .326, .068, .084, Gr, round=.4)]
    bail = [bent("bail", [(-.158, .235, 0), (-.172, .205, .06), (-.115, .135, .148), (0, .118, .175), (.115, .135, .148), (.172, .205, .06), (.158, .235, 0)], .0036, S_, f=.05)]
    grip = [rod("grip", (-.055, .1195, .175), (.055, .1195, .175), .0115, W, round_=.6)]
    return "Bait bucket: white pail with ribs, lid with a small hatch, wire handle with a roller grip", [
        layer("Plastic", "plastic", pail, hollow=True), layer("Plastic_lid", "plastic", lid, hollow=True), layer("Plastic_hatch", "plastic", flap), layer("Steel", "steel", bail), layer("Plastic_grip", "plastic", grip)], {
        "setting": ["harbour"], "parts": {"lid": part(["Plastic_lid", "Plastic_hatch"], "loose")}}


@piece("lobster_trap")
def lobster_trap():
    # .92 long, .42 high, .52 deep: wooden frame, diamond netting, netted entrance in the front
    Wd, Wd2, Nt, Dk = "#b08758", "#96714a", "#739895", "#3f5a58"
    X, Y, Z = .44, .40, .24
    frame = []
    for i, x in enumerate((-X, .10, X)):
        frame += [bx(f"post{i}", x-.02, x+.02, 0, Y, Z-.02, Z+.02, Wd, round=.15, mirror="z"),
                  bx(f"cross_top{i}", x-.019, x+.019, Y-.038, Y+.002, -Z, Z, Wd, round=.15), bx(f"cross_low{i}", x-.019, x+.019, .002, .038, -Z, Z, Wd, round=.15)]
    frame += [bx("rail_low", -X-.022, X+.022, 0, .042, Z-.018, Z+.022, Wd, round=.15, mirror="z"), bx("rail_top", -X-.022, X+.022, Y-.038, Y+.004, Z-.018, Z+.022, Wd, round=.15, mirror="z")]
    slats = [bx(f"slat{i}", -X, X, .004, .026, z-.028, z+.028, Wd2, round=.2) for i, z in enumerate((-.15, -.05, .05, .15))]
    p = .085
    def net(n, w, h):
        """Panel of diamond netting centred on 0 in x-y: two sets of slanted cords cut off at the edges."""
        out, a, b = [], w/2, h/2
        for d in (1, -1):
            k = -int((a+b)/p)
            while k*p < a+b:
                c = k*p + (p/2 if d < 0 else 0); k += 1   # the line x - d*y = c
                y0, y1 = max(-b, min(d*(-a-c), d*(a-c))), min(b, max(d*(-a-c), d*(a-c)))
                if y1-y0 > .02: out.append(rod(f"{n}{len(out)}", (c+d*y0, y0, 0), (c+d*y1, y1, 0), .006, Nt))
        return out
    nets = [grp("front", net("f", 2*X, Y-.03), at=[0, Y/2, Z]), grp("back", net("b", 2*X, Y-.03), at=[0, Y/2, -Z]),
            grp("top", net("t", 2*X, 2*Z), at=[0, Y-.008, 0], rotate=[90, 0, 0]),
            grp("endl", net("l", 2*Z, Y-.03), at=[-X, Y/2, 0], rotate=[0, 90, 0]), grp("endr", net("r", 2*Z, Y-.03), at=[X, Y/2, 0], rotate=[0, 90, 0])]
    entry = [torus("mouth", [-.17, .20, Z+.004], .085, .014, Dk, axis="z"), torus("inner", [-.17, .19, Z-.10], .055, .010, Dk, axis="z")]
    for i, a in enumerate((45, 135, 225, 315)):
        entry.append(rod(f"cord{i}", (-.17+.083*cs(a), .20+.083*sn(a), Z), (-.17+.055*cs(a), .19+.055*sn(a), Z-.10), .006, Dk))
        entry.append(rod(f"tie{i}", (-.17+.085*cs(a), .20+.085*sn(a), Z+.002), (-.17+.20*cs(a), .20+.17*sn(a), Z+.002), .006, Dk))
    return "Lobster trap: wooden slatted frame, blue green diamond netting, round netted entrance", [
        layer("Wood", "lumber", frame+slats), layer("Rope_net", "rope", nets), layer("Rope_entry", "rope", entry)], {"setting": ["harbour"]}


@piece("ski")
def ski():
    # one ski 1.65 m, 11 cm at the shovel, 8 cm at the waist, turned up tip toward +x
    W, Bl, K, Gy, Ed = "#ecedee", "#6f9fc8", "#2f3236", "#8a9097", "#50545a"
    def half(n, x0, x1, w0, w1, y0, y1, c): return grp(n, [poly("p", [(x0, -w0/2), (x1, -w1/2), (x1, w1/2), (x0, w0/2)], -(y1-y0)/2, (y1-y0)/2, c)], at=[0, (y0+y1)/2, 0], rotate=[90, 0, 0])
    deck = [half("tail", -.80, -.08, .098, .080, .004, .022, W), half("fore", -.08, .66, .080, .108, .004, .022, W),
            grp("tip1", [half("a", -.01, .085, .108, .100, -.009, .009, W)], at=[.66, .013, 0], rotate=[0, 0, 13]),
            grp("tip2", [half("b", -.01, .06, .100, .082, -.009, .009, W), cyl("round", [.058, 0, 0], .041, .018, W)], at=[.743, .032, 0], rotate=[0, 0, 30])]
    sole = [half("tail_s", -.795, -.08, .094, .076, 0, .008, Ed), half("fore_s", -.08, .66, .076, .104, 0, .008, Ed)]
    def mark(n, x, z, a, l, w): return box(n, P(x, .0222, z), P(l, .0036, w), Bl, rotate=[0, a, 0])
    art = [mark("m0", -.60, .005, 24, .15, .022), mark("m1", -.54, -.010, 24, .10, .014), mark("m2", -.66, .0, 24, .07, .012),
           mark("m3", .50, -.004, -22, .17, .024), mark("m4", .43, .012, -22, .09, .013), mark("m5", .58, -.012, -22, .08, .012)]
    plate = [bx("rail", -.31, .14, .020, .032, -.030, .030, Gy, round=.15)]
    bind = [bx("toe", .06, .14, .030, .062, -.040, .040, K, round=.35), bx("toe_cup", .045, .078, .038, .082, -.032, .032, K, round=.4),
            bx("toe_tip", .13, .185, .030, .050, -.024, .024, K, round=.4),
            bx("heel", -.27, -.17, .030, .068, -.038, .038, K, round=.3), bx("heel_cup", -.195, -.165, .045, .098, -.034, .034, K, round=.4),
            grp("lever", [bx("l", -.075, .005, -.008, .010, -.022, .022, K, round=.5)], at=[-.262, .062, 0], rotate=[0, 0, -22]),
            cyl("brake", [-.12, .036, .050], .006, .09, K, axis="x", mirror="z"), bx("brake_base", -.17, -.14, .022, .040, -.055, .055, K, round=.3)]
    steel = [bx("toe_bar", .075, .12, .058, .068, -.022, .022, Gy, round=.3), bx("heel_bar", -.255, -.205, .065, .076, -.022, .022, Gy, round=.3)]
    deck, sole, art, plate, steel, bind = [[yaw("y", q, 65)] for q in (deck, sole, art, plate, steel, bind)]
    return "Ski 1.65 m: white deck with sidecut and turned up tip, blue flashes, toe and heel binding", [
        layer("Plastic", "plastic", deck), layer("Plastic_art", "plastic", art), layer("Steel_edge", "steel", sole), layer("Aluminium", "aluminium", plate+steel), layer("Plastic_binding", "plastic", bind)], {"mount": "ground", "setting": ["mountain"]}


@piece("ski_poles")
def ski_poles():
    # two poles 1.2 m lying side by side, baskets touching
    Al, Bl, K, Ti = "#c3c8cd", "#6b92c4", "#2a2c2f", "#8a9096"
    R = .046
    shaft, band, grip, basket, tip = [], [], [], [], []
    for i, (dz, dx) in enumerate(((-.044, 0), (.044, 0))):
        y = R; X = lambda v: v+dx
        shaft += [rod(f"s{i}", (X(-.50), y, dz), (X(.45), y, dz), .0085, Al)]
        band += [rod(f"b{i}", (X(.08), y, dz), (X(.34), y, dz), .0095, Bl)]
        grip += [rod(f"g{i}", (X(.43), y, dz), (X(.57), y, dz), .017, K, round_=.3), cyl(f"knob{i}", [X(.575), y, dz], .024, .028, K, axis="x", round=.5),
                 cyl(f"collar{i}", [X(.435), y, dz], .022, .016, K, axis="x", round=.4),
                 torus(f"strap{i}", [X(.50), .007, dz+(.05 if dz > 0 else -.05)], .042, .007, K),
                 rod(f"tie{i}", (X(.555), y, dz), (X(.53), .009, dz+(.082 if dz > 0 else -.082)), .0075, K)]
        basket += [cyl(f"disc{i}", [X(-.50), y, dz], R, .012, K, axis="x", round=.3), cyl(f"hub{i}", [X(-.50), y, dz], .016, .040, K, axis="x", round=.4)]
        tip += [lathe(f"t{i}", [X(-.565), y, dz], [[.002, -.03], [.0075, .025], [.008, .05]], Ti, rotate=[0, 0, -90])]
    T = lambda s: [yaw("y", s, 65)]
    return "Two ski poles: thin aluminium shafts with a blue band, black grips with wrist loops, round baskets and tips", [
        layer("Aluminium", "aluminium", T(shaft)), layer("Aluminium_band", "aluminium", T(band), finish="painted"), layer("Plastic", "plastic", T(grip)), layer("Plastic_basket", "plastic", T(basket)), layer("Steel", "steel", T(tip))], {"mount": "held", "setting": ["mountain"]}


@piece("ski_boots")
def ski_boots():
    # one alpine boot: 31 cm long, 34 cm high, 13 cm wide; toe to +z, yawed to the left
    G, Gd, K, Lt, S_ = "#858d97", "#757c86", "#383c42", "#d5dade", "#d6dade"
    sole = [bx("sole", -.058, .058, .006, .028, -.125, .135, K, round=.3), bx("toe_lug", -.048, .048, 0, .033, .115, .168, K, round=.25),
            bx("heel_lug", -.048, .048, 0, .033, -.152, -.105, K, round=.25), bx("tread", -.058, .058, 0, .016, -.10, .09, K, round=.2),
            bx("gap", -.08, .08, -.01, .006, -.035, .02, K, mode="sub")]
    def cylo(n, at, sx, h, sz, c, **k): return S("cylinder", n, at, [sx, h, sz], c, **k)
    shellb = [ball("toe", [0, .060, .100], [.115, .080, .130], G), bx("vamp", -.060, .060, .030, .100, -.055, .105, G, round=.55, blend=.025),
              bx("heelbox", -.062, .062, .030, .135, -.140, -.020, G, round=.45, blend=.025),
              grp("instep", [bx("i", -.052, .052, -.040, .030, -.075, .075, G, round=.6)], at=[0, .110, .010], rotate=[28, 0, 0], blend=.025),
              cylo("ankle", [0, .135, -.058], .124, .100, .140, G, round=.3, blend=.025)]
    cuff = [grp("cuff", [cylo("tube", [0, 0, 0], .132, .150, .148, Gd, round=.12),
                         cylo("mouth", [0, .075, .0], .100, .11, .114, Gd, mode="sub"),
                         bx("split", -.003, .003, -.09, .09, .05, .09, Gd, mode="sub")], at=[0, .222, -.050], rotate=[9, 0, 0])]
    liner = [grp("liner", [torus("lip", [0, 0, 0], .048, .012, K), cylo("sleeve", [0, -.030, 0], .108, .060, .120, K, round=.1), cylo("bore", [0, -.01, 0], .078, .12, .090, K, mode="sub"),
                           bx("tongue", -.032, .032, -.030, .038, .040, .064, K, round=.6, blend=.008)], at=[0, .308, -.036], rotate=[9, 0, 0])]
    def band(n, y, z, a, sx, sz): return grp(n, [cylo("o", [0, 0, 0], sx, .024, sz, K, round=.2), cylo("i", [0, 0, 0], sx-.022, .05, sz-.022, K, mode="sub")], at=[0, y, z], rotate=[a, 0, 0])
    straps = [band("power", .283, -.041, 9, .145, .161)]
    metal = []
    def buckle(n, at, rx, ry, w=.108):
        return grp(n, [bx("base", -w/2, w/2, -.006, .007, -.004, .006, S_, round=.3), bx("lever", -.006, w/2+.008, -.010, .010, .004, .014, S_, round=.4),
                       bx("rung", -w/2+.008, -w/2+.016, -.011, .012, .002, .011, S_, round=.3, repeat=lin(3, 1, 1, .013, 0, 0))], at=P(*at), rotate=[rx, ry, 0])
    metal += [buckle("c1", [0, .262, .030], 9, 0), buckle("c2", [0, .207, .022], 9, 0)]
    metal += [grp("f1", [buckle("b", [0, 0, 0], -62, 0)], at=[0, .126, .036]), grp("f2", [buckle("b", [0, 0, 0], -80, 0)], at=[0, .099, .095])]
    ridge = [grp("s1", [bx("s", -.056, .056, -.006, .006, -.014, .014, K, round=.4)], at=[0, .119, .034], rotate=[28, 0, 0]),
             bx("s2", -.052, .052, .088, .102, .078, .106, K, round=.4)]
    T = lambda s: [yaw("y", s, -22)]
    return "Ski boot: grey hard shell with tall cuff, black liner, lugged sole, four silver buckles and a strap", [
        layer("Rubber", "rubber", T(sole)), layer("Plastic", "plastic", T(shellb)), layer("Plastic_cuff", "plastic", T(cuff)), layer("Foam", "foam", T(liner)),
        layer("Cloth_strap", "cloth", T(straps+ridge)), layer("Aluminium", "aluminium", T(metal))], {"setting": ["mountain"]}


@piece("ski_jump_ramp")
def ski_jump_ramp():
    # big air ramp 17 m long, 10 m high, track 3 m wide; high end at -x
    Sn, Gy, Gd = "#f4f8fb", "#7d8a99", "#6d7680"
    pts = [(-8.2, 9.2), (-6.9, 9.1), (-5.6, 8.1), (-2.6, 4.4), (-1.0, 3.0), (.6, 2.55), (2.0, 2.75), (3.3, 2.4), (5.4, 1.0), (6.8, .42), (8.6, .22)]
    W = 1.5
    track, rails, frame = [], [], []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        l = math.dist(a, b); ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        track.append(grp(f"seg{i}", [bx("s", -.06, l+.06, -.38, 0, -W, W, Sn, round=.15)], at=P(a[0], a[1], 0), rotate=[0, 0, round(ang, 3)]))
        rails.append(rod(f"wall{i}", (a[0], a[1]+.20, W), (b[0], b[1]+.20, W), .17, Gy, round_=1, mirror="z"))
        rails.append(rod(f"under{i}", (a[0], a[1]-.34, W-.1), (b[0], b[1]-.34, W-.1), .14, Gy, round_=1, mirror="z"))
    def top(x):
        for a, b in zip(pts, pts[1:]):
            if a[0] <= x <= b[0]: return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
    xs = [-7.9, -6.0, -4.1, -2.2, -.3, 1.8, 3.8]
    for i, x in enumerate(xs):
        h = top(x)-.3
        frame += [rod(f"leg{i}", (x, 0, W-.12), (x, h, W-.12), .12, Gd, mirror="z"), rod(f"tie{i}", (x, h-.15, -W), (x, h-.15, W), .10, Gd),
                  bx(f"pad{i}", x-.25, x+.25, 0, .10, W-.37, W+.13, Gd, mirror="z")]
        if h > 3: frame.append(rod(f"mid{i}", (x, h*.5, -W), (x, h*.5, W), .09, Gd))
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        ha, hb = top(a)-.35, top(b)-.35
        frame.append(rod(f"brace{i}", (a, .1, W-.12), (b, hb, W-.12), .09, Gd, mirror="z"))
        if i < 3: frame += [rod(f"brace_b{i}", (a, ha, W-.12), (b, .1, W-.12), .09, Gd, mirror="z"), rod(f"girt{i}", (a, hb*.5, W-.12), (b, hb*.5, W-.12), .09, Gd, mirror="z")]
    frame += [rod("post", (-8.15, 9.0, W), (-8.15, 10.2, W), .11, Gd, mirror="z"), rod("bar", (-8.15, 10.1, -W), (-8.15, 10.1, W), .10, Gd)]
    run_ = [bx("runout", 6.6, 8.9, 0, .18, -W-.15, W+.15, Sn, round=.5)]
    return "Ski jump ramp: snow covered chute curving down from a steel lattice tower with a kicker hump and side walls", [
        layer("Snow", "snow", track+run_), layer("Steel", "steel", rails, finish="painted", hollow=True), layer("Steel_frame", "steel", frame, finish="painted", hollow=True)], {"setting": ["mountain"]}


@piece("sled_plastic")
def sled_plastic():
    # 1.0 m tray .46 wide, .15 high, tow rope at the -x end
    R_, Rp = "#d23a32", "#dcc49c"
    def rr(n, x0, x1, hw, y0, y1, rad_, **k):
        return grp(n, [bx("a", x0+rad_, x1-rad_, y0, y1, -hw, hw, R_), bx("b", x0, x1, y0, y1, -hw+rad_, hw-rad_, R_),
                       cyl("c", [x0+rad_, (y0+y1)/2, hw-rad_], rad_, y1-y0, R_, mirror="z", round=.15), cyl("d", [x1-rad_, (y0+y1)/2, hw-rad_], rad_, y1-y0, R_, mirror="z", round=.15)], **k)
    tray = [rr("outer", -.49, .49, .205, 0, .125, .13), rr("lip", -.515, .515, .232, .108, .145, .15, blend=.014), rr("inner", -.45, .455, .175, .028, .4, .105, mode="sub"),
            bx("grip_hole", -.27, -.13, .080, .116, -.3, .3, R_, round=.6, mode="sub"), bx("grip_hole2", .10, .24, .080, .116, -.3, .3, R_, round=.6, mode="sub"),
            rod("rib_mid", (-.36, .030, 0), (.38, .030, 0), .013, R_, round_=1, blend=.008), rod("rib", (-.36, .030, .09), (.38, .030, .09), .013, R_, round_=1, blend=.008, mirror="z")]
    rope = [bent("rope", [(-.47, .128, .14), (-.60, .06, .15), (-.70, .012, .10), (-.70, .012, -.10), (-.60, .06, -.15), (-.47, .128, -.14)], .011, Rp, f=.06),
            ball("knot", [-.475, .136, .14], .032, Rp), ball("knot2", [-.475, .136, -.14], .032, Rp)]
    T = lambda s: [yaw("y", s, 40)]
    return "Plastic sled: red tray with rolled rim, hand grips, runner ribs and a tow rope", [layer("Plastic", "plastic", T(tray)), layer("Rope", "rope", T(rope))], {"setting": ["mountain"]}


@piece("snow_shovel")
def snow_shovel():
    # 1.3 m, blade .40 wide, standing on its edge, scoop facing +z
    Al, Ad, Wd, K = "#d0d5da", "#b4bbc1", "#c69a66", "#2b2d30"
    blade = [poly("plate", [(-.20, 0), (.20, 0), (.19, .25), (.13, .34), (-.13, .34), (-.19, .25)], -.012, .004, Al, soft=.004),
             rod("lip_side", (.190, .010, .062), (.186, .25, .022), .012, Al, round_=1, mirror="x"),
             grp("sides", [grp("side", [poly("s", [(-.068, 0), (.008, 0), (.008, .255), (-.026, .255)], -.008, .008, Al, soft=.006)], at=[.187, 0, 0], rotate=[0, 90, 0])], mirror="x"),
             rod("top_side", (.183, .25, .016), (.125, .335, .012), .014, Al, round_=1, mirror="x"),
             rod("top", (-.125, .338, .006), (.125, .338, .006), .013, Al, round_=1),
             rod("ridge", (.070, .03, .002), (.022, .30, .010), .012, Ad, round_=1, blend=.012, mirror="x"),
             bx("edge", -.20, .20, 0, .022, -.012, .009, Ad, round=.3)]
    neck = [lathe("socket", [0, 0, 0], [[.038, .27], [.022, .36], [.0195, .50]], Ad), rod("rivet", (0, .455, -.025), (0, .455, .025), .007, Ad)]
    shaft = [rod("shaft", (0, .47, 0), (0, 1.08, 0), .0165, Wd)]
    grip = [lathe("ferrule", [0, 0, 0], [[.020, 1.05], [.021, 1.13], [.026, 1.16]], K),
            bent("d", [(0, 1.145, 0), (-.062, 1.20, 0), (-.068, 1.275, 0), (.068, 1.275, 0), (.062, 1.20, 0), (0, 1.145, 0)], .015, K, f=.025),
            rod("handbar", (-.055, 1.275, 0), (.055, 1.275, 0), .021, K, round_=.8)]
    blade, neck, shaft, grip = [[yaw("y", q, 18)] for q in (blade, neck, shaft, grip)]
    return "Snow shovel: wide aluminium scoop with raised sides and ribs, wooden shaft, black D grip", [
        layer("Aluminium", "aluminium", blade+neck), layer("Wood", "lumber", shaft), layer("Plastic", "plastic", grip)], {"mount": "held", "setting": ["mountain"]}


@piece("ice_axe")
def ice_axe():
    # 70 cm mountaineering axe standing on its spike; adze to -x, curved toothed pick to +x
    Al, St, K, Or = "#b7bdc3", "#8f969d", "#26282b", "#d9732f"
    shaft = [rod("shaft", (0, .22, 0), (0, .63, 0), .0145, Al)]
    band = [cyl("band", [0, .595, 0], .0165, .040, Or)]
    grip = [rod("grip", (0, .065, 0), (0, .245, 0), .0180, K, round_=.3), torus("g1", [0, .11, 0], .017, .004, K), torus("g2", [0, .15, 0], .017, .004, K), torus("g3", [0, .19, 0], .017, .004, K)]
    spike = [lathe("spike", [0, 0, 0], [[.002, 0], [.0155, .058], [.0165, .072]], St)]
    z = .008
    pick = [poly("p0", [(-.005, .625), (.055, .628), (.052, .668), (-.005, .675)], -z, z, St, soft=.003),
            poly("p1", [(.045, .628), (.110, .600), (.122, .636), (.048, .668)], -z, z, St, soft=.003),
            poly("p2", [(.105, .600), (.155, .552), (.172, .575), (.118, .636)], -z, z, St, soft=.003),
            poly("p3", [(.150, .552), (.182, .482), (.190, .500), (.170, .577)], -z, z, St, soft=.002),
            cyl("tooth", [.106, .600, 0], .0075, .05, St, axis="z", mode="sub"), cyl("tooth2", [.128, .579, 0], .0075, .05, St, axis="z", mode="sub"),
            cyl("tooth3", [.149, .557, 0], .0075, .05, St, axis="z", mode="sub"), cyl("tooth4", [.163, .530, 0], .007, .05, St, axis="z", mode="sub"),
            cyl("eye", [.058, .648, 0], .010, .05, St, axis="z", mode="sub")]
    head = [bx("eye_block", -.022, .022, .620, .678, -.015, .015, St, round=.35),
            poly("adze_arm", [(-.072, .648), (-.01, .640), (-.01, .675), (-.072, .670)], -z, z, St, soft=.003),
            grp("adze", [bx("a", -.034, .004, -.006, .006, -.030, .030, St, round=.3)], at=[-.070, .657, 0], rotate=[0, 0, 14]),
            cyl("hole", [0, .650, 0], .008, .05, St, axis="z", mode="sub")]
    T = lambda s: [yaw("y", s, 30)]
    pick, head, shaft, band, grip, spike = [grp("y", [grp("pk", pick)], rotate=[0, 30, 0])], [grp("y", [grp("hd", head)], rotate=[0, 30, 0])], T(shaft), T(band), T(grip), T(spike)
    return "Ice axe: steel head with adze and toothed curved pick, aluminium shaft, rubber grip and spike", [
        layer("Steel", "steel", pick+head), layer("Aluminium", "aluminium", shaft), layer("Aluminium_band", "aluminium", band, finish="painted"),
        layer("Rubber", "rubber", grip), layer("Steel_spike", "steel", spike)], {"mount": "held", "setting": ["mountain"]}


@piece("ice_pick")
def ice_pick():
    # 26 cm: steel needle, ferrule, turned wooden grip with a black cap; point rests on the table
    Wd, St, K = "#9a6437", "#b9bfc5", "#222325"
    a = 5.3
    def along(n, prof, c, **k): return lathe(n, [0, 0, 0], prof, c, rotate=[0, 0, -90], **k)
    spike = [along("needle", [[.0008, -.13], [.0042, -.100], [.0046, .012]], St)]
    ferr = [along("ferrule", [[.0085, .006], [.0110, .010], [.0110, .028], [.0130, .032], [.0130, .040]], St)]
    grip = [along("grip", [[.0125, .038], [.0150, .048], [.0135, .062], [.0185, .098], [.0190, .112], [.0165, .120]], Wd)]
    cap = [along("cap", [[.0180, .116], [.0215, .122], [.0215, .136], [.0170, .142]], K)]
    T = lambda s: [yaw("y", [grp("tilt", s, at=[0, .0130, 0], rotate=[0, 0, a])], 18)]
    return "Ice pick: long steel needle, metal ferrule, waisted wooden handle with a black end cap", [
        layer("Steel", "stainless_steel", T(spike+ferr)), layer("Wood", "lumber", T(grip), finish="varnished"), layer("Rubber", "rubber", T(cap))], {"mount": "held", "setting": ["kitchen"]}


@piece("ice_fishing_hole")
def ice_fishing_hole():
    # round block of ice 1.3 m across, 16 cm high, hole 48 cm; a short rod stuck beside it, line down the hole
    Ic, Wd, K, St = "#d5e8f2", "#9a6b3f", "#3a3d42", "#aab1b8"
    ice = [lathe("slab", [0, 0, 0], [[.53, 0], [.56, .05], [.54, .13], [.50, .155]], Ic),
           cyl("lobe", [0, .065, 0], .14, .13, Ic, round=.7, blend=.05, repeat=rad(11, .50)),
           torus("lip", [0, .150, 0], .295, .045, Ic, blend=.04),
           lathe("hole", [0, 0, 0], [[.20, .030], [.235, .08], [.25, .15], [.29, .23]], Ic, mode="sub")]
    mound = [cyl("socket", [.42, .17, .06], .045, .07, Ic, round=.6)]
    rodp = [bent("rod", [(.44, .14, .07), (.37, .34, .05), (.27, .56, .025), (.15, .70, .01), (.02, .735, 0)], .011, Wd, f=.12),
            rod("handle", (.44, .15, .07), (.385, .30, .055), .022, Wd, round_=.8)]
    reel = [cyl("reel", [.365, .295, .098], .038, .030, K, axis="z", round=.3), cyl("hub", [.365, .295, .083], .012, .04, K, axis="z"),
            rod("crank", (.365, .295, .112), (.385, .268, .122), .008, K, round_=1)]
    line = [rod("line", (.022, .735, 0), (.0, .13, 0), .0065, St), lathe("sinker", [0, 0, 0], [[.006, .095], [.022, .12], [.008, .15]], St)]
    return "Ice fishing hole: round slab of ice with a scalloped edge and an empty hole, a short rod with reel and line", [
        layer("Ice", "ice", ice+mound), layer("Wood", "lumber", rodp), layer("Plastic", "plastic", reel), layer("Steel", "steel", line)], {
        "setting": ["mountain"], "sockets": {"water": {"for": "water", "at": [0, .10, 0], "size": .46}}}


@piece("parasail")
def parasail():
    # canopy 8 m across, 10.5 m from the empty harness to the crown; 12 broad gores in two bands
    cols = {"Red": "#d8453c", "Yellow": "#eec23f", "Blue": "#4a86c8", "Purple": "#9a5cab"}
    y0 = 6.8
    crown = [[4.0, 0], [3.86, .9], [3.3, 1.9], [2.35, 2.75], [1.2, 3.25], [.15, 3.42]]
    def dome(n, c):
        outer = lathe("o", [0, 0, 0], crown, c)
        inner = lathe("i", [0, 0, 0], [[3.78, -.2], [3.64, .85], [3.1, 1.74], [2.2, 2.52], [1.1, 3.00], [.1, 3.17]], c, mode="sub")
        return [outer, inner]
    def gore(i, band, c):
        a = 30*i
        # wedge between two planes through the axis; the upper and lower band split at 1.75
        k = [*dome("d", c),
             grp("w1", [bx("a", -.0, 9, -1, 5, -9, 0, c)], rotate=[0, a-15+90-90, 0], mode="intersect", blend=.16),
             grp("w2", [bx("b", -9, 9, -1, 5, 0, 9, c)], rotate=[0, a+15, 0], mode="intersect", blend=.16),
             bx("band", -6, 6, *((1.72, 5) if band else (-.6, 1.72)), -6, 6, c, mode="intersect", blend=.10)]
        if not band:
            m = math.radians(a)
            k.append(grp("vent", [ball("v", [3.75, .95, 0], [1.1, .42, 1.0], c)], rotate=[0, a, 0], mode="sub"))
        if not band:
            for d in (-15, 15): k.append(ball(f"scallop{d}", P(4.0*cs(a+d), -.15, -4.0*sn(a+d)), 1.15, c, mode="sub"))
        return grp(f"g{i}_{band}", k, at=[0, y0, 0])
    low = ["Red", "Yellow", "Blue", "Purple"]*3
    high = ["Yellow", "Red", "Purple", "Blue"]*3
    lays = {n: [] for n in cols}
    for i in range(12):
        lays[low[i]].append(gore(i, 0, cols[low[i]])); lays[high[i]].append(gore(i, 1, cols[high[i]]))
    lines = []
    for i in range(12):
        a = math.radians(30*i); x, z = 3.84*math.cos(a), -3.84*math.sin(a)
        lines.append(rod(f"l{i}", (x, y0+.12, z), (math.copysign(.62, x), .92, 0), .062, "#d6dade"))
    bar = [rod("spreader", (-.70, .92, 0), (.70, .92, 0), .08, "#9aa2aa", round_=1)]
    harness = [rod("strap", (.45, .92, 0), (.32, .30, 0), .07, "#3a3e45", round_=1, mirror="x"),
               bx("seat", -.46, .46, .14, .34, -.20, .28, "#3a3e45", round=.6), bx("back", -.40, .40, .28, .80, -.24, -.08, "#3a3e45", round=.6),
               rod("leg", (.25, .24, .15), (.25, 0, .15), .07, "#3a3e45", round_=1, mirror="x")]
    return "Parasail: round canopy of twelve coloured gores with vents, lines down to a spreader bar and an empty harness", [
        *[layer(f"Cloth_{n.lower()}", "cloth", s, hollow=True) for n, s in lays.items()], layer("Rope", "rope", lines), layer("Steel", "steel", bar, hollow=True), layer("Cloth_harness", "canvas", harness, hollow=True)], {"setting": ["harbour"]}


@piece("paraglider")
def paraglider():
    # wing 11 m span, chord 2.6 m, arched; 7.5 m from the harness to the top; leading edge to +z
    Or, Bl, Cr, K, Gy, Ln = "#e8792f", "#4f98d0", "#f0e6d4", "#2b2e33", "#8b929a", "#cfd4da"
    R, cy, N, da = 6.4, 1.3, 15, 8.8
    wing = {"o": [], "b": [], "c": []}; mouths = []
    def chord(j): return 1-.42*(abs(j)/7)**2.2
    for j in range(-7, 8):
        a = j*da; s = chord(j); key = "b" if abs(j) == 5 else "c" if abs(j) == 4 else "o"; col = {"o": Or, "b": Bl, "c": Cr}[key]
        w = R*math.radians(da)/2+.035
        prof = [(-1.30*s, .08*s), (-1.12*s, -.22*s), (1.28*s, -.05*s), (1.28*s, .03*s), (.15*s, .54*s), (-.72*s, .64*s), (-1.18*s, .40*s)]
        cell = grp("cell", [poly("p", prof, -w, w, col, soft=.14*s)], rotate=[0, 90, 0])
        wing[key].append(grp(f"c{j+7}", [cell], at=P(R*sn(a), cy+R*cs(a), 0), rotate=[0, 0, -a]))
        mouths.append(grp(f"m{j+7}", [ball("m", [0, .08*s, 1.25*s], [w*1.45, .32*s, .20], K)], at=P(R*sn(a), cy+R*cs(a), 0), rotate=[0, 0, -a]))
    lines = []
    for j in (-7, -5, -3, -1, 1, 3, 5, 7):
        a = j*da; s = chord(j); r = R-.05
        hub = (.30 if j > 0 else -.30, 1.25, 0)
        lines.append(rod(f"f{j+7}", (r*sn(a), cy+r*cs(a), .65*s), hub, .066, Ln))
        lines.append(rod(f"b{j+7}", (r*sn(a), cy+r*cs(a), -.55*s), hub, .066, Ln))
    clips = [rod("clip", (.30, 1.27, 0), (.28, .95, 0), .07, Gy, round_=1, mirror="x")]
    seat = [bx("seat", -.40, .40, .06, .32, -.22, .36, K, round=.65), bx("back", -.36, .36, .22, 1.02, -.34, -.08, K, round=.65, blend=.12),
            bx("side", .28, .44, .18, .50, -.22, .26, K, round=.6, blend=.08, mirror="x"),
            rod("riser", (.28, .40, -.02), (.28, 1.0, 0), .06, K, round_=1, mirror="x"),
            rod("chest", (-.28, .72, -.03), (.28, .72, -.03), .045, K, round_=1),
            rod("skid", (.24, .03, -.20), (.24, .03, .30), .045, K, round_=1, mirror="x"), rod("strut", (.24, .03, .05), (.24, .14, .05), .05, K, mirror="x")]
    trim = [rod("rail", (.40, .30, -.20), (.40, .30, .24), .045, Bl, round_=1, mirror="x")]
    return "Paraglider: arched orange wing of fifteen cells with blue and cream stripes and open cell mouths, lines to an empty harness seat", [
        layer("Cloth_orange", "cloth", wing["o"], hollow=True), layer("Cloth_blue", "cloth", wing["b"], hollow=True), layer("Cloth_cream", "cloth", wing["c"], hollow=True),
        layer("Cloth_shade", "cloth", mouths, hollow=True), layer("Rope", "rope", lines), layer("Steel", "steel", clips), layer("Cloth_harness", "canvas", [grp("big", seat, size=1.35)], hollow=True), layer("Cloth_trim", "cloth", [grp("big_t", trim, size=1.35)])], {"setting": ["mountain"]}


@piece("bungee_cord")
def bungee_cord():
    # coil 30 cm across, cord 14 mm, two steel hooks in front
    Ye, K, St = "#d9a93a", "#35302a", "#c3c8cd"
    t = .0085
    coil = [torus("c1", [0, t, -.01], .140, t, Ye), torus("c2", [.006, t*2.7, -.014], .134, t, Ye), torus("c3", [-.004, t*1.8, -.006], .118, t, Ye)]
    ends = [bent("tail", [(.070, t, .111), (.105, .011, .125), (.108, .011, .170)], t, Ye, f=.03),
            bent("tail2", [(-.070, t*2.7, .100), (-.105, .011, .125), (-.108, .011, .170)], t, Ye, f=.03)]
    flecks = []
    for i, a in enumerate(range(0, 360, 30)):
        r, y, cx, cz = (.134, t*2.7, .006, -.014)
        x, z = cx+r*cs(a), cz+r*sn(a)
        flecks.append(grp(f"f{i}", [torus("r", [0, 0, 0], t-.0006, .0016, K, axis="z")], at=P(x, y, z), rotate=[0, -a, 0]))
        x, z = .140*cs(a+15), -.01+.140*sn(a+15)
        flecks.append(grp(f"e{i}", [torus("r", [0, 0, 0], t-.0006, .0016, K, axis="z")], at=P(x, t, z), rotate=[0, -a-15, 0]))
    crimp = [cyl("crimp", [.108, .0125, .182], .0125, .030, St, axis="z", round=.25, mirror="x"),
             torus("w1", [.108, .0125, .175], .0118, .0028, St, axis="z", mirror="x"), torus("w2", [.108, .0125, .188], .0118, .0028, St, axis="z", mirror="x")]
    hooks = [bent("hook", [(.108, .011, .192), (.108, .008, .222), (.094, .006, .240), (.100, .006, .262), (.122, .006, .268), (.140, .006, .252), (.138, .006, .228)], .0055, St, f=.02, mirror="x")]
    return "Bungee cord: yellow cord with dark flecks in a coil, crimped ends with two steel hooks", [
        layer("Rubber", "rubber", coil+ends, rough=.7), layer("Rubber_flecks", "rubber", flecks), layer("Steel", "stainless_steel", crimp+hooks)], {}


run(__file__)
