"""Grow sheet 19, rows 7 and 8: game consoles, VR headset, balloons, party things, cards, karaoke machine."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

RED, BLUE, GREEN, YELLOW, PINK, ORANGE, PURPLE, TEAL, WHITE = "#d6433f", "#4a7fd0", "#46a868", "#f0c53c", "#e88aa8", "#ee8a3c", "#9a78c8", "#4fb6bd", "#f2efe8"


@piece("video_game_console")
def video_game_console():
    # slim upright console 30 cm high on a foot, a 16 cm pad standing before it on its grips
    A, B, L, K = "#33363c", "#42464e", "#8d929b", "#1d1f23"
    tower = [bx("half_l", -.105, -.074, .012, .312, -.12, .11, A, round=.12), bx("half_r", -.064, -.02, .012, .30, -.12, .11, B, round=.1),
             bx("spine", -.076, -.062, .016, .292, -.108, .098, K),
             bx("slot", -.052, -.046, .10, .22, .106, .13, K, mode="sub"), bx("button", -.095, -.083, .09, .115, .106, .114, L, round=.3),
             bx("vents", -.022, -.012, .06, .066, -.09, .07, K, mode="sub", repeat=lin(1, 8, 1, 0, .027, 0))]
    foot = [bx("foot", -.13, .005, 0, .016, -.115, .105, K, round=.3)]
    body = [bx("mid", -.048, .048, .045, .112, -.02, .022, A, round=.5),
            rod("grip_r", [.045, .09, .002], [.072, .019, .016], .019, A, round_=1, mirror="x", blend=.014),
            ball("shoulder_r", [.047, .092, .001], [.064, .056, .042], A, mirror="x", blend=.012),
            bx("trigger", .028, .064, .112, .126, -.018, .006, K, round=.4, mirror="x")]
    face = [bx("touch", -.026, .026, .08, .108, .019, .025, K, round=.15),
            bx("dpad_v", -.053, -.043, .082, .112, .017, .027, K, round=.15), bx("dpad_h", -.063, -.033, .092, .102, .017, .027, K, round=.15)]
    face += [cyl(f"key{i}", [.048+dx, .097+dy, .022], .0055, .01, c, axis="z", round=.3) for i, (dx, dy, c) in enumerate([(0, .013, TEAL), (.013, 0, RED), (0, -.013, BLUE), (-.013, 0, PINK)])]
    face += [cyl("stick_stem", [.024, .066, .024], .008, .014, K, axis="z", mirror="x"), cyl("stick_cap", [.024, .066, .032], .0125, .007, K, axis="z", round=.3, mirror="x")]
    pad = [grp("pad", body+face, at=[.055, 0, .125])]
    link = [bx("stand_arm", -.02, .03, 0, .014, .09, .14, K, round=.2)]
    return "Upright slim game console 31 cm on a foot, two-tone shell with disc slot and vents, game pad standing in front", [
        layer("Plastic", "plastic", tower+foot+pad+link)], {"mount": "surface", "setting": ["home"]}


@piece("handheld_game_console")
def handheld_game_console():
    # handheld 24 x 10 cm, 2 cm thick, standing on its lower edge
    D, G, K, S_ = "#2b2d32", "#6d727b", "#17191c", "#39485c"
    mid = [bx("tablet", -.076, .076, .004, .100, -.009, .006, D, round=.08), bx("recess", -.068, .068, .012, .092, .003, .02, D, mode="sub")]
    screen = [bx("screen", -.069, .069, .011, .093, -.001, .0045, S_)]
    def wing(n, s):
        g = [grp("shape", [bx("outer", -.043, .043, 0, .104, -.011, .009, G, round=.55), bx("cut", -.06, 0 if s > 0 else -.0, -.01, .12, -.03, .03, G, mode="sub") if False else bx("flat", -.043, .012, .002, .102, -.011, .009, G, round=.12)])]
        return g
    grips = [grp("wing_l", [bx("round_end", -.122, -.082, .002, .102, -.011, .009, G, round=.6), bx("flat_end", -.102, -.0765, .002, .102, -.011, .009, G, round=.1)]),
             grp("wing_r", [bx("round_end", .082, .122, .002, .102, -.011, .009, G, round=.6), bx("flat_end", .0765, .102, .002, .102, -.011, .009, G, round=.1)])]
    keys = [cyl("stick_base", [-.098, .075, .010], .012, .006, K, axis="z"), cyl("stick", [-.098, .075, .016], .0095, .008, D, axis="z", round=.4),
            cyl("stick_base_r", [.098, .040, .010], .012, .006, K, axis="z"), cyl("stick_r", [.098, .040, .016], .0095, .008, D, axis="z", round=.4)]
    keys += [cyl(f"d{i}", [-.098+dx, .040+dy, .011], .0055, .007, K, axis="z", round=.3) for i, (dx, dy) in enumerate([(0, .012), (.012, 0), (0, -.012), (-.012, 0)])]
    keys += [cyl(f"b{i}", [.098+dx, .074+dy, .011], .0055, .007, c, axis="z", round=.3) for i, (dx, dy, c) in enumerate([(0, .012, K), (.012, 0, K), (0, -.012, K), (-.012, 0, K)])]
    keys += [bx("minus", -.091, -.082, .088, .092, .008, .012, K), bx("home", .083, .091, .012, .020, .008, .012, K, round=.4),
             bx("shoulder_l", -.11, -.084, .097, .106, -.008, .004, K, round=.5), bx("shoulder_r", .084, .11, .097, .106, -.008, .004, K, round=.5)]
    return "Handheld game console 24 cm: screen between two grips with sticks, direction and action buttons", [
        layer("Plastic", "plastic", mid+grips+keys), layer("Glass", "clear_glass", screen, rough=.1)], {"mount": "surface", "setting": ["home"]}


@piece("vr_headset")
def vr_headset():
    # headset visor 19 x 10 cm, strap loop to the back, two hand controllers beside it
    W, K, D, G = "#e9e8e6", "#1c1e22", "#33363c", "#9aa0a8"
    visor = [bx("shell", -.095, .095, .02, .118, -.005, .06, W, round=.45), bx("face_seat", -.075, .075, .03, .108, -.04, .02, K, mode="sub", round=.3)]
    front = [bx("plate", -.09, .09, .026, .112, .05, .072, K, round=.6)]
    cushion = [grp("gasket", [bx("outer", -.088, .088, .026, .114, -.025, .006, D, round=.45), bx("inner", -.068, .068, .04, .1, -.05, .02, D, mode="sub", round=.3)])]
    band = [grp("loop", [bx("outer", -.108, .108, .058, .084, -.19, .02, D, round=.45), bx("inner", -.097, .097, .03, .12, -.178, .009, D, mode="sub", round=.45), bx("front_off", -.085, .085, .03, .12, -.03, .08, D, mode="sub")]),
            bent("top", [[0, .112, .02], [0, .165, -.03], [0, .165, -.12], [0, .075, -.183]], .009, D, f=.06, seg=4),
            bx("top_pad", -.014, .014, .158, .174, -.11, -.04, K, round=.6),
            bx("back_pad", -.045, .045, .048, .094, -.196, -.172, K, round=.6),
            cyl("pivot", [.1, .07, -.012], .019, .016, G, axis="x", round=.2, mirror="x")]
    def controller(n, s):
        return [torus(n+"_ring", [s*.142, .066, .058], .038, .007, D, axis="z"),
                rod(n+"_neck", [s*.142, .042, .06], [s*.142, .024, .075], .012, D, round_=1),
                rod(n+"_handle", [s*.142, .028, .068], [s*.158, .017, .15], .017, K, round_=1),
                cyl(n+"_face", [s*.138, .044, .075], .014, .012, K, round=.3), cyl(n+"_stick", [s*.138, .054, .075], .0055, .012, G, round=.3),
                rod(n+"_link", [s*.108, .066, .05], [s*.092, .066, .04], .007, D)]
    return "VR headset: white visor with black front, head strap with top band, two ring hand controllers", [
        layer("Plastic", "plastic", visor+front+band+controller("left", -1)+controller("right", 1), hollow=True), layer("Foam", "foam", cushion, rough=.9)], {"mount": "surface", "setting": ["home"]}


@piece("party_balloon_bunch")
def party_balloon_bunch():
    # nine balloons 27 cm wide on strings to a small weight, 1.6 m in all
    spots = [(0, 1.43, -.01, RED), (-.21, 1.33, -.02, GREEN), (.21, 1.31, -.03, BLUE), (-.13, 1.21, .13, YELLOW), (.15, 1.21, .11, PINK),
             (0, 1.20, -.15, PURPLE), (-.22, 1.03, .03, BLUE), (.01, 1.01, .11, ORANGE), (.22, 1.04, .01, GREEN)]
    balloons, strings = [], []
    for i, (x, y, z, c) in enumerate(spots):
        balloons.append(lathe(f"balloon{i}", [x, y, z], [[.012, -.172], [.052, -.14], [.108, -.072], [.135, .02], [.118, .1], [.07, .148], [.004, .165]], c))
        balloons.append(lathe(f"knot{i}", [x, y, z], [[.022, -.198], [.008, -.178], [.016, -.162]], c))
        k = (x, y-.19, z); m = (x*.5, (y-.19)*.55, z*.5)
        strings += [rod(f"string_hi{i}", k, m, .0085, c, round_=1), rod(f"string_lo{i}", m, [x*.04, .085, z*.04], .0085, c, round_=1)]
    weight = [lathe("weight", [0, 0, 0], [[.045, 0], [.05, .008], [.042, .075], [.048, .082], [.04, .1]], "#c59a5c")]
    return "Bunch of nine coloured party balloons on strings tied to a small weight", [
        layer("Latex", "latex", balloons, rough=.18, hollow=True), layer("Plastic", "plastic", strings), layer("Wood", "lumber", weight)], {"setting": ["home"]}


@piece("heart_balloon")
def heart_balloon():
    # foil heart 45 cm wide with a welded rim, curled ribbon below, 82 cm in all
    C, D = "#d22f35", "#b42229"
    L = .262; q = L/(2*math.sqrt(2)); cy = .60
    def heart(n, grow, depth, c):
        return grp(n, [cyl("lobe", [q, q, 0], L/2+grow, depth, c, axis="z", mirror="x"),
                       box("point", [0, 0, 0], [L+2*grow, L+2*grow, depth], c, rotate=[0, 0, 45])])
    puff = grp("puff", [heart("outline", 0, .2, C), ball("pillow", [0, .02, 0], [.56, .54, .145], C, mode="intersect", blend=.04)], at=[0, cy, 0])
    rim = grp("rim", [heart("weld", .012, .011, D)], at=[0, cy, 0])
    creases = [box(f"crimp{i}", [s*(q+(L/2+.012)*math.cos(a)), cy+q+(L/2+.012)*math.sin(a), 0], [.03, .006, .05], D, mode="sub", rotate=[0, 0, s*math.degrees(a)] if s > 0 else [0, 0, 180-math.degrees(a)])
               for i, (s, a) in enumerate((s, math.radians(d)) for s in (1, -1) for d in (-15, 15, 45, 75, 105))]
    rim["children"] += [dict(c, at=[c["at"][0], c["at"][1]-cy, 0]) for c in creases]
    bottom = cy-L/math.sqrt(2)
    neck = [lathe("neck", [0, bottom-.045, 0], [[.026, 0], [.01, .022], [.018, .048]], C)]
    pts = [[.03*math.sin(t*math.pi*5)*min(1, t*5), (bottom-.035)*(1-t)+.006*t, .012*(1-math.cos(t*math.pi*5))] for t in (i/40 for i in range(41))]
    ribbon = [rod(f"ribbon{i}", a, b, .0065, C, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    ribbon += [torus("tie", [0, bottom-.022, 0], .015, .0065, D)]
    return "Red foil heart balloon with a crimped welded rim and a curling ribbon", [
        layer("Vinyl", "vinyl", [puff, rim, *neck], rough=.15, metal=.55, hollow=True), layer("Plastic", "plastic", ribbon, finish="painted")], {"mount": "held", "setting": ["home"]}


@piece("animal_balloon")
def animal_balloon():
    # balloon dog 31 cm high: head left, side on to +z
    def seg(n, a, b, r, c, lift=(0, 0, 0)):
        m1 = [a[i]+(b[i]-a[i])*.3+lift[i] for i in range(3)]; m2 = [a[i]+(b[i]-a[i])*.72+lift[i] for i in range(3)]
        return spl(n, [[*a, r*.42], [*m1, r], [*m2, r*1.02], [*b, r*.6]], c)
    O, Y, C_, T, U = "#f39b30", "#f4c32e", "#f0764f", "#3fb0bc", "#9a74c6"
    head, neck, hip = (-.036, .196, 0), (-.014, .128, 0), (.078, .146, 0)
    dog = [seg("snout", head, (-.138, .186, 0), .035, Y), ball("nose_knot", [-.142, .185, 0], .019, Y)]
    for s, t in ((1, "r"), (-1, "l")):
        dog += [seg("ear_"+t, head, (-.042+.02*s, .305, .036*s), .034, O), seg("front_"+t, neck, (-.07, .032, .046*s), .035, C_),
                seg("back_"+t, hip, (.118, .033, .045*s), .034, T)]
    dog += [seg("neck", head, neck, .031, PINK), seg("body", neck, hip, .031, U), seg("tail", hip, (.116, .238, 0), .029, U),
            seg("tip", (.114, .232, 0), (.128, .29, 0), .0085, U)]
    dog += [ball("twist_"+str(i), list(p), .026, c) for i, (p, c) in enumerate([(head, PINK), (neck, PINK), (hip, U)])]
    return "Twisted balloon dog with coloured sausage segments", [layer("Latex", "latex", dog, rough=.16, hollow=True)], {"mount": "surface", "setting": ["home"], "depicts": "dog"}


@piece("number_candle")
def number_candle():
    # candle figure one, 9 cm, on a peg
    W = "#f5f2ec"
    fig = [bx("stem", -.008, .014, .016, .080, -.007, .007, W, round=.18),
           poly("flag", [(-.030, .062), (-.019, .048), (.002, .062), (.001, .080)], -.0069, .0069, W),
           bx("foot", -.019, .025, .015, .027, -.007, .007, W, round=.18),
           bx("peg", -.005, .011, 0, .018, -.0048, .0048, W, round=.15)]
    line = []
    for z in (.0068, -.0068):
        s = "f" if z > 0 else "b"
        line += [rod("tip"+s, [-.023, .058, z], [-.012, .066, z], .0022, PINK, round_=1), rod("flag_line"+s, [-.012, .066, z], [.003, .074, z], .0022, PINK, round_=1),
                 rod("upper"+s, [.003, .074, z], [.003, .050, z], .0022, YELLOW, round_=1), rod("lower"+s, [.003, .050, z], [.003, .022, z], .0022, TEAL, round_=1),
                 rod("base_line"+s, [-.013, .021, z], [.019, .021, z], .0022, TEAL, round_=1)]
    wick = [rod("wick", [.003, .078, 0], [.004, .089, 0], .0011, "#4a423a", round_=1)]
    return "Unlit birthday candle shaped as the figure one, white wax with a coloured line, on a peg", [
        layer("Wax", "wax", fig+line), layer("Cotton", "cotton", wick)], {"mount": "surface", "setting": ["home"], "sockets": {"flame": {"for": "fire", "at": [.004, .09, 0], "size": .006}}}


@piece("party_popper")
def party_popper():
    # tube 13 cm tilted on its lower end, streamers and confetti thrown from the mouth, pull loop behind
    R = .024
    cols = [PINK, WHITE, BLUE, YELLOW, RED, WHITE, TEAL, YELLOW]
    bands = [cyl(f"band{i}", [0, .0165*i+.00825, 0], R, .0165, c) for i, c in enumerate(cols)]
    bands += [cyl("lip", [0, .132, 0], R+.0022, .007, RED, round=.3), cyl("end", [0, .003, 0], R+.0022, .008, RED, round=.3),
              cyl("bore", [0, .13, 0], R-.004, .05, "#7a3a3a", mode="sub")]
    a = math.radians(48); ux, uy = math.sin(a), math.cos(a); base = (-.075, .02, 0)
    tube = grp("tube", bands, at=list(base), rotate=[0, 0, -48])
    at = lambda s: (base[0]+ux*s, base[1]+uy*s, 0)
    mouth = at(.112); pull = at(.0)
    string = bent("pull", [pull, (-.105, .004, .0), (-.135, .004, .018), (-.14, .004, -.016), (-.108, .004, -.014), (pull[0], pull[1]-.004, 0)], .0028, "#e8e4da", f=.015)
    paths = [([mouth, (.04, .15, .012), (.075, .16, .022), (.10, .125, .03), (.09, .08, .028), (.11, .045, .036), (.10, .004, .04)], PINK),
             ([mouth, (.03, .175, -.008), (.055, .205, -.012), (.095, .198, -.02), (.125, .155, -.02), (.118, .11, -.03), (.145, .075, -.035)], BLUE),
             ([mouth, (.055, .125, -.004), (.085, .11, .004), (.125, .10, -.004), (.14, .06, .006), (.165, .035, -.004), (.17, .004, .004)], YELLOW),
             ([mouth, (.01, .17, .02), (.025, .215, .026), (.06, .235, .018)], GREEN)]
    streams, bits = [], []
    pal = [RED, GREEN, YELLOW, BLUE, PINK, ORANGE, PURPLE, TEAL]
    for k, (p, c) in enumerate(paths):
        streams.append(bent(f"streamer{k}", p, .0032, c, f=.02))
        for i, q in enumerate(p[1:]):
            x, y, z = q; y = max(y, .004)
            bits.append(box(f"confetti{k}_{i}", [x+.006*(-1)**i, y+.004, z], [.014, .004, .011], pal[(k*3+i) % 8], rotate=[35+40*i, 50*k+30*i, 20*(i+k)]))
    return "Party popper: striped paper tube with a pull loop, curled streamers and confetti bursting from it", [
        layer("Cardboard", "cardboard", [tube], rough=.45, hollow=True), layer("Paper", "paper", streams+bits), layer("Cotton", "cotton", [string])], {"mount": "surface", "setting": ["home"]}


@piece("party_horn")
def party_horn():
    # blowout 21 cm: rolled paper coil, short paper tube, white mouthpiece
    W, P_ = "#f1ede4", "#e2ddd2"
    cx, cy, R = -.062, .030, .030
    coil = [cyl("coil", [cx, cy, 0], R, .032, W, axis="z", round=.06), cyl("eye", [cx, cy, 0], .007, .06, P_, axis="z", mode="sub")]
    spiral = []
    for z in (.016, -.016):
        pts = [(cx+(.009+.018*t)*math.cos(t*4.6*math.pi), cy+(.009+.018*t)*math.sin(t*4.6*math.pi), z) for t in (i/40 for i in range(41))]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            spiral.append(rod(f"turn{'f' if z > 0 else 'b'}{i}", a, b, .0019, [TEAL, PINK, ORANGE, GREEN][(i//6) % 4], round_=1))
    tube = [rod("paper_neck", [cx, cy+.019, 0], [.012, .058, 0], .0115, W, round_=.2)]
    mouth = [rod("mouthpiece", [.008, .057, 0], [.085, .074, 0], .0105, W, round_=.2), rod("tip", [.08, .0729, 0], [.135, .085, 0], .0082, W, round_=.5),
             rod("collar", [.030, .0619, 0], [.038, .0636, 0], .0122, P_)]
    dots = []
    for i, (d, c) in enumerate([(10, RED), (65, BLUE), (120, ORANGE), (170, GREEN), (215, PINK), (320, TEAL)]):
        a = math.radians(d); dots.append(ball(f"dot{i}", [cx+(R-.003)*math.cos(a), cy+(R-.003)*math.sin(a), .006*(-1)**i], [.0095, .0095, .012], c))
    for i, (t, c, s) in enumerate([(.3, ORANGE, 1), (.6, TEAL, 1), (.85, RED, 1), (.45, PINK, -1), (.75, GREEN, -1)]):
        dots.append(ball(f"spot{i}", [cx+(.012-cx)*t, cy+.019+(.058-cy-.019)*t+.003*(-1)**i, .0085*s], [.013, .010, .007], c))
    return "Party blowout horn: coiled paper roll with a coloured spiral on a white mouthpiece", [
        layer("Paper", "paper", coil+spiral+tube+dots), layer("Plastic", "plastic", mouth)], {"mount": "surface", "setting": ["home"]}


@piece("streamer")
def streamer():
    # four curled paper ribbons hanging 75 cm from a cord, a few confetti caught on them
    R, pitch, N = .038, .125, 12
    parts, bits = [], []
    top = .75
    for k, (x, c, low, ph) in enumerate([(-.21, RED, .08, 0), (-.07, BLUE, .12, 2.2), (.07, GREEN, .0, 4.0), (.21, YELLOW, .19, 1.1)]):
        h = top-.03-low-.016; n = int(h/pitch*N); dy = h/n
        slope_ = math.degrees(math.atan2(dy, 2*math.pi*R/N))
        L = math.hypot(2*math.pi*R/N, dy)+.006
        for i in range(n):
            th = ph+2*math.pi*(i+.5)/N; y = low+.016+dy*(i+.5)
            parts.append(box(f"r{k}_{i}", [x+R*math.cos(th), y, R*math.sin(th)], [.0085, .032, L], c, rotate=[-slope_, -math.degrees(th), 0]))
        th = ph+2*math.pi*n/N
        parts.append(rod(f"hang{k}", [x+R*math.cos(th), low+.016+h-.004, R*math.sin(th)], [x, top, 0], .0055, c, round_=1))
        for j, i in enumerate((n//6, n//2, 4*n//5)):
            th = ph+2*math.pi*(i+.5)/N; y = low+.016+dy*(i+.5)+.01
            bits.append(box(f"bit{k}_{j}", [x+(R+.01)*math.cos(th), y, (R+.01)*math.sin(th)], [.022, .018, .009], [PINK, YELLOW, BLUE, ORANGE][(k+j+1) % 4], rotate=[20*j, -math.degrees(th)+90, 30+25*k]))
    cord = [rod("cord", [-.25, top, 0], [.25, top, 0], .0058, "#cfc8b8", round_=1)]
    return "Four curled party streamers in red, blue, green and yellow hanging from a cord", [
        layer("Paper", "paper", parts+bits), layer("Cotton", "cotton", cord)], {"mount": "ceiling", "setting": ["home"]}


@piece("goodie_bag")
def goodie_bag():
    # paper gift bag 22 x 26 x 10 cm with cord handles and tissue paper on top, 37 cm
    A, B, C_, D_, TW = "#8ecbd0", "#eda3bd", "#f1d378", "#b7a2d8", "#d8b98c"
    body = [bx("body", -.11, .11, 0, .26, -.05, .05, A, round=.03), bx("inside", -.105, .105, .006, .3, -.045, .045, A, mode="sub"),
            bx("fold", -.14, .14, .11, .116, -.006, .006, A, mode="sub", mirror="x") if False else bx("fold", .106, .13, .0, .3, -.004, .004, A, mode="sub", mirror="x")]
    def patch(n, pts, c, z0, z1): return grp(n, [poly("shape", pts, z0, z1, c), bx("keep", -.108, .108, .003, .257, -.06, .06, c, mode="intersect")])
    patches = []
    for s, z0, z1 in (("f", .046, .0512), ("b", -.0512, -.046)):
        patches += [patch("pink"+s, [(-.11, .13), (.02, .26), (-.06, .26), (-.11, .22)], B, z0, z1),
                    patch("pink2"+s, [(.03, .13), (.11, .17), (.11, .26), (.05, .25)], B, z0, z1),
                    patch("yellow"+s, [(.0, .0), (.11, .0), (.11, .12), (.05, .09)], C_, z0, z1),
                    patch("yellow2"+s, [(-.07, .10), (-.01, .08), (.04, .15), (-.03, .19)], C_, z0, z1),
                    patch("lilac"+s, [(-.11, .0), (-.04, .0), (-.02, .05), (-.11, .09)], D_, z0, z1)]
    handles = [bent("handle"+s, [[-.047, .235, z], [-.047, .31, z], [-.025, .345, z], [.025, .345, z], [.047, .31, z], [.047, .235, z]], .0042, TW, f=.03) for s, z in (("_f", .044), ("_b", -.044))]
    tissue = [bx("fill", -.107, .107, .215, .232, -.047, .047, WHITE)]
    for i, (x, z, w, h, rz, ry, c) in enumerate([(-.065, .012, .048, .10, 24, -15, D_), (-.03, -.02, .05, .12, 8, 10, B), (.0, .018, .046, .085, -6, 0, B),
                                                 (.052, .008, .05, .105, -20, 14, "#f1df6a"), (.07, -.02, .04, .08, -38, -8, "#f1df6a"), (-.075, -.022, .038, .075, 42, 0, D_)]):
        tissue.append(grp(f"tuft{i}", [poly("sheet", [(-w/2, .0), (w/2, .0), (w*.62, h*.65), (w*.05, h), (-w*.6, h*.7)], -.0025, .0025, c)], at=[x, .222, z], rotate=[0, ry, rz]))
    return "Paper gift bag in soft pastel patches with two cord handles and tissue paper peeking out", [
        layer("Paper", "paper", body+patches+tissue, hollow=True), layer("Rope", "rope", handles)], {"mount": "surface", "setting": ["home"]}


@piece("stack_of_presents")
def stack_of_presents():
    # three wrapped boxes, 48 x 36 cm at the foot, about 48 cm with the bow
    CR, TL, RB, RD = "#f1e9d8", "#8fcad0", "#cf3b3b", "#a92d30"
    boxes, ribbons, dots = [], [], []
    pal = [TEAL, ORANGE, PINK, YELLOW, BLUE, GREEN]
    y = 0
    for k, (hw, h, hd, c, yaw) in enumerate([(.24, .14, .18, CR, 0), (.175, .125, .13, CR, 0), (.115, .12, .09, TL, 0)]):
        boxes.append(bx(f"box{k}", -hw, hw, y, y+h, -hd, hd, c, round=.03))
        ribbons += [bx(f"rib_x{k}", -.021, .021, y+.001, y+h+.003, -hd-.003, hd+.003, RB), bx(f"rib_z{k}", -hw-.003, hw+.003, y+.001, y+h+.0028, -.021, .021, RB)]
        if k < 2:
            n = 0
            for face, half, off in (("f", hw, hd), ("b", hw, -hd), ("r", hd, hw), ("l", hd, -hw)):
                for i, (u, v) in enumerate([(-.82, .7), (-.62, .28), (-.38, .72), (-.22, .3), (.26, .68), (.45, .25), (.66, .73), (.83, .34)]):
                    d = .026 if (i+k) % 3 else .033; col = pal[(i+k+n) % 6]
                    if face in "fb": dots.append(ball(f"dot{k}{face}{i}", [u*half, y+v*h, off], [d*.8, d, .007], col))
                    else: dots.append(ball(f"dot{k}{face}{i}", [off, y+v*h, u*half], [.007, d, d*.8], col))
                n += 1
        y += h
    t = y
    bow = [ball("knot", [0, t+.02, 0], [.05, .04, .05], RD)]
    for s, n in ((1, "r"), (-1, "l")):
        bow += [bent("loop_"+n, [[0, t+.018, 0], [s*.04, t+.072, 0], [s*.095, t+.07, 0], [s*.092, t+.025, 0], [s*.01, t+.013, 0]], .0105, RB, f=.035),
                bent("tail_"+n, [[0, t+.015, .005], [s*.045, t+.009, .055], [s*.06, t+.006, .093]], .008, RB, f=.02)]
    return "Three wrapped presents stacked, red ribbons crossing and a bow on top", [
        layer("Cardboard", "cardboard", boxes+dots, hollow=True), layer("Silk", "silk", ribbons+bow, rough=.4)], {"setting": ["home"]}


@piece("birthday_cake_with_candles")
def birthday_cake_with_candles():
    # cake 24 cm across and 12 cm high on a 34 cm plate, eight unlit candles
    IC, CK, PL = "#f6e9cf", "#efdcb4", "#f1efea"
    plate = [lathe("plate", [0, 0, 0], [[.12, 0], [.165, .006], [.172, .014], [.165, .017]], PL)]
    cake = [lathe("cake", [0, 0, 0], [[.118, .014], [.122, .022], [.122, .128], [.116, .136]], CK)]
    icing = [lathe("top", [0, 0, 0], [[.1235, .118], [.1265, .128], [.123, .139], [.11, .141]], IC)]
    for i, L in enumerate([.032, .055, .022, .044, .062, .028, .048, .02, .056, .036, .026, .05, .034, .06, .024, .042, .03, .052]):
        a = 2*math.pi*(i+.3)/18; x, z = .121*math.sin(a), .121*math.cos(a)
        icing.append(rod(f"drip{i}", [x, .132, z], [x, .128-L, z], .0068, IC, round_=1, blend=.008))
    for i in range(16):
        a = 2*math.pi*i/16; x, z = .103*math.sin(a), .103*math.cos(a)
        icing.append(lathe(f"cream{i}", [x, .137, z], [[.014, 0], [.016, .008], [.009, .017], [.002, .025]], WHITE))
    dots = []
    pal = [PINK, YELLOW, TEAL, ORANGE, PURPLE, GREEN]
    for i in range(96):
        row = i % 3; a = 2*math.pi*(i//3)/32+row*.065
        dots.append(ball(f"pearl{i}", [.1225*math.sin(a), .024+row*.0095+(.002 if i % 2 else 0), .1225*math.cos(a)], .0105, pal[(i*5+i//6) % 6]))
    candles, wicks, sockets = [], [], {}
    spots = [(-.07, .02), (-.045, -.045), (-.022, .035), (.0, -.005), (.012, -.062), (.035, .03), (.055, -.035), (.074, .012)]
    for i, (x, z) in enumerate(spots):
        c = [PINK, TEAL, YELLOW, PURPLE][i % 4]; h = .072+(.008 if i % 3 == 0 else 0)
        candles.append(cyl(f"candle{i}", [x, .136+h/2, z], .0045, h, c, round=.1))
        candles += [torus(f"stripe{i}_{j}", [x, .152+j*.016, z], .0033, .0019, WHITE) for j in range(4)]
        wicks.append(rod(f"wick{i}", [x, .134+h, z], [x, .146+h, z], .0018, "#4a423a", round_=1))
        sockets[f"flame{i+1}"] = {"for": "fire", "at": [x, .147+h, z], "size": .008}
    return "Birthday cake with dripping icing, cream rosettes, sugar pearls and eight unlit candles on a plate", [
        layer("Porcelain", "porcelain", plate), layer("Bread", "bread", cake, rough=.7), layer("Sugar", "sugar", icing+dots, rough=.4),
        layer("Wax", "wax", candles, rough=.45), layer("Cotton", "cotton", wicks)], {"mount": "surface", "setting": ["home", "kitchen"], "sockets": sockets}


def heart_shape(n, at, w, depth, c):
    L = w/1.707; q = L/(2*math.sqrt(2))
    return grp(n, [cyl("lobe", [q, q, 0], L/2, depth, c, axis="z", mirror="x"), box("point", [0, 0, 0], [L, L, depth*.98], c, rotate=[0, 0, 45])], at=at)


@piece("invitation")
def invitation():
    # open envelope 17 x 11 cm standing, the card 11 x 14 cm before it
    BL, CRM, PK, BLD, W = "#b4d9d8", "#f3e7c4", "#ecbccb", "#96c2c6", "#f7f1df"
    env = [bx("back", -.125, .045, 0, .11, -.006, -.002, BL, round=.02),
           poly("flap", [(-.124, .108), (.044, .108), (-.028, .176), (-.052, .176)], -.006, -.002, BL, soft=.004),
           poly("lining", [(-.108, .108), (.028, .108), (-.033, .162), (-.047, .162)], -.0028, -.0008, PK),
           poly("side_l", [(-.125, .0), (-.04, .058), (-.125, .11)], -.0028, .0, "#ece0c0"),
           poly("side_r", [(.045, .0), (.045, .11), (-.04, .058)], -.0028, .0, "#ece0c0"),
           poly("bottom", [(-.125, .0), (.045, .0), (-.03, .07), (-.05, .07)], -.0028, .0018, CRM)]
    card = [bx("card", -.052, .052, 0, .142, -.0022, .0022, PK, round=.03),
            bx("top_tint", -.052, .052, .08, .142, -.0024, .0028, BL, round=.03),
            bx("face", -.043, .043, .009, .133, -.0022, .0036, W),
            heart_shape("seal", [0, .074, .0036], .044, .0036, "#d8545f"),
            bx("line1", -.026, .026, .040, .044, .003, .0046, BLD, round=.4), bx("line2", -.018, .018, .028, .032, .003, .0046, BLD, round=.4)]
    return "Open pastel envelope with an invitation card bearing a red heart standing before it", [
        layer("Paper", "paper", [*env, grp("card", card, at=[.045, 0, .0038], rotate=[0, -4, 0])])], {"mount": "surface", "setting": ["home"]}


@piece("greeting_card")
def greeting_card():
    # folded card 12 x 17 cm standing open, heart and two balloons on the front
    W, IN = "#f6f1e3", "#e6dfcd"
    front = [bx("sheet", 0, .12, 0, .17, -.0018, .0018, W)]
    z = .0018
    deco = [heart_shape("heart", [.062, .058, z], .05, .003, "#dd5a62"),
            ball("balloon_a", [.042, .118, z], [.026, .033, .005], TEAL), ball("balloon_b", [.078, .127, z], [.026, .033, .005], ORANGE),
            rod("string_a", [.042, .102, z], [.060, .078, z], .0012, "#8a8478"), rod("string_b", [.078, .111, z], [.062, .078, z], .0012, "#8a8478")]
    for i, (x, y, w, h, c) in enumerate([(.012, .158, .026, .02, ORANGE), (.035, .162, .012, .01, PINK), (.106, .16, .022, .018, TEAL), (.112, .136, .01, .012, ORANGE),
                                         (.01, .014, .024, .022, TEAL), (.03, .009, .014, .01, YELLOW), (.106, .016, .028, .024, PINK), (.09, .007, .012, .008, ORANGE),
                                         (.008, .09, .008, .008, PINK), (.112, .072, .008, .009, YELLOW), (.009, .048, .007, .007, ORANGE), (.11, .1, .007, .007, TEAL)]):
        deco.append(ball(f"dab{i}", [x, y, z], [w, h, .0034], c))
    back = [bx("sheet", 0, .123, 0, .17, -.0018, .0018, IN)]
    return "Folded greeting card standing open, with a heart, two balloons and painted dabs on the front", [
        layer("Paper", "paper", [grp("front", front+deco, at=[-.06, 0, .004], rotate=[0, -9, 0]), grp("back", back, at=[-.06, 0, .002], rotate=[0, 17, 0])])], {"mount": "surface", "setting": ["home"]}


@piece("karaoke_machine")
def karaoke_machine():
    # speaker box 36 x 22 x 14 cm, microphone lying on top, 29 cm
    K, D, M, S_, G = "#24262b", "#383b42", "#aeb3ba", "#c9cdd2", "#6c717a"
    case = [bx("case", -.18, .18, .008, .225, -.07, .07, K, round=.22), bx("speaker_bay", -.158, .158, .028, .142, .056, .09, K, mode="sub", round=.12),
            bx("feet", .11, .145, 0, .014, -.055, .055, D, round=.2, mirror="x")]
    bay = [bx("baffle", -.158, .158, .028, .142, .05, .058, D)]
    for s, n in ((-1, "l"), (1, "r")):
        bay += [torus("rim_"+n, [s*.077, .085, .06], .046, .007, G, axis="z"), torus("fold_"+n, [s*.077, .085, .058], .030, .0045, K, axis="z"),
                ball("dome_"+n, [s*.077, .085, .058], [.034, .034, .018], M)]
    frame = [bx("top_l", -.158, 0, .136, .148, .062, .074, PURPLE, round=.3), bx("top_r", 0, .158, .136, .148, .062, .074, TEAL, round=.3),
             bx("low_l", -.158, 0, .022, .034, .062, .074, BLUE, round=.3), bx("low_r", 0, .158, .022, .034, .062, .074, PINK, round=.3),
             bx("left", -.164, -.152, .022, .148, .062, .0742, "#4fc6cf", round=.3), bx("right", .152, .164, .022, .148, .062, .0742, "#c56cc6", round=.3),
             bx("middle", -.005, .005, .028, .142, .056, .068, "#8c86d8")]
    panel = [bx("strip", -.162, .162, .153, .208, .064, .073, D, round=.15), bx("screen", -.052, .034, .165, .196, .07, .0755, "#4d86c8"),
             cyl("knob_big_l", [-.128, .181, .08], .017, .018, G, axis="z", round=.2), cyl("knob_big_r", [.128, .181, .08], .017, .018, G, axis="z", round=.2),
             cyl("cap_l", [-.128, .181, .09], .008, .006, M, axis="z"), cyl("cap_r", [.128, .181, .09], .008, .006, M, axis="z"),
             cyl("knob_a", [-.084, .181, .076], .009, .012, M, axis="z", round=.2), cyl("knob_b", [.070, .181, .076], .009, .012, M, axis="z", round=.2),
             cyl("button", [.094, .181, .074], .006, .008, RED, axis="z")]
    strap = [bent("strap", [[.175, .175, 0], [.205, .165, 0], [.205, .09, 0], [.175, .075, 0]], .009, D, f=.03)]
    mic = [cyl("handle", [-.008, .247, 0], .018, .21, S_, axis="x", round=.1), cyl("collar_r", [.098, .247, 0], .022, .018, G, axis="x", round=.2),
           cyl("collar_l", [-.108, .247, 0], .022, .018, G, axis="x", round=.2), bx("switch", -.035, .015, .26, .269, -.007, .007, K, round=.3),
           lathe("tail", [0, 0, 0], [[.017, 0], [.02, .02], [.012, .036]], M, rotate=[0, 0, 90]) if False else ball("tail", [-.128, .247, 0], [.04, .037, .037], M)]
    head = [ball("mesh", [.13, .247, 0], [.062, .056, .056], M), torus("band", [.13, .247, 0], .0275, .0035, G, axis="x")]
    cradle = [bx("cradle", .07, .095, .218, .234, -.02, .02, K, round=.2, mirror="x")]
    return "Karaoke speaker box with two speakers in a rainbow frame, control knobs, side strap and a microphone on top", [
        layer("Plastic", "plastic", case+bay+frame+panel+strap+cradle, hollow=True), layer("Steel", "steel", mic+head)], {"setting": ["home"], "mount": "surface"}


run(__file__)
