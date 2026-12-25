"""The triangles of wall under the ridge, for the house kits of five cultures: they stand on the top of an end wall and fill what the
roof sections leave open. Foot at y 0, centred on x and z, both faces alike.
python tools/designs/gables.py   writes candidates/c01.json of each, and its type.json.
H and s are the height under the ridge and the fall of the roof a metre, measured under the assembled roof sections, .04 more to go into the roof."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools")]
from sdfkit import box, cyl, ball, grp, lin, rad, L
from classical_kit import brickwork, DARK
DARK.update({"#a5835c": "#84684a", "#797b78": "#b4b2aa"})


def under(H, s, c):
    """Keeps what is under the roof lines."""
    a = math.atan(s); n = (math.sin(a), math.cos(a))
    return grp("Roof_line", [box("side", [-6*n[0], H-6*n[1], 0], [30, 12, 4], c, rotate=[0, 0, -math.degrees(a)])], mode="intersect", mirror="x")
def rake(n, H, s, W, w, z, t, c, drop=0, **k):
    """A board along both roof lines, on both faces: w wide, its outer face t in front of z."""
    a = math.atan(s); d = w/2+drop; x = W/2
    return box(n, [x-math.sin(a)*d, H-s*x-math.cos(a)*d, z+t/2-.02], [W/math.cos(a)+.02, w, t+.04], c, rotate=[0, 0, -math.degrees(a)], mirror="xz", **k)
def body(H, s, shapes, c, W=3.0):
    return [grp("Body", [*shapes, under(H, s, c), box("ends", [0, 1, 0], [W, 2, 2], c, mode="intersect")])]


def greek():
    H, s, P, M, MUD, CLAY = .51, .249, "#ddd6c8", "#d9d1c1", "#a5835c", "#b5603c"
    vent = lambda c, r=.075: cyl("vent", [0, .22, 0], r, 1, c, axis="z", mode="sub")
    chip = grp("Fallen", [box(f"chip{i}", [x, y, .1], [w, h, .06], P, rotate=[0, 0, r], round=.35) for i, (x, y, w, h, r) in enumerate(((.78, .13, .22, .10, 12), (.90, .10, .16, .12, -20), (.68, .10, .14, .08, 30)))], mode="sub")
    coat = [box("coat", [0, .5, 0], [3, 1, .24], P), box("hollow", [0, .5, 0], [3.2, 1.2, .18], P, mode="sub"), chip, vent(P)]
    brick = [*brickwork(3, .62, .185, MUD, course=.122, length=.42, joint=.016, depth=.018, proud=0), vent(MUD)]
    fillet = [box("shelf", [0, .035, 0], [3, .07, .30], M, round=.15), rake("fillet", H, s, 1.5, .05, .12, .03, M)]
    ring = [grp("Vent", [cyl("ring", [0, .22, 0], .115, .27, CLAY, axis="z", round=.1), cyl("bore", [0, .22, 0], .07, 1, CLAY, axis="z", mode="sub")]), box("bar", [0, .22, 0], [.022, .16, .05], CLAY), box("bar_flat", [0, .22, 0], [.16, .022, .05], CLAY)]
    return ("greek", "gable_plaster_greek", "White gable wall", "low white-plastered triangle over a house wall, marble shelf and fillet, small round clay vent",
            "Mass: a low triangle of mudbrick under white plaster, 14 degrees as the roof. Cut: a round vent, a patch of fallen plaster. Added: a marble shelf at the foot, a fillet along both roof lines, a clay ring with a cross in the vent.",
            ["gable wall", "white gable", "greek gable", "house gable"], [L("Plaster", body(H, s, coat, P), .9), L("Mudbrick", body(H, s, brick, MUD), .95), L("Marble", body(H, s, fillet, M), .5), L("Terracotta", ring, .85)],
            {"Plaster": {"material": "plaster"}, "Mudbrick": {"material": "adobe"}, "Marble": {"material": "marble"}, "Terracotta": {"material": "terracotta"}})


def roman():
    H, s, B, BL, BD, T = 1.09, .465, "#a4553a", "#b26647", "#74402f", "#c8b896"
    y = .30; hole = lambda c, r: grp("Lunette", [cyl("round", [0, y, 0], r, 1, c, axis="z"), box("above", [0, y+.5, 0], [2, 1, 2], c, mode="intersect")], mode="sub")
    wall = [*brickwork(3, 1.178, .24, B, proud=9, seed=6), hole(B, .30)]
    arch = grp("Arch", [grp("Bricks", [grp("two", [box("brick", [0, 0, 0], [.055, .17, .27], BL, round=.08)], repeat=rad(24, .285, "z"))], at=[0, y, 0]),
                        grp("Bed", [cyl("bed", [0, y, 0], .36, .25, BD, axis="z"), cyl("hole", [0, y, 0], .215, 1, BD, axis="z", mode="sub")]), box("upper", [0, y+.5, 0], [2, 1, 2], B, mode="intersect")])
    stone = [box("band", [0, .045, 0], [3, .09, .30], T, round=.1), box("sill", [0, y-.03, 0], [.90, .08, .30], T, round=.12), rake("cornice", H, s, 1.5, .09, .12, .04, T), rake("cornice_low", H, s, 1.5, .04, .12, .02, "#9c8d6d", drop=.09)]
    bars = [box("bar", [0, y+.10, 0], [.025, .24, .025], "#4a4d50", repeat=lin(3, sx=.11)), box("rail", [0, y+.10, 0], [.42, .02, .02], "#4a4d50")]
    return ("roman", "gable_brick_roman", "Brick gable wall", "brick triangle over a house wall, half-round vent under a brick arch, travertine sill and cornice",
            "Mass: a triangle of long flat bricks under a roof of 25 degrees. Cut: a half-round vent. Repeats: arch bricks round it. Added: a travertine band at the foot, a sill, a cornice along both roof lines, three iron bars.",
            ["gable wall", "brick gable", "roman gable", "house gable"], [L("Brick", [*body(H, s, wall, B), arch], .9), L("Travertine", body(H, s, stone, T), .8), L("Iron", bars, .6)],
            {"Brick": {"material": "brick"}, "Travertine": {"material": "travertine"}, "Iron": {"material": "iron"}})


def chinese():
    H, s, B, S, D = 1.12, .575, "#797b78", "#8d8b83", "#5d6061"
    y = .47; hole = lambda c, r: cyl("window", [0, y, 0], r, 1, c, axis="z", mode="sub")
    wall = [*brickwork(3, 1.2, .24, B, course=.10, length=.4, joint=.014, depth=.014, proud=0), *[box(f"tone{i}", [x, h, 0], [.38, .086, .248], c) for i, (x, h, c) in enumerate(((-.6, .25, "#6d6f6e"), (.8, .15, "#6d6f6e"), (.4, .65, "#858783"), (-.8, .35, "#858783")))], hole(B, .20)]
    steps = [box("ledge", [0, .04, 0], [3, .08, .30], D, round=.08), rake("step", H, s, 1.5, .17, .12, .02, B), rake("step_out", H, s, 1.5, .10, .12, .045, D)]
    frame = [grp("Round", [cyl("ring", [0, y, 0], .245, .30, S, axis="z", round=.08), cyl("groove", [0, y, 0], .222, .4, "#66645d", axis="z", mode="seam", blend=.008), cyl("bore", [0, y, 0], .175, 1, S, axis="z", mode="sub")]),
             grp("Lattice", [box("up", [0, y, 0], [.024, .5, .05], S, repeat=lin(3, sx=.09)), box("across", [0, y, 0], [.5, .024, .05], S, repeat=lin(1, 3, 1, 0, .09)), cyl("rim", [0, y, 0], .20, 1, S, axis="z", mode="intersect")])]
    return ("chinese", "gable_brick_grey", "Grey brick gable wall", "grey brick triangle over a house wall, round stone lattice window, stepped brick edge",
            "Mass: a triangle of grey brick under a roof of 30 degrees. Cut: a round window. Repeats: lattice bars. Added: a ledge at the foot, two steps of brick along both roof lines and a round stone frame.",
            ["gable wall", "grey brick gable", "chinese gable", "house gable"], [L("Brick", body(H, s, [*wall], B)+body(H, s, steps, B), .9), L("Stone", frame, .85)],
            {"Brick": {"material": "brick"}, "Stone": {"material": "granite", "finish": ["carved"]}})


def korean():
    H, s, W, WD, WL, PL = .74, .53, "#84502f", "#5b341e", "#9a6440", "#ddd3bc"
    wood = [box("tie_beam", [0, .08, 0], [3, .16, .30], W, round=.05), box("beam_groove", [0, .11, .15], [3.2, .018, .03], WD, mode="sub", mirror="z"),
            box("king_post", [0, .5, 0], [.17, 1, .26], W), box("stud", [.56, .5, 0], [.10, 1, .23], WD, mirror="x"), rake("rafter", H, s, 1.5, .11, .09, .05, W), box("rail", [0, .34, 0], [1.3, .07, .22], WD),
            grp("pegs", [cyl("peg", [0, .08, .16], .026, .04, WL, axis="z", round=.3, mirror="z")], repeat=lin(3, sx=.56)), cyl("boss", [0, .34, .13], .05, .05, WL, axis="z", round=.3, mirror="z")]
    return ("korean", "gable_plaster_hanok", "Hanok gable wall", "white plaster triangle in a dark timber frame over a house wall",
            "Mass: white plaster set back in a dark timber frame, under a roof of 28 degrees. Added: a tie beam with a groove, a king post, two studs, a rail, rafters along both roof lines, pegs.",
            ["gable wall", "hanok gable", "timber gable", "korean gable"], [L("Wood", body(H, s, wood, W), .75), L("Plaster", body(H, s, [box("panels", [0, .5, 0], [3, 1, .16], PL)], PL), .9)],
            {"Wood": {"material": "pine"}, "Plaster": {"material": "plaster"}})


def maori():
    H, s, W, WD, RED, BONE = .80, .60, "#93542f", "#43210f", "#a63a2b", "#eadfc2"
    tones = ["#b8965a", "#c2a263", "#b0905c", "#bd9c60"]
    reeds = [cyl(f"reed{i}", [-1.41+i*.094, .5, 0], .055+.004*(i*7 % 3), 1.1, tones[i*5 % 4], rotate=[0, 0, (i*11 % 5-2)*.5]) for i in range(31)]
    wood = [box("plate", [0, .055, 0], [3, .11, .24], W, round=.08), box("king_post", [0, .5, 0], [.20, 1, .22], RED),
            grp("Notches", [box("notch", [.05, 0, .11], [.13, .022, .03], WD, rotate=[0, 0, 35])], at=[0, .30, 0], mode="sub", mirror="xz", repeat=lin(1, 5, 1, 0, .085)),
            rake("rafter", H, s, 1.5, .14, .06, .05, RED), box("rail", [0, .30, .065], [2.4, .035, .03], WD, mirror="z")]
    # painted scrolls along the rafters: a bone-white hook and dot, again and again
    a = math.atan(s); hooks = []
    for i in range(5):
        t = .20+i*.24; x, y = t*math.cos(a)-.075*math.sin(a), H-t*math.sin(a)-.075*math.cos(a)
        hooks.append(grp(f"hook{i}", [cyl("outer", [0, 0, 0], .045, .02, BONE, axis="z"), cyl("inner", [.012, -.006, 0], .026, .1, RED, axis="z", mode="sub"), ball("eye", [.012, -.006, 0], [.024, .024, .016], BONE), box("tail", [-.06, -.028, 0], [.09, .018, .016], BONE, round=.3)], at=[round(x, 4), round(y, 4), .112], rotate=[0, 0, round(-math.degrees(a), 2)]))
    scrolls = grp("Scrolls", hooks, mirror="xz")
    return ("maori", "gable_reed_maori", "Reed gable wall", "triangle of upright reed bundles over a house wall, red carved post and painted rafters",
            "Mass: a row of upright raupo bundles cut to the roof's 31 degrees. Cut: notches in the middle post. Repeats: bundles, painted hooks along the rafters. Added: a wall plate, a rail, a red post, red rafters with bone-white scrolls.",
            ["gable wall", "reed gable", "raupo gable", "maori gable"], [L("Wood", [*body(H, s, wood, W), scrolls], .65), L("Reed", body(H, s, reeds, tones[0]), .92)],
            {"Wood": {"material": "lumber", "finish": ["carved", "painted"]}, "Reed": {"material": "reed"}})


if __name__ == "__main__":
    for make in (greek, roman, chinese, korean, maori):
        c, id, name, what, about, aka, layers, mats = make()
        d = ROOT / c / "architecture/roofs" / id; (d / "candidates").mkdir(parents=True, exist_ok=True)
        t = {"id": id, "category": "architecture/roofs", "culture": c, "name": name, "brief": f"{c.title()}: {what}, 3 m wide. Kit: stands on a 3 m wall, under the roof sections.", "max_dim_m": [2.25, 4.6], "scale": 1, "cells": [], "hero": False}
        # The size gate sees boards before they are cut, 1.4 m too much.
        (d / "type.json").write_text(json.dumps(t, indent=1))
        tags = {"schema": 1, "is": "gable", "aka": aka, "setting": ["home", "town"], "mount": "roof", "layers": mats}
        (d / "candidates/c01.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
        print(d.relative_to(ROOT).as_posix())
