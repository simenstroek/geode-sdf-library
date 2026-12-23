"""Celtic monuments, bracket and sword.  python tools/designs/ce01.py <type id> cNN"""
import sys, json, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
ROOT = pathlib.Path(__file__).resolve().parents[2]
STONE, STONE_L, STONE_D, GROOVE = "#8f8d84", "#9d9b91", "#7c7b73", "#5b5c56"
cos = lambda a: math.cos(math.radians(a)); sin = lambda a: math.sin(math.radians(a))


def spl(n, pts, r, c, **k):
    rr = r if isinstance(r, list) else [r]*len(pts)
    return {"name": n, "points": [[round(p[0], 4), round(p[1], 4), round(p[2], 4), round(q, 4)] for p, q in zip(pts, rr)],
            "color": c, "blend": 0, "curvature": 1, **k}


def spiral(cx, cy, z, r0, r1, turns, end, hand=1, per=8):
    """Points of an Archimedean spiral from r0 (inside) to r1, finishing at angle `end` (degrees). hand 1: anticlockwise outward."""
    m = max(6, round(turns*per)); out = []
    for i in range(m+1):
        t = i/m; a = end-hand*360*turns*(1-t); r = r0+(r1-r0)*t
        out.append((cx+r*cos(a), cy+r*sin(a), z))
    return out


def layer(shapes, rough=.9): return L("Stone", shapes, rough)


def tags(is_, aka, **k):
    t = {"schema": 1, "is": is_, "aka": aka, "mount": "ground", "setting": ["graveyard", "ruins"], "layers": {"Stone": {"material": "stone"}}}
    t.update(k); return t


# ---------------------------------------------------------------- ringed cross
def cross_ringed():
    CY, D = 1.13, .22
    def arm(n, rot, length, w0, w1, z=D, c=STONE):
        """Arm from the centre along +y (turned by rot), half width w0 at the centre flaring to w1 at the end."""
        a = math.degrees(math.atan2(w1-w0, length-.1))
        return grp(n, [box("bar", [0, length/2, 0], [2*w1, length, z], c, round=.04),
                       box("flank", [w0+.5*cos(a), .1-.5*sin(a), 0], [1, 3, 1], c, rotate=[0, 0, -a], mode="sub", mirror="x")], at=[0, CY, 0], rotate=[0, 0, rot])
    arms = [("top", 0, .63, .125, .205), ("left", 90, .62, .125, .195), ("right", -90, .62, .125, .195)]
    cross = [arm("Arm_"+n, r, l, a, b) for n, r, l, a, b in arms]
    cross.append(arm("Shaft", 180, CY, .125, .235))
    cross.append(cyl("Hub", [0, CY, 0], .19, D, STONE, axis="z"))
    cross.append(grp("Armpits", [cyl("notch", [.19, 0, 0], .068, 1, STONE, axis="z")], at=[0, CY, 0], repeat=rad(4, 0, "z"), rotate=[0, 0, 45], mode="sub") if False else
                 grp("Armpits", [cyl("notch", [x, y, 0], .068, 1, STONE, axis="z") for x in (-.178, .178) for y in (-.178, .178)], at=[0, CY, 0], mode="sub"))
    # sunk panels in both faces, each leaving a raised rim
    def panel(n, rot, l0, l1, w0, w1):
        a = math.degrees(math.atan2(w1-w0, l1-l0))
        return grp(n, [box("field", [0, (l0+l1)/2, D/2], [2*w1, l1-l0, .07], STONE_D),
                       box("flank", [w0+.5*cos(a), l0-.5*sin(a), D/2], [1, 3, .2], STONE_D, rotate=[0, 0, -a], mode="sub", mirror="x")], at=[0, CY, 0], rotate=[0, 0, rot])
    pans = [panel("p_top", 0, .17, .59, .085, .155), panel("p_left", 90, .17, .58, .085, .145), panel("p_right", -90, .17, .58, .085, .145), panel("p_shaft", 180, .17, CY-.07, .085, .185)]
    cross.append(grp("Panels", pans, mode="sub", mirror="z"))
    cross.append(grp("Hub_groove", [cyl("o", [0, CY, D/2], .145, .06, GROOVE, axis="z"), cyl("i", [0, CY, D/2], .11, .3, GROOVE, axis="z", mode="sub")], mode="sub", mirror="z"))
    # interlace: two strands weaving in and out, over and under by turns
    def plait(n, rot, l0, l1, amp, waves):
        h = (l1-l0)/waves; z = D/2-.031; out = []
        for s, nm in ((1, "a"), (-1, "b")):
            pts = [(s*amp(i/(waves*4))*sin(180*i/4), CY+0+l0+h*i/4, z+s*.015*cos(180*i/4)) for i in range(waves*4+1)]
            c, si = cos(rot), sin(rot)
            pts = [(p[0]*c-(p[1]-CY)*si, CY+p[0]*si+(p[1]-CY)*c, p[2]) for p in pts]
            out.append(spl(nm, pts, .021, STONE_L))
        return grp(n, out)
    strands = [plait("k_top", 0, .17, .57, lambda t: .055+.035*t, 3), plait("k_left", 90, .17, .56, lambda t: .055+.03*t, 3),
               plait("k_right", -90, .17, .56, lambda t: .055+.03*t, 3), plait("k_shaft", 180, .17, CY-.09, lambda t: .055+.07*t, 5)]
    boss = [ball("boss", [0, CY, D/2-.01], [.15, .15, .10], STONE_L)]
    cross.append(grp("Carving", strands+boss, mirror="z"))
    ringg = grp("Ring", [cyl("o", [0, CY, 0], .49, .14, STONE), cyl("i", [0, CY, 0], .355, .5, STONE, mode="sub")])
    ringg = grp("Ring", [cyl("o", [0, CY, 0], .49, .14, STONE, axis="z", round=.08), cyl("i", [0, CY, 0], .365, .5, STONE, axis="z", mode="sub"),
                         grp("groove", [cyl("o", [0, CY, .07], .442, .05, GROOVE, axis="z"), cyl("i", [0, CY, .07], .412, .3, GROOVE, axis="z", mode="sub")], mode="sub", mirror="z")])
    wear = grp("Wear", [box("chip", [.235, 0, D/2], [.12, .12, .09], STONE, rotate=[20, 30, 35]), box("chip2", [-.62, CY+.18, D/2], [.07, .07, .09], STONE, rotate=[35, 20, 45]),
                        box("chip3", [.2, CY+.62, -D/2], [.1, .08, .1], STONE, rotate=[30, -30, 25])], mode="sub")
    stone = [ringg, grp("Cross", cross+[wear])]
    about = ("Mass: flared arms and shaft from one centre, a thinner ring joining them. Cut: concave flanks, round armpits, sunk panel with raised rim on every arm, "
             "hub and ring grooves. Added: two-strand interlace (over/under) and a boss. Both faces (mirror z).")
    return about, tags("cross", ["celtic cross", "high cross", "grave cross", "gravestone", "memorial"]), [layer(stone)]


# ---------------------------------------------------------------- boulders (round 2)
def planes(items, c=STONE):
    """Big tilted cuts: (point, outward normal). The flat cap of a fat cylinder is the plane, so any tilt is exact."""
    out = []
    for i, (p, n) in enumerate(items):
        l = math.sqrt(sum(v*v for v in n)); q = [round(a+3*v/l, 4) for a, v in zip(p, n)]
        out.append({"name": f"facet{i}", "brush": "cylinder", "from": list(p), "to": q, "radius": 2.2, "color": c, "round": 0})
    return grp("Facets", out, mode="sub", blend=.035)


def stone_ogham():
    zf = .29
    facets = [((-.44, .45, 0), (-1, -.08, .09)), ((-.41, 1.18, 0), (-1, .17, -.14)), ((-.27, 1.66, .02), (-.75, .66, .12)),
              ((-.02, 1.81, 0), (-.28, .96, -.06)), ((.22, 1.72, 0), (.50, .86, -.16)), ((.37, 1.36, 0), (1, .22, .13)), ((.43, .50, 0), (1, .01, -.11)),
              ((0, .9, -.27), (.10, .16, -1)), ((-.25, .5, -.22), (-.56, -.02, -.82)), ((.24, 1.25, -.19), (.60, .30, -.74)), ((0, 1.56, -.18), (-.14, .72, -.68)),
              ((-.33, 1.3, .25), (-.70, .22, .68)), ((.33, .7, .26), (.66, .10, .74)), ((.05, 1.70, .24), (.14, .68, .72))]
    INK = "#55493a"
    notch = [box("stem", [0, .875, zf], [.036, 1.23, .09], INK)]
    for i, (y, side, m) in enumerate([(1.40, -1, 2), (1.23, -1, 3), (1.05, 1, 4), (.87, -1, 1), (.69, -1, 4), (.50, 1, 2), (.34, 1, 3)]):
        k = {"repeat": lin(1, m, 1, 0, .063, 0)} if m > 1 else {}
        notch.append(box(f"n{i}", [side*.095, y, zf], [.195, .033, .09], INK, **k))
    stone = [box("mass", [0, .98, 0], [1.0, 1.96, 2*zf], STONE, round=.05), planes(facets), box("ground", [0, -1, 0], [4, 2, 4], STONE, mode="sub"), grp("Notches", notch, mode="sub")]
    about = "Mass: one thick boulder, wider at the base. Cut: fourteen big tilted planes on every side, a lopsided top, a bold stem line with groups of strokes (no real word) in the flat front."
    return about, tags("standing_stone", ["ogham stone", "menhir", "notched stone", "marker stone", "monolith"]), [layer([grp("Stone_body", stone)])]


def stone_spiral():
    zf = .39
    facets = [((-.65, .50, 0), (-1, -.08, .08)), ((-.58, 1.22, 0), (-1, .24, -.12)), ((-.22, 1.79, 0), (-.56, .83, .08)),
              ((.25, 2.04, 0), (-.22, .97, -.05)), ((.42, 1.90, 0), (.86, .50, -.12)), ((.57, 1.35, 0), (1, .17, .10)), ((.68, .55, 0), (1, -.02, -.12)),
              ((0, 1.0, -.37), (-.08, .17, -1)), ((-.35, .55, -.30), (-.58, -.01, -.81)), ((.36, 1.35, -.26), (.62, .28, -.73)), ((0, 1.75, -.24), (.12, .72, -.68)),
              ((-.50, 1.45, .33), (-.66, .30, .69)), ((.55, .75, .34), (.66, .08, .75)), ((.14, 1.95, .31), (.18, .70, .70))]
    big = spiral(-.02, 1.07, zf, .045, .39, 3.25, 62, hand=-1, per=10)
    top = spiral(.20, 1.66, zf, .03, .14, 1.9, 205, hand=1, per=8)
    s1 = big+[(.245, 1.375, zf), (.17, 1.45, zf)]+top[::-1]
    low = spiral(-.24, .46, zf, .03, .14, 1.9, 40, hand=1, per=8)
    s2 = [(-.40, .99, zf), (-.385, .80, zf), (-.27, .66, zf)]+low[::-1]
    carve = grp("Spirals", [spl("big_and_top", s1, .025, GROOVE), spl("low", s2, .025, GROOVE)], mode="sub")
    stone = [box("mass", [0, 1.1, 0], [1.46, 2.2, 2*zf], STONE, round=.05), planes(facets), box("ground", [0, -1, 0], [4, 2, 4], STONE, mode="sub"), carve]
    about = "Mass: one thick boulder, broad at the foot. Cut: fourteen big tilted planes on every side, a lopsided peak, three linked spirals grooved into the flat front."
    return about, tags("standing_stone", ["spiral stone", "menhir", "carved stone", "monolith", "megalith"]), [layer([grp("Stone_body", stone)])]


# ---------------------------------------------------------------- trilithon
def dolmen_carved():
    LD, zf = .60, .30
    def post(n, x, lean, k):
        return grp(n, [box("mass", [x, .70, 0], [.64, 1.40, .50], STONE, round=.07),
                       box("edge_a", [x+.36, 1.0, .29], [.13, .6, .14], STONE, rotate=[0, 45, 3*k], mode="sub"), box("edge_b", [x-.35, .4, .28], [.14, .5, .14], STONE, rotate=[0, 45, -5*k], mode="sub"),
                       box("face_a", [x-k*.32, .75, .36], [.3, .9, .2], STONE, rotate=[0, -22*k, 4*k], mode="sub"), box("face_b", [x+k*.22, 1.15, .34], [.3, .55, .14], STONE, rotate=[8, 18*k, -28*k], mode="sub"),
                       box("flank_o", [x+k*.42, .9, 0], [.2, 1.6, .8], STONE, rotate=[0, 0, lean], mode="sub"), box("chip_t", [x-k*.33, 1.22, .24], [.14, .22, .14], STONE_D, rotate=[30, 30, 40], mode="sub"),
                       box("chip_b", [x+k*.2, .02, .27], [.3, .16, .14], STONE_D, rotate=[30, 15, -12], mode="sub"), box("crack", [x+k*.1, .55, .25], [.022, .42, .05], STONE_D, rotate=[0, 0, 32*k], mode="sub")])
    lint = [box("mass", [0, 1.89, 0], [2.80, 1.06, LD], STONE, round=.06),
            box("chip_a", [-1.42, 2.43, .28], [.26, .18, .3], STONE_D, rotate=[20, 30, 35], mode="sub"), box("chip_b", [1.40, 1.36, .30], [.22, .2, .24], STONE_D, rotate=[30, -30, 45], mode="sub"),
            box("chip_c", [.55, 2.45, .30], [.3, .1, .14], STONE_D, rotate=[40, 10, 6], mode="sub"), box("chip_d", [-1.40, 1.45, -.30], [.2, .3, .24], STONE_D, rotate=[20, 30, 15], mode="sub"),
            box("end_slant", [1.52, 2.1, 0], [.2, 1.6, 1], STONE, rotate=[0, 0, 3], mode="sub"), box("end_slant_l", [-1.52, 1.8, 0], [.2, 1.6, 1], STONE, rotate=[0, 0, 4], mode="sub")]
    border = grp("Border", [grp("f", [box("o", [0, 1.89, zf], [2.58, .87, .05], GROOVE), box("i", [0, 1.89, zf], [2.52, .81, .3], GROOVE, mode="sub")])], mode="sub", mirror="z")
    side = spiral(.88, 1.89, zf, .035, .325, 2.75, 100, hand=1, per=10)
    side_s = side+[(.62, 2.19, zf), (.45, 2.05, zf), (.40, 1.88, zf), (.45, 1.68, zf), (.38, 1.53, zf), (.22, 1.50, zf)]
    t = spiral(0, 2.09, zf, .03, .185, 2.0, 215, hand=1, per=8)
    bl = spiral(-.215, 1.70, zf, .03, .185, 2.0, 80, hand=1, per=8)
    br = spiral(.215, 1.70, zf, .03, .185, 2.0, -40, hand=1, per=8)
    def fill(n, pts): return spl(n, pts, .022, GROOVE)
    tri = [(.50, 2.25, zf), (.30, 2.25, zf), (.42, 2.10, zf), (.50, 2.25, zf)]
    carve = [grp("sides", [fill("side", side_s), fill("corner", tri)], mirror="x"), fill("tri_top", t), fill("tri_left", bl), fill("tri_right", br)]
    carving = grp("Spirals", carve, mode="sub", mirror="z")
    stone = [post("Post_left", -.91, -2, -1), post("Post_right", .91, 2, 1), grp("Lintel", lint+[border, carving])]
    about = "Mass: two posts and one lintel. Cut: worn corners and chips, a panel border, two large side spirals with tails and a triple spiral in the middle, on both faces."
    return about, tags("trilithon", ["dolmen", "stone gate", "megalith", "standing stones", "portal"]), [layer(stone)]


# ---------------------------------------------------------------- pillar (round 2)
def pillar_carved():
    W0, W1, Y0, Y1 = .66, .57, .32, 1.86          # shaft width at the foot and under the cap
    lean = math.degrees(math.atan2((W0-W1)/2, Y1-Y0))
    base = [box("base", [0, .17, 0], [.98, .34, .98], STONE_D, round=.04),
            box("bevel_x", [.49, .34, 0], [.13, .13, 1.2], STONE_D, rotate=[0, 0, 45], mode="sub"), box("bevel_mx", [-.49, .34, 0], [.13, .13, 1.2], STONE_D, rotate=[0, 0, 45], mode="sub"),
            box("bevel_z", [0, .34, .49], [1.2, .13, .13], STONE_D, rotate=[45, 0, 0], mode="sub"), box("bevel_mz", [0, .34, -.49], [1.2, .13, .13], STONE_D, rotate=[45, 0, 0], mode="sub")]
    sides = lambda k: grp(f"taper{k}", [box("cut", [W0/2+.3, Y0, 0], [.6, 5, 1.4], STONE, rotate=[0, 0, lean])], rotate=[0, 90*k, 0], mode="sub")
    shaft = [box("block", [0, (Y0+Y1+.2)/2-.01, 0], [W0, Y1+.2-Y0+.02, W0], STONE, round=.03), *[sides(k) for k in range(4)], planes([((W1/2, Y1, 0), (1, 1.9, 0)), ((-W1/2, Y1, 0), (-1, 1.9, 0)), ((0, Y1, W1/2), (0, 1.9, 1)), ((0, Y1, -W1/2), (0, 1.9, -1))])]
    # one face: a border groove and a chain of three scrolls, built upright on z = 0 and laid onto the leaning face
    R, cy = .162, (.79, 1.15, 1.51)
    top = spiral(0, cy[2], 0, .02, R, 1.75, 180, hand=1, per=10)
    mid = spiral(0, cy[1], 0, .02, R, 1.75, 0, hand=1, per=10)
    bot = [(-x, 2*cy[1]-y, z) for x, y, z in top]
    s1 = top+[(-.12, 1.375, 0), (.02, 1.335, 0), (.135, 1.265, 0)]+mid[::-1]
    s2 = bot+[(.12, .925, 0), (-.02, .965, 0), (-.125, 1.06, 0)]
    def face(k):
        o = [box("o", [0, 1.15, 0], [.47, 1.17, .05], GROOVE), box("i", [0, 1.15, 0], [.43, 1.13, .3], GROOVE, mode="sub")]
        # the face leans back from z = W0/2 at Y0
        lay = grp("lay", [grp("carve", [grp("border", o), spl("chain_a", s1, .026, GROOVE), spl("chain_b", s2, .026, GROOVE)], at=[0, -Y0, 0])], at=[0, Y0, W0/2], rotate=[-lean, 0, 0])
        return grp(f"Face{k}", [lay], rotate=[0, 90*k, 0], mode="sub")
    stone = [grp("Base", base), grp("Shaft", shaft+[face(k) for k in range(4)])]
    about = "Mass: one bevelled base block, a broad square shaft with a slight taper, low pyramid top. Cut: on all four faces a border and a chain of three linked scrolls, 2.6 cm deep."
    return about, tags("standing_stone", ["pillar stone", "carved pillar", "cross shaft", "monument", "obelisk"]), [layer(stone)]


# ---------------------------------------------------------------- bracket
def bracket_stone():
    # drawn in profile (x out from the wall, y up, z width), then turned so that it projects along +z
    def ell(n, cx, cy, a, b, depth, c, **k): return S("cylinder", n, [cx, cy, 0], [2*a, depth, 2*b], c, rotate=[90, 0, 0], **k)
    top = [box("slab", [.50, 1.03, 0], [1.00, .15, .34], STONE_L, round=.08),
           box("chip", [1.0, 1.11, .2], [.1, .1, .1], STONE, rotate=[30, 40, 35], mode="sub"), box("chip2", [.55, .95, .21], [.16, .07, .08], STONE, rotate=[40, 10, 8], mode="sub"),
           box("chip3", [1.0, .95, -.2], [.12, .09, .1], STONE, rotate=[20, -30, 40], mode="sub")]
    bed = [box("fillet", [.45, .92, 0], [.90, .08, .27], STONE_D, round=.04)]
    post = [box("post", [.095, .48, 0], [.19, .96, .30], STONE, round=.06), box("strip", [.215, .49, 0], [.07, .80, .22], STONE_D),
            box("chip", [.19, .0, .18], [.1, .14, .1], STONE_D, rotate=[20, 45, 30], mode="sub"), box("chip2", [.0, .6, .18], [.1, .16, .1], STONE_D, rotate=[10, 45, -20], mode="sub")]
    foot = [box("foot", [.33, .17, 0], [.30, .11, .27], STONE_L, round=.12)]
    cap = [box("block", [.76, .815, 0], [.21, .15, .27], STONE, round=.08), box("chamfer", [.90, .73, 0], [.12, .12, .5], STONE, rotate=[0, 0, 45], mode="sub")]
    brace = [grp("Arc", [ell("outer", .70, .20, .46, .66, .22, STONE_L), ell("inner", .70, .20, .30, .50, .6, STONE_L, mode="sub"),
                         box("quad", [.20, .70, 0], [1.0, 1.0, .5], STONE_L, mode="intersect"),
                         box("joint", [.36, .66, 0], [.3, .018, .5], GROOVE, rotate=[0, 0, -42], mode="sub")])]
    body = grp("Bracket", [grp("Top", top), grp("Bed", bed), grp("Back", post), grp("Foot", foot), grp("Head", cap)]+brace, at=[0, 0, 0])
    prof = grp("Turned", [body], rotate=[0, -90, 0])
    about = ("Mass: back post, top slab on a bed course, foot and head blocks. Added: a curved brace cut as one elliptical ring quarter, with a joint. Cut: worn chips. "
             "Back flat on z=0, projects +z.")
    t = tags("bracket", ["corbel", "stone bracket", "brace", "support"], mount="wall", setting=["ruins", "castle"])
    return about, t, [layer([prof])]


# ---------------------------------------------------------------- sword
def sword():
    STEEL, STEEL_D, BRZ, BRZ_D, LEA, LEA_D = "#b4b9bd", "#8d9297", "#b08d3f", "#8a6d3a", "#7a4527", "#5a321c"
    Y = .027; x0 = -.20          # guard at x0, tip toward +x
    def leaf(n, prof, thick, c):
        return grp(n, [lathe("outline", [0, 0, 0], prof, c, axis="x"), box("flat", [(prof[0][1]+prof[-1][1])/2, 0, 0], [1.0, thick, .2], c, mode="intersect")], at=[x0, Y, 0])
    edge = leaf("Edge", [[.032, 0], [.028, .07], [.034, .2], [.050, .37], [.047, .46], [.031, .54], [.0, .63]], .013, STEEL)
    mid = leaf("Midrib", [[.015, 0], [.013, .1], [.017, .25], [.022, .37], [.019, .46], [.010, .53], [.0, .585]], .024, STEEL)
    ridge = [box("fuller", [x0+.25, Y+s*.012, 0], [.46, .006, .006], STEEL_D, mode="sub") for s in (1, -1)]
    steel = [edge, mid]+ridge
    def crescent(n, cx, R, w, opening, th):
        """Horned crescent in the x-z plane: ring about (cx, 0), keeping the side away from `opening` (+1: horns toward +x)."""
        return grp(n, [cyl("o", [cx, Y, 0], R, th, BRZ), cyl("i", [cx+opening*.012, Y, 0], R-w, .3, BRZ, mode="sub"),
                       box("half", [cx+opening*(-.5+.028), Y, 0], [1, .4, 1], BRZ, mode="intersect")])
    def knobs(n, x, z): return ball(n, [x, Y, z], .030, BRZ, mirror="z")
    gR = .084; pR = .064
    gx = x0+.048; px = x0-.215
    hilt = [crescent("Guard", gx, gR, .026, 1, .036), knobs("Guard_knobs", gx+.028, .074),
            box("Guard_boss", [x0-.022, Y, 0], [.032, .042, .060], BRZ, round=.3),
            crescent("Pommel", px, pR, .024, -1, .036), knobs("Pommel_knobs", px-.028, .056),
            ball("Pommel_button", [px+.018, Y, 0], [.038, .038, .038], BRZ),
            grp("Rings", [cyl("ring", [0, 0, 0], .025, .011, BRZ, axis="x", round=.2)], at=[x0-.091, Y, 0], repeat=lin(3, 1, 1, .034, 0, 0))]
    grip = [lathe("Grip", [x0-.092, Y, 0], [[.020, -.066], [.017, -.035], [.022, 0], [.017, .035], [.020, .066]], LEA, axis="x")]
    def stand(n, shapes):
        # built flat along x, then stood upright: tip up, broad face to +z, pommel on the ground
        return [grp(n+"_upright", [grp(n+"_turn", shapes, rotate=[90, 0, 0])], at=[0, -(px-.043), -Y], rotate=[0, 0, 90])]
    lay = [L(n, stand(n, sh), r, m) for n, sh, r, m in (("Steel", steel, .35, 1), ("Bronze", hilt, .4, 1), ("Leather", grip, .8, 0))]
    about = ("Mass: leaf blade as a turned outline flattened, a raised midrib with a fuller line. Horned hilt: two machined crescents with knobbed horns, mirrored in z. "
             "Grip with three rings. Stands upright, blade up.")
    t = {"schema": 1, "is": "sword", "aka": ["short sword", "celtic sword", "leaf blade sword", "blade"], "mount": "held", "setting": ["battlefield"],
         "layers": {"Steel": {"material": "steel"}, "Bronze": {"material": "bronze"}, "Leather": {"material": "leather"}}}
    return about, t, lay


F = {f.__name__: f for f in (cross_ringed, stone_ogham, stone_spiral, dolmen_carved, pillar_carved, bracket_stone, sword)}
DIRS = {"bracket_stone": "architecture/brackets", "sword": "props/weapons"}
if __name__ == "__main__":
    cn = sys.argv[1]
    for n in sys.argv[2:] or F:
        about, t, layers = F[n]()
        d = ROOT/"celtic"/DIRS.get(n, "props/monuments")/n
        (d/"candidates"/f"{cn}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
