"""Toy buildings, finished on all four sides. python tools/designs/ev_17.py [id ...] [cNN]. Door side +Z."""
from ev_11 import *

PANE, TRIM = "#2c4d6e", "#f6f1e4"

def face(side, W, D, kids, n="face", **k):
    """Children in wall coordinates: x along the wall, z = 0 on its outer face, +z out."""
    at, yaw = {"front": ([0, 0, D/2], 0), "back": ([0, 0, -D/2], 180), "right": ([W/2, 0, 0], 90), "left": ([-W/2, 0, 0], -90)}[side]
    return grp(f"{n}_{side}", kids, at=at, rotate=[0, yaw, 0], **k)

class Win:
    """Collects the wall cuts, frames and panes of all windows, so each goes into its own layer."""
    def __init__(s, W, D, f, wall, frame=TRIM): s.W, s.D, s.f, s.wall, s.col, s.cuts, s.frames, s.panes, s.i = W, D, f, wall, frame, [], [], [], 0
    def add(s, side, x, y, w, h, n=1, step=0):
        f, c = s.f, s.col; s.i += 1; r = dict(repeat=lin(n, 1, 1, step, 0, 0)) if n > 1 else {}
        many = lambda nm, kids: face(side, s.W, s.D, [grp("row", kids, at=[x, y, 0], **r)], n=f"{nm}{s.i}")
        s.cuts.append(many("cut", [box("hole", [0, 0, 0], [w, h, .5], s.wall)]))
        s.frames.append(many("frame", [grp("ring", [box("o", [0, 0, 0], [w+2*f, h+2*f, f], c), box("i", [0, 0, 0], [w, h, 1], c, mode="sub")]),
                                       box("mullion", [0, 0, -.19], [f*.8, h+.04, .14], c), box("transom", [0, h*.08, -.19], [w+.04, f*.8, .14], c),
                                       box("sill", [0, -h/2-f*.9, f*.6], [w+3*f, f, f*2], c)]))
        s.panes.append(many("pane", [box("glass", [0, 0, -.25], [w+.04, h+.04, .09], PANE)]))
    def cut(s): return grp("window_holes", s.cuts, mode="sub")

def roof(W, D, h, rise, over, c, c2, t=.18):
    """Gable roof, ridge along x, over walls of depth D and height h, with tile courses. Returns (roof shapes, ridge y)."""
    run = D/2+over; R = rise*run/(D/2); y = h+rise-R; a = math.degrees(math.atan2(R, run)); l = math.hypot(run, R); n = max(4, round(l/.45))
    sl = grp("slope", [box("slab", [0, 0, 0], [W, t, l], c), box("course", [0, t*.55, 0], [W+.02, t*.55, l/n*.5], c2, repeat=lin(1, 1, n, 0, 0, l/n))], at=[0, y+R/2, run/2], rotate=[a, 0, 0])
    return [grp("slopes", [sl], mirror="z"), cyl("ridge", [0, h+rise+t*.4, 0], t*1.1, W+.1, c2, axis="x")], h+rise

def gables(W, D, h, rise, c):
    """The two wall triangles under the roof."""
    a = math.degrees(math.atan2(rise, D/2)); l = math.hypot(rise, D/2)
    over = grp("over", [box("air", [0, 2, 0], [W+1, 4, l*3], c)], at=[0, h+rise/2, D/4], rotate=[a, 0, 0])
    return grp("gables", [box("block", [0, h+rise/2-.02, 0], [W, rise+.04, D], c), grp("trim_f", [over], mode="sub"),
                          grp("trim_b", [grp("over_b", [box("air", [0, 2, 0], [W+1, 4, l*3], c)], at=[0, h+rise/2, -D/4], rotate=[-a, 0, 0])], mode="sub")])

def chimney(x, z, y0, y1, c, s=.6):
    return [box("stack", [x, (y0+y1)/2, z], [s, y1-y0, s], c), box("cap", [x, y1, z], [s+.18, .18, s+.18], "#8b3a2a"), cyl("pot", [x, y1+.18, z], s*.26, .26, "#c8603a"), cyl("flue", [x, y1+.3, z], s*.17, .4, "#241612", mode="sub")]

def door_leaf(x, y0, w, h, z, c, knob="#ffd23a"):
    return [box("leaf", [x, y0+h/2, z], [w, h, .14], c), *[box(f"panel{i}", [x, y0+h*v, z+.07], [w*.66, h*.3, .05], c, round=.2) for i, v in enumerate((.27, .68))],
            ball("knob", [x+w*.34, y0+h*.47, z+.12], .13, knob)]

def building(is_, aka, about, layers, **k):
    k.setdefault("hollow", ())
    return thing(is_, aka, about, layers, setting=("home",), **k)
def smoke(x, y, z): return {"chimney": {"for": "smoke", "at": [x, y, z], "size": .3}}

def house():
    W, D, h, rise = 7.0, 5.4, 4.5, 2.0; brick, tile, tile2 = "#e2a266", "#c4432f", "#a93526"
    w = Win(W, D, .16, brick)
    w.add("front", 0, 1.5, 1.2, 1.3, 2, 4.4); w.add("front", 0, 3.5, 1.1, 1.1, 3, 2.2); w.add("back", 0, 1.5, 1.2, 1.3, 3, 2.3); w.add("back", 0, 3.5, 1.1, 1.1, 3, 2.3)
    for s in ("left", "right"): w.add(s, 0, 1.5, 1.0, 1.3, 2, 2.3); w.add(s, 0, 3.5, 1.0, 1.1, 2, 2.3); w.add(s, 0, 5.2, .8, .7)
    rf, ry = roof(W+.8, D, h, rise, .45, tile, tile2)
    walls = [box("walls", [0, h/2, 0], [W, h, D], brick), gables(W, D, h, rise, brick), box("plinth", [0, .15, 0], [W+.16, .3, D+.16], "#9a6a4a"),
             w.cut(), face("front", W, D, [box("doorway", [0, 1.35, 0], [1.3, 2.3, .5], "#5a3020")], n="door", mode="sub"),
             box("step1", [0, .1, D/2+.45], [2.0, .2, .9], "#b9b0a4"), box("step2", [0, .15, D/2+.2], [1.7, .3, .4], "#cfc7ba"),
             box("hood", [0, 2.75, D/2+.3], [1.9, .16, .7], TRIM), box("bracket", [.82, 2.55, D/2+.15], [.16, .3, .34], TRIM, mirror="x")]
    return building("house", ["home"], "Family house: tan walls, red tiled gable roof, chimney, white windows and a green front door.",
                    [("Brick", "brick", walls), ("Roof_tile_roof", "roof_tile", rf), ("Brick_chimney", "brick", chimney(2.1, -1.1, 5.0, 7.0, "#b8583a")),
                     ("Wood_door", "wood", door_leaf(0, .28, 1.34, 2.24, D/2-.15, "#2f8f66")), ("Wood_frames", "wood", w.frames), ("Clear_glass_windows", "clear_glass", w.panes)],
                    hollow=("Brick",), parts={"door": part(["Wood_door"], "hinge", [-.67, .28, D/2-.15], [0, 1, 0])}, sockets=smoke(2.1, 7.35, -1.1))

def school():
    W, D, h, rise = 14.0, 7.0, 5.2, 2.2; brick, tile, tile2 = "#c9563c", "#3d6e8f", "#2f5670"
    T, tz, th = 3.2, D/2-.9, 9.4
    w = Win(W, D, .34, brick)
    for y in (1.8, 4.0):
        for x in (-4.3, 4.3): w.add("front", x, y, 1.2, 1.4, 2, 2.3)
        w.add("back", 0, y, 1.2, 1.4, 5, 2.6)
        for s in ("left", "right"): w.add(s, 0, y, 1.2, 1.4, 2, 3.0)
    rf, ry = roof(W+.9, D, h, rise, .5, tile, tile2, t=.34)
    front = tz+T/2
    walls = [box("walls", [0, h/2, 0], [W, h, D], brick), gables(W, D, h, rise, brick), box("tower", [0, th/2, tz], [T, th, T], brick),
             box("plinth", [0, .2, 0], [W+.3, .4, D+.3], "#8d7a6e"), box("band", [0, 7.45, tz], [T+.36, .36, T+.36], TRIM),
             grp("belfry_x", [box("o", [0, 8.4, tz], [1.5, 1.5, T+1], "#4a2418"), cyl("a", [0, 9.0, tz], .75, T+1, "#4a2418", axis="z")], mode="sub"),
             grp("belfry_z", [box("o", [0, 8.4, tz], [T+1, 1.5, 1.5], "#4a2418"), cyl("a", [0, 9.0, tz], .75, T+1, "#4a2418", axis="x")], mode="sub"),
             box("tower_cap", [0, th+.1, tz], [T+.5, .36, T+.5], TRIM),
             w.cut(), box("doorway", [0, 1.7, front], [2.0, 2.8, .7], "#5a3020", mode="sub"), box("step1", [0, .12, front+.55], [3.2, .24, 1.1], "#b9b0a4"), box("step2", [0, .2, front+.25], [2.7, .4, .5], "#cfc7ba")]
    fy = 6.3
    clock = [cyl("rim", [0, fy, front+.04], .82, .2, "#2b2b33", axis="z"), cyl("dial", [0, fy, front+.1], .66, .2, "#fbf8ee", axis="z"),
             box("hour", [.14, fy+.1, front+.21], [.38, .11, .06], "#2b2b33", rotate=[0, 0, 35]), box("minute", [0, fy+.25, front+.21], [.1, .56, .06], "#2b2b33")]
    spire = [box("spire", [0, th+1.25, tz], [T+.7, 2.1, T+.7], tile, cone=.94), ball("finial", [0, th+2.35, tz], .4, "#ffcf3a")]
    bell = [lathe("bell", [0, 8.45, tz], [[.55, -.45], [.42, -.3], [.3, .2], [.18, .42], [0, .5]], "#e5a82a"), box("yoke", [0, 9.05, tz], [1.7, .25, .3], "#a8741c")]
    door = door_leaf(-.5, .38, 1.02, 2.74, front-.22, "#2f7a52")
    door2 = door_leaf(.5, .38, 1.02, 2.74, front-.22, "#2f7a52")
    door2[-1]["at"][0] = .16
    pole = [cyl("pole", [6.6, ry+1.2, 0], .17, 2.8, "#dfe4ea"), ball("top", [6.6, ry+2.65, 0], .42, "#ffcf3a")]
    flag = [box("flag", [5.75, ry+2.0, 0], [1.6, 1.0, .34], "#f2b822")]
    return building("school", ["schoolhouse"], "Brick school with a clock and bell tower, blue tiled roof, flag and green double doors.",
                    [("Brick", "brick", walls), ("Roof_tile_roof", "roof_tile", rf+spire), ("Brass_bell", "brass", bell), ("Porcelain_clock", "porcelain", clock),
                     ("Wood_door_left", "wood", door), ("Wood_door_right", "wood", door2), ("Wood_frames", "wood", w.frames), ("Clear_glass_windows", "clear_glass", w.panes),
                     ("Steel_pole", "steel", pole), ("Cloth_flag", "cloth", flag)],
                    hollow=("Brick",), parts={"door_left": part(["Wood_door_left"], "hinge", [-1.0, .38, front-.22], [0, 1, 0]), "door_right": part(["Wood_door_right"], "hinge", [1.0, .38, front-.22], [0, 1, 0])})

def store():
    W, D, h, rise = 7.2, 5.4, 3.9, 1.3; brick, tile, tile2, red = "#f0d9a0", "#3f8a72", "#2f6e5a", "#e0413a"
    w = Win(W, D, .18, brick, "#3f6fb0")
    w.add("front", -1.15, 1.45, 3.4, 1.8); w.add("back", 0, 2.0, 1.1, 1.1, 3, 2.3)
    for s in ("left", "right"): w.add(s, 0, 1.8, 1.4, 1.3, 2, 2.3)
    rf, ry = roof(W+.8, D, h, rise, .4, tile, tile2)
    walls = [box("walls", [0, h/2, 0], [W, h, D], brick), gables(W, D, h, rise, brick), box("plinth", [0, .15, 0], [W+.16, .3, D+.16], "#b08a5a"),
             w.cut(), box("doorway", [2.25, 1.35, D/2], [1.3, 2.3, .5], "#5a3020", mode="sub"), box("step", [2.25, .12, D/2+.3], [1.8, .24, .7], "#b9b0a4"),
             box("window_bench", [-1.15, .3, D/2+.1], [3.9, .6, .28], "#b08a5a")]
    aw = [grp("awning", [box("cloth", [0, 0, 0], [6.8, .16, 1.25], "#fbf7ee"), grp("stripes", [box("top", [0, .05, 0], [.48, .16, 1.27], red), box("flap", [0, -.14, .59], [.48, .34, .17], red, round=.3)], repeat=lin(7, 1, 1, .97, 0, 0)),
                         box("valance", [0, -.09, .58], [6.8, .2, .14], "#fbf7ee")], at=[0, 2.7, D/2+.52], rotate=[20, 0, 0])]
    sign = [box("board", [0, 3.38, D/2+.07], [4.2, .6, .2], "#7a4a2a"), box("field", [0, 3.38, D/2+.17], [3.9, .38, .08], "#ffcf5a")]
    return building("store", ["shop", "market", "grocery"], "Corner shop with a striped red awning, big window, blank signboard and green tiled roof.",
                    [("Brick", "brick", walls), ("Roof_tile_roof", "roof_tile", rf), ("Brick_chimney", "brick", chimney(-2.3, -1.0, 4.2, 5.6, "#c8704a", .55)), ("Canvas_awning", "canvas", aw), ("Wood_sign", "wood", sign),
                     ("Wood_door", "wood", door_leaf(2.25, .24, 1.34, 2.28, D/2-.15, "#d8483a")), ("Wood_frames", "wood", w.frames), ("Clear_glass_window", "clear_glass", w.panes)],
                    hollow=("Brick",), parts={"door": part(["Wood_door"], "hinge", [2.9, .24, D/2-.15], [0, 1, 0])}, sockets=smoke(-2.3, 5.95, -1.0))

def hospital():
    W, D, h = 16.8, 8.0, 8.4; white, band, green = "#f2f5f7", "#9fb6c6", "#21a05a"
    w = Win(W, D, .36, white, "#e4edf3")
    for y in (1.9, 4.5, 6.9):
        for x in (-5.6, 5.6): w.add("front", x, y, 1.3, 1.4, 3, 2.1)
        w.add("back", 0, y, 1.3, 1.4, 7, 2.3)
        for s in ("left", "right"): w.add(s, 0, y, 1.3, 1.4, 3, 2.3)
    conc = [box("walls", [0, h/2, 0], [W, h, D], white), box("middle", [0, 4.75, D/2-.3], [4.6, 9.5, 1.4], white),
            box("plinth", [0, .2, 0], [W+.3, .4, D+.3], band), box("cornice", [0, h+.15, 0], [W+.8, .4, D+.8], band), box("middle_cap", [0, 9.6, D/2-.3], [5.1, .4, 1.9], band),
            grp("parapet", [box("o", [0, h+.55, 0], [W+.2, .6, D+.2], white), box("i", [0, h+.55, 0], [W-.6, 1, D-.6], white, mode="sub")]),
            box("plant_room", [-5.0, h+.9, -1.0], [3.0, 1.3, 2.6], white), box("plant_cap", [-5.0, h+1.6, -1.0], [3.4, .36, 3.0], band),
            box("vent", [4.8, h+.8, -1.4], [.9, 1.0, .9], band),
            w.cut(), box("doorway", [0, 1.65, D/2+.4], [3.2, 2.7, .9], "#35566c", mode="sub"),
            box("canopy", [0, 3.35, D/2+1.45], [5.4, .4, 2.3], green), cyl("post", [2.35, 1.7, D/2+2.3], .2, 3.3, white, mirror="x"),
            box("step", [0, .15, D/2+1.4], [5.6, .3, 2.6], "#c3ccd3"),
            grp("emblem", [box("back", [0, 7.6, D/2+.42], [2.5, 2.5, .1], "#ffffff"), box("up", [0, 7.6, D/2+.52], [.7, 2.0, .2], green), box("across", [0, 7.6, D/2+.52], [2.0, .7, .2], green)])]
    leaf = lambda x: [grp("frame", [box("o", [x, 1.65, D/2+.1], [1.56, 2.72, .36], "#d5dde2"), box("i", [x, 1.65, D/2+.1], [1.0, 2.2, 1], "#d5dde2", mode="sub")]), box("glass", [x, 1.65, D/2+.1], [1.04, 2.24, .2], "#3f7ca6")]
    return building("hospital", ["clinic", "doctor's office"], "White three-storey hospital with a green cross, green entrance canopy and sliding glass doors.",
                    [("Concrete", "concrete", conc), ("Concrete_frames", "concrete", w.frames), ("Clear_glass_windows", "clear_glass", w.panes),
                     ("Clear_glass_door_left", "clear_glass", leaf(-.79)), ("Clear_glass_door_right", "clear_glass", leaf(.79))],
                    hollow=("Concrete",), parts={"door_left": part(["Clear_glass_door_left"], "slide", [-.79, .3, D/2+.1], [-1, 0, 0]), "door_right": part(["Clear_glass_door_right"], "slide", [.79, .3, D/2+.1], [1, 0, 0])})

def castle():
    st, dk, hole, sl, sl2 = "#cdc3ad", "#aaa08c", "#3a2e2a", "#4a6fb5", "#38558f"
    E, H, T, R, TH = 7.4, 6.0, 1.3, 2.3, 9.6
    merl = lambda n, x0, y, z, count, step, **k: box(n, [x0, y, z], [.9, .9, .45], st, repeat=lin(count, 1, 1, step, 0, 0), **k)
    curtain = [grp("ring", [box("o", [0, H/2, 0], [2*E+T, H, 2*E+T], st), box("i", [0, H/2, 0], [2*E-T, H+1, 2*E-T], st, mode="sub")])]
    curtain += [face(s, 2*E+T, 2*E+T, [merl("m", 0, H+.4, -.23, 6, 1.75), merl("mi", 0, H+.4, -T+.23, 6, 1.75)], n="merlons") for s in ("front", "back", "left", "right")]
    tower = [cyl("shaft", [E, TH/2, E], R, TH, st), cyl("foot", [E, .4, E], R+.25, .8, dk), cyl("collar", [E, TH-.3, E], R+.3, .6, dk), cyl("course", [E, 5.0, E], R+.1, .45, dk)]
    keep = [box("keep", [0, 4.5, -3.9], [6.2, 9.0, 6.0], st), box("keep_band", [0, 8.8, -3.9], [6.8, .5, 6.6], dk),
            grp("keep_merlons", [merl("front", 0, 9.45, 3.0, 4, 1.75), merl("back", 0, 9.45, -3.0, 4, 1.75), grp("sides", [box("s", [3.08, 9.45, 0], [.45, .9, .9], st, repeat=lin(1, 1, 4, 0, 0, 1.7))], mirror="x")], at=[0, 0, -3.9])]
    arch = lambda n, x, y, z, w, h, d, c, **k: grp(n, [box("o", [0, h/2, 0], [w, h, d], c), cyl("a", [0, h, 0], w/2, d, c, axis="z")], at=[x, y, z], **k)
    zf = E+T/2
    gatehouse = [box("gatehouse", [0, 3.5, E], [5.0, 7.0, T+.7], st), merl("gm", 0, 7.4, E+.75, 3, 1.9), merl("gmb", 0, 7.4, E-.75, 3, 1.9)]
    cuts = [arch("gate_hole", 0, -.1, E, 3.2, 3.2, T+3, hole, mode="sub"),
            grp("tower_windows", [arch("f", E, 6.4, E+R, .7, .9, .8, hole), arch("s", E+R, 6.4, E, .8, .9, .7, hole, rotate=[0, 90, 0]), arch("low", E, 2.4, E+R, .7, .9, .8, hole)], mode="sub", mirror="xz"),
            grp("keep_windows", [arch("w", 1.5, 6.6, -.9, .9, 1.0, .8, hole, mirror="x")], mode="sub")]
    panes = [grp("tower_panes", [box("f", [E, 7.0, E+R-.42], [.8, 1.6, .2], PANE), box("s", [E+R-.42, 7.0, E], [.2, 1.6, .8], PANE), box("low", [E, 3.0, E+R-.42], [.8, 1.6, .2], PANE)], mirror="xz"),
             box("keep_pane", [1.5, 7.2, -1.25], [1.0, 1.7, .2], PANE, mirror="x")]
    cone = [lathe("cone", [E, TH+2.2, E], [[R+.6, -2.2], [R*.62, -.5], [0, 2.4]], sl),
            ring("eave", TH, TH+.4, R+.72, R*.6, sl2, at=[E, 0, E]), ring("course1", TH+1.2, TH+1.55, 1.85, .9, sl2, at=[E, 0, E]), ring("course2", TH+2.4, TH+2.75, 1.13, .4, sl2, at=[E, 0, E]),
            ball("finial", [E, TH+4.7, E], .6, "#ffcf3a")]
    roofs = [grp("tower_roofs", cone, mirror="xz"), box("keep_roof", [0, 10.6, -3.9], [5.0, 3.4, 4.8], sl, cone=.94), ball("keep_finial", [0, 12.4, -3.9], .7, "#ffcf3a")]
    flag = [cyl("pole", [0, 13.2, -3.9], .2, 2.4, "#6a4a30"), box("flag", [.85, 13.8, -3.9], [1.6, 1.0, .4], "#d8342f")]
    wood = "#8a5a30"
    gate = [arch("leaf", 0, .02, E+.25, 3.3, 3.2, .4, wood), box("plank_lines", [0, 2.3, E+.45], [.09, 5.0, .2], "#4a2e18", mode="sub", repeat=lin(5, 1, 1, .6, 0, 0)),
            box("strap", [0, 1.1, E+.47], [3.2, .42, .14], "#4a4e56"), box("strap2", [0, 3.0, E+.47], [3.2, .42, .14], "#4a4e56"), ball("ring", [.5, 2.0, E+.5], .4, "#ffcf3a")]
    return thing("castle", ["fort", "fortress", "palace"], "Toy castle: four round towers with blue cone roofs, crenelled walls, a keep, flag and wooden gate.",
                 [("Stone", "stone", [*curtain, grp("towers", tower, mirror="xz"), *keep, *gatehouse, *cuts]), ("Slate_roofs", "slate", roofs), ("Wood_gate", "wood", gate),
                  ("Wood_flagpole", "lumber", flag[:1]), ("Cloth_flag", "cloth", flag[1:]), ("Clear_glass_windows", "clear_glass", panes)],
                 hollow=("Stone",), parts={"gate": part(["Wood_gate"], "hinge", [-1.65, 0, E+.25], [0, 1, 0])}, setting=("castle",))

TYPES = {f.__name__: f for f in (house, school, store, hospital, castle)}
if __name__ == "__main__":
    names = [n for n in sys.argv[1:] if not (n[0] == "c" and n[1:].isdigit())] or list(TYPES)
    write(TYPES, names, pack="everyday/architecture/buildings")
