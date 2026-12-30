"""Grow sheet 19, rows 3 and 4: kitchen things and games."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

SURF = {"mount": "surface"}


def rrect(n, w, d, y0, y1, r, c, at=(0, 0), **k):
    """Plate or block with rounded corners in plan."""
    x, z = at
    return grp(n, [bx("a", x-w/2, x+w/2, y0, y1, z-d/2+r, z+d/2-r, c), bx("b", x-w/2+r, x+w/2-r, y0, y1, z-d/2, z+d/2, c)]
               + [cyl(f"c{i}", [x+sx*(w/2-r), (y0+y1)/2, z+sz*(d/2-r)], r, y1-y0, c) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))], **k)


@piece("cake_stand")
def cake_stand():
    # 30 cm plate, 11 cm stand, glass dome with knob: 29 cm in all
    W = "#f1eee7"; G = "#dce8ec"
    stand = [lathe("foot", [0, 0, 0], [[.072, 0], [.075, .007], [.062, .018], [.034, .036], [.025, .062], [.030, .084], [.060, .096]], W),
             lathe("plate", [0, 0, 0], [[.058, .093], [.146, .100], [.152, .106], [.150, .114], [.140, .116]], W),
             cyl("well", [0, .116, 0], .128, .008, W, mode="sub")]
    dome = [grp("bell", [lathe("out", [0, 0, 0], [[.126, .111], [.126, .165], [.119, .200], [.096, .228], [.055, .243], [.012, .247]], G),
                         lathe("in", [0, 0, 0], [[.121, .100], [.121, .165], [.114, .198], [.092, .223], [.052, .238], [.010, .242]], G, mode="sub")]),
            cyl("neck", [0, .251, 0], .010, .014, G, round=.2), ball("knob", [0, .272, 0], .038, G)]
    return "Cake stand 30 cm with a glass dome, knob on top", [layer("Porcelain", "porcelain", stand), layer("Clear_glass_dome", "clear_glass", dome)], {**SURF, "setting": ["kitchen"], "parts": {"dome": part(["Clear_glass_dome"], "loose")}}


@piece("bread_box")
def bread_box():
    # roll-top bread bin 42 cm wide, 26 cm deep, 20 cm high
    C, D, S_ = "#e8e3d4", "#cfc9b8", "#b9bdc0"
    def profile(n, x0, x1, g, c):
        L, m = x1-x0, (x0+x1)/2
        return grp(n, [bx("low", x0, x1, max(0, -g), .062, -.137-g, .13+g, c),
                       grp("front", [cyl("f", [m, .055, -.012], .142+g, L, c, axis="x"), bx("fk", x0-.01, x1+.01, .050, .3, -.02, .3, c, mode="intersect")]),
                       grp("rear", [cyl("r", [m, .115, -.055], .082+g, L, c, axis="x"), bx("rk", x0-.01, x1+.01, .108, .3, -.3, -.047, c, mode="intersect")]),
                       bx("mid", x0, x1, .045, .197+g, -.06, -.006, c), bx("back", x0, x1, .045, .121, -.137-g, -.045, c)])
    ends = [grp("end", [profile("e", .192, .210, .004, C), profile("field", .205, .23, -.014, C) | {"mode": "sub"}]),
            grp("end2", [profile("e", -.210, -.192, .004, C), profile("field", -.23, -.205, -.014, C) | {"mode": "sub"}])]
    shellb = grp("shell", [profile("o", -.195, .195, 0, C), profile("i", -.19, .19, -.012, D) | {"mode": "sub"},
                           bx("mouth", -.19, .19, .040, .25, .01, .2, D, mode="sub")])
    def arc(n, r0, r1, w, c, z0=.015):
        return grp(n, [cyl("o", [0, .055, -.012], r1, w, c, axis="x"), cyl("i", [0, .055, -.012], r0, w+.1, c, axis="x", mode="sub"),
                       bx("k", -.3, .3, .046, .3, z0, .3, c, mode="intersect")])
    door = [arc("door", .130, .138, .382, C), bx("lip", -.191, .191, .040, .060, .118, .1275, C, round=.2)]
    handle = [rod("bar", [-.045, .083, .146], [.045, .083, .146], .0055, S_, round_=1), rod("leg", [.038, .083, .146], [.038, .083, .120], .0045, S_, mirror="x")]
    return "Bread box with a roll-top door and bar handle", [layer("Steel", "steel", [*ends, shellb], finish="painted", hollow=True), layer("Steel_door", "steel", door, finish="painted"),
            layer("Stainless_steel", "stainless_steel", handle)], {**SURF, "setting": ["kitchen"], "parts": {"door": part(["Steel_door", "Stainless_steel"], "hinge", [0, .055, -.012], [-1, 0, 0])}}


@piece("spice_rack")
def spice_rack():
    # round two-tier carousel 19 cm across, 28 cm high, sixteen lidded jars of spice
    M, G = "#b4aea4", "#dde9ec"
    frame = [lathe("base", [0, 0, 0], [[.092, 0], [.096, .006], [.092, .016], [.084, .018]], M),
             cyl("middle", [0, .1195, 0], .088, .009, M, round=.2), lathe("top", [0, 0, 0], [[.086, .226], [.094, .230], [.092, .238], [.060, .244]], M),
             cyl("post", [0, .125, 0], .026, .23, M), lathe("finial", [0, 0, 0], [[.016, .242], [.013, .254], [.027, .262], [.026, .272], [.010, .278]], M)]
    def ring8(n, y, kids): return grp(n, [grp("one", kids, at=[0, y, 0], repeat=rad(8, .064))], rotate=[0, 22.5, 0])
    glass, caps, spice = [], [], {}
    hues = ["#c8983c", "#a85a2a", "#8a7a3a", "#b4402a"]
    for t, y in enumerate((.018, .124)):
        glass.append(ring8(f"jars{t}", y, [cyl("foot", [0, .006, 0], .0215, .012, G, round=.2), cyl("shoulder", [0, .067, 0], .0215, .012, G, round=.3)]))
        caps.append(ring8(f"caps{t}", y, [cyl("cap", [0, .0805, 0], .0205, .019, M, round=.15), cyl("neck", [0, .072, 0], .0175, .006, M)]))
        for j in range(8):
            a = math.radians(22.5+45*j); h = hues[(j+t*2) % 4]
            spice.setdefault(h, []).append(cyl(f"fill{t}{j}", [.064*math.sin(a), y+.0365, .064*math.cos(a)], .0208, .053, h, round=.08))
    return "Spice carousel: two tiers of eight glass jars with steel caps, knob on top", [layer("Stainless_steel", "stainless_steel", frame+caps), layer("Clear_glass", "clear_glass", glass),
            layer("Spice", "spice", [s for v in spice.values() for s in v])], {**SURF, "setting": ["kitchen"]}


@piece("egg_cup")
def egg_cup():
    # porcelain egg cup, 5 cm across, 6.5 cm high, empty
    W = "#f2efe8"
    cup = grp("cup", [lathe("body", [0, 0, 0], [[.022, 0], [.0235, .004], [.020, .008], [.0105, .015], [.0088, .021], [.0115, .026], [.019, .0295], [.0238, .036], [.0262, .044], [.027, .054], [.0268, .065]], W),
                      lathe("hollow", [0, 0, 0], [[.006, .033], [.0165, .036], [.0215, .043], [.0235, .052], [.0238, .065], [.0242, .072]], W, mode="sub")])
    return "Egg cup on a turned foot, empty", [layer("Porcelain", "porcelain", [cup])], {**SURF, "setting": ["kitchen"]}


@piece("egg_timer")
def egg_timer():
    # sand glass in a turned wooden stand, 9 cm across, 16 cm high
    W, G, SA = "#b07a48", "#dbe8ec", "#eee6d2"
    discs = [lathe("foot", [0, 0, 0], [[.043, 0], [.046, .004], [.046, .012], [.042, .016]], W), lathe("head", [0, 0, 0], [[.042, .144], [.046, .148], [.046, .156], [.043, .160]], W)]
    post = [[.0048, .014], [.0036, .03], [.0045, .062], [.0032, .066], [.0055, .072], [.0032, .076], [.0052, .080], [.0032, .084], [.0055, .088], [.0032, .094], [.0045, .098], [.0036, .130], [.0048, .146]]
    posts = [lathe(f"post{i}", [x, 0, z], post, W) for i, (x, z) in enumerate(((.036, 0), (-.036, 0), (0, -.036)))]
    out = [[.022, .015], [.028, .028], [.027, .045], [.017, .062], [.0055, .076], [.0050, .080], [.0055, .084], [.017, .098], [.027, .115], [.028, .132], [.022, .145]]
    inn = [[max(r-.0022, .0022), h] for r, h in out]; inn[0][1] = .019; inn[-1][1] = .141
    glass = [grp("bulbs", [lathe("o", [0, 0, 0], out, G), lathe("i", [0, 0, 0], inn, G, mode="sub")])]
    sand = [lathe("low", [0, 0, 0], [[.0202, .018], [.0260, .029], [.0255, .037], [.012, .048], [.001, .053]], SA),
            lathe("up", [0, 0, 0], [[.0025, .083], [.015, .097], [.0245, .112], [.0250, .114]], SA), cyl("stream", [0, .068, 0], .0018, .036, SA)]
    return "Egg timer: hourglass with sand between two wooden discs and three turned posts", [layer("Wood", "lumber", discs+posts, finish="varnished"), layer("Clear_glass", "clear_glass", glass), layer("Sand", "sand", sand)], {**SURF, "setting": ["kitchen"]}


@piece("gravy_ladle")
def gravy_ladle():
    # ladle 29 cm: bowl 8.5 cm resting on the table, flat handle rising to the side
    M = "#c3c7ca"
    bowl = grp("bowl", [lathe("o", [0, 0, 0], [[.018, 0], [.035, .007], [.045, .020], [.049, .037], [.0495, .046]], M),
                        lathe("i", [0, 0, 0], [[.016, .0048], [.032, .010], [.0415, .022], [.045, .037], [.0455, .056]], M, mode="sub")], at=[-.100, 0, 0])
    A_, B_, C_ = (-.056, .034), (.012, .122), (.128, .208)
    d = 2*(A_[0]*(B_[1]-C_[1])+B_[0]*(C_[1]-A_[1])+C_[0]*(A_[1]-B_[1])); q = [x*x+y*y for x, y in (A_, B_, C_)]
    ox = (q[0]*(B_[1]-C_[1])+q[1]*(C_[1]-A_[1])+q[2]*(A_[1]-B_[1]))/d; oy = (q[0]*(C_[0]-B_[0])+q[1]*(A_[0]-C_[0])+q[2]*(B_[0]-A_[0]))/d; R_ = math.hypot(A_[0]-ox, A_[1]-oy)
    bar = grp("bar", [cyl("o", [ox, oy, 0], R_+.0034, .05, M, axis="z"), cyl("i", [ox, oy, 0], R_-.0034, .1, M, axis="z", mode="sub"),
                      poly("plan", [(-.060, -.0058), (.1285, -.0135), (.1285, .0135), (-.060, .0058)], -.3, .02, M, rotate=[90, 0, 0], mode="intersect")])
    a = math.atan2(ox-.128, .208-oy)
    tip = grp("tip", [cyl("end", [0, 0, 0], .0135, .0062, M, round=.5), cyl("hole", [0, 0, 0], .0055, .03, M, mode="sub")], at=[.128, .208, 0], rotate=[0, 0, round(math.degrees(a), 2)], blend=.003)
    root = box("root", [-.053, .037, 0], [.016, .014, .016], M, rotate=[0, 0, 55], round=.8, blend=.006)
    return "Gravy ladle: deep bowl, long flat handle with a hanging hole", [layer("Stainless_steel", "stainless_steel", [bowl, grp("handle", [root, bar, tip])])], {**SURF, "setting": ["kitchen"]}


@piece("serving_tray")
def serving_tray():
    # bamboo tray 46 x 31 cm, sides 4.5 cm, end handles 6.5 cm
    A, D = "#dcaa6c", "#c69255"
    base = grp("floor", [bx("plate", -.222, .222, .004, .016, -.148, .148, A), bx("p", -.23, .23, .0155, .0175, -.052, -.049, D, mode="sub", mirror="z")])
    sides = bx("side", -.23, .23, 0, .045, .141, .155, D, round=.1, mirror="z")
    ends = grp("ends", [grp("end", [bx("wall", .216, .232, 0, .045, -.155, .155, D, round=.1),
                                    grp("hump", [cyl("arc", [.224, -.115, 0], .182, .016, D, axis="x"), bx("k", .21, .24, .035, .1, -.105, .105, D, mode="intersect")], blend=.012),
                                    box("slot", [.224, .045, 0], [.05, .019, .092], D, round=1, mode="sub")])], mirror="x")
    return "Serving tray of bamboo with raised ends and hand slots, empty", [layer("Bamboo", "bamboo", [base, sides, ends], finish="varnished")], {**SURF, "setting": ["kitchen"]}


@piece("pitcher")
def pitcher():
    # glass jug 23 cm high, belly 14 cm, empty
    G = "#d5e6ec"
    prof = [[.052, 0], [.066, .012], [.072, .045], [.066, .085], [.049, .125], [.040, .160], [.042, .190], [.050, .222]]
    inn = [[.048, .011], [.062, .020], [.0675, .046], [.0615, .085], [.0445, .125], [.0355, .160], [.0375, .190], [.0458, .222], [.048, .235]]
    def lip(n, g, y, c): return grp(n, [poly("p", [(-.074-g, .224), (-.030, .180-g), (-.030, .224)], -.012-g*.5, .012+g*.5, c, soft=.008)], at=[0, y, 0], blend=.014)
    body = grp("jug", [lathe("o", [0, 0, 0], prof, G), lip("spout", 0, 0, G), lathe("i", [0, 0, 0], inn, G, mode="sub"),
                       grp("chan", [poly("p", [(-.070, .226), (-.030, .192), (-.030, .24), (-.070, .24)], -.007, .007, G, soft=.004)], mode="sub", blend=.006),
                       bx("trim", -.1, .1, .222, .3, -.1, .1, G, mode="sub")])
    ear = fine("handle", [spl("h", [[.044, .196, 0, .007], [.093, .200, 0, .008], [.108, .150, 0, .008], [.092, .095, 0, .0085], [.062, .070, 0, .007]], G)], 10)
    return "Glass pitcher with a pouring lip and a loop handle, empty", [layer("Clear_glass", "clear_glass", [body, ear])], {**SURF, "setting": ["kitchen"]}


@piece("plastic_container")
def plastic_container():
    # food box 22 x 16 cm, 10 cm high: clear tub, blue clip lid
    T, B, BD = "#dbe3ea", "#6f9bdc", "#5a86c8"
    def tub(n, w, d, y0, y1, r, c, **k):
        g = rrect(n, w, d, y0, y1, r, c)
        return g | k
    body = grp("tub", [tub("foot", .196, .136, 0, .016, .026, T), tub("wall", .210, .150, .010, .083, .030, T), tub("rim", .222, .162, .076, .086, .032, T),
                       tub("hollow", .198, .138, .006, .12, .025, T, mode="sub")])
    lid = [rrect("plate", .230, .170, .0855, .098, .032, B), grp("top", [rrect("o", .180, .120, .097, .104, .022, B), rrect("i", .164, .104, .101, .12, .016, B, mode="sub")]),
           rrect("centre", .150, .090, .098, .104, .012, B)]
    clips = [grp("long", [bx("flap", -.055, .055, .062, .097, .0835, .0915, BD, round=.25), bx("s", -.035, .035, .070, .076, .089, .10, BD, mode="sub")], mirror="z"),
             grp("short", [bx("flap", .1135, .1215, .068, .097, -.036, .036, BD, round=.25)], mirror="x")]
    return "Plastic food box: clear tub with a blue clip lid, empty", [layer("Plastic", "plastic", [body], hollow=True), layer("Plastic_lid", "plastic", lid+clips)], {**SURF, "setting": ["kitchen"], "parts": {"lid": part(["Plastic_lid"], "loose")}}


@piece("aluminum_foil")
def aluminum_foil():
    # a 31 cm roll, 6 cm thick, on a card core, one length pulled out to the front
    F, CB = "#cfd2d4", "#a88a64"
    def tube(n, r0, r1, x0, x1, y, z, c):
        return grp(n, [cyl("o", [(x0+x1)/2, y, z], r1, x1-x0, c, axis="x", round=.04), cyl("i", [(x0+x1)/2, y, z], r0, x1-x0+.05, c, axis="x", mode="sub")])
    roll = tube("roll", .019, .032, -.150, .150, .032, -.055, F)
    sheet = grp("sheet", [bx("leaf", -.148, .148, 0, .0036, -.055, .095, F),
                          box("fold1", [-.05, .0062, .03], [.20, .004, .09], F, rotate=[0, 28, 0], mode="sub", blend=.006),
                          box("fold2", [.085, -.0008, .055], [.012, .004, .10], F, rotate=[0, -35, 0], mode="sub", blend=.004),
                          box("corner", [.175, 0, .105], [.09, .05, .06], F, rotate=[0, 40, 0], mode="sub")])
    ridges = [rod("crease1", [-.11, .0028, .035], [-.02, .0028, .085], .0018, F, round_=1), rod("crease2", [.02, .0028, -.01], [.12, .0028, .05], .0018, F, round_=1)]
    core = tube("core", .0135, .0195, -.155, .155, .032, -.055, CB)
    return "Roll of aluminium foil with a length pulled out", [layer("Aluminium", "aluminium", [roll, sheet, *ridges]), layer("Cardboard", "cardboard", [core])], {**SURF, "setting": ["kitchen"]}


@piece("meat_grinder")
def meat_grinder():
    # hand grinder with table clamp, 30 cm high, crank 28 cm from plate to knob
    M, MD, K = "#b9bdbf", "#9a9fa2", "#2e2c2b"
    def cx(n, x0, x1, r, c=M, y=.170, **k): return cyl(n, [(x0+x1)/2, y, 0], r, x1-x0, c, axis="x", **k)
    barrel = [cx("barrel", -.072, .062, .040, round=.1), cx("collar", .045, .075, .047, round=.2), cx("boss", .070, .094, .022, round=.2)]
    nut = grp("nut", [cx("ring", -.100, -.068, .058, round=.12), grp("n", [box("notch", [-.084, 0, 0], [.05, .014, .014], M, round=.3)], at=[0, .170, 0], repeat=rad(10, .060, "x"), mode="sub"),
                      cx("well", -.12, -.092, .046, mode="sub"), cx("plate", -.096, -.085, .0455, MD),
                      cx("centre", -.11, -.089, .0055, mode="sub"),
                      grp("h1", [cyl("h", [-.096, 0, 0], .0052, .012, MD, axis="x")], at=[0, .170, 0], repeat=rad(6, .016, "x"), mode="sub"),
                      grp("h2", [cyl("h", [-.096, 0, 0], .0052, .012, MD, axis="x")], at=[0, .170, 0], repeat=rad(12, .032, "x"), mode="sub"),
                      cx("pin", -.104, -.09, .0048)])
    neck = lathe("neck", [.008, 0, 0], [[.034, .185], [.028, .205], [.027, .245], [.032, .260]], M, blend=.008)
    tray = grp("tray", [rrect("o", .140, .100, .255, .288, .022, M, at=(.008, 0)), rrect("i", .120, .080, .264, .31, .016, MD, at=(.008, 0), mode="sub"),
                        cyl("throat", [.008, .255, 0], .018, .05, MD, mode="sub")])
    lip = grp("lip", [rrect("o", .150, .110, .282, .289, .026, M, at=(.008, 0)), rrect("i", .120, .080, .27, .31, .016, M, at=(.008, 0), mode="sub")])
    clamp = [lathe("stem", [0, 0, 0], [[.030, .080], [.019, .095], [.018, .120], [.028, .140]], M, blend=.006),
             bx("jaw_top", -.040, .046, .070, .086, -.020, .020, M, round=.2), bx("spine", .030, .048, .012, .082, -.017, .017, M, round=.25),
             bx("jaw_low", -.036, .048, .012, .030, -.017, .017, M, round=.25),
             cyl("screw", [-.018, .030, 0], .0065, .050, MD), cyl("pad", [-.018, .057, 0], .015, .007, MD, round=.3),
             torus("grip", [-.018, .011, 0], .0095, .0045, MD, axis="z")]
    crank = [cx("hub", .090, .108, .016, round=.3), rod("arm", [.101, .170, 0], [.128, .090, 0], .0085, M, round_=1), cx("eye", .118, .136, .013, y=.090, round=.3),
             cx("pin", .130, .148, .0055, y=.090)]
    knob = [lathe("knob", [.142, .090, 0], [[.009, 0], [.014, .016], [.015, .040], [.010, .058]], K) | {"rotate": [0, 0, -90]}]
    turn = lambda n, s: [grp(n, s, rotate=[0, 28, 0])]
    pivot = (.099*cs(28), .170, -.099*sn(28))
    return "Hand meat grinder: hole plate, hopper tray, crank with black knob, screw clamp", [layer("Cast_iron", "stainless_steel", turn("body", barrel+[nut, neck, tray, lip]+clamp)),
            layer("Steel_crank", "steel", turn("crank", crank)), layer("Plastic_knob", "plastic", turn("knob", knob))], {**SURF, "setting": ["kitchen"], "parts": {"crank": part(["Steel_crank", "Plastic_knob"], "spin", pivot, [round(cs(28), 4), 0, round(-sn(28), 4)])}}


def heart(n, x, y, z, s, c, d, flip=False):
    """Heart plate facing z: a diamond and two discs; s = side of the diamond."""
    q = s/(2*math.sqrt(2)); g = -1 if flip else 1
    return grp(n, [box("sq", [0, 0, 0], [s, s, d], c, rotate=[0, 0, 45]), cyl("l", [-q, g*q, 0], s/2, d, c, axis="z"), cyl("r", [q, g*q, 0], s/2, d, c, axis="z")], at=P(x, y, z))


@piece("ace_of_hearts")
def ace_of_hearts():
    # playing card 63 x 88 mm, stood on its lower edge
    W, R = "#f3f1ea", "#c9252f"
    def card(n, w, h, z0, z1, r, c, **k):
        y = .044
        return grp(n, [bx("a", -w/2, w/2, y-h/2+r, y+h/2-r, z0, z1, c), bx("b", -w/2+r, w/2-r, y-h/2, y+h/2, z0, z1, c)]
                   + [cyl(f"c{i}", [sx*(w/2-r), y+sy*(h/2-r), (z0+z1)/2], r, z1-z0, c, axis="z") for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))], **k)
    face = [card("card", .063, .088, -.0012, .0012, .0045, W)]
    red = [heart("big", 0, .042, .0012, .0125, R, .0012), heart("tl", -.0225, .0755, .0012, .0055, R, .0012), heart("br", .0225, .0125, .0012, .0055, R, .0012, flip=True),
           grp("back", [card("o", .053, .078, -.0018, -.0009, .004, R), card("i", .046, .071, -.01, .01, .003, R, mode="sub")]),
           box("dia", [0, .044, -.0013], [.024, .024, .001], R, rotate=[0, 0, 45])]
    return "Ace of hearts: white card with one large and two small hearts, red patterned back", [layer("Paper", "paper", face), layer("Paper_red", "paper", red, finish="printed")], {**SURF, "setting": ["home"]}


@piece("poker_chips")
def poker_chips():
    # chips 39 mm across, 3.5 mm thick: three stacks and one loose chip in front
    RED, BLUE, WHITE = "#c23b35", "#2f55a0", "#eeeae0"
    R, H, STEP = .0195, .0033, .0035
    lay = {RED: [], BLUE: [], WHITE: []}
    def stack(n, x, z, cols, top=True):
        for j, col in enumerate(cols):
            y = j*STEP
            lay[col].append(cyl(f"{n}{j}", [x, y+H/2, z], R, H, col, round=.1))
            if j: lay[col].append(cyl(f"{n}core{j}", [x, y, z], R-.0025, .0006, col))
            mark = WHITE if col != WHITE else BLUE
            lay[mark].append(grp(f"{n}edge{j}", [grp("e", [box("s", [0, 0, 0], [.0058, H-.0002, .0036], mark)], repeat=rad(6, R-.0014))], at=P(x, y+H/2, z), rotate=[0, (j*23+len(n)*11) % 60, 0]))
        if top:
            t = len(cols)*STEP-STEP+H; mark = WHITE if cols[-1] != WHITE else BLUE
            lay[mark].append(grp(f"{n}dash", [box("d", [0, 0, 0], [.0042, .0008, .0016], mark)], at=P(x, t, z), repeat=rad(12, .0125)))
    stack("tall", .000, -.028, [BLUE, RED, BLUE, RED, RED, BLUE, RED, BLUE, RED, BLUE, RED, RED])
    stack("left", -.0335, -.009, [BLUE, BLUE, RED, BLUE, RED, RED])
    stack("right", .0335, -.009, [BLUE, RED, BLUE, BLUE, BLUE, BLUE, BLUE])
    stack("front", .001, .0105, [WHITE])
    return "Poker chips: three stacks of red and blue chips and a white one in front", [layer("Plastic_red", "plastic", lay[RED]), layer("Plastic_blue", "plastic", lay[BLUE]), layer("Plastic_white", "plastic", lay[WHITE])], {**SURF, "setting": ["home"]}


@piece("roulette_wheel")
def roulette_wheel():
    # casino wheel 80 cm across: fixed mahogany bowl, spinning head with 37 pockets
    WD, WL, WM, RED, BLK, GRN, BR, WH = "#7a3b24", "#a2603a", "#5e2d1c", "#c0302c", "#242224", "#2f8a4a", "#d0ab58", "#ece8dc"
    bowl = grp("bowl", [lathe("o", [0, 0, 0], [[.355, 0], [.385, .012], [.400, .030], [.400, .100], [.385, .115]], WD),
                        lathe("i", [0, 0, 0], [[.286, .040], [.296, .050], [.345, .085], [.362, .125]], WL, mode="sub"),
                        cyl("seat", [0, .09, 0], .286, .10, WD, mode="sub")])
    groove = [ring("band", .030, .042, .404, .392, WM)]
    diamonds = [grp("d", [box("dia", [0, 0, 0], [.020, .007, .042], BR, rotate=[0, 0, 0], round=.6)], at=[0, .069, 0], repeat=rad(8, .322)), ring("lip", .109, .118, .372, .362, BR)]
    head = [cyl("disc", [0, .049, 0], .283, .022, WM), lathe("cone", [0, 0, 0], [[.168, .058], [.150, .070], [.070, .096], [.035, .108], [.030, .118]], WL)]
    sec = {RED: [], BLK: [], GRN: []}; N = 37
    for i in range(N):
        a = 360*i/N; col = GRN if i == 0 else (RED if i % 2 else BLK)
        for k, (rm, ln, y1) in enumerate(((.252, .058, .068), (.196, .042, .0625))):
            sec[col].append(box(f"s{i}_{k}", P(rm*sn(a), (.058+y1)/2, rm*cs(a)), P(2*math.pi*(rm-.006)/N, y1-.058, ln), col, rotate=[0, round(a, 3), 0]))
    marks = [grp("dots", [cyl("m", [0, 0, 0], .0065, .006, WH)], at=[0, .069, 0], repeat=rad(N, .254))]
    gold = [ring("r1", .058, .074, .289, .280, BR), ring("r2", .058, .072, .224, .217, BR), ring("r3", .058, .072, .175, .167, BR),
            grp("frets", [box("f", [0, 0, 0], [.004, .012, .046], BR)], at=[0, .064, 0], rotate=[0, 180/N, 0]),
            lathe("turret", [0, 0, 0], [[.044, .105], [.040, .116], [.020, .124], [.016, .150], [.026, .162], [.024, .175], [.010, .184], [.009, .200]], BR),
            ball("cap", [0, .204, 0], .028, BR),
            rod("arm_x", [-.085, .156, 0], [.085, .156, 0], .007, BR, round_=1), rod("arm_z", [0, .156, -.085], [0, .156, .085], .007, BR, round_=1),
            ball("tip_x", [.088, .156, 0], .022, BR, mirror="x"), ball("tip_z", [0, .156, .088], .022, BR, mirror="z")]
    gold[3] = grp("frets", [box("f", [0, .064, .196], [.004, .012, .046], BR, rotate=[0, 0, 0])])
    gold[3] = grp("frets", [grp(f"f{i}", [box("f", [0, .064, .196], [.004, .012, .046], BR)], rotate=[0, round(360*(i+.5)/N, 3), 0]) for i in range(N)])
    return "Roulette wheel: mahogany bowl, head with red, black and one green pocket, brass turret", [layer("Wood", "lumber", [bowl, *groove], finish="varnished", hollow=True),
            layer("Brass_track", "brass", diamonds), layer("Wood_head", "lumber", head, finish="varnished"), layer("Wood_red", "lumber", sec[RED], finish="painted"), layer("Wood_black", "lumber", sec[BLK], finish="painted"),
            layer("Wood_green", "lumber", sec[GRN], finish="painted"), layer("Enamel", "enamel", marks), layer("Brass", "brass", gold)], \
        {**SURF, "setting": ["tavern"], "parts": {"head": part(["Wood_head", "Wood_red", "Wood_black", "Wood_green", "Enamel", "Brass"], "spin", [0, .06, 0], [0, 1, 0])}}


@piece("slot_machine")
def slot_machine():
    # one-armed bandit for a counter: 56 cm wide with its lever, 78 cm high
    M, MD, K, G, W, RED, GR, YE = "#bfc3c6", "#8f9498", "#26272a", "#d4ae52", "#efece4", "#cc2f2a", "#3d8a3c", "#f0b62c"
    FZ = .15
    body = grp("cab", [bx("base", -.235, .235, 0, .055, -.175, .19, M, round=.08), bx("lower", -.22, .22, .05, .285, -.165, .165, M, round=.04),
                       bx("ledge", -.228, .228, .275, .325, -.165, .205, M, round=.15), bx("upper", -.22, .22, .32, .70, -.165, FZ, M, round=.04),
                       bx("crown", -.232, .232, .695, .718, -.172, FZ+.012, M, round=.3),
                       bx("window", -.185, .185, .345, .535, .0, .3, MD, mode="sub"),
                       bx("tray_cut", -.12, .12, .018, .060, .12, .3, MD, mode="sub"),
                       grp("back_door", [bx("o", -.17, .17, .09, .66, -.19, -.157, MD), bx("i", -.158, .158, .102, .648, -.3, .0, MD, mode="sub")], mode="sub"),
                       grp("sides", [bx("s", .214, .25, .09, .25, -.12, .11, MD, round=.1)], mode="sub", mirror="x"), cyl("key", [.12, .38, -.165], .012, .02, K, axis="z", mode="sub")])
    trim = [grp("win", [bx("o", -.197, .197, .333, .547, FZ-.006, FZ+.008, M, round=.1), bx("i", -.180, .180, .350, .530, 0, .3, M, mode="sub")]),
            grp("posts", [bx("p", .056, .066, .345, .535, .12, FZ+.004, M)], mirror="x"),
            bx("lip", -.135, .135, .012, .030, .18, .215, MD, round=.3)]
    panels = [bx("top_panel", -.185, .185, .575, .675, FZ-.004, FZ+.004, K), bx("low_panel", -.180, .180, .085, .240, .160, .169, K)]
    def frame(n, x, y0, y1, z): return grp(n, [bx("o", -x, x, y0, y1, z, z+.010, G), bx("i", -x+.009, x-.009, y0+.009, y1-.009, z-.1, z+.1, G, mode="sub")])
    gold = [frame("f1", .185, .575, .675, FZ-.003), frame("f2", .180, .085, .240, .162)]
    stars = [grp(f"st{i}", [box("a", [0, 0, 0], [.034, .034, .006], YE), box("b", [0, 0, 0], [.034, .034, .006], YE, rotate=[0, 0, 45])], at=[x, .625, FZ+.006]) for i, x in enumerate((-.10, 0, .10))]
    RZ, RR, Y = .035, .108, .44
    reels = [cyl(f"reel{i}", [x, Y, RZ], RR, .108, W, axis="x", round=.04) for i, x in enumerate((-.122, 0, .122))]
    def wrap(n, x, kids, c): return grp(n, [*kids, cyl("wrap", [x, Y, RZ], RR+.004, .2, c, axis="x", mode="intersect")])
    Z = RZ+RR
    red = [wrap("cherry", -.122, [cyl("c1", [-.142, .425, Z], .019, .05, RED, axis="z"), cyl("c2", [-.102, .418, Z], .019, .05, RED, axis="z")], RED)]
    green = [wrap("stem", -.122, [box("s1", [-.133, .456, Z], [.008, .052, .05], GR, rotate=[0, 0, -28]), box("s2", [-.108, .453, Z], [.008, .056, .05], GR, rotate=[0, 0, 18]),
                                  box("leaf", [-.108, .482, Z], [.030, .014, .05], GR, round=1, rotate=[0, 0, -10])], GR)]
    bell = [wrap("bell", 0, [poly("body", [(-.031, .418), (.031, .418), (.019, .462), (-.019, .462)], Z-.025, Z+.025, YE), cyl("dome", [0, .462, Z], .019, .05, YE, axis="z"),
                             box("rim", [0, .417, Z], [.074, .012, .05], YE, round=.6), cyl("clap", [0, .404, Z], .009, .05, YE, axis="z"), cyl("loop", [0, .483, Z], .007, .05, YE, axis="z")], YE)]
    pts = [(.036*sn(a), .44+.036*cs(a)) for a in range(0, 360, 72)]
    star = []
    for i in range(5):
        a = i*72
        star.append(grp(f"ray{i}", [poly("t", [(-.0145, .004), (.0145, .004), (0, .042)], -.025, .025, RED)], rotate=[0, 0, a]))
    red.append(wrap("star", .122, [grp("star5", [cyl("core", [0, 0, 0], .0155, .05, RED, axis="z"), *star], at=[.122, Y, Z])], RED))
    buttons = [cyl(f"btn{i}", [x, .330, .180], .017, .016, RED, round=.3) for i, x in enumerate((.03, .09, .15))]
    slot = [bx("plate", -.17, -.07, .320, .331, .165, .197, MD, round=.2), bx("slit", -.135, -.105, .325, .34, .178, .186, K, mode="sub")]
    lamp = [lathe("lamp", [0, 0, 0], [[.036, .718], [.036, .752], [.028, .772], [.010, .780]], RED), ]
    lampbase = [cyl("lbase", [0, .721, 0], .045, .016, MD, round=.3)]
    boss = [cyl("boss", [.232, .37, .02], .045, .030, MD, axis="x", round=.2)]
    arm = [rod("out", [.235, .37, .02], [.272, .37, .02], .014, M, round_=1), rod("up", [.268, .37, .02], [.268, .62, .02], .012, M, round_=1)]
    knob = [ball("knob", [.268, .645, .02], .062, RED)]
    return "Slot machine: three reels with cherry, bell and star, buttons, red lamp, side lever", [
        layer("Steel", "steel", [body, *trim, *lampbase, *boss, slot[0] if False else grp("coin", slot)], finish="painted", hollow=True), layer("Enamel_black", "enamel", panels), layer("Brass", "brass", gold+stars),
        layer("Plastic", "plastic", reels), layer("Plastic_red", "plastic", red+buttons+lamp), layer("Plastic_green", "plastic", green), layer("Plastic_yellow", "plastic", bell),
        layer("Steel_lever", "stainless_steel", arm), layer("Plastic_knob", "plastic", knob)], \
        {**SURF, "setting": ["tavern"], "parts": {"lever": part(["Steel_lever", "Plastic_knob"], "hinge", [.25, .37, .02], [1, 0, 0])}}


@piece("blackjack_table")
def blackjack_table():
    # half-round casino table 1.85 m wide, 1.10 m deep, playing surface .90 m
    WD, WM, F, LN, K, BR = "#9a5432", "#7d4027", "#2c8452", "#ece0a0", "#6e3620", "#c9a455"
    Z0 = -.52; A, B = .925, 1.06
    def half(n, a, b, y0, y1, c, z0=Z0, **k):
        return grp(n, [S("cylinder", "e", [0, (y0+y1)/2, Z0], [2*a, y1-y0, 2*b], c, round=k.pop("round", 0)), bx("k", -2, 2, y0-.1, y1+.1, z0, 2, c, mode="intersect")], **k)
    top = [half("slab", A-.01, B-.01, .855, .900, WD)]
    felt = [half("felt", A-.085, B-.085, .895, .906, F, z0=Z0+.015)]
    rim = [grp("rail", [half("o", A, B, .885, .945, K), half("i", A-.105, B-.105, .8, 1.0, K, z0=Z0-.1, mode="sub")]),
           grp("corner", [bx("c", .40, .83, .885, .935, Z0, Z0+.075, K, round=.4)], mirror="x")]
    apron = grp("apron", [half("o", A-.09, B-.09, .755, .86, WM, z0=Z0+.05), half("i", A-.13, B-.13, .70, .87, WM, z0=Z0+.09, mode="sub")])
    post = [[.040, 0], [.046, .02], [.030, .05], [.034, .09], [.042, .30], [.052, .55], [.036, .66], [.052, .70], [.052, .80]]
    legs = [lathe(f"leg{i}", [x, 0, z], post, WD) for i, (x, z) in enumerate(((.68, -.40), (-.68, -.40), (.42, .23), (-.42, .23)))]
    rails = [rod("r_back", [-.68, .13, -.40], [.68, .13, -.40], .022, WM), rod("r_front", [-.42, .13, .23], [.42, .13, .23], .022, WM),
             rod("r_side", [.68, .13, -.40], [.42, .13, .23], .022, WM, mirror="x")]
    lines = []
    for i, a in enumerate((-64, -32, 0, 32, 64)):
        x, z = .64*sn(a), Z0+.76*cs(a); tilt = math.degrees(math.atan2(.64*sn(a)/.64**2, .76*cs(a)/.76**2))
        lines.append(grp(f"spot{i}", [bx("o", -.062, .062, .9045, .9075, -.085, .085, LN), bx("i", -.048, .048, .89, .93, -.071, .071, LN, mode="sub")], at=P(x, 0, z), rotate=[0, round(tilt, 2), 0]))
    lines.append(grp("arc", [half("o", .475, .545, .9045, .9072, LN, z0=Z0+.20), half("i", .455, .525, .88, .93, LN, z0=Z0, mode="sub")]))
    tray = [grp("tray", [bx("body", -.29, .29, .895, .935, Z0+.03, Z0+.21, BR, round=.15),
                         grp("g", [rod("slot", [0, .945, Z0+.05], [0, .945, Z0+.19], .027, K)], mode="sub", repeat=lin(9, 1, 1, .061, 0, 0))])]
    return "Blackjack table: half-round green felt top with betting boxes, padded rail, empty chip tray, four turned legs", [
        layer("Wood", "lumber", top+legs+rails+[apron], finish="varnished", hollow=True), layer("Felt", "felt", felt), layer("Felt_lines", "felt", lines),
        layer("Leather", "leather", rim), layer("Brass", "brass", tray)], {"setting": ["tavern"]}


run(__file__)
