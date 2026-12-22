"""Japanese set, batch V (fusuma, shoji, step chest, clothing chest).  python tools/designs/jp_V.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, IRON, IRON2, BRONZE, GOLD = "#5b3b28", "#8a6242", "#b58a5c", "#3b3f45", "#555b63", "#6f7f5f", "#c39a3c"
LAC, PAPER, PLASTER, SEAM = "#54291f", "#e6dfcd", "#d5cbb2", "#3f2a1d"


def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}


def bay(tz=.022):
    """1.82 x 2.2 m bay shared by the screens: half posts, grooved sill and head, nageshi both sides, top beam."""
    groove = lambda n, y: box(n, [0, y, 0], [1.72, .035, .038], SEAM, mode="sub", repeat=lin(1, 1, 2, 0, 0, 2*tz))
    return [grp("Sill", [box("sill", [0, .035, 0], [1.72, .07, .13], AGW, round=.04), groove("sill_grooves", .07)]),
            grp("Head", [box("kamoi", [0, 1.815, 0], [1.72, .09, .13], AGW), groove("head_grooves", 1.77)]),
            box("post", [.88, 1.1, 0], [.06, 2.2, .14], DKW, round=.06, mirror="x"),
            box("nageshi", [0, 1.885, .078], [1.82, .10, .036], DKW, round=.12, mirror="z"),
            box("top_beam", [0, 2.16, 0], [1.82, .08, .13], DKW, round=.05)]


def nail_covers():
    return grp("Nail_covers", [S("polygon", "rosette", [.88, 1.885, .098], [.075, .016, .075], BRONZE, points=6, axis="z"),
                               cyl("boss", [.88, 1.885, .108], .016, .016, GOLD, axis="z", round=.4)], mirror="x")


def screen_fusuma():
    # panels: (x centre, z); the left one runs in the front groove
    PW, Y0, Y1, F = .875, .06, 1.775, .045
    XS = (("L", -.4125, .028), ("R", .4125, -.028))
    wood, paper, metal = bay(.028), [], []
    for tag, x, z in XS:
        wood.append(grp(f"Frame_{tag}", [box("leaf", [x, (Y0+Y1)/2, z], [PW, Y1-Y0, .036], LAC if tag == "L" else "#3f1f18", round=.08),
                                         box("field", [x, (Y0+Y1)/2, z], [PW-2*F, Y1-Y0-2*F, .1], LAC, mode="sub"),
                                         ]))
        hx = x+PW/2-.135 if tag == "L" else x-PW/2+.135
        paper.append(grp(f"Paper_{tag}", [box("sheet", [x, (Y0+Y1)/2, z], [PW-2*F+.01, Y1-Y0-2*F+.01, .016], PAPER),
                                          cyl("pull_hole", [hx, .86, z], .058, .1, PAPER, axis="z", mode="sub")]))
        metal.append(grp(f"Hikite_{tag}", [cyl("rim", [hx, .86, z], .068, .032, BRONZE, axis="z", round=.15),
                                           cyl("dish", [hx, .86, z+.025], .046, .036, LAC, axis="z", mode="sub"),
                                           cyl("dish_back", [hx, .86, z-.025], .046, .036, LAC, axis="z", mode="sub"),
                                           cyl("boss", [hx, .86, z], .014, .022, GOLD, axis="z", round=.3)]))
        metal.append(grp(f"Corners_{tag}", [box("cap", [PW/2-.028, Y0+.028, z], [.058, .058, .044], BRONZE, mirror="x", round=.05),
                                           box("cap_top", [PW/2-.028, Y1-.028, z], [.058, .058, .044], BRONZE, mirror="x", round=.05)], at=[x, 0, 0]))
    wood += [box("tsuka", [0, 2.0, 0], [.07, .26, .07], DKW),
             box("slat", [0, 2.02, 0], [.028, .22, .05], AGW, repeat=lin(14, 1, 1, .118, 0, 0))]
    paper.append(box("kokabe", [0, 2.02, -.005], [1.72, .22, .03], PLASTER))

    # painting: thin raised relief, clipped to each paper sheet; far things 4 mm proud, near things 8 mm
    def relief(n, tag, proud, c, kids):
        x, z = next((x, z) for t, x, z in XS if t == tag)
        return grp(n, kids+[box("sheet_clip", [x, (Y0+Y1)/2, z+.006+proud/2], [PW-2*F, Y1-Y0-2*F, proud+.004], c, mode="intersect")])
    def peak(n, x, y, z, s, c): return box(n, [x, y, z], [s, s, .2], c, rotate=[0, 0, 45], round=.12)
    def cloud(n, x, y, z, w):  # a bar with three round scallops along its top
        return grp(n, [box("bar", [0, 0, 0], [w, .052, .2], GOLD, round=1),
                       grp("lobes", [cyl("lobe", [0, 0, 0], .037, .2, GOLD, axis="z")], at=[-w*.05, .022, 0], repeat=lin(3, 1, 1, w*.24, 0, 0)),
                       cyl("crown", [w*.05, .048, 0], .044, .2, GOLD, axis="z")], at=[x, y, z])
    def pad(n, x, y, z, w):
        return grp(n, [ball("a", [0, 0, 0], [w*.8, w*.5, .3], GREEN), ball("b", [-w*.32, -w*.04, 0], [w*.5, w*.3, .3], GREEN), ball("c", [w*.33, -w*.02, 0], [w*.52, w*.34, .3], GREEN),
                       box("flat", [0, -w*.33, 0], [w*1.4, w*.5, .4], GREEN, mode="sub")], at=[x, y, z])
    ZL, ZR, GREEN, LIGHT, FAR, NEAR = .028, -.028, "#3f5c38", "#7f9c5c", "#8fa0aa", "#5d7089"
    PADS = ((-.48, 1.43, .34), (-.66, 1.29, .26), (-.24, .60, .30), (-.34, 1.13, .24))
    paper += [relief("Far_hill", "R", .002, FAR, [peak("far_peak", .50, .02, ZR, .66, FAR), peak("foot", .06, -.14, ZR, .50, FAR)]),
              relief("Near_hill", "R", .003, NEAR, [peak("near_peak", .2, -.08, ZR, .56, NEAR)]),
              relief("Sun", "R", .004, "#b8432f", [cyl("sun", [.60, 1.38, ZR], .12, .2, "#b8432f", axis="z")]),
              relief("Mist_R", "R", .007, GOLD, [cloud("mist1", .58, .42, ZR, .40), cloud("mist2", .20, .22, ZR, .30), cloud("mist3", .30, 1.20, ZR, .30)]),
              relief("Hill_L", "L", .002, FAR, [peak("foot", -.14, -.12, ZL, .60, FAR)]),
              relief("Mist_L", "L", .006, GOLD, [cloud("mist4", -.23, 1.50, ZL, .28), cloud("mist5", -.24, .33, ZL, .36)]),
              relief("Trunk", "L", .010, DKW, [
                  spl("trunk", [(-.80, .04, ZL, .078), (-.66, .40, ZL, .064), (-.70, .76, ZL, .048), (-.55, 1.06, ZL, .040), (-.50, 1.38, ZL, .022)], DKW),
                  spl("bough", [(-.68, .52, ZL, .038), (-.50, .60, ZL, .028), (-.34, .54, ZL, .020), (-.14, .60, ZL, .012)], DKW),
                  spl("twig", [(-.57, 1.04, ZL, .030), (-.70, 1.20, ZL, .020), (-.70, 1.32, ZL, .012)], DKW),
                  spl("twig2", [(-.58, 1.00, ZL, .022), (-.46, 1.10, ZL, .016), (-.34, 1.12, ZL, .010)], DKW),
                  grp("bark", [box("slit", [0, 0, 0], [.07, .014, .012], "#2a1a10", repeat=lin(1, 7, 1, 0, .105, 0))], at=[-.695, .46, ZL+.019], rotate=[0, 0, -9], mode="sub")]),
              relief("Needles", "L", .011, GREEN, [pad(f"pad{i}", x, y, ZL, w) for i, (x, y, w) in enumerate(PADS)]),
              relief("Needle_light", "L", .012, LIGHT, [ball(f"tip{i}", [x-w*.02, y+w*.15, ZL], [w*.56, w*.11, .3], LIGHT) for i, (x, y, w) in enumerate(PADS)]),
              relief("Rock", "L", .012, "#5f635f", [box("rock", [-.68, .06, ZL], [.34, .22, .2], "#5f635f", rotate=[0, 0, 24], round=.25)])]
    # backs: rows of one-tone wave arches
    WAVE = "#a9a890"
    for tag, x, z in XS:
        paper.append(grp(f"Waves_{tag}", [cyl("o", [0, 0, 0], .094, .01, WAVE, axis="z"), cyl("i", [0, 0, 0], .074, .1, WAVE, axis="z", mode="sub"),
                                          cyl("o2", [0, 0, 0], .052, .01, WAVE, axis="z"), cyl("i2", [0, 0, 0], .032, .1, WAVE, axis="z", mode="sub"),
                                          box("lower", [0, -.1, 0], [.3, .2, .2], WAVE, mode="sub")], at=[x, .30, z-.009], repeat=lin(4, 3, 1, .188, .105, 0)))
    metal.append(nail_covers())
    about = ("Fusuma bay, 1.82 x 2.2 m. Carries: half posts at both edges (bays tile), grooved sill and kamoi head, nageshi tie on both faces, top beam, slatted transom over plaster. "
             "Two lacquered leaves overlap in two grooves; paper is set inside each frame; round dished bronze pulls, corner caps and nail covers. Painting (pine, hills, gold mist, sun) is thin raised relief.")
    return about, [L("Wood", wood, .5), L("Plaster", paper, .95), L("Metal", metal, .4, 1)]


def screen_shoji():
    PW, Y0, Y1, F, KOSHI = .875, .06, 1.775, .05, .46
    wood, paper = bay(), []
    for tag, x, z in (("L", -.2375, .022), ("R", .4125, -.022)):  # left leaf slid a fifth open
        iw = PW-2*F; py0, py1 = KOSHI+.06, Y1-F
        hx = -PW/2+F/2 if tag == "L" else PW/2-F/2
        kids = [box("leaf", [0, (Y0+Y1)/2, 0], [PW, Y1-Y0, .036], PALE, round=.06),
                box("light", [0, (py0+py1)/2, 0], [iw, py1-py0, .1], PALE, mode="sub"),
                box("skirt_recess", [0, (Y0+F+.02+KOSHI)/2, .02], [iw, KOSHI-Y0-F-.02, .018], AGW, mode="sub", mirror="z"),
                grp("waves", [cyl("o", [0, 0, 0], .085, .016, SEAM, axis="z"), cyl("i", [0, 0, 0], .066, .1, SEAM, axis="z", mode="sub"),
                              cyl("o2", [0, 0, 0], .042, .016, SEAM, axis="z"), cyl("i2", [0, 0, 0], .024, .1, SEAM, axis="z", mode="sub"),
                              box("lower", [0, -.1, 0], [.3, .2, .2], SEAM, mode="sub")], at=[0, .245, .011], repeat=lin(4, 2, 1, .19, .10, 0), mode="sub", mirror="z"),
                box("finger", [hx, .95, 0], [.022, .13, .2], SEAM, mode="sub", round=.4),
                box("mullion", [0, (py0+py1)/2, .007], [.024, py1-py0+.02, .024], PALE, round=.35, repeat=lin(2, 1, 1, iw/3, 0, 0)),
                box("kumiko", [0, (py0+py1)/2, .001], [iw+.01, .022, .018], "#a57c52", round=.35, repeat=lin(1, 5, 1, 0, (py1-py0)/6, 0)),
                grp("back_bars", [box("ring", [0, 0, 0], [iw+.05, py1-py0+.05, .014], PALE), box("hole", [0, 0, 0], [iw-.03, py1-py0-.03, .1], PALE, mode="sub"),
                                  box("mid", [0, 0, 0], [iw, .028, .014], PALE, repeat=lin(1, 2, 1, 0, (py1-py0)/3, 0))], at=[0, (py0+py1)/2, -.018])]
        wood.append(grp(f"Leaf_{tag}", kids, at=[x, 0, z]))
        paper.append(box(f"paper_{tag}", [x, (py0+py1)/2, z-.008], [iw+.02, py1-py0+.02, .006], PAPER))
    iw, py0, py1 = PW-2*F, KOSHI+.06, Y1-F
    cell = (py1-py0)/6
    paper.append(grp("Flower_patch", [grp("petals", [ball("petal", [0, 0, 0], [.064, .064, .008], "#c9b98f")], repeat=rad(5, .038, "z")),
                                      ball("heart", [0, 0, .002], [.04, .04, .008], "#a8956a")], at=[.4125+iw/3, py0+1.5*cell, -.027]))
    wood += [box("back_renji", [0, 2.02, -.022], [.03, .24, .012], AGW, repeat=lin(7, 1, 1, .246, 0, 0)),
             box("tsuka", [0, 2.0, 0], [.07, .26, .08], DKW),
             box("ranma_rail", [0, 2.02, .012], [1.72, .024, .03], DKW),
             box("renji", [0, 2.02, .004], [.022, .24, .026], AGW, repeat=lin(20, 1, 1, .082, 0, 0))]
    paper.append(box("ranma_paper", [0, 2.02, -.012], [1.72, .24, .012], PAPER))
    metal = [nail_covers()]
    about = ("Koshidaka shoji bay, 1.82 x 2.2 m. Carries: half posts (bays tile), grooved sill and head, nageshi both faces, top beam, latticed transom. "
             "Each leaf is one board-thick frame cut through for the light and recessed for the plank skirt with a batten; coarse kumiko by two repeats; finger slot; paper behind.")
    return about, [L("Wood", wood, .7), L("Plaster", paper, .95), L("Metal", metal, .4, 1)]


def pull(n, x, y, z, r, **k):
    """Iron drop pull: backing plate and a half ring hanging from it."""
    return grp(n, [cyl("o", [0, 0, .016], r, .018, IRON2, axis="z"), cyl("i", [0, 0, .016], r*.66, .1, IRON2, axis="z", mode="sub"),
                   box("low", [0, -r, .016], [3*r, 2*r, .1], IRON2, mode="intersect"), box("plate", [0, 0, .004], [r*2.7, r*.75, .012], IRON, round=.1)], at=[x, y, z], **k)


def stair_tansu():
    N, RUN, RISE, FZ = 8, .25, .3, .385
    a = math.degrees(math.atan2(RISE, RUN)); d = math.hypot(RUN, RISE)
    def diag(n, size, c, dy, **k):  # one box per step, repeated up the pitch line
        return grp(n, [grp("flight", [box("one", [0, 0, 0], size, c, rotate=[0, 0, -a], **k)], repeat=lin(N, 1, 1, d, 0, 0))],
                   at=[0, RISE*(N+1)/2+dy, 0], rotate=[0, 0, a])
    body = [diag("columns", [RUN+.002, 2.4, 2*FZ], AGW, -1.2-.02), box("floor", [0, 1.2, 0], [2.0, 2.4, 1], AGW, mode="intersect")]
    X = lambda i: -1+RUN*i
    metal, fronts = [], []
    # (first col, last col, first row, last row, kind)
    cells = [(0, 2, 0, 0, "d"), (1, 2, 1, 1, "d"), (2, 2, 2, 2, "d"), (3, 4, 0, 1, "s"), (3, 4, 2, 2, "d"), (3, 3, 3, 3, "d"), (4, 4, 3, 3, "d"), (4, 4, 4, 4, "d"),
             (5, 7, 0, 0, "d"), (5, 7, 1, 1, "d"), (5, 7, 2, 3, "s"), (5, 5, 4, 5, "d"), (6, 7, 4, 5, "s"), (6, 7, 6, 6, "d"), (7, 7, 7, 7, "d")]
    for k, (i0, i1, j0, j1, kind) in enumerate(cells):
        x0, x1, y0, y1 = X(i0)+.02, X(i1+1)-.02, RISE*j0+(.03 if j0 == 0 else .012), RISE*(j1+1)-(.055 if j1 == i0 else .012)
        cx, cy, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
        body.append(box(f"open{k}", [cx, cy, FZ], [w, h, .07], SEAM, mode="sub"))
        if kind == "d":
            out = .09 if k == 1 else 0
            fronts.append(box(f"drawer{k}", [cx, cy, FZ-.033+out], [w-.014, h-.014, .044], PALE, round=.04))
            if out:
                fronts.append(grp("tray", [box("box", [0, 0, 0], [w-.04, h-.05, .12], AGW), box("inside", [0, .03, 0], [w-.08, h-.05, .08], SEAM, mode="sub")], at=[cx, cy, FZ]))
        else:
            for s, (dx, zz) in enumerate(((-w/4+.004, FZ-.02), (w/4-.004, FZ-.03))):
                fronts.append(grp(f"slider{k}_{s}", [box("leaf", [0, 0, 0], [w/2+.012, h-.012, .024], PALE),
                                                     box("panel", [0, 0, .012], [w/2-.07, h-.09, .016], AGW, mode="sub"),
                                                     cyl("finger", [(w/4-.045)*(1 if s == 0 else -1), 0, .012], .022, .02, SEAM, axis="z", mode="sub")], at=[cx+dx, cy, zz]))
    Z = FZ-.011
    def ringpull(n, at, **k):
        return grp(n, [cyl("o", [0, -.018, .016], .034, .012, IRON2, axis="z"), cyl("i", [0, -.018, .016], .022, .1, IRON2, axis="z", mode="sub"),
                       cyl("plate", [0, 0, .005], .036, .012, IRON, axis="z", round=.2), cyl("boss", [0, 0, .014], .011, .022, IRON2, axis="z", round=.5)], at=at, **k)
    metal.append(grp("Knob_flight", [grp("row", [grp("level", [ringpull("knob", [0, 0, 0])], rotate=[0, 0, -a])], repeat=lin(4, 1, 1, d, 0, 0))],
                     at=[0, 1.2, FZ-.011], rotate=[0, 0, a]))
    metal += [ringpull("knob_g", [.125, 1.05, FZ-.011]), ringpull("knob_top", [.875, 2.23, FZ-.011])]
    metal += [pull("pull_low", -.625, .165, Z, .045, repeat=lin(2, 1, 1, .36, 0, 0)), pull("pull_b", -.5, .45, Z+.09, .05), pull("pull_mid", 0, .75, Z, .05),
              pull("pull_base", .625, .31, Z, .045, repeat=lin(2, 2, 1, .36, .29, 0)), pull("pull_top", .75, 1.95, Z, .045),
              cyl("lock", [.625, .53, Z+.004], .048, .014, IRON, axis="z", round=.15),
              cyl("keyhole", [.625, .525, Z+.012], .012, .02, "#14100d", axis="z")]
    PANEL = "#6a4830"
    back = lambda n, x, y, w, h, **k: box(n, [x, y, -FZ], [w, h, .03], PANEL, mode="sub", blend=.012, chamfer=True, **k)
    body += [back("back_low", .5, .61, .38, 1.06, repeat=lin(2, 1, 1, .5, 0, 0)), back("back_high", .75, 1.49, .38, .46),
             back("back_mid", -.25, .46, .38, .76), back("back_foot", -.75, .16, .38, .16),
             box("end_panel", [1.0, 1.2, 0], [.05, 2.24, .64], PANEL, mode="sub")]
    wood = [grp("Carcass", body), grp("Fronts", fronts),
            box("end_board", [.968, 1.2, 0], [.02, 2.22, .62], PANEL),
            box("end_rail", [.978, 1.2, 0], [.024, .06, .64], AGW),
            grp("Treads", [diag("boards", [RUN+.01, .045, 2*FZ+.04], PALE, -.0225, round=.12),
                           grp("noses", [grp("row", [grp("level", [cyl("nose", [0, 0, 0], .027, 2*FZ+.04, PALE, axis="z", round=.3)], rotate=[0, 0, -a])], repeat=lin(N, 1, 1, d, 0, 0))],
                               at=[-RUN/2, RISE*(N+1)/2-.026, 0], rotate=[0, 0, a]),
                           grp("wear", [grp("row", [grp("level", [ball("hollow", [0, 0, 0], [.14, .024, .4], "#c9a071")], rotate=[0, 0, -a])], repeat=lin(N, 1, 1, d, 0, 0))],
                               at=[0, RISE*(N+1)/2+.001, 0], rotate=[0, 0, a], mode="sub")])]
    metal += [box("corner_straps", [.975, 1.2, FZ-.02], [.065, .13, .06], IRON, round=.08, mirror="z", repeat=lin(1, 3, 1, 0, 1.13, 0)),
              box("joint_straps", [.982, 1.2, .17], [.022, .22, .055], IRON, round=.1, mirror="z"),
              box("foot_iron", [-.975, .09, FZ-.02], [.065, .13, .06], IRON, round=.08, mirror="z")]
    for j, y in enumerate((.72, 1.72)):
        metal.append(grp(f"carry{j}", [box("plate", [0, 0, 0], [.014, .12, .34], IRON, round=.1),
                                       box("ear", [.026, .012, .12], [.05, .045, .035], IRON2, mirror="z"),
                                       box("grip", [.046, .012, 0], [.028, .028, .27], IRON2, round=.4)], at=[.985, y, 0]))
    about = ("Kaidan-dansu, 2 x 2.4 x 0.8 m, eight steps of 0.3 x 0.25. Mass: one column repeated up the pitch line, clipped to the floor. Cut: every drawer and cupboard opening; drawer slabs and sliding leaves set back in them. "
             "Treads and nose irons by one diagonal repeat each. Iron drop pulls, knobs, lock, carrying handles on the tall end; board seams on the back.")
    return about, [L("Wood", wood, .6), L("Metal", metal, .45, 1)]


def tansu_chest():
    W, D = 1.1, .46
    FZ = D/2
    HOLE = "#2a1c14"
    wood, metal = [], []
    halves = ((.07, .52), (.535, 1.0))
    for i, (y0, y1) in enumerate(halves):
        cy, h = (y0+y1)/2, y1-y0
        kids = [box("case", [0, cy, 0], [W, h, D], AGW, round=.02),
                box("end_panel", [W/2, cy, 0], [.036, h-.11, D-.11], "#7a5533", mode="sub", mirror="x", blend=.014, chamfer=True),
                box("back_boards", [0, cy, -FZ], [.008, h+.2, .08], SEAM, mode="seam", blend=.01, repeat=lin(4, 1, 1, .25, 0, 0))]
        wood.append(grp(f"Case{i}", kids))
    wood += [box("base", [0, .045, 0], [W+.05, .09, D+.04], DKW, round=.06),
             box("base_notch", [0, 0, 0], [W-.22, .07, D+.2], SEAM, mode="sub", round=.3),
             grp("Top", [box("board", [0, 1.008, 0], [W+.045, .038, D+.035], DKW, round=.1),
                         box("tray", [0, 1.03, 0], [W-.05, .026, D-.06], AGW, mode="sub", blend=.008, chamfer=True)])]
    openings = [(-.51, .51, .105, .29), (-.51, .51, .31, .485),   # lower: two long drawers
                (-.51, .51, .80, .965),                            # upper: one long drawer
                (-.51, .09, .57, .675), (-.51, .09, .69, .78),     # two small drawers
                (.11, .51, .57, .78)]                              # locking door
    cuts, fronts = [], []
    for k, (x0, x1, y0, y1) in enumerate(openings):
        c, s = [(x0+x1)/2, (y0+y1)/2], [x1-x0, y1-y0]
        cuts.append(box(f"open{k}", [c[0], c[1], FZ], [s[0], s[1], .06], SEAM, mode="sub"))
        out = .08 if k == 3 else 0
        fronts.append(box(f"front{k}", [c[0], c[1], FZ-.03+out], [s[0]-.012, s[1]-.012, .046], PALE, round=.04))
        if out:
            fronts.append(grp("tray", [box("box", [0, 0, 0], [s[0]-.04, s[1]-.026, .12], AGW), box("inside", [0, .025, 0], [s[0]-.08, s[1]-.03, .08], SEAM, mode="sub")], at=[c[0], c[1], FZ-.005]))
    wood = [grp("Carcass", wood[:2]+cuts)]+wood[2:]+fronts
    Z = FZ-.007

    def corner(n, x, y, sx, sy, s=.125):
        """Large pierced corner plate wrapping the side; (x, y) is the outer corner, sx/sy point outward."""
        u = lambda a, b, z=FZ: [x-sx*a, y-sy*b, z]
        return grp(n, [box("face", u(s/2, s/2, FZ+.002), [s, s, .012], IRON),
                       cyl("scallop", u(s*1.04, s*1.04), s*.55, .1, HOLE, axis="z", mode="sub"),
                       cyl("notch", u(s, s*.36), s*.13, .1, HOLE, axis="z", mode="sub"),
                       box("heart", u(s*.35, s*.35), [s*.18, s*.18, .1], HOLE, mode="sub", rotate=[0, 0, 45]),
                       box("wrap", [x+sx*.002, y-sy*s/2, FZ-.06], [.012, s, .128], IRON)], mirror="x")
    for i, (y0, y1) in enumerate(halves):
        metal += [corner(f"low{i}", W/2, y0, 1, -1), corner(f"high{i}", W/2, y1, 1, 1)]
        metal.append(grp(f"Carry_loop{i}", [box("plate", [0, 0, 0], [.014, .09, .24], IRON, round=.15),
                                            box("ear", [.022, .012, .085], [.045, .04, .03], IRON2, mirror="z"),
                                            box("bail", [.04, .012, 0], [.024, .024, .19], IRON2, round=.4)], at=[W/2-.015, (y0+y1)/2+.02, 0], mirror="x"))
    metal += [pull("pulls_low", 0, .297, Z, .045, repeat=lin(2, 2, 1, .56, .2, 0)), pull("pulls_top", 0, .89, Z, .045, repeat=lin(2, 1, 1, .56, 0, 0)),
              pull("pull_shut", -.21, .735, Z, .032), pull("pull_open", -.21, .622, Z+.08, .032),
              grp("Lock_long", [box("plate", [0, 0, .006], [.11, .105, .012], IRON, round=.12),
                                grp("engraved", [cyl("o", [0, -.006, .014], .037, .012, IRON2, axis="z"), cyl("i", [0, -.006, .014], .027, .1, IRON2, axis="z", mode="sub")], mode="sub"),
                                cyl("key", [0, -.006, .012], .011, .02, HOLE, axis="z", mode="sub")], at=[0, .275, Z], repeat=lin(1, 2, 1, 0, .195, 0)),
              box("lock_bar", [0, .30, Z+.022], [.034, .41, .014], IRON2, round=.15),
              box("staple", [0, .30, Z+.018], [.07, .022, .026], IRON, round=.2, repeat=lin(1, 3, 1, 0, .17, 0)),
              box("bar_tip", [0, .505, Z+.022], [.038, .038, .014], IRON2, rotate=[0, 0, 45]),
              grp("Door_lock", [S("polygon", "plate", [0, 0, .006], [.14, .012, .14], IRON, points=8, axis="z"),
                                grp("engraved", [cyl("o", [0, 0, .013], .057, .01, IRON2, axis="z"), cyl("i", [0, 0, .013], .047, .1, IRON2, axis="z", mode="sub")], mode="sub"),
                                cyl("hub", [0, 0, .014], .034, .012, IRON2, axis="z"),
                                cyl("key", [0, .006, .02], .011, .04, HOLE, axis="z", mode="sub"),
                                box("slot", [0, -.012, .02], [.009, .03, .04], HOLE, mode="sub")], at=[.37, .675, Z]),
              grp("Hinges", [cyl("knuckle", [0, 0, .014], .013, .065, IRON2),
                             box("strap", [.065, 0, .008], [.13, .028, .012], IRON),
                             box("point", [.13, 0, .008], [.032, .032, .012], IRON, rotate=[0, 0, 45]),
                             cyl("bud", [.158, 0, .008], .01, .012, IRON, axis="z")], at=[.116, .675, Z], repeat=lin(1, 2, 1, 0, .13, 0)),
              box("top_straps", [0, 1.02, 0], [.06, .018, D+.045], IRON, round=.1, repeat=lin(2, 1, 1, .78, 0, 0))]
    about = ("Kasane-dansu, two stacked halves 1.1 x 1.0 x 0.46 m on a notched base under a top board. Each half one case with sunk end panels; openings cut and drawer and door fronts set back in them; "
             "large pierced corner plates wrapping the sides (mirrored), drop pulls by repeat, lock plates, strap hinges, carrying loops on the ends; back boards by seams.")
    return about, [L("Wood", wood, .6), L("Metal", metal, .45, 1)]


ALL = {"screen_fusuma": screen_fusuma, "screen_shoji": screen_shoji, "stair_tansu": stair_tansu, "tansu_chest": tansu_chest}
if __name__ == "__main__":
    for name in sys.argv[1:] or ALL:
        d = next((ROOT / "japanese").glob(f"*/*/{name}"))
        about, layers = ALL[name]()
        n = 1 + max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")], default=0)
        (d / "candidates" / f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(name, f"c{n:02d}")
