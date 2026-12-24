"""SH20: First Nations architecture and Native American pueblo pieces from reference sheets.
Usage: python tools/designs/sh20.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame
from sh19 import (M, tags, r4, bx, rod, log, wrap, cross_tie, stone, wallrun, slope, turned_z, gable, side_gable, frame_, door, door_part, walls,
                  CED, AGED, GREY, BEAM, DARK, GAP, END, ENDD, ROPE, CD)

FUN, TYPES = {}, {}
def design(p, cul="first_nations"):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = f"{cul}/architecture/{p}"; FUN[t] = fn; return fn
    return f
CEDAR = M("cedar", finish=["carved"]); RM = M("rope"); SM = M("stone")
WOODS = ["#8d6a4e", "#7f5d43", "#99775a", "#866449"]
BLK, RED, TEAL, CRM, WD = "#24211e", "#a33529", "#3f8578", "#dcc089", "#8c5c3c"


# ================================================================ PART 1
@design("docks/ramp_canoe")
def ramp_canoe():
    rn = random.Random(3); W = .95
    # profile (z, y) of the plank top: a short level head, then the slope to the ground
    head, brk, foot = (-2.3, 1.18), (-1.45, 1.18), (2.35, .07)
    ang = math.degrees(math.atan2(brk[1]-foot[1], foot[0]-brk[0])); ln = math.hypot(foot[0]-brk[0], brk[1]-foot[1])
    yz = lambda z: brk[1] if z < brk[0] else brk[1]+(z-brk[0])*(foot[1]-brk[1])/(foot[0]-brk[0])
    wood = []
    def planks(n, z, y, length, a, seed):
        out = []
        for i in range(8):
            x = -W+(i+.5)*2*W/8
            out.append(box(f"{n}{i}", R([x, y-.04, z+rn.uniform(-.03, .03)]), R([2*W/8-.02, .065+(.012 if i % 2 else 0), length]), GREY[(i*3+seed) % 4], round=.05, rotate=[r4(a), 0, 0]))
        return out
    wood += planks("top", (head[0]+brk[0])/2, 1.18, .88, 0, 0)
    for k in range(3):
        s = (k+.5)*ln/3; z = brk[0]+s*math.cos(math.radians(ang)); y = brk[1]-s*math.sin(math.radians(ang))
        wood += planks(f"p{k}_", z, y+(.006 if k % 2 else 0), ln/3+.05, ang, k+1)
    for x in (-.78, .78):
        wood.append(rod(f"string{x}", (x, 1.05, brk[0]), (x, .05, foot[0]-.12), .095, "#6f4e36"))
        wood.append(rod(f"level{x}", (x, 1.05, head[0]+.02), (x, 1.05, brk[0]+.04), .095, "#6f4e36"))
    for i, z in enumerate((-2.2, -1.55, -.95, -.30, .35, 1.0, 1.65)):
        y = yz(z)+.06; e = rn.uniform(.10, .2)
        wood += log(f"cleat{i}", (-W-e, y, z), (W+rn.uniform(.1, .2), y+rn.uniform(-.008, .008), z+rn.uniform(-.02, .02)), rn.uniform(.062, .074), WOODS[i % 4])
    for j, z in enumerate((-2.12, -1.25, -.35)):
        y = yz(z)-.20
        wood += log(f"cap{j}", (-1.05, y, z), (1.05, y, z), .085, "#76553c")
        for s in (-1, 1):
            wood += log(f"post{j}{s}", (s*(.84+rn.uniform(-.02, .02)), 0, z), (s*.82, y, z), rn.uniform(.095, .115), WOODS[(j+s) % 4], ends=False)
    for s in (-1, 1): wood += log(f"nub{s}", (s*.93, 1.0, -2.22), (s*.93, 1.42, -2.22), .07, "#8d6a4e")
    wood.append(bx("sill", -1.0, 1.0, 0, .09, 2.0, 2.16, "#6f4e36", .1))
    about = ("Mass: a canoe ramp: a short level head of split planks on log posts and cross beams, then a long plank slope down to the ground on two stringer logs, round poles pinned across it as cleats with their cut ends sticking out. Bare: no canoe.")
    return about, tags("ramp", ["canoe ramp", "boat ramp", "slipway", "landing", "plank ramp", "dock"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .86)]


def shingles(n, half, ye, yr, x0, x1, rows, seed, t=.06, pal=("#7d6049", "#8b6c52", "#6f5440", "#93745a"), w=.28, lift=3.5):
    """Gable roof with the ridge along x: courses of shingles (one board per course, cut by seams), eaves at z = +-half."""
    rn = random.Random(seed); out = []; ln = math.hypot(half, yr-ye); A = math.degrees(math.atan2(yr-ye, half)); rl = ln/rows
    for s in (-1, 1):
        kids = []
        for i in range(rows):
            zl = ln/2-(i+.5)*rl                       # local z, eave at +ln/2
            kids.append(grp(f"c{i}", [box("b", [0, t/2+.012, 0], R([x1-x0+(rn.uniform(-.03, .03)), t, rl+.09]), pal[(i+(s > 0)) % 4], round=.02),
                                      box("seam", R([w*(.25+.5*(i % 2))-w/4, t/2+.012, rl*.12]), [.022, .2, r4(rl+.1)], "#3f2a1c", mode="sub", repeat=lin(int((x1-x0)/w)-1, 1, 1, w, 0, 0))],
                            at=R([0, 0, zl]), rotate=[r4(lift), 0, 0]))
        kids.append(bx("bed", x0+.05, x1-.05, -.02, .025, -ln/2+.05, ln/2-.05, "#4f3725"))
        g = grp(f"{n}{s}", kids, at=R([0, (ye+yr)/2, half/2]), rotate=[r4(A), 0, 0])
        out.append(g if s > 0 else grp(f"{n}back", [g], rotate=[0, 180, 0]))
    return out


@design("buildings/pavilion_railing")
def pavilion_railing():
    X, D, fl, top = 2.3, 1.35, 1.25, 3.45; rn = random.Random(5)
    xs = [-X, -X/3, X/3, X]; wood = []
    for i, x in enumerate(xs):
        for s in (-1, 1):
            wood += log(f"leg{i}{s}", (x, 0, s*D), (x, fl-.15, s*D), .12, "#76583f", ends=False)
            wood += log(f"post{i}{s}", (x, fl-.05, s*D), (x, top, s*D), .09, WOODS[(i+s) % 4], ends=False)
            for q in (-1, 1):
                if abs(x+q*.45) <= X: wood.append(rod(f"kn{i}{s}{q}", (x, top-.55, s*D), (x+q*.46, top-.06, s*D), .048, BEAM))
    for s in (-1, 1):
        wood += [bx(f"fbeam{s}", -X-.2, X+.2, fl-.22, fl-.05, s*D-.09, s*D+.09, DARK, .1), bx(f"plate{s}", -X-.25, X+.25, top-.07, top+.10, s*D-.08, s*D+.08, BEAM, .1),
                 bx(f"low{s}", -X-.1, X+.1, .20, .30, s*D-.04, s*D+.04, BEAM, .15), bx(f"lowx{s}", s*X-.04, s*X+.04, .20, .30, -D, D, BEAM, .15)]
        for i in range(3):
            a, b = xs[i], xs[i+1]
            wood += [rod(f"br{s}{i}a", (a, .25, s*D), (b, fl-.18, s*D), .045, BEAM), rod(f"br{s}{i}b", (a, fl-.18, s*D), (b, .25, s*D), .045, BEAM)]
        wood += [rod(f"sbr{s}a", (s*X, .25, -D), (s*X, fl-.18, D), .045, BEAM), rod(f"sbr{s}b", (s*X, fl-.18, -D), (s*X, .25, D), .045, BEAM),
                 bx(f"tie{s}", s*X-.08, s*X+.08, top-.16, top+.02, -D-.1, D+.1, BEAM, .1)]
        # railing
        wood += [bx(f"top{s}", -X, X, fl+.82, fl+.92, s*D-.05, s*D+.05, "#a2805f", .12), bx(f"bot{s}", -X, X, fl+.12, fl+.19, s*D-.035, s*D+.035, BEAM, .1),
                 grp(f"bal{s}", [cyl("b", [0, 0, 0], .03, .68, "#99775a")], at=R([0, fl+.5, s*D]), repeat=lin(24, 1, 1, (2*X-.38)/23, 0, 0)),
                 bx(f"stop{s}", s*X-.05, s*X+.05, fl+.82, fl+.92, -D, D, "#a2805f", .12), bx(f"sbot{s}", s*X-.035, s*X+.035, fl+.12, fl+.19, -D, D, BEAM, .1),
                 grp(f"sbal{s}", [cyl("b", [0, 0, 0], .03, .68, "#99775a")], at=R([s*X, fl+.5, 0]), repeat=lin(1, 1, 12, 0, 0, (2*D-.42)/11))]
    m = 19; st = (2*X+.3)/m
    wood += [bx(f"deck{i}", -X-.15+i*st+.007, -X-.15+(i+1)*st-.007, fl-.07, fl+(.012 if i % 2 else 0), -D-.14, D+.14, GREY[(i*3) % 4], .04) for i in range(m)]
    # king post ends and roof
    yr = 4.55; half = D+.45; ye = top-.02
    for s in (-1, 1):
        x = s*X
        wood += [bx(f"king{s}", x-.06, x+.06, top, yr-.05, -.06, .06, BEAM, .1)]
        for q in (-1, 1): wood += [rod(f"raf{s}{q}", (x, top-.0, q*(half-.15)), (x, yr-.06, 0), .065, BEAM), rod(f"strut{s}{q}", (x, top+.05, 0), (x, top+.45, q*.6), .045, BEAM)]
    wood.append(rod("ridge", (-X-.5, yr-.04, 0), (X+.5, yr-.04, 0), .08, BEAM))
    wood += shingles("roof", half, ye, yr, -X-.55, X+.55, 6, 5)
    wood.append(rod("cap", (-X-.57, yr+.09, 0), (X+.57, yr+.09, 0), .075, "#6f4e36"))
    about = ("Mass: a railed pavilion on stilts: eight round posts on legs with crossed braces under a plank deck, a railing of many round balusters, knee braces to the wall plates, king post gable ends and a shingled gable roof in six courses. Open and bare.")
    return about, tags("pavilion", ["gazebo", "lookout pavilion", "porch", "stilt house", "railed platform", "shelter"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .85)]


@design("bridges/bridge_wood_fn")
def bridge_wood_fn():
    rn = random.Random(11); wood, rocks = [], []; A, W, base = 2.15, .85, 1.02
    Y = lambda x: base+.42*(1-min(1.0, (x/2.45)**2))       # deck top
    def rock(n, at, size, col):
        return box(n, R(at), R(size), col, round=.5, rotate=R([rn.uniform(-9, 9), rn.uniform(-14, 14), rn.uniform(-9, 9)]))
    COL = ["#8f8d84", "#7c7d74", "#a09e92", "#85837a"]
    for s in (-1, 1):
        rocks.append(bx(f"core{s}", s*2.5-.38, s*2.5+.38, 0, base-.14, -W-.0, W+.0, "#5f615a", .2))
        for j in range(3):
            y = .17+j*.31
            for k in range(3):                       # river face and back face
                rocks.append(rock(f"f{s}{j}{k}", [s*(2.13+rn.uniform(-.03, .03)), y, (k-1)*.64+(j % 2)*.08], [.36, .34, rn.uniform(.56, .68)], COL[(j+k) % 4]))
            for q in (-1, 1):                        # sides
                for k in range(2):
                    rocks.append(rock(f"s{s}{j}{q}{k}", [s*(2.47+k*.42+(j % 2)*.05), y, q*(W+.02)], [rn.uniform(.44, .52), .34, .34], COL[(j+k+1) % 4]))
        for j, (x, h) in enumerate(((3.05, .80), (3.33, .60), (3.61, .40), (3.89, .20))):
            rocks.append(bx(f"step{s}{j}", s*x-.17, s*x+.17, 0, h, -W-.02, W+.02, COL[j % 4], .12))
            wood.append(bx(f"tread{s}{j}", s*x-.17, s*x+.17, h-.01, h+.06, -W+.05, W-.05, GREY[(j+1) % 4], .08))
    n = 22; st = 5.6/n
    for i in range(n):
        x = -2.8+st*(i+.5); d = (Y(x+.05)-Y(x-.05))/.1
        wood.append(box(f"deck{i}", R([x, Y(x)-.035, rn.uniform(-.02, .02)]), R([st-.018, .075, 2*W]), GREY[(i*3) % 4], round=.05, rotate=[0, 0, r4(math.degrees(math.atan(d)))]))
    px = [-2.75, -1.83, -.92, 0, .92, 1.83, 2.75]
    for q in (-1, 1):
        z = q*(W-.07)
        for i in range(6):
            a, b = px[i], px[i+1]
            wood += [rod(f"str{q}{i}", (a, Y(a)-.17, z), (b, Y(b)-.17, z), .085, "#6f4e36"),
                     rod(f"rail{q}{i}", (a, Y(a)+.83, z), (b, Y(b)+.83, z), .058, "#a2805f"),
                     rod(f"xa{q}{i}", (a, Y(a)+.08, z), (b, Y(b)+.76, z), .040, BEAM), rod(f"xb{q}{i}", (a, Y(a)+.76, z), (b, Y(b)+.08, z), .040, BEAM)]
        for i, x in enumerate(px):
            wood += [bx(f"post{q}{i}", x-.065, x+.065, Y(x)-.22, Y(x)+1.0, z-.065, z+.065, WOODS[i % 4], .1), bx(f"cap{q}{i}", x-.05, x+.05, Y(x)+.99, Y(x)+1.05, z-.05, z+.05, END, .15)]
        for s in (-1, 1):
            a, b = (s*2.75, Y(2.75), z), (s*3.93, .22, z)
            wood += [rod(f"srail{q}{s}", (a[0], a[1]+.83, z), (b[0], b[1]+.80, z), .055, "#a2805f"), rod(f"sbr{q}{s}", (a[0], a[1]+.1, z), (b[0], b[1]+.76, z), .040, BEAM),
                     bx(f"spost{q}{s}", b[0]-.065, b[0]+.065, .05, 1.12, z-.065, z+.065, "#8d6a4e", .1)]
    about = ("Mass: a timber footbridge, gently arched, on two piers of rounded fieldstones: split plank deck across two log stringers, square posts, a top rail and crossed braces in every bay, stone steps with plank treads down at both ends.")
    return about, tags("bridge", ["wooden bridge", "footbridge", "arched bridge", "timber bridge", "creek bridge"], "ground", {"Wood": CEDAR, "Stone": SM}), [L("Wood", wood, .85), L("Stone", rocks, .93)]


def figure(n, y, r, z, kind):
    """One crest figure on the front of a round pole (front face at z): y its bottom, .95 high. 0 bear, 1 raven, 2 eagle."""
    out = []; X = lambda d: d
    def el(nm, x, yy, w, h, d, c, dz=0, **k): return ball(f"{n}{nm}", R([x, y+yy, z+dz]), R([w, h, d]), c, **k)
    for s in (-1, 1):
        ex, ey = s*r*.45, .62
        out += [el(f"sock{s}", ex, ey, r*.82, .24, .10, BLK, -.015), el(f"eye{s}", ex, ey-.005, r*.64, .165, .09, CRM, .022), el(f"iris{s}", ex, ey-.005, r*.34, .13, .07, BLK, .052),
                spl(f"{n}brow{s}", [(s*r*.04, y+.71, z+.045, .040), (s*r*.34, y+.80, z+.065, .055), (s*r*.72, y+.78, z+.035, .048), (s*r*.98, y+.68, z-.05, .030)], BLK)]
    if kind == 0:     # bear: broad snout, wide toothed mouth, paws held up
        out += [el("snout", 0, .47, r*.66, .17, .17, RED, .035), el("nl", -r*.17, .45, .07, .055, .05, BLK, .12), el("nr", r*.17, .45, .07, .055, .05, BLK, .12),
                el("lips", 0, .27, r*1.72, .27, .13, RED, -.005), el("open", 0, .27, r*1.45, .16, .12, BLK, .025)]
        out += [box(f"{n}t{i}", R([(i-2)*r*.25, y+.325-.008*abs(i-2), z+.082]), R([r*.19, .065, .04]), CRM, round=.35) for i in range(5)]
        out += [box(f"{n}u{i}", R([(i-1.5)*r*.27, y+.215, z+.08]), R([r*.2, .055, .04]), CRM, round=.35) for i in range(4)]
        for s in (-1, 1):
            out += [el(f"paw{s}", s*r*.62, .07, r*.62, .17, .13, WD, -.02)] + [el(f"toe{s}", s*r*.62, .11, r*.42, .07, .08, CRM, .035)]
    elif kind == 1:   # raven: long straight beak reaching down over the body
        out += [spl(f"{n}beak", [(0, y+.58, z, .085), (0, y+.42, z+.13, .082), (0, y+.22, z+.17, .060), (0, y+.06, z+.13, .022)], BLK),
                spl(f"{n}beak_mouth", [(0, y+.40, z+.20, .012), (0, y+.20, z+.225, .012)], RED),
                spl(f"{n}jaw", [(-r*.62, y+.40, z-.03, .03), (-r*.28, y+.33, z+.05, .03), (0, y+.34, z+.07, .03), (r*.28, y+.33, z+.05, .03), (r*.62, y+.40, z-.03, .03)], RED)]
        for s in (-1, 1):
            out += [el(f"wing{s}", s*r*.74, .18, r*.55, .42, .11, RED, -.04), el(f"wingin{s}", s*r*.76, .21, r*.32, .24, .10, CRM, -.015), el(f"wingdot{s}", s*r*.76, .21, r*.17, .12, .07, BLK, .022)]
    else:             # eagle: hooked beak, mouth line, folded wings with feather bands, ears
        out += [spl(f"{n}beak", [(0, y+.62, z+.01, .070), (0, y+.53, z+.14, .085), (0, y+.40, z+.17, .055), (0, y+.33, z+.11, .020)], "#c99434"),
                el("chin", 0, .29, r*.9, .10, .09, RED, -.01)]
        for s in (-1, 1):
            out += [spl(f"{n}wing{s}", [(s*r*.85, y+.42, z-.04, .06), (s*r*.72, y+.24, z+.0, .07), (s*r*.30, y+.06, z+.02, .028)], TEAL),
                    spl(f"{n}feath{s}", [(s*r*.58, y+.40, z+.015, .030), (s*r*.42, y+.26, z+.045, .034), (s*r*.10, y+.11, z+.045, .018)], RED),
                    spl(f"{n}feath2{s}", [(s*r*.30, y+.29, z+.035, .024), (s*r*.08, y+.20, z+.05, .016)], CRM),
                    box(f"{n}ear{s}", R([s*r*.56, y+.91, z-.07]), [.11, .18, .12], BLK, round=.3, rotate=[0, 0, -s*22])]
    return out


@design("buildings/house_tall_pole")
def house_tall_pole():
    W, D = 1.85, 1.45; hf, hb = 4.55, 5.35; top = lambda z: hb+(z+D)*(hf-hb)/(2*D); rn = random.Random(4)
    WD_ = ["#9a6b47", "#8d6040", "#a5754f", "#946544"]
    def wins(n, z, wall):
        holes = [bx(f"h{i}{j}", x-.24, x+.24, y, y+.66, z-.4, z+.4, "#2a1a10", mode="sub") for i, x in enumerate((-1.08, 1.08)) for j, y in enumerate((1.02, 3.10))]
        return grp(n, [wall, *holes])
    wood = [wins("front", D, wallrun("fw", -W, W, .2, lambda u: hf, D, .14, 1, pal=WD_, w=.36)),
            wallrun("back", -W, W, .2, lambda u: hb, -D, .14, 2, pal=WD_, w=.36),
            wallrun("left", -D, D, .2, lambda u: top(u)+.02, -W, .14, 3, axis="z", pal=WD_, w=.36),
            wallrun("right", -D, D, .2, lambda u: top(u)+.02, W, .14, 4, axis="z", pal=WD_, w=.36),
            bx("dark", -W+.16, W-.16, .2, hf-.3, D-.34, D-.18, "#22150d")]
    for i, x in enumerate((-1.08, 1.08)):
        for j, y in enumerate((1.02, 3.10)):
            wood += [bx(f"sill{i}{j}", x-.36, x+.36, y-.09, y+.01, D-.02, D+.17, "#b08862", .15), bx(f"head{i}{j}", x-.34, x+.34, y+.65, y+.76, D-.02, D+.15, "#b08862", .1),
                     bx(f"jl{i}{j}", x-.31, x-.22, y, y+.66, D-.02, D+.13, "#b08862", .1), bx(f"jr{i}{j}", x+.22, x+.31, y, y+.66, D-.02, D+.13, "#b08862", .1)]
    for y0, h, c in ((0, .24, DARK), (2.36, .22, BEAM)):
        for s in (-1, 1):
            wood += [bx(f"bz{y0}{s}", -W-.14, W+.14, y0, y0+h, s*D-.12, s*D+.12, c, .08), bx(f"bx{y0}{s}", s*W-.12, s*W+.12, y0, y0+h, -D-.14, D+.14, c, .08)]
    for s in (-1, 1):
        wood += [bx(f"cf{s}", s*W-.11, s*W+.11, 0, hf, D-.11, D+.11, BEAM, .06), bx(f"cb{s}", s*W-.11, s*W+.11, 0, hb, -D-.11, -D+.11, BEAM, .06)]
    wood += [bx("fplate", -W-.16, W+.16, hf-.16, hf+.02, D-.12, D+.13, BEAM, .08),
             slope("roof", (D+.55, top(D+.55)+.04), (-D-.35, top(-D-.35)+.04), -(W+.42), W+.42, 9, rows=1, w=.31, t=.075, jit=.09),
             bx("lathe_b", -W-.45, W+.45, top(-D+.1)+.1, top(-D+.1)+.2, -D-.0, -D+.13, BEAM, .1), bx("lathe_f", -W-.45, W+.45, top(D+.2)+.11, top(D+.2)+.21, D+.14, D+.27, BEAM, .1)]
    # the carved pole
    r, pz = .36, D+.36; face = pz+r-.045
    pole = [cyl("foot", [0, .13, pz], r+.09, .26, "#a2805f", round=.15), cyl("trunk", [0, 1.92, pz], r, 3.36, "#8c5c3c", round=.03),
            cyl("neck", [0, 3.66, pz], r-.05, .16, "#8c5c3c"), cyl("head", [0, 3.86, pz], r+.02, .26, "#a4754f", round=.25)]
    for y in (.30, 1.34, 2.40, 3.48): pole.append(cyl(f"band{y}", [0, y, pz], r+.022, .075, BLK, round=.4))
    for i, k in enumerate((0, 1, 2)):
        pole += figure(f"g{i}_", .36+i*1.06, r, face, k)
        for s in (-1, 1): pole.append(spl(f"side{i}{s}", [(s*(r+.0), .50+i*1.06, pz+.02, .035), (s*(r+.02), .80+i*1.06, pz+.08, .06), (s*(r), 1.12+i*1.06, pz+.02, .035)], RED if i % 2 == 0 else TEAL))
    wood += pole
    # door in the right side wall
    dw, dh, dz = .92, 1.85, -.35
    wood = [grp("house", wood[:5]+[bx("doorway", W-.3, W+.3, .24, .24+dh, dz-dw/2, dz+dw/2, "#2a1a10", mode="sub")])]+wood[5:]
    wood += [bx("dj1", W-.04, W+.14, .2, .24+dh, dz-dw/2-.11, dz-dw/2, "#b08862", .1), bx("dj2", W-.04, W+.14, .2, .24+dh, dz+dw/2, dz+dw/2+.11, "#b08862", .1),
             bx("dlintel", W-.04, W+.17, .24+dh, .24+dh+.14, dz-dw/2-.18, dz+dw/2+.18, BEAM, .08), bx("step", W+.06, W+.5, 0, .2, dz-.6, dz+.6, "#a2805f", .1)]
    leaf = [grp("turn", door(0, 0, dw-.02, dh-.02, 0, 4), at=R([W+.02, .24, dz]), rotate=[0, 90, 0])]
    about = ("Mass: a tall two storey plank house with a single sloping roof of long boards, a band beam between the floors, four square window openings with frames in the front. A round carved pole stands against the middle of the front: three crest figures of our own design (bear with toothed mouth and paws, raven with long beak and wings, eagle with hooked beak and ears), painted red, black, cream and blue-green. Plank door in the side wall (moving).")
    return about, tags("house", ["tall house", "two storey house", "totem pole house", "plank house", "lodge", "home"], "ground", {"Wood": M("cedar", finish=["carved", "painted"]), "Wood_door": CEDAR},
                       parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([W+.02, 0, dz+dw/2]), "axis": [0, 1, 0]}}), [L("Wood", wood, .84), L("Wood_door", leaf, .82)]


@design("walls/corner_logs")
def corner_logs():
    rn = random.Random(7); wood = []; r, st, n = .2, .356, 9
    cx, cz = .9, .9          # corner point; one leg runs to -x, the other to -z
    ex, ez = -1.1, -1.1      # flat square ends with the sockets
    cols = ["#a4764e", "#956a46", "#b08258", "#9d704a"]
    def cut(nm, axis, at, rr, face):        # flat end ring at a socket end; face = +1 outward is -axis
        o = []
        for tag, k, c, pr in (("d", .84, END, .004), ("r", .50, ENDD, .006)):
            p = list(at); i = "xyz".index(axis); p[i] += .02-pr
            o.append(cyl(nm+tag, R(p), rr*k, .04, c, axis=axis))
        return o
    for i in range(n):
        y = r+i*st; rr = r+rn.uniform(-.006, .008); c = cols[i % 4]; e = cx+.34+rn.uniform(-.05, .06)
        wood += [rod(f"x{i}", (ex, y, cz), (e, y, cz), rr, c, .05)]
        for tg, k, col, pr in (("d", .84, END, .006), ("r", .50, ENDD, .011)): wood.append(cyl(f"x{i}{tg}", R([e+pr-.02, y, cz]), rr*k, .04, col, axis="x"))
        wood += cut(f"xs{i}", "x", (ex, y, cz), rr, 1)
        y2 = y+st/2; rr2 = r+rn.uniform(-.006, .008)
        if i < n-1:
            e = cz+.34+rn.uniform(-.05, .06)
            wood += [rod(f"z{i}", (cx, y2, ez), (cx, y2, e), rr2, cols[(i+2) % 4], .05)]
            for tg, k, col, pr in (("d", .84, END, .006), ("r", .50, ENDD, .011)): wood.append(cyl(f"z{i}{tg}", R([cx, y2, e+pr-.02]), rr2*k, .04, col, axis="z"))
            wood += cut(f"zs{i}", "z", (cx, y2, ez), rr2, 1)
    wood += [grp("sill", [cyl("s", [0, 0, 0], r, cz+.34-ez, cols[1], axis="z", round=.03), box("u", [0, -.5-.02, 0], [1, 1, 4], cols[1], mode="sub")], at=R([cx, .02, (ez+cz+.34)/2])),
             cyl("sill_end", R([cx, .09, ez+.018]), .09, .04, END, axis="z")]
    about = ("Mass: a corner of a log wall: nine peeled logs in one leg and eight in the other, offset by half a log so that they cross and notch at the corner, the cut ends with rings sticking out past it. Both legs end flat and square at their sockets to meet log walls. Thickness .4 m, height 3.25 m.")
    so = {"left": {"joins": "wall", "at": [ex, 0, cz], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [cx, 0, ez], "dir": [0, 0, -1]}}
    return about, tags("wall", ["log corner", "log wall corner", "log cabin corner", "notched logs", "timber wall"], "ground", {"Wood": CEDAR}, sockets=so), [L("Wood", wood, .86)]


@design("walls/wall_retaining_fn")
def wall_retaining_fn():
    X = 1.5; rn = random.Random(13); wood, rocks, earth, grass = [], [], [], []
    clip = lambda n, kids, c: grp(n, [*kids, box("ends", [0, 1.5, 0], [2*X, 3.4, 4], c, mode="intersect")])
    for i in range(5):
        y = .60+i*.235
        wood.append(rod(f"log{i}", (-X, y, .10+rn.uniform(-.012, .012)), (X, y, .10+rn.uniform(-.012, .012)), rn.uniform(.118, .128), ["#8a7560", "#7b6853", "#96816a", "#84705b"][i % 4], 0))
        for s in (-1, 1):
            for tg, k, col, pr in (("d", .84, "#b89a76", .003), ("r", .5, "#94795a", .006)): wood.append(cyl(f"e{i}{s}{tg}", R([s*(X-.02+pr), y, .10]), .12*k, .04, col, axis="x"))
    for i, x in enumerate((-1.125, -.375, .375, 1.125)):
        h = 1.86+rn.uniform(-.05, .09)
        wood += log(f"post{i}", (x, 0, .30), (x+rn.uniform(-.015, .015), h, .26), rn.uniform(.092, .105), ["#8d6a4e", "#7f5d43"][i % 2])
    COL = ["#8f8d84", "#77786f", "#a3a196", "#86847a"]
    def rock(n, at, size, col): rocks.append(box(n, R(at), R(size), col, round=.55, rotate=R([rn.uniform(-12, 12), rn.uniform(-15, 15), rn.uniform(-12, 12)])))
    for i, x in enumerate((-1.33, -.94, -.56, -.19, .19, .56, .94, 1.33)):
        rock(f"a{i}", [x, .14, .17+rn.uniform(-.02, .05)], [rn.uniform(.33, .41), rn.uniform(.27, .33), .40], COL[i % 4])
        rock(f"b{i}", [x+(.1 if i < 7 else -.05), .38, .09+rn.uniform(-.02, .04)], [rn.uniform(.28, .38), rn.uniform(.2, .27), .30], COL[(i+2) % 4])
        if i % 2 == 0: rock(f"c{i}", [x+.17, .07, .42], [.16, .15, .15], COL[(i+1) % 4])
    earth.append(clip("body", [box("fill", [0, .78, -.30], [3.4, 1.56, .66], "#6b533c", round=.05), box("fill2", [0, .3, -.42], [3.4, .6, .75], "#6b533c", round=.4)], "#6b533c"))
    top = [box("turf", [0, 1.57, -.28], [3.4, .13, .70], "#6f7a3e", round=.5)]
    for i in range(16):
        x = -1.38+i*.184; z = rn.uniform(-.52, -.05)
        top.append(ball(f"tuft{i}", R([x, 1.62, z]), R([rn.uniform(.16, .28), rn.uniform(.08, .16), rn.uniform(.16, .26)]), ["#7c8a45", "#67743a", "#8a9050"][i % 3]))
    grass.append(clip("top", top, "#6f7a3e"))
    about = ("Mass: a retaining wall: five round logs stacked along its length behind four upright posts, a footing of rounded fieldstones, packed earth behind with turf and grass tufts on top. Logs and earth end flat at 1.5 m each side; posts at a .75 m pitch so that walls repeat.")
    return about, tags("wall", ["retaining wall", "earth wall", "log retaining wall", "bank", "terrace wall", "embankment"], "ground",
                       {"Wood": CEDAR, "Stone": SM, "Earth": M("earth"), "Grass": M("turf")}, sockets=walls(X)), \
        [L("Wood", wood, .86), L("Stone", rocks, .93), L("Earth", earth, .95), L("Grass", grass, .95)]


@design("buildings/tower_frame")
def tower_frame():
    b, t, fl = 1.28, .98, 3.05; rn = random.Random(17); wood, rope = [], []
    px = lambda y: b+(t-b)*y/fl
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i, (sx, sz) in enumerate(corners):
        wood += log(f"leg{i}", (sx*b, 0, sz*b), (sx*t, fl, sz*t), .11, WOODS[i % 4])
        wood += log(f"up{i}", (sx*1.0, fl-.05, sz*1.0), (sx*1.03, fl+1.32, sz*1.03), .085, WOODS[(i+1) % 4])
    for k, y in enumerate((.42, fl-.12)):
        q = px(y)
        for s in (-1, 1):
            wood += log(f"ringx{k}{s}", (-q-.22, y, s*(q+.07)), (q+.22, y, s*(q+.07)), .075, "#8d6a4e")
            wood += log(f"ringz{k}{s}", (s*(q+.07), y-.11, -q-.22), (s*(q+.07), y-.11, q+.22), .075, "#7f5d43")
    y0, y1 = .46, fl-.18; a, c = px(y0), px(y1)
    for s in (-1, 1):
        wood += [rod(f"xx{s}a", (-a, y0, s*(a+.04)), (c, y1, s*(c+.04)), .058, BEAM), rod(f"xx{s}b", (a, y0, s*(a+.1)), (-c, y1, s*(c+.1)), .058, BEAM),
                 rod(f"xz{s}a", (s*(a+.04), y0, -a), (s*(c+.04), y1, c), .058, BEAM), rod(f"xz{s}b", (s*(a+.1), y0, a), (s*(c+.1), y1, -c), .058, BEAM)]
        for q in (-1, 1):
            rope += wrap(f"w{s}{q}_", (q*px(.42), .46, s*px(.42)), "y", .118, .04, 3)
            rope += wrap(f"v{s}{q}_", (q*px(fl-.2), fl-.24, s*px(fl-.2)), "y", .112, .04, 3)
    m = 10; st = 2.56/m
    wood += [rod(f"deck{i}", (-1.28+st*(i+.5), fl+.03+(.008 if i % 2 else 0), -1.28-rn.uniform(0, .1)), (-1.28+st*(i+.5), fl+.03+(.008 if i % 2 else 0), 1.28+rn.uniform(0, .1)), st*.47, GREY[(i*3) % 4], .05) for i in range(m)]
    wood += [bx("deck_in", -1.22, 1.22, fl-.02, fl+.06, -1.2, 1.2, "#7f5d43", .02)]
    for s in (-1, 1):
        wood += log(f"railx{s}", (-1.24, fl+1.12, s*1.08), (1.24, fl+1.12, s*1.08), .06, "#99775a")
        wood += log(f"railz{s}", (s*1.08, fl+1.02, -1.24), (s*1.08, fl+1.02, 1.24), .06, "#8d6a4e")
        for q in (-1, 1): rope += wrap(f"r{s}{q}_", (q*1.026, fl+1.07, s*1.026), "y", .09, .042, 3)
    about = ("Mass: a lookout frame: four slightly splayed round posts with crossed pole braces on all four sides between two rings of beams, a pole deck on top, four short corner posts carrying a rail around it, lashed with cedar cord. Bare.")
    return about, tags("tower", ["watchtower", "lookout", "lookout tower", "scaffold", "wooden tower", "platform"], "ground", {"Wood": CEDAR, "Rope": RM}), [L("Wood", wood, .86), L("Rope", rope, .95)]


@design("buildings/stage_open")
def stage_open():
    X, z0, z1, fl = 2.2, -1.45, 1.35, .55; rn = random.Random(23); wood = []
    hf, hb = 3.45, 2.85; top = lambda z: hb+(z-z0)*(hf-hb)/(z1-z0)
    for x in (-X, -X/3, X/3, X):
        for z in (z0, z1): wood += log(f"stub{x:.1f}{z}", (x, 0, z), (x, fl-.1, z), .14, "#76583f", ends=False)
    m = 12; st = (z1-z0+.34)/m
    wood += [bx(f"deck{i}", -X-.2, X+.2+(rn.uniform(-.03, .03)), fl-.09, fl+(.012 if i % 2 else 0), z0-.17+i*st+.008, z0-.17+(i+1)*st-.008, GREY[(i*3) % 4], .04) for i in range(m)]
    for z in (z0, z1): wood.append(bx(f"rim{z}", -X-.22, X+.22, fl-.24, fl-.07, z-.09, z+.09, DARK, .1))
    for s in (-1, 1): wood.append(bx(f"rimx{s}", s*X-.09, s*X+.09, fl-.26, fl-.09, z0, z1, DARK, .1))
    for s in (-1, 1):
        for z, h in ((z0, hb), (z1, hf)):
            x = s*(X-.05)
            wood += log(f"post{s}{z}", (x, fl-.05, z), (x, h-.1, z), .12, WOODS[(s+int(z > 0)) % 4], ends=False)
            wood.append(rod(f"knx{s}{z}", (x, h-.75, z), (x-s*.62, h-.14, z), .065, BEAM))
        wood += [rod(f"knz{s}a", (s*(X-.05), hf-.8, z1), (s*(X-.05), top(z1-.6)-.1, z1-.6), .065, BEAM), rod(f"knz{s}b", (s*(X-.05), hb-.75, z0), (s*(X-.05), top(z0+.6)-.1, z0+.6), .065, BEAM),
                 rod(f"side{s}", (s*(X-.05), top(z0-.3)-.08, z0-.3), (s*(X-.05), top(z1+.35)-.08, z1+.35), .095, BEAM)]
    for z, h in ((z0, hb), (z1, hf)): wood += log(f"plate{z}", (-X-.35, h-.06, z), (X+.35, h-.06, z), .11, "#8d6a4e")
    for i in range(5):
        x = -X+.0+i*(2*X/4)
        wood.append(rod(f"raf{i}", (x*.96, top(z0-.45)+.07, z0-.45), (x*.96, top(z1+.55)+.07, z1+.55), .065, "#a2805f"))
    wood.append(slope("roof", (z0-.42, top(z0-.42)+.13), (z1+.45, top(z1+.45)+.13), -(X+.3), X+.3, 31, rows=1, w=.3, t=.07, jit=.07))
    # back half wall
    wood += [wallrun("back", -X+.05, X-.05, fl-.02, lambda u: fl+.92, z0+.02, .09, 3, w=.25, pal=["#a2754f", "#936846", "#ae815a", "#9b704b"]),
             bx("back_cap", -X, X, fl+.90, fl+1.02, z0-.07, z0+.11, "#b08862", .15), bx("back_mid", -X, X, fl+.56, fl+.63, z0+.04, z0+.09, BEAM, .1)]
    # open steps in front
    for i, (y, z) in enumerate(((.16, z1+.66), (.35, z1+.40))): wood.append(bx(f"tread{i}", -.6, .6, y-.035, y+.035, z-.13, z+.13, "#b08862", .1))
    for s in (-1, 1): wood.append(rod(f"string{s}", (s*.66, .06, z1+.90), (s*.66, fl-.06, z1+.14), .07, BEAM))
    about = ("Mass: an open stage: a plank deck on short log stubs, four stout posts, the front pair taller, plates and knee braces, five round rafters under a single sloping board roof, a low plank wall with a cap rail at the back, open steps in front. Bare.")
    return about, tags("stage", ["open stage", "platform", "dance stage", "pavilion", "bandstand", "porch"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .85)]


@design("beams/beam_viga", "native_american")
def beam_viga():
    ln, r = 2.4, .27; h = ln/2; rn = random.Random(2); c, dk = "#a98160", "#4d3624"
    body = [spl("log", [(-h-.15, r+.005, 0, r*1.02), (-.75, r, .012, r*.97), (-.2, r+.01, -.004, r*.90), (.08, r+.02, -.01, r*1.04), (.35, r+.0, -.012, r*.91), (.9, r, .004, r*.97), (h+.15, r-.004, 0, r*.95)], c),
            ball("knot", [.05, r+.2, .09], [.44, .24, .30], c, blend=.09), ball("knot2", [.20, r+.05, .24], [.28, .22, .17], "#977050", blend=.05),
            box("ends", [0, .5, 0], [ln, 1.0, 1.0], END, mode="intersect", blend=0)]
    body += [ball("eye", [.21, r+.05, .325], [.08, .06, .05], "#5c4028", mode="sub")]
    def check(n, x0, x1, a, rr=.012, wob=.02):
        pts = []
        for i in range(5):
            x = x0+(x1-x0)*i/4; aa = math.radians(a+rn.uniform(-5, 5)); d = r*.955
            pts.append((x, r+d*math.sin(aa), d*math.cos(aa), rr*(.85 if i in (0, 4) else 1.25)))
        return spl(n, pts, dk, mode="sub")
    body += [check(f"ck{i}", *v) for i, v in enumerate(((-1.3, -.35, 55), (-1.3, -.75, 12), (.5, 1.3, 40), (.75, 1.3, 2), (-.55, .1, 100), (.35, 1.0, 130), (-1.0, -.45, 150), (-.2, .5, -14)))]
    for s in (-1, 1):
        x = s*h
        body += [cyl(f"face{s}", [x, r, 0], r*.83, .012, "#c79c6e", axis="x"), cyl(f"ring{s}", [x, r, 0], r*.52, .018, "#a87e56", axis="x"), cyl(f"heart{s}", [x, r, 0], r*.24, .024, "#c79c6e", axis="x")]
        for i, (a, l) in enumerate(((10, .9), (70, .6), (135, 1.0), (200, .7), (255, .85), (320, .65))):
            u, v = math.cos(math.radians(a+s*9)), math.sin(math.radians(a+s*9))
            body.append(spl(f"split{s}{i}", [(x, r+v*r*1.05, u*r*1.05, .032), (x, r+v*r*(1-l*.55), u*r*(1-l*.55), .022), (x, r+v*r*(1-l), u*r*(1-l), .010)], dk, mode="sub"))
    about = ("Mass: one peeled pine log lying, a little uneven in thickness, with a swelling knot, long drying checks down its length, both ends sawn flat with rings and radial splits.")
    return about, tags("beam", ["viga", "log beam", "peeled log", "roof beam", "timber", "log"], "ground", {"Wood": M("pine")}), [L("Wood", body, .82)]


@design("roofs/ceiling_latillas", "native_american")
def ceiling_latillas():
    X, D = 1.0, 1.0; rn = random.Random(6); wood = []
    for j, z in enumerate((-.62, .62)):
        rr = .10
        wood.append(rod(f"viga{j}", (-X, rr, z), (X, rr, z), rr, "#a27a56", 0))
        for s in (-1, 1):
            for tg, k, col, pr in (("d", .84, "#d0a878", .003), ("r", .48, "#ab835a", .006)): wood.append(cyl(f"v{j}{s}{tg}", R([s*(X-.02+pr), rr, z]), rr*k, .04, col, axis="x"))
    cols = ["#b58c66", "#a27d5a", "#c29a73", "#98765a", "#ad8760"]
    for i in range(10):
        x = -X+.1+i*.2; rr = rn.uniform(.070, .086); y = .19+rr
        a, m, b = rn.uniform(-.014, .014), rn.uniform(-.022, .022), rn.uniform(-.014, .014)
        wood.append(grp(f"lat{i}", [spl("p", [(x+a, y, -D-.1, rr), (x+m, y+rn.uniform(-.006, .006), rn.uniform(-.2, .2), rr*rn.uniform(.86, 1.06)), (x+b, y, D+.1, rr*.95)], cols[i % 5]),
                                    box("ends", [x, y, 0], [.4, .4, 2*D], cols[i % 5], mode="intersect")]))
        for s in (-1, 1):
            xx, yy = x+(a if s < 0 else b)*.8, y
            wood += [cyl(f"d{i}{s}", R([xx, yy, s*(D-.017)]), rr*.74, .04, "#d0a878", axis="z"), cyl(f"r{i}{s}", R([xx, yy, s*(D-.014)]), rr*.36, .04, "#ab835a", axis="z")]
        if i % 3 == 1: wood.append(ball(f"knot{i}", R([x+m*.5, y+rr*.8, rn.uniform(-.5, .5)]), [.06, .04, .1], cols[(i+1) % 5], blend=.02))
    about = ("Mass: a pole ceiling panel: two peeled log beams with ten slim peeled poles (latillas) laid close across them, each a little crooked, cut ends with rings. Everything ends flat at 1 m from the middle: repeats both ways at 2.0 m.")
    return about, tags("ceiling", ["latillas", "pole ceiling", "latilla roof", "roof poles", "viga ceiling"], "ceiling", {"Wood": M("pine")}), [L("Wood", wood, .84)]



# ================================================================ PART 2: pueblo pieces
from na02 import poly
AD, AD_D, AD_L, ADH = "#cb9f72", "#b08358", "#d9b186", "#4a3424"
NA = "native_american"
def lumpy(n, seed, pts, c, size=(.34, .26, .06), blend=.05, mode="add"):
    """Flat soft swellings of plaster: pts = (x, y, z) on a face."""
    rn = random.Random(seed)
    return [ball(f"{n}{i}", R(q), R([size[0]*rn.uniform(.7, 1.2), size[1]*rn.uniform(.7, 1.2), size[2]]), c, blend=blend) for i, q in enumerate(pts)]
def flat_log(n, p0, p1, r, c, heart=True):
    """Peeled log between two points with light end grain."""
    out = [rod(n, p0, p1, r, c, .1)]
    d = [q-p for p, q in zip(p0, p1)]; l = math.sqrt(sum(x*x for x in d)); u = [x/l for x in d]
    for i, (p, sg) in enumerate(((p0, -1), (p1, 1))):
        at = lambda t: [p[k]+sg*u[k]*t for k in range(3)]
        out += [rod(f"{n}e{i}", at(-.03), at(.004), r*.86, "#d9b182", 0), rod(f"{n}r{i}", at(-.03), at(.007), r*.55, "#c29364", 0), rod(f"{n}h{i}", at(-.03), at(.010), r*.2, "#a2764c", 0)]
    return out


@design("walls/parapet_stepped", NA)
def parapet_stepped():
    D = .42; hs = [.46, .76, 1.06, 1.45]
    body = []
    for i, h in enumerate(hs):
        a = -1.0+i*.5
        body.append(bx(f"step{i}", a, 1.2, 0 if i == 0 else hs[i-1]-.2, h, -D/2, D/2, AD, .2, blend=0 if i == 0 else .035))
    body.append(bx("base", -1.2, 1.2, 0, .24, -D/2, D/2, AD, .02))
    for s in (1, -1):
        body += lumpy(f"l{s}", 3+s, [(x, y, s*(D/2-.012)) for x, y in ((-.72, .22), (-.3, .5), (.1, .3), (.3, .75), (.62, .55), (.72, 1.08), (-.02, .62), (.5, .2))], AD, (.34, .24, .055))
    body.append(box("ends", [0, 1.0, 0], [2.0, 2.0, 1.0], AD, mode="intersect"))
    for i, (x, y, a) in enumerate(((-.55, .2, 35), (.15, .46, -30), (.55, .86, 40), (.8, .34, -35))):
        body.append(box(f"crack{i}", [x, y, D/2+.012], [.2, .012, .03], AD_D, rotate=[0, 0, a], mode="sub", round=.5))
    about = ("Mass: a stepped adobe parapet: four rounded steps rising from left to right, the plaster softly swelling with a few hairline cracks. Both ends flat and square at x +-1, for sitting on a wall top or in a row.")
    return about, tags("parapet", ["stepped parapet", "adobe wall top", "pueblo parapet", "stair wall", "step wall"], "ground", {"Adobe": M("adobe")}, sockets=walls(1.0)), [L("Adobe", body, .96)]


@design("doors/lintel_adobe_carved", NA)
def lintel_adobe_carved():
    W, H, D = 1.8, .42, .34; y0 = .30; zf = D/2
    body = [bx("beam", -W/2, W/2, y0, y0+H, -D/2, D/2, AD, .1)]
    for s in (-1, 1): body.append(bx(f"block{s}", s*.66-.16, s*.66+.16, 0, y0+.06, -D/2+.02, D/2-.02, AD, .14, blend=.012))
    body += lumpy("l", 4, [(-.7, y0+.33, D/2-.028), (.6, y0+.1, D/2-.028), (.1, y0+.36, -D/2+.028), (-.5, y0+.15, -D/2+.028)], AD, (.3, .18, .056), .03)
    mid = y0+.21
    def recess(n, x0, x1): return bx(n, x0, x1, mid-.115, mid+.115, zf-.045, zf+.2, AD_D, .03, mode="sub")
    body += [recess("rl", -.74, -.24), recess("rr", .24, .74), bx("rm", -.19, .19, mid-.13, mid+.13, zf-.04, zf+.2, AD_D, .02, mode="sub")]
    z = zf-.034
    def ridge(n, pts, r=.022, c=AD_L): return spl(n, [(x, y, z, r) for x, y in pts], c)
    # left: rolling hills and a spiral;  middle: a stepped peak;  right: small peaks
    body += [ridge("wave", [(-.73, mid-.07), (-.66, mid-.01), (-.60, mid-.07), (-.53, mid+.02), (-.45, mid-.07), (-.40, mid-.02), (-.35, mid-.08), (-.24, mid-.08)], .024),
             ridge("curl", [(-.34, mid+.02), (-.29, mid+.07), (-.36, mid+.085), (-.385, mid+.045), (-.345, mid+.035)], .018),
             ridge("peak", [(-.17, mid-.105), (0, mid+.10), (.17, mid-.105)], .034), ridge("inner", [(-.065, mid-.11), (0, mid-.025), (.065, mid-.11)], .024),
             ridge("hills", [(.24, mid-.08), (.31, mid-.065), (.37, mid+.015), (.43, mid-.065), (.50, mid-.01), (.56, mid-.07), (.62, mid+.035), (.69, mid-.07), (.74, mid-.075)], .022),
             ball("sun", [.34, mid+.065, z], [.065, .065, .05], AD_L)]
    about = ("Mass: a thick adobe lintel beam resting on two short blocks, edges soft. Cut: two long framed panels and a middle one in the front face, filled with our own raised motifs: rolling lines and a curl, a stepped peak, small hills and a sun.")
    return about, tags("lintel", ["carved lintel", "door lintel", "adobe beam", "door head", "window lintel"], "wall", {"Adobe": M("adobe", finish=["carved"])}), [L("Adobe", body, .96)]


SAND = ["#c39869", "#b4895d", "#cfa677", "#a87f56", "#bd9268"]
@design("walls/corner_sandstone", NA)
def corner_sandstone():
    rn = random.Random(9); stones, core = [], []
    O, T, end = .75, .5, -.75; zc = O-T/2
    hs = [.26, .15, .17, .24, .14, .19, .16, .22, .15, .2]; k = 2.0/sum(hs); y = 0
    for i, h in enumerate(hs):
        h *= k; big = h > .2
        for leg in ("x", "z"):
            owns = (i % 2 == 0) == (leg == "x")
            far = O if owns else O-T-.015
            a = end; j = 0
            while a < far-.01:
                w = rn.uniform(.24, .46)*(1.25 if big else 1)
                if far-(a+w) < .2: w = far-a
                if owns and far-(a+w) <= .001: a2 = far
                else: a2 = a+w
                p = rn.uniform(-.028, .028); col = SAND[rn.randrange(5)]
                u0, u1 = a+(.012 if a == end else .012), a2-(.0 if a2 >= far else .012)
                v0, v1 = zc-T/2-p, zc+T/2+p
                hh = h-.018+rn.uniform(-.012, .004)
                kw = dict(rd=.34 if big else .45, rotate=[r4(rn.uniform(-2.5, 2.5)), r4(rn.uniform(-3, 3)), r4(rn.uniform(-2.5, 2.5))])
                nm = f"{leg}{i}_{j}"
                stones.append(bx(nm, u0, u1, y+.004, y+.004+hh, v0, v1, col, **kw) if leg == "x" else bx(nm, v0, v1, y+.004, y+.004+hh, u0, u1, col, **kw))
                a = a2; j += 1
        y += h
    stones = [grp("x_leg", [q for q in stones if q["name"][0] == "x"]+[box("endx", [end+1.5, 1.2, 0], [3, 2.6, 3], SAND[1], mode="intersect")]),
              grp("z_leg", [q for q in stones if q["name"][0] == "z"]+[box("endz", [0, 1.2, end+1.5], [3, 2.6, 3], SAND[1], mode="intersect")])]
    core = [bx("cx", end+.02, O-.09, 0, 1.93, zc-T/2+.075, zc+T/2-.075, "#8a6a4a"), bx("cz", zc-T/2+.075, zc+T/2-.075, 0, 1.93, end+.02, O-.09, "#8a6a4a")]
    so = {"left": {"joins": "wall", "at": [end, 0, zc], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [zc, 0, end], "dir": [0, 0, -1]}}
    about = ("Mass: a corner of a dry sandstone wall: ten uneven courses of rough blocks, thick and thin, the two legs interlocking by turns at the corner, dark mud pinning behind the joints. Both legs end flat at their sockets. .5 thick, 2 m high.")
    return about, tags("wall", ["sandstone corner", "stone wall corner", "pueblo stone corner", "masonry corner", "ruin corner"], "ground", {"Stone": M("sandstone"), "Mud": M("mud")}, sockets=so), \
        [L("Stone", stones, .95), L("Mud", core, .97)]


@design("roofs/spout_log", NA)
def spout_log():
    r = .19; h = .6; rn = random.Random(5); out, inn = "#8a6a4a", "#b78c5f"
    body = [spl("log", [(0, r, -h-.15, r*.95), (.008, r-.004, -.35, r), (-.006, r+.004, 0, r*.93), (.01, r, .3, r*.99), (0, r, h+.15, r*.92)], out),
            box("cut", [0, r+.5+.035, 0], [1, 1, 2], inn, mode="sub"),
            spl("bore", [(0, r+.08, -h-.3, r*.76), (.006, r+.075, 0, r*.72), (0, r+.07, h+.3, r*.73)], inn, mode="sub"),
            box("ends", [0, .4, 0], [1, .8, 2*h], "#c8a070", mode="intersect")]
    for i, (a, z0, z1) in enumerate(((-155, -.5, .1), (-125, -.1, .55), (-95, -.55, -.15), (-55, .0, .5), (-25, -.45, .2), (-170, .15, .58), (-8, -.1, .4))):
        aa = math.radians(a); x, y = math.cos(aa)*r*.97, r+math.sin(aa)*r*.97
        body.append(spl(f"bark{i}", [(x, y, z0, .009), (x*1.03, r+(y-r)*1.03, (z0+z1)/2, .014), (x, y, z1, .009)], "#5b422d", mode="sub"))
    body += [ball("knot", [r*.93, r-.01, .1], [.08, .1, .17], out, blend=.03), ball("knot_eye", [r*.93+.04, r-.01, .1], [.035, .04, .075], "#4d3624", mode="sub")]
    for i, x in enumerate((-.045, .05)):
        body.append(spl(f"grain{i}", [(x, r-.065, -.5+i*.2, .007), (x*.8, r-.062, .0, .008), (x, r-.065, .35+i*.15, .007)], "#8e6742", mode="sub"))
    about = ("Mass: a water spout (canale): a short weathered log split and hollowed into an open trough, both ends sawn flat, bark splits and a knot outside, paler wood inside. The back end goes into the wall, water leaves at the front.")
    return about, tags("spout", ["water spout", "canale", "roof drain", "gutter", "log trough"], "wall", {"Wood": M("pine", finish=["carved"])},
                       sockets={"water": {"for": "water", "at": [0, r4(r-.04), h], "dir": [0, 0, 1], "size": .2}}), [L("Wood", body, .84)]


@design("roofs/chimney_pot_clay", NA)
def chimney_pot_clay():
    c, cd = "#b26e4a", "#96573a"
    body = [bx("base", -.34, .34, 0, .40, -.34, .34, c, .16),
            box("flare", [0, .44, 0], [.67, .30, .67], c, cone=.36, round=.05, blend=.045),
            box("neck", [0, .70, 0], [.46, .40, .46], c, cone=.13, round=.12, blend=.08),
            bx("rim", -.265, .265, .86, 1.02, -.265, .265, c, .22, blend=.012)]
    body += lumpy("lf", 7, [(-.12, .2, .318), (.15, .3, .318), (0, .16, -.318)], c, (.24, .2, .06), .03)
    body += [box("flue", [0, .90, 0], [.26, .62, .26], "#3a2418", mode="sub", round=.12),
             box("crack", [.08, .33, .345], [.012, .18, .03], cd, rotate=[0, 0, 30], mode="sub"), box("crack2", [-.345, .2, -.06], [.03, .2, .012], cd, rotate=[25, 0, 0], mode="sub"),
             box("flat", [0, -.5, 0], [2, 1, 2], c, mode="sub")]
    about = ("Mass: a small square clay chimney: a wide soft-edged base flaring in to a narrower neck with a thick square rim, the square flue open and dark.")
    return about, tags("chimney", ["clay chimney", "chimney pot", "adobe chimney", "smoke stack", "pueblo chimney"], "roof", {"Clay": {"material": "clay", "hollow": True}},
                       sockets={"smoke": {"for": "smoke", "at": [0, 1.0, 0], "size": .24}}), [L("Clay", body, .9)]


@design("doors/doorframe_carved", NA)
def doorframe_carved():
    xi, xo, D = .52, .72, .54; y0, H = 2.02, 2.28; c, cl, dk = "#8a5f3e", "#a1754d", "#4e3321"
    wood = [bx("lintel", -.92, .92, y0, H, -D/2, D/2, "#94694a", .06), bx("cap_line", -.93, .93, H-.045, H, -D/2-.012, D/2+.012, cl, .1),
            bx("head", -xi-.02, xi+.02, y0-.07, y0+.01, -D/2+.09, D/2-.09, dk, .1)]
    for s in (-1, 1):
        a, b = sorted((s*xi, s*xo))
        wood += [bx(f"jamb{s}", a, b, 0, y0+.02, -D/2+.02, D/2-.02, c, .07), bx(f"foot{s}", a-.012, b+.012, 0, .10, -D/2+.005, D/2-.005, cl, .12)]
        for q in (-1, 1):
            z = q*(D/2-.02)
            wood += [bx(f"cap{s}{q}", a-.012, b+.012, y0-.17, y0-.11, z-.03, z+.03, cl, .15), bx(f"cap2{s}{q}", a+.025, b-.025, y0-.30, y0-.21, z-.025, z+.025, cl, .15),
                     bx(f"cap3{s}{q}", a+.06, b-.06, y0-.37, y0-.31, z-.02, z+.02, cl, .15),
                     bx(f"groove{s}{q}", (a+b)/2-.018, (a+b)/2+.018, .18, y0-.45, z-.018, z+.018, dk, .3, mode="sub")]
        wood.append(bx(f"endcheck{s}", s*.92-.03, s*.92+.03, y0+.09, y0+.11, -D/2+.05, D/2-.05, dk, mode="sub"))
    # flowing scroll in a sunk panel on both faces of the lintel
    mid = y0+.11
    for q in (-1, 1):
        z = q*(D/2)
        wood.append(bx(f"panel{q}", -.66, .66, mid-.085, mid+.085, z-.028, z+.028, "#6e4a30", .1, mode="sub"))
        def sc(n, pts, rr=.019): return spl(n, [(x, y, z-q*.022, rr) for x, y in pts], "#b88a5e")
        for h in (-1, 1):
            wood += [sc(f"sA{q}{h}", [(h*.02, mid-.05), (h*.13, mid+.05), (h*.27, mid+.045), (h*.30, mid-.02), (h*.235, mid-.04), (h*.21, mid+.005)]),
                     sc(f"sB{q}{h}", [(h*.30, mid-.03), (h*.40, mid-.055), (h*.52, mid+.02), (h*.60, mid+.052), (h*.645, mid+.0), (h*.585, mid-.025), (h*.555, mid+.008)], .017),
                     sc(f"sC{q}{h}", [(h*.45, mid+.055), (h*.38, mid+.02), (h*.36, mid+.06)], .013)]
        wood.append(ball(f"bud{q}", [0, mid+.025, z-q*.02], [.085, .085, .05], "#b88a5e"))
    about = ("Mass: an open timber doorway: two square jambs and a heavy overhanging lintel. Carved: a sunk panel with a flowing mirrored scroll on both faces of the lintel, stepped blocks under it on each jamb, a long groove down each jamb. No door leaf.")
    return about, tags("doorframe", ["carved doorway", "door frame", "wooden doorway", "entrance", "portal", "archway"], "opening", {"Wood": M("pine", finish=["carved"])},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.24, 2.14]}), [L("Wood", wood, .84)]


@design("interior/banco", NA)
def banco():
    body = [bx("seat", -.9, .9, 0, .48, -.30, .36, AD, .2), bx("back", -.9, .9, .10, .95, -.34, -.08, AD, .34, blend=.045),
            bx("plinth", -.89, .89, 0, .12, -.33, .355, AD, .08, blend=.03)]
    body += lumpy("lf", 2, [(-.6, .2, .332), (-.05, .28, .332), (.55, .17, .332)], AD, (.42, .26, .06), .04)
    body += lumpy("lb", 5, [(-.4, .7, -.108), (.35, .66, -.108), (.1, .78, -.315), (-.55, .4, -.315)], AD, (.4, .26, .06), .04)
    body += [ball("sag", [.15, .545, .12], [.9, .14, .34], AD, mode="sub", blend=.06), box("flat", [0, -.5, 0], [3, 1, 2], AD, mode="sub")]
    for i, (x, y, a, l) in enumerate(((-.62, .14, 25, .2), (-.5, .2, -50, .12), (.45, .26, -20, .18), (.56, .2, 60, .13), (.2, .09, 10, .16))):
        body.append(box(f"crack{i}", [x, y, .362], [l, .012, .03], AD_D, rotate=[0, 0, a], mode="sub", round=.5))
    about = ("Mass: a built-in adobe bench: a solid rounded seat block with a thick rounded back along the rear, soft plaster swellings, a worn dip in the seat and a few cracks in the front.")
    return about, tags("bench", ["banco", "adobe bench", "clay seat", "built-in seat", "pueblo bench"], "ground", {"Adobe": M("adobe")}), [L("Adobe", body, .96)]


@design("roofs/hatch_kiva", NA)
def hatch_kiva():
    rn = random.Random(31); w, T = .56, .11; mud = []
    mud += [bx("slab", -.70, .70, 0, .085, -.66, .66, AD, .1)]
    for i, (x, z, sx, sz) in enumerate(((-.66, -.4, .3, .5), (-.67, .25, .24, .6), (.67, -.2, .26, .7), (.63, .45, .34, .42), (-.25, -.66, .6, .24), (.35, -.63, .55, .28), (-.3, .66, .65, .22), (.3, .64, .5, .3), (-.6, .55, .3, .3), (.6, -.55, .28, .3))):
        mud.append(ball(f"edge{i}", [x, .02, z], [sx, .14, sz], AD, blend=.05))
    mud += [box("hole", [0, .1, 0], [2*(w-T), .6, 2*(w-T)], AD_D, mode="sub", round=.03), box("flat", [0, -.5, 0], [3, 1, 3], AD, mode="sub")]
    wood = []
    cols = ["#866244", "#977050", "#7a583c"]
    for j, (y0, y1) in enumerate(((.065, .20), (.205, .34))):
        for s in (-1, 1):
            o = .014 if j else 0
            wood += [bx(f"bx{j}{s}", -w, w, y0, y1, s*(w-T/2)-T/2+o, s*(w-T/2)+T/2-o, cols[(j+s) % 3], .08),
                     bx(f"bz{j}{s}", s*(w-T/2)-T/2+o, s*(w-T/2)+T/2-o, y0, y1, -w, w, cols[(j+s+1) % 3], .08)]
            wood.append(rod(f"gx{j}{s}", (-w+.12, (y0+y1)/2+rn.uniform(-.02, .02), s*(w-o+.004)), (w-.2, (y0+y1)/2+rn.uniform(-.02, .02), s*(w-o+.004)), .01, "#553b28", mode="sub"))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx*(w-.045), sz*(w-.045)
            wood += [bx(f"post{sx}{sz}", x-.075, x+.075, .05, .42, z-.075, z+.075, "#8f6a49", .1), bx(f"pcap{sx}{sz}", x-.038, x+.038, .41, .44, z-.038, z+.038, "#b08a62", .2)]
    about = ("Mass: the roof hatch of a kiva: a square frame of two courses of heavy adzed planks with four corner posts, set on an irregular adobe collar; the middle open down into the kiva, for a ladder.")
    return about, tags("hatch", ["kiva hatch", "roof hatch", "smoke hole", "roof opening", "trap door frame"], "roof", {"Wood": M("pine"), "Adobe": M("adobe")},
                       sockets={"smoke": {"for": "smoke", "at": [0, .34, 0], "size": .7}}), [L("Wood", wood, .86), L("Adobe", mud, .96)]


@design("floors/flagstones", NA)
def flagstones():
    E = .8; t = .10; g = .016
    cols = ["#c59c70", "#b9916a", "#cfa87c", "#b08a62"]
    shapes = [[(-E, -E), (-.17, -E), (-.20, -.45), (-.33, -.19), (-E, -.22)],          # corner
              [(-.17, -E), (.33, -E), (.30, -.36), (.0, -.24), (-.20, -.45)],          # mid side
              [(.33, -E), (E, -E), (E, -.13), (.42, -.10), (.30, -.36)],               # corner
              [(.42, -.10), (E, -.13), (E, .40), (.33, .36), (.24, .08)],
              [(.33, .36), (E, .40), (E, E), (.10, E), (.08, .40)],
              [(-.38, .33), (.08, .40), (.10, E), (-.36, E)],
              [(-E, .20), (-.38, .33), (-.36, E), (-E, E)],
              [(-E, -.22), (-.33, -.19), (-.27, .05), (-.38, .33), (-E, .20)],
              [(-.33, -.19), (-.20, -.45), (.0, -.24), (-.02, -.04), (-.27, .05)],      # centre pieces
              [(.0, -.24), (.30, -.36), (.42, -.10), (.24, .08), (-.02, -.04)],
              [(-.27, .05), (-.02, -.04), (.24, .08), (.08, .40), (-.38, .33)]]
    stones = []
    def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1]))/2
    for i, pts in enumerate(shapes):
        cx, cz = sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts)
        q = []
        for x, z in pts:
            d = math.hypot(x-cx, z-cz); f = max(0, 1-g*1.4/d)
            q.append((x if abs(abs(x)-E) < 1e-6 else cx+(x-cx)*f, z if abs(abs(z)-E) < 1e-6 else cz+(z-cz)*f))
        if area(q) < 0: q = q[::-1]
        th = t-.012*((i*5) % 3)
        k = poly("p", q, th, cols[i % 4])
        for e in k["children"][1:]: e["blend"] = .012
        stones.append(grp(f"flag{i}", [k], at=R([0, .02+th/2, 0]), rotate=[90, 0, 0]))
    bed = [bx("sand", -E, E, 0, .03, -E, E, "#8c6c4c")]
    about = ("Mass: a square of floor paved with eleven irregular sandstone flags fitted with narrow joints: four corner stones, side stones and three small ones in the middle, on a sand bed. The outer edges are flat and straight at +-.8 m: repeats both ways at 1.6 m.")
    return about, tags("floor", ["flagstones", "stone floor", "paving", "sandstone paving", "flag floor", "paved floor"], "ground", {"Stone": M("sandstone"), "Sand": M("soil")}), [L("Stone", stones, .94), L("Sand", bed, .98)]


@design("posts/post_corbel_log", NA)
def post_corbel_log():
    c, cl, dk = "#b58653", "#c3955f", "#73502f"; rn = random.Random(14)
    wood = [spl("post", [(0, -.15, 0, .135), (.012, .7, .008, .125), (-.008, 1.5, -.005, .115), (0, 2.45, 0, .118)], c),
            box("foot", [0, -.5, 0], [1, 1, 1], c, mode="sub")]
    wood += [spl("fork", [(-.02, 1.38, 0, .085), (.13, 1.68, 0, .074), (.36, 2.02, 0, .062), (.58, 2.36, 0, .060)], cl, blend=.05)]
    wood += flat_log("corbel", (-.82, 2.45, 0), (.92, 2.45, 0), .16, cl)
    wood += [ball("knot", [.45, 2.50, .14], [.11, .08, .06], c, blend=.025), ball("knot_eye", [.45, 2.50, .175], [.05, .035, .03], dk, mode="sub"),
             ball("knot2", [.02, .95, .115], [.07, .12, .05], c, blend=.025), ball("knot2_eye", [.02, .95, .145], [.028, .06, .024], dk, mode="sub")]
    for i, (a, y0, y1) in enumerate(((60, .2, 1.1), (110, .9, 1.8), (80, 1.6, 2.2), (15, .4, 1.3), (195, .5, 1.6), (280, 1.0, 2.0))):
        x, z = math.cos(math.radians(a))*.121, math.sin(math.radians(a))*.121
        wood.append(spl(f"check{i}", [(x, y0, z, .010), (x*.98, (y0+y1)/2, z*.98, .012), (x*.95, y1, z*.95, .009)], dk, mode="sub"))
    for i, (x0, x1, a) in enumerate(((-.75, -.2, 75), (.1, .75, 45), (-.55, .2, 130))):
        y, z = 2.45+math.sin(math.radians(a))*.158, math.cos(math.radians(a))*.158
        wood.append(spl(f"crack{i}", [(x0, y, z, .010), ((x0+x1)/2, y, z, .012), (x1, y, z, .009)], dk, mode="sub"))
    about = ("Mass: a peeled forked log post, its side branch rising as a natural brace, carrying a short thick corbel log across its top, both ends of the corbel sawn flat with rings. Drying checks and two knots.")
    return about, tags("post", ["forked post", "log post", "corbel post", "roof post", "support post", "portal post"], "ground", {"Wood": M("pine")}), [L("Wood", wood, .82)]


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh20/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
