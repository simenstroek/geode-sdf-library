"""SH13: Latin American redos and African kit pieces from reference sheets (20 types).
Usage: python tools/designs/sh13.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond, almond_ring
from ar04 import MUD, MUD_D, MUD_L, DARK, PALM, PALM_D, PALM_L, lumps, pinnacle
from ar05 import tags, M, walls, rod, trap, RUINS, TOWN
from he01 import spl
from sh06 import sp
from sh09 import shag
from he16 import up
import sh11

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        parts = p.split("/"); t = parts[-1]; TYPES[t] = p; FUN[t] = f; return f
    return deco
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def tube(n, pts, r, c, z=0, **k): return spl(n, [(x, y, z, r) for x, y in pts], c, **k)
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
MUDM, WOODM = M("mud"), M("log")
SAHEL = {"setting": ["home", "town"]}
ST, ST_D, ST_L = "#c6b79a", "#9c8d71", "#d6c9ad"
LIME = M("limestone")


# ================================================================ PART 1
@design("latin_american/architecture/fences/railing_scroll_iron")
def railing_scroll_iron():
    iron, hi = "#585a5f", "#80838a"; W, r = .66, .018; v0 = .67
    fr = [bx("top", -.99, .99, 1.225, 1.29, -.038, .038, iron), bx("top_bead", -.99, .99, 1.28, 1.315, -.052, .052, hi, .1), bx("bottom", -.99, .99, .055, .115, -.032, .032, iron),
          grp("ends", [bx("half", .968, .99, 0, 1.25, -.028, .028, iron)], mirror="x"),
          grp("posts", [bx("p", -.022, .022, 0, 1.25, -.026, .026, iron)], at=[0, 0, 0], repeat=lin(2, 1, 1, W, 0, 0))]
    quad = [sp(.185, .43, .10, 1.3, 0, 1, r, lead=[(.008, .165), (.075, .20), (.17, .26), (.255, .33)], t1=r*.92, core=.22),
            sp(.10, .088, .068, 1.2, 270, 1, r, lead=[(.008, .018), (.055, .016)], t1=r*.92, core=.25)]
    k = []
    for q, pts in enumerate(quad):
        for sx in (1, -1):
            for sy in (1, -1): k.append(spl(f"s{q}_{sx}_{sy}", [(sx*u, sy*v, 0, t) for u, v, t in pts], iron))
    bay = [bx("mid", -.019, .019, -v0, .56, -.022, .022, iron), bx("collar", -.045, .045, -.04, .04, -.034, .034, hi, .35),
           grp("ties", [bx("t", -.03, .03, .145, .19, -.028, .028, hi, .3)]), grp("ties2", [bx("t", -.03, .03, -.19, -.145, -.028, .028, hi, .3)]), *k]
    bays = grp("bays", bay, at=[0, v0, 0], repeat=lin(3, 1, 1, W, 0, 0))
    about = ("Mass: a top rail with a bead, a bottom rail, three equal bays of .66 m between upright bars, half bars at the ends. In every bay a middle bar with a mirrored pair of S scrolls above and below, meeting at a collar. "
             "Ends flat, so copies 1.98 m apart continue.")
    return about, tags("railing", ["iron railing", "scrolled railing", "balcony railing", "wrought iron fence", "fence"], "ground", {"Iron": M("wrought_iron")}, **TOWN), [L("Iron", fr+[bays], .45, .8)]


@design("latin_american/architecture/carvings/niche_shell")
def niche_shell():
    C, CL_, CD, CDD = "#c06e52", "#d4866a", "#a45a44", "#8e4c3a"
    sy = .88; ow = .27; zf = .17
    def disc(n, y, r, z0, z1, c, **k): return cyl(n, R([0, y, (z0+z1)/2]), r, r4(z1-z0), c, axis="z", **k)
    body = [bx("mass", -.385, .385, .38, sy, -.11, zf, C, .02), grp("headm", [disc("h", sy, .385, -.11, zf, C), bx("low", -1, 1, sy-1, sy-.005, -1, 1, C, mode="sub")]),
            grp("recess", [cyl("c", R([0, (.40+sy)/2, zf+.01]), ow, r4(sy-.40), CD)], mode="sub"),
            grp("shellcut", [disc("d", sy, ow, .02, .5, CDD), bx("low", -1, 1, sy-1, sy+.005, -1, 1, CDD, mode="sub")], mode="sub")]
    ribs = []
    for i in range(9):
        a = -80+20*i
        ribs.append(grp(f"flute{i}", [S("sphere", "f", [0, .135, .055], [.088, .26, .085], CL_, rotate=[17, 0, 0]), ball("lobe", [0, .232, .092], [.108, .085, .09], CL_)], at=[0, sy+.015, .0], rotate=[0, 0, -a]))
    ribs += [ball("hinge", [0, sy+.035, .09], [.11, .09, .11], CL_), ball("eye", [0, sy+.035, .14], [.06, .055, .04], C)]
    frame = [grp("arch", [disc("o", sy, .40, zf-.03, zf+.075, CL_, round=.1), disc("i", sy, ow+.015, -1, 1, CL_, mode="sub"), bx("low", -1, 1, sy-1, sy, -1, 1, CL_, mode="sub"),
                          grp("groove", [disc("o", sy, .357, zf+.055, .6, CD), disc("i", sy, .327, -1, 1, CD, mode="sub")], mode="sub")]),
             grp("jambs", [bx("j", ow+.015, .385, .40, sy-.05, zf-.03, zf+.055, CL_, .08), bx("panel", ow+.045, .355, .47, sy-.11, zf+.035, .4, CD, mode="sub"),
                           bx("impost", ow-.005, .43, sy-.055, sy-.012, -.02, zf+.095, C, .15), bx("impost_top", ow-.02, .445, sy-.015, sy+.025, -.02, zf+.11, CL_, .2)], mirror="x"),
             bx("lintel", -ow, ow, sy-.025, sy+.02, .0, zf+.02, C, .2)]
    front = lambda n, kids: grp(n, [*kids, bx("back", -1, 1, -1, 2, -1, -.11, C, mode="sub")])
    bowl = [[0, .12], [.06, .13], [.09, .155], [.19, .185], [.27, .23], [.31, .28], [.325, .325], [0, .326]]
    low = [front("sill", [S("cylinder", "s", [0, .375, .07], [.90, .075, .66], CL_, round=.12), S("cylinder", "s2", [0, .33, .06], [.80, .03, .56], C)]),
           front("corbel", [lathe("bowl", [0, 0, .03], bowl, C)]), ball("knop", [0, .10, .03], [.13, .09, .13], CL_), ball("tip", [0, .048, .03], [.065, .065, .065], C),
           bx("dish", -.2, .2, .40, .45, .02, .3, CD, .9, mode="sub")]
    about = "Mass: a block of red clay plaster with a round head. Cut: a deep half round recess, a sunk shell field in the half dome, a groove in the arch and panels in the jambs. Added: nine ribbed shell flutes, imposts, a half round sill on a bowl corbel with a drop."
    return about, tags("niche", ["shell niche", "wall niche", "statue niche", "shrine niche", "alcove"], "wall", {"Plaster": M("plaster", finish=["painted"], hollow=True)}, **TOWN), [L("Plaster", body+ribs+frame+low, .9)]


@design("latin_american/architecture/buildings/house_inca_thatch")
def house_inca_thatch():
    about, tg, layers = sh11.FUN["house_inca_thatch"]()
    A = 48; hw, hd, eave = 2.25, 1.65, 2.95; apex = eave+hd*math.tan(math.radians(A))
    pal = {"#c6a45f": "#a98c58", "#b48f4c": "#94784a", "#d5b976": "#bea06a", "#8f7240": "#75603c", "#a8874a": "#8e7246", "#9c7c42": "#866b42", "#b3924f": "#97794a"}
    def tint(x):
        if "color" in x: x["color"] = pal.get(x["color"], x["color"])
        if x.get("name", "").startswith(("straw", "verge")) and "rotate" in x: x["rotate"][1] = r4(x["rotate"][1]*.2)
        for c in x.get("children", []): tint(c)
        return x
    f = 2.0; half = (hw+.34)/f; sl = 1.44
    tiers = ((.80, sl, .09), (.40, 1.04, .17), (0, .62, .25))
    def side(n): return [shag(f"{n}{i}", half, z0, z1, y, i) for i, (z0, z1, y) in enumerate(tiers)]
    H = apex+.05
    slope = lambda n, s: grp(n, up(side(n), f) if s > 0 else [grp("turned", up(side(n), f), rotate=[0, 180, 0])], at=[0, r4(H), 0], rotate=[s*A, 0, 0])
    ridge = [cyl("ridge", [0, r4(H+.42), 0], .27, 2*(hw+.31), "#94784a", axis="x", round=.5),
             cyl("tie", [0, r4(H+.42), 0], .30, .16, "#75603c", axis="x", round=.5, repeat=lin(6, 1, 1, .8, 0, 0))]
    straw = [tint(slope("front", 1)), tint(slope("back", -1)), *ridge]
    about = "Mass: a small house of fitted stones with two steep gables under a thick shaggy straw thatch in three overlapping tiers, each with a hairy ragged edge of pointed straws, a rolled ridge with ties. Cut: a trapezoid door with a stone lintel, niche windows in the gables. Empty inside."
    return about, tg, [layers[0], L("Thatch", straw, .97)]


@design("african/architecture/roofs/pinnacle_beams")
def pinnacle_beams():
    prof = [[.40, 0], [.445, .04], [.46, .13], [.45, .26], [.425, .40], [.385, .54], [.335, .68], [.275, .81], [.21, .93], [.14, 1.04], [.075, 1.12], [.03, 1.165], [0, 1.18]]
    mud = [lathe("cone", [0, .59, 0], [[r, r4(y-.59)] for r, y in prof], MUD)]
    rng = random.Random(4)
    for i in range(12):
        a, y = rng.uniform(0, 360), rng.uniform(.1, .8); rr = .46-.32*max(0, y-.25); d = rng.uniform(.14, .22)
        mud.append(ball(f"l{i}", R([(rr-d*.47)*cos(a), y, (rr-d*.47)*sin(a)]), [d]*3, MUD, blend=.08))
    wood = []
    for i, a in enumerate((20, 100, 195, 285)):
        y = (.46, .40, .47, .42)[i]; u = (cos(a), sin(a))
        wood += [rod(f"beam{i}", [.15*u[0], y, .15*u[1]], [.62*u[0], y+.015, .62*u[1]], .062, PALM, round=.2),
                 rod(f"core{i}", [.5*u[0], y+.011, .5*u[1]], [.627*u[0], y+.015, .627*u[1]], .028, PALM_L)]
    about = "Mass: one bullet shaped earth cone, turned from a smooth profile, softened by faint blended swellings. Added: four palm beam ends poking out of its lower half."
    return about, tags("pinnacle", ["earth pinnacle", "mud cone", "roof spire", "djenne pinnacle", "toron cone"], "roof", {"Mud": MUDM, "Wood": WOODM}, **SAHEL), [L("Mud", mud, .97), L("Wood", wood, .85)]


def ends(c): return box("ends", [0, 1.5, 0], [3.0, 5, 3], c, mode="intersect")


@design("african/architecture/walls/parapet_stepped_af")
def parapet_stepped():
    mud = [bx("body", -1.6, 1.6, 0, .86, -.23, .23, MUD, .05)]
    for i, (x0, y1) in enumerate(((1.22, 1.42), (.95, 1.20), (.68, 1.02))):
        mud.append(grp(f"step{i}", [bx("s", x0, 1.62, .7, y1, -.23+.004*i, .23-.004*i, MUD, .12)], mirror="x"))
    mud += [bx("ledge", -1.6, 1.6, .50, .62, -.31, .31, MUD_L, .2),
            *lumps("lump", 12, [-1.0, -.2, .6, 1.1], .72, .78, .23, MUD, (.5, .2), .014, .09),
            *lumps("lumpl", 13, [-.7, .35], .1, .25, .23, MUD, (.7, .3), .014, .09)]
    tooth = [bx("a", -.115, .115, .37, .505, .2, .34, MUD_L, .08), bx("b", -.06, .06, .23, .38, .2, .33, MUD_L, .08)]
    mud.append(grp("teeth", [grp("t", tooth, repeat=lin(10, 1, 1, .30, 0, 0))], mirror="z"))
    mud.append(ends(MUD))
    about = "Mass: a low earth parapet .46 thick that steps up three times to both ends, so two copies side by side make a stepped merlon. Added: a projecting ledge and a row of stepped teeth under it on both faces. Ends flat and square at x +-1.5."
    return about, tags("parapet", ["stepped parapet", "roof edge", "crenellation", "toothed band", "mud battlement"], "ground", {"Mud": MUDM}, sockets=walls(1.5), **SAHEL), [L("Mud", mud, .97)]


@design("african/architecture/walls/buttress_ribbed")
def buttress_ribbed():
    mud = [trap("core", 1.80, 1.46, 0, 1.38, .60, MUD_D, z=-.05), spl("top", [(-.46, 1.04, -.1, .17), (-.2, 1.18, -.1, .19), (.25, 1.2, -.1, .19), (.48, 1.1, -.1, .17)], MUD_D, .04)]
    for i, (x, top) in enumerate(((-.66, 1.54), (-.22, 1.76), (.22, 1.78), (.66, 1.60))):
        lean = -.08*x
        pts = [(x*1.12, -.1, .40, .20), (x*1.06, .5, .36, .19), (x+lean*.3, 1.0, .29, .178), (x+lean*.6, top-.30, .23, .172), (x+lean, top-.16, .08, .16), (x+lean, top-.19, -.12, .16), (x+lean, top-.42, -.27, .15)]
        mud.append(spl(f"rib{i}", pts, MUD, .025))
        mud.append(spl(f"rib{i}_back", [(x+lean, top-.42, -.27, .15), (x*1.08, -.1, -.27, .16)], MUD, .025))
    mud += [ball("l1", [-.45, .5, .2], [.3, .5, .2], MUD_D, blend=.08), ball("l2", [.45, .9, .18], [.25, .5, .2], MUD_D, blend=.08),
            bx("floor", -2, 2, -1, 0, -2, 2, MUD, mode="sub"), bx("back", -2, 2, -1, 3, -2, -.37, MUD, mode="sub"),
            box("crack", [0, .62, 0], [2.4, .008, 1.6], MUD_D, rotate=[0, 0, 4], mode="seam", blend=.011)]
    about = "Mass: a battered earth block with a flat back. Added: four thick rounded ribs that run up the face, arch over the top and down behind, the middle two higher. A shallow drying crack."
    return about, tags("buttress", ["earth buttress", "ribbed buttress", "mud pier", "wall support"], "ground", {"Mud": M("mud", hollow=True)}, **SAHEL), [L("Mud", mud, .97)]


@design("african/architecture/walls/parapet_merlons")
def parapet_merlons():
    mud = [bx("body", -1.6, 1.6, 0, .72, -.23, .23, MUD, .05), bx("foot", -1.6, 1.6, 0, .14, -.26, .26, MUD_D, .3, blend=.05)]
    for i in range(5):
        x = -1.2+.6*i; lean = (-2.5, 1.5, -1, 2.5, -1.5)[i]; h = (.60, .64, .58, .62, .61)[i]
        mud.append(grp(f"m{i}", [trap("s", .50, .30, -.06, h-.16, .455, MUD), cyl("tip", [0, h-.17, 0], .15, .455, MUD, axis="z", round=.12)], at=[x, .68, 0], rotate=[0, 0, lean], blend=.04))
    mud += [*lumps("lump", 21, [-1.05, -.3, .45, 1.1], .2, .6, .23, MUD, (.6, .35), .02, .1), ends(MUD),
            box("crack", [0, .34, 0], [3.3, .008, 1], MUD_D, rotate=[0, 0, -1.6], mode="seam", blend=.012)]
    about = "Mass: a low earth wall .46 thick crowned by five rounded pointed merlons at .6 m, each leaning a little. Soft blended swellings and a drying crack. Ends flat and square at x +-1.5 with half a gap, so copies repeat."
    return about, tags("parapet", ["merlons", "crenellation", "rounded battlement", "mud wall top", "roof edge"], "ground", {"Mud": MUDM}, sockets=walls(1.5), **SAHEL), [L("Mud", mud, .97)]


@design("african/architecture/arches/arch_ogee")
def arch_ogee():
    prof = [(1.72, .70), (1.88, .69), (2.02, .63), (2.12, .52), (2.19, .38), (2.25, .23), (2.33, .11), (2.45, .0)]
    def hole(n, grow, z0, z1, c, **k):
        kids = [bx("low", -(.70+grow), .70+grow, -.1, prof[0][0]+.002, z0, z1, c)]
        for i, ((ya, wa), (yb, wb)) in enumerate(zip(prof, prof[1:])):
            kids.append(trap(f"t{i}", 2*(wa+grow), max(.004, 2*(wb+grow)), ya, yb+.002, z1-z0, c, z=(z0+z1)/2))
        return grp(n, kids, **k)
    W2, H, d = 1.12, 2.86, .17
    body = [bx("mass", -W2, W2, 0, H, -d, d, ST, .03)]
    fields = [bx("sp", -1.0, 1.0, 1.80, H-.12, d-.045, 1, ST_D), grp("jf", [bx("j", .80, 1.0, .12, 1.62, d-.045, 1, ST_D)], mirror="x")]
    body.append(grp("fields", [grp("front", fields), grp("back", [grp("turn", fields, rotate=[0, 180, 0])])], mode="sub"))
    bead = [(.745, 0), (.745, 1.72), (.735, 1.89), (.67, 2.05), (.56, 2.165), (.41, 2.235), (.26, 2.29), (.14, 2.375), (0, 2.53)]
    def half(z):
        out = [tube("arch_bead", [(x, y) for x, y in bead[1:]], .042, ST_L, z=z)]
        out.append(bx("jamb_bead", .715, .79, 0, 1.73, z-.04, z+.02, ST_L, .3))
        out.append(bx("outer_bead", 1.01, 1.07, .06, H-.06, z-.04, z+.012, ST_L, .2))
        def curl(n, cx, cy, r, a0, hand, lead=()): return spl(n, [(x, y, z-.012, t) for x, y, t in sp(cx, cy, r, 1.35, a0, hand, .027, lead=lead, t1=.024, core=.2, per=10)], ST_L)
        # spandrel vine
        out += [curl("s1", .87, 2.56, .135, 180, 1, lead=[(.80, 1.82), (.76, 2.20)]), curl("s2", .55, 2.57, .12, 0, -1, lead=[(.75, 2.33), (.69, 2.46)]),
                curl("s3", .30, 2.53, .10, 180, -1, lead=[(.42, 2.34), (.23, 2.40)]), curl("s4", .12, 2.64, .075, 180, 1, lead=[(.02, 2.56)]), curl("s5", .88, 2.20, .085, 90, 1, lead=[(.80, 2.02)])]
        for j, y in enumerate((.33, .72, 1.11, 1.50)):
            s = 1 if j % 2 else -1
            out.append(curl(f"j{j}", .90+.005*s, y, .082, 90-90*s, s, lead=[(.90-.075*s, y-.29), (.90-.092*s, y-.15)]))
            out.append(ball(f"leaf{j}", [.90-.055*s, y+.14, z-.012], [.075, .10, .05], ST_L))
        return grp(f"half{z}", out, mirror="x")
    body += [half(d-.005), half(-d+.005), hole("opening", 0, -.6, .6, ST_D, mode="sub"),
             grp("joint", [bx("j", -2, 2, 1.63, 1.65, -1, 1, ST_D)], mode="seam", blend=.018),
             bx("chip", 1.08, 1.2, 2.78, 2.95, .1, .3, ST_D, mode="sub"), bx("floor", -2, 2, -1, 0, -1, 1, ST, mode="sub")]
    about = "Mass: a square stone frame. Cut: an ogee pointed opening, sunk fields on both faces in the spandrels and jambs. Added: a bead following the ogee and curling vine scrolls in the fields. A joint where the lintel rests on the jambs."
    return about, tags("arch", ["pointed arch", "ogee arch", "carved doorway", "stone archway", "swahili arch"], "opening", {"Stone": LIME},
                       cut={"shape": "pointed", "at": [0, 0, 0], "size": [1.74, 2.66], "rise": .9}, setting=["home", "palace"]), [L("Stone", body, .9)]


@design("african/architecture/windows/screen_stone_flower")
def screen_flower():
    d = .15
    body = [bx("slab", -.50, .50, 0, 1.0, -d/2, d/2, ST, .06), bx("open", -.39, .39, .11, .89, -1, 1, ST_D, mode="sub")]
    bars = [grp("ring", [cyl("o", [0, 0, 0], .125, d-.028, ST_L, axis="z", round=.1)])]
    for i in range(8):
        diag = i % 2; b = .235 if diag else .168; a = .082 if diag else .070
        bars.append(grp(f"p{i}", [almond_ring("petal", [0, .085+b, 0], a, b, .04, d-.035-.003*diag, ST_L)], rotate=[0, 0, 45*i]))
    arcs = [grp(f"e{i}", [grp("a", [cyl("o", [0, .50, 0], .205, d-.045, ST_L, axis="z"), cyl("i", [0, .50, 0], .165, 1, ST_D, axis="z", mode="sub"), bx("in", -1, 1, -1, .41, -1, 1, ST_L, mode="intersect")])], rotate=[0, 0, 90*i]) for i in range(4)]
    web = grp("web", bars+arcs+[cyl("eye", [0, 0, 0], .068, 1, ST_D, axis="z", mode="sub")], at=[0, .5, 0])
    clip = grp("lattice", [web, bx("clip", -.40, .40, .10, .90, -1, 1, ST_L, mode="intersect")])
    wear = [box("chip", [.5, .03, .08], [.09, .09, .08], ST_D, rotate=[20, 30, 45], mode="sub"), box("chip2", [-.49, .99, .08], [.06, .06, .06], ST_D, rotate=[45, 30, 10], mode="sub")]
    about = "Mass: a square stone slab. Cut: a square opening. Added: an openwork flower: a middle ring, four short and four long pointed petal rings, and an arc on each side. Pierced right through."
    return about, tags("window", ["stone screen", "pierced window", "flower window", "lattice window", "jali"], "opening", {"Stone": LIME},
                       cut={"shape": "rect", "at": [0, .055, 0], "size": [.89, .89]}, setting=["home", "palace"]), [L("Stone", body+[clip]+wear, .9)]


@design("african/architecture/interior/niche_coral")
def niche_coral():
    body = [bx("slab", -.42, .42, 0, 1.08, -.15, .12, ST, .06),
            bx("sunk", -.31, .31, .09, .98, .075, 1, ST, mode="sub")]
    def head(n, z0, z1, c, **k):
        d = z1-z0; zc = (z0+z1)/2
        return grp(n, [bx("low", -.21, .21, .19, .57, z0, z1, c),
                       grp("lobes", [cyl("l", [.10, .575, zc], .112, d, c, axis="z", mirror="x")]),
                       cyl("mid", [0, .655, zc], .12, d, c, axis="z"), trap("tip", .15, .004, .73, .86, d, c, z=zc)], **k)
    body += [head("niche", -.085, 1, ST_D, mode="sub"),
             grp("cusps", [bx("k", .165, .23, .49, .53, -.085, .07, ST_L, .2)], mirror="x"),
             bx("sill", -.34, .34, .13, .20, -.05, .19, ST_L, .2)]
    rng = random.Random(6)
    for i in range(34):
        x, y = rng.choice([-1, 1])*rng.uniform(.33, .41), rng.uniform(.04, 1.04)
        if i % 3 == 0: x, y = rng.uniform(-.39, .39), rng.choice([rng.uniform(.02, .06), rng.uniform(1.01, 1.06)])
        body.append(ball(f"pit{i}", R([x, y, .128]), R([rng.uniform(.018, .045), rng.uniform(.012, .035), .026]), ST_D, mode="sub"))
    for i, (x, y) in enumerate(((-.42, .7), (.42, .25), (.2, 1.09), (-.3, 0))):
        body.append(box(f"chip{i}", [x, y, .12], [.07, .07, .07], ST_D, rotate=[35, 40, 20+i*15], mode="sub"))
    about = "Mass: a thick block of pale coral stone. Cut: a sunk rectangle, a deep niche with a lobed pointed head, pits and chips. Added: a cusp on each side of the niche and a projecting sill."
    return about, tags("niche", ["wall niche", "coral niche", "lamp niche", "alcove", "shelf niche"], "wall", {"Stone": LIME}, setting=["home", "palace"]), [L("Stone", body, .95)]



# ================================================================ PART 2
WD, WDD, WDL, WDG = "#8a5a39", "#4f3220", "#ab764a", "#5c3a26"
FE, FE_L = "#4c4e52", "#777b80"
def timber(n, x0, x1, y0, y1, z0, z1, c=WD, rd=.12, **k): return bx(n, x0, x1, y0, y1, z0, z1, c, rd, **k)
def hinge(pivot): return {"layers": ["Wood_leaf"], "joint": "hinge", "pivot": pivot, "axis": [0, 1, 0]}


@design("african/architecture/columns/capital_scroll_af")
def capital_scroll():
    k = [cyl("shaft", [0, .12, 0], .245, .24, ST, round=.05), cyl("astragal", [0, .255, 0], .29, .075, ST_L, round=.4), cyl("fillet", [0, .30, 0], .262, .04, ST_D),
         lathe("bell", [0, .53, 0], [[0, -.235], [.235, -.23], [.23, -.05], [.25, .08], [.30, .18], [.335, .215], [0, .22]], ST),
         bx("necking", -.34, .34, .735, .775, -.34, .34, ST_D, .05), bx("abacus", -.40, .40, .77, .88, -.40, .40, ST_L, .08)]
    def leaf(n, a, y0, h, out, w):
        pts = [(.225, y0, 0, w*.5), (.262, y0+h*.45, 0, w*.55), (.29, y0+h*.82, 0, w*.5), (.29+out*.7, y0+h, 0, w*.42), (.29+out, y0+h*.86, 0, w*.36)]
        return grp(n, [spl("blade", pts, ST_L), spl("rib", [(x+w*.52, y, 0, .011) for x, y, z, r in pts[:-2]], ST_D, mode="sub"),
                       spl("lip", [(.29+out*.9, y0+h*.9, -w*.3, .022), (.29+out, y0+h*.82, 0, .026), (.29+out*.9, y0+h*.9, w*.3, .022)], ST_L)], rotate=[0, -a, 0])
    k += [leaf(f"low{i}", 45*i+22.5, .29, .19, .065, .088) for i in range(8)]
    k += [leaf(f"high{i}", 45*i, .31, .31, .07, .082) for i in range(8)]
    for i in range(4):
        a = 45+90*i
        pts = sp(.40, .635, .135, 1.45, 90, -1, .042, lead=[(.24, .44), (.27, .63), (.32, .74)], t1=.030, core=.18, per=12)
        k.append(grp(f"volute{i}", [spl("curl", [(u, y, 0, t) for u, y, t in pts], ST_L), cyl("web", [.40, .635, 0], .128, .05, ST_D, axis="z"), ball("eye", [.40, .635, 0], [.05, .05, .09], ST_L)], rotate=[0, -a, 0]))
        small = [grp(f"s{sx}", [spl("c", [(sx*u, y, 0, t) for u, y, t in sp(.072, .66, .058, 1.25, 90, -1, .022, lead=[(.012, .56), (.025, .68)], t1=.018, core=.2, per=10)], ST_L)]) for sx in (1, -1)]
        k.append(grp(f"face{i}", [grp("m", small, at=[0, 0, .315]), ball("flower", [0, .735, .36], [.085, .075, .06], ST_D)], rotate=[0, 90*i, 0]))
    k += [box("chip", [.40, .88, .40], [.07, .07, .07], ST_D, mode="sub", rotate=[35, 45, 20]), box("chip2", [-.24, 0, .06], [.07, .07, .07], ST_D, mode="sub", rotate=[45, 20, 45])]
    about = "Mass: a stump of shaft, a ring, a turned bell and a square abacus slab. Added: two rows of eight curled leaves, four big corner volutes and a pair of small curls with a flower on each face."
    return about, tags("capital", ["column capital", "scrolled capital", "corinthian capital", "pillar top", "stone capital"], "surface", {"Stone": LIME}, setting=["ruins", "palace"]), [L("Stone", k, .85)]


@design("african/architecture/doors/door_carved_figures")
def door_carved():
    hw = .47
    fr = [timber("post", hw, hw+.105, 0, 1.95, -.085, .085, WD, .1, mirror="x"),
          timber("head", -hw-.02, hw+.02, 1.74, 1.865, -.07, .07), timber("sill", -hw-.02, hw+.02, .045, .17, -.07, .07)]
    for y in (1.803, .108):
        fr += [grp(f"marks{y}", [box("m", [0, y, 0], [.042, .042, .175], WDL, rotate=[0, 0, 45], repeat=lin(1, 1, 1))], repeat=lin(8, 1, 1, .112, 0, 0))]
    fr.append(grp("pegs", [cyl("p", [hw+.052, 1.0, 0], .022, .20, WDL, axis="z", round=.3, repeat=lin(1, 7, 1, 0, .27, 0))], mirror="x"))
    lf = [bx("slab", -hw+.004, hw-.004, .172, 1.738, -.04, .022, WDD)]
    z0, z1 = .018, .055
    lf += [bx(f"st{i}", x-.025, x+.025, .172, 1.738, z0, z1-.004, WD, .12) for i, x in enumerate((-.44, -.152, .152, .44))]
    lf += [bx("rt", -hw+.004, hw-.004, 1.69, 1.738, z0, z1, WD, .12), bx("rb", -hw+.004, hw-.004, .172, .22, z0, z1, WD, .12)]
    def bar(n, a, b, w=.036):
        dx, dy = b[0]-a[0], b[1]-a[1]
        return box(n, R([(a[0]+b[0])/2, (a[1]+b[1])/2, (z0+z1)/2]), R([math.hypot(dx, dy), w, z1-z0]), WDL, round=.15, rotate=[0, 0, r4(math.degrees(math.atan2(dy, dx)))])
    def motif(kind):
        a, b = .095, .115
        if kind == 0: return [bar("t", (-a, b), (a, b)), bar("b", (-a, -b), (a, -b)), bar("d", (-a, -b), (a, b)), bar("e", (-a, b), (a, -b))]
        if kind == 1: return [bar("h", (-a, b), (a, b), .042), bar("m", (-a, .02), (a, .02), .042), bar("l", (-a*.5, -.055), (a, -.055)), bar("s", (-a*.5, .02), (-a*.5, -b)), bar("u", (.02, b), (a, .05))]
        if kind == 2: return [bar("v", (-a*.6, b), (-a*.6, -b), .042), bar("z1", (-a*.6, b), (a, .0)), bar("z2", (a, .0), (-a*.6, -b*.3)), bar("z3", (-a*.3, -b*.4), (a, -b)), bar("f", (-a, -b), (a, -b))]
        return [bar("t", (-a, b), (a, b)), bar("l", (-a, b), (-a, -b)), bar("d", (-a, -b), (a, b*.6)), bar("f", (-a, -b), (a*.4, -b)), bar("k", (.0, .0), (a, -b*.7))]
    order = ((0, 0, 1, 3, 0), (2, 1, 3, 1, 2), (0, 0, 2, 3, 0))
    for c, x in enumerate((-.296, 0, .296)):
        for r in range(5):
            y = 1.543-.294*r
            lf.append(grp(f"m{c}{r}", motif(order[c][r]), at=[x, r4(y), 0]))
            if r: lf.append(bx(f"sep{c}{r}", x-.13, x+.13, y+.13, y+.162, z0, z1-.012, WD, .1))
    about = "Mass: a narrow door: two posts standing above a studded head and sill rail, and a plank leaf. Added on the leaf: four stiles, and in three columns bold raised geometric carvings: hourglasses, bars, zigzags and triangles. Hinged on the left."
    return about, tags("door", ["carved door", "wooden door", "dogon door", "tribal door", "granary door"], "opening", {"Wood": M("lumber"), "Wood_leaf": M("lumber")},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.04, 1.81]}, parts={"leaf": hinge([-hw, 0, 0])}, setting=["home"]), [L("Wood", fr, .8), L("Wood_leaf", lf, .8)]


@design("african/architecture/windows/window_pierced_wood")
def window_pierced_wood():
    hw = .56
    fr = [timber("jamb", hw, hw+.11, .07, 1.17, -.09, .09, mirror="x"), timber("head", -.77, .77, 1.14, 1.29, -.12, .12, WD, .08), timber("sill", -.75, .75, 0, .12, -.13, .13, WD, .08)]
    def rosette(n, x, y):
        t = .046
        kids = [almond_ring(f"d{i}", [.092*cos(45+90*i), .092*sin(45+90*i), 0], .036, .10, .026, t, WDL, rotate=[0, 0, -45+90*i]) for i in range(4)]
        kids += [almond(f"a{i}", [.078*cos(90*i), .078*sin(90*i), 0], .026, .072, t-.004, WD, rotate=[0, 0, -90+90*i]) for i in range(4)]
        kids += [box("hub", [0, 0, 0], [.066, .066, t+.01], WDL, rotate=[0, 0, 45]), bx("cx", -.17, .17, -.01, .01, -.017, .017, WD), bx("cy", -.01, .01, -.2, .2, -.017, .017, WD)]
        return grp(n, kids, at=[r4(x), r4(y), .0])
    leaves, metal = [], []
    for s in (1, -1):
        def t_(n, xa, xb, ya, yb, z, c=WD): return timber(n, min(s*xa, s*xb), max(s*xa, s*xb), ya, yb, -z, z, c)
        x0, x1 = .004, hw-.004; cx = s*(x0+x1)/2
        k = [t_("in", x0, x0+.075, .122, 1.138, .035), t_("out", x1-.075, x1, .122, 1.138, .035), t_("top", x0, x1, 1.063, 1.138, .032), t_("mid", x0, x1, .59, .67, .032), t_("bot", x0, x1, .122, .197, .032)]
        for j, (ya, yb) in enumerate(((.197, .59), (.67, 1.063))):
            ym = (ya+yb)/2
            k.append(grp(f"lat{j}", [grp("r", [rosette("a", cx, ym+.098), rosette("b", cx, ym-.098)]), bx("clip", cx-(x1-x0)/2+.07, cx+(x1-x0)/2-.07, ya-.008, yb+.008, -1, 1, WD, mode="intersect")]))
        k += [bx(f"hg{j}", min(s*(x1-.035), s*(x1+.012)), max(s*(x1-.035), s*(x1+.012)), y-.06, y+.06, .02, .055, WDD, .2) for j, y in enumerate((.35, .93))]
        leaves.append(grp(f"leaf{s}", k))
    about = "Mass: a timber window frame with a long head and sill. Two shutter leaves, each with two openwork panels of carved rosettes, pierced right through."
    parts = {"left": {"layers": ["Wood_left"], "joint": "hinge", "pivot": [-hw, .63, .04], "axis": [0, 1, 0]}, "right": {"layers": ["Wood_right"], "joint": "hinge", "pivot": [hw, .63, .04], "axis": [0, 1, 0]}}
    return about, tags("window", ["pierced shutters", "lattice window", "wooden shutters", "carved window", "screen window"], "opening", {"Wood": M("lumber"), "Wood_left": M("lumber"), "Wood_right": M("lumber")},
                       cut={"shape": "rect", "at": [0, .06, 0], "size": [1.23, 1.15]}, parts=parts, setting=["home"]), [L("Wood", fr, .8), L("Wood_left", [leaves[1]], .8), L("Wood_right", [leaves[0]], .8)]


def door_frame(hw, H):
    return [timber("jamb", hw, hw+.12, .08, H+.02, -.09, .09, mirror="x"), timber("head", -hw-.24, hw+.24, H, H+.14, -.12, .12, WD, .08), timber("sill", -hw-.22, hw+.22, 0, .10, -.13, .13, WD, .08)]


def keeper(n, x, y, z):
    """A wooden staple standing on a face, the bolt running through it."""
    return grp(n, [bx("o", x-.038, x+.038, y-.105, y+.105, z-.01, z+.10, WDL, .3), bx("hole", -3, 3, y-.047, y+.047, z+.018, z+.076, WDD, mode="sub")])


@design("african/architecture/doors/door_bolt_carved")
def door_bolt():
    hw, H = .55, 1.90
    fr = door_frame(hw, H)+[keeper("keep", hw+.06, 1.02, .085)]
    lf = [bx("slab", -hw+.004, hw-.004, .102, H-.002, -.042, .012, WDD)]
    z0, z1 = .008, .05
    for n, (x0, x1) in enumerate(((-hw+.004, -hw+.12), (-.06, .06), (hw-.12, hw-.004))): lf.append(timber(f"st{n}", x0, x1, .102, H-.002, z0, z1, WD, .08))
    for n, (y0, y1) in enumerate(((.102, .26), (.88, 1.16), (H-.14, H-.002))): lf.append(timber(f"rl{n}", -hw+.006, hw-.006, y0, y1, z0, z1-.004, WD, .08))
    for i, x in enumerate((-.245, .245)):
        for j, (ya, yb) in enumerate(((.26, .88), (1.16, H-.14))):
            ym, h = (ya+yb)/2, yb-ya
            def diag(nm, ang, m): return grp(nm, [box("b", [0, 0, 0], [.027, 1.4, .03], WDL, rotate=[0, 0, ang])], repeat=lin(m, 1, 1, .175, 0, 0))
            knot = [diag("p", 36, 7), diag("q", -36, 7), bx("clip", -.15, .15, -h/2+.04, h/2-.04, -1, 1, WDL, mode="intersect")]
            lf.append(grp(f"knot{i}{j}", knot, at=[x, ym, .02]))
            for q in (-.135, .135):
                lf.append(grp(f"boss{i}{j}{q}", [box("o", [0, 0, 0], [.092, .092, .044], WD, rotate=[0, 0, 45]), box("i", [0, 0, 0], [.04, .04, .058], WDL, rotate=[0, 0, 45])], at=R([x, ym+q*(h/.62), .026])))
            lf.append(grp(f"rim{i}{j}", [bx("o", -.166, .166, -h/2+.018, h/2-.018, .008, .044, WD, .1), bx("h", -.138, .138, -h/2+.046, h/2-.046, -1, 1, WDD, mode="sub")], at=[x, ym, 0]))
    lf += [keeper("k1", .09, 1.02, z1-.004), keeper("k2", .40, 1.02, z1-.004)]
    bolt = [timber("bar", -.02, hw+.14, .985, 1.055, .072, .122, WDL, .2), timber("grip", .20, .27, .90, 1.095, .098, .15, WD, .3), timber("foot", .14, .27, .875, .93, .096, .14, WD, .3)]
    about = "Mass: a timber frame with a long head and sill, a leaf of stiles and rails round four sunk panels of carved interlace. Added: a wooden bar lock that slides through two staples into a keeper on the frame. The leaf is hinged on the left."
    parts = {"leaf": hinge([-hw, 0, 0]), "bolt": {"layers": ["Wood_bolt"], "joint": "slide", "pivot": [.1, 1.02, .097], "axis": [1, 0, 0], "on": "leaf"}}
    return about, tags("door", ["carved door", "wooden door with bolt", "swahili door", "locked door", "panelled door"], "opening", {"Wood": M("lumber"), "Wood_leaf": M("lumber"), "Wood_bolt": M("lumber")},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.22, 1.97]}, parts=parts, setting=["home"]), [L("Wood", fr, .8), L("Wood_leaf", lf, .8), L("Wood_bolt", bolt, .7)]


@design("african/architecture/doors/door_z_brace")
def door_z():
    hw, H = .60, 1.88
    fr = door_frame(hw, H)+[keeper("keep", hw+.06, 1.02, .085)]
    lf = [bx("slab", -hw+.004, hw-.004, .102, H-.002, -.045, .012, WD), box("joints", [0, 1.0, .012], [.012, 3, .09], WDD, mode="seam", blend=.022, chamfer=True, repeat=lin(6, 1, 1, (2*hw)/7, 0, 0))]
    ya, yb, xa, xb = .36, 1.60, -hw+.07, hw-.09
    L_ = math.hypot(xb-xa, yb-ya-.12); ang = math.degrees(math.atan2(yb-ya-.12, xb-xa))
    lf += [timber("low", -hw+.03, hw-.04, ya-.065, ya+.065, .006, .056, WDL, .1), timber("high", -hw+.03, hw-.04, yb-.065, yb+.065, .006, .056, WDL, .1),
           box("brace", R([(xa+xb)/2, (ya+yb)/2, .029]), R([L_+.02, .12, .046]), WDL, round=.1, rotate=[0, 0, r4(ang)])]
    lf += [keeper("k1", .34, 1.02, .008)]
    metal = []
    for j, y in enumerate((ya, yb)):
        metal += [bx(f"strap{j}", -hw+.004, -hw+.60, y-.028, y+.028, .052, .07, FE, .2), cyl(f"tip{j}", [-hw+.60, y, .061], .042, .018, FE, axis="z"),
                  cyl(f"knuckle{j}", [-hw+.004, y, .062], .033, .15, FE_L, round=.3), bx(f"plate{j}", -hw+.02, -hw+.10, y-.06, y+.06, .05, .066, FE, .1),
                  grp(f"nails{j}", [ball("n", [-hw+.29, y, .072], [.04, .04, .03], FE_L, repeat=lin(3, 1, 1, .17, 0, 0))])]
    bolt = [timber("bar", .13, hw+.14, .985, 1.055, .070, .116, WDL, .2), ball("knob", [.15, 1.02, .12], [.07, .07, .06], WDL)]
    about = "Mass: a timber frame with a long head and sill and a leaf of seven planks. Added: a Z of two ledges and a brace, two iron strap hinges, a wooden sliding bar with its staple and keeper."
    parts = {"leaf": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [-hw, 0, .06], "axis": [0, 1, 0]}, "bolt": {"layers": ["Wood_bolt"], "joint": "slide", "pivot": [.4, 1.02, .093], "axis": [1, 0, 0], "on": "leaf"}}
    return about, tags("door", ["plank door", "z brace door", "barn door", "wooden door", "shed door"], "opening",
                       {"Wood": M("lumber"), "Wood_leaf": M("lumber"), "Metal_leaf": M("iron", hollow=True), "Wood_bolt": M("lumber")},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.32, 1.95]}, parts=parts, setting=["home", "farm"]), [L("Wood", fr, .8), L("Wood_leaf", lf, .8), L("Metal_leaf", metal, .5, .9), L("Wood_bolt", bolt, .7)]


EB, EB_D, EB_L = "#b98a58", "#8a6038", "#cda06c"


@design("african/architecture/doors/doorway_earth_relief")
def doorway_relief():
    W2, H, ow, oh, d = 1.14, 2.62, .52, 1.98, .29
    body = [bx("mass", -W2, W2, 0, H, -d, d, EB, .04)]
    cells = []
    c = .34
    for i, y in enumerate([.06+c*j for j in range(6)]):
        cells.append((.92, y+c/2, .32, c, i % 2))
    jambs = [(s*.92, y, .32, c, (o if s > 0 else 1-o)) for _, y, w, h, o in cells for s in (1, -1)]
    top = [(x, 2.33, .44, .42, i % 2) for i, x in enumerate((-.88, -.44, 0, .44, .88))]
    field = [bx("j", .76, 1.08, .06, 2.10, d-.04, 1, EB_D), bx("jn", -1.08, -.76, .06, 2.10, d-.04, 1, EB_D), bx("t", -1.10, 1.10, 2.12, 2.54, d-.04, 1, EB_D)]
    body.append(grp("fields", [grp("front", field), grp("back", [grp("turn", field, rotate=[0, 180, 0])])], mode="sub"))
    pat = []
    for n, (x, y, w, h, o) in enumerate(jambs+top):
        a = 45 if o else -45
        kids = [grp("stripes", [box("s", [0, 0, 0], [.048, .8, .07], EB_L, round=.1)], rotate=[0, 0, a])]
        u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        kids = [box(f"s{q}", R([u[0]*q*.11, u[1]*q*.11, 0]), [.048, .8, .07], EB_L, round=.1, rotate=[0, 0, a]) for q in (-1, 0, 1)]
        kids += [box("cross", [0, 0, 0], [.048, .8, .064], EB_L, round=.1, rotate=[0, 0, -a]), box("half", R([u[0]*-.4, u[1]*-.4, 0]), [.8, .8, 1], EB_L, rotate=[0, 0, a], mode="intersect")]
        kids = kids[:3]+[bx("clip", -w/2+.004, w/2-.004, -h/2+.008, h/2-.008, -1, 1, EB_L, mode="intersect")]
        pat.append(grp(f"c{n}", [grp("k", kids)], at=R([x, y, d-.032])))
    body += [grp("front_pat", pat), grp("back_pat", [grp("turn", pat, rotate=[0, 180, 0])]),
             grp("inner", [bx("o", -ow-.17, ow+.17, 0, oh+.17, -d-.055, d+.055, EB, .03), bx("h", -ow-.03, ow+.03, -1, oh+.03, -1, 1, EB_D, mode="sub")]),
             bx("opening", -ow, ow, -.2, oh, -1, 1, EB_D, mode="sub"),
             box("chip", [W2, H, d], [.1, .1, .1], EB_D, mode="sub", rotate=[35, 45, 20]), bx("floor", -3, 3, -2, 0, -2, 2, EB, mode="sub")]
    about = "Mass: a thick square earth surround. Cut: an open doorway and sunk bands on both faces. Added: a proud inner border round the opening and, in the bands, cells of diagonal ribs that turn about from cell to cell."
    return about, tags("doorway", ["earth doorway", "mud doorframe", "carved entrance", "relief doorway", "open door"], "opening", {"Mud": MUDM},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.55, 2.35]}, setting=["home", "palace"]), [L("Mud", body, .97)]


@design("african/architecture/walls/wall_mudbrick")
def wall_mudbrick():
    T = ["#b47f4c", "#aa7544", "#bd8a55", "#a87040"]; rng = random.Random(9)
    k = [bx("core", -1.5, 1.5, 0, 2.96, -.20, .20, "#855632")]
    nc, p = 12, .50; h = 3.0/nc
    for c in range(nc):
        off = 0 if c % 2 else p/2
        for i in range(-4, 5):
            x = i*p+off
            if x-p/2 > 1.45 or x+p/2 < -1.45: continue
            same = c*13+((i if x < 1.2 else i-6))%97
            r = random.Random(c*101+int(round((x % 3.0)*100)) % 300)
            k.append(box(f"b{c}_{i+5}", R([x, c*h+h/2, r.uniform(-.006, .006)]), R([p-.028, h-.028, .50+r.uniform(-.012, .03)]), r.choice(T), round=.28))
    k.append(box("ends", [0, 1.5, 0], [3.0, 3.0, 1], T[0], mode="intersect"))
    wood = []
    for i, x in enumerate((-1.0, 0, 1.0)):
        wood += [cyl(f"log{i}", [x, 2.13, 0], .09, 1.16, PALM, axis="z", round=.1), cyl(f"end{i}", [x, 2.13, 0], .055, 1.175, PALM_L, axis="z")]
    about = "Mass: a wall 3 m long of soft sun dried bricks in running bond round a darker mortar core, the end bricks cut flush. Added: three palm beam ends through the wall."
    return about, tags("wall", ["mud brick wall", "adobe wall", "brick wall", "earth wall", "sahel wall"], "ground", {"Mud": MUDM, "Wood": WOODM}, sockets=walls(1.5), **SAHEL), [L("Mud", k, .97), L("Wood", wood, .85)]


@design("african/architecture/walls/wall_relief_diamond")
def wall_diamond():
    body = [bx("body", -1.5, 1.5, 0, 3.0, -.235, .235, MUD, .0), bx("cap", -1.5, 1.5, 2.80, 3.0, -.262, .262, MUD, .2), bx("foot", -1.5, 1.5, 0, .22, -.265, .265, MUD_D, .15)]
    body.append(bx("field", -1.6, 1.6, .38, 2.66, .205, 1, MUD_D, mode="sub"))
    body.append(bx("field_b", -1.6, 1.6, .38, 2.66, -1, -.205, MUD_D, mode="sub"))
    p, y0 = .75, .395; u = p/2; z = .225
    def side(sg):
        lat = [grp(f"d{a}", [box("bar", [0, 0, 0], [.07, 4.8, .066], MUD_L, round=.15, rotate=[0, 0, a])], at=[0, y0+.75, 0], repeat=lin(9, 1, 1, p, 0, 0)) for a in (45, -45)]
        kids = [grp("lattice", [*lat, bx("clip", -1.5, 1.5, .39, 2.66, -1, 1, MUD_L, mode="intersect")])]
        marks = []
        for b in range(7):
            for a in range(-4, 5):
                if (a+b) % 2 == 0: continue
                x, y = a*u, y0+b*u
                if b in (1, 3, 5):
                    marks.append(grp(f"r{a}_{b}", [box("o", [0, 0, 0], [.30, .30, .06], MUD_L, rotate=[0, 0, 45]), box("i", [0, 0, 0], [.19, .19, .5], MUD_D, rotate=[0, 0, 45], mode="sub")], at=R([x, y, 0])))
                    marks.append(box(f"c{a}_{b}", R([x, y, 0]), [.085, .085, .062], MUD_L, rotate=[0, 0, 45]))
                elif b in (2, 4): marks.append(cyl(f"o{a}_{b}", R([x, y, 0]), .085, .062, MUD_L, axis="z", round=.3))
                else: marks.append(box(f"t{a}_{b}", R([x, y, 0]), [.21, .21, .058], MUD_L, rotate=[0, 0, 45]))
        kids.append(grp("marks", [*marks, bx("clip", -1.5, 1.5, .39, 2.66, -1, 1, MUD_L, mode="intersect")]))
        return grp(f"side{sg}", kids, at=[0, 0, sg*z])
    body += [side(1), side(-1), *lumps("lump", 14, [-.8, .5], 2.74, 2.76, .235, MUD, (.7, .2), .02, .08), ends(MUD)]
    about = "Mass: a plastered earth wall with a swollen foot and coping. Cut: one sunk band. Added: a raised diagonal lattice with stepped diamonds, round bosses and edge triangles, the pattern cut straight at both ends so copies continue."
    return about, tags("wall", ["relief wall", "patterned mud wall", "diamond wall", "decorated wall", "earth wall"], "ground", {"Mud": MUDM}, sockets=walls(1.5), **SAHEL), [L("Mud", body, .97)]


@design("african/architecture/walls/wall_chevron_stone")
def wall_chevron():
    G, GD, GL, J_ = "#a6a292", "#8c8878", "#b9b5a4", "#605c50"
    T = [G, GD, GL, "#999586"]
    k = [bx("core", -1.48, 1.48, 0, 2.97, -.18, .18, J_)]
    def course(c, y0, y1, seed, wmin, wmax, depth=.25):
        r = random.Random(seed); x = -1.5; j = 0
        while x < 1.5-1e-6:
            w = r.uniform(wmin, wmax)
            if 1.5-x-w < wmin*.8: w = 1.5-x
            d = depth+r.uniform(-.012, .024)
            k.append(box(f"s{c}_{j}", R([x+w/2, (y0+y1)/2, 0]), R([w-.022, y1-y0-.018, 2*d]), r.choice(T), round=.42 if .05 < abs(x+w/2) < 1.25 else .25))
            x += w; j += 1
    ys = [0, .25, .46, .69, .90, 1.13, 1.34, 1.55]
    for i, (a, b) in enumerate(zip(ys, ys[1:])): course(i, a, b, 40+i, .26, .50)
    course(20, 1.55, 1.65, 71, .4, .7, .268); course(21, 2.15, 2.25, 72, .4, .7, .268)
    for i, (a, b) in enumerate(((2.25, 2.50), (2.50, 2.73), (2.73, 3.0))): course(30+i, a, b, 80+i, .28, .52, .25 if i < 2 else .27)
    k.append(bx("band", -1.5, 1.5, 1.645, 2.155, -.21, .21, J_))
    p, y0, y1 = .30, 1.668, 2.132; h = y1-y0
    ang = math.degrees(math.atan2(p/2, h)); ln = math.hypot(p/2, h)
    bars = []
    for sx, a in ((-1, ang), (1, -ang)):
        bars.append(box(f"v{sx}", [sx*p/4, (y0+y1)/2, 0], R([.062, ln+.05, .06]), GL, round=.1, rotate=[0, 0, r4(a)]))
        bars.append(box(f"w{sx}", [sx*p/4, (y0+y1)/2+.19, 0], R([.05, ln*.5, .056]), GD, round=.1, rotate=[0, 0, r4(a)]))
    zig = grp("zig", [grp("row", [grp("v", bars)], repeat=lin(11, 1, 1, p, 0, 0)), bx("clip", -1.5, 1.5, y0, y1, -1, 1, GL, mode="intersect")])
    k += [grp("chev", [zig], at=[0, 0, .228]), grp("chev_b", [zig], at=[0, 0, -.228]), bx("ends", -1.5, 1.5, 0, 3.0, -1, 1, G, mode="intersect")]
    about = "Mass: a dry stone wall of rounded coursed stones, the end stones cut flush. Added: a band between two thin courses holding a raised chevron of upright zigzags, the same on both faces."
    return about, tags("wall", ["dry stone wall", "chevron wall", "great zimbabwe wall", "stone wall", "ruin wall"], "ground", {"Stone": M("granite")}, sockets=walls(1.5), setting=["ruins", "town"]), [L("Stone", k, .9)]


@design("african/architecture/walls/wall_red_clay")
def wall_red():
    C, CL_, CD = "#bb6440", "#c8744e", "#6c3220"
    k = [bx("body", -1.6, 1.6, 0, 2.98, -.25, .25, C, .05)]
    k += lumps("lump", 51, [-1.1, -.55, .1, .6, 1.1], .35, 1.3, .25, C, (.7, .5), .016, .09)+lumps("lumpu", 52, [-.95, -.2, .45, 1.0], 1.6, 2.6, .25, C, (.8, .55), .016, .09)
    k += [ball(f"crest{i}", [x, 2.94, 0], [.7, .12, .52], C, blend=.05) for i, x in enumerate((-.8, .1, .9))]
    def cracks(n, seed, z):
        r = random.Random(seed); nx, ny = 5, 5
        P = {(i, j): (-1.5+3.0*(i+(.5 if 0 < i < nx else 0)*0)/nx+(r.uniform(-.2, .2) if 0 < i < nx else 0), 3.0*j/ny+(r.uniform(-.22, .22) if 0 < j < ny else 0)) for i in range(nx+1) for j in range(ny+1)}
        out = []; q = 0
        for i in range(nx+1):
            for j in range(ny+1):
                for di, dj in ((1, 0), (0, 1), (1, 1)):
                    a, b = P.get((i, j)), P.get((i+di, j+dj))
                    if b is None or (di == 0 and i in (0, nx)) or (dj == 0 and j in (0, ny)): continue
                    if r.random() > (.20 if di and dj else .62): continue
                    pts = [a]
                    for t in (.33, .66): pts.append((a[0]+(b[0]-a[0])*t+r.uniform(-.09, .09), a[1]+(b[1]-a[1])*t+r.uniform(-.09, .09)))
                    pts.append(b); w = r.choice((.012, .014, .018))
                    out.append(spl(f"{n}{q}", [(x, y, z, w) for x, y in pts], CD, mode="sub", curvature=0) if False else {**spl(f"{n}{q}", [(x, y, z, w) for x, y in pts], CD, mode="sub"), "curvature": 0}); q += 1
        return out
    k += cracks("cf", 3, .258)+cracks("cb", 17, -.258)
    rng = random.Random(2)
    for i in range(14):
        k.append(ball(f"pit{i}", R([rng.uniform(-1.35, 1.35), rng.uniform(.2, 2.8), rng.choice((-1, 1))*.268]), R([rng.uniform(.05, .12), rng.uniform(.04, .09), .045]), CD if i % 3 == 0 else C, mode="sub"))
    k.append(box("ends", [0, 1.5, 0], [3.0, 3.0, 1], C, mode="intersect"))
    about = "Mass: a slab of red clay .5 thick with a softly uneven face and crest. Cut: a network of drying cracks on both faces and small pits. Ends flat and square."
    return about, tags("wall", ["clay wall", "cracked wall", "red earth wall", "mud wall", "rammed earth wall"], "ground", {"Mud": M("clay")}, sockets=walls(1.5), **SAHEL), [L("Mud", k, .97)]


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh13/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t]; c = d / "candidates"; c.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (c / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (c / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
