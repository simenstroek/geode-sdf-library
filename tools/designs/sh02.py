"""SH02: twenty Korean pieces from the reference sheets (hardware, fences, walls, garden stone, buildings).
Usage: python tools/designs/sh02.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, ring, _arc

ST, ST_D, ST_L, ST_W = "#b4afa3", "#827e74", "#c8c4b9", "#b3a68f"
W, W_D, W_L = "#84502f", "#5b341e", "#9a6440"
T, T_D, T_L = "#5b6066", "#3f4347", "#777e84"
IR, IR_D, IR_L = "#57504a", "#35312e", "#756e66"
RED, RED_D, GR, GR_D, BLU, CRM, OCH = "#9a3a2c", "#6a2419", "#3f7d66", "#265547", "#355f8c", "#ddd5c0", "#d29a3a"
PL, MORT, PAPER = "#ddd3bc", "#d3c9b0", "#f1e6c6"

TYPES = {
    "balustrade_stone": "architecture/fences", "bolt_iron": "props/hardware", "corner_iron": "props/hardware", "boss_iron": "props/hardware",
    "lantern_bracket": "props/lighting", "wall_brick_flower": "architecture/walls", "wall_brick_stone": "architecture/walls",
    "gate_picket": "architecture/fences", "fence_bamboo": "architecture/fences", "finial_lotus": "architecture/carvings", "bell_wind": "props/decor",
    "lantern_housing_stone": "architecture/garden", "ornament_gable_clay": "architecture/carvings",
}


def R(v): return [round(float(x), 4) for x in v]
def tags(is_, aka, mount, mats, **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": {n: ({"material": v} if isinstance(v, str) else v) for n, v in mats.items()}, **k}
def spl(n, pts, c, **k): return {"name": n, "points": [R(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def ends(half, y=0): return {"left": {"joins": "wall", "at": [-half, y, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [half, y, 0], "dir": [1, 0, 0]}}


# ================================================================ PART 1
def balustrade_stone():
    X = .98                                                   # post centres
    s = [box("sill", [0, .11, 0], [2*X+.26, .22, .32], ST, bevel=.06),
         box("sill_joint", [0, .11, 0], [.012, .4, .5], ST_D, mode="seam", blend=.012, repeat=lin(2, 1, 1, .62)),
         grp("post", [box("shaft", [0, .63, 0], [.24, .86, .24], ST_L, bevel=.05),
                      box("panel", [0, .63, .12], [.13, .66, .02], ST, mode="sub", mirror="z"),
                      box("cap", [0, 1.085, 0], [.28, .07, .28], ST, bevel=.2),
                      cyl("neck", [0, 1.145, 0], .085, .06, ST_L, round=.2),
                      cyl("collar", [0, 1.17, 0], .105, .035, ST, round=.4),
                      ball("knob", [0, 1.29, 0], [.245, .23, .245], ST_L),
                      cyl("tip", [0, 1.41, 0], .032, .045, ST, round=.5)], at=[X, 0, 0], mirror="x"),
         box("rail", [0, .875, 0], [2*X-.1, .13, .17], ST_L, bevel=.22)]
    bal = [box("foot", [0, .245, 0], [.34, .07, .24], ST, bevel=.15),
           box("step", [0, .31, 0], [.26, .07, .20], ST_L, bevel=.2),
           box("swell", [0, .405, 0], [.21, .13, .17], ST, cone=.4),
           box("waist", [0, .53, 0], [.12, .16, .12], ST_L),
           box("ring", [0, .60, 0], [.18, .045, .16], ST, bevel=.25),
           box("flare", [0, .69, 0], [.33, .16, .18], ST_L, cone=.45, rotate=[180, 0, 0]),
           box("abacus", [0, .79, 0], [.36, .06, .19], ST, bevel=.15),
           cyl("cloud", [.155, .655, 0], .045, .4, ST_D, axis="z", mode="sub", mirror="x")]
    s += [grp("balusters", bal, repeat=lin(3, 1, 1, .66))]
    about = ("Mass: a stone sill, two square end posts with sunk panels and ball caps, a top rail on three square vase-shaped supports. Cut: post panels, cloud notches in the capitals, sill joints. "
             "Repeats: the supports. Symmetry: x. Repeats in a row at 1.96 m (post centres), so that end posts fall on each other.")
    return about, tags("balustrade", ["stone railing", "stone fence", "bridge railing", "parapet", "nangan"], "ground", {"Stone": "granite"}, sockets=ends(.98), setting=["palace", "temple"]), [L("Stone", s, .9)]


def bolt_iron():
    yb, x = .14, .132                                          # bar height, plate centres
    def octplate(n, w, h, t, z, c, at, k=.02):
        return grp(n, [box("p", [0, 0, z], [w, h, t], c, round=0),
                       box("cut1", [w/2, h/2, z], [k, k, .1], c, rotate=[0, 0, 45], mode="sub"),
                       box("cut2", [-w/2, h/2, z], [k, k, .1], c, rotate=[0, 0, 45], mode="sub"), box("cut3", [w/2, -h/2, z], [k, k, .1], c, rotate=[0, 0, 45], mode="sub"),
                       box("cut4", [-w/2, -h/2, z], [k, k, .1], c, rotate=[0, 0, 45], mode="sub")], at=at)
    fix = [grp("side", [octplate("plate", .064, .205, .012, .006, IR, [0, yb, 0]),
                        box("saddle", [0, yb, .033], [.058, .070, .050], IR_L, round=.45),
                        cyl("saddle_rim", [.024, yb, .033], .037, .012, IR, axis="x", round=.15, mirror=None),
                        cyl("saddle_rim2", [-.024, yb, .033], .037, .012, IR, axis="x", round=.15),
                        cyl("bore", [0, yb, .033], .0205, .2, IR_D, axis="x", mode="sub"),
                        ball("rivet_t", [0, yb+.070, .012], [.026, .026, .018], IR_L), ball("rivet_b", [0, yb-.070, .012], [.026, .026, .018], IR_L)], at=[x, 0, 0], mirror="x")]
    bar = [cyl("bar", [0, yb, .033], .022, .385, IR_L, axis="x", round=.3),
           cyl("knob", [-.19, yb, .033], .027, .030, IR, axis="x", round=.5), cyl("knob2", [.19, yb, .033], .027, .030, IR, axis="x", round=.5),
           cyl("band", [0, yb, .033], .031, .048, IR, axis="x", round=.15),
           grp("tongue", [box("strip", [0, .078, .062], [.048, .11, .012], IR), box("point", [0, .026, .062], [.034, .034, .012], IR, rotate=[0, 0, 45]),
                          box("slot", [0, .066, .062], [.013, .056, .1], IR_D, mode="sub", round=.9)]),
           box("tongue_top", [0, .130, .048], [.048, .028, .034], IR, round=.3)]
    about = ("Mass: two chamfered wall plates with round saddles, a round bar through both, a hasp tongue with a slot hanging from a band in the middle. Cut: the bores, chamfered plate corners, the slot. "
             "Symmetry: x. The bar with its tongue slides along x (own layer).")
    return about, tags("bolt", ["door bolt", "latch", "slide bolt", "door lock"], "wall", {"Metal": "iron", "Metal_bar": "iron"},
                       parts={"bar": {"layers": ["Metal_bar"], "joint": "slide", "pivot": [0, yb, .033], "axis": [1, 0, 0]}}, setting=["home"]), [L("Metal", fix, .5, 1), L("Metal_bar", bar, .4, 1)]


def corner_iron():
    w, t, H = .064, .014, .40                                  # leg width, thickness, outer size
    yt, x0 = H-w/2, -.17                                       # centre line of the top leg, left edge
    xv = x0+w/2
    s = [box("top", [x0+.175, yt, 0], [.35, w, t], IR), box("side", [xv, .235, 0], [w, .34, t], IR)]
    def tip(n, at, ang):                                       # waisted leaf end pointing along local +x
        return grp(n, [box("shoulder", [.012, 0, 0], [.028, w+.028, t], IR, round=.12),
                       box("neck", [.030, 0, 0], [.02, w*.8, t], IR),
                       box("leaf", [.042, 0, 0], [.047, .047, t], IR, rotate=[0, 0, 45]),
                       box("bud", [.076, 0, 0], [.014, .014, t], IR, rotate=[0, 0, 45])], at=at, rotate=[0, 0, ang])
    s += [tip("tip_r", [x0+.33, yt, 0], 0), tip("tip_b", [xv, .083, 0], -90)]
    # pierced corner ornament
    cx, cy = x0+w, H-w
    s += [grp("ornament", [cyl("a", [cx+.075, cy-.022, 0], .034, t, IR, axis="z"), cyl("b", [cx+.022, cy-.075, 0], .034, t, IR, axis="z"),
                           cyl("mid", [cx+.040, cy-.040, 0], .042, t, IR, axis="z"),
                           box("point", [cx+.078, cy-.078, 0], [.036, .036, t], IR, rotate=[0, 0, 45]),
                           box("stem", [cx+.062, cy-.062, 0], [.022, .05, t], IR, rotate=[0, 0, 45]),
                           cyl("hole_a", [cx+.077, cy-.026, 0], .013, .1, IR_D, axis="z", mode="sub"),
                           cyl("hole_b", [cx+.026, cy-.077, 0], .013, .1, IR_D, axis="z", mode="sub")])]
    for i, (x, y) in enumerate(((xv, yt), (x0+.165, yt), (x0+.305, yt), (xv, .235), (xv, .108))):
        s.append(ball(f"rivet{i}", [x, y, t/2], [.030, .030, .020], IR_L))
    about = ("Mass: a flat L-shaped strap, each leg ending in a shouldered leaf tip, a pierced cloud ornament filling the inner corner. Cut: two round piercings. Added: five domed rivets. "
             "Symmetric about the diagonal only, so built as it is.")
    return about, tags("corner_strap", ["corner bracket", "iron bracket", "corner plate", "chest fitting", "door hardware"], "wall", {"Metal": "iron"}, setting=["home"]), [L("Metal", [grp("Strap", s, at=[0, .0, t/2])], .5, 1)]


def boss_iron():
    c = .25
    s = [cyl("plate", [0, c, .016], .25, .032, IR, axis="z", round=.12),
         ring("lip", -.008, .008, .25, .225, IR_L, at=[0, c, .034], rotate=[90, 0, 0]),
         ring("collar", -.012, .012, .135, .108, IR_L, at=[0, c, .040], rotate=[90, 0, 0]),
         grp("dome", [ball("d", [0, c, .032], [.228, .228, .19], IR_L), box("front", [0, c, .132], [.3, .3, .2], IR_L, mode="intersect")]),
         grp("rivets", [ball("r", [0, 0, 0], [.066, .066, .05], IR_L)], at=[0, c, .034], repeat=rad(8, .184, "z")),
         grp("feet", [cyl("w", [0, 0, 0], .040, .008, IR_D, axis="z")], at=[0, c, .034], repeat=rad(8, .184, "z"))]
    about = "Mass: a round iron plate with a rim, a big dome in a collar ring, eight domed rivets round it. Repeats: rivets (radial). Modelled 2 times life size."
    return about, tags("door_boss", ["door stud", "door knob", "gate stud", "iron boss", "rivet plate"], "wall", {"Metal": {"material": "iron", "hollow": True}}, scale=2, setting=["palace", "castle"]), [L("Metal", s, .45, 1)]


def lantern_bracket():
    zl, R6 = .40, .125                                          # lantern axis, its radius
    hexa = lambda n, y, r, h, c, **k: S("polygon", n, [0, y, 0], [2*r, h, 2*r], c, points=6, **k)
    br = [box("wall_plate", [0, .57, .012], [.085, .46, .024], IR, bevel=.3),
          ball("nail_t", [0, .755, .024], [.035, .035, .025], IR_L), ball("nail_b", [0, .385, .024], [.035, .035, .025], IR_L),
          box("arm", [0, .705, .22], [.032, .034, .42], IR),
          spl("curl", [(0, .705, .41, .017), (0, .700, .455, .016), (0, .730, .480, .015), (0, .765, .462, .013), (0, .755, .432, .012), (0, .738, .445, .012)], IR),
          spl("brace", [(0, .455, .02, .016), (0, .520, .055, .015), (0, .600, .085, .014), (0, .665, .160, .014), (0, .690, .270, .013)], IR),
          spl("brace_scroll", [(0, .600, .085, .012), (0, .575, .135, .012), (0, .605, .175, .012), (0, .645, .155, .012), (0, .630, .120, .012)], IR)]
    lan = [grp("hook", [cyl("o", [0, 0, 0], .034, .016, IR_L, axis="x", round=.3), cyl("i", [0, 0, 0], .018, .1, IR_L, axis="x", mode="sub")], at=[0, .668, zl]),
           grp("link", [cyl("o", [0, 0, 0], .028, .016, IR, axis="z", round=.3), cyl("i", [0, 0, 0], .013, .1, IR, axis="z", mode="sub")], at=[0, .618, zl]),
           cyl("stem", [0, .575, zl], .012, .05, IR),
           lathe("finial", [0, .545, zl], [[.030, -.02], [.040, -.005], [.022, .006], [.028, .018], [0, .032]], IR),
           grp("roof", [lathe("r", [0, 0, 0], [[.205, -.045], [.198, -.028], [.135, -.008], [.078, .018], [.045, .048], [.03, .058]], IR),
                        hexa("six", .0, .222, .2, IR, mode="intersect"),
                        ], at=[0, .490, zl]),
           hexa("eave", .442, .182, .016, IR_L), hexa("top_ring", .425, R6+.012, .03, IR),
           hexa("bottom_ring", .150, R6+.012, .034, IR), hexa("base", .118, R6+.030, .03, IR_L), hexa("base2", .09, R6+.002, .03, IR),
           grp("feet", [lathe("f", [0, 0, 0], [[.010, -.038], [.016, -.028], [.009, -.01], [.017, .038]], IR)], at=[0, .038, 0], repeat=rad(6, R6-.005))]
    cage = [hexa("body", .290, R6, .25, IR), hexa("hollow", .290, R6-.016, .27, IR_D, mode="sub")]
    win = lambda a: grp(f"win{a}", [box("w", [0, .280, 0], [.084, .16, .4], IR_D, mode="add"), cyl("top", [0, .360, 0], .042, .4, IR_D, axis="z"),
                                   cyl("notch_t", [.045, .345, 0], .015, .5, IR_D, axis="z", mode="sub", mirror="x"), cyl("notch_b", [.045, .215, 0], .019, .5, IR_D, axis="z", mode="sub", mirror="x")],
                        rotate=[0, a, 0], mode="sub")
    cage += [win(a) for a in (0, 60, 120)]
    lan += [grp("cage", cage, at=[0, 0, zl])]
    for q in lan[4:-1]:
        if q["name"] in ("eave", "top_ring", "bottom_ring", "base", "base2", "feet"): q["at"] = [q["at"][0], q["at"][1], zl]
    paper = [S("polygon", "panes", [0, .290, zl], [2*(R6-.010), .245, 2*(R6-.010)], PAPER, points=6)]
    about = ("Mass: a wall plate, a square arm with a curled end over a scrolled brace, and a six-sided lantern hung from a ring: flared roof with finial, pierced cage, base with feet. Cut: six cloud-headed windows. "
             "Repeats: feet. Paper panes inside, unlit, flame socket.")
    return about, tags("lantern", ["wall lantern", "hanging lantern", "lamp", "wall light"], "wall", {"Metal": {"material": "iron", "hollow": True}, "Paper": {"material": "paper", "hollow": True}},
                       sockets={"flame": {"for": "fire", "at": [0, .21, zl], "size": .05}}, setting=["home", "town"]), [L("Metal", br+lan, .45, 1), L("Paper", paper, .9)]


BRK, BRK_M = "#55585b", "#ddd5c2"
def courses(n, ys, pitch, phase, c, half=1.5, z=.2, j=.026, d=.026, beds=True):
    """Mortar joints cut into both faces: a bed at each level of ys, head joints at the pitch; phase(i) shifts course i. Periodic over 2*half."""
    kids = [box(f"bed{i}", [0, y, z], [2*half+.1, j, d], c, mirror="z") for i, y in enumerate(ys)] if beds else []
    for i in range(len(ys)-1):
        x0 = -half+phase(i); m = round(2*half/pitch) + (1 if phase(i) < 1e-6 else 0)
        kids.append(box(f"heads{i}", [x0+pitch*(m-1)/2, (ys[i]+ys[i+1])/2, z], [j, ys[i+1]-ys[i], d], c, mirror="z", repeat=lin(m, 1, 1, pitch)))
    return grp(n, kids, mode="sub")


def wall_brick_flower():
    h = .2; lo = [i*h for i in range(7)]; hi = [1.8+i*h for i in range(7)]           # flower band 1.2 .. 1.8
    brick = [box("body", [0, 1.5, 0], [3.0, 3.0, .40], BRK),
             courses("low", lo, .6, lambda i: .3*(i % 2), BRK_M),
             courses("high", hi, .6, lambda i: .3*((i+1) % 2), BRK_M),
             courses("band", [1.2, 1.8], .75, lambda i: 0, BRK_M),
             box("top_shadow", [0, 2.94, .2], [3.2, .02, .03], "#3f4245", mode="sub", mirror="z")]
    petals = [grp(f"petal{a}", [cyl("o", [0, .145, 0], .5, .024, CRM, axis="z"), cyl("i", [0, .145, 0], .5, .2, CRM, axis="z", mode="sub")], rotate=[0, 0, a]) for a in range(0, 360, 60)]
    for p in petals:
        p["children"][0]["at"] = p["children"][1]["at"] = [0, .165, 0]; p["children"][0]["size"] = [.155, .024, .22]; p["children"][1]["size"] = [.092, .2, .160]
    flower = petals+[grp("eye", [cyl("o", [0, 0, 0], .06, .026, CRM, axis="z"), cyl("i", [0, 0, 0], .036, .2, CRM, axis="z", mode="sub")])]
    plaster = [grp("front", [grp("flower", flower, repeat=lin(4, 1, 1, .75))], at=[0, 1.5, .2], mirror=None),
               grp("back", [grp("flower", flower, repeat=lin(4, 1, 1, .75))], at=[0, 1.5, -.2])]
    about = ("Mass: a 3 x 3 x .4 m wall of grey brick in running bond, a middle band of four square flower blocks on each face. Cut: mortar joints, painted light. Raised: six-petal flowers in lime mortar. "
             "Ends flat and square, joints periodic, so copies repeat. Sockets at the ends.")
    return about, tags("wall", ["brick wall", "grey brick wall", "flower wall", "palace wall", "decorated wall"], "ground", {"Brick": "brick", "Plaster": "plaster"}, sockets=ends(1.5), setting=["palace", "town"]), [L("Brick", brick, .85), L("Plaster", plaster, .9)]


def wall_brick_stone():
    MS = "#e0dacb"
    ys = [.42, .87, 1.32, 1.77]
    stone = [box("body", [0, .885, 0], [3.0, 1.77, .40], "#b5afa2"),
             courses("plinth", [0.0, .42], 1.0, lambda i: .5, MS, j=.03),
             courses("blocks", ys, .5, lambda i: .25*(i % 2), MS, j=.055, d=.045)]
    tints = ("#bfb099", "#a29e95", "#c4c0b4")
    for k, (i, c) in enumerate(((0, 0), (0, 3), (0, 4), (1, 1), (1, 5), (2, 2), (2, 4), (1, 2), (2, 0))):
        x = -1.5+.25*(i % 2)+.5*c+.25
        if x < 1.4:
            stone.append(box(f"tint{k}", [x, ys[i]+.225, .178], [.445, .395, .048], tints[k % 3], mirror="z", bevel=.0))
    bys = [1.77+i*.2 for i in range(5)]
    brick = [box("body", [0, 2.17, 0], [3.0, .80, .40], "#5c5f62"),
             courses("joints", bys, .5, lambda i: .25*(i % 2), "#c2906a", j=.040, d=.03)]
    tile = []
    for i, (y, d, c) in enumerate(((2.63, .54, T_D), (2.77, .50, T), (2.915, .36, T_L))):
        h = .13 if i < 2 else .17
        tile.append(grp(f"cap{i}", [box("s", [0, y, 0], [3.0, h, d], c, bevel=.18 if i == 2 else .06),
                                    box("joints", [.1875*(i % 2), y, 0], [.016, h+.01, 1], "#2b2e31", mode="seam", blend=.022, repeat=lin(7, 1, 1, .375))]))
    about = ("Mass: a 3 x 3 x .4 m wall: a plinth of long granite blocks, three courses of square granite, four courses of grey brick in tan mortar, a stepped cap of flat tiles that overhangs. "
             "Cut: wide mortar joints, tile joints. Ends flat and square, joints periodic. Sockets at the ends.")
    return about, tags("wall", ["stone and brick wall", "granite wall", "boundary wall", "garden wall", "damjang"], "ground", {"Stone": "granite", "Brick": "brick", "Tile": "roof_tile"}, sockets=ends(1.5), setting=["town", "palace"]), [L("Stone", stone, .9), L("Brick", brick, .85), L("Tile", tile, .7)]


def gate_picket():
    X = .93
    post = [box("shaft", [0, .665, 0], [.17, 1.33, .17], W, bevel=.08),
            box("neck", [0, 1.14, 0], [.3, .035, .3], W_D, mode="sub"), box("core", [0, 1.14, 0], [.135, .06, .135], W_D),
            box("cap", [0, 1.36, 0], [.18, .08, .18], W_L, bevel=.35),
            box("mud", [0, .06, 0], [.176, .12, .176], "#5a4a30", bevel=.08)]
    pale = [box("p", [0, .65, -.015], [.11, 1.06, .045], W_L, bevel=.12),
            box("point", [0, 1.18, -.015], [.0778, .0778, .045], W_L, rotate=[0, 0, 45])]
    wood = [grp("post", post, at=[X, 0, 0], mirror="x"), grp("pales", pale, repeat=lin(5, 1, 1, .29)),
            box("rail_hi", [0, .95, .035], [2*X-.1, .11, .06], W, bevel=.2), box("rail_lo", [0, .36, .035], [2*X-.1, .11, .06], W, bevel=.2),
            grp("nails", [cyl("n", [0, .95, .068], .016, .014, W_D, axis="z", round=.4), cyl("n2", [0, .36, .068], .016, .014, W_D, axis="z", round=.4)], repeat=lin(5, 1, 1, .29))]
    about = ("Mass: two square posts with a necked cap, two rails, five pointed pales behind the rails. Cut: the post necks. Repeats: pales and nails. Symmetry: x. "
             "Repeats in a row at 1.86 m (post centres).")
    return about, tags("fence", ["picket fence", "wooden fence", "paling", "garden fence"], "ground", {"Wood": "pine"}, sockets=ends(X), setting=["home", "farm"]), [L("Wood", wood, .8)]


def fence_bamboo():
    BA, BA_D, BA_L, WV, WV_D = "#b59a58", "#8a7440", "#c9b06c", "#bda263", "#7d6737"
    X = .92; y0, y1 = .10, 1.74
    cane = lambda n, x: grp(n, [cyl("c", [x, .94, 0], .056, 1.88, BA, round=.08),
                                grp("nodes", [cyl("n", [0, 0, 0], .066, .024, BA_D, round=.4)], at=[x, .94, 0], repeat=lin(1, 5, 1, 0, .40)),
                                cyl("mouth", [x, 1.89, 0], .032, .08, BA_D, mode="sub")])
    bam = [cane("post_l", -X), cane("post_r", X),
           cyl("top", [0, y1, 0], .046, 2*X, BA_L, axis="x"), cyl("bot", [0, y0+.04, 0], .046, 2*X, BA_L, axis="x"),
           box("back", [0, .94, 0], [2*X, 1.60, .018], WV_D),
           *[cyl(f"stake{i}", [-.65+.26*i, .93, 0], .022, 1.60, BA_D) for i in range(6)]]
    nrow = 22; p = (y1-y0-.14)/(nrow-1); ya = y0+.11
    bam.append(box("weaver", [0, ya+p*(nrow-1)/2, 0], [2*X-.08, p*.62, .03], WV, round=.6, repeat=lin(1, nrow, 1, 0, p)))
    ps = .26
    for z, ph in ((.028, 0), (-.028, 1)):
        for k in (0, 1):
            odd = (k+ph) % 2
            nx = 4 if not odd else 3
            bam.append(box(f"over{k}{ph}", [0, ya+p*k+p*(nrow//2-1), z], [ps*1.06, p*.84, .034], BA_L if k == 0 else WV, round=.75,
                           repeat=lin(nx, nrow//2, 1, 2*ps, 2*p)))
    ties = [grp("tie", [cyl("wrap", [0, 0, 0], .070, .05, "#4f4536", round=.3), box("cross", [0, 0, .066], [.10, .016, .016], "#4f4536", rotate=[0, 0, 40]),
                        box("cross2", [0, 0, .066], [.10, .016, .016], "#4f4536", rotate=[0, 0, -40])], at=[X, y, 0], mirror="x") for y in (y1, y0+.04, .70, 1.14)]
    about = ("Mass: a frame of two bamboo posts and two rails round a woven panel. The weave is flat weaver strips with raised lengths that pass over alternate upright stakes, offset from row to row and between the faces. "
             "Added: joint rings, cord lashings. Symmetry: x. Repeats in a row at 1.84 m (post centres).")
    return about, tags("fence", ["bamboo fence", "woven fence", "wattle fence", "screen"], "ground", {"Bamboo": "bamboo", "Rope": "rope"}, sockets=ends(X), setting=["home", "farm"]), [L("Bamboo", bam, .65), L("Rope", ties, .9)]


def finial_lotus():
    WD, WM, WL = "#5f3b26", "#94654a", "#ab7d5c"
    s = [box("block", [0, .070, 0], [.30, .14, .30], WM, bevel=.05),
         box("slope", [0, .172, 0], [.30, .065, .30], WL, cone=.38),
         box("v_cut", [0, .0, .15], [.07, .07, .04], WD, rotate=[0, 0, 45], mode="sub", mirror="z"),
         cyl("seat", [0, .212, 0], .105, .03, WD, round=.2),
         cyl("torus", [0, .242, 0], .135, .048, WL, round=.9),
         lathe("core", [0, .37, 0], [[.08, -.12], [.118, -.06], [.115, 0], [.085, .06], [.045, .10], [0, .14]], WD)]
    def tier(n, prof, yb, yt, a, m, turn, col, line):
        cy, b = (yb+yt)/2, (yt-yb)/2
        def petal(ang, i):
            Rr = (a*a+b*b)/(2*a)
            return grp(f"{n}{i}", [lathe("skin", [0, 0, 0], prof, col),
                                   grp("point", [cyl("arc", [a-Rr, cy, .15], Rr, .3, col, axis="z", mirror="x")], mode="intersect"),
                                   box("vein", [0, cy, .17], [.009, b*1.1, .12], line, mode="seam", blend=.009),
                                   grp("inner", [cyl("arc", [a*.66-(a*a*.44+b*b*.6)/(a*1.32), cy-.008, .15], (a*a*.44+b*b*.6)/(a*1.32), .3, line, axis="z", mirror="x")], mode="seam", blend=.010)], rotate=[0, ang, 0])
        return [petal(turn+360*i/m, i) for i in range(m)]
    s += tier("low", [[.09, .24], [.142, .262], [.176, .30], [.184, .35], [.178, .40], [.12, .43]], .215, .405, .069, 8, 0, WL, WD)
    s += tier("mid", [[.08, .25], [.125, .30], [.150, .37], [.148, .43], [.125, .47], [.05, .50]], .25, .48, .057, 8, 22.5, WM, WD)
    s += tier("top", [[.08, .34], [.120, .39], [.118, .44], [.082, .495], [.035, .535], [.006, .560]], .31, .565, .054, 6, 0, WL, WD)
    about = ("Mass: a square block with a sloped shoulder, a round collar, a lotus bud of three rings of pointed petals round a solid core. Cut: petal outlines and midribs, a notch in the block faces. Repeats: petals round the axis.")
    return about, tags("finial", ["lotus finial", "post cap", "lotus bud", "newel cap"], "surface", {"Wood": {"material": "pine", "finish": ["carved"]}}, setting=["temple", "palace"]), [L("Wood", s, .7)]


def bell_wind():
    BZ, BZ_D, BZ_L = "#7d7747", "#55502f", "#9c925a"
    y = .105                                                   # bell lip height
    prof = [[.072, 0], [.073, .006], [.062, .016], [.0555, .030], [.0525, .050], [.050, .075], [.047, .092], [.041, .104], [.030, .113], [.014, .118], [0, .119]]
    inner = [[.064, -.01], [.0555, .012], [.047, .030], [.042, .070], [.034, .092], [.015, .102], [0, .104]]
    bell = [lathe("body", [0, y, 0], prof, BZ), lathe("hollow", [0, y, 0], inner, BZ_D, mode="sub")]
    bell += [ring("band_lip", y+.015, y+.022, .065, .053, BZ_L), ring("band_low", y+.030, y+.035, .059, .050, BZ_L),
             ring("band_hi", y+.072, y+.077, .0535, .045, BZ_L), ring("band_top", y+.093, y+.098, .0495, .040, BZ_L),
             ball("lotus", [0, y+.008, 0], [.012, .010, .008], BZ_L, repeat=rad(16, .0675)),
             ball("studs", [0, y+.085, 0], [.010, .010, .008], BZ_L, repeat=rad(10, .047)),
             grp("crown", [cyl("o", [0, 0, 0], .019, .013, BZ_L, axis="z", round=.3), cyl("i", [0, 0, 0], .0085, .1, BZ, axis="z", mode="sub")], at=[0, y+.130, 0]),
             grp("link", [cyl("o", [0, 0, 0], .017, .010, BZ, axis="x", round=.3), cyl("i", [0, 0, 0], .008, .1, BZ, axis="x", mode="sub")], at=[0, y+.156, 0]),
             cyl("hanger", [0, y+.195, 0], .004, .050, BZ_D),
             grp("eye", [cyl("o", [0, 0, 0], .012, .008, BZ_D, axis="z", round=.3), cyl("i", [0, 0, 0], .0055, .1, BZ_D, axis="z", mode="sub")], at=[0, y+.228, 0])]
    cl = [cyl("rod", [0, .130, 0], .0045, .165, BZ_D), ball("top", [0, y+.103, 0], .016, BZ_D), ball("striker", [0, y+.020, 0], [.030, .024, .030], BZ_D)]
    fish = grp("fish", [ball("body", [0, .030, 0], [.086, .050, .011], BZ_L), box("tail", [.050, .030, 0], [.036, .036, .009], BZ_L, rotate=[0, 0, 45]),
                        box("tail_cut", [.074, .030, 0], [.026, .026, .1], BZ, rotate=[0, 0, 45], mode="sub"),
                        box("fin", [-.002, .052, 0], [.020, .020, .008], BZ, rotate=[0, 0, 45]), box("fin2", [-.002, .010, 0], [.016, .016, .008], BZ, rotate=[0, 0, 45]),
                        cyl("eye", [-.027, .035, 0], .0055, .1, BZ_D, axis="z", mode="sub"),
                        cyl("gill", [-.010, .030, 0], .020, .1, BZ_D, axis="z", mode="seam", blend=.004)])
    about = ("Mass: a turned bronze bell, hollow, with a flared lip, raised bands and two rows of bosses, hung by a crown loop and a link. Inside hangs a clapper rod with a striker and a fish-shaped wind plate that swings.")
    return about, tags("wind_chime", ["wind bell", "bell", "temple bell", "pungyeong", "chime"], "ceiling", {"Metal": {"material": "bronze", "hollow": True}, "Metal_clapper": "bronze"},
                       parts={"clapper": {"layers": ["Metal_clapper"], "joint": "hinge", "pivot": [0, y+.103, 0], "axis": [0, 0, 1]}}, setting=["temple"]), [L("Metal", bell, .4, 1), L("Metal_clapper", cl+[fish], .4, 1)]


def lantern_housing_stone():
    oc = lambda n, y, r, h, c, **k: S("polygon", n, [0, y, 0], [2*r, h, 2*r], c, points=8, **k)
    turn = lambda n, kids: grp(n, kids, rotate=[0, 22.5, 0])
    base = [turn("plinth", [oc("p", .055, .40, .11, ST), oc("p2", .115, .375, .03, ST_L)]),
            turn("cushion", [lathe("l", [0, 0, 0], [[.355, .12], [.36, .15], [.335, .19], [.28, .225], [.23, .25], [.225, .265]], ST), oc("eight", .2, .385, .2, ST, mode="intersect")])]
    def shields(n, y, z, tilt, w, h):
        return grp(n, [grp(f"p{i}", [grp("tilted", [ball("leaf", [0, 0, 0], [w, h, .05], ST_L), ball("cup", [0, .014, .024], [w*.66, h*.70, .03], ST_D, mode="sub"),
                                                     ball("heart", [0, .004, .006], [w*.36, h*.50, .045], ST_L)], at=[0, y, z], rotate=[tilt, 0, 0])], rotate=[0, a, 0]) for i, a in enumerate(range(0, 360, 30))])
    s = base+[shields("low", .185, .322, -38, .165, .15), turn("neck", [oc("n", .272, .25, .035, ST_L)])]
    body = [turn("b", [oc("chamber", .45, .225, .325, ST)])]
    def opening(a):
        return grp(f"open{a}", [box("w", [0, .435, 0], [.092, .15, .6], ST_D), cyl("t", [0, .508, 0], .046, .6, ST_D, axis="z"),
                                cyl("n", [.052, .50, 0], .017, .7, ST_D, axis="z", mode="sub", mirror="x")], rotate=[0, a, 0], mode="sub")
    def frame(a):
        return grp(f"frame{a}", [box("f", [0, .455, 0], [.135, .215, .425], ST_L, round=.05), box("in", [0, .45, 0], [.112, .19, .6], ST_D, mode="sub")], rotate=[0, a, 0])
    s += body+[frame(0), frame(90), box("core_cut", [0, .45, 0], [.26, .27, .26], ST_D, mode="sub", bevel=.25), opening(0), opening(90)]
    s += [turn("under", [oc("u", .627, .25, .035, ST_L)]),
          turn("flare", [lathe("f", [0, 0, 0], [[.23, .635], [.245, .655], [.30, .69], [.36, .715], [.38, .73]], ST), oc("eight", .69, .40, .14, ST, mode="intersect")]),
          shields("high", .682, .318, 40, .155, .12),
          turn("slab", [oc("s", .78, .42, .10, ST_L), oc("s2", .842, .36, .03, ST)]),
          cyl("hole", [0, .86, 0], .13, .12, ST_D, mode="sub"),
          turn("lines", [oc("l", .745, .43, .010, ST_D, mode="seam", blend=.012)])]
    about = ("Mass: an octagonal plinth and lotus cushion, an eight-sided light chamber, a flaring octagonal cap with lotus petals under it. Cut: four cusped windows through a hollow chamber, raised frames round them, a socket hole on top. "
             "Repeats: petals round the axis. Unlit, flame socket.")
    return about, tags("lantern", ["stone lantern head", "lantern chamber", "light chamber", "stone lamp", "temple lantern"], "ground", {"Stone": "granite"},
                       sockets={"flame": {"for": "fire", "at": [0, .32, 0], "size": .1}}, setting=["temple", "garden"]), [L("Stone", s, .9)]


def ornament_gable_clay():
    TC, TC_D, TC_L = "#a9583c", "#7c3b28", "#c0704f"
    t = .075
    disc = lambda n, x, y, r, c=TC, d=t: cyl(n, [x, y, 0], r, d, c, axis="z", round=.08)
    plate = [disc("crown", 0, .440, .095), disc("shoulder_r", .105, .375, .085), disc("shoulder_l", -.105, .375, .085),
             disc("hip_r", .175, .265, .088), disc("hip_l", -.175, .265, .088), box("mid", [0, .28, 0], [.34, .22, t], TC),
             box("skirt", [0, .17, 0], [.46, .14, t], TC),
             cyl("arch", [0, -.075, 0], .235, .4, TC_D, axis="z", mode="sub")]
    wing = [spl("band", [(.0, .175, 0, .040), (.09, .162, 0, .040), (.17, .122, 0, .040), (.245, .068, 0, .038), (.33, .048, 0, .030)], TC),
            spl("band2", [(.20, .205, 0, .030), (.255, .135, 0, .032), (.30, .100, 0, .028), (.350, .098, 0, .022)], TC)]
    plate += [grp("wing", wing, mirror="x")]
    plate += [box("flat_back", [0, .3, 0], [1, 1, t], TC, mode="intersect")]
    z = t/2
    def spiral(cx, cy, r0, a0, turns, hand, r=.014, n=14):
        pts = []
        for i in range(n):
            u = i/(n-1); a = math.radians(a0)+hand*u*turns*2*math.pi; rr = r0*(1-.72*u)
            pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a), z, r*(1-.3*u)))
        return pts
    half = [spl("big_scroll", spiral(.150, .250, .060, 215, 1.45, 1), TC_L),
            spl("top_scroll", spiral(.058, .385, .048, 250, 1.35, 1, .012), TC_L),
            spl("low_scroll", spiral(.050, .262, .036, 200, 1.25, -1, .011), TC_L),
            spl("edge", [(.0, .522, z, .012), (.055, .508, z, .012), (.088, .460, z, .012), (.135, .448, z, .012), (.176, .41, z, .012), (.188, .355, z, .012), (.232, .332, z, .012), (.255, .285, z, .012),
                         (.245, .215, z, .013), (.27, .15, z, .013), (.31, .12, z, .012), (.355, .108, z, .010)], TC_L),
            spl("rib_hi", [(.0, .200, z, .012), (.09, .188, z, .012), (.175, .147, z, .012), (.25, .090, z, .011), (.33, .070, z, .010)], TC_L),
            spl("rib_lo", [(.0, .160, z, .010), (.09, .147, z, .010), (.165, .108, z, .010), (.235, .052, z, .010), (.325, .026, z, .009)], TC_L),
            spl("heart", [(.0, .292, z, .010), (.036, .315, z, .012), (.034, .340, z, .012), (.012, .342, z, .010), (.0, .325, z, .009)], TC_L)]
    relief = [grp("carving", half, mirror="x"), ball("bud", [0, .448, z], [.040, .060, .030], TC_L), ball("knot", [0, .232, z], [.040, .040, .028], TC_L)]
    about = ("Mass: a thick clay plate with a cloud-lobed top, two swept wings and a round arch underneath to sit on a ridge. Raised: a rim line, three scrolls a side, ribs along the arch. Symmetry: x.")
    return about, tags("roof_ornament", ["gable ornament", "ridge ornament", "clay ornament", "cloud scroll", "antefix"], "roof", {"Terracotta": {"material": "terracotta", "finish": ["carved"]}}, setting=["temple", "palace"]), [L("Terracotta", plate+relief, .85)]


# ================================================================ run
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x if v is not None]
    return round(x, 5) if isinstance(x, float) else x
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1


def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t](); d = ROOT / "korean" / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / "c01.json", "w"), indent=1)
        print(t, sum(count(x) for l in layers for x in l["shapes"]))


if __name__ == "__main__":
    main(sys.argv[1:])
