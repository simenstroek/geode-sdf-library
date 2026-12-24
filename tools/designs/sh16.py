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
    GR = ("#6f7f36", "#83913f", "#97a04c"); MID = ("#a9a55e", "#b5a768", "#8f9348"); ST = ("#d8bc84", "#e6cf9b", "#c4a672", "#b69769")
    u = (0, -cos(lean), sin(lean)); nn = (0, sin(lean), cos(lean))
    grass = []
    def blade(n, x, s, off, ln, w, c0, c1, yaw):
        p = [x, H+u[1]*s+nn[1]*off, u[2]*s+nn[2]*off]
        pts, a = [p], lean+r.uniform(-4, 7)
        for k, f in enumerate((.34, .34, .32)):
            v = (sin(yaw), -cos(a), sin(a)*cos(yaw))
            pts.append([pts[-1][i]+v[i]*ln*f for i in range(3)])
            a -= r.uniform(9, 20); yaw += r.uniform(-6, 6)
        rr = (.012, w, w*.72, .010)
        grass.append(spl(f"{n}a", [(*R(q), r4(t)) for q, t in zip(pts[:3], (rr[0], rr[1], rr[2]))], c0))
        grass.append(spl(f"{n}b", [(*R(q), r4(t)) for q, t in zip(pts[2:], (rr[2], rr[3]))], c1))
    def row(n, s, off, ln, w, pitch, c0, c1, splay=18, shift=0.0):
        m = int(round(2*half/pitch))
        for i in range(m):
            x = -half+2*half*(i+.5)/m+shift+r.uniform(-.02, .02); x = max(-half+.03, min(half-.03, x))
            blade(f"{n}{i}_", x, s+r.uniform(-.03, .05), off+r.uniform(-.012, .012), ln*r.uniform(.7, 1.28), w*r.uniform(.85, 1.15), r.choice(c0), r.choice(c1), r.uniform(-splay, splay))
    row("under", .40, -.035, .78, .022, .064, ST[2:], ST[1:], 22)
    row("low", .30, -.008, .74, .023, .064, MID, ST, 24, .03)
    row("mid", .17, .018, .64, .024, .062, MID+GR[1:2], ST, 20)
    row("green", .05, .045, .54, .025, .060, GR, MID+ST[:2], 18, .03)
    row("top", -.01, .070, .40, .026, .062, GR[:2], GR[1:]+MID[:1], 14)
    y, z = H+u[1]*.26, u[2]*.26
    grass.append(box("mat", R([0, y, z-.03]), [r4(2*half-.08), .55, .07], "#83753f", rotate=[180-lean, 0, 0], round=.05))
    y, z = H+u[1]*-.02+nn[1]*.045, u[2]*-.02+nn[2]*.045
    wood = [cyl("pole", R([0, y, z]), .085, 2*half+.12, "#9a7a55", axis="x", round=.16),
            box("check", R([.3, y+.078, z+.025]), [.9, .03, .02], "#5c4530", mode="sub"),
            cyl("tie", R([-.72, y, z]), .097, .075, "#c2a878", axis="x", round=.4), cyl("tie2", R([.72, y, z]), .097, .075, "#c2a878", axis="x", round=.4)]
    low = min(p[1]-p[3] for q in grass if "points" in q for p in q["points"])
    for q in grass+wood:
        if "points" in q:
            for p in q["points"]: p[1] = r4(p[1]-low+.004)
        else: q["at"][1] = r4(q["at"][1]-low+.004)
    about = "Mass: a fringe of fresh leaves hanging from a round eave pole: a thin mat under five overlapping rows of pointed leaf blades, each bent so that it droops toward its tip, green at the pole and fading to straw at the ragged points. Pole lashed at two places. Repeats along x."
    return about, tags("roof", ["grass fringe", "palm thatch", "roof edge", "eaves", "grass thatch"], "roof", {"Grass": M("thatch"), "Wood": M("log")}, setting=["home", "farm"]), \
        [L("Grass", grass, .95), L("Wood", wood, .85)]


def arch(n, x, y0, w, h, z0, z1, c, **k):
    rr = w/2
    return grp(n, [bx("b", x-rr, x+rr, y0, y0+h-rr, z0, z1, c), cyl("t", R([x, y0+h-rr, (z0+z1)/2]), rr, r4(z1-z0), c, axis="z")], **k)


@design(A_+"buildings/oven_double")
def oven_double():
    C, CL_, CD, SO = "#d4a070", "#ddad7e", "#b98458", "#2b1b12"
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
    C, CL_, CD, DK = "#c5905e", "#dcae78", "#a57446", "#6e4426"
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
        for q in k:
            for w in [q, *q.get("children", [])]:
                if "children" not in w:
                    w["size"] = [r4(w["size"][0]*1.25), r4(w["size"][1]*1.25), w["size"][2]]; w["at"] = [r4(w["at"][0]*(1.25 if "children" not in q else 1)), w["at"][1], w["at"][2]]
            q["at"] = [r4(q["at"][0]*1.25), r4(1.08+(q["at"][1]-1.08)*1.6), q["at"][2]]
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
    roof = [lathe("t", [0, 0, 0], [[0, 1.66], [1.90, 1.661], [2.66, 1.93], [2.66, 2.02], [0, 2.021]], "#b59a66"),
            lathe("dish", [0, 0, 0], [[0, 1.735], [1.80, 1.736], [2.66, 2.015], [2.66, 2.10], [0, 2.101]], "#b59a66", mode="sub"),
            cyl("hole", [0, 1.8, 0], 1.83, .8, "#b59a66", mode="sub")]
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
    C, CL_, CD, DK = "#cd9c6a", "#dcb07e", "#b08054", "#2e1e13"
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
    mud += [bx("floor", -4.2, 4.2, 0, .10, -1.7, 1.2, "#b08458"), bx("floor2", -2.4, 1.9, 0, .10, 1.0, 3.6, "#b08458"), bx("dais", -1.5, 1.0, 0, .24, .6, 2.6, CL_, .08),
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
        f = (abs((k+10) % 20-10)//2)*2
        v = (j+f) % 10
        return "k" if v < 3 else "r" if 5 <= v < 8 else "c"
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


# ================================================================ PART 2: Maori carved parts
from he02 import W, WD, WM, spiral, smooth, scaled
from he05 import WL, C1, C2, C3, TAG_EYE, coil, ridge, boss
from he15 import koru
from he18 import CARVED, small_face, post_v
from ma02 import S2
from sdfkit import horn
RP = M("rope"); ROPEC = "#b0905c"
EYE_W = "#dfe8e4"


def flat(n, pts, z, c=WL): return ridge(n, [(x, y, z, t) for x, y, t in pts], z, c)
def band(n, pts, z, r, notch=True, c=WL):
    """A straight or bent ridge with slanting notches down it."""
    P = [(x, y, z, r) for x, y in pts]
    return ridge(n, P, z, c, notch=(0, len(P)) if notch else ())
def big_double(n, x, y, r, t, z, hand=1, a0=0):
    """A bold double spiral: two strands wound together, a groove between."""
    out = []
    for i in range(2):
        out += ridge(f"{n}{i}", coil(x, y, r, r*.14, 1.55, a0+180*i, hand, t, t*.72, z, per=12), z, line=())
    return out + [boss(f"{n}c", x, y, z-.006, r*.19, t*1.6)]


@design(MW+"roofs/bargeboard_single")
def bargeboard_single():
    Ln, BW, D = 2.90, .56, .12; zf = D/2-.028; z = zf+.005
    rel = []
    rel += big_double("a", .34, 0, .228, .037, z, 1, 30) + big_double("b", 1.46, 0, .232, .038, z, 1, 200)
    for i, x in enumerate((.66, .93, 1.14, 1.80, 2.02, 2.25)):
        rel.append(boss(f"knob{i}", x, (.12, -.13, -.19, -.14, .02, .17)[i], zf, .048, .09))
    for q in (-1, 1):
        rel += band(f"rim{q}", [(.05, q*.253), (Ln-.05, q*.253)], zf-.004, .020, False)
    for i, (x0, x1) in enumerate(((.60, .90), (.80, 1.10), (1.00, 1.28))):
        rel += band(f"d{i}", [(x0, -.215), ((x0+x1)/2+.035, -.01), (x1, .215)], z, .040, i != 1)
    for i, (x0, x1) in enumerate(((1.72, 1.98), (1.93, 2.19))):
        rel += band(f"e{i}", [(x0, -.215), ((x0+x1)/2-.035, .01), (x1, .215)], z, .040, i == 0)
    rel += S2("s", 2.33, -.07, 2.66, .08, .115, .026, z, hand=1, a0=90, line=False)
    for i, (x, y, a, h) in enumerate(((.66, .14, 250, 1), (1.17, -.14, 70, 1), (1.77, .145, 270, -1), (2.20, -.145, 90, -1), (2.52, -.15, 0, 1), (2.46, .17, 180, 1))):
        rel += flat(f"k{i}", koru(x, y, .085, 1.3, a, h, .024, .017), z)
    board = [box("plank", [Ln/2, 0, 0], [Ln, BW, D], W, round=.02), box("field", [Ln/2, 0, D/2], [Ln-.05, BW-.09, .06], WM, mode="sub"), *rel]
    A = 35.0
    g = grp("turned", board, rotate=[0, 0, A])
    xr = Ln*cos(A)-.10
    body = [grp("Board", [g, box("plumb", [xr-5, 0, 0], [10, 20, 2], W, mode="intersect")], at=[r4(-xr/2), r4(BW/2*cos(A)), 0])]
    about = "Mass: one sloping bargeboard, its foot sawn square and its head plumb. Cut: a sunk carving field inside a rim. Added: two large double spirals, notched slanting ridges between them, small curls in the gaps and an S pair toward the head."
    return about, tags("bargeboard", ["carved bargeboard", "maihi", "gable board", "carved board"], "roof", {"Wood": CARVED}, setting=["town"]), [L("Wood", body, .62)]


def carved_head(n, f, at):
    fw, fe = small_face(n, f, at)
    return fw, fe


@design(MW+"doors/sill_heads")
def sill_heads():
    z = .10
    wood = [box("sill", [0, .29, 0], [1.60, .30, .15], W, round=.04), box("field", [0, .29, .075], [1.40, .21, .05], WM, mode="sub")]
    eyes = []
    rel = []
    zz = .052
    for s in (-1, 1):
        rel += S2(f"s{s}", s*.56, .28, s*.24, .30, .075, .020, zz, hand=s, a0=90, line=False)
        rel += flat(f"ka{s}", koru(s*.40, .345, .040, 1.2, 270, s, .014, .012), zz) + flat(f"kb{s}", koru(s*.40, .232, .040, 1.2, 90, -s, .014, .012), zz)
    for i, rz in enumerate((45, -45)):
        rel += [box(f"lat{i}{j}", [0, .29, zz-.004], [.24, .030, .030], WL, round=.2, rotate=[0, 0, rz]) for j in range(1)]
    rel += [box("lat_sq", [0, .29, zz-.008], [.13, .13, .028], WL, rotate=[0, 0, 45]), box("lat_in", [0, .29, zz], [.065, .065, .1], WD, rotate=[0, 0, 45], mode="sub")]
    wood += rel
    for s in (-1, 1):
        x = s*.84
        wood += [box(f"block{s}", [x, .34, -.005], [.40, .68, .19], W, round=.06),
                 box(f"gr{s}", [x, .09, .09], [.03, .2, .05], WD, mode="sub"), box(f"top{s}", [x, .655, .09], [.5, .022, .05], WD, mode="sub")]
        fw, fe = small_face(f"head{s}", .56, [x, .095, .085])
        wood.append(fw); eyes.append(fe)
        for q in (-1, 1):
            wood.append(spl(f"crest{s}{q}", [(x+q*.02, .58, .10, .016), (x+q*.06, .66, .10, .018), (x+q*.13, .65, .095, .012)], WL))
    about = "Mass: a long sill plank between two upright head blocks. Cut: a sunk carving field. Added: S spirals and curls running to a small lattice in the middle, and on each block a face with slanted brows, paua eyes, open mouth and tongue."
    return about, tags("threshold", ["carved sill", "door sill with heads", "paepae", "carved beam"], "ground", {"Wood": CARVED, "Shell": TAG_EYE}, setting=["town"]), [L("Wood", wood, .62), L("Shell", eyes, .25)]


@design(MW+"doors/door_sliding_figure")
def door_sliding_figure():
    jx, jw, top = .50, .15, 1.66
    wood = [box("jamb", [jx, top/2+.04, 0], [jw, top-.04, .33], W, round=.03, mirror="x"),
            box("jamb_line", [jx, .9, .165], [.022, 1.5, .03], WD, mode="sub", mirror="x"),
            box("lintel", [0, top+.07, 0], [1.72, .14, .38], W, round=.08), box("lintel_line", [0, top+.015, .08], [1.14, .022, .38], WD, mode="sub"),
            box("sill", [0, .065, 0], [1.78, .13, .40], W, round=.08),
            box("track", [0, .135, -.02], [1.3, .04, .075], WD, mode="sub"),
            box("head_rail", [0, top-.045, 0], [.90, .10, .14], W, round=.1)]
    z = -.02; zf = z+.025; zz = zf+.004
    y0, y1 = .12, 1.60
    leaf = [box("leaf", [0, (y0+y1)/2, z], [.88, y1-y0, .07], W, round=.02),
            box("field", [0, .86, z+.047], [.74, 1.34, .05], WM, mode="sub"),
            box("pull", [.405, .86, z+.04], [.022, .16, .04], WD, round=.4, mode="sub")]
    rel = []
    for sx in (-1, 1):
        for sy, cy in ((-1, .43), (1, 1.29)):
            a0 = 0 if sx < 0 else 180
            rel += big_double(f"d{sx}{sy}", sx*.215, cy, .135, .021, zz, sx*sy, a0+sy*40)
        rel += flat(f"m{sx}", koru(sx*.27, .84, .085, 1.35, 90+sx*90, sx, .022, .016), zz)
        rel += band(f"top{sx}", [(sx*.34, 1.47), (sx*.21, 1.50), (sx*.06, 1.44)], zz, .022, False)
        rel += band(f"bot{sx}", [(sx*.34, .24), (sx*.21, .23), (sx*.06, .30)], zz, .022, False)
    leaf += rel
    fz = z+.05
    fw, fe = small_face("Face", .40, [0, .985, fz])
    fig = [ball("body", [0, .80, fz], [.27, .42, .13], WL, blend=.02), ball("hips", [0, .62, fz], [.30, .17, .12], WL, blend=.04),
           spl("arm", [(.09, .97, fz+.02, .048), (.175, .84, fz+.035, .043), (.125, .73, fz+.055, .034), (.045, .73, fz+.075, .028)], WL, mirror="x"),
           grp("fingers", [spl("f", [(.05, .75, fz+.08, .014), (-.005, .752, fz+.085, .012)], WL, repeat=lin(1, 3, 1, 0, .032, 0))], at=[0, -.02, 0], mirror="x"),
           spl("leg", [(.07, .63, fz+.02, .065), (.165, .53, fz+.04, .055), (.095, .39, fz+.03, .045), (.10, .33, fz+.035, .040)], WL, mirror="x"),
           ball("foot", [.115, .315, fz+.04], [.12, .065, .08], WL, mirror="x"),
           ball("navel", [0, .66, fz+.08], [.055, .055, .03], WD, mode="sub"),
           spl("chest", [(.02, .905, fz+.064, .0105), (.07, .875, fz+.066, .0105), (.11, .90, fz+.045, .0105)], WD, mode="sub", mirror="x"),
           *[box(f"toe{i}", [x, .30, fz+.08], [.012, .035, .03], WD, mode="sub", mirror="x") for i, x in enumerate((.095, .135))]]
    leaf += [grp("Figure", fig+[fw])]
    fe = grp("Eyes_leaf", [fe])
    about = "Mass: a carved frame (two jambs, a long overhanging lintel and sill) and one slab for a leaf that slides sideways in the sill track. Cut: sunk field on the leaf, grooves down the frame, finger pull. Added: double spirals and curls filling the leaf round a squatting figure with a paua eyed head and hands on its belly."
    return about, tags("door", ["sliding door", "carved door", "figure door", "maori door", "tatau"], "opening", {"Wood": CARVED, "Wood_door": CARVED, "Shell_door": TAG_EYE}, setting=["town"],
                       parts={"door": {"layers": ["Wood_door", "Shell_door"], "joint": "slide", "pivot": [0, 0, z], "axis": [1, 0, 0]}}, cut={"shape": "rect", "at": [0, 0, 0], "size": [2*jx, r4(top+.07)]}), \
        [L("Wood", wood, .62), L("Wood_door", leaf, .65), L("Shell_door", [fe], .25)]


@design(MW+"roofs/ridge_beam_carved")
def ridge_beam_carved():
    Ln, Rr = 2.70, .23; END = "#b9855a"
    y = Rr+.022
    def m(u, w, h=0.0):
        a = w/Rr
        return (u, y+(Rr+h)*math.sin(a), (Rr+h)*math.cos(a))
    rel = []
    C = 2*math.pi*Rr
    def strand(n, pts, t0, t1, line=True):
        P = [(*m(u, w), t0+(t1-t0)*i/max(1, len(pts)-1)) for i, (u, w) in enumerate(pts)]
        rel.append(spl(n, P, WL))
    pitch = .60
    for i, x in enumerate((-.90, -.30, .30, .90)):
        for j in range(3):
            w = C*(j+(i % 2)*.5)/3+.10; h = 1 if (i+j) % 2 else -1
            a = spiral(x-.11, w-.05, .125, .018, 1.4, 90, h, 11)[::-1]; b = spiral(x+.11, w+.05, .125, .018, 1.4, 270, h, 11)
            strand(f"s{i}{j}", a+[(x, w)]+b, .028, .028)
            strand(f"v{i}{j}", [(x+.30-.10, w+.22), (x+.30, w+.12), (x+.30+.03, w), (x+.30, w-.12), (x+.30-.06, w-.20)], .024, .020) if i < 3 else None
            rel.append(ball(f"b{i}{j}", list(R(m(x+.02, w+.20))), [.09, .075, .075] , WL, rotate=[r4(-math.degrees((w+.20)/Rr)), 0, 0]))
    log = [cyl("log", [0, y, 0], Rr, Ln, W, axis="x", round=.04),
           grp("endcuts", [cyl("face", [Ln/2+.02, y, 0], Rr-.035, .07, END, axis="x")], mirror="x", mode="sub"),
           cyl("heart", [0, y, 0], .085, Ln-.05, END, axis="x"),
           grp("checks", [box("c", [Ln/2, y+.07, .02], [.06, .2, .018], "#6e4426", rotate=[20, 0, 0])], mirror="x", mode="sub"),
           *rel,
           grp("collar", [grp("g", [cyl("o", [Ln/2-.10, y, 0], Rr+.06, .022, WD, axis="x"), cyl("i", [Ln/2-.10, y, 0], Rr-.022, .3, WD, axis="x", mode="sub")])], mirror="x", mode="sub"),
           grp("clip", [box("c", [0, y, 0], [Ln, 2, 2], W)], mode="intersect")]
    about = "Mass: a round ridge log 2.7 long with sawn ends showing pale heart wood. Cut: recessed end faces, a check, a groove ring near each end. Added: raised S spirals, curling stems and knobs wound all round the log."
    return about, tags("beam", ["ridge beam", "carved log", "ridgepole", "tahuhu", "carved timber"], "roof", {"Wood": CARVED}, setting=["town"]), [L("Wood", log, .62)]


@design(MW+"roofs/rafter_foot")
def rafter_foot():
    D = .16
    Ro, cx, cy = 1.55, 1.45, .22
    wood = [bx("plate", -.24, -.04, 0, .80, -.11, .11, W, .12), bx("plate_cap", -.22, -.03, .72, .86, -.085, .085, W, .4),
            grp("arm", [cyl("outer", [cx, cy, 0], Ro, D, W, axis="z"), cyl("inner", [cx+.01, cy-.02, 0], Ro-.25, D+1, W, axis="z", mode="sub"), bx("clip", -.16, .66, .22, 1.62, -.2, .2, W, mode="intersect")]),
            bx("head", .52, .86, 1.36, 1.62, -.105, .105, W, .08), bx("head_line", .775, .79, 1.30, 1.68, -.13, .13, WD, mode="sub"),
            box("foot_bev", [-.24, 0, 0], [.14, .14, .5], W, rotate=[0, 0, 45], mode="sub")]
    def arc(r, a): return (cx+r*cos(a), cy+r*sin(a))
    for s in (-1, 1):
        zz = s*(D/2)
        wood += [spl(f"edge{s}", [(*arc(Ro-.17, a), zz, .017) for a in range(128, 179, 6)], WD, mode="sub"),
                 spl(f"k{s}", [(x, y, zz, .0155) for x, y in [arc(Ro-.07, 150), arc(Ro-.075, 138), arc(Ro-.085, 131), *spiral(.60, 1.34, .085, .012, 1.3, 60, -1, 10)]], WD, mode="sub"),
                 spl(f"k2{s}", [(x, y, zz, .013) for x, y in spiral(*arc(Ro-.10, 143), .055, .008, 1.2, 200, 1, 10)], WD, mode="sub")]
    body = [grp("Foot", wood, at=[-.31, 0, 0])]
    about = "Mass: a short wall plate and a broad curved rafter arm sweeping up from it to a square block head. Cut: a groove along the arm, koru curls on both faces, the foot bevelled."
    return about, tags("rafter", ["rafter foot", "curved rafter", "roof bracket", "heke", "eave support"], "roof", {"Wood": CARVED}, setting=["town"]), [L("Wood", body, .62)]


@design(MW+"carvings/frieze_scroll")
def frieze_scroll():
    hw, BKc, WHc, REDc = 1.0, "#1f1a19", "#eadfc2", "#a63a2b"
    y = .30
    wood = [bx("top", -hw, hw, .50, .62, -.05, .075, W, 0), bx("bottom", -hw, hw, 0, .12, -.05, .075, W, 0),
            bx("top_line", -2, 2, .555, .575, .06, .2, WD, mode="sub"), bx("bot_line", -2, 2, .045, .065, .06, .2, WD, mode="sub"), bx("back", -hw, hw, .10, .52, -.05, -.01, W)]
    black = [bx("field", -hw, hw, .11, .51, -.015, .030, BKc)]
    white, red = [], []
    A = .135
    stem = [(x/40*1.0, y+A*math.sin(2*math.pi*x/40), .030) for x in range(-44, 45, 2)]
    white.append(spl("stem", [(px, py, .040, .030) for px, py, _ in stem], WHc))
    for i, c in enumerate((-.75, -.25, .25, .75)):
        s = -1 if i % 2 == 0 else 1                      # crest up where sin > 0
        s = 1 if math.sin(2*math.pi*c) > 0 else -1
        iy = y-s*.035
        red.append(grp(f"red{i}", [S("cylinder", "d", [0, 0, 0], [.34, .05, .23], REDc, axis="z") if False else cyl("d", [0, 0, 0], .125, .05, REDc, axis="z")], at=[c, r4(y-s*.05), .020]))
        sg = -s
        white.append(spl(f"koru{i}", [(x, yy, .040, t) for x, yy, t in koru(c+.005, y-s*.045, .082, 1.35, 90 if sg < 0 else 270, 1 if i % 2 else -1, .022, .017)], WHc))
        white.append(spl(f"stalk{i}", [(c-.11, y+s*.085, .040, .020), (c-.085, y-s*.005, .040, .019), (c-.075, y-s*.045, .040, .018)], WHc))
        for k, (dx, dy) in enumerate(((-.17, -.085), (-.135, -.12), (-.10, -.09))):
            white.append(cyl(f"bud{i}{k}", [r4(c+dx+.27), r4(y+s*dy), .040], .020, .038, WHc, axis="z", round=.3))
        for k, (dx, dy) in enumerate(((-.085, -.085), (.085, -.02), (.05, -.13))):
            white.append(cyl(f"dot{i}{k}", [r4(c+dx), r4(y+s*dy), .047], .016, .028, WHc, axis="z", round=.3))
    for i, c in enumerate((-1.0, -.5, 0, .5, 1.0)):
        for s in (-1, 1):
            red.append(cyl(f"tip{i}{s}", [c, r4(y+s*.145), .020], .052, .05, REDc, axis="z"))
    white.append(grp("clip", [bx("c", -hw, hw, .118, .502, -.2, .058, WHc)], mode="intersect"))
    red.append(grp("clip", [bx("c", -hw, hw, .125, .495, -.2, .040, REDc)], mode="intersect"))
    about = "Mass: a plank 2 m long between two red rails, the field painted black. Cut: a line down each rail. Added: a raised white kowhaiwhai stem in a regular wave with curls and three-dot buds, red fillings behind with white dots. The wave has a 1 m period, so copies set end to end continue."
    return about, tags("frieze", ["kowhaiwhai panel", "painted scroll board", "scroll frieze", "painted border"], "wall", {"Wood": M("lumber", finish=["carved", "painted"]), "Wood_black": M("lumber", finish=["painted"]), "Wood_red": M("lumber", finish=["painted"]), "Wood_white": M("lumber", finish=["painted"])}, setting=["town"]), \
        [L("Wood", wood, .62), L("Wood_black", black, .6), L("Wood_red", red, .65), L("Wood_white", white, .65)]


@design(MW+"posts/post_t_carved")
def post_t_carved():
    wood = [bx("base", -.15, .15, 0, .46, -.15, .15, W, .05), bx("base_top", -.115, .115, .44, .52, -.115, .115, WL, .3), cyl("ring1", [0, .56, 0], .14, .07, W, round=.4), cyl("ring2", [0, .64, 0], .115, .06, WL, round=.4),
            cyl("neck", [0, 1.10, 0], .12, .95, W)]
    for i in range(4):
        wood.append(grp(f"side{i}", [post_v("s", 0, .66, 1.72, .30, .11, .10, 2, bold=.12)], rotate=[0, 90*i, 0]))
    wood += [cyl("ring3", [0, 1.75, 0], .115, .07, WL, round=.4), cyl("ring4", [0, 1.83, 0], .14, .07, W, round=.4), bx("block", -.125, .125, 1.85, 2.25, -.125, .125, W, .05),
             bx("beam", -.70, .70, 2.22, 2.42, -.11, .11, W, .05), bx("beam_line", -.66, .66, 2.31, 2.33, .09, .3, WD, mode="sub"), bx("beam_lineb", -.66, .66, 2.31, 2.33, -.3, -.09, WD, mode="sub")]
    br = [bx("web", .11, .43, 1.93, 2.24, -.05, .05, W), cyl("hollow", [.45, 1.91, 0], .27, .4, W, axis="z", mode="sub"), cyl("eye", [.195, 2.155, 0], .042, .4, WD, axis="z", mode="sub"),
          spl("lip", [(.17, 1.93, 0, .026), (.22, 2.07, 0, .028), (.32, 2.165, 0, .028), (.43, 2.19, 0, .022)], WL)]
    wood.append(grp("braces", [grp("b", br)], mirror="x"))
    about = "Mass: a square foot, a carved shaft between turned rings, a square head block and a long crossbeam. Cut: sunk carving on four sides of the shaft, grooves along the beam. Added: two pierced curved braces under the beam."
    return about, tags("post", ["T post", "carved post", "beam post", "ridge support", "maori post"], "ground", {"Wood": CARVED}, setting=["town"]), [L("Wood", wood, .62)]


@design(MW+"posts/post_bundle")
def post_bundle():
    r = random.Random(6); cols = ["#8d6440", "#7d5736", "#9a714a", "#86603d"]
    wood = [cyl("core", [0, 1.09, 0], .085, 2.14, cols[1], round=.05)]
    for i in range(9):
        a = 40*i+8; h = 2.10+r.uniform(0, .12); rr = .068+r.uniform(-.004, .006)
        x, z = .165*sin(a), .165*cos(a)
        wood.append(cyl(f"pole{i}", [r4(x), r4(h/2), r4(z)], r4(rr), r4(h), cols[i % 4], round=.08))
        wood.append(cyl(f"end{i}", [r4(x), r4(h), r4(z)], r4(rr*.72), .016, "#b8936a", round=.2))
    rope = []
    for k, y0 in enumerate((.36, 1.70)):
        for j in range(5):
            y = y0+.048*j
            rope.append(lathe(f"turn{k}{j}", [0, r4(y), 0], [[.17, -.027], [.236, -.022], [.253, 0], [.236, .022], [.17, .027]], ("#c2a56c", "#ab8d57")[j % 2]))
    about = "Mass: nine round poles of slightly different height and thickness bound round a core pole. Added: a pale sawn disc on each top. Added: two lashings of five rope turns each."
    return about, tags("post", ["bundled post", "lashed poles", "pole bundle", "lashed pillar"], "ground", {"Wood": M("log"), "Rope": RP}, setting=["town"]), [L("Wood", wood, .85), L("Rope", rope, .9)]


@design(MW+"brackets/bracket_carved_m")
def bracket_carved_m():
    WB, WBD, WBL, END = "#855a38", "#4a2e1b", "#9d7048", "#c49668"
    wall = [bx("back", -.065, .065, 0, .90, 0, .10, WB, .08), bx("arm", -.075, .075, .72, .88, .08, .76, WB, .08), bx("arm_end", -.068, .068, .728, .872, .735, .775, END, .1),
            bx("check", -.004, .012, .86, 1, .4, .72, WBD, mode="sub")]
    # profile drawn in x (out from the wall) and y, then turned so that x runs along +z
    web = [bx("web", .08, .60, .18, .74, -.048, .048, WB), cyl("hollow", [.66, .16, 0], .40, .4, WB, axis="z", mode="sub"), bx("foot_cut", .2, .8, .0, .22, -.2, .2, WB, mode="sub"),
           cyl("notch", [.60, .66, 0], .055, .4, WB, axis="z", mode="sub")]
    for s in (-1, 1):
        z = s*.048
        web += [spl(f"sp{s}", [(x, y, z, .018) for x, y in spiral(.36, .625, .092, .012, 1.6, 180, -1, 12)], WBL),
                spl(f"sp2{s}", [(x, y, z, .016) for x, y in spiral(.175, .40, .072, .012, 1.4, 0, -1, 12)], WBL),
                spl(f"rib{s}", [(.11, .24, z, .018), (.14, .31, z, .018), (.19, .36, z, .014)], WBL),
                spl(f"rib2{s}", [(.43, .66, z, .016), (.50, .69, z, .016), (.565, .71, z, .012)], WBL),
                spl(f"cut{s}", [(.13, .52, z, .0125), (.17, .62, z, .0125), (.25, .70, z, .0125)], WBD, mode="sub")]
    body = wall+[grp("turned", web, rotate=[0, -90, 0])]
    about = "Mass: an upright wall board and a square arm with a sawn pale end, a curved web between them. Cut: the concave underside and a notch in the web, a check in the arm. Added: spirals and ribs carved on both faces of the web."
    return about, tags("bracket", ["carved bracket", "wall bracket", "corbel", "shelf bracket", "eave bracket"], "wall", {"Wood": CARVED}, setting=["town"]), [L("Wood", body, .7)]


@design(MW+"fences/stake_carved")
def stake_carved():
    C, CD, TIP = "#96714d", "#4f3723", "#c19d73"
    H, rr = 2.06, .20
    body = [cyl("trunk", [0, H/2, 0], rr, H, C, round=.03),
            grp("point", [S("polygon", "prism", [0, 0, 0], [2*rr+.015, .40, 2*rr+.015], TIP, points=8), box("tip", [0, 0, 0], [.52, .40, .52], TIP, cone=.96, mode="intersect", rotate=[0, 22, 0])], at=[0, H+.18, 0])]
    body += [grp("neck", [cyl("o", [0, 1.60, 0], .3, .16, CD), cyl("i", [0, 1.60, 0], rr-.045, .4, CD, mode="sub")], mode="sub"),
             box("under", [0, 1.69, rr], [.4, .09, .09], TIP, rotate=[45, 0, 0], mode="sub"),
             *[box(f"check{i}", [r4(rr*sin(a)), r4(y), r4(rr*cos(a))], [.014, ln, .06], CD, rotate=[0, a, t], mode="sub") for i, (a, y, ln, t) in enumerate(((10, .42, .55, 3), (135, .75, .7, -2), (250, .30, .42, 1), (40, 1.95, .2, -4), (-25, 1.05, .36, -2)))],
             spl("notch", [(x, y, math.sqrt(max(0, rr*rr-x*x)), .018) for x, y in ((-.10, 1.86), (-.03, 1.81), (.05, 1.84), (.11, 1.92))], CD, mode="sub")]
    rope = [lathe(f"turn{j}", [0, r4(1.30+.048*j), 0], [[rr-.045, -.027], [rr+.020, -.022], [rr+.036, 0], [rr+.020, .022], [rr-.045, .027]], ("#c2a56c", "#ab8d57")[j % 2]) for j in range(4)]
    about = "Mass: one thick round stake. Cut: a point of six flat facets, a deep waist below the head, a carved smile notch and long drying checks. Added: a rope lashing of four turns."
    return about, tags("stake", ["carved stake", "palisade post", "pointed post", "picket", "fence stake"], "ground", {"Wood": M("log", finish=["carved"]), "Rope": RP}, setting=["town", "farm"]), [L("Wood", body, .85), L("Rope", rope, .9)]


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
