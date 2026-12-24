"""NO05: Norse architecture, tools and hardware; First Nations sleds and frame; six redos (First Nations, Native American).
Usage: python tools/designs/no05.py [type ...]   (writes candidates/c01.json; redos: c02.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from no03 import tags, mat, M, R4, tube, torus, spline, disc, bar, poly
from no04 import path_, arc, sorted_ccw, smooth
from he03 import weave

TYPES = {}
def design(path, c=1):
    def f(fn): TYPES[path.split("/")[-1]] = (path, fn, c); return fn
    return f

def plait(m, n, W, H, r, y0=0.0):
    """Closed strands of a plait m cells wide and n high (billiard paths), turns rounded: [(x, y, r), ...]."""
    A, B = 2*m, 2*n; seen = set(); out = []
    for sx in range(1, A, 2):
        x, y, dx, dy = sx, 0, 1, 1; path = []
        while True:
            path.append((x, y)); x += dx; y += dy
            if x in (0, A): dx = -dx
            if y in (0, B): dy = -dy
            if (x, y) == (sx, 0): break
        cells = {frozenset((path[i], path[(i+1) % len(path)])) for i in range(len(path))}
        if cells & seen: continue
        seen |= cells
        d = [((p[0]*(1-k/4)+q[0]*k/4), (p[1]*(1-k/4)+q[1]*k/4)) for p, q in zip(path, path[1:]+path[:1]) for k in range(4)]
        for _ in range(2):
            d = [tuple(sum(d[(i+j) % len(d)][a] for j in range(-2, 3))/5 for a in (0, 1)) for i in range(len(d))]
        out.append([(-W/2+p*W/A, y0+q*H/B, r) for p, q in d+d[:1]])
    return out

WOOD, WOOD_L, WOOD_D, WOOD_G = "#7a4a2c", "#9a6a42", "#4a2f20", "#5a371f"
IRON, IRON_D, IRON_L = "#60656b", "#34373b", "#9aa0a6"
ROPE, ROPE_D = "#c3a268", "#8a6f42"


# ================================================================ PART 1
@design("norse/architecture/walls/panel_interlace")
def panel():
    W, H, T = 1.4, 2.0, .22
    core = box("core", [0, H/2, 0], [W, H, .12], WOOD_G)
    stiles = grp("stiles", [box("stile", [W/2-.11, H/2, 0], [.22, H, T], WOOD, round=.06)], mirror="x")
    stiles = box("stile", [W/2-.11, H/2, 0], [.22, H, T], WOOD, mirror="x")
    rails = [box("foot", [0, .12, 0], [W-.43, .24, T-.012], WOOD), box("head", [0, H-.12, 0], [W-.43, .24, T-.012], WOOD),
             grp("boards", [box("j", [0, 0, 0], [.014, .26, .4], WOOD_D)], at=[0, .12, 0], repeat=lin(4, 1, 1, .2, 0, 0), mode="seam", blend=.012),
             grp("boards2", [box("j", [0, 0, 0], [.014, .26, .4], WOOD_D)], at=[0, H-.12, 0], repeat=lin(4, 1, 1, .2, 0, 0), mode="seam", blend=.012)]
    pegs = grp("pegs", [grp("p", [ball("peg", [W/2-.11, y, T/2], [.07, .07, .04], WOOD_D) for y in (.12, H-.12)], mirror="x")], mirror="z")
    st = plait(3, 5, .94, 1.50, .046, .25)
    bands = weave("band", st, lambda u, v, h: (u, v, .066+h), WOOD_L, amp=.55, step=.04, lift=-.15)
    front = grp("interlace", bands, mirror="z")
    t = tags("wall", "ground", {"Wood": mat("oak", finish=["carved"])}, aka=["wall panel", "carved wall", "interlace", "knotwork panel", "hall wall"], setting=["home", "ceremony"],
             sockets={"left": {"joins": "wall", "at": [-W/2, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [W/2, 0, 0], "dir": [1, 0, 0]}})
    return ("Mass: a framed oak wall panel, two stiles and two rails of short boards round a sunk field. Carved: a six-strand plait crossing over and under, on both faces. Cut: board joints. Added: pegs.",
            t, [L("Wood", [core, stiles, *rails, pegs, front], .7)])


@design("norse/architecture/posts/post_carved")
def post():
    H, w = 2.4, .36
    body = [box("shaft", [0, H/2, 0], [w, H-.04, w], WOOD, round=.04),
            box("base", [0, .18, 0], [.48, .36, .48], WOOD, round=.07), box("cap", [0, H-.21, 0], [.48, .42, .48], WOOD, round=.07),
            grp("necks", [box("n", [0, y, 0], [.42, .045, .42], WOOD_L, round=.2) for y in (.385, H-.445)])]
    cuts, carve = [], []
    st = plait(1, 6, .22, 1.34, .034, .46)
    for i in range(4):
        cuts.append(grp(f"recess{i}", [box("r", [0, 1.14, w/2], [.27, 1.40, .09], WOOD_G)], rotate=[0, 90*i, 0], mode="sub"))
        carve.append(grp(f"knot{i}", weave(f"s{i}_", st, lambda u, v, h: (u, v, w/2-.03+h), WOOD_L, amp=.5, step=.03, lift=-.2), rotate=[0, 90*i, 0]))
        yc = H-.21
        cuts.append(grp(f"capface{i}", [box("sq", [0, yc, .24], [.32, .28, .05], WOOD_G)], rotate=[0, 90*i, 0], mode="sub"))
        carve.append(grp(f"capknot{i}", [bar("d1", (-.14, yc-.12), (.14, yc+.12), .042, .032, WOOD_L, z=.222), bar("d2", (-.14, yc+.12), (.14, yc-.12), .042, .032, WOOD_L, z=.224),
                                         torus("ring", [0, yc, .226], .085, .021, WOOD_L)], rotate=[0, 90*i, 0]))
    t = tags("post", "ground", {"Wood": mat("oak", finish=["carved"])}, aka=["carved post", "pillar", "wooden column", "corner post", "doorpost"], setting=["home", "ceremony"],
             sockets={"post": {"joins": "wall", "at": [0, 0, 0]}})
    return ("Mass: a square oak post with a thick base block and capital block. Cut: a long sunk panel on each face. Carved: a two-strand twist in each panel, a knot and ring on each face of the capital. Added: neck mouldings.",
            t, [L("Wood", body+cuts+carve, .7)])


@design("norse/architecture/roofs/gable_carved")
def gable():
    RISE, HALF, y0 = 1.62, 1.55, .16
    a = math.degrees(math.atan2(RISE, HALF)); l = math.hypot(RISE, HALF)
    infill = grp("infill", [poly("tri", [(-1.36, y0-.03), (1.36, y0-.03), (0, y0+1.42)], .09, WOOD_G),
                            grp("joints", [box("j", [0, .8, 0], [.016, 1.8, .4], WOOD_D)], repeat=lin(13, 1, 1, .2, 0, 0), mode="seam", blend=.014)], at=[0, 0, .10])
    tie = [box("tie", [0, y0/2, .12], [2.86, y0, .18], WOOD, round=.08), box("collar", [0, .74, .14], [1.55, .11, .1], WOOD, round=.1)]
    boards = []
    for s, nm in ((1, "r"), (-1, "l")):
        k = [box("board", [l/2, 0, 0], [l+.04, .30, .11], WOOD, round=.05),
             grp("scallop", [cyl("c", [0, 0, 0], .085, .4, WOOD_D, axis="z")], at=[l/2, -.185, 0], repeat=lin(8, 1, 1, .255, 0, 0), mode="sub"),
             box("field", [l/2-.02, .02, .055], [l-.22, .17, .04], WOOD_G, mode="sub")]
        st = [[(.13+i*(l-.30)/60, .02+f*.052*math.sin(math.pi*i/60*6), .024) for i in range(61)] for f in (1, -1)]
        k += weave(f"{nm}w", st, lambda u, v, h: (u, v, .045+h), WOOD_L, amp=.55, step=.028, lift=-.1)
        ang = 180-a if s > 0 else a
        # local x runs from the eave up to the apex
        boards.append(grp(f"rake_{nm}", [grp("b", k if s < 0 else [{**q, "name": q["name"]} for q in k])], at=[s*HALF, y0-.02, .25 if s > 0 else .255], rotate=[0, 0 if s < 0 else 180, a]))
    fin = [box("stem", [0, 1.93, .31], [.17, .92, .09], WOOD, round=.12),
           box("crest", [0, 2.50, .31], [.25, .30, .09], WOOD, round=.3), box("tip", [0, 2.70, .31], [.13, .22, .09], WOOD, round=.4),
           grp("knobs", [cyl("k", [.13, y, .31], .065, .09, WOOD, axis="z", round=.25) for y in (2.22, 2.43, 2.62)], mirror="x"),
           grp("notches", [cyl("n", [.185, y, .31], .06, .3, WOOD_D, axis="z", mode="sub") for y in (2.325, 2.53)], mirror="x"),
           grp("eyes", [cyl("o", [0, y, .36], .052, .03, WOOD_D, axis="z") for y in (2.50,)], mode="sub"),
           ball("boss", [0, 2.50, .345], [.06, .06, .05], WOOD_L),
           grp("lines", [torus("t", [0, y, .355], .045, .011, WOOD_D, axis="z") for y in (1.80, 2.02, 2.24)], mode="sub"),
           bar("v1", (-.045, 1.88), (.045, 1.94), .022, .03, WOOD_D, z=.358, mode="sub"), bar("v2", (-.045, 2.10), (.045, 2.16), .022, .03, WOOD_D, z=.358, mode="sub")]
    roof, rl = [], l+.05
    for i in range(6):                                  # i = 0 at the eave
        d = (i+.5)*rl/6
        x = HALF+.02-d*math.cos(math.radians(a)); y = y0+.02+d*math.sin(math.radians(a))
        roof.append(grp(f"row{i}", [box("s", [0, i*.0015, -.17], [rl/6*1.22, .055, .74], "#6a4a34" if i % 2 else "#7b583d", round=.1),
                                    grp("gaps", [box("g", [0, 0, -.17+(.06 if i % 2 else 0)], [rl/6*1.5, .2, .018], "#3d2a1c")], repeat=lin(1, 1, 5, 0, 0, .145), mode="sub")],
                        at=[x, y, 0], rotate=[0, 0, -a+5]))
    shingles = grp("slopes", roof, mirror="x")
    ridge = [box("ridge", [0, y0+RISE+.03, -.17], [.13, .14, .76], WOOD, round=.15),
             grp("teeth", [box("t", [0, 0, 0], [.07, .075, .075], WOOD_L, rotate=[45, 0, 0])], at=[0, y0+RISE+.105, -.2], repeat=lin(1, 1, 6, 0, 0, .12))]
    t = tags("gable", "roof", {"Wood": mat("oak", finish=["carved"]), "Tile": mat("lumber")}, aka=["gable end", "bargeboards", "roof end", "longhouse roof", "carved roof"], setting=["home", "ceremony"])
    return ("Mass: two wide bargeboards meeting over a plank gable on a tie beam, a short run of shingled roof behind, a tall notched finial board at the apex. Cut: scalloped lower edges, sunk fields, plank joints, shingle gaps. Carved: a two-strand interlace along each bargeboard.",
            t, [L("Wood", [infill, *tie, *boards, *ridge, *fin], .7), L("Tile", [shingles], .8)])


def cut_dir(n, centre, d, v, c, **k):
    """A half space cut: removes what lies further than d from centre along v."""
    m = math.sqrt(sum(q*q for q in v)); v = [q/m for q in v]; s = 1.0
    return box(n, R4([centre[i]+v[i]*(d+s/2) for i in range(3)]), [s, s*1.6, s*1.6], c, mode="sub", round=.0,
               rotate=[0, round(math.degrees(math.asin(-v[2])), 2), round(math.degrees(math.atan2(v[1], v[0])), 2)], **k)


@design("norse/props/fishing/sinker")
def sinker():
    ST, ST2 = "#8a8d84", "#7a7d74"
    cx = -.11; c = (cx, .165, 0)
    stone = [box("mass", [cx, .17, 0], [.29, .345, .22], ST, round=.55), ball("belly", [cx-.01, .12, 0], [.31, .25, .23], ST, blend=.04)]
    cuts = [((1, .15, .35), .128), ((-1, .3, .25), .130), ((.35, -.1, 1), .096), ((-.55, .2, 1), .100), ((.1, .75, .7), .150), ((.7, .7, -.1), .150), ((-.75, .65, -.15), .150),
            ((.55, .1, -1), .100), ((-.4, -.2, -1), .098), ((.05, .8, -.6), .148), ((-.6, -.7, .4), .165), ((.75, -.6, .1), .165), ((.0, -1, 0), .158), ((-.2, .35, 1), .110)]
    stone += [cut_dir(f"f{i}", c, d, v, ST2 if i % 3 else ST, blend=.012) for i, (v, d) in enumerate(cuts)]
    stone.append(cyl("hole", [cx+.015, .255, 0], .033, .4, "#3c3e39", axis="z", mode="sub", blend=.012))
    r = .0145
    lash = [path_("eye", [(cx+.015, .255, -.085), (cx+.015, .248, .02), (cx+.015, .256, .110), (cx+.022, .305, .122), (cx+.045, .385, .065), (cx+.075, .425, .0),
                          (cx+.045, .385, -.065), (cx+.022, .305, -.115), (cx+.015, .255, -.085)], r, ROPE)]
    def whip(n, p, ang):
        return grp(n, [grp("turns", [torus("t", [0, 0, 0], .019, .0115, ROPE_D, axis="y")], repeat=lin(1, 4, 1, 0, .019, 0))], at=list(p), rotate=[0, 0, ang])
    lash += [whip("knot1", (cx+.08, .428, 0), -72),
             path_("run", [(cx+.075, .425, 0), (cx+.15, .455, 0), (cx+.23, .43, 0), (cx+.285, .375, 0)], r*1.15, ROPE),
             whip("knot2", (cx+.288, .368, 0), 40),
             path_("loop", [(cx+.29, .375, 0), (cx+.265, .28, .012), (cx+.245, .15, .02), (cx+.262, .05, .02), (cx+.315, .016, .02), (cx+.37, .05, .02), (cx+.38, .15, .015), (cx+.34, .29, .008), (cx+.288, .37, 0)], r, ROPE)]
    t = tags("sinker", "surface", {"Stone": mat("stone"), "Rope": mat("rope")}, aka=["net weight", "fishing weight", "anchor stone", "stone on a rope"], setting=["harbour", "camp"], scale=2)
    return ("Mass: a thick rough stone, faceted by tilted cuts on every side. Cut: a hole near the top. Added: a rope through the hole with two whipped knots and a hanging loop.",
            t, [L("Stone", stone, .95), L("Rope", lash, .9)])


@design("norse/props/fishing/fish_spear")
def fish_spear():
    I, IL = "#6b7076", "#a9afb5"
    shaft = [lathe("shaft", [0, .70, 0], [[0, -.70], [.026, -.67], [.024, -.4], [.0235, .3], [.025, .70]], "#8a5a34")]
    bind = [grp("turns", [torus("t", [0, 0, 0], .030, .0125, ROPE, axis="y")], at=[0, 1.34, 0], repeat=lin(1, 7, 1, 0, .021, 0))]
    iron = [cyl("socket", [0, 1.45, 0], .030, .12, I, round=.1), box("yoke", [0, 1.52, 0], [.10, .045, .036], I, round=.4),
            spline("mid", [(0, 1.50, 0, .021), (0, 1.70, 0, .018), (0, 1.90, 0, .010)], I),
            poly("mid_head", [(-.040, 1.84), (0, 1.80), (.040, 1.84), (0, 1.985)], .022, IL)]
    side = [spline("tine", [(.012, 1.50, 0, .022), (.085, 1.56, 0, .021), (.132, 1.66, 0, .019), (.138, 1.78, 0, .017), (.122, 1.87, 0, .013), (.108, 1.935, 0, .010)], I),
            poly("barb_a", sorted_ccw([(.128, 1.83), (.128, 1.875), (.062, 1.775)]), .018, IL),
            poly("barb_b", sorted_ccw([(.135, 1.71), (.137, 1.765), (.072, 1.66)]), .018, IL)]
    iron.append(grp("tines", side, mirror="x"))
    t = tags("fish_spear", "held", {"Wood": mat("lumber"), "Rope": mat("rope"), "Metal": mat("wrought_iron")}, aka=["leister", "trident", "eel spear", "fishing spear"], setting=["harbour", "camp"])
    return ("Mass: a long round shaft, an iron head of three tines at the top: a straight middle point and two springing side tines. Added: inward barbs, a cord binding at the joint. Symmetry: the side tines mirrored.",
            t, [L("Wood", shaft, .65), L("Rope", bind, .9), M("Metal", iron, .45)])


@design("norse/props/workshop/bellows")
def bellows():
    WD, WDD, LE, LED = "#94603a", "#5c3720", "#6e3c24", "#48261a"
    def pear(n, g, z, t, c, **k):
        """Pear outline, the round end at the bottom (y .15 .. ), narrowing to the nozzle at the top."""
        return grp(n, [cyl("round", [0, .34, 0], .19+g, t, c, axis="z", round=.12),
                       poly("neck", [(-.182-g, .385), (.182+g, .385), (.048+g*.5, .665), (-.048-g*.5, .665)], t, c, ),
                       ], at=[0, 0, z], **k)
    boards = [pear("front", 0, .075, .034, WD), pear("back", 0, -.075, .034, WD)]
    skin = [pear("fold0", -.026, 0, .126, LED)]+[pear(f"fold{i}", -.006, z, .026, LE) for i, z in enumerate((-.038, 0, .038))]
    handles = []
    for z, n in ((.078, "hf"), (-.078, "hb")):
        handles += [box(n, [0, .115, z], [.082, .23, .028], WD, round=.15), box(n+"_end", [0, .035, z], [.098, .07, .028], WD, round=.55),
                    cyl(n+"_eye", [0, .042, z], .017, .1, WDD, axis="z", mode="sub")]
    batten = [box("batten", [0, .30, .098], [.30, .052, .022], "#b08354", round=.15), box("spine", [0, .30, .094], [.075, .20, .018], WD, round=.2)]
    nails = []
    for i in range(15):                                 # tacks round the front board
        a = math.radians(150+240*i/14); nails.append(ball(f"t{i}", R4([.170*math.cos(a), .34+.170*math.sin(a), .092]), [.022, .022, .014], IRON_L))
    for i in range(1, 5):
        u = i/5; nails.append(grp(f"side{i}", [ball("n", [.166-u*.122, .385+u*.255, .092], [.022, .022, .014], IRON_L)], mirror="x"))
    iron = [box("collar", [0, .685, 0], [.13, .085, .19], IRON_D, round=.25), lathe("nozzle", [0, .81, 0], [[.040, -.095], [.040, -.055], [.026, -.035], [.017, .085], [.022, .095], [.022, .115]], IRON),
            cyl("bore", [0, .925, 0], .010, .05, IRON_D, mode="sub")]
    t = tags("bellows", "held", {"Wood": mat("oak"), "Leather": mat("leather"), "Metal": mat("wrought_iron")}, aka=["forge bellows", "blower", "fire bellows", "smithy"], setting=["workshop"],
             sockets={"air": {"for": "smoke", "at": [0, .93, 0], "dir": [0, 1, 0], "size": .02}})
    t.pop("sockets")
    return ("Mass: two pear-shaped boards with pleated leather between them, standing nozzle up. Cut: pleats, handle eyes, the bore. Added: an iron collar and nozzle, two handles, a cross batten, rows of tacks.",
            t, [L("Wood", boards+handles+batten, .55), L("Leather", skin, .75), M("Metal", iron+nails, .45)])


@design("norse/props/tools/hammer")
def hammer():
    I, IL = "#5b6066", "#a5abb1"
    hy = .362
    grip = [lathe("grip", [0, .19, 0], [[0, -.19], [.027, -.182], [.029, -.14], [.022, -.06], [.020, .04], [.022, .13], [.022, .215]], "#9a6438"),
            cyl("line", [0, .075, 0], .04, .007, "#5e3a20", mode="seam", blend=.005),
            box("tenon", [0, .408, 0], [.036, .026, .028], "#b98d5a", round=.3)]
    head = [box("eye", [0, hy, 0], [.066, .082, .068], I, round=.22),
            poly("peen", [(-.135, hy-.010), (-.030, hy-.033), (-.030, hy+.033), (-.135, hy+.010)], .048, I),
            box("edge", [-.134, hy, 0], [.016, .024, .048], IL, round=.45),
            box("neck", [.043, hy, 0], [.04, .062, .052], I, round=.1),
            box("face", [.088, hy, 0], [.058, .076, .064], I, round=.16),
            box("face_skin", [.120, hy, 0], [.010, .068, .056], IL, round=.3),
            grp("cheek", [cyl("c", [0, hy, .038], .027, .012, I, axis="z", round=.3)], mirror="z")]
    t = tags("hammer", "held", {"Wood": mat("lumber"), "Metal": mat("wrought_iron")}, aka=["smith's hammer", "blacksmith hammer", "cross peen", "mallet", "forge hammer"], setting=["workshop"])
    return ("Mass: a swelled wooden handle and a heavy iron head, square face one side, cross peen the other. Cut: a line round the grip. Added: the wedged tenon on top, cheek bosses, bright struck faces.",
            t, [L("Wood", grip, .55), M("Metal", head, .4)])


@design("norse/props/tools/tongs")
def tongs():
    def lever(n, s, z, c):
        P = lambda pts: [(s*x, y, z*f, r) for x, y, r, f in pts]
        return grp(n, [spline("rein", P([(-.118, .040, .012, 1), (-.108, .016, .012, 1), (-.086, .020, .012, 1), (-.070, .075, .0125, 1), (-.040, .22, .0135, 1), (-.012, .325, .016, 1), (0, .362, .019, 1)]), c),
                       spline("jaw", P([(0, .362, .019, 1), (.030, .388, .016, 1), (.068, .428, .015, 1), (.072, .468, .0145, .8), (.048, .498, .0135, .4), (.018, .512, .013, .2), (.010, .545, .0125, .2), (.013, .575, .012, .2)]), c)])
    k = [lever("a", 1, .011, "#62676d"), lever("b", -1, -.011, "#4c5055"),
         cyl("boss_f", [0, .362, .012], .030, .020, "#62676d", axis="z", round=.2), cyl("boss_b", [0, .362, -.012], .030, .020, "#4c5055", axis="z", round=.2),
         cyl("rivet", [0, .362, 0], .016, .062, IRON_L, axis="z", round=.4)]
    t = tags("tongs", "held", {"Metal": mat("wrought_iron")}, aka=["smith's tongs", "blacksmith tongs", "pliers", "forge tongs", "pincers"], setting=["workshop"])
    return ("Mass: two forged levers crossing at a rivet, long reins curled at the ends and bowed jaws whose flat tips meet at the top. Added: rivet and bosses.", t, [M("Metal", k, .45)])


@design("norse/props/tools/wedge_iron")
def wedge():
    I, IL, ID = "#62666c", "#a8adb3", "#45484d"
    H = .44
    body = [box("body", [0, H/2, 0], [.125, H, .095], I, round=.04),
            grp("waist", [cyl("c", [.135, .10, 0], .100, .3, ID, axis="z", blend=.01)], mode="sub", mirror="x"),
            grp("shoulder", [box("c", [.092, .44, 0], [.05, .56, .3], I, rotate=[0, 0, 3.6])], mode="sub", mirror="x"),
            grp("taper", [box("c", [0, .34, .092], [.3, .52, .09], IL, rotate=[-9.6, 0, 0])], mode="sub", mirror="z")]
    head = [box("collar", [0, .024, 0], [.135, .048, .12], I, round=.2), box("lip", [0, .052, 0], [.10, .02, .095], ID, round=.4),
            cyl("dent", [.028, .12, .052], .012, .014, ID, axis="z", mode="sub")]
    t = tags("wedge", "surface", {"Metal": mat("wrought_iron")}, aka=["splitting wedge", "iron wedge", "log splitter", "chock"], setting=["workshop"], scale=2)
    return ("Mass: a thick iron bar standing on its struck head, edge up. Cut: a waist under the edge section, the two long ground faces that bring the top to a bright edge. Added: the burred head collar.",
            t, [M("Metal", body+head, .45)])


@design("norse/props/hardware/nails")
def nails():
    def nail(n, at, yaw, tilt, ln, c, hc):
        k = [box("shank", [0, ln/2, 0], [.030, ln, .030], c, cone=.86, round=.05),
             lathe("head", [0, 0, 0], [[0, -.016], [.030, -.013], [.043, -.004], [.043, .004], [.020, .010], [0, .010]], hc)]
        return grp(n, k, at=R4(at), rotate=[0, yaw, -90+tilt])
    A, B, C = "#62666c", "#54585e", "#6f747a"
    heap = [nail("n1", (-.15, .036, .050), 8, -1, .29, A, C), nail("n2", (-.13, .036, -.060), -14, -1, .28, B, A),
            nail("n3", (.14, .036, .020), 171, -1, .27, C, B), nail("n4", (-.070, .062, .125), 58, -4, .28, B, C),
            nail("n5", (.085, .066, .115), 116, -5, .27, A, A), nail("n6", (-.135, .058, -.010), -6, 0, .25, C, B),
            nail("n7", (.060, .070, -.125), 248, -6, .24, A, C)]
    t = tags("nail", "surface", {"Metal": mat("wrought_iron")}, aka=["nails", "iron nails", "rivets", "spikes", "handful of nails"], setting=["workshop"], scale=3)
    return ("Mass: seven square tapered nails with domed round heads, lying across each other in one heap.", t, [M("Metal", heap, .45)])


if __name__ == "__main__":
    for key in sys.argv[1:] or TYPES:
        path, fn, c = TYPES[key]; about, t, layers = fn()
        d = ROOT / path / "candidates"; d.mkdir(exist_ok=True)
        (d / f"c{c:02d}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
        print(path, f"c{c:02d}")
