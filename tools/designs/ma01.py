"""Maori props: hand weapons, long weapons, pendants, comb, adze.  python tools/designs/ma01.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L, horn
import sdfkit

GS, GSD = "#3f7a55", "#2c5a3e"
BONE, BONED = "#dccfae", "#a98f62"
WOOD, WOODD, DWOOD, DWOODD = "#7a4a2c", "#4a2a18", "#55301f", "#321a10"
FLAX, FLAXD = "#b89a63", "#8a6f42"
STONE, STONED = "#7d7f7c", "#5c5f5e"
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

def cord_loop(y, z=0, r=.006):
    """Wrist cord through the butt hole, looping out to +x, with a knot and tail."""
    return [L("Rope", [tube("loop", [(0, y, .026), (.035, y-.004, .03), (.075, y+.004, .012), (.105, y+.022, 0), (.075, y+.012, -.014), (.035, y+.004, -.03), (0, y, -.026), (0, y, .026)], r, FLAX),
                       ball("knot", [.105, y+.022, 0], [.026, .022, .022], FLAXD), tube("tail", [(.105, y+.022, 0), (.14, y+.03, .003)], r, FLAX)], .9)]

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
            disc("notch", -.088, .392, .040, BONE, .3, mode="sub"), disc("nick_a", -.070, .315, .012, BONE, .3, mode="sub"),
            disc("nick_b", .086, .276, .012, BONE, .3, mode="sub"), disc("nick_c", .080, .247, .010, BONE, .3, mode="sub"),
            box("faces", [0, .21, 0], [.4, .6, .032], BONE, mode="intersect", round=.35)]
    z = .017
    carve = cut("carving", [spiral("s1", .024, .345, .006, .0105, 4, .0055, z, .012, BONED), spiral("s2", -.012, .262, .005, .0095, 4, .005, z, .012, BONED, True),
                            arc("sweep_a", .050, .250, .045, .0055, z, .012, BONED), arc("sweep_b", -.028, .322, .036, .0055, z, .012, BONED, False),
                            arc("sweep_c", .004, .185, .022, .0050, z, .012, BONED)])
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
    rau = grp("Rau", [lathe("blade", [0, 0, 0], [[0, 0], [.040, .008], [.056, .04], [.058, .10], [.048, .22], [.032, .38], [.024, .52], [.022, .60]], WOOD), *lens(.038, WOOD, R=.3, y=.3, h=.7)])
    shaft = lathe("shaft", [0, 0, 0], [[.023, .55], [.026, 1.0], [.028, 1.40], [.030, 1.56]], WOOD)
    collar = [cyl("band_low", [0, 1.455, 0], .044, .035, WOOD, round=.3), cyl("band_mid", [0, 1.51, 0], .042, .030, WOOD, round=.3),
              lathe("upoko", [0, 0, 0], [[.030, 1.53], [.048, 1.555], [.052, 1.60], [.044, 1.645], [.028, 1.66]], WOOD),
              cut("eyes", [spiral(f"e{i}", .012*0, 1.598, .007, .009, 3, .006, 0, .02, WOODD) for i in range(1)], at=[0, 0, .050]),
              cut("eyes_b", [spiral("e", 0, 1.598, .007, .009, 3, .006, 0, .02, WOODD)], at=[0, 0, -.050])]
    arero = grp("Arero", [lathe("tongue", [0, 0, 0], [[.028, 1.64], [.026, 1.675], [.052, 1.73], [.050, 1.755], [.028, 1.82], [0, 1.87]], WOOD), *lens(.034, WOOD, R=.2, y=1.75, h=.3),
                          box("midrib", [0, 1.75, .018], [.007, .18, .012], WOODD, mode="sub", mirror="z"),
                          box("chevron", [.022, 1.735, .016], [.045, .007, .014], WOODD, mode="sub", rotate=[0, 0, 38], mirror="xz", repeat=lin(ny=3, sy=.028))])
    grooves = [cyl("g", [0, y, 0], .08, .006, WOODD, mode="seam", blend=.006) for y in (1.545, 1.652, 1.412)]
    rope = [cyl("lash", [0, 1.415, 0], .036, .016, FLAX, round=.8, repeat=lin(ny=3, sy=.0175)), cyl("tie", [0, 1.482, 0], .036, .022, FLAX, round=.5)]
    feathers = [lathe("ruff", [0, 0, 0], [[.02, 1.30], [.052, 1.345], [.046, 1.39], [.028, 1.41]], WHITE), tuft("white", 1.385, .030, 11, .055, .12, .015, WHITE), tuft("dark", 1.335, .036, 13, .095, .17, .013, DARK, 14)]
    return ("Mass: turned shaft. Lower end widens into the flat striking blade (rau), upper end: bound collar, carved head, flat pointed tongue (arero). Cut: ring grooves, spiral eyes, tongue ridge. Added: flax lashing, feather and hair collar.",
            {"is": "staff", "aka": ["taiaha", "fighting staff", "quarterstaff", "war staff"], "mount": "held", "layers": {"Wood": {"material": "lumber"}, "Rope": {"material": "rope"}, "Feather": {"material": "feather"}}},
            [L("Wood", [rau, shaft, *collar, *grooves, arero], .4), L("Rope", rope, .9), L("Feather", feathers, .85)])

def tewhatewha():
    Y = 1.19; z = .019
    head = grp("Blade", [disc("fan", 0, Y, .285, WOOD, .2), box("half", [.3, Y, 0], [.6, 1, .3], WOOD, mode="intersect"),
                         disc("top_hollow", .20, Y+.33, .21, WOOD, .3, mode="sub"), disc("low_hollow", .15, Y-.33, .22, WOOD, .3, mode="sub"),
                         slab(.036, WOOD, y=Y), disc("feather_hole", .15, Y-.075, .022, WOODD, .3, mode="sub"),
                         cut("carving", [spiral("s1", .10, Y+.05, .012, .018, 4, .009, z, .014, WOODD), spiral("s1b", .10, Y+.05, .012, .018, 4, .009, -z, .014, WOODD),
                                         grp("edge", [disc("o", 0, Y, .246, WOODD, .012), disc("i", 0, Y, .234, WOODD, .1, mode="sub"), box("half", [.3, Y, 0], [.3, .6, .1], WOODD, mode="intersect")], at=[0, 0, z]),
                                         grp("edge_b", [disc("o", 0, Y, .246, WOODD, .012), disc("i", 0, Y, .234, WOODD, .1, mode="sub"), box("half", [.3, Y, 0], [.3, .6, .1], WOODD, mode="intersect")], at=[0, 0, -z])])])
    shaft = lathe("shaft", [0, 0, 0], [[0, 0], [.014, .04], [.025, .14], [.026, .6], [.030, 1.0], [.032, 1.36], [.022, 1.40], [0, 1.42]], WOOD)
    spur = grp("Spur", [horn("spur", [-.125, 1.245, 0], .165, .065, .008, 10, 105, .034, WOOD, round=.2)])
    bands = [cyl(f"band{i}", [0, y, 0], r, .028, WOOD, round=.4) for i, (y, r) in enumerate([(1.355, .042), (.99, .038), (.95, .036)])]
    grooves = [cyl("g", [0, y, 0], .08, .006, WOODD, mode="seam", blend=.006) for y in (.16, .20, .97)]
    x, y = .15, Y-.075
    rope = [tube("tie", [(x, y, .024), (x, y, -.024), (x, y-.06, -.012), (x, y-.09, 0), (x, y-.06, .012), (x, y, .024)], .008, FLAX), ball("knot", [x, y-.095, 0], [.038, .045, .038], FLAX)]
    feathers = [lathe("ruff", [x, 0, 0], [[.012, y-.20], [.038, y-.15], [.030, y-.11], [.012, y-.09]], WHITE),
                grp("tuft", [tuft("white", y-.11, .012, 8, .03, .13, .016, WHITE), tuft("dark", y-.14, .016, 9, .055, .18, .014, DARK, 20)], at=[x, 0, 0])]
    return ("Mass: long turned shaft pointed at the foot; near the top a flat quarter-round blade on one side. Cut: hollowed top and bottom edges, feather hole, spirals and an edge line. Added: curved spur behind, bands, hanging feather bunch.",
            {"is": "club", "aka": ["tewhatewha", "long club", "war staff", "axe club"], "mount": "held", "layers": {"Wood": {"material": "lumber"}, "Rope": {"material": "rope"}, "Feather": {"material": "feather"}}},
            [L("Wood", [shaft, head, spur, *bands, *grooves], .4), L("Rope", rope, .9), L("Feather", feathers, .85)])

def spear_plain():
    shaft = lathe("shaft", [0, 0, 0], [[0, 0], [.014, .03], [.021, .15], [.027, 1.0], [.028, 1.70], [.030, 1.86], [.022, 1.90]], WOOD)
    wood = [shaft, cyl("collar", [0, 1.675, 0], .040, .045, WOOD, round=.35), cyl("butt_band", [0, .17, 0], .030, .030, WOOD, round=.4)]
    point = grp("Point", [lathe("leaf", [0, 0, 0], [[.026, 1.855], [.040, 1.90], [.068, 1.965], [.060, 2.01], [.034, 2.085], [0, 2.17]], STONE), *lens(.040, STONE, R=.14, y=2.0, h=.4),
                          box("tang", [0, 1.855, 0], [.040, .06, .032], STONED, round=.2),
                          box("chip", [.075, 1.985, .03], [.02, .05, .05], STONE, mode="sub", rotate=[0, 30, 20])])
    rope = [cyl("wrap", [0, 1.79, 0], .038, .022, FLAX, round=.85, repeat=lin(ny=6, sy=.0215)), grp("cross", [box("s", [0, 0, 0], [.020, .15, .012], FLAXD, round=.8)], at=[0, 1.79, .037], rotate=[0, 0, 30]),
            grp("cross_b", [box("s", [0, 0, 0], [.020, .15, .012], FLAXD, round=.8)], at=[0, 1.79, .037], rotate=[0, 0, -30]), ball("knot", [.036, 1.72, 0], .036, FLAX)]
    return ("Mass: tapered turned shaft. Added: broad faceted stone point with a midrib, socketed in a thick flax lashing with crossed turns; wooden collar and butt band. Symmetric.",
            {"is": "spear", "aka": ["tao", "lashed spear", "stone tipped spear", "javelin"], "mount": "held", "layers": {"Wood": {"material": "lumber"}, "Stone": {"material": "stone"}, "Rope": {"material": "rope"}}},
            [L("Wood", wood, .45), L("Stone", [point], .55), L("Rope", rope, .9)])

def staff_tokotoko():
    shaft = lathe("shaft", [0, 0, 0], [[0, 0], [.024, .006], [.026, .03], [.022, .10], [.025, .50], [.030, .80]], WOOD)
    turned = [cyl(f"ring{i}", [0, y, 0], r, h, WOOD, round=.4) for i, (y, r, h) in enumerate([(.075, .032, .022), (.125, .032, .022), (.52, .033, .024), (.80, .050, .034), (.975, .050, .034), (1.15, .052, .034)])]
    drums = [cyl("drum_low", [0, .888, 0], .045, .15, WOOD, round=.12), cyl("drum_high", [0, 1.062, 0], .046, .15, WOOD, round=.12),
             lathe("knob", [0, 0, 0], [[.035, 1.165], [.052, 1.19], [.054, 1.215], [.040, 1.24], [0, 1.252]], WOOD)]
    faces = []
    for j, (y, fl) in enumerate([(.888, False), (1.062, True)]):
        for k, turn in enumerate((0, 90, 180, 270)):
            faces.append(grp(f"carve{j}_{k}", [spiral("s", 0, y+(.014 if k % 2 else -.014), .008, .012, 3, .008, .047, .018, WOODD, fl ^ bool(k % 2)),
                                               arc("sweep", 0, y+(-.072 if k % 2 else .072), .038, .008, .047, .018, WOODD, bool(k % 2))], rotate=[0, turn+(45 if j else 0), 0], mode="sub"))
    grooves = [cyl("g", [0, y, 0], .08, .006, WOODD, mode="seam", blend=.006) for y in (.035, .30, .55, 1.19)]
    return ("Mass: turned staff, thin foot, thick carved upper third. Cut: spirals and curved grooves round two drums, ring grooves. Added: turned collars and knob. Rotationally built.",
            {"is": "staff", "aka": ["tokotoko", "walking stick", "orator's staff", "carved staff"], "mount": "held", "layers": {"Wood": {"material": "lumber"}}},
            [L("Wood", [shaft, *turned, *drums, *faces, *grooves], .35)])

def neck_cord(x, y, top, spread=.038, z=.0):
    """Lashed knot on a pendant's eye at (x, y) with two strands rising in a V to `top`."""
    return L("Rope", [tube("eye_loop", [(x, y, .028), (x, y, -.028), (x, y+.045, -.012), (x, y+.055, 0), (x, y+.045, .012), (x, y, .028)], .0065, FLAX),
                      cyl("binding", [x, y+.052, 0], .0135, .012, FLAX, round=.8, repeat=lin(ny=3, sy=.0115)),
                      tube("strand_a", [(x, y+.06, 0), (x-spread, top, 0)], .0065, FLAX), tube("strand_b", [(x, y+.06, 0), (x+spread, top, 0)], .0065, FLAX)], .9)

def pendant_hei_matau():
    s = .00098
    P = lambda px, py, r: (rnd((px-600)*s), rnd((772-py)*s), 0, rnd(max(.01, r*s)))
    hook = spl("hook", [P(606, 508, 20), P(585, 535, 18), P(560, 578, 22), P(543, 630, 21), P(541, 690, 24), P(562, 732, 28), P(602, 746, 24), P(642, 728, 30), P(664, 688, 28), P(662, 635, 20), P(652, 585, 13), P(648, 545, 6)], BONE)
    parts = [hook, spl("barb", [P(660, 620, 16), P(636, 627, 12), P(610, 650, 5)], BONE), spl("spur", [P(580, 540, 14), P(562, 552, 10), P(546, 546, 5)], BONE),
             disc("eye_boss", P(603, 508, 0)[0], P(603, 508, 0)[1], .028, BONE, .1),
             box("faces", [0, .15, 0], [.4, .5, .034], BONE, mode="intersect", round=.55),
             disc("eye", P(603, 510, 0)[0], P(603, 510, 0)[1], .0095, BONED, .2, mode="sub")]
    z = .018
    for i, (px, py, fl) in enumerate([(548, 672, False), (575, 727, True), (625, 733, False), (660, 686, True)]):
        parts.append(cut(f"carve{i}", [spiral("s", P(px, py, 0)[0], P(px, py, 0)[1], .0035, .0065, 3, .0036, z, .008, BONED, fl), spiral("sb", P(px, py, 0)[0], P(px, py, 0)[1], .0035, .0065, 3, .0036, -z, .008, BONED, fl)]))
    x, y = P(603, 505, 0)[:2]
    return ("Mass: one tapered smooth curve (shank, bend, point) flattened to a plate. Added: barb, spur, eye boss, flax cord. Cut: eye hole, small spiral grooves on both faces. Not symmetric.",
            {"is": "pendant", "aka": ["hei matau", "fish hook necklace", "bone hook", "amulet"], "mount": "held", "scale": 3, "layers": {"Bone": {"material": "bone"}, "Rope": {"material": "rope"}}},
            [L("Bone", [grp("Hook", parts)], .35), neck_cord(x, y+.004, .385, .034)])

def comb_heru():
    z = .0125
    plate = [box("body", [0, .175, 0], [.170, .066, .03], BONE, round=.08), box("neck", [0, .235, 0], [.084, .09, .03], BONE),
             disc("shoulder_cut", .078, .246, .040, BONE, .2, mode="sub", mirror="x"),
             box("crest", [0, .277, 0], [.096, .052, .03], BONE), disc("lobe", .050, .278, .028, BONE, .03, mirror="x"),
             disc("crown", 0, .288, .034, BONE, .03), disc("curl_cut", .070, .244, .015, BONE, .2, mode="sub", mirror="x")]
    teeth = grp("Teeth", [box("tooth", [0, .078, 0], [.0125, .148, .022], BONE, round=.75, repeat=lin(nx=8, sx=.02214))])
    carve = []
    for side, nm in ((z+.0025, "f"), (-z-.0025, "b")):
        carve.append(cut(f"carve_{nm}", [spiral("sl", -.042, .172, .0055, .0085, 3, .0045, side, .008, BONED), spiral("sr", .034, .172, .0055, .0085, 3, .0045, side, .008, BONED, True),
                                        box("rule", [0, .149, side], [.14, .0045, .008], BONED), box("rule_top", [0, .202, side], [.075, .0045, .008], BONED),
                                        arc("horn_l", -.030, .268, .018, .0045, side, .008, BONED), arc("horn_r", .030, .268, .018, .0045, side, .008, BONED),
                                        arc("throat", 0, .232, .020, .0045, side, .008, BONED, False), box("stem", [0, .235, side], [.0045, .045, .008], BONED)]))
    body = grp("Comb", plate+[box("faces", [0, .2, 0], [.4, .4, .025], BONE, mode="intersect", round=.3), *carve, disc("hole", 0, .296, .0095, BONED, .2, mode="sub")])
    return ("Mass: one flat plate with a waisted neck and a curled crest, eight long teeth. Cut: hole, curl notches, spiral and line carving on both faces. Symmetric but for the spirals' turn.",
            {"is": "comb", "aka": ["heru", "hair comb", "bone comb", "hair ornament"], "mount": "held", "scale": 2, "layers": {"Bone": {"material": "bone"}}},
            [L("Bone", [teeth, body], .4)])

def pendant_toki():
    a = math.degrees(math.atan2(.028, .27))
    stone = grp("Toki", [box("slab", [0, .135, 0], [.17, .27, .036], GS, round=.28),
                         box("taper", [.052+.06, .135, 0], [.12, .5, .2], GS, mode="sub", rotate=[0, 0, a], mirror="x"),
                         disc("edge_curve", 0, .22, .221, GS, .2, mode="intersect"),
                         box("bevel", [0, -.004, .030], [.3, .10, .03], GS, mode="sub", rotate=[17, 0, 0], mirror="z"),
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
    blade = grp("Blade", [grp("Toki", [box("stone", [.155, .040, 0], [.25, .056, .092], STONE, round=.18),
                                       box("flare", [.245, .040, 0], [.09, .046, .125], STONE, round=.2),
                                       box("bevel_top", [.30, .095, 0], [.16, .07, .3], STONED, mode="sub", rotate=[0, 0, -24]),
                                       box("butt_facet", [.02, .08, 0], [.09, .05, .3], STONE, mode="sub", rotate=[0, 0, 22])])], at=[-.025, .555, 0], rotate=[0, 0, ang])
    def band(n, x, rot=0, h=.118, y=.014, w=.104, c=FLAX):
        return grp(n, [box("o", [0, 0, 0], [.019, h+.016, w+.016], c, round=.6), box("i", [0, 0, 0], [.2, h-.012, w-.012], c, round=.4, mode="sub")], at=[x, y, 0], rotate=[0, 0, rot])
    lash = grp("Lashing", [band("b0", .035), band("b1", .056), band("b2", .077), band("b3", .098), band("x1", .066, 34, .138, w=.112, c=FLAXD), band("x2", .066, -34, .138, w=.112, c=FLAXD)], at=[-.025, .555, 0], rotate=[0, 0, ang])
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
