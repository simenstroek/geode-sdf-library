"""Buildings and park things. python tools/designs/ev_27.py [id ...] [cNN]. Also writes each type.json. Fronts face +Z."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from animal_kit import *
from ev_11 import thing, part, rod
from sdfkit import S
from ev_20 import pol, fl, lat, mktype

WHITE, DARK = "#f6f1e4", "#33363d"
def seg(n, p0, p1, t, d, c, z=0, ext=0, **k):
    """Beam in the x-y plane from p0 to p1: thickness t, depth d."""
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]
    return box(n, [(p0[0]+p1[0])/2, (p0[1]+p1[1])/2, z], [math.hypot(dx, dy)+ext, t, d], c, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], **k)
def above(n, p0, p1, c, d):
    """Cutter: everything outward (up and right) of the line p0 (lower right) to p1 (upper, further left)."""
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]; l = math.hypot(dx, dy); nx, ny = dy/l, -dx/l; S_ = 30
    return box(n, [(p0[0]+p1[0])/2+nx*S_/2, (p0[1]+p1[1])/2+ny*S_/2, 0], [S_, S_, d], c, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], mode="sub")
def tube(n, y0, y1, ro, ri, c, at=(0, 0), **k):
    return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, **k), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.2, c, mode="sub")], at=[at[0], 0, at[1]])

def barn():
    red, roofc, W, D = "#c8322b", "#5b5662", 8.0, 9.0
    P = [(4.0, 3.8), (2.9, 6.1), (0, 7.3)]
    mir = lambda n, kids, **k: grp(n, kids, mirror="x", **k)
    half = [box("block", [2.0, 3.65, 0], [4.0, 7.3, D], red), above("low", P[0], P[1], red, D+1), above("high", P[1], P[2], red, D+1)]
    walls = [grp("gable", [mir("half", [grp("h", half)])]), box("doorway", [0, 1.6, D/2], [2.9, 3.2, .5], "#3a2018", mode="sub"),
             box("loft_hole", [0, 4.9, D/2], [1.4, 1.3, .4], "#3a2018", mode="sub")]
    roof = [mir("slopes", [seg("low", (4.35, 3.45), (2.86, 6.22), .30, D+.8, roofc, ext=.1), seg("high", (2.98, 6.20), (-.05, 7.44), .30, D+.8, roofc, ext=.1)]),
            box("ridge", [0, 7.55, 0], [.4, .25, D+.9], "#46424c")]
    z = D/2+.02
    trim = [mir("barge", [seg("l", (4.33, 3.40), (2.86, 6.15), .22, .2, WHITE, z=D/2+.36, ext=.1), seg("h", (2.95, 6.13), (0, 7.34), .22, .2, WHITE, z=D/2+.36, ext=.15)]),
            grp("corners", [box("p", [W/2, 1.95, D/2], [.26, 3.9, .26], WHITE, mirror="xz")]),
            mir("jamb", [box("j", [1.55, 1.7, z], [.2, 3.4, .16], WHITE)]), box("head", [0, 3.4, z], [3.3, .2, .16], WHITE), box("band", [0, 3.95, z], [W+.1, .18, .12], WHITE),
            grp("loft", [box("o", [0, 4.9, z], [1.7, 1.6, .16], WHITE), box("i", [0, 4.9, z], [1.3, 1.2, 1], WHITE, mode="sub")]),
            seg("loft_x", (-.66, 4.32), (.66, 5.48), .12, .1, WHITE, z=D/2-.05), seg("loft_y", (-.66, 5.48), (.66, 4.32), .12, .1, WHITE, z=D/2-.05)]
    for s, x in (("l", -W/2), ("r", W/2)):
        for i, zz in enumerate((-2.4, 2.4)):
            trim.append(grp(f"win_{s}{i}", [box("o", [0, 0, 0], [.18, 1.2, 1.2], WHITE), box("pane", [0, 0, 0], [.22, .9, .9], "#2c4d6e"), box("v", [0, 0, 0], [.26, 1.0, .12], WHITE), box("h", [0, 0, 0], [.26, .12, 1.0], WHITE)], at=[x, 2.2, zz]))
    def leaf_(sx):
        x = sx*.72
        return [box("panel", [x, 1.6, D/2-.08], [1.44, 3.2, .16], "#a92822"),
                *[box(f"r{i}", [x, y, D/2+.02], [1.44, .18, .08], WHITE) for i, y in enumerate((.12, 1.6, 3.08))],
                *[box(f"s{i}", [x+dx, 1.6, D/2+.02], [.16, 3.1, .08], WHITE) for i, dx in enumerate((-.63, .63))],
                *[seg(f"x{i}{j}", (x-.6, y0 if j == 0 else y1), (x+.6, y1 if j == 0 else y0), .14, .07, WHITE, z=D/2+.015) for i, (y0, y1) in enumerate(((.15, 1.57), (1.65, 3.05))) for j in (0, 1)],
                ball("knob", [x-sx*.45, 1.6, D/2+.1], .2, DARK)]
    return thing("barn", ["farm barn", "farmhouse", "stable"], "Red barn with a curved-back gambrel roof, white trim, cross-braced double doors and a hay loft window.",
                 [("Lumber", "lumber", walls), ("Roof_tile_roof", "roof_tile", roof), ("Lumber_trim", "lumber", trim), ("Lumber_door_left", "lumber", leaf_(-1)), ("Lumber_door_right", "lumber", leaf_(1))],
                 parts={"door_left": part(["Lumber_door_left"], "hinge", [-1.44, 0, D/2], [0, 1, 0]), "door_right": part(["Lumber_door_right"], "hinge", [1.44, 0, D/2], [0, 1, 0])}, hollow=("Lumber",), setting=("farm",))

def windmill():
    brick, stone, cap, sail = "#c8704a", "#9a948a", "#4a3a34", "#f6eedb"
    H, hz = 8.6, 2.75
    r = lambda y: 2.6+(1.6-2.6)*y/8.0
    tower = [lat("tower", [(2.6, 0), (1.6, 8.0)], brick),
             box("doorhole", [0, 1.1, 2.6], [1.3, 2.2, 1.0], "#3a2018", mode="sub"),
             *[box(f"win{i}", pol(r(y), a, y), [.5, .9, .7], "#2c4d6e", rotate=[0, a, 0], mode="sub") for i, (y, a) in enumerate(((4.9, 270), (4.9, 0), (4.9, 180), (6.6, 90), (3.0, 90)))]]
    base = [cyl("foot", [0, .25, 0], 2.8, .5, stone), box("doorhole", [0, 1.1, 2.6], [1.3, 2.2, 1.2], "#3a2018", mode="sub"), box("step", [0, .12, 2.95], [1.8, .24, .8], stone)]
    door = [box("leaf", [0, 1.15, 2.22], [1.34, 2.14, .2], "#2f8f66", round=.05), ball("knob", [.4, 1.1, 2.36], .2, "#ffd23a")]
    wood = [tube("gallery", 3.55, 3.8, 2.75, r(3.7)-.1, WHITE), tube("rail", 4.5, 4.66, 2.75, 2.55, WHITE),
            *[cyl(f"post{i}", pol(2.65, i*30+15, 4.1), .09, .9, WHITE) for i in range(12)],
            cyl("collar", [0, 8.05, 0], 1.8, .3, WHITE),
            lat("cap", [(1.75, 8.15), (1.68, 8.8), (1.30, 9.55), (.70, 10.0), (0, 10.15)], cap),
            box("neck", [0, H, 1.6], [.8, .8, 1.3], cap), ball("finial", [0, 10.2, 0], .4, "#ffcf3a")]
    frame, canvas = [cyl("axle", [0, H, 2.3], .22, 1.2, DARK, axis="z"), cyl("hub", [0, H, hz+.1], .5, .5, "#7a4a2a", axis="z")], []
    for i in range(4):
        fr = [box("spar", [0, 2.55, 0], [.26, 5.1, .22], "#7a4a2a"), box("edge", [1.22, 3.05, 0], [.16, 4.0, .16], "#7a4a2a"),
              box("rung", [.62, 3.05, 0], [1.3, .15, .16], "#7a4a2a", repeat=lin(1, 5, 1, 0, .98, 0))]
        frame.append(grp(f"sail{i}", fr, at=[0, H, hz+.14], rotate=[0, 0, 45+90*i]))
        canvas.append(grp(f"cloth{i}", [box("c", [.65, 3.05, -.05], [1.1, 3.92, .08], sail)], at=[0, H, hz+.14], rotate=[0, 0, 45+90*i]))
    return thing("windmill", ["dutch windmill", "mill"], "Dutch windmill: tapered brick tower with a white gallery, domed cap and four turning lattice sails.",
                 [("Brick", "brick", tower), ("Stone", "stone", base), ("Lumber", "lumber", wood), ("Lumber_door", "lumber", door), ("Lumber_sails", "lumber", frame), ("Canvas_sails", "canvas", canvas)],
                 parts={"sails": part(["Lumber_sails", "Canvas_sails"], "spin", [0, H, hz], [0, 0, 1]), "door": part(["Lumber_door"], "hinge", [-.67, 0, 2.22], [0, 1, 0])}, hollow=("Brick",), setting=("farm",))

def skyscraper():
    conc, trim, glass = "#e8e4da", "#b9b4aa", "#3f86c4"
    tiers = ((6.0, .0, 8.0), (4.6, 8.0, 12.4), (3.2, 12.4, 15.0))
    c, g = [], []
    for k, (w, y0, y1) in enumerate(tiers):
        g.append(box(f"glass{k}", [0, (y0+y1)/2, 0], [w-.2, y1-y0, w-.2], glass))
        n = round((y1-y0)/1.3); st = (y1-y0)/n
        c.append(box(f"floor{k}", [0, (y0+y1)/2-st/2 if n > 1 else y0, 0], [w, .24, w], conc, repeat=lin(1, n, 1, 0, st, 0)))
        c.append(box(f"roof{k}", [0, y1+.05, 0], [w+.3, .4, w+.3], trim))
        m = (4, 3, 2)[k]; xs = [-w/2+.14+(w-.28)*i/m for i in range(m+1)]
        for i, x in enumerate(xs):
            wd = .42 if i in (0, m) else .26
            c.append(box(f"pz{k}_{i}", [x, (y0+y1)/2, w/2-.14], [wd, y1-y0, .34], conc, mirror="z"))
            if 0 < i < m: c.append(box(f"px{k}_{i}", [w/2-.14, (y0+y1)/2, x], [.34, y1-y0, wd], conc, mirror="x"))
    c += [box("base", [0, .15, 0], [6.4, .3, 6.4], "#8d8880"), box("lobby", [0, 1.2, 2.95], [2.6, 2.4, .3], trim),
          box("lobby_hole", [0, 1.1, 3.0], [2.2, 2.2, .6], "#2c4d6e", mode="sub"), box("canopy", [0, 2.5, 3.35], [3.2, .26, 1.0], "#e0a828"),
          box("crown", [0, 15.45, 0], [2.0, .8, 2.0], conc), box("crown2", [0, 16.0, 0], [1.1, .5, 1.1], trim), cyl("spire", [0, 16.9, 0], .17, 1.6, "#c8d0d8"), ball("tip", [0, 17.7, 0], .42, "#e0342c")]
    leaf_ = lambda x: [box("glass", [x, 1.2, 3.02], [1.06, 1.9, .12], "#6fc0e8"), box("bar", [x*.35, 1.2, 3.11], [.12, .8, .1], "#e8e8ee")]
    return thing("skyscraper", ["tower", "high rise", "office building", "tall building"], "Compact stepped skyscraper: blue glass bands between pale floors and piers, with a spire.",
                 [("Concrete", "concrete", c), ("Clear_glass_windows", "clear_glass", g), ("Clear_glass_door_left", "clear_glass", leaf_(-.54)), ("Clear_glass_door_right", "clear_glass", leaf_(.54))],
                 parts={"door_left": part(["Clear_glass_door_left"], "hinge", [-1.07, .3, 3.02], [0, 1, 0]), "door_right": part(["Clear_glass_door_right"], "hinge", [1.07, .3, 3.02], [0, 1, 0])}, hollow=("Concrete",), setting=("home",))

def igloo():
    snow, gr, R = "#eef6fd", "#8fb4d6", 1.7
    ys = (0, .42, .84, 1.22, 1.50)
    cuts = []
    for i, y in enumerate(ys[1:]):
        r = math.sqrt(R*R-y*y)
        cuts.append(grp(f"bed{i}", [cyl("o", [0, y, 0], r+.3, .045, gr), cyl("i", [0, y, 0], r-.05, .1, gr, mode="sub")], mode="sub"))
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        y = (y0+y1)/2; r = math.sqrt(R*R-y*y); m = max(5, round(2*math.pi*r/.85))
        cuts += [box(f"head{i}_{j}", pol(r+.05, j*360/m+i*23, y), [.2, y1-y0, .045], gr, rotate=[0, j*360/m+i*23, 0], mode="sub") for j in range(m)]
    dome = grp("dome", [ball("d", [0, 0, 0], 2*R, snow), fl(snow, 0, 8), *cuts])
    arch = lambda n, r, h, z0, z1, c, **k: grp(n, [cyl("a", [0, h, (z0+z1)/2], r, z1-z0, c, axis="z"), box("b", [0, h/2, (z0+z1)/2], [2*r, h, z1-z0], c)], **k)
    s = [dome, arch("tunnel", .72, .35, 1.0, 2.4, snow), arch("lip", .82, .35, 2.18, 2.42, "#dcebf8"),
         box("joint", [0, 1.0, 1.95], [.045, .3, .045], gr, mode="sub"),
         arch("way", .5, .35, .3, 2.8, "#2c4a68", mode="sub"), ball("room", [0, .1, 0], 2.7, "#2c4a68", mode="sub"), fl(snow, 0, 9)]
    return thing("igloo", ["snow house", "ice house"], "White igloo dome built of snow blocks with a rounded entrance tunnel.", [("Snow", "snow", s)], hollow=("Snow",), setting=("home",))

def lighthouse():
    white, red, stone = "#f7f4ea", "#d8342c", "#8d877e"
    r = lambda y: 2.2+(1.45-2.2)*(y-.8)/9.2
    tower = [lat("tower", [(r(.8), .8), (r(10), 10)], white)]
    bands = [lat(f"band{i}", [(r(a)+.06, a), (r(b)+.06, b)], red) for i, (a, b) in enumerate(((.9, 2.9), (4.7, 6.5), (8.2, 10.0)))]
    holes = [box("doorhole", [0, 1.9, 2.1], [1.2, 2.2, 1.0], "#3a2018", mode="sub"), *[box(f"win{i}", pol(r(y), a, y), [.5, .8, .55], "#2c4d6e", rotate=[0, a, 0], mode="sub") for i, (y, a) in enumerate(((3.7, 270), (5.6, 0), (7.4, 270), (7.4, 90), (3.7, 90)))]]
    conc = tower+bands+holes
    rock = [cyl("plinth", [0, .45, 0], 2.7, .9, stone), *[ball(f"rock{i}", pol(2.6, i*40+10, .25), [1.3, .9+.3*(i % 3), 1.1], ("#8d877e", "#77726b")[i % 2]) for i in range(9) if i*40+10 not in (250, 290)],
            box("steps", [0, .4, 2.6], [1.6, .8, .9], "#b9b0a4"), box("step", [0, .2, 3.1], [1.6, .4, .5], "#b9b0a4"), fl(stone, 0, 12)]
    door = [box("leaf", [0, 1.9, 1.78], [1.24, 2.14, .2], "#2f6e9a", round=.05), ball("knob", [.38, 1.85, 1.92], .2, "#ffd23a")]
    metal = [cyl("deck", [0, 10.15, 0], 2.0, .32, DARK), tube("rail", 10.95, 11.1, 1.95, 1.77, DARK),
             *[cyl(f"post{i}", pol(1.86, i*30, 10.7), .07, .8, DARK) for i in range(12)],
             cyl("sill", [0, 10.45, 0], 1.25, .35, red), *[cyl(f"mullion{i}", pol(1.12, i*45+22.5, 11.35), .08, 1.6, DARK) for i in range(8)],
             cyl("eave", [0, 12.2, 0], 1.45, .24, red), lat("dome", [(1.35, 12.25), (1.0, 12.9), (.45, 13.3), (0, 13.42)], red), ball("finial", [0, 13.55, 0], .42, "#ffcf3a")]
    lamp = [cyl("stand", [0, 10.85, 0], .3, .6, "#c8a028"), ball("bulb", [0, 11.4, 0], [1.7, 1.55, 1.7], "#ffe45a")]
    return thing("lighthouse", ["light house", "beacon"], "Lighthouse on rocks with red and white bands, a railed gallery, lantern room and red dome.",
                 [("Concrete", "concrete", conc), ("Stone", "stone", rock), ("Wood_door", "wood", door), ("Steel", "steel", metal), ("Lamp", "lamp", lamp)],
                 parts={"door": part(["Wood_door"], "hinge", [-.62, .85, 1.78], [0, 1, 0])}, hollow=("Concrete",), setting=("home",))

def playground_swing():
    red, H = "#e0362c", 2.4
    frame = [rod("top", [-1.75, H, 0], [1.75, H, 0], .075, "#f2b822")]
    frame += [grp("ends", [rod("lf", [1.62, H, 0], [1.75, .03, .85], .065, red), rod("lb", [1.62, H, 0], [1.75, .03, -.85], .065, red),
                           rod("brace", [1.70, .9, .54], [1.70, .9, -.54], .045, red), cyl("cap", [1.62, H, 0], .12, .22, red, axis="x"),
                           cyl("foot_f", [1.75, .035, .85], .13, .07, DARK), cyl("foot_b", [1.75, .035, -.85], .13, .07, DARK)], mirror="x")]
    layers, parts = [("Steel", "steel", frame)], {}
    for nm, x, c in (("left", -.72, "#2f8fe0"), ("right", .72, "#35b04a")):
        ch = [rod(f"chain{i}", [x+d, .6, 0], [x+d, H, 0], .036, "#aeb6bf") for i, d in enumerate((-.25, .25))]+[cyl(f"eye{i}", [x+d, H, 0], .1, .08, DARK, axis="x") for i, d in enumerate((-.25, .25))]
        seat = [box("seat", [x, .58, 0], [.66, .09, .30], c, round=.3)]
        layers += [(f"Steel_{nm}", "steel", ch), (f"Plastic_{nm}", "plastic", seat)]
        parts[f"swing_{nm}"] = part([f"Steel_{nm}", f"Plastic_{nm}"], "hinge", [x, H, 0], [1, 0, 0])
    return thing("playground_swing", ["swing", "swings", "swing set"], "Playground swing: red A frames, yellow top bar and two seats on chains.", layers, parts=parts, setting=("home",))

def merry_go_round():
    cols = ("#e0362c", "#ffcc22", "#2f8fe0", "#35b04a", "#ff8a12", "#9a4fd0"); R = 1.5
    base = [cyl("foot", [0, .06, 0], .6, .12, "#6a6e76"), cyl("axle", [0, .25, 0], .18, .4, "#6a6e76")]
    disc = [cyl("deck", [0, .42, 0], R, .14, "#aeb6bf")]
    for i, c in enumerate(cols):
        a = i*60
        disc.append(grp(f"wedge{i}", [box("a", [0, .50, R/2], [4, .06, R], c), box("k", [0, .50, 0], [4, .2, 4], c, mode="intersect"), 
                                       grp("l", [box("h", [2, .5, 0], [4, .3, 4], c)], rotate=[0, -60, 0], mode="intersect"),
                                       grp("r", [box("h", [-2, .5, 0], [4, .3, 4], c)], rotate=[0, 0, 0], mode="sub"),
                                       cyl("round", [0, .5, 0], R-.08, .3, c, mode="intersect")], rotate=[0, a, 0]))
    rail = [tube("rim", .38, .50, R+.06, R-.08, "#f2f2f2"), cyl("pole", [0, 1.05, 0], .09, 1.2, "#e0362c"), ball("knob", [0, 1.68, 0], .26, "#ffcc22"), cyl("hub", [0, .56, 0], .26, .16, "#f2f2f2")]
    for i, c in enumerate(cols):
        a = i*60+30
        rail.append(grp(f"handle{i}", [rod("in", [.45, .48, 0], [.45, 1.15, 0], .042, c), rod("out", [1.32, .48, 0], [1.32, 1.15, 0], .042, c), rod("bar", [.45, 1.15, 0], [1.32, 1.15, 0], .042, c),
                                        rod("to_pole", [0, 1.15, 0], [.45, 1.15, 0], .042, c)], rotate=[0, a, 0]))
    return thing("merry_go_round", ["carousel", "roundabout", "playground spinner"], "Small playground merry-go-round: a turning deck of coloured wedges with handrails.",
                 [("Cast_iron_base", "cast_iron", base), ("Steel_deck", "steel", disc), ("Steel_rails", "steel", rail)],
                 parts={"deck": part(["Steel_deck", "Steel_rails"], "spin", [0, .42, 0], [0, 1, 0])}, setting=("home",))

def park_bench():
    w, iron = "#b9752f", "#2f4a3c"
    wood = [box(f"seat{i}", [0, .46, z], [1.6, .05, .12], w, round=.2) for i, z in enumerate((-.14, 0, .14))]
    wood += [box(f"back{i}", [0, y, -.245-(y-.6)*.18], [1.6, .12, .045], w, rotate=[-10, 0, 0], round=.2) for i, y in enumerate((.60, .74, .88))]
    end = [rod("front", [.72, .04, .18], [.72, .66, .18], .032, iron), rod("rear", [.72, .04, -.30], [.72, .44, -.22], .032, iron), rod("upright", [.72, .42, -.22], [.72, .94, -.31], .032, iron),
           rod("under", [.72, .415, -.24], [.72, .415, .20], .03, iron), rod("arm", [.72, .66, -.26], [.72, .66, .21], .034, iron), ball("curl", [.72, .66, .215], .09, iron),
           box("pad_f", [.72, .025, .19], [.09, .05, .12], iron), box("pad_b", [.72, .025, -.30], [.09, .05, .12], iron)]
    metal = [grp("ends", end, mirror="x"), rod("stretcher", [-.72, .22, -.06], [.72, .22, -.06], .024, iron)]
    metal += [rod("lf", [.72, .22, .18], [.72, .22, -.27], .024, iron, mirror="x")]
    return thing("park_bench", ["bench", "seat"], "Park bench with wooden slat seat and back on dark green iron ends with armrests.",
                 [("Lumber", "lumber", wood), ("Cast_iron", "cast_iron", metal)], setting=("home",))

def traffic_light():
    pole, body = "#8a929c", "#2b2e36"
    st = [cyl("foot", [0, .09, 0], .28, .18, body), cyl("pole", [0, 1.35, 0], .09, 2.5, pole), box("case", [0, 3.15, 0], [.56, 1.38, .40], body, round=.15),
          box("cap", [0, 3.87, 0], [.64, .10, .46], "#f2b822"), box("floor", [0, 2.43, 0], [.64, .10, .46], "#f2b822")]
    lamps = []
    for i, (y, c) in enumerate(((3.58, "#ff2a1c"), (3.15, "#ffc414"), (2.72, "#20d050"))):
        st.append(grp(f"hood{i}", [cyl("o", [0, y, .27], .21, .20, body, axis="z"), cyl("i", [0, y, .27], .17, .4, body, axis="z", mode="sub"), box("low", [0, y-.2, .3], [.6, .36, .4], body, mode="sub")]))
        lamps.append(cyl(f"lens{i}", [0, y, .20], .165, .07, c, axis="z", round=.4))
    return thing("traffic_light", ["stoplight", "traffic lights", "signal"], "Traffic light on a pole with hooded red, yellow and green lamps.",
                 [("Steel", "steel", st), ("Lamp", "lamp", lamps)], setting=("home",))

def street_lamp():
    c = "#2f4a46"
    st = [lat("base", [(.30, 0), (.28, .10), (.17, .22), (.13, .55), (.10, .62)], c), cyl("pole", [0, 2.0, 0], .085, 2.9, c), cyl("collar", [0, 3.35, 0], .12, .14, c),
          grp("arm", [cyl("o", [.42, 3.42, 0], .49, .11, c, axis="z"), cyl("i", [.42, 3.42, 0], .35, .4, c, axis="z", mode="sub"), box("upper", [.42, 3.92, 0], [1.2, 1.0, .4], c, mode="intersect")]),
          cyl("stem", [.84, 3.38, 0], .065, .16, c), grp("hood", [lat("shade", [(.27, 3.12), (.23, 3.20), (.12, 3.32), (.07, 3.38)], c)], at=[.84, 0, 0])]
    bulb = [ball("bulb", [.84, 3.04, 0], [.40, .38, .40], "#ffe45a")]
    return thing("street_lamp", ["lamp post", "streetlight", "street light"], "Street lamp: dark green post with a curved arm and a glowing lamp under a shade.",
                 [("Cast_iron", "cast_iron", st), ("Lamp", "lamp", bulb)], setting=("home",))

def fire_hydrant():
    red, cap = "#e02c22", "#f2c022"
    st = [cyl("flange", [0, .045, 0], .23, .09, red, round=.1), cyl("barrel", [0, .33, 0], .165, .52, red), cyl("collar", [0, .565, 0], .21, .075, red, round=.2),
          lat("bonnet", [(.18, .59), (.165, .66), (.10, .73), (.03, .755)], red), S("polygon", "nut", [0, .775, 0], [.10, .07, .10], cap, points=5),
          cyl("side", [0, .41, 0], .085, .46, red, axis="x"), grp("caps", [cyl("cap", [.245, .41, 0], .105, .06, cap, axis="x", round=.2), S("polygon", "n", [.29, .41, 0], [.07, .05, .07], cap, points=5, axis="x")], mirror="x"),
          cyl("front", [0, .33, .17], .115, .10, red, axis="z"), cyl("front_cap", [0, .33, .235], .14, .06, cap, axis="z", round=.2), S("polygon", "front_nut", [0, .33, .28], [.08, .05, .08], cap, points=5, axis="z"),
          *[ball(f"bolt{i}", pol(.20, i*60+30, .09), .045, cap) for i in range(6)]]
    return thing("fire_hydrant", ["hydrant", "fire plug"], "Red fire hydrant with a domed top and yellow nozzle caps.", [("Cast_iron", "cast_iron", st)], hollow=("Cast_iron",),
                 sockets={"water": {"for": "water", "at": [0, .33, .30], "dir": [0, 0, 1], "size": .18}}, setting=("home",))

def stop_sign():
    red, w, y = "#d8221c", "#ffffff", 1.95
    def octa(n, d, z, depth, c): return grp(n, [box("a", [0, 0, 0], [d, d, depth], c), grp("b", [box("s", [0, 0, 0], [d, d, depth], c)], rotate=[0, 0, 45], mode="intersect")], at=[0, y, z])
    plate = [octa("rim", .92, 0, .07, w), octa("face", .82, .014, .065, red)]
    hand = [box("palm", [0, y-.09, .048], [.25, .22, .024], w, round=.3),
            *[rod(f"finger{i}", [x, y-.02, .048], [x*1.08, y+h, .048], .027, w, round=.9) for i, (x, h) in enumerate(((-.095, .17), (-.032, .23), (.032, .24), (.095, .20)))],
            rod("thumb", [-.09, y-.13, .048], [-.215, y+.00, .048], .032, w, round=.9)]
    post = [cyl("post", [0, .82, -.06], .045, 1.64, "#8a929c"), box("bracket", [0, y-.25, -.045], [.12, .3, .05], "#8a929c"), cyl("foot", [0, .03, -.06], .14, .06, "#6a6e76")]
    return thing("stop_sign", ["stop", "road sign", "traffic sign"], "Red octagon road sign with a white border and a white hand, on a metal post.",
                 [("Steel", "steel", plate), ("Steel_hand", "steel", hand), ("Steel_post", "steel", post)], setting=("home",))

def mailbox():
    blue, red, w = "#2769c4", "#e0362c", "#a8713a"
    post = [box("post", [0, .48, 0], [.13, .96, .13], w), box("arm", [0, .93, .02], [.14, .08, .48], w), rod("brace", [0, .62, .02], [0, .92, .22], .035, w)]
    def shape(n, r, z0, z1, y0, c, **k): return grp(n, [cyl("top", [0, 1.14, (z0+z1)/2], r, z1-z0, c, axis="z"), box("low", [0, (y0+1.14)/2, (z0+z1)/2], [2*r, 1.14-y0, z1-z0], c)], **k)
    body = [shape("box", .17, -.30, .30, .965, blue), shape("in", .14, -.26, .40, .995, "#16324f", mode="sub")]
    door = [shape("door", .18, .285, .335, .965, "#3b83dc"), ball("knob", [0, 1.22, .345], .06, "#f2f2f2")]
    flag = [box("stick", [.19, 1.24, -.05], [.03, .34, .05], red), box("flag", [.19, 1.38, .02], [.03, .12, .17], red), cyl("pivot", [.18, 1.09, -.05], .04, .05, DARK, axis="x")]
    return thing("mailbox", ["letterbox", "post box", "mail"], "Blue rounded mailbox on a wooden post with a front flap and a red flag.",
                 [("Lumber", "lumber", post), ("Steel", "steel", body), ("Steel_door", "steel", door), ("Steel_flag", "steel", flag)],
                 parts={"door": part(["Steel_door"], "hinge", [0, .965, .31], [1, 0, 0]), "flag": part(["Steel_flag"], "hinge", [.18, 1.09, -.05], [1, 0, 0])}, hollow=(), setting=("home",))

def picnic_table():
    w, dk = "#c8863c", "#8a5526"
    top = [box(f"top{i}", [0, .76, z], [1.8, .055, .145], w, round=.15) for i, z in enumerate((-.30, -.15, 0, .15, .30))]
    bench = [box(f"seat{i}", [0, .45, z], [1.8, .055, .13], w, round=.15, mirror="z") for i, z in enumerate((.62, .755))]
    def leg(n, z0, y0, z1, y1): return grp(n, [box("l", [.68, (y0+y1)/2, (z0+z1)/2], [.07, math.hypot(y1-y0, z1-z0), .10], dk, rotate=[math.degrees(math.atan2(z1-z0, y1-y0)), 0, 0])])
    legs = [grp("frame", [leg("f", .58, .03, .26, .75), leg("b", -.58, .03, -.26, .75), box("seat_bar", [.68, .40, 0], [.07, .08, 1.64], dk), box("top_bar", [.68, .71, 0], [.07, .07, .72], dk)], mirror="x"),
            box("stretch", [0, .40, 0], [1.36, .07, .07], dk)]
    return thing("picnic_table", ["picnic bench", "table"], "Wooden picnic table with plank top and a bench on each side.", [("Lumber", "lumber", top+bench+legs)], setting=("home",))

def doghouse():
    red, roofc, W, D, h, rise = "#d8483a", "#3f6fa0", .90, 1.05, .62, .38
    a = math.degrees(math.atan2(rise, W/2))
    top = h+rise
    walls = [grp("gable", [grp("h", [box("block", [W/4, top/2, 0], [W/2, top, D], red), above("cut", (W/2, h), (0, top), red, D+1)])], mirror="x"),
             box("room", [0, .36, 0], [W-.14, .60, D-.14], "#3a2018", mode="sub"),
             box("way", [0, .23, D/2], [.42, .38, .3], "#3a2018", mode="sub"), cyl("way_top", [0, .42, D/2], .21, .3, "#3a2018", axis="z", mode="sub")]
    roof = [grp("slopes", [seg("s", (W/2+.11, h-.085), (-.02, top+.045), .08, D+.18, roofc, ext=.04)], mirror="x"), box("ridge", [0, top+.09, 0], [.10, .07, D+.22], "#2f5680")]
    trim = [grp("arch", [cyl("o", [0, .42, D/2], .27, .06, WHITE, axis="z"), box("o2", [0, .22, D/2], [.54, .40, .06], WHITE),
                         box("way", [0, .23, D/2], [.42, .38, .3], WHITE, mode="sub"), cyl("way_top", [0, .42, D/2], .21, .3, WHITE, axis="z", mode="sub")]),
            grp("bone", [box("shaft", [0, 0, 0], [.20, .055, .05], WHITE), *[ball(f"k{i}", [sx*.11, sy*.032, 0], [.07, .07, .055], WHITE) for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]], at=[0, .78, D/2+.015])]
    base = [box("floor", [0, .025, 0], [W+.08, .05, D+.08], "#a8713a")]
    return thing("doghouse", ["dog house", "kennel"], "Red doghouse with a blue gable roof, arched doorway and a white bone over it.",
                 [("Lumber", "lumber", walls), ("Lumber_roof", "lumber", roof), ("Lumber_trim", "lumber", trim), ("Lumber_floor", "lumber", base)], hollow=("Lumber",), setting=("home",))

def well():
    stone, joint, w, roofc = "#aca598", "#6f695f", "#8a5a30", "#c4432f"
    ring_ = [tube("wall", 0, .80, .85, .58, stone)]
    for i, y in enumerate((.27, .53)): ring_.append(grp(f"bed{i}", [cyl("o", [0, y, 0], 1.0, .035, joint), cyl("i", [0, y, 0], .815, .1, joint, mode="sub")], mode="sub"))
    for j, y in enumerate((.135, .40, .665)):
        ring_ += [box(f"head{j}_{i}", pol(.86, i*36+j*18, y), [.09, .27, .035], joint, rotate=[0, i*36+j*18, 0], mode="sub") for i in range(10)]
    ring_ += [tube("cope", .78, .92, .93, .55, "#c9c2b4")]
    wood = [grp("posts", [box("post", [.76, 1.35, 0], [.13, 1.9, .13], w)], mirror="x"), box("beam", [0, 2.25, 0], [1.75, .10, .10], w)]
    roof = [grp("slopes", [box("slab", [0, 2.48, .34], [2.0, .09, .84], roofc, rotate=[32, 0, 0]), box("c", [0, 2.54, .34], [2.02, .05, .12], "#a93526", rotate=[32, 0, 0])], mirror="z"),
            box("ridge", [0, 2.72, 0], [2.06, .11, .14], "#8b2a20"),
            grp("gables", [box("tri", [.76, 2.40, 0], [.09, .24, .66], w), box("tri2", [.76, 2.58, 0], [.09, .18, .32], w)], mirror="x")]
    crank = [cyl("drum", [0, 1.78, 0], .11, 1.40, "#a8713a", axis="x"), cyl("axle", [.90, 1.78, 0], .035, .22, DARK, axis="x"),
             box("throw", [.98, 1.68, 0], [.06, .26, .07], DARK), cyl("grip", [1.06, 1.57, 0], .04, .18, DARK, axis="x")]
    rope_ = [cyl("rope", [0, 1.50, .10], .028, .56, "#d8b878"), tube("coil", -.11, .11, .14, .09, "#d8b878")]
    rope_[1] = grp("coil", [cyl("o", [0, 1.78, 0], .14, .22, "#d8b878", axis="x"), cyl("i", [0, 1.78, 0], .09, .4, "#d8b878", axis="x", mode="sub")])
    bucket = [lat("pail", [(.14, 1.00), (.18, 1.27)], "#b9752f"), lat("in", [(.11, 1.05), (.15, 1.30)], "#5a3818", mode="sub"),
              grp("band", [tube("b1", 1.05, 1.09, .175, .14, DARK), tube("b2", 1.21, 1.25, .19, .16, DARK)]),
              grp("handle", [cyl("o", [0, 1.25, 0], .18, .035, DARK, axis="z"), cyl("i", [0, 1.25, 0], .145, .2, DARK, axis="z", mode="sub"), box("up", [0, 1.45, 0], [.5, .4, .2], DARK, mode="intersect")], rotate=[0, 0, 0])]
    rope_[0]["at"] = [0, 1.55, .0]
    return thing("well", ["water well", "wishing well"], "Round stone well with two posts, a red roof, a crank drum, rope and wooden bucket.",
                 [("Stone", "stone", ring_), ("Lumber", "lumber", wood), ("Roof_tile", "roof_tile", roof), ("Lumber_crank", "lumber", crank), ("Rope", "rope", rope_), ("Lumber_bucket", "lumber", bucket)],
                 parts={"crank": part(["Lumber_crank"], "spin", [0, 1.78, 0], [1, 0, 0]), "bucket": part(["Lumber_bucket"], "loose")},
                 sockets={"water": {"for": "water", "at": [0, .45, 0], "size": 1.16}}, setting=("farm",))

def fence():
    w, rail = "#f7f2e6", "#d9d0bc"
    def picket(i, x): return grp(f"picket{i}", [box("stake", [0, .44, 0], [.13, .88, .045], w),
                                                 grp("tip", [box("d", [0, .88, 0], [.092, .092, .045], w, rotate=[0, 0, 45])])], at=[x, 0, .035])
    s = [picket(i, -.90+i*.225) for i in range(9)]
    rails = [box(f"rail{i}", [0, y, -.012], [2.0, .09, .05], rail) for i, y in enumerate((.24, .66))]
    return thing("fence", ["picket fence", "garden fence"], "White picket fence section, about two metres, pointed pickets on two rails.",
                 [("Lumber", "lumber", s), ("Lumber_rails", "lumber", rails)], setting=("home",))

DIMS = dict(barn=10.0, windmill=13.5, skyscraper=17.8, igloo=4.1, lighthouse=13.8, playground_swing=3.6, merry_go_round=3.1, park_bench=1.65, traffic_light=3.9,
            street_lamp=3.9, fire_hydrant=.8, stop_sign=2.4, mailbox=1.45, picnic_table=1.8, doghouse=1.25, well=2.8, fence=2.0)
BUILDINGS = ("barn", "windmill", "skyscraper", "igloo", "lighthouse")
TYPES = {n: globals()[n] for n in DIMS}
if __name__ == "__main__":
    names = [n for n in sys.argv[1:] if n in TYPES] or list(TYPES)
    for n in names:
        cat = "architecture/buildings" if n in BUILDINGS else "props/garden"
        mktype("everyday/"+cat, cat, "everyday", "14 Buildings and odds", n, TYPES[n](), DIMS[n])
        write(TYPES, [n], pack="everyday/"+cat)
