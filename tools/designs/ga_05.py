"""Quality redo, batch ga_05: accordion, cello, surfboard, slingshot, projector, sledgehammer, coffeemaker, recliner, hovercraft, gas_station.
python tools/designs/ga_05.py <type> [...]  writes candidates/c02.json and c03.json."""
import math, sys
from ga_01 import S, box, cyl, ball, lathe, grp, lin, rad, L, rod, spl, ext, lz, write
from ga_04 import tags_of, scaled


# ================================================================= accordion
def accordion(v):
    D = "everyday/props/instruments/accordion"
    K, K2, K3, IV, IV2, SV, CR, ST = "#33343d", "#4a4b56", "#16161b", "#fffbee", "#e4ddc8", "#b9bcc0", "#d8cdb6", "#6a4632"
    if v == 3: K, K2, K3, ST = "#a81f1c", "#c02b24", "#541210", "#26262b"
    body, bel, pl, leather = [], [], [], []
    TH = 14 if v == 2 else 6            # fan opening, degrees
    X0, X1 = -.065, .035 if v == 2 else .075  # bellows at its foot
    H, DP = .40, .18
    # ---- treble end: grille box with the keyboard at its outer edge
    body += [box("treble", [-.11, .202, 0], [.10, .396, DP], K, round=.12),
             box("treble_rail", [-.063, .20, 0], [.022, .40, DP+.012], K2, round=.3),
             box("key_bed", [-.205, .197, .045], [.10, .372, .08], K, round=.15),
             box("key_cheek", [-.205, .390, .068], [.104, .022, .075], K2, round=.4), box("key_cheek_low", [-.205, .012, .068], [.104, .022, .075], K2, round=.4),
             grp("grille_well", [box("w", [-.11, .205, DP/2], [.066, .33, .014], K3, round=.1)], mode="sub"),
             grp("screws", [cyl("s", [0, y, 0], .006, .006, SV, axis="z", round=.6) for y in (-.16, -.06, .06, .16)], at=[-.063, .20, DP/2+.008])]
    pl += [grp("grille_studs", [box("stud", [0, 0, 0], [.012, .0095, .008], SV, round=.3)], at=[-.11, .205, DP/2-.006], repeat=lin(4, 22, 1, .0155, .0147, 0))]
    n, kh = 20, .345/20
    pl += [box("white_keys", [-.212, .197, .092], [.078, .345, .018], IV, round=.08),
           box("key_gaps", [-.212, .197, .101], [.09, .0022, .008], "#6d675a", mode="sub", repeat=lin(1, n-1, 1, 0, kh, 0))]
    pl += [box(f"black{i}", [-.196, .197-.1725+(i+1)*kh, .104], [.045, .0105, .011], K3, round=.25) for i in range(n-1) if i % 7 not in (2, 6)]
    pl += [grp("switches", [box("tab", [0, 0, 0], [.012, .016, .012], IV2, round=.4)], at=[-.155, .21, DP/2+.001], repeat=lin(1, 5, 1, 0, .024, 0))]
    # ---- bellows: a fan of folds
    N = 13
    c0 = [(X0, .016), (X1, .016)]
    top = lambda f: (X0+f*(X1-X0)+.368*math.tan(math.radians(TH*f)), .384)
    bel += [ext("core", [c0[0], c0[1], top(1), top(0)], -.072, .072, K3, axis="z")]
    for i in range(N):
        f = (i+.5)/N; a = TH*f; w = (X1-X0)/N
        bel.append(grp(f"fold{i}", [box("leaf", [0, .184, 0], [w*.62, .372, DP-.012], K, round=.15),
                                    box("edge", [0, .184, 0], [w*.3, .378, DP-.004], CR if v == 2 else "#e8e2d4", round=.3),
                                    grp("corner", [box("c", [0, 0, DP/2-.006], [w*.66, .016, .012], SV, round=.3)], at=[0, .184, 0], mirror="z", repeat=lin(1, 2, 1, 0, .356, 0))],
                       at=[X0+f*(X1-X0), .016, 0], rotate=[0, 0, -a]))
    # ---- bass end, leaning out with the fan
    bk = [box("bass", [.042, .20, 0], [.088, .40, DP], K, round=.14),
          box("bass_rail", [.006, .20, 0], [.022, .404, DP+.012], K2, round=.3),
          box("plate_well", [.048, .20, DP/2], [.056, .32, .012], K3, mode="sub", round=.2),
          grp("screws", [cyl("s", [0, y, 0], .006, .006, SV, axis="z", round=.6) for y in (-.17, -.05, .07, .17)], at=[.006, .20, DP/2+.008])]
    bp = [box("button_plate", [.048, .20, DP/2-.006], [.052, .312, .008], IV, round=.2)]
    bp += [grp(f"col{c}", [ball("btn", [0, 0, 0], [.0105, .0105, .012], K3 if (c % 2) == 0 else K2)], at=[.030+c*.012, .20+(c-1.5)*.008, DP/2], repeat=lin(1, 15, 1, 0, .0178, 0)) for c in range(4)]
    bk += [box("end_panel", [.086, .20, -.012], [.012, .31, .11], K2, round=.15), box("vent", [.093, .20, -.04], [.006, .012, .045], SV, round=.3, repeat=lin(1, 9, 1, 0, .024, 0))]
    body += [box("end_panel", [-.258, .197, -.025], [.008, .31, .09], K2, round=.15), box("back_panel", [-.11, .20, -DP/2-.001], [.082, .36, .006], K2, round=.2)]
    at = [X1, .024, 0]
    lean = lambda n_, kids: grp(n_, [grp("in", kids, at=[0, -.012, 0])], at=at, rotate=[0, 0, -TH])
    body.append(lean("bass_end", bk)); pl.append(lean("bass_buttons", bp))
    leather.append(lean("bass_strap", [ext("band", [(.09, .05), (.104, .07), (.108, .20), (.104, .31), (.09, .33), (.078, .30), (.078, .08)], -.055, -.005, ST, axis="z", soft=.004),
                                        box("slot", [.085, .19, -.03], [.018, .23, .1], ST, mode="sub", round=.3)]))
    # ---- top clasps, shoulder straps and back pad
    body += [grp("clasps", [box("base", [0, .405, 0], [.028, .014, .045], SV, round=.3), box("loop", [0, .415, 0], [.012, .014, .06], K2, round=.4), cyl("knob", [0, .42, .026], .008, .01, SV, round=.5)], at=[-.10, 0, 0])]
    pl += [grp("air_button", [cyl("b", [-.135, .405, -.02], .009, .014, IV, round=.4)])]
    leather += [box("back_pad", [-.11, .20, -DP/2-.006], [.07, .30, .02], ST, round=.4),
                grp("straps", [box("run", [0, .20, -DP/2-.022], [.030, .33, .012], ST, round=.4),
                               grp("ends", [box("tab", [0, 0, -DP/2-.010], [.034, .045, .03], ST, round=.3), cyl("rivet", [0, 0, -DP/2-.028], .008, .008, SV, axis="z", round=.5)], at=[0, .20, 0], repeat=lin(1, 2, 1, 0, .31, 0))],
                    at=[-.11, 0, 0], repeat=lin(2, 1, 1, .075, 0, 0))]
    mats = {"Lumber": "lumber", "Cardboard": "cardboard", "Plastic": "plastic", "Leather": "leather"}
    write(D, f"c0{v}", "Piano accordion: treble box with upright keyboard and studded grille, " + ("fan-opened bellows of 13 folds, black lacquer" if v == 2 else "bellows nearly square, red lacquer") + ", leaning bass end with a button plate and hand strap, shoulder straps behind.",
          tags_of("accordion", ["squeezebox", "concertina"], mats, mount="held", setting=["festival", "school"]),
          [L("Lumber", [grp("Body", body)], .3), L("Cardboard", bel, .7), L("Plastic", pl, .3), L("Leather", leather, .7)])


# ================================================================= cello
def cello(v):
    D = "everyday/props/instruments/cello"
    A, A2, A3, EB, DK, IV, SV = "#cc6e28", "#a8521e", "#7a3612", "#1d1a1c", "#1a0c06", "#e3c690", "#c3c7cd"
    if v == 3: A, A2, A3 = "#8a3216", "#6b220e", "#4a170a"
    y0 = .10
    def cz(n, x, y, w, h, t, c, **k): return S("cylinder", n, [x, y, 0], [w, t, h], c, rotate=[90, 0, 0], **k)
    def outline(n, o, t, c, z=0, **k):
        return grp(n, [cz("lower", 0, y0+.19, .445+o, .38+o, t, c), cz("upper", 0, y0+.605, .350+o, .30+o, t, c),
                       box("middle", [0, y0+.41, 0], [.34+o, .30, t], c),
                       grp("waist", [cz("bite", .222, y0+.425, .215-o, .19-o, t+.1, c)], mode="sub", mirror="x")], at=[0, 0, z], **k)
    body = [outline("ribs", -.006, .112, A2)]
    body += [grp("plates", [outline("arched", -.022, .24, A), S("sphere", "arch", [0, y0+.38, 0], [.80, 1.20, .178], A, mode="intersect", blend=.006)]),
             outline("belly_edge", .010, .016, A3, z=.058), outline("back_edge", .010, .016, A3, z=-.058)]
    # f holes, purfling on the edge, back centre joint
    fh = grp("f_hole", [cyl("eye_top", [.072, y0+.425, .09], .011, .09, DK, axis="z"), cyl("eye_low", [.118, y0+.285, .09], .014, .09, DK, axis="z"),
                        rod("top", (.072, y0+.425, .09), (.098, y0+.400, .09), .007, DK), box("stem", [.098, y0+.355, .09], [.012, .10, .09], DK, round=.4),
                        rod("low", (.098, y0+.310, .09), (.118, y0+.285, .09), .007, DK), box("nick", [.098, y0+.358, .09], [.032, .006, .09], DK)], mode="sub", mirror="x")
    body += [fh, box("back_joint", [0, y0+.38, -.09], [.004, .72, .05], A3, mode="sub")]
    # neck, fingerboard, pegbox, scroll
    top = y0+.755
    body += [ext("heel", [(-.056, top-.055), (.07, top-.055), (.07, top+.04), (-.056, top+.005)], -.028, .028, A, soft=.008),
             ext("neck", [(.040, top-.02), (.105, top-.02), (.105, top+.28), (.066, top+.28)], -.022, .022, A, soft=.009),
             ext("pegbox", [(.052, top+.27), (.116, top+.27), (.094, top+.395), (.046, top+.385)], -.029, .029, A, soft=.007),
             box("pegbox_slot", [0, top+.325, .112], [.024, .10, .045], DK, mode="sub", round=.2),
             grp("scroll", [cyl("disc", [0, 0, 0], .043, .044, A, axis="x", round=.35), cyl("eye", [0, 0, 0], .016, .072, A, axis="x", round=.5),
                            grp("turn", [cyl("o", [0, 0, 0], .032, .02, A2, axis="x"), cyl("i", [0, .004, 0], .024, .04, A2, axis="x", mode="sub")], at=[.026, 0, 0], mode="sub", mirror="x")], at=[0, top+.425, .060]),
             rod("throat", (0, top+.37, .070), (0, top+.41, .056), .022, A)]
    body += [grp("pegs", [rod("shaft", (.0, y, .076), (s*.062, y, .076), .0075, EB), cyl("collar", [s*.040, y, .076], .014, .008, EB, axis="x", round=.4),
                          S("sphere", "head", [s*.076, y, .076], [.028, .05, .024], EB)], ) for y, s in ((top+.285, 1), (top+.315, -1), (top+.345, 1), (top+.373, -1))]
    nut = top+.268
    body += [ext("fingerboard", [(-.034, y0+.43), (.034, y0+.43), (.022, nut+.005), (-.022, nut+.005)], .104, .120, EB, axis="z", soft=.004),
             ext("board_root", [(.040, y0+.66), (.108, y0+.70), (.108, top+.02), (.040, top+.01)], -.016, .016, A2),
             box("nut", [0, nut+.008, .112], [.046, .012, .028], EB, round=.2),
             # bridge
             ext("bridge", [(-.052, y0+.318), (.052, y0+.318), (.052, y0+.338), (-.052, y0+.338)], .075, .128, IV, axis="z"),
             ext("bridge_crown", [(-.052, .10), (.052, .10), (.030, .152), (-.030, .152)], y0+.320, y0+.336, IV, axis="y", soft=.003),
             grp("bridge_heart", [cyl("h", [0, y0+.328, .117], .010, .06, A3, axis="y")], mode="sub"),
             ext("tailpiece", [(-.016, y0+.115), (.016, y0+.115), (.036, y0+.265), (-.036, y0+.265)], .108, .126, EB, axis="z", soft=.007),
             grp("tuners", [box("t", [x, y0+.243, .130], [.008, .024, .012], EB, round=.4) for x in (-.021, -.007, .007, .021)]),
             rod("gut", (0, y0+.13, .115), (0, y0+.008, .062), .008, EB),
             rod("saddle", (-.03, y0+.022, .066), (.03, y0+.022, .066), .008, EB),
             cyl("end_button", [0, y0-.006, 0], .024, .045, EB, round=.3), cyl("collar_end", [0, y0-.032, 0], .017, .016, A3, round=.3)]
    steel = [rod("pin", (0, .008, 0), (0, y0-.02, 0), .008, SV), lathe("tip", [0, .016, 0], [[0, -.016], [.012, .004], [.011, .016]], SV)]
    for i, x in enumerate((-1.5, -.5, .5, 1.5)):
        z = .154 - .004*abs(x)
        steel += [rod(f"lower{i}", (x*.014, y0+.255, .128), (x*.015, y0+.328, z), .0028, SV), rod(f"upper{i}", (x*.015, y0+.328, z), (x*.009, nut+.008, .128), .0028, SV),
                  rod(f"peg_run{i}", (x*.009, nut+.008, .128), (x*.006, nut+.03+.02*i, .086), .0028, SV)]
    write(D, f"c0{v}", "Cello upright on its endpin: waisted body with arched plates, overhanging edges and f holes, ebony fingerboard and tailpiece, maple bridge, four strings, pegbox with four pegs and a scroll.",
          tags_of("cello", ["violoncello", "big violin"], {"Wood": "wood", "Steel": "steel"}, setting=["school", "theatre"]),
          [L("Wood", [grp("Body", body)], .35), L("Steel", steel, .3, 1)])


def smooth(P, n=3):
    """Catmull-Rom points through P (tuples of any length), n pieces per span."""
    Q = [P[0]]+list(P)+[P[-1]]
    f = lambda a, b, c, d, t: .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
    return [tuple(round(f(*col, i/n), 4) for col in zip(*Q[k:k+4])) for k in range(len(P)-1) for i in range(n)]+[tuple(P[-1])]


# ================================================================= surfboard
def surfboard(v):
    D = "everyday/props/toys/surfboard"
    W, RD, YL, BL, BL2, FN, BR, SD = "#f4efe2", "#e2574c", "#f4cf5e", "#3fb1bd", "#8fd3d0", "#26272c", "#8a5a3c", "#dcc084"
    half = [(-1.0, .145), (-.82, .197), (-.52, .245), (-.12, .265), (.26, .248), (.58, .192), (.82, .112), (.95, .048), (1.0, .012)]
    half = smooth(half, 2)
    plan = half + [(x, -z) for x, z in half[::-1]]
    def shape(n, grow, c, **k):
        return grp(n, [ext("plan", plan, -.06, .06, c, axis="y"),
                       box("swallow", [-1.02, 0, 0], [.15, .3, .15], c, rotate=[0, 45, 0], mode="sub"),
                       S("sphere", "rails", [0, 0, 0], [2.34, .078+grow, .70+grow], c, mode="intersect")], **k)
    def band(n, pts, c):
        kids = []
        pts = smooth(pts, 4)
        for i, ((x0, z0, w0), (x1, z1, w1)) in enumerate(zip(pts, pts[1:])):
            a = math.degrees(math.atan2(-(z1-z0), x1-x0)); w = (w0+w1)/2
            kids += [box(f"run{i}", [(x0+x1)/2, 0, (z0+z1)/2], [math.hypot(x1-x0, z1-z0), .2, w], c, rotate=[0, a, 0]), cyl(f"join{i}", [x1, 0, z1], w/2, .2, c)]
        return grp(n, [grp("path", kids), shape("clip", .004, c, mode="intersect")])
    board = [shape("core", 0, W),
             band("red", [(-1.1, 0, .068), (1.1, 0, .068)], RD),
             grp("pins", [band("yellow", [(-1.1, .061, .05), (1.1, .061, .05)], YL)]), grp("pins2", [band("yellow", [(-1.1, -.061, .05), (1.1, -.061, .05)], YL)]),
             band("blue_left", [(-1.0, .125, .085), (-.6, .135, .10), (-.2, .112, .05), (.2, .14, .085), (.55, .165, .045), (.85, .12, .008)], BL),
             band("blue_right", [(-1.0, -.125, .075), (-.65, -.155, .12), (-.3, -.19, .075), (.05, -.135, .05), (.4, -.103, .035), (.75, -.098, .012)], BL),
             band("swell_left", [(-.45, .185, .012), (-.1, .175, .032), (.3, .195, .012)], BL2),
             band("swell_right", [(-.9, -.185, .012), (-.62, -.19, .034), (-.4, -.225, .012)], BL2),
             box("leash_well", [-.91, .05, 0], [.035, .05, .035], "#b9b2a2", mode="sub", round=.6)]
    def fin(n, x, z, c, k=1.0):
        prof = [(.095, -.02), (.062, .062), (.012, .112), (-.045, .14), (-.115, .148), (-.085, -.02)]
        return grp(n, [ext("blade", [(a*k, b*k) for a, b in prof], -.012, .012, c, axis="z", soft=.008),
                       cyl("rake", [-.155*k, .055*k, 0], .083*k, .2, c, axis="z", mode="sub"),
                       box("base", [0, .001, 0], [.17*k, .016, .038], c, round=.6)], at=[x, .033, z])
    fins = [fin("left", -.66, .165, FN), fin("right", -.66, -.165, FN), fin("centre", -.82, 0, BR, .9)]
    mats = {"Foam": "foam", "Plastic": "plastic"}
    if v == 2:
        layers = [L("Foam", [grp("Board", board, at=[0, .04, 0])], .3), L("Plastic", [grp("Fins", fins, at=[0, .04, 0])], .35)]
        about = "Fish surfboard lying deck down as on a bench: swallow tail, domed rails, red pin line, yellow and wavy blue stripes, three swept fins up."
    else:
        mats["Sand"] = "sand"
        stand = lambda n, k: grp(n, k, at=[0, 1.06, 0], rotate=[90, 0, 90])
        sand = [lathe("mound", [0, .07, 0], [[.42, -.07], [.37, -.035], [.26, .02], [.14, .062], [.0, .075]], SD),
                grp("ripples", [box("r", [0, .1, 0], [1, .12, .014], "#c9ac6c")], mode="seam", blend=.012, rotate=[0, 25, 0])]
        layers = [L("Foam", [stand("Board", board)], .3), L("Plastic", [stand("Fins", fins)], .35), L("Sand", sand, .9)]
        about = "Fish surfboard planted tail first in a sand mound, fin side forward, red, yellow and blue stripes."
    write(D, f"c0{v}", about, tags_of("surfboard", ["surf board"], mats, setting=["harbour"]), layers)


# ================================================================= slingshot
def chain(n, pts, r, c, k=5, **kw):
    q = smooth(pts, k)
    return grp(n, [rod(f"l{i}", a, b, r, c) for i, (a, b) in enumerate(zip(q, q[1:]))], **kw)
def slingshot(v):
    D = "everyday/props/toys/slingshot"
    W, W2, W3, TAN, TAN2, RB, LE, LE2 = "#cf935c", "#9c6438", "#573218", "#e2c184", "#c29d62", "#d9b06a", "#7a4a2c", "#4e2d18"
    tipL, tipR = (-.050, .200), (.064, .186)
    if v == 2:
        rough = [grp("limbs", [spl("handle", [(.002, .014, 0, .018), (0, .034, 0, .0155), (0, .064, 0, .0128), (.001, .096, 0, .019)], W),
                               spl("left", [(.001, .092, 0, .018), (-.022, .114, 0, .0145), (-.042, .144, 0, .0122), (-.048, .175, 0, .0115), (-.050, .194, 0, .0115)], W),
                               spl("right", [(.001, .092, 0, .018), (.027, .114, 0, .0145), (.048, .140, 0, .0122), (.058, .165, 0, .0115), (.063, .181, 0, .0115)], W),
                               ball("crotch", [.001, .101, 0], [.036, .03, .022], W, blend=.008),
                               box("faces", [0, .1, 0], [.3, .3, .0225], W, mode="intersect", blend=.005)])]
    else:
        def arm(n, pts): return ext(n, pts, -.0105, .0105, W, axis="z", soft=.005)
        rough = [grp("limbs", [arm("handle", [(-.016, .004), (.016, .004), (.013, .05), (.020, .10), (-.020, .10), (-.013, .05)]),
                               arm("left_low", [(-.020, .086), (.006, .10), (-.032, .150), (-.056, .142)]), arm("left_up", [(-.056, .138), (-.033, .142), (-.039, .196), (-.062, .196)]),
                               arm("right_low", [(-.006, .10), (.020, .086), (.062, .134), (.040, .148)]), arm("right_up", [(.040, .136), (.062, .130), (.076, .182), (.053, .188)])])]
        tipL, tipR = (-.051, .196), (.064, .186)
    wood = rough + [cyl("hole", [.001, .026, 0], .0062, .08, W3, axis="z", mode="sub", blend=.002),
                    grp("grain", [rod("g1", (-.007, .045, .0115), (-.004, .085, .0115), .0011, W2), rod("g2", (.006, .05, .0115), (.007, .098, .0115), .0011, W2),
                                  rod("g3", (.004, .10, .0115), (.028, .125, .0115), .0011, W2), rod("g4", (-.004, .102, .0115), (-.028, .128, .0115), .0011, W2),
                                  rod("g5", (-.005, .05, -.0115), (-.003, .09, -.0115), .0011, W2), rod("g6", (.007, .046, -.0115), (.006, .08, -.0115), .0011, W2)], mode="sub")]
    cloth = []
    for n, (x, y), a in (("left", tipL, 7), ("right", tipR, -26)):
        wood.append(grp(f"cap_{n}", [cyl("cap", [0, -.002, 0], .0122, .020, W2, round=.3), cyl("ring", [0, .0085, 0], .007, .005, W, mode="sub")], at=[x, y, 0], rotate=[0, 0, a]))
        cloth.append(grp(f"wrap_{n}", [cyl("band", [0, 0, 0], .0142, .015, TAN, round=.3), box("turns", [0, 0, 0], [.04, .0012, .04], TAN2, mode="sub", repeat=lin(1, 2, 1, 0, .0046, 0))],
                         at=[x+(.0025 if n == "left" else -.007), y-.019, 0], rotate=[0, 0, a]))
    lx, ly = tipL[0]+.0025, tipL[1]-.019; rx, ry = tipR[0]-.007, tipR[1]-.019
    pl, pr = (.018, .074, -.060), (.082, .072, -.060)
    rubber = [chain("band_left", [(lx, ly, -.012), (-.028, .160, -.040), (-.010, .128, -.052), (.004, .097, -.059), pl], .0036, RB),
              chain("band_right", [(rx, ry, -.012), (.078, .146, -.028), (.093, .118, -.044), (.093, .090, -.056), pr], .0036, RB)]
    leather = [grp("pouch", [cyl("outer", [0, 0, 0], .049, .008, LE, axis="z", round=.25), cyl("inner", [0, .003, 0], .028, .1, LE, axis="z", mode="sub"),
                             box("below", [0, -.045, 0], [.078, .048, .1], LE, mode="intersect", round=.08)], at=[.05, .1, -.060]),
               grp("stitch", [cyl("o", [0, 0, 0], .042, .004, LE2, axis="z"), cyl("i", [0, 0, 0], .040, .1, LE2, axis="z", mode="sub"),
                              box("below", [0, -.045, 0], [.066, .040, .1], LE2, mode="intersect")], at=[.05, .1, -.0558])]
    for n, (x, y, z) in (("l", (.018, .0745, -.060)), ("r", (.082, .0725, -.060))):
        leather.append(grp(f"tie_{n}", [box("tab", [0, 0, 0], [.012, .011, .012], LE2, round=.5)], at=[x, y-.004, z]))
    write(D, f"c0{v}", "Forked wooden slingshot, " + ("turned from rounded limbs with flat faces" if v == 2 else "sawn from plank with straight facets") + ", hole in the grip, capped prongs with cloth whipping, two flat rubber bands to a curved leather pouch behind.",
          tags_of("slingshot", ["sling shot", "catapult"], {"Wood": "wood", "Cloth": "cloth", "Rubber": "rubber", "Leather": "leather"}, mount="held", setting=["home", "school"]),
          [L("Wood", wood, .5), L("Cloth", cloth, .9), L("Rubber", rubber, .6), L("Leather", leather, .7)])


# ================================================================= projector
def projector(v):
    D = "everyday/props/tech/projector"
    W, W2, W3, DK, DK2, K, SV, GL, GL2 = "#e8e9ea", "#c4c7cb", "#8a8f96", "#3b3e44", "#54585f", "#141519", "#a9aeb5", "#1e3a78", "#4f7fd0"
    if v == 3: W, W2, W3 = "#50555e", "#3c4048", "#23262b"
    pl, glass, rub = [], [], []
    BW, BD, Y0, Y1 = .36, .26, .086, .190
    lx, ly = .045, (Y0+Y1)/2
    zf = BD/2
    if v == 2:
        pl += [box("body", [0, (Y0+Y1)/2, 0], [BW, Y1-Y0, BD], W, round=.16)]
        pl += [box("base_band", [0, Y0-.008, 0], [BW-.004, .026, BD-.004], DK2, round=.3)]
    else:
        pl += [grp("body", [ext("plan", [(-.18, -.09), (-.14, -.13), (.14, -.13), (.18, -.09), (.18, .09), (.14, .13), (-.14, .13), (-.18, .09)], Y0, Y1, W, axis="y", soft=.022)]),
               box("base_band", [0, Y0-.008, 0], [BW-.06, .026, BD-.04], DK2, round=.3)]
    pl += [grp("parting", [box("p", [0, Y0+.020, 0], [BW+.05, .004, BD+.05], W2)], mode="seam", blend=.004),
           grp("top_panel", [box("t", [-.01, Y1, -.015], [.23, .05, .16], W2, round=.15)], mode="seam", blend=.003),
           # front vent: dark well with slats
           box("vent_well", [-.108, ly+.004, zf], [.094, .070, .030], K, mode="sub", round=.1),
           box("vent_slat", [-.108, ly+.004, zf-.009], [.096, .0056, .014], W, repeat=lin(1, 6, 1, 0, .0118, 0)),
           box("vent_post", [-.108, ly+.004, zf-.009], [.007, .070, .016], W),
           # side vents
           box("side_vent", [BW/2, ly+.002, .012], [.028, .0065, .15], K, mode="sub", repeat=lin(1, 5, 1, 0, .0135, 0)),
           box("side_vent_l", [-BW/2, ly+.002, .012], [.028, .0065, .15], K, mode="sub", repeat=lin(1, 5, 1, 0, .0135, 0)),
           box("front_port", [.138, ly+.014, zf], [.030, .016, .014], K, mode="sub", round=.2), box("sensor", [.138, ly-.016, zf], [.012, .012, .006], DK, round=.8),
           # back ports
           box("back_well", [0, ly-.004, -zf], [.30, .058, .012], W3, mode="sub", round=.1),
           grp("ports", [box("hdmi", [-.10, 0, 0], [.026, .011, .012], K, round=.15), box("hdmi2", [-.062, 0, 0], [.026, .011, .012], K, round=.15), box("usb", [-.022, 0, 0], [.018, .010, .012], "#2b5fb8", round=.1),
                         cyl("av", [.015, 0, 0], .008, .014, "#c9a23a", axis="z"), cyl("audio", [.040, 0, 0], .008, .014, K, axis="z"),
                         box("power", [.11, 0, 0], [.046, .032, .014], K, round=.25), cyl("pin1", [.10, 0, -.007], .0035, .006, SV, axis="z"), cyl("pin2", [.12, 0, -.007], .0035, .006, SV, axis="z")], at=[0, ly-.004, -zf+.006]),
           # lens: collar, black barrel, silver ring, focus ribs
           lathe("barrel", [lx, ly, zf+.010], [[.054, -.016], [.054, .006], [.050, .010], [.049, .022]], DK, rotate=[90, 0, 0]),
           grp("silver", [cyl("o", [0, 0, 0], .0515, .007, SV, axis="z", round=.4), cyl("i", [0, 0, 0], .040, .1, SV, axis="z", mode="sub")], at=[lx, ly, zf+.032]),
           cyl("lens_bore", [lx, ly, zf+.035], .040, .040, K, axis="z", mode="sub"),
           grp("inner_ring", [cyl("o", [0, 0, 0], .037, .010, K, axis="z"), cyl("i", [0, 0, 0], .029, .1, K, axis="z", mode="sub")], at=[lx, ly, zf+.018]),
           cyl("lens_back", [lx, ly, zf+.010], .041, .012, K, axis="z"),
           # top controls
           grp("dials", [cyl("well", [0, Y1, 0], .030, .010, W3, mode="sub"), cyl("dial", [0, Y1-.004, 0], .025, .010, SV, round=.3), box("grip", [0, Y1+.001, 0], [.036, .006, .008], W2, round=.4)], at=[.115, 0, -.04]),
           grp("dial_l", [cyl("well", [0, Y1, 0], .022, .008, W3, mode="sub"), cyl("button", [0, Y1-.003, 0], .017, .009, W2, round=.3)], at=[-.12, 0, .055]),
           grp("keys", [cyl("key", [0, 0, 0], .009, .008, W3, round=.5)], at=[-.035, Y1, -.02], repeat=lin(4, 1, 1, .026, 0, 0)),
           grp("led", [cyl("l", [0, 0, 0], .006, .007, "#3fd06a", round=.6)], at=[.03, Y1+.0005, .04])]
    glass += [ball("front_element", [lx, ly, zf+.018], [.068, .068, .030], GL), ball("glint", [lx-.012, ly+.012, zf+.0305], [.018, .018, .007], GL2)]
    if v == 2:
        pl += [box("tray", [0, .020, 0], [BW-.01, .018, BD-.005], DK, round=.3), grp("posts", [cyl("post", [.145, .050, .095], .009, .050, K), cyl("collar", [.145, .034, .095], .014, .012, DK2, round=.3), cyl("top_collar", [.145, .066, .095], .013, .010, DK2, round=.3)], mirror="xz"),
               box("lift_block", [.02, .050, .095], [.040, .046, .030], DK, round=.15), cyl("lift_screw", [.02, .050, .112], .008, .010, SV, axis="z", round=.4)]
        rub += [cyl("foot", [.145, .0065, .095], .015, .013, K, round=.3, mirror="xz")]
    else:
        pl += [grp("legs", [cyl("stem", [.12, .045, .07], .010, .045, DK), cyl("nut", [.12, .058, .07], .017, .012, DK2, round=.3)], mirror="xz")]
        rub += [cyl("foot", [.12, .012, .07], .021, .024, K, round=.45, mirror="xz")]
    write(D, f"c0{v}", "Video projector: " + ("white case on a lifted tray with four posts" if v == 2 else "graphite case with cut corners on four adjustable feet") + ", deep glass lens with metal ring, slatted front vent, side louvres, port bay behind, top dials and keys.",
          tags_of("projector", ["movie projector", "beamer"], {"Plastic": "plastic", "Clear_glass": "clear_glass", "Rubber": "rubber"}, mount="surface", setting=["school", "office"], hollow=("Plastic",)),
          [L("Plastic", pl, .4), L("Clear_glass", glass, .05), L("Rubber", rub, .9)])


# ================================================================= sledgehammer
def sledgehammer(v):
    D = "everyday/props/tools/sledgehammer"
    ST, ST2, ST3, HI, W, W2, RB = "#908a85", "#706c69", "#4a4746", "#beb8b1", "#cc9158", "#9a6636", "#2a2a2e"
    HY = .84
    end = ext("end", [(.028, -.031), (.046, -.040), (.090, -.040), (.099, -.032), (.099, .032), (.090, .040), (.046, .040), (.028, .031)], -.040, .040, ST, soft=.004, mirror="z")
    head = [grp("block", [end, box("waist", [0, 0, 0], [.064, .064, .074], ST2),
                          box("chamfers", [0, 0, 0], [.094, .094, .3], ST2, rotate=[0, 0, 45], mode="intersect", blend=.003)]),
            grp("face", [box("f", [0, 0, .0985], [.052, .052, .005], HI, round=.1), box("c", [0, 0, .0985], [.063, .063, .02], HI, rotate=[0, 0, 45], mode="intersect")], mirror="z"),
            grp("dents", [ball("d0", [.040, .016, .062], .010, ST3), ball("d1", [-.028, .041, .078], .012, ST3), ball("d2", [-.041, -.012, -.058], .009, ST3), ball("d3", [.014, -.042, -.080], .011, ST3),
                          ball("d4", [.041, -.022, -.074], .008, ST3)], mode="sub", blend=.003),
            box("wedge", [0, .047, 0], [.006, .014, .030], HI, round=.1)]
    head = scaled(head, 1.32)
    wood = [grp("shaft", [lathe("turned", [0, .44, 0], [[.027, -.44], [.036, -.425], [.035, -.39], [.026, -.35], [.022, -.24], [.0215, .05], [.0235, .24], [.027, .33], [.027, .455]], W),
                          box("oval", [0, .44, 0], [.047, 1.2, .09], W, mode="intersect", blend=.008)]),
            box("eye_end", [0, .897, 0], [.036, .016, .052], W2, round=.5),
            grp("grain", [rod("g1", (.0225, .10, .006), (.0222, .42, .002), .0014, W2), rod("g2", (.0225, .28, -.009), (.0232, .60, -.006), .0014, W2),
                          rod("g3", (-.0225, .16, -.004), (-.022, .50, .006), .0014, W2), rod("g4", (-.0225, .45, .008), (-.024, .68, .010), .0014, W2)], mode="sub"),
            cyl("butt_ring", [0, .004, 0], .015, .006, W2, mode="sub")]
    guard = [grp("collar", [lathe("sleeve", [0, .77, 0], [[.0245, -.035], [.030, -.022], [.031, .030]], RB), box("oval", [0, .77, 0], [.054, .14, .09], RB, mode="intersect", blend=.008)])]
    def place(n, kids, hd=False):
        g = grp(n, [grp("head_at", kids, at=[0, HY, 0])] if hd else kids)
        if v == 2: return grp(n+"_lying", [g], at=[-HY/2, .036, 0], rotate=[0, 0, -88.85])
        return grp(n+"_stood", [g], at=[0, HY+.053, 0], rotate=[180, 0, 0])
    write(D, f"c0{v}", "Sledgehammer " + ("lying on its head and knob" if v == 2 else "stood on its head, handle up") + ": forged octagon head with a waist, polished striking faces and dents, wedged eye, oval hickory handle with a flared knob and a rubber overstrike collar.",
          tags_of("sledgehammer", ["sledge hammer", "big hammer", "maul"], {"Steel": "steel", "Wood": "wood", "Rubber": "rubber"}, mount="held", setting=["workshop"]),
          [L("Steel", [place("head", head, True)], .45, .8), L("Wood", [place("handle", wood)], .55), L("Rubber", [place("guard", guard)], .9)])


# ================================================================= coffeemaker
def coffeemaker(v):
    D = "everyday/props/kitchen/coffeemaker"
    K, K2, K3, SV, SV2, GL, GL2, RD = "#3d4048", "#50545d", "#1d1f24", "#c4c7cc", "#8d9096", "#a9c4cc", "#8fb0ba", "#e0342a"
    if v == 3: K, K2 = "#e6dfcc", "#cfc6ae"
    cz = .025
    def yext(n, pts, y0, y1, c, soft=.006): return ext(n, pts, y0, y1, c, axis="y", soft=soft)
    def half_round(r, zc, zb, x=0): return [(x-r, zb)]+[(x+r*math.cos(math.radians(a)), zc+r*math.sin(math.radians(a))) for a in range(180, -1, -20)]+[(x+r, zb)]
    black = [yext("base", half_round(.106, cz, -.11), 0, .052, K, .012),
             yext("tower", [(-.138, -.125), (.10, -.125), (.112, -.11), (.112, -.062), (.10, -.052), (-.126, -.052), (-.138, -.064)], 0, .345, K, .008),
             box("tower_lid", [-.013, .353, -.0885], [.244, .022, .072], K2, round=.4),
             yext("bridge", [(-.082, -.07), (.082, -.07), (.066, cz), (-.066, cz)], .235, .338, K, .006),
             cyl("under_ring", [0, .221, cz], .083, .020, K3, round=.25), cyl("spout", [0, .205, cz], .024, .018, K3, round=.3),
             # lid of the brew basket
             lathe("lid", [0, .347, cz], [[.097, -.016], [.0985, -.006], [.094, .004], [.07, .013], [0, .016]], K),
             box("thumb", [0, .347, cz+.096], [.04, .014, .022], K2, round=.5),
             grp("lid_line", [cyl("o", [0, .358, cz], .066, .03, K3), cyl("i", [0, .358, cz], .062, .1, K3, mode="sub")], mode="seam", blend=.003),
             # water window on the tower, left of the jug
             box("window_well", [-.112, .20, -.052], [.030, .20, .014], K3, mode="sub", round=.4),
             box("window", [-.112, .20, -.0575], [.022, .19, .006], GL2, round=.5),
             grp("marks", [box("m", [0, 0, 0], [.014, .0035, .006], SV, round=.3)], at=[-.107, .20, -.0535], repeat=lin(1, 7, 1, 0, .024, 0)),
             box("switch_bezel", [-.112, .058, -.050], [.030, .044, .010], K3, round=.4), box("switch", [-.112, .058, -.045], [.018, .030, .012], RD, round=.4),
             cyl("hotplate", [0, .0545, cz], .074, .008, K3, round=.3),
             grp("back_vents", [box("slot", [.0, .0, -.125], [.12, .007, .012], K3, repeat=lin(1, 6, 1, 0, .017, 0))], at=[0, .09, 0], mode="sub"),
             box("cord_boss", [.05, .03, -.126], [.035, .025, .016], K3, round=.3),
             box("back_panel", [-.013, .235, -.126], [.19, .16, .008], K2, round=.1), grp("back_screws", [cyl("s", [.085, 0, -.13], .007, .006, SV2, axis="z", round=.4)], at=[-.013, .235, 0], mirror="x"),
             grp("feet", [cyl("f", [.08, .004, -.085], .014, .012, K3, round=.3)], mirror="x")]
    steel = []
    if v == 2:
        steel += [lathe("drum", [0, .281, cz], [[.078, -.052], [.0815, -.046], [.094, .050], [.094, .052]], SV),
                  grp("drum_band", [cyl("o", [0, .322, cz], .10, .004, SV2), cyl("i", [0, .322, cz], .0905, .02, SV2, mode="sub")], mode="seam", blend=.003)]
    else:
        steel += [lathe("funnel", [0, .281, cz], [[.050, -.052], [.058, -.040], [.078, -.005], [.094, .040], [.096, .052]], SV),
                  grp("flutes", [box("f", [0, 0, 0], [.006, .08, .006], SV2)], at=[0, .28, cz], repeat=rad(18, .088), mode="seam", blend=.003)]
    steel += [grp("base_ring", [yext("o", half_round(.109, cz, -.05), .013, .040, SV, .004), yext("i", half_round(.103, cz, -.07), -.1, .2, SV, 0)], )]
    steel[-1]["children"][1]["mode"] = "sub"
    glass = [lathe("carafe", [0, .13, cz], [[.062, -.0715], [.072, -.064], [.078, -.035], [.077, -.010], [.068, .018], [.055, .038], [.052, .052], [.056, .062]], GL)]
    jug = [grp("collar", [cyl("o", [0, .178, cz], .059, .022, K, round=.2), cyl("i", [0, .178, cz], .051, .05, K3, mode="sub")]),
           cyl("lid", [0, .191, cz], .052, .012, K, round=.4), cyl("lid_knob", [0, .198, cz], .022, .008, K2, round=.5),
           box("lip", [0, .184, cz+.058], [.030, .010, .018], K, round=.4),
           grp("handle", [ext("outer", [(.052, .166), (.052, .190), (.108, .190), (.132, .168), (.128, .100), (.104, .072), (.070, .070), (.070, .092), (.100, .092)], cz-.012, cz+.012, K, axis="z", soft=.006)]),
           grp("band", [cyl("o", [0, .082, cz], .0793, .012, K, round=.2), cyl("i", [0, .082, cz], .073, .05, K, mode="sub")])]
    # the handle: a bent bar, not a filled plate
    jug[4] = grp("handle", [box("top", [.080, .180, cz], [.062, .017, .024], K, round=.4), box("grip", [.118, .132, cz], [.019, .100, .026], K, round=.5),
                            box("shoulder", [.111, .175, cz], [.030, .018, .024], K, round=.5, rotate=[0, 0, -38]), box("foot", [.096, .085, cz], [.052, .014, .022], K, round=.4)])
    mats = {"Plastic": "plastic", "Steel": "steel", "Clear_glass": "clear_glass", "Plastic_jug": "plastic"}
    t = tags_of("coffeemaker", ["coffee machine", "coffee pot"], mats, mount="surface", setting=["kitchen"], hollow=("Clear_glass", "Plastic"),
                parts={"jug": {"layers": ["Clear_glass", "Plastic_jug"], "joint": "loose"}})
    t["sockets"] = {"coffee": {"for": "water", "at": [0, .136, cz], "size": .13}}
    write(D, f"c0{v}", "Drip coffee maker: " + ("black body with a brushed steel brew drum" if v == 2 else "cream body with a fluted steel filter funnel") + ", water tank behind with a level window and red switch, steel-banded base with hot plate, glass jug with lid and bent handle.",
          t, [L("Plastic", black, .35), L("Steel", steel, .3, .9), L("Clear_glass", glass, .05), L("Plastic_jug", jug, .35)])


# ================================================================= recliner
def recliner(v):
    D = "everyday/props/furniture/recliner"
    C, C2, C3, SE, WD, WD2 = "#b98b66", "#a87b59", "#80593f", "#5a3e2c", "#3a2a22", "#231915"
    if v == 3: C, C2, C3, SE = "#3f6f76", "#376269", "#24454a", "#1f3b40"
    def pad(n, at, size, c=C, r=.6, **k): return box(n, at, size, c, round=r, **k)
    def seam(n, kids, **k): return grp(n, kids, mode="seam", blend=.011, **k)
    # ---- arms: upholstered side boxes with a pillow on top
    arm = [ext("side", [(-.36, .07), (.34, .07), (.37, .10), (.37, .56), (.30, .60), (-.36, .60)], .262, .455, C2, soft=.035),
           seam("side_panel", [box("p", [.455, .32, .0], [.1, .40, .56], C3, round=.1)]),
           grp("pillow", [pad("top", [.362, .625, .03], [.235, .15, .74], C, .75), pad("nose", [.362, .600, .335], [.215, .17, .17], C, .9, blend=.04),
                          seam("welt", [box("w", [.362, .652, .02], [.150, .09, .68], C2, round=.3)])])]
    body = [grp("arms", arm, mirror="x")]
    body += [box("chassis", [0, .235, -.04], [.54, .31, .60], C3, round=.1),
             box("rear_skirt", [0, .34, -.34], [.56, .52, .09], C2, round=.2),
             grp("seat", [pad("cushion", [0, .435, .085], [.525, .155, .60], C, .55), pad("front_roll", [0, .430, .33], [.52, .15, .14], C, .9, blend=.04),
                          seam("piping", [box("p", [0, .44, .10], [.45, .4, .50], C3, round=.1)])])]
    # ---- back: tilted, with wings, tufted lumbar and a head pillow
    back = [pad("shell", [0, .34, -.075], [.63, .74, .13], C2, .5),
            grp("wings", [pad("wing", [.268, .33, .0], [.135, .66, .17], C, .7, rotate=[0, -12, 0]), pad("shoulder", [.250, .60, .0], [.15, .22, .17], C, .9, blend=.05)], mirror="x"),
            grp("lumbar", [pad("cushion", [0, .235, .022], [.45, .34, .17], C, .65),
                           grp("channel", [rod("mid", (-.30, .255, .118), (.30, .255, .118), .012, C3)], mode="sub", blend=.03),
                           grp("pleats", [rod("p", (.075, .235, .108), (.090, .165, .108), .005, C3), rod("q", (.075, .275, .108), (.090, .345, .108), .005, C3)], mode="sub", blend=.02, mirror="x")]),
            grp("head", [pad("pillow", [0, .575, .048], [.53, .245, .20], C, .85), pad("lip", [0, .505, .078], [.48, .08, .12], C, .9, blend=.03),
                         seam("welt", [box("w", [0, .590, .05], [.45, .15, .5], C3, round=.5)])]),
            seam("back_lines", [box("l", [0, .28, -.16], [.44, .52, .1], C3, round=.05)])]
    body.append(grp("back", back, at=[0, .42, -.235], rotate=[-11, 0, 0]))
    wood = [lathe("swivel", [0, .025, -.02], [[.31, -.025], [.315, -.008], [.29, .006], [.20, .014], [.19, .025]], WD),
            cyl("neck", [0, .065, -.02], .19, .04, WD2),
            box("frame", [0, .085, -.02], [.70, .03, .60], WD2, round=.3),
            grp("lever", [cyl("plate", [.458, .41, .06], .030, .016, WD2, axis="x", round=.4), rod("bar", (.475, .41, .06), (.475, .29, .15), .014, WD2), box("grip", [.482, .285, .156], [.03, .085, .042], WD, round=.6, rotate=[-37, 0, 0])])]
    if v == 2:
        body += [grp("footrest", [pad("board", [0, .215, .305], [.515, .28, .09], C2, .3), pad("lower", [0, .185, .345], [.505, .19, .09], C, .5), pad("upper", [0, .325, .345], [.51, .13, .115], C, .85),
                                  seam("stitch", [box("s", [0, .165, .39], [.60, .10, .1], C3)])])]
    else:
        body += [grp("footrest", [pad("board", [0, 0, 0], [.515, .09, .34], C2, .45), pad("cushion", [0, .045, .005], [.49, .09, .30], C, .8),
                                  seam("stitch", [box("s", [0, .08, 0], [.60, .1, .10], C3)])], at=[0, .345, .55], rotate=[10, 0, 0]),
                 box("front_skirt", [0, .24, .27], [.53, .30, .05], C2, round=.3)]
        wood += [grp("linkage", [rod("low", (.19, .12, .23), (.19, .30, .56), .016, WD2), rod("high", (.19, .28, .23), (.19, .31, .44), .016, WD2), rod("strut", (.19, .14, .26), (.19, .30, .42), .012, WD2)], mirror="x")]
    write(D, f"c0{v}", "Plush recliner on a swivel base: pillow-topped arms, high back with wings, tufted lumbar and head pillow, " + ("closed two-part footrest" if v == 2 else "footrest raised on its links") + ", side lever.",
          tags_of("recliner", ["armchair", "lazy chair", "reclining chair"], {"Cloth": "cloth", "Wood": "wood"}, setting=["home"], hollow=("Cloth",)),
          [L("Cloth", body, .95), L("Wood", wood, .45)])


# ================================================================= hovercraft
def hovercraft(v):
    D = "vehicles/props/vehicles/hovercraft"
    W, W2, W3, RB, RB2, K, G, G2, GL, SE = "#eceded", "#c9ccd0", "#9ea3a9", "#565c66", "#464b54", "#1b1d21", "#70767e", "#50555c", "#3c5468", "#8c4a32"
    if v == 3: W, W2, W3, SE = "#f0a41c", "#c9861a", "#8b8f96", "#2e2f33"
    half = [(0, 2.62), (.62, 2.45), (1.00, 2.02), (1.10, 1.20), (1.12, 0), (1.10, -1.75), (.98, -2.28), (.58, -2.47), (0, -2.50)]
    path = smooth(half, 6)
    loop = path+[(-x, z) for x, z in path[::-1]][1:]
    # ---- skirt: a fat bag on the outline with fingers under it
    rubber = [grp("bag", [rod(f"t{i}", (a[0], .43, a[1]), (b[0], .43, b[1]), .235, RB) for i, (a, b) in enumerate(zip(loop, loop[1:]))]),
              ext("core", [(x*.93, z*.95) for x, z in smooth(half, 2)]+[(-x*.93, z*.95) for x, z in smooth(half, 2)[::-1]][1:-1], .16, .50, K, axis="y")]
    fingers, acc, step = [], .0, .19
    for i, (a, b) in enumerate(zip(loop, loop[1:])):
        dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz)
        while acc < l:
            x, z = a[0]+dx*acc/l, a[1]+dz*acc/l; yaw = math.degrees(math.atan2(-dz, dx))
            nx, nz = -dz/l, dx/l
            if nx*x+nz*z < 0: nx, nz = -nx, -nz
            fingers.append(grp(f"finger{len(fingers)}", [box("lobe", [0, 0, 0], [.165, .50, .25], RB if len(fingers) % 2 else RB2, round=.85)], at=[x+nx*.125, .25, z+nz*.125], rotate=[0, yaw, 0]))
            acc += step
        acc -= l
    rubber += fingers
    # ---- hull deck
    def plan(n, k, y0, y1, c, soft, **kw):
        q = smooth(half, 2)
        return ext(n, [(x*k, z*k) for x, z in q]+[(-x*k, z*k) for x, z in q[::-1]][1:-1], y0, y1, c, axis="y", soft=soft, **kw)
    pl = [plan("deck", .955, .50, .80, W, .07),
          grp("deck_line", [plan("l", .87, .60, .9, W3, 0)], mode="seam", blend=.018),
          grp("side_slots", [box("slot", [.98, .76, -.2], [.09, .10, .62], K, round=.4), box("slot2", [.98, .76, -1.15], [.09, .07, .28], K, round=.4)], mirror="x", mode="sub"),
          grp("cleats", [box("foot", [.93, .815, 1.35], [.05, .05, .14], G2, round=.3), rod("horn", (.93, .845, 1.24), (.93, .845, 1.46), .022, G2),
                         box("foot2", [.95, .815, -1.45], [.05, .05, .14], G2, round=.3), rod("horn2", (.95, .845, -1.56), (.95, .845, -1.34), .022, G2)], mirror="x")]
    glass, seats = [], []
    if v == 2:
        side = [(-.85, .76), (1.98, .76), (1.93, .94), (1.22, 1.50), (.95, 1.58), (-.70, 1.60), (-.85, 1.48)]
        ang = math.degrees(math.atan2(1.93-1.22, 1.50-.94)); ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        mz, my = 1.575, 1.22
        cab = [ext("side", side, -.80, .80, W, soft=.09),
               ext("front", [(-.80, .5), (.80, .5), (.80, 1.02), (.64, 1.62), (-.64, 1.62), (-.80, 1.02)], -1.0, 2.1, W, axis="z", soft=.05, mode="intersect"),
               ext("nose_plan", [(-.80, -.9), (.80, -.9), (.80, 1.25), (.55, 1.85), (.25, 2.02), (-.25, 2.02), (-.55, 1.85), (-.80, 1.25)], 0, 2, W, axis="y", soft=.08, mode="intersect"),
               grp("screen_wells", [box("w", [.33, my, mz], [.54, .66, .12], K, round=.12)], mode="sub", rotate=[0, 0, 0])]
        cab[-1] = grp("screen_wells", [box("w", [.305, my, mz], [.52, .66, .13], K, round=.15, rotate=[-ang, 0, 0])], mirror="x", mode="sub")
        cab += [grp("side_wells", [box("a", [.75, 1.24, .72], [.16, .40, .46], K, round=.2), box("b", [.75, 1.27, .12], [.16, .38, .52], K, round=.2), box("c", [.75, 1.27, -.50], [.16, .38, .46], K, round=.2),
                                   box("q", [.73, 1.17, 1.20], [.2, .24, .22], K, round=.2)], mirror="x", mode="sub"),
                grp("door_line", [box("d", [.8, 1.1, -.50], [.3, .80, .56], W3, round=.05)], mirror="x", mode="seam", blend=.015),
                grp("roof_line", [box("r", [0, 1.6, .15], [1.0, .2, 1.25], W3, round=.1)], mode="seam", blend=.015)]
        glass += [grp("screen", [box("g", [.305, my-.05*sa, mz-.05*ca], [.54, .68, .03], GL, round=.1, rotate=[-ang, 0, 0])], mirror="x"),
                  grp("sides", [box("a", [.685, 1.24, .72], [.04, .42, .48], GL), box("b", [.69, 1.27, .12], [.04, .40, .54], GL), box("c", [.69, 1.27, -.50], [.04, .40, .48], GL),
                                box("q", [.65, 1.17, 1.20], [.04, .26, .24], GL)], mirror="x")]
        pl += [grp("cabin", cab),
               # roof gear
               lathe("dome", [0, 1.66, -.35], [[.21, -.08], [.21, -.02], [.17, .05], [0, .09]], G), cyl("dome_ring", [0, 1.60, -.35], .24, .05, W3, round=.3),
               grp("searchlight", [cyl("post", [0, 1.62, .55], .05, .12, G2), cyl("can", [0, 1.71, .57], .09, .20, G, axis="z", round=.3), cyl("lens", [0, 1.71, .68], .07, .03, "#f5ecc0", axis="z", round=.4)], at=[-.22, 0, 0]),
               grp("horn", [cyl("post", [0, 1.62, .25], .04, .10, G2), lz("trumpet", 0, 1.68, [(.035, .14), (.04, .32), (.085, .46)], G2)], at=[.24, 0, 0]),
               cyl("mast", [.45, 1.75, -.66], .028, .36, G2), ball("mast_tip", [.45, 1.94, -.66], .08, "#d63a2a")]
        seats += [box("bench", [0, .86, -1.05], [1.0, .14, .34], SE, round=.4), box("back", [0, 1.05, -.89], [1.0, .32, .09], SE, round=.4)]
        fans = [("left", -.68), ("right", .68)]; FR, FY, FZ = .64, 1.56, -1.78
    else:
        pl += [grp("coaming", [plan("o", .70, .75, 1.02, W, .06), plan("i", .60, .7, 1.2, W2, 0, mode="sub")]),
               box("bow_hatch", [0, .82, 1.95], [.7, .08, .45], W2, round=.3), box("console", [0, 1.02, .75], [.8, .45, .3], W3, round=.25),
               grp("wheel", [cyl("o", [0, 0, 0], .17, .04, K, axis="z", round=.4), cyl("i", [0, 0, 0], .12, .2, K, axis="z", mode="sub"), box("spoke", [0, 0, 0], [.30, .03, .03], K)], at=[.18, 1.24, .55], rotate=[-25, 0, 0]),
               rod("column", (.18, 1.1, .72), (.18, 1.24, .55), .03, K)]
        glass += [box("screen", [0, 1.40, .90], [1.05, .40, .04], "#9cc2d0", round=.1, rotate=[-22, 0, 0])]
        pl += [grp("screen_posts", [rod("p", (.53, 1.0, 1.02), (.53, 1.60, .82), .04, W3)], mirror="x")]
        for n, z in (("front", .05), ("rear", -.75)):
            seats.append(grp(f"seat_{n}", [box("base", [0, .90, 0], [1.05, .22, .42], SE, round=.35), box("back", [0, 1.17, -.20], [1.05, .42, .11], SE, round=.45, rotate=[-8, 0, 0])], at=[0, 0, z]))
        fans = [("main", 0)]; FR, FY, FZ = .96, 1.82, -1.70
    steel = {}
    for name, x in fans:
        duct = [cyl("o", [0, 0, 0], FR, .60, W, axis="z", round=.14), cyl("i", [0, 0, 0], FR-.11, .9, W2, axis="z", mode="sub"),
                grp("band", [cyl("o", [0, 0, .06], FR+.1, .06, W3, axis="z"), cyl("i", [0, 0, .06], FR-.004, .2, W3, axis="z", mode="sub")], mode="seam", blend=.015)]
        pl += [grp(f"duct_{name}", duct, at=[x, FY, FZ]),
               grp(f"stator_{name}", [box("h", [0, 0, -.19], [2*FR-.12, .06, .07], G, round=.3), box("vs", [0, 0, -.19], [.06, 2*FR-.12, .07], G, round=.3),
                                      cyl("axle", [0, 0, -.14], .07, .14, G2, axis="z", round=.2),
                                      grp("rudders", [box("vane", [FR*.34, 0, -.34], [.05, 1.7*FR, .24], W2, round=.3)], mirror="x"),
                                      box("tiller", [0, FR*.86, -.29], [FR*.8, .05, .12], G, round=.3)], at=[x, FY, FZ]),
               ext(f"pylon_{name}", [(x-.34, .76), (x+.34, .76), (x+.22, FY-FR+.08), (x-.22, FY-FR+.08)], FZ-.22, FZ+.22, W, axis="z", soft=.05),
               box(f"filler_{name}", [x+.15*FR, FY+FR+.01, FZ-.05], [.10, .07, .16], "#9a6a3a", round=.4)]
        fan = [cyl("hub", [0, 0, 0], .14, .14, W2, axis="z", round=.2), lathe("spinner", [0, 0, .13], [[.11, -.07], [.09, .01], [0, .09]], W, rotate=[90, 0, 0])]
        L_ = FR-.22
        for k in range(6):
            fan.append(grp(f"blade{k}", [box("b", [0, .10+L_/2, 0], [.17*FR/.64, L_, .045], G, round=.45, rotate=[0, 28, 0])], rotate=[0, 0, 60*k+15]))
        steel[name] = grp(f"fan_{name}", fan, at=[x, FY, FZ-.01])
    pl += [grp("nose_lamps", [cyl("base", [.55, .815, 2.0], .13, .05, G2, round=.3), ball("lamp", [.55, .85, 2.0], [.19, .12, .19], K)], mirror="x"),
           grp("tail_lamps", [box("house", [.70, .72, -2.34], [.18, .10, .08], K, round=.3), box("lens", [.70, .72, -2.385], [.12, .06, .03], "#d63a2a", round=.4)], mirror="x")]
    mats = {"Rubber": "rubber", "Plastic": "plastic", "Leather": "leather", "Clear_glass": "clear_glass"}
    parts, layers = {}, [L("Rubber", rubber, .85), L("Plastic", pl, .4), L("Leather", seats, .7), L("Clear_glass", glass, .05)]
    for name, x in fans:
        ln = f"Steel_fan_{name}"; mats[ln] = "steel"; layers.append(L(ln, [steel[name]], .35, .8))
        parts[f"fan_{name}"] = {"layers": [ln], "joint": "spin", "pivot": [x, FY, FZ-.01], "axis": [0, 0, 1]}
    write(D, f"c0{v}", "Hovercraft: finger skirt under a fat rubber bag, white deck, " + ("enclosed cabin with raked windscreen and side windows, roof gear, two ducted fans" if v == 2 else "open cockpit with windscreen and two bench seats, one big ducted fan") + " with rudder vanes astern.",
          tags_of("hovercraft", ["hover craft", "hover boat"], mats, mount="water", parts=parts, setting=["harbour"], hollow=("Rubber", "Plastic")), layers)


# ================================================================= gas station
def gas_station(v):
    D = "everyday/architecture/buildings/gas_station"
    CR, CR2, CR3, PV, PV2, FR, FR2, GL, K, G, RD = "#e9e2d0", "#cfc5ac", "#a89e88", "#908d87", "#c6c1b4", "#4a4d53", "#2c2e33", "#6d93a6", "#24262a", "#9aa0a6", "#c23a30"
    ACC = RD if v == 3 else CR2
    ground, walls, pl, steel, glass, sign = [], [], [], [], [], []
    # ---- forecourt, islands
    ground += [box("forecourt", [0, .06, -.15], [12.6, .12, 9.4], PV, round=.01),
               grp("joints", [box("jx", [0, .12, -.15], [.035, .06, 9.6], "#76736e", repeat=lin(5, 1, 1, 2.1, 0, 0)), box("jz", [0, .12, -.15], [12.8, .06, .035], "#76736e", repeat=lin(1, 1, 4, 0, 0, 2.2))], mode="sub")]
    if v == 2: CX, CZ, CW, CD, posts, pumps, IX, IW = -1.2, 1.2, 9.4, 6.0, [(-2.5, 1.9), (1.3, 1.9)], [(-3.8, 1.9), (0, 1.9)], -1.35, 7.2
    else:      CX, CZ, CW, CD, posts, pumps, IX, IW = 0, 1.4, 10.4, 5.4, [(-3.2, 1.6), (3.2, 1.6)], [(-1.6, 1.6), (1.6, 1.6)], 0, 8.6
    iz = posts[0][1]
    ground += [box("island", [IX, .19, iz], [IW, .16, 1.25], PV2, round=.12), box("island_step", [IX, .14, iz], [IW+.18, .06, 1.43], CR3, round=.1)]
    for i, (x, z) in enumerate(posts):
        steel += [box(f"column{i}", [x, 2.42, z], [.42, 4.45, .42], CR, round=.06), box(f"column_base{i}", [x, .40, z], [.54, .30, .54], CR3, round=.1),
                  box(f"column_cap{i}", [x, 4.40, z], [.56, .14, .56], CR2, round=.1)]
    steel += [cyl("rear_post", [CX+CW/2-.7, 2.35, CZ-CD/2+.35], .09, 4.5, FR)]
    # ---- canopy: soffit, stepped fascia, sunk lamp panels, roof
    y = 4.45
    pl += [grp("canopy", [box("soffit", [CX, y+.09, CZ], [CW-.30, .18, CD-.30], CR2, round=.04), box("fascia", [CX, y+.56, CZ], [CW, .72, CD], CR, round=.025),
                          box("crown", [CX, y+.93, CZ], [CW+.14, .14, CD+.14], CR, round=.15),
                          box("roof_tray", [CX, y+1.06, CZ], [CW-.35, .24, CD-.35], CR2, mode="sub", round=.05),
                          grp("band", [box("b", [CX, y+.36, CZ], [CW+.2, .09, CD+.2], ACC)], mode="seam", blend=.03),
                          box("lamp_well", [CX, y, CZ], [1.0, .12, .55], "#fff6cf", mode="sub", repeat=lin(3, 1, 2, CW/3.3, 0, CD/2.4))])]
    pl += [box("stripe", [CX, y+.55, CZ+s_*(CD/2+.005)], [CW-.05, .16, .03], ACC, round=.2) for s_ in (1, -1)]
    pl += [box("stripe_side", [CX+s_*(CW/2+.005), y+.55, CZ], [.03, .16, CD-.05], ACC, round=.2) for s_ in (1, -1)]
    pl += [grp("roof_kit", [box("unit", [0, 0, 0], [.9, .32, .7], G, round=.08), cyl("fan", [0, .17, 0], .26, .06, FR, round=.2)], at=[CX-2.0, y+1.08, CZ-.8])]
    # ---- pumps
    for i, (x, z) in enumerate(pumps):
        face = [box("screen_bezel", [0, 1.50, .29], [.58, .44, .05], FR, round=.12), box("screen", [0, 1.52, .315], [.46, .28, .02], GL, round=.08),
                box("panel", [0, 1.03, .28], [.62, .38, .05], G, round=.12), grp("keys", [box("k", [0, 0, 0], [.055, .05, .03], FR2, round=.3)], at=[-.13, 1.03, .31], repeat=lin(3, 4, 1, .075, .072, 0)),
                box("card_slot", [.16, 1.09, .31], [.14, .04, .03], FR2), box("receipt", [.16, .96, .31], [.12, .09, .03], CR, round=.2),
                box("lower_well", [0, .52, .28], [.60, .46, .04], CR2, round=.1)]
        side = [box("holster", [.425, 1.18, 0], [.09, .40, .26], FR, round=.2), box("nozzle", [.49, 1.24, .02], [.09, .16, .11], RD if i == 0 else "#2f7a4a", round=.35),
                rod("spout", (.50, 1.30, .04), (.46, 1.44, .10), .028, G), spl("hose", [(.46, .55, -.05, .035), (.62, .42, .02, .035), (.66, .75, .05, .035), (.52, 1.15, .02, .035)], K),
                box("hose_boss", [.415, .55, -.05], [.07, .10, .12], FR, round=.3)]
        pl += [grp(f"pump{i}", [box("plinth", [0, .33, 0], [.86, .14, .58], FR, round=.15), box("body", [0, 1.10, 0], [.80, 1.45, .52], CR, round=.08),
                                box("head", [0, 1.92, 0], [.90, .24, .60], CR, round=.2), box("head_stripe", [0, 1.92, 0], [.92, .08, .62], RD, round=.1), box("neck", [0, 1.81, 0], [.74, .06, .46], FR),
                                grp("front", face), grp("back", face, rotate=[0, 180, 0]), grp("sides", side, mirror="x")], at=[x, 0, z])]
    # ---- bollards, bin
    ends = [IX-IW/2+.22, IX+IW/2-.22]
    steel += [grp(f"bollard{i}", [cyl("post", [0, .70, 0], .11, .92, G, round=.25), cyl("collar", [0, .98, 0], .125, .09, RD, round=.2), cyl("cap", [0, 1.17, 0], .085, .07, FR, round=.5)], at=[x, 0, iz]) for i, x in enumerate(ends)]
    px, pz = posts[0]
    steel += [grp("bin", [cyl("can", [0, .66, 0], .24, .80, G, round=.12), cyl("lid", [0, 1.09, 0], .27, .10, FR, round=.4), box("mouth", [0, .93, .23], [.22, .09, .1], K, mode="sub")], at=[px+.56, 0, pz])]
    # ---- kiosk
    if v == 2: KX, KZ, KW, KD = 2.9, -2.6, 5.6, 3.3
    else:      KX, KZ, KW, KD = 0, -2.9, 7.0, 3.0
    fz, H = KZ+KD/2, 3.25
    bays = [(-KW*.33, 1.5), (KW*.33, 1.5)]
    wells = [box(f"win{i}", [KX+bx, 1.88, fz], [w, 1.75, .34], FR2) for i, (bx, w) in enumerate(bays)]
    wells += [box("door_well", [KX, 1.32, fz], [1.20, 2.40, .34], FR2), box("side_win_r", [KX+KW/2, 1.88, KZ+.1], [.34, 1.75, 2.0], FR2), box("side_win_l", [KX-KW/2, 2.05, KZ], [.34, 1.0, 1.3], FR2),
              box("back_door", [KX-1.5, 1.22, KZ-KD/2], [1.0, 2.20, .14], CR3), box("back_win", [KX+1.3, 2.15, KZ-KD/2], [1.2, .7, .24], FR2)]
    walls += [box("pad", [KX, .17, KZ+.12], [KW+.5, .14, KD+.6], PV2, round=.1),
              box("block", [KX, .14+H/2, KZ], [KW, H, KD], CR, round=.01),
              box("skirt", [KX, .52, KZ], [KW+.08, .62, KD+.08], CR2, round=.02),
              box("parapet", [KX, H+.38, KZ], [KW+.30, .55, KD+.30], CR, round=.04), box("coping", [KX, H+.68, KZ], [KW+.42, .11, KD+.42], CR2, round=.2),
              box("roof_well", [KX, H+.84, KZ], [KW-.25, .5, KD-.25], CR3, mode="sub", round=.02),
              grp("openings", wells, mode="sub"),
              grp("shadow_gap", [box("g", [KX, H+.08, KZ], [KW+.6, .06, KD+.6], CR3)], mode="seam", blend=.03)]
    for i, (bx, w) in enumerate(bays):
        glass.append(box(f"pane{i}", [KX+bx, 1.88, fz-.12], [w+.04, 1.79, .06], GL))
        steel.append(grp(f"frame{i}", [box("top", [0, .86, 0], [w, .08, .10], FR), box("bottom", [0, -.86, 0], [w, .10, .16], FR), box("mid", [0, .35, 0], [w, .06, .09], FR),
                                       box("up", [0, 0, 0], [.07, 1.75, .09], FR, repeat=lin(3, 1, 1, w/2-.035, 0, 0))], at=[KX+bx, 1.88, fz-.07]))
    glass += [box("door_glass", [KX, 1.35, fz-.12], [1.22, 2.42, .06], GL), box("side_glass_r", [KX+KW/2-.12, 1.88, KZ+.1], [.06, 1.79, 2.04], GL),
              box("side_glass_l", [KX-KW/2+.12, 2.05, KZ], [.06, 1.04, 1.34], GL), box("back_glass", [KX+1.3, 2.15, KZ-KD/2+.08], [1.24, .74, .05], GL)]
    steel += [grp("door", [box("jamb", [.56, 0, 0], [.09, 2.40, .11], FR, mirror="x"), box("head", [0, 1.16, 0], [1.2, .09, .11], FR), box("transom", [0, .74, 0], [1.2, .07, .10], FR),
                           box("kick", [0, -1.06, 0], [1.2, .28, .09], FR), box("middle", [0, -.27, 0], [.07, 1.95, .09], FR), rod("pull", (.16, -.35, .10), (.16, .12, .10), .028, G),
                           grp("pull_feet", [box("f", [0, 0, 0], [.04, .04, .07], G)], at=[.16, -.115, .065], repeat=lin(1, 2, 1, 0, .40, 0))], at=[KX, 1.34, fz-.08]),
              grp("side_bars", [box("v", [0, 0, 0], [.10, 1.75, .07], FR, repeat=lin(1, 1, 3, 0, 0, .66)), box("h", [0, .35, 0], [.10, .06, 2.0], FR), box("s", [0, -.88, 0], [.18, .10, 2.0], FR)], at=[KX+KW/2-.08, 1.88, KZ+.1]),
              box("side_sill_l", [KX-KW/2+.03, 1.53, KZ], [.14, .08, 1.36], FR), box("side_mull_l", [KX-KW/2+.08, 2.05, KZ], [.09, 1.0, .06], FR),
              grp("back_hardware", [cyl("knob", [-1.18, 1.2, -.03], .045, .08, G, axis="z", round=.5), box("step", [-1.5, .24, -.12], [1.2, .12, .34], FR)], at=[KX, 0, KZ-KD/2+.07])]
    steel += [grp("roof_units", [box("ac", [0, 0, 0], [1.1, .45, .8], G, round=.08), cyl("fan", [0, .23, 0], .28, .06, FR, round=.2), cyl("vent", [1.0, .05, .3], .13, .55, G, round=.2), cyl("vent_cap", [1.0, .35, .3], .20, .10, FR, round=.4)], at=[KX-.9, H+.82, KZ-.3])]
    # ---- blank price totem
    sx, sz = (-5.6, 3.6) if v == 2 else (5.6, 3.4)
    sign += [box("foot", [sx, .22, sz], [1.0, .2, .45], FR, round=.15), box("leg", [sx-.3, .8, sz], [.12, 1.1, .16], G), box("leg2", [sx+.3, .8, sz], [.12, 1.1, .16], G),
             box("panel", [sx, 2.05, sz], [1.0, 1.7, .24], CR, round=.08), box("cap", [sx, 2.93, sz], [1.08, .16, .30], RD, round=.3)]
    for s_ in (1, -1):
        sign += [box("field", [sx, y_, sz+s_*.125], [.82, .34, .04], FR, round=.15) for y_ in (1.45, 1.90, 2.35)]
    layers = [L("Concrete", ground, .9), L("Concrete_kiosk", walls, .85), L("Plastic", pl, .4), L("Steel", steel, .35, .7), L("Clear_glass", glass, .08), L("Steel_sign", sign, .4, .5)]
    mats = {"Concrete": "concrete", "Concrete_kiosk": "concrete", "Plastic": "plastic", "Steel": "steel", "Clear_glass": "clear_glass", "Steel_sign": "steel"}
    write(D, f"c0{v}", "Filling station: flat canopy with stepped fascia and sunk lamps on square columns, double-sided fuel pumps with hoses on a raised island, bollards, bin, glazed kiosk with parapet and blank price totem" + (", kiosk off to the right." if v == 2 else ", symmetric with a red band."),
          tags_of("gas_station", ["petrol station", "filling station", "fuel station"], mats, setting=["street"], hollow=("Concrete_kiosk", "Plastic", "Steel", "Steel_sign")), layers)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        for v in (2, 3):
            globals()[n](v)
