"""SH14: three redos (ogee arch, ribbed buttress, naust) and African kit pieces from reference sheets.
Usage: python tools/designs/sh14.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar04 import MUD, MUD_D, MUD_L, DARK, PALM, PALM_D, PALM_L, lumps
from ar05 import tags, M, trap
from he01 import spl
from sh06 import sp
from sh09 import shag
from he12 import poly

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = f; return f
    return deco
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def tube(n, pts, r, c, z=0, **k): return spl(n, [(x, y, z, r) for x, y in pts], c, **k)
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def tint(x, pal):
    if "color" in x: x["color"] = pal.get(x["color"], x["color"])
    for q in x.get("children", []): tint(q, pal)
    return x
MUDM, WOODM = M("mud"), M("log")
SAHEL = {"setting": ["home", "town"]}
HOME = {"setting": ["home"]}


# ================================================================ PART 1
@design("african/architecture/arches/arch_ogee")
def arch_ogee():
    ST, SD, SL = "#c9bba0", "#978669", "#ddd0b4"
    d, hw, H = .15, .68, 2.80
    z = d-.045
    jambs = grp("jambs", [bx("j", hw, 1.2, 0, 1.86, -d, d, ST, .06)], mirror="x")
    lintel = bx("lintel", -1.2, 1.2, 1.855, H, -d-.005, d+.005, ST, .03)
    def fields(n):
        return [bx("lf", -1.11, 1.11, 1.90, H-.075, d-.05, 1, SD), bx("jf", hw+.075, 1.12, .09, 1.79, d-.05, 1, SD, mirror="x")]
    body = [jambs, lintel, grp("front", fields("f"), mode="sub"), grp("back", [grp("turn", fields("b"), rotate=[0, 180, 0])], mode="sub"),
            grp("joint", [bx("j", -2, 2, 1.845, 1.868, -1, 1, SD)], mode="seam", blend=.022)]
    bead_i = [(.665, 1.87), (.665, 2.04), (.615, 2.20), (.49, 2.31), (.33, 2.37), (.19, 2.42), (.08, 2.50), (0, 2.615)]
    bead_o = [(.755, 1.87), (.755, 2.08), (.69, 2.26), (.55, 2.39), (.37, 2.455), (.25, 2.495), (.14, 2.565), (0, 2.715)]
    def curl(n, cx, cy, r, a0, hand, t=.022, lead=()):
        return spl(n, [(x, y, z, q) for x, y, q in sp(cx, cy, r, 1.3, a0, hand, t, lead=lead, t1=t*.9, core=.18, per=10)], SL)
    orn = []
    # the two beads of the blind ogee, on the flat of the lintel
    orn += [tube("bead_o", bead_o, .030, SL, z=d-.04), tube("bead_i", bead_i, .026, SL, z=d-.043)]
    # tympanum under the ogee
    for i, (x, y, r, a, h) in enumerate(((.50, 2.00, .088, 0, 1), (.31, 2.01, .088, 180, -1), (.105, 2.00, .09, 0, 1), (.47, 2.185, .08, 180, 1), (.285, 2.20, .088, 0, -1), (.092, 2.215, .086, 180, 1), (.085, 2.40, .07, 270, -1))):
        orn.append(curl(f"t{i}", x, y, r, a, h))
    for i, (x, y) in enumerate(((.405, 2.085), (.205, 2.10), (.585, 2.12), (.20, 2.31), (.37, 2.285), (.015, 2.105), (.01, 2.31), (.59, 1.93), (.20, 1.925))):
        orn.append(ball(f"tb{i}", [x, y, z], [.055, .055, .05], SL))
    # spandrels
    for i, (x, y, r, a, h) in enumerate(((.955, 2.02, .11, 270, 1), (.955, 2.265, .11, 90, -1), (.93, 2.54, .135, 180, 1), (.66, 2.575, .11, 0, -1), (.44, 2.61, .085, 180, 1), (.25, 2.655, .052, 0, -1))):
        orn.append(curl(f"s{i}", x, y, r, a, h, .022 if r > .07 else .018))
    for i, (x, y) in enumerate(((.845, 2.14), (1.075, 2.145), (.84, 2.39), (1.07, 2.40), (.80, 2.67), (1.07, 2.68), (.545, 2.51), (.56, 2.68), (.845, 1.93), (1.075, 1.93), (.35, 2.55))):
        orn.append(ball(f"sb{i}", [x, y, z], [.058, .058, .05], SL))
    # jambs: a climbing stem with a curl to each side in turn
    cx = .94
    stem = [(cx+(.075 if i % 2 else -.075)*(1 if 0 < i < 12 else 0), .10+1.68*i/12) for i in range(13)]
    orn.append(tube("stem", stem, .021, SL, z=z))
    for j in range(6):
        s = 1 if j % 2 else -1; y = .23+.28*j
        orn.append(curl(f"j{j}", cx+s*.052, y, .11, 90+90*s, -s))
        orn.append(ball(f"jb{j}", [cx-s*.115, y+.02, z], [.075, .10, .05], SL))
    body.append(grp("relief", orn, mirror="xz"))
    body += [bx("chip", 1.16, 1.3, 2.74, 2.9, .08, .3, SD, mode="sub"), bx("chip2", -1.3, -1.17, -.1, .09, .09, .3, SD, mode="sub")]
    about = "Mass: a stone door frame of two jambs and a deep one-piece lintel, the opening flat topped. Cut: sunk fields on both faces inside a raised border, a joint under the lintel, chips. Added: a blind ogee of two beads on the lintel and dense curling scrolls above, below and down the jambs."
    return about, tags("arch", ["pointed arch", "ogee arch", "carved doorway", "stone archway", "swahili arch", "door frame"], "opening", {"Stone": M("limestone")},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.37, 1.86]}, setting=["home", "palace"]), [L("Stone", body, .9)]


@design("african/architecture/walls/buttress_ribbed")
def buttress_ribbed():
    C, CD = "#bb8752", "#9a6a3c"
    def side(n, pts, x0, x1, c, soft=.07):
        # side profile (z, y) extruded along x
        return grp(n, [poly("p", pts, x1-x0, c, soft=soft)], at=[r4((x0+x1)/2), 0, 0], rotate=[0, -90, 0])
    core = [(-.34, -.15), (.36, -.15), (.135, 1.44), (-.02, 1.60), (-.34, 1.62)]
    mud = [grp("mass", [side("c", core, -1.3, 1.3, C, .09), trap("taper", 2.44, 1.90, -.15, 1.9, 1.4, C, mode="intersect")])]
    rib = [(-.335, -.15), (.485, -.15), (.265, 1.46), (.16, 1.69), (-.02, 1.795), (-.19, 1.79), (-.335, 1.66)]
    for i, (x, dy) in enumerate(((-.60, -.04), (.015, 0), (.62, -.015))):
        g = side("s", [(u, v+(dy if v > 1 else 0)) for u, v in rib], -.155, .155, C, .10)
        soft = box("worn", [0, .9, .06], [.318, 2.4, 1.3], C, round=.3, mode="intersect")
        lean = x*4.6
        mud.append(grp(f"rib{i}", [g, soft], at=[x, 0, 0], rotate=[0, 0, r4(lean)], blend=.022))
    mud += [ball("l1", [-.95, .45, .15], [.34, .55, .26], C, blend=.09), ball("l2", [.33, 1.0, .14], [.3, .5, .16], C, blend=.08),
            ball("l3", [-.3, .4, .22], [.3, .45, .2], C, blend=.08), ball("l4", [.96, .9, -.02], [.3, .5, .3], C, blend=.08),
            bx("floor", -2, 2, -1, 0, -2, 2, C, mode="sub"), bx("back", -2, 2, -1, 3, -2, -.33, C, mode="sub"),
            box("crack", [-.3, .55, .1], [.75, .012, 1.2], CD, rotate=[0, 0, 7], mode="seam", blend=.012),
            box("crack2", [.9, .95, .1], [.5, .012, 1.2], CD, rotate=[0, 0, -11], mode="seam", blend=.012)]
    for i, (p, s) in enumerate((((-1.22, .06, .34), .13), ((1.0, 1.58, .06), .09), ((.33, .03, .36), .1), ((-.6, 1.72, .14), .07))):
        mud.append(box(f"chip{i}", list(p), [s, s, s], CD, rotate=[35, 40, 15*i], mode="sub"))
    about = "Mass: a broad battered earth block, narrower at the top, with a flat back. Added: three square ribs with worn edges that climb the sloping face and arch over the top to the back. Soft swellings, two cracks and knocked corners."
    return about, tags("buttress", ["earth buttress", "ribbed buttress", "mud pier", "wall support"], "ground", {"Mud": M("mud", hollow=True)}, **SAHEL), [L("Mud", mud, .97)]


@design("norse/architecture/buildings/boathouse_naust")
def boathouse_naust():
    import he32, sh05
    about, tg, layers = he32.boathouse_naust()
    E, H, YE, ZR, zc = 2.80, 2.20, 2.42, 3.42, -.42; a = math.degrees(math.atan2(H, E)); sl = math.hypot(E, H); top = YE+H
    wood = layers[0]["shapes"][0]
    wood["children"] = [q for q in wood["children"] if q["name"] not in ("deck", "eave_log")]
    G_ = "#2b1d14"
    sh05.T1, sh05.T2, sh05.WD = "#77685a", "#5f5348", "#4a3b2f"
    one = sh05.slope("shingles", 2*ZR-.12, E+.06, r4((E+.06)*H/E), r4(top+.015-(E+.06)*H/E), p=.30, w=.27, t=.075)
    roof = [grp("boathouse", [grp("slopes", [grp("turn", [one], rotate=[0, 90, 0])], mirror="x"),
                              box("ridge", [0, r4(top+.10), 0], [.22, .16, r4(2*ZR-.1)], "#54473c", round=.3)], at=[0, 0, zc])]
    about = about.replace("carry a thick turf roof on timber frames", "carry a steep shingled roof on timber frames").replace("turf with swells and tufts held by eave logs on pegs", "courses of split wooden shingles with cut joints under a ridge board").replace("board and sod joints", "board and shingle joints").replace("skids, sods", "skids, shingles")
    del tg["layers"]["Turf"], tg["layers"]["Grass"]
    tg["layers"]["Shingle"] = {"material": "pine", "condition": ["weathered"]}
    return about, tg, [layers[0], layers[1], L("Shingle", roof, .85)]


@design("african/architecture/windows/screen_clay")
def screen_clay():
    C, CD, CL_ = "#b8653f", "#8f4a2e", "#c87850"
    d = .16
    body = [bx("slab", -.50, .50, 0, 1.0, -d/2, d/2, C, .035), bx("open", -.405, .405, .095, .905, -1, 1, CD, mode="sub")]
    q = .405/2+.008   # centre of a quadrant from the middle
    h = .405-.016
    arcs = []
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        cx, cy = q*sx, q*sy
        quad = []
        for j, (a, b) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
            quad.append(grp(f"a{j}", [cyl("o", [r4(a*h/2), r4(b*h/2), 0], r4(h/2+.022), d-.008-.001*j, C, axis="z"), cyl("i", [r4(a*h/2), r4(b*h/2), 0], r4(h/2-.022), 1, CD, axis="z", mode="sub")]))
        quad.append(box("clip", [0, 0, 0], [r4(h+.04), r4(h+.04), 1], C, mode="intersect"))
        arcs.append(grp(f"q{i}", quad, at=[r4(cx), r4(.5+cy), 0]))
    bars = [bx("v", -.026, .026, .08, .92, -d/2+.002, d/2-.002, C), bx("h", -.42, .42, .474, .526, -d/2+.003, d/2-.003, C),
            cyl("ring", [0, .5, 0], .095, d+.004, C, axis="z", round=.08), cyl("eye", [0, .5, 0], .05, 1, CD, axis="z", mode="sub")]
    wear = [box(f"chip{i}", list(p), [s, s, s], CD, rotate=[35, 40, 20*i], mode="sub") for i, (p, s) in enumerate((((.5, 1.0, .06), .07), ((-.5, .02, .08), .05), ((.06, 1.0, .08), .035), ((-.5, .62, .08), .03)))]
    about = "Mass: a square fired clay block. Cut: a square opening. Added: a cross of bars making four fields, in each four quarter rings from the corners leaving a concave diamond, and a ring with an eye in the middle. Pierced right through; flat ends so blocks repeat at 1 m."
    return about, tags("window", ["clay screen", "breeze block", "pierced screen", "lattice window", "ventilation block"], "opening", {"Clay": M("terracotta")},
                       cut={"shape": "rect", "at": [0, .05, 0], "size": [.9, .9]}, **SAHEL), [L("Clay", body+arcs+bars+wear, .9)]


@design("african/architecture/posts/post_carved_bands")
def post_carved_bands():
    W, WD, WL = "#73492e", "#38220f", "#8a5c3c"
    w, H = .38, 2.45; f = w/2
    post = [bx("post", -f, f, 0, H, -f, f, W, .09)]
    def cut(n, x, y, ln, ang, t=.024): return box(n, R([x, y, f]), R([ln, t, .05]), WD, rotate=[0, 0, ang])
    face = []
    for i, y in enumerate((.42, .47, .76, .81, 1.45, 1.50, 1.96, 2.01)):
        face.append(cut(f"band{i}", 0, y, w+.06, 0, .022))
    # top panel: slashes
    for i in range(5):
        x = -.135+.067*i
        face.append(cut(f"sl{i}", x, 1.73+(.055 if i % 2 else -.05), .30 if i % 2 == 0 else .26, 62, .024))
    # middle: crossed curves and a foot of triangles
    face += [spl("x1", [(-.12, 1.40, f, .014), (-.03, 1.24, f, .016), (.04, 1.08, f, .016), (.12, .97, f, .014)], WD),
             spl("x2", [(.12, 1.40, f, .014), (.03, 1.24, f, .016), (-.04, 1.08, f, .016), (-.12, .97, f, .014)], WD),
             cut("side", .145, 1.19, .34, 90, .018), cut("side2", -.145, 1.19, .34, 90, .018)]
    for i, x in enumerate((-.1, 0, .1)):
        face += [cut(f"tri_a{i}", x-.022, .88, .085, 62, .018), cut(f"tri_b{i}", x+.022, .88, .085, -62, .018)]
    # lower band: rings
    for i, x in enumerate((-.11, 0, .11)):
        face.append(grp(f"ring{i}", [cyl("o", [x, .615, f], .052, .05, WD, axis="z"), cyl("i", [x, .615, f], .025, .2, W, axis="z", mode="sub")]))
    for k, a in enumerate((0, 90, 180, 270)):
        post.append(grp(f"face{k}", [grp("f", face, rotate=[0, a, 0])], mode="sub"))
    post += [box("check", [.05, H, .02], [.012, .5, .09], WD, rotate=[0, 25, 3], mode="sub"), box("check2", [-.06, 0, f], [.012, .5, .05], WD, mode="sub"),
             box("check3", [.09, 2.3, f], [.012, .34, .04], WD, rotate=[0, 0, 2], mode="sub")]
    about = "Mass: one square timber with worn corners. Cut on all four faces: double grooves between bands, a panel of slanting strokes, crossed curves over small triangles, a band of rings, and drying checks at the plain ends."
    return about, tags("post", ["carved post", "square post", "house post", "veranda post", "timber pillar"], "ground", {"Wood": {"material": "lumber", "finish": ["carved"]}}, **HOME), [L("Wood", post, .75)]


@design("african/architecture/columns/column_fluted_earth")
def column_fluted_earth():
    C, CD, CL_ = "#b98a58", "#9a6c3f", "#c99c6a"
    H = 2.45
    base = lathe("base", [0, 0, 0], [[0, 0], [.55, 0], [.595, .045], [.60, .13], [.575, .18], [.52, .205], [.535, .25], [.50, .29], [0, .29]], C)
    shaft = lathe("shaft", [0, 0, 0], [[0, .27], [.495, .27], [.47, .5], [.445, 1.1], [.43, 1.7], [.445, 2.0], [.48, 2.14], [0, 2.14]], C)
    cap = lathe("cap", [0, 0, 0], [[0, 2.09], [.47, 2.09], [.52, 2.16], [.59, 2.23], [.60, 2.33], [.575, 2.41], [.52, H], [0, H]], C, blend=.02)
    fl = grp("flutes", [rod("f", [0, .40, .515], [0, 1.99, .498], .066, CD, round=1.0, repeat=rad(16, 0))], mode="sub")
    col = [base, grp("body", [shaft, fl], blend=.015), cap]
    r = random.Random(5)
    for i in range(7):
        a = r.uniform(0, 360); y = r.choice((.1, 2.3))
        col.append(ball(f"l{i}", R([.52*cos(a), y+r.uniform(-.04, .04), .52*sin(a)]), [.2, .13, .2], C, blend=.07))
    col += [box("chip", [.55, H, .2], [.11, .11, .11], CD, rotate=[35, 40, 20], mode="sub"), box("chip2", [-.3, .02, .54], [.09, .09, .09], CD, rotate=[40, 20, 45], mode="sub")]
    about = "Mass: a stout round column of hand laid earth, a little waisted, on a rolled round base under a swelling round cap. Cut: sixteen rounded flutes that stop short of base and cap, chips. Soft lumps."
    return about, tags("column", ["fluted column", "earth column", "mud pillar", "round pillar", "clay column"], "ground", {"Mud": M("mud", hollow=True)}, **SAHEL), [L("Mud", col, .97)]


@design("african/architecture/posts/post_turned_t")
def post_turned_t():
    W, WD, WL = "#80522f", "#452a17", "#96663f"
    k = [bx("foot", -.16, .16, 0, .38, -.16, .16, W, .1), bx("foot_line", -.2, .2, .31, .325, -.2, .2, WD, mode="seam", blend=.016)]
    prof = [[0, .36], [.12, .37], [.155, .41], [.155, .45], [.105, .48], [.145, .53], [.145, .56], [.10, .60], [.14, .65], [.115, .69], [.095, .72],
            [.125, .80], [.168, .93], [.178, 1.04], [.162, 1.17], [.125, 1.32], [.098, 1.46], [.093, 1.53], [.135, 1.57], [.14, 1.61], [.10, 1.64], [.105, 1.68],
            [.148, 1.74], [.152, 1.79], [.11, 1.83], [.14, 1.87], [.12, 1.90], [0, 1.90]]
    k.append(lathe("turned", [0, 0, 0], prof, W))
    k.append(grp("leaves", [box("l", [0, 1.725, .148], [.04, .09, .04], WD, rotate=[0, 0, 45], repeat=rad(10, 0))], mode="sub"))
    k.append(grp("leaves2", [box("l", [0, .66, .14], [.035, .07, .035], WD, rotate=[0, 0, 45], repeat=rad(10, 0))], mode="sub"))
    k += [bx("neck", -.14, .14, 1.88, 2.42, -.13, .13, W, .06), bx("neck_line", -.2, .2, 1.95, 1.965, -.2, .2, WD, mode="seam", blend=.016)]
    br = [grp("brackets", [bx("low", .05, .30, 2.17, 2.30, -.085, .085, WL, .12), bx("up", .05, .46, 2.27, 2.43, -.09, .09, WL, .1),
                           cyl("scoop", [.46, 2.23, 0], .085, .4, WD, axis="z", mode="sub"), cyl("scoop2", [.31, 2.13, 0], .09, .4, WD, axis="z", mode="sub")], mirror="x")]
    beam = [bx("beam", -1.05, 1.05, 2.41, 2.62, -.125, .125, W, .08),
            box("grain", [0, 2.50, .125], [1.9, .012, .02], WD, mode="sub"), box("grain2", [.3, 2.56, -.125], [1.2, .012, .02], WD, mode="sub"),
            box("check", [-1.05, 2.51, 0], [.3, .014, .14], WD, mode="sub"), box("check2", [1.05, 2.53, .02], [.22, .012, .12], WD, mode="sub")]
    about = "Mass: a turned post between a square foot and a square neck: rings, a swelling baluster and collars. Added: a shaped two step bracket to each side and a long square cross beam on top. Cut: small notches round two collars, grain checks."
    return about, tags("post", ["turned post", "veranda post", "porch post", "post with beam", "baluster post"], "ground", {"Wood": {"material": "lumber", "finish": ["carved"]}}, **HOME), [L("Wood", k+br+beam, .75)]


STRAWPAL = {"#c6a45f": "#b29564", "#b48f4c": "#9d8155", "#d5b976": "#c6ab79", "#8f7240": "#7b6440", "#a8874a": "#96794c", "#9c7c42": "#8b7048", "#b3924f": "#a28456"}


@design("african/architecture/roofs/roof_thatch_gable")
def roof_thatch_gable():
    half, A, sl, H = 1.45, 43, 1.95, 1.62
    tiers = ((1.34, sl, .07), (.90, 1.50, .13), (.45, 1.07, .19), (-.02, .63, .25))
    def slope(n, s):
        kids = [shag(f"{n}{i}", half, z0, z1, y, i) for i, (z0, z1, y) in enumerate(tiers)]
        return grp(n, kids if s > 0 else [grp("turned", kids, rotate=[0, 180, 0])], at=[0, H, 0], rotate=[s*A, 0, 0])
    thatch = [tint(slope("front", 1), STRAWPAL), tint(slope("back", -1), STRAWPAL), cyl("ridge", [0, H+.19, 0], .16, 2*half-.04, "#a28456", axis="x", round=.45)]
    def on(z, off): return [r4(H+off*cos(A)-z*sin(A)), r4(off*sin(A)+z*cos(A))]
    y, z = on(.30, .44)
    WD, W = "#5e4026", "#8a6440"
    wood = [cyl("pole", [0, y, z], .048, 2*half+.14, "#c2a06c", axis="x", round=.3),
            cyl("pole_back", [0, y, -z], .048, 2*half+.1, "#c2a06c", axis="x", round=.3)]
    run = (H+.02)/math.tan(math.radians(A))
    for i, x in enumerate((-1.33, 0, 1.33)):
        wood += [rod(f"rf{i}", (x, .05, run+.03), (x, H+.10, -.07), .06, WD), rod(f"rb{i}", (x, .05, -run-.03), (x, H+.10, .07), .06, WD),
                 cyl(f"tie{i}", [x, H*.45, 0], .045, r4(2*run*.57+.1), W, axis="z", round=.2)]
    wood += [cyl(f"plate{s}", [0, .13, s*(run-.08)], .062, 2*half+.04, W, axis="x", round=.2) for s in (-1, 1)]
    about = "Mass: a gable roof of two slopes, each four soft overlapping tiers of shaggy straw with a hairy ragged edge, a rolled ridge, a lashing pole on each side of it. Under it three pairs of round rafters with collar ties and wall plates, seen at the open gable ends."
    return about, tags("roof", ["thatched roof", "gable roof", "straw roof", "thatch", "hut roof"], "roof", {"Thatch": {"material": "thatch", "hollow": True}, "Wood": "log"}, setting=["home", "farm"]), \
        [L("Thatch", thatch, .97), L("Wood", wood, .85)]


@design("african/architecture/roofs/roof_grass_fresh")
def roof_grass_fresh():
    G1, G2, G3, T1_, T2_, T3 = "#7f8a48", "#929a52", "#a2a45c", "#b89a6a", "#a3845a", "#c9ad7c"
    half, H, lean = 1.0, 1.14, 33
    r = random.Random(12)
    u = (0, -cos(lean), sin(lean)); n_ = (0, sin(lean), cos(lean))
    def at(s, off): return [r4(H+u[1]*s+n_[1]*off), r4(u[2]*s+n_[2]*off)]
    y, z = at(.42, -.02)
    grass = [box("mat", [0, y, z], [r4(2*half-.06), .80, .085], "#8d8048", rotate=[180-lean, 0, 0], round=.3)]
    def blades(n, s0, ln, off, cols, pitch, w=.058, shift=0.0, splay=13):
        m = int(2*half/pitch)
        for i in range(m):
            x = -half+pitch*(i+.5)+shift+r.uniform(-.018, .018)
            l = ln*r.uniform(.72, 1.18); roll = r.uniform(-splay, splay)
            y, z = at(s0+l/2, off+r.uniform(-.02, .02))
            grass.append(box(f"{n}{i}", [r4(x), y, z], [w, r4(l), .042], cols[r.randrange(len(cols))], cone=.82, rotate=[r4(180-lean+r.uniform(-5, 6)), 0, r4(roll)]))
    blades("under", .42, .80, -.055, (T2_, "#8f7450"), .075)
    blades("tips", .50, .84, .0, (T1_, T2_, T3), .062, shift=.02)
    blades("mid", .22, .68, .045, (T1_, G3, T3), .068)
    blades("green", .05, .62, .085, (G1, G2, G3), .062, shift=.025)
    blades("top", .0, .40, .115, (G1, G2), .075)
    y, z = at(-.015, .05)
    wood = [cyl("pole", [0, y, z], .083, 2*half+.12, "#8c6d4a", axis="x", round=.18),
            box("check", [.3, y+.075, z+.02], [.9, .03, .02], "#5c4530", mode="sub"),
            cyl("tie", [-.7, y, z], .093, .07, "#b59a68", axis="x", round=.4), cyl("tie2", [.7, y, z], .093, .07, "#b59a68", axis="x", round=.4)]
    low = min(q["at"][1]-q["size"][1]/2*cos(lean) for q in grass[1:])
    for q in grass+wood: q["at"][1] = r4(q["at"][1]-low+.004)
    about = "Mass: a fringe of fresh grass hanging outward from a round eave pole: a thin mat behind, then rows of long pointed blades, dry tan ones underneath and longest, green ones on top, all a little splayed. Pole lashed at two places. Repeats along x."
    return about, tags("roof", ["grass fringe", "palm thatch", "roof edge", "eaves", "grass thatch"], "roof", {"Grass": "thatch", "Wood": "log"}, setting=["home", "farm"]), \
        [L("Grass", grass, .95), L("Wood", wood, .85)]


@design("african/architecture/roofs/spout_wood_af")
def spout_wood_af():
    C, CD = "#bb9060", "#966d42"
    W, WD, WL = "#7a5033", "#3f2817", "#96683f"
    slab = [bx("slab", -.42, .42, 0, .92, -.20, .02, C, .10),
            ball("l1", [-.2, .66, -.02], [.4, .34, .12], C, blend=.07), ball("l2", [.22, .24, -.02], [.36, .3, .11], C, blend=.07), ball("l3", [.18, .80, -.09], [.4, .24, .22], C, blend=.07),
            cyl("hole", [0, .46, .02], .15, .2, DARK, axis="z", mode="sub"),
            box("crack", [-.2, .3, 0], [.45, .011, .3], CD, rotate=[0, 0, 28], mode="seam", blend=.012), box("crack2", [.25, .65, 0], [.34, .011, .3], CD, rotate=[0, 0, -40], mode="seam", blend=.012),
            box("chip", [.42, .92, .02], [.1, .1, .1], CD, rotate=[35, 40, 20], mode="sub"), box("chip2", [-.42, .02, .02], [.08, .08, .08], CD, rotate=[40, 20, 45], mode="sub")]
    ln = .92
    trough = grp("trough", [cyl("o", [0, 0, ln/2-.14], .15, ln, W, axis="z"), cyl("i", [0, .035, ln/2], .098, ln+.6, WD, axis="z", mode="sub"),
                            bx("open", -1, 1, .045, 1, -1, 2, WL, mode="sub"),
                            box("grain", [.15, -.03, .35], [.02, .012, .6], WD, mode="sub"), box("grain2", [-.13, -.075, .45], [.03, .012, .5], WD, mode="sub")], at=[0, .47, 0], rotate=[11, 0, 0])
    tipz = (ln-.14)*cos(11)
    about = "Mass: a square block of earth plaster, soft edged and cracked. Cut: a round hole. Added: a long half round wooden channel that runs out of the hole, falling a little, hollowed along its length."
    return about, tags("spout", ["water spout", "roof drain", "gutter spout", "gargoyle", "wooden gutter"], "wall", {"Mud": MUDM, "Wood": "log"}, **SAHEL,
                       sockets={"water": {"for": "water", "at": R([0, .47-(ln-.14)*sin(11)-.02, tipz]), "dir": [0, -.2, 1], "size": .18}}), \
        [L("Mud", slab, .97), L("Wood", [trough], .8)]


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh14/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True)
    nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t]; c = d / "candidates"; c.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (c / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"; nf.write_text(json.dumps(nums))
        (c / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))


if __name__ == "__main__":
    main(sys.argv[1:])
