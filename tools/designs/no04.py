"""NO04: Norse small props, hardware, travel gear and kitchen things.
Usage: python tools/designs/no04.py type ...   (writes candidates/c01.json; mail_folded: c03.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from no03 import tags, mat, M, R4, tube, torus, spline, disc, bar, poly

TYPES = {}
def design(path, c=1):
    def f(fn): TYPES[path.split("/")[-1]] = (path, fn, c); return fn
    return f
def path_(n, pts, r, c, **k):
    """A bent cord or rod through pts (x, y, z) of even radius r."""
    return spline(n, [(x, y, z, r) for x, y, z in pts], c, **k)
def arc(n, cx, cy, R, w, t, a0, a1, c, z=0, **k):
    """Flat curved bar (xy plane, thickness t): the ring between R-w/2 and R+w/2 from angle a0 to a1 degrees (CCW), rounded ends."""
    parts = []; span = a1-a0; m = max(1, math.ceil(span/170))
    for i in range(m):
        p, q = a0+span*i/m-(1 if i else 0), a0+span*(i+1)/m
        half = lambda nm, a: grp(nm, [box("half", [0, 2*R+w, 0], [8*R+4*w, 4*R+2*w, t+1], c)], rotate=[0, 0, round(a, 2)], mode="intersect")
        parts.append(grp(f"seg{i}", [cyl("o", [0, 0, 0], R+w/2, t, c, axis="z", round=.08), cyl("i", [0, 0, 0], R-w/2, t+1, c, axis="z", mode="sub"), half("from", p), half("to", q-180)]))
    for j, a in enumerate((a0, a1)):
        parts.append(cyl(f"end{j}", R4([R*math.cos(math.radians(a)), R*math.sin(math.radians(a)), 0]), w/2, t, c, axis="z", round=.08))
    return grp(n, parts, at=R4([cx, cy, z]), **k)


# ---------------------------------------------------------------- belt pouch
@design("clothing/pouch_belt")
def pouch_belt():
    LEA, FLAP, DK, LL, BONE, BD = "#8a4a2a", "#70381f", "#4a2414", "#c08a55", "#e2d3ae", "#a8946c"
    def body(g, c):
        return [ball("belly", [0, .125, 0], [.37+g, .25+g, .15+g], c),
                box("base", [0, .11, 0], [.31+g, .20+g, .11+g], c, round=.75, blend=.045),
                box("upper", [0, .235, -.004], [.285+g, .20+g, .095+g], c, round=.6, blend=.05)]
    front = box("front_half", [0, .2, .25], [.6, .6, .5], LEA, mode="intersect")
    flap_outline = grp("outline", [box("top", [0, .30, 0], [.31, .12, .6], FLAP, round=.02),
                                   cyl("round_edge", [0, .26, 0], .5, .6, FLAP, axis="z")], mode="intersect")
    flap_outline["children"][1] = S("cylinder", "round_edge", [0, .262, 0], [.31, .6, .185], FLAP, axis="z")
    flap = grp("flap", body(.026, FLAP)+[flap_outline, box("front_only", [0, .25, .24], [.6, .5, .5], FLAP, mode="intersect")])
    lip = grp("flap_line", [S("cylinder", "o", [0, .262, .1], [.285, .2, .163], DK, axis="z"), S("cylinder", "i", [0, .262, .1], [.270, .4, .149], DK, axis="z", mode="sub"),
                            box("low", [0, .15, .1], [.5, .22, .4], DK, mode="intersect"), grp("skin", body(.031, DK), mode="intersect")])
    stitch = []
    for i in range(17):
        a = math.radians(180+180*(i/16)); x, y = .163*math.cos(a), .128+.108*math.sin(a)
        stitch.append(box(f"st{i}", R4([x, y, .1]), [.022, .008, .2], LL, rotate=[0, 0, round(math.degrees(math.atan2(.108*math.cos(a), -.163*math.sin(a))), 1)], round=.5))
    stitches = grp("stitches", stitch+[grp("skin", body(.008, LL), mode="intersect")])
    leather = [grp("bag", body(0, LEA)+[box("welt_cut", [0, .2, 0], [.6, .6, .006], DK, mode="seam", blend=.006)]), stitches, flap, lip,
               poly("tongue", [(0, -.0), (.024, .032), (.024, .20), (-.024, .20), (-.024, .032)], .016, DK, z=.086),
               torus("loop", [0, .205, .093], .024, .008, DK), ball("button", [0, .228, .097], .030, DK),
               path_("cord_a", [(.135, .255, .02), (.19, .22, .03), (.205, .14, .03), (.20, .075, .03), (.212, .02, .035)], .010, DK),
               path_("cord_b", [(.14, .245, .0), (.175, .19, .02), (.20, .13, .03), (.185, .07, .03), (.175, .035, .03)], .010, DK),
               ball("knot", [.20, .08, .03], [.034, .030, .030], DK), grp("belt_loops", [box("loop", [.085, .315, -.052], [.05, .09, .022], DK, round=.3)], mirror="x")]
    toggle = [cyl("bar", [0, .125, .100], .019, .15, BD, axis="x", round=.2),
              grp("caps", [cyl("cap", [.062, .125, .100], .027, .040, BONE, axis="x", round=.2)], mirror="x")]
    leather.append(cyl("toggle_loop", [0, .125, .102], .024, .03, DK, axis="x", round=.3))
    t = tags("pouch", "surface", {"Leather": mat("leather"), "Bone": mat("bone")}, aka=["belt bag", "purse", "satchel", "coin pouch"], setting=["camp", "home"], scale=2)
    return ("Mass: a pillowy leather bag, wider at the bottom, its flap an inflated copy of the top clipped to a rounded outline. Seam round the side. Raised: stitches along the edge. "
            "Added: thong button and tongue, a bone toggle, drawstrings knotted at one side, two belt loops behind.", t, [L("Leather", leather, .7), L("Bone", toggle, .5)])


# ---------------------------------------------------------------- needle case and shears
@design("workshop/sewing_kit")
def sewing_kit():
    BONE, BD, IRON, IL = "#e2d3ae", "#8f7a52", "#5f646a", "#9aa0a6"
    cx = -.085
    case = [lathe("tube", [cx, .155, 0], [[0, -.155], [.028, -.150], [.040, -.130], [.042, -.10], [.038, -.085], [.034, 0], [.036, .08], [.041, .095], [.041, .14], [.030, .150], [0, .155]], BONE),
            grp("rings", [cyl("o", [cx, 0, 0], .06, .008, BD), cyl("i", [cx, 0, 0], .036, .1, BD, mode="sub")], at=[0, .055, 0], repeat=lin(1, 2, 1, 0, .022, 0)),
            grp("rings2", [cyl("o", [cx, 0, 0], .06, .008, BD), cyl("i", [cx, 0, 0], .035, .1, BD, mode="sub")], at=[0, .252, 0], repeat=lin(1, 2, 1, 0, .022, 0))]
    case = [case[0], {**case[1], "mode": "seam", "blend": .007}, {**case[2], "mode": "seam", "blend": .007}]
    bodkin = [box("shank", [cx+.014, .335, 0], [.026, .09, .018], BONE, round=.5), ball("head", [cx+.016, .385, 0], [.044, .062, .020], BONE, blend=.012),
              S("cylinder", "eye", [cx+.016, .392, 0], [.014, .1, .028], BD, axis="z", mode="sub")]
    needle = [tube("needle", [cx-.016, .29, 0], [cx-.028, .405, 0], .0075, IL), ball("point", [cx-.029, .412, 0], [.012, .03, .012], IL)]
    x = .040
    def half(n, s, z, c):
        return [torus(n+"_loop", [x+s*.041, .052, z], .037, .0105, IRON),
                tube(n+"_neck", [x+s*.030, .086, z], [x+s*.013, .130, z], .0105, IRON),
                tube(n+"_shank", [x+s*.013, .130, z], [x-s*.004, .192, z], .0115, IRON),
                poly(n+"_blade", sorted_ccw([(x+s*.012, .180), (x-s*.016, .186), (x-s*.050, .395), (x-s*.012, .27)]), .011, c, z=z)]
    shears = half("a", 1, .005, IL)+half("b", -1, -.005, "#7f858b")+[cyl("rivet", [x, .186, 0], .019, .040, IL, axis="z", round=.3)]
    link = tube("tie", [cx+.03, .052, 0], [x-.074, .052, 0], .009, BONE)
    t = tags("sewing_kit", "surface", {"Bone": mat("bone"), "Metal": mat("wrought_iron")}, aka=["needle case", "shears", "scissors", "sewing tools"], setting=["home", "workshop"], scale=2)
    return ("Mass: a turned bone needle case standing beside iron spring shears. Cut: ring grooves on the case, the eye of the bodkin. Symmetry: the shears mirrored in x. "
            "Added: a bone bodkin and an iron needle out of the case.", t, [L("Bone", case+bodkin+[link], .45), M("Metal", needle+shears, .4)])


# ---------------------------------------------------------------- spindle
@design("workshop/spindle")
def spindle():
    WD, WD_D, ST, STD, ROPE, RD = "#96603a", "#6a3f24", "#83877c", "#5d6158", "#cfb482", "#97794c"
    shaft = [lathe("shaft", [0, .19, 0], [[0, -.19], [.008, -.165], [.0125, -.12], [.012, .10], [.0105, .165], [.013, .18], [.009, .19]], WD),
             grp("collar", [cyl("band", [0, 0, 0], .0165, .009, WD_D, round=.4)], at=[0, .128, 0], repeat=lin(1, 2, 1, 0, .012, 0))]
    whorl = [lathe("whorl", [0, .09, 0], [[.012, -.026], [.045, -.025], [.062, -.016], [.067, -.002], [.064, .012], [.048, .023], [.012, .026]], ST),
             grp("ring", [cyl("o", [0, .115, 0], .040, .008, STD), cyl("i", [0, .115, 0], .032, .1, STD, mode="sub")], mode="sub")]
    yarn = [grp("turns", [torus("turn", [0, 0, 0], .0135, .0062, ROPE, axis="y")], at=[0, .325, 0], repeat=lin(1, 5, 1, 0, .0105, 0)),
            path_("tail", [(.012, .322, .004), (.050, .305, .006), (.062, .255, .006), (.047, .215, .006), (.052, .165, .006), (.070, .135, .006)], .0098, ROPE)]
    t = tags("spindle", "held", {"Wood": mat("lumber"), "Stone": mat("stone"), "Rope": mat("wool")}, aka=["drop spindle", "whorl", "spinning tool", "yarn"], setting=["home", "workshop"])
    return ("Mass: a tapered turned shaft standing on its point, a thick rounded stone whorl low on it. Cut: a ring groove on the whorl. Added: collar bindings, turns of yarn near the top with a hanging tail.",
            t, [L("Wood", shaft, .6), L("Stone", whorl, .85), L("Rope", yarn, .9)])


# ---------------------------------------------------------------- loom weights
@design("workshop/loom_weights")
def loom_weights():
    G, GD, R_, RDK, ROPE, RD = "#868a80", "#5c6057", "#a0663f", "#744527", "#d3b985", "#98794c"
    def stone(n, x, tilt, c, cd, chips):
        side = lambda nm, s: box(nm, [s*.142, .14, 0], [.11, .42, .2], c, mode="sub", rotate=[0, 0, s*13], blend=.022)
        k = [box("mass", [0, .10, 0], [.19, .205, .085], c, round=.4), side("left", -1), side("right", 1), *chips,
             cyl("hole_low", [0, .078, 0], .023, .2, cd, axis="z", mode="sub", blend=.006), cyl("hole_top", [0, .160, 0], .016, .2, cd, axis="z", mode="sub", blend=.005)]
        return grp(n, k, at=[x, 0, 0], rotate=[0, 0, tilt])
    def cord(n, x, dx):
        zz = .048
        return [path_(n+"_f", [(x-.006, .160, zz), (x-.012, .205, zz-.004), (x+dx*.5, .245, .016), (x+dx, .275, .006)], .0105, ROPE),
                path_(n+"_b", [(x-.006, .160, -zz), (x+.004, .205, -zz+.004), (x+dx*.5+.012, .245, -.016), (x+dx, .275, -.006)], .0105, ROPE),
                torus(n+"_through", [x-.006, .160, 0], .048, .0095, ROPE, axis="x"),
                grp(n+"_knot", [torus("turn", [0, 0, 0], .014, .0085, ROPE, axis="y")], at=[x+dx, .278, 0], repeat=lin(1, 3, 1, 0, .013, 0)),
                path_(n+"_loop", [(x+dx-.008, .295, 0), (x+dx-.012, .34, 0), (x+dx+.006, .375, 0), (x+dx+.022, .345, 0), (x+dx+.006, .295, 0)], .0095, ROPE)]
    chips = lambda c: [box("chip", [.075, .19, .05], [.05, .07, .05], c, mode="sub", rotate=[20, 30, 30], blend=.008)]
    grey = [stone("grey", -.088, 4, G, GD, chips(G))]
    red = [stone("red", .088, -5, R_, RDK, chips(R_)+[box("chip2", [-.085, .01, .05], [.05, .05, .05], R_, mode="sub", rotate=[25, -20, 40], blend=.008)])]
    rope = cord("a", -.095, .012)+cord("b", .095, -.016)
    t = tags("loom_weight", "surface", {"Stone": mat("stone"), "Stone_red": mat("sandstone"), "Rope": mat("rope")}, aka=["loom weights", "weaving weight", "stone weight", "sinker"], setting=["home", "workshop"], scale=2)
    return ("Mass: two tapered, rounded stones leaning against each other. Cut: two holes through each, chipped corners, a flattened top. Added: a cord through the upper hole of each, knotted into a loop.",
            t, [L("Stone", grey, .9), L("Stone_red", red, .9), L("Rope", rope, .9)])


# ---------------------------------------------------------------- antler knife
@design("tools/knife_antler")
def knife_antler():
    AN, AD, BONE, BD, ST, STL, STD = "#86582f", "#54341c", "#e0cfa4", "#a8906a", "#8d949b", "#c3c9cf", "#666c73"
    grip = [spline("grip", [(.020, .030, 0, .033), (.004, .075, 0, .029), (-.010, .125, 0, .028), (-.006, .170, 0, .030), (0, .205, 0, .029)], AN),
            grp("grooves", [spline("g0", [(.008, .02, .032, .011), (-.008, .10, .031, .011), (-.020, .19, .024, .011)], AD),
                            spline("g1", [(.036, .02, .022, .011), (.016, .10, .030, .011), (.008, .19, .031, .011)], AD),
                            spline("g2", [(.010, .02, -.032, .011), (-.012, .11, -.031, .011), (-.008, .19, -.031, .011)], AD)], mode="sub")]
    grip[1] = {**grip[1], "mode": "seam", "blend": .007}
    cap = [grp("butt", [cyl("cap", [0, .024, 0], .041, .048, BONE, round=.35), cyl("line", [0, .036, 0], .043, .007, BD, mode="seam", blend=.005)], at=[.022, 0, 0], rotate=[0, 0, 9])]
    bolster = [S("cylinder", "bolster", [0, .217, 0], [.064, .040, .052], BONE, round=.2)]
    blade = [poly("blade", [(-.028, .234), (.030, .234), (.034, .34), (.022, .41), (-.028, .472), (-.030, .40)], .016, ST),
             poly("edge", [(.012, .240), (.032, .262), (.0345, .34), (.022, .41), (-.026, .47), (.006, .40), (.012, .34)], .019, STL),
             box("fuller", [-.010, .325, .0095], [.010, .16, .007], STD, mode="sub", mirror="z")]
    t = tags("knife", "held", {"Antler": mat("antler"), "Metal": mat("steel")}, aka=["hunting knife", "seax", "dagger", "antler knife"], setting=["camp", "home"], scale=2)
    return ("Mass: a curved antler grip and a broad clip-pointed blade, standing blade up. Cut: long grooves in the antler, a fuller in the blade, the bright ground edge thinner than the back. Added: bone bolster and butt cap.",
            t, [L("Antler", grip+cap+bolster, .55), M("Metal", blade, .3)])


# ---------------------------------------------------------------- weaving tablet and needle
@design("workshop/tablet_needle")
def tablet_needle():
    BONE, CUT, NB = "#e0ce9f", "#8a6c3f", "#e8dab4"
    tx, H = -.040, .34
    g = lambda n, a, b, w=.0095: bar(n, a, b, w, .03, CUT, z=.014)
    lines = [g("x1", (-.050, .095), (.050, .245)), g("x2", (-.050, .245), (.050, .095)),
             grp("chev", [g("t1", (-.044, .252), (0, .208)), g("t2", (-.022, .262), (0, .240)), g("s1", (.056, .212), (.020, .17)), g("s2", (.056, .166), (.040, .148))]),
             grp("chev_low", [g("t1", (.044, .088), (0, .132)), g("t2", (.022, .078), (0, .100)), g("s1", (-.056, .128), (-.020, .17)), g("s2", (-.056, .174), (-.040, .192))])]
    tablet = [grp("plate", [box("tall", [0, H/2, 0], [.116, H, .032], BONE), box("wide", [0, H/2, 0], [.16, H-.044, .032], BONE), grp("corners", [grp("c", [cyl("c", [.058, 0, 0], .022, .032, BONE, axis="z")], at=[0, y, 0], mirror="x") for y in (.022, H-.022)])]),
              grp("frame", [box("o", [0, .17, .016], [.132, .206, .012], CUT), box("i", [0, .17, .016], [.116, .190, .1], CUT, mode="sub")], mode="sub"),
              grp("pattern", lines, mode="sub"),
              grp("holes", [cyl("h", [.045, .137, 0], .019, .2, CUT, axis="z")], at=[0, H/2, 0], mode="sub", mirror="x", repeat=lin(1, 2, 1, 0, .274, 0))]
    tablet[3] = grp("holes", [grp("pair", [cyl("h", [.050, 0, 0], .0125, .2, CUT, axis="z")], at=[0, y, 0], mirror="x") for y in (.034, H-.034)], mode="sub")
    needle = [spline("needle", [(.112, .003, 0, .010), (.102, .07, 0, .014), (.085, .20, 0, .019), (.074, .29, 0, .022), (.072, .325, 0, .020)], NB),
              S("cylinder", "eye", [.0735, .295, 0], [.014, .1, .046], CUT, axis="z", mode="sub", rotate=None)]
    needle[1] = bar("eye", (.0745, .283), (.0725, .312), .013, .1, CUT, mode="sub")
    needle[1] = grp("eye", [cyl("a", [.0745, .281, 0], .0075, .1, CUT, axis="z"), box("m", [.0736, .296, 0], [.015, .03, .1], CUT), cyl("b", [.0728, .311, 0], .0075, .1, CUT, axis="z")], mode="sub")
    t = tags("weaving_tablet", "surface", {"Bone": mat("bone")}, aka=["tablet weaving card", "needle", "bone needle", "loom tool"], setting=["home", "workshop"], scale=3)
    return ("Mass: a thick rounded bone plate standing with a large bone needle leaning against its side. Cut: a hole at each corner, a framed interlace of crossing grooves, the needle eye.",
            t, [L("Bone", [grp("tablet", tablet, at=[tx, 0, 0]), grp("needle", needle)], .45)])


# ---------------------------------------------------------------- hinges
IR, IRD, IRL = "#737981", "#41454b", "#a2a8ae"
def rivet(n, x, y, z=.013, r=.011): return ball(n, [round(x, 4), round(y, 4), z], [2*r, 2*r, r*1.5], IRL)

def fleur(x0, y0, c=IR):
    """The strap's end: two curls and a spear point, from x0 onwards."""
    T = .018
    curls = grp("curls", [arc("out", x0+.004, y0+.050, .034, .017, T, -90, 45, c), arc("in", x0+.008, y0+.066, .022, .015, T, 20, 235, c)])
    low = grp("curls_low", [arc("out", x0+.004, y0-.050, .034, .017, T, -45, 90, c), arc("in", x0+.008, y0-.066, .022, .015, T, 125, 340, c)])
    return [curls, low, box("neck", [x0+.030, y0, 0], [.06, .028, T], c),
            poly("point", [(x0+.040, y0), (x0+.072, y0-.032), (x0+.118, y0), (x0+.072, y0+.032)], T, c), rivet("tip_rivet", x0+.072, y0, .009)]

@design("hardware/hinge_strap")
def hinge_strap():
    y = .085
    plate = [box("leaf", [-.175, y, 0], [.062, .17, .018], IR, round=.08),
             grp("notch", [cyl("n", [-.146, y+.085, 0], .006, .1, IR, axis="z", mode="sub")])] 
    plate = [plate[0]]
    knuckle = [cyl("barrel", [-.133, y, .002], .019, .112, IR, round=.12),
               grp("joints", [box("j", [-.133, y, .002], [.06, .006, .06], IRD)], repeat=lin(1, 2, 1, 0, .037, 0), mode="seam", blend=.006),
               cyl("pin", [-.133, y, .002], .010, .128, IRL, round=.4)]
    strap = [poly("strap", [(-.130, y-.042), (.130, y-.019), (.130, y+.019), (-.130, y+.042)], .018, IR)]
    nails = [rivet("p0", -.175, y+.056), rivet("p1", -.175, y), rivet("p2", -.175, y-.056), rivet("s0", -.068, y), rivet("s1", .045, y)]
    t = tags("hinge", "wall", {"Metal": mat("wrought_iron")}, aka=["strap hinge", "door hinge", "iron hinge", "bracket"], setting=["home", "workshop"])
    return ("Mass: an upright leaf plate, a knuckle barrel and a long tapering strap ending in two curls and a spear point. Cut: joints in the barrel. Added: rivet heads.",
            t, [M("Metal", plate+knuckle+strap+fleur(.122, y)+nails, .5)])

@design("hardware/hinge_scrolled")
def hinge_scrolled():
    y = .14; xs = -.19
    end = [box("spine", [xs, y, 0], [.034, .19, .018], IR)]
    for n, s in (("top", 1), ("bot", -1)):
        a = lambda a0, a1: (a0, a1) if s > 0 else (-a1, -a0)
        end += [arc(n+"_sweep", xs+.052, y+s*.092, .052, .022, .018, *a(62, 180), IR),
                arc(n+"_curl", xs+.066, y+s*.110, .030, .017, .018, *a(-150, 68), IR),
                poly(n+"_leaf", sorted_ccw([(xs-.015, y+s*.085), (xs+.014, y+s*.085), (xs-.012, y+s*.140), (xs-.028, y+s*.128)]), .018, IR)]
    strap = [poly("strap", [(xs, y-.027), (.140, y-.019), (.140, y+.019), (xs, y+.027)], .018, IR)]
    band = [box("sleeve", [xs+.105, y, 0], [.040, .074, .040], IR, round=.15),
            grp("lines", [box("j", [xs+.105, y, .02], [.05, .006, .012], IRD)], repeat=lin(1, 2, 1, 0, .046, 0), mode="seam", blend=.006)]
    nails = [rivet("a", xs+.004, y), rivet("b", .0, y), rivet("c", xs, y+.072), rivet("d", xs, y-.072)]
    t = tags("hinge", "wall", {"Metal": mat("wrought_iron")}, aka=["strap hinge", "door hinge", "scroll hinge", "ironwork"], setting=["home", "ceremony"] if False else ["home"])
    return ("Mass: a long tapering strap between two pairs of scrolls, a big one at the hanging end and a small one with a spear point. Cut: sleeve lines. Symmetry: about the strap's centre line. Added: the sleeve band, rivets.",
            t, [M("Metal", end+strap+band+fleur(.132, y)+nails, .5)])

def sorted_ccw(p):
    cx, cy = sum(a for a, b in p)/len(p), sum(b for a, b in p)/len(p)
    return sorted(p, key=lambda q: math.atan2(q[1]-cy, q[0]-cx))


# ---------------------------------------------------------------- padlock with keys
@design("hardware/padlock_keys")
def padlock_keys():
    B, BD, SH, K = "#62666c", "#1c1e21", "#777c83", "#8a7f6c"
    cx = -.05
    body = [cyl("round", [cx, .105, 0], .105, .072, B, axis="z", round=.2), box("shoulder", [cx, .165, 0], [.176, .125, .072], B, round=.3, blend=.02),
            grp("rim", [cyl("o", [cx, .105, .036], .086, .012, BD, axis="z", mirror="z"), cyl("i", [cx, .105, 0], .078, .3, BD, axis="z", mode="sub")], mode="seam", blend=.008),
            cyl("key_round", [cx, .112, .03], .022, .08, BD, axis="z", mode="sub"), poly("key_slot", [(cx-.018, .048), (cx+.018, .048), (cx+.008, .11), (cx-.008, .11)], .08, BD, z=.03, mode="sub"),
            grp("rivets", [grp("pair", [ball("r", [.062, .198, .036], [.028, .028, .020], SH), ball("r2", [.064, .060, .036], [.028, .028, .020], SH)], mirror="x")], at=[cx, 0, 0])]
    shackle = [arc("bow", cx, .262, .064, .032, .034, 0, 180, SH), grp("legs", [grp("pair", [cyl("leg", [.064, .240, 0], .016, .06, SH)], mirror="x")], at=[cx, 0, 0])]
    ring = [torus("ring", [cx+.108, .232, .004], .048, .0085, K)]
    def key(n, top, ang, ln, z):
        k = [torus("bow", [0, -.020, 0], .022, .0075, K), tube("stem", [0, -.04, 0], [0, -ln, 0], .0085, K, round=.3), cyl("collar", [0, -.052, 0], .013, .012, K, round=.3),
             box("bit", [.018, -ln+.022, 0], [.036, .036, .011], K), box("ward", [.030, -ln+.022, 0], [.02, .010, .05], K, mode="sub")]
        return grp(n, k, at=R4([top[0], top[1], z]), rotate=[0, 0, ang])
    keys = [key("key_a", (cx+.112, .190), 2, .165, .008), key("key_b", (cx+.148, .208), 26, .150, -.006)]
    t = tags("padlock", "surface", {"Metal": mat("wrought_iron"), "Metal_keys": mat("iron")}, aka=["lock", "keys", "key ring", "iron lock"], setting=["home", "treasure"] if False else ["home"], scale=2)
    return ("Mass: a thick D-bottomed lock body with a round iron shackle. Cut: keyhole, a rim groove. Added: four rivet heads, a key ring through the shackle carrying two keys with ringed bows and notched bits.",
            t, [M("Metal", body+shackle, .5), M("Metal_keys", ring+keys, .4)])


# ---------------------------------------------------------------- bone skates
@design("travel/skate_bone")
def skate_bone():
    BONE, BD, HOLE, LEA, LD = "#e0d0a6", "#c5b184", "#6e5a38", "#7a4527", "#4e2c18"
    def bone(n):
        k = [spline("shaft", [(-.235, .050, 0, .034), (-.12, .045, 0, .031), (0, .042, 0, .030), (.13, .045, 0, .032), (.21, .058, 0, .027), (.270, .105, 0, .012)], BONE),
             ball("knuckle_a", [-.238, .070, 0], [.070, .075, .085], BONE, blend=.022), ball("knuckle_b", [-.246, .034, 0], [.065, .065, .080], BONE, blend=.022),
             ball("head", [.150, .048, 0], [.11, .060, .078], BONE, blend=.035),
             box("notch", [-.29, .054, 0], [.07, .018, .2], BD, mode="sub", round=.4, blend=.008),
             box("foot_flat", [-.035, .150, 0], [.33, .17, .3], "#cdb98c", mode="sub", blend=.012),
             box("flat_bottom", [0, -.09, 0], [.8, .22, .3], BD, mode="sub"),
             cyl("toe_hole", [.19, .050, 0], .012, .2, HOLE, axis="z", mode="sub"), cyl("heel_hole", [-.175, .046, 0], .012, .2, HOLE, axis="z", mode="sub")]
        return grp(n, k)
    def thong(n, x):
        return [torus(n+"_wrap", [x, .038, 0], .034, .0095, LEA, axis="x")]
    cross = lambda n, a, b: path_(n, [a, b], .0105, LD)
    lace = thong("heel", -.14)+thong("toe", .10)+[
        cross("x1", (-.14, .070, .030), (-.075, .066, -.030)), cross("x2", (-.14, .070, -.030), (-.075, .066, .030)),
        cross("y1", (.10, .072, .030), (.04, .066, -.030)), cross("y2", (.10, .072, -.030), (.04, .066, .030)),
        path_("over_a", [(-.075, .066, .030), (-.02, .085, .0), (.04, .066, -.030)], .0105, LEA)]
    place = [("near", [.0, 0, .075], -4), ("far", [.035, 0, -.075], 9)]
    bones = [grp(n, [bone("b")], at=a, rotate=[0, r, 0]) for n, a, r in place]
    laces = [grp(n+"_lace", [grp("l", lace)], at=a, rotate=[0, r, 0]) for n, a, r in place]
    laces.append(path_("tie", [(-.11, .070, .066), (-.16, .016, .02), (-.12, .012, -.02), (-.085, .060, -.072)], .011, LEA))
    t = tags("skate", "surface", {"Bone": mat("bone"), "Leather": mat("leather")}, aka=["ice skates", "bone skates", "ice legs"], setting=["camp", "home"], scale=2)
    return ("Mass: a pair of horse leg bones, knuckled at the heel, the toe turned up. Cut: a flat gliding face, thong holes, the knuckle notch. Added: leather thong windings, an instep strap and a thong tying the pair.",
            t, [L("Bone", bones, .4), L("Leather", laces, .7)])


# ---------------------------------------------------------------- steering paddle
WD, WDD, WDL = "#a8784a", "#523319", "#c39a68"
@design("travel/oar")
def oar():
    T = .045
    blade = grp("blade", [poly("main", sorted_ccw([(-.035, .93), (.035, .93), (.125, 1.13), (.135, 1.46), (-.135, 1.46), (-.125, 1.13)]), T, WD),
                          S("cylinder", "tip", [0, 1.458, 0], [.27, T, .19], WD, axis="z")])
    ring_ = lambda n, x, y, R, w: grp(n, [cyl("o", [x, y, T/2], R+w/2, .016, WDD, axis="z"), cyl("i", [x, y, T/2], R-w/2, .1, WDD, axis="z", mode="sub")])
    carve = []
    for sgn, nm in ((1, "front"), (-1, "back")):
        k = [ring_("mid", 0, 1.34, .074, .022)]+[box(f"ray{i}", [0, 1.34, T/2], [.26, .022, .016], WDD, rotate=[0, 0, a]) for i, a in enumerate((45, 135))]
        k += [ring_(f"knot{i}", .08*dx, 1.34+.08*dy, .030, .018) for i, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
        carve.append(grp(nm, k, at=[0, 0, 0 if sgn > 0 else -T], mode="sub"))
    shaft = [cyl("shaft", [0, .52, 0], .026, .92, WD),
             poly("throat", [(-.026, .80), (.026, .80), (.048, .97), (-.048, .97)], T*.9, WD),
             lathe("neck", [0, .10, 0], [[.028, -.06], [.027, .03], [.026, .10]], WD),
             poly("grip", sorted_ccw([(-.078, .0), (.078, .0), (.082, .028), (.030, .085), (-.030, .085), (-.082, .028)]), .052, WD),
             grp("bands", [cyl("b", [0, 0, 0], .030, .012, WDD, round=.4)], at=[0, .125, 0], repeat=lin(1, 2, 1, 0, .022, 0))]
    t = tags("paddle", "held", {"Wood": mat("oak")}, aka=["steering oar", "oar", "rudder", "boat paddle"], setting=["harbour", "camp"])
    return ("Mass: a long round shaft, a broad flat blade with a rounded end (up) and a flared crutch grip (down). Cut: an interlace of rings and crossed bands on both faces of the blade. Added: two bindings above the grip.",
            t, [L("Wood", [blade, *shaft, *carve], .6)])


# ---------------------------------------------------------------- hank of rope
@design("travel/rope_hank")
def rope_hank():
    R1, R2, RD = "#c3a268", "#b39258", "#6f5830"
    r = .0165
    def loop(n, L_, w, z0, y, c, skew=0):
        pts = [(-L_, y+.012, z0), (-L_*.86, y+.006, z0+w), (-L_*.45, y, z0+w*.85), (0, y+.004, z0*.4+.008), (L_*.45, y, z0-0+w*.85+skew), (L_*.86, y+.006, z0+w+skew), (L_, y+.012, z0+skew),
               (L_*.86, y+.006, z0-w+skew), (L_*.45, y, z0-w*.85+skew), (0, y+.004, z0*.4-.008), (-L_*.45, y, z0-w*.85), (-L_*.86, y+.006, z0-w), (-L_, y+.012, z0)]
        return path_(n, pts, r, c)
    loops = [loop("a", .30, .105, -.012, .018, R1), loop("b", .285, .076, .010, .030, R2, .006), loop("c", .265, .112, .012, .050, R2, -.008), loop("d", .29, .080, -.008, .068, R1),
             loop("e", .25, .052, .0, .082, R2, .006)]
    def turn(i, x):
        pts = [(x+.022*(k/8-.5), .055+.062*math.sin(k*math.pi/4), .066*math.cos(k*math.pi/4)) for k in range(9)]
        return path_(f"turn{i}", pts, .0165, R1 if i % 2 else R2)
    wrap = [turn(i, -.066+i*.026) for i in range(6)]
    tail = path_("tail", [(.066, .09, .05), (.11, .055, .12), (.19, .018, .155), (.27, .018, .14), (.30, .018, .17)], r, R1)
    fray = grp("fray", [tube(f"f{i}", (.295, .018, .17), (.345, .014, .17+dz), .010, R2) for i, dz in enumerate((-.022, .002, .026))])
    twist = grp("twist", [grp("yaw", [box("cut", [0, 0, 0], [.012, .5, .8], RD, repeat=lin(28, 1, 1, .026, 0, 0))], rotate=[0, 35, 0])], mode="seam", blend=.006, chamfer=True)
    t = tags("rope", "surface", {"Rope": mat("rope")}, aka=["coil of rope", "rope coil", "line", "hank"], setting=["harbour", "camp", "workshop"])
    return ("Mass: five long loops of thick rope, pinched at the middle. Added: six turns binding them and a loose frayed end. Cut: slanted seam lines across everything for the lay of the rope.",
            t, [L("Rope", loops+wrap+[tail, fray, twist], .9)])


# ---------------------------------------------------------------- low sled
@design("vehicles/sled_low")
def sled_low():
    W1, W2, W3 = "#8e5f37", "#a87747", "#6b4628"
    def side(n):
        z = .29
        return grp(n, [box("runner", [-.13, .033, z], [1.42, .066, .062], W3, round=.15),
                       arc("prow", .57, .178, .145, .062, .062, -92, 40, W3, z=z),
                       bar("tip", (.68, .272), (.60, .345), .048, .056, W3, z=z),
                       grp("posts", [box("post", [0, .13, 0], [.06, .15, .05], W1)], at=[-.22, 0, z], repeat=lin(3, 1, 1, .44, 0, 0)),
                       box("rail", [-.09, .222, z], [1.62, .050, .062], W2, round=.2),
                       box("shoe", [-.13, .004, z], [1.40, .012, .040], W3)])
    sides = [side("left"), grp("right", [side("s")])]
    sides = [grp("sides", [side("s")], mirror="z")]
    beams = [box(f"beam{i}", [x, .192, 0], [.07, .045, .66], W1, round=.12) for i, x in enumerate((-.66, -.22, .22, .52))]
    deck = [box("frame_side", [-.08, .248, .235], [1.26, .036, .055], W2, mirror="z"),
            grp("end_slats", [box("s", [0, .240, 0], [.05, .024, .50], W1)], at=[-.58, 0, 0], repeat=lin(4, 1, 1, .10, 0, 0))]
    lattice = [grp("weave_a", [grp("r", [box("s", [0, 0, 0], [.030, .022, 1.4], W2, repeat=lin(11, 1, 1, .105, 0, 0))], rotate=[0, 45, 0]), box("clip", [0, 0, 0], [.80, .1, .44], W2, mode="intersect")], at=[.17, .251, 0]),
               grp("weave_b", [grp("r", [box("s", [0, 0, 0], [.030, .022, 1.4], W3, repeat=lin(11, 1, 1, .105, 0, 0))], rotate=[0, -45, 0]), box("clip", [0, 0, 0], [.80, .1, .44], W3, mode="intersect")], at=[.17, .244, 0]),
               box("end_bar", [.575, .248, 0], [.05, .036, .52], W2)]
    pegs = grp("pegs", [grp("p", [cyl("peg", [0, .25, .29], .014, .022, WDD, round=.4)], at=[-.22, 0, 0], repeat=lin(3, 1, 1, .44, 0, 0))], mirror="z")
    t = tags("sled", "ground", {"Wood": mat("oak")}, aka=["sledge", "sleigh", "toboggan", "cargo sled"], setting=["winter", "camp"] if False else ["camp", "home"])
    return ("Mass: two runners curling up at the front, three posts and a rail on each. Repeats: posts, end slats and the two crossing sets of the woven deck. Symmetry: mirrored in z. Added: cross beams and pegs.",
            t, [L("Wood", sides+beams+deck+lattice+[pegs], .65)])


# ---------------------------------------------------------------- iron anchor
IA, IAD, IAL = "#777c83", "#53575d", "#a0a5ac"
@design("travel/anchor")
def anchor():
    def arm(n):
        pts = [(0, .085), (.16, .10), (.30, .165), (.40, .27), (.45, .37)]
        rr = [.062, .056, .048, .040, .030]
        return grp(n, [spline("bend", [(x, y, 0, r) for (x, y), r in zip(pts, rr)], IA),
                       poly("fluke", sorted_ccw([(.335, .31), (.545, .295), (.485, .50)]), .052, IA),
                       bar("ridge", (.445, .33), (.485, .485), .018, .075, IAL)])
    arms = grp("arms", [arm("a")], mirror="x")
    shank = [lathe("shank", [0, .59, 0], [[.052, -.50], [.050, -.30], [.040, .30], [.038, .50]], IA),
             box("crown", [0, .075, 0], [.115, .15, .115], IA, round=.25, blend=.02),
             S("cylinder", "crown_point", [0, .045, 0], [.10, .09, .10], IA, round=.5)]
    head = [box("collar", [0, 1.02, 0], [.105, .095, .105], IA, round=.15),
            cyl("eye_boss", [0, 1.10, 0], .040, .08, IA),
            torus("ring", [0, 1.215, 0], .085, .024, IA),
            cyl("stock", [0, 1.02, 0], .028, .66, IAD, axis="z", round=.15),
            grp("knobs", [ball("knob", [0, 1.02, .335], .085, IA), cyl("lip", [0, 1.02, .292], .038, .022, IAL, axis="z")], mirror="z")]
    t = tags("anchor", "ground", {"Metal": mat("wrought_iron")}, aka=["ship anchor", "iron anchor", "boat anchor", "mooring"], setting=["harbour"])
    return ("Mass: a tapered shank on a thick crown with two curving arms ending in barbed flukes, mirrored. The stock runs across the arms under the ring, as on a real anchor. Added: collar, ring, stock knobs, fluke ridges.",
            t, [M("Metal", [arms, *shank, *head], .5)])


# ---------------------------------------------------------------- rack with pot hooks
@design("kitchen/rack_pot_hooks")
def rack_pot_hooks():
    H, X = 1.02, .66
    def stand(n):
        foot = grp("foot", [arc("a", 0, .022, .16, .042, .042, 0, 180, IA), grp("pads", [box("pad", [.175, .022, 0], [.07, .044, .048], IA, round=.4)], mirror="x")], rotate=[0, 90, 0])
        return grp(n, [foot, box("post", [0, (H+.17)/2, 0], [.044, H-.17, .044], IA),
                       box("knop", [0, .19, 0], [.066, .06, .066], IA, round=.25),
                       grp("fork", [tube("tine", (0, H-.03, .012), (0, H+.12, .062), .018, IA)], mirror="z"),
                       grp("rings", [box("r", [0, 0, 0], [.058, .018, .058], IAL, round=.2)], at=[0, .66, 0], repeat=lin(1, 2, 1, 0, .045, 0))], at=[X, 0, 0])
    stands = grp("stands", [stand("s")], mirror="x")
    bar_ = [cyl("bar", [0, H+.022, 0], .024, 1.62, IAD, axis="x"), grp("knobs", [ball("k", [.81, H+.022, 0], .072, IA)], mirror="x")]
    def hook(n, x, drop):
        y = H+.022
        yb = y-drop
        return grp(n, [torus("eye", [x, y-.018, 0], .052, .0155, IA, axis="x"),
                       box("shank", [x, (y-.07+yb)/2, 0], [.030, y-.07-yb+.01, .030], IA),
                       arc("hook", x+.055, yb, .055, .031, .030, 180, 385, IA),
                       box("twist", [x, y-drop*.55, 0], [.044, .07, .044], IAL, rotate=[0, 45, 0], round=.3)])
    hooks = [hook("h1", -.34, .44), hook("h2", .02, .30), hook("h3", .34, .52)]
    t = tags("pot_rack", "ground", {"Metal": mat("wrought_iron")}, aka=["cooking rack", "pot hooks", "hearth crane", "iron stand"], setting=["home", "camp"])
    return ("Mass: two iron posts on arched feet with forked heads, holding a round bar. Repeats and symmetry: one stand mirrored in x. Added: three pot hooks of different length, collars, bar knobs.",
            t, [M("Metal", [stands, *bar_, *hooks], .5)])


# ---------------------------------------------------------------- turned bowl
def smooth(pts, n):
    """Catmull-Rom through (r, y) pts, n points per span."""
    q = [pts[0]]+pts+[pts[-1]]; out = []
    for i in range(1, len(q)-2):
        for k in range(n):
            t = k/n
            out.append([round(.5*(2*q[i][j]+(q[i+1][j]-q[i-1][j])*t+(2*q[i-1][j]-5*q[i][j]+4*q[i+1][j]-q[i+2][j])*t*t+(-q[i-1][j]+3*q[i][j]-3*q[i+1][j]+q[i+2][j])*t**3), 4) for j in (0, 1)])
    return out+[list(pts[-1])]

@design("kitchen/bowl_wood")
def bowl_wood():
    outer = smooth([(.075, 0), (.072, .018), (.108, .034), (.140, .072), (.150, .112), (.149, .135)], 4)
    inner = smooth([(0, .030), (.070, .036), (.112, .062), (.128, .098), (.131, .14), (.132, .17)], 4)
    groove = lambda n, y, r: grp(n, [cyl("o", [0, y, 0], .3, .006, WDD), cyl("i", [0, y, 0], r, .1, WDD, mode="sub")], mode="seam", blend=.005)
    k = [lathe("bowl", [0, 0, 0], outer, WD), torus("lip", [0, .135, 0], .1405, .0095, WDL, axis="y"),
         lathe("hollow", [0, 0, 0], inner, "#8a5a32", mode="sub"), groove("g1", .100, .12), groove("g2", .113, .12),
         cyl("foot_hollow", [0, 0, 0], .052, .018, WDD, mode="sub")]
    t = tags("bowl", "surface", {"Wood": mat("lumber")}, aka=["wooden bowl", "food bowl", "dish", "porridge bowl"], setting=["home", "camp"],
             sockets={"stew": {"for": "stew", "at": [0, .10, 0], "size": .24}})
    return ("Mass: a turned bowl from a smooth lathe profile on a low foot ring. Cut: a deep round hollow, two turned lines, the recess under the foot. Added: a rounded lip.", t, [L("Wood", k, .45)])


# ---------------------------------------------------------------- carved spoon
@design("kitchen/spoon_carved")
def spoon_carved():
    C, D = "#bd8a52", "#6f4824"
    by = .345
    handle = [spline("neck", [(0, .10, -.004, .020), (0, .17, -.010, .0165), (0, .23, -.008, .018), (0, .28, -.002, .028)], C),
              poly("plate", sorted_ccw([(-.030, .025), (.030, .025), (.034, .10), (.015, .185), (-.015, .185), (-.034, .10)]), .026, C, blend=.012),
              cyl("end", [0, .032, 0], .032, .026, C, axis="z", round=.25)]
    bowl = [ball("cup", [0, by, 0], [.135, .19, .070], C, blend=.022)]
    hollow = [ball("hollow", [0, by+.006, .038], [.108, .158, .070], "#a8743f", mode="sub", blend=.004),
              torus("x", [0, 0, -9], .01, .001, D, mode="sub")][:1]
    braid = []
    for i, s in enumerate((1, -1)):
        braid.append(grp(f"v{i}", [box("cut", [0, 0, 0], [.036, .0085, .014], D, rotate=[0, 0, s*40])], at=[s*.012, .091, .013], repeat=lin(1, 5, 1, 0, .024, 0), mode="sub"))
    frame = grp("frame", [cyl("o", [0, .032, .013], .019, .012, D, axis="z"), cyl("i", [0, .032, .013], .010, .1, D, axis="z", mode="sub")], mode="sub")
    t = tags("spoon", "held", {"Wood": mat("lumber")}, aka=["wooden spoon", "ladle", "cooking spoon", "carved spoon"], setting=["home", "camp"], scale=2)
    return ("Mass: a deep oval bowl (up) on a waisted neck and a broad flat handle with a rounded end. Cut: the hollow, a plaited chevron band down the handle and a ring at the end.",
            t, [L("Wood", handle+bowl+hollow+braid+[frame], .45)])


# ---------------------------------------------------------------- rotary quern
@design("kitchen/quern")
def quern():
    ST, ST2, STD = "#8f8d84", "#9b998f", "#56544d"
    def chips(seed, y0, y1, R, c):
        import random
        r = random.Random(seed); out = []
        for i in range(7):
            a = math.radians(i*51+r.uniform(-18, 18)); y = y0 if r.random() < .4 else y1
            d = R+r.uniform(.006, .016)
            out.append(box(f"chip{i}", R4([d*math.cos(a), y, d*math.sin(a)]), [.05, .05, round(r.uniform(.05, .10), 3)], c, mode="sub", blend=.014,
                           rotate=[0, round(-math.degrees(a)+r.uniform(-12, 12), 1), 45]))
        return out
    low = [lathe("disc", [0, 0, 0], [[.19, 0], [.214, .008], [.225, .03], [.224, .085], [.212, .105], [.18, .112]], ST)]+chips(3, .0, .11, .222, ST)
    up = [lathe("disc", [0, 0, 0], [[.175, .110], [.206, .122], [.218, .145], [.215, .205], [.198, .224], [.11, .230], [.09, .232]], ST2)]
    up += chips(8, .118, .232, .215, ST2)
    up += [cyl("eye", [0, .2, 0], .052, .22, STD, mode="sub", blend=.01), cyl("handle_hole", [.155, .225, .03], .027, .07, STD, mode="sub")]
    peg = [lathe("peg", [.155, .30, .03], [[.024, -.115], [.026, -.04], [.022, .06], [.025, .095], [.019, .11]], "#8a5a36")]
    t = tags("quern", "surface", {"Stone": mat("granite"), "Stone_upper": mat("granite"), "Wood_upper": mat("oak")}, aka=["millstone", "hand mill", "grain mill", "grindstone"], setting=["home", "workshop"],
             parts={"upper": {"layers": ["Stone_upper", "Wood_upper"], "joint": "spin", "pivot": [0, .115, 0], "axis": [0, 1, 0]}})
    return ("Mass: two thick rough stone discs, one on the other. Cut: a few chips off the rims, the grain eye, the peg socket. Added: an upright wooden peg near the edge.",
            t, [L("Stone", low, .95), L("Stone_upper", up, .95), L("Wood_upper", peg, .65)])


# ---------------------------------------------------------------- sickle
@design("tools/sickle")
def sickle():
    ST, STL, IR_ = "#80868e", "#c0c6cc", "#4c5056"
    cx, cy, R = -.105, .325, .155
    u = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
    def crescent(n, d, m, depth, c):
        o = (-m, 0); r = R-d
        half = lambda nm, a: grp(nm, [box("half", [0, .5, 0], [2, 1, 1], c)], rotate=[0, 0, a])
        wedge = grp("gap", [half("from", 172), {**half("to", 134), "mode": "intersect"}], mode="sub")
        return grp(n, [cyl("outer", [0, 0, 0], R, depth, c, axis="z"), cyl("inner", R4([o[0], o[1], 0]), r, .1, c, axis="z", mode="sub"), wedge], at=[cx, cy, 0])
    blade = crescent("blade", .027, .024, .016, ST)
    edge = grp("edge", [cyl("o", [cx-.024, cy, 0], R-.027+.013, .0185, STL, axis="z"), cyl("i", [cx-.024, cy, 0], R-.027, .1, STL, axis="z", mode="sub"),
                        {**crescent("within", .027, .024, .1, STL), "mode": "intersect"}])
    a0 = -42
    start = (cx+(R-.018)*u(a0)[0], cy+(R-.018)*u(a0)[1])
    tang = [spline("tang", [(0, .165, 0, .013), (-.004, .195, 0, .012), (round(start[0], 4), round(start[1], 4), 0, .012)], ST)]
    handle = [lathe("grip", [0, .08, 0], [[.020, -.08], [.029, -.072], [.027, -.05], [.022, -.01], [.0235, .04], [.025, .068], [.021, .078]], "#8a5530"),
              cyl("butt_line", [0, .016, 0], .034, .006, "#5e3c22", mode="seam", blend=.004)]
    ferrule = [cyl("ferrule", [0, .162, 0], .025, .034, IR_, round=.15), grp("lines", [cyl("l", [0, 0, 0], .028, .006, IR_, round=.4)], at=[0, .162, 0], repeat=lin(1, 2, 1, 0, .022, 0))]
    t = tags("sickle", "held", {"Metal": mat("wrought_iron"), "Wood": mat("lumber")}, aka=["reaping hook", "harvest tool", "billhook", "scythe"], setting=["home", "workshop"])
    return ("Mass: a broad iron crescent sweeping up and over to a fine point, on a short tang, over a straight turned grip. Cut: the crescent from two offset discs. Added: a bright ground inner edge, a ringed ferrule.",
            t, [M("Metal", [blade, edge, *tang, *ferrule], .35), L("Wood", handle, .6)])


# ---------------------------------------------------------------- folded mail shirt
@design("armour/mail_folded", 3)
def mail_folded():
    IRON, GROOVE, LEA, LEA_D = "#767d86", "#2c3035", "#8a4f2c", "#5a321c"
    def layer(n, W, D, h, at, yaw, sag, extra=(), corner=()):
        yc = h/2
        body = [box("middle", [0, yc, -.008], [W-.18, h, D-.016], IRON, round=.75)]
        for k, side in ((0, -1), (1, 1)):
            body.append(box(f"end{k}", [side*(W/2-.085), yc-sag[k]*.45, -.008], [.17, h*.94, D-.03], IRON, round=.8, rotate=[0, 0, -side*math.degrees(math.atan(sag[k]/.11))], blend=.028))
        body.append(S("cylinder", "fold", [0, yc-.002, D/2-.040], [h*1.14, W-.075, h*1.14], IRON, axis="x", round=.7, blend=.016))
        mesh = [grp(f"weave{i}", [grp("yaw", [grp("tilt", [box("line", [0, 0, 0], [.013, 1.1, 1.1], GROOVE, repeat=lin(24, 1, 1, .032, 0, 0))], rotate=[0, 0, 45])], rotate=[0, a, 0])], mode="seam", blend=.0075, chamfer=True)
                for i, a in enumerate((45, 135))]
        return grp(n, body+list(corner)+mesh+list(extra), at=at, rotate=[0, yaw, 0])
    h1, h2, h3 = .082, .072, .064
    y2 = h1-.010; y3 = y2+h2-.010
    zn = -.115
    neck = [cyl("neck_hole", [0, h3+.01, zn], .070, .034, "#292c30", mode="sub", round=.2)]
    low = layer("lower", .52, .41, h1, [0, .008, 0], 0, (.010, .006))
    mid = layer("middle", .49, .385, h2, [.012, y2+.008, -.008], 3.5, (.018, .024))
    up = layer("upper", .45, .345, h3, [-.008, y3+.008, -.022], -5, (.016, .022), extra=neck, corner=[box("slipped_corner", [-.175, h3*.30, .105], [.12, .034, .12], IRON, round=.85, rotate=[14, 0, 24])])
    def band(n, ro, ri, y, h, c):
        return grp(n, [cyl("o", [0, y, zn], ro, h, c, round=.4), cyl("i", [0, y, zn], ri, h+.1, c, mode="sub"), box("front", [0, y, zn+.25], [.6, 1, .5], c, mode="intersect")])
    ty = h3+.006
    lea = grp("neckband", [band("band", .100, .068, ty, .018, LEA), band("stitch", .0865, .0815, ty+.010, .006, LEA_D),
                           grp("ends", [cyl("cap", [.084, ty, zn], .016, .018, LEA, round=.4)], mirror="x")], at=[-.008, y3+.008, -.022], rotate=[0, -5, 0])
    t = tags("mail_shirt", "surface", {"Metal": mat("wrought_iron"), "Leather": mat("leather")}, aka=["chainmail", "mail armour", "hauberk", "byrnie"], setting=["battlefield", "home"])
    return ("Mass: three uneven folded layers, ends sagging, the front fold bulging, one corner slipped. Cut: two crossing sets of long slanted seams for the mail weave, the neck opening. Added: a flat leather neck band.",
            t, [M("Metal", [low, mid, up], .5), L("Leather", [lea], .65)])


if __name__ == "__main__":
    for k in sys.argv[1:] or TYPES:
        path, fn, c = TYPES[k]; about, t, layers = fn()
        d = ROOT / "norse/props" / path / "candidates"; d.mkdir(exist_ok=True)
        (d / f"c{c:02d}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
        print(path, f"c{c:02d}")
