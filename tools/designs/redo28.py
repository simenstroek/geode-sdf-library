"""REDO28: gym, supermarket, lighthouse, submarine, snowmobile, garbage truck, merry go round, lawn mower, palm tree, cactus, faucet, unicycle.
Usage: python tools/designs/redo28.py type ...   (writes candidates/c02.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo20 import P, r5, sn, cs, bx, cylx, cyly, cylz, rod, oval, ring, torus, meta, smooth, path, sweep
from redo17 import bent
from redo04 import rrect, plane, wheel as truck_wheel, side_hole
from redo19 import poly
from redo25 import bays

FUN, DIRS = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; DIRS[t] = p; FUN[t] = fn; return fn
    return f
def cut(n, kids, **k): return grp(n, kids, mode="sub", **k)
def inter(s): return {**s, "mode": "intersect"}
def seam(n, kids, w=.02, **k): return grp(n, kids, mode="seam", blend=w, **k)
def tg(t, layers, parts=None, hollow=(), sockets=None):
    d = meta(DIRS[t]); d["layers"] = {}
    for n, v in layers.items():
        d["layers"][n] = dict(v) if isinstance(v, dict) else {"material": v}
        if n in hollow: d["layers"][n]["hollow"] = True
    d.pop("parts", None)
    if parts: d["parts"] = parts
    if sockets: d["sockets"] = sockets
    return d
def hinge(layers, pivot, axis=(0, 1, 0), **k): return {"layers": layers, "joint": "hinge", "pivot": P(*pivot), "axis": list(axis), **k}
def spin(layers, pivot, axis=(1, 0, 0), **k): return {"layers": layers, "joint": "spin", "pivot": P(*pivot), "axis": list(axis), **k}
def frame(n, x0, x1, y0, y1, z0, z1, w, c, **k):
    """A rectangular frame in the x-y plane, bars w wide."""
    return grp(n, [bx("o", x0, x1, y0, y1, z0, z1, c), bx("i", x0+w, x1-w, y0+w, y1-w, z0-1, z1+1, c, mode="sub")], **k)

def cart_in_relief(n, x, y, z, c, k=1.0):
    """A shopping cart side on, facing +Z, as raised bars."""
    p = lambda u, v: (x+u*k, y+v*k, z)
    pts = [("handle", [(-.95, .55), (-.62, .55), (-.38, -.28), (.62, -.28)], .065), ("top", [(-.55, .34), (.85, .34), (.66, -.05), (-.45, -.05)], .055),
           ("low", [(-.38, -.28), (-.46, -.46), (.6, -.46)], .05)]
    s = [bent(nm, [p(*q) for q in pl], r*k, c, f=.06*k, seg=3) for nm, pl, r in pts]
    s += [rod(f"wire{i}", p(u, .33), p(u*.86+.02, -.06), .032*k, c) for i, u in enumerate((-.28, .02, .32, .6))]
    s += [rod("mid", p(-.5, .15), p(.77, .15), .03*k, c)]
    s += [cyl(f"wheel{i}", P(*p(u, -.56)), r5(.12*k), r5(.14*k), c, axis="z", round=.3) for i, u in enumerate((-.34, .48))]
    return grp(n, s)

# ====================================================================== GYM
@design("everyday/architecture/buildings/gym")
def gym():
    OR, OR_D, OR_L, PAV, PAV_D = "#e27a24", "#b85c14", "#f09a48", "#b3ada2", "#8f8a80"
    ST, ST_L, DK, DK2, GL, GL_D = "#c4cbd3", "#e4e8ec", "#30343c", "#474d57", "#6fa0bd", "#35607c"
    RED, BLUE, BLUE_D = "#cf3a30", "#2f6db4", "#1f4c82"
    XW, ZF, ZB, YT = 5.5, 3.3, -3.5, 4.75
    wall = [bx("slab", -5.95, 5.95, 0, .16, -3.95, 4.15, PAV, round=.01),
            bx("block", -XW, XW, .16, YT, ZB, ZF, OR),
            bx("corner", XW-.45, XW+.08, .16, YT, ZF-.45, ZF+.08, OR_D, mirror="x"), bx("corner_b", XW-.45, XW+.08, .16, YT, ZB-.08, ZB+.45, OR_D, mirror="x"),
            seam("courses", [box("bed", [0, 2.45, 0], [12, .02, 9], OR_D, repeat=lin(1, 11, 1, 0, .4, 0))], .025),
            bx("plinth", -XW-.11, XW+.11, .16, .42, ZB-.11, ZF+.11, DK2),
            bx("cornice", -XW-.16, XW+.16, 4.5, 4.74, ZB-.16, ZF+.16, DK, round=.02),
            grp("parapet", [bx("o", -XW-.04, XW+.04, 4.7, 5.15, ZB-.04, ZF+.04, OR), bx("i", -XW+.3, XW-.3, 4.6, 5.4, ZB+.3, ZF-.3, DK2, mode="sub")]),
            grp("coping", [bx("o", -XW-.14, XW+.14, 5.14, 5.3, ZB-.14, ZF+.14, DK, round=.1), bx("i", -XW+.3, XW-.3, 5.0, 5.5, ZB+.3, ZF-.3, DK, mode="sub")]),
            bx("roof_deck", -XW+.2, XW-.2, 4.65, 4.8, ZB+.2, ZF-.2, DK2),
            cut("front", [bx("hole", -4.8, 4.8, .42, 4.05, ZF-1.05, ZF+.3, "#584636")]),
            bx("floor_in", -4.82, 4.82, .34, .44, ZF-1.07, ZF+.02, "#8a6a48"),
            ]
    steel = [bx("sill", -4.9, 4.9, .36, .5, ZF-.08, ZF+.16, ST, round=.1), bx("head", -4.9, 4.9, 3.98, 4.14, ZF-.1, ZF+.12, ST),
             bx("transom", -4.85, 4.85, 2.98, 3.1, ZF-.09, ZF+.09, ST),
             grp("mullions", [bx("m", -.06, .06, .42, 4.05, ZF-.09, ZF+.11, ST)], repeat=lin(1, 1, 1)),
             *[bx(f"m{i}", x-.055, x+.055, .42, 4.05, ZF-.09, ZF+.11, ST, mirror="x") for i, x in enumerate((1.05, 2.3, 3.55, 4.8))],
             bx("small_m", -.04, .04, 3.05, 4.0, ZF-.07, ZF+.07, ST),
             # door leaves and their pulls
             frame("door", .03, 1.0, .46, 2.98, ZF-.04, ZF+.06, .1, DK, mirror="x"),
             rod("pull", (.19, 1.15, ZF+.13), (.19, 2.05, ZF+.13), .035, ST_L, mirror="x"),
             bx("pull_seat", .14, .24, 1.2, 1.28, ZF+.03, ZF+.13, ST_L, mirror="x"), bx("pull_seat2", .14, .24, 1.92, 2.0, ZF+.03, ZF+.13, ST_L, mirror="x"),
             bx("canopy", -1.5, 1.5, 3.12, 3.34, ZF, ZF+1.05, DK, round=.08), bx("canopy_lip", -1.55, 1.55, 3.2, 3.28, ZF+.98, ZF+1.1, OR_L),
             rod("tie", (1.3, 3.3, ZF+.95), (1.3, 4.05, ZF+.05), .035, ST, mirror="x")]
    # ---- the equipment in the display bays (between the frame and the set back glass)
    zq = ZF-.55; y0 = .42
    def treadmill(x):
        return grp("treadmill", [bx("deck", -.42, .42, .05, .22, -.3, .38, DK, round=.2), bx("belt", -.3, .3, .2, .25, -.28, .34, "#15171a"),
                                  rod("up", (.36, .2, -.22), (.36, 1.35, -.3), .045, ST, mirror="x"), bx("console", -.42, .42, 1.3, 1.6, -.38, -.24, DK, round=.2),
                                  bx("screen", -.24, .24, 1.37, 1.54, -.25, -.21, "#4fc3d8"), rod("hand", (.36, 1.15, -.28), (.36, 1.1, .15), .035, DK, mirror="x")], at=P(x, y0, zq))
    def rack(x):
        return grp("barbell_rack", [rod("post", (.48, 0, 0), (.48, 2.0, 0), .055, ST, mirror="x"), bx("foot", .42, .54, 0, .08, -.3, .34, ST, mirror="x"),
                                    rod("bar", (-.62, 1.45, .12), (.62, 1.45, .12), .032, ST_L), cylx("plate", .5, .6, .3, RED, y=1.45, z=.12, round=.2, mirror="x"),
                                    cylx("plate2", .6, .68, .22, DK, y=1.45, z=.12, round=.2, mirror="x"),
                                    bx("bench", -.18, .18, .42, .56, -.2, .38, BLUE, round=.3), bx("bench_leg", -.07, .07, 0, .45, -.1, .2, DK)], at=P(x, y0, zq))
    def shelf(x):
        db = [rod("grip", (-.14, 0, 0), (.14, 0, 0), .025, ST), cylx("end", .08, .17, .105, DK, round=.25, mirror="x"), cylx("cap", .16, .19, .045, RED, mirror="x")]
        return grp("dumbbell_rack", [bx("side", .5, .56, 0, 1.15, -.2, .2, ST, mirror="x"), bx("shelf", -.53, .53, .42, .48, -.2, .22, DK2), bx("shelf2", -.53, .53, .92, .98, -.2, .14, DK2),
                                     grp("low", db, at=[0, .58, .08], repeat=lin(3, 1, 1, .35, 0, 0)), grp("high", db, at=[0, 1.08, 0], repeat=lin(3, 1, 1, .35, 0, 0))], at=P(x, y0, zq))
    def bike(x):
        return grp("bike", [ring("fly", -.06, .06, .34, .26, DK), cylz("hub", -.08, .08, .08, RED), bx("base", -.5, .5, -.4, -.3, -.16, .16, DK, round=.3)], at=P(x, y0+.4, zq))
    def bike2(x):
        return grp("bike", [cylz("fly", -.05, .07, .32, DK, x=-.2, y=.4, round=.2), cylz("fly_in", .05, .1, .12, RED, x=-.2, y=.4, round=.3),
                            bx("base", -.56, .46, 0, .09, -.14, .14, DK, round=.3), rod("frame", (-.2, .4, 0), (.24, .1, 0), .05, ST), rod("seat_post", (.24, .08, 0), (.3, 1.0, 0), .05, ST),
                            bx("seat", .14, .46, .98, 1.08, -.11, .11, DK, round=.5), rod("front", (-.2, .4, 0), (-.34, 1.25, 0), .045, ST), rod("bars", (-.34, 1.25, -.18), (-.34, 1.25, .18), .04, DK)], at=P(x, y0, zq))
    steel += [treadmill(-4.17), rack(-2.95), shelf(-1.7), shelf(1.68), bike2(2.93),
              grp("bag", [cyly("bag", .7, 1.8, .24, RED, round=.45), cyly("band", 1.55, 1.63, .246, DK), rod("chain", (0, 1.75, 0), (0, 2.6, 0), .025, ST)], at=P(4.17, y0, zq))]
    glass = [bx("back_pane", -4.85, 4.85, .44, 4.02, ZF-1.02, ZF-.94, GL_D),
             bx("shine", -4.5, -3.4, 2.4, 3.8, ZF-.95, ZF-.925, GL, repeat=lin(1, 1, 1)),
             bx("transom_pane", 1.08, 4.78, 3.08, 4.0, ZF-.02, ZF+.02, GL, mirror="x"), bx("transom_mid", -1.0, 1.0, 3.08, 4.0, ZF-.02, ZF+.02, GL),
             bx("door_pane", .1, .94, .54, 2.9, ZF-.0, ZF+.025, GL, mirror="x")]
    glass[1] = grp("shine", [box("s", [0, 0, 0], [.14, 1.5, .02], GL, rotate=[0, 0, -32])], at=[0, 3.0, ZF-.94], repeat=lin(4, 1, 1, 2.45, 0, 0))
    # windows at the sides and back
    cu = []
    for yaw, at, nx, sx in ((90, (XW, 2.3, .1), 3, 1.9), (-90, (-XW, 2.3, .1), 3, 1.9), (180, (-1.0, 2.3, ZB), 3, 2.2)):
        c, f, g = bays("win", at, yaw, nx, sx, 1, 0, 1.15, 1.6, "#4a3a2c", ST, depth=.25, cols=2, rows=2, head=True)
        cu.append(c); steel.append(f); glass.append(g)
    wall += cu + [cut("back_door_hole", [bx("h", 3.3, 4.5, .16, 2.55, ZB-.3, ZB+.2, DK)])]
    steel += [bx("back_leaf", 3.34, 4.46, .16, 2.5, ZB+.06, ZB+.16, DK2), frame("back_frame", 3.22, 4.58, .16, 2.63, ZB-.06, ZB+.1, .12, ST),
              rod("back_handle", (3.55, 1.25, ZB+.0), (3.55, 1.5, ZB+.0), .035, ST_L), bx("back_hood", 3.1, 4.7, 2.75, 2.87, ZB-.55, ZB+.05, DK, round=.2),
              rod("drain", (-XW-.1, .2, ZB+.6), (-XW-.1, 4.55, ZB+.6), .07, ST)]
    # roof units with fans and louvres
    def unit(x, z):
        return grp("roof_unit", [bx("case", -.6, .6, 4.75, 5.55, -.45, .45, ST, round=.08), bx("lid", -.66, .66, 5.52, 5.62, -.51, .51, ST_L, round=.2),
                                 cut("louvres", [box("l", [0, 5.12, .45], [.9, .05, .1], DK2, repeat=lin(1, 5, 1, 0, .12, 0))]),
                                 ring("fan", 5.6, 5.72, .34, .27, DK2), cyly("fan_hub", 5.6, 5.68, .09, DK), bx("blade", -.29, .29, 5.6, 5.64, -.035, .035, DK)], at=P(x, 0, z))
    steel += [unit(-3.9, -1.9), unit(3.7, -2.0), cyly("vent", 4.75, 5.5, .12, ST, x=-4.6, z=1.6), cyly("vent_cap", 5.45, 5.56, .2, DK, x=-4.6, z=1.6, round=.4)]
    # ---- the dumbbell on its two trestles
    Y = 6.55
    sign = [cylx("bar", -3.55, 3.55, .15, ST, y=Y),
            cylx("grip", -.85, .85, .19, ST_L, y=Y, round=.1),
            seam("knurl", [box("k", [0, Y, 0], [.02, .6, .6], DK2, repeat=lin(13, 1, 1, .09, 0, 0))], .014),
            cylx("collar", 1.75, 1.95, .34, ST, y=Y, round=.15, mirror="x"),
            grp("plates", [cylx("big", 1.95, 2.45, 1.18, DK, y=Y, round=.12), cylx("mid", 2.47, 2.85, .94, BLUE, y=Y, round=.14), cylx("small", 2.87, 3.17, .66, RED, y=Y, round=.18),
                           ring("rim", -.035, .035, .98, .86, DK2, rd=.3) | {"at": [2.45, Y, 0], "rotate": [0, 0, -90]},
                           ring("rim2", -.03, .03, .46, .36, ST) | {"at": [3.17, Y, 0], "rotate": [0, 0, -90]},
                           cylx("nut", 3.15, 3.38, .24, ST, y=Y, round=.2), cylx("tip", 3.36, 3.58, .15, ST_L, y=Y, round=.3)], mirror="x"),
            grp("trestle", [rod("leg_f", (1.3, 4.75, .65), (1.3, Y-.22, .06), .09, DK2, rd=.1), rod("leg_b", (1.3, 4.75, -.65), (1.3, Y-.22, -.06), .09, DK2, rd=.1),
                            rod("tie", (1.3, 5.5, -.42), (1.3, 5.5, .42), .05, DK2), bx("foot_f", 1.08, 1.52, 4.75, 4.9, .45, .85, DK), bx("foot_b", 1.08, 1.52, 4.75, 4.9, -.85, -.45, DK),
                            ring("saddle", -.14, .14, .3, .17, DK) | {"at": [1.3, Y, 0], "rotate": [0, 0, -90]}, bx("seat", 1.16, 1.44, Y-.42, Y-.18, -.2, .2, DK)], mirror="x"),
            rod("brace", (-1.3, 5.0, 0), (1.3, 5.9, 0), .05, DK2), rod("brace2", (-1.3, 5.9, 0), (1.3, 5.0, 0), .05, DK2),
            bx("cross", -1.3, 1.3, 4.95, 5.08, -.07, .07, DK2)]
    layers = [L("Brick", wall, .9), L("Clear_glass", glass, .08), L("Steel", steel, .4, .4), L("Steel_sign", sign, .35, .5)]
    return ("Orange brick gym, 12 m, glass front with a steel grid, treadmill, barbell rack, dumbbell racks, bike and punch bag behind it, giant dumbbell on two braced trestles, side and back windows, back door, roof units.",
            tg("gym", {"Brick": "brick", "Clear_glass": "clear_glass", "Steel": "steel", "Steel_sign": "steel"}, hollow=("Brick",)), layers)

# ====================================================================== SUPERMARKET
@design("everyday/architecture/buildings/supermarket")
def supermarket():
    WH, WH_D, CREAM_D, PAV, BASE = "#ece6d6", "#c9c1ac", "#a89f8a", "#b3ada2", "#7d766a"
    ROOF, ROOF_D, ST, ST_L, DK = "#7c8289", "#5c6269", "#b9c1c9", "#e2e6ea", "#363b43"
    RED, RED_D, CW, CW_D, GL, GL_D = "#d0342c", "#a8241e", "#f6f4ee", "#d9d6cc", "#6fa0bd", "#40708c"
    XW, ZF, ZB = 6.4, 3.1, -3.5
    wall = [bx("slab", -6.9, 6.9, 0, .16, -4.0, 4.9, PAV, round=.01),
            bx("block", -XW, XW, .16, 4.45, ZB, ZF, WH),
            bx("plinth", -XW-.1, XW+.1, .16, .55, ZB-.1, ZF+.1, BASE),
            bx("pilaster", XW-.5, XW+.14, .16, 4.45, ZF-.4, ZF+.14, WH_D, mirror="x"), bx("pil_back", XW-.5, XW+.14, .16, 4.45, ZB-.14, ZB+.4, WH_D, mirror="x"),
            bx("band", -XW-.16, XW+.16, 4.0, 4.2, ZB-.16, ZF+.16, RED, round=.02),
            grp("parapet", [bx("o", -XW-.06, XW+.06, 4.4, 5.0, ZB-.06, ZF+.06, WH), bx("i", -XW+.3, XW-.3, 4.3, 5.4, ZB+.3, ZF-.3, WH_D, mode="sub")]),
            cut("win_holes", [bx("h", 1.75, 5.75, .7, 2.75, ZF-.3, ZF+.3, CREAM_D, mirror="x")]),
            cut("door_hole", [bx("h", -1.5, 1.5, .16, 2.8, ZF-.45, ZF+.3, CREAM_D)]),
            cut("dock_hole", [bx("h", -4.3, -1.7, .16, 3.1, ZB-.3, ZB+.25, CREAM_D)]),
            cut("back_door_hole", [bx("h", 2.6, 3.7, .16, 2.4, ZB-.3, ZB+.2, CREAM_D)]),
            cut("panels", [bx("p", -.015, .015, .5, 4.0, -5, 5, WH_D)], repeat=lin(1, 1, 1)),
            seam("joints", [box("v", [0, 2.3, 0], [.02, 3.5, 9], CREAM_D, repeat=lin(5, 1, 1, 2.6, 0, 0))], .02),
            bx("sill", 1.65, 5.85, .58, .72, ZF-.1, ZF+.18, WH_D, mirror="x", round=.1)]
    wall = [w for w in wall if w["name"] != "panels"]
    steel = [frame("win_frame", 1.75, 5.75, .7, 2.75, ZF-.12, ZF+.07, .1, ST, mirror="x"),
             *[bx(f"win_m{i}", x-.04, x+.04, .75, 2.7, ZF-.11, ZF+.05, ST, mirror="x") for i, x in enumerate((2.75, 3.75, 4.75))],
             bx("win_t", 1.8, 5.7, 2.18, 2.26, ZF-.11, ZF+.05, ST, mirror="x"),
             bx("door_head", -1.55, 1.55, 2.62, 2.86, ZF-.14, ZF+.14, DK, round=.1), bx("sensor", -.14, .14, 2.66, 2.76, ZF+.12, ZF+.2, ST_L, round=.3),
             frame("door_frame", -1.55, 1.55, .12, 2.86, ZF-.14, ZF+.06, .1, ST),
             bx("track", -1.45, 1.45, .14, .2, ZF-.14, ZF+.14, DK),
             frame("side_light", .78, 1.46, .2, 2.62, ZF-.12, ZF-.04, .08, ST, mirror="x")]
    glass = [bx("win_pane", 1.8, 5.7, .75, 2.7, ZF-.09, ZF-.05, GL, mirror="x"),
             grp("shine", [box("s", [0, 0, 0], [.1, .9, .014], ST_L, rotate=[0, 0, -34])], at=[3.25, 1.45, ZF-.045], repeat=lin(1, 1, 1), mirror="x"),
             bx("side_pane", .84, 1.4, .26, 2.56, ZF-.09, ZF-.07, GL, mirror="x")]
    def leaf(s):
        x0, x1 = sorted((s*.02, s*.8))
        return ([bx("pane", x0+.07, x1-.07, .28, 2.54, ZF-.005, ZF+.025, GL), grp("shine", [box("s", [0, 0, 0], [.08, .8, .012], ST_L, rotate=[0, 0, -34])], at=[s*.42, 1.7, ZF+.027])],
                [frame("leaf", x0, x1, .2, 2.62, ZF-.03, ZF+.05, .085, ST_L), bx("push", x0+.12, x1-.12, 1.1, 1.17, ZF+.02, ZF+.075, DK, round=.4), bx("foot", x0, x1, .2, .36, ZF-.03, ZF+.055, ST_L)])
    gl_l, st_l = leaf(1); gl_r, st_r = leaf(-1)
    cu = []
    for yaw, at in ((90, (XW, 2.0, -.2)), (-90, (-XW, 2.0, -.2))):
        c, f, g = bays("win", at, yaw, 2, 2.4, 1, 0, 1.5, 1.4, CREAM_D, ST, depth=.25, cols=2, rows=2, head=True)
        cu.append(c); steel.append(f); glass.append(g)
    wall += cu
    # loading door: a roller shutter with its box, guides, bumpers; a plain back door
    zb = ZB
    steel += [bx("shutter", -4.28, -1.72, .2, 3.08, zb+.06, zb+.16, ST), seam("slats", [box("s", [-3.0, 1.65, zb+.06], [2.7, .025, .1], DK, repeat=lin(1, 13, 1, 0, .21, 0))], .03),
              bx("roller_box", -4.45, -1.55, 3.06, 3.42, zb-.22, zb+.08, DK, round=.2), bx("guide", -4.42, -4.28, .16, 3.1, zb-.08, zb+.1, DK, ),
              bx("guide2", -1.72, -1.58, .16, 3.1, zb-.08, zb+.1, DK), bx("handle", -3.25, -2.75, .5, .6, zb-.02, zb+.08, DK, round=.3),
              bx("bumper", -4.35, -4.05, .16, .7, zb-.28, zb-.06, DK, round=.25), bx("bumper2", -1.95, -1.65, .16, .7, zb-.28, zb-.06, DK, round=.25),
              bx("back_leaf", 2.64, 3.66, .16, 2.36, zb+.06, zb+.14, ROOF), frame("back_frame", 2.52, 3.78, .16, 2.48, zb-.06, zb+.1, .12, ST),
              rod("knob", (2.85, 1.2, zb+.0), (2.85, 1.45, zb+.0), .035, ST_L),
              rod("pipe", (5.6, .2, zb-.14), (5.6, 4.0, zb-.14), .07, ST), rod("pipe_b", (5.3, .2, zb-.14), (5.3, 4.0, zb-.14), .07, ST)]
    # a row of nested carts by the right window
    def basket():
        c = ST
        s = [bent("rim", [(-.42, .98, .27), (.42, 1.02, .27), (.42, 1.02, -.27), (-.42, .98, -.27), (-.42, .98, .27)], .022, c, f=.03, seg=2),
             bent("floor", [(-.3, .55, .2), (.34, .66, .2), (.34, .66, -.2), (-.3, .55, -.2), (-.3, .55, .2)], .018, c, f=.02, seg=2)]
        for z in (.235, -.235):
            s += [rod(f"w{i}{z}", (x*.78+.02, .58+.1*(x+.42)/.84, z*.85), (x, .99, z*1.13), .013, c) for i, x in enumerate((-.3, -.1, .1, .3))]
        s += [rod(f"end{i}", (.34, .66, z), (.42, 1.02, z*1.3), .016, c) for i, z in enumerate((-.14, 0, .14))]
        s += [rod("push", (-.54, 1.1, -.26), (-.54, 1.1, .26), .032, RED), rod("push_arm", (-.42, .98, .27), (-.54, 1.1, .26), .02, c), rod("push_arm2", (-.42, .98, -.27), (-.54, 1.1, -.26), .02, c),
              rod("leg", (-.36, .57, .22), (-.3, .14, .24), .025, c), rod("leg2", (-.36, .57, -.22), (-.3, .14, -.24), .025, c),
              rod("leg3", (.28, .64, .18), (.3, .14, .2), .025, c), rod("leg4", (.28, .64, -.18), (.3, .14, -.2), .025, c),
              rod("skid", (-.3, .2, .24), (.3, .2, .2), .022, c), rod("skid2", (-.3, .2, -.24), (.3, .2, -.2), .022, c)]
        s += [cylz(f"wheel{i}", z-.035, z+.035, .09, DK, x=x, y=.09, round=.3) for i, (x, z) in enumerate(((-.3, .25), (-.3, -.25), (.3, .21), (.3, -.21)))]
        return s
    steel.append(grp("carts", [grp("cart", basket(), at=[0, .16, 0], repeat=lin(4, 1, 1, .34, 0, 0))], at=[3.9, 0, 4.25]))
    steel.append(bent("cart_rail", [(2.65, .16, 4.7), (2.65, .95, 4.7), (5.25, .95, 4.7), (5.25, .16, 4.7)], .04, ST_L, f=.18))
    # roof: deck with seams, coping, units, hatch
    roof = [bx("deck", -XW+.2, XW-.2, 4.4, 4.52, ZB+.2, ZF-.2, ROOF),
            seam("sheets", [box("s", [0, 4.52, 0], [.025, .1, 8], ROOF_D, repeat=lin(9, 1, 1, 1.3, 0, 0))], .02),
            grp("coping", [bx("o", -XW-.18, XW+.18, 4.98, 5.14, ZB-.18, ZF+.18, ROOF_D, round=.1), bx("i", -XW+.3, XW-.3, 4.8, 5.3, ZB+.3, ZF-.3, ROOF_D, mode="sub")])]
    def unit(x, z):
        return grp("unit", [bx("case", -.65, .65, 4.5, 5.35, -.45, .45, ST, round=.08), cut("lv", [box("l", [0, 4.9, .45], [1.0, .05, .1], DK, repeat=lin(1, 4, 1, 0, .13, 0))]),
                            ring("fan", 5.33, 5.45, .34, .27, DK), cyly("hub", 5.32, 5.42, .09, DK), bx("blade", -.29, .29, 5.32, 5.37, -.035, .035, DK)], at=P(x, 0, z))
    roof += [unit(-4.3, -1.6), unit(-2.4, -1.6), unit(4.4, .3), bx("duct", 1.3, 3.0, 4.5, 4.85, -2.6, -2.0, ST, round=.2), bx("duct_up", 2.5, 3.0, 4.5, 5.25, -2.6, -2.0, ST, round=.15),
             bx("hatch", -.3, .5, 4.5, 4.68, -.9, -.1, ROOF_D, round=.2)]
    # awning: stripes that bulge between their ribs, with a scalloped front
    z0, y0, z1, y1 = 3.12, 3.72, 4.32, 3.12
    ln = math.hypot(z1-z0, y0-y1); ang = math.degrees(math.atan2(y0-y1, z1-z0)); W = .64; n = 20
    canvas = []
    for i, (c, cd) in enumerate(((RED, RED_D), (CW, CW_D))):
        st = [bx("sheet", -W/2, W/2, -.04, .03, -ln/2, ln/2, c),
              S("cylinder", "bulge", [0, 0, 0], [W*.98, ln, .2], c, axis="z"),
              bx("rib", W/2-.03, W/2+.03, -.02, .085, -ln/2, ln/2, cd, round=.6)]
        st = grp("stripe", st, at=P(0, (y0+y1)/2, (z0+z1)/2), rotate=[r5(ang), 0, 0])
        val = grp("valance", [bx("drop", -W/2+.008, W/2-.008, y1-.24, y1+.03, z1-.05, z1+.04, c),
                              S("cylinder", "scallop", P(0, y1-.24, z1-.005), P(W-.016, .09, .26), c, axis="z")])
        canvas.append(grp(f"stripes{i}", [st, val], at=P(-W*n/2+W/2+i*W+W*(n/2-1), 0, 0), repeat=lin(n//2, 1, 1, 2*W, 0, 0)))
    canvas += [rod("front_bar", (-6.45, y1, z1), (6.45, y1, z1), .05, RED_D), rod("top_bar", (-6.45, y0, z0), (6.45, y0, z0), .06, RED_D),
               rod("strut", (6.38, 2.95, 3.1), (6.38, y1, z1), .04, DK, mirror="x"), rod("strut_up", (6.38, y0, z0), (6.38, y1, z1), .04, DK, mirror="x")]
    # the sign: a raised board over the door with a shopping cart in relief
    sign = [bx("post", 1.35, 1.6, 4.3, 5.2, ZF-.25, ZF+.0, DK, mirror="x"),
            rrect("board", 3.5, 2.0, .35, ZF-.14, ZF+.16, RED, at=(0, 5.45, 0)),
            rrect("face", 3.14, 1.66, .24, ZF+.1, ZF+.21, CW, at=(0, 5.45, 0)),
            cart_in_relief("cart", .08, 5.52, ZF+.24, RED_D, 1.0),
            rrect("back_face", 3.0, 1.5, .24, ZF-.19, ZF-.1, CW_D, at=(0, 5.45, 0))]
    layers = [L("Plaster", wall, .95), L("Steel_roof", roof, .5, .4), L("Clear_glass", glass, .08), L("Clear_glass_door_l", gl_l, .08), L("Clear_glass_door_r", gl_r, .08),
              L("Steel", steel, .4, .5), L("Steel_door_l", st_l, .4, .5), L("Steel_door_r", st_r, .4, .5), L("Canvas", canvas, .95), L("Plastic_sign", sign, .4)]
    parts = {f"door_{s}": {"layers": [f"Clear_glass_door_{s}", f"Steel_door_{s}"], "joint": "slide", "pivot": [x, 1.4, ZF], "axis": [a, 0, 0]} for s, x, a in (("l", .41, 1), ("r", -.41, -1))}
    return ("Supermarket, 14 m: plaster block with parapet, sliding glass doors, two big windows, red and white folded awning with scallops, a raised board with a cart in relief, a row of nested carts, loading shutter and back door, roof units.",
            tg("supermarket", {"Plaster": "plaster", "Steel_roof": "steel", "Clear_glass": "clear_glass", "Clear_glass_door_l": "clear_glass", "Clear_glass_door_r": "clear_glass",
                               "Steel": "steel", "Steel_door_l": "steel", "Steel_door_r": "steel", "Canvas": "canvas", "Plastic_sign": "plastic"}, parts, hollow=("Plaster",)), layers)

# ====================================================================== LIGHTHOUSE
@design("everyday/architecture/buildings/lighthouse")
def lighthouse():
    WH, WH_D, RED, RED_D, RED_L = "#eeebe2", "#c9c5b8", "#c4342a", "#92251f", "#d84a38"
    RK = ["#7d7870", "#8b857b", "#6e6a63", "#948e83"]; DK, DK_L, ST = "#2f333a", "#4a505a", "#c2c8cf"
    Y0, Y1, R0, R1 = 1.55, 10.9, 2.15, 1.42
    R = lambda y: R0+(R1-R0)*(y-Y0)/(Y1-Y0)
    def taper(n, y0, y1, c, d=0.0): return lathe(n, P(0, (y0+y1)/2, 0), [P(R(y0)+d, -(y1-y0)/2), P(R(y1)+d, (y1-y0)/2)], c)
    conc = [taper("tower", Y0, Y1, WH), taper("band1", 3.55, 5.45, RED, .03), taper("band2", 7.35, 9.25, RED, .03),
            lathe("foot", P(0, 1.55, 0), [P(2.55, -.55), P(2.55, .1), P(2.3, .24), P(2.18, .5)], WH_D)]
    for i, y in enumerate((3.55, 5.45, 7.35, 9.25)): conc.append(ring(f"lip{i}", y-.05, y+.05, R(y)+.07, R(y)-.1, WH_D if i % 2 else WH_D))
    conc += [lathe("neck", P(0, 11.0, 0), [P(R1, -.3), P(R1+.12, -.05), P(R1+.45, .14)], WH),
             cyly("deck", 11.12, 11.36, 2.12, WH_D, round=.1),
             grp("bracket", [poly("b", [(1.3, 10.35), (1.45, 10.35), (2.02, 11.14), (1.3, 11.14)], "zy", WH_D, x=(-.09, .09))], repeat=lin(1, 1, 1))]
    conc[-1] = grp("brackets", [grp("turn", [poly("b", [(1.3, 10.2), (1.46, 10.2), (2.02, 11.15), (1.3, 11.15)], "zy", WH_D, x=(-.09, .09))], at=[0, 0, -1.45], rotate=[0, 0, 0])], repeat=lin(1, 1, 1))
    conc[-1] = grp("brackets", [rod("strut", (0, 10.35, R(10.35)-.02), (0, 11.12, 1.98), .1, WH_D, rd=.15), bx("cap", -.14, .14, 11.0, 11.14, 1.25, 2.04, WH_D),
                                bx("corbel", -.13, .13, 10.15, 10.45, R(10.3)-.12, R(10.3)+.14, WH_D, round=.3)], repeat=rad(12, 0, "y"))
    conc += [cyly("drum", 11.36, 12.02, 1.28, RED, round=.04), ring("drum_lip", 11.96, 12.1, 1.38, 1.0, RED_D)]
    # little arched windows that wind up the tower
    wins = [(2.9, 62), (4.6, 150), (6.3, -122), (8.1, -34), (9.95, 40), (4.6, -40), (8.1, 150)]
    steel, glass = [], []
    for i, (y, a) in enumerate(wins):
        r = R(y)+.02
        def at(n, kids): return grp(n, [grp("out", kids, at=[0, 0, r5(r)])], at=P(0, y, 0), rotate=[0, a, 0])
        conc.append(cut(f"hole{i}", [at("h", [bx("h", -.22, .22, -.36, .2, -.22, .3, DK), cylz("top", -.22, .3, .22, DK, y=.2)])]))
        conc.append(at(f"surround{i}", [ring("arch", -.09, .07, .33, .22, WH_D) | {"at": [0, .2, 0], "rotate": [90, 0, 0]}]) if False else at(f"surround{i}", [
            grp("hood", [cylz("o", -.12, .08, .34, WH_D), cylz("i", -.5, .5, .22, WH_D, mode="sub"), bx("half", -.5, .5, -.6, 0, -.5, .5, WH_D, mode="sub")], at=[0, .2, 0]),
            bx("jamb", .22, .32, -.36, .2, -.12, .07, WH_D, mirror="x"), bx("sill", -.38, .38, -.5, -.36, -.12, .14, WH_D, round=.15)]))
        steel.append(at(f"mull{i}", [bx("v", -.025, .025, -.36, .4, -.17, -.09, WH), bx("t", -.22, .22, .0, .05, -.17, -.09, WH)]))
        glass.append(at(f"pane{i}", [bx("p", -.23, .23, -.37, .2, -.2, -.14, "#4f7c97"), cylz("pt", -.2, -.14, .23, "#4f7c97", y=.2)]))
    # door with a surround and steps
    zd = R(2.0)
    conc += [bx("porch", -.82, .82, 1.45, 3.45, zd-.45, zd+.14, WH_D, round=.03),
             grp("pediment", [poly("p", [(-.98, 3.42), (.98, 3.42), (0, 3.95)], "xy", RED, depth=(zd-.45, zd+.24))]),
             cut("door_hole", [bx("h", -.56, .56, 1.6, 3.12, zd-.18, zd+.6, DK)])]
    door = [bx("leaf", -.54, .54, 1.62, 3.1, zd-.1, zd+.04, "#b8322a"),
            seam("planks", [box("g", [0, 2.35, zd+.04], [.02, 1.6, .06], RED_D, repeat=lin(3, 1, 1, .27, 0, 0))], .018),
            bx("strap", -.54, .2, 1.9, 2.0, zd+.02, zd+.075, DK), bx("strap2", -.54, .2, 2.72, 2.82, zd+.02, zd+.075, DK),
            cylz("knob", zd+.02, zd+.13, .065, "#d8b04a", x=.33, y=2.3, round=.5)]
    steel += [cylz("lamp_arm", zd+.05, zd+.2, .05, DK, y=3.28),
              bent("rail_r", [(.72, 1.55, zd+.12), (.72, 2.45, zd+.12), (.72, 1.5, zd+1.55), (.72, .7, zd+1.55)], .07, DK, f=.12),
              bent("rail_l", [(-.72, 1.55, zd+.12), (-.72, 2.45, zd+.12), (-.72, 1.5, zd+1.55), (-.72, .7, zd+1.55)], .07, DK, f=.12)]
    stone = []
    # rocks: big faceted blocks, a flat ring under the tower
    rnd = random.Random(7)
    def rock(n, x, y, z, sx, sy, sz, ry, c, tx=0, tz=0):
        kids = [box("b", [0, 0, 0], P(sx, sy, sz), c)]
        for k in range(6):
            a = k*60+rnd.uniform(-20, 20); el = rnd.uniform(.3, .85); nx, ny, nz = cs(a)*math.cos(el), math.sin(el), sn(a)*math.cos(el)
            d = .36*math.hypot(sx*nx, sy*ny, sz*nz)*1.12+.02
            kids.append(plane(f"f{k}", (nx, ny, nz), (nx*d*1.25, ny*d*1.25, nz*d*1.25), c, 3*max(sx, sy, sz)))
        return grp(n, kids, at=P(x, y, z), rotate=[r5(tx), r5(ry), r5(tz)])
    stone.append(S("polygon", "shelf", [0, .55, 0], [6.0, 1.1, 6.0], RK[2], points=9))
    for i in range(10):
        a = i*36+rnd.uniform(-8, 8); d = 2.75+rnd.uniform(-.15, .2); h = rnd.uniform(1.3, 2.3) if abs(((a+180) % 360)-180-90) > 30 else 1.0
        sx, sz = rnd.uniform(1.6, 2.4), rnd.uniform(1.4, 2.0)
        stone.append(rock(f"rock{i}", d*cs(a), h*.3, d*sn(a), sx, h, sz, -a+rnd.uniform(-25, 25), RK[i % 4], rnd.uniform(-9, 9), rnd.uniform(-9, 9)))
    for i, a in enumerate((20, 140, 205, 318)):
        stone.append(rock(f"small{i}", 3.45*cs(a), .25, 3.45*sn(a), .9, .8, .8, rnd.uniform(0, 90), RK[(i+1) % 4], rnd.uniform(-15, 15)))
    stone.append(bx("ground", -6, 6, -3, 0, -6, 6, RK[2], mode="sub"))
    stone.append(cut("path_cut", [bx("h", -1.0, 1.0, 1.55, 3.5, zd+.05, 4.8, RK[0])]))
    stone += [bx(f"step{i}", -.8, .8, 0, 1.6-.23*i, zd-.1+.34*i, zd+.34*(i+1), "#aaa499" if i % 2 else "#bcb6aa", round=.02) for i in range(6)]
    # gallery rail
    steel += [grp("posts", [rod("post", (0, 11.34, 2.0), (0, 12.12, 2.0), .045, DK), ball("knob", [0, 12.14, 2.0], .12, DK)], repeat=rad(20, 0, "y")),
              torus("rail", (0, 12.08, 0), 2.0, .055, DK), torus("rail_mid", (0, 11.72, 0), 2.0, .035, DK)]
    # lantern room: sill, mullions, head
    n = 10
    steel += [ring("sill", 12.06, 12.2, 1.24, .9, DK), grp("mullion", [bx("m", -.045, .045, 12.12, 13.55, 1.1, 1.22, DK)], at=[0, 0, 0], repeat=rad(n, 0, "y")),
              ring("mid_rail", 12.5, 12.57, 1.2, 1.1, DK), ring("head", 13.5, 13.7, 1.3, .9, DK), cyly("lens_stem", 11.9, 12.4, .22, "#b58a3a")]
    for i in range(n):
        a = (i+.5)*360/n
        front = abs((a+180) % 360-180) < 75
        h0, h1 = (13.16, 13.52) if front else (12.14, 13.52)
        glass.append(grp(f"lantern_pane{i}", [bx("p", -.36, .36, h0, h1, 1.1, 1.15, "#9cc4d6")], rotate=[0, r5(a), 0]))
        if front: glass.append(grp(f"low_pane{i}", [bx("p", -.36, .36, 12.16, 12.52, 1.1, 1.15, "#9cc4d6")], rotate=[0, r5(a), 0]))
    lamp = [lathe("lens", P(0, 12.85, 0), [P(.0, -.5), P(.34, -.44), P(.52, -.22), P(.56, 0), P(.52, .22), P(.34, .44), P(.0, .52)], "#ffe79a"),
            grp("prisms", [ring("p", -.035, .035, .66, .4, "#ffd24a")], at=[0, 12.85, 0], repeat=lin(1, 5, 1, 0, .17, 0))]
    # ribbed dome, ventilator, vane
    steel += [ring("eave", 13.66, 13.82, 1.5, .5, RED_D, rd=.2),
              lathe("dome", P(0, 14.3, 0), [P(1.42, -.52), P(1.3, -.22), P(1.02, .08), P(.66, .3), P(.3, .44), P(.22, .52)], RED),
              grp("rib", [sweep("r", [(0, 13.8, 1.42, .06), (0, 14.1, 1.29, .055), (0, 14.4, 1.0, .05), (0, 14.62, .64, .045), (0, 14.77, .28, .04)], RED_D)], repeat=rad(10, 0, "y")),
              cyly("vent", 14.76, 15.08, .3, RED_D, round=.1), ball("cap", [0, 15.12, 0], [.66, .34, .66], RED),
              cyly("spindle", 15.2, 15.95, .045, DK), ball("orb", [0, 15.45, 0], .24, "#d8b04a"),
              bx("vane", -.6, .55, 15.74, 15.8, -.035, .035, DK),
              grp("arrow", [poly("head", [(.5, 15.6), (.85, 15.77), (.5, 15.94)], "xy", DK, depth=(-.04, .04)), poly("tail", [(-.82, 15.6), (-.5, 15.64), (-.34, 15.77), (-.5, 15.9), (-.82, 15.94), (-.66, 15.77)][:5], "xy", DK, depth=(-.04, .04))])]
    layers = [L("Concrete", conc, .9), L("Stone", stone, .95), L("Wood_door", door, .7), L("Steel", steel, .4, .4), L("Lamp", lamp, .3), L("Clear_glass", glass, .08)]
    parts = {"door": hinge(["Wood_door"], (-.54, 2.36, zd-.03))}
    return ("Lighthouse, 16 m: tapering white tower with two red bands and proud lips, gallery on twelve brackets with a rail, lantern room with mullions, panes and a lens, ribbed red dome with vane, porch door with steps and rails, arched windows winding up, faceted rocks.",
            tg("lighthouse", {"Concrete": "concrete", "Stone": "stone", "Wood_door": "wood", "Steel": "steel", "Lamp": "lamp", "Clear_glass": "clear_glass"}, parts, hollow=("Concrete",)), layers)

# ====================================================================== SUBMARINE
@design("vehicles/props/vehicles/submarine")
def submarine():
    YE, YE_D, YE_L = "#efb81c", "#b9860c", "#f8ca40"
    BR, BR_D, BR_L, GL = "#c99b45", "#8f6b28", "#e3bd6a", "#3f7391"
    DK = "#3b4048"
    CY = .98
    prof = [(0, -2.02), (.17, -1.98), (.32, -1.75), (.55, -1.25), (.7, -.7), (.74, 0), (.74, .8), (.72, 1.25), (.64, 1.62), (.48, 1.9), (.26, 2.06), (0, 2.12)]
    def rz(z):
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z0 <= z <= z1: return r0+(r1-r0)*(z-z0)/(z1-z0)
        return 0
    hull = [lathe("hull", P(0, CY, 0), [P(r, z) for r, z in prof], YE, rotate=[90, 0, 0])]
    def band(i, z, d=.022, w=.05):
        return lathe(f"band{i}", P(0, CY, z), [P(rz(z-w)-.03, -w-.01), P(rz(z-w)+d, -w), P(rz(z)+d+.004, 0), P(rz(z+w)+d, w), P(rz(z+w)-.03, w+.01)], YE_D, rotate=[90, 0, 0])
    zs = (-1.42, -.62, .28, 1.3)
    hull += [band(i, z) for i, z in enumerate(zs)]
    brass, glass = [], []
    for i, z in enumerate(zs):
        r = rz(z)+.026
        brass.append(grp(f"rivets{i}", [ball("rv", [0, 0, 0], .045, BR_D)], at=P(0, CY, z), repeat=rad(18, r5(r), "z")))
    hull += [seam("keel_line", [bx("l", -1, 1, CY-.012, CY+.012, -1.9, 1.95, YE_D)], .012)]
    # portholes: a boss on the hull, a bolted brass ring, set in glass
    for i, z in enumerate((-.17, .78)):
        x = rz(z)
        hull += [cylx(f"boss{i}", x-.14, x+.012, .27, YE_D, y=CY+.08, z=z, mirror="x"), cylx(f"port_hole{i}", x-.05, x+.2, .17, DK, y=CY+.08, z=z, mode="sub", mirror="x")]
        brass.append(grp(f"port{i}", [torus("ring", (0, 0, 0), .2, .05, BR, rotate=[0, 0, -90]),
                                      grp("bolts", [ball("b", [.04, 0, 0], .042, BR_L)], repeat=rad(8, .2, "x")),
                                      bx("cross", -.05, -.02, -.18, .18, -.016, .016, BR_D)], at=P(x+.012, CY+.08, z), mirror="x"))
        glass.append(cylx(f"pane{i}", x-.06, x-.025, .18, GL, y=CY+.08, z=z, mirror="x"))
        glass.append(grp(f"glint{i}", [box("g", [0, 0, 0], [.012, .16, .035], "#bfe0ee", rotate=[40, 0, 0])], at=P(x-.022, CY+.14, z+.04), mirror="x"))
    # nose window
    hull += [cylz("nose_boss", 1.8, 2.11, .3, YE_D, y=CY), cylz("nose_hole", 2.04, 2.4, .2, DK, y=CY, mode="sub")]
    brass += [torus("nose_ring", (0, CY, 2.11), .24, .055, BR, axis="y") if False else torus("nose_ring", (0, CY, 2.11), .24, .055, BR, rotate=[90, 0, 0]),
              grp("nose_bolts", [ball("b", [0, 0, 0], .044, BR_L)], at=P(0, CY, 2.155), repeat=rad(10, .24, "z"))]
    glass += [ball("nose_pane", [0, CY, 2.04], [.42, .42, .14], GL), grp("nose_glint", [box("g", [0, 0, 0], [.03, .18, .02], "#bfe0ee", rotate=[0, 0, -40])], at=[-.06, CY+.06, 2.115])]
    # conning tower
    def oval_prism(n, hw, hl, y0, y1, c, zc=.12, **k):
        return grp(n, [bx("mid", -hw, hw, y0, y1, zc-hl+hw, zc+hl-hw, c), cyly("front", y0, y1, hw, c, z=zc+hl-hw), cyly("rear", y0, y1, hw, c, z=zc-hl+hw)], **k)
    hull += [oval_prism("tower_foot", .41, .72, CY+.45, CY+.8, YE_D), oval_prism("tower", .34, .65, CY+.5, CY+1.34, YE), oval_prism("tower_lip", .39, .7, CY+1.29, CY+1.4, YE_D),
             oval_prism("well", .27, .57, CY+1.3, CY+1.6, YE_D, mode="sub")]
    brass += [grp("tower_port", [torus("ring", (0, 0, 0), .11, .03, BR, rotate=[0, 0, -90])], at=P(.345, CY+1.02, .3), mirror="x"),
              grp("tower_port_b", [torus("ring", (0, 0, 0), .11, .03, BR, rotate=[0, 0, -90])], at=P(.345, CY+1.02, -.08), mirror="x")]
    glass += [cylx("tp", .32, .352, .1, GL, y=CY+1.02, z=.3, mirror="x"), cylx("tp2", .32, .352, .1, GL, y=CY+1.02, z=-.08, mirror="x")]
    top = CY+1.34
    rail_pts = []
    for k in range(9): a = 180*k/8; rail_pts.append((.31*cs(a), top+.34, .43+.31*sn(a)))
    for k in range(9): a = 180+180*k/8; rail_pts.append((.31*cs(a), top+.34, -.19+.31*sn(a)))
    rail_pts.append(rail_pts[0])
    brass += [path("rail", rail_pts, .028, BR),
              *[rod(f"stanch{i}", (x, top, z), (x, top+.34, z), .025, BR, mirror="x") for i, (x, z) in enumerate(((.31, .43), (.31, .12), (.31, -.19)))],
              rod("stanch_f", (0, top, .74), (0, top+.34, .74), .025, BR), rod("stanch_r", (0, top, -.5), (0, top+.34, -.5), .025, BR),
              cyly("hatch", top-.04, top+.08, .2, BR_D, z=-.1, round=.25), cyly("hatch_dome", top+.06, top+.12, .13, BR, z=-.1, round=.4),
              torus("hatch_wheel", (0, top+.19, -.1), .11, .022, BR_L), rod("spoke", (-.11, top+.19, -.1), (.11, top+.19, -.1), .018, BR_L), rod("spoke2", (0, top+.19, -.21), (0, top+.19, .01), .018, BR_L),
              rod("hatch_stem", (0, top+.08, -.1), (0, top+.19, -.1), .03, BR_D),
              cyly("peri_base", top-.05, top+.22, .09, BR_D, z=.34, round=.1), cyly("peri", top+.2, top+.82, .055, BR, z=.34),
              rod("peri_head", (0, top+.82, .3), (0, top+.82, .52), .085, BR, rd=.3), cylz("peri_eye", .5, .55, .06, GL, y=top+.82),
              cyly("snorkel", top-.05, top+.55, .035, BR_D, z=-.36, x=.12), ball("snork_tip", [.12, top+.55, -.36], .1, BR)]
    # fins with their hinges
    def fin(n, pts, plane_, c, t=.045):
        if plane_ == "zy": return poly(n, pts, "zy", c, x=(-t, t))
        return grp(n, [poly("f", [(u, v) for u, v in pts], "zy", c, x=(-t, t))], rotate=[0, 0, 90])
    hull += [grp("fin_top", [poly("f", [(-1.95, CY+.1), (-1.45, CY+.1), (-1.62, CY+.86), (-1.95, CY+.86)][::1], "zy", YE, x=(-.045, .045))]),
             poly("fin_low", [(-1.9, CY-.72), (-1.6, CY-.72), (-1.42, CY-.1), (-1.95, CY-.1)], "zy", YE, x=(-.045, .045)),
             grp("fin_side", [poly("f", [(-1.95, .12), (-1.42, .12), (-1.62, .86), (-1.95, .86)], "zy", YE, x=(-.045, .045))], at=[0, CY, 0], rotate=[0, 0, -90], mirror="x"),
             grp("bow_plane", [poly("f", [(.9, .3), (1.5, .3), (1.28, 1.0), (1.0, 1.0)], "zy", YE_D, x=(-.04, .04))], at=[0, CY-.2, 0], rotate=[0, 0, -90], mirror="x")]
    brass += [cyly("hinge_top", CY+.34, CY+.8, .035, BR_D, z=-1.96), cylx("hinge_side", .36, .82, .035, BR_D, y=CY, z=-1.96, mirror="x"), cyly("hinge_low", CY-.68, CY-.34, .035, BR_D, z=-1.92),
              bx("tab", -.06, .06, CY+.5, CY+.62, -1.97, -1.86, BR_D), cylx("plane_pin", .66, .76, .08, BR, y=CY-.2, z=1.2, mirror="x", round=.3)]
    # propeller in its guard
    PZ = -2.22
    hull += [rod("shaft_cone", (0, CY, -2.0), (0, CY, -2.14), .085, DK)]
    brass += [torus("guard", (0, CY, PZ), .5, .045, BR_D, rotate=[90, 0, 0]),
              *[rod(f"strut{i}", (.2*cs(a), CY+.2*sn(a), -1.8), (.5*cs(a), CY+.5*sn(a), PZ), .032, BR_D) for i, a in enumerate((45, 135, 225, 315))]]
    blades = grp("blade", [grp("twist", [ball("b", [0, .24, 0], [.3, .44, .055], BR_L)], rotate=[0, 32, 0])], repeat=rad(4, 0, "z"))
    prop = [blades, cylz("hub", -.14, .12, .085, BR, round=.2), lathe("nose", [0, 0, -.19], [[0, -.1], [.05, -.06], [.08, .06]], BR, rotate=[90, 0, 0])]
    prop = [grp("prop", prop, at=[0, CY, PZ])]
    # two cradle skids it stands on
    hull += [grp("saddle", [bx("s", -.5, .5, 0, .55, -.09, .09, DK, round=.15), cylz("hug", -.3, .3, .74, DK, y=CY, mode="sub")], at=[0, 0, z]) for z in (-.3, 1.0)]
    hull += [bx("runner", .32, .46, 0, .09, -.55, 1.25, DK, round=.3, mirror="x")]
    layers = [L("Steel", hull, .35, .4), L("Brass", brass, .3, .9), L("Clear_glass", glass, .05), L("Brass_prop", prop, .3, .9)]
    return ("Yellow submarine, 4.4 m: one lathe hull with four proud riveted bands, two portholes a side and a nose window, conning tower with rail, hatch wheel, periscope and snorkel, hinged tail fins and bow planes, propeller in a braced guard, cradle.",
            tg("submarine", {"Steel": {"material": "steel", "finish": ["painted"]}, "Brass": "brass", "Clear_glass": "clear_glass", "Brass_prop": "brass"},
               {"propeller": spin(["Brass_prop"], (0, CY, PZ), (0, 0, 1))}, hollow=("Steel",)), layers)

# ====================================================================== SNOWMOBILE
@design("vehicles/props/vehicles/snowmobile")
def snowmobile():
    RED, RED_D, RED_L = "#cf2b22", "#981b16", "#e4463a"
    BLUE, BLUE_D = "#1f68c4", "#154a8c"
    SIL, SIL_D, DK, DK_D = "#c3c9d1", "#878f9a", "#32363d", "#191b1f"
    RB, RB_L, SEAT, SEAT_L, LAMP = "#222428", "#33363b", "#232529", "#3a3d43", "#fff4c4"
    def side(n, pts, hw, c, **k): return poly(n, pts, "zy", c, x=(-hw, hw), **k)
    # ---- hood: side outline, narrowed to a nose in plan view, its shoulders rounded
    hood_pts = [(.18, .42), (1.0, .42), (1.32, .55), (1.3, .68), (.85, .9), (.45, 1.0), (.18, .98)]
    def plan(n, pts, y0, y1, c, **k):
        return grp(n, [poly("p", pts, "xy", c, depth=(y0, y1))], rotate=[90, 0, 0], **k)   # pts (x, z)
    hood = grp("hood", [side("s", hood_pts, .5, RED),
                        inter(grp("plan", [poly("p", [(-.46, .1), (.46, .1), (.48, .7), (.2, 1.36), (-.2, 1.36), (-.48, .7)], "xy", RED, depth=(-1.3, .1))], rotate=[90, 0, 0])),
                        inter(S("cylinder", "dome", [0, .35, .7], [1.16, 2.4, 1.42], RED, axis="z"))])
    pl = [hood,
          cut("vents", [grp("v", [box("slot", [0, 0, 0], [.035, .06, .26], DK_D, rotate=[0, 0, 0])], at=[.19, .95, .66], repeat=lin(3, 1, 1, .08, 0, 0), rotate=[24, 0, 0], mirror="x")]),
          cut("side_vents", [grp("v", [box("slot", [0, 0, 0], [.3, .035, .28], DK_D, rotate=[35, 0, 0])], at=[.44, .66, .62], repeat=lin(1, 1, 3, 0, 0, .13), mirror="x")]),
          seam("hood_line", [box("l", [0, .72, .75], [1.3, .016, 1.3], RED_D, rotate=[12, 0, 0])], .02),
          side("belly", [(.05, .3), (.95, .3), (1.22, .5), (.9, .56), (.05, .56)], .36, DK),
          side("nose_trim", [(1.14, .46), (1.34, .53), (1.34, .59), (1.14, .56)], .17, DK),
          # side panels and the cowl behind the hood
          side("flank", [(-.3, .42), (.32, .42), (.3, .86), (-.02, .8), (-.3, .62)], .4, RED),
          cut("flank_vent", [grp("v", [box("slot", [0, 0, 0], [.3, .035, .34], DK_D, rotate=[-40, 0, 0])], at=[.41, .6, -.02], repeat=lin(1, 1, 2, 0, 0, .15), mirror="x")]),
          side("console", [(.08, .7), (.45, .8), (.42, 1.04), (.2, 1.06)], .24, DK),
          # tunnel over the track
          side("tunnel", [(-1.55, .5), (.1, .42), (.1, .72), (-1.4, .68), (-1.55, .62)], .31, SIL),
          cut("tunnel_inside", [bx("h", -.25, .25, .2, .56, -1.62, -.02, DK)]),
          bx("running_board", .28, .55, .36, .42, -.92, .34, DK, round=.3, mirror="x"),
          cut("board_grip", [box("g", [.43, .42, -.29], [.18, .03, .04], DK_D, repeat=lin(1, 1, 9, 0, 0, .12), mirror="x")]),
          bent("toe", [(.5, .39, .26), (.52, .55, .46), (.36, .66, .55)], .032, DK, f=.1, mirror="x"),
          side("trim_line", [(-1.5, .6), (-.35, .62), (-.3, .68), (-1.45, .68)], .318, RED),
          side("snow_flap", [(-1.66, .24), (-1.6, .24), (-1.5, .62), (-1.56, .62)], .26, DK_D),
          bx("rack_end", -.27, .27, .66, .72, -1.58, -1.44, DK, round=.3)]
    # ---- the skis: blade, keel, turned up tip, loop, saddle
    SX = .46
    def ski(n):
        return grp(n, [bx("blade", -.085, .085, .045, .1, .5, 1.45, BLUE, round=.25),
                       bx("keel", -.022, .022, .0, .06, .55, 1.4, SIL_D, round=.2),
                       bx("rail", .058, .086, .08, .125, .55, 1.4, BLUE_D, round=.4, mirror="x"),
                       side("tip", [(1.42, .045), (1.62, .13), (1.74, .26), (1.69, .29), (1.58, .19), (1.42, .1)][:3]+[(1.69, .29), (1.6, .2)], .085, BLUE) if False else
                       rod("tip_a", (0, .073, 1.42), (0, .1, 1.56), .028, BLUE),
                       grp("tip_b", [bx("t", -.085, .085, -.027, .027, -.09, .09, BLUE, round=.35)], at=[0, .095, 1.51], rotate=[-18, 0, 0]),
                       grp("tip_c", [bx("t", -.08, .08, -.027, .027, -.08, .08, BLUE, round=.35)], at=[0, .165, 1.635], rotate=[-40, 0, 0]),
                       grp("tip_d", [bx("t", -.07, .07, -.026, .026, -.07, .07, BLUE, round=.45)], at=[0, .262, 1.718], rotate=[-58, 0, 0]),
                       grp("heel", [bx("t", -.085, .085, -.026, .026, -.08, .06, BLUE, round=.35)], at=[0, .09, .47], rotate=[18, 0, 0]),
                       bent("loop", [(0, .11, 1.38), (0, .28, 1.5), (0, .29, 1.7)], .022, RED, f=.09),
                       side("saddle", [(.82, .09), (1.1, .09), (1.02, .2), (.9, .2)], .06, DK)], at=[SX, 0, 0], mirror="x")
    pl.append(ski("ski"))
    st = [# front suspension: spindle, two arms, coil over shock
          rod("spindle", (SX, .16, .96), (SX-.03, .46, .9), .045, DK, mirror="x"),
          rod("arm_low", (.2, .34, .98), (SX, .22, .96), .028, SIL, mirror="x"), rod("arm_low2", (.2, .34, .7), (SX, .22, .96), .028, SIL, mirror="x"),
          rod("arm_up", (.2, .5, .94), (SX-.03, .44, .9), .028, SIL, mirror="x"), rod("arm_up2", (.2, .5, .68), (SX-.03, .44, .9), .028, SIL, mirror="x"),
          rod("shock", (.4, .26, 1.0), (.24, .66, .96), .028, SIL, mirror="x"),
          grp("coil", [torus("c", (0, 0, 0), .05, .014, SIL_D)], at=[.32, .47, .98], rotate=[0, 0, 22], repeat=lin(1, 5, 1, 0, .05, 0), mirror="x"),
          # skid rails and struts inside the track
          rod("rail", (.14, .12, -1.3), (.14, .12, -.25), .03, SIL_D, mirror="x"), rod("strut_f", (.14, .12, -.45), (.14, .5, -.2), .032, DK, mirror="x"),
          rod("strut_r", (.14, .12, -1.0), (.14, .52, -1.25), .032, DK, mirror="x")]
    def whl(n, z, y, r):
        return grp(n, [cylx("tyre", -.035, .035, r, RB_L, round=.2), cylx("rim", -.045, .045, r*.68, SIL, round=.2), cylx("dish", .025, .1, r*.5, SIL_D, mode="sub"), cylx("hub", -.06, .06, r*.22, DK, round=.3),
                       grp("holes", [cylx("h", -.2, .2, r*.12, DK_D)], repeat=rad(5, r5(r*.4), "x"), mode="sub")], at=P(.14, y, z), mirror="x")
    st += [whl("idler", -1.32, .25, .17), whl("mid", -.86, .16, .1), whl("mid2", -.58, .16, .1), whl("drive", -.16, .31, .13),
           cylx("axle_r", -.15, .15, .03, DK, y=.25, z=-1.32), cylx("axle_f", -.3, .3, .035, DK, y=.31, z=-.16),
           # handlebar on its riser
           rod("riser", (0, .98, .34), (0, 1.14, .22), .05, DK, rd=.2),
           bent("bar", [(-.46, 1.17, .12), (-.3, 1.19, .2), (-.14, 1.15, .23), (.14, 1.15, .23), (.3, 1.19, .2), (.46, 1.17, .12)], .024, SIL_D, f=.07),
           rod("grip", (.34, 1.185, .175), (.5, 1.165, .1), .038, DK_D, mirror="x"),
           rod("lever", (.3, 1.2, .25), (.46, 1.18, .19), .016, SIL, mirror="x"),
           bx("pad", -.1, .1, 1.12, 1.2, .18, .28, DK, round=.4),
           bent("grab", [(.27, .7, -1.28), (.31, .84, -1.4), (.29, .72, -1.56)], .026, SIL_D, f=.08, mirror="x"),
           rod("grab_cross", (-.3, .82, -1.42), (.3, .82, -1.42), .024, SIL_D),
           bent("bumper", [(-.3, .5, 1.08), (-.2, .46, 1.38), (.2, .46, 1.38), (.3, .5, 1.08)], .028, DK, f=.12),
           cylx("muffler_tip", .34, .44, .055, SIL_D, y=.36, z=.3)]
    # ---- track: a band round the wheels with cleats
    def stadium(n, z0, r0, z1, r1, y0, y1, hw, grow, c):
        """Convex loop outline round two wheels (side view)."""
        return grp(n, [cylx("rear", -hw, hw, r0+grow, c, y=y0, z=z0), cylx("front", -hw, hw, r1+grow, c, y=y1, z=z1),
                       poly("mid", [(z0, y0-r0-grow), (z1, y1-r1-grow), (z1, y1+r1+grow), (z0, y0+r0+grow)], "zy", c, x=(-hw, hw))])
    Z0, R0_, Y0 = -1.32, .2, .235; Z1, R1_, Y1 = -.16, .155, .31
    trk = [stadium("outer", Z0, R0_, Z1, R1_, Y0, Y1, .24, .02, RB), stadium("inner", Z0, R0_, Z1, R1_, Y0, Y1, .5, -.03, RB_L) | {"mode": "sub"}]
    trk += [grp("window", [cylx("h", -.02, .02, .001, RB)])][:0]
    def cleats(n, p0, p1, m):
        (z0, y0), (z1, y1) = p0, p1
        ang = math.degrees(math.atan2(y1-y0, z1-z0))
        return [grp(f"{n}{i}", [bx("c", -.245, .245, -.022, .022, -.025, .025, RB_L, round=.2)], at=P(0, y0+(y1-y0)*(i+.5)/m, z0+(z1-z0)*(i+.5)/m), rotate=[r5(-ang), 0, 0]) for i in range(m)]
    lo0, lo1 = (Z0, Y0-R0_-.022), (Z1, Y1-R1_-.022); hi0, hi1 = (Z0, Y0+R0_+.022), (Z1, Y1+R1_+.022)
    trk += cleats("low", lo0, lo1, 9) + cleats("high", hi0, hi1, 9)
    for n_, z, y, r, a0, a1 in (("re", Z0, Y0, R0_+.022, 105, 255), ("fe", Z1, Y1, R1_+.022, -75, 75)):
        for i in range(5):
            a = math.radians(a0+(a1-a0)*i/4)
            trk.append(grp(f"{n_}{i}", [bx("c", -.245, .245, -.022, .022, -.025, .025, RB_L, round=.2)], at=P(0, y+r*math.sin(a), z+r*math.cos(a)), rotate=[r5(math.degrees(a)*-1+90), 0, 0]))
    trk.append(seam("tread_line", [bx("l", .08, .1, -.1, .8, -1.7, .1, DK_D, mirror="x")], .012))
    # ---- seat: stepped, the passenger part higher
    seat = [side("base", [(-1.42, .66), (.06, .7), (.06, .8), (-1.42, .8)], .23, DK),
            side("cushion", [(-.82, .76), (.02, .76), (.14, .98), (-.02, .99), (-.2, .9), (-.66, .9)][:4][::1] if False else [(-.8, .78), (.04, .78), (.14, .98), (-.1, .9), (-.66, .9)][:3]+[(-.05, .94), (-.8, .92)], .17, SEAT),
            grp("front_pad", [bx("p", -.18, .18, .77, .92, -.82, .04, SEAT, round=.55)]),
            grp("rear_pad", [bx("p", -.2, .2, .8, 1.04, -1.4, -.72, SEAT, round=.45)]),
            seam("stitch", [bx("s", -.4, .4, .6, 1.3, -.73, -.715, SEAT_L)], .016),
            side("seat_trim", [(-1.36, .76), (-.1, .76), (-.3, .82), (-1.36, .84)], .236, RED_D)]
    # ---- windscreen: a curved shell raked back, and lamps
    wind = [cyl("o", [0, 0, 0], .36, .42, "#a9d0e2"), cyl("i", [0, 0, -.012], .342, .7, "#a9d0e2", mode="sub"), bx("front_only", -.5, .5, -1, 1, .14, .6, "#a9d0e2", mode="intersect"),
            inter(S("cylinder", "outline", [0, -.2, .28], [.62, .9, .74], "#a9d0e2", axis="z"))]
    glass = [grp("screen", wind, at=[0, 1.13, .14], rotate=[-38, 0, 0])]
    pl.append(grp("screen_base", [cyl("o", [0, 0, 0], .375, .09, DK), cyl("i", [0, 0, -.02], .325, .3, DK, mode="sub"), bx("front", -.5, .5, -1, 1, .14, .6, DK, mode="intersect")], at=[0, .965, .26], rotate=[-20, 0, 0]))
    pl.append(bx("mirror_stalk", .28, .48, .98, 1.02, .36, .42, DK, mirror="x", round=.3))
    pl.append(bx("mirror", .42, .56, .97, 1.08, .34, .4, RED, mirror="x", round=.4))
    lamp = [grp("head", [ball("lens", [0, 0, 0], [.21, .055, .08], LAMP, rotate=[0, 28, 14])], at=[.12, .73, 1.22], mirror="x"),
            bx("tail", -.14, .14, .68, .74, -1.6, -1.56, "#e0342a", round=.3),
            bx("indicator", .29, .33, .64, .7, -1.45, -1.33, "#ffa21e", round=.3, mirror="x")]
    pl.append(cut("lamp_wells", [grp("w", [ball("h", [0, 0, 0], [.25, .1, .15], DK_D, rotate=[0, 28, 14])], at=[.12, .73, 1.235], mirror="x")]))
    layers = [L("Plastic", pl, .3), L("Leather_seat", seat, .8), L("Steel", st, .35, .7), L("Clear_glass", glass, .05), L("Rubber_track", trk, .9), L("Plastic_lamp", lamp, .15)]
    for l in layers: l["shapes"] = [grp("whole", l["shapes"], at=[0, .0006*(len(l["name"]) % 3), 0], size=.93)]
    return ("Red snowmobile, 3.1 m: nose-shaped hood with vents, raked curved windscreen, handlebar on a riser, stepped seat, silver tunnel with running boards, cleated track round real wheels, blue skis with turned tips and loops on A-arms with coil shocks.",
            tg("snowmobile", {"Plastic": "plastic", "Leather_seat": "leather", "Steel": "steel", "Clear_glass": "clear_glass", "Rubber_track": "rubber", "Plastic_lamp": "plastic"}), layers)

# ====================================================================== GARBAGE TRUCK
@design("vehicles/props/vehicles/garbage_truck")
def garbage_truck():
    WH, WH_D, GR, GR_D, GR_L, YE, YE_D = "#eceff1", "#b7bdc4", "#2f9a50", "#1f6f38", "#47b265", "#f2b51c", "#b98508"
    FR, FR_D, IN, GREY, GREY_L = "#3b4149", "#23272d", "#3c4450", "#8b939e", "#c6ccd3"
    RB, AMB, RED, LAMP, GL = "#25282d", "#ffa51e", "#d8251f", "#fff6cf", "#4c6f8c"
    R, WZ, HW = .55, 2.62, 1.2
    def side(n, pts, hw, c, **k): return poly(n, pts, "zy", c, x=(-hw, hw), **k)
    # ---- cab
    ZB, ZF, YB, YT = 1.95, 3.72, .82, 3.12
    cprof = lambda d: [(ZB+d, YB+d), (ZF-.04-d, YB+d), (ZF-d, 1.05+d), (ZF-d, 1.85), (ZF-.2-d, YT-d), (ZB+d, YT-d)]
    def shell(d, c, **k):
        return grp("shell", [side("s", cprof(d), HW-d, c), inter(rrect("front", 2*(HW-d), 4.0, .22, 0, 6, c, at=(0, 1.9, 0))),
                             inter(grp("roof", [cyly("r", 0, 5, .24, c, x=HW-.24-0, z=ZF-.25, mirror="x"), bx("m", -HW+.24, HW-.24, 0, 5, ZB, ZF, c), bx("b", -HW+d, HW-d, 0, 5, ZB, ZF-.25, c)]))], **k)
    wy, wz, tilt = 2.38, ZF-.105, -9.2
    def screen(n, w, h, r, z0, z1, c, **k): return grp(n, [rrect("p", w, h, r, z0, z1, c)], at=P(0, wy, wz), rotate=[tilt, 0, 0], **k)
    door_gap = slab = None
    arches = lambda c: cylx("arch", -2, 2, .68, c, y=R, z=WZ, mode="sub")
    cab = [shell(0, WH), shell(.07, IN, mode="sub"),
           screen("screen_cut", 2.08, .96, .12, -.3, .3, RB, mode="sub"),
           cut("door_holes", [bx("h", .9, 1.5, 1.02, 2.92, 2.14, 3.2, IN, mirror="x")]),
           arches(FR_D),
           bx("floor", -1.14, 1.14, 1.2, 1.3, 2.0, 3.6, IN),
           grp("seat", [box("cushion", [0, 1.55, 2.45], [.6, .16, .55], "#4a5a78", round=.25), box("back", [0, 1.93, 2.15], [.6, .72, .16], "#4a5a78", round=.25),
                        box("head", [0, 2.4, 2.13], [.3, .2, .12], "#3c4a66", round=.4), box("base", [0, 1.38, 2.45], [.34, .2, .34], FR)], at=[.56, 0, 0], mirror="x"),
           bx("dash", -1.12, 1.12, 1.6, 1.86, 3.3, 3.65, FR, round=.15),
           rod("column", (.56, 1.6, 3.3), (.56, 1.9, 3.02), .04, FR_D),
           grp("steering", [cyl("o", [0, 0, 0], .23, .045, FR_D, round=.8), cyl("i", [0, 0, 0], .185, .1, FR_D, mode="sub"), box("spoke", [0, 0, 0], [.4, .025, .045], FR_D)], at=[.56, 1.92, 3.0], rotate=[-48, 0, 0]),
           bx("grille_well", -.72, .72, 1.2, 1.7, ZF-.08, ZF+.08, FR_D, mode="sub"),
           bx("slat", -.68, .68, 1.27, 1.32, ZF-.09, ZF-.02, GREY_L, round=.3, repeat=lin(1, 4, 1, 0, .11, 0)),
           bx("lamp_well", .69, 1.03, 1.05, 1.31, ZF-.06, ZF+.06, FR_D, mode="sub", mirror="x", round=.3),
           bx("brow", -1.08, 1.08, 2.92, 3.0, ZF-.2, ZF-.04, GR, round=.3),
           bx("stripe", -1.215, 1.215, 1.62, 1.72, ZB+.04, 2.1, GR),
           seam("roof_line", [rrect("r", 1.7, .1, .02, ZB, ZF, WH_D, at=(0, YT, 0))], .012)]
    cab[-1] = seam("roof_line", [bx("r", -.8, .8, YT-.1, YT+.1, 2.2, 3.2, WH_D)], .014)
    cab += [rod("grab_rail", (1.23, 1.3, 2.06), (1.23, 2.7, 2.06), .028, FR_D, mirror="x"),
            bx("grab_foot", 1.17, 1.24, 1.32, 1.4, 2.02, 2.1, FR_D, mirror="x"), bx("grab_foot2", 1.17, 1.24, 2.6, 2.68, 2.02, 2.1, FR_D, mirror="x")]
    def door(s):
        x0, x1 = sorted((s*(HW-.09), s*(HW+.012)))
        return [grp("leaf", [side("outer", [(2.16, 1.04), (3.18, 1.04), (3.18, 2.9), (2.16, 2.9)], HW, WH) | {}, bx("only", x0, x1, 0, 4, 0, 5, WH, mode="intersect"),
                             side_hole("window", 2.68, 2.34, .82, .8, .1, RB, x=s*1.2, depth=.6),
                             side_hole("handle_well", 2.34, 1.76, .24, .1, .045, WH_D, x=s*1.22, depth=.1),
                             bx("handle", s*HW-.02, s*HW+.022, 1.74, 1.78, 2.27, 2.45, GREY, round=.4),
                             bx("panel", s*HW-.02, s*HW+.02, 1.62, 1.72, 2.19, 3.15, GR)])]
    def door_glass(s):
        return [bx("pane", s*(HW-.045)-.008, s*(HW-.045)+.008, 1.92, 2.76, 2.25, 3.11, GL), grp("seal", [box("o", [0, 0, 0], [.028, .85, .87], RB, round=.2), box("i", [0, 0, 0], [.2, .75, .77], RB, round=.2, mode="sub")], at=P(s*(HW-.005), 2.34, 2.68))]
    glass = [screen("windscreen", 2.14, 1.02, .14, -.05, -.033, GL),
             grp("shine", [bx("s", -.05, .04, -.3, .26, -.031, -.028, "#8fb3cc")], at=P(0, wy, wz), rotate=[tilt, 0, 0])]
    trim = [grp("screen_seal", [bx("o", -1.09, 1.09, -.53, .53, -.045, .012, RB), bx("i", -1.0, 1.0, -.44, .44, -.3, .3, RB, mode="sub")], at=P(0, wy, wz), rotate=[tilt, 0, 0]),
            screen("centre_post", .05, .9, .01, -.035, .014, RB)]
    for i, x in enumerate((.14, -.82)):
        trim.append(grp(f"wiper{i}", [rod("arm", (x, -.43, 0), (x+.3, -.1, 0), .015, RB), rod("blade", (x+.1, -.28, 0), (x+.55, .02, 0), .022, RB)], at=P(0, wy, wz+.035), rotate=[tilt, 0, 0]))
    trim += [rod("m_arm", (1.16, 2.72, 3.45), (1.44, 2.6, 3.72), .024, RB, mirror="x"), rod("m_arm2", (1.16, 1.95, 3.45), (1.44, 2.02, 3.72), .024, RB, mirror="x"),
             rod("m_post", (1.44, 2.0, 3.72), (1.44, 2.62, 3.72), .024, RB, mirror="x"), bx("m_case", 1.36, 1.55, 2.08, 2.58, 3.66, 3.79, RB, round=.35, mirror="x"),
             bx("m_face", 1.39, 1.52, 2.12, 2.54, 3.645, 3.665, "#b9d4e6", round=.3, mirror="x"),
             bx("bumper", -1.23, 1.23, .6, 1.0, 3.62, 3.88, FR, round=.3), bx("intake", -.6, .6, .7, .84, 3.84, 3.95, RB, mode="sub"),
             bx("plate", -.3, .3, .72, .84, 3.845, 3.89, WH_D),
             bx("step", .86, 1.22, .55, .62, 3.0, 3.35, RB, mirror="x"), bx("step_h", .9, .98, .6, .95, 3.12, 3.2, RB, mirror="x")]
    lights = [ball("lens", [.86, 1.18, ZF-.055], [.22, .2, .08], LAMP, mirror="x"), grp("lens_ring", [cyl("o", [0, 0, 0], .128, .04, GREY_L, axis="z", round=.4), cyl("i", [0, 0, 0], .1, .1, GREY_L, axis="z", mode="sub")], at=[.86, 1.18, ZF-.045], mirror="x"),
              bx("indicator", .98, 1.14, .74, .86, 3.86, 3.9, AMB, round=.3, mirror="x"), bx("fog", .72, .9, .74, .86, 3.86, 3.9, LAMP, round=.35, mirror="x"),
              cyly("beacon_base", YT-.02, YT+.05, .14, FR, x=.7, z=2.5, mirror="x"), ball("beacon", [.7, YT+.07, 2.5], [.2, .2, .2], AMB, mirror="x"),
              bx("marker", -.06, .06, YT-.0, YT+.06, 3.3, 3.42, AMB, round=.4, repeat=lin(3, 1, 1, .42, 0, 0))]
    # ---- body: a ribbed box, rounded top
    BZ0, BZ1, BY0, BY1 = -2.05, 1.72, 1.2, 3.42
    def bprof(n, hw, y0, y1, z0, z1, c, r=.35, **k):
        return grp(n, [rrect("p", 2*hw, y1-y0, r, z0, z1, c, at=(0, (y0+y1)/2, 0)), bx("low", -hw, hw, y0, y0+r+.05, z0, z1, c)], **k)
    body = [bprof("tub", 1.2, BY0, BY1, BZ0, BZ1, GR),
            bx("rib", 1.17, 1.27, BY0+.18, BY1-.32, -.055, .055, GR, round=.25, mirror="x") | {},
            grp("ribs", [bx("r", 1.16, 1.27, BY0+.18, BY1-.3, -.07, .07, GR_L, round=.25, mirror="x")], at=[0, 0, -.15], repeat=lin(1, 1, 6, 0, 0, .62)),
            grp("roof_ribs", [bx("r", -.92, .92, BY1-.04, BY1+.07, -.07, .07, GR_L, round=.3)], at=[0, 0, -.15], repeat=lin(1, 1, 6, 0, 0, .62)),
            bx("top_rail", 1.0, 1.23, BY1-.34, BY1-.2, BZ0, BZ1, GR_D, round=.2, mirror="x"),
            bx("low_rail", 1.14, 1.27, BY0, BY0+.18, BZ0, BZ1, GR_D, round=.15, mirror="x"),
            bprof("front_collar", 1.24, BY0, BY1+.08, 1.56, 1.76, GR_D), bprof("rear_collar", 1.25, BY0, BY1+.1, -2.12, -1.92, GR_D),
            cut("belly", [bprof("in", 1.08, BY0+.14, BY1-.14, -2.4, 1.45, GR_D, r=.25)]),
            bx("hatch", -.45, .45, BY1, BY1+.08, .55, 1.3, GR_D, round=.3) | {},
            bx("service", 1.24, 1.3, 1.47, 1.92, -1.1, -.5, GR_D, mode="sub")]
    body = [s for s in body if s["name"] != "rib"]
    body += [rod("front_ladder", (s, 1.3, 1.82), (s, 3.6, 1.82), .03, GREY_L) for s in (-.9, -.55)]
    body += [bx("rung", -.9, -.55, 1.5, 1.545, 1.8, 1.845, GREY_L, repeat=lin(1, 7, 1, 0, .3, 0))]
    body[-1] = grp("rungs", [bx("rung", -.9, -.55, -.022, .022, 1.8, 1.845, GREY_L)], at=[0, 2.4, 0], repeat=lin(1, 7, 1, 0, .32, 0))
    body += [bx("ladder_foot", -.95, -.5, 1.4, 1.48, 1.72, 1.86, FR)]
    # ---- hopper: tailgate with the loading mouth
    hpts = [(-3.55, .9), (-2.12, .9), (-2.12, 3.5), (-2.85, 3.5), (-3.55, 2.65), (-3.72, 1.6), (-3.72, 1.05)]
    hop = [side("shell", hpts, 1.26, YE),
           cut("cavity", [side("c", [(-3.45, 1.12), (-2.0, 1.12), (-2.0, 3.32), (-2.8, 3.32), (-3.4, 2.6), (-3.56, 1.7)], 1.06, YE_D)]),
           cut("mouth", [bx("m", -1.02, 1.02, 1.55, 2.62, -4.2, -3.0, FR_D)]),
           bx("sill", -1.2, 1.2, 1.4, 1.58, -3.84, -3.55, FR, round=.3),
           bx("sill_bar", -1.14, 1.14, 1.46, 1.52, -3.89, -3.8, GREY_L, round=.4)]
    for i, z in enumerate((-2.5, -3.0)):
        hop.append(bx(f"hrib{i}", 1.22, 1.32, 1.0, 3.2 if i == 0 else 3.05, z-.07, z+.07, YE_D, round=.25, mirror="x"))
    hop += [rod("ram", (1.34, 1.3, -2.3), (1.34, 2.6, -2.9), .06, GREY_L, mirror="x"), rod("ram_case", (1.34, 1.3, -2.3), (1.34, 1.95, -2.6), .095, FR, rd=.2, mirror="x"),
            cylx("ram_pin", 1.22, 1.42, .06, FR_D, y=1.3, z=-2.3, mirror="x"), cylx("ram_pin2", 1.22, 1.42, .06, FR_D, y=2.6, z=-2.9, mirror="x"),
            cylx("hinge", .4, .9, .09, FR, y=3.5, z=-2.14, mirror="x"),
            bent("rail_r", [(1.27, 1.7, -3.42), (1.4, 1.75, -3.5), (1.4, 2.55, -3.48), (1.27, 2.62, -3.38)], .032, FR, f=.09, mirror="x"),
            bx("step_rear", .72, 1.28, .62, .7, -3.95, -3.6, FR, round=.2, mirror="x"), bx("step_arm", .9, 1.0, .65, 1.0, -3.66, -3.56, FR, mirror="x"),
            grp("chevrons", [bx("c", -.07, .07, -.14, .14, 0, .03, RED, )], at=[0, 1.2, -3.75], repeat=lin(8, 1, 1, .3, 0, 0))]
    hop[-1] = grp("chevrons", [grp("t", [bx("c", -.065, .065, -.2, .2, -.015, .02, RED)], rotate=[0, 0, -35])], at=[0, 1.19, -3.72], repeat=lin(8, 1, 1, .29, 0, 0))
    hop.append(bx("panel_white", -1.18, 1.18, 1.07, 1.31, -3.725, -3.69, WH))
    # packer plate inside the mouth, hinged at the top
    packer = [grp("plate", [bx("p", -1.03, 1.03, -.95, .02, -.05, .05, GREY, round=.1),
                            bx("lip", -1.03, 1.03, -1.0, -.86, -.13, .03, FR, round=.2),
                            bx("rib", -.035, .035, -.9, -.06, -.11, 0, GREY_L, repeat=lin(4, 1, 1, .52, 0, 0), round=.2),
                            cylx("pivot_bar", -1.1, 1.1, .065, FR, round=.2)], at=[0, 2.66, -3.2], rotate=[12, 0, 0])]
    lights += [bx("tail", .86, 1.12, 2.7, 2.86, -3.66, -3.54, RED, round=.3, mirror="x") if False else bx("tail", 1.04, 1.22, 2.74, 2.98, -3.38, -3.26, RED, round=.3, mirror="x"),
               bx("tail_low", .86, 1.2, .74, .88, -3.68, -3.58, RED, round=.3, mirror="x"), bx("tail_amber", .68, .84, .74, .88, -3.68, -3.58, AMB, round=.3, mirror="x"),
               cyly("work_beacon", 3.5, 3.66, .09, AMB, z=-2.55, round=.4), bx("side_marker", 1.24, 1.29, 1.24, 1.32, -.06, .06, AMB, round=.4, repeat=lin(1, 1, 3, 0, 0, 1.3), mirror="x")]
    # ---- chassis, tanks, guards
    frm = [bx("rail", .36, .52, .72, 1.02, -3.55, 3.55, FR, mirror="x"), bx("cross", -.4, .4, .82, .94, -.07, .07, FR_D, repeat=lin(1, 1, 6, 0, 0, 1.1)),
           bx("sub_body", -.75, .75, .98, 1.24, -2.1, 1.65, FR_D), bx("sub_hop", -.9, .9, .84, .98, -3.45, -2.1, FR_D),
           cylx("axle_f", -1.0, 1.0, .09, FR_D, y=R, z=WZ), cylx("axle_m", -.95, .95, .11, FR_D, y=R, z=-.95), cylx("axle_r", -.95, .95, .11, FR_D, y=R, z=-2.25),
           ball("diff_m", [0, R, -.95], [.38, .36, .36], FR), ball("diff_r", [0, R, -2.25], [.38, .36, .36], FR), rod("shaft", (0, .72, 2.0), (0, R, -2.25), .06, GREY),
           bx("engine", -.4, .4, .66, 1.08, 2.8, 3.45, FR, round=.2), bx("gearbox", -.25, .25, .66, 1.0, 1.9, 2.8, FR_D, round=.3),
           cylz("tank", .6, 1.55, .32, GREY_L, x=.9, y=.82, round=.25), bx("strap", .56, 1.23, .48, 1.16, .76, .82, FR_D, round=.45, repeat=lin(1, 1, 2, 0, 0, .55)),
           bx("tool_box", -1.22, -.7, .55, 1.1, .55, 1.6, FR, round=.2), bx("box_lid", -1.24, -1.2, .65, 1.0, .65, 1.5, FR_D, round=.2),
           rod("exhaust", (-.95, .9, 1.82), (-.95, 3.55, 1.82), .085, GREY, rd=.2) if False else cyly("exhaust", .8, 1.3, .14, GREY, x=-.95, z=1.82, round=.2),
           bx("guard_side", 1.14, 1.2, .72, .82, .1, 1.85, FR, mirror="x") if False else bx("guard_side", 1.14, 1.2, .62, .7, -.12, .5, FR, mirror="x"),
           bx("flap", .66, 1.24, .3, 1.0, -3.02, -2.97, RB, mirror="x"), bx("flap_f", .76, 1.22, .42, 1.05, -.19, -.14, RB, mirror="x")]
    for z in (-.95, -2.25):
        frm.append(grp(f"guard{z}", [cylx("o", -.3, .3, .68, FR_D, y=R, z=z), cylx("i", -.5, .5, .62, FR_D, y=R, z=z, mode="sub"), bx("up", -.4, .4, .92, 2, z-.64, z+.64, FR_D, mode="intersect")], at=[.97, 0, 0], mirror="x"))
    frm.append(grp("flare", [cylx("o", -.08, .08, .76, FR_D, y=R, z=WZ), cylx("i", -.2, .2, .66, FR_D, y=R, z=WZ, mode="sub"), bx("up", -.2, .2, .82, 2, WZ-1, WZ+1, FR_D, mode="intersect")], at=[1.18, 0, 0], mirror="x"))
    layers = [L("Steel", cab, .4, .3), L("Steel_door_l", door(1), .4, .3), L("Steel_door_r", door(-1), .4, .3), L("Steel_body", body, .45, .3), L("Steel_hopper", hop, .45, .3),
              L("Steel_packer", packer, .4, .4), L("Steel_frame", frm, .5, .4), L("Clear_glass", glass, .05), L("Clear_glass_door_l", door_glass(1), .05), L("Clear_glass_door_r", door_glass(-1), .05),
              L("Rubber_trim", trim, .85), L("Plastic_lights", lights, .2)]
    spots = ((1.06, WZ, .36, False), (-1.06, WZ, .36, False), (.96, -.95, .48, True), (-.96, -.95, .48, True), (.96, -2.25, .48, True), (-.96, -2.25, .48, True))
    parts = {}
    for i, (x, z, W, dual) in enumerate(spots):
        for lay in truck_wheel(i+1, x, z, R, W, dual):
            g = lay["shapes"][0]
            g["children"] = [c for c in g["children"] if c["name"] not in ("sidewall", "tread1", "tread2", "lugs_in", "gap", "back_dish")]
            layers.append(lay)
        parts[f"wheel_{i+1}"] = spin([f"Rubber_wheel_{i+1}", f"Steel_wheel_{i+1}"], (x, R, z))
    for s, sg in (("l", 1), ("r", -1)):
        parts[f"door_{s}"] = hinge([f"Steel_door_{s}", f"Clear_glass_door_{s}"], (sg*HW, 1.95, 3.18), (0, 1, 0))
    parts["hopper"] = hinge(["Steel_hopper"], (0, 3.5, -2.14), (1, 0, 0))
    parts["packer"] = hinge(["Steel_packer"], (0, 2.66, -3.2), (1, 0, 0), on="hopper")
    mats = {l["name"]: ("steel" if l["name"].startswith("Steel") else "clear_glass" if l["name"].startswith("Clear") else "rubber" if l["name"].startswith("Rubber") else "plastic") for l in layers}
    for n in ("Steel", "Steel_door_l", "Steel_door_r", "Steel_body", "Steel_hopper"): mats[n] = {"material": "steel", "finish": ["painted"]}
    return ("Garbage truck, 7.8 m: white cab with interior and hinged doors, ribbed green body, yellow hinged tail hopper with loading mouth, rams and a packer plate, front ladder, rear rails and steps, six wheels as on the pickup truck.",
            tg("garbage_truck", mats, parts, hollow=("Steel", "Steel_body", "Steel_hopper", *[f"Rubber_wheel_{i}" for i in range(1, 7)])), layers)

# ====================================================================== MERRY GO ROUND
def wedge(n, a0, a1, r, y0, y1, c, **k):
    """A pie slice of a disc, angles in degrees round y."""
    def half(nm, a, sg):
        nx, nz = -sn(a)*sg, cs(a)*sg
        return box(nm, P(nx*2, (y0+y1)/2, nz*2), [4, 1, 4], c, rotate=[0, r5(-a), 0], mode="intersect")
    return grp(n, [cyly("disc", y0, y1, r, c), half("a", a0, 1), half("b", a1, -1)], **k)

@design("everyday/props/garden/merry_go_round")
def merry_go_round():
    RED, BLUE, YE, GRN = "#d83a32", "#2b6fc4", "#f2b81f", "#3d9a4a"
    IRON, IRON_D, ST, ST_D = "#3a4150", "#272c37", "#c4cad2", "#8a919c"
    R = 1.3
    base = [cyly("pad", 0, .07, 1.02, IRON_D, round=.2), cyly("drum", .05, .2, .92, IRON, round=.1), cyly("step", .18, .27, .5, IRON_D, round=.1),
            cyly("bearing", .2, .4, .22, ST_D, round=.1), ring("race", .24, .3, .27, .2, ST),
            grp("bolts", [cyly("b", .06, .1, .035, ST, x=.97, round=.4)], repeat=rad(10, 0, "y")),
            grp("ribs", [bx("r", .2, .9, .19, .235, -.035, .035, IRON_D)], repeat=rad(8, 0, "y"))]
    deck = [wedge(f"wedge{i}", i*60+.6, i*60+59.4, R, .38, .46, (RED, YE, BLUE)[i % 3]) for i in range(6)]
    deck += [cyly("under", .34, .41, R-.04, ST_D), ring("rim", .36, .47, R+.035, R-.035, ST, rd=.4),
             bx("strip", .2, R-.02, .44, .475, -.018, .018, ST, round=.3, repeat=None) if False else grp("strips", [bx("s", .2, R-.02, .44, .475, -.02, .02, ST, round=.3)], repeat=rad(6, 0, "y")),
             cyly("boss", .44, .52, .24, ST, round=.2), grp("boss_bolts", [ball("b", [.17, .525, 0], .045, ST_D)], repeat=rad(6, 0, "y"))]
    for ri, n, ph in ((.55, 2, 18), (.85, 3, 12), (1.12, 4, 9)):
        for i in range(n):
            deck.append(grp(f"studs{ri}{i}", [cyly("stud", .455, .475, .028, ST, x=ri, round=.5)], rotate=[0, ph+i*(60-2*ph)/max(1, n-1), 0], repeat=None) if False else
                        grp(f"studs{ri}_{i}", [grp("turn", [cyly("stud", .455, .474, .026, ST, x=ri, round=.5)], repeat=rad(6, 0, "y"))], rotate=[0, ph+i*(60-2*ph)/max(1, n-1), 0]))
    rails = [cyly("post", .46, 1.5, .07, YE), cyly("collar_low", .5, .6, .11, ST, round=.2), cyly("hub", 1.36, 1.47, .13, ST_D, round=.2),
             ball("cap", [0, 1.53, 0], .22, BLUE), cyly("cap_neck", 1.46, 1.52, .085, ST)]
    for i, c in enumerate((RED, YE, GRN, BLUE, YE, RED)):
        a = 30+i*60
        rails.append(grp(f"rail{i}", [bent("bar", [(.06, 1.415, 0), (1.12, 1.415, 0), (1.12, .45, 0)], .036, c, f=.2, seg=6),
                                      cyly("foot", .45, .5, .075, ST_D, x=1.12, round=.3), ring("clamp", 1.37, 1.46, .06, .02, ST, x=.2, rd=.2) if False else cylx("clamp", .12, .2, .05, ST, y=1.415, round=.2)], rotate=[0, a, 0]))
    layers = [L("Cast_iron_base", base, .7, .5), L("Steel_deck", deck, .45, .3), L("Steel_rails", rails, .35, .5)]
    return ("Playground merry-go-round, 2.7 m: low iron base with ribs and bolts, turning deck of six coloured wedges with steel strips, rim and anti-slip studs, six bent handrails meeting at a centre post hub with a round cap.",
            tg("merry_go_round", {"Cast_iron_base": "cast_iron", "Steel_deck": "steel", "Steel_rails": "steel"}, {"deck": spin(["Steel_deck", "Steel_rails"], (0, .42, 0), (0, 1, 0))}), layers)

# ====================================================================== LAWN MOWER
@design("everyday/props/garden/lawn_mower")
def lawn_mower():
    RED, RED_D, RED_L = "#d22e24", "#9a1d17", "#e5483a"
    DK, DK_D, DK_L, ST, ST_D = "#33373e", "#1d1f23", "#4b5058", "#c3c9d0", "#868e98"
    TY, TY_D, BAG, BAG_D, YE = "#25272b", "#141517", "#3a3f46", "#2a2e34", "#f2b81f"
    FZ, RZ, FR, RR, WX = .3, -.3, .1, .13, .305
    def well(n, z, r, y): return cylx(n, .2, .5, r+.022, DK_D, y=y, z=z, mode="sub", mirror="x")
    deck = [grp("body", [bx("mid", -.28, .28, .085, .225, -.34, .22, RED, round=.12), cyly("nose", .085, .225, .28, RED, z=.2, round=.2), ]),
            grp("crown", [bx("c", -.22, .22, .18, .27, -.26, .17, RED_L, round=.45), cyly("cf", .18, .27, .22, RED_L, z=.14, round=.45)]),
            well("wf", FZ, FR, FR), well("wr", RZ, RR, RR),
            cyly("cavity", 0, .17, .245, DK_D, z=.04, mode="sub"),
            ring("skirt", .082, .108, .292, .262, RED_D, z=.2) | {"name": "lip"},
            cyly("mount", .25, .29, .17, DK, z=.03, round=.3),
            bx("bumper", -.14, .14, .11, .15, .47, .51, DK, round=.4)]
    deck[5] = grp("lip", [ring("r", .082, .108, .292, .26, RED_D, z=.2), bx("back", -.4, .4, 0, .2, -.2, .2, RED_D, mode="sub")])
    deck.append(bx("side_lip", .262, .292, .082, .108, -.17, .2, RED_D, mirror="x"))
    # engine
    eng = [bx("block", -.12, .13, .27, .4, -.09, .14, DK_L, round=.2),
           grp("fins", [bx("f", -.19, -.1, -.008, .008, -.07, .1, ST_D, round=.3)], at=[0, .335, 0], repeat=lin(1, 4, 1, 0, .032, 0)),
           bx("head", -.215, -.175, .28, .39, -.05, .08, DK, round=.3), cylx("plug", -.25, -.21, .022, ST, y=.34, z=.015), cylx("plug_cap", -.275, -.245, .028, DK_D, y=.34, z=.015, round=.3),
           cyly("shroud", .39, .47, .135, DK_D, z=.03, round=.3), cyly("starter", .46, .505, .09, DK, z=.03, round=.4),
           grp("vents", [bx("s", .035, .075, .497, .53, -.008, .008, DK_D)], at=[0, 0, .03], repeat=rad(10, 0, "y"), mode="sub"),
           cyly("cap", .5, .525, .03, ST_D, z=.03, round=.4),
           bx("filter", .11, .2, .31, .43, -.06, .1, DK_D, round=.35), cut("louvres", [bx("l", .185, .22, .34, .352, -.035, .075, DK_L), bx("l2", .185, .22, .375, .387, -.035, .075, DK_L)]),
           bx("tank", -.09, .1, .29, .42, -.21, -.08, DK, round=.45), cyly("fuel_cap", .41, .445, .038, YE, x=.02, z=-.15, round=.4),
           cylz("muffler", .12, .2, .055, ST_D, x=.04, y=.34, round=.3), cut("muffler_slots", [bx("m", .005, .075, .322, .33, .185, .23, DK_D), bx("m2", .005, .075, .348, .356, .185, .23, DK_D)]),
           bent("cord", [(.07, .47, -.05), (.12, .52, -.2), (.245, .66, -.64)], .007, DK_D, f=.07)]
    steel = deck+eng
    # rear flap and axles
    steel += [bx("flap", -.22, .22, .09, .2, -.39, -.33, DK, round=.2), cylx("axle_f", -.3, .3, .016, ST_D, y=FR, z=FZ), cylx("axle_r", -.3, .3, .018, ST_D, y=RR, z=RZ)]
    for i, (z, y) in enumerate(((FZ, FR), (RZ, RR))):
        steel.append(cylx(f"bracket{i}", .2, .262, .035, DK, y=y, z=z, mirror="x", round=.2))
    handle = [bent("low", [(.235, .17, -.31), (.245, .6, -.66)], .018, ST_D, mirror="x"),
              bent("up", [(.245, .58, -.645), (.25, 1.0, -.86), (.25, 1.04, -.95), (.17, 1.045, -.975), (-.17, 1.045, -.975), (-.25, 1.04, -.95), (-.25, 1.0, -.86), (-.245, .58, -.645)], .018, ST_D, f=.06, seg=4),
              rod("grip", (-.16, 1.045, -.975), (.16, 1.045, -.975), .028, DK_D),
              bent("bail", [(.225, .97, -.85), (.2, 1.08, -.9), (-.2, 1.08, -.9), (-.225, .97, -.85)], .012, RED, f=.05),
              rod("cross", (-.245, .6, -.66), (.245, .6, -.66), .015, ST_D), rod("cross2", (-.247, .84, -.779), (.247, .84, -.779), .013, ST_D),
              cylx("knob", .25, .285, .038, DK_D, y=.6, z=-.66, mirror="x", round=.4), cylx("pivot", .2, .265, .04, DK, y=.18, z=-.31, mirror="x", round=.2),
              rod("guide", (.247, .66, -.69), (.268, .66, -.69), .012, DK_D),
              bx("clip", -.02, .02, .57, .62, -.68, -.63, DK)]
    bag = [grp("sack", [poly("s", [(-.66, .17), (-.36, .15), (-.36, .34), (-.47, .46), (-.68, .43)][::1], "zy", BAG, x=(-.205, .205))]),
           bx("lid", -.215, .215, .425, .455, -.685, -.46, BAG_D, round=.4) if False else grp("lid", [bx("l", -.215, .215, -.016, .016, -.115, .115, BAG_D, round=.4)], at=[0, .448, -.575], rotate=[-8, 0, 0]),
           cut("mesh", [bx("slot", -.3, .3, -.007, .007, -.62, -.44, BAG_D, )], at=[0, .24, 0], repeat=None) if False else grp("mesh", [bx("slot", .19, .23, -.008, .008, -.64, -.42, DK_D, mirror="x")], at=[0, .27, 0], repeat=lin(1, 4, 1, 0, .042, 0), mode="sub"),
           seam("stitch", [bx("s", -.3, .3, .1, .5, -.522, -.508, BAG_D)], .009),
           bent("hand", [(-.07, .45, -.56), (-.06, .5, -.58), (.06, .5, -.58), (.07, .45, -.56)], .012, DK_D, f=.03)]
    def whl(z, r, c):
        return grp(f"w{z}", [cylx("tyre", -.03, .03, r, TY, round=.45), cylx("bore", -.1, .1, r*.66, TY_D, mode="sub"),
                             grp("tread", [bx("t", -.035, .035, r-.008, r+.02, -.007, .007, TY_D)], repeat=rad(18, 0, "x"), mode="sub"),
                             cylx("rim", -.02, .024, r*.68, ST, round=.15), cylx("dish", .012, .06, r*.55, ST_D, mode="sub"), cylx("hub", -.02, .032, r*.2, ST, round=.3),
                             grp("spokes", [bx("sp", .008, .022, r*.15, r*.6, -.012, .012, ST)], repeat=rad(5, 0, "x")), cylx("axle_cap", .025, .038, r*.1, DK, round=.4)], at=P(WX, r, z))
    fw = [grp("pair", [whl(FZ, FR, 0)], mirror="x")]
    bw = [grp("pair", [whl(RZ, RR, 0)], mirror="x")]
    blade = [bx("bar", -.215, .215, .085, .103, .015, .065, ST, round=.15),
             grp("end", [bx("e", .15, .22, .09, .112, .015, .065, ST_D)], mirror="x"), cyly("boss", .07, .12, .04, ST_D, z=.04), cyly("shaft", .1, .3, .02, ST_D, z=.04)]
    layers = [L("Steel", steel, .35, .5), L("Steel_handle", handle, .35, .7), L("Steel_blade", blade, .35, .8), L("Canvas_bag", bag, .95), L("Rubber_front", fw, .85), L("Rubber_back", bw, .85)]
    parts = {"front_wheels": spin(["Rubber_front"], (0, FR, FZ)), "back_wheels": spin(["Rubber_back"], (0, RR, RZ)), "blade": spin(["Steel_blade"], (0, .1, .04), (0, 1, 0))}
    return ("Red push mower with a petrol motor, 1.5 m long: rounded deck with wheel wells and hollow underside, finned engine with pull starter, filter, tank and muffler, blade below, folded handle with grip and safety bail, grass bag, four spoked wheels.",
            tg("lawn_mower", {"Steel": "steel", "Steel_handle": "steel", "Steel_blade": "steel", "Canvas_bag": "canvas", "Rubber_front": "rubber", "Rubber_back": "rubber"}, parts, hollow=("Steel_handle",)), layers)

# ====================================================================== PALM TREE
@design("everyday/props/nature/palm_tree")
def palm_tree():
    BK = ["#9a7447", "#8a653c"]; BK_D = "#62462a"
    LF, LF_D, LF_L, DEAD, DEAD_D = "#3f9a36", "#2f7a2b", "#5cb040", "#a8854a", "#86693a"
    ctr = [(0, 0), (.05, .9), (.18, 1.9), (.36, 2.85), (.55, 3.65), (.68, 4.3)]
    pts = smooth([(x, y) for x, y in ctr], 8)
    def along(y):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if y0 <= y <= y1: return x0+(x1-x0)*(y-y0)/(y1-y0), math.degrees(math.atan2(x1-x0, y1-y0))
        return pts[-1][0], 10
    N = 24; H = 4.3; h = H/N
    wood = []
    for i in range(N):
        y = (i+.5)*h; x, a = along(y); r = .21-.085*(i/N)**.7
        wood.append(lathe(f"ring{i}", P(x, y, 0), [P(r*.8, -h*.62), P(r*1.14, h*.5), P(r*.72, h*.66)], BK[i % 2], rotate=[0, 0, r5(-a)]))
    wood.append(lathe("foot", P(0, .17, 0), [P(.36, -.17), P(.27, -.06), P(.2, .12), P(.16, .22)], BK_D))
    wood.append(grp("roots", [ball("r", [.29, .05, 0], [.24, .1, .13], BK_D)], repeat=rad(9, 0, "y")))
    cx, cy = pts[-1][0], H
    wood.append(ball("crown_heart", [cx+.02, cy+.06, 0], [.36, .42, .36], "#6f8a3a"))
    fruit = [ball(f"nut{i}", [cx+.23*cs(a), cy-.24, .23*sn(a)], [.33, .38, .33], "#7a5a2c") for i, a in enumerate((60, 120, 270))]
    leaf = []
    def frond(n, az, a, b, Ln, col, col2, lw, droop, k=12, yaw=38, tail=0.0):
        ys = lambda s: a*s-b*s*s
        rib = {"name": "rib", "points": [P(0, ys(s), Ln*s, max(.028, .045*(1-s)+.028)) for s in (0, .16, .32, .48, .64, .8, 1.0)], "color": col2, "blend": 0, "curvature": 1}
        lv = []
        for i in range(k):
            s = .09+.88*i/(k-1); ln = lw*(.35+.65*math.sin(math.pi*min(1, s*.8+.14))); slope = (a-2*b*s)/Ln
            d = (cs(yaw)*cs(droop), -cs(yaw)*sn(droop), sn(yaw))
            lv.append(grp(f"at{i}", [S("cylinder", "leaflet", P(*[v*ln*.37 for v in d]), P(ln*.94, .075, .155*min(1, .5+ln)), col if i % 2 else col2, rotate=[0, -yaw, -droop], round=.7)],
                          at=P(0, ys(s), Ln*s), rotate=[r5(-math.degrees(math.atan(slope))), 0, 0]))
        tip = S("sphere", "tip", P(0, ys(1.0)+(a-2*b)/Ln*.04, Ln+.04), [.13, .11, .24], col, rotate=[r5(-math.degrees(math.atan((a-2*b)/Ln))), 0, 0])
        return grp(n, [rib, grp("leaves", lv, mirror="x"), tip], at=P(cx, cy+.14, 0), rotate=[0, r5(az), 0])
    rnd = random.Random(4)
    for i in range(6):
        leaf.append(frond(f"frond{i}", 90+i*60+rnd.uniform(-8, 8), 1.05, 1.8+rnd.uniform(-.1, .2), 2.35, LF, LF_D, .85, 30))
    for i in range(5):
        leaf.append(frond(f"upper{i}", 120+i*72+rnd.uniform(-8, 8), 1.85+rnd.uniform(-.15, .15), 1.7, 1.75, LF_L, LF, .66, 22, k=10))
    leaf.append(frond("shoot", 40, 2.2, 1.0, .9, LF_L, LF, .42, 8, k=7, yaw=58))
    for i, az in enumerate((60, 190, 300)):
        leaf.append(frond(f"dead{i}", az, -.45, 1.2, 1.2, DEAD, DEAD_D, .5, 62, k=10, yaw=48))
    wood.append(bx("ground", -.7, .7, -.4, 0, -.7, .7, BK_D, mode="sub"))
    layers = [L("Wood", wood, .95), L("Leaf", leaf, .8), L("Fruit", fruit, .7)]
    return ("Coconut palm, 5.4 m: curved trunk of flared leaf-scar rings on a swollen foot, eleven drooping fronds with a rib and paired leaflets, a young shoot, three dead fronds below the crown, three coconuts.",
            tg("palm_tree", {"Wood": "wood", "Leaf": "leaf", "Fruit": "fruit"}), layers)

# ====================================================================== CACTUS
@design("everyday/props/nature/cactus")
def cactus():
    G, G_L, G_D, SP, SPP = "#3f8038", "#4f9444", "#2f6a2e", "#f0e2b0", "#d9c58a"
    def spline(n, pts, c, blend=0, **k): return {"name": n, "points": [P(*p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
    def tuft(n, at, yaw, up=0.0):
        """Pale pad with three spines, facing +x turned by yaw."""
        return grp(n, [ball("pad", [0, 0, 0], .042, SPP), rod("s0", (0, 0, 0), (.06, .018, 0), .012, SP), rod("s1", (0, 0, 0), (.045, .018, .04), .012, SP),
                       rod("s2", (0, 0, 0), (.045, .018, -.04), .012, SP)], at=P(*at), rotate=[0, yaw, up])
    R = .19; H = 2.22; N = 11
    plant = [spline("core", [(0, .0, 0, R*.82), (0, .12, 0, R*.92), (0, 1.1, 0, R), (0, H-.2, 0, R*.94), (0, H-.05, 0, R*.6)], G_D)]
    rib = [spline("rib", [(R*.7, .02, 0, .045), (R*.86, .16, 0, .052), (R*.93, 1.1, 0, .058), (R*.88, H-.22, 0, .052), (R*.62, H-.03, 0, .04), (R*.12, H+.05, 0, .025)], G, blend=.016)]
    plant.append(grp("ribs", rib, blend=.022, repeat=rad(N, 0, "y")))
    plant.append(grp("thorns", [grp("row", [tuft("t", (R*.93+.052, 0, 0), 0)], at=[0, 1.11, 0], repeat=lin(1, 10, 1, 0, .2, 0))], repeat=rad(N, 0, "y")))
    plant.append(grp("crown_thorns", [tuft("t", (R*.66, H+.02, 0), 0, 50)], repeat=rad(N, 0, "y")))
    # arms: a true bend, ribs carried round it
    def arm(n, side, y0, out, top, r, m):
        path = smooth([(0.06, y0), (out*.55, y0+.01), (out*.9, y0+.09), (out, y0+.27), (out, (y0+.27+top)/2), (out, top)], 5)
        frames = []
        for i, (x, y) in enumerate(path):
            x0, y0_ = path[max(0, i-1)]; x1, y1 = path[min(len(path)-1, i+1)]; l = math.hypot(x1-x0, y1-y0_)
            frames.append(((x, y), (-(y1-y0_)/l, (x1-x0)/l), ((x1-x0)/l, (y1-y0_)/l)))
        idx = [0, 3, 6, 9, 12, 15, 20, len(frames)-1]
        kids = [spline("core", [(frames[i][0][0], frames[i][0][1], 0, r*.93) for i in idx[:-1]]+[(out, top-.02, 0, r*.8)], G_D)]
        ex, ey = frames[-1][0]
        for k in range(m):
            f = 2*math.pi*(k+.5)/m
            pts = [(frames[i][0][0]+frames[i][1][0]*math.cos(f)*r*.9, frames[i][0][1]+frames[i][1][1]*math.cos(f)*r*.9, math.sin(f)*r*.9, .04) for i in idx]
            pts += [(ex-math.cos(f)*r*.6, ey+r*.66, math.sin(f)*r*.6, .032), (ex-math.cos(f)*r*.12, ey+r*.86, math.sin(f)*r*.12, .022)]
            kids.append(spline(f"rib{k}", pts, G, blend=.016))
        parts = [grp("body", kids, blend=.02)]
        th = []
        for k in range(m):
            f = 2*math.pi*(k+.5)/m
            for j, i in enumerate((6, 11, 16, 21, 26)):
                if i >= len(frames): continue
                (x, y), (nx, ny), _ = frames[i]
                d = (nx*math.cos(f), ny*math.cos(f), math.sin(f))
                if i < 12 and math.cos(f)*nx < -.5: continue
                p = (x+d[0]*(r*.9+.04), y+d[1]*(r*.9+.04), d[2]*(r*.9+.04))
                th.append(grp(f"t{k}_{j}", [ball("pad", [0, 0, 0], .036, SPP), rod("s", (0, 0, 0), (d[0]*.055, d[1]*.055+.015, d[2]*.055), .012, SP)], at=P(*p)))
        return grp(n, parts+[grp("thorns", th)], rotate=[0, 0 if side > 0 else 180, 0])
    plant += [arm("arm_r", 1, .92, .52, 1.78, .125, 8), arm("arm_l", -1, .7, .5, 1.42, .115, 8)]
    # flower and a bud
    fy = H+.075
    flower = [cyly("cup", H-.02, fy+.05, .07, G_D, round=.4),
              grp("petals", [S("sphere", "p", [.11, fy+.09, 0], [.2, .045, .11], "#ee5a98", rotate=[0, 0, 28])], repeat=rad(8, 0, "y")),
              grp("inner", [grp("t", [S("sphere", "p", [.065, fy+.12, 0], [.14, .04, .08], "#ff8cbc", rotate=[0, 0, 50])], repeat=rad(7, 0, "y"))], rotate=[0, 24, 0]),
              ball("heart", [0, fy+.1, 0], [.11, .09, .11], "#ffd23a"),
              grp("stamens", [ball("s", [.035, fy+.16, 0], .032, "#f5a81c")], repeat=rad(6, 0, "y")),
              lathe("bud", [.52, 1.93, 0], [[0, -.07], [.05, -.03], [.052, .02], [.0, .09]], "#e8508e")]
    plant.append(bx("ground", -1.2, 1.2, -.5, 0, -.5, .5, G_D, mode="sub"))
    layers = [L("Plant", plant, .85), L("Flower", flower, .7)]
    return ("Saguaro, 2.45 m: trunk of eleven soft ribs closing over the top, two ribbed arms leaving in true bends, rows of pale thorn tufts, an open pink flower with yellow heart and a bud.",
            tg("cactus", {"Plant": "plant", "Flower": "flower"}), layers)

# ====================================================================== FAUCET
@design("everyday/props/household/faucet")
def faucet():
    CR, CR_D, CR_L = "#c9d1da", "#8e97a3", "#e6ecf2"
    def lt(n, x, y, prof, c, z=0, **k): return lathe(n, P(x, y, z), [P(*p) for p in prof], c, **k)
    def stadium(n, hw, hd, y0, y1, c, **k): return grp(n, [bx("m", -hw+hd, hw-hd, y0, y1, -hd, hd, c), cyly("e", y0, y1, hd, c, x=hw-hd, mirror="x", round=.15)], **k)
    body = [stadium("plate", .108, .033, 0, .011, CR_D), stadium("plate_top", .1, .028, .008, .019, CR),
            lt("column", 0, 0, [(.029, .012), (.025, .024), (.0195, .036), (.0185, .082), (.022, .088), (.022, .097), (.0165, .103), (.0155, .12)], CR),
            {"name": "spout", "points": [P(*p) for p in [(0, .11, 0, .0145), (0, .17, 0, .014), (0, .212, .008, .0138), (0, .238, .038, .0135), (0, .238, .078, .0132), (0, .216, .108, .013), (0, .184, .122, .013), (0, .17, .125, .013)]], "color": CR, "blend": 0, "curvature": 1},
            ring("collar", .152, .172, .0175, .006, CR_L, z=.1262, rd=.2), ring("aerator", .143, .154, .0155, .008, CR_D, z=.127),
            ring("base_ring", .019, .025, .032, .02, CR_L, rd=.4)]
    handles = []
    for s, nm, c in ((-1, "hot", "#d8342a"), (1, "cold", "#2a6fd0")):
        x = s*.074
        h = [lt("bonnet", x, 0, [(.0165, .046), (.0185, .052), (.0185, .063), (.014, .07), (.0125, .078)], CR),
             ball("knuckle", [x, .082, 0], [.029, .026, .029], CR_L),
             {"name": "lever", "points": [P(*p) for p in [(x, .083, 0, .011), (x+s*.022, .087, 0, .01), (x+s*.052, .093, .003, .0105), (x+s*.072, .096, .004, .012)]], "color": CR, "blend": .003, "curvature": 1},
             ball("lever_end", [x+s*.074, .0962, .004], [.028, .025, .025], CR_L),
             cyly("mark_ring", .091, .097, .0105, CR_D, x=x, round=.3), cyly("mark", .094, .101, .0085, c, x=x, round=.4)]
        handles.append((nm, h))
        body.append(lt(f"stem_{nm}", x, 0, [(.0235, .016), (.019, .026), (.0165, .036), (.0165, .047)], CR))
    layers = [L("Steel", body, .2, .9)]+[L(f"Steel_handle_{n}", h, .2, .9) for n, h in handles]
    parts = {f"handle_{n}": spin([f"Steel_handle_{n}"], (s*.074, .06, 0), (0, 1, 0)) for n, s in (("hot", -1), ("cold", 1))}
    sk = {"spout": {"for": "water", "at": [0, .143, .127], "dir": [0, -1, 0], "size": .016}}
    return ("Chrome basin tap, 25 cm wide: rounded base plate, turned centre column with collar, flowing gooseneck spout with aerator, two lever handles with a red and a blue mark.",
            tg("faucet", {n["name"]: "steel" for n in layers}, parts, sockets=sk), layers)

# ====================================================================== UNICYCLE
@design("vehicles/props/vehicles/unicycle")
def unicycle():
    RED, RED_D, TY, TY_D, ST, ST_D, DK, SEAT, SEAT_L = "#d32b22", "#96201a", "#2a2c31", "#17181b", "#c9d0d8", "#858d98", "#3a3e45", "#24262b", "#3b3e45"
    WY = .258; RT = .255
    def tor(n, R, t, c, x=0, **k):
        prof = [P(R-t*.5, -t*.95), P(R+t*.45, -t*.85), P(R+t, -t*.35), P(R+t, t*.35), P(R+t*.45, t*.85), P(R-t*.5, t*.95)]
        return grp(n, [lathe("o", [0, 0, 0], prof, c), cyl("i", [0, 0, 0], r5(R-t*.5), r5(4*t), c, mode="sub")], at=P(x, WY, 0), rotate=[0, 0, 90], **k)
    tyre = [tor("tyre", RT-.028, .028, TY),
            grp("tread", [bx("t", -.05, .05, RT-.006, RT+.02, -.005, .005, TY_D)], at=[0, WY, 0], repeat=rad(30, 0, "x"), mode="sub"),
            grp("centre_line", [cylx("o", -.004, .004, RT+.03, TY_D), cylx("i", -.1, .1, RT-.008, TY_D, mode="sub")], at=[0, WY, 0], mode="sub")]
    wheel = [tor("rim", RT-.066, .016, ST), tor("rim_in", RT-.082, .007, ST_D),
             cylx("hub", -.06, .06, .021, ST_D, y=WY), cylx("flange", .032, .042, .042, ST, y=WY, mirror="x", round=.3),
             cylx("axle", -.115, .115, .011, ST, y=WY)]
    for side, ph in ((1, 0), (-1, 18)):
        wheel.append(grp(f"spokes{side}", [grp("turn", [rod("s", (side*.037, .034, .012), (side*.006, RT-.068, -.012), .0045, ST)], repeat=rad(10, 0, "x"))], at=[0, WY, 0], rotate=[ph, 0, 0]))
    for side, up in ((1, -1), (-1, 1)):
        px = side*.107; dy, dz = up*.075, up*.1
        wheel += [rod(f"crank{side}", (px, WY, 0), (px, WY+dy, dz), .014, ST_D), cylx(f"boss{side}", px-.016, px+.016, .022, ST, y=WY, round=.3),
                  cylx(f"pin{side}", min(side*.107, side*.185), max(side*.107, side*.185), .009, ST, y=WY+dy, z=dz)]
        x0, x1 = sorted((side*.127, side*.213))
        tyre += [grp(f"pedal{side}", [bx("block", -.043, .043, -.016, .016, -.038, .038, TY, round=.2), bx("win", -.028, .028, -.1, .1, -.022, .022, TY_D, mode="sub"),
                                      bx("bar", -.043, .043, -.016, .016, -.005, .005, TY), bx("reflector", -.02, .02, -.01, .01, .036, .043, "#ffa51e", mirror="z")], at=P(side*.17, WY+dy, dz))]
    frame_ = [rod("blade", (.072, WY, 0), (.064, .5, 0), .016, RED, mirror="x"), bent("crown", [(.064, .49, 0), (.058, .555, 0), (0, .572, 0), (-.058, .555, 0), (-.064, .49, 0)], .018, RED, f=.04),
              cylx("bearing", .056, .09, .027, ST_D, y=WY, mirror="x", round=.3), cylx("bolt", .086, .1, .011, DK, y=WY, mirror="x", round=.4),
              cyly("tube", .56, .72, .02, RED), cyly("clamp", .705, .745, .027, ST_D, round=.2), cylx("lever", .02, .055, .008, DK, y=.726),
              cyly("post", .72, .865, .0145, ST), bx("plate", -.03, .03, .85, .868, -.075, .075, DK, round=.3)]
    seat = [grp("saddle", [S("sphere", "mid", [0, .888, 0], [.095, .055, .24], SEAT),
                           S("sphere", "nose", [0, .905, .115], [.085, .05, .12], SEAT, rotate=[-22, 0, 0], blend=.03),
                           S("sphere", "tail", [0, .912, -.11], [.14, .056, .12], SEAT, rotate=[24, 0, 0], blend=.035),
                           bx("flat", -.2, .2, .7, .862, -.3, .3, SEAT, mode="sub")]),
            bent("bumper_f", [(0, .868, .08), (0, .876, .162), (0, .915, .176)], .012, SEAT_L, f=.03),
            bent("bumper_r", [(0, .868, -.08), (0, .878, -.162), (0, .922, -.173)], .012, SEAT_L, f=.03)]
    seat.append(seam("stitch", [bx("s", -.031, -.026, .8, 1.0, -.1, .1, SEAT_L, ), bx("s2", .026, .031, .8, 1.0, -.1, .1, SEAT_L)], .004))
    layers = [L("Rubber_wheel", tyre, .85), L("Steel_wheel", wheel, .3, .9), L("Steel", frame_, .3, .6), L("Leather_seat", seat, .6)]
    return ("Unicycle, 95 cm: 20 inch spoked wheel with rim and treaded tyre, cranks and block pedals, red fork with crown and bearings, chrome seat post with clamp, curved black saddle with end bumpers.",
            tg("unicycle", {"Rubber_wheel": "rubber", "Steel_wheel": "steel", "Steel": "steel", "Leather_seat": "leather"},
               {"wheel": spin(["Rubber_wheel", "Steel_wheel"], (0, WY, 0))}), layers)

# ================================================================ write
def count(x):
    if isinstance(x, list): return sum(count(v) for v in x)
    if isinstance(x, dict): return ("brush" in x or "points" in x)+sum(count(v) for v in x.values())
    return 0
def main(names):
    for t in names or list(FUN):
        about, tags, layers = FUN[t]()
        d = ROOT/DIRS[t]
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d/"candidates/c02.json", "w"), indent=1, default=float)
        print(DIRS[t], "c02", count(layers))

if __name__ == "__main__":
    main(sys.argv[1:])
