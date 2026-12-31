"""Grow sheet 31, rows 5-6: fair rides, circus things, hedge, topiary and shed."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


def ry(p, a):
    """Point turned a degrees about y (as rotate=[0,a,0] does)."""
    return [p[0]*cs(a)+p[2]*sn(a), p[1], -p[0]*sn(a)+p[2]*cs(a)]
def yawed(n, shapes, a): return [grp(n, shapes, rotate=[0, a, 0])]
def wheel(n, x, y, z, R, t, c, spokes=10, hub=None):
    """Spoked wheel in the xy plane: felloe, hub, spokes."""
    h = hub or R*.17
    return grp(n, [ring("felloe", -t/2, t/2, R, R-t*1.5, c, rotate=[90, 0, 0]),
                   cyl("hub", [0, 0, 0], h, t*2.2, c, axis="z", round=.2),
                   *[rod(f"spoke{i}", [h*.6*cs(a), h*.6*sn(a), 0], [(R-t)*cs(a), (R-t)*sn(a), 0], t*.33, c) for i, a in enumerate(360*k/spokes for k in range(spokes))]], at=P(x, y, z))
def tyre(n, x, y, z, R, t, w, c):
    return ring(n, -w/2, w/2, R+t, R-t*.3, c, at=P(x, y, z), rotate=[90, 0, 0])


@piece("drop_tower")
def drop_tower():
    # 20 m high, boarding disc 12 m, ring of 12 seats that slides up the lattice tower
    W, D, G, O, K = "#b9915e", "#80603e", "#a5a29c", "#b8613a", "#4a4644"
    conc = [lathe("disc", [0, 0, 0], [[6.0, 0], [6.0, .45], [5.8, .6]], G), ring("edge", .58, .68, 5.3, 5.05, "#8c8984")]
    tower = [bx("plinth", -2, 2, .55, 1.3, -2, 2, D, round=.08), bx("step", -1.6, 1.6, 1.25, 2.0, -1.6, 1.6, W, round=.06),
             bx("post", .9, 1.3, 1.9, 18.2, .9, 1.3, W, mirror="xz"), bx("spine", -.45, .45, 1.9, 18.2, -.45, .45, D)]
    for k in range(7):
        y = 2.2+k*2.55
        for s, (a, b) in enumerate((((-1.1, 1.1), (1.1, 1.1)), ((1.1, 1.1), (1.1, -1.1)), ((1.1, -1.1), (-1.1, -1.1)), ((-1.1, -1.1), (-1.1, 1.1)))):
            tower += [rod(f"d{k}_{s}a", [a[0], y, a[1]], [b[0], y+2.55, b[1]], .11, D), rod(f"d{k}_{s}b", [b[0], y, b[1]], [a[0], y+2.55, a[1]], .11, D),
                      rod(f"h{k}_{s}", [a[0], y, a[1]], [b[0], y, b[1]], .14, W)]
    cap = [bx("neck", -1.7, 1.7, 18.0, 18.5, -1.7, 1.7, D, round=.06), bx("cap", -2.3, 2.3, 18.4, 20.0, -2.3, 2.3, "#d2b283", round=.14), bx("lid", -2.45, 2.45, 19.75, 20.1, -2.45, 2.45, W, round=.08)]
    halo = [torus("halo", [0, 10.9, 0], 5.2, .2, O), torus("halo_in", [0, 10.2, 0], 3.3, .15, O)]
    for i in range(8):
        a = i*45+22.5
        halo += [rod(f"s{i}", ry([0, 10.9, 5.2], a), ry([0, 10.2, 3.3], a), .11, O), rod(f"t{i}", ry([0, 10.2, 3.3], a), ry([0, 10.2, 1.1], a), .11, O)]
    car = [ring("collar", 3.9, 5.0, 2.3, 1.75, D), ring("collar2", 6.0, 6.5, 2.05, 1.75, D)]
    guides = [bx("guide", 1.25, 1.8, 4.1, 4.8, -.25, .25, K, mirror="x"), bx("guide2", -.25, .25, 4.1, 4.8, 1.25, 1.8, K, mirror="z")]
    seats, bars = [], []
    for i in range(12):
        a = i*30+15
        s = [bx("pan", -.55, .55, 3.4, 3.75, 3.3, 4.35, O, round=.14), bx("back", -.55, .55, 3.55, 5.55, 3.1, 3.5, O, round=.18),
             ball("headrest", [0, 5.55, 3.32], [.85, .8, .45], O, blend=.12), bx("side", .42, .62, 3.6, 4.3, 3.35, 4.1, O, round=.08, mirror="x")]
        seats.append(grp(f"seat{i}", s, rotate=[0, a, 0]))
        bars.append(grp(f"bar{i}", [bent("restraint", [(-.3, 5.3, 3.45), (-.3, 5.45, 3.95), (-.25, 3.85, 4.3), (.25, 3.85, 4.3), (.3, 5.45, 3.95), (.3, 5.3, 3.45)], .11, K, f=.2, seg=2),
                                    rod("arm", [0, 4.5, 2.05], [0, 4.5, 3.2], .16, K)], rotate=[0, a, 0]))
    posts = [rod(f"rest{i}", ry([0, .55, 4.1], i*90+15), ry([0, 3.5, 4.1], i*90+15), .13, "#8b8d90") for i in range(4)]
    return "Drop tower 20 m: square lattice tower on a round boarding disc, halo ring, ring of twelve empty seats that rides up", [
        layer("Concrete", "concrete", conc), layer("Steel", "steel", tower+cap+halo+posts, finish="painted", hollow=True),
        layer("Steel_ride", "steel", car+guides+bars, finish="painted", hollow=True), layer("Plastic_ride", "plastic", seats, hollow=True)], {
        "parts": {"gondola": part(["Steel_ride", "Plastic_ride"], "slide", [0, 4.4, 0], [0, 1, 0])}}


@piece("swinging_pirate_ship_ride")
def pirate_ride():
    # 12 m long ship swinging from two A frames, pivot 10 m up
    W, D, L_, G, R_ = "#a5693c", "#70462a", "#c99a5f", "#a9a59e", "#bdb8ac"
    sheer = lambda x: 17.2-math.sqrt(196-x*x)
    def side(x, y): return 1.75*math.sqrt(max(1-(x/6.3)**2-((y-3.6)/2.5)**2, .01))
    hull = [ball("body", [0, 3.6, 0], [12.6, 5.0, 3.5], W),
            cyl("sheer", [0, 17.2, 0], 14, 8, D, axis="z", mode="sub"),
            ball("hold", [0, 3.75, 0], [11.7, 4.3, 2.9], D, mode="sub"),
            bx("port", -.3, .3, 2.55, 3.05, -3, 3, "#3a281c", mode="sub", repeat=lin(7, 1, 1, 1.15, 0, 0))]
    xs = [-5.7, -4.2, -2.2, 0, 2.2, 4.2, 5.7]
    trim = []
    for s in (1, -1):
        trim.append(spl(f"rail{s}", [[x, sheer(x)-.02, s*(side(x, sheer(x))-.08), .17] for x in xs], L_))
        trim.append(spl(f"wale{s}", [[x, sheer(x)-1.1, s*(side(x, sheer(x)-1.1)), .14] for x in [-5.6, -4, -2, 0, 2, 4, 5.6]], D))
    for s in (1, -1):
        trim += [spl(f"prow{s}", [[s*5.2, 3.0, 0, .34], [s*6.2, 4.3, 0, .32], [s*6.55, 5.4, 0, .26], [s*6.0, 5.85, 0, .22], [s*5.65, 5.4, 0, .2]], L_),
                 ball(f"knob{s}", [s*5.7, 5.4, 0], .55, L_)]
    bench = []
    for x in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6):
        bench += [bx(f"seat{x}", x-.25, x+.25, 2.35, 2.55, -side(x, 2.6)+.1, side(x, 2.6)-.1, L_), bx(f"back{x}", x-.3, x-.16, 2.4, 3.15, -side(x, 2.9)+.12, side(x, 2.9)-.12, D, round=.05)]
    keel = [bx("keel", -3, 3, 1.02, 1.4, -.2, .2, D, round=.08)]
    cables = []
    for i, x in enumerate((-4.8, -2.4, 2.4, 4.8)):
        for s in (1, -1):
            cables.append(rod(f"c{i}{s}", [0, 10, s*1.3], [x, sheer(x), s*(side(x, sheer(x))-.1)], .08, R_))
    axle = [cyl("axle", [0, 10, 0], .24, 5.2, "#8a867e", axis="z")]
    frame = []
    for s in (1, -1):
        for e in (1, -1):
            frame.append(rod(f"leg{s}{e}", [e*.1, 10.1, s*2.3], [e*4.4, .45, s*2.8], .27, L_, round_=1))
        frame += [rod(f"tie{s}", [-.9, 8.3, s*2.4], [.9, 8.3, s*2.4], .16, W),
                  cyl(f"medal{s}", [0, 10.05, s*2.5], .75, .34, L_, axis="z", round=.3), ring(f"mring{s}", -.06, .06, .58, .42, D, at=[0, 10.05, s*2.68], rotate=[90, 0, 0]),
                  cyl(f"mhub{s}", [0, 10.05, s*2.7], .2, .16, D, axis="z")]
    base = [bx("runner", -5.6, 5.6, 0, .5, 2.2, 3.4, G, round=.06, mirror="z"), bx("cross", 4.4, 5.6, 0, .46, -2.4, 2.4, G, mirror="x")]
    return "Swinging pirate ship 12 m: curled prow and stern, rows of empty benches, hung on cables between two timber A frames", [
        layer("Wood", "lumber", frame, finish="varnished"), layer("Wood_ship", "lumber", hull+trim+bench+keel, finish="varnished", hollow=True),
        layer("Steel_ship", "steel", cables, hollow=True), layer("Steel", "steel", axle, finish="painted", hollow=True), layer("Concrete", "concrete", base)], {
        "parts": {"ship": part(["Wood_ship", "Steel_ship"], "hinge", [0, 10, 0], [0, 0, 1])}}


@piece("log_flume")
def log_flume():
    # log boat 3.2 m on a short dry flume trough 4.7 m
    W, D, E, K, C, S_ = "#b47c4c", "#734a2c", "#e6c794", "#35373b", "#9fb3b8", "#4d525a"
    log = [cyl("log", [0, .95, 0], .64, 3.0, W, axis="x", round=.12),
           bx("cockpit", -.98, .82, .9, 2, -.5, .5, D, mode="sub", round=.2, blend=.05),
           *[bx(f"g{a}", -1.6, 1.6, .95+.64*cs(a)-.025, .95+.64*cs(a)+.025, .64*sn(a)-.025, .64*sn(a)+.025, D, mode="sub") for a in (-125, -90, -58, 58, 90, 125, 180)],
           *[cyl(f"band{x}", [x, .95, 0], .665, .07, D, axis="x") for x in (-1.25,)]]
    log[-1] = grp("band", [cyl("o", [-1.22, .95, 0], .675, .1, D, axis="x"), cyl("i", [-1.22, .95, 0], .6, .2, D, axis="x", mode="sub")])
    A = 48; q_ = (1.12, 1.22)
    log.append(bx("slant", q_[0]+cs(A)*1.0-1.0, q_[0]+cs(A)*1.0+1.0, q_[1]+sn(A)*1.0-2, q_[1]+sn(A)*1.0+2, -1, 1, D, rotate=[0, 0, A], mode="sub"))
    nose = [grp("face", [cyl("c", [.3, .95, 0], .575, 2.6, E, axis="x"), box("slab", P(q_[0]-cs(A)*.01, q_[1]-sn(A)*.01, 0), [.07, 2.4, 1.6], E, rotate=[0, 0, A], mode="intersect")]),
            grp("year", [cyl("o", [.3, .95, 0], .34, 2.6, "#b8925f", axis="x"), cyl("i", [.3, .95, 0], .27, 3, "#b8925f", axis="x", mode="sub"),
                         box("slab", P(q_[0]+cs(A)*.02, q_[1]+sn(A)*.02, 0), [.05, 2.4, 1.6], "#b8925f", rotate=[0, 0, A], mode="intersect")])]
    tail = [cyl("tface", [-1.5, .95, 0], .46, .06, E, axis="x")]
    bumper = [bent("bumper", [(.8, .72, .66), (1.55, .7, .55), (1.68, .7, 0), (1.55, .7, -.55), (.8, .72, -.66)], .11, K, f=.3),
              *[cyl(f"wheel{x}{z}", [x, .3, z*.5], .19, .16, K, axis="z", round=.3) for x in (-.9, .9) for z in (1, -1)],
              bx("chassis", -1.2, 1.2, .3, .5, -.46, .46, K, round=.05)]
    seats = []
    for x in (-.72, .12):
        seats += [bx(f"back{x}", x, x+.24, .9, 1.68, -.42, .42, S_, round=.12), bx(f"pan{x}", x+.1, x+.55, .82, 1.04, -.42, .42, S_, round=.08)]
    trough = [bx("floor", -2.35, 2.35, 0, .12, -.95, .95, C), bx("wall", -2.35, 2.35, 0, .3, .83, .97, C, round=.03, mirror="z"),
              bx("lip", -2.35, 2.35, .26, .35, .8, 1.02, "#c4d2d4", round=.02, mirror="z"),
              bx("rib", -.09, .09, 0, .28, .92, 1.05, "#7e9298", mirror="z", repeat=lin(4, 1, 1, 1.4, 0, 0))]
    return "Log flume: hollow log boat with two seats and rubber bumper, resting in a short dry chute", [
        layer("Wood", "log", log+nose+tail, hollow=True), layer("Rubber", "rubber", bumper), layer("Plastic", "plastic", seats, hollow=True),
        layer("Concrete", "concrete", trough, hollow=True, finish="painted")], {
        "sockets": {"water_front": {"for": "water", "at": [2.0, .2, 0], "size": 1.6}, "water_back": {"for": "water", "at": [-2.0, .2, 0], "size": 1.6}}}


@piece("ferris_wheel_cabin")
def ferris_cabin():
    # gondola 2.4 m wide, 2.45 m body, hung from the wheel's axle tube at 3.1 m
    C, D, G, S_, B = "#cbbd9f", "#8d806a", "#5f7480", "#8c8f93", "#8a4a38"
    def barrel(n, d, c, **k):
        return grp(n, [bx("b", -1.18+d, 1.18-d, .12+d, 2.5-d, -1.08+d, 1.08-d, c, round=.3), ball("e", [0, 1.36, 0], [2.6-2*d, 3.25-2*d, 2.46-2*d], c, mode="intersect", blend=.04)], **k)
    def windows():
        return [bx("wf", -.72-.19, -.72+.19, .85, 2.15, -2, 2, D, mode="sub", round=.08, repeat=None), bx("wf2", -.45+.0, -.06, .5, 2.15, -2, 2, D, mode="sub", round=.08),
                bx("wf3", .06, .45, .5, 2.15, -2, 2, D, mode="sub", round=.08), bx("wf4", .53, .91, .85, 2.15, -2, 2, D, mode="sub", round=.08),
                bx("side", -2, 2, .95, 2.12, .08, .72, D, mode="sub", round=.08, mirror="z")]
    door_box = lambda n, g, **k: bx(n, -.5-g, .5+g, .36-g, 2.24+g, 0, 2, D, **k)
    shell_ = [barrel("out", 0, C), barrel("in", .09, D, mode="sub"), *windows(), door_box("doorway", .012, mode="sub")]
    body = [grp("shellg", shell_)]
    for y in (.62, 2.3):
        body.append(grp(f"belt{y}", [barrel("o", -.03, D), barrel("i", .05, D, mode="sub"), bx("cut", -2, 2, y-.05, y+.05, -2, 2, D, mode="intersect"), door_box("dw", .012, mode="sub")]))
    glass = [grp("glassg", [barrel("o", .035, G), barrel("i", .07, G, mode="sub"), door_box("dw", .012, mode="sub")])]
    door = [grp("door", [barrel("o", -.012, C), barrel("i", .085, D, mode="sub"), door_box("keep", -.008, mode="intersect"), *windows()[1:3], bx("split", -.008, .008, 0, 3, 0, 2, D, mode="sub")]),
            bx("handle", -.14, -.09, 1.1, 1.45, 1.06, 1.16, D, round=.02)]
    dglass = [grp("dg", [barrel("o", .03, G), barrel("i", .065, G, mode="sub"), door_box("keep", -.008, mode="intersect")])]
    seats = [bx("floor", -.6, .6, .3, .42, -.56, .56, B), bx("bench", .4, .72, .38, .82, -.56, .56, B, round=.08, mirror="x"), bx("backrest", .68, .86, .7, 1.3, -.56, .56, B, round=.06, mirror="x")]
    hang = [bx("roofplate", -.75, .75, 2.4, 2.6, -.6, .6, C, round=.08), bx("box", -.5, .5, 2.55, 2.74, -.4, .4, S_, round=.05),
            rod("arm", [-.28, 2.7, 0], [0, 3.14, 0], .07, S_, mirror="x"), rod("mast", [0, 2.7, 0], [0, 3.14, 0], .08, S_),
            cyl("axle", [0, 3.16, 0], .065, 3.0, S_, axis="x"), cyl("clamp", [0, 3.16, 0], .13, .62, S_, axis="x", round=.2), cyl("end", [1.5, 3.16, 0], .11, .1, D, axis="x", mirror="x")]
    return "Ferris wheel cabin: barrel shaped closed gondola with tall windows, sliding door, benches inside, hung from an axle tube", [
        layer("Aluminium", "aluminium", body, finish="painted", hollow=True), layer("Clear_glass", "clear_glass", glass),
        layer("Aluminium_door", "aluminium", door, finish="painted", hollow=True), layer("Clear_glass_door", "clear_glass", dglass),
        layer("Plastic", "plastic", seats, hollow=True), layer("Steel", "steel", hang, hollow=True)], {
        "parts": {"door": part(["Aluminium_door", "Clear_glass_door"], "slide", [0, 1.3, 1.2], [1, 0, 0])}}


@piece("carnival_game_stand")
def game_stand():
    # booth 3 m wide, 1.5 m deep, 2.8 m high; counter 1 m, striped awning, a few prizes
    W, D, L_, CR, TN, RD, GR = "#9a6a42", "#6e4a2e", "#b8875a", "#f0e3c6", "#b98560", "#b94a3d", "#6f8f58"
    groove = lambda y0, y1, z: bx("g", -.02+0, .02, y0, y1, z-.02, z+.02, D, mode="sub", repeat=lin(12, 1, 1, .24, 0, 0))
    wood = [grp("back", [bx("b", -1.45, 1.45, 0, 2.35, -.75, -.66, W), groove(.05, 2.3, -.655)]),
            bx("side", 1.36, 1.47, 0, 2.3, -.75, .2, W, mirror="x"), bx("post", 1.34, 1.5, 0, 2.3, .55, .72, D, mirror="x"),
            bx("top_beam", -1.5, 1.5, 2.2, 2.34, .56, .7, D), bx("tie", 1.38, 1.46, 2.2, 2.32, -.7, .65, D, mirror="x"),
            bx("front", -1.42, 1.42, 0, .98, .5, .62, L_), bx("counter", -1.52, 1.52, .96, 1.06, .34, .86, "#c59565", round=.02),
            bx("cheek", 1.36, 1.47, 0, .98, .1, .6, W, mirror="x"), bx("shelf", -1.4, 1.4, 1.62, 1.68, -.7, -.45, D)]
    wood += [grp("backside", [bx("b", -1.47, 1.47, 0, 2.35, -.79, -.73, W), bx("g", -.012, .012, -.1, 2.5, -.82, -.77, D, mode="sub", repeat=lin(12, 1, 1, .24, 0, 0))]),
             *[grp(f"sideout{s}", [bx("b", *sorted((s*1.45, s*1.5)), 0, 2.3, -.75, .2, W), bx("g", *sorted((s*1.48, s*1.54)), -.1, 2.5, -.287, -.263, D, mode="sub", repeat=lin(1, 1, 4, 0, 0, .23))]) for s in (1, -1)]]
    stripes_f = [bx(f"fs{i}", -1.43+i*.26, -1.43+i*.26+.26, .06, .9, .61, .645, CR) for i in range(1, 11, 2)]
    roof_c, roof_t, val_c, val_t = [], [], [], []
    n, w = 11, 3.2/11
    for i in range(n):
        x = -1.6+w*(i+.5)
        (roof_c if i % 2 == 0 else roof_t).append(grp(f"r{i}", [bx("p", x-w/2-.001, x+w/2+.001, -.03, .03, -.82, .82, CR if i % 2 == 0 else TN)], at=[0, 2.56, .14], rotate=[18, 0, 0]))
        (val_c if i % 2 == 0 else val_t).append(grp(f"v{i}", [bx("flap", x-w/2, x+w/2, 2.17, 2.33, .895, .945, CR if i % 2 == 0 else TN),
                                                          cyl("scallop", [x, 2.18, .92], w/2, .05, CR if i % 2 == 0 else TN, axis="z")]))
    prizes_r = [ball("ball1", [-1.0, 1.145, .6], .18, RD), ball("ball2", [-.8, 1.145, .62], .18, RD), ball("ball3", [-.9, 1.29, .6], .18, "#d6a23c")]
    prizes_t = [cyl(f"can{i}", [x, y, .6], .085, .17, "#8fa7a0", round=.12) for i, (x, y) in enumerate(((.82, 1.14), (1.01, 1.14), (.915, 1.305)))]
    prizes_t += [cyl(f"lid{i}", [x, y+.08, .6], .09, .025, "#c9c9c4") for i, (x, y) in enumerate(((.82, 1.14), (1.01, 1.14), (.915, 1.305)))]
    toys = [grp(f"duck{i}", [ball("body", [x, 1.79, -.57], [.3, .22, .22], c), ball("head", [x+.09, 1.93, -.57], .15, c, blend=.03), ball("beak", [x+.18, 1.92, -.57], [.1, .05, .09], "#d9822f")]) for i, (x, c) in enumerate(((-.8, "#e8c24a"), (0, "#e8c24a"), (.8, "#e8c24a")))]
    return "Carnival game stand 3 m: timber booth, scalloped striped awning, striped counter with balls and tins, toy ducks on a shelf", [
        layer("Wood", "lumber", wood, hollow=True), layer("Canvas", "canvas", stripes_f+roof_c+val_c), layer("Canvas_stripe", "canvas", roof_t+val_t),
        layer("Rubber", "rubber", prizes_r, hollow=True), layer("Tin", "tin", prizes_t, hollow=True, finish="painted"), layer("Plastic", "plastic", toys, hollow=True)]


@piece("high_striker")
def high_striker():
    # 3.2 m: red board with scale, gold bell on top, striker weight on a rail, lever pad and mallet
    R, Y, G, D, S_, W = "#b8362f", "#e6b93c", "#d3a84a", "#7c2723", "#b9bcc0", "#a8713f"
    board = [bx("base", -.75, .75, 0, .13, -.45, .65, R, round=.03), bx("lip", -.7, .7, .1, .17, -.4, .6, D, round=.02),
             bx("post", -.25, .25, .1, 3.0, -.2, -.02, R, round=.025), cyl("top", [0, 3.0, -.11], .29, .18, R, axis="z", round=.1),
             bx("foot", -.33, .33, .1, .45, -.28, .02, D, round=.04), rod("brace", [0, 1.0, -.15], [0, .12, -.42], .04, D),
             bx("crank_post", -.62, -.52, .1, 1.0, -.08, .04, R, round=.02), rod("crank_brace", [-.57, .8, -.02], [-.2, 1.0, -.08], .03, R)]
    scale = [bx("mark", .075, .19, .66, .8, -.03, .015, Y, round=.012, mirror="x", repeat=lin(1, 9, 1, 0, .22, 0)) if False else bx(f"mark{i}", .075, .19, .6+i*.22, .75+i*.22, -.03, .015, Y, round=.012, mirror="x") for i in range(9)]
    rail = [rod("rail", [.04, .3, .05], [.04, 2.7, .05], .018, S_, mirror="x"), bx("stop_low", -.09, .09, .28, .34, -.05, .08, S_), bx("stop_high", -.09, .09, 2.66, 2.72, -.05, .08, S_),
            cyl("crank", [-.57, 1.0, .06], .07, .08, S_, axis="z"), rod("handle", [-.57, 1.0, .09], [-.72, .82, .09], .022, S_), ball("knob", [-.72, .82, .09], .08, S_)]
    puck = [bx("weight", -.11, .11, .62, .76, .0, .11, "#4c4f55", round=.04)]
    bell = [cyl("plate", [0, 3.0, 0], .22, .06, G, axis="z", round=.3), ball("dome", [0, 3.0, .02], [.34, .34, .2], G), ball("boss", [0, 3.0, .12], .09, G)]
    pad = [cyl("drum", [0, .33, .28], .2, .34, R, round=.1), cyl("band", [0, .3, .28], .212, .2, "#c8c4ba"), cyl("cap", [0, .5, .28], .17, .07, D, round=.4)]
    mallet = [rod("haft", [.52, .3, .25], [.27, 1.55, -.02], .032, W, round_=1), grp("head", [cyl("h", [0, 0, 0], .135, .38, "#6d5a48", axis="x", round=.15), cyl("hoop", [.12, 0, 0], .143, .05, "#55565a", axis="x", mirror="x")], at=[.51, .26, .27], rotate=[0, -25, 0])]
    return "High striker 3.2 m: red board with yellow scale, brass bell, sliding weight on two rods, strike pad and leaning mallet", [
        layer("Wood", "lumber", board+scale+pad, finish="painted", hollow=True), layer("Steel", "steel", rail), layer("Iron_weight", "iron", puck),
        layer("Brass", "brass", bell, hollow=True), layer("Wood_mallet", "oak", mallet)], {
        "parts": {"weight": part(["Iron_weight"], "slide", [0, .69, .05], [0, 1, 0]), "mallet": part(["Wood_mallet"], "loose")}}


@piece("cotton_candy_machine")
def cotton_candy():
    # cart 1.25 m wide, 1.65 m to the top of the dome; two spoked wheels, two legs
    W, D, S_, P_, G, K = "#c8a888", "#8d6a4c", "#c3c6c9", "#d98a9c", "#dce8ec", "#55514d"
    cab = [bx("cab", -.3, .3, .46, .98, -.25, .25, W, round=.02), bx("panel", -.22, .22, .55, .89, .245, .262, D, round=.008), bx("plate", -.19, .19, .58, .86, .25, .274, "#e6d6bb", round=.008),
           grp("star", [ball("c", [0, .72, .275], [.09, .09, .02], P_), *[rod(f"p{i}", [0, .72, .274], [.1*sn(a), .72+.1*cs(a), .274], .018, P_, round_=1) for i, a in enumerate(range(0, 360, 72))]]),
           bx("leg", .22, .29, 0, .5, .17, .24, W, mirror="z"), bx("stretch", .23, .28, .14, .19, -.2, .2, D),
           rod("axle", [-.2, .32, -.34], [-.2, .32, .34], .022, D), bx("bearer", -.24, -.16, .29, .5, -.22, .22, D)]
    wheels = [wheel(f"w{z}", -.2, .32, z*.31, .3, .045, "#b7a48c") for z in (1, -1)]
    tyres = [tyre(f"t{z}", -.2, .32, z*.31, .305, .015, .05, K) for z in (1, -1)]
    steel = [bx("deck", -.34, .34, .96, 1.0, -.29, .29, S_, round=.008), bx("tray", .3, .65, .965, 1.0, -.2, .2, S_, mirror="x", round=.008),
             bx("tray_lip", .625, .65, .96, 1.035, -.2, .2, S_, mirror="x", round=.006), rod("strut", [.55, .97, 0], [.28, .78, 0], .016, S_, mirror="x"),
             shell("tub", [[.3, .99], [.355, 1.02], [.37, 1.22]], .022, S_, floor=.03), torus("lip", [0, 1.22, 0], .366, .019, S_),
             cyl("spindle", [0, 1.06, 0], .04, .1, S_), cyl("head", [0, 1.12, 0], .11, .07, K, round=.3)]
    pink = [ring("liner", 1.03, 1.07, .34, .14, P_)]
    dome = [shell("dome", [[.36, 1.225], [.35, 1.36], [.3, 1.48], [.2, 1.56], [.08, 1.6], [.01, 1.608]], .012, G, floor=-1), ball("knob", [0, 1.625, 0], .06, G)]
    return "Cotton candy machine: wooden cart on two spoked wheels, side trays, steel pan with spinner head under a clear dome, empty", [
        layer("Wood", "lumber", cab, finish="painted", hollow=True), layer("Wood_wheel_1", "lumber", [wheels[0]]), layer("Wood_wheel_2", "lumber", [wheels[1]]),
        layer("Rubber_wheel_1", "rubber", [tyres[0]]), layer("Rubber_wheel_2", "rubber", [tyres[1]]),
        layer("Steel", "stainless_steel", steel, hollow=True), layer("Plastic", "plastic", pink), layer("Clear_glass_lid", "clear_glass", dome)], {
        "parts": {"wheel_1": part(["Wood_wheel_1", "Rubber_wheel_1"], "spin", [-.2, .32, .31], [0, 0, 1]), "wheel_2": part(["Wood_wheel_2", "Rubber_wheel_2"], "spin", [-.2, .32, -.31], [0, 0, 1]),
                  "lid": part(["Clear_glass_lid"], "loose")}}


@piece("popcorn_stand")
def popcorn_stand():
    # cart 1.1 m wide, 1.95 m high: red cabinet, glass case with popcorn, striped hood, gold wheels
    R, D, Y, S_, G, C, CR, K = "#bd362e", "#8a2a25", "#d9ab45", "#b4b7ba", "#cfe0e6", "#f2e3ae", "#f1e6cc", "#3f3a36"
    cab = [bx("cab", -.34, .34, .56, 1.06, -.26, .26, R, round=.015), bx("deck", -.37, .37, 1.04, 1.09, -.29, .29, D, round=.01),
           bx("leg", .26, .32, .03, .6, .17, .23, R, mirror="z"), bx("stretch", .27, .31, .2, .24, -.2, .2, D),
           bx("bearer", -.25, -.17, .34, .6, -.22, .22, D),
           bx("roof", -.37, .37, 1.68, 1.82, -.29, .29, R, round=.012), bx("cap", -.31, .31, 1.8, 1.92, -.23, .23, R, round=.05)]
    gold = [grp("frame", [bx("o", -.26, .26, .65, .97, .255, .272, Y, round=.01), bx("i", -.235, .235, .675, .945, .2, .3, Y, mode="sub", round=.01)]),
            *[ball(f"c{x}{y}", [x, y, .262], [.07, .07, .025], Y) for x in (-.235, .235) for y in (.675, .945)],
            rod("axle", [-.2, .36, -.35], [-.2, .36, .35], .018, Y),
            *[rod(f"h{z}", [.32, .99, z], [.52, .99, z], .018, Y) for z in (-.18, .18)], rod("grip", [.52, .99, -.2], [.52, .99, .2], .025, Y, round_=1),
            bx("shelf", -.55, -.33, 1.0, 1.04, -.22, .22, Y, round=.008), rod("shelf_brace", [-.5, 1.01, 0], [-.33, .86, 0], .015, Y)]
    wheels = [wheel(f"w{z}", -.2, .36, z*.32, .34, .04, Y, spokes=12) for z in (1, -1)]
    tyres = [tyre(f"t{z}", -.2, .36, z*.32, .345, .015, .046, K) for z in (1, -1)]
    feet = [cyl(f"foot{z}", [.29, .025, z], .035, .05, K) for z in (-.2, .2)]
    case = [bx("post", .29, .33, 1.07, 1.7, .22, .26, S_, mirror="xz"), bx("sill", -.33, .33, 1.08, 1.12, .22, .26, S_, mirror="z"), bx("sill_s", .29, .33, 1.08, 1.12, -.25, .25, S_, mirror="x"),
            rod("hanger", [0, 1.7, -.02], [0, 1.54, -.02], .016, S_), lathe("kettle", [0, 1.46, -.02], [[.06, -.07], [.095, -.03], [.1, .08]], S_), torus("krim", [0, 1.54, -.02], .1, .013, S_)]
    glass = [bx("back", -.31, .31, 1.09, 1.69, -.245, -.23, G)]
    import random
    q = random.Random(7)
    kern = [ball(f"k{i}_{j}", [-.23+i*.077+q.uniform(-.02, .02), 1.17+.06*sn(20+i*23)+q.uniform(-.012, .018), -.16+j*.08+q.uniform(-.02, .02)], q.uniform(.075, .095), C if (i+j) % 3 else "#f7ecc4", blend=.006) for i in range(7) for j in range(5)]
    heap = [grp("heap", [bx("bed", -.27, .27, 1.09, 1.18, -.2, .2, C, round=.03), *kern])]
    hood = [bx(f"s{i}", -.33+i*.11, -.33+i*.11+.055, 1.7, 1.8, .285, .302, CR, round=.006) for i in range(6)]
    hood += [bx(f"e{i}", .365, .382, 1.7, 1.8, -.22+i*.11, -.165+i*.11, CR, round=.006) for i in range(4)]
    hood += [ball("finial", [0, 1.93, 0], .08, CR)]
    return "Popcorn stand: red street cart on gold spoked wheels, glass case with hanging kettle and a heap of popcorn, striped hood", [
        layer("Wood", "lumber", cab, finish="painted", hollow=True), layer("Brass", "brass", gold, hollow=True),
        layer("Brass_wheel_1", "brass", [wheels[0]]), layer("Brass_wheel_2", "brass", [wheels[1]]), layer("Rubber_wheel_1", "rubber", [tyres[0]]), layer("Rubber_wheel_2", "rubber", [tyres[1]]),
        layer("Rubber", "rubber", feet), layer("Steel", "stainless_steel", case, hollow=True), layer("Clear_glass", "clear_glass", glass), layer("Vegetable", "vegetable", heap, hollow=True),
        layer("Plastic", "plastic", hood)], {
        "parts": {"wheel_1": part(["Brass_wheel_1", "Rubber_wheel_1"], "spin", [-.2, .36, .32], [0, 0, 1]), "wheel_2": part(["Brass_wheel_2", "Rubber_wheel_2"], "spin", [-.2, .36, -.32], [0, 0, 1])}}


@piece("circus_cannon")
def circus_cannon():
    # show cannon 3.2 m, barrel 2.7 m raised 28 degrees on two big wooden wheels, unlit
    R, Y, S_, K, W, D = "#b23a32", "#e3b84a", "#8f9296", "#2f2d2c", "#9a6a44", "#6d4a31"
    yaw = -18
    piv = (-.05, 1.28)
    def barrel(n, kids): return grp(n, kids, at=[piv[0], piv[1], 0], rotate=[0, 0, -62])
    body = barrel("b", [lathe("tube", [0, 0, 0], [[.33, -.45], [.37, .2], [.45, 1.6]], R), cyl("bore", [0, 1.2, 0], .34, 1.4, K, mode="sub", round=0)])
    def cone_r(y): return .37+(y-.2)*.08/1.4
    teeth = []
    for i in range(8):
        a = i*45
        teeth.append(grp(f"z{i}", [poly("tri", [(-.17, 0), (.17, 0), (0, .95)], 0, .8, Y)], at=[0, 0, 0], rotate=[0, a, 0]))
    sleeve = barrel("y", [lathe("s", [0, 0, 0], [[cone_r(.12)+.015, .12], [cone_r(1.45)+.015, 1.45]], Y), cyl("in", [0, .8, 0], .34, 2.5, K, mode="sub", round=0),
                          *[grp(f"cut{i}", [poly("tri", [(-.19, 1.5), (0, .3), (.19, 1.5)], 0, .7, R)], rotate=[0, i*60, 0], mode="sub") for i in range(6)]])
    breech = barrel("g", [lathe("breech", [0, 0, 0], [[.12, -1.02], [.3, -.95], [.36, -.8], [.37, -.45], [.38, .12]], S_), torus("band1", [0, -.45, 0], .355, .045, S_), torus("band2", [0, .1, 0], .375, .045, S_),
                          ring("muzzle", 1.52, 1.69, .52, .34, S_, round=.3), ring("band3", 1.37, 1.44, .475, .4, S_), ball("cascabel", [0, -1.08, 0], .24, S_)])
    br = (piv[0]-.62*sn(62), piv[1]-.62*cs(62))
    fuse = [spl("fuse", [[br[0]-.1, br[1]+.3, 0, .03], [br[0]-.15, br[1]+.52, 0, .028], [br[0]-.32, br[1]+.58, .02, .028], [br[0]-.4, br[1]+.45, .04, .028]], "#d8c49a")]
    carriage = [grp("cheek", [rod("trail", [-1.75, .14, .3], [-.05, .92, .34], .11, W, round_=1), bx("block", -.4, .3, .7, 1.2, .29, .44, W, round=.06)], mirror="z"),
                bx("shoe", -1.95, -1.55, 0, .22, -.42, .42, D, round=.05), rod("axle", [0, .7, -.78], [0, .7, .78], .09, D),
                bx("transom", -.95, -.75, .4, .62, -.34, .34, D, round=.03), cyl("trunnion", [piv[0], 1.12, 0], .09, .9, D, axis="z")]
    wl = [wheel(f"w{z}", 0, .7, z*.62, .66, .09, W, spokes=12) for z in (1, -1)]
    tl = [tyre(f"t{z}", 0, .7, z*.62, .675, .028, .11, S_) for z in (1, -1)]
    Y_ = lambda n, sh: yawed(n, sh, yaw)
    return "Circus cannon: fat red barrel with yellow pointed stripes and a wide mouth, curled unlit fuse, wooden carriage on two spoked wheels", [
        layer("Steel_barrel", "steel", Y_("a", [body]), finish="painted", hollow=True), layer("Steel_stripe", "steel", Y_("b", [sleeve]), finish="painted", hollow=True),
        layer("Iron", "iron", Y_("c", [breech]), hollow=True), layer("Rope", "rope", Y_("d", fuse)), layer("Wood", "oak", Y_("e", carriage)),
        layer("Wood_wheel_1", "oak", Y_("f", [wl[0]])), layer("Wood_wheel_2", "oak", Y_("g", [wl[1]])), layer("Iron_wheel_1", "iron", Y_("h", [tl[0]])), layer("Iron_wheel_2", "iron", Y_("i", [tl[1]]))], {
        "parts": {"wheel_1": part(["Wood_wheel_1", "Iron_wheel_1"], "spin", ry([0, .7, .62], yaw), ry([0, 0, 1], yaw)), "wheel_2": part(["Wood_wheel_2", "Iron_wheel_2"], "spin", ry([0, .7, -.62], yaw), ry([0, 0, 1], yaw))}}


@piece("trapeze")
def trapeze():
    # flying trapeze on its own frame: 5 m high, 3 m wide, bar at 1.7 m
    S_, R, W, RP, K = "#9aa0a8", "#b23a32", "#d8b98a", "#cdb488", "#4b4d52"
    frame = [rod("beam", [-1.7, 5, 0], [1.7, 5, 0], .09, R, round_=1)]
    frame += [rod("leg", [1.6, 5, 0], [1.75, .1, 1.3], .07, S_, mirror="xz"), rod("tie", [1.69, 2.0, .8], [1.69, 2.0, -.8], .045, S_, mirror="x"),
              cyl("foot", [1.75, .06, 1.3], .16, .12, K, mirror="xz", round=.3), rod("gusset", [1.62, 4.4, 0], [1.05, 5, 0], .045, S_, mirror="x"),
              cyl("eye", [.5, 4.9, 0], .09, .12, K, axis="x", mirror="x")]
    ropes = [rod("rope", [.5, 4.95, 0], [.5, 2.1, 0], .032, RP, mirror="x"), rod("yf", [.5, 2.15, 0], [.57, 1.7, 0], .028, RP, mirror="x"), rod("yb", [.5, 2.15, 0], [.43, 1.7, 0], .028, RP, mirror="x"),
             cyl("whip", [.5, 2.2, 0], .055, .24, "#b39a70", mirror="x", round=.3), torus("w1", [.5, 2.25, 0], .045, .018, RP, mirror="x"),
             cyl("lash", [.5, 1.7, 0], .065, .16, "#b39a70", axis="x", mirror="x", round=.2)]
    bar = [cyl("bar", [0, 1.7, 0], .048, 1.3, W, axis="x", round=.3)]
    return "Trapeze: two ropes and a wooden bar hanging from a tall steel frame with splayed legs", [
        layer("Steel", "steel", frame, finish="painted", hollow=True), layer("Rope_swing", "rope", ropes), layer("Wood_swing", "lumber", bar)], {
        "parts": {"swing": part(["Rope_swing", "Wood_swing"], "hinge", [0, 4.95, 0], [1, 0, 0])}}


@piece("tightrope")
def tightrope():
    # two 3 m platforms 8 m apart, rope to walk on and a hand rope above
    S_, W, RP, K = "#9398a0", "#b98a5c", "#b9926a", "#55575c"
    steel, wood = [], []
    for e in (1, -1):
        x = e*4.3
        for sx in (1, -1):
            for sz in (1, -1):
                steel += [rod(f"leg{e}{sx}{sz}", [x+sx*.75, .05, sz*.75], [x+sx*.55, 3.0, sz*.55], .065, S_), cyl(f"pad{e}{sx}{sz}", [x+sx*.75, .04, sz*.75], .12, .08, K),
                          rod(f"post{e}{sx}{sz}", [x+sx*.57, 3.0, sz*.57], [x+sx*.57, 4.2, sz*.57], .055, S_)]
        for y, h in ((.9, .69), (2.0, .62)):
            steel += [rod(f"bx{e}{y}{s}", [x-h, y, s*h], [x+h, y, s*h], .045, S_) for s in (1, -1)]
            steel += [rod(f"bz{e}{y}{s}", [x+s*h, y, -h], [x+s*h, y, h], .045, S_) for s in (1, -1)]
        # rails on the back and the outer side, open to the rope and to the ladder
        steel += [rod(f"top_b{e}", [x-.57, 4.15, -.57], [x+.57, 4.15, -.57], .055, S_), rod(f"top_o{e}", [x+e*.57, 4.15, -.57], [x+e*.57, 4.15, .57], .055, S_),
                  rod(f"top_f{e}", [x-.57, 4.15, .57], [x+.57, 4.15, .57], .055, S_), rod(f"top_i{e}", [x-e*.57, 4.15, -.57], [x-e*.57, 4.15, .57], .055, S_)]
        steel += [rod(f"bal{e}{i}", [x-.29+i*.29, 3.05, -.57], [x-.29+i*.29, 4.15, -.57], .04, S_) for i in range(3)]
        steel += [rod(f"balo{e}{i}", [x+e*.57, 3.05, -.29+i*.29], [x+e*.57, 4.15, -.29+i*.29], .04, S_) for i in range(3)]
        steel += [rod(f"lad{e}{s}", [x+s*.28, .05, 1.15], [x+s*.28, 3.15, .62], .05, S_) for s in (1, -1)]
        steel += [rod(f"rung{e}{i}", [x-.28, .35+i*.4, 1.15-(.3+i*.4)/3.1*.53], [x+.28, .35+i*.4, 1.15-(.3+i*.4)/3.1*.53], .035, S_) for i in range(7)]
        wood.append(bx(f"deck{e}", x-.68, x+.68, 2.98, 3.14, -.68, .68, W, round=.02))
    ropes = [bent("walk", [(-3.7, 3.08, 0), (0, 2.95, 0), (3.7, 3.08, 0)], .055, RP, f=2.5, seg=5), bent("hand", [(-3.73, 4.15, -.0), (0, 3.98, 0), (3.73, 4.15, 0)], .045, RP, f=2.5, seg=5)]
    return "Tightrope: two steel towers with ladders and railed wooden platforms, a walking rope and a hand rope stretched between", [
        layer("Steel", "steel", steel, finish="painted", hollow=True), layer("Wood", "lumber", wood), layer("Rope", "rope", ropes)]


@piece("circus_ring")
def circus_ring():
    # ring 13 m across, curb 0.75 m high and 0.5 m wide, sawdust floor
    R, C, D, SD = "#b8382f", "#e8cd92", "#8c2b25", "#d8b47a"
    red = [ring("wall", 0, .66, 6.45, 6.02, R), ring("cap", .64, .8, 6.56, 5.94, "#c44238", round=.06), ring("foot", 0, .1, 6.52, 6.0, D)]
    cream = []
    for i in range(10):
        a = i*36+18
        for r, n in ((6.45, "o"), (6.02, "i")):
            cream.append(grp(f"p{i}{n}", [bx("p", -.62, .62, .12, .62, r-.09, r+.09, C, round=.03)], rotate=[0, a, 0]))
        cream.append(grp(f"c{i}", [bx("c", -.5, .5, .76, .83, 5.99, 6.51, C, round=.02)], rotate=[0, a, 0]))
        red.append(grp(f"j{i}", [bx("j", -.05, .05, .05, .66, 6.42, 6.5, D)], rotate=[0, i*36, 0]))
    floor = [cyl("floor", [0, .08, 0], 6.05, .16, SD, round=0),
             *[ball(f"patch{i}", [x, .15, z], [d, .06, d*.7], "#dcb983") for i, (x, z, d) in enumerate(((-2.5, 1.5, 2.4), (1.8, -2.2, 2.0), (2.7, 1.9, 1.6), (-.8, -.5, 1.8)))]]
    return "Circus ring 13 m: red curb with cream panels and a wide top, sawdust floor", [
        layer("Wood", "lumber", red, finish="painted", hollow=True), layer("Wood_panel", "lumber", cream, finish="painted", hollow=True), layer("Sand", "sand", floor, hollow=True)]


@piece("animal_cage_wagon")
def cage_wagon():
    # circus wagon 3.2 m long, 1.6 m deep, 3 m high; barred sides, carved crest, four spoked wheels
    R, W, L_, S_, K, G = "#a83b32", "#a45a38", "#c98a55", "#9da1a6", "#54565a", "#d7a94c"
    body = [bx("floor", -1.6, 1.6, .82, 1.06, -.8, .8, W, round=.02), bx("moulding", -1.68, 1.68, 1.02, 1.12, -.88, .88, L_, round=.03),
            bx("skirt", -1.55, 1.55, .74, .86, -.76, .76, R, round=.02), bx("post", 1.46, 1.6, 1.08, 2.45, .66, .8, W, mirror="xz", round=.02),
            bx("head", -1.62, 1.62, 2.3, 2.52, -.82, .82, W, round=.02), bx("roof", -1.72, 1.72, 2.5, 2.62, -.92, .92, L_, round=.04),
            bx("bed", -1.5, 1.5, 1.1, 1.14, -.72, .72, "#7d4a30")]
    body += [bx(f"valance{s}", -1.5, 1.5, 2.16, 2.34, s*.72-.03, s*.72+.03, L_) for s in (1, -1)]
    crest, gold = [], []
    for s in (1, -1):
        z = s*.84
        crest += [grp(f"arch{s}", [cyl("d", [0, 2.45, z], .62, .08, R, axis="z"), bx("keep", -.7, .7, 2.58, 3.3, z-.1, z+.1, R, mode="intersect")]),
                  *[grp(f"side_arch{s}{e}", [cyl("d", [e*1.2, 2.5, z], .34, .08, R, axis="z"), bx("keep", -1.7, 1.7, 2.58, 3.3, z-.1, z+.1, R, mode="intersect")]) for e in (1, -1)]]
        gold += [torus("frame", [0, 2.45, z], .62, .05, G, axis="z") if False else spl(f"arc{s}", [[-.68, 2.62, z, .065], [-.4, 2.92, z, .06], [0, 3.09, z, .07], [.4, 2.92, z, .06], [.68, 2.62, z, .065]], G),
                 ball(f"top{s}", [0, 3.12, z], .2, G), ball(f"rose{s}", [0, 2.8, z+s*.04], [.26, .26, .1], G)]
        for e in (1, -1):
            gold += [torus(f"curl{s}{e}", [e*.82, 2.72, z], .12, .045, G, axis="z"), torus(f"curl2{s}{e}", [e*1.55, 2.72, z], .11, .045, G, axis="z"),
                     ball(f"tip{s}{e}", [e*1.22, 2.8, z], .14, G), spl(f"swag{s}{e}", [[e*1.5, 1.0, s*.88, .04], [e*1.1, .9, s*.89, .05], [e*.7, 1.0, s*.89, .035]], G),
                     torus(f"corner{s}{e}", [e*1.36, 2.18, s*.77], .12, .035, G, axis="z")]
        gold += [spl(f"end{s}", [[s*1.64, 2.6, -.8, .055], [s*1.64, 2.8, -.4, .05], [s*1.64, 2.92, 0, .065], [s*1.64, 2.8, .4, .05], [s*1.64, 2.6, .8, .055]], G), ball(f"endtop{s}", [s*1.64, 2.95, 0], .17, G)]
        gold += [ball(f"medal{s}", [0, .94, s*.87], [.38, .24, .1], G)]
    bars = [rod(f"f{i}", [-1.3+i*.2, 1.08, .73], [-1.3+i*.2, 2.3, .73], .028, S_) for i in range(14)]
    bars += [rod(f"b{i}", [-1.3+i*.2, 1.08, -.73], [-1.3+i*.2, 2.3, -.73], .028, S_) for i in range(14)]
    bars += [rod(f"s{s}{i}", [s*1.53, 1.08, -.5+i*.2], [s*1.53, 2.3, -.5+i*.2], .028, S_) for s in (1, -1) for i in range(6)]
    under = [rod(f"axle{x}", [x, r, -.98], [x, r, .98], .055, K) for x, r in ((-1.1, .52), (1.15, .44))]
    under += [bx(f"bolster{x}", x-.1, x+.1, r, .8, -.55, .55, K) for x, r in ((-1.1, .52), (1.15, .44))]
    layers = [layer("Wood", "lumber", body, finish="painted", hollow=True), layer("Wood_crest", "lumber", crest, finish="painted"), layer("Brass", "brass", gold, finish="painted"),
              layer("Steel", "steel", bars), layer("Iron", "iron", under)]
    parts = {}
    n = 0
    for x, r in ((-1.1, .52), (1.15, .44)):
        for s in (1, -1):
            n += 1
            layers += [layer(f"Wood_wheel_{n}", "oak", [wheel("w", x, r, s*.93, r-.02, .065, L_, spokes=10)]), layer(f"Iron_wheel_{n}", "iron", [tyre("t", x, r, s*.93, r-.015, .018, .08, K)])]
            parts[f"wheel_{n}"] = part([f"Wood_wheel_{n}", f"Iron_wheel_{n}"], "spin", [x, r, s*.93], [0, 0, 1])
    return "Circus cage wagon: empty barred cage between carved posts, red and gilt crests, four spoked wheels", layers, {"parts": parts}


@piece("hedge")
def hedge():
    # clipped hedge 2.4 m long, 1.2 m high, 0.65 m deep
    G, G2 = "#62853c", "#739844"
    import random
    q = random.Random(4)
    mass = [bx("core", -1.16, 1.16, .02, 1.14, -.29, .29, G, round=.1)]
    def lobe(n, at, size): return ball(n, at, size, G if q.random() < .65 else G2, blend=.095)
    j_ = lambda v=.05: q.uniform(-v, v)
    for i in range(7):
        x = -.96+i*.32
        for j in range(4):
            for s_ in (1, -1):
                mass.append(lobe(f"f{i}{j}{s_}", [x+j_()+(j % 2)*.1-.05, .18+j*.27+j_(.04), s_*(.25+j_(.015))], [.35, .3, .2]))
        for k in (-1, 1):
            mass.append(lobe(f"t{i}{k}", [x+j_(), 1.1+j_(.02), k*.14+j_(.03)], [.36, .2, .34]))
    for j in range(4):
        for k in (-1, 1):
            for s_ in (1, -1):
                mass.append(lobe(f"e{j}{k}{s_}", [s_*(1.13+j_(.015)), .18+j*.27+j_(.04), k*.14+j_(.03)], [.2, .32, .34]))
    mass.append(bx("ground", -2, 2, -1, 0, -1, 1, G, mode="sub"))
    return "Clipped hedge 2.4 m: dense rectangular green block with a gently lumpy surface", [layer("Leaf", "leaf", [grp("h", mass)], hollow=True, rough=.9)], {"setting": ["garden"]}


@piece("topiary")
def topiary():
    # spiral topiary 1.5 m in a terracotta pot
    G, G2, T, S_, B = "#5f823a", "#729744", "#c0704a", "#5d4534", "#7a5a40"
    pot = [shell("pot", [[.17, 0], [.19, .03], [.25, .36], [.285, .37], [.285, .45]], .035, T, floor=.05), ring("foot", 0, .05, .2, .15, "#a95f3e")]
    soil = [cyl("soil", [0, .39, 0], .235, .05, S_)]
    stem = [rod("stem", [0, .38, 0], [0, 1.45, 0], .028, B)]
    n, turns = 25, 3.0
    pts = []
    for i in range(n):
        t = i/(n-1); a = math.radians(360*turns*t+20); R = .2*(1-t)+.015
        pts.append([R*math.sin(a), .58+.93*t+.0, R*math.cos(a), .135*(1-t)+.055*t])
    plant = [spl("spiral", pts, G, blend=.02)]
    import random
    q = random.Random(2)
    for i, (x, y, z, r) in enumerate(pts[:-1]):
        nxt = pts[i+1]
        for k, f in enumerate((0, .5)):
            px, py, pz, pr = (a+(b-a)*f for a, b in zip((x, y, z, r), nxt))
            d = math.hypot(px, pz) or 1
            plant.append(ball(f"l{i}_{k}", [px+px/d*pr*.45+q.uniform(-.015, .015), py+(.4 if k else -.3)*pr, pz+pz/d*pr*.45+q.uniform(-.015, .015)], pr*1.3, G2 if (i+k) % 3 == 0 else G, blend=.025))
    plant += [ball("tip", [0, 1.53, 0], [.11, .16, .11], G, blend=.03), ball("skirt", [0, .52, 0], [.4, .2, .4], G, blend=.03)]
    return "Spiral topiary 1.6 m: clipped green corkscrew round a stem in a terracotta pot", [
        layer("Terracotta", "terracotta", pot, hollow=True), layer("Soil", "soil", soil), layer("Wood", "log", stem), layer("Leaf", "leaf", plant, hollow=True, rough=.9)], {"setting": ["garden"]}


@piece("garden_shed")
def garden_shed():
    # shed 1.9 x 1.7 m, eaves 1.95 m, ridge 2.45 m; gable to the front, empty inside
    W, W2, D, F, K = "#b98a55", "#a97a48", "#82592f", "#5f6367", "#35353a"
    lines = lambda n: [bx(f"{n}{i}", -2, 2, y-.008, y+.008, -2, 2, D) for i, y in enumerate(.16+.17*k for k in range(14))]
    walls = [bx("walls", -.95, .95, .06, 1.95, -.85, .85, W), poly("gable", [(-.95, 1.94), (.95, 1.94), (0, 2.47)], -.85, .85, W)]
    groove = lambda n, x0, x1, z0, z1: [bx(f"{n}{k}", x0, x1, .2+.17*k, .216+.17*k, z0, z1, D, mode="sub") for k in range(13)]
    walls += groove("f", -.93, .93, .838, .9) + groove("b", -.93, .93, -.9, -.838) + groove("r", .938, 1.0, -.83, .83) + groove("l", -1.0, -.938, -.83, .83)
    walls += [bx("inside", -.89, .89, .12, 1.93, -.79, .79, D, mode="sub"), poly("loft", [(-.86, 1.92), (.86, 1.92), (0, 2.39)], -.79, .79, D, mode="sub"),
              bx("doorway", -.43, .43, .12, 1.82, .7, 1.0, D, mode="sub")]
    trim = [bx("sill", -.99, .99, 0, .1, -.89, .89, D, round=.015), bx("corner", .91, .975, .06, 1.96, .81, .875, W2, mirror="xz"),
            bx("jamb", .43, .5, .1, 1.89, .83, .885, W2, mirror="x"), bx("lintel", -.5, .5, 1.82, 1.89, .83, .885, W2)]
    ang = math.degrees(math.atan2(.56, 1.0))
    L = math.hypot(1.0, .56)+.13
    roof, barge = [], []
    for s in (1, -1):
        def side(n, kids): return grp(f"{n}{s}", kids, at=[0, 2.52, 0], rotate=[0, 0, -s*ang])
        x0, x1 = sorted((0, s*L))
        roof.append(side("felt", [bx("p", x0, x1, -.03, .035, -1.0, 1.0, F, round=.01), *[bx(f"b{i}", s*(i*.3+.28)-.025, s*(i*.3+.28)+.025, .02, .05, -1.0, 1.0, "#54585c") for i in range(3)]]))
        barge += [side("barge_f", [bx("p", x0, x1, -.1, .02, .96, 1.04, W2, round=.01)]), side("barge_b", [bx("p", x0, x1, -.1, .02, -1.04, -.96, W2, round=.01)])]
    ridge = [bx("ridge", -.06, .06, 2.49, 2.58, -1.0, 1.0, "#4b4f54", round=.025)]
    apex = [bx("apex", -.055, .055, 2.34, 2.56, .97, 1.06, D, round=.015, mirror="z")]
    door = [grp("door", [bx("leaf", -.42, .42, .13, 1.81, .81, .86, W), *[bx(f"v{i}", -.28+i*.14-.006, -.28+i*.14+.006, 0, 2, .848, .9, D, mode="sub") for i in range(5)]])]
    iron = [bx(f"strap{y}", -.445, .1, y-.028, y+.028, .855, .883, K, round=.008) for y in (.42, 1.52)]
    iron += [cyl(f"pin{y}", [-.425, y, .875], .028, .12, K) for y in (.42, 1.52)]
    iron += [cyl("rose", [.3, 1.0, .868], .04, .025, K, axis="z"), rod("lever", [.3, 1.0, .89], [.19, 1.0, .89], .018, K, round_=1)]
    return "Garden shed 2.4 m: weatherboard walls, gabled felt roof with barge boards, plank door with strap hinges, empty inside", [
        layer("Wood", "lumber", walls+trim+barge+apex, hollow=True), layer("Paper_roof", "cardboard", roof+ridge, hollow=True), layer("Wood_door", "lumber", door), layer("Iron_door", "iron", iron)], {
        "parts": {"door": part(["Wood_door", "Iron_door"], "hinge", [-.42, 1.0, .86], [0, 1, 0])}}


run(__file__)
