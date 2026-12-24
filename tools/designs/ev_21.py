"""Fun vehicles and toys. python tools/designs/ev_21.py [id ...] [cNN]. Facing +Z, on y = 0."""
from ev_10 import *
from ev_11 import thing, part
from sdfkit import ring, rad

VEH = ("tractor", "bulldozer", "jet", "sailboat", "submarine", "scooter", "spaceship", "ufo", "wheelchair")
def T(is_, aka, about, layers, parts=None, hollow=(), painted=(), setting="street"):
    a, t, out = thing(is_, aka, about, layers, parts=parts, hollow=hollow, setting=(setting,))
    for n in painted: t["layers"][n]["finish"] = ["painted"]
    return a, t, out
def spin(layers, at, axis=(1, 0, 0)): return part(layers, "spin", list(at), list(axis))
def wheelset(parts, pos, rim=SILVER):
    """pos: (x, z, R, W) per wheel -> layer tuples."""
    out = []
    for i, (x, z, R, W) in enumerate(pos, 1):
        t, s = wheel(x, R, z, R, W, rim); out += [(f"Rubber_wheel_{i}", "rubber", t), (f"Steel_wheel_{i}", "steel", s)]
        parts[f"wheel_{i}"] = spin([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], (x, R, z))
    return out
def poly(n, pts, x, th, c, **k):
    """Flat convex plate in the z-y plane at x, `th` thick; pts are (z, y)."""
    zs, ys = [p[0] for p in pts], [p[1] for p in pts]; cz, cy = sum(zs)/len(zs), sum(ys)/len(ys)
    kids = [box("sheet", [x, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2], [th, max(ys)-min(ys), max(zs)-min(zs)], c)]
    for i, (p, q) in enumerate(zip(pts, pts[1:]+pts[:1])):
        kids.append(slant(f"edge{i}", p, q, ((p[0]+q[0])/2-cz, (p[1]+q[1])/2-cy), c))
    return grp(n, kids, **k)
def flat(n, pts, y, th, c, **k):
    """Flat convex plate lying level at height y; pts are (x, z)."""
    return grp(n, [poly("p", [(z, -x) for x, z in pts], 0, th, c, rotate=[0, 0, 90])], at=[0, y, 0], **k)
def sp(n, pts, c, b=0): return spl(n, pts, c, b)

def tractor():
    red, dk, cream = "#d8301f", "#3a4047", "#f3efe2"
    body = [span("hood", -.40, .40, .78, 1.38, .15, 1.55, red, round=.25), span("belly", -.30, .30, .42, .82, -.9, 1.5, dk, round=.15),
            span("deck", -.56, .56, .76, .86, -1.05, .25, dk), span("dash", -.34, .34, .8, 1.4, .02, .22, red, round=.2),
            span("grille", -.30, .30, .86, 1.28, 1.51, 1.58, dk), grp("bars", [box("bar", [0, 0, 1.59], [.54, .035, .04], SILVER)], at=[0, 1.07, 0], repeat=lin(1, 4, 1, 0, .1, 0)),
            grp("vents", [box("v", [.40, 1.1, .8], [.04, .34, .06], dk, mode="sub")], mode="sub", mirror="x", repeat=lin(1, 1, 5, 0, 0, .16)),
            rod("stack", (.22, 1.3, .9), (.22, 2.15, .9), .065, dk), rod("cap", (.22, 2.1, .9), (.22, 2.22, .9), .085, dk),
            rod("rear_axle", (-.85, .75, -.7), (.85, .75, -.7), .09, dk), rod("front_axle", (-.72, .42, 1.15), (.72, .42, 1.15), .07, dk),
            rod("column", (0, 1.3, .08), (0, 1.62, -.2), .04, dk), grp("steer", [cyl("o", [0, 0, 0], .2, .05, BLACK), cyl("i", [0, 0, 0], .14, .2, BLACK, mode="sub"), box("spoke", [0, 0, 0], [.32, .04, .05], BLACK), box("spoke2", [0, 0, 0], [.05, .04, .32], BLACK)], at=[0, 1.62, -.2], rotate=[-40, 0, 0]),
            grp("posts", [rod("front", (.50, .8, .2), (.50, 2.35, .12), .04, dk), rod("rear", (.50, .8, -1.0), (.50, 2.35, -.95), .04, dk)], mirror="x"),
            span("roof", -.64, .64, 2.33, 2.47, -1.12, .28, cream, round=.4),
            grp("fender", [xcyl("o", [0, 0, 0], .92, .34, red), xcyl("i", [0, 0, 0], .82, 1, red, mode="sub"), span("low", -1, 1, -1.5, .25, -1.5, 1.5, red, mode="sub")], at=[.70, .75, -.7], mirror="x")]
    seat = [span("base", -.22, .22, .98, 1.12, -.72, -.36, BLACK, round=.4), span("back", -.22, .22, 1.1, 1.55, -.8, -.68, BLACK, round=.4), span("post", -.08, .08, .82, 1.0, -.62, -.46, BLACK)]
    lamps = [zcyl("lamp", [.24, 1.25, 1.55], .075, .09, "#fffbe0", mirror="x", round=.4)]
    parts = {}
    w = wheelset(parts, [(.85, -.7, .75, .36), (-.85, -.7, .75, .36), (.72, 1.15, .42, .22), (-.72, 1.15, .42, .22)], rim="#f5c518")
    return T("tractor", ["farm tractor"], "Red farm tractor: big rear wheels, small front wheels, grille, exhaust stack, open cab with cream roof.",
             [("Steel", "steel", body), ("Leather_seat", "leather", seat), ("Plastic_lamps", "plastic", lamps), *w], parts=parts, painted=("Steel",), setting="farm")

def bulldozer():
    y, dk, tr = "#f7b916", "#3a4047", "#2b2d31"
    track = [grp("belt", [xcyl("a", [0, .45, .95], .45, .46, tr), xcyl("b", [0, .45, -.95], .45, .46, tr), span("mid", -.23, .23, 0, .9, -.95, .95, tr),
                          grp("hole", [xcyl("a", [0, .45, .95], .32, 1, "#17181b"), xcyl("b", [0, .45, -.95], .32, 1, "#17181b"), span("mid", -.5, .5, .13, .77, -.95, .95, "#17181b")], mode="sub"),
                          grp("tread", [box("t", [0, 0, 0], [.6, .08, .07], "#17181b", mode="sub", mirror="x")], mode="sub", at=[0, .9, 0], repeat=lin(1, 1, 9, 0, 0, .24)),
                          grp("tread2", [box("t", [0, 0, 0], [.6, .08, .07], "#17181b")], mode="sub", at=[0, 0, 0], repeat=lin(1, 1, 9, 0, 0, .24))], at=[.72, 0, 0], mirror="x")]
    rollers = [grp("roll", [*[xcyl(f"w{i}", [0, .45 if i != 1 else .31, z], .34 if i != 1 else .2, .28, "#8d959d") for i, z in enumerate((.95, 0, -.95))],
                            *[xcyl(f"h{i}", [0, .45 if i != 1 else .31, z], .09, .40, y) for i, z in enumerate((.95, 0, -.95))],
                            span("frame", -.08, .08, .26, .48, -.95, .95, dk)], at=[.72, 0, 0], mirror="x")]
    body = [span("chassis", -.60, .60, .35, .95, -1.0, 1.0, dk), span("hood", -.44, .44, .9, 1.55, .1, 1.25, y, round=.2), span("tail", -.62, .62, .9, 1.3, -1.25, .2, y, round=.15),
            grp("vents", [box("v", [0, 0, 1.25], [.6, .05, .06], dk, mode="sub")], mode="sub", at=[0, 1.22, 0], repeat=lin(1, 5, 1, 0, .11, 0)),
            span("cab", -.50, .50, 1.25, 2.4, -1.05, .05, y, round=.08), span("win_f", -.40, .40, 1.62, 2.22, -.1, .2, y, mode="sub"),
            span("win_b", -.40, .40, 1.62, 2.22, -1.2, -.9, y, mode="sub"), span("win_s", -.6, .6, 1.62, 2.22, -.92, -.08, y, mode="sub"),
            span("roof", -.58, .58, 2.36, 2.48, -1.13, .13, dk, round=.3), rod("stack", (.24, 1.5, .7), (.24, 2.2, .7), .07, dk),
            grp("arm", [rod("a", (.95, .5, .3), (.95, .55, 1.6), .08, dk), rod("piston", (.45, 1.1, 1.0), (.6, .7, 1.66), .05, SILVER), rod("pin", (.7, .5, .3), (.98, .5, .3), .08, dk)], mirror="x")]
    glass = [span("pane", -.43, .43, 1.6, 2.24, -1.02, .02, GLASS)]
    blade = [grp("blade", [xcyl("o", [0, .62, 2.3], .72, 2.3, y), xcyl("i", [0, .62, 2.36], .66, 2.6, y, mode="sub"), span("keep", -1.3, 1.3, .08, 1.18, 1.3, 1.9, y, mode="intersect")]),
             span("edge", -1.15, 1.15, .05, .2, 1.72, 1.92, SILVER)]
    return T("bulldozer", ["dozer", "digger"], "Yellow bulldozer on two crawler tracks, curved front blade on push arms, glazed cab.",
             [("Rubber_tracks", "rubber", track), ("Steel_rollers", "steel", rollers), ("Steel", "steel", body), ("Clear_glass", "clear_glass", glass), ("Steel_blade", "steel", blade)], painted=("Steel", "Steel_blade"), setting="street")

def jet():
    w, blue, dk = "#f4f6f8", "#2f7fd0", "#3a4047"; Y = 1.35
    body = [grp("fus", [lathe("fuselage", [0, 0, 0], [[.12, -2.8], [.34, -2.2], [.52, -1.4], [.56, -.6], [.56, 1.5], [.46, 2.15], [.28, 2.55], [0, 2.75]], w)], at=[0, Y, 0], rotate=[90, 0, 0])]
    wings = [flat("wing", [(.3, .75), (2.9, -.65), (2.9, -1.05), (.3, -.55)], Y-.22, .14, blue, mirror="x"),
             flat("stab", [(.05, -2.25), (1.2, -2.95), (1.2, -3.2), (.05, -2.85)], 2.95, .11, blue, mirror="x"),
             poly("fin", [(-1.75, Y+.35), (-2.65, 3.0), (-3.15, 3.0), (-2.7, Y+.2)], 0, .16, blue),
             flat("tips", [(2.82, -.6), (3.0, -.7), (3.0, -1.08), (2.82, -1.06)], Y-.15, .26, w, mirror="x")]
    eng = [grp("engine", [zcyl("nac", [.78, Y+.18, -1.65], .27, .95, blue, round=.25), zcyl("intake", [.78, Y+.18, -1.15], .19, .4, dk, mode="sub"), zcyl("fan", [.78, Y+.18, -1.33], .06, .12, SILVER, round=.6),
                          box("pylon", [.55, Y+.14, -1.65], [.4, .12, .45], w)], mirror="x")]
    glass = [grp("wins", [ball("win", [0, 0, 0], [.1, .22, .17], GLASS)], at=[.545, Y+.14, .25], repeat=lin(1, 1, 7, 0, 0, .31), mirror="x"),
             grp("cockpit", [ball("pane", [.17, Y+.27, 2.1], [.3, .24, .34], "#24435e")], mirror="x")]
    stripe = [span("stripe", .50, .575, Y-.12, Y-.04, -1.3, 1.7, blue, mirror="x")]
    parts = {}; gear = []
    for i, (x, z) in enumerate(((0, 1.7), (.6, -.4), (-.6, -.4)), 1):
        body.append(rod(f"strut{i}", (x*.4, Y-.3, z), (x, .25, z), .055, SILVER))
        gear += [(f"Rubber_wheel_{i}", "rubber", [xcyl("tyre", [x, .25, z], .25, .22, TYRE, round=.5), xcyl("bore", [x, .25, z], .13, .5, TYRE, mode="sub")]),
                 (f"Steel_wheel_{i}", "steel", [xcyl("hub", [x, .25, z], .14, .2, SILVER, round=.3)])]
        parts[f"wheel_{i}"] = spin([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], (x, .25, z))
    return T("jet", ["airplane", "jet plane", "aeroplane", "passenger jet"], "Small friendly passenger jet: white fuselage, blue swept wings, two rear engines, T tail, round windows.",
             [("Aluminium", "aluminium", body+stripe), ("Aluminium_wings", "aluminium", wings+eng), ("Clear_glass", "clear_glass", glass), *gear], parts=parts, painted=("Aluminium", "Aluminium_wings"), setting="street")

def sailboat():
    red, white, wood, sail = "#d8341f", "#f4f1e6", "#c58b4a", "#fbf7ea"
    hullp = [(0, .72, -1.55, .46), (0, .70, -.4, .72), (0, .72, .8, .56), (0, .84, 1.95, .07)]
    hull = [sp("hull", hullp, red), span("top", -1, 1, .80, 3, -3, 3, white, mode="sub"), span("flat", -1, 1, -1, .12, -3, 3, red, mode="sub"), span("transom", -1, 1, -1, 3, -3, -1.75, white, mode="sub"),
            grp("band", [sp("s", [(x, y, z, r+.02) for x, y, z, r in hullp], white), span("k", -1, 1, .66, .775, -1.73, 3, white, mode="intersect")]),
            span("keel", -.09, .09, 0, .3, -.9, .8, red, round=.3)]
    deck = [grp("deck", [sp("s", [(x, y, z, r-.05) for x, y, z, r in hullp], wood), span("k", -1, 1, .77, .85, -1.68, 3, wood, mode="intersect"),
                         span("planks", -.008, .008, .83, 1, -3, 3, "#8a5a2c", mode="sub", repeat=lin(9, 1, 1, .16, 0, 0))]),
            span("cabin", -.34, .34, .83, 1.12, -.75, .05, white, round=.15), span("cabin_top", -.38, .38, 1.10, 1.17, -.79, .09, wood),
            zcyl("port", [0, .98, .05], .08, .04, "#35566f")]
    wood_ = [rod("mast", (0, .7, .35), (0, 4.0, .35), .06, "#8a5a2c"), rod("boom", (0, 1.35, .38), (0, 1.35, -1.55), .05, "#8a5a2c"), rod("tiller", (0, .95, -1.6), (0, 1.02, -1.2), .045, "#8a5a2c"),
             rod("tpost", (0, .78, -1.6), (0, .98, -1.6), .05, "#8a5a2c")]
    cloth = [poly("main", [(.33, 1.38), (.33, 3.85), (-1.45, 1.38)], 0, .08, sail), poly("jib", [(.40, 3.55), (1.95, .90), (.40, 1.18)], 0, .08, sail),
             poly("flag", [(.36, 3.98), (.36, 3.76), (-.02, 3.87)], 0, .09, red), poly("stripe", [(.30, 2.05), (.30, 2.35), (-.94, 2.05)], 0, .11, "#2f7fd0"),
             rod("stay", (0, 3.6, .38), (0, .83, 1.97), .025, "#8a8578"), rod("sheet", (0, 1.19, .41), (0, .83, .9), .025, "#8a8578")]
    return T("sailboat", ["sailing boat", "yacht", "boat"], "Small sailboat: red and white hull, plank deck with little cabin, mast, boom, white mainsail and jib, red pennant.",
             [("Wood_hull", "lumber", hull), ("Wood", "lumber", deck+wood_), ("Canvas", "canvas", cloth)], painted=("Wood_hull",), setting="harbour")

def submarine():
    y, dk, br, red = "#f9c21c", "#3a4047", "#c9962f", "#d8341f"; Y = .85
    hull = [ball("hull", [0, Y, 0], [1.55, 1.45, 3.7], y), span("tower", -.32, .32, Y+.5, Y+1.25, -.35, .55, y, round=.45), span("rim", -.36, .36, Y+1.18, Y+1.28, -.39, .59, red, round=.5),
            span("keel", -.2, .2, 0, .35, -.8, .8, dk, round=.3),
            rod("scope", (0, Y+1.2, .2), (0, Y+1.95, .2), .075, dk), rod("scope_head", (0, Y+1.93, .14), (0, Y+1.93, .42), .11, dk), zcyl("scope_lens", [0, Y+1.93, .43], .075, .05, "#8fd4ee"),
            flat("planes", [(.3, -1.2), (1.0, -1.55), (1.0, -1.8), (.2, -1.75)], Y, .1, red, mirror="x"),
            poly("fin_top", [(-1.1, Y+.35), (-1.65, Y+.95), (-1.9, Y+.95), (-1.75, Y+.1)], 0, .12, red), poly("fin_low", [(-1.1, Y-.35), (-1.65, Y-.8), (-1.9, Y-.8), (-1.75, Y-.1)], 0, .12, red),
            span("band", -1, 1, Y-.03, Y+.03, -3, 3, "#d79a0c", mode="seam", blend=.03)]
    ports = []; glass = []
    for i, z in enumerate((-.7, .05, .8)):
        x = .775*math.sqrt(1-(z/1.85)**2)
        ports.append(grp(f"port{i}", [xcyl("o", [0, 0, 0], .23, .12, br, round=.3), xcyl("i", [0, 0, 0], .155, .4, br, mode="sub"),
                                     ball("bolt", [.055, .19, 0], .06, br, repeat=rad(8, 0, "x")) if False else ball("bolt", [.06, .19, 0], .055, dk), ball("bolt2", [.06, -.19, 0], .055, dk), ball("bolt3", [.06, 0, .19], .055, dk), ball("bolt4", [.06, 0, -.19], .055, dk)], at=[x-.02, Y+.08, z], mirror="x"))
        glass.append(xcyl(f"pane{i}", [x-.02, Y+.08, z], .17, .08, "#5fb4d8", mirror="x", round=.2))
    ports.append(grp("bow", [zcyl("o", [0, 0, 0], .3, .14, br, round=.3), zcyl("i", [0, 0, 0], .21, .4, br, mode="sub")], at=[0, Y+.05, 1.81]))
    glass.append(zcyl("bow_pane", [0, Y+.05, 1.8], .23, .1, "#5fb4d8", round=.3))
    prop = [zcyl("shaft", [0, Y, -1.95], .08, .3, br), ball("nose", [0, Y, -2.1], .22, br),
            grp("blades", [ball("b", [0, .24, 0], [.2, .46, .07], br, rotate=[0, 25, 0])], at=[0, Y, -2.03], repeat=rad(3, 0, "z"))]
    return T("submarine", ["sub"], "Yellow submarine: brass portholes, conning tower with red rim and periscope, red fins, brass propeller.",
             [("Steel", "steel", hull), ("Brass", "brass", ports), ("Clear_glass", "clear_glass", glass), ("Brass_prop", "brass", prop)],
             parts={"propeller": spin(["Brass_prop"], (0, Y, -2.03), (0, 0, 1))}, painted=("Steel",), hollow=("Steel",), setting="harbour")

def scooter():
    c, dk, chrome = "#35c2b4", "#2b2d31", "#cfd5da"; R = .21
    body = [grp("cowl", [ball("o", [0, .45, -.45], [.46, .50, .86], c), span("low", -1, 1, -1, .30, -2, 2, c, mode="sub"), xcyl("arch", [0, R, -.58], R+.05, .16, c, mode="sub")]),
            span("floor", -.19, .19, .17, .26, -.2, .35, c, round=.4), span("link", -.14, .14, .2, .5, -.3, -.12, c, round=.3),
            grp("shield", [box("plate", [0, 0, 0], [.44, .66, .075], c, round=.5)], at=[0, .52, .38], rotate=[-14, 0, 0]),
            rod("column", (0, .38, .50), (0, 1.0, .33), .05, chrome),
            grp("fender", [xcyl("o", [0, 0, 0], R+.08, .17, c, round=.4), xcyl("i", [0, 0, 0], R+.025, .4, c, mode="sub"), span("low", -1, 1, -1, .02, -1, 1, c, mode="sub")], at=[0, R, .60]),
            rod("fork", (.08, R, .60), (.03, .55, .47), .03, chrome), rod("fork2", (-.08, R, .60), (-.03, .55, .47), .03, chrome),
            rod("axle_f", (-.09, R, .60), (.09, R, .60), .025, chrome), rod("axle_r", (-.1, R, -.58), (.1, R, -.58), .03, dk), rod("swing", (0, .34, -.35), (.085, R, -.58), .035, dk),
            rod("stand", (.05, .2, -.2), (.2, .015, -.22), .022, dk),
            ball("head", [0, 1.0, .33], [.30, .22, .22], c), rod("bar", (-.30, 1.02, .31), (.30, 1.02, .31), .026, chrome), ball("lamp", [0, 1.0, .43], [.15, .15, .08], "#fffbe0"),
            grp("mirror", [rod("s", (.16, 1.02, .31), (.25, 1.2, .29), .018, chrome), ball("m", [.26, 1.22, .29], [.12, .09, .045], chrome)], mirror="x"),
            ball("tail", [0, .50, -.87], [.14, .09, .08], "#d9221f")]
    seat = [ball("seat", [0, .70, -.42], [.30, .15, .66], "#7a4522"), ball("back", [0, .72, -.62], [.28, .16, .30], "#7a4522", blend=.05)]
    grips = [xcyl("grip", [.29, 1.02, .31], .042, .13, dk, mirror="x", round=.4), ball("mat", [0, .26, .08], [.28, .03, .38], dk)]
    parts = {}
    w = wheelset(parts, [(0, .60, R, .11), (0, -.58, R, .12)])
    return T("scooter", ["motor scooter", "moped", "vespa"], "Turquoise motor scooter: rounded rear cowl, leg shield, brown saddle, headlamp, two mirrors, small wheels.",
             [("Steel", "steel", body), ("Leather_seat", "leather", seat), ("Rubber_grips", "rubber", grips), *w], parts=parts, painted=("Steel",))

def spaceship():
    w, red, dk, gold = "#e9edf2", "#e0382f", "#3a4047", "#f5c518"; Y = 1.0
    fus = grp("fus", [lathe("body", [0, 0, 0], [[.34, -1.55], [.55, -1.1], [.66, -.3], [.62, .5], [.46, 1.25], [.3, 1.7]], w), lathe("nose", [0, 1.95, 0], [[.33, -.35], [.22, 0], [.09, .28], [0, .36]], red),
                      cyl("band", [0, -.95, 0], .60, .14, red)], at=[0, Y, 0], rotate=[90, 0, 0])
    body = [fus, flat("wing", [(.4, .35), (1.75, -1.05), (1.75, -1.55), (.4, -1.25)], Y-.12, .16, red, mirror="x"),
            rod("tip", (1.75, Y-.12, -1.7), (1.75, Y-.12, -.8), .12, w, mirror="x"), ball("tip_cap", [1.75, Y-.12, -.8], .22, gold, mirror="x"),
            poly("fin", [(-.55, Y+.45), (-1.35, Y+1.45), (-1.8, Y+1.45), (-1.45, Y+.3)], 0, .15, red),
            grp("thruster", [zcyl("o", [0, 0, 0], .2, .5, dk, round=.15), zcyl("i", [0, 0, -.3], .13, .35, "#ff9d1f", mode="sub")], at=[.22, Y, -1.66], mirror="x"),
            grp("skid", [rod("leg", (.35, Y-.45, -.8), (.62, .08, -.85), .065, dk), span("pad", .48, .78, 0, .11, -1.15, -.55, dk, round=.4)], mirror="x"),
            rod("leg_f", (0, Y-.4, .95), (0, .08, 1.05), .065, dk), span("pad_f", -.15, .15, 0, .11, .85, 1.3, dk, round=.4),
            grp("star", [ball("r", [0, 0, 0], [.1, .24, .24], gold), ball("c", [.04, 0, 0], [.08, .11, .11], dk)], at=[.64, Y, .05], mirror="x")]
    glass = [ball("dome", [0, Y+.50, .50], [.62, .56, 1.05], "#66c4ea")]
    frame = [grp("frame", [ball("o", [0, Y+.50, .50], [.67, .61, .14], dk), ball("i", [0, Y+.50, .50], [.58, .52, .4], dk, mode="sub")])]
    return T("spaceship", ["space ship", "space shuttle", "starship", "rocket plane"], "Retro rocket-plane: white body, red nose, wings and fin, bubble cockpit, two thrusters, landing skids.",
             [("Aluminium", "aluminium", body+frame), ("Clear_glass", "clear_glass", glass)], painted=("Aluminium",), setting="street")

def ufo():
    s, dk = "#b9c4cf", "#5a646e"
    body = [lathe("saucer", [0, 1.0, 0], [[0, -.34], [.55, -.30], [1.05, -.14], [1.5, -.02], [1.52, .04], [1.1, .17], [.75, .28], [.62, .30]], s),
            ring("belt", .96, 1.07, 1.54, 1.3, dk, round=.3), ring("collar", 1.26, 1.36, .70, .5, dk), ring("hatch", .64, .74, .45, .3, dk),
            grp("legs", [grp("leg", [rod("l", (0, .80, .72), (0, .08, 1.22), .07, dk), cyl("pad", [0, .05, 1.22], .17, .1, dk, round=.4)])], repeat=rad(3, 0))]
    glass = [grp("dome", [ball("o", [0, 1.28, 0], [1.24, 1.16, 1.24], "#7fe0d8"), span("low", -1, 1, 0, 1.27, -1, 1, "#7fe0d8", mode="sub")])]
    cols = ["#ffd23f", "#ff5a4a", "#53e06a"]
    lights = [ball(f"light{i}", [round(1.45*math.sin(math.radians(i*30)), 3), 1.08, round(1.45*math.cos(math.radians(i*30)), 3)], .17, cols[i % 3]) for i in range(12)]
    return T("ufo", ["flying saucer", "alien ship"], "Silver flying saucer with a clear dome, coloured rim lights and three legs.",
             [("Aluminium", "aluminium", body), ("Clear_glass", "clear_glass", glass), ("Plastic_lights", "plastic", lights)], setting="street")

def wheelchair():
    fr, blue, dk = "#cfd5da", "#2f6fd0", "#2b2d31"; R = .31
    frame = []
    for sx in (1, -1):
        x = sx*.23
        frame += [rod(f"back{sx}", (x, .28, -.2), (x, .97, -.26), .022, fr), rod(f"push{sx}", (x, .95, -.26), (x, .97, -.38), .022, fr),
                  rod(f"seatbar{sx}", (x, .50, -.22), (x, .50, .24), .022, fr), rod(f"front{sx}", (x, .72, .2), (x, .16, .30), .022, fr),
                  rod(f"arm{sx}", (x, .72, .22), (x, .72, -.23), .025, fr), rod(f"low{sx}", (x, .28, -.2), (x, .28, .27), .022, fr),
                  rod(f"leg{sx}", (x*.8, .46, .24), (x*.6, .13, .46), .022, fr), rod(f"caster_fork{sx}", (x, .22, .28), (sx*.25, .085, .32), .022, fr)]
    frame += [rod("axle", (-.3, R, -.14), (.3, R, -.14), .022, fr), rod("cross", (-.23, .28, .1), (.23, .28, .1), .022, fr), rod("caster_axle", (-.27, .085, .32), (.27, .085, .32), .016, fr)]
    cloth = [span("seat", -.22, .22, .49, .545, -.22, .25, blue, round=.5), span("backrest", -.22, .22, .63, .92, -.275, -.225, blue, round=.5),
             span("armpad", .205, .255, .725, .775, -.2, .2, blue, round=.6, mirror="x")]
    feet = [span("foot", .05, .22, .09, .125, .38, .55, dk, mirror="x", round=.4), xcyl("grip", [.23, .97, -.36], .032, .03, dk, mirror="x") if False else zcyl("grip", [.23, .97, -.38], .034, .12, dk, mirror="x", round=.4)]
    ls = [("Steel", "steel", frame), ("Cloth", "cloth", cloth), ("Plastic", "plastic", feet)]; parts = {}
    for i, sx in ((1, 1), (2, -1)):
        x = sx*.31
        tyre = [ringx("tyre", (x, R, -.14), R, R-.045, .05, dk)]
        steel = [ringx("rim", (x, R, -.14), R-.04, R-.065, .032, fr), ringx("handrim", (x+sx*.055, R, -.14), R-.06, R-.085, .024, fr), xcyl("hub", [x, R, -.14], .05, .09, fr),
                 *[box(f"spoke{a}", [x, R, -.14], [.016, 2*(R-.05), .018], fr, rotate=[a, 0, 0]) for a in (0, 45, 90, 135)],
                 *[rod(f"peg{a}", (x, R+(R-.075)*math.cos(a), -.14+(R-.075)*math.sin(a)), (x+sx*.06, R+(R-.075)*math.cos(a), -.14+(R-.075)*math.sin(a)), .012, fr) for a in (.4, 2.5, 4.6)]]
        ls += [(f"Rubber_wheel_{i}", "rubber", tyre), (f"Steel_wheel_{i}", "steel", steel)]; parts[f"wheel_{i}"] = spin([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], (x, R, -.14))
    for i, sx in ((3, 1), (4, -1)):
        ls += [(f"Rubber_wheel_{i}", "rubber", [xcyl("c", [sx*.26, .085, .32], .085, .05, dk, round=.4)])]; parts[f"wheel_{i}"] = spin([f"Rubber_wheel_{i}"], (sx*.26, .085, .32))
    return T("wheelchair", ["wheel chair"], "Manual wheelchair: two big spoked wheels with hand rims, two casters, blue seat and back, push handles, footrests.", ls, parts=parts, setting="home")

# ---- toys and sport ----
def skateboard():
    wood, grip, st = "#e8552f", "#2b2d31", "#b9c1c9"
    deck = lambda n, y, t, w, c: grp(n, [span("mid", -w, w, y, y+t, -.27, .27, c),
                                         grp("kick", [span("p", -w, w, -t/2, t/2, -.005, .09, c), cyl("tip", [0, 0, .085], w, t, c)], at=[0, y+t/2, .268], rotate=[-20, 0, 0]),
                                         grp("kick2", [span("p", -w, w, -t/2, t/2, -.09, .005, c), cyl("tip", [0, 0, -.085], w, t, c)], at=[0, y+t/2, -.268], rotate=[20, 0, 0])])
    d = [deck("deck", .09, .022, .105, wood), span("stripe", -.02, .02, .085, .1, -.2, .2, "#ffd23f")]
    gp = [span("grip", -.095, .095, .108, .119, -.25, .25, grip, round=.1)]
    trucks = []; parts = {}; wl = []
    for i, z in enumerate((.19, -.19)):
        trucks += [span(f"base{i}", -.04, .04, .07, .095, z-.045, z+.045, st), span(f"neck{i}", -.025, .025, .035, .08, z-.02, z+.02, st), rod(f"axle{i}", (-.11, .036, z), (.11, .036, z), .011, st)]
        for j, sx in enumerate((1, -1)):
            n = 2*i+j+1
            wl.append((f"Plastic_wheel_{n}", "plastic", [xcyl("w", [sx*.107, .036, z], .036, .045, "#ffd23f", round=.35), xcyl("cap", [sx*.132, .036, z], .012, .01, st)]))
            parts[f"wheel_{n}"] = spin([f"Plastic_wheel_{n}"], (sx*.107, .036, z))
    return T("skateboard", ["skate board"], "Orange skateboard with black grip tape, kicked ends, two metal trucks and four yellow wheels.",
             [("Wood", "lumber", d), ("Rubber_grip", "rubber", gp), ("Steel", "steel", trucks), *wl], parts=parts, painted=("Wood",), setting="street")

def seesaw():
    blue, red, yel = "#2f6fd0", "#e0382f", "#ffc21c"; P = .62
    base = [grp("post", [rod("a", (.24, .05, .32), (.24, P, 0), .055, blue), rod("b", (.24, .05, -.32), (.24, P, 0), .055, blue), span("foot", .14, .34, 0, .08, -.45, .45, blue, round=.3)], mirror="x"),
            rod("axle", (-.3, P, 0), (.3, P, 0), .06, SILVER)]
    tilt = lambda n, s: [grp(n, s, at=[0, P+.05, 0], rotate=[12, 0, 0])]
    plank = [span("plank", -.16, .16, -.035, .055, -1.45, 1.45, red, round=.2), span("seat", -.19, .19, .045, .09, 1.02, 1.45, yel, round=.3), span("seat2", -.19, .19, .045, .09, -1.45, -1.02, yel, round=.3)]
    bars = [grp("h", [rod("up", (.09, .02, .92), (.09, .34, .92), .03, SILVER, mirror="x"), rod("bar", (-.19, .33, .92), (.19, .33, .92), .032, SILVER)]),
            grp("h2", [rod("up", (.09, .02, -.92), (.09, .34, -.92), .03, SILVER, mirror="x"), rod("bar", (-.19, .33, -.92), (.19, .33, -.92), .032, SILVER)]),
            span("clamp", -.19, .19, -.075, .065, -.11, .11, "#8d959d")]
    a, t, l = T("seesaw", ["teeter totter", "see saw"], "Playground seesaw: red plank with yellow seats and steel handles on a blue pivot stand.",
                [("Steel_frame", "steel", base), ("Wood_plank", "lumber", tilt("plank", plank)), ("Steel_handles", "steel", tilt("bars", bars))], painted=("Steel_frame", "Wood_plank"), setting="garden")
    t["parts"] = {"plank": part(["Wood_plank", "Steel_handles"], "hinge", [0, P, 0], [1, 0, 0])}
    return a, t, l

def kite():
    wood = "#b07a3c"; cy = .84
    def q(n, a, b, c): return poly(n, [a, b, c], 0, .035, {"tr": "#e0382f", "tl": "#ffc21c", "bl": "#2f9e58", "br": "#2f7fd0"}[n])
    O, U, D, Rt, Lt = (0, cy), (0, 1.3), (0, .28), (.38, cy), (-.38, cy)
    cl = [grp("sail", [q("tr", O, U, Rt), q("tl", O, Lt, U), q("bl", O, D, Lt), q("br", O, Rt, D)], rotate=[0, 90, 0])]
    pts = [(0, .30), (.12, .17), (.30, .10), (.48, .14), (.62, .07)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): cl.append(rod(f"tail{i}", (a[0], a[1], .02), (b[0], b[1], .02), .014, "#e9e4d4"))
    for i, (x, y) in enumerate(pts[1:]):
        col = ("#e0382f", "#ffc21c", "#2f7fd0", "#2f9e58")[i]
        cl.append(grp(f"bow{i}", [box("a", [-.038, 0, 0], [.07, .065, .035], col, rotate=[0, 0, 20]), box("b", [.038, 0, 0], [.07, .065, .035], col, rotate=[0, 0, -20]), ball("k", [0, 0, 0], .042, col)], at=[x, y, .02]))
    spar = [rod("spine", (0, .28, .025), (0, 1.3, .025), .014, wood), rod("cross", (-.37, cy, .025), (.37, cy, .025), .014, wood),
            cyl("base", [0, .025, -.08], .2, .05, wood, round=.3), rod("post", (0, .04, -.08), (0, .75, -.035), .025, wood), box("peg", [0, .74, -.025], [.06, .06, .05], wood),
            rod("foot", (0, .03, -.05), (.62, .07, .02), .014, wood)]
    return T("kite", ["flying kite"], "Four-colour diamond kite with wooden spars and a tail of bows, on a small wooden stand.",
             [("Cloth", "cloth", cl), ("Wood", "wood", spar)], setting="garden")

def baseball():
    r = .037; a, b = .68, .32; c = 2*math.sqrt(a*b); red = "#cf2a22"
    def P(t): v = np.array([a*math.cos(t)+b*math.cos(3*t), c*math.sin(2*t), a*math.sin(t)-b*math.sin(3*t)]); return v/np.linalg.norm(v)
    s = [ball("ball", [0, r, 0], 2*r, "#f7f4ea")]
    for i in range(44):
        t = 2*math.pi*i/44; p = P(t); d = P(t+.01)-p; d /= np.linalg.norm(d); n = np.cross(p, d)
        for k, sg in enumerate((1, -1)):
            e0 = p+sg*n*.20-d*.055; e1 = p+sg*n*.035+d*.045
            e0, e1 = e0/np.linalg.norm(e0)*r*1.0, e1/np.linalg.norm(e1)*r*1.0
            s.append(rod(f"st{i}_{k}", e0+[0, r, 0], e1+[0, r, 0], .00125, red, round=1))
    return T("baseball", ["base ball"], "White leather baseball with red stitches along its curved seam.", [("Leather", "leather", s)], setting="street")

def baseball_bat():
    w = "#d9a55c"
    bat = [grp("bat", [lathe("wood", [0, 0, 0], [[0, -.45], [.026, -.445], [.027, -.425], [.015, -.405], [.0155, -.22], [.022, -.05], [.033, .18], [.036, .38], [.032, .44], [0, .45]], w)], at=[0, .036, 0], rotate=[90, 0, 0])]
    tape = [grp("grip", [cyl("t", [0, 0, 0], .0185, .19, "#2b2d31"), grp("g", [cyl("o", [0, 0, 0], .03, .006, "#55585f"), cyl("i", [0, 0, 0], .0165, .02, "#55585f", mode="sub")], mode="sub", repeat=lin(1, 7, 1, 0, .027, 0))], at=[0, .036, -.305], rotate=[90, 0, 0])]
    return T("baseball_bat", ["bat", "club", "softball bat"], "Wooden baseball bat lying flat, black grip tape on the handle.", [("Wood", "lumber", bat), ("Leather_grip", "leather", tape)], setting="street")

def football():
    br, w = "#8a4522", "#f6f2e6"; Y = .085
    prof = [[0, -.14], [.025, -.127], [.055, -.095], [.078, -.05], [.085, 0], [.078, .05], [.055, .095], [.025, .127], [0, .14]]
    body = [grp("ball", [lathe("skin", [0, 0, 0], prof, br), grp("panels", [box("s", [0, 0, 0], [.4, .4, .003], "#5e2c14")], mode="seam", blend=.003),
                         *[grp(f"band{i}", [lathe("o", [0, 0, 0], [[r+.0015, h] for r, h in prof], w), box("k", [0, y, 0], [.4, .016, .4], w, mode="intersect")]) for i, y in enumerate((.075, -.075))]], at=[0, Y, 0], rotate=[90, 0, 0])]
    lace = [span("lace", -.004, .004, Y+.081, Y+.09, -.048, .048, w, round=.4), grp("cross", [box("c", [0, Y+.085, 0], [.04, .009, .007], w, round=.4)], repeat=lin(1, 1, 6, 0, 0, .017))]
    return T("football", ["american football", "rugby ball"], "Brown American football with white laces and two white stripes.", [("Leather", "leather", body), ("Leather_laces", "leather", lace)], setting="street")

def fireworks_rocket():
    red, w, gold, wood = "#e0382f", "#f6f2e6", "#ffc21c", "#c08a4a"
    paper = [cyl("tube", [0, .63, 0], .085, .40, red), cyl("band", [0, .55, 0], .089, .05, w), cyl("band2", [0, .71, 0], .089, .05, w),
             lathe("cone", [0, .89, 0], [[.115, -.07], [.11, -.055], [.055, .045], [0, .11]], "#2f6fd0"), ball("tip", [0, .995, 0], .04, gold),
             grp("stars", [box("s", [0, 0, .086], [.038, .038, .012], gold, rotate=[0, 0, 45])], at=[0, .63, 0], repeat=rad(5, 0))]
    stick = [rod("stick", (0, .05, -.098), (0, .70, -.098), .016, wood), span("block", -.13, .13, 0, .11, -.21, .04, wood, round=.15), span("lip", -.15, .15, 0, .035, -.23, .06, "#9a6a34")]
    fuse = [rod("fuse", (0, .45, 0), (0, .37, .0), .012, "#6e6a60"), spl("tail", [(0, .44, .0, .012), (.03, .37, .03, .012), (.08, .35, .06, .012), (.11, .29, .06, .012)], "#6e6a60", 0)]
    a, t, l = T("fireworks_rocket", ["firework", "fireworks", "rocket firework", "firecracker"], "Big red paper firework rocket with a blue cone and gold stars, on its stick in a little wooden stand, fuse hanging.",
                [("Paper", "paper", paper), ("Wood", "wood", stick), ("Rope", "rope", fuse), ("Gunpowder", "gunpowder", [cyl("charge", [0, .63, 0], .06, .34, "#4a4a4a")])], setting="street")
    t["layers"]["Paper"]["hollow"] = True
    return a, t, l

TYPES = {f.__name__: f for f in (tractor, bulldozer, jet, sailboat, submarine, scooter, spaceship, ufo, wheelchair, skateboard, seesaw, kite, baseball, baseball_bat, football, fireworks_rocket)}
if __name__ == "__main__":
    for t in [a for a in sys.argv[1:] if a in TYPES] or list(TYPES):
        write(TYPES, [t], pack="vehicles/props/vehicles" if t in VEH else "everyday/props/toys")
