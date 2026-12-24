"""AR04: Sahel earth house kit (african) and pueblo adobe kit (native_american).
Usage: python tools/designs/ar04.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

MUD, MUD_D, MUD_L, DARK = "#b98046", "#94602f", "#c8955a", "#3a2416"
PALM, PALM_D, PALM_L = "#6e4a2c", "#4a2f1c", "#94693f"
WHITE, BLACK, RED = "#e6dabd", "#2e2925", "#a2402c"
STRAW, STRAW_D, STRAW_L = "#c4a05a", "#9d7c40", "#d8ba74"
ROPE, IRON, IRON_L = "#8f7246", "#4a4d51", "#777c82"
AD, AD_D, AD_L, AD_HOLE = "#cfa87a", "#b08a5f", "#dbba8e", "#4a3424"
LOG, LOG_D, LOG_L = "#7d5636", "#553722", "#a07a52"
STONE, STONE_D = "#a99a84", "#8c7d69"


def tags(is_, aka, mount, layers, **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": {n: ({"material": v} if isinstance(v, str) else v) for n, v in layers.items()}, **k}
def R(v): return [round(float(x), 4) for x in v]
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}
def walls2(x=1.5): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
POST = {"post": {"joins": "wall", "at": [0, 0, 0]}}
MUDM = {"material": "mud"}
def PAINT(m="mud"): return {"material": m, "finish": ["painted"]}
def ends(c, w=3.0, h=5.0, d=3.0): return box("ends", [0, h/2-.0, 0], [w, h, d], c, mode="intersect")


def lumps(n, seed, xs, y0, y1, z, c, size=(.8, .55), proud=.028, blend=.12, both=True):
    """Soft unevenness: flat ellipsoids that just break the face z (both faces)."""
    r = random.Random(seed); out = []
    for s in ((1, -1) if both else (1,)):
        for i, x in enumerate(xs):
            w, h = size[0]*r.uniform(.7, 1.15), size[1]*r.uniform(.7, 1.2); d = .14
            out.append(ball(f"{n}{i}{'f' if s > 0 else 'b'}", [x+r.uniform(-.1, .1), r.uniform(y0, y1), s*(z-d/2+proud*r.uniform(.6, 1.2))], [w, h, d], c, blend=blend))
    return out


def pinnacle(n, x, y0, y1, r, c=MUD, z=0, **k):
    h = y1-y0
    return lathe(n, [x, y0+h/2, z], [[r*.9, -h/2], [r, -h*.34], [r*.86, -h*.06], [r*.58, h*.2], [r*.34, h*.38], [r*.16, h*.47], [0, h/2]], c, **k)


def beams(n, xs, y, out, r=.072, c=PALM, z=0):
    """Palm beam ends right through a wall: each a split log, the split cut into both ends."""
    kids = []
    for i, x in enumerate(xs):
        yy = y+(.022 if i % 2 else -.012); o = out-(.04 if i % 3 == 1 else 0)
        kids += [cyl(f"log{i}", [x, yy, z], r, 2*o, c, axis="z", round=.12),
                 box(f"split{i}", [x+(.012 if i % 2 else -.012), yy, z], [.022, 2*r+.02, 2*o+.1], PALM_D, rotate=[0, 0, 25 if i % 2 else -35], mode="sub"),
                 cyl(f"core{i}", [x, yy, z], r*.42, 2*o-.015, PALM_L, axis="z")]
    return grp(n, kids)


# ================================================================ SAHEL
def mud_wall_body(seed, top=2.86):
    body = [box("body", [0, (top-.2)/2, 0], [3.2, top-.2, .50], MUD, round=.02),
            cyl("crest", [0, top-.2, 0], .25, 3.2, MUD, axis="x"),
            box("foot", [0, .14, 0], [3.2, .28, .58], MUD_D, round=.3, blend=.07),
            *lumps("lump", seed, [-.85, -.1, .75], .7, 2.3, .25, MUD)]
    return body


def wall_earth_beams():
    mud = mud_wall_body(3)
    for x in (-1.18, 1.18):
        mud += [box(f"pier{x}", [x, 1.38, 0], [.32, 2.76, .66], MUD, round=.45, cone=.14, blend=.06),
                pinnacle(f"tip{x}", x, 2.62, 3.22, .19, blend=.07)]
    mud += [ball("sag_a", [0, 3.02, 0], [.9, .34, .9], MUD, mode="sub", blend=.09),
            pinnacle("nub", 0, 2.70, 3.02, .11, blend=.06),
            box("gutter", [0, 2.56, 0], [3.3, .035, 1], MUD_D, mode="seam", blend=.022), ends(MUD)]
    wood = [beams("upper", [-.78, -.28, .28, .78], 2.42, .46), beams("lower", [-.78, -.28, .28, .78], 1.66, .44),
            beams("pier_top", [-1.18, 1.18], 2.05, .52), beams("pier_low", [-1.18, 1.18], 1.20, .52)]
    return ("Mass: a mud wall .5 thick with a rounded crest, a swollen foot and two tapering buttress piers ending in pointed pinnacles above the crest. Unevenness: soft bulges blended into both faces. Repeats: two rows of split palm beam ends (toron) right through the wall. Ends flat and square at x +-1.5.",
            tags("wall", ["mud wall", "earth wall", "djenne wall", "sahel wall", "adobe wall with beams"], "ground", {"Mud": MUDM, "Wood": "log"}, sockets=walls2(), setting=["home", "town"]),
            [L("Mud", mud, .97), L("Wood", wood, .85)])


def diamond(n, at, s, c, d, **k): return box(n, at, [s, s, d], c, rotate=[0, 0, 45], **k)
def teeth(n, y, h, pitch, z, c, up=True, d=.05, shift=0.0):
    """A row of triangles (point up or down), base on y, on both faces; as many as fit 3 m."""
    s = pitch*.86/math.sqrt(2); m = round(3.0/pitch)
    tri = [box("sq", [0, 0, 0], [s, s, d], c, rotate=[0, 0, 45]), box("half", [0, (.5 if up else -.5)*h, 0], [pitch, h, d+.1], c, mode="intersect")]
    return grp(n, [grp("side", [grp("tri", tri, at=[0, y, 0], repeat=lin(m, 1, 1, pitch, 0, 0))], at=[shift, 0, z])], mirror="z")


def wall_relief_painted():
    mud = mud_wall_body(8, 2.86)
    mud = [m for m in mud if not m["name"].startswith("lump")]+[*lumps("lump", 8, [-.8, .8], 2.3, 2.6, .25, MUD, (.7, .35), .015)]
    mud += [box("cap", [0, 2.80, 0], [3.2, .14, .60], MUD_L, round=.45, blend=.04),
            *[pinnacle(f"nub{i}", x, 2.80, 3.14, .13, blend=.05) for i, x in enumerate((-1.0, 0, 1.0))],
            ends(MUD)]
    z = .262
    band = lambda n, y, h, c, d=.045: box(n, [0, y, z-.008], [3.0, h, d], c, mirror="z")
    white, red, black = [], [], []
    red += [band("dado", .46, .34, RED, .09), band("top_line", 2.50, .09, RED)]
    black += [band("line_low", .68, .08, BLACK, .06), band("line_mid", 2.02, .08, BLACK), band("line_up", 2.62, .08, BLACK, .06)]
    white += [teeth("teeth_low", .72, .21, .30, z, WHITE), teeth("teeth_dado", .33, .25, .375, z+.030, WHITE, d=.04),
              teeth("teeth_up", 2.20, .19, .30, z, WHITE)]
    black += [teeth("teeth_down", 2.43, .19, .30, z, BLACK, up=False, shift=.0)]
    white[-1] = teeth("teeth_up", 2.11, .20, .30, z, WHITE, shift=0)
    for i, x in enumerate((-1.0, 0, 1.0)):
        y = 1.43
        white.append(box(f"panel{i}", [x, y, z-.01], [.78, .90, .04], WHITE, mirror="z"))
        red.append(box(f"field{i}", [x, y, z+.012], [.66, .78, .036], RED, mirror="z"))
        white.append(diamond(f"d1_{i}", [x, y, z+.030], .44, WHITE, .036, mirror="z"))
        black.append(diamond(f"d2_{i}", [x, y, z+.044], .29, BLACK, .036, mirror="z"))
        red.append(diamond(f"d3_{i}", [x, y, z+.058], .14, RED, .036, mirror="z"))
        black += [diamond(f"dot{i}{a}{b}", [x+a*.245, y+b*.30, z+.030], .09, BLACK, .03, mirror="z") for a in (-1, 1) for b in (-1, 1)]
    black.append(box("post_strip", [-.5, 1.43, z], [.10, .90, .04], BLACK, mirror="z"))
    black[-1] = grp("strips", [box("s", [0, 1.43, z-.006], [.11, .90, .045], BLACK, mirror="z")], repeat=lin(2, 1, 1, 1.0, 0, 0))
    black.append(box("end_strip", [1.47, 1.43, z-.006], [.06, .90, .045], BLACK, mirror="xz"))
    return ("Mass: a mud wall with a flat rounded coping and three small pinnacles. Relief on both faces, raised a few cm: a red dado with white teeth, black string courses, rows of white and black triangles, three white framed red panels with stepped diamonds. Repeats: teeth, panels. Ends flat at x +-1.5 so the pattern runs on.",
            tags("wall", ["painted wall", "relief wall", "patterned mud wall", "decorated house wall", "sahel wall"], "ground", {"Mud": MUDM, "Mud_white": PAINT(), "Mud_red": PAINT(), "Mud_black": PAINT()}, sockets=walls2(), setting=["home", "palace"]),
            [L("Mud", mud, .97), L("Mud_white", white, .9), L("Mud_red", red, .9), L("Mud_black", black, .9)])


def post_corner_earth():
    mud = [box("foot", [0, .18, 0], [1.02, .36, 1.02], MUD_D, round=.3),
           box("shaft", [0, 1.52, 0], [.90, 2.88, .90], MUD, round=.22, cone=.20, blend=.08),
           box("collar", [0, 2.95, 0], [.86, .16, .86], MUD_L, round=.4, blend=.03),
           pinnacle("tip", 0, 2.93, 3.82, .36, blend=.05),
           grp("corner_nubs", [pinnacle("nub", 0, 2.90, 3.36, .11, blend=.04)], at=[0, 0, 0]) ]
    mud[-1] = pinnacle("nub", .30, 2.92, 3.34, .11, z=.30, mirror="xz", blend=.03)
    for s, ax in ((1, "x"), (1, "z")):
        q = (lambda a, y: [a, y, 0]) if ax == "x" else (lambda a, y: [0, y, a])
        for sg in (1, -1):
            mud.append(box(f"rib_{ax}{sg}", q(sg*.385, 1.25), [.18, 2.3, .26] if ax == "x" else [.26, 2.3, .18], MUD, round=.5, rotate=[0, 0, sg*2.3] if ax == "x" else [-sg*2.3, 0, 0], blend=.05))
    wood = []
    for i, (y, o) in enumerate(((2.55, .56), (1.90, .60), (1.25, .63))):
        wood += [cyl(f"bx{i}", [0, y, .17], .06, 2*o, PALM, axis="x", round=.12, mirror="z"), cyl(f"bz{i}", [.17, y-.17, 0], .06, 2*o, PALM, axis="z", round=.12, mirror="x"),
                 cyl(f"cx{i}", [0, y, .17], .026, 2*o+.016, PALM_L, axis="x", mirror="z"), cyl(f"cz{i}", [.17, y-.17, 0], .026, 2*o+.016, PALM_L, axis="z", mirror="x")]
    return ("Mass: a battered square mud buttress on a swollen foot, a collar, one tall pointed cone and four small ones at the corners. Added: a rounded rib up each face. Repeats: palm beam ends in three tiers on all four sides. Symmetric in x and z.",
            tags("post", ["corner post", "mud pinnacle", "buttress", "earth pillar", "djenne pinnacle"], "ground", {"Mud": MUDM, "Wood": "log"}, sockets=POST, setting=["home", "town"]),
            [L("Mud", mud, .97), L("Wood", wood, .85)])


def arch(n, w, y0, y_spring, d, c, z=0, **k):
    return grp(n, [box("body", [0, (y0+y_spring)/2, z], [w, y_spring-y0+.01, d], c), cyl("head", [0, y_spring, z], w/2, d, c, axis="z")], **k)


def door_studded():
    wi, ys = .98, 1.52
    mud = [arch("surround", 1.62, 0, 1.52, .66, MUD),
           box("foot", [.68, .14, 0], [.34, .28, .78], MUD_D, round=.35, mirror="x", blend=.05),
           box("jamb_pier", [.70, 1.0, 0], [.24, 2.0, .76], MUD, round=.45, cone=.12, mirror="x", blend=.05),
           pinnacle("horn", .70, 1.90, 2.50, .14, mirror="x", blend=.06), pinnacle("crown", 0, 2.20, 2.72, .15, blend=.08),
           arch("opening", wi, -.2, ys, 1.2, DARK, mode="sub"),
           grp("rebate", [arch("o", wi+.22, -.2, ys, .2, MUD_D), arch("i", wi+.08, -.2, ys, .4, MUD_D, mode="sub")], at=[0, 0, .34], mode="sub"),
           grp("rebate_b", [arch("o", wi+.22, -.2, ys, .2, MUD_D), arch("i", wi+.08, -.2, ys, .4, MUD_D, mode="sub")], at=[0, 0, -.34], mode="sub"),
           grp("teeth", [diamond("t", [0, 0, .28], .075, MUD_D, .09)], at=[0, ys, 0], repeat=rad(16, .70, "z"), mode="sub"),
           box("below", [0, -1, 0], [4, 2, 2], MUD, mode="sub")]
    mud[-2] = grp("teeth", [diamond(f"t{i}", [.69*math.cos(math.radians(a)), ys+.69*math.sin(math.radians(a)), .33], .085, MUD_D, .09) for i, a in enumerate(range(15, 180, 25))], mode="sub")
    w = wi-.02; z = -.02
    leaf = [arch("slab", w, .012, ys, .10, PALM, z=z),
            box("plank_joints", [0, 1.0, z], [.004, 3, 1], PALM_D, mode="seam", blend=.018, repeat=lin(4, 1, 1, w/5, 0, 0))]
    metal = []
    for i, y in enumerate((.30, .98, 1.56)):
        ww = w-.04 if y < ys else 2*math.sqrt((w/2)**2-(y-ys)**2)-.06
        metal += [box(f"strap{i}", [0, y, z+.056], [ww, .10, .03], IRON, round=.15),
                  ball(f"nail{i}", [0, y, z+.072], [.055, .055, .045], IRON_L, repeat=lin(5, 1, 1, ww/5.4, 0, 0))]
    metal += [ball("boss", [0, .64, z+.05], [.10, .10, .07], IRON_L, repeat=lin(4, 1, 1, .22, 0, 0)),
              ball("boss_up", [0, 1.27, z+.05], [.10, .10, .07], IRON_L, repeat=lin(4, 1, 1, .22, 0, 0)),
              ball("boss_top", [0, 1.80, z+.05], [.12, .12, .08], IRON_L), ball("boss_top2", [.21, 1.74, z+.05], [.09, .09, .065], IRON_L, mirror="x"),
              cyl("plate", [.26, 1.12, z+.06], .085, .03, IRON_L, axis="z", round=.3),
              grp("ring", [cyl("o", [.26, 1.05, z+.085], .085, .028, IRON, axis="z", round=.4), cyl("i", [.26, 1.05, z+.085], .058, .2, IRON, axis="z", mode="sub")])]
    return ("Mass: a thick arched mud surround with battered jamb piers, two side horns and a crowning pinnacle. Cut: arched opening with a rebate and a ring of diamond sinkings. Leaf: five palm planks (seams), three iron straps with domed nails, rows of big iron bosses, a ring pull. Hinged on the left.",
            tags("door", ["studded door", "wooden door", "arched door", "mud house door", "plank door"], "opening", {"Mud": MUDM, "Wood_leaf": "lumber", "Metal_leaf": {"material": "iron", "hollow": True}},
                 cut={"shape": "arch", "at": [0, 0, 0], "size": [1.30, 2.14]}, parts={"leaf": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [-.49, 0, -.02], "axis": [0, 1, 0]}}, setting=["home", "palace"]),
            [L("Mud", mud, .97), L("Wood_leaf", leaf, .75), L("Metal_leaf", metal, .5, .9)])


def tri_hole(n, x, y, w, h, up, c):
    s = w/math.sqrt(2); d = 1.4
    sq = box("sq", [0, 0, 0], [s, s, d], c, rotate=[0, 0, 45]); hh = (.5 if up else -.5)
    half = box("half", [0, hh*w, 0], [w+.1, w, d+.1], c, mode="intersect")
    return grp(n, [sq, half], at=[x, y, 0])


def window_pierced():
    mud = [box("panel", [0, .66, 0], [1.20, 1.12, .54], MUD, round=.10),
           box("sill", [0, .09, 0], [1.34, .18, .66], MUD_L, round=.4, blend=.03),
           box("head", [0, 1.22, 0], [1.34, .16, .64], MUD_L, round=.4, blend=.03),
           pinnacle("horn", .55, 1.22, 1.48, .11, mirror="x", blend=.04), pinnacle("mid", 0, 1.22, 1.43, .10, blend=.04),
           box("recess", [0, .66, .33], [.92, .82, .24], MUD_D, round=.04, mode="sub"),
           box("recess_b", [0, .66, -.33], [.92, .82, .24], MUD_D, round=.04, mode="sub")]
    holes = [diamond("centre", [0, .66, 0], .19, DARK, 1.4)]
    for i, (x, y) in enumerate(((-.29, .66), (.29, .66))):
        holes.append(diamond(f"side{i}", [x, y, 0], .12, DARK, 1.4))
    for x in (-.29, 0, .29):
        holes += [tri_hole(f"up{x}", x, .84, .24, .12, True, DARK), tri_hole(f"dn{x}", x, .48, .24, .12, False, DARK)]
    for h in holes: h["mode"] = "sub"
    mud += holes
    white = [grp("teeth", [grp("t", [box("sq", [0, 0, 0], [.085, .085, .03], WHITE, rotate=[0, 0, 45]), box("half", [0, .05, 0], [.2, .1, .1], WHITE, mode="intersect")], at=[0, 1.19, .318], repeat=lin(8, 1, 1, .15, 0, 0))], mirror="z")]
    return ("Mass: a squat mud frame with a swollen sill and head and three small pinnacles. Cut: a sunk screen on both faces, pierced right through by a symmetric pattern of triangles and diamonds. Added: a row of white painted teeth on the head.",
            tags("window", ["pierced window", "lattice window", "mud window", "screen window", "vent"], "opening", {"Mud": MUDM, "Mud_white": PAINT()}, cut={"shape": "rect", "at": [0, .08, 0], "size": [1.06, 1.14]}, setting=["home"]),
            [L("Mud", mud, .97), L("Mud_white", white, .9)])


def column_carved_palace():
    import he10
    from he16 import up
    C, D, CL, CD = "#a66c3e", "#2c180e", "#c99560", "#6a4026"
    fig = he10.statue_ancestor()[2][0]["shapes"]
    def clean(x):
        if isinstance(x, list): return [clean(q) for q in x if q["name"] not in ("base", "facets", "beard") and not q["name"].startswith("base")]
        if "children" in x: x = {**x, "children": clean(x["children"])}
        return x
    fig = clean(fig)
    from he06 import recolor
    lighter = {"#7c4b30": "#a66c3e", "#8d5b38": "#c08a55", "#54321f": "#7a4c2c", "#3d2114": "#5e3820", "#38211a": "#4c2e1e"}
    fig = [recolor(q, lighter) for q in fig]
    F = 2.05; y0 = .22-.068*F+.03
    wood = [cyl("plinth", [0, .08, 0], .36, .16, CD, round=.1), cyl("drum", [0, .21, 0], .30, .14, C, round=.1),
            grp("plinth_teeth", [diamond("t", [0, 0, 0], .06, D, .06)], at=[0, .08, 0], repeat=rad(16, .36), mode="sub"),
            grp("mother", fig, at=[0, y0, 0], size=F)]
    top = y0+.72*F
    # child on the mother's back
    wood += [ball("child_body", [0, y0+.37*F, -.15], [.24, .34, .20], CL), ball("child_head", [0, y0+.47*F, -.17], [.19, .22, .19], CL),
             box("sling", [0, y0+.33*F, -.14], [.34, .10, .22], CD, round=.4)]
    s0 = top-.05
    wood += [cyl("disc_low", [0, s0+.05, 0], .30, .12, C, round=.2),
             grp("disc_teeth", [diamond("t", [0, 0, 0], .06, D, .06)], at=[0, s0+.05, 0], repeat=rad(14, .30), mode="sub"),
             cyl("disc_up", [0, s0+.14, 0], .25, .09, CD, round=.2)]
    b = s0+.18
    hy = b+.42  # horse back
    wood += [cyl("horse_body", [0, hy, -.02], .155, .50, C, axis="z", round=.7),
             ball("rump", [0, hy+.02, -.17], [.34, .33, .27], C, blend=.04), ball("chest", [0, hy, .15], [.32, .31, .24], C, blend=.04),
             rod("leg_f", (.11, b, .17), (.10, hy, .15), .058, C, mirror="x", round=.2), rod("leg_b", (.11, b, -.19), (.10, hy, -.17), .062, C, mirror="x", round=.2),
             cyl("hoof_f", [.11, b+.03, .175], .07, .07, CD, mirror="x", round=.2), cyl("hoof_b", [.11, b+.03, -.19], .07, .07, CD, mirror="x", round=.2),
             spl("neck", [(0, hy+.02, .17, .11), (0, hy+.19, .25, .082), (0, hy+.30, .28, .065)], C, .025),
             spl("face", [(0, hy+.32, .27, .072), (0, hy+.22, .36, .058), (0, hy+.13, .41, .048)], C, .02),
             ball("horse_eye", [.064, hy+.29, .31], [.04, .04, .04], D, mirror="x"),
             rod("ear", (.04, hy+.35, .25), (.07, hy+.45, .23), .026, C, mirror="x", round=.5),
             box("mane", [0, hy+.24, .19], [.04, .30, .09], CD, rotate=[28, 0, 0], round=.3),
             spl("tail", [(0, hy+.08, -.27, .055), (0, hy-.10, -.33, .05), (0, hy-.30, -.29, .03)], CD),
             box("saddle_cloth", [0, hy+.05, -.03], [.34, .20, .20], CD, round=.3),
             grp("cloth_pattern", [diamond("d", [0, 0, 0], .065, CL, .045)], at=[.165, hy+.04, -.03], mirror="x")]
    wood[-1] = box("cloth_mark", [.17, hy+.04, -.03], [.03, .075, .075], CL, rotate=[45, 0, 0], mirror="x")
    r = hy+.12
    wood += [rod("thigh", (.07, r+.04, -.05), (.20, hy+.05, .06), .062, C, mirror="x", round=.5),
             rod("shin", (.20, hy+.05, .06), (.20, hy-.20, .03), .048, C, mirror="x", round=.5), ball("foot", [.20, hy-.21, .07], [.09, .07, .15], CD, mirror="x"),
             spl("torso", [(0, r, -.05, .105), (0, r+.17, -.05, .09), (0, r+.29, -.05, .115)], C, .02),
             spl("arm", [(.10, r+.30, -.05, .048), (.19, r+.17, .0, .042), (.085, r+.11, .13, .037)], C, mirror="x"),
             cyl("belt", [0, r+.07, -.05], .112, .05, CD, round=.3), cyl("necklace", [0, r+.40, -.045], .085, .035, CL, round=.5)]
    h = r+.54
    wood += [ball("head", [0, h, -.035], [.23, .30, .23], C),
             ball("socket", [.052, h+.025, .075], [.085, .06, .06], CD, mode="sub", mirror="x"),
             ball("eye", [.052, h+.018, .058], [.062, .038, .045], CL, mirror="x"), box("lid_line", [.052, h+.018, .08], [.06, .008, .02], D, mode="sub", mirror="x"),
             spl("brow", [(0, h+.062, .078, .016), (.055, h+.075, .07, .016), (.095, h+.045, .048, .012)], C, mirror="x"),
             spl("nose", [(0, h+.05, .08, .014), (0, h-.035, .10, .027)], C, .008),
             ball("mouth", [0, h-.08, .068], [.09, .042, .05], CL), box("mouth_line", [0, h-.08, .095], [.08, .009, .02], D, mode="sub")]
    cap_y = 3.02
    wood += [lathe("crown", [0, h+.19, -.035], [[.125, -.09], [.11, -.02], [.075, .06], [.06, .09]], CD),
             box("crown_band", [0, h+.115, -.035], [.26, .04, .26], CL, round=.5)]
    ct = h+.27
    wood += [box("capital_a", [0, ct+.04, 0], [.40, .10, .40], C, round=.15),
             box("capital_b", [0, ct+.14, 0], [.54, .12, .54], CD, round=.12),
             grp("cap_teeth", [diamond("t", [0, ct+.14, .27], .065, CL, .03)], repeat=lin(5, 1, 1, .10, 0, 0)),
             diamond("cap_teeth_b", [0, ct+.14, -.27], .065, CL, .03),
             box("fork", [0, ct+.27, 0], [.60, .16, .34], C, round=.15), cyl("cradle", [0, ct+.50, 0], .25, .7, D, axis="z", mode="sub")]
    wood = [{k: v for k, v in w.items() if v is not None} for w in wood]
    return ("Carved from one trunk: a ringed base, a standing mother with a child slung on her back, a drum on her head carrying a mounted rider with a tall crown, and a forked capital. Reuses the pack's ancestor figure at twice the size for the mother. Cut: teeth round base and drums, eyes, mouth.",
            tags("column", ["carved post", "veranda post", "house post", "totem pillar", "yoruba post"], "ground", {"Wood": {"material": "lumber", "finish": ["carved", "polished"]}}, depicts="woman", setting=["palace", "home"]),
            [L("Wood", wood, .65)])


def thatch_tiers(n, Rr, H, tiers, teeth_n=34, y0=0.0, hole=False):
    """Stacked skirts of thatch making a cone: each with a ragged lower edge (radial cuts) and grooves down it."""
    out = []; cols = [STRAW, STRAW_D, STRAW, STRAW_D, STRAW_L, STRAW, STRAW_D]
    rnd = random.Random(int(Rr*10))
    for i in range(tiers):
        f0 = i/tiers; f1 = min(1, (i+1.7)/tiers)
        r0 = Rr*(1-f0*.93); r1 = Rr*(1-f1*.93)+.06; ya = y0+H*f0; yb = y0+H*f1
        h = yb-ya; th = min(.34, h*.55)
        prof = [[max(.02, r0-.22), 0], [r0+.05, .02], [r0+.06, .09], [(r0+r1)/2+.02, h*.55], [r1, h*.97], [max(0, r1-.1), h]]
        kids = [lathe("skirt", [0, ya, 0], prof, cols[i])]
        m = max(11, round(teeth_n*1.25*r0/Rr)); da = 360/m
        kids.append(grp("notches", [box("v", [0, ya-.02, r0+.02], [.12, .34, .30], STRAW_D, rotate=[0, 0, 45])], repeat=rad(m, 0), mode="sub", rotate=[0, i*13, 0]))
        kids.append(grp("streaks", [rod("g", (0, ya, r0+.07), (0, ya+h*.82, r0+(r1-r0)*.82+.05), .033, STRAW_D)], repeat=rad(m, 0), mode="sub", rotate=[0, i*13+da/2, 0]))
        out.append(grp(f"{n}{i}", kids))
    return out


def roof_thatch_cone():
    Rr, H = 2.05, 2.25
    th = thatch_tiers("tier", Rr, H, 5, 38, y0=.12)
    th += [lathe("hollow", [0, .0, 0], [[1.82, -.1], [1.70, .12], [.9, .85], [.3, 1.35], [0, 1.5]], STRAW_D, mode="sub")]
    top = H+.12
    th += [lathe("knot_neck", [0, top+.02, 0], [[.24, -.22], [.14, .0], [.11, .08], [.2, .2], [.16, .3], [0, .40]], STRAW_L),
           grp("knot_cuts", [box("v", [0, top+.27, .2], [.035, .24, .12], STRAW_D)], repeat=rad(12, 0), mode="sub")]
    ring_ = lambda n, y, r, t: grp(n, [cyl("o", [0, y, 0], r+t, t*1.6, ROPE, round=.8), cyl("i", [0, y, 0], r-t, .4, ROPE, mode="sub")])
    rope = [ring_("tie_a", top+.03, .14, .045), ring_("tie_b", top-.13, .21, .045),
            ring_("tie_c", .12+H*.62, Rr*(1-.62*.93)+.06, .045)]
    wood = [grp("rafters", [rod("r", (0, .0, Rr+.04), (0, .62, Rr-.72), .055, PALM, round=.2)], repeat=rad(18, 0))]
    return ("Mass: a cone of five overlapping thatch skirts, hollow underneath. Cut: ragged notched eaves and grooves down each skirt. Added: a tied straw top knot, grass rope bands, pole rafter ends under the eave. Radial.",
            tags("roof", ["thatched roof", "conical roof", "straw roof", "hut roof", "grass roof"], "roof", {"Thatch": {"material": "thatch", "hollow": True}, "Wood": "log", "Rope": "rope"}, setting=["home", "farm"]),
            [L("Thatch", th, .98), L("Wood", wood, .85), L("Rope", rope, .95)])


def roof_flat_parapet():
    mud = [box("slab", [0, .28, 0], [3.0, .28, 3.0], MUD, round=.22),
           box("wall", [0, .56, 0], [3.04, .42, 3.04], MUD, round=.3, blend=.05),
           box("deck", [0, .92, 0], [2.46, 1.0, 2.46], MUD_D, round=.14, mode="sub", blend=.03),
           *[ball(f"dip{i}", [x, .86, z], [s, .2, .5 if abs(z) > 1 else s], MUD, mode="sub", blend=.07) for i, (x, z, s) in enumerate(((-.7, 1.4, .8), (.8, -1.4, .9), (-1.4, -.6, .6), (1.4, .5, .7)))],
           pinnacle("corner", 1.33, .62, 1.30, .20, z=1.33, mirror="xz", blend=.06),
           pinnacle("mid_back", 0, .66, 1.12, .13, z=-1.37, blend=.05), pinnacle("mid_front", 0, .66, 1.12, .13, z=1.37, blend=.05),
           pinnacle("mid_side", 1.37, .66, 1.12, .13, mirror="x", blend=.05),
           box("scupper_cut", [.65, .50, 1.4], [.24, .18, .5], DARK, mode="sub"),
           grp("teeth", [diamond("t", [0, .45, 1.53], .11, MUD_D, .08)], repeat=lin(9, 1, 1, .27, 0, 0), mode="sub")]
    wood = [cyl("beam", [0, .12, 0], .09, 3.44, PALM, axis="z", round=.12, repeat=lin(5, 1, 1, .62, 0, 0)),
            cyl("core", [0, .12, 0], .04, 3.46, PALM_L, axis="z", repeat=lin(5, 1, 1, .62, 0, 0))]
    clay = [grp("spout", [cyl("pipe", [0, 0, 0], .11, .78, RED, axis="z", round=.1), cyl("lip", [0, 0, .37], .14, .09, RED, axis="z", round=.3),
                          cyl("bore", [0, 0, .2], .07, 1.2, DARK, axis="z", mode="sub"), box("open", [0, .11, .24], [.13, .16, .5], DARK, mode="sub")], at=[.65, .50, 1.62], rotate=[10, 0, 0])]
    return ("Mass: a thick mud slab with a soft parapet round a sunk deck. Cut: worn dips in the parapet, a scupper hole, a row of diamond sinkings on the front. Added: five palm beams running through and out front and back, pinnacles on corners and mid sides, a clay rain spout.",
            tags("roof", ["flat roof", "mud roof", "parapet roof", "terrace roof", "earth roof"], "roof", {"Mud": MUDM, "Wood": "log", "Terracotta": {"material": "terracotta", "hollow": True}},
                 sockets={"spout": {"for": "water", "at": [.65, .42, 2.0], "dir": [0, 0, 1], "size": .12}}, setting=["home", "town"]),
            [L("Mud", mud, .97), L("Wood", wood, .85), L("Terracotta", clay, .7)])


def stairs_earth():
    n, rise, run, w = 9, .22, .265, 1.25
    r = random.Random(4); mud = []
    z0 = n*run/2
    for i in range(n):
        y = rise*(i+1); zf = z0-run*i
        ln = zf+z0
        mud.append(box(f"step{i}", [r.uniform(-.015, .015), y/2, (zf-z0)/2], [w, y, ln], MUD_L if i % 2 else MUD, round=min(.14, .05/max(.2, min(y, ln))*2), blend=.015))
    for i in range(n):
        y = rise*(i+1); zf = z0-run*i
        mud.append(ball(f"wear{i}", [r.uniform(-.14, .14), y+.075, zf-.02], [1.0, .19, .30], MUD_L, mode="sub", blend=.04))
    x = -w/2-.14; H = n*rise
    slope_a = math.degrees(math.atan2(rise, run)); ln = math.hypot(H, n*run)
    side = [box("wall", [x, (H+.6)/2, 0], [.36, H+.6, n*run+.1], MUD, round=.2),
            box("above", [x, .46+H/2+1.0*math.cos(math.radians(slope_a)), 1.0*math.sin(math.radians(slope_a))], [1, 2.0, 5], MUD, rotate=[slope_a, 0, 0], mode="sub", blend=.04),
            rod("rail", (x, .52, z0-.02), (x, H+.40, -z0+.22), .19, MUD_L, blend=.05, round=.9),
            pinnacle("newel", x, 0, 1.10, .25, z=z0-.04, blend=.05), pinnacle("top", x, H*.7, H+.98, .24, z=-z0+.16, blend=.06)]
    mud.append(grp("side", side, blend=.04))
    mud.append(box("foot", [x, .10, 0], [.50, .20, n*run+.22], MUD_D, round=.4, blend=.05))
    mud.append(box("floor", [0, -1, 0], [6, 2, 6], MUD, mode="sub"))
    wood = [cyl("beam", [x, .0, 0], .065, .66, PALM, axis="x", round=.12) for _ in ()]
    for i, (z, y) in enumerate(((.55, .42), (-.15, .80), (-.80, 1.25), (-.80, .55))):
        wood += [cyl(f"beam{i}", [x-.08, y, z], .065, .46, PALM, axis="x", round=.12), cyl(f"core{i}", [x-.09, y, z], .028, .46, PALM_L, axis="x")]
    return ("Mass: nine solid mud steps rising away from the front beside a thick side wall with a sloped rounded rail and two pinnacles. Cut: a worn hollow in every tread. Added: palm beam ends in the side wall.",
            tags("stairs", ["steps", "mud stairs", "earth steps", "staircase", "stair"], "ground", {"Mud": MUDM, "Wood": "log"}, setting=["home", "town"]),
            [L("Mud", mud, .97), L("Wood", wood, .85)])


# ================================================================ write
A, N = "african/architecture/", "native_american/architecture/"
TYPES = {"wall_earth_beams": A+"walls", "wall_relief_painted": A+"walls", "post_corner_earth": A+"posts", "door_studded": A+"doors", "window_pierced": A+"windows",
         "column_carved_palace": A+"columns", "roof_thatch_cone": A+"roofs", "roof_flat_parapet": A+"roofs", "stairs_earth": A+"stairs",
         "hut_round": A+"buildings", "shelter_togu": A+"buildings", "fence_reed": A+"fences",
         "wall_adobe": N+"walls", "wall_adobe_window": N+"walls", "post_corner_adobe": N+"posts", "door_t_shaped": N+"doors", "window_adobe": N+"windows", "roof_vigas": N+"roofs"}
NUM = ROOT / "_scratch/ar04/numbers.json"


def main(names):
    if (ROOT / "tools/designs/ar04b.py").exists():
        import ar04b
        globals().update({k: getattr(ar04b, k) for k in TYPES if hasattr(ar04b, k)})
    NUM.parent.mkdir(parents=True, exist_ok=True)
    num = json.loads(NUM.read_text()) if NUM.exists() else {}
    for t in names:
        d = ROOT / TYPES[t] / t
        if t not in num:
            i = 1
            while (d / "candidates" / f"c{i:02d}.json").exists(): i += 1
            num[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        (d / "candidates").mkdir(exist_ok=True)
        (d / "candidates" / f"{num[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")
        NUM.write_text(json.dumps(num))


if __name__ == "__main__":
    sys.modules["ar04"] = sys.modules[__name__]
    main(sys.argv[1:])
