"""Quality redo, batch ga_04: steamroller, space_shuttle, trolley, dirt_bike, telescope, microscope, jackhammer, toolbox, train_set, greenhouse.
python tools/designs/ga_04.py <type> [...]  writes candidates/c02.json and c03.json."""
import json, math, sys
from ga_01 import S, box, cyl, ball, lathe, grp, lin, rad, L, rod, spl, ext, lz, write

def tags_of(isa, aka, mats, mount="ground", parts=None, setting=None, hollow=()):
    t = {"schema": 1, "is": isa, "aka": aka, "mount": mount,
         "layers": {n: ({"material": m, "hollow": True} if n in hollow else {"material": m}) for n, m in mats.items()}}
    if setting: t["setting"] = setting
    if parts: t["parts"] = parts
    return t

def scaled(x, k):
    """Every length in a shape tree times k (a lathe's size is a multiplier and stays)."""
    mul = lambda v: [mul(i) for i in v] if isinstance(v, list) else round(v*k, 4)
    if isinstance(x, list): return [scaled(i, k) for i in x]
    if not isinstance(x, dict): return x
    return {key: mul(v) if key in ("at", "from", "to", "points", "profile", "steps", "pivot", "blend", "radius") or (key == "size" and x.get("brush") != "lathe") else scaled(v, k)
            for key, v in x.items()}

def lamp(n, at, r, lens, shell, axis="z", s=1, **k):
    """Round lamp facing +axis (s=-1: the other way): tapered can, bezel ring, domed lens with a centre stud."""
    def P(d): return [s*d, 0, 0] if axis == "x" else [0, 0, s*d]
    return grp(n, [cyl("can", P(-r*.45), r*.92, r*1.1, shell, axis=axis, round=.4),
                   grp("bezel", [cyl("o", [0, 0, 0], r*1.12, r*.35, shell, axis=axis, round=.4), cyl("i", [0, 0, 0], r*.86, r, shell, axis=axis, mode="sub")], at=P(r*.2)),
                   ball("lens", P(r*.12), [r*1.7, r*1.7, r*.75] if axis == "z" else [r*.75, r*1.7, r*1.7], lens)], at=at, **k)

def grille(n, at, w, h, frame, dark, bars=5, axis="z", t=.04):
    """Framed louvred grille facing +axis (x or z): dark back, frame, slats."""
    sz = lambda a, b, c: [c, b, a] if axis == "x" else [a, b, c]
    return grp(n, [box("back", [0, 0, 0], sz(w, h, t*.5), dark),
                   grp("frame", [box("o", [0, 0, 0], sz(w+2*t, h+2*t, t), frame, round=.2), box("i", [0, 0, 0], sz(w, h, t*3), frame, mode="sub")]),
                   box("slat", [0, 0, 0], sz(w, h/bars*.42, t*.8), frame, repeat=lin(1, bars, 1, 0, h/bars, 0))], at=at)


# ================================================================= steamroller
def steamroller(v):
    D = "vehicles/props/vehicles/steamroller"
    Y, Y2, K, K2, DK, ST, ST2, GL, WH, OR = "#eeb01e", "#b98412", "#202126", "#34353b", "#121316", "#b4aaa2", "#837a72", "#b9d6da", "#fff6d8", "#ff8a14"
    DR, DZ, RR, RZ, RX, RW = .68, 1.22, .70, -1.15, .84, .46
    body, cab, glass, seat, trim, lamps = [], [], [], [], [], []
    # ---- drum (spins) and the yellow yoke round it
    drum = [lathe("shell", [0, DR, DZ], [[.62, -.94], [.665, -.93], [DR, -.90], [DR, .90], [.665, .93], [.62, .94]], ST, rotate=[0, 0, 90]),
            grp("dish", [cyl("o", [0, 0, 0], .565, .34, Y, axis="x", round=.08)], at=[.94, DR, DZ], mode="sub", blend=.015, mirror="x"),
            grp("hub", [cyl("flange", [.80, 0, 0], .31, .06, Y, axis="x", round=.3), cyl("boss", [.85, 0, 0], .17, .12, Y2, axis="x", round=.25), cyl("cap", [.93, 0, 0], .08, .08, K2, axis="x", round=.4),
                        grp("bolts", [cyl("bolt", [0, 0, 0], .03, .04, K2, axis="x", round=.3)], at=[.835, 0, 0], repeat=rad(8, .235, "x"))], at=[0, DR, DZ], mirror="x"),
            grp("welds", [box("seam", [x, DR, DZ], [.012, 2, 2], ST2) for x in (-.83, .83)], mode="seam", blend=.012)]
    side = [(.30, .72), (.30, 1.10), (.48, 1.16), (2.14, 1.00), (2.14, .66), (1.55, .50), (.92, .50)]  # (z, y)
    yoke = [grp("arm", [ext("plate", side, .965, 1.085, Y, soft=.022),
                        box("window", [1.02, .80, .78], [.3, .16, .19], DK, mode="sub", round=.05),
                        grp("holes", [cyl("h", [1.085, y, z], .032, .05, K, axis="x") for z, y in ((.45, .84), (.45, 1.02), (1.98, .76), (1.98, .93), (1.56, .62))], mode="sub", blend=.008),
                        grp("pins", [cyl("p", [1.09, y, z], .022, .035, K2, axis="x", round=.4) for z, y in ((.62, 1.05), (1.78, .97), (.98, .57))]),
                        cyl("hubplate", [1.09, DR+.02, DZ], .20, .045, Y2, axis="x", round=.25), cyl("hubpin", [1.11, DR+.02, DZ], .075, .06, K2, axis="x", round=.4),
                        ], mirror="x"),
            ext("bumper", [(1.93, .74), (1.93, 1.01), (2.17, .99), (2.19, .77)], -1.085, 1.085, Y, soft=.028),
            box("bumper_lip", [0, .735, 2.05], [2.0, .035, .14], K, round=.3),
            cyl("towpin", [0, .87, 2.19], .07, .05, K2, axis="z", round=.3), cyl("towhole", [0, .87, 2.22], .032, .08, DK, axis="z", mode="sub"),
            grp("bumper_marks", [box("slot", [.55, .87, 2.19], [.05, .13, .05], K2, round=.2), cyl("b", [.92, .90, 2.18], .03, .04, K2, axis="z", round=.4)], mirror="x"),
            box("scraper", [0, 1.17, .50], [1.94, .055, .10], K, round=.3, rotate=[35, 0, 0]),
            box("cross", [0, 1.22, .36], [2.10, .20, .30], Y, round=.2),
            box("neck", [0, 1.10, .10], [.62, .34, .46], Y2, round=.15),
            cyl("pivot", [0, 1.02, -.12], .15, .5, K, round=.2)]
    body += yoke
    # ---- rear frame, deck, steps, fenders
    body += [ext("chassis", [(-.20, .62), (-.20, 1.45), (-1.85, 1.45), (-2.2, 1.2), (-2.2, .72), (-1.75, .55), (-.6, .55)], -.55, .55, Y, soft=.05),
             box("belly", [0, .58, -1.0], [.8, .16, 1.3], K, round=.2),
             ext("tail", [(-1.86, .66), (-1.86, 1.34), (-2.20, 1.30), (-2.28, 1.10), (-2.28, .72)], -1.02, 1.02, Y, soft=.05),
             grp("tail_recess", [box("r", [.62, 1.02, -2.29], [.42, .26, .07], Y2, mode="sub", round=.1)], mirror="x"),
             box("deck", [0, 1.46, -.36], [1.52, .09, 1.05], K2, round=.15),
             grp("steps", [box("tread", [.82, y, -.20], [.26, .045, .34], K, round=.2) for y in (.62, .90, 1.18)] + [rod("stile", (.95, .60, z), (.80, 1.44, z), .022, K2) for z in (-.37, -.03)], mirror="x"),
             grp("tanks", [box("tank", [.64, 1.22, -.48], [.22, .36, .42], Y, round=.22), cyl("filler", [.68, 1.41, -.48], .045, .05, K, round=.3)], mirror="x")]
    # ---- engine hood with grilles and rear fan screen
    if v == 2:
        body += [grp("hood", [ext("side", [(-.92, 1.40), (-.92, 2.10), (-1.30, 2.08), (-2.02, 1.78), (-2.14, 1.55), (-2.14, 1.34)], -.62, .62, Y, soft=.09),
                              ext("front", [(-.62, 1.2), (.62, 1.2), (.62, 1.80), (.44, 2.14), (-.44, 2.14), (-.62, 1.80)], -2.3, -.8, Y, axis="z", soft=.05, mode="intersect")])]
    else:
        body += [box("hood_low", [0, 1.60, -1.52], [1.24, .48, 1.20], Y, round=.3),
                 box("hood_hump", [0, 1.85, -1.30], [.94, .42, .80], Y, round=.45, blend=.10)]
    body += [grp("vents", [box("cut", [.62, 1.66, -1.52], [.09, .30, .50], DK, mode="sub", round=.1)], mirror="x"),
             grp("side_grilles", [grille("g", [.598, 1.66, -1.52], .48, .27, K2, DK, 5, "x", .025)], mirror="x"),
             grp("hood_lines", [box("l", [0, 1.8, -1.12], [1.5, 1.0, .012], Y2), box("m", [0, 1.45, -1.55], [1.5, .012, 1.3], Y2)], mode="seam", blend=.012),
             grille("rear_screen", [0, 1.62, -2.15], .72, .30, Y2, DK, 6, "z", .035),
             box("latch", [0, 1.94, -1.82], [.20, .04, .07], K, round=.4, rotate=[-23, 0, 0])]
    trim += [spl("exhaust", [(.36, 1.95, -1.08, .075), (.36, 2.45, -1.08, .060), (.36, 2.70, -1.11, .058), (.36, 2.80, -1.24, .058)], K),
             cyl("muffler", [.36, 2.14, -1.08], .095, .34, K2, round=.3), cyl("clamp", [.36, 2.02, -1.08], .105, .05, DK, round=.2),
             box("rear_step", [0, .66, -2.26], [.62, .06, .16], K, round=.3), cyl("rear_tow", [0, .90, -2.30], .065, .09, K2, axis="z", round=.3), cyl("rear_towhole", [0, .90, -2.35], .028, .08, DK, axis="z", mode="sub"),
             grp("counter_bolts", [cyl("b", [x, y, -2.285], .028, .04, K2, axis="z", round=.3) for x in (.30, .93) for y in (.78, 1.26)], mirror="x"),
             grp("recess_louvres", [box("s", [.62, 1.02, -2.265], [.36, .028, .03], K, repeat=lin(1, 4, 1, 0, .058, 0))], mirror="x"),
             cyl("aircap", [-.32, 2.17, -1.30], .09, .12, K, round=.35),
             grp("tail_lamps", [box("house", [.80, 1.18, -2.27], [.20, .11, .06], K, round=.2), box("red", [.77, 1.18, -2.305], [.10, .07, .03], "#c22b22", round=.3), box("amber", [.865, 1.18, -2.30], [.05, .07, .03], OR, round=.3)], mirror="x")]
    # ---- cab: dark frame, thin panes, yellow roof
    fy, ry = 1.50, 2.80
    if v == 2:
        prof = [(.30, fy), (.14, ry), (-.90, ry), (-.90, fy)]  # raked windscreen
        cab += [grp("shell", [ext("side", prof, -.70, .70, K, soft=.045),
                              ext("inner", [(.21, 1.62), (.08, 2.70), (-.80, 2.70), (-.80, 1.62)], -.62, .62, DK, mode="sub"),
                              ext("front", [(-.59, 1.80), (.59, 1.80), (.56, 2.70), (-.56, 2.70)], -.2, .6, K, axis="z", soft=.03, mode="sub"),
                              box("rear", [0, 2.24, -.90], [1.22, .86, .3], K, mode="sub", round=.04),
                              ext("door", [(.11, 1.66), (-.02, 2.69), (-.40, 2.69), (-.40, 1.66)], -1, 1, K, soft=.02, mode="sub"),
                              box("quarter", [0, 2.26, -.65], [2, .84, .32], K, mode="sub", round=.04)])]
        rake = math.degrees(math.atan2(.16, 1.30))
        glass += [box("screen", [0, 2.25, .205], [1.20, .96, .016], GL, rotate=[-rake, 0, 0]), box("back", [0, 2.24, -.875], [1.24, .90, .016], GL),
                  grp("sides", [box("d", [.672, 2.17, -.16], [.016, 1.06, .56], GL), box("q", [.672, 2.26, -.65], [.016, .88, .36], GL)], mirror="x")]
        trim += [rod("wiper", (.05, 1.82, .312), (.42, 2.20, .268), .012, DK), grp("handles", [box("h", [.715, 2.02, -.36], [.035, .15, .04], "#b9bcc2", round=.5), box("mid", [.69, 2.17, -.46], [.035, 1.1, .045], K, round=.3)], mirror="x")]
    else:
        cab += [grp("posts", [rod("a", (.66, fy, .28), (.66, ry, .16), .052, K), rod("b", (.66, fy, -.42), (.66, ry, -.42), .045, K), rod("c", (.66, fy, -.88), (.66, ry, -.88), .058, K),
                              box("sill", [.66, 1.66, -.30], [.09, .30, 1.20], K, round=.2), box("head", [.66, 2.76, -.36], [.09, .12, 1.12], K, round=.2)], mirror="x"),
                box("dash", [0, 1.66, .23], [1.32, .32, .10], K, round=.2), box("rearwall", [0, 1.68, -.88], [1.32, .38, .09], K, round=.2),
                box("fhead", [0, 2.75, .16], [1.32, .12, .09], K, round=.2), box("rhead", [0, 2.75, -.88], [1.32, .12, .09], K, round=.2)]
        glass += [box("screen", [0, 2.25, .222], [1.26, .96, .016], GL, rotate=[-5.3, 0, 0]), box("back", [0, 2.28, -.88], [1.26, .86, .016], GL),
                  grp("sides", [box("g", [.66, 2.27, -.33], [.016, .94, 1.08], GL)], mirror="x")]
        trim += [rod("wiper", (.05, 1.86, .30), (.42, 2.20, .27), .012, DK)]
    cab += [ext("roof", [(.42, 2.78), (.38, 2.90), (.20, 2.97), (-.88, 2.97), (-1.06, 2.90), (-1.06, 2.78)], -.82, .82, Y, soft=.05),
            box("roof_lid", [0, 2.975, -.36], [1.12, .05, .84], Y2, round=.3), box("gutter", [0, 2.785, -.32], [1.56, .045, 1.36], K, round=.2)]
    lamps += [grp("work", [lamp("l", [.60, 2.855, .425], .058, WH, K)], mirror="x"), grp("rear_work", [lamp("l", [.60, 2.855, -1.06], .05, WH, K, s=-1)], mirror="x"),
              cyl("beacon_base", [-.48, 3.00, -.72], .085, .05, K, round=.2), lathe("beacon", [-.48, 3.07, -.72], [[.065, -.05], [.062, .02], [.035, .065]], OR)]
    trim += [grp("mirrors", [spl("arm", [(.70, 2.70, .20, .016), (.92, 2.68, .36, .016), (.96, 2.52, .38, .016)], K), box("head", [.97, 2.38, .38], [.13, .30, .07], K, round=.4), box("face", [.97, 2.38, .343], [.10, .26, .012], "#cfe0e8", round=.3)], mirror="x")]
    seat += [box("base", [0, 1.86, -.42], [.52, .13, .48], "#2b2a2e", round=.4), box("back", [0, 2.17, -.66], [.50, .58, .13], "#2b2a2e", round=.4, rotate=[-8, 0, 0]), box("head", [0, 2.50, -.71], [.28, .16, .10], "#2b2a2e", round=.6)]
    trim += [cyl("seatpost", [0, 1.65, -.42], .09, .34, K2), spl("column", [(0, 1.55, .12, .06), (0, 1.95, -.03, .035)], K2),
             grp("wheel", [grp("rim", [cyl("o", [0, 0, 0], .185, .035, DK, round=.6), cyl("i", [0, 0, 0], .15, .2, DK, mode="sub")]), box("sp", [0, 0, 0], [.33, .018, .03], DK), box("sp2", [0, 0, -.08], [.03, .018, .16], DK)], at=[0, 1.98, -.05], rotate=[-30, 0, 0])]
    layers = [L("Steel", [grp("Body", body)], .45, .3), L("Steel_drum", drum, .42, .75), L("Steel_cab", [grp("Cab", cab)], .5, .3), L("Steel_trim", trim, .5, .5),
              L("Clear_glass", glass, .05), L("Leather", seat, .7), L("Plastic", lamps, .25)]
    parts = {"front_drum": {"layers": ["Steel_drum"], "joint": "spin", "pivot": [0, DR, DZ], "axis": [1, 0, 0]}}
    # ---- knobbly rear tyres
    for i, sx in enumerate((1, -1)):
        x, h = sx*RX, RW/2
        tyre = [lathe("tyre", [x, RR, RZ], [[.42, -h], [.55, -h+.012], [.64, -h+.04], [RR, -h+.09], [RR, h-.09], [.64, h-.04], [.55, h-.012], [.42, h]], "#232428", rotate=[0, 0, 90]),
                cyl("bore", [x, RR, RZ], .415, RW+.2, "#1a1b1e", axis="x", mode="sub", blend=.01),
                grp("tread", [box("a", [.12, 0, .02], [.28, .10, .085], "#1a1b1e", rotate=[0, 32, 0]), box("b", [-.12, 0, .02], [.28, .10, .085], "#1a1b1e", rotate=[0, -32, 0])], at=[x, RR, RZ], repeat=rad(16, RR, "x"), mode="sub", blend=.012),
                grp("wall", [cyl("o", [0, 0, 0], .53, .035, "#3a3b40", axis="x"), cyl("i", [0, 0, 0], .50, .2, "#3a3b40", axis="x", mode="sub")], at=[x+sx*h, RR, RZ], mode="sub", blend=.008)]
        rim = [grp("barrel", [cyl("o", [0, 0, 0], .425, RW-.08, Y, axis="x", round=.04), cyl("i", [sx*h, 0, 0], .355, .30, Y2, axis="x", mode="sub", blend=.02)], at=[x, RR, RZ]),
               cyl("disc", [x+sx*.09, RR, RZ], .36, .05, Y, axis="x", round=.2), cyl("hub", [x+sx*.15, RR, RZ], .17, .12, Y, axis="x", round=.25), cyl("cap", [x+sx*.22, RR, RZ], .085, .08, Y2, axis="x", round=.4),
               grp("nuts", [cyl("n", [0, 0, 0], .028, .05, K2, axis="x", round=.3)], at=[x+sx*.215, RR, RZ], repeat=rad(8, .128, "x")),
               cyl("axle", [sx*.55, RR, RZ], .12, .30, K, axis="x")]
        n = f"wheel_{i+1}"
        layers += [L(f"Rubber_{n}", tyre, .9), L(f"Steel_{n}", rim, .45, .4)]
        parts[n] = {"layers": [f"Rubber_{n}", f"Steel_{n}"], "joint": "spin", "pivot": [x, RR, RZ], "axis": [1, 0, 0]}
    mats = {l["name"]: {"Clear": "clear_glass"}.get(l["name"].split("_")[0], l["name"].split("_")[0].lower()) for l in layers}
    hol = ("Steel", "Steel_drum", "Steel_cab", "Rubber_wheel_1", "Rubber_wheel_2", "Steel_wheel_1", "Steel_wheel_2")
    layers, parts = scaled(layers, .93), scaled(parts, .93)
    write(D, f"c0{v}", "Road roller: smooth hollow drum in a bolted yellow yoke, articulated neck, two chevron-treaded rear tyres, engine hood with louvres, glazed cab with seat and wheel, lamps, beacon, mirrors and exhaust; " + ("cab cut from one shell, clipped hood." if v == 2 else "cab of separate posts, rounded blended hood."),
          tags_of("steamroller", ["road roller", "roller"], mats, parts=parts, setting=["street"], hollow=hol), layers)

# ================================================================= space shuttle
def space_shuttle(v):
    D = "vehicles/props/vehicles/space_shuttle"
    WH, WH2, K, K2, GY, GY2, GL, ST, ST2 = "#eceae4", "#a9aaa8", "#222328", "#3a3c42", "#8b8e93", "#5d6066", "#56728a", "#7d7f84", "#3f3a37"
    def body(c, g=0):
        """Fuselage solid, grown by g metres."""
        side = [(18.4+g, 4.85), (18.0+g, 5.6+g), (16.6, 6.65+g), (15.2, 7.55+g), (13.6, 8.35+g), (11.8, 8.75+g), (-14.6-g, 8.75+g), (-14.6-g, 3.35-g), (12.5, 3.35-g), (16.0, 3.7-g), (17.8+g, 4.25-g)]
        front = [(-2.75-g, 3.35-g), (2.75+g, 3.35-g), (2.75+g, 6.9), (2.1+g, 8.25+g*.7), (.95, 8.85+g), (-.95, 8.85+g), (-2.1-g, 8.25+g*.7), (-2.75-g, 6.9)]
        plan = [(-2.8-g, -14.6-g), (2.8+g, -14.6-g), (2.8+g, 10.5), (2.35+g, 14.5), (1.55+g, 17.0), (.65+g, 18.4+g), (-.65-g, 18.4+g), (-1.55-g, 17.0), (-2.35-g, 14.5), (-2.8-g, 10.5)]
        if v == 2:
            return grp("fus", [ext("side", side, -3.2, 3.2, c, soft=.55), ext("sect", front, -16, 20, c, axis="z", soft=.7, mode="intersect"), ext("plan", plan, 0, 12, c, axis="y", soft=.55, mode="intersect")])
        prof = [(2.6, -14.6-g), (2.85+g, -13.8), (2.85+g, 9.5), (2.6+g, 12.5), (2.05+g, 15.2), (1.3+g, 17.2), (.65+g, 18.1+g), (0, 18.4+g)]
        return grp("fus", [lz("turned", 0, 6.0, prof, c, sx=1, sy=1.0),
                           ball("canopy", [0, 7.05, 12.6], [4.3+2*g, 3.3+2*g, 6.2+2*g], c, blend=.7),
                           box("keel", [0, 4.55, -1.6], [5.2+2*g, 2.4+2*g, 25.8+2*g], c, round=.3, blend=.5),
                           box("flat", [0, 2.35-g, 1], [8, 2.0, 40], c, mode="sub", blend=.6)])
    def under(c, mode):
        """Everything below the tile line (and the nose cap)."""
        return grp("tileline", [ext("a0", [(-20, 0), (-20, 4.3), (8, 4.35), (8, 0)], -5, 5, c), ext("a", [(8, 0), (8, 4.35), (12, 4.8), (12, 0)], -5, 5, c), ext("b", [(12, 0), (12, 4.8), (15.4, 5.55), (16.9, 5.5), (16.9, 0)], -5, 5, c), box("cap", [0, 4.5, 19.6], [8, 9, 5.6], c)], mode=mode)
    white, black, glass, steel, rubber, grey = [], [], [], [], [], []
    white.append(grp("Fuselage", [body(WH), under(WH, "sub"), grp("doors", [box("j", [0, 9, z], [8, 5.0, .08], WH2) for z in (8.6, 4.4, .2, -4.0, -8.2)] + [box("spine", [0, 9, .2], [.08, 4, 17], WH2), box("hingeline", [0, 7.55, .2], [8, .08, 17], WH2)], mode="seam", blend=.09)]))
    black.append(grp("Belly", [body(K), under(K, "intersect")]))
    # ---- windscreens: a dark frame and a pane each, both laid on the hull itself
    panes = [(.55, 7.7, .82, -4), (1.55, 7.45, .82, -20), (2.25, 6.95, .50, -40)]
    for i, (x, y, w, roll) in enumerate(panes):
        for n, g, gw, col, dst in (("frame", .035, .14, K, black), ("pane", .085, 0, GL, glass)):
            dst.append(grp(f"{n}{i}", [body(col, g), box("win", [x, y, 14.0], [w+2*gw, .80+2*gw, 3.4], col, rotate=[0, 0, roll], round=.2, mode="intersect"), body(col, g-.3) | {"mode": "sub"}], mirror="x"))
    for i, z in enumerate((9.9, 8.3, 6.0, 4.6, 3.2, -.6, -2.0, -3.4, -4.8)):
        glass.append(box(f"port{i}", [2.74, 6.75, z], [.16, .62, .62], "#2d3947", round=.35, mirror="x"))
        white.append(grp(f"portrim{i}", [box("o", [0, 0, 0], [.12, .86, .86], WH2, round=.3), box("i", [0, 0, 0], [.5, .60, .60], WH2, mode="sub")], at=[2.74, 6.75, z], mirror="x"))
    black += [grp("hatch", [cyl("o", [2.76, 6.0, 11.4], .72, .12, K2, axis="x", round=.3), cyl("i", [2.76, 6.0, 11.4], .52, .6, K2, axis="x", mode="sub")], mirror="x"),
              grp("thrusters", [cyl("j", [x, y, z], .17, .3, K, axis="x") for x, y, z in ((2.2, 6.0, 15.4), (2.35, 5.95, 14.6), (2.45, 6.45, 14.8))], mirror="x"),
              grp("topjets", [cyl("j", [x, 7.85, z], .19, .3, K) for x, z in ((.35, 15.9), (-.35, 15.9), (0, 15.3))])]
    white.append(grp("nose_nub", [ball("n", [0, 4.9, 18.35] if v == 2 else [0, 6.0, 18.25], [1.15, .95, .8], GY2)]))
    # ---- double-delta wings: white upper skin, black lower skin, grey leading edge
    def wing(n, y0, y1, c, o):  # double delta as three convex pieces
        return [ext(n+"a", [(2.3, 8.2+o), (3.5+o, 2.4), (2.3, 2.4)], y0, y1, c, axis="y", soft=.15),
                ext(n+"b", [(2.3, 2.6), (3.5+o, 2.4), (4.9+o, -1.4), (2.3, -1.4)], y0, y1, c, axis="y", soft=.2),
                ext(n+"c", [(2.3, -1.1), (4.9+o, -1.4), (11.7+o, -9.6), (11.9+o, -11.6), (2.3, -13.4)], y0, y1, c, axis="y", soft=.22)]
    white.append(grp("wings", wing("top", 3.95, 4.55, WH, 0)+[ box("elevon_line", [7.3, 4.6, -10.9], [10, .8, .09], WH2, rotate=[0, -10.5, 0], mode="seam", blend=.09),
                               box("elevon_split", [6.6, 4.6, -11.6], [.09, .8, 2.6], WH2, mode="seam", blend=.09),
                               ext("root", [(2.3, 4.0), (4.3, 4.45), (2.3, 5.6)], -12.4, 1.5, WH, axis="z", soft=.3)], mirror="x"))
    black.append(grp("wings_under", wing("bot", 3.35, 3.97, K, .15), mirror="x"))
    grey.append(grp("leading", [rod("a", (2.4, 3.97, 8.1), (3.55, 3.97, 2.5), .34, GY), rod("b", (3.55, 3.97, 2.5), (4.95, 3.97, -1.35), .36, GY), rod("c", (4.95, 3.97, -1.35), (11.75, 3.97, -9.6), .40, GY),
                                rod("tip", (11.75, 3.97, -9.6), (11.95, 3.97, -11.6), .38, GY)] + [box("rcc", [x, 3.97, z], [.9, .9, .07], GY2, rotate=[0, 40, 0], mode="seam", blend=.07) for x, z in ((6.3, -3.0), (7.7, -4.7), (9.1, -6.4), (10.4, -8.0))], mirror="x"))
    # ---- tail fin and rudder
    white.append(grp("fin", [ext("root", [(-6.6, 8.4), (-9.6, 9.6), (-15.9, 9.6), (-15.2, 8.2)], -.42, .42, WH, soft=.3),
                             ext("f", [(-9.55, 9.4), (-15.0, 17.6), (-17.6, 17.6), (-15.85, 9.2)], -.42, .42, WH, soft=.3), box("rudder", [0, 13.6, -15.6], [1.2, 8.8, .09], WH2, rotate=[-13.5, 0, 0], mode="seam", blend=.09)]))
    stripe = [(-10.5, 10.1), (-14.9, 16.6), (-16.1, 16.6), (-14.5, 10.1)]
    black += [grp("fin_stripe", [grp("o", [ext("o", stripe, .36, .46, K, soft=0), ext("i", [(-11.5, 10.6), (-15.05, 15.9), (-15.45, 15.9), (-14.0, 10.6)], 0, 1, K, mode="sub")])], mirror="x"),
              rod("fin_le", (0, 9.55, -9.55), (0, 17.45, -14.95), .40, K), rod("fin_cap", (0, 17.5, -15.0), (0, 17.5, -17.4), .38, K2)]
    # ---- manoeuvring pods, body flap, engines
    pod = [(.45, -16.0), (.95, -15.6), (1.35, -14.2), (1.38, -12.4), (1.05, -10.6), (.55, -9.4), (0, -9.0)]
    white.append(grp("oms", [lz("pod", 1.95, 8.15, pod, WH, sx=1, sy=1), box("band", [1.95, 8.15, -14.5], [3.2, 3.2, .09], WH2, mode="seam", blend=.09)], mirror="x"))
    black.append(grp("oms_tips", [cyl("band", [1.95, 8.15, -15.55], 1.0, .5, K, axis="z", round=.3), ball("nose", [1.95, 8.6, -10.2], [.9, .75, 1.6], K),
                                  grp("jets", [cyl("j", [2.9, y, -14.9], .2, .5, K2, axis="x") for y in (7.9, 8.4, 8.9)])], mirror="x"))
    white.append(box("bulkhead", [0, 6.0, -14.6], [4.9, 4.6, .5], GY, round=.2))
    black.append(box("bodyflap", [0, 3.55, -15.6], [6.0, .75, 2.6], K, round=.25))
    def bell(n, x, y, z0, r0, r1, ln):
        prof = [(r0*.8, z0-ln*0), (r0, z0-ln*.15), (r0+(r1-r0)*.55, z0-ln*.5), (r0+(r1-r0)*.85, z0-ln*.75), (r1, z0-ln)][::-1]
        bore = [(r0*.3, z0-ln*.2), (r0*.75, z0-ln*.45), (r1*.86, z0-ln-.1)][::-1]
        return grp(n, [lz("skin", x, y, prof, ST), lz("bore", x, y, bore, ST2) | {"mode": "sub"},
                       grp("lip", [cyl("o", [0, 0, 0], r1+.09, .2, ST2, axis="z", round=.4), cyl("i", [0, 0, 0], r1-.14, .6, ST2, axis="z", mode="sub")], at=[x, y, z0-ln+.1]),
                       grp("hoop", [cyl("o", [0, 0, 0], r0+(r1-r0)*.62, .14, ST2, axis="z"), cyl("i", [0, 0, 0], r0, .6, ST2, axis="z", mode="sub")], at=[x, y, z0-ln*.55]),
                       cyl("gimbal", [x, y, z0+.1], r0*1.15, .5, ST2, axis="z", round=.3)])
    steel += [bell("ssme_top", 0, 7.45, -15.0, .55, 1.15, 3.2), bell("ssme_r", 1.45, 5.15, -15.0, .55, 1.15, 3.0), bell("ssme_l", -1.45, 5.15, -15.0, .55, 1.15, 3.0),
              grp("oms_noz", [bell("o", 1.95, 8.15, -16.0, .28, .55, 1.1)], mirror="x")]
    # ---- undercarriage
    def wheel(n, x, z, r, w):
        rubber.append(grp(n, [cyl("tyre", [0, 0, 0], r, w, "#1c1d20", axis="x", round=.45), cyl("dish", [w/2, 0, 0], r*.55, w*.5, "#1c1d20", axis="x", mode="sub"), cyl("dish2", [-w/2, 0, 0], r*.55, w*.5, "#1c1d20", axis="x", mode="sub")], at=[x, r, z]))
        steel.append(grp(n+"_hub", [cyl("h", [0, 0, 0], r*.56, w*.62, GY, axis="x", round=.2), cyl("c", [0, 0, 0], r*.22, w*1.08, ST2, axis="x", round=.3)], at=[x, r, z]))
    for x in (.55, -.55): wheel(f"nose{x}", x, 13.2, .72, .55)
    steel += [rod("nstrut", (0, .72, 13.2), (0, 3.6, 13.2), .26, GY), rod("naxle", (-.6, .72, 13.2), (.6, .72, 13.2), .17, ST), rod("nbrace", (0, 3.5, 11.9), (0, 1.7, 13.2), .15, ST)]
    white.append(grp("ndoors", [box("d", [.95, 2.85, 13.3], [.14, 1.2, 2.6], WH, rotate=[0, 0, 10])], mirror="x"))
    for s in (1, -1):
        for dx in (.55, -.55): wheel(f"main{s}{dx}", s*4.3+dx, -6.6, 1.0, .6)
        steel += [rod(f"mstrut{s}", (s*4.3, 1.0, -6.6), (s*4.3, 3.7, -6.6), .34, GY), rod(f"maxle{s}", (s*4.3-.6, 1.0, -6.6), (s*4.3+.6, 1.0, -6.6), .24, ST),
                  rod(f"mbrace{s}", (s*4.3, 2.0, -6.6), (s*2.6, 3.6, -6.6), .18, ST)]
        white.append(box(f"mdoor{s}", [s*5.55, 2.75, -6.6], [.16, 1.5, 3.4], WH, rotate=[0, 0, s*14]))
    layers = [L("Ceramic", white, .55), L("Ceramic_tiles", black, .7), L("Ceramic_edges", grey, .5), L("Steel", steel, .4, .7), L("Rubber", rubber, .85), L("Clear_glass", glass, .08)]
    mats = {"Ceramic": "ceramic", "Ceramic_tiles": "ceramic", "Ceramic_edges": "ceramic", "Steel": "steel", "Rubber": "rubber", "Clear_glass": "clear_glass"}
    layers = scaled(layers, .955)
    write(D, f"c0{v}", "Orbiter at true size (about 37 m): " + ("hull clipped from side, section and plan" if v == 2 else "lathe-turned hull with a blended canopy and keel") + ", black tile belly and nose cap, laid-on windscreens, double-delta wings with grey leading edges, tail fin, manoeuvring pods, three engine bells and wheels down.",
          tags_of("space_shuttle", ["shuttle", "orbiter", "spaceplane"], mats, setting=["space_station"], hollow=("Ceramic", "Ceramic_tiles", "Ceramic_edges", "Steel", "Rubber")), layers)

# ================================================================= trolley (tram)
def trolley(v):
    D = "vehicles/props/vehicles/trolley"
    YE, YE2, CR, CR2, BR, K, K2, MR, RF, RF2, GL, ST, WD = "#eab317", "#b98a0c", "#efe8d4", "#cfc6ae", "#6b4327", "#1c1c20", "#36373d", "#6e2a2c", "#8c9092", "#666a6e", "#9fbccb", "#9aa0a6", "#8a5a34"
    W, HL, F = 1.20, 4.20, (3.55 if v == 2 else 3.25)  # half width, half length, where the ends start to close
    def plan(g=0):
        if v == 2: q = [(W+g, F+g*.35), (.72+g*.5, HL+g)]
        else: q = [(W+g, F), (1.12+g, 3.70+g*.4), (.90+g*.8, 4.02+g*.7), (.52+g*.5, 4.18+g), (.2, HL+.02+g)]
        right = [(x, z) for x, z in q]
        return right + [(-x, z) for x, z in right[::-1]] + [(-x, -z) for x, z in right] + [(x, -z) for x, z in right[::-1]]
    def slab(n, y0, y1, c, g=0, soft=.04, **k): return ext(n, plan(g), y0, y1, c, axis="y", soft=soft, **k)
    body, frames, roof, glass, lights, under, inside = [], [], [], [], [], [], []
    # ---- shell: yellow waist, cream window band, hollowed, windows cut through
    body += [slab("lower", .74, 1.78, YE), slab("upper", 1.77, 2.98, CR),
             slab("cavity", .92, 2.86, "#d8c9a4", g=-.09, soft=0, mode="sub")]
    zs = [-2.16, -1.44, -.72, 0, .72, 1.44, 2.16]
    cuts = [box(f"w{i}", [0, 2.27, z], [3.0, .88, .58], CR2, round=.08) for i, z in enumerate(zs)]
    cuts += [box(f"door{i}{j}", [0, 2.22, z+dz], [3.0, .98, .25], CR2, round=.1) for i, z in enumerate((-2.93, 2.93)) for j, dz in enumerate((-.17, .17))]
    cuts += [box(f"doorlow{i}{j}", [0, 1.44, z+dz], [3.0, .36, .20], YE2, round=.1) for i, z in enumerate((-2.93, 2.93)) for j, dz in enumerate((-.17, .17))]
    # end windows: one straight ahead, one on each quarter
    if v == 2: qx, qz, yaw, qw = .965, 3.875, math.degrees(math.atan2(HL-F, W-.72)), .56
    else: qx, qz, yaw, qw = .93, 3.90, 45, .48
    cw = 1.16 if v == 2 else .90
    ends = []
    for e in (1, -1):
        ends.append(box(f"front{e}", [0, 2.27, e*HL], [cw, .90, .60], CR2, round=.08))
        for sx in (1, -1):
            ends.append(box(f"quarter{e}{sx}", [sx*qx, 2.27, e*qz], [qw, .90, .60], CR2, rotate=[0, sx*e*yaw, 0], round=.08))
    body.append(grp("openings", cuts+ends, mode="sub", blend=.012))
    body += [slab("belt", 1.73, 1.82, CR2, g=.022, soft=.02), slab("waist_rail", 1.02, 1.07, YE2, g=.014, soft=.012),
             grp("belt_hollow", [slab("h", 1.0, 1.9, CR2, g=-.09, soft=0)], mode="sub"),
             grp("panels", [box("j", [0, 1.36, z], [3, .72, .018], YE2) for z in (-2.52, -1.08, 0, 1.08, 2.52, -3.36, 3.36)] + [box("dm", [0, 1.75, z], [3, 1.9, .016], YE2) for z in (-2.93, 2.93)], mode="seam", blend=.018)]
    def frame(n, at, w, h, c, yaw_=0, bar=True, **k):
        kids = [box("o", [0, 0, 0], [w+.06, h+.06, .05], c, round=.1), box("i", [0, 0, 0], [w-.05, h-.05, .3], c, mode="sub", round=.08)]
        if bar: kids.append(box("bar", [0, h*.17, 0], [w, .035, .035], c))
        return grp(n, kids, at=at, rotate=[0, yaw_, 0], **k)
    for i, z in enumerate(zs): frames.append(frame(f"f{i}", [W-.012, 2.27, z], .58, .88, BR, 90, mirror="x"))
    for i, z in enumerate((-2.93, 2.93)):
        for j, dz in enumerate((-.17, .17)): frames.append(frame(f"fd{i}{j}", [W-.012, 2.22, z+dz], .25, .98, BR, 90, bar=False, mirror="x"))
    for e in (1, -1):
        frames.append(frame(f"ff{e}", [0, 2.27, e*(HL-.012+(.01 if v == 3 else 0))], cw, .90, BR, bar=False))
        for sx in (1, -1):
            frames.append(frame(f"fq{e}{sx}", [sx*qx, 2.27, e*qz], qw, .90, BR, sx*e*yaw, bar=False))
    # ---- thin panes
    glass += [box("side", [W-.05, 2.26, 0], [.014, .94, 6.55], GL, mirror="x")]
    for e in (1, -1):
        glass.append(box(f"front{e}", [0, 2.27, e*(HL-.05)], [cw+.04, .93, .014], GL))
        for sx in (1, -1):
            a = math.radians(yaw)
            glass.append(box(f"q{e}{sx}", [sx*(qx-.05*math.sin(a)), 2.27, e*(qz-.05*math.cos(a))], [qw+.04, .93, .014], GL, rotate=[0, sx*e*yaw, 0]))
    # ---- something to see inside
    inside += [box("floor", [0, .96, 0], [2.24, .08, 6.9], "#6f4b2e"),
               grp("seats", [box("seat", [.72, 1.42, 0], [.76, .12, .44], WD, round=.3), box("back", [.72, 1.78, -.21], [.76, .60, .09], WD, round=.3), box("leg", [.72, 1.19, 0], [.5, .42, .08], K2),
                             ], repeat=lin(1, 1, 6, 0, 0, .86), mirror="x"),
               grp("driver_desk", [box("desk", [0, 1.55, 3.75], [.7, 1.15, .28], "#5a3a22", round=.2), cyl("ctl", [-.18, 2.17, 3.72], .09, .06, "#c9a04a")])]
    # ---- roof
    roof += [slab("eave", 2.95, 3.07, RF, g=.06, soft=.04),
             grp("crown", [slab("c", 3.0, 3.40, RF, g=-.07, soft=.10), ext("arch", [(-1.16, 2.9), (1.16, 2.9), (1.14, 3.08), (.92, 3.27), (.5, 3.37), (-.5, 3.37), (-.92, 3.27), (-1.14, 3.08)], -4.4, 4.4, RF, axis="z", soft=.12, mode="intersect")]),
             grp("ribs", [box("r", [0, 3.3, z], [2.6, .7, .025], RF2) for z in (-3.3, -2.0, -.7, .7, 2.0, 3.3)], mode="seam", blend=.022)]
    for e in (1, -1):
        roof += [box(f"board_post{e}", [0, 3.33, e*3.66], [1.0, .14, .14], RF2),
                 box(f"board{e}", [0, 3.48, e*3.70], [1.30, .30, .20], CR, round=.12), box(f"board_face{e}", [0, 3.48, e*3.81], [1.14, .19, .04], K, round=.15)]
    roof += [box("res_a", [0, 3.47, -2.0], [1.25, .24, 1.7], RF, round=.15), grp("res_a_vents", [grille("g", [.625, 3.48, -2.0], 1.45, .13, RF, K, 3, "x", .03)], mirror="x"),
             box("res_a_lid", [0, 3.60, -2.0], [1.05, .06, 1.5], RF2, round=.3), box("res_b", [0, 3.44, 2.2], [.9, .18, .9], RF, round=.2), box("res_b_lid", [0, 3.545, 2.2], [.66, .05, .66], RF2, round=.3),
             grp("catwalk", [box("rail", [.66, 3.45, .2], [.045, .045, 2.9], K2), box("post", [.66, 3.38, .2], [.05, .16, .05], K2, repeat=lin(1, 1, 5, 0, 0, .70))], mirror="x")]
    # ---- pantograph
    pan = [grp("insul", [lathe("i", [.45, 3.42, z], [[.085, -.07], [.05, -.02], [.075, .01], [.045, .06], [.055, .09]], "#d9d5c8") for z in (-.45, .45)], mirror="x"),
           grp("base", [rod("x1", (-.55, 3.52, -.45), (.55, 3.52, -.45), .038, K), rod("x2", (-.55, 3.52, .45), (.55, 3.52, .45), .038, K), rod("z", (.45, 3.52, -.45), (.45, 3.52, .45), .038, K, mirror="x")])]
    top = 4.70
    if v == 2:
        pan += [grp("arms", [rod("low", (.42, 3.52, -.42), (.20, 4.08, .50), .032, K), rod("up", (.20, 4.08, .50), (.55, top, -.02), .028, K), rod("low2", (.42, 3.52, .42), (.20, 4.08, -.50), .032, K), rod("up2", (.20, 4.08, -.50), (.55, top, .02), .028, K)], mirror="x"),
                rod("knee_a", (-.2, 4.08, .5), (.2, 4.08, .5), .028, K), rod("knee_b", (-.2, 4.08, -.5), (.2, 4.08, -.5), .028, K)]
    else:
        pan += [rod("low", (0, 3.52, -.45), (0, 4.12, .62), .055, K), rod("cross", (-.45, 3.52, -.45), (.45, 3.52, -.45), .05, K),
                grp("up", [rod("u", (0, 4.12, .62), (.45, top, -.05), .032, K)], mirror="x"), rod("link", (0, 3.52, -.1), (0, 4.02, .46), .025, K)]
    pan += [grp(f"skid{z}", [rod("bar", (-.82, top, z), (.82, top, z), .035, K), spl("horn", [(.78, top, z, .042), (.98, top-.04, z, .042), (1.08, top-.16, z, .045)], K, mirror="x")], at=[0, 0, 0]) for z in (-.14, .14)]
    pan += [grp("skid_ties", [rod("t", (.55, top, -.14), (.55, top, .14), .03, K)], mirror="x")]
    # ---- skirt, lamps, mirrors, trucks
    for e in (1, -1):
        under += [box(f"buffer{e}", [0, .66, e*(HL+.02)], [1.30, .16, .14], MR, round=.3), box(f"coupler{e}", [0, .52, e*(HL-.05)], [.16, .12, .36], K, round=.2),
                  box(f"step{e}", [1.20, .66, e*2.93], [.24, .06, .66], K2, round=.1), box(f"step{e}b", [-1.20, .66, e*2.93], [.24, .06, .66], K2, round=.1)]
        lights += [lamp(f"head{e}", [0, 1.36, e*(HL+.07)], .15, "#fff3c4", "#c9ccd1", s=e),
                   lamp(f"mark{e}r", [.52, 1.12, e*(HL+(0 if v == 2 else -.03))], .06, "#ffa62b", "#c9ccd1", s=e), lamp(f"mark{e}l", [-.52, 1.12, e*(HL+(0 if v == 2 else -.03))], .06, "#ffa62b", "#c9ccd1", s=e)]
    under += [slab("skirt", .60, .80, MR, g=.035, soft=.05), grp("skirt_hollow", [slab("h", .4, 1.0, MR, g=-.14, soft=0)], mode="sub"),
              box("deck", [0, .72, 0], [2.1, .10, 7.4], K),
              grp("handrails", [rod("h", (1.235, 1.15, z), (1.235, 2.45, z), .018, ST) for z in (-3.40, -2.93, -2.46, 2.46, 2.93, 3.40)], mirror="x"),
              grp("mirrors", [spl("arm", [(1.12, 2.55, 3.62, .022), (1.38, 2.5, 3.85, .02)], K), box("m", [1.39, 2.38, 3.86], [.14, .34, .07], K, round=.25)], mirror="x"),
              spl("wiper", [(.05, 1.86, HL+.03, .014), (.32, 2.25, HL+.03, .014)], K),
              box("tank", [0, .48, 0], [1.2, .34, 1.3], K2, round=.3), grp("tank_bands", [box("b", [0, .48, z], [1.26, .40, .07], K) for z in (-.42, .42)])]
    for z in (-2.55, 2.55):
        under += [grp(f"truck{z}", [box("beam", [.86, .52, z], [.10, .17, 1.75], K2, round=.2), box("axlebox", [.95, .425, z+.55], [.14, .20, .24], K, round=.3), box("axlebox2", [.95, .425, z-.55], [.14, .20, .24], K, round=.3),
                                    box("spring", [.93, .60, z], [.08, .05, .66], ST, round=.4), box("spring2", [.93, .65, z], [.08, .045, .46], ST, round=.4),
                                    cyl("coil", [.93, .50, z+.14], .07, .18, K, round=.3), cyl("coil2", [.93, .50, z-.14], .07, .18, K, round=.3)], mirror="x"),
                  box(f"bolster{z}", [0, .60, z], [1.8, .14, .34], K),
                  rod(f"axle{z}a", (-.80, .425, z+.55), (.80, .425, z+.55), .07, K2), rod(f"axle{z}b", (-.80, .425, z-.55), (.80, .425, z-.55), .07, K2)]
    layers = [L("Steel", under+pan, .5, .5), L("Aluminium", [grp("Body", body), grp("Frames", frames)], .4, .1), L("Aluminium_roof", roof, .55, .3),
              L("Clear_glass", glass, .05), L("Plastic_lights", lights, .25), L("Lumber", inside, .7)]
    parts, mats = {}, {"Steel": "steel", "Aluminium": "aluminium", "Aluminium_roof": "aluminium", "Clear_glass": "clear_glass", "Plastic_lights": "plastic", "Lumber": "lumber"}
    # one spinning part per axle end pair: four parts, each the two wheels of an axle
    for i, z in enumerate((3.10, 2.00, -2.00, -3.10)):
        n = f"wheel_{i+1}"
        rub = [grp("ring", [cyl("o", [0, 0, 0], .30, .11, K, axis="x"), cyl("i", [0, 0, 0], .22, .4, K, axis="x", mode="sub")], at=[s*.72, .425, z]) for s in (1, -1)]
        stl = []
        for s in (1, -1):
            stl += [grp(f"tyre{s}", [cyl("o", [0, 0, 0], .40, .12, ST, axis="x", round=.1), cyl("i", [0, 0, 0], .29, .4, ST, axis="x", mode="sub")], at=[s*.72, .425, z]),
                    cyl(f"flange{s}", [s*.66, .425, z], .425, .035, ST, axis="x", round=.3),
                    cyl(f"hub{s}", [s*.73, .425, z], .23, .09, K2, axis="x", round=.2), cyl(f"cap{s}", [s*.79, .425, z], .09, .08, ST, axis="x", round=.4),
                    grp(f"bolts{s}", [cyl("b", [0, 0, 0], .028, .04, ST, axis="x", round=.3)], at=[s*.782, .425, z], repeat=rad(6, .155, "x"))]
        stl.append(rod("axle", (-.72, .425, z), (.72, .425, z), .06, K2))
        layers += [L(f"Rubber_{n}", rub, .85), L(f"Steel_{n}", stl, .4, .7)]
        mats[f"Rubber_{n}"], mats[f"Steel_{n}"] = "rubber", "steel"
        parts[n] = {"layers": [f"Rubber_{n}", f"Steel_{n}"], "joint": "spin", "pivot": [0, .425, z], "axis": [1, 0, 0]}
    write(D, f"c0{v}", "Old city tramcar: hollow yellow and cream body with " + ("three-facet ends" if v == 2 else "rounded ends") + ", wood window frames over thin panes, folding doors, seats, grey arched roof with destination boards and vented boxes, " + ("diamond" if v == 2 else "single-arm") + " pantograph, two trucks and four spinning wheel sets.",
          tags_of("trolley", ["tram", "streetcar", "tramcar"], mats, parts=parts, setting=["street"], hollow=("Aluminium", "Aluminium_roof")), layers)

# ================================================================= dirt bike
def dirt_bike(v):
    D = "vehicles/props/vehicles/dirt_bike"
    GR, GR2, GR3, K, K2, AL, AL2, ST, GD, SE, TY = "#4fc42b", "#2f8f17", "#1f5f10", "#1b1c1f", "#34363b", "#b9bec4", "#80858c", "#d8dce0", "#c7973a", "#26272b", "#212225"
    FZ, RZ, FR, RR = .74, -.74, .355, .335
    plastic, frame, seat, engine = [], [], [], []
    def mir_off(x): return x
    def guard(n, z, y, R, th, w, prof, plan, c):
        """Curved mudguard: a ring round an axle, clipped by a side wedge and a plan taper."""
        return grp(n, [cyl("o", [0, y, z], R, w, c, axis="x", round=.04), cyl("i", [0, y, z], R-th, w+.2, c, axis="x", mode="sub"),
                       ext("side", prof, -w, w, c, soft=.008, mode="intersect"), ext("plan", plan, 0, 2, c, axis="y", soft=.03, mode="intersect")])
    # ---- front mudguard: a long beak over the wheel
    plastic.append(guard("front_guard", FZ, FR+.02, .49, .026, .24, [(FZ-.30, FR+.62), (FZ-.30, FR+.2), (FZ+.02, FR+.2), (FZ+.55, FR+.30), (FZ+.55, FR+.62)],
                         [(-.07, FZ-.3), (.07, FZ-.3), (.115, FZ+.05), (.10, FZ+.30), (.035, FZ+.48), (-.035, FZ+.48), (-.10, FZ+.30), (-.115, FZ+.05)], GR))
    plastic += [box("guard_rib", [0, FR+.515, FZ+.02], [.05, .02, .26], GR2, round=.8),
                grp("plate", [ext("shield", [(-.105, .95), (.105, .95), (.135, 1.06), (.095, 1.20), (-.095, 1.20), (-.135, 1.06)], -.022, .022, GR, axis="z", soft=.016),
                              box("vent", [.062, .99, .02], [.028, .06, .05], K, mode="sub", round=.4), box("vent2", [-.062, .99, .02], [.028, .06, .05], K, mode="sub", round=.4),
                              box("ridge", [0, 1.12, .022], [.10, .09, .012], GR2, round=.5)], at=[0, 0, .53], rotate=[0, 0, 0])]
    # ---- radiator shrouds, tank, side panels, tail
    if v == 2:
        plastic += [grp("shrouds", [ext("s", [(.44, .95), (.37, .72), (.20, .60), (.05, .78), (.08, .94), (.30, 1.02)], .085, .155, GR, soft=.028),
                                    box("slash", [.16, .80, .22], [.04, .045, .30], K, rotate=[38, 0, 0], mode="sub", round=.3, blend=.008)], mirror="x"),
                    ext("tank", [(.34, 1.00), (.28, .82), (-.02, .80), (-.10, .90), (.10, 1.02), (.26, 1.05)], -.095, .095, GR, soft=.05),
                    grp("sidepanels", [ext("p", [(-.14, .86), (-.36, .66), (-.55, .70), (-.72, .93), (-.45, .93)], .065, .13, GR, soft=.025),
                                       box("louvre", [.13, .78, -.40], [.03, .022, .16], GR3, rotate=[20, 0, 0], round=.6)], mirror="x"),
                    ext("tail", [(-.30, .93), (-.62, .86), (-.98, 1.02), (-1.06, 1.08), (-.70, 1.02), (-.34, .99)], -.10, .10, GR, soft=.02),
                    ext("tail_under", [(-.55, .88), (-.72, .80), (-.80, .93), (-.66, .95)], -.05, .05, K, soft=.012)]
    else:
        plastic += [grp("shrouds", [ball("a", [.11, .86, .24], [.11, .34, .46], GR, rotate=[-22, 0, 0]), ball("b", [.11, .72, .25], [.085, .28, .22], GR, blend=.05),
                                    box("inner", [0, .8, .2], [.15, .9, .9], K, mode="sub", blend=.012),
                                    box("slash", [.17, .80, .22], [.05, .04, .26], K, rotate=[38, 0, 0], mode="sub", round=.4, blend=.008)], mirror="x"),
                    spl("tank", [(0, .93, .32, .075), (0, .93, .14, .105), (0, .89, -.06, .07)], GR),
                    grp("sidepanels", [spl("p", [(.085, .87, -.20, .03), (.095, .80, -.40, .085), (.085, .90, -.62, .045)], GR)], mirror="x"),
                    spl("tail", [(0, .93, -.42, .085), (0, .95, -.68, .065), (0, 1.02, -.90, .040), (0, 1.09, -1.04, .022)], GR)]
    plastic += [guard("rear_inner", RZ, RR, .46, .02, .15, [(RZ-.30, RR+.55), (RZ-.30, RR+.30), (RZ-.05, RR+.36), (RZ+.18, RR+.34), (RZ+.18, RR+.55)], [(-.06, RZ-.35), (.06, RZ-.35), (.08, RZ+.2), (-.08, RZ+.2)], K),
                box("tail_lamp", [0, 1.045, -1.02], [.07, .035, .05], "#c22b22", round=.5),
                grp("fork_guard", [spl("g", [(.108, .60, FZ-.040, .040), (.108, .47, FZ+.005, .034), (.105, .37, FZ+.02, .024)], GR)], mirror="x")]
    # ---- seat
    if v == 2:
        seat += [ext("seat", [(.20, 1.045), (.02, .985), (-.56, .985), (-.66, 1.02), (-.64, .95), (.02, .93), (.18, .99)], -.07, .07, SE, soft=.03)] if False else [
                 ext("seat_front", [(.22, 1.05), (.04, .94), (-.14, .93), (-.14, 1.00), (.14, 1.08)], -.06, .06, SE, soft=.028),
                 ext("seat_rear", [(-.10, .93), (-.66, .96), (-.69, 1.015), (-.50, 1.02), (-.10, 1.00)], -.082, .082, SE, soft=.03)]
    else:
        seat += [spl("seat", [(0, 1.055, .20, .035), (0, .99, .02, .06), (0, .975, -.30, .065), (0, .995, -.60, .05)], SE)]
    # ---- fork, clamps, bars
    def fk(t): return (.098, FR+t*(1.02-FR), FZ-t*.25)   # raked fork leg
    frame += [grp("fork", [rod("lower", fk(0), fk(.46), .027, K2), rod("tube", fk(.44), fk(1.0), .034, GD), rod("collar", fk(.44), fk(.50), .040, K), rod("topcap", fk(.98), fk(1.05), .028, K),
                           box("axlelug", [.098, FR, FZ], [.055, .09, .07], K2, round=.4), cyl("axle_nut", [.135, FR, FZ], .022, .03, ST, axis="x", round=.3)], mirror="x"),
              rod("front_axle", (-.13, FR, FZ), (.13, FR, FZ), .016, ST),
              box("clamp_hi", [0, 1.035, FZ-.253], [.26, .045, .08], AL2, rotate=[-20, 0, 0], round=.35), box("clamp_lo", [0, .84, FZ-.180], [.26, .05, .085], K, rotate=[-20, 0, 0], round=.35),
              rod("steerer", (0, .80, FZ-.19), (0, 1.06, FZ-.285), .028, AL2),
              grp("risers", [rod("r", (.045, 1.04, FZ-.26), (.045, 1.11, FZ-.265), .017, AL2)], mirror="x"),
              grp("bar", [spl("b", [(0, 1.11, FZ-.265, .013), (.11, 1.115, FZ-.265, .013), (.19, 1.175, FZ-.28, .012), (.40, 1.18, FZ-.33, .012)], AL), cyl("perch", [.27, 1.177, FZ-.30], .022, .05, K, axis="x", round=.3),
                          spl("lever", [(.27, 1.18, FZ-.27, .010), (.32, 1.18, FZ-.21, .010), (.42, 1.175, FZ-.23, .010)], AL)], mirror="x"),
              box("pad", [0, 1.12, FZ-.265], [.15, .045, .05], K, round=.6),
              spl("hose", [(-.25, 1.17, FZ-.27, .010), (-.16, 1.00, FZ-.14, .010), (-.13, .78, FZ-.10, .010), (-.125, .50, FZ-.03, .010), (-.07, .34, FZ-.10, .010)], K)]
    seat += [grp("grips", [cyl("g", [.40, 1.18, FZ-.33], .022, .12, K, axis="x", round=.4), cyl("end", [.465, 1.18, FZ-.332], .026, .012, K2, axis="x", round=.4)], mirror="x")]
    # ---- aluminium frame, subframe, swingarm, shock, pegs, stand
    spar = [(.05, .99, .47, .034), (.09, .90, .22, .038), (.10, .74, -.06, .038), (.10, .55, -.17, .034), (.09, .40, -.19, .030)]
    frame += [grp("spars", [spl("spar", spar, AL), spl("cradle", [(.045, .86, .46, .022), (.055, .55, .36, .022), (.075, .30, .24, .022), (.085, .27, -.02, .022), (.085, .36, -.19, .022)], AL),
                            spl("sub_hi", [(.07, .90, -.12, .016), (.07, .92, -.45, .015), (.06, .97, -.78, .013)], K2), spl("sub_lo", [(.09, .64, -.16, .016), (.075, .80, -.45, .014), (.06, .95, -.76, .012)], K2),
                            cyl("pivot_boss", [.115, .44, -.19], .036, .04, AL2, axis="x", round=.3),
                            rod("swing", (.105, .44, -.19), (.095, RR, RZ), .033, AL), box("swing_web", [.10, .405, -.40], [.04, .10, .34], AL, rotate=[-11, 0, 0], round=.4),
                            box("axleblock", [.10, RR, RZ], [.04, .07, .11], AL2, round=.35), cyl("axlenut", [.13, RR, RZ], .022, .03, ST, axis="x", round=.3),
                            box("peg", [.19, .345, -.12], [.11, .028, .06], K2, round=.3), rod("pegarm", (.09, .37, -.14), (.16, .345, -.12), .018, K2),
                            box("peg_teeth", [.19, .362, -.12], [.014, .012, .055], ST, repeat=lin(5, 1, 1, .022, 0, 0))], mirror="x"),
              rod("headtube", (0, .80, .545), (0, 1.02, .465), .048, AL), rod("rear_axle", (-.13, RR, RZ), (.13, RR, RZ), .016, ST),
              rod("cross1", (-.09, .44, -.19), (.09, .44, -.19), .022, AL2), rod("cross2", (-.07, .92, -.42), (.07, .92, -.42), .012, K2),
              rod("shock", (0, .78, -.13), (0, .47, -.34), .022, ST),
              grp("spring", [cyl("o", [0, 0, 0], .048, .018, "#d8342c", round=.5), cyl("i", [0, 0, 0], .025, .1, "#d8342c", mode="sub")], at=[0, .66, -.213], rotate=[34, 0, 0], repeat=lin(1, 6, 1, 0, .032, 0)),
              spl("stand", [(.11, .36, -.22, .020), (.22, .18, -.27, .017), (.31, .025, -.31, .016)], AL), box("foot", [.315, .012, -.312], [.08, .024, .07], AL2, round=.4)]
    # ---- engine, exhaust, chain
    engine += [cyl("case", [0, .40, .01], .135, .19, AL2, axis="x", round=.25), box("case_front", [0, .39, .11], [.17, .17, .19], AL2, round=.4),
               grp("barrel", [box("core", [0, 0, 0], [.15, .25, .15], AL2, round=.15), box("fin", [0, -.01, 0], [.20, .012, .20], AL, repeat=lin(1, 6, 1, 0, .032, 0), round=.3),
                              box("head", [0, .14, .01], [.17, .07, .19], AL2, round=.3), cyl("cap", [0, .185, .01], .05, .04, K2, round=.3)], at=[0, .57, .10], rotate=[14, 0, 0]),
               grp("clutch", [cyl("c", [-.11, .40, -.015], .105, .05, K2, axis="x", round=.3), cyl("c2", [-.14, .40, -.015], .065, .03, AL, axis="x", round=.4),
                              grp("bolts", [cyl("b", [0, 0, 0], .011, .02, ST, axis="x")], at=[-.14, .40, -.015], repeat=rad(8, .087, "x"))]),
               grp("magneto", [cyl("m", [.11, .41, .02], .085, .05, AL, axis="x", round=.4), cyl("m2", [.14, .41, .02], .03, .025, K2, axis="x", round=.3),
                               grp("bolts", [cyl("b", [0, 0, 0], .010, .02, ST, axis="x")], at=[.132, .41, .02], repeat=rad(6, .065, "x"))]),
               box("skid", [0, .262, .06], [.17, .035, .30], K, round=.4),
               grp("radiator", [box("core", [.085, .80, .345], [.065, .25, .055], K, round=.15), box("slat", [.085, .80, .378], [.06, .010, .012], AL2, repeat=lin(1, 7, 1, 0, .033, 0))], mirror="x"),
               box("carb", [0, .63, -.08], [.09, .09, .14], K2, round=.3), box("airbox", [0, .76, -.30], [.13, .18, .22], K, round=.3),
               spl("header", [(-.05, .66, .19, .022), (-.11, .62, .30, .024), (-.13, .42, .28, .025), (-.135, .34, .10, .025), (-.135, .46, -.10, .025), (-.13, .66, -.30, .027)], AL),
               spl("midpipe", [(-.13, .66, -.30, .028), (-.13, .74, -.46, .030)], AL2),
               rod("silencer", (-.13, .74, -.46), (-.13, .855, -.90), .060, AL, round=.5), rod("endcap", (-.13, .848, -.875), (-.13, .868, -.955), .047, K),
               rod("band", (-.13, .775, -.60), (-.13, .786, -.64), .067, K2)]
    engine += [grp("front_sprocket", [cyl("s", [0, 0, 0], .06, .012, K2, axis="x"), box("t", [0, 0, 0], [.012, .016, .016], K2, repeat=rad(12, .065, "x"))], at=[.125, .41, -.13]),
               rod("chain_top", (.125, .475, -.13), (.125, RR+.10, RZ), .012, K), rod("chain_bot", (.125, .345, -.13), (.125, RR-.10, RZ), .012, K),
               box("chain_guide", [.125, .30, -.45], [.035, .05, .10], K, round=.3)]
    layers = [L("Plastic", [grp("Body", plastic)], .35), L("Steel", [grp("Frame", frame), grp("Engine", engine)], .42, .65), L("Rubber_grips", seat, .8)]
    parts = {}
    for i, (z, r, tw) in enumerate(((FZ, FR, .085), (RZ, RR, .11))):
        h = tw/2
        tyre = [lathe("tyre", [0, r, z], [[r-.085, -h*.98], [r-.06, -h*.95], [r-.028, -h*.90], [r-.016, -h*.5], [r-.014, 0], [r-.016, h*.5], [r-.028, h*.90], [r-.06, h*.95], [r-.085, h*.98]], TY, rotate=[0, 0, 90]),
                cyl("bore", [0, r, z], r-.075, .3, TY, axis="x", mode="sub"),
                grp("knob_mid", [box("k", [0, 0, 0], [tw*.52, .026, .030], TY, round=.15)], at=[0, r, z], repeat=rad(28, r-.012, "x")),
                grp("knob_side", [box("k", [s*h*.74, 0, 0], [tw*.30, .030, .030], TY, round=.15) for s in (1, -1)], at=[0, r, z], rotate=[360/56, 0, 0], repeat=rad(28, r-.022, "x"))]
        RO = r-.072
        rim = [grp("rim", [cyl("o", [0, 0, 0], RO, tw*.62, K2, axis="x", round=.25), cyl("i", [0, 0, 0], RO-.026, .3, K2, axis="x", mode="sub")], at=[0, r, z]),
               cyl("hub", [0, r, z], .045, .13, AL2, axis="x", round=.3), grp("flanges", [cyl("f", [.05, 0, 0], .062, .016, AL, axis="x", round=.3)], at=[0, r, z], mirror="x")]
        ln = RO-.05
        for j, (x, tilt) in enumerate(((.045, 17), (.045, -17), (-.045, 8), (-.045, -23))):
            rim.append(grp(f"spokes{j}", [cyl("s", [0, 0, 0], .005, ln+.02, ST, rotate=[tilt, 0, -x*330])], at=[x*.55, r, z], rotate=[j*13, 0, 0], repeat=rad(8, .045+ln/2, "x")))
        s = -1 if z > 0 else 1
        rim += [grp("disc", [cyl("d", [0, 0, 0], .13, .008, ST, axis="x"), cyl("in", [0, 0, 0], .085, .1, ST, axis="x", mode="sub"), grp("holes", [cyl("h", [0, 0, 0], .010, .1, ST, axis="x")], repeat=rad(14, .108, "x"), mode="sub")], at=[s*.075, r, z]),
                grp("carrier", [box("a", [0, 0, 0], [.008, .19, .022], AL2), box("b", [0, 0, 0], [.008, .022, .19], AL2)], at=[s*.07, r, z])]
        if z < 0:
            rim += [grp("sprocket", [cyl("s", [0, 0, 0], .105, .008, K2, axis="x"), grp("h", [cyl("h", [0, 0, 0], .022, .1, K2, axis="x")], repeat=rad(6, .062, "x"), mode="sub"),
                                     box("t", [0, 0, 0], [.008, .016, .014], K2, repeat=rad(30, .108, "x"))], at=[.125, r, z]),
                    cyl("sprocket_boss", [.09, r, z], .045, .07, AL2, axis="x")]
        else:
            frame.append(box("caliper", [s*.085, r+.07, z-.09], [.045, .09, .07], K, round=.35, rotate=[-45, 0, 0]))
        n = f"wheel_{i+1}"
        layers += [L(f"Rubber_{n}", tyre, .92), L(f"Steel_{n}", rim, .38, .75)]
        parts[n] = {"layers": [f"Rubber_{n}", f"Steel_{n}"], "joint": "spin", "pivot": [0, r, z], "axis": [1, 0, 0]}
    mats = {l["name"]: l["name"].split("_")[0].lower() for l in layers}
    write(D, f"c0{v}", "Motocross bike: knobbly spoked wheels with discs and sprocket, raked gold forks, high beak mudguard and front shield, " + ("faceted side-profile shrouds, seat and tail" if v == 2 else "rounded blended shrouds, tank and tail") + ", aluminium spars, finned single-cylinder engine, raised exhaust, chain and side stand.",
          tags_of("dirt_bike", ["dirtbike", "motocross bike", "trail bike"], mats, parts=parts, setting=["forest", "road"], hollow=("Plastic",)), layers)

# ================================================================= telescope
def telescope(v):
    D = "everyday/props/tech/telescope"
    WH, K, K2, K3, AL, BR, WD, WD2 = "#fbf9f2", "#1b1c20", "#2d2f35", "#474a52", "#b9bec5", "#c99a3c", "#a86c36", "#6f4522"
    steel, glass, legs = [], [], []
    PY, ang = 1.08, 27
    def tl(n, z0, z1, r, c, soft=.2, **k): return cyl(n, [0, 0, (z0+z1)/2], r, z1-z0, c, axis="z", round=soft, **k)
    def band(n, z, r, w, c, ri=None, y=0): return grp(n, [cyl("o", [0, 0, 0], r, w, c, axis="z", round=.3), cyl("i", [0, 0, 0], ri or r-.01, w+.1, c, axis="z", mode="sub")], at=[0, y, z])
    BODY = WH
    tube = [tl("tube", -.27, .36, .062, BODY, .03),
            grp("dewcap", [lz("cap", 0, 0, [(.064, .30), (.070, .34), (.081, .38), (.083, .55)], K), tl("bore", .40, .70, .070, "#0b0c0e", 0, mode="sub")]),
            band("cap_lip", .545, .086, .018, K2, .071), band("cap_step", .375, .086, .016, K2, .07),
            tl("rear", -.315, -.255, .068, K, .15), band("rear_ring", -.255, .066, .012, AL),
            tl("focuser_body", -.375, -.30, .045, K, .2), tl("drawtube", -.44, -.36, .026, AL, .05), tl("holder", -.475, -.42, .033, K, .15),
            box("diag", [0, .005, -.495], [.058, .058, .058], K, round=.3),
            cyl("ep_neck", [0, .048, -.497], .021, .045, K2, round=.2), cyl("ep", [0, .085, -.497], .029, .04, K, round=.25), cyl("eyecup", [0, .115, -.497], .033, .028, K3, round=.4),
            cyl("eyehole", [0, .14, -.497], .016, .03, "#050506", mode="sub"),
            cyl("focus_axle", [0, -.045, -.345], .009, .15, AL, axis="x"), grp("knobs", [cyl("k", [.082, -.045, -.345], .027, .028, K, axis="x", round=.35), cyl("kc", [.098, -.045, -.345], .012, .01, AL, axis="x", round=.3)], mirror="x"),
            # tube clamp and dovetail
            band("clamp", .04, .075, .105, K, .058), band("clamp_a", -.008, .079, .016, K2, .06), band("clamp_b", .088, .079, .016, K2, .06),
            box("label_plate", [0, .074, .04], [.05, .012, .066], AL, round=.3), box("dovetail", [0, -.084, .04], [.042, .032, .19], K2, round=.15),
            cyl("clamp_screw", [.085, -.02, .04], .014, .03, AL, axis="x", round=.3),
            # finder
            grp("finder", [tl("t", -.235, .02, .022, BODY, .05), tl("front", .0, .075, .028, K, .2), tl("fbore", .05, .12, .021, "#0b0c0e", 0, mode="sub"),
                           tl("back", -.285, -.225, .019, K, .2), tl("cup", -.31, -.28, .025, K2, .4), band("mid", -.11, .0255, .05, K, .018)], at=[0, .14, -.04]),
            grp("stalks", [box("s", [0, .082, z], [.016, .065, .022], K, round=.3) for z in (-.19, -.04)] + [band("r", z, .032, .022, K, .02, y=.14) for z in (-.19, -.04)]),
            box("finder_foot", [0, .06, -.115], [.028, .014, .19], K2, round=.3)]
    steel.append(grp("Tube", tube, at=[0, PY, 0], rotate=[-ang, 0, 0]))
    glass.append(grp("lenses", [cyl("objective", [0, 0, .42], .072, .012, "#5d86a8", axis="z", round=.4), cyl("finderlens", [0, .14, .01], .022, .008, "#5d86a8", axis="z", round=.4)], at=[0, PY, 0], rotate=[-ang, 0, 0]))
    # ---- mount head and pan handle
    steel += [box("saddle", [0, PY-.108, .02], [.075, .04, .12], K, round=.3, rotate=[-ang, 0, 0]),
              grp("fork", [box("cheek", [.038, PY-.14, .0], [.02, .09, .062], K2, round=.35), cyl("tilt", [.056, PY-.135, .0], .025, .022, K, axis="x", round=.35), cyl("tiltcap", [.070, PY-.135, 0], .01, .012, AL, axis="x", round=.3)], mirror="x"),
              cyl("pivot", [0, PY-.135, 0], .016, .10, AL, axis="x"),
              lathe("pan", [0, .885, 0], [[.03, -.045], [.052, -.035], [.052, -.012], [.035, 0], [.042, .014], [.042, .04], [.026, .065]], K),
              rod("handle", (0, .915, -.02), (.16, .80, -.21), .010, AL), rod("grip", (.10, .843, -.14), (.20, .772, -.256), .021, K),
              cyl("column", [0, .70, 0], .019, .40, AL), cyl("col_collar", [0, .815, 0], .034, .05, K, round=.25), cyl("col_foot", [0, .50, 0], .026, .035, K, round=.3), cyl("hook", [0, .47, 0], .011, .045, AL, round=.3),
              lathe("hub", [0, .775, 0], [[.035, -.05], [.062, -.028], [.066, .018], [.045, .035]], K)]
    # ---- three legs
    for i, a in enumerate((0, 120, 240)):
        ux, uz = math.sin(math.radians(a)), math.cos(math.radians(a))
        P = lambda r, y: (ux*r, y, uz*r)
        top, foot = P(.052, .765), P(.43, .03)
        at = lambda t: tuple(a_+(b_-a_)*t for a_, b_ in zip(top, foot))
        shoe = [rod(f"clip{i}", at(.62), at(.69), .026, K), rod(f"collar{i}", at(.88), at(.94), .022, K), rod(f"tip{i}", at(.94), at(1.02), .015, K),
                ball(f"toe{i}", P(.437, .016), .032, K), ball(f"joint{i}", P(.052, .762), .05, K), rod(f"sleeve{i}", at(0), at(.09), .024, K2)]
        brace = rod(f"brace{i}", P(.022, .50), at(.55), .008, K)
        if v == 2:
            legs += [rod(f"upper{i}", at(.05), at(.66), .017, AL), rod(f"lower{i}", at(.66), at(.9), .012, "#d3d7dc")]
            steel += shoe+[brace]
        else:
            dx, dz = uz*.020, -ux*.020
            for s in (1, -1):
                legs.append(rod(f"stick{i}{s}", (top[0]+s*dx, top[1], top[2]+s*dz), (foot[0]+s*dx*.35, foot[1]+.04, foot[2]+s*dz*.35), .013, WD))
            legs.append(rod(f"rung{i}", at(.35), P(0, .50), .012, WD2))
            steel += [rod(f"ferrule{i}", at(.62), at(.67), .033, BR), rod(f"collar{i}", at(.91), at(.99), .019, BR), ball(f"toe{i}", P(.437, .02), .032, BR), ball(f"joint{i}", P(.052, .762), .05, BR), brace]
    steel.append(cyl("tray", [0, .50, 0], .038, .016, K, round=.3))
    layers = [L("Steel", steel, .35, .5), L("Clear_glass", glass, .05)]
    mats = {"Steel": "steel", "Clear_glass": "clear_glass"}
    if v == 2: layers.append(L("Aluminium", legs, .3, .8)); mats["Aluminium"] = "aluminium"
    else: layers.append(L("Wood", legs, .6)); mats["Wood"] = "wood"
    write(D, f"c0{v}", "Refractor telescope: white tube with black dew cap and lens, clamp ring, focuser with knobs and diagonal eyepiece, finder scope, fork head with pan handle, braced tripod with " + ("aluminium telescopic legs." if v == 2 else "wooden twin-rail legs and brass fittings."),
          tags_of("telescope", ["spyglass", "star telescope"], mats, setting=["home"], hollow=("Steel",)), layers)


# ================================================================= microscope
def microscope(v):
    D = "everyday/props/tech/microscope"
    WH, WH2, K, K2, ST, ST2, BR = "#e9e7e0", "#c6c4bd", "#1a1b1f", "#34363d", "#c3c8cf", "#8b9097", "#c9a54a"
    body, dark, chrome, glass, lamps = [], [], [], [], []
    if v == 2:
        body += [grp("base", [ext("side", [(-.10, .012), (-.10, .055), (-.085, .062), (.075, .062), (.12, .045), (.12, .012)], -.085, .085, WH, soft=.009),
                              ext("plan", [(-.075, -.105), (.075, -.105), (.087, -.06), (.087, .085), (.065, .122), (-.065, .122), (-.087, .085), (-.087, -.06)], 0, .1, WH, axis="y", soft=.012, mode="intersect"),
                              box("line", [0, .04, .02], [.4, .004, .4], WH2, mode="seam", blend=.004)]),
                 ext("foot", [(-.095, .055), (-.098, .17), (-.045, .17), (-.028, .055)], -.036, .036, WH, soft=.010),
                 ext("spine", [(-.098, .15), (-.092, .285), (-.048, .285), (-.048, .15)], -.030, .030, WH, soft=.010),
                 ext("elbow", [(-.092, .26), (-.06, .332), (-.005, .345), (-.005, .295), (-.048, .26)], -.030, .030, WH, soft=.010),
                 ext("head", [(-.035, .292), (-.035, .345), (-.005, .368), (.035, .368), (.055, .340), (.055, .292)], -.036, .036, WH, soft=.012)]
    else:
        body += [grp("base", [box("slab", [0, .037, .01], [.175, .05, .23], WH, round=.35), box("step", [0, .056, .01], [.12, .02, .20], WH, round=.6, blend=.008),
                              box("flat", [0, .0, .01], [.4, .024, .4], WH, mode="sub"), box("line", [0, .036, .01], [.4, .004, .4], WH2, mode="seam", blend=.004)]),
                 spl("arm", [(0, .06, -.075, .040), (0, .15, -.084, .026), (0, .27, -.074, .025), (0, .325, -.04, .027), (0, .328, .01, .030)], WH),
                 box("head", [0, .328, .02], [.072, .06, .075], WH, round=.6)]
    body.append(grp("feet_top", [box("switch_bed", [.087, .042, -.02], [.012, .02, .05], K2, round=.3)]))
    dark += [grp("feet", [cyl("f", [.062, .007, z], .013, .014, K, round=.3) for z in (-.08, .10)], mirror="x"),
             box("switch", [.093, .042, -.015], [.008, .012, .02], K, round=.3)]
    # ---- lamp well in the base
    dark += [lathe("lamp_housing", [0, .086, .045], [[.038, -.026], [.038, -.004], [.033, .0], [.035, .012], [.031, .022]], K), cyl("lamp_bore", [0, .115, .045], .024, .016, "#0c0d0f", mode="sub")]
    lamps.append(ball("bulb", [0, .105, .045], [.046, .012, .046], "#fff6cf"))
    # ---- stage, condenser, rack
    stage_y = .186
    dark += [box("stage", [0, stage_y, .032], [.155, .018, .135], K, round=.14), cyl("aperture", [0, stage_y, .045], .016, .1, K, mode="sub"),
             box("stage_arm", [0, stage_y-.02, -.045], [.05, .03, .07], K, round=.2), cyl("condenser", [0, stage_y-.032, .045], .026, .04, K, round=.2), cyl("diaphragm", [0, stage_y-.052, .045], .019, .012, K2, round=.2),
             rod("iris_lever", (.015, stage_y-.04, .045), (.055, stage_y-.04, .058), .005, K), box("rack", [0, .15, -.047], [.044, .11, .016], K2, round=.1),
             box("teeth", [0, .15, -.037], [.030, .004, .006], K, repeat=lin(1, 14, 1, 0, .007, 0))]
    chrome += [grp("clips", [cyl("post", [.05, stage_y+.014, -.01], .008, .014, ST, round=.3), box("strip", [.04, stage_y+.022, .022], [.007, .004, .072], ST, rotate=[0, -20, 0], round=.5)], mirror="x"),
               grp("vernier", [box("rule", [0, stage_y+.011, -.022], [.11, .005, .01], ST), box("tick", [0, stage_y+.015, -.022], [.0016, .003, .009], ST2, repeat=lin(17, 1, 1, .006, 0, 0))]),
               cyl("xy_post", [.068, stage_y-.024, -.012], .005, .04, ST), cyl("xy_knob", [.068, stage_y-.05, -.012], .013, .016, ST2, round=.3)]
    glass.append(box("slide", [0, stage_y+.012, .045], [.076, .004, .026], "#bfe3ee"))
    dark.append(cyl("specimen", [0, stage_y+.015, .045], .007, .003, "#c2527a"))
    # ---- focus knobs, coaxial
    for s in (1, -1):
        dark += [cyl(f"coarse{s}", [s*.054, .128, -.072], .034, .024, K, axis="x", round=.3), cyl(f"fine{s}", [s*.073, .128, -.072], .019, .018, K2, axis="x", round=.3),
                 grp(f"grip{s}", [box("g", [0, 0, 0], [.02, .006, .004], K2, round=.2)], at=[s*.054, .128, -.072], repeat=rad(24, .0335, "x"))]
        chrome.append(cyl(f"knobcap{s}", [s*.084, .128, -.072], .007, .006, ST, axis="x", round=.4))
    chrome.append(cyl("focus_axle", [0, .128, -.072], .008, .12, ST2, axis="x"))
    # ---- nosepiece and three objectives
    ny, nz = .272, .030
    chrome += [cyl("turret_neck", [0, .295, .022], .028, .016, ST2, round=.2)]
    turret = [lathe("turret", [0, 0, 0], [[.018, -.014], [.040, -.004], [.040, .006], [.032, .012]], ST),
              grp("knurl", [box("k", [0, 0, 0], [.003, .01, .005], ST2)], at=[0, .001, 0], repeat=rad(36, .0395))]
    def obj(n, yaw, ln, band):
        return grp(n, [cyl("thread", [0, -.008, 0], .012, .018, ST2), cyl("barrel", [0, -.017-ln/2, 0], .0135, ln, ST, round=.12), cyl("band", [0, -.022-ln*.3, 0], .0142, .006, band),
                       cyl("tip", [0, -.02-ln, 0], .0085, .016, ST2, round=.2), cyl("eye", [0, -.028-ln, 0], .0045, .006, K)], at=[math.sin(math.radians(yaw))*.020, -.004, math.cos(math.radians(yaw))*.020], rotate=[-20*math.cos(math.radians(yaw)), 0, 20*math.sin(math.radians(yaw))])
    turret += [obj("o1", 0, .042, "#d8342c"), obj("o2", 120, .030, "#e8c22a"), obj("o3", 240, .022, "#2a7fe0")]
    # the working objective hangs straight down
    turret[2] = grp("o1", turret[2]["children"], at=[0, -.004, .016])
    chrome.append(grp("nosepiece", turret, at=[0, ny, nz]))
    dark.append(cyl("turret_ring", [0, .288, .022], .042, .008, K, round=.3))
    # ---- inclined eyepiece tube, toward the viewer
    eye = [cyl("socket", [0, .008, 0], .029, .022, WH2, round=.3), cyl("tube", [0, .068, 0], .019, .11, K, round=.05), cyl("collar", [0, .125, 0], .023, .016, ST, round=.3),
           cyl("eyepiece", [0, .145, 0], .0215, .03, K, round=.2), cyl("cup", [0, .166, 0], .026, .018, K2, round=.4), cyl("hole", [0, .18, 0], .013, .02, "#060607", mode="sub")]
    dark.append(grp("eyetube", eye, at=[0, .358, .018], rotate=[36, 0, 0]))
    glass.append(grp("eyelens", [cyl("l", [0, .168, 0], .013, .006, "#5d86a8", round=.4)], at=[0, .358, .018], rotate=[36, 0, 0]))
    chrome += [cyl("head_screw", [.040, .318, .03], .006, .012, BR, axis="x", round=.4), box("plate", [0, .068, .112], [.05, .006, .012], ST, round=.4) if v == 3 else box("plate", [.0, .033, .122], [.05, .014, .006], ST, round=.4)]
    layers = [L("Steel", body, .4, .2), L("Plastic", dark, .45), L("Steel_chrome", chrome, .25, .9), L("Clear_glass", glass, .05), L("Lamp", lamps, .3)]
    mats = {"Steel": "steel", "Plastic": "plastic", "Steel_chrome": "steel", "Clear_glass": "clear_glass", "Lamp": "lamp"}
    write(D, f"c0{v}", "Student microscope: white " + ("side-profile base and angular arm" if v == 2 else "rounded base and curved arm") + ", black stage with clips and slide, condenser over a lamp, coaxial focus knobs, turret with three chrome objectives and an inclined eyepiece tube.",
          tags_of("microscope", ["science microscope", "magnifier scope"], mats, mount="surface", setting=["laboratory", "school"]), layers)

# ================================================================= jackhammer
def jackhammer(v):
    D = "everyday/props/tools/jackhammer"
    SI, SI2, SI3, K, K2, ST, ST2, BR = "#aeb3b7", "#878d93", "#686e74", "#222327", "#38393f", "#80858c", "#5c6066", "#9a6a3a"
    steel, rubber = [], []
    if v == 2:
        steel += [grp("head", [ext("front", [(-.105, .775), (.105, .775), (.115, .83), (.195, .885), (.195, 1.11), (.16, 1.145), (-.16, 1.145), (-.195, 1.11), (-.195, .885), (-.115, .83)], -.115, .115, SI, axis="z", soft=.018),
                               ext("side", [(-.115, .76), (.115, .76), (.115, 1.11), (.085, 1.16), (-.085, 1.16), (-.115, 1.11)], -.25, .25, SI, soft=.018, mode="intersect"),
                               grp("face", [box("panel", [0, .965, z], [.20, .24, .024], SI) for z in (.12, -.12)], mode="sub", blend=.008)])]
        steel += [grp("head_lines", [box("parting", [0, .895, 0], [.5, .006, .4], SI3), box("l", [.125, 1.0, 0], [.006, .3, .4], SI3, mirror="x")], mode="seam", blend=.006)]
    else:
        steel += [box("head", [0, 1.005, 0], [.36, .27, .22], SI, round=.28),
                  lathe("chin", [0, .84, 0], [[.092, -.065], [.105, -.03], [.14, .02], [.155, .075]], SI, size=[1, 1, .74], blend=.025),
                  box("sidecuts", [.205, .93, 0], [.05, .34, .3], SI, mode="sub", round=.3, mirror="x")]
    cap = [(-.175, 1.135), (.175, 1.135), (.175, 1.215), (.145, 1.25), (-.145, 1.25), (-.175, 1.215)]
    steel += [grp("topcap", [ext("front", cap, -.095, .095, K2, axis="z", soft=.022),
                             grp("fins", [box("g", [x, 1.21, z], [.008, .10, .03], K) for x in (-.115, .115) for z in (.095, -.095)], mode="sub", blend=.004),
                             box("mid", [0, 1.21, .098], [.15, .085, .018], K, mode="sub", round=.2)]),
              box("cap_gasket", [0, 1.137, 0], [.33, .016, .195], K, round=.3),
              grp("cap_bolts", [cyl("b", [x, 1.252, z], .014, .012, ST, round=.3) for x in (-.12, .12) for z in (-.055, .055)]),
              # badge without lettering, latch, screws
              box("badge", [0, 1.045, .110], [.10, .030, .012], SI2, round=.2), box("badge_in", [0, 1.045, .116], [.08, .016, .006], SI3, round=.3),
              ball("boss", [0, .945, .108], [.05, .06, .024], SI2),
              grp("screws", [cyl("s", [x, y, z], .012, .014, ST2, axis="z", round=.3) for x in (.14, -.14) for y in (1.09, .91) for z in (.112, -.112)]),
              box("backplate", [0, .975, -.114], [.17, .19, .016], SI2, round=.12), grp("vents", [box("v", [0, .975, -.124], [.12, .014, .012], K, repeat=lin(1, 5, 1, 0, .03, 0))]),
              # handle bosses
              grp("handle_mount", [cyl("neck", [.205, 1.045, 0], .055, .06, SI2, axis="x", round=.2), cyl("collar", [.243, 1.045, 0], .048, .022, SI, axis="x", round=.3),
                                   cyl("ring", [.258, 1.045, 0], .035, .012, BR, axis="x"), cyl("stem", [.30, 1.045, 0], .020, .13, ST2, axis="x")], mirror="x"),
              box("trigger", [-.34, 1.012, 0], [.085, .018, .022], ST, round=.5), box("trigger_hinge", [-.265, 1.015, 0], [.025, .05, .03], ST2, round=.3),
              # barrel, flange, front head
              lathe("barrel", [0, .65, 0], [[.092, -.125], [.092, -.085], [.082, -.078], [.082, .09], [.092, .10], [.092, .135]], SI),
              grp("barrel_rings", [box("r", [0, y, 0], [.3, .006, .3], SI3) for y in (.71, .60)], mode="seam", blend=.006),
              lathe("flange", [0, .50, 0], [[.085, -.035], [.108, -.028], [.108, .022], [.09, .032]], SI2),
              grp("flange_bolts", [cyl("b", [0, 0, 0], .012, .08, ST2, round=.3)], at=[0, .50, 0], repeat=rad(6, .096)),
              lathe("fronthead", [0, .37, 0], [[.042, -.085], [.062, -.072], [.062, -.035], [.048, -.028], [.048, .02], [.066, .03], [.068, .10]], K),
              grp("retainer", [box("side", [.062, .34, 0], [.018, .13, .036], K2, round=.3), cyl("pin", [.072, .39, 0], .014, .02, ST, axis="x", round=.3)], mirror="x"),
              box("latch", [0, .315, .058], [.07, .035, .03], K2, round=.3),
              # hose fitting
              rod("fit_stub", (-.13, .875, .03), (-.195, .825, .04), .028, ST2), rod("fit_nut", (-.19, .83, .04), (-.225, .80, .046), .037, ST), rod("fit_ferrule", (-.22, .805, .045), (-.258, .765, .05), .030, SI)]
    steel += [S("polygon", "shank", [0, .235, 0], [.07, .14, .07], ST, points=6), cyl("chisel_collar", [0, .285, 0], .042, .022, ST, round=.3),
              grp("blade", [box("b", [0, .09, 0], [.095, .18, .05], ST), grp("taper", [box("t", [s*.0, 0, 0], [.0, .0, .0], ST) for s in (1,)], mode="sub"),
                            box("f1", [0, .02, .055], [.2, .20, .06], ST, rotate=[8, 0, 0], mode="sub"), box("f2", [0, .02, -.055], [.2, .20, .06], ST, rotate=[-8, 0, 0], mode="sub"),
                            box("s1", [.078, .17, 0], [.06, .09, .1], ST, rotate=[0, 0, 40], mode="sub"), box("s2", [-.078, .17, 0], [.06, .09, .1], ST, rotate=[0, 0, -40], mode="sub")])]
    rubber += [grp("grips", [cyl("g", [.385, 1.045, 0], .033, .17, K, axis="x", round=.25), cyl("guard", [.30, 1.045, 0], .042, .016, K, axis="x", round=.4), cyl("end", [.468, 1.045, 0], .037, .014, K, axis="x", round=.4),
                             grp("rings", [cyl("o", [0, 0, 0], .034, .006, K2, axis="x")], at=[.39, 1.045, 0], repeat=lin(5, 1, 1, .028, 0, 0))], mirror="x"),
               spl("hose", [(-.25, .775, .048, .021), (-.33, .68, .058, .021), (-.36, .54, .05, .021), (-.40, .43, .03, .021), (-.47, .37, .0, .021)], K),
               cyl("hose_end", [-.475, .366, -.003], .022, .02, K2, axis="x")]
    b = steel[-1]
    b["children"] = [c for c in b["children"] if c["name"] != "taper"]
    layers = [L("Steel", steel, .4, .7), L("Rubber", rubber, .85)]
    write(D, f"c0{v}", "Road breaker standing on its chisel: " + ("chamfered clipped-profile motor head" if v == 2 else "rounded motor head over a turned chin") + ", ribbed black top cap, two rubber-gripped T handles with trigger, turned barrel and bolted flange, tool retainer, hex shank with flat blade and a curved air hose.",
          tags_of("jackhammer", ["pneumatic drill", "road drill"], {"Steel": "steel", "Rubber": "rubber"}, mount="held", setting=["street", "workshop"], hollow=()), layers)


# ================================================================= toolbox
def toolbox(v):
    D = "everyday/props/household/toolbox"
    RD, RD2, RD3, K, K2, CH, CH2 = "#d22d24", "#9c1d18", "#e4463a", "#1b1c1f", "#34363b", "#d4d8dd", "#8d939b"
    W, Dp, H0, HS, H1 = .46, .21, 0, .142, .215
    base, lid, chrome, handle = [], [], [], []
    w, d = W/2, Dp/2
    if v == 2:
        base += [box("body", [0, HS/2, 0], [W-.006, HS, Dp-.006], RD, round=.08),
                 box("rim", [0, HS-.006, 0], [W+.001, .012, Dp+.001], RD, round=.35)]
        lid += [grp("shell", [ext("front", [(-w, HS+.002), (w, HS+.002), (w, H1-.022), (w-.022, H1), (-w+.022, H1), (-w, H1-.022)], -d-.002, d+.002, RD, axis="z", soft=.008),
                              ext("side", [(-d-.002, HS), (d+.002, HS), (d+.002, H1-.02), (d-.018, H1), (-d+.018, H1), (-d-.002, H1-.02)], -.3, .3, RD, soft=.008, mode="intersect")])]
    else:
        base += [box("body", [0, HS/2, 0], [W-.008, HS, Dp-.008], RD, round=.14),
                 box("rim", [0, HS-.008, 0], [W, .016, Dp], RD, round=.5)]
        lid += [grp("shell", [box("dome", [0, HS+.012, 0], [W+.002, .13, Dp+.004], RD, round=.38), box("clip", [0, HS+.102, 0], [1, .2, 1], RD, mode="intersect", round=0)]),
                box("lid_rim", [0, HS+.009, 0], [W+.006, .014, Dp+.008], RD2, round=.45),
                box("lid_top", [0, H1-.012, 0], [W-.09, .012, Dp-.07], RD3, round=.5)]
    base += [grp("foot_lines", [box("l", [0, .014, 0], [W+.1, .004, Dp+.1], RD2)], mode="seam", blend=.004),
             grp("feet", [cyl("f", [x, .003, z], .012, .006, RD2) for x in (-.18, .18) for z in (-.07, .07)]),
             grp("end_recess", [box("r", [w-.001, .07, 0], [.008, .06, .12], RD2, round=.3)], mirror="x", mode="sub", blend=.003)]
    # hinge at the back
    for i, x in enumerate((-.14, .14)):
        base.append(cyl(f"knuckle_b{i}", [x, HS, -d-.004], .0085, .045, RD2, axis="x", round=.3))
        lid += [cyl(f"knuckle_a{i}", [x-.033, HS, -d-.004], .009, .024, CH2, axis="x", round=.3), cyl(f"knuckle_c{i}", [x+.033, HS, -d-.004], .009, .024, CH2, axis="x", round=.3)]
    base.append(cyl("hinge_pin", [0, HS, -d-.004], .0045, .40, CH2, axis="x"))
    f = d+.001
    # two over-centre latches and a middle hasp
    def latch(n, x):
        return grp(n, [box("keeper", [0, HS+.028, .003], [.040, .044, .006], CH, round=.2), box("lip", [0, HS+.016, .010], [.030, .010, .010], CH, round=.4),
                       box("plate", [0, HS-.032, .003], [.042, .056, .006], CH, round=.2), box("lever", [0, HS-.020, .010], [.030, .062, .008], CH, round=.3),
                       box("slot", [0, HS-.024, .016], [.010, .032, .006], K2, mode="sub", round=.4), cyl("pin", [0, HS-.050, .010], .006, .040, CH2, axis="x", round=.3),
                       cyl("r1", [-.015, HS+.040, .007], .004, .005, CH2, axis="z"), cyl("r2", [.015, HS+.040, .007], .004, .005, CH2, axis="z"),
                       cyl("r3", [-.015, HS-.053, .007], .004, .005, CH2, axis="z"), cyl("r4", [.015, HS-.053, .007], .004, .005, CH2, axis="z")], at=[x, 0, f])
    chrome += [latch("latch_l", -.145), latch("latch_r", .145)]
    lid += [grp("hasp", [box("plate", [0, HS+.006, .004], [.034, .050, .008], RD2, round=.2), box("tongue", [0, HS-.018, .008], [.022, .036, .008], RD2, round=.3),
                         box("eye", [0, HS-.016, .014], [.008, .016, .012], RD2, round=.3), cyl("pin", [0, HS+.028, .008], .005, .036, RD3, axis="x", round=.3)], at=[0, 0, f])]
    # handle
    if v == 2:
        handle += [spl("grip", [(-.085, H1+.004, 0, .012), (-.074, H1+.052, 0, .013), (-.045, H1+.068, 0, .016), (.045, H1+.068, 0, .016), (.074, H1+.052, 0, .013), (.085, H1+.004, 0, .012)], K)]
    else:
        handle += [grp("grip", [cyl("bar", [0, H1+.062, 0], .016, .13, K, axis="x", round=.3), rod("legl", (-.085, H1+.006, 0), (-.058, H1+.062, 0), .012, K), rod("legr", (.085, H1+.006, 0), (.058, H1+.062, 0), .012, K),
                              grp("ribs", [cyl("r", [0, 0, 0], .0175, .006, K2, axis="x")], at=[0, H1+.062, 0], repeat=lin(6, 1, 1, .016, 0, 0))])]
    chrome += [grp("mounts", [box("plate", [.092, H1+.001, 0], [.050, .006, .040], CH, round=.25), box("eye", [.085, H1+.010, 0], [.022, .018, .030], CH, round=.35),
                              cyl("pin", [.085, H1+.011, 0], .004, .038, CH2, axis="z"), cyl("r1", [.108, H1+.005, .011], .0045, .004, CH2), cyl("r2", [.108, H1+.005, -.011], .0045, .004, CH2)], mirror="x")]
    layers = [L("Steel", base, .35, .2), L("Steel_lid", lid, .35, .2), L("Steel_lid_fittings", chrome, .22, .9), L("Plastic_lid", handle, .5)]
    mats = {"Steel": "steel", "Steel_lid": "steel", "Steel_lid_fittings": "steel", "Plastic_lid": "plastic"}
    parts = {"lid": {"layers": ["Steel_lid", "Steel_lid_fittings", "Plastic_lid"], "joint": "hinge", "pivot": [0, HS, -d-.004], "axis": [1, 0, 0]}}
    write(D, f"c0{v}", "Portable steel toolbox: hollow red box with a " + ("chamfered" if v == 2 else "domed") + " hinged lid, back hinge, two chrome latches, middle hasp and a black carry handle on riveted mounts.",
          tags_of("toolbox", ["tool box", "tool chest"], mats, parts=parts, setting=["workshop"], hollow=("Steel", "Steel_lid")), layers)

# ================================================================= train set
def train_set(v):
    D = "everyday/props/toys/train_set"
    RL, TIE, TIE2, RD, RD2, BK, K2, GY, GY2, YE, YE2, BR, WN, ST = "#8d8177", "#7a5236", "#5c3c27", "#d0392c", "#94231b", "#202125", "#3a3c43", "#8c9096", "#63676e", "#edb41d", "#b8860f", "#e0b347", "#233241", "#c3c7cd"
    A, B = .50, .33          # oval half axes (centre line of the track)
    G, TY, TOP = .030, .006, .023   # half gauge, sleeper centre height, rail head height
    def pt(t, off=0):
        x, z = A*math.cos(t), B*math.sin(t)
        nx, nz = math.cos(t)/A, math.sin(t)/B; l = math.hypot(nx, nz)
        if v == 3:  # stadium: two straights and two half circles
            u = (t/(2*math.pi)) % 1
            sl, r = A-B, B; per = 4*sl+2*math.pi*r; d = u*per
            if d < r*math.pi/2: a = d/r; x, z, nx, nz = sl+r*math.cos(a), r*math.sin(a), math.cos(a), math.sin(a)
            elif d < r*math.pi/2+2*sl: x, z, nx, nz = sl-(d-r*math.pi/2), r, 0, 1
            elif d < r*1.5*math.pi+2*sl: a = math.pi/2+(d-r*math.pi/2-2*sl)/r; x, z, nx, nz = -sl+r*math.cos(a), r*math.sin(a), math.cos(a), math.sin(a)
            elif d < r*1.5*math.pi+4*sl: x, z, nx, nz = -sl+(d-r*1.5*math.pi-2*sl), -r, 0, -1
            else: a = 1.5*math.pi+(d-r*1.5*math.pi-4*sl)/r; x, z, nx, nz = sl+r*math.cos(a), r*math.sin(a), math.cos(a), math.sin(a)
            l = 1
        return x+off*nx/l, z+off*nz/l, nx/l, nz/l
    wood, rails, pl, metal, grey = [], [], [], [], []
    N = 100
    for off, n in ((G, "o"), (-G, "i")):
        for i in range(N):
            a, b = pt(2*math.pi*i/N, off), pt(2*math.pi*(i+1)/N, off)
            rails.append(rod(f"rail_{n}{i}", (a[0], TOP-.006, a[1]), (b[0], TOP-.006, b[1]), .006, RL, round=.6))
    M = 66
    for i in range(M):
        x, z, nx, nz = pt(2*math.pi*(i+.5)/M)
        wood.append(box(f"tie{i}", [x, TY, z], [.102, .012, .017], TIE if i % 3 else TIE2, rotate=[0, math.degrees(math.atan2(-nz, nx)), 0], round=.15))
    def car(n, t, ln, kids_pl, kids_st, kids_grey, wheels, wr=.015):
        x, z, nx, nz = pt(t)
        yaw = math.degrees(math.atan2(-nz, nx))   # heading along increasing t
        T = dict(at=[x, TOP, z], rotate=[0, yaw, 0])
        pl.append(grp(n, kids_pl, **T))
        if kids_grey: grey.append(grp(n+"_g", kids_grey, **T))
        ws = []
        for i, wz in enumerate(wheels):
            ws += [grp(f"w{i}", [cyl("tyre", [G, wr, 0], wr, .010, BK, axis="x", round=.25), cyl("hub", [G+.007, wr, 0], wr*.45, .006, GY, axis="x", round=.3)], at=[0, 0, wz], mirror="x"),
                   rod(f"axle{i}", (-G, wr, wz), (G, wr, wz), .004, GY2)]
        metal.append(grp(n+"_w", ws+kids_st, **T))
    def wagon(n, t, ln=.17):
        h = ln/2
        body = [box("floor", [0, .038, 0], [.064, .012, ln], BK, round=.1), box("body", [0, .070, 0], [.070, .056, ln-.012], RD, round=.08),
                grp("doors", [box("d", [0, .068, z], [.09, .046, .003], RD2) for z in (-.028, .028)], mode="seam", blend=.0025),
                grp("windows", [box("w", [s*.035, .076, z], [.006, .022, .020], WN, round=.2) for s in (1, -1) for z in (-.055, -.0, .055)]),
                box("band", [0, .050, 0], [.073, .006, ln-.010], BR, round=.3),
                box("end", [0, .066, h-.006], [.026, .042, .004], RD2, mirror="z", round=.1)]
        roof = [grp("roof", [cyl("r", [0, .075, 0], .046, ln-.006, GY, axis="z", round=.08), box("cut", [0, .048, 0], [.2, .1, ln+.1], GY, mode="sub"),
                             box("sides", [0, .1, 0], [.078, .2, ln+.1], GY, mode="intersect", round=.0)]),
                box("ridge", [0, .122, 0], [.010, .006, ln-.03], GY2, round=.6)]
        st = [box("coupler", [0, .037, s*(h+.008)], [.012, .007, .022], K2, round=.3) for s in (1, -1)]+[box(f"truck{s}", [0, .029, s*(h-.038)], [.040, .010, .046], K2, round=.2) for s in (1, -1)]
        car(n, t, ln, body, st, roof, [h-.022, h-.054, -h+.022, -h+.054], .013)
    # ---- steam engine (local +Z is its front)
    def loco(t):
        eng = [box("frame", [0, .040, -.005], [.060, .012, .200], BK, round=.15),
               cyl("boiler", [0, .070, .030], .026, .112, BK, axis="z", round=.05), cyl("smokebox", [0, .070, .092], .028, .024, K2, axis="z", round=.2), cyl("door", [0, .070, .106], .018, .006, BK, axis="z", round=.4),
               grp("bands", [cyl("o", [0, 0, z], .028, .005, BR, axis="z") for z in (-.005, .032, .066)], at=[0, .070, 0]),
               lathe("chimney", [0, .112, .082], [[.011, -.020], [.009, -.004], [.0135, .016], [.0135, .022]], BK), cyl("chimney_cap", [0, .135, .082], .015, .006, BR, round=.3), cyl("bore", [0, .14, .082], .008, .018, "#08080a", mode="sub"),
               lathe("dome", [0, .097, .040], [[.014, -.008], [.014, .004], [.009, .013], [0, .016]], BR), lathe("sand", [0, .097, .006], [[.011, -.008], [.011, .006], [0, .012]], BK),
               box("tank", [.026, .060, .012], [.014, .030, .092], BK, mirror="x", round=.2),
               box("cab", [0, .078, -.060], [.066, .068, .058], RD, round=.06), box("win_side", [.033, .090, -.060], [.008, .024, .032], WN, mirror="x", round=.15),
               box("win_front", [.019, .097, -.031], [.016, .016, .006], WN, mirror="x", round=.3),
               box("roof", [0, .116, -.062], [.076, .012, .074], K2, round=.5), box("bunker", [0, .062, -.098], [.062, .036, .020], RD2, round=.15),
               box("beam", [0, .040, .100], [.072, .016, .012], RD, round=.25),
               grp("catcher", [ext("plow", [(.100, .012), (.128, .012), (.104, .034), (.100, .034)], -.034, .034, RD, soft=.002), box("slot", [0, .02, .125], [.004, .03, .03], RD2, mode="sub", repeat=lin(5, 1, 1, .012, 0, 0))]),
               cyl("buffer", [.026, .040, .111], .006, .012, ST, axis="z", mirror="x"), cyl("lamp", [0, .102, .100], .007, .010, BR, axis="z", round=.3)]
        st = [rod(f"rod{s}", (s*.042, .022, .045), (s*.042, .022, -.045), .0035, ST) for s in (1, -1)]
        st += [box(f"cyl{s}", [s*.032, .032, .078], [.016, .020, .030], K2, round=.3) for s in (1, -1)]
        st += [box("coupler", [0, .037, -.112], [.012, .007, .022], K2, round=.3)]
        car("loco", t, .22, eng, st, [], [.078, .040, .0, -.040, -.080], .0175)
    def tramcar(n, t, front):
        ln = .118
        body = [box("floor", [0, .032, 0], [.060, .010, ln-.01], BK, round=.2), box("lower", [0, .055, 0], [.068, .040, ln], YE, round=.14 if front else .06),
                box("upper", [0, .086, 0], [.066, .028, ln-.004], YE, round=.14 if front else .06), box("belt", [0, .074, 0], [.070, .005, ln-.002], YE2, round=.3),
                grp("win", [box("w", [s*.033, .087, z], [.005, .020, .017], WN, round=.2) for s in (1, -1) for z in (-.040, -.015, .010, .035)]),
                grp("doors", [box("d", [0, .062, z], [.09, .062, .003], YE2) for z in (-.028, .022)], mode="seam", blend=.0025)]
        if front: body += [box("windscreen", [0, .086, ln/2-.002], [.048, .022, .005], WN, round=.3), cyl("lamp", [.017, .051, ln/2], .006, .006, "#fff4c8", axis="z", mirror="x", round=.3),
                           box("sign", [0, .100, ln/2-.003], [.030, .008, .006], "#f4efe0", round=.3)]
        roof = [box("roof", [0, .104, 0], [.064, .016, ln-.006], GY, round=.6), box("unit", [0, .115, .012], [.040, .010, .042], GY2, round=.35), box("unit2", [0, .114, -.035], [.030, .008, .024], GY2, round=.35)]
        st = [box("coupler", [0, .037, -(ln/2+.008)], [.012, .007, .022], K2, round=.3)]
        car(n, t, ln, body, st, roof, [ln/2-.025, -ln/2+.025], .013)
    def at_dist(t0, d):  # parameter d metres of track behind t0 (negative: ahead)
        t, run, step = t0, 0, -.002 if d > 0 else .002
        while run < abs(d):
            a, b = pt(t), pt(t+step); run += math.hypot(b[0]-a[0], b[1]-a[1]); t += step
        return t
    t0 = 1.95 if v == 2 else 1.75
    loco(t0); w1 = at_dist(t0, .215); wagon("wagon_a", w1); wagon("wagon_b", at_dist(w1, .192))
    u0 = t0+math.pi+.15
    tramcar("tram_a", u0, True); u1 = at_dist(u0, .132); tramcar("tram_b", u1, False); tramcar("tram_c", at_dist(u1, .132), False)
    layers = [L("Lumber", wood, .8), L("Steel", [grp("Rails", rails), grp("Running_gear", metal)], .35, .8), L("Plastic", pl, .35), L("Plastic_roofs", grey, .45)]
    mats = {"Lumber": "lumber", "Steel": "steel", "Plastic": "plastic", "Plastic_roofs": "plastic"}
    write(D, f"c0{v}", "Toy railway on " + ("an oval" if v == 2 else "a straight-sided loop") + " of sleepers and two rails: a black and red tank engine with chimney, dome, rods and ten wheels pulling two red wagons, and a three-part yellow tram on the far side.",
          tags_of("train_set", ["toy train", "train set", "model railway"], mats, setting=["home", "school"]), layers)


# ================================================================= greenhouse
def greenhouse(v):
    import random
    rnd = random.Random(7)
    D = "everyday/architecture/buildings/greenhouse"
    FR, FR2, BRK, BRK2, MOR, GL, SOIL, POT, POT2, LF, LF2, LF3, WD = "#7f9c82", "#62806a", "#b08a63", "#8d6a48", "#d9ccb4", "#cfe6e4", "#4d3526", "#c0683c", "#a5532d", "#4f8f34", "#6cab42", "#3b742b", "#9a6a42"
    W, Ln, S0, E, R = 1.80, 2.70, .24, 2.05, 3.15   # half width, half length, sill, eaves, ridge
    DX, DW = -.45, .46                               # door centre and half width
    pitch = math.degrees(math.atan2(R-E, W))
    slope = math.hypot(W, R-E)
    roof_y = lambda x: R-(R-E)*abs(x)/W
    brick, soil, frame, glass, door, dglass, leaf, fruit, pots = [], [], [], [], [], [], [], [], []
    # ---- brick plinth with coursed joints, doorstep
    brick += [grp("plinth", [box("o", [0, S0/2, 0], [2*W+.16, S0, 2*Ln+.16], BRK, round=.04), box("i", [0, S0/2, 0], [2*W-.22, S0+.1, 2*Ln-.22], BRK, mode="sub")]),
              grp("courses", [box("bed", [0, S0*.5, 0], [6, .016, 7], MOR), box("vx", [0, S0*.25, 0], [6, S0*.5, .014], MOR, repeat=lin(1, 1, 15, 0, 0, .37)), box("vx2", [0, S0*.75, .18], [6, S0*.5, .014], MOR, repeat=lin(1, 1, 15, 0, 0, .37)),
                              box("vz", [0, S0*.25, 0], [.014, S0*.5, 7], MOR, repeat=lin(10, 1, 1, .37, 0, 0)), box("vz2", [.18, S0*.75, 0], [.014, S0*.5, 7], MOR, repeat=lin(10, 1, 1, .37, 0, 0))], mode="seam", blend=.012),
              box("step", [DX, .07, Ln+.20], [1.16, .14, .28], BRK2, round=.1)]
    soil += [box("floor", [0, .045, 0], [2*W-.2, .09, 2*Ln-.2], "#8b7b66"), box("bed", [1.22, .12, 0], [.80, .10, 2*Ln-.45], SOIL, round=.3, mirror="x")]
    bar = .065
    bays = 8; zs = [-Ln+i*2*Ln/bays for i in range(bays+1)]
    gx = [-W, DX-DW-.04, DX+DW+.04, .62, 1.21, W]
    if v == 2:
        # ---- frame as separate bars
        frame += [grp("posts", [box(f"p{i}", [W, (S0+E)/2, z], [bar, E-S0, bar], FR, round=.15) for i, z in enumerate(zs)], mirror="x"),
                  grp("rails", [box("sill", [W, S0+.035, 0], [.09, .07, 2*Ln+.06], FR, round=.2), box("eave", [W, E, 0], [.10, .09, 2*Ln+.10], FR, round=.3), box("mid", [W, 1.10, 0], [.035, .035, 2*Ln], FR2, round=.3)], mirror="x"),
                  grp("rafters", [rod(f"r{i}", (W, E, z), (0, R, z), .034, FR) for i, z in enumerate(zs)], mirror="x"),
                  grp("purlins", [rod("p", (W*.5, roof_y(W*.5)+.01, -Ln), (W*.5, roof_y(W*.5)+.01, Ln), .022, FR2)], mirror="x"),
                  box("ridge", [0, R+.02, 0], [.11, .11, 2*Ln+.14], FR, round=.3),
                  grp("finials", [box("f", [0, R+.09, z], [.07, .06, .07], FR2, round=.4) for z in (-Ln-.03, Ln+.03)])]
        for e in (1, -1):
            zz = e*Ln
            for i, x in enumerate(gx if e == 1 else [-W, -1.08, -.36, .36, 1.08, W]):
                top = roof_y(x)
                frame.append(box(f"g{e}_{i}", [x, (S0+top)/2, zz], [bar, top-S0, bar], FR, round=.15))
            frame += [rod(f"ga{e}", (-W, E, zz), (0, R, zz), .042, FR), rod(f"gb{e}", (W, E, zz), (0, R, zz), .042, FR), box(f"tie{e}", [0, E, zz], [2*W, .06, .06], FR, round=.3)]
            if e == 1:
                frame += [box("sill_fl", [(-W+DX-DW)/2, S0+.035, zz], [DX-DW+W, .07, .09], FR, round=.2), box("sill_fr", [(W+DX+DW)/2, S0+.035, zz], [W-DX-DW, .07, .09], FR, round=.2),
                          box("lintel", [DX, 1.99, zz], [2*DW+.14, .09, .09], FR, round=.3), box("mid_r", [(W+DX+DW)/2, 1.10, zz], [W-DX-DW, .035, .035], FR2), box("mid_l", [(-W+DX-DW)/2, 1.10, zz], [DX-DW+W, .035, .035], FR2)]
            else:
                frame += [box("sill_b", [0, S0+.035, zz], [2*W, .07, .09], FR, round=.2), box("mid_b", [0, 1.10, zz], [2*W, .035, .035], FR2)]
    else:
        # ---- frame as thick walls with the panes cut out
        zc = [(a+b)/2 for a, b in zip(zs, zs[1:])]; pw = 2*Ln/bays-bar
        frame.append(grp("sides", [box("w", [W, (S0+E)/2, 0], [.075, E-S0, 2*Ln+.075], FR, round=.01)]
                         + [box(f"h{i}{j}", [W, y, z], [.3, h, pw], FR, mode="sub", round=.03) for i, z in enumerate(zc) for j, (y, h) in enumerate(((.705, .75), (1.56, .86)))], mirror="x"))
        gable = [(-W, S0), (W, S0), (W, E), (0, R), (-W, E)]
        def inset(x0, x1, y0, y1a, y1b): return [(x0, y0), (x1, y0), (x1, y1b), (x0, y1a)]
        for e in (1, -1):
            xs = [-W, -1.25, -.62, 0, .62, 1.25, W] if e == -1 else [-W, DX-DW-.04, DX+DW+.04, 0.62, 1.21, W]
            holes = []
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                x0, x1 = a+bar/2, b-bar/2
                rows = [(S0+.07, 1.07), (1.13, 1.97)]
                if e == 1 and i == 1: rows = []
                for j, (lo, hi) in enumerate(rows):
                    holes.append(ext(f"h{i}{j}", [(x0, lo), (x1, lo), (x1, hi), (x0, hi)], -.2, .2, FR, axis="z", mode="sub"))
                y1a, y1b = roof_y(x0)-.075, roof_y(x1)-.075
                if x0 < 0 < x1: holes.append(ext(f"t{i}", [(x0, 2.07), (x1, 2.07), (x1, y1b), (0, R-.085), (x0, y1a)], -.2, .2, FR, axis="z", mode="sub"))
                elif min(y1a, y1b) > 2.12: holes.append(ext(f"t{i}", inset(x0, x1, 2.07, y1a, y1b), -.2, .2, FR, axis="z", mode="sub"))
            holes.append(box("doorway", [DX, (S0+1.94)/2-.03, 0], [2*DW, 1.94-S0+.06, .4], FR, mode="sub"))
            frame.append(grp(f"gable{e}", [ext("g", gable, -.04, .04, FR, axis="z")]+holes, at=[0, 0, e*Ln]))
        frame += [grp("roofgrid", [box("r", [W/2, (E+R)/2, z], [slope+.05, .07, bar], FR, rotate=[0, 0, -pitch], round=.2) for z in zs], mirror="x"),
                  grp("purlins", [rod("p", (W*.5, roof_y(W*.5), -Ln), (W*.5, roof_y(W*.5), Ln), .024, FR2), box("eave", [W, E, 0], [.11, .09, 2*Ln+.12], FR, round=.3)], mirror="x"),
                  box("ridge", [0, R+.02, 0], [.12, .12, 2*Ln+.14], FR, round=.3)]
    # ---- roof vents (one propped open on each side)
    for s, z in ((1, zs[2]+.337), (-1, zs[5]+.337)):
        cx = s*.45
        frame += [grp(f"vent{s}", [box("o", [0, 0, 0], [.66, .045, .66], FR, round=.2), box("i", [0, 0, 0], [.54, .3, .54], FR, mode="sub")], at=[cx+s*.04, roof_y(.45)+.15, z], rotate=[0, 0, -s*(pitch-14)]),
                  rod(f"stay{s}", (s*.70, roof_y(.70), z), (s*.74, roof_y(.74)+.14, z), .016, FR2)]
        glass.append(box(f"ventpane{s}", [cx+s*.04, roof_y(.45)+.15, z], [.56, .012, .56], GL, rotate=[0, 0, -s*(pitch-14)]))
    # ---- thin panes
    glass += [box("side", [W, (S0+E)/2, 0], [.012, E-S0, 2*Ln], GL, mirror="x"),
              box("roof", [W/2, (E+R)/2+.012, 0], [slope, .012, 2*Ln], GL, rotate=[0, 0, -pitch]), box("roof_l", [-W/2, (E+R)/2+.012, 0], [slope, .012, 2*Ln], GL, rotate=[0, 0, pitch]),
              ext("back", [(-W, S0), (W, S0), (W, E), (0, R), (-W, E)], -Ln-.006, -Ln+.006, GL, axis="z"),
              grp("front", [ext("g", [(-W, S0), (W, S0), (W, E), (0, R), (-W, E)], Ln-.006, Ln+.006, GL, axis="z"), box("gap", [DX, 1.0, Ln], [2*DW+.02, 1.92, .2], GL, mode="sub")])]
    # ---- door leaf
    zd = Ln+.05
    door += [grp("leaf", [box("o", [0, 1.06, 0], [2*DW-.02, 1.76, .05], FR, round=.2), box("i", [0, 1.06, 0], [2*DW-.16, 1.62, .3], FR, mode="sub")], at=[DX, 0, zd]),
             box("midrail", [DX, .98, zd], [2*DW-.1, .07, .045], FR, round=.3), box("glazing", [DX, 1.42, zd], [.035, .84, .035], FR, round=.3), box("kick", [DX, .36, zd], [2*DW-.1, .22, .03], FR2, round=.2),
             grp("handle", [box("plate", [0, 0, 0], [.035, .12, .02], "#3c4140", round=.4), rod("lever", (0, .02, .03), (-.09, .02, .03), .013, "#3c4140"), rod("stub", (0, .02, 0), (0, .02, .03), .012, "#3c4140")], at=[DX+DW-.075, 1.05, zd+.03]),
             grp("hinges", [cyl("h", [DX-DW+.012, y, zd+.02], .018, .12, "#3c4140", round=.3) for y in (.45, 1.65)])]
    dglass.append(box("pane", [DX, 1.06, zd], [2*DW-.14, 1.66, .012], GL))
    # ---- pots with plants along both beds, a potting bench at the back
    def plant(n, x, y, z, h, red):
        ph = .24+rnd.random()*.06
        pots.append(lathe(f"pot{n}", [x, y+ph/2, z], [[.11, -ph/2], [.15, ph/2-.05], [.172, ph/2-.045], [.172, ph/2]], POT if n % 3 else POT2))
        pots.append(cyl(f"potbore{n}", [x, y+ph, z], .14, .10, POT2, mode="sub"))
        soil.append(cyl(f"potsoil{n}", [x, y+ph-.045, z], .145, .04, SOIL))
        top = y+ph+h
        leaf.append(rod(f"stem{n}", (x, y+ph-.06, z), (x, top, z), .026, LF3))
        k = int(h/.085)
        for i in range(k):
            a = i*2.4+n; f = (i+1)/(k+1); yy = y+ph+h*f; ln = .31*(1-.45*f)
            cxx, czz = x+math.cos(a)*ln*.5, z+math.sin(a)*ln*.5
            leaf.append(rod(f"petiole{n}_{i}", (x, yy, z), (cxx, yy+.015, czz), .022, LF3))
            leaf.append(S("sphere", f"leaf{n}_{i}", [cxx, yy+.015, czz], [ln*1.08, .075, ln*.5], (LF, LF2, LF3)[i % 3], rotate=[0, -math.degrees(a), 18]))
            if red and i % 3 == 1: fruit.append(ball(f"fruit{n}_{i}", [x+math.cos(a+1)*.045, yy-.02, z+math.sin(a+1)*.045], .09, "#d8422e" if n % 2 else "#e8862c"))
        leaf.append(ball(f"tip{n}", [x, top, z], [.11, .10, .11], LF2))
    n = 0
    for x in (-1.32, 1.32):
        for i in range(8):
            plant(n, x+rnd.uniform(-.05, .05), .17, -Ln+.38+i*.66, .75+rnd.random()*.6, n % 2 == 0); n += 1
    for x in (.35, .85): plant(n, x, .09, Ln-.45, .55, True); n += 1
    frame += [grp("bench", [box("slat", [0, .85, z], [1.7, .04, .12], WD, round=.2) for z in (-.16, 0, .16)] + [box("leg", [x, .45, z], [.06, .78, .06], WD) for x in (-.8, .8) for z in (-.18, .18)], at=[0, 0, -Ln+.45])]
    for i, x in enumerate((-.6, 0, .6)): plant(n, x, .87, -Ln+.45, .30, False); n += 1
    layers = [L("Brick", brick, .85), L("Soil", soil, .95), L("Clear_glass", glass, .04), L("Lumber", frame, .6), L("Lumber_door", door, .6), L("Clear_glass_door", dglass, .04),
              L("Leaf", leaf, .7), L("Flower", fruit, .5), L("Ceramic", pots, .75)]
    mats = {"Brick": "brick", "Soil": "soil", "Clear_glass": "clear_glass", "Lumber": "lumber", "Lumber_door": "lumber", "Clear_glass_door": "clear_glass", "Leaf": "leaf", "Flower": "flower", "Ceramic": "ceramic"}
    parts = {"door": {"layers": ["Lumber_door", "Clear_glass_door"], "joint": "hinge", "pivot": [DX-DW, 1.06, zd], "axis": [0, 1, 0]}}
    write(D, f"c0{v}", "Glasshouse on a low brick plinth: " + ("sage frame of separate posts, rails and rafters" if v == 2 else "sage frame cut from solid walls and gables") + ", thin clear panes, hinged glazed door, propped roof vents, potted plants and a bench inside.",
          tags_of("greenhouse", ["glasshouse", "hothouse", "conservatory"], mats, parts=parts, setting=["garden", "farm"]), layers)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        for v in (2, 3):
            globals()[n](v)
