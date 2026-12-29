"""ev2 batch b08: ten vehicles. Usage: python tools/designs/ev2_b08.py [type ...]  (writes candidates/c01.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo04 import r4, P, rod, spl, poly, rrect, side_view, top_view, slab, side_hole, wheel, M, sn, cs

FUN = {}
def design(f): FUN[f.__name__] = f; return f
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def steel(h=True): return M("steel", "painted", **({"hollow": True} if h else {}))
def wheeltags(tg, spots, R):
    for i, (x, z) in enumerate(spots):
        n = i+1
        tg["layers"][f"Rubber_wheel_{n}"] = M("rubber", hollow=True); tg["layers"][f"Steel_wheel_{n}"] = M("steel")
        tg.setdefault("parts", {})[f"wheel_{n}"] = {"layers": [f"Rubber_wheel_{n}", f"Steel_wheel_{n}"], "joint": "spin", "pivot": P(x, R, z), "axis": [1, 0, 0]}
def tube(n, pts, r, c, **k):
    return grp(n, [rod(f"s{i}", a, b, r, c, 1, **k) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
def ringx(n, x, y, z, ro, ri, w, c, **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, w, c, axis="x"), cyl("i", [0, 0, 0], ri, w+1, c, axis="x", mode="sub")], at=P(x, y, z), **k)
def ringz(n, x, y, z, ro, ri, w, c, rd=0, **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, w, c, axis="z", round=rd), cyl("i", [0, 0, 0], ri, w+1, c, axis="z", mode="sub")], at=P(x, y, z), **k)

# ============================================================ STEP VAN (food and ice cream)
def step_van(UP, LOW, TRIM, IN, ice):
    DK, DK_D, RB, GL, CH, AMB, RED, LAMP = "#3a3f46", "#1c1f24", "#282b30", "#587a90", "#cdd2d8", "#ffa51e", "#d8251f", "#fff4c8"
    HW, ZB, R, WZF, WZR = 1.15, -2.9, .42, 2.1, -1.55
    SPLIT = 1.42
    def outline(d, UP):
        return (grp("cab_body", [poly("main", [(ZB+d, .55+d), (2.66-d, .55+d), (2.66-d, 1.6), (2.28-d, 2.72), (2.0-d, 2.94-d), (ZB+d, 2.94-d)], -HW+d, HW-d, UP)], rotate=[0, -90, 0]),
                grp("nose_body", [poly("nose", [(2.0, .55+d), (3.05-d, .55+d), (3.05-d, 1.42-d), (2.66-d, 1.7-d), (2.0, 1.75-d)], -HW+.02+d, HW-.02-d, UP)], rotate=[0, -90, 0]))
    def shell(d, c, **k):
        a, b = outline(d, c)
        return grp("shell", [grp("both", [a, b]), top_view("plan", HW-d, ZB+d, 3.06-d, max(.2-d, .05), c, mode="intersect")], **k)
    def paint(n, y0, y1, c):
        return grp(n, [shell(0, c), slab("cut", -2, 2, y0, y1, -4, 4, c, mode="intersect")])
    ARCH = lambda c: [cyl(f"arch{i}", P(0, R, z), .52, 3, c, axis="x", mode="sub") for i, z in enumerate((WZF, WZR))]
    WIN = (-2.0, .35, 1.55, 2.38)  # z0 z1 y0 y1 of the serving hatch on +x
    body = [paint("lower", 0, SPLIT, LOW), paint("upper", SPLIT, 3.2, UP),
            # hollow inside
            slab("inside_box", -HW+.07, HW-.07, .75, 2.86, ZB+.08, 2.05, IN, mode="sub"),
            slab("inside_cab", -HW+.07, HW-.07, 1.5, 2.3, 1.9, 2.42, IN, mode="sub"),
            slab("hatch_cut", .8, 1.4, WIN[2], WIN[3], WIN[0], WIN[1], DK_D, mode="sub"),
            # cab glazing openings
            grp("screen_cut", [rrect("p", .94, .9, .1, -.25, .25, DK_D)], at=P(.53, 2.14, 2.47), rotate=[-18.7, 0, 0], mode="sub", mirror="x"),
            side_hole("door_win", 1.5, 2.12, .62, .7, .08, DK_D, x=HW, depth=.3),
            side_hole("door_win_r", 1.5, 2.12, .62, .7, .08, DK_D, x=-HW, depth=.3),
            side_hole("quarter", 2.13, 2.02, .26, .55, .06, DK_D, x=HW, depth=.3),
            side_hole("quarter_r", 2.13, 2.02, .26, .55, .06, DK_D, x=-HW, depth=.3),
            *ARCH(DK_D),
            # rear doors: centre split and handle
            slab("rear_split", -.012, .012, .7, 2.7, ZB-.1, ZB+.04, DK_D, mode="sub"),
            box("rear_frame", [0, 1.7, ZB], [1.9, 2.05, .06], TRIM, mode="seam", blend=.02),
            box("belt", [0, SPLIT, -.4], [2.5, .03, 5.0], TRIM, mode="seam", blend=.015),
            # seats, wheel, kitchen inside
            slab("floor", -1.08, 1.08, .75, .84, ZB+.1, 2.4, DK),
            box("seat", [.6, 1.2, 1.3], [.55, .16, .5], DK, round=.3, mirror="x"), box("seat_back", [.6, 1.55, 1.05], [.55, .65, .14], DK, round=.3, mirror="x"),
            box("seat_leg", [.6, .98, 1.3], [.2, .36, .2], DK_D, mirror="x"),
            slab("dash", -1.06, 1.06, 1.36, 1.55, 2.2, 2.55, DK),
            grp("steering", [cyl("o", [0, 0, 0], .2, .04, DK_D, round=.8), cyl("i", [0, 0, 0], .16, .1, DK_D, mode="sub"), box("spoke", [0, 0, 0], [.34, .025, .045], DK_D)], at=P(.6, 1.68, 2.05), rotate=[-40, 0, 0]),
            rod("column", (.6, 1.4, 2.35), (.6, 1.68, 2.05), .035, DK_D),
            # chassis
            slab("rail", .35, .5, .45, .7, -2.75, 2.8, DK_D, mirror="x"), cyl("axle_f", P(0, R, WZF), .07, 1.75, DK_D, axis="x"), cyl("axle_r", P(0, R, WZR), .09, 1.75, DK_D, axis="x"),
            box("diff", [0, R, WZR], [.34, .3, .3], DK_D, round=.6),
            # grille
            box("grille_well", [0, 1.02, 3.05], [1.32, .52, .09], DK_D, mode="sub", round=.1),
            box("slat", [0, .84, 2.99], [1.28, .045, .05], CH, repeat=lin(1, 5, 1, 0, .09, 0)),
            box("lamp_pod", [.88, 1.06, 3.02], [.34, .34, .09], CH, round=.35, mirror="x"),
            box("panel_line", [0, 1.42, -.55], [2.5, 1.9, .012], DK, mode="seam", blend=.008, repeat=lin(1, 1, 2, 0, 0, -2.0)) if False else
            box("panel_line", [0, 1.1, -2.2], [2.5, .7, .012], DK, mode="seam", blend=.008),
            box("panel_line2", [0, 1.1, .45], [2.5, .7, .012], DK, mode="seam", blend=.008)]
    glass = [grp("screen", [rrect("p", .98, .94, .1, -.012, .012, GL)], at=P(.53, 2.14, 2.43), rotate=[-18.7, 0, 0], mirror="x"),
             slab("quarter", HW-.05, HW-.03, 1.74, 2.3, 1.99, 2.27, GL, mirror="x"),
             slab("door_r", -HW+.03, -HW+.045, 1.76, 2.48, 1.18, 1.82, GL)]
    # driver door on +x: a leaf in the skin, hinged at its front
    door = [grp("leaf", [shell(0, UP), slab("only", .9, 1.4, .7, 2.6, 1.0, 1.9, UP, mode="intersect"), shell(.05, IN, mode="sub"), *ARCH(DK_D),
                         side_hole("w", 1.5, 2.12, .62, .7, .08, RB, x=HW, depth=.6), slab("low", 1.1, 1.3, .6, SPLIT, .9, 2, LOW, mode="seam", blend=.02)]),
            box("handle", [HW+.015, 1.5, 1.14], [.045, .05, .18], CH, round=.4)]
    dglass = [slab("win", HW-.045, HW-.03, 1.76, 2.48, 1.18, 1.82, GL)]
    rubber = [grp("screen_seal", [rrect("o", 1.0, .96, .13, -.016, .016, RB), rrect("i", .9, .86, .08, -.3, .3, RB, mode="sub")], at=P(.53, 2.14, 2.455), rotate=[-18.7, 0, 0], mirror="x"),
              slab("bumper", -1.16, 1.16, .5, .74, 3.0, 3.18, CH, round=.3), slab("rear_bumper", -1.14, 1.14, .5, .68, ZB-.16, ZB+.04, CH, round=.3),
              slab("plate", -.28, .28, .55, .68, 3.16, 3.19, "#f4f4ee"), slab("step", .95, 1.22, .42, .5, 1.05, 1.85, DK),
              slab("step_hang", .95, 1.0, .45, .72, 1.1, 1.18, DK),
              # mirrors
              rod("arm", (HW-.05, 2.25, 2.3), (HW+.2, 2.2, 2.45), .025, DK_D, 1, mirror="x"), rod("arm2", (HW-.05, 1.7, 2.35), (HW+.2, 1.75, 2.45), .025, DK_D, 1, mirror="x"),
              rod("post", (HW+.2, 1.72, 2.45), (HW+.2, 2.24, 2.45), .022, DK_D, 1, mirror="x"),
              box("mirror", [HW+.23, 2.0, 2.45], [.13, .36, .1], CH, round=.35, mirror="x")]
    lamps = [ball("head", [.88, 1.07, 3.07], [.24, .24, .08], LAMP, mirror="x"), box("turn", [.9, .78, 3.05], [.18, .11, .05], AMB, round=.4, mirror="x"),
             box("marker", [0, 2.86, 2.14], [.14, .07, .08], AMB, round=.4, repeat=lin(3, 1, 1, .24, 0, 0)), box("marker_side", [.92, 2.82, 2.14], [.14, .07, .08], AMB, round=.4, mirror="x"),
             box("tail", [.92, 1.05, ZB-.01], [.14, .3, .05], RED, round=.4, mirror="x"), box("tail_amber", [.92, .82, ZB-.01], [.14, .12, .05], AMB, round=.4, mirror="x")]
    roof = [box("unit", [0, 3.04, -.6], [1.0, .24, 1.2], "#dde1e4", round=.3), box("unit_top", [0, 3.16, -.65], [.72, .12, .8], "#c3c9ce", round=.3),
            box("vent", [0, 3.06, -.01], [.8, .035, .05], DK, mode="sub", repeat=lin(1, 3, 1, 0, .06, 0))]
    # serving hatch: sill, frame and goods behind it
    sill = [slab("shelf", 1.0, 1.36, 1.49, 1.55, WIN[0]-.08, WIN[1]+.08, TRIM, round=.2),
            slab("frame_t", 1.12, 1.18, WIN[3]-.02, WIN[3]+.05, WIN[0]-.05, WIN[1]+.05, CH),
            box("frame_side", [1.15, (WIN[2]+WIN[3])/2, WIN[0]], [.06, WIN[3]-WIN[2], .07], CH, repeat=lin(1, 1, 2, 0, 0, WIN[1]-WIN[0]), round=.1) if False else
            box("frame_back", [1.15, (WIN[2]+WIN[3])/2, WIN[0]], [.06, WIN[3]-WIN[2], .07], CH),
            box("frame_front", [1.15, (WIN[2]+WIN[3])/2, WIN[1]], [.06, WIN[3]-WIN[2], .07], CH),
            slab("counter", .55, 1.1, .8, 1.55, WIN[0], WIN[1], "#b9c0c6")]
    layers = [L("Steel", body, .4, .3), L("Steel_door", door, .4, .3), L("Clear_glass", glass, .05), L("Clear_glass_door", dglass, .05),
              L("Rubber_trim", rubber, .55, .2), L("Plastic_lights", lamps, .2), L("Plastic_roof", roof, .5), L("Steel_counter", sill, .35, .7)]
    spots = ((.98, WZF), (-.98, WZF), (.98, WZR), (-.98, WZR))
    for i, (x, z) in enumerate(spots): layers += wheel(i+1, x, z, R, .3)
    tl = {"Steel": steel(), "Steel_door": steel(), "Clear_glass": M("clear_glass"), "Clear_glass_door": M("clear_glass"), "Rubber_trim": M("rubber"),
          "Plastic_lights": M("plastic"), "Plastic_roof": M("plastic", hollow=True), "Steel_counter": M("steel", "painted")}
    parts = {"door": {"layers": ["Steel_door", "Clear_glass_door"], "joint": "hinge", "pivot": [1.15, 1.6, 1.9], "axis": [0, 1, 0]}}
    return layers, tl, parts, spots, R, WIN

@design
def food_truck():
    layers, tl, parts, spots, R, WIN = step_van("#f2eee2", "#8f98a1", "#e08a22", "#4a4f57", False)
    OR, GL = "#e8911f", "#587a90"
    z0, z1 = WIN[0]-.08, WIN[1]+.08; zc, ln = (z0+z1)/2, z1-z0
    awn = [grp("flap", [box("panel", [.42, 0, 0], [.86, .07, ln], "#f2eee2", round=.3), box("lip", [.83, -.04, 0], [.07, .08, ln], OR, round=.3)], at=P(1.14, WIN[3]+.07, zc), rotate=[0, 0, 14]),
           cyl("hinge", P(1.16, WIN[3]+.07, zc), .035, ln, "#8f98a1", axis="z")]
    stays = [rod("stay", (1.14, 1.95, z0+.02), (1.75, 2.54, z0+.02), .022, "#8f98a1", 1), rod("stay2", (1.14, 1.95, z1-.02), (1.75, 2.54, z1-.02), .022, "#8f98a1", 1)]
    goods = [box("tray", [.9, 1.58, -1.55], [.34, .07, .5], "#c9ced3", round=.2), cyl("bun", P(.9, 1.66, -1.7), .07, .26, "#c98a3e", axis="x", round=.9, repeat=lin(1, 1, 3, 0, 0, .15)),
             box("tray2", [.9, 1.58, -.95], [.34, .07, .5], "#c9ced3", round=.2), cyl("sausage", P(.9, 1.645, -1.12), .045, .3, "#a8432a", axis="x", round=.9, repeat=lin(1, 1, 4, 0, 0, .11)),
             cyl("pot", P(.85, 1.68, -.45), .15, .28, "#9aa3ab", round=.15), cyl("lid", P(.85, 1.84, -.45), .16, .05, "#7d868e", round=.5), ball("knob", P(.85, 1.89, -.45), .06, "#2c3038"),
             cyl("bottle_r", P(.92, 1.69, -.1), .06, .28, "#c8302a", round=.5), cyl("bottle_y", P(.92, 1.69, .08), .06, .28, "#e8b21c", round=.5),
             cyl("nozzle", P(.92, 1.86, -.1), .022, .08, "#f0e8d8", repeat=lin(1, 1, 2, 0, 0, .18))]
    menu = [box("board", [1.17, 1.98, .72], [.04, .72, .42], "#2e3238", round=.15), box("line", [1.195, 2.2, .72], [.015, .045, .3], "#e8e4d8", repeat=lin(1, 4, 1, 0, -.14, 0)) if False else
            box("line_a", [1.193, 2.2, .72], [.015, .05, .3], "#f0a030"), box("line_b", [1.193, 2.06, .72], [.015, .045, .3], "#e8e4d8"), box("line_c", [1.193, 1.93, .72], [.015, .045, .3], "#e8e4d8"), box("line_d", [1.193, 1.8, .72], [.015, .045, .3], "#e8e4d8")]
    stripe = [box("stripe", [1.155, 1.3, -.95], [.03, .11, 3.2], OR, mirror="x")]
    # the stripe stops short of the arches
    stripe = [box("stripe_a", [1.152, 1.28, -.6], [.022, .12, .9], OR), box("stripe_b", [-1.152, 1.28, -.3], [.022, .12, 1.8], OR),
              box("roof_band", [1.152, 2.68, -.6], [.022, .09, 4.3], OR, mirror="x") if False else box("roof_band", [1.152, 2.72, -.55], [.022, .09, 4.4], OR, mirror="x")]
    layers += [L("Steel_awning", awn, .4, .3), L("Steel_stays", stays, .35, .9), L("Plastic_goods", goods, .5), L("Plastic_paint", menu+stripe, .5)]
    tl.update({"Steel_awning": steel(False), "Steel_stays": M("steel"), "Plastic_goods": M("plastic"), "Plastic_paint": M("plastic")})
    parts["awning"] = {"layers": ["Steel_awning"], "joint": "hinge", "pivot": [1.14, r4(WIN[3]+.07), r4(zc)], "axis": [0, 0, 1]}
    tg = tags("food_truck", ["snack truck", "food van", "catering truck", "taco truck"], "ground", tl, setting=["street", "market", "festival"], parts=parts)
    wheeltags(tg, spots, R)
    about = "A step van made into a kitchen: rounded snub-nosed body, cream over grey with an orange band, open serving hatch with its flap propped up as an awning, trays of buns and sausages, pot and sauce bottles, menu board, roof unit, cab with seats and wheel, hinged driver door, four wheels."
    return about, tg, layers

@design
def ice_cream_truck():
    layers, tl, parts, spots, R, WIN = step_van("#f8efe0", "#77c3dc", "#ee8fa6", "#e9a9ba", True)
    PINK, WHITE, CREAM, MINT, CHOC, CONE, CHERRY = "#e8607f", "#fbf7ee", "#f6d98a", "#8fd6b4", "#8a5236", "#d8954a", "#d0262c"
    z0, z1 = WIN[0]-.08, WIN[1]+.08; zc = (z0+z1)/2; n = 11; w = (z1-z0)/n
    def stripes(name, col, start, cnt):
        return grp(name, [box("top", [.3, 0, 0], [.62, .06, w], col, round=.2), box("valance", [.6, -.09, 0], [.05, .18, w], col, round=.2), cyl("scallop", P(.6, -.18, 0), w/2, .05, col, axis="x")],
                   at=P(1.14, WIN[3]+.12, zc), repeat=lin(1, 1, cnt, 0, 0, 2*w))
    awn = [grp("pink", [stripes("pink_s", PINK, 0, 6)], rotate=[0, 0, 0])]
    white = [stripes("white_s", WHITE, 1, 5)]
    # slope the whole canopy by turning each slat about the hinge
    for g in (awn[0]["children"][0], white[0]):
        g["children"] = [grp("tilt", g["children"], rotate=[0, 0, -16])]
    goods = []
    for i, (z, col) in enumerate(((-1.62, "#f3a0b4"), (-1.12, CREAM), (-.62, MINT), (-.12, CHOC))):
        goods += [cyl(f"tub{i}", P(.93, 1.66, z), .17, .22, "#d9dde0", round=.15), ball(f"scoop{i}", [.93, 1.8, z], [.28, .2, .28], col)]
    goods += [lathe(f"cone_stack", [.95, 1.55, .2], [[.0, 0], [.035, .02], [.09, .28], [.0, .29]], CONE), ball("cone_scoop", [.95, 1.9, .2], .18, "#f3a0b4")]
    def cone(name, x, y, z, s, col):
        return grp(name, [lathe("cone", [0, 0, 0], [[0, 0], [.02*s, .01*s], [.2*s, .5*s], [.21*s, .55*s], [0, .56*s]], CONE),
                          box("waffle", [0, .3*s, 0], [.6*s, .018*s, .6*s], "#a8682c", mode="seam", blend=.01*s, repeat=lin(1, 3, 1, 0, .1*s, 0)),
                          ball("scoop", [0, .66*s, 0], [.46*s, .36*s, .46*s], col), ball("scoop2", [0, .92*s, 0], [.36*s, .32*s, .36*s], "#f3a0b4"),
                          ball("cherry", [0, 1.12*s, 0], .11*s, CHERRY)], at=P(x, y, z))
    giant = [cyl("base", P(0, 2.98, 1.45), .2, .1, "#d9dde0", round=.3), cone("giant", 0, 2.98, 1.4, 1.15, CREAM)]
    # sign over the windscreen, side medallion with a cone
    sign = [grp("board", [rrect("b", 1.3, .36, .14, -.05, .05, PINK)], at=P(0, 2.98, 2.0)),
            *[ball(f"dot{i}", [x, 2.99, 2.05], [.2, .2, .07], c) for i, (x, c) in enumerate(((-.42, CREAM), (-.14, MINT), (.14, WHITE), (.42, "#8fc8e8")))],
            grp("medal", [cyl("disc", [0, 0, 0], .34, .03, WHITE, axis="x"), grp("rim", [cyl("o", [.012, 0, 0], .34, .03, PINK, axis="x"), cyl("i", [.012, 0, 0], .29, .1, PINK, axis="x", mode="sub")]),
                          poly("c", [(-.09, .02), (.09, .02), (0, -.24)], .005, .035, CONE, rotate=[0, 90, 0]),
                          ball("s", [.02, .09, 0], [.03, .2, .2], "#f3a0b4")], at=P(1.155, 2.05, .72)),
            grp("medal_r", [cyl("disc", [0, 0, 0], .44, .03, WHITE, axis="x"), poly("c", [(-.12, .02), (.12, .02), (0, -.3)], -.035, -.005, CONE, rotate=[0, 90, 0]),
                            ball("s", [-.02, .12, 0], [.03, .27, .27], "#f3a0b4")], at=P(-1.155, 2.05, -.6)),
            box("pinstripe", [1.152, 1.3, -.6], [.022, .06, .9], PINK), box("pinstripe_r", [-1.152, 1.3, -.3], [.022, .06, 1.8], PINK)]
    layers += [L("Cloth_awning", awn+white, .8), L("Plastic_goods", goods, .5), L("Plastic_cone", giant, .4), L("Plastic_sign", sign, .4)]
    tl.update({"Cloth_awning": M("canvas"), "Plastic_goods": M("plastic"), "Plastic_cone": M("plastic", hollow=True), "Plastic_sign": M("plastic")})
    tg = tags("ice_cream_truck", ["ice cream van", "ice cream lorry", "ice cream cart"], "ground", tl, setting=["street", "festival", "town"], parts=parts)
    wheeltags(tg, spots, R)
    about = "A step van in cream and sky blue: pink and white scalloped awning over an open serving hatch with tubs of scoops and a stack of cones, a giant cone with two scoops and a cherry on the roof, sign with coloured dots, side medallions, roof unit, hinged driver door, four wheels."
    return about, tg, layers

# ============================================================ MONSTER TRUCK
def big_tyre(i, x, z, R, W):
    s = 1 if x > 0 else -1
    TY, TY2, RIM, RIM_D = "#2b2c2f", "#1b1c1f", "#c9ced4", "#565c66"
    tyre = [cyl("tyre", [0, 0, 0], R-.09, W, TY, axis="x", round=.3), cyl("bore", [0, 0, 0], R*.52, W+.3, TY2, axis="x", mode="sub"),
            ringx("wall", s*W/2, 0, 0, R*.68, R*.62, .03, TY2)]
    for k, xx, yaw, ph in (("out", s*W*.23, 28*s, 0), ("in", -s*W*.23, -28*s, 0)):
        tyre.append(grp(f"lugs_{k}", [box("lug", [0, 0, 0], [r4(W*.6), .14, .14], TY, rotate=[0, 0, yaw], round=.2)], at=P(xx, 0, 0), repeat=rad(16, r4(R-.075), "x")))
    o = s*W/2
    rim = [cyl("barrel", [0, 0, 0], R*.54, W*.86, RIM, axis="x", round=.05), cyl("dish", P(o, 0, 0), R*.45, W*.6, RIM_D, axis="x", mode="sub", round=.1),
           cyl("back", P(-o, 0, 0), R*.45, W*.4, RIM_D, axis="x", mode="sub"), cyl("disc", P(s*W*.14, 0, 0), R*.46, .06, RIM, axis="x"),
           grp("holes", [cyl("hole", [0, 0, 0], R*.1, .14, "#26292e", axis="x")], at=P(s*W*.15, 0, 0), mode="sub", repeat=rad(6, r4(R*.3), "x")),
           ringx("flange", s*W*.42, 0, 0, R*.54, R*.47, .05, RIM),
           cyl("hub", P(s*W*.26, 0, 0), R*.17, W*.26, RIM_D, axis="x", round=.2), cyl("cap", P(s*W*.42, 0, 0), R*.08, W*.12, RIM, axis="x", round=.6),
           grp("nuts", [ball("nut", [0, 0, 0], R*.05, RIM)], at=P(s*W*.39, 0, 0), repeat=rad(8, r4(R*.13), "x"))]
    return [L(f"Rubber_wheel_{i}", [grp("wheel", tyre, at=P(x, R, z))], .9), L(f"Steel_wheel_{i}", [grp("wheel", rim, at=P(x, R, z))], .35, 1)]

@design
def monster_truck():
    OR, BL, YE, RD, FR, FR_D, CH, RB, GL, IN, LAMP, AMB = "#f5911e", "#2455b8", "#ffd21c", "#d0262c", "#3a3f47", "#202329", "#cfd4da", "#26282c", "#46687f", "#3c424c", "#fff4c8", "#ffa51e"
    R, W, TX, ZF_W, ZR_W = .98, .86, 1.5, 1.85, -1.82
    LIFT = .22; AR = R-LIFT   # the body and chassis are built LIFT low and raised together
    HW = 1.05
    ARCH = lambda c: [cyl(f"arch{i}", P(0, AR+.12, z), 1.08, 3, c, axis="x", mode="sub") for i, z in enumerate((ZF_W, ZR_W))]
    plan = lambda d, c, z0, z1: top_view("plan", HW-d, z0, z1, max(.2-d, .05), c, mode="intersect")
    def lower(c, d=0): return grp("lower", [side_view("side", [(-2.6+d, 1.72+d), (2.6-d, 1.72+d), (2.65-d, 2.3), (2.45-d, 2.48-d), (.9, 2.55-d), (-2.6+d, 2.55-d)], HW-d, c), plan(d, c, -2.6+d, 2.65-d)])
    def cab(c, d=0): return grp("cab", [side_view("side", [(-.75+d, 2.45), (1.15-d, 2.45), (.62-d, 3.3-d), (-.65+d, 3.3-d)], HW-.05-d, c), plan(.05+d, c, -.78+d, 1.2-d)])
    body = [grp("front_paint", [lower(OR), slab("only", -2, 2, 1.5, 3, -.78, 2.8, OR, mode="intersect")]), cab(OR),
            grp("bed_paint", [lower(BL), slab("only", -2, 2, 1.5, 3, -2.7, -.78, BL, mode="intersect")]),
            slab("bed_hole", -HW+.09, HW-.09, 1.98, 2.8, -2.51, -.86, FR, mode="sub"),
            slab("cab_hole", -HW+.12, HW-.12, 2.0, 3.22, -.66, .86, IN, mode="sub"),
            # windows
            grp("screen", [rrect("p", 1.76, .66, .1, -.3, .3, IN)], at=P(0, 2.9, .88), rotate=[-32, 0, 0], mode="sub"),
            side_hole("win", .0, 2.9, 1.06, .55, .1, IN, x=HW, depth=.5), side_hole("win_r", .0, 2.9, 1.06, .55, .1, IN, x=-HW, depth=.5),
            slab("rear_win", -.7, .7, 2.66, 3.14, -.9, -.6, IN, mode="sub", round=.08),
            *ARCH(FR_D),
            slab("door_line_a", -1.2, 1.2, 1.8, 2.6, -.66, -.645, FR_D, mode="seam", blend=.012), slab("door_line_b", -1.2, 1.2, 2.0, 2.6, .76, .775, FR_D, mode="seam", blend=.012),
            box("handle", [HW+.01, 2.38, -.45], [.04, .06, .22], CH, round=.4, mirror="x"),
            box("grille_well", [0, 2.12, 2.65], [1.14, .42, .14], FR_D, mode="sub"),
            slab("tail_line", -.9, .9, 2.45, 2.47, -2.65, -2.56, FR_D, mode="sub"),
            box("seat", [.45, 2.12, -.3], [.5, .2, .5], FR_D, round=.3, mirror="x"), box("back", [.45, 2.45, -.55], [.5, .65, .16], FR_D, round=.3, mirror="x"),
            slab("dash", -.95, .95, 2.1, 2.55, .7, .95, FR_D)]
    # paint: flames along the sides, a shade proud of the flat panels
    def flame(n, x, pts, c):
        return grp(n, [poly("p", pts, -.011, .011, c)], at=P(x, 0, 0), rotate=[0, -90, 0], mirror="x")
    paint = [flame("f1", HW+.004, [(2.5, 2.04), (2.5, 2.4), (-.3, 2.2)], YE), flame("f2", HW+.004, [(1.3, 1.95), (1.0, 2.2), (-.9, 1.8)], RD), flame("f3", HW+.004, [(.6, 2.34), (.5, 2.52), (-1.3, 2.45)], RD),
             flame("f4", HW+.006, [(-.78, 2.0), (-.78, 2.2), (-2.5, 2.4)], OR), flame("f5", HW+.006, [(-.78, 2.3), (-.78, 2.45), (-1.9, 2.5)], YE),
             poly("hood_flame", [(-.5, 2.45), (.5, 2.45), (0, 1.1)], -.012, .012, BL, at=(0, 2.54, 0), rotate=[90, 0, 0]) if False else
             grp("hood_flame", [poly("p", [(-.55, 2.4), (.55, 2.4), (0, 1.15)], -.012, .012, BL)], at=P(0, 2.527, 0), rotate=[90, 0, 0]) if False else
             grp("hood_stripe", [box("s", [.3, 0, 0], [.2, .022, 1.35], BL, mirror="x"), box("s2", [0, 0, 0], [.16, .022, 1.35], RD)], at=P(0, 2.522, 1.68), rotate=[2.3, 0, 0])]
    glass = [grp("screen", [rrect("p", 1.8, .7, .1, -.012, .012, GL)], at=P(0, 2.9, .84), rotate=[-32, 0, 0]),
             slab("side", HW-.11, HW-.095, 2.6, 3.19, -.56, .56, GL, mirror="x"),
             slab("rear", -.74, .74, 2.62, 3.18, -.73, -.715, GL)]
    front = [slab("bumper", -1.1, 1.1, 1.66, 1.9, 2.55, 2.78, CH, round=.3), slab("rear_bumper", -1.1, 1.1, 1.66, 1.86, -2.76, -2.55, CH, round=.3),
             grp("grille_frame", [rrect("o", 1.2, .48, .08, -.03, .03, CH), rrect("i", 1.06, .34, .04, -.1, .1, CH, mode="sub")], at=P(0, 2.12, 2.66)),
             box("bar", [0, 2.04, 2.62], [1.1, .035, .06], CH, repeat=lin(1, 3, 1, 0, .08, 0)), box("bar_v", [0, 2.12, 2.625], [.05, .4, .06], CH),
             box("lamp_case", [.8, 2.12, 2.63], [.34, .3, .08], CH, round=.3, mirror="x"),
             rod("mirror_arm", (HW-.05, 2.62, .95), (HW+.25, 2.68, 1.0), .035, FR_D, 1, mirror="x"), box("mirror", [HW+.28, 2.75, 1.0], [.14, .3, .1], CH, round=.3, mirror="x"),
             rod("light_bar", (-.75, 3.38, .45), (.75, 3.38, .45), .045, FR_D, 1), rod("light_leg", (.65, 3.26, .45), (.65, 3.38, .45), .04, FR_D, 1, mirror="x"),
             cyl("pod", P(-.54, 3.5, .45), .14, .16, CH, axis="z", round=.35, repeat=lin(4, 1, 1, .36, 0, 0)),
             tube("roll", [(.8, 1.95, -1.75), (.8, 3.05, -1.0), (.8, 3.05, -.82)], .06, FR_D, mirror="x"), rod("roll_x", (-.8, 3.02, -1.0), (.8, 3.02, -1.0), .055, FR_D, 1),
             rod("whip", (-.95, 2.5, -2.45), (-1.0, 3.6, -2.6), .02, FR_D, 1)]
    lamps = [box("head", [.8, 2.12, 2.67], [.26, .22, .05], LAMP, round=.35, mirror="x"),
             cyl("pod_lens", P(-.54, 3.5, .535), .11, .03, LAMP, axis="z", repeat=lin(4, 1, 1, .36, 0, 0)),
             box("tail", [.9, 2.25, -2.6], [.14, .34, .05], "#d8251f", round=.4, mirror="x"), box("turn", [.99, 2.1, 2.56], [.1, .2, .1], AMB, round=.4, mirror="x")]
    frame = [tube("rail", [(.55, 1.55, -2.35), (.55, 1.55, 2.35)], .11, FR, mirror="x"),
             box("cross", [0, 1.55, 0], [1.1, .13, .16], FR, repeat=lin(1, 1, 1, 0, 0, 0)), box("cross2", [0, 1.55, 2.3], [1.2, .14, .14], FR), box("cross3", [0, 1.55, -2.3], [1.2, .14, .14], FR),
             slab("mount", -.55, .55, 1.6, 1.8, -1.2, 1.2, FR_D),
             box("engine", [0, 1.45, 1.0], [.7, .5, .9], FR, round=.25), box("fins", [0, 1.45, 1.0], [.76, .05, .8], CH, repeat=lin(1, 1, 1, 0, 0, 0)),
             box("gearbox", [0, 1.35, .1], [.45, .4, .7], FR_D, round=.3), box("fuel", [0, 1.5, -.85], [.8, .36, .7], CH, round=.3),
             rod("shaft_f", (0, 1.25, .2), (0, AR, ZF_W), .08, CH), rod("shaft_r", (0, 1.25, .0), (0, AR, ZR_W), .08, CH)]
    for i, z in enumerate((ZF_W, ZR_W)):
        sg = 1 if z > 0 else -1
        frame += [cyl(f"axle{i}", P(0, AR, z), .13, 2*TX-.2, FR, axis="x"), ball(f"diff{i}", [0, AR, z], [.6, .55, .55], FR_D), ringz(f"diff_band{i}", 0, AR, z, .3, .24, .06, CH),
                  rod(f"link{i}", (.45, AR+.02, z-.1*sg), (.5, 1.5, z-1.15*sg), .06, FR_D, 1, mirror="x"),
                  rod(f"link2{i}", (.3, AR+.18, z-.05*sg), (.15, 1.45, z-.95*sg), .05, FR_D, 1, mirror="x"),
                  grp(f"shock{i}", [rod("body", (.78, AR+.05, z-.18*sg), (.7, 1.7, z-.55*sg), .055, CH), 
                                    ], mirror="x")]
        a, b = (.78, AR+.05, z-.18*sg), (.7, 1.7, z-.55*sg)
        d = [q-p for p, q in zip(a, b)]; ang = math.degrees(math.atan2(d[2], d[1]))
        mid = [(p+q)/2 for p, q in zip(a, b)]
        frame += [grp(f"spring{i}", [cyl("coil", [0, 0, 0], .13, .06, YE, round=.8, repeat=lin(1, 6, 1, 0, .11, 0))], at=P(*mid), rotate=[r4(ang), 0, 0], mirror="x")]
    layers = [L("Steel", body, .35, .35), L("Plastic_paint", paint, .35), L("Clear_glass", glass, .05), L("Steel_trim", front, .3, .9), L("Plastic_lights", lamps, .2), L("Steel_chassis", frame, .45, .6)]
    layers = [{**l, "shapes": [grp("raised", l["shapes"], at=[0, LIFT, 0])]} for l in layers]
    spots = ((TX, ZF_W), (-TX, ZF_W), (TX, ZR_W), (-TX, ZR_W))
    for i, (x, z) in enumerate(spots): layers += big_tyre(i+1, x, z, R, W)
    tl = {"Steel": steel(), "Plastic_paint": M("plastic"), "Clear_glass": M("clear_glass"), "Steel_trim": M("steel", "chromed"), "Plastic_lights": M("plastic"), "Steel_chassis": M("steel", "painted")}
    tg = tags("monster_truck", ["monster jam truck", "big wheel truck", "bigfoot truck"], "ground", tl, setting=["arena", "festival"])
    wheeltags(tg, spots, R)
    about = "A lifted pickup on four huge chevron tyres: orange cab and blue bed with flame paint, open bed with roll bar, roof lamp bar, chrome grille and bumpers, tube chassis with engine, drive shafts, axles with differentials, links and sprung shocks."
    return about, tg, layers

# ============================================================ CEMENT TRUCK
@design
def cement_truck():
    YE, YE_D, WH, WH_D, FR, FR_D, CH, RB, GL, IN, LAMP, AMB, RED = "#f2a81d", "#b97d0e", "#e9e7df", "#b9b8b0", "#3b4149", "#22262c", "#c6ccd3", "#26282c", "#52748c", "#3b424d", "#fff4c8", "#ffa51e", "#d8251f"
    HW, R = 1.22, .56
    WZ = (3.05, -1.55, -2.95)
    def shell(d, c, **k):
        return grp("shell", [side_view("side", [(2.15+d, 1.1+d), (4.2-d, 1.1+d), (4.22-d, 2.05), (4.0-d, 3.05-d), (3.75-d, 3.22-d), (2.15+d, 3.22-d)], HW-d, c),
                             top_view("plan", HW-d, 2.15+d, 4.22-d, max(.24-d, .06), c, mode="intersect")], **k)
    ARCH = lambda c: cyl("arch", P(0, R, WZ[0]), .68, 3, c, axis="x", mode="sub")
    def screen(n, w, h, r, z0, z1, c, **k): return grp(n, [rrect("p", w, h, r, z0, z1, c)], at=P(0, 2.56, 4.11), rotate=[-11.3, 0, 0], **k)
    door = lambda c, s: side_hole("door_win", 2.95, 2.55, 1.05, .78, .1, c, x=s*HW, depth=.5)
    cab = [shell(0, YE), shell(.07, IN, mode="sub"), screen("screen_cut", 2.14, .86, .1, -.3, .3, IN, mode="sub"), door(IN, 1), door(IN, -1), ARCH(FR_D),
           slab("door_line", -1.4, 1.4, 1.35, 3.05, 2.34, 2.355, FR_D, mode="seam", blend=.012), slab("door_line2", -1.4, 1.4, 1.95, 3.05, 3.55, 3.565, FR_D, mode="seam", blend=.012),
           box("handle", [HW+.01, 2.02, 2.55], [.04, .06, .22], FR_D, round=.4, mirror="x"),
           box("grille_well", [0, 1.6, 4.22], [1.7, .55, .12], FR_D, mode="sub", round=.1),
           box("slat", [0, 1.45, 4.165], [1.66, .05, .05], CH, repeat=lin(1, 4, 1, 0, .11, 0)),
           box("seat", [.55, 1.62, 2.85], [.55, .18, .5], FR, round=.3, mirror="x"), box("back", [.55, 2.05, 2.56], [.55, .75, .16], FR, round=.3, mirror="x"),
           box("seat_leg", [.55, 1.38, 2.85], [.25, .4, .25], FR_D, mirror="x"), slab("dash", -1.13, 1.13, 1.75, 2.08, 3.7, 4.1, FR),
           grp("steering", [cyl("o", [0, 0, 0], .23, .045, FR_D, round=.8), cyl("i", [0, 0, 0], .19, .1, FR_D, mode="sub"), box("spoke", [0, 0, 0], [.4, .025, .05], FR_D)], at=P(.55, 2.2, 3.5), rotate=[-40, 0, 0]),
           rod("column", (.55, 1.9, 3.8), (.55, 2.2, 3.5), .04, FR_D),
           slab("visor", -1.14, 1.14, 3.0, 3.1, 3.95, 4.22, FR_D, round=.5)]
    glass = [screen("glass", 2.2, .92, .12, -.02, -.005, GL), slab("side", HW-.05, HW-.035, 2.12, 2.98, 2.4, 3.5, GL, mirror="x")]
    trim = [slab("bumper", -1.24, 1.24, .82, 1.2, 4.05, 4.32, FR, round=.25), box("fog", [.82, 1.0, 4.33], [.3, .18, .04], LAMP, round=.3, mirror="x"),
            slab("plate", -.3, .3, .92, 1.08, 4.3, 4.34, CH), slab("step", .85, 1.24, .62, .72, 3.6, 4.1, FR, mirror="x"), slab("step_h", .9, 1.0, .65, .95, 3.8, 3.9, FR, mirror="x"),
            grp("seal", [rrect("o", 2.22, .94, .14, -.016, .012, FR_D), rrect("i", 2.08, .8, .08, -.3, .3, FR_D, mode="sub")], at=P(0, 2.56, 4.11), rotate=[-11.3, 0, 0]),
            rod("arm", (HW-.05, 2.95, 3.95), (HW+.22, 2.9, 4.18), .03, FR_D, 1, mirror="x"), rod("arm2", (HW-.05, 2.0, 4.0), (HW+.22, 2.05, 4.18), .03, FR_D, 1, mirror="x"),
            rod("post", (HW+.22, 2.02, 4.18), (HW+.22, 2.94, 4.18), .028, FR_D, 1, mirror="x"), box("mirror", [HW+.25, 2.5, 4.18], [.15, .55, .11], FR_D, round=.35, mirror="x"),
            rod("antenna", (.8, 3.2, 2.5), (.8, 3.75, 2.5), .016, FR_D, 1),
            grp("flare", [cyl("o", [0, R, WZ[0]], .8, .14, FR, axis="x"), cyl("i", [0, R, WZ[0]], .68, .3, FR, axis="x", mode="sub"), slab("up", -.3, .3, .9, 2, WZ[0]-1, WZ[0]+1, FR, mode="intersect")], at=[1.19, 0, 0], mirror="x")]
    lamps = [box("head", [.9, 1.6, 4.21], [.28, .3, .06], LAMP, round=.3, mirror="x") if False else box("head", [1.02, 1.58, 4.2], [.2, .3, .07], LAMP, round=.3, mirror="x"),
             cyl("beacon", P(.6, 3.32, 3.5), .09, .18, AMB, round=.4, mirror="x"), box("tail", [.85, 1.0, -4.1], [.3, .12, .05], RED, round=.3, mirror="x"), box("turn", [1.14, 1.35, 4.13], [.08, .16, .1], AMB, round=.4, mirror="x")]
    chassis = [slab("rail", .38, .56, .82, 1.14, -4.05, 3.9, FR, mirror="x"), box("cross", [0, .95, -.4], [.8, .14, .14], FR_D, repeat=lin(1, 1, 5, 0, 0, 1.1)),
               *[cyl(f"axle{i}", P(0, R, z), .1, 2.0, FR_D, axis="x") for i, z in enumerate(WZ)], ball("diff1", [0, R, WZ[1]], [.46, .42, .42], FR_D), ball("diff2", [0, R, WZ[2]], [.46, .42, .42], FR_D),
               rod("shaft", (0, .8, 2.4), (0, R, WZ[2]), .065, CH), box("engine", [0, 1.02, 3.2], [.9, .5, .9], FR_D, round=.25),
               box("tank", [.85, .88, .75], [.55, .6, 1.3], CH, round=.4), box("strap", [.85, .88, .45], [.58, .63, .07], FR_D, round=.4, repeat=lin(1, 1, 2, 0, 0, .0)),
               cyl("air", P(-.85, .9, .9), .24, .9, FR_D, axis="z", round=.3),
               # side under-run bars in red and white
               box("guard", [1.16, .72, .25], [.08, .14, 2.1], RED, mirror="x"), box("guard_low", [1.16, .46, .25], [.08, .14, 2.1], WH, mirror="x"),
               box("guard_post", [1.1, .72, -.55], [.08, .66, .1], FR_D, repeat=lin(1, 1, 3, 0, 0, .8), mirror="x"),
               rod("exhaust", (-.95, 1.0, 2.0), (-.95, 3.5, 2.0), .09, FR_D, .2), cyl("muffler", P(-.95, 2.0, 2.0), .15, 1.0, CH, round=.2),
               box("flap", [.85, .72, -3.75], [.5, .66, .05], RB, mirror="x")]
    # yellow mixer frame: deck, fenders, front and rear pedestals
    deck = [slab("deck", -.75, .75, 1.14, 1.34, -3.95, 1.85, YE),
            grp("fender", [slab("top", .72, 1.27, 1.22, 1.34, -3.75, -.8, YE, round=.2), slab("front", .72, 1.27, .9, 1.3, -.84, -.72, YE, round=.2), slab("back", .72, 1.27, .9, 1.3, -3.82, -3.7, YE, round=.2)], mirror="x"),
            grp("front_ped", [poly("p", [(1.95, 1.3), (1.1, 1.3), (1.35, 2.15), (1.75, 2.15)], -.55, .55, YE)], rotate=[0, -90, 0]),
            grp("rear_ped", [poly("p", [(-1.9, 1.3), (-3.85, 1.3), (-3.6, 3.05), (-3.05, 3.05)], .5, .68, YE), poly("p2", [(-1.9, 1.3), (-3.85, 1.3), (-3.6, 3.05), (-3.05, 3.05)], -.68, -.5, YE)], rotate=[0, -90, 0]),
            slab("rear_beam", -.95, .95, 1.1, 1.36, -4.1, -3.85, YE_D),
            cyl("roller", P(.55, 2.12, -3.15), .19, .2, FR_D, axis="x", round=.2, mirror="x"),
            box("hopper_base", [0, 3.12, -3.55], [1.36, .14, .5], YE, round=.3),
            grp("hopper", [poly("h", [(-3.65, 3.18), (-3.95, 3.95), (-3.3, 3.95), (-3.4, 3.18)], -.55, .55, YE)], rotate=[0, -90, 0]) if False else
            grp("hopper", [lathe("funnel", [0, 0, 0], [[.22, 0], [.3, .05], [.6, .62], [.62, .7]], YE), lathe("mouth", [0, 0, 0], [[.14, .1], [.5, .66], [.56, .75]], FR_D, mode="sub")], at=P(0, 3.12, -3.62)),
            rod("ladder_l", (.72, 1.2, -4.12), (.72, 3.55, -3.92), .045, YE, 1), rod("ladder_r", (1.14, 1.2, -4.12), (1.14, 3.55, -3.92), .045, YE, 1),
            grp("rungs", [cyl("rung", [0, 0, 0], .032, .42, YE, axis="x", repeat={"linear": [1, 8, 1], "steps": [0, .29, .0247]})], at=P(.93, 2.3, -4.02)),
            rod("ladder_hold", (.6, 1.6, -3.75), (.75, 1.6, -4.1), .045, YE, 1), rod("ladder_hold2", (.6, 3.0, -3.6), (.75, 3.0, -3.95), .045, YE, 1),
            cyl("water", P(0, 2.62, 1.68), .36, 1.5, WH, axis="x", round=.35), slab("water_post", -.45, -.3, 2.0, 2.4, 1.6, 1.75, YE), slab("water_post2", .3, .45, 2.0, 2.4, 1.6, 1.75, YE),
            cyl("water_cap", P(.76, 2.62, 1.68), .12, .06, FR_D, axis="x"), cyl("pipe", P(-.5, 2.98, 1.68), .05, .12, FR_D)]
    # chute trough at the back
    chute = grp("chute", [box("floor", [0, -.18, 0], [.34, .1, 1.1], CH, round=.3), box("side", [.2, -.06, 0], [.1, .3, 1.1], CH, round=.3, rotate=[0, 0, -24], mirror="x")], at=P(0, 2.3, -4.35), rotate=[-33, 0, 0])
    chute = [chute, rod("chute_arm", (0, 1.25, -3.95), (0, 2.12, -4.4), .07, FR_D, 1)]
    # the drum: a lathe leaning back, mouth at the top rear
    tilt = 13.0; L_ = 4.75
    ax = (0, sn(tilt), -cs(tilt)); base = (0, 1.98, 1.28)
    prof = [[.55, 0], [.66, .12], [1.12, 1.15], [1.22, 1.75], [1.2, 2.45], [.98, 3.4], [.6, 4.55], [.62, L_]]
    band = lambda n, h, r: lathe(n, [0, 0, 0], [[r+.022, h-.05], [r+.022, h+.05]], WH_D)
    drum = [grp("drum", [lathe("shell", [0, 0, 0], prof, WH), cyl("mouth", P(0, L_, 0), .46, 1.0, FR_D, mode="sub"), band("b1", 1.14, 1.115), band("b2", 2.45, 1.2), band("b3", 3.55, .93),
                         grp("rim", [cyl("o", P(0, L_-.07, 0), .7, .16, FR_D), cyl("i", P(0, L_-.07, 0), .48, .5, FR_D, mode="sub")]),
                         cyl("hatch", P(1.14, 2.1, 0), .26, .14, WH_D, axis="x", round=.3), cyl("hatch2", P(-1.14, 2.1, 0), .26, .14, WH_D, axis="x", round=.3),
                         cyl("hub", [0, -.05, 0], .3, .22, FR_D)], at=P(*base), rotate=[r4(tilt-90), 0, 0])]
    layers = [L("Steel", cab, .4, .3), L("Clear_glass", glass, .05), L("Rubber_trim", trim, .7), L("Plastic_lights", lamps, .2), L("Steel_chassis", chassis, .45, .6),
              L("Steel_frame", deck, .4, .3), L("Steel_chute", chute, .35, .8), L("Steel_drum", drum, .45, .2)]
    spots = ((1.06, WZ[0]), (-1.06, WZ[0]), (1.0, WZ[1]), (-1.0, WZ[1]), (1.0, WZ[2]), (-1.0, WZ[2]))
    for i, (x, z) in enumerate(spots): layers += wheel(i+1, x, z, R, .34 if i < 2 else .48, i >= 2)
    tl = {"Steel": steel(), "Clear_glass": M("clear_glass"), "Rubber_trim": M("rubber"), "Plastic_lights": M("plastic"), "Steel_chassis": M("steel", "painted"),
          "Steel_frame": M("steel", "painted"), "Steel_chute": M("steel", hollow=True), "Steel_drum": steel()}
    mid = [r4(base[i]+ax[i]*2.3) for i in range(3)]
    tg = tags("cement_truck", ["cement mixer", "concrete mixer", "mixer truck", "cement mixer truck"], "ground", tl, setting=["road", "factory", "town"],
              parts={"drum": {"layers": ["Steel_drum"], "joint": "spin", "pivot": mid, "axis": P(*ax)}, "chute": {"layers": ["Steel_chute"], "joint": "hinge", "pivot": [0, 1.95, -4.3], "axis": [0, 1, 0]}})
    wheeltags(tg, spots, R)
    about = "A three-axle concrete mixer truck: yellow cab-over with windows and interior, leaning white drum with banding and hatches on a yellow cradle, feed hopper, water tank, rear ladder and swinging chute, red and white side guards, six treaded wheels."
    return about, tg, layers

# ============================================================ MOON ROVER
@design
def moon_rover():
    AL, AL_D, WH, GOLD, TAN, TY, TY_D, DK, DISH, RED, BK = "#b9bfc6", "#7d848d", "#e8e6df", "#c9962c", "#b97d46", "#8a8f97", "#565b63", "#33383f", "#d6c9a8", "#e8632a", "#2a2d33"
    R, W, X, ZW = .41, .28, .84, 1.16
    def mesh_wheel(i, x, z):
        s = 1 if x > 0 else -1
        tyre = [cyl("tyre", [0, 0, 0], R-.025, W, TY_D, axis="x", round=.35), cyl("bore", [0, 0, 0], R*.62, W+.2, DK, axis="x", mode="sub"),
                grp("chevrons_o", [box("tread", [0, 0, 0], [r4(W*.55), .05, .06], TY, rotate=[0, 0, 32])], at=P(W*.22, 0, 0), repeat=rad(20, r4(R-.027), "x")),
                grp("chevrons_i", [box("tread", [0, 0, 0], [r4(W*.55), .05, .06], TY, rotate=[0, 0, -32])], at=P(-W*.22, 0, 0), repeat=rad(20, r4(R-.027), "x"))]
        o = s*W*.2
        rim = [ringx("barrel", 0, 0, 0, R*.66, R*.55, W*.8, AL), cyl("disc", P(o*.3, 0, 0), R*.57, .03, AL, axis="x"),
               grp("holes", [cyl("h", [0, 0, 0], R*.12, .1, DK, axis="x")], at=P(o*.3, 0, 0), mode="sub", repeat=rad(6, r4(R*.36), "x")),
               cyl("hub", P(o*.75, 0, 0), R*.17, W*.45, AL_D, axis="x", round=.2), cyl("cap", P(o*1.3, 0, 0), R*.08, .06, AL, axis="x", round=.5)]
        return [L(f"Rubber_wheel_{i}", [grp("wheel", tyre, at=P(x, R, z))], .7, .4), L(f"Steel_wheel_{i}", [grp("wheel", rim, at=P(x, R, z))], .35, .9)]
    # fenders: a three quarter band over each wheel with a flat lip
    def fender(z):
        return grp("fender", [cyl("o", P(0, R, z), R+.12, W+.06, TAN, axis="x"), cyl("i", P(0, R, z), R+.075, W+.3, TAN, axis="x", mode="sub"),
                              slab("up", -.3, .3, R+.1, 1.2, z-1, z+1, TAN, mode="intersect")], at=[X, 0, 0], mirror="x")
    fenders = [fender(ZW), fender(-ZW)]
    frame = [tube("rail", [(.46, .56, -1.5), (.46, .56, 1.5)], .045, AL, mirror="x"), tube("rail_top", [(.46, .68, -1.45), (.46, .68, 1.45)], .03, AL, mirror="x"),
             box("strut", [.46, .62, -1.3], [.04, .14, .04], AL, repeat=lin(1, 1, 6, 0, 0, .0) ) if False else grp("struts", [box("s", [0, .62, 0], [.04, .14, .04], AL, repeat=lin(1, 1, 7, 0, 0, .44))], at=[.46, 0, 0], mirror="x"),
             slab("deck_mid", -.47, .47, .52, .6, -.8, .75, AL_D), box("plate", [0, .6, -.4], [.9, .02, .03], AL, repeat=lin(1, 1, 1, 0, 0, .0)),
             grp("crossbars", [cyl("bar", [0, .56, 0], .038, .92, AL, axis="x", repeat=lin(1, 1, 5, 0, 0, .72))]),
             *[rod(f"arm{i}", (.4, .5, z), (X-.1, R, z), .05, AL_D, 1, mirror="x") for i, z in enumerate((ZW, -ZW))],
             *[rod(f"arm_up{i}", (.4, .66, z), (X-.12, R+.1, z), .035, AL_D, 1, mirror="x") for i, z in enumerate((ZW, -ZW))],
             *[cyl(f"motor{i}", P(X-.17, R, z), .13, .1, AL_D, axis="x", round=.3, mirror="x") for i, z in enumerate((ZW, -ZW))],
             *[rod(f"fender_arm{i}", (.45, .66, z), (X-.1, R+R+.09, z), .025, AL, 1, mirror="x") for i, z in enumerate((ZW, -ZW))]]
    seats = []
    for x in (.3, -.3):
        seats += [grp("seat", [tube("frame", [(-.22, .6, .12), (-.22, .86, .14), (-.22, .9, -.24), (-.22, 1.44, -.36), (.22, 1.44, -.36), (.22, .9, -.24), (.22, .86, .14), (.22, .6, .12)], .025, AL),
                                rod("front", (-.22, .86, .14), (.22, .86, .14), .025, AL, 1), rod("low", (-.22, .9, -.24), (.22, .9, -.24), .025, AL, 1), rod("back_leg", (-.2, .6, -.26), (-.22, .9, -.24), .025, AL, 1, mirror="x")], at=[x, 0, 0])]
    cloth = [grp("webbing", [box("pan", [0, .88, -.05], [.42, .045, .36], WH, round=.4, rotate=[-6, 0, 0]), box("back", [0, 1.18, -.3], [.42, .44, .045], WH, round=.4, rotate=[-12, 0, 0])], at=[.3, 0, 0], mirror="x"),
             box("cover_front", [0, .68, .98], [.8, .2, .5], WH, round=.35), box("cover_foot", [.27, .66, .58], [.34, .16, .34], WH, round=.4, mirror="x")]
    boxes = [box("battery", [.24, .72, 1.34], [.4, .26, .28], GOLD, round=.2, mirror="x"), box("lid", [.24, .86, 1.34], [.34, .04, .22], "#dfb347", round=.3, mirror="x"),
             box("bumper", [0, .56, 1.54], [1.0, .06, .06], GOLD), 
             rod("cam_post", (.36, .7, 1.45), (.36, 1.3, 1.45), .035, GOLD, .5), box("camera", [.36, 1.37, 1.47], [.3, .18, .2], GOLD, round=.2),
             cyl("cam_lens", P(.36, 1.37, 1.6), .065, .1, DK, axis="z"), box("cam_head", [.36, 1.49, 1.44], [.14, .08, .12], GOLD, round=.2),
             box("console", [0, 1.05, .43], [.3, .24, .16], BK, round=.2), rod("console_post", (0, .58, .45), (0, 1.0, .45), .04, AL_D, 1),
             grp("dials", [cyl("d", [0, 0, 0], .035, .03, WH, axis="z", repeat=lin(3, 2, 1, .085, .09, 0))], at=[0, 1.06, .35]),
             rod("handle", (0, .72, .2), (0, .98, .17), .025, DK, 1), rod("grip", (-.08, .98, .17), (.08, .98, .17), .03, DK, 1),
             rod("tstem", (0, .6, .2), (0, .72, .2), .045, AL_D, 1)]
    rear = [box("pallet", [0, .66, -1.32], [.96, .06, .44], AL_D, round=.2), box("chest", [.22, .88, -1.35], [.46, .38, .36], AL, round=.15), box("chest_lid", [.22, 1.09, -1.35], [.5, .06, .4], WH, round=.3),
            box("bag", [-.26, .86, -1.34], [.36, .34, .34], WH, round=.4), box("foil", [-.26, 1.06, -1.34], [.3, .08, .28], GOLD, round=.4),
            rod("rake", (-.44, .7, -1.5), (-.44, 1.75, -1.55), .025, AL, 1), box("rake_head", [-.44, 1.74, -1.55], [.26, .06, .06], AL_D),
            rod("flag_a", (.44, .7, -1.5), (.44, 1.7, -1.52), .018, AL, 1), ball("tip_a", [.44, 1.73, -1.52], .08, RED), rod("flag_b", (.3, 1.1, -1.5), (.3, 1.85, -1.53), .018, AL, 1), ball("tip_b", [.3, 1.87, -1.53], .08, RED)]
    # masts: the big dish at the front, the low gain antenna between the seats
    dish_at = (-.4, 1.9, .9)
    mast = [rod("mast", (-.4, .55, .92), (-.4, 1.86, .9), .03, AL, .5), rod("mast2", (0, .6, .15), (0, 1.9, .12), .022, AL, .5),
            cyl("lga", P(0, 1.95, .12), .09, .09, WH, round=.4), cyl("lga_tip", P(0, 2.03, .12), .04, .08, WH, round=.5), box("lga_arm", [0, 1.89, .12], [.04, .04, .2], AL_D),
            ball("tv", [.05, .98, .82], [.26, .26, .26], WH), rod("tv_post", (.05, .7, .82), (.05, .9, .82), .05, AL_D, 1), cyl("tv_lens", P(.05, .98, .96), .06, .07, DK, axis="z")]
    dish = [grp("dish", [lathe("bowl", [0, 0, 0], [[.06, 0], [.22, .035], [.38, .11], [.47, .2]], DISH),
                         lathe("hollow", [0, 0, 0], [[.02, .035], [.2, .07], [.36, .15], [.48, .26]], DISH, mode="sub"),
                         rod("feed", (0, .02, 0), (0, .37, 0), .018, AL, 1), cyl("feed_head", P(0, .38, 0), .04, .07, WH, round=.4),
                         grp("ribs", [box("rib", [0, .062, .2], [.012, .02, .34], "#b4a582", rotate=[-12, 0, 0])], repeat=rad(8, 0)) if False else cyl("boss", P(0, .03, 0), .08, .07, AL_D)],
                at=P(*dish_at), rotate=[48, -22, 0])]
    layers = [L("Aluminium_frame", frame, .4, .8), L("Aluminium_seats", seats, .4, .8), L("Cloth", cloth, .85), L("Aluminium_gear", boxes, .45, .6),
              L("Aluminium_rear", rear, .5, .5), L("Aluminium_mast", mast, .4, .7), L("Aluminium_dish", dish, .5, .4), L("Plastic_fenders", fenders, .6)]
    spots = ((X, ZW), (-X, ZW), (X, -ZW), (-X, -ZW))
    for i, (x, z) in enumerate(spots): layers += mesh_wheel(i+1, x, z)
    al = lambda: M("aluminium")
    tl = {"Aluminium_frame": al(), "Aluminium_seats": al(), "Cloth": M("canvas"), "Aluminium_gear": al(), "Aluminium_rear": al(), "Aluminium_mast": al(),
          "Aluminium_dish": M("aluminium", hollow=True), "Plastic_fenders": M("plastic")}
    tg = tags("moon_rover", ["lunar rover", "moon buggy", "lunar roving vehicle", "space buggy"], "ground", tl, setting=["space_station", "desert"],
              parts={"dish": {"layers": ["Aluminium_dish"], "joint": "ball", "pivot": P(*dish_at)}})
    wheeltags(tg, spots, R)
    about = "An open lunar roving vehicle: aluminium tube chassis, four chevron treaded mesh wheels under tan fenders, two webbed tube seats with a hand controller and console, gold battery boxes and camera at the front, a tilted dish antenna on its mast, round TV camera, tool pallet with chest, rake and whip aerials at the back."
    return about, tg, layers

# ============================================================ EJECTION SEAT
@design
def ejection_seat():
    GR, GR_D, GR_L, OL, OL_D, TAN, YE, BK, CH, RED, AMB = "#8a929b", "#4c525a", "#aab1b9", "#6d7445", "#565c36", "#c2a86a", "#f2bd1c", "#26292e", "#d0d5da", "#d0262c", "#ffa51e"
    tilt = -10  # back leans rearwards
    def back(n, kids): return grp(n, kids, at=[0, .46, -.17], rotate=[tilt, 0, 0])
    frame = [  # floor plate and rails
             box("base", [0, .025, -.06], [.66, .05, .62], GR_D, round=.2), box("base_rib", [.27, .06, -.06], [.07, .05, .66], GR, round=.2, mirror="x"),
             box("pedestal", [0, .17, -.1], [.4, .26, .36], GR_D, round=.15), box("strut", [.2, .18, .12], [.06, .3, .08], GR, mirror="x"),
             # bucket
             box("pan", [0, .32, .02], [.58, .1, .56], GR, round=.2),
             grp("sides", [poly("plate", [(-.3, .28), (.33, .28), (.33, .46), (.18, .56), (-.3, .66)], -.035, .035, GR)], at=[.31, 0, 0], rotate=[0, -90, 0], mirror="x"),
             box("armcap", [.32, .57, .2], [.1, .07, .26], GR_L, round=.35, mirror="x"), box("side_box", [.37, .42, -.1], [.07, .15, .26], GR_L, round=.2, mirror="x"),
             box("side_panel", [.352, .4, .14], [.02, .1, .2], GR_D, round=.2, mirror="x"),
             cyl("screws", P(.365, .33, -.2), .018, .02, CH, axis="x", repeat=lin(1, 1, 4, 0, 0, .13), mirror="x") if False else cyl("screw", P(.352, .33, 0), .018, .02, CH, axis="x", repeat=lin(1, 1, 4, 0, 0, .14), mirror="x"),
             back("frame", [box("plate", [0, .46, -.06], [.5, .98, .08], GR_D, round=.15),
                            box("rail", [.27, .5, -.09], [.07, 1.14, .11], GR, round=.15, mirror="x"),
                            box("rail_block", [.3, .75, -.09], [.08, .14, .15], GR_L, round=.2, repeat=lin(1, 2, 1, 0, .34, 0), mirror="x") if False else box("rail_block", [.3, .7, -.09], [.08, .14, .15], GR_L, round=.2, mirror="x"),
                            box("rail_block2", [.3, .3, -.09], [.08, .18, .14], GR_L, round=.2, mirror="x"),
                            cyl("gun", P(0, .5, -.16), .06, 1.14, GR, round=.3), cyl("gun2", P(0, 1.02, -.16), .075, .12, CH, round=.3),
                            cyl("bottle", P(.14, .42, -.15), .07, .46, OL_D, round=.6),
                            box("brace", [0, .9, -.11], [.56, .07, .05], GR_L), box("brace2", [0, .18, -.11], [.56, .07, .05], GR_L),
                            box("lamp", [.33, .6, -.05], [.04, .1, .06], AMB, round=.4, mirror="x")])]
    cushions = [box("seat_pad", [0, .43, .05], [.46, .13, .5], OL, round=.55), box("seat_front", [0, .43, .24], [.44, .14, .16], OL, round=.6),
                box("seam", [0, .5, .06], [.016, .06, .5], OL_D, mode="seam", blend=.008),
                box("thigh", [.245, .46, .05], [.09, .13, .46], OL_D, round=.6, mirror="x"),
                back("pad", [box("main", [0, .44, .03], [.4, .76, .12], OL, round=.5), box("wing", [.19, .5, .065], [.1, .6, .13], OL_D, round=.65, mirror="x"),
                             box("lumbar", [0, .2, .08], [.34, .2, .09], OL_D, round=.7), box("rib", [0, .52, .09], [.34, .015, .04], OL_D, mode="seam", blend=.008, repeat=lin(1, 3, 1, 0, .11, 0))])]
    head = [back("headbox", [box("chute", [0, 1.11, -.05], [.46, .34, .24], BK, round=.2), box("chute_face", [-.05, 1.11, .08], [.28, .26, .06], GR_D, round=.3),
                             box("flap", [-.05, 1.11, .11], [.22, .2, .025], BK, round=.3), box("top", [0, 1.3, -.07], [.4, .08, .2], GR_D, round=.35),
                             box("tab", [.17, 1.12, .085], [.05, .13, .03], RED, round=.3),
                             cyl("horn", P(.2, 1.34, -.06), .025, .12, CH, round=.3, mirror="x"), ball("horn_tip", [.2, 1.41, -.06], .06, YE, mirror="x"),
                             box("side", [.245, 1.08, -.05], [.04, .22, .18], GR, round=.2, mirror="x")])]
    belts = [back("harness", [box("strap", [.1, .66, .115], [.065, .62, .025], TAN, round=.2, mirror="x"), box("over", [.1, .97, .05], [.065, .05, .14], TAN, round=.3, mirror="x"),
                              box("buckle", [.1, .66, .132], [.085, .09, .025], CH, round=.3, mirror="x"), box("pad_end", [.1, .42, .132], [.085, .15, .03], BK, round=.4, mirror="x")]),
             rod("lap_l", (.23, .47, -.08), (.03, .525, .05), .025, TAN, 1, mirror="x"),
             box("buckle_mid", [0, .53, .06], [.13, .05, .11], CH, round=.3), box("release", [0, .565, .06], [.07, .03, .06], BK, round=.4),
             box("crotch", [0, .5, .18], [.07, .025, .24], TAN, round=.2), box("lap_pad", [.14, .505, .01], [.11, .045, .09], BK, round=.4, mirror="x")]
    # leg restraint loops and the firing handle
    def loop(n, pts, r=.024): return tube(n, pts, r, YE)
    handles = [grp("leg_loop", [loop("l", [(-.07, .3, .28), (-.08, .09, .52), (.08, .09, .52), (.07, .3, .28)]), loop("x", [(-.072, .2, .39), (.072, .2, .39)], .018),
                                box("grip", [0, .09, .52], [.14, .065, .065], BK, round=.5)], at=[.19, 0, 0], mirror="x"),
               tube("pull", [(-.07, .48, .3), (-.08, .6, .33), (.08, .6, .33), (.07, .48, .3)], .022, YE),
               box("pull_grip", [0, .6, .33], [.11, .05, .05], BK, round=.5)]
    layers = [L("Steel", frame, .45, .6), L("Leather", cushions, .7), L("Plastic_box", head, .6), L("Cloth_harness", belts, .8), L("Steel_handles", handles, .4, .5)]
    tl = {"Steel": M("steel", "painted", hollow=True), "Leather": M("leather"), "Plastic_box": M("plastic", hollow=True), "Cloth_harness": M("canvas"), "Steel_handles": M("steel", "painted")}
    tg = tags("ejection_seat", ["ejector seat", "jet seat", "pilot seat", "fighter jet seat"], "ground", tl, setting=["factory", "spaceship"])
    about = "A jet ejection seat: grey bucket and rails leaning back, olive padded cushions with side wings, black parachute box as headrest with two yellow tipped canopy breakers, tan harness with buckles, yellow firing handle and two leg restraint loops."
    return about, tg, layers

# ============================================================ BIPLANE
def planview(n, pts, y0, y1, c, **k):
    """Convex outline [(x, z)] extruded from y0 to y1."""
    return grp(n, [poly("plan", pts, -y1, -y0, c)], rotate=[90, 0, 0], **k)
@design
def biplane():
    RED, RED_D, CR, CR_D, WD, DK, CH, RB = "#c22f24", "#8e1f18", "#f0e8d2", "#cfc5a8", "#a8733c", "#2a2d33", "#c3c9cf", "#26282c"
    AY = 1.5
    prof = [[.07, 0], [.2, .7], [.42, 2.2], [.58, 3.5], [.64, 4.4], [.62, 5.3]]
    def fus(n, off, c, **k): return lathe(n, [0, AY, -3.6], [[r+off, h] for r, h in prof], c, rotate=[90, 0, 0], **k)
    pit = lambda c, z: cyl("cockpit", P(0, AY+.65, z), .3, .75, c, mode="sub", round=.15)
    body = [fus("fuselage", 0, RED), pit(DK, -.35), pit(DK, -1.4),
            grp("stripe", [fus("skin", .014, CR), box("band", [0, AY+.03, -.9], [2, .2, 3.6], CR, mode="intersect"), box("core", [0, AY, -.9], [.3, 2, 5], CR, mode="sub")]),
            *[grp(f"coaming{i}", [cyl("o", [0, 0, 0], .37, .1, DK, round=.7), cyl("i", [0, 0, 0], .29, .3, DK, mode="sub")], at=P(0, AY+r, z), rotate=[5, 0, 0]) for i, (r, z) in enumerate(((.56, -.35), (.49, -1.4)))],
            box("headrest", [0, AY+.55, -1.85], [.26, .24, .5], RED, round=.8)]
    seats = [box("seat", [0, AY+.18, z], [.4, .1, .4], WD, repeat=lin(1, 1, 1, 0, 0, 0)) if False else box(f"seat{i}", [0, AY+.3, z], [.56, .1, .3], "#6b4426", round=.3) for i, z in enumerate((-.45, -1.5))]
    cowl = [grp("ring", [lathe("cowl", [0, 0, 0], [[.62, 0], [.72, .14], [.73, .45], [.66, .62], [.56, .68]], RED), cyl("open", P(0, .68, 0), .55, .7, DK, mode="sub")], at=P(0, AY, 1.66), rotate=[90, 0, 0])]
    engine = [cyl("case", P(0, AY, 2.02), .22, .5, CH, axis="z", round=.3),
              grp("heads", [cyl("barrel", [0, .34, 0], .11, .4, "#585e66", round=.3)], at=P(0, AY, 2.08), repeat=rad(7, 0, "z")) if False else
              grp("heads", [grp(f"cyl{i}", [cyl("barrel", [0, .34, 0], .11, .42, "#6a7078", round=.35), box("cap", [0, .5, 0], [.13, .08, .2], DK, round=.4)], rotate=[0, 0, i*360/7]) for i in range(7)], at=P(0, AY, 2.08))]
    def wing(n, span, z, chord, y, col):
        return grp(n, [rrect("plan", span, chord, .55, -y-.065, -y+.065, col)], at=P(0, 0, z), rotate=[90, 0, 0])
    upper = wing("upper", 8.2, .75, 1.35, 2.72, CR)
    lower = wing("lower", 7.4, .3, 1.2, 1.0, CR)
    wings = [upper, lower,
             box("aileron_u", [2.9, 2.72, .3], [1.9, .2, .025], CR_D, mode="seam", blend=.02, mirror="x"), box("aileron_l", [2.55, 1.0, -.1], [1.7, .2, .025], CR_D, mode="seam", blend=.02, mirror="x"),
             ]
    marks = [grp("roundel", [cyl("red", P(0, 2.795, 0), .44, .02, RED), cyl("white", P(0, 2.808, 0), .26, .02, "#f7f3e6"), cyl("dot", P(0, 2.82, 0), .11, .02, RED),
                             cyl("red_under", P(0, 2.645, 0), .44, .02, RED), cyl("white_under", P(0, 2.632, 0), .26, .02, "#f7f3e6")], at=[3.15, 0, .75], mirror="x")]
    struts = []
    for i, (z0, z1) in enumerate(((.55, 1.1), (-.05, .4))):
        struts += [rod(f"inter{i}", (2.7, 1.02, z0), (2.8, 2.7, z1), .05, RED, 1, mirror="x"),
                   rod(f"cabane{i}", (.4, AY+.45, z0+.1), (.62, 2.7, z1+.05), .045, RED, 1, mirror="x")]
    struts += [rod("n_brace", (2.7, 1.02, .55), (2.8, 2.7, .4), .032, RED, 1, mirror="x"),
               rod("wire_a", (.5, 1.02, .35), (2.8, 2.7, .75), .042, CH, 1, mirror="x"), rod("wire_b", (2.7, 1.02, .35), (.62, 2.7, .75), .042, CH, 1, mirror="x"),
               rod("cab_x", (.4, AY+.45, .65), (-.62, 2.7, .75), .042, CH, 1, mirror="x")]
    tail = [planview("stab", [(-.2, -2.85), (.2, -2.85), (1.45, -3.2), (1.5, -3.5), (1.35, -3.7), (-1.35, -3.7), (-1.5, -3.5), (-1.45, -3.2)], AY+.11, AY+.21, CR),
            box("tip", [1.34, AY+.16, -3.45], [.3, .12, .5], RED, round=.6, mirror="x")]
    side = lambda n, pts, c, **k: grp(n, [poly("p", pts, -.06, .06, c)], rotate=[0, -90, 0], **k)
    fin = [side("fin", [(-3.45, AY+.08), (-2.4, AY+.3), (-3.05, AY+.82), (-3.4, AY+1.25), (-3.55, AY+1.25)], CR)]
    rudder = [side("rudder", [(-4.02, AY+.18), (-3.52, AY), (-3.5, AY+1.28), (-3.8, AY+1.35), (-4.02, AY+1.05)], RED),
              side("rudder_band", [(-3.8, AY+.3), (-3.68, AY+.3), (-3.68, AY+1.2), (-3.8, AY+1.2)], CR) | {"at": [0, 0, 0]},
              ]
    rudder[1] = grp("band", [box("b", [0, AY+.72, -3.76], [.14, .8, .12], CR, round=.2)])
    gear = [rod("leg", (.3, 1.1, 1.3), (.82, .42, 1.3), .065, RED, .5, mirror="x"), rod("leg_back", (.3, 1.05, .5), (.82, .42, 1.3), .05, RED, .5, mirror="x"),
            rod("axle", (-.98, .42, 1.3), (.98, .42, 1.3), .045, DK, .3),
            rod("skid", (0, AY-.1, -3.05), (0, .88, -3.35), .05, DK, 1), box("shoe", [0, .86, -3.4], [.14, .07, .26], DK, round=.6)]
    prop = [grp("blades", [box("hub", [0, 0, 0], [.24, .24, .14], WD, round=.6), grp("blade", [ball("b", [0, .62, 0], [.24, 1.15, .07], WD), ball("tip", [0, 1.08, 0], [.17, .3, .075], CR)], rotate=[0, 0, 0]),
                           grp("blade2", [ball("b", [0, -.62, 0], [.24, 1.15, .07], WD), ball("tip", [0, -1.08, 0], [.17, .3, .075], CR)])], at=P(0, AY, 2.52), rotate=[0, 0, 35]),
            lathe("spinner", [0, AY, 2.5], [[.19, 0], [.17, .12], [.09, .22], [.0, .26]], CH, rotate=[90, 0, 0]), cyl("shaft", P(0, AY, 2.38), .09, .28, CH, axis="z")]
    glass = [grp(f"screen{i}", [rrect("p", .46, .26, .1, -.02, .02, "#7da3bb")], at=P(0, AY+y, z), rotate=[-22, 0, 0]) for i, (y, z) in enumerate(((.7, .02), (.63, -1.03)))]
    def plane_wheel(i, x):
        s = 1 if x > 0 else -1
        t = [cyl("tyre", [0, 0, 0], .42, .2, RB, axis="x", round=.8), cyl("bore", [0, 0, 0], .25, .5, DK, axis="x", mode="sub")]
        r = [cyl("disc", [0, 0, 0], .27, .14, RED, axis="x", round=.3), cyl("cap", P(s*.08, 0, 0), .09, .08, CH, axis="x", round=.6)]
        return [L(f"Rubber_wheel_{i}", [grp("wheel", t, at=P(x, .42, 1.3))], .9), L(f"Steel_wheel_{i}", [grp("wheel", r, at=P(x, .42, 1.3))], .4, .8)]
    layers = [L("Canvas_fuselage", body, .55), L("Leather_seats", seats, .7), L("Steel_cowl", cowl, .35, .7), L("Steel_engine", engine, .4, .9),
              L("Canvas_wings", wings, .6), L("Canvas_marks", marks, .6), L("Steel_struts", struts, .4, .6), L("Canvas_tail", tail+fin, .6), L("Canvas_rudder", rudder, .6),
              L("Steel_gear", gear, .4, .6), L("Wood_prop", prop[:1], .35), L("Steel_spinner", prop[1:], .3, .9), L("Clear_glass", glass, .05)]
    spots = ((.98, 1.3), (-.98, 1.3))
    layers += plane_wheel(1, .98) + plane_wheel(2, -.98)
    cv = lambda h=False: M("canvas", "painted", **({"hollow": True} if h else {}))
    tl = {"Canvas_fuselage": cv(True), "Leather_seats": M("leather"), "Steel_cowl": M("aluminium", "painted", hollow=True), "Steel_engine": M("steel"), "Canvas_wings": cv(True), "Canvas_marks": cv(), "Steel_struts": M("steel", "painted"),
          "Canvas_tail": cv(True), "Canvas_rudder": cv(True), "Steel_gear": M("steel", "painted"), "Wood_prop": M("lumber", "varnished"), "Steel_spinner": M("aluminium"), "Clear_glass": M("clear_glass")}
    parts = {"propeller": {"layers": ["Wood_prop", "Steel_spinner"], "joint": "spin", "pivot": [0, AY, 2.52], "axis": [0, 0, 1]},
             "rudder": {"layers": ["Canvas_rudder"], "joint": "hinge", "pivot": [0, AY+.6, -3.52], "axis": [0, 1, 0]}}
    tg = tags("biplane", ["old plane", "propeller plane", "stunt plane", "vintage airplane"], "ground", tl, setting=["road", "farm"], parts=parts)
    wheeltags(tg, spots, .42); 
    for i, (x, z) in enumerate(spots): tg["parts"][f"wheel_{i+1}"]["pivot"] = [x, .42, z]
    about = "A two-wing propeller plane: red fuselage with a cream stripe and two open cockpits, ringed radial engine with seven cylinders, wooden propeller, cream wings with red and white roundels, struts and bracing wires, fin and rudder, spoked legs with two wheels and a tail skid."
    return about, tg, layers

# ============================================================ LIFEBOAT (rigid inflatable)
@design
def lifeboat():
    OR, OR_D, BK, WH, GR, GR_D, CH, SEAT, GL, LAMP = "#f0621d", "#b84710", "#222428", "#ecebe5", "#8b9299", "#555b63", "#c9ced4", "#2b2f36", "#6d94ad", "#e8632a"
    ty = .98
    half = [(1.2, ty-.04, -3.0), (1.28, ty-.02, -1.2), (1.25, ty, .6), (1.02, ty+.05, 2.0), (.62, ty+.12, 2.95)]
    path = half + [(0, ty+.17, 3.35)] + [(-x, y, z) for x, y, z in half[::-1]]
    tube_ = [spl("tube", [(x, y, z, .34) for x, y, z in []] or path, OR)]
    tube_[0].update({"radius": .34} if False else {})
    tube_[0]["points"] = [[r4(x), r4(y), r4(z), .34] for x, y, z in path]
    ends = [lathe("endcap", [0, 0, 0], [[.34, 0], [.3, .14], [.18, .42], [.07, .5]], GR_D, rotate=[-90, 0, 0]) | {"at": [1.2, ty-.04, -2.98]}]
    ends = [grp("caps", ends, mirror="x")]
    def off(d, dy): 
        out = []
        for x, y, z in path:
            n = math.hypot(x, max(z-.6, 0)*.62) or 1
            out.append([r4(x + d*x/n), r4(y+dy), r4(z + d*(max(z-.6, 0)*.62)/n), .085])
        return out
    strake = [{**spl("strake", path, BK), "points": off(.31, -.04)}]
    grips = [box("patch", [1.0, ty+.31, z], [.14, .07, .42], BK, round=.6, mirror="x") for z in (-2.2, -1.1, .0, 1.1)] if False else [box("patch", [1.26, ty+.3, -.6], [.16, .08, .44], BK, round=.6, repeat=lin(1, 1, 4, 0, 0, 1.0), mirror="x")]
    # hard V hull under the tube
    hull = [grp("vee", [poly("section", [(-1.08, .78), (-.82, .42), (0, .08), (.82, .42), (1.08, .78)], -2.95, 3.1, WH),
                        side_view("keel", [(-2.95, 0), (1.3, 0), (3.1, .78), (3.1, 1.0), (-2.95, 1.0)], 1.3, WH, mode="intersect"),
                        planview("plan", [(-1.15, -2.95), (1.15, -2.95), (1.15, .9), (.6, 2.55), (0, 3.15), (-.6, 2.55), (-1.15, .9)], 0, 1.0, WH, mode="intersect")])]
    deck = [planview("floor", [(-1.05, -2.95), (1.05, -2.95), (1.05, .8), (.55, 2.45), (0, 2.9), (-.55, 2.45), (-1.05, .8)], .72, .82, GR),
            planview("transom", [(-1.05, -2.98), (1.05, -2.98), (1.05, -2.76), (-1.05, -2.76)], .5, 1.22, OR_D),
            box("locker", [0, .97, 1.9], [.8, .32, .7], GR_D, round=.3), box("locker_lid", [0, 1.15, 1.9], [.7, .06, .6], WH, round=.4)]
    console = [grp("con", [poly("body", [(-.1, .8), (.95, .8), (.95, 1.55), (.6, 1.95), (-.1, 1.95)], -.42, .42, OR)], rotate=[0, -90, 0]),
               box("panel", [0, 1.55, -.11], [.6, .42, .05], BK, round=.15), box("hatch", [0, 1.25, .96], [.5, .5, .04], BK, round=.2),
               grp("wheel", [cyl("o", [0, 0, 0], .22, .05, BK, axis="z", round=.7), cyl("i", [0, 0, 0], .17, .2, BK, axis="z", mode="sub"), box("spoke", [0, 0, 0], [.38, .035, .04], BK), box("spoke2", [0, -.09, 0], [.035, .18, .04], BK)], at=P(0, 1.68, -.27), rotate=[22, 0, 0]),
               rod("column", (0, 1.66, -.25), (0, 1.55, -.08), .04, BK, 1)]
    rail = [tube("screen_frame", [(-.38, 1.92, .5), (-.38, 2.46, .34), (.38, 2.46, .34), (.38, 1.92, .5)], .035, CH)]
    glass = [grp("screen", [rrect("p", .74, .5, .06, -.012, .012, GL)], at=P(0, 2.2, .42), rotate=[-16, 0, 0])]
    seats = [grp("seat", [box("post", [0, 1.02, 0], [.36, .46, .42], OR_D, round=.15), box("pad", [0, 1.3, .02], [.44, .14, .5], SEAT, round=.55), box("back", [0, 1.64, -.24], [.44, .56, .14], SEAT, round=.55)], at=[.35, 0, -.9], mirror="x")]
    arch = [tube("legs", [(.95, .85, -1.75), (.82, 2.25, -2.05), (.55, 2.75, -2.15)], .06, CH, mirror="x"), tube("legs_b", [(.95, .85, -2.6), (.82, 2.25, -2.5), (.55, 2.75, -2.35)], .06, CH, mirror="x"),
            rod("top_f", (-.6, 2.75, -2.15), (.6, 2.75, -2.15), .055, CH, 1), rod("top_b", (-.6, 2.75, -2.35), (.6, 2.75, -2.35), .055, CH, 1),
            box("rungs", [.89, 1.45, -2.28], [.07, .06, .64], CH, repeat=lin(1, 1, 1, 0, 0, 0), mirror="x"), box("rung2", [.83, 2.0, -2.28], [.07, .06, .52], CH, mirror="x"),
            box("plate", [0, 2.78, -2.25], [.5, .08, .28], CH, round=.3), cyl("beacon", P(0, 2.89, -2.25), .11, .18, LAMP, round=.6), cyl("dome", P(.3, 2.85, -2.25), .13, .12, WH, round=.6),
            rod("aerial", (.55, 2.75, -2.25), (.55, 3.8, -2.3), .02, BK, 1, mirror="x")]
    motor = [box("cowl", [0, 1.45, -3.35], [.56, .5, .72], GR, round=.6), box("cowl_top", [0, 1.7, -3.37], [.46, .2, .58], GR_D, round=.8), box("band", [0, 1.3, -3.35], [.59, .07, .75], BK, round=.5),
             box("mid", [0, .95, -3.3], [.22, .7, .36], GR_D, round=.3), box("bracket", [0, 1.1, -3.03], [.42, .42, .2], BK, round=.2),
             box("leg", [0, .46, -3.32], [.11, .62, .24], GR_D, round=.3), box("plate", [0, .46, -3.34], [.44, .05, .42], GR_D, round=.4),
             cyl("gear", P(0, .24, -3.34), .12, .46, GR_D, axis="z", round=.6), box("skeg", [0, .08, -3.3], [.05, .18, .24], GR_D, round=.3)]
    screw = [cyl("hub", P(0, .24, -3.62), .07, .14, CH, axis="z", round=.5), grp("blades", [ball("b", [0, .13, 0], [.14, .2, .04], CH, rotate=[0, 28, 0])], at=P(0, .24, -3.62), repeat=rad(3, 0, "z")) if False else
             grp("blades", [grp(f"bl{i}", [ball("b", [0, .13, 0], [.15, .22, .045], CH, rotate=[0, 28, 0])], rotate=[0, 0, i*120]) for i in range(3)], at=P(0, .24, -3.62))]
    layers = [L("Rubber_tube", tube_+ends, .6), L("Rubber_strake", strake+grips, .85), L("Plastic_hull", hull, .35), L("Plastic_deck", deck, .6),
              L("Plastic_console", console, .45), L("Aluminium_screen", rail, .35, .9), L("Clear_glass", glass, .05), L("Leather_seats", seats, .7),
              L("Aluminium_arch", arch, .35, .8), L("Steel_motor", motor, .4, .5), L("Steel_screw", screw, .3, .9)]
    tl = {"Rubber_tube": M("rubber", hollow=True), "Rubber_strake": M("rubber"), "Plastic_hull": M("plastic", hollow=True), "Plastic_deck": M("plastic", hollow=True),
          "Plastic_console": M("plastic", hollow=True), "Aluminium_screen": M("aluminium"), "Clear_glass": M("clear_glass"), "Leather_seats": M("leather"),
          "Aluminium_arch": M("aluminium"), "Steel_motor": M("aluminium", "painted", hollow=True), "Steel_screw": M("steel")}
    parts = {"motor": {"layers": ["Steel_motor", "Steel_screw"], "joint": "hinge", "pivot": [0, 1.1, -3.05], "axis": [0, 1, 0]},
             "screw": {"layers": ["Steel_screw"], "joint": "spin", "pivot": [0, .24, -3.62], "axis": [0, 0, 1], "on": "motor"}}
    parts["motor"]["layers"] = ["Steel_motor"]
    tg = tags("lifeboat", ["rescue boat", "inflatable boat", "dinghy", "rib"], "water", tl, setting=["harbour", "ship"], parts=parts)
    about = "A rigid inflatable rescue boat: fat orange tube with a black rubbing strake and grab patches over a white V hull, grey deck, orange steering console with wheel and windscreen, two seats, aluminium arch with beacon and aerials, outboard motor with a three bladed screw."
    return about, tg, layers

# ============================================================ HOUSEBOAT
@design
def houseboat():
    WH, TRIM, GR, GR_D, WOOD, WOOD_D, FR, GL, IN, CH, CUSH, BLUE = "#eeeae0", "#9aa1a9", "#9aa3ad", "#6b737c", "#c08d55", "#8a5f36", "#3d434b", "#587e99", "#4b4f56", "#c9ced4", "#e6e1d2", "#8ec3da"
    pont = [grp("pontoon", [cyl("tube", P(0, .6, -.5), .6, 10.0, GR, axis="z", round=.12), lathe("nose", [0, .6, 4.45], [[.6, 0], [.56, .4], [.42, .85], [.2, 1.2], [.06, 1.3]], GR, rotate=[90, 0, 0]),
                             cyl("cap", P(0, .6, -5.55), .5, .25, GR_D, axis="z", round=.4),
                             grp("bands", [cyl("o", [0, 0, 0], .63, .1, GR_D, axis="z"), cyl("i", [0, 0, 0], .55, .4, GR_D, axis="z", mode="sub")], at=[0, .6, -.5], repeat=lin(1, 1, 5, 0, 0, 2.2))], at=[1.55, 0, 0], mirror="x")]
    DY = 1.36   # deck top
    deck = [top_view("slab", 2.4, -5.9, 5.9, .7, GR, y0=1.1, y1=1.3),
            box("brace", [0, 1.14, -.2], [3.0, .14, .3], GR_D, repeat=lin(1, 1, 5, 0, 0, 2.2))]
    planks = [top_view("boards", 2.28, -5.78, 5.78, .6, WOOD, y0=1.28, y1=DY),
              box("seam", [0, DY, 0], [.022, .04, 12], WOOD_D, mode="seam", blend=.015, repeat=lin(13, 1, 1, .34, 0, 0))]
    # cabin
    Z0, Z1, HW, TOP = -3.9, 2.4, 1.72, 3.78
    def wall_hole(n, x, z, w, y0, y1): return box(n, P(x, (y0+y1)/2, z), [.4, r4(y1-y0), w], IN, mode="sub")
    def end_hole(n, x, z, w, y0, y1): return box(n, P(x, (y0+y1)/2, z), [w, r4(y1-y0), .4], IN, mode="sub")
    side_w = [(-2.95, 1.0, 2.25, 3.2), (-1.35, 1.3, 2.15, 3.2), (.35, 1.0, 2.15, 3.2), (1.6, .8, 2.15, 3.2)]
    cabin = [box("walls", [0, (1.34+TOP)/2, (Z0+Z1)/2], [2*HW, TOP-1.34, Z1-Z0], WH, round=.03),
             box("hollow", [0, (1.34+TOP)/2, (Z0+Z1)/2], [2*HW-.16, TOP-1.54, Z1-Z0-.16], IN, mode="sub"),
             *[wall_hole(f"w{i}{s}", s*HW, z, w, y0, y1) for i, (z, w, y0, y1) in enumerate(side_w) for s in (1, -1)],
             end_hole("door_hole", 0, Z1, 1.3, DY, 3.35), end_hole("front_win", 1.2, Z1, .68, 2.0, 3.3), end_hole("front_win2", -1.2, Z1, .68, 2.0, 3.3),
             end_hole("back_win", .7, Z0, 1.1, 2.2, 3.2), end_hole("back_door", -.9, Z0, .8, DY, 3.2),
             box("skirt", [0, 1.46, (Z0+Z1)/2], [2*HW+.06, .2, Z1-Z0+.06], TRIM, round=.05) if False else grp("skirt", [box("o", [0, 1.45, (Z0+Z1)/2], [2*HW+.07, .2, Z1-Z0+.07], TRIM), box("i", [0, 1.45, (Z0+Z1)/2], [2*HW-.1, .5, Z1-Z0-.1], TRIM, mode="sub"), end_hole("dg", 0, Z1, 1.3, 1.3, 1.7), end_hole("bg", -.9, Z0, .8, 1.3, 1.7)]),
             # inside: a berth, a counter and a table seen through the windows
             box("bed", [-1.0, 1.7, -2.9], [1.2, .6, 1.7], CUSH, round=.3), box("counter", [1.3, 1.85, -1.0], [.6, 1.0, 1.8], WOOD_D, round=.05), box("sofa", [-1.3, 1.65, .7], [.6, .55, 1.6], "#5d7f96", round=.3)]
    frames, glass = [], []
    for i, (z, w, y0, y1) in enumerate(side_w):
        frames += [grp(f"fr{i}", [box("o", [0, (y0+y1)/2, z], [.07, y1-y0+.14, w+.14], FR, round=.1), box("i", [0, (y0+y1)/2, z], [.3, y1-y0-.04, w-.04], FR, mode="sub")], at=[HW+.01, 0, 0], mirror="x")]
        glass += [box(f"g{i}", [HW-.05, (y0+y1)/2, z], [.03, y1-y0+.02, w+.02], GL, mirror="x")]
    for n, x, z, w, y0, y1 in (("fa", 1.2, Z1+.01, .68, 2.0, 3.3), ("fb", -1.2, Z1+.01, .68, 2.0, 3.3), ("ba", .7, Z0-.01, 1.1, 2.2, 3.2)):
        frames += [grp(n, [box("o", [x, (y0+y1)/2, z], [w+.14, y1-y0+.14, .07], FR, round=.1), box("i", [x, (y0+y1)/2, z], [w-.04, y1-y0-.04, .3], FR, mode="sub")])]
        glass += [box("g"+n, [x, (y0+y1)/2, z + (-.06 if z > 0 else .06)], [w+.02, y1-y0+.02, .03], GL)]
    def door(n, x, z, w, y1):
        leaf = [grp("frame", [box("o", [x, (DY+y1)/2, z], [w, y1-DY, .07], FR), box("i", [x, (DY+y1)/2+.04, z], [w-.2, y1-DY-.3, .3], FR, mode="sub")]),
                box("handle", [x+w*.32, 2.2, z+(.06 if z > 0 else -.06)], [.05, .3, .05], CH, round=.5)]
        return leaf, [box("pane", [x, (DY+y1)/2+.04, z], [w-.18, y1-DY-.28, .03], GL)]
    d1, g1 = door("front", -.33, Z1-.02, .66, 3.35); d2, g2 = door("fixed", .33, Z1-.05, .66, 3.35); d3, g3 = door("back", -.9, Z0+.02, .8, 3.2)
    frames += d2 + d3; glass += g2 + g3
    roof = [top_view("roof", 2.08, -4.35, 3.05, .45, TRIM, y0=TOP-.02, y1=TOP+.14)]
    rdeck = [top_view("boards", 1.96, -4.23, 2.93, .36, WOOD, y0=TOP+.12, y1=TOP+.2), box("seam", [0, TOP+.2, -.6], [.022, .04, 7.4], WOOD_D, mode="seam", blend=.015, repeat=lin(11, 1, 1, .34, 0, 0))]
    def posts(n, a, b, k, y0, y1):
        (ax, az), (bx, bz) = a, b
        step = [(bx-ax)/(k-1), (bz-az)/(k-1)]
        return grp(n, [rod("post", (0, y0, 0), (0, y1, 0), .035, CH, .3)], at=P((ax+bx)/2, 0, (az+bz)/2), repeat={"linear": [k if abs(step[0]) > 1e-6 else 1, 1, k if abs(step[0]) <= 1e-6 else 1], "steps": [r4(step[0]), 0, r4(step[1])]})
    def railing(n, path, counts, y0, h):
        out = []
        for i, (a, b) in enumerate(zip(path, path[1:])):
            out += [posts(f"{n}p{i}", a, b, counts[i], y0-.02, y0+h), rod(f"{n}top{i}", (a[0], y0+h, a[1]), (b[0], y0+h, b[1]), .045, CH, 1), rod(f"{n}mid{i}", (a[0], y0+h*.52, a[1]), (b[0], y0+h*.52, b[1]), .022, CH, 1)]
        return out
    rails = railing("front", [(.55, 5.65), (2.15, 5.3), (2.2, 2.4), (2.2, -3.9), (2.15, -5.3), (.5, -5.65)], [3, 4, 7, 3, 3], DY, .95)
    rails = [grp("main_rail", rails, mirror="x")]
    ry = TOP+.2
    rails += [grp("roof_rail", railing("roof", [(0, 2.85), (1.86, 2.85), (1.86, -4.15), (.45, -4.15)], [3, 7, 3], ry, .9), mirror="x")]
    screen = [box("windbreak", [0, ry+.38, 2.8], [3.5, .55, .04], BLUE)]
    furn = [cyl("table_top", P(.0, ry+.66, -.4), .55, .07, WH, round=.4), cyl("table_leg", P(0, ry+.32, -.4), .06, .66, CH), cyl("table_foot", P(0, ry+.03, -.4), .3, .06, CH, round=.5),
            *[grp(f"chair{i}", [box("seat", [0, ry+.42, 0], [.46, .08, .46], CUSH, round=.4), box("back", [0, ry+.72, -.21], [.46, .46, .08], CUSH, round=.4), box("legs", [.18, ry+.2, .18], [.05, .42, .05], CH, mirror="xz") if False else box("leg", [0, ry+.2, 0], [.05, .42, .05], CH, repeat=lin(2, 1, 2, .36, 0, .36))], at=P(x, 0, z), rotate=[0, a, 0]) for i, (x, z, a) in enumerate(((-.9, -.4, 90), (.9, -.4, -90), (0, -1.3, 0)))],
            grp("lounger", [box("bed", [0, ry+.3, 0], [.7, .12, 1.5], CUSH, round=.4), box("rest", [0, ry+.55, -.82], [.7, .12, .62], CUSH, round=.4, rotate=[52, 0, 0]), box("leg", [0, ry+.13, 0], [.06, .28, .06], CH, repeat=lin(2, 1, 2, .56, 0, 1.2))], at=[.9, 0, -2.7], mirror="x")]
    ladder = [rod("side_a", (1.0, DY, -4.75), (1.0, ry+.9, -4.28), .045, CH, 1), rod("side_b", (1.5, DY, -4.75), (1.5, ry+.9, -4.28), .045, CH, 1),
              grp("rungs", [cyl("rung", [0, 0, 0], .032, .5, CH, axis="x", repeat={"linear": [1, 8, 1], "steps": [0, .3, .0535]})], at=P(1.25, 2.75, -4.5))]
    layers = [L("Aluminium_pontoons", pont, .35, .8), L("Aluminium_deck", deck, .4, .7), L("Wood_deck", planks, .7), L("Wood_cabin", cabin, .6),
              L("Aluminium_frames", frames, .4, .6), L("Aluminium_door", d1, .4, .6), L("Clear_glass", glass, .05), L("Clear_glass_door", g1, .05),
              L("Aluminium_roof", roof, .5, .4), L("Wood_roofdeck", rdeck, .7), L("Aluminium_rails", rails+ladder, .35, .8), L("Clear_glass_windbreak", screen, .1), L("Plastic_furniture", furn, .5)]
    al = lambda **k: M("aluminium", **k)
    tl = {"Aluminium_pontoons": al(hollow=True), "Aluminium_deck": al(hollow=True), "Wood_deck": M("teak"), "Wood_cabin": M("plywood", "painted", hollow=True),
          "Aluminium_frames": al(), "Aluminium_door": al(), "Clear_glass": M("clear_glass"), "Clear_glass_door": M("clear_glass"), "Aluminium_roof": al(hollow=True),
          "Wood_roofdeck": M("teak"), "Aluminium_rails": al(), "Clear_glass_windbreak": M("clear_glass"), "Plastic_furniture": M("plastic")}
    parts = {"door": {"layers": ["Aluminium_door", "Clear_glass_door"], "joint": "slide", "pivot": [-.33, 2.3, r4(Z1-.02)], "axis": [1, 0, 0]}}
    tg = tags("houseboat", ["house boat", "pontoon boat", "floating home", "party boat"], "water", tl, setting=["harbour", "home"], parts=parts)
    about = "A pontoon houseboat: two grey floats, a planked deck with railings, a white cabin with framed windows and a sliding glass door, berth, counter and sofa inside, and a railed sun deck on the roof with a glass windbreak, table, chairs, loungers and a ladder."
    return about, tg, layers

# ============================================================ CRUISE SHIP
@design
def cruise_ship():
    WH, WH2, BLUE, DK, GL, OR, DECK, CH, TILE, RED = "#eef1f2", "#d3dbe0", "#1d4f95", "#2e3b4c", "#4d7a9d", "#ee6a22", "#b9936a", "#aab3bb", "#77c6dc", "#c73a2c"
    HB = 14.0
    outline = [(-12, -90), (12, -90), (HB, -80), (HB, 38), (12.2, 58), (8, 76), (3, 88), (0, 91), (-3, 88), (-8, 76), (-12.2, 58), (-HB, 38), (-HB, -80)]
    def hullform(c, y0, y1, grow=0):
        return [planview("plan", [(x*(1+grow), z) for x, z in outline], y0, y1, c),
                side_view("profile", [(-87, 0), (80, 0), (92.5, 17), (-90.5, 17), (-90.5, 8)], 16, c, mode="intersect")]
    def row(n, x, y, z0, count, step, w, h, c, depth=1.6, m="x"):
        return box(n, P(x, y, z0+step*(count-1)/2), [depth, h, w], c, mode="sub", repeat=lin(1, 1, count, 0, 0, step), mirror=m)
    white = [*hullform(WH, 0, 17),
             row("ports_low", HB, 7.2, -76, 36, 3.1, 1.3, 1.3, DK), row("ports_high", HB, 11.2, -76, 36, 3.1, 1.4, 1.7, DK),
             box("rail_line", [0, 15.2, -5], [40, .45, 190], WH2, mode="seam", blend=.3)]
    blue = [grp("waterline", [*hullform(BLUE, 0, 3.4, .012), ])]
    # superstructure decks: (rear z, front z, half width)
    decks = [(-82, 62, 13.4), (-78, 57, 13.6), (-66, 52, 13.6), (-62, 47, 13.0), (-52, 38, 12.0), (-40, 24, 10.0)]
    H = 3.4
    def rplan(n, hw, z0, z1, y0, y1, c, **k):
        return planview(n, [(-hw+1.5, z0), (hw-1.5, z0), (hw, z0+2.5), (hw, z1-10), (hw*.78, z1-3.5), (hw*.4, z1), (-hw*.4, z1), (-hw*.78, z1-3.5), (-hw, z1-10), (-hw, z0+2.5)], y0, y1, c, **k)
    sup, glass = [], []
    for i, (z0, z1, hw) in enumerate(decks):
        y = 17+H*i
        sup += [rplan(f"deck{i}", hw, z0, z1, y-.05, y+H, WH), rplan(f"slab{i}", hw+.8, z0-.8, z1+.8, y+H-.5, y+H, WH)]
    n_top = len(decks)
    for i, (z0, z1, hw) in enumerate(decks):
        y = 17+H*i
        k = int((z1-z0-18)/2.9)
        if i == 0:
            continue
        sup += [row(f"cabins{i}", hw, y+1.4, z0+5, k, 2.9, 1.9, 2.1, DK, depth=2.0)]
        # windows across the curved front
        sup += [box(f"front{i}", [0, y+1.45, z1], [hw*.7, 1.6, 1.2], DK, mode="sub", repeat=lin(1, 1, 1, 0, 0, 0))]
        glass += [box(f"frontglass{i}", [0, y+1.45, z1-.75], [hw*.72, 1.8, .3], GL)]
    # the boat deck: a deep recess along the first deck with the lifeboats in it
    sup += [box("boat_bay", [13.4, 19.6, -12], [4.4, 4.6, 92], WH2, mode="sub", mirror="x"), row("end_cab_a", 13.4, 18.6, -75, 6, 2.9, 1.9, 1.6, DK), row("end_cab_f", 13.4, 18.6, 38, 5, 2.9, 1.9, 1.6, DK)]
    boats = [grp("boat", [ball("hull", [0, 0, 0], [3.6, 3.0, 9.4], OR), box("low", [0, -1.0, 0], [3.7, 1.4, 9.0], WH2, round=.6) if False else ball("keel", [0, -.45, 0], [3.3, 2.6, 8.6], WH2),
                          box("win", [1.62, .45, 0], [.35, .55, 4.6], DK, round=.5), box("davit", [-1.0, 1.9, 3.0], [2.2, .7, .7], CH, repeat=lin(1, 1, 2, 0, 0, -6) ) if False else box("davit", [-.9, 1.7, 0], [2.2, 1.0, .8], CH, repeat=lin(1, 1, 2, 0, 0, 6.0))],
                 at=[0, 0, 0], repeat=lin(1, 1, 8, 0, 0, 11.3))]
    boats = [grp("lifeboats", boats, at=[13.0, 19.4, -12], mirror="x")]
    ytop = 17+H*n_top
    # bridge wings
    sup += [box("bridge", [0, 17+H*3+1.7, 45], [31, 3.2, 4.0], WH, round=.2), box("bridge_win", [0, 17+H*3+2.0, 47.2], [30, 1.5, 1.6], DK, mode="sub")]
    glass += [box("bridge_glass", [0, 17+H*3+2.0, 46.3], [29.8, 1.6, .4], GL)]
    # pool deck aft of the third deck
    y2 = 17+H*2
    pool = [box("surround", [0, y2+.2, -71], [20, .5, 13], DECK), box("rim", [0, y2+.7, -71], [11, 1.0, 8], WH, round=.2), box("basin", [0, y2+1.0, -71], [9.4, 1.2, 6.4], TILE, mode="sub"),
            box("lounger", [-8, y2+.8, -75], [1.6, .9, 3.4], "#e8b23c", round=.3, repeat=lin(2, 1, 3, 16, 0, 4.0)) if False else grp("loungers", [box("l", [0, 0, 0], [3.2, .9, 1.5], "#e8b23c", round=.3, repeat=lin(1, 1, 4, 0, 0, 3.0))], at=[8.2, y2+.85, -71], mirror="x"),
            box("top_deck", [0, ytop+.1, -9], [17, .3, 54], DECK)]
    funnel = [grp("stack", [poly("side", [(-36, ytop-.5), (-18, ytop-.5), (-24, ytop+13), (-33, ytop+13)], -4.6, 4.6, WH)], rotate=[0, -90, 0]) if False else
              grp("stack", [poly("side", [(-34, ytop-.5), (-18, ytop-.5), (-25, ytop+12), (-33, ytop+12)], -4.4, 4.4, WH)], rotate=[0, -90, 0]),
              grp("blue_top", [poly("side", [(-33.4, ytop+7), (-22.2, ytop+7), (-25, ytop+12), (-33, ytop+12)], -4.55, 4.55, BLUE)], rotate=[0, -90, 0]),
              cyl("pipe", P(-1.8, ytop+13.2, -31.3), 1.1, 3.2, DK, repeat=lin(1, 1, 2, 0, 0, 3.4)), cyl("pipe2", P(1.8, ytop+13.2, -31.3), 1.1, 3.2, DK, repeat=lin(1, 1, 2, 0, 0, 3.4)),
              box("fin", [0, ytop+3, -36], [12, 1.0, 5], BLUE, round=.3)]
    mast = [grp("mast", [poly("side", [(14, ytop-.5), (21, ytop-.5), (17, ytop+13), (15, ytop+13)], -.9, .9, WH)], rotate=[0, -90, 0]),
            box("yard", [0, ytop+8, 16.6], [12, .9, 1.2], WH, round=.3), box("yard2", [0, ytop+11.5, 16], [7, .8, 1.0], WH, round=.3), cyl("pole", P(0, ytop+15, 16), .45, 5, CH),
            box("radar", [0, ytop+14, 16], [4.5, .7, .9], CH, round=.3), ball("lamp", [0, ytop+17.8, 16], 1.3, RED),
            ball("dome", [6, ytop+2.3, 4], [5, 5, 5], WH, mirror="x"), cyl("dome_foot", P(6, ytop+.5, 4), 1.4, 1.4, WH, mirror="x"),
            ball("dome2", [0, ytop+2, -45], [4, 4, 4], WH), cyl("dome2_foot", P(0, ytop-1.0, -45), 1.0, 3.0, WH)]
    mast += [box("dome2_base", [0, ytop-H-.2, -45], [2, 1, 2], WH)] if False else []
    bow = [planview("foredeck", [(-10.6, 62), (10.6, 62), (7, 76), (2.4, 87), (0, 89), (-2.4, 87), (-7, 76)], 16.8, 17.25, DECK),
           cyl("winch", P(3, 17.8, 72), 1.0, 1.6, CH, axis="x", round=.3, mirror="x"), rod("jackstaff", (0, 17, 87), (0, 24, 88), .4, CH, 1)]
    anchors = [box("anchor_well", [9.3, 13, 70], [1.6, 3.6, 3.0], DK, round=.4, mirror="x")]
    layers = [L("Steel_hull", white+anchors[:0], .4, .3), L("Steel_waterline", blue, .4, .3), L("Steel_super", sup, .4, .2), L("Clear_glass", glass, .05),
              L("Plastic_boats", boats, .45), L("Wood_decking", pool+bow[:1], .7), L("Steel_funnel", funnel, .4, .3), L("Steel_mast", mast+bow[1:], .35, .4)]
    tl = {"Steel_hull": steel(), "Steel_waterline": steel(), "Steel_super": steel(), "Clear_glass": M("clear_glass"), "Plastic_boats": M("plastic", hollow=True),
          "Wood_decking": M("teak", hollow=True), "Steel_funnel": steel(), "Steel_mast": M("steel", "painted", hollow=True)}
    tg = tags("cruise_ship", ["cruise liner", "ocean liner", "passenger ship", "big ship"], "water", tl, setting=["harbour", "ship"],
              sockets={"pool": {"for": "water", "at": [0, r4(y2+.9), -71], "size": 8.0}, "smoke": {"for": "smoke", "at": [0, r4(ytop+15), -30], "size": 3.0}})
    about = "A large white cruise ship: raked bow and blue waterline, two rows of portholes, six stepped decks with balcony cabins cut in rows, sixteen orange lifeboats in the boat bay, bridge wings, pool deck with loungers, a blue topped funnel, radar mast and white domes."
    return about, tg, layers

def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def write(names, dirs):
    for n in names:
        about, tg, layers = FUN[n]()
        d = ROOT / "vehicles/props/vehicles" / n / "candidates"; d.mkdir(exist_ok=True)
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / "c01.json", "w"), indent=1)
if __name__ == "__main__":
    write(sys.argv[1:] or list(FUN), None)
