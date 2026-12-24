"""SH11: Latin American kit pieces from reference sheets (20 types).
Usage: python tools/designs/sh11.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar05 import tags, M, walls, rod, trap, RUINS, TOWN
from he01 import spl
from sh06 import sp

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        parts = p.split("/"); t = parts[-1]; TYPES[t] = "latin_american/" + "/".join(parts[:-1]); FUN[t] = f; return f
    return deco
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def xy(n, pts, z, c, **k): return spl(n, [(x, y, z, t) for x, y, t in pts], c, **k)
def zy(n, pts, x, c, **k): return spl(n, [(x, y, z, t) for z, y, t in pts], c, **k)

IRON, IRON_L = "#585a5f", "#80838a"
IR = M("wrought_iron")


# ================================================================ PART 1
@design("architecture/brackets/corbel_inverted_steps")
def corbel_inverted_steps():
    T = ["#b4ab95", "#aba28c", "#bcb39d", "#a59c87"]; J = "#6f6856"
    def sq(n, y0, y1, a, c, rd=.04): return bx(n, -a, a, y0, y1, -a, a, c, rd)
    def blocks(n, y0, y1, core, out, k, c):
        """A core with k solid blocks standing out of each face, corner blocks shared."""
        w = 2*out/(k+(k-1)*.62); g = .62*w; pos = [-out+w/2+i*(w+g) for i in range(k)]; cells = set()
        for p in pos:
            for q in (-(out-w/2), out-w/2): cells.add((r4(p), r4(q))); cells.add((r4(q), r4(p)))
        return [sq(n+"_core", y0-.005, y1+.005, core, "#aba28c", .01)] + [box(f"{n}{i}", R([x, (y0+y1)/2, z]), R([w, y1-y0, w]), c, round=.07) for i, (x, z) in enumerate(sorted(cells))]
    body = [sq("neck", 0, .18, .32, T[0]), sq("bed", .175, .22, .36, T[2])]
    body += blocks("low", .215, .355, .36, .47, 3, T[2]) + [sq("ledge", .35, .40, .43, T[3])]
    body += blocks("up", .39, .535, .46, .575, 4, T[2])
    body += [sq("step1", .53, .59, .545, T[3]), sq("step2", .585, .65, .59, T[0])]
    ovolo = lambda n, rot: grp(n, [bx("fill", -.66, .66, .645, .81, -.515, .515, T[2]), cyl("belly", [0, .80, .515], .145, 1.6, T[2], axis="x", mirror="z"),
                                   bx("under", -1, 1, .645, .805, -1, 1, T[2], mode="intersect")], rotate=[0, rot, 0])
    body += [grp("echinus", [ovolo("a", 0), {**ovolo("b", 90), "mode": "intersect"}]), sq("abacus", .80, .91, .70, T[0], .1)]
    cuts = []
    for i, (x, y, h) in enumerate([(-.05, .105, .21), (.2, .57, .085), (-.25, .73, .15), (.24, .855, .11), (-.36, .57, .085)]):
        cuts.append(box(f"jx{i}", R([x, y, 0]), R([.010, h, 1.9]), J, mode="seam", blend=.014, chamfer=True))
    for i, (z, y, h) in enumerate([(.08, .105, .21), (-.22, .57, .085), (.18, .73, .15), (-.3, .855, .11)]):
        cuts.append(box(f"jz{i}", R([0, y, z]), R([1.9, h, .010]), J, mode="seam", blend=.014, chamfer=True))
    crack = [spl("crack", [(x, y, .70, .011) for x, y in ((.12, .915), (.09, .875), (.12, .85), (.095, .81))], J, mode="sub"),
             spl("crack2", [(x, y, .31, .011) for x, y in ((-.19, .215), (-.15, .16), (-.18, .12), (-.14, .08))], J, mode="sub")]
    chips = [box(f"chip{i}", R(p), R([s, s, s]), J, mode="sub", rotate=R([35, 40+i*9, 45])) for i, (p, s) in enumerate(
        [((.70, .91, .70), .11), ((-.66, .80, .50), .09), ((.31, .02, .31), .09), ((-.575, .61, .575), .08), ((-.3, .915, .70), .07)])]
    about = "Mass: a square capital stepping out upwards: a neck, two courses of solid projecting blocks with ledges, plain steps, a bulging moulding and a top slab, alike on four faces. Cut: stone joints, two cracks, chipped corners."
    return about, tags("capital", ["corbel", "stepped capital", "capital block", "column top", "bracket stone", "cornice block"], "surface", {"Stone": M("limestone", finish=["carved"], condition=["chipped"])}, **RUINS), \
        [L("Stone", [grp("all", body+cuts+crack+chips, size=.86)], .85)]


@design("architecture/doors/doorframe_vine")
def doorframe_vine():
    C, V, BG = "#b3aa93", "#d3cbb3", "#827a68"
    ow, oh, fw, dp = 1.36, 2.30, .50, .50; X = ow/2+fw/2; top = oh+fw; hw = ow/2+fw; yc = oh+fw/2; zf = dp/2-.045
    parts = [bx("jamb", ow/2, hw, .36, top-.02, -zf, zf, BG, mirror="x"), bx("lintel", -hw, hw, oh, top-.02, -zf, zf, BG),
             bx("plinth", ow/2-.025, hw+.035, 0, .42, -dp/2-.04, dp/2+.04, C, .08, mirror="x"),
             bx("cap", -hw-.04, hw+.04, top-.045, top+.035, -dp/2-.02, dp/2+.02, C, .15)]
    bw = .058
    def rim(n, x0, x1, y0, y1): return bx(n, x0, x1, y0, y1, zf-.02, dp/2+.015, C, .25)
    faces = [grp("rims", [rim("in_v", ow/2, ow/2+bw, .40, oh+bw), rim("out_v", hw-bw, hw, .40, top-.03), rim("foot", ow/2, hw, .41, .41+bw)], mirror="x"),
             rim("in_h", -ow/2-bw, ow/2+bw, oh, oh+bw), rim("out_h", -hw, hw, top-bw-.03, top-.03)]
    t = .030; z = zf+.014; a = .082
    # one stem: up the jamb, round the corner and along the lintel into the rosette
    m = 5; y0 = .47; step = (yc-y0)/m
    pts = []
    for i in range(m*4+1):
        u = i/4; pts.append((X+a*math.sin(math.pi*u) if u < m else X, y0+step*u, t))
    n2 = 2; x_end = .10; st = (X-x_end)/n2
    for i in range(1, n2*4+1):
        u = i/4; pts.append((X-st*u, yc+a*math.sin(math.pi*u), t))
    kids = [xy("stem", pts, z, V)]
    def leaf(n, x, y, ang, s=1.0):
        c, q = math.cos(math.radians(ang)), math.sin(math.radians(ang)); ln = .17*s
        px, py = x+c*ln*.46, y+q*ln*.46
        return [ball(n, R([px, py, z]), R([ln, .082*s, .07]), V, rotate=[0, 0, ang]),
                box(n+"_rib", R([px+c*.015, py+q*.015, z+.04]), R([ln*.62, .012, .04]), BG, mode="sub", rotate=[0, 0, ang])]
    def curl(n, cx, cy, r, a0, hand):
        return xy(n, sp(cx, cy, r, 1.35, a0, hand, .027, t1=.018, core=.16), z, V)
    for i in range(m):
        s = 1 if i % 2 == 0 else -1; yy = y0+step*(i+.5)
        kids.append(curl(f"curl{i}", X-s*.028, yy, a+.028, 0 if s > 0 else 180, s))
        kids.append(ball(f"eye{i}", R([X-s*.028, yy, z]), [.07, .07, .075], V))
        kids += leaf(f"leaf{i}a", X+s*.05, yy-step*.36, 90-s*125 if s > 0 else 55, .95)
        kids += leaf(f"leaf{i}b", X+s*.05, yy+step*.36, 90-s*55, .95)
    for i in range(n2):
        s = 1 if i % 2 == 0 else -1; xx = X-st*(i+.5)
        kids.append(curl(f"tcurl{i}", xx, yc-s*.028, a+.028, 90 if s > 0 else 270, s))
        kids.append(ball(f"teye{i}", R([xx, yc-s*.028, z]), [.07, .07, .075], V))
        kids += leaf(f"tleaf{i}a", xx+st*.36, yc+s*.05, s*55)
        kids += leaf(f"tleaf{i}b", xx-st*.36, yc+s*.05, s*125)
    kids += leaf("corner_leaf", X, yc, 45, 1.25)
    faces.append(grp("vine", kids, mirror="x"))
    faces.append(grp("rosette", [cyl("disc", R([0, yc, zf]), .15, .05, C, axis="z", round=.2),
                                 grp("petals", [ball("p", [0, 0, 0], [.072, .115, .07], V)], at=R([0, yc, zf+.022]), repeat=rad(8, .092, "z")),
                                 ball("boss", R([0, yc, zf+.03]), [.095, .095, .09], V)]))
    seams = [bx(f"joint{i}", x-.3, x+.3, y-.004, y+.004, -.4, .4, BG, mode="seam", blend=.012, chamfer=True) for i, (x, y) in enumerate([(X, .42), (-X, .42), (X, 1.55), (-X, 1.30)])]
    about = ("Mass: two jambs on plinth blocks and a lintel with a cap slab, open. Added: raised borders, one thick stem that waves up each jamb and turns along the lintel into a rosette, a big curl in every bend and large leaves with a midrib, "
             "on both faces, pale on a darker sunk ground. Cut: stone joints. The cut ends behind the frame.")
    return about, tags("door", ["doorway", "stone doorway", "carved doorway", "gateway", "portal", "vine door frame"], "opening", {"Stone": M("limestone", finish=["carved"])},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [ow+fw, r4(oh+fw/2)]}, **RUINS), [L("Stone", parts+[grp("faces", faces, mirror="z")]+seams, .85)]


@design("architecture/windows/window_double_carved")
def window_double_carved():
    W, WD, WL = "#8d5532", "#5f371f", "#a86d43"
    d = .22
    frame = [bx("jamb", .50, .66, .17, 1.56, -d, d, W, .02, mirror="x"),
             grp("flutes", [cyl("f", R([x, .83, d+.012]), .019, 1.0, WD, mode="sub") for x in (.555, .605)], mirror="xz", mode="sub"),
             grp("base", [bx("b", .485, .675, .17, .29, -d-.02, d+.02, WL, .08), bx("cap", .485, .675, 1.43, 1.49, -d-.025, d+.025, WL, .2),
                          bx("neck", .53, .63, 1.50, 1.56, d-.01, d+.02, WD, .2)], mirror="x"),
             bx("sill", -.72, .72, .10, .19, -d-.07, d+.07, WL, .1), bx("sill_low", -.68, .68, .055, .11, -d-.035, d+.035, WD, .1),
             grp("brackets", [bx("br", .50, .62, 0, .07, -d-.02, d+.02, W, .25)], mirror="x"),
             bx("architrave", -.66, .66, 1.555, 1.615, -d-.01, d+.01, W, .03), bx("frieze", -.66, .66, 1.61, 1.70, -d+.015, d-.015, WD),
             grp("dentils", [box("t", [0, 1.69, d], [.034, .042, .05], WL, repeat=lin(17, 1, 1, .066, 0, 0))], mirror="z"),
             bx("cornice", -.70, .70, 1.705, 1.755, -d-.04, d+.04, WL, .12), bx("cornice_top", -.73, .73, 1.75, 1.80, -d-.065, d+.065, W, .06),
             grp("ressaut", [bx("r", .49, .67, 1.61, 1.71, -d-.02, d+.02, W, .03), bx("rc", .48, .74, 1.74, 1.815, -d-.08, d+.08, W, .05),
                             cyl("boss", [.58, 1.66, d+.022], .028, .02, WL, axis="z", round=.5, mirror="z")], mirror="x"),
             bx("transom", -.51, .51, 1.165, 1.245, -.09, .09, W, .03), bx("transom_bead", -.51, .51, 1.19, 1.215, -.11, .11, WL, .3),
             bx("top_rail", -.51, .51, 1.52, 1.56, -.07, .07, WD)]
    bal = [[.0, -.145], [.036, -.14], [.036, -.115], [.018, -.10], [.022, -.085], [.04, -.045], [.038, -.01], [.02, .045], [.017, .07], [.032, .085], [.032, .095], [.018, .11], [.036, .125], [.036, .145], [0, .148]]
    frame += [lathe(f"baluster{i}", R([x, 1.385, 0]), bal, WL) for i, x in enumerate((-.385, -.231, -.077, .077, .231, .385))]
    def leaf(s):
        def b(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return bx(n, min(s*x0, s*x1), max(s*x0, s*x1), y0, y1, z0, z1, c, rd, **k)
        kids = [b("board", .004, .505, .185, 1.17, -.035, .035, W, .02)]
        for j, (y0, y1) in enumerate(((.27, .66), (.74, 1.09))):
            kids += [grp(f"sunk{j}", [b("hole", .075, .435, y0, y1, .012, .09, WD, mirror="z")], mode="sub"),
                     grp(f"field{j}", [b("raised", .135, .375, y0+.065, y1-.065, -.042, .042, WL, .18)]),
                     grp(f"bead{j}", [b("o", .062, .448, y0-.013, y1+.013, -.046, .046, WL, .02), b("i", .082, .428, y0+.007, y1-.007, -.1, .1, WL, mode="sub")])]
        kids += [cyl("knob", R([s*.045, .70, .048]), .022, .05, WD, axis="z", round=.6, mirror="z")]
        return kids
    parts = {"leaf_l": {"layers": ["Wood_leaf_l"], "joint": "hinge", "pivot": [-.505, .68, 0], "axis": [0, 1, 0]},
             "leaf_r": {"layers": ["Wood_leaf_r"], "joint": "hinge", "pivot": [.505, .68, 0], "axis": [0, 1, 0]}}
    wood = M("mahogany", finish=["carved"])
    about = ("Mass: a wooden window: two fluted pilasters on a moulded sill with brackets, a cornice with dentils. Added: a transom of six turned balusters over two shutter leaves, each with two raised panels in a bead. "
             "Leaves are their own layers. The cut ends behind the pilasters and cornice.")
    return about, tags("window", ["carved window", "wooden window", "shutter window", "colonial window", "window with shutters"], "opening", {"Wood": wood, "Wood_leaf_l": wood, "Wood_leaf_r": wood},
                       parts=parts, cut={"shape": "rect", "at": [0, .13, 0], "size": [1.16, 1.53]}, **TOWN), [L("Wood", frame, .55), L("Wood_leaf_l", leaf(-1), .55), L("Wood_leaf_r", leaf(1), .55)]


@design("architecture/fences/railing_scroll_iron")
def railing_scroll_iron():
    r = .017; iron = IRON
    def curl(n, cx, cy, rr, a0, hand, lead=(), turns=1.25): return xy(n, sp(cx, cy, rr, turns, a0, hand, r, lead=lead, t1=r*.95, core=.22), 0, iron)
    fr = [bx("top", -1, 1, 1.155, 1.215, -.035, .035, iron), bx("top_bead", -1, 1, 1.20, 1.235, -.048, .048, IRON_L, .1), bx("bottom", -1, 1, .075, .125, -.028, .028, iron),
          grp("ends", [bx("half", .968, 1.0, 0, 1.18, -.028, .028, iron)], mirror="x"),
          grp("posts", [bx("bar", -.027, .027, 0, 1.18, -.027, .027, iron), bx("collar", -.04, .04, .595, .655, -.04, .04, IRON_L, .2)], repeat=lin(3, 1, 1, .5, 0, 0))]
    def lyre(n, x, m):
        pts = lambda p: [(x_*m, y_) for x_, y_ in p]
        def c_(nm, cx, cy, a0, lead=()):
            p = sp(cx, cy, .14, 1.5, a0, -1, r, lead=lead, t1=r*.95, core=.2)
            return xy(nm, [(x_*m, y_, t) for x_, y_, t in p], 0, iron)
        return grp(n, [c_("top", .04, .995, 180, lead=[(.10, .265), (.099, .35), (.09, .46), (.045, .56), (-.01, .65), (-.07, .74), (-.098, .85)]),
                       c_("low", -.04, .265, 0),
                       bx("tie", -.25, .25, .635, .665, -.016, .016, iron), bx("clip", -.04, .04, .615, .685, -.03, .03, IRON_L, .2)], at=[x, 0, 0])
    def curls(n, x):
        h = [curl("a", .095, .72, .078, 180, -1, lead=[(.02, .62)]), curl("b", .095, .53, .078, 180, 1, lead=[(.02, .63)]),
             curl("top", .12, 1.04, .09, 180, -1, lead=[(.02, .93)]), curl("bot", .12, .235, .09, 180, 1, lead=[(.02, .345)]),
             bx("t", .195, .25, .70, .73, -.016, .016, iron), bx("u", .195, .25, .52, .55, -.016, .016, iron)]
        return grp(n, [bx("stem", -.022, .022, .1, 1.18, -.022, .022, iron), bx("knot", -.045, .045, .59, .66, -.035, .035, IRON_L, .3), grp("half", h, mirror="x")], at=[x, 0, 0])
    bays = [curls("bay0", -.75), lyre("bay1", -.25, 1), lyre("bay2", .25, -1), curls("bay3", .75)]
    about = ("Mass: a top rail with a bead, a bottom rail, posts every half metre with half posts at the ends, so copies 2 m apart join. Added: two middle bays with a large S scroll each, mirrored, and two bays of small C scrolls round a middle stem, "
             "all joined to rails or bars.")
    return about, tags("railing", ["iron railing", "scrolled railing", "balcony railing", "wrought iron fence", "fence"], "ground", {"Iron": IR}, **TOWN), [L("Iron", fr+bays, .45, .8)]


@design("architecture/windows/grille_iron_flowers")
def grille_iron_flowers():
    iron = IRON
    xs = [r4(-.54+.18*i) for i in range(7)]
    k = []
    for i, x in enumerate(xs):
        k += [bx(f"bar{i}", x-.019, x+.019, .09, 1.43, -.019, .019, iron, .15),
              grp(f"spear{i}", [ball("bulb", [0, 1.44, 0], [.058, .05, .058], IRON_L), trap("head", .092, .006, 1.455, 1.60, .036, iron), ball("foot", [0, 1.45, 0], [.07, .026, .05], iron)], at=[x, 0, 0]),
              grp(f"tip{i}", [ball("bulb", [0, .10, 0], [.055, .05, .055], IRON_L), trap("head", .006, .066, 0, .095, .032, iron)], at=[x, 0, 0])]
    for j, y in enumerate((1.30, .76, .22)):
        k.append(bx(f"rail{j}", -.60, .60, y-.024, y+.024, -.016, .016, iron))
        k.append(grp(f"collars{j}", [box("c", [0, y, 0], [.062, .07, .055], IRON_L, round=.25, repeat=lin(7, 1, 1, .18, 0, 0))]))
    for x in (-.36, 0, .36):
        k.append(grp(f"flower{x}", [cyl("back", [0, 0, 0], .06, .04, iron, axis="z"),
                                    grp("petals", [ball("p", [0, 0, 0], [.058, .058, .045], IRON_L)], repeat=rad(8, .072, "z")),
                                    ball("boss", [0, 0, .028], [.062, .062, .05], iron), ball("boss_back", [0, 0, -.028], [.062, .062, .05], iron)], at=[x, .76, .02], size=1.22))
    about = "Mass: seven square bars with spear heads above and small points below, three flat rails with collars at every crossing. Added: three eight petalled flowers on the middle rail."
    return about, tags("grille", ["window grille", "window bars", "iron bars", "iron grate", "security grille"], "wall", {"Iron": IR}, **TOWN), [L("Iron", k, .45, .8)]


@design("architecture/../props/lighting/lantern_street_bracket")
def lantern_street_bracket():
    iron = IRON; r = .02
    def s(n, pts, rr=r): return zy(n, [(z, y, rr) for z, y in pts], 0, iron)
    def cu(n, cz, cy, rr, a0, hand, lead=(), turns=1.3, t=r): return zy(n, sp(cz, cy, rr, turns, a0, hand, t, lead=lead, t1=t*.85, core=.2), 0, iron)
    br = [bx("plate", -.045, .045, .30, 1.36, 0, .03, iron), bx("strip", -.022, .022, .22, 1.44, .015, .05, IRON_L, .2),
          ball("plate_top", [0, 1.45, .033], [.06, .06, .06], iron), ball("plate_low", [0, .215, .033], [.06, .06, .06], iron),
          grp("bolts", [ball("b", [0, y, .05], [.045, .045, .04], IRON_L) for y in (.42, 1.02, 1.30)]),
          bx("arm", -.022, .022, 1.185, 1.23, .02, .94, iron),
          cu("end", .96, 1.305, .085, 270, 1, lead=[(.90, 1.212)]),
          cu("brace_top", .33, 1.075, .095, 90, -1, lead=[(.06, .62), (.075, .86), (.17, 1.09)], turns=1.35),
          cu("brace_low", .13, .52, .085, 180, 1, lead=[(.06, .70), (.045, .60)]),
          cu("stay", .43, 1.10, .075, 90, 1, lead=[(.10, .76), (.27, .83), (.46, .95), (.50, 1.08)], turns=.9)]
    z = .76
    def hexa(n, y, d, h, c, **k): return S("polygon", n, [0, y, z], [d, h, d], c, points=6, **k)
    lamp = [zy("hook", [(z, y, .014) for y in (1.20, 1.12, 1.06)], 0, iron), ball("ring", [0, 1.10, z], [.075, .085, .05], IRON_L), ball("knop", [0, 1.04, z], [.06, .06, .06], iron),
            lathe("cap", [0, .955, z], [[0, -.02], [.075, -.015], [.07, .01], [.04, .025], [.035, .065], [.015, .08], [0, .082]], iron),
            hexa("roof", .885, .46, .13, iron, cone=.72), hexa("eave", .815, .50, .035, IRON_L), hexa("eave_low", .785, .44, .035, iron),
            hexa("floor", .355, .29, .045, iron), hexa("floor_low", .315, .22, .045, IRON_L, cone=.0),
            lathe("drop", [0, .245, z], [[0, -.05], [.03, -.035], [.018, -.015], [.045, .005], [.075, .045], [.05, .07], [0, .075]], iron),
            cyl("burner", [0, .40, z], .045, .06, IRON_L), cyl("wick", [0, .445, z], .014, .05, iron)]
    for i in range(6):
        a = math.radians(60*i)
        lamp.append(rod(f"rib{i}", [.195*math.cos(a), .79, z+.195*math.sin(a)], [.130*math.cos(a), .36, z+.130*math.sin(a)], .017, iron))
        lamp.append(ball(f"knob{i}", R([.235*math.cos(a), .84, z+.235*math.sin(a)]), [.045, .06, .045], iron))
    side = lambda a, **k: grp(f"side{a}", [trap("t", .225, .338, .355, .795, 1.0, "#bcc7c4")], rotate=[0, a, 0], **k)
    glass = [grp("pane", [side(30), side(90, mode="intersect"), side(150, mode="intersect")], at=[0, 0, z])]
    about = ("Mass: a wall plate with a flat arm ending in an upward curl, braced by scrolls, carrying a hanging six sided lantern: ringed hook, pointed cap, broad eave, tapering glass between six ribs, floor plates and a drop. "
             "A burner and wick inside with the flame socket.")
    return about, tags("lantern", ["street lamp", "wall lantern", "hanging lantern", "bracket lamp", "street light"], "wall",
                       {"Iron": IR, "Glass": M("glass", hollow=True)}, sockets={"flame": {"for": "fire", "at": [0, .47, z], "size": .05}}, **TOWN), \
        [L("Iron", br+lamp, .45, .8), L("Glass", glass, .12)]


@design("architecture/../props/hardware/handle_iron_plate")
def handle_iron_plate():
    iron = "#5b5b5f"
    def plate(n, x, y0, y1, w):
        k = [bx("body", x-w/2, x+w/2, y0+.035, y1-.035, 0, .016, iron, .02)]
        for j, (y, s) in enumerate(((y1-.035, 1), (y0+.035, -1))):
            k += [ball(f"lobe{j}", R([x-w*.36, y, .008]), R([w*.55, w*.55, .018]), iron), ball(f"lobe{j}b", R([x+w*.36, y, .008]), R([w*.55, w*.55, .018]), iron),
                  box(f"point{j}", R([x, y+s*.012, .008]), R([w*.56, w*.56, .016]), iron, rotate=[0, 0, 45])]
            k += [cyl(f"notch{j}{i}", R([x+i*w*.62, y-s*w*.36, .008]), w*.19, .05, iron, axis="z", mode="sub") for i in (-1, 1)]
        return grp(n, k)
    main = [plate("back", 0, 0, .42, .095), plate("keeper", .175, .075, .335, .072)]
    main += [grp("keyhole", [cyl("o", [0, .115, .008], .016, .06, iron, axis="z"), trap("slot", .026, .012, .068, .112, .06, iron, z=.008)], mode="sub"),
             cyl("rose", [0, .245, .022], .040, .018, IRON_L, axis="z", round=.3), bx("staple", .16, .19, .222, .268, .012, .043, IRON_L, .2)]
    main += [ball(f"rivet{i}", R([x, y, .017]), [.022, .022, .018], IRON_L) for i, (x, y) in enumerate([(0, .385), (-.03, .345), (.03, .345), (-.03, .058), (.03, .058), (0, .028), (.175, .295), (.175, .115)])]
    lever = [cyl("spindle", [0, .245, .038], .024, .045, IRON_L, axis="z", round=.2), ball("hub", [0, .245, .062], [.054, .054, .028], iron), cyl("pin", [0, .245, .074], .012, .016, IRON_L, axis="z", round=.3),
             bx("bar", 0, .235, .229, .261, .040, .060, iron, .25), bx("bar_step", .085, .105, .224, .266, .037, .063, IRON_L, .2),
             box("tip", [.237, .245, .050], [.042, .042, .020], iron, rotate=[0, 0, 45]), ball("tip_rivet", [.237, .245, .062], [.018, .018, .012], IRON_L)]
    parts = {"lever": {"layers": ["Iron_lever"], "joint": "hinge", "pivot": [0, .245, .04], "axis": [0, 0, 1]}}
    about = "Mass: a tall back plate with trefoil ends, rivets and a keyhole, and a smaller keeper plate beside it. Added: a lever on a round rose reaching across to the keeper and ending in a diamond point."
    return about, tags("handle", ["door handle", "door latch", "lock plate", "lever handle", "iron handle"], "wall", {"Iron": IR, "Iron_lever": IR}, parts=parts, **TOWN), \
        [L("Iron", main, .45, .8), L("Iron_lever", lever, .4, .8)]


@design("architecture/floors/tile_border_blue")
def tile_border_blue():
    WH, BL, BL_D, GR = "#e9e2cc", "#2f4f8f", "#27427a", "#b9ae96"
    k = [bx("bed", -.4, .4, 0, .022, -.162, .162, GR)]
    def on(n, pts, c=BL, h=.04): return grp(n, pts)
    for i, x in enumerate((-.3, -.1, .1, .3)):
        t = [bx("tile", -.097, .097, .01, .035, -.097, .097, WH, .02)]
        t += [bx("strip_f", -.097, .097, .01, .035, .103, .162, BL if i % 2 else BL_D, .02), bx("strip_b", -.097, .097, .01, .035, -.162, -.103, BL_D if i % 2 else BL, .02)]
        t.append(grp("petals", [ball("p", [0, .033, .037], [.030, .012, .060], BL)], repeat=rad(4, .0)) if False else
                 grp("petals", [ball(f"p{a}", R([.038*math.sin(math.radians(a)), .034, .038*math.cos(math.radians(a))]), [.030, .012, .062], BL, rotate=[0, a, 0]) for a in (0, 90, 180, 270)]))
        t.append(grp("buds", [ball(f"b{a}", R([.035*math.sin(math.radians(a)), .034, .035*math.cos(math.radians(a))]), [.015, .012, .042], BL_D, rotate=[0, a, 0]) for a in (45, 135, 225, 315)]))
        t.append(ball("eye", [0, .037, 0], [.022, .012, .022], WH))
        frame = []
        for j, a in enumerate((45, 135, 225, 315)):
            frame.append(grp(f"edge{j}", [bx("bar", -.062, .062, .030, .039, .079, .091, BL),
                                          ball("tooth_l", [-.03, .034, .077], [.022, .010, .022], BL), ball("tooth_r", [.03, .034, .077], [.022, .010, .022], BL)], rotate=[0, a+45, 0]))
            frame.append(box(f"corner{j}", R([.083*math.sin(math.radians(a))*1.414*.99, .034, .083*math.cos(math.radians(a))*1.414*.99]), [.030, .012, .030], BL, rotate=[0, 45, 0]))
        k.append(grp(f"unit{i}", t+frame, at=[x, 0, 0]))
    about = "Mass: a flat border of four square tiles with a narrow blue tile above and below each, on a mortar bed, ending flat so that copies 0.8 m apart continue. Added: a raised four petal blue flower with buds, a toothed frame and corner diamonds on each."
    return about, tags("tile", ["border tiles", "blue tiles", "talavera tiles", "floor tiles", "painted tiles", "azulejo"], "ground", {"Tile": M("ceramic", finish=["glazed"])}, **TOWN), [L("Tile", k, .28)]


@design("architecture/walls/block_pierced_clay")
def block_pierced_clay():
    C, C2 = "#b9694a", "#c57654"; d = .065; h = .5
    rings = []
    for i, x in enumerate((-.75, -.25, .25, .75)):
        for j, y in enumerate((-.25, .25, .75, 1.25)):
            if i in (0, 3) and j in (0, 3): continue
            rings.append(grp(f"ring{i}{j}", [cyl("o", [0, 0, 0], .354+.021, 2*d, C, axis="z"), cyl("i", [0, 0, 0], .354-.021, 2*d+.1, C, axis="z", mode="sub")], at=[x, y, 0]))
    lattice = grp("lattice", rings+[bx("clip", -.5, .5, 0, 1.0, -1, 1, C, mode="intersect")])
    bars = [bx("mid_v", -.019, .019, 0, 1.0, -d, d, C2), bx("mid_h", -.5, .5, .481, .519, -d, d, C2),
            grp("sides", [bx("s", .472, .5, 0, 1.0, -d-.008, d+.008, C2)], mirror="x"), bx("foot", -.5, .5, 0, .028, -d-.008, d+.008, C2), bx("head", -.5, .5, .972, 1.0, -d-.008, d+.008, C2)]
    about = "Mass: a square screen of fired clay, pierced: overlapping rings on a half metre grid leaving pointed petals and four cornered stars, with a middle cross and a flat frame. Ends flat and square: copies 1 m apart continue the pattern."
    return about, tags("screen", ["breeze block", "pierced wall", "lattice wall", "clay screen", "vent block"], "ground", {"Clay": M("terracotta")}, sockets=walls(.5), **TOWN), [L("Clay", [lattice]+bars, .8)]


@design("architecture/roofs/finial_clay_ridge")
def finial_clay_ridge():
    C, D, Lt = "#b96a47", "#94502f", "#c87e58"
    k = []
    for s in (-1, 1):
        a = math.degrees(math.atan2(.30, .50))
        k.append(grp(f"slope{s}", [bx("bed", -.02, .60, -.10, -.012, -.17, .17, D, .06),
                                   cyl("roll_f", [.29, .0, .125], .058, .62, C, axis="x"), cyl("roll_m", [.28, .025, 0], .062, .58, Lt, axis="x"), cyl("roll_b", [.29, .0, -.125], .058, .62, C, axis="x"),
                                   grp("lips", [cyl("lip", [.575, .0, z], .068, .045, C, axis="x", round=.15) for z in (-.125, .125)]),
                                   grp("bores", [cyl("bore", [.60, .0, z], .034, .08, D, axis="x", mode="sub") for z in (-.125, .125)])],
                     at=[0, .40, 0], rotate=[0, 0, r4(-a)]) if s > 0 else
                 grp(f"slope{s}", [bx("bed", -.60, .02, -.10, -.012, -.17, .17, D, .06),
                                   cyl("roll_f", [-.29, .0, .125], .058, .62, C, axis="x"), cyl("roll_m", [-.28, .025, 0], .062, .58, Lt, axis="x"), cyl("roll_b", [-.29, .0, -.125], .058, .62, C, axis="x"),
                                   grp("lips", [cyl("lip", [-.575, .0, z], .068, .045, C, axis="x", round=.15) for z in (-.125, .125)]),
                                   grp("bores", [cyl("bore", [-.60, .0, z], .034, .08, D, axis="x", mode="sub") for z in (-.125, .125)])],
                     at=[0, .40, 0], rotate=[0, 0, r4(a)]))
    k += [cyl("saddle", [0, .385, 0], .15, .36, C, axis="z", round=.1), cyl("disc_rim", [0, .375, .19], .135, .06, Lt, axis="z", round=.3),
          cyl("disc_sink", [0, .375, .23], .098, .045, D, axis="z", mode="sub"),
          cyl("disc_face", [0, .375, .197], .07, .035, C, axis="z", round=.3), ball("disc_boss", [0, .375, .215], [.05, .05, .045], Lt),
          grp("beads", [ball("b", [0, 0, 0], [.03, .03, .03], Lt)], at=[0, .375, .208], repeat=rad(10, .075, "z"))]
    prof = [[0, .42], [.13, .44], [.16, .52], [.15, .58], [.11, .625], [.065, .65], [.06, .675], [.095, .69], [.095, .715], [.06, .73], [.07, .76], [.105, .79], [.115, .82], [.08, .835],
            [.095, .86], [.11, .91], [.10, .97], [.07, 1.03], [.035, 1.08], [0, 1.10]]
    k.append(lathe("finial", [0, 0, 0], prof, C))
    k.append(grp("petals", [grp("one", [ball("p", [0, 0, 0], [.075, .15, .04], Lt)], at=[0, .80, .128], rotate=[20, 0, 0])], repeat=rad(10, 0)) if False else
             grp("petals", [grp(f"p{i}", [ball("p", [0, .80, .122], [.082, .15, .045], Lt, rotate=[18, 0, 0])], rotate=[0, 36*i, 0]) for i in range(10)]))
    about = ("Mass: the end of a tiled ridge: two short slopes of round tiles falling left and right from a saddle with a round stamped end disc, and over it a turned finial: a full belly, rings, a cup of petals and a pointed bud.")
    return about, tags("finial", ["roof finial", "ridge ornament", "roof ornament", "clay finial", "roof cap"], "roof", {"Clay": M("terracotta", hollow=True)}, **TOWN), [L("Clay", [grp("all", k, at=[0, 0, 0])], .75)]


# ================================================================ PART 2
from sdfkit import almond
from he18 import thatch, THA, THD
SC, SCL, SCD, SJ = "#aaa390", "#bfb8a3", "#8b8473", "#69645a"
TN = ["#a8a18f", "#9d9685", "#b2ab98", "#948e7f"]
LIME = M("limestone", finish=["carved"])

def heights(y0, y1, h, rng):
    n = max(1, round((y1-y0)/h)); hs = [rng.uniform(.85, 1.2) for _ in range(n)]; k = (y1-y0)/sum(hs); ys = [y0]
    for v in hs: ys.append(ys[-1]+v*k)
    return ys
def masonry(n, x0, x1, y0, y1, th, seed, h=.36, wmin=.4, wmax=.75, rd=.22, gap=.022, core=True, **k):
    """Coursed pillowed blocks along x, centred on z = 0, ends flush."""
    rng = random.Random(seed); ys = heights(y0, y1, h, rng); kids = []
    if core: kids.append(bx("core", x0+.02, x1-.02, y0, y1-.02, -th/2+.05, th/2-.05, SJ))
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        x = x0; j = 0
        while x < x1-1e-6:
            w = rng.uniform(wmin, wmax)
            if x1-x-w < wmin*.7: w = x1-x
            kids.append(bx(f"{n}{i}_{j}", x+gap/2, x+w-gap/2, a+gap/2, b-gap/2, -th/2, th/2, rng.choice(TN), rd)); x += w; j += 1
    return grp(n, kids, **k)
def turned_(n, a, kids, at=(0, 0, 0), **k): return grp(n, kids, at=at, rotate=[0, a, 0], **k)
def paving(n, x0, x1, z0, z1, y0, y1, nx, nz, seed, gap=.03):
    """One slab with the joints cut into its top and edges, staggered by row."""
    wx = (x1-x0)/nx; wz = (z1-z0)/nz; rng = random.Random(seed)
    cut = [box(f"gx{j}", R([(x0+x1)/2, y1, z0+wz*j]), R([x1-x0+.1, .08, gap]), SJ, mode="sub") for j in range(1, nz)]
    cut += [box(f"gz{j}_{i}", R([x0+wx*(i+(.5 if j % 2 else 0)), y1-.06, z0+wz*(j+.5)]), R([gap, .2, wz]), SJ, mode="sub") for j in range(nz) for i in range(1, nx) if j in (0, nz-1) or (i+j) % 2 == 0]
    return grp(n, [bx("slab", x0, x1, y0, y1, z0, z1, rng.choice(TN[:3]), .03)]+cut)


def quatre(n, half, z0, z1, c, shrink=0.0, **k):
    """The kit's medallion outline: a square with a round lobe on each side, standing in x-y, centred on 0."""
    a = .675*half-shrink; off = .55*half; r = .45*half-shrink
    zc, d = (z0+z1)/2, z1-z0
    return grp(n, [box("sq", [0, 0, zc], R([2*a, 2*a, d]), c)]+[cyl(f"lobe{i}", R([x*off, y*off, zc]), r, d, c, axis="z") for i, (x, y) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1)))], **k)
def leafset(n, ang, inner, ln, w, z, c, d, side=True, rib=None):
    """A pointed leaf pointing out at angle ang (0 = up), with a curled side leaf each way."""
    m = inner+ln/2
    k = [almond("main", [0, m, z], w, ln/2, d, c)]
    if side:
        k += [grp("side", [almond("s", [0, 0, 0], w*.55, ln*.27, d, c)], at=R([w*.95, inner+ln*.36, z]), rotate=[0, 0, -38], mirror="x"),
              grp("curl", [almond("s", [0, 0, 0], w*.4, ln*.18, d, c)], at=R([w*.85, inner+ln*.12, z]), rotate=[0, 0, -72], mirror="x")]
    if rib: k.append(box("rib", R([0, m, z+d/2]), R([.014, ln*.72, .016]), rib, mode="sub"))
    return grp(n, k, rotate=[0, 0, -ang])


@design("architecture/carvings/medallion_tile")
def medallion_tile():
    BL, BL2, WH = "#3c62ab", "#5a82c6", "#eee8d4"; h = .40
    k = [quatre("rim", h, -.03, .03, BL), quatre("field", h, -.02, .045, WH, .035), quatre("line", h, -.02, .050, BL, .065), quatre("field2", h, -.02, .055, WH, .082)]
    k += [leafset(f"long{a}", a, .075, .235, .048, .057, BL, .03, rib=BL2) for a in (0, 90, 180, 270)]
    k += [leafset(f"short{a}", a, .075, .185, .038, .054, BL2, .026, side=True) for a in (45, 135, 225, 315)]
    k += [cyl("hub", [0, 0, .062], .105, .035, BL, axis="z", round=.2), cyl("ring", [0, 0, .075], .076, .03, WH, axis="z", round=.2), cyl("eye", [0, 0, .085], .052, .03, BL, axis="z", round=.3),
          grp("dots", [ball("d", [0, 0, 0], [.022, .022, .02], WH)], at=[0, 0, .1], repeat=rad(8, .033, "z")), ball("pip", [0, 0, .102], [.034, .034, .026], BL2)]
    about = "Mass: a flat quatrefoil tile panel, square with a round lobe on each side. Added: a blue border and inner line on white, a raised star flower of four long and four short pointed leaves round a ringed boss."
    return about, tags("medallion", ["tile medallion", "talavera plaque", "quatrefoil tile", "wall tile", "azulejo"], "wall", {"Tile": M("ceramic", finish=["glazed"])}, **TOWN), [L("Tile", [grp("all", k, at=[0, h, 0])], .28)]


@design("architecture/carvings/window_quatrefoil")
def window_quatrefoil():
    h = .50
    k = [quatre("back", h, -.06, .02, SCD), grp("rim", [quatre("o", h, .0, .10, SCL), quatre("i", h, -.1, .2, SCL, .045, mode="sub")]),
         grp("rim2", [quatre("o", h, .0, .065, SC, .07), quatre("i", h, -.1, .2, SC, .10, mode="sub")])]
    k += [leafset(f"long{a}", a, .09, .28, .058, .03, SCL, .08, rib=SCD) for a in (0, 90, 180, 270)]
    k += [leafset(f"short{a}", a, .09, .22, .046, .025, SCL, .065, rib=SCD) for a in (45, 135, 225, 315)]
    k += [cyl("collar", [0, 0, .06], .13, .06, SC, axis="z", round=.25), cyl("collar2", [0, 0, .085], .105, .05, SCL, axis="z", round=.3), ball("dome", [0, 0, .095], [.15, .15, .14], SCL)]
    k += [box("chip", [.47, .20, .1], [.07, .07, .09], SCD, mode="sub", rotate=[35, 20, 45]), spl("crack", [(x, y, .02, .01) for x, y in ((-.19, -.33), (-.15, -.27), (-.17, -.21), (-.13, -.17))], SCD, mode="sub")]
    about = "Mass: a stone plaque, square with a round lobe on each side, with a double raised moulding. Added: a flower of four long and four short ribbed leaves round a collared dome."
    return about, tags("rosette", ["quatrefoil", "stone rosette", "flower carving", "wall medallion", "stone flower"], "wall", {"Stone": LIME}, **RUINS), [L("Stone", [grp("all", k, at=[0, h, 0])], .85)]


@design("architecture/carvings/niche_shell")
def niche_shell():
    spring = .86; ow = .25; outer = .37
    def arc(n, ro, ri, z0, z1, c):
        return grp(n, [cyl("o", R([0, spring, (z0+z1)/2]), ro, z1-z0, c, axis="z", round=.06), cyl("i", R([0, spring, (z0+z1)/2]), ri, 1, c, axis="z", mode="sub"),
                       bx("low", -1, 1, spring-1, spring, -1, 1, c, mode="sub")])
    k = [bx("back", -.33, .33, .36, spring, -.02, .05, SC), cyl("tymp", [0, spring, .015], .33, .07, SC, axis="z"),
         arc("arch", outer, ow+.02, -.02, .23, SCL), arc("arch_lip", outer+.012, outer-.035, .15, .26, SC), arc("arch_in", ow+.06, ow+.02, .15, .255, SCL),
         grp("jambs", [bx("jamb", ow, .35, .40, spring-.06, -.02, .22, SCL, .02), grp("panel", [bx("p", .28, .32, .46, .73, .205, .3, SCD)], mode="sub"),
                       bx("impost", ow-.015, .385, spring-.065, spring-.02, -.02, .27, SC, .1), bx("impost_top", ow-.025, .40, spring-.025, spring+.015, -.02, .29, SCL, .15),
                       bx("foot", ow-.01, .37, .40, .45, -.02, .245, SC, .15)], mirror="x")]
    ribs = []
    for i in range(9):
        a = -80+20*i; s_, c_ = math.sin(math.radians(a)), math.cos(math.radians(a))
        ribs += [grp(f"flute{i}", [ball("f", [0, .14, 0], [.075, .215, .085], SCL), ball("scallop", [0, .228, .0], [.082, .07, .095], SCL)], at=R([0, spring+.015, .10]), rotate=[0, 0, -a])]
    ribs += [cyl("hinge", [0, spring+.015, .13], .062, .08, SCL, axis="z", round=.4), bx("under", -.3, .3, spring-.02, spring+.02, -.02, .20, SC, .1)]
    half = lambda n, y0, y1, r, c, rd=.1: grp(n, [cyl("d", R([0, (y0+y1)/2, .04]), r, y1-y0, c, round=rd), bx("cut", -1, 1, y0-1, y1+1, -1, -.02, c, mode="sub")])
    bowl = [[0, .06], [.05, .075], [.09, .11], [.17, .15], [.26, .21], [.31, .27], [.32, .30], [0, .301]]
    shelf = [half("shelf", .34, .41, .385, SCL, .25), half("shelf_low", .30, .345, .35, SC, .2),
             grp("corbel", [lathe("bowl", [0, 0, .02], bowl, SC), grp("gadroons", [ball("g", [0, 0, 0], [.055, .20, .06], SCL, rotate=[0, 0, 0])], at=[0, .2, .02]) if False else
                            grp("gadroons", [grp(f"g{i}", [ball("g", [0, .205, .205], [.066, .185, .055], SCL, rotate=[42, 0, 0])], at=[0, 0, .02], rotate=[0, -80+32*i, 0]) for i in range(6)]),
                            bx("cut", -1, 1, -1, 1, -1, -.02, SC, mode="sub")]),
             ball("knop", [0, .055, .05], [.11, .11, .11], SCL), ball("knop_low", [0, .015, .05], [.05, .05, .05], SC)]
    about = "Mass: a shallow wall niche: back panel, two pilasters with sunk panels and imposts under a round arch of three mouldings. Added: a scallop shell hood of nine flutes, a half round sill and a gadrooned corbel with a drop."
    return about, tags("niche", ["shell niche", "wall niche", "statue niche", "shrine niche", "alcove"], "wall", {"Stone": LIME}, **RUINS), [L("Stone", k+ribs+shelf, .85)]


@design("architecture/fences/balustrade_stone_la")
def balustrade_stone_la():
    vase = [[0, .235], [.085, .236], [.085, .255], [.05, .275], [.06, .29], [.055, .305], [.072, .33], [.098, .37], [.108, .41], [.10, .45], [.075, .50], [.052, .56], [.042, .64], [.043, .70], [.05, .74],
            [.072, .76], [.072, .78], [.05, .795], [.06, .815], [.085, .83], [.085, .85], [0, .851]]
    k = [bx("base", -1, 1, 0, .10, -.17, .17, SC), bx("base_top", -1, 1, .095, .15, -.14, .14, SCL), bx("rail_bed", -1, 1, .945, .985, -.12, .12, SC), bx("rail", -1, 1, .98, 1.07, -.16, .16, SCL), bx("rail_lip", -1, 1, 1.065, 1.10, -.135, .135, SC)]
    for i, x in enumerate((-.8, -.4, 0, .4, .8)):
        k += [bx(f"die{i}", x-.11, x+.11, .145, .245, -.11, .11, SC, .06), lathe(f"vase{i}", [x, 0, 0], vase, SCL), bx(f"cap{i}", x-.105, x+.105, .845, .95, -.105, .105, SC, .06)]
    k += [box("chip1", [.57, .10, .17], [.07, .07, .07], SCD, mode="sub", rotate=[40, 45, 10]), box("chip2", [-.62, 1.095, .16], [.08, .08, .08], SCD, mode="sub", rotate=[45, 30, 40]),
          box("joint", [-.2, 1.04, 0], [.012, .14, .5], SJ, mode="seam", blend=.012, chamfer=True), box("joint2", [.6, .07, 0], [.012, .18, .5], SJ, mode="seam", blend=.012, chamfer=True)]
    about = "Mass: a stepped base rail, five turned vase balusters between square blocks at .4 m, and a moulded top rail. Ends flat and square with half a space, so copies 2 m apart continue."
    return about, tags("balustrade", ["stone balustrade", "stone railing", "balcony rail", "banister", "parapet"], "ground", {"Stone": LIME}, **TOWN), [L("Stone", k, .85)]


@design("architecture/walls/parapet_curved")
def parapet_curved():
    PL, PC, PD = "#cfc5ac", "#e0d8c2", "#a89c80"; d = .15
    def concave(n, grow, z, c, **k):
        return grp(n, [bx("q", .66-grow, 1.16+grow, .60, .98+grow, -z, z, c), S("cylinder", "cut", [1.16+grow, .98+grow, 0], [1.0, 1.0, .72], c, axis="z", mode="sub")], **k) if False else \
            grp(n, [bx("q", .60, 1.16, .60, .98, -z, z, c), grp("cut", [cyl("e", [0, 0, 0], .5, 1, c, axis="z")], at=[1.16, .98, 0], mode="sub")], **k)
    body = [bx("base", -1.30, 1.30, 0, .66, -d, d, PL), grp("flank", [concave("c", 0, d, PL), bx("sh", 0, .70, .60, .98, -d, d, PL), bx("step", 0, .46, .95, 1.30, -d, d, PL)], mirror="x"),
            bx("neck", -.32, .32, 1.28, 1.42, -d, d, PL), cyl("dome", [0, 1.42, 0], .32, 2*d, PL, axis="z")]
    cz = d+.045
    def cope(n, x0, x1, y0, y1): return bx(n, x0, x1, y0, y1, -cz, cz, PC, .22)
    flank = [cope("low", 1.12, 1.30, .62, .70), cope("sh", .62, .73, .93, 1.02), cope("riser1", .62, .71, .96, 1.02), cope("sh2", .44, .71, .96, 1.035),
             cope("riser2", .40, .49, 1.0, 1.33), cope("top", .29, .49, 1.27, 1.345),
             grp("arc", [cyl("o", [1.16, .98, 0], .52, 2*cz, PC, axis="z", round=.04), cyl("i", [1.16, .98, 0], .44, 1, PC, axis="z", mode="sub"), bx("q", .68, 1.17, .62, .99, -1, 1, PC, mode="intersect")])]
    head = grp("head", [cyl("o", [0, 1.42, 0], .375, 2*cz, PC, axis="z", round=.04), cyl("i", [0, 1.42, 0], .30, 1, PC, axis="z", mode="sub"), bx("up", -1, 1, 1.40, 2.4, -1, 1, PC, mode="intersect")])
    trim = [grp("coping", flank, mirror="x"), head, grp("uprights", [cope("u", .295, .375, 1.28, 1.45)], mirror="x"), bx("plinth", -1.30, 1.30, 0, .09, -d-.02, d+.02, PD)]
    wear = []; rng = random.Random(5)
    for i, (x, y) in enumerate(((-.95, .2), (-.7, .33), (.85, .17), (.62, .36), (1.05, .42), (-.3, .14))):
        wear.append(grp(f"flake{i}", [ball(f"f{j}", R([x+rng.uniform(-.09, .09), y+rng.uniform(-.05, .05), d+.022]), R([rng.uniform(.09, .18), rng.uniform(.05, .10), .06]), PD) for j in range(3)], mode="sub", mirror="z"))
    wear.append(spl("crack", [(x, y, d, .011) for x, y in ((.1, 1.0), (.14, .85), (.09, .74), (.17, .55), (.14, .45))], PD, mode="sub"))
    about = "Mass: a plastered mission gable parapet: a low straight base, concave sweeps up to stepped shoulders and a round crest. Added: a proud coping along the whole outline and a plinth. Cut: flaked plaster and a crack. Ends flat and square."
    return about, tags("parapet", ["mission gable", "curved gable", "espadana", "facade top", "curved wall"], "ground", {"Stone": M("limestone", finish=["painted"])}, sockets=walls(1.3), **TOWN), [L("Stone", body+wear+trim, .9)]


@design("architecture/buildings/temple_warriors_porch")
def temple_warriors_porch():
    k = [paving("floor", -3.1, 3.1, -1.9, 1.9, 0, .34, 10, 6, 3),
         masonry("back", -2.85, 2.85, .33, 3.55, .5, 11, .46, .7, 1.1, at=[0, 0, -1.45]),
         grp("sides", [turned_("t", 90, [masonry("side", -.62, .62, .33, 3.55, .48, 12, .46, .5, .9)], at=[2.6, 0, -.65])], mirror="x")]
    def helix(cx, cz):
        pts = []
        n = 44
        for i in range(n+1):
            t = i/n; a = math.radians(90+360*2.75*t)
            pts.append((cx+.27*math.cos(a), .80+2.35*t, cz+.27*math.sin(a), .185-.055*t))
        return spl("body", pts, SCL)
    for s in (-1, 1):
        cx, cz = 2.25*s, 1.25
        head = [ball("skull", [cx, .80, cz+.34], [.50, .40, .56], SCL), bx("snout", cx-.20, cx+.20, .60, .86, cz+.45, cz+.78, SCL, .3), bx("jaw", cx-.17, cx+.17, .40, .54, cz+.3, cz+.72, SC, .2),
                bx("throat", cx-.15, cx+.15, .40, .68, cz+.2, cz+.46, SC, .1), bx("mouth", cx-.24, cx+.24, .545, .605, cz+.5, cz+.9, SJ, mode="sub"),
                grp("eyes", [ball("eye", [cx+.19, .90, cz+.56], [.13, .13, .13], SCL), ball("pupil", [cx+.215, .90, cz+.615], [.05, .05, .05], SJ),
                             ball("brow", [cx+.17, .99, cz+.54], [.19, .09, .2], SC), ball("nostril", [cx+.08, .81, cz+.77], [.06, .05, .05], SJ)]) ,
                grp("eye2", [ball("eye", [cx-.19, .90, cz+.56], [.13, .13, .13], SCL), ball("pupil", [cx-.215, .90, cz+.615], [.05, .05, .05], SJ),
                             ball("brow", [cx-.17, .99, cz+.54], [.19, .09, .2], SC), ball("nostril", [cx-.08, .81, cz+.77], [.06, .05, .05], SJ)]),
                grp("teeth", [box("fang", [cx+i*.11, .565, cz+.70], [.06, .10, .06], "#cdc6b0", cone=.6, rotate=[180, 0, 0]) for i in (-1, 1)])]
        k += [bx(f"base{s}", cx-.42, cx+.42, .33, .47, cz-.42, cz+.42, SC, .08), cyl(f"shaft{s}", [cx, 1.95, cz], .24, 3.0, SC), helix(cx, cz), grp(f"head{s}", head),
              bx(f"cap{s}", cx-.40, cx+.40, 3.30, 3.56, cz-.40, cz+.40, SCL, .08)]
    mid = [bx("mbase", -.34, .34, .33, .55, .91, 1.59, SC, .08), bx("mshaft", -.23, .23, .55, 3.25, 1.02, 1.48, SCL, .03), bx("mcap", -.34, .34, 3.24, 3.40, .91, 1.59, SC, .1), bx("mcap2", -.40, .40, 3.39, 3.56, .85, 1.65, SCL, .05),
           grp("carve", [bx("sunk", -.14, .14, .75, 3.05, 1.45, 1.6, SCD)], mode="sub"),
           grp("relief", [grp(f"r{i}", [cyl("d", [0, y, 1.45], .10, .05, SCL, axis="z", round=.2), box("sq", [0, y+.21, 1.45], [.15, .15, .05], SCL, rotate=[0, 0, 45])]) for i, y in enumerate((.93, 1.35, 1.77, 2.19, 2.61))])]
    top = [bx("architrave", -2.95, 2.95, 3.55, 3.75, -1.72, 1.68, SC, .02), bx("frieze", -2.85, 2.85, 3.74, 4.22, -1.62, 1.58, SCD), bx("cornice", -3.05, 3.05, 4.20, 4.36, -1.80, 1.78, SCL, .08),
           paving("roof", -2.98, 2.98, -1.74, 1.72, 4.34, 4.52, 9, 5, 9)]
    def glyph(i, x):
        kind = i % 3
        g = [bx("tab", -.19, .19, -.17, .17, 0, .07, SCL, .1)]
        if kind == 0: g += [cyl("ring", [0, 0, .07], .10, .05, SC, axis="z", round=.2), cyl("dot", [0, 0, .09], .045, .05, SCL, axis="z", round=.3)]
        elif kind == 1: g += [bx("s1", -.13, .13, .02, .11, .05, .10, SC, .2), bx("s2", -.13, -.04, -.11, .02, .05, .10, SC, .2), bx("s3", .04, .13, -.11, -.03, .05, .10, SC, .2)]
        else: g += [box("d", [0, 0, .07], [.17, .17, .05], SC, rotate=[0, 0, 45]), ball("b", [0, 0, .095], [.08, .08, .06], SCL)]
        return grp(f"g{i}", g, at=[x, 3.98, 1.57])
    top += [glyph(i, -2.55+.51*i) for i in range(11)]
    top += [turned_(f"end{s}", 90*s, [grp(f"g{i}", [bx("tab", -.19, .19, -.17, .17, 0, .07, SCL, .1), box("d", [0, 0, .07], [.17, .17, .05], SC, rotate=[0, 0, 45])], at=[-1.15+.55*i, 3.98, 0]) for i in range(5)], at=[2.84*s, 0, 0]) for s in (-1, 1)]
    about = ("Mass: a paved platform, a stone back wall with two short returns, and at the front two serpent columns (a thick body coiled round a shaft, the head with open jaws at the foot) and a carved square pillar, "
             "carrying an architrave, a frieze of raised stepped and round emblems, a cornice and a paved flat roof.")
    return about, tags("porch", ["serpent temple", "temple porch", "maya temple", "temple entrance", "colonnade", "aztec temple"], "ground", {"Stone": M("limestone", finish=["carved"])}, **RUINS), [L("Stone", k+mid+top, .85)]


@design("architecture/buildings/court_benches")
def court_benches():
    k = [paving("floor", -2.3, 2.3, -2.3, 2.3, 0, .30, 6, 6, 13)]
    def side(n, seed, x0, x1):
        """One wall with its benches along x, facing +z, back face at z = 0."""
        g = [masonry("wall", x0, x1, .28, 1.95, .42, seed, .42, .6, 1.0, at=[0, 0, .21]), bx("cope", x0, x1, 1.93, 2.12, -.04, .50, SCL, .08),
             bx("band", x0, x1, 1.78, 1.86, .36, .47, SC, .1)]
        for i, x in enumerate((-1.3, -.2, .9, 1.85)):
            g += [bx(f"panel{i}", x-.40, x+.40, .98, 1.72, .38, .47, SCL, .04), grp(f"sunk{i}", [bx("s", x-.30, x+.30, 1.08, 1.62, .435, .55, SCD)], mode="sub")]
            if i % 2: g += [cyl(f"ring{i}", [x, 1.35, .44], .20, .07, SC, axis="z", round=.15), cyl(f"hole{i}", [x, 1.35, .475], .12, .04, SCD, axis="z", mode="sub"), ball(f"boss{i}", [x, 1.35, .44], [.14, .14, .11], SCL)]
            else: g += [box(f"dia{i}", [x, 1.35, .44], [.28, .28, .07], SC, rotate=[0, 0, 45]), box(f"cross{i}", [x, 1.35, .47], [.34, .08, .05], SCL), box(f"cross2{i}", [x, 1.35, .47], [.08, .34, .05], SCL)]
        return grp(n, g)
    k.append(grp("back", [side("b", 21, -2.3, 2.3)], at=[0, 0, -2.3]))
    k.append(turned_("left", 90, [side("l", 22, -2.3, 2.3)], at=[-2.3, 0, 0]))
    def bench(n, x0, x1, z0, z1, y1, seed, m):
        rng = random.Random(seed); w = (x1-x0)/m
        return grp(n, [bx(f"s{i}", x0+w*i+.012, x0+w*(i+1)-.012, .28, y1-.09, z0, z1-.04, rng.choice(TN), .08) for i in range(m)]+[bx(f"t{i}", x0+w*i+.008, x0+w*(i+1)-.008, y1-.11, y1, z0, z1, rng.choice(TN), .15) for i in range(m)])
    k += [bench("bb", -1.88, 2.3, -1.9, -1.28, .66, 31, 6), bench("bl", -1.9, -1.28, -1.3, 2.3, .66, 32, 5),
          bench("seat_b", -.1, .75, -1.9, -1.10, .92, 33, 2), bench("seat_l", -1.9, -1.10, -.1, .75, .92, 34, 2)]
    about = "Mass: the corner of a sunken ball court: a paved floor and two coursed walls meeting at right angles, with stone benches along both and a raised seat in the middle of each. Added: a coping and framed panels carved with rings and stepped crosses."
    return about, tags("court", ["ball court", "stone benches", "temple courtyard", "carved bench", "plaza corner", "ruin corner"], "ground", {"Stone": M("limestone", finish=["carved"])}, **RUINS), [L("Stone", [grp("all", k, size=1.05)], .85)]


@design("architecture/buildings/shrine_stela")
def shrine_stela():
    k = [paving("step0", -2.0, 2.0, -1.75, 1.75, 0, .30, 7, 6, 41), paving("step1", -1.7, 1.7, -1.45, 1.45, .28, .58, 6, 5, 42),
         bx("stair1", -.62, .62, 0, .15, 1.7, 2.25, SC, .08), bx("stair2", -.55, .55, .13, .30, 1.6, 2.0, SCL, .08), bx("stair3", -.55, .55, .28, .44, 1.3, 1.75, SC, .08)]
    def pillar(n, x, z):
        g = [bx("base", -.30, .30, .56, .80, -.30, .30, SC, .08), bx("shaft", -.22, .22, .78, 3.55, -.22, .22, SCL, .03), bx("cap", -.29, .29, 3.52, 3.70, -.29, .29, SC, .08)]
        for a in (0, 90, 180, 270):
            g.append(turned_(f"f{a}", a, [grp("sunk", [bx("s", -.135, .135, .98, 3.35, .185, .3, SCD)], mode="sub"),
                                           grp("vine", [spl("wave", [(.06*math.sin(i*math.pi/2), 1.02+.19*i, .195, .036) for i in range(13)], SCL)]),
                                           grp("knots", [ball("k", [0, y, .19], [.14, .14, .08], SC) for y in (1.21, 1.97, 2.73)])]))
        return grp(n, g, at=[x, 0, z])
    k += [pillar(f"pillar{i}", x, z) for i, (x, z) in enumerate(((-1.25, 1.0), (1.25, 1.0), (-1.25, -1.0), (1.25, -1.0)))]
    stela = [bx("socle", -.68, .68, .56, .86, -1.12, -.55, SC, .08), bx("slab", -.50, .50, .84, 2.95, -.98, -.70, SCL, .03), bx("head", -.60, .60, 2.93, 3.14, -1.02, -.66, SC, .1), bx("crest", -.34, .34, 3.12, 3.34, -.96, -.72, SCL, .15),
             grp("frame", [bx("s", -.36, .36, 1.05, 2.75, -.745, -.6, SCD)], mode="sub"),
             cyl("sun", [0, 2.35, -.74], .25, .08, SC, axis="z", round=.15), cyl("sun_in", [0, 2.35, -.70], .14, .06, SCL, axis="z", round=.2), grp("rays", [box("r", [0, 0, 0], [.07, .07, .06], SC, rotate=[0, 0, 45])], at=[0, 2.35, -.74], repeat=rad(10, .28, "z")),
             bx("bar1", -.28, .28, 1.75, 1.87, -.78, -.70, SC, .2), bx("bar2", -.20, .20, 1.50, 1.62, -.78, -.70, SC, .2), bx("bar3", -.28, .28, 1.22, 1.36, -.78, -.70, SC, .2), grp("dots", [ball("d", [x, 1.99, -.73], [.11, .11, .09], SCL) for x in (-.18, 0, .18)])]
    top = [bx("lintel", -1.60, 1.60, 3.68, 3.92, -1.36, 1.36, SC, .03), bx("band", -1.72, 1.72, 3.90, 4.04, -1.48, 1.48, SCL, .1), bx("frieze", -1.55, 1.55, 4.02, 4.45, -1.31, 1.31, SC, .02),
           bx("cornice", -1.75, 1.75, 4.43, 4.58, -1.51, 1.51, SCL, .1), paving("roof", -1.66, 1.66, -1.42, 1.42, 4.56, 4.72, 6, 5, 43)]
    top += [turned_(f"orn{a}", a, [grp(f"o{i}", [bx("t", -.17, .17, -.14, .14, 0, .07, SCL, .1), box("d", [0, 0, .07], [.15, .15, .05], SCD, rotate=[0, 0, 45]) if i % 2 else cyl("d", [0, 0, .07], .08, .05, SCD, axis="z", round=.2)],
                                        at=[x, 4.24, z]) for i, x in enumerate(xs)]) for a, z, xs in ((0, 1.30, (-1.15, -.575, 0, .575, 1.15)), (180, 1.30, (-1.15, -.575, 0, .575, 1.15)), (90, 1.54, (-.9, -.3, .3, .9)), (270, 1.54, (-.9, -.3, .3, .9)))]
    about = ("Mass: an open shrine: two paved steps with a short front stair, four square carved pillars, a stepped entablature and paved flat roof. Added: a framed stela at the back with a rayed disc, bars and dots; vine carving in sunk panels on every pillar face, emblems round the frieze.")
    return about, tags("shrine", ["temple shrine", "stela shrine", "pillared shrine", "altar pavilion", "maya shrine"], "ground", {"Stone": M("limestone", finish=["carved"])}, **RUINS), [L("Stone", k+stela+top, .85)]


@design("architecture/gates/gate_inca")
def gate_inca():
    GT = ["#a7a195", "#99938a", "#b2ac9e", "#8f8b82"]; rng = random.Random(51); d = .50
    rows = [0, .72, 1.30, 1.84, 2.33, 2.78, 3.16]
    ox = lambda y: 1.08-.34*y/3.16
    blocks = [bx("core", .80, 2.14, .02, 3.14, -d+.14, d-.14, SJ)]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        x0 = ox((a+b)/2); w = 2.2-x0; cut = x0+w*rng.uniform(.4, .62); xs = [x0-.1, cut, 2.2] if i % 3 != 2 else [x0-.1, x0+w*.33, x0+w*.67, 2.2]
        zf = d+.14*(1-(a+b)/2/3.16)
        for j, (u, v) in enumerate(zip(xs, xs[1:])):
            blocks.append(bx(f"b{i}_{j}", u+.012, v-.012, a+.012, b-.012, -zf, zf, rng.choice(GT), .30))
    open_cut = grp("opening", [trap("o", 2.16, 1.48, -.1, 3.16, 2.0, SJ)], mode="sub")
    jambs = grp("jambs", [grp("side", blocks, mirror="x"), open_cut])
    recess = grp("recess", [trap("r", 2.56, 1.90, -.1, 3.16, .22, SJ, z=d+.10), trap("r2", 2.56, 1.90, -.1, 3.16, .22, SJ, z=-d-.10)], mode="sub")
    jambs["children"].append(recess)
    k = [jambs,
         bx("lintel", -1.62, 1.62, 3.14, 3.66, -d-.07, d+.07, "#a7a195", .14), bx("sill", -1.0, 1.0, 0, .07, -d-.04, d+.04, "#8f8b82", .2),
         grp("caps", [bx("cap", 1.60, 2.2, 3.14, 3.40, -d+.02, d-.02, "#99938a", .2)], mirror="x"),
         box("chip", [1.62, 3.66, d+.07], [.18, .16, .18], SJ, mode="sub", rotate=[35, 30, 40]), box("chip2", [-2.2, .72, d+.12], [.16, .16, .16], SJ, mode="sub", rotate=[40, 45, 20])]
    about = ("Mass: two jambs of big pillowed stones, faces battered, the opening narrowing upwards, under one huge stone lintel. Cut: a stepped second frame round the opening on both faces (double jamb), chips. "
             "Outer ends flat and square for walls to join.")
    return about, tags("gate", ["inca gateway", "stone gate", "trapezoid gate", "ruin entrance", "temple gate", "portal"], "ground", {"Stone": M("granite")}, sockets=walls(2.2), **RUINS), [L("Stone", k, .88)]


@design("architecture/buildings/house_inca_thatch")
def house_inca_thatch():
    A = 48; ta = math.tan(math.radians(A)); hw, hd, eave = 2.25, 1.65, 2.95; th = .42; apex = eave+hd*ta
    def wall_(n, x0, x1, seed, **kw): return masonry(n, x0, x1, 0, eave, th, seed, .42, .5, .85, .20, .028, **kw)
    front = grp("front", [wall_("fw", -hw, hw, 61), grp("door_cut", [trap("h", 1.04, .82, -.1, 1.92, 1.0, SJ)], at=[.25, 0, 0], mode="sub"),
                          bx("lintel", -.42, .92, 1.90, 2.16, -th/2-.04, th/2+.04, SCL, .15), bx("sill", -.3, .8, 0, .09, -th/2-.05, th/2+.1, SCD, .2)], at=[0, 0, hd-th/2])
    k = [front, grp("back", [wall_("bw", -hw, hw, 62)], at=[0, 0, -hd+th/2]), bx("inside_shade", -.5, 1.0, .02, 2.05, -hd+th-.02, -hd+th+.012, "#34312b")]
    for s, seed in ((1, 63), (-1, 64)):
        wl = hd-th+.06
        gable = [masonry("gw", -hd, hd, 0, apex+.1, th-.02, seed, .42, .5, .85, .20, .028),
                 grp("shape", [bx("low", -hd, hd, -.1, eave, -1, 1, SJ), trap("tri", 2*hd, .04, eave-.001, apex, 2, SJ)], mode="intersect"),
                 grp("win", [trap("w", .40, .30, 1.35, 1.95, 1.0, SJ)], mode="sub"), bx("wlintel", -.33, .33, 1.93, 2.08, -th/2-.03, th/2+.03, SCL, .2), bx("wsill", -.29, .29, 1.25, 1.36, -th/2-.05, th/2+.05, SCD, .2),
                 grp("loft", [trap("w", .26, .20, 2.90, 3.35, 1.0, SJ)], mode="sub"), bx("llintel", -.23, .23, 3.33, 3.45, -th/2-.03, th/2+.03, SCL, .2)]
        k.append(turned_(f"gable{s}", 90*s, [grp(f"g{s}", gable)], at=[s*(hw-th/2), 0, 0]))
    run = (hd+.24)/math.cos(math.radians(A))
    roof, top = thatch("Thatch", apex+.02, A, run, -hw-.30, hw+.30, .28, 7, .22)
    straw = [turned_("ridge_along_x", 90, roof)]
    rng = random.Random(8)
    fr = []
    ex, ey = run*math.cos(math.radians(A)), apex+.02-run*math.sin(math.radians(A))
    for i in range(27):
        x = -hw-.24+(2*hw+.48)*i/26
        fr.append(box(f"tuft{i}", R([x, ey+rng.uniform(-.02, .06), ex+.09]), R([.15, rng.uniform(.18, .28), .09]), "#b8965a" if i % 2 else "#cba968", cone=.55, rotate=[180-28, 0, rng.uniform(-9, 9)]))
    straw.append(grp("fringe", fr, mirror="z"))
    about = ("Mass: a small house of fitted stones with two steep gables, a thick thatch roof with its ridge along the front. Cut: a trapezoid door with a stone lintel, niche windows in the gables. Added: a ragged straw fringe at both eaves. Empty inside.")
    return about, tags("house", ["inca house", "thatched house", "stone hut", "andean house", "village house", "cottage"], "ground",
                       {"Stone": M("granite", hollow=True), "Thatch": M("thatch", hollow=True)}, **RUINS), [L("Stone", k, .9), L("Thatch", straw, .95)]


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh11/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = (ROOT / TYPES[t].replace("architecture/../", "") / t); c = d / "candidates"; c.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (c / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (c / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{d.relative_to(ROOT).as_posix()}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
