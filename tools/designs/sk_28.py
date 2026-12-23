"""Batch 28, scifi_kitbash power parts. Usage: python tools/designs/sk_28.py [type ...]  (writes the next candidate of each).

FORM: each casting / weldment is ONE group whose joins and cuts are blended; separate things (pipe, lever, hatch, strap) only get round.
CONDUIT: a boss cast into the box wall (boss()), and a pipe with its ferrules in one piece (conduit()).
MODULE END PLATE (the three module_*): one casting 0.64 x 0.64 x 0.11, clipped soft corners, raised X, four socket nodes."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import *
from sk_02 import zc, bend
from sk_16 import clean, gauge
from sk_17 import TURN

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/power"


def boss(n, at, d, c=HULL):
    """Cast gland boss on the wall at `at`, facing d; part of the box's group."""
    return grp(n, [zc("boss", -.02, .04, .053, c, round=0.12, blend=0.0072)], at=at, rotate=TURN[d], blend=0.0072)


def conduit(n, at, d, length, c=FRAME, r=.032):
    """Pipe leaving a boss at `at` (the wall) towards d, with a gland nut and end ferrule in one piece."""
    return grp(n, [zc("pipe", .03, length-.005, r, c), S("polygon", "nut", [0, 0, .056], [3.1*r, .032, 3.1*r], STEEL, points=8, axis="z", round=0.08),
                   zc("ferrule", length-.05, length, 1.32*r, STEEL, round=0.14, blend=0.0048)], at=at, rotate=TURN[d])


def rows(make, n, w, h, z, count, step, **k):
    """`count` copies of make(name, direction) in a row on each of the four sides of a w x h box (top and bottom steps along x)."""
    out = []
    for d, at, rep in (("+y", [0, h/2, z], lin(count[0], sx=step[0])), ("-y", [0, -h/2, z], lin(count[0], sx=step[0])),
                       ("+x", [w/2, 0, z], lin(ny=count[1], sy=step[1])), ("-x", [-w/2, 0, z], lin(ny=count[1], sy=step[1])))[:k.pop("sides", 4)]:
        out.append(grp(f"{n}{d}", [make(f"{n}{d}_one", d)], at=at, repeat=rep, **k))
    return out


def case(n, w, h, d, c, r=.018, at=(0, 0, 0)):
    """Wall box casting: soft corners and front edges, back face flat and crisp on z = 0."""
    return grp(n, [box("soft", [0, 0, (d-r)/2], [w, h, d+r], c, round=2*r/min(w, h, d+r)),
                   box("back", [0, 0, d/2], [w*2, h*2, d], c, mode="intersect")], at=at)


def panel(n, at, kids, depth=.007):
    """Designed panel line: the outline of the children's union / difference, cut as one groove."""
    return grp(n, kids, at=at, mode="seam", blend=depth)


def pb(n, x, y, w, h, c=DARK, r=.35, **k):
    """One rounded piece of a panel() outline."""
    return box(n, [x, y, 0], [w, h, .16], c, round=r*min(1, .16/min(w, h)), **k)


def battery_bank():
    xs, ys, zs = .235, .25, .285
    y0 = .065
    cell = grp("cell", [box("case", [0, 0, 0], [.205, .225, .25], HULL, round=0.12),
                        box("cap", [0, .112, 0], [.165, .034, .20], HULL_L, round=0.2, blend=0.0056),
                        box("face", [0, -.01, .14], [.145, .15, .04], HULL, mode="sub", round=0.2, blend=0.0048),
                        box("swell", [0, -.045, .114], [.10, .05, .028], HULL_D, round=0.24, blend=0.0048)])
    loop = [cyl("bar", [0, .025, .174], .009, .10, STEEL, axis="x", round=.5), cyl("leg", [.041, .025, .149], .009, .055, STEEL, axis="z", mirror="x", blend=.008)]
    cells = grp("cells", [cell], at=[0, y0+.1125+ys/2, 0], repeat=lin(4, 2, 2, xs, ys, zs))
    grips = grp("loops", [grp("loop", loop)], at=[0, y0+.1125+ys/2, zs/2], repeat=lin(4, 2, 1, xs, ys, 0))
    top = y0+.1125+ys+.127
    posts = grp("posts", [grp("post", [cyl("base", [0, .008, 0], .028, .028, STEEL, round=0.12), cyl("stud", [0, .032, 0], .014, .045, STEEL, round=0.16, blend=0.004)],
                              repeat=lin(2, 1, 1, .11, 0, 0))], at=[0, top, 0], repeat=lin(4, 1, 2, xs, 0, zs))
    bars = grp("bars", [box("bar", [0, 0, 0], [.17, .022, .04], BRONZE, round=0.24)], at=[0, top+.032, 0], repeat=lin(3, 1, 2, xs, 0, zs))
    jump = box("jumper", [.41, top+.032, 0], [.042, .022, zs+.04], BRONZE, round=0.24)
    ends = grp("ends", [grp("end", [box("plate", [0, 0, 0], [.07, .59, .62], HULL_D, round=0.28),
                                    box("window", [0, 0, 0], [.2, .25, .34], HULL_D, mode="sub", round=0.14, blend=0.0072),
                                    box("rib", [0, 0, 0], [.05, .30, .075], HULL_D, round=0.2, blend=0.0088),
                                    grp("bosses", [cyl("boss", [.028, 0, 0], .045, .045, HULL_L, axis="x", round=0.14, blend=0.0072),
                                                   cyl("socket", [.06, 0, 0], .02, .05, DARK, axis="x", mode="sub", blend=0.0016)],
                                        repeat=lin(1, 2, 2, 0, .45, .47))],
                            at=[.505, .32, 0])], mirror="x")
    tray = grp("tray", [box("deck", [0, .045, 0], [1.02, .045, .61], FRAME, round=0.24),
                        box("feet", [.36, .02, 0], [.13, .045, .63], FRAME, round=0.16, blend=0.0072, mirror="x")])
    straps = grp("straps", [box("top", [0, top-.010, 0], [.06, .020, .60], STEEL, round=.3), box("side", [0, .31, .289], [.06, .53, .018], STEEL, round=.3, mirror="z", blend=.008),
                            grp("buckle", [box("frame", [0, 0, 0], [.095, .075, .03], HULL_L, round=.5), box("eye", [0, 0, 0], [.062, .042, .1], HULL_L, mode="sub", round=.3),
                                           box("tongue", [0, .005, .012], [.022, .08, .016], STEEL, round=.5)], at=[0, .31, .303])],
                 at=[xs, 0, 0], mirror="x")
    return ("Battery bank: 4 x 2 x 2 moulded cells with steel pull loops on a tray, clamped between two cast windowed end plates with a buckled hold-down strap over each block of four columns pairs; studs and copper bus bars in series on top. Stands on a deck, base y=0.",
            [L("Hull", [cells, ends], .5, .6), L("Frame", [tray], .6, .7), L("Metal", [posts, straps, bars, jump, grips], .35, 1)])


def battery_rack():
    px, W, H, D = .19, 1.08, .74, .40
    b = .016
    rows_ = dict(at=[0, .38, 0], repeat=lin(5, 2, 1, px, .30, 0))
    cells = grp("cells", [grp("cell", [box("case", [0, 0, -.015], [.14, .225, .29], HULL, round=.1),
                                       box("front", [0, -.008, .142], [.158, .225, .026], HULL_L, round=.3)])], **rows_)
    handles = grp("handles", [grp("handle", [cyl("bar", [0, -.02, .19], .011, .09, ACCENT, axis="x", round=.4),
                                             cyl("leg", [.036, -.02, .17], .011, .045, ACCENT, axis="z", mirror="x", blend=.008)])], **rows_)
    runners = grp("runners", [box("runner", [0, -.122, .175], [.11, .022, .04], STEEL, round=.3)], **rows_)
    terms = grp("terms", [cyl("term", [0, .122, .085], .018, .04, STEEL, round=.2)], **rows_)
    frame = grp("frame", [box("post", [W/2-.03, H/2, D/2-.03], [.065, H, .065], FRAME, round=0.14, mirror="xz"),
                          box("top", [0, H-.025, D/2-.03], [W-.06, .045, .05], FRAME, round=0.12, blend=b, mirror="z"),
                          box("base", [0, .055, D/2-.03], [W-.06, .045, .05], FRAME, round=0.12, blend=b, mirror="z"),
                          box("shelf_low", [0, .095, 0], [W-.07, .035, D-.04], FRAME, round=0.12, blend=b),
                          box("shelf_up", [0, .395, 0], [W-.07, .035, D-.04], FRAME, round=0.12, blend=b),
                          box("side_top", [W/2-.03, H-.025, 0], [.05, .045, D-.05], FRAME, round=0.12, blend=b, mirror="x"),
                          box("side_low", [W/2-.03, .055, 0], [.05, .045, D-.05], FRAME, round=0.12, blend=b, mirror="x"),
                          box("side_mid", [W/2-.03, .34, 0], [.05, .04, D-.05], FRAME, round=0.12, blend=b, mirror="x"),
                          box("skid", [W/2-.04, .018, 0], [.12, .036, D+.05], FRAME, round=0.24, blend=0.008, mirror="x")])
    bolts = grp("bolts", [bolt("b", [W/2-.03, H-.03, D/2], .016, mirror="x"), bolt("c", [W/2-.03, .34, D/2], .016, mirror="x"), bolt("d", [W/2-.03, .06, D/2], .016, mirror="x")])
    links = [grp(f"bus{i}", [cyl("bar", [.03, 0, .02], .014, 4*px+.11, BRONZE, axis="x", round=.2),
                             grp("stubs", [box("link", [0, 0, .055], [.03, .014, .09], BRONZE, round=.3)], repeat=lin(5, sx=px))], at=[0, .372+.30*i, 0]) for i in range(2)]
    cross = cyl("down", [2*px+.085, .522, .02], .014, .328, BRONZE, round=.4)
    s_ = .085
    def gusset(n, y, up):
        return grp(n, [box("web", [-s_/2, up*s_/2, 0], [s_, s_, .03], FRAME), box("slope", [-s_, up*s_, 0], [s_*2**.5, s_*2**.5, .1], FRAME, mode="sub", rotate=[0, 0, 45])],
                   at=[W/2-.055, y, D/2-.03], mirror="xz", blend=.008)
    frame["children"] += [gusset("gusset_low", .07, 1), gusset("gusset_top", H-.04, -1)]
    return ("Battery rack: open frame with cast corner gussets, on two skids, two shelves of five slide-out cells on runners with a handle each, a copper bus bar behind the cell faces linked to each terminal, both rows joined at the right end. Stands on a deck, base y=0.",
            [L("Hull", [cells], .5, .6), L("Frame", [frame], .6, .7), L("Metal", [bolts, terms, runners, *links, cross], .35, 1), L("Accent", [handles], .45, .3)])


def breaker_box():
    W, H, D = .48, .62, .15
    xs = (-.13, 0, .13)
    body = grp("body", [case("case", W, H, D, HULL),
                        grp("housings", [box("housing", [.102, -.01, D], [.17, .40, .07], HULL_L, round=0.18)], mirror="x", blend=0.0064),
                        box("well", [.102, -.035, D+.045], [.095, .20, .06], HULL_D, mode="sub", round=0.2, blend=0.0056, mirror="x"),
                        box("thumb", [.102, .13, D+.045], [.10, .04, .045], HULL_D, mode="sub", round=0.32, blend=0.0048, mirror="x"),
                        *rows(lambda n, d: boss(n, [0, 0, 0], d), "boss", W, H, .072, (3, 0), (.13, 0), blend=0.0072, sides=2),
                        panel("lid_line", [0, 0, D], [pb("main", 0, 0, .43, .50, r=.6), pb("step_top", 0, .26, .17, .09, mode="sub", blend=.02),
                                                      pb("step_low", 0, -.26, .17, .09, mode="sub", blend=.02)])])
    def lever(n, x, a):
        return grp(n, [cyl("pivot", [0, 0, 0], .028, .088, STEEL, axis="x", round=0.12), box("arm", [0, 0, .045], [.044, .04, .09], RUBBER, round=0.16),
                       box("grip", [0, 0, .10], [.078, .058, .042], ACCENT, round=0.28, blend=0.0064)], at=[x, -.035, D+.028], rotate=[a, 0, 0])
    levers = [lever("lever_on", -.102, -32), lever("lever_off", .102, 32)]
    screws = bolt("corner", [.185, .255, D], .016, mirror="xy")
    hinge = grp("hinges", [cyl("knuckle", [-W/2-.006, .17, D-.045], .022, .09, STEEL, round=0.16), cyl("knuckle2", [-W/2-.006, -.17, D-.045], .022, .09, STEEL, round=0.16)])
    pipes = rows(lambda n, d: conduit(n, [0, 0, 0], d, .22), "pipe", W, H, .072, (3, 0), (.13, 0), sides=2)
    return ("Breaker box: one moulded wall box (back flat on z=0, centred) with two raised breaker housings, one lever on and one tripped, cast gland bosses and three conduits above and below.",
            [L("Hull", [body], .5, .6), L("Metal", [screws, hinge, *pipes], .4, .9), L("Accent", levers, .5, .1)])


def junction_box_cross():
    W, D = .50, .17
    body = grp("body", [case("case", W, W, D, HULL),
                        box("clip", [W/2, W/2, D/2], [.13, .13, D*3], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy", blend=0.012),
                        clip_plate("cover", .36, .36, .045, .08, HULL_L, at=(0, 0, D-.012), blend=0.0072),
                        zc("dish", D+.012, D+.08, .105, HULL_L, mode="sub", blend=0.0064),
                        zc("hub", D, D+.048, .062, HULL_L, round=0.14, blend=0.0064),
                        *rows(lambda n, d: boss(n, [0, 0, 0], d), "boss", W, W, .078, (2, 2), (.17, .17), blend=0.0072)])
    key = box("key", [0, 0, D+.055], [.10, .03, .028], ACCENT, round=0.28)
    clamps = grp("clamps", [grp("clamp", [box("tab", [0, -.005, D+.04], [.075, .14, .032], FRAME, round=0.24),
                                          box("hook", [0, .062, D+.012], [.075, .038, .08], FRAME, round=0.18, blend=0.0072),
                                          bolt("b", [0, -.038, D+.053], .019)], at=[.148, .148, 0], rotate=[0, 0, -45])], mirror="xy")
    pipes = rows(lambda n, d: conduit(n, [0, 0, 0], d, .22), "pipe", W, W, .078, (2, 2), (.17, .17))
    return ("Cross junction: one cast box (back flat on z=0, centred) with soft clipped corners, raised cover and lock hub and a pair of gland bosses on each side; four bolted corner clamps, a lock key and eight conduits.",
            [L("Hull", [body], .5, .6), L("Frame", [clamps], .6, .7), L("Metal", pipes, .4, .9), L("Accent", [key], .5, .1)])


def junction_box_large():
    W, H, D = .66, .50, .16
    F = D+.022
    body = grp("body", [case("case", W, H, D, HULL), *rows(lambda n, d: boss(n, [0, 0, 0], d), "boss", W, H, .076, (3, 3), (.17, .125), blend=0.0072)])
    lid = grp("lid", [box("plate", [0, 0, D], [.56, .40, .045], HULL_L, round=0.24),
                      grp("vents", [box("slot", [0, 0, 0], [.16, .02, .05], HULL_D, mode="sub", round=0.36, blend=0.0028, repeat=lin(ny=4, sy=.038))], at=[-.14, .055, F+.012], mode="sub"),
                      box("meter_seat", [.15, .065, F], [.18, .20, .035], HULL_L, round=0.2, blend=0),
                      panel("line", [0, 0, F], [pb("upper", -.195, .071, .31, .122, r=.25), pb("lower", -.1575, -.055, .385, .17, r=.25)])])
    meter = gauge("meter", [.15, .065, F+.012], .068)
    hatches = grp("hatches", [grp(f"h{i}", [box("leaf", [0, 0, 0], [.08, .09, .026], HULL, round=0.24),
                                            box("latch", [0, -.022, .018], [.045, .02, .022], STEEL, round=0.24)], at=[-.155+i*.11, -.08, F+.008]) for i in range(2)])
    screws = bolt("corner", [.24, .16, F], .016, mirror="xy")
    pipes = rows(lambda n, d: conduit(n, [0, 0, 0], d, .195), "pipe", W, H, .076, (3, 3), (.17, .125))
    return ("Large junction box: cast wall box (back flat on z=0, centred) with gland bosses, a screwed pressed lid with vent slots, a gauge on a raised seat and two small latched hatches; three conduits on all four sides.",
            [L("Hull", [body, lid, hatches], .5, .6), L("Metal", [screws, meter, *pipes], .4, .9)])


# ---- the three modules ----
MY, MS = .32, .64


def end_plates(x):
    """Both end plates at +-x, each one casting: soft clipped slab, hollowed face, X ribs and four socket nodes blended in."""
    F = .055
    p = grp("plate", [box("slab", [0, 0, 0], [MS, MS, .11], HULL, round=0.22),
                      box("clip", [MS/2, MS/2, 0], [.15, .15, .4], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy", blend=0.014),
                      box("hollow", [0, 0, F], [.45, .45, .08], HULL, mode="sub", round=0.24, blend=0.01),
                      box("x1", [0, 0, F-.022], [.08, .62, .05], HULL_L, rotate=[0, 0, 45], round=0.24, blend=0.01),
                      box("x2", [0, 0, F-.022], [.08, .62, .05], HULL_L, rotate=[0, 0, -45], round=0.24, blend=0.01),
                      cyl("hub", [0, 0, F-.012], .11, .05, HULL_L, axis="z", round=0.16, blend=0.0088),
                      cyl("eye", [0, 0, F+.02], .05, .04, HULL_D, axis="z", mode="sub", blend=0.0048),
                      grp("nodes", [zc("node", F-.05, F+.02, .06, HULL_L, round=0.14, blend=0.008), zc("socket", F-.005, F+.06, .024, DARK, mode="sub", blend=0.0024)],
                          at=[.212, .212, 0], mirror="xy")])
    return grp("end_plates", [grp("turn", [p], rotate=[0, 90, 0])], at=[x, MY, 0], mirror="x")


def module_cells():
    X, q = .44, .212
    cell = grp("cell", [cyl("tube", [-.07, 0, 0], .068, .66, HULL_D, axis="x"),
                        cyl("sleeve", [-.12, 0, 0], .071, .30, FRAME, axis="x", round=.1),
                        cyl("collar", [.245, 0, 0], .07, .05, HULL_L, axis="x", round=.15),
                        ball("dome", [.268, 0, 0], [.07, .13, .13], HULL_L),
                        cyl("terminal", [.312, 0, 0], .022, .04, STEEL, axis="x", round=.25)])
    cells = grp("cells", [cell], at=[0, MY, 0], repeat=lin(1, 3, 3, 0, .145, .145))
    ties = grp("ties", [grp("tie", [cyl("rod", [0, 0, q], .024, 2*X+.18, STEEL, axis="x", mirror="z"),
                                    S("polygon", "nut", [X+.085, 0, q], [.076, .03, .076], STEEL, points=6, axis="x", mirror="xz")], at=[0, y, 0]) for y in (q, -q)], at=[0, MY, 0])
    return ("Cell bank module: nine round cells with domed caps and terminals held between two cast X-ribbed end plates (the module family plate), four tie rods through the corner lugs with nuts. Stands on a deck or slots into a bay, base y=0.",
            [L("Hull", [end_plates(X), cells], .45, .7), L("Metal", [ties], .35, 1)])


def module_power_box():
    X = .43
    core = grp("core", [box("block", [0, MY, 0], [.80, .52, .53], HULL_D, round=0.088),
                        box("rail", [0, MY+.265, .15], [.80, .07, .09], HULL, round=0.22, blend=0.01, mirror="z"),
                        grp("fins", [box("fin", [0, 0, 0], [.022, .07, .19], HULL, round=0.24, blend=0, repeat=lin(7, sx=.054))], at=[0, MY+.27, 0], blend=0),
                        box("sill", [0, MY-.265, .15], [.80, .07, .09], HULL, round=0.22, blend=0.01, mirror="z"),
                        box("groove", [.30, MY, 0], [.03, 1, 1], DARK, mode="seam", blend=0.0048, mirror="x")])
    door = grp("door", [box("plate", [0, 0, 0], [.50, .36, .06], HULL, round=0.24),
                        grp("slots", [box("slot", [0, 0, 0], [.024, .10, .05], HULL_D, mode="sub", round=0.36, blend=0.0032, repeat=lin(6, sx=.05))], at=[0, -.085, .035], mode="sub"),
                        panel("line", [0, 0, .03], [pb("upper", 0, .07, .42, .12, r=.5), pb("notch", 0, .01, .18, .06, mode="sub", blend=.025),
                                                    pb("tab", -.14, .0, .09, .08, r=.4, blend=.02)])], at=[0, MY, .265])
    latches = grp("latches", [box("latch", [0, 0, 0], [.055, .085, .04], STEEL, round=0.24)], at=[.19, MY+.10, .30], mirror="x")
    pull = grp("pull", [cyl("bar", [0, 0, .03], .016, .18, ACCENT, axis="x", round=0.2), cyl("leg", [.075, 0, .01], .016, .05, ACCENT, axis="z", blend=0.0056, mirror="x")], at=[0, MY+.075, .30])
    return ("Power module: sealed cast converter body with rounded rails and a finned heat sink on top, between two X-ribbed end plates (the module family plate); front access door with vent slots, pull and latches. Base y=0.",
            [L("Hull", [end_plates(X), core, door], .45, .7), L("Metal", [latches], .35, .9), L("Accent", [pull], .5, .2)])


def module_control_box():
    W, H, D, y = .82, .62, .52, .355
    F = D/2
    body = grp("body", [box("case", [0, y-.025, 0], [W, H-.05, D], HULL, round=.06),
                        box("roll", [0, y+H/2-.06, 0], [W, .12, D], HULL, round=.8, blend=.006),
                        box("lid", [0, y+H/2, 0], [.56, .04, .30], HULL_L, round=.4),
                        box("face", [0, y-.02, F], [.62, .44, .035], HULL_L, round=.24, blend=.006),
                        box("feet", [.29, .065, .17], [.14, .08, .11], HULL_D, round=.2, blend=.01, mirror="xz"),
                        box("bay", [.17, y-.13, F+.02], [.23, .20, .14], HULL_D, mode="sub", round=.14, blend=.007),
                        box("grip_pocket", [W/2, y+.02, 0], [.10, .13, .27], HULL_D, mode="sub", round=.45, blend=.012, mirror="x"),
                        grp("slots", [box("slot", [0, 0, 0], [.024, .10, .06], HULL_D, mode="sub", round=.36, blend=.003, repeat=lin(5, sx=.05))], at=[-.16, y+.085, F+.028], mode="sub"),
                        panel("line", [0, y, F+.018], [pb("upper", -.20, .085, .40, .15, r=.25), pb("lower", -.22, -.08, .36, .22, r=.25)])])
    fuses = grp("fuses", [grp("fuse", [cyl("body", [0, 0, 0], .026, .125, HULL_D, round=0.08), cyl("cap", [0, .06, 0], .031, .034, BRONZE, round=0.14, blend=0.0024),
                                       cyl("cap2", [0, -.06, 0], .031, .034, BRONZE, round=0.14, blend=0.0024)], repeat=lin(3, sx=.068))], at=[.17, y-.13, F-.02])
    switch = [box("switch_plate", [-.15, y-.10, F+.022], [.15, .17, .035], HULL_D, round=0.24),
              grp("rocker", [box("paddle", [0, 0, 0], [.06, .085, .045], RUBBER, round=0.2)], at=[-.15, y-.10, F+.048], rotate=[16, 0, 0])]
    handles = cyl("carry", [W/2-.022, y+.035, 0], .015, .29, ACCENT, axis="z", round=.3, mirror="x")
    conns = grp("connectors", [grp("conn", [zc("flange", -.01, .022, .034, STEEL, round=.2), zc("cap", .015, .06, .027, RUBBER, round=.35),
                                            zc("tip", .055, .072, .013, RUBBER, round=.3)])], at=[.17, y+.08, F+.016], repeat=lin(3, sx=.082))
    pads = box("pad", [.29, .017, .17], [.13, .034, .10], RUBBER, round=.4, mirror="xz")
    screws = grp("screws", [bolt("s", [.355, .25, 0], .022, mirror="xy")], at=[0, y, F-.008])
    return ("Control module: cast box with a rolled top edge, rubber-padded feet, a removable cover round the vent slots and rocker switch, a capped connector row, a recessed bay of three cartridge fuses and recessed carry handles in both sides. Base y=0.",
            [L("Hull", [body, switch[0]], .45, .7), L("Metal", [fuses, screws, conns], .35, .9), L("Rubber", [switch[1], pads], .9, 0), L("Accent", [handles], .5, .2)])


def transformer():
    W, H, D, y0 = .60, .46, .34, .07
    top = y0+H
    bx = (-.17, .02, .19)
    tank = grp("tank", [box("tank", [0, y0+H/2, 0], [W, H, D], HULL, round=0.1),
                        box("lid", [0, top-.015, 0], [W+.03, .05, D+.03], HULL_L, round=0.28, blend=0),
                        grp("fins", [box("fin", [0, 0, D/2+.04], [.022, .32, .12], HULL, round=0.28, blend=0, mirror="z", repeat=lin(10, sx=.052))], at=[0, y0+.20, 0], blend=0),
                        box("header", [0, y0+.345, D/2+.025], [.52, .04, .08], HULL_D, round=0.24, blend=0, mirror="z"),
                        box("terminal_box", [W/2+.03, y0+.24, 0], [.10, .26, .23], HULL_L, round=0.18, blend=0.0088),
                        *[cyl(f"seat{i}", [x, top+.012, 0], .068, .045, HULL_L, round=0.12, blend=0) for i, x in enumerate(bx)],
                        cyl("gland_seat", [-.29, top+.008, 0], .04, .045, HULL_L, round=0.12, blend=0),
                        box("rail", [.22, .03, 0], [.10, .04, .58], HULL_D, round=0.22, blend=0.008, mirror="x"),
                        box("web", [.22, .065, 0], [.065, .07, D-.03], HULL_D, round=0.12, blend=0.01, mirror="x"),
                        cyl("hole", [.22, .045, .25], .022, .1, DARK, mode="sub", blend=0.0024, mirror="xz")])
    prof = [[0, -.085], [.04, -.084], [.04, -.06], [.062, -.045], [.036, -.028], [.056, -.01], [.033, .007], [.05, .025], [.03, .042], [.03, .085], [0, .086]]
    bush = [s for i, x in enumerate(bx) for s in (lathe(f"porcelain{i}", [x, top+.105, 0], prof, BRONZE),
                                                  cyl(f"cap{i}", [x, top+.195, 0], .037, .04, STEEL, round=0.16))]
    loop = [bend("loop_bc", .085, .022, "z", (.105, top+.21, 0), (-.12, 0, -.05), (.12, .13, .05), RUBBER),
            bend("loop_a", .065, .022, "z", (-.235, top+.21, 0), (-.10, 0, -.05), (.10, .11, .05), RUBBER),
            cyl("lead_a", [-.30, top+.11, 0], .022, .21, RUBBER)]
    nut = cyl("lead_nut", [-.30, top+.04, 0], .033, .035, STEEL, round=0.14)
    dial = grp("dial", [gauge("g", [0, 0, 0], .06)], at=[W/2+.078, y0+.27, 0], rotate=[0, 90, 0])
    return ("Transformer: one welded oil tank with rounded lid rim, cooling fins front and back, bushing seats, side terminal box and two bolt-down channel feet; three ribbed bushings joined by cable loops and a lead into a lid gland, a gauge. Base y=0.",
            [L("Hull", [tank], .5, .7), L("Metal", [*bush, nut, dial], .35, .8), L("Rubber", loop, .9, 0)])


if __name__ == "__main__":
    types = {f.__name__: f for f in (battery_bank, battery_rack, breaker_box, junction_box_cross, junction_box_large, module_cells, module_control_box, module_power_box, transformer)}
    for t in sys.argv[1:] or types:
        d = DIR / t / "candidates"; d.mkdir(exist_ok=True)
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump(clean({"about": about, "layers": layers}), open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
