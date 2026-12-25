"""REDO 29: typewriter, blender, microwave, dishwasher, printer, vacuum cleaner; stapler, high chair, chalkboard, fire hydrant,
gumball machine, birdhouse.
Usage: python tools/designs/redo29.py name ...   (writes the candidate; no name: all)
Designed in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, grp, lathe, ball, ring, lin, rad
from he01 import R, euler
from people import basis, V, unit
from redo15 import el, sub, tube, lay, lathe_y
from redo26 import halfspace

OUT = {}
def piece(f): OUT[f.__name__] = f; return f
CAND = {n: "c02" for n in ("typewriter", "blender", "microwave", "dishwasher", "printer", "vacuum_cleaner", "stapler",
                           "high_chair", "chalkboard", "fire_hydrant", "gumball_machine", "birdhouse")}
DIRS = dict(typewriter="everyday/props/tech/typewriter", blender="everyday/props/kitchen/blender", microwave="everyday/props/kitchen/microwave",
            dishwasher="everyday/props/kitchen/dishwasher", printer="everyday/props/tech/printer", vacuum_cleaner="everyday/props/household/vacuum_cleaner",
            stapler="everyday/props/household/stapler", high_chair="everyday/props/furniture/high_chair", chalkboard="everyday/props/furniture/chalkboard",
            fire_hydrant="everyday/props/garden/fire_hydrant", gumball_machine="food/props/food/gumball_machine", birdhouse="everyday/props/garden/birdhouse")


def tags(n, layers, parts=None, hollow=(), **extra):
    m = json.loads((ROOT/DIRS[n]/"meta.json").read_text(encoding="utf-8"))["tags"]
    t = {k: m[k] for k in ("schema", "is", "aka", "setting", "mount") if k in m}
    t["layers"] = {}
    for k, v in layers.items():
        d = {"material": v} if isinstance(v, str) else dict(v)
        if k in hollow: d["hollow"] = True
        t["layers"][k] = d
    if parts: t["parts"] = parts
    t.update(extra)
    return t


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 4), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 0), **k}


def clip(n, p, nr, c, **k):
    return {**halfspace(n, p, nr, c, 300), **k}


def strip(n, pts, w, t, c, x=0):
    """A sheet along a path in the (y, z) plane: pts are (y, z), width w along x, thickness t."""
    out = []
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(pts, pts[1:])):
        ln = math.hypot(y1-y0, z1-z0)
        out.append(box(f"{n}{i}", [x, (y0+y1)/2, (z0+z1)/2], [w, ln+t*.6, t], c, rotate=[round(math.degrees(math.atan2(z1-z0, y1-y0)), 2), 0, 0]))
    return out


# ================================================================ typewriter
@piece
def typewriter():
    MINT, MINT2, MINT3 = "#77c3ac", "#5fae97", "#3f7d6d"
    BLK, BLK2, CREAM, CHR, CHR2, PAP, INK = "#2b2d31", "#3b3e44", "#f1ead6", "#cfd4d8", "#9aa1a8", "#f6f3ea", "#77787c"
    soft = lambda n, p, nr: clip(n, p, nr, MINT, mode="intersect", blend=.7)
    # keyboard deck: front lip low, rising to the back
    deck_n = unit(V(0, 14, 3.6))
    deck = grp("deck", [box("slab", [0, 5.6, 5], [35, 9.6, 24], MINT, round=.4), soft("slope", (0, 3.7, 16), deck_n),
                        sub(box("tray", [0, 8.6, 9.2], [29.6, 9, 13.4], MINT3, round=.12), blend=.3)])
    # the sunk floor of the keyboard is the slope again, 2.2 lower
    floor = grp("floor", [box("plate", [0, 3.6, 9], [30.4, 5.4, 15], MINT3), clip("under", (0, 1.8, 16), deck_n, MINT3, mode="intersect")])
    O, v = V(0, 9.3, .8), unit(V(0, .52, -.85))
    nrm = unit(np.cross(V(1, 0, 0), v)); nrm = nrm if nrm[1] > 0 else -nrm
    M = basis(nrm, (1, 0, 0))
    housing = grp("housing", [box("shell", [0, 8.4, -6.6], [33, 11.6, 17.4], MINT, round=.45), soft("face", O, nrm),
                              grp("well", [cyl("hole", [0, 0, 0], 7.9, 6.4, BLK, rotate=euler(M), round=.1),
                                           clip("upper", O-v*.9, -v, BLK, mode="intersect")], at=R(O), mode="sub") if False else
                              grp("well", [cyl("hole", R(O), 7.9, 6.4, BLK, rotate=euler(M), round=.1), clip("upper", O-v*1.2, -v, BLK, mode="intersect")], mode="sub", blend=.25),
                              sub(box("top_well", [0, 15.2, -10.8], [31, 4, 5.4], MINT3, round=.3), blend=.3)])
    shoulders = grp("shoulder", [box("cheek", [15.7, 8.2, -2.6], [3.4, 8, 14], MINT, round=.75), soft("face", (0, 12.2, -5), unit(V(0, .9, .42)))], mirror="x")
    seams = [box("front_line", [0, 1.9, 5], [35.6, .22, 24.6], MINT3, mode="sub"),
             grp("badge", [box("plate", R(V(0, 2.9, 17.1)), [6, .8, .6], CHR, round=.4)])]
    enamel = [deck, floor, housing, shoulders, *seams[:1]]
    # carriage side plates
    enamel += [grp("carriage_end", [box("plate", [14.6, 15.4, -10.6], [1.8, 5.4, 6], MINT2, round=.5), box("hub", [15.3, 16.8, -10.8], [1.2, 3, 3], MINT2, round=.7)], mirror="x"),
               box("carriage_back", [0, 13.8, -13.3], [30, 2.6, 2], MINT2, round=.4)]
    plastic = [cyl("platen", [0, 16.8, -10.8], 2.45, 28, BLK, axis="x", round=.1),
               grp("knob", [cyl("grip", [18, 16.8, -10.8], 2.9, 2.2, BLK2, axis="x", round=.3),
                            box("flute", [18, 16.8, -10.8], [2.4, .35, .35], "#17181b", mode="sub", repeat=rad(14, 2.9, "x")),
                            cyl("cap", [19.2, 16.8, -10.8], 1.1, .6, CHR2, axis="x", round=.4)], mirror="x"),
               box("space_bar", [0, 4.6, 16], [16, 1.1, 1.7], BLK, round=.6),
               grp("foot", [cyl("pad", [14.5, .6, 13], 1.5, 1.2, BLK, round=.3), cyl("pad_back", [14.5, 1.6, -12.5], 1.6, 3.2, BLK, round=.2)], mirror="x"),
               grp("spool", [cyl("disc", [11.2, 14.4, -5.6], 2.6, .9, BLK, round=.3), cyl("pin", [11.2, 15, -5.6], .6, .7, CHR, round=.3),
                             box("window", [11.2, 14.9, -5.6], [.7, .5, .7], "#55585e", mode="sub", repeat=rad(5, 1.55, "y"))], mirror="x"),
               box("ribbon_guide", [0, 13.2, -5.6], [2.6, 2.2, .7], "#b5443c", round=.3)]
    steel = [box("rail", [0, 13.9, -10.4], [36.4, .8, 1.4], CHR2, round=.3),
             cyl("axle", [0, 16.8, -10.8], .55, 36, CHR, axis="x"),
             rod("bail", (-14.4, 18.9, -8), (14.4, 18.9, -8), .38, CHR),
             grp("bail_roll", [cyl("roller", [6.5, 18.9, -8], .75, 2, BLK2, axis="x", round=.3), rod("bail_arm", (14.4, 19, -8), (14.8, 17, -9.6), .38, CHR)], mirror="x"),
             tube("lever", [(-15.2, 17.4, -9, .55), (-18.2, 19, -8, .5), (-19.6, 19.6, -5, .45), (-19.6, 19.8, -2.4, .45)], CHR),
             el("lever_tip", (-19.5, 19.8, -1.7), (1.8, 1, 2.6), CHR),
             rod("guide_post", (-1.6, 11, -4.8), (-1.6, 14.4, -5.6), .3, CHR), rod("guide_post2", (1.6, 11, -4.8), (1.6, 14.4, -5.6), .3, CHR)]
    # type basket: a fan of bars lying in the well, with a slug at each tip
    base = O - nrm*2.9
    for i in range(21):
        a = math.radians(14+152*i/20)
        d = V(1, 0, 0)*math.cos(a) + v*math.sin(a)
        steel.append(rod(f"bar{i}", base+d*2.2, base+d*6.7+nrm*.7, .22, CHR if i % 2 else CHR2))
        steel.append(rod(f"slug{i}", base+d*6.3+nrm*.62, base+d*7.3+nrm*.8, .34, CHR2))
    Mb = basis(nrm, (1, 0, 0))
    steel.append(grp("hub_arc", [cyl("o", R(base+nrm*.2), 2.7, .9, CHR, rotate=euler(Mb)), cyl("i", R(base+nrm*.2), 1.9, 2, CHR, rotate=euler(Mb), mode="sub"),
                                 clip("half", base-v*.2, -v, CHR, mode="intersect")]))
    # keys: four stepped rows
    rows = [(14.0, 10, -.35), (11.2, 11, 0), (8.4, 10, .3), (5.6, 11, 0)]
    pitch = 2.62
    for j, (z, n, off) in enumerate(rows):
        fy = 1.8 + (16-z)*3.6/14          # floor height under this row
        y = fy + 2.5
        x0 = off*pitch
        tilt = [12, 0, 0]
        steel.append(grp(f"rims{j}", [grp("key", [cyl("rim", [0, 0, 0], 1.16, .75, CHR, round=.3),
                                                 cyl("dish", [0, .5, 0], .84, .5, CHR, mode="sub")], rotate=tilt),
                                      rod("stem", (0, -.1, 0), (0, -2.9, -.7), .28, CHR2)], at=R((x0, y, z)), repeat=lin(n, 1, 1, pitch, 0, 0)))
        plastic.append(grp(f"faces{j}", [grp("key", [cyl("face", [0, .1, 0], .9, .5, CREAM, round=.25)], rotate=tilt)], at=R((x0, y, z)), repeat=lin(n, 1, 1, pitch, 0, 0)))
    plastic.append(grp("side_keys", [cyl("tab", [14.2, 6.2, 9.6], .9, 1, BLK2, round=.3, rotate=[12, 0, 0])], mirror="x"))
    steel.append(grp("side_stems", [rod("stem", (14.2, 6, 9.6), (14.2, 3.6, 9), .28, CHR2)], mirror="x"))
    steel.append(grp("space_arms", [rod("arm", (6, 4.3, 16), (6, 2.6, 13), .3, CHR2)], mirror="x"))
    steel.append(seams[1])
    # paper: up out of the platen, curling back at the top
    path = [(16.4, -13.1), (20, -13.3), (24, -13.9), (26.8, -14.7), (28.7, -16), (29.4, -17.6), (28.9, -18.9), (27.9, -19.2)]
    paper = [*strip("sheet", path, 21, .34, PAP), *strip("front", [(16.4, -8.5), (18.6, -8.65), (20.6, -9.4)], 21, .34, PAP)]
    ink = [box(f"line{i}", [x, y, z], [w, .34, .3], INK) for i, (x, y, w, z) in enumerate(
        [(-1.5, 25.3, 13, -13.94), (-3, 23.8, 10, -13.69), (-.8, 22.3, 14.4, -13.47), (-4.5, 20.8, 7, -13.25)])]
    return "Typewriter: mint enamel shell with soft shoulders and a sunk keyboard, four stepped rows of rimmed round keys on levers, a fan of type bars in its well, ribbon spools, a carriage with platen, knobs, paper bail and return lever, and a sheet curling over at the top.", \
        tags("typewriter", {"Enamel": "enamel", "Plastic": "plastic", "Steel": "steel", "Paper": "paper"}, hollow=("Enamel",)), \
        [lay("Enamel", enamel, .25), lay("Plastic", plastic, .35), lay("Steel", steel, .3, .5), lay("Paper", paper+ink, .8)]


# ================================================================ blender
@piece
def blender():
    RED, RED2, DARK, DARK2, CHR, GLASS, GL2, BLADE = "#d2342c", "#a52620", "#2c2e33", "#404349", "#ccd2d7", "#c5e2ea", "#eefafd", "#6f7b85"
    base_prof = [(8.4, .9), (9.6, 1.6), (9.7, 3.4), (8.9, 7), (7.7, 12), (7.1, 14.4), (6.4, 15.2)]
    plastic = [lathe_y("base", base_prof, RED),
               sub(box("panel_flat", [0, 7.6, 11.4], [10, 9.4, 5.6], RED2, round=.45), blend=.35),
               cyl("boot", [0, 1.4, 0], 9.35, 1.6, DARK, round=.35),
               grp("foot", [cyl("pad", [5.4, .55, 5.4], 1.3, 1.1, DARK, round=.3)], mirror="xz"),
               cyl("collar", [0, 16.6, 0], 6.5, 3.4, DARK, round=.18),
               box("collar_rib", [0, 16.6, 0], [.55, 3, .8], DARK2, repeat=rad(24, 6.45, "y")),
               cyl("knob", [0, 7.6, 10.1], 2.5, 2.8, DARK, axis="z", round=.22),
               box("flute", [0, 7.6, 10.3], [.4, .4, 2.8], "#17181b", mode="sub", repeat=rad(18, 2.55, "z")),
               box("pointer", [0, 8.9, 11.5], [.55, 1.9, .55], "#ffffff", round=.3),
               grp("button", [cyl("dot", [3.9, 4.6, 8.5], .85, 1.2, CHR, axis="z", round=.4)], mirror="x"),
               box("vent", [0, 8, -9], [.8, 3.6, 3], DARK, mode="sub", repeat=lin(5, 1, 1, 1.9, 0, 0), round=.4),
               tube("cord", [(0, 2.8, -8.8, .75), (0, 1.6, -11, .6), (1.5, .65, -13, .6), (4, .65, -13.6, .6)], DARK)]
    steel = [ring("top_band", 14.6, 15.5, 6.85, 5.5, CHR), ring("knob_ring", -.5, .5, 3.6, 2.45, CHR, at=[0, 7.6, 9], rotate=[90, 0, 0])]
    jug_out = [(5.6, 17.6), (5.9, 19.5), (6.3, 24), (7.5, 34), (7.9, 37.4)]
    jug_in = [(4.6, 19.4), (5.0, 21), (5.6, 25), (6.9, 34), (7.3, 38.4)]
    glass = [grp("jug", [lathe_y("wall", jug_out, GLASS),
                         tube("spout", [(-6.4, 34.6, 0, 1.3), (-7.8, 36.5, 0, 1.3), (-9.3, 37.2, 0, .55)], GLASS, .9),
                         tube("spout_way", [(-5, 37.8, 0, 1.6), (-7.6, 38, 0, .9), (-9.8, 38, 0, .45)], GL2, .3) | {"mode": "sub"},
                         lathe_y("bore", jug_in, GL2) | {"mode": "sub"}]),
             tube("handle", [(6.9, 35.6, 0, 1.15), (10, 35.9, 0, 1.2), (11.9, 34.4, 0, 1.25), (12.1, 30, 0, 1.15), (11.4, 25, 0, 1.05), (9.4, 22.4, 0, 1.0), (5.8, 21.6, 0, 1.0)], GLASS),
             ring("foot_ring", 17.8, 19.2, 6.25, 5.2, GLASS), ring("lip", 36.9, 37.6, 8.15, 7.2, GLASS)]
    for i, a in enumerate((45, 135, 225, 315)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        glass.append(rod(f"rib{i}", (s*5.85, 21, c*5.85), (s*7.6, 35.6, c*7.6), .42, GL2, round=1))
    # measuring ticks, proud of the glass
    for i, y in enumerate((23, 26, 29, 32)):
        r = float(np.interp(y, [p[1] for p in jug_out], [p[0] for p in jug_out]))
        w = 3.6 if i % 2 == 0 else 2.2
        glass.append(box(f"tick{i}", [-w/2+1.6, y, r-.12], [w, .42, .55], "#ffffff", round=.3))
    # blades: the real ones inside, and their shape tinted on the front of the glass so that it reads
    steel.append(cyl("hub", [0, 20.3, 0], 1.3, 2.4, CHR, round=.3))
    for i, a in enumerate((0, 90, 180, 270)):
        steel.append(grp(f"blade{i}", [box("fin", [2.7, 0, 0], [3.8, .35, 1.3], CHR, round=.3, rotate=[18, 0, 14 if i % 2 else -10])], at=[0, 20.8, 0], rotate=[0, a+45, 0]))
    out = [(5.95, 19.2), (6.35, 21), (6.62, 24), (6.95, 26.8)]
    sil = grp("sil", [box("hub", [0, 20.6, 0], [1.7, 2.6, 30], BLADE, round=.1),
                      grp("wing", [box("lo", [2.0, 21.2, 0], [3.8, .85, 30], BLADE, rotate=[0, 0, 16]),
                                   box("hi", [1.7, 22.3, 0], [3.4, .8, 30], BLADE, rotate=[0, 0, 38])], mirror="x")])
    steel.append(grp("blade_shadow", [lathe_y("skin", out, BLADE), {**sil, "mode": "intersect"}, clip("front", (0, 20, 3), (0, 0, -1), BLADE, mode="intersect")]))
    lid = [cyl("plug", [0, 37, 0], 7.15, 1.4, DARK, round=.2), cyl("disc", [0, 38.4, 0], 8.35, 1.8, DARK, round=.4),
           cyl("dome", [0, 39.6, 0], 6.2, 1.2, DARK2, round=.45),
           box("tab", [8.2, 38.4, 0], [2, 1.3, 3.6], DARK, round=.5),
           ring("cap_seat", 39.9, 40.7, 3.6, 3.0, DARK), cyl("cap", [0, 41.1, 0], 2.9, 2.2, RED, round=.3),
           box("cap_grip", [0, 41.2, 0], [.4, 1.5, .5], RED2, mode="sub", repeat=rad(14, 2.9, "y"))]
    return "Blender: a red motor base with a flat control face, ringed knob, two buttons, vents and cord, a toothed coupling, a ribbed glass jug with spout, handle, measuring ticks and four-finned blades, and a lid with a measuring cap.", \
        tags("blender", {"Plastic": "plastic", "Clear_glass": "clear_glass", "Steel": "steel", "Plastic_lid": "plastic"},
             parts={"lid": {"layers": ["Plastic_lid"], "joint": "loose"}}, hollow=("Plastic", "Clear_glass")), \
        [lay("Plastic", plastic, .3), lay("Clear_glass", glass, .08, .1), lay("Steel", steel, .3, .6), lay("Plastic_lid", lid, .35)]


# ================================================================ microwave
@piece
def microwave():
    WHITE, WHITE2, LINE, INNER, DARK, CHR, TINT, MESH, PLATE = "#eceeef", "#d9dde0", "#aab0b6", "#aeb6bd", "#2a2e34", "#c6ccd1", "#26333d", "#6e8190", "#cde9f0"
    OPEN, HX, HZ = 55, -23.8, 15.2
    body = [box("shell", [0, 16, 0], [50, 29, 30], WHITE, round=.1),
            sub(box("cavity", [-6.2, 16, 8], [32.6, 21, 28], INNER, round=.08), blend=.3),
            grp("lines", [box("panel", [17.5, 16, 15], [11.6, 26, 1], LINE),
                          box("back_cover", [0, 16, -15], [42, 22, 1], LINE),
                          ], mode="seam", blend=.35),
            box("side_vent", [25, 21, -8], [1.4, .8, 11], DARK, mode="sub", repeat=lin(1, 6, 1, 0, 1.6, 0), round=.5),
            box("side_vent_l", [-25, 12, -10], [1.4, .8, 8], DARK, mode="sub", repeat=lin(1, 4, 1, 0, 1.6, 0), round=.5),
            box("back_vent", [8, 24, -15], [1.1, 4.4, 1.4], DARK, mode="sub", repeat=lin(9, 1, 1, 2.2, 0, 0), round=.5),
            sub(box("screen_sink", [17.5, 25, 15], [8.6, 4.2, 1.2], "#1d2a26", round=.2)),
            box("screen", [17.5, 25, 14.5], [8, 3.6, .5], "#25403a", round=.2),
            box("screen_glint", [15.6, 25.9, 14.8], [2.6, .45, .2], "#7fd8c0", round=.5),
            grp("foot", [cyl("pad", [21, .9, 12], 1.8, 1.8, DARK, round=.3), cyl("pad_b", [21, .9, -12], 1.8, 1.8, DARK, round=.3)], mirror="x"),
            box("release", [17.5, 4.6, 15.2], [8.4, 2.6, 1.2], WHITE2, round=.35),
            box("guide", [-6.2, 5.9, 1], [3, 1.4, 3], LINE, round=.3)]
    for i, (y, a) in enumerate(((18.8, -40), (11, 55))):
        body.append(cyl(f"knob_ring{i}", [17.5, y, 15.1], 3.7, .7, LINE, axis="z", round=.3))
        body.append(grp(f"knob{i}", [cyl("cap", [0, 0, .7], 2.9, 2.2, CHR, axis="z", round=.25),
                                     box("grip", [0, 0, 2], [1.3, 5.4, 1.2], CHR, round=.5),
                                     box("mark", [0, 1.7, 2.7], [.5, 1.6, .4], DARK, round=.3)], at=[17.5, y, 15], rotate=[0, 0, a]))
        for j, b in enumerate((-90, -30, 30, 90)):
            body.append(cyl(f"dot{i}{j}", [17.5+4.6*math.sin(math.radians(b)), y+4.6*math.cos(math.radians(b)), 14.9], .38, .6, DARK, axis="z"))
    # turntable: a dished glass plate on its hub
    plate = [cyl("plate", [-6.2, 7.3, 1], 13.6, 1.1, PLATE, round=.4),
             cyl("dish", [-6.2, 8.2, 1], 12.2, 1.0, "#e6f6fa", mode="sub"),
             ring("inner_ring", 7.4, 8.0, 7.2, 6.4, PLATE, at=[-6.2, 0, 1]),
             cyl("hub", [-6.2, 6.3, 1], 3.2, 1.6, PLATE, round=.2)]
    # door, built shut with its hinge edge at x = 0, then swung open
    W = 35.6
    swing = lambda n, kids: grp(n, kids, at=[HX, 0, HZ], rotate=[0, -OPEN, 0])
    door = [swing("leaf", [box("slab", [W/2, 16, .9], [W, 26.4, 2.4], WHITE, round=.18),
                           sub(box("window_cut", [W/2-1.4, 16.2, 1], [W-9, 18.4, 8], DARK, round=.12)),
                           ring("bevel", -.4, .5, 1, .5, LINE) if False else box("sill_line", [W/2-1.4, 4.6, 2.2], [W-9, .4, .6], LINE, mode="sub"),
                           grp("hinge", [cyl("barrel", [.3, 9.4, .6], 1.0, 3.6, CHR, round=.2)], at=[0, 16, 0]) if False else cyl("hinge_lo", [.5, 5.6, .5], 1.05, 4, CHR, round=.2),
                           cyl("hinge_hi", [.5, 26.4, .5], 1.05, 4, CHR, round=.2),
                           box("handle", [W-2.8, 16, 4], [1.9, 19, 1.7], CHR, round=.6),
                           grp("posts", [box("post", [W-2.8, 8, 2.6], [1.5, 1.8, 2.4], CHR, round=.3), box("post2", [W-2.8, 24, 2.6], [1.5, 1.8, 2.4], CHR, round=.3)])])]
    wx, ww = W/2-1.4, W-9
    pane = [swing("pane", [box("glass", [wx, 16.2, .55], [ww+.8, 19.2, .8], TINT),
                           box("mesh_v", [wx, 16.2, .95], [.26, 17, .25], MESH, repeat=lin(13, 1, 1, ww/13.6, 0, 0)),
                           box("mesh_h", [wx, 16.2, .95], [ww-1.6, .26, .25], MESH, repeat=lin(1, 9, 1, 0, 1.9, 0)),
                           box("glint", [7.5, 21.6, 1.15], [.9, 6.4, .25], "#a9c2d0", rotate=[0, 0, -38], round=.4)])]
    return "Microwave: a white oven with its windowed door swung partly open on two hinges, mesh in the window, bar handle on posts, the dished glass turntable inside, two ridged knobs with dot scales, a dark little screen, release bar, vent slots and four feet.", \
        tags("microwave", {"Steel": {"material": "steel", "finish": ["painted"]}, "Steel_door": {"material": "steel", "finish": ["painted"]},
                           "Clear_glass_door": "clear_glass", "Clear_glass": "clear_glass"},
             parts={"door": {"layers": ["Steel_door", "Clear_glass_door"], "joint": "hinge", "pivot": [round(HX*.01, 4), .16, round(HZ*.01, 4)], "axis": [0, 1, 0]}}, hollow=("Steel", "Steel_door")), \
        [lay("Steel", body, .35, .2), lay("Steel_door", door, .35, .2), lay("Clear_glass_door", pane, .08, .1), lay("Clear_glass", plate, .08, .1)]


# ================================================================ dishwasher
@piece
def dishwasher():
    WHITE, WHITE2, LINE, TUB, TUB2, DARK, CHR, WIRE, BLUE, CREAM, CORAL = "#eef0f1", "#d5dade", "#a7aeb5", "#b9c1c8", "#98a2ab", "#2c3036", "#c6ccd1", "#e3e7ea", "#4f8fd0", "#f4efe2", "#e06c5c"
    body = [box("shell", [0, 44.5, 0], [60, 82, 58], WHITE, round=.06),
            sub(box("tub", [0, 43.5, 8], [53, 63, 68], TUB, round=.06), blend=.5),
            sub(box("toe", [0, 4, 30], [52, 7, 8], DARK)),
            grp("lines", [box("strip", [0, 81, 29], [62, .1, 3], LINE), box("side_panel", [0, 44, -2], [61, 70, 44], LINE)], mode="seam", blend=.5),
            box("strip_plate", [0, 80.4, 29], [56, 8.2, 1.4], WHITE2, round=.25),
            sub(box("grip", [0, 76.6, 30], [20, 2.4, 2.6], DARK, round=.5), blend=.2),
            box("display", [-13, 81.6, 29.8], [11, 3.6, .8], "#243a40", round=.2),
            box("light", [-16.5, 81.6, 30.3], [1.6, .8, .4], "#7fe0c8", round=.4),
            cyl("button", [9, 81.4, 29.8], 1.4, 1.4, CHR, axis="z", round=.35, repeat=lin(4, 1, 1, 4.2, 0, 0)),
            cyl("power", [-24, 81.4, 29.8], 1.8, 1.6, BLUE, axis="z", round=.35),
            grp("foot", [cyl("pad", [25, 2, 22], 2.4, 4, DARK, round=.2), cyl("pad_b", [25, 2, -23], 2.4, 4, DARK, round=.2)], mirror="x"),
            # runners for the two racks, and the slots they ride in
            grp("runner", [box("low", [26, 19.6, 3], [2.4, 1.8, 50], CHR, round=.4), box("high", [26, 52, 2], [2.4, 1.8, 48], CHR, round=.4)], mirror="x"),
            box("drain", [-13, 12.4, -8], [13, 1.2, 13], TUB2, round=.3),
            box("slot", [-13, 13.1, -8], [1, 1, 10], DARK, mode="sub", repeat=lin(5, 1, 1, 2.3, 0, 0)),
            # spray arm on the tub floor
            cyl("arm_hub", [0, 13.6, 2], 3.6, 3.4, DARK, round=.25),
            grp("arm", [box("blade", [0, 0, 0], [38, 1.7, 4.6], CHR, round=.6), box("jet", [0, .9, 0], [1.6, .7, 2], DARK, mode="sub", repeat=lin(5, 1, 1, 7.6, 0, 0))], at=[0, 15.6, 2], rotate=[0, 28, 0])]
    # upper rack, pushed in
    for x in (-23, -15.3, -7.7, 0, 7.7, 15.3, 23):
        body.append(rod(f"u_long{x}", (x, 52.5, -22), (x, 52.5, 24), .45, WIRE))
    for z in (-22, -7, 8, 24):
        body.append(rod(f"u_cross{z}", (-25.5, 52.6, z), (25.5, 52.6, z), .5, WIRE))
    body += [rod("u_rim_f", (-25.5, 59, 24), (25.5, 59, 24), .7, WIRE),
             grp("u_side", [rod("rim", (25, 59, -22), (25, 59, 24), .6, WIRE), rod("post", (25, 52, 24), (25, 59.4, 24), .6, WIRE), rod("post_b", (25, 52, -22), (25, 59.4, -22), .6, WIRE), rod("post_m", (25, 52, 1), (25, 59, 1), .5, WIRE)], mirror="x")]
    # door folded down, inner face up
    HY, HZ = 10, 29
    door = [box("slab", [0, 9, 62.4], [58, 4.4, 66], WHITE, round=.3),
            sub(box("liner", [0, 12, 60], [51, 2.8, 55], TUB, round=.2), blend=.4),
            box("liner_step", [0, 10.4, 56], [44, 1.6, 40], TUB, round=.3),
            box("disp", [-10, 11.6, 52], [15, 2.2, 11], WHITE2, round=.3), box("disp_lid", [-12.4, 13, 52], [7, 1, 8], CHR, round=.3),
            cyl("disp_pod", [-6, 12.8, 52], 2.7, 1.2, BLUE, round=.4),
            cyl("salt_cap", [13, 11.4, 45], 3.6, 2, WHITE2, round=.3), box("salt_grip", [13, 12.6, 45], [5.2, .9, 1.4], CHR, round=.4),
            box("lip", [0, 11.6, 93.4], [56, 2.4, 3], WHITE2, round=.5),
            grp("hinge", [cyl("pin", [27, HY, HZ+.4], 2.2, 5, CHR, axis="x", round=.3), box("arm", [27.4, 11, HZ+5], [2.2, 3.4, 10], CHR, round=.4)], mirror="x")]
    # lower rack pulled out
    z0, z1, y0, y1 = 24, 76, 21.5, 33
    rack = []
    for x in (-24, -18, -12, -6, 0, 6, 12, 18, 24):
        rack.append(rod(f"long{x}", (x, y0, z0), (x, y0, z1), .5, WIRE))
    for z in (24, 33, 42, 51, 60, 68, 76):
        rack.append(rod(f"cross{z}", (-25, y0+.2, z), (25, y0+.2, z), .5, WIRE))
    rack += [grp("side", [rod("rim", (25, y1, z0), (25, y1, z1), .85, WIRE, round=1), rod("base", (25, y0, z0), (25, y0, z1), .7, WIRE),
                          rod("upright", (25, y0, 50), (25, y1, 50), .55, WIRE, repeat=None) if False else rod("p0", (25, y0, z0), (25, y1+.6, z0), .7, WIRE),
                          rod("p1", (25, y0, 37), (25, y1, 37), .55, WIRE), rod("p2", (25, y0, 50), (25, y1, 50), .55, WIRE),
                          rod("p3", (25, y0, 63), (25, y1, 63), .55, WIRE), rod("p4", (25, y0, z1), (25, y1+.6, z1), .7, WIRE),
                          cyl("wheel", [26, y0, 30], 1.8, 1.8, DARK, axis="x", round=.3), cyl("wheel2", [26, y0, 44], 1.8, 1.8, DARK, axis="x", round=.3)], mirror="x"),
             rod("rim_front", (-25, y1, z1), (25, y1, z1), .85, WIRE), rod("rim_back", (-25, y1, z0), (25, y1, z0), .85, WIRE),
             box("grip", [0, y1, z1+.4], [13, 2.4, 2], BLUE, round=.6)]
    for x in (-12.5, 0, 12.5):
        rack.append(rod(f"front_up{x}", (x, y0, z1), (x, y1, z1), .55, WIRE))
    for z in (z0,):
        for x in (-12.5, 0, 12.5):
            rack.append(rod(f"back_up{x}", (x, y0, z), (x, y1, z), .55, WIRE))
    for x in (-21.5, -17, -12.5, -8, -3.5):         # tines between the plates
        rack.append(rod(f"tine{x}", (x, y0, 37), (x, y0+6, 37), .45, WIRE, repeat=None) if False else rod(f"tine_a{x}", (x, y0, 39), (x, y0+6, 39), .45, WIRE))
        rack.append(rod(f"tine_b{x}", (x, y0, 61), (x, y0+6, 61), .45, WIRE))
    crockery = []
    for i, x in enumerate((-19.3, -14.8, -10.3, -5.8)):
        col = CREAM if i % 2 == 0 else BLUE
        r = 11.5 if i % 2 == 0 else 10.4
        crockery.append(grp(f"plate{i}", [cyl("disc", [0, 0, 0], r, 1.5, col, axis="x", round=.4),
                                          cyl("well", [1.0, 0, 0], r-2.6, 1.0, col, axis="x", mode="sub"),
                                          cyl("centre", [.5, 0, 0], r-5, .7, CORAL if i % 2 == 0 else CREAM, axis="x", round=.4)],
                            at=[x, y0+r, 50], rotate=[0, 0, -6]))
    for i, (x, z, col) in enumerate(((7, 34, CORAL), (18, 34, CREAM), (7, 47, BLUE), (18, 47, CORAL), (7, 61, CREAM))):
        crockery.append(grp(f"mug{i}", [lathe_y("cup", [(4.6, 0), (4.5, 6), (4.1, 8.4), (3.2, 9)], col),
                                        lathe_y("in", [(3.9, -.5), (3.8, 6), (2.6, 8)], col) | {"mode": "sub"},
                                        ring("handle", -.55, .55, 3.0, 1.7, col, at=[4.6, 4.3, 0], rotate=[90, 0, 0])], at=[x, y0+.2, z]))
    crockery.append(grp("bowl", [lathe_y("o", [(3.4, 0), (6.2, 2.2), (7, 5)], BLUE), lathe_y("i", [(2.4, 1), (5.2, 3), (6.2, 6)], CREAM) | {"mode": "sub"}], at=[17, y0+.2, 64]))
    return "Dishwasher: a white machine with control strip, display and buttons, its door folded down on two hinges with dispenser and salt cap, a lower wire rack pulled out with plates standing between tines and mugs and a bowl, a spray arm and filter on the tub floor, and an upper rack inside.", \
        tags("dishwasher", {"Steel": {"material": "steel", "finish": ["painted"]}, "Steel_door": {"material": "steel", "finish": ["painted"]},
                            "Steel_rack": "steel", "Ceramic_plates": "ceramic"},
             parts={"door": {"layers": ["Steel_door"], "joint": "hinge", "pivot": [0, HY*.01, HZ*.01], "axis": [1, 0, 0]},
                    "rack": {"layers": ["Steel_rack", "Ceramic_plates"], "joint": "slide", "pivot": [0, .215, .5], "axis": [0, 0, 1]}}, hollow=("Steel", "Steel_door", "Steel_rack")), \
        [lay("Steel", body, .35, .3), lay("Steel_door", door, .35, .3), lay("Steel_rack", rack, .3, .5), lay("Ceramic_plates", crockery, .25)]


# ================================================================ printer
@piece
def printer():
    WHITE, WHITE2, GREY, GREY2, DARK, LINE, PAP = "#e9ebec", "#d3d7da", "#8b929a", "#6d747d", "#2e3238", "#a9afb5", "#fbfaf6"
    body = [box("shell", [0, 7.6, 0], [44, 13.6, 30], WHITE, round=.22),
            sub(box("mouth", [0, 6.4, 13], [30, 6.6, 18], DARK, round=.2), blend=.3),
            box("belt", [0, 2.4, 0], [45, .5, 31], LINE, mode="sub"),
            box("vent", [22, 7, -6], [1.4, .6, 9], DARK, mode="sub", repeat=lin(1, 5, 1, 0, 1.3, 0), round=.5),
            box("port", [13, 6, -15], [3.2, 2.2, 2], DARK, mode="sub", round=.2), box("port2", [7.5, 6, -15], [2.2, 2.6, 2], DARK, mode="sub", round=.4),
            grp("foot", [box("pad", [18, .6, 11.5], [4, 1.2, 4], DARK, round=.4), box("pad_b", [18, .6, -11.5], [4, 1.2, 4], DARK, round=.4)], mirror="x"),
            # front flap seam and the card slot
            box("flap", [0, 11.6, 15], [15, 1.4, 1.2], WHITE2, round=.5),
            sub(box("card", [17.4, 7.4, 15.2], [3.6, .8, 2], DARK, round=.3)), sub(box("card2", [17.4, 5.6, 15.2], [2, .8, 2], DARK, round=.3))]
    lid = [box("lid", [2.5, 15.3, -1], [37, 2.6, 26], GREY, round=.45),
           box("lid_top", [2.5, 16.55, -1], [33, .7, 22], GREY2, round=.5),
           box("lid_grip", [2.5, 15.2, 12.4], [9, 1.1, 1.6], GREY2, round=.5),
           grp("lid_hinge", [box("knuckle", [-7, 15, -14], [6, 2, 2], DARK, round=.5)], at=[0, 0, 0]), box("lid_hinge2", [12, 15, -14], [6, 2, 2], DARK, round=.5)]
    panel = [grp("panel", [box("plate", [0, 0, 0], [5.6, 1.2, 17], WHITE2, round=.4),
                           box("screen", [0, .65, -4.6], [4.2, .5, 4.6], "#2b4a5c", round=.2),
                           box("shine", [-.9, .93, -5.4], [1.4, .15, .7], "#8fc3dc", round=.4),
                           cyl("start", [0, .8, 4.8], 1.5, .9, "#4fae62", round=.35),
                           cyl("b1", [-1.3, .7, 1.2], .9, .8, DARK, round=.35), cyl("b2", [1.3, .7, 1.2], .9, .8, DARK, round=.35),
                           cyl("b3", [0, .7, 7.4], .75, .7, "#d9694c", round=.35)], at=[-18.6, 14.7, -1])]
    tray = [box("out_floor", [0, 3.2, 16], [28.4, 1.2, 20], GREY2, round=.3),
            box("out_ext", [0, 3.2, 26.5], [17, 1.0, 6], GREY, round=.4),
            box("out_stop", [0, 4.2, 29], [9, 2.4, 1.6], GREY2, round=.5),
            grp("out_rail", [box("rail", [13.9, 4.2, 18.6], [1.2, 1.8, 13], GREY, round=.4)], mirror="x")]
    # paper support at the back, leaning
    support = [grp("support", [box("back", [0, 7, -.9], [27, 14, 1.3], GREY, round=.3),
                               box("ext", [0, 14.4, -.9], [15, 5, 1.1], GREY2, round=.4),
                               grp("guide", [box("g", [12.4, 6, .2], [1.5, 9, 1.8], GREY2, round=.4)], mirror="x")],
                  at=[0, 14.2, -12.4], rotate=[-16, 0, 0]),
               box("slot_lip", [0, 14.6, -13.2], [28, 1.8, 3.2], GREY2, round=.4)]
    paper = [grp("stack", [box("sheets", [0, 10.4, -.05], [21.4, 20, .75], PAP, round=.1)], at=[0, 14.2, -12.4], rotate=[-16, 0, 0])]
    # printed sheet in the front tray with a little picture and lines
    sheet = [box("sheet", [0, 4.0, 17.2], [21, .45, 19.6], PAP),
             box("lip_sheet", [0, 3.9, 8], [21, .4, 3], PAP)]
    Y = 4.25
    art = [box("sky", [0, Y, 20.8], [16, .14, 9], "#a9d4f0"),
           cyl("sun", [4.6, Y+.06, 18.8], 1.6, .14, "#f4bb2c"),
           grp("hill", [cyl("h", [-3.4, Y+.06, 25.4], 4.4, .14, "#5fae5a"), box("cut", [0, Y, 25.4], [20, 2, 20], "#5fae5a", mode="intersect") if False else box("keep", [-3.4, Y+.06, 23], [10, 1, 4.6], "#5fae5a", mode="intersect")]),
           box("ground", [0, Y+.06, 24.4], [16, .14, 1.8], "#3f8f4a"),
           box("line1", [-1, Y, 14.6], [14, .14, .7], GREY2), box("line2", [-2.5, Y, 12.8], [11, .14, .7], GREY2), box("line3", [-.5, Y, 11], [15, .14, .7], GREY2)]
    return "Printer: a white desktop printer with rounded case, grey scanner lid on hinges, control panel with screen and buttons, paper standing in the leaning rear support with guides, a printed sheet with a sun and hill picture and lines in the front tray, vents, ports and feet.", \
        tags("printer", {"Plastic": "plastic", "Paper": "paper"}, hollow=("Plastic",)), \
        [lay("Plastic", body+lid+panel+tray+support, .35), lay("Paper", paper+sheet+art, .8)]


# ================================================================ vacuum cleaner
def path_pts(ctrl, step):
    from he01 import curve
    c = curve(ctrl, 40)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    t = np.arange(0, s[-1]+1e-6, step)
    return np.column_stack([np.interp(t, s, c[:, i]) for i in range(3)])


@piece
def vacuum_cleaner():
    RED, RED2, DARK, DARK2, GREY, CHR, GLASS, CONE, BLK = "#d2332c", "#a82721", "#2a2d32", "#454a52", "#8b929b", "#c3c9cf", "#b4cdd8", "#5b6470", "#17181b"
    # floor head
    head = grp("head", [box("shell", [0, 5.6, 7], [31, 7.6, 24], RED, round=.45),
                        clip("slope", (0, 7.2, 18), unit(V(0, 13, 3.4)), RED, mode="intersect", blend=1),
                        sub(box("roller_bay", [0, 2, 17.6], [25, 6.4, 7], BLK, round=.3), blend=.3),
                        sub(box("window", [0, 9.4, 13], [17, 2.4, 6], BLK, round=.4), blend=.4)])
    plastic = [head,
               box("bumper", [0, 2.6, 7], [32.4, 2.4, 25.4], DARK, round=.55) | {"name": "bumper"},
               ]
    plastic[1] = grp("bumper", [box("band", [0, 2.6, 7], [32.4, 2.4, 25.4], DARK, round=.55),
                                box("bay", [0, 2, 18], [25, 6.4, 8], BLK, mode="sub", round=.3)])
    plastic += [cyl("roller", [0, 3, 16.6], 2.2, 24.6, DARK2, axis="x", round=.15),
                grp("tuft", [box("row", [0, 0, 2.2], [1, .9, 1], "#d8dde2", round=.3)], at=[0, 3, 16.6], repeat=lin(11, 1, 1, 2.1, 0, 0)),
                box("tuft_up", [1, 4.5, 18.1], [1, .9, 1], "#d8dde2", round=.3, repeat=lin(10, 1, 1, 2.1, 0, 0)),
                cyl("window_roll", [0, 7.6, 12.6], 1.5, 16, DARK2, axis="x"),
                box("stripe", [0, 8.6, 12.7], [15, .8, 1], "#d8dde2", round=.4, rotate=[0, 6, 0]),
                box("pedal", [8, 8.6, -4.2], [6, 2.2, 5], GREY, round=.45),
                grp("yoke", [box("ear", [8.4, 9.5, -3.6], [3.4, 9, 6], RED2, round=.5)], mirror="x"),
                cyl("joint", [0, 11.6, -3.6], 3.9, 13.6, DARK, axis="x", round=.2),
                grp("joint_cap", [cyl("cap", [10.3, 11.6, -3.6], 2.1, 1.2, CHR, axis="x", round=.4)], mirror="x"),
                rod("neck", (0, 11.6, -3.6), (0, 20, -4), 3.2, DARK, round=.2),
                ring("neck_band", 15, 16.4, 3.8, 2.6, GREY, at=[0, 0, -3.85])]
    rubber = [grp("wheel", [cyl("tyre", [16.3, 4.6, -3.4], 4.6, 3.2, DARK, axis="x", round=.45),
                            cyl("dish", [18, 4.6, -3.4], 2.8, 1.2, BLK, axis="x", mode="sub")], mirror="x"),
              grp("front_wheel", [cyl("w", [13.4, 1.4, 14], 1.4, 2.4, BLK, axis="x", round=.4)], mirror="x")]
    steel = [cyl("axle", [0, 4.6, -3.4], .9, 33, CHR, axis="x"),
             grp("hub", [cyl("h", [17.6, 4.6, -3.4], 1.5, 1.2, CHR, axis="x", round=.4)], mirror="x"),
             cyl("wand", [0, 80, -5], 1.9, 34, CHR, round=.1)]
    # motor body, cup and top cap
    cz = -2.6
    plastic += [lathe_y("motor", [(3.4, 18), (7.4, 20), (8.8, 24), (8.8, 31), (8.2, 34.4)], RED) | {"at": [0, 26.2, cz]},
                box("motor_spine", [0, 45, -10.4], [10, 46, 5.6], RED, round=.45),
                box("filter_door", [0, 26, 6.2], [9, 8, 1.6], DARK, round=.4),
                box("slit", [0, 26, 7], [6.6, .7, 1.2], BLK, mode="sub", repeat=lin(1, 4, 1, 0, 1.6, 0), round=.5),
                cyl("cup_base", [0, 35.4, cz], 8.6, 2.4, DARK, round=.25),
                ring("cup_band", 57.6, 60, 8.55, 7, DARK, at=[0, 0, cz]),
                lathe_y("cap", [(8.4, 59.6), (8.6, 63), (7.4, 67.4), (4.4, 70), (2.9, 71)], RED) | {"at": [0, 65.3, cz]},
                box("latch", [0, 61.6, 6], [5, 2.6, 2.4], CHR, round=.4),
                box("cap_line", [0, 63.8, cz], [19, .4, 19], RED2, mode="sub"),
                cyl("wand_socket", [0, 66.5, -5], 3, 8, DARK, round=.2),
                ring("wand_collar", 94, 97.4, 2.8, 1.5, DARK, at=[0, 0, -5]),
                box("switch", [0, 44, -13.4], [4, 6, 1.6], DARK, round=.4)]
    glass = [lathe_y("cup", [(7.9, 36), (8.2, 38), (8.25, 58), (8.1, 58.4)], GLASS) | {"at": [0, 47.2, cz]}]
    # the cyclone inside, drawn tinted on the front of the cup
    skin = lambda n, col, shape: grp(n, [lathe_y("skin", [(8.45, 37), (8.5, 57.4)], col) | {"at": [0, 47.2, cz]}, {**shape, "mode": "intersect"},
                                         clip("front", (0, 40, cz+3), (0, 0, -1), col, mode="intersect")])
    cone = grp("cone", [box("c", [0, 46, cz+8], [10.4, 13, 14], CONE, round=.1), clip("l", (-1.4, 39.5, 0), unit(V(-13, -3.8, 0)), CONE, mode="intersect"),
                        clip("r", (1.4, 39.5, 0), unit(V(13, -3.8, 0)), CONE, mode="intersect")])
    plastic += [skin("cyclone", CONE, cone),
                skin("cyclone_top", DARK2, box("t", [0, 54.6, cz+8], [12, 3.6, 14], DARK2, round=.2)),
                skin("cyclone_slots", BLK, box("s", [0, 54.6, cz+8], [.8, 2.4, 14], BLK, repeat=lin(6, 1, 1, 1.8, 0, 0))),
                skin("cyclone_tip", DARK, box("t2", [0, 38.6, cz+8], [4, 2.4, 14], DARK))]
    # handle loop at the top
    plastic += [tube("handle", [(0, 96, -5, 2.1), (0, 101, -5.6, 2), (0, 108.4, -7.6, 2), (0, 111, -3.6, 2.1), (0, 109.4, 1.4, 2.2), (0, 104.6, 1.6, 1.9), (0, 102, -1.6, 1.7), (0, 100.6, -5.4, 1.6)], DARK),
                tube("grip", [(0, 110.8, -5.2, 2.5), (0, 110.9, -2.4, 2.55), (0, 109.6, 1, 2.5)], RED),
                box("trigger", [0, 107.6, -2], [1.6, 2.4, 3], RED2, round=.5)]
    # cable hooks on the back of the wand and the cable wound on them
    plastic += [grp("hook_hi", [box("stem", [0, 93, -8], [2.4, 2.4, 4.4], DARK, round=.4), box("lip", [0, 94.6, -10.4], [2.4, 5, 1.8], DARK, round=.5)]),
                grp("hook_lo", [box("stem", [0, 73, -8], [2.4, 2.4, 4.4], DARK, round=.4), box("lip", [0, 71.4, -10.4], [2.4, 5, 1.8], DARK, round=.5)])]
    for i, (dx, dz, top, bot, w) in enumerate(((0, -8.3, 95.6, 70.6, 4.6), (1.0, -9.2, 96.1, 69.8, 5.4), (-1.0, -8.8, 95.9, 70.2, 3.6))):
        pts = [(dx, top, dz), (dx+w*.75, top-2, dz), (dx+w, top-8, dz), (dx+w, bot+8, dz), (dx+w*.75, bot+2, dz), (dx, bot, dz),
               (dx-w*.75, bot+2, dz), (dx-w, bot+8, dz), (dx-w, top-8, dz), (dx-w*.75, top-2, dz), (dx, top, dz)]
        rubber.append(tube(f"cable{i}", [(*p, .55) for p in pts], BLK))
    rubber.append(tube("cable_tail", [(4.4, 75, -8.6, .55), (5.6, 66, -11, .55), (4, 52, -13.6, .55), (1.4, 44, -13.6, .55)], BLK))
    # corrugated hose down the side
    hp = path_pts([(4, 68.5, -7), (10.4, 72, -7), (13.6, 66, -7), (13.4, 50, -7.4), (12.8, 34, -7.4), (11, 24, -8), (6.4, 21, -8.4)], 1.0)
    hose = tube("hose", [(*p, 1.85 if i % 2 else 1.4) for i, p in enumerate(hp)], DARK2)
    hose["curvature"] = 1
    rubber.append(hose)
    plastic += [rod("hose_in", (2, 67.5, -6), (5.4, 69.4, -7), 2.3, DARK, round=.2), rod("hose_out", (3, 21, -7.6), (7.4, 21, -8.6), 2.3, DARK, round=.2),
                box("hose_clip", [8, 50, -8.6], [9, 2.4, 2.4], DARK, round=.4)]
    return "Upright vacuum cleaner: red floor head with a bristle roller, inspection window, bumper, pedal and two big wheels, a neck joint in a yoke, motor body with filter slits, smoky dust cup with its cyclone, a metal wand with a loop handle, cable wound on two hooks and a corrugated hose.", \
        tags("vacuum_cleaner", {"Plastic": "plastic", "Clear_glass": "clear_glass", "Steel": "steel", "Rubber": "rubber"}, hollow=("Plastic", "Clear_glass", "Steel")), \
        [lay("Plastic", plastic, .3), lay("Clear_glass", glass, .08, .1), lay("Steel", steel, .3, .6), lay("Rubber", rubber, .7)]


# ================================================================ stapler
@piece
def stapler():
    RED, RED2, RED3, CHR, CHR2, DARK = "#d3342b", "#ab2620", "#86191a", "#cdd3d8", "#8f979f", "#26282d"
    PIV = (-6.5, 4.5)
    end = lambda n, x0, x1, y, h, w, c, **k: grp(n, [box("mid", [(x0+x1)/2, y, 0], [x1-x0-w, h, w], c), cyl("a", [x0+w/2, y, 0], w/2, h, c), cyl("b", [x1-w/2, y, 0], w/2, h, c)], **k)
    base = [grp("plate", [box("slab", [0, 1.2, 0], [17.2, 1.5, 4.4], RED, round=.55),
                          box("well", [5.4, 2.1, 0], [4.2, 1.1, 2.7], RED3, mode="sub", round=.25),
                          box("groove", [-1.2, 1.2, 0], [13, .22, 4.8], RED3, mode="seam", blend=.12) if False else box("groove", [0, 1.25, 0], [18, .16, 5], RED3, mode="sub")]),
            grp("tower", [box("cheek", [-6.4, 3.3, 1.75], [3.9, 4, .9], RED, round=.6, mirror="z"),
                          box("bridge", [-7.5, 2.7, 0], [1.7, 2.4, 3.4], RED, round=.5)])]
    rubber = [grp("foot", [box("pad", [0, .35, 0], [16.6, .7, 4.0], DARK, round=.45)])]
    steel = [box("anvil", [5.4, 1.85, 0], [3.9, .7, 2.4], CHR, round=.2),
             box("crimp", [5.4, 2.25, 0], [.5, .4, 1.6], CHR2, mode="sub", round=.5, repeat=lin(2, 1, 1, 1.3, 0, 0)),
             cyl("anvil_pin", [3.8, 2.2, 0], .34, .25, CHR2),
             cyl("pivot_pin", [PIV[0], PIV[1], 0], .62, 4.9, CHR, axis="z", round=.4)]
    # the arm, modelled shut and lifted a little about the pin
    swing = lambda n, kids: grp(n, [grp(n+"_s", kids, at=[-PIV[0], -PIV[1], 0])], at=[PIV[0], PIV[1], 0], rotate=[0, 0, 8])
    top = unit(V(.55, 7, 0)); nose = unit(V(1, .8, 0))
    shell = [box("shell", [.9, 5.4, 0], [15.8, 3.1, 4.1], RED, round=.6),
             clip("top_slope", (8, 6.1, 0), top, RED, mode="intersect", blend=.5),
             clip("nose", (8.8, 5.8, 0), nose, RED, mode="intersect", blend=.6),
             sub(box("channel", [1.8, 3.6, 0], [14.6, 1.9, 2.9], RED3), blend=.1),
             box("cap_line", [-3.6, 6, 0], [.16, 4, 5], RED3, mode="sub"),
             box("side_line", [2.4, 4.75, 0], [11, .24, 5], RED2, mode="seam", blend=.14) if False else box("side_recess", [1.4, 5.1, 2.25], [9.6, .5, .6], RED3, mode="sub", round=.5, mirror="z")]
    press = [box("grip_pad", [4.2, 6.75, 0], [5.6, .55, 2.9], RED2, round=.5, rotate=[0, 0, -4.5])]
    mag = [box("rail", [1.3, 3.55, 0], [13.4, 1.5, 2.45], CHR, round=.12),
           sub(box("trough", [.6, 4.1, 0], [11.4, 1.6, 1.7], CHR2)),
           box("window", [-.2, 3.6, 1.25], [8.4, .7, .5], DARK, mode="sub", round=.4, mirror="z"),
           box("staple", [-.2, 3.6, 0], [.2, .7, 2.2], "#eef2f4", repeat=lin(22, 1, 1, .38, 0, 0)),
           box("nose_plate", [8.05, 3.9, 0], [.5, 2.1, 2.7], CHR2, round=.2),
           box("nose_slot", [8.35, 3.6, 0], [.4, 1.5, .3], DARK, mode="sub"),
           box("striker", [7.3, 2.75, 0], [1, .45, 1.9], CHR2, round=.2)]
    rivet = [grp("rivet", [cyl("head", [PIV[0], PIV[1], 2.45], .8, .4, CHR, axis="z", round=.5), cyl("dimple", [PIV[0], PIV[1], 2.7], .3, .3, CHR2, axis="z", mode="sub")], mirror="z")]
    return "Stapler: red desk stapler with its arm lifted a little on a riveted rear pin, rounded top shell with a pressing pad, steel magazine with a row of staples showing in its side windows, anvil plate with crimp grooves and rubber foot.", \
        tags("stapler", {"Plastic": "plastic", "Plastic_arm": "plastic", "Steel": "steel", "Steel_arm": "steel", "Rubber": "rubber"},
             parts={"arm": {"layers": ["Plastic_arm", "Steel_arm"], "joint": "hinge", "pivot": [PIV[0]*.01, PIV[1]*.01, 0], "axis": [0, 0, 1]}}), \
        [lay("Plastic", base, .3), lay("Plastic_arm", [swing("arm", [grp("top", shell), *press])], .3), lay("Steel", steel+rivet, .28, .7),
         lay("Steel_arm", [swing("magazine", [grp("mag", mag)])], .28, .7), lay("Rubber", rubber, .8)]


# ================================================================ high chair
@piece
def high_chair():
    WOOD, WOOD2, WOOD3, PAD, PAD2, TRAY, TRAY2, STRAP, BUCKLE = "#c98f52", "#b67c41", "#8d5c2c", "#d6433a", "#aa2e29", "#f2f3f1", "#d5dade", "#454b57", "#c3c9cf"
    lerp = lambda a, b, t: V(*a)+(V(*b)-V(*a))*t
    front = ((25, 0, 25), (18.5, 71, 13)); back = ((25, 0, -27), (16.5, 96, -20))
    def at_y(leg, y, s=1):
        a, b = leg; p = lerp(a, b, y/b[1]); return (p[0]*s, p[1], p[2])
    def leg(n, ends):
        a, b = ends
        prof = [(0, 1.7), (.07, 1.9), (.2, 2.45), (.45, 2.8), (.68, 2.5), (.9, 2.3), (1, 2.3)]
        kids = [tube("shaft", [(*R(lerp(a, b, t)), r) for t, r in prof], WOOD)]
        for i, t in enumerate((.1, .135)):
            d = unit(V(*b)-V(*a)); c = lerp(a, b, t)
            kids.append(rod(f"turn{i}", c-d*.45, c+d*.45, 2.6 if i else 2.35, WOOD2, round=.6))
        return grp(n, kids)
    wood = [grp("leg_f", [leg("leg", front), clip("floor", (0, 0, 0), (0, -1, 0), WOOD, mode="intersect")], mirror="x"),
            grp("leg_b", [leg("leg", back), clip("floor", (0, 0, 0), (0, -1, 0), WOOD, mode="intersect")], mirror="x")]
    for y, lab in ((17, "low"), (44, "mid")):
        wood.append(grp(f"side_{lab}", [rod("rung", at_y(front, y), at_y(back, y), 1.25, WOOD2)], mirror="x"))
    wood += [rod("rung_front", at_y(front, 14, -1), at_y(front, 14), 1.25, WOOD2), rod("rung_back", at_y(back, 24, -1), at_y(back, 24), 1.25, WOOD2)]
    fz = at_y(front, 28)[2]
    wood += [box("footrest", [0, 28, fz+1], [at_y(front, 28)[0]*2+4, 2.2, 10], WOOD, round=.4),
             box("foot_grip", [0, 29.1, fz+2.6], [30, .5, 1], WOOD3, mode="sub", round=.4, repeat=lin(1, 1, 3, 0, 0, 2.2)) if False else box("foot_grip", [0, 29.1, fz+1], [30, .5, .7], WOOD3, mode="sub", repeat=lin(1, 1, 3, 0, 0, 2.4)),
             box("seat_board", [0, 54.5, -2], [39, 3, 33], WOOD, round=.3),
             box("apron_f", [0, 51, 13.6], [36, 4.6, 2], WOOD2, round=.2),
             grp("apron_s", [box("apron", [17.6, 51, -2], [2, 4.6, 29], WOOD2, round=.2)], mirror="x"),
             grp("arm", [box("rest", [19.2, 71.4, -2.5], [5.6, 2.8, 35], WOOD, round=.55),
                         box("post", [18.2, 63, -4], [2.6, 15, 3.4], WOOD2, round=.45)], mirror="x")]
    # back: shaped top rail and slats on the leaning posts
    lean = math.degrees(math.atan2(7, 96))
    bz = lambda y: at_y(back, y)[2]
    wood += [grp("top_rail", [box("board", [0, 0, 0], [37, 12, 2.6], WOOD, round=.2),
                              cyl("arch_top", [0, -17, 0], 25, 3, WOOD, axis="z", mode="intersect"),
                              box("hand_hole", [0, .8, 0], [12, 3.2, 6], WOOD3, mode="sub", round=.9)], at=[0, 92.5, bz(92.5)], rotate=[-lean, 0, 0]),
             grp("low_rail", [box("board", [0, 0, 0], [34, 4.5, 2.2], WOOD2, round=.35)], at=[0, 63, bz(63)], rotate=[-lean, 0, 0]),
             grp("slats", [box("slat", [0, 0, 0], [4.4, 25, 1.4], WOOD, round=.3, repeat=lin(4, 1, 1, 7.6, 0, 0))], at=[0, 76, bz(76)-.2], rotate=[-lean, 0, 0])]
    wood += [grp("peg", [cyl("cap", [at_y(front, 50)[0]+2.3, 51, at_y(front, 50)[2]-1], .9, .8, WOOD3, axis="x", round=.5),
                         cyl("cap_b", [at_y(back, 51)[0]+2.3, 51, at_y(back, 51)[2]+1], .9, .8, WOOD3, axis="x", round=.5)], mirror="x")]
    pad = [grp("cushion", [box("pad", [0, 58, -1], [31, 4.8, 28], PAD, round=.7),
                           box("seam", [0, 60.4, -1], [26, 3, 23], PAD2, mode="seam", blend=.45),
                           box("mid_seam", [0, 60.4, -1], [.01, 3, 23], PAD2, mode="seam", blend=.4)]),
           grp("back_pad", [box("pad", [0, 0, 0], [27, 23, 4], PAD, round=.65),
                            box("seam", [0, 0, 2], [22, 18, 3], PAD2, mode="seam", blend=.45),
                            box("quilt", [0, 0, 2], [6.4, 30, 3], PAD2, mode="seam", blend=.4)], at=[0, 75.5, bz(75.5)+2.6], rotate=[-lean, 0, 0])]
    flat = lambda n, a, b: grp(n, [box("band", [0, 0, 0], [3, .8, float(np.linalg.norm(V(*b)-V(*a)))+.6], STRAP, round=.3)], at=R((V(*a)+V(*b))/2), rotate=euler(basis(unit(np.cross(unit(V(*b)-V(*a)), V(1, 0, 0))) * (1 if np.cross(unit(V(*b)-V(*a)), V(1, 0, 0))[1] > 0 else -1), unit(V(*b)-V(*a)))))
    cloth = [flat("waist_l", (-15.6, 60.5, -3), (-2, 61.2, 3)), flat("waist_r", (15.6, 60.5, -3), (2, 61.2, 3)),
             flat("crotch", (0, 61.2, 3), (0, 60.4, 13)), flat("crotch_down", (0, 60.6, 12.8), (0, 56, 14.6)),
             box("buckle", [0, 61.6, 3], [5.4, 1.4, 4], BUCKLE, round=.4), box("button", [0, 62.4, 3], [2.2, .6, 2], PAD, round=.5),
             grp("side_tab", [box("tab", [15.8, 58.5, -3], [1.2, 5, 3], STRAP, round=.3)], mirror="x")]
    # tray on the armrests
    tray = [box("tray", [0, 74.2, 16], [48, 2.8, 25], TRAY, round=.35),
            box("rim", [0, 76, 16], [48, 2.4, 25], TRAY, round=.45),
            sub(box("well", [0, 76.8, 16.6], [41, 3.6, 18.4], TRAY2, round=.4), blend=.4),
            box("belly", [0, 75.5, 1.8], [22, 7, 6], TRAY2, mode="sub", round=.9),
            sub(cyl("cup", [14.5, 75.6, 12.5], 4.2, 2.4, TRAY2), blend=.3),
            grp("runner", [box("slide", [19.2, 73.4, 1.5], [6.8, 3.2, 10], TRAY2, round=.4), box("latch", [23, 72.6, 6], [2, 2, 5], PAD2, round=.5)], mirror="x")]
    return "High chair: splayed turned wooden legs with rungs and a grooved foot rest, seat on aprons, armrests, a slatted back with an arched top rail and hand hole, quilted red seat and back pads, a three-point strap with buckle and a white tray with raised rim and cup well.", \
        tags("high_chair", {"Wood": "wood", "Plastic": "plastic", "Cloth": "cloth", "Plastic_tray": "plastic"},
             parts={"tray": {"layers": ["Plastic_tray"], "joint": "loose"}}), \
        [lay("Wood", wood, .55), lay("Plastic", pad, .55), lay("Cloth", cloth, .85), lay("Plastic_tray", tray, .3)]


# ================================================================ chalkboard
@piece
def chalkboard():
    WOOD, WOOD2, WOOD3, BOARD, CH, YEL, PINK, BLUE, GRN, STEEL, SPONGE = "#c99155", "#b57d43", "#8c5d30", "#2f5c46", "#eef0e8", "#f3d668", "#ef9bb0", "#8ec4ee", "#a5d68a", "#6e757d", "#f2c53d"
    a_f, a_b = math.degrees(math.atan2(22, 138)), math.degrees(math.atan2(24, 138))
    FZ, BZ = 22.0, -26.0
    Mf = lambda p: R(V(0, 0, FZ) + np.array([[1, 0, 0], [0, math.cos(math.radians(a_f)), math.sin(math.radians(a_f))], [0, -math.sin(math.radians(a_f)), math.cos(math.radians(a_f))]]) @ V(*p))
    front = lambda n, kids, **k: grp(n, kids, at=[0, 0, FZ], rotate=[-a_f, 0, 0], **k)
    floor = lambda nm: clip(nm, (0, 0, 0), (0, -1, 0), WOOD, mode="intersect")
    wood = [grp("front_legs", [front("leg", [box("stile", [38, 68, 0], [5.6, 144, 3.4], WOOD, round=.25)]), floor("floor")], mirror="x"),
            grp("back_legs", [grp("leg", [box("stile", [37, 68, 0], [4.6, 144, 3], WOOD2, round=.25)], at=[0, 0, BZ], rotate=[a_b, 0, 0]), floor("floor")], mirror="x"),
            front("frame", [box("top", [0, 134.5, 0], [72, 6, 3.4], WOOD, round=.25), box("bottom", [0, 57, 0], [72, 6, 3.4], WOOD, round=.25),
                            box("back_panel", [0, 95.8, -1.35], [71.4, 72.4, .9], WOOD2), box("back_batten", [0, 96, -2.2], [72, 4, 1.4], WOOD2, round=.3),
                            box("low_bar", [0, 22, 0], [72, 4.4, 2.4], WOOD2, round=.3),
                            box("shelf", [0, 52, 4.6], [83, 2.4, 10], WOOD, round=.25),
                            box("lip", [0, 53.8, 9], [83, 2.6, 1.6], WOOD2, round=.4),
                            grp("bracket", [box("b", [34, 49, 3], [2.4, 5, 5], WOOD2, round=.4)], mirror="x"),
                            grp("peg", [cyl("p", [38, y, 1.7], .9, .7, WOOD3, axis="z", round=.5) for y in (134.5, 57, 22)], mirror="x")]),
            rod("back_bar", (-37, 30, BZ+30*math.tan(math.radians(a_b))), (37, 30, BZ+30*math.tan(math.radians(a_b))), 1.4, WOOD2)]
    for i, (w) in enumerate(wood): pass
    steel = [grp("hinge", [box("leaf", [37.5, 137, -1.5], [4, 4, 5.4], STEEL, round=.35), cyl("pin", [37.5, 139.4, -2], 1, 5, STEEL, axis="x", round=.4)], mirror="x"),
             grp("stay", [rod("chain", Mf((38, 36, -1)), (37, 36, BZ+36*math.tan(math.radians(a_b))), .55, STEEL)], mirror="x")]
    slate = [front("board", [box("slate", [0, 95.8, -.3], [71.4, 72.4, 1.6], BOARD)])]
    z = .55
    line = lambda n, pts, c=CH, r=.62: [rod(f"{n}{i}", (p[0], p[1], z), (q[0], q[1], z), r, c, round=1) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    circ = lambda cx, cy, rr, n=14: [(cx+rr*math.cos(2*math.pi*i/n), cy+rr*math.sin(2*math.pi*i/n)) for i in range(n+1)]
    art = [*line("house", [(-24, 72), (-24, 91), (-4, 91), (-4, 72), (-24, 72)]), *line("roof", [(-27, 90), (-14, 103), (-1, 90)]),
           *line("door", [(-13, 72), (-13, 82), (-8, 82), (-8, 72)]), *line("window", [(-21, 80), (-16, 80), (-16, 85.5), (-21, 85.5), (-21, 80)]),
           *line("sun", circ(20, 115, 6.4), YEL, .75)]
    for i in range(8):
        a = math.radians(45*i+10)
        art += line(f"ray{i}", [(20+9*math.cos(a), 115+9*math.sin(a)), (20+13*math.cos(a), 115+13*math.sin(a))], YEL)
    art += [*line("ground", [(-31, 71), (-10, 70.4), (12, 71.4), (32, 70.6)], GRN),
            *line("trunk", [(17, 71), (17.6, 82)]), *line("crown", circ(17.6, 89, 7.4, 16), GRN, .7),
            *line("stem", [(28, 71), (28, 77)], GRN), *line("bloom", circ(28, 79.4, 2.3, 8), PINK, .8),
            *line("cloud", [(-25, 112), (-26, 117), (-21, 119), (-18, 123), (-12, 121), (-8, 118), (-9, 113), (-17, 111.6), (-25, 112)], BLUE),
            *line("bird", [(-2, 108), (1, 111), (3.4, 108.4), (6, 111), (9, 108)], CH, .55)]
    plaster = [front("drawing", [grp("art", art)]),
               front("sticks", [rod("chalk_white", (-22, 54.3, 6), (-13, 54.3, 6.6), 1.15, CH, round=.3), rod("chalk_pink", (-8, 54.3, 5), (-.5, 54.3, 7), 1.15, PINK, round=.3),
                                rod("chalk_yellow", (4, 54.3, 6.5), (11, 54.3, 6), 1.15, YEL, round=.3), rod("chalk_blue", (14, 54.3, 5.4), (19, 54.3, 6.2), 1.15, BLUE, round=.3)])]
    foam = [front("sponge", [box("body", [29, 55.6, 5.2], [11, 4.8, 6.4], SPONGE, round=.45), box("felt", [29, 53.8, 5.2], [11.4, 1.4, 6.8], "#4d8a68", round=.3),
                             *[ball(f"pore{i}", [x, 58, zz], d, "#d9a922", mode="sub") for i, (x, zz, d) in enumerate(((26, 4, 1.5), (29.4, 6.4, 1.1), (31.6, 3.6, 1.7), (27.6, 7, .9), (33, 6, 1)))]])]
    return "Chalkboard: a folding wooden easel with a green board in its frame, chalk drawing of a house, sun, tree, cloud, flower and bird in raised lines, a lipped ledge with coloured chalk and a sponge, hinges on top, a back pair of legs, crossbars and side stays.", \
        tags("chalkboard", {"Lumber": "lumber", "Slate": "slate", "Plaster": "plaster", "Steel": "steel", "Foam_sponge": "foam"}), \
        [lay("Lumber", wood, .6), lay("Slate", slate, .85), lay("Plaster", plaster, .9), lay("Steel", steel, .35, .6), lay("Foam_sponge", foam, .95)]


# ================================================================ fire hydrant
@piece
def fire_hydrant():
    RED, RED2, RED3, YEL, YEL2, STEEL = "#d32f27", "#ae221d", "#7e1614", "#f1bb22", "#c99410", "#b6bdc4"
    def hexnut(n, at, r, h, c, axis="y", points=6):
        rot = {"y": [0, 0, 0], "x": [0, 0, 90], "z": [90, 0, 0]}[axis]
        return S("polygon", n, at, [2*r, h, 2*r], c, points=points, rotate=rot, round=.1)
    def flange(n, y, r, h, nb, c=RED):
        return [cyl(n, [0, y, 0], r, h, c, round=.3),
                grp(n+"_bolts", [hexnut("head", [0, 0, 0], 1.25, 1.3, RED2), cyl("stud", [0, .9, 0], .55, .8, RED3, round=.3)], at=[0, y+h/2+.4, 0], repeat=rad(nb, r-1.8, "y"))]
    iron = [*flange("base", 2.4, 17, 4.8, 8), lathe_y("foot_neck", [(14, 4), (12.2, 6.6), (12, 9)], RED),
            cyl("barrel_low", [0, 17, 0], 11.6, 20, RED, round=.04),
            ring("band_low", 8.6, 10.6, 12.6, 11, RED2),
            *flange("joint", 27.6, 15.4, 3.6, 10), cyl("joint_under", [0, 24.9, 0], 13.6, 2.2, RED2, round=.4),
            lathe_y("barrel_up", [(12, 29), (12.8, 33), (12.8, 52), (13.6, 55)], RED),
            *flange("top", 57, 16, 4, 10),
            lathe_y("bonnet", [(13.6, 58.5), (13.4, 62), (12, 66.5), (9, 70.6), (5.4, 73), (4.8, 73.6)], RED),
            grp("rib", [tube("r", [(0, 59, 13.5, 1.0), (0, 62.5, 13.0, 1.0), (0, 66.6, 11.5, .95), (0, 70.4, 8.6, .9), (0, 72.8, 5.4, .8)], RED)], repeat=rad(10, 0, "y")),
            cyl("crown", [0, 74, 0], 5.6, 2.4, RED2, round=.35), cyl("crown2", [0, 76.2, 0], 3.8, 2.4, RED, round=.3),
            hexnut("op_nut", [0, 79.2, 0], 2.9, 4.2, YEL, points=5)]
    # front pumper nozzle and its cap
    iron += [cyl("neck_f", [0, 43, 12.5], 8.6, 6, RED, axis="z", round=.1),
             cyl("flange_f", [0, 43, 15.8], 10.4, 2.6, RED2, axis="z", round=.3),
             grp("fbolt", [hexnut("h", [0, 0, 0], 1, 1.2, RED, "z")], at=[0, 43, 17.3], repeat=rad(8, 8.9, "z")),
             cyl("cap_f", [0, 43, 18.6], 7.8, 3.4, YEL, axis="z", round=.3),
             box("cap_f_grip", [0, 43, 19.2], [1.5, .7, 2.6], YEL2, repeat=rad(12, 7.75, "z")),
             ring("cap_f_ring", -.6, .6, 5.4, 4.2, YEL2, at=[0, 43, 20.3], rotate=[90, 0, 0]),
             hexnut("cap_f_nut", [0, 43, 21.4], 2.8, 2.8, YEL, "z", 5)]
    iron += [grp("side", [cyl("neck", [13, 44, 0], 6.4, 4.4, RED, axis="x", round=.1),
                          cyl("flange", [15.4, 44, 0], 8, 2.2, RED2, axis="x", round=.3),
                          cyl("cap", [17.6, 44, 0], 5.8, 2.8, YEL, axis="x", round=.3),
                          box("grip", [18, 44, 0], [2.2, .7, 1.2], YEL2, repeat=rad(10, 5.75, "x")),
                          hexnut("nut", [19.9, 44, 0], 2.3, 2.6, YEL, "x", 5),
                          box("lug", [15.4, 36.4, 0], [1.6, 2.4, 2.4], RED2, round=.6)], mirror="x"),
             box("lug_barrel", [0, 34, 12.6], [2.6, 2.4, 2], RED2, round=.6),
             box("lug_cap", [0, 34.6, 16.4], [2.2, 2.2, 2], RED2, round=.6),
             box("back_plate", [0, 43, -12.4], [8, 10, 1.6], RED2, round=.25)]
    steel = []
    def chain(tag, a, mid, b, n):
        P = lambda t: V(*a)*(1-t)**2 + V(*mid)*2*t*(1-t) + V(*b)*t**2
        for i in range(n):
            t = (i+.5)/n; p = P(t); d = unit(P(min(1, t+.02))-P(max(0, t-.02)))
            side = unit(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0)))
            nr = side if i % 2 else unit(np.cross(d, side))
            M = basis(nr, d)
            ln = float(np.linalg.norm(P((i+1)/n)-P(i/n)))
            sc = (ln*.5+.55)
            steel.append(grp(f"{tag}{i}", [cyl("o", [0, 0, 0], 1.25, .65, STEEL, round=.4), cyl("i", [0, 0, 0], .68, 2, STEEL, mode="sub")], at=R(p), rotate=euler(M)))
    chain("chain_r", (15.4, 35.6, 0), (17.5, 26, 6), (1.6, 33.6, 13.2), 16)
    chain("chain_l", (-15.4, 35.6, 0), (-17.5, 26, 6), (-1.6, 33.6, 13.2), 16)
    chain("chain_f", (0, 34, 16.8), (0, 29.6, 18.6), (0, 33.6, 13.2), 5)
    return "Fire hydrant: a red cast iron barrel with bolted flanges, a ribbed domed bonnet with a five-sided operating nut, a front pumper nozzle and two side nozzles with yellow ridged caps and nuts, and caps held by chains.", \
        tags("fire_hydrant", {"Cast_iron": {"material": "cast_iron", "finish": ["painted"]}, "Steel_chain": "steel"}, hollow=("Cast_iron",),
             sockets={"water": {"for": "water", "at": [0, .43, .2], "dir": [0, 0, 1], "size": .16}}), \
        [lay("Cast_iron", iron, .4, .2), lay("Steel_chain", steel, .35, .7)]


# ================================================================ gumball machine
@piece
def gumball_machine():
    RED, RED2, RED3, CHR, CHR2, DARK, GLASS, GLINT = "#d92f2a", "#b3221f", "#801615", "#cfd5da", "#99a1a9", "#2a2c31", "#d3ecf4", "#ffffff"
    COLS = ["#e8393a", "#2f79d8", "#f7c526", "#3fae54", "#f47b20", "#8c4cc4", "#f26ca7", "#f4f1e8"]
    CY, GR, BR = 43.0, 15.0, 2.45
    metal = [lathe_y("foot", [(14.6, 0), (15.4, 1.4), (15.0, 3.6), (11.6, 5.2), (9.6, 6.4)], RED),
             lathe_y("body", [(9.6, 6), (8.4, 10), (8.8, 18), (10.2, 25.4), (10.6, 27)], RED),
             cyl("shoulder", [0, 28, 0], 11.2, 2.6, RED2, round=.45),
             box("face", [0, 17, 7.6], [11, 15, 5], RED, round=.25),
             box("mouth", [0, 7.4, 11.4], [8.6, 5.4, 9], RED, round=.3),
             box("mouth_hole", [0, 8, 15], [5.6, 3.4, 6], RED3, mode="sub", round=.25)]
    steel = [ring("collar", 29, 31.6, 9.4, 6, CHR),
             box("plate", [0, 17.4, 10.25], [9, 12.4, 1.2], CHR, round=.18),
             grp("screw", [cyl("head", [3.3, 22.2, 10.9], .6, .5, CHR2, axis="z", round=.4), cyl("head2", [3.3, 12.6, 10.9], .6, .5, CHR2, axis="z", round=.4)], mirror="x"),
             cyl("boss", [0, 18.6, 11.2], 3.1, 1.4, CHR2, axis="z", round=.3),
             cyl("stem", [0, 18.6, 12.2], 1.1, 2, CHR, axis="z"),
             box("handle", [0, 18.6, 13.4], [7.4, 1.5, 1.4], CHR, round=.6),
             grp("handle_end", [cyl("knob", [3.7, 18.6, 13.4], 1.15, 1.8, CHR, axis="z", round=.5)], mirror="x"),
             box("coin_slot", [0, 22.5, 10.9], [3.4, .6, .9], DARK, mode="sub"),
             grp("flap", [box("leaf", [0, 0, 0], [5.4, 3.6, .7], CHR, round=.25), box("tab", [0, -1.1, .55], [2.4, .8, .7], CHR2, round=.5)], at=[0, 8.2, 16.1], rotate=[-14, 0, 0]),
             cyl("flap_pin", [0, 9.9, 15.6], .45, 6.4, CHR2, axis="x", round=.3),
             ring("top_collar", 56.4, 58.2, 6.6, 4, CHR)]
    glass = [ball("globe", [0, CY, 0], 2*GR, GLASS), ball("globe_in", [0, CY, 0], 2*GR-1.4, GLASS, mode="sub"),
             ring("neck", 28.8, 31, 7.4, 5.8, GLASS),
             tube("glint", [(*R(V(0, CY, 0)+unit(V(*d))*(GR+.05)), r) for d, r in (((-.62, .35, .7), .35), ((-.55, .58, .6), .85), ((-.38, .76, .52), .35))], GLINT)]
    # gumballs: a golden-angle spiral just under the glass, their faces standing through it
    rng = random.Random(29)
    sugar = [cyl("dish", [0, 30.9, 0], 7, 1.4, "#f2b8c8", round=.3)]
    pts = []
    def add(n, rr, top):
        for i in range(n):
            yy = 1-2*(i+.5)/n; a = i*2.399963; s = math.sqrt(1-yy*yy)
            p = V(s*math.sin(a), yy, s*math.cos(a))*rr
            if p[1] > top(a) or p[1] < -12.6: continue
            pts.append(p)
    surf = GR-BR+1.55
    add(150, surf, lambda a: 4+1.6*math.sin(2*a+.7))
    add(56, surf-4.3, lambda a: 5)
    for i, p in enumerate(pts):
        sugar.append(ball(f"gum{i}", R(V(0, CY, 0)+p), 2*BR, COLS[(i*3+rng.randrange(3))%len(COLS)]))
    lid = [lathe_y("cap", [(8.6, 57.4), (8.9, 58.6), (8, 60.4), (5.6, 62.2), (2.4, 63)], RED),
           ring("cap_lip", 57.2, 58.6, 9.3, 4, RED2),
           cyl("lock", [0, 63.3, 0], 2.3, 1.4, CHR, round=.35),
           cyl("finial", [0, 64.6, 0], 1.3, 1.8, CHR, round=.8),
           box("keyway", [0, 65.5, 0], [.5, 1, 1.8], DARK, mode="sub")]
    return "Gumball machine: red cast body on a round foot with a chrome coin plate, T handle, coin slot and delivery mouth with hinged flap, a glass globe on a chrome collar filled with many coloured gumballs, and a red domed lid with a key lock.", \
        tags("gumball_machine", {"Metal": {"material": "steel", "finish": ["painted"]}, "Steel": "steel", "Glass": "clear_glass", "Sugar": "sugar", "Metal_lid": {"material": "steel", "finish": ["painted"]}},
             hollow=("Metal",), parts={"lid": {"layers": ["Metal_lid"], "joint": "loose"}}), \
        [lay("Metal", metal, .25, .3), lay("Steel", steel, .25, .7), lay("Glass", glass, .05, .1), lay("Sugar", sugar, .22), lay("Metal_lid", lid, .25, .3)]


# ================================================================ birdhouse
@piece
def birdhouse():
    W1, W2, W3, GROOVE, DARK, R1, R2, R3, STEEL = "#d3a266", "#c48f52", "#a6743e", "#8a5c2e", "#4a2f19", "#c8392f", "#ad2b26", "#841d1c", "#8f979f"
    ang = 42.0
    ca, sa, ta = math.cos(math.radians(ang)), math.sin(math.radians(ang)), math.tan(math.radians(ang))
    HW, EY, D = 11.5, 23.0, 10.0
    PK = EY+HW*ta
    nr, nl = V(sa, ca, 0), V(-sa, ca, 0)
    walls = [box("body", [0, 20, 0], [2*HW, 36, 2*D], W1, round=.03),
             clip("under_r", (0, PK, 0), nr, W1, mode="intersect"), clip("under_l", (0, PK, 0), nl, W1, mode="intersect"),
             box("inside", [0, 16, 0], [2*HW-3.2, 25, 2*D-3.2], DARK, mode="sub"),
             cyl("hole", [0, 21.5, D], 3.7, 7, DARK, axis="z", mode="sub"),
             grp("front_joints", [box("g", [0, 20, D], [.3, 40, .8], GROOVE, repeat=lin(4, 1, 1, 5.7, 0, 0), mirror="z")], mode="sub"),
             grp("side_joints", [box("g", [HW, 20, 0], [.8, 40, .3], GROOVE, repeat=lin(1, 1, 3, 0, 0, 5), mirror="x")], mode="sub")]
    knots = [grp(f"knot{i}", [cyl("k", [x, y, zz], r, .3, W3, axis="z", round=.5)]) for i, (x, y, zz, r) in enumerate(((-7, 11, D, .9), (8.2, 27, D, .65), (4, 14, -D, 1), (-5, 24, -D, .7)))]
    nails = [grp("nail", [cyl("n", [HW-1.6, y, D], .55, .45, GROOVE, axis="z", round=.4) for y in (5.4, 21.4)], mirror="x"),
             grp("nail_b", [cyl("n", [HW-1.6, y, -D], .55, .45, GROOVE, axis="z", round=.4) for y in (5.4, 21.4)], mirror="x")]
    lumber = [grp("walls", walls), *knots, *nails,
              box("floor", [0, 1.6, .8], [2*HW+4.6, 3.2, 2*D+5], W2, round=.2),
              ring("hole_ring", -.45, .45, 4.9, 3.6, W3, at=[0, 21.5, D+.2], rotate=[90, 0, 0]),
              cyl("perch", [0, 13.8, D+3], 1.15, 7.4, W3, axis="z", round=.25),
              cyl("perch_collar", [0, 13.8, D+.3], 1.9, .9, W2, axis="z", round=.3)]
    # roof: two boards and five courses of shingles on each, mirrored
    def side():
        d = V(ca, -sa, 0); n = nr
        P = lambda u, out: V(0, PK, 0)+d*u+n*out
        kids = [grp("board", [box("b", [0, 0, 0], [19.6, 1.5, 27], R3, round=.15)], at=R(P(9.4, .7)), rotate=[0, 0, -ang])]
        for i in range(4):
            u = 16.9-4.5*i
            zoff = 1.1 if i % 2 else -1.1
            col = R1 if i % 2 else R2
            kids.append(grp(f"course{i}", [
                grp("tiles", [box("tile", [0, 0, 0], [6.2, 1.1, 4.5], col, round=.3)], at=[0, 0, zoff], repeat=lin(1, 1, 8, 0, 0, 4.75)),
                box("trim", [0, 0, 0], [8, 6, 28], col, mode="intersect")], at=R(P(u, 2.0)), rotate=[0, 0, -ang+5]))
        return kids
    roof = [grp("slopes", side(), mirror="x"),
            cyl("ridge", [0, PK+3.3, 0], 1.45, 28.4, R2, axis="z", round=.35),
            box("ridge_joint", [0, PK+3.3, 0], [4, 4, .3], R3, mode="sub", repeat=lin(1, 1, 5, 0, 0, 5.4))]
    top = PK+4.4
    steel = [cyl("eye_base", [0, top+.2, 0], 1.6, .8, STEEL, round=.3), cyl("eye_pin", [0, top+1, 0], .6, 1.6, STEEL),
             ring("loop", -.45, .45, 3, 2.1, STEEL, at=[0, top+4.2, 0], rotate=[90, 0, 0])]
    return "Birdhouse: a board-built wooden nest box with a hollow inside behind a ringed round hole, perch with collar, knots and nail heads, a floor board, a red roof of overlapping shingles in staggered courses with a ridge roll, and a hanging loop.", \
        tags("birdhouse", {"Lumber": "lumber", "Wood_roof": {"material": "wood", "finish": ["painted"]}, "Steel": "steel"}, hollow=("Lumber",)), \
        [lay("Lumber", lumber, .7), lay("Wood_roof", roof, .55), lay("Steel", steel, .35, .7)]


def write(n):
    about, t, layers = OUT[n]()
    d = ROOT/DIRS[n]/"candidates"
    c = CAND[n]
    (d/f"{c}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
    txt = json.dumps(layers)
    print(n, c, txt.count('"brush"')+txt.count('"points"'))

if __name__ == "__main__":
    for n in sys.argv[1:] or OUT: write(n)
