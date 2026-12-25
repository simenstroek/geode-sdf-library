"""REDO25: museum, cinema, apartment building, stadium, airport, forklift, dryer, microphone, toaster, laptop, magazine, dollhouse.
Usage: python tools/designs/redo25.py type ...   (writes candidates/c02.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo20 import P, r5, sn, cs, bx, cylx, cyly, cylz, rod, path, oval, ring, torus, lx, meta, smooth
from redo19 import poly

FUN, DIRS = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; DIRS[t] = p; FUN[t] = fn; return fn
    return f
def cut(n, kids, **k): return grp(n, kids, mode="sub", **k)
def inter(s): return {**s, "mode": "intersect"}
def tg_(d, layers, parts=None):
    t = meta(d); t["layers"] = {n: (dict(v) if isinstance(v, dict) else {"material": v}) for n, v in layers.items()}
    t.pop("parts", None)
    if parts: t["parts"] = parts
    return t
def hinge(layers, pivot, axis=(0, 1, 0)): return {"layers": layers, "joint": "hinge", "pivot": P(*pivot), "axis": list(axis)}

def bays(n, at, yaw, nx, sx, ny, sy, w, h, c_in, c_fr, depth=.22, cols=2, rows=2, sill=True, head=True, glass="#6f93ad", mx=None, mull=.06):
    """nx x ny windows on a wall face at `at` (middle of the block), facing yaw. Returns (cutter, frame, glass) groups."""
    rep = lin(nx, ny, 1, sx, sy, 0)
    def turn(kids, m=None, **k):
        g = grp(n, [grp("row", kids, repeat=rep)], at=P(*at), rotate=[0, yaw, 0])
        if mx: g = grp(n, [g], mirror=mx)
        g.update(k); return g
    cu = turn([bx("hole", -w/2, w/2, -h/2, h/2, -depth, .3, c_in)], mode="sub")
    t = .09 if w > .9 else .07
    fr = [grp("surround", [bx("o", -w/2-t, w/2+t, -h/2-t, h/2+t, -.03, .055, c_fr), bx("i", -w/2+.01, w/2-.01, -h/2+.01, h/2-.01, -.2, .2, c_fr, mode="sub")])]
    for i in range(1, cols):
        x = -w/2+w*i/cols; fr.append(bx(f"mull{i}", x-mull/2, x+mull/2, -h/2, h/2, -depth+.02, -depth+.11, c_fr))
    for j in range(1, rows):
        y = -h/2+h*j/rows; fr.append(bx(f"tran{j}", -w/2, w/2, y-mull/2, y+mull/2, -depth+.025, -depth+.1, c_fr))
    fr.append(grp("sash", [bx("o", -w/2-.01, w/2+.01, -h/2-.01, h/2+.01, -depth-.02, -depth+.1, c_fr), bx("i", -w/2+mull, w/2-mull, -h/2+mull, h/2-mull, -1, 1, c_fr, mode="sub")]))
    if sill: fr.append(bx("sill", -w/2-t-.05, w/2+t+.05, -h/2-t-.07, -h/2-t+.03, -.05, .17, c_fr, round=.1))
    if head: fr.append(bx("lintel", -w/2-t-.03, w/2+t+.03, h/2+t+.02, h/2+t+.16, -.04, .11, c_fr, round=.05))
    gl = turn([bx("pane", -w/2+.02, w/2-.02, -h/2+.02, h/2-.02, -depth-.03, -depth+.045, glass)])
    return cu, turn(fr), gl

def scaled(o, k):
    """The same shapes k times as large."""
    if isinstance(o, list): return [scaled(v, k) for v in o]
    if not isinstance(o, dict): return o
    mul = lambda v: [mul(q) for q in v] if isinstance(v, (list, tuple)) else r5(v*k)
    r = {}
    for key, v in o.items():
        if key in ("at", "size", "from", "to", "radius", "blend", "profile", "steps"): r[key] = mul(v)
        elif key == "repeat": r[key] = scaled(v, k)
        elif key == "children": r[key] = scaled(v, k)
        else: r[key] = v
    return r

# ====================================================================== MUSEUM
@design("everyday/architecture/buildings/museum")
def museum():
    ST, ST_D, ST_L, SH = "#e4dccb", "#b9ae99", "#f1ebde", "#8d8372"
    PAV, PAV_D = "#a9a59c", "#8c887f"
    RT, RT_D = "#b4503a", "#8d3a2a"
    BR, BR_D, BR_L = "#7a5830", "#52391d", "#b58a48"
    GL = "#5f7f97"
    Y = .9   # floor of the building
    conc = [bx("podium", -7.1, 7.1, 0, .72, -3.9, 2.55, PAV, round=.01),
            bx("podium_cap", -7.2, 7.2, .72, Y, -4.0, 2.65, ST_D, round=.02)]
    for i in range(5):
        conc.append(bx(f"step{i}", -4.3+.06*i, 4.3-.06*i, 0, Y-.18*i-.005, 2.4, 2.95+.34*i, PAV if i % 2 else "#b4b0a6", round=.015))
    conc.append(grp("cheeks", [bx("cheek", 4.3, 4.85, 0, .95, 2.4, 4.4, PAV_D, round=.03), bx("cap", 4.24, 4.91, .95, 1.1, 2.35, 4.46, ST_D, round=.1),
                               lx("urn", (4.57, 1.45, 4.0), [(.16, -.36), (.1, -.24), (.12, -.14), (.28, .08), (.26, .2), (.16, .26), (.2, .36)], ST_D)], mirror="x"))
    conc.append(grp("joints", [bx("j", -.02, .02, .0, .7, -5, 5, PAV_D)], repeat=lin(9, 1, 1, 1.6, 0, 0), mode="seam", blend=.03))
    marble = [bx("cella", -4.0, 4.0, Y, 5.1, -3.5, .7, ST),
              bx("wings", 3.9, 6.8, Y, 4.2, -3.4, .35, ST, mirror="x"),
              bx("base_course", -4.08, 4.08, Y, Y+.35, -3.58, .78, ST_D), bx("base_wing", 3.9, 6.88, Y, Y+.35, -3.48, .43, ST_D, mirror="x")]
    frames, glass = [], []
    specs = []
    # wing fronts, ends and backs
    for nm, at, yaw, nx, sx, mx in (("wf", (5.35, 2.65, .35), 0, 2, 1.25, "x"), ("we", (6.8, 2.65, -1.52), 90, 3, 1.15, "x"), ("wb", (5.35, 2.65, -3.4), 180, 2, 1.25, "x")):
        specs.append(bays(nm, at, yaw, nx, sx, 2, 1.55, .62, .95, SH, ST_L, depth=.2, mx=mx, glass=GL))
    specs.append(bays("back", (0, 2.75, -3.5), 180, 4, 1.7, 2, 1.8, .7, 1.2, SH, ST_L, depth=.2, glass=GL))
    specs.append(bays("front_side", (2.85, 3.95, .7), 0, 1, 1, 1, 1, .72, 1.0, SH, ST_L, depth=.2, mx="x", glass=GL))
    specs.append(bays("front_low", (2.85, 2.1, .7), 0, 1, 1, 1, 1, .72, 1.25, SH, ST_L, depth=.2, mx="x", glass=GL))
    for cu, fr, gl in specs:
        marble.append(cu); frames.append(fr); glass.append(gl)
    # tall door opening
    marble.append(cut("door_cut", [bx("hole", -.95, .95, Y, 4.15, .35, 1.2, SH)]))
    frames += [grp("door_frame", [bx("o", -1.18, 1.18, Y, 4.4, .66, .82, ST_L), bx("i", -.95, .95, Y-.1, 4.15, 0, 2, ST_L, mode="sub")]),
               bx("door_hood", -1.3, 1.3, 4.4, 4.56, .66, .98, ST_L, round=.05), bx("door_hood2", -1.2, 1.2, 4.56, 4.64, .66, .9, ST_D),
               grp("consoles", [bx("c", 1.02, 1.16, 4.1, 4.4, .7, .92, ST_D, round=.3)], mirror="x")]
    marble += frames
    marble.append(grp("wing_top", [bx("frieze", 3.9, 6.9, 4.2, 4.42, -3.5, .45, ST_L), bx("cornice", 3.9, 7.02, 4.42, 4.58, -3.62, .57, ST_L, round=.08),
                                   bx("parapet", 6.62, 6.86, 4.58, 4.95, -3.46, .41, ST), bx("parapet_f", 4.05, 6.86, 4.58, 4.95, .17, .41, ST), bx("parapet_b", 4.05, 6.86, 4.58, 4.95, -3.46, -3.22, ST),
                                   bx("cap", 6.56, 6.94, 4.95, 5.06, -3.52, .47, ST_L, round=.1), bx("cap_f", 4.0, 6.94, 4.95, 5.06, .11, .47, ST_L, round=.1), bx("cap_b", 4.0, 6.94, 4.95, 5.06, -3.52, -3.16, ST_L, round=.1)], mirror="x"))
    marble.append(grp("wing_pilasters", [bx("p", -.14, .14, Y, 4.2, -.02, .12, ST_L), bx("pc", -.19, .19, 3.95, 4.2, -.02, .16, ST_L, round=.1)], at=[5.35, 0, .34], repeat=lin(3, 1, 1, 1.32, 0, 0)))
    marble[-1] = grp("wp", [marble[-1]], mirror="x")
    # six fluted columns
    H0, H1 = Y, 4.62
    shaft = grp("shaft", [lx("s", (0, (H0+H1)/2, 0), [(.285, -1.55), (.29, -.6), (.27, .4), (.232, 1.5)], ST_L),
                          grp("flutes", [cyly("f", H0+.38, H1-.42, .045, ST_D, round=.9)], repeat=rad(14, .29), mode="sub")])
    column = grp("column", [shaft, bx("plinth", -.4, .4, H0, H0+.14, -.4, .4, ST), cyly("torus", H0+.13, H0+.27, .37, ST_L, round=.9), cyly("fillet", H0+.27, H0+.33, .31, ST),
                            cyly("neck", H1-.36, H1-.3, .285, ST, round=.4), lx("echinus", (0, H1-.17, 0), [(.23, -.08), (.3, 0), (.38, .07)], ST_L),
                            bx("abacus", -.41, .41, H1-.11, H1+.02, -.41, .41, ST, round=.03)], at=[0, 0, 1.95], repeat=lin(6, 1, 1, 1.42, 0, 0))
    marble.append(column)
    marble.append(grp("antae", [bx("p", 3.55, 4.05, Y, 4.62, .6, .84, ST_L), bx("c", 3.5, 4.1, 4.4, 4.62, .6, .9, ST_L, round=.05)], mirror="x"))
    # entablature
    marble += [bx("architrave", -4.02, 4.02, 4.6, 4.98, -3.5, 2.34, ST_L), bx("taenia", -4.08, 4.08, 4.98, 5.06, -3.56, 2.4, ST),
               bx("frieze", -3.98, 3.98, 5.06, 5.46, -3.46, 2.3, ST),
               grp("triglyphs", [grp("t", [bx("b", -.14, .14, 5.07, 5.45, 2.27, 2.37, ST_L), bx("g", -.07, -.03, 5.1, 5.42, 2.33, 2.5, ST_D, mode="sub"), bx("g2", .03, .07, 5.1, 5.42, 2.33, 2.5, ST_D, mode="sub")])], repeat=lin(11, 1, 1, .752, 0, 0)),
               grp("metopes", [cylz("m", 2.27, 2.35, .12, ST_L, y=5.26, round=.4), cylz("mb", 2.3, 2.38, .045, ST_D, y=5.26, round=.6)], repeat=lin(10, 1, 1, .752, 0, 0)),
               grp("dentils", [bx("d", -.07, .07, 5.46, 5.58, 2.2, 2.46, ST_L)], repeat=lin(27, 1, 1, .31, 0, 0)),
               bx("cornice", -4.3, 4.3, 5.58, 5.76, -3.72, 2.62, ST_L, round=.06)]
    # gable and tympanum
    y0, y1 = 5.74, 7.35
    marble += [poly("gable", [(-4.15, y0), (4.15, y0), (0, y1)], "xy", ST, depth=(1.7, 2.34)),
               poly("tympanum_cut", [(-3.35, y0+.14), (3.35, y0+.14), (0, y1-.22)], "xy", ST_D, depth=(2.16, 3), mode="sub"),
               poly("back_gable", [(-4.15, y0), (4.15, y0), (0, y1)], "xy", ST, depth=(-3.6, -3.3))]
    ang = math.degrees(math.atan2(y1-y0, 4.15)); ln = math.hypot(4.15, y1-y0)
    for sg in (1, -1):
        for nm, z0, z1 in (("rake_f", 2.1, 2.6), ("rake_b", -3.7, -3.24)):
            marble.append(box(f"{nm}{sg}", P(sg*2.09, (y0+y1)/2+.09, (z0+z1)/2), P(ln+.2, .17, z1-z0), ST_L, rotate=[0, 0, -sg*ang], round=.05))
    # carved scene: a wreath, two seated scrolls, urns and discs
    Z = 2.22
    scene = [torus("wreath", (0, 6.4, Z), .3, .09, ST_L, rotate=[90, 0, 0]), ball("boss", [0, 6.4, 2.15], [.28, .28, .26], ST_L),
             grp("side", [torus("scroll", (.72, 6.2, Z), .17, .07, ST_L, rotate=[90, 0, 0]), ball("eye", [.72, 6.2, 2.17], .12, ST_L),
                          rod("vine", (.42, 6.4, Z), (.72, 6.43, Z), .05, ST_L), rod("vine2", (.86, 6.3, Z), (1.3, 6.02, Z), .06, ST_L),
                          lx("urn", (1.62, 6.14, 2.2), [(.09, -.26), (.05, -.16), (.17, .02), (.13, .1), (.07, .14), (.11, .22)], ST_L),
                          torus("curl", (2.12, 6.03, Z), .1, .05, ST_L, rotate=[90, 0, 0]), rod("leaf", (2.28, 5.98, Z), (2.85, 5.93, Z), .05, ST_L),
                          rod("leaf2", (1.95, 6.2, Z), (2.3, 6.1, Z), .045, ST_L)], mirror="x"),
             bx("ledge", -3.1, 3.1, 5.86, 5.93, 2.12, 2.3, ST_L)]
    marble += scene
    marble.append(grp("acroteria", [bx("b", 3.9, 4.3, 5.75, 6.0, 2.1, 2.55, ST), lx("a", (4.1, 6.22, 2.32), [(.14, -.24), (.08, -.14), (.18, .06), (.0, .26)], ST_L)], mirror="x"))
    marble += [bx("top_b", -.22, .22, 7.32, 7.55, 2.05, 2.55, ST), lx("top_a", (0, 7.75, 2.3), [(.13, -.22), (.08, -.1), (.2, .05), (0, .28)], ST_L)]
    # ashlar joints on the walls
    marble.insert(6, grp("courses", [bx("c", -7.5, 7.5, -.012, .012, -5, .72, ST_D)], at=[0, 2.85, 0], repeat=lin(1, 6, 1, 0, .46, 0), mode="seam", blend=.03))
    # roofs
    tile = []
    ra = math.degrees(math.atan2(1.5, 4.05)); rl = math.hypot(4.05, 1.5)
    for sg in (1, -1):
        cx_, cy_ = sg*2.03, 5.75+.75
        tile.append(grp(f"slope{sg}", [bx("deck", -rl/2-.05, rl/2+.05, -.07, .07, -3.3, 2.1, RT),
                                       grp("rolls", [cylx("r", -rl/2-.05, rl/2+.05, .055, RT_D, y=.07, round=.3)], at=[0, 0, -.6], repeat=lin(1, 1, 17, 0, 0, .315)),
                                       grp("courses", [bx("c", -.012, .012, .02, .2, -3.3, 2.1, RT_D)], repeat=lin(8, 1, 1, .48, 0, 0), mode="seam", blend=.035)], at=P(cx_, cy_, 0), rotate=[0, 0, -sg*ra]))
    tile.append(cylz("ridge", -3.35, 2.12, .11, RT_D, y=7.3, round=.3))
    wing_roof = grp("wing_roof", [poly("hip", [(4.0, 4.55), (6.66, 4.55), (6.0, 5.35), (4.0, 5.35)], "xy", RT, depth=(-3.25, .2)),
                                  box("front_slope", [5.3, 5.55, .2], [3.4, 1.0, 1.9], RT, rotate=[40, 0, 0], mode="sub"),
                                  box("back_slope", [5.3, 5.55, -3.25], [3.4, 1.0, 1.9], RT, rotate=[-40, 0, 0], mode="sub"),
                                  grp("ribs", [bx("s", -.014, .014, 4.6, 6, -4, 1, RT_D)], at=[5.3, 0, 0], repeat=lin(10, 1, 1, .26, 0, 0), mode="seam", blend=.045),
                                  grp("rows", [bx("s", 3, 7, -.012, .012, -4, 1, RT_D)], at=[0, 4.98, 0], repeat=lin(1, 3, 1, 0, .24, 0), mode="seam", blend=.035)], mirror="x")
    tile.append(wing_roof)
    doors, parts = {}, {}
    for nm, sg in (("left", -1), ("right", 1)):
        leaf = grp(nm, [bx("leaf", .006, .93, Y+.01, 4.13, .62, .72, BR),
                        cut("panels", [grp("p", [bx("pan", .13, .8, -.36, .36, .69, .9, BR_D)], at=[0, 2.52, 0], repeat=lin(1, 3, 1, 0, .98, 0))]),
                        grp("bosses", [bx("b", .29, .64, -.2, .2, .67, .715, BR, round=.15), ball("s", [.465, 0, .72], [.13, .13, .07], BR_L)], at=[0, 2.52, 0], repeat=lin(1, 3, 1, 0, .98, 0)),
                        torus("knocker", (.16, 2.05, .77), .07, .022, BR_L, rotate=[90, 0, 0]), ball("knob", [.16, 2.13, .74], .07, BR_L)])
        if sg < 0: leaf = grp(nm+"_m", [leaf], rotate=[0, 0, 0])
        if sg < 0:
            def neg(s):
                s = dict(s)
                if "at" in s: s["at"] = [-s["at"][0], s["at"][1], s["at"][2]]
                if "children" in s: s["children"] = [neg(c) for c in s["children"]]
                return s
            leaf = neg(leaf)
        doors["Bronze_door_"+nm] = [leaf]
        parts["door_"+nm] = hinge(["Bronze_door_"+nm], (sg*.94, 2.5, .68))
    mats = {"Marble": {"material": "marble", "hollow": True}, "Concrete": "concrete", "Roof_tile": "roof_tile", "Clear_glass": "clear_glass", **{k: "bronze" for k in doors}}
    layers = [L("Marble", marble, .8), L("Concrete", conc, .9), L("Roof_tile", tile, .75), L("Clear_glass", glass, .1, .1), *[L(k, v, .4, .6) for k, v in doors.items()]]
    return ("Temple-fronted museum, 14 m wide. Mass: cella, two wings, podium. Cut: set-in windows, tall doorway, tympanum, ashlar joints. Repeats: six fluted columns, triglyphs, dentils, roof tiles. "
            "Added: wide steps with urns, carved wreath scene, red tiled gable and hip roofs, two bronze door leaves."), tg_(DIRS["museum"], mats, parts), layers

# ====================================================================== CINEMA
@design("everyday/architecture/buildings/cinema")
def cinema():
    CR, CR_D, CR_L = "#e8d7b0", "#c4ab7c", "#f4ead0"
    BK, BK_D = "#a9513c", "#d8b8a2"
    RD, RD_D, RD_L = "#c8292c", "#8c1b21", "#e24a45"
    GD = "#e4b23c"; ST, ST_D = "#c9d0d6", "#6c747d"; DK = "#2b2a2e"
    WD, WD_D = "#6b3f26", "#472817"
    PV, PV_D = "#a5a29b", "#7d7a74"
    conc = [bx("pavement", -4.5, 4.5, 0, .2, -3.4, 4.3, PV, round=.03),
            grp("slabs", [bx("j", -.015, .015, 0, .5, -5, 6, PV_D)], repeat=lin(7, 1, 1, 1.25, 0, 0), mode="seam", blend=.03),
            bx("roof", -3.72, 3.72, 4.45, 4.62, -2.92, 2.25, "#8b8884"),
            bx("coping_s", 3.66, 3.98, 4.85, 5.0, -3.1, 2.4, PV, round=.1, mirror="x"), bx("coping_b", -3.98, 3.98, 4.85, 5.0, -3.12, -2.78, PV, round=.1),
            grp("ac", [bx("unit", -2.6, -1.4, 4.6, 5.15, -1.7, -.7, "#b7bbbd", round=.08), cyly("fan", 5.13, 5.2, .36, ST_D, x=-2.0, z=-1.2),
                       bx("louvre", -2.45, -1.55, 4.7, 4.76, -.73, -.66, ST_D, repeat=lin(1, 3, 1, 0, .12, 0)), cyly("vent", 4.6, 5.0, .14, "#b7bbbd", x=1.9, z=-2.0), cyly("cap", 5.0, 5.08, .22, ST_D, x=1.9, z=-2.0, round=.3)])]
    brick = [bx("shell", -3.85, 3.85, .2, 4.85, -3.0, 2.35, BK),
             bx("roof_well", -3.6, 3.6, 4.45, 5.2, -2.75, 2.2, BK_D, mode="sub"),
             grp("beds", [bx("c", -5, 5, -.011, .011, -4, 2.3, BK_D)], at=[0, 2.45, 0], repeat=lin(1, 15, 1, 0, .3, 0), mode="seam", blend=.035),
             grp("heads_a", [bx("h", -.012, .012, -.15, .15, -5, 5, BK_D)], at=[0, 2.45, -.4], rotate=[0, 90, 0], repeat=lin(9, 8, 1, .6, .6, 0), mode="seam", blend=.03),
             grp("heads_b", [bx("h", -.012, .012, -.15, .15, -.5, .5, BK_D)], at=[0, 2.75, -2.9], repeat=lin(12, 7, 1, .6, .6, 0), mode="seam", blend=.03),
             cut("side_door_cut", [bx("h", 3.65, 4.5, .2, 2.5, -1.9, -.8, "#5d2c21")]),
             cut("lobby_b", [bx("h", -1.55, 1.55, .2, 2.75, 1.95, 3.2, "#7a3528")])]
    brick.append(grp("piers", [bx("p", 3.7, 4.0, .2, 4.85, -.05, .3, BK), bx("p2", 3.7, 4.0, .2, 4.85, -2.95, -2.65, BK)], mirror="x"))
    # front of cream plaster, stepped
    front = [bx("lower", -3.95, 3.95, .2, 4.95, 2.3, 2.75, CR), bx("mid", -2.55, 2.55, 4.9, 5.65, 2.3, 2.75, CR), bx("upper", -1.45, 1.45, 5.6, 6.3, 2.3, 2.75, CR),
             cut("lobby", [bx("h", -1.55, 1.55, .2, 2.75, 1.95, 3.2, CR_D)]),
             cut("ticket", [bx("h", -2.62, -1.92, 1.15, 2.2, 2.45, 3.2, "#4b3a2c")]),
             grp("pil_grooves", [bx("g", -.06, .06, 3.75, 4.7, 2.66, 3, CR_D)], at=[2.9, 0, 0], repeat=lin(4, 1, 1, .3, 0, 0), mode="sub"),
             grp("pil_grooves_l", [bx("g", -.06, .06, 3.75, 4.7, 2.66, 3, CR_D)], at=[-2.9, 0, 0], repeat=lin(4, 1, 1, .3, 0, 0), mode="sub"),
             grp("mid_grooves", [bx("g", -.07, .07, 4.2, 5.35, 2.66, 3, CR_D, round=.5)], at=[1.9, 0, 0], repeat=lin(3, 1, 1, .34, 0, 0), mode="sub"),
             grp("mid_grooves_l", [bx("g", -.07, .07, 4.2, 5.35, 2.66, 3, CR_D, round=.5)], at=[-1.9, 0, 0], repeat=lin(3, 1, 1, .34, 0, 0), mode="sub"),
             grp("caps", [bx("c1", 2.5, 4.05, 4.9, 5.1, 2.22, 2.88, CR_L, round=.1), bx("c2", 1.4, 2.65, 5.6, 5.8, 2.22, 2.88, CR_L, round=.1), bx("c3", .3, 1.55, 6.25, 6.45, 2.22, 2.88, CR_L, round=.1),
                          bx("pier", 3.55, 4.02, .2, 4.95, 2.6, 2.86, CR_L), bx("pier_base", 3.5, 4.06, .2, .75, 2.55, 2.9, CR_D),
                          bx("pier2", 1.55, 1.9, .2, 2.8, 2.6, 2.86, CR_L)], mirror="x")]
    fx = []
    # red canopy, slightly pointed to the front
    canopy = [poly("body", [(-3.7, 2.7), (-.0, 2.7), (3.7, 2.7), (3.7, 3.55), (-3.7, 3.55)][0:1]+[(3.7, 2.7), (3.7, 3.55), (-3.7, 3.55)], "xy", RD, depth=(2.6, 3.85)),
              bx("top_trim", -3.8, 3.8, 3.52, 3.66, 2.6, 3.95, RD_D, round=.1), bx("bot_trim", -3.8, 3.8, 2.62, 2.76, 2.6, 3.95, RD_D, round=.1),
              cut("panel_rec", [bx("f", -3.35, -.12, 2.86, 3.42, 3.8, 4.2, RD_D), bx("f2", .12, 3.35, 2.86, 3.42, 3.8, 4.2, RD_D)]),
              bx("soffit_rec", -3.5, 3.5, 2.5, 2.66, 2.8, 3.7, RD_D, mode="sub"),
              bx("panel", .2, 3.27, 2.93, 3.35, 3.78, 3.84, CR_L, round=.05, mirror="x"),
              grp("side_rec", [bx("s", 3.66, 4, 2.86, 3.42, 2.85, 3.7, RD_D)], mirror="x", mode="sub"),
              bx("side_panel", 3.63, 3.7, 2.93, 3.35, 2.92, 3.63, CR_L, mirror="x"),
              rod("stay_l", (-3.2, 4.5, 2.7), (-3.2, 3.62, 3.7), .035, ST_D), rod("stay_r", (3.2, 4.5, 2.7), (3.2, 3.62, 3.7), .035, ST_D)]
    lamps = [grp("row_top", [ball("b", [0, 3.48, 3.88], .13, "#ffe9a0")], repeat=lin(22, 1, 1, .33, 0, 0)),
             grp("row_low", [ball("b", [0, 2.8, 3.88], .13, "#ffe9a0")], repeat=lin(22, 1, 1, .33, 0, 0)),
             grp("row_under", [ball("b", [0, 2.66, 0], .16, "#ffe9a0")], at=[0, 0, 3.45], repeat=lin(10, 1, 1, .7, 0, 0))]
    # film reel standing on the canopy, fin behind it
    RY, RZ = 4.55, 3.2
    sign = [grp("reel", [cylz("disc", RZ-.14, RZ+.14, .92, ST, y=RY, round=.12),
                         cylz("recess_f", RZ+.07, RZ+.3, .76, ST_D, y=RY, mode="sub"), cylz("recess_b", RZ-.3, RZ-.07, .76, ST_D, y=RY, mode="sub"),
                         grp("holes", [cylz("h", -.5, .5, .21, DK)], at=[0, RY, RZ], repeat=rad(6, .46, "z"), mode="sub"),
                         torus("rim_f", (0, RY, RZ+.12), .83, .065, ST, rotate=[90, 0, 0]), torus("rim_b", (0, RY, RZ-.12), .83, .065, ST, rotate=[90, 0, 0]),
                         cylz("hub", RZ-.18, RZ+.19, .17, GD, y=RY, round=.3), cylz("pin", RZ+.1, RZ+.25, .065, DK, y=RY, round=.3),
                         grp("hub_holes", [ball("h", [0, 0, 0], .06, ST_D)], at=[0, RY, RZ+.1], repeat=rad(6, .26, "z"))]),
            bx("foot", -.5, .5, 3.62, 3.78, 2.95, 3.45, ST_D, round=.2), grp("legs", [bx("l", .25, .42, 3.6, 4.0, 3.08, 3.32, ST_D)], mirror="x"),
            bx("fin", -.27, .27, 4.3, 7.25, 2.72, 3.02, RD), cylz("fin_top", 2.72, 3.02, .27, RD, y=7.25),
            bx("fin_rib", -.14, .14, 5.55, 7.15, 2.98, 3.08, RD_D, round=.2), ball("finial", [0, 7.6, 2.87], .2, GD), rod("finial_stem", (0, 7.45, 2.87), (0, 7.6, 2.87), .04, GD),
            grp("fin_edges", [bx("e", .24, .34, 4.3, 7.25, 2.8, 2.94, GD)], mirror="x")]
    lamps.append(grp("fin_bulbs", [ball("b", [0, 0, 3.1], .15, "#ffe9a0")], at=[0, 6.35, 0], repeat=lin(1, 6, 1, 0, .3, 0)))
    # doors
    glass = [bx("window_t", -2.6, -1.94, 1.17, 2.18, 2.48, 2.54, "#86a9bd")]
    frames = [bx("transom", -1.55, 1.55, 2.38, 2.48, 2.0, 2.2, WD_D), bx("over_glass_bar", -.04, .04, 2.45, 2.75, 2.0, 2.18, WD_D),
              bx("jamb", 1.45, 1.57, .2, 2.75, 1.98, 2.22, WD_D, mirror="x"), bx("mid_post", -.05, .05, .2, 2.4, 1.98, 2.14, WD_D)]
    glass.append(bx("over_door", -1.5, 1.5, 2.44, 2.77, 2.04, 2.09, "#86a9bd"))
    doors, parts = {}, {}
    for nm, sg in (("left", -1), ("right", 1)):
        x0, x1 = sorted((sg*.06, sg*1.44))
        doors["Wood_door_"+nm] = [grp("leaf", [bx("f", x0, x1, .21, 2.37, 2.02, 2.12, WD), bx("h", x0+.14, x1-.14, .55, 2.23, 1.8, 2.4, WD_D, mode="sub"),
                                               bx("kick", x0+.1, x1-.1, .26, .46, 2.1, 2.135, GD)]),
                                  rod("handle", (sg*.22, 1.05, 2.19), (sg*.22, 1.55, 2.19), .03, GD), rod("s1", (sg*.22, 1.1, 2.1), (sg*.22, 1.1, 2.19), .022, GD), rod("s2", (sg*.22, 1.5, 2.1), (sg*.22, 1.5, 2.19), .022, GD)]
        doors["Clear_glass_door_"+nm] = [bx("g", x0+.1, x1-.1, .51, 2.27, 2.045, 2.085, "#86a9bd")]
        parts["door_"+nm] = hinge(["Wood_door_"+nm, "Clear_glass_door_"+nm], (sg*1.45, 1.3, 2.07))
    # ticket window trim, posters
    frames += [grp("ticket_frame", [bx("o", -2.72, -1.82, 1.05, 2.3, 2.72, 2.81, WD), bx("i", -2.6, -1.94, 1.17, 2.18, 2.5, 3, WD, mode="sub")]),
               bx("counter", -2.76, -1.78, 1.02, 1.12, 2.7, 3.02, GD, round=.2), bx("bar", -2.62, -1.92, 1.62, 1.68, 2.52, 2.6, GD),
               bx("speak", -2.44, -2.1, 1.38, 1.6, 2.53, 2.6, GD, round=.4)]
    frames.append(cut("speak_slots", [bx("s", -2.4, -2.14, -.015, .015, 2.57, 2.7, DK)], at=[0, 1.49, 0], repeat=lin(1, 3, 1, 0, .06, 0)))
    paper = []
    for nm, x in (("pl", -3.15), ("pr", 2.72)):
        xx = x
        if nm == "pr": frames.append(grp("frame_"+nm, [bx("o", -.55, .55, .72, 2.4, 2.72, 2.83, GD, round=.05), bx("i", -.45, .45, .82, 2.3, 2.79, 3, DK, mode="sub")], at=[xx, 0, 0]))
        else: frames.append(grp("frame_"+nm, [bx("o", -.4, .4, .72, 2.4, 2.72, 2.83, GD, round=.05), bx("i", -.31, .31, .82, 2.3, 2.79, 3, DK, mode="sub")], at=[xx, 0, 0]))
    def poster(x, hw, sky, land, sun):
        return grp("poster", [bx("sheet", -hw, hw, .83, 2.29, 2.75, 2.8, sky),
                              poly("hill", [(-hw, .83), (hw, .83), (hw, 1.3), (-.05, 1.65), (-hw, 1.15)][::1], "xy", land, depth=(2.77, 2.815)),
                              cylz("sun", 2.77, 2.82, .12, sun, x=hw*.35, y=1.95), bx("strip", -hw, hw, .9, 1.02, 2.77, 2.825, CR_L)], at=[x, 0, 0])
    paper += [poster(-3.15, .32, "#3f7fc1", "#2f7a47", "#ffd24a"), poster(2.72, .46, "#c2493f", "#3a2e55", "#f6e3b0")]
    frames.append(grp("side_door", [bx("leaf", 3.68, 3.76, .2, 2.46, -1.86, -.84, ST_D), cut("rec", [bx("r", 3.73, 4, 1.45, 2.25, -1.7, -1.0, "#565d65"), bx("r2", 3.73, 4, .45, 1.2, -1.7, -1.0, "#565d65")]),
                                    ball("knob", [3.8, 1.3, -1.02], .09, GD), bx("hood", 3.8, 4.2, 2.58, 2.66, -2.05, -.65, RD_D, round=.2)]))
    mats = {"Plaster": {"material": "plaster", "hollow": True}, "Brick": {"material": "brick", "hollow": True}, "Concrete": "concrete", "Steel_canopy": {"material": "steel", "finish": ["painted"]},
            "Steel_sign": "steel", "Lamp": "lamp", "Wood_doors": "wood", "Clear_glass": "clear_glass", "Paper": "paper"}
    for k in doors: mats[k] = "wood" if k.startswith("Wood") else "clear_glass"
    layers = [L("Plaster", front, .85), L("Brick", brick, .9), L("Concrete", conc, .9), L("Steel_canopy", canopy, .4, .3), L("Steel_sign", sign, .35, .5), L("Lamp", lamps, .3),
              L("Wood_doors", frames, .55), L("Clear_glass", glass, .08, .1), L("Paper", paper, .8),
              *[L(k, v, .55 if k.startswith("Wood") else .08) for k, v in doors.items()]]
    return ("Small cinema 9 m wide. Mass: brick block with a stepped plaster front. Cut: lobby, ticket window, fluted front, brick courses. Added: red canopy with bulb rows and blank panels, "
            "film reel sign with holes and rim, tall red fin, glazed double doors, two framed picture posters, side door."), tg_(DIRS["cinema"], mats, parts), layers

# ====================================================================== APARTMENT BUILDING
@design("everyday/architecture/buildings/apartment_building")
def apartment_building():
    BK, BK_D, MOR = "#a8503a", "#7e3628", "#c98f77"
    CN, CN_D, CN_L = "#d8d2c4", "#a7a094", "#e9e4d9"
    IR, IR_L = "#33373d", "#6a7078"
    GR, GR_D = "#2f8a4e", "#1f6337"
    POT, LF, LF2 = "#c0663c", "#3f8b3a", "#57a447"
    WD, WD_D = "#9a6a40", "#6e4827"
    FH, B = 2.72, .45  # floor height, plinth
    TOP = B+4*FH+.2
    fy = lambda i: B+FH*i  # floor level i
    brick = [bx("block", -4.2, 4.2, 0, TOP, -2.9, 2.7, BK),
             grp("beds", [bx("c", -5, 5, -.012, .012, -4, 4, MOR)], at=[0, 6.4, 0], repeat=lin(1, 30, 1, 0, .39, 0), mode="seam", blend=.03),
             bx("roof_well", -3.9, 3.9, TOP-.1, TOP+1, -2.6, 2.4, BK_D, mode="sub"),
             cut("door_way", [bx("h", -.75, .75, B, B+2.7, 2.5, 3.5, BK_D)])]
    glass, wood, conc = [], [], []
    def add(t):
        brick.append(t[0]); conc.append(t[1]); glass.append(t[2])
    mid = (fy(1)+fy(3))/2
    add(bays("f_mid", (0, mid+1.55, 2.7), 0, 1, 1, 3, FH, 1.2, 1.45, "#4a2a22", CN_L, glass="#7fa3bd"))
    add(bays("f_side", (2.7, mid+1.2, 2.7), 0, 1, 1, 3, FH, 1.25, 2.2, "#4a2a22", CN_L, mx="x", sill=False, rows=3, glass="#7fa3bd"))
    add(bays("ground", (2.7, fy(0)+1.55, 2.7), 0, 1, 1, 1, 1, 1.25, 1.5, "#4a2a22", CN_L, mx="x", glass="#7fa3bd"))
    add(bays("sides", (4.2, fy(0)+1.55+1.5*FH, -.1), 90, 2, 2.4, 4, FH, .95, 1.45, "#4a2a22", CN_L, mx="x", glass="#7fa3bd"))
    add(bays("back", (0, fy(0)+1.55+1.5*FH, -2.9), 180, 3, 2.7, 4, FH, 1.0, 1.45, "#4a2a22", CN_L, glass="#7fa3bd"))
    conc += [bx("plinth", -4.3, 4.3, 0, B+.05, -3.0, 2.8, CN_D, round=.01),
             cut("door_gap", [bx("h", -.75, .75, B, B+2.7, 2.5, 3.5, CN_D)]),
             grp("band", [bx("f", -4.28, 4.28, -.11, .11, 2.62, 2.79, CN), bx("b", -4.28, 4.28, -.11, .11, -2.99, -2.82, CN), bx("s", 4.12, 4.29, -.11, .11, -2.98, 2.78, CN, mirror="x")], at=[0, fy(1)-.05, 0]),
             grp("cornice", [bx("f", -4.5, 4.5, TOP-.1, TOP+.18, 2.45, 3.0, CN_L, round=.1), bx("b", -4.5, 4.5, TOP-.1, TOP+.18, -3.2, -2.65, CN_L, round=.1), bx("s", 3.95, 4.5, TOP-.1, TOP+.18, -3.15, 2.95, CN_L, round=.1, mirror="x"),
                             bx("ff", -4.32, 4.32, TOP-.34, TOP-.1, 2.6, 2.8, CN), bx("fs", 4.1, 4.32, TOP-.34, TOP-.1, -3.0, 2.8, CN, mirror="x")]),
             bx("dentil", -.09, .09, TOP-.28, TOP-.08, 2.7, 2.92, CN_L, repeat=lin(27, 1, 1, .32, 0, 0)),
             bx("parapet_f", -4.2, 4.2, TOP+.16, TOP+.55, 2.42, 2.68, CN_D), bx("parapet_b", -4.2, 4.2, TOP+.16, TOP+.55, -2.88, -2.62, CN_D), bx("parapet_s", 3.92, 4.18, TOP+.16, TOP+.55, -2.85, 2.65, CN_D, mirror="x"),
             bx("roof_deck", -3.95, 3.95, TOP-.25, TOP-.02, -2.65, 2.45, "#77746e"),
             # front steps and portico
             bx("step0", -1.55, 1.55, 0, .15, 2.7, 3.85, CN, round=.05), bx("step1", -1.35, 1.35, 0, .30, 2.7, 3.55, CN_L, round=.05), bx("step2", -1.15, 1.15, 0, B+.02, 2.65, 3.25, CN, round=.05),
             bx("jamb", .75, .98, B, B+2.75, 2.66, 2.86, CN_L, mirror="x"), bx("lintel", -1.1, 1.1, B+2.7, B+2.95, 2.66, 2.9, CN_L, round=.05), bx("hood", -1.3, 1.3, B+2.95, B+3.1, 2.6, 3.35, CN_L, round=.2),
             bx("console", .98, 1.12, B+2.55, B+2.95, 2.68, 3.05, CN, round=.3, mirror="x")]
    # balconies: slab and rails, floors 2-4 at both sides
    steel = []
    bal = [bx("slab", -.98, .98, -.14, .02, 2.65, 3.62, CN, round=.05), bx("corbel", .6, .78, -.38, -.12, 2.65, 3.05, CN_D, round=.2, mirror="x")]
    rail = [bx("top_f", -.96, .96, .92, 1.0, 3.5, 3.6, IR, round=.3), bx("top_s", .87, .96, .92, 1.0, 2.7, 3.55, IR, round=.3, mirror="x"),
            bx("bot_f", -.94, .94, .1, .16, 3.52, 3.58, IR),
            grp("posts_f", [rod("p", (0, 0, 3.55), (0, .95, 3.55), .028, IR, rd=0)], repeat=lin(11, 1, 1, .183, 0, 0)),
            grp("posts_s", [rod("p", (.91, 0, 2.88), (.91, .95, 2.88), .028, IR, rd=0)], repeat=None) if False else grp("posts_s", [rod("p", (.91, 0, z), (.91, .95, z), .028, IR, rd=0) for z in (2.9, 3.12, 3.33)], mirror="x")]
    rnd = random.Random(7)
    pots, leaves = [], []
    for i in (1, 2, 3):
        y = fy(i)+.1
        conc.append(grp(f"bal{i}", bal, at=[0, y, 0], mirror=None) if False else grp(f"bal{i}", [grp("one", bal, at=[2.7, 0, 0])], at=[0, y, 0], mirror="x"))
        steel.append(grp(f"rail{i}", [grp("one", rail, at=[2.7, 0, 0])], at=[0, y, 0], mirror="x"))
        for sg in (-1, 1):
            x = sg*2.7+rnd.choice((-.55, .55, .45))
            pots.append(lx(f"pot{i}{sg}", (x, y+.19, 3.28), [(.12, -.18), (.19, .12), (.21, .13), (.21, .18)], POT))
            for k in range(5):
                leaves.append(ball(f"leaf{i}{sg}{k}", P(x+rnd.uniform(-.14, .14), y+.42+rnd.uniform(0, .22), 3.28+rnd.uniform(-.09, .09)), P(.24, .3, .22), LF if k % 2 else LF2))
            leaves.append(rod(f"stem{i}{sg}", (x, y+.3, 3.28), (x, y+.55, 3.28), .04, LF))
    # fire stairs on the back
    for i in (1, 2, 3):
        y = fy(i)+.55
        steel.append(grp(f"escape{i}", [bx("deck", -2.0, 2.0, -.06, .02, -3.85, -2.85, IR),
                                        grp("slats", [bx("s", -.02, .02, -.2, .2, -3.8, -2.95, IR_L)], repeat=lin(12, 1, 1, .32, 0, 0), mode="sub"),
                                        bx("rail", -2.0, 2.0, .9, .97, -3.87, -3.8, IR), bx("rail_s", 1.93, 2.0, .9, .97, -3.85, -2.9, IR, mirror="x"),
                                        grp("posts", [rod("p", (0, 0, -3.83), (0, .93, -3.83), .03, IR, rd=0)], repeat=lin(9, 1, 1, .49, 0, 0)),
                                        rod("brace_l", (-1.8, -.75, -2.9), (-1.8, -.03, -3.7), .045, IR), rod("brace_r", (1.8, -.75, -2.9), (1.8, -.03, -3.7), .045, IR)], at=[0, y, 0]))
    for i in (1, 2):
        ya, yb = fy(i)+.55, fy(i+1)+.55
        d = 1 if i % 2 else -1
        steel.append(grp(f"flight{i}", [rod("str_a", (-1.3*d, ya, -3.3), (1.3*d, yb, -3.3), .05, IR), rod("str_b", (-1.3*d, ya, -3.75), (1.3*d, yb, -3.75), .05, IR),
                                        *[bx(f"t{k}", -1.3*d+d*2.6*(k+.5)/10-.13, -1.3*d+d*2.6*(k+.5)/10+.13, ya+FH*(k+.5)/10-.025, ya+FH*(k+.5)/10+.025, -3.76, -3.29, IR_L) for k in range(10)],
                                        rod("hand", (-1.3*d, ya+.9, -3.78), (1.3*d, yb+.9, -3.78), .035, IR),
                                        *[rod(f"hp{k}", (-1.3*d+2.6*d*k/4, ya+FH*k/4, -3.76), (-1.3*d+2.6*d*k/4, ya+FH*k/4+.9, -3.78), .028, IR, rd=0) for k in range(5)]]))
    steel.append(grp("ladder", [rod("a", (1.5, 2.0, -3.75), (1.5, fy(1)+.55, -3.75), .04, IR), rod("b", (1.85, 2.0, -3.75), (1.85, fy(1)+.55, -3.75), .04, IR),
                                grp("rungs", [rod("r", (1.5, 0, -3.75), (1.85, 0, -3.75), .025, IR, rd=0)], at=[0, 2.75, 0], repeat=lin(1, 5, 1, 0, .28, 0))]))
    # water tank on legs, stair house
    R = TOP-.02
    tx, tz = -1.9, -.7
    lumber = [cyly("tank", R+1.0, R+2.35, .95, WD, x=tx, z=tz),
              grp("staves", [bx("s", -.012, .012, R+1.0, R+2.35, -1.3, 1.3, WD_D)], at=[tx, 0, tz], repeat=rad(8, 0), mode="seam", blend=.035),
              lx("tank_roof", (tx, R+2.6, tz), [(1.08, -.27), (1.06, -.2), (.1, .26), (0, .3)], WD_D)]
    for y in (1.18, 1.7, 2.17):
        steel.append(ring(f"hoop{y}", R+y-.035, R+y+.035, .985, .9, IR, x=tx, z=tz))
    steel += [grp("legs", [rod("leg", (.62, R-.05, .62), (.55, R+1.05, .55), .07, IR), rod("x1", (.62, R+.05, .62), (-.57, R+.9, .57), .035, IR), rod("x2", (.62, R+.05, .62), (.57, R+.9, -.57), .035, IR)], at=[tx, 0, tz], mirror="xz") if False else
              grp("legs", [grp("four", [rod("leg", (.62, R-.05, .62), (.55, R+1.05, .55), .07, IR)], mirror="xz"),
                           grp("braces_z", [rod("b", (-.6, R+.1, .6), (.57, R+.9, .57), .035, IR), rod("b2", (.6, R+.1, .6), (-.57, R+.9, .57), .035, IR)], mirror="z"),
                           grp("braces_x", [rod("b", (.6, R+.1, -.6), (.57, R+.9, .57), .035, IR), rod("b2", (.6, R+.1, .6), (.57, R+.9, -.57), .035, IR)], mirror="x"),
                           bx("floor", -.85, .85, R+.95, R+1.05, -.85, .85, IR)], at=[tx, 0, tz]),
              cyly("tip", R+2.85, R+3.05, .07, IR, x=tx, z=tz, round=.4)]
    brick += [bx("stair_house", .9, 3.2, R-.1, R+2.0, -2.0, .2, BK)]
    conc += [bx("sh_roof", .75, 3.35, R+1.98, R+2.18, -2.15, .35, CN_D, round=.1), bx("chim", 3.0, 3.6, R, R+1.0, 1.2, 1.8, CN_D, round=.03), bx("chim_cap", 2.92, 3.68, R+.98, R+1.1, 1.12, 1.88, CN, round=.2)]
    steel += [bx("sh_door", 1.6, 2.5, R, R+1.65, .14, .25, IR_L), ball("sh_knob", [2.35, R+.8, .28], .1, IR)]
    wood_frame = [bx("door_post", .66, .77, B, B+2.7, 2.5, 2.72, GR_D, mirror="x"), bx("door_top", -.75, .75, B+2.25, B+2.37, 2.5, 2.72, GR_D)]
    glass.append(bx("fan", -.68, .68, B+2.36, B+2.7, 2.55, 2.6, "#7fa3bd"))
    door = [bx("leaf", -.66, .66, B+.02, B+2.25, 2.55, 2.66, GR),
            cut("panels", [bx("p", .1, .54, B+.2, B+.95, 2.625, 3, GR_D), bx("p2", -.54, -.1, B+.2, B+.95, 2.625, 3, GR_D), bx("w", -.48, .48, B+1.3, B+2.05, 2.62, 3, GR_D)]),
            bx("lite", -.44, .44, B+1.34, B+2.01, 2.58, 2.635, "#9cc0d4"), bx("lite_bar", -.025, .025, B+1.3, B+2.05, 2.62, 2.67, GR), bx("lite_bar2", -.48, .48, B+1.65, B+1.7, 2.62, 2.67, GR),
            ball("knob", [.5, B+1.1, 2.72], .12, "#d9b34a"), bx("slot", -.18, .18, B+1.1, B+1.18, 2.64, 2.69, "#d9b34a")]
    mats = {"Brick": {"material": "brick", "hollow": True}, "Concrete": "concrete", "Lumber": {"material": "lumber", "hollow": True}, "Clear_glass": "clear_glass", "Steel": "steel",
            "Leaf": "leaf", "Terracotta": "terracotta", "Wood": "wood", "Wood_door": "wood"}
    layers = [L("Brick", brick, .9), L("Concrete", conc, .9), L("Lumber", lumber, .8), L("Clear_glass", glass, .08, .1), L("Steel", steel, .45, .4), L("Leaf", leaves, .8),
              L("Terracotta", pots, .85), L("Wood", wood_frame, .6), L("Wood_door", door, .55)]
    return ("Four-floor brick apartment block, 9 m wide and 15 m with the roof tank. Mass: brick block. Cut: set-in window bays on all four sides, brick courses, roof well. Added: six balconies with railings and pot plants, cornice with dentils, "
            "wooden water tank on steel legs, stair house, green front door with steps, back fire stairs."), tg_(DIRS["apartment_building"], mats, {"door": hinge(["Wood_door"], (-.66, B+1.1, 2.61))}), layers

# ====================================================================== STADIUM
def ell(n, a, b, y0, y1, c, **k): return S("cylinder", n, [0, r5((y0+y1)/2), 0], P(2*a, y1-y0, 2*b), c, **k)
def ering(n, a, b, w, y0, y1, c, **k): return grp(n, [ell("o", a, b, y0, y1, c), ell("i", a-w, b-w, y0-.3, y1+.3, c, mode="sub")], **k)
def on_ell(a, b, deg):
    """Point on the ellipse and the yaw that turns local +Z to the outward normal."""
    x, z = a*cs(deg), b*sn(deg); nx, nz = x/(a*a), z/(b*b)
    return x, z, math.degrees(math.atan2(nx, nz))

@design("everyday/architecture/buildings/stadium")
def stadium():
    CN, CN_D, CN_L = "#cfccc4", "#8e8b85", "#e6e4de"
    BLUE, BLUE2, RED, YEL = "#2b62b4", "#3f7fd0", "#c4423a", "#e8b52f"
    ROOF, ROOF_D = "#eef0f2", "#a9b0b8"; STL, STD = "#c9ced4", "#5b636d"
    GRA, GRB, LINE = "#4a9a3f", "#5cae4a", "#f4f6ee"
    A, B_ = 21.5, 17.0          # outer wall
    tiers = [(15.2, 11.4, 1.5), (16.5, 12.6, 2.6), (17.8, 13.8, 3.7), (19.1, 15.0, 4.8), (20.4, 16.1, 5.9)]   # inner edge a, b, tread height
    conc = [ell("plate", 23.4, 18.9, 0, .35, CN_D, round=.05),
            grp("bowl", [ell("drum", A, B_, .1, 6.6, CN), ell("field_cut", tiers[0][0], tiers[0][1], .45, 12, CN_D, mode="sub"),
                         *[ell(f"c{i}", tiers[i+1][0], tiers[i+1][1], tiers[i][2], 12, CN_L, mode="sub") for i in range(4)],
                         ell("top_walk", 20.95, 16.55, 5.9, 12, CN_L, mode="sub")])]
    # aisles (steps of bare concrete) and exits
    aisle_angles = [11.25+22.5*i for i in range(16)]
    def radial(n, deg, y0, y1, wd, c, r0=.6, r1=1.0, **k):
        x0, z0 = tiers[0][0]*cs(deg)*.93, tiers[0][1]*sn(deg)*.93; x1, z1 = 20.9*cs(deg), 16.5*sn(deg)
        ln = math.hypot(x1-x0, z1-z0); yaw = math.degrees(math.atan2(x1-x0, z1-z0))
        return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(wd, y1-y0, ln), c, rotate=[0, r5(yaw), 0], **k)
    seats = []
    def quad(n, col, clip):
        kids = []
        for i, (a, b, h) in enumerate(tiers):
            a1, b1 = (tiers[i+1][0], tiers[i+1][1]) if i < 4 else (20.85, 16.45)
            kids.append(grp(f"t{i}", [ell("o", a1-.16, b1-.16, h-.05, h+.42, col), ell("i", a+.38, b+.38, h-1, h+1, col, mode="sub")]))
        rows = grp("rings", kids)
        return grp(n, [rows, clip])
    wedge = lambda n, yaw, col, w: grp(n, [box("w", [0, 4, 22], [w, 14, 44], col)], rotate=[0, yaw, 0])
    def sector(n, col, yaws, half):
        clips = grp("clip", [grp(f"w{j}", [box("a", [0, 4, 15], [30, 14, 30], col), box("l", [0, 4, 0], [70, 30, 70], col, mode="intersect")]) for j in range(0)])
        return clips
    E = .18
    for nm, col, x0, x1, z0, z1 in (("south", BLUE, -13+E, 13-E, 3, 18), ("north", BLUE, -13+E, 13-E, -18, -3), ("east", RED, 5, 22, -8.5+E, 8.5-E), ("west", RED, -22, -5, -8.5+E, 8.5-E),
                                    ("se", YEL, 13+E, 22, 8.5+E, 18), ("sw", YEL, -22, -13-E, 8.5+E, 18), ("ne", YEL, 13+E, 22, -18, -8.5-E), ("nw", YEL, -22, -13-E, -18, -8.5-E)):
        seats.append(quad(nm, col, bx("region", x0, x1, 0, 8, z0, z1, col, mode="intersect")))
    seats.append(cut("aisle_gaps", [radial(f"a{i}", d, .3, 8, .75, CN_L) for i, d in enumerate(aisle_angles)]))
    exits = []
    for i, d in enumerate((22.5*k for k in range(16))):
        if i % 2: continue
        x, z, yaw = on_ell(18.0, 14.0, d)
        exits.append(box(f"exit{i}", P(x, 3.1, z), [1.25, .95, 1.3], "#3b3b40", rotate=[0, r5(yaw), 0]))
    conc.append(cut("exits", exits))
    seats.append(cut("exit_gap", [dict(e) for e in exits]))
    conc.append(grp("aisle_nosing", [radial(f"n{i}", d, 0, 5.95, .09, CN_D) for i, d in enumerate(aisle_angles)], mode="seam", blend=.09))
    # outer wall: band, windows, gates, ribs
    conc.append(cut("win_band", [ering("w", A+.4, B_+.4, .65, 3.6, 4.7, "#41566b")]))
    conc.append(cut("win_band2", [ering("w", A+.4, B_+.4, .62, 1.55, 2.35, "#41566b")]))
    gates = []
    for i, d in enumerate((90, 270, 0, 180)):
        x, z, yaw = on_ell(A, B_, d)
        w = 3.6 if d == 90 else 2.6
        gates.append(grp(f"gate{i}", [box("h", [0, 1.45, 0], [w, 2.3, 2.4], "#33363c"), cylz("top", -1.2, 1.2, w/2, "#33363c", y=2.6)], at=P(x, 0, z), rotate=[0, r5(yaw), 0]))
    conc.append(cut("gates", gates))
    ribs = []
    for i in range(32):
        d = 5.625+11.25*i; x, z, yaw = on_ell(A, B_, d)
        ribs.append(box(f"rib{i}", P(x, 3.75, z), [.55, 7.4, .8], CN_L, rotate=[0, r5(yaw), 0]))
    conc.append(grp("ribs", ribs))
    for i, d in enumerate((90, 270, 0, 180)):
        x, z, yaw = on_ell(A, B_, d)
        w = 3.6 if d == 90 else 2.6
        conc.append(grp(f"gate_frame{i}", [bx("canopy", -w/2-.5, w/2+.5, 3.95, 4.25, -.2, 1.2, [BLUE, BLUE, RED, RED][i], round=.3), bx("post", w/2+.05, w/2+.4, .2, 4.0, .2, .65, CN_L, mirror="x"),
                                           bx("door_bars", -w/2, w/2, 2.45, 2.62, -.45, -.2, STD), bx("bar", -.07, .07, .3, 3.0, -.45, -.3, STD, repeat=lin(5 if w > 3 else 3, 1, 1, .6, 0, 0))], at=P(x, 0, z), rotate=[0, r5(yaw), 0]))
    # roof ring on the ribs
    steel = [grp("roof", [ell("o", A+.9, B_+.9, 7.35, 7.75, ROOF, round=.1), ell("i", 18.3, 14.1, 6, 9, ROOF, mode="sub")]),
             ering("roof_lip", 18.65, 14.45, .4, 7.2, 7.85, ROOF_D), ering("roof_edge", A+1.0, B_+1.0, .35, 7.25, 7.85, BLUE),
             grp("panels", [box("s", [0, 7.75, 0], [.12, .3, 44], ROOF_D)], repeat=rad(14, 0), mode="seam", blend=.1)]
    struts = []
    for i in range(32):
        d = 5.625+11.25*i; x, z, _ = on_ell(A-.2, B_-.2, d); x2, z2, _ = on_ell(19.0, 14.8, d)
        struts.append(rod(f"post{i}", (x, 6.4, z), (x, 7.45, z), .17, STD, rd=0))
        if i % 2 == 0: struts.append(rod(f"stay{i}", (x, 6.7, z), (x2, 7.45, z2), .1, STD, rd=0))
    steel.append(grp("struts", struts))
    # pitch
    grass = [ell("run_off", tiers[0][0]+.1, tiers[0][1]+.1, .3, .5, "#b98a5a"),
             bx("pitch", -11.4, 11.4, .42, .58, -7.4, 7.4, GRA),
             bx("stripe", -.95, .95, .5, .6, -7.0, 7.0, GRB, repeat=lin(6, 1, 1, 3.6, 0, 0))]
    ln = lambda n, x0, x1, z0, z1: bx(n, x0, x1, .52, .66, z0, z1, LINE)
    grass += [ln("side", -10.6, 10.6, 6.5, 6.74), ln("side2", -10.6, 10.6, -6.74, -6.5), ln("end", 10.38, 10.62, -6.6, 6.6), ln("end2", -10.62, -10.38, -6.6, 6.6), ln("half", -.12, .12, -6.6, 6.6),
              grp("circle", [cyly("o", .52, .66, 2.2, LINE), cyly("i", .5, .7, 1.96, GRA, mode="sub")]), cyly("spot", .52, .68, .3, LINE),
              grp("box", [ln("f", 7.4, 7.64, -3.6, 3.6), ln("s", 7.4, 10.5, 3.4, 3.64), ln("s2", 7.4, 10.5, -3.64, -3.4), ln("gf", 9.2, 9.42, -1.9, 1.9), ln("gs", 9.2, 10.5, 1.7, 1.92), ln("gs2", 9.2, 10.5, -1.92, -1.7)], mirror="x")]
    W = "#f6f7f8"
    gp = lambda n, a, b, r: rod(n, a, b, r, W, rd=.3)
    goal = [gp("post", (10.6, .5, 1.5), (10.6, 2.35, 1.5), .13), gp("bar", (10.6, 2.3, -1.6), (10.6, 2.3, 1.6), .13), gp("post2", (10.6, .5, -1.5), (10.6, 2.35, -1.5), .13),
            gp("back", (11.75, .55, -1.5), (11.75, .55, 1.5), .08), gp("top_s", (10.6, 2.3, 1.5), (11.3, 2.2, 1.5), .07), gp("top_s2", (10.6, 2.3, -1.5), (11.3, 2.2, -1.5), .07),
            gp("top_b", (11.3, 2.2, -1.5), (11.3, 2.2, 1.5), .07), gp("side", (10.6, .55, 1.5), (11.75, .55, 1.5), .07), gp("side2", (10.6, .55, -1.5), (11.75, .55, -1.5), .07),
            *[gp(f"net{k}", (11.3, 2.2, z), (11.75, .55, z), .05) for k, z in enumerate((-1.5, -1.0, -.5, 0, .5, 1.0, 1.5))],
            gp("net_h", (11.45, 1.65, -1.5), (11.45, 1.65, 1.5), .045), gp("net_h2", (11.6, 1.1, -1.5), (11.6, 1.1, 1.5), .045)]
    steel.append(grp("goals", goal, mirror="x"))
    # floodlights leaning in
    lamps = []
    for i, d in enumerate((45, 135, 225, 315)):
        x, z, _ = on_ell(22.9, 18.4, d); tx, tz = x*.91, z*.91
        yaw = math.degrees(math.atan2(-tx, -tz))
        steel.append(grp(f"mast{i}", [rod("pole", (x, .1, z), (tx, 13.6, tz), .34, STL, rd=0), cyly("foot", 0, .8, .7, CN_D, x=x, z=z, round=.1),
                                      grp("head", [box("panel", [0, 0, 0], [3.6, 2.0, .45], STD, round=.15),
                                                   grp("frame", [box("h", [0, 0, .24], [3.5, .1, .1], STL)], repeat=lin(1, 3, 1, 0, .9, 0))], at=P(tx, 14.0, tz), rotate=[18, r5(yaw), 0])]))
        lamps.append(grp(f"head{i}", [grp("bulbs", [ball("l", [0, 0, .24], [.6, .6, .3], "#fff6c8")], repeat=lin(4, 2, 1, .82, .9, 0))], at=P(tx, 14.0, tz), rotate=[18, r5(yaw), 0]))
    mats = {"Concrete": "concrete", "Grass": "grass", "Plastic": "plastic", "Steel": "steel", "Lamp": "lamp"}
    layers = [L("Concrete", conc, .9), L("Grass", grass, .9), L("Plastic", seats, .5), L("Steel", steel, .45, .3), L("Lamp", lamps, .3)]
    return ("Small oval stadium 47 m long. Mass: elliptical drum. Cut: five stepped tiers, sixteen aisles, eight exits, window bands, four gates. Added: coloured seat sectors, outer ribs, roof ring on posts, striped pitch with lines, "
            "two goals with bar nets, four floodlight masts leaning in."), tg_(DIRS["stadium"], mats), layers

# ====================================================================== AIRPORT
@design("everyday/architecture/buildings/airport")
def airport():
    WH, WH_D, WH_L = "#e2e3df", "#a9adb0", "#f4f4f1"
    CN, CN_D, TAR, TAR_D = "#b9b6ae", "#8f8c85", "#6d7075", "#55585d"
    BLUE, BLUE_D = "#2f6fc0", "#1f4d8c"; STL, STD = "#cbd1d8", "#59626d"; GL, GL2 = "#5f98bd", "#4a7f9f"; YEL = "#e9bc32"
    conc = [bx("apron", -9.2, 9.2, 0, .22, -4.6, 4.4, TAR, round=.02),
            bx("walk", -8.9, 5.6, .15, .32, .2, 3.9, CN, round=.02),
            grp("joints", [bx("j", -.02, .02, .2, .6, -6, 6, CN_D)], repeat=lin(9, 1, 1, 1.9, 0, 0), mode="seam", blend=.035),
            bx("line", -.45, .45, .2, .25, -3.95, -3.8, YEL, repeat=lin(12, 1, 1, 1.45, 0, 0))]
    wall = [bx("hall", -4.2, 5.2, .25, 4.0, -2.6, 1.7, WH), bx("annex", -6.1, -4.1, .25, 2.7, -2.4, 1.2, WH),
            cut("front_recess", [bx("h", -3.85, 4.85, .5, 3.55, 1.42, 2.5, GL2)]),
            cut("back_recess", [bx("h", -3.6, 4.6, 1.7, 3.0, -3.2, -2.42, GL2)]),
            cut("end_recess", [bx("h", 5.02, 6, 1.2, 3.2, -2.1, 1.1, GL2)]),
            cut("annex_windows", [bx("h", -5.85, -4.35, 1.1, 2.15, 1.05, 2, GL2), bx("s", -6.5, -5.95, 1.1, 2.15, -1.8, .6, GL2)]),
            bx("parapet", -4.3, 5.3, 4.0, 4.22, -2.7, 1.8, WH_L, round=.1), bx("annex_cap", -6.2, -4.1, 2.7, 2.88, -2.5, 1.3, WH_L, round=.1),
            grp("panel_lines", [bx("s", -.012, .012, 0, 5, -4, 3, WH_D)], at=[.5, 0, 0], repeat=lin(8, 1, 1, 1.3, 0, 0), mode="seam", blend=.03)]
    glass = [bx("front", -3.85, 4.85, .5, 3.55, 1.43, 1.5, GL), bx("back", -3.6, 4.6, 1.7, 3.0, -2.5, -2.43, GL), bx("end", 5.02, 5.09, 1.2, 3.2, -2.1, 1.1, GL),
             bx("annex_f", -5.85, -4.35, 1.1, 2.15, 1.06, 1.11, GL), bx("annex_s", -6.03, -5.98, 1.1, 2.15, -1.8, .6, GL)]
    steel = [grp("mullions", [bx("m", -.045, .045, .5, 3.55, 1.45, 1.62, STL)], at=[.5, 0, 0], repeat=lin(12, 1, 1, .79, 0, 0)),
             bx("rail_mid", -3.85, 4.85, 2.55, 2.66, 1.45, 1.64, STL), bx("rail_low", -3.85, 4.85, .5, .62, 1.45, 1.66, STL),
             grp("back_mull", [bx("m", -.04, .04, 1.7, 3.0, -2.56, -2.44, STL)], at=[.5, 0, 0], repeat=lin(9, 1, 1, .91, 0, 0)),
             grp("end_mull", [bx("m", 5.02, 5.16, 1.2, 3.2, -.04, .04, STL)], at=[0, 0, -.5], repeat=lin(1, 1, 4, 0, 0, .8)),
             bx("annex_bar", -5.13, -5.07, 1.1, 2.15, 1.05, 1.16, STL),
             # entrance canopy
             bx("canopy", -1.6, 2.6, 2.7, 2.88, 1.5, 3.35, BLUE, round=.25), bx("canopy_edge", -1.7, 2.7, 2.72, 2.86, 3.25, 3.42, STL, round=.4),
             rod("col_l", (-1.35, .25, 3.1), (-1.35, 2.75, 3.1), .08, STL), rod("col_r", (2.35, .25, 3.1), (2.35, 2.75, 3.1), .08, STL),
             grp("door_frame", [bx("o", -.75, 1.75, .25, 2.55, 1.5, 1.72, STD), bx("i", -.62, 1.62, .1, 2.42, 1, 2, STD, mode="sub")])]
    doors, parts = {}, {}
    for nm, x0, x1, s in (("left", -.62, .5, -1), ("right", .5, 1.62, 1)):
        doors["Steel_door_"+nm] = [grp("fr", [bx("o", x0+.01, x1-.01, .3, 2.42, 1.57, 1.67, STL), bx("i", x0+.1, x1-.1, .42, 2.32, 1, 2, STL, mode="sub")]),
                                   bx("handle", .5+s*.2-.035, .5+s*.2+.035, 1.1, 1.6, 1.66, 1.74, STD, round=.4)]
        doors["Clear_glass_door_"+nm] = [bx("g", x0+.07, x1-.07, .39, 2.35, 1.6, 1.64, "#8cc0da")]
        parts["door_"+nm] = {"layers": ["Steel_door_"+nm, "Clear_glass_door_"+nm], "joint": "slide", "pivot": P(.5+s*.56, 1.35, 1.62), "axis": [1, 0, 0]}
    # blue barrel roof along x
    R = 6.0; cy = 5.55-R; cz = -.45
    steel.append(grp("roof", [cylx("barrel", -4.55, 5.55, R, BLUE, y=cy, z=cz, round=.03), bx("keep", -5, 6, 4.18, 8, cz-2.7, cz+2.75, BLUE, mode="intersect"),
                              grp("ribs", [bx("r", -.035, .035, 3, 8, -4, 3, BLUE_D)], at=[.5, 0, 0], repeat=lin(9, 1, 1, 1.12, 0, 0), mode="seam", blend=.06)]))
    steel.append(grp("eaves", [bx("f", -4.65, 5.65, 4.14, 4.34, 2.0, 2.35, WH_L, round=.3), bx("b", -4.65, 5.65, 4.14, 4.34, -3.2, -2.9, WH_L, round=.3)]))
    # jet bridge out of the back right
    steel.append(grp("jet_bridge", [bx("tube", 3.0, 4.1, 2.0, 3.15, -4.55, -2.5, WH_D, round=.08), bx("head", 2.85, 4.25, 1.9, 3.25, -4.62, -4.2, STD, round=.1),
                                    bx("door", 3.15, 3.95, 2.05, 3.0, -4.75, -4.55, "#2d3137"), bx("ridge", -.03, .03, -.62, .62, -.05, .05, STL, repeat=lin(1, 1, 1, 0, 0, 0)) if False else
                                    grp("bellows", [bx("o", 2.94, 4.16, 1.95, 3.2, -.05, .05, STL)], at=[0, 0, -3.35], repeat=lin(1, 1, 4, 0, 0, .25)),
                                    bx("win", 2.93, 4.17, 2.55, 2.85, -3.0, -2.62, GL2),
                                    rod("leg_l", (3.2, .15, -4.15), (3.2, 2.05, -4.15), .09, STD), rod("leg_r", (3.9, .15, -4.15), (3.9, 2.05, -4.15), .09, STD),
                                    bx("bogie", 2.95, 4.15, .2, .42, -4.35, -3.95, STD, round=.3)]))
    # control tower
    TX, TZ = -7.3, -1.0
    wall += [S("polygon", "tower_foot", [TX, .85, TZ], [2.4, 1.3, 2.4], WH_D, points=8),
             lx("shaft", (TX, 4.1, TZ), [(.9, -3.6), (.72, -.5), (.62, 2.2), (.68, 2.7), (.95, 3.1)], WH_L),
             grp("slits", [bx("s", -.09, .09, -.3, .3, .4, 1.3, GL2)], at=[TX, 3.6, TZ], repeat=lin(1, 3, 1, 0, 1.3, 0), mode="sub"),
             grp("shaft_bands", [ring("b", -.06, .06, .96, .66, WH_D)], at=[TX, 5.2, TZ], repeat=lin(1, 1, 1, 0, 0, 0))]
    glass.append(bx("slit_glass", TX-.1, TX+.1, 2.0, 5.2, TZ+.45, TZ+.55, GL2) if False else grp("slit_glass", [bx("g", -.1, .1, -.31, .31, .62, .68, GL2)], at=[TX, 3.6, TZ], repeat=lin(1, 3, 1, 0, 1.3, 0)))
    steel += [S("polygon", "gallery", [TX, 7.28, TZ], [3.1, .22, 3.1], WH_L, points=8),
              grp("gallery_rail", [rod("p", (0, 7.35, 0), (0, 7.85, 0), .04, STD, rd=0)], at=[TX, 0, TZ], repeat=rad(16, 1.44)),
              torus("handrail", (TX, 7.86, TZ), 1.44, .045, STD),
              S("polygon", "sill", [TX, 7.5, TZ], [2.1, .3, 2.1], STD, points=8),
              S("polygon", "cab_roof", [TX, 8.93, TZ], [2.9, .26, 2.9], WH_L, points=8), S("polygon", "cab_cap", [TX, 9.15, TZ], [2.2, .22, 2.2], BLUE, points=8)]
    glass.append(lx("cab", (TX, 8.22, TZ), [(.9, -.6), (1.18, .6)], "#57b0d4"))
    for k in range(8):
        a = 45*k+22.5 if False else 45*k
        steel.append(rod(f"cab_mull{k}", (TX+.93*cs(a), 7.6, TZ+.93*sn(a)), (TX+1.21*cs(a), 8.85, TZ+1.21*sn(a)), .055, WH_L, rd=0))
    steel += [rod("antenna", (TX, 9.2, TZ), (TX, 10.9, TZ), .06, STD), ball("ant_tip", [TX, 10.95, TZ], .2, "#d3443a"),
              grp("yards", [rod("y", (-.45, 10.05, 0), (.45, 10.05, 0), .04, STD), rod("y2", (-.3, 10.45, 0), (.3, 10.45, 0), .04, STD)], at=[TX, 0, TZ]),
              rod("whip", (TX+.6, 9.2, TZ-.4), (TX+.6, 10.0, TZ-.4), .035, STD),
              rod("radar_post", (TX-.55, 9.2, TZ+.4), (TX-.55, 9.6, TZ+.4), .07, STD),
              grp("dish", [bx("d", -.45, .45, -.18, .18, -.07, .07, STL, round=.8)], at=[TX-.55, 9.7, TZ+.4], rotate=[-15, 25, 0])]
    # plane model on a mast on the roof
    PX, PY, PZ = -1.7, 6.75, -.45
    plane = [cylx("fus", -1.05, .9, .24, WH_L, round=.9), ball("nose", [.82, 0, 0], [.6, .47, .47], WH_L), lx("tail_cone", (-1.25, .03, 0), [(.07, -.3), (.22, .3)], WH_L, rotate=[0, 0, -90]),
             grp("wing", [box("w", [.0, -.06, .7], [.42, .08, 1.4], WH_L, rotate=[0, 18, 0], round=.3), cylx("eng", -.05, .4, .11, BLUE, y=-.2, z=.62, round=.3),
                          box("stab", [-1.18, .08, .35], [.25, .06, .62], WH_L, rotate=[0, 20, 0], round=.3)], mirror="z"),
             poly("fin", [(-1.45, .1), (-.95, .1), (-1.3, .78), (-1.55, .78)], "xy", BLUE, depth=(-.045, .045)),
             grp("windows", [ball("p", [0, .07, .225], .08, GL2)], repeat=lin(7, 1, 1, .19, 0, 0)),
             grp("windows_b", [ball("p", [0, .07, -.225], .08, GL2)], repeat=lin(7, 1, 1, .19, 0, 0)),
             ball("cockpit", [.93, .09, 0], [.2, .14, .34], GL2)]
    plastic = [grp("plane", plane, at=[PX, PY, PZ], rotate=[0, 0, 6])]
    steel += [rod("mast", (PX, 5.35, PZ), (PX-.05, PY-.2, PZ), .1, STD), cyly("mast_foot", 5.35, 5.62, .28, STD, x=PX, z=PZ, round=.2),
              grp("ac", [bx("u", 2.4, 3.3, 5.35, 5.85, -1.1, -.2, STL, round=.1), cyly("f", 5.83, 5.9, .3, STD, x=2.85, z=-.65)])]
    mats = {"Concrete": "concrete", "Plaster": {"material": "plaster", "hollow": True}, "Clear_glass": "clear_glass", "Steel": {"material": "steel", "hollow": True}, "Plastic": "plastic"}
    for k in doors: mats[k] = "steel" if k.startswith("Steel") else "clear_glass"
    layers = [L("Concrete", conc, .9), L("Plaster", wall, .8), L("Clear_glass", glass, .08, .1), L("Steel", steel, .4, .35), L("Plastic", plastic, .35),
              *[L(k, v, .4 if k.startswith("Steel") else .08) for k, v in doors.items()]]
    return ("Small airport, 18 m. Mass: terminal hall, annex, control tower. Cut: glass front, end and back windows, panel lines. Added: blue barrel roof, canopy, sliding doors, jet bridge on legs, plane model on a mast, "
            "tower with gallery, slanted glazed cab, antenna and radar."), tg_(DIRS["airport"], mats, parts), layers

# ====================================================================== FORKLIFT
@design("vehicles/props/vehicles/forklift")
def forklift():
    YEL, YEL_D = "#efb21c", "#b98510"
    DG, DG2, BLK = "#4a4f57", "#646b75", "#26282d"
    TYRE, STL = "#2a2b2e", "#9aa2ac"
    FZ, RZ, FR, RR = .42, -.78, .34, .28
    def arch(n, y, z, r, c): return cylx(n, -1.0, 1.0, r, c, y=y, z=z)
    body = [bx("chassis", -.42, .42, .2, .66, -1.1, .72, YEL, round=.06),
            bx("counter", -.57, .57, .26, 1.14, -1.36, -.62, YEL, round=.34),
            bx("counter_low", -.57, .57, .2, .7, -1.3, -.45, YEL, round=.18),
            bx("side", .3, .57, .22, .82, -.62, .02, YEL, round=.1, mirror="x"),
            bx("fender_f", .28, .46, .62, .86, .02, .72, YEL, round=.25, mirror="x"),
            bx("hood", -.48, .48, .75, 1.04, -.72, -.22, YEL, round=.25),
            cut("arches", [arch("af", FR, FZ, FR+.065, BLK), arch("ar", RR, RZ, RR+.065, BLK)]),
            cut("cab_floor", [bx("h", -.3, .3, .5, 1.0, -.2, .55, DG)]),
            cut("lines", [bx("line", .56, .7, .9, .915, -1.34, -.62, YEL_D, mirror="x"), bx("back_line", -.5, .5, .9, .915, -1.4, -1.345, YEL_D),
                          bx("step", .45, .7, .26, .46, -.3, .0, DG, mirror="x")]),
            bx("hood_seam", -.32, .32, .9, 1.2, -.64, -.3, YEL_D, mode="seam", blend=.02),
            cut("grille", [bx("s", -.3, .3, -.022, .022, -1.5, -1.3, BLK)], at=[0, 0, 0]),
            ]
    body[-1] = cut("grille", [grp("slots", [bx("s", -.28, .28, -.02, .02, -1.5, -1.315, BLK)], at=[0, .66, 0], repeat=lin(1, 4, 1, 0, .085, 0))])
    body += [bx("bumper", -.46, .46, .26, .42, -1.42, -1.32, DG, round=.3), cylz("hitch", -1.47, -1.36, .05, BLK, y=.34, round=.3),
             bx("dash", -.34, .34, .64, 1.06, .52, .66, DG, round=.2),
             bx("floor", -.34, .34, .48, .54, -.22, .56, BLK)]
    cage = []
    for sg in (1, -1):
        cage += [rod(f"post_f{sg}", (sg*.48, .8, .62), (sg*.46, 2.12, .42), .035, DG),
                 rod(f"post_r{sg}", (sg*.48, 1.0, -.72), (sg*.46, 2.12, -.62), .035, DG),
                 rod(f"rail{sg}", (sg*.46, 2.12, .44), (sg*.46, 2.12, -.64), .038, DG)]
    cage += [rod("roof_f", (-.46, 2.12, .43), (.46, 2.12, .43), .038, DG), rod("roof_r", (-.46, 2.12, -.63), (.46, 2.12, -.63), .038, DG),
             grp("roof_bars", [rod("b", (0, 2.125, -.63), (0, 2.125, .43), .024, DG, rd=0)], repeat=lin(5, 1, 1, .155, 0, 0)),
             cylz("wheel_col", .38, .56, .028, BLK, y=1.0),
             rod("column", (0, .8, .55), (0, 1.14, .34), .035, BLK),
             torus("steering", (0, 1.16, .32), .16, .026, BLK, rotate=[-42, 0, 0]),
             rod("spoke", (-.16, 1.16, .32), (.16, 1.16, .32), .018, BLK), rod("spoke2", (0, 1.16, .32), (0, 1.05, .44), .018, BLK),
             ]
    for i, x in enumerate((.16, .24, .32)):
        cage += [rod(f"lever{i}", (x, .95, .56), (x, 1.2, .48), .015, STL), ball(f"knob{i}", [x, 1.22, .475], .055, BLK)]
    seat = [bx("base", -.24, .24, 1.02, 1.13, -.52, -.1, BLK, round=.4),
            box("back", [0, 1.39, -.54], [.46, .54, .12], BLK, round=.45, rotate=[-10, 0, 0]),
            bx("pad", -.2, .2, 1.11, 1.16, -.48, -.12, "#3a3d44", round=.6),
            box("back_pad", [0, 1.4, -.475], [.34, .42, .05], "#3a3d44", round=.7, rotate=[-10, 0, 0]),
            bx("arm", .24, .31, 1.2, 1.27, -.52, -.2, BLK, round=.5, mirror="x"), rod("arm_p", (.27, 1.02, -.42), (.27, 1.22, -.42), .022, BLK), rod("arm_p2", (-.27, 1.02, -.42), (-.27, 1.22, -.42), .022, BLK)]
    mast = [grp("outer", [bx("u", .3, .39, .18, 2.14, .76, .88, DG), bx("groove", .29, .325, .1, 2.3, .8, .84, BLK, mode="sub")], mirror="x"),
            grp("inner", [bx("u", .22, .29, .34, 2.2, .78, .86, DG2)], mirror="x"),
            bx("cross_top", -.38, .38, 2.02, 2.11, .74, .8, DG), bx("cross_mid", -.38, .38, 1.34, 1.43, .74, .8, DG), bx("cross_low", -.38, .38, .24, .38, .74, .82, DG),
            bx("cross_in", -.29, .29, 2.13, 2.2, .78, .86, DG2),
            cyly("cyl", .2, 1.3, .05, DG2, z=.73), cyly("ram", 1.3, 2.15, .03, STL, z=.73), cyly("gland", 1.26, 1.34, .062, BLK, z=.73),
            grp("sheave", [cylx("s", .1, .16, .075, BLK, y=2.2, z=.82), cylx("p", .08, .2, .025, STL, y=2.2, z=.82)], mirror="x"),
            grp("chains", [bx("run", .115, .145, .5, 2.22, .885, .915, BLK),
                           grp("links", [cylz("l", .89, .93, .022, STL, y=0, x=.13)], at=[0, 1.45, 0], repeat=lin(1, 17, 1, 0, .09, 0))], mirror="x"),
            grp("tilt", [rod("t", (.34, .72, .5), (.34, .8, .77), .04, DG2), rod("tr", (.34, .7, .45), (.34, .74, .57), .056, BLK)], mirror="x"),
            bx("pivot", .2, .34, .24, .36, .66, .78, BLK, mirror="x")]
    forks = [bx("plate_top", -.5, .5, .66, .76, .92, .98, DG), bx("plate_low", -.5, .5, .3, .4, .92, .98, DG),
             bx("slide", .14, .23, .3, .76, .86, .94, DG, mirror="x"),
             bx("rest_top", -.52, .52, 1.3, 1.36, .93, .975, DG, round=.2), bx("rest_side", .46, .52, .7, 1.34, .93, .975, DG, mirror="x"),
             grp("rest_bars", [bx("b", -.018, .018, .72, 1.33, .935, .965, DG)], repeat=lin(5, 1, 1, .165, 0, 0)),
             grp("tine", [bx("shank", .2, .32, .07, .78, .98, 1.045, YEL),
                          poly("blade", [(.98, .02), (2.05, .02), (2.05, .04), (1.7, .085), (.98, .095)], "zy", YEL, x=(.2, .32)),
                          bx("hook", .2, .32, .68, .76, .93, .99, YEL_D),
                          ], mirror="x")]
    lamps = [grp("head", [bx("h", .44, .56, 1.82, 1.94, .5, .58, BLK, round=.4), cylz("lens", .57, .6, .045, "#fff3c2", x=.5, y=1.88)], mirror="x"),
             bx("tail", .34, .5, .98, 1.08, -1.385, -1.33, "#c8332c", round=.3, mirror="x"),
             cyly("beacon_base", 2.14, 2.18, .06, BLK, z=-.5), cyly("beacon", 2.17, 2.27, .048, "#f08a1c", z=-.5, round=.6)]
    layers = {"Steel": (body, .4, .35), "Steel_cage": (cage, .45, .4), "Steel_mast": (mast, .4, .5), "Steel_forks": (forks, .45, .4), "Plastic_seat": (seat, .8, 0), "Plastic_lamps": (lamps, .3, 0)}
    parts = {"forks": {"layers": ["Steel_forks"], "joint": "slide", "pivot": [0, .4, .95], "axis": [0, 1, 0]}}
    i = 0
    for z, r, w, x in ((FZ, FR, .24, .53), (RZ, RR, .2, .5)):
        for sg in (1, -1):
            i += 1; cx_ = sg*x
            tyre = [cylx("t", cx_-w/2, cx_+w/2, r, TYRE, y=r, z=z, round=.22),
                    cylx("well", cx_+sg*(w/2-.04)-.03, cx_+sg*(w/2-.04)+.09 if sg > 0 else cx_+sg*(w/2-.04)+.03, r*.62, TYRE, y=r, z=z, mode="sub"),
                    grp("tread", [bx("n", -.2, .2, -.022, .022, r-.02, r+.05, BLK)], at=[cx_, r, z], repeat=rad(14, 0, "x"), mode="sub")]
            tyre[1] = cylx("well", min(cx_+sg*(w/2-.05), cx_+sg*(w/2+.05)), max(cx_+sg*(w/2-.05), cx_+sg*(w/2+.05)), r*.62, TYRE, y=r, z=z, mode="sub")
            face = cx_+sg*(w/2-.055)
            rim = [cylx("disc", face-.025, face+.025, r*.62, YEL, y=r, z=z, round=.15),
                   cylx("dish", min(face+sg*.008, face+sg*.06), max(face+sg*.008, face+sg*.06), r*.44, YEL_D, y=r, z=z, mode="sub"),
                   cylx("hub", min(face-sg*.01, face+sg*.06), max(face-sg*.01, face+sg*.06), r*.18, DG2, y=r, z=z, round=.3),
                   grp("nuts", [ball("n", [face+sg*.01, 0, 0], .034, STL)], at=[0, r, z], repeat=rad(6, r*.31, "x")),
                   cylx("axle", min(cx_-sg*.2, face), max(cx_-sg*.2, face), .045, DG, y=r, z=z)]
            layers[f"Rubber_wheel_{i}"] = (tyre, .85, 0); layers[f"Steel_wheel_{i}"] = (rim, .4, .4)
            parts[f"wheel_{i}"] = {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": P(cx_, r, z), "axis": [1, 0, 0]}
    mats = {n: ({"material": "steel", "finish": ["painted"]} if n == "Steel" else "rubber" if n.startswith("Rubber") else "plastic" if n.startswith("Plastic") else "steel") for n in layers}
    mats["Steel"]["hollow"] = False
    del mats["Steel"]["hollow"]
    return ("Counterbalance forklift. Mass: chassis with a heavy rounded counterweight. Cut: wheel arches, driver well, grille, hood seam. Added: two-stage mast with chains, ram and tilt cylinders, carriage with back rest and two forks, "
            "cage with roof bars, seat, wheel, levers, lamps, four turning wheels."), tg_(DIRS["forklift"], mats, parts), [L(n, v[0], v[1], v[2]) for n, v in layers.items()]

# ====================================================================== DRYER
@design("everyday/props/household/dryer")
def dryer():
    WH, WH_D, WH_DD = "#e9ebec", "#bfc4c9", "#8d949c"
    DK, DK2, GL = "#3a4048", "#23272d", "#7d97a8"
    DY, Z1 = .43, .30
    cab = [bx("cab", -.30, .30, .035, .915, -.30, Z1, WH, round=.09),
           cut("drum", [cylz("h", -.12, .5, .185, DK2, y=DY)]),
           cut("port_bevel", [cylz("h", .285, .5, .222, WH_D, y=DY)]),
           bx("panel_line", -.4, .4, .715, .722, .2, .4, WH_DD, mode="seam", blend=.006),
           bx("top_line", -.4, .4, .868, .874, -.4, .4, WH_DD, mode="seam", blend=.005),
           bx("kick_line", -.4, .4, .13, .136, .2, .4, WH_DD, mode="seam", blend=.006),
           cut("display", [bx("d", .08, .22, .77, .83, .292, .4, DK2, round=.15)]),
           cut("knob_well", [cylz("w", .293, .4, .048, WH_D, x=-.04, y=.795)]),
           cut("drawer", [bx("g", -.268, -.13, .755, .84, .293, .4, WH_D, round=.2)]),
           cut("vent", [grp("slots", [bx("s", -.008, .008, .06, .112, .29, .4, DK, round=.6)], repeat=lin(9, 1, 1, .032, 0, 0))])]
    cab += [grp("drum_ribs", [bx("r", -.02, .02, -.006, .022, -.11, .27, "#565d66", round=.5)], at=[0, DY-.182, 0]),
            grp("drum_back", [bx("r", -.014, .014, .03, .15, -.125, -.1, "#565d66", round=.6)], at=[0, DY, 0], repeat=rad(3, 0, "z")),
            cylz("hub", -.125, -.1, .03, "#6b727b", y=DY, round=.3),
            bx("drawer_front", -.255, -.143, .775, .825, .29, .302, WH, round=.4), bx("drawer_lip", -.24, -.158, .757, .772, .29, .308, WH_D, round=.5),
            cylz("knob", .29, .345, .037, "#c9ced3", x=-.04, y=.795, round=.25), bx("knob_mark", -.046, -.034, .797, .834, .34, .35, DK, round=.6),
            cylz("btn", .29, .312, .016, "#c9ced3", x=.09, y=.748, round=.5, repeat=lin(4, 1, 1, .045, 0, 0)) if False else grp("btns", [cylz("b", .29, .31, .015, "#c9ced3", round=.5)], at=[.165, .743, 0], repeat=lin(4, 1, 1, .042, 0, 0)),
            bx("screen_bar", .11, .19, .793, .806, .293, .297, "#6ecbd0", round=.4),
            grp("hinge_leaf", [bx("h", -.262, -.23, -.035, .035, .28, .312, WH_DD, round=.3)], at=[0, DY, 0], repeat=lin(1, 2, 1, 0, .2, 0)),
            grp("feet", [cyly("f", 0, .045, .032, DK, x=.245, z=.24, round=.2), cyly("g", 0, .045, .032, DK, x=.245, z=-.24, round=.2)], mirror="x"),
            cylz("vent_flange", -.315, -.29, .085, WH_D, y=.22, x=.12, round=.2),
            grp("hose", [cylz("h", -.385, -.31, .058, "#aab2ba", y=.22, x=.12), grp("ribs", [cylz("r", -.008, .008, .068, "#c3cad1", round=.4)], at=[.12, .22, -.348], repeat=lin(1, 1, 3, 0, 0, .028)),
                         cylz("bore", -.45, -.34, .044, DK2, y=.22, x=.12, mode="sub")]),
            bx("back_panel", -.22, .22, .5, .8, -.308, -.29, WH_D, round=.15), grp("screws", [ball("s", [0, 0, -.31], .018, WH_DD)], at=[0, .65, 0], repeat=lin(2, 2, 1, .39, .25, 0))]
    cot = []
    for n, x, y, z, sx, sy, sz, c, r in (("red", -.07, -.12, .12, .17, .09, .18, "#d8453c", 25), ("blue", .07, -.11, .14, .17, .1, .16, "#2f74c8", -30),
                                          ("yellow", .0, -.085, .06, .15, .11, .12, "#f0bd2a", 10), ("green", -.09, -.06, .02, .11, .13, .1, "#4a9b53", -20),
                                          ("white", .09, -.05, .03, .12, .1, .11, "#eef0f0", 35), ("pink", .02, -.14, .2, .14, .06, .1, "#e58aa6", -8)):
        cot.append(box(n, P(x, DY+y, z), P(sx, sy, sz), c, rotate=[r/3, r, r/2], round=.8))
        cot.append(box(n+"_fold", P(x+.01, DY+y+sy*.4, z+.01), P(sx*.8, sy*.35, sz*.5), c, rotate=[r/2, -r, -r/3], round=.9, blend=.012))
    Z = .30
    door = [grp("ring", [cylz("o", Z, Z+.05, .232, "#cfd4d9", y=DY, round=.45), cylz("i", Z-.1, Z+.2, .168, "#cfd4d9", y=DY, mode="sub")]),
            torus("dark_ring", (0, DY, Z+.045), .185, .02, DK, rotate=[90, 0, 0]),
            cut("grip", [box("g", [.215, DY, Z+.06], [.028, .11, .04], WH_DD, round=.6)]),
            bx("grip_bar", .19, .204, DY-.05, DY+.05, Z+.04, Z+.062, "#cfd4d9", round=.6),
            grp("hinge_arm", [bx("a", -.262, -.215, -.03, .03, Z+.0, Z+.03, WH_DD, round=.3)], at=[0, DY, 0], repeat=lin(1, 2, 1, 0, .2, 0)),
            grp("pins", [cyly("p", -.045, .045, .011, "#9aa1a9", x=-.255, z=Z+.015, round=.3)], at=[0, DY, 0], repeat=lin(1, 2, 1, 0, .2, 0))]
    glass = [lx("g", (0, DY, Z+.035), [(.176, -.01), (.172, .004), (.14, .026), (.08, .04), (0, .045)], GL, rotate=[90, 0, 0])]
    mats = {"Steel": {"material": "steel", "hollow": True, "finish": ["painted"]}, "Cotton": "cotton", "Steel_door": "steel", "Clear_glass_door": "clear_glass"}
    layers = [L("Steel", cab, .35, .2), L("Cotton", cot, .9), L("Steel_door", door, .3, .4), L("Clear_glass_door", glass, .05, .1)]
    return ("Tumble dryer 0.6 m wide. Mass: rounded cabinet. Cut: drum, port bevel, panel seams, display, drawer front, vent slots. Added: hinged round door with deep ring, grip and domed glass, coloured laundry, knob, buttons, feet, vent hose stub."), tg_(DIRS["dryer"], mats, {"door": hinge(["Steel_door", "Clear_glass_door"], (-.255, DY, .315))}), layers

# ====================================================================== MICROPHONE
@design("everyday/props/instruments/microphone")
def microphone():
    BK, BK2, BK3 = "#2c2e33", "#191a1e", "#44474e"
    ST, ST_D, ST_L = "#aeb5bd", "#6d747d", "#d5dadf"
    base = [lx("disc", (0, .03, 0), [(.165, -.03), (.175, -.022), (.174, .0), (.155, .018), (.06, .028), (0, .03)], BK),
            torus("foot_ring", (0, .012, 0), .168, .008, BK2), cyly("boss", .045, .09, .034, BK3, round=.3)]
    steel = [cyly("lower", .07, .95, .018, ST, round=.1), cyly("thread", .085, .11, .026, ST_D, round=.3),
             cyly("collar", .91, 1.0, .028, ST_D, round=.3), cyly("collar_ring", .935, .945, .032, ST_L, round=.4), cyly("collar_ring2", .965, .975, .032, ST_L, round=.4),
             cylx("lock", .02, .065, .011, ST_D, y=.955, round=.2), cylx("lock_knob", .058, .082, .022, BK, y=.955, round=.35),
             cyly("upper", .98, 1.36, .012, ST_L, round=.1), cyly("top_thread", 1.33, 1.375, .019, ST_D, round=.3)]
    PY, PZ, A = 1.445, .025, 52
    def w(y, z=0): return (0, r5(PY+y*cs(A)-z*sn(A)), r5(PZ+y*sn(A)+z*cs(A)))
    plastic = [bx("swivel_base", -.022, .022, 1.37, 1.40, -.02, .02, BK, round=.35),
               grp("yoke", [bx("cheek", .014, .03, 1.385, 1.43, -.018, .018, BK, round=.45), cylx("knob", .028, .048, .017, BK2, y=1.412, round=.35)], mirror="x"),
               grp("mic_body", [lx("body", (0, -.045, 0), [(.019, -.085), (.024, -.075), (.031, .0), (.037, .06), (.038, .068)], BK),
                                cyly("tail_ring", -.135, -.122, .024, ST_D, round=.3),
                                cyly("clip", -.085, -.02, .037, BK3, round=.2), cyly("clip_lip", -.08, -.074, .04, BK2, round=.4), cyly("clip_lip2", -.031, -.025, .04, BK2, round=.4),
                                bx("switch", -.009, .009, -.005, .033, .03, .04, ST_L, round=.5),
                                cyly("plug", -.18, -.128, .017, ST_D, round=.2), cyly("boot", -.215, -.175, .012, BK2, round=.3)], at=[0, PY, PZ], rotate=[A, 0, 0])]
    head = [grp("head", [lx("grille", (0, .085, 0), [(.04, -.062), (.051, -.05), (.052, .012), (.047, .038), (.034, .056), (.016, .067), (0, .07)], ST),
                         grp("meridians", [bx("m", -.0022, .0022, .02, .2, -.09, .09, ST_D)], repeat=rad(9, 0), mode="seam", blend=.0045),
                         grp("parallels", [bx("r", -.09, .09, -.002, .002, -.09, .09, ST_D)], at=[0, .092, 0], repeat=lin(1, 7, 1, 0, .0165, 0), mode="seam", blend=.0045),
                         cyly("band_low", .018, .036, .046, ST_L, round=.3), cyly("band_mid", .085, .098, .056, ST_L, round=.35)], at=[0, PY, PZ], rotate=[A, 0, 0])]
    tail = w(-.21)
    pts = [tail, (0, 1.24, -.13), (.015, 1.05, -.155), (.04, .86, -.13), (.035, .78, -.07), (.012, .80, -.02), (-.03, .88, -.04), (-.075, .80, -.09), (-.09, .55, -.07),
           (-.085, .25, -.11), (-.08, .06, -.18), (-.05, .008, -.27), (.06, .008, -.33), (.17, .008, -.28), (.2, .008, -.14)]
    sm = smooth([tuple(p) for p in pts], 5)
    plastic.append(path("cable", sm, .0072, BK2))
    plastic += [cylz("end_plug", -.14, -.08, .013, ST_D, x=.2, y=.013, round=.2), cylz("velcro", -.005, .02, .0, BK) if False else torus("tie", (.008, .80, -.004), .022, .006, BK3)]
    mats = {"Cast_iron": "cast_iron", "Plastic": "plastic", "Steel": "steel"}
    layers = [L("Cast_iron", base, .55, .3), L("Plastic", plastic, .45), L("Steel", steel+head, .3, .7)]
    return ("Stage microphone on a floor stand, 1.55 m. Mass: heavy round base, two telescopic tubes. Cut: crossed mesh grooves on the grille head. Added: collar with locking knob, swivel clip, tapered body with switch, plug and a cable hanging in a loop to the floor."), tg_(DIRS["microphone"], mats), layers

# ====================================================================== TOASTER
@design("everyday/props/kitchen/toaster")
def toaster():
    RD, RD_D = "#cc2f2b", "#8d1f20"
    DK, DK2 = "#2e3036", "#17181b"
    ST, ST_D = "#c8ced4", "#848c95"
    slots = lambda c, y0: [bx("slot", -.102, .102, y0, .4, .019, .049, c, round=.3, mirror="z")]
    enamel = [bx("body", -.145, .145, .032, .192, -.085, .085, RD, round=.5),
              cut("slots", slots(DK2, .09)),
              bx("belt", -.2, .2, .058, .062, -.2, .2, RD_D, mode="seam", blend=.003),
              cut("lever_slit", [bx("s", .12, .2, .065, .155, -.009, .009, DK2, round=.5)])]
    steel = [grp("top", [bx("plate", -.122, .122, .184, .1955, -.062, .062, ST, round=.5), *[{**s, "mode": "sub"} for s in slots(ST_D, .1)]]),
             cyly("stem", .1, .1, .001, ST) if False else bx("lever_arm", .12, .158, .128, .14, -.005, .005, ST, round=.3),
             cylx("dial_ring", .139, .149, .024, ST, y=.075, z=.043, round=.3)]
    plastic = [bx("base", -.15, .15, .012, .048, -.089, .089, DK, round=.45),
               grp("feet", [cyly("f", 0, .018, .013, DK2, x=.115, z=.062, round=.3), cyly("g", 0, .018, .013, DK2, x=.115, z=-.062, round=.3)], mirror="x"),
               bx("lever", .148, .175, .122, .146, -.028, .028, DK, round=.6),
               cylx("dial", .143, .163, .018, DK, y=.075, z=.043, round=.35), bx("dial_mark", .16, .1655, .078, .09, .040, .046, "#e8e8e8", round=.5),
               grp("buttons", [cylx("b", .14, .155, .0085, DK, round=.5)], at=[0, .085, -.043], repeat=lin(1, 3, 1, 0, .022, 0)),
               bx("tray", -.156, -.146, .02, .041, -.06, .06, DK2, round=.3), bx("tray_pull", -.162, -.152, .024, .036, -.022, .022, DK, round=.6),
               path("cord", [(-.14, .03, -.04), (-.154, .022, -.055), (-.162, .009, -.075), (-.158, .007, -.098), (-.138, .007, -.108)], .0065, DK2),
               cylx("cord_neck", -.158, -.14, .011, DK, y=.03, z=-.04, round=.3)]
    CRU, CRM, CRM_D = "#b9752f", "#f0d8a2", "#e3c282"
    def slice_(n, z, x, tilt, dy):
        def shape(c, t, g, nm):
            return grp(nm, [bx("sq", -.052-g, .052+g, -.06-g, .035, -t/2, t/2, c, round=.1),
                            cylz("lobe", -t/2, t/2, .033+g, c, x=.027, y=.033, mirror="x", round=.15), bx("mid", -.03, .03, .01, .058+g, -t/2, t/2, c, round=.2)])
        return grp(n, [shape(CRU, .020, .008, "crust"), shape(CRM, .0245, 0, "crumb"),
                       grp("pores", [ball("p", [a, b, .0125], [d, d*.8, .004], CRM_D) for a, b, d in ((-.025, .025, .012), (.018, .034, .009), (.0, .008, .007), (.031, .006, .011), (-.008, .044, .006))], mirror="z")],
                   at=[x, .185+dy, z], rotate=[0, 0, tilt])
    bread = [slice_("front", .034, -.008, 2.5, 0), slice_("back", -.034, .012, -2, .012)]
    mats = {"Enamel": "enamel", "Bread": "bread", "Steel": "steel", "Plastic": "plastic"}
    layers = [L("Enamel", enamel, .2), L("Bread", bread, .85), L("Steel", steel, .25, .8), L("Plastic", plastic, .45)]
    return ("Red pop-up toaster, 33 cm with its lever. Mass: soft rounded body. Cut: two slots, lever slit, belt seam. Added: steel top plate with wire guides, lever, dial, three buttons, dark base with feet, crumb tray, cord stub, two slices with crust and crumb."), tg_(DIRS["toaster"], mats), layers

# ====================================================================== LAPTOP
@design("everyday/props/tech/laptop")
def laptop():
    AL, AL_D, AL_DD = "#b9bfc7", "#8a919a", "#5b626b"
    KY, WELL = "#26282d", "#4a4f57"
    T = .02  # top of the base
    key = lambda n, x, z, w, d: bx(n, x-w/2, x+w/2, T-.004, T+.0015, z-d/2, z+d/2, KY, round=.25)
    base = [bx("base", -.17, .17, .004, T, -.118, .118, AL, round=.45),
            cut("well", [bx("w", -.148, .148, T-.0035, .05, -.092, .022, WELL, round=.05)]),
            cut("pad", [bx("p", -.06, .06, T-.0012, .05, .035, .103, AL_D, round=.1)]),
            cut("notch", [cylx("n", -.026, .026, .006, AL_D, y=T, z=.119)]),
            cut("speakers", [grp("holes", [bx("h", -.0028, .0028, T-.003, .05, -.005, .005, AL_DD, round=1)], at=[.159, 0, -.035], repeat=lin(1, 1, 8, 0, 0, .013))]),
            cut("speakers_l", [grp("holes", [bx("h", -.0028, .0028, T-.003, .05, -.005, .005, AL_DD, round=1)], at=[-.159, 0, -.035], repeat=lin(1, 1, 8, 0, 0, .013))]),
            cut("ports_r", [bx("usb", .16, .2, .0085, .0155, -.075, -.055, KY, round=.2), bx("usb2", .16, .2, .0085, .0155, -.045, -.025, KY, round=.2), cylx("jack", .16, .2, .0038, KY, y=.012, z=-.008)]),
            cut("ports_l", [bx("power", -.2, -.16, .0085, .0155, -.085, -.07, KY, round=.6), bx("hdmi", -.2, -.16, .0085, .0155, -.055, -.03, KY, round=.15), bx("usbc", -.2, -.16, .0095, .0145, -.015, -.002, KY, round=.8)]),
            bx("part_line", -.3, .3, .0105, .0112, -.3, -.11, AL_DD, mode="seam", blend=.0012)]
    base += [grp("row_f", [key("k", 0, 0, .0168, .009)], at=[0, 0, -.084], repeat=lin(14, 1, 1, .0205, 0, 0)),
             grp("rows", [key("k", 0, 0, .0172, .0145)], at=[-.0093, 0, -.0686], repeat=lin(13, 1, 1, .0205, 0, 0)),
             key("back", .1350, -.0686, .022, .0145),
             grp("row2", [key("k", 0, 0, .0172, .0145)], at=[.0048, 0, -.0505], repeat=lin(12, 1, 1, .0205, 0, 0)), key("tab", -.131, -.0505, .028, .0145), key("bsl", .1350, -.0505, .022, .0145),
             grp("row3", [key("k", 0, 0, .0172, .0145)], at=[.0005, 0, -.0324], repeat=lin(11, 1, 1, .0205, 0, 0)), key("caps", -.128, -.0324, .034, .0145), key("enter", .1295, -.0324, .033, .0145),
             grp("row4", [key("k", 0, 0, .0172, .0145)], at=[.0, 0, -.0143], repeat=lin(10, 1, 1, .0205, 0, 0)), key("shift_l", -.123, -.0143, .044, .0145), key("shift_r", .123, -.0143, .044, .0145),
             grp("row5_l", [key("k", 0, 0, .0172, .0145)], at=[-.108, 0, .0038], repeat=lin(4, 1, 1, .0205, 0, 0)), key("space", -.008, .0038, .098, .0145),
             grp("row5_r", [key("k", 0, 0, .0172, .0145)], at=[.0625, 0, .0038], repeat=lin(2, 1, 1, .0205, 0, 0)), key("left", .108, .0075, .0185, .007), key("up", .1285, .000, .0185, .007), key("down", .1285, .0075, .0185, .007), key("right", .139, .0075, .001, .007) if False else key("right", .147, .0075, .0001, .0001) if False else key("right", .1385, -.0000, .0001, .0001) if False else key("fn", .1085, -.0005, .0185, .006),
             grp("feet", [bx("f", .11, .14, 0, .006, .085, .097, KY, round=.5), bx("g", .11, .14, 0, .006, -.097, -.085, KY, round=.5)], mirror="x"),
             cylx("knuckle", .118, .148, .0065, AL_D, y=T+.001, z=-.113, round=.2, mirror="x"),
             cyly("light", T-.002, T+.0006, .0022, "#8fe39a", x=.155, z=.095)]
    H, A = .228, -16
    lid = grp("lid", [bx("shell", -.17, .17, .003, H, -.0085, .0, AL, round=.3),
                      cut("screen_well", [bx("s", -.162, .162, .016, H-.008, -.0028, .02, KY, round=.01)]),
                      cylz("camera", -.004, .0005, .0022, "#3d5a78", y=H-.0045),
                      cylz("badge", -.0098, -.008, .016, AL_D, y=H*.55, round=.2)], at=[0, T+.003, -.112], rotate=[A, 0, 0])
    hin = cylx("barrel", -.112, .112, .0062, AL_DD, y=T+.002, z=-.113, round=.2)
    glass = grp("screen", [bx("g", -.1625, .1625, .0155, H-.0075, -.0032, -.0012, "#27405c"),
                           box("shine", [-.07, H*.62, -.0012], [.05, .26, .0008], "#3d5d80", rotate=[0, 0, -35]),
                           bx("clip", -.1615, .1615, .0165, H-.0085, -.003, .0, "#27405c", mode="intersect")], at=[0, T+.003, -.112], rotate=[A, 0, 0])
    mats = {"Plastic": "plastic", "Aluminium_screen_lid": "aluminium", "Clear_glass_screen": "clear_glass"}
    layers = [L("Plastic", base, .4, .3), L("Aluminium_screen_lid", [lid, hin], .3, .6), L("Clear_glass_screen", [glass], .06, .1)]
    return ("Open laptop 34 cm wide. Mass: thin rounded base and lid. Cut: keyboard well, touch pad, ports, speaker holes, screen bezel. Added: keys of true size in rows, hinge barrel and knuckles, glass, feet."), tg_(DIRS["laptop"], mats, {"screen": hinge(["Aluminium_screen_lid", "Clear_glass_screen"], (0, T+.002, -.113), (1, 0, 0))}), layers

# ====================================================================== MAGAZINE
@design("everyday/props/household/magazine")
def magazine():
    RD, RD_D, YE, YE_D = "#cf2f30", "#9c1f24", "#f4c62e", "#d89f14"
    PG, PG2, PG_D = "#f3f0e6", "#e6e1d3", "#bdb6a4"
    W, D = .105, .142
    def leaf(n, y0, y1, c, yaw, w=W, d=D, extra=()):
        return grp(n, [bx("s", 0, w+W, y0, y1, -d, d, c), *extra], at=[-W, 0, 0], rotate=[0, yaw, 0])
    paper = [leaf("back", 0, .0022, RD_D, -1.6),
             leaf("p1", .0018, .0048, PG, -1.0, W-.004, D-.003), leaf("p2", .0044, .0074, PG2, .2, W-.003, D-.0035),
             leaf("p3", .007, .01, PG, .9, W-.0045, D-.003), leaf("p4", .0096, .0122, PG2, .3, W-.004, D-.0035),
             cylz("spine", -D, D, .0066, RD, x=-W+.002, y=.0068, round=.15)]
    Y = .0122; C = .05; h = C/math.sqrt(2)
    cover = grp("cover", [bx("c", -W, W, Y, Y+.0028, -D, D, RD), box("corner_cut", [W, Y, D], [C*1.4142, .02, C*1.4142], RD, rotate=[0, 45, 0], mode="sub")])
    flap = grp("flap", [grp("tilt", [box("sq", [0, 0, 0], [C, .0028, C], RD, rotate=[0, 45, 0]), bx("half", 0, C, -.01, .01, -C, C, RD, mode="intersect")], rotate=[0, 0, 15])],
               at=[W-C/2, Y+.0014, D-C/2], rotate=[0, -45, 0])
    top = Y+.0028
    r = lambda n, x0, x1, z0, z1, c, lift=.0014, **k: bx(n, x0, x1, top-.001, top+lift, z0, z1, c, **k)
    art = [r("title", -.088, .09, -.128, -.088, YE, .0022, round=.15), r("sub", -.088, .02, -.081, -.072, PG, .0012), r("frame", -.09, .09, -.062, .09, PG, .0008),
           r("sky", -.084, .084, -.056, .084, "#86c5ea", .0016)]
    Z0, Z1 = -.056, .084
    def clipped(n, c, x, z, rr, lift):
        return grp(n, [cyly("d", top-.001, top+lift, rr, c, x=x, z=z), bx("k", -.084, .084, -1, 1, Z0, Z1, c, mode="intersect")])
    art += [cyly("sun", top, top+.003, .019, "#ffd23a", x=.048, z=-.026),
            grp("rays", [bx("ray", -.0022, .0022, top, top+.0026, -.006, .006, "#ffd23a", round=.5)], at=[.048, 0, -.026], repeat=rad(8, .028)),
            clipped("hill_far", "#6fae52", .06, .128, .105, .0022), clipped("hill_near", "#3f8b43", -.072, .122, .092, .0028),
            r("ground", -.084, .084, .062, .084, "#7cbb4b", .0032),
            r("house", -.042, .012, .034, .07, "#f6ead2", .0042),
            grp("roof", [box("sq", [-.015, top+.002, .034], [.044, .0052, .044], "#b8432f", rotate=[0, 45, 0]), bx("half", -.06, .03, -1, 1, -.01, .0355, "#b8432f", mode="intersect")]),
            r("chimney", -.001, .008, .006, .024, "#8a4a35", .0036),
            r("door", -.021, -.008, .05, .07, "#7b4a28", .0052), r("win", -.037, -.027, .042, .052, "#4f8fc4", .0052), r("win2", -.002, .007, .042, .052, "#4f8fc4", .0052),
            r("path", -.02, -.009, .07, .084, "#e2c48d", .0042),
            r("line1", -.088, .05, .1, .109, PG, .0012), r("line2", -.088, .025, .115, .122, YE, .0012),
            cyly("tag", top-.001, top+.0016, .016, YE_D, x=.066, z=-.107)]
    art[-1] = cyly("tag", top, top+.003, .015, "#2f6fb0", x=.066, z=-.108)
    steel = [bx("staple", -W-.0062, -W+.001, .006, .0128, -.01, .01, "#aab2ba", round=.4, repeat=lin(1, 1, 2, 0, 0, .15))]
    steel = [grp("staples", [bx("s", -W-.0068, -W+.0005, .0055, .0137, -.011, .011, "#aab2ba", round=.4)], repeat=lin(1, 1, 2, 0, 0, .16))]
    mats = {"Paper": "paper", "Steel": "steel"}
    layers = [L("Paper", paper+[cover, flap]+art, .35), L("Steel", steel, .3, .8)]
    return ("Glossy magazine, 21 x 28 cm, lying flat. Mass: a thin stack of slightly fanned leaves. Added: spine with two staples, red cover with a lifted corner, blank yellow title bar, picture of a house, hills and sun in low relief."), tg_(DIRS["magazine"], mats), layers

# ====================================================================== DOLLHOUSE
@design("everyday/props/toys/dollhouse")
def dollhouse():
    W1, W2, W3 = "#e8cf9f", "#c79a62", "#9c7142"
    ROOF, ROOF_D = "#c23d33", "#8c2620"
    WHITE, PINK, BLUE, SAGE, BUT, TEAL, ROSE = "#f4f1ea", "#e7a7b0", "#86aed4", "#a9c3a0", "#f0d98c", "#5f9e99", "#c9606c"
    F1, F2, F3 = .036, .305, .574   # floor levels
    D = .16
    wood, roof, paint, paper = [], [], [], []
    wood += [bx("base", -.385, .385, 0, F1, -D-.012, D+.02, W2, round=.08),
             grp("floor2", [bx("f", -.36, .36, F2-.018, F2, -D, D, W1), bx("hole", -.1, -.018, F2-.1, F2+.1, -.15, -.02, W1, mode="sub")]),
             grp("floor3", [bx("f", -.36, .36, F3-.018, F3, -D, D, W1), bx("hole", .018, .1, F3-.1, F3+.1, -.15, -.02, W1, mode="sub")]),
             grp("plank_lines", [bx("j", -.0012, .0012, -.005, .005, -.2, .2, W3)], at=[0, F1, 0], repeat=lin(17, 1, 1, .041, 0, 0), mode="seam", blend=.002)]
    wins = [(y, z) for y in (F1+.135, F2+.135) for z in (0,)]
    side = [bx("side", .345, .365, F1-.02, F3, -D, D, W1, mirror="x")]
    side.append(cut("side_windows", [grp("w", [bx("h", -.42, -.3, -.058, .058, -.05, .05, W3)], at=[0, F1+.14, 0], repeat=lin(1, 2, 1, 0, F2-F1, 0)) if False else
                                      grp("w", [bx("h", .3, .42, -.058, .058, -.048, .048, W3)], at=[0, (F1+F2)/2+.135, 0], repeat=lin(1, 2, 1, 0, F2-F1, 0), mirror="x")]))
    wood.append(grp("sides", side))
    wood += [grp("mid_wall", [bx("w", -.01, .01, F1-.01, F3-.01, -D, D-.004, W1),
                              bx("door", -.1, .1, F1-.0, F1+.19, .03, .11, W2, mode="sub"), bx("door2", -.1, .1, F2, F2+.19, .03, .11, W2, mode="sub")])]
    YA = .835
    back = [poly("back_wall", [(-.365, F1-.02), (.365, F1-.02), (.365, F3+.01), (0, YA), (-.365, F3+.01)], "xy", W1, depth=(-D-.012, -D+.006)),
            cut("back_windows", [grp("w", [bx("h", -.045, .045, -.055, .055, -.3, 0, W3)], at=[0, (F1+F2)/2+.135, 0], repeat=lin(2, 2, 1, .37, F2-F1, 0)),
                                 cylz("round", -.3, 0, .055, W3, y=F3+.11)])]
    wood.append(grp("back", back))
    # window frames: sides and back
    def frame(n, w, h, at, yaw, rep=None):
        g = [bx("o", -w/2-.014, w/2+.014, -h/2-.014, h/2+.014, -.006, .012, WHITE, round=.2), bx("i", -w/2+.004, w/2-.004, -h/2+.004, h/2-.004, -.05, .05, WHITE, mode="sub")]
        return grp(n, [grp("f", [grp("ring", g), bx("v", -.004, .004, -h/2, h/2, -.002, .007, WHITE), bx("hz", -w/2, w/2, -.004, .004, -.002, .007, WHITE),
                                 bx("sill", -w/2-.022, w/2+.022, -h/2-.024, -h/2-.01, -.004, .024, WHITE, round=.3)], repeat=rep or lin(1, 1, 1, 0, 0, 0))], at=P(*at), rotate=[0, yaw, 0])
    paint += [frame("sw_r", .096, .116, (.366, (F1+F2)/2+.135, 0), 90, lin(1, 2, 1, 0, F2-F1, 0)), frame("sw_l", .096, .116, (-.366, (F1+F2)/2+.135, 0), -90, lin(1, 2, 1, 0, F2-F1, 0)),
              frame("bw", .09, .11, (0, (F1+F2)/2+.135, -D-.013), 180, lin(2, 2, 1, .37, F2-F1, 0)),
              ring("round_frame", -.006, .006, .07, .052, WHITE)]
    paint[-1] = torus("round_frame", (0, F3+.11, -D-.013), .06, .009, WHITE, rotate=[90, 0, 0])
    # wallpapers on the back wall inside, with the windows cut out
    for i, (x, y, c, c2) in enumerate(((-.1775, F1, SAGE, "#94b08b"), (.1775, F1, BUT, "#ddc373"), (-.1775, F2, BLUE, "#7399c2"), (.1775, F2, PINK, "#d6919c"))):
        kids = [bx("sheet", x-.167, x+.167, y+.001, y+.25, -D+.004, -D+.009, c),
                grp("stripes", [bx("s", -.006, .006, y+.001, y+.25, -D+.005, -D+.0102, c2)], at=[x, 0, 0], repeat=lin(8, 1, 1, .042, 0, 0))]
        kids.append(bx("win", (1 if x > 0 else -1)*.185-.06, (1 if x > 0 else -1)*.185+.06, (F1+F2)/2+.135+(y-F1)-.07, (F1+F2)/2+.135+(y-F1)+.07, -.3, 0, c, mode="sub"))
        paper.append(grp(f"paper{i}", kids))
    paint += [grp("inner_frames", [bx("o", -.058, .058, -.068, .068, -.004, .004, WHITE), bx("i", -.044, .044, -.054, .054, -.05, .05, WHITE, mode="sub"),
                                   bx("v", -.004, .004, -.055, .055, -.003, .003, WHITE), bx("h", -.045, .045, -.004, .004, -.003, .003, WHITE)],
                  at=[0, (F1+F2)/2+.135, -D+.011], repeat=lin(2, 2, 1, .37, F2-F1, 0))]
    # ladders
    def ladder(n, x, y0, y1):
        zb, zt = .0, -.085
        return grp(n, [rod("a", (x-.028, y0, zb+.02), (x-.028, y1+.02, zt), .007, W2), rod("b", (x+.028, y0, zb+.02), (x+.028, y1+.02, zt), .007, W2),
                       *[rod(f"r{k}", (x-.028, y0+(y1-y0)*k/7, zb+.02+(zt-zb-.02)*k/7), (x+.028, y0+(y1-y0)*k/7, zb+.02+(zt-zb-.02)*k/7), .005, W3) for k in range(1, 7)]])
    wood += [ladder("ladder1", -.058, F1, F2), ladder("ladder2", .058, F2, F3)]
    def legs(n, x, y, z, w, d, h, c=W2, r=.007):
        return grp(n, [bx("l", w/2-2*r, w/2, 0, h, d/2-2*r, d/2, c)], at=[x, y, z], mirror="xz")
    def table(n, x, y, z, w, d, h):
        return [bx(n+"_top", x-w/2, x+w/2, y+h-.012, y+h, z-d/2, z+d/2, W2, round=.2), legs(n+"_legs", x, y, z, w-.012, d-.012, h-.008)]
    def chair(n, x, y, z, yaw, seat):
        wood.append(grp(n, [bx("seat", -.025, .025, .048, .058, -.025, .025, W2), grp("l", [bx("l", .013, .024, 0, .05, .013, .024, W2)], mirror="xz"),
                            bx("post", .014, .024, .05, .125, -.025, -.015, W2, mirror="x"), bx("rail", -.022, .022, .098, .122, -.024, -.016, W2, round=.3)], at=[x, y, z], rotate=[0, yaw, 0]))
        paint.append(bx(n+"_cushion", x-.02, x+.02, y+.056, y+.066, z-.02, z+.02, seat, round=.6))
    # kitchen, lower left
    wood += table("table", -.23, F1, .03, .11, .09, .085)
    chair("chair_a", -.31, F1, .03, 90, ROSE); chair("chair_b", -.15, F1, .03, -90, ROSE)
    paint += [bx("stove", -.33, -.24, F1, F1+.095, -.155, -.08, WHITE, round=.08), bx("oven", -.315, -.255, F1+.018, F1+.062, -.082, -.076, "#4a5058", round=.15),
              bx("handle", -.305, -.265, F1+.068, F1+.076, -.082, -.068, "#8d949c", round=.5), cyly("ring_a", F1+.093, F1+.101, .017, "#3a3e45", x=-.305, z=-.117), cyly("ring_b", F1+.093, F1+.101, .017, "#3a3e45", x=-.262, z=-.117),
              bx("stove_back", -.33, -.24, F1+.09, F1+.13, -.155, -.14, WHITE, round=.2),
              bx("cupboard", -.22, -.14, F1, F1+.09, -.155, -.09, TEAL, round=.08), bx("counter", -.225, -.135, F1+.088, F1+.1, -.155, -.084, W1, round=.2),
              bx("knob_k", -.188, -.172, F1+.05, F1+.062, -.092, -.083, BUT, round=.6),
              cyly("plate", F1+.085, F1+.09, .024, WHITE, x=-.23, z=.03, round=.3), lx("cup", (-.2, F1+.097, .045), [(.008, -.012), (.012, .012)], BLUE)]
    # living room, lower right
    paint += [cyly("rug", F1-.002, F1+.005, .09, ROSE, x=.19, z=.03), cyly("rug_in", F1-.002, F1+.007, .062, BUT, x=.19, z=.03),
              bx("sofa_base", .13, .30, F1+.018, F1+.055, -.15, -.07, TEAL, round=.3), bx("sofa_back", .13, .30, F1+.05, F1+.125, -.152, -.122, TEAL, round=.55),
              bx("arm_l", .12, .147, F1+.04, F1+.085, -.15, -.066, TEAL, round=.65), bx("arm_r", .283, .31, F1+.04, F1+.085, -.15, -.066, TEAL, round=.65),
              bx("seat_l", .147, .214, F1+.05, F1+.07, -.125, -.068, "#78b4ae", round=.6), bx("seat_r", .216, .283, F1+.05, F1+.07, -.125, -.068, "#78b4ae", round=.6),
              lx("shade", (.053, F1+.155, -.11), [(.033, -.026), (.019, .026)], BUT)]
    wood += [grp("sofa_feet", [bx("f", .065, .08, 0, .022, .025, .04, W3)], at=[.215, F1, -.11], mirror="xz"),
             cyly("lamp_foot", F1, F1+.012, .025, W3, x=.053, z=-.11), rod("lamp_pole", (.053, F1, -.11), (.053, F1+.135, -.11), .006, W3),
             *table("coffee", .2, F1, .045, .085, .06, .048),
             bx("tv_stand", .255, .335, F1, F1+.055, .01, .1, W2, round=.1), bx("tv", .3, .318, F1+.052, F1+.12, .015, .095, W3, round=.15)]
    paint.append(bx("tv_screen", .296, .302, F1+.062, F1+.11, .024, .086, "#3b5570", round=.1))
    # bedroom, upper left
    wood += [bx("bed_frame", -.33, -.19, F2+.018, F2+.042, -.15, .06, W2, round=.15), grp("bed_legs", [bx("l", .056, .07, 0, .025, .09, .104, W2)], at=[-.26, F2, -.045], mirror="xz"),
             bx("headboard", -.335, -.185, F2+.01, F2+.115, -.158, -.14, W2, round=.3), bx("footboard", -.335, -.185, F2+.01, F2+.07, .05, .066, W2, round=.3),
             bx("night", -.17, -.12, F2, F2+.065, -.15, -.095, W1, round=.1),
             bx("wardrobe", -.12, -.035, F2, F2+.17, -.156, -.1, W2, round=.05) if False else bx("toy_chest", -.335, -.27, F2, F2+.05, .09, .14, W3, round=.25)]
    paint += [bx("mattress", -.322, -.198, F2+.04, F2+.062, -.14, .05, WHITE, round=.4), bx("quilt", -.326, -.194, F2+.048, F2+.072, -.085, .052, PINK, round=.35),
              bx("fold", -.327, -.193, F2+.066, F2+.075, -.09, -.065, WHITE, round=.6), bx("pillow", -.3, -.22, F2+.058, F2+.084, -.135, -.098, WHITE, round=.85),
              cyly("lamp_b", F2+.062, F2+.09, .006, "#8d949c", x=-.145, z=-.122), lx("lamp_s", (-.145, F2+.103, -.122), [(.024, -.018), (.013, .018)], BUT),
              bx("night_knob", -.151, -.139, F2+.035, F2+.047, -.097, -.089, BUT, round=.6)]
    # bathroom, upper right
    paint += [grp("tub", [bx("o", .19, .33, F2+.02, F2+.085, -.15, -.065, WHITE, round=.6), bx("i", .202, .318, F2+.035, F2+.2, -.138, -.077, "#dce6ea", round=.6, mode="sub")]),
              grp("tub_feet", [ball("f", [.048, .014, .028], .028, BUT)], at=[.26, F2, -.108], mirror="xz"),
              rod("tap", (.325, F2+.075, -.108), (.325, F2+.11, -.108), .006, "#aab2ba"), rod("tap2", (.325, F2+.11, -.108), (.3, F2+.105, -.108), .006, "#aab2ba"),
              lx("basin_foot", (.145, F2+.035, -.125), [(.022, -.036), (.01, -.02), (.014, .036)], WHITE),
              grp("basin", [lx("b", (.145, F2+.083, -.125), [(.015, -.015), (.033, .012)], WHITE), cyly("h", F2+.084, F2+.12, .025, "#dce6ea", x=.145, z=-.125, mode="sub")]),
              torus("mirror_rim", (.145, F2+.15, -D+.012), .03, .006, BUT, rotate=[90, 0, 0]), cylz("mirror", -D+.008, -D+.014, .03, "#b9d8e4", x=.145, y=F2+.15),
              lx("toilet", (.29, F2+.022, .05), [(.02, -.023), (.016, .0), (.03, .022)], WHITE), bx("cistern", .318, .342, F2+.03, F2+.1, .025, .075, WHITE, round=.3),
              cyly("seat_t", F2+.042, F2+.05, .032, TEAL, x=.29, z=.05, round=.4),
              bx("mat", .16, .24, F2-.002, F2+.005, -.04, .03, BLUE, round=.4)]
    # attic
    wood += [bx("trunk", -.2, -.11, F3, F3+.05, -.12, -.06, W3, round=.2), cylx("lid_t", -.2, -.11, .03, W2, y=F3+.048, z=-.09, round=.2),
             bx("crate", -.09, -.035, F3, F3+.055, -.14, -.085, W2, round=.05), bx("shelf", .13, .24, F3+.075, F3+.086, -.155, -.12, W2),
             bx("shelf_post", .14, .152, F3, F3+.08, -.155, -.13, W2), bx("shelf_post2", .218, .23, F3, F3+.08, -.155, -.13, W2)]
    paint += [bx("strap", -.162, -.148, F3, F3+.08, -.123, -.057, "#d9b34a", round=.2), bx("book_a", .145, .162, F3+.085, F3+.135, -.15, -.125, ROSE),
              bx("book_b", .164, .178, F3+.085, F3+.125, -.15, -.125, TEAL), ball("toy_ball", [.205, F3+.108, -.138], .045, BLUE)]
    # roof: two shingled slopes
    ex, ey = .41, F3-.02
    ang = math.degrees(math.atan2(YA+.022-ey, ex)); ln = math.hypot(ex, YA+.022-ey)
    for sg in (1, -1):
        rows = [bx(f"row{k}", -ln/2+ln*k/7, -ln/2+ln*(k+1)/7+.012, .006, .016+.0, -D-.03, D+.028, ROOF if k % 2 else "#cf4a3e") for k in range(7)]
        rows = [box(f"row{k}", P(sg*(ln/2-ln*(k+.5)/7), .013, 0), P(ln/7+.012, .012, 2*D+.058), "#cf4a3e" if k % 2 else ROOF, rotate=[0, 0, sg*4], round=.15) for k in range(7)]
        roof.append(grp(f"slope{sg}", [box("deck", [0, 0, 0], [ln+.01, .018, 2*D+.05], ROOF_D),
                                       *rows,
                                       grp("slits", [bx("s", -ln/2, ln/2, .004, .05, -.0022, .0022, ROOF_D)], repeat=lin(1, 1, 8, 0, 0, .048), mode="seam", blend=.003)],
                        at=[sg*ex/2, (YA+.022+ey)/2, 0], rotate=[0, 0, -sg*ang]))
    roof.append(cylz("ridge", -D-.032, D+.03, .017, ROOF_D, y=YA+.032, round=.3))
    chim = [bx("stack", .15, .225, .66, .86, -.09, -.02, "#e6d5b4"), bx("cap", .14, .235, .855, .88, -.1, -.01, W3, round=.2), bx("pot", .172, .203, .875, .9, -.07, -.04, ROOF_D, round=.3)]
    wood.append(grp("chimney", chim))
    wood.append(grp("gable_trim", [rod("t", (.375, F3-.005, D-.008), (0, YA-.002, D-.008), .01, W2, rd=0)], mirror="x"))
    wood, roof, paint, paper = (scaled(x, .89) for x in (wood, roof, paint, paper))
    mats = {"Lumber": "lumber", "Wood_roof": "wood", "Plastic": "plastic", "Paper": "paper"}
    layers = [L("Lumber", wood, .65), L("Wood_roof", roof, .6), L("Plastic", paint, .45), L("Paper", paper, .85)]
    return ("Open-fronted dollhouse 0.82 m wide and 0.9 m tall. Mass: walls with thickness, two floors and an attic. Cut: windows at sides and back, doorways, ladder holes. Added: striped wallpapers, two ladders, furnished kitchen, "
            "living room, bedroom and bathroom, attic things, red shingled roof, chimney."), tg_(DIRS["dollhouse"], mats), layers

# ================================================================ write
def main(names):
    for t in names or list(FUN):
        about, tg, layers = FUN[t]()
        d = ROOT/DIRS[t]
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d/"candidates/c02.json", "w"), indent=1, default=float)
        n = json.dumps(layers).count('"brush"')+json.dumps(layers).count('"points"')
        print(DIRS[t], "c02", n)

if __name__ == "__main__":
    main(sys.argv[1:])
