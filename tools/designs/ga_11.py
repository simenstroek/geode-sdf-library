"""Quality redo, batch ga_11: bobsled, elevator, escalator, billboard, scoreboard, cafeteria, subway_station, fishbowl, desk_globe, folder.
python tools/designs/ga_11.py <type>[:v] [...]  writes candidates/cNN.json."""
import json, math, sys
from ga_01 import ROOT, S, box, cyl, ball, lathe, grp, lin, rad, L, rod, spl, ext, lz, write
from ga_05 import smooth
from ga_07 import tags, ringx
from ga_09 import tube

E = "everyday/props/"
B = "everyday/architecture/buildings/"


def finish(D, c, about, mats, layers, hollow=(), parts=None, **k):
    """mats: layer -> material; tags.layers is rebuilt from it."""
    t = tags(D, **k)
    t["layers"] = {n: {"material": m, **({"hollow": True} if n in hollow else {})} for n, m in mats.items()}
    if parts is not None: t["parts"] = parts
    write(D, c, about, t, layers)


# ================================================================= bobsled
def bobsled(v):
    D = "vehicles/props/vehicles/bobsled"
    BL, BL2, WH, SV, SV2, BK = "#1f66c4", "#134689", "#eef1f4", "#b9bec6", "#6d737c", "#1d1f25"
    if v == 5: BL, BL2 = "#cf2f2a", "#8f1d19"
    wid = [(0, -1.58), (.27, -1.57), (.36, -1.35), (.425, -.80), (.445, -.20), (.405, .35), (.31, .80), (.20, 1.18), (.135, 1.45), (.09, 1.56), (0, 1.62)]
    side = [(-1.58, .17), (-1.58, .70), (-.60, .765), (.08, .795), (.60, .68), (1.20, .49), (1.62, .36), (1.62, .26), (1.10, .16), (-1.0, .15)]

    def hull(g, c):
        return grp("body", [lz("loft", 0, .46, [(r + g if r else 0, z) for r, z in wid], c),
                            ext("profile", [(z, y + (g if y > .4 else -g)) for z, y in side], -.7, .7, c, soft=.14, mode="intersect")])

    def walls(g, c):
        plan = lambda d: [(x + (d if x > 0 else -d), z) for x, z in [(-.30, -1.55), (.30, -1.55), (.385, -1.25), (.425, -.6), (.41, -.05), (.35, .30), (-.35, .30), (-.41, -.05), (-.425, -.6), (-.385, -1.25)]]
        fins = grp("outline", [
            ext("sill", [(.30, .50), (-.02, .83), (-.95, .80), (-.95, .50)], -.7, .7, c, soft=.04),
            ext("sweep", [(-.55, .50), (-.62, .79), (-1.05, .93), (-1.50, 1.05), (-1.57, .50)], -.7, .7, c, soft=.04),
            ext("horn", [(-1.00, .86), (-1.64, 1.19), (-1.50, .88)], -.7, .7, c, soft=.02),
            ext("horn2", [(-1.30, .90), (-1.68, .99), (-1.53, .84)], -.7, .7, c, soft=.015)], mode="intersect")
        return grp("walls", [ext("outer", plan(g), .50, 1.25, c, axis="y", soft=.035), ext("inner", [(x, z - .5 if z < -1.5 else z) for x, z in plan(-.085 - g)], .30, 1.6, WH, axis="y", soft=.05, mode="sub"), fins], blend=.05)

    pit = lambda c: ext("cockpit", [(-.29, -1.34), (.29, -1.34), (.335, -.6), (.27, -.08), (.10, .14), (-.10, .14), (-.27, -.08), (-.335, -.6)], .40, 1.6, c, axis="y", soft=.07, mode="sub")
    shell = lambda g, c: grp("shell", [hull(g, c), walls(g, c), pit(BK)])
    white = ext("white", [(1.00, 1.40), (.36, .36), (-.12, .36), (-1.42, 1.40)], -.7, .7, WH, mode="intersect", soft=.02)
    body = [shell(0, BL), grp("deck", [shell(.008, WH), white]),
            box("cowl_line", [0, .72, .40], [1.1, .60, .016], "#9aa6b6", mode="seam", blend=.016),
            box("nose_line", [0, .45, 1.04], [.9, .7, .016], BL2, mode="seam", blend=.016),
            grp("blaze", [lz("h", 0, .46, [(r + .006 if r else 0, z) for r, z in wid], WH),
                          ext("p", [(z, y + .006 if y > .4 else y) for z, y in side], -.7, .7, WH, soft=.14, mode="intersect"),
                          ext("strip", [(-.025, 1.56), (.025, 1.56), (.085, 1.05), (0, .90), (-.085, 1.05)], .30, 1.0, WH, axis="y", soft=.01, mode="intersect")]),
            grp("side_stripe", [ext("s", [(-1.05, .46), (-.15, .42), (-.15, .49), (-1.05, .53)], .40, .452, WH, soft=.012)], mirror="x")]
    wings = [ext("canard", [(.08, 1.45), (.34, 1.36), (.62, .98), (.62, .78), (.10, .74)], .25, .345, BL, axis="y", soft=.045),
             ext("tail", [(.22, -.95), (.55, -1.28), (.56, -1.55), (.22, -1.56)], .40, .50, BL, axis="y", soft=.045)]
    body.append(grp("wings", [grp("w", wings, mirror="x")], blend=.045))
    steel = []
    for n, z0, z1 in (("front", .45, 1.35), ("rear", -1.52, -.52)):
        zm = (z0 + z1) / 2
        steel += [grp(f"skate_{n}", [tube("blade", [(.50, .030, z0), (.50, .030, z1 - .12), (.50, .055, z1 - .02), (.50, .115, z1 + .05)], .030, SV),
                                     ext("plate", [(z0 + .06, .04), (z1 - .14, .04), (z1 - .24, .125), (z0 + .14, .125)], .472, .528, SV2, soft=.012),
                                     cyl("hole", [.50, .085, zm], .026, .2, BK, axis="x", mode="sub", repeat=lin(1, 1, 3, 0, 0, (z1 - z0) * .2)),
                                     box("knee", [.42, .14, zm - .04], [.18, .055, .12], SV2, round=.3)], mirror="x"),
                  tube(f"axle_{n}", [(-.41, .14, zm - .04), (.41, .14, zm - .04)], .035, SV2),
                  cyl(f"kingpin_{n}", [0, .17, zm - .04], .085, .09, SV2, round=.2)]
    steel += [tube("steer", [(-.20, .60, -.02), (.20, .60, -.02)], .022, SV2)]
    if v == 5:
        steel += [tube("push", [(-.24, .55, -1.46), (-.24, .98, -1.68), (.24, .98, -1.68), (.24, .55, -1.46)], .030, SV)]
    seats = [grp(f"seat{i}", [box("base", [0, 0, 0], [.46, .07, .32], "#2b2e36", round=.5), box("back", [0, .12, -.17], [.44, .24, .08], "#2b2e36", round=.5, rotate=[-12, 0, 0])], at=[0, .44, z])
             for i, z in enumerate((-.42, -1.05))]
    finish(D, f"c0{v}", "Bobsled: one moulded lofted shell that swells amidships and narrows to the nose, white deck, cockpit cut out of it with side walls sweeping up into tail fins, stub wings grown from the hull, four steel skates.",
           {"Plastic": "plastic", "Steel": "steel", "Rubber": "rubber"}, [L("Plastic", body, .2), L("Steel", steel, .3, .85), L("Rubber", seats, .85)], hollow=("Plastic",))


# ================================================================= elevator
def elevator(v):
    D = E + "garden/elevator"
    ST, ST2, ST3, GL, GL2, DK, WD, WD2 = "#dfe2e5", "#b3b8bd", "#80868c", "#8fb2bd", "#c4dce2", "#2e3237", "#a8703f", "#86542c"
    W, H, P = 2.1, 3.9, .17
    h = W/2 - P/2
    BASE, MID, TOP = .20, 2.72, H - .14
    face = lambda n, yaw, kids: grp(n, kids, rotate=[0, yaw, 0])
    steel = [box("base", [0, BASE/2, 0], [W + .14, BASE, W + .14], ST2, round=.08), box("base_lip", [0, BASE + .015, 0], [W + .02, .05, W + .02], ST),
             grp("posts", [box("post", [h, (BASE + H)/2, h], [P, H - BASE, P], ST, round=.12)], mirror="xz"),
             grp("post_groove", [box("g", [h, 1.9, W/2], [.035, H, .025], ST2)], mirror="x", mode="sub")]
    glass, lamps = [], []
    for name, yaw in (("front", 0), ("right", 90), ("back", 180), ("left", 270)):
        fr = [box("mid", [0, MID, h], [W - P, .20, P*.8], ST), box("top", [0, H - .09, h], [W - P, .18, P], ST),
              box("sill", [0, BASE + .06, h], [W - P, .12, P*.7], ST), box("mid_line", [0, MID, h + P*.4], [W, .025, .03], ST3, mode="seam", blend=.012),
              box("up_mull", [0, (MID + TOP)/2, h], [.09, TOP - MID, .10], ST)]
        gl = [box("upper", [0, (MID + TOP)/2, h - .02], [W - P, TOP - MID, .05], GL),
              box("glint", [-.42, (MID + TOP)/2, h + .008], [.09, 1.3, .012], GL2, rotate=[0, 0, -32]), box("glint_clip", [0, (MID + TOP)/2, h], [W - P, TOP - MID - .16, .2], GL, mode="intersect")]
        gl = [gl[0], grp("glints", gl[1:])]
        if name != "front":
            fr += [box("mull", [.30, (BASE + MID)/2, h], [.085, MID - BASE, .10], ST, mirror="x"),
                   tube("handrail", [(-h, 1.22, h + .06), (h, 1.22, h + .06)], .034, ST2),
                   box("bracket", [.30, 1.22, h + .02], [.07, .07, .09], ST2, mirror="x")]
            gl += [box("lower", [0, (BASE + MID)/2, h - .02], [W - P, MID - BASE, .05], GL),
                   grp("glint2", [box("g", [.55, 1.75, h + .008], [.07, .9, .012], GL2, rotate=[0, 0, -32])])]
        steel.append(face(f"frame_{name}", yaw, fr)); glass.append(face(f"glass_{name}", yaw, gl))
    # ---- the entrance: jambs, head box with arrows, two sliding leaves
    steel += [box("jamb", [.69, (BASE + 2.40)/2, h + .02], [.13, 2.40 - BASE, .14], ST, mirror="x", round=.1),
              box("head", [0, 2.50, h + .03], [1.51, .24, .17], ST, round=.1), box("head_panel", [0, 2.50, h + .12], [.62, .17, .03], DK, round=.2),
              box("threshold", [0, BASE + .02, h + .06], [1.50, .06, .20], ST3),
              box("call_plate", [.86, 1.30, W/2 + .0], [.13, .36, .05], DK, round=.2)]
    lamps += [ext("up", [(-.22, 2.45), (-.06, 2.45), (-.14, 2.57)], h + .125, h + .155, "#46c25a", axis="z"),
              ext("down", [(.06, 2.56), (.22, 2.56), (.14, 2.44)], h + .125, h + .155, "#e05548", axis="z"),
              cyl("btn_up", [.86, 1.38, W/2 + .03], .035, .03, "#f4d35e", axis="z", round=.5), cyl("btn_dn", [.86, 1.23, W/2 + .03], .035, .03, "#f4d35e", axis="z", round=.5)]
    doors, parts = [], {}
    lw, open_ = .625, (0 if v == 2 else .36)
    for sd, sx in (("l", -1), ("r", 1)):
        x = sx*(lw/2 + .003 + open_)
        fr = [grp("leaf", [box("o", [0, 0, 0], [lw, 2.14, .07], ST), box("i", [0, .05, 0], [lw - .17, 1.82, .2], ST, mode="sub")], at=[x, BASE + 1.12, h - .03]),
              box("bar", [sx*(.09 + open_), 1.30, h + .035], [.05, .42, .05], ST3, round=.8)]
        if v == 3: fr = [box("leaf", [x, BASE + 1.12, h - .03], [lw, 2.14, .08], ST), box("groove", [x, BASE + 1.12, h + .02], [lw - .16, 1.9, .03], ST2, mode="sub"), fr[1]]
        doors.append(L(f"Steel_door_{sd}", fr, .3, .85))
        if v == 2: doors.append(L(f"Glass_door_{sd}", [box("pane", [x, BASE + 1.17, h - .04], [lw - .15, 1.84, .045], GL),
                                                     box("glint", [x + .06, 1.55, h - .014], [.06, .75, .012], GL2, rotate=[0, 0, -30])], .05))
        parts[f"{'left' if sx < 0 else 'right'}_door"] = {"layers": [f"Steel_door_{sd}"] + ([f"Glass_door_{sd}"] if v == 2 else []), "joint": "slide", "pivot": [sx*lw/2, 1.32, h], "axis": [sx, 0, 0]}
    # ---- roof: an open frame with a recessed deck and the hoist
    steel += [grp("roof_ring", [box("o", [0, H, 0], [W + .04, .14, W + .04], ST, round=.1), box("i", [0, H, 0], [W - 2*P, .4, W - 2*P], ST2, mode="sub")]),
              box("deck", [0, H - .22, 0], [W - P, .08, W - P], ST2), box("motor", [0, H - .11, -.15], [.55, .18, .42], ST3, round=.2),
              cyl("sheave", [0, H - .09, .28], .13, .12, DK, axis="x", round=.15), box("beam", [0, H - .15, .05], [W - P, .08, .10], ST3)]
    mats = {"Steel": "steel", "Clear_glass": "clear_glass", "Lamp": "lamp", "Steel_door_l": "steel", "Steel_door_r": "steel"}
    layers = [L("Steel", steel, .35, .8), L("Lamp", lamps, .3)]
    if v == 2:
        layers.append(L("Clear_glass", glass, .05)); mats.update(Glass_door_l="clear_glass", Glass_door_r="clear_glass")
    else:
        # half open: a wooden cab behind the doors, glass only on the three other faces
        glass.pop(0); layers.append(L("Clear_glass", glass, .05))
        ci = h - .14
        layers.append(L("Lumber", [grp("cab", [box("o", [0, (BASE + 2.45)/2, -.06], [2*ci, 2.45 - BASE, 2*ci - .1], WD), box("i", [0, BASE + 1.2, .25], [2*ci - .2, 2.2, 2*ci], WD2, mode="sub"),
                                               box("boards", [0, 1.4, -.06], [.02, 2.4, 2.1], WD2, mode="seam", blend=.016, repeat=lin(7, 1, 1, .23, 0, 0))]),
                                   box("floor", [0, BASE + .05, .0], [2*ci, .06, 2*ci], "#7c6a55")], .6))
        mats["Lumber"] = "lumber"
        steel += [tube("cab_rail", [(-.55, 1.15, -.55), (.55, 1.15, -.55)], .035, ST),
                  box("lintel_wall", [.0, 2.55, h - .06], [W - P, .16, .06], ST2), box("cheek", [.77, 1.35, h - .03], [.14, 2.3, .07], ST2, mirror="x")]
    layers += doors
    finish(D, f"c0{v}", "Elevator: square metal-framed glass lift tower, sliding double doors under a head box with up and down arrows, call buttons, upper glazed storey and hoist on top" + (", doors half open on a wooden cab." if v == 3 else "."),
           mats, layers, hollow=("Steel", "Steel_door_l", "Steel_door_r", "Lumber", "Clear_glass", "Glass_door_l", "Glass_door_r"), parts=parts)


# ================================================================= escalator
def escalator(v):
    D = E + "garden/escalator"
    SV, SV2, SV3, GY, GY2, YL, BK, DK = "#c6cacf", "#a3a9b0", "#747a82", "#80858c", "#5c6168", "#f0c22e", "#1e1f23", "#383c42"
    z0, z1, y0, y1 = 2.25, -2.05, .30, 3.30        # incline: foot (z0, y0) to head (z1, y1)
    m = (y1 - y0)/(z0 - z1)
    line = lambda z: y0 + (z0 - z)*m
    X = .80                                         # balustrade centre line
    under = 2.35
    def side(n, x0, x1, c, lift=0, soft=.04):
        return grp(n, [ext("foot", [(3.15, 0), (3.15, y0 + lift), (z0, y0 + lift), (1.3, 0)], x0, x1, c, soft=soft),
                       ext("run", [(z0 + .02, 0), (z0 + .02, y0 + lift), (z1, y1 + lift), (z1, under), (1.3, 0)], x0, x1, c, soft=soft),
                       ext("head", [(z1 + .04, under), (z1 + .04, y1 + lift), (-3.35, y1 + lift), (-3.35, under)], x0, x1, c, soft=soft)])
    skirt = [grp("sides", [side("flank", .60, .99, SV, .22)], mirror="x"),
             grp("trim", [ext("run", [(z0, y0 + .06), (z0, y0 + .13), (z1, y1 + .13), (z1, y1 + .06)], .975, 1.005, SV3, soft=.008),
                          ext("foot", [(3.1, .06 + y0 - .08), (3.1, y0 + .05), (z0, y0 + .13), (z0, y0 + .06)], .975, 1.005, SV3)], mirror="x"),
             grp("inner_guard", [ext("run", [(z0, y0 + .06), (z0, y0 + .18), (z1, y1 + .18), (z1, y1 + .06)], .57, .61, DK, soft=.008)], mirror="x"),
             side("belly", -.62, .62, SV2, -.55)]
    skirt += [grp("panel_joints", [box("j", [1.0, 1.8, z], [.1, 4.0, .022], SV3) for z in (1.3, -.1, -1.45, -2.65)], mode="seam", blend=.016, mirror="x"),
              box("support", [0, (under + .05)/2, -2.95], [1.5, under + .05, .55], SV2, round=.06), box("support_foot", [0, .06, -2.95], [1.75, .12, .75], SV3, round=.2),
              box("support_slot", [0, 1.2, -2.65], [.9, 1.8, .08], SV3, mode="sub", round=.1)]
    steps = []
    n = 14; dz = (z0 - z1)/n; dy = (y1 - y0)/n
    for i in range(n):
        zf = z0 - i*dz; top = y0 + (i + 1)*dy
        steps += [box(f"step{i}", [0, top - .20, zf - dz/2 - .02], [1.19, .40, dz + .04], GY),
                  box(f"nose{i}", [0, top - .012, zf - .035], [1.14, .045, .07], YL)]
    steps += [grp("ribs", [box("r", [0, 0, 0], [.022, 6.6, 4.3], GY2)], at=[0, 1.9, .1], mode="seam", blend=.012, repeat=lin(9, 1, 1, .125, 0, 0)),
              box("low_floor", [0, y0 - .06, 2.66], [1.19, .12, .84], GY), box("high_floor", [0, y1 - .06, -2.70], [1.19, .12, 1.32], GY),
              box("low_comb", [0, y0 + .005, 2.30], [1.19, .03, .12], YL), box("high_comb", [0, y1 + .005, -2.09], [1.19, .03, .12], YL),
              box("low_plate", [0, .09, 3.45], [1.95, .18, .80], SV2, round=.05), box("low_plate_top", [0, .20, 3.30], [1.25, .14, .50], SV, round=.05),
              grp("plate_ribs", [box("r", [0, .275, 3.30], [.03, .03, .52], SV3)], mode="seam", blend=.01, repeat=lin(7, 1, 1, .16, 0, 0))]
    # ---- balustrades and handrails
    top = lambda z: line(z) + .98
    path = [(2.45, y0 + .40), (2.85, y0 + .34), (3.20, y0 + .50), (3.28, y0 + .76), (3.14, y0 + .99), (2.80, y0 + 1.02), (z0, y0 + .98),
            (z1, y1 + .98), (-2.50, y1 + 1.09), (-3.15, y1 + 1.09), (-3.45, y1 + .90), (-3.45, y1 + .60), (-3.20, y1 + .42), (-2.8, y1 + .42)]
    q = [path[0]]
    for a, b in zip(path, path[1:]):
        k = 8 if abs(b[0] - a[0]) > 2 else 1
        q += [(a[0] + (b[0] - a[0])*i/k, a[1] + (b[1] - a[1])*i/k) for i in range(1, k + 1)]
    rail = [grp("handrail", [rod(f"h{i}", (X, a[1], a[0]), (X, b[1], b[0]), .085, BK) for i, (a, b) in enumerate(zip(q, q[1:])) if a != b], mirror="x")]
    bal_c = "#b9d2da" if v == 2 else SV
    wall = [ext("run", [(z0, y0 + .15), (z0, y0 + .96), (z1, y1 + .96), (z1, y1 + .15)], X - .045, X + .045, bal_c),
            ext("foot", [(2.95, y0 + .15), (3.12, y0 + .45), (3.12, y0 + .86), (2.85, y0 + .98), (z0, y0 + .96), (z0, y0 + .15)], X - .045, X + .045, bal_c),
            ext("head", [(z1 + .02, y1 + .15), (z1 + .02, y1 + .96), (-2.50, y1 + 1.05), (-3.25, y1 + 1.05), (-3.35, y1 + .60), (-3.2, y1 + .15)], X - .045, X + .045, bal_c)]
    seams = grp("joints", [box("j", [X, 2.6, z], [.3, 5, .02], SV3) for z in (z0, .80, -.65, z1)], mode="seam", blend=.014)
    balustrade = grp("balustrade", wall + [seams], mirror="x")
    mats = {"Steel": "steel", "Plastic": "plastic", "Rubber": "rubber"}
    layers = [L("Rubber", rail, .6)]
    if v == 2:
        layers += [L("Steel", skirt, .3, .8), L("Plastic", steps, .6), L("Clear_glass", [balustrade], .05)]; mats["Clear_glass"] = "clear_glass"
    else:
        skirt = [x for x in skirt if not x["name"].startswith("support")]
        skirt += [ext("wedge", [(1.35, 0), (z1, under + .03), (-3.35, under + .03), (-3.35, 0)], -.95, .95, SV2, soft=.05),
                  box("door", [.95, .85, -2.6], [.1, 1.5, .8], SV3, mode="seam", blend=.022), box("handle", [.96, .9, -2.3], [.05, .2, .07], BK, round=.6)]
        layers += [L("Steel", skirt + [balustrade], .3, .8), L("Plastic", steps, .6)]
    finish(D, f"c0{v}", "Escalator: ribbed grey steps with yellow edges between silver flanks, " + ("glass" if v == 2 else "solid steel") + " balustrades with black handrails looping round both ends, landing plate below and level head above on its support.",
           mats, layers, hollow=("Steel", "Clear_glass", "Plastic"))


# ================================================================= billboard
def billboard(v):
    D = E + "garden/billboard"
    ST, ST2, ST3, DK = "#8f969e", "#b9bfc5", "#5b6168", "#34383e"
    W, H, Y = 6.2, 3.0, 2.45
    cy = Y + H/2
    zf = .12
    steel = [grp("frame", [box("o", [0, cy, .02], [W + .24, H + .24, .26], ST, round=.04), box("i", [0, cy, .17], [W, H, .12], DK, mode="sub")]),
             box("lip", [0, cy + H/2 + .14, .04], [W + .30, .07, .32], ST2), box("back_skin", [0, cy, -.13], [W + .1, H + .1, .06], ST2)]
    # ---- back bracing and catwalk
    steel += [box("stringer", [0, Y + .55, -.24], [W - .1, .16, .18], ST3, repeat=lin(1, 3, 1, 0, .95, 0)) ]
    steel[-1] = box("stringer", [0, cy, -.24], [W - .1, .16, .18], ST3, repeat=lin(1, 3, 1, 0, .98, 0))
    steel += [box("upright", [0, cy, -.22], [.14, H, .14], ST3, repeat=lin(5, 1, 1, 1.45, 0, 0)),
              box("walk", [0, Y - .34, .30], [W + .55, .12, .72], ST3, round=.1), box("walk_edge", [0, Y - .34, .68], [W + .60, .16, .08], ST2, round=.2),
              box("walk_slots", [0, Y - .28, .45], [.06, .06, .36], DK, mode="sub", repeat=lin(16, 1, 1, .42, 0, 0)),
              grp("walk_arms", [box("arm", [0, Y - .45, .10], [.14, .14, .9], ST3), box("riser", [0, Y - .17, -.12], [.14, .42, .12], ST3)], repeat=lin(5, 1, 1, 1.45, 0, 0)),
              grp("lights", [box("body", [0, Y - .21, .55], [.38, .15, .22], ST2, round=.25), box("hood", [0, Y - .13, .52], [.42, .05, .28], ST, round=.3),
                             box("glass", [0, Y - .165, .65], [.30, .07, .05], "#f4ecc0", round=.3)], repeat=lin(5, 1, 1, 1.40, 0, 0))]
    if v == 2:
        steel += [cyl("post", [0, (Y - .4)/2, -.12], .19, Y - .4, ST, round=.02), cyl("flange", [0, .06, -.12], .34, .12, ST2, round=.15),
                  grp("bolts", [cyl("bolt", [0, 0, 0], .035, .07, DK)], at=[0, .14, -.12], repeat=rad(8, .27)),
                  cyl("collar", [0, .32, -.12], .24, .12, ST3, round=.2), cyl("collar2", [0, Y - .62, -.12], .25, .16, ST3, round=.2),
                  box("head", [0, Y - .42, -.14], [3.4, .24, .30], ST3, round=.1),
                  grp("struts", [rod("s", (.12, Y - 1.15, -.12), (1.45, Y - .46, -.12), .07, ST)], mirror="x")]
    else:
        steel += [grp("post", [cyl("p", [2.0, (Y - .3)/2, -.20], .14, Y - .3, ST), cyl("flange", [2.0, .06, -.20], .28, .12, ST2, round=.15),
                               grp("bolts", [cyl("bolt", [0, 0, 0], .03, .07, DK)], at=[2.0, .14, -.20], repeat=rad(6, .21))], mirror="x"),
                  rod("x1", (-2.0, .35, -.20), (2.0, Y - .6, -.20), .06, ST3), rod("x2", (2.0, .35, -.20), (-2.0, Y - .6, -.20), .06, ST3),
                  box("tie", [0, Y - .5, -.20], [4.3, .18, .18], ST3)]
    # ---- the picture: flat cut-outs stacked a few millimetres apart
    def flat(n, pts, k, c): return ext(n, [(x, Y + y) for x, y in pts], zf - .03, zf + .012*k, c, axis="z")
    sky = "#8fc3e8"
    paper = [box("sky", [0, cy, zf - .01], [W, H, .03], sky), box("sky_top", [0, Y + H - .4, zf], [W, .8, .03], "#6aa9dc")]
    for i, (x, y, s) in enumerate([(-1.9, 2.45, 1.0), (.75, 2.62, .8), (2.2, 2.20, .7)]):
        paper.append(grp(f"cloud{i}", [cyl("c", [x + dx*s, Y + y + dy*s, zf + .004], r*s, .04, "#f3f6f8", axis="z") for dx, dy, r in [(0, 0, .24), (.30, -.06, .17), (-.30, -.07, .16)]]))
    for i, (x, hw, top, c) in enumerate([(-1.45, 1.35, 2.05, "#7d8fb4"), (.15, 1.55, 2.30, "#8798bd"), (1.85, 1.20, 1.85, "#7386ac")]):
        paper += [flat(f"mount{i}", [(x - hw, .85), (x + hw, .85), (x, top)], 1 + i*.5, c),
                  flat(f"snow{i}", [(x - hw*.30, top - (top - .85)*.30), (x, top - (top - .85)*.40), (x + hw*.30, top - (top - .85)*.30), (x, top)], 1.6 + i*.5, "#eef2f6")]
    paper += [flat("lake", [(-3.1, 0), (3.1, 0), (3.1, .98), (-3.1, .98)], 3, "#4f9bbf"),
              flat("shine", [(-.55, .75), (.75, .75), (.55, .83), (-.35, .83)], 3.6, "#b9def0"), flat("shine2", [(-.1, .45), (1.1, .45), (.95, .52), (.05, .52)], 3.6, "#b9def0"),
              flat("shore_l", [(-3.1, 0), (-.5, 0), (-1.2, .55), (-3.1, 1.10)], 4, "#6d9a3c"), flat("shore_r", [(.9, 0), (3.1, 0), (3.1, 1.15), (1.7, .60)], 4, "#7eaa44"),
              flat("meadow", [(-3.1, 0), (3.1, 0), (3.1, .16), (-3.1, .24)], 5, "#c9b650")]
    for i, (x, y, s) in enumerate([(-2.75, .65, 1.45), (-2.30, .55, 1.15), (-1.90, .50, .85), (-1.55, .45, .65), (2.80, .70, 1.25), (2.40, .62, 1.0), (2.02, .55, .75), (1.70, .50, .55)]):
        paper.append(grp(f"pine{i}", [flat("t0", [(x - .24*s, y), (x + .24*s, y), (x, y + .75*s)], 6 + i*.15, "#2f5d3a"),
                                      flat("t1", [(x - .18*s, y + .35*s), (x + .18*s, y + .35*s), (x, y + 1.05*s)], 6 + i*.15, "#376b42"),
                                      flat("trunk", [(x - .04, y - .2), (x + .04, y - .2), (x + .04, y + .05), (x - .04, y + .05)], 6 + i*.15, "#6b4a30")]))
    layers = [L("Steel", steel, .4, .7), L("Paper", paper, .8)]
    mats = {"Steel": "steel", "Paper": "paper"}
    if v == 3:
        layers.append(L("Lumber", [grp("boards", [box("b", [0, cy, -.19], [W + .14, H + .14, .09], "#a8794a"), box("g", [0, cy, -.23], [W + .3, .025, .1], "#7d5631", mode="seam", blend=.018, repeat=lin(1, 9, 1, 0, .34, 0))])], .8))
        mats["Lumber"] = "lumber"
        steel[:] = [x for x in steel if x["name"] != "back_skin"]
    finish(D, f"c0{v}", "Billboard: wide framed picture of a mountain lake with pines, braced at the back, a catwalk with lamps under it, on " + ("one stout bolted post." if v == 2 else "two braced posts."),
           mats, layers, hollow=("Steel",))


# ================================================================= scoreboard
def scoreboard(v):
    D = E + "garden/scoreboard"
    WH, DK, DK2, DK3, GY, GY2, CO = "#eceeef", "#3a3d43", "#2b2e33", "#1b1d21", "#9aa0a7", "#6e747b", "#b5b2aa"
    W = 4.6
    steel, lamps, conc = [], [], []

    def framed(n, x, y, w, h, z=.0, d=.34, c=DK):
        return [box(n, [x, y, z], [w, h, d], c, round=.02),
                grp(n + "_edge", [box("o", [x, y, z + d/2], [w, h, .07], WH), box("i", [x, y, z + d/2], [w - .14, h - .14, .2], WH, mode="sub")])]

    def window(n, x, y, z, w=.30, h=.46, lit=None):
        out = [grp(n, [box("o", [x, y, z + .02], [w + .09, h + .09, .05], DK2), box("i", [x, y, z + .03], [w, h, .1], DK3, mode="sub")])]
        if lit:
            lamps.append(grp(n + "_dots", [cyl("dot", [0, 0, 0], .062, .05, lit, axis="z", round=.4)], at=[x, y, z + .005], repeat=lin(2, 3, 1, .14, .145, 0)))
        else:
            steel.append(box(n + "_glass", [x, y, z - .0], [w + .01, h + .01, .03], DK3))
        return out

    steel += framed("main", 0, 2.93, W, 2.05) + framed("header", 0, 4.33, W, .66, d=.30)
    steel += [box("neck", [1.35, 3.98, -.05], [.14, .14, .14], GY2, mirror="x")]
    zf = .17
    steel += framed("centre", 0, 3.60, 1.86, .68, z=zf - .02, d=.14, c=DK2)
    for i, x in enumerate((-.65, -.24, .24, .65)):
        steel += window(f"mid{i}", x, 3.60, zf + .05, lit={0: "#f2c53d", 1: "#f2c53d", 2: "#62c66a", 3: "#62c66a"}[i] if i in (1, 2) else None)
    for sx in (-1, 1):
        for i, x in enumerate((1.33, 1.75)):
            steel += window(f"side{sx}{i}", sx*x, 3.30, zf - .01, lit=("#e8564a" if sx < 0 else "#4aa8e8") if i == 0 else None)
    for i, x in enumerate((-1.95, -1.53, -.86, -.44, .44, .86, 1.53, 1.95)):
        steel += window(f"low{i}", x, 2.34, zf - .01, lit="#f2c53d" if i in (1, 2, 5) else None)
    steel += [box("plate", [0, 2.86, zf], [.52, .16, .05], GY2, round=.15),
              grp("plate_dots", [cyl("d", [0, 0, 0], .035, .04, WH, axis="z")], at=[0, 2.86, zf + .03], repeat=lin(3, 1, 1, .14, 0, 0))]
    steel += [grp("panel_joints", [box("j", [x, 2.93, zf], [.022, 1.9, .1], DK3) for x in (-1.05, 1.05)] + [box("k", [0, 2.68, zf], [4.45, .022, .1], DK3)], mode="seam", blend=.016)]
    # back: ribs and a header brace
    steel += [box("rib", [0, 2.93, -.20], [.12, 2.0, .10], GY2, repeat=lin(5, 1, 1, 1.08, 0, 0)), box("rail", [0, 2.93, -.22], [W - .1, .12, .10], GY2, repeat=lin(1, 3, 1, 0, .80, 0)),
              box("back_head", [0, 4.33, -.18], [W - .2, .12, .10], GY2)]
    if v == 2:
        steel += [grp("post", [cyl("p", [1.55, 1.04, -.02], .13, 1.80, GY), cyl("collar", [1.55, 1.82, -.02], .18, .18, GY2, round=.2), cyl("base", [1.55, .28, -.02], .18, .14, GY2, round=.2),
                               cyl("cap", [1.55, 4.72, -.05], .09, .16, GY2, round=.3)], mirror="x")]
        conc += [grp("foot", [box("f", [1.55, .11, -.02], [.56, .22, .56], CO, round=.08), box("chamfer", [1.55, .23, -.02], [.42, .06, .42], CO, round=.2)], mirror="x")]
    else:
        steel += [grp("lattice", [cyl("a", [1.30, 1.05, .0], .075, 1.85, GY), cyl("b", [1.80, 1.05, .0], .075, 1.85, GY),
                                  box("r", [1.55, 1.0, 0], [.52, .09, .09], GY2, repeat=lin(1, 4, 1, 0, .45, 0)),
                                  rod("d1", (1.30, .45, 0), (1.80, .90, 0), .045, GY2), rod("d2", (1.80, .90, 0), (1.30, 1.35, 0), .045, GY2), rod("d3", (1.30, 1.35, 0), (1.80, 1.80, 0), .045, GY2)], mirror="x")]
        conc += [grp("foot", [box("f", [1.55, .11, 0], [.95, .22, .50], CO, round=.08)], mirror="x")]
        lamps += [cyl("siren", [1.9, 4.75, 0], .13, .18, "#e8564a", round=.5, mirror="x")]
        steel += [cyl("siren_base", [1.9, 4.66, 0], .16, .07, GY2, mirror="x")]
    finish(D, f"c0{v}", "Scoreboard: dark board with white-edged header, centre box and rows of lamp windows, on two " + ("round grey posts" if v == 2 else "lattice legs") + " with concrete footings.",
           {"Steel": "steel", "Lamp": "lamp", "Concrete": "concrete"}, [L("Steel", steel, .5, .5), L("Lamp", lamps, .3), L("Concrete", conc, .9)], hollow=("Steel",))


# ================================================================= cafeteria
def cafeteria(v):
    D = B + "cafeteria"
    CR, CR2, FR, GY, BR, BR2, WD, WD2, GL, GL2, FL = "#e9e0cc", "#cfc3a8", "#3c4045", "#8b9096", "#c9a57e", "#a8855f", "#b98552", "#8d5f36", "#9fc0c8", "#d4e6ea", "#d9d3c4"
    W, D_, = 8.0, 5.8
    hx, hz = W/2, D_/2
    y0, yw, top = .24, 2.95, 4.0
    brick, glass, wood, steel, food, sign, door = [], [], [], [], [], [], []
    brick += [box("slab", [0, y0/2, 0], [W + .9, y0, D_ + .9], FL, round=.03), box("slab_step", [0, .05, 0], [W + 1.1, .10, D_ + 1.1], CR2),
              grp("tiles", [box("j", [0, y0, 0], [.025, .1, D_ + 1.0], CR2, repeat=lin(8, 1, 1, 1.12, 0, 0)), box("k", [0, y0, 0], [W + 1.0, .1, .025], CR2, repeat=lin(1, 1, 7, 0, 0, 1.1))], mode="seam", blend=.018),
              box("back_wall", [0, (y0 + yw)/2, -hz + .15], [W, yw - y0, .30], BR), box("left_wall", [-hx + .15, (y0 + yw)/2, 0], [.30, yw - y0, D_], BR),
              grp("courses", [box("b", [0, 0, -hz], [W + .1, .025, .1], BR2), box("l", [-hx, 0, 0], [.1, .025, D_ + .1], BR2)], at=[0, 1.6, 0], mode="sub", repeat=lin(1, 11, 1, 0, .23, 0)),
              grp("back_window", [box("o", [x, 1.85, -hz], [1.2, 1.0, .8], FR) for x in (-2.0, 2.0)], mode="sub")]
    glass += [box("back_pane", [x, 1.85, -hz + .12], [1.2, 1.0, .06], GL) for x in (-2.0, 2.0)]
    steel += [grp(f"back_frame{i}", [box("o", [0, 0, 0], [1.32, 1.12, .08], FR), box("i", [0, 0, 0], [1.14, .94, .3], FR, mode="sub"), box("m", [0, 0, 0], [.08, .98, .07], FR)], at=[x, 1.85, -hz - .01]) for i, x in enumerate((-2.0, 2.0))]
    # ---- corner columns, fascia, canopy, roof
    brick += [box("column", [x, (y0 + yw)/2, z], [.34, yw - y0, .34], CR, round=.05) for x, z in ((hx - .17, hz - .17), (-hx + .17, hz - .17), (hx - .17, -hz + .17))]
    brick += [grp("fascia", [box("o", [0, (3.08 + top)/2, 0], [W + .14, top - 3.08, D_ + .14], CR, round=.05), box("i", [0, top, 0], [W - .3, .36, D_ - .3], CR2, mode="sub")]),
              box("coping", [0, top - .02, hz + .02], [W + .28, .10, .24], CR2, mirror="z"), box("coping_x", [hx + .02, top - .02, 0], [.24, .10, D_ + .2], CR2, mirror="x"),
              box("roof", [0, top - .20, 0], [W - .2, .08, D_ - .2], GY),
              grp("fascia_joints", [box("j", [0, 3.55, 0], [.022, 1.0, D_ + .4], CR2, repeat=lin(5, 1, 1, 1.75, 0, 0))], mode="seam", blend=.018),
              box("ac", [-2.2, top - .02, -1.2], [1.2, .34, .9], GY, round=.1), box("vent", [-.6, top - .06, -1.6], [.4, .26, .4], GY, round=.2)]
    steel += [grp("canopy", [box("o", [0, 3.03, 0], [W + .80, .14, D_ + .80], GY, round=.05), box("i", [0, 3.03, 0], [W - .2, .3, D_ - .2], GY, mode="sub")]),
              grp("canopy_edge", [box("o", [0, 2.95, 0], [W + .84, .06, D_ + .84], FR), box("i", [0, 2.95, 0], [W + .62, .3, D_ + .62], FR, mode="sub")]),
              box("ceiling", [0, 3.04, 0], [W - .1, .10, D_ - .1], "#f3ead2")]
    # ---- curtain walls: front (+z) with the door bay, and the right side
    front_x = [-3.66, -2.62, -1.57, -.52, .52, 1.57, 2.62, 3.66]
    side_z = [-2.56, -1.28, 0, 1.28, 2.56]
    for name, pos, yaw, at_, door_bay in (("front", front_x, 0, [0, 0, hz - .14], 5), ("side", side_z, 90, [hx - .14, 0, 0], None)):
        fr = [box(f"mullion{i}", [x, (y0 + yw)/2, 0], [.10, yw - y0, .14], FR) for i, x in enumerate(pos)]
        w = pos[-1] - pos[0]; mid = (pos[-1] + pos[0])/2
        fr += [box("head", [mid, yw - .05, 0], [w, .14, .15], FR), box("transom", [mid, 2.35, 0], [w, .09, .12], FR)]
        gl = [box("transom_glass", [mid, 2.62, -.03], [w, .52, .05], GL), box("glint", [mid - w*.3, 2.62, 0], [.10, .50, .012], GL2, rotate=[0, 0, -35])]
        for i, (a, b) in enumerate(zip(pos, pos[1:])):
            if i == door_bay: continue
            fr.append(box(f"kick{i}", [(a + b)/2, y0 + .12, 0], [b - a, .24, .11], FR))
            if v == 3:
                gl += [box(f"pane{i}", [(a + b)/2, 1.40, -.03], [b - a, 1.95, .05], GL), box(f"g{i}", [(a + b)/2 - .2, 1.55, 0], [.10, 1.1, .012], GL2, rotate=[0, 0, -30])]
        # "front" is in world frame already; the side is turned
        steel.append(grp(f"curtain_{name}", fr, at=at_, rotate=[0, yaw, 0])); glass.append(grp(f"glazing_{name}", gl, at=at_, rotate=[0, yaw, 0]))
    zd = hz - .08; a, b = front_x[5], front_x[6]; xm = (a + b)/2
    door += [grp("leaf", [box("o", [0, 0, 0], [b - a - .08, 2.06, .07], WD2), box("i", [0, .08, 0], [b - a - .32, 1.70, .3], WD2, mode="sub")], at=[xm, y0 + 1.05, zd]),
             box("push_rail", [xm, 1.30, zd], [b - a - .2, .09, .09], WD2), box("handle", [a + .30, 1.45, zd + .07], [.07, .42, .07], "#d8dadd", round=.7)]
    # ---- inside: serving counter, menu picture, tables and chairs
    wood += [box("counter", [-.4, y0 + .50, -1.75], [5.6, 1.0, .65], WD, round=.03), box("counter_top", [-.4, y0 + 1.04, -1.70], [5.8, .10, .80], CR, round=.2),
             box("counter_panel", [-.4, y0 + .48, -1.43], [.04, .8, .1], WD2, mode="sub", repeat=lin(8, 1, 1, .68, 0, 0)),
             box("shelf", [-.4, 2.62, -2.48], [5.4, .09, .40], WD2)]
    steel += [box("guard", [-.4, y0 + 1.45, -1.42], [5.4, .07, .07], "#c9ccd0", round=.7), box("guard_post", [-.4, y0 + 1.27, -1.42], [.07, .40, .07], "#c9ccd0", repeat=lin(5, 1, 1, 1.33, 0, 0)),
              box("rail_tray", [-.4, y0 + .86, -1.30], [5.6, .07, .22], "#c9ccd0", round=.4)]
    for i, (x, c) in enumerate(zip((-2.7, -1.8, -.9, 0, .9, 1.8), ("#d9912f", "#6fae4a", "#c9473a", "#e6c35a", "#d9912f", "#6fae4a"))):
        steel.append(box(f"pan{i}", [x, y0 + 1.14, -1.72], [.72, .12, .55], "#c9ccd0", round=.2))
        food += [ball(f"dish{i}", [x, y0 + 1.19, -1.72], [.58, .22, .42], c), ball(f"dish_b{i}", [x + .12, y0 + 1.25, -1.68], [.24, .16, .22], c)]
    food += [ball("loaf", [x, 2.74, -2.48], [.40, .22, .26], "#c98d48", repeat=lin(4, 1, 1, 1.2, 0, 0)) for x in (-.4,)]
    tables = [(-2.6, .5), (-.7, 1.0), (1.2, .1), (2.8, -.6)]
    for i, (x, z) in enumerate(tables):
        wood.append(grp(f"table{i}", [cyl("top", [0, .80, 0], .52, .09, CR, round=.15),
                                      grp("chairs", [box("seat", [0, .48, .78], [.44, .09, .42], WD, round=.3), box("back", [0, .80, .98], [.44, .52, .08], WD, round=.3),
                                                     box("legs", [.16, .23, .80], [.07, .44, .34], WD2, mirror="x")], mirror="z")], at=[x, y0, z]))
        steel.append(grp(f"table_leg{i}", [cyl("p", [0, .41, 0], .06, .76, FR), cyl("f", [0, .04, 0], .30, .07, FR, round=.3)], at=[x, y0, z]))
    # ---- sign on the fascia: tray with a bowl, a cup and a fork
    zs = hz + .10
    sign += [box("board", [-.6, 3.54, zs], [2.7, .80, .08], "#2f7d74", round=.1),
             box("tray", [-.6, 3.30, zs + .07], [2.0, .11, .08], "#f2ead2", round=.4),
             grp("bowl", [cyl("o", [-1.15, 3.62, zs + .06], .30, .07, "#f2ead2", axis="z"), box("half", [-1.15, 3.42, zs + .06], [.7, .40, .2], "#f2ead2", mode="intersect")]),
             ball("soup", [-1.15, 3.63, zs + .05], [.46, .16, .06], "#e9962f"),
             ext("cup", [(-.55, 3.37), (-.25, 3.37), (-.19, 3.84), (-.61, 3.84)], zs + .03, zs + .09, "#d8493c", axis="z"),
             box("straw", [-.31, 3.86, zs + .05], [.06, .20, .04], "#f2ead2", rotate=[0, 0, -24]),
             box("fork_stem", [.22, 3.52, zs + .06], [.09, .36, .06], "#e6e8ea", round=.5), box("fork_head", [.22, 3.73, zs + .06], [.26, .10, .06], "#e6e8ea", round=.3),
             box("tine", [.22, 3.83, zs + .06], [.055, .18, .06], "#e6e8ea", round=.5, repeat=lin(3, 1, 1, .10, 0, 0))]
    mats = {"Brick": "brick", "Clear_glass": "clear_glass", "Lumber": "lumber", "Steel": "steel", "Food": "food", "Plastic_sign": "plastic", "Wood_door": "wood"}
    layers = [L("Brick", brick, .85), L("Clear_glass", glass, .05), L("Lumber", wood, .6), L("Steel", steel, .4, .6), L("Food", food, .7), L("Plastic_sign", sign, .4), L("Wood_door", door, .5)]
    finish(D, f"c0{v}", "Cafeteria: flat-roofed glazed corner hall on its floor slab, deep cream fascia and grey canopy, sliding glass door" + (", open window wall showing the serving counter, tables and chairs." if v == 2 else ", glazed window wall."),
           mats, layers, hollow=("Brick", "Steel", "Lumber", "Clear_glass"), parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": [xm, y0 + 1.05, zd], "axis": [1, 0, 0]}})


# ================================================================= subway station
def subway_station(v):
    D = B + "subway_station"
    ST, ST2, RF, RF2, TL, TL2, CO, CO2, GL, GL2, DK = "#6e8d9b", "#4d6977", "#9aa3a9", "#737d84", "#d5d2c8", "#aaa79d", "#bdbab1", "#8f8c84", "#9fc0c8", "#d6e7ea", "#17191d"
    X, Z = 2.0, 3.0
    y0 = .60
    conc, steel, glass, sign = [], [], [], []
    conc += [box("plinth", [0, y0/2, .20], [2*X + .7, y0, 2*Z + .5], CO, round=.03),
             box("well", [0, y0, .95], [2.7, 1.04, 4.9], DK, mode="sub"),
             grp("paving", [box("j", [0, y0, 0], [.022, .1, 8], CO2, repeat=lin(2, 1, 1, 3.4, 0, 0)), box("k", [0, y0, 0], [6, .1, .022], CO2, repeat=lin(1, 1, 10, 0, 0, .75))], mode="seam", blend=.018)]
    n = 7
    for i in range(n):        # stairs going down, from the front toward the dark
        top = y0 - (i + 1)*.072
        conc.append(box(f"step{i}", [0, top/2, 3.20 - i*.42], [2.7, top, .42], TL if i % 2 == 0 else "#c6c3b9"))
        conc.append(box(f"nose{i}", [0, top - .008, 3.38 - i*.42], [2.6, .03, .07], "#e3c34a"))
    conc += [box("tunnel_wall", [0, .95, -1.75], [2.7, 1.9, .24], CO2), box("tunnel", [0, .55, -1.6], [2.0, 1.5, .16], DK, mode="sub")]
    # ---- low tiled walls on three sides
    walls = [box("side", [X - .15, y0 + .45, -.05], [.30, .90, 5.3], TL, mirror="x"), box("back", [0, y0 + .45, -Z + .5], [2*X - .3, .90, .30], TL)]
    conc += [grp("walls", walls + [grp("tile_v", [box("v", [0, y0 + .45, 0], [6, .9, .018], TL2, repeat=lin(1, 1, 9, 0, 0, .6)), box("w", [0, y0 + .45, -Z + .5], [.018, .9, 1], TL2, repeat=lin(5, 1, 1, .66, 0, 0))], mode="seam", blend=.014),
                                   box("tile_h", [0, y0 + .45, 0], [8, .018, 8], TL2, mode="seam", blend=.014)]),
             box("coping", [X - .15, y0 + .94, -.05], [.40, .09, 5.38], CO, mirror="x", round=.2), box("coping_b", [0, y0 + .94, -Z + .5], [2*X - .2, .09, .40], CO, round=.2)]
    steel += [tube("stair_rail", [(1.26, 1.45, 3.05), (1.26, .98, .3), (1.26, .98, -1.4)], .055, DK, mirror="x"),
              box("rail_fix", [1.50, 1.04, .80], [.46, .09, .09], DK, mirror="x"), box("rail_fix_b", [1.50, .98, -.80], [.46, .09, .09], DK, mirror="x")]
    # ---- frame: posts, head beams, glazing
    hy = 3.05
    zs = [2.45, 1.20, -.05, -1.30, -2.50]
    xs = [-X + .15, -.62, .62, X - .15]
    steel += [grp("posts", [box(f"p{i}", [X - .15, (y0 + .9 + hy)/2, z], [.14, hy - y0 - .9, .14], ST) for i, z in enumerate(zs)], mirror="x"),
              grp("end_posts", [box(f"pz{i}", [x, (y0 + .9 + hy)/2, -Z + .5], [.14, hy - y0 - .9, .14], ST) for i, x in enumerate(xs[1:-1])]),
              grp("front_post", [box("p", [X - .15, y0 + .5, 2.55], [.24, 1.0, .24], ST2)], mirror="x"),
              box("transom", [X - .15, 2.55, -.02], [.09, .08, 5.1], ST, mirror="x"), box("transom_b", [0, 2.55, -Z + .5], [2*X - .3, .08, .09], ST),
              box("beam", [X - .15, hy, -.02], [.18, .20, 5.2], ST2, mirror="x"), box("beam_b", [0, hy, -Z + .5], [2*X - .2, .20, .18], ST2), box("beam_f", [0, hy, 2.50], [2*X - .2, .24, .18], ST2)]
    gh = hy - (y0 + .95)
    glass += [box("side_pane", [X - .15, y0 + .95 + gh/2, -.02], [.05, gh, 4.95], GL, mirror="x"), box("back_pane", [0, y0 + .95 + gh/2, -Z + .5], [2*X - .3, gh, .05], GL),
              grp("glints", [box("g", [X - .118, 2.0, z], [.012, .85, .09], GL2, rotate=[32, 0, 0]) for z in (1.85, -.65)], mirror="x"),
              box("glint_b", [-1.15, 2.0, -Z + .535], [.09, .85, .012], GL2, rotate=[0, 0, -32])]
    # ---- roof
    if v == 2:
        roof = [box("slab", [0, hy + .20, 0], [2*X + .50, .20, 2*Z + .25], RF, round=.12), box("fascia", [0, hy + .12, 0], [2*X + .56, .12, 2*Z + .31], ST2, round=.05),
                box("top", [0, hy + .33, 0], [2*X + .15, .10, 2*Z - .1], RF, round=.5),
                box("ribs", [0, hy + .385, 0], [2*X + .1, .05, .09], RF2, round=.4, repeat=lin(1, 1, 7, 0, 0, .86)),
                box("spine", [0, hy + .40, 0], [.10, .05, 2*Z - .2], RF2, round=.4, repeat=lin(3, 1, 1, 1.35, 0, 0))]
    else:
        arc = lambda nm, r, t, z, d, c: grp(nm, [cyl("o", [0, hy - 2.9, z], r, d, c, axis="z"), cyl("i", [0, hy - 2.9, z], r - t, d + 1, c, axis="z", mode="sub"),
                                                box("clip", [0, hy + 1.5, z], [2*X + .5, 2.9, d + .5], c, mode="intersect")])
        roof = [arc("barrel", 3.55, .14, 0, 2*Z + .3, RF)] + [arc(f"rib{i}", 3.60, .12, z, .12, ST2) for i, z in enumerate((-3.1, -1.55, 0, 1.55, 3.1))]
        roof += [arc(f"gable", 3.45, .65, -Z + .5, .10, ST), box("eave", [X + .12, hy + .10, 0], [.20, .14, 2*Z + .35], ST2, mirror="x")]
    steel += roof
    # ---- sign: a train picture on the front beam (no letters)
    zb = 2.62
    sign += [box("board", [0, hy - .02, zb], [2.3, .42, .09], "#f2c232", round=.15), box("edge", [0, hy - .25, zb], [2.3, .06, .11], ST2)]
    sign += [box("car", [x, hy - .02, zb + .06], [.56, .26, .05], "#1f4f9c", round=.3) for x in (-.33, .33)]
    sign += [box("win", [0, hy + .01, zb + .09], [.11, .10, .03], "#eef4f6", round=.2, repeat=lin(6, 1, 1, .20, 0, 0)),
             cyl("wheel", [0, hy - .16, zb + .07], .05, .05, DK, axis="z", repeat=lin(4, 1, 1, .33, 0, 0)),
             grp("roundel", [cyl("ring", [0, 0, 0], .19, .06, "#c8392f", axis="z"), box("bar", [0, 0, .04], [.26, .07, .03], "#ffffff")], at=[-.90, hy - .02, zb + .05]),
             grp("roundel_r", [cyl("ring", [0, 0, 0], .19, .06, "#c8392f", axis="z"), box("bar", [0, 0, .04], [.26, .07, .03], "#ffffff")], at=[.90, hy - .02, zb + .05])]
    mats = {"Concrete": "concrete", "Steel": "steel", "Plastic_sign": "plastic", "Clear_glass": "clear_glass"}
    finish(D, f"c0{v}", "Subway entrance: stairs sinking between low tiled walls to a dark doorway, glazed steel shelter with a " + ("flat ribbed" if v == 2 else "barrel") + " roof, and a train picture on the front beam.",
           mats, [L("Concrete", conc, .9), L("Steel", steel, .4, .6), L("Clear_glass", glass, .05), L("Plastic_sign", sign, .4)], hollow=("Concrete", "Steel", "Clear_glass"))


# ================================================================= fishbowl
def fishbowl(v):
    D = E + "decor/fishbowl"
    GL, GL2, G1, G2, G3, OR, OR2, LF, LF2 = "#b4d8e0", "#eef9fb", "#d8b98a", "#a98c66", "#8d918c", "#f4811f", "#ffab3d", "#4f9a3c", "#78b84a"
    R, cy = .162, .150
    prof = lambda d: [(r + d if r else 0, y) for r, y in [(0, -.150), (.085, -.149), (.128, -.118), (.154, -.066), (.162, -.005), (.152, .052), (.126, .098), (.096, .122), (.092, .134), (.103, .150)]]
    glass = [lathe("outer", [0, cy, 0], prof(0), GL),
             lathe("inner", [0, cy, 0], [(0, -.138), (.082, -.137), (.119, -.108), (.143, -.062), (.150, -.005), (.141, .048), (.115, .093), (.084, .120), (.081, .134), (.091, .162)], "#8fbcc8", mode="sub")]
    if v == 2:
        glass += [S("cylinder", "window", [0, .148, .16], [.230, .25, .190], GL2, axis="z", mode="sub", blend=.004)]
    else:
        glass += [box("window", [0, .42, .22], [.5, .5, .44], GL2, mode="sub", rotate=[10, 0, 0])]
    glass += [grp("lip", [cyl("o", [0, .295, 0], .109, .016, GL2, round=.8), cyl("i", [0, .295, 0], .088, .1, GL2, mode="sub")]),
              grp("glint", [box("g", [.0, 0, 0], [.012, .10, .012], GL2, round=1)], at=[-.150, .165, .045], rotate=[0, 0, -14])]
    sand = [lathe("bed", [0, .040, 0], [[0, -.028], [.088, -.027], [.122, -.002], [.132, .018], [.08, .028], [0, .030]], G2)]
    cols = [G1, "#e8d6b0", G2, "#c9a06a"]
    for i, (rr, nn, y) in enumerate([(.122, 26, .060), (.103, 21, .066), (.082, 17, .070), (.060, 12, .072), (.037, 8, .073), (.014, 3, .073)]):
        sand.append(grp(f"pebbles{i}", [ball("p", [0, 0, 0], [.024, .017, .020], cols[i % 4], rotate=[0, 25, 10])], at=[0, y, 0], repeat=rad(nn, rr)))
        sand.append(grp(f"pebbles_b{i}", [ball("p", [0, 0, 0], [.018, .014, .016], cols[(i + 2) % 4])], at=[0, y + .002, 0], rotate=[0, 180/nn + 5, 0], repeat=rad(max(3, nn - 5), rr - .009)))
    sand += [ball("rock", [-.005, .088, .050], [.068, .048, .052], G3, rotate=[0, 20, 8]), ball("rock_b", [.026, .078, .062], [.038, .028, .032], "#a5a9a3")]
    leaf = []
    for j, (bx, bz, hgt, c) in enumerate([(-.066, -.01, .145, LF), (-.040, -.045, .125, LF2), (-.085, .030, .095, LF2)]):
        leaf.append(rod(f"stem{j}", (bx, .065, bz), (bx + .008, .065 + hgt, bz), .0045, c))
        for k in range(int(hgt/.022)):
            y = .088 + k*.022; s = 1 if k % 2 else -1; ln = .050 - k*.003
            leaf.append(ball(f"leaf{j}_{k}", [bx + s*ln*.30, y + .010, bz + .004*s], [ln, .019, .014], c, rotate=[0, 25*s, 38*s]))
        leaf.append(ball(f"tip{j}", [bx + .008, .072 + hgt, bz], [.015, .032, .009], c))
    leaf.append(rod("frond_stem", (-.055, .140, -.02), (-.022, .158, .010), .0045, LF)); leaf.append(ball("frond", [-.014, .162, .018], [.046, .018, .012], LF2, rotate=[0, -30, 20]))
    def fan(n, pts, t, c): return ext(n, pts, -t, t, c, axis="z", soft=.003)
    fish = [grp("goldfish", [ball("body", [0, 0, 0], [.088, .056, .044], OR), ball("head", [.022, -.002, 0], [.052, .046, .040], OR, blend=.006),
                             ball("belly", [.006, -.012, 0], [.060, .030, .038], OR2, blend=.006),
                             fan("tail_up", [(-.035, -.003), (-.080, .036), (-.074, .040), (-.064, .003)], .0065, OR2), fan("tail_dn", [(-.035, .003), (-.078, -.033), (-.064, -.002)], .0065, OR2),
                             fan("dorsal", [(.014, .022), (-.022, .050), (-.028, .020)], .004, OR2),
                             grp("fins", [ball("f", [.004, -.022, .022], [.030, .014, .008], OR2, rotate=[20, 0, -35])], mirror="z"),
                             grp("eyes", [ball("white", [.034, .007, .0165], [.017, .017, .010], "#ffffff"), ball("pupil", [.036, .007, .0215], [.009, .009, .006], "#1b1b1f")], mirror="z")],
                at=[.050, .165, .025], rotate=[0, -14, 6], size=[1, 1, 1])]
    finish(D, f"c0{v}", "Fishbowl: round hollow glass bowl with a rolled lip, open to view at the front, a bed of pebbles, a stone, leafy weed and a goldfish.",
           {"Clear_glass": "clear_glass", "Sand": "sand", "Fish": "fish", "Leaf": "leaf"}, [L("Clear_glass", glass, .05), L("Sand", sand, .9), L("Fish", fish, .35), L("Leaf", leaf, .7)], hollow=("Clear_glass", "Sand"),
           sockets={"water": {"for": "water", "at": [0.0, 0.252, 0.0], "size": 0.245}})


# ================================================================= desk globe
def desk_globe(v):
    D = E + "decor/desk_globe"
    SEA, LN, BRS, BRS2, BRS3 = "#8cc7de", "#6aa9c4", "#b98d3c", "#8e6a28", "#d8b466"
    R, cy, tilt = .150, .275, 23.5
    land = {  # lat, lon, colour, convex outlines on the tangent plane (metres)
        "africa": (2, 18, "#e2b25c", [[(-.048, .040), (-.020, .058), (.026, .052), (.040, .022), (.012, -.006), (-.028, -.002), (-.052, .018)], [(-.016, .004), (.026, .008), (.022, -.040), (.004, -.068), (-.010, -.040)], [(.026, .030), (.060, .016), (.030, -.004)]]),
        "europe": (50, 16, "#a9c470", [[(-.040, -.012), (-.018, .022), (.030, .030), (.046, .004), (.008, -.012)], [(-.036, -.022), (-.012, -.008), (-.038, -.004)], [(.000, .020), (.006, .048), (.028, .044), (.022, .022)]]),
        "asia": (46, 82, "#d9c36a", [[(-.064, .030), (-.020, .058), (.060, .040), (.070, .000), (.030, -.030), (-.050, -.014)], [(-.020, -.010), (.010, -.014), (-.004, -.060)], [(.028, -.020), (.052, -.016), (.050, -.054)], [(-.066, -.006), (-.040, -.010), (-.052, -.048)]]),
        "namerica": (48, -100, "#c9b468", [[(-.062, .034), (-.020, .052), (.040, .040), (.050, .006), (.010, -.016), (-.030, -.006)], [(-.030, .000), (.012, -.008), (.004, -.052), (-.012, -.040)], [(.040, .044), (.064, .066), (.026, .070)]]),
        "samerica": (-16, -60, "#9fbe66", [[(-.034, .048), (.004, .056), (.046, .018), (.024, -.022), (-.024, .006)], [(-.024, .006), (.024, -.022), (-.004, -.072), (-.016, -.060)]]),
        "australia": (-25, 134, "#dd9a55", [[(-.036, .008), (-.016, .022), (.006, .018), (.020, .026), (.038, -.006), (.024, -.028), (-.028, -.022)]]),
        "antarctica": (-86, 0, "#eef3f5", [[(-.05, -.02), (-.02, -.05), (.04, -.04), (.05, .02), (.01, .05), (-.04, .03)]]),
        "greenland": (74, -40, "#e8eef0", [[(-.022, .022), (.022, .026), (.004, -.030)]]),
    }
    sea = [ball("sea", [0, 0, 0], 2*R, SEA)]
    if v == 2:
        sea += [box(f"meridian{i}", [0, 0, 0], [.004, .5, .5], LN, mode="seam", blend=.003, rotate=[0, i*30, 0]) for i in range(6)]
        sea += [box("parallel", [0, 0, 0], [.5, .004, .5], LN, mode="seam", blend=.003, repeat=lin(1, 5, 1, 0, .058, 0))]
    lands = []
    for name, (lat, lon, c, polys) in land.items():
        if v == 3: c = "#5fa04c" if c[1] != "e" else c
        g = 1.18
        lands.append(grp(name, [ball("skin", [0, 0, 0], 2*(R + .0030), c),
                                grp("outline", [ext(f"o{i}", [(x*g, y*g) for x, y in p], R*.55, R*1.2, c, axis="z", soft=.004) for i, p in enumerate(polys)], mode="intersect")],
                         rotate=[-lat, lon - 25, 0]))
    globe = grp("globe", sea + lands, at=[0, cy, 0], rotate=[0, 0, -tilt])
    sx, sc = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
    pole = lambda d: (sx*d, cy + sc*d, 0)
    arc = grp("arc", [cyl("o", [0, 0, 0], R + .034, .018, BRS, axis="z", round=.3), cyl("i", [0, 0, 0], R + .014, .1, BRS, axis="z", mode="sub"),
                      box("half", [.25, 0, 0], [.5, 2*(R + .03), .2], BRS, mode="intersect")], at=[0, cy, 0], rotate=[0, 0, -tilt])
    brass = [arc, rod("pin_n", pole(R - .01), pole(R + .046), .008, BRS2), ball("knob_n", pole(R + .052), .026, BRS3),
             rod("pin_s", pole(-R + .01), pole(-R - .040), .008, BRS2), ball("knob_s", pole(-R - .030), .024, BRS3)]
    # the arc meets the stem where it passes under the globe
    foot = pole(-R - .024)
    low = cy - R - .024
    if v == 2:
        brass += [lathe("base", [0, 0, 0], [[.105, .000], [.112, .006], [.110, .018], [.094, .024], [.072, .030], [.040, .042], [.022, .054], [.016, .068]], BRS),
                  cyl("base_ring", [0, .020, 0], .104, .007, BRS3, round=.5), cyl("stem", [0, (low + .06)/2, 0], .014, low - .05, BRS2),
                  ball("stem_bead", [0, .078, 0], [.042, .030, .042], BRS3), rod("elbow", (0, low - .012, 0), (foot[0], foot[1], 0), .014, BRS)]
    else:
        brass += [cyl("base", [0, .014, 0], .108, .028, "#7a4a2a", round=.15), cyl("base2", [0, .034, 0], .085, .016, BRS, round=.2),
                  lathe("stem", [0, 0, 0], [[.050, .038], [.022, .055], [.016, .070], [.024, .085], [.013, low - .01], [.018, low + .006]], BRS),
                  rod("elbow", (0, low - .008, 0), (foot[0], foot[1], 0), .014, BRS)]
    finish(D, f"c0{v}", "Desk globe: sea-blue ball with raised continents, tilted on its axis in a brass half meridian with knobs, on a turned " + ("brass" if v == 2 else "wood and brass") + " foot.",
           {"Plastic": "plastic", "Brass": "brass"}, [L("Plastic", [globe], .4), L("Brass", brass, .3, .9)], hollow=("Plastic", "Brass"))


# ================================================================= folder
def folder(v):
    D = E + "household/folder"
    M, M2, M3, P, P2 = "#e8cd94", "#d3b377", "#f0dcae", "#f6f4ee", "#d3d0c6"
    if v == 3: M, M2, M3 = "#efc94c", "#c9a22f", "#f7da74"
    W = .310
    def leaf(n, pts, z0, z1, c): return ext(n, pts, z0, z1, c, axis="z", soft=.0025)
    a = 6 if v == 2 else 13
    back = grp("back", [leaf("sheet", [(-W/2, 0), (W/2, 0), (W/2 + .004, .226), (-W/2 - .004, .226)], -.004, .004, M),
                        leaf("tab", [(-.130, .220), (-.020, .220), (-.034, .246), (-.118, .246)], -.004, .004, M),
                        box("score", [0, .016, 0], [W, .0025, .02], M2, mode="seam", blend=.002)], at=[0, .006, -.022], rotate=[-a*.4, 0, 0])
    front = grp("front", [leaf("low", [(-W/2, 0), (W/2, 0), (W/2 + .006, .186), (-W/2 - .006, .186)], -.004, .004, M3),
                          leaf("high", [(-W/2 - .006, .175), (.050, .175), (.026, .209), (-W/2 - .006, .209)], -.004, .004, M3),
                          box("score", [0, .016, 0], [W, .0025, .02], M2, mode="seam", blend=.002),
                          box("crease", [0, .032, 0], [W, .0025, .02], M2, mode="seam", blend=.002)], at=[0, .006, .022], rotate=[a, 0, 0])
    spine = [box("spine", [0, .0065, 0], [W, .013, .052], M2, round=.6)]
    card = [back, front] + spine
    paper = []
    n = 6
    for i in range(n):
        f = i/(n - 1)
        z = -.016 + f*.032
        dx = [0, .004, -.003, .005, -.002, .002][i]; h = [.224, .216, .221, .210, .217, .207][i]
        paper.append(grp(f"sheet{i}", [box("s", [dx, h/2, 0], [W - .024, h, .0068], P if i % 2 == 0 else "#e9e6dc", round=.05)], at=[0, .010, z], rotate=[(f - .5)*a*.9, 0, [0, .5, -.4, .7, -.3, .2][i]]))
    if v == 3:
        card += [box("label", [-.05, .006 + .10*math.cos(math.radians(a)), .022 + .10*math.sin(math.radians(a)) + .004], [.11, .048, .006], "#f8f6f0", rotate=[a, 0, 0]),
                 box("stripe", [-.05, .006 + .115*math.cos(math.radians(a)), .022 + .115*math.sin(math.radians(a)) + .006], [.11, .011, .006], "#d65245", rotate=[a, 0, 0])]
    finish(D, f"c0{v}", "Folder: card file folder with a raised tab, a stepped front flap a little open, and a stack of white sheets showing above it.",
           {"Cardboard": "cardboard", "Paper": "paper"}, [L("Cardboard", card, .85), L("Paper", paper, .8)], hollow=("Cardboard",))


FNS = {f.__name__: f for f in (bobsled, elevator, escalator, billboard, scoreboard, cafeteria, subway_station, fishbowl, desk_globe, folder)}
if __name__ == "__main__":
    for a in sys.argv[1:]:
        name, _, vs = a.partition(":")
        for v in (vs.split(",") if vs else ((4, 5) if name == "bobsled" else (2, 3))):
            FNS[name](int(v))
