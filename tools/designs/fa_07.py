"""Fantasy batch FA07: alchemy and writing hand props. python tools/designs/fa_07.py [type ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fantasy_kit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
CORK, CORK_D, ROPE_D = "#b58a58", "#8f6a40", "#8a6c40"


def spline(n, pts, c, **k): return {"name": n, "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}
def cord(n, pts, r, c):
    """Hanging cord as long capsules from point to point (splines cannot go this thin: they stop near radius .01)."""
    return grp(n, [{"name": f"run{i}", "brush": "cylinder", "from": a, "to": b, "radius": r, "round": 1, "color": c, "blend": 0} for i, (a, b) in enumerate(zip(pts, pts[1:]))])
def turned(n, prof, c, at=(0, 0, 0), **k):
    """Lathe with its profile given in absolute heights over `at`."""
    m = (prof[0][1]+prof[-1][1])/2
    return lathe(n, [at[0], at[1]+m, at[2]], [[r, round(h-m, 4)] for r, h in prof], c, **k)
def cork(y0, y1, r0, r1):
    return grp("cork", [turned("plug", [[r0*.93, y0], [r0, y0+.004], [r1, y1-.004], [r1*.93, y1]], CORK),
                        box("cut_top", [0, y1+.02-.002, 0], [.12, .04, .12], CORK, mode="sub", rotate=[0, 0, 5]),
                        cyl("bark", [0, y0+(y1-y0)*.62, 0], r1*.97, .0025, CORK_D, mode="seam", blend=.0025)])
def lip(y, r, c, h=.014):
    return turned("lip", [[r*.86, y-h/2], [r, y-h*.2], [r, y+h*.2], [r*.88, y+h/2]], c)


def flask_conical():
    A, AL, G = "#c9821c", "#e8a83a", "#bfd0cc"
    glass = [turned("upper", [[.0495, .092], [.038, .125], [.029, .150], [.026, .163], [.026, .236]], G),
             turned("liquid", [[.066, 0], [.078, .006], [.080, .014], [.077, .028], [.0636, .060], [.0505, .095]], A),
             turned("surface", [[.0512, .093], [.0505, .096]], AL),
             turned("foot_glint", [[.0795, .008], [.0815, .014], [.079, .022]], AL),
             lip(.232, .038, G), lip(.214, .030, G, .007)]
    return [L("Glass", glass, .15), L("Wood", [cork(.228, .272, .023, .030)], .85)]


def potion_round():
    A, AL, G = "#96131f", "#c8303a", "#cbb4ba"
    R, cy = .084, .086
    def arc(y): return math.sqrt(max(R*R-(y-cy)**2, 0))
    glass = [turned("upper", [[arc(.108)-.001, .106], [arc(.128)-.001, .128], [arc(.147)-.001, .147], [.033, .165], [.029, .180], [.029, .238]], G),
             turned("liquid", [[.047, .006]]+[[arc(y), y] for y in (.022, .040, .062, .086, .108)], A),
             turned("surface", [[arc(.106)+.0006, .105], [arc(.109)+.0004, .109]], AL),
             turned("foot", [[.052, 0], [.056, .004], [.055, .011], [.047, .016]], AL),
             lip(.236, .042, G, .016)]
    coil = [turned(f"turn{i}", [[.028, y-.0065], [.0385, y-.002], [.0385, y+.002], [.028, y+.0065]], ROPE if i != 1 else ROPE_D) for i, y in enumerate((.170, .181, .192))]
    tail = [ball("knot", [.035, .178, .025], [.022, .022, .022], ROPE_D),
            cord("tail_a", [[0.031, 0.178, 0.022], [0.064, 0.166, 0.04], [0.087, 0.13, 0.045], [0.095, 0.082, 0.043]], .0045, ROPE),
            cord("tail_b", [[0.031, 0.178, 0.022], [0.052, 0.156, 0.052], [0.064, 0.118, 0.066]], .0045, ROPE_D),
            ball("end_a", [.095, .082, .043], [.017, .020, .017], ROPE_D), ball("end_b", [.064, .118, .066], [.015, .018, .015], ROPE)]
    return [L("Glass", glass, .15), L("Cloth", coil+tail, .9), L("Wood", [cork(.232, .276, .025, .032)], .85)]


def bottle_square():
    A, AL, G = "#2f6b2c", "#4f9440", "#8fb58c"
    def body(n, y0, y1, w, c, **k): return box(n, [0, (y0+y1)/2, 0], [w, y1-y0, w], c, round=k.pop("round", .18), **k)
    glass = [body("shoulder", .115, .186, .120, G, round=.34),
             turned("neck", [[.033, .178], [.029, .192], [.029, .238]], G),
             body("liquid", 0, .137, .123, A, round=.14),
             body("surface", .134, .139, .1245, AL, round=.02),
             body("foot_ring", .012, .022, .127, AL, round=.14),
             lip(.200, .034, G, .008),
             lip(.236, .042, G, .016)]
    return [L("Glass", glass, .15), L("Wood", [cork(.232, .276, .025, .032)], .85)]


def mortar_pestle():
    bowl = [turned("foot", [[.074, 0], [.078, .008], [.076, .024], [.064, .034]], STONE_D),
            turned("belly", [[.062, .030], [.070, .044], [.092, .064], [.106, .095], [.110, .135], [.110, .148]], STONE),
            turned("rim", [[.110, .134], [.121, .142], [.123, .160], [.121, .178], [.114, .184]], STONE_L),
            turned("hollow", [[0, .062], [.050, .068], [.079, .090], [.093, .125], [.097, .160], [.098, .20]], STONE_D, mode="sub"),
            ball("chip", [-.105, .186, .06], [.034, .026, .034], STONE_D, mode="sub"),
            ball("foot_chip", [.052, 0, .062], [.026, .022, .026], STONE_D, mode="sub")]
    a = math.radians(47); base = (-.030, .068)
    prof = [[0, 0], [.024, .006], [.030, .026], [.026, .055], [.018, .090], [.0155, .160], [.018, .200], [.016, .212], [.025, .228], [.025, .245], [.015, .258], [0, .262]]
    m = .131
    pestle = lathe("pestle", [base[0]+math.sin(a)*m, base[1]+math.cos(a)*m, 0], [[r, round(h-m, 4)] for r, h in prof], STONE_L, rotate=[0, 0, -47])
    return [L("Stone", bowl+[pestle], .85)]


def pouch_herbs():
    D, C = LEATHER_D, "#83502f"
    folds = [spline(f"fold{i}", [[math.cos(t)*.030, .170, math.sin(t)*.030, .006], [math.cos(t)*r, y1+.04, math.sin(t)*r, .008], [math.cos(t+.1)*(r+.012), y1, math.sin(t+.1)*(r+.012), .002]], D, mode="sub", blend=.009)
             for i, (t, r, y1) in enumerate([(1.25, .060, .075), (2.0, .056, .095), (.35, .064, .08), (-.6, .06, .09), (2.9, .066, .07), (4.1, .058, .085), (5.0, .062, .075)])]
    body = grp("body", [turned("sack", [[.062, 0], [.084, .010], [.090, .040], [.082, .080], [.062, .120], [.040, .150], [.028, .170], [.030, .180]], C),
                        ball("slump", [.040, .034, .022], [.110, .068, .100], C, blend=.022),
                        ball("slump2", [-.046, .028, -.012], [.100, .056, .112], C, blend=.022),
                        ball("sag", [-.018, .040, .046], [.096, .076, .086], C, blend=.022),
                        *folds,
                        box("flat", [0, -.05, 0], [.4, .1, .4], D, mode="sub")])
    ruffle = [turned("frill", [[.027, .168], [.032, .190], [.050, .220], [.062, .240], [.060, .247]], C),
              turned("mouth", [[0, .196], [.022, .200], [.042, .224], [.053, .250], [.055, .27]], D, mode="sub", blend=.003),
              grp("pleats", [cyl("p", [0, .235, 0], .013, .10, D)], repeat=rad(9, .064), mode="sub", blend=.008)]
    coil = [turned(f"turn{i}", [[.026, y-.006], [.0375, y-.002], [.0375, y+.002], [.026, y+.006]], ROPE if i else ROPE_D) for i, y in enumerate((.171, .182))]
    coil += [ball("knot", [.025, .177, .034], [.022, .020, .022], ROPE_D),
             cord("tail_a", [[0.022, 0.177, 0.03], [0.046, 0.16, 0.052], [0.06, 0.122, 0.072], [0.062, 0.082, 0.084]], .0045, ROPE),
             cord("tail_b", [[0.022, 0.177, 0.03], [0.052, 0.165, 0.03], [0.072, 0.132, 0.04], [0.086, 0.1, 0.044]], .0045, ROPE),
             ball("end_a", [.062, .080, .084], [.015, .020, .015], ROPE_D), ball("end_b", [.086, .098, .044], [.015, .020, .015], ROPE_D)]
    leaves = [lathe(f"leaf{i}", [round(.04*math.sin(math.radians(-rz)), 4), round(.19+.04*math.cos(math.radians(rz)), 4), round(.04*math.sin(math.radians(rx)), 4)],
                    [[0, -.042], [.009, -.022], [.0125, .0], [.008, .022], [0, .044]], LEAF if i % 2 else "#7b9646", rotate=[rx, 0, rz])
              for i, (rx, rz) in enumerate([(4, -26), (22, 18), (-24, -16), (-6, 30), (26, -6), (0, 2)])]
    return [L("Leather", [body, grp("top", ruffle)], .75), L("Cloth", coil, .9), L("Accent", leaves, .8)]


def retort_stand():
    A, AL, G = "#a9925a", "#cdb87c", "#b7c9c8"
    R, cy, ry = .088, .132, .076
    def arc(y): return math.sqrt(max(R*R-(y-cy)**2, 0))
    glass = [turned("upper", [[arc(.124)-.001, .122], [arc(.150)-.001, .150], [arc(.178)-.001, .178], [arc(.198)-.001, .198], [.043, .222], [.029, .248], [.024, .272]], G),
             turned("liquid", [[0, cy-R]]+[[arc(y), y] for y in (.050, .064, .085, .105, .124)], A),
             turned("surface", [[arc(.122)+.0008, .121], [arc(.126)+.0006, .126]], AL),
             spline("neck", [[0, .258, 0, .025], [.004, .296, 0, .021], [.030, .326, 0, .019], [.066, .325, 0, .016], [.120, .300, 0, .012], [.230, .252, 0, .0085]], G),
             {"name": "spout_lip", "brush": "cylinder", "from": [.222, .2555, 0], "to": [.238, .2485, 0], "radius": .0115, "color": G, "round": .3, "blend": 0}]
    metal = [grp("ring", [cyl("o", [0, ry, 0], .089, .014, IRON, round=.3), cyl("i", [0, ry, 0], .072, .05, IRON, mode="sub")])]
    for i in range(3):
        t = math.radians(90+120*i); u = lambda r, y, w: [round(math.cos(t)*r, 4), y, round(math.sin(t)*r, 4), w]
        metal += [spline(f"leg{i}", [u(.082, ry, .0085), u(.086, .045, .008), u(.097, .016, .0075), u(.118, .007, .007)], IRON),
                  ball(f"foot{i}", u(.118, .0075, 0)[:3], [.020, .015, .020], IRON_L),
                  ball(f"rivet{i}", u(.090, ry, 0)[:3], [.013, .013, .013], IRON_L)]
    return [L("Glass", glass, .12), L("Metal", metal, .5, 1)]


def hourglass():
    G, SAND, SAND_L, B, BD = "#bccbcb", "#cfae6c", "#e3c788", BRASS, "#8a6a32"
    def plate(n, y0, c):
        return grp(n, [turned("slab", [[.076, y0], [.084, y0+.005], [.084, y0+.023], [.076, y0+.028]], c),
                       cyl("groove", [0, y0+.014, 0], .0815, .004, BD, mode="seam", blend=.003)])
    glass = [turned("low_top", [[.0435, .085], [.036, .103], [.018, .128], [.007, .150], [.007, .158]], G),
             turned("sand_low", [[.028, .032], [.044, .046], [.047, .064], [.044, .086]], SAND),
             turned("heap", [[.0438, .083], [.030, .092], [.012, .106], [0, .110]], SAND_L),
             turned("sand_up", [[.007, .152], [.011, .165], [.026, .184], [.0375, .200]], SAND),
             turned("sand_top", [[.0385, .198], [.0378, .202]], SAND_L),
             turned("up", [[.037, .199], [.044, .212], [.047, .232], [.043, .254], [.028, .268]], G),
             lip(.035, .033, G, .010), lip(.265, .033, G, .010)]
    metal = [plate("base", .006, B), plate("cap", .266, B),
             grp("feet", [ball("foot", [.052, .008, .052], [.022, .016, .022], BD)], mirror="xz"),
             grp("knobs", [ball("knob", [.052, .295, 0], [.017, .012, .017], BD)], mirror="x")]
    prof = [[.010, .033], [.010, .042], [.0055, .050], [.0085, .095], [.005, .132], [.011, .143], [.006, .150], [.011, .157], [.005, .168], [.0085, .205], [.0055, .250], [.010, .258], [.010, .267]]
    metal.append(grp("posts", [turned("post", prof, B, at=(.047, 0, .047))], mirror="xz"))
    return [L("Glass", glass, .15), L("Metal", metal, .4, 1)]


def magnifier_stand():
    B, BD, BL = BRASS, "#83642f", "#c29c52"
    jy, lx, ly, r = .162, .047, .236, .072
    d = (lx/math.hypot(lx, ly-jy), (ly-jy)/math.hypot(lx, ly-jy))          # handle and ring share one axis through the joint
    at = lambda s: [round(s*d[0], 4), round(jy+s*d[1], 4), 0]
    foot = [turned("base", [[.068, 0], [.072, .006], [.070, .016], [.056, .020]], B),
            turned("step", [[.054, .018], [.050, .028], [.036, .034], [.022, .038]], BL),
            turned("stem", [[.022, .034], [.012, .050], [.0085, .075], [.0085, .115], [.014, .124], [.008, .132], [.008, .146], [.013, .154], [.006, .164]], B),
            cyl("base_groove", [0, .011, 0], .069, .004, BD, mode="seam", blend=.003),
            cyl("knuckle", [0, jy, 0], .015, .030, BL, axis="z", round=.25),
            grp("pin", [cyl("head", [0, jy, .017], .007, .008, BD, axis="z", round=.3)], mirror="z")]
    s = math.hypot(lx, ly-jy)
    ring_ = [grp("bezel", [cyl("o", [lx, ly, 0], r, .020, B, axis="z", round=.35), cyl("i", [lx, ly, 0], r-.012, .06, BD, axis="z", mode="sub"),
                           grp("bead", [cyl("bo", [lx, ly, .009], r-.003, .006, BL, axis="z", round=.6), cyl("bi", [lx, ly, .009], r-.011, .05, BL, axis="z", mode="sub")])]),
             {"name": "neck", "brush": "cylinder", "from": at(0), "to": at(s-r+.006), "radius": .0075, "color": B, "round": 0, "blend": 0},
             {"name": "collar", "brush": "cylinder", "from": at(s-r-.008), "to": at(s-r+.002), "radius": .013, "color": BL, "round": .3, "blend": 0},
             {"name": "ferrule", "brush": "cylinder", "from": at(-.028), "to": at(-.008), "radius": .0135, "color": BL, "round": .2, "blend": 0}]
    ang = math.degrees(math.atan2(d[0], d[1])); m = -.075
    grip = lathe("grip", at(m), [[.0095, -.05], [.0125, -.032], [.0135, 0], [.0105, .03], [.0095, .05]], OAK_L, rotate=[0, 0, round(-ang, 2)])
    end = [{"name": "cap", "brush": "cylinder", "from": at(-.136), "to": at(-.123), "radius": .0125, "color": BL, "round": .4, "blend": 0},
           ball("pommel", at(-.14), [.017, .017, .017], B)]
    lens = [ball("lens", [lx, ly, 0], [2*(r-.010), 2*(r-.010), .015], "#8faab2"),
            ball("glint", [lx-.020, ly+.024, .0044], [.030, .016, .006], "#cfe0e2", rotate=[0, 0, 40])]
    return [L("Metal", foot+ring_+end, .4, 1), L("Wood", [grip], .7), L("Glass", lens, .08)]


TYPES = {f.__name__: ("writing" if f in (hourglass, magnifier_stand) else "alchemy", f) for f in
         (flask_conical, potion_round, bottle_square, mortar_pestle, pouch_herbs, retort_stand, hourglass, magnifier_stand)}
ABOUT = {
    "flask_conical": "Mass: a lathe cone (amber liquid, paler glass above), foot glint, two neck beads, thick lip; tapered cork with a slanted cut top and a bark seam. Round symmetry.",
    "potion_round": "Mass: lathe ball flask (red liquid, paler glass above) on a foot ring, thick lip, tapered cork; cord as three coils with a knot and two hanging tails.",
    "bottle_square": "Mass: rounded square block of green liquid, domed square shoulder clipped by a lathe, turned neck, two lips, tapered cork.",
    "mortar_pestle": "Mass: turned foot, belly and thick rim; cut: the lathe hollow, two chips; added: a turned pestle leaning on the rim.",
    "pouch_herbs": "Mass: one blended slumped leather sack with long cut folds; scalloped frill (radial cuts) with an open mouth; drawstring coils, knot, tails; five leaves.",
    "retort_stand": "Mass: lathe bulb (liquid below) with a tapered bent spout; iron ring on three splayed legs with rivets and feet carrying the bulb.",
    "hourglass": "Mass: two lathe bulbs with sand in the lower parts, two grooved brass plates, four turned posts (one mirrored xz), feet and knobs.",
    "magnifier_stand": "Mass: turned brass foot and stem, pinned knuckle; bezel ring with bead and lens; turned oak handle with ferrule and pommel on the lens axis."}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        cat, f = TYPES[t]; c = ROOT/"fantasy/props"/cat/t/"candidates"
        n = next(i for i in range(1, 99) if not (c/f"c{i:02}.json").exists()) if not (ROOT/"_scratch/fa07"/t).exists() else int((ROOT/"_scratch/fa07"/t).read_text())
        (ROOT/"_scratch/fa07"/t).write_text(str(n))
        (c/f"c{n:02}.json").write_text(json.dumps({"about": ABOUT[t], "layers": f()}, indent=1))
        print(t, f"c{n:02}")
