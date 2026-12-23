"""Korean pack, batch kr01: onggi, celadon and giwa tiles.  python tools/designs/kr01.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *

ONG, ONG_L, ONG_D = "#6e4232", "#80503c", "#331f16"
CEL, CEL_D, FOOT = "#9ec4aa", "#769e87", "#a8714a"
TILE, TILE_L, TILE_D, FIELD = "#686d72", "#848a8f", "#45494d", "#4e5256"
PLA = "#ddd3bc"

def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def band(n, y, r, h, c, t=.02, **k): return ring(n, y-h/2, y+h/2, r, r-t, c, **k)
def tags(is_, mount, layers, **k): return {"schema": 1, "is": is_, "mount": mount, "layers": layers, **k}

def lugs(x, y, c):
    return grp("Lugs", [grp("lug", [cyl("o", [0, 0, 0], .074, .09, c, axis="z", round=.6), cyl("i", [.010, 0, 0], .030, .3, ONG_D, axis="z", mode="sub")], at=[x, y, 0])], mirror="x")

def onggi_lidded():
    body = [lathe("belly", [0, 0, 0], [[.195, 0], [.215, .02], [.272, .12], [.315, .26], [.33, .40], [.318, .50], [.285, .57], [.245, .615], [.232, .665]], ONG),
            band("raised_band", .428, .338, .026, ONG_L, t=.04, round=.6), band("line_a", .505, .34, .008, ONG_D, t=.026, mode="sub"), band("line_b", .535, .325, .008, ONG_D, t=.024, mode="sub"), lugs(.345, .475, ONG),
            band("foot_edge", .022, .226, .03, ONG_D, t=.03, round=.3)]
    lid = [lathe("lid", [0, 0, 0], [[.285, .635], [.296, .65], [.297, .70], [.283, .718], [.262, .722], [.255, .752], [.225, .772], [.12, .784], [0, .788]], ONG),
           band("lid_rim", .665, .308, .036, ONG_L, t=.03, round=.4)]
    return ("Mass: one turned belly (lathe) and a separate turned loose lid. Cut: lug eyes, groove under the lid crown. Added: one raised band, a finer line above it, lid rim roll. Lugs mirrored in x.",
            tags("jar", "ground", {"Stoneware": {"material": "stoneware", "finish": ["glazed"], "hollow": True}, "Stoneware_lid": {"material": "stoneware", "finish": ["glazed"]}},
                 aka=["onggi", "storage jar", "crock", "kimchi pot"], setting=["home", "kitchen"], parts={"lid": {"layers": ["Stoneware_lid"], "joint": "loose"}}),
            [L("Stoneware", body, .3), L("Stoneware_lid", lid, .3)])

def onggi_open():
    s = [lathe("belly", [0, 0, 0], [[.16, 0], [.18, .018], [.232, .095], [.265, .19], [.27, .27], [.253, .34], [.215, .39], [.19, .41], [.182, .45], [.192, .495]], ONG),
         band("shoulder_band", .318, .275, .022, ONG_L, t=.04, round=.6), band("line_low", .27, .276, .008, ONG_D, t=.014, mode="sub"),
         band("collar", .412, .21, .03, ONG_L, t=.04, round=.6), band("rim", .50, .214, .052, ONG_L, t=.06, round=.75),
         lugs(.285, .305, ONG),
         lathe("cavity", [0, 0, 0], [[0, .042], [.13, .048], [.21, .115], [.238, .22], [.228, .31], [.188, .375], [.157, .41], [.155, .48], [.166, .58]], ONG_D, mode="sub")]
    return ("Mass: one squat turned belly with a short neck. Cut: the whole inside (lathe cavity) so it is open and hollow, lug eyes. Added: rolled rim, neck collar, shoulder band. Lugs mirrored in x.",
            tags("jar", "ground", {"Stoneware": {"material": "stoneware", "finish": ["glazed"]}}, aka=["onggi", "crock", "open pot", "storage jar"], setting=["home", "kitchen"]),
            [L("Stoneware", s, .3)])

def vase_maebyeong():
    s = [lathe("body", [0, 0, 0], [[.086, 0], [.088, .012], [.079, .045], [.081, .08], [.098, .13], [.124, .19], [.143, .25], [.146, .29], [.132, .328], [.098, .354], [.058, .368], [.045, .378], [.044, .395]], CEL),
         band("foot_clay", .008, .0895, .016, FOOT, t=.02),
         band("lip", .397, .064, .024, CEL, t=.03, round=.7), band("neck_ring", .372, .056, .008, CEL_D, t=.02),
         grp("petals", [almond_ring("petal", [0, 0, 0], .0145, .048, .0048, .022, CEL_D)], at=[0, .066, 0], repeat=rad(14, .0845), mode="sub"),
         cyl("mouth", [0, .39, 0], .034, .09, CEL_D, mode="sub")]
    return ("Mass: one turned body, high full shoulder, narrow waist, flaring foot. Cut: mouth, incised pointed lotus petals round the foot (radial repeat). Added: rolled lip, unglazed clay foot ring.",
            tags("vase", "surface", {"Stoneware": {"material": "stoneware", "finish": ["glazed"], "hollow": True}}, aka=["maebyeong", "celadon vase", "plum vase", "urn"], setting=["home", "palace"]),
            [L("Stoneware", s, .12)])

def ewer_celadon():
    s = [lathe("body", [0, 0, 0], [[.056, 0], [.058, .012], [.053, .018], [.082, .037], [.099, .07], [.098, .098], [.083, .132], [.058, .160], [.039, .186], [.031, .22], [.031, .28], [.036, .298]], CEL),
         band("lip", .299, .044, .014, CEL, t=.02, round=.7), band("neck_ring", .192, .041, .008, CEL_D, t=.012, round=.5),
         spl("spout", [[-.072, .085, 0, .024], [-.108, .108, 0, .018], [-.108, .160, 0, .0135], [-.114, .205, 0, .0115], [-.138, .236, 0, .011]], CEL, blend=.008),
         grp("handle", [spl("strap", [[.018, .248, 0, .012], [.058, .272, 0, .012], [.095, .250, 0, .012], [.103, .198, 0, .012], [.098, .154, 0, .0125], [.075, .112, 0, .016]], CEL),
                        box("flat", [.07, .2, 0], [.16, .22, .022], CEL, mode="intersect", round=.3)]),
         ball("thumb_stud", [.085, .269, 0], [.016, .016, .018], CEL_D),
         cyl("mouth", [0, .29, 0], .022, .08, CEL_D, mode="sub"),
         cyl("spout_mouth", [-.142, .2395, 0], .0055, .03, CEL_D, mode="sub", rotate=[0, 0, 55])]
    return ("Mass: one turned pear body with a tall neck. Cut: mouth, spout opening, turned foot step. Added: S-curved spout, flattened strap handle with a thumb stud, lip and neck rings.",
            tags("ewer", "surface", {"Stoneware": {"material": "stoneware", "finish": ["glazed"], "hollow": True}}, aka=["pitcher", "teapot", "wine pot", "celadon jug"], setting=["home", "palace"],
                 sockets={"spout": {"for": "water", "at": [-.14, .238, 0], "dir": [-.8, .6, 0], "size": .012}}),
            [L("Stoneware", s, .12)])

def tile_giwa_flat():
    Lz = .44
    trough = grp("trough", [cyl("o", [0, .22, 0], .22, Lz, TILE, axis="z"), cyl("i", [0, .22, 0], .188, 1, FIELD, axis="z", mode="sub"),
                            box("clip", [0, .06, 0], [.28, .14, 1], TILE, mode="intersect")])
    roll = grp("edge_rolls", [grp("roll", [cyl("o", [0, 0, 0], .052, Lz, TILE, axis="z", round=.02), box("clip", [0, .035, 0], [.2, .09, 1], TILE, mode="intersect", round=.08)], at=[.172, .06, 0])], mirror="x")
    s = [trough, roll,
         box("lap_joint", [0, .08, .07], [.5, .2, .006], TILE_D, mode="seam", blend=.007),
         grp("lap_step", [cyl("o", [0, 0, 0], .058, .14, TILE_L, axis="z", round=.06), cyl("i", [0, 0, 0], .040, 1, TILE_D, axis="z", mode="sub"),
                          box("clip", [0, .04, 0], [.2, .08, 1], TILE, mode="intersect")], at=[.172, .06, .147], mirror=None),
         grp("lap_step_l", [cyl("o", [0, 0, 0], .058, .14, TILE_L, axis="z", round=.06), cyl("i", [0, 0, 0], .040, 1, TILE_D, axis="z", mode="sub"),
                            box("clip", [0, .04, 0], [.2, .08, 1], TILE, mode="intersect")], at=[-.172, .06, .147])]
    for x in s[3:]: x.pop("mirror", None)
    return ("Mass: a thick curved pan (ring of two cylinders, clipped) with a half-round roll along each side. Cut: pan bore, lap joint seam across. Added: thickened lap band on the rolls. Mirrored in x.",
            tags("roof_tile", "roof", {"Tile": {"material": "roof_tile"}}, aka=["amkiwa", "giwa", "pan tile", "concave tile"], setting=["home", "palace"]),
            [L("Tile", s, .75)])

def tile_giwa_round():
    CY, ZF = .09, .19
    body = grp("barrel", [cyl("tube", [0, CY, -.02], .086, .39, TILE, axis="z", round=.015),
                          cyl("tongue", [0, CY, -.238], .068, .07, TILE, axis="z", round=.05),
                          cyl("bore", [0, CY, -.06], .058, .50, TILE_D, axis="z", mode="sub"),
                          box("under", [0, CY-.04+.3, 0], [.6, .6, .9], TILE, mode="intersect"),
                          box("lap", [0, CY, -.09], [.3, .3, .006], TILE_D, mode="seam", blend=.007)])
    Y = .13
    disc = grp("end_disc", [cyl("plate", [0, 0, 0], .13, .055, FIELD, axis="z", round=.12),
                            grp("scallop", [cyl("n", [0, 0, 0], .018, .2, TILE_L, axis="z")], repeat=rad(10, .143, "z"), mode="sub"),
                            grp("rim", [cyl("o", [0, 0, .030], .122, .026, TILE_L, axis="z", round=.15), cyl("i", [0, 0, .030], .101, .2, TILE_L, axis="z", mode="sub")]),
                            grp("petals", [almond("p", [0, 0, 0], .023, .036, .030, TILE_L), almond("c", [0, .006, .016], .003, .022, .012, FIELD, mode="sub")], at=[0, 0, .028], repeat=rad(8, .065, "z")),
                            grp("leaf_turn", [grp("leaves", [almond("l", [0, 0, 0], .010, .021, .026, TILE_L)], repeat=rad(8, .085, "z"))], at=[0, 0, .028], rotate=[0, 0, 22.5]),
                            cyl("seed_ring", [0, 0, .032], .036, .028, TILE_L, axis="z", round=.2), cyl("seed_field", [0, 0, .052], .027, .022, FIELD, axis="z", mode="sub"),
                            ball("boss", [0, 0, .036], [.022, .022, .03], TILE_L), grp("seeds", [ball("seed", [0, 0, 0], [.012, .012, .016], TILE_L)], at=[0, 0, .044], repeat=rad(6, .018, "z"))], at=[0, Y, ZF])
    return ("Mass: a half-round barrel tile with a narrower tongue at the upper end, and a thick end disc. Cut: underside and bore, scalloped disc edge, petal centres, seed ring. Lotus: two radial repeats, petals and leaf tips, raised inside a raised rim.",
            tags("roof_tile", "roof", {"Tile": {"material": "roof_tile"}}, aka=["sugiwa", "wadang", "giwa", "end tile"], setting=["home", "palace", "shrine"]),
            [L("Tile", [body, disc], .75)])

def roof_eave_giwa():
    A, D = 26, .48
    YR = .229+.15                                   # the drip tiles' points stand on y = 0
    Ln = D/math.cos(math.radians(A)); RX = lin(4, 1, 1, .3, 0, 0)
    sl = [box("deck", [0, -.045, Ln/2-.01], [1.34, .055, Ln-.02], TILE_D)]
    pan = grp("pan", [box("slab", [0, 0, 0], [.25, .048, .17], TILE, round=.08), cyl("dish", [0, .19, 0], .19, .5, FIELD, axis="z", mode="sub")], rotate=[-4.5, 0, 0])
    sl.append(grp("pans", [grp("row", [pan], repeat=lin(1, 1, 4, 0, 0, .132))], at=[0, -.004, Ln-.215], repeat=lin(5, 1, 1, .3, 0, 0)))
    sl.append(grp("rolls", [cyl("roll", [0, .03, Ln/2+.015], .068, Ln+.03, TILE, axis="z"),
                            box("joint", [0, .04, Ln/2], [.18, .18, .009], TILE_D, mode="seam", blend=.012, repeat=lin(1, 1, 3, 0, 0, .15))], repeat=RX))
    sl.append(grp("verge_rolls", [cyl("roll", [.735, .022, Ln/2+.005], .062, Ln+.01, TILE, axis="z"),
                                  box("joint", [.735, .03, Ln/2], [.16, .16, .009], TILE_D, mode="seam", blend=.012, repeat=lin(1, 1, 3, 0, 0, .15))], mirror="x"))
    disc = [cyl("disc", [0, 0, 0], .09, .06, TILE, axis="z", round=.12),
            grp("sunk", [cyl("o", [0, 0, .034], .070, .03, FIELD, axis="z"), cyl("i", [0, 0, .034], .03, .1, FIELD, axis="z", mode="sub")], mode="sub"),
            grp("petals", [ball("p", [0, 0, 0], [.028, .042, .03], TILE_L)], at=[0, 0, .019], repeat=rad(7, .046, "z")),
            ball("boss", [0, 0, .028], [.04, .04, .028], TILE_L)]
    sl.append(grp("eave_discs", [grp("end", disc, rotate=[-18, 0, 0])], at=[0, .032, Ln+.03], repeat=RX))
    sl.append(grp("verge_discs", [grp("end", [grp("d", disc, rotate=[-18, 0, 0])], at=[.735, .025, Ln+.022])], mirror="x"))
    R, cx, cy = .2055, .0782, .04
    face = grp("shield", [box("plate", [0, -.05, 0], [.232, .21, .042], TILE_L),
                          grp("tip_a", [cyl("a", [-cx, cy, 0], R, .2, TILE_L, axis="z")], mode="intersect"),
                          grp("tip_b", [cyl("b", [cx, cy, 0], R, .2, TILE_L, axis="z")], mode="intersect"),
                          grp("sunk", [box("f", [0, -.05, .024], [.2, .2, .024], FIELD), cyl("a", [-cx, cy, .024], R-.022, .1, FIELD, axis="z", mode="intersect"), cyl("b", [cx, cy, .024], R-.022, .1, FIELD, axis="z", mode="intersect")], mode="sub"),
                          cyl("dish", [0, .19, 0], .19, .2, TILE, axis="z", mode="sub"),
                          cyl("flower", [0, -.062, .012], .03, .026, TILE_L, axis="z", round=.35), cyl("eye", [0, -.062, .028], .011, .02, FIELD, axis="z", mode="sub"),
                          grp("dots", [ball("d", [.058, -.04, .014], [.03, .03, .028], TILE_L)], mirror="x"), ball("drop", [0, -.11, .014], [.026, .03, .026], TILE_L)], rotate=[-20, 0, 0])
    sl.append(grp("drips", [face], at=[0, .002, Ln+.004], repeat=lin(5, 1, 1, .3, 0, 0)))
    slope = grp("Slopes", [grp("slope", sl, at=[0, YR, 0], rotate=[A, 0, 0])], mirror="z")
    # ridge: courses swept up to both ends (ring segments of one big circle)
    y0, half = YR+.085, .70; K = 3.3; yc = y0+K
    at_x = lambda x: yc-math.sqrt(K*K-x*x)
    seg = lambda n, lo, hi, d, c, w=half, **k: grp(n, [cyl("o", [0, yc, 0], K-lo, d, c, axis="z", round=.004), cyl("i", [0, yc, 0], K-hi, d+.2, c, axis="z", mode="sub"),
                                               box("clip", [0, y0+.1, 0], [2*w, .4, d+.2], c, mode="intersect")], **k)
    arc = lambda dy, r: [[x, round(at_x(x)+dy, 4), 0, r] for x in (-.72, -.48, -.24, 0, .24, .48, .72)]
    collars = [grp(f"collar{i}", [cyl("c", [0, 0, 0], .086, .03, TILE_L, axis="x", round=.25)], at=[x, at_x(x)+.158, 0], rotate=[0, 0, math.degrees(math.asin(x/K))]) for i, x in enumerate([-.54, -.27, 0, .27, .54])]
    ridge = [seg("course_low", -.005, .045, .29, TILE), seg("course_top", .045, .09, .235, TILE_L),
             grp("course_joints", [box("j", [0, y0+.07, 0], [.012, .2, .4], TILE_D)], repeat=lin(5, 1, 1, .27, 0, 0), mode="seam", blend=.01),
             box("course_groove", [0, y0+.045, 0], [.008, .008, .008], TILE_D),
             spl("ridge_roll", arc(.158, .077), TILE), *collars,
             grp("ridge_ends", [grp("end", [grp("plaque", [cyl("arch", [0, .03, 0], .15, .085, TILE, axis="x", round=.1), box("leg", [0, -.06, 0], [.085, .18, .30], TILE, round=.05),
                                                           box("flat", [0, .36, 0], [.3, .96, .5], TILE, mode="intersect")]),
                                             grp("sunk", [cyl("o", [.05, .03, 0], .118, .03, FIELD, axis="x"), cyl("i", [.05, .03, 0], .06, .2, FIELD, axis="x", mode="sub")], mode="sub"),
                                             grp("petals", [ball("p", [0, 0, 0], [.032, .048, .032], TILE_L)], at=[.031, .03, 0], repeat=rad(8, .086, "x")),
                                             ball("boss", [.042, .03, 0], [.045, .075, .075], TILE_L)], at=[.73, at_x(.73)+.13, 0])], mirror="x"),
             grp("gable_tiles", [cyl("barrel", [.71, .315, 0], .072, .20, TILE, axis="x", round=.05), cyl("lip", [.805, .315, 0], .082, .035, TILE_L, axis="x", round=.25)], mirror="x")]
    ridge = [x for x in ridge if x["name"] != "course_groove"]
    plaster = [grp("core", [box("mass", [0, .22, 0], [1.44, .44, .38], PLA, round=.04),
                            grp("under_slope", [box("cut", [0, .5, 0], [2, 1, 2], PLA)], at=[0, YR-.062, 0], rotate=[A, 0, 0], mode="sub"),
                            grp("under_slope_b", [box("cut", [0, .5, 0], [2, 1, 2], PLA)], at=[0, YR-.062, 0], rotate=[-A, 0, 0], mode="sub")]),
               seg("ridge_bed", -.13, .012, .20, PLA),
               grp("end_mortar", [cyl("cap", [.805, .315, 0], .047, .055, PLA, axis="x", round=.3)], mirror="x")]
    return ("Mass: two short slopes (one built, mirrored in z) on a lime-mortar core, with a stacked ridge that sweeps up to both ends. Repeats: six round-tile rows, five dished pan rows of lapped tiles, lotus end discs and pointed drip tiles along the eaves, ridge joints and collars. Cut: pan dishes, sunk fields of the end tiles. Ridge ends mirrored in x.",
            tags("roof", "roof", {"Tile": {"material": "roof_tile"}, "Plaster": {"material": "plaster"}}, aka=["giwa roof", "tiled eave", "wall coping", "roof ridge"], setting=["home", "palace", "town"]),
            [L("Tile", [slope]+ridge, .75), L("Plaster", plaster, .9)])

# ---- round 2 of the four pots (c02): profiles from a natural cubic spline, so the shading has no bands or corners ----
def nspline(ctrl):
    """Natural cubic spline r(y) through [(y, r), ...]."""
    x = [a for a, _ in ctrl]; a = [b for _, b in ctrl]; n = len(x)-1; h = [x[i+1]-x[i] for i in range(n)]
    l, mu, z, c = [1]*(n+1), [0]*(n+1), [0]*(n+1), [0]*(n+1)
    for i in range(1, n):
        al = 3*(a[i+1]-a[i])/h[i]-3*(a[i]-a[i-1])/h[i-1]
        l[i] = 2*(x[i+1]-x[i-1])-h[i-1]*mu[i-1]; mu[i] = h[i]/l[i]; z[i] = (al-h[i-1]*z[i-1])/l[i]
    for j in range(n-1, -1, -1): c[j] = z[j]-mu[j]*c[j+1]
    def f(y):
        i = max(0, min(n-1, sum(y >= v for v in x)-1)); t = y-x[i]
        b = (a[i+1]-a[i])/h[i]-h[i]*(c[i+1]+2*c[i])/3
        return a[i]+b*t+c[i]*t*t+(c[i+1]-c[i])/(3*h[i])*t**3
    return f
def turned(n, f, y0, y1, c, off=0, k=21, **kw):
    ys = [y0+(y1-y0)*i/(k-1) for i in range(k)]
    return lathe(n, [0, 0, 0], [[round(f(y)+off, 5), round(y, 5)] for y in ys], c, **kw)
def groove(n, f, y, c, d=.0045, w=.008): return ring(n, y-w/2, y+w/2, f(y)+.012, f(y)-d, c, mode="sub")

DARK, DARK_L, DARK_D = "#412d22", "#573c2d", "#1c110b"
def small_lugs(f, lo, hi):
    pt = lambda y, out: [round(f(y)+out, 4), y, 0]
    m = (lo+hi)/2
    return grp("Lugs", [spl("lug", [pt(hi, -.006)+[.017], pt(hi-.006, .027)+[.012], pt(m, .039)+[.012], pt(lo+.006, .027)+[.012], pt(lo, -.006)+[.017]], DARK_L, blend=.012)], mirror="x", blend=.012)

def onggi_lidded_2():
    f = nspline([(0, .188), (.07, .232), (.18, .285), (.31, .325), (.43, .338), (.52, .318), (.59, .272), (.665, .230)])
    body = [turned("belly", f, 0, .665, DARK), small_lugs(f, .472, .548),
            ring("raised_band", .418, .442, f(.43)+.009, f(.43)-.03, DARK_L, round=.8), groove("line_a", f, .375, DARK_D), groove("line_b", f, .352, DARK_D)]
    lid = [lathe("skirt", [0, 0, 0], [[.296, .655], [.262, .695], [.228, .735]], DARK),
           cyl("lip", [0, .652, 0], .304, .036, DARK_L, round=.55), cyl("cap", [0, .742, 0], .232, .028, DARK, round=.3)]
    _, tg, _ = onggi_lidded()
    return ("Mass: one turned belly (spline profile), fullest in the upper third, and a loose lid: flat-topped cap on a sloping skirt with a rolled lip. Cut: two fine grooves. Added: one raised band, two small lug loops blended into the shoulder, mirrored in x.",
            tg, [L("Stoneware", body, .25), L("Stoneware_lid", lid, .25)])

def onggi_open_2():
    f = nspline([(0, .162), (.06, .212), (.14, .255), (.23, .275), (.30, .274), (.36, .250), (.41, .205), (.44, .187), (.47, .183), (.505, .193)])
    inner = nspline([(.042, .10), (.07, .178), (.14, .225), (.23, .246), (.30, .245), (.36, .220), (.41, .177), (.45, .156), (.50, .160), (.58, .166)])
    s = [turned("belly", f, 0, .505, DARK), small_lugs(f, .305, .38),
         ring("raised_band", .265, .289, f(.277)+.009, f(.277)-.03, DARK_L, round=.8), groove("line_a", f, .222, DARK_D), groove("line_b", f, .2, DARK_D),
         ring("rim", .482, .532, .214, .158, DARK_L, round=.75),
         turned("cavity", inner, .042, .58, DARK_D, mode="sub")]
    _, tg, _ = onggi_open()
    return ("Mass: one squat turned belly (spline profile) flowing into a short neck. Cut: the whole inside, two fine grooves. Added: rolled rim, one raised band, two small lug loops blended into the shoulder, mirrored in x.",
            tg, [L("Stoneware", s, .25)])

def vase_maebyeong_2():
    f = nspline([(0, .0905), (.02, .084), (.05, .079), (.09, .084), (.14, .103), (.20, .129), (.25, .143), (.29, .143), (.325, .131), (.352, .108), (.372, .075), (.385, .050), (.398, .044)])
    R = .08
    flute = spl("flute", [[0, y, round(f(y)+o-R, 4), r] for y, o, r in ((.022, .0075, .0125), (.045, .008, .0125), (.07, .0085, .012), (.095, .0095, .011), (.118, .0125, .01))], CEL_D)
    s = [turned("body", f, 0, .398, CEL, k=22),
         grp("flutes", [flute], repeat=rad(16, R), mode="sub", blend=.004),
         band("foot_clay", .007, f(.007)+.0012, .014, FOOT, t=.02),
         band("lip", .398, .064, .024, CEL, t=.03, round=.8), band("neck_ring", .378, .058, .007, CEL_D, t=.014, round=.5),
         cyl("mouth", [0, .39, 0], .034, .09, CEL_D, mode="sub")]
    _, tg, _ = vase_maebyeong()
    return ("Mass: one turned body (spline profile): round high shoulder running in one S-curve to the flared foot. Cut: mouth, sixteen soft flutes on the lowest quarter fading upward (one radial repeat). Added: rolled lip, unglazed clay foot.",
            tg, [L("Stoneware", s, .2)])

def ewer_celadon_2():
    f = nspline([(.012, .060), (.032, .084), (.058, .098), (.082, .099), (.108, .089), (.134, .068), (.160, .048), (.19, .035), (.23, .030), (.27, .031), (.298, .036)])
    a = math.radians(33); tip = [-.133, .200]
    spout = grp("spout", [spl("tube", [[-.068, .078, 0, .030], [-.104, .096, 0, .0205], [-.112, .133, 0, .0135], [-.117, .172, 0, .012], [tip[0], tip[1], 0, .0115]], CEL),
                          box("tip_cut", [tip[0]-.018*math.sin(a), tip[1]+.018*math.cos(a), 0], [.06, .032, .06], CEL, mode="sub", rotate=[0, 0, 33])], blend=.012)
    oval = lambda n, w, h, d, **k: S("cylinder", n, [0, 0, 0], [w, d, h], CEL, rotate=[90, 0, 0], **k)
    handle = grp("handle", [oval("outer", .138, .160, .03, round=.25), oval("inner", .116, .137, .1, mode="sub"),
                            box("outside", [.05, 0, 0], [.14, .2, .1], CEL, mode="intersect")], at=[.043, .190, 0], blend=.006)
    s = [turned("body", f, .012, .298, CEL, k=22), cyl("foot", [0, .009, 0], .060, .018, CEL, round=.25), spout, handle,
         band("lip", .299, .043, .013, CEL, t=.02, round=.8), ball("thumb_stud", [.076, .268, 0], [.015, .015, .022], CEL_D),
         cyl("mouth", [0, .29, 0], .022, .08, CEL_D, mode="sub"),
         cyl("spout_mouth", [tip[0], tip[1], 0], .0062, .045, CEL_D, mode="sub", rotate=[0, 0, 33])]
    _, tg, _ = ewer_celadon()
    tg["sockets"] = {"spout": {"for": "water", "at": [-.134, .202, 0], "dir": [-.55, .84, 0], "size": .012}}
    return ("Mass: one turned pear body whose belly and neck are one spline curve. Cut: mouth, spout tip cut off square and bored. Added: short S-curved spout thick at the root, flat strap handle (an oval ring, clipped), foot ring, lip, thumb stud.",
            tg, [L("Stoneware", s, .2)])

ROUND2 = {"onggi_lidded", "onggi_open", "vase_maebyeong", "ewer_celadon"}

DIRS = {"onggi_lidded": "props/containers", "onggi_open": "props/containers", "vase_maebyeong": "props/ceramics", "ewer_celadon": "props/ceramics",
        "tile_giwa_flat": "architecture/roofs", "tile_giwa_round": "architecture/roofs", "roof_eave_giwa": "architecture/roofs"}

if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        n = "c02" if i in ROUND2 else "c01"
        about, tg, layers = globals()[i+"_2" if i in ROUND2 else i]()
        p = ROOT/"korean"/DIRS[i]/i/"candidates"/f"{n}.json"; p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
