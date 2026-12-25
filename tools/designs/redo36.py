"""REDO 36: washing machine, headphones, hair dryer, stop sign, street lamp, table lamp;
dartboard, soccer ball, volleyball, xylophone, banjo, tissue box.
Usage: python tools/designs/redo36.py name ...   (writes the candidate; no name: all)
Designed in cm inside one group of size .01 per layer."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, grp, ball, rad, lin
from he01 import R, euler
from people import basis, V, unit, spl
from redo15 import el, sub, lay, lathe_y
from redo26 import halfspace
from redo32 import rod, torus, turned

P = "everyday/props/"
DIRS = {n: P+d+"/"+n for d, ns in (("household", "washing_machine hair_dryer tissue_box"), ("tech", "headphones"), ("garden", "stop_sign street_lamp"),
        ("lighting", "table_lamp"), ("toys", "dartboard soccer_ball volleyball"), ("instruments", "xylophone banjo")) for n in ns.split()}
CAND = {n: "c02" for n in DIRS}
OUT = {}
def piece(f): OUT[f.__name__] = f; return f


def tags(n, layers, parts=None, hollow=()):
    m = json.loads((ROOT/DIRS[n]/"meta.json").read_text(encoding="utf-8"))["tags"]
    t = {k: m[k] for k in ("schema", "is", "aka", "setting", "mount") if k in m}
    t["layers"] = {k: {"material": v, **({"hollow": True} if k in hollow else {})} for k, v in layers.items()}
    if parts: t["parts"] = parts
    return t


def zc(n, at, r, h, c, **k): return cyl(n, at, r, h, c, axis="z", **k)
def xc(n, at, r, h, c, **k): return cyl(n, at, r, h, c, axis="x", **k)
def ring_z(n, at, ro, ri, h, c, **k): return grp(n, [zc("o", [0, 0, 0], ro, h, c), zc("i", [0, 0, 0], ri, h+2, c, mode="sub")], at=R(at), **k)


# ================================================================ washing machine
@piece
def washing_machine():
    W, W2, DK, GR, CH, RB, BLUE = "#f3f5f6", "#d5dade", "#2f353c", "#8d969e", "#c3cad1", "#565d66", "#3f8fd6"
    DY = 40.0
    body = [box("cabinet", [0, 44, -1], [60, 82, 56], W, round=.06),
            box("top_line", [0, 85, -1], [70, 6.4, 70], W2, mode="seam", blend=.6),
            box("panel_line", [0, 79, 27], [64, 22, 5], W2, mode="seam", blend=.6),
            box("plinth_line", [0, 6, 27], [56, 14, 4], W2, mode="seam", blend=.6),
            box("filter_flap", [19, 9, 27], [12, 6.5, 3], W2, mode="seam", blend=.45),
            zc("drum_well", [0, DY, 28], 18.2, 52, DK, mode="sub"),
            ring_z("front_bezel", (0, DY, 27), 21.5, 18.2, 1.4, W2),
            box("drawer_slot", [-18, 76.5, 27], [17.4, 9.4, 26], DK, mode="sub"),
            grp("side_ribs", [box("rib", [30.2, 38, z], [1.4, 56, 2.6], W2, mode="sub", round=.3) for z in (-14, -1, 12)], mirror="x", mode="sub"),
            box("back_recess", [0, 45, -29], [50, 66, 2.4], W2, mode="sub"),
            grp("vents", [box("slot", [0, y, -28], [20, 1.4, 2], DK, mode="sub") for y in (20, 24, 28)], mode="sub"),
            grp("screws", [zc("s", [x, y, -27.9], 1.1, 1.2, GR, round=.3) for x in (-22, 22) for y in (15, 75)]),
            grp("hinge_leaves", [box("leaf", [-21.5, DY+y, 27.6], [4, 6, 2.2], CH, round=.25) for y in (-10, 10)]),
            box("latch_slot", [20.2, DY, 27.4], [2.2, 5, 1.6], DK)]
    # open door, hinged on the left
    pv = V(-23, DY, 29.6)
    ring = [turned("frame", (23, 0, 0), (0, 0, 1), [(22.0, 0), (22.0, 2.2), (20.8, 4.0), (18.6, 4.9), (16.2, 5.0)], W),
            zc("bore", [23, 0, 2], 14.3, 14, CH, mode="sub"),
            torus("trim", (23, 0, 4.0), 15.3, 1.0, CH, (0, 0, 1), 36),
            torus("edge_line", (23, 0, 2.2), 22.0, .35, W2, (0, 0, 1), 36),
            box("pull", [44, 0, 2.2], [3.6, 10, 3.6], CH, round=.35),
            box("pull_dip", [43.6, 0, 4.6], [1.6, 7, 3], GR, round=.3, mode="sub"),
            box("latch_hook", [42, 0, -1.4], [2, 3.4, 3.4], GR, round=.2),
            grp("knuckles", [cyl("k", [0, y, .6], 1.6, 6, CH, round=.2) for y in (-10, 10)]),
            grp("arms", [box("a", [2.4, y, 1.2], [6, 5, 2.4], CH, round=.2) for y in (-10, 10)])]
    glass = [turned("bowl", (23, 0, 2.6), (0, 0, -1), [(14.8, 0), (14.6, 1.6), (13.0, 4.4), (10.0, 6.4), (5.0, 7.6), (0, 7.9)], "#a9d4ec"),
             turned("hollow", (23, 0, 3.6), (0, 0, -1), [(13.6, 0), (13.4, 2.0), (11.6, 4.6), (8.6, 6.4), (4.0, 7.5), (0, 7.7)], "#8fc0dd", mode="sub"),
             grp("glint", [spl("g", [(23+10.5*math.cos(a), 10.5*math.sin(a), 2.8-6.4, .55) for a in np.radians((105, 125, 145, 165))], "#e8f6ff")]) ]
    door = [grp("swung", ring, at=R(pv), rotate=[0, -108, 0])]
    gl = [grp("swung", glass[:2], at=R(pv), rotate=[0, -108, 0])]
    # drum: perforated steel tub with three lifters
    D, H = "#c4ccd3", "#3a4148"
    drum = [zc("tub", [0, DY, 15], 17.2, 22, D, round=.04), zc("inside", [0, DY, 21], 15.6, 29, "#aab3bb", mode="sub"),
            torus("lip", (0, DY, 25.6), 16.4, .9, D, (0, 0, 1), 36)]
    for i in range(8):
        a = math.radians(i*22.5+11)
        for j, z in enumerate((11.5, 16.5, 21.5)):
            a2 = a+(.19 if j % 2 else 0)
            d = V(math.cos(a2), math.sin(a2), 0)
            drum.append(rod(f"hole{i}_{j}", V(0, DY, z)-d*19, V(0, DY, z)+d*19, 1.05, H, mode="sub"))
    for n, (r, m) in enumerate(((4.5, 6), (9.0, 12), (12.8, 16))):
        for i in range(m):
            a = 2*math.pi*(i+.5*n)/m
            drum.append(zc(f"back{n}_{i}", [r*math.cos(a), DY+r*math.sin(a), 6.4], 1.0, 2.4, H, mode="sub"))
    drum += [zc("hub", [0, DY, 6.6], 2.4, 2.0, D, round=.4)]
    for i, a in enumerate((90, 210, 330)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        drum.append(box(f"lifter{i}", [14.6*c, DY+14.6*s, 15], [3.2, 3.6, 17], "#dde3e8", round=.5, rotate=[0, 0, a]))
    gasket = [torus("seal", (0, DY, 27.6), 17.8, 1.35, RB, (0, 0, 1), 36), torus("seal2", (0, DY, 26.2), 17.6, 1.0, "#454b53", (0, 0, 1), 36)]
    rubber = gasket + [grp("feet", [cyl("f", [x, 1.8, z], 3.2, 3.6, DK, round=.15) for x in (-24, 24) for z in (-23, 19)])]
    def hose(n, pts, r, c):
        out = [spl(n, [(*p, r) for p in pts], c)]
        a = V(pts[0]);
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            p, q = V(p), V(q)
            for j in range(int(np.linalg.norm(q-p)//4)):
                out.append(torus(f"{n}_rib{i}_{j}", p+(q-p)*(j+.5)/int(np.linalg.norm(q-p)//4), r, .38, c, q-p, 12))
        return out
    rubber += hose("drain", [(-17, 14, -28), (-18, 20, -31.6), (-19, 40, -31.6), (-20, 62, -31.6), (-17, 68, -29.5), (-15, 66, -28)], 1.7, "#8a929a")
    rubber += [spl("inlet", [(17, 72, -28, 1.4), (18.5, 70, -31.4, 1.4), (20, 56, -31.6, 1.4), (20, 34, -31.6, 1.4), (23, 22, -31.2, 1.4), (26, 24, -28.4, 1.4)], BLUE),
               spl("flex", [(6, 34, -28.4, .7), (7, 30, -30.4, .7), (8, 10, -30.4, .7), (9, 1, -30.6, .7), (16, .9, -31, .7), (24, .9, -30, .7)], DK),
               box("plug", [26, 1.9, -29.6], [4, 3.8, 3.8], DK, round=.3)]
    body += [zc("inlet_nut", [17, 72, -28.4], 2.4, 2.6, CH, round=.2), zc("drain_boss", [-17, 14, -28.4], 2.8, 2.4, W2, round=.2),
             zc("cable_gland", [6, 34, -28.2], 1.6, 2.0, GR, round=.2)]
    drawer = [box("front", [-18, 76.5, 27.4], [16.6, 8.6, 2.6], W, round=.18),
              box("grip", [-18, 72.4, 29.4], [12, 3.4, 3], GR, round=.4, mode="sub"),
              box("tray", [-18, 76, 18], [15.4, 6.4, 18], W2, round=.05),
              box("bay1", [-21.6, 79, 17], [6.4, 4, 13], BLUE, mode="sub"), box("bay2", [-14.4, 79, 17], [6.4, 4, 13], GR, mode="sub")]
    dial = [zc("skirt", [2, 76.5, 27.6], 5.4, 2.0, CH, round=.2), zc("knob", [2, 76.5, 29.6], 4.1, 3.0, W, round=.25),
            box("grip", [2, 76.5, 31.2], [1.6, 7.4, 1.6], W2, round=.4), box("mark", [2, 79.6, 32.1], [.9, 1.9, .7], DK)]
    plastic = [box("display_frame", [18, 78.3, 27.1], [15, 6.6, 1.6], CH, round=.2), box("display", [18, 78.3, 27.7], [13, 4.8, 1.0], "#1f3b46", round=.1),
               grp("segments", [box("seg", [18+x, 78.3, 28.3], [1.3, 2.4, .5], "#7fe0e8") for x in (-3.6, -1.4, 2.0, 4.2)]),
               grp("buttons", [zc("b", [x, 72, 27.2], 1.7, 1.8, BLUE if x > 22 else CH, round=.4) for x in (11.5, 16, 20.5, 25)]),
               grp("dots", [zc("d", [2+8.0*math.sin(a), 76.5+6.6*math.cos(a), 27], .7, .8, GR) for a in np.radians((-105, -70, -35, 0, 35, 70, 105))])]
    parts = {"door": {"layers": ["Steel_door", "Clear_glass_door"], "joint": "hinge", "pivot": R(pv*.01), "axis": [0, 1, 0]},
             "drum": {"layers": ["Steel_drum"], "joint": "spin", "pivot": [0, .4, .15], "axis": [0, 0, 1]},
             "drawer": {"layers": ["Plastic_drawer"], "joint": "slide", "pivot": [-.18, .765, .274], "axis": [0, 0, 1]},
             "dial": {"layers": ["Plastic_dial"], "joint": "spin", "pivot": [.02, .765, .29], "axis": [0, 0, 1]}}
    return ("Front-loading washing machine: white cabinet with worktop, panel, plinth and filter-flap seams, pressed side ribs, a deep perforated steel drum with three lifters "
            "behind a rubber gasket, the round door standing open on its two hinges with a bowl of glass and latch, detergent drawer, programme dial, display, buttons, "
            "rubber feet, and drain hose, inlet hose and cable on the back."), \
        tags("washing_machine", {"Steel": "steel", "Steel_door": "steel", "Clear_glass_door": "clear_glass", "Steel_drum": "steel", "Rubber": "rubber",
                                 "Plastic": "plastic", "Plastic_drawer": "plastic", "Plastic_dial": "plastic"}, parts, hollow=("Steel",)), \
        [lay("Steel", body, .35), lay("Steel_door", door, .3), lay("Clear_glass_door", gl, .08), lay("Steel_drum", drum, .3, .6),
         lay("Rubber", rubber, .75), lay("Plastic", plastic, .3), lay("Plastic_drawer", drawer, .35), lay("Plastic_dial", dial, .3)]


# ================================================================ headphones
@piece
def headphones():
    LE, LE2, CUSH, ST, PL, PL2, AL, AL2 = "#343942", "#262a31", "#454b55", "#aab2bc", "#3b424c", "#565f6b", "#c3cad2", "#8d959f"
    CY = 11.0
    def oval(n, x, ry, rz, t, c, m=24):
        pts = [(x, ry*math.cos(2*math.pi*i/m), rz*math.sin(2*math.pi*i/m), t) for i in range(m+1)]
        return grp(n, [spl(f"a{j}", pts[j*m//3:(j+1)*m//3+1], c) for j in range(3)])
    def disc(n, x0, x1, ry, rz, c, **k):
        return grp(n, [el("round", (0, 0, 0), (60, 2*ry, 2*rz), c), box("slab", [(x0+x1)/2, 0, 0], [x1-x0, 30, 30], c, mode="intersect")], **k)
    place = lambda kids: grp("right", [grp("cup", kids, at=[8.1, 5.45, 0], rotate=[0, 24, 0])], mirror="x")
    shell = [grp("dome", [el("e", (0, 0, 0), (6.4, 10.9, 8.8), PL), box("keep", [1.9, 0, 0], [3.2, 14, 12], PL, mode="intersect")]),
             disc("collar", -.9, .5, 5.0, 4.0, PL2),
             el("cap", (3.0, 0, 0), (1.3, 5.2, 4.0), PL2),
             torus("cap_line", (3.45, 0, 0), 1.35, .22, AL2, (1, 0, 0))]
    trim = [oval("trim", 1.9, 4.35, 3.5, .32, AL),
            grp("fork", [spl("arm", [(1.6, 0, 4.55, .55), (2.1, 3.0, 4.35, .55), (2.4, 5.4, 2.7, .6), (2.45, 6.5, 0, .65),
                                     (2.4, 5.4, -2.7, .6), (2.1, 3.0, -4.35, .55), (1.6, 0, -4.55, .55)], AL)]),
            grp("pivots", [zc("p", [1.3, 0, z], 1.05, 1.3, AL2, round=.3) for z in (-4.35, 4.35)]),
            grp("studs", [zc("s", [1.3, 0, z], .5, .5, PL, round=.4) for z in (-5.1, 5.1)]),
            box("neck", [2.4, 7.2, 0], [1.5, 1.8, 2.0], AL2, round=.3)]
    pad = [oval("pad", -2.1, 3.75, 2.85, 1.55, LE2), oval("pad_back", -1.0, 3.8, 2.9, 1.25, LE2),
           disc("cloth", -1.2, -.3, 3.4, 2.5, "#6a717d"),
           oval("stitch", -.95, 4.95, 4.05, .2, ST)]
    def arc(a): return V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
    band = [grp("band", [zc("o", [0, CY, 0], 10.85, 3.0, LE, round=.35), zc("i", [0, CY, 0], 9.45, 5, LE, mode="sub"),
                         box("upper", [0, CY+13.2, 0], [30, 20, 8], LE, mode="intersect")]),
            spl("cushion", [(*(V(0, CY, 0)+arc(a)*9.25), r) for a, r in zip((40, 52, 70, 90, 110, 128, 140), (.55, 1.0, 1.15, 1.15, 1.15, 1.0, .55))], CUSH)]
    for i in range(29):
        a = 26+i*128/28
        for z in (-1.52, 1.52):
            p = V(0, CY, z)+arc(a)*10.45
            band.append(box(f"st{i}_{int(z > 0)}", R(p), [.18, .5, .18], ST, rotate=[0, 0, a]))
    for a in (48, 132):
        band.append(box(f"seam{a}", R(V(0, CY, 0)+arc(a)*9.6), [4, .25, 5], ST, rotate=[0, 0, a], mode="seam", blend=.25))
    slider = grp("sliders", [box("bar", [10.0, 12.9, -.55], [.9, 3.4, 1.9], AL, round=.2),
                             grp("notches", [box("n", [10.5, y, -.55], [.3, .25, 2.2], AL2) for y in (11.9, 12.6, 13.3)]),
                             box("housing", [9.85, 14.6, -.2], [1.9, 2.6, 3.4], AL2, round=.3, rotate=[0, 0, 12])], mirror="x")
    leather = band+[place(pad)]
    return ("Over-ear headphones standing on their cups: stitched leather band with a soft cushion under it, sliding notched yokes, forked arms on pivot screws, "
            "oval cups with trim rings turned a little inwards, and thick hollow pads over a cloth driver face."), \
        tags("headphones", {"Plastic": "plastic", "Leather": "leather", "Aluminium": "aluminium"}), \
        [lay("Plastic", [place(shell)], .4), lay("Leather", leather, .7), lay("Aluminium", [place(trim), slider], .3, .5)]


# ================================================================ hair dryer
@piece
def hair_dryer():
    PK, PK2, PK3, DK, DK2, SV = "#f4699f", "#d94e86", "#ff93bc", "#33363d", "#1d1f24", "#d5dae0"
    Y = 19.5
    body = [turned("barrel", (-6.6, Y, 0), (1, 0, 0), [(3.55, 0), (3.85, 2), (4.35, 6), (4.75, 10), (4.8, 12.8), (4.45, 15), (3.55, 16.4)], PK),
            zc("vent_dummy", [3, Y, 0], .5, .5, PK),
            spl("grip_front", [(1.6, 17.0, 0, 2.3), (2.2, 13.0, 0, 1.85), (3.6, 8.6, 0, 1.7), (4.8, 4.8, 0, 1.75)], PK, 1.0),
            spl("grip_back", [(4.0, 17.0, 0, 2.3), (3.7, 13.0, 0, 1.9), (4.8, 8.6, 0, 1.75), (5.8, 4.8, 0, 1.75)], PK, 1.0),
            box("foot_trim", [6, 2.6, 0], [10, 2.0, 8], PK, mode="sub", rotate=[0, 0, 14]),
            torus("seam_front", (-4.4, Y, 0), 4.05, .2, PK2, (1, 0, 0), 30),
            torus("seam_back", (6.6, Y, 0), 4.78, .25, PK2, (1, 0, 0), 30),
            box("parting", [1, Y, 0], [20, 13, .1], PK2, mode="seam", blend=.18),
            xc("intake", [9.9, Y, 0], 3.05, 2.4, DK2, mode="sub"),
            grp("vents", [box("slot", [x, Y, 4.75], [.55, h, 1.6], DK2, round=.4, mode="sub", rotate=[0, 0, -12]) for x, h in ((3.2, 3.6), (4.5, 4.2), (5.8, 3.6))], mirror="z", mode="sub")]
    steel = [torus("collar", (-6.2, Y, 0), 3.55, .45, SV, (1, 0, 0), 30), torus("back_ring", (9.7, Y, 0), 3.3, .42, SV, (1, 0, 0), 30)]
    dark = [torus("g1", (9.55, Y, 0), 1.25, .28, DK, (1, 0, 0), 18), torus("g2", (9.55, Y, 0), 2.3, .28, DK, (1, 0, 0), 24),
            grp("spokes", [box("s", [9.4, Y, 0], [.5, 6.4, .45], DK, rotate=[a, 0, 0]) for a in (0, 45, 90, 135)]),
            xc("hub", [9.6, Y, 0], .8, .8, SV, round=.5),
            # buttons on the inner side of the grip, slide switch on the flank
            grp("buttons", [el("blue", (.25, 12.9, 0), (1.5, 2.0, 1.9), "#4c8fe0"), el("lower", (1.3, 10.0, 0), (1.5, 2.0, 1.9), DK)]),
            box("switch_bed", [3.6, 11.4, 1.75], [1.7, 4.4, .8], DK, round=.4, rotate=[0, 0, 12]),
            box("switch", [3.8, 12.2, 2.25], [1.3, 1.6, .8], SV, round=.3, rotate=[0, 0, 12])]
    # flat nozzle, comes off
    def plane(n, sgn):
        a, b = V(-6.4, Y+sgn*3.7, 0), V(-12.6, Y+sgn*1.15, 0)
        d = unit(b-a); nr = V(-d[1], d[0], 0)
        if nr[1]*sgn < 0: nr = -nr
        return halfspace(n, a, nr, DK, 40)
    nozzle = [turned("cone", (-6.4, Y, 0), (-1, 0, 0), [(3.6, 0), (3.6, 1.2), (3.45, 3), (4.0, 6.2)], DK), plane("top", 1), plane("bottom", -1),
              box("slit", [-12.6, Y, 0], [5, 1.05, 6.6], DK2, round=.45, mode="sub")]
    nozzle_band = torus("nozzle_band", (-7.0, Y, 0), 3.6, .28, DK, (1, 0, 0), 30)
    cord_dir = V(.3, -1, 0)
    rubber = [turned("relief", (5.3, 4.7, 0), cord_dir, [(1.7, 0), (1.5, .6), (1.0, 2.0), (.75, 3.2)], DK),
              grp("ribs", [torus(f"r{i}", V(5.3, 4.7, 0)+unit(cord_dir)*h, r, .28, DK, cord_dir, 15) for i, (h, r) in enumerate(((.7, 1.45), (1.6, 1.15), (2.4, .95)))]),
              spl("cord", [(*p, .5) for p in ((6.1, 2.0, 0), (6.5, .8, 0), (8.2, .5, -.2), (10.2, .5, -2.4), (9.6, .5, -5.2), (6.4, .5, -6.6), (2.4, .5, -6.0), (-1.2, .5, -6.4))], DK),
              grp("plug", [xc("body", [-2.6, 1.2, -6.4], 1.2, 3.0, DK, round=.3), grp("pins", [xc("p", [-4.6, 1.2, -6.4+z], .3, 1.8, SV) for z in (-.6, .6)])]),
              torus("hang_loop", (7.6, 2.6, 0), 1.3, .32, DK, (0, 0, 1), 15)]
    parts = {"nozzle": {"layers": ["Plastic_nozzle"], "joint": "loose"}}
    return ("Hair dryer: rounded pink barrel flowing into an oval grip, parting line and vent slots, steel collar and rear ring round a ring grille, flat slit nozzle that lifts off, "
            "buttons and a slide switch, ribbed cord grip with hanging loop, and the cord lying to a plug."), \
        tags("hair_dryer", {"Plastic": "plastic", "Plastic_nozzle": "plastic", "Steel": "steel", "Rubber": "rubber"}, parts, hollow=("Plastic", "Plastic_nozzle")), \
        [lay("Plastic", body+dark, .3), lay("Plastic_nozzle", nozzle+[], .45), lay("Steel", steel, .25, .7), lay("Rubber", rubber, .7)]


# ================================================================ stop sign
@piece
def stop_sign():
    RED, RED2, WH, SV, SV2, SV3 = "#d9262c", "#a81c22", "#f6f6f2", "#aeb5bd", "#7d858e", "#d5dae0"
    Y, K = 208.0, 1/math.cos(math.radians(22.5))
    def oct_(n, at, flats, depth, c, **k):
        return grp(n, [S("polygon", "o", [0, 0, 0], [flats*K, depth, flats*K], c, points=8, rotate=[90, 0, 0], **({}))], at=R(at), rotate=[0, 0, 22.5], **k)
    plate = [oct_("plate", (0, Y, 0), 76, 2.4, RED), oct_("back", (0, Y, -1.3), 72, 1.0, SV)]
    white = [grp("border", [oct_("o", (0, 0, 0), 72, 1.4, WH), oct_("i", (0, 0, 0), 65.5, 4, WH, mode="sub")], at=[0, Y, 1.3])]
    Z, X = 1.5, 3.4
    def bar(n, a, b, r, c=WH, d=1.3):
        a, b = V(*a, 0), V(*b, 0); m = (a+b)/2; v = b-a; ang = math.degrees(math.atan2(v[1], v[0]))-90
        return grp(n, [box("mid", [m[0], m[1], 0], [2*r, float(np.linalg.norm(v)), d], c, rotate=[0, 0, ang]),
                       zc("e0", R(a), r, d, c), zc("e1", R(b), r, d, c)])
    fingers = [bar(f"finger{i}", (x, -5), (x, top), 3.0) for i, (x, top) in enumerate(((-11.25, 13), (-3.75, 18), (3.75, 16), (11.25, 9)))]
    palm = [grp("heel", [el("e", (0, -9, 0), (28.5, 27, 30), WH), box("keep", [0, -16, 0], [32, 14, 1.3], WH, mode="intersect")]),
            box("palm", [0, -6.2, 0], [28.5, 6.4, 1.3], WH), bar("thumb", (-10.5, -15), (-21.0, -3.0), 3.7)]
    white.append(grp("hand", fingers+palm+[box(f"gap{i}", [x, 3.5, 0], [1.5, 17, 4], RED, mode="sub") for i, x in enumerate((-7.5, 0, 7.5))], at=[X, Y, Z]))
    bolts = []
    for i, y in enumerate((29.0, -29.0)):
        bolts += [zc(f"washer{i}", [0, Y+y, 1.5], 2.3, .9, SV3), S("polygon", f"head{i}", [0, Y+y, 2.4], [3.2, 1.4, 3.2], SV2, points=6, rotate=[90, 0, 0])]
    post = [cyl("post", [0, 123, -4.6], 3.2, 244, SV, round=.02), cyl("cap", [0, 246, -4.6], 3.8, 2.6, SV2, round=.5),
            cyl("cap_lip", [0, 244.4, -4.6], 4.1, 1.0, SV2)]
    for i, y in enumerate((29.0, -29.0)):
        post += [box(f"rail{i}", [0, Y+y, -2.6], [36, 6, 2.2], SV2, round=.15),
                 box(f"saddle{i}", [0, Y+y, -5.4], [9, 4.2, 6.6], SV2, round=.35),
                 grp(f"ubolt{i}", [zc("stud", [x, Y+y, -8.6], .9, 2.4, SV3) for x in (-3.4, 3.4)]),
                 grp(f"rivets{i}", [zc("r", [x, Y+y, -3.9], 1.2, 1.2, SV3, round=.4) for x in (-14, 14)])]
    post += [cyl("plate", [0, 1.0, -4.6], 13, 2.0, SV2, round=.15), cyl("collar", [0, 6.5, -4.6], 5.0, 10, SV, round=.1), cyl("collar_lip", [0, 11.6, -4.6], 5.5, 1.6, SV2, round=.2)]
    for i, a in enumerate((45, 135, 225, 315)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        post += [S("polygon", f"anchor{i}", [9.6*c, 2.6, -4.6+9.6*s], [3.6, 2.2, 3.6], SV3, points=6),
                 box(f"gusset{i}", [5.6*math.cos(math.radians(a+45)), 4.5, -4.6+5.6*math.sin(math.radians(a+45))], [4.4, 7, 1.2], SV, rotate=[0, -a-45, 0])]
    return ("Road stop sign: red steel octagon with a proud white border and a white open hand with four fingers and a thumb, two bolts, grey back with two rails "
            "clamped by U-bolts to a capped round post on a bolted foot plate with gussets."), \
        tags("stop_sign", {"Steel": "steel", "Steel_hand": "steel", "Steel_post": "steel"}, hollow=("Steel_post",)), \
        [lay("Steel", plate, .4), lay("Steel_hand", white, .4), lay("Steel_post", post+bolts, .35, .55)]


# ================================================================ street lamp
@piece
def street_lamp():
    GN, GN2, GN3 = "#2e5247", "#223e36", "#416a5c"
    def disc(n, y, r, h, c=GN3, rnd=.5): return cyl(n, [0, y, 0], r, h, c, round=rnd)
    def oct_(n, y0, y1, r, c): return S("polygon", n, [0, (y0+y1)/2, 0], [2*r, y1-y0, 2*r], c, points=8)
    iron = [grp("plinth", [oct_("a", 0, 9, 30, GN), oct_("b", 8, 17, 25, GN)], rotate=[0, 22.5, 0]),
            lathe_y("foot", [(23, 16), (21, 21), (17, 26), (16, 29)], GN),
            grp("pedestal", [oct_("p", 28, 82, 16, GN)], rotate=[0, 22.5, 0]),
            box("hatch", [0, 55, 14.6], [10.5, 36, 2.0], GN3, round=.2),
            box("hatch_line", [0, 55, 16], [8.2, 33, 3], GN2, mode="seam", blend=.7),
            grp("hatch_screws", [zc("s", [0, y, 15.9], 1.2, 1.2, GN2, round=.4) for y in (42, 68)]),
            zc("keyhole", [2.4, 55, 15.8], 1.0, 1.0, "#141f1c"),
            disc("m1", 83, 18.5, 4), lathe_y("neck", [(16, 84), (10.5, 90), (9.6, 96)], GN), disc("m2", 97, 12, 3.4),
            grp("fluted", [cyl("shaft", [0, 158, 0], 9, 122, GN)] +
                [cyl(f"flute{i}", [10.0*math.cos(i*math.pi/6), 158, 10.0*math.sin(i*math.pi/6)], 1.9, 108, GN2, mode="sub", round=1) for i in range(12)]),
            disc("m3", 220, 11.5, 4), disc("m4", 227, 9.5, 5, GN), disc("m5", 232, 10.5, 2.6),
            lathe_y("upper", [(7.6, 232), (6.4, 280), (5.6, 336), (5.6, 352)], GN),
            disc("m6", 300, 8.2, 3), disc("m7", 318, 8.0, 3.4), disc("m8", 352, 7.6, 4),
            lathe_y("finial", [(5, 353), (6.5, 357), (3, 362), (2.2, 366), (4.2, 369), (0, 375)], GN3)]
    arm = [(0, 322, 0, 4.2), (0, 354, 0, 3.9), (7, 380, 0, 3.7), (25, 396, 0, 3.5), (48, 399, 0, 3.3), (68, 392, 0, 3.2), (79, 378, 0, 3.2), (80, 366, 0, 3.2)]
    scroll = []
    for i in range(33):
        t = i/32; a = math.radians(100+t*560); r = 17-13.5*t
        scroll.append((22+r*math.cos(a), 377+r*math.sin(a), 0, 2.1-.5*t))
    iron += [spl("arm", arm, GN), grp("scroll", [spl("s0", scroll[:17], GN3), spl("s1", scroll[16:], GN3)]),
             ball("scroll_eye", R(scroll[-1][:3]), [6]*3, GN3), ball("arm_tip", [53, 399, 0], [9]*3, GN3),
             rod("scroll_stay", (3, 374, 0), (7, 374, 0), 1.8, GN)]
    X = 80.0
    def lz(n, prof, c, **k): return grp(n, [lathe_y("t", prof, c)], at=[X, 0, 0], **k)
    hood = [lz("shade", [(33, 340), (32, 343), (27, 348), (19, 356), (10, 361), (7, 366)], GN),
            lz("hollow", [(30.4, 336), (29.4, 342.4), (24.6, 346.6), (17, 353.6), (8, 358), (0, 359)], "#e9e2c4", mode="sub")]
    iron += [grp("hood", hood), torus("rim", (X, 340.6, 0), 31.9, 1.6, GN3, (0, 1, 0), 36),
             torus("crown_ring", (X, 361.5, 0), 9.6, 1.4, GN3), cyl("cap", [X, 366.5, 0], 6, 6, GN, round=.3), ball("knob", [X, 371.5, 0], [8]*3, GN3),
             cyl("holder", [X, 352, 0], 6.5, 15, GN2, round=.2), torus("gallery", (X, 341, 0), 17.4, 1.3, GN3),
             grp("spider", [rod(f"sp{i}", (X, 345, 0), (X+29*math.cos(a), 341, 29*math.sin(a)), 1.1, GN2) for i, a in enumerate(np.radians((0, 120, 240)))])]
    for i, a in enumerate(np.radians((45, 135, 225, 315))):
        c, s = math.cos(a), math.sin(a)
        iron.append(spl(f"cage{i}", [(X+r*c, y, r*s, 1.0) for r, y in ((17.4, 341), (18.2, 332), (15.6, 322), (9, 314.5), (0, 312))], GN3))
    iron += [cyl("cage_foot", [X, 311.5, 0], 3.4, 3, GN, round=.3), ball("cage_drop", [X, 308, 0], [5]*3, GN3)]
    lamp = [lz("bowl", [(0, 313), (9, 315), (15, 321.5), (17.2, 330), (16.6, 338), (13, 345), (8, 348)], "#ffe27a")]
    return ("Cast iron street lamp: stepped eight-sided base with a screwed hatch, fluted lower shaft between mouldings, tapered upper shaft with finial, "
            "swan-neck arm with a scroll, a bell shade with thickness and rim, and a caged glowing glass bowl under it."), \
        tags("street_lamp", {"Cast_iron": "cast_iron", "Lamp": "lamp"}, hollow=("Cast_iron",)), \
        [lay("Cast_iron", iron, .55, .3), lay("Lamp", lamp, .3)]


# ================================================================ table lamp
@piece
def table_lamp():
    CR, CR2, SH, SH2, TR, BR, BR2, BU = "#e8dcc0", "#cdbb93", "#f7ecd4", "#fff6de", "#d9c49a", "#c79a48", "#97722f", "#fff3bf"
    base = [lathe_y("jar", [(6.6, 2.6), (10.2, 5.2), (12.2, 9.5), (12.3, 13.5), (10.6, 18), (7.2, 21.8), (4.6, 23.4), (4.2, 24.6), (5.0, 26.0)], CR),
            torus("neck_line", (0, 23.6, 0), 4.55, .32, CR2), torus("belly_line", (0, 18.3, 0), 10.45, .25, CR2), torus("belly_line2", (0, 17.2, 0), 11.05, .25, CR2)]
    brass = [lathe_y("foot", [(10.0, 0), (10.6, .7), (10.2, 1.6), (8.4, 2.2), (7.4, 3.2)], BR), torus("foot_bead", (0, 1.0, 0), 10.45, .5, BR2),
             lathe_y("cap", [(5.2, 25.6), (5.0, 26.6), (2.4, 27.6), (1.6, 29.0), (1.6, 30.0)], BR),
             cyl("socket", [0, 31.6, 0], 2.5, 4.4, BR, round=.15), torus("socket_ring", (0, 33.4, 0), 2.55, .35, BR2), torus("socket_ring2", (0, 30.0, 0), 2.4, .35, BR2),
             cyl("switch_stem", [3.0, 31.0, 0], .55, 2.0, BR2, axis="x"), ball("chain_cap", [3.9, 30.9, 0], [1.3]*3, BR),
             grp("chain", [ball(f"bead{i}", [3.9+.12*i, 29.9-.85*i, .15*i], [.95]*3, BR) for i in range(11)]),
             cyl("pull", [5.2, 20.6, 1.6], .9, 2.2, BR2, round=.6)]
    harp = [(2.2, 29.6), (6.2, 32.5), (7.4, 37.5), (6.4, 43), (2.6, 46.8), (0, 47.3)]
    brass += [grp("harp", [spl("wire", [(x, y, 0, .42) for x, y in harp], BR)], mirror="x"),
              cyl("saddle", [0, 47.8, 0], 1.3, 1.6, BR2, round=.2),
              grp("spider", [rod(f"sp{i}", (0, 47.4, 0), (10.4*math.sin(a), 47.4, 10.4*math.cos(a)), .42, BR2) for i, a in enumerate(np.radians((60, 180, 300)))]),
              lathe_y("finial", [(.55, 48), (1.3, 49.0), (.6, 49.8), (1.25, 51.0), (0, 52.0)], BR),
              spl("cord", [(*p, .45) for p in ((0, 1.2, -9.6), (.5, .5, -12.5), (3.5, .45, -15), (9, .45, -15.6), (13.5, .45, -13.2), (16, .45, -13.6))], "#8a6a34"),
              zc("grommet", [0, 1.2, -10.1], 1.0, 1.4, BR2)]
    shade = [lathe_y("cone", [(17.6, 27.0), (10.9, 48.6)], SH), lathe_y("inside", [(17.15, 25.5), (10.0, 49.9)], SH2, mode="sub"),
             torus("hem_low", (0, 27.3, 0), 17.25, .55, TR, m=36), torus("hem_top", (0, 48.3, 0), 10.75, .5, TR, m=36),
             box("seam", [0, 38, -14], [.25, 24, 10], TR, mode="seam", blend=.2)]
    bulb = [lathe_y("glass", [(1.6, 33.4), (1.9, 34.8), (3.6, 37.4), (4.0, 39.6), (3.2, 41.8), (0, 43.2)], BU)]
    return ("Bedside table lamp: turned brass foot, round glazed ceramic jar with incised rings, brass neck, bulb holder with bead pull chain, pear bulb, wire harp and finial, "
            "an open cone shade with thickness, bound hems, back seam and spider, and a cord on the table."), \
        tags("table_lamp", {"Ceramic_base": "ceramic", "Cloth_shade": "cloth", "Lamp_bulb": "lamp", "Brass": "brass"}, hollow=("Ceramic_base",)), \
        [lay("Ceramic_base", base, .2), lay("Cloth_shade", shade, .85), lay("Lamp_bulb", bulb, .2), lay("Brass", brass, .3, .7)]


# ================================================================ dartboard
@piece
def dartboard():
    BK, CREAM, RD, GN, ST, ST2, FR = "#1e2024", "#f0e4c4", "#d8322e", "#1f9a55", "#d7dce2", "#99a1ab", "#2b2e34"
    CY = 22.5
    def sector(n, a, ro, ri, z0, z1, c):
        s, co = math.sin(math.radians(9)), math.cos(math.radians(9))
        k = [zc("o", [0, 0, (z0+z1)/2], ro, z1-z0, c)]
        if ri: k.append(zc("i", [0, 0, (z0+z1)/2], ri, z1-z0+1, c, mode="sub"))
        k += [halfspace("p", (0, 0, 0), (co, -s, 0), c, 60), halfspace("m", (0, 0, 0), (-co, -s, 0), c, 60)]
        return grp(n, k, at=[0, CY, 0], rotate=[0, 0, a])
    cork = [zc("board", [0, CY, 0], 21.8, 4.0, BK)]
    cork += [sector(f"cream{i}", 18+36*i, 17.2, 3.0, 1.0, 2.16, CREAM) for i in range(10)]
    cork += [ring_z("double", (0, CY, 1.65), 17.2, 15.4, 1.3, RD), ring_z("treble", (0, CY, 1.65), 11.2, 9.3, 1.3, RD)]
    for i in range(10):
        cork += [sector(f"gd{i}", 18+36*i, 17.2, 15.4, 1.0, 2.38, GN), sector(f"gt{i}", 18+36*i, 11.2, 9.3, 1.0, 2.38, GN)]
    cork += [zc("outer_bull", [0, CY, 1.75], 3.2, 1.3, GN), zc("bull", [0, CY, 1.85], 1.45, 1.4, RD)]
    wire = [ring_z(f"ring{i}", (0, CY, 2.35), r+.22, r-.22, .6, ST) for i, r in enumerate((1.45, 3.2, 9.3, 11.2, 15.4, 17.2, 19.9))]
    for i in range(20):
        a = math.radians(9+18*i); d = V(math.sin(a), math.cos(a), 0)
        wire.append(rod(f"spoke{i}", V(0, CY, 2.38)+d*3.2, V(0, CY, 2.38)+d*19.9, .2, ST))
    wire += [zc("hanger", [0, CY, -2.3], 6, 1.0, ST2), zc("hanger_boss", [0, CY, -2.9], 2, 1.0, ST, round=.3),
             grp("screws", [zc("s", [x, CY+y, -2.1], 1.0, 1.0, ST, round=.4) for x, y in ((0, 14), (-12, -8), (12, -8))])]
    frame = [ring_z("frame", (0, CY, .3), 22.5, 21.2, 4.6, FR), torus("frame_lip", (0, CY, 2.6), 21.85, .62, FR, (0, 0, 1), 36)]
    for i in range(20):
        a = math.radians(18*i)
        frame.append(zc(f"pip{i}", [18.55*math.sin(a), CY+18.55*math.cos(a), 2.05], .62 if i else 1.0, .6, CREAM, round=.3))
    steel, flights = [], []
    for n, (tip, d, col, roll) in enumerate((((1.0, 10.2+CY, 2.1), (.34, .22, 1), "#e6372f", 20), ((-.7, -.5+CY, 2.1), (-.42, .06, 1), "#2f7fd6", 65),
                                              ((-8.6, -9.6+CY, 2.1), (-.1, -.44, 1), "#f2c230", 40))):
        d = unit(V(d)); M = basis(d, V(math.cos(math.radians(roll)), math.sin(math.radians(roll)), 0))
        at = V(tip)-d*.7
        steel.append(grp(f"dart{n}", [lathe_y("point", [(.08, 0), (.3, .8), (.34, 3.6)], ST), lathe_y("barrel", [(.34, 3.4), (.78, 4.2), (.82, 7.6), (.55, 8.6)], "#b9933f"),
                                      grp("grooves", [torus(f"g{j}", (0, 4.7+.75*j, 0), .83, .17, "#8a6c2b", m=12) for j in range(4)])], at=R(at), rotate=euler(M)))
        fin = [el("leaf", (0, 13.4, 0), (4.8, 6.2, .5), col), box("cut", [0, 8+7.0, 0], [8, 2, 2], col, mode="sub")]
        flights.append(grp(f"flight{n}", [rod("shaft", (0, 8.2, 0), (0, 13.8, 0), .4, FR),
                                          grp("fin_a", fin), grp("fin_b", [grp("q", fin, rotate=[0, 90, 0])]),
                                          rod("end", (0, 13.6, 0), (0, 14.3, 0), .5, col, .5)], at=R(at), rotate=euler(M)))
    return ("Bristle dartboard: twenty alternating wedges with double and treble rings, two bulls, a proud wire web with spokes, black band with round sector marks, "
            "frame with lip, a hanger on the back and three brass darts with crossed flights stuck in at different angles."), \
        tags("dartboard", {"Cork": "cork", "Plastic": "plastic", "Steel": "steel"}), \
        [lay("Cork", cork, .9), lay("Plastic", frame+flights, .4), lay("Steel", wire+steel, .3, .6)]


# ================================================================ balls
def panel(n, dirs, c, R_, g, centre, puff=0.0, big=40):
    """One panel of a ball: a sphere clipped to the cone with the outward plane normals `dirs`, shrunk by g from each plane."""
    k = [ball("skin", R(centre*puff), [2*(R_-puff)]*3, c)]
    k += [halfspace(f"edge{i}", -unit(V(d))*g, d, c, big) for i, d in enumerate(dirs)]
    return grp(n, k)


@piece
def soccer_ball():
    WH, BK, SEAM, RAD = "#f4f3ee", "#202226", "#8e9092", 11.0
    p = (1+5**.5)/2
    ico = [unit(V(*v)) for v in ((-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1))]
    edge = min(np.linalg.norm(ico[0]-v) for v in ico[1:])
    near = [[j for j, u in enumerate(ico) if j != i and np.linalg.norm(u-v) < edge*1.05] for i, v in enumerate(ico)]
    cut = lambda i, j: ico[i]+(ico[j]-ico[i])/3
    faces = [("pent", [cut(i, j) for j in near[i]]) for i in range(12)]
    for i in range(12):
        for j in near[i]:
            for k in near[j]:
                if i < j < k and k in near[i]:
                    faces.append(("hex", [cut(a, b) for a, b in ((i, j), (j, i), (j, k), (k, j), (k, i), (i, k))]))
    # one pentagon looks forward and a little up
    a = unit(ico[5]); b = unit(V(.22, .3, 1)); v = np.cross(a, b); c = float(a@b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); M = np.eye(3)+K+K@K/(1+c)
    hexes, pents = [ball("bladder", [0, 0, 0], [2*(RAD-.42)]*3, SEAM)], []
    for n, (kind, vs) in enumerate(faces):
        vs = [unit(M@x) for x in vs]; mid = unit(sum(vs))
        t = unit(np.cross(mid, V(0, 0, 1) if abs(mid[2]) < .9 else V(0, 1, 0))); w = np.cross(mid, t)
        vs.sort(key=lambda x: math.atan2(float(x@w), float(x@t)))
        normals = []
        for x, y in zip(vs, vs[1:]+vs[:1]):
            nr = unit(np.cross(x, y))
            if nr@mid > 0: nr = -nr
            normals.append(nr)
        (pents if kind == "pent" else hexes).append(panel(f"{kind}{n}", normals, BK if kind == "pent" else WH, RAD, .13, mid, 1.3))
    wrap = lambda kids: [grp("ball", kids, at=[0, RAD-.08, 0])]
    return ("Football as a true truncated icosahedron: twelve black pentagons and twenty white hexagons, each slightly puffed, parted by sunken seams on a round ball."), \
        tags("soccer_ball", {"Leather": "leather", "Leather_patches": "leather"}, hollow=("Leather", "Leather_patches")), \
        [lay("Leather", wrap(hexes), .5), lay("Leather_patches", wrap(pents), .5)]


@piece
def volleyball():
    YE, BL, SEAM, RAD = "#f8cc2e", "#2457b5", "#c9c3a8", 10.5
    X, Y_, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
    M = basis(unit(V(-.28, 1, .42)), unit(V(.45, 0, 1)))
    kids = [ball("bladder", [0, 0, 0], [2*(RAD-.38)]*3, SEAM)]
    for f, (n, along, across, cols) in enumerate(((Z, X, Y_, (YE, BL, YE)), (-Z, X, Y_, (YE, BL, YE)), (X, Y_, Z, (BL, YE, BL)),
                                                  (-X, Y_, Z, (BL, YE, BL)), (Y_, Z, X, (YE, BL, YE)), (-Y_, Z, X, (YE, BL, YE)))):
        for s, (lo, hi) in enumerate(((-1, -1/3), (-1/3, 1/3), (1/3, 1))):
            dirs = [M@(along-n), M@(-along-n), M@(across-hi*n), M@(lo*n-across)]
            mid = unit(M@(n+across*(lo+hi)/2))
            kids.append(panel(f"panel{f}_{s}", dirs, cols[s], RAD, .11, mid, .5))
    return ("Volleyball of eighteen panels in six groups of three bands, each group lying across its neighbours, yellow and blue, parted by sunken stitched seams."), \
        tags("volleyball", {"Leather": "leather"}, hollow=("Leather",)), \
        [lay("Leather", [grp("ball", kids, at=[0, RAD-.05, 0])], .5)]


# ================================================================ xylophone
@piece
def xylophone():
    WD, WD2, WD3, ST = "#d9a55f", "#b98243", "#8d5f2f", "#dde1e6"
    COLS = ("#e23b34", "#f58a26", "#fbd62f", "#4db848", "#2fb8c9", "#2f6fd0", "#8153bd", "#ee6aa7")
    bars, lum = [], []
    zr = lambda x: 8.4-(x+15.75)/31.5*4.6
    for i, c in enumerate(COLS):
        x, ln = -15.75+4.5*i, 2*(zr(-15.75+4.5*i)+2.7)
        bars.append(grp(f"bar{i}", [box("bar", [0, 6.55, 0], [3.8, 1.5, ln], c, round=.35),
                                    grp("pins", [grp("p", [cyl("washer", [0, 7.4, 0], .85, .4, "#b4bac2"), el("head", (0, 7.65, 0), (1.25, .9, 1.25), ST)], at=[0, 0, s*zr(x)]) for s in (-1, 1)])], at=[x, 0, 0]))
    for s, n in ((1, "front"), (-1, "back")):
        a, b = V(-20.5, 4.6, s*zr(-20.5)), V(20.5, 4.6, s*zr(20.5)); v = b-a
        yaw = -math.degrees(math.atan2(v[2], v[0]))
        lum.append(box(f"rail_{n}", R((a+b)/2), [float(np.linalg.norm(v)), 2.8, 2.0], WD2, round=.25, rotate=[0, R([yaw])[0], 0]))
    for n, x, d in (("low", -20.6, 26.0), ("high", 20.6, 17.0)):
        lum.append(grp(f"end_{n}", [box("board", [0, 3.7, 0], [2.8, 7.4, d], WD, round=.3),
                                    box("foot_arch", [0, 0, 0], [6, 3.0, d-7], WD3, round=.6, mode="sub"),
                                    grp("pegs", [xc("peg", [(1.45 if x > 0 else -1.45), 4.4, z], .9, .6, WD3, round=.3) for z in (-d/2+3.2, d/2-3.2)])], at=[x, 0, 0]))
    mal = []
    for i, (head, tail, c) in enumerate((((-9.5, 8.75, -1.6), (-2.5, 8.1, 15.5), "#e23b34"), ((6.5, 8.75, -1.0), (11.5, 8.1, 15.0), "#2f6fd0"))):
        h, t = V(head), V(tail)
        mal += [rod(f"stick{i}", h, t, .55, "#e7c184", 1), ball(f"head{i}", R(h), [3.0]*3, c),
                rod(f"collar{i}", h+unit(t-h)*1.3, h+unit(t-h)*2.1, .72, WD3, .3), ball(f"butt{i}", R(t), [1.5]*3, WD2)]
    parts = {"mallets": {"layers": ["Wood_mallets"], "joint": "loose"}}
    return ("Toy xylophone: eight rainbow metal bars growing shorter, each held by two pins on two converging wooden rails between arched end boards, "
            "and two round-headed mallets lying across the bars."), \
        tags("xylophone", {"Lumber": "lumber", "Steel": "steel", "Wood_mallets": "wood"}, parts), \
        [lay("Lumber", lum, .7), lay("Steel", bars, .35, .2), lay("Wood_mallets", mal, .5)]


# ================================================================ banjo
@piece
def banjo():
    W, W2, W3, EB, SK, ST, ST2, PE = "#8a4b26", "#a86231", "#5e3017", "#2e1b12", "#f1e7cc", "#d6dbe1", "#98a0aa", "#f7f3e4"
    CY = 17.3
    wood = [ring_z("rim", (0, CY, -.6), 15.0, 12.8, 7.0, W2),
            turned("resonator", (0, CY, -3.6), (0, 0, -1), [(16.5, 0), (16.6, 1.4), (15.6, 3.0), (12.0, 4.0), (6, 4.45), (0, 4.6)], W),
            torus("binding", (0, CY, -5.0), 16.5, .45, PE, (0, 0, 1), 36), torus("back_ring", (0, CY, -7.55), 11.0, .35, W3, (0, 0, 1), 36),
            torus("back_ring2", (0, CY, -8.0), 6.0, .3, PE, (0, 0, 1), 24)]
    skin = [zc("head", [0, CY, 1.8], 13.6, 2.4, SK)]
    steel = [ring_z("hoop", (0, CY, 3.0), 14.6, 13.0, 2.2, ST), torus("hoop_bead", (0, CY, 4.1), 13.85, .42, ST, (0, 0, 1), 36),
             ring_z("flange", (0, CY, -3.4), 17.0, 14.8, 1.2, ST2), torus("flange_bead", (0, CY, -2.8), 16.6, .4, ST, (0, 0, 1), 36)]
    for i in range(20):
        a = math.radians(9+18*i); c, s = math.cos(a), math.sin(a)
        if s > .93: continue
        q = lambda r, z: V(r*c, CY+r*s, z)
        steel += [rod(f"hook{i}", q(15.7, 3.6), q(15.7, -3.2), .38, ST), rod(f"claw{i}", q(14.3, 4.0), q(15.9, 3.5), .45, ST, .6),
                  rod(f"shoe{i}", q(14.8, -.4), q(16.1, -.4), .85, ST2, .2), rod(f"nut{i}", q(15.7, -3.4), q(15.7, -5.0), .65, ST2, .25)]
    # neck
    NUT = 79.0
    half = lambda y: 2.95-(y-30)/49*.65
    def tapered(n, y0, y1, z0, z1, c, grow=0.0, rnd=0):
        k = [box("b", [0, (y0+y1)/2, (z0+z1)/2], [2*(half(y0)+grow), y1-y0, z1-z0], c, round=rnd)]
        sl = .65/49
        k += [halfspace("l", (-half(y0)-grow, y0, 0), (-1, sl, 0), c, 200), halfspace("r", (half(y0)+grow, y0, 0), (1, sl, 0), c, 200)]
        return grp(n, k)
    wood += [tapered("neck", 30.5, NUT+.5, 1.9, 4.7, W2), rod("neck_back", (0, 32.5, 2.3), (0, NUT, 2.6), 2.1, W2, 1),
             tapered("board", 31.6, NUT, 4.4, 5.5, EB),
             box("heel", [0, 31.6, .4], [5.2, 4.2, 5.4], W2, round=.35), box("heel_cap", [0, 32.2, -2.3], [4.2, 3.4, 1.4], W3, round=.3),
             box("nut", [0, NUT+.45, 5.4], [4.8, .9, 1.4], PE),
             box("head", [0, 87.0, 3.3], [7.8, 15.4, 2.2], W, round=.18),
             zc("head_top", [0, 94.2, 3.3], 3.0, 2.2, W), grp("head_ears", [zc("e", [2.5, 94.0, 3.3], 1.5, 2.2, W)], mirror="x"),
             box("veneer", [0, 87.4, 4.5], [6.0, 13.6, .7], EB, round=.3),
             el("inlay", (0, 92.3, 4.85), (1.7, 2.8, .7), PE),
             box("neck_joint", [0, 80.2, 2.9], [5.0, 3.4, 2.4], W2, round=.3)]
    scale = NUT-12.0
    fy = [NUT-scale*(1-2**(-k/12)) for k in range(19)]
    for k in range(1, 19):
        steel.append(box(f"fret{k}", [0, fy[k], 5.55], [2*half(fy[k])-.1, .42, .55], ST, round=.2))
    for k, two in ((3, 0), (5, 0), (7, 0), (10, 0), (12, 1), (15, 0), (17, 0)):
        y = (fy[k]+fy[k-1])/2
        for x in ((-1.3, 1.3) if two else (0,)):
            wood.append(zc(f"dot{k}_{int(x > 0)}", [x, y, 5.45], .62 if y > 45 else .5, .4, PE))
    # bridge, tailpiece, tuners, strings
    wood += [box("bridge_top", [0, 12, 5.1], [6.4, .8, 1.4], W2, round=.2), grp("bridge_feet", [box("f", [2.2, 12, 3.6], [1.2, 1.0, 2.2], W2)], mirror="x"),
             box("bridge_mid", [0, 12, 4.2], [4.0, .6, .9], W3)]
    steel += [box("tail_plate", [0, 5.4, 4.6], [5.4, 5.6, 1.0], ST, round=.2), box("tail_foot", [0, 2.6, 4.2], [3.0, 2.4, 1.8], ST2, round=.3),
              box("tail_clamp", [0, 2.0, 0], [3.0, 1.4, 8.4], ST2, round=.2), box("tail_window", [0, 5.6, 5.1], [3.0, 2.2, .6], ST2, mode="sub"),
              grp("armrest_screws", [zc("s", [x, 3.6, 5.2], .55, .5, ST2, round=.4) for x in (-1.8, 1.8)])]
    for i, (x, y, side) in enumerate(((-1.0, 83.4, -1), (-1.0, 89.4, -1), (1.0, 86.4, 1))):
        steel += [zc(f"bush{i}", [x*1.5, y, 4.9], .9, .8, ST2), zc(f"post{i}", [x*1.5, y, 5.8], .48, 2.2, ST),
                  rod(f"shaft{i}", (side*3.6, y, 3.2), (side*6.0, y, 3.2), .55, ST), rod(f"collar{i}", (side*3.8, y, 3.2), (side*4.6, y, 3.2), 1.0, ST2, .3),
                  el(f"button{i}", (side*6.8, y, 3.2), (2.2, 3.4, 1.4), PE)]
    for i, (x, y) in enumerate(((-1.5, 83.4), (0.0, 89.4), (1.5, 86.4))):
        xb = x*1.0
        post = (-1.5, 83.4) if i == 0 else ((-1.5, 89.4) if i == 1 else (1.5, 86.4))
        steel += [rod(f"str_tail{i}", (xb*.8, 7.6, 5.2), (xb, 12, 6.0), .2, ST), rod(f"string{i}", (xb, 12, 6.0), (xb*.95, NUT+.4, 6.35), .2, ST),
                  rod(f"str_head{i}", (xb*.95, NUT+.4, 6.35), (post[0], post[1], 6.2), .2, ST)]
    return ("Banjo: wooden rim and bound resonator back, cream skin head under a steel tension hoop with hooks, shoes and nuts round it, flange, bridge and tailpiece, "
            "long tapered neck with heel, dark fingerboard with frets and pearl dots, shaped peg head with three side tuners, and three strings."), \
        tags("banjo", {"Wood": "wood", "Rawhide": "rawhide", "Steel": "steel"}), \
        [lay("Wood", wood, .5), lay("Rawhide", skin, .75), lay("Steel", steel, .28, .65)]


# ================================================================ tissue box
@piece
def tissue_box():
    TL, TL2, IN, PALE, WH = "#1f9c9a", "#157a79", "#0e4948", "#d5f1ea", "#f6f7f9"
    def slot(n, y, h, a, b, c, **k):
        return grp(n, [box("mid", [0, y, 0], [2*a, h, 2*b], c), grp("ends", [cyl("e", [a, y, 0], b, h, c)], mirror="x")], **k)
    card = [box("box", [0, 4.6, 0], [24, 9.2, 12], TL, round=.16),
            slot("opening", 9.2, 4.6, 4.6, 2.3, IN, mode="sub")]
    lip = [(x, 9.2, z, .28) for x, z in [(4.6+2.45*math.cos(a), 2.45*math.sin(a)) for a in np.linspace(-math.pi/2, math.pi/2, 9)] +
           [(-4.6-2.45*math.cos(a), -2.45*math.sin(a)) for a in np.linspace(-math.pi/2, math.pi/2, 9)] + [(4.6, -2.45)]]
    card += [spl("lip_right", lip[:9], TL2), spl("lip_back", [lip[8], lip[9]], TL2, curvature=0), spl("lip_left", lip[9:18], TL2), spl("lip_front", [lip[17], lip[18]], TL2, curvature=0),
             box("glue_line", [0, 1.0, 0], [30, .1, 20], TL2, mode="seam", blend=.18),
             grp("end_flaps", [box("flap", [12, 4.6, 0], [1.5, 6.6, 7.6], TL2, mode="seam", blend=.2)], mirror="x", mode="seam", blend=.2)]
    dots = []
    for s in (1, -1):
        for j, (y, xs) in enumerate(((6.6, (-8.4, -2.8, 2.8, 8.4)), (3.4, (-5.6, 0, 5.6)))):
            dots += [zc(f"f{s}{j}{i}", [x, y, s*5.78], 1.05 if (i+j) % 2 else .8, .7, PALE) for i, x in enumerate(xs)]
        dots += [xc(f"e{s}{i}", [s*11.78, y, z], r, .7, PALE) for i, (y, z, r) in enumerate(((6.5, -2.2, 1.0), (3.4, 1.8, .8)))]
        dots += [cyl(f"t{s}{i}", [x, 8.97, z], r, .7, PALE) for i, (x, z, r) in enumerate(((-9.0, 2.4*s, .95), (-3.8, 3.9*s, .75), (2.0, 4.1*s, .95), (8.6, 2.8*s, .8)))]
    card += dots
    bump = lambda u, m, w: math.exp(-((u-m)/w)**2)
    paper = [el("knot", (0, 7.4, 0), (8.6, 2.4, 2.6), WH)]
    N = 30
    for leaf, (sign, phase, base_top, peaks) in enumerate(((1, .6, 13.6, ((.24, .13, 3.6), (.74, .11, 5.6))), (-1, 2.5, 13.0, ((.42, .14, 5.0), (.88, .1, 2.6))))):
        for i in range(N+1):
            u = i/N
            top = base_top+sum(h*bump(u, m, w) for m, w, h in peaks)-.6*math.sin(u*math.pi*5+phase)**2
            wave = math.sin(u*math.pi*3.2+phase)
            x = u-.5
            pts = [(x*8.2, 7.2, sign*.35+.25*wave, .34),
                   (x*8.6, 10.0, sign*.55+.75*wave, .32),
                   (x*10.8+.4*math.sin(u*7+phase), (10.0+top)/2+.5, sign*1.1+1.45*wave, .29),
                   (x*13.6+.3*sign, top, sign*1.9+1.9*wave, .24)]
            paper.append(spl(f"fold{leaf}_{i}", pts, WH, .45))
    return ("Box of tissues: teal carton with softly rounded edges, flush pale dots on every side, an oval slot with a rim, end flaps and glue line, "
            "and one white tissue pulled up in two folded leaves with waved sides and peaked edges."), \
        tags("tissue_box", {"Cardboard": "cardboard", "Paper": "paper"}, hollow=("Cardboard",)), \
        [lay("Cardboard", card, .75), lay("Paper", paper, .95)]


def write(n):
    about, t, layers = OUT[n]()
    d = ROOT/DIRS[n]/"candidates"
    (d/f"{CAND[n]}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
    txt = json.dumps(layers)
    print(n, CAND[n], txt.count('"brush"')+txt.count('"points"'))

if __name__ == "__main__":
    for n in sys.argv[1:] or OUT: write(n)
