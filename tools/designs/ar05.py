"""AR05: Latin American kit (12 architecture pieces) and First Nations plank house kit (5).
Usage: python tools/designs/ar05.py type [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L, slope
from he01 import spl, R
from he04 import ovoid

TMP = ROOT / "_scratch/ar05"


def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def M(m, **k): return {"material": m, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def walls(x=1.5): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
POST = {"post": {"joins": "wall", "at": [0, 0, 0]}}
RUINS = {"setting": ["ruins", "shrine"]}
TOWN = {"setting": ["town", "home"]}


# ================================================================ PART 1: Latin American
ST, ST_D, ST_L, JT = "#a69e8b", "#8d8674", "#bab29d", "#5a5447"
WHITE, BLUE, ADOBE, ADOBE_D = "#e6ddc8", "#3d6a8c", "#a8754a", "#6f4a2e"
TC, TC_D, TC_L = "#a95f3c", "#7c432a", "#bd754c"
WD, WD_D, WD_L = "#7a4a2c", "#4a2f20", "#9a6a42"
IRON, IRON_L = "#3f4042", "#6a6d70"


def voronoi(seeds, x0, x1, y0, y1, sx=1.25):
    """Inner edges of the cells of seeds (periodic in x over x1-x0)."""
    W = x1-x0; cells = []; P = np.array([(x+k*W, y) for x, y in seeds for k in (-1, 0, 1)])
    sc = np.array([1/sx, 1.0]); edges = {}
    for i in range(1, len(P), 3):
        poly = [((x0, y0), None), ((x1, y0), None), ((x1, y1), None), ((x0, y1), None)]   # (vertex, seed that made the edge leaving it)
        a = P[i]*sc
        for j in range(len(P)):
            if j == i or not poly: continue
            b = P[j]*sc; n = b-a; m = (a+b)/2
            f = [float((np.array(v)*sc-m) @ n) for v, _ in poly]
            if max(f) <= 0: continue
            out = []
            for k, (v, tag) in enumerate(poly):
                w = poly[(k+1) % len(poly)][0]; fa, fb = f[k], f[(k+1) % len(poly)]
                cut = lambda: tuple(np.array(v)+(np.array(w)-np.array(v))*fa/(fa-fb))
                if fa <= 0:
                    out.append((v, tag))
                    if fb > 0: out.append((cut(), j))
                elif fb <= 0: out.append((cut(), tag))
            poly = out
        cells.append([(float(v[0]), float(v[1])) for v, _ in poly])
        for k, (v, tag) in enumerate(poly):
            if tag is None: continue
            w = poly[(k+1) % len(poly)][0]
            if math.dist(v, w) < .03: continue
            key = tuple(sorted([(round(float(v[0]), 2), round(float(v[1]), 2)), (round(float(w[0]), 2), round(float(w[1]), 2))]))
            edges[key] = (v, w)
    return list(edges.values()), cells


def bars(edges, y0, s=.052, c=JT):
    """V grooves along edges of a face in local x-y at z 0."""
    return [grp(f"j{i}", [box("v", [0, 0, 0], [math.dist(a, b)+.025, s, s], c, rotate=[45, 0, 0])],
                at=R([(a[0]+b[0])/2, (a[1]+b[1])/2-y0, 0]), rotate=[0, 0, round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), 2)]) for i, (a, b) in enumerate(edges)]


def wall_inca_stone():
    rng = random.Random(11); seeds = []
    y = 0
    for n, h in ((3, .78), (4, .66), (4, .58), (5, .52), (6, .46)):
        o = rng.random()
        for i in range(n):
            seeds.append((-1.5+3.0*((i+o+rng.uniform(-.24, .24))/n % 1), y+h/2+rng.uniform(-.17, .17)*h))
        y += h
    ed, cells = voronoi(seeds, -1.5, 1.5, 0, 3.0)
    zb, zt = .285, .225; a = math.degrees(math.atan2(zb-zt, 3.0)); na = math.radians(a)
    body = [box("block", [0, 1.5, 0], [3.0, 3.0, 2*zb], ST),
            box("batter", [0, 1.5+.5*math.sin(na), (zb+zt)/2+.5*math.cos(na)], [3.4, 3.6, 1.0], JT, rotate=[-a, 0, 0], mode="sub", mirror="z")]
    from fn03 import cvx
    # stones of three tones: a thin plate per cell, the grooves cut round it
    plates = []
    for i, c in enumerate(cells):
        q = [v for k, v in enumerate(c) if math.dist(v, c[k-1]) > .01]
        plates.append(cvx(f"stone{i}", [(x, y-1.5) for x, y in q], .030, ["#b2aa95", "#a69e8a", "#bbb39d", "#9e9784"][(i*7) % 4]))
    face = grp("face", bars(ed, 1.5, .068)+[box("top_edge", [0, 1.5, 0], [3.2, .05, .05], JT, rotate=[45, 0, 0])], at=[0, 1.5, (zb+zt)/2+.008], rotate=[-a, 0, 0], mode="sub")
    stones = grp("plates", [grp("lay", plates, at=[0, 1.5, (zb+zt)/2-.006], rotate=[-a, 0, 0])], mirror="z")
    joints = grp("joints", [face], mode="sub", mirror="z")
    top = grp("top_joints", [box("t", [x, 3.0, 0], [.04, .05, .7], JT, rotate=[0, 0, 45]) for x in (-.95, -.2, .45, 1.1)], mode="sub")
    about = ("Mass: one slab 3 x 3 m, thicker at the foot, both faces leaning in. Cut: V grooves along the edges of irregular many-sided stones (cells that repeat across the ends, so walls join in a row), "
             "larger at the foot. Ends flat and square, sockets at the ends.")
    return about, tags("wall", ["inca wall", "stone wall", "ashlar wall", "temple wall", "fitted stone wall", "ruin wall"], "ground", {"Stone": M("granite")}, sockets=walls(), **RUINS), \
        [L("Stone", body+[stones, joints, top], .85)]


def wall_adobe_white():
    T = .46
    cx, cy = .55, 1.45
    blobs = [(0, 0, .80, .56), (-.30, .17, .42, .36), (.32, -.12, .40, .38), (.20, .24, .34, .26), (-.24, -.24, .40, .26)]
    hole = grp("patch", [ball(f"b{i}", [cx+x, cy+y, T/2], [w, h, .14], ADOBE_D) for i, (x, y, w, h) in enumerate(blobs)], mode="sub")
    flat = box("patch_floor", [cx, cy, T/2-.1-.045], [1.3, 1.0, .2], ADOBE_D)
    plaster = [box("wall", [0, 1.40, 0], [3.0, 2.80, T], WHITE),
               grp("patch_cut", [grp("u", hole["children"]), box("depth", [cx, cy, T/2], [1.6, 1.2, .09], ADOBE_D, mode="intersect")], mode="sub"),
               box("band", [0, .30, 0], [3.0, .60, T+.04], BLUE), box("band_line", [0, .68, 0], [3.0, .055, T+.02], BLUE),
               grp("crack", [rod("c1", (.90, 1.68, T/2), (1.06, 1.92, T/2), .012, ADOBE_D), rod("c2", (1.06, 1.92, T/2), (1.02, 2.10, T/2), .011, ADOBE_D), rod("c3", (.22, 1.20, T/2), (.02, .96, T/2), .012, ADOBE_D)], mode="sub")]
    # adobe bricks behind the patch: raised bricks with mortar gaps
    bricks = [box("bed", [cx, cy, .13], [1.04, .78, .07], ADOBE_D)]
    for j in range(5):
        y = cy-.32+j*.16; o = .15*(j % 2)
        bricks.append(grp(f"course{j}", [box("brick", [0, 0, 0], [.27, .13, .07], [ADOBE, "#b58256", "#9c6a42"][j % 3], round=.18)], at=[cx-.0+o-.075, y, .158], repeat=lin(3, 1, 1, .30, 0, 0)))
    # tile coping: barrel tiles down both sides, a ridge of caps
    n = 12; p = 3.0/n; yr, ye, ze = 3.06, 2.86, .33
    tile = [box("bed", [0, 2.82, 0], [3.0, .07, .58], TC_D),
            box("deck", [0, 2.90, 0], [3.0, .12, .42], TC_D),
            box("deck_top", [0, 2.97, 0], [3.0, .08, .22], TC_D),
            grp("barrels", [rod("b", (0, yr, .04), (0, ye, ze), .082, TC, mirror="z"), rod("lip", (0, ye+.012, ze-.035), (0, ye-.010, ze+.012), .098, TC_L, mirror="z"),
                            rod("hollow", (0, ye+.05, ze-.11), (0, ye-.03, ze+.06), .05, TC_D, mode="sub", mirror="z")], repeat=lin(n, 1, 1, p, 0, 0)),
            cyl("ridge", [0, 3.085, 0], .082, 3.0, TC_L, axis="x"),
            grp("caps", [cyl("cap", [0, 3.085, 0], .100, .075, TC, axis="x", round=.2)], repeat=lin(9, 1, 1, 3.0/9, 0, 0)),
            box("ends", [0, 3.0, 0], [3.0, .8, 1.0], TC_D, mode="intersect")]
    about = ("Mass: a whitewashed slab with a blue painted foot band and a narrow line over it. Cut: one broken patch in the plaster showing adobe bricks in mortar behind, two cracks. "
             "Coping of half-round barrel tiles down both sides under a capped ridge (repeats). Ends flat, sockets at the ends.")
    return about, tags("wall", ["adobe wall", "whitewashed wall", "white wall", "mission wall", "hacienda wall", "courtyard wall", "house wall"], "ground",
                       {"Plaster": M("plaster", finish=["whitewashed"], condition=["cracked"]), "Adobe": M("adobe"), "Tile": M("roof_tile")}, sockets=walls(), **TOWN), \
        [L("Plaster", plaster, .9), L("Adobe", bricks, .95), L("Tile", tile, .75)]


def post_corner_stone():
    plinth = [box("foot", [0, .14, 0], [.90, .28, .90], ST_D, round=.06), box("foot2", [0, .34, 0], [.82, .12, .82], ST, round=.12)]
    q = []
    y = .40; hs = [.39, .33, .39, .33, .39, .33, .26]
    for i, h in enumerate(hs):
        long = i % 2 == 0; s = .76 if long else .69
        q.append(box(f"course{i}", [0, y+h/2, 0], [s, h-.012, s], ST_L if long else ST, round=.12))
        q.append(box(f"core{i}", [0, y+h/2, 0], [.62, h+.02, .62], JT))
        off = .13 if i % 4 < 2 else -.13
        q.append(box(f"joint_z{i}", [off, y+h/2, 0], [.022, h, .9], JT, mode="sub"))
        q.append(box(f"core_z{i}", [off, y+h/2, 0], [.05, h, s-.05], JT))
        q.append(box(f"joint_x{i}", [0, y+h/2, -off], [.9, h, .022], JT, mode="sub"))
        q.append(box(f"core_x{i}", [0, y+h/2, -off], [s-.05, h, .05], JT))
        y += h
    cap = [box("neck", [0, y+.04, 0], [.72, .08, .72], ST, round=.05),
           box("echinus", [0, y+.11, 0], [.82, .08, .82], ST_L, round=.5),
           box("abacus", [0, y+.22, 0], [.92, .15, .92], ST, round=.08),
           box("fillet", [0, y+.315, 0], [.82, .05, .82], ST_D),
           lathe("knob", [0, y+.45, 0], [[.25, -.12], [.24, -.09], [.12, -.04], [.09, 0], [.16, .05], [.17, .09], [.12, .12], [0, .13]], ST_L)]
    chips = [box("chip1", [.42, .28, .42], [.14, .10, .14], ST_D, mode="sub", rotate=[30, 45, 0]), box("chip2", [-.37, 1.55, .37], [.09, .14, .09], ST, mode="sub", rotate=[12, 45, 20])]
    about = ("Mass: a square pier of seven courses of big quoins, long and short by turns, on a two-step plinth under a moulded cap with a turned finial. Cut: staggered joints, two chips. Symmetric enough from every side.")
    return about, tags("post", ["corner post", "stone pier", "pillar", "corner pier", "gate pier"], "ground", {"Stone": M("limestone", condition=["weathered", "chipped"])}, sockets=POST, **TOWN), \
        [L("Stone", plinth+q+cap+chips, .85)]


def trap(n, wb, wt, y0, y1, d, c, z=0, **k):
    """Upright trapezoid prism: width wb at y0, wt at y1."""
    h = y1-y0; th = math.atan2((wb-wt)/2, h); w = max(wb, wt)
    return grp(n, [box("stock", [0, (y0+y1)/2, z], [w, h, d], c),
                   box("side", [(wb+wt)/4+math.cos(th), (y0+y1)/2+math.sin(th), z], [2, h+3, d+1], c, rotate=[0, 0, round(math.degrees(th), 3)], mode="sub", mirror="x")], **k)


def door_trapezoid():
    D = .60
    ob, ot, H = 1.20, .94, 2.14
    jamb = [trap("mass", ob+.96, ot+.80, 0, H, D, ST),
            grp("rebate", [trap("r", ob+.42, ot+.42, -.1, H-.06, .24, JT, z=D/2)], mode="sub", mirror="z"),
            trap("hole", ob, ot+.0, -.05, H+.01, D+.4, JT, mode="sub")]
    joints = []
    for i, (yl, yr) in enumerate(((.62, .48), (1.14, 1.06), (1.60, 1.68))):
        joints += [box(f"jl{i}", [-.92, yl, D/2], [.55, .045, .045], JT, rotate=[45, 0, 3], mirror="z"), box(f"jr{i}", [.92, yr, D/2], [.55, .045, .045], JT, rotate=[45, 0, -4], mirror="z"),
                   box(f"il{i}", [-.68, yl+.20, D/2-.12], [.30, .035, .035], JT, rotate=[45, 0, -2], mirror="z"), box(f"ir{i}", [.68, yr+.18, D/2-.12], [.30, .035, .035], JT, rotate=[45, 0, 2], mirror="z")]
    lintel = [trap("lintel", 2.30, 2.18, H, H+.38, D+.10, ST_L),
              grp("lintel_edges", [box("e", [0, H, (D+.10)/2], [2.6, .06, .06], JT, rotate=[45, 0, 0]), box("e2", [0, H+.38, (D+.10)/2], [2.6, .06, .06], JT, rotate=[45, 0, 0])], mode="sub", mirror="z"),
              box("chip", [1.16, H+.38, (D+.1)/2], [.14, .12, .14], JT, rotate=[35, 30, 40], mode="sub"),
              trap("cap_l", .78, .72, H+.38, H+.60, D-.04, ST, at=[-.54, 0, 0]), trap("cap_r", 1.04, .96, H+.38, H+.56, D-.02, ST_D, at=[.40, 0, 0])]
    sill = [box("sill", [0, .035, 0], [1.55, .07, D+.14], ST_D, round=.2)]
    about = ("Mass: a doorway whose jambs lean in (trapezoid), one long stone lintel with two cap stones over it. Cut: a second, stepped frame sunk round the opening on both faces (double jamb), many-sided joints, a chip. A low sill. Mirror-like but the joints differ.")
    return about, tags("door", ["doorway", "inca doorway", "trapezoid door", "stone doorway", "gateway", "entrance", "portal"], "opening", {"Stone": M("granite", finish=["carved"])},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.60, 2.30]}, **RUINS), [L("Stone", jamb+[grp("jamb_joints", joints, mode="sub")]+lintel+sill, .85)]


def window_grille():
    S_, SL, SD = "#b9ae93", "#cdc3a8", "#8d8370"
    w, h, y0 = 1.00, 1.26, .34
    y1 = y0+h; D = .60
    stone = [box("surround", [0, (y0+y1)/2, 0], [w+.36, h+.02, D], S_),
             box("hole", [0, (y0+y1)/2, 0], [w, h, D+.3], SD, mode="sub"),
             grp("mould", [box("outer", [0, (y0+y1)/2, D/2], [w+.20, h+.20, .08], SD), box("inner", [0, (y0+y1)/2, D/2], [w+.10, h+.10, .3], SD, mode="sub")], mode="sub", mirror="z"),
             box("sill", [0, y0-.06, .05], [w+.58, .13, D+.14], SL, round=.12), box("sill_low", [0, y0-.16, .02], [w+.42, .09, D+.02], S_, round=.1),
             grp("corbel", [box("c", [0, .11, .08], [.13, .18, D-.10], S_), cyl("roll", [0, .07, D/2-.02], .07, .13, SL, axis="x", round=.15),
                            box("groove", [0, .13, D/2+.03], [.035, .2, .06], SD, mode="sub")], at=[w/2+.02, 0, 0], mirror="x"),
             box("frieze", [0, y1+.085, 0], [w+.36, .17, D], S_),
             box("panel", [0, y1+.085, D/2], [w-.1, .095, .05], SD, mode="sub"),
             grp("rosettes", [cyl("o", [0, y1+.085, D/2], .052, .05, SL, axis="z", round=.3), ball("b", [0, y1+.085, D/2+.025], .045, S_)], repeat=lin(3, 1, 1, .34, 0, 0)),
             box("bed", [0, y1+.19, .02], [w+.46, .05, D+.06], SD),
             box("cornice", [0, y1+.255, .05], [w+.64, .09, D+.16], SL, round=.15),
             grp("crest", [cyl("shell", [0, y1+.30, 0], .25, .20, S_, axis="z", round=.1), box("low", [0, y1+.05, 0], [1, .50, 1], S_, mode="sub"),
                           box("flute", [0, y1+.30, .10], [.035, .56, .07], SD, mode="sub", repeat=lin(1, 1, 1, 0, 0, 0)),
                           box("flute_l", [-.09, y1+.37, .10], [.035, .36, .07], SD, mode="sub", rotate=[0, 0, 32]), box("flute_r", [.09, y1+.37, .10], [.035, .36, .07], SD, mode="sub", rotate=[0, 0, -32]),
                           ball("boss", [0, y1+.33, .10], [.11, .11, .08], SL)]),
             grp("scroll", [cyl("o", [0, 0, 0], .105, .18, SL, axis="z", round=.2), cyl("i", [0, 0, 0], .05, .5, SD, axis="z", mode="sub"), ball("eye", [0, 0, .05], .065, SL)], at=[.34, y1+.395, 0], mirror="x"),
             ball("finial", [0, y1+.60, 0], .11, SL)]
    wood = []; parts = {}; mats = {"Stone": M("limestone", finish=["carved"]), "Metal": M("wrought_iron")}; layers = []
    for side, s in (("left", -1), ("right", 1)):
        lw = w/2-.006; cx = s*w/4
        leaf = [box("leaf", [cx, (y0+y1)/2, -.06], [lw, h-.012, .07], WD),
                box("panel", [cx, y0+h*.27, -.025], [lw-.14, h*.36, .05], WD_D, mode="sub"), box("panel2", [cx, y0+h*.73, -.025], [lw-.14, h*.36, .05], WD_D, mode="sub"),
                box("raise", [cx, y0+h*.27, -.052], [lw-.24, h*.36-.12, .05], WD_L, round=.15), box("raise2", [cx, y0+h*.73, -.052], [lw-.24, h*.36-.12, .05], WD_L, round=.15)]
        layers.append(L(f"Wood_{side}", leaf, .65)); mats[f"Wood_{side}"] = M("lumber")
        parts[f"{side}_shutter"] = {"layers": [f"Wood_{side}"], "joint": "hinge", "pivot": [s*w/2, 0, -.06], "axis": [0, 1, 0]}
    z = D/2+.13; gy0, gy1 = y0+.02, y1-.02; gh = gy1-gy0
    bar = lathe("bar", [0, (gy0+gy1)/2, z], [[.022, -gh/2], [.022, -.36], [.046, -.31], [.024, -.26], [.022, -.06], [.052, 0], [.022, .06], [.022, .26], [.046, .31], [.024, .36], [.022, gh/2]], IRON)
    iron = [grp(f"bar{i}", [bar], at=[x, 0, 0]) for i, x in enumerate(np.linspace(-.54, .54, 7).round(3).tolist())]
    for y in (gy0, (gy0+gy1)/2-.22, (gy0+gy1)/2+.22, gy1):
        iron += [box(f"rail{y:.2f}", [0, y, z], [1.14, .045, .045], IRON), box(f"ret{y:.2f}", [.555, y, (z+D/2-.04)/2], [.045, .044, z-D/2+.05], IRON, mirror="x"),
                 ball(f"knob{y:.2f}", [.56, y, z], .075, IRON_L, mirror="x")]
    iron += [grp("spikes", [lathe("s", [0, gy1+.075, z], [[.030, -.06], [.018, -.03], [.040, 0], [0, .075]], IRON)], repeat=lin(7, 1, 1, .18, 0, 0))]
    about = ("Mass: a stone surround with sunk moulding, a frieze with three rosettes, a cornice carrying a shell crest and scrolls, and a deep sill on two corbels. Two panelled wooden shutters closed in the reveal (hinged). "
             "In front, standing out, a wrought iron grille of turned bars on flat rails with knobs and spikes, returning to the wall at the sides.")
    return about, tags("window", ["barred window", "iron grille window", "colonial window", "shutters", "spanish window", "reja"], "opening", {**mats}, parts=parts,
                       cut={"shape": "rect", "at": [0, y0-.02, 0], "size": [w+.16, h+.10]}, **TOWN), [L("Stone", stone, .85)]+layers+[L("Metal", iron, .45, .9)]


def arch_mission():
    S_, SL, SD = "#b9ae93", "#cdc3a8", "#8d8370"
    W, H, T = 3.10, 3.35, .50; r, sp = 1.05, 2.02
    opening = grp("opening", [box("o", [0, sp/2-.1, 0], [2*r, sp+.2, 1.2], "#cfc6b0"), cyl("o_top", [0, sp, 0], r, 1.2, "#cfc6b0", axis="z")], mode="sub")
    plaster = [box("wall", [0, H/2, 0], [W, H, T], WHITE), opening]
    ring_ = grp("archivolt", [cyl("o", [0, sp, 0], r+.25, T+.10, S_, axis="z"), cyl("i", [0, sp, 0], r, T+.4, SD, axis="z", mode="sub"),
                              box("half", [0, sp+1.0, 0], [4, 2.0, 1], S_, mode="intersect"),
                              grp("vj", [box("joint", [0, r+.13, 0], [.02, .40, 1], SD, rotate=[0, 0, 0])], at=[0, sp, 0], mode="seam", blend=.001) if False else
                              grp("vjoints", [grp(f"v{i}", [box("j", [0, r+.13, 0], [.022, .30, T+.2], SD)], rotate=[0, 0, a]) for i, a in enumerate((-67.5, -45, -22.5, 22.5, 45, 67.5))], at=[0, sp, 0], mode="sub")])
    hood = grp("hood", [cyl("o", [0, sp, 0], r+.31, T+.16, SL, axis="z"), cyl("i", [0, sp, 0], r+.23, T+.4, SD, axis="z", mode="sub"), box("half", [0, sp+1.0, 0], [4, 2.0, 1], SL, mode="intersect")])
    key = trap("keystone", .20, .34, sp+r-.04, sp+r+.36, T+.20, SL)
    pier = grp("pier_trim", [box("plinth", [1.30, .14, 0], [.64, .28, T+.20], SD, round=.05), box("base", [1.30, .34, 0], [.58, .12, T+.14], S_, round=.2),
                             box("base2", [1.30, .43, 0], [.54, .07, T+.10], SL, round=.3),
                             box("neck", [1.30, sp-.19, 0], [.54, .06, T+.08], S_, round=.3),
                             box("impost", [1.29, sp-.09, 0], [.60, .09, T+.14], S_, round=.2), box("impost_top", [1.28, sp, 0], [.66, .10, T+.20], SL, round=.12)], mirror="x")
    rose = grp("medallion", [cyl("o", [0, 0, 0], .19, T+.08, S_, axis="z", round=.08), grp("sunk", [cyl("s", [0, 0, (T+.08)/2], .14, .08, SD, axis="z")], mode="sub", mirror="z"),
                             grp("petals", [ball(f"p{i}", [.075*math.cos(i*math.pi/3), .075*math.sin(i*math.pi/3), (T+.08)/2-.035], [.075, .075, .06], SL, mirror="z") for i in range(6)]),
                             ball("c", [0, 0, (T+.08)/2-.02], .07, S_, mirror="z")], at=[1.22, 2.92, 0], mirror="x")
    corn = [box("string", [0, H+.04, 0], [W, .08, T+.06], SD), box("cornice", [0, H+.13, 0], [W+.12, .12, T+.20], SL, round=.15),
            box("coping", [0, H+.22, 0], [W+.02, .08, T+.08], S_, round=.2)]
    about = ("Mass: a white plastered wall on two square piers with a round arched opening. Stone trim: stepped pier bases, moulded imposts, a ring of voussoirs with a hood mould and tall keystone, two carved rosettes, a cornice. Mirror x, same on both faces.")
    return about, tags("arch", ["arcade", "mission arch", "archway", "colonnade arch", "gateway", "portal"], "ground", {"Plaster": M("plaster", finish=["whitewashed"]), "Stone": M("limestone", finish=["carved"])}, **TOWN), \
        [L("Plaster", plaster, .9), L("Stone", [ring_, hood, key, pier, rose, *corn], .85)]


def balcony_carved():
    W_, WL, WDk, DK = "#7d4b2b", "#a06a3e", "#56321d", "#2e1b10"
    W, D, n = 2.90, .72, 5
    fy = .72; p = (W-.10)/n
    wood = [box("back", [0, 1.72, .04], [W-.06, 2.02, .08], WDk),
            box("floor", [0, fy, D/2+.02], [W+.16, .14, D+.08], WL, round=.12), box("floor_low", [0, fy-.11, D/2], [W+.02, .10, D], WDk, round=.1)]
    # brackets: a scrolled corbel
    br = grp("bracket", [box("stem", [0, .34, .10], [.17, .68, .20], W_),
                         box("arm", [0, .57, .34], [.16, .22, .66], W_),
                         cyl("curl", [0, .45, .55], .115, .17, WL, axis="x", round=.1), cyl("curl_eye", [0, .45, .55], .048, .3, DK, axis="x", mode="sub"),
                         cyl("belly", [0, .30, .25], .17, .15, W_, axis="x"), cyl("belly_eye", [0, .30, .25], .075, .3, DK, axis="x", mode="sub"),
                         ball("drop", [0, .03, .13], [.15, .12, .17], WL)])
    wood += [grp("brackets", [br], repeat=lin(4, 1, 1, (W-.34)/3, 0, 0))]
    # dado with carved panels
    y0, y1 = fy+.07, 1.52
    wood += [box("dado", [0, (y0+y1)/2, D/2], [W-.04, y1-y0, D-.06], W_),
             grp("panels", [box("sink", [0, 0, 0], [p-.13, y1-y0-.20, .09], DK, mode="sub"), ], at=[0, (y0+y1)/2, D-.03], repeat=lin(n, 1, 1, p, 0, 0), mode="sub"),
             grp("carving", [box("diamond", [0, 0, -.012], [.24, .24, .05], WL, rotate=[0, 0, 45]), box("diamond_in", [0, 0, .014], [.15, .15, .03], DK, rotate=[0, 0, 45], mode="sub"),
                             ball("boss", [0, 0, .006], [.13, .13, .09], WL), grp("leaves", [ball("leaf", [.15, 0, -.012], [.09, .055, .05], WL, mirror="x"), ball("leaf_v", [0, .19, -.012], [.055, .10, .05], WL), ball("leaf_d", [0, -.19, -.012], [.055, .10, .05], WL)])],
                 at=[0, (y0+y1)/2, D-.045], repeat=lin(n, 1, 1, p, 0, 0)),
             box("side_sink", [W/2-.02, (y0+y1)/2, D/2+.02], [.09, y1-y0-.20, D-.26], DK, mode="sub", mirror="x"),
             box("rail", [0, y1+.05, D/2+.01], [W+.08, .11, D+.02], WL, round=.15)]
    # lattice storey
    l0, l1 = y1+.105, 2.50; ym = (l0+l1)/2; hh = l1-l0
    lat = [grp("d1", [box("bar", [0, 0, 0], [.038, hh*1.6, .045], W_)], rotate=[0, 0, 40], repeat=lin(7, 1, 1, .135, 0, 0)),
           grp("d2", [box("bar", [0, 0, 0], [.038, hh*1.6, .040], WL)], rotate=[0, 0, -40], repeat=lin(7, 1, 1, .135, 0, 0))]
    wood += [grp("bay", [grp("bars", lat, at=[0, ym, D-.06]), box("clip", [0, ym, D-.06], [p-.02, hh+.04, .2], W_, mode="intersect")], repeat=lin(n, 1, 1, p, 0, 0)),
             grp("side_bay", [grp("turn", [grp("bars", lat, at=[0, ym, 0]), box("clip", [0, ym, 0], [D-.14, hh+.04, .2], W_, mode="intersect")], rotate=[0, 90, 0])], at=[W/2-.06, 0, D/2+.01], mirror="x")]
    post = lathe("post", [0, ym, 0], [[.062, -hh/2], [.062, -hh*.34], [.038, -hh*.30], [.066, -hh*.12], [.040, hh*.22], [.036, hh*.30], [.062, hh*.34], [.062, hh/2]], WL)
    wood += [grp("mullions", [post], at=[0, 0, D-.05], repeat=lin(n+1, 1, 1, p, 0, 0)), grp("rear_posts", [box("p", [0, ym, .09], [.11, hh, .10], W_)], at=[W/2-.06, 0, 0], mirror="x"),
             grp("arches", [box("a", [0, l1-.05, D-.05], [p, .17, .09], W_), cyl("c", [0, l1-.22, D-.05], p/2-.045, .3, DK, axis="z", mode="sub")], repeat=lin(n, 1, 1, p, 0, 0)),
             box("head", [0, l1+.06, D/2+.01], [W+.04, .12, D+.02], W_),
             box("dentil", [0, l1+.15, D+.01], [.09, .07, .08], WL, repeat=lin(17, 1, 1, W/17, 0, 0)),
             box("eave", [0, l1+.15, D/2], [W, .08, D-.02], DK),
             box("cornice", [0, l1+.24, D/2+.04], [W+.24, .11, D+.16], WL, round=.2)]
    roof = [box("cap", [0, l1+.33, D/2+.02], [W+.14, .09, D+.08], TC_D),
            box("slope_bed", [0, l1+.40, .28], [W+.10, .10, .60], TC_D, rotate=[14, 0, 0]),
            grp("tiles", [rod("t", (0, l1+.56, .04), (0, l1+.39, D+.06), .068, TC), rod("lip", (0, l1+.405, D+.01), (0, l1+.385, D+.075), .082, TC_L)], repeat=lin(17, 1, 1, W/17, 0, 0)),
            box("flush", [0, 3.0, .6], [4, 2, 1.2], TC, mode="intersect")]
    about = ("Closed colonial balcony. Mass: a timber box on a heavy floor beam carried by four scrolled corbels. Panelled dado with a carved rosette in each of five bays; above it a lattice storey behind turned mullions and small arched heads; "
             "dentil cornice and a little tiled roof. Cut: panel sinks, arches, corbel scrolls. Repeats across five bays, flat back against the wall.")
    return about, tags("balcony", ["wooden balcony", "colonial balcony", "closed balcony", "lattice balcony", "oriel", "mirador"], "wall", {"Wood": M("cedar", finish=["carved"]), "Tile": M("roof_tile")}, **TOWN), \
        [L("Wood", wood, .65), L("Tile", roof, .75)]


def octa(n, a, y0, y1, c, **k):
    """Upright eight-sided prism, faces at apothem a, one facing +z."""
    h, ym = y1-y0, (y0+y1)/2
    return grp(n, [box("a", [0, ym, 0], [2*a, h, 2*a], c), grp("t", [box("b", [0, ym, 0], [2*a, h, 2*a], c)], rotate=[0, 45, 0], mode="intersect")], **k)


def fountain_courtyard():
    S_, SL, SD = "#b0a58c", "#c6bca2", "#877d6b"
    WH, BL, YE, GR = "#e4dcc6", "#2f5793", "#d6a232", "#4f8a6a"
    A = 1.40
    stone = [octa("step", A+.22, 0, .13, SD), octa("foot", A+.08, .13, .22, S_),
             octa("wall", A, .22, .62, S_), octa("rim_bed", A+.05, .62, .68, SD), octa("rim", A+.11, .68, .78, SL),
             octa("hollow", A-.20, .24, 1.2, "#7d7564", mode="sub")]
    s = 2*A*math.tan(math.pi/8)
    for i in range(8):
        stone.append(grp(f"pier{i}", [box("p", [s/2, .42, A-.0], [.13, .42, .10], SL, round=.15)], rotate=[0, 45*i, 0]))
    stone += [lathe("pedestal", [0, .76, 0], [[.40, -.58], [.38, -.46], [.22, -.40], [.17, -.20], [.27, .05], [.16, .28], [.13, .45], [.24, .54], [.26, .58]], SL),
              lathe("bowl", [0, 1.46, 0], [[.14, -.16], [.34, -.11], [.56, .00], [.66, .09], [.70, .11], [.70, .17]], S_),
              lathe("bowl_in", [0, 1.55, 0], [[0, -.12], [.30, -.08], [.52, .00], [.61, .09], [.62, .20]], "#7d7564", mode="sub"),
              grp("gadroons", [rod(f"g{i}", (.24*math.sin(i*math.pi/8), 1.33, .24*math.cos(i*math.pi/8)), (.60*math.sin(i*math.pi/8), 1.49, .60*math.cos(i*math.pi/8)), .045, SL, round=1) for i in range(16)]),
              lathe("stem", [0, 1.72, 0], [[.16, -.28], [.10, -.18], [.07, -.02], [.13, .08], [.08, .16], [.07, .22], [.17, .27], [.19, .31]], SL),
              lathe("urn", [0, 2.14, 0], [[.12, -.12], [.19, -.05], [.18, .03], [.09, .09], [.06, .13], [.10, .17], [0, .24]], S_),
              grp("spouts", [grp(f"s{i}", [rod("pipe", (0, 2.10, .14), (0, 2.09, .27), .035, S_), cyl("hole", [0, 2.09, .27], .016, .08, SD, axis="z", mode="add")], rotate=[0, 90*i, 0]) for i in range(4)])]
    tiles = []
    w = (s-.16)/3
    for i in range(8):
        cells = []
        for j in range(3):
            x = (j-1)*w; t = w-.022
            def pc(n, dx, dy, sz, c, d, rot=45, x=x): return box(n, [x+dx, .42+dy, A+d], [sz, sz, .03], c, rotate=[0, 0, rot])
            cells.append(box(f"tile{j}", [x, .42, A+.0], [t, .34, .03], WH))
            if j % 2 == 0:
                cells += [pc(f"d{j}", 0, 0, .15, BL, .006), pc(f"e{j}", 0, 0, .085, WH, .009), cyl(f"c{j}", [x, .42, A+.014], .035, .03, YE, axis="z"),
                          *[pc(f"k{j}{a}{b}", a*(t/2-.04), b*.13, .06, BL, .006) for a in (-1, 1) for b in (-1, 1)]]
            else:
                cells += [cyl(f"r{j}", [x, .42, A+.006], .11, .03, GR, axis="z"), cyl(f"r2{j}", [x, .42, A+.009], .075, .03, WH, axis="z"),
                          *[ball(f"p{j}{k}", [x+.048*math.cos(k*math.pi/2), .42+.048*math.sin(k*math.pi/2), A+.018], [.075, .048, .024] if k % 2 == 0 else [.048, .075, .024], BL) for k in range(4)],
                          cyl(f"c{j}", [x, .42, A+.02], .026, .025, YE, axis="z")]
        tiles.append(grp(f"face{i}", cells, rotate=[0, 45*i, 0]))
    about = ("Eight-sided courtyard fountain. Mass: a step, an octagonal basin wall with a moulded rim, hollowed. On every face three painted tiles between stone angle piers. In the middle a turned pedestal with a gadrooned bowl, a second stem and an urn with four spouts. Empty: water sockets.")
    return about, tags("fountain", ["courtyard fountain", "tiled fountain", "water basin", "spanish fountain", "talavera fountain", "plaza fountain"], "ground",
                       {"Stone": M("limestone", finish=["carved"]), "Tile": M("terracotta", finish=["glazed", "painted"])}, setting=["garden", "town"],
                       sockets={"basin": {"for": "water", "at": [0, .55, 0], "size": 2.3}, "bowl": {"for": "water", "at": [0, 1.56, 0], "size": 1.2},
                                **{f"spout_{i+1}": {"for": "water", "at": R([.28*math.sin(i*math.pi/2), 2.09, .28*math.cos(i*math.pi/2)]), "dir": R([math.sin(i*math.pi/2), -.3, math.cos(i*math.pi/2)]), "size": .05} for i in range(4)}}), \
        [L("Stone", stone, .85), L("Tile", tiles, .25)]


def serpent_head():
    """The feathered serpent head of he13's wall spout (without its wall block and ruff)."""
    import he13
    _, _, layers = he13.spout_serpent()
    return layers[0]["shapes"][1]["children"][-1]


def recolor(x, m):
    if isinstance(x, list): return [recolor(q, m) for q in x]
    y = dict(x)
    if "color" in y: y["color"] = m.get(y["color"], y["color"])
    if "children" in y: y["children"] = recolor(y["children"], m)
    return y


def column_serpent():
    C, CL, D, E = "#a59c86", "#b7ae97", "#565044", "#cfc7ad"
    head = recolor(serpent_head(), {"#8b9084": C, "#999e90": CL, "#4e5349": D, "#b3b4a2": E, "#2f332c": D})
    f = 2.12
    hd = grp("head", [head], at=[0, .73, .12], size=f)
    base = [box("base", [0, .07, .36], [1.10, .14, 1.62], C, round=.1), box("chin_rest", [0, .18, .52], [.56, .14, .80], C, round=.15)]
    r = .36
    shaft = [cyl("shaft", [0, 1.62, -.10], r-.02, 3.0, C), cyl("root", [0, .45, -.04], .44, .70, C, round=.2)]
    feathers = []
    for j in range(7):
        y = 1.32+j*.245; k = []
        for i in range(9):
            a = 40*i+(20 if j % 2 else 0)
            k.append(grp(f"f{i}", [almond("vane", [0, 0, 0], .115, .185, .055, CL, rotate=[0, 0, 0]),
                                   box("quill", [0, -.02, .035], [.022, .26, .035], D, mode="sub"),
                                   box("barb", [.048, -.035, .032], [.075, .017, .035], D, mode="sub", rotate=[0, 0, 42], mirror="x")], at=R([(r-.018)*math.sin(math.radians(a)), y, -.10+(r-.018)*math.cos(math.radians(a))]), rotate=[-7, a, 0]))
        feathers.append(grp(f"row{j}", k))
    bands = [cyl("band_low", [0, 1.09, -.10], r+.025, .08, CL, round=.3), cyl("band_top", [0, 3.00, -.10], r+.045, .10, CL, round=.3),
             grp("beads", [ball(f"b{i}", [(r+.045)*math.sin(i*math.pi/7), 3.00, -.10+(r+.045)*math.cos(i*math.pi/7)], .085, E) for i in range(14)])]
    top = [box("abacus", [0, 3.14, -.02], [.90, .18, .94], C, round=.06), box("tail", [0, 3.33, .22], [.62, .22, 1.38], CL, round=.12),
           grp("rattle", [box("ring", [0, 3.34, .96+.13*i], [.52-.09*i, .28-.04*i, .12], CL if i % 2 else E, round=.7) for i in range(3)]),
           grp("tail_feathers", [box("cut", [0, 3.44, .10+.19*i], [.90, .09, .035], D, rotate=[0, 0, 0], mode="sub") for i in range(4)], mode="sub"),
           grp("side_scale", [cyl("o", [.31, 3.33, -.22+.25*i], .075, .05, E, axis="x") for i in range(4)], mirror="x"),
           grp("side_eye", [cyl("h", [.34, 3.33, -.22+.25*i], .032, .08, D, axis="x") for i in range(4)], mode="sub", mirror="x")]
    about = ("Temple serpent column. Mass: a round feathered body standing upright behind a great serpent head that rests on the ground with its jaws open to the front; at the top an abacus and the tail turned forward as a bracket ending in rattles. "
             "Repeats: seven staggered rows of ribbed feathers. Head shared with the kit's serpent spout.")
    return about, tags("column", ["serpent column", "feathered serpent", "snake pillar", "quetzalcoatl column", "temple column", "maya column"], "ground", {"Stone": M("limestone", finish=["carved"], condition=["weathered"])}, depicts="serpent", **RUINS), \
        [L("Stone", base+shaft+feathers+bands+top+[hd], .85)]


# ================================================================ PART 2
def stairs_serpent():
    C, CL, D, E = "#a59c86", "#b7ae97", "#565044", "#cfc7ad"
    n, rise, run = 10, .20, .19
    W = 1.50; H = n*rise; zt = -run*n/2-.1
    steps = [box(f"step{i}", [0, rise*(n-i)/2, zt+run*i+run/2], [W+.04, rise*(n-i), run+.012], C if i % 2 else "#998f7a") for i in range(n)]
    nose = [box(f"nose{i}", [0, rise*(n-i)-.022, zt+run*(i+1)-.01], [W+.04, .045, .055], CL, round=.3) for i in range(n)]
    landing = [box("landing", [0, H/2, zt-.22], [W+.04, H, .46], C), box("landing_top", [0, H-.02, zt-.22], [W+.04, .05, .50], CL, round=.3)]
    zf_ = zt+run*n                      # front foot of the flight
    ang = math.atan2(rise, run); deg = math.degrees(ang)
    x = W/2+.20
    def rake(off, c, m="sub"):
        nx = np.array([0, math.cos(ang), math.sin(ang)])
        p = np.array([x, H, zt+run*0.4])+nx*(off+1.3)+np.array([0, -math.sin(ang), math.cos(ang)])*1.2
        return box("rake", R(p), [.6, 2.6, 3.8], c, rotate=[round(deg, 3), 0, 0], mode=m)
    cheek = grp("cheek", [box("stock", [x, (H+.3)/2, (zt-.45+zf_)/2], [.40, H+.3, zf_-zt+.45], CL), rake(.20, C),
                          box("top", [x, H+.30+.5, zt-.2], [.6, 1, 1.2], C, mode="sub")], mirror="x")
    groove = grp("cheek_groove", [box("g", [x, 1.2, (zt+zf_)/2], [.20, 2.4, zf_-zt+.2], D), rake(.14, D, "intersect"),
                                  box("z", [x, 1.2, (zt+zf_)/2], [.4, 2.3, zf_-zt-.34], D, mode="intersect")], mode="sub", mirror="x")
    # scales down the sloping tops
    L_ = math.hypot(H, run*n)
    scales = []
    for i in range(9):
        t = (i+.55)/10
        zz = zt+run*n*t; yy = H*(1-t)+.20/math.cos(ang)-.05
        scales.append(grp(f"scale{i}", [cyl("plate", [0, 0, 0], .15, .06, CL, round=.2), box("half", [0, 0, -.16], [.4, .2, .32], CL, mode="sub"),
                                        box("midrib", [0, .03, .06], [.035, .04, .17], C, round=.6)], at=R([x, yy, zz]), rotate=[round(deg, 2), 0, 0], mirror="x"))
    head = recolor(serpent_head(), {"#8b9084": C, "#999e90": CL, "#4e5349": D, "#b3b4a2": E, "#2f332c": D})
    heads = grp("heads", [grp("neck", [box("block", [x, .26, zf_-.05], [.46, .52, .40], CL, round=.12)]), grp("head", [head], at=[x, .355, zf_+.12], size=1.22)], mirror="x")
    base = [box("base", [0, .03, (zt-.45+zf_)/2], [2*x+.44, .06, zf_-zt+.45], "#8b826f")]
    about = ("Temple stair. Mass: ten steep steps with nosed treads and a landing at the head, between two broad sloping side walls with sunk channels and overlapping scale plates, each ending at the foot in a feathered serpent head with open jaws. Mirror x.")
    return about, tags("stairs", ["temple stairs", "pyramid stairs", "serpent stairs", "steps", "stone stairs", "maya stairs", "aztec stairs"], "ground", {"Stone": M("limestone", finish=["carved"], condition=["weathered"])}, depicts="serpent", **RUINS), \
        [L("Stone", base+steps+nose+landing+[cheek, groove]+scales+[heads], .85)]


def roof_thatch_hut():
    THc, TH2, TH3 = "#c2a05a", "#ab8a47", "#7d6232"
    ST_, W1, W2, DK = "#8f8a78", "#9a7040", "#83592f", "#4a3420"
    hx, a = 1.05, 1.55                                # half straight length, end radius (walls)
    def outline(off):
        r = a+off; Ls = 2*hx; arc = math.pi*r; per = 2*Ls+2*arc
        def f(s):
            s %= per
            if s < Ls: return (-hx+s, r, 0, 1)
            s -= Ls
            if s < arc: t = s/r; return (hx+r*math.sin(t), r*math.cos(t), math.sin(t), math.cos(t))
            s -= arc
            if s < Ls: return (hx-s, -r, 0, -1)
            s -= Ls; t = s/r; return (-hx-r*math.sin(t), -r*math.cos(t), -math.sin(t), -math.cos(t))
        return f, per
    def stad(n, r, y0, y1, c, **k):
        return grp(n, [box("mid", [0, (y0+y1)/2, 0], [2*hx+.004, y1-y0, 2*r], c), cyl("end", [hx, (y0+y1)/2, 0], r, y1-y0, c, mirror="x")], **k)
    stone = [stad("platform", a+.26, 0, .14, ST_), stad("platform_top", a+.17, .14, .22, "#a19c89")]
    rng = random.Random(3)
    f, per = outline(.24)
    for i in range(30):
        x, z, _, _ = f(i*per/30+rng.uniform(-.1, .1))
        stone.append(ball(f"rock{i}", [x, .09, z], [rng.uniform(.30, .46), .22, rng.uniform(.28, .40)], rng.choice(["#8f8a78", "#7d7868", "#a39d89"])))
    f, per = outline(0.0)
    n = int(per/.125)
    wattle = []
    door_w = .96
    for i in range(n):
        x, z, _, _ = f(i*per/n)
        if z > 0 and abs(x) < door_w/2+.04: continue
        wattle.append(cyl(f"stick{i}", [round(x, 3), 1.10, round(z, 3)], .062, 1.80+rng.uniform(-.03, .03), W1 if i % 3 else W2))
    core = grp("daub", [stad("o", a-.02, .2, 1.98, "#8a6a42"), stad("i", a-.14, .2, 2.2, DK, mode="sub"),
                        box("doorway", [0, 1.1, a], [door_w, 1.86, .8], DK, mode="sub")])
    rails = []
    for j, y in enumerate((.62, 1.55)):
        rails.append(grp(f"rail{j}", [stad("o", a+.085, y-.045, y+.045, DK), stad("i", a, y-.2, y+.2, DK, mode="sub"), box("gap", [0, y, a], [door_w+.1, .3, .6], DK, mode="sub")]))
    door = [box("jamb", [door_w/2+.05, 1.10, a+.02], [.14, 1.80, .24], DK, round=.2, mirror="x"), box("lintel", [0, 1.99, a+.04], [door_w+.44, .15, .28], W2, round=.2),
            box("sill", [0, .25, a+.06], [door_w+.2, .10, .36], DK, round=.2),
            grp("leaf", [box("stave", [0, 1.11, 0], [.115, 1.68, .06], W1, round=.3)], at=[0, 0, a-.12], repeat=lin(8, 1, 1, .12, 0, 0)),
            box("batten", [0, .66, a-.075], [.92, .09, .05], DK, repeat=lin(1, 2, 1, 0, .92, 0))]
    # thatch: overlapping courses, each a slab of the hip cross-section, ragged below
    y_e, y_r = 1.78, 4.35; re = a+.48; m = 6; step = (y_r-y_e)/m
    thatch = []
    for i in range(m):
        y0 = y_e+i*step; y1 = y0+step+.14
        r0 = re-(re-.16)*(i/m)**1.08; r1 = max(.10, re-(re-.16)*((i+1.15)/m)**1.08-.14)
        col = THc if i % 2 == 0 else TH2
        h = y1-y0; th = math.atan2(r0-r1, h)
        mid = grp("mid", [box("stock", [0, (y0+y1)/2, 0], [2*hx+.01, h, 2*r0], col),
                          box("side", [0, (y0+y1)/2+math.sin(th), (r0+r1)/2+math.cos(th)], [2*hx+.2, h+3, 2], col, rotate=[round(-math.degrees(th), 3), 0, 0], mode="sub", mirror="z")])
        ends = lathe("end", [0, (y0+y1)/2, 0], [[r0, -h/2], [r1, h/2]], col)
        kids = [mid, grp("e", [ends], at=[hx, 0, 0], mirror="x")]
        # ragged eaves and straw grooves
        f, per = outline(r0-a)
        k = int(per/.34)
        for q in range(k):
            x, z, nx, nz = f((q+.5*(i % 2))*per/k)
            yaw = round(math.degrees(math.atan2(nx, nz)), 1)
            kids.append(box(f"tooth{q}", [round(x, 3), round(y0, 3), round(z, 3)], [.11, round(rng.uniform(.14, .26), 3), .24], TH3, rotate=[0, yaw, 45 if False else 0], mode="sub"))
        k = int(per/.42)
        for q in range(k):
            x, z, nx, nz = f((q+.3*(i % 3))*per/k)
            yaw = round(math.degrees(math.atan2(nx, nz)), 1)
            kids.append(grp(f"straw{q}", [box("g", [0, 0, 0], [.035, h*1.25, .07], TH3, rotate=[round(-math.degrees(th), 2), 0, 0])],
                            at=R([x-nx*(r0-r1)/2, (y0+y1)/2, z-nz*(r0-r1)/2]), rotate=[0, yaw, 0], mode="sub"))
        thatch.append(grp(f"course{i}", kids))
    thatch += [cyl("ridge", [0, y_r+.07, 0], .19, 2*hx+.34, TH2, axis="x", round=.5),
               grp("ridge_ties", [cyl("tie", [0, y_r+.07, 0], .215, .10, TH3, axis="x", round=.3)], repeat=lin(5, 1, 1, .52, 0, 0))]
    pegs = [grp("cross", [rod("a", (0, y_r-.12, .30), (0, y_r+.42, -.16), .042, DK, mirror="z")], repeat=lin(4, 1, 1, .52, 0, 0))]
    about = ("Maya house on a low stone platform. Mass: an oval (two straight sides, round ends) wall of upright wattle sticks with daub behind and two binding rails, and a steep palm thatch roof built as six overlapping courses with ragged edges and straw grooves. "
             "A doorway with timber jambs, lintel and stick door. Ridge roll with ties and crossed pegs. Hollow inside.")
    return about, tags("house", ["thatched house", "maya house", "thatch hut", "hut", "village house", "cottage", "peasant house"], "ground",
                       {"Stone": M("limestone"), "Wood": M("lumber", hollow=True), "Thatch": M("thatch", hollow=True), "Door": M("lumber")}, setting=["home", "farm"],
                       parts={"door": {"layers": ["Door"], "joint": "hinge", "pivot": [-door_w/2, .25, a-.12], "axis": [0, 1, 0]}}), \
        [L("Stone", stone, .95), L("Wood", [core]+wattle+rails+door[:3], .85), L("Door", door[3:], .85), L("Thatch", thatch+pegs, .95)]


def bridge_rope():
    G, G2, G3 = "#b69a5c", "#9b8046", "#c9b070"
    half = 3.0; deck = 1.25; sag = .46
    yd = lambda x: deck-sag*(1-(x/(half-.55))**2) if abs(x) < half-.55 else deck
    yh = lambda x: yd(x)+.80+.16*min(1, abs(x)/(half-.55))**2
    xs = np.linspace(-(half-.45), half-.45, 13)
    cable = lambda n, z, f, r, c: spl(n, [(float(x), f(float(x)), z, r) for x in xs], c)
    rope = [cable("floor_cable_c", 0, lambda x: yd(x)-.02, .085, G2), cable("floor_cable", .36, yd, .10, G), cable("floor_cable_b", -.36, yd, .10, G),
            cable("rail", .55, yh, .085, G3), cable("rail_b", -.55, yh, .085, G3)]
    n = 30
    for i in range(n):
        x = -(half-.62)+2*(half-.62)*i/(n-1); d = (yd(x+.05)-yd(x-.05))/.1
        rope.append(box(f"mat{i}", [round(x, 3), round(yd(x)+.075, 3), 0], [2*(half-.62)/(n-1)*.93, .085, .90], [G, G2, G3][i % 3], round=.75, rotate=[0, 0, round(math.degrees(math.atan(d)), 2)]))
    m = 11
    pts = [-(half-.66)+2*(half-.66)*i/(2*m) for i in range(2*m+1)]
    for z, sgn in ((1, 1), (-1, -1)):
        for i in range(2*m):
            a, b = pts[i], pts[i+1]
            lo, hi = (a, b) if i % 2 == 0 else (b, a)
            rope.append(rod(f"net{'f' if z > 0 else 'b'}{i}", (lo, yd(lo), .38*sgn), (hi, yh(hi), .55*sgn), .040, G2 if i % 2 else G))
    # end wraps on the anchor posts
    stone = []; wood = []
    x0 = half-.62
    for sg in (-1, 1):
        cx = sg*(half-.33)
        stone.append(grp(f"abut{sg}", [box("body", [cx, .54, 0], [.76, 1.08, 1.60], "#8f8d84"), box("top", [cx, 1.135, 0], [.82, .13, 1.66], "#a5a398", round=.2),
                                       *[box(f"bed{j}", [cx, y, 0], [2, .03, 3], "#5a574e", mode="seam", blend=.025) for j, y in enumerate((.36, .72))],
                                       *[box(f"head{j}{q}", [cx+dx, .18+.36*j, 0], [.03, .36, 3], "#5a574e", mode="seam", blend=.025) for j, q, dx in ((0, 0, .06), (1, 0, -.18), (1, 1, .2), (2, 0, .03))],
                                       *[box(f"zh{j}", [cx, .18+.36*j, z], [3, .36, .03], "#5a574e", mode="seam", blend=.025) for j, z in ((0, -.3), (0, .35), (1, 0), (2, -.35), (2, .3))]]))
        for z in (-.55, .55):
            stone.append(box(f"post{sg}{z}", [sg*(half-.40), 1.65, z], [.26, .95, .26], "#8f8d84", round=.25))
            rope += [cyl(f"wrap{sg}{z}{j}", [sg*(half-.40), yh(half)-.0+.085*(j-1), z], .175, .075, G if j % 2 else G3, round=.7) for j in range(3)]
            rope.append(spl(f"tail{sg}{z}", [(sg*(half-.45), yh(half), z, .085), (sg*(half-.40), yh(half), z, .085)], G3))
        for z in (-.36, .36):
            rope.append(cyl(f"sill{sg}{z}", [sg*(half-.55), deck+.02, z], .14, .16, G2, axis="x", round=.5))
    about = ("Andean grass rope bridge. Two stone abutments with anchor posts; three thick floor cables and two handrail cables sagging between them; a floor of thirty rolled grass mats; zigzag side ties from deck to handrail; rope lashings round the posts.")
    return about, tags("bridge", ["rope bridge", "grass bridge", "suspension bridge", "inca bridge", "hanging bridge"], "ground", {"Rope": M("grass"), "Stone": M("granite")}, setting=["mountain", "road"]), \
        [L("Rope", rope, .95), L("Stone", stone, .9)]


# ---------------------------------------------------------------- First Nations plank house
CED = ["#a4653c", "#96592f", "#b0734a", "#9d6036"]
CD, CL_, GAP, ROPE_ = "#6b3d22", "#bd8456", "#3f2413", "#c0a06a"
BLK, RED, BG, CRM = "#26231f", "#a33529", "#4a8f80", "#d9b97e"


def plank_body(seed, rails_front=True):
    """3 x 3.2 x .4: a sill and a head beam, wide split boards between them with adze scoops, lashed rails."""
    rng = random.Random(seed)
    ws = [rng.uniform(.8, 1.2) for _ in range(7)]; k = 3.0/sum(ws); x = -1.5
    boards, scoops = [], []
    for i, w in enumerate(ws):
        w *= k; t = .24+(.03 if i % 2 else 0)
        boards.append(box(f"board{i}", [round(x+w/2, 4), 1.6, 0], [round(w-(.012 if 0 < i < 6 else .0), 4), 2.80, t], CED[i % 4]))
        for j, dx in enumerate((-.22, .22)):
            m = 5 if j else 6
            for side in (1,) if rails_front else (-1,):
                scoops.append(box(f"adze{i}{j}{side}", [round(x+w/2+dx*w, 3), 1.6+rng.uniform(-.06, .06), side*(t/2+.012)], [.11, .22, .026], ["#8c5432", "#804b2c", "#99603d", "#855030"][i % 4], round=.9, mode="sub", repeat=lin(1, m, 1, 0, .44, 0)))
        x += w
    core = box("core", [0, 1.6, 0], [3.0, 2.80, .10], GAP)
    frame = [box("sill", [0, .13, 0], [3.0, .26, .40], CD), box("sill_groove", [0, .26, .2], [3.2, .05, .05], GAP, mode="sub", rotate=[45, 0, 0], mirror="z"),
             box("head", [0, 3.07, 0], [3.0, .26, .40], "#8a5130"), box("head_groove", [0, 2.94, .2], [3.2, .05, .05], GAP, mode="sub", rotate=[45, 0, 0], mirror="z")]
    return [core]+boards+scoops+frame


def lashed_rails(sides, ys=(.82, 2.34)):
    wood, rope = [], []
    for s in sides:
        for y in ys:
            wood.append(cyl(f"rail{s}{y}", [0, y, s*.175], .068, 3.0, "#8a5130", axis="x"))
            for x in (-1.14, -.38, .38, 1.14):
                rope.append(grp(f"lash{s}{y}{x}", [rod(f"t{d}", (d*.055-.05, -.10, s*.040), (d*.055+.05, .10, s*.040), .022, ROPE_, round=1) for d in (-1, 0, 1)]+
                                [rod("over", (-.09, -.085, s*.012), (-.09, .085, s*.012), .02, ROPE_, round=1)], at=[x, y, s*.175]))
                rope.append(cyl(f"loop{s}{y}{x}", [x, y, s*.175], .082, .15, ROPE_, axis="x", round=.35))
    return wood, rope


def wall_plank_cedar():
    wood, rope = lashed_rails((1, -1))
    body = plank_body(5)
    about = ("Plank house wall. Mass: seven wide split cedar boards of uneven width set into a grooved sill and head beam. Cut: rows of adze scoops. Added: two round rails on each face lashed with cedar rope. Ends flat, sockets at the ends.")
    return about, tags("wall", ["plank wall", "cedar wall", "wooden wall", "longhouse wall", "plank house wall", "timber wall"], "ground", {"Wood": M("cedar", finish=["carved"]), "Rope": M("rope")}, sockets=walls(), **TOWN), \
        [L("Wood", body+wood, .8), L("Rope", rope, .95)]


def whale():
    """Crest-style whale facing +x in the x-y plane, painted relief on a face at z = 0 (front +z)."""
    def slab(d, c): return box("slab", [0, 1.6, d/2-.05], [2.94, 2.6, d+.1], c, mode="intersect")
    def layer(n, shapes, d, c): return grp(n, [grp("s", shapes), slab(d, c)])
    def st(n, pts, c): return spl(n, [(x, y, 0, r) for x, y, r in pts], c)
    def cyl_(n, x, y, r, c): return cyl(n, [x, y, 0], r, .3, c, axis="z")
    def ov(n, x, y, w, h, c, tl=0): return ovoid(n, [x, y, 0], w, h, c, .3, (0, 0, tl))
    black = [ov("head", .66, 1.60, 1.40, 1.12, BLK),
             st("body", [(.55, 1.66, .50), (.02, 1.62, .46), (-.45, 1.54, .30), (-.80, 1.50, .17), (-1.0, 1.50, .14)], BLK),
             st("fluke_up", [(-.92, 1.52, .15), (-1.12, 1.72, .19), (-1.27, 2.00, .16), (-1.28, 2.30, .08), (-1.20, 2.45, .015)], BLK),
             st("fluke_down", [(-.92, 1.48, .15), (-1.12, 1.28, .19), (-1.27, 1.00, .16), (-1.28, .70, .08), (-1.20, .55, .015)], BLK),
             st("dorsal", [(.10, 1.90, .28), (-.02, 2.25, .22), (-.17, 2.55, .15), (-.34, 2.76, .07), (-.50, 2.83, .012)], BLK),
             st("fin", [(.18, 1.20, .20), (-.02, .90, .24), (-.28, .68, .18), (-.55, .60, .07), (-.68, .62, .012)], BLK)]
    wood = "#b0734a"
    cuts = [st("tail_notch", [(-1.55, 1.50, .24), (-1.26, 1.50, .06), (-1.16, 1.50, .012)], wood)]
    black_ = grp("black", [grp("s", black), grp("notch", cuts, mode="sub"), slab(.014, BLK)])
    cream = [ov("eye_white", .74, 1.82, .66, .46, CRM), ov("mouth_field", .80, 1.29, 1.12, .28, CRM),
             st("dorsal_in", [(.04, 2.10, .075), (-.05, 2.34, .055), (-.19, 2.55, .022)], CRM),
             cyl_("blow", .38, 2.10, .085, CRM)]
    red = [st("brow_red", [(.40, 2.06, .03), (.66, 2.17, .055), (.98, 2.11, .04), (1.16, 1.98, .015)], RED),
           st("lip_up", [(.22, 1.44, .045), (.55, 1.48, .055), (1.00, 1.47, .055), (1.34, 1.42, .025)], RED),
           st("lip_low", [(.22, 1.44, .045), (.35, 1.16, .055), (.75, 1.09, .055), (1.12, 1.11, .045), (1.30, 1.18, .02)], RED),
           st("dorsal_red", [(.10, 2.02, .045), (.02, 2.28, .035), (-.09, 2.44, .012)], RED),
           st("fin_red", [(.08, 1.08, .085), (-.12, .84, .085), (-.34, .71, .045), (-.46, .68, .012)], RED),
           ov("tail_joint", -.93, 1.50, .28, .24, RED),
           st("fluke_red_up", [(-1.10, 1.74, .045), (-1.23, 2.00, .055), (-1.24, 2.22, .012)], RED), st("fluke_red_down", [(-1.10, 1.26, .045), (-1.23, 1.00, .055), (-1.24, .78, .012)], RED),
           cyl_("blow_in", .38, 2.10, .048, RED)]
    green = [ov("eye_socket", 1.14, 1.76, .14, .30, BG, -10), ov("joint", -.10, 1.62, .60, .52, BG, 6),
             st("back_u", [(-.32, 2.02, .022), (-.55, 1.88, .05), (-.68, 1.68, .04), (-.70, 1.56, .012)], BG),
             st("belly_u", [(-.32, 1.22, .022), (-.55, 1.30, .05), (-.68, 1.38, .04), (-.72, 1.46, .012)], BG),
             st("cheek_u", [(.20, 1.98, .02), (.10, 1.78, .05), (.14, 1.58, .045), (.28, 1.56, .015)], BG)]
    top = [ov("iris_ring", .74, 1.83, .42, .34, BLK), ov("joint_in", -.10, 1.62, .42, .36, BLK, 6), ov("tail_joint_in", -.93, 1.50, .14, .11, BLK),
           *[box(f"tooth{i}", [.42+.155*i, 1.362, 0], [.095, .12, .3], CRM, round=.5, rotate=[0, 0, 0]) for i in range(6)],
           *[box(f"tooth_b{i}", [.50+.155*i, 1.215, 0], [.095, .12, .3], CRM, round=.5) for i in range(5)]]
    top2 = [ov("glint", .80, 1.86, .12, .10, CRM), ov("joint_eye", -.10, 1.62, .26, .22, CRM, 6), cyl_("x", -.93, 1.50, .025, CRM)]
    top3 = [ov("joint_pupil", -.08, 1.62, .13, .12, RED, 6)]
    layers = [black_, layer("cream", cream, .022, CRM), layer("red", red, .022, RED), layer("green", green, .022, BG),
              layer("dark", [x for x in top if not x["name"].startswith("tooth")], .030, BLK), layer("teeth", [x for x in top if x["name"].startswith("tooth")], .030, CRM),
              layer("light", top2, .038, CRM), layer("pupil", top3, .046, RED)]
    return layers


def wall_plank_painted():
    wood, rope = lashed_rails((-1,), ys=(.82, 2.34))
    body = plank_body(9, rails_front=False)
    # a flat painting face: boards level at z .13 in front
    for b in body:
        if b["name"].startswith("board"): t = b["size"][2]; b["size"][2] = round(t/2+.13, 3); b["at"][2] = round((.13-t/2)/2, 3)
    art = grp("whale", whale(), at=[0, 0, .13])
    rng = random.Random(9); ws = [rng.uniform(.8, 1.2) for _ in range(7)]; k = 3.0/sum(ws); x = -1.5; joints = []
    for i, w in enumerate(ws[:-1]):
        x += w*k
        joints.append(box(f"split{i}", [round(x, 4), 1.6, .15], [.013, 2.68, .07], GAP, mode="sub"))
    about = ("Painted plank house front. Same boards and beams as the plain wall, rails lashed on the back. Across the boards a crest-style whale of our own design in flat raised paint: black body with tall fin, pectoral fin and flukes; ovoid eye, toothed mouth, ovoid joints and U forms in red, blue-green and cream. The board splits run through the paint.")
    return about, tags("wall", ["painted wall", "house front", "whale wall", "crest wall", "painted plank wall", "longhouse front"], "ground", {"Wood": M("cedar", finish=["painted"]), "Rope": M("rope")}, sockets=walls(), **TOWN), \
        [L("Wood", body+wood+[art]+joints, .7), L("Rope", rope, .95)]


def crest_face(wood, z=.36):
    """A carved and painted face, about .56 wide and .5 high round (0, 0), as layers of prisms along z."""
    def ov(n, x, y, w, h, c, tl=0, **k): return ovoid(n, [x, y, z-.1], w, h, c, .34, (0, 0, tl), **k)
    def st(n, pts, c, **k): return spl(n, [(x, y, z, r) for x, y, r in pts], c, **k)
    return [("black", .016, BLK, [st("brow", [(.02, .135, .022), (.09, .20, .048), (.19, .20, .052), (.255, .13, .02)], BLK, mirror="x"), ov("eye_line", .115, .065, .20, .14, BLK, -6, mirror="x"),
                                   st("lip", [(.0, -.085, .034), (.14, -.09, .036), (.23, -.12, .030), (.18, -.215, .034), (.0, -.225, .034)], BLK, mirror="x")]),
            ("red", .022, RED, [st("mouth", [(.0, -.152, .05), (.12, -.155, .05), (.17, -.158, .03)], RED, mirror="x"), ov("nostril", .045, -.028, .072, .056, RED, mirror="x"),
                                st("cheek", [(.25, .02, .012), (.215, -.055, .028), (.13, -.038, .012)], RED, mirror="x"), ov("crown", .0, .245, .12, .08, RED)]),
            ("green", .022, BG, [ov("socket", .115, .065, .165, .11, BG, -6, mirror="x")]),
            ("cream", .030, CRM, [ov("white", .115, .062, .125, .070, CRM, -6, mirror="x"), *[box(f"tooth{i}", [-.09+.06*i, -.153, z-.1], [.042, .056, .34], CRM, round=.3) for i in range(4)]]),
            ("pupil", .038, BLK, [ov("iris", .112, .063, .060, .056, BLK, mirror="x")]),
            ("nose", .045, wood, [st("bridge", [(0, .11, .020), (0, .03, .028), (0, -.02, .044)], wood)])]


def post_corner_cedar():
    W1_, W2_ = "#9a5b33", "#7c4728"
    r = .355
    body = [lathe("log", [0, 1.70, 0], [[.385, -1.70], [.362, -1.52], [.352, -.8], [.345, .3], [.335, 1.70]], W1_),
            grp("flutes", [rod(f"f{i}", ((r+.045)*math.sin(i*math.pi/7), .05, (r+.045)*math.cos(i*math.pi/7)), ((r+.035)*math.sin(i*math.pi/7), 2.42, (r+.035)*math.cos(i*math.pi/7)), .068, W2_, round=1) for i in range(14)], mode="sub")]
    Rb = r+.030; yc = 2.82
    band = [cyl("band", [0, yc, 0], Rb, .62, "#a96a3e", round=.04),
            cyl("collar_low", [0, yc-.34, 0], Rb+.025, .07, W2_, round=.4), cyl("collar_top", [0, yc+.34, 0], Rb+.025, .07, W2_, round=.4),
            box("saddle", [0, 3.43, 0], [1.0, .15, .24], GAP, mode="sub"), box("chip", [.30, .02, .30], [.14, .2, .14], W2_, mode="sub", rotate=[20, 45, 10])]
    faces = []
    for q in range(4):
        k = []
        for n, d, c, shapes in crest_face("#a96a3e", Rb):
            k.append(grp(n, [grp("s", shapes, at=[0, yc+.01, 0]), cyl("skin", [0, yc, 0], Rb+d, .60, c, mode="intersect"), box("front", [0, yc, .5], [.70, .7, .56], c, mode="intersect")]))
        faces.append(grp(f"face{q}", k, rotate=[0, 90*q, 0]))
    about = ("Corner post: a heavy round cedar log, slightly swelling to the foot. Cut: fourteen adze flutes, a saddle notch on top for the roof beam. Near the top a collared band carved with a painted face on each of four sides (one face turned four ways).")
    return about, tags("post", ["corner post", "cedar post", "house post", "log post", "pillar", "totem post"], "ground", {"Wood": M("cedar", finish=["carved", "painted"])}, sockets=POST, **TOWN), \
        [L("Wood", body+band+faces, .75)]


def door_oval_painted():
    D = .54; W = 1.76; H = 2.36
    ow, oh, oy = .98, 1.46, .90
    def ell(n, w, h, c, d=1.4, **k): return S("cylinder", n, [0, oy, 0], [w, d, h], c, rotate=[90, 0, 0], **k)
    hole = ell("hole", ow, oh, GAP, mode="sub")
    wood = [box("panel", [0, H/2, 0], [W-.28, H-.1, .26], "#b0734a"),
            box("splits", [.0, H/2, .14], [.012, H, .06], GAP, mode="sub", repeat=lin(4, 1, 1, .34, 0, 0)),
            box("jamb", [W/2-.09, H/2, 0], [.20, H, D], CD, round=.12, mirror="x"),
            box("lintel", [0, H-.02, 0], [W+.16, .20, D+.02], "#8a5130", round=.15),
            box("sill", [0, .08, 0], [W-.1, .16, D], CD, round=.12),
            grp("pegs", [cyl("peg", [0, 0, D/2], .040, .07, GAP, axis="z", round=.3, mirror="z")], at=[W/2-.09, H-.02, 0], mirror="x"),
            grp("jamb_grooves", [box("g", [W/2-.09, H/2-.05, D/2], [.045, H-.45, .06], GAP)], mode="sub", mirror="x"),
            hole,
            grp("rim", [ell("o", ow+.26, oh+.26, "#8a5130", D-.04, round=.15), ell("i", ow, oh, GAP, 1.4, mode="sub")]),
            grp("rim_line", [ell("o", ow+.14, oh+.14, GAP, .1), ell("i", ow+.09, oh+.09, GAP, .3, mode="sub")], at=[0, 0, (D-.04)/2], mode="sub")]
    z = .13
    def layer(n, shapes, d, c, mirror_="x"):
        return grp(n, [grp("s", shapes), box("slab", [0, H/2, z+d/2-.05], [W-.36, H, d+.1], c, mode="intersect"), ell("clear", ow+.26, oh+.26, c, mode="sub")])
    def ov(n, x, y, w, h, c, tl=0): return ovoid(n, [x, y, z], w, h, c, .3, (0, 0, tl), mirror="x")
    def st(n, pts, c): return spl(n, [(x, y, z, r) for x, y, r in pts], c, mirror="x")
    Y = 1.95
    paint = [layer("black", [st("brow", [(.03, Y+.13, .028), (.14, Y+.22, .058), (.38, Y+.23, .060), (.56, Y+.12, .025)], BLK), ov("eye", .27, Y+.04, .36, .21, BLK, -5),
                             st("side_u", [(.66, 1.55, .025), (.60, 1.35, .050), (.62, .80, .055), (.56, .45, .045), (.45, .28, .015)], BLK)], .014, BLK),
             layer("red", [st("side_in", [(.69, 1.42, .012), (.68, 1.10, .045), (.69, .72, .012)], RED), ov("low", .56, .30, .20, .17, RED), ov("crown", .0, Y+.26, .14, .10, RED),
                           st("cheek", [(.66, 2.0, .015), (.60, 1.80, .040), (.46, 1.72, .014)], RED)], .022, RED),
             layer("green", [ov("socket", .27, Y+.04, .30, .165, BG, -5), ov("nose", .065, 1.76, .10, .075, BG)], .022, BG),
             layer("cream", [ov("white", .27, Y+.037, .22, .10, CRM, -5), ov("low_eye", .56, .30, .09, .075, CRM)], .030, CRM),
             layer("iris", [ov("iris", .265, Y+.038, .10, .085, BLK), ov("low_pupil", .56, .30, .042, .036, BLK)], .040, BLK)]
    about = ("Plank house entrance: a heavy frame of two jambs, pegged lintel and sill round a plank panel; an oval opening with a raised rounded rim. Over and beside it painted relief in our own crest style: a pair of brows and ovoid eyes, U forms down the sides. Mirror x, painted on the front.")
    return about, tags("door", ["oval door", "house entrance", "painted doorway", "longhouse door", "doorway", "portal"], "opening", {"Wood": M("cedar", finish=["carved", "painted"])},
                       cut={"shape": "arch", "at": [0, .08, 0], "size": [1.30, 1.90]}, **TOWN), [L("Wood", wood+paint, .7)]


def roof_plank_section():
    W = 3.0; run, rise = 2.50, .95
    a = math.atan2(rise, run); deg = math.degrees(a); ln = math.hypot(run, rise)
    ca, sa = math.cos(a), math.sin(a)
    def at(s, up):                                   # s from the eave up the slope, up normal to it
        return [0, round(.24+s*sa+up*ca, 4), round(run/2-s*ca+up*sa, 4)]
    def on(n, kids, s, up, x=0, yaw=0, **k):
        p = at(s, up); return grp(n, [grp("turn", kids, rotate=[0, yaw, 0])], at=[x, p[1], p[2]], rotate=[round(deg, 3), 0, 0], **k)
    rng = random.Random(4)
    boards = []
    n = 10; p = W/n
    for i in range(n):
        x = -W/2+p*(i+.5); upper = i % 2
        w = p+.07 if upper else p+.02
        l = ln+rng.uniform(-.07, .07)
        k = [box("board", [0, 0, 0], [w if 0 < i < n-1 else p, .065, l], CED[i % 4]),
             box("gutter", [0, .045, 0], [w*.52, .05, l+.2], CD, round=.0, mode="sub"),
             box("adze", [0, .040, 0], [w*.40, .03, .07], CD, round=.8, mode="sub", repeat=lin(1, 1, 6, 0, 0, .40))]
        boards.append(on(f"board{i}", k, ln/2, .085 if upper else .03, x=round(x, 4)))
    hole_s = ln*.68
    smoke_cut = on("smoke_cut", [box("c", [0, 0, 0], [.58, .7, .50], GAP)], hole_s, .05, x=.15, mode="sub")
    purlins = [rod(f"purlin{i}", (-W/2-.06, at(s, -.085)[1], at(s, -.085)[2]), (W/2+.06, at(s, -.085)[1], at(s, -.085)[2]), .095, "#7c4728") for i, s in enumerate((.28, ln*.50, ln-.22))]
    rafters = [on("rafter", [box("r", [0, 0, 0], [.14, .13, ln-.2], GAP)], ln/2, -.20, x=x) for x in (-1.20, 1.20)]
    curb = [on("curb", [box("side", [.31, 0, 0], [.09, .11, .62], CD, mirror="x"), box("end", [0, 0, .29], [.70, .10, .09], CD, mirror="z")], hole_s, .15, x=.15)]
    # smoke board: hinged at the upper edge of the hole, propped open on a stick
    p0 = at(hole_s+.30, .22); tilt = -8
    lid = [grp("smoke_board", [box("b", [0, 0, .36], [.66, .065, .76], CL_), box("s", [0, .04, .36], [.014, .04, .8], GAP, mode="sub", repeat=lin(3, 1, 1, .17, 0, 0)),
                               box("batten", [0, .045, .36], [.70, .05, .09], CD, repeat=lin(1, 1, 2, 0, 0, .44))], at=[.15, p0[1], p0[2]], rotate=[tilt, 0, 0])]
    foot = at(hole_s-.33, .10); tipz = p0[2]+.66*math.cos(math.radians(tilt)); tipy = p0[1]-.66*math.sin(math.radians(tilt))
    prop = [rod("prop", (.34, foot[1], foot[2]), (.34, tipy, tipz), .038, "#c89a68", round=1)]
    poles = []
    for i, s in enumerate((ln*.22, ln*.90)):
        q = at(s, .20)
        poles.append(rod(f"pole{i}", (-W/2-.02, q[1], q[2]), (W/2+.02, q[1]+rng.uniform(-.02, .02), q[2]), .072, "#8a5a36", round=.3))
        poles.append(grp(f"pole_knots{i}", [cyl("k", [x, q[1], q[2]], .085, .09, "#7c4728", axis="x", round=.5) for x in (-.7, .55)]))
    stones = []
    for i, (x, s, sz) in enumerate(((-1.18, ln*.24, .30), (-.30, ln*.21, .25), (.72, ln*.235, .33), (-.90, ln*.89, .27), (1.05, ln*.88, .29), (-.85, ln*.55, .26))):
        cc = ["#8f8d84", "#7b7a73", "#a3a196"][i % 3]
        k = [ball("rock", [0, 0, 0], [sz*1.15, sz*.75, sz], cc)]
        for j in range(7):
            d = np.array([rng.uniform(-1, 1), rng.uniform(-.3, 1), rng.uniform(-1, 1)]); d /= np.linalg.norm(d)
            c_ = d*sz*(.34 if d[1] > .5 else .46)
            k.append(box(f"cut{j}", R(c_+d*.5), [1, 1, 1], cc, rotate=_face(d), mode="sub"))
        q = at(s, .20 if i < 5 else .16+sz*.2)
        stones.append(grp(f"stone{i}", k, at=[x, q[1]+(.07 if i < 5 else 0), q[2]]))
    about = ("Plank house roof section. Mass: ten long cedar boards running down a low pitch, raised and lowered by turns and each hollowed to a gutter, on three log purlins and two rafters. Held down by two poles and rough stones. A smoke hole with a curb and a board propped open over it. Adze scoops along the boards.")
    q = at(hole_s, .15)
    return about, tags("roof", ["plank roof", "wooden roof", "longhouse roof", "roof section", "smoke hole", "cedar roof"], "roof", {"Wood": M("cedar", finish=["carved"]), "Stone": M("stone")},
                       sockets={"smoke": {"for": "smoke", "at": [.15, q[1], q[2]], "size": .45}}, **TOWN), \
        [L("Wood", rafters+purlins+boards+[smoke_cut]+curb+lid+prop+poles, .8), L("Stone", stones, .9)]


def _face(d):
    """Rotation taking a box's +x... +y axis on to the direction d."""
    from he01 import frame
    return frame(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))


LA, FN = "latin_american/architecture/", "first_nations/architecture/"
TYPES = {"wall_inca_stone": LA+"walls", "wall_adobe_white": LA+"walls", "post_corner_stone": LA+"posts", "door_trapezoid": LA+"doors", "window_grille": LA+"windows",
         "arch_mission": LA+"arches", "balcony_carved": LA+"balconies", "fountain_courtyard": LA+"garden", "column_serpent": LA+"columns",
         "stairs_serpent": LA+"stairs", "roof_thatch_hut": LA+"buildings", "bridge_rope": LA+"bridges",
         "wall_plank_cedar": FN+"walls", "wall_plank_painted": FN+"walls", "post_corner_cedar": FN+"posts", "door_oval_painted": FN+"doors", "roof_plank_section": FN+"roofs"}

if __name__ == "__main__":
    memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t; (d / "candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / "candidates" / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"; json.dump(nums, open(memo, "w"))
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / "candidates" / f"{nums[t]}.json", "w"))
        print(t, nums[t], end="; ")
