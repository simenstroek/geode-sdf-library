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


def cutxy(n, x, y, ang, c=STONE, d=3, **k):
    """Plane cut in the front view: removes what lies beyond (x, y) in direction ang (degrees from +x)."""
    return box(n, [x+cos(ang)*d/2, y+sin(ang)*d/2, 0], [d, d*1.6, d], c, rotate=[0, 0, ang], **k)


def cutxz(n, x, z, ang, c=STONE, y=1.0, d=3, **k):
    """Plane cut seen from above: removes beyond (x, z) along (sin ang, cos ang)."""
    return box(n, [x+sin(ang)*d/2, y, z+cos(ang)*d/2], [d, 6, d], c, rotate=[0, ang, 0], **k)


def chunks(items):
    """Knocked-out corners: (x, y, z, size x, y, z, turn x, y, z)."""
    return [box(f"chunk{i}", [x, y, z], [a, b, c], STONE, rotate=[rx, ry, rz]) for i, (x, y, z, a, b, c, rx, ry, rz) in enumerate(items)]


def lumps(items):
    """Bulges that break a straight edge: (x, y, width, height, depth, turn) added rounded blocks."""
    return [box(f"lump{i}", [x, y, -.02], [w, h, d], STONE, rotate=[0, 0, r], round=.22, blend=.03, chamfer=True) for i, (x, y, w, h, d, r) in enumerate(items)]


def bites(items):
    """Nicks in the outline, right through: (x, y, size, turn)."""
    return [box(f"bite{i}", [x, y, 0], [a, a*1.5, 1.2], STONE, rotate=[0, 0, r]) for i, (x, y, a, r) in enumerate(items)]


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


# ---------------------------------------------------------------- notched stone
def stone_ogham():
    zf = .21
    cuts = [cutxy("base_l", -.42, .25, 172), cutxy("waist_l", -.43, .72, 178), cutxy("sh_l", -.36, 1.38, 159), cutxy("top_l", -.20, 1.72, 128), cutxy("top_m", .02, 1.80, 98),
            cutxy("top_r", .20, 1.70, 55), cutxy("sh_r", .33, 1.35, 15), cutxy("waist_r", .40, .75, 6), cutxy("base_r", .43, .2, -5),
            cutxz("fl", -.27, zf, -48), cutxz("fr", .25, zf, 52), cutxz("bl", -.25, -.19, -130), cutxz("br", .30, -.17, 138),
            box("top_front", [0, 1.95, .38], [2, .5, .4], STONE, rotate=[-32, 0, 0]), box("top_back", [0, 1.93, -.36], [2, .5, .4], STONE, rotate=[36, 0, 0]),
            box("scar_a", [-.46, 1.05, .22], [.24, .34, .2], STONE_D, rotate=[15, -40, 24]), box("scar_b", [.40, .42, .25], [.2, .24, .18], STONE_D, rotate=[20, 45, -30]),
            box("scar_c", [.28, 1.52, .24], [.2, .18, .16], STONE_D, rotate=[30, 30, 45]), box("scar_d", [-.3, .12, .24], [.3, .16, .14], STONE_D, rotate=[35, -20, 12]),
            box("ground", [0, -1, 0], [4, 2, 4], STONE)]
    cuts[-1:-1] = chunks([(-.46, .55, .26, .26, .5, .2, 6, -42, -6), (-.45, 1.12, .24, .2, .42, .18, -8, -38, 14), (-.30, 1.55, .27, .24, .34, .16, 18, -30, 32), (.42, 1.05, .26, .22, .6, .18, 4, 40, 4),
                          (.45, .5, .25, .24, .36, .2, -10, 44, -10), (.22, 1.66, .25, .3, .22, .18, 30, 25, -40), (-.08, 1.86, .2, .4, .2, .2, 40, 8, 12), (.36, .06, .24, .3, .2, .16, 34, 30, -15),
                          (-.42, .9, -.25, .3, .6, .2, 0, 40, 8), (.4, 1.3, -.24, .3, .7, .2, 0, -40, -12), (.0, .5, -.27, .5, .3, .14, 25, 10, 30)])
    cuts.insert(-1, box("sliver", [.08, 1.80, .23], [.14, .1, .12], STONE, rotate=[0, 0, 20]))
    INK = "#55493a"
    cuts[-1:-1] = bites([(-.50, .80, .17, 40), (-.43, 1.52, .13, 25), (.50, .50, .15, 52), (.42, 1.48, .14, 36), (-.14, 1.89, .1, 55)])
    notch = [box("stem", [.0, .94, zf], [.026, 1.28, .07], INK)]
    for i, (y, side, m) in enumerate([(1.36, -1, 2), (1.22, -1, 3), (1.07, 1, 4), (.82, -1, 1), (.70, -1, 5), (.50, 1, 2), (.385, 1, 3)]):
        x = {-1: -.075, 1: .075}[side]
        step = .056
        notch.append(box(f"n{i}", [x, y, zf], [.15, .024, .07], INK, repeat=lin(1, m, 1, 0, step, 0)) if m > 1 else box(f"n{i}", [x, y, zf], [.15, .024, .07], INK))
    stone = [box("mass", [0, .93, 0], [.98, 1.9, 2*zf], STONE, round=.08), *lumps([(-.33, .36, .3, .52, .38, -9), (-.29, 1.14, .28, .48, .36, 12), (.29, .98, .3, .62, .37, -7), (.30, .28, .3, .4, .35, 14)]),
             grp("Rock", cuts, mode="sub", blend=.03, chamfer=True), grp("Notches", notch, mode="sub"),
             grp("Cracks", [spl("c1", [(.40, .98, zf), (.27, .9, zf), (.25, .78, zf)], .011, GROOVE), spl("c2", [(-.34, .30, zf), (-.2, .2, zf), (-.19, .08, zf)], .012, GROOVE)], mode="sub")]
    about = "Mass: one upright slab. Cut: tilted planes for the irregular silhouette and facets, a few scars, a stem line with groups of short notches (no real word)."
    return about, tags("standing_stone", ["ogham stone", "menhir", "notched stone", "marker stone", "monolith"]), [layer([grp("Stone_body", stone)])]


# ---------------------------------------------------------------- spiral stone
def stone_spiral():
    zf = .23
    cuts = [cutxy("base_l", -.66, .3, 178), cutxy("waist_l", -.63, .9, 169), cutxy("sh_l", -.44, 1.57, 141), cutxy("top_l", -.05, 1.86, 118), cutxy("peak", .24, 2.0, 92),
            cutxy("top_r", .38, 1.90, 40), cutxy("sh_r", .52, 1.45, 13), cutxy("waist_r", .62, .8, 6), cutxy("base_r", .6, .1, -8),
            cutxz("fl", -.42, zf, -44), cutxz("fr", .40, zf, 50), cutxz("bl", -.4, -.2, -133), cutxz("br", .42, -.19, 136),
            box("top_front", [0, 2.18, .42], [2, .55, .45], STONE, rotate=[-30, 0, 0]), box("top_back", [0, 2.12, -.40], [2, .55, .45], STONE, rotate=[36, 0, 0]),
            box("scar_a", [.60, .50, .24], [.3, .5, .22], STONE_D, rotate=[10, 40, -32]), box("scar_b", [-.55, 1.30, .24], [.22, .3, .18], STONE_D, rotate=[20, -40, 30]),
            box("scar_c", [-.45, .1, .27], [.35, .22, .16], STONE_D, rotate=[35, -15, 18]),
            box("ground", [0, -1, 0], [4, 2, 4], STONE)]
    cuts[-1:-1] = chunks([(-.64, .55, .27, .26, .55, .22, 6, -42, -8), (-.54, 1.14, .29, .2, .4, .16, -8, -36, 20), (-.30, 1.74, .28, .34, .26, .18, 22, -20, 45), (.56, 1.12, .27, .24, .7, .2, 4, 40, 8),
                          (.62, .42, .24, .3, .4, .24, -12, 46, -14), (.42, 1.76, .27, .26, .34, .18, 28, 30, -35), (.06, 2.02, .2, .36, .18, .22, 40, 6, 14), (.44, .08, .28, .46, .24, .2, 36, 24, -18),
                          (-.58, 1.0, -.27, .34, .7, .22, 0, 40, 8), (.55, 1.4, -.26, .34, .8, .22, 0, -40, -10), (.0, .55, -.29, .7, .34, .14, 25, 10, 30)])
    big = spiral(-.02, 1.07, zf, .045, .39, 3.25, 62, hand=-1, per=10)
    top = spiral(.20, 1.66, zf, .03, .14, 1.9, 205, hand=1, per=8)   # reversed: from its outside in
    tail1 = [(.245, 1.375, zf), (.17, 1.45, zf)]
    s1 = big+tail1+top[::-1]
    low = spiral(-.24, .46, zf, .03, .14, 1.9, 40, hand=1, per=8)
    a0 = 232
    s2 = [(-.02+.345*cos(a), 1.07+.345*sin(a), zf) for a in (200,)]
    s2 = [(-.02+.39*cos(a0-360+360), 1.07+.39*sin(a0), zf)]
    s2 = [(-.40, .99, zf), (-.385, .80, zf), (-.27, .66, zf)]+[low[-1]]+low[::-1][1:]
    carve = grp("Spirals", [spl("big_and_top", s1, .024, GROOVE), spl("low", s2, .024, GROOVE)], mode="sub")
    cuts[-1:-1] = bites([(-.70, .82, .2, 38), (-.54, 1.52, .15, 20), (.70, 1.02, .16, 50), (.53, 1.66, .15, 30), (.02, 2.10, .11, 58)])
    cracks = grp("Cracks", [spl("c1", [(.62, .80, zf), (.45, .66, zf), (.33, .42, zf), (.34, .24, zf)], .013, GROOVE), spl("c2", [(.45, .66, zf), (.55, .50, zf)], .012, GROOVE),
                            spl("c3", [(-.48, 1.42, zf), (-.34, 1.33, zf), (-.32, 1.24, zf)], .011, GROOVE)], mode="sub")
    stone = [box("mass", [0, 1.05, 0], [1.46, 2.2, 2*zf], STONE, round=.08), *lumps([(.47, .42, .38, .74, .42, 10), (-.47, .42, .36, .5, .4, -13), (-.42, 1.18, .3, .56, .39, 9), (.38, 1.34, .34, .5, .38, -15), (.10, 1.82, .34, .26, .36, -28)]),
             grp("Rock", cuts, mode="sub", blend=.035, chamfer=True), carve, cracks]
    about = "Mass: one broad leaning-shouldered slab. Cut: tilted planes for the peaked silhouette and facets, scars, three linked spirals as two tapering-free grooves."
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


# ---------------------------------------------------------------- pillar
def pillar_carved():
    W = .46; h = W/2
    base = [box("base", [0, .12, 0], [.82, .24, .82], STONE_D, round=.08), box("step", [0, .29, 0], [.66, .12, .66], STONE, round=.1),
            box("chip", [.42, .22, .40], [.16, .14, .16], STONE_D, rotate=[30, 45, 30], mode="sub"), box("chip2", [-.43, .0, .38], [.2, .14, .14], STONE_D, rotate=[20, 30, 15], mode="sub"),
            box("crack", [-.2, .12, .41], [.02, .26, .05], GROOVE, rotate=[0, 0, 35], mode="sub")]
    shaft = [box("lower", [0, .65, 0], [.485, .72, .485], STONE, round=.06, cone=.03), box("upper", [0, 1.43, 0], [W, 1.14, W], STONE, round=.03),
             grp("Cap", [box("block", [0, 2.08, 0], [W, .18, W], STONE),
                         grp("slopes", [box("cx", [h, 2.09, 0], [1, .5, 1.2], STONE, rotate=[0, 0, 0], mode="add")], mode="add") if False else
                         box("px", [h+.19, 2.24, 0], [.5, .34, 1], STONE, rotate=[0, 0, -30], mode="sub"), box("mx", [-h-.19, 2.24, 0], [.5, .34, 1], STONE, rotate=[0, 0, 30], mode="sub"),
                         box("pz", [0, 2.24, h+.19], [1, .34, .5], STONE, rotate=[30, 0, 0], mode="sub"), box("mz", [0, 2.24, -h-.19], [1, .34, .5], STONE, rotate=[-30, 0, 0], mode="sub")]),
             box("scar", [.27, .7, .27], [.14, .3, .14], STONE_D, rotate=[8, 45, 10], mode="sub"), box("scar2", [-.26, .45, .26], [.12, .2, .12], STONE_D, rotate=[-10, 45, -15], mode="sub")]
    def face(k):
        z = h-.028; y0, y1 = 1.05, 1.90
        out = [grp("frame", [box("o", [0, 1.475, h], [.36, .95, .07], STONE_D, round=.0), grp("i", [box("b", [0, 1.475, h], [.29, .88, .3], STONE_D)], mode="sub")])]
        field = box("field", [0, 1.475, h], [.33, .92, .06], STONE_D, mode="sub")
        a = []
        for s_ in (1, -1):
            n = 8
            a.append(spl(f"s{s_}", [(s_*.085*sin(180*i/4), 1.29+.37*i/n, z+s_*.013*cos(180*i/4)) for i in range(n+1)], .021, STONE_L))
        a.append(spl("curl_t", [(0, 1.66, z)]+spiral(.012, 1.765, z, .014, .092, 1.6, 255, hand=-1, per=10)[::-1], .019, STONE_L))
        a.append(spl("curl_b", [(0, 1.29, z)]+spiral(-.012, 1.185, z, .014, .092, 1.6, 75, hand=-1, per=10)[::-1], .019, STONE_L))
        return field, grp("weave", a)
    f, w = face(0)
    turned = [grp(f"Panel_{k}", [f], rotate=[0, 90*k, 0], mode="sub") for k in range(4)]
    weave = [grp(f"Weave_{k}", [w], rotate=[0, 90*k, 0]) for k in range(4)]
    stone = [grp("Base", base), grp("Shaft", shaft+turned+weave)]
    about = "Mass: stepped base, square shaft, low pyramid cap cut by four planes. Cut: chips, a sunk panel on all four faces. Added: two woven strands and end curls in each panel."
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
