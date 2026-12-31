"""Grow sheet 29, rows 5 and 6 (aircraft and aircraft parts), and the repaired swarm of bees."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from gr_27d import stage, E, euler, R, leg
import numpy as np
OUT.clear()

DK, TYRE, STEEL, YEL, GLASS, BLADE = "#3a3d42", "#2e2f31", "#a9afb5", "#f2bd2c", "#3f5a70", "#5d636b"


# ------------------------------------------------------------------ shared helpers
def body(n, pts, c, blend=0):
    """Fuselage: round sections along a smooth line; pts (z, y, radius) from nose to tail."""
    return spl(n, [(0, y, z, r) for z, y, r in pts], c, blend=blend)
def fat(shapes, d, c):
    """The same splines and balls grown by d in another colour (paint, windows)."""
    out = []
    for s in shapes:
        s = dict(s, color=c)
        if "points" in s: s["points"] = [[p[0], p[1], p[2], p[3]+d] for p in s["points"]]
        else: s["size"] = [q+2*d for q in s["size"]]
        out.append(s)
    return out
def zone(n, shapes, d, c, *clip, **k):
    """The part of the grown skin inside the clip boxes (x0, x1, y0, y1, z0, z1)."""
    boxes = [bx(f"c{i}", *q, c) for i, q in enumerate(clip)]
    return grp(n, [*fat(shapes, d, c), grp("clip", boxes, mode="intersect")], **k)
def side(n, pts, t, c, x=0, soft=None, **k):
    """Plate seen from the side: convex corners (z, y) counter-clockwise, thickness t, standing at x."""
    return grp(n, [poly("p", pts, -t/2, t/2, c, soft=t*.4 if soft is None else soft, rotate=[0, -90, 0])], at=[x, 0, 0], **k)
def plan(n, pts, y, t, c, soft=None, **k):
    """Flat plate seen from above: convex corners (x, z) counter-clockwise (x right, z up the page), thickness t at height y."""
    return grp(n, [poly("p", pts, -t/2, t/2, c, soft=t*.4 if soft is None else soft, rotate=[90, 0, 0])], at=[0, y, 0], **k)
def wing(n, y, t, c, le, root, tip, half, sweep=0, x0=0, dih=0, round_tip=0, **k):
    """Both halves: root leading edge at z=le, chords root and tip, the tip swept back by sweep."""
    w = half-x0; q = round_tip
    pts = [(0, le-root), (w, le-sweep-tip), (w, le-sweep), (0, le)]
    if q: pts = [(0, le-root), (w-q, le-sweep-tip), (w-q*.3, le-sweep-tip+tip*.1), (w, le-sweep-tip+tip*.3), (w, le-sweep-tip*.3), (w-q*.3, le-sweep-tip*.1), (w-q, le-sweep), (0, le)]
    g = grp(n, [plan("half", pts, 0, t, c)], at=[x0, y, 0], rotate=[0, 0, dih])
    return grp(n+"2", [g], mirror="x", **k)
def band(n, y, t, c, le, root, tip, half, a, b, sweep=0, dih=0, x0=0, grow=.02):
    """A stripe across both wing halves from x=a to x=b, lying on the wing made by wing() with the same numbers."""
    w = half-x0
    g = grp(n, [plan("half", [(0, le-root), (w, le-sweep-tip), (w, le-sweep), (0, le)], 0, t+2*grow, c, soft=t*.4),
                bx("cut", a-x0, b-x0, -t*2, t*2, le-root-sweep-1, le+1, c, mode="intersect")], at=[x0, y, 0], rotate=[0, 0, dih])
    return grp(n+"2", [g], mirror="x")
def rotor(n, at, R_, chord, t, num, a0=0, tips=True, c=BLADE, droop=0):
    """Rotor lying flat: hub and num blades."""
    out = [cyl("hub", [0, 0, 0], chord*.75, t*2.2, DK, round=.3), cyl("cap", [0, t*1.5, 0], chord*.4, t*1.6, STEEL, round=.5)]
    for i in range(num):
        kids = [bx("arm", 0, R_*.14, -t*.5, t*.5, -chord*.22, chord*.22, DK, round=.3), bx("blade", R_*.12, R_, -t*.45, t*.45, -chord/2, chord/2, c, round=.3)]
        if tips: kids.append(bx("tip", R_*.91, R_*1.004, -t*.55, t*.55, -chord*.52, chord*.52, YEL, round=.3))
        out.append(grp(f"b{i}", kids, rotate=[0, a0+360*i/num, droop]))
    return grp(n, out, at=P(*at))
def prop(n, at, R_, chord, t, num, c, a0=90, hub=None):
    """Propeller facing +z."""
    h = hub or chord*.8
    out = [lathe("spinner", [0, 0, 0], [[h*.75, -h*.3], [h*.55, h*.5], [h*.12, h*1.05]], DK, axis="z")]
    for i in range(num):
        out.append(grp(f"b{i}", [box("blade", [R_/2, 0, 0], [R_, chord, t], c, round=.7)], rotate=[0, 0, a0+360*i/num]))
    return grp(n, out, at=P(*at))
def wheels(spots, mat_layers, parts):
    """spots: (x, y, z, radius, width). Adds a tyre and a hub layer and a spin part per wheel."""
    for i, (x, y, z, r, w) in enumerate(spots, 1):
        mat_layers.append(layer(f"Rubber_wheel_{i}", "rubber", [cyl("tyre", [x, y, z], r, w, TYRE, axis="x", round=.7)]))
        mat_layers.append(layer(f"Steel_wheel_{i}", "steel", [cyl("hub", [x, y, z], r*.45, w*1.12, STEEL, axis="x", round=.3)]))
        parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", [x, y, z], [1, 0, 0])


# ------------------------------------------------------------------ fixed wings
@piece("glider")
def glider():
    # sailplane: 18 m span, 7.2 m long, T tail
    W, W2 = "#eef0f2", "#d9dde2"
    hull = [body("pod", [(3.5, .66, .1), (2.9, .68, .31), (1.8, .76, .43), (.6, .8, .36), (-.6, .8, .2)], W),
            body("boom", [(-.3, .8, .23), (-2.0, .82, .13), (-3.45, .88, .115)], W, blend=.15)]
    fin = side("fin", [(-3.75, .8), (-3.0, .8), (-3.35, 2.3), (-3.85, 2.3)], .19, W)
    tail = wing("tailplane", 2.3, .14, W, -3.2, .62, .34, 1.5, sweep=.14)
    wings = wing("wing", .98, .18, W, 1.05, 1.15, .42, 9.0, sweep=.28, x0=.1, dih=4)
    tips = grp("winglets", [side("w", [(-.2, 1.56), (.34, 1.56), (-.08, 2.12), (-.32, 2.12)], .17, W2, x=8.97)], mirror="x")
    canopy = [zone("canopy", hull[:1], .025, GLASS, (-1, 1, .84, 2, .9, 2.85))]
    gear = [side("fork", [(.85, .24), (1.2, .24), (1.3, .6), (.8, .6)], .2, STEEL), side("skid", [(-3.45, .14), (-3.2, .14), (-3.1, .85), (-3.45, .85)], .16, STEEL)]
    L = [layer("Plastic", "plastic", [*hull, fin, tail, wings, tips], finish="painted", hollow=True), layer("Clear_glass", "clear_glass", canopy),
         layer("Steel", "steel", gear + [ball("tail_wheel", [0, .1, -3.33], [.17, .2, .2], TYRE)])]
    parts = {}
    wheels([(0, .22, 1.02, .22, .2)], L, parts)
    return "Sailplane: slender white pod, long tail boom, T tail, very long thin wings with winglets, one wheel", L, {"parts": parts}


@piece("water_bomber")
def water_bomber():
    # amphibious fire bomber: 28 m span, 19.8 m long, 8.9 m high; boat hull, high wing, two turboprops
    W, RED, YE = "#eeece6", "#c23a2e", "#efb82c"
    hull = [body("top", [(9.3, 3.0, .45), (7.6, 3.3, 1.2), (4, 3.45, 1.35), (-1, 3.45, 1.25), (-5, 3.7, .75), (-9.6, 4.3, .28)], W),
            body("keel", [(9.3, 2.75, .3), (7, 2.15, .9), (3, 1.95, 1.05), (-.5, 2.0, 1.0), (-3.5, 2.9, .55), (-6, 3.6, .2)], W, blend=.35)]
    paint = [zone("belly", hull, .04, RED, (-3, 3, 0, 2.05, -12, 12), blend=0), zone("stripe", hull, .05, YE, (-3, 3, 2.05, 2.55, -12, 12)),
             zone("line", hull, .06, RED, (-3, 3, 2.55, 2.75, -12, 12)), zone("radome", hull, .05, "#34373c", (-3, 3, 2.3, 3.35, 8.75, 12))]
    wz = dict(le=2.6, root=3.6, tip=3.2, half=14.0)
    wings = [wing("wing", 5.0, .48, W, **wz), band("yellow", 5.0, .48, YE, a=8.2, b=10.6, **wz), band("red", 5.0, .48, RED, a=12.4, b=14.2, **wz),
             bx("pylon", -.75, .75, 4.0, 5.0, -.2, 1.9, W, round=.4, blend=.25)]
    tip = grp("tips", [side("plate", [(-1.0, 4.7), (2.5, 4.7), (2.0, 5.75), (-.9, 5.75)], .3, RED, x=14.0),
                       rod("float_strut", [12.6, 5.0, 1.2], [12.6, 2.9, 1.4], .15, YE), rod("float_brace", [12.6, 4.9, -.1], [12.6, 2.9, 1.0], .15, YE),
                       spl("float", [(12.6, 2.6, 2.9, .12), (12.6, 2.5, 1.9, .45), (12.6, 2.55, .6, .4), (12.6, 2.85, -.3, .12)], YE)], mirror="x")
    nac = grp("nacelles", [spl("nac", [(4.6, 5.35, 3.9, .55), (4.6, 5.35, 2.4, .8), (4.6, 5.2, .5, .6), (4.6, 5.05, -1.6, .25)], YE),
                           cyl("lip", [4.6, 5.35, 3.95], .5, .25, DK, axis="z", round=.3)], mirror="x")
    fin = [side("fin", [(-10.0, 4.0), (-6.6, 4.0), (-8.7, 8.9), (-10.2, 8.9)], .42, YE), side("fin_cap", [(-10.23, 8.2), (-8.4, 8.2), (-8.72, 8.93), (-10.23, 8.93)], .48, RED),
           side("dorsal", [(-7.4, 4.1), (-4.6, 4.2), (-7.4, 5.3), (-7.8, 5.3)], .3, YE)]
    tail = [wing("tailplane", 6.3, .3, YE, -8.0, 2.3, 1.7, 5.6), band("tail_red", 6.3, .3, RED, -8.0, 2.3, 1.7, 5.6, 4.0, 6),
            grp("tail_plates", [side("p", [(-10.1, 5.9), (-8.6, 5.9), (-8.9, 7.0), (-10.0, 7.0)], .25, RED, x=2.9)], mirror="x")]
    sponson = grp("sponson", [spl("s", [(1.25, 1.9, 1.3, .3), (1.55, 1.8, .2, .55), (1.35, 1.9, -1.4, .25)], RED),
                              rod("leg", [1.6, 1.9, .2], [2.0, .6, .2], .17, STEEL), rod("axle", [1.95, .6, .2], [2.25, .6, .2], .12, STEEL)], mirror="x")
    nose_leg = [rod("nose_leg", [0, 2.0, 6.4], [0, .45, 6.4], .14, STEEL), rod("nose_axle", [-.25, .45, 6.4], [.25, .45, 6.4], .1, STEEL)]
    glass = [zone("screen", hull[:1], .08, GLASS, (-2, -.08, 3.75, 4.5, 7.2, 8.7), (.08, 2, 3.75, 4.5, 7.2, 8.7)),
             zone("cabin", hull[:1], .08, GLASS, *[(-3, 3, 3.45, 3.95, z, z+.45) for z in (5.6, 4.6, -1.6, -2.6)])]
    L = [layer("Aluminium", "aluminium", [*hull, *paint, *wings, tip, nac, *fin, *tail, sponson], finish="painted", hollow=True),
         layer("Clear_glass", "clear_glass", glass), layer("Steel", "steel", nose_leg)]
    parts = {}
    for i, x in enumerate((-4.6, 4.6), 1):
        L.append(layer(f"Steel_propeller_{i}", "steel", [prop("prop", [x, 5.35, 4.35], 2.0, .42, .2, 4, DK, a0=45, hub=.45)], finish="painted"))
        parts[f"propeller_{i}"] = part([f"Steel_propeller_{i}"], "spin", [x, 5.35, 4.35], [0, 0, 1])
    wheels([(0, .45, 6.4, .45, .32), (2.25, .6, .2, .6, .42), (-2.25, .6, .2, .6, .42)], L, parts)
    return "Water bomber: white, yellow and red flying boat with a high wing, two turboprops, tip floats, tall fin with a high tailplane", L, {"parts": parts}


@piece("triplane")
def triplane():
    # first war triplane: 7.2 m span, 5.8 m long, 3 m high
    CL, RIB, WD, GR = "#c8b084", "#b0966a", "#8a5a34", "#85878a"
    hull = [body("fwd", [(1.75, 1.55, .5), (.8, 1.56, .49), (-.4, 1.56, .44), (-1.6, 1.52, .3), (-3.0, 1.48, .1)], CL)]
    pit = [cyl("pit", [0, 2.0, -.25], .3, .5, "#4a3a28", mode="sub")]
    wings = []
    for n, y, half, le, ch in (("low", 1.02, 2.85, 1.15, 1.0), ("mid", 1.86, 3.1, 1.1, 1.0), ("top", 2.72, 3.6, 1.35, 1.1)):
        wings.append(wing(n, y, .11, CL, le, ch, ch*.82, half, sweep=.04, round_tip=.4))
        wings.append(grp(n+"_ribs", [bx(f"r{i}", x-.035, x+.035, y+.02, y+.075, le-ch*.86, le-.08, RIB, round=1) for i, x in enumerate(np.arange(.55, half-.2, .42).tolist())], mirror="x"))
    fin = [side("rudder", [(-3.25, 1.3), (-2.7, 1.55), (-2.5, 2.1), (-2.8, 2.42), (-3.15, 2.42), (-3.35, 2.1)], .09, CL),
           plan("tailplane", [(-1.35, -3.0), (1.35, -3.0), (.95, -2.45), (0, -1.9), (-.95, -2.45)], 1.55, .09, CL)]
    struts = [grp("interplane", [rod("s", [2.55, 1.0, .65], [2.62, 2.72, .8], .05, WD)], mirror="x"),
              grp("cabane", [rod("a", [.3, 1.9, 1.0], [.6, 2.72, 1.05], .045, WD), rod("b", [.3, 1.85, .25], [.6, 2.72, .5], .045, WD)], mirror="x")]
    gear = [grp("legs", [rod("a", [.35, 1.15, 1.6], [.75, .4, 1.5], .05, WD), rod("b", [.35, 1.15, .6], [.75, .4, 1.45], .05, WD)], mirror="x"),
            rod("axle", [-.95, .4, 1.5], [.95, .4, 1.5], .05, DK), plan("axle_wing", [(-.72, 1.25), (.72, 1.25), (.72, 1.7), (-.72, 1.7)], .4, .09, CL),
            rod("skid", [0, 1.45, -2.7], [0, .0 + .05, -3.05], .05, WD)]
    engine = [shell("cowl", [[.52, -.28], [.6, -.18], [.6, .2], [.5, .3]], .09, GR, floor=.06), ]
    engine = [grp("cowl", engine, at=[0, 1.55, 2.0], rotate=[90, 0, 0]), ball("crank", [0, 1.55, 2.08], [.34, .34, .42], DK),
              grp("cyls", [grp(f"c{i}", [rod("barrel", [0, .1, 2.12], [0, .48, 2.12], .085, "#5a5c60")], at=[0, 0, 0], rotate=[0, 0, 40*i]) for i in range(9)], at=[0, 1.55, 0])]
    wood = [prop("prop", [0, 1.55, 2.42], 1.3, .2, .09, 2, "#a9713c", a0=68, hub=.13)]
    L = [layer("Canvas", "canvas", [*hull, *pit, *wings, *fin], hollow=True), layer("Lumber", "lumber", [*struts, *gear]),
         layer("Steel", "steel", engine), layer("Wood_propeller", "lumber", wood, finish="varnished"), layer("Leather", "leather", [torus("coaming", [0, 1.99, -.25], .31, .055, "#5a3a24")])]
    parts = {"propeller": part(["Wood_propeller"], "spin", [0, 1.55, 2.42], [0, 0, 1])}
    wheels([(.93, .4, 1.5, .4, .14), (-.93, .4, 1.5, .4, .14)], L, parts)
    return "Triplane: three tan canvas wings with struts, round rotary engine cowl, wooden propeller, two spoked-size wheels, rounded rudder", L, {"parts": parts}


@piece("ultralight")
def ultralight():
    # microlight: 9.4 m span, 5.6 m long, 2.5 m high; open tube frame, engine under the wing with a pusher propeller
    W, TUBE, OR = "#eef0f0", "#b9bfc4", "#c8702c"
    pod = [body("pod", [(2.55, .72, .1), (2.15, .76, .34), (1.4, .8, .43), (.55, .8, .34)], W)]
    nose = [zone("tub", pod, 0, W, (-1, 1, 0, .86, -1, 3))]
    screen = [zone("screen", pod, .0, GLASS, (-1, 1, .86, 1.45, 1.55, 2.6))]
    seat = [box("back", [0, 1.12, .72], [.46, .75, .14], OR, rotate=[-14, 0, 0], round=.6), bx("pan", -.23, .23, .72, .88, .7, 1.25, OR, round=.6)]
    frame = [rod("keel", [0, .62, 1.6], [0, .72, -.4], .07, TUBE), rod("mast_f", [0, .7, .5], [0, 2.3, .75], .06, TUBE), rod("mast_r", [0, .72, -.35], [0, 2.3, .1], .06, TUBE),
             rod("boom_top", [0, 2.3, .1], [0, 1.55, -2.75], .065, TUBE), rod("boom_low", [0, .72, -.35], [0, 1.45, -2.75], .065, TUBE),
             rod("brace", [0, 2.02, -.7], [0, 1.0, -.95], .045, TUBE), rod("post", [0, 1.45, -2.75], [0, 1.6, -2.75], .07, TUBE),
             grp("struts", [rod("a", [.3, .75, .6], [2.6, 2.3, .85], .055, TUBE), rod("b", [.3, .75, .4], [2.6, 2.3, .1], .055, TUBE),
                            rod("axle", [0, .75, .1], [.95, .28, -.05], .06, TUBE), rod("axle2", [0, .72, -.35], [.95, .28, -.05], .05, TUBE),
                            rod("cabin", [.33, .86, 1.55], [.05, 2.3, .8], .045, TUBE)], mirror="x"),
             rod("nose_leg", [0, .65, 2.0], [0, .2, 2.12], .055, TUBE)]
    wings = [wing("wing", 2.34, .15, W, 1.15, 1.35, 1.3, 4.7, round_tip=.55), grp("tips", [bx("t", 4.35, 4.44, 2.3, 2.43, -.12, 1.11, "#d6dade", round=1)], mirror="x")]
    tail = [side("fin", [(-3.25, 1.4), (-2.65, 1.45), (-3.0, 2.55), (-3.35, 2.55)], .1, W), wing("tailplane", 1.5, .1, W, -2.45, .75, .55, 1.45, sweep=.14)]
    engine = [bx("block", -.22, .22, 1.62, 2.0, -.45, .15, "#6d7076", round=.3), cyl("head", [0, 1.82, -.15], .1, .66, DK, axis="x", round=.4),
              cyl("shaft", [0, 1.8, -.55], .07, .4, STEEL, axis="z"), bx("mount", -.07, .07, 1.9, 2.3, -.2, .1, TUBE), bx("tank", -.19, .19, 1.05, 1.5, .15, .5, "#b98a46", round=.6),
              rod("tank_mount", [0, 1.3, .3], [0, 1.3, .65], .05, TUBE)]
    L = [layer("Plastic", "plastic", nose, finish="painted", hollow=True), layer("Clear_glass", "clear_glass", screen), layer("Cloth_seat", "cloth", seat),
         layer("Aluminium", "aluminium", frame), layer("Cloth_wing", "cloth", [*wings, *tail], hollow=True), layer("Steel", "steel", engine),
         layer("Wood_propeller", "lumber", [prop("prop", [0, 1.8, -.78], .72, .14, .06, 2, "#8a5a34", a0=80, hub=.09)])]
    parts = {"propeller": part(["Wood_propeller"], "spin", [0, 1.8, -.78], [0, 0, 1])}
    wheels([(0, .2, 2.12, .2, .12), (.98, .27, -.05, .27, .14), (-.98, .27, -.05, .27, .14)], L, parts)
    return "Ultralight: white high wing on an open tube frame, small white nose pod with windscreen, orange seat, engine with pusher propeller, three wheels", L, {"parts": parts}


# ------------------------------------------------------------------ rotor craft
@piece("gyrocopter")
def gyrocopter():
    # one seat autogyro: 4.6 m body, rotor 8.4 m, 2.9 m high
    W, OR, G = "#eef0f2", "#c8702c", "#8d949b"
    pod = [body("pod", [(2.15, .85, .1), (1.7, .92, .33), (.9, 1.0, .45), (.0, 1.02, .42), (-.55, 1.05, .25)], W)]
    tub = [zone("tub", pod, 0, W, (-1, 1, 0, 1.17, -2, 3)), rod("boom", [0, 1.0, -.3], [0, 1.15, -2.2], .13, W),
           plan("tailplane", [(-.95, -2.45), (.95, -2.45), (.95, -1.98), (-.95, -1.98)], 1.15, .1, W),
           side("fin", [(-2.55, 1.1), (-1.95, 1.1), (-2.3, 2.12), (-2.65, 2.12)], .1, W),
           grp("end_fins", [side("e", [(-2.55, .95), (-2.0, .95), (-2.3, 1.72), (-2.58, 1.72)], .1, W, x=.95)], mirror="x"),
           grp("spats", [spl("s", [(.92, .3, .38, .06), (.92, .33, .08, .19), (.92, .3, -.3, .07)], W)], mirror="x")]
    screen = [zone("screen", pod, .0, GLASS, (-1, 1, 1.17, 1.75, .95, 2.0))]
    seat = [box("back", [0, 1.38, .12], [.46, .85, .16], OR, rotate=[-14, 0, 0], round=.6), box("head", [0, 1.84, -.02], [.3, .24, .14], DK, round=.6), bx("pan", -.24, .24, .95, 1.14, .15, .75, OR, round=.5)]
    frame = [rod("mast", [0, 1.05, -.35], [0, 2.72, -.05], .085, G), rod("mast2", [0, 1.25, -.62], [0, 2.3, -.18], .055, G),
             cyl("head_block", [0, 2.72, -.05], .13, .22, DK, round=.3),
             bx("engine", -.23, .23, 1.15, 1.6, -.9, -.4, "#6d7076", round=.35), cyl("jugs", [0, 1.45, -.65], .12, .7, DK, axis="x", round=.4),
             cyl("shaft", [0, 1.45, -.98], .07, .3, STEEL, axis="z"),
             grp("legs", [rod("a", [.2, .8, .1], [.9, .36, .05], .065, G), rod("b", [.2, .8, -.35], [.9, .36, .0], .05, G)], mirror="x"),
             rod("nose_leg", [0, .75, 1.55], [0, .2, 1.65], .06, G)]
    L = [layer("Plastic", "plastic", tub, finish="painted", hollow=True), layer("Clear_glass", "clear_glass", screen), layer("Leather", "leather", seat),
         layer("Steel", "steel", frame),
         layer("Aluminium_rotor", "aluminium", [rotor("r", [0, 2.88, -.05], 4.2, .27, .085, 2, a0=38, tips=False, c=STEEL, droop=0)]),
         layer("Wood_propeller", "lumber", [prop("prop", [0, 1.45, -1.18], .75, .15, .07, 3, DK, a0=90, hub=.1)], finish="painted")]
    parts = {"rotor": part(["Aluminium_rotor"], "spin", [0, 2.88, -.05], [0, 1, 0]), "propeller": part(["Wood_propeller"], "spin", [0, 1.45, -1.18], [0, 0, 1])}
    wheels([(0, .2, 1.65, .2, .12), (.92, .25, .03, .25, .2), (-.92, .25, .03, .25, .2)], L, parts)
    return "Gyrocopter: small white open pod with windscreen and orange seat, tall mast with a two-blade rotor, pusher propeller, three fins, three wheels", L, {"parts": parts}


@piece("attack_helicopter")
def attack_helicopter():
    # gunship: rotor 14.6 m, 15 m long; narrow body, two stepped canopies, stub wings
    OL, OL2, DKO = "#6d7150", "#5b5f43", "#3c3f30"
    hull = [body("low", [(5.2, 1.85, .42), (3.8, 1.85, .66), (1.5, 1.9, .76), (-.8, 2.05, .8), (-2.6, 2.3, .55)], OL),
            body("spine", [(1.1, 2.55, .42), (-.2, 2.95, .55), (-2.0, 2.8, .45), (-3.2, 2.6, .25)], OL, blend=.25)]
    boom = [body("boom", [(-2.4, 2.35, .52), (-5.5, 2.5, .3), (-8.3, 2.65, .22)], OL),
            side("fin", [(-9.0, 2.4), (-7.7, 2.45), (-8.65, 4.7), (-9.25, 4.7)], .26, OL),
            wing("tailplane", 2.35, .17, OL, -7.3, .95, .7, 2.1, sweep=.15)]
    nose = [bx("sensor", -.36, .36, 1.45, 2.15, 5.25, 6.0, OL2, round=.35), cyl("eye", [-.17, 1.85, 6.0], .17, .12, DK, axis="z"), cyl("eye2", [.2, 1.75, 6.0], .12, .12, DK, axis="z"),
            grp("cheek", [bx("c", .42, .82, 1.25, 1.95, -.4, 3.6, OL2, round=.45)], mirror="x")]
    engines = grp("engines", [spl("e", [(.98, 2.72, .6, .34), (1.02, 2.75, -.6, .45), (.95, 2.7, -2.1, .28)], OL2),
                              cyl("intake", [.98, 2.72, .92], .24, .3, DK, axis="z", round=.2), bx("pylon", .3, 1.0, 2.5, 2.85, -1.0, .2, OL, round=.3)], mirror="x")
    stubs = [wing("stub", 1.85, .2, OL, .35, 1.1, .8, 2.65, sweep=.15, x0=.5),
             grp("stores", [cyl("pod", [1.55, 1.35, .05], .32, 1.7, OL2, axis="z", round=.25), cyl("pod_face", [1.55, 1.35, .9], .24, .08, DK, axis="z"),
                            bx("p1", 1.45, 1.65, 1.55, 1.8, -.3, .3, DKO), bx("rack", 2.15, 2.55, 1.35, 1.8, -.25, .2, DKO, round=.2),
                            grp("missiles", [cyl("m", [2.2, 1.2, .1], .13, 1.6, DKO, axis="z", round=.3), cyl("n", [2.2, 1.2, .93], .1, .1, "#8d8f86", axis="z")], repeat=lin(2, 1, 1, .34, 0, 0))], mirror="x")]
    cano_f = [body("cf", [(4.75, 2.3, .14), (4.0, 2.45, .46), (2.9, 2.5, .46)], GLASS)]
    cano_r = [body("cr", [(3.0, 2.55, .36), (2.1, 2.95, .52), (1.0, 2.95, .42)], GLASS)]
    frames = [zone("f1", cano_f, .035, OL2, (-1, 1, 0, 4, 3.9, 4.02), (-.04, .04, 0, 4, 2.9, 4.8), (-1, 1, 0, 2.38, 2.8, 5)),
              zone("f2", cano_r, .035, OL2, (-1, 1, 0, 4, 2.55, 2.68), (-1, 1, 0, 4, 1.5, 1.62), (-.04, .04, 0, 4, 1, 3.2), (-1, 1, 0, 2.68, .8, 3.2))]
    gun = [rod("gun_post", [0, 1.45, 3.7], [0, .9, 3.7], .14, DK), bx("breech", -.2, .2, .7, 1.0, 3.35, 4.0, DK, round=.3), rod("barrel", [0, .82, 3.9], [0, .8, 5.1], .085, DK)]
    gear = [grp("main", [rod("leg", [.6, 1.4, 1.9], [1.25, .48, 2.2], .13, OL2), rod("brace", [.55, 1.35, .7], [1.25, .5, 2.15], .09, OL2), rod("axle", [1.2, .48, 2.2], [1.45, .48, 2.2], .09, DK)], mirror="x"),
            rod("tail_leg", [0, 2.45, -7.6], [0, .3, -8.0], .1, OL2)]
    mast = [rod("mast", [0, 3.1, -.3], [0, 4.55, -.3], .19, DK), lathe("radar", [0, 4.55, -.3], [[.2, -.05], [.55, .1], [.62, .28], [.5, .46], [.15, .54]], OL2), cyl("swash", [0, 3.62, -.3], .36, .14, DK, round=.3)]
    L = [layer("Aluminium", "aluminium", [*hull, *boom, *nose, engines, *stubs, *frames], finish="painted", hollow=True),
         layer("Clear_glass", "clear_glass", [*cano_f, *cano_r]), layer("Steel", "steel", [*gun, *gear, *mast], finish="painted"),
         layer("Steel_rotor", "steel", [rotor("r", [0, 3.85, -.3], 7.3, .52, .16, 4, a0=42, tips=False, c="#4c4f52")], finish="painted"),
         layer("Steel_tail_rotor", "steel", [cyl("hub", [-.33, 3.9, -8.75], .17, .45, DK, axis="x", round=.3),
                                             grp("blades", [grp(f"b{i}", [box("b", [0, .65, 0], [.09, 1.3, .24], DK, round=.4)], rotate=[a, 0, 0]) for i, a in enumerate((30, 100, 210, 280))], at=[-.45, 3.9, -8.75])], finish="painted")]
    parts = {"rotor": part(["Steel_rotor"], "spin", [0, 3.85, -.3], [0, 1, 0]), "tail_rotor": part(["Steel_tail_rotor"], "spin", [-.45, 3.9, -8.75], [1, 0, 0])}
    wheels([(1.45, .48, 2.2, .48, .3), (-1.45, .48, 2.2, .48, .3), (0, .3, -8.0, .3, .2)], L, parts)
    return "Attack helicopter: narrow olive body with two stepped canopies, nose sensors, chin gun, stub wings with rocket pods and missiles, radar dome over the rotor", L, {"parts": parts}


@piece("rescue_helicopter")
def rescue_helicopter():
    # coast guard type: rotor 12 m, 11.8 m long; broad cabin, shrouded tail fan, winch, open sliding door
    OR, W, BK = "#e4622a", "#eeece6", "#2f3237"
    hull = [body("cab_l", [(4.7, 1.45, .3), (3.5, 1.7, .9), (1.6, 1.9, 1.1), (-.6, 1.95, 1.0), (-2.3, 2.35, .45)], OR),
            body("roof", [(2.2, 2.45, .55), (.6, 2.85, .65), (-1.4, 2.8, .55), (-3.0, 2.6, .3)], OR, blend=.3)]
    hull = [grp("twin", [*hull], mirror=None)]
    wide = [grp("l", [dict(s, points=[[.28, p[1], p[2], p[3]] for p in s["points"]]) for s in hull[0]["children"][:1]], mirror="x"), hull[0]["children"][1]]
    skin = [wide[0]["children"][0], wide[1]]
    shape = [spl("a", [(.28, p[1], p[2], p[3]) for p in skin[0]["points"]], OR), spl("b", [(-.28, p[1], p[2], p[3]) for p in skin[0]["points"]], OR, blend=.5), dict(skin[1], blend=.35)]
    door = (.7, 2, 1.0, 2.55, -.35, 1.05)
    cab = grp("cab", [*shape, bx("door_hole", *door, "#35383d", mode="sub"), bx("floor", -.5, .5, .85, 1.0, -.5, 1.2, "#6b6e73")])
    nose = [zone("nose", shape, .03, BK, (-3, 3, 0, 1.62, 3.55, 6)),
            zone("band", shape, .025, W, (-3, 3, 0, 4, -2.0, -1.15))]
    tail = [body("boom", [(-1.7, 2.4, .6), (-4.0, 2.55, .34), (-5.7, 2.75, .26)], OR),
            cyl("duct", [0, 2.85, -6.35], .95, .5, OR, axis="x", round=.5), cyl("duct_hole", [0, 2.85, -6.35], .62, .8, BK, axis="x", mode="sub"),
            side("fin", [(-7.05, 3.3), (-5.75, 3.3), (-6.85, 4.9), (-7.3, 4.9)], .3, OR),
            wing("stab", 2.45, .16, OR, -4.6, .8, .65, 1.7), grp("end", [side("e", [(-5.55, 1.95), (-4.75, 1.95), (-4.95, 3.05), (-5.6, 3.05)], .16, OR, x=1.68)], mirror="x")]
    fan = [cyl("hub", [0, 2.85, -6.35], .17, .3, DK, axis="x", round=.4), grp("blades", [grp(f"b{i}", [box("b", [0, .34, 0], [.08, .66, .2], STEEL, round=.5)], rotate=[36*i, 0, 0]) for i in range(10)], at=[0, 2.85, -6.35])]
    top = [bx("cowl", -.62, .62, 2.9, 3.62, -1.5, .9, OR, round=.55, blend=.2), grp("intake", [cyl("i", [.42, 3.28, .9], .2, .22, BK, axis="z", round=.3)], mirror="x"),
           rod("mast", [0, 3.4, .0], [0, 4.1, 0], .16, DK)]
    sponson = grp("sponson", [spl("s", [(1.08, 1.2, .3, .22), (1.2, 1.2, -.6, .38), (1.05, 1.25, -1.5, .2)], OR)], mirror="x")
    panel = [grp("panel", [bx("p", 1.34, 1.46, .98, 2.57, -1.75, -.35, OR, round=.3), bx("win", 1.4, 1.5, 1.7, 2.25, -1.5, -.6, GLASS, round=.3)]),
             bx("rail", 1.12, 1.42, 2.52, 2.62, -1.7, -.2, DK), bx("rail_low", 1.05, 1.4, .98, 1.08, -1.5, -.4, DK)]
    winch = [rod("arm", [.6, 3.05, .65], [1.6, 2.95, .65], .09, DK), cyl("drum", [1.6, 2.88, .65], .2, .42, STEEL, axis="z", round=.3),
             rod("cable", [1.6, 2.8, .65], [1.6, 1.75, .65], .06, DK), torus("hook", [1.6, 1.62, .65], .13, .06, YEL, axis="x")]
    glass = [zone("screen", shape, .045, GLASS, (-3, -.07, 2.0, 2.75, 2.9, 4.4), (.07, 3, 2.0, 2.75, 2.9, 4.4)),
             zone("chin", shape, .045, GLASS, (-3, 3, 1.72, 2.4, 2.05, 2.75)),
             zone("cabin", shape, .045, GLASS, (-3, 3, 1.75, 2.35, 1.3, 1.85), (-3, -.5, 1.75, 2.35, .35, .95), (-3, -.5, 1.75, 2.35, -.55, .1))]
    gear = [grp("main", [rod("leg", [.9, 1.1, -.9], [1.35, .36, -.9], .11, STEEL), rod("axle", [1.3, .36, -.9], [1.5, .36, -.9], .08, DK)], mirror="x"),
            rod("nose_leg", [0, 1.0, 3.0], [0, .3, 3.0], .11, STEEL), rod("nose_axle", [-.18, .3, 3.0], [.18, .3, 3.0], .07, DK)]
    L = [layer("Aluminium", "aluminium", [cab, *nose, *tail, *top, sponson, *panel[1:]], finish="painted", hollow=True),
         layer("Aluminium_door", "aluminium", panel[:1], finish="painted", hollow=True),
         layer("Clear_glass", "clear_glass", glass), layer("Steel", "steel", [*gear, *winch], finish="painted"),
         layer("Steel_rotor", "steel", [rotor("r", [0, 4.18, 0], 6.0, .42, .14, 4, a0=40)], finish="painted"),
         layer("Steel_tail_fan", "steel", fan)]
    parts = {"rotor": part(["Steel_rotor"], "spin", [0, 4.18, 0], [0, 1, 0]), "tail_fan": part(["Steel_tail_fan"], "spin", [0, 2.85, -6.35], [1, 0, 0]),
             "door": part(["Aluminium_door"], "slide", [1.4, 1.75, -1.05], [0, 0, 1])}
    wheels([(1.5, .36, -.9, .36, .25), (-1.5, .36, -.9, .36, .25), (.18, .3, 3.0, .3, .16), (-.18, .3, 3.0, .3, .16)], L, parts)
    return "Rescue helicopter: broad orange cabin with a black nose, sliding door slid open, winch with hook, shrouded tail fan, four yellow-tipped blades, wheels", L, {"parts": parts}


@piece("police_helicopter")
def police_helicopter():
    # light police type: rotor 10 m, 9.8 m long; big glazed bubble nose, slim boom, skids
    W, BL, FR = "#eef0f2", "#2c4d86", "#e9ecef"
    pod = [ball("nose", [0, 1.75, 1.45], [1.9, 1.85, 2.5], W), ball("rear", [0, 1.85, .05], [1.75, 1.7, 2.4], W, blend=.5)]
    skin = [*pod, body("aft", [(-.3, 1.95, .7), (-1.5, 2.2, .42), (-2.4, 2.3, .26)], W, blend=.3)]
    paint = [zone("belly", skin, .02, BL, (-2, 2, 0, 1.38, -4, 4)), zone("chin", skin, .025, BL, (-2, 2, 0, 1.62, 2.25, 4))]
    tail = [body("boom", [(-1.9, 2.25, .3), (-4.0, 2.35, .19), (-5.6, 2.45, .15)], BL),
            cyl("duct", [0, 2.5, -5.85], .62, .32, BL, axis="x", round=.5), cyl("duct_hole", [0, 2.5, -5.85], .42, .6, DK, axis="x", mode="sub"),
            side("fin", [(-6.35, 2.9), (-5.55, 2.9), (-6.3, 4.0), (-6.65, 4.0)], .17, BL),
            side("under", [(-6.3, 1.55), (-6.0, 1.55), (-5.55, 2.05), (-6.3, 2.05)], .13, BL),
            wing("stab", 2.33, .11, BL, -4.0, .55, .42, 1.25)]
    cowl = [body("cowl", [(.7, 2.55, .3), (-.1, 2.85, .48), (-1.3, 2.6, .35), (-2.1, 2.4, .18)], W, blend=.2), rod("mast", [0, 2.9, .1], [0, 3.55, .1], .12, DK),
            cyl("exhaust", [0, 2.82, -1.35], .17, .6, DK, axis="z", round=.2)]
    fan = [cyl("hub", [0, 2.5, -5.85], .12, .2, DK, axis="x", round=.4), grp("blades", [grp(f"b{i}", [box("b", [0, .23, 0], [.07, .46, .13], STEEL, round=.5)], rotate=[45*i, 0, 0]) for i in range(8)], at=[0, 2.5, -5.85])]
    glass = [zone("bubble", pod, .03, GLASS, (-2, -.06, 1.62, 2.55, 1.6, 4), (.06, 2, 1.62, 2.55, 1.6, 4), (-2, -.06, 1.05, 1.52, 1.85, 4), (.06, 2, 1.05, 1.52, 1.85, 4)),
             zone("side_win", pod, .03, GLASS, (-2, -.4, 1.7, 2.35, .55, 1.45), (.4, 2, 1.7, 2.35, .55, 1.45), (-2, -.4, 1.7, 2.3, -.45, .4), (.4, 2, 1.7, 2.3, -.45, .4))]
    skids = [grp("skid", [bent("tube", [(1.05, .08, -1.0), (1.05, .08, 2.05), (1.05, .36, 2.55)], .08, BL, f=.4),
                          rod("leg_f", [.55, 1.15, 1.45], [1.05, .1, 1.6], .065, BL), rod("leg_b", [.55, 1.15, -.15], [1.05, .1, -.25], .065, BL),
                          rod("step", [1.05, .1, .7], [1.05, .1, .75], .09, BL)], mirror="x")]
    lamp = [ball("searchlight", [0, .9, 2.0], [.34, .34, .4], "#3a3d42"), cyl("stem", [0, 1.0, 1.95], .08, .35, DK),
            ball("camera", [.55, 1.0, 2.05], [.3, .3, .3], DK), rod("cam_arm", [.35, 1.15, 1.95], [.55, 1.0, 2.05], .07, DK)]
    L = [layer("Aluminium", "aluminium", [*skin, *paint, *tail, *cowl], finish="painted", hollow=True), layer("Clear_glass", "clear_glass", glass),
         layer("Steel", "steel", [*skids, *lamp], finish="painted"),
         layer("Steel_rotor", "steel", [rotor("r", [0, 3.62, .1], 5.0, .33, .11, 4, a0=40)], finish="painted"), layer("Steel_tail_fan", "steel", fan)]
    parts = {"rotor": part(["Steel_rotor"], "spin", [0, 3.62, .1], [0, 1, 0]), "tail_fan": part(["Steel_tail_fan"], "spin", [0, 2.5, -5.85], [1, 0, 0])}
    return "Police helicopter: small white and blue machine with a glazed bubble nose, searchlight and camera under the chin, slim boom with tail fan, skids", L, {"parts": parts}


@piece("transport_helicopter")
def transport_helicopter():
    # tandem rotor lifter: hull 15.5 m, rotors 18 m, 5.7 m high
    T, T2, DKT = "#9a9672", "#878361", "#4a4a3a"
    cab = [bx("cabin", -1.45, 1.45, 1.0, 3.55, -6.2, 6.0, T, round=.3)]
    nose = [body("nose", [(5.6, 2.2, 1.28), (7.0, 2.1, 1.05), (7.75, 1.95, .6)], T, blend=.3)]
    aft = [side("ramp", [(-8.0, 2.6), (-6.0, 1.0), (-6.0, 3.55), (-8.0, 3.55)], 2.7, T, soft=.4),
           side("front_pylon", [(3.6, 3.3), (6.4, 3.3), (5.7, 4.45), (4.4, 4.45)], 1.05, T, soft=.4),
           side("rear_pylon", [(-8.05, 3.2), (-4.6, 3.2), (-6.4, 5.35), (-7.95, 5.35)], 1.1, T, soft=.45),
           bx("spine", -.45, .45, 3.45, 3.85, -5.0, 4.2, T2, round=.5),
           grp("sponson", [bx("s", 1.3, 1.95, .95, 1.85, -5.0, 3.4, T2, round=.75)], mirror="x"),
           grp("engines", [cyl("e", [1.75, 3.55, -6.3], .55, 2.3, T2, axis="z", round=.45), cyl("intake", [1.75, 3.55, -5.1], .34, .12, DK, axis="z"),
                           cyl("jet", [1.75, 3.55, -7.5], .32, .3, DK, axis="z", round=.2), bx("pylon", .4, 1.6, 3.35, 3.75, -6.9, -5.8, T, round=.3)], mirror="x"),
           bx("seam", -1.47, 1.47, 1.0, 3.3, -6.05, -5.95, DKT)]
    masts = [rod("mast_f", [0, 4.3, 5.0], [0, 4.85, 5.0], .2, DK), rod("mast_r", [0, 5.2, -7.0], [0, 5.95, -7.0], .22, DK)]
    skin = [*cab, *nose]
    glass = [grp("screen", [bx("a", -1.35, -.05, 2.35, 3.15, 6.4, 8.6, GLASS), bx("b", .05, 1.35, 2.35, 3.15, 6.4, 8.6, GLASS),
                            grp("on", [ball("o", [0, 2.2, 5.6], [2.66, 2.66, 2.66], GLASS), body("n", [(5.6, 2.2, 1.34), (7.0, 2.1, 1.11), (7.75, 1.95, .66)], GLASS)], mode="intersect")]),
             grp("chin", [bx("a", -1.1, -.3, 1.15, 1.75, 6.6, 8.6, GLASS), bx("b", .3, 1.1, 1.15, 1.75, 6.6, 8.6, GLASS),
                          grp("on", [body("n", [(5.6, 2.2, 1.33), (7.0, 2.1, 1.1), (7.75, 1.95, .65)], GLASS)], mode="intersect")]),
             grp("door_win", [cyl("w", [0, 2.55, 5.0], .36, 2.98, GLASS, axis="x")]),
             grp("ports", [cyl("w", [0, 2.5, z], .27, 2.97, GLASS, axis="x", round=.1) for z in (3.1, 1.3, -.5, -2.3, -4.1)])]
    gear = [grp("front", [rod("leg", [1.6, 1.2, 2.6], [1.8, .5, 2.6], .16, STEEL), rod("axle", [1.7, .5, 2.6], [2.0, .5, 2.6], .1, DK)], mirror="x"),
            grp("rear", [rod("leg", [1.6, 1.2, -4.4], [1.75, .5, -4.4], .16, STEEL), rod("axle", [1.65, .5, -4.4], [1.95, .5, -4.4], .1, DK)], mirror="x")]
    L = [layer("Aluminium", "aluminium", [*skin, *aft], finish="painted", hollow=True), layer("Clear_glass", "clear_glass", glass),
         layer("Steel", "steel", [*masts, *gear], finish="painted"),
         layer("Steel_rotor_front", "steel", [rotor("r", [0, 4.9, 5.0], 9.0, .72, .2, 3, a0=30)], finish="painted"),
         layer("Steel_rotor_rear", "steel", [rotor("r", [0, 6.0, -7.0], 9.0, .72, .2, 3, a0=90)], finish="painted")]
    parts = {"rotor_front": part(["Steel_rotor_front"], "spin", [0, 4.9, 5.0], [0, 1, 0]), "rotor_rear": part(["Steel_rotor_rear"], "spin", [0, 6.0, -7.0], [0, 1, 0])}
    wheels([(2.05, .5, 2.6, .5, .36), (-2.05, .5, 2.6, .5, .36), (2.0, .5, -4.4, .5, .36), (-2.0, .5, -4.4, .5, .36)], L, parts)
    return "Transport helicopter: long tan cabin with round ports, two three-blade rotors, low front and tall rear pylon, two engines aft, side tanks, four wheels", L, {"parts": parts}


@piece("military_drone")
def military_drone():
    # reconnaissance drone: span 20 m, 11 m long, 3.8 m high; hump nose, V tail, pusher
    G, G2, D = "#c3c8ce", "#aab0b8", "#55595f"
    hull = [body("fus", [(4.0, 1.9, .42), (2.0, 1.85, .52), (-1.0, 1.9, .48), (-3.6, 1.95, .5), (-5.0, 2.0, .26)], G),
            body("hump", [(5.2, 2.05, .3), (4.3, 2.22, .68), (3.0, 2.2, .6), (1.6, 2.05, .35)], G, blend=.3),
            body("intake", [(-2.5, 2.45, .28), (-3.2, 2.55, .42), (-4.4, 2.2, .2)], G, blend=.15), cyl("mouth", [0, 2.55, -2.45], .24, .5, D, axis="z", mode="sub")]
    wings = [wing("wing", 1.95, .24, G, .55, 1.45, .7, 10.0, sweep=.25, x0=.2, dih=2)]
    vee = grp("vee", [grp("v", [bx("p", 0, 2.7, -.1, .1, -4.95, -4.05, G, round=1)], at=[.15, 2.1, 0], rotate=[0, 0, 43])], mirror="x")
    under = [side("ventral", [(-4.9, .75), (-4.45, .75), (-3.9, 1.7), (-4.85, 1.7)], .2, G)]
    stores = grp("stores", [bx("pylon", 2.1, 2.3, 1.55, 1.9, -.45, .25, G2), cyl("missile", [2.2, 1.45, 0], .17, 1.7, D, axis="z", round=.3), ball("seek", [2.2, 1.45, .83], [.3, .3, .34], "#2f3237"),
                            bx("fins", 1.95, 2.45, 1.42, 1.48, -.85, -.6, D), bx("pylon2", 3.6, 3.8, 1.6, 1.95, -.4, .2, G2), cyl("missile2", [3.7, 1.5, -.05], .15, 1.5, D, axis="z", round=.3)], mirror="x")
    sensor = [ball("turret", [0, 1.35, 3.7], [.55, .55, .55], D), cyl("neck", [0, 1.55, 3.7], .18, .3, G2), ball("lens", [0, 1.32, 3.95], [.24, .24, .2], "#22272e")]
    gear = [rod("nose_leg", [0, 1.6, 2.6], [0, .28, 2.75], .12, STEEL), rod("nose_axle", [-.2, .28, 2.75], [.2, .28, 2.75], .08, DK),
            grp("main", [rod("leg", [.3, 1.65, -.6], [1.55, .36, -.75], .13, STEEL), rod("axle", [1.45, .36, -.75], [1.75, .36, -.75], .09, DK)], mirror="x")]
    L = [layer("Plastic", "plastic", [*hull, *wings, vee, *under, stores], finish="painted", hollow=True), layer("Steel", "steel", [*sensor, *gear], finish="painted"),
         layer("Steel_propeller", "steel", [prop("prop", [0, 2.0, -5.35], 1.4, .26, .12, 3, "#5a4a38", a0=75, hub=.24)])]
    parts = {"propeller": part(["Steel_propeller"], "spin", [0, 2.0, -5.35], [0, 0, 1])}
    wheels([(.3, .28, 2.75, .28, .18), (1.8, .36, -.75, .36, .22), (-1.8, .36, -.75, .36, .22)], L, parts)
    return "Military drone: grey, bulging windowless nose, long straight wings with missiles, V tail and a belly fin, pusher propeller, sensor ball, three wheels", L, {"parts": parts}


# ------------------------------------------------------------------ lighter than air
@piece("zeppelin")
def zeppelin():
    # great rigid airship: 240 m long, 41 m across
    H, RIB, RED, GD = "#d3d6da", "#aeb3ba", "#a8443c", "#c3c7cc"
    Y = 28.0
    prof = [(-120, 1.2), (-108, 5.0), (-85, 11.5), (-55, 17.2), (-20, 20.2), (20, 20.5), (55, 19.6), (85, 16.6), (104, 11.6), (115, 6.2), (120, 1.4)]
    hull = [lathe("hull", [0, Y, 0], [[r, z] for z, r in prof], H, axis="z")]
    ribs = [spl(f"rib{i}", [(round(r*math.cos(a), 3), round(Y+r*math.sin(a), 3), z, .55) for z, r in prof], RIB)
            for i, a in enumerate(math.radians(q*22.5) for q in range(16))]
    hoops = [torus(f"hoop{i}", [0, Y, z], r, .45, RIB, axis="z") for i, (z, r) in enumerate(((-55, 17.2), (20, 20.5), (85, 16.6)))]
    fin_pts = [(-112, 4), (-72, 12), (-92, 30), (-110, 30)]
    fins = [side("fin_v", [(z, Y+y) for z, y in fin_pts], 2.6, GD, soft=.8), side("fin_under", [(-112, Y-24), (-95, Y-24), (-72, Y-12), (-112, Y-4)], 2.6, GD, soft=.8),
            plan("fin_h", [(-30, -110), (30, -110), (30, -92), (12, -72), (-12, -72), (-30, -92)], Y, 2.6, GD, soft=.8),
            side("tip_v", [(-111, Y+25), (-89, Y+25), (-92, Y+30.3), (-111, Y+30.3)], 3.2, RED, soft=.8),
            grp("tip_h", [bx("t", 25, 30.6, Y-1.7, Y+1.7, -110.5, -93, RED, round=.5)], mirror="x")]
    Yg = Y-20.5
    car = [bx("car", -4.5, 4.5, Yg-4.6, Yg+1.0, 28, 62, "#cfd2d5", round=.55), bx("keel", -2.5, 2.5, Yg-.5, Yg+2.5, -10, 55, H, round=.6)]
    glass = [bx(f"w{i}", -4.65, 4.65, Yg-2.9, Yg-1.2, z, z+3.2, GLASS, round=.15) for i, z in enumerate((33, 38, 43, 48, 53))] + [bx("front", -3.2, 3.2, Yg-2.9, Yg-1.2, 60, 62.15, GLASS, round=.15)]
    wheel = [rod("wheel_leg", [0, Yg-4, 40], [0, 2.0, 40], .9, DK), ball("bumper", [0, 1.6, 40], [2.4, 3.2, 3.2], TYRE)]
    pods = [grp("pod", [spl("p", [(20, 12.5, 6, 1.0), (20, 12.5, 2, 2.8), (20, 12.5, -7, 1.0)], "#b9bec5"), rod("strut", [19.5, 13, 0], [14, 17, 0], .8, DK), rod("strut2", [19.5, 13, -3], [15, 16, -8], .8, DK)], mirror="x"),
            grp("pod_aft", [spl("p", [(17.5, 13, -48, 1.0), (17.5, 13, -52, 2.6), (17.5, 13, -61, 1.0)], "#b9bec5"), rod("strut", [17, 13.5, -54], [11, 17.5, -54], .8, DK)], mirror="x")]
    L = [layer("Canvas", "canvas", [*hull, *ribs, *hoops, *fins], hollow=True), layer("Aluminium", "aluminium", [*car, *pods], hollow=True),
         layer("Clear_glass", "clear_glass", glass), layer("Steel", "steel", wheel)]
    parts = {}
    for i, (x, y, z) in enumerate(((20, 12.5, -9), (-20, 12.5, -9), (17.5, 13, -63), (-17.5, 13, -63)), 1):
        L.append(layer(f"Wood_propeller_{i}", "lumber", [prop("prop", [x, y, z], 4.4, 1.0, .6, 2, "#8a5a34", a0=90, hub=.9)]))
        parts[f"propeller_{i}"] = part([f"Wood_propeller_{i}"], "spin", [x, y, z], [0, 0, 1])
    return "Zeppelin: long silver-grey ribbed hull, cross-shaped tail fins with red tips, control car with windows, four engine pods", L, {"parts": parts}


@piece("weather_balloon")
def weather_balloon():
    # sounding balloon 2.2 m across, lines to a ring, a small instrument box 26 cm below; 4.8 m in all
    W, SEAM, LN = "#eeeeea", "#d0d2d4", "#8d9298"
    prof = [(2.1, .09), (2.3, .25), (2.7, .66), (3.15, .98), (3.6, 1.1), (4.05, 1.02), (4.45, .74), (4.7, .4), (4.8, .06)]
    skin = [lathe("envelope", [0, 0, 0], [[r, y] for y, r in prof], W)]
    seams = [spl(f"s{i}", [(round(r*math.cos(a), 3), y, round(r*math.sin(a), 3), .016) for y, r in prof], SEAM) for i, a in enumerate(math.radians(q*30) for q in range(12))]
    lines = [rod(f"l{i}", [round(.82*math.cos(a), 3), 2.91, round(.82*math.sin(a), 3)], [round(.07*math.cos(a), 3), 1.05, round(.07*math.sin(a), 3)], .024, LN, round_=1) for i, a in enumerate(math.radians(q*60+15) for q in range(6))]
    ties = [cyl("neck", [0, 2.08, 0], .09, .14, SEAM, round=.3), rod("down", [0, 2.05, 0], [0, 1.0, 0], .026, LN), torus("ring", [0, 1.05, 0], .08, .028, DK),
            rod("tether", [0, 1.05, 0], [0, .24, 0], .03, LN), cyl("reel", [0, .78, 0], .075, .14, "#c9702e", round=.3)]
    box_ = [bx("case", -.14, .14, 0, .25, -.12, .12, "#f1f1ee", round=.2), bx("lid_line", -.145, .145, .185, .2, -.125, .125, LN), bx("vent", -.07, .07, .06, .13, .115, .128, DK),
            rod("aerial", [.1, .2, -.05], [.21, .42, -.05], .016, DK), cyl("eye", [0, .265, 0], .045, .05, DK)]
    return "Weather balloon: white ribbed balloon, lines gathered into a ring, a small white instrument box hanging below", [
        layer("Rubber", "rubber", [*skin, *seams, ties[0]], rough=.45, hollow=True), layer("Rope", "rope", [*lines, *ties[1:4]]),
        layer("Plastic", "plastic", [*box_, ties[4]])]


@piece("ornithopter")
def ornithopter():
    # wooden flapping machine: 7.6 m long, 9 m span; dragonfly plan, cloth wings, glazed nose, skids
    WD, WD2, CL, BR = "#a9793f", "#7d5428", "#e6d3ae", "#b98a46"
    nose = [body("pod", [(3.0, 1.15, .3), (2.35, 1.3, .58), (1.55, 1.3, .55), (.9, 1.3, .3)], GLASS)]
    hoops = [zone("frame", nose, .035, BR, (-.05, .05, 0, 3, 0, 4), (-1, 1, 0, 3, 2.45, 2.55), (-1, 1, 0, 3, 1.65, 1.75), (-1, 1, 0, 1.08, 0, 4), (-1, 1, 1.34, 1.42, 0, 4))]
    keel = []
    z0, z1 = 1.3, -3.9
    for sx in (-1, 1):
        keel += [rod(f"top{sx}", [sx*.34, 1.62, z0], [sx*.07, 1.8, z1], .055, WD), rod(f"low{sx}", [sx*.34, .95, z0], [sx*.07, 1.55, z1], .055, WD)]
    for i in range(8):
        t = i/7; z = z0+(z1-z0)*t; x = .34-.27*t; hi = 1.62+.18*t; lo = .95+.6*t
        keel += [bent(f"rib{i}", [(x, hi, z), (x, lo, z), (-x, lo, z), (-x, hi, z), (x, hi, z)], .04, WD2, f=.07, seg=2)]
        if i < 7:
            t2 = (i+1)/7; z2 = z0+(z1-z0)*t2; x2 = .34-.27*t2
            keel += [rod(f"d{i}a", [x, lo, z], [x2, 1.62+.18*t2, z2], .032, WD), rod(f"d{i}b", [-x, lo, z], [-x2, 1.62+.18*t2, z2], .032, WD)]
    keel += [cyl("drum", [0, 1.5, .35], .24, .9, BR, axis="x", round=.2), grp("cranks", [cyl("wheel", [.47, 1.5, .35], .32, .1, WD2, axis="x", round=.3)], mirror="x"),
             rod("shoulder", [-.55, 1.66, .7], [.55, 1.66, .7], .07, WD2), rod("shoulder2", [-.5, 1.7, -.15], [.5, 1.7, -.15], .07, WD2),
             rod("sh_post", [0, 1.45, .7], [0, 1.66, .7], .07, WD2), rod("sh_post2", [0, 1.45, -.15], [0, 1.7, -.15], .07, WD2)]
    skids = [grp("skid", [bent("s", [(.75, .07, -.5), (.75, .07, 2.3), (.75, .3, 2.75)], .07, WD2, f=.3), rod("a", [.3, 1.0, 1.15], [.75, .08, 1.5], .05, WD), rod("b", [.28, 1.05, .1], [.75, .08, -.1], .05, WD)], mirror="x")]
    def leaf(n, root, L_, chord, yaw, roll):
        """One wing lying outward along +x from its root, turned back by yaw and lifted by roll."""
        cloth = [ball("web", [L_*.56, 0, 0], [L_*.9, .115, chord], CL)]
        ribs = [rod("spar", [0, 0, .02], [L_*.99, 0, 0], .065, WD2, round_=1)] + [
            rod(f"r{i}", [L_*a, .01, 0], [L_*b, .01, s*chord*.36], .05, WD, round_=1) for i, (a, b, s) in enumerate(((.22, .42, 1), (.45, .66, 1), (.68, .86, 1), (.22, .42, -1), (.45, .66, -1), (.68, .86, -1)))]
        at = dict(at=P(*root), rotate=[0, yaw, roll])
        return grp(n, cloth, **at), grp(n+"r", ribs, **at)
    cloth, wood, parts = [], [], {}
    wings = []
    for n, root, L_, ch, yaw, roll in (("front", (.5, 1.68, .72), 4.2, 1.05, -8, 9), ("rear", (.46, 1.72, -.17), 3.7, .95, 24, 3)):
        a, b = leaf(n, root, L_, ch, yaw, roll)
        wings.append((n, a, b))
    L = []
    for i, (n, a, b) in enumerate(wings):
        for sx, s in ((1, "r"), (-1, "l")):
            flip = (lambda g: g) if sx > 0 else (lambda g: grp(g["name"]+"m", [grp("h", [g], mirror="x"), bx("keep", -6, 0, -1, 6, -6, 6, CL, mode="intersect")]))
            names = [f"Cloth_wing_{n}_{s}", f"Wood_wing_{n}_{s}"]
            L += [layer(names[0], "linen", [flip(a)], hollow=True), layer(names[1], "lumber", [flip(b)])]
            parts[f"wing_{n}_{s}"] = part(names, "hinge", [sx*(.5 if n == "front" else .46), 1.7, .72 if n == "front" else -.17], [0, 0, 1])
    tail = [wing("tail_fin", 1.72, .08, CL, -3.1, .7, .45, 1.5, sweep=.55), side("tail_top", [(-3.95, 1.65), (-3.2, 1.7), (-3.9, 2.45), (-4.25, 2.45)], .08, CL)]
    tail_wood = [rod("tail_spar", [-1.45, 1.74, -3.6], [1.45, 1.74, -3.6], .04, WD2), rod("fin_spar", [0, 1.6, -3.6], [0, 2.42, -4.1], .045, WD2)]
    L = [layer("Lumber", "lumber", [*keel, *skids, *tail_wood]), layer("Brass", "brass", hoops), layer("Clear_glass", "clear_glass", nose),
         layer("Cloth_tail", "linen", tail, hollow=True), *L]
    return "Ornithopter: dragonfly-like flying machine of wood with a glazed nose, a latticed tail, four ribbed cloth wings and two skids", L, {"parts": parts}


# ------------------------------------------------------------------ aircraft parts
@piece("airplane_seat")
def airplane_seat():
    # airliner economy seat: 56 cm wide, 1.16 m high, 70 cm deep
    BL, BL2, SH, W = "#54648a", "#4a5878", "#c3c7cc", "#eceae4"
    cush = [bx("seat", -.22, .22, .42, .56, -.14, .34, BL, round=.45),
            grp("back", [bx("slab", -.22, .22, 0, .50, -.065, .065, BL, round=.5), bx("low", -.2, .2, .04, .20, .02, .09, BL2, round=.6, blend=.02),
                         bx("seam", -.3, .3, .31, .316, .05, .09, BL, mode="sub"),
                         grp("head", [bx("h", -.2, .2, .48, .67, -.06, .08, BL, round=.65), bx("wingsL", .15, .215, .5, .65, -.02, .11, BL, round=.8, blend=.03, mirror="x")])], at=[0, .50, -.16], rotate=[-9, 0, 0])]
    cover = [grp("cover", [bx("cloth", -.11, .11, .50, .652, .04, .093, W, round=.3)], at=[0, .50, -.16], rotate=[-9, 0, 0])]
    shell_ = [grp("back_shell", [bx("s", -.235, .235, .02, .655, -.115, -.035, SH, round=.65), bx("tray", -.19, .19, .27, .50, -.128, -.1, "#a4abb3", round=.25), bx("latch", -.03, .03, .49, .535, -.135, -.1, DK, round=.4),
                                bx("pocket", -.19, .19, .08, .2, -.132, -.1, "#8a9098", round=.3)], at=[0, .50, -.16], rotate=[-9, 0, 0]),
              grp("arms", [bx("pad", .235, .295, .66, .715, -.17, .24, "#8a9098", round=.75), bx("post", .235, .285, .38, .68, -.18, -.08, SH, round=.5),
                           side("side", [(-.2, .34), (.24, .38), (.19, .47), (-.16, .56)], .05, SH, x=.26, soft=.02)], mirror="x"),
              bx("pan", -.24, .24, .37, .44, -.17, .31, SH, round=.3)]
    legs = [grp("frame", [rod("front", [.21, .40, .22], [.23, .02, .27], .022, STEEL), rod("rear", [.21, .40, -.1], [.23, .02, -.22], .022, STEEL),
                          rod("brace", [.22, .35, -.06], [.225, .1, .24], .016, STEEL), bx("rail", .20, .265, 0, .045, -.29, .33, STEEL, round=.35)], mirror="x"),
            rod("cross", [-.22, .13, .255], [.22, .13, .255], .018, STEEL), rod("cross2", [-.22, .3, -.16], [.22, .3, -.16], .018, STEEL)]
    return "Airplane seat: blue padded seat and tall back with a headrest and white head cover, grey armrests and shell, metal legs on floor rails", [
        layer("Cloth_seat", "cloth", cush), layer("Cotton_cover", "cotton", cover), layer("Plastic", "plastic", shell_), layer("Aluminium", "aluminium", legs)]


@piece("airplane_wing")
def airplane_wing():
    # one airliner wing with its engine: 16 m out, root chord 5.6 m
    W, G, D, LINE = "#d8dce1", "#aeb4bc", "#3a3e45", "#9aa0a8"
    def rise(x): return 2.55+(x+8)*.085
    wing_ = [grp("plate", [poly("root", [(-8, -1.6), (-3.2, -1.35), (-3.2, 2.0), (-8, 3.8)], -.27, .27, W, soft=.22, rotate=[90, 0, 0]),
                           poly("outer", [(-3.6, -1.4), (7.6, -2.95), (7.6, -1.75), (-3.6, 2.1)], -.17, .17, W, soft=.14, rotate=[90, 0, 0])], at=[0, 2.55, 0], rotate=[0, 0, 0])]
    wing_ = [grp("plan", [poly("root", [(0, -1.6), (4.8, -1.35), (4.8, 2.0), (0, 3.8)], -.27, .27, W, soft=.22, rotate=[90, 0, 0]),
                          poly("outer", [(4.4, -1.38), (15.6, -2.95), (15.6, -1.75), (4.4, 2.12)], -.17, .17, W, soft=.14, rotate=[90, 0, 0])], at=[-8, 2.55, 0], rotate=[0, 0, 4.8])]
    let = grp("tip", [side("let", [(-2.95, 0), (-1.75, 0), (-2.9, 1.65), (-3.4, 1.65)], .18, W)], at=[7.55, 3.82, 0], rotate=[0, 0, -14])
    flaps = [grp("lines", [rod("hinge", [.3, .24, -.75], [5.0, .24, -.75], .05, LINE), rod("aileron", [5.0, .16, -.8], [14.6, .16, -2.3], .045, LINE),
                           rod("slat", [4.6, .15, 1.6], [15.0, .15, -1.7], .045, LINE)], at=[-8, 2.55, 0], rotate=[0, 0, 4.8]),
             grp("fairings", [spl(f"f{i}", [(x, y-.1, z+1.0, .1), (x, y-.32, z, .26), (x, y-.18, z-1.0, .07)], G) for i, (x, y, z) in enumerate(((-4.6, 2.86, -1.2), (-.2, 3.22, -1.75), (3.6, 3.55, -2.2)))])]
    ex, ey = -3.4, 1.2
    nac = [lathe("nacelle", [ex, ey, 0], [[.55, -.25], [.9, .4], [1.18, 1.4], [1.2, 2.5], [1.08, 3.2]], W, axis="z"),
           cyl("mouth", [ex, ey, 2.9], .9, 1.3, D, axis="z", mode="sub")]
    lip = [torus("lip", [ex, ey, 3.18], .99, .11, STEEL, axis="z")]
    pylon = [side("pylon", [(-.5, 2.0), (1.7, 2.1), (1.2, 2.95), (-1.2, 2.95)], .34, G, x=ex)]
    nozzle = [lathe("core", [ex, ey, 0], [[.3, -.95], [.52, -.45], [.62, .2]], G, axis="z"), lathe("cone", [ex, ey, 0], [[.04, -1.45], [.28, -.9]], D, axis="z")]
    fan = [ball("spinner", [ex, ey, 2.55], [.55, .55, .8], "#d5d8dc")] + [grp("blades", [grp(f"b{i}", [box("b", [0, .5, 0], [.28, .9, .09], "#777d86", round=.4, rotate=[0, 35, 0])], rotate=[0, 0, i*360/14]) for i in range(14)], at=[ex, ey, 2.35])]
    L = [layer("Aluminium", "aluminium", [*wing_, let, *flaps, *nac, *pylon, *nozzle], finish="painted", hollow=True), layer("Steel", "steel", lip),
         layer("Steel_fan", "steel", fan)]
    return "Airplane wing: a tapered swept wing with flap tracks and a winglet, and a jet engine on a pylon underneath with its fan", L, {"parts": {"fan": part(["Steel_fan"], "spin", [ex, ey, 2.35], [0, 0, 1])}}


@piece("cockpit")
def cockpit():
    # airliner nose section with the flight deck: 3.8 m across, 4.4 m long; open at the back
    W, IN, PAN, D, LINE = "#eceef0", "#8b9199", "#4b5058", "#2f3338", "#b4bac1"
    def skin(d, c): return [body("top", [(-1.6, 1.95, 1.9+d), (-.2, 1.95, 1.86+d), (.9, 1.7, 1.55+d), (1.9, 1.35, 1.0+d), (2.6, 1.2, .55+d)], c)]
    cut = lambda: [bx("back", -3, 3, -1, 6, -6, -1.6, IN, mode="sub"), bx("ground", -3, 3, -2, .06, -6, 6, IN, mode="sub")]
    wins = [(-.92, -.06, 2.28, 3.08, .3, 3.0), (.06, .92, 2.28, 3.08, .3, 3.0), (-3, -1.03, 2.27, 3.02, .28, 1.3), (1.03, 3, 2.27, 3.02, .28, 1.3), (-3, -1.2, 2.3, 2.95, -.45, .18), (1.2, 3, 2.3, 2.95, -.45, .18)]
    holes = lambda g: grp("holes", [bx(f"h{i}", w[0]-g, w[1]+g, w[2]-g, w[3]+g, w[4]-g, w[5]+g, D) for i, w in enumerate(wins)], mode="sub")
    wall = grp("wall", [*skin(0, W), grp("hollow", skin(-.14, IN), mode="sub"), holes(0), *cut()])
    lines = [grp("radome_line", [*skin(.012, LINE), grp("h", skin(-.1, LINE), mode="sub"), bx("slice", -3, 3, -1, 5, 2.16, 2.22, LINE, mode="intersect"), *cut()]),
             grp("frame_line", [*skin(.012, LINE), grp("h", skin(-.1, LINE), mode="sub"), bx("slice", -3, 3, -1, 5, -.75, -.69, LINE, mode="intersect")]),
             grp("rim", [*skin(.02, LINE), grp("h", skin(-.16, LINE), mode="sub"), bx("slice", -3, 3, -1, 5, -1.6, -1.46, LINE, mode="intersect")])]
    glass = [grp("panes", [*skin(-.03, GLASS), grp("h", skin(-.09, GLASS), mode="sub"), grp("clip", [bx(f"c{i}", w[0]-.02, w[1]+.02, w[2]-.02, w[3]+.02, w[4]-.02, w[5]+.02, GLASS) for i, w in enumerate(wins)], mode="intersect")])]
    floor = [grp("floor", [*skin(-.08, IN), bx("slab", -3, 3, .72, .88, -1.6, 1.6, IN, mode="intersect")])]
    panel = [box("board", [0, 1.78, .92], [2.0, .72, .18], PAN, rotate=[-12, 0, 0], round=.25), bx("shroud", -1.05, 1.05, 2.08, 2.2, .72, 1.12, D, round=.5),
             bx("foot", -1.2, 1.2, .85, 1.45, .92, 1.15, PAN, round=.2), bx("pedestal", -.27, .27, .85, 1.45, -.35, .95, PAN, round=.3),
             grp("levers", [rod("l", [.08, 1.4, .2], [.08, 1.7, .08], .04, STEEL), ball("k", [.08, 1.73, .07], [.11, .11, .11], D)], mirror="x"),
             bx("overhead", -.5, .5, 3.3, 3.5, -.6, .3, PAN, round=.2), rod("hang", [0, 3.4, -.2], [0, 3.7, -.2], .08, PAN)]
    dials = [grp("screen", [box(f"s{i}", [x, 1.82, .835], [.34, .3, .04], "#7fb4c4", rotate=[-12, 0, 0], round=.15) for i, x in enumerate((-.75, -.33, .33, .75))]),
             grp("knobs", [cyl("k", [x, 1.54, .77], .05, .08, "#d9dcd8", axis="z", round=.3) for x in (-.12, 0, .12)]),
             grp("switches", [bx("s", x-.07, x+.07, 3.27, 3.33, z-.07, z+.07, "#d9dcd8", round=.4) for x in (-.25, 0, .25) for z in (-.35, .05)])]
    yokes = [grp("yoke", [rod("column", [.55, .86, .45], [.55, 1.4, .35], .05, D), rod("stem", [.55, 1.38, .36], [.55, 1.42, .18], .04, D),
                          bent("horns", [(.34, 1.62, .18), (.34, 1.42, .18), (.76, 1.42, .18), (.76, 1.62, .18)], .042, D, f=.09)], mirror="x")]
    seats = [grp("seat", [rod("post", [.58, .86, -.55], [.58, 1.15, -.55], .1, D), bx("pan", .32, .84, 1.12, 1.3, -.8, -.25, "#4a5878", round=.45),
                          box("backrest", [.58, 1.66, -.84], [.52, .85, .16], "#4a5878", rotate=[-10, 0, 0], round=.45), box("headrest", [.58, 2.18, -.93], [.3, .24, .14], "#4a5878", rotate=[-10, 0, 0], round=.6),
                          rod("neck", [.58, 1.95, -.88], [.58, 2.12, -.92], .05, D)], mirror="x")]
    L = [layer("Aluminium", "aluminium", [wall, *lines], finish="painted", hollow=True), layer("Clear_glass", "clear_glass", glass),
         layer("Plastic", "plastic", [*floor, *panel, *yokes], hollow=True), layer("Glass_screens", "clear_glass", dials), layer("Cloth_seats", "cloth", seats)]
    return "Cockpit: the nose section of an airliner with its windows, open at the back to the flight deck with two seats, two yokes, a panel with four screens and levers", L


# ------------------------------------------------------------------ the swarm of bees
@piece("swarm_of_bees")
def swarm():
    # clustered swarm 5 cm across, 3 cm high; bees 13 mm, built in mm
    YE, BK, FZ, WG, DC = "#d9992c", "#33241a", "#a86f26", "#a8987a", "#2a1c10"
    def bee(n, at, Mx):
        g = lambda m, s: grp(m, s, at=R(at), rotate=list(euler(Mx)))
        abd = lambda d, c: ball("abd", [0, -.1, -3.6], [4.7+2*d, 4.2+2*d, 7.6+2*d], c)
        y = [E("thorax", (0, .3, 1.4), (4.2, 4.0, 3.9), FZ), abd(0, YE)]
        k = [S("cylinder", f"band{i}", [0, -.1, z], [dx, w, dy], BK, rotate=[90, 0, 0], round=.4) for i, (z, dx, dy, w) in enumerate(((-2.0, 4.75, 4.3, .9), (-4.1, 4.95, 4.45, 1.1)))]
        k += [E("tail", (0, -.2, -6.6), (3.5, 3.2, 2.4), BK), E("head", (0, -.1, 4.2), (3.5, 3.0, 2.6), BK)]
        for i, (z0, z1) in enumerate(((2.4, 4.4), (1.3, .7), (.3, -2.8))): k += leg(f"leg{i}", [(.6, -.4, z0), (3.3, -1.6, z1)], .72, FZ if i == 1 else BK, mirror="x")
        w = [grp("wing", [S("cylinder", "oval", [0, 0, -2.8], [2.7, .95, 7.2], WG, round=.6)], at=[1.0, 1.6, 1.0], rotate=[4, -23, 9], mirror="x")]
        e = [E("eye", (1.35, .25, 4.5), (1.35, 2.0, 1.7), "#120c08", mirror="x")]
        return g(n+"y", y), g(n+"k", k), g(n+"w", w), g(n+"e", e)
    rng = np.random.default_rng(7)
    core = [E("heap", (0, 6, 0), (24, 17.5, 24), DC)]
    bees = []
    # rings: count, start angle, radius from the middle, height, how far the back leans outward (from straight up)
    for n, a0, rad_, h, lean in ((11, 0, 16.5, 4.4, 47), (8, 20, 11.0, 10.4, 34), (4, 5, 5.6, 14.3, 20), (1, 0, 0, 16.4, 0)):
        for j in range(n):
            a = math.radians(a0+360*j/n+rng.uniform(-6, 6))
            out = np.array([math.sin(a), 0, math.cos(a)]); e = math.radians(lean)
            up_ = np.array([0, 1.0, 0]); nn = up_*math.cos(e)+out*math.sin(e)
            head = -out*math.cos(e)+up_*math.sin(e)      # heads toward the top of the clump
            yaw = math.radians(rng.uniform(-28, 28) if rad_ else 35)
            head = head*math.cos(yaw)+np.cross(nn, head)*math.sin(yaw)
            Mx = np.column_stack([np.cross(nn, head), nn, head])
            at = out*(rad_+rng.uniform(-.6, .6)); at[1] = h+rng.uniform(-.4, .4)
            bees.append(bee(f"b{len(bees)}", tuple(at), Mx))
    y, k, w, e = (list(q) for q in zip(*bees))
    L = stage([("Felt_heap", "felt", core, {}), ("Felt_yellow", "felt", y, {}), ("Felt_black", "felt", k, {}), ("Silk_wings", "silk", w, dict(rough=.35)), ("Obsidian_eyes", "obsidian", e, {})])
    return "Swarm of honey bees: two dozen striped bees with clear wings packed into a low round clump, heads inward", L


run(__file__)
