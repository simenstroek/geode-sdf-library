"""NO05: Norse architecture, tools and hardware; First Nations sleds and frame; six redos (First Nations, Native American).
Usage: python tools/designs/no05.py [type ...]   (writes candidates/c01.json; redos: c02.json)"""
import json, math, pathlib, random, sys
import numpy as np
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

WOOD, WOOD_L, WOOD_D, WOOD_G = "#a06c40", "#c89a62", "#5e3c24", "#7a5030"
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
    t = tags("wall", "ground", {"Wood": mat("oak", finish=["carved"])}, aka=["wall panel", "carved wall", "interlace", "knotwork panel", "hall wall"], setting=["home", "town"],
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
    t = tags("post", "ground", {"Wood": mat("oak", finish=["carved"])}, aka=["carved post", "pillar", "wooden column", "corner post", "doorpost"], setting=["home", "town"],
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
    for f, nm, at, ang in ((1, "l", (-HALF, y0-.02, .25), a), (-1, "r", (HALF, y0-.02, .256), 180-a)):
        # local x runs from the eave up to the apex; f turns local y outward on both rakes
        k = [box("board", [l/2, 0, 0], [l+.04, .30, .11], WOOD, round=.05),
             grp("scallop", [cyl("c", [0, 0, 0], .085, .4, WOOD_D, axis="z")], at=[l/2, -.185*f, 0], repeat=lin(8, 1, 1, .255, 0, 0), mode="sub"),
             box("field", [l/2-.02, .02*f, .055], [l-.22, .17, .04], WOOD_G, mode="sub")]
        st = [[(.13+i*(l-.30)/60, f*(.02+g*.052*math.sin(math.pi*i/60*6)), .024) for i in range(61)] for g in (1, -1)]
        k += weave(f"{nm}w", st, lambda u, v, h: (u, v, .045+h), WOOD_L, amp=.55, step=.028, lift=-.1)
        boards.append(grp(f"rake_{nm}", k, at=list(at), rotate=[0, 0, round(ang, 2)]))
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
    t = tags("gable", "roof", {"Wood": mat("oak", finish=["carved"]), "Tile": mat("lumber")}, aka=["gable end", "bargeboards", "roof end", "longhouse roof", "carved roof"], setting=["home", "town"])
    return ("Mass: two wide bargeboards meeting over a plank gable on a tie beam, a short run of shingled roof behind, a tall notched finial board at the apex. Cut: scalloped lower edges, sunk fields, plank joints, shingle gaps. Carved: a two-strand interlace along each bargeboard.",
            t, [L("Wood", [infill, *tie, *boards, *ridge, *fin], .7), L("Tile", [shingles], .8)])


def cut_dir(n, centre, d, v, c, **k):
    """A half space cut: removes what lies further than d from centre along v."""
    m = math.sqrt(sum(q*q for q in v)); v = [q/m for q in v]; s = 1.0
    return box(n, R4([centre[i]+v[i]*(d+s/2) for i in range(3)]), [s, s*1.6, s*1.6], c, mode="sub", round=.0,
               rotate=[0, round(math.degrees(math.asin(-v[2])), 2), round(math.degrees(math.atan2(v[1], v[0])), 2)], **k)


@design("norse/props/fishing/sinker")
def sinker():
    ST, ST2 = "#a3a69c", "#8e9188"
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
    def big(q, k=1.3, y0=1.45):
        q = dict(q)
        if "points" in q: q["points"] = [[p[0]*k, y0+(p[1]-y0)*k, p[2], p[3]*1.1] for p in q["points"]]
        return q
    iron = iron[:2]+[big(iron[2]), poly("mid_head", [(-.052, 1.957), (0, 1.905), (.052, 1.957), (0, 2.14)], .026, IL),
            grp("tines", [big(side[0]), poly("barb_a", sorted_ccw([(.162, 1.944), (.170, 2.002), (.108, 1.926), (.114, 1.902)]), .022, IL), poly("barb_b", sorted_ccw([(.175, 1.788), (.177, 1.86), (.090, 1.723)]), .022, IL)], mirror="x")]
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
    k = [lever("a", 1, .011, "#8a9097"), lever("b", -1, -.011, "#6e747b"),
         cyl("boss_f", [0, .362, .012], .030, .020, "#8a9097", axis="z", round=.2), cyl("boss_b", [0, .362, -.012], .030, .020, "#6e747b", axis="z", round=.2),
         cyl("rivet", [0, .362, 0], .016, .062, IRON_L, axis="z", round=.4)]
    t = tags("tongs", "held", {"Metal": mat("wrought_iron")}, aka=["smith's tongs", "blacksmith tongs", "pliers", "forge tongs", "pincers"], setting=["workshop"])
    return ("Mass: two forged levers crossing at a rivet, long reins curled at the ends and bowed jaws whose flat tips meet at the top. Added: rivet and bosses.", t, [M("Metal", k, .45)])


@design("norse/props/tools/wedge_iron")
def wedge():
    I, IL, ID = "#62666c", "#a8adb3", "#45484d"
    H = .44
    body = [box("body", [0, H/2, 0], [.13, H, .10], I, round=.03),
            grp("waist", [cyl("c", [.135, .115, 0], .093, .3, ID, axis="z")], mode="sub", mirror="x"),
            grp("taper", [box("c", [.0945, .32, 0], [.09, .46, .3], IL, rotate=[0, 0, 13.6])], mode="sub", mirror="x")]
    head = [box("collar", [0, .024, 0], [.155, .048, .122], I, round=.2), box("lip", [0, .052, 0], [.122, .02, .104], ID, round=.4)]
    t = tags("wedge", "surface", {"Metal": mat("wrought_iron")}, aka=["splitting wedge", "iron wedge", "log splitter", "chock"], setting=["workshop"], scale=2)
    return ("Mass: a thick iron bar standing on its struck head, edge up. Cut: a waist under the edge section, the two long ground faces that bring the top to a bright edge. Added: the burred head collar.",
            t, [M("Metal", body+head, .45)])


@design("norse/props/hardware/nails")
def nails():
    def nail(n, at, yaw, tilt, ln, c, hc):
        k = [box("shank", [0, ln/2, 0], [.032, ln, .032], c, cone=.84, round=.05),
             lathe("head", [0, 0, 0], [[0, -.015], [.024, -.012], [.035, -.004], [.035, .004], [.017, .010], [0, .012]], hc)]
        return grp(n, [grp("lie", k, rotate=[0, 0, -90+tilt])], at=R4(at), rotate=[0, yaw, 0])
    A, B, C = "#80868d", "#6c7178", "#969ca2"
    heap = []
    fan = ((-.050, -128, .29), (-.022, -109, .31), (.004, -90, .30), (.028, -71, .31), (.050, -50, .27))
    for i, (tx, yaw, ln) in enumerate(fan):             # points together at the front, heads fanned out behind
        dx, dz = math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))
        heap.append(nail(f"n{i}", (tx-dx*ln, .036, .13-dz*ln), yaw, math.degrees(math.asin(-.012/ln)), ln, (A, B, C)[i % 3], (C, A, B)[i % 3]))
    heap += [nail("across", (-.19, .050, .035), -4, -1, .30, C, A), nail("across2", (.17, .066, .075), 163, -4, .25, A, C)]
    t = tags("nail", "surface", {"Metal": mat("wrought_iron")}, aka=["nails", "iron nails", "rivets", "spikes", "handful of nails"], setting=["workshop"], scale=3)
    return ("Mass: seven square tapered nails with domed round heads: five fanned with their points together, two lying across them.", t, [M("Metal", heap, .45)])


# ================================================================ PART 2
from he01 import Field, view, drape, spl


@design("norse/props/tools/chisels")
def chisels():
    I, IL, ID, LEA = "#8d939a", "#cfd4d9", "#62676d", "#8a4f2c"
    def chisel(n, x, z0, ln, r, bw, point=False, yaw=0):
        k = []
        if point:
            k += [S("polygon", "shank", [0, ln*.56, 0], [2*r, ln*.72, 2*r], I, points=8), S("polygon", "point", [0, ln*.10, 0], [2*r, ln*.20, 2*r], IL, points=8, rotate=[180, 0, 0], cone=.8),
                  S("polygon", "butt", [0, ln*.945, 0], [1.7*r, ln*.07, 1.7*r], ID, points=8)]
        else:
            k += [S("polygon", "shank", [0, ln*.60, 0], [2*r, ln*.66, 2*r], I, points=8),
                  poly("flare", [(-bw, .045), (bw, .045), (bw*.92, ln*.17), (r*.9, ln*.31), (-r*.9, ln*.31), (-bw*.92, ln*.17)], r*1.25, I),
                  poly("edge", [(-bw*1.04, 0), (bw*1.04, 0), (bw, .048), (-bw, .048)], r*.45, IL),
                  lathe("head", [0, ln*.955, 0], [[0, -.018], [r*1.05, -.015], [r*1.45, -.003], [r*1.45, .006], [r*.9, .012], [0, .014]], ID)]
        return grp(n, [grp("lie", k, rotate=[90, 0, 0])], at=[x, .012+r*1.7, z0], rotate=[0, yaw, 0])
    tools = [chisel("wide", -.125, -.23, .46, .022, .050, yaw=-3), chisel("mid", .005, -.205, .43, .019, .040), chisel("punch", .118, -.18, .38, .017, 0, point=True, yaw=4)]
    # the points and butts rest on the leather: each tool is as high as its thickest part
    strip = [box("strip", [0, .010, .0], [.40, .020, .26], LEA, round=.3),
             grp("stitch", [box("s", [0, .021, .108], [.022, .008, .010], "#d0a672", repeat=lin(9, 1, 1, .042, 0, 0))], mirror="z")]
    loops = [box(f"loop{j}", [x, .028, .02], [w, .034, .040], "#6e3c24", round=.35) for j, (x, w) in enumerate(((-.108, .075), (.006, .066), (.103, .060)))]
    t = tags("chisel", "surface", {"Metal": mat("wrought_iron"), "Leather": mat("leather")}, aka=["chisels", "carving tools", "punch", "woodworking tools", "tool set"], setting=["workshop"], scale=2)
    return ("Mass: two broad-edged iron chisels and a pointed punch lying side by side on a stitched leather strip, held by its loops. Cut: eight-sided shanks, ground edges. Added: burred struck heads.",
            t, [M("Metal", [grp("set", tools, rotate=[0, 180, 0])], .45), L("Leather", [grp("set_l", strip+loops, rotate=[0, 180, 0])], .75)])


@design("first_nations/props/vehicles/toboggan")
def toboggan():
    W1, W2, W3, RP = "#d0a468", "#b5854a", "#8a5e38", "#6d4a2c"
    w, t_ = .56, .032
    hull = [box("bed", [-.275, .016, 0], [1.56, t_, w], W1),
            arc("curl", .505, .236, .220, t_, w, -90, 152, W1),
            grp("slats", [box("j", [0, .35, 0], [2.6, .9, .011], W3)], repeat=lin(1, 1, 5, 0, 0, .0935), mode="seam", blend=.012)]
    bars = [grp(f"bar{i}", [cyl("rod", [0, 0, 0], .022, w+.06, W2, axis="z"), grp("lash", [torus("t", [0, -.004, 0], .026, .0125, RP)], at=[0, 0, 0], repeat=lin(1, 1, 3, 0, 0, .235))], at=[x, t_+.018, 0]) for i, x in enumerate((-.98, -.55, -.10, .36))]
    bars.append(cyl("tipbar", [.315, .345, 0], .024, w+.06, W2, axis="z"))
    rope = grp("rope", [path_("side", [(-1.00, .085, .268), (-.55, .070, .268), (-.10, .085, .268), (.36, .072, .268), (.345, .21, .268), (.315, .345, .268)], .0155, RP)], mirror="z")
    t = tags("toboggan", "ground", {"Wood": mat("lumber"), "Rope": mat("leather")}, aka=["sled", "sledge", "snow sled", "sleigh"], setting=["camp"])
    return ("Mass: a long bed of thin boards whose front bends up and back into a high curl. Cut: the joints between five slats. Added: round cross bars lashed with rawhide, side lines running to the tip of the curl.",
            t, [L("Wood", hull+bars[:4]+bars[4:], .55), L("Rope", [rope], .9)])


@design("first_nations/props/vehicles/sled_wood")
def sled_wood():
    W1, W2, W3, RP = "#cda06a", "#ae7c4a", "#865a36", "#d8bc8a"
    z = .27
    side = grp("side", [box("runner", [-.14, .032, z], [1.30, .064, .055], W2, round=.15),
                        arc("prow", .50, .155, .123, .064, .055, -92, 95, W2, z=z),
                        arc("horn", .49, .318, .040, .050, .055, 90, 240, W2, z=z),
                        grp("posts", [box("post", [0, .16, 0], [.062, .21, .048], W3, round=.1), box("foot", [0, .075, 0], [.095, .04, .056], W3, round=.2)], at=[-.20, 0, z], repeat=lin(3, 1, 1, .46, 0, 0)),
                        box("rail", [-.20, .268, z], [1.18, .050, .055], W2, round=.25),
                        bar("brace", (.27, .265), (.585, .25), .042, .045, W2, z=z)], mirror="z")
    beams = [box(f"beam{i}", [x, .235, 0], [.075, .045, .55], W3, round=.15) for i, x in enumerate((-.66, -.20, .26))]
    deck = [grp("slats", [box("s", [0, 0, 0], [1.20, .028, .078], W1, round=.15)], at=[-.20, .302, 0], repeat=lin(1, 1, 5, 0, 0, .118)),
            cyl("handle", [.585, .262, 0], .022, .56, W3, axis="z")]
    ties = [grp(f"tie{i}", [box("band", [0, .302, 0], [.030, .040, .57], RP, round=.3)], at=[x, 0, 0]) for i, x in enumerate((-.66, .26))]
    t = tags("sled", "ground", {"Wood": mat("lumber"), "Rope": mat("leather")}, aka=["sledge", "runner sled", "sleigh", "snow sled", "dog sled"], setting=["camp"])
    return ("Mass: two runners curling up at the front, three posts on each carrying a rail, a deck of five slats. Symmetry: one side mirrored. Added: cross beams, a handle bar between the curls, rawhide bindings.",
            t, [L("Wood", [side, *beams, *deck], .6), L("Rope", ties, .9)])


@design("first_nations/props/workshop/frame_hide")
def frame_hide():
    W1, W2, HIDE, HD, TH = "#bd8c5a", "#a2734a", "#e2c08c", "#a87f4c", "#8c603a"
    X, y0, y1 = .66, .17, 1.70
    poles = [grp("uprights", [cyl("u", [X, .90, 0], .040, 1.80, W1, round=.2)], mirror="x"),
             cyl("top", [0, y1, .055], .038, 1.56, W2, axis="x", round=.2), cyl("bot", [0, y0, .055], .038, 1.56, W2, axis="x", round=.2)]
    lash = []
    for i, (x, y) in enumerate(((X, y0), (-X, y0), (X, y1), (-X, y1))):
        lash += [bar(f"l{i}a", (x-.06, y-.06), (x+.06, y+.06), .024, .13, TH, z=.027), bar(f"l{i}b", (x-.06, y+.06), (x+.06, y-.06), .024, .13, TH, z=.028)]
    # outline: a box with the edge scooped out between the tie points
    xs = [-.45, -.15, .15, .45]; ys = [.38, .66, .935, 1.21, 1.49]
    hw, hb, ht = .46, .36, 1.51
    scoop = [cyl(f"t{i}", [(xs[i]+xs[i+1])/2, ht+.175, 0], .215, .3, HD, axis="z") for i in range(3)]
    scoop += [cyl(f"b{i}", [(xs[i]+xs[i+1])/2, hb-.175, 0], .215, .3, HD, axis="z") for i in range(3)]
    scoop += [cyl(f"s{i}", [hw+.15, (ys[i]+ys[i+1])/2, 0], .195, .3, HD, axis="z", mirror="x") for i in range(4)]
    hide = [box("skin", [0, (hb+ht)/2, .02], [2*hw+.04, ht-hb+.04, .030], HIDE, round=.05), grp("edge", scoop, mode="sub", blend=.02)]
    thongs = []
    for i, x in enumerate(xs):
        xx = x*1.0
        thongs += [tube(f"tt{i}", (xx*.98, ht-.02, .025), (xx*1.14, y1, .055), .017, TH), tube(f"tb{i}", (xx*.98, hb+.02, .025), (xx*1.14, y0, .055), .017, TH)]
    for i, y in enumerate(ys[1:-1]):
        thongs.append(grp(f"ts{i}", [tube("t", (hw-.02, y, .02), (X, y+(.05 if y > .9 else -.05), 0), .017, TH)], mirror="x"))
    thongs.append(grp("corners", [tube("tc", (hw-.01, ht-.01, .02), (X, y1-.04, .03), .017, TH), tube("bc", (hw-.01, hb+.01, .02), (X, y0+.04, .03), .017, TH)], mirror="x"))
    t = tags("stretching_frame", "ground", {"Wood": mat("lumber"), "Leather": mat("leather"), "Rope": mat("leather")}, aka=["hide frame", "tanning rack", "drying hide", "animal skin", "pelt rack"], setting=["camp"])
    return ("Mass: a square frame of four peeled poles with a hide laced inside it. Cut: the hide edge scooped between its tie points. Added: crossed lashings at the corners, rawhide thongs from the hide to the poles.",
            t, [L("Wood", poles, .7), L("Leather", hide, .7), L("Rope", lash+thongs, .85)])


@design("first_nations/props/household/blanket_button", 2)
def blanket_button():
    NAVY, NAVY2, RD, WH, IN = "#38426e", "#303961", "#b2382f", "#efe8d2", "#20264a"
    H, gap = .100, .012
    def pack(n, at, W, D, yaw, col, buttons):
        r = H/2; zc = D/2-r; zb = -D/2
        def body(g, c):
            L_ = zc-zb
            return [box("sheet", [0, r, (zc+zb)/2], [W+2*g, H+2*g, L_], c, round=.3),
                    cyl("bend", [0, r, zc], r+g, W+2*g, c, axis="x", round=.3),
                    box("soft", [0, r, (zc+zb)/2-.02], [W+2*g-.02, H+2*g, L_-.02], c, round=.65, blend=.02)]
        def fold_cut(c): return [box("slot", [0, r, zc+.07], [W+.2, gap, .16], c, mode="sub", round=.5), cyl("eye", [0, r, zc-.012], gap*.9, W+.2, c, axis="x", mode="sub")]
        plan = box("plan", [0, r, 0], [W+.014, .4, D+.10], col, round=.3, mode="intersect")
        k = [grp("cloth", body(0, col)+[plan]+fold_cut(IN)+[box("layer_side", [0, r, 0], [W+.2, .007, D+.2], IN, mode="seam", blend=.008)])]
        bx, bw = .150, .100                               # the border: a band round the fold, and one down the right side
        k.append(grp("side_band", body(.005, RD)+[box("clip", [bx, r, 0], [bw, .4, 1], RD, mode="intersect")]+fold_cut("#6e1f1c")))
        k.append(grp("front_band", body(.0065, RD)+[box("clip", [0, r, zc+.010], [W-.012, .4, .13], RD, mode="intersect")]+fold_cut("#6e1f1c")))
        if buttons:
            def dot(x, y, z, pitch): return cyl("b", R4([x, y, z]), .0125, .010, WH, round=.35, rotate=[round(pitch, 1), 0, 0])
            top = H+.0095
            pts = []
            for x in (bx-bw/2+.014, bx+bw/2-.014):
                pts += [dot(x, top, z, 0) for z in [zb+.045+i*.043 for i in range(int((zc-zb-.04)/.043))]]
                pts += [dot(x, r+(r+.009)*math.cos(math.radians(a)), zc+(r+.009)*math.sin(math.radians(a)), a) for a in (8, 56, 130, 165)]
            for a in (-22, 62):
                za = zc-.040 if a < 0 else None
                xs_ = [-W/2+.040+i*.043 for i in range(int((W-.07)/.043)+1)]
                if a < 0: pts += [dot(x, top+.0015, za, 0) for x in xs_ if abs(x-bx) > bw/2]
                else: pts += [dot(x, r+(r+.011)*math.cos(math.radians(a)), zc+(r+.011)*math.sin(math.radians(a)), a) for x in xs_ if abs(x-bx) > bw/2]
            return grp(n, k, at=at, rotate=[0, yaw, 0]), grp(n+"_b", pts, at=at, rotate=[0, yaw, 0])
        return grp(n, k, at=at, rotate=[0, yaw, 0]), None
    low, _ = pack("lower", [0, 0, 0], .60, .44, 0, NAVY2, False)
    up, btn = pack("upper", [-.008, H-.008, -.012], .575, .415, 2.5, NAVY, True)
    t = tags("blanket", "surface", {"Cloth": mat("wool"), "Shell": mat("shell")}, aka=["button blanket", "folded blanket", "ceremonial robe", "button robe", "folded cloth"], setting=["home"])
    return ("Mass: two soft folded thicknesses of navy wool, rounded at the folds and corners. Cut: the parting at each fold, a layer line. Added: a red border wrapping round the front fold and down one side, rows of shell buttons following it over the edge.",
            t, [L("Cloth", [low, up], .9), L("Shell", [btn], .3)])


@design("first_nations/props/ceremonial/copper_shield", 2)
def copper_shield():
    CU, RIM, LN, PAN = "#b0683e", "#d08a58", "#6e3822", "#99562f"
    def circle(p, q, r_):
        (ax, ay), (bx, by), (cx, cy) = p, q, r_
        d = 2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
        ux = ((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
        uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
        return ux, uy, math.hypot(ax-ux, ay-uy)
    sx, sy, sr = circle((.315, .775), (.205, .41), (.258, .045))
    def outline(n, g, z, t_, c):
        """The plate's outline shrunk by g."""
        return grp(n, [box("blank", [0, .43, z], [.72-2*g, .9, t_], c),
                       cyl("top", [0, .31, z], .545-g, t_+.02, c, axis="z", mode="intersect"),
                       cyl("bottom", [0, .66, z], .66-g, t_+.02, c, axis="z", mode="intersect"),
                       cyl("side", [sx, sy, z], sr+g, t_+.1, c, axis="z", mode="sub", mirror="x")])
    plate = outline("plate", 0, 0, .034, CU)
    rim = grp("rim", [outline("out", 0, .012, .030, RIM), {**outline("in", .024, .012, .1, RIM), "mode": "sub"}])
    ridge = grp("ridge", [box("bar", [0, .425, .022], [.60, .046, .030], RIM, round=.35), box("stem", [0, .22, .022], [.046, .41, .030], RIM, round=.35),
                          {**outline("within", .004, .02, .1, RIM), "mode": "intersect"}])
    def ring_(n, x, y, a, b, w, c=LN):
        return grp(n, [S("cylinder", "o", [x, y, .018], [2*a, .012, 2*b], c, axis="z"), S("cylinder", "i", [x, y, .018], [2*(a-w), .1, 2*(b-w)], c, axis="z", mode="sub")])
    def line(n, a, b, w=.015): return bar(n, a, b, w, .012, LN, z=.018)
    face = [grp("half", [ring_("eye", .085, .625, .066, .044, .014), disc("pupil", .085, .625, .019, .026, .020, .012, LN),
                         path_("brow", [(.012, .690, .017), (.085, .710, .017), (.165, .680, .017), (.185, .630, .017)], .0095, LN),
                         path_("cheek", [(.180, .570, .017), (.150, .505, .017), (.080, .485, .017), (.015, .500, .017)], .0095, LN),
                         line("u1", (.030, .735), (.075, .780)), line("u2", (.075, .780), (.200, .745)),
                         ring_("low", .118, .235, .058, .105, .015), disc("low_in", .118, .265, .019, .022, .034, .012, LN),
                         line("v1", (.050, .075), (.120, .110)), line("v2", (.120, .110), (.190, .082))], mirror="x"),
            ring_("mouth", 0, .535, .070, .024, .012), line("nose", (0, .655), (0, .590), .018)]
    t = tags("shield", "ground", {"Copper": mat("copper", hollow=True)}, aka=["copper", "ceremonial copper", "copper shield", "potlatch copper", "treasure plate"], setting=["home"])
    return ("Mass: a flat copper plate with a curved flaring top edge, concave sides and a round foot. Added: a raised rim, the clean T ridge, a crest face above and two ovoid forms below in low relief.",
            t, [M("Copper", [plate, rim, ridge, *face], .35)])


@design("first_nations/props/containers/vase_copper", 2)
def vase_copper():
    CU, CUL, CUD = "#b86e42", "#d8966a", "#7c4428"
    prof = smooth([(.075, 0), (.118, .022), (.156, .080), (.162, .130), (.138, .190), (.090, .245), (.078, .285), (.090, .335), (.128, .395)], 2)
    prof = prof[:2]+[p for i, p in enumerate(prof[2:-1]) if i % 1 == 0]+prof[-1:]
    def at_y(y):
        for (r0, y0_), (r1, y1_) in zip(prof, prof[1:]):
            if y0_ <= y <= y1_: return r0+(r1-r0)*(y-y0_)/(y1_-y0_), (r1-r0)/(y1_-y0_)
        return prof[-1][0], 0
    body = [lathe("body", [0, 0, 0], prof[:22] if len(prof) <= 22 else prof[::max(1, len(prof)//20)]+[prof[-1]], CU)]
    dents, y, i = [], .034, 0
    rs, dp = .045, .0033
    while y < .365:
        r, k = at_y(y); m = math.hypot(1, k); nr, ny = 1/m, -k/m
        rr, yy = r+nr*(rs-dp), y+ny*(rs-dp)
        n = max(8, round(2*math.pi*r/.036))
        dents.append(grp(f"row{i}", [ball("d", [0, 0, 0], 2*rs, CU, repeat=rad(n, round(rr, 4)))], at=[0, round(yy, 4), 0], rotate=[0, (180/n)*(i % 2), 0], mode="sub"))
        y += .0305/m; i += 1
    hollow = lathe("hollow", [0, 0, 0], [[0, .022], [.095, .034], [.140, .082], [.146, .130], [.122, .186], [.074, .244], [.062, .286], [.076, .338], [.115, .396], [.130, .43]], CUD, mode="sub")
    rim = [torus("rim", [0, .395, 0], .124, .0095, CUL, axis="y"), torus("foot", [0, .007, 0], .074, .0075, CUL, axis="y")]
    t = tags("vase", "surface", {"Copper": mat("copper", hollow=True)}, aka=["copper vessel", "copper pot", "hammered vase", "jug", "urn"], setting=["home"])
    return ("Mass: a turned copper vessel, round belly, waisted neck and flaring mouth, from a smooth lathe profile. Cut: even shallow hammer facets in offset rows all round, the hollow. Added: a neat rolled rim and foot wire.",
            t, [M("Copper", body+dents+[hollow]+rim, .35)])


@design("first_nations/props/tools/maul_stone", 2)
def maul_stone():
    ST, STD = "#9da198", "#5c5f58"
    body = grp("body", [lathe("turned", [0, 0, 0], [[0, 0], [.070, .003], [.098, .018], [.106, .045], [.100, .100], [.090, .170], [.078, .215], [.052, .250], [.044, .275], [.047, .300], [.066, .330], [.074, .360], [.068, .392], [.045, .410], [0, .418]], ST),
                        box("squared", [0, .21, 0], [.174, .46, .158], ST, round=.28, mode="intersect", blend=.008)])
    def band(n, y, r=.0065):
        return grp(n, [box("o", [0, y, 0], [.4, 2*r, .4], STD), box("keep", [0, y, 0], [.165, .1, .150], STD, round=.45, mode="sub")], mode="sub")
    def incise(y):
        def rr(y_): return float(np.interp(y_, [.0, .045, .1, .17, .215], [.098, .106, .100, .090, .078]))
        return y, rr(y)
    lines = [torus("groove", [0, .275, 0], .052, .012, STD, axis="y", mode="sub"),
             torus("l1", [0, .222, 0], .0755, .0050, STD, axis="y", mode="sub"), torus("l2", [0, .202, 0], .0825, .0050, STD, axis="y", mode="sub"),
             grp("chev", [bar("a", (-.050, .060), (0, .120), .009, .05, STD, z=.100), bar("b", (0, .120), (.050, .060), .009, .05, STD, z=.100),
                          bar("c", (-.026, .050), (0, .082), .009, .05, STD, z=.100), bar("d", (0, .082), (.026, .050), .009, .05, STD, z=.100)], mode="sub")]
    t = tags("maul", "held", {"Stone": mat("granite")}, aka=["stone maul", "hand maul", "hammer stone", "stone hammer", "mallet"], setting=["camp", "workshop"], scale=2)
    return ("Mass: a tall ground stone, broad striking end down, squared a little, waisting to a neck under a round knob. Cut: the neck groove, two incised bands and nested chevrons.",
            t, [L("Stone", [body]+lines, .7)])


@design("native_american/props/household/game_sticks", 2)
def game_sticks():
    W1, W2, W3, DK, HIDE = "#a4663a", "#b5783f", "#925730", "#3f200d", "#dcc193"
    H, base = .036, .012
    top = base+H
    def stick(n, p0, yaw, prof, c, carve):
        l = .50
        outline = spl("o", [(t*l, base+H/2, 0, r*.9) for t, r in prof], c)
        kids = [outline, box("slab", [l/2, base+H/2, 0], [l+.2, H, .2], c, round=.3, mode="intersect")]
        g = lambda nm, pts, r=.0105: spl(nm, [(x*l, top+.004, z, r) for x, z in pts], DK, mode="sub")
        return grp(n, kids+carve(g, l), at=[p0[0], 0, p0[1]], rotate=[0, yaw, 0])
    def oval(g, nm, x, a, b): return g(nm, [(x+a/.5*math.cos(t), b*math.sin(t)) for t in [math.pi*i/8 for i in range(17)]], .0095)
    c0 = lambda g, l: [oval(g, "e0", .84, .030, .017), oval(g, "e1", .64, .022, .011), g("a", [(.14, .012), (.30, -.010), (.46, .012)]), g("b", [(.52, -.020), (.74, -.028)]), g("c", [(.52, .024), (.74, .030)])]
    c1 = lambda g, l: [g(f"x{i}", [(x, -.022), (x+.07, .022)]) for i, x in enumerate((.46, .60, .74))]+[g(f"y{i}", [(x, .022), (x+.07, -.022)]) for i, x in enumerate((.46, .60, .74))]+[g("l", [(.12, 0), (.38, 0)])]
    c2 = lambda g, l: [oval(g, "e0", .80, .022, .013)]+[g(f"v{i}", [(x-.05, -.026), (x, 0), (x-.05, .026)]) for i, x in enumerate((.66, .53, .40))]+[g("r", [(.11, -.03), (.11, .03)])]
    sticks = [stick("paddle", (-.240, -.098), 11, [(0, .026), (.12, .030), (.34, .022), (.60, .030), (.76, .046), (.90, .047), (1, .032)], W1, c0),
              stick("middle", (-.262, .004), 0, [(0, .028), (.12, .033), (.32, .022), (.55, .033), (.82, .039), (1, .030)], W2, c1),
              stick("knife", (-.240, .104), -11, [(0, .024), (.10, .030), (.30, .018), (.55, .025), (.72, .040), (.86, .034), (1, .010)], W3, c2)]
    def die(n, at, yaw, c):
        s = .068
        def ring_(nm, at_, r, axis): return grp(nm, [cyl("o", [0, 0, 0], r, .010, DK, axis=axis), cyl("i", [0, 0, 0], r-.008, .05, DK, axis=axis, mode="sub")], at=at_, mode="sub")
        pips = [ring_("r", [0, s, 0], .022, "y"), cyl("p0", [0, s, 0], .008, .020, DK, mode="sub"), ring_("f", [0, s/2, s/2], .020, "z"),
                cyl("p1", [s/2, s*.68, .013], .009, .020, DK, axis="x", mode="sub"), cyl("p2", [s/2, s*.32, -.013], .009, .020, DK, axis="x", mode="sub")]
        return grp(n, [box("cube", [0, s/2, 0], [s, s, s], c, round=.18)]+pips, at=at, rotate=[0, yaw, 0])
    dice = [die("die0", [-.150, base-.002, .222], 18, W2), die("die1", [-.030, base-.002, .232], -24, W1)]
    scoops = [cyl(f"n{i}", [x, base/2, z], r, .1, HIDE, mode="sub") for i, (x, z, r) in enumerate(((-.40, -.08, .075), (-.33, .24, .065), (.39, .09, .065), (.28, -.26, .07), (-.10, -.36, .09), (.12, .38, .085)))]
    hide = [S("cylinder", "skin", [0, base/2+.001, .015], [.665, base+.002, .61], HIDE, round=.15)]+scoops
    t = tags("game_sticks", "surface", {"Wood": mat("wood", finish=["polished"]), "Leather": mat("leather")}, aka=["stick dice", "throwing sticks", "dice game", "gambling sticks"], setting=["camp", "home"], scale=2)
    return ("Mass: three flat throwing sticks of different outlines fanned wide apart and two cube dice on a thin hide. Cut: eyes, lashed crosses and chevrons in the sticks, rings and pips on the dice, the ragged hide edge.",
            t, [L("Wood", sticks+dice, .45), L("Leather", hide, .85)])


@design("native_american/props/clothing/bag_bone_trim", 2)
def bag_bone_trim():
    LEA, FLAP, DK, BONE, BR, CORD = "#b97c45", "#955829", "#4f2b14", "#e8dcbc", "#c39a3c", "#7d4a28"
    def body(g, c):
        return [ball("belly", [0, .105, 0], [.25+g, .205+g, .098+g], c),
                box("base", [0, .093, 0], [.232+g, .172+g, .070+g], c, round=.75, blend=.035),
                box("upper", [0, .170, -.003], [.222+g, .135+g, .056+g], c, round=.6, blend=.035)]
    outline = [S("cylinder", "lobe", [0, .190, 0], [.262, .5, .150], FLAP, axis="z"), box("top", [0, .26, 0], [.262, .14, .5], FLAP)]
    flap = grp("flap", body(.030, FLAP)+[grp("cut", outline, mode="intersect"), box("front", [0, .2, .25], [.6, .6, .5], FLAP, mode="intersect")])
    Fb = Field(body(0, LEA)); Ff = Field(body(.030, FLAP))
    v = view((0, .11, 0))
    def surf(F, x, y): q, n = F.hit(*v(x, y-.11)); return q
    edge = []
    for i in range(13):
        a = math.radians(180+180*i/12); x, y = .128*math.cos(a), .190+.074*math.sin(a)
        q = surf(Ff, x*.93, min(y, .2)+.004 if abs(x) > .11 else y+.003); edge.append((round(x*.97, 4), round(y+.001, 4), round(float(q[2])+.001, 4)))
    lip = path_("lip", edge, .0105, DK)
    stitches = []
    for i in range(15):
        a = math.radians(188+164*i/14); x, y = .112*math.cos(a), .100+.092*math.sin(a)
        q = surf(Fb, x, y); stitches.append(box(f"st{i}", R4(q), [.020, .009, .010], "#d8b07a", rotate=[0, 0, round(math.degrees(a)+90, 1)], round=.4))
    drops = []
    for i in range(7):
        x = -.072+i*.024; a = math.asin(x/.131); ye = .190-.075*math.cos(a)
        qt = surf(Ff, x, ye+.012); qb = surf(Fb, x, ye-.055); ln = .072-.004*abs(i-3)
        z0 = float(qt[2])+.008; z1 = float(qb[2])+.012
        ln += .006; h = ln/2
        drops += [lathe(f"drop{i}", [round(x*1.04, 4), round(ye+.004-h, 4), round((z0+z1)/2+.002, 4)], [[0, -h], [.0052, -h*.72], [.0105, -h*.05], [.0108, h*.6], [.0075, h*.92], [0, h]], BONE,
                        rotate=[round(-math.degrees(math.atan2(z1-z0, ln)), 2), 0, round(math.degrees(x*.5), 2)]),
                  ball(f"bead{i}", [x, ye+.006, z0], [.019, .016, .019], DK)]
    qc = surf(Ff, 0, .150)
    button = [cyl("disc", [0, .150, float(qc[2])+.003], .022, .012, BR, axis="z", round=.3), torus("ring", [0, .150, float(qc[2])+.010], .012, .0035, BR)]
    strap = [path_("strap", [(-.112, .212, .0), (-.139, .178, .004), (-.146, .105, .018), (-.165, .032, .045), (-.070, .011, .092), (.020, .011, .100), (.105, .011, .082), (.168, .034, .040), (.149, .112, .016), (.140, .180, .004), (.112, .212, .0)], .0100, CORD),
             grp("tabs", [box("tab", [.113, .210, 0], [.030, .040, .052], DK, round=.35)], mirror="x"),
             ball("knot", [.020, .014, .100], [.034, .026, .030], CORD)]
    leather = [grp("bag", body(0, LEA)), flap, lip, *stitches]
    t = tags("bag", "ground", {"Leather": mat("leather", hollow=True), "Bone": mat("bone"), "Metal": mat("brass"), "Leather_cord": mat("leather")}, aka=["leather bag", "satchel", "pouch", "shoulder bag"], setting=["camp", "home"])
    return ("Mass: a pillowy leather bag. A thick flap stands proud over its top half with a rounded lower edge. Added: a row of tapered bone drops hanging below the edge, a brass button, edge stitches, a thin strap in soft curves down both sides.",
            t, [L("Leather", leather, .75), L("Bone", drops, .4), M("Metal", button, .35), L("Leather_cord", strap, .8)])


if __name__ == "__main__":
    for key in sys.argv[1:] or TYPES:
        path, fn, c = TYPES[key]; about, t, layers = fn()
        d = ROOT / path / "candidates"; d.mkdir(exist_ok=True)
        (d / f"c{c:02d}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1, default=float), encoding="utf-8")
        print(path, f"c{c:02d}")
