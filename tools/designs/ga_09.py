"""Quality redo, batch ga_09: airboat, station_wagon, cable_car, bobsled, police_station, bookstore, swimming_pool, dumpster, parachute, snowboard.
python tools/designs/ga_09.py <type> [...]  writes candidates/c02.json (as the reference) and c03.json."""
import json, math, sys
from ga_01 import ROOT, S, box, cyl, ball, lathe, grp, lin, rad, L, rod, spl, ext, lz, write
from ga_05 import smooth, chain
from ga_07 import tags, ringx

V = "vehicles/props/vehicles/"
def tube(n, pts, r, c, **k):
    """Straight tube run with rounded joints."""
    return grp(n, [rod(f"t{i}", a, b, r, c) for i, (a, b) in enumerate(zip(pts, pts[1:]))], **k)
def hoop(n, at, R, r, c, axis="z", depth=None, **k):
    """Thin ring: a disc with its middle cut out."""
    return grp(n, [cyl("o", [0, 0, 0], R+r, depth or 2*r, c, axis=axis, round=.2), cyl("i", [0, 0, 0], R-r, 1 if axis else .2, c, axis=axis, mode="sub")], at=at, **k)


# ================================================================= airboat
def airboat(v):
    D = V+"airboat"
    AL, AL2, CR, LOW, DK = "#b9bcbd", "#d3d6d6", "#cdbb8e", "#5d646d", "#43474e"
    SEAT, SEAT2, RUST, BLK, WD, WD2 = "#565d67", "#737b86", "#8d4a2c", "#24262a", "#8d8b86", "#c9a15c"
    if v == 3: LOW, CR, SEAT, SEAT2, RUST = "#3d6b4b", "#e8dcb4", "#8c3a32", "#a9544a", "#5c6066"
    zs, zb = -2.38, 2.39
    W = 1.08
    side = [(zs, .06), (zs+.25, 0), (1.35, 0), (2.02, .13), (zb, .36), (zb, .50), (zs, .50)]
    plan = [(-W, zs), (W, zs), (W, 1.55), (W-.07, 2.05), (W-.24, zb), (-W+.24, zb), (-W+.07, 2.05), (-W, 1.55)]
    if v == 3: plan = [(-W, zs), (W, zs), (W, 1.2), (.82, 1.95), (.42, zb), (-.42, zb), (-.82, 1.95), (-W, 1.2)]
    def shell(n, g, c, y0=None, y1=None):
        k = [ext("side", [(z+(g if z > 0 else -g), y) for z, y in side], -1.3, 1.3, c, soft=.04),
             ext("plan", [(x+(g if x > 0 else -g), z+(g if z > 0 else -g)) for x, z in plan], -.1, .7, c, axis="y", soft=.07, mode="intersect")]
        if y0 is not None: k.append(box("band", [0, (y0+y1)/2, 0], [3, y1-y0, 6], c, mode="intersect"))
        return grp(n, k)
    well = grp("well", [ext("plan", [(x*.90, z-.12 if z < -2 else min(z, 1.55)) for x, z in plan[:4]]+[(x*.90, min(z, 1.55)) for x, z in plan[-2:]], .36, .9, DK, axis="y", soft=.02)], mode="sub")
    if v == 3: well = grp("well", [box("w", [0, .66, -.42], [1.94, .60, 3.7], DK, round=.04)], mode="sub")
    hull = [shell("hull", 0, AL), shell("low", .012, LOW, -.05, .23), shell("stripe", .020, CR, .23, .385), shell("wale", .032, AL2, .43, .505), well,
            box("bow_split", [0, .5, 2.05], [.02, .08, .72], DK, mode="seam", blend=.014), box("bow_hatch", [0, .5, 1.70], [1.75, .08, .02], DK, mode="seam", blend=.014),
            box("deck", [0, .355, -.40], [1.90, .03, 3.75], "#9a9c9a"), box("planks", [0, .37, -.40], [.014, .02, 3.8], DK, mode="seam", blend=.012, repeat=lin(8, 1, 1, .23, 0, 0))]
    hull += [grp("rails", [tube("rail", [(.92, .50, -1.9), (.92, .62, -1.78), (.92, .62, .95), (.92, .50, 1.1)], .022, AL2),
                           tube("posts", [(.92, .48, -.4), (.92, .62, -.4)], .02, AL2), tube("posts2", [(.92, .48, -1.15), (.92, .62, -1.15)], .02, AL2),
                           grp("cleat", [box("bar", [0, .05, 0], [.04, .035, .20], AL2, round=.9), box("foot", [0, .02, 0], [.04, .05, .07], AL2, round=.3)], at=[.91, .50, 1.55])], mirror="x")]
    # ---- cage
    cy, R = 1.62, 1.06
    zf, zk = -1.58, -2.06
    cage = [hoop("rim_front", [0, cy, zf], R, .032, AL2), hoop("rim_back", [0, cy, zk], R*(.93 if v == 2 else 1), .028, AL2)]
    N = 14 if v == 2 else 10
    for i in range(N):
        a = 2*math.pi*(i+.5)/N; c_, s_ = math.cos(a), math.sin(a)
        P = lambda r, z: (round(r*c_, 4), round(cy+r*s_, 4), z)
        cage += [rod(f"spoke{i}", P(.14, -1.42), P(R, zf), .016, AL), rod(f"brace{i}", P(R, zf), P(R*(.93 if v == 2 else 1), zk), .017, AL),
                 rod(f"rear{i}", P(.10, -2.15), P(R*(.93 if v == 2 else 1), zk), .012, DK)]
    for i, r in enumerate((.34, .56, .76, .90) if v == 2 else (.45, .75)):
        cage += [hoop(f"mesh{i}", [0, cy, -1.42-.16*(r-.14)/(R-.14)], r, .019, AL), hoop(f"mesh_b{i}", [0, cy, -2.15+.09*r/R], r, .011, DK)]
    cage += [grp("wires", [box("v", [0, 0, 0], [.012, 2*R, .012], DK, repeat=lin(13, 1, 1, .155, 0, 0)), box("h", [0, 0, .006], [2*R, .012, .012], DK, repeat=lin(1, 13, 1, 0, .155, 0)),
                          cyl("clip", [0, 0, 0], R*.93, .2, DK, axis="z", mode="intersect")], at=[0, cy, -2.09]),
             grp("hub", [cyl("disc", [0, 0, 0], .19, .07, "#e6e6e2", axis="z", round=.25), cyl("boss", [0, 0, .05], .09, .08, AL, axis="z", round=.4),
                         cyl("bolt", [0, 0, .095], .032, .04, BLK, axis="z"), grp("bolts", [cyl("b", [0, 0, 0], .018, .03, DK, axis="z")], at=[0, 0, .036], repeat=rad(6, .14, "z"))], at=[0, cy, -1.41])]
    # ---- engine stand, engine, rudders
    frame = [grp("stand", [tube("leg_f", [(.48, .37, -1.15), (.17, 1.45, -1.62)], .035, RUST), tube("leg_b", [(.58, .37, -2.2), (.17, 1.45, -1.70)], .035, RUST),
                           tube("cross", [(.36, .80, -1.33), (.42, .80, -2.0)], .025, RUST), tube("diag", [(.48, .40, -1.2), (.30, 1.10, -1.90)], .022, RUST),
                           tube("cage_foot", [(.66, .45, -1.58), (R*.70, cy-R*.71, -1.58)], .03, AL), tube("cage_foot_b", [(.66, .45, -2.06), (R*.68, cy-R*.70, -2.06)], .03, AL),
                           box("skid", [.55, .385, -1.70], [.09, .05, 1.20], RUST, round=.2)], mirror="x"),
             tube("cross_low", [(-.48, .70, -1.28), (.48, .70, -1.28)], .025, RUST),
             grp("engine", [box("block", [0, 1.12, -1.62], [.42, .36, .50], BLK, round=.25), box("sump", [0, .91, -1.62], [.28, .12, .40], DK, round=.3),
                            grp("heads", [cyl("head", [0, 0, 0], .085, .18, DK, axis="x", round=.25), box("fins", [0, 0, 0], [.022, .24, .24], BLK, mode="sub", repeat=lin(3, 1, 1, .05, 0, 0))],
                                at=[.29, 1.14, -1.62], mirror="x"),
                            tube("pipes", [(.34, 1.06, -1.50), (.40, .82, -1.55), (.40, .72, -2.0), (.40, .72, -2.25)], .04, "#8b6a55", mirror="x"),
                            cyl("shaft", [0, cy, -1.62], .07, .42, DK, axis="z"), box("gear", [0, 1.42, -1.62], [.17, .42, .15], BLK, round=.4),
                            box("radiator", [0, 1.28, -1.33], [.30, .20, .09], RUST, round=.2), cyl("filter", [0, 1.37, -1.45], .09, .10, "#b9443a", round=.3)])]
    frame += [grp("rudders", [ext("blade", [(-2.37, .66), (-2.18, .66), (-2.20, 2.38), (-2.35, 2.30)], -.018, .018, AL, soft=.012),
                              tube("arm", [(0, .55, -2.28), (0, .70, -2.28)], .03, DK)], at=[.46, 0, 0], mirror="x"),
              tube("rudder_bar", [(-.46, .60, -2.28), (.46, .60, -2.28)], .025, DK)]
    # ---- seats
    seat_kids, legs = [], []
    spots = [(-.56, .80, .28), (0, .80, .28), (.56, .80, .28), (-.34, 1.10, -.62), (.34, 1.10, -.62)]
    if v == 3: spots = [(-.40, .80, .55), (.40, .80, .55), (-.40, .80, -.20), (.40, .80, -.20), (0, 1.30, -.82)]
    for i, (x, y, z) in enumerate(spots):
        w = .52 if v == 2 else .54
        seat_kids.append(grp(f"seat{i}", [box("cushion", [0, 0, 0], [w, .11, .46], SEAT, round=.5),
                                          box("lip", [0, .035, .02], [w-.12, .06, .38], SEAT2, round=.6),
                                          grp("back", [box("shell", [0, .22, 0], [w, .42, .13], SEAT, round=.5), cyl("top", [0, .34, 0], w*.46, .12, SEAT, axis="z", round=.4), box("dish", [0, .28, .09], [w-.14, .46, .08], SEAT2, mode="sub", round=.9, blend=.015), box("pad", [0, .24, .035], [w-.17, .36, .05], SEAT2, round=.9),
                                                       box("base", [0, .02, .02], [w-.04, .12, .10], SEAT, round=.6)], at=[0, .03, -.23], rotate=[-13, 0, 0]),
                                          grp("bolster", [box("b", [0, 0, 0], [.07, .13, .34], SEAT, round=.8)], at=[w/2-.035, .075, -.04], rotate=[-8, 0, 0]),
                                          grp("bolster2", [box("b", [0, 0, 0], [.07, .13, .34], SEAT, round=.8)], at=[-w/2+.035, .075, -.04], rotate=[-8, 0, 0])], at=[x, y, z]))
        legs.append(grp(f"legs{i}", [box("plate", [x, y-.07, z-.02], [.34, .035, .32], RUST, round=.2)]
                        + [rod(f"leg{j}", (x+sx*.14, y-.07, z+sz*.13), (x+sx*.18, .37, z+sz*.17), .023, RUST) for j, (sx, sz) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)])]
                        + [tube("brace", [(x-.17, .50, z+.16), (x+.17, .50, z+.16), (x+.17, .50, z-.16), (x-.17, .50, z-.16), (x-.17, .50, z+.16)], .016, RUST)]))
    frame += legs+[tube("stick", [(.82, .37, -.95), (.78, 1.25, -.78)], .025, DK), ball("stick_knob", [.78, 1.27, -.775], .08, "#b9443a")]
    # ---- propeller
    nb = 4 if v == 2 else 3
    prop = [grp(f"blade{i}", [ext("paddle", [(-.05, .08), (.05, .08), (.115, .55), (.095, .91), (.04, .97), (-.05, .95), (-.095, .80)], -.02, .02, WD, axis="z", soft=.015),
                              box("tip", [0, .93, 0], [.3, .10, .06], WD2, mode="seam", blend=.01)], at=[0, cy, -1.84], rotate=[0, 0, 360*i/nb+22]) for i in range(nb)]
    prop += [cyl("boss", [0, cy, -1.84], .13, .11, WD2, axis="z", round=.2)]
    t = tags(D, hollow=("Aluminium", "Steel", "Leather"), parts={"propeller": {"layers": ["Wood_prop"], "joint": "spin", "pivot": [0, cy, -1.84], "axis": [0, 0, 1]}})
    write(D, f"c0{v}", "Airboat: flat scow hull with an upturned bow, grey bottom, pale stripe and aluminium wale, open planked deck, bucket seats on tube legs, engine on a tube stand and a big wire cage round the wooden propeller, rudders behind.",
          t, [L("Aluminium", hull+cage, .4, .7), L("Leather", seat_kids, .7), L("Steel", frame, .45, .7), L("Wood_prop", prop, .6)])


# ================================================================= station wagon
def station_wagon(v):
    D = V+"station_wagon"
    G, G2, TR, WD, WD2, SIL, BK, BK2 = "#6f9a66", "#4d7248", "#d8c78f", "#a8623a", "#86482a", "#c9cdd2", "#1c1d20", "#33353a"
    if v == 3: G, G2 = "#9fc3d8", "#6f97b0"
    WR, ZF, ZR, WX = .37, 1.45, -1.40, .80
    side = [(2.33, .34), (2.37, .50), (2.35, .88), (2.22, .93), (.80, 1.045), (-2.33, 1.055), (-2.38, .95), (-2.37, .42), (-2.28, .30), (2.22, .28)]
    plan = [(-.82, -2.38), (.82, -2.38), (.93, -2.22), (.95, -1.0), (.95, 1.5), (.91, 2.28), (.82, 2.38), (-.82, 2.38), (-.91, 2.28), (-.95, 1.5), (-.95, -1.0), (-.93, -2.22)]
    def body(n, g, c, extra=()):
        if v == 2:
            k = [ext("side", [(z+(g if z > 0 else -g), y+(g if y > .6 else -g)) for z, y in side], -1.2, 1.2, c, soft=.06),
                 ext("plan", [(x+(g if x > 0 else -g), z+(g if z > 0 else -g)) for x, z in plan], 0, 1.3, c, axis="y", soft=.06, mode="intersect")]
        else:
            k = [box("main", [0, .655, 0], [1.90+2*g, .75+2*g, 4.74+2*g], c, round=.22), box("hood_top", [0, 1.0, 1.5], [1.80+2*g, .13+2*g, 1.62+2*g], c, round=.5, rotate=[3.5, 0, 0]),
                 box("deck", [0, .96, -.8], [1.88+2*g, .19+2*g, 3.1+2*g], c, round=.25)]
        return grp(n, k+list(extra))
    def arches(c, r=WR+.075):
        return grp("arches", [cyl("arch", [.95, WR+.02, z], r, .72, c, axis="x") for z in (ZF, ZR)], mode="sub", blend=.012, mirror="x")
    # ---- greenhouse: tapered shell with window openings
    gs = [(.86, 1.0), (.22, 1.58), (-.05, 1.625), (-2.08, 1.62), (-2.24, 1.55), (-2.36, 1.0)]
    sec = [(-.905, .95), (.905, .95), (.775, 1.56), (.66, 1.63), (-.66, 1.63), (-.775, 1.56)]
    def house(n, g, c):
        return [ext("side", [(z+(g if z > -.6 else -g), y+g) for z, y in gs], -1.0, 1.0, c, soft=.05),
                ext("sect", [(x+(g if x > 0 else -g), y+(g if y > 1.3 else -g)) for x, y in sec], -2.6, 1.2, c, axis="z", soft=.04, mode="intersect")]
    def panes(c):
        sides = [[(.66, 1.10), (.25, 1.49), (-.36, 1.50), (-.36, 1.10)], [(-.45, 1.10), (-.45, 1.50), (-1.19, 1.50), (-1.19, 1.10)], [(-1.29, 1.10), (-1.29, 1.50), (-2.10, 1.48), (-2.20, 1.10)]]
        return grp("panes", [ext(f"side{i}", q, -1.2, 1.2, c, soft=.035) for i, q in enumerate(sides)]
                   + [ext("front", [(-.77, 1.10), (.77, 1.10), (.66, 1.53), (-.66, 1.53)], 0, 1.3, c, axis="z", soft=.04),
                      ext("rear", [(-.75, 1.14), (.75, 1.14), (.66, 1.50), (-.66, 1.50)], -2.7, -1.9, c, axis="z", soft=.04)], mode="sub")
    inner = lambda c, g: grp("inner", house("i", g, c), mode="sub")
    hood_lines = grp("hood_lines", [box("crease", [.34, 1.0, 1.5], [.012, .2, 1.5], G2, mirror="x"), box("cowl", [0, 1.0, .93], [1.7, .2, .012], G2)], mode="seam", blend=.014)
    doors = grp("door_lines", [box("front_door", [.95, .72, .12], [.3, .84, .98], G2, round=.08), box("rear_door", [.95, .72, -.84], [.3, .84, .90], G2, round=.08)], mode="seam", blend=.014, mirror="x")
    green = [body("shell", 0, G), grp("house", house("h", 0, G)+[inner(G, -.05), panes(G)]),
             arches(BK), box("cabin", [0, .98, -.72], [1.62, .60, 2.95], BK2, mode="sub", round=.05), hood_lines, doors,
             box("tailgate", [0, .72, -2.38], [1.45, .56, .1], G2, round=.1, mode="seam", blend=.016)]
    for z in (ZF, ZR):   # arch lips and dark wells
        green.append(grp(f"lip{int(z > 0)}", [cyl("o", [.93, WR+.02, z], WR+.115, .06, G, axis="x", round=.4), cyl("i", [.93, WR+.02, z], WR+.075, .3, G, axis="x", mode="sub"),
                                              box("cut", [.93, -.35, z], [.3, 1.2, 1.4], G, mode="sub")], mirror="x"))
    steel_floor = [box("floor", [0, .50, -.5], [1.5, .08, 3.4], BK2, round=.2), grp("wells", [box("w", [.56, .50, z], [.28, .24, .70], BK, round=.3) for z in (ZF, ZR)], mirror="x")]
    # ---- wood panels with their pale surround
    def band(n, g, c, y0, y1, z0, z1, extra=()):
        return grp(n, [body("b", g, c), box("band", [0, (y0+y1)/2, (z0+z1)/2], [2.6, y1-y0, z1-z0], c, mode="intersect", round=.04),
                       box("middle", [0, .7, 0], [1.6, 1.4, 6], c, mode="sub"), arches(c, WR+.12), *extra])
    lumber = [band("wood", .014, WD, .50, .91, -2.28, 2.13, [box("grain", [0, .66, 0], [2.6, .008, 6], WD2, mode="seam", blend=.006, repeat=lin(1, 3, 1, 0, .115, 0)),
                                                              box("joints", [0, .7, -.38], [2.6, .8, .012], WD2, mode="seam", blend=.012, repeat=lin(3, 1, 1, .98, 0, 0))])]
    hole = lambda c: box("hole", [0, .705, -.075], [2.8, .41, 4.41], c, mode="sub", round=.04)
    trim = [grp("surround", [body("b", .022, TR), box("band", [0, .705, -.075], [2.6, .48, 4.47], TR, mode="intersect", round=.04), box("middle", [0, .7, 0], [1.6, 1.4, 6], TR, mode="sub"),
                             arches(TR, WR+.085), hole(TR)])]
    # ---- front: grille, lamps, bumpers
    zf = 2.385
    trim += [grp("grille", [box("frame", [0, 0, 0], [1.02, .30, .07], SIL, round=.12), box("recess", [0, 0, .04], [.94, .23, .06], BK, mode="sub"),
                            box("bar_h", [0, 0, .004], [.95, .018, .03], SIL, repeat=lin(1, 3, 1, 0, .06, 0)), box("bar_v", [0, 0, .006], [.018, .24, .025], SIL, repeat=lin(9, 1, 1, .10, 0, 0)),
                            box("badge", [0, .165, .02], [.09, .05, .03], TR, round=.6)], at=[0, .66, zf-.01]),
             grp("lamp_frame", [box("o", [0, 0, 0], [.36, .26, .07], SIL, round=.15), box("i", [0, 0, .05], [.31, .21, .07], BK, mode="sub")], at=[.70, .67, zf-.012], mirror="x")]
    lights = [grp("headlamps", [box("main", [-.05, 0, 0], [.18, .19, .04], "#f2f1dc", round=.25), box("amber", [.095, 0, 0], [.085, .19, .04], "#e8a23c", round=.25)], at=[.70, .67, zf-.012], mirror="x"),
              box("tail", [.79, .74, -2.385], [.15, .34, .05], "#c0352c", round=.3, mirror="x"), box("reverse", [.79, .545, -2.385], [.15, .06, .045], "#f2f1dc", round=.4, mirror="x"),
              box("marker", [.945, .66, 2.17], [.04, .09, .15], "#e8a23c", round=.5, mirror="x")]
    for n, z, s_ in (("front", 2.44, 1), ("rear", -2.44, -1)):
        trim.append(grp(f"bumper_{n}", [box("bar", [0, .44, z], [1.86, .14, .12], SIL, round=.5), box("end", [.93, .44, z-s_*.14], [.11, .14, .34], SIL, round=.5, mirror="x"),
                                        box("guard", [.42, .44, z+s_*.04], [.09, .19, .09], BK, round=.4, mirror="x"), box("iron", [.55, .42, z-s_*.10], [.08, .06, .16], BK2, mirror="x")]))
    trim += [box("plate", [0, .34, 2.50], [.42, .16, .03], "#e9e9e2", round=.15), box("plate_back", [0, .62, -2.42], [.42, .16, .05], "#e9e9e2", round=.15),
             box("handle_f", [.962, .93, -.20], [.035, .04, .17], SIL, round=.8, mirror="x"), box("handle_r", [.962, .93, -1.12], [.035, .04, .17], SIL, round=.8, mirror="x"),
             box("handle_tail", [0, .97, -2.40], [.30, .05, .05], SIL, round=.8),
             grp("mirror", [box("cap", [1.07, 1.14, .58], [.17, .13, .11], SIL, round=.5), rod("stalk", (.89, 1.01, .63), (1.06, 1.11, .59), .026, SIL)], mirror="x"),
             grp("belt", [box("s", [.905, 1.035, -.73], [.035, .03, 3.1], SIL, round=.6)], mirror="x"),
             grp("window_frames", [box("p", [.853, 1.30, z], [.035, .44, .05], BK, rotate=[0, 0, 12], round=.3) for z in (-.405, -1.24)], mirror="x"),
             grp("wipers", [rod("w", (.12, 1.09, .80), (.55, 1.17, .71), .014, BK)]),
             cyl("exhaust", [.55, .30, -2.38], .05, .22, SIL, axis="z", round=.2),
             # roof rack
             grp("rails", [tube("r", [(.60, 1.60, -.22), (.60, 1.74, -.36), (.60, 1.74, -1.90), (.60, 1.60, -2.04)], .028, SIL), tube("f", [(.60, 1.60, -1.13), (.60, 1.74, -1.13)], .025, SIL)], mirror="x"),
             grp("slats", [box("s", [0, 0, 0], [1.22, .03, .07], SIL, round=.5)], at=[0, 1.735, -1.13], repeat=lin(1, 1, 5 if v == 2 else 3, 0, 0, .34 if v == 2 else .68))]
    if v == 3:
        lumber += [grp("case", [box("trunk", [0, 1.87, -1.30], [.92, .24, .66], "#a9713f", round=.2), box("lid_line", [0, 1.93, -1.30], [1.0, .012, .8], WD2, mode="seam", blend=.014),
                                box("strap", [.25, 1.87, -1.30], [.06, .265, .685], WD2, round=.2, mirror="x")])]
    glass = [grp("glazing", house("g", -.018, "#a9cbe0")+[inner("#a9cbe0", -.04), box("floor", [0, .9, 0], [3, .3, 6], "#a9cbe0", mode="sub")])]
    seats = [grp("front", [box("cushion", [.42, .83, -.10], [.56, .14, .50], "#8a6a48", round=.4), box("back", [.42, 1.12, -.36], [.54, .56, .13], "#8a6a48", round=.4, rotate=[-12, 0, 0]),
                           box("base", [.42, .65, -.12], [.44, .26, .34], BK2)], mirror="x"),
             box("bench", [0, .83, -.96], [1.44, .14, .46], "#8a6a48", round=.4), box("bench_back", [0, 1.08, -1.20], [1.44, .48, .13], "#8a6a48", round=.4, rotate=[-10, 0, 0]),
             box("bench_base", [0, .65, -.98], [1.3, .26, .34], BK2), box("cargo", [0, .62, -1.85], [1.5, .2, .95], BK2, round=.15)]
    black = [box("dash", [0, 1.0, .66], [1.66, .15, .30], BK2, round=.4), box("dash_leg", [0, .75, .76], [1.5, .46, .1], BK),
             grp("wheel", [grp("ring", [cyl("o", [0, 0, 0], .19, .04, BK, axis="z", round=.7), cyl("i", [0, 0, 0], .15, .2, BK, axis="z", mode="sub")]),
                           box("spoke", [0, 0, 0], [.34, .04, .025], BK), rod("column", (0, 0, 0), (0, -.02, .34), .03, BK)], at=[.42, 1.12, .30], rotate=[-20, 0, 0])]
    layers = [L("Steel", green+steel_floor, .3, .15), L("Clear_glass", glass, .05), L("Lumber", lumber, .55), L("Aluminium_trim", trim, .3, .85),
              L("Plastic_lights", lights, .15), L("Leather", seats, .7), L("Plastic", black, .6)]
    mats = {"Steel": {"material": "steel", "hollow": True}, "Clear_glass": {"material": "clear_glass"}, "Lumber": {"material": "lumber", "hollow": True},
            "Aluminium_trim": {"material": "aluminium", "hollow": True}, "Plastic_lights": {"material": "plastic"}, "Leather": {"material": "leather", "hollow": True}, "Plastic": {"material": "plastic"}}
    parts = {}
    for i, (x, z) in enumerate([(WX, ZF), (-WX, ZF), (WX, ZR), (-WX, ZR)]):
        s_ = 1 if x > 0 else -1; r = WR
        tyre = [lathe("tyre", [x, r, z], [[r*.62, -.13], [r*.90, -.125], [r*.985, -.09], [r, -.05], [r, .05], [r*.985, .09], [r*.90, .125], [r*.62, .13]], "#222327", rotate=[0, 0, 90]),
                cyl("bore", [x, r, z], r*.66, .5, "#161719", axis="x", mode="sub", blend=.01),
                grp("tread", [cyl("o", [0, 0, 0], r+.1, .016, BK, axis="x"), cyl("i", [0, 0, 0], r-.016, .2, BK, axis="x", mode="sub")], at=[x, r, z], mode="sub", repeat=lin(3, 1, 1, .06, 0, 0))]
        rim = [grp("barrel", [cyl("o", [0, 0, 0], r*.67, .21, "#7d828a", axis="x", round=.05), cyl("i", [s_*.11, 0, 0], r*.58, .10, BK2, axis="x", mode="sub", blend=.008)], at=[x, r, z]),
               cyl("cap", [x+s_*.07, r, z], r*.42, .07, SIL, axis="x", round=.45), cyl("hub", [x+s_*.11, r, z], r*.17, .05, SIL, axis="x", round=.4),
               hoop("ring", [x+s_*.095, r, z], r*.61, .016, SIL, axis="x"),
               grp("lugs", [cyl("lug", [0, 0, 0], .018, .035, BK2, axis="x", round=.5)], at=[x+s_*.102, r, z], repeat=rad(6, r*.29, "x"))]
        layers += [L(f"Rubber_wheel_{i+1}", tyre, .85), L(f"Steel_wheel_{i+1}", rim, .3, .85)]
        mats[f"Rubber_wheel_{i+1}"] = {"material": "rubber"}; mats[f"Steel_wheel_{i+1}"] = {"material": "steel", "hollow": True}
        parts[f"wheel_{i+1}"] = {"layers": [f"Rubber_wheel_{i+1}", f"Steel_wheel_{i+1}"], "joint": "spin", "pivot": [x, r, z], "axis": [1, 0, 0]}
    t = tags(D, parts=parts); t["layers"] = mats
    write(D, f"c0{v}", "Station wagon: long bonnet, long roof with three side windows a side, upright tail, wood panels in a pale surround, chrome grille, square lamps and bumpers, roof rack, seats inside"+(" and a trunk on top." if v == 3 else "."), t, layers)


# ================================================================= cable car
def cable_car(v):
    D = V+"cable_car"
    CR, CR2, DK, BR, BR2, ST, ST2, BK = "#f4ebcb", "#d8cba3", "#54575c", "#7d4a30", "#5b3320", "#8d939b", "#5f646c", "#24252a"
    if v == 3: CR, CR2, BR, BR2 = "#d3392f", "#a42a22", "#e8e4d8", "#bdb8aa"
    W, E_, FW, FL = 1.02, 1.30, .60, 1.68
    if v == 3: E_, FW, FL = 1.48, .78, 1.68
    plan = [(-W, -E_), (-FW, -FL), (FW, -FL), (W, -E_), (W, E_), (FW, FL), (-FW, FL), (-W, E_)]
    def slab(n, g, y0, y1, c, **k):
        k.setdefault("soft", .09)
        return ext(n, [(x+(g if x > 0 else -g), z+(g if z > 0 else -g)) for x, z in plan], y0, y1, c, axis="y", **k)
    # facet transforms: centre and yaw of every wall that has windows
    nx, nz = FL-E_, W-FW; l = math.hypot(nx, nz); yaw = math.degrees(math.atan2(nx/l, nz/l))
    walls = []
    nside, pitch, ww = (5, .52, .40) if v == 2 else (3, .90, .76)
    for s_ in (1, -1):
        walls += [(s_*W, (i-(nside-1)/2)*pitch, s_*90, ww) for i in range(nside)]
        walls += [(0, s_*FL, 0 if s_ > 0 else 180, 2*FW-.30)]
        cx, cz = (W+FW)/2, (E_+FL)/2
        walls += [(cx, s_*cz, yaw if s_ > 0 else 180-yaw, l-.14), (-cx, s_*cz, -yaw if s_ > 0 else 180+yaw, l-.14)]
    y0, y1 = .98, 1.73
    holes = grp("windows", [grp(f"w{i}", [box("o", [0, 0, 0], [w, y1-y0, .34], BR2, round=.1)], at=[x, (y0+y1)/2, z], rotate=[0, a, 0]) for i, (x, z, a, w) in enumerate(walls)], mode="sub")
    inner = lambda c: slab("inner", -.09, .12, 1.86, c, mode="sub")
    shell = [grp("body", [slab("o", 0, .03, 1.88, CR), inner(CR2), holes]),
             grp("skirt", [slab("o", .05, 0, .17, DK, soft=.05), slab("i", -.06, -.1, .5, DK, mode="sub")]),
             grp("belt", [slab("o", .022, .80, .88, DK, soft=.015), slab("i", -.05, 0, 2, DK, mode="sub")]),
             grp("head_band", [slab("o", .016, 1.79, 1.83, DK, soft=.01), slab("i", -.05, 0, 3, DK, mode="sub")]),
             slab("roof", .07, 1.87, 2.03, CR, soft=.075), slab("roof_top", -.14, 2.0, 2.09, CR2, soft=.04)]
    # panel joints and a double door on each long side
    xs = [(i-(nside)/2)*pitch for i in range(nside+1)]
    shell.insert(1, grp("joints", [box("j", [W, .48, z], [.1, .62, .014], CR2, mirror="x") for z in xs], mode="seam", blend=.016))
    shell += [grp("door_handles", [box("h", [W+.02, .95, z], [.05, .16, .03], ST, round=.8) for z in (-.07, .07)], mirror="x"),
              grp("lamps", [grp("lamp", [cyl("ring", [0, 0, 0], .12, .06, ST, axis="z", round=.3), cyl("well", [0, 0, .04], .085, .05, BK, axis="z", mode="sub"),
                                         ball("lens", [0, 0, .005], [.15, .15, .07], "#f4e9b8")], at=[0, .46, z]) for z in (FL+.015, -FL-.015)])]
    frames = [grp(f"frame{i}", [box("o", [0, 0, 0], [w+.07, y1-y0+.07, .05], BR, round=.2), box("i", [0, 0, 0], [w-.015, y1-y0-.015, .3], BR, mode="sub", round=.1)],
                  at=[x+.01*math.sin(math.radians(a)), (y0+y1)/2, z+.01*math.cos(math.radians(a))], rotate=[0, a, 0]) for i, (x, z, a, w) in enumerate(walls)]
    frames += [box("floor", [0, .15, 0], [1.8, .07, 2.6], "#9a6a40", round=.05),
               grp("benches", [box("seat", [.74, .55, 0], [.34, .07, 1.5], "#9a6a40", round=.3), box("leg", [.78, .36, .55], [.24, .36, .07], BR2), box("leg2", [.78, .36, -.55], [.24, .36, .07], BR2)], mirror="x")]
    glass = [grp(f"pane{i}", [box("p", [0, 0, 0], [w+.02, y1-y0+.02, .022], "#a9cbe0")], at=[x-.045*math.sin(math.radians(a)), (y0+y1)/2, z-.045*math.cos(math.radians(a))], rotate=[0, a, 0])
             for i, (x, z, a, w) in enumerate(walls)]
    rails = [grp("roof_frame", [tube("long", [(.46, 2.17, -.92), (.46, 2.17, .92)], .055, ST), box("foot", [.46, 2.12, .80], [.13, .11, .14], ST2, round=.2), box("foot2", [.46, 2.12, -.80], [.13, .11, .14], ST2, round=.2)], mirror="x"),
             grp("cross", [tube("c", [(-.55, 2.17, z), (.55, 2.17, z)], .05, ST) for z in (-.66, .66)])]
    # ---- hanger and carriage
    top = 3.22
    hang = [grp("a_frame", [tube("leg_f", [(.17, 2.17, .62), (.13, 2.45, .46), (.10, top, .10)], .062, ST), tube("leg_b", [(.17, 2.17, -.62), (.13, 2.45, -.46), (.10, top, -.10)], .062, ST),
                            tube("rung1", [(.12, 2.62, -.37), (.12, 2.62, .37)], .032, ST), tube("rung2", [(.11, 2.93, -.23), (.11, 2.93, .23)], .030, ST),
                            box("foot", [.17, 2.19, .62], [.16, .07, .22], ST2, round=.2), box("foot2", [.17, 2.19, -.62], [.16, .07, .22], ST2, round=.2)], mirror="x"),
            cyl("pivot", [0, top, 0], .12, .40, ST2, axis="x", round=.25), cyl("pin", [0, top, 0], .06, .50, BK, axis="x", round=.3),
            box("head", [0, top+.05, 0], [.26, .16, .30], ST, round=.3)]
    cab_y = 3.60
    if v == 2:
        cx = .20
        hang += [box("neck", [0, top+.16, 0], [.16, .22, .22], ST2, round=.2), box("yoke", [0, top+.22, 0], [2*cx+.12, .10, .18], ST, round=.3),
                 grp("carriage", [box("beam", [cx, top+.28, 0], [.09, .11, 1.30], ST, round=.3),
                                  grp("sheaves", [cyl("w", [0, 0, 0], .095, .07, ST2, axis="x", round=.25), cyl("groove", [0, 0, 0], .11, .024, BK, axis="x", mode="sub"), cyl("core", [0, 0, 0], .07, .06, ST2, axis="x"),
                                                  cyl("hub", [0, 0, 0], .042, .15, ST, axis="x", round=.3)], at=[cx, cab_y-.085, 0], repeat=lin(1, 1, 6, 0, 0, .235)),
                                  box("cheek", [cx+.055, top+.30, 0], [.025, .09, 1.36], ST2, round=.3), box("cheek2", [cx-.055, top+.30, 0], [.025, .09, 1.36], ST2, round=.3),
                                  box("motor", [cx, cab_y+.06, 0], [.16, .15, .22], ST2, round=.4), cyl("drum", [cx+.09, cab_y+.06, 0], .07, .06, ST, axis="x", round=.3)], mirror="x"),
                 grp("cables", [cyl("c", [cx, cab_y, 0], .034, 4.28, BK, axis="z")], mirror="x")]
    else:
        hang += [box("neck", [0, top+.20, 0], [.14, .34, .20], ST2, round=.2), box("plate", [.09, cab_y+.02, 0], [.05, .26, .98], ST, round=.3, mirror="x"),
                 grp("sheaves", [cyl("w", [0, 0, 0], .17, .12, ST2, axis="x", round=.2), cyl("groove", [0, 0, 0], .2, .05, BK, axis="x", mode="sub"), cyl("core", [0, 0, 0], .13, .11, ST2, axis="x"),
                                 cyl("hub", [0, 0, 0], .05, .26, BK, axis="x", round=.3)], at=[0, cab_y+.14, 0], repeat=lin(1, 1, 2, 0, 0, .62)),
                 cyl("cable", [0, cab_y-.008, 0], .03, 4.28, BK, axis="z")]
    t = tags(D)
    t["layers"] = {"Steel": {"material": "steel", "hollow": True}, "Clear_glass": {"material": "clear_glass"}, "Aluminium": {"material": "aluminium", "hollow": True},
                   "Steel_hanger": {"material": "steel", "hollow": True}, "Wood": {"material": "wood"}}
    write(D, f"c0{v}", "Cable car: " + ("cream cabin with faceted ends" if v == 2 else "red cabin with wide windows") + ", brown window frames, dark belt and skirt, round end lamps, flat roof with a tube frame, A-shaped hanger and a sheave carriage riding its cable.",
          t, [L("Steel", shell, .35, .2), L("Wood", frames, .6), L("Clear_glass", glass, .05), L("Aluminium", rails, .35, .8), L("Steel_hanger", hang, .4, .7)])


# ================================================================= bobsled
def bobsled(v):
    D = V+"bobsled"
    BL, BL2, WH, WH2, SV, SV2, BK = "#1f66c4", "#164a92", "#eef1f4", "#b8bec8", "#b9bec6", "#6d737c", "#1d1f25"
    if v == 3: BL, BL2 = "#cf2f2a", "#97201d"
    def body(g, c):
        if v == 2:
            return grp("hull", [lz("h", 0, .41, [(0, -1.55-g), (.24+g, -1.52-g), (.31+g, -1.30), (.355+g, -.6), (.36+g, -.05), (.325+g, .45), (.25+g, .90), (.165+g, 1.22), (.08+g, 1.46), (0, 1.57+g)], c, sx=1.06, sy=.80),
                                box("flat", [0, .75-g, 0], [1.2, 1.2, 4], c, mode="intersect", round=.0)])
        return grp("hull", [ext("side", [(-1.55-g, .16), (-1.55-g, .66+g), (.2, .72+g), (1.0, .54+g), (1.58+g, .34), (1.45, .22), (.9, .15-g)], -.6, .6, c, soft=.09),
                            ext("plan", [(-.34-g, -1.56), (.34+g, -1.56), (.39+g, -.4), (.30+g, .7), (.09+g, 1.6), (-.09-g, 1.6), (-.30-g, .7), (-.39-g, -.4)], 0, 1.0, c, axis="y", soft=.10, mode="intersect")])
    pit = lambda c: grp("cockpit", [box("pit", [0, .78, -.62], [.50, .80, 1.30], c, round=.14), box("well", [0, .80, -1.1], [.50, .80, .60], c, round=.14)], mode="sub", blend=.015)
    paint = lambda c, g, plan: grp("deck", [body(g, c), ext("region", plan, .42, 1.2, c, axis="y", mode="intersect"), pit(BK)])
    shell = [body(0, BL), pit(BK),
             paint(WH, .009, [(-.045, 1.36), (.045, 1.36), (.20, .90), (.40, .38), (.40, -.55), (-.40, -.55), (-.40, .38), (-.20, .90)]),
             box("cowl_line", [0, .68, .36], [.9, .5, .016], WH2, mode="seam", blend=.016),
             box("nose_line", [0, .45, 1.02], [.9, .7, .014], BL2, mode="seam", blend=.014)]
    walls = [ext("cowl", [(.42, .62), (-.02, .90), (-.16, .84), (-.34, .66), (-.34, .48), (.42, .48)], -.034, .034, WH, soft=.016),
             ext("sill", [(-.25, .48), (-.25, .665), (-1.0, .70), (-1.0, .48)], -.033, .033, WH, soft=.014),
             ext("fin_white", [(-.72, .66), (-1.36, .98), (-1.34, .78), (-1.0, .56), (-.72, .52)], -.034, .034, WH, soft=.012),
             ext("fin_blue", [(-.95, .55), (-1.335, .78), (-1.55, .87), (-1.53, .48), (-.95, .46)], -.036, .036, BL, soft=.016),
             ext("tip", [(-1.22, .85), (-1.53, 1.01), (-1.40, .76)], -.028, .028, WH, soft=.01)]
    shell += [grp("walls", walls, at=[.275, 0, 0], mirror="x"),
              grp("wings", [ext("canard", [(.15, 1.36), (.60, .94), (.62, .74), (.20, .70)], .26, .35, BL, axis="y", soft=.03),
                            ext("canard_top", [(.20, 1.16), (.40, .94), (.20, .86)], .33, .355, WH, axis="y", soft=.008),
                            ext("tail", [(.25, -.98), (.56, -1.36), (.56, -1.53), (.25, -1.53)], .37, .45, BL, axis="y", soft=.03)], mirror="x"),
              spl("rail_white", [(-.385, .43, -.95, .028), (-.388, .43, -.3, .028), (-.37, .43, .25, .022)], WH),
              spl("rail_white_r", [(.385, .43, -.95, .028), (.388, .43, -.3, .028), (.37, .43, .25, .022)], WH)]
    steel = []
    for n, z0, z1 in (("front", .42, 1.28), ("rear", -1.45, -.50)):
        zm = (z0+z1)/2
        steel += [grp(f"skate_{n}", [tube("blade", [(.45, .030, z0+.02), (.45, .030, z1-.12), (.45, .050, z1-.02), (.45, .10, z1+.04)], .027, SV),
                                     box("shoe", [.45, .072, zm-.04], [.05, .05, z1-z0-.14], SV2, round=.35),
                                     grp("posts", [box("p", [0, 0, 0], [.04, .09, .05], SV, round=.4)], at=[.45, .115, zm-.04], repeat=lin(1, 1, 3, 0, 0, (z1-z0-.2)/2)),
                                     box("knee", [.41, .13, zm-.04], [.10, .05, .10], SV2, round=.3)], mirror="x"),
                  tube(f"axle_{n}", [(-.41, .14, zm-.04), (.41, .14, zm-.04)], .035, SV2),
                  cyl(f"kingpin_{n}", [0, .17, zm-.04], .08, .08, SV2, round=.2)]
    steel += [tube("bumper_rear", [(-.24, .28, -1.50), (-.24, .28, -1.62), (.24, .28, -1.62), (.24, .28, -1.50)], .025, SV),
              tube("steer", [(-.20, .52, -.12), (.20, .52, -.12)], .018, SV2)]
    if v == 3:
        steel += [tube("push_side", [(.33, .50, -.55), (.50, .70, -.55), (.50, .70, -.20)], .024, SV, mirror="x"),
                  tube("push_back", [(-.22, .55, -1.45), (-.22, .92, -1.62), (.22, .92, -1.62), (.22, .55, -1.45)], .026, SV)]
    rubber = [grp("seats", [box("base", [0, 0, 0], [.42, .06, .30], BK, round=.5), box("back", [0, .12, -.16], [.40, .24, .07], BK, round=.5, rotate=[-10, 0, 0])], at=[0, .41, -.50]),
              grp("seat2", [box("base", [0, 0, 0], [.42, .06, .30], BK, round=.5), box("back", [0, .12, -.16], [.40, .24, .07], BK, round=.5, rotate=[-10, 0, 0])], at=[0, .43, -1.08])]
    t = tags(D, hollow=("Plastic",))
    write(D, f"c0{v}", "Bobsled: " + ("blue" if v == 2 else "red") + " pointed fairing with a white deck, jagged white cockpit walls and tail fins, stub wings fore and aft, padded seats inside, four steel skates on two axles.",
          t, [L("Plastic", shell, .2), L("Steel", steel, .3, .85), L("Rubber", rubber, .85)])


# ================================================================= buildings
def on(n, x, y, z, yaw, kids, **k):
    """Kids drawn facing +Z about the wall point (x, y, z), turned to face yaw."""
    return grp(n, kids, at=[x, y, z], rotate=[0, yaw, 0], **k)
def window(i, x, y, z, yaw, w, h, stone, frame, glass, out, ST, FR, bars=1, sill=True):
    """Appends a recessed sash window: the hole (into out), stone sill and head, painted frame and bars, pane."""
    out.append(on(f"hole{i}", x, y, z, yaw, [box("o", [0, 0, 0], [w, h, .36], ST)]))
    if stone is not None:
        stone.append(on(f"stone{i}", x, y, z, yaw, ([box("sill", [0, -h/2-.05, .04], [w+.2, .11, .16], "#efebe0", round=.1)] if sill else [])
                        + [box("head", [0, h/2+.09, .02], [w+.16, .15, .10], "#efebe0", round=.1)]))
    frame.append(on(f"frame{i}", x, y, z, yaw, [grp("rim", [box("o", [0, 0, -.11], [w+.02, h+.02, .09], FR), box("i", [0, 0, -.11], [w-.11, h-.11, .5], FR, mode="sub")]),
                                             box("meet", [0, 0, -.11], [w, .06, .08], FR)] + ([box("mull", [0, 0, -.12], [.045, h, .05], FR)] if bars else [])))
    glass.append(on(f"pane{i}", x, y, z, yaw, [box("p", [0, 0, -.14], [w, h, .025], "#667d8e")]))

def police_station(v):
    D = "everyday/architecture/buildings/police_station"
    WL, WL2, BL, BL2, PL, PL2, ST = "#e3ddce", "#c6bfae", "#3d67a8", "#2c4b80", "#b4ada0", "#928b80", "#c9c4b8"
    if v == 3: WL, WL2 = "#b9694f", "#9a523c"
    HW, CW, ZB, ZF, ZC = 4.05, 1.80, -2.75, 1.35, 1.65
    wing = [2.40, 3.30]   # window x
    holes, trimst, frames, glass = [], [], [], []
    n = 0
    def W_(x, y, z, yaw, w=.56, h=1.10):
        nonlocal n; n += 1
        window(n, x, y, z, yaw, w, h, trimst, frames, glass, holes, WL2, BL)
    for y in (2.10, 4.26):
        for x in wing: W_(x, y, ZF, 0); W_(-x, y, ZF, 0)
        for z in (-1.9, -.7, .5): W_(HW, y, z, 90); W_(-HW, y, z, -90)
        for x in (-3.0, -1.5, 0, 1.5, 3.0): W_(x, y, ZB, 180)
    for x in (-1.02, 0, 1.02): W_(x, 4.26, ZC, 0)
    cut = grp("windows", holes, mode="sub")
    door_hole = box("door_hole", [0, 1.85, ZC], [1.50, 2.10, .5], WL2, mode="sub")
    body = [box("main", [0, 2.62, (ZB+ZF)/2], [2*HW, 5.20, ZF-ZB], WL), box("centre", [0, 2.62, (ZC+ZF)/2-.2], [2*CW, 5.20, ZC-ZF+.4], WL),
            box("courses", [0, 2.9, -.55], [9, .018, 6], WL2, mode="seam", blend=.012, repeat=lin(1, 17, 1, 0, .28, 0)), cut, door_hole]
    walls = [grp("walls", body),
             grp("plinth", [box("m", [0, .55, (ZB+ZF)/2], [2*HW+.14, 1.10, ZF-ZB+.14], PL), box("c", [0, .55, ZC-.13], [2*CW+.14, 1.10, .40], PL),
                            box("joints", [0, .55, -.55], [9, .016, 6], PL2, mode="seam", blend=.016, repeat=lin(1, 3, 1, 0, .28, 0)),
                            box("vjoints", [0, .55, -.55], [.016, 1.0, 6], PL2, mode="seam", blend=.016, repeat=lin(13, 1, 1, .66, 0, 0)), door_hole]),
             box("attic", [0, 5.82, (ZB+ZF)/2], [2*HW-.1, .34, ZF-ZB-.1], WL),
             ext("tympanum", [(-CW, 5.9), (CW, 5.9), (0, 6.80)], ZF-.1, ZC-.02, WL, axis="z")] + trimst
    # ---- blue bands, cornices, pediment
    def band(nm, y, h, out, c):
        return grp(nm, [box("m", [0, y, (ZB+ZF)/2], [2*HW+2*out, h, ZF-ZB+2*out], c), box("c", [0, y, ZC-.2+out/2], [2*CW+2*out, h, .4+out], c)])
    def ring_(nm, hx, hz, w, y0, y1, c, zm):
        return grp(nm, [box("o", [0, (y0+y1)/2, zm], [2*hx, y1-y0, 2*hz], c), box("i", [0, (y0+y1)/2, zm], [2*(hx-w), 1, 2*(hz-w)], c, mode="sub")])
    walls.append(box("roof_felt", [0, 5.99, (ZB+ZF)/2], [2*HW-.3, .08, ZF-ZB-.3], "#77736c"))
    wood = [band("mid_band", 3.17, .20, .13, BL), band("mid_lip", 3.29, .06, .17, BL2),
            band("cornice_low", 5.28, .12, .09, BL2), band("cornice", 5.45, .22, .20, BL), band("cornice_top", 5.62, .08, .27, BL2),
            ring_("cap", HW+.06, (ZF-ZB)/2+.06, .22, 5.96, 6.08, BL, (ZB+ZF)/2), box("cap_c", [0, 6.02, ZC-.1], [2*CW+.1, .12, .32], BL)]
    if v == 2:
        L_ = math.hypot(CW+.2, .80); a = math.degrees(math.atan2(.80, CW+.2))
        wood += [grp("rakes", [box("r", [(CW+.2)/2, 6.45, ZC-.06], [L_+.10, .16, .46], BL, rotate=[0, 0, -a])], mirror="x"),
                 box("ped_base", [0, 6.02, ZC-.05], [2*CW+.46, .14, .50], BL2), box("ped_cap", [0, 6.86, ZC-.06], [.22, .10, .46], BL)]
    else:
        walls.pop(3)
        walls.append(box("block", [0, 6.3, ZC-.3], [2.6, .50, .55], WL)); wood.append(box("block_cap", [0, 6.6, ZC-.3], [2.8, .12, .72], BL))
    # ---- police badge on the gable
    badge = [grp("shield", [ext("plate", [(-.30, 6.55), (.30, 6.55), (.30, 6.30), (.20, 6.14), (0, 6.03), (-.20, 6.14), (-.30, 6.30)], ZC-.04, ZC+.07, BL2, axis="z", soft=.015),
                            grp("star", [ext(f"p{i}", [(math.sin(math.radians(72*i))*.17, math.cos(math.radians(72*i))*.17), (math.sin(math.radians(72*i+90))*.055, math.cos(math.radians(72*i+90))*.055),
                                                  (math.sin(math.radians(72*i-90))*.055, math.cos(math.radians(72*i-90))*.055)], -.025, .025, "#e8bd45", axis="z") for i in range(5)], at=[0, 6.31, ZC+.08])])]
    # ---- porch: canopy on columns, pedestals, steps
    ZP = 2.55
    stone = [box("canopy_slab", [0, 2.95, (ZC+ZP)/2+.08], [3.50, .14, ZP-ZC+.20], WL), ]
    wood += [box("canopy_edge", [0, 3.12, (ZC+ZP)/2+.08], [3.70, .22, ZP-ZC+.32], BL), box("canopy_lip", [0, 3.25, (ZC+ZP)/2+.08], [3.80, .07, ZP-ZC+.40], BL2)]
    if v == 2:
        stone += [grp("column", [lathe("shaft", [0, 1.98, 0], [[.17, -.76], [.155, -.3], [.135, .66], [.14, .74]], "#efebe0"), box("cap", [0, .84, 0], [.38, .12, .38], "#efebe0"),
                                 cyl("ring", [0, .73, 0], .17, .06, "#efebe0"), cyl("base", [0, -.74, 0], .20, .10, "#efebe0"),
                                 box("ped", [0, -1.14, 0], [.50, .72, .50], PL, round=.04), box("ped_cap", [0, -.79, 0], [.58, .09, .58], ST),
                                 box("foot", [0, -1.70, 0], [.58, .40, .58], PL2, round=.04)], at=[1.55, 0, ZP-.22], mirror="x")]
        stone[-1]["at"] = [1.55, 1.98, ZP-.22]
        for c_ in stone[-1]["children"]:
            if c_["name"] == "shaft": c_["at"] = [0, 0, 0]
    else:
        stone += [grp("strut", [rod("s", (1.55, 2.25, ZC), (1.55, 2.9, ZP-.15), .06, BL2), box("plate", [1.55, 2.22, ZC+.03], [.20, .24, .08], BL2)], mirror="x")]
    stone += [grp("steps", [box(f"step{i}", [0, .1+i*.2, (ZC+2.95-i*.28)/2], [2.66-i*.04, .20, 2.95-i*.28-ZC+.04], ST if i % 2 == 0 else "#d6d1c6", round=.06) for i in range(4)]),
              grp("cheeks", [box("c", [1.50, .30, 2.45], [.36, .60, 1.0], PL, round=.05), box("cc", [1.50, .63, 2.45], [.44, .10, 1.08], ST)], mirror="x"),
              box("pavement", [0, .05, 2.35], [8.6, .10, 1.5], "#aba79f", round=.05),
              box("slab_joints", [0, .05, 2.35], [.02, .2, 1.6], PL2, mode="seam", blend=.016, repeat=lin(6, 1, 1, 1.4, 0, 0))]
    stone += [grp("side_panel", [box("p", [1.15, 1.95, ZC+.01], [.42, 1.9, .06], "#efebe0", round=.1), box("g", [1.15, 2.2, ZC+.04], [.20, .60, .05], BL)], mirror="x")]
    # ---- double doors with a fanlight
    door = [grp("leaf", [box("l", [.36, 1.60, ZC-.14], [.70, 1.58, .09], BL), box("lc", [.36, 1.92, ZC-.09], [.36, .62, .08], BL2, mode="sub"), box("low", [.36, 1.22, ZC-.09], [.46, .50, .03], BL2, round=.2),
                         box("glz", [.36, 1.92, ZC-.14], [.38, .64, .03], "#8ea3b4"), box("handle", [.08, 1.65, ZC-.07], [.05, .26, .06], "#d9b451", round=.6)], mirror="x")]
    wood += [grp("door_frame", [box("o", [0, 1.85, ZC-.02], [1.66, 2.18, .14], BL2), box("i", [0, 1.83, ZC], [1.46, 2.06, .6], BL2, mode="sub")]), box("transom", [0, 2.43, ZC-.12], [1.5, .10, .10], BL2),
             box("fan_bar", [0, 2.66, ZC-.12], [.06, .42, .08], BL2)]
    glass.append(box("fanlight", [0, 2.66, ZC-.16], [1.46, .42, .03], "#667d8e"))
    # ---- blue lamps
    post = [grp("lamp_iron", [box("back", [1.15, 2.95-.20, ZC+.05], [.14, .20, .10], "#33353c"), box("arm", [1.15, 2.72, ZC+.16], [.05, .05, .22], "#33353c"),
                              box("cap", [1.15, 2.86, ZC+.26], [.24, .07, .24], "#33353c", round=.3), box("cup", [1.15, 2.56, ZC+.26], [.17, .06, .17], "#33353c", round=.3)], mirror="x")]
    lamp = [ball("glow", [1.15, 2.71, ZC+.26], [.22, .28, .22], "#4b86e0", mirror="x")]
    bushes = [grp(f"bush{i}", [ball("a", [0, .30, 0], [.66, .50, .52], "#4d7a3a"), ball("b", [.28, .24, .08], [.46, .38, .40], "#5c8c42"), ball("c", [-.27, .23, .06], [.44, .36, .40], "#416b33"),
                               ball("d", [.08, .48, .05], [.34, .26, .34], "#5c8c42"), box("tub", [0, .12, 0], [.98, .14, .52], PL2, round=.15)], at=[x, .02, 1.75]) for i, x in enumerate((-3.45, -2.4, 2.4, 3.45))]
    t = tags(D, hollow=("Brick",), parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": [0, 1.6, ZC-.14], "axis": [1, 0, 0]}})
    t["layers"]["Concrete"] = {"material": "concrete", "hollow": True}; t["layers"]["Leaves"] = {"material": "plant"}
    write(D, f"c0{v}", "Police station: " + ("white" if v == 2 else "red") + " painted brick, two floors of blue sash windows, blue bands and cornice, gable with a shield and star, porch over blue double doors, steps, blue lamps, bushes.",
          t, [L("Brick", walls, .85), L("Concrete", stone, .8), L("Lumber", wood, .6), L("Wood_door", door, .55), L("Clear_glass", glass, .1),
              L("Steel_sign", badge, .35, .5), L("Steel_post", post, .4, .7), L("Clear_glass_lamp", lamp, .2), L("Leaves", bushes, .9)])

def bookstore(v):
    D = "everyday/architecture/buildings/bookstore"
    BR, MO, ST, ST2, GR, GR2, WD = "#a8543c", "#c9a48c", "#d9d0bb", "#b5aa92", "#2e5f50", "#21473b", "#7a5232"
    if v == 3: GR, GR2, BR, MO = "#2e456e", "#202f4d", "#bf8a5c", "#dbc4a4"
    HW, ZB, ZF = 2.95, -2.6, 1.6
    holes, trimst, frames, glass = [], [], [], []
    n = 0
    def W_(x, y, z, yaw, w=.80, h=1.34):
        nonlocal n; n += 1
        window(n, x, y, z, yaw, w, h, trimst, frames, glass, holes, "#6f3325", "#3d423f", bars=0 if v == 2 else 1)
    for x in (-1.75, 0, 1.75): W_(x, 4.55, ZF, 0)
    for x in (-1.6, 1.6): W_(x, 4.55, ZB, 180); W_(x, 1.9, ZB, 180, h=1.2)
    for z in (-1.5, .2): W_(HW, 4.55, z, 90); W_(-HW, 4.55, z, -90)
    W_(HW, 1.9, -.65, 90, h=1.2); W_(-HW, 1.9, -.65, -90, h=1.2)
    shop = [box("shop_hole", [s*1.60, 1.56, ZF-.25], [1.78, 2.50, 1.0], "#5d3d28", mode="sub") for s in (-1, 1)] + [box("entry_hole", [0, 1.40, ZF-.2], [1.16, 2.40, .9], "#5d3d28", mode="sub")]
    body = [box("main", [0, 2.99, (ZB+ZF)/2], [2*HW, 5.98, ZF-ZB], BR),
            box("courses", [0, 2.99, -.5], [8, .016, 6], MO, mode="seam", blend=.012, repeat=lin(1, 40, 1, 0, .145, 0)),
            grp("windows", holes, mode="sub"), *shop]
    walls = [grp("walls", body)] + trimst
    stone = [grp("string", [box("f", [0, 3.02, ZF+.05], [2*HW+.12, .14, .14], ST), box("b", [0, 3.02, ZB-.05], [2*HW+.12, .14, .14], ST2)]),
             grp("frieze", [box("m", [0, 5.93, (ZB+ZF)/2], [2*HW+.10, .56, ZF-ZB+.10], ST), box("panel", [0, 5.93, ZF+.06], [1.45, .28, .06], ST2, mode="sub", repeat=lin(3, 1, 1, 1.75, 0, 0))]),
             box("bed_mould", [0, 5.67, (ZB+ZF)/2], [2*HW+.22, .09, ZF-ZB+.22], ST2), box("cornice", [0, 6.27, (ZB+ZF)/2+.04], [2*HW+.40, .16, ZF-ZB+.40], ST, round=.2),
             box("cornice_top", [0, 6.39, (ZB+ZF)/2+.04], [2*HW+.50, .09, ZF-ZB+.50], ST2, round=.1),
             box("parapet", [0, 6.48, (ZB+ZF)/2], [2*HW-.2, .12, ZF-ZB-.2], "#8c857a"),
             grp("brackets", [box("top", [0, .12, .06], [.20, .30, .18], ST), box("mid", [0, -.10, .02], [.16, .24, .12], ST), box("drop", [0, -.27, 0], [.12, .12, .10], ST2, round=.6),
                              box("flute", [0, .08, .16], [.035, .34, .04], ST2, mode="sub")], at=[0, 5.98, ZF+.10], repeat=lin(4, 1, 1, 1.86, 0, 0)),
             box("pavement", [0, .06, ZF+.30], [7.3, .12, 1.3], "#b4b0a8", round=.05),
             box("slab_joints", [0, .06, ZF+.3], [.02, .2, 1.4], "#8d8980", mode="seam", blend=.016, repeat=lin(4, 1, 1, 1.75, 0, 0))]
    # ---- shopfront joinery
    wood = list(frames)
    front = [grp("posts", [box("end", [2.55, 1.45, ZF+.04], [.14, 2.66, .16], GR), box("jamb", [.66, 1.45, ZF+.04], [.14, 2.66, .16], GR)], mirror="x"),
             box("fascia", [0, 2.83, ZF+.03], [5.22, .22, .14], GR2)]
    for s_ in (-1, 1):
        front.append(grp(f"bay{int(s_ > 0)}", [box("bulk", [0, .40, .02], [1.80, .58, .14], GR), box("panel", [0, .40, .09], [1.46, .34, .05], GR2, mode="sub"), box("raised", [0, .40, .05], [1.30, .22, .04], GR, round=.1),
                                               box("sill", [0, .72, .06], [1.84, .09, .22], GR2), box("head", [0, 2.68, .02], [1.80, .10, .12], GR2),
                                               box("stile", [.86, 1.7, .02], [.07, 2.0, .10], GR2, mirror="x")], at=[s_*1.60, 0, ZF]))
    wood += front
    # recessed entry: splayed green returns, a glazed door
    wood += [grp("returns", [box("r", [.57, 1.42, ZF-.28], [.09, 2.44, .62], GR2)], mirror="x"), box("lintel", [0, 2.47, ZF-.55], [1.14, .30, .10], GR),
             box("entry_floor", [0, .14, ZF-.3], [1.18, .06, .66], WD)]
    door = [grp("leaf", [grp("panel", [box("o", [0, 1.25, 0], [.98, 2.18, .09], GR), box("i", [0, 1.46, 0], [.70, 1.52, .4], GR2, mode="sub")]),
                         box("low", [0, .45, .05], [.66, .32, .04], GR2, round=.2), box("bar", [0, 1.46, 0], [.72, .05, .05], GR), box("handle", [.38, 1.18, .07], [.05, .24, .06], "#d9b451", round=.6)],
                 at=[0, 0, ZF-.56])]
    glass.append(box("door_glass", [0, 1.46, ZF-.58], [.72, 1.54, .02], "#c8a770"))
    wood.append(grp("jambs", [box("j", [.54, 1.32, ZF-.56], [.10, 2.32, .14], GR2)], mirror="x"))
    # ---- shelves and books in the two display windows
    card, paper = [], []
    cols = ["#a8382e", "#e3d3a4", "#2f5d86", "#3f6b45", "#c9822f", "#6d3f70", "#d8cdb5", "#7a3b28", "#35495e", "#b5a040"]
    import random
    rng = random.Random(9 if v == 2 else 23)
    back = ZF-.62
    for s_ in (-1, 1):
        x0 = s_*1.60
        wood.append(grp(f"case{int(s_ > 0)}", [box("back", [x0, 1.70, back-.10], [1.80, 2.10, .08], "#c89a5e"),
                                               box("shelf", [x0, 1.595, back+.08], [1.76, .06, .34], WD, repeat=lin(1, 4, 1, 0, .43, 0))]))
        for row in range(4):
            y = .98+row*.43; x = x0-.80; i = 0
            while x < x0+.74:
                w = rng.uniform(.075, .135); h = rng.uniform(.25, .34)
                if rng.random() < .09: x += .10; continue
                face = rng.random() < .08
                if face: w = .26
                (card if i % 4 else paper).append(box(f"b{int(s_>0)}_{row}_{i}", [x+w/2, y+h/2-.005, back+.10+rng.uniform(-.03, .03)], [w-.008, h, .22 if not face else .06], rng.choice(cols), round=.12))
                x += w; i += 1
    # ---- awning: sloped green cloth with a hanging valance
    awn = [ext("canvas", [(ZF, 3.14), (ZF, 3.02), (ZF+.78, 2.62), (ZF+.86, 2.68), (ZF+.10, 3.14)], -2.78, 2.78, GR, soft=.02),
           box("valance", [0, 2.54, ZF+.83], [5.56, .26, .07], GR2, round=.15),
           grp("ends", [ext("e", [(ZF, 3.07), (ZF, 2.48), (ZF+.84, 2.46), (ZF+.84, 2.67)], 2.71, 2.78, GR2, soft=.012)], mirror="x")]
    if v == 3:   # a row of giant books standing over the awning
        x = -1.6
        for i, (w, h, c) in enumerate([(.30, .62, "#a8382e"), (.24, .72, "#2f5d86"), (.34, .56, "#c9822f"), (.22, .66, "#3f6b45"), (.38, .60, "#e3d3a4"), (.26, .70, "#6d3f70"), (.30, .54, "#7a3b28"), (.34, .66, "#35495e")]):
            card.append(grp(f"big{i}", [box("cover", [0, h/2, 0], [w-.02, h, .40], c, round=.1), box("band", [0, h*.78, .02], [w+.02, .06, .40], "#e8c766"), box("band2", [0, h*.20, .02], [w+.02, .06, .40], "#e8c766")], at=[x+w/2, 3.20, ZF+.16]))
            x += w+.02
        stone.append(box("book_ledge", [(-1.6+x)/2, 3.16, ZF+.18], [x+1.6+.14, .10, .46], ST))
    t = tags(D, hollow=("Brick",), parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": [0, 1.25, round(ZF-.56, 3)], "axis": [1, 0, 0]}})
    t["layers"]["Concrete"] = {"material": "concrete", "hollow": True}; t["layers"]["Cloth"] = {"material": "cloth"}
    write(D, f"c0{v}", "Bookstore: narrow " + ("red" if v == 2 else "tan") + " brick shop, bracketed cornice, three sash windows, a " + ("green" if v == 2 else "blue") + " awning over two display windows full of books and a recessed glazed door" + ("." if v == 2 else ", giant books over the awning."),
          t, [L("Brick", walls, .85), L("Concrete", stone, .8), L("Lumber", wood, .6), L("Wood_door", door, .55), L("Clear_glass", glass, .1),
              L("Cardboard", card, .8), L("Paper", paper, .85), L("Cloth", awn, .9)])


# ================================================================= swimming pool
def swimming_pool(v):
    D = "everyday/props/garden/swimming_pool"
    LN, LN2, HI, RIM, RIM2, SV, SV2, WD, WD2 = "#3f97d6", "#5fb4e6", "#bfe6f7", "#efeade", "#d3cdbd", "#b9c0c8", "#8b929c", "#c99b66", "#9d7245"
    if v == 3: LN, LN2 = "#2fa9b4", "#64c9cc"
    HX, HZ, H = 2.90, 1.90, 1.05
    rr = .08 if v == 2 else .9
    def ring_(n, hx, hz, w, y0, y1, c, r, **k):
        return grp(n, [box("o", [0, (y0+y1)/2, 0], [2*hx, y1-y0, 2*hz], c, round=r), box("i", [0, (y0+y1)/2, 0], [2*(hx-w), (y1-y0)+.4, 2*(hz-w)], c, round=r, mode="sub")], **k)
    liner = [ring_("wall", HX, HZ, .10, 0, H, LN, rr), box("floor", [0, .045, 0], [2*HX-.12, .09, 2*HZ-.12], LN2, round=rr*.5)]
    hexd = .60; sx, sz = hexd*1.5, hexd*.866
    liner += [grp(f"hex{j}", [S("polygon", "h", [0, 0, 0], [hexd, .06, hexd], HI, points=6)], at=[ox, .085, oz], mode="seam", blend=.026, repeat=lin(6, 1, 7, sx, 0, sz))
              for j, (ox, oz) in enumerate(((0, 0),))]
    liner += [grp("hex_b", [S("polygon", "h", [0, 0, 0], [hexd, .06, hexd], HI, points=6)], at=[sx/2, .085, sz/2], mode="seam", blend=.026, repeat=lin(5, 1, 6, sx, 0, sz)),
              ring_("water_line", HX-.085, HZ-.085, .05, .80, .84, HI, rr, mode="seam", blend=.012),
              grp("ribs", [box("r", [0, .5, 0], [.014, .9, 4.2], LN2)], mode="seam", blend=.012, repeat=lin(7, 1, 1, .80, 0, 0))]
    rim = [ring_("coping", HX+.12, HZ+.12, .34, H-.02, H+.11, RIM, rr), ring_("lip", HX+.06, HZ+.06, .20, H-.07, H, RIM2, rr),
           grp("joints", [box("j", [0, H+.1, 0], [.014, .1, 5], RIM2)], mode="seam", blend=.014, repeat=lin(4, 1, 1, 1.45, 0, 0))]
    steel = [ring_("bottom_rail", HX+.02, HZ+.02, .09, .02, .09, SV2, rr)]
    def strut(n, at, yaw):
        return on(n, at[0], 0, at[1], yaw, [rod("leg", (0, H-.04, .03), (0, .05, .36), .035, SV), box("foot", [0, .03, .36], [.20, .06, .16], SV, round=.3),
                                           box("tie", [0, .05, .18], [.06, .05, .38], SV2), box("clip", [0, H-.07, .05], [.11, .10, .10], SV2, round=.2)])
    xs = [-2.45+i*.98 for i in range(6)]; zs = [-1.15, 0, 1.15]
    k = 0
    for x in xs:
        steel.append(strut(f"s{k}", (x, HZ), 0)); k += 1
        if abs(x-1.90) > .7: steel.append(strut(f"s{k}", (x, -HZ), 180)); k += 1
    for z in zs:
        steel.append(strut(f"s{k}", (HX, z), 90)); k += 1
        steel.append(strut(f"s{k}", (-HX, z), -90)); k += 1
    LX = 1.90
    steel += [grp("ladder", [tube("rail", [(.27, .12, -HZ+.36), (.27, H+.55, -HZ+.22), (.27, H+.78, -HZ+.02), (.27, H+.72, -HZ-.22), (.27, H+.12, -HZ-.34)], .032, SV)], at=[LX, 0, 0]),
              grp("ladder2", [tube("rail", [(-.27, .12, -HZ+.36), (-.27, H+.55, -HZ+.22), (-.27, H+.78, -HZ+.02), (-.27, H+.72, -HZ-.22), (-.27, H+.12, -HZ-.34)], .032, SV)], at=[LX, 0, 0]),
              grp("treads", [box(f"t{i}", [LX, .30+i*.27, -HZ+.355-i*.033], [.54, .045, .15], SV, round=.3) for i in range(4)])]
    wood = [box("deck", [LX, H+.13, -HZ-.36], [.95, .10, .62], WD, round=.12), box("planks", [LX, H+.19, -HZ-.36], [1.1, .05, .016], WD2, mode="seam", blend=.014, repeat=lin(1, 1, 3, 0, 0, .15)),
            grp("legs", [box("l", [.38, (H+.1)/2, 0], [.10, H+.1, .10], WD2, round=.1)], at=[LX, 0, -HZ-.55], mirror=None) if False else
            grp("legs", [box(f"l{i}", [LX+x, (H+.1)/2, -HZ-.57], [.10, H+.1, .10], WD2, round=.1) for i, x in enumerate((-.38, .38))]+[box("brace", [LX, .5, -HZ-.57], [.86, .09, .06], WD2)])]
    extra = []
    if v == 3:
        cols = ["#e24a3b", "#f2f0ea", "#f2c230", "#f2f0ea", "#2f6fc4", "#f2f0ea"]
        extra = [grp("ball", [ball("b", [0, 0, 0], .62, "#f2f0ea")]+[grp(f"gore{i}", [ball("s", [0, 0, 0], .626, cols[i]), box("w", [0, 0, .4], [.8, .8, .8], cols[i], mode="intersect"),
                              box("w2", [0, 0, .4], [.8, .8, .8], cols[i], rotate=[0, 60, 0], mode="intersect")], rotate=[0, 120*j, 0]) for j, i in enumerate((0, 2, 4))], at=[-1.5, .39, .5])]
    t = tags(D, sockets={"water": {"for": "water", "at": [0, .84, 0], "size": 3.6}})
    t["layers"] = {"Plastic": {"material": "plastic", "hollow": True}, "Plastic_rim": {"material": "plastic", "hollow": True}, "Steel": {"material": "steel", "hollow": True}, "Lumber": {"material": "lumber"}}
    if v == 3: t["layers"]["Plastic_ball"] = {"material": "plastic", "hollow": True}; t["parts"] = {"ball": {"layers": ["Plastic_ball"], "joint": "loose"}}
    write(D, f"c0{v}", "Frame swimming pool, empty (the game draws the water): blue liner with a hexagon print, cream coping, slanted steel legs with foot plates all round, a ladder with arched rails and a small wooden step deck.",
          t, [L("Plastic", liner, .3), L("Plastic_rim", rim, .5), L("Steel", steel, .35, .8), L("Lumber", wood, .7)] + ([L("Plastic_ball", extra, .3)] if extra else []))


# ================================================================= dumpster
def dumpster(v):
    D = "everyday/props/garden/dumpster"
    G, G2, G3, RU, LID, LID2, ST, BK = "#4b8c66", "#376b4d", "#5a9c75", "#7d5a38", "#3a3c40", "#4b4e53", "#70757c", "#1d1e21"
    if v == 3: G, G2, G3 = "#2f5f9e", "#234a7d", "#3d70b2"
    HW = .97
    prof = [(-.66, .24), (.60, .24), (.70, 1.21), (-.70, 1.47)]
    body = [ext("tub", prof, -HW, HW, G, soft=.035),
            ext("inside", [(-.62, .30), (.555, .30), (.645, 1.9), (-.65, 1.9)], -HW+.05, HW-.05, G2, mode="sub", soft=.02)]
    zfront = lambda y: .60+(y-.24)*.103
    steel = [grp("shell", body)]
    for i, y in enumerate((.56, .90)):
        steel.append(grp(f"rib{i}", [box("r", [0, 0, 0], [2*HW-.14, .085, .07], G3, round=.4), box("shadow", [0, -.06, -.012], [2*HW-.14, .03, .05], G2)], at=[0, y, zfront(y)+.008], rotate=[5.9, 0, 0]))
    ang = math.degrees(math.atan2(.26, 1.40))
    steel += [grp("front_lip", [box("l", [0, 0, 0], [2*HW+.06, .11, .09], G3, round=.3)], at=[0, 1.165, .695], rotate=[5.9, 0, 0]),
              box("back_lip", [0, 1.45, -.70], [2*HW+.06, .09, .08], G3, round=.3),
              grp("side_lips", [box("l", [HW+.012, 1.335, 0], [.075, .09, 1.45], G3, round=.25, rotate=[ang, 0, 0])], mirror="x"),
              grp("corner_posts", [box("f", [HW-.02, .72, .62], [.085, .97, .085], G3, round=.3, rotate=[5.9, 0, 0]), box("b", [HW-.02, .84, -.655], [.085, 1.22, .085], G3, round=.3, rotate=[-2, 0, 0])], mirror="x"),
              grp("pockets", [grp("sleeve", [box("o", [0, 0, 0], [.19, .23, .92], G, round=.1), box("i", [.008, -.004, 0], [.12, .15, 1.2], BK, mode="sub")], at=[HW+.085, .93, -.02]),
                              box("flange", [HW+.02, 1.07, -.02], [.06, .09, .70], G2, round=.2),
                              rod("gus_f", (HW+.01, .62, .30), (HW+.12, .84, .30), .03, G2), rod("gus_b", (HW+.01, .62, -.34), (HW+.12, .84, -.34), .03, G2),
                              box("lug", [HW+.09, 1.07, .26], [.09, .08, .13], G2, round=.3), box("lug2", [HW+.09, 1.07, -.30], [.09, .08, .13], G2, round=.3)], mirror="x"),
              grp("grips", [grp("g", [box("o", [0, 0, 0], [.13, .36, .10], G2, round=.35), box("i", [0, 0, .02], [.055, .24, .3], BK, mode="sub", round=.3)], at=[HW-.015, .90, .69])], mirror="x"),
              grp("hinge_ears", [box("e", [x, 1.51, -.72], [.07, .10, .08], G2, round=.3) for x in (.08, .90)], mirror="x"),
              cyl("hinge_rod", [0, 1.53, -.71], .025, 1.94, ST, axis="x"),
              cyl("drain", [.6, .30, .60], .05, .06, G2, axis="z", round=.3)]
    rng_spots = [(-.80, .30, .10, .06), (-.55, .27, .18, .05), (.15, .28, .09, .08), (.66, .31, .15, .07), (.86, .27, .08, .05), (-.30, .26, .12, .03)]
    steel.append(grp("rust", [ball(f"r{i}", [x, y, zfront(y)], [w*1.4, h*1.4, .03], RU) for i, (x, y, w, h) in enumerate(rng_spots)]
                     + [ball(f"side{i}", [s_*HW, y, z], [.03, h, w], RU) for i, (s_, y, z, h, w) in enumerate([(1, .30, .2, .09, .22), (1, .28, -.4, .07, .16), (-1, .31, .1, .10, .25), (-1, .28, -.3, .06, .14)])], mode="seam", blend=.004) if False else
                 box("floor_band", [0, .255, -.02], [2*HW+.012, .05, 1.285], RU, round=.3))
    wheels = []
    for i, (x, z) in enumerate(((.80, .48), (-.80, .48), (.80, -.52), (-.80, -.52))):
        steel.append(grp(f"caster{i}", [box("plate", [0, .235, 0], [.20, .035, .18], ST), cyl("swivel", [0, .205, 0], .055, .05, ST),
                                        box("fork", [0, .15, 0], [.035, .12, .11], ST, round=.2, mirror=None) if False else box("fork", [.048, .15, 0], [.025, .13, .10], ST, round=.25, mirror="x"),
                                        cyl("axle", [0, .11, 0], .022, .15, ST, axis="x")], at=[x, 0, z]))
        wheels.append(grp(f"wheel{i}", [cyl("tyre", [0, 0, 0], .11, .07, BK, axis="x", round=.35), cyl("cap", [0, 0, 0], .05, .08, "#55585e", axis="x", round=.4)], at=[x, .11, z]))
    # ---- two ribbed lids hinged at the back
    lid = []
    for s_ in (-1, 1):
        x = s_*.49
        if v == 2:
            kids = [box("plate", [0, .035, .73], [.95, .055, 1.45], LID, round=.25), box("front_lip", [0, .0, 1.45], [.95, .09, .055], LID, round=.3)]
            kids += [box(f"rib{i}", [-.36+i*.18, .07, .73], [.085, .06, 1.34], LID2, round=.6) for i in range(5)]
        else:
            kids = [grp("dome", [cyl("o", [0, -1.60, 0], 1.72, .95, LID, axis="x"), box("clip", [0, .5, 0], [1, 1.0, 1.46], LID, mode="intersect"),
                                 cyl("under", [0, -1.60, 0], 1.66, 1.1, LID, axis="x", mode="sub")], at=[0, -.0, .73]),
                    grp("ribs", [cyl("o", [0, -1.60, 0], 1.745, .07, LID2, axis="x"), cyl("i", [0, -1.60, 0], 1.70, .2, LID2, axis="x", mode="sub"), box("clip", [0, .5, 0], [.2, 1.0, 1.38], LID2, mode="intersect")],
                        at=[0, 0, .73], repeat=lin(4, 1, 1, .24, 0, 0))]
        lid.append(grp(f"lid{int(s_ > 0)}", kids+[box("handle", [0, .05, 1.47], [.30, .05, .07], BK, round=.5)], at=[x, 1.52, -.71], rotate=[ang, 0, 0]))
    t = tags(D, hollow=("Steel", "Plastic_lid"), parts={"lid": {"layers": ["Plastic_lid"], "joint": "hinge", "pivot": [0, 1.53, -.71], "axis": [1, 0, 0]}})
    write(D, f"c0{v}", "Front-load dumpster: tapered green steel tub, two stiffening ribs, rim lips, fork pockets on both sides, corner hand grips, two " + ("flat ribbed" if v == 2 else "domed") + " black lids sloping to the front, four casters.",
          t, [L("Steel", steel, .55, .5), L("Plastic_lid", lid, .55), L("Rubber", wheels, .85)])


# ================================================================= parachute
def parachute(v):
    D = "everyday/props/toys/parachute"
    RD, WH, LINE, STR = "#d8432f", "#f1eee6", "#dedbd2", "#4a4c53"
    if v == 3: RD, WH, LINE = "#6d7a45", "#b7ae85", "#c2b48c"
    N = 14 if v == 2 else 10
    Y0, R, H = 1.64, 1.13, .96
    if v == 3: Y0, H = 1.76, .84
    half = 180/N; d = .25
    ROOTY = .46 if v == 2 else .60
    cloth, rope_ = [], []
    for i in range(N):
        c = RD if i % 2 == 0 else WH
        def shell(t, **k):
            return ball("o" if not t else "i", [0, Y0, d], [2*(R-d-t), 2*(H-t), 2*(R-d-t)], c, **k)
        hw = [box(f"w{j}", [2.0*sx*math.cos(math.radians(half)), Y0, 2.0*math.sin(math.radians(half))], [4, 4, 4], c, rotate=[0, a, 0], mode="intersect")
              for j, (sx, a) in enumerate(((-1, 180+half), (1, -half)))]
        chord = R*math.sin(math.radians(half))
        cloth.append(grp(f"gore{i}", [shell(0), shell(.035, mode="sub"), *hw,
                                      box("rim", [0, Y0+2, 0], [5, 4, 5], c, mode="intersect"),
                                      cyl("scallop", [0, Y0-.04, R], chord*.74, .8, c, axis="z", mode="sub")], rotate=[0, 2*half*i, 0]))
        a = math.radians(2*half*i+half)
        # hem point on the seam between two gores
        ch = math.cos(math.radians(half)); ss = math.sin(math.radians(half))
        rs = d*ch+math.sqrt((R-d)**2-(d*ss)**2)
        p0 = (round((rs-.02)*math.sin(a), 4), Y0+.025, round((rs-.02)*math.cos(a), 4))
        end = (.085 if p0[0] > 0 else -.085, ROOTY, 0)
        rope_.append(rod(f"line{i}", p0, end, .017, LINE))
    cloth.append(grp("vent", [cyl("o", [0, 0, 0], .15, .05, RD, round=.3), cyl("i", [0, 0, 0], .07, .2, RD, mode="sub")], at=[0, Y0+H-.012, 0]))
    cloth.append(cyl("cap", [0, Y0+H-.028, 0], .10, .025, WH, round=.3))
    steel, extra = [], []
    if v == 2:
        rope_.append(grp("confluence", [tube("bar", [(-.085, ROOTY, 0), (.085, ROOTY, 0)], .014, "#c4553f")]))
        for s_ in (-1, 1):
            x = s_*.085
            cloth.append(box(f"riser{int(s_ > 0)}", [x, .27, 0], [.04, .40, .022], STR, round=.2))
            steel += [grp(f"snap{int(s_ > 0)}", [box("link", [0, .455, 0], [.055, .05, .04], "#aeb3ba", round=.4),
                                                  box("buckle", [0, .17, 0], [.07, .075, .045], "#aeb3ba", round=.3),
                                                  grp("loop", [box("o", [0, .055, 0], [.075, .11, .032], "#4a4d54", round=.5), box("i", [0, .055, 0], [.033, .065, .2], "#4a4d54", round=.5, mode="sub")])], at=[x, 0, 0])]
    else:
        WD, WD2 = "#b9874f", "#8d6136"
        extra = [grp("crate", [box("core", [0, .22, 0], [.56, .40, .50], WD2), grp("boards", [box("b", [0, .22, 0], [.585, .40, .525], WD, round=.04), box("gap", [0, .22, 0], [1, .016, 1], WD2, mode="seam", blend=.016, repeat=lin(1, 3, 1, 0, .13, 0))]),
                               grp("posts", [box("p", [.275, .22, .245], [.07, .44, .07], WD2, round=.12)], mirror="xz"),
                               grp("top_rim", [box("f", [0, .42, .245], [.60, .05, .08], WD2, round=.12)], mirror="z"),
                               grp("top_side", [box("s", [.275, .42, 0], [.08, .05, .52], WD2, round=.12)], mirror="x")])]
        cloth += [grp("straps", [box("s", [.17, .23, 0], [.05, .47, .565], STR, round=.1)], mirror="x")]
        rope_.append(grp("bridle", [tube("b", [(sx*.17, .45, sz*.20), (sx*.085, ROOTY, 0)], .014, STR) for sx in (-1, 1) for sz in (-1, 1)]+[tube("bar", [(-.085, ROOTY, 0), (.085, ROOTY, 0)], .016, STR)]))
        steel = [grp("buckles", [box("b", [.17, .457, .12], [.075, .03, .07], "#aeb3ba", round=.3)], mirror="x")]
    t = tags(D)
    t["layers"] = {"Cloth": {"material": "cloth", "hollow": True}, "Rope": {"material": "rope"}, "Steel": {"material": "steel", "hollow": True}}
    if extra: t["layers"]["Lumber"] = {"material": "lumber", "hollow": True}
    write(D, f"c0{v}", f"Open parachute standing on its lines: a puffed dome of {N} two-colour gores with a scalloped hem and top vent, a line from every seam down to " + ("two risers with buckles." if v == 2 else "a strapped supply crate."),
          t, [L("Cloth", cloth, .85), L("Rope", rope_, .8), L("Steel", steel, .35, .8)] + ([L("Lumber", extra, .75)] if extra else []))


# ================================================================= snowboard
def snowboard(v):
    D = "everyday/props/toys/snowboard"
    EDGE, TOP, B1, B2, BK, BK2, SV = "#7d838d", "#30343f", "#2fa8e8", "#8fdcf8", "#383b44", "#585d69", "#aab0b8"
    if v == 3: TOP, B1, B2, EDGE = "#efe9dc", "#d8452f", "#f0a23a", "#6b4a35"
    W = .150
    mid = [(-W*.93, -.34), (-W*.89, 0), (-W*.93, .34), (W*.93, .34), (W*.89, 0), (W*.93, -.34)]
    # one end, z from 0 at its start: waist widening, then the round tip
    seg1 = [(-W*.93, 0), (W*.93, 0), (W, .24), (-W, .24)]
    seg2 = [(-W, 0), (W, 0), (W*.98, .07), (-W*.98, .07)]
    seg3 = [(-W*.98, 0), (W*.98, 0), (W*.88, .065), (W*.62, .115), (W*.25, .14), (-W*.25, .14), (-W*.62, .115), (-W*.88, .065)]
    def board(n, y0, y1, g, c, soft):
        def piece(nm, pts, z, y, pitch):
            pl = [(x*(1-g/W), zz) for x, zz in pts]
            return grp(nm, [ext("p", pl, y0, y1, c, axis="y", soft=soft)], at=[0, y, z], rotate=[-pitch, 0, 0])
        a1, a2 = math.radians(9), math.radians(21)
        z1, y1_ = .575, 0
        z2, y2 = z1+.07*math.cos(a1), .07*math.sin(a1)
        end = [piece("nose_a", seg2, z1-.004, 0, 9), piece("nose_b", seg3, z2-.004, y2-.001, 21)]
        return grp(n, [box("waist", [0, (y0+y1)/2, 0], [2*W, y1-y0, 1], c)] and
                   [ext("mid", [(x*(1-g/W), z) for x, z in mid], y0, y1, c, axis="y", soft=soft),
                    grp("nose", [piece("flare", seg1, .336, 0, 0)]+end),
                    grp("tail", [grp("turn", [piece("flare", seg1, .336, 0, 0)]+end, rotate=[0, 180, 0])])])
    core = [board("core", 0, .026, 0, EDGE, .006)]
    top = [board("sheet", .022, .031, .007, TOP, .002)]
    def shard(n, pts, c, h=.0345):
        return ext(n, pts, .028, h, c, axis="y", soft=.001)
    if v == 2:
        art = [[(-.137, -.56), (-.04, -.50), (.137, -.30), (.02, -.36)], [(.137, -.57), (.04, -.45), (-.12, -.36), (.01, -.50)], [(-.136, -.34), (.06, -.22), (-.136, -.20)],
               [(.136, -.24), (.136, -.08), (-.03, -.17)], [(-.135, -.12), (.10, .02), (-.135, .03)], [(.135, .00), (.135, .13), (-.02, .07)], [(-.135, .10), (.05, .19), (-.135, .26)],
               [(.137, .16), (.137, .34), (-.04, .27)], [(-.137, .36), (.11, .55), (.03, .56), (-.137, .44)], [(.137, .39), (.137, .46), (-.11, .565), (-.08, .50)],
               [(-.135, -.50), (-.135, -.40), (.135, -.14), (.135, -.19)], [(.135, -.02), (-.135, .12), (-.135, .17), (.135, .05)], [(-.03, .20), (.135, .31), (-.135, .34)], [(-.12, -.08), (.02, -.05), (-.07, .02)]]
        top += [grp("art", [shard(f"s{i}", q, B1 if i % 3 else B2, .0345+.0004*(i % 3)) for i, q in enumerate(art)])]
    else:
        top += [grp("art_b", [shard(f"band{i}", [(0, z+.09), (.136, z), (.136, z+w), (0, z+.09+w)], B1 if i % 2 == 0 else B2) for i, (z, w) in enumerate(((-.50, .07), (-.30, .045), (.24, .07), (.44, .045)))]),
                grp("art_a", [shard(f"band{i}", [(-.136, z), (0, z+.09), (0, z+.09+w), (-.136, z+w)], B1 if i % 2 == 0 else B2) for i, (z, w) in enumerate(((-.50, .07), (-.30, .045), (.24, .07), (.44, .045)))])]
    # ---- bindings: base plate, side rails, curved highback, two straps with ratchets
    binds = []
    for j, (z, yaw) in enumerate(((.255, -12), (-.255, 10))):
        hb = grp("highback", [grp("cup", [cyl("o", [0, 0, 0], .082, .25, BK, round=.1), cyl("i", [.014, 0, 0], .070, .4, BK2, mode="sub"),
                                           box("back_half", [-.10, 0, 0], [.16, .4, .3], BK, mode="intersect"),
                                           cyl("crown", [0, -.02, 0], .125, .4, BK, axis="x", mode="intersect")]),
                              box("rib", [-.082, .0, 0], [.014, .17, .03], BK2, round=.5)], at=[-.022, .165, 0], rotate=[0, 0, 7])
        kids = [box("base", [0, .046, 0], [.27, .028, .17], BK, round=.35), cyl("disc", [0, .062, 0], .055, .012, BK2, round=.2),
                grp("screws", [cyl("s", [0, .069, 0], .009, .006, SV, round=.4)], repeat=rad(4, .032)),
                grp("rails", [box("r", [-.045, .082, .074], [.17, .07, .028], BK, round=.45)], mirror="z"),
                box("heel", [-.105, .085, 0], [.045, .08, .16], BK, round=.4), box("toe_pad", [.11, .064, 0], [.05, .02, .13], BK2, round=.5), hb]
        for k, (sx, ro, w, y) in enumerate(((-.030, .088, .075, .075), (.085, .078, .045, .062))):
            kids.append(grp(f"strap{k}", [cyl("o", [0, 0, 0], ro, w, BK2, axis="x", round=.25), cyl("i", [0, 0, 0], ro-.017, .3, BK2, axis="x", mode="sub"),
                                          box("upper", [0, .1, 0], [.3, .2, .3], BK2, mode="intersect")], at=[sx, y, 0]))
            kids += [box(f"pad{k}", [sx, y+ro-.008, 0], [w+.012, .028, .075], BK, round=.6), box(f"ratchet{k}", [sx, y+ro*.62, ro*.74], [.03, .045, .028], SV, round=.35, rotate=[50, 0, 0])]
        binds.append(grp(f"binding{j}", kids, at=[0, 0, z], rotate=[0, yaw, 0]))
    t = tags(D, hollow=("Plastic",))
    write(D, f"c0{v}", "Snowboard with rounded, upturned nose and tail, a dark edge, a " + ("black top with blue shards" if v == 2 else "cream top with red and orange chevrons") + " and two strap bindings with curved highbacks and ratchets.",
          t, [L("Plywood", core, .5), L("Plastic", top+binds, .35)])


if __name__ == "__main__":
    for n in sys.argv[1:]:
        for v in (2, 3):
            globals()[n](v)
