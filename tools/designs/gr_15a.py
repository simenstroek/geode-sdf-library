"""Grow sheet 15, rows 1-2: the building site."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

TYRE, YEL, YEL_D, DARK, GLASS = "#3a3a3c", "#dda52c", "#b9861f", "#46484b", "#7e98a4"


def prism(n, pts, x0, x1, c, soft=0, **k):
    """Side outline [(z, y), ...], counter-clockwise, extruded across x from x0 to x1."""
    return poly(n, pts, -(x1-x0)/2, (x1-x0)/2, c, soft, at=[(x0+x1)/2, 0, 0], rotate=[0, -90, 0], **k)


def beam(n, a, b, w, t, c, round_=.03, **k):
    """Flat bar in a side plane: from a to b given as (x, y, z) with the same x; w across x, t deep."""
    dy, dz = b[1]-a[1], b[2]-a[2]
    return box(n, P(a[0], (a[1]+b[1])/2, (a[2]+b[2])/2), P(w, t, math.hypot(dy, dz)+t*.6), c, rotate=[round(math.degrees(math.atan2(-dy, dz)), 3), 0, 0], round=round_, **k)


def wheels(spots, R, W, rim, lugs=18):
    """One rubber tyre with tread and a dished rim per spot (x, z); each is a spinning part."""
    layers, parts = [], {}
    for i, (x, z) in enumerate(spots, 1):
        s = 1 if x > 0 else -1
        tyre = grp("tyre", [lathe("body", [x, R, z], [[R*.82, -W/2], [R*.96, -W*.44], [R, -W*.3], [R, W*.3], [R*.96, W*.44], [R*.82, W/2]], TYRE, axis="x"),
                            cyl("bore", [x, R, z], R*.56, W*2, TYRE, axis="x", mode="sub"),
                            grp("tread", [box("lug", [0, 0, 0], [W*1.2, R*.07, R*.14], TYRE)], at=[x, R, z], repeat=rad(lugs, R, "x"), mode="sub")])
        wheel = [cyl("barrel", [x, R, z], R*.58, W*.72, rim, axis="x"), cyl("dish", [x+s*W*.4, R, z], R*.45, W*.36, rim, axis="x", mode="sub"),
                 cyl("hub", [x+s*W*.24, R, z], R*.2, W*.34, rim, axis="x", round=.1),
                 grp("nuts", [cyl("nut", [0, 0, 0], R*.042, W*.14, rim, axis="x")], at=[x+s*W*.2, R, z], repeat=rad(8, R*.32, "x"))]
        a, b = f"Rubber_wheel_{i}", f"Steel_wheel_{i}"
        layers += [layer(a, "rubber", [tyre], hollow=True), layer(b, "steel", wheel, hollow=True, finish="painted")]
        parts[f"wheel_{i}"] = part([a, b], "spin", [x, R, z], [1, 0, 0])
    return layers, parts


@piece("caution_tape")
def caution_tape():
    # roll 16 cm across, 6 cm wide, cardboard core 9 cm; 16 cm of tape runs out on the table
    Y, K, C = "#ecc62f", "#2f2d2a", "#b8956a"
    R, W, cx = .08, .06, 0
    roll = [cyl("roll", [cx, R, 0], R, W, Y, axis="z", round=.004), cyl("bore", [cx, R, 0], .05, W*2, Y, axis="z", mode="sub"),
            grp("windings", [torus("line", [cx, R, z], r, .0009, Y, axis="z") for r in (.061, .07) for z in (-W/2, W/2)], mode="sub")]
    core = [cyl("core", [cx, R, 0], .0505, W*1.02, C, axis="z"), cyl("hole", [cx, R, 0], .043, W*2, C, axis="z", mode="sub")]
    def slabs(n, at, tang, radial, offs):
        return grp(n, [box(f"s{j}", [at[0]+o[0], at[1]+o[1], at[2]], tang, K, rotate=radial) for j, o in enumerate(offs)])
    black = []
    for i in range(12):
        black.append(grp(f"on{i}", [box("s", [R, 0, 0], [.02, .02, .12], K, rotate=[42, 0, 0])], at=[cx, R, 0], rotate=[0, 0, i*30+8]))
    stripes = grp("roll_stripes", [cyl("skin", [cx, R, 0], R+.0007, W*.985, K, axis="z"), cyl("in", [cx, R, 0], R-.003, W*2, K, axis="z", mode="sub"),
                                   grp("diag", black, mode="intersect")])
    path = [(cx+.062, .131), (cx+.084, .098), (cx+.093, .055), (cx+.104, .02), (cx+.125, .004), (cx+.17, .0025), (cx+.205, .006), (cx+.232, .003)]
    path = [(cx+R*cs(52), R+R*sn(52)-.001)] + [(cx+R*cs(25)+.003, R+R*sn(25))] + path[2:]
    tail, marks, s = [], [], 0.0
    for i, (a, b) in enumerate(zip(path, path[1:])):
        l = math.dist(a, b); ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])); mid = [(a[0]+b[0])/2, (a[1]+b[1])/2, 0]
        tail.append(box(f"t{i}", P(*mid), P(l+.003, .0042, W*.98), Y, rotate=[0, 0, round(ang, 3)]))
        k = [j*.04 - s - l/2 for j in range(int((s-.04)/.04), int((s+l+.04)/.04)+1)]
        marks.append(grp(f"m{i}", [box("slab", [0, 0, 0], [l+.0005, .0056, W*.95], K),
                                   grp("diag", [box(f"d{j}", [round(q, 5), 0, 0], [.014, .02, .12], K, rotate=[0, 42, 0]) for j, q in enumerate(k)], mode="intersect")],
                         at=P(*mid), rotate=[0, 0, round(ang, 3)]))
        s += l
    return "Roll of barrier tape: yellow with black slanting stripes, cardboard core, a loose end lying out", [
        layer("Plastic", "plastic", roll+tail), layer("Plastic_stripe", "plastic", [stripes, *marks]), layer("Cardboard", "cardboard", core)], {"mount": "surface"}


@piece("scaffolding")
def scaffolding():
    # tube scaffold tower 1.3 m wide (x) x 2.4 m long (z), 3.4 m high, deck at 2.3 m
    S1, S2, W_ = "#a9aeb2", "#8b9095", "#c9a56e"
    X, Z, H, r = .65, 1.2, 3.4, .03
    tubes = [rod("post", [X, .02, Z], [X, H, Z], .034, S1, mirror="xz"), box("foot", [X, .012, Z], [.18, .025, .18], S2, mirror="xz"),
             cyl("collar", [X, .25, Z], .048, .06, S2, mirror="xz", repeat=lin(1, 7, 1, 0, .5, 0)), cyl("cap", [X, H, Z], .042, .05, S2, mirror="xz")]
    for y in (.25, 2.25, 2.82, H-.08):
        tubes += [rod("long", [X, y, -Z], [X, y, Z], r, S1, mirror="x"), rod("cross", [-X, y, Z], [X, y, Z], r, S1, mirror="z")]
    tubes += [rod("brace1", [X, .25, -Z], [X, 2.2, Z], .024, S1, mirror="x"), rod("brace2", [X, .25, Z], [X, 2.2, -Z], .024, S1, mirror="x"),
              rod("back1", [-X, .25, -Z], [X, 1.25, -Z], .024, S1), rod("back2", [X, 1.25, -Z], [-X, 2.25, -Z], .024, S1),
              rod("mid", [-X, 1.25, -Z], [X, 1.25, -Z], r, S1)]
    zf = Z+.09
    ladder = [beam("rail", (x, .02, zf+.3), (x, 2.33, zf-.03), .045, .06, S2, .008) for x in (-.38, .02)]
    ladder += [rod(f"rung{i}", [-.38, .28+i*.26, zf+.3-.33*(.26+i*.26)/2.31], [.02, .28+i*.26, zf+.3-.33*(.26+i*.26)/2.31], .02, S2) for i in range(8)]
    ladder += [rod("hook", [x, 2.29, zf-.02], [x, 2.29, Z-.01], .022, S2) for x in (-.38, .02)]
    deck = [box("boards", [0, 2.3, 0], [2*X-.05, .06, 2*Z+.02], W_, round=.008), box("gap", [0, 2.33, 0], [.018, .03, 2*Z+.1], W_, mode="sub", repeat=None) ]
    deck[1] = grp("gaps", [box("gap", [x, 2.33, 0], [.016, .03, 2.6], W_) for x in (-.31, 0, .31)], mode="sub")
    toe = [box("toe_side", [X-.01, 2.33, 0], [.035, .15, 2*Z], S2, mirror="x"), box("toe_end", [0, 2.33, Z-.01], [2*X, .15, .035], S2, mirror="z")]
    return "Scaffold tower: four tube posts on base plates, braces, a plank deck with toe boards, guard rails and a ladder", [
        layer("Steel", "steel", tubes+ladder+toe, hollow=True), layer("Wood", "lumber", deck)]


@piece("jersey_barrier")
def jersey_barrier():
    # 3 m long, 81 cm high, 61 cm wide foot, 20 cm top; runs along x, sloped faces front and back
    C = "#b7b5ae"
    low = prism("low", [(-.305, 0), (.305, 0), (.305, .08), (.17, .30), (-.17, .30), (-.305, .08)], -1.5, 1.5, C, soft=.012)
    up_ = prism("up", [(-.175, .28), (.175, .28), (.1, .81), (-.1, .81)], -1.5, 1.5, C, soft=.012)
    cuts = [box("drain", [.75, 0, 0], [.5, .17, .8], C, mode="sub", round=.04, mirror="x"),
            box("key", [1.5, .52, 0], [.14, .62, .07], C, mode="sub", round=.008, mirror="x"),
            cyl("lift", [.95, .66, 0], .033, .5, C, axis="z", mode="sub", mirror="x")]
    return "Concrete road barrier: wide sloped foot, narrow top, drain slots below, joint slots in the ends", [layer("Concrete", "concrete", [low, up_, *cuts])]


@piece("portable_toilet")
def portable_toilet():
    # 1.12 x 1.15 m, 2.35 m high; door to +z, vent pipe at the back
    G, G2, WH, D = "#a3a8ac", "#8c9196", "#e8e8e4", "#4b4e52"
    walls = [box("shell", [0, 1.1, 0], [1.1, 1.96, 1.12], G, round=.05), box("room", [0, 1.1, 0], [1.0, 1.9, 1.02], G, mode="sub"),
             box("doorway", [.02, 1.06, .56], [.74, 1.82, .2], G, mode="sub"),
             grp("side_panel", [box("p", [.55, y, 0], [.05, .72, .82], G, round=.02) for y in (.62, 1.5)], mode="sub", mirror="x"),
             box("side_rib", [.53, .62, -.2], [.04, .52, .09], G, round=.012, repeat=lin(1, 1, 3, 0, 0, .2), mirror="x"),
             box("back_panel", [0, 1.12, -.56], [.78, 1.55, .05], G, mode="sub", round=.02),
             box("corner", [.525, 1.1, .535], [.09, 1.98, .09], G2, round=.025, mirror="xz"),
             box("vent_slot", [-.26, 1.99, .565], [.3, .025, .04], D, repeat=lin(1, 2, 1, 0, -.05, 0))]
    door = [box("door", [.02, 1.06, .545], [.72, 1.8, .045], G, round=.012),
            grp("arch", [box("low", [.02, .98, .575], [.54, 1.3, .05], G), cyl("top", [.02, 1.63, .575], .27, .05, G, axis="z")], mode="sub"),
            box("panel", [.02, .62, .562], [.44, .5, .025], G, round=.012), box("panel2", [.02, 1.33, .562], [.44, .76, .025], G, round=.012),
            box("frame_l", [-.3, 1.06, .572], [.035, 1.74, .025], WH), box("frame_r", [.34, 1.06, .572], [.035, 1.74, .025], WH)]
    handle = [box("plate", [.3, 1.12, .59], [.08, .15, .03], D, round=.012), box("grip", [.27, 1.12, .61], [.1, .03, .03], D, round=.01),
              box("hinge", [-.34, 1.06, .582], [.035, .12, .025], D, repeat=lin(1, 3, 1, 0, .6, 0), at_=None) ]
    handle[2] = grp("hinges", [box("h", [-.335, y, .578], [.035, .12, .025], D) for y in (.4, 1.06, 1.72)])
    base = [box("skid", [0, .08, 0], [1.16, .12, 1.18], G2, round=.025), box("fork", [.3, .03, 0], [.2, .07, 1.2], G2, mirror="x"),
            box("block", [.54, .09, .54], [.14, .18, .14], G2, round=.02, mirror="xz")]
    roof = [box("eave", [0, 2.1, 0], [1.18, .1, 1.2], WH, round=.03),
            grp("dome", [cyl("arc", [0, 1.42, 0], .92, 1.12, WH, axis="z"), box("clip", [0, 2.24, 0], [1.1, .2, 1.14], WH, mode="intersect", blend=.03)]),
            box("rib", [0, 2.335, .2], [.8, .03, .09], WH, round=.012, repeat=lin(1, 1, 3, 0, 0, -.22))]
    pipe = [cyl("pipe", [-.34, 2.35, -.36], .055, .4, D), cyl("pipe_cap", [-.34, 2.56, -.36], .07, .05, D, round=.2)]
    return "Portable toilet cabin: grey moulded walls, arched door with handle, white curved roof, vent pipe, skid foot", [
        layer("Plastic", "plastic", walls+base, hollow=True), layer("Plastic_door", "plastic", door, hollow=True),
        layer("Plastic_handle", "plastic", handle), layer("Plastic_roof", "plastic", roof+pipe, hollow=True)], {"parts": {"door": part(["Plastic_door", "Plastic_handle"], "hinge", [-.34, 1.06, .56], [0, 1, 0])}}


@piece("construction_crane")
def construction_crane():
    # tower crane, 24 m high, jib 20 m to +x, counter jib 8 m to -x, mast 1.6 m square
    Y, G, WH, K = "#dca02b", "#8d9296", "#e4e5e2", "#4a4d50"
    a, r = .8, .15
    base = [rod("leg", [2.3, .35, 2.3], [a, 3.0, a], .2, G, mirror="xz"), box("foot", [2.3, .18, 2.3], [.8, .36, .8], Y, mirror="xz", round=.06),
            rod("tie_x", [-2.3, .45, 2.3], [2.3, .45, 2.3], .17, G, mirror="z"), rod("tie_z", [2.3, .45, -2.3], [2.3, .45, 2.3], .17, G, mirror="x"),
            rod("knee_x", [-a, 3.0, a], [a, 3.0, a], .17, G, mirror="z"), rod("knee_z", [a, 3.0, -a], [a, 3.0, a], .17, G, mirror="x")]
    mast = [rod("chord", [a, .4, a], [a, 17.6, a], .17, Y, mirror="xz")]
    ys = [.5+i*1.5 for i in range(12)]
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        s = 1 if i % 2 else -1
        mast += [rod(f"df{i}", [-a*s, y0, a], [a*s, y1, a], .11, Y, mirror="z"), rod(f"ds{i}", [a, y0, -a*s], [a, y1, a*s], .11, Y, mirror="x"),
                 rod(f"hf{i}", [-a, y1, a], [a, y1, a], .1, Y, mirror="z"), rod(f"hs{i}", [a, y1, -a], [a, y1, a], .1, Y, mirror="x")]
    top = [cyl("slew", [0, 17.85, 0], 1.15, .5, K, round=.05)]
    steel = [box("deck", [0, 18.3, 0], [2.2, .5, 2.0], Y, round=.06),
             rod("apex", [.7, 18.4, .6], [0, 24, 0], .16, Y, mirror="xz"),
             rod("apex_h1", [-.45, 20.4, .39], [.45, 20.4, .39], .1, Y, mirror="z"), rod("apex_h2", [-.23, 22.2, .2], [.23, 22.2, .2], .1, Y, mirror="z"),
             rod("apex_d", [-.7, 18.5, .6], [.45, 20.4, .39], .1, Y, mirror="z"), rod("apex_d2", [.45, 20.4, .39], [-.23, 22.2, .2], .1, Y, mirror="z"),
             cyl("head", [0, 24, 0], .3, .5, Y, axis="z", round=.05)]
    # jib: two bottom chords and one top chord, zigzags
    z0, y0, y1, x0, x1 = .65, 19.0, 20.3, .9, 20.0
    steel += [rod("jib_low", [.5, y0, z0], [x1, y0, z0], r, Y, mirror="z"), rod("jib_top", [1.6, y1, 0], [x1-.9, y1, 0], r, Y),
              rod("jib_end", [x1, y0, -z0], [x1, y0, z0], r, Y), rod("nose", [x1, y0, z0], [x1-.9, y1, 0], r, Y, mirror="z")]
    n = 12; p = (x1-.9-1.6)/n
    for i in range(n+1):
        x = 1.6+i*p
        steel.append(rod(f"v{i}", [x, y1, 0], [x-p/2, y0, z0], .1, Y, mirror="z"))
        if i < n: steel.append(rod(f"w{i}", [x, y1, 0], [x+p/2, y0, z0], .1, Y, mirror="z"))
        steel.append(rod(f"c{i}", [x-p/2, y0, -z0], [x-p/2, y0, z0], .09, Y))
    steel += [box("counter_jib", [-4.2, 19.0, 0], [8.0, .28, 1.7], Y, round=.05),
              rod("rail", [-8.1, 19.9, .8], [-1.2, 19.9, .8], .09, Y, mirror="z"),
              rod("stanchion", [-8.1, 19.0, .8], [-8.1, 19.9, .8], .09, Y, mirror="z", repeat=lin(5, 1, 1, 1.7, 0, 0))]
    cables = [rod("stay_long", [0, 24, 0], [14.0, y1, 0], .11, K), rod("stay_short", [0, 24, 0], [7.0, y1, 0], .11, K),
              rod("stay_back", [0, 24, 0], [-7.6, 19.1, .65], .11, K, mirror="z")]
    weights = [box("block", [-7.4, 18.2, 0], [1.1, 1.5, 1.5], "#a9a79f", round=.06), box("slot", [-7.4, 18.2, 0], [.14, 2, 1.7], "#a9a79f", mode="sub", repeat=None)]
    weights = weights[:1] + [box("groove", [-7.4, 18.2, .75], [.12, 1.6, .16], "#a9a79f", mode="sub")]
    motor = [box("winch", [-6.0, 19.55, 0], [1.8, .9, 1.3], G, round=.12), box("winch_cab", [-7.5, 19.5, 0], [1.0, .8, 1.2], G, round=.06)]
    cab = [box("cab", [1.35, 17.15, .95], [1.5, 1.8, 1.4], WH, round=.18), box("glass_cut_f", [1.6, 17.3, 1.66], [.85, 1.15, .2], WH, mode="sub"),
           box("glass_cut_s", [2.12, 17.3, .95], [.2, 1.15, 1.05], WH, mode="sub"), box("cab_floor", [1.0, 16.2, .8], [1.9, .2, 1.3], Y),
           rod("cab_hang", [.7, 17.9, .7], [1.2, 17.9, 1.0], .2, Y)]
    glass = [box("front", [1.6, 17.3, 1.55], [.87, 1.17, .08], GLASS), box("side", [2.01, 17.3, .95], [.08, 1.17, 1.07], GLASS)]
    hx = 13.5
    trolley = [box("trolley", [hx, y0-.3, 0], [1.1, .4, 1.6], K, round=.08)]
    hook = [rod("rope", [hx, 18.6, .25], [hx, 9.6, .25], .11, K, mirror="z"), box("block", [hx, 9.3, 0], [.75, .9, .8], Y, round=.25),
            rod("shank", [hx, 8.9, 0], [hx, 8.2, 0], .15, K), bent("hook", [(hx, 8.3, 0), (hx+.35, 7.9, 0), (hx+.3, 7.4, 0), (hx-.1, 7.25, 0), (hx-.4, 7.55, 0)], .15, K, f=.25)]
    return "Tower crane: braced foot, lattice mast, slewing head with cab, long lattice jib, counterweight, stay cables, trolley and hook", [
        layer("Steel_base", "steel", base, hollow=True, finish="painted"), layer("Steel_mast", "steel", mast+top[:1], hollow=True, finish="painted"),
        layer("Steel_jib", "steel", steel, hollow=True, finish="painted"), layer("Steel_cable", "steel", cables+trolley+motor, hollow=True),
        layer("Concrete", "concrete", weights), layer("Enamel_cab", "enamel", cab, hollow=True), layer("Glass", "clear_glass", glass),
        layer("Steel_hook", "steel", hook, hollow=True)], {
        "parts": {"jib": part(["Steel_jib", "Steel_cable", "Concrete", "Enamel_cab", "Glass", "Steel_hook"], "hinge", [0, 18, 0], [0, 1, 0]), "hook": part(["Steel_hook"], "slide", [hx, 9.3, 0], [0, 1, 0], on="jib")}}


@piece("dump_truck")
def dump_truck():
    # three-axle tipper 8.3 m long, 2.55 m wide, 3.3 m high; cab to +z
    R, BED_IN, CH = .56, "#8a6a4a", "#3c3e42"
    w_layers, parts = wheels([(1.05, 2.75), (-1.05, 2.75), (1.03, -1.55), (-1.03, -1.55), (1.03, -2.95), (-1.03, -2.95)], R, .42, "#8f897c")
    frame = [box("rail", [.45, .95, -.2], [.16, .3, 7.6], CH, mirror="x"), box("cross", [0, .95, -.5], [.9, .2, .25], CH, repeat=lin(1, 1, 3, 0, 0, -1.5)),
             rod("axle", [-1.0, R, 2.75], [1.0, R, 2.75], .09, CH), rod("axle2", [-1.0, R, -1.55], [1.0, R, -1.55], .11, CH), rod("axle3", [-1.0, R, -2.95], [1.0, R, -2.95], .11, CH),
             box("spring", [.45, .7, -2.25], [.18, .25, 1.9], CH, mirror="x"), box("spring_f", [.45, .7, 2.75], [.18, .25, .8], CH, mirror="x"),
             box("step", [1.12, .62, 2.0], [.3, .07, .55], CH, mirror="x"), box("step_hang", [1.05, .85, 2.0], [.08, .5, .4], CH, mirror="x"),
             box("bumper", [0, .9, 3.98], [2.52, .52, .34], CH, round=.09),
             box("slot", [0, .85, 4.15], [1.0, .16, .1], CH, mode="sub"),
             grp("fender", [cyl("o", [1.02, R, 2.75], .74, .5, CH, axis="x"), cyl("i", [1.02, R, 2.75], .63, 1, CH, axis="x", mode="sub"), box("cut", [1.02, .2, 2.75], [1, .9, 2], CH, mode="sub")], mirror="x"),
             box("mudflap", [1.03, .75, -3.66], [.42, .65, .06], CH, mirror="x"), box("tail", [0, 1.0, -3.98], [2.3, .24, .12], CH, round=.03),
             box("cab_mount", [0, 1.12, 2.8], [1.6, .2, 1.4], CH)]
    tank = [cyl("tank", [.98, .86, .5], .33, 1.0, "#a7abae", axis="z", round=.05), box("strap", [.98, .86, .2], [.69, .69, .06], "#7a7e82", round=.3, repeat=lin(1, 1, 2, 0, 0, .6)),
            box("tank_hang", [.62, .95, .5], [.3, .15, .8], "#7a7e82"), box("battery", [-.95, .85, .5], [.55, .55, .9], "#7a7e82", round=.08)]
    body = prism("cab", [(1.95, 1.15), (3.95, 1.15), (3.95, 2.1), (3.72, 3.05), (1.95, 3.05)], -1.23, 1.23, YEL, soft=.1)
    cab = [body,
           box("windscreen_cut", [0, 2.56, 3.9], [2.14, .78, .26], YEL, mode="sub", rotate=[-13.5, 0, 0]),
           box("door_win", [1.23, 2.52, 3.05], [.16, .72, .9], YEL, mode="sub", mirror="x"),
           box("rear_win", [1.23, 2.52, 2.25], [.16, .72, .34], YEL, mode="sub", mirror="x"),
           grp("door_gap", [box("l", [1.23, 1.85, z], [.05, 1.9, .025], YEL) for z in (2.5, 3.6)], mode="sub", mirror="x"),
           box("grille_recess", [0, 1.63, 3.96], [1.8, .6, .1], YEL, mode="sub"),
           box("roof_rib", [.4, 3.06, 2.7], [.18, .06, 1.2], YEL, round=.025, mirror="x")]
    trim = [box("grille_back", [0, 1.63, 3.89], [1.82, .62, .05], CH), box("slat", [0, 1.46, 3.93], [1.72, .07, .05], CH, repeat=lin(1, 3, 1, 0, .17, 0)),
            box("visor", [0, 3.0, 3.76], [2.3, .12, .3], CH, round=.04),
            box("handle", [1.25, 2.0, 2.7], [.05, .08, .24], CH, mirror="x"),
            rod("mirror_arm", [1.2, 2.3, 3.72], [1.45, 2.4, 3.88], .045, CH, mirror="x"), box("mirror", [1.47, 2.45, 3.9], [.14, .55, .24], CH, round=.05, mirror="x"),
            box("lamp_box", [.9, 1.0, 4.14], [.42, .24, .06], CH, mirror="x")]
    lamps = [box("lamp", [.9, 1.0, 4.18], [.32, .15, .05], "#eef0e8", round=.03, mirror="x")]
    glass = [box("screen", [0, 2.56, 3.81], [2.18, .82, .05], GLASS, rotate=[-13.5, 0, 0]), box("pane", [1.14, 2.52, 3.05], [.05, .74, .92], GLASS, mirror="x"),
             box("pane_r", [1.14, 2.52, 2.25], [.05, .74, .36], GLASS, mirror="x")]
    zb0, zb1 = -4.15, 1.72
    bed = [prism("tub", [(zb0+.45, 1.3), (zb1, 1.3), (zb1, 2.95), (zb0, 2.75), (zb0, 1.75)], -1.28, 1.28, YEL, soft=.03),
           prism("hollow", [(zb0+.55, 1.42), (zb1-.12, 1.42), (zb1-.12, 3.6), (zb0+.09, 3.6), (zb0+.09, 1.82)], -1.17, 1.17, BED_IN, mode="sub"),
           box("rib", [1.29, 2.05, -3.15], [.08, 1.15, .14], YEL, round=.025, repeat=lin(1, 1, 5, 0, 0, 1.1), mirror="x"),
           beam("top_rim", (1.24, 2.73, zb0), (1.24, 2.93, zb1), .15, .14, YEL, .03, mirror="x"),
           box("bottom_rim", [1.25, 1.37, -.98], [.12, .14, 5.3], YEL_D, round=.02, mirror="x"),
           box("shield", [0, 3.24, 1.92], [2.5, .1, .85], YEL, round=.025),
           prism("shield_web", [(1.55, 2.85), (1.75, 2.85), (2.32, 3.22), (1.55, 3.22)], 1.13, 1.25, YEL, mirror="x"),
           box("shield_front", [0, 3.03, 1.66], [2.4, .4, .12], YEL)]
    hinge = [box("pivot", [.45, 1.2, -3.4], [.18, .3, .3], CH, mirror="x"), rod("ram", [0, 1.0, .9], [0, 1.4, .7], .13, "#a7abae")]
    parts["bed"] = part(["Steel_bed"], "hinge", [0, 1.3, -3.6], [1, 0, 0])
    return "Three-axle dump truck: cab-over front with glazed windows, grille and bumper, empty ribbed tipping bed with a cab shield", [
        layer("Steel_frame", "steel", frame+hinge, hollow=True, finish="painted"), layer("Steel_tank", "aluminium", tank, hollow=True),
        layer("Steel_cab", "steel", cab, hollow=True, finish="painted"), layer("Steel_bed", "steel", bed, hollow=True, finish="painted"),
        layer("Plastic_trim", "plastic", trim, hollow=True), layer("Glass_lamp", "clear_glass", lamps), layer("Glass", "clear_glass", glass)] + w_layers, {"parts": parts}


@piece("front_loader")
def front_loader():
    # wheel loader 8 m long with bucket, 2.9 m wide, 3.55 m high
    R, CH, RIM, BK = .85, "#43454a", "#d9a02a", "#9a7440"
    w_layers, parts = wheels([(1.05, 1.15), (-1.05, 1.15), (1.05, -2.1), (-1.05, -2.1)], R, .62, RIM, lugs=16)
    chassis = [box("rear_frame", [0, .95, -1.7], [1.3, .6, 2.9], CH, round=.06), box("front_frame", [0, .95, .85], [1.1, .6, 1.7], YEL, round=.08),
               rod("axle", [-1.0, R, 1.15], [1.0, R, 1.15], .2, CH), rod("axle2", [-1.0, R, -2.1], [1.0, R, -2.1], .2, CH), cyl("joint", [0, .95, -.1], .3, .8, CH),
               box("tower", [.45, 1.6, .5], [.22, 1.3, .7], YEL, round=.07, mirror="x"), box("tower_x", [0, 1.45, .35], [.9, .4, .35], YEL, round=.05)]
    hood = [prism("hood", [(-3.55, 1.2), (-1.55, 1.2), (-1.55, 2.45), (-3.0, 2.45), (-3.55, 2.05)], -.82, .82, YEL, soft=.14),
            box("weight", [0, 1.15, -3.55], [1.9, .8, .5], YEL, round=.18), box("deck", [0, 1.55, -.95], [1.9, .25, 1.5], YEL, round=.05),
            grp("fender", [cyl("o", [1.05, R, -2.1], 1.08, .68, YEL, axis="x"), cyl("i", [1.05, R, -2.1], .96, 1, YEL, axis="x", mode="sub"), box("cut", [1.05, .7, -2.1], [1, 1.8, 3], YEL, mode="sub")], mirror="x")]
    louvre = [box("louvre", [.83, 1.95, -2.9], [.05, .7, .07], CH, repeat=lin(1, 1, 5, 0, 0, .17), mirror="x"), box("rad", [0, 1.85, -3.56], [1.2, .7, .05], CH),
              cyl("exhaust", [.5, 2.85, -2.0], .11, 1.0, CH), cyl("exhaust_tip", [.5, 3.36, -2.06], .11, .2, CH, rotate=[-35, 0, 0]),
              box("ladder_rail", [1.02, 1.05, -.62], [.07, 1.05, .07], CH), box("ladder_rail2", [1.02, 1.05, -1.12], [.07, 1.05, .07], CH),
              box("rung", [1.02, .58, -.87], [.14, .07, .55], CH, repeat=lin(1, 3, 1, 0, .38, 0)), box("ladder_hang", [.85, 1.45, -.87], [.4, .08, .6], CH)]
    cabf = [box("cab_floor", [0, 1.75, -.85], [1.6, .2, 1.45], CH, round=.04),
            prism("frame", [(-1.57, 1.8), (-.15, 1.8), (-.28, 3.38), (-1.5, 3.38)], -.76, .76, CH, soft=.05),
            prism("win_side", [(-1.45, 1.98), (-.3, 1.98), (-.39, 3.24), (-1.39, 3.24)], -1, 1, CH, mode="sub"),
            box("win_front", [0, 2.62, -.2], [1.34, 1.26, .7], CH, mode="sub"), box("win_back", [0, 2.7, -1.55], [1.34, 1.05, .5], CH, mode="sub"),
            box("b_post", [.73, 2.6, -1.0], [.08, 1.5, .09], CH, mirror="x"),
            box("seat", [0, 2.15, -1.05], [.5, .12, .5], CH, round=.05), box("seat_back", [0, 2.45, -1.28], [.5, .6, .12], CH, round=.05), box("seat_post", [0, 1.95, -1.05], [.2, .35, .2], CH),
            rod("column", [0, 1.85, -.4], [0, 2.4, -.58], .05, CH), torus("wheel", [0, 2.42, -.6], .2, .03, CH),
            rod("mirror_arm", [.72, 2.9, -.28], [1.08, 2.95, -.1], .035, CH, mirror="x"), box("mirror", [1.1, 2.9, -.08], [.12, .45, .18], CH, round=.04, mirror="x")]
    glass = [box("front", [0, 2.62, -.23], [1.36, 1.28, .035], GLASS, rotate=[-4.5, 0, 0]), box("back", [0, 2.7, -1.52], [1.36, 1.07, .035], GLASS, rotate=[2.5, 0, 0]),
             prism("side", [(-1.46, 1.97), (-.29, 1.97), (-.38, 3.25), (-1.4, 3.25)], .69, .72, GLASS, mirror="x")]
    roof = [box("roof", [0, 3.45, -.9], [1.75, .2, 1.6], YEL, round=.08)]
    boom = [beam("arm_a", (.48, 2.0, .45), (.48, 1.62, 1.85), .2, .42, YEL, .08, mirror="x"), beam("arm_b", (.48, 1.62, 1.85), (.48, .62, 2.85), .2, .34, YEL, .08, mirror="x"),
            cyl("elbow", [.48, 1.62, 1.85], .22, .24, YEL, axis="x", mirror="x", round=.05), rod("cross", [-.48, 1.55, 1.9], [.48, 1.55, 1.9], .13, YEL),
            beam("lift_ram", (.3, 1.05, .75), (.3, 1.6, 1.7), .15, .15, "#b7bbbf", .06, mirror="x"),
            beam("tilt_ram", (0, 2.2, .6), (0, 1.75, 1.75), .17, .17, "#b7bbbf", .07), beam("tilt_link", (0, 1.8, 1.7), (0, 1.0, 2.72), .14, .16, YEL, .05),
            box("tilt_pin", [0, 1.6, 1.82], [.9, .12, .12], YEL_D)]
    outline = [(2.62, .12), (3.05, 0), (4.1, 0), (4.1, .1), (3.45, .98), (3.1, 1.22), (2.62, 1.22)]
    bucket = [prism("bucket", outline, -1.45, 1.45, BK, soft=.04),
              prism("scoop", [(2.74, .2), (3.1, .1), (4.6, .1), (4.6, 1.6), (3.14, 1.1), (2.74, 1.1)], -1.37, 1.37, "#80603a", soft=.12, mode="sub"),
              prism("tooth", [(4.02, 0), (4.34, 0), (4.34, .03), (4.02, .11)], -.07, .07, "#77787a", repeat=lin(7, 1, 1, .45, 0, 0))]
    bucket[2] = grp("teeth", [prism(f"tooth{i}", [(4.02, 0), (4.34, 0), (4.34, .035), (4.02, .11)], -1.35+i*.45-.07, -1.35+i*.45+.07, "#8a7a62") for i in range(7)])
    parts["boom"] = part(["Steel_boom"], "hinge", [0, 2.0, .45], [1, 0, 0])
    parts["bucket"] = part(["Steel_bucket"], "hinge", [0, .62, 2.85], [1, 0, 0], on="boom")
    return "Wheel loader: four lugged tyres, engine hood and counterweight, glazed cab with yellow roof, lift arms and a wide empty toothed bucket", [
        layer("Steel_frame", "steel", chassis, hollow=True, finish="painted"), layer("Steel_body", "steel", hood+roof, hollow=True, finish="painted"),
        layer("Steel_dark", "steel", louvre+cabf, hollow=True, finish="painted"), layer("Glass", "clear_glass", glass),
        layer("Steel_boom", "steel", boom, hollow=True, finish="painted"), layer("Steel_bucket", "steel", bucket, hollow=True)] + w_layers, {"parts": parts, "aka": []} if False else {"parts": parts}


@piece("bobcat_loader")
def bobcat_loader():
    # skid steer 3.4 m long with bucket, 1.85 m wide, 2.1 m high; white with dark cab
    R, W_, CH, RIM, BK = .43, "#e9e9e4", "#46484c", "#d9762c", "#55575a"
    w_layers, parts = wheels([(.73, .36), (-.73, .36), (.73, -.62), (-.73, -.62)], R, .32, RIM, lugs=14)
    chassis = [box("tub", [0, .6, -.2], [1.1, .65, 2.0], W_, round=.07), box("skirt", [0, .34, -.15], [1.0, .2, 1.8], CH),
               rod("axle", [-.7, R, .36], [.7, R, .36], .08, CH), rod("axle2", [-.7, R, -.62], [.7, R, -.62], .08, CH),
               prism("engine", [(-1.45, .5), (-.75, .5), (-.75, 1.4), (-1.0, 1.4), (-1.45, 1.15)], -.55, .55, W_, soft=.09),
               prism("tower", [(-1.48, .75), (-1.05, .75), (-.92, 1.82), (-1.02, 1.92), (-1.34, 1.92), (-1.48, 1.75)], .54, .76, W_, soft=.06, mirror="x")]
    arms = [beam("arm_a", (.68, 1.8, -1.15), (.68, 1.35, .25), .13, .22, W_, .05, mirror="x"),
            beam("arm_b", (.68, 1.35, .25), (.68, .42, 1.05), .13, .2, W_, .05, mirror="x"),
            cyl("elbow", [.68, 1.35, .25], .12, .14, W_, axis="x", mirror="x", round=.03), cyl("pin", [.68, 1.8, -1.15], .08, .24, CH, axis="x", mirror="x"),
            rod("cross", [-.68, .62, .9], [.68, .62, .9], .06, W_)]
    rams = [rod("ram", [.66, .85, -.95], [.68, 1.5, -.35], .05, "#b7bbbf", mirror="x")]
    dark = [prism("cab", [(-.8, .88), (.5, .88), (.3, 2.02), (-.74, 2.02)], -.55, .55, CH, soft=.05),
            prism("win_side", [(-.68, 1.05), (.34, 1.05), (.2, 1.88), (-.64, 1.88)], -1, 1, CH, mode="sub"),
            box("win_front", [0, 1.46, .42], [.92, .92, .7], CH, mode="sub"), box("win_back", [0, 1.55, -.77], [.9, .65, .3], CH, mode="sub"),
            box("roof", [0, 2.06, -.22], [1.16, .12, 1.12], CH, round=.04),
            box("seat", [0, 1.1, -.38], [.42, .1, .4], CH, round=.04), box("seat_back", [0, 1.4, -.58], [.42, .55, .1], CH, round=.04), box("seat_post", [0, .98, -.4], [.2, .25, .2], CH),
            box("lever", [.25, 1.15, -.1], [.04, .5, .04], CH, mirror="x"),
            box("mesh_v", [.53, 1.47, -.45], [.025, .9, .025], CH, repeat=lin(1, 1, 5, 0, 0, .17), mirror="x"),
            box("mesh_h", [.53, 1.25, -.21], [.025, .025, 1.02], CH, repeat=lin(1, 3, 1, 0, .22, 0), mirror="x"),
            beam("door_bar", (0, 1.0, .49), (0, 1.95, .32), .03, .03, CH, .005),
            box("door_rail", [0, 1.22, .45], [1.0, .035, .035], CH),
            box("grille", [0, .98, -1.46], [.8, .48, .05], CH), box("lamp_case", [.42, 1.99, .34], [.2, .14, .12], CH, round=.03, mirror="x")]
    red = [box("tail", [.66, 1.25, -1.48], [.13, .32, .05], "#c84a32", round=.02, mirror="x"), box("flash", [.765, 1.25, -1.2], [.03, .42, .1], "#c84a32", mirror="x")]
    lamps = [box("lamp", [.42, 1.99, .41], [.13, .08, .04], "#eef0e8", mirror="x")]
    glass = [box("back", [0, 1.55, -.73], [.94, .68, .025], GLASS)]
    outline = [(1.0, .09), (1.28, 0), (1.95, 0), (1.95, .06), (1.45, .5), (1.22, .62), (1.0, .62)]
    bucket = [prism("bucket", outline, -.93, .93, BK, soft=.02),
              prism("scoop", [(1.07, .13), (1.3, .06), (2.4, .06), (2.4, 1.0), (1.27, .55), (1.07, .55)], -.87, .87, "#46474a", soft=.07, mode="sub")]
    parts["arms"] = part(["Steel_arm"], "hinge", [0, 1.8, -1.15], [1, 0, 0])
    parts["bucket"] = part(["Steel_bucket"], "hinge", [0, .42, 1.05], [1, 0, 0], on="arms")
    return "Skid steer loader: small white body on four fat tyres, caged dark cab, side lift arms from the rear towers and an empty bucket", [
        layer("Steel_body", "steel", chassis, hollow=True, finish="painted"), layer("Steel_arm", "steel", arms+rams, hollow=True, finish="painted"),
        layer("Steel_cab", "steel", dark, hollow=True, finish="painted"), layer("Plastic_red", "plastic", red), layer("Glass_lamp", "clear_glass", lamps),
        layer("Glass", "clear_glass", glass), layer("Steel_bucket", "steel", bucket, hollow=True)] + w_layers, {"parts": parts}


@piece("steel_beam")
def steel_beam():
    # I beam 3 m long, 32 cm high, 17 cm flanges; runs along z, the cross section faces front
    C, C2 = "#857068", "#72564a"
    flanges = [box("flange", [0, y, 0], [.17, .038, 3.0], C, round=.005) for y in (.019, .301)]
    web = [box("web", [0, .16, 0], [.032, .252, 3.0], C2),
           box("fillet", [.018, .04, 0], [.022, .022, 3.0], C2, rotate=[0, 0, 45], mirror="x"), box("fillet_t", [.018, .28, 0], [.022, .022, 3.0], C2, rotate=[0, 0, 45], mirror="x")]
    return "Steel girder of I section, rusty mill finish", [layer("Steel", "steel", flanges, rough=.6), layer("Steel_web", "steel", web, rough=.7)]


@piece("rebar_bundle")
def rebar_bundle():
    # 19 ribbed bars 2 m long, 36 mm thick, hex packed, two wire ties; bars run along z
    C, C2, T = "#6f7278", "#85888e", "#7a523a"
    r, d = .022, .043
    bars, ribs = [], []
    k = 0
    rows = [3, 4, 5, 4, 3]
    for j, n in enumerate(rows):
        y = r+.004 + j*d*.87
        for i in range(n):
            x = (i-(n-1)/2)*d; off = ((k*7) % 5-2)*.016; k += 1
            col = C if k % 3 else C2
            bars.append(rod(f"bar{k}", [x, y, -.95+off], [x, y, .95+off], r*.9, col))
            ribs.append(cyl(f"rib{k}", [x, y, off], r*1.06, .016, col, axis="z", repeat=lin(1, 1, 24, 0, 0, .075)))
            ribs[-1] = grp(f"ribs{k}", [cyl("rib", [x, y, off-.8625], r*1.08, .018, col, axis="z")], repeat=lin(1, 1, 24, 0, 0, .075))
    cy = r+.004+2*d*.87
    ties = [torus(f"tie{i}", [0, cy, z], .108, .011, T, axis="z") for i, z in enumerate((-.52, .52))]
    ties += [box("twist", [.0, cy+.113, z], [.022, .045, .022], T, rotate=[0, 0, 30]) for z in (-.52, .52)]
    return "Bundle of ribbed reinforcing bars bound with two rusty wire ties", [layer("Steel", "steel", bars+ribs), layer("Iron", "iron", ties)]


@piece("concrete_block")
def concrete_block():
    # 39 x 19 x 19 cm, two cores open top to bottom, grooved ends
    C = "#adaca6"
    s = [box("block", [0, .095, 0], [.39, .19, .19], C, round=.004), box("core", [.0915, .095, 0], [.138, .4, .122], C, mode="sub", round=.012, mirror="x"),
         box("end_groove", [.195, .095, 0], [.03, .4, .045], C, mode="sub", round=.004, mirror="x")]
    return "Hollow cinder block with two square cores and grooved ends", [layer("Concrete", "concrete", s, hollow=False)]


def pallet_shapes(w, d, c, c2):
    """w across x (deck boards run along z), d along z; 14.4 cm high."""
    n = 7; bw = w/8.6; step = (w-bw)/(n-1)
    top = [box("board", [-w/2+bw/2, .133, 0], [bw, .022, d], c, round=.003, repeat=lin(n, 1, 1, step, 0, 0))]
    cross = [box("stringer", [0, .111, -d/2+.05], [w, .024, .1], c2, round=.003, repeat=lin(1, 1, 3, 0, 0, d/2-.05))]
    blocks = [box("blk", [x, .061, z], [.14, .078, .1], c2, round=.004) for x in (-w/2+.07, 0, w/2-.07) for z in (-d/2+.05, 0, d/2-.05)]
    bottom = [box("foot", [x, .012, 0], [.14, .024, d], c, round=.003) for x in (-w/2+.07, 0, w/2-.07)]
    return top+cross+blocks+bottom


@piece("pallet")
def pallet():
    # 0.8 x 1.2 x 0.144 m: seven deck boards, three cross boards, nine blocks, three runners
    return "Wooden pallet", [layer("Wood", "lumber", pallet_shapes(.9, 1.2, "#cbaa76", "#b7935f"))]


@piece("stack_of_bricks")
def stack_of_bricks():
    # bricks 22 x 11 x 7 cm, ten courses of 5 x 10 turned crosswise each course, on a pallet
    A, B = "#c0704d", "#ad5f42"
    wood = pallet_shapes(1.18, 1.16, "#c6a270", "#b08c5a")
    odd, even = [], []
    y0 = .144
    for k in range(10):
        y = y0+.035+k*.0695
        if k % 2:
            even.append(box(f"c{k}", [-.443, y, -.496], [.214, .07, .103], B, round=.006, repeat=lin(5, 1, 10, .2215, 0, .11)))
        else:
            odd.append(box(f"c{k}", [-.496, y, -.443], [.103, .07, .214], A, round=.006, repeat=lin(10, 1, 5, .11, 0, .2215)))
    core = [box("core", [0, y0+.34, 0], [1.06, .68, 1.06], "#9a5238")]
    top = [box("loose", [-.2, y0+.73, .1], [.214, .07, .103], A, round=.006, rotate=[0, 12, 0]), box("loose2", [.25, y0+.73, -.2], [.103, .07, .214], A, round=.006, rotate=[0, -8, 0])]
    return "Cube of red bricks stacked in crossed courses on a wooden pallet", [layer("Brick", "brick", odd+core+top), layer("Brick_shade", "brick", even), layer("Wood", "lumber", wood)]


@piece("stack_of_lumber")
def stack_of_lumber():
    # 5 x 4 squared timbers 10 x 10 cm, 2.4 m long, two steel bands, on two bearers
    A, B, D = "#d9b77e", "#cba66c", "#a98755"
    one, two = [], []
    for j in range(4):
        for i in range(5):
            x, y = (i-2)*.11, .08+.05+j*.101
            off = (((i*3+j*5) % 7)-3)*.012
            (one if (i+j) % 2 else two).append(box(f"t{i}_{j}", [x, y, off], [.105, .101, 2.4], A if (i+j) % 2 else B, round=.007))
    rings = [box("heart", [(i-2)*.11, .13+j*.101, 0], [.035, .035, 2.56], D, round=.012, mode="sub") for i in range(0) for j in range(0)]
    band = [grp("band", [box("o", [0, .2815, z], [.565, .416, .05], "#8e9397", round=.006), box("i", [0, .2815, z], [.545, .398, .2], "#8e9397", mode="sub")]) for z in (-.8, .8)]
    bearers = [box("bearer", [0, .042, z], [.62, .084, .1], D, round=.006) for z in (-.85, .85)]
    return "Stack of squared timber bound with two steel straps, on two bearers", [layer("Wood", "lumber", one+rings), layer("Wood_shade", "lumber", two+bearers), layer("Steel", "steel", band)]


@piece("roof_tiles_stack")
def roof_tiles_stack():
    # ten nested clay pantiles, each 36 x 42 cm with two crests
    A, B = "#c4774f", "#ad6240"
    a, s, t = .06, .032, .031
    R = (a*a+s*s)/(2*s)
    def tile(k, c):
        y = k*.03 + s + t/2 + .0; z = ((k*5) % 7-3)*.005; L = .42
        kids = []
        for i, up_ in enumerate((1, -1, 1)):
            x = (i-1)*2*a; yc = y - up_*(R-s)
            kids.append(grp(f"arc{i}", [cyl("o", [x, yc, z], R+t/2, L, c, axis="z"), cyl("i", [x, yc, z], R-t/2, L+.1, c, axis="z", mode="sub"),
                                        box("clip", [x, y+up_*.06, z], [2*a*(R+t/2*up_*0)/R, .12, L+.1], c, mode="intersect")]))
        kids.append(box("lip", [.19, y-.001, z], [.03, t, L], c, round=.006))
        return grp(f"tile{k}", kids)
    one = [tile(k, A) for k in range(0, 10, 2)]
    two = [tile(k, B) for k in range(1, 10, 2)]
    return "Stack of nested wavy clay roof tiles", [layer("Terracotta", "terracotta", one), layer("Terracotta_shade", "terracotta", two)]


@piece("shipping_container")
def shipping_container():
    # 20 foot box: 2.44 wide, 2.59 high, 6.06 long; doors face front (+z)
    A, F, BAR = "#58708a", "#47596e", "#9aa0a6"
    X, H, Z = 1.22, 2.59, 3.03
    walls = [box("body", [0, H/2+.02, 0], [2.38, H-.14, 5.96], A), box("room", [0, H/2+.02, 0], [2.26, H-.28, 5.86], A, mode="sub"),
             box("flute", [1.2, H/2+.02, -2.68], [.08, H-.36, .14], A, mode="sub", repeat=lin(1, 1, 20, 0, 0, .282), mirror="x"),
             box("end_flute", [-.82, H/2+.02, -2.99], [.16, H-.36, .08], A, mode="sub", repeat=lin(6, 1, 1, .328, 0, 0)),
             box("roof_rib", [0, H-.055, -2.6], [2.16, .035, .2], A, round=.01, repeat=lin(1, 1, 13, 0, 0, .433))]
    frame = [box("post", [X-.07, H/2, Z-.07], [.14, H, .14], F, mirror="xz", round=.01), box("sill", [X-.05, .11, 0], [.1, .19, 5.9], F, mirror="x"),
             box("top_rail", [X-.05, H-.08, 0], [.1, .12, 5.9], F, mirror="x"), box("end_sill", [0, .11, Z-.06], [2.3, .2, .11], F, mirror="z"),
             box("header", [0, H-.1, Z-.06], [2.3, .16, .11], F, mirror="z"),
             grp("casting", [box("c", [X-.08, y, Z-.09], [.17, .12, .19], F, round=.008) for y in (.06, H-.06)] , mirror="xz"),
             grp("holes", [box("h", [X, y, Z-.08], [.06, .05, .09], F) for y in (.06, H-.06)] + [box("h2", [X-.08, y, Z], [.07, .05, .06], F) for y in (.06, H-.06)], mode="sub", mirror="xz"),
             box("pocket", [X, .09, .8], [.3, .1, .36], F, mode="sub", mirror="xz")]
    def door(s):
        x = s*.548
        leaf = [box("leaf", [x, H/2+.01, Z-.05], [1.082, H-.36, .045], A, round=.005),
                box("press", [x, .66, Z-.02], [.9, .34, .04], A, mode="sub", round=.012, repeat=lin(1, 4, 1, 0, .46, 0))]
        bars = [rod("bar", [x+d, .14, Z+.0], [x+d, H-.14, Z+.0], .022, BAR) for d in (-.27, .2)]
        bars += [box("keeper", [x+d, y, Z-.012], [.1, .07, .06], BAR) for d in (-.27, .2) for y in (.3, 1.2, H-.3)]
        bars += [box("lever", [x+d+s*-.13, 1.05, Z+.02], [.28, .045, .03], BAR, round=.008) for d in (-.27, .2)]
        bars += [box("hinge", [s*1.085, y, Z-.02], [.07, .14, .05], BAR) for y in (.4, 1.0, 1.6, 2.2)]
        return leaf, bars
    layers = [layer("Steel", "steel", walls, hollow=True, finish="painted"), layer("Steel_frame", "steel", frame, hollow=True, finish="painted")]
    parts = {}
    for name, s in (("door_right", 1), ("door_left", -1)):
        leaf, bars = door(s)
        a, b = f"Steel_{name}", f"Steel_{name}_bars"
        layers += [layer(a, "steel", leaf, hollow=True, finish="painted"), layer(b, "steel", bars, hollow=True)]
        parts[name] = part([a, b], "hinge", [s*1.09, 1.3, Z-.03], [0, 1, 0])
    return "Twenty foot shipping container: corrugated walls, corner castings, two end doors with locking bars", layers, {"parts": parts}


run(__file__)
