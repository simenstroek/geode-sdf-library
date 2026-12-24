"""SH02: twenty Korean pieces from the reference sheets (hardware, fences, walls, garden stone, buildings).
Usage: python tools/designs/sh02.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, ring, _arc, almond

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
         lathe("core", [0, .39, 0], [[.075, -.14], [.108, -.07], [.105, 0], [.078, .08], [.04, .13], [0, .18]], WD)]
    def tier(n, prof, yb, yt, a, m, turn, col, line):
        up_ = lambda y: .22+(y-.22)*1.15
        prof, yb, yt, a = [[r*.91, up_(y)] for r, y in prof], up_(yb), up_(yt), a*.91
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
    return about, tags("finial", ["lotus finial", "post cap", "lotus bud", "newel cap"], "surface", {"Wood": {"material": "pine", "finish": ["carved"]}}, setting=["temple", "palace"]), [L("Wood", [grp("all", s), box("limits", [0, .32, 0], [.40, .64, .40], WM, mode="intersect")], .7)]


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
    def shields(n, y, z, tilt, w, h, up=1):            # tongue petals: round tip, a raised heart inside a cut line
        def tongue(nm, k, d, zz, c, **q): return grp(nm, [cyl("tip", [0, -up*h*.18*k, zz], w*.5*k, d, c, axis="z"), box("butt", [0, up*h*.14*k, zz], [w*k, h*.64*k, d], c)], **q)
        return grp(n, [grp(f"p{i}", [grp("tilted", [tongue("leaf", 1, .03, 0, ST_L), tongue("cup", .66, .02, .018, ST_D, mode="sub"), tongue("heart", .38, .024, .009, ST_L)], at=[0, y, z], rotate=[tilt, 0, 0])], rotate=[0, a, 0])
                       for i, a in enumerate(11.25+22.5*j for j in range(4))], mirror="xz")
    s = base+[shields("low", .19, .318, -38, .118, .15), turn("neck", [oc("n", .272, .25, .035, ST_L)])]
    body = [turn("b", [oc("chamber", .45, .225, .325, ST)])]
    def opening(a):
        return grp(f"open{a}", [box("w", [0, .435, 0], [.092, .15, .6], ST_D), cyl("t", [0, .508, 0], .046, .6, ST_D, axis="z"),
                                cyl("n", [.052, .50, 0], .017, .7, ST_D, axis="z", mode="sub", mirror="x")], rotate=[0, a, 0], mode="sub")
    def frame(a):
        return grp(f"frame{a}", [box("f", [0, .455, 0], [.135, .215, .425], ST_L, round=.05), box("in", [0, .45, 0], [.112, .19, .6], ST_D, mode="sub")], rotate=[0, a, 0])
    s += body+[frame(0), frame(90), box("core_cut", [0, .45, 0], [.26, .27, .26], ST_D, mode="sub", bevel=.25), opening(0), opening(90)]
    s += [turn("under", [oc("u", .627, .25, .035, ST_L)]),
          turn("flare", [lathe("f", [0, 0, 0], [[.23, .635], [.245, .655], [.30, .69], [.36, .715], [.38, .73]], ST), oc("eight", .69, .40, .14, ST, mode="intersect")]),
          shields("high", .682, .312, 40, .11, .12, -1),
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


# ================================================================ PART 2: gate, buildings, fortress walls
GT, GT_D, GT_L = "#5b6066", "#3f4347", "#777e84"                 # roof tiles
RD, RD_D = "#98402f", "#6b2a1f"


def bounded(shapes, size, at, c):
    return [grp("all", shapes), box("limits", at, size, c, mode="intersect")]


class Roof:
    """One curved tile slope facing +z, ridge at z = 0, eave B out at height YE, half width Wd; the corners lift by `lift`.
    The slope is a shell of a huge ellipsoid; tile rolls, end tiles and rafters are rows of slabs cut from shells of it."""
    def __init__(s, Wd, B, H, YE, lift=.3):
        s.Wd, s.B, s.H, s.YE = Wd, B, H, YE
        s.zc, s.yc, s.R = _arc(B, H, .065*math.hypot(B, H)); k0 = s.R**2-(B-s.zc)**2
        s.ax = s.R*Wd/math.sqrt(k0-(math.sqrt(k0)-max(lift, .03))**2)
    def y(s, x, z): return s.YE+s.yc-math.sqrt(max(0, s.R**2*(1-(x/s.ax)**2)-(z-s.zc)**2))
    def ell(s, n, g, c, **k): return ball(n, [0, s.YE+s.yc, s.zc], [2*(s.ax+g), 2*(s.R+g), 2*(s.R+g)], c, **k)
    def span(s, n, z0, z1, c): return box(n, [0, s.YE+s.H/2, (z0+z1)/2], [2*s.Wd, s.H+.9, z1-z0], c, mode="intersect")
    def parts(s, n, clips=(), pitch=.27, rafters=True):
        Wd, B, YE, H = s.Wd, s.B, s.YE, s.H
        nr = max(1, round(2*Wd/pitch)); p = 2*Wd/nr
        slabs = lambda nm, w, c: box(nm, [0, YE+H/2, B/2], [w, H+.9, B+.1], c, repeat=lin(nr, 1, 1, p))
        tile = [grp(n+"_shell", [s.ell("low", .10, GT_D), s.ell("up", 0, GT_D, mode="sub"), s.span("x", 0, B, GT_D), *clips]),
                grp(n+"_rolls", [slabs("slabs", p*.50, GT), s.ell("top", .045, GT, mode="intersect"), s.ell("under", -.07, GT, mode="sub"),
                                 box("courses", [0, YE+H/2, B*.5], [2*Wd+.05, H+.9, .008], GT_D, mode="seam", blend=.022, repeat=lin(1, 1, int(B/.34), 0, 0, .33)), s.span("x", 0, B, GT), *clips]),
                grp(n+"_ends", [slabs("slabs", p*.62, GT_L), s.ell("top", .075, GT_L, mode="intersect"), s.ell("under", -.08, GT_L, mode="sub"), s.span("x", B-.035, B+.035, GT_L), *clips])]
        nf = max(1, round(2*Wd/.30))
        wood = [grp(n+"_boards", [s.ell("low", .15, GR_D), s.ell("up", .09, GR_D, mode="sub"), s.span("x", 0, B-.06, GR_D), *clips])]
        if rafters:
            wood.append(grp(n+"_rafters", [box("poles", [0, YE+H/2, B/2], [.085, H+.9, B+.1], RD, repeat=lin(nf, 1, 1, 2*Wd/nf)), s.ell("top", .23, RD, mode="intersect"), s.ell("under", .12, RD, mode="sub"), s.span("x", max(0, B-.75), B-.13, RD), *clips]))
        return tile, wood
    def ridge(s, n, r=.13, up=.18):
        xs = [s.Wd*(i/4-1) for i in range(9)]; y = lambda x: s.y(x, 0)+.08+up*(x/s.Wd)**4
        return [spl(n, [(x, y(x), 0, r) for x in xs], GT_D), spl(n+"_cap", [(x, y(x)+r*.95, 0, r*.55) for x in xs], GT_L),
                grp(n+"_ends", [box("block", [s.Wd-.03, y(s.Wd)+r*.55, 0], [.16, r*3.0, r*2.3], GT, bevel=.25)], mirror="x")]
    def rake(s, n, x0, r=.095):
        zs = [0, .25, .5, .75, .9, 1.0]; pt = lambda u: (x0+(s.Wd-.08-x0)*max(0, (u-.5)/.5), u*s.B-.03*u)
        pts = [(*pt(u),) for u in zs]; rows = [(x, s.y(x, z)+.10+(.07 if u == 1 else 0), z, r) for (x, z), u in zip(pts, zs)]
        x, y, z, _ = rows[-1]
        return [spl(n, rows, GT_D), spl(n+"_cap", [(a, b+r*.9, c, r*.5) for a, b, c, _ in rows], GT_L), box(n+"_end", [x, y+.07, z], [r*2.1, r*2.6, r*1.6], GT, bevel=.3)]


def gable_tri(n, roof, x, t, depth, y0, c):
    """Infill under a gable roof in the plane x, half depth `depth` from y0 up to the underside of the slopes."""
    return grp(n, [box("wall", [x, (y0+roof.YE+roof.H)/2, depth/2], [t, roof.YE+roof.H-y0, depth], c), roof.ell("under", .06, c, mode="sub")], mirror="z")


def brackets(n, Xh, Zh, y, nb, colors=(GR, BLU, OCH)):
    """Painted beam facing +z at depth Zh, stripes and a row of two-step bracket arms; .5 high."""
    s = 2*Xh/nb; g, b, o = colors
    return grp(n, [box("beam", [0, y+.11, Zh], [2*Xh+.2, .22, .18], g, bevel=.1), box("stripe", [0, y+.11, Zh], [.07, .235, .195], CRM, repeat=lin(nb, 1, 1, s)),
                   box("band", [0, y+.11, Zh], [s*.36, .10, .20], RD, repeat=lin(nb, 1, 1, s)), box("plate", [0, y+.25, Zh], [2*Xh+.3, .06, .27], RD),
                   box("arm_low", [0, y+.33, Zh+.08], [.11, .11, .40], b, bevel=.25, repeat=lin(nb+1, 1, 1, s)), box("arm_high", [0, y+.43, Zh+.13], [.11, .10, .58], g, bevel=.25, repeat=lin(nb+1, 1, 1, s)),
                   box("tip", [0, y+.43, Zh+.42], [.12, .09, .04], o, repeat=lin(nb+1, 1, 1, s)), box("cross", [0, y+.38, Zh], [s*.55, .13, .14], g, bevel=.3, repeat=lin(nb, 1, 1, s)),
                   box("purlin", [0, y+.51, Zh], [2*Xh+.3, .09, .16], RD)])


def lattice(n, x, y, z, w, h, frame=GR_D, bar=GR, back="#cfc6a4", nx=5, ny=3, t=.055):
    """A framed lattice window facing +z."""
    return grp(n, [box("back", [0, 0, -.015], [w, h, .03], back), box("v", [0, 0, .006], [.028, h-.04, .03], bar, repeat=lin(nx, 1, 1, w/(nx+1))),
                   box("h", [0, 0, .010], [w-.04, .028, .03], bar, repeat=lin(1, ny, 1, 0, h/(ny+1))),
                   grp("frame", [box("o", [0, 0, .005], [w+2*t, h+2*t, .08], frame), box("i", [0, 0, 0], [w, h, .3], frame, mode="sub")])], at=[x, y, z])


def hexa_prism(n, y, ap, h, c, **k):
    """Six-sided prism with a face toward +z, apothem ap."""
    return grp(n, [box("a", [0, y, 0], [ap*3, h, 2*ap], c), grp("b", [box("s", [0, y, 0], [ap*3, h, 2*ap], c)], rotate=[0, 60, 0], mode="intersect"),
                   grp("c", [box("s", [0, y, 0], [ap*3, h, 2*ap], c)], rotate=[0, 120, 0], mode="intersect")], **k)


def gate_red_arrow():
    X, y1, y2 = 2.3, 4.45, 5.20
    stone = [grp("base", [box("plinth", [0, .07, 0], [.66, .14, .66], ST, bevel=.15), box("drum", [0, .53, 0], [.54, .80, .54], ST_L, cone=.2, bevel=.04),
                          grp("eight", [box("s", [0, .53, 0], [.64, .80, .64], ST_L, rotate=[0, 45, 0])], mode="intersect"), box("top", [0, .96, 0], [.46, .08, .46], ST, bevel=.3)], at=[X, 0, 0], mirror="x")]
    wood = [grp("post", [cyl("shaft", [0, 3.42, 0], .165, 4.90, RD, round=.02), cyl("collar", [0, 5.82, 0], .20, .10, RD_D, round=.2),
                         lathe("cap", [0, 6.0, 0], [[.165, -.13], [.19, -.07], [.185, 0], [.11, .06], [.06, .08], [.09, .12], [0, .19]], RD),
                         cyl("foot_band", [0, 1.04, 0], .19, .12, RD_D, round=.2)], at=[X, 0, 0], mirror="x"),
            box("rail_low", [0, y1, 0], [5.8, .24, .14], RD, bevel=.1), box("rail_high", [0, y2, 0], [5.8, .24, .14], RD, bevel=.1)]
    xs = [s*(.45+.34*i) for i in range(5) for s in (-1, 1)]
    for i, x in enumerate(sorted(xs)):
        wood += [cyl(f"spike{i}", [x, 5.07, .02], .052, 1.50, RD), lathe(f"tip{i}", [x, 5.95, .02], [[.052, -.14], [.078, -.07], [.045, .02], [0, .15]], RD_D)]
    # emblem: a three-tongued crest on a gilt tablet in the middle of the top rail
    wood += [box("tablet", [0, 5.40, .09], [.52, .30, .09], "#c49a3a", bevel=.15), box("tablet_in", [0, 5.40, .14], [.38, .17, .03], GR_D),
             box("base_bar", [0, 5.60, .05], [.46, .09, .12], RD_D, bevel=.2),
             spl("flame_c", [(0, 5.62, .05, .06), (0, 5.85, .05, .055), (0, 6.02, .05, .018)], RD),
             spl("flame_s", [(.04, 5.64, .05, .05), (.17, 5.72, .05, .045), (.20, 5.86, .05, .032), (.13, 5.97, .05, .014)], RD, mirror="x"),
             ball("jewel", [0, 5.74, .10], [.12, .12, .07], "#c49a3a")]
    about = ("Mass: two tall round red posts on tapered eight-sided granite bases, two flat rails through them that run past on both sides, a row of spikes through the rails and a crest in the middle. Repeats: spikes. Symmetry: x.")
    return about, tags("gate", ["red arrow gate", "hongsalmun", "spiked gate", "shrine gate", "tomb gate"], "ground", {"Stone": "granite", "Wood": {"material": "pine", "finish": ["painted"]}}, setting=["temple", "palace"]), [L("Stone", stone, .9), L("Wood", wood, .65)]


def pavilion_hexagonal():
    B, H, YE = 2.55, 1.75, 4.05; t30 = math.tan(math.radians(30)); r = Roof(B*t30+.02, B, H, YE, .34)
    rc = 1.72; ap = rc*math.cos(math.radians(30))
    at6 = lambda rr, y, i: [rr*math.sin(math.radians(30+60*i)), y, rr*math.cos(math.radians(30+60*i))]
    stilt = lambda a: grp("stilt", [box("foot", [0, .06, 0], [.56, .12, .56], ST, bevel=.2), box("shaft", [0, .79, 0], [.46, 1.40, .46], ST_L, cone=.28, bevel=.06), box("cap", [0, 1.52, 0], [.40, .10, .40], ST, bevel=.15)],
                           at=at6(rc+.03, 0, 0 if a == 30 else 1), rotate=[0, a, 0])
    stone = [grp("stilts_a", [stilt(30)], mirror="xz"), grp("stilts_b", [stilt(90)], mirror="x")]
    wood = [hexa_prism("sill", 1.68, ap+.22, .24, RD_D), hexa_prism("deck", 1.85, ap+.33, .12, "#6e4128"),
            hexa_prism("ceiling", 4.10, ap-.04, .66, GR_D)]
    clips = [grp("wl", [box("h", [-math.cos(math.radians(30))*2.5, YE+H/2, 1.45], [5, H+1, 5], GT, rotate=[0, 30, 0])], mode="intersect"),
             grp("wr", [box("h", [math.cos(math.radians(30))*2.5, YE+H/2, 1.45], [5, H+1, 5], GT, rotate=[0, -30, 0])], mode="intersect")]
    tl, wd = r.parts("face", clips, pitch=.25)
    side = 2*(ap+.30)*t30
    rail = [box("top", [0, 2.50, ap+.36], [side+.10, .09, .11], RD, bevel=.25), box("mid", [0, 2.22, ap+.31], [side+.02, .06, .07], RD), box("low", [0, 1.98, ap+.28], [side-.03, .08, .08], RD_D),
            box("slat", [0, 2.22, ap+.315], [.085, .56, .05], RD, rotate=[9, 0, 0], repeat=lin(5, 1, 1, side/5.6)),
            box("fascia", [0, 1.74, ap+.335], [side*.82, .09, .02], GR)]
    rr = [.12, .55, 1.1, 1.7, 2.3, B/math.cos(math.radians(30))-.08]
    pts = [(x*.5, r.y(x*.5, x*math.cos(math.radians(30)))+.10+(.12 if k == 5 else 0), x*math.cos(math.radians(30)), .10) for k, x in enumerate(rr)]
    x, y, z, _ = pts[-1]
    hip = [spl("ridge", pts, GT_D), spl("cap", [(a, b+.09, c, .052) for a, b, c, _ in pts], GT_L), ball("end", [x, y+.09, z], [.19, .24, .19], GT_L)]
    turn = lambda n, kids, a, m: grp(n, [grp("t", kids, rotate=[0, a, 0])], mirror=m)
    def six(n, kids, corner=False):                 # faces at 0 and 60 (corners at 30 and 90), the rest by mirroring
        return grp(n, [turn("first", kids, 0, "xz" if corner else "z"), turn("second", kids, 60, "x" if corner else "xz")])
    tile = [six("slopes", tl), six("hips", hip, True)]
    wood += [six("unders", wd), six("rails", rail), six("bands", [brackets("b", rc/2, ap, 3.42, 3)]),
             six("columns", [cyl("column", at6(rc, 2.72, 0), .125, 1.66, RD, round=.02), ball("post_head", at6(rc+.40, 2.56, 0), [.15, .13, .15], RD_D)], True)]
    stone.append(six("collars", [cyl("collar", at6(rc, 1.93, 0), .17, .09, ST, round=.3)], True))
    top = YE+H
    tile += [cyl("boss", [0, top+.04, 0], .30, .26, GT_D, round=.2), lathe("finial", [0, top+.52, 0], [[.22, -.36], [.25, -.28], [.13, -.20], [.21, -.08], [.20, .0], [.10, .08], [.15, .17], [.12, .24], [.05, .30], [0, .44]], GT)]
    about = ("Mass: six tapered granite stilts carry a six-sided timber floor with a flared railing, six red columns, painted beams with brackets and a six-faced curved tile roof with a stacked finial. "
             "Each roof face is a shell of a huge ellipsoid clipped to its wedge, so the corners lift; tile rolls, end tiles and rafters are rows cut from it. Repeats: six sides.")
    return about, tags("pavilion", ["hexagonal pavilion", "gazebo", "jeongja", "raised pavilion", "summer house"], "ground", {"Stone": {"material": "granite"}, "Wood": {"material": "pine", "finish": ["painted"], "hollow": True}, "Tile": {"material": "roof_tile", "hollow": True}}, setting=["garden", "palace"]), [L(n, [grp("Pavilion", x, size=.89)], q) for n, x, q in (("Stone", stone, .9), ("Wood", wood, .7), ("Tile", tile, .7))]


def hall_shrine():
    r = Roof(3.79, 2.35, 1.65, 3.50, .42); XS = (2.75, .98); Z = 1.35; F = .55
    stone = [box("platform", [0, .23, 0], [7.0, .46, 4.3], "#a49f93"), courses("joints", [0.02, .25], .875, lambda i: .44*i, ST_D, half=3.5, z=2.15, j=.022, d=.025, beds=False),
             box("bed", [0, .24, 0], [7.2, .016, 4.5], ST_D, mode="seam", blend=.022), box("coping", [0, .505, 0], [7.12, .10, 4.42], ST_L, bevel=.2),
             *[box(f"step{i}", [0, (.55-.14*(i+1))/2, 2.32+.27*i], [1.9, .55-.14*(i+1), .30], ST_L if i % 2 == 0 else ST, bevel=.06) for i in range(3)],
             box("cheek", [1.06, .25, 2.50], [.22, .50, .75], ST, bevel=.15, mirror="x"),
             *[grp(f"base{i}", [box("s", [x, F+.07, Z], [.42, .14, .42], ST, bevel=.3)], mirror="xz") for i, x in enumerate(XS)]]
    wood = [*[cyl(f"pillar{i}", [x, F+1.29, Z], .14, 2.34, RD, round=.02, mirror="xz") for i, x in enumerate(XS)],
            box("floor", [0, F+.03, 0], [5.5, .08, 2.7], W),
            box("sill", [1.87, F+.16, Z-.02], [1.64, .14, .16], RD_D, mirror="x"), box("threshold", [0, F+.12, Z-.02], [1.70, .08, .16], RD_D),
            box("dado", [1.87, F+.46, Z-.08], [1.62, .50, .07], W_D, mirror="x"), box("dado_panel", [1.87, F+.46, Z-.04], [.34, .32, .03], RD, repeat=lin(3, 1, 1, .50)),
            box("dado_panel_l", [-1.87, F+.46, Z-.04], [.34, .32, .03], RD, repeat=lin(3, 1, 1, .50)),
            box("window_head", [0, F+1.83, Z-.02], [5.5, .11, .14], RD), box("top_beam", [0, F+2.34, Z], [5.6, .14, .18], RD, mirror="z"), box("top_beam_s", [2.75, F+2.34, 0], [.18, .14, 2.7], RD, mirror="x"),
            box("mid_back", [0, F+1.15, -Z-.01], [5.5, .12, .12], RD), box("stud_back", [1.87, F+1.2, -Z-.01], [.11, 2.3, .12], RD, mirror="x"),
            box("side_rail", [2.76, F+1.15, 0], [.12, .12, 2.7], RD, mirror="x"), box("side_stud", [2.76, F+1.2, 0], [.12, 2.3, .11], RD, mirror="x"),
            box("jamb", [.66, F+.95, Z-.02], [.09, 1.72, .13], RD_D, mirror="x")]
    wood += [box("inner_wall", [0, F+1.2, -Z+.09], [1.9, 2.3, .06], "#4a2c1c"), box("inner_board", [0, F+1.2, -Z+.13], [.03, 2.3, .03], "#2e1a10", repeat=lin(5, 1, 1, .34))]
    for s in (-1, 1):
        wood += [lattice(f"win{s}a", s*1.47, F+1.24, Z-.05, .60, .98, ny=4), lattice(f"win{s}b", s*2.27, F+1.24, Z-.05, .60, .98, ny=4)]
        wood += [lattice(f"tran{s}", s*1.87, F+2.08, Z-.05, 1.46, .26, nx=9, ny=1)]
    wood += [lattice("tran_mid", 0, F+2.08, Z-.05, 1.55, .26, nx=9, ny=1)]
    wood += [grp("front_band", [brackets("b", 2.75, Z, 2.90, 8)], mirror="z"),
             grp("side_band", [grp("t", [brackets("b", 1.35, 2.75, 2.90, 3)], rotate=[0, 90, 0])], mirror="x")]
    plaster = [box("back", [0, F+1.2, -Z+.02], [5.5, 2.3, .09], PL), box("sides", [2.73, F+1.2, 0], [.09, 2.3, 2.7], PL, mirror="x"),
               box("strip", [.82, F+.95, Z-.08], [.28, 1.72, .07], PL, mirror="x"),
               gable_tri("gable", r, 2.73, .12, 1.9, 3.2, PL)]
    plaster[-1] = grp("gables", [gable_tri("gable", r, 2.73, .12, 1.9, 3.2, PL)], mirror="x")
    wood += [grp("gable_frame", [box("king", [2.80, 4.2, 0], [.08, 1.3, .14], RD), box("tie", [2.80, 3.95, 0], [.08, .11, 1.9], RD),
                                 box("board", [3.55, 4.82, 0], [.07, .42, .10], RD_D)], mirror="x")]
    wood[-1]["children"].pop(-1)
    tl, wd = r.parts("slope", pitch=.29)
    tile = [grp("slopes", tl, mirror="z"), *r.ridge("ridge", .15, .16), grp("rakes", r.rake("rake", 3.23, .11), mirror="xz")]
    wood += [grp("eaves", wd, mirror="z")]
    leaves = {}
    for nm, s in (("left", -1), ("right", 1)):
        piv = [s*.615, 0, Z-.06]; w = .60
        kids = [box("leaf", [-s*w/2, F+.98, 0], [w, 1.66, .06], W), box("panel", [-s*w/2, F+.52, .03], [.40, .46, .025], W_D),
                lattice("lat", -s*w/2, F+1.33, .03, .36, .78, frame=W_D, bar=W_L, back="#3a2618", nx=3, ny=4, t=.045), ball("pull", [-s*(w-.07), F+.86, .05], [.06, .06, .05], IR)]
        leaves[nm] = [grp("leaf", [grp("swung", kids, rotate=[0, -s*78 if False else s*78, 0])], at=piv)]
    mats = {"Stone": {"material": "granite"}, "Wood": {"material": "pine", "finish": ["painted"], "hollow": True}, "Plaster": {"material": "plaster", "hollow": True},
            "Tile": {"material": "roof_tile", "hollow": True}, "Wood_left": {"material": "pine", "finish": ["painted"]}, "Wood_right": {"material": "pine", "finish": ["painted"]}}
    about = ("Mass: a stone platform with a coping and three steps, a timber frame of red pillars, plaster walls, green lattice windows, painted beams with brackets and a curved gable tile roof with a ridge and rakes. "
             "The middle door stands open into a bare room; its two leaves hinge on the jambs. Symmetry: x, roof also z.")
    return about, tags("shrine", ["shrine hall", "temple hall", "ancestral hall", "sadang", "temple"], "ground", mats,
                       parts={f"{n}_leaf": {"layers": [f"Wood_{n}"], "joint": "hinge", "pivot": [s*.615, 0, Z-.06], "axis": [0, 1, 0]} for n, s in (("left", -1), ("right", 1))}, setting=["temple"]), [
        L("Stone", bounded(stone, [8.0, 7, 5.6], [0, 3.5, 0], ST), .9), L("Wood", bounded(wood, [8.0, 7, 5.6], [0, 3.5, 0], W), .7), L("Plaster", bounded(plaster, [8.0, 7, 5.6], [0, 3.5, 0], PL), .9), L("Tile", bounded(tile, [8.0, 7, 5.6], [0, 3.5, 0], GT), .7), L("Wood_left", leaves["left"], .7), L("Wood_right", leaves["right"], .7)]


def house_courtyard():
    P = .60; TOP = 2.72
    back = Roof(4.72, 1.50, .95, 2.82, .28); side = Roof(2.80, 1.42, .88, 2.74, .22)
    stone = [box("back_base", [0, P/2, -2.55], [8.7, P, 2.2], "#a49f93"), box("side_base", [3.30, P/2, .65], [2.1, P, 4.3], "#a49f93", mirror="x"),
             box("yard", [0, .22, .9], [4.6, .44, 4.8], ST_D), box("flags", [0, .45, .9], [4.6, .02, 4.8], "#8f8a7e"),
             box("fj", [0, .45, .9], [.02, .2, 5], ST_D, mode="seam", blend=.022, repeat=lin(5, 1, 1, .8)), box("fj2", [0, .45, .9], [5, .2, .02], ST_D, mode="seam", blend=.022, repeat=lin(1, 1, 5, 0, 0, .8)),
             box("front_wall", [1.53, .60, 3.12], [1.55, 1.20, .34], ST_L, mirror="x"),
             box("bed", [0, .31, 0], [9.6, .016, 8], ST_D, mode="seam", blend=.022), box("bed2", [0, .80, 3.12], [4.8, .016, .6], ST_D, mode="seam", blend=.022),
             box("heads", [0, .16, 0], [.016, .30, 8], ST_D, mode="seam", blend=.022, repeat=lin(13, 1, 1, .66)), box("heads_u", [.33, .56, 0], [.016, .48, 8], ST_D, mode="seam", blend=.022, repeat=lin(13, 1, 1, .66)),
             box("heads_side", [0, .16, .3], [10, .30, .016], ST_D, mode="seam", blend=.022, repeat=lin(1, 1, 10, 0, 0, .66)),
             box("gate_step", [0, .11, 3.55], [1.5, .22, .40], ST, bevel=.12), box("gate_sill", [0, .42, 3.12], [1.5, .12, .40], ST, bevel=.1)]
    # plaster volumes
    plaster = [box("back_block", [0, (P+TOP)/2, -2.55], [8.4, TOP-P, 1.80], PL), box("maru_cut", [0, 1.55, -1.75], [2.3, 1.9, 1.5], "#8a7a5e", mode="sub"),
               box("side_block", [3.30, (P+TOP)/2, .55], [1.70, TOP-P, 4.4], PL, mirror="x"),
               grp("back_gables", [grp("at_roof", [gable_tri("g", back, 4.14, .12, 1.0, TOP-.05, PL)], at=[0, 0, -2.55])], mirror="x"),
               grp("side_gables", [grp("turn", [gable_tri("g", side, 2.32, .12, .95, TOP-.05, PL)], at=[3.30, 0, .45], rotate=[0, -90, 0])], mirror="x")]
    wood = []
    def frame(n, x0, x1, at, turn, nb, wins=(), door=False):
        """Timber frame on a wall face facing +z of its own group: posts, sill, mid and head rails, lattice windows in the bays."""
        w = x1-x0; s = w/nb
        k = [box("post", [(x0+x1)/2, (P+TOP)/2, 0], [.13, TOP-P, .13], W, repeat=lin(nb+1, 1, 1, s)),
             box("sill", [(x0+x1)/2, P+.08, 0], [w+.13, .15, .15], W_D), box("head", [(x0+x1)/2, TOP-.08, 0], [w+.13, .17, .16], W), box("mid", [(x0+x1)/2, P+.62, 0], [w, .09, .11], W)]
        for j, (bay, hh, y) in enumerate(wins):
            xx = x0+s*(bay+.5)
            k.append(lattice(f"w{j}", xx, y, .0, min(s*.55, .80), hh, frame=W_D, bar=W, back="#e9dfc0", nx=3, ny=3, t=.06))
        return grp(n, k, at=at, rotate=[0, turn, 0])
    win = lambda bays: [(b, .80, P+1.22) for b in bays]
    wood += [frame("f_back_out", -4.2, 4.2, [0, 0, -3.46], 180, 6, win((1, 4))),
             frame("f_back_l", -4.2, -1.15, [0, 0, -1.64], 0, 2, win((1,))), frame("f_back_r", 1.15, 4.2, [0, 0, -1.64], 0, 2, win((0,))),
             grp("sides", [frame("yard_face", -2.1, 2.1, [2.46, 0, .65], -90, 4, win((0, 2))), frame("outer_face", -2.1, 2.1, [4.14, 0, .65], 90, 4, win((1, 3))),
                           frame("front_face", -.83, .83, [3.30, 0, 2.74], 0, 2, win((0, 1)))], mirror="x"),
             box("maru", [0, P+.04, -1.95], [2.3, .10, 1.0], W), box("maru_joint", [0, P+.09, -1.95], [.012, .1, 1.1], W_D, mode="seam", blend=.015, repeat=lin(7, 1, 1, .30)),
             cyl("maru_post", [1.15, (P+TOP)/2, -1.62], .10, TOP-P, W, mirror="x"), box("maru_head", [0, TOP-.10, -1.62], [2.4, .2, .16], W),
             lattice("maru_door_l", -.55, P+1.0, -2.47, .70, 1.55, frame=W_D, bar=W, back="#e9dfc0", nx=3, ny=5), lattice("maru_door_r", .55, P+1.0, -2.47, .70, 1.55, frame=W_D, bar=W, back="#e9dfc0", nx=3, ny=5)]
    wood += [grp("back_gable_wood", [box("king", [4.22, 3.2, -2.55], [.07, .9, .11], W), box("tie", [4.22, 3.05, -2.55], [.07, .09, 1.3], W)], mirror="x"),
             grp("side_gable_wood", [box("king", [3.30, 3.15, 2.83], [.11, .85, .07], W), box("tie", [3.30, 2.98, 2.83], [1.25, .09, .07], W)], mirror="x")]
    # roofs
    tl, wd = back.parts("back", pitch=.29)
    tile = [grp("back_roof", [grp("slopes", tl, mirror="z"), *back.ridge("ridge", .12, .16), grp("rakes", back.rake("rake", 4.42, .085), mirror="xz")], at=[0, 0, -2.55])]
    wood.append(grp("back_eaves", [grp("u", wd, mirror="z")], at=[0, 0, -2.55]))
    tl, wd = side.parts("side", pitch=.29)
    tile.append(grp("side_roofs", [grp("turned", [grp("slopes", tl, mirror="z"), *side.ridge("ridge", .11, .15), grp("rakes", side.rake("rake", 2.52, .08), mirror="xz")], at=[3.30, 0, .45], rotate=[0, 90, 0])], mirror="x"))
    wood.append(grp("side_eaves", [grp("turned", [grp("u", wd, mirror="z")], at=[3.30, 0, .45], rotate=[0, 90, 0])], mirror="x"))
    # coping of the front wall, and the gate with its own little roof
    cop = Roof(.80, .36, .20, 1.24, .03); ctl, _ = cop.parts("cop", pitch=.20, rafters=False)
    tile.append(grp("coping", [grp("c", [grp("slopes", ctl, mirror="z"), cyl("roll", [0, 1.47, 0], .07, 1.6, GT_L, axis="x")], at=[1.53, 0, 3.12])], mirror="x"))
    gr = Roof(1.02, .66, .40, 2.42, .14); gtl, gwd = gr.parts("gate", pitch=.22)
    tile.append(grp("gate_roof", [grp("slopes", gtl, mirror="z"), *gr.ridge("ridge", .075, .09)], at=[0, 0, 3.12]))
    wood.append(grp("gate_eaves", [grp("u", gwd, mirror="z")], at=[0, 0, 3.12]))
    wood += [box("gate_post", [.69, 1.38, 3.12], [.16, 1.86, .30], W, bevel=.06, mirror="x"), box("lintel", [0, 2.24, 3.12], [1.62, .18, .32], W_D), box("tie_up", [0, 2.42, 3.12], [1.5, .2, .24], W)]
    leaves = {}
    for nm, s in (("left", -1), ("right", 1)):
        kids = [box("leaf", [-s*.305, 1.31, 0], [.61, 1.68, .07], W), box("boards", [-s*.305, 1.31, 0], [.008, 3, 1], W_D, mode="seam", blend=.016, repeat=lin(2, 1, 1, .2)),
                box("strap", [-s*.305, 1.31, .04], [.54, .07, .02], IR, repeat=lin(1, 3, 1, 0, .55)), ball("pull", [-s*.53, 1.18, .07], [.08, .08, .05], IR)]
        leaves[nm] = [grp("leaf", kids, at=[s*.61, 0, 3.18])]
    mats = {"Stone": {"material": "granite", "hollow": True}, "Wood": {"material": "pine", "hollow": True}, "Plaster": {"material": "plaster", "hollow": True},
            "Tile": {"material": "roof_tile", "hollow": True}, "Wood_left": "pine", "Wood_right": "pine"}
    about = ("Mass: a raised stone base, a back wing and two side wings of plaster in a timber frame round a paved yard, closed in front by a low stone wall with a small roofed gate. Curved gable tile roofs on each wing. "
             "Cut: the open wooden hall in the back wing. Windows are lattice panels; the two gate leaves hinge. Mirror x.")
    return about, tags("house", ["courtyard house", "hanok", "korean house", "manor", "home"], "ground", mats,
                       parts={f"{n}_leaf": {"layers": [f"Wood_{n}"], "joint": "hinge", "pivot": [s*.61, 0, 3.18], "axis": [0, 1, 0]} for n, s in (("left", -1), ("right", 1))}, setting=["home", "town"]), [
        L("Stone", stone, .9), L("Wood", wood, .7), L("Plaster", plaster, .9), L("Tile", tile, .7), L("Wood_left", leaves["left"], .7), L("Wood_right", leaves["right"], .7)]


def corridor_covered():
    R0, al = 8.0, math.radians(26); cz = R0*(1+math.cos(al))/2; C = [0, 0, cz]
    pos = lambda rr, a, y: [rr*math.sin(a), y, cz-rr*math.cos(a)]
    def wedge(c, extra=0.0):
        a = al+extra; Q = 15
        return [box("end_r", [-math.cos(a)*Q, 3, cz-math.sin(a)*Q], [2*Q, 12, 2*Q], c, rotate=[0, -math.degrees(a), 0], mode="intersect"),
                box("end_l", [math.cos(a)*Q, 3, cz-math.sin(a)*Q], [2*Q, 12, 2*Q], c, rotate=[0, math.degrees(a), 0], mode="intersect")]
    band = lambda n, r0, r1, y0, y1, c, extra=0.0: grp(n, [cyl("o", [0, (y0+y1)/2, cz], r1, y1-y0, c), cyl("i", [0, (y0+y1)/2, cz], r0, y1-y0+.2, c, mode="sub"), *wedge(c, extra)])
    stone = [band("floor", R0-1.12, R0+1.12, 0, .26, "#a49f93"), band("floor_top", R0-1.17, R0+1.17, .22, .32, ST_L),
             grp("joints", [band("j", R0-.012, R0+.012, .2, .4, ST_D)], mode="seam", blend=.022)]
    wood, tile = [], []
    n = 6
    for i in range(n+1):
        a = -al+.022+(2*al-.044)*i/n
        for j, rr in enumerate((R0-.82, R0+.82)):
            stone.append(box(f"base{i}_{j}", pos(rr, a, .38), [.34, .14, .34], ST, rotate=[0, -math.degrees(a), 0], bevel=.25))
            wood.append(cyl(f"col{i}_{j}", pos(rr, a, 1.52), .105, 2.16, RD, round=.02))
            wood.append(box(f"head{i}_{j}", pos(rr, a, 2.54), [.30, .13, .34], GR, rotate=[0, -math.degrees(a), 0], bevel=.25))
        wood.append(grp(f"cross{i}", [box("b", [0, 2.68, 0], [.15, .17, 1.95], GR, bevel=.1), box("e", [0, 2.68, 0], [.16, .11, 1.99], OCH)], at=pos(R0, a, 0), rotate=[0, -math.degrees(a), 0]))
    for j, rr in enumerate((R0-.82, R0+.82)):
        wood += [band(f"beam{j}", rr-.08, rr+.08, 2.60, 2.82, GR), band(f"beam_red{j}", rr-.10, rr+.10, 2.80, 2.90, RD), band(f"rail{j}", rr-.045, rr+.045, .76, .85, RD), band(f"rail_low{j}", rr-.035, rr+.035, .50, .57, RD_D)]
    # curved gable roof: two turned profiles about the centre of the bend
    B, H, YE = 1.38, .86, 2.95
    prof = lambda g: [(B, -.02), (B*.76, .12), (B*.52, .28), (B*.28, .50), (B*.08, .74), (.02, H)]
    def shell(nm, t0, t1, c, inner=B, extra=.02):
        outer = [[R0+d, YE+h+t1] for d, h in prof(0)]; hole = [[R0-d, YE+h+t1] for d, h in prof(0)]
        under_o = [[R0+d, YE+h+t0] for d, h in prof(0)]; under_i = [[R0-d, YE+h+t0] for d, h in prof(0)]
        def turned(nm2, pts, col, **k): return lathe(nm2, [0, YE, cz], [[r, y-YE] for r, y in pts], col, **k)
        top = grp("solid", [turned("o", outer, c), turned("i", hole, c, mode="sub")])
        low = grp("cut", [turned("o", under_o, c), turned("i", under_i, c, mode="sub")], mode="sub")
        return [top, low, cyl("eave_o", [0, YE+.5, cz], R0+inner, 3, c, mode="intersect"), cyl("eave_i", [0, YE+.5, cz], R0-inner, 4, c, mode="sub"), *wedge(c, extra)]
    tile.append(grp("shell", shell("s", -.09, .0, GT_D)))
    nrad = round(2*math.pi*R0/.26)
    tile.append(grp("rolls", [box("slabs", [0, YE+.6, cz], [.13, 2.2, 3.2], GT, repeat=rad(nrad, R0)), grp("cut", shell("r", -.03, .075, GT), mode="intersect"),
                              grp("courses", [cyl("o", [0, YE+.5, cz], R0+.46, 3, GT_D), cyl("i", [0, YE+.5, cz], R0+.45, 4, GT_D, mode="sub")], mode="seam", blend=.022),
                              grp("courses2", [cyl("o", [0, YE+.5, cz], R0-.46, 3, GT_D), cyl("i", [0, YE+.5, cz], R0-.47, 4, GT_D, mode="sub")], mode="seam", blend=.022)]))
    tile.append(grp("ends", [box("slabs", [0, YE+.1, cz], [.17, .6, 3.2], GT_L, repeat=rad(nrad, R0)), grp("cut", shell("e", -.05, .095, GT_L), mode="intersect"),
                             grp("lip", [cyl("o", [0, YE+.1, cz], R0+B-.07, 1, GT_L), cyl("i", [0, YE+.1, cz], R0-B+.07, 2, GT_L, mode="sub")], mode="sub")]))
    tile += [band("ridge", R0-.13, R0+.13, YE+H-.10, YE+H+.16, GT_D, .03), band("ridge_cap", R0-.075, R0+.075, YE+H+.14, YE+H+.27, GT_L, .035)]
    wood.append(grp("boards", shell("b", -.14, -.08, GR_D, B-.07, .0)))
    wood.append(grp("rafters", [box("poles", [0, YE+.3, cz], [.085, 1.8, 3.2], RD, repeat=rad(round(nrad*.8), R0)), grp("cut", shell("p", -.22, -.12, RD, B-.12, .0), mode="intersect")]))
    for s in (-1, 1):
        a = s*(al-.012); turn = -math.degrees(a)
        gable = [box("tri_a", [0, 3.14, 0], [.10, .46, 1.9], PL), box("cut_top", [0, 3.62, .52], [.3, .5, 1.6], PL, mode="sub", rotate=[31, 0, 0], mirror="z")]
        wood.append(grp(f"gable{s}", [box("king", [0, 3.20, 0], [.15, .62, .16], GR), box("tie", [0, 2.95, 0], [.14, .13, 1.75], RD)], at=pos(R0, a, 0), rotate=[0, turn, 0]))
        stone.append(box(f"step_end{s}", pos(R0, s*(al-.03), .30), [.3, .04, 2.2], ST, rotate=[0, turn, 0]))
        for k, sz in enumerate((1, -1)):
            pts = [(0, YE+h+.10, sz*d, .085) for d, h in prof(0)][::-1]
            tile.append(grp(f"rake{s}{k}", [spl("ridge", pts, GT_D), spl("cap", [(x, y+.08, z, .048) for x, y, z, _ in pts], GT_L)], at=pos(R0, s*(al-.005), 0), rotate=[0, turn, 0]))
    mats = {"Stone": {"material": "granite"}, "Wood": {"material": "pine", "finish": ["painted"], "hollow": True}, "Tile": {"material": "roof_tile", "hollow": True}}
    about = ("Mass: a curved stone floor, two rows of red columns with rails and painted beams, and a gable tile roof that bends with it: profiles turned about the centre of the bend and cut off at both ends. "
             "Repeats: tile rolls and rafters radiate from that centre; seven pairs of columns. Flat radial ends.")
    return about, tags("corridor", ["covered corridor", "covered walkway", "gallery", "cloister", "haengnang"], "ground", mats, setting=["palace", "temple", "garden"]), [L("Stone", bounded(stone, [8.5, 6, 3.7], [0, 2.5, 0], ST), .9), L("Wood", bounded(wood, [8.5, 6, 3.7], [0, 2.5, 0], W), .7), L("Tile", bounded(tile, [8.5, 6, 3.7], [0, 2.5, 0], GT), .7)]


FS, FS_D, FS_L = "#bcb8aa", "#6f6b61", "#d0ccbf"
def parapet(n, z, half=2.5):
    """Breast wall with four merlons on the wall face at z (its thickness .34), half gaps at the ends; stands on y 2.8."""
    mer = [box("merlon", [0, 3.55, z], [1.00, .56, .34], FS_L), box("cap", [0, 3.87, z], [1.06, .11, .44], FS, bevel=.3),
           box("loop", [0, 3.54, z], [.13, .17, 1], "#35322c", mode="sub"), box("joint", [0, 3.55, z], [1.2, .012, .5], FS_D, mode="seam", blend=.022)]
    return grp(n, [box("breast", [0, 3.05, z], [2*half, .50, .34], FS), box("course", [0, 3.05, z], [2*half+.1, .022, .5], FS_D, mode="seam", blend=.028),
                   box("heads", [0, 3.05, z], [.022, .52, .5], FS_D, mode="seam", blend=.028, repeat=lin(5, 1, 1, 1.0)),
                   grp("merlons", mer, repeat=lin(4, 1, 1, 1.25))])


def wall_body():
    ys = [round(i*.40, 3) for i in range(8)]                        # seven courses, 0 .. 2.8
    return [box("body", [0, 1.40, 0], [5.0, 2.80, 1.60], FS),
            courses("joints", ys, .625, lambda i: .3125*(i % 2), FS_D, half=2.5, z=.80, j=.034, d=.04),
            box("walk_x", [0, 2.8, 0], [.016, .1, 1.3], FS_D, mode="seam", blend=.022, repeat=lin(7, 1, 1, .625)), box("walk_z", [0, 2.8, 0], [5.2, .1, .016], FS_D, mode="seam", blend=.022, repeat=lin(1, 1, 3, 0, 0, .42))]


def wall_fortress():
    s = wall_body()+[box("moulding", [0, 2.80, .80], [5.0, .12, .14], FS_L, bevel=.35, mirror="z"), parapet("para_front", .66), parapet("para_back", -.66)]
    about = ("Mass: a 5 m long, 1.6 m thick wall of dressed granite with a walk on top at 2.8 m, a moulding and on each side a breast wall with four capped merlons. Cut: coursed joints, a loophole in each merlon. "
             "Ends flat and square, half a gap at each end, so copies continue the crenels. Sockets at the ends.")
    return about, tags("wall", ["fortress wall", "city wall", "castle wall", "rampart", "battlement"], "ground", {"Stone": {"material": "granite"}}, sockets=ends(2.5), setting=["castle"]), [L("Stone", s, .9)]


def wall_fortress_stairs():
    s = wall_body()+[box("moulding", [0, 2.80, -.80], [5.0, .12, .14], FS_L, bevel=.35), parapet("para_back", -.66)]
    n, run, rise = 13, .27, 2.8/14
    for i in range(n):
        h = rise*(i+1); x = 2.45-run*(i+.5); s.append(box(f"step{i}", [x, h/2, 1.23], [run+.012, h, .90], FS if i % 2 else "#a29c8c"))
        s.append(box(f"tread{i}", [x+.015, h-.028, 1.24], [run+.035, .062, .96], FS_L, bevel=.2))
    x1 = 2.45-run*n
    s += [box("landing", [x1-.40, 1.40, 1.23], [.82, 2.80, .90], FS), box("landing_cap", [x1-.40, 2.772, 1.24], [.84, .062, .96], FS_L, bevel=.2),
          grp("stair_beds", [box("bed", [0, 1.20, 1.70], [5.4, .018, .12], FS_D, repeat=lin(1, 6, 1, 0, .40))], mode="seam", blend=.024)]
    about = ("Mass: the same 5 m granite wall with its walk at 2.8 m, a breast wall with merlons on the outer side only, and a solid stone stair of thirteen steps and a landing against the inner side. Cut: coursed joints, loopholes. "
             "Ends flat and square like the plain fortress wall. Sockets at the ends.")
    return about, tags("wall", ["fortress wall stairs", "rampart stairs", "castle wall with stairs", "city wall", "battlement"], "ground", {"Stone": {"material": "granite"}}, sockets=ends(2.5), setting=["castle"]), [L("Stone", s, .9)]


TYPES.update({"gate_red_arrow": "architecture/gates", "pavilion_hexagonal": "architecture/buildings", "hall_shrine": "architecture/buildings", "house_courtyard": "architecture/buildings",
              "corridor_covered": "architecture/buildings", "wall_fortress": "architecture/walls", "wall_fortress_stairs": "architecture/walls"})


# ================================================================ run
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x if v is not None]
    return round(x, 5) if isinstance(x, float) else x
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1


def main(args):
    for t in args or list(TYPES):
        about, tg, layers = globals()[t](); d = ROOT / "korean" / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / "c01.json", "w"), indent=1)
        print(t, sum(count(x) for l in layers for x in l["shapes"]))


if __name__ == "__main__":
    main(sys.argv[1:])
