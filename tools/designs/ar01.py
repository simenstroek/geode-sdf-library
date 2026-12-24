"""AR01: Korean house kit (13 architecture pieces) and Maori redos/new pieces.
Usage: python tools/designs/ar01.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from he02 import scaled
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, slope, ashlar, hip_roof, ring, _arc

ST, ST_D, ST_L = "#a09d95", "#75726b", "#b6b3a9"
W, W_D, W_L = "#84502f", "#5b341e", "#9a6440"
T, T_D, T_L = "#565b60", "#3f4347", "#70767b"
IR, PL, PAPER, MORT = "#33363a", "#ddd3bc", "#f4ecd6", "#cfc4a9"
GREEN, RED, OCHRE, BLUE, WHITE = "#4f8a6a", "#a63a2b", "#d29a3a", "#3d6a8c", "#e2d6b8"
BRICK, BRICK_D = "#a5543c", "#8c4432"
ARCH = {"setting": ["home", "town"]}


def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def M(**k): return {n: ({"material": v} if isinstance(v, str) else v) for n, v in k.items()}
def R(v): return [round(float(x), 4) for x in v]
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}
def wall_ends(half=1.5): return {"left": {"joins": "wall", "at": [-half, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [half, 0, 0], "dir": [1, 0, 0]}}


# ================================================================ walls and post
def wall_plaster_timber():
    stone = [box("footing", [0, .30, 0], [3.0, .60, .40], ST, round=0),
             ashlar("joints", 3.0, [0, .31, .60], [3, 2], .2, ST_D, j=.028, d=.04),
             box("big_a", [-.55, .16, .165], [.60, .27, .08], ST_L, round=.3, mirror="z"), box("big_b", [.78, .45, .165], [.50, .24, .08], ST_D, round=.3, mirror="z")]
    wood = [box("end_post", [1.42, 1.80, 0], [.16, 2.40, .38], W, mirror="x"),
            box("sill", [0, .68, 0], [3.0, .16, .40], W_D),
            box("head", [0, 2.88, 0], [3.0, .24, .40], W),
            box("head_groove", [0, 2.80, .2], [3.1, .022, .04], W_D, mode="sub", mirror="z"),
            box("stud", [0, 1.78, 0], [.18, 2.0, .36], W),
            box("mid_rail", [0, 1.62, 0], [2.72, .13, .34], W),
            box("top_rail", [0, 2.50, 0], [2.72, .08, .32], W_D),
            box("lower_stud", [.71, 1.15, 0], [.08, .84, .32], W_D, mirror="x"),
            grp("pegs", [cyl("peg", [0, 0, .185], .028, .04, W_L, axis="z", round=.3, mirror="z")], at=[0, 1.62, 0], repeat=lin(3, 1, 1, 1.40, 0, 0)),
            grp("sill_pegs", [cyl("peg", [0, 0, .215], .028, .04, W_L, axis="z", round=.3, mirror="z")], at=[0, .68, 0], repeat=lin(3, 1, 1, 1.40, 0, 0))]
    plaster = [box("panels", [0, 1.78, 0], [2.84, 2.06, .28], PL)]
    return ("Mass: granite footing, a dark timber frame and white plaster panels set back from it. Cut: coursed joints in the footing, a groove under the head beam. Repeats: pegs. "
            "Ends flat: half posts at both ends make one post in a row. Sockets at the ends.",
            tags("wall", ["hanok wall", "plaster wall", "timber frame wall", "house wall"], "ground", M(Stone="granite", Wood="pine", Plaster="plaster"), sockets=wall_ends(), **ARCH),
            [L("Stone", stone, .9), L("Wood", wood, .75), L("Plaster", plaster, .9)])


def wall_courtyard_tiled():
    r = random.Random(7); cols = ["#a09d95", "#8c877b", "#a89a80", "#7d7a73", "#b0a898", "#96826b"]
    stones = []; y = .03
    for i, h in enumerate([.56, .48, .42, .36, .32, .26, .20]):
        n = [4, 5, 5, 6, 6, 7, 8][i]; ws = [r.uniform(.65, 1.4) for _ in range(n)]; k = 3.0/sum(ws); x = -1.5+r.uniform(-.2, .2)
        for j in range(n):
            p = ws[j]*k; w, hh, c = p-.05, h-.04-r.uniform(0, .07), r.choice(cols)
            cx, cy, dz = x+p/2, y+h/2+r.uniform(-.02, .02), r.uniform(.07, .095); x += p
            turn = [0, 0, round(r.uniform(-7, 7), 1)]
            for xx in ([cx, cx+3.0] if cx-w/2 < -1.45 else [cx, cx-3.0] if cx+w/2 > 1.45 else [cx]):
                nm = f"s{i}_{j}_{len(stones)}"
                stones.append(box(nm, [xx, cy, .177], [w, hh, dz], c, round=r.uniform(.5, .8), rotate=turn, mirror="z"))
        y += h
    top = y+.02
    clip = box("ends", [0, 1.5, 0], [3.0, 3.2, 1], ST, mode="intersect")
    mortar = [box("core", [0, top/2, 0], [3.0, top, .38], MORT), box("cap_bed", [0, top+.04, 0], [3.0, .10, .52], MORT)]
    ye = top+.09; D, H = .40, .20; p = .25
    tile = [slope("cap_slopes", 3.0, D, H, T_D, T, t=.06, pitch=p, roll=.06, course=.20, at=[0, ye, 0], discs=False, clip=[box("low", [0, H/2, D/2], [3.2, H+.24, D+.2], T, mode="intersect")]),
            grp("eaves", [cyl("disc", [0, ye+.035, D+.005], .07, .07, T_L, axis="z", round=.15, repeat=lin(12, 1, 1, p, 0, 0)),
                          cyl("boss", [0, ye+.035, D+.045], .032, .035, T, axis="z", round=.5, repeat=lin(12, 1, 1, p, 0, 0))], mirror="z"),
            box("ridge", [0, ye+H+.035, 0], [3.0, .13, .19], T_L), box("ridge_line", [0, ye+H+.04, .095], [3.1, .018, .03], T_D, mode="sub", mirror="z"),
            cyl("ridge_roll", [0, ye+H+.115, 0], .072, 3.0, T, axis="x"),
            box("ridge_joints", [0, ye+H+.06, 0], [.016, .5, .5], T_D, mode="seam", blend=.01, repeat=lin(10, 1, 1, .3, 0, 0))]
    return ("Mass: a mortar core set with rounded field stones in courses on both faces, larger below, under a small two-slope tile coping with a ridge. Repeats: tile rows, eave discs, ridge joints; the stone courses run over the ends so copies repeat. Sockets at the ends.",
            tags("wall", ["courtyard wall", "stone wall", "garden wall", "damjang", "boundary wall"], "ground", M(Mortar="plaster", Stone="granite", Tile="roof_tile"), sockets=wall_ends(), **ARCH),
            [L("Mortar", mortar, .95), L("Stone", [grp("field", stones+[clip])], .9), L("Tile", tile, .7)])


def post_corner_hanok():
    stone = [box("pad", [0, .11, 0], [.68, .22, .68], ST, round=.07),
             box("block", [0, .32, 0], [.56, .22, .56], ST_L, round=.12),
             box("chip", [.34, .20, .34], [.13, .10, .13], ST_D, mode="sub", rotate=[35, 45, 0])]
    wood = [box("shaft", [0, 1.605, 0], [.46, 2.39, .46], W, round=.05),
            box("arris_x", [0, 1.50, 0], [.20, 1.90, .60], W_D, mode="seam", blend=.012),
            box("arris_z", [0, 1.50, 0], [.60, 1.90, .20], W_D, mode="seam", blend=.012)]
    for ax in ("x", "z"):
        q = (lambda a, b, c: [a, b, c]) if ax == "x" else (lambda a, b, c: [c, b, a])
        other = "z" if ax == "x" else "x"
        wood.append(grp(f"arm_{ax}", [box("beam", q(0, 2.67, 0), q(1.20, .22, .17), W_L, round=0),
                                      cyl("sweep_a", q(.56, 2.52, 0), .16, .5, W_D, axis=other, mode="sub"),
                                      cyl("sweep_b", q(-.56, 2.52, 0), .16, .5, W_D, axis=other, mode="sub"),
                                      cyl("tongue_a", q(.36, 2.535, 0), .07, .5, W_D, axis=other, mode="sub"),
                                      cyl("tongue_b", q(-.36, 2.535, 0), .07, .5, W_D, axis=other, mode="sub")]))
        wood.append(box(f"end_{ax}", q(.60, 2.70, 0), q(.05, .18, .19), GREEN, mirror=ax))
        wood.append(box(f"end_dot_{ax}", q(.625, 2.70, 0), q(.03, .08, .09), OCHRE, mirror=ax))
    wood += [box("capital_foot", [0, 2.81, 0], [.52, .08, .52], W_D, rotate=[180, 0, 0], cone=.2),
             box("capital", [0, 2.89, 0], [.56, .10, .56], GREEN, round=.04),
             box("band", [0, 2.89, 0], [.585, .035, .585], RED),
             box("top_x", [0, 3.01, 0], [.82, .18, .22], W), box("top_z", [0, 3.01, 0], [.22, .175, .82], W),
             box("top_end_x", [.405, 3.01, 0], [.03, .13, .16], RED, mirror="x"), box("top_end_z", [0, 3.01, .405], [.16, .13, .03], RED, mirror="z")]
    return ("Mass: a square timber on a two-step cut stone base, crossing bracket arms with swept ends, a painted capital block and beam stubs. Cut: arm undersides, arris grooves, a chip. Painted beam ends. Symmetry: x and z.",
            tags("post", ["corner post", "hanok post", "pillar", "timber post"], "ground", M(Stone="granite", Wood={"material": "pine", "finish": ["painted"]}), sockets={"post": {"joins": "wall", "at": [0, 0, 0]}}, **ARCH),
            [L("Stone", stone, .9), L("Wood", wood, .7)])


# ================================================================ window, door, column
def window_lattice():
    WW, H, f, dp = 1.40, 1.16, .09, .40
    iw, y0, y1 = WW-2*f, .11, H-f
    frame = [box("jamb", [WW/2-f/2, (y0+y1)/2, 0], [f, y1-y0+.04, dp], W, round=.03, mirror="x"),
             box("lintel", [0, H-f/2, 0], [WW+.06, f, dp+.02], W, round=.05),
             box("sill", [0, .075, 0], [WW+.10, .075, dp+.06], W_L, round=.08),
             box("apron", [0, .025, 0], [WW-.10, .06, dp-.02], W_D),
             grp("corbel", [box("c", [0, .025, 0], [.10, .05, dp+.06], W_D, round=.1)], at=[WW/2-.14, 0, 0], mirror="x"),
             box("bead", [iw/2+.005, (y0+y1)/2, dp/2], [.025, y1-y0, .05], W_D, mode="sub", mirror="x")]
    layers = [L("Wood", frame, .7)]
    parts = {}; mats = {"Wood": {"material": "pine"}}
    z = .10
    for side, s in (("left", -1), ("right", 1)):
        lw = iw/2-.004; cx = s*iw/4; h = y1-y0-.008; ym = (y0+y1)/2; sw = .055
        wood = [box("stile", [cx+d*(lw/2-sw/2), ym, z], [sw, h, .06], W_L, round=.08) for d in (-1, 1)]
        wood += [box("rail_t", [cx, ym+h/2-sw/2, z], [lw-.08, sw, .056], W_L), box("rail_b", [cx, ym-h/2+sw/2, z], [lw-.08, sw, .056], W_L)]
        inner = lw-2*sw
        wood.append(box("upright", [cx, ym, z+.004], [.030, h-.08, .034], W, repeat=lin(5, 1, 1, inner/6, 0, 0)))
        for i, (cy, m) in enumerate(((ym+h/2-sw-.085, 2), (ym, 3), (ym-h/2+sw+.085, 2))):
            wood.append(box(f"cross{i}", [cx, cy, z], [inner+.02, .030, .030], W, repeat=lin(1, m, 1, 0, .085, 0)))
        xr = s*.075
        metal = [cyl("plate", [xr, ym, z+.038], .042, .02, IR, axis="z", round=.3),
                 grp("ring", [cyl("o", [xr, ym-.05, z+.058], .048, .018, IR, axis="z", round=.3), cyl("i", [xr, ym-.05, z+.058], .028, .1, IR, axis="z", mode="sub")]),
                 ball("staple", [xr, ym-.004, z+.05], .032, IR)]
        paper = [box("sheet", [cx, ym, z-.028], [lw-.06, h-.06, .016], PAPER)]
        layers += [L(f"Wood_{side}", wood, .7), L(f"Paper_{side}", paper, .95), L(f"Metal_{side}", metal, .4, 1)]
        mats.update({f"Wood_{side}": {"material": "pine"}, f"Paper_{side}": {"material": "paper"}, f"Metal_{side}": {"material": "iron"}})
        parts[f"{side}_leaf"] = {"layers": [f"Wood_{side}", f"Paper_{side}", f"Metal_{side}"], "joint": "hinge", "pivot": [R([s*iw/2])[0], 0, z], "axis": [0, 1, 0]}
    return ("Mass: a deep timber frame with a proud sill and lintel, two hinged leaves with paper behind a fine lattice. Repeats: uprights and three bands of cross rails. Cut: bead groove. Added: ring pulls.",
            tags("window", ["lattice window", "paper window", "hanok window", "shutters"], "opening", mats, parts=parts, cut={"shape": "rect", "at": [0, .06, 0], "size": [WW-f, H-f/2-.06]}, **ARCH), layers)


def door_plank_iron():
    H, f = 2.20, .15; wi = .60
    frame = [box("jamb", [wi+f/2, 1.08, 0], [f, 2.02, .42], W, round=.04, mirror="x"),
             box("jamb_groove", [wi+.035, 1.10, .21], [.022, 2.0, .05], W_D, mode="sub", mirror="x"),
             box("threshold", [0, .09, 0], [1.66, .18, .46], W_D, round=.08),
             box("lintel", [0, 2.11, 0], [1.72, .18, .46], W, round=.05),
             grp("tusks", [box("t", [0, 2.11, .235], [.11, .11, .05], W_L, round=.15), cyl("peg", [0, 2.11, .27], .025, .04, W_D, axis="z")], at=[.66, 0, 0], mirror="x")]
    layers = [L("Wood", frame, .75)]; mats = {"Wood": {"material": "pine"}}; parts = {}
    z = .06; y0, y1 = .186, 2.02
    for side, s in (("left", -1), ("right", 1)):
        w = wi-.006; cx = s*wi/2; ym = (y0+y1)/2
        wood = [box("boards", [cx, ym, z], [w, y1-y0, .075], W_L),
                box("seams", [cx, ym, z], [.004, 3, 1], W_D, mode="seam", blend=.016, repeat=lin(2, 1, 1, w/3, 0, 0)),
                box("back_battens", [cx, ym, z-.05], [w-.08, .12, .05], W, round=.1, repeat=lin(1, 3, 1, 0, .66, 0))]
        iron = []
        for i, y in enumerate((.42, 1.08, 1.78)):
            iron += [box(f"band{i}", [cx, y, z+.04], [w-.02, .095, .028], IR, round=.1),
                     ball(f"studs{i}", [cx, y, z+.058], [.05, .05, .038], "#565a5f", repeat=lin(4, 1, 1, w/4.2, 0, 0))]
        xr = s*.14; yr = 1.34
        iron += [box("plate", [xr, yr, z+.042], [.14, .14, .022], IR, rotate=[0, 0, 45]), ball("boss", [xr, yr, z+.055], .06, "#565a5f"),
                 grp("ring", [cyl("o", [xr, yr-.085, z+.070], .09, .026, "#4b4f54", axis="z", round=.4), cyl("i", [xr, yr-.085, z+.070], .062, .2, IR, axis="z", mode="sub")])]
        layers += [L(f"Wood_{side}", wood, .75), L(f"Metal_{side}", iron, .5, 1)]
        mats.update({f"Wood_{side}": {"material": "pine"}, f"Metal_{side}": {"material": "iron", "hollow": True}})
        parts[f"{side}_leaf"] = {"layers": [f"Wood_{side}", f"Metal_{side}"], "joint": "hinge", "pivot": [s*wi, 0, z], "axis": [0, 1, 0]}
    return ("Mass: a heavy frame with high threshold and overhanging lintel, two leaves of three boards. Joints: board seams. Added: three iron bands each with domed nails, ring pulls on diamond plates. Mirrored leaves that swing on the jambs.",
            tags("door", ["plank door", "storeroom door", "iron bound door", "double door", "hanok door"], "opening", mats, parts=parts, cut={"shape": "rect", "at": [0, 0, 0], "size": [1.34, 2.11]}, **ARCH), layers)


def column_round_stone_base():
    stone = [box("pad", [0, .08, 0], [.72, .16, .72], ST, round=.08),
             lathe("drum", [0, .29, 0], [[.34, -.14], [.345, -.09], [.33, 0], [.29, .08], [.25, .12], [.235, .14]], ST_L),
             ring("groove", .215, .235, .40, .325, ST_D, mode="sub")]
    wood = [lathe("shaft", [0, 1.55, 0], [[.205, -1.14], [.218, -.6], [.215, -.1], [.20, .5], [.18, 1.0], [.175, 1.09]], W),
            cyl("foot_band", [0, .47, 0], .222, .09, W_D, round=.15),
            cyl("paint_low", [0, 2.28, 0], .198, .06, WHITE), cyl("paint_green", [0, 2.42, 0], .203, .22, GREEN), cyl("paint_red", [0, 2.34, 0], .207, .05, RED),
            cyl("paint_ochre", [0, 2.53, 0], .207, .04, OCHRE), cyl("paint_blue", [0, 2.59, 0], .198, .08, BLUE),
            grp("petals", [ball("p", [0, 0, 0], [.09, .16, .05], OCHRE), ball("p2", [0, 0, .016], [.045, .10, .04], RED)], at=[0, 2.45, 0], repeat=rad(8, .198)),
            box("capital_foot", [0, 2.70, 0], [.46, .14, .46], W_D, rotate=[180, 0, 0], cone=.24),
            box("capital", [0, 2.815, 0], [.48, .09, .48], GREEN, round=.04), box("capital_line", [0, 2.815, 0], [.50, .03, .50], RED),
            box("arm_x", [0, 2.93, 0], [.98, .15, .17], W_L), box("arm_z", [0, 2.93, 0], [.17, .145, .60], W_L),
            cyl("sweep_a", [.47, 2.82, 0], .12, .3, W_D, axis="z", mode="sub"), cyl("sweep_b", [-.47, 2.82, 0], .12, .3, W_D, axis="z", mode="sub"),
            box("arm_end", [.49, 2.955, 0], [.03, .11, .19], GREEN, mirror="x"), box("arm_dot", [.505, 2.955, 0], [.025, .05, .08], OCHRE, mirror="x")]
    return ("Mass: a square stone pad, a swelling drum base and a round red-brown pillar with a slight entasis, painted bands with lotus petals, a tapered capital and a bracket arm. Repeats: petals round the neck. Cut: base groove, arm sweeps.",
            tags("column", ["pillar", "round pillar", "temple column", "post"], "ground", M(Stone="granite", Wood={"material": "pine", "finish": ["painted"]}), setting=["palace", "shrine", "home"]),
            [L("Stone", stone, .9), L("Wood", wood, .6)])


# ================================================================ roofs
def eave_ends(ye, D, n, p, mirror=None):
    return grp("eave_ends", [cyl("disc", [0, ye+.045, D+.005], .074, .09, T_L, axis="z", round=.12, repeat=lin(n, 1, 1, p, 0, 0)), cyl("boss", [0, ye+.045, D+.055], .036, .04, T, axis="z", round=.5, repeat=lin(n, 1, 1, p, 0, 0)),
                             grp("drips", [cyl("lip", [0, ye+.085, D-.01], .150, .055, T_L, axis="z"), cyl("lip_cut", [0, ye+.135, D-.01], .135, .2, T_L, axis="z", mode="sub"), box("lip_clip", [0, ye-.02, D], [p-.12, .16, .4], T_L, mode="intersect")], repeat=lin(n-1, 1, 1, p, 0, 0))], **({"mirror": mirror} if mirror else {}))


def roof_giwa_section():
    D, H, WR = 1.60, .95, 3.0; p = WR/11
    sag = .06*math.hypot(D, H); zc, yc, RS = _arc(D, H, sag)
    under = lambda z: yc-math.sqrt((RS+.09)**2-(z-zc)**2)
    ye = .22
    wood = []
    a, b = (ye+under(.45)-.065, .45), (ye+under(1.40)-.055, 1.40)
    g = (b[0]-a[0])/(b[1]-a[1])
    e0, e1 = (ye+under(.05)-.075, .05), (b[0]+g*.16, b[1]+.16)
    xs = [(-5+i)*.29 for i in range(11)]
    for i, x in enumerate(xs):
        m = (ye+under(.8)-.075, .8)
        wood += [rod(f"rafter{i}a", (x, e0[0], e0[1]), (x, m[0], m[1]), .055, W), rod(f"rafter{i}b", (x, m[0], m[1]), (x, e1[0], e1[1]), .055, W)]
    gg = math.atan2(e1[0]-m[0], e1[1]-m[1])
    d = (0, math.sin(gg), math.cos(gg))
    end = lambda k: (0, e1[0]+d[1]*k, e1[1]+d[2]*k)
    wood += [grp("ends", [rod("green", end(-.07), end(.012), .062, GREEN), rod("red", end(.0), end(.022), .045, RED), rod("eye", end(.01), end(.032), .022, WHITE)], repeat=lin(11, 1, 1, .29, 0, 0))]
    wood += [box("purlin_back", [0, ye+under(.18)-.20, .18], [WR, .17, .17], W_D),
             box("purlin_front", [0, ye+under(1.10)-.185, 1.10], [WR, .15, .15], W_D),
             box("eave_board", [0, ye+under(1.54)+.005, 1.54], [WR, .06, .07], W_D, rotate=[round(-math.degrees(gg), 1), 0, 0])]
    tile = [slope("Slope", WR, D, H, T_D, T, t=.09, pitch=p, roll=.072, course=.27, at=[0, ye, 0], discs=False, mirror=None),
            eave_ends(ye+.01, D, 11, p),
            box("ridge_low", [0, ye+H+.07, .07], [WR, .16, .26], T_L), box("ridge_groove", [0, ye+H+.07, .20], [WR+.1, .022, .04], T_D, mode="sub"),
            box("ridge_mid", [0, ye+H+.17, .07], [WR, .07, .29], T),
            cyl("ridge_roll", [0, ye+H+.24, .07], .085, WR, T_L, axis="x"),
            box("ridge_joints", [0, ye+H+.2, .07], [.016, .35, .6], T_D, mode="seam", blend=.012, repeat=lin(10, 1, 1, .3, 0, 0))]
    low = min(e1[0]-.07, ye-.09)
    lift = [grp("up", s, at=[0, -low, -.8]) for s in (tile, wood)]
    return ("Mass: one curved tiled slope with a stacked ridge, rafters and two purlins under it. Repeats: round tile rows, course joints, eave discs and drip tiles, rafters with painted ends. Sides flat so sections repeat in a row.",
            tags("roof", ["giwa roof", "tiled roof", "roof section", "hanok roof"], "roof", M(Tile="roof_tile", Wood={"material": "pine", "finish": ["painted"]}), setting=["home", "palace", "town"]),
            [L("Tile", [lift[0]], .7), L("Wood", [lift[1]], .75)])


def roof_hip_corner():
    c, x0, H, sag, pitch = 1.30, -1.30, .95, .10, .28
    ce = c+.16
    u = lambda v: max(0., min(1., (v-x0)/(ce-x0)))
    lift = lambda v: .55*u(v)**3
    edge = lambda v: c+.16*u(v)**3
    def surf(v, z):                       # front slope: v along the eave, z toward it
        ze = edge(v); t = max(0., min(1., (ze-z)/(ze-x0)))
        return lift(v)*(1-t)**1.5+H*t-sag*math.sin(math.pi*t)
    tile, wood = [], []
    n = int((ce-.06-x0)/pitch); NS = 4
    def both(front, pt): return pt if front else (pt[2], pt[1], pt[0])
    for i in range(n+1):
        v = x0+pitch*(i+.5)
        if v > ce-.05: break
        ze, zb = edge(v), max(x0, min(v+.02, edge(v)-.12))
        ns = max(1, min(NS, round((ze-zb)/.5)+1))
        zs = [ze+(zb-ze)*k/ns for k in range(ns+1)]
        for front in (True, False):
            tag = f"{'f' if front else 's'}{i}"
            for k in range(ns):
                z1, z2 = zs[k], zs[k+1]; y1, y2 = surf(v, z1), surf(v, z2)
                ang = math.degrees(math.atan2(y2-y1+.025, z1-z2)); ln = math.hypot(z1-z2, y2-y1)+.035
                mid = both(front, (v, (y1+y2)/2+.008, (z1+z2)/2))
                size = [pitch+.012, .09, ln] if front else [ln, .09, pitch+.012]
                rot = [round(ang, 2), 0, 0] if front else [0, 0, round(-ang, 2)]
                tile.append(box(f"pan{tag}_{k}", R(mid), R(size), T_D if (k+i) % 2 else "#474b50", rotate=rot, round=.05))
            vr = v+pitch*.5
            if vr < ce-.12:
                zr, zq = edge(vr), min(vr+.02, edge(vr)-.08)
                pts = [both(front, (vr, surf(vr, z)+.065, z))+(.062,) for z in [zr+(zq-zr)*k/5 for k in range(6)]]
                tile.append(spl(f"roll{tag}", pts, T))
                y0 = surf(vr, zr)
                tile.append(rod(f"disc{tag}", both(front, (vr, y0+.065, zr-.03)), both(front, (vr, y0+.06, zr+.045)), .078, T_L, round=.1))
                tile.append(rod(f"boss{tag}", both(front, (vr, y0+.06, zr+.03)), both(front, (vr, y0+.06, zr+.07)), .036, T_D, round=.4))
            ye_ = surf(v, ze)
            tile.append(box(f"drip{tag}", R(both(front, (v, ye_-.025, ze+.005))), R([.17, .11, .045] if front else [.045, .11, .17]), T_L, round=.35))
            # rafter with painted end, fanning toward the corner
            if i % 1 == 0 and v > x0+.05:
                ze2 = edge(v)-.13; a = (v, surf(v, ze2)-.10, ze2)
                vb = v if v < .1 else .1+(v-.1)*.30
                zi = min(vb+.1, .15) if v > .1 else max(-.55, v-.35) if v < .3 else .15
                zi = max(x0+.1, min(zi, .2))
                b = (vb, surf(vb, max(zi, vb))-.12 if vb < c else .2, zi)
                wood.append(rod(f"raf{tag}", both(front, b), both(front, a), .056, W))
                d = [q-p for p, q in zip(b, a)]; m = math.sqrt(sum(q*q for q in d)); d = [q/m for q in d]
                at = lambda k, a=a, d=d: tuple(a[j]+d[j]*k for j in range(3))
                wood.append(rod(f"rg{tag}", both(front, at(-.09)), both(front, at(.012)), .064, GREEN))
                wood.append(rod(f"rr{tag}", both(front, at(0)), both(front, at(.022)), .044, RED))
                wood.append(rod(f"rw{tag}", both(front, at(.01)), both(front, at(.032)), .022, WHITE))
    # hip ridge along the diagonal, sweeping up to the corner
    hv = [x0+(ce-.16-x0)*k/6 for k in range(7)]
    hp = lambda dy, r: [(v, surf(v, v)+dy+(.07*u(v)**6), v, r) for v in hv]
    tile += [spl("hip_bed", hp(.07, .125), T_D), spl("hip_mid", hp(.19, .092), T_L), spl("hip_roll", hp(.28, .068), T)]
    ev = hv[-1]; ey = surf(ev, ev)+.19+.07*u(ev)**6
    tile += [rod("hip_end", (ev, ey, ev), (ev+.08, ey+.015, ev+.08), .15, T_L, round=.12), rod("hip_boss", (ev+.07, ey+.015, ev+.07), (ev+.11, ey+.02, ev+.11), .075, T_D, round=.4),
             ball("apex", [x0+.03, H+.20, x0+.03], [.34, .36, .34], T_L)]
    cy = surf(ce-.2, ce-.2)
    wood += [rod("hip_rafter", (-.1, surf(-.1, -.1)-.16, -.1), (ce-.13, cy-.11, ce-.13), .095, W_D),
             rod("hr_end", (ce-.19, cy-.125, ce-.19), (ce-.08, cy-.095, ce-.08), .11, GREEN), rod("hr_dot", (ce-.10, cy-.10, ce-.10), (ce-.055, cy-.088, ce-.055), .065, OCHRE)]
    py = surf(.15, .15)-.30
    wood += [box("plate_f", [(x0+.3)/2, py, .15], [.3-x0, .20, .18], W_D), box("plate_s", [.15, py, (x0+.3)/2], [.18, .195, .3-x0], W_D),
             box("plate_end_f", [.31, py, .15], [.035, .14, .13], GREEN), box("plate_end_s", [.15, py, .31], [.13, .14, .035], GREEN),
             box("block", [.15, py+.14, .15], [.24, .16, .24], GREEN), box("king", [-.7, py+.2, .15], [.14, .3, .14], W), box("king2", [.15, py+.2, -.7], [.14, .3, .14], W)]
    low = py-.10
    return ("Mass: two tiled slopes meeting at a hip ridge, the eaves sweeping up and out to the corner, rafters with painted ends fanning below on crossing wall plates. Repeats: tile rows, eave discs, drip tiles, rafters. Symmetric about the diagonal.",
            tags("roof", ["roof corner", "hip roof", "giwa corner", "upturned eave", "hanok roof"], "roof", M(Tile="roof_tile", Wood={"material": "pine", "finish": ["painted"]}), setting=["palace", "shrine", "home"]),
            [L("Tile", [grp("up", tile, at=[0, -low, 0])], .7), L("Wood", [grp("up", wood, at=[0, -low, 0])], .75)])


def chimney_tiled():
    stone = [box("plinth", [0, .14, 0], [.98, .28, .78], ST, round=.07), box("joint", [.12, .14, 0], [.022, .5, 1.2], ST_D, mode="seam", blend=.012), box("chip", [.5, .27, .4], [.14, .1, .14], ST_D, mode="sub", rotate=[30, 40, 20])]
    bw, bd, y0, y1 = .76, .56, .28, 1.90; n = 12; h = (y1-y0)/n
    brick = [box("shaft", [0, (y0+y1)/2, 0], [bw, y1-y0, bd], BRICK),
             grp("beds", [box("o", [0, 0, 0], [bw+.1, .022, bd+.1], MORT), box("i", [0, 0, 0], [bw-.05, .1, bd-.05], MORT, mode="sub")], at=[0, (y0+y1)/2, 0], mode="sub", repeat=lin(1, n-1, 1, 0, h, 0))]
    for i in range(n):
        yy = y0+h*(i+.5); s = .19; off = 0 if i % 2 else s/2
        brick += [box(f"heads_f{i}", [off-s/4, yy, bd/2], [.02, h, .05], MORT, mode="sub", mirror="z", repeat=lin(4, 1, 1, s, 0, 0)),
                  box(f"heads_s{i}", [bw/2, yy, off-s/4], [.05, h, .02], MORT, mode="sub", mirror="x", repeat=lin(1, 1, 3, 0, 0, s))]
    brick += [box("cornice_a", [0, y1+.035, 0], [bw+.09, .07, bd+.09], BRICK_D), box("cornice_b", [0, y1+.105, 0], [bw+.18, .07, bd+.18], BRICK)]
    py = 1.22
    # a framed panel with a flower of four leaves on each broad face
    plaster = [grp("panel", [box("field", [0, py, bd/2], [.46, .56, .05], MORT, round=0)], mirror="z")]
    relief = [grp("face", [box("fo", [0, py, bd/2+.032], [.52, .62, .04], BRICK_D), box("fi", [0, py, bd/2+.032], [.42, .52, .1], BRICK_D, mode="sub")], mirror="z"),
              grp("flower", [ball("up", [0, py+.11, bd/2+.028], [.10, .18, .05], BRICK), ball("dn", [0, py-.11, bd/2+.028], [.10, .18, .05], BRICK),
                             ball("side", [.11, py, bd/2+.028], [.18, .10, .05], BRICK, mirror="x"), ball("eye", [0, py, bd/2+.038], [.085, .085, .05], BRICK_D),
                             box("corner", [.15, py+.19, bd/2+.028], [.07, .07, .03], BRICK_D, rotate=[0, 0, 45], mirror="x"), box("corner2", [.15, py-.19, bd/2+.028], [.07, .07, .03], BRICK_D, rotate=[0, 0, 45], mirror="x")], mirror="z")]
    ry = y1+.14
    tile = [box("soffit", [0, ry+.03, 0], [1.0, .06, .80], T_D), grp("cap", [hip_roof("hip", .62, .50, .30, T_D, T, hip=.055, pitch=.155, roll=.038, course=.16, t=.05), box("low", [0, .2, 0], [1.6, .6, 1.4], T, mode="intersect")], at=[0, ry+.05, 0])]
    pots = [grp("vent", [cyl("pot", [0, ry+.47, 0], .10, .24, "#8a5a44", round=.1), cyl("collar", [0, ry+.57, 0], .125, .05, "#a3694d", round=.2),
                         box("slot", [0, ry+.50, 0], [.05, .09, .4], "#3a2a22", mode="sub"), box("slot2", [0, ry+.50, 0], [.4, .09, .05], "#3a2a22", mode="sub"),
                         cyl("bore", [0, ry+.55, 0], .06, .2, "#3a2a22", mode="sub")])]
    return ("Mass: a brick shaft on a stone plinth, a corbelled cornice, a small hipped tile cap and a clay vent pot. Cut: brick joints, vent slots and bore. Added: framed flower panels on front and back. Smoke socket at the vent.",
            tags("chimney", ["brick chimney", "tiled chimney", "smoke stack", "flue"], "ground", M(Stone="granite", Brick="brick", Plaster="plaster", Brick_relief="brick", Tile="roof_tile", Terracotta="terracotta"),
                 sockets={"smoke": {"for": "smoke", "at": [0, round(ry+.6, 3), 0], "size": .12}}, setting=["home", "palace", "garden"]),
            [L("Stone", stone, .9), L("Brick", brick, .85), L("Plaster", plaster, .9), L("Brick_relief", relief, .85), L("Tile", tile, .7), L("Terracotta", pots, .85)])


# ================================================================ floor, stairs, bridge, lantern
def floor_maru():
    r = random.Random(3)
    stone, wood = [], []
    for i, x in enumerate((-1.36, 0, 1.36)):
        for j, z in enumerate((-.76, .76)):
            stone.append(grp(f"pad{i}{j}", [box("s", [0, .085, 0], [.36+r.uniform(-.03, .03), .17, .34], ST, round=.3, rotate=[0, r.uniform(-12, 12), 0])], at=[x, 0, z]))
            wood.append(box(f"post{i}{j}", [x, .31, z], [.17, .32, .17], W_D, round=.08))
    wood += [box("beam_front", [0, .52, .80], [3.0, .17, .18], W, round=.06, mirror="z"),
             box("beam_side", [1.41, .519, 0], [.18, .166, 1.44], W, round=.04, mirror="x"),
             box("joist", [.47, .522, 0], [.15, .162, 1.44], W, round=.04, mirror="x"),
             box("mid_tie", [0, .45, 0], [2.8, .08, .10], W_D)]
    for i, (cx, w) in enumerate(((-.933, .78), (0, .795), (.933, .78))):
        wood.append(grp(f"bay{i}", [box("deck", [0, .535, 0], [w+.02, .09, 1.44], W_L),
                                    box("seams", [0, .58, 0], [2, .006, .006], W_D, mode="seam", blend=.016, repeat=lin(1, 1, 5, 0, 0, .24))], at=[cx, 0, 0]))
    wood += [grp("pegs", [cyl("peg", [0, .606, 0], .028, .02, W_D, round=.3)], at=[0, 0, 0], repeat=lin(1, 1, 2, 0, 0, 1.60))]
    wood[-1] = grp("pegs", [cyl("peg", [.47, .606, .80], .028, .02, W_D, mirror="xz"), cyl("peg2", [1.41, .606, .80], .028, .02, W_D, mirror="xz")])
    wood += [box("front_groove", [0, .505, .89], [3.1, .022, .04], W_D, mode="sub", mirror="z")]
    return ("Mass: a raised board floor on short posts standing on field stones: an outer frame of beams, two joists making three bays of short cross boards. Joints: board seams. Cut: a groove along the outer beams. Symmetry: x and z.",
            tags("floor", ["veranda", "maru", "wooden deck", "porch", "platform"], "ground", M(Stone="granite", Wood="pine"), setting=["home", "palace"]),
            [L("Stone", stone, .9), L("Wood", wood, .7)])


def steps_stone():
    r = random.Random(5); h, tr, n = .19, .32, 4; D = 1.40; wi = 1.56
    stone = []
    for i in range(n):
        zf = D/2-i*tr
        cuts = [r.uniform(-.45, -.15), r.uniform(.2, .5)] if i % 2 == 0 else [r.uniform(-.12, .12)]
        stone.append(grp(f"step{i}", [box("slab", [0, i*h+h/2, (zf-D/2)/2], [wi, h, zf+D/2], [ST, "#a8a59c", "#9a978f", ST_L][i], round=0),
                                      box("under", [0, i*h+h*.30, zf], [wi+.1, h*.62, .06], ST_D, mode="sub"),
                                      *[box(f"j{k}", [x, i*h+h/2, zf-.1], [.014, h*1.2, .7], ST_D, mode="seam", blend=.016) for k, x in enumerate(cuts)],
                                      box("chip", [r.uniform(-.6, .6), i*h+h, zf], [.07, .06, .07], ST_D, mode="sub", rotate=[40, 35, 20])]))
    zfr = D/2+.06; y_hi, y_lo = n*h+.16, .30
    ang = math.degrees(math.atan2(y_hi-y_lo, zfr-(-D/2+.34)))
    mz, my = (zfr+(-D/2+.34))/2, (y_hi+y_lo)/2
    cheek = grp("cheek", [box("block", [0, .5, 0], [.24, 1.0, D+.06], ST_L, round=.02),
                          grp("slope", [box("cut", [0, 1.0, 0], [.6, 2.0, 3], ST_D)], at=[0, my, mz], rotate=[round(ang, 2), 0, 0], mode="sub"),
                          box("panel", [.14, .16, -.16], [.06, .17, .72], ST_D, mode="sub"),
                          cyl("drum", [0, .19, zfr-.10], .19, .30, ST, axis="x", round=.08),
                          cyl("drum_ring", [.16, .19, zfr-.10], .13, .05, ST_D, axis="x", mode="sub"),
                          cyl("drum_boss", [.13, .19, zfr-.10], .075, .07, ST_L, axis="x", round=.5),
                          rod("rail", (0, y_lo-.02, zfr-.10), (0, y_hi-.01, -D/2+.34), .075, ST),
                          box("top", [0, y_hi-.02, -D/2+.17], [.27, .13, .36], ST, round=.1)], at=[wi/2+.12, 0, 0])
    stone.append(grp("cheeks", [cheek], mirror="x"))
    return ("Mass: four granite steps with a shadow groove under each nosing and joints between the stones, between two cheek stones with a sloped roll and a drum end. Mirrored cheeks.",
            tags("stairs", ["stone steps", "staircase", "granite stairs", "temple steps"], "ground", M(Stone="granite"), setting=["shrine", "palace", "garden"]),
            [L("Stone", stone, .9)])


def bridge_arch_stone():
    half, wd = 2.5, 1.60
    top = lambda x: .66+.82*max(0, 1-(x/2.75)**2)   # deck height
    Rt = (2.5**2+(top(0)-top(2.5))**2)/(2*(top(0)-top(2.5))); yc = top(0)-Rt
    ac, ar = -.20, 1.22
    z = wd/2
    arc = lambda n, ro, w, c, zz, d, **k: grp(n, [cyl("o", [0, yc, zz], ro, d, c, axis="z"), cyl("i", [0, yc, zz], ro-w, d+.2, c, axis="z", mode="sub"), box("x", [0, 1.4, zz], [2*half, 2.0, d+.3], c, mode="intersect")], **k)
    body = [grp("mass", [cyl("hump", [0, yc, 0], Rt, wd, "#96938a", axis="z"), box("len", [0, 1.0, 0], [2*half, 2.0, 2], ST, mode="intersect")]),
            cyl("tunnel", [0, ac, 0], ar, wd+1, ST_D, axis="z", mode="sub"),
            ashlar("courses", 5.0, [0, .30, .60, .90, 1.20], [8, 7, 8, 7], z, ST_D, j=.028, d=.035),
            box("base_clear", [0, -.5, 0], [6, 1.0, 3], ST_D, mode="sub")]
    ringg = grp("voussoirs", [grp("face", [cyl("o", [0, ac, z], ar+.32, .10, ST_L, axis="z"), cyl("i", [0, ac, z], ar, .4, ST_L, axis="z", mode="sub"),
                                           grp("joints", [box("j", [0, 0, 0], [.022, .5, .3], ST_D)], at=[0, ac, z], repeat=rad(18, ar+.16, "z"), mode="sub"),
                                           box("y", [0, 1.0, z], [4, 2.0, .5], ST_L, mode="intersect")], mirror="z"),
                              box("keystone", [0, ac+ar+.17, z+.035], [.27, .42, .11], "#c2bfb4", round=.1, mirror="z"),
                              ball("key_boss", [0, ac+ar+.19, z+.095], [.15, .17, .09], ST, mirror="z")])
    deck = [arc("deck", Rt+.07, .12, ST_L, 0, wd+.16),
            grp("deck_joints", [box("j", [0, Rt, 0], [.02, .4, wd+.4], ST_D)], at=[0, yc, 0], mode="seam", blend=.014)]
    deck = [deck[0]]
    for i, x in enumerate((-2.1, -1.5, -.9, -.3, .3, .9, 1.5, 2.1)):
        a = math.asin(x/Rt)
        deck.append(box(f"dj{i}", [x, top(x)+.02, 0], [.018, .4, wd+.4], ST_D, mode="seam", blend=.016, rotate=[0, 0, round(-math.degrees(a), 2)]))
    rail = []
    zr = wd/2-.02
    surf = lambda x: yc+math.sqrt((Rt+.07)**2-x*x)
    rail.append(arc("kerb", Rt+.15, .10, ST, zr, .17))
    rail.append(arc("hand", Rt+.59, .105, ST_L, zr, .13))
    xs = (-2.40, -1.60, -.80, 0, .80, 1.60, 2.40)
    for i, x in enumerate(xs):
        y = surf(x)
        rail += [box(f"post{i}", [x, y+.30, zr], [.18, .62, .20], ST, round=.08),
                 box(f"cap{i}", [x, y+.63, zr], [.23, .07, .25], ST_L, round=.2),
                 ball(f"knob{i}", [x, y+.73, zr], [.15, .18, .15], ST_L), cyl(f"neck{i}", [x, y+.665, zr], .055, .05, ST_D)]
    for i, x in enumerate((-2.0, -1.2, -.4, .4, 1.2, 2.0)):
        y = surf(x)
        rail += [lathe(f"vase{i}", [x, y+.29, zr], [[.075, -.21], [.05, -.12], [.085, -.01], [.09, .05], [.035, .12], [.08, .19]], ST)]
    body += [ringg, grp("flat_base", [box("b", [0, -.5, 0], [6, 1.0, 3], ST_D)], mode="sub")]
    return ("Mass: a humped granite body pierced by one round arch, a deck slab following the hump, low railings each side. Cut: coursed joints, deck joints. Repeats: voussoir joints round the arch, posts with knobs, vase supports. Mirrored in z.",
            tags("bridge", ["arched bridge", "stone bridge", "footbridge", "rainbow bridge"], "ground", M(Stone={"material": "granite", "finish": ["carved"]}), setting=["garden", "palace", "road"]),
            [L("Stone", body+deck+[grp("rails", rail, mirror="z")], .9)])


def stone_lantern():
    C, CL, CD = "#bab7a8", "#cbc8ba", "#8a877c"
    sq = lambda n, y, w, h, c=C, **k: box(n, [0, y, 0], [w, h, w], c, **k)
    def petals(n, y, rr, sy, c=CL): return grp(n, [ball("p", [0, 0, 0], [.20, sy, .13], c)], at=[0, y, 0], repeat=rad(8, rr))
    def roof(n, y, w, h, lift):
        return grp(n, [sq("eave", y+.04, w, .08, C, round=.02),
                       box("slope", [0, y+.08+h/2-.004, 0], [w, h, w], C, cone=.62),
                       box("under", [0, y, 0], [w-.14, .03, w-.14], CD, mode="sub"),
                       grp("hips", [rod("hip", (w*.19, y+.08+h, w*.19), (w/2-.02, y+.085, w/2-.02), .038, CL, round=.4),
                                    rod("tip", (w/2-.05, y+.07, w/2-.05), (w/2+.015, y+.08+lift, w/2+.015), .045, CL, round=.6)], mirror="xz")])
    st = [sq("step", .08, .86, .16, CD, round=.04), sq("step2", .21, .68, .11, C, round=.05),
          petals("low_lotus", .28, .23, .13), cyl("base_drum", [0, .34, 0], .24, .12, C, round=.1),
          cyl("shaft", [0, .62, 0], .155, .50, C),
          lathe("drum", [0, .64, 0], [[.15, -.17], [.21, -.11], [.235, 0], [.21, .11], [.15, .17]], C),
          cyl("belt", [0, .64, 0], .25, .075, CL, round=.2), cyl("belt_line", [0, .64, 0], .262, .02, CD),
          cyl("collar_lo", [0, .42, 0], .19, .05, CL, round=.2), cyl("collar_hi", [0, .87, 0], .19, .05, CL, round=.2),
          petals("up_lotus", .93, .22, .15), sq("table", 1.03, .70, .12, CL, round=.05),
          grp("chamber", [sq("shell", 1.33, .50, .48, C, round=.02), sq("hollow", 1.33, .34, .36, CD, mode="sub"),
                          box("win_z", [0, 1.33, 0], [.24, .30, 1], CD, mode="sub", round=.0), box("win_x", [0, 1.33, 0], [1, .30, .24], CD, mode="sub"),
                          box("lip_z", [0, 1.135, .25], [.34, .035, .05], CL, mirror="z"), box("lip_x", [.25, 1.135, 0], [.05, .035, .34], CL, mirror="x")]),
          roof("roof", 1.56, 1.08, .24, .17),
          sq("neck", 1.93, .30, .12, CD), roof("roof2", 1.98, .54, .14, .09),
          cyl("seat", [0, 2.23, 0], .085, .08, C),
          lathe("bud", [0, 0, 0], [[.06, 2.25], [.105, 2.30], [.10, 2.35], [.06, 2.40], [.02, 2.44], [.001, 2.47]], CL)]
    st.insert(3, box("chip", [.43, .15, .43], [.15, .12, .15], CD, mode="sub", rotate=[35, 45, 10]))
    return ("Mass: a square Korean stone lantern: stepped base, lotus, a drum-waisted shaft, square open light chamber under a broad roof with upturned corners and a small second roof with a bud. Cut: chamber and four windows, a chip. Repeats: lotus petals. Symmetry x and z.",
            tags("lantern", ["stone lantern", "garden lantern", "temple lantern", "square lantern"], "ground", M(Stone={"material": "granite", "finish": ["carved"], "condition": ["weathered"]}),
                 sockets={"flame": {"for": "fire", "at": [0, 1.15, 0], "size": .12}}, setting=["shrine", "garden", "palace"]),
            [L("Stone", st, .9)])


TYPES = {t: f"korean/architecture/{d}" for d, ts in {"walls": "wall_plaster_timber wall_courtyard_tiled", "posts": "post_corner_hanok", "windows": "window_lattice", "doors": "door_plank_iron",
         "columns": "column_round_stone_base", "roofs": "roof_hip_corner roof_giwa_section chimney_tiled", "floors": "floor_maru", "stairs": "steps_stone", "bridges": "bridge_arch_stone", "garden": "stone_lantern"}.items() for t in ts.split()}
FUN = {t: globals()[t] for t in TYPES}


# ================================================================ part 2: Maori
import inspect
import numpy as np
from sdfkit import almond
from he01 import spl as rspl
from he02 import spiral, smooth
from na02 import poly
from na05 import twist
from fn02 import wrap as lash_
import ma03
RP, RP2 = "#c2a166", "#8f7342"
MW, MWL, MWD = "#8a4a2b", "#a9673c", "#43210f"
MB, MBD = "#e9dcb4", "#bda16c"


def Tm(is_, aka, layers, mount="held", scale=None, **k):
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
    if scale: t["scale"] = scale
    return t


def blade(n, path, t, c, fine=3):
    """A flat piece cut to a tapering curved outline: path (x, y, half width), one convex quad per step."""
    p = smooth(path, fine); m = len(p); L_, Rr = [], []
    for i, (x, y, w) in enumerate(p):
        a, b = p[max(i-1, 0)], p[min(i+1, m-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy)
        L_.append((x-dy/d*w, y+dx/d*w)); Rr.append((x+dy/d*w, y-dx/d*w))
    out = []
    for i in range(m-1):
        dx, dy = p[i+1][0]-p[i][0], p[i+1][1]-p[i][1]; d = math.hypot(dx, dy); ex, ey = dx/d*.0022, dy/d*.0022
        q = [(L_[i][0]-ex, L_[i][1]-ey), (Rr[i][0]-ex, Rr[i][1]-ey), (Rr[i+1][0]+ex, Rr[i+1][1]+ey), (L_[i+1][0]+ex, L_[i+1][1]+ey)]
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
        out.append(poly(f"{n}{i}", q, t, c))
    return grp(n, out)


def tri(n, a, b, c, t, col):
    q = [a, b, c]
    if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) < 0: q = q[::-1]
    return poly(n, q, t, col)


def hook_bone():
    path = [(.064, .338, .022), (.074, .292, .023), (.092, .232, .026), (.101, .160, .030), (.089, .088, .036), (.047, .040, .040), (-.012, .027, .041), (-.065, .056, .039), (-.093, .112, .033), (-.099, .170, .026), (-.092, .225, .017), (-.071, .288, .0008)]
    hook = [blade("bend", path, .044, MB),
            tri("barb", (-.084, .245), (-.082, .192), (-.026, .150), .034, MB),
            tri("barb_low", (-.088, .085), (-.112, .006), (-.050, .035), .038, MB),
            cyl("head", [.062, .358, 0], .037, .05, MB, axis="z", round=.35),
            tri("knob", (.085, .370), (.085, .335), (.130, .345), .036, MB),
            cyl("eye", [.060, .366, 0], .0135, .2, MBD, axis="z", mode="sub"),
            box("line", [.0, .03, .03], [.004, .004, .004], MB)]
    hook = hook[:-1]
    lash = [lash_("lash", (.089, .242), (.072, .302), .033, RP, .0135)]
    cord = [twist("up_a", [(.050, .368, .030), (.040, .42, .013), (.046, .50, .004), (.048, .556, 0)], .0105, RP, RP2, .05),
            twist("up_b", [(.064, .368, -.030), (.072, .42, -.013), (.064, .50, -.004), (.062, .556, 0)], .0105, RP, RP2, .05),
            rspl("through", [(.050, .366, .033, .010), (.058, .372, 0, .010), (.064, .366, -.033, .010)], RP),
            rspl("down", [(x, y, z, .010) for x, y, z in [(.050, .366, .032), (.066, .335, .034), (.075, .295, .032)]], RP)]
    lift = .001
    about = "Mass: a J cut from one flat plate of bone, broad at the bend and thinning to a sharp point. Added: a sharp inward barb, a barb under the bend, a bored head with a knob, flax lashing and a doubled line through the eye. Not symmetric."
    return (about, Tm("fishhook", ["matau", "bone hook", "fish hook", "fishing hook"], {"Bone": {"material": "bone", "finish": ["polished"]}, "Rope": {"material": "rope"}}, scale=3),
            [L("Bone", scaled([grp("h", hook, at=[0, lift, 0])], .80), .4), L("Rope", scaled([grp("c", lash+cord, at=[0, lift, 0])], .80), .9)])


def hook_composite():
    W_, W2, PT = "#a4683c", "#6e4022", "#83766a"
    shank = [rspl("shank", [(.135, .420, 0, .024), (.095, .300, 0, .027), (.052, .180, 0, .030), (.010, .085, 0, .032), (-.018, .050, 0, .030)], W_),
             rspl("splint", [(.140, .310, 0, .0125), (.105, .200, 0, .0135), (.070, .085, 0, .014), (.052, .035, 0, .011)], W2)]
    point = [blade("point", [(.012, .066, .027), (-.040, .033, .029), (-.092, .042, .029), (-.130, .085, .027), (-.142, .145, .022), (-.125, .202, .014), (-.075, .262, .0008)], .042, PT),
             tri("barb", (-.122, .220), (-.130, .166), (-.074, .158), .032, PT)]
    lash = [lash_("top", (.103, .325), (.130, .405), .037, RP, .0135), lash_("mid", (.028, .115), (.060, .200), .052, RP, .0135),
            lash_("tip", (-.050, .037), (-.008, .052), .038, RP, .012),
            rspl("toggle", [(.135, .41, 0, .010), (.150, .455, 0, .010), (.163, .470, 0, .010), (.176, .455, 0, .010), (.163, .425, 0, .010), (.140, .405, 0, .010)], RP2),
            twist("line", [(.163, .468, 0), (.182, .52, 0), (.190, .575, 0)], .012, RP, RP2, .05)]
    about = "Mass: a wooden shank with a splint beside it and a flat dark horn point lashed to its foot, cut to a sharp upturned tip with a sharp barb. Added: three flax lashings, a cord eye and the line. Not symmetric."
    return (about, Tm("fishhook", ["composite hook", "wooden hook", "lure hook", "trolling hook", "fish hook"], {"Wood": {"material": "lumber", "finish": ["polished"]}, "Horn": {"material": "horn", "finish": ["polished"]}, "Rope": {"material": "rope"}}, scale=2),
            [L("Wood", scaled(shank, .80), .45), L("Horn", scaled(point, .80), .3), L("Rope", scaled(lash, .80), .9)])


def fire_sticks():
    A_, A2, B_ = "#8a5531", "#5c3620", "#b4814e"
    def stick(n, x, y1, r, c): return lathe(n, [x, y1/2, 0], [[r*.55, -y1/2], [r, -y1/2+.012], [r*1.08, -.02], [r*.95, y1/2-.03], [r*.8, y1/2-.008], [r*.45, y1/2]], c)
    def twig(n, a, b, r, c): return rspl(n, [(*a, r), ((a[0]+b[0])/2, (a[1]+b[1])/2+.006, 0, r*.72), (*b, .0048)], c)
    xa, xb = -.050, .050
    wood_a = [stick("hearth", xa, .44, .022, A_), box("char", [xa, .10, .022], [.016, .08, .016], A2, mode="sub", round=.9),
              twig("fork_l", (xa-.012, .345, 0), (xa-.050, .405, 0), .0105, A2), twig("fork_r", (xa+.008, .360, 0), (xa+.034, .418, 0), .009, A2)]
    wood_b = [stick("drill", xb, .41, .0165, B_),
              twig("spur", (xb+.008, .275, 0), (xb+.058, .300, 0), .0095, A2), twig("spur_back", (xb-.006, .275, 0), (xb-.030, .262, 0), .0085, A2),
              twig("low", (xb-.008, .105, 0), (xb-.034, .148, 0), .0095, A2), twig("low_out", (xb+.008, .105, 0), (xb+.044, .085, 0), .0085, A2)]
    rope_ = [lash_("wrap_a", (xa, .318), (xa, .372), .029, RP, .0125), lash_("wrap_b", (xb, .248), (xb, .298), .024, RP, .0125), lash_("wrap_c", (xb, .085), (xb, .128), .024, RP, .012),
             twist("join", [(xa+.022, .325, .016), (-.012, .262, .022), (.014, .236, .022), (xb-.016, .262, .016)], .0078, RP, RP2, .042)]
    about = "Mass: two separate sticks side by side, a stout grooved hearth stick and a thinner paler drill, each with flax wraps binding short forked twigs, joined by one sagging cord."
    return (about, Tm("fire_starter", ["fire sticks", "fire plough", "kindling sticks", "fire drill"], {"Wood": {"material": "lumber"}, "Rope": {"material": "rope"}}),
            [L("Wood", wood_a+wood_b, .8), L("Rope", rope_, .9)])


_src = inspect.getsource(ma03.kete_patterned)
_src = _src.replace('cyl("pb", [0, .2, -.065+.30], .30, .6, LINE, mode="intersect")]', 'cyl("pb", [0, .2, -.065+.30], .30, .6, LINE, mode="intersect"),\n        cyl("lf", [0, .14, (.089-.017)-.60], .60, 1, LINE, axis="x", mode="intersect"), cyl("lb", [0, .14, -(.089-.017)+.60], .60, 1, LINE, axis="x", mode="intersect")]')
_src = _src.replace("zc = min(zc, .056)", "zc = min(zc, .048)").replace('handle("hf", .078), handle("hb", -.078)', 'handle("hf", .064), handle("hb", -.064)')
assert '"lf"' in _src
_ns = dict(vars(ma03)); exec(_src, _ns)
kete_patterned = _ns["kete_patterned"]


def flute_putorino():
    H, rm = .46, .050
    def rad_(y): t = (y-.235)/.235; return max(.0, .015+(rm-.015)*max(0, 1-abs(t)**1.8))
    ys = [.0, .012, .04, .08, .13, .18, .235, .29, .34, .38, .41, .425]
    body = [lathe("body", [0, .235, 0], [[round(rad_(y), 4), y-.235] for y in ys], MW),
            box("join", [0, .2, 0], [.3, .6, .0035], MWD, mode="seam", blend=.006),
            cyl("bore_low", [0, .0, 0], .009, .08, MWD, mode="sub"),
            # a carved head on top, mouth at the very end
            ball("head", [0, .437, 0], [.064, .062, .058], MW), cyl("crest", [0, .462, 0], .021, .018, MWL, round=.3), cyl("blow", [0, .475, 0], .011, .05, MWD, mode="sub"),
            grp("eyes", [ball("socket", [.015, .443, .028], [.022, .016, .016], MWD, mode="sub"), ball("eye", [.015, .443, .022], [.012, .010, .010], "#cfe0d8")], mirror="x"),
            box("brow", [.015, .455, .025], [.027, .008, .012], MWL, rotate=[0, 0, 24], mirror="x"),
            almond("mouth_h", [0, .418, .028], .019, .008, .014, MWD)]
    zr = rm
    body += [almond("lips", [0, .235, zr-.006], .030, .066, .024, MWL), almond("opening", [0, .235, zr], .017, .050, .1, MWD, mode="sub"),
             ball("sound_eye", [0, .318, rad_(.318)-.002], [.018, .018, .012], "#cfe0d8"), ball("sound_eye2", [0, .152, rad_(.152)-.002], [.018, .018, .012], "#cfe0d8")]
    for i, y in enumerate((.318, .152)):
        body.append(rspl(f"koru{i}", [(x, q, rad_(q)*math.sqrt(max(0, 1-(x/rad_(q))**2))+.004, .0055) for x, q in spiral(0, y, .026, .012, 1.0, 90, 1 if i else -1, 9)], MWD, mode="sub"))
    cord = []
    for i, y in enumerate((.062, .110, .360, .395)):
        r = rad_(y)
        cord.append(grp(f"band{i}", [cyl("t", [0, k*.0095, 0], rad_(y+k*.0095)+.0045, .0092, RP if k % 2 == 0 else RP2, round=.8) for k in (-1, 0, 1)], at=[0, y, 0]))
    about = "Mass: a spindle-shaped flute of two hollowed halves, thick in the middle and thin at both ends, under a small carved head whose mouth is the blowing end. Cut: the central sound opening inside raised lips, the joining seam, koru grooves, bores. Added: flax lashings."
    return (about, Tm("flute", ["putorino", "maori flute", "wooden trumpet", "bugle flute", "instrument"], {"Wood": {"material": "lumber", "finish": ["carved"]}, "Rope": {"material": "rope"}}),
            [L("Wood", body, .45), L("Rope", cord, .9)])


def trumpet_shell():
    SH, SH2, BR, PINK = "#e6d5b0", "#d5bb8c", "#9a6538", "#d99a82"
    shell = [lathe("body", [0, .11, 0], [[.004, -.11], [.020, -.095], [.034, -.065], [.058, -.030], [.078, .012], [.082, .040], [.072, .062], [.050, .078]], SH)]
    whorls = [(.170, .062, .048), (.214, .046, .042), (.250, .032, .036)]
    for i, (y, r, h) in enumerate(whorls):
        shell.append(lathe(f"whorl{i}", [0, y, 0], [[r*.80, -h*.72], [r, -h*.22], [r*.94, h*.04], [r*.60, h*.50], [r*.50, h*.62]], SH2 if i % 2 else SH))
    for i, (y, r, n, d) in enumerate(((.184, .058, 9, .019), (.206, .045, 8, .016), (.246, .031, 7, .013), (.158, .077, 10, .026))):
        shell.append(grp(f"knobs{i}", [ball("k", [0, 0, 0], [d, d*.95, d], "#f0e4c6")], at=[0, y, 0], repeat=rad(n, r)))
    for i, (y, r) in enumerate(((.052, .037), (.094, .064), (.128, .080))):
        shell.append(grp(f"stripe{i}", [cyl("o", [0, 0, 0], r+.02, .007, BR, round=0), cyl("i", [0, 0, 0], r-.0035, .1, BR, mode="sub")], at=[0, y, 0], rotate=[0, 0, 9], mode="seam", blend=.005))
    for i, (y, r) in enumerate(((.185, .055), (.228, .040), (.263, .027))):
        shell.append(grp(f"suture{i}", [cyl("o", [0, 0, 0], r+.02, .006, BR), cyl("i", [0, 0, 0], r-.004, .1, BR, mode="sub")], at=[0, y, 0], rotate=[0, 0, 9], mode="seam", blend=.006))
    # the mouth: a flaring lip round a deep pink hollow, on the front
    shell += [grp("lip", [ball("flare", [0, 0, 0], [.098, .150, .040], "#f0e4c6")], at=[.020, .098, .060], rotate=[0, 0, -14]),
              grp("throat", [ball("hole", [0, 0, 0], [.066, .122, .090], PINK)], at=[.020, .098, .083], rotate=[0, 0, -14], mode="sub"),
              grp("lip_teeth", [box("t", [0, 0, 0], [.022, .006, .03], BR)], at=[.050, .096, .078], rotate=[0, 0, -14], repeat=lin(1, 6, 1, 0, .017, 0), mode="sub")]
    wood = [lathe("mouthpiece", [0, .317, 0], [[.022, -.055], [.024, -.035], [.021, .0], [.019, .028], [.027, .040], [.027, .052]], MW),
            cyl("bore", [0, .37, 0], .012, .07, MWD, mode="sub"),
            grp("notches", [box("n", [0, 0, 0], [.006, .026, .012], MWD, rotate=[0, 0, 0])], at=[0, .324, 0], repeat=rad(10, .0215), mode="sub")]
    cord = [grp("wrap", [cyl("t", [0, 0, 0], .029, .0095, RP, round=.8)], at=[0, .286, 0], repeat=lin(1, 3, 1, 0, .0098, 0)),
            twist("cord", [(.026, .286, 0), (.070, .24, .0), (.086, .16, .0), (.076, .10, .02), (.060, .098, .052)], .0068, RP, RP2, .04)]
    about = "Mass: a triton shell standing with its spire up: a swollen body whorl under three shrinking whorls crowned with knobs, a carved wooden mouthpiece lashed to the cut tip. Cut: the flaring mouth and its pink throat, teeth on the lip, seams between whorls. Added: a flax carrying cord."
    return (about, Tm("trumpet", ["putatara", "conch", "shell trumpet", "conch horn", "shell horn"], {"Shell": {"material": "shell", "hollow": True}, "Wood": {"material": "lumber", "finish": ["carved"]}, "Rope": {"material": "rope"}}),
            [L("Shell", shell, .45), L("Wood", wood, .5), L("Rope", cord, .9)])


def bullroarer():
    a, b, y0 = .052, .155, .155
    wood = [almond("blade", [0, y0, 0], a, b, .020, MW),
            almond_cut("bevel", y0, a, b),
            cyl("hole", [0, y0+b-.035, 0], .0085, .1, MWD, axis="z", mode="sub")]
    for i, (cy, hand, a0) in enumerate(((y0+.048, 1, 270), (y0-.048, 1, 90))):
        wood.append(rspl(f"koru{i}", [(x, y, .0140, .0062) for x, y in spiral(0, cy, .029, .008, 1.25, a0, hand, 12)], MWD, mode="sub", mirror="z"))
    wood.append(rspl("join", [(x, y, .0140, .0062) for x, y in [(0, y0+.020), (.012, y0+.006), (-.012, y0-.006), (0, y0-.020)]], MWD, mode="sub", mirror="z"))
    for i, s in enumerate((1, -1)):
        wood.append(grp(f"edge{i}", [box("n", [0, 0, 0], [.010, .006, .1], MWD, rotate=[0, 0, 35*s])], at=[s*.047, y0, 0], repeat=lin(1, 5, 1, 0, .019, 0), mode="sub"))
    yh = y0+b-.035
    cord = [twist("loop", [(0, yh, .016), (-.010, yh+.040, .010), (-.030, yh+.085, 0), (-.012, yh+.122, 0), (.026, yh+.112, 0), (.026, yh+.072, 0), (.002, yh+.044, -.008), (0, yh, -.016)], .0068, RP, RP2, .04),
            rspl("through", [(0, yh, .018, .0072), (0, yh, -.018, .0072)], RP), cyl("knot", [-.004, yh+.046, 0], .012, .020, RP2, round=.8)]
    about = "Mass: a thin leaf-shaped blade pointed at both ends, edges bevelled. Cut: the cord hole, two joined spirals on both faces, notches down the edges. Added: a knotted flax loop through the hole."
    return (about, Tm("bullroarer", ["purerehua", "whirring blade", "noise maker", "instrument"], {"Wood": {"material": "lumber", "finish": ["carved"]}, "Rope": {"material": "rope"}}),
            [L("Wood", wood, .4), L("Rope", cord, .9)])


def almond_cut(n, y0, a, b):
    """Intersect: a flat lens in plan, so both edges of the blade are bevelled."""
    d = .011; R_ = (a*a+d*d)/(2*d)
    return grp(n, [cyl("f", [0, y0, d-R_], R_, 2*b+.02, MWL),
                   cyl("g", [0, y0, R_-d], R_, 2*b+.02, MWL, mode="intersect")], mode="intersect")


def stool_curved():
    half, yc, Ri, t = .31, 1.00, .665, .058
    Ro = Ri+t; ys = lambda x, r: yc-math.sqrt(r*r-x*x)
    seat = [grp("seat", [cyl("o", [0, yc, 0], Ro, .27, MW, axis="z"), cyl("i", [0, yc, 0], Ri, .5, MWL, axis="z", mode="sub"), box("x", [0, .4, 0], [2*half, .8, .5], MW, mode="intersect"),
                         box("plan", [0, .4, 0], [2*half, .8, .27], MW, round=.0, mode="intersect")])]
    ym = lambda x: ys(x, (Ri+Ro)/2)
    xs = np.linspace(-half+.022, half-.022, 25)
    zig = [(float(x), ym(x)+(.012 if i % 2 else -.012), .140, .0085) for i, x in enumerate(xs)]
    seat += [{**rspl("notches", zig, MWD, mode="sub", mirror="z"), "curvature": 0},
             rspl("rail_hi", [(float(x), ym(x)+.022, .139, .006) for x in xs], MWD, mode="sub", mirror="z"),
             rspl("rail_lo", [(float(x), ym(x)-.022, .139, .006) for x in xs], MWD, mode="sub", mirror="z"),
             grp("end_lines", [box("e", [0, 0, 0], [.009, .2, .006], MWD)], at=[half, ys(half, Ro)+.03, 0], repeat=lin(1, 1, 5, 0, 0, .045), mode="sub", mirror="x")]
    lx = .205; top = ys(lx, Ri+.015)
    leg = [box("slab", [0, top/2, 0], [.072, top, .230], MW, round=.04),
           cyl("waist", [0, top*.55, .158], .058, .3, MWD, axis="x", mode="sub", mirror="z"),
           cyl("arch", [0, .055, 0], .045, .3, MWD, axis="x", mode="sub"), box("arch_low", [0, .02, 0], [.3, .072, .090], MWD, mode="sub"),
           box("collar", [0, top-.042, 0], [.090, .030, .232], MWL, round=.15)]
    feet = [box("toe", [0, .022, .082], [.090, .044, .080], MWL, round=.15, mirror="z")]
    spirals = [rspl(f"k{s}", [(.036, y, z, .0085) for z, y in spiral(s*.038, top*.56, .030, .006, 1.4, 90, s, 10)], MWD, mode="sub") for s in (1, -1)]
    seat.append(grp("legs", [grp("leg", leg+feet+spirals, at=[lx, 0, 0])], mirror="x"))
    seat.append(box("stretcher", [0, top*.62, 0], [2*lx, .045, .045], MW, round=.1))
    about = "Mass: a saddle-curved seat on two thick slab legs with a low stretcher. Cut: an arch between each pair of feet, waisted sides, a notched rauponga band between two lines on both long edges, spirals on the leg ends. Symmetric in x."
    return (about, Tm("stool", ["seat", "curved stool", "wooden stool", "headrest", "bench"], {"Wood": {"material": "lumber", "finish": ["carved"]}}, mount="ground"), [L("Wood", seat, .5)])


M2 = {"hook_bone": "fishing", "hook_composite": "fishing", "fire_sticks": "tools", "kete_patterned": "containers", "flute_putorino": "instruments", "trumpet_shell": "instruments", "bullroarer": "instruments", "stool_curved": "furniture"}
for _t, _d in M2.items():
    TYPES[_t] = f"maori/props/{_d}"; FUN[_t] = globals()[_t]


def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x


def main(args):
    memo = ROOT / "_scratch/ar01/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in args or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
    json.dump(nums, open(memo, "w"))


if __name__ == "__main__":
    main(sys.argv[1:])
