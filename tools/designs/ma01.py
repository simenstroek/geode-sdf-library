"""Maori props: hand weapons, long weapons, pendants, comb, adze.  python tools/designs/ma01.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L, horn
import sdfkit

GS, GSD = "#56996b", "#2f6444"
BONE, BONED = "#f8e9c2", "#b88f52"
WOOD, WOODD, DWOOD, DWOODD = "#9c5c34", "#5e341c", "#7a4128", "#4a2414"
FLAX, FLAXD = "#cdab6e", "#9a7a46"
STONE, STONED = "#979a94", "#6c706d"
WHITE, DARK = "#e6dfcc", "#3a2c22"

def rnd(v): return round(v, 4)
def lathe(n, at, prof, c, **k):
    """Profile heights are absolute over `at`; the shape is centred on its own middle, as Geode wants."""
    m = (prof[0][1]+prof[-1][1])/2
    return sdfkit.lathe(n, [at[0], rnd(at[1]+m), at[2]], [[r, rnd(y-m)] for r, y in prof], c, **k)
def tube(n, pts, r, c):
    return grp(n, [{"name": f"{n}_{i}", "brush": "cylinder", "from": [rnd(v) for v in a], "to": [rnd(v) for v in b], "radius": r, "color": c, "round": 1, "blend": 0}
                   for i, (a, b) in enumerate(zip(pts, pts[1:]))])
def spl(n, pts, c): return {"name": n, "points": [[rnd(v) for v in p] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0}
def lens(t, c, R=.3, y=0, h=4):
    """Two big cylinders (axis y) that clip what came before to a lens-shaped cross section of thickness t."""
    return [cyl(f"lens{i}", [0, y, s*(R-t/2)], R, h, c, mode="intersect") for i, s in enumerate((1, -1))]
def slab(t, c, r=.3, y=0): return box("faces", [0, y, 0], [3, 5, t], c, mode="intersect", round=0)
def disc(n, x, y, r, c, d=.2, **k): return cyl(n, [x, y, 0], r, d, c, axis="z", **k)
def arc(n, x, y, r, w, z, d, c, upper=True):
    return grp(n, [disc("o", x, y, r+w/2, c, d, ), disc("i", x, y, r-w/2, c, d+.1, mode="sub"),
                   box("half", [x, y+(1 if upper else -1)*(r+w), 0], [2*(r+w)+.01, 2*(r+w), d+.2], c, mode="intersect")], at=[0, 0, z])
def spiral(n, x, y, r0, step, turns, w, z, d, c, flip=False):
    """Spiral of half rings, as a cutter centred on the face at z."""
    kids = []
    for i in range(turns):
        up = (i % 2 == 0) != flip
        kids.append(arc(f"a{i}", x+(0 if i % 2 == 0 else step), y, r0+i*step, w, z, d, c, up))
    return grp(n, kids)
def cut(n, kids, **k): return grp(n, kids, mode="sub", **k)

def cord_loop(y, z=0, r=.0055):
    """Wrist cord through the butt hole, drooping to a knot at +x, with two tails."""
    f = [(0, y, .023), (.022, y-.006, .026), (.045, .012, .018), (.072, .006, .008), (.098, .010, 0)]
    return [L("Rope", [tube("front", f, r, FLAX), tube("back", [(x, h, -w) for x, h, w in f], r, FLAX), tube("pin", [(0, y, .023), (0, y, -.023)], r, FLAX),
                       ball("knot", [.102, .012, 0], [.022, .022, .020], FLAXD), tube("tail", [(.102, .012, 0), (.128, .022, .004), (.142, .040, .004)], r, FLAX)], .9)]

def mere_pounamu():
    prof = [[0, 0], [.022, .004], [.031, .018], [.030, .034], [.020, .056], [.018, .085], [.022, .12], [.033, .17], [.048, .22], [.063, .27], [.073, .315], [.075, .345], [.070, .375], [.055, .400], [.032, .415], [0, .422]]
    blade = grp("Blade", [lathe("outline", [0, 0, 0], prof, GS), *lens(.034, GS, R=.25, y=.21, h=.6),
                          cyl("hole", [0, .030, 0], .0095, .2, GSD, axis="z", mode="sub"),
                          cyl("butt_groove", [0, .058, 0], .05, .005, GSD, mode="seam", blend=.004)])
    return ("Mass: one lathe outline (butt knob, waist, broad rounded end) clipped to a lens cross section. Cut: cord hole, a groove above the butt. Added: wrist cord. Symmetric.",
            {"is": "club", "aka": ["mere", "patu pounamu", "greenstone club", "war club"], "mount": "held", "layers": {"Stone": {"material": "jade"}, "Rope": {"material": "rope"}}},
            [L("Stone", [blade], .22)]+cord_loop(.030))

def patu_whalebone():
    prof = [[0, 0], [.024, .004], [.032, .020], [.028, .038], [.019, .060], [.018, .095], [.023, .135], [.034, .175], [.048, .215], [.060, .255], [.066, .295], [.055, .34], [0, .37]]
    body = [lathe("outline", [0, 0, 0], prof, BONE), disc("head", .014, .335, .078, BONE, blend=.02), disc("shoulder", .012, .27, .065, BONE, blend=.02),
            disc("notch", -.080, .388, .046, BONE, .3, mode="sub"), disc("tooth", -.052, .347, .011, BONE, .03), disc("nick_a", -.070, .315, .012, BONE, .3, mode="sub"),
            disc("nick_b", .086, .276, .012, BONE, .3, mode="sub"), disc("nick_c", .080, .247, .010, BONE, .3, mode="sub"),
            box("faces", [0, .21, 0], [.4, .6, .032], BONE, mode="intersect", round=.6)]
    z = .017
    carve = cut("carving", [spiral("s1", .024, .345, .006, .0105, 4, .0055, z, .012, BONED), spiral("s2", -.012, .262, .005, .0095, 4, .005, z, .012, BONED, True),
                            arc("sweep_a", .050, .250, .045, .0055, z, .012, BONED), arc("sweep_b", -.028, .322, .036, .0055, z, .012, BONED, False),
                            arc("sweep_c", .004, .185, .022, .0050, z, .012, BONED), arc("sweep_d", -.006, .215, .030, .005, z, .012, BONED, False), spiral("s3", .046, .298, .004, .008, 3, .0046, z, .012, BONED), arc("edge_a", .014, .335, .062, .0045, z, .012, BONED)])
    back = grp("carving_back", carve["children"], mode="sub", at=[0, 0, -2*z])
    body += [carve, back, cyl("hole", [0, .030, 0], .0095, .2, BONED, axis="z", mode="sub"), cyl("butt_groove", [0, .060, 0], .05, .005, BONED, mode="seam", blend=.004)]
    return ("Mass: lathe grip and two discs for the off-centre head, clipped to a flat slab. Cut: notch on one side, edge nicks, spiral grooves on both faces, cord hole. Added: cord. Not symmetric.",
            {"is": "club", "aka": ["patu", "patu paraoa", "bone club", "whalebone club"], "mount": "held", "layers": {"Bone": {"material": "bone"}, "Rope": {"material": "rope"}}},
            [L("Bone", [grp("Patu", body)], .45)]+cord_loop(.030))

def wahaika_wood():
    prof = [[0, 0], [.022, .004], [.033, .018], [.031, .034], [.019, .056], [.017, .10], [.021, .14], [.030, .18], [.040, .215], [.050, .25], [.055, .29], [.040, .33], [0, .36]]
    body = [lathe("outline", [0, 0, 0], prof, DWOOD), disc("head", .022, .338, .086, DWOOD, blend=.025), disc("belly", .024, .275, .066, DWOOD, blend=.03),
            disc("notch", -.092, .318, .064, DWOOD, .3, mode="sub"), disc("spur", -.040, .262, .014, DWOOD, .2, blend=.006),
            box("faces", [0, .21, 0], [.4, .6, .036], DWOOD, mode="intersect", round=.6),
            cyl("hole", [0, .030, 0], .0095, .2, DWOODD, axis="z", mode="sub"), cyl("butt_groove", [0, .058, 0], .05, .005, DWOODD, mode="seam", blend=.004),
            cut("butt_carving", [arc("ring", 0, .030, .020, .004, .018, .012, DWOODD), arc("ring_b", 0, .030, .020, .004, .018, .012, DWOODD, False)])]
    return ("Mass: lathe grip and two discs for the forward-leaning head, flattened. Cut: the deep side notch that names it, cord hole, grooves. Added: the small spur in the notch, cord. Not symmetric.",
            {"is": "club", "aka": ["wahaika", "wooden club", "war club", "patu"], "mount": "held", "layers": {"Wood": {"material": "lumber"}, "Rope": {"material": "rope"}}},
            [L("Wood", [grp("Wahaika", body)], .35)]+cord_loop(.030))

def tuft(n, y, r0, count, out, drop, r, c, phase=0):
    kids = []
    for i in range(count):
        a = math.radians(phase+360*i/count); u, w = math.cos(a), math.sin(a); d = drop*(1 if i % 2 else .78); o = out*(1 if i % 3 else 1.2)
        kids.append(spl(f"{n}{i}", [(u*r0, y, w*r0, r), (u*(r0+o*.7), y-d*.42, w*(r0+o*.7), r*.85), (u*(r0+o), y-d, w*(r0+o), .01)], c))
    return grp(n, kids)

def taiaha():
    rau = grp("Rau", [lathe("blade", [0, 0, 0], [[0, 0], [.052, .008], [.072, .04], [.074, .10], [.062, .22], [.042, .38], [.031, .52], [.029, .60]], WOOD), *lens(.050, WOOD, R=.3, y=.3, h=.7)])
    shaft = lathe("shaft", [0, 0, 0], [[.030, .55], [.033, 1.0], [.036, 1.40], [.038, 1.56]], WOOD)
    collar = [cyl("band_low", [0, 1.455, 0], .058, .038, WOOD, round=.3), cyl("band_mid", [0, 1.51, 0], .056, .032, WOOD, round=.3),
              lathe("upoko", [0, 0, 0], [[.040, 1.53], [.062, 1.555], [.068, 1.60], [.058, 1.645], [.036, 1.66]], WOOD),
              cut("eyes", [spiral(f"e{i}", .012*0, 1.598, .007, .009, 3, .006, 0, .02, WOODD) for i in range(1)], at=[0, 0, .066]),
              cut("eyes_b", [spiral("e", 0, 1.598, .007, .009, 3, .006, 0, .02, WOODD)], at=[0, 0, -.066])]
    arero = grp("Arero", [lathe("tongue", [0, 0, 0], [[.036, 1.64], [.034, 1.675], [.074, 1.735], [.070, 1.765], [.040, 1.84], [0, 1.91]], WOOD), *lens(.044, WOOD, R=.2, y=1.75, h=.34),
                          box("midrib", [0, 1.77, .023], [.007, .18, .012], WOODD, mode="sub", mirror="z"),
                          box("chevron", [.030, 1.745, .021], [.062, .008, .016], WOODD, mode="sub", rotate=[0, 0, 38], mirror="xz", repeat=lin(ny=3, sy=.028))])
    grooves = [cyl("g", [0, y, 0], .08, .006, WOODD, mode="seam", blend=.006) for y in (1.545, 1.652, 1.412)]
    rope = [cyl("lash", [0, 1.415, 0], .047, .016, FLAX, round=.8, repeat=lin(ny=3, sy=.0175)), cyl("tie", [0, 1.482, 0], .048, .022, FLAX, round=.5)]
    feathers = [lathe("ruff", [0, 0, 0], [[.03, 1.27], [.082, 1.33], [.070, 1.385], [.040, 1.41]], WHITE), tuft("white", 1.385, .046, 12, .085, .17, .022, WHITE), tuft("dark", 1.315, .058, 14, .14, .23, .019, DARK, 14)]
    return ("Mass: turned shaft. Lower end widens into the flat striking blade (rau), upper end: bound collar, carved head, flat pointed tongue (arero). Cut: ring grooves, spiral eyes, tongue ridge. Added: flax lashing, feather and hair collar.",
            {"is": "staff", "aka": ["taiaha", "fighting staff", "quarterstaff", "war staff"], "mount": "held", "layers": {"Wood": {"material": "lumber"}, "Rope": {"material": "rope"}, "Feather": {"material": "feather"}}},
            [L("Wood", [rau, shaft, *collar, *grooves, arero], .4), L("Rope", rope, .9), L("Feather", feathers, .85)])

def tewhatewha():
    Y = 1.12; z = .022
    head = grp("Blade", [disc("fan", 0, Y, .34, WOOD, .2), box("half", [.3, Y, 0], [.6, 1.2, .3], WOOD, mode="intersect"),
                         disc("top_hollow", .23, Y+.39, .25, WOOD, .3, mode="sub"), disc("low_hollow", .18, Y-.39, .26, WOOD, .3, mode="sub"),
                         slab(.044, WOOD, y=Y), disc("feather_hole", .19, Y-.085, .026, WOODD, .3, mode="sub"),
                         cut("carving", [spiral("s1", .14, Y+.05, .014, .022, 4, .011, z, .014, WOODD), spiral("s1b", .14, Y+.05, .014, .022, 4, .011, -z, .014, WOODD),
                                         grp("edge", [disc("o", 0, Y, .296, WOODD, .014), disc("i", 0, Y, .282, WOODD, .1, mode="sub"), box("half", [.3, Y, 0], [.3, .8, .1], WOODD, mode="intersect")], at=[0, 0, z]),
                                         grp("edge_b", [disc("o", 0, Y, .296, WOODD, .014), disc("i", 0, Y, .282, WOODD, .1, mode="sub"), box("half", [.3, Y, 0], [.3, .8, .1], WOODD, mode="intersect")], at=[0, 0, -z])])])
    shaft = lathe("shaft", [0, 0, 0], [[0, 0], [.019, .04], [.033, .14], [.034, .6], [.039, 1.0], [.042, 1.36], [.028, 1.40], [0, 1.42]], WOOD)
    spur = grp("Spur", [horn("spur", [-.15, 1.245, 0], .20, .085, .012, 10, 105, .044, WOOD, round=.2)])
    bands = [cyl(f"band{i}", [0, y, 0], r, .028, WOOD, round=.4) for i, (y, r) in enumerate([(1.355, .055), (.86, .050), (.81, .048)])]
    grooves = [cyl("g", [0, y, 0], .08, .006, WOODD, mode="seam", blend=.006) for y in (.16, .20, .835)]
    x, y = .19, Y-.085
    rope = [tube("tie", [(x, y, .024), (x, y, -.024), (x, y-.06, -.012), (x, y-.09, 0), (x, y-.06, .012), (x, y, .024)], .008, FLAX), ball("knot", [x, y-.095, 0], [.038, .045, .038], FLAX)]
    feathers = [lathe("ruff", [x, 0, 0], [[.018, y-.22], [.056, y-.16], [.044, y-.115], [.016, y-.09]], WHITE),
                grp("tuft", [tuft("white", y-.11, .018, 9, .045, .16, .022, WHITE), tuft("dark", y-.14, .024, 10, .08, .21, .019, DARK, 20)], at=[x, 0, 0])]
    return ("Mass: long turned shaft pointed at the foot; near the top a flat quarter-round blade on one side. Cut: hollowed top and bottom edges, feather hole, spirals and an edge line. Added: curved spur behind, bands, hanging feather bunch.",
            {"is": "club", "aka": ["tewhatewha", "long club", "war staff", "axe club"], "mount": "held", "layers": {"Wood": {"material": "lumber"}, "Rope": {"material": "rope"}, "Feather": {"material": "feather"}}},
            [L("Wood", [shaft, head, spur, *bands, *grooves], .4), L("Rope", rope, .9), L("Feather", feathers, .85)])

def spear_plain():
    shaft = lathe("shaft", [0, 0, 0], [[0, 0], [.020, .03], [.030, .15], [.036, 1.0], [.038, 1.70], [.040, 1.86], [.030, 1.90]], WOOD)
    wood = [shaft, cyl("collar", [0, 1.655, 0], .056, .055, WOOD, round=.35), cyl("butt_band", [0, .17, 0], .042, .040, WOOD, round=.4)]
    point = grp("Point", [lathe("leaf", [0, 0, 0], [[.034, 1.855], [.060, 1.91], [.105, 2.00], [.092, 2.06], [.050, 2.16], [0, 2.28]], STONE), *lens(.056, STONE, R=.19, y=2.05, h=.5),
                          box("tang", [0, 1.855, 0], [.056, .07, .046], STONED, round=.2),
                          box("chip", [.112, 2.03, .03], [.02, .05, .05], STONE, mode="sub", rotate=[0, 30, 20])])
    rope = [cyl("wrap", [0, 1.78, 0], .056, .030, FLAX, round=.85, repeat=lin(ny=6, sy=.029)), grp("cross", [box("s", [0, 0, 0], [.026, .20, .018], FLAXD, round=.8)], at=[0, 1.78, .055], rotate=[0, 0, 30]),
            grp("cross_b", [box("s", [0, 0, 0], [.026, .20, .018], FLAXD, round=.8)], at=[0, 1.78, .055], rotate=[0, 0, -30]), ball("knot", [.052, 1.70, 0], .052, FLAX)]
    return ("Mass: tapered turned shaft. Added: broad faceted stone point with a midrib, socketed in a thick flax lashing with crossed turns; wooden collar and butt band. Symmetric.",
            {"is": "spear", "aka": ["tao", "lashed spear", "stone tipped spear", "javelin"], "mount": "held", "layers": {"Wood": {"material": "lumber"}, "Stone": {"material": "stone"}, "Rope": {"material": "rope"}}},
            [L("Wood", wood, .45), L("Stone", [point], .55), L("Rope", rope, .9)])

def staff_tokotoko():
    shaft = lathe("shaft", [0, 0, 0], [[0, 0], [.034, .006], [.037, .03], [.031, .10], [.035, .50], [.042, .80]], WOOD)
    turned = [cyl(f"ring{i}", [0, y, 0], r, h, WOOD, round=.4) for i, (y, r, h) in enumerate([(.075, .045, .026), (.125, .045, .026), (.52, .046, .028), (.80, .072, .036), (.975, .072, .036), (1.15, .074, .036)])]
    drums = [cyl("drum_low", [0, .888, 0], .062, .15, WOOD, round=.12), cyl("drum_high", [0, 1.062, 0], .063, .15, WOOD, round=.12),
             lathe("knob", [0, 0, 0], [[.050, 1.165], [.072, 1.19], [.075, 1.215], [.055, 1.245], [0, 1.258]], WOOD)]
    faces = []
    for j, (y, fl) in enumerate([(.888, False), (1.062, True)]):
        for k, turn in enumerate((0, 90, 180, 270)):
            faces.append(grp(f"carve{j}_{k}", [spiral("s", 0, y+(.014 if k % 2 else -.014), .010, .016, 3, .010, .064, .024, WOODD, fl ^ bool(k % 2)),
                                               arc("sweep", 0, y+(-.072 if k % 2 else .072), .046, .010, .064, .024, WOODD, bool(k % 2))], rotate=[0, turn+(45 if j else 0), 0], mode="sub"))
    grooves = [cyl("g", [0, y, 0], .11, .008, WOODD, mode="seam", blend=.006) for y in (.035, .30, .55, 1.19)]
    return ("Mass: turned staff, thin foot, thick carved upper third. Cut: spirals and curved grooves round two drums, ring grooves. Added: turned collars and knob. Rotationally built.",
            {"is": "staff", "aka": ["tokotoko", "walking stick", "orator's staff", "carved staff"], "mount": "held", "layers": {"Wood": {"material": "lumber"}}},
            [L("Wood", [shaft, *turned, *drums, *faces, *grooves], .35)])

def neck_cord(x, y, top, spread=.038, z=.0):
    """Lashed knot on a pendant's eye at (x, y) with two strands rising in a V to `top`."""
    return L("Rope", [tube("eye_loop", [(x, y, .028), (x, y, -.028), (x, y+.045, -.012), (x, y+.055, 0), (x, y+.045, .012), (x, y, .028)], .0065, FLAX),
                      cyl("binding", [x, y+.052, 0], .0135, .012, FLAX, round=.8, repeat=lin(ny=3, sy=.0115)),
                      tube("strand_a", [(x, y+.06, 0), (x-spread, top, 0)], .0065, FLAX), tube("strand_b", [(x, y+.06, 0), (x+spread, top, 0)], .0065, FLAX)], .9)

def pendant_hei_matau():
    bend = grp("Bend", [disc("o", 0, .095, .095, BONE, .05), disc("i", .012, .118, .050, BONE, .2, mode="sub"), box("below", [0, .02, 0], [.3, .2, .2], BONE, mode="intersect"),
                        disc("notch", .022, -.006, .017, BONE, .2, mode="sub")])
    parts = [bend,
             grp("Shank", [disc("o", .05, .12, .145, BONE, .05), disc("i", .091, .1366, .130, BONE, .2, mode="sub"), box("clip", [-.045, .191, 0], [.11, .142, .2], BONE, mode="intersect")]),
             grp("Point", [disc("o", -.03, .12, .125, BONE, .05), disc("i", -.0414, .1575, .110, BONE, .2, mode="sub"), box("clip", [.07, .162, 0], [.09, .085, .2], BONE, mode="intersect")]),
             horn("barb", [.047, .134, 0], .035, .024, .002, 30, 188, .05, BONE),
             horn("spur", [-.022, .236, 0], .030, .018, .002, 80, 205, .05, BONE),
             disc("eye_boss", 0, .252, .024, BONE, .05),
             box("faces", [0, .14, 0], [.24, .28, .034], BONE, mode="intersect", round=.55),
             disc("eye", 0, .254, .0095, BONED, .2, mode="sub")]
    z = .018
    for i, (px, py, fl) in enumerate([(-.064, .070, False), (-.036, .030, True), (.040, .032, False), (.068, .072, True)]):
        parts.append(cut(f"carve{i}", [spiral("s", px, py, .0035, .0065, 3, .0036, z, .008, BONED, fl), spiral("sb", px, py, .0035, .0065, 3, .0036, -z, .008, BONED, fl)]))
    return ("Mass: a flat plate: ring-shaped bend, curved shank, tapering point, barb and spur, all cut from discs. Added: eye boss, flax cord. Cut: eye hole, foot notch, small spiral grooves on both faces. Not symmetric.",
            {"is": "pendant", "aka": ["hei matau", "fish hook necklace", "bone hook", "amulet"], "mount": "held", "scale": 3, "layers": {"Bone": {"material": "bone"}, "Rope": {"material": "rope"}}},
            [L("Bone", [grp("Hook", parts)], .35), neck_cord(0, .256, .36, .032)])

def comb_heru():
    z = .0125
    plate = [box("body", [0, .197, 0], [.174, .110, .03], BONE, round=.06), disc("flare_cut", .092, .250, .054, BONE, .2, mode="sub", mirror="x"),
             box("crest", [0, .282, 0], [.108, .050, .03], BONE), disc("lobe", .054, .282, .025, BONE, .03, mirror="x"),
             disc("crown", 0, .284, .037, BONE, .03), disc("curl_cut", .064, .250, .013, BONE, .2, mode="sub", mirror="x")]
    teeth = grp("Teeth", [lathe(f"tooth{i}", [rnd((i-3.5)*.02214), 0, 0], [[0, 0], [.0030, .004], [.0054, .045], [.0068, .11], [.0068, .158]], BONE) for i in range(8)])
    carve = []
    for side, nm in ((z+.0025, "f"), (-z-.0025, "b")):
        carve.append(cut(f"carve_{nm}", [spiral("sl", -.042, .172, .0055, .0085, 3, .0045, side, .008, BONED), spiral("sr", .034, .172, .0055, .0085, 3, .0045, side, .008, BONED, True),
                                        box("rule", [0, .149, side], [.14, .0045, .008], BONED), box("rule_top", [0, .202, side], [.075, .0045, .008], BONED),
                                        arc("horn_l", -.030, .268, .018, .0045, side, .008, BONED), arc("horn_r", .030, .268, .018, .0045, side, .008, BONED),
                                        arc("throat", 0, .232, .020, .0045, side, .008, BONED, False), box("stem", [0, .232, side], [.0045, .045, .008], BONED)]))
    body = grp("Comb", plate+[box("faces", [0, .2, 0], [.4, .4, .025], BONE, mode="intersect", round=.3), *carve, disc("hole", 0, .296, .0095, BONED, .2, mode="sub")])
    return ("Mass: one flat plate with a waisted neck and a curled crest, eight long teeth. Cut: hole, curl notches, spiral and line carving on both faces. Symmetric but for the spirals' turn.",
            {"is": "comb", "aka": ["heru", "hair comb", "bone comb", "hair ornament"], "mount": "held", "scale": 2, "layers": {"Bone": {"material": "bone"}}},
            [L("Bone", [teeth, body], .4)])

def pendant_toki():
    a = math.degrees(math.atan2(.028, .27))
    stone = grp("Toki", [box("slab", [0, .135, 0], [.17, .27, .042], GS, round=.55),
                         box("taper", [.052+.06, .135, 0], [.12, .5, .2], GS, mode="sub", rotate=[0, 0, a], mirror="x"),
                         disc("edge_curve", 0, .22, .221, GS, .2, mode="intersect"),
                         box("bevel", [0, -.004, .033], [.3, .10, .03], GS, mode="sub", rotate=[17, 0, 0], mirror="z"),
                         *lens(.048, GS, R=.17, y=.135, h=.5),
                         disc("eye", 0, .236, .012, GSD, .2, mode="sub")])
    return ("Mass: a flat greenstone adze blade, narrow at the top, spreading to a curved ground edge. Cut: bevels on both faces at the edge, suspension hole. Added: lashed flax cord. Symmetric.",
            {"is": "pendant", "aka": ["toki", "adze pendant", "greenstone necklace", "amulet"], "mount": "held", "scale": 3, "layers": {"Stone": {"material": "jade"}, "Rope": {"material": "rope"}}},
            [L("Stone", [stone], .2), neck_cord(0, .238, .39)])

def pendant_roimata():
    drop = grp("Drop", [spl("curve", [(.000, .268, 0, .024), (.016, .225, 0, .037), (.026, .160, 0, .050), (.018, .100, 0, .049), (-.006, .052, 0, .036), (-.040, .018, 0, .017), (-.052, .012, 0, .010)], GS),
                        *lens(.040, GS, R=.14, y=.14, h=.5),
                        spiral("swirl", .016, .130, .007, .011, 4, .005, .021, .008, GSD) | {"mode": "sub"},
                        disc("eye", .002, .258, .010, GSD, .2, mode="sub")])
    return ("Mass: one curved drop, swelling below the middle and drawn to a soft point, lens cross section. Cut: eye hole, a shallow spiral. Added: lashed flax cord. Not symmetric.",
            {"is": "pendant", "aka": ["roimata", "drop pendant", "teardrop necklace", "greenstone amulet"], "mount": "held", "scale": 3, "layers": {"Stone": {"material": "jade"}, "Rope": {"material": "rope"}}},
            [L("Stone", [drop], .2), neck_cord(.002, .260, .39)])

def adze_toki():
    haft = [spl("haft", [(-.085, .030, 0, .033), (-.100, .11, 0, .024), (-.078, .28, 0, .027), (-.040, .43, 0, .031), (-.018, .52, 0, .040), (-.022, .575, 0, .042)], "#b98d5a"),
            ball("butt", [-.085, .034, 0], [.082, .062, .070], "#b98d5a")]
    ang = -38                                   # the foot points forward and down
    foot = grp("Foot", [box("foot", [.075, -.012, 0], [.19, .056, .062], "#b98d5a", round=.45)], at=[-.025, .555, 0], rotate=[0, 0, ang])
    wedge = [box("flare_side", [.20, .040, .145], [.6, .3, .14], STONE, mode="sub", rotate=[0, 10, 0], mirror="z"),
             box("flare_under", [.05, -.033, 0], [.36, .08, .3], STONE, mode="sub", rotate=[0, 0, -7])]
    blade = grp("Blade", [grp("Toki", [box("stone", [.17, .048, 0], [.29, .072, .15], STONE, round=.14), *wedge,
                                       cyl("edge_curve", [.13, .048, 0], .185, .3, STONE, mode="intersect"),
                                       box("bevel_top", [.32, .122, 0], [.20, .09, .3], STONED, mode="sub", rotate=[0, 0, -24]),
                                       box("butt_facet", [.02, .10, 0], [.09, .05, .3], STONE, mode="sub", rotate=[0, 0, 22])])], at=[-.025, .555, 0], rotate=[0, 0, ang])
    def band(n, x, rot=0, h=.132, y=.020, w=.128, c=FLAX):
        return grp(n, [box("o", [0, 0, 0], [.019, h+.016, w+.016], c, round=.6), box("i", [0, 0, 0], [.2, h-.012, w-.012], c, round=.4, mode="sub")], at=[x, y, 0], rotate=[0, 0, rot])
    lash = grp("Lashing", [band("b0", .035), band("b1", .056), band("b2", .077), band("b3", .098), band("x1", .066, 34, .152, w=.136, c=FLAXD), band("x2", .066, -34, .152, w=.136, c=FLAXD)], at=[-.025, .555, 0], rotate=[0, 0, ang])
    wraps = grp("Haft_wrap", [cyl("turn", [0, 0, 0], .046, .020, FLAX, round=.85, repeat=lin(ny=4, sy=.0195))], at=[-.029, .475, 0], rotate=[0, 0, -12])
    return ("Mass: a crooked haft with a forward foot; a heavy ground stone blade lashed along the foot, its wide edge across the swing as on a real adze. Cut: edge bevel, butt facet. Added: flax lashing in bands and crossed turns, haft wrap.",
            {"is": "adze", "aka": ["toki", "stone adze", "lashed adze", "woodworking tool"], "mount": "held", "layers": {"Wood": {"material": "lumber"}, "Stone": {"material": "basalt"}, "Rope": {"material": "rope"}}},
            [L("Wood", haft+[foot], .6), L("Stone", [blade], .5), L("Rope", [lash, wraps], .9)])

DIRS = {**{n: "weapons" for n in ("mere_pounamu", "patu_whalebone", "wahaika_wood", "taiaha", "tewhatewha", "spear_plain", "staff_tokotoko")},
        **{n: "jewellery" for n in ("pendant_hei_matau", "comb_heru", "pendant_toki", "pendant_roimata")}, "adze_toki": "tools"}

if __name__ == "__main__":
    for n in sys.argv[1:] or DIRS:
        about, tags, layers = globals()[n]()
        p = ROOT / "maori/props" / DIRS[n] / n / "candidates/c01.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"about": about, "tags": {"schema": 1, **tags}, "layers": layers}, indent=1), encoding="utf-8")
