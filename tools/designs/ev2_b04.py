"""EV2 b04: yeti, clothes, books, decor, baby and hospital furniture.
Usage: python tools/designs/ev2_b04.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo10 import rod, poly, rrect, P, r4
from beasts import euler as _euler, Hide
def euler(M):
    """beasts.euler loses the turn when the y angle is exactly 90 degrees."""
    if abs(M[2][0]) > .9999: return [r4(math.degrees(math.atan2(-M[1][2], M[1][1]))), 90.0 if M[2][0] < 0 else -90.0, 0.0]
    return _euler(M)
from he04 import inflate as _inflate
def inflate(shapes, d, c):
    out = []
    for x in shapes:
        if x.get("brush") == "lathe":
            e = -d if x.get("mode") == "sub" else d
            out.append({**x, "color": c, "profile": [[r4(max(0, a+e)), r4(b)] for a, b in x["profile"]]})
        elif "children" in x:
            y = {k: v for k, v in x.items() if k != "color"}; y["children"] = inflate(x["children"], -d if x.get("mode") == "sub" else d, c); out.append(y)
        else: out += _inflate([x], d, c)
    return out

CL, DE, FU, AN = "everyday/props/clothing/", "everyday/props/decor/", "everyday/props/furniture/", "everyday/props/animals/"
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
    upper = [(0, .118, -.090, .025), (0, .104, -.076, .033), (0, .082, -.042, .025), (0, .050, -.004, .025), (0, .033, .040, .035), (0, .024, .080, .028), (0, .015, .120, .016), (0, .011, .142, .0105)]
    opening = [(0, .156, -.080, .028), (0, .124, -.050, .029), (0, .090, -.018, .023), (0, .068, .018, .025), (0, .058, .044, .0165)]
    shoe = [spline("body", upper, RED),
            box("counter_top", [0, .214, -.09], [.2, .124, .2], RED, mode="sub", rotate=[-8, 0, 0])]
    lining = spline("foot_hole", opening, TAN, mode="sub")
    insole = [grp("sock", [spline("floor", [(x, y-.004, z, r-.004) for x, y, z, r in upper[:6]], TAN), spline("gap", opening, TAN, mode="sub")])]
    sole = [grp("sole", [spline("under", [(x, y-.0045, z, max(.0102, r-.0022)) for x, y, z, r in upper], SOLE),
                         spline("above", [(x, y+.006, z, r+.0005) for x, y, z, r in upper], SOLE, mode="sub"), under()])]
    body = [grp("upper", shoe+[lining, under(.0015)])]
    heel = [lathe("stiletto", [0, .050, -.092], [[.0085, -.050], [.0062, -.043], [.0052, -.014], [.0078, .018], [.0145, .038], [.022, .050]], RED),
            cyl("tip", [0, .003, -.092], .009, .006, SOLE, round=.2)]
    about = "Mass: one smooth tube along the line of the foot, from the heel cup down the arch to a pointed toe. Cut: the foot opening with a tan lining, the heel top. Added: thin dark sole under it, turned stiletto heel with its tip."
    tg = T("high_heel", ["high heels", "stiletto", "pump"], {"Leather": {"material": "leather", "finish": ["lacquered"]}, "Leather_sole": "leather", "Plastic": "plastic"}, setting=["home"])
    return about, tg, [layer("Leather", body+[grp("heel", [heel[0]])], .18), layer("Leather_sole", sole, .7), layer("Plastic", [heel[1]], .5)]

# ================================================================= BALLET SHOES
@design(CL+"ballet_shoes")
def ballet_shoes():
    PINK, DEEP, LIN, RIB = "#f0bab2", "#cf8a8a", "#d9a590", "#f6cbc4"
    path = [(0, .027, -.084, .030), (0, .022, -.040, .028), (0, .020, .005, .031), (0, .022, .048, .035), (0, .018, .086, .027), (0, .017, .104, .0225)]
    opening = [(0, .054, -.078, .026), (0, .042, -.040, .028), (0, .038, .005, .028), (0, .040, .048, .022)]
    body = grp("slipper", [spline("body", path, PINK), box("lid", [0, .292, 0], [.2, .5, .4], PINK, mode="sub", round=0),
                           box("square_toe", [0, .022, -.022], [.069, .066, .270], PINK, mode="intersect", round=.55, bevel=.6),
                           spline("hole", opening, LIN, mode="sub"), under()])
    binding = grp("binding", [spline("lip", [(x, .037, z, max(.0103, r+.0022)) for x, y, z, r in opening], DEEP),
                              spline("in", [(x, .0385, z, r-.001) for x, y, z, r in opening], DEEP, mode="sub"),
                              box("top", [0, .092, 0], [.2, .1, .4], DEEP, mode="sub"), box("bot", [0, -.006, 0], [.2, .09, .4], DEEP, mode="sub")])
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
        return box(n, [0, .72, 0], [.45+2*g, 1.40+2*g, .25+2*g], c, bevel=.9, round=.28)
    low = [box("ground", [0, -.5, 0], [3, 1, 3], PEACH, mode="sub")]
    neck = [box("vee", [0, 1.43, .12], [.15, .15, .22], WHITE, rotate=[0, 0, 45], mode="sub"), cyl("neck_hole", [0, 1.42, -.005], .074, .16, DARK, mode="sub")]
    inner = body(-.016, DARK, "hollow") | {"mode": "sub"}
    main = grp("robe", [body(0, PEACH), inner, *neck, box("hem_open", [0, 0, 0], [.40, .06, .19], DARK, mode="sub", round=.2, bevel=.9),
                        box("front_edge", [.085, .42, .13], [.006, .90, .05], ROSE, mode="seam", blend=.006),
                        box("back_seam", [0, .5, -.13], [.005, 1.0, .05], ROSE, mode="seam", blend=.005),
                        *low])
    def sleeve(g, c, n):
        k = poly("shape", [(.17, 1.405), (.30, 1.385), (.615, .835), (.565, .690), (.335, .660), (.20, .90)], -.062, .062, c)
        return grp(n, [k, box("soft", [.39, 1.02, 0], [.50, .80, .124], c, mode="intersect", round=.45)])
    OUT = [(.17, 1.405), (.27, 1.385), (.36, 1.31), (.47, 1.06), (.525, .74), (.515, .66), (.47, .61), (.36, .59), (.28, .63), (.23, .73), (.19, .93)]
    def sl():
        k = [poly("shape", OUT, -.055, .055, PEACH),
             poly("in", [(.19, 1.33), (.29, 1.33), (.45, 1.02), (.50, .72), (.43, .64), (.31, .66), (.215, .93)], -.038, .038, DARK, mode="sub"),
             box("mouth", [.50, .80, 0], [.07, .20, .076], DARK, mode="sub", round=.3),
             cyl("crease", [.335, .90, .068], .018, .55, PEACH, mode="sub", blend=.02, rotate=[0, 0, 17])]
        return grp("sleeve", k)
    sleeves = grp("sleeves", [sl()], mirror="x")
    hem_skin = [body(0, CORAL)]
    wave = [box("lowband", [0, .12, 0], [1, .30, 1], CORAL), ball("w1", [-.13, .27, .12], [.30, .22, .2], CORAL), ball("w2", [.10, .36, .12], [.20, .26, .2], CORAL),
            ball("w3", [.2, .25, -.12], [.3, .24, .2], CORAL), ball("w4", [-.08, .29, -.12], [.26, .2, .2], CORAL)]
    dye = grp("dye", [patch_("p", hem_skin, wave, CORAL, .0016), inner, box("fe", [.085, .42, .13], [.006, .90, .05], ROSE, mode="seam", blend=.006), *low])
    cuffdye = grp("cuffdye", [patch_("p", [poly("s", OUT, -.055, .055, ROSE)], [ball("t", [.46, .62, 0], [.34, .28, .3], ROSE)], ROSE, .0016),
                              box("mouth", [.50, .80, 0], [.07, .20, .076], DARK, mode="sub", round=.3)], mirror="x")
    def flower(n, x, y, z, r, c, ry=0):
        return grp(n, [grp("petals", [cyl("petal", [0, 0, 0], r*.40, .006, c, axis="z", round=.3)], repeat=rad(5, r*.66, "z")), cyl("eye", [0, 0, .002], r*.38, .006, GOLD, axis="z")], at=[x, y, z], rotate=[0, ry, 0])
    def fz(x): return .1258
    flowers = [flower(f"f{i}", x, y, .127, r, c) for i, (x, y, r, c) in enumerate(((-.085, .50, .056, "#fbeedd"), (-.015, .41, .040, "#e8707a"), (-.12, .37, .036, GOLD), (-.055, .28, .060, "#e8707a"), (.035, .25, .040, "#e89a3c"),
                                                                              (-.12, .17, .044, WHITE), (.0, .13, .046, GOLD), (.125, .57, .032, WHITE), (.13, .16, .030, "#e8707a")))]
    flowers += [flower(f"b{i}", x, y, -.127, r, c, 180) for i, (x, y, r, c) in enumerate(((.07, .52, .056, WHITE), (.0, .40, .044, "#e8707a"), (-.08, .28, .056, WHITE), (.09, .24, .040, GOLD)))]
    flowers += [strip(f"stem{i}", pts, .011, .004, "#7d8a52") for i, pts in enumerate(([(.05, .03, .126), (-.02, .16, .126), (-.04, .30, .126), (-.08, .44, .126)], [(-.02, .16, .126), (.04, .25, .126)], [(-.04, .30, .126), (-.11, .35, .126)]))]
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
    neck = bez((-.115, .955, zf(.115)-.004), (.115, .955, zf(.115)-.004), (0, 1.25, -.05), 12)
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
                grp("armholes", [ball("arm", [.215, .475, 0], [.17, .275, .18], BLK)], mirror="x", mode="sub"),
                cyl("neck", [0, .60, -.005], .083, .24, LIN, mode="sub"),
                box("vee", [0, .585, .13], [.135, .135, .16], LIN, rotate=[0, 0, 45], mode="sub"),
                box("front", [0, .25, .12], [.007, .8, .09], BLK, mode="sub"),
                box("ground", [0, -.5, 0], [2, 1, 2], OR, mode="sub"),
                grp("slope", [box("c", [.245, .605, 0], [.20, .085, .5], OR, rotate=[0, 0, -28], round=.3)], mirror="x", mode="sub")]
    main = grp("vest", [torso(0, OR), *cuts()])
    binding = grp("binding", [patch_("p", [torso(0, BLK)], [grp("armedge", [ball("arm", [.21, .475, 0], [.20, .310, .215], BLK)], mirror="x"),
                                                             cyl("neck", [0, .60, -.005], .099, .24, BLK), box("vee", [0, .585, .13], [.158, .158, .16], BLK, rotate=[0, 0, 45])], BLK, .0022), *cuts()])
    def slab(n, y, h, c, g=.006): return grp(n, [patch_("p", [torso(0, c)], [box("slab", [0, y, 0], [1, h, 1], c)], c, g), *cuts()[:2]])
    belts = [slab("belt1", .335, .034, BLK), slab("belt2", .175, .034, BLK), slab("belt3", .068, .034, BLK)]
    webs = grp("webbing", [patch_("p", [torso(0, BLK)], [box("v", [.112, .12, .15], [.028, .21, .12], BLK)], BLK, .0075), box("floor", [0, -.5, 0], [2, 1, 2], BLK, mode="sub")], mirror="x")
    def buckle(n, y): return grp(n, [box("male", [-.022, y, .137], [.044, .050, .022], "#33363c", round=.25), box("female", [.022, y, .137], [.040, .060, .026], "#2b2e33", round=.25),
                                      box("tongue", [0, y, .150], [.040, .020, .008], "#4a4e56", round=.3), box("slot", [.028, y, .152], [.008, .036, .01], BLK, mode="sub")])
    buckles = [buckle("k1", .335), buckle("k2", .175), buckle("k3", .068)]
    tail = strip("tail", [(-.052, .068, .132), (-.085, .045, .152), (-.092, .006, .150)], .028, .008, BLK)
    patches_ = grp("reflect", [patch_("p", [torso(0, REF)], [box("r", [.132, .475, .12], [.058, .11, .14], REF, round=.15, rotate=[0, 0, 8])], REF, .004), *cuts()], mirror="x")
    label = box("label", [0, .485, -.098], [.07, .04, .008], REF, round=.2)
    about = "The vest stands by itself on its lower edge. Mass: a thick oval foam shell round a torso. Cut: the inside (dark lining), open bottom, armholes, neck, V front and the front opening, quilt seams. Added: black bound edges, three webbing belts with side-release buckles, two vertical webbings, a loose strap end, reflective shoulder patches."
    tg = T("life_jacket", ["life vest", "buoyancy vest"], {"Plastic_foam": "plastic", "Cloth_straps": "cloth", "Plastic": "plastic"}, hollow=["Plastic_foam"], setting=["harbour"])
    return about, tg, [layer("Plastic_foam", [main], .8), layer("Cloth_straps", [binding, *belts, webs, tail, patches_, label], .7), layer("Plastic", buckles, .4)]


# ================================================================= PENGUIN SUIT
@design(CL+"penguin_suit")
def penguin_suit():
    BLK, WHITE, COAT, LAP, ORANGE, ORANGE2, PINK = "#1c1e24", "#f3f1ea", "#2c2f38", "#404452", "#f29a1e", "#d97d0c", "#ef9a98"
    prof = [[.14, .07], [.235, .14], [.285, .27], [.285, .40], [.258, .56], [.222, .70], [.180, .80], [.155, .86]]
    def body(c, g=0): return lathe("body", [0, .465, 0], [[r4(a+g), r4(b-.465)] for a, b in prof], c)
    def head(c, g=0): return ball("head", [0, .965, .012], [.39+2*g, .37+2*g, .35+2*g], c)
    mass = [body(BLK), head(BLK) | {"blend": .05}]
    belly = patch_("belly", [body(WHITE)], [ball("b", [0, .42, .26], [.43, .80, .36], WHITE)], WHITE, .004)
    face_ = patch_("face", [head(WHITE)], [ball("l", [.072, .975, .17], [.165, .19, .16], WHITE), ball("r", [-.072, .975, .17], [.165, .19, .16], WHITE), ball("chin", [0, .885, .15], [.27, .15, .2], WHITE)], WHITE, .004)
    cheeks = patch_("cheek", [head(PINK)], [grp("c", [ball("c", [.115, .918, .155], [.062, .040, .07], PINK)], mirror="x")], PINK, .006)
    def flip(n, c, g=0): return grp(n, [ball("f", [0, 0, 0], [.105+2*g, .43+2*g, .19+2*g], c)], at=[.298, .535, -.005], rotate=[0, 0, 25])
    flippers = grp("flippers", [flip("flip", BLK)], mirror="x")
    under_ = grp("flip_under", [patch_("u", [flip("s", WHITE)], [ball("w", [.31, .45, .06], [.08, .32, .13], WHITE)], WHITE, .003)], mirror="x")
    eyes = [grp("eye", [ball("ball", [.075, .990, .176], [.050, .060, .032], "#0d0d10"), ball("glint", [.066, 1.003, .1925], .015, "#ffffff")], mirror="x")]
    beak = [lathe("upper", [0, .930, .215], [[.050, -.040], [.040, 0], [.018, .030], [.0, .052]], ORANGE, rotate=[96, 0, 0]),
            lathe("lower", [0, .902, .202], [[.034, -.030], [.026, 0], [.010, .022], [.0, .035]], ORANGE2, rotate=[104, 0, 0])]
    def foot(n):
        toes = [spline(f"toe{i}", [(0, .030, 0, .032), (dx*.6, .024, .07, .027), (dx, .019, .12, .019)], ORANGE) for i, dx in enumerate((-.062, 0, .062))]
        return grp(n, [*toes, ball("web", [0, .020, .050], [.13, .032, .11], ORANGE2), spline("leg", [(0, .03, .0, .04), (-.01, .13, -.03, .05)], ORANGE2)], at=[.105, 0, .165], rotate=[0, 14, 0])
    feet = [grp("feet", [foot("foot")], mirror="x")]
    tail = [lathe("tail", [0, .14, -.22], [[.0, -.09], [.05, -.03], [.07, .04], [.04, .09]], BLK, rotate=[52, 0, 0])]
    # the jacket
    g = .016
    def vee(n, pts, z0=0, z1=.5): return poly(n, pts, z0, z1, COAT, mode="sub")
    shell = [body(COAT, g), body(COAT, .003) | {"mode": "sub"}, box("lo", [0, -.355, 0], [1, 1.2, 1], COAT, mode="sub"), box("hi", [0, 1.29, 0], [1, 1, 1], COAT, mode="sub"),
             vee("v", [(-.11, .83), (.11, .83), (.004, .485), (-.004, .485)]), vee("skirt", [(-.006, .415), (.006, .415), (.085, .22), (-.085, .22)]),
             box("opening", [0, .45, .28], [.006, .10, .08], BLK, mode="sub")]
    sleeve = grp("sleeve", [grp("s", [flip("shell", COAT, .013), flip("bore", COAT, .002) | {"mode": "sub"}, box("cut", [0, .16, 0], [2, .56, 1], COAT, mode="sub")])], mirror="x")
    lapel = grp("lapel", [patch_("p", [body(LAP, g)], [poly("l", [(.108, .815), (.138, .73), (.102, .708), (.125, .675), (.012, .49), (.052, .70)], 0, .5, LAP)], LAP, .0065),], mirror="x")
    pockets = grp("pocket", [patch_("p", [body(LAP, g)], [box("p", [.165, .335, .25], [.105, .030, .3], LAP, rotate=[0, 0, -5])], LAP, .006)], mirror="x")
    rb = lambda y: float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof]))
    buttons = [cyl(f"coat_b{i}", [.020, y, rb(y)+g+.004], .019, .018, "#14151a", axis="z", round=.5) for i, y in enumerate((.455, .39))]
    studs = [cyl(f"stud{i}", [0, y, rb(y)+.006], .014, .012, "#2a2c33", axis="z", round=.6) for i, y in enumerate((.66, .585))]
    collar = grp("wing", [poly("c", [(.004, .80), (.085, .835), (.07, .775)], rb(.80)-.01, rb(.80)+.020, WHITE)], mirror="x")
    zb = rb(.775)+g+.012
    bow = grp("bowtie", [grp("wing", [poly("w", [(.008, .787), (.094, .822), (.100, .735), (.008, .762)], zb-.015, zb+.015, "#111216")], mirror="x"),
                         box("knot", [0, .775, zb+.008], [.035, .043, .034], "#23252c", round=.5)])
    about = "A penguin figure standing on three-toed feet, in a dinner jacket. Mass: a pear-shaped body and a round head in one feather coat, meat inside. Added: white belly and face in the coat, eyes, two-part beak, mirrored flippers in jacket sleeves, jacket with deep V, lapels, pocket flaps and buttons, white collar points, black bow tie."
    tg = T("penguin", ["penguin suit", "penguin in a tuxedo", "emperor penguin"], {"Poultry": "poultry", "Feather": "feather", "Skin": "skin", "Horn": "horn", "Eyes": "obsidian", "Cloth": "cloth", "Cloth_tie": "cloth"}, hollow=["Feather", "Cloth"], setting=["home"],
           sockets={"head": {"takes": "head", "at": [0, 1.06, .012], "size": .34}})
    meat = [body("#a8443c", -.022), head("#a8443c", -.022) | {"blend": .05}]
    return about, tg, [layer("Poultry", meat, .6), layer("Feather", [grp("coat", mass+[flippers]+tail), belly, face_, cheeks, under_, collar], .75), layer("Skin", feet, .55), layer("Horn", beak, .4),
                       layer("Eyes", eyes, .1), layer("Cloth", [grp("jacket", shell), sleeve, lapel, pockets, *buttons], .7), layer("Cloth_tie", [bow, *studs], .45)]

# ================================================================= YETI
@design(AN+"yeti")
def yeti():
    FUR, FUR2, SHADE, BLUE, BLUE2, DARK, TOOTH = "#e9eaec", "#f6f6f7", "#d3d8df", "#8496b4", "#647596", "#24202a", "#f1ead8"
    V = lambda *a: [r4(v) for v in a]
    core = [ball("chest", [0, 1.62, -.02], [1.02, .86, .72], FUR),
            ball("belly", [0, 1.24, .0], [.74, .72, .58], FUR, blend=.14),
            ball("hips", [0, .99, -.02], [.72, .46, .54], FUR, blend=.10),
            ball("hump", [0, 1.86, -.12], [.82, .50, .55], FUR, blend=.14)]
    legs = [grp("leg", [spline("thigh", [(.215, 1.02, -.02, .215), (.290, .64, .03, .165), (.310, .34, -.02, .135), (.325, .13, .01, .150)], FUR)], mirror="x", blend=.08)]
    arms = [grp("arm", [ball("delt", [.46, 1.82, -.04], [.46, .42, .46], FUR),
                        spline("limb", [(.48, 1.80, -.04, .185), (.69, 1.40, -.05, .160), (.77, 1.14, -.01, .150), (.815, .90, .05, .155)], FUR, blend=.08)], mirror="x", blend=.09)]
    head = [ball("skull", [0, 2.16, .10], [.54, .56, .50], FUR),
            ball("crest", [0, 2.36, .06], [.34, .30, .34], FUR, blend=.09),
            ball("jaw", [0, 2.02, .17], [.46, .34, .40], FUR, blend=.07)]
    body = core+legs+arms+[grp("headm", head, blend=.07), under()]
    face_cut = ball("face_hole", [0, 2.11, .415], [.40, .42, .23], BLUE, mode="sub", blend=.03)
    mask = [ball("mask", [0, 2.11, .265], [.34, .36, .19], BLUE),
            grp("brow", [ball("b", [.070, 2.195, .345], [.150, .070, .085], BLUE2, rotate=[0, 0, 12])], mirror="x", blend=.025),
            ball("muzzle", [0, 2.045, .335], [.245, .165, .125], BLUE, blend=.035),
            ball("nose", [0, 2.100, .405], [.098, .078, .070], BLUE2, blend=.014),
            grp("nostril", [ball("n", [.024, 2.082, .436], [.026, .020, .025], DARK, mode="sub")], mirror="x"),
            grp("socket", [ball("s", [.074, 2.150, .365], [.082, .060, .060], BLUE2)], mirror="x", mode="sub", blend=.014),
            grp("smile", [ball("open", [0, 2.020, .395], [.155, .082, .10], DARK), box("top", [0, 2.085, .395], [.3, .10, .2], DARK, mode="sub")], mode="sub", blend=.006)]
    smile_lip = spline("lip", [(-.085, 2.037, .372, .011), (-.045, 2.047, .395, .012), (0, 2.049, .402, .012), (.045, 2.047, .395, .012), (.085, 2.037, .372, .011)], BLUE2)
    ears = [grp("ear", [ball("e", [.268, 2.14, .08], [.075, .12, .085], BLUE), ball("in", [.295, 2.14, .095], [.035, .07, .05], BLUE2, mode="sub")], mirror="x")]
    teeth = [grp("tooth", [box("t", [.022, 2.040, .383], [.038, .030, .022], TOOTH, round=.4), lathe("fang", [.056, 2.033, .374], [[0, -.020], [.010, -.002], [.012, .014]], TOOTH)], mirror="x")]
    eyes = [grp("eye", [ball("white", [.072, 2.148, .325], [.066, .050, .05], "#f2f4f6"), ball("iris", [.070, 2.146, .347], [.036, .038, .018], "#2f6fb0"), ball("pupil", [.070, 2.146, .355], [.019, .021, .010], "#0d0d10"), ball("glint", [.063, 2.154, .360], .009, "#ffffff")], mirror="x")]
    def hand():
        k = [ball("palm", [.825, .83, .075], [.21, .24, .17], BLUE)]
        for i, (dx, dz, l) in enumerate(((-.075, .045, .0), (-.022, .066, .015), (.034, .066, .012), (.085, .045, -.008))):
            k.append(spline(f"finger{i}", [(.825+dx, .77, .085+dz*.4, .036), (.825+dx*1.15, .68-l, .085+dz, .031), (.825+dx*1.1, .625-l, .06+dz*.8, .025)], BLUE, blend=.012))
        k.append(spline("thumb", [(.755, .86, .11, .042), (.690, .78, .165, .032), (.690, .72, .175, .026)], BLUE, blend=.02))
        return grp("hand", k)
    hands = [grp("hands", [hand()], mirror="x")]
    def foot():
        k = [ball("sole", [0, .075, .08], [.30, .19, .40], BLUE)]
        for i, (dx, z, d) in enumerate(((-.105, .245, .115), (-.030, .280, .105), (.042, .265, .095), (.105, .230, .086))):
            k.append(ball(f"toe{i}", [dx, d*.45, z], [d*.92, d*.9, d*1.25], BLUE, blend=.012))
            k.append(ball(f"nail{i}", [dx, d*.62, z+d*.55], [d*.45, d*.3, d*.3], BLUE2))
        return grp("foot", [*k, under()], at=[.335, 0, .02], rotate=[0, 14, 0])
    feet = [grp("feet", [foot()], mirror="x")]
    # locks of hair where they break the outline
    F = Hide(core+legs+arms+[grp("h", head)])
    rng = random.Random(5); tufts = []
    def tuft(P_, N, flow, l, w, c, lift=.28):
        flow = np.array(flow, float); flow -= N*flow.dot(N); flow /= np.linalg.norm(flow)
        d = flow+N*lift; d /= np.linalg.norm(d); y = -d; z = N-y*N.dot(y); z /= np.linalg.norm(z); x = np.cross(y, z)
        ctr = P_+d*l*.20-N*w*.22
        tufts.append(lathe(f"lock{len(tufts)}", V(*ctr), [[.010, r4(-l*.58)], [r4(w*.24), r4(-l*.32)], [r4(w*.44), r4(l*.08)], [r4(w*.46), r4(l*.26)], [.012, r4(l*.45)]], c, rotate=V(*euler(np.column_stack([x, y, z]))), blend=.035))
    def ring_(centre, az, n, l, w, c=FUR2, lift=.2, flow=(0, -1, 0), jit=.035):
        rays = []
        for i in range(n):
            a = math.radians(az[0]+(az[1]-az[0])*(i+.5)/n+rng.uniform(-6, 6))
            d = np.array([math.sin(a), 0, math.cos(a)]); o = np.array(centre, float)+np.array([0, rng.uniform(-jit, jit), 0])
            rays.append((o+d*1.5, -d))
        P_, N = F.hits(rays)
        for i in range(n): tuft(P_[i], N[i], flow, l*rng.uniform(.85, 1.15), w*rng.uniform(.9, 1.1), c if i % 3 else FUR, lift)
    ring_((0, 1.80, .0), (-55, 55), 7, .21, .14, lift=.08)               # ruff under the chin
    ring_((0, 1.62, .0), (-38, 38), 3, .24, .13, lift=.10)
    ring_((0, 1.85, 0), (130, 230), 4, .32, .15, lift=.10); ring_((0, 1.55, 0), (140, 220), 3, .30, .15, lift=.10)
    ring_((0, .99, 0), (-70, 70), 5, .25, .12, jit=.09); ring_((0, .97, 0), (110, 250), 5, .26, .12, jit=.08)
    for sx in (1, -1):
        out = (20, 160) if sx > 0 else (200, 340)
        ring_((sx*.52, 1.86, -.04), out, 4, .28, .13, lift=.22)
        ring_((sx*.72, 1.33, -.03), out, 4, .30, .12, lift=.3)
        ring_((sx*.81, 1.02, .03), (0, 360), 8, .27, .11, lift=.22, jit=.02)
        ring_((sx*.32, .33, -.01), (0, 360), 8, .26, .12, lift=.28, jit=.02)
    ring_((0, 2.33, .08), (40, 320), 8, .22, .11); ring_((0, 2.15, .09), (65, 295), 7, .26, .12)
    ring_((0, 2.01, .12), (55, 125), 3, .25, .11, lift=.3); ring_((0, 2.01, .12), (235, 305), 3, .25, .11, lift=.3)
    ring_((0, 1.95, .14), (-40, 40), 5, .22, .10, lift=.4)
    for i, (x, y, z) in enumerate(((0, 2.42, .10), (.09, 2.40, .12), (-.09, 2.40, .12), (0, 2.43, -.01), (.07, 2.37, .22), (-.07, 2.37, .22))):
        P_, N = F.hits([(np.array([x, 3.4, z]), np.array([0, -1., 0]))])
        tuft(P_[0], N[0], (x*2.5, -.2, (z-.1)*2+(0 if i else -.5)), .17, .085, FUR2, .9)
    coat = grp("fur", [grp("mass", core+legs+arms+[grp("headm", head, blend=.07)]), face_cut, grp("locks", tufts), grp("face_clear", [ball("c", [0, 2.11, .475], [.37, .37, .24], BLUE)], mode="sub", blend=.02), under(.02)])
    meat = [*inflate(core+legs+arms+[grp("headm", head, blend=.07)], -.045, "#a8443c"), face_cut, under()]
    about = "A big friendly yeti standing upright. Mass: barrel chest over narrower hips, short legs, long heavy arms, domed head, meat inside one fur coat. Cut: face opening, eye sockets, nostrils, smiling mouth. Added: blue-grey face, ears, blue eyes, small teeth, big hands and toed feet, large locks of hair along shoulders, arms, sides, shins and head."
    tg = T("yeti", ["abominable snowman", "snow monster"], {"Meat": "meat", "Fur": "fur", "Skin": "skin", "Bone": "bone", "Eyes": "obsidian"}, hollow=["Fur"], setting=["mountain"],
           sockets={"head": {"takes": "head", "at": [0, 2.23, .10], "size": .53}})
    big = lambda n, k: grp(n, k, at=[0, r4(-2.10*.22), r4(-.27*.22)]) | {"size": 1.22}
    return about, tg, [layer("Meat", [grp("flesh", meat)], .6), layer("Fur", [coat], .9), layer("Skin", [big("face", mask+[smile_lip]), *ears, *hands, *feet], .6), layer("Bone", [big("teeth", teeth)], .4), layer("Eyes", [big("eyes", eyes)], .12)]


# ================================================================= BOOKS
PAGE, PAGE2 = "#ead7ae", "#c9ad7c"
def book(W, D, T, C, C2, ribbon, gilt):
    """A closed book lying flat, spine at -x. -> (spine and back board, front board, pages, ribbon, spine bands)."""
    ct = .010; x0, x1 = -W/2, W/2; sx = x0+.016
    spine = grp("spine", [cyl("round", [sx, T/2, 0], .5, D, C, axis="z", round=.05) | {"size": [.040, D, T]},
                          box("keep", [x0-.02+.020, T/2, 0], [.040, T+.02, D+.02], C, mode="intersect")])
    bands = grp("bands", [grp("band", [cyl("o", [sx, T/2, z], .5, .011, C2, axis="z", round=.3) | {"size": [.047, .011, T+.001]}, box("keep", [x0-.022+.022, T/2, z], [.044, T+.001, .02], C2, mode="intersect")]) for z in (-D*.33, -D*.13, D*.09, D*.31)])
    lines = grp("tool", [grp("l", [cyl("o", [sx, T/2, z], .5, .0028, gilt, axis="z") | {"size": [.0485, .0028, T+.002]}, box("keep", [x0-.024+.022, T/2, z], [.040, T+.003, .01], gilt, mode="intersect")]) for z in (-D*.33-.011, -D*.33+.011, D*.31-.011, D*.31+.011, -D*.43, D*.43)])
    back = box("back_board", [.008, ct/2, 0], [W-.016, ct, D], C, round=.25)
    front = box("front_board", [.008, T-ct/2, 0], [W-.016, ct, D], C, round=.25)
    pages = grp("block", [box("p", [-.001, T/2, 0], [W-.030, T-2*ct+.001, D-.018], PAGE, round=.05),
                          cyl("hollow_fore", [W/2-.016+.075, T/2, 0], .080, D, PAGE2, axis="z", mode="sub"),
                          grp("leaf", [box("l", [0, 0, 0], [W+.1, .0012, D+.1], PAGE2)], at=[0, T/2, 0], repeat=lin(1, 7, 1, 0, (T-2*ct)/8, 0), mode="seam", blend=.0022)])
    z1 = D/2
    rib = [strip("ribbon", [(.012, T/2, z1-.014), (.016, T/2-.008, z1+.001), (.022, .004, z1+.010), (.026, .0022, z1+.028)], .017, .004, ribbon, up=(0, 1, 0))]
    return [back, spine], [front], [pages], rib, bands, lines

def plan_frame(n, x, z, w, d, t, y, c, h=.0022):
    return grp(n, [box("a", [x, y, z-d/2], [w+t, h, t], c), box("b", [x, y, z+d/2], [w+t, h, t], c), box("c", [x-w/2, y, z], [t, h, d], c), box("d", [x+w/2, y, z], [t, h, d], c)])
def corners(n, x, z, hw, hd, y, c, size=.045):
    out = []
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        px, pz = x+sx*hw, z+sz*hd
        k = [grp("plate", [box("sq", [px, y, pz], [size*2, .0042, size*2], c), box("diag", [px, y, pz], [size*1.42, .02, size*1.42], c, mode="intersect", rotate=[0, 45, 0]),
                           box("q", [px-sx*size/2, y, pz-sz*size/2], [size, .02, size], c, mode="intersect")]),
             cyl("boss", [px-sx*size*.27, y+.0022, pz-sz*size*.27], size*.13, .005, c, round=.6),
             cyl("d1", [px-sx*size*.95, y, pz-sz*size*.12], size*.11, .0036, c, round=.4), cyl("d2", [px-sx*size*.12, y, pz-sz*size*.95], size*.11, .0036, c, round=.4)]
        out.append(grp(f"corner{i}", k))
    return grp(n, out)
def cover_part(T_, W, axis_x): return {"cover": None}
def hinge(layers, W, T_): return {"cover": {"layers": layers, "joint": "hinge", "pivot": [r4(-W/2+.016), r4(T_-.005), 0], "axis": [0, 0, 1]}}

@design(DE+"bible")
def bible():
    W, D, Th = .212, .272, .082
    BR, BR2, GILT, BRASS, RIB = "#5e3319", "#70401f", "#caa04a", "#b8913f", "#b98a34"
    base, front, pages, rib, bands, lines = book(W, D, Th, BR, BR2, RIB, GILT)
    y = Th+.0008; cx = .016
    cross = grp("cross", [box("v", [cx, y, .004], [.017, .0042, .130], GILT), box("h", [cx, y, -.022], [.086, .0042, .017], GILT),
                          *[box(f"end{i}", [cx+a, y, b], [.018, .0042, .018], GILT, rotate=[0, 45, 0]) for i, (a, b) in enumerate(((0, -.062), (0, .070), (-.043, -.022), (.043, -.022)))],
                          cyl("centre", [cx, y+.001, -.022], .013, .0052, GILT, round=.5)])
    deco = [cross, plan_frame("frame_o", cx, 0, W-.058, D-.030, .0036, Th+.0002, GILT), plan_frame("frame_i", cx, 0, W-.082, D-.056, .0022, Th+.0002, GILT)]
    plates = corners("plates", cx, 0, W/2-.020, D/2-.006, Th+.0006, GILT, .044)
    cz = .025; xe = W/2
    clasp_top = [box("strap", [xe-.020, Th+.002, cz], [.046, .006, .030], BRASS, round=.25), cyl("rose", [xe-.040, Th+.003, cz], .019, .007, BRASS, round=.4), cyl("pin", [xe-.040, Th+.007, cz], .007, .006, "#e0c070", round=.7),
                 box("down", [xe+.001, Th-.008, cz], [.007, .024, .030], BRASS, round=.3)]
    clasp_low = [box("mid", [xe+.0005, Th*.45, cz], [.006, Th*.66, .022], BR2, round=.3), box("catch", [xe+.001, .012, cz], [.009, .022, .032], BRASS, round=.3)]
    about = "A closed book lying flat, spine to the left. Mass: two thick boards, a rounded spine and a page block. Cut: hollow fore edge, page lines. Added: raised spine bands with gilt lines, gilt cross, double frame, engraved corner plates, metal clasp over the fore edge, ribbon marker."
    tg = T("bible", ["holy book", "old bible", "scripture"], {"Leather": "leather", "Leather_cover": "leather", "Paper": "paper", "Brass": "brass", "Brass_cover": "brass", "Cloth": "cloth"}, mount="surface", setting=["church", "home", "library"],
           parts=hinge(["Leather_cover", "Brass_cover"], W, Th))
    return about, tg, [layer("Leather", base+[bands, clasp_low[0]], .55), layer("Leather_cover", front, .55), layer("Paper", pages, .85), layer("Brass", [lines, clasp_low[1]], .35, .8), layer("Brass_cover", deco+[plates]+clasp_top, .35, .8), layer("Cloth", rib, .6)]

@design(DE+"spell_book")
def spell_book():
    W, D, Th = .235, .320, .092
    C, C2, GILT, RIB, GEM = "#4b2632", "#5a3040", "#d8ac48", "#a9772e", "#7b4bd0"
    base, front, pages, rib, bands, lines = book(W, D, Th, C, C2, RIB, GILT)
    y = Th+.0008; cx = .015
    def ring_y(n, r, w): return grp(n, [cyl("o", [cx, y, 0], r, .0038, GILT), cyl("i", [cx, y, 0], r-w, .02, GILT, mode="sub")])
    moon = grp("moon", [cyl("d", [cx, y+.0004, 0], .037, .0048, GILT), cyl("bite", [cx+.018, y, -.010], .031, .02, GILT, mode="sub")])
    def star(n, x, z, r): return grp(n, [box("a", [x, y+.0004, z], [r*2, .0044, r*.55], GILT, cone=0), box("b", [x, y+.0004, z], [r*.55, .0044, r*2], GILT), box("c", [x, y+.0004, z], [r*.85, .0044, r*.85], GILT, rotate=[0, 45, 0])])
    arrows = []
    for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        L_ = .088 if dz == 0 else .122
        arrows.append(rod(f"shaft{i}", (cx+dx*.056, y, dz*.056), (cx+dx*L_, y, dz*L_), .0022, GILT, 0))
        arrows.append(grp(f"head{i}", [S("prism", "tip", [0, 0, 0], [.020, .0042, .022], GILT)], at=[cx+dx*L_, y, dz*L_], rotate=[0, math.degrees(math.atan2(dx, dz)), 0]))
    dots = [cyl(f"dot{i}", [cx+.043*math.sin(a), y, .043*math.cos(a)], .0042, .0042, GILT, round=.5) for i, a in enumerate((math.radians(45), math.radians(135), math.radians(225), math.radians(315)))]
    deco = [ring_y("ring", .058, .0045), moon, star("star", cx+.022, -.006, .012), *arrows, *dots, plan_frame("frame_o", cx, 0, W-.056, D-.028, .0036, Th+.0002, GILT), plan_frame("frame_i", cx, 0, W-.076, D-.052, .002, Th+.0002, GILT)]
    plates = corners("plates", cx, 0, W/2-.019, D/2-.006, Th+.0006, GILT, .048)
    edge = grp("edge_plate", [box("strap", [W/2-.006, Th+.002, .02], [.030, .006, .040], GILT, round=.25), box("down", [W/2+.001, Th/2+.004, .02], [.007, Th, .026], GILT, round=.3)])
    gem = ball("gem", [W/2-.012, Th+.004, .02], [.017, .012, .022], GEM)
    about = "A magic tome lying flat, spine to the left. Mass: two thick boards, a rounded spine and a page block. Cut: hollow fore edge, page lines. Added: raised spine bands with gilt lines, a ring with crescent moon and star, four compass arrows, double frame, corner plates, a clasp with a violet stone, ribbon marker."
    tg = T("spell_book", ["magic book", "grimoire", "spellbook"], {"Leather": "leather", "Leather_cover": "leather", "Paper": "paper", "Brass": "brass", "Brass_cover": "brass", "Gemstone_cover": "gemstone", "Cloth": "cloth"}, mount="surface", setting=["library", "home"],
           parts=hinge(["Leather_cover", "Brass_cover", "Gemstone_cover"], W, Th), sockets={"magic": {"for": "magic", "at": [cx, r4(Th+.02), 0], "size": .10}})
    return about, tg, [layer("Leather", base+[bands], .5), layer("Leather_cover", front, .5), layer("Paper", pages, .85), layer("Brass", [lines], .3, .85), layer("Brass_cover", deco+[plates, edge], .3, .85), layer("Gemstone_cover", [gem], .1), layer("Cloth", rib, .6)]

@design(DE+"cookbook")
def cookbook():
    W, D, Th = .225, .282, .058
    CR, BR, BR2, INK, FILL, RIB = "#f0dfb8", "#8d5a36", "#9c6842", "#8a5432", "#d8a96a", "#c23f2c"
    base, front, pages, rib, bands, lines = book(W, D, Th, BR, BR2, RIB, "#e6c98c")
    board = [box("face", [.022, Th-.005, 0], [W-.044, .010, D], CR, round=.25)]
    spine_strip = box("strip", [-W/2+.030, Th-.005, 0], [.030, .0104, D+.0004], BR, round=.2)
    y = Th+.0002; cx = .022
    flo = []
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        px, pz = cx+sx*.070, sz*.125
        flo.append(grp(f"curl{i}", [grp("r", [cyl("o", [px-sx*.008, y, pz-sz*.008], .010, .002, INK), cyl("i", [px-sx*.008, y, pz-sz*.008], .0072, .02, INK, mode="sub")]),
                                    cyl("p", [px-sx*.008, y, pz-sz*.008], .0032, .002, INK), box("t1", [px-sx*.028, y, pz+sz*.002], [.022, .002, .0028], INK), box("t2", [px+sx*.002, y, pz-sz*.028], [.0028, .002, .022], INK)]))
    bz = .030
    bowl = [grp("bowl", [cyl("b", [cx, y, bz-.004], .5, .0036, FILL) | {"size": [.108, .0036, .112]}, box("half", [cx, y, bz+.05], [.2, .02, .10], FILL, mode="intersect")]),
            grp("bowl_line", [cyl("o", [cx, y+.0003, bz-.004], .5, .0034, INK) | {"size": [.114, .0034, .118]}, cyl("i", [cx, y, bz-.004], .5, .02, INK, mode="sub") | {"size": [.104, .02, .108]}, box("half", [cx, y, bz+.05], [.2, .02, .10], INK, mode="intersect")]),
            grp("mouth", [cyl("o", [cx, y+.0006, bz], .5, .0036, INK) | {"size": [.114, .0036, .036]}, cyl("i", [cx, y, bz], .5, .02, INK, mode="sub") | {"size": [.102, .02, .025]}]),
            box("foot", [cx, y+.0003, bz+.055], [.046, .0034, .006], INK)]
    def loop(n, w): return grp(n, [cyl("o", [0, 0, 0], .5, .0042, INK) | {"size": [w, .0042, .066]}, cyl("i", [0, 0, 0], .5, .02, INK, mode="sub") | {"size": [max(.003, w-.007), .02, .058]}], at=[0, 0, -.028])
    whisk = grp("whisk", [loop("l1", .040), loop("l2", .020), box("wire", [0, 0, -.028], [.0028, .0042, .064], INK), box("collar", [0, 0, -.062], [.011, .005, .010], INK, round=.2),
                          rod("handle", (0, 0, -.066), (0, 0, -.108), .0062, BR2, 1)], at=[cx-.004, y+.0012, bz+.010], rotate=[0, -22, 0])
    deco = [plan_frame("frame", cx, 0, W-.078, D-.034, .0022, y, INK, .002), *flo, *bowl, whisk]
    about = "A hardback cookbook lying flat, spine to the left. Mass: two boards, a rounded cloth spine and a page block. Cut: hollow fore edge, page lines. Added: cream front face, spine bands, a printed frame with corner curls, a drawing of a mixing bowl with a whisk, red ribbon marker."
    tg = T("cookbook", ["recipe book", "cooking book"], {"Leather": "leather", "Leather_cover": "leather", "Paper": "paper", "Paper_cover": "paper", "Cloth": "cloth"}, mount="surface", setting=["kitchen", "home"],
           parts=hinge(["Leather_cover", "Paper_cover"], W, Th))
    return about, tg, [layer("Leather", base+[bands, lines], .55), layer("Leather_cover", [spine_strip], .55), layer("Paper", pages, .85), layer("Paper_cover", [grp("face", board+[box("off", [-W/2+.030, Th, 0], [.031, .05, D+.1], CR, mode="sub")]), *deco], .7), layer("Cloth", rib, .6)]

# ================================================================= BOTTLES
GL = "#cfe6e2"
def glass(shapes): return layer("Clear_glass", shapes, .05, 0, transparency=.88)

@design(DE+"message_in_a_bottle")
def message_in_a_bottle():
    PAPER, PAPER2, CORK, TWINE = "#e6cf9c", "#c8ab74", "#b98a55", "#9a7240"
    out = [[.064, 0], [.071, .008], [.072, .060], [.072, .160], [.068, .181], [.052, .201], [.031, .215], [.0245, .228], [.0245, .268]]
    inn = [[.058, .009], [.066, .016], [.066, .160], [.062, .178], [.047, .196], [.027, .210], [.019, .226], [.019, .290]]
    bottle = [grp("b", [lathe("outer", [0, .134, 0], [[r, r4(y-.134)] for r, y in out], GL), lathe("inner", [0, .150, 0], [[r, r4(y-.150)] for r, y in inn], GL, mode="sub"),
                        ball("window", [0, .104, .088], [.108, .158, .12], GL, mode="sub")]),
              grp("lip", [cyl("o", [0, .266, 0], .030, .012, GL, round=.5), cyl("i", [0, .266, 0], .019, .03, GL, mode="sub")]),
              grp("collar", [cyl("o", [0, .250, 0], .027, .006, GL, round=.6), cyl("i", [0, .250, 0], .019, .03, GL, mode="sub")]),
              grp("punt_ring", [cyl("o", [0, .006, 0], .069, .006, GL, round=.6), cyl("i", [0, .006, 0], .060, .03, GL, mode="sub")])]
    cork = [lathe("cork", [0, .273, 0], [[.0175, -.028], [.020, -.008], [.022, .004], [.0245, .008], [.026, .028]], CORK)]
    tilt = -15; a = math.radians(-tilt); R_, Ls = .0215, .150
    cy = .0085+Ls/2*math.cos(a)+R_*math.sin(a)
    roll = grp("roll", [cyl("tube", [0, 0, 0], R_, Ls, PAPER, round=.08),
                        grp("spiral", [cyl("o", [0, Ls/2, 0], .0165, .016, PAPER2), cyl("i", [0, Ls/2, 0], .0120, .03, PAPER2, mode="sub")], mode="sub"),
                        cyl("core", [0, Ls/2, 0], .0060, .016, PAPER2, mode="sub"),
                        box("flap", [R_-.002, 0, .001], [.006, Ls, .016], PAPER2, round=.2)], at=[.004, cy, 0], rotate=[0, 0, tilt])
    tie = grp("tie", [grp("band", [cyl("o", [0, 0, 0], R_+.0042, .007, TWINE, round=.5), cyl("i", [0, 0, 0], R_-.001, .03, TWINE, mode="sub")]),
                      ball("knot", [0, 0, R_+.004], .010, TWINE), rods("bow_r", [(0, 0, R_+.004), (.020, .008, R_+.004), (.019, -.006, R_+.004), (0, 0, R_+.004)], .0022, TWINE),
                      rods("bow_l", [(0, 0, R_+.004), (-.020, .008, R_+.004), (-.019, -.006, R_+.004), (0, 0, R_+.004)], .0022, TWINE),
                      rods("tails", [(-.010, -.030, R_+.004), (0, 0, R_+.004), (.008, -.032, R_+.004)], .0022, TWINE)], at=[.004, cy, 0], rotate=[0, 0, tilt])
    about = "Mass: a turned glass bottle with a real hollow, thick foot and rolled lip. Cut: an open window in the front of the glass, as on the snow globe, so the letter is seen. Added: cork stopper, a rolled letter leaning inside with its spiral end, twine tie with bow."
    tg = T("message_in_a_bottle", ["letter in a bottle", "bottle post"], {"Clear_glass": "clear_glass", "Cork": "cork", "Paper": "paper", "Rope": "rope"}, hollow=["Clear_glass"], setting=["harbour", "home"],
           parts={"cork": {"layers": ["Cork"], "joint": "loose"}})
    return about, tg, [glass(bottle), layer("Cork", cork, .9), layer("Paper", [roll], .85), layer("Rope", [tie], .9)]

@design(DE+"ship_in_a_bottle")
def ship_in_a_bottle():
    CORK, WOOD, WOOD2, HULL, DECK, SAIL, SEA, ROPE, BRASS = "#b98a55", "#7a3f1f", "#5e2f18", "#6b3a1e", "#c9995c", "#efe2bf", "#3f93a8", "#b48a52", "#c59a45"
    cy = .118; R_ = .078; x0 = -.150
    def turned(n, prof, c, **k):
        h = (prof[0][1]+prof[-1][1])/2
        return grp(n, [lathe("p", [0, h, 0], [[r, r4(y-h)] for r, y in prof], c)], at=[0, cy, 0], rotate=[0, 0, -90], **k)
    out = [[.064, x0], [.076, x0+.010], [R_, x0+.035], [R_, .075], [.070, .098], [.048, .118], [.031, .132], [.027, .145], [.027, .182]]
    inn = [[.058, x0+.008], [.072, x0+.018], [.072, .075], [.064, .095], [.043, .114], [.026, .129], [.021, .143], [.021, .200]]
    bottle = [grp("b", [turned("outer", out, GL), turned("inner", inn, GL, mode="sub"), ball("window", [-.030, cy+.006, .092], [.232, .118, .12], GL, mode="sub")]),
              grp("lip", [cyl("o", [.180, cy, 0], .032, .010, GL, axis="x", round=.5), cyl("i", [.180, cy, 0], .021, .03, GL, axis="x", mode="sub")])]
    cork = [grp("cork", [lathe("c", [0, 0, 0], [[.0195, -.022], [.022, -.002], [.026, .004], [.029, .030]], CORK)], at=[.198, cy, 0], rotate=[0, 0, -90])]
    wire = [grp("wrap", [cyl("o", [0, cy, 0], .030, .0042, BRASS, axis="x", round=.5), cyl("i", [0, cy, 0], .0255, .03, BRASS, axis="x", mode="sub")], at=[.156, 0, 0], repeat=lin(4, 1, 1, .0055, 0, 0))]
    def cradle(n, x):
        return grp(n, [box("board", [x, .034, 0], [.022, .060, .130], WOOD, round=.15),
                       cyl("seat", [x, cy, 0], R_-.001, .05, WOOD2, axis="x", mode="sub"), box("foot", [x, .008, 0], [.030, .016, .146], WOOD2, round=.2),
                       cyl("arch", [x, .010, 0], .024, .05, WOOD2, axis="x", mode="sub")])
    stand = [cradle("left", -.095), cradle("right", .040), box("rail", [-.028, .032, 0], [.135, .014, .022], WOOD, round=.25)]
    sea = [grp("sea", [turned("fill", [[r-.0002 if i else r, y] for i, (r, y) in enumerate(inn[:4])], SEA), box("level", [0, cy-.050+.3, 0], [.6, .6, .3], SEA, mode="sub")]),
           *[ball(f"wave{i}", [x, cy-.050, z], [.040, .009, .022], "#6fb6c4" if i % 2 else SEA) for i, (x, z) in enumerate(((-.115, .012), (-.075, -.022), (.052, .014), (.030, -.026), (-.040, .030), (-.010, -.030)))]]
    hy = cy-.052
    hull = [grp("hull", [poly("side", [(-.102, hy+.031), (-.082, hy), (.040, hy), (.078, hy+.027)], -.022, .022, HULL), ball("round", [-.008, hy+.030, 0], [.215, .075, .042], HULL, mode="intersect")]),
            box("deck", [-.012, hy+.0295, 0], [.140, .004, .030], DECK), box("stern", [-.078, hy+.037, 0], [.038, .018, .032], HULL, round=.15), box("fore", [.050, hy+.033, 0], [.026, .010, .026], HULL, round=.15),
            box("trim", [-.012, hy+.022, 0], [.165, .003, .046], DECK, round=.2), rod("bowsprit", (.066, hy+.028, 0), (.112, hy+.050, 0), .0024, WOOD2, 0)]
    masts, sails, rigging = [], [], []
    for i, (x, h) in enumerate(((-.058, .100), (-.008, .114), (.040, .094))):
        masts.append(rod(f"mast{i}", (x, hy+.02, 0), (x, hy+h, 0), .0026, WOOD2, .2))
        for j, (f, w, hh) in enumerate(((.46, .054, .031), (.73, .044, .026), (.93, .030, .017))):
            y = hy+h*f; ww = w*(1 if i == 1 else .86)
            br = math.radians(48); dx, dz = math.sin(br)*(ww/2+.002), math.cos(br)*(ww/2+.002); px, pz = math.cos(br)*.0022, -math.sin(br)*.0022
            masts.append(rod(f"yard{i}{j}", (x+px-dx, y+hh/2, pz-dz), (x+px+dx, y+hh/2, pz+dz), .0017, WOOD2, 0))
            sails.append(grp(f"sail{i}{j}", [cyl("o", [-.028, 0, 0], .0345, hh, SAIL), cyl("i", [-.028, 0, 0], .0318, hh+.02, SAIL, mode="sub"), box("clip", [.012, 0, 0], [.04, hh+.02, ww], SAIL, mode="intersect")], at=[x, y, 0], rotate=[0, 48, 0]))
        masts.append(box(f"flag{i}", [x-.009, hy+h-.002, 0], [.018, .008, .0022], "#c23f2c"))
    for n, pts in (("jib", [(.042, hy+.082), (.108, hy+.049), (.050, hy+.040)]), ("spanker", [(-.060, hy+.068), (-.060, hy+.040), (-.092, hy+.046)])):
        sails.append(poly(n, pts, -.0014, .0014, SAIL))
    rigging = [rod(f"stay{i}", a+(0,), b+(0,), .0009, ROPE, 0) for i, (a, b) in enumerate((((.112, hy+.050), (.040, hy+.094)), ((.040, hy+.094), (-.008, hy+.114)), ((-.008, hy+.114), (-.058, hy+.100)), ((-.058, hy+.100), (-.096, hy+.040))))]
    about = "Mass: a turned glass bottle lying on a wooden cradle stand. Cut: the hollow, and an open window in the front of the glass, as on the snow globe, so the ship is seen. Added: cork with wire binding, blue putty sea, a three-masted ship with rounded hull, raised stern, yards and bellied sails, jib and spanker, stays and pennants."
    tg = T("ship_in_a_bottle", ["ship bottle", "model ship in a bottle"], {"Clear_glass": "clear_glass", "Cork": "cork", "Brass": "brass", "Wood": "lumber", "Wood_ship": "lumber", "Cloth": "cloth", "Plastic_sea": "plastic"}, mount="surface", hollow=["Clear_glass"], setting=["home", "harbour"],
           parts={"cork": {"layers": ["Cork"], "joint": "loose"}})
    return about, tg, [glass(bottle), layer("Cork", cork, .9), layer("Brass", wire, .3, .8), layer("Wood", stand, .5), layer("Wood_ship", hull+masts+rigging, .5), layer("Cloth", sails, .8), layer("Plastic_sea", sea, .3)]

# ================================================================= ORIGAMI
@design(DE+"origami")
def origami():
    A_, B_, C_, D_ = "#f7f6f2", "#e4e3e0", "#eeede9", "#d6d6d6"
    def tri(n, a, b, c, col, t=.0026):
        a, b, c = (np.array(v, float) for v in (a, b, c))
        u = b-a; l = np.linalg.norm(u); u /= l; nn = np.cross(u, c-a); nn /= np.linalg.norm(nn); v = np.cross(nn, u)
        pc = (float((c-a).dot(u)), float((c-a).dot(v)))
        return grp(n, [poly("p", [(0, 0), (float(l), 0), pc], -t/2, t/2, col)], at=[r4(q) for q in a], rotate=[r4(q) for q in euler(np.column_stack([u, v, nn]))])
    F, Bk, K1, K2, Lf, Top = (0, .050, .034), (0, .050, -.034), (0, .001, .012), (0, .001, -.012), (.020, .040, 0), (0, .056, 0)
    out = []
    for sg in (1, -1):
        m = lambda p: (p[0]*sg, p[1], p[2])
        side_ = [tri("belly", K1, K2, m(Lf), B_), tri("front", K1, m(Lf), F, C_), tri("rear", K2, Bk, m(Lf), D_), tri("up_f", m(Lf), Top, F, A_), tri("up_b", m(Lf), Bk, Top, C_),
                 tri("neck", m((.011, .040, .020)), (0, .006, .016), (0, .112, .074), A_), tri("neck_top", m((.011, .040, .020)), (0, .112, .074), (0, .054, .022), C_),
                 tri("head", (0, .112, .074), m((.004, .099, .074)), (0, .086, .097), B_), tri("head_top", (0, .112, .074), (0, .086, .097), m((.0015, .099, .085)), A_),
                 tri("tail", m((.011, .040, -.020)), (0, .006, -.016), (0, .116, -.078), C_), tri("tail_top", m((.011, .040, -.020)), (0, .116, -.078), (0, .054, -.022), A_),
                 tri("wing", m((.008, .047, .028)), m((.008, .047, -.030)), m((.089, .070, -.014)), A_), tri("wing_fold", m((.008, .047, -.004)), m((.008, .047, -.030)), m((.089, .070, -.014)), C_, .0034)]
        out.append(grp(f"side{sg}", side_))
    about = "A folded paper crane: flat paper facets with sharp folds, as origami is. Mass: a faceted body standing on its keel. Added: long raised neck with the head folded down, pointed tail, two spread wings, both sides alike; slightly different whites show the folds."
    tg = T("origami", ["paper crane", "origami crane", "paper bird"], {"Paper": "paper"}, mount="surface", setting=["home", "school"], depicts="crane")
    return about, tg, [layer("Paper", out, .85)]

# ================================================================= SHEET MUSIC
@design(DE+"sheet_music")
def sheet_music():
    BLK, BLK2, PAPER, INK = "#23252b", "#3a3d45", "#f3ecd8", "#1d1b1a"
    hub = .34
    legs = []
    for i, a in enumerate((0, 120, 240)):
        r_ = math.radians(a); d = (math.sin(r_), math.cos(r_))
        foot = (d[0]*.30, .016, d[1]*.30)
        legs += [rod(f"leg{i}", (0, hub, 0), foot, .011, BLK, .5), ball(f"foot{i}", [foot[0], .017, foot[2]], .034, BLK2),
                 rod(f"brace{i}", (0, .13, 0), (d[0]*.16, hub-(hub-.016)*.16/.30, d[1]*.16), .007, BLK2, .5)]
    post = [rod("lower", (0, .11, 0), (0, .70, 0), .016, BLK), rod("upper", (0, .68, 0), (0, 1.09, -.01), .0105, BLK2),
            cyl("hub", [0, hub, 0], .028, .050, BLK2, round=.2), cyl("slider", [0, .13, 0], .025, .040, BLK2, round=.2), cyl("lock", [0, .70, 0], .023, .050, BLK2, round=.25),
            rod("screw", (0, .70, 0), (.050, .70, 0), .006, BLK), ball("knob", [.052, .70, 0], [.018, .030, .030], BLK)]
    desk = [box("plate", [0, 0, 0], [.52, .34, .010], BLK, round=.25), box("top_lip", [0, .170, .004], [.52, .014, .016], BLK2, round=.4),
            box("ledge", [0, -.170, .026], [.54, .016, .060], BLK, round=.3), box("ledge_lip", [0, -.158, .053], [.54, .024, .008], BLK2, round=.4),
            box("back_hub", [0, -.05, -.020], [.07, .09, .032], BLK2, round=.3), rod("tilt", (-.045, -.06, -.022), (.045, -.06, -.022), .009, BLK)]
    pages = []
    rng = random.Random(3)
    for k, x in enumerate((-.114, .114)):
        pg = [box("sheet", [x, .004, .0085], [.224, .318, .007], PAPER)]
        for i in range(5):
            y = .112-i*.056
            pg.append(grp(f"staff{i}", [box("line", [0, 0, 0], [.194, .0017, .0024], INK)], at=[x, y, .012], repeat=lin(1, 5, 1, 0, .0062, 0)))
            pg.append(box(f"clef{i}", [x-.090, y, .0125], [.0052, .034, .0026], INK, round=1))
            pg.append(cyl(f"clef_eye{i}", [x-.090, y-.004, .0125], .0062, .0026, INK, axis="z"))
            for bx in (x-.008, x+.097): pg.append(box(f"bar{i}_{int(bx*1000)}", [bx, y, .012], [.0018, .027, .0024], INK))
            for j in range(7):
                nx = x-.068+j*.0245+(.006 if j >= 3 else 0); ny = y+rng.randint(-3, 4)*.0031
                pg.append(grp(f"note{i}_{j}", [box("head", [nx, ny, .0128], [.0098, .0070, .0028], INK, round=1), box("stem", [nx+.0042, ny+.011, .0128], [.0018, .022, .0026], INK)]))
        pg.append(box("title", [x, .143, .012], [.090, .0075, .0024], INK, round=.5))
        pages.append(grp(f"page{k}", pg))
    at, rot_ = [0, 1.17, .012], [-16, 0, 0]
    about = "Mass: a folding tripod with a two-stage post and a tilted desk. Added: braces and rubber feet, height clamp with knob, desk ledge with lip, two sheets of music with raised staves, clefs, bar lines and notes."
    tg = T("music_stand", ["sheet music", "music stand", "score"], {"Steel": {"material": "steel", "finish": ["painted"]}, "Paper": "paper"}, setting=["school", "theatre", "home"])
    return about, tg, [layer("Steel", [grp("tripod", legs+post), grp("desk", desk, at=at, rotate=rot_)], .4, .4), layer("Paper", [grp("music", pages, at=at, rotate=rot_)], .85)]

# ================================================================= CHANGING TABLE
@design(FU+"changing_table")
def changing_table():
    W1, W2, W3, PAD, PAD2 = "#b9783f", "#c8894c", "#9c6232", "#f1efea", "#d9d7d2"
    X, Z, H = .50, .27, 1.02
    posts = [grp("post", [box("p", [X-.028, H/2, Z-.028], [.056, H, .056], W1, round=.2), ball("cap", [X-.028, H, Z-.028], [.064, .040, .064], W2)], mirror="xz")]
    def rail(n, y, h): return [box(f"{n}_fb", [0, y, Z-.028], [2*X-.09, h, .028], W2, round=.15, mirror="z"), box(f"{n}_side", [X-.028, y, 0], [.028, h, 2*Z-.09], W2, round=.15, mirror="x")]
    shelves = [box(f"shelf{i}", [0, y, 0], [2*X-.06, .026, 2*Z-.06], W3, round=.1) for i, y in enumerate((.17, .50, .835))]
    skirts = rail("skirt0", .14, .060)+rail("skirt1", .47, .060)+rail("apron", .815, .070)
    tray = [box("end", [X-.028, .945, 0], [.026, .060, 2*Z-.07], W2, round=.35, mirror="x"),
            box("front", [0, .920, Z-.028], [2*X-.09, .050, .028], W2, round=.35),
            grp("crest", [box("b", [0, .995, -Z+.028], [2*X-.09, .19, .028], W2, round=.1), cyl("arc", [0, 1.090-.62, -Z+.028], .62, .06, W2, axis="z", mode="intersect"), box("low", [0, .86, -Z+.028], [1.2, .07, .2], W2, mode="sub")])]
    slats = [grp("slat", [box("s", [0, 0, 0], [.018, .29, .030], W2, round=.3)], at=[X-.028, z, 0], repeat=lin(1, 1, 4, 0, 0, .088)) for z in ()]
    slats = [grp(f"slats{i}", [grp("row", [box("s", [0, 0, 0], [.018, h, .032], W2, round=.35)], at=[X-.028, y, 0], repeat=lin(1, 1, 4, 0, 0, .088))], mirror="x") for i, (y, h) in enumerate(((.320, .28), (.660, .30)))]
    pad = [grp("pad", [box("base", [0, .880, .0], [2*X-.10, .066, 2*Z-.09], PAD, round=.45),
                       box("bolster", [X-.095, .915, 0], [.085, .075, 2*Z-.10], PAD, round=.85, mirror="x", blend=.012),
                       grp("quilt", [box("q", [0, .915, 0], [.008, .03, .5], PAD2, rotate=[0, 40, 0])], repeat=lin(7, 1, 1, .11, 0, 0), mode="sub", blend=.006),
                       grp("quilt2", [box("q", [0, .915, 0], [.008, .03, .5], PAD2, rotate=[0, -40, 0])], repeat=lin(7, 1, 1, .11, 0, 0), mode="sub", blend=.006),
                       box("trim", [0, 0, 0], [3, 3, 2*Z-.092], PAD, mode="intersect")])]
    about = "Mass: four round-capped posts carrying three shelves. Cut: an arched crest board at the back. Added: skirting rails, a changing tray with low front and ends, end slats on both sides, a soft quilted mattress with raised side bolsters. Shelves are left empty."
    tg = T("changing_table", ["diaper table", "nappy changing table", "baby changing station"], {"Wood": "lumber", "Cloth": "cloth"}, setting=["home", "bedroom"], parts={"pad": {"layers": ["Cloth"], "joint": "loose"}})
    return about, tg, [layer("Wood", posts+shelves+skirts+tray+slats, .55), layer("Cloth", pad, .8)]

# ================================================================= HOSPITAL BED
@design(FU+"hospital_bed")
def hospital_bed():
    CREAM, BLUE, STEEL, STEEL2, SHEET, FOLD, TYRE, DARK = "#dcdad0", "#4d86bd", "#aab0b6", "#c9ced3", "#f4f5f6", "#d9e2ea", "#33363c", "#565b63"
    hz = -.26; tilt = 28
    def boards(n, z, h, sg):
        return grp(n, [box("panel", [0, .34+h/2, z], [1.00, h, .050], CREAM, round=.2),
                       rrect("round", 1.00, h, .15, -.04, .04, CREAM, at=(0, .34+h/2, z), mode="intersect"),
                       box("grip", [0, .34+h-.075, z], [.30, .045, .2], DARK, mode="sub", round=.6),
                       box("inset", [0, .34+h*.42, z+sg*.030], [.74, h*.34, .016], BLUE, mode="sub", round=.2),
                       box("colour", [0, .34+h*.42, z+sg*.020], [.735, h*.34-.005, .012], BLUE, round=.2)])
    plastic = [boards("head_board", -1.045, .72, -1), boards("foot_board", 1.045, .60, 1),
               grp("bumper", [cyl("b", [.510, .46, 1.04], .040, .090, BLUE, round=.35), cyl("c", [.510, .46, -1.04], .040, .090, BLUE, round=.35)], mirror="x")]
    frame = [box("rail", [.445, .485, 0], [.050, .085, 2.04], CREAM, round=.25, mirror="x"),
             grp("cross", [box("c", [0, .48, 0], [.90, .040, .060], STEEL)], repeat=lin(1, 1, 5, 0, 0, .46)),
             box("end_bar", [0, .47, 1.015], [.96, .070, .030], CREAM, round=.2, mirror="z")]
    base = [box("chassis", [.375, .215, 0], [.060, .055, 1.72], CREAM, round=.25, mirror="x"), box("tie", [0, .215, .62], [.76, .050, .070], CREAM, round=.2, mirror="z"),
            rod("col_a", (.30, .22, .55), (.30, .47, .25), .030, STEEL, .2, mirror="x"), rod("col_b", (.30, .22, -.55), (.30, .47, -.25), .030, STEEL, .2, mirror="x"),
            rod("link_a", (.30, .22, .10), (.30, .44, .38), .017, STEEL2, .2, mirror="x"), rod("link_b", (.30, .22, -.10), (.30, .44, -.38), .017, STEEL2, .2, mirror="x"),
            box("motor", [0, .40, .10], [.24, .10, .34], DARK, round=.2), rod("ram", (0, .40, -.06), (0, .47, -.44), .022, STEEL2, .2)]
    casters, wheels = [], {}
    for i, (x, z) in enumerate(((.40, .86), (-.40, .86), (.40, -.86), (-.40, -.86))):
        casters += [cyl(f"stem{i}", [x, .175, z], .022, .055, STEEL), grp(f"fork{i}", [box("f", [x, .120, z], [.074, .085, .070], STEEL, round=.3), box("gap", [x, .09, z], [.046, .09, .2], STEEL, mode="sub")]),
                    rod(f"axle{i}", (x-.036, .078, z), (x+.036, .078, z), .009, STEEL2)]
        wheels[f"Rubber_wheel_{i+1}"] = [grp("wheel", [cyl("tyre", [x, .078, z], .078, .040, TYRE, axis="x", round=.5), cyl("hub", [x, .078, z], .034, .044, STEEL2, axis="x", round=.3)])]
    def rails(n, z0, z1, y0):
        m = 3
        return [rods(f"{n}_top", [(.502, y0+.02, z0), (.502, y0+.27, z0+.05), (.502, y0+.27, z1-.05), (.502, y0+.02, z1)], .017, STEEL2),
                rod(f"{n}_mid", (.502, y0+.14, z0+.025), (.502, y0+.14, z1-.025), .011, STEEL),
                *[rod(f"{n}_p{j}", (.502, y0, z0+(z1-z0)*(j+1)/(m+1)), (.502, y0+.27, z0+(z1-z0)*(j+1)/(m+1)), .012, STEEL) for j in range(m)],
                box(f"{n}_bar", [.485, y0+.015, (z0+z1)/2], [.036, .045, z1-z0+.03], STEEL, round=.3)]
    side_rails = [grp("rails", rails("upper", -.88, -.22, .52)+rails("lower", .20, .82, .52), mirror="x")]
    def mattress(n, z0, z1): return box(n, [0, .60, (z0+z1)/2], [.90, .15, z1-z0], SHEET, round=.35)
    flat = [mattress("mattress_low", hz-.03, 1.005), box("blanket", [0, .615, .50], [.915, .145, 1.02], FOLD, round=.35), box("cuff", [0, .655, .02], [.925, .080, .16], SHEET, round=.5),
            box("crease", [.20, .70, .62], [.015, .03, .55], FOLD, mode="sub", blend=.03, rotate=[0, 18, 0])]
    up = [grp("head_up", [mattress("mattress_top", -.76, .03), box("pillow", [0, .725, -.47], [.64, .13, .40], "#ffffff", round=.9),
                          box("dent", [0, .84, -.46], [.30, .12, .18], "#ffffff", mode="sub", round=1, blend=.05), box("deck", [0, .515, -.36], [.86, .022, .74], STEEL, round=.2)], at=[0, 0, 0])]
    a = math.radians(tilt); py = .56
    up[0]["rotate"] = [tilt, 0, 0]; up[0]["at"] = [0, r4(py-(py*math.cos(a)-hz*math.sin(a))), r4(hz-(py*math.sin(a)+hz*math.cos(a)))]
    control = [box("panel", [.475, .50, .72], [.022, .065, .17], DARK, round=.3, mirror="x"), grp("keys", [box("k", [.489, .50, 0], [.008, .024, .028], BLUE, round=.4)], at=[0, 0, .72], repeat=lin(1, 1, 3, 0, 0, .048), mirror="x")]
    about = "Mass: a long bed deck on a lifting chassis with four castors. Cut: hand grips and colour insets in the end boards. Added: head and foot boards with corner bumpers, mattress with a raised head section, pillow, turned-back blanket, side rails with posts on both sides, lift arms, motor, control panels."
    mats = {"Plastic": "plastic", "Steel": "steel", "Cloth": "cloth", "Cloth_head": "cloth", **{n: "rubber" for n in wheels}}
    parts = {f"wheel_{i+1}": {"layers": [f"Rubber_wheel_{i+1}"], "joint": "spin", "pivot": [x, .078, z], "axis": [1, 0, 0]} for i, (x, z) in enumerate(((.40, .86), (-.40, .86), (.40, -.86), (-.40, -.86)))}
    tg = T("hospital_bed", ["medical bed", "sickbed", "patient bed"], mats, hollow=["Plastic"], setting=["hospital"], parts=parts)
    return about, tg, [layer("Plastic", plastic+control, .4), layer("Steel", frame+base+casters+side_rails, .35, .5), layer("Cloth", flat, .85), layer("Cloth_head", up, .85), *[layer(n, v, .8) for n, v in wheels.items()]]

def write(names, cand="c01"):
    for t in names:
        path, fn = FUN[t]; about, tg, layers = fn()
        d = ROOT/path/"candidates"; d.mkdir(parents=True, exist_ok=True)
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d/f"{cand}.json", "w"), indent=1, default=float); print(t, cand)
if __name__ == "__main__":
    for extra in ("ev2_b04b.py",):
        pass
    write(sys.argv[1:] or list(FUN))
