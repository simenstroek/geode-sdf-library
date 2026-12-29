"""EV2 b04: yeti, clothes, books, decor, baby and hospital furniture.
Usage: python tools/designs/ev2_b04.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo10 import rod, poly, P, r4
from beasts import euler
from he04 import inflate

CL, DE, FU = "everyday/props/clothing/", "everyday/props/decor/", "everyday/props/furniture/"
FUN = {}
def design(path):
    def f(fn): FUN[path.rsplit("/", 1)[1]] = (path, fn); return fn
    return f
def T(is_, aka, mats, mount="ground", hollow=(), parts=None, sockets=None, setting=("home",), **k):
    lay = {}
    for n, m in mats.items():
        lay[n] = dict(m) if isinstance(m, dict) else {"material": m}
        if n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": list(aka), "mount": mount, "setting": list(setting), "layers": lay}
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    t.update(k)
    return t
def layer(n, shapes, rough=.8, metal=0, **k): return {**L(n, shapes, rough, metal), **k}
def rods(n, pts, r, c, rd=1, **k):
    return grp(n, [rod(f"s{i}", a, b, r, c, rd) for i, (a, b) in enumerate(zip(pts, pts[1:]))], **k)
def spline(n, pts, c, **k):
    return {"name": n, "points": [[r4(v) for v in p] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def under(y=0): return box("ground", [0, y-1, 0], [6, 2, 6], "#777777", mode="sub")

# ================================================================= PARTY HAT
@design(CL+"party_hat")
def party_hat():
    W, DOTS = "#f4f1ea", ["#e0338b", "#2b8fd6", "#f2a02a", "#37a95a", "#8a4fc0", "#e5483b"]
    R, Y0, H = .078, .012, .218
    k = R/H
    cone = [lathe("cone", [0, Y0+H/2, 0], [[R, -H/2], [R*.5, 0], [.004, H/2]], W),
            lathe("hole", [0, Y0+H/2-.012, 0], [[R-.004, -H/2], [(R)*.5-.004, 0], [.001, H/2-.012]], W, mode="sub")]
    dots = []
    rows = [(.022, 8, 0), (.058, 7, .5), (.094, 6, .15), (.130, 5, .65), (.165, 4, .3), (.188, 3, 0)]
    c = 0
    for h, m, off in rows:
        for i in range(m):
            a = 2*math.pi*(i+off)/m
            r = R*(1-h/H); d = np.array([math.sin(a), k, math.cos(a)]); d /= np.linalg.norm(d)
            p = np.array([r*math.sin(a), Y0+h, r*math.cos(a)])
            dots.append(rod(f"dot{c}", p-d*.0035, p+d*.0011, .0105 if h < .15 else .0085, DOTS[(c*5+c//7) % 6], 0)); c += 1
    rim = [cyl("o", [0, Y0+.004, 0], R+.0015, .008, "#e0338b"), cyl("i", [0, Y0+.004, 0], R-.005, .03, "#e0338b", mode="sub")]
    top = np.array([0, Y0+H+.022, 0])
    pom = [ball("core", top, .030, "#f4c430")]
    n = 46
    for i in range(n):
        y = 1-2*(i+.5)/n; q = math.sqrt(1-y*y); a = i*2.39996
        d = np.array([q*math.cos(a), y, q*math.sin(a)])
        pom.append(rod(f"ray{i}", top, top+d*.034, .0042, DOTS[i % 6], .8))
    loop = [(.094*math.sin(a), .0035, .052+.078*math.cos(a)) for a in np.linspace(math.radians(100), math.radians(-100), 17)]
    loop = [(R-.003, Y0+.004, 0)] + [(x, y, z) for x, y, z in loop] + [(-R+.003, Y0+.004, 0)]
    loop = [(float(x), float(y), float(z)) for x, y, z in loop]
    about = "Mass: a paper cone, hollow. Cut: the inside. Added: coloured dots lying in the surface, pink rim band, a puff of paper strips on the tip, the elastic chin string lying on the ground in front."
    tg = T("party_hat", ["birthday hat", "cone hat"], {"Paper": "paper", "Paper_trim": "paper", "Rubber": "rubber"}, hollow=["Paper"], setting=["home", "festival"],
           sockets={"worn": {"fits": "head", "at": [0, .025, 0], "size": .145}})
    return about, tg, [layer("Paper", [grp("hat", cone)], .7), layer("Paper_trim", [grp("dots", dots), grp("rim", rim), grp("pompom", pom)], .65), layer("Rubber", [rods("string", loop, .0032, "#e9e4d8")], .6)]

# ================================================================= HARD HAT
@design(CL+"hard_hat")
def hard_hat():
    Y, Y2 = "#f4bd12", "#dca40c"
    y0 = .022
    dome = lambda n, g, c=Y: ball(n, [0, y0, -.004], [.222+2*g, .262+2*g, .258+2*g], c)
    below = lambda y: box("below", [0, y-.3, 0], [.8, .6, .8], Y, mode="sub")
    shell = [dome("dome", 0)]
    ribs = [grp("rib_mid", [dome("skin", .0085), box("slab", [0, .2, 0], [.026, .4, .5], Y, mode="intersect", round=.2)]),
            grp("rib_side", [dome("skin", .0065), box("slab", [.048, .2, -.008], [.017, .4, .198], Y, mode="intersect", round=.3)], mirror="x")]
    brim = [cyl("flange", [0, y0+.006, 0], .5, .012, Y, round=.4)]
    brim[0]["size"] = [.246, .012, .282]
    peak = grp("peak", [{**cyl("lip", [0, 0, 0], .5, .012, Y, round=.45), "size": [.205, .012, .200]}], at=[0, y0+.003, .089], rotate=[7, 0, 0])
    lugs = grp("lug", [box("plate", [.112, y0+.035, -.006], [.012, .032, .050], Y, round=.35), box("slot", [.120, y0+.040, -.006], [.010, .012, .026], "#8a6a08", mode="sub", round=.2),
                       box("lug2", [.098, y0+.030, -.084], [.016, .026, .030], Y, round=.35, rotate=[0, 40, 0])], mirror="x")
    band = grp("front_pad", [dome("skin", .004), box("slab", [0, y0+.026, .1], [.058, .022, .1], Y, mode="intersect", round=.4)])
    body = [grp("helmet", [grp("outer", shell+ribs+[peak]+brim+[lugs, band]), dome("hollow", -.008, Y2) | {"mode": "sub"}, under(y0 - .006)])]
    about = "Mass: an egg-shaped dome on a flat flange with a tilted peak. Cut: hollow inside, slots in the side lugs. Added: three raised ribs that follow the dome front to back (mirrored side pair), accessory lugs, front pad."
    tg = T("hard_hat", ["construction helmet", "builders helmet", "safety helmet"], {"Plastic": "plastic"}, setting=["street"], sockets={"worn": {"fits": "head", "at": [0, .035, 0], "size": .205}})
    return about, tg, [layer("Plastic", body, .35)]

# ================================================================= HIGH HEEL
@design(CL+"high_heel")
def high_heel():
    RED, RED2, TAN, SOLE = "#c4101c", "#a00c16", "#d8b08a", "#3a2a24"
    upper = [(0, .104, -.092, .026), (0, .092, -.078, .034), (0, .072, -.042, .027), (0, .046, -.004, .027), (0, .033, .040, .035), (0, .024, .080, .028), (0, .015, .120, .016), (0, .011, .142, .0105)]
    opening = [(0, .142, -.082, .029), (0, .112, -.052, .030), (0, .083, -.018, .025), (0, .063, .020, .027), (0, .052, .048, .019)]
    shoe = [spline("body", upper, RED),
            box("counter_top", [0, .200, -.09], [.2, .124, .2], RED, mode="sub", rotate=[-8, 0, 0])]
    lining = spline("foot_hole", opening, TAN, mode="sub")
    insole = [grp("sock", [spline("floor", [(x, y-.004, z, r-.004) for x, y, z, r in upper[:6]], TAN), spline("gap", opening, TAN, mode="sub")])]
    sole = [grp("sole", [spline("under", [(x, y-.0045, z, max(.0102, r-.0022)) for x, y, z, r in upper], SOLE),
                         spline("above", [(x, y+.006, z, r+.0005) for x, y, z, r in upper], SOLE, mode="sub"), under()])]
    body = [grp("upper", shoe+[lining, under(.0015)])]
    heel = [lathe("stiletto", [0, .044, -.096], [[.0085, -.044], [.0062, -.038], [.0052, -.012], [.0078, .016], [.0145, .034], [.022, .044]], RED),
            cyl("tip", [0, .003, -.096], .009, .006, SOLE, round=.2)]
    about = "Mass: one smooth tube along the line of the foot, from the heel cup down the arch to a pointed toe. Cut: the foot opening with a tan lining, the heel top. Added: thin dark sole under it, turned stiletto heel with its tip."
    tg = T("high_heel", ["high heels", "stiletto", "pump"], {"Leather": {"material": "leather", "finish": ["lacquered"]}, "Leather_sole": "leather", "Plastic": "plastic"}, setting=["home"])
    return about, tg, [layer("Leather", body+[grp("heel", [heel[0]])], .18), layer("Leather_sole", sole, .7), layer("Plastic", [heel[1]], .5)]

# ================================================================= BALLET SHOES
@design(CL+"ballet_shoes")
def ballet_shoes():
    PINK, DEEP, LIN, RIB = "#eab3ae", "#d89a98", "#f2cfc2", "#f0bdb8"
    path = [(0, .027, -.084, .030), (0, .022, -.040, .028), (0, .020, .005, .031), (0, .022, .048, .035), (0, .018, .086, .027), (0, .017, .104, .0225)]
    opening = [(0, .056, -.078, .025), (0, .047, -.042, .025), (0, .043, -.004, .0245), (0, .044, .034, .019)]
    body = grp("slipper", [spline("body", path, PINK), box("lid", [0, .297, 0], [.2, .5, .4], PINK, mode="sub", round=0),
                           box("square_toe", [0, .03, -.02], [.070, .2, .264], PINK, mode="intersect", round=0, bevel=.55),
                           spline("hole", opening, LIN, mode="sub"), under()])
    binding = grp("binding", [spline("lip", [(x, .042, z, max(.0103, r+.0022)) for x, y, z, r in opening], DEEP),
                              spline("in", [(x, .0435, z, r-.001) for x, y, z, r in opening], DEEP, mode="sub"),
                              box("top", [0, .097, 0], [.2, .1, .4], DEEP, mode="sub"), box("bot", [0, -.006, 0], [.2, .09, .4], DEEP, mode="sub")])
    pleats = grp("toe_pleats", [rod("p", (.004, .0455, .074), (.016, .042, .098), .0017, DEEP, 1)], mirror="x")
    def strap(n, a, b, c, w=.014):
        a, b, c = np.array(a), np.array(b), np.array(c); pts = [(1-t)**2*a+2*t*(1-t)*c+t*t*b for t in np.linspace(0, 1, 7)]
        out = []
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            d = q-p; l = np.linalg.norm(d); d /= l; up = np.array([0, 1., 0]); s = np.cross(up, d); s /= np.linalg.norm(s); u = np.cross(d, s)
            M = np.column_stack([s, u, d])
            out.append(box(f"b{i}", [r4(v) for v in (p+q)/2], [w, .0042, r4(l+.004)], RIB, rotate=[r4(v) for v in euler(M)], round=.4))
        return grp(n, out)
    straps = [strap("cross_a", (.027, .044, -.072), (-.028, .045, -.006), (0, .086, -.04)), strap("cross_b", (-.027, .044, -.072), (.028, .045, -.006), (0, .092, -.04))]
    cuff = grp("cuff", [cyl("o", [0, 0, 0], .030, .024, RIB, round=.25), cyl("i", [0, 0, 0], .0255, .06, LIN, mode="sub"), cyl("seam", [0, 0, 0], .0302, .002, DEEP, mode="seam", blend=.002)], at=[0, .056, -.079], rotate=[-10, 0, 0])
    Z = .046
    def loop(n, sx): return rods(n, [(0, .0495, Z), (sx*.016, .055, Z-.009), (sx*.026, .054, Z), (sx*.014, .051, Z+.006), (0, .0495, Z)], .0024, DEEP)
    bow = [loop("loop_r", 1), loop("loop_l", -1), ball("knot", [0, .050, Z], .0085, DEEP),
           rods("tail_r", [(0, .0495, Z), (.012, .052, Z+.016), (.020, .047, Z+.030)], .0022, DEEP), rods("tail_l", [(0, .0495, Z), (-.011, .052, Z+.018), (-.015, .047, Z+.033)], .0022, DEEP)]
    one = lambda kids: [grp("pair", [grp("shoe", kids, at=[.056, 0, 0], rotate=[0, 3, 0])], mirror="x")]
    sole = grp("sole", [spline("p", [(x, y-.003, z, r-.0035) for x, y, z, r in path], "#b98a74"), box("up", [0, .26, 0], [.2, .5, .4], "#b98a74", mode="sub"), box("short", [0, 0, -.01], [.2, .1, .15], "#b98a74", mode="intersect"), under()])
    about = "A pair, built once and mirrored. Mass: a soft tube along the foot, flattened, the toe box cut square. Cut: foot opening with a pale lining. Added: bound edge, two crossing satin ribbons, ankle band, drawstring bow, toe pleats, suede sole patch."
    tg = T("ballet_shoes", ["ballet slippers", "pointe shoes"], {"Cloth": "cloth", "Cloth_ribbon": "cloth", "Leather": "leather"}, hollow=["Cloth"])
    return about, tg, [layer("Cloth", one([body, binding, pleats]), .4), layer("Cloth_ribbon", one(straps+[cuff]+bow)+[rods("trail", [(-.05, .046, -.08), (-.022, .004, -.096), (.022, .004, -.096), (.05, .046, -.08)], .0042, RIB)], .4), layer("Leather", one([sole]), .85)]

# ================================================================= ROCKET BOOTS
@design(CL+"rocket_boots")
def rocket_boots():
    WHITE, GREY, DARK, SOLE, RED, CU = "#e8eaec", "#7d8692", "#2f333b", "#59616c", "#c8342c", "#d27a35"
    def oval(n, at, w, h, d, c, **k): return {**cyl(n, at, .5, h, c, **k), "size": [w, h, d]}
    shaft = [oval("shaft", [0, .235, -.040], .124, .220, .140, WHITE, round=.12),
             box("foot", [0, .092, .014], [.128, .092, .235], WHITE, round=.55, blend=.025),
             ball("toe", [0, .084, .100], [.134, .096, .120], WHITE, blend=.02),
             ball("heel", [0, .100, -.055], [.132, .120, .125], WHITE, blend=.02),
             box("flat", [0, .0, 0], [.3, .09, .5], WHITE, mode="sub")]
    hole = oval("bore", [0, .34, -.040], .100, .16, .114, DARK, mode="sub")
    boot = [grp("upper", shaft+[hole])]
    lining = [grp("cuff", [oval("o", [0, .345, -.040], .138, .032, .154, GREY, round=.35), oval("i", [0, .345, -.040], .100, .08, .114, DARK, mode="sub")]),
              grp("tongue", [box("t", [0, .345, .030], [.064, .050, .016], GREY, round=.5, rotate=[14, 0, 0])])]
    def band(n, y, tilt=0):
        return grp(n, [oval("o", [0, 0, 0], .140, .030, .156, GREY, round=.2), oval("i", [0, 0, 0], .118, .08, .134, GREY, mode="sub"),
                       box("buckle", [.020, 0, .078], [.040, .036, .012], DARK, round=.25), box("pin", [.020, 0, .085], [.014, .022, .006], "#c6ccd4", round=.3)], at=[0, y, -.040], rotate=[tilt, 0, 0])
    instep = grp("instep_strap", [box("foot", [0, .092, .014], [.142, .106, .249], GREY, round=.55), box("slab", [0, .12, .048], [.2, .1, .036], GREY, mode="intersect", rotate=[18, 0, 0]),
                                  box("core", [0, .086, .014], [.118, .086, .26], GREY, mode="sub", round=.55)])
    toecap = grp("toecap", [ball("t", [0, .084, .102], [.142, .104, .126], GREY), box("cut", [0, .1, .015], [.3, .3, .24], GREY, mode="sub", rotate=[-22, 0, 0]), box("low", [0, -.01, 0], [.3, .14, .5], GREY, mode="sub"), box("top", [0, .2, 0], [.3, .17, .5], GREY, mode="sub")])
    badge = grp("badge", [cyl("disc", [.063, .285, -.040], .022, .014, CU, axis="x", round=.3), cyl("pip", [.071, .285, -.040], .010, .008, "#f4d9b0", axis="x", round=.5)])
    heelclip = grp("ankle_plate", [cyl("disc", [.064, .110, -.045], .030, .014, GREY, axis="x", round=.35), cyl("pip", [.072, .110, -.045], .012, .010, CU, axis="x", round=.4)])
    pull = grp("pull_loop", [box("o", [0, .370, -.112], [.040, .056, .014], GREY, round=.4), box("i", [0, .378, -.112], [.020, .028, .05], GREY, mode="sub", round=.4)])
    straps = [band("band_top", .298), band("band_low", .200, 6), instep, toecap, heelclip, pull]
    sole = [grp("sole", [box("plate", [0, .030, .016], [.150, .042, .284], SOLE, round=.25, bevel=.85), box("mid", [0, .056, .012], [.142, .016, .270], "#cfd3d8", round=.3, bevel=.85),
                         box("lugs", [0, .009, .016], [.146, .018, .272], DARK, round=.2, bevel=.8),
                         grp("treads", [box("slot", [0, 0, 0], [.2, .022, .016], DARK)], at=[0, .002, .016], repeat=lin(1, 1, 6, 0, 0, .046), mode="sub"),
                         box("arch", [0, .0, -.012], [.2, .036, .050], DARK, mode="sub", round=.2)])]
    rx = .102
    rocket = [cyl("tube", [rx, .185, -.052], .030, .140, WHITE, round=.12), cyl("ring_t", [rx, .250, -.052], .033, .018, GREY, round=.3), cyl("ring_b", [rx, .122, -.052], .033, .022, GREY, round=.3),
              lathe("nose", [rx, .284, -.052], [[.029, -.030], [.026, -.008], [.017, .012], [.004, .030]], RED),
              lathe("nozzle", [rx, .098, -.052], [[.028, -.018], [.020, 0], [.016, .016]], DARK),
              cyl("throat", [rx, .078, -.052], .019, .030, "#141518", mode="sub"),
              box("bracket_t", [.072, .235, -.052], [.030, .022, .040], DARK, round=.2), box("bracket_b", [.072, .140, -.052], [.030, .022, .040], DARK, round=.2),
              grp("fin", [box("f", [rx+.030, .128, -.052], [.030, .044, .008], RED, round=.2), box("slant", [rx+.052, .155, -.052], [.04, .05, .05], RED, mode="sub", rotate=[0, 0, 45])])]
    pair = lambda kids: [grp("pair", [grp("boot", kids, at=[.0755, 0, 0], rotate=[0, 7, 0])], mirror="x")]
    a = math.radians(7)
    sx = .0755+rx*math.cos(a)-.052*math.sin(a); sz = -rx*math.sin(a)-.052*math.cos(a)
    about = "A pair, built once and mirrored. Mass: a tall oval shaft over a rounded foot. Cut: open top, tread slots and arch in the sole. Added: two buckled bands, instep strap, toe bumper, collar, pull loop, chunky three-layer sole, a small rocket on the outer side of each boot (no flame: sockets)."
    tg = T("rocket_boots", ["jet boots", "jetpack boots", "flying shoes"], {"Leather": "leather", "Plastic": "plastic", "Rubber": "rubber", "Steel": {"material": "steel", "finish": ["painted"]}}, hollow=["Leather", "Steel"], setting=["home"],
           sockets={"flame_1": {"for": "fire", "at": [r4(sx), .080, r4(sz)], "dir": [0, -1, 0], "size": .038}, "flame_2": {"for": "fire", "at": [r4(-sx), .080, r4(sz)], "dir": [0, -1, 0], "size": .038}})
    return about, tg, [layer("Leather", pair(boot), .5), layer("Plastic", pair(straps+lining+[badge]), .45), layer("Rubber", pair(sole), .8), layer("Steel", pair(rocket), .3, .5)]


def strip(n, pts, w, t, c, up=(0, 0, 1), **k):
    """A flat strap of width w and thickness t along points; `up` is the direction of its thickness."""
    out = []
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        p, q = np.array(p, float), np.array(q, float); d = q-p; l = np.linalg.norm(d); d /= l
        s = np.cross(up, d); s /= np.linalg.norm(s); u = np.cross(d, s)
        out.append(box(f"b{i}", [r4(v) for v in (p+q)/2], [w, t, r4(l+t*.8)], c, rotate=[r4(v) for v in euler(np.column_stack([s, u, d]))], round=.3))
    return grp(n, out, **k)
def bez(a, b, c, m=8):
    a, b, c = (np.array(v, float) for v in (a, b, c))
    return [tuple((1-t)**2*a+2*t*(1-t)*c+t*t*b) for t in np.linspace(0, 1, m)]
def patch_(n, skin, spots, c, rise, **k):
    """`spots` (shapes that pass through the surface) painted on the body `skin`, standing `rise` proud."""
    return grp(n, [grp("spots", [{**x, "color": c} if "children" not in x else x for x in spots]), grp("skin", inflate(skin, rise, c), mode="intersect")], **k)

# ================================================================= KIMONO
@design(CL+"kimono")
def kimono():
    PEACH, CORAL, ROSE, OBI, OBI2, CORD, WHITE, GOLD, DARK = "#efc9a2", "#d9685c", "#e58f7e", "#e3c077", "#cfa65a", "#8d5a34", "#f6f1e6", "#c9962f", "#8a5a4a"
    def body(g, c, n="body"):
        return box(n, [0, .72, 0], [.46+2*g, 1.40+2*g, .25+2*g], c, bevel=.9, round=.12)
    low = [box("ground", [0, -.5, 0], [3, 1, 3], PEACH, mode="sub")]
    neck = [box("vee", [0, 1.43, .12], [.15, .15, .22], WHITE, rotate=[0, 0, 45], mode="sub"), cyl("neck_hole", [0, 1.42, -.005], .074, .16, DARK, mode="sub")]
    inner = body(-.016, DARK, "hollow") | {"mode": "sub"}
    main = grp("robe", [body(0, PEACH), inner, *neck, box("hem_open", [0, 0, 0], [.40, .06, .19], DARK, mode="sub", round=.2, bevel=.9),
                        box("front_edge", [.085, .42, .13], [.006, .90, .05], ROSE, mode="seam", blend=.006),
                        box("back_seam", [0, .5, -.13], [.005, 1.0, .05], ROSE, mode="seam", blend=.005),
                        grp("fold", [cyl("f", [.150, .28, .137], .022, .62, PEACH, mode="sub", blend=.02, rotate=[0, 0, 4])], mirror="x"), *low])
    def sleeve(g, c, n):
        k = poly("shape", [(.17, 1.405), (.30, 1.385), (.615, .835), (.565, .690), (.335, .660), (.20, .90)], -.062, .062, c)
        return grp(n, [k, box("soft", [.39, 1.02, 0], [.50, .80, .124], c, mode="intersect", round=.45)])
    def sl():
        k = [poly("shape", [(.17, 1.40), (.31, 1.38), (.60, .86), (.60, .69), (.33, .66), (.19, .93)], -.055, .055, PEACH),
             poly("in", [(.19, 1.33), (.29, 1.33), (.60, .83), (.57, .715), (.345, .69), (.215, .94)], -.038, .038, DARK, mode="sub"),
             box("mouth", [.62, .78, 0], [.07, .15, .076], DARK, mode="sub", round=.3),
             cyl("crease", [.34, .92, .068], .018, .55, PEACH, mode="sub", blend=.02, rotate=[0, 0, 30])]
        return grp("sleeve", k)
    sleeves = grp("sleeves", [sl()], mirror="x")
    hem_skin = [body(0, CORAL)]
    wave = [box("lowband", [0, .12, 0], [1, .30, 1], CORAL), ball("w1", [-.13, .27, .12], [.30, .22, .2], CORAL), ball("w2", [.10, .36, .12], [.20, .26, .2], CORAL),
            ball("w3", [.2, .25, -.12], [.3, .24, .2], CORAL), ball("w4", [-.08, .29, -.12], [.26, .2, .2], CORAL)]
    dye = grp("dye", [patch_("p", hem_skin, wave, CORAL, .0016), inner, box("fe", [.085, .42, .13], [.006, .90, .05], ROSE, mode="seam", blend=.006), *low])
    cuffdye = grp("cuffdye", [patch_("p", [poly("s", [(.17, 1.40), (.31, 1.38), (.60, .86), (.60, .69), (.33, .66), (.19, .93)], -.055, .055, ROSE)],
                                     [ball("t", [.54, .68, 0], [.34, .24, .3], ROSE)], ROSE, .0016),
                              box("mouth", [.62, .78, 0], [.07, .15, .076], DARK, mode="sub", round=.3)], mirror="x")
    def flower(n, x, y, z, r, c, ry=0):
        return grp(n, [cyl("petal", [0, 0, 0], r*.55, .006, c, axis="z", repeat=rad(5, r*.62, "z")), cyl("eye", [0, 0, .002], r*.38, .006, GOLD, axis="z")], at=[x, y, z], rotate=[0, ry, 0])
    def fz(x): return .1258
    flowers = [flower("f1", -.09, .46, .127, .040, WHITE), flower("f2", -.035, .39, .127, .028, "#f3b7a5"), flower("f3", .02, .31, .127, .036, WHITE),
               flower("f4", -.11, .25, .127, .026, GOLD), flower("f5", -.06, .17, .127, .034, "#f3b7a5"), flower("f6", .14, .52, .123, .024, WHITE, 8),
               flower("b1", .08, .50, -.127, .040, WHITE, 180), flower("b2", .02, .40, -.127, .030, "#f3b7a5", 180), flower("b3", -.08, .30, -.127, .036, WHITE, 180)]
    collar = [strip("under_r", [(-.066, 1.425, .10), (-.052, 1.36, .137), (.010, 1.27, .137)], .030, .010, WHITE),
              strip("under_l", [(.066, 1.425, .10), (.052, 1.36, .140), (-.010, 1.27, .140)], .030, .010, WHITE),
              strip("band_r", [(-.096, 1.425, .088), (-.088, 1.37, .131), (.085, 1.085, .131)], .058, .012, "#f2dcc0"),
              strip("band_l", [(.096, 1.425, .088), (.088, 1.37, .139), (-.085, 1.085, .139)], .058, .012, "#f2dcc0"),
              grp("nape", [box("o", [0, 1.425, -.004], [.215, .028, .19], "#f2dcc0", bevel=.9), cyl("i", [0, 1.425, -.005], .072, .2, DARK, mode="sub"),
                           box("front", [0, 1.425, .14], [.4, .1, .16], DARK, mode="sub")])]
    def belt(n, y, h, g, c): return grp(n, [box("o", [0, y, 0], [.46+2*g, h, .25+2*g], c, bevel=.9, round=.1), box("i", [0, y, 0], [.44, h+.1, .23], c, mode="sub", bevel=.9)])
    obi = [belt("obi", .995, .20, .014, OBI), belt("obi_fold", .918, .044, .019, OBI2), belt("cord", 1.000, .016, .022, CORD),
           cyl("clasp", [0, 1.0, .150], .024, .016, GOLD, axis="z", round=.35),
           box("bow", [0, 1.02, -.168], [.30, .17, .075], OBI, round=.45), box("bow_top", [0, 1.10, -.150], [.26, .06, .07], OBI2, round=.5), box("bow_tie", [0, 1.01, -.205], [.07, .185, .03], OBI2, round=.3)]
    gold = [flower(f"o{i}", x, y, .1435, .020, "#f4dfa8") for i, (x, y) in enumerate(((-.13, 1.04), (-.07, .955), (.10, 1.045), (.14, .96)))]
    about = "The robe stands by itself as a hollow shell. Mass: an oval column and two long hanging sleeves (mirrored). Cut: hollow body, V neckline, sleeve cavities and cuffs, a few soft folds, front overlap and back seams. Added: crossed collar with white under-collar, broad obi with cord, clasp and drum bow at the back, dyed wavy hem and cuff colour, a spray of flat flowers."
    tg = T("kimono", ["japanese robe", "yukata"], {"Cloth": "silk", "Cloth_obi": "silk", "Brass": "brass"}, hollow=["Cloth"])
    return about, tg, [layer("Cloth", [main, sleeves, dye, cuffdye, grp("flowers", flowers), grp("collar", collar)], .65), layer("Cloth_obi", obi+gold, .5), layer("Brass", [cyl("pin", [0, 1.0, .160], .010, .008, "#d8b45a", axis="z", round=.4)], .3, .8)]

# ================================================================= LEATHER APRON
@design(CL+"leather_apron")
def leather_apron():
    LEA, LEA2, STITCH, DARK, BRASS = "#8a4a22", "#9a5628", "#c89a66", "#5c2f16", "#c79a44"
    R = .52
    zf = lambda x: math.sqrt(R*R-x*x)-R
    def sheet(n, g, t, c):
        return grp(n, [cyl("o", [0, .55, -R], R+g, 1.3, c), cyl("i", [0, .55, -R], R+g-t, 1.5, c, mode="sub"), box("front", [0, .55, .25], [.9, 1.4, .8], c, mode="intersect")])
    bib = [(-.170, .62), (.170, .62), (.135, .965), (-.135, .965)]
    skirt = [(-.270, .012), (-.245, 0), (.245, 0), (.270, .012), (.232, .625), (-.232, .625)]
    outline = grp("outline", [poly("bib", bib, -.6, .3, LEA), poly("skirt", skirt, -.6, .3, LEA)], mode="intersect")
    def waist(n, c): return grp(n, [cyl("c", [0, .625, 0], .075, 1.0, c, axis="z")], mirror="x")
    main = grp("apron", [sheet("s", 0, .014, LEA), outline, grp("sides", [cyl("armpit", [.262, .70, 0], .085, 1.0, LEA, axis="z")], mirror="x", mode="sub")])
    def pocket(n, x, y, w, h, g=.007):
        cut = lambda nm, w_, h_: box(nm, [x, y, 0], [w_, h_, .5], LEA2, round=0)
        return grp(n, [grp("flap", [sheet("s", g, g+.004, LEA2), box("r", [x, y, 0], [w, h, .6], LEA2, mode="intersect", round=.1)]),
                       grp("stitch", [sheet("s", g+.0022, .006, STITCH), grp("frame", [cut("o", w-.016, h-.016), cut("i", w-.026, h-.026) | {"mode": "sub"}], mode="intersect")]),
                       grp("hem", [sheet("s", g+.004, .006, DARK), box("r", [x, y+h/2-.006, 0], [w, .010, .6], DARK, mode="intersect")])])
    pockets = [pocket("chest", 0, .815, .165, .135), pocket("big", 0, .345, .36, .185), grp("divider", [sheet("s", .0105, .006, STITCH), box("r", [.05, .345, 0], [.007, .165, .6], STITCH, mode="intersect")])]
    edge = grp("edge_stitch", [sheet("s", .0014, .006, STITCH), grp("frame", [grp("o", [poly("b", [(-.160, .62), (.160, .62), (.126, .953), (-.126, .953)], -.6, .3, STITCH), poly("k", [(-.256, .016), (.256, .016), (.219, .622), (-.219, .622)], -.6, .3, STITCH)]),
                                    grp("i", [poly("b", [(-.153, .61), (.153, .61), (.120, .946), (-.120, .946)], -.6, .3, STITCH), poly("k", [(-.249, .023), (.249, .023), (.212, .62), (-.212, .62)], -.6, .3, STITCH)], mode="sub")], mode="intersect"),
                               grp("sides", [cyl("armpit", [.262, .70, 0], .092, 1.0, STITCH, axis="z")], mirror="x", mode="sub")])
    neck = bez((-.115, .955, zf(.115)-.004), (.115, .955, zf(.115)-.004), (0, 1.36, -.05), 12)
    straps = [strip("neck", neck, .028, .010, LEA2)]
    for sg in (-1, 1):
        tie = [(sg*.225, .615, zf(.225)-.006), (sg*.285, .585, zf(.285)-.02), (sg*.315, .50, zf(.3)-.02), (sg*.325, .36, zf(.3)-.015), (sg*.355, .22, zf(.3)-.012), (sg*.345, .12, zf(.3)-.012)]
        straps.append(strip(f"tie{sg}", tie, .028, .009, LEA2))
        straps.append(box(f"tab{sg}", [sg*.115, .945, zf(.115)+.004], [.036, .075, .012], LEA2, round=.3))
    def stud(n, x, y, r=.011): return cyl(n, [x, y, zf(x)+.010], r, .012, BRASS, axis="z", round=.6)
    metal = [stud("bib_l", -.115, .935, .014), stud("bib_r", .115, .935, .014), stud("waist_l", -.214, .61), stud("waist_r", .214, .61),
             stud("p_l", -.166, .425, .008), stud("p_r", .166, .425, .008), box("slider", [-.092, 1.068, -.024], [.034, .014, .022], BRASS, rotate=[0, 0, 55])]
    pencil = [box("loop_tool", [-.115, .455, zf(.115)-.001], [.024, .085, .014], "#2b2b30", round=.6), box("cap", [-.115, .495, zf(.115)+.0], [.028, .016, .018], BRASS, round=.3)]
    about = "The apron stands by itself on its hem, curved as if round a body. Mass: one leather sheet (a thin cylinder wall) clipped to bib and skirt. Cut: armpit curves. Added: chest and hip pockets with hems and stitch lines, edge stitching, neck loop with slider, waist ties hanging, brass rivets and a tool in the pocket."
    tg = T("leather_apron", ["work apron", "blacksmith apron"], {"Leather": "leather", "Leather_strap": "leather", "Brass": "brass", "Plastic": "plastic"}, setting=["workshop"])
    return about, tg, [layer("Leather", [main, *pockets, edge], .7), layer("Leather_strap", straps, .65), layer("Brass", metal+[pencil[1]], .35, .8), layer("Plastic", pencil[:1], .4)]

# ================================================================= LIFE JACKET
@design(CL+"life_jacket")
def life_jacket():
    OR, OR2, BLK, LIN, REF = "#f0661a", "#d85610", "#202226", "#3a3d43", "#c3c8cc"
    def torso(g, c, n="o"): return box(n, [0, .28, 0], [.42+2*g, .60+2*g, .245+2*g], c, bevel=.85, round=.22)
    def cuts():
        return [torso(-.034, LIN, "hollow") | {"mode": "sub"},
                box("open_bottom", [0, -.02, 0], [.352, .2, .175], LIN, bevel=.85, mode="sub"),
                grp("armholes", [box("arm", [.21, .485, 0], [.14, .27, .30], BLK, mode="sub", round=.9)], mirror="x"),
                cyl("neck", [0, .60, -.005], .083, .24, LIN, mode="sub"),
                box("vee", [0, .585, .13], [.135, .135, .16], LIN, rotate=[0, 0, 45], mode="sub"),
                box("front", [0, .25, .12], [.007, .8, .09], BLK, mode="sub"),
                box("ground", [0, -.5, 0], [2, 1, 2], OR, mode="sub")]
    main = grp("vest", [torso(0, OR), *cuts(), grp("quilt", [box("s", [.098, .13, .13], [.006, .36, .08], OR2, mode="seam", blend=.008), box("h", [.14, .395, .13], [.13, .006, .09], OR2, mode="seam", blend=.008),
                                                           box("side", [.21, .15, 0], [.1, .42, .006], OR2, mode="seam", blend=.008)], mirror="x"),
                        box("back_q", [0, .24, -.13], [.3, .007, .08], OR2, mode="seam", blend=.008)])
    binding = grp("binding", [patch_("p", [torso(0, BLK)], [grp("armedge", [box("arm", [.205, .485, 0], [.165, .305, .34], BLK, round=.9)], mirror="x"),
                                                             cyl("neck", [0, .60, -.005], .099, .24, BLK), box("vee", [0, .585, .13], [.158, .158, .16], BLK, rotate=[0, 0, 45])], BLK, .0022), *cuts()])
    def slab(n, y, h, c, g=.006): return grp(n, [patch_("p", [torso(0, c)], [box("slab", [0, y, 0], [1, h, 1], c)], c, g), *cuts()[:2]])
    belts = [slab("belt1", .335, .034, BLK), slab("belt2", .175, .034, BLK), slab("belt3", .068, .034, BLK)]
    webs = grp("webbing", [patch_("p", [torso(0, BLK)], [box("v", [.112, .12, .15], [.028, .21, .12], BLK)], BLK, .0075)], mirror="x")
    def buckle(n, y): return grp(n, [box("male", [-.022, y, .137], [.044, .050, .022], "#33363c", round=.25), box("female", [.022, y, .137], [.040, .060, .026], "#2b2e33", round=.25),
                                      box("tongue", [0, y, .150], [.040, .020, .008], "#4a4e56", round=.3), box("slot", [.028, y, .152], [.008, .036, .01], BLK, mode="sub")])
    buckles = [buckle("k1", .335), buckle("k2", .175), buckle("k3", .068)]
    tail = strip("tail", [(-.052, .068, .132), (-.085, .045, .152), (-.092, .006, .150)], .028, .008, BLK)
    patches_ = grp("reflect", [patch_("p", [torso(0, REF)], [box("r", [.132, .475, .12], [.058, .11, .14], REF, round=.15, rotate=[0, 0, 8])], REF, .004), *cuts()], mirror="x")
    label = box("label", [0, .485, -.098], [.07, .04, .008], REF, round=.2)
    about = "The vest stands by itself on its lower edge. Mass: a thick oval foam shell round a torso. Cut: the inside (dark lining), open bottom, armholes, neck, V front and the front opening, quilt seams. Added: black bound edges, three webbing belts with side-release buckles, two vertical webbings, a loose strap end, reflective shoulder patches."
    tg = T("life_jacket", ["life vest", "buoyancy vest"], {"Plastic_foam": "plastic", "Cloth_straps": "cloth", "Plastic": "plastic"}, hollow=["Plastic_foam"], setting=["harbour"])
    return about, tg, [layer("Plastic_foam", [main], .8), layer("Cloth_straps", [binding, *belts, webs, tail, patches_, label], .7), layer("Plastic", buckles, .4)]

def write(names, cand="c01"):
    for t in names:
        path, fn = FUN[t]; about, tg, layers = fn()
        d = ROOT/path/"candidates"; d.mkdir(parents=True, exist_ok=True)
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d/f"{cand}.json", "w"), indent=1, default=float); print(t, cand)
if __name__ == "__main__":
    for extra in ("ev2_b04b.py",):
        pass
    write(sys.argv[1:] or list(FUN))
