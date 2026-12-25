"""REDO 26: seesaw, crowbar, dominoes, saltshaker, eraser, postage stamp, lightning bolt; tomato, onion, pickle, cucumber, waffle.
Usage: python tools/designs/redo26.py name ...   (writes the candidate)
Small things are designed in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, grp, lathe, ball, L, lin, rad
from he01 import R, euler, rot, curve
from people import basis, V, unit
from redo15 import Field, el, sub, tube, lay, inlay, pinterp, lathe_y

OUT = {}
def piece(f): OUT[f.__name__] = f; return f
CAND = dict(seesaw="c02", crowbar="c02", dominoes="c02", saltshaker="c02", eraser="c02", postage_stamp="c02", lightning_bolt="c02", tomato="c03", onion="c02", pickle="c02", cucumber="c02", waffle="c02")
DIRS = dict(seesaw="everyday/props/toys/seesaw", crowbar="everyday/props/tools/crowbar", dominoes="everyday/props/toys/dominoes",
            saltshaker="everyday/props/kitchen/saltshaker", eraser="everyday/props/household/eraser", postage_stamp="everyday/props/household/postage_stamp",
            lightning_bolt="everyday/props/nature/lightning_bolt", **{n: "food/props/food/"+n for n in ("tomato", "onion", "pickle", "cucumber", "waffle")})

def tags(n, layers, mount=None, parts=None, hollow=()):
    m = json.loads((ROOT/DIRS[n]/"meta.json").read_text(encoding="utf-8"))["tags"]
    t = {k: m[k] for k in ("schema", "is", "aka", "setting") if k in m}
    t["mount"] = mount or m["mount"]
    t["layers"] = {}
    for k, v in layers.items():
        d = {"material": v} if isinstance(v, str) else dict(v)
        if k in hollow: d["hollow"] = True
        t["layers"][k] = d
    if parts: t["parts"] = parts
    return t

def halfspace(n, p, nr, c, big):
    """Keeps the side of the plane through p that lies against the normal nr (use as intersect)."""
    nr = unit(V(nr)); y = V(0, 1, 0) if abs(nr[1]) < .9 else V(1, 0, 0); y = unit(y-nr*(y@nr)); M = np.column_stack([nr, y, np.cross(nr, y)])
    return box(n, R(V(p)-nr*big/2), [big]*3, c, rotate=euler(M), mode="intersect")


# ================================================================ seesaw
@piece
def seesaw():
    YEL, RED, BLUE, BLUE2, STEEL, RUB = "#f4bf2a", "#d8392c", "#2a68c4", "#2458a6", "#b9c0c6", "#26282c"
    PY, TILT, TOP = .50, 14.6, .07     # axle height, rest angle (+z end down), plank centre above the axle
    half_w = .13
    # plank
    out = grp("outline", [box("mid", [0, 0, 0], [2*half_w, .2, 2.9-2*half_w], YEL),
                          cyl("end", [0, 0, 1.45-half_w], half_w, .2, YEL, mirror="z")], mode="intersect")
    plank = [grp("board", [box("plank", [0, 0, 0], [.262, .065, 2.92], YEL, round=.35), out], at=[0, TOP, 0])]
    for s in (-1, 1):
        z = s*1.17
        seat = [box("pan", [0, TOP+.048, z], [.31, .042, .42], RED, round=.6),
                box("lip", [0, TOP+.085, z+s*.19], [.29, .085, .06], RED, round=.55, blend=.025),
                sub(el("dish", (0, (TOP+.125), z-s*.02), (.25, .12, .32), "#c23026"), blend=.012)]
        for i in range(3): seat.append(box(f"grip{i}", [0, TOP+.068, z-s*(.02+.055*(i-1))], [.15, .012, .016], "#e8584a", round=.5))
        plank.append(grp(f"seat{int(s>0)}", seat))
    steel, rubber = [], []
    for s in (-1, 1):
        z = s*.82; k = int(s > 0)
        h = TOP+.33
        pts = [(-.095, TOP+.02, z), (-.095, TOP+.2, z), (-.093, h-.045, z), (-.07, h-.008, z), (-.02, h, z), (.02, h, z), (.07, h-.008, z), (.093, h-.045, z), (.095, TOP+.2, z), (.095, TOP+.02, z)]
        steel.append(tube(f"handle{k}", [(*p, .018) for p in pts], BLUE))
        rubber.append(cyl(f"grip{k}", [0, h, z], .026, .11, RUB, axis="x", round=.3))
        for x in (-.095, .095):
            steel.append(cyl(f"flange{k}{x}", [x, TOP+.04, z], .033, .018, STEEL, round=.2))
            for dz in (-.022, .022): steel.append(el(f"bolt{k}{x}{dz}", (x, TOP+.048, z+dz), (.016, .014, .016), "#dfe3e6"))
        # tyre buffer in a fork under the end
        tz, ty = s*1.22, TOP-.155
        ring = [cyl("tyre", [0, ty, tz], .11, .085, RUB, axis="x", round=.55), cyl("bore", [0, ty, tz], .052, .2, RUB, axis="x", mode="sub")]
        for x in (-.02, .02): ring.append(grp(f"tread{x}", [cyl("o", [x, ty, tz], .13, .009, "#111216", axis="x"), cyl("i", [x, ty, tz], .103, .03, "#111216", axis="x")] if False else [cyl("o", [x, ty, tz], .13, .009, "#111216", axis="x"), cyl("i", [x, ty, tz], .103, .03, "#111216", axis="x", mode="sub")], mode="sub"))
        rubber.append(grp(f"wheel{k}", ring))
        steel.append(cyl(f"rim{k}", [0, ty, tz], .057, .07, STEEL, axis="x", round=.15))
        steel.append(cyl(f"pin{k}", [0, ty, tz], .019, .15, "#8d959d", axis="x", round=.3))
        for x in (-.062, .062):
            steel.append(box(f"fork{k}{x}", [x, (ty+TOP-.033)/2, tz], [.022, TOP-.033-ty+.03, .06], BLUE, round=.4))
        steel.append(box(f"forkplate{k}", [0, TOP-.042, tz], [.17, .022, .13], BLUE, round=.3))
    # saddle round the axle
    steel.append(box("saddle", [0, TOP-.04, 0], [.29, .025, .3], BLUE2, round=.3))
    for x in (-.138, .138):
        steel.append(box(f"cheek{x}", [x, TOP, 0], [.022, .09, .26], BLUE2, round=.35))
        for z in (-.08, .08): steel.append(cyl(f"sbolt{x}{z}", [x*1.085, TOP, z], .017, .014, STEEL, axis="x", round=.4))
    steel.append(cyl("sleeve", [0, 0, 0], .046, .3, BLUE2, axis="x", round=.15))
    steel.append(box("web", [0, TOP-.07, 0], [.24, .06, .06], BLUE2, round=.3))
    tilt = lambda kids: [grp("swing", kids, at=[0, PY, 0], rotate=[TILT, 0, 0])]
    # stand
    frame = []
    ang = math.degrees(math.atan2(.23, .52))
    a = math.radians(ang)
    side = [box("slab", [0, .29, 0], [.038, .54, .66], BLUE, round=.1)]
    for s in (-1, 1):
        nr = V(0, math.sin(a), s*math.cos(a))
        side.append(halfspace(f"slant{int(s>0)}", (0, .52, s*.095), nr, BLUE, 1.6))
    side += [cyl("crown", [0, PY, 0], .098, .038, BLUE, axis="x", round=.2),
             sub(cyl("window", [0, .21, 0], .075, .2, BLUE2, axis="x"), blend=.008),
             sub(cyl("window2", [0, .35, 0], .036, .2, BLUE2, axis="x"), blend=.008)]
    for s in (-1, 1):
        x = s*.19
        frame.append(grp(f"side{int(s>0)}", side, at=[x, 0, 0]))
        for z in (-1, 1):
            frame.append(tube(f"rib{s}{z}", [(x+s*.02, .06, z*.3, .019), (x+s*.02, PY-.02, z*.088, .019)], BLUE2))
        frame.append(box(f"foot{s}", [x+s*.015, .02, 0], [.13, .04, .78], BLUE2, round=.3))
        for z in (-.35, .35):
            frame.append(cyl(f"washer{s}{z}", [x+s*.03, .045, z], .03, .014, STEEL, round=.2))
            frame.append(S("polygon", f"fbolt{s}{z}", [x+s*.03, .06, z], [.036, .022, .036], "#dfe3e6", points=6))
        frame.append(cyl(f"boss{s}", [x+s*.02, PY, 0], .065, .03, BLUE2, axis="x", round=.25))
        frame.append(S("polygon", f"nut{s}", [x+s*.05, PY, 0], [.07, .036, .07], STEEL, points=6, rotate=[0, 0, 90]))
        frame.append(cyl(f"cap{s}", [x+s*.07, PY, 0], .018, .024, "#dfe3e6", axis="x", round=.5))
    frame.append(cyl("axle", [0, PY, 0], .026, .44, "#8d959d", axis="x"))
    frame.append(cyl("brace", [0, .11, 0], .028, .38, BLUE2, axis="x"))
    return "Seesaw: a long painted plank with rounded ends and two moulded seats, bent steel grips, tyre buffers in forks, a pivot stand of two braced A-plates with axle nuts and bolted feet; the plank rests on the front tyre.", \
        tags("seesaw", {"Steel_frame": {"material": "steel", "finish": ["painted"]}, "Wood_plank": {"material": "lumber", "finish": ["painted"]},
                        "Steel_handles": "steel", "Rubber_plank": "rubber"}, hollow=("Steel_handles",),
             parts={"plank": {"layers": ["Wood_plank", "Steel_handles", "Rubber_plank"], "joint": "hinge", "pivot": [0, PY, 0], "axis": [1, 0, 0]}}), \
        [L("Steel_frame", frame, .5, .3), L("Wood_plank", tilt(plank), .55), L("Steel_handles", tilt(steel), .4, .4), L("Rubber_plank", tilt(rubber), .8)]


# ================================================================ crowbar
def wedge(n, at, M, ln, w, t0, t1, c, notch=None):
    """A flat tool end along local y from 0 to ln: width w (x), thickness (z) t0 -> t1."""
    kids = [box("blank", [0, ln/2, 0], [w, ln, t0], c, round=.12)]
    for s in (-1, 1):
        nr = unit(V(0, (t0-t1)/2, s*ln))
        kids.append(halfspace(f"face{int(s>0)}", (0, 0, s*t0/2), nr, c, ln*5))
    if notch:
        depth, mouth = notch
        for s in (-1, 1): pass
        v = [box("vb", [0, ln, 0], [mouth, 2*depth, 4*t0], c)]
        for s in (-1, 1):
            nr = unit(V(s*depth, -mouth/2, 0))
            v.append(halfspace(f"v{int(s>0)}", (s*mouth/2, ln, 0), nr, c, ln*4))
        kids.append(grp("vee", v, mode="sub"))
    return grp(n, kids, at=R(at), rotate=euler(M))

@piece
def crowbar():
    BLUE, BARE = "#2463b8", "#c6ccd2"
    r = 1.1
    # path in the y-z plane, built from heading angle against arc length (curvature eases in and out)
    def walk(start, h0, segs, ds=.9):
        p = V(*start); h = h0; pts = [p.copy()]
        for ln, turn in segs:
            n = max(1, int(round(ln/ds)))
            for i in range(n):
                t = turn/n
                h += t/2; p = p+V(0, math.sin(math.radians(h)), math.cos(math.radians(h)))*(ln/n); h += t/2
                pts.append(p.copy())
        return pts, h
    # from the chisel bend forward: straight shaft, gooseneck
    tail, _ = walk((0, r, -27), 180, [(2.0, 0), (6.0, -26)])      # walked backwards, rising
    neck, hend = walk((0, r, -27), 0, [(46, 0), (4.5, 24), (16.5, 164), (3.5, 22), (1.2, 0)])
    pts = tail[::-1]+neck[1:]
    def octo(n, a, b, rr, c):
        d = b-a; ln = np.linalg.norm(d); y = d/ln; x = V(1, 0, 0); z = np.cross(x, y)
        M = np.column_stack([x, y, z]) @ rot([0, 22.5, 0])
        return S("polygon", n, R((a+b)/2), [round(2*rr, 3), round(ln+.16, 3), round(2*rr, 3)], c, points=8, rotate=euler(M))
    bar = []
    i = 0
    # merge collinear steps of the straight shaft
    simple = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        if np.linalg.norm(unit(b-a)-unit(c-b)) > 1e-4: simple.append(b)
    simple.append(pts[-1])
    for i, (a, b) in enumerate(zip(simple, simple[1:])): bar.append(octo(f"bar{i}", a, b, r, BLUE))
    def end_frame(a, b):
        y = unit(b-a); x = V(1, 0, 0); return np.column_stack([x, y, np.cross(x, y)])
    # claw: a collar groove, bare steel flattening and widening into a split nail puller
    a, b = simple[-2], simple[-1]; y = unit(b-a)
    bar.append(octo("claw_neck", b, b+y*.5, r*.8, "#8b939b"))
    bar.append(octo("claw_root", b+y*.4, b+y*1.6, r*.97, BARE))
    bar.append(wedge("claw", b+y*1.2, end_frame(a, b), 5.6, 2.9, 1.9, .55, BARE, notch=(3.4, 1.15)))
    a, b = simple[1], simple[0]; y = unit(b-a)
    bar.append(octo("chisel_neck", b, b+y*.5, r*.8, "#8b939b"))
    bar.append(octo("chisel_root", b+y*.4, b+y*1.4, r*.97, BARE))
    bar.append(wedge("chisel", b+y*1.1, end_frame(a, b), 4.8, 2.6, 1.9, .34, BARE))
    lowest = 0
    return "Crowbar: an eight-sided blue bar with a smooth gooseneck, a split claw of bare steel on the hook and a flat bevelled chisel on the lifted tail.", \
        tags("crowbar", {"Steel": "steel"}), [lay("Steel", bar, .35, .5)]


# ================================================================ dominoes
@piece
def dominoes():
    BODY, WHITE, FELT, BRASS = "#20242b", "#f3efe4", "#1f7a48", "#d9aa45"
    W, H, T = 2.5, 5.0, 1.0
    PIPS = {0: (), 1: ((0, 0),), 2: ((-1, -1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 4: ((-1, -1), (1, 1), (-1, 1), (1, -1)),
            5: ((-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)), 6: ((-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1))}
    def domino(n, a, b):
        """Upright, centred on the origin, face +z."""
        k = [box("block", [0, 0, 0], [W, H, T], BODY, round=.2)]
        k.append(box("groove", [0, 0, T/2], [W-.45, .17, .24], WHITE, mode="sub"))
        for half, v in ((1, a), (-1, b)):
            for i, (px, py) in enumerate(PIPS[v]):
                k.append(sub(el(f"pip{half}{i}", (px*.66, half*1.25+py*.66, T/2+.08), (.52, .52, .42), WHITE)))
        k.append(sub(cyl("pinhole", [0, 0, T/2], .27, .24, WHITE, axis="z")))
        pin = [cyl("pin", [0, 0, T/2-.08], .25, .2, BRASS, axis="z"), el("head", (0, 0, T/2+.0), (.4, .4, .2), BRASS)]
        return grp(n, k), grp(n+"_pin", pin)
    MT = .4
    body, pins = [], []
    def place(n, a, b, at, rotate):
        d, p = domino(n, a, b)
        body.append(grp(n, [d], at=R(at), rotate=rotate)); pins.append(grp(n+"_p", [p], at=R(at), rotate=rotate))
    for i, ((a, b), x, z, yaw) in enumerate((((6, 4), -5.6, -1.0, 24), ((5, 3), -2.0, -2.0, 18), ((2, 6), 1.7, -2.4, 14), ((1, 3), 5.5, -2.2, 8))):
        place(f"stand{i}", a, b, (x, MT+H/2-.03, z), [0, yaw, 0])
    place("flat", 5, 2, (.8, MT+T/2-.02, 2.6), euler(rot([0, 68, 0]) @ rot([-90, 0, 0])))
    mat = [box("mat", [0, MT/2, 0], [19, MT, 12], FELT, round=.3),
           grp("stitch", [box("o", [0, MT, 0], [17.8, .16, 10.8], "#5fae7b"), box("i", [0, MT, 0], [17.4, 1, 10.4], "#5fae7b", mode="sub")], mode="sub")]
    return "Dominoes: four bevelled black blocks standing in a curved row and one lying on a stitched green mat, sunk white pips, a white middle groove and a brass pin in each.", \
        tags("dominoes", {"Plastic": "plastic", "Felt": "felt", "Brass": "brass"}), [lay("Plastic", body, .25), lay("Felt", mat, .95), lay("Brass", pins, .3, .9)]


# ================================================================ saltshaker
@piece
def saltshaker():
    GLASS, FULL, SALT, STEEL, DARK = "#a9cbd8", "#f8fafa", "#fbfaf4", "#c3c9cf", "#2b2f34"
    def octa(n, a, y0, y1, c, **k):
        """Square with cut corners, a wide between flats."""
        return grp(n, [box("sq", [0, (y0+y1)/2, 0], [a, y1-y0, a], c, round=.06), box("turned", [0, (y0+y1)/2, 0], [a*1.19, y1-y0+.4, a*1.19], c, rotate=[0, 45, 0], mode="intersect")], **k)
    def form(d, y0, c, top=8.0):
        prof = [(0, y0), (3.7-d, y0+.01), (3.9-d, y0+.6), (3.9-d, 5.9), (3.45-d, 6.7), (2.55-d, 7.35), (2.05-d, 7.75), (2.0-d, top)]
        return grp("form", [lathe_y("round", prof, c), grp("facets", [octa("o", 5.7-2*d, y0, top+.5, c)], mode="intersect")])
    def lathe_low(n, c): return lathe_y(n, [(0, 0), (2.6, .01), (2.95, .28), (3.9, .6), (3.9, 11)], c)
    outer = [grp("body", [form(0, 0, GLASS), grp("foot_bevel", [lathe_low("l", GLASS)], mode="intersect")]),
             cyl("neck", [0, 8.5, 0], 1.98, 1.4, GLASS)]
    for y in (7.98, 8.42): outer.append(cyl(f"thread{y}", [0, y, 0], 2.17, .2, GLASS, round=.5, blend=.08))
    outer.append(cyl("collar", [0, 7.66, 0], 2.25, .22, GLASS, round=.4))
    cavity = [grp("cavity", [form(.42, 1.35, GLASS)], mode="sub"), cyl("mouth", [0, 8.6, 0], 1.58, 2.4, GLASS, mode="sub")]
    nr = unit(V(-math.sin(math.radians(12)), math.cos(math.radians(12)), .08))
    lvl = V(0, 5.6, 0)
    low = grp("filled", [grp("s", outer+cavity), halfspace("below", lvl, nr, FULL, 30)])
    high = grp("empty", [grp("s", outer+cavity), halfspace("above", lvl-nr*.03, -nr, GLASS, 30)])
    def paint(x, c):
        x = dict(x); x["color"] = c
        if "children" in x: x["children"] = [paint(k, c) for k in x["children"]]; x.pop("color")
        return x
    low = paint(low, FULL)
    low = grp("filled2", [low, halfspace("over_foot", (0, 1.3, 0), (0, -1, 0), FULL, 30)])
    foot = grp("foot", [grp("s", outer+cavity), halfspace("under", (0, 1.33, 0), (0, 1, 0), GLASS, 30)])
    salt = [grp("fill", [form(.4, 1.33, SALT), halfspace("level", lvl, nr, SALT, 30)]), el("heap", (.7, 5.55, .2), (2.6, 1.0, 2.6), SALT, blend=.4)]
    cap = [cyl("skirt", [0, 9.15, 0], 2.55, 1.15, STEEL, round=.12),
           cyl("bead", [0, 8.66, 0], 2.66, .2, STEEL, round=.5),
           lathe_y("dome", [(0, 9.6), (2.45, 9.65), (2.36, 10.0), (1.95, 10.32), (1.2, 10.55), (0, 10.66)], STEEL),
           grp("knurl", [cyl("o", [0, 9.02, 0], 2.7, .09, "#8a9299"), cyl("i", [0, 9.02, 0], 2.47, 1, "#8a9299", mode="sub")], mode="sub"),
           grp("knurl2", [cyl("o", [0, 9.32, 0], 2.7, .09, "#8a9299"), cyl("i", [0, 9.32, 0], 2.47, 1, "#8a9299", mode="sub")], mode="sub"),
           cyl("inside", [0, 8.7, 0], 2.23, 1.9, "#8a9299", mode="sub")]
    holes = [(0, 0)]+[(1.25*math.sin(math.radians(60*i)), 1.25*math.cos(math.radians(60*i))) for i in range(6)]
    for i, (x, z) in enumerate(holes):
        cap.append(sub(cyl(f"hole{i}", [x, 10.45, z], .25, 1.4, DARK)))
    return "Salt shaker: faceted glass with a thick foot, salt inside with a slanting top, a threaded neck and a domed steel screw cap with seven holes.", \
        tags("saltshaker", {"Clear_glass": "clear_glass", "Food": "food", "Steel": "steel"}, parts={"cap": {"layers": ["Steel"], "joint": "loose"}}, hollow=("Steel",)), \
        [lay("Clear_glass", [foot, low, high], .08), lay("Food", salt, .9), lay("Steel", cap, .25, .9)]


# ================================================================ eraser
@piece
def eraser():
    PINK, BLUE, PAPER, BAND = "#f0869c", "#4a86cc", "#f3efe2", "#3d9b7a"
    Lx, H, W = 7.4, 1.8, 3.0
    a = math.radians(30)
    def body(c):
        k = [box("bar", [0, H/2, 0], [Lx+H, H, W], c, round=.16)]
        for s in (-1, 1):
            nr = V(s*math.cos(a), -s*math.sin(a), 0)     # both ends lean the same way
            k.append(halfspace(f"end{int(s>0)}", (s*(Lx/2-.2), H/2, 0), nr, c, 30))
        # the used corner, rubbed round
        nr1 = unit(V(.75, .55, .42))
        return k, nr1
    def solid(c):
        k, _ = body(c)
        return grp("all", k)
    def half(n, c, sign, J=1.45):
        g = [solid(c), halfspace("joint", (J, 0, 0), (sign, 0, 0), c, 30)]
        if sign < 0:      # the used corner of the blue end, rubbed round
            m = unit(V(.62, .55, .56))
            g.append({**halfspace("worn", V(4.0, 1.8, 1.5)-m*.85, m, c, 30), "blend": .5})
        return grp(n, g)
    rubber = [half("pink", PINK, 1), half("blue", BLUE, -1)]
    def shell(n, x0, x1, t, c, t_in=-.02):
        return grp(n, [box("o", [(x0+x1)/2, H/2, 0], [x1-x0, H+2*t, W+2*t], c, round=.12),
                       box("i", [(x0+x1)/2, H/2, 0], [x1-x0+.4, H+2*t_in, W+2*t_in], c, mode="sub", round=.14)])
    paper = [shell("sleeve", -2.0, .55, .15, PAPER),
             shell("band_a", -1.65, -1.25, .18, BAND, .1), shell("band_b", -1.07, -.91, .18, BAND, .1), shell("band_c", .0, .2, .18, BAND, .1),
             box("flap", [-.72, H+.15, .55], [2.45, .06, 1.0], "#e5e0cf", round=.3)]
    turn = lambda k: [grp("yaw", k, at=[0, 0, 0])]
    return "Eraser: a slant-ended rubber block, pink with a blue end meeting in a clean joint, one blue corner rubbed round, in a thick paper sleeve with plain bands.", \
        tags("eraser", {"Rubber": "rubber", "Paper": "paper"}), [lay("Rubber", rubber, .85), lay("Paper", paper, .8)]


# ================================================================ postage stamp
@piece
def postage_stamp():
    WHITE, SKY, CLOUD, H1, H2, H3, RED, RED2, BASKET, ROPE = "#f6f2e6", "#8fcbe8", "#f4f8fa", "#8fc25a", "#63a443", "#3f8a3a", "#dc3428", "#f2a23a", "#8a5a2c", "#5a4030"
    W, H = 3.3, 4.0
    T = .09
    r, p = .115, .33
    s = [box("sheet", [0, T/2, 0], [W, T, H], WHITE)]
    nx, nz = int(round(W/p)), int(round(H/p))
    px, pz = W/nx, H/nz
    for i in range(nx+1):
        for z in (-H/2, H/2): s.append(sub(cyl(f"bx{i}{z}", [-W/2+i*px, T/2, z], r, .6, WHITE)))
    for i in range(1, nz):
        for x in (-W/2, W/2): s.append(sub(cyl(f"bz{i}{x}", [x, T/2, -H/2+i*pz], r, .6, WHITE)))
    pw, ph = 2.62, 3.28
    def plate(n, y, c, kids):
        """A relief up to height y, clipped to the picture panel."""
        return grp(n, kids+[box("clip", [0, .2, 0], [pw, 1, ph], c, mode="intersect")])
    def disc(n, x, z, rx, rz, y, c): return S("cylinder", n, [x, (y+T*.6)/2, z], [2*rx, y-T*.6, 2*rz], c)
    s.append(box("sky", [0, T+.008, 0], [pw, .036, ph], SKY))
    s.append(plate("cloud", 0, CLOUD, [disc("c1", -.75, -.98, .36, .17, T+.044, CLOUD), disc("c2", -.52, -1.1, .24, .19, T+.044, CLOUD), disc("c3", -.98, -.92, .2, .13, T+.044, CLOUD)]))
    s.append(plate("cloud_r", 0, CLOUD, [disc("c4", .95, -.35, .34, .14, T+.044, CLOUD), disc("c5", .82, -.45, .2, .15, T+.044, CLOUD)]))
    s.append(plate("hill_far", 0, H1, [disc("h", -.65, 1.95, 1.75, 1.35, T+.052, H1), disc("h2", 1.1, 1.9, 1.3, 1.05, T+.052, H1)]))
    s.append(plate("hill_mid", 0, H2, [disc("h", .75, 2.3, 1.75, 1.3, T+.066, H2)]))
    s.append(plate("hill_near", 0, H3, [disc("h", -1.0, 2.45, 1.8, 1.15, T+.08, H3)]))
    # balloon: top toward -z
    bx, bz = .12, -.48
    s.append(disc("envelope", bx, bz, .72, .70, T+.085, RED))
    s.append(plate("neck", 0, RED, [disc("n", bx, bz+.56, .34, .36, T+.083, RED)]))
    s.append(grp("gore", [disc("g", bx, bz, .47, .68, T+.102, RED2), disc("g_in", bx, bz, .29, .56, T+.2, RED2) | {"mode": "sub"}]))
    s.append(disc("mid", bx, bz+.02, .13, .66, T+.102, RED2))
    for dx in (-.17, .17): s.append(box(f"rope{dx}", [bx+dx*.9, T+.05, bz+.99], [.05, .07, .34], ROPE, rotate=[0, 0, 0]))
    s.append(box("skirt", [bx, T+.055, bz+.84], [.46, .09, .09], ROPE))
    s.append(box("basket", [bx, T+.06, bz+1.24], [.46, .09, .3], BASKET, round=.2))
    s.append(box("basket_rim", [bx, T+.068, bz+1.1], [.54, .1, .08], "#b07a3e", round=.2))
    # inked frame line
    s.append(grp("frame", [box("o", [0, T+.012, 0], [pw+.14, .044, ph+.14], "#3d5670"), box("i", [0, T, 0], [pw+.04, 1, ph+.04], "#3d5670", mode="sub")]))
    return "Postage stamp at true size: a thin white sheet with perforated edges of half-round bites, a framed picture in low relief of a red balloon with a basket over green hills.", \
        tags("postage_stamp", {"Paper": "paper"}), [lay("Paper", s, .85)]


# ================================================================ lightning bolt
@piece
def lightning_bolt():
    YEL, YEL2, CLOUD, CLOUD2 = "#ffcb1f", "#ffcb1f", "#93a9c6", "#a9bdd6"
    A, B, C, D, E, F_, G = (-.14, 1.66), (.40, 1.66), (.12, 1.12), (.44, 1.12), (-.13, .13), (-.01, .76), (-.38, .76)
    y_lo, y_hi = E[1], 1.66
    zf = lambda y: .028+.11*min(1.0, max(0.0, (y-y_lo)/(y_hi-y_lo)))
    k = .11/(y_hi-y_lo)
    def prism_(n, poly, outer, bev=.065, clip=()):
        P = [V(x, y, 0) for x, y in poly]
        cen = sum(P)/len(P)
        kids = [box("blank", [0, .9, 0], [1.6, 1.9, .28], YEL)]
        for i, (a, b) in enumerate(zip(P, P[1:]+P[:1])):
            d = unit(b-a); nr = V(d[1], -d[0], 0)
            if nr@(a-cen) < 0: nr = -nr
            is_out = i in outer
            kids.append(halfspace(f"edge{i}", a+nr*(0 if is_out else .006), nr, YEL, 5))
            if is_out:
                for s in (-1, 1):
                    p1 = a-nr*bev+V(0, 0, s*(.028+k*(a[1]-y_lo))); p2 = b-nr*bev+V(0, 0, s*(.028+k*(b[1]-y_lo)))
                    p3 = a+V(0, 0, s*(.028+k*(a[1]-y_lo)-bev*.8))
                    m = unit(np.cross(p2-p1, p3-p1))
                    if m@(a-cen) < 0: m = -m
                    kids.append(halfspace(f"bev{i}_{int(s>0)}", p1, m, YEL, 5))
        for j, (q, m) in enumerate(clip): kids.append(halfspace(f"clip{j}", q, m, YEL, 5))
        return grp(n, kids)
    bolt = [prism_("upper", [A, B, C, G], (0, 1, 3)), prism_("middle", [G, F_, D, C], (0, 2)), prism_("tip", [F_, E, D], (0, 1), clip=[((0, 1.12, 0), (0, 1, 0))])]
    whole = [grp("zig", bolt)]
    for s in (-1, 1):
        nr = unit(V(0, -k, s))
        whole.append(halfspace(f"taper{int(s>0)}", (0, y_lo, s*.028), nr, YEL, 8))
    lobes = [((0, .24, .0), (.56, .40, .46)), ((-.31, .20, .03), (.44, .33, .40)), ((.30, .21, -.02), (.46, .36, .42)), ((-.13, .31, -.12), (.36, .30, .30)),
             ((.14, .26, .17), (.34, .27, .28)), ((-.50, .14, -.03), (.27, .21, .27)), ((.52, .14, .04), (.30, .22, .26)), ((-.22, .18, .16), (.32, .25, .26)), ((.18, .33, -.13), (.30, .26, .27))]
    cl = [el(f"lobe{i}", p, d, CLOUD if i % 3 else CLOUD2, blend=.035 if i else 0) for i, (p, d) in enumerate(lobes)]
    cl.append(sub(box("flat", [0, -.3, 0], [3, .72, 2], CLOUD), blend=.07))
    cl = [grp("lift", cl, at=[0, 0, 0])]
    return "Lightning bolt: a bold zigzag solid with bevelled edges, thinning to a point, its tip sunk in a small cloud of unlike soft lobes.", \
        tags("lightning_bolt", {"Ceramic": "ceramic", "Ceramic_cloud": "ceramic"}), [L("Ceramic", whole, .25), L("Ceramic_cloud", cl, .7)]


from redo23 import sepal, surf


# ================================================================ tomato
@piece
def tomato():
    RED, SCAR = "#e22f17", "#b7301c"
    prof = [(0, .1), (1.3, .18), (2.4, .55), (3.3, 1.3), (3.85, 2.2), (4.03, 3.1), (3.85, 4.0), (3.3, 4.85), (2.4, 5.55), (1.2, 5.95), (0, 6.02)]
    body = [lathe_y("body", prof, RED)]
    rng = random.Random(3)
    azs = []
    for i in range(6):
        a = math.radians(60*i+14+rng.uniform(-9, 9)); azs.append(a)
        big = rng.uniform(.95, 1.05)
        body.append(el(f"rib{i}", (1.62*math.sin(a), 3.95+rng.uniform(-.12, .12), 1.62*math.cos(a)), (4.35*big, 4.2*big, 4.35*big), RED, blend=.5))
    F = Field(body)
    for i, a in enumerate(azs):
        b = azs[(i+1) % 6]+(2*math.pi if i == 5 else 0); m = math.degrees((a+b)/2)
        pts = [(*surf(F, (0, 3.2, 0), m, e, .12)[0], r) for e, r in ((74, .13), (55, .2), (36, .17), (18, .08), (6, .02))]
        body.append(sub(tube(f"furrow{i}", pts, RED), blend=.5))
    body += [sub(el("dimple", (0, 6.5, 0), (2.1, 1.8, 2.1), RED), blend=.6), sub(el("foot_scar", (0, -.12, 0), (.8, .55, .8), SCAR), blend=.15)]
    G, G2 = "#4a922e", "#37751f"
    F = Field(body)
    top = F.hit(V(0, 14, 0), V(0, -1, 0))[0][1]
    cap = [el("hub", (0, top+.08, 0), (1.35, .55, 1.35), G2)]
    for i in range(6):
        az = 60*i+40+rng.uniform(-14, 14)
        cap.append(sepal(f"sepal{i}", F, az, rng.uniform(2.6, 3.5), .33, G if i % 2 else G2, rng.uniform(.5, 1.5), wave=rng.uniform(-.35, .35)))
    cap.append(tube("stalk", [(0, top, 0, .34), (.02, top+.7, 0, .23), (.2, top+1.3, .03, .22), (.45, top+1.6, .06, .28)], "#5d8a2c", .15))
    return "Tomato: a soft flattened round with no straight wall, six broad ribs that show most at the top, a sunken dimple with a star of thin curling sepals and a bent knuckled stalk.", \
        tags("tomato", {"Fruit": "fruit", "Leaf": "leaf"}), [lay("Fruit", body, .18), lay("Leaf", cap, .6)]


# ================================================================ onion
@piece
def onion():
    SKIN, LINE, LINE2, PALE, NECK, ROOTS = "#cd7f30", "#e6a755", "#a75f20", "#edc27e", "#c99a5c", "#d9c29a"
    prof = [(0, .55), (1.5, .62), (3.0, 1.15), (4.15, 2.2), (4.62, 3.55), (4.42, 4.95), (3.65, 6.25), (2.5, 7.3), (1.45, 8.1), (.88, 8.85), (.66, 9.7), (0, 9.75)]
    body = [lathe_y("body", prof, SKIN), el("belly", (.35, 3.6, .15), (8.7, 6.1, 8.8), SKIN, blend=.8)]
    F = Field(body)
    rng = random.Random(12)
    light, dark = [], []
    N = 30
    for i in range(N):
        az = 360*i/N+rng.uniform(-3, 3)
        y0 = rng.uniform(.8, 2.6); y1 = rng.uniform(6.8, 9.2)
        pts = []
        for j, t in enumerate(np.linspace(0, 1, 9)):
            y = y0+(y1-y0)*t; a = math.radians(az+rng.uniform(-.6, .6)+6*t*t); d = V(math.sin(a), 0, math.cos(a))
            p, nr = F.hit(V(0, y, 0)+d*10, -d)
            pts.append((*p, .025+.07*math.sin(math.pi*(.08+.84*t))))
        (light if i % 3 else dark).append(tube(f"line{i}", pts, LINE if i % 3 else LINE2))
    fruit = body+[inlay("veins", body, light, LINE, .014, 0), inlay("veins_d", body, dark, LINE2, .016, 0)]
    # the peeled place and the flap of skin that stands off it
    bare = [el("bare_spot", (-2.6, 5.9, 3.3), (2.9, 3.6, 2.9), PALE)]
    fruit.append(inlay("peeled", body, bare, PALE, .03, 0))
    flap_prof = lambda d: [(max(0, r+d) if r else 0, y) for r, y in prof]
    shell = [lathe_y("out", flap_prof(.2), SKIN), sub(lathe_y("in", flap_prof(-.04), PALE))]
    az = -38.0; a = math.radians(az); d = V(math.sin(a), 0, math.cos(a)); side = V(math.cos(a), 0, -math.sin(a))
    base = V(0, 4.9, 0)+d*4.45
    region = grp("tongue", [el("t1", d*4+V(0, 5.9, 0), (2.9, 4.0, 2.9), SKIN), el("t2", d*3.4+V(0, 7.3, 0)+side*.25, (1.3, 2.4, 1.3), SKIN, blend=.4),
                            box("above_hinge", [0, 9.9, 0], [14, 10.2, 14], SKIN, mode="intersect")], mode="intersect")
    flap = grp("flap", shell+[region])
    M = rot([0, az, 0]) @ rot([17, 0, 0]) @ rot([0, -az, 0])
    fruit.append(grp("peel", [grp("back", [flap], at=R(-base))], at=R(base), rotate=euler(M)))
    # dry twisted neck
    for i in range(7):
        ph = 2*math.pi*i/7; ln = rng.uniform(1.4, 2.7); pts = []
        for j, t in enumerate(np.linspace(0, 1, 7)):
            ang = ph+2.6*t; rr = .5*(1-.6*t)+(.5*max(0, t-.6)*rng.uniform(.6, 1.6))
            pts.append((rr*math.cos(ang)+.3*t*t, 9.1+ln*t, rr*math.sin(ang), .3-.24*t))
        fruit.append(tube(f"neck{i}", pts, NECK if i % 2 else LINE2, .08))
    roots = [el("plate", (0, .62, 0), (2.2, .55, 2.2), NECK)]
    for i in range(19):
        a = 2*math.pi*i/19+rng.uniform(-.2, .2); r1 = rng.uniform(1.2, 2.9); bend = rng.uniform(-.7, .7); r0 = rng.uniform(.2, .9)
        p = lambda rr, da, y, th: (rr*math.cos(a+da), y, rr*math.sin(a+da), th)
        roots.append(tube(f"root{i}", [p(r0, 0, .65, .13), p(r0+(r1-r0)*.4, bend*.2, .2, .1), p(r1*.85, bend*.5, .09, .08), p(r1, bend*.3, rng.uniform(.08, .55), .055)], ROOTS))
    return "Onion: a flattened golden bulb drawn up into a dry twisted neck, fine lines from foot to neck, one layer of skin standing off a pale place, and a tuft of curled roots.", \
        tags("onion", {"Vegetable": "vegetable", "Vegetable_roots": "vegetable"}), [lay("Vegetable", fruit, .35), lay("Vegetable_roots", roots, .9)]


# ================================================================ pickle and cucumber
def gourd(n, ctrl, c, rng, ribs=0, rib_r=.22, rib_c=None, warts=0, wart=(.2, .5), wart_c=(), m=40):
    """A bent body from control points (x, y, z, r); returns shapes and a function (t, angle, lift) -> point."""
    q = curve([p[:3] for p in ctrl], m); rr = curve([(p[3], 0, 0) for p in ctrl], m)[:, 0]
    def at(t, th, lift=0.0):
        x = t*(len(q)-1); i = int(min(len(q)-2, x)); f = x-i
        p = q[i]*(1-f)+q[i+1]*f; r = rr[i]*(1-f)+rr[i+1]*f; tg = unit(q[min(len(q)-1, i+2)]-q[max(0, i-1)])
        s = unit(np.cross(tg, V(0, 1, 0))); u = np.cross(s, tg)
        d = s*math.cos(th)+u*math.sin(th)
        return p+d*(r+lift), d, r
    out = [tube(n, ctrl, c)]
    for i in range(ribs):
        th = 2*math.pi*i/ribs+rng.uniform(-.15, .15)+.3
        pts = [(*at(t, th+rng.uniform(-.06, .06), -rib_r*.55)[0], rib_r*k) for t, k in ((.07, .35), (.2, .85), (.35, 1), (.5, 1), (.65, 1), (.8, .85), (.93, .35))]
        out.append(tube(f"{n}_rib{i}", pts, rib_c or c, .3))
    placed = []
    tries = 0
    while len(placed) < warts and tries < 4000:
        tries += 1
        t = rng.uniform(.08, .93); th = rng.uniform(-.7, math.pi+.7); d_ = rng.uniform(*wart)
        p, nr, r = at(t, th, -d_*.17)
        if any(np.linalg.norm(p-o) < (d_+e)*.85 for o, e in placed): continue
        placed.append((p, d_))
        out.append(el(f"{n}_wart{len(placed)}", p, (d_, d_*rng.uniform(.75, 1.0), d_*rng.uniform(.8, 1.1)), wart_c[len(placed) % len(wart_c)], blend=d_*.3))
    return out, at

@piece
def pickle():
    A, B, A2, B2, SCAR = "#7d8a20", "#6e7a1b", "#929c2e", "#838f26", "#a98c3c"
    rng = random.Random(21)
    one, at1 = gourd("one", [(-5.6, 1.6, -1.3, .45), (-4.8, 1.65, -1.55, 1.18), (-2.4, 1.7, -2.2, 1.6), (.4, 1.68, -2.35, 1.55), (3.0, 1.65, -1.85, 1.62), (4.8, 1.6, -1.0, 1.15), (5.5, 1.55, -.55, .4)], A, rng, ribs=8, rib_r=.34, warts=62, wart=(.22, .68), wart_c=(A2, A, A2))
    two, at2 = gourd("two", [(-3.9, 1.35, 2.75, .42), (-3.1, 1.38, 2.3, 1.05), (-1.3, 1.45, 1.5, 1.38), (.8, 1.45, 1.4, 1.28), (2.8, 1.4, 1.95, 1.33), (4.3, 1.38, 2.85, .95), (4.9, 1.35, 3.4, .38)], B, rng, ribs=7, rib_r=.3, warts=48, wart=(.2, .6), wart_c=(B2, B, B2))
    ends = []
    for k, (f, t) in enumerate(((at1, 1.0), (at2, 0.0))):
        p = f(t, 0)[0]*0+(f(t, 0, 0)[0]+f(t, math.pi, 0)[0])/2
        d = V(1, 0, .75) if k == 0 else V(-1, 0, .6)
        d = unit(d)
        ends.append(tube(f"stem{k}", [(*(p+d*.1), .34), (*(p+d*.65), .22), (*(p+d*.85+V(0, .1, 0)), .26)], SCAR, .15))
    return "Pickles: two unlike bent pickles side by side with soft lengthwise ribs, warts of many sizes and short dry stem ends.", \
        tags("pickle", {"Vegetable": "vegetable"}), [lay("Vegetable", one+two+ends, .25)]

@piece
def cucumber():
    G, G2, PALE, PALE2, FLESH, CORE, SEED, SCAR = "#24641f", "#2d7426", "#8fbb55", "#e3efb4", "#d2e79a", "#b9da7e", "#f4f0cc", "#b0a052"
    rng = random.Random(7)
    ctrl = [(-11.6, 2.4, .7, .6), (-10.6, 2.45, .4, 1.75), (-8.0, 2.55, -.2, 2.35), (-3.0, 2.55, -.95, 2.45), (2.5, 2.55, -1.0, 2.38), (7.2, 2.45, -.35, 2.2), (10.3, 2.35, .55, 1.6), (11.3, 2.3, .95, .55)]
    main, at = gourd("body", ctrl, G, rng, ribs=7, rib_r=.42, rib_c=G, warts=75, wart=(.16, .4), wart_c=(G2, G, PALE), m=60)
    spots = []
    for i in range(22):      # pale stripes that run out from the blossom end
        th = 2*math.pi*i/22+rng.uniform(-.08, .08); t1 = rng.uniform(.14, .42)
        pts = [(*at(1-s*(1-.0)*1.0 if False else .985-(.985-(1-t1))*s, th+rng.uniform(-.04, .04), .0)[0], r) for s, r in ((0, .2), (.25, .19), (.55, .14), (.8, .08), (1, .02))]
        spots.append(tube(f"stripe{i}", pts, PALE))
    body = main+[inlay("stripes", [main[0]]+[x for x in main if "_rib" in x["name"]], spots, PALE, .02, 0)]
    p = at(0, 0)[0]*.5+at(0, math.pi)[0]*.5
    d = unit(V(-1, .12, .35))
    body.append(tube("stem", [(*(p-d*.1), .5), (*(p+d*.8), .34), (*(p+d*1.5+V(0, .25, 0)), .4)], "#6f9c33", .25))
    e = at(1, 0)[0]*.5+at(1, math.pi)[0]*.5
    body.append(el("tip_scar", e+unit(V(1, 0, .4))*.42, (.5, .5, .5), SCAR, blend=.1))
    # the slice, leaning back against the flank
    Rs, th = 2.5, .8
    k = [cyl("rind", [0, 0, 0], Rs, th, G, axis="z", round=.15),
         cyl("white", [0, 0, th/2], Rs-.22, .1, PALE2, axis="z"), cyl("flesh", [0, 0, th/2+.02], Rs-.55, .1, FLESH, axis="z")]
    k.append(cyl("heart", [0, 0, th/2+.05], .42, .1, CORE, axis="z"))
    for i in range(3):
        a = math.radians(90+120*i)
        u = V(math.cos(a), math.sin(a), 0); w = V(-math.sin(a), math.cos(a), 0)
        k.append(tube(f"locule{i}", [(*(u*.2+V(0, 0, th/2+.02)), .14), (*(u*1.15+V(0, 0, th/2+.02)), .5)], CORE, .1))
        for j, (r, o) in enumerate(((.85, -.34), (.85, .34), (1.25, -.42), (1.25, .42), (1.55, 0))):
            q = u*r+w*o+V(0, 0, th/2+.45)
            k.append(el(f"seed{i}_{j}", (q[0], q[1], th/2+.11), (.22, .4, .14), SEED, rotate=[0, 0, math.degrees(a)-90+o*50]))
    for i in range(18):
        a = 2*math.pi*i/18
        k.append(el(f"skinbump{i}", (Rs*math.cos(a)*.99, Rs*math.sin(a)*.99, rng.uniform(-.2, .2)), (.3, .3, .34), G2, blend=.1))
    t = math.radians(28)
    zq = (at(.56, math.pi/2)[0][2]+at(.56, -math.pi/2)[0][2])/2
    z0 = zq+(2.55*math.sin(t)+2.55+th/2)/math.cos(t)-.12
    centre = V(1.6, Rs*math.cos(t)+.1, z0-Rs*math.sin(t))
    body.append(grp("slice", k, at=R(centre), rotate=[-28, 0, 0]))
    return "Cucumber: long and slightly bent, soft ribs and small bumps, pale stripes running out from the blossom end, a short stem, and a cut slice with its seeds leaning on it.", \
        tags("cucumber", {"Vegetable": "vegetable"}), [lay("Vegetable", body, .3)]


# ================================================================ waffle
@piece
def waffle():
    TOP, GOLD, EDGE, SYRUP, BUTTER, MELT = "#c37f24", "#efbc52", "#b06a1a", "#8e3d08", "#ffdc62", "#ffc93c"
    W, H = 14.8, 2.7
    pitch = 3.45; n = 4
    rng = random.Random(14)
    def frustum(nm, half_top, half_bot, y_top, y_bot, c, **k):
        """Square pocket with sloped walls; its mouth at y_top, floor at y_bot."""
        h = y_top-y_bot
        kids = [box("blank", [0, y_bot+h/2+.2, 0], [2*half_top+.3, h+.4, 2*half_top+.3], c, round=.0)]
        for i, (ax, s) in enumerate((("x", 1), ("x", -1), ("z", 1), ("z", -1))):
            nr = V(s*h, -(half_top-half_bot), 0) if ax == "x" else V(0, -(half_top-half_bot), s*h)
            q = V(s*half_top, y_top, 0) if ax == "x" else V(0, y_top, s*half_top)
            kids.append(halfspace(f"w{i}", q, nr, c, 12))
        return grp(nm, kids, **k)
    base = [box("slab", [0, H/2, 0], [W, H, W], TOP, round=.3)]
    bread = list(base)
    # uneven golden edge: swells along the four sides
    for side in range(4):
        u = -W/2+.9
        i = 0
        while u < W/2-.7:
            ln = rng.uniform(1.7, 3.2); out = W/2-.45+rng.uniform(-.08, .2)
            pos = [(u, out), (out, u), (u, -out), (-out, u)][side]
            sz = (ln, rng.uniform(1.6, 2.2), 1.15) if side % 2 == 0 else (1.15, rng.uniform(1.6, 2.2), ln)
            bread.append(el(f"swell{side}_{i}", (pos[0], H/2+rng.uniform(-.12, .12), pos[1]), sz, EDGE if i % 2 else "#cb8a2c", blend=.3))
            u += ln*.62; i += 1
    xs = [pitch*(i-(n-1)/2) for i in range(n)]
    for i, x in enumerate(xs):
        for j, z in enumerate(xs):
            bread.append(grp(f"pocket{i}_{j}", [frustum("cut", 1.42, .82, H, H-1.55, GOLD)], at=[x, 0, z], mode="sub", blend=.1))
    under = [sub(box(f"under{i}{j}", [x, 0, z], [2.3, 1.1, 2.3], GOLD, round=.45), blend=.15) for i, x in enumerate(xs) for j, z in enumerate(xs)]
    bread += under
    syrup = []
    cells = {(1, 1): .62, (2, 1): .5, (1, 2): .55, (2, 2): .7, (3, 1): .45, (0, 2): .38, (2, 3): .55, (3, 3): .3, (1, 0): .42}
    for (i, j), lv in cells.items():
        y0 = H-1.55; d = lv*1.55
        half = .82+(1.42-.82)*lv
        syrup.append(grp(f"pool{i}_{j}", [frustum("fill", half+.06, .86, y0+d, y0-.05, SYRUP), box("cap", [0, y0+d/2-.03, 0], [4, d+.05, 4], SYRUP, mode="intersect")], at=[xs[i], 0, xs[j]]))
    # runs over the ridges between full pockets
    run = lambda nm, pts: tube(nm, pts, SYRUP, .35)
    syrup += [run("run_a", [(-1.7, 2.45, -1.7, .7), (0, 2.66, -1.3, .42), (1.7, 2.45, -1.7, .65)]),
              run("run_b", [(1.7, 2.4, 1.5, .65), (1.45, 2.68, 0, .45), (1.7, 2.45, -1.6, .55)]),
              el("lake", (0, 2.68, 0), (4.2, .42, 3.8), SYRUP, blend=.4),
              run("run_c", [(1.6, 2.6, 1.8, .5), (3.2, 2.72, 3.4, .3), (4.9, 2.7, 5.1, .28)])]
    butter = [grp("pat", [box("block", [0, 0, 0], [3.5, 1.35, 3.3], BUTTER, round=.3),
                          el("slump", (.5, -.45, .4), (4.0, .8, 3.6), BUTTER, blend=.45),
                          box("cut_top", [0, .74, 0], [3.0, .12, 2.8], "#ffe684", round=.4, blend=.1)], at=[-.15, 3.42, -.1], rotate=[3, 24, -2]),
              el("melt", (.1, 2.82, .3), (5.0, .36, 4.4), MELT, blend=.3),
              tube("drip", [(1.3, 2.84, 1.4, .34), (2.5, 2.86, 2.2, .24), (3.3, 2.84, 3.4, .3)], MELT, .3)]
    turn = lambda k: [grp("turn", k, rotate=[0, 8, 0])]
    return "Waffle: a square waffle with deep sloped pockets and an uneven browned edge, syrup lying in some pockets and running over a ridge, and a softening pat of butter.", \
        tags("waffle", {"Bread": "bread", "Sugar_syrup": "sugar", "Butter": "butter"}), \
        [lay("Bread", turn(bread), .65), lay("Sugar_syrup", turn(syrup), .08), lay("Butter", turn(butter), .35)]


def write(n):
    about, t, layers = OUT[n]()
    d = ROOT/DIRS[n]/"candidates"
    c = CAND[n]
    (d/f"{c}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
    n_ = json.dumps(layers).count('"brush"')+json.dumps(layers).count('"points": [[')
    print(n, c, n_)

if __name__ == "__main__":
    for n in sys.argv[1:]: write(n)
