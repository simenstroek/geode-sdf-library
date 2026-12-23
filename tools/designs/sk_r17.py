"""Batch R17: sk_17 reworked to the FORM RULES (pipe, swells and flanges are one casting, `weld_ends`). Usage: python tools/designs/sk_r17.py [type ...]  (writes the next candidate of each type).

PIPE STANDARD of this set (round 2). EVERY open end has this one bolted flange, no plain collars:
  main pipe    diameter 0.16  (R = .08, scifi_kit PIPE[2])
  flange       diameter 0.272 (FR = .136), thickness 0.04 (FT)
  outer face   completely FLAT: dark bore diameter 0.128 and 8 sunk holes (diameter 0.032, 0.012 deep) on a 0.218 circle (BC = .109),
               first hole where rad(8, ..) starts, so any 90 degree turn keeps the holes matched
  bolt heads   on the BACK (pipe) side only; nothing stands proud of the face
  mating       end(n, at, d): `at` is where the pipe stops (flange back), the face is at at + FT*d; two ends mate when faces coincide
  elbow/joint bands diameter 0.20 (1.25 x pipe); parallel pipes at least 0.30 apart"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, lathe, grp, lin, rad, L
from scifi_kit import *
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sk_level import weld_ends

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/pipes"
R, FR, FT, BC = .08, .136, .04, .109
TURN = {"+x": [0, 90, 0], "-x": [0, -90, 0], "+y": [-90, 0, 0], "-y": [90, 0, 0], "+z": [0, 0, 0], "-z": [0, 180, 0]}


def run(n, axis, at, length, c=HULL, r=R, **k): return cyl(n, at, r, length, c, axis=axis, **k)
def band(n, axis, at, r=1.25*R, w=.04, c=HULL_L, **k): return cyl(n, at, r, w, c, axis=axis, round=.15, **k)
def bend(n, rr, axis, centre, lo, hi, c=HULL):
    """Elbow: torus of radius rr at `centre`, kept inside the box lo..hi (relative to the centre)."""
    return grp(n, [{"preset": "torus", "name": "ring", "at": [0, 0, 0], "major": rr, "minor": R, "axis": axis, "color": c},
                   box("part", [(a+b)/2 for a, b in zip(lo, hi)], [b-a for a, b in zip(lo, hi)], c, mode="intersect")], at=centre)
def oct_(n, at, r, w, c=HULL_L, axis="x", **k): return S("polygon", n, at, [2*r, w, 2*r], c, points=8, axis=axis, **k)


def cast(ends, body, after=()):
    """One casting: the pipes and swells, the flanges forged on, then the cuts and seams. Returns (group, nuts)."""
    add, cut, bolts = weld_ends(ends)
    return grp("casting", body+add+cut+list(after)), bolts


def pipe_flanged_saddles():
    y = .26
    casting, nuts = cast([([.60, y, 0], "+x"), ([-.60, y, 0], "-x")], [
        run("tube", "x", [0, y, 0], .84, r=.15),
        band("collar", "x", [.40, y, 0], r=.19, w=.09, c=HULL, blend=.004, mirror="x"),
        band("step", "x", [.47, y, 0], r=.155, w=.06, c=HULL, blend=.003, mirror="x"),
        cyl("reducer", [.52, y, 0], .12, .08, HULL, axis="x", round=.1, blend=.004, mirror="x"),
        run("neck", "x", [.565, y, 0], .11, blend=.012, mirror="x"),
        cyl("hatch_boss", [.02, y+.02, .13], .092, .07, HULL, axis="z", round=.1, blend=.012)], [
        seam("collar_groove", [.46, y, 0], [.09, .6, .6], .007, mirror="x"),
        grp("ring_line", [box("half", [-.40, y, 0], [.46, .6, .6], DARK),
                          box("jog", [-.16, y+.12, .12], [.12, .18, .2], DARK, round=.35)], mode="seam", blend=.008)])
    cover = [cyl("cover", [.02, y+.02, .171], .07, .022, HULL_L, axis="z", round=.15)]
    saddle = grp("saddle", [box("cradle", [.25, .14, 0], [.09, .22, .31], FRAME, round=.08),
                            box("foot", [.25, .025, 0], [.14, .05, .48], FRAME, round=.1, blend=.015),
                            box("pocket", [.30, .11, 0], [.035, .10, .17], FRAME, round=.15, mode="sub", blend=.004)], mirror="x")
    strap = grp("strap", [band("band", "x", [.25, y, 0], r=.172, w=.065, c=HULL_D),
                          box("ears", [.25, y, .175], [.085, .05, .07], HULL_D, round=.15, blend=.006, mirror="z")], mirror="x")
    bolts = [grp("ear_bolts", [cyl("ear_bolt", [.25, y+.033, .185], .022, .025, STEEL, round=.3, mirror="z")], mirror="x"),
             grp("foot_bolts", [cyl("foot_bolt", [.25, .056, .205], .023, .022, STEEL, round=.3, mirror="z")], mirror="x"),
             grp("cover_bolts", [cyl("head", [0, 0, 0], .01, .014, STEEL, axis="z", round=.3)], at=[.02, y+.02, .184], repeat=rad(6, .05, "z"))]
    return ("Wide pressure pipe on two saddles. Barrel, grooved collars, stepped reducer, hatch boss and end flanges are one casting; a bolted "
            "hatch cover, one ring line that steps round it. Each saddle is a cast cradle and foot with a bolted strap. Axis x, y=0.26.",
            [L("Hull", [casting]+cover, .5, .7), L("Frame", [saddle, strap], .6, .7), L("Metal", nuts+bolts, .4, .9)])


def union_nut(n, x, y, r=.108, w=.075):
    return grp(n, [oct_("hex", [x, y, 0], r, w, round=.1), box("parting", [x, y, 0], [.01, .5, .5], DARK, mode="seam", blend=.008)])
def socket(n, x, y, r, w): return band(n, "x", [x, y, 0], r=r, w=w, c=HULL, blend=.005)


def pipe_tee():
    y = .36
    casting, nuts = cast([([.38, y, 0], "+x"), ([-.38, y, 0], "-x"), ([0, FT, 0], "-y")], [
        run("main", "x", [0, y, 0], .80), run("stub", "y", [0, .19, 0], .34, blend=.015),
        band("collar", "x", [.325, y, 0], r=.1, w=.03, mirror="x"), band("collar_dn", "y", [0, .075, 0], r=.1, w=.03),
        band("boss", "x", [0, y, 0], r=.105, w=.22, c=HULL, blend=.005), cyl("boss_down", [0, .29, 0], .103, .10, HULL, round=.1, blend=.012),
        band("thread", "y", [0, .14, 0], r=.094, w=.016, c=HULL, blend=.002, repeat=lin(ny=3, sy=.034)),
        grp("socket_r", [socket("s", .23, y, .092, .115)]), grp("socket_l", [socket("s", -.23, y, .092, .115)])])
    return ("Screwed pipe tee, one casting: run along x, swelled boss, threaded side stub down to y=0, union sockets and the set's flange on all "
            "three ends. A slim octagon union nut with its parting groove on each arm.",
            [L("Hull", [casting], .5, .7), L("Frame", [union_nut("u_r", .23, y), union_nut("u_l", -.23, y)], .6, .7), L("Metal", nuts, .4, .9)])


def pipe_union():
    y = FR
    casting, nuts = cast([([.41, y, 0], "+x"), ([-.41, y, 0], "-x")], [
        run("main", "x", [0, y, 0], .86),
        socket("union_socket", -.07, y, .11, .17), socket("gauge_socket", .20, y, .103, .11),
        band("hub", "x", [.365, y, 0], r=.098, w=.05, c=HULL, blend=.004, mirror="x"),
        cyl("gauge_boss", [.20, y+.10, 0], .036, .05, HULL, round=.1, blend=.008)])
    gauge = [cyl("stem", [.20, y+.14, 0], .022, .07, STEEL),
             grp("case", [cyl("can", [.20, y+.20, 0], .064, .056, HULL_L, axis="z", round=.3),
                          cyl("dial", [.20, y+.20, .03], .046, .024, HULL_D, axis="z", mode="sub", blend=.006)])]
    glass = [cyl("lens", [.20, y+.20, .018], .048, .01, GLASS, axis="z", round=.3)]
    return ("Straight pipe, one casting with its sockets, gauge boss and the set's flange on each end. One heavy octagon union nut with a parting "
            "groove, a screwed-in pressure gauge. Axis x, resting on the flanges (y=0).",
            [L("Hull", [casting]+gauge, .5, .7), L("Frame", [union_nut("union", -.07, y, r=.128, w=.11)], .6, .7),
             L("Metal", nuts, .4, .9), L("Glass", glass, .1, 0)])


def pipe_rack_bends():
    y0, y1, X, B = FR, .50, .18, .18
    ytop, ym = .66, (y0+y1)/2
    body = []
    for i, y in enumerate((y0, y1)):
        body += [run(f"header{i}", "x", [-.04, y, 0], .82, blend=.012),
                 bend(f"sweep{i}", B, "y", [.37, y, -B], [0, -.2, 0], [.3, .2, .3]),
                 run(f"tail{i}", "z", [.37+B, y, -B-.008], .03),
                 band(f"joint{i}", "x", [.37, y, 0], r=.098, w=.045, c=HULL, blend=.004),
                 band(f"tee{i}", "x", [X, y, 0], r=.105, w=.18, c=HULL, blend=.008, mirror="x")]
    body += [run("riser", "y", [X, (y0+ytop)/2, 0], ytop-y0, blend=.015, mirror="x"),
             grp("goose", [bend("gooseneck", .16, "x", [X, ytop, -.16], [-.2, 0, 0], [.2, .3, .3])], mirror="x"),
             run("goose_tail", "z", [X, ytop+.16, -.168], .03, mirror="x"),
             band("neck", "y", [X, ytop, 0], r=.1, c=HULL, blend=.004, mirror="x")]
    casting, nuts = cast([([-.43, y0, 0], "-x"), ([-.43, y1, 0], "-x"), ([.37+B, y0, -B], "-z"), ([.37+B, y1, -B], "-z"),
                          ([X, ytop+.16, -.16], "-z"), ([-X, ytop+.16, -.16], "-z")], body)
    bracket = [grp("bracket", [band("clip", "x", [0, ym, 0], r=.098, w=.07, c=FRAME, repeat=lin(ny=2, sy=y1-y0)),
                               box("plate", [0, ym, 0], [.07, y1-y0-.14, .05], FRAME, round=.1, blend=.012),
                               box("pad", [0, ym, 0], [.12, .09, .07], FRAME, round=.1, blend=.005)])]
    bolt = [cyl("bolt", [.033, ym, .04], .017, .02, STEEL, axis="z", round=.3, mirror="x")]
    return ("Pipe harp, one weldment: two headers (y=0.136 and 0.50), two risers through forged tees, swept and goose-necked ends with the set's "
            "flange forged on (two inlets face -x, four outlets face -z), tied by a bolted cast bracket. Base y=0.",
            [L("Hull", [casting], .5, .7), L("Frame", bracket, .6, .7), L("Metal", nuts+bolt, .4, .9)])


def pipe_loop_bundle():
    y0, y1, Z, X = FR, .46, .21, .28
    ym, dy = (y0+y1)/2, y1-y0
    ends = [([-.40, y, Z], "-x") for y in (y0, y1)] + [([x, y, Z], d) for y in (y0, y1) for x, d in ((.02, "+x"), (.10, "-x"))]
    add, cut, nuts = weld_ends(ends)
    main, inlet = [], []
    for i, y in enumerate((y0, y1)):
        inlet.append(run(f"lead{i}", "x", [-.19, y, Z], .44))
        main += [run(f"back{i}", "x", [0, y, -Z], 2*X), bend(f"uturn{i}", Z, "y", [X, y, 0], [0, -.2, -.35], [.35, .2, .35]),
                 run(f"front{i}", "x", [.185, y, Z], .19)]
    main += [bend("riser_loop", dy/2, "z", [-X, ym, -Z], [-.3, -.3, -.2], [0, .3, .2]),
             band("sleeves", "x", [X, ym, 0], r=.1, w=.055, c=HULL, blend=.004, repeat=lin(1, 2, 2, 0, dy, 2*Z)),
             band("loop_joints", "x", [-X, ym, -Z], r=.1, w=.055, c=HULL, blend=.004, repeat=lin(ny=2, sy=dy)),
             box("valve_body", [0, y1, -Z], [.20, .23, .22], HULL, round=.18, blend=.015),
             cyl("valve_neck", [0, y1+.115, -Z], .062, .04, HULL, round=.1, blend=.005)]
    # the flange break: each side of it is its own casting, so the two faces keep a parting line
    n = len(ends)
    mine = lambda i: ends[i][1] == "-x" and ends[i][0][0] > 0
    casts = [grp("casting", main + [add[i] for i in range(n) if mine(i)] + [cut[i] for i in range(n) if mine(i)]),
             grp("lead", inlet + [add[i] for i in range(n) if not mine(i)] + [cut[i] for i in range(n) if not mine(i)])]
    def clamp(n, x, z):
        return grp(n, [band("rings", "x", [0, ym, 0], r=.104, w=.065, c=HULL_D, repeat=lin(ny=2, sy=dy)),
                       box("web", [0, ym, 0], [.065, dy-.14, .09], HULL_D, round=.1, blend=.008),
                       box("ears", [0, ym, 0], [.075, .065, .17], HULL_D, round=.12, blend=.008)], at=[x, 0, z])
    clamps = [clamp("clamp_front", -.19, Z), clamp("clamp_back", .19, -Z)]
    bolts = [grp(f"bolt{i}", [cyl("bolt", [0, ym, .088], .022, .025, STEEL, axis="z", round=.3, mirror="z")], at=[x, 0, z])
             for i, (x, z) in enumerate(((-.19, Z), (.19, -Z)))]
    bonnet = [cyl("bonnet", [0, y1+.14, -Z], .052, .03, HULL_L, round=.35), cyl("stem", [0, y1+.165, -Z], .018, .05, STEEL)]
    acc = [box("handle", [0, y1+.19, -Z], [.16, .028, .035], ACCENT, round=.6)]
    return ("Folded pipe bundle: one pipe folded into two stacked loops (U-turns at +x, a vertical return bend at -x) with the valve body cast "
            "in, a bolted flange break in each front run, two split clamps, a bonnet and lever on the valve, two flanged ends facing -x. Base y=0.",
            [L("Hull", casts+bonnet, .5, .7), L("Frame", clamps, .6, .7), L("Metal", nuts+bolts, .4, .9), L("Accent", acc, .6, 0)])


def pipe_clamp_double():
    y0, y1 = FR, .44
    ym, dy = (y0+y1)/2, y1-y0
    body = []
    for i, y in enumerate((y0, y1)):
        body += [run(f"tube{i}", "x", [0, y, 0], .88),
                 band(f"sleeve{i}", "x", [0, y, 0], r=.098, w=.055, c=HULL, blend=.004, mirror="x")]
        body[-1]["at"] = [.27, y, 0]
    casting, nuts = cast([([x, y, 0], d) for y in (y0, y1) for x, d in ((.42, "+x"), (-.42, "-x"))], body)
    clamp = grp("clamp", [band("straps", "x", [0, ym, 0], r=.122, w=.15, c=HULL_D, repeat=lin(ny=2, sy=dy)),
                          box("web", [0, ym, 0], [.15, dy, .17], HULL_D, round=.08, blend=.012),
                          box("blocks", [0, ym, 0], [.13, .11, .34], HULL_D, round=.12, blend=.012),
                          box("foot", [0, .016, 0], [.17, .032, .22], HULL_D, round=.1, blend=.008),
                          box("tab", [0, y1+.135, 0], [.07, .10, .09], HULL_D, round=.15, blend=.008),
                          cyl("eye", [0, y1+.15, 0], .022, .2, HULL_D, axis="x", mode="sub", blend=.003),
                          box("split", [0, ym, -.3], [.4, 1.2, .6], DARK, mode="seam", blend=.008)])
    metal = [cyl("bolt", [0, ym, .175], .033, .03, STEEL, axis="z", round=.25, mirror="z")]
    return ("Two parallel pipes (0.304 apart), each one casting with its swells and the set's flange on both ends, held by one cast split clamp "
            "with filleted straps, web, bolt blocks, lifting eye and foot. Base y=0.",
            [L("Hull", [casting], .5, .7), L("Frame", [clamp], .6, .7), L("Metal", nuts+metal, .4, .9)])


ALL = [pipe_flanged_saddles, pipe_tee, pipe_union, pipe_rack_bends, pipe_loop_bundle, pipe_clamp_double]
if __name__ == "__main__":
    for f in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = DIR / f.__name__ / "candidates"
        n = f"c{1+max([int(p.stem[1:]) for p in d.glob('c*.json')], default=0):02}"
        about, layers = f()
        (d / f"{n}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__, n)
