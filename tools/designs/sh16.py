"""SH16: African buildings, fence and roof edge; Maori wall panels, boards, doors, roof parts, posts and carvings.
Usage: python tools/designs/sh16.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar04 import MUD, MUD_D, MUD_L, DARK, PALM, PALM_D, PALM_L, lumps
from ar05 import tags, M, walls
from he01 import spl
from sh09 import shag

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = f; return f
    return deco
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r4(r), "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def tint(x, pal):
    if "color" in x: x["color"] = pal.get(x["color"], x["color"])
    for q in x.get("children", []): tint(q, pal)
    return x
MUDM, WOODM = M("mud"), M("log")
SAHEL = {"setting": ["home", "town"]}
A_, MW = "african/architecture/", "maori/architecture/"


# ================================================================ PART 1: African
@design(A_+"roofs/roof_grass_fresh")
def roof_grass_fresh():
    r = random.Random(5); half, H, lean = 1.0, 1.16, 36
    GR = ("#6f7f36", "#83913f", "#97a04c"); MID = ("#a9a55e", "#b5a768", "#8f9348"); ST = ("#c6a971", "#d4bb85", "#b3945f", "#a5855a")
    def d(a, rz): return (-sin(rz)*cos(a), cos(rz)*cos(a), sin(a))
    u = (0, -cos(lean), sin(lean)); nn = (0, sin(lean), cos(lean))
    grass = []
    def blade(n, x, s, off, ln, w, c0, c1, rz):
        p = [x, H+u[1]*s+nn[1]*off, u[2]*s+nn[2]*off]
        l1, l2 = ln*.52, ln*.56
        a1 = 180-lean+r.uniform(-5, 6); v = d(a1, rz)
        grass.append(box(f"{n}a", R([p[i]+v[i]*l1/2 for i in range(3)]), [r4(w), r4(l1), .024], c0, cone=.12, round=.2, rotate=R([a1, 0, rz])))
        q = [p[i]+v[i]*(l1-.035) for i in range(3)]
        a2 = 180-lean+r.uniform(12, 30); rz2 = rz+r.uniform(-13, 13); v = d(a2, rz2)
        grass.append(box(f"{n}b", R([q[i]+v[i]*l2/2 for i in range(3)]), [r4(w*.86), r4(l2), .022], c1, cone=.93, rotate=R([a2, 0, rz2])))
    def row(n, s, off, ln, w, pitch, c0, c1, splay=14, shift=0.0):
        m = int(round(2*half/pitch))
        for i in range(m):
            x = -half+2*half*(i+.5)/m+shift+r.uniform(-.02, .02); x = max(-half+.03, min(half-.03, x))
            blade(f"{n}{i}_", x, s+r.uniform(-.03, .05), off+r.uniform(-.014, .014), ln*r.uniform(.75, 1.22), w*r.uniform(.8, 1.15), r.choice(c0), r.choice(c1), r.uniform(-splay, splay))
    row("under", .42, -.045, .76, .062, .070, ST[2:], ST[1:])
    row("low", .34, -.015, .72, .058, .072, MID, ST, 18, .03)
    row("mid", .20, .018, .62, .060, .072, MID, ST, 16)
    row("green", .07, .048, .52, .058, .072, GR, MID+ST[:2], 15, .03)
    row("top", -.01, .075, .40, .060, .078, GR[:2], GR[1:]+MID[:1], 12)
    y, z = H+u[1]*.26, u[2]*.26
    grass.append(box("mat", R([0, y, z-.03]), [r4(2*half-.08), .55, .07], "#83753f", rotate=[180-lean, 0, 0], round=.05))
    y, z = H+u[1]*-.02+nn[1]*.045, u[2]*-.02+nn[2]*.045
    wood = [cyl("pole", R([0, y, z]), .085, 2*half+.12, "#9a7a55", axis="x", round=.16),
            box("check", R([.3, y+.078, z+.025]), [.9, .03, .02], "#5c4530", mode="sub"),
            cyl("tie", R([-.72, y, z]), .097, .075, "#c2a878", axis="x", round=.4), cyl("tie2", R([.72, y, z]), .097, .075, "#c2a878", axis="x", round=.4)]
    low = min(q["at"][1]-q["size"][1]/2*cos(lean-25) for q in grass[:-1])
    for q in grass+wood: q["at"][1] = r4(q["at"][1]-low+.004)
    about = "Mass: a fringe of fresh leaves hanging from a round eave pole: a thin mat under five overlapping rows of pointed leaf blades, each bent so that it droops toward its tip, green at the pole and fading to straw at the ragged points. Pole lashed at two places. Repeats along x."
    return about, tags("roof", ["grass fringe", "palm thatch", "roof edge", "eaves", "grass thatch"], "roof", {"Grass": M("thatch"), "Wood": M("log")}, setting=["home", "farm"]), \
        [L("Grass", grass, .95), L("Wood", wood, .85)]


def arch(n, x, y0, w, h, z0, z1, c, **k):
    rr = w/2
    return grp(n, [bx("b", x-rr, x+rr, y0, y0+h-rr, z0, z1, c), cyl("t", R([x, y0+h-rr, (z0+z1)/2]), rr, r4(z1-z0), c, axis="z")], **k)


@design(A_+"buildings/oven_double")
def oven_double():
    C, CL_, CD, SO = "#c08a5c", "#cd9a6c", "#a36f48", "#2b1b12"
    AR, ARD = "#8d684c", "#6d4f39"
    def dome(n, x, z, y0, rr, h, c):
        pts = [[0, -.05], [rr, -.046]]+[[r4(rr*math.cos(t)), r4(h*math.sin(t))] for t in [math.radians(a) for a in (8, 18, 28, 38, 48, 58, 68, 78, 85)]]+[[0, h]]
        return lathe(n, [x, y0, z], pts, c)
    x1, x2 = -.55, .92
    mud = [grp("base_round", [cyl("drum", [x1, .34, 0], 1.25, .72, C, round=.07), bx("frontcut", -3, 3, -.1, .9, .98, 3, C, mode="sub")]),
           bx("base_sq", .30, 1.66, 0, .80, -.72, .98, C, .06),
           cyl("lip", [x1, .70, 0], 1.25, .12, CL_, round=.35), grp("lipcut", [bx("c", -3, 3, .6, .9, 1.0, 3, C)], mode="sub"),
           bx("lip_sq", .27, 1.69, .72, .84, -.75, 1.01, CL_, .25),
           dome("dome_big", x1, -.04, .70, 1.02, 1.12, C), dome("dome_small", x2, .08, .80, .66, .78, CL_),
           *lumps("lump", 7, [-1.1, -.5, .1], 1.0, 1.4, .80, C, size=(.5, .35), proud=.02, both=False),
           ball("top_lip", [x1, 1.80, -.04], [.42, .12, .42], CD, blend=.03), cyl("top_hole", [x1, 1.87, -.04], .14, .14, SO, round=.3, mode="sub")]
    mouths = [(x1+.02, .80, .52, .58, 1.02), (x2+.02, .92, .46, .52, .80)]
    arches, cuts = [], []
    for i, (x, y, w, h, zf) in enumerate(mouths):
        arches.append(grp(f"ring{i}", [arch("o", x, y-.04, w+.24, h+.17, zf-.45, zf, AR)]))
        arches.append(bx(f"sill{i}", x-w/2-.15, x+w/2+.15, y-.10, y, zf-.30, zf+.06, ARD, .15))
        cuts.append(arch(f"mouth{i}", x, y, w, h, zf-.62, zf+.4, SO, mode="sub"))
    holes = [arch("hole_l", x1+.12, .06, .44, .42, .55, 2, SO, mode="sub"), arch("hole_r", x2+.06, .10, .44, .42, .50, 2, SO, mode="sub")]
    mud += cuts+holes
    joints = [grp(f"j{i}", [box("g", [0, 0, 0], [.022, .2, 1.2], SO)], at=R([x+(w/2+.06)*sin(a), y+h-w/2+(w/2+.06)*cos(a), zf-.2]), rotate=[0, 0, r4(-a)], mode="sub") for i, (x, y, w, h, zf) in enumerate(mouths) for a in (-55, -18, 18, 55)]
    arches += cuts+joints
    cx, cz = 1.02, -.22
    chim = [lathe("flue", [cx, 0, cz], [[0, 1.30], [.23, 1.304], [.17, 1.75], [.135, 2.55], [.135, 2.62], [0, 2.624]], "#b5744a"),
            cyl("rim", [cx, 2.64, cz], .175, .12, "#9a5f3c", round=.3), cyl("bore", [cx, 2.55, cz], .09, .5, SO, mode="sub")]
    about = "Mass: two earth ovens side by side: a big dome on a half round plinth and a small dome on a square plinth with a tall tapering clay chimney. Cut: arched oven mouths, arched fuel holes in both plinths, a round vent in the big dome. Added: arched mouth rings of clay with joints and sills, plinth lips, soft lumps."
    return about, tags("oven", ["clay oven", "bread oven", "mud oven", "outdoor oven", "kiln"], "ground", {"Mud": M("mud", hollow=True), "Clay": M("clay"), "Terracotta": M("terracotta", hollow=True)},
                       sockets={"flame_1": {"for": "fire", "at": R([x1+.02, .82, .62]), "size": .25}, "flame_2": {"for": "fire", "at": R([x2+.02, .94, .50]), "size": .22},
                                "smoke": {"for": "smoke", "at": [cx, 2.70, cz], "size": .18}}, setting=["home", "farm"]), \
        [L("Mud", mud, .96), L("Clay", arches, .9), L("Terracotta", chim, .88)]


@design(A_+"fences/palisade_braced")
def palisade_braced():
    r = random.Random(9); n = 22; p = 3.0/n
    cols = ["#8a6540", "#7b5836", "#98744c", "#80603e"]
    stakes = []
    for i in range(n):
        x = -1.5+p*(i+.5); h = 2.12+.22*i/n+r.uniform(-.09, .09); c = r.choice(cols); z = r.uniform(-.012, .012)
        stakes.append(cyl(f"s{i}", R([x, h/2, z]), p*.49, r4(h), c, round=.06))
        stakes.append(lathe(f"t{i}", R([x, h-.005, z]), [[r4(p*.49), 0], [r4(p*.17), .13], [0, .17]], "#b9976c"))
    rails = [bx("rail_hi", -1.5, 1.5, 1.60, 1.70, .05, .13, "#9a7750", .18), bx("rail_lo", -1.5, 1.5, .42, .52, .05, .13, "#9a7750", .18),
             bx("rail_hib", -1.5, 1.5, 1.60, 1.70, -.12, -.05, "#76563a", .18), bx("rail_lob", -1.5, 1.5, .42, .52, -.12, -.05, "#76563a", .18)]
    braces = []
    for i, x in enumerate((-1.14, -.38, .38, 1.14)):
        braces += [rod(f"br{i}", (x-.02, .0, .72), (x+.02, 1.66, .12), .052, "#94704a"), bx(f"foot{i}", x-.09, x+.05, 0, .09, .62, .80, "#5f442c", .2),
                   bx(f"up{i}", x-.09, x-.02, 0, 1.78, .06, .15, "#7f5e3c", .15), cyl(f"peg{i}", R([x-.01, 1.62, .15]), .032, .12, "#4a3320", axis="z", round=.3),
                   cyl(f"peg2{i}", R([x-.05, .47, .16]), .030, .08, "#4a3320", axis="z", round=.3)]
    braces.append(grp("floor", [bx("c", -3, 3, -1, 0, -2, 2, "#5f442c")], mode="sub"))
    about = "Mass: a 3 m run of 22 round stakes with sharpened tips of uneven height, held by two rails on each face. Added: four leaning braces on the front with upright cleats, foot blocks and pegs. Ends flat at x +-1.5, so copies continue the row."
    return about, tags("fence", ["palisade", "stockade", "wooden wall", "stake wall", "log fence"], "ground", {"Wood": M("log")}, sockets=walls(), setting=["town", "farm"]), \
        [L("Wood", stakes+rails+braces, .85)]


@design(A_+"buildings/shelter_raised_thatch")
def shelter_raised_thatch():
    W0, WD, WL = "#8a6440", "#6a482c", "#a87f52"
    hx, hz, dk = 1.75, 1.15, 1.25
    xs, zs = (-hx, -.58, .58, hx), (-hz, hz)
    g = [bx("deck", -hx-.14, hx+.14, dk-.10, dk, -hz-.14, hz+.14, WL, .05), grp("planks", [box("l", [0, dk, 0], [.022, .06, 2*hz+.4], "#5b3f26")], repeat=lin(15, 1, 1, .245, 0, 0), mode="sub")]
    for j, z in enumerate(zs):
        g.append(cyl(f"beam{j}", [0, dk-.14, z], .085, 2*hx+.34, WD, axis="x", round=.2))
        for i, x in enumerate(xs):
            g.append(cyl(f"post{j}{i}", [x, 1.62 if True else 0, z], .085, 3.24, W0, round=.1))
        for a, b in ((0, 1), (2, 3)):
            g += [rod(f"xa{j}{a}", (xs[a], .10, z), (xs[b], dk-.16, z), .045, WD), rod(f"xb{j}{a}", (xs[a], dk-.16, z), (xs[b], .10, z), .045, WD)]
    for i, x in enumerate((-hx, hx)):
        g += [rod(f"sa{i}", (x, .10, -hz), (x, dk-.16, hz), .045, WD), rod(f"sb{i}", (x, dk-.16, -hz), (x, .10, hz), .045, WD), cyl(f"sbeam{i}", [x, dk-.14, 0], .075, 2*hz+.3, WD, axis="z", round=.2)]
    def rail(n, a, b, z=None, x=None):
        ln = b-a; m = max(2, round(ln/.17)); p = ln/m; mid = (a+b)/2
        if z is not None:
            return grp(n, [cyl("top", [mid, dk+.70, z], .05, ln+.06, WL, axis="x", round=.3), cyl("low", [mid, dk+.16, z], .035, ln, WD, axis="x"),
                           cyl("b", [mid, dk+.36, z], .033, .72, W0, repeat=lin(m-1, 1, 1, p, 0, 0))])
        return grp(n, [cyl("top", [x, dk+.70, mid], .05, ln+.06, WL, axis="z", round=.3), cyl("low", [x, dk+.16, mid], .035, ln, WD, axis="z"),
                       cyl("b", [x, dk+.36, mid], .033, .72, W0, repeat=lin(1, 1, m-1, 0, 0, p))])
    g += [rail("back", -hx, hx, z=-hz), rail("fl", -hx, -.45, z=hz), rail("fr", .45, hx, z=hz), rail("sl", -hz, hz, x=-hx), rail("sr", -hz, hz, x=hx)]
    # stair
    z0, z1 = hz+.10, hz+1.02
    for s in (-.40, .40):
        g.append(rod(f"string{s}", (s, .03, z1), (s, dk-.03, z0), .055, WD))
    for k in range(1, 6):
        t = k/5.6; g.append(bx(f"tread{k}", -.45, .45, dk*t-.04, dk*t+.025, z1+(z0-z1)*t-.09, z1+(z0-z1)*t+.09, WL, .2))
    for j, z in enumerate(zs): g.append(cyl(f"plate{j}", [0, 3.20, z], .085, 2*hx+.5, WD, axis="x", round=.2))
    g.append(cyl("tiebeam", [-hx, 3.2, 0], .06, 2*hz, WD, axis="z", repeat=lin(3, 1, 1, hx, 0, 0)) if False else grp("ties", [cyl("t", [0, 3.2, 0], .06, 2*hz, WD, axis="z")], repeat=lin(3, 1, 1, hx, 0, 0)))
    half, A, sl, H = 2.22, 40, 2.20, 4.50
    tiers = ((1.56, sl, .02), (1.08, 1.76, .07), (.60, 1.28, .12), (.10, .82, .17))
    pal = {"#c6a45f": "#a98f62", "#b48f4c": "#93794f", "#d5b976": "#bea577", "#8f7240": "#766040", "#a8874a": "#8f764c", "#9c7c42": "#857049", "#b3924f": "#98805a"}
    def slope(n, s):
        kids = [shag(f"{n}{i}", half, a, b, y, i) for i, (a, b, y) in enumerate(tiers)]
        return tint(grp(n, kids if s > 0 else [grp("turned", kids, rotate=[0, 180, 0])], at=[0, H, 0], rotate=[s*A, 0, 0]), pal)
    th = [slope("front", 1), slope("back", -1), cyl("ridge", [0, H+.17, 0], .17, 2*half-.04, "#93794f", axis="x", round=.4)]
    for i, x in enumerate((-1.85, -1.1, -.35, .4, 1.15, 1.9)):
        g += [rod(f"ha{i}", (x, H+.02, .24), (x+.03, H+.52, -.16), .035, WD), rod(f"hb{i}", (x, H+.02, -.24), (x-.03, H+.52, .16), .035, WD)]
    run = (H-3.18)/math.tan(math.radians(A))
    for i, x in enumerate((-hx, 0, hx)):
        g += [rod(f"rf{i}", (x, 3.10, hz+.22), (x, H+.04, -.05), .065, WD), rod(f"rb{i}", (x, 3.10, -hz-.22), (x, H+.04, .05), .065, WD), cyl(f"king{i}", [x, 3.75, 0], .055, 1.1, W0)]
    about = "Mass: a platform of planks on round posts 1.25 m up, braced with crosses, under a steep thatch gable roof on the same posts. Added: a railing of round balusters with a gap for the open stair of round strings and treads, wall plates, rafters, crossed sticks on the ridge, four ragged tiers of thatch on each slope."
    return about, tags("shelter", ["raised hut", "stilt pavilion", "thatched platform", "lookout hut", "gazebo"], "ground", {"Wood": M("log"), "Thatch": {"material": "thatch", "hollow": True}}, setting=["home", "farm"]), \
        [L("Wood", g, .85), L("Thatch", th, .97)]


@design(A_+"buildings/courtyard_round")
def courtyard_round():
    C, CL_, CD, DK = "#b98453", "#c99863", "#9a6a40", "#7a5030"
    RO, RI, H = 2.90, 2.60, 2.05
    def ring(n, y0, y1, ro, ri, c, rd=0): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=rd), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.3, c, mode="sub")])
    mud = [ring("wall", 0, H, RO, RI, C), ring("plinth", 0, .30, RO+.07, RI-.05, CD, .05), ring("coping", H-.03, H+.15, RO+.07, RI-.07, CL_, .12),
           ring("band_hi", H-.34, H-.27, RO+.035, RO-.1, CL_), ring("band_lo", .50, .57, RO+.035, RO-.1, CL_),
           cyl("floor", [0, .025, 0], RI+.05, .05, "#c2925f")]
    relief = []
    for i in range(14):
        a = -180+360/14*(i+.5)
        if abs(a) < 22: continue
        k = []
        if i % 2:
            for j, (x, rz) in enumerate(((-.39, 45), (-.13, -45), (.13, 45), (.39, -45))):
                k += [box(f"za{j}", [x, 1.20, RO], [.38, .085, .09], CL_, rotate=[0, 0, rz]), box(f"zb{j}", [x, .90, RO], [.38, .075, .085], DK, rotate=[0, 0, rz])]
        else:
            for j, x in enumerate((-.28, .28)):
                k += [grp(f"d{j}", [box("o", [0, 0, 0], [.36, .36, .09], CL_, rotate=[0, 0, 45]), box("i", [0, 0, 0], [.21, .21, .5], DK, rotate=[0, 0, 45], mode="sub")], at=[x, 1.10, RO]),
                      box(f"c{j}", [x, 1.10, RO], [.10, .10, .09], CL_, rotate=[0, 0, 45])]
        relief.append(grp(f"rel{i}", k, rotate=[0, r4(a), 0]))
    mud += relief
    mud += [bx("open", -.55, .55, -.1, 1.78, 2.0, 3.4, C, mode="sub")]
    mud += [grp("jambs", [bx(f"q{k}", .53-(.02 if k % 2 else 0), .85+(.03 if k % 2 else 0), k*.34, k*.34+.32, 2.52, 3.06+(.02 if k % 2 else 0), (CL_, C)[k % 2], .08) for k in range(6)]+[bx("core", .55, .82, 0, 2.02, 2.55, 3.02, DK)], mirror="x"),
            bx("lintel", -.90, .90, 1.78, 2.12, 2.48, 3.10, CL_, .07), bx("lintel_top", -.84, .84, 2.10, 2.24, 2.52, 3.06, C, .2),
            bx("doorcut", -.53, .53, .05, 1.78, 2.2, 3.5, C, mode="sub"), bx("step", -.55, .55, 0, .10, 2.5, 3.08, CD, .2)]
    wood, th = [], []
    for i in range(16):
        a = -180+360/16*(i+.5)
        if abs(a) < 18: continue
        wood.append(grp(f"p{i}", [cyl("post", [0, .80, 2.02], .07, 1.62, "#8a6440", round=.1), box("cap", [0, 1.57, 2.02], [.26, .10, .14], "#6a482c", round=.2),
                                   rod("strut", (0, 1.62, 2.0), (0, 2.0, 2.62), .05, "#6a482c")], rotate=[0, r4(a), 0]))
    wood.append(grp("beam", [cyl("o", [0, 1.66, 0], 2.09, .11, "#6a482c"), cyl("i", [0, 1.66, 0], 1.95, .4, "#6a482c", mode="sub"), bx("gap", -.6, .6, 1, 2.5, 1.2, 3, "#6a482c", mode="sub")]))
    roof = [lathe("t", [0, 0, 0], [[1.82, 1.66], [1.98, 1.67], [2.66, 1.93], [2.66, 2.02], [1.84, 1.77], [1.82, 1.72]], "#b59a66")]
    for i in range(90):
        a = i*4+1
        if abs((a+180) % 360-180) < 17: continue
        roof.append(grp(f"s{i}", [rod("s", (0, 2.02, 2.60), (0, 1.66+(.04 if i % 3 else 0), 1.76+.05*(i % 2)), .036, ("#c9ae76", "#a58a58", "#bba06c")[i % 3], round=.6)], rotate=[0, a, 0]))
    roof.append(grp("gap", [bx("g", -.62, .62, 1, 2.5, 1.2, 3, "#a58a58")], mode="sub"))
    about = "Mass: a ring wall of earth 6 m across with a plinth, a coping and two bands. Cut: one doorway. Added: a door frame of jamb blocks and a deep lintel, raised zigzags and diamonds in turns round the outside, and inside a narrow lean-to of thatch on forked posts, open at the door."
    return about, tags("courtyard", ["round enclosure", "compound wall", "walled court", "kraal", "village yard"], "ground", {"Mud": M("mud", hollow=True), "Wood": M("log"), "Thatch": {"material": "thatch"}}, **SAHEL), \
        [L("Mud", mud, .96), L("Wood", wood, .85), L("Thatch", roof, .97)]


@design(A_+"buildings/house_courtyard_af")
def house_courtyard_af():
    C, CL_, CD, DK = "#bd8c5c", "#cc9d6b", "#a1744a", "#2e1e13"
    ST = "#9d7a57"
    mud, wood, stone = [], [], []
    def block(n, x0, x1, z0, z1, h, par=.28, c=C):
        mud.append(bx(n, x0, x1, 0, h, z0, z1, c, .02))
        mud.append(grp(n+"_par", [bx("o", x0-.06, x1+.06, h-.10, h+par, z0-.06, z1+.06, CL_, .03), bx("i", x0+.18, x1-.18, h, h+1, z0+.18, z1-.18, C, mode="sub")]))
    def footing(n, x0, x1, z0, z1):
        stone.append(bx(n, x0-.07, x1+.07, 0, .34, z0-.07, z1+.07, ST, .04))
    # back wing with arcade and gallery
    block("back", -3.0, 3.0, -4.0, -1.5, 2.75, par=.05)
    footing("fb", -3.0, 3.0, -4.0, -2.2)
    block("tower_back", -.85, .85, -4.05, -2.55, 4.55)
    for s, x0, x1 in (("l", -4.45, -2.45), ("r", 2.45, 4.45)):
        block("tower_"+s, x0, x1, -3.0, -.45, 4.25)
        footing("f"+s, x0, x1, -3.0, -.45)
    cuts = []
    for i, x in enumerate((-1.8, -.6, .6, 1.8)):
        cuts.append(arch(f"arc{i}", x, .05, .92, 2.05, -2.35, -1.0, DK, mode="sub"))
    for x in (-3.95, -2.95, 2.95, 3.95):
        for k, y in enumerate((3.05,)):
            cuts.append(bx(f"win{x}", x-.17, x+.17, y, y+.56, -.75, 0, DK, .1, mode="sub"))
        mud.append(bx(f"sill{x}", x-.25, x+.25, 2.96, 3.05, -.55, -.37, CL_, .15))
    for i, (x, z) in enumerate(((-4.45, -2.2), (-4.45, -1.2), (4.45, -2.2), (4.45, -1.2))):
        cuts.append(bx(f"swin{i}", x-.25, x+.25, 3.05, 3.61, z-.17, z+.17, DK, .1, mode="sub"))
    cuts.append(bx("win_b", -.2, .2, 3.4, 3.95, -2.9, -2.3, DK, .1, mode="sub"))
    for x in (-3.45, 3.45): cuts.append(arch(f"towerdoor{x}", x, .05, .8, 1.9, -.75, 0, DK, mode="sub"))
    # court walls and gates
    def lowwall(n, x0, x1, z0, z1, h=1.25):
        mud.append(bx(n, x0, x1, 0, h, z0, z1, C, .03)); mud.append(bx(n+"c", x0-.05, x1+.05, h-.05, h+.09, z0-.05, z1+.05, CL_, .3))
        footing("f"+n, x0, x1, z0, z1)
    lowwall("front_mid", -2.2, 1.7, 3.55, 3.9)
    lowwall("front_r", 3.35, 4.4, 1.9, 2.25, 1.5)
    lowwall("side_r", 4.05, 4.4, -.6, 2.25, 1.5)
    lowwall("side_l", -4.4, -4.05, -.6, 1.3, 1.5)
    lowwall("front_l", -4.4, -3.3, 1.0, 1.35, 1.5)
    lowwall("link_l", -2.55, -2.2, 2.6, 3.9, 1.25)
    lowwall("link_r", 1.7, 2.05, 2.25, 3.9, 1.25)
    for n, x0, x1, z in (("gl", -3.45, -2.25, 1.6), ("gr", 1.75, 3.45, 2.5)):
        mx = (x0+x1)/2
        mud += [bx(n, x0, x1, 0, 2.3, z-.55, z, C, .03), bx(n+"top", x0-.09, x1+.09, 2.25, 2.55, z-.62, z+.07, CL_, .08)]
        cuts.append(bx(n+"door", mx-.40, mx+.40, .12, 1.95, z-1, z+.5, DK, mode="sub"))
        mud.append(grp(n+"frame", [bx("o", mx-.52, mx+.52, 0, 2.07, z-.05, z+.05, CD, .03), bx("i", mx-.40, mx+.40, -1, 1.95, z-1, z+1, CD, mode="sub")]))
        wood += [bx(n+"leaf", mx-.44, mx+.44, .10, 1.99, z-.34, z-.26, "#6e4a2c"), grp(n+"boards", [box("g", [mx, 1.05, z-.26], [.025, 1.9, .03], DK)], repeat=lin(3, 1, 1, .2, 0, 0), mode="sub")]
        stone += [bx(n+"step", mx-.65, mx+.65, 0, .13, z-.1, z+.42, ST, .1), bx(n+"step2", mx-.80, mx+.80, 0, .07, z-.1, z+.66, ST, .1)]
    mud += [bx("floor", -4.3, 4.3, 0, .10, -1.7, 3.6, "#b08458"), bx("dais", -1.5, 1.0, 0, .24, .6, 2.6, CL_, .08),
            bx("dstep", -1.2, .7, 0, .16, 2.55, 2.9, C, .1)]
    mud += cuts
    stone += cuts+[grp("joints", [box("g", [0, .17, 0], [.03, .5, 12], DK)], repeat=lin(20, 1, 1, .47, 0, 0), mode="seam", blend=.02)]
    # gallery railing, column bases and capitals
    for x in (-2.4, -1.2, 0, 1.2, 2.4):
        mud += [bx(f"cap{x}", x-.22, x+.22, 1.52, 1.68, -1.6, -1.40, CL_, .2), bx(f"base{x}", x-.21, x+.21, 0, .30, -1.6, -1.41, CL_, .15)]
    wood += [bx("floorbeam", -2.5, 2.5, 2.70, 2.84, -1.58, -1.34, "#8a6440", .1), bx("rail", -2.5, 2.5, 3.46, 3.56, -1.55, -1.43, "#b08a5c", .2),
             cyl("bal", [0, 3.14, -1.49], .042, .66, "#9a744a", repeat=lin(26, 1, 1, .185, 0, 0)), cyl("newel", [0, 3.18, -1.49], .075, .76, "#8a6440", round=.2, repeat=lin(5, 1, 1, 1.2, 0, 0))]
    wood += [grp(f"beamends{i}", [cyl("v", [0, y, z], .055, .3, "#6e4a2c", axis="z", round=.15)], at=[x, 0, 0], repeat=lin(4, 1, 1, .42, 0, 0)) for i, (x, y, z) in enumerate(((-3.45, 3.95, -.42), (3.45, 3.95, -.42)))]
    wood += [bx(f"lin{x}", x-.24, x+.24, 3.61, 3.70, -.52, -.38, "#6e4a2c", .15) for x in (-3.95, -2.95, 2.95, 3.95)]
    about = "Mass: an earth house round a court: an arcaded back wing with a gallery, a small tower behind it and a tower at each side, low court walls with two gatehouses and steps. Cut: arches, small windows, doorways. Added: parapets, stone footing with joints, wooden railing, beam ends, lintels, plank doors, a dais in the court."
    return about, tags("house", ["courtyard house", "mud house", "compound", "adobe house", "desert house"], "ground", {"Mud": M("mud", hollow=True), "Stone": M("sandstone", hollow=True), "Wood": M("log")}, **SAHEL), \
        [L("Mud", mud, .95), L("Stone", stone, .9), L("Wood", wood, .85)]


# ================================================================ Maori panels
MRED, MRED_D, CREAM = "#8e3a28", "#5e2418", "#e4d5b4"


@design(MW+"walls/panel_plain_border")
def panel_plain_border():
    hw, H, bw = .55, 2.20, .25
    body = [bx("board", -hw, hw, 0, H, -.06, .06, MRED), grp("sunk", [bx("s", -hw+bw, hw-bw, bw, H-bw, .03, 1, "#a4412c")], mode="sub", mirror="z"),
            grp("grain", [box("g", [0, H/2, 0], [.012, H-2*bw-.1, .075], MRED_D)], repeat=lin(5, 1, 1, .095, 0, 0), mode="sub"),
            grp("lip", [bx("o", -hw+bw-.035, hw-bw+.035, bw-.035, H-bw+.035, -.08, .08, "#6b2a1c"), bx("i", -hw+bw, hw-bw, bw, H-bw, -1, 1, "#6b2a1c", mode="sub")]),
            grp("outer", [bx("o", -hw, hw, 0, H, -.08, .08, "#6b2a1c"), bx("i", -hw+.03, hw-.03, .03, H-.03, -1, 1, "#6b2a1c", mode="sub")])]
    def motif(n, x, y):
        return grp(n, [grp("ring", [box("o", [0, 0, 0], [.170, .170, .03], CREAM, rotate=[0, 0, 45]), box("i", [0, 0, 0], [.106, .106, .2], CREAM, rotate=[0, 0, 45], mode="sub")]),
                       box("dot", [0, 0, 0], [.046, .046, .03], CREAM, rotate=[0, 0, 45])], at=R([x, y, .064]))
    paint = []
    xs, p = hw-.14, (H-.28)/8
    for j in range(9): paint += [motif(f"l{j}", -xs, .14+p*j), motif(f"r{j}", xs, .14+p*j)]
    for i, x in enumerate((-xs+.273, xs-.273)): paint += [motif(f"b{i}", x, .14), motif(f"t{i}", x, H-.14)]
    def half(n, x, y, rz): return grp(n, [box("a", [-.042, 0, 0], [.125, .032, .03], CREAM, rotate=[0, 0, 45]), box("b", [.042, 0, 0], [.125, .032, .03], CREAM, rotate=[0, 0, -45])], at=R([x, y, .064]), rotate=[0, 0, rz])
    for j in range(8):
        y = .14+p*(j+.5)
        for s, x in ((-1, -xs), (1, xs)):
            paint += [half(f"ci{s}{j}", x-s*.062, y, -90*s), half(f"co{s}{j}", x+s*.062, y, 90*s)]
    paint = [grp("face", paint, mirror="z")]
    about = "Mass: a flat timber slab 1.1 wide and 2.2 high. Cut: the plain field sunk on both faces with fine grooves. Added: a raised lip round the field and round the edge, a border of nested painted diamonds and notch points on both faces. Ends flat, sockets at both."
    return about, tags("wall", ["carved panel", "wall panel", "painted board", "meeting house panel"], "ground", {"Wood": M("lumber", finish=["carved", "painted"]), "Wood_pattern": M("lumber", finish=["painted"])}, sockets=walls(hw), setting=["town"]), \
        [L("Wood", body, .7), L("Wood_pattern", paint, .65)]


TK = {"c": ("Reed_cream", "#d9bd86"), "k": ("Reed_black", "#3a2b24"), "r": ("Reed_red", "#963827"), "y": ("Reed_yellow", "#c79a45")}
def tukutuku(pattern, bg, about, aka):
    hw, H, pw = .75, 1.60, .10
    n = 29; x0, y0 = -(hw-pw), .05; cw = 2*(hw-pw)/n; rh = (1.55-y0)/n
    runs = {k: [] for k in TK}
    for j in range(n):
        i = 0
        while i < n:
            c = pattern(i, j, i-n//2); k = i
            while k+1 < n and pattern(k+1, j, k+1-n//2) == c: k += 1
            if c != bg: runs[c].append(bx(f"s{i}_{j}", x0+i*cw, x0+(k+1)*cw, y0+j*rh+.005, y0+(j+1)*rh-.005, .012, .048, TK[c][1]))
            i = k+1
    def vgroove(c, depth, w): return grp("stitches", [box("g", [0, .80, depth], [w, 1.52, .02], c)], repeat=lin(n-1, 1, 1, cw, 0, 0))
    layers = []
    used = []
    for key, (name, col) in TK.items():
        shade = {"c": "#a58a5c", "k": "#1f1612", "r": "#5e2016", "y": "#8a6628"}[key]
        if key == bg:
            sh = [bx("mat", x0-.02, -x0+.02, y0-.02, 1.57, -.032, .032, col),
                  grp("rows", [box("g", [0, 0, .036], [1.34, .012, .02], shade)], at=[0, .80, 0], repeat=lin(1, n-1, 1, 0, rh, 0), mode="sub"),
                  grp("rows_b", [box("g", [0, 0, -.036], [1.34, .012, .02], shade)], at=[0, .80, 0], repeat=lin(1, n-1, 1, 0, rh, 0), mode="sub"),
                  {**vgroove(shade, .036, .007), "mode": "sub"}, {**vgroove(shade, -.036, .007), "mode": "sub"}]
        elif runs[key]:
            sh = [grp("faces", [grp("run", runs[key]+[{**vgroove(shade, .052, .008), "mode": "sub"}])], mirror="z")]
        else: continue
        used.append(name); layers.append(L(name, sh, .88))
    WD, W0, WL = "#4d2e1c", "#8a5a34", "#a87447"
    post = [grp("posts", [bx("p", hw-pw, hw, 0, 1.66, -.075, .075, W0, .06), bx("face", hw-pw+.025, hw-.025, .06, 1.60, .06, .09, WL, .2), bx("faceb", hw-pw+.025, hw-.025, .06, 1.60, -.09, -.06, WL, .2),
                          *[bx(f"nick{k}", hw-pw-.05, hw+.05, y, y+.018, .062, .2, WD, mode="sub") for k, y in enumerate((.74, .80, 1.46))],
                          *[bx(f"nickb{k}", hw-pw-.05, hw+.05, y, y+.018, -.2, -.062, WD, mode="sub") for k, y in enumerate((.74, .80, 1.46))]], mirror="x"),
            bx("foot", -hw+pw-.01, hw-pw+.01, 0, .07, -.05, .05, WD, .15), bx("head", -hw+pw-.01, hw-pw+.01, 1.54, 1.60, -.05, .05, WD, .15)]
    layers = [L("Wood", post, .65)]+layers
    lm = {"Wood": M("lumber")}
    for nm in used: lm[nm] = M("reed", finish=["painted"])
    return about, tags("wall", aka+["tukutuku panel", "lattice panel", "woven wall panel"], "ground", lm, sockets=walls(hw), setting=["town"]), layers


@design(MW+"walls/panel_tukutuku_steps")
def panel_tukutuku_steps():
    def pat(i, j, k):
        f = (abs((k+9) % 18-9)//3)*3
        v = (j+f) % 14
        return "k" if v < 3 else "r" if 7 <= v < 10 else "c"
    return tukutuku(pat, "c", "Mass: a woven lattice panel between two notched posts with a foot and head rail. Cut: lath rows and stitch gaps over the whole weave. Added: raised stitch blocks in stair bands, black and red in turns (poutama). Both faces alike.", ["stairway pattern", "poutama"])


@design(MW+"walls/panel_tukutuku_zigzag")
def panel_tukutuku_zigzag():
    def pat(i, j, k):
        if k == 0: return "y"
        g = abs((j+3) % 14-7)-3
        d = abs(k)-g*.9
        d = int(math.floor(d+.5))
        return "c" if d in (4, 5) else "y" if d in (8, 9) else "c" if d in (12, 13) else "r" if d in (1,) else "k"
    return tukutuku(pat, "k", "Mass: a woven lattice panel between two notched posts with a foot and head rail. Cut: lath rows and stitch gaps. Added: raised stitches in upright zigzag bands of cream, yellow and red on dark, mirrored about a middle stripe. Both faces alike.", ["zigzag pattern"])


@design(MW+"walls/panel_tukutuku_diamond")
def panel_tukutuku_diamond():
    def pat(i, j, k):
        c = 7 if j < 14.5 else 21
        dy = abs(j-c); ax = abs(k)
        if j == 14 and ax > 6: return "k" if (i+j) % 2 else "c"
        d = ax*.75+dy
        if d <= 1.6: return "r"
        if d <= 3.2: return "c"
        if d <= 7.2: return "k"
        if (dy <= 0 and ax <= 13) or (ax in (11, 12) and dy <= 2): return "k"
        if d <= 9.2: return "y"
        if d >= 12: return "k" if (i+j) % 2 else "c"
        return "c"
    return tukutuku(pat, "c", "Mass: a woven lattice panel between two notched posts with a foot and head rail. Cut: lath rows and stitch gaps. Added: two flounder diamonds (patiki) in black, cream and red with a yellow rim and tail bars, checked corners. Both faces alike.", ["flounder pattern", "patiki", "diamond pattern"])


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh16/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True)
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
