"""Grow sheet 29, rows 3-4: raft, boats, submarines, diving bell, ship propeller, dock crane and eight aircraft. Nose / bow to +z."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

W, GL, RB, ST, DK = "#e9ebec", "#3f4d5c", "#2b2c2e", "#8b9197", "#4a4e54"
AIR = dict(mount="ground", setting=["road"])


# ---------------------------------------------------------------- shared forms
def ccw(pts):
    a = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1]))
    return pts if a > 0 else pts[::-1]
def plan(n, pts, y0, y1, c, soft=0, **k):
    """Convex outline seen from above, points (x, z), between heights y0 and y1."""
    g = poly("p", ccw(list(pts)), -(y1-y0)/2, (y1-y0)/2, c, soft=soft, rotate=[90, 0, 0], at=[0, (y0+y1)/2, 0])
    return grp(n, [g], **k)
def side(n, pts, t, c, x=0, soft=0, **k):
    """Convex outline seen from the side, points (z, y), thickness t about x."""
    return grp(n, [poly("p", ccw(list(pts)), -t/2, t/2, c, soft=soft, rotate=[0, -90, 0])], at=[x, 0, 0], **k)
def front(n, pts, z0, z1, c, soft=0, **k):
    """Convex cross section, points (x, y), from z0 to z1."""
    return poly(n, ccw(list(pts)), z0, z1, c, soft=soft, **k)
def fus(n, prof, y, c, grow=0, tail=None, up=0, blend=0, **k):
    """Round fuselage along z: prof [[z, r], ...] rear to nose at height y. tail: [[z, r], ...] behind prof[0] (z negative from the joint), tipped up by `up` degrees."""
    lz = lambda nm, p, at: lathe(nm, at, [[max(r+grow, .01), z] for z, r in p], c, rotate=[90, 0, 0])
    kids = [lz("body", prof, [0, y, 0])]
    if tail:
        kids.append(grp("tail", [lz("cone", tail, [0, 0, 0])], at=[0, y, prof[0][0]], rotate=[up, 0, 0], blend=blend))
    return grp(n, kids, **k)
def wing(n, c, y, zle, x0, x1, c0, c1, sweep, t0, t1, dih=0, tip=0, **k):
    """A pair of wings: leading edge at zle at x0, swept back by `sweep` degrees, chord c0 to c1, thickness t0 to t1, dihedral dih."""
    z1 = zle-(x1-x0)*math.tan(math.radians(sweep))
    pts = [(x0, zle), (x1, z1), (x1, z1-c1), (x0, zle-c0)]
    if tip:
        d = c1*tip; te = lambda x: zle-c0+(z1-c1-zle+c0)*(x-x0)/(x1-x0)
        pts = [(x0, zle), (x1-d, z1+d*math.tan(math.radians(sweep))), (x1-d*.2, z1-c1*.18), (x1, z1-c1*.45), (x1-d*.12, z1-c1*.8), (x1-d*.6, te(x1-d*.6)), (x0, zle-c0)]
    flat = plan("plan", pts, -t0/2, t0/2, c, soft=t1*.3)
    thick = front("thick", [(x0-.1, -t0/2), (x1+.1, -t1/2), (x1+.1, t1/2), (x0-.1, t0/2)], zle-20*max(c0, 1)-abs(zle-z1), zle+c0, c, mode="intersect", blend=t1*.3)
    return grp(n, [grp("half", [flat, thick], at=[0, y, 0], rotate=[0, 0, dih])], mirror="x", **k)
def nacelle(n, at, L, r, c, inner=DK, **k):
    """Jet engine: cowl with an open intake, a fan and spinner inside, a nozzle behind. Returns (cowl, dark parts)."""
    x, y, z = at
    cowl = grp(n, [lathe("cowl", [x, y, z], [[r*.72, -L*.5], [r*.93, -L*.22], [r, L*.18], [r*.95, L*.44], [r*.86, L*.5]], c, rotate=[90, 0, 0]),
                   cyl("bore", [x, y, z+L*.42], r*.7, L*.5, inner, axis="z", mode="sub", round=0)], **k)
    dark = [lathe(f"{n}_spin", [x, y, z+L*.22], [[r*.24, -L*.1], [r*.17, L*.02], [.03, L*.14]], "#6d737a", rotate=[90, 0, 0]),
            lathe(f"{n}_nozzle", [x, y, z-L*.55], [[r*.42, -L*.1], [r*.6, L*.1]], inner, rotate=[90, 0, 0])]
    return cowl, dark
def wheel(k, x, y, z, r, w, hub=ST):
    """One wheel with its own two layers and a spin part."""
    a = layer(f"Rubber_wheel_{k}", "rubber", [cyl("tyre", [x, y, z], r, w, RB, axis="x", round=.45)])
    b = layer(f"Steel_wheel_{k}", "steel", [cyl("hub", [x, y, z], r*.45, w*1.1, hub, axis="x", round=.2)], finish="painted")
    return [a, b], {f"wheel_{k}": part([a["name"], b["name"]], "spin", [x, y, z], [1, 0, 0])}
def wheels(lst):
    layers, parts = [], {}
    for k, args in enumerate(lst, 1):
        l, p = wheel(k, *args); layers += l; parts.update(p)
    return layers, parts
def prop(k, x, y, z, R, n, wd, th, c, spin_r, turn=0, hub="#c9ccd0"):
    """Propeller in its own layer: spinner and n blades."""
    sh = [lathe("spinner", [x, y, z+spin_r*.4], [[spin_r, -spin_r*.6], [spin_r*.82, spin_r*.3], [spin_r*.15, spin_r*1.1]], hub, rotate=[90, 0, 0])]
    for i in range(n):
        sh.append(grp(f"blade{i}", [box("b", [0, R*.53, 0], [wd, R*.94, th], c, round=.5, rotate=[0, 22, 0]),
                                    box("tip", [0, R*.93, 0], [wd*1.04, R*.14, th*1.04], "#e0b23a", round=.5, rotate=[0, 22, 0])], at=[x, y, z], rotate=[0, 0, turn+i*360/n]))
    l = layer(f"Aluminium_prop_{k}", "aluminium", sh, finish="painted")
    return l, {f"propeller_{k}": part([l["name"]], "spin", [x, y, z], [0, 0, 1])}
def ports(n, x, y, z, size, count, pitch, c=GL):
    """Row of oval windows on both sides of a fuselage."""
    return ball(n, [x, y, z], size, c, repeat=lin(1, 1, count, 0, 0, pitch), mirror="x")


# ---------------------------------------------------------------- boats
@piece("wooden_raft")
def wooden_raft():
    # raft 2.3 m wide, 3.4 m long
    A, E, D, R = "#c69a68", "#e8c48e", "#9a7045", "#d2bb88"
    logs, ends, rope = [], [], []
    for i in range(8):
        x = -1.015+i*.29; dz = (0, .09, -.05, .06, -.08, .04, -.02, .1)[i]
        logs.append(cyl(f"log{i}", [x, .145, dz], .145, 3.3, A if i % 2 else "#b78d5e", axis="z", round=.06))
        for s in (1, -1): ends.append(cyl(f"end{i}{s}", [x, .145, dz+s*1.65], .118, .04, E, axis="z", round=.1))
    for j, z in enumerate((-1.15, 1.05)):
        for i in range(8):
            rope.append(torus(f"wrap{j}{i}", [-1.015+i*.29, .145, z], .152, .026, R, axis="z"))
            rope.append(torus(f"wrapb{j}{i}", [-1.015+i*.29, .145, z+.07], .152, .026, "#c4aa78", axis="z"))
        rope.append(rod(f"cross{j}", [-1.12, .3, z+.035], [1.12, .3, z+.035], .032, R, round_=1))
    crate = [bx("case", -.02, .76, .28, .86, -1.02, -.34, "#c09461", round=.02),
             grp("panels", [bx("f", .08, .66, .38, .76, -.36, -.3, D), bx("s", .73, .8, .38, .76, -.92, -.44, D)], mode="sub"),
             bx("lid", -.05, .79, .85, .93, -1.05, -.31, "#d3a46e", round=.02), bx("lidline", .07, .67, .91, .96, -.93, -.43, D, mode="sub"),
             rod("brace", [.1, .4, -.355], [.64, .74, -.355], .028, "#bd8c57")]
    paddle = [rod("shaft", [-.75, .34, -.55], [.82, .34, .62], .032, "#b58a55", round_=1),
              grp("blade", [box("b", [0, 0, 0], [.2, .05, .66], "#c0945c", round=.45)], at=[1.02, .325, .77], rotate=[0, 53.3, 0]),
              rod("grip", [-.82, .34, -.45], [-.68, .34, -.65], .03, "#b58a55", round_=1)]
    stick = [rod("stick", [-1.0, .32, -1.45], [-.7, .32, .1], .035, "#7d5a36", round_=1)]
    return "Raft 3.4 m: eight lashed logs, a crate, a paddle and a pole", [layer("Log", "log", logs), layer("Wood_ends", "pine", ends), layer("Rope", "rope", rope), layer("Wood", "lumber", crate+paddle+stick)], {"mount": "water", "setting": ["harbour"]}


def hull(n, L, B, D, c, g=0, **k):
    """Deep-V planing hull, stern at -L/2, stem at +L/2, deck at D."""
    h, b, z = L/2+g, B/2+g, L/2
    out = plan("plan", [(b*.93, -h), (b, -L*.1), (b*.92, L*.14), (b*.7, L*.31), (b*.38, L*.43), (.03+g, h), (-.03-g, h), (-b*.38, L*.43), (-b*.7, L*.31), (-b*.92, L*.14), (-b, -L*.1), (-b*.93, -h)], -1, D+1, c)
    prof = side("side", [(-h, -g), (L*.14, -g), (L*.34, D*.2), (h-L*.04, D*.62), (h+.02, D+.3), (-h, D+.3)], B+1, c, mode="intersect", soft=.08)
    sect = front("sect", [(0, -g), (b*.82, D*.34), (b+.02, D*.66), (b+.02, D+.4), (-b-.02, D+.4), (-b-.02, D*.66), (-b*.82, D*.34)], -h-1, h+1, c, mode="intersect", soft=.08)
    return grp(n, [out, prof, sect, bx("deck", -B, B, D+g, D+2, -L, L, c, mode="sub", blend=.06)], **k)


@piece("jet_boat")
def jet_boat():
    # sport boat 6.4 m, beam 2.4 m, twin motors
    L, B, D = 6.4, 2.4, 1.05
    NV, GOLD, TAN, FL, GL = "#2d4a7c", "#d2ad62", "#c29664", "#cfd2d4", "#9dbacb"
    inner = lambda c: plan("open", [(.9, -2.35), (.95, -.3), (.78, .55), (-.78, .55), (-.95, -.3), (-.9, -2.35)], .55, 2, c, mode="sub")
    body = [hull("hull", L, B, D, "#f0f0ec"),
            inner(FL),
            bx("platform", -1.05, 1.05, .36, .5, -3.45, -3.1, "#f0f0ec", round=.2)]
    band = [grp("stripe", [hull("s", L, B, D, NV, g=.022), bx("cut", -2, 2, .7, .9, -4, 4, NV, mode="intersect"), inner(NV)]),
            grp("pin", [hull("s2", L, B, D, GOLD, g=.02), bx("cut2", -2, 2, .93, .97, -4, 4, GOLD, mode="intersect"), inner(GOLD)])]
    deck = [plan("sunpad", [(.3, 1.0), (.12, 2.25), (-.12, 2.25), (-.3, 1.0)], D-.02, D+.035, "#cf7d46"),
            plan("hatch", [(.24, 1.12), (.17, 1.56), (-.17, 1.56), (-.24, 1.12)], D-.01, D+.055, NV),
            rod("trim", [.62, D+.02, .9], [.06, D+.02, 2.85], .022, GOLD, round_=1, mirror="x"),
            rod("trim2", [.2, D+.02, 2.35], [-.2, D+.02, 2.35], .022, GOLD, round_=1)]
    glass = [grp("screen", [rod("x", [0, 0, 0], [0, .001, 0], .001, GL)]) ]
    glass = [grp("front_pane", [box("p", [0, 0, 0], [1.3, .5, .06], GL, rotate=[-48, 0, 0])], at=[0, D+.17, .63]),
             grp("side_pane", [side("s", [(-.55, D-.02), (.72, D-.02), (.5, D+.34), (-.35, D+.27)], .06, GL)], at=[.88, 0, 0], mirror="x"),
             grp("corner", [box("c", [0, 0, 0], [.34, .42, .06], GL, rotate=[-40, 35, 0])], at=[.74, D+.15, .55], mirror="x")]
    frame = [bent("rail", [(.91, D+.27, -.35), (.9, D+.36, .38), (.6, D+.37, .48), (-.6, D+.37, .48), (-.9, D+.36, .38), (-.91, D+.27, -.35)], .035, "#cfd3d7", f=.2),
             bent("bow_rail", [(.95, D, .75), (.72, D+.17, 1.6), (.3, D+.19, 2.6), (0, D+.2, 2.95), (-.3, D+.19, 2.6), (-.72, D+.17, 1.6), (-.95, D, .75)], .032, "#cfd3d7", f=.3)]
    seats = []
    for i, (x, z) in enumerate(((.48, -.25), (-.48, -.25), (0, -.95))):
        seats += [bx(f"seat{i}", x-.3, x+.3, .54, .85, z-.22, z+.3, TAN, round=.35), grp(f"back{i}", [box("b", [0, 0, 0], [.56, .66, .18], TAN, round=.45)], at=[x, 1.1, z-.26], rotate=[-10, 0, 0])]
    seats.append(bx("bench", -.85, .85, .54, .88, -2.3, -1.75, TAN, round=.3))
    motor, legs = [], []
    for s in (-.47, .47):
        motor += [bx(f"cowl{s}", s-.3, s+.3, 1.02, 1.62, -3.82, -3.2, "#3a4250", round=.55), bx(f"cap{s}", s-.22, s+.22, 1.55, 1.72, -3.74, -3.36, "#2a303c", round=.6)]
        legs += [bx(f"leg{s}", s-.11, s+.11, .18, 1.08, -3.62, -3.42, ST, round=.3), bx(f"bracket{s}", s-.15, s+.15, .7, 1.0, -3.46, -3.15, ST, round=.2),
                 cyl(f"gear{s}", [s, .22, -3.55], .1, .36, ST, axis="z", round=.5)]
    return "Sport boat 6.4 m: white V hull with blue band, wrap windscreen, tan seats, twin outboards", [
        layer("Plastic", "plastic", body, hollow=True), layer("Plastic_stripe", "plastic", band, hollow=True), layer("Plastic_deck", "plastic", deck),
        layer("Glass", "clear_glass", glass), layer("Steel_rail", "stainless_steel", frame), layer("Leather", "leather", seats), layer("Plastic_motor", "plastic", motor, hollow=True), layer("Steel", "steel", legs, finish="painted")], {"mount": "water", "setting": ["harbour"]}


@piece("barge")
def barge():
    # river barge 60 m x 11 m; nothing thinner than .6 m
    DKH, RED, HOLD, WH = "#676c72", "#b96a53", "#93705b", "#eeeee8"
    def body(n, g, c):
        pts = [(5.5+g, -30-g), (5.5+g, 22), (4.6+g, 26.5), (2.6+g, 29.3+g), (0, 30.2+g), (-2.6-g, 29.3+g), (-4.6-g, 26.5), (-5.5-g, 22), (-5.5-g, -30-g)]
        return grp(n, [plan("plan", pts, -g, 5.2+g, c, soft=.2),
                       side("rake", [(-26, -g), (26, -g), (31, 5.4+g), (-31.5, 5.4+g), (-31, 2.4)], 14, c, mode="intersect", soft=.3)])
    hold = bx("hold", -4.5, 4.5, 2.6, 9, -16, 22, HOLD, mode="sub")
    hullk = [body("hull", 0, DKH), hold]
    low = [grp("bottom", [body("b", .07, RED), bx("cut", -8, 8, -1, 2.1, -40, 40, RED, mode="intersect")])]
    rails = [bx("coaming", 4.3, 5.2, 5.1, 5.8, -16.4, 22.4, "#6b4f42", mirror="x"), bx("endf", -5.2, 5.2, 5.1, 5.8, 22, 22.8, "#6b4f42"),
             bx("enda", -5.2, 5.2, 5.1, 5.8, -16.8, -16, "#6b4f42"), bx("ribs", 4.25, 4.75, 2.7, 5.2, -15.3, -14.7, "#6b4f42", repeat=lin(1, 1, 9, 0, 0, 4.5), mirror="x") ]
    rails[-1] = grp("ribs", [bx("r", 4.3, 4.75, 2.6, 5.2, -.35, .35, "#6b4f42")], at=[0, 0, 3], repeat=lin(1, 1, 8, 0, 0, 4.8), mirror="x")
    def heap(n, z, r, h, c): return lathe(n, [0, 2.6, z], [[r, 0], [r*.8, h*.28], [r*.45, h*.66], [r*.18, h*.92], [.3, h*1.08]], c)
    grav = [heap("g1", 13.5, 4.5, 4.6, "#a8a49a")]
    sand = [heap("g2", 3.5, 4.5, 4.2, "#c3a77a"), heap("g3", -7, 4.5, 4.9, "#b99c6c")]
    house = [bx("house", -4.6, 4.6, 5.1, 8.4, -27.5, -19, WH, round=.02), bx("upper", -3.6, 3.6, 8.3, 11.1, -26.5, -20, WH, round=.02),
             bx("roof1", -5, 5, 8.2, 8.8, -28, -18.6, "#c4c6c2"), bx("roof2", -4.1, 4.1, 11, 11.6, -27, -19.4, "#c4c6c2")]
    win = [bx("w1", -.45, .45, 6.2, 7.3, -19.12, -18.9, GL, repeat=lin(5, 1, 1, 1.75)), bx("w2", -.55, .55, 9.3, 10.5, -20.12, -19.9, GL, repeat=lin(4, 1, 1, 1.6)),
           bx("w3", 4.5, 4.7, 6.2, 7.3, -23.7, -22.8, GL, repeat=lin(1, 1, 4, 0, 0, 1.9), mirror="x"), bx("w4", 3.5, 3.7, 9.3, 10.5, -23.7, -22.8, GL, repeat=lin(1, 1, 3, 0, 0, 2), mirror="x"),
           bx("w5", -.45, .45, 6.2, 7.3, -27.6, -27.4, GL, repeat=lin(4, 1, 1, 2))]
    gear = [rod("mast", [0, 11.4, -23], [0, 17, -23], .35, WH), rod("yard", [-2.4, 14.6, -23], [2.4, 14.6, -23], .32, WH), bx("radar", -1.4, 1.4, 12.6, 13.2, -22.9, -22.3, WH), rod("radarpost", [0, 11.3, -22.6], [0, 12.8, -22.6], .32, WH),
            rod("foremast", [0, 5, 25], [0, 10.6, 25], .33, DK), rod("forearm", [-1.1, 9.6, 25], [1.1, 9.6, 25], .3, DK),
            cyl("bitt", [2.2, 5.5, 26], .45, 1, DK, mirror="x"), bx("winch", -1, 1, 5.1, 6, 23.6, 24.8, DK, round=.2),
            grp("anchor", [rod("sh", [0, -1.4, 0], [0, .9, 0], .32, DK, round_=1), rod("arm", [-.8, -.9, 0], [0, -1.5, 0], .32, DK, round_=1), rod("arm2", [.8, -.9, 0], [0, -1.5, 0], .32, DK, round_=1)], at=[3.5, 3.9, 28.3], rotate=[0, 40, 0], mirror="x")]
    return "River barge 60 m: dark hull with red bottom, open hold with gravel and sand heaps, white wheelhouse aft, masts", [
        layer("Steel", "steel", hullk, hollow=True, finish="painted"), layer("Steel_bottom", "steel", low+[], hollow=True, finish="painted"), layer("Steel_coaming", "steel", rails, hollow=True, finish="painted"),
        layer("Gravel", "gravel", grav), layer("Sand", "sand", sand), layer("Steel_house", "steel", house, hollow=True, finish="painted"), layer("Glass", "clear_glass", win), layer("Steel_fittings", "steel", gear, hollow=True, finish="painted")], {"mount": "water", "setting": ["harbour"]}


@piece("u_boat")
def u_boat():
    # submarine 67 m, beam 6 m; nothing thinner than .7 m
    G, G2, DECK, RUST = "#b2babf", "#9aa3a9", "#8d887c", "#a9745a"
    hullk = [lathe("hull", [0, 3.6, 0], [[.5, -31], [1.2, -26], [2.3, -18], [3, -8], [3.1, 6], [2.8, 18], [2.1, 27], [1.2, 32], [.3, 33.5]], G, rotate=[90, 0, 0]),
             grp("casing", [side("s", [(-29, 4.2), (30, 4.2), (33.6, 7.1), (-31, 6.6)], 3.4, G, soft=.3), plan("p", [(1.7, -22), (1.7, 16), (.55, 33.6), (-.55, 33.6), (-1.7, 16), (-1.7, -22), (-.8, -31), (.8, -31)], 0, 9, G, mode="intersect", soft=.3)], blend=.5),
             side("stem", [(22, 1), (33.5, 3.3), (33.6, 7), (24, 6)], 1.2, G, soft=.3, blend=.6),
             grp("tanks", [ball("t", [2.3, 3.2, 1], [2.6, 3.6, 34], G)], mirror="x", blend=.4),
             grp("vents", [bx("v", 1.35, 1.8, 5.2, 5.9, -.6, .6, DK)], repeat=lin(1, 1, 14, 0, 0, 3.4), mirror="x", mode="sub")]
    deck = [plan("deckplate", [(1.5, -30), (1.5, 24), (.6, 33), (-.6, 33), (-1.5, 24), (-1.5, -30)], 6.55, 6.95, DECK)]
    tower = [plan("fairwater", [(1.3, -4), (1.9, -1.5), (1.9, 2.5), (.8, 5), (-.8, 5), (-1.9, 2.5), (-1.9, -1.5), (-1.3, -4)], 6.8, 11.8, G, soft=.4),
             plan("bridge", [(1.6, -3.4), (2.15, -1), (2.15, 2.8), (.9, 5.3), (-.9, 5.3), (-2.15, 2.8), (-2.15, -1), (-1.6, -3.4)], 11.6, 12.6, G2, soft=.2),
             plan("well", [(1.1, -2.8), (1.4, -1), (1.4, 2), (.4, 3.8), (-.4, 3.8), (-1.4, 2), (-1.4, -1), (-1.1, -2.8)], 11.9, 14, DECK, mode="sub"),
             bx("post", -.7, .7, 11.7, 13.2, -.4, 1.4, G, round=.2),
             cyl("eye", [1.9, 9.6, 1], .55, .4, DK, axis="x", mirror="x")]
    rods = [rod("peri1", [0, 12.8, .9], [0, 20.6, .9], .35, DK), rod("peri2", [0, 12.8, -.2], [0, 18.4, -.2], .35, DK),
            rod("aerial", [1.5, 11.5, -3], [1.5, 16, -3], .35, DK),
            cyl("gunbase", [0, 7.4, 12], 1, 1.2, DK), bx("breech", -.55, .55, 7.8, 9, 10.8, 13, DK, round=.3), rod("barrel", [0, 8.5, 12.5], [0, 8.9, 17], .38, DK),
            rod("aa_post", [0, 6.8, -7.5], [0, 8.6, -7.5], .45, DK), rod("aa", [0, 8.6, -8], [0, 9.6, -5.6], .35, DK),
            cyl("bollard", [.9, 7.2, 29], .4, .8, DK, mirror="x"), cyl("bollard2", [.9, 7.2, -27], .4, .8, DK, mirror="x"),
            rod("jumper", [0, 6.8, 31.8], [0, 8.6, 33], .35, DK)]
    rudder = [side("rudder", [(-33.4, .6), (-30.4, .6), (-30, 4), (-33, 4)], .8, RUST, soft=.2), side("skeg", [(-31, 0), (-27.5, 0), (-25, 2.4), (-31, 1)], .75, RUST),
              rod("shaft", [1.6, 2.1, -22], [1.9, 1.7, -29.2], .38, RUST), bx("plane_aft", -3.4, 3.4, 2.6, 3.35, -30.2, -28.4, RUST, round=.3), bx("plane_fore", 1.8, 4.6, 2.9, 3.6, 23, 25, G2, round=.4, mirror="x")]
    rudder[3] = grp("shafts", [rod("shaft", [1.6, 2.4, -22], [1.9, 1.9, -29.2], .38, RUST)], mirror="x")
    layers, parts = [], {}
    for k, x in enumerate((1.9, -1.9), 1):
        sh = [cyl("hub", [x, 1.9, -29.6], .5, 1.2, "#b18d55", axis="z", round=.5)] + [grp(f"b{i}", [ball("bl", [0, .9, 0], [1, 1.7, .7], "#b18d55")], at=[x, 1.9, -29.6], rotate=[0, 0, i*120+30]) for i in range(3)]
        layers.append(layer(f"Bronze_prop_{k}", "bronze", sh)); parts[f"propeller_{k}"] = part([f"Bronze_prop_{k}"], "spin", [x, 1.9, -29.6], [0, 0, 1])
    return "U-boat 67 m: round hull with deck casing, conning tower, periscopes, deck gun, twin screws and rudder", [
        layer("Steel", "steel", hullk+tower, hollow=True, finish="painted"), layer("Steel_deck", "steel", deck, finish="painted"), layer("Iron", "iron", rods), layer("Steel_rudder", "steel", rudder, finish="painted"), *layers], {"mount": "water", "setting": ["harbour"], "parts": parts}


@piece("mini_submarine")
def mini_submarine():
    # crewed submersible 5.5 m; nothing thinner than 6 cm
    WH, G, D = "#e6e8e6", "#9aa0a5", "#44494f"
    Y = 1.55
    body = [lathe("hull", [0, Y, 0], [[.45, -2.2], [.82, -1.6], [1.05, -.6], [1.1, .4], [1.1, 1.45], [1.02, 1.62]], WH, rotate=[90, 0, 0]),
            grp("joints", [cyl("a", [0, Y, -.55], 1.4, .03, G, axis="z"), cyl("b", [0, Y, .65], 1.4, .03, G, axis="z")], mode="seam", blend=.03),
            cyl("tower", [0, Y+1.05, .1], .55, .5, WH, round=.1), cyl("hatch", [0, Y+1.36, .1], .42, .16, "#cfd3d3", round=.3), cyl("knob", [0, Y+1.47, .1], .14, .12, G, round=.3),
            side("fin", [(-2.1, Y+.55), (-1.35, Y+.7), (-1.75, Y+1.55), (-2.15, Y+1.55)], .1, WH, soft=.04),
            grp("stab", [plan("p", [(.6, -1.35), (1.55, -2), (1.55, -2.35), (.45, -2.2)], Y-.06, Y+.06, WH, soft=.04)], mirror="x")]
    frame = [torus("collar", [0, Y, 1.62], .98, .11, "#8fa9bd", axis="z")]
    dome = [grp("dome", [ball("d", [0, Y, 1.6], [1.86, 1.86, 1.55], "#5d768a"), bx("front", -2, 2, 0, 4, 1.6, 4, GL, mode="intersect")])]
    eyes = [grp("eye", [cyl("r", [.3, Y+.05, 2.3], .22, .14, "#c9d0d4", axis="z", round=.3), cyl("g", [.3, Y+.05, 2.36], .14, .1, "#3f9a7c", axis="z", round=.3)], mirror="x")]
    pods = [grp("tank", [cyl("t", [1.0, .42, .25], .3, 2.3, WH, axis="z", round=.6), rod("s1", [.95, .6, -.5], [.75, 1.0, -.5], .09, G), rod("s2", [.95, .6, .9], [.75, 1.0, .9], .09, G),
                         torus("band1", [1.0, .42, -.4], .3, .035, D, axis="z"), torus("band2", [1.0, .42, .9], .3, .035, D, axis="z")], mirror="x")]
    lamps, lens = [], []
    for i, (x, y) in enumerate(((.93, Y+.68), (.8, Y-.25))):
        for s in (1, -1):
            if i == 1 and s < 0: x_ = -x
            lamps += [cyl(f"lamp{i}{s}", [s*x, y, 1.5], .23, .62, WH, axis="z", round=.25), torus(f"rim{i}{s}", [s*x, y, 1.82], .17, .05, D, axis="z")]
            lens.append(ball(f"lens{i}{s}", [s*x, y, 1.79], [.3, .3, .14], "#eef1e8"))
    arms = []
    for s in (1, -1):
        arms += [bent(f"arm{s}", [(s*.62, .95, 1.25), (s*1.05, .42, 2.0), (s*.8, .5, 2.65)], .09, G, f=.15),
                 ball(f"elbow{s}", [s*1.05, .42, 2.0], .28, D), ball(f"wrist{s}", [s*.8, .5, 2.65], .24, D),
                 bent(f"claw_a{s}", [(s*.8, .5, 2.65), (s*.98, .5, 2.86), (s*.82, .5, 3.06)], .05, D, f=.08), bent(f"claw_b{s}", [(s*.8, .5, 2.65), (s*.6, .5, 2.86), (s*.74, .5, 3.06)], .05, D, f=.08)]
    thr = []
    for s in (1, -1):
        thr += [grp(f"duct{s}", [cyl("o", [0, 0, 0], .46, .42, WH, axis="z", round=.2), cyl("i", [0, 0, 0], .34, .6, D, axis="z", mode="sub")], at=[s*1.35, Y+.15, -1.55]),
                rod(f"pylon{s}", [s*.8, Y, -1.45], [s*1.0, Y+.1, -1.5], .11, WH)]
    fans, parts = [], {}
    for k, s in enumerate((1, -1), 1):
        c = [s*1.35, Y+.15, -1.55]
        sh = [cyl("hub", c, .1, .26, D, axis="z", round=.3)] + [grp(f"b{i}", [box("bl", [0, .2, 0], [.13, .34, .06], D, round=.4, rotate=[0, 25, 0])], at=c, rotate=[0, 0, i*90+45]) for i in range(4)]
        fans.append(layer(f"Aluminium_fan_{k}", "aluminium", sh, finish="painted")); parts[f"thruster_{k}"] = part([f"Aluminium_fan_{k}"], "spin", c, [0, 0, 1])
        thr += [rod(f"spoke{s}a", [c[0]-.4, c[1], c[2]-.13], [c[0]+.4, c[1], c[2]-.13], .045, WH), rod(f"spoke{s}b", [c[0], c[1]-.4, c[2]-.13], [c[0], c[1]+.4, c[2]-.13], .045, WH)]
    extra = [rod("aerial", [.0, Y+1.0, -.8], [0, Y+2.0, -.8], .045, D), rod("foot", [0, .42, -.8], [0, Y-1.0, -.8], .1, D), rod("cross", [-1, .42, -.8], [1, .42, -.8], .09, D)]
    return "Mini submarine 5.5 m: white hull, big glass dome, hatch, side tanks, lamps, two gripper arms, ducted thrusters", [
        layer("Steel", "steel", body+pods+lamps+thr, hollow=True, finish="painted"), layer("Aluminium_collar", "aluminium", frame), layer("Glass", "clear_glass", dome), layer("Glass_lens", "clear_glass", lens), layer("Steel_camera", "steel", eyes),
        layer("Steel_arms", "stainless_steel", arms+extra), *fans], {"mount": "water", "setting": ["harbour"], "parts": parts}


@piece("diving_bell")
def diving_bell():
    # bell 1.8 m wide, 3 m with shackle
    I, I2, BR = "#a9afb1", "#959a9d", "#bd9c66"
    shellk = [shell("bell", [[.82, .28], [.84, .4], [.84, 1.75], [.8, 1.98], [.64, 2.2], [.38, 2.34], [.1, 2.39]], .07, I, floor=-1),
              cyl("lid", [0, 2.36, 0], .24, .14, I2, round=.3)]
    bands = [ring("foot_band", .28, .42, .92, .8, I2, round=.1), ring("low_band", .56, .65, .89, .8, I2), ring("top_band", 1.71, 1.84, .89, .78, I2), ring("cap_band", 2.33, 2.42, .34, .2, I2)]
    for i, a in enumerate((28, -62, 152, 208)):
        bands.append(grp(f"strap{i}", [bx("s", -.065, .065, .36, 1.76, .82, .875, I2, round=.1)], rotate=[0, a, 0]))
    rivets = [ball("rv1", [0, .35, 0], .075, "#9ea3a5", repeat=rad(24, .915)), ball("rv2", [0, 1.775, 0], .075, "#9ea3a5", repeat=rad(24, .885))]
    frames, glass = [], []
    for i, a in enumerate((-20, 65, 180)):
        frames.append(grp(f"port{i}", [torus("r", [0, 0, .87], .26, .065, "#9aa0a2", axis="z"), cyl("seat", [0, 0, .82], .29, .08, I2, axis="z"),
                                        ball("bolt", [0, 0, .925], .055, "#b9bdbe", repeat=rad(8, .26, "z"))], at=[0, 1.2, 0], rotate=[0, a, 0]))
        glass.append(grp(f"pane{i}", [ball("g", [0, 0, .865], [.42, .42, .09], "#5a7f9e")], at=[0, 1.2, 0], rotate=[0, a, 0]))
    pipes = [bent("pipe1", [(.84, 1.7, .2), (.78, 2.2, .18), (.35, 2.46, .08), (0, 2.46, 0)], .04, BR, f=.2),
             bent("pipe2", [(-.84, 1.7, .2), (-.78, 2.2, .18), (-.35, 2.46, .08), (0, 2.46, 0)], .04, BR, f=.2),
             bent("pipe3", [(.93, 1.62, -.28), (.9, 2.1, -.28), (.4, 2.4, -.1), (0, 2.46, 0)], .035, BR, f=.2),
             grp("handle", [bent("h", [(-.13, .62, .84), (-.13, .5, 1.02), (.13, .5, 1.02), (.13, .62, .84)], .035, BR, f=.05)], rotate=[0, 30, 0]),
             grp("handle2", [bent("h", [(-.13, .62, .84), (-.13, .5, 1.02), (.13, .5, 1.02), (.13, .62, .84)], .035, BR, f=.05)], rotate=[0, -50, 0])]
    tank = [cyl("bottle", [1.08, 1.02, -.28], .18, 1.15, "#9a9c92", round=.7), cyl("neck", [1.08, 1.65, -.28], .08, .16, BR, round=.2), ball("valve", [1.08, 1.74, -.28], .13, BR),
            rod("line", [1.08, 1.7, -.28], [.9, 1.66, -.28], .035, BR, round_=1),
            torus("clamp1", [1.08, .72, -.28], .19, .03, I2), torus("clamp2", [1.08, 1.35, -.28], .19, .03, I2),
            rod("br1", [.8, .72, -.22], [.92, .72, -.26], .05, I2), rod("br2", [.8, 1.35, -.22], [.92, 1.35, -.26], .05, I2)]
    hook = [torus("eye", [0, 2.54, 0], .12, .045, DK, axis="z"), rod("stem", [0, 2.38, 0], [0, 2.45, 0], .07, DK), torus("link", [0, 2.75, 0], .11, .04, DK, axis="x"), torus("ring_top", [0, 2.94, 0], .12, .042, DK, axis="z")]
    legs = [grp(f"leg{i}", [bx("l", -.11, .11, 0, .34, .7, .88, I2, round=.15), bx("pad", -.15, .15, 0, .07, .66, .95, I2, round=.2)], rotate=[0, a, 0]) for i, a in enumerate((45, 135, 225, 315))]
    return "Diving bell 3 m: riveted iron bell with domed top, three portholes, pipes, air bottle and lifting shackle", [
        layer("Iron", "iron", shellk+bands+frames+legs, hollow=True), layer("Iron_rivets", "iron", rivets), layer("Glass", "clear_glass", glass), layer("Brass", "brass", pipes), layer("Steel_tank", "steel", tank, hollow=True, finish="painted"), layer("Iron_hook", "iron", hook)], {"setting": ["harbour"]}


@piece("ship_propeller")
def ship_propeller():
    # bronze screw 3 m across, blades 8 cm thick, standing on two blades
    B, B2 = "#d6b680", "#bd9c6a"
    R = 1.5
    def blade(i, a):
        flat = grp("flat", [ball("leaf", [.06, .86, 0], [1.08, 1.32, .5], B), cyl("skew", [1.0, .55, 0], .68, 2, B, axis="z", mode="sub", blend=.1),
                            bx("slab", -1, 1, -.2, 2, -.05, .05, B, mode="intersect", blend=.04)])
        neck = lathe("neck", [0, .2, 0], [[.2, 0], [.14, .15], [.06, .34]], B)
        return grp(f"arm{i}", [grp("pitch", [flat, neck], rotate=[0, 24, 0])], rotate=[0, 0, a], blend=.08)
    c = R*.0
    body = [lathe("hub", [0, 0, 0], [[.2, -.42], [.3, -.3], [.33, .12], [.3, .3]], B, rotate=[90, 0, 0])] + [blade(i, 40+90*i) for i in range(4)]
    cap = [torus("flange", [0, 0, .31], .2, .05, B2, axis="z"), lathe("nut", [0, 0, .41], [[.16, -.12], [.15, .06], [.1, .1]], B2, rotate=[90, 0, 0]),
           cyl("pin", [0, 0, .54], .065, .12, "#8f7450", axis="z", round=.3), ball("bolt", [0, 0, .33], .07, "#8f7450", repeat=rad(6, .25, "z"))]
    # stand it on the two lower blade tips
    lift = 1.4*cs(40)-.02+.0
    body = [grp("screw", body, at=[0, lift, 0])]; cap = [grp("boss", cap, at=[0, lift, 0])]
    return "Ship propeller 2.6 m: four broad skewed bronze blades with pitch, hub and nut", [layer("Bronze", "bronze", body), layer("Bronze_cap", "bronze", cap)], {"setting": ["harbour"]}


@piece("dock_crane")
def dock_crane():
    # level luffing dock crane about 36 m; nothing thinner than .4 m
    G, G2, D, OR = "#8d969c", "#a9b0b4", "#4d545b", "#c0824a"
    def truss(n, a0, a1, b0, b1, m, r, c, hz0, hz1):
        """Lattice boom: chords a0->a1 and b0->b1 in (x, y), at z = +-hz, with m bays."""
        L = lambda a, b, t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
        out = []
        for s in (1, -1):
            out += [rod(f"{n}a{s}", (*a0, s*hz0), (*a1, s*hz1), r, c, round_=1), rod(f"{n}b{s}", (*b0, s*hz0), (*b1, s*hz1), r, c, round_=1)]
            for i in range(m):
                z = lambda t: s*(hz0+(hz1-hz0)*t)
                p, q, t0, t1 = L(a0, a1, i/m), L(b0, b1, (i+.5)/m), i/m, (i+.5)/m
                e, t2 = L(a0, a1, (i+1)/m), (i+1)/m
                out += [rod(f"{n}d{s}{i}", (*p, z(t0)), (*q, z(t1)), .22, c), rod(f"{n}e{s}{i}", (*q, z(t1)), (*e, z(t2)), .22, c)]
        for i in range(m+1):
            t = i/m; hz = hz0+(hz1-hz0)*t
            out += [rod(f"{n}c{i}", (*L(a0, a1, t), -hz), (*L(a0, a1, t), hz), .22, c)]
        return out
    legs = []
    for sx in (1, -1):
        for sz in (1, -1):
            legs += [rod(f"leg{sx}{sz}", [sx*5, 1.2, sz*5], [sx*2.7, 12, sz*2.7], .55, G, round_=1),
                     bx(f"bogie{sx}{sz}", sx*5-1.5, sx*5+1.5, .9, 2, sz*5-.8, sz*5+.8, D, round=.2),
                     cyl(f"wheel{sx}{sz}a", [sx*5-.8, .6, sz*5], .6, .7, D, axis="z"), cyl(f"wheel{sx}{sz}b", [sx*5+.8, .6, sz*5], .6, .7, D, axis="z")]
    lerp = lambda y: 5-(y-1.2)*2.3/10.8
    for y in (5.5, 11.6):
        w = lerp(y)
        legs += [rod(f"bx{y}{s}", [-w, y, s*w], [w, y, s*w], .38, G) for s in (1, -1)] + [rod(f"bz{y}{s}", [s*w, y, -w], [s*w, y, w], .38, G) for s in (1, -1)]
    a, b = lerp(5.5), lerp(11.6)
    for s in (1, -1):
        legs += [rod(f"xa{s}", [-a, 5.5, s*a], [b, 11.6, s*b], .28, G), rod(f"xb{s}", [a, 5.5, s*a], [-b, 11.6, s*b], .28, G),
                 rod(f"za{s}", [s*a, 5.5, -a], [s*b, 11.6, b], .28, G), rod(f"zb{s}", [s*a, 5.5, a], [s*b, 11.6, -b], .28, G)]
    base = legs + [bx("deck", -3.4, 3.4, 11.8, 12.7, -3.4, 3.4, G2, round=.1), cyl("turntable", [0, 13.1, 0], 2.5, .9, D, round=.1)]
    top = [bx("floor", -3, 7.5, 13.4, 14.2, -2.8, 2.8, G2, round=.05), bx("house", 1.2, 7.2, 14, 18.2, -2.5, 2.5, G2, round=.08),
           bx("houseroof", .9, 7.5, 18, 18.6, -2.8, 2.8, D, round=.2), bx("cab", -3.1, -1, 14, 17, .9, 3, G2, round=.1),
           bx("counter", 7.2, 10, 20.6, 23, -1.6, 1.6, D, round=.1)]
    top += truss("mast", (-.6, 14), (.6, 28), (3.4, 14), (2.2, 28), 4, .42, G, 2, 1)
    top += truss("jib", (-1.2, 17), (-12.5, 34.6), (1.2, 18.2), (-11.4, 35.6), 7, .34, G, 1.5, .55)
    top += truss("fly", (-12, 35.1), (-19.5, 27), (-10.4, 35.6), (-18.8, 26.6), 4, .3, G, .55, .4)
    top += [rod("tie1", [-11.6, 35.8, 0], [1.4, 28.4, 0], .3, D, round_=1), rod("tie2", [1.4, 28.2, 0], [8.4, 22, 0], .34, D, round_=1),
            rod("strut", [2.8, 14, 0], [8.4, 21.8, 0], .4, G, round_=1), cyl("pin", [1.4, 28.2, 0], .8, 3, D, axis="z", round=.2),
            cyl("sheave", [-19.3, 26.7, 0], .85, 1.2, OR, axis="z", round=.2)]
    win = [bx("w_cab", -3.22, -3, 14.9, 16.6, 1.15, 2.8, GL), bx("w_cabf", -2.9, -1.2, 14.9, 16.6, 2.9, 3.12, GL), bx("w_h", 2.2, 3.4, 15.8, 17.2, 2.42, 2.62, GL, repeat=lin(3, 1, 1, 1.7))]
    hook = [rod("cable", [-20, 26.6, 0], [-20, 9.6, 0], .2, D), bx("block", -20.7, -19.3, 8.4, 10, -.55, .55, OR, round=.35),
            rod("shank", [-20, 8.5, 0], [-20, 7.4, 0], .28, OR), bent("hk", [(-20, 7.5, 0), (-19.3, 6.8, 0), (-19.5, 6.0, 0), (-20.4, 6.0, 0), (-20.7, 6.8, 0)], .32, OR, f=.5)]
    return "Dock crane 36 m: four-legged portal on rail bogies, turning machine house, lattice mast and luffing jib with hook", [
        layer("Steel", "steel", base, finish="painted"), layer("Steel_top", "steel", top, hollow=True, finish="painted"), layer("Glass", "clear_glass", win), layer("Iron_hook", "iron", hook, finish="painted")], {"setting": ["road"], "parts": {"upper": part(["Steel_top", "Glass", "Iron_hook"], "spin", [0, 13.5, 0], [0, 1, 0])}}


# ---------------------------------------------------------------- aircraft
@piece("fighter_jet")
def fighter_jet():
    # 15.5 m long, span 10 m; min .16 m
    G, G2, N = "#b0b8bf", "#9aa2aa", "#8a939d"
    Y = 2.15
    prof = [[-6, .7], [-3.5, .82], [0, .85], [2.2, .82], [4, .68], [5.4, .48], [6.6, .2], [7.1, .06]]
    body = [fus("fuse", prof, Y, G),
            grp("intake", [bx("duct", .55, 1.25, Y-.75, Y+.15, -3.5, 1.7, G, round=.4), bx("mouth", .68, 1.12, Y-.62, Y+.02, .9, 2.2, DK, mode="sub", round=.3)], mirror="x", blend=.12),
            side("spine", [(-6, Y+.3), (2.2, Y+.4), (1.4, Y+1.05), (-5, Y+.95)], .7, G, soft=.3, blend=.25),
            wing("wing", G, Y-.1, 1.1, .7, 4.9, 4.6, 1.3, 40, .34, .17),
            wing("tailplane", G, Y-.05, -4.4, .7, 2.9, 2.2, .9, 42, .24, .17),
            wing("lerx", G, Y+.05, 3.6, .5, 1.3, 3.4, 1.0, 68, .22, .17),
            side("fin", [(-2.6, Y+.6), (-6.1, Y+.6), (-6.9, Y+3.6), (-5.7, Y+3.6)], .2, G, soft=.07),
            grp("ventral", [side("v", [(-3.8, Y-.5), (-5.6, Y-.5), (-5.6, Y-1.25), (-4.8, Y-1.25)], .17, G2, soft=.05)], at=[.45, 0, 0], rotate=[0, 0, 0], mirror="x")]
    nose = [fus("radome", [[5.4, .48], [6.6, .2], [7.1, .06]], Y, N, grow=.015), rod("pitot", [0, Y, 7.0], [0, Y, 8.3], .085, N)]
    nozzle = [grp("noz", [lathe("o", [0, Y, -6.35], [[.55, -.45], [.72, .45]], DK, rotate=[90, 0, 0]), cyl("i", [0, Y, -6.8], .42, .9, "#222428", axis="z", mode="sub")])]
    glass = [grp("canopy", [ball("c", [0, Y+.66, 3.25], [.98, 1.1, 3.3], GL), bx("cut", -1, 1, Y+.52, Y+2, 0, 6, GL, mode="intersect")])]
    frame = [grp("bow", [ball("c", [0, Y+.66, 3.25], [1.03, 1.15, 3.35], G2), bx("cut", -1, 1, Y+.5, Y+2, 2.55, 2.75, G2, mode="intersect")]),
             grp("sill", [ball("c2", [0, Y+.66, 3.25], [1.04, 1.16, 3.36], G2), bx("cut2", -1, 1, Y+.46, Y+.66, 0, 6, G2, mode="intersect")])]
    def missile(n, x, y, z, r, L): return [rod(f"{n}b", [x, y, z-L/2], [x, y, z+L/2], r, "#d4d8da"), lathe(f"{n}n", [x, y, z+L/2+.22], [[r, -.22], [r*.75, 0], [.03, .24]], "#8c949b", rotate=[90, 0, 0]),
                                         bx(f"{n}f", x-r*2.6, x+r*2.6, y-.08, y+.08, z-L/2, z-L/2+.35, "#8c949b"), bx(f"{n}g", x-.08, x+.08, y-r*2.6, y+r*2.6, z-L/2, z-L/2+.35, "#8c949b")]
    stores = []
    for s in (1, -1):
        stores += missile(f"tipm{s}", s*5.02, Y-.1, -2.9, .12, 2.6) + missile(f"inm{s}", s*3.6, Y-.62, -1.9, .12, 2.4)
        stores += [lathe(f"tank{s}", [s*2.2, Y-.75, -1.2], [[.08, -2], [.3, -1.1], [.34, .3], [.24, 1.3], [.04, 2]], G2, rotate=[90, 0, 0]),
                   bx(f"pyl_t{s}", s*2.2-.09, s*2.2+.09, Y-.55, Y-.1, -1.9, -.6, G), bx(f"pyl_m{s}", s*3.6-.09, s*3.6+.09, Y-.55, Y-.1, -2.4, -1.5, G), bx(f"rail{s}", s*4.9-.1, s*4.9+.1, Y-.2, Y, -3.9, -2.4, G)]
    struts = [rod("ns", [0, .35, 3.4], [0, Y-.6, 3.4], .11, ST), rod("axle_n", [-.2, .35, 3.4], [.2, .35, 3.4], .09, ST)]
    struts += [rod(f"ms{s}", [s*1.2, .48, -1.2], [s*.75, Y-.55, -1.2], .13, ST, round_=1) for s in (1, -1)]
    wl, wp = wheels([(.18, .35, 3.4, .35, .22), (-.18, .35, 3.4, .35, .22), (1.3, .48, -1.2, .48, .3), (-1.3, .48, -1.2, .48, .3)])
    return "Fighter jet 15.5 m: pointed radome, bubble canopy, side intakes, swept wings with missiles and tanks, one tall fin", [
        layer("Aluminium", "aluminium", body, hollow=True, finish="painted"), layer("Plastic_radome", "plastic", nose, hollow=True), layer("Steel_nozzle", "steel", nozzle), layer("Glass", "clear_glass", glass), layer("Aluminium_frame", "aluminium", frame, finish="painted"),
        layer("Aluminium_stores", "aluminium", stores, hollow=True, finish="painted"), layer("Steel", "steel", struts), *wl], dict(AIR, parts=wp)


@piece("bomber")
def bomber():
    # four-engined heavy bomber of the 1940s: 22.6 m long, span 31 m; min .32 m
    O, O2, D = "#9d9a6c", "#88855c", "#46483f"
    Y = 3.4
    prof = [[-9, .62], [-6, .95], [-2, 1.2], [2, 1.3], [5.5, 1.22], [8, 1.05], [9.3, .85]]
    body = [fus("fuse", prof, Y, O, tail=[[-3.4, .36], [-1.6, .5], [0, .62]], up=4),
            wing("wing", O, Y-.35, 3.4, .8, 15.8, 5.4, 2.0, 9, .8, .34, dih=4, tip=.6),
            wing("tailplane", O, Y+.3, -8.6, .4, 6.4, 3.0, 1.3, 14, .42, .33, dih=2, tip=.6),
            side("fin", [(-8.2, Y+.5), (-12.6, Y+.7), (-12.7, Y+4.6), (-11.4, Y+4.6), (-9.7, Y+2.4)], .38, O, soft=.14),
            side("dorsal", [(-3.5, Y+.9), (-9.5, Y+.6), (-10, Y+2.3)], .34, O, soft=.1, blend=.2)]
    nac, props, parts = [], [], {}
    k = 0
    for x in (3.9, -3.9, 7.8, -7.8):
        k += 1
        y = Y-.45+(abs(x)-.8)*.07; zf = 3.4-(abs(x)-.8)*.158
        body.append(lathe(f"nac{k}", [x, y, zf-.3], [[.2, -2.6], [.48, -1.2], [.66, .2], [.72, 1.3]], O, rotate=[90, 0, 0], blend=.1))
        nac.append(grp(f"cowl{k}", [cyl("o", [x, y, zf+1.45], .76, .9, O2, axis="z", round=.3), cyl("i", [x, y, zf+1.9], .55, .7, D, axis="z", mode="sub")]))
        nac.append(cyl(f"engine{k}", [x, y, zf+1.55], .34, .4, D, axis="z", round=.3))
        l, p = prop(k, x, y, zf+2.05, 1.75, 3, .42, .32, D, .3, turn=k*37)
        props.append(l); parts.update(p)
    glass = [grp("nose", [ball("n", [0, Y, 9.3], [1.7, 1.7, 2.3], "#63747f"), bx("cut", -2, 2, 0, 9, 9.3, 12, "#63747f", mode="intersect")]),
             grp("cockpit", [ball("c", [0, Y+1.05, 5.1], [1.6, 1.3, 3.6], GL), bx("cut", -2, 2, Y+1.05, 9, 0, 9, GL, mode="intersect")]),
             ball("turret", [0, Y+1.35, 2.3], [1.2, 1.1, 1.2], GL),
             ball("belly", [0, Y-1.3, -.8], [1.25, 1.2, 1.25], GL),
             ports("waist", 1.0, Y+.15, -4.6, [.45, .55, .9], 2, 2.2),
             grp("tail_gun", [ball("t", [0, Y+.32, -12.35], [.72, .85, 1.0], GL)])]
    frames = [torus("noseband", [0, Y, 9.32], .84, .08, O2, axis="z"), torus("noseband2", [0, Y, 9.95], .66, .07, O2, axis="z"), cyl("nosetip", [0, Y, 10.45], .24, .2, O2, axis="z", round=.3),
              grp("cp_bow", [ball("c", [0, Y+1.05, 5.1], [1.66, 1.36, 3.66], O2), grp("cuts", [bx("a", -2, 2, Y+1.05, 9, 4.4, 4.56, O2), bx("b", -2, 2, Y+1.05, 9, 5.7, 5.86, O2), bx("s", -.08, .08, Y+1.05, 9, 0, 9, O2)], mode="intersect")]),
              torus("turret_ring", [0, Y+1.2, 2.3], .62, .1, O2), torus("belly_ring", [0, Y-1.3, -.8], .6, .09, O2, axis="x")]
    guns = [rod("chin", [0, Y-.5, 10.1], [0, Y-.55, 11], .17, D), grp("top_guns", [rod("g", [.22, Y+1.65, 2.6], [.22, Y+1.75, 4.0], .16, D)], mirror="x"),
            grp("tail_guns", [rod("g", [.17, Y+.3, -12.5], [.17, Y+.3, -13.9], .16, D)], mirror="x"), rod("aerial", [0, Y+1.1, 3.9], [0, Y+2.4, 3.9], .16, D)]
    struts = [rod(f"ms{s}", [s*3.9, .85, 3.3], [s*3.9, Y-.5, 2.9], .24, ST) for s in (1, -1)] + [rod("ts", [0, .45, -9], [0, Y-.45, -8.8], .2, ST), rod("axle", [-.3, .45, -9], [.3, .45, -9], .17, ST)]
    wl, wp = wheels([(3.9, .85, 3.3, .85, .55), (-3.9, .85, 3.3, .85, .55), (0, .45, -9, .45, .36)])
    parts.update(wp)
    return "Old bomber 22.6 m: olive four-engine heavy with glazed nose, gun turrets, tall tail fin, tail-wheel gear", [
        layer("Aluminium", "aluminium", body, hollow=True, finish="painted"), layer("Aluminium_cowl", "aluminium", nac+frames, hollow=True, finish="painted"), layer("Glass", "clear_glass", glass), layer("Iron", "iron", guns), layer("Steel", "steel", struts), *props, *wl], dict(AIR, parts=parts)


@piece("stealth_bomber")
def stealth_bomber():
    # flying wing: span 52 m, length 20 m; min .52 m
    G, G2, D = "#747c86", "#636a73", "#2c2f34"
    Y = 3.1
    strips = [[(0, 0), (4.6, -3), (4.6, -13.9), (0, -17)], [(4.4, -2.86), (8.1, -5.27), (8.1, -16), (4.4, -13.76)],
              [(7.9, -5.1), (13.1, -8.5), (13.1, -12.4), (7.9, -16.05)], [(12.9, -8.4), (26, -16.9), (23.7, -19.4), (12.9, -12.33)]]
    def outline(n, y0, y1, c, soft, g=0):
        return grp(n, [plan(f"s{i}", [(x, z+9) for x, z in s], y0, y1, c, soft=soft) for i, s in enumerate(strips)])
    half = grp("half", [outline("o", Y-1, Y+1, G, .1),
                        front("thick", [(-.5, Y-.9), (7, Y-.6), (27, Y-.2), (27, Y+.34), (7, Y+.62), (-.5, Y+.95)], -15, 12, G, mode="intersect", blend=.3)])
    body = [grp("wing", [half], mirror="x"),
            lathe("centre", [0, Y+.35, -1], [[.3, -7], [1.3, -3.5], [2.3, 1], [2.2, 4.5], [1.3, 7.5], [.25, 9.4]], G, rotate=[90, 0, 0], blend=.7),
            grp("humps", [grp("hump", [ball("h", [4.7, Y+.35, -.2], [3.7, 3.0, 10], G), bx("face", 2, 8, Y, Y+4, 2.9, 9, G, mode="sub", round=.1),
                                       ball("mouth", [4.7, Y+1.05, 2.9], [2.3, .95, 3], D, mode="sub"), bx("duct", 3.9, 5.5, Y+1.0, Y+3, -8, -3.6, D, mode="sub", round=.4)])], mirror="x", blend=.4),
            grp("lines", [box("le", [12.5, Y, -1.1], [27, 6, .2], D, rotate=[0, 33, 0])], mode="seam", blend=.22, mirror="x")]
    glass = [grp("win", [ball("c", [0, Y+1.55, 4.3], [2.9, 1.8, 4.2], GL), grp("panes", [bx("f", .12, 1.3, Y+1.75, 9, 5.0, 6.1, GL), bx("s", 1.02, 3, Y+1.75, 9, 3.6, 4.7, GL)], mode="intersect", mirror="x")])]
    cabin = [ball("cab", [0, Y+1.5, 4.25], [2.75, 1.7, 4.1], G2)]
    struts = [rod("ns", [0, .6, 4.5], [0, Y-.4, 4.5], .32, ST), rod("axle_n", [-.4, .6, 4.5], [.4, .6, 4.5], .28, ST)] + [rod(f"ms{s}", [s*6, .9, -2.5], [s*6, Y-.3, -2.5], .4, ST) for s in (1, -1)]
    doors = [bx("nd", .5, .75, Y-2, Y-.7, 3.4, 5.8, G2, mirror="x"), bx("md", 6.9, 7.2, Y-2, Y-.4, -4, -1, G2, mirror="x")]
    wl, wp = wheels([(.4, .6, 4.5, .6, .55), (-.4, .6, 4.5, .6, .55), (6.55, .9, -2.5, .9, .65), (-6.55, .9, -2.5, .9, .65)])
    return "Stealth bomber, span 52 m: grey flying wing with saw-tooth trailing edge, two engine humps, cockpit windows, no tail", [
        layer("Plastic", "plastic", body+cabin+doors, hollow=True, finish="painted"), layer("Glass", "clear_glass", glass), layer("Steel", "steel", struts), *wl], dict(AIR, parts=wp)


@piece("private_jet")
def private_jet():
    # business jet 17 m, span 16 m; min .17 m
    Y = 2.15
    prof = [[-4.6, .82], [-2, .95], [2, .95], [4.6, .9], [6.2, .7], [7.4, .48], [8.2, .22], [8.5, .08]]
    tail = [[-4, .12], [-2.6, .32], [-1, .68], [0, .82]]
    body = [fus("fuse", prof, Y, W, tail=tail, up=6),
            wing("wing", W, Y-.55, 1.3, .6, 7.7, 3.0, 1.05, 27, .38, .18, dih=4),
            wing("tailplane", W, Y+3.3, -6.95, 0, 3.3, 1.7, .75, 30, .24, .18),
            side("fin", [(-4.6, Y+.4), (-7.8, Y+.6), (-8.9, Y+3.4), (-7.0, Y+3.4)], .24, W, soft=.09),
            grp("winglet", [side("w", [(-2.35, 0), (-3.4, 0), (-4.3, 1.45), (-3.85, 1.45)], .19, W, soft=.06)], at=[7.65, Y-.06, 0], rotate=[0, 0, -14], mirror="x")]
    eng, dark = [], []
    for s in (1, -1):
        c, d = nacelle(f"eng{s}", (s*1.62, Y+.55, -4.1), 3.1, .56, W)
        eng += [c, bx(f"pylon{s}", min(s*.7, s*1.2), max(s*.7, s*1.2), Y+.42, Y+.62, -4.8, -3.4, W, round=.2)]; dark += d
        dark.append(torus(f"lip{s}", [s*1.62, Y+.55, -2.6], .46, .07, "#aab0b6", axis="z"))
    glass = [grp("cockpit", [fus("g", prof, Y, GL, grow=.025), grp("panes", [bx("f", .06, .42, Y+.3, 4, 6.05, 7.15, GL), bx("s", .5, 2, Y+.24, Y+.66, 5.6, 6.7, GL)], mode="intersect", mirror="x")]),
             ports("win", .925, Y+.22, .9, [.1, .42, .32], 7, .72)]
    stripe = [grp("stripe", [fus("s", prof, Y, "#3d5578", grow=.012), bx("band", -2, 2, Y-.2, Y-.08, -4.5, 7.4, "#3d5578", mode="intersect")]),
              grp("door", [fus("d", prof, Y, "#8d949c", grow=.008), grp("o", [bx("a", 0, 2, Y-.55, Y+.62, 4.25, 5.15, "#8d949c"), bx("in", -.1, 2.1, Y-.47, Y+.54, 4.33, 5.07, "#8d949c", mode="sub")], mode="intersect")])]
    struts = [rod("ns", [0, .32, 5.6], [0, Y-.7, 5.6], .12, ST), rod("axle", [-.25, .32, 5.6], [.25, .32, 5.6], .1, ST)] + [rod(f"ms{s}", [s*1.55, .42, -1], [s*1.55, Y-.55, -1], .14, ST) for s in (1, -1)]
    wl, wp = wheels([(.2, .32, 5.6, .32, .2), (-.2, .32, 5.6, .32, .2), (1.75, .42, -1, .42, .28), (-1.75, .42, -1, .42, .28)])
    return "Private jet 17 m: white, pointed nose, oval windows, low swept wings with winglets, two rear engines, T tail", [
        layer("Aluminium", "aluminium", body+eng, hollow=True, finish="painted"), layer("Aluminium_stripe", "aluminium", stripe, hollow=True, finish="painted"), layer("Steel_engine", "steel", dark), layer("Glass", "clear_glass", glass), layer("Steel", "steel", struts), *wl], dict(AIR, parts=wp)


@piece("cargo_plane")
def cargo_plane():
    # military airlifter 50 m, span 50 m; min .5 m
    G, G2, D = "#aab1b7", "#8f979f", "#373b40"
    Y = 4.8
    prof = [[-8, 3.25], [0, 3.35], [10, 3.35], [16, 3.2], [20, 2.55], [22.5, 1.6], [23.6, .5]]
    body = [fus("fuse", prof, Y, G, tail=[[-17, .55], [-13, 1.1], [-7, 2.15], [0, 3.25]], up=8),
            wing("wing", G, Y+3.15, 7.4, 0, 25.5, 9.6, 3.0, 25, 1.45, .55, dih=-3.5),
            ball("wingroot", [0, Y+2.85, 1.8], [6.4, 2.2, 13], G, blend=.8),
            side("fin", [(-13.5, Y+3), (-22, Y+3.4), (-27.4, Y+12.4), (-21.6, Y+12.4)], .9, G, soft=.3, blend=.4),
            wing("tailplane", G, Y+12.3, -21.0, 0, 10, 4.6, 2.0, 30, .65, .52),
            ball("bullet", [0, Y+12.3, -23], [1.3, 1.3, 7], G, blend=.3),
            grp("sponson", [ball("s", [2.8, Y-2.4, 1.5], [2.6, 3.1, 13], G)], mirror="x", blend=.7),
            grp("tipfin", [side("w", [(-5.1, 0), (-7.1, 0), (-8.6, 2.6), (-7.6, 2.6)], .55, G, soft=.18)], at=[25.4, Y+1.62, 0], rotate=[0, 0, -12], mirror="x")]
    eng, dark = [], []
    for i, x in enumerate((8, -8, 15.5, -15.5)):
        y = Y+3.15-abs(x)*.061; zle = 7.4-abs(x)*.466
        c, d = nacelle(f"eng{i}", (x, y-2.0, zle+1.0), 5.6, 1.25, G, D)
        eng += [c, side(f"pylon{i}", [(zle-3.4, y-.2), (zle+.2, y-.2), (zle+1.8, y-1.2), (zle-1.2, y-1.4)], .55, G, x=x, soft=.15)]; dark += d
    glass = [grp("cockpit", [fus("g", prof, Y, GL, grow=.07), grp("panes", [bx("a", .1, .85, Y+1.15, Y+2.2, 18, 24, GL), bx("b", 1.05, 1.75, Y+1.0, Y+2.05, 18, 24, GL), bx("c", 1.95, 4, Y+.85, Y+1.85, 18.2, 21.3, GL)], mode="intersect", mirror="x")]),
             ports("win", 3.3, Y+.5, 8, [.25, .75, .65], 3, 4.5)]
    marks = [grp("door", [fus("d", prof, Y, G2, grow=.05), grp("o", [bx("a", 0, 6, Y-2, Y+.6, 14.4, 16, G2), bx("in", -.1, 6.1, Y-1.78, Y+.38, 14.62, 15.78, G2, mode="sub")], mode="intersect")]),
             grp("radome", [fus("r", prof, Y, G2, grow=.05), bx("tip", -3, 3, 0, 12, 22.3, 26, G2, mode="intersect")])]
    struts = [rod("ns", [0, 1.0, 17], [0, Y-2.8, 17], .45, ST), rod("axle", [-.8, 1, 17], [.8, 1, 17], .38, ST)]
    for s in (1, -1):
        struts += [rod(f"ms{s}{z}", [s*3.2, 1.25, z], [s*3.0, Y-2.4, z], .5, ST) for z in (-.5, 3.5)]
    lst = [(.7, 1, 17, 1.0, .7), (-.7, 1, 17, 1.0, .7)] + [(s*3.75, 1.25, z, 1.25, .9) for s in (1, -1) for z in (-.5, 3.5)]
    wl, wp = wheels(lst)
    return "Cargo plane 50 m: fat grey fuselage, high drooping wings with four engines, upswept tail ramp, T tail", [
        layer("Aluminium", "aluminium", body+eng, hollow=True, finish="painted"), layer("Aluminium_trim", "aluminium", marks, hollow=True, finish="painted"), layer("Steel_engine", "steel", dark, hollow=True), layer("Glass", "clear_glass", glass), layer("Steel", "steel", struts), *wl], dict(AIR, parts=wp)


@piece("passenger_jet")
def passenger_jet():
    # airliner 38 m, span 36 m; min .38 m
    Y = 4.1
    prof = [[-9, 1.98], [0, 2.0], [11, 2.0], [15, 1.85], [17.5, 1.35], [18.8, .7], [19.2, .2]]
    body = [fus("fuse", prof, Y, W, tail=[[-10.2, .3], [-7, .85], [-3.5, 1.55], [0, 1.98]], up=5.5),
            wing("wing", W, Y-1.25, 4.6, .8, 17.4, 6.6, 1.7, 28, .95, .42, dih=5.5),
            ball("belly", [0, Y-1.3, .8], [4.6, 1.9, 11], W, blend=.6),
            wing("tailplane", W, Y+.75, -13.2, .5, 6.4, 3.6, 1.3, 33, .5, .39, dih=5),
            side("fin", [(-10.6, Y+1.3), (-17, Y+1.6), (-20, Y+8.2), (-17.4, Y+8.2)], .52, W, soft=.18, blend=.3),
            grp("winglet", [side("w", [(-4.3, 0), (-5.9, 0), (-7.5, 2.4), (-6.8, 2.4)], .42, W, soft=.13)], at=[17.25, Y+.33, 0], rotate=[0, 0, -10], mirror="x")]
    eng, dark = [], []
    for s in (1, -1):
        c, d = nacelle(f"eng{s}", (s*5.9, Y-2.15, 3.3), 4.3, 1.12, W)
        eng += [c, side(f"pylon{s}", [(.2, Y-1.25), (3.2, Y-1.0), (4.0, Y-1.35), (.8, Y-1.6)], .42, W, x=s*5.9, soft=.1)]; dark += d
        dark.append(torus(f"lip{s}", [s*5.9, Y-2.15, 5.45], .9, .14, "#aab0b6", axis="z"))
    glass = [grp("cockpit", [fus("g", prof, Y, GL, grow=.045), grp("panes", [bx("a", .07, .62, Y+.62, Y+1.3, 14, 20, GL), bx("b", .74, 3, Y+.55, Y+1.18, 15.7, 17.3, GL)], mode="intersect", mirror="x")]),
             ports("win", 1.95, Y+.4, 1.4, [.16, .5, .36], 26, .82)]
    D = "#9aa2aa"
    doors = [grp(f"door{i}", [fus("d", prof, Y, D, grow=.028), grp("o", [bx("a", 0, 4, Y-.7, Y+1.05, z, z+1.05, D), bx("in", -.1, 4.1, Y-.56, Y+.91, z+.14, z+.91, D, mode="sub")], mode="intersect", mirror="x")]) for i, z in enumerate((12.7, -10.4))]
    struts = [rod("ns", [0, .5, 13.6], [0, Y-1.6, 13.6], .26, ST), rod("axle", [-.45, .5, 13.6], [.45, .5, 13.6], .22, ST)] + [rod(f"ms{s}", [s*3.4, .75, -.4], [s*3.0, Y-1.3, -.4], .34, ST) for s in (1, -1)]
    wl, wp = wheels([(.45, .5, 13.6, .5, .42), (-.45, .5, 13.6, .5, .42), (3.75, .75, -.4, .75, .55), (-3.75, .75, -.4, .75, .55)])
    return "Passenger jet 38 m: white airliner, long row of windows, low swept wings with winglets and two engines, single tall fin", [
        layer("Aluminium", "aluminium", body+eng, hollow=True, finish="painted"), layer("Aluminium_doors", "aluminium", doors, hollow=True, finish="painted"), layer("Steel_engine", "steel", dark), layer("Glass", "clear_glass", glass), layer("Steel", "steel", struts), *wl], dict(AIR, parts=wp)


@piece("propeller_plane")
def propeller_plane():
    # light high-wing four-seater: 8.3 m long, span 11 m; min 11 cm
    B = "#3b5f8a"
    body = [lathe("cowl", [0, 1.36, 0], [[.52, 1.4], [.49, 2.3], [.4, 2.8], [.3, 2.98]], W, rotate=[90, 0, 0]),
            front("sect", [(-.42, .85), (.42, .85), (.56, 1.2), (.52, 1.7), (-.52, 1.7), (-.56, 1.2)], -.7, 1.65, W, soft=.22),
            side("tailboom", [(-.5, .9), (-4.6, 1.5), (-4.6, 1.85), (-.5, 1.72)], .9, W, soft=.14),
            ]
    taper = plan("taper", [(.58, -.4), (.1, -4.75), (-.1, -4.75), (-.58, -.4), (-.58, 1.6), (-.36, 3.0), (.36, 3.0), (.58, 1.6)], 0, 3, W, mode="intersect", soft=.1)
    body = [grp("fuse", [*body, taper]),
            wing("wing", W, 2.42, 1.25, 0, 5.5, 1.6, 1.35, 3, .24, .15, dih=1.5, tip=.35),
            wing("tailplane", W, 1.68, -3.65, 0, 1.75, 1.15, .75, 12, .14, .12),
            side("fin", [(-3.2, 1.7), (-4.7, 1.7), (-5.2, 3.35), (-4.55, 3.35)], .14, W, soft=.05)]
    glass = [grp("cabin", [side("c", [(-1.05, 1.66), (1.62, 1.66), (.98, 2.38), (-.5, 2.38)], .98, GL, soft=.14)])]
    posts = [grp("post", [rod("a", [.49, 1.7, 1.55], [.47, 2.38, .95], .06, W, round_=1), rod("b", [.5, 1.7, .25], [.49, 2.38, .25], .065, W)], mirror="x"), bx("roof", -.5, .5, 2.28, 2.42, -.6, .98, W, round=.3)]
    stripe = [grp("s", [bx("a", .545, .585, 1.38, 1.5, -.55, 1.6, B), rod("t", [.55, 1.44, -.5], [.11, 1.66, -4.55], .045, B, round_=1), rod("n", [.55, 1.44, 1.55], [.45, 1.42, 2.75], .045, B, round_=1)], mirror="x"),
              grp("tips", [bx("t", 5.38, 5.58, 2.49, 2.63, -.2, 1.0, B, round=.4)], mirror="x"), side("finstripe", [(-4.45, 2.9), (-5.07, 2.9), (-5.13, 3.12), (-4.52, 3.12)], .17, B)]
    struts = [grp("strut", [rod("w", [.5, 1.05, .45], [2.6, 2.4, .55], .065, "#dfe2e4", round_=1)], mirror="x"),
              grp("leg", [rod("l", [.35, .95, .2], [1.2, .34, .1], .075, "#dfe2e4", round_=1)], mirror="x"), rod("nleg", [0, 1.05, 2.45], [0, .28, 2.55], .07, ST)]
    pants = [grp("pant", [ball("p", [1.27, .42, .08], [.3, .42, .92], W), bx("cut", .9, 1.7, .27, 2, -1, 1, W, mode="intersect")], mirror="x"),
             grp("npant", [ball("p", [0, .36, 2.55], [.28, .36, .72], W), bx("cut", -1, 1, .23, 2, 1.5, 3.5, W, mode="intersect")])]
    intake = [grp("in", [bx("m", .1, .3, 1.12, 1.32, 2.94, 3.06, DK, round=.4)], mirror="x"), rod("exhaust", [.2, 1.0, 2.6], [.2, .82, 2.5], .065, DK)]
    pl, pp = prop(1, 0, 1.38, 3.04, .98, 2, .18, .12, "#55585e", .19, turn=32)
    wl, wp = wheels([(1.27, .24, .1, .24, .16), (-1.27, .24, .1, .24, .16), (0, .2, 2.55, .2, .14)])
    pp.update(wp)
    return "Propeller plane 8.3 m: white high-wing four-seater with blue stripe, wing struts, wheel fairings, two-blade propeller", [
        layer("Aluminium", "aluminium", body+posts+struts[:2], hollow=True, finish="painted"), layer("Plastic", "plastic", pants, finish="painted"), layer("Aluminium_stripe", "aluminium", stripe, finish="painted"), layer("Glass", "clear_glass", glass), layer("Steel", "steel", [struts[2]]+intake), pl, *wl], dict(AIR, parts=pp)


@piece("crop_duster")
def crop_duster():
    # spray biplane: 7.6 m long, span 11 m; min 11 cm
    YE, YE2, D = "#f4c93e", "#e0b230", "#3b3e43"
    Y = 1.75
    prof = [[-2.4, .42], [-1, .58], [.6, .64], [1.8, .66], [2.35, .66]]
    body = [fus("fuse", prof, Y, YE, tail=[[-2.3, .12], [-1.2, .25], [0, .42]], up=5),
            side("hump", [(-3.2, Y+.1), (1.2, Y+.4), (.7, Y+.86), (-.6, Y+.88)], .62, YE, soft=.24, blend=.12),
            wing("top_wing", YE, 3.15, 1.75, 0, 5.5, 1.4, 1.3, 7, .2, .15, dih=3, tip=.6),
            wing("low_wing", YE, 1.32, 1.15, .3, 4.9, 1.3, 1.15, 4, .2, .14, dih=4, tip=.6),
            wing("tailplane", YE, Y+.2, -3.6, 0, 2.0, 1.2, .7, 15, .14, .12, tip=.5),
            side("fin", [(-3.3, Y+.3), (-4.75, Y+.3), (-5.0, Y+1.8), (-4.35, Y+1.8), (-3.9, Y+1.3)], .14, YE, soft=.05)]
    cowl = [grp("cowl", [lathe("o", [0, Y, 2.62], [[.66, -.34], [.74, -.1], [.74, .14], [.62, .32]], YE2, rotate=[90, 0, 0]), cyl("i", [0, Y, 2.95], .52, .66, D, axis="z", mode="sub")])]
    engine = [cyl("case", [0, Y, 2.55], .25, .42, D, axis="z", round=.3), grp("cyls", [cyl("c", [0, .33, 2.6], .1, .36, "#5d6066", round=.3)], at=[0, Y, 0]) ]
    engine = [engine[0]] + [grp(f"cy{i}", [cyl("c", [0, .34, 0], .1, .34, "#5d6066", round=.35)], at=[0, Y, 2.66], rotate=[0, 0, i*360/7]) for i in range(7)]
    cockpit = [grp("canopy", [ball("c", [0, Y+.82, -.1], [.62, .66, 1.25], GL), bx("cut", -1, 1, Y+.74, 5, -2, 2, GL, mode="intersect")])]
    frame = [torus("rim", [0, Y+.86, -.1], .29, .06, D, axis="y"), rod("rollbar", [0, Y+.8, -.55], [0, Y+1.2, -.55], .07, D, round_=1)]
    struts = [grp("outer", [rod("f", [3.5, 1.53, .65], [3.75, 3.3, 1.15], .06, YE2, round_=1), rod("r", [3.5, 1.53, .15], [3.75, 3.3, .6], .06, YE2, round_=1)], mirror="x"),
              grp("cabane", [rod("f", [.45, Y+.3, .9], [.6, 3.1, 1.4], .065, YE2, round_=1), rod("r", [.45, Y+.3, .3], [.6, 3.1, .7], .065, YE2, round_=1)], mirror="x")]
    wires = [grp("wires", [rod("a", [.6, 3.1, .9], [3.5, 1.55, .5], .057, ST), rod("b", [.55, 1.5, .5], [3.75, 3.28, .9], .057, ST)], mirror="x")]
    gear = [grp("leg", [rod("a", [.4, Y-.45, 1.5], [1.15, .45, 1.55], .09, YE2, round_=1), rod("b", [.4, Y-.45, .7], [1.15, .45, 1.55], .07, YE2, round_=1)], mirror="x"),
            rod("tail_leg", [0, Y-.15, -3.6], [0, .22, -3.95], .07, D, round_=1)]
    spray = [grp("bar", [rod("boom", [0, .92, .0], [4.5, 1.22, -.0], .06, D, round_=1)], mirror="x"),
             grp("nozzles", [rod("n", [0, 0, 0], [0, -.2, -.05], .06, D, round_=1)], at=[0, 0, 0])]
    spray = [spray[0]] + [grp(f"nz{i}", [rod("n", [x, .92+x*.0667, 0], [x, .75+x*.0667, -.06], .06, D, round_=1), rod("h", [x, .92+x*.0667, 0], [x, 1.32+max(x-.3, 0)*.07, .2], .057, D)], mirror="x") for i, x in enumerate((.9, 1.7, 2.5, 3.3, 4.1))]
    spray.append(cyl("pump", [0, .98, .1], .14, .3, D, axis="z", round=.3))
    spray.append(rod("pumpstem", [0, .95, .1], [0, 1.3, .2], .08, D))
    pl, pp = prop(1, 0, Y, 2.98, 1.3, 2, .22, .12, "#c9ccd0", .2, turn=-38)
    wl, wp = wheels([(1.3, .45, 1.55, .45, .26), (-1.3, .45, 1.55, .45, .26), (0, .22, -3.95, .22, .14)])
    pp.update(wp)
    return "Crop duster 8 m: yellow spray biplane with radial engine, canopy, strutted double wings, spray boom with nozzles", [
        layer("Aluminium", "aluminium", body+cowl+struts+gear, hollow=True, finish="painted"), layer("Iron", "iron", engine+frame), layer("Glass", "clear_glass", cockpit), layer("Steel", "steel", wires), layer("Iron_spray", "iron", spray), pl, *wl], dict(AIR, parts=pp)


run(__file__)
