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
    rib = [(-.335, -.15), (.55, -.15), (.335, 1.46), (.23, 1.72), (.04, 1.87), (-.17, 1.87), (-.335, 1.70)]
    for i, (x, dy) in enumerate(((-.60, -.04), (.015, 0), (.62, -.015))):
        g = side("s", [(u, v+(dy if v > 1 else 0)) for u, v in rib], -.195, .195, C, .14)
        soft = grp("worn", [box("low", [0, .7, .1], [.398, 2.0, 1.4], C, round=.3), cyl("top", [0, 1.655+dy, .1], .197, 1.4, C, axis="z", round=.2)], mode="intersect")
        lean = x*4.6
        mud.append(grp(f"rib{i}", [g, soft], at=[x, 0, 0], rotate=[0, 0, r4(lean)], blend=.022))
    mud += [ball("l1", [-.95, .45, .15], [.34, .55, .26], C, blend=.09), ball("l2", [.33, 1.0, .14], [.3, .5, .16], C, blend=.08),
            ball("l3", [-.3, .4, .22], [.3, .45, .2], C, blend=.08), ball("l4", [.96, .9, -.02], [.3, .5, .3], C, blend=.08),
            bx("floor", -2, 2, -1, 0, -2, 2, C, mode="sub"), bx("back", -2, 2, -1, 3, -2, -.33, C, mode="sub")]
    about = "Mass: a broad battered earth block, narrower at the top, with a flat back. Added: three square ribs with worn edges that climb the sloping face and arch over the top to the back. Soft swellings."
    return about, tags("buttress", ["earth buttress", "ribbed buttress", "mud pier", "wall support"], "ground", {"Mud": M("mud", hollow=True)}, **SAHEL), [L("Mud", mud, .97)]


@design("norse/architecture/buildings/boathouse_naust")
def boathouse_naust():
    import he32, sh05
    about, tg, layers = he32.boathouse_naust()
    E, H, YE, ZR, zc = 2.80, 2.20, 2.42, 3.42, -.42; a = math.degrees(math.atan2(H, E)); sl = math.hypot(E, H); top = YE+H
    wood = layers[0]["shapes"][0]
    wood["children"] = [q for q in wood["children"] if q["name"] not in ("deck", "eave_log")]
    G_ = "#2b1d14"
    sh05.T1, sh05.T2, sh05.WD = "#8b7b6b", "#726354", "#4a3b2f"
    one = sh05.slope("shingles", 2*ZR-.12, E+.06, r4((E+.06)*H/E), r4(top+.015-(E+.06)*H/E), p=.30, w=.27, t=.075)
    roof = [grp("boathouse", [grp("slopes", [grp("turn", [one], rotate=[0, 90, 0])], mirror="x"),
                              box("ridge", [0, r4(top+.10), 0], [.22, .16, r4(2*ZR-.1)], "#54473c", round=.3)], at=[0, 0, zc])]
    about = about.replace("carry a thick turf roof on timber frames", "carry a steep shingled roof on timber frames").replace("turf with swells and tufts held by eave logs on pegs", "courses of split wooden shingles with cut joints under a ridge board").replace("board and sod joints", "board and shingle joints").replace("skids, sods", "skids, shingles")
    del tg["layers"]["Turf"], tg["layers"]["Grass"]
    tg["layers"]["Shingle"] = {"material": "pine", "condition": ["weathered"]}
    return about, tg, he32.clean({"l": [layers[0], layers[1], L("Shingle", roof, .85)]})["l"]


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
    W, WD, WL = "#8d6040", "#3f2712", "#a0704a"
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
    base = lathe("base", [0, 0, 0], [[0, 0], [.55, .004], [.595, .045], [.60, .13], [.575, .18], [.52, .205], [.535, .25], [.50, .29], [0, .294]], C)
    shaft = lathe("shaft", [0, 0, 0], [[0, .27], [.495, .274], [.47, .5], [.445, 1.1], [.43, 1.7], [.445, 2.0], [.48, 2.14], [0, 2.144]], C)
    cap = lathe("cap", [0, 0, 0], [[0, 2.09], [.47, 2.094], [.52, 2.16], [.59, 2.23], [.60, 2.33], [.575, 2.41], [.52, H], [0, H+.004]], C, blend=.02)
    fl = grp("flutes", [rod("f", [0, .40, .515], [0, 1.99, .498], .078, CD, round=1.0, repeat=rad(16, 0))], mode="sub")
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
            [.148, 1.74], [.152, 1.79], [.11, 1.83], [.14, 1.87], [.12, 1.90], [0, 1.904]]
    k += [lathe("turned", [0, 0, 0], prof[:15]+[[0, prof[14][1]+.02]], W), lathe("turned2", [0, 0, 0], [[0, prof[14][1]-.02]]+prof[14:], W)]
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
    return about, tags("roof", ["thatched roof", "gable roof", "straw roof", "thatch", "hut roof"], "roof", {"Thatch": {"material": "thatch", "hollow": True}, "Wood": M("log")}, setting=["home", "farm"]), \
        [L("Thatch", thatch, .97), L("Wood", wood, .85)]


@design("african/architecture/roofs/roof_grass_fresh")
def roof_grass_fresh():
    G1, G2, G3, T1_, T2_, T3 = "#7f8a48", "#929a52", "#a2a45c", "#b89a6a", "#a3845a", "#c9ad7c"
    half, H, lean = 1.0, 1.14, 33
    r = random.Random(12)
    u = (0, -cos(lean), sin(lean)); n_ = (0, sin(lean), cos(lean))
    def at(s, off): return [r4(H+u[1]*s+n_[1]*off), r4(u[2]*s+n_[2]*off)]
    y, z = at(.42, -.02)
    grass = [box("mat", [0, y, z], [r4(2*half), .80, .085], "#8d8048", rotate=[180-lean, 0, 0], round=.05)]
    def blades(n, s0, ln, off, cols, pitch, w=.058, shift=0.0, splay=9):
        m = int(2*half/pitch)
        for i in range(m):
            x = -half+pitch*(i+.5)+shift+r.uniform(-.018, .018)
            l = ln*r.uniform(.72, 1.18); roll = r.uniform(-splay, splay)
            y, z = at(s0+l/2, off+r.uniform(-.02, .02))
            grass.append(box(f"{n}{i}", [r4(max(-half+.08, min(half-.08, x))), y, z], [w, r4(l), .042], cols[r.randrange(len(cols))], cone=.62, rotate=[r4(180-lean+r.uniform(-5, 6)), 0, r4(roll)]))
    blades("under", .42, .80, -.055, (T2_, "#8f7450"), .075)
    blades("tips", .50, .84, .0, (T1_, T2_, T3), .062, shift=.02)
    blades("mid", .22, .68, .025, (T1_, G3, T3), .068)
    blades("green", .05, .62, .05, (G1, G2, G3), .062, shift=.025)
    blades("top", .0, .40, .072, (G1, G2), .075)
    y, z = at(-.015, .05)
    wood = [cyl("pole", [0, y, z], .083, 2*half+.12, "#8c6d4a", axis="x", round=.18),
            box("check", [.3, y+.075, z+.02], [.9, .03, .02], "#5c4530", mode="sub"),
            cyl("tie", [-.7, y, z], .093, .07, "#b59a68", axis="x", round=.4), cyl("tie2", [.7, y, z], .093, .07, "#b59a68", axis="x", round=.4)]
    low = min(q["at"][1]-q["size"][1]/2*cos(lean) for q in grass[1:])
    for q in grass+wood: q["at"][1] = r4(q["at"][1]-low+.004)
    about = "Mass: a fringe of fresh grass hanging outward from a round eave pole: a thin mat behind, then rows of long pointed blades, dry tan ones underneath and longest, green ones on top, all a little splayed. Pole lashed at two places. Repeats along x."
    return about, tags("roof", ["grass fringe", "palm thatch", "roof edge", "eaves", "grass thatch"], "roof", {"Grass": M("thatch"), "Wood": M("log")}, setting=["home", "farm"]), \
        [L("Grass", grass, .95), L("Wood", wood, .85)]


@design("african/architecture/roofs/spout_wood_af")
def spout_wood_af():
    C, CD = "#bb9060", "#966d42"
    W, WD, WL = "#7a5033", "#3f2817", "#96683f"
    slab = [bx("slab", -.42, .42, 0, .92, -.20, .02, C, .10),
            ball("l1", [-.2, .66, -.02], [.4, .34, .12], C, blend=.07), ball("l2", [.22, .24, -.02], [.36, .3, .11], C, blend=.07), ball("l3", [.18, .80, -.09], [.4, .24, .22], C, blend=.07),
            box("hole", [0, .45, .02], [.40, .28, .2], DARK, round=.3, mode="sub"),
            
            box("chip", [.42, .92, .02], [.1, .1, .1], CD, rotate=[35, 40, 20], mode="sub"), box("chip2", [-.42, .02, .02], [.08, .08, .08], CD, rotate=[40, 20, 45], mode="sub")]
    ln = .92
    trough = grp("trough", [cyl("o", [0, 0, ln/2-.14], .185, ln, W, axis="z"), cyl("i", [0, .045, ln/2], .12, ln+.6, WD, axis="z", mode="sub"),
                            bx("open", -1, 1, .055, 1, -1, 2, WL, mode="sub"),
                            box("grain", [.185, -.03, .35], [.02, .012, .6], WD, mode="sub"), box("grain2", [-.162, -.09, .45], [.03, .012, .5], WD, mode="sub")], at=[0, .47, 0], rotate=[11, 0, 0])
    tipz = (ln-.14)*cos(11)
    about = "Mass: a square block of earth plaster, soft edged and uneven. Cut: a round hole. Added: a long half round wooden channel that runs out of the hole, falling a little, hollowed along its length."
    return about, tags("spout", ["water spout", "roof drain", "gutter spout", "gargoyle", "wooden gutter"], "wall", {"Mud": MUDM, "Wood": M("log")}, **SAHEL,
                       sockets={"water": {"for": "water", "at": R([0, .47-(ln-.14)*sin(11)-.02, tipz]), "dir": [0, -.2, 1], "size": .18}}), \
        [L("Mud", slab, .97), L("Wood", [trough], .8)]


# ================================================================ PART 2
STR1, STR2, STR3, STRD = "#c2a26a", "#ab8b57", "#d2b680", "#7d6440"
BRASS, BRASS_L, BRASS_D = "#a98a42", "#c2a55c", "#6f5a2a"
CLAY, CLAY_D, CLAY_L = "#b4643f", "#8a4a2f", "#c67852"


@design("african/architecture/roofs/thatch_cap")
def thatch_cap():
    r = random.Random(3); g = []
    g.append(lathe("body", [0, 0, 0], [[.48, .03], [.50, .08], [.36, .32], [.20, .56], [.11, .72], [.085, .80], [0, .82]], STR2))
    def straws(n, m, y0, r0, y1, r1, th, c, turn0=0):
        g.append(grp(n, [rod("s", [0, y0, r0], [.0, y1, r1], th, c, round=.5)], repeat=rad(m, 0), rotate=[0, turn0, 0]))
    straws("low_a", 34, .44, .31, .03, .575, .016, STR1); straws("low_b", 29, .40, .33, .012, .53, .016, STR3, 5); straws("low_c", 23, .36, .34, .055, .60, .016, STR2, 9)
    straws("up_a", 26, .76, .11, .36, .365, .016, STR3, 3); straws("up_b", 19, .74, .115, .42, .33, .017, STR1, 11)
    ringc = lambda n, y, R_, t, c: grp(n, [spl("c", [(R_*cos(a), y, R_*sin(a), t) for a in range(0, 361, 20)], c)])
    g += [ringc("band", .355, .385, .028, STRD), ringc("tie_a", .775, .115, .032, "#8f7246"), ringc("tie_b", .725, .13, .030, "#a58a58"), ringc("tie_c", .825, .11, .028, "#8f7246")]
    g.append(cyl("core", [0, .90, 0], .085, .20, STRD, round=.3))
    for k, (m, rr, y1, turn0) in enumerate(((17, .27, 1.10, 0), (13, .18, 1.20, 12), (9, .095, 1.25, 4), (21, .24, 1.03, 8))):
        g.append(grp(f"tuft{k}", [rod("t", [0, .82, .045], [.0, y1, rr], .016, (STR2, STR1, STR3, STRD)[k], round=.6)], repeat=rad(m, 0), rotate=[0, turn0, 0]))
    g.append(rod("tuft_mid", [0, .9, 0], [.02, 1.26, 0], .018, STR3, round=.6))
    about = "Mass: a flaring cone of straw over the peak of a round roof. Added: two skirts of single straws running down it, a twisted straw band, a roped neck and a splayed topknot of straw ends."
    return about, tags("roof", ["thatch cap", "roof cap", "thatched peak", "straw topknot", "hut roof finial"], "roof", {"Thatch": {"material": "thatch", "hollow": True}}, setting=["home", "farm"]), [L("Thatch", g, .97)]


@design("african/architecture/garden/bench_curved_stone")
def bench_curved_stone():
    G, GD, GL = "#a29f94", "#807d73", "#b5b2a6"
    Rr = 1.9; g = []; rn = random.Random(9)
    for i, (a, c) in enumerate(((-23, G), (0, GL), (23, G))):
        h = (.50, .515, .495)[i]
        kids = [box("stone", [0, h/2, 0], [.86, h, .48], c, round=.13)]
        for s in (-1, 1):
            # wedge end: a half space on the radial line of the arc
            kids.append(grp(f"w{s}", [box("cut", [r4(s*.5), h/2, -Rr], [1, 1.4, 1.2], GD)], at=[0, 0, Rr], rotate=[0, r4(-s*11.25), 0], mode="sub"))
        for k in range(7):
            x, y, z = rn.uniform(-.3, .3), rn.choice((h+.02, rn.uniform(.05, h))), rn.choice((-.25, .25))
            kids.append(box(f"chip{k}", R([x, y, z]), R([rn.uniform(.05, .11)]*3), GD, rotate=[r4(rn.uniform(20, 60)), r4(rn.uniform(20, 60)), 20], mode="sub"))
        kids += [ball(f"lump{k}", R([rn.uniform(-.2, .2), rn.uniform(.12, h-.12), (.235 if k else -.235)]), [.24, .18, .05], c, blend=.04) for k in range(2)]
        g.append(grp(f"b{i}", kids, at=[r4(Rr*sin(a)), 0, r4(Rr*(1-cos(a)))], rotate=[0, -a, 0]))
    about = "Mass: three thick stone blocks set along an arc, the hollow side to the front, narrow joints between them. Cut: wedge ends on the radial lines, knocked corners. Added: low swellings on the rough faces."
    return about, tags("bench", ["curved bench", "stone bench", "garden seat", "meeting bench", "stone seat"], "ground", {"Stone": M("stone")}, setting=["home", "town"]), [L("Stone", g, .93)]


@design("african/props/kitchen/stove_clay")
def stove_clay():
    C, CD, CL_, SOOT = "#b4603c", "#8c4a2e", "#c47050", "#5a3a2c"
    ringm = lathe("ring", [0, 0, 0], [[0, 0], [.385, .004], [.41, .04], [.395, .12], [.355, .25], [.325, .295], [.29, .31], [0, .314]], C)
    g = [ringm]
    for i, (a, h) in enumerate(((-52, .17), (52, .19), (180, .165))):
        x, z = .31*sin(a), .31*cos(a)
        g.append(grp(f"lug{i}", [box("l", [0, .28+h/2-.04, 0], [.17, h, .13], C, round=.55, cone=.22)], at=[r4(x), 0, r4(z)], rotate=[0, a, 0], blend=.05))
    g += [lathe("pot_room", [0, 0, 0], [[0, .045], [.22, .05], [.255, .12], [.25, .5], [0, .504]], SOOT, mode="sub"),
          box("mouth", [0, .28, .34], [.24, .42, .34], SOOT, round=.12, mode="sub"),
          bx("floor", -1, 1, -1, 0, -1, 1, C, mode="sub")]
    g.append(box("hearth", [0, .04, .30], [.23, .06, .20], SOOT, round=.3))
    about = "Mass: a thick low ring of fired clay, turned and soft. Added: three raised rests for a pot and a low hearth lip. Cut: the sooted fire room, a wide stoke mouth in front."
    return about, tags("stove", ["clay stove", "three point stove", "cooking hearth", "brazier", "fire pot"], "ground", {"Clay": M("terracotta", hollow=True)},
                       sockets={"fire": {"for": "fire", "at": [0, .08, 0], "size": .3}}, setting=["home"]), [L("Clay", g, .9)]


@design("african/architecture/interior/seat_earth")
def seat_earth():
    C, CD, CL_ = "#ba8d5d", "#976b41", "#c99d6c"
    g = [bx("base", -.80, .80, 0, .44, -.30, .34, C, .08),
         bx("back", -.80, .80, .0, 1.0, -.36, -.14, C, .10, blend=.015),
         grp("arms", [bx("arm", .56, .80, 0, .67, -.30, .34, C, .10)], mirror="x", blend=.015),
         bx("seat_wear", -.54, .54, .425, .47, -.10, .31, CL_, .5, blend=.02),
         ball("l1", [-.3, .2, .28], [.5, .3, .15], C, blend=.08), ball("l2", [.35, .72, -.2], [.6, .4, .12], C, blend=.08), ball("l3", [.66, .4, .27], [.24, .4, .16], C, blend=.08),
         box("chip", [.8, .67, .34], [.09, .09, .09], CD, rotate=[35, 40, 20], mode="sub"), box("chip2", [-.8, 1.0, -.14], [.08, .08, .08], CD, rotate=[40, 20, 45], mode="sub")]
    about = "Mass: a bench moulded from earth: a solid seat block, a high back and a thick arm at each end, edges rounded by hand. A smoothed seat, soft swellings, cracks and chips."
    return about, tags("bench", ["earth bench", "mud sofa", "seat with arms", "adobe bench", "clay seat"], "ground", {"Mud": M("mud", hollow=True)}, setting=["home"]), [L("Mud", g, .95)]


@design("african/architecture/roofs/pipe_vent_clay")
def pipe_vent_clay():
    C, CD, CL_ = CLAY, CLAY_D, CLAY_L
    body = [lathe("flange", [0, 0, 0], [[0, 0], [.285, .004], [.30, .03], [.285, .06], [.245, .07], [.24, .10], [0, .104]], C),
            lathe("dome", [0, 0, 0], [[0, .09], [.235, .094], [.232, .16], [.215, .24], [.185, .31], [.145, .37], [.115, .41], [0, .414]], C),
            lathe("neck", [0, 0, 0], [[0, .39], [.11, .394], [.10, .47], [.11, .53], [.142, .55], [.145, .585], [.13, .60], [0, .604]], C),
            lathe("inner", [0, 0, 0], [[0, .05], [.19, .054], [.185, .16], [.165, .26], [.13, .33], [.075, .40], [.07, .5], [.085, .65], [0, .654]], CD, mode="sub")]
    def holes(n, y, rr, w, h, m, turn0):
        body.append(grp(n, [box("h", [0, y, rr], [w, h, .13], CD, rotate=[0, 0, 45])], repeat=rad(m, 0), mode="sub", rotate=[0, turn0, 0]))
    holes("h_low", .165, .225, .070, .070, 10, 0); holes("h_mid", .255, .20, .065, .065, 10, 18); holes("h_up", .335, .16, .046, .046, 10, 0)
    body += [grp(f"rim{i}", [cyl("o", [0, y, 0], r_, .026, CL_, round=.8), cyl("i", [0, y, 0], r_-.045, .1, CL_, mode="sub")]) for i, (y, r_) in enumerate(((.107, .247), (.378, .158)))]
    about = "Mass: a hollow bell of fired clay on a wide flange with a short lipped neck, turned from a smooth profile. Cut: three rows of diamond holes that leave a crossed lattice. Added: a raised ring above and below the lattice."
    return about, tags("vent", ["clay vent", "roof vent", "pierced vent", "smoke vent", "air pipe"], "roof", {"Clay": M("terracotta", hollow=True)},
                       sockets={"smoke": {"for": "smoke", "at": [0, .6, 0], "size": .12}}, **SAHEL), [L("Clay", body, .9)]


@design("african/architecture/walls/tile_painted_star")
def tile_painted_star():
    TAN, RED, CREAM, OCHRE, SAGE, DK = "#c09468", "#a9482f", "#e3d0a8", "#c99a52", "#6f7a66", "#80603f"
    z = .05; c = .5
    g = [bx("slab", -.50, .50, 0, 1.0, -z, z, TAN, .06)]
    def tri(n, pts, col, t=.022):
        mx, my = sum(p[0] for p in pts)/3, sum(p[1] for p in pts)/3
        pts = sorted(pts, key=lambda p: math.atan2(p[1]-my, p[0]-mx))
        g.append(poly(n, pts, t+.02, col, soft=.006, at=[0, c, z-.01+t/2]))
    for i, (a, col, t) in enumerate(((.335, RED, .030), (.275, CREAM, .036), (.215, OCHRE, .042), (.155, TAN, .046), (.125, SAGE, .052), (.080, RED, .060))):
        s = a*math.sqrt(2)
        g.append(box(f"d{i}", [0, c, r4(z-.01+t/2)], [r4(s), r4(s), r4(t+.02-.001*i)], col, rotate=[0, 0, 45], round=.03))
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        tri(f"corner{k}", [(sx*.43, sy*.43), (sx*.21, sy*.405), (sx*.405, sy*.21)], RED)
        # cream teeth round the diamond
        for j, u in enumerate((.25, .75)):
            bxp, byp = .355*(1-u), .355*u
            tip = (sx*(bxp+.105), sy*(byp+.105))
            a_ = (.355*(1-u+.23), .355*(u-.23)); b_ = (.355*(1-u-.23), .355*(u+.23))
            tri(f"tooth{k}_{j}", [(sx*a_[0]*.96, sy*a_[1]*.96), (sx*b_[0]*.96, sy*b_[1]*.96), tip], CREAM, .024+.001*j)
    for k, (dx, dy) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        px, py = -dy, dx
        tri(f"mid{k}", [(dx*.36+px*.085, dy*.36+py*.085), (dx*.36-px*.085, dy*.36-py*.085), (dx*.455, dy*.455)], SAGE, .032)
    g += [box("chip", [.5, 1.0, z], [.08, .08, .08], DK, rotate=[35, 40, 20], mode="sub"), box("chip2", [-.5, .03, z], [.07, .07, .07], DK, rotate=[40, 20, 45], mode="sub")]
    about = "Mass: a square earth plaster panel. Added in relief and painted: nested squares set on their points in red, cream, ochre and grey green, pale teeth round them, a red triangle in each corner and a grey one at each side. The star steps out towards the middle."
    return about, tags("panel", ["painted panel", "star panel", "wall decoration", "painted tile", "geometric relief"], "wall", {"Plaster": M("plaster", finish=["painted"])}, **SAHEL), [L("Plaster", g, .9)]


@design("african/props/hardware/lock_wood_brass")
def lock_wood_brass():
    W, WD = "#70402c", "#2e1a10"
    wood = [bx("plate", -.20, .20, .02, .32, -.035, .025, W, .07),
            box("grain", [0, .09, .025], [.34, .008, .008], WD, mode="sub"), box("grain2", [.04, .27, .025], [.24, .007, .007], WD, mode="sub"),
            bx("keyhole", -.011, .011, .055, .11, -.01, .1, "#1c100a", .3, mode="sub")]
    br = []
    for s in (-1, 1):
        x = s*.135
        br += [bx(f"strap{s}", x-.028, x+.028, 0, .335, .018, .038, BRASS, .15),
               bx(f"keep_top{s}", x-.028, x+.028, .203, .232, .03, .092, BRASS, .25), bx(f"keep_bot{s}", x-.028, x+.028, .118, .147, .03, .092, BRASS, .25),
               bx(f"keep_face{s}", x-.028, x+.028, .118, .232, .068, .092, BRASS_L, .25)]
        for j, y in enumerate((.035, .29)):
            br += [ball(f"stud{s}{j}", [x, y, .040], [.038, .038, .026], BRASS_L), ball(f"stud_i{s}{j}", [s*.072, y, .027], [.034, .034, .024], BRASS_L)]
    bolt = [bx("bar", -.25, .25, .148, .202, .03, .068, BRASS, .12), ball("pin", [.215, .175, .068], [.022, .022, .018], BRASS_D), ball("pin2", [-.215, .175, .068], [.022, .022, .018], BRASS_D)]
    about = "Mass: a small wooden lock plate. Added: two brass straps with riveted heads and a keeper loop each, domed studs, a brass bar that slides through the keepers. Cut: a keyhole slot and grain lines."
    return about, tags("lock", ["wooden bolt", "door bolt", "sliding lock", "latch", "brass lock"], "wall", {"Wood": M("lumber"), "Brass": M("brass"), "Brass_bolt": M("brass")},
                       parts={"bolt": {"layers": ["Brass_bolt"], "joint": "slide", "pivot": [0, .175, .05], "axis": [1, 0, 0]}}, **HOME), [L("Wood", wood, .7), L("Brass", br, .4, 1), L("Brass_bolt", bolt, .35, 1)]


@design("african/props/hardware/ring_door_brass")
def ring_door_brass():
    cy = .36
    plate = [cyl("plate", [0, cy, 0], .172, .035, BRASS, axis="z", round=.3),
             grp("groove", [cyl("o", [0, cy, .018], .140, .012, BRASS_D, axis="z"), cyl("i", [0, cy, .018], .130, .1, BRASS_D, axis="z", mode="sub")], mode="sub")]
    for i, (x, y) in enumerate(((0, .112), (0, -.112), (.112, 0), (-.112, 0))):
        plate.append(ball(f"rivet{i}", [x, cy+y, .018], [.042, .042, .034], BRASS_L))
    plate += [ball("boss", [0, cy, .015], [.135, .135, .07], BRASS, blend=.008),
              cyl("neck", [0, cy, .05], .036, .06, BRASS, axis="z", round=.2, blend=.01),
              cyl("knuckle", [0, cy-.004, .082], .044, .082, BRASS_L, axis="x", round=.35, blend=.006)]
    R_, t = .145, .024
    ring = [spl("ring", [(R_*cos(a), cy-.004-R_+R_*sin(a), .082 - .0, t) for a in range(90, 451, 18)], BRASS)]
    about = "Mass: a round brass back plate with a sunk line and four domed rivets. Added: a swelling boss with an eye, and a thick ring hung in it that swings."
    return about, tags("knocker", ["door ring", "door knocker", "brass ring pull", "door handle", "ring handle"], "wall", {"Brass": M("brass"), "Brass_ring": M("brass")},
                       parts={"ring": {"layers": ["Brass_ring"], "joint": "hinge", "pivot": [0, r4(cy-.004), .082], "axis": [1, 0, 0]}}, scale=2, **HOME), [L("Brass", plate, .35, 1), L("Brass_ring", ring, .3, 1)]


@design("african/architecture/roofs/chimney_clay_cap")
def chimney_clay_cap():
    C, CD, CL_ = CLAY, CLAY_D, CLAY_L
    g = [lathe("pot", [0, 0, 0], [[0, 0], [.255, .004], [.262, .04], [.235, .13], [.205, .28], [.19, .42], [.185, .56], [0, .564]], C),
         lathe("cap", [0, 0, 0], [[0, .535], [.27, .54], [.285, .575], [.26, .61], [.17, .66], [.085, .70], [.07, .745], [.05, .775], [0, .785]], C),
         lathe("flue", [0, 0, 0], [[0, -.05], [.17, -.046], [.135, .28], [.13, .55], [0, .554]], CD, mode="sub"),
         box("win_x", [0, .445, 0], [.8, .15, .115], CD, round=.12, mode="sub"), box("win_z", [0, .445, 0], [.115, .15, .8], CD, round=.12, mode="sub")]
    about = "Mass: a tapering clay pipe, hollow, under a wide hat shaped cap with a knob. Cut: four square windows below the cap for the smoke."
    return about, tags("chimney", ["chimney pot", "clay chimney", "chimney cap", "smoke pipe", "roof vent"], "roof", {"Clay": M("terracotta", hollow=True)},
                       sockets={"smoke": {"for": "smoke", "at": [0, .46, 0], "size": .2}}, **SAHEL), [L("Clay", g, .9)]


@design("african/architecture/buildings/granary_tall")
def granary_tall():
    C, CD, CL_ = "#bd8f5e", "#8d6540", "#caa070"
    rn = random.Random(4)
    mud = [lathe("tower", [0, 0, 0], [[0, .05], [1.04, .054], [1.05, .35], [1.01, 1.1], [.96, 2.0], [.89, 2.9], [.84, 3.55], [0, 3.56]], C),
           lathe("lip", [0, 0, 0], [[0, 3.36], [.86, 3.364], [.93, 3.45], [.90, 3.56], [0, 3.564]], CL_, blend=.03)]
    for i in range(10):
        a, y = rn.uniform(0, 360), rn.uniform(.8, 3.0); rr = 1.05-.07*y
        mud.append(ball(f"l{i}", R([(rr-.165)*sin(a), y, (rr-.165)*cos(a)]), [.36, r4(rn.uniform(.3, .55)), .36], C, blend=.16))
    wz = .93
    mud += [box("frame", [0, 2.02, wz], [.50, .52, .20], CL_, round=.15, blend=.03), box("window", [0, 2.02, wz+.05], [.30, .32, .5], "#2e1d12", round=.08, mode="sub")]
    brick = []
    for j in range(4):
        rr = 1.085-.006*j
        brick.append(grp(f"course{j}", [box("b", [0, .055+.108*j, rr-.08], [.27, .10, .17], ("#a8714a", "#97633f", "#b27d52", "#9e6b45")[j], round=.22)], repeat=rad(26, 0), rotate=[0, 7*(j % 2), 0]))
    brick.append(cyl("core", [0, .2, 0], 1.0, .40, "#7d5334"))
    wood = [bx("sill", -.24, .24, 1.83, 1.90, wz-.02, wz+.13, PALM, .2), bx("lintel", -.25, .25, 2.15, 2.23, wz-.02, wz+.12, PALM, .2),
            grp("poles", [rod("p", [0, 3.50, .80], [0, 3.48, 1.10], .045, PALM_D, round=.3)], repeat=rad(16, 0))]
    T = ("#9a8056", "#877049", "#a8905f")
    th = []
    tiers = ((3.42, 1.38, 1.0, .46), (3.78, 1.12, .73, .44), (4.12, .84, .47, .42), (4.45, .56, .19, .46))
    for i, (y, r0, r1, h) in enumerate(tiers):
        th.append(lathe(f"course{i}", [0, 0, 0], [[0, y], [r0-.14, y+.004], [r0, y+.07], [(r0+r1)/2+.04, y+h*.55], [r1, y+h], [0, y+h+.004]], T[i % 3]))
        m = int(2*math.pi*r0/.125)
        th.append(grp(f"straw{i}", [rod("s", [0, y+h*.8, r1+(r0-r1)*.25], [0, y-.05-(.03 if i else 0), r0+.03], .035, T[(i+2) % 3], round=.7)], repeat=rad(m, 0), rotate=[0, i*3, 0]))
        th.append(grp(f"groove{i}", [rod("g", [0, y+h*.9, r1+.03], [0, y+.05, r0+.04], .018, "#6e5838")], repeat=rad(m, 0), mode="sub", rotate=[0, i*3+180/m, 0]))
    th += [cyl("neck", [0, 4.95, 0], .14, .24, T[0], round=.4), cyl("tie", [0, 5.02, 0], .165, .07, "#6b5232", round=.5),
           grp("tuft", [rod("t", [0, 5.0, .06], [0, 5.40, .20], .032, T[2], round=.6)], repeat=rad(9, 0)), rod("tip", [0, 5.0, 0], [0, 5.52, 0], .04, T[1], round=.6)]
    about = "Mass: a tall round earth tower, a little narrower upward, on a footing of four courses of small bricks, under a conical thatch roof in four lifted tiers with a tied tuft. Cut: one small square window. Added: window frame with timber sill and lintel, pole ends under the eave, soft swellings."
    return about, tags("granary", ["grain store", "round granary", "tall granary", "mud silo", "storehouse"], "ground",
                       {"Adobe": {"material": "adobe", "hollow": True}, "Brick": M("clay"), "Wood": M("log"), "Thatch": {"material": "thatch", "hollow": True}}, setting=["farm", "home"]), \
        [L("Adobe", mud, .95), L("Brick", brick, .9), L("Wood", wood, .85), L("Thatch", th, .97)]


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
        out = json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float); f = c / f"{nums[t]}.json"
        if not f.exists() or f.read_text() != out: f.write_text(out)
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))


if __name__ == "__main__":
    main(sys.argv[1:])
