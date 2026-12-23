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
def along(a, b):
    """rotate [..] that turns local +Y from a toward b, plus midpoint and length."""
    d = [q-p for p, q in zip(a, b)]; l = math.hypot(*d); x, y, z = (v/l for v in d)
    return ([round(math.degrees(math.asin(z)), 2), 0, round(math.degrees(math.atan2(-x, y)), 2)], [round((p+q)/2, 4) for p, q in zip(a, b)], l)
def polar(t, r, y): return [round(math.sin(math.radians(t))*r, 4), round(y, 4), round(math.cos(math.radians(t))*r, 4)]
def spindle(n, a, b, r, c, **k):
    rot, m, l = along(a, b)
    return lathe(n, m, [[0, -l/2], [r*.75, -l/4], [r, 0], [r*.65, l/4], [0, l/2]], c, rotate=rot, **k)
def capsule(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "round": 1, "color": c, "blend": 0, **k}
def cord_end(n, pts, c, c2, r=.0045):
    """Cord through pts (blended capsules) with a frayed, flared cut end."""
    rot, _, _ = along(pts[-2], pts[-1]); u = [q-p for p, q in zip(pts[-2], pts[-1])]; l = math.hypot(*u)
    m = [round(q+v/l*.007, 4) for q, v in zip(pts[-1], u)]
    return grp(n, [capsule(f"run{i}", a, b, r, c, blend=.001) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
               + [lathe("fray", m, [[r*.9, -.009], [r*1.15, -.002], [r*1.9, .009]], c2, rotate=rot),
                  box("split", [m[0], m[1]-.008, m[2]], [.0022, .012, .03], c2, mode="sub", rotate=rot)])
def bow(t, r, y):
    """Bow knot on the front of a neck at azimuth t: two loops and the knot."""
    loop = lambda n, x, a: grp(n, [cyl("o", [0, 0, 0], .0115, .0075, ROPE, axis="z", round=.6), cyl("i", [0, 0, 0], .0055, .03, ROPE, axis="z", mode="sub")], at=[x, .001, 0], rotate=[0, 0, a])
    return grp("bow", [loop("loop_r", .0135, 18), loop("loop_l", -.0135, -24), ball("knot", [0, 0, .002], [.017, .015, .013], ROPE_D)], at=polar(t, r, y), rotate=[0, t, 0])
def filled(prof, c, liquid, band, level):
    """Glass and liquid on one outer surface: the same lathe three times, each clipped to its own height range."""
    part = lambda n, y0, y1, col: grp(n, [turned("wall", prof, col), box("clip", [0, (y0+y1)/2, 0], [.4, y1-y0, .4], col, mode="intersect")])
    return [part("liquid", -.01, level-.007, liquid), part("surface", level-.0071, level, band), part("glass", level-.0001, .4, c)]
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
    A, AL, G = "#c9821c", "#e8a83a", "#cfe4e0"
    glass = [*filled([[.066, 0], [.078, .006], [.080, .014], [.077, .028], [.0636, .060], [.0505, .095], [.038, .125], [.029, .150], [.026, .163], [.026, .236]], G, A, AL, .095),
             lip(.232, .038, G), lip(.214, .030, G, .007)]
    return [L("Glass", glass, .15), L("Wood", [cork(.228, .272, .023, .030)], .85)]


def potion_round():
    A, AL, G = "#96131f", "#c8303a", "#cbb4ba"
    R, cy = .084, .086
    def arc(y): return math.sqrt(max(R*R-(y-cy)**2, 0))
    glass = [*filled([[.047, .006]]+[[arc(y), y] for y in (.022, .040, .062, .086, .108, .128, .147)]+[[.033, .165], [.029, .180], [.029, .238]], G, A, AL, .108),
             turned("foot", [[.052, 0], [.056, .004], [.055, .011], [.047, .016]], A),
             lip(.236, .042, G, .016)]
    coil = [turned(f"turn{i}", [[.028, y-.0065], [.0385, y-.002], [.0385, y+.002], [.028, y+.0065]], ROPE if i != 1 else ROPE_D) for i, y in enumerate((.170, .181, .192))]
    on = lambda y: max(arc(y)+.0036, .040 if y > .168 else .034)
    end = lambda n, ts, ys, c: cord_end(n, [polar(t, on(y), y) for t, y in zip(ts, ys)], c, ROPE_D)
    tail = [bow(24, .040, .180), end("tail_a", [28, 36, 45, 52, 56, 55], [.178, .162, .146, .128, .108, .088], ROPE),
            end("tail_b", [18, 10, 5, 4, 8], [.178, .163, .149, .134, .120], ROPE)]
    return [L("Glass", glass, .15), L("Cloth", coil+tail, .9), L("Wood", [cork(.232, .276, .025, .032)], .85)]


def bottle_square():
    A, AL, G = "#2f6b2c", "#4f9440", "#8fb58c"
    glass = [*filled([[.056, 0], [.062, .006], [.062, .030], [.062, .110], [.062, .143], [.058, .164], [.046, .181], [.032, .192], [.0285, .202], [.0285, .238]], G, A, AL, .128),
             turned("foot_ring", [[.062, .006], [.0655, .010], [.0655, .018], [.062, .023]], A),
             grp("plate", [cyl("skin", [0, .075, 0], .0648, .10, "#6fa862"), ball("oval", [0, .075, .062], [.062, .078, .09], "#6fa862", mode="intersect")]),
             lip(.200, .034, G, .008), lip(.236, .042, G, .016)]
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
    D, C, CL = LEATHER_D, "#83502f", "#8c5835"
    P = [(0, .062), (.010, .084), (.040, .090), (.080, .082), (.120, .062), (.150, .040), (.170, .028), (.190, .032)]
    def surf(y): return next(r0+(r1-r0)*(y-y0)/(y1-y0) for (y0, r0), (y1, r1) in zip(P, P[1:]) if y <= y1)
    def fold(n, t0, t1, y0, y1, r, out, c, **k):       # a spindle lying `out` proud of (or sunk into) the sack at mid length
        ym = (y0+y1)/2; d = surf(ym)+out-r-(surf(y0)+surf(y1))/2
        return spindle(n, polar(t0, surf(y0)+d, y0), polar(t1, surf(y1)+d, y1), r, c, **k)
    ribs = [fold(f"rib{i}", t, t+w, .178, y1, r, .0045, CL, blend=.012) for i, (t, w, y1, r) in
            enumerate([(8, -9, .055, .013), (52, 7, .085, .010), (103, -4, .045, .014), (150, 10, .075, .011), (205, -8, .060, .012), (262, 6, .090, .010), (338, -12, .070, .012)])]
    valleys = [fold(f"valley{i}", t, t+w, .174, y1, .009, -.0045, "#6e3f27", mode="sub", blend=.009) for i, (t, w, y1) in
               enumerate([(30, 3, .075), (78, -6, .100), (128, 5, .065), (180, -3, .095), (235, 8, .080), (290, -5, .105)])]
    st = 312
    stitches = [capsule(f"stitch{i}", polar(st-6, surf(y)+.001, y-.002), polar(st+6, surf(y)+.001, y+.002), .0029, ROPE) for i, y in enumerate((.030, .047, .064, .081, .098, .115))]
    body = grp("body", [turned("sack", [[.062, 0], [.084, .010], [.090, .040], [.082, .080], [.062, .120], [.040, .150], [.028, .170], [.030, .180]], C),
                        ball("slump", [.046, .032, .022], [.116, .064, .104], C, blend=.024),
                        ball("slump2", [-.040, .022, -.026], [.092, .044, .100], C, blend=.022),
                        ball("sag", [-.010, .036, .058], [.100, .068, .082], C, blend=.026),
                        *ribs, *valleys,
                        box("seam", polar(st, .085, .075), [.002, .15, .075], D, mode="seam", blend=.003, rotate=[0, st, 0]),
                        box("flat", [0, -.05, 0], [.4, .1, .4], D, mode="sub")])
    def rim(i):
        a = math.radians(i*20)
        return polar(i*20, .0515+.004*math.sin(3*a+1), .240+.006*math.sin(4*a)+.002*math.sin(a))
    ruffle = [turned("frill", [[.027, .168], [.032, .190], [.047, .218], [.055, .240]], C),
              turned("mouth", [[0, .196], [.022, .200], [.040, .224], [.050, .250], [.052, .27]], D, mode="sub", blend=.003),
              grp("lip", [capsule(f"lip{i}", rim(i), rim(i+1), .0056, CL, blend=.004) for i in range(18)], blend=.004),
              *[spindle(f"gather{i}", polar(t, .029, .180), polar(t+4, .0505, .236), .0055, CL, blend=.005) for i, t in enumerate((15, 70, 118, 180, 232, 300))]]
    on = lambda y: max(surf(y)+.0055, .0395 if y > .165 else .034)
    end = lambda n, ts, ys: cord_end(n, [polar(t, on(y), y) for t, y in zip(ts, ys)], ROPE, ROPE_D)
    coil = [turned(f"turn{i}", [[.026, y-.006], [.0375, y-.002], [.0375, y+.002], [.026, y+.006]], ROPE if i else ROPE_D) for i, y in enumerate((.171, .182))]
    coil += [bow(30, .040, .177), end("tail_a", [34, 40, 46, 50, 50, 47], [.174, .156, .137, .117, .097, .078]),
             end("tail_b", [27, 18, 14, 15, 19], [.174, .157, .140, .123, .106])]
    stitched = grp("stitches", stitches)
    leaves = [lathe(f"leaf{i}", [round(.04*math.sin(math.radians(-rz)), 4), round(.19+.04*math.cos(math.radians(rz)), 4), round(.04*math.sin(math.radians(rx)), 4)],
                    [[0, -.042], [.009, -.022], [.0125, .0], [.008, .022], [0, .044]], LEAF if i % 2 else "#7b9646", rotate=[rx, 0, rz])
              for i, (rx, rz) in enumerate([(4, -26), (22, 18), (-24, -16), (-6, 30), (26, -6), (0, 2)])]
    return [L("Leather", [body, grp("top", ruffle)], .75), L("Cloth", coil+[stitched], .9), L("Accent", leaves, .8)]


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
