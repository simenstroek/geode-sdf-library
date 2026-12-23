"""Batch 17, scifi_kitbash pipes. Usage: python tools/designs/sk_17.py [type ...]  (writes the next candidate of each type).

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

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/pipes"
R, FR, FT, BC = .08, .136, .04, .109
TURN = {"+x": [0, 90, 0], "-x": [0, -90, 0], "+y": [-90, 0, 0], "-y": [90, 0, 0], "+z": [0, 0, 0], "-z": [0, 180, 0]}


def end(n, at, d):
    """The set's flange on a pipe that stops at `at`, facing d (4 primitives)."""
    return grp(n, [cyl("disc", [0, 0, FT/2], FR, FT, STEEL, axis="z", round=.08),
                   cyl("bore", [0, 0, .04], .8*R, .06, DARK, axis="z", mode="sub"),
                   grp("holes", [cyl("hole", [0, 0, FT], .016, .024, DARK, axis="z")], mode="sub", repeat=rad(8, BC, "z")),
                   grp("heads", [cyl("head", [0, 0, -.007], .0136, .018, HULL_D, axis="z", round=.2)], repeat=rad(8, BC, "z"))],
               at=at, rotate=TURN[d])
def pair_x(n, x, y, z=0, **k): return grp(n, [end("e", [x, 0, 0], "+x")], at=[0, y, z], mirror="x", **k)
def run(n, axis, at, length, c=HULL, r=R, **k): return cyl(n, at, r, length, c, axis=axis, **k)
def band(n, axis, at, r=1.25*R, w=.04, c=HULL_L, **k): return cyl(n, at, r, w, c, axis=axis, round=.15, **k)
def bend(n, rr, axis, centre, lo, hi, c=HULL):
    """Elbow: torus of radius rr at `centre`, kept inside the box lo..hi (relative to the centre)."""
    return grp(n, [{"preset": "torus", "name": "ring", "at": [0, 0, 0], "major": rr, "minor": R, "axis": axis, "color": c},
                   box("part", [(a+b)/2 for a, b in zip(lo, hi)], [b-a for a, b in zip(lo, hi)], c, mode="intersect")], at=centre)
def oct_(n, at, r, w, c=HULL_L, axis="x", **k): return S("polygon", n, at, [2*r, w, 2*r], c, points=8, axis=axis, **k)


def pipe_flanged_saddles():
    y = .26
    barrel = grp("barrel", [run("tube", "x", [0, y, 0], .84, r=.15),
                            seam("ring_line", [-.29, y, 0], [.40, .5, .5], .008),
                            seam("hatch", [.02, y+.03, .15], [.20, .15, .08], .008)])
    end_r = grp("end", [band("collar", "x", [.40, y, 0], r=.19, w=.09),
                        seam("collar_groove", [.45, y, 0], [.09, .5, .5], .008),
                        band("step", "x", [.47, y, 0], r=.155, w=.06, c=HULL),
                        cyl("reducer", [.52, y, 0], .12, .08, HULL, axis="x", round=.1),
                        run("neck", "x", [.57, y, 0], .08)], mirror="x")
    saddle = grp("saddle", [band("strap", "x", [.25, y, 0], r=.172, w=.065, c=HULL_D),
                            box("cradle", [.25, .13, 0], [.09, .24, .33], FRAME, round=.03),
                            box("ears", [.25, y, .175], [.085, .05, .07], HULL_D, round=.08, mirror="z"),
                            cyl("ear_bolt", [.25, y+.035, .183], .022, .025, STEEL, round=.2, mirror="z"),
                            box("foot", [.25, .025, 0], [.13, .05, .48], FRAME, round=.1),
                            cyl("foot_bolt", [.25, .058, .205], .023, .022, STEEL, round=.2, mirror="z")], mirror="x")
    acc = [band("mark", "x", [.17, y, 0], r=.155, w=.022, c=ACCENT, mirror="x")]
    return ("Wide pressure pipe on two saddles. A fat barrel with one ring joint and one hatch, grooved collars, a stepped reducer and the set's "
            "flange at each end. Each saddle is a cradle on a bolted foot with a strap over the barrel, bolted down on both sides. Axis x, y=0.26.",
            [L("Hull", [barrel, end_r], .5, .7), L("Frame", [saddle, pair_x("flanges", .60, y)], .6, .7), L("Accent", acc, .6, 0)])


def union_nut(n, x, y, r=.108, w=.075):
    return grp(n, [grp("nut", [oct_("hex", [x, y, 0], r, w), box("parting", [x, y, 0], [.01, .5, .5], DARK, mode="seam", blend=.008)]),
                   oct_("shoulder", [x, y, 0], r-.018, w+.035, c=HULL),
                   band("thread", "x", [x-w/2-.032, y, 0], r=.092, w=.014, c=BRONZE), band("thread2", "x", [x+w/2+.032, y, 0], r=.092, w=.014, c=BRONZE)])


def pipe_tee():
    y = .36
    body = [run("main", "x", [0, y, 0], .76), run("stub", "y", [0, .20, 0], .32),
            band("boss", "x", [0, y, 0], r=.105, w=.22, c=HULL), cyl("boss_down", [0, .29, 0], .103, .10, HULL, round=.1),
            grp("union", [union_nut("u", .23, y)], mirror="x")]
    threads = [band("threads", "y", [0, .14, 0], r=.094, w=.016, repeat=lin(ny=3, sy=.034))]
    acc = [band("mark", "y", [0, .235, 0], r=.11, w=.018, c=ACCENT)]
    ends = [pair_x("run_flanges", .38, y), end("side", [0, FT, 0], "-y")]
    return ("Screwed pipe tee. Run along x with a slim octagon union nut on each arm (parting groove, bronze thread rings), a long threaded side "
            "stub down to y=0. The set's flange on all three ends.",
            [L("Hull", body, .5, .7), L("Frame", ends, .6, .7), L("Metal", threads, .35, 1), L("Accent", acc, .6, 0)])


def pipe_cross():
    y = .34
    body = [run("across", "x", [0, y, 0], .60), run("up", "y", [0, y, 0], .60),
            band("swell_x", "x", [0, y, 0], r=.103, w=.28, c=HULL), band("swell_y", "y", [0, y, 0], r=.103, w=.28, c=HULL),
            cyl("hub", [0, y, 0], .135, .19, HULL, axis="z", round=.12),
            cyl("boss", [0, y, .10], .075, .03, HULL_L, axis="z", round=.2, mirror="z")]
    necks = [band("neck_x", "x", [.245, y, 0], r=.103, w=.04, mirror="x"),
             band("neck_up", "y", [0, y+.245, 0], r=.103, w=.04), band("neck_dn", "y", [0, y-.245, 0], r=.103, w=.04)]
    ends = [pair_x("side_flanges", .30, y), end("top", [0, y+.30, 0], "+y"), end("bottom", [0, FT, 0], "-y")]
    acc = [cyl("cap", [0, y, .12], .028, .014, ACCENT, axis="z", round=.2)]
    return ("Four-way flanged cross in the x-y plane: a calm round hub with a plain boss front and back, four swelled arms with neck bands, "
            "the set's flange on each (the lower one is the base, y=0).",
            [L("Hull", body+necks, .5, .7), L("Frame", ends, .6, .7), L("Accent", acc, .6, 0)])


def pipe_union():
    y = FR
    body = [run("main", "x", [0, y, 0], .82),
            union_nut("union", -.07, y, r=.128, w=.11),
            band("socket", "x", [.20, y, 0], r=.103, w=.11, c=HULL),
            band("collar", "x", [.355, y, 0], r=.095, w=.035, mirror="x")]
    gauge = [cyl("stem", [.20, y+.13, 0], .028, .08, HULL_D),
             cyl("case", [.20, y+.20, 0], .062, .05, HULL_L, axis="z", round=.2),
             cyl("face", [.20, y+.20, .026], .045, .01, GLASS, axis="z")]
    needle = [box("needle", [.213, y+.212, .033], [.008, .042, .006], ACCENT, rotate=[0, 0, -45])]
    return ("Straight pipe with one heavy octagon union nut (parting groove, bronze thread rings), a socket carrying a pressure gauge and the "
            "set's flange on each end. Axis x, resting on the flanges (y=0).",
            [L("Hull", body+gauge, .5, .7), L("Frame", [pair_x("flanges", .41, y)], .6, .7), L("Accent", needle, .6, 0)])


def pipe_rack_bends():
    y0, y1, X, B = FR, .50, .18, .18
    ytop, ym = .66, (y0+y1)/2
    hull, bronze = [], []
    for i, (y, c, out) in enumerate(((y0, HULL, hull), (y1, BRONZE, bronze))):
        out += [run(f"header{i}", "x", [-.03, y, 0], .80, c=c), bend(f"sweep{i}", B, "y", [.37, y, -B], [0, -.2, 0], [.3, .2, .3], c=c),
                band(f"joint{i}", "x", [.37, y, 0], r=.1), band(f"tee{i}", "x", [X, y, 0], r=.105, w=.18, c=c, mirror="x")]
    hull += [run("riser", "y", [X, (y0+ytop)/2, 0], ytop-y0, mirror="x"),
             grp("goose", [bend("gooseneck", .16, "x", [X, ytop, -.16], [-.2, 0, 0], [.2, .3, .3])], mirror="x"),
             band("neck", "y", [X, ytop, 0], r=.1, mirror="x")]
    bracket = [band("clip", "x", [0, ym, 0], r=.098, w=.07, c=FRAME, repeat=lin(ny=2, sy=y1-y0)),
               box("plate", [0, ym, 0], [.07, y1-y0-.14, .05], FRAME, round=.1),
               box("pad", [0, ym, 0], [.12, .09, .07], FRAME, round=.1),
               cyl("bolt", [.033, ym, .04], .017, .02, STEEL, axis="z", round=.2, mirror="x")]
    acc = [box("tag", [0, ym, .037], [.035, .05, .012], ACCENT)]
    ends = [grp("inlets", [end("e", [0, 0, 0], "-x")], at=[-.43, ym, 0], repeat=lin(ny=2, sy=y1-y0)),
            grp("outlets", [end("e", [0, 0, 0], "-z")], at=[.37+B, ym, -B], repeat=lin(ny=2, sy=y1-y0)),
            grp("riser_ends", [end("e", [X, ytop+.16, -.16], "-z")], mirror="x")]
    return ("Pipe harp: a steel header and a bronze header (y=0.136 and 0.50) joined by two risers through forged tees and a bolted bracket; the "
            "headers sweep back and the risers goose-neck back: two flanged inlets face -x, four flanged outlets face -z. Base y=0.",
            [L("Hull", hull, .5, .7), L("Metal", bronze, .35, 1), L("Frame", bracket+ends, .6, .7), L("Accent", acc, .6, 0)])


def pipe_loop_bundle():
    y0, y1, Z, X = FR, .46, .21, .28
    ym, dy = (y0+y1)/2, y1-y0
    pipes, bands = [], []
    for i, y in enumerate((y0, y1)):
        pipes += [run(f"back{i}", "x", [0, y, -Z], 2*X), bend(f"uturn{i}", Z, "y", [X, y, 0], [0, -.2, -.35], [.35, .2, .35]),
                  run(f"front{i}", "x", [-.06, y, Z], 2*X+.12)]
    pipes += [bend("riser_loop", dy/2, "z", [-X, ym, -Z], [-.3, -.3, -.2], [0, .3, .2])]
    bands += [band("sleeves", "x", [X, ym, 0], r=.102, w=.05, repeat=lin(1, 2, 2, 0, dy, 2*Z)),
              band("loop_joints", "x", [-X, ym, -Z], r=.102, w=.05, repeat=lin(ny=2, sy=dy))]
    def clamp(n, x, z):
        return grp(n, [band("rings", "x", [0, ym, 0], r=.104, w=.065, c=HULL_D, repeat=lin(ny=2, sy=dy)),
                       box("web", [0, ym, 0], [.065, dy-.14, .09], HULL_D, round=.1),
                       box("ears", [0, ym, 0], [.09, .06, .17], HULL_D, round=.12),
                       cyl("bolt", [0, ym, .09], .022, .025, STEEL, axis="z", round=.2, mirror="z")], at=[x, 0, z])
    clamps = [clamp("clamp_front", -.19, Z), clamp("clamp_back", .19, -Z)]
    ends = [grp("inlets", [end("e", [0, 0, 0], "-x")], at=[-.40, ym, Z], repeat=lin(ny=2, sy=dy)),
            grp("breaks", [grp("joint", [end("e", [.04, 0, 0], "-x")], mirror="x")], at=[.06, ym, Z], repeat=lin(ny=2, sy=dy))]
    valve = [grp("valve", [box("body", [0, y1, -Z], [.20, .24, .22], HULL_L, round=.08),
                           box("lid_line", [0, y1+.12, -Z], [.15, .05, .16], DARK, mode="seam", blend=.008)]),
             box("lid", [0, y1+.13, -Z], [.11, .03, .12], HULL, round=.2),
             cyl("stem", [0, y1+.16, -Z], .025, .06, STEEL)]
    acc = [box("handle", [0, y1+.19, -Z], [.16, .028, .035], ACCENT, round=.3)]
    return ("Folded pipe bundle: one pipe folded into two stacked loops (U-turns at +x, a vertical return bend at -x), a bolted flange break in the "
            "front run of each loop, two split clamps tying the levels, a box valve on the upper back run and two flanged ends facing -x. Base y=0.",
            [L("Hull", pipes+bands+valve, .5, .7), L("Frame", ends+clamps, .6, .7), L("Accent", acc, .6, 0)])


def pipe_clamp_double():
    y0, y1 = FR, .44
    ym, dy = (y0+y1)/2, y1-y0
    pipes = [run("tubes", "x", [0, ym, 0], .84, repeat=lin(ny=2, sy=dy)),
             band("sleeves", "x", [0, ym, 0], r=.098, w=.05, repeat=lin(2, 2, 1, .54, dy, 0))]
    ends = [grp("flanges", [pair_x("pair", .42, 0)], at=[0, ym, 0], repeat=lin(ny=2, sy=dy))]
    clamp = [band("straps", "x", [0, ym, 0], r=.122, w=.15, c=HULL_D, repeat=lin(ny=2, sy=dy)),
             box("web", [0, ym, 0], [.15, dy, .17], HULL_D, round=.05),
             box("blocks", [0, ym, 0], [.13, .10, .34], HULL_L, round=.12),
             box("foot", [0, .012, 0], [.16, .024, .22], HULL_D, round=.1),
             box("tab", [0, y1+.14, 0], [.09, .09, .09], HULL_D, round=.12)]
    metal = [cyl("bolt", [0, ym, .175], .033, .03, STEEL, axis="z", round=.15, mirror="z"),
             cyl("tab_pin", [0, y1+.15, 0], .022, .12, STEEL, axis="x", round=.2)]
    acc = [box("tag", [0, y1+.13, .046], [.06, .04, .012], ACCENT, mirror="z")]
    return ("Two parallel pipes (0.304 apart) with the set's flange on all four ends, held by one split clamp: two straps, a web, a plain clamp "
            "block with one big bolt each side, a lifting tab on top and a foot under. Base y=0.",
            [L("Hull", pipes+clamp, .5, .7), L("Frame", ends, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


ALL = [pipe_flanged_saddles, pipe_tee, pipe_cross, pipe_union, pipe_rack_bends, pipe_loop_bundle, pipe_clamp_double]
if __name__ == "__main__":
    for f in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = DIR / f.__name__ / "candidates"
        n = f"c{1+max([int(p.stem[1:]) for p in d.glob('c*.json')], default=0):02}"
        about, layers = f()
        (d / f"{n}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__, n)
