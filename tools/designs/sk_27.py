"""Batch 27, scifi_kitbash thermal. Usage: python tools/designs/sk_27.py [type ...]  (writes the next candidate of each).
Fins are always one repeated shape; coolant ports are the sk_17 pipe-standard flange (end())."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, grp, lin, L
from scifi_kit import *
from sk_16 import clean
from sk_17 import end, bend, band
from sk_21 import rrect

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/thermal"
STEP = {"+x": (0, 1), "-x": (0, -1), "+y": (1, 1), "-y": (1, -1), "+z": (2, 1)}


def soft(n, w, h, d, ch, c, at=(0, 0, 0), k=.012, bevel=0, **kw):
    """clip_plate as a casting: every clip and bevel cut is rounded by k; the back face stays flat."""
    s = ch*2**.5
    kids = [box("plate", [0, 0, d/2], [w, h, d], c), box("clip", [w/2, h/2, d/2], [s, s, d*3], c, mode="sub", blend=k, rotate=[0, 0, 45], mirror="xy")]
    if bevel:
        b = bevel*2**.5
        kids += [box("bev_x", [w/2, 0, d], [b, h*2, b], c, mode="sub", blend=k, rotate=[0, 45, 0], mirror="x"),
                 box("bev_y", [0, h/2, d], [w*2, b, b], c, mode="sub", blend=k, rotate=[45, 0, 0], mirror="y")]
    return grp(n, kids, at=at, **kw)


def torus_(n, R, r, axis, c, at): return {"preset": "torus", "name": n, "at": list(at), "major": R, "minor": r, "axis": axis, "color": c}


def port(n, at, d, length=.06, k=.012):
    """Coolant port welded to the body before it in the list: stub with a fillet at the root and at the set's flange (face stays flat)."""
    i, s = STEP[d]
    mid, tip = list(at), list(at)
    mid[i] += s*(length/2-.01); tip[i] += s*length
    return [cyl(n + "_stub", mid, .08, length+.02, HULL, axis="xyz"[i], blend=k), {**end(n, tip, d), "blend": .018}]


def panel(n, kids, depth=.008, **k):
    """One designed panel line: the outline of the union of `kids`."""
    return grp(n, kids, mode="seam", blend=depth, **k)


def layers(hull, frame=(), metal=(), acc=(), rubber=()):
    return [L(n, list(s), r, m) for n, s, r, m in (("Hull", hull, .45, .7), ("Frame", frame, .55, .7), ("Metal", metal, .35, 1), ("Rubber", rubber, .9, 0), ("Accent", acc, .55, .2)) if s]


def cooler_housing():
    cast = grp("housing", [
        soft("flange", 1.0, .96, .07, .13, HULL_D, k=.006),
        soft("shell", .84, .80, .58, .12, HULL, at=(0, 0, .05), k=.045, bevel=.06, blend=.012),
        soft("bezel", .76, .72, .22, .14, HULL_L, at=(0, 0, .61), k=.018, bevel=.05, blend=.01),
        box("mouth", [0, 0, .83], [.54, .50, .24], HULL_D, mode="sub", round=.12, blend=.01),
        box("top_cut", [0, .41, .43], [.46, .05, .24], HULL_D, mode="sub", blend=.006),
        box("side_cut", [-.43, 0, .34], [.06, .46, .40], HULL_D, mode="sub", blend=.006),
        grp("slots", [box("rib", [-.40, 0, .34], [.04, .046, .42], HULL_L, round=.2)], repeat=lin(ny=4, sy=.11), blend=.004),
        panel("side_panel", [rrect("low", 1.2, .46, .07, .14, .50, DARK, at=(0, -.06, 0)), rrect("step", 1.2, .24, .05, .30, .50, DARK, at=(0, .16, 0))]),
        *port("port_a", [.42, .19, .34], "+x"), *port("port_b", [.42, -.19, .34], "+x")])
    hatch = grp("hatch", [box("plate", [0, .39, .43], [.38, .03, .18], HULL_L, round=.14),
                          grp("screws", [cyl("s", [.15, .405, .48], .016, .014, STEEL)], mirror="x")])
    blades = grp("louvres", [grp("row", [box("blade", [0, 0, 0], [.56, .085, .028], HULL, rotate=[-45, 0, 0], round=.14)], repeat=lin(ny=5, sy=.098))], at=[0, 0, .755])
    bolts = [bolt("corner", [.45, .32, .07], r=.026, mirror="xy")]
    latch = [box("latch", [0, .41, .37], [.14, .022, .04], ACCENT, round=.14)]
    return ("Cooling unit, mounts flat on a hull (flange back z=0). One cast housing: soft facetted shell, rolled nose bezel with five deep louvre "
            "blades, ribbed pocket on the left, two welded flanged coolant ports on the right; a screwed service hatch with a latch on top.",
            layers([cast, hatch, blades], (), bolts, latch))


def fins_open():
    fin = grp("fin", [box("plate", [0, 0, .31], [.065, .82, .40], HULL_L, round=.1),
                      box("nose_clip", [0, .41, .51], [.3, .22, .22], HULL_L, mode="sub", blend=.009, rotate=[45, 0, 0], mirror="y"),
                      box("stiffener", [0, 0, .30], [.09, .46, .19], HULL_L, round=.2, blend=.004)])
    manifold = grp("manifold", [cyl("pipe", [0, 0, .14], .08, 1.10, HULL, axis="x"),
                                cyl("shoulder", [.535, 0, .14], .115, .03, HULL, axis="x", round=.1),
                                {**end("flange", [.55, 0, .14], "+x"), "blend": .004}], at=[0, .22, 0], mirror="x")
    # cast end plates stand on the mounting face and carry pipes and rods
    ends = grp("end_plates", [box("plate", [.505, 0, .25], [.055, .84, .50], HULL_D, round=.12),
                              box("clip", [.505, .42, .50], [.3, .24, .24], HULL_D, mode="sub", blend=.009, rotate=[45, 0, 0], mirror="y"),
                              {**torus_("eye", .045, .017, "x", HULL_D, (.505, .452, .27)), "blend": .012}], mirror="x")
    cast = grp("casting", [grp("fins", [fin], repeat=lin(nx=6, sx=.17)), ends, grp("manifolds", [grp("top", [manifold], mirror="y")], blend=.012)])
    ties = [grp("ties", [cyl("rod", [0, .08, .43], .017, 1.11, STEEL, axis="x"),
                         grp("nut", [S("polygon", "hex", [.546, .08, .43], [.068, .03, .068], STEEL, points=6, axis="x")], mirror="x")], mirror="y")]
    bolts = [grp("b", [cyl("bolt", [.54, .07, .05], .024, .022, STEEL, axis="x", round=.25)], mirror="xy")]
    return ("Open cooling fins, mounts flat on a hull (back z=0). Six bare clipped fins on two manifold pipes between two cast end plates with a "
            "shoulder round each flanged port and a lifting eye; two tie rods with nuts clamp the stack.",
            layers([cast], (), [*ties, *bolts]))

def heat_exchanger_box():
    cheeks = grp("cheeks", [box("cheek", [.43, .44, 0], [.14, .76, .56], HULL_L, round=.12),
                            box("cut_top", [.50, .82, 0], [.13, .13, .8], HULL_L, mode="sub", blend=.012, rotate=[0, 0, 45]),
                            box("cut_bot", [.50, .06, 0], [.13, .13, .8], HULL_L, mode="sub", blend=.012, rotate=[0, 0, 45])], mirror="x", blend=.012)
    lugs = grp("lugs", [box("block", [.27, .84, 0], [.13, .17, .42], HULL_D, round=.15),
                        cyl("cradle", [.27, .965, 0], .095, .3, HULL_D, axis="x", mode="sub", blend=.006)], mirror="x", blend=.012)
    feet = box("foot", [.33, .065, 0], [.14, .13, .64], HULL_D, round=.2, mirror="x", blend=.012)
    cast = grp("casing", [box("shell", [0, .44, 0], [.82, .70, .50], HULL, round=.1), cheeks, lugs, feet,
                          box("window", [0, .44, .25], [.62, .50, .46], FRAME, mode="sub", round=.04, blend=.007, mirror="z"),
                          panel("cheek_panel", [box("long", [.43, .44, 0], [.07, .48, .8], HULL_D, round=.2), box("step", [.455, .38, 0], [.06, .18, .8], HULL_D, round=.2)], mirror="x"),
                          *port("port_a", [.50, .60, 0], "+x"), *port("port_b", [.50, .27, 0], "+x")])
    fins = grp("fins", [grp("row", [box("fin", [0, .44, .135], [.032, .52, .22], HULL_L, round=.1)], repeat=lin(nx=7, sx=.088))], mirror="z")
    bottle = [cyl("bottle", [0, .965, 0], .095, .70, HULL_L, axis="x", round=.6),
              cyl("weld", [.12, .965, 0], .099, .018, HULL_L, axis="x", round=.3, blend=.006),
              cyl("valve_neck", [-.37, .965, 0], .032, .06, STEEL, axis="x", round=.15)]
    straps = grp("straps", [cyl("band", [.27, .965, 0], .106, .045, HULL_D, axis="x", round=.1),
                            box("ears", [.27, .922, 0], [.045, .028, .30], HULL_D, round=.2),
                            grp("screw", [cyl("head", [.27, .94, .125], .018, .018, STEEL, round=.25)], mirror="z")], mirror="x")
    bolts = [grp("side", [cyl("bolt", [-.505, .62, .17], .035, .03, STEEL, axis="x", round=.25)], mirror="z"),
             grp("side2", [cyl("bolt", [-.505, .25, .17], .035, .03, STEEL, axis="x", round=.25)], mirror="z")]
    return ("Boxed heat exchanger, stands on y=0. One casting with deep finned windows front and back, clipped end cheeks, long feet and two top "
            "saddles carrying a strapped accumulator bottle; two welded flanged coolant ports on the right.",
            layers([cast, fins, *bottle], (), [straps, *bolts]))

def heatsink_double():
    y = .43
    frames = grp("frames", [soft("plate", .84, .86, .09, .15, HULL, at=(0, y, .13), k=.012, bevel=.02)], mirror="z", blend=.01)
    cast = grp("casting", [box("block", [0, y, 0], [.46, .58, .28], HULL_D), frames,
                           box("foot", [.24, .045, 0], [.18, .09, .46], HULL_D, round=.2, blend=.012, mirror="x"),
                           panel("face_panel", [rrect("main", .76, .76, .10, -.3, .3, DARK, at=(0, y, 0)), rrect("ears", .80, .34, .04, -.3, .3, DARK, at=(0, y, 0))]),
                           *port("port_a", [.23, y+.17, 0], "+x", .22), *port("port_b", [.23, y-.17, 0], "+x", .22)])
    core = grp("plates", [box("fin", [0, y, 0], [.64, .032, .27], HULL_L)], repeat=lin(ny=7, sy=.092))
    outer = grp("outer", [grp("block", [box("base", [0, y, .24], [.68, .66, .06], HULL_D, round=.1),
                                        grp("row", [box("fin", [0, y, .34], [.042, .70, .18], HULL_L)], repeat=lin(nx=7, sx=.105)),
                                        box("chamfer", [0, y+.35, .43], [1, .12, .12], HULL_L, mode="sub", blend=.007, rotate=[45, 0, 0]),
                                        box("chamfer2", [0, y-.35, .43], [1, .12, .12], HULL_L, mode="sub", blend=.007, rotate=[45, 0, 0])])], mirror="z")
    bolts = [grp("face", [bolt("corner", [.33, y+.36, .22], r=.026, mirror="x"), bolt("corner2", [.33, y-.36, .22], r=.026, mirror="x")])]
    return ("Double finned heat sink, stands on y=0. Two soft clipped plate frames cast with their core and feet, level fins between them and a "
            "block of upright fins on each outer face, front to back. Two welded flanged coolant ports out of the core on the right.",
            layers([cast, core, outer], (), bolts))


def radiator_block():
    z = .20
    def tank(n, y): return grp(n, [cyl("drum", [0, y, z], .15, .84, HULL, axis="x", round=.14),
                                  cyl("cap", [.42, y, z], .165, .09, HULL_L, axis="x", round=.14, blend=.007, mirror="x")], blend=.015)
    cast = grp("casting", [box("back", [0, 0, .07], [.78, .60, .08], HULL_D), tank("tank", .36), tank("tank_low", -.36),
                           box("ear", [.33, .36, .04], [.13, .19, .08], HULL_D, round=.2, blend=.01, mirror="xy"),
                           cyl("groove", [.25, .36, z], .3, .016, DARK, axis="x", mode="seam", blend=.008),
                           *port("port_a", [-.21, .49, z], "+y", .07, .012), *port("port_b", [.10, .49, z], "+y", .07, .012),
                           cyl("boss", [.475, .36, z], .08, .04, HULL_L, axis="x", round=.2, blend=.007),
                           cyl("boss2", [.475, -.36, z], .08, .04, HULL_L, axis="x", round=.2, blend=.007)])
    fins = grp("fins", [box("fin", [0, 0, .21], [.036, .52, .30], HULL_L, round=.1)], repeat=lin(nx=8, sx=.102))
    pipe = grp("return", [cyl("top", [.49, .36, z], .055, .04, BRONZE, axis="x"), cyl("low", [.49, -.36, z], .055, .04, BRONZE, axis="x"),
                          cyl("down", [.60, 0, z], .055, .53, BRONZE, axis="y"),
                          *[grp(f"elbow{i}", [{"preset": "torus", "name": "ring", "at": [0, 0, 0], "major": .10, "minor": .055, "axis": "z", "color": BRONZE},
                                              box("q", [.1, s*.1, 0], [.2, .2, .2], BRONZE, mode="intersect")], at=[.50, s*.26, z]) for i, s in enumerate((1, -1))],
                          cyl("gland", [.50, .36, z], .075, .035, BRONZE, axis="x", round=.14, blend=.006), cyl("gland2", [.50, -.36, z], .075, .035, BRONZE, axis="x", round=.14, blend=.006)])
    return ("Radiator block, mounts flat on a hull (back z=0). Cast end tanks, back plate and ears in one piece, a row of eight deep fins between "
            "the tanks, two welded flanged pipe stubs on top and a bent return pipe down the right side.",
            layers([cast, fins], (), [pipe]))


def radiator_flat():
    cast = grp("frame", [rrect("outer", 1.42, .92, .16, 0, .16, HULL),
                         rrect("bay", .58, .72, .08, .02, .24, HULL_D, at=(.34, 0, 0), mode="sub", blend=.012, mirror="x"),
                         box("clip", [-.70, .24, .07], [.06, .15, .11], HULL_D, round=.14, blend=.007, mirror="y"),
                         panel("line", [rrect("main", 1.30, .80, .12, .12, .22, DARK), rrect("step", .36, .86, .025, .12, .22, DARK)]),
                         *port("port_a", [.70, .19, .14], "+x", .025, .012), *port("port_b", [.70, -.19, .14], "+x", .025, .012)])
    slats = grp("bays", [grp("bay", [grp("row", [box("slat", [0, 0, .075], [.036, .74, .11], HULL_L, round=.1)], repeat=lin(nx=6, sx=.092))], at=[.34, 0, 0])], mirror="x")
    rail = grp("rails", [box("rail", [0, 0, .075], [1.30, .04, .05], HULL_D)])
    bolts = [bolt("corner", [.645, .40, .16], r=.022, mirror="xy")]
    return ("Flat radiator, mounts flat on a hull (back z=0). Thin cast rounded frame with a stepped parting line, two bays of upright slats tied by a "
            "level rail, moulded hook lugs on the left, two welded flanged coolant ports on the right.",
            layers([cast, slats, rail], (), bolts))


def radiator_slim():
    corners = grp("corners", [box("block", [.26, .53, .10], [.20, .20, .20], HULL_L, round=.14),
                              box("clip", [.36, .63, .10], [.11, .11, .5], HULL_L, mode="sub", blend=.012, rotate=[0, 0, 45]),
                              box("face", [.26, .53, .205], [.10, .10, .05], HULL_D, mode="sub", round=.2, blend=.004)], mirror="xy", blend=.01)
    header = grp("header", [cyl("drum", [0, .50, .105], .10, .46, HULL, axis="x", round=.45)], mirror="y", blend=.012)
    cast = grp("frame", [box("outer", [0, 0, .07], [.60, 1.16, .14], HULL, round=.08),
                         box("window", [0, 0, .12], [.44, .92, .2], HULL_D, mode="sub", round=.04, blend=.007), header, corners,
                         *port("top", [0, .57, .14], "+y", .045), *port("bottom", [0, -.57, .14], "-y", .045)])
    fins = grp("fins", [box("fin", [0, 0, .08], [.46, .034, .11], HULL_L)], repeat=lin(ny=8, sy=.096))
    spine = box("spine", [0, 0, .075], [.05, .80, .11], HULL_D, round=.14)
    # over-centre toggle latch on each side: base, pivot, lever, draw bar, keeper hook
    latch = grp("latches", [box("base", [.315, -.13, .08], [.04, .10, .11], HULL_D, round=.1),
                            box("keeper", [.32, .14, .08], [.05, .05, .11], HULL_D, round=.1),
                            cyl("pivot", [.34, -.13, .09], .022, .13, STEEL, axis="z", round=.2),
                            grp("bale", [cyl("side", [.348, -.005, .128], .011, .27, STEEL, round=.3),
                                         cyl("side2", [.348, -.005, .052], .011, .27, STEEL, round=.3)]),
                            cyl("hook", [.34, .13, .09], .014, .10, STEEL, axis="z", round=.3)], mirror="x")
    lever = [box("lever", [.365, -.075, .09], [.028, .15, .055], ACCENT, round=.4, mirror="x")]
    bolts = [bolt("corner", [.26, .53, .18], r=.028, mirror="xy")]
    return ("Slim upright radiator, mounts flat on a hull (back z=0). One cast frame with soft header tanks top and bottom carrying the flanged "
            "ports, heavy corner blocks, level fins on a spine and an over-centre toggle latch on each side.",
            layers([cast, fins, spine], (), [latch, *bolts], lever))

def radiator_vent_finned():
    cast = grp("casing", [box("core", [0, 0, .21], [.52, .46, .42], HULL_D),
                          box("back_plate", [0, 0, .0175], [.70, .56, .035], HULL_D, round=.12, blend=.008),
                          rrect("bezel", 1.16, .84, .18, .36, .56, HULL_L, blend=.006),
                          rrect("mouth", .96, .64, .11, .41, .66, HULL_D, mode="sub", blend=.012),
                          panel("line", [rrect("main", 1.06, .74, .13, .50, .62, DARK), rrect("step", .34, .79, .025, .50, .62, DARK)]),
                          box("parting", [0, 0, .45], [1.4, 1.1, .016], DARK, mode="seam", blend=.008)])
    plates = grp("plates", [grp("plate", [box("fin", [0, 0, .19], [.96, .66, .036], HULL, round=.1),
                                          box("clip", [.48, .33, .19], [.17, .17, .1], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy")])], repeat=lin(nz=4, sz=.092))
    pipes = grp("pipes", [cyl("drop", [.37, -.31, .15], .08, .14, HULL, round=.05),
                          bend("elbow", .10, "x", [.37, -.24, .25], [-.1, 0, -.2], [.1, .2, 0]),
                          cyl("through", [.37, -.14, .315], .08, .13, HULL, axis="z"),
                          {**end("flange", [.37, -.38, .15], "-y"), "blend": .004}], mirror="x")
    blades = grp("louvres", [grp("row", [box("blade", [0, 0, 0], [.98, .10, .03], HULL, rotate=[-40, 0, 0], round=.14)], repeat=lin(ny=5, sy=.125))], at=[0, 0, .48])
    studs = [grp("studs", [cyl("stud", [.27, .21, -.02], .022, .05, STEEL, axis="z", round=.2)], mirror="xy")]
    bolts = [bolt("corner", [.50, .34, .56], r=.022, mirror="xy")]
    return ("Louvred cooler, mounts on a hull (back plate on z=0, four studs into it). Moulded bezel with five deep louvres, a narrow core, four "
            "clipped cooling plates carried by two through pipes that elbow down into flanged ports.",
            layers([cast, plates, pipes, blades], (), [*studs, *bolts]))

def radiator_wings():
    y = .72
    mitres = [box(f"mitre{i}", [x, my, 0], [.011, .12, .3], DARK, mode="seam", blend=.006, rotate=[0, 0, a])
              for i, (x, my, a) in enumerate(((.22, 1.215, 45), (1.10, 1.215, -45), (.22, .225, -45), (1.10, .225, 45)))]
    leaf = grp("leaf", [grp("frame", [box("outer", [.66, y, 0], [.94, 1.06, .09], HULL, round=.04),
                                      box("bay", [.45, y, 0], [.37, .91, .4], HULL, mode="sub", blend=.004),
                                      box("bay2", [.87, y, 0], [.37, .91, .4], HULL, mode="sub", blend=.004), *mitres]),
                        grp("bays", [grp("row", [box("blade", [0, 0, 0], [.39, .085, .024], HULL_L, rotate=[-40, 0, 0])], repeat=lin(ny=8, sy=.114))],
                            at=[.66, y, 0], repeat=lin(nx=2, sx=.42)),
                        cyl("barrel", [.17, y, 0], .036, .94, STEEL, round=.15),
                        grp("hinge", [cyl("knuckle", [.17, 0, 0], .05, .11, HULL_D, round=.15),
                                      box("arm", [.11, 0, 0], [.12, .08, .05], HULL_D, round=.14)], at=[0, y, 0], repeat=lin(ny=2, sy=.66))])
    leaves = grp("leaves", [grp("swept", [leaf], rotate=[0, -16, 0])], mirror="x")
    rod = lambda n, a, b, r, c: {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, "blend": 0}
    ram = grp("rams", [box("clevis", [.085, .90, .10], [.05, .08, .06], HULL_D, round=.14),
                       rod("cylinder", [.09, .90, .115], [.37, .90, .18], .032, HULL_D),
                       rod("rod", [.36, .90, .178], [.62, .90, .245], .016, STEEL),
                       box("eye", [.62, .90, .235], [.05, .075, .06], HULL_D, round=.14)], mirror="x")
    hose = grp("hoses", [grp("loop", [torus_("ring", .09, .027, "y", RUBBER, (0, 0, 0)), box("half", [0, 0, .08], [.3, .1, .16], RUBBER, mode="intersect")], at=[.15, .55, .10])], mirror="x")
    glands = grp("glands", [cyl("gland", [.06, .55, .095], .038, .035, STEEL, axis="z", round=.2),
                            cyl("gland2", [.24, .55, .11], .038, .035, STEEL, axis="z", round=.2)], mirror="x")
    post = grp("post", [box("foot", [0, .035, 0], [.52, .07, .40], HULL_D, round=.14),
                        box("plinth", [0, .09, 0], [.28, .09, .27], HULL_D, round=.14, blend=.012),
                        box("shaft", [0, .68, 0], [.17, 1.30, .17], HULL_D, round=.14, blend=.012),
                        cyl("cap", [0, 1.36, 0], .105, .09, HULL_L, round=.5, blend=.012),
                        *port("port_a", [0, .29, .08], "+z", .08), *port("port_b", [0, 1.11, .08], "+z", .08)])
    return ("Folding radiator, stands on y=0. A one-piece cast post and foot with a cast cap and two flanged coolant ports carries two "
            "louvred leaves with mitred frames on hinge barrels, each pushed out by a ram and fed by a hose across the hinge.",
            layers([post, leaves], (), [ram, glands], rubber=[hose]))

TYPES = (cooler_housing, fins_open, heat_exchanger_box, heatsink_double, radiator_block, radiator_flat, radiator_slim, radiator_vent_finned, radiator_wings)

if __name__ == "__main__":
    types = {f.__name__: f for f in TYPES}
    for t in sys.argv[1:] or types:
        d = DIR / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, ls = types[t]()
        json.dump(clean({"about": about, "layers": ls}), open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
