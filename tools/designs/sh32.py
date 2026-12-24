"""SH32: more of the Indian kit (sh29). Usage: python tools/designs/sh32.py [type ...]  (writes candidates/cNN.json)."""
import json, math, sys
from sh29 import *          # noqa: F401,F403  (kit: ashlar, mouldings, arches, petals, colours, measures)
from sdfkit import ball, box, cyl, grp, lin, rad, lathe, S, L, almond, almond_ring

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "indian/architecture/" + p; FUN[t] = fn; return fn
    return f

def spl(n, pts, c, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": 0, "curvature": 1, **k}
def interp(tab, y):
    for (y0, r0), (y1, r1) in zip(tab, tab[1:]):
        if y <= y1: return r0+(r1-r0)*max(0, y-y0)/(y1-y0)
    return tab[-1][1]
def polar(r, a, y): return (r*sin(a), y, r*cos(a))
def spiral(cz, cy, r0, a0, hand, turns=1.5, r1=.022, per=10):
    n = int(turns*per)
    return [(cz+(r0+(r1-r0)*i/n)*cos(a0+hand*360*turns*i/n), cy+(r0+(r1-r0)*i/n)*sin(a0+hand*360*turns*i/n)) for i in range(n+1)]

# ---------------------------------------------------------------- shared: ribbed dome, lotus cap, small column
def dome(n, y0, H, Rm, N, c, cl, mid=.42, z=0.0, bead=True):
    """Pumpkin / bulbous ribbed dome: N round lobes, each a thick spline down a meridian, over a core."""
    k = 1-mid
    rr_ = lambda t: Rm*math.sqrt(max(0, 1-((t-mid)/k)**2))
    s = math.sin(math.pi/N)*1.12
    ts = [0, .08, .18, .3, mid, .55, .66, .76, .84, .90, .945]
    core = [(0, y0)]+[(rr_(t)*(1-s*.95), y0+H*t+.001) for t in ts]+[(rr_(.975)*.7, y0+H*.975), (0, y0+H*.985)]
    lobes, beads = [], []
    for i in range(N//4):                                   # one quarter, mirrored
        a = 360*(i+.5)/N
        pts = [(*polar(rr_(t)*(1-s), a, y0+H*t), max(.012, rr_(t)*s)) for t in ts]
        lobes.append(spl(f"{n}r{i}", pts, c))
    for i in range(N//4+1):
        if bead:
            beads.append(spl(f"{n}b{i}", [(*polar(rr_(t)*(1-s*.62), 360*i/N, y0+H*t), max(.01, Rm*.016)) for t in ts[:-1]], cl))
    out = [turned(n+"_core", core, c), grp(n+"_q", lobes+beads, mirror="xz")]
    out.append(box(n+"_flat", [0, r4(y0-1), 0], [8, 2, 8], c, mode="sub"))
    return grp(n, out, at=R([0, 0, z]))
def lotus_cap(n, y, r, h, m, c, cl, z=0.0):
    """Petals lying on a dome top, tips down and out."""
    kids = [turned(n+"_disc", [(0, y-h*.05), (r*.72, y), (r*.5, y+h*.45), (r*.3, y+h*.8), (0, y+h)], c)]
    q = []
    for i in range(m//4):
        a = 360*(i+.5)/m; w = r*math.sin(math.pi/m)
        q.append(spl(f"{n}{i}", [(*polar(r*.16, a, y+h*.95), w*.25), (*polar(r*.42, a, y+h*.66), w*.55), (*polar(r*.68, a, y+h*.34), w*.95),
                                    (*polar(r*.90, a, y+h*.14), w*.55), (*polar(r*1.06, a, y+h*.16), .01)], cl))
    kids.append(grp(n+"_q", q, mirror="xz"))
    kids.append(turned(n+"_boss", [(0, y+h*.8), (r*.30, y+h*.82), (r*.33, y+h*1.02), (r*.22, y+h*1.16), (0, y+h*1.17)], c))
    return grp(n, kids, at=R([0, 0, z]))
def bud(n, y, r, h, c, z=0.0, x=0.0):
    return grp(n, [turned("b", [(0, y), (r*.55, y+.001), (r*.42, y+h*.1), (r*.85, y+h*.22), (r, y+h*.38), (r*.78, y+h*.55), (r*.36, y+h*.72), (r*.14, y+h*.9), (0, y+h)], c)], at=R([x, 0, z]))
def post_col(n, x, y0, y1, z, r, c, cl):
    """A slim carved column: square base and cap, turned shaft."""
    h = y1-y0
    return grp(n, [bx("base", -r*1.5, r*1.5, 0, h*.10, -r*1.5, r*1.5, c, .05),
                   turned("shaft", [(0, h*.09), (r*1.3, h*.095), (r*1.35, h*.15), (r*.9, h*.20), (r, h*.24), (r*.82, h*.78), (r*1.15, h*.80), (r*1.15, h*.83), (r*.8, h*.85), (r*1.45, h*.93), (0, h*.931)], cl),
                   bx("cap", -r*1.6, r*1.6, h*.92, h, -r*1.6, r*1.6, c, .05)], at=R([x, y0, z]))

# ================================================================ PART 1
@design("orders/capital_lotus_marble")
def capital_lotus_marble():
    sh = [turned("shaft", [(0, 0), (.195, .001), (.19, .20), (0, .201)], MAR),
          turned("astragal", [(0, .19), (.20, .191), (.245, .205), (.258, .228), (.245, .252), (.205, .265), (0, .266)], MAR_L)]
    def petals(tag, tab, y0, y1, half, m, turn, c, rim, roll, rib=True):
        ym = (y0+y1)/2; b = (y1-y0)/2
        ys = [y0+(y1-y0)*i/8 for i in range(9)]
        def shell(n, lift, t, col):
            return turned(n, [(0, y0)]+[(interp(tab, y)+lift, y+(.001 if y == y0 else 0)) for y in ys]+[(0, y1+.002)], col)
        def window(col, **k): return almond("w", [0, r4(ym), .3], half, b, .6, col, mode="intersect", **k)
        leaf = [grp("face", [shell("s", 0, 0, c), window(c)]),
                grp("edge", [shell("s", .008, 0, rim), window(rim), almond("in", [0, r4(ym), .3], half-.014, b-.022, .8, rim, mode="sub")])]
        if rib:
            leaf.append(spl("rib", [(0, y, interp(tab, y)+.006, r_) for y, r_ in zip(ys[1:-1], (.014, .016, .017, .017, .015, .013, .012))], rim))
        if roll:
            rt = interp(tab, y1)
            leaf.append(cyl("roll", R([0, y1-.014, rt+.012]), roll*1.25, half*1.6, rim, axis="x", round=.65))
        if m % 8 == 0 and turn == 0:
            return [grp(f"{tag}_a", [grp("t", leaf, rotate=[0, 0, 0])], mirror="z"), grp(f"{tag}_b", [grp("t", leaf, rotate=[0, 90, 0])], mirror="x"), grp(f"{tag}_d", [grp("t", leaf, rotate=[0, 45, 0])], mirror="xz")]
        return [grp(f"{tag}{i}", [grp("t", leaf, rotate=[0, turn+360*i/m, 0])], mirror="xz") for i in range(int(round((90-turn)/(360/m))) )]
    bell = [(.25, .19), (.33, .21), (.41, .232), (.50, .25), (.56, .275), (.60, .31), (.64, .34)]
    sh.append(turned("bell", [(0, .248), (.17, .249)]+[(r-.055, y) for y, r in bell[1:]]+[(0, .641)], MAR_D))
    big = [(.28, .215), (.36, .252), (.45, .272), (.52, .28), (.57, .298), (.61, .33), (.66, .37)]
    sh += petals("back", [(y, r-.022) for y, r in big], .30, .66, .092, 8, 22.5, MAR, MAR_L, .028, rib=False)
    sh += petals("big", big, .27, .645, .118, 8, 0, MAR, MAR_L, .032)
    low = [(.24, .21), (.29, .248), (.33, .27), (.37, .31)]
    sh += petals("low", low, .21, .37, .055, 16, 11.25, MAR, MAR_L, 0, rib=False)
    sh += [sq("abacus_low", .625, .675, .385, MAR, .02), sq("abacus_step", .67, .71, .41, MAR_L, 0), sq("abacus", .71, .80, .45, MAR, .03), sq("abacus_line", .80, .82, .425, MAR_L, 0)]
    about = ("Mass: a marble capital: a round neck of shaft, a torus astragal, a flaring bell and a square stepped abacus. Carved: sixteen short lotus petals with out turned tips, eight broad petals with rims and a midrib whose tips roll outward, and a second ring of eight behind.")
    return about, tags("capital", ["lotus capital", "marble capital", "column top", "pillar head", "lotus column head"], "surface", {"Marble": CARVED("marble")}, setting=["palace", "temple"]), [L("Marble", sh, .4)]

@design("brackets/bracket_wood_carved")
def bracket_wood_carved():
    W, WL, WD = TEAK, TEAK_L, TEAK_D
    zc, yc, Rr = .70, .13, .535
    pts = [(zc-(Rr-.012)*cos(t), yc+(Rr-.012)*sin(t)) for t in (12, 34, 56, 78)]
    def disc_(n, z, y, r, t, c, **k): return cyl(n, R([0, y, z]), r4(r), r4(2*t), c, axis="x", **k)
    def band(n, ro, lo, li, t, c):
        return grp(n, [disc_("o", zc, yc, ro, t, c), *[disc_(f"lo{i}", z, y, lo, t, c) for i, (z, y) in enumerate(pts)],
                       disc_("i", zc, yc, Rr-.05, .3, c, mode="sub"), *[disc_(f"li{i}", z, y, li, .3, c, mode="sub") for i, (z, y) in enumerate(pts)],
                       bx("clip", -.2, .2, .13, .83, .08, zc, c, mode="intersect")])
    rib = [band("rib", Rr+.015, .135, .082, .036, W), band("bead", Rr+.028, .150, .128, .044, WL)]
    strands = []
    def scroll(z, y, r, a0, hand, turns=1.4): strands.append(spiral(z, y, r, a0, hand, turns, .018))
    scroll(.235, .655, .122, -90, 1, 1.7); scroll(.45, .735, .078, 200, -1, 1.5); scroll(.60, .765, .045, 180, 1, 1.2)
    scroll(.165, .47, .078, 90, -1, 1.5); scroll(.135, .33, .05, 70, 1, 1.2); scroll(.375, .62, .052, 20, 1, 1.3); scroll(.135, .77, .048, 0, -1, 1.2)
    strands += [[(.09, .535), (.20, .545), (.30, .555), (.355, .66), (.40, .80), (.52, .825)], [(.235, .775), (.33, .80), (.45, .815)], [(.09, .40), (.19, .395), (.235, .46), (.27, .53)],
                [(.29, .545), (.40, .565), (.44, .63)], [(.52, .72), (.565, .70), (.60, .715), (.66, .765), (.70, .80)], [(.09, .66), (.115, .665)], [(.09, .27), (.14, .25), (.165, .30)],
                [(.09, .72), (.17, .70), (.23, .66)], [(.30, .65), (.33, .71), (.39, .735)], [(.165, .47), (.20, .53), (.19, .57)], [(.45, .735), (.47, .80), (.47, .825)],
                [(.09, .60), (.13, .57), (.18, .555)], [(.36, .825), (.34, .76), (.30, .745)]]
    fret = [spl(f"s{i}", [(0, y, z, .017) for z, y in p], WL) for i, p in enumerate(strands)]
    fret += [disc_(f"boss{i}", z, y, r, .03, WL, round=.3) for i, (z, y, r) in enumerate(((.235, .655, .034), (.45, .735, .027), (.165, .47, .027), (.60, .765, .02), (.375, .62, .02)))]
    fret = grp("openwork", fret+[bx("slab", -.019, .019, .2, .84, .06, .72, WL, mode="intersect"),
                                 disc_("under", zc, yc, Rr, .3, WD, mode="sub")])
    frame_ = [bx("wall", -.06, .06, 0, .91, 0, .085, W, .03), bx("wall_face", -.055, .055, .20, .80, .06, .105, WL, .2),
              bx("beam", -.06, .06, .815, .905, 0, .76, W, .03), bx("beam_top", -.075, .075, .89, .935, 0, .785, WL, .05), bx("beam_low", -.06, .06, .79, .825, .08, .70, WL, .1),
              bx("beam_end", -.075, .075, .80, .895, .70, .775, WL, .1), bx("foot", -.075, .075, .10, .16, 0, .15, WL, .1), bx("foot2", -.08, .08, .155, .22, 0, .13, W, .1)]
    def drop(n, z, y, s):
        return grp(n, [turned("b", [(0, 0), (.02*s, .004*s), (.016*s, .03*s), (.042*s, .048*s), (.064*s, .075*s), (.064*s, .09*s), (.034*s, .115*s), (.028*s, .13*s), (.052*s, .14*s), (.052*s, .162*s), (.03*s, .172*s), (.03*s, .215*s), (0, .216*s)], WL)], at=R([0, y, z]))
    sh = frame_+rib+[fret, drop("drop_end", .69, .595, 1.08), drop("drop_foot", .075, -.02+.02, .55)]
    sh += [cyl("foot_drop", [0, .06, .075], .035, .10, W, round=.4)]
    about = ("Mass: a wall plate, a top beam and a brace between them, back on z 0, out along +z. Lower edge: a moulded quarter arc with four cusps. Fill: flat pierced scroll openwork with bosses, open right through. Added: a turned drop under the beam end and one at the foot.")
    return about, tags("bracket", ["wooden bracket", "corbel", "brace", "carved bracket", "eave support"], "wall", {"Wood": CARVED("teak")}, setting=["home", "palace", "temple"]), [L("Wood", sh, .65)]

@design("balconies/balcony_long")
def balcony_long():
    W, WL, WD = TEAK, TEAK_L, TEAK_D
    xs = [-2.42+.968*i for i in range(6)]; mids = [(a+b)/2 for a, b in zip(xs, xs[1:])]
    FZ = .86
    sh = [bx("back_low", -2.3, 2.3, .06, .80, 0, .07, WD), bx("back_rail", -2.35, 2.35, .06, .16, 0, .11, W, .1),
          bx("floor_low", -2.45, 2.45, .72, .80, 0, .90, W), bx("floor", -2.5, 2.5, .79, .90, 0, .98, WL, .02), bx("floor_bead", -2.5, 2.5, .90, .95, 0, .94, W, .2),
          bx("back", -2.45, 2.45, .90, 2.62, 0, .09, WD)]
    sh.append(grp("teeth", [box("t", [0, .745, .91], [.085, .085, .05], WL, rotate=[0, 0, 45])], repeat=lin(32, 1, 1, .15, 0, 0)))
    for i, x in enumerate(xs):
        sh.append(grp(f"corbel{i}", [bx("s0", -.07, .07, .08, .30, 0, .20, W, .15), bx("s1", -.08, .08, .28, .47, 0, .38, WL, .15), bx("s2", -.07, .07, .45, .62, 0, .60, W, .15), bx("s3", -.09, .09, .60, .73, 0, .86, WL, .1),
                                     cyl("c0", [0, .30, .19], .075, .12, WL, axis="x"), cyl("c1", [0, .47, .37], .075, .14, W, axis="x"), cyl("c2", [0, .62, .60], .08, .12, WL, axis="x"),
                                     bud("tip", .0, .055, .12, W, z=.09)], at=R([x, 0, 0])))
    for i, x in enumerate(xs):
        sh += [post_col(f"col{i}", x, .90, 2.50, FZ, .052, W, WL),
               grp(f"eb{i}", [bx("a", -.04, .04, 2.50, 2.66, FZ, 1.02, W, .2), bx("b", -.035, .035, 2.58, 2.70, FZ, 1.16, WL, .3)], at=R([x, 0, 0]))]
    # arches
    for i, x in enumerate(mids):
        sh.append(grp(f"arch{i}", [bx("slab", -.47, .47, 2.20, 2.52, -.035, .035, WL), cusped("cut", .385, 2.03, .42, 1.9, 2, .3, WD, mode="sub")], at=R([x, 0, FZ])))
        sh.append(grp(f"rose{i}", [ringz("a", .34, 2.41, .055, .028, -.01, .055, WL), ringz("b", -.34, 2.41, .055, .028, -.01, .055, WL)], at=R([x, 0, FZ])))
        # back windows with a lattice
        sh += [grp(f"win{i}", [pointed("o", .30, 1.90, .40, 1.02, .08, WL, z=.085), pointed("in", .235, 1.90, .32, 1.10, .2, WD, z=.13, mode="sub")], at=R([x, 0, 0])),
               grp(f"lat{i}", [bx("v", -.018, .018, 1.08, 2.20, .06, .10, WL), grp("h", [bx("h", -.25, .25, 0, .032, .06, .098, WL)], at=[0, 1.50, 0], repeat=lin(1, 4, 1, 0, .19, 0)),
                               grp("v2", [bx("v", .10, .13, 1.08, 2.10, .06, .095, WL)], mirror="x")], at=R([x, 0, 0]))]
    # balustrade, front and sides
    sh += [bx("rail", -2.45, 2.45, 1.40, 1.48, FZ-.04, FZ+.055, WL, .2), bx("rail_low", -2.45, 2.45, .95, 1.02, FZ-.035, FZ+.04, W, .1)]
    bal = turned("b", [(0, 1.0), (.022, 1.001), (.018, 1.07), (.038, 1.16), (.03, 1.24), (.015, 1.34), (.026, 1.41), (0, 1.411)], WL)
    for i, x in enumerate(mids):
        sh.append(grp(f"bal{i}", [bal], at=R([x, 0, FZ]), repeat=lin(6, 1, 1, .135, 0, 0)))
    side = [bx("rail", -.045, .045, 1.40, 1.48, .08, FZ, WL, .2), bx("rail_low", -.04, .04, .95, 1.02, .08, FZ, W, .1),
            grp("bal", [bal], at=[0, 0, .47], repeat=lin(1, 1, 5, 0, 0, .14)),
            grp("arch", [bx("slab", -.035, .035, 1.98, 2.52, .08, FZ, W), grp("cut", [cusped("c", .33, 2.02, .42, 1.8, 3, .3, WD)], at=[0, 0, .47], rotate=[0, 90, 0], mode="sub")])]
    sh += [grp("sides", [grp("side", side, at=[2.42, 0, 0])], mirror="x")]
    sh += [post_col("back_col_r", 2.42, .90, 2.50, .14, .05, W, WL), post_col("back_col_l", -2.42, .90, 2.50, .14, .05, W, WL)]
    # beam, eave and parapet
    sh += [bx("beam", -2.5, 2.5, 2.50, 2.64, 0, .93, WL, .02), bx("beam_bead", -2.5, 2.5, 2.60, 2.68, 0, .96, W, .2),
           grp("eave", [bx("slab", -2.5, 2.5, -.035, .035, -.66, .66, WL), grp("rib", [bx("r", -.02, .02, .02, .06, -.66, .66, W, .3)], repeat=lin(17, 1, 1, .30, 0, 0)),
                        bx("lip", -2.5, 2.5, -.075, .03, .61, .68, W, .2)], at=[0, 2.80, .66], rotate=[15, 0, 0]),
           bx("par", -2.42, 2.42, 2.78, 3.22, 0, .80, W), bx("par_cap", -2.5, 2.5, 3.20, 3.28, 0, .86, WL, .1), bx("par_base", -2.5, 2.5, 2.92, 2.98, 0, .84, WL, .2)]
    sh.append(grp("panels", [pointed("p", .055, 3.08, .085, 3.0, .08, WD, z=.80)], mode="sub", repeat=lin(27, 1, 1, .175, 0, 0)))
    about = ("Mass: a long teak balcony 5 m wide, 3.3 m high, .98 deep, back flat on z 0. Six stepped corbels, a moulded floor, six turned columns, five cusped arches with a turned baluster rail, arched lattice windows behind, a deep sloping eave and a panelled parapet. Ends flat at x +-2.5: repeats at 5 m.")
    return about, tags("balcony", ["covered balcony", "jharokha", "wooden balcony", "gallery", "haveli balcony"], "wall", {"Wood": CARVED("teak")}, setting=["home", "palace", "town"]), [L("Wood", sh, .65)]

def rosette(n, x, y, z, r, c, cd, m=6):
    return grp(n, [*[ball(f"p{k}", R([r*.62*cos(360*k/m), r*.62*sin(360*k/m), 0]), R([r*.8, r*.8, r*.6]), c) for k in range(m)], ball("eye", [0, 0, r4(r*.15)], r4(r*.62), cd)], at=R([x, y, z]))

@design("interior/niche_cusped")
def niche_cusped():
    C, CL_, CD = "#cdb594", "#e2d0b0", "#8c7256"
    W2, H = .60, 1.62
    a, y0, h = .35, .95, .44
    sh = [bx("slab", -W2, W2, 0, H, 0, .16, C),
          bx("field", -.47, .47, .13, 1.49, .135, .3, CD, mode="sub"),
          cusped("niche", a, y0, h, .22, 4, .24, CD, z=.16, mode="sub"),
          grp("frame_o", [bx("o", -W2, W2, 0, H, .14, .20, CL_, .02), bx("i", -W2+.035, W2-.035, .035, H-.035, 0, 1, CL_, mode="sub")]),
          grp("frame_i", [bx("o", -.50, .50, .10, 1.52, .12, .19, CL_, .02), bx("i", -.465, .465, .135, 1.485, 0, 1, CL_, mode="sub")]),
          grp("arch_rim", [cusped("o", a+.055, y0, h+.078, .22, 4, .10, CL_, z=.165), cusped("i", a, y0, h, .1, 4, .4, CL_, z=.165, mode="sub")]),
          bx("sill", -.44, .44, .17, .23, .05, .23, CL_, .1)]
    # border: flowers and leaf beads all round
    def motif(n, x, y, rot):
        return grp(n, [rosette("r", 0, 0, 0, .036, CL_, C), *[ball(f"l{s}", [s*.062, s*.008, -.004], [.05, .026, .022], CL_, rotate=[0, 0, 30*s]) for s in (1, -1)]], at=R([x, y, .163]), rotate=[0, 0, rot])
    sh += [grp("top_row", [motif("m", 0, 0, 0)], at=[0, 1.553, 0], repeat=lin(6, 1, 1, .17, 0, 0)), grp("low_row", [motif("m", 0, 0, 0)], at=[0, .067, 0], repeat=lin(6, 1, 1, .17, 0, 0)),
           grp("sides", [grp("col", [motif("m", 0, 0, 90)], at=[.55, .81, 0], repeat=lin(1, 9, 1, 0, .17, 0))], mirror="x")]
    # spandrel scrolls, mirrored
    sp = []
    for i, (x, y, r, a0, hand) in enumerate(((.36, 1.36, .085, 180, 1), (.20, 1.435, .042, 0, -1), (.425, 1.215, .042, 90, 1))):
        sp.append(spl(f"sc{i}", [(px, py, .139, .013) for px, py in spiral(x, y, r, a0, hand, 1.4, .016)], CL_))
        sp.append(ball(f"sd{i}", [x, y, .142], [.04, .04, .03], CL_))
    sp += [spl("st0", [(.09, 1.46, .139, .012), (.14, 1.40, .139, .012), (.24, 1.40, .139, .012), (.29, 1.35, .139, .012)], CL_), spl("st1", [(.45, 1.32, .139, .012), (.44, 1.26, .139, .012), (.445, 1.14, .139, .012), (.43, 1.05, .139, .012)], CL_),
           spl("st2", [(.20, 1.475, .139, .012), (.30, 1.465, .139, .012), (.40, 1.46, .139, .012), (.45, 1.42, .139, .012)], CL_)]
    sh.append(grp("spandrels", [grp("s", sp, mirror="x")]))
    about = ("Mass: a sandstone slab 1.2 x 1.62 x .2 m, back flat on z 0. Cut: a sunk field and a deep cusped niche with a sill. Added: two moulded frames, a border of flowers and leaves, a raised rim round the arch and scroll carving in the spandrels.")
    return about, tags("niche", ["wall niche", "cusped niche", "alcove", "lamp niche", "arched recess"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "temple", "home"]), [L("Stone", sh, .75)]

@design("interior/shrine_wall")
def shrine_wall():
    C, CL_, CD = "#d5c3a4", "#e8dabf", "#8f7a5e"
    zm = .24
    sh = [bud("drop", 0, .07, .09, CL_, z=zm), turned("neck", [(0, .06), (.07, .061), (.10, .10), (0, .101)], C),
          bx("corb1", -.17, .17, .09, .15, .02, .36, C, .1), bx("corb2", -.25, .25, .14, .20, 0, .44, CL_, .1), bx("corb3", -.31, .31, .19, .25, 0, .50, C, .05),
          bx("base", -.36, .36, .25, .31, 0, .54, CL_, .05),
          bx("cell", -.26, .26, .30, .84, 0, .42, C), cusped("niche", .17, .62, .17, .31, 3, .44, CD, z=.42, mode="sub"),
          grp("rim", [cusped("o", .205, .62, .215, .31, 3, .04, CL_, z=.42), cusped("i", .17, .62, .17, .25, 3, .3, CL_, z=.42, mode="sub")])]
    sh.append(grp("teeth", [box("t", [0, .20, .50], [.045, .045, .03], C, rotate=[0, 0, 45])], repeat=lin(8, 1, 1, .075, 0, 0)))
    sh += [grp("cols", [post_col("c", .285, .31, .82, .455, .03, C, CL_)], mirror="x"),
           bx("lintel", -.34, .34, .81, .87, 0, .50, CL_, .05),
           turned("x", [(0, .3), (.01, .31), (0, .32)], C),
           grp("eave", [S("polygon", "p", [0, 0, 0], [1.04, .07, .76], CL_, points=4, rotate=[0, 45, 0])], at=[0, -9, 0]),
           bx("eave_slab", -.43, .43, .87, .91, 0, .60, CL_, .05), bx("eave_top", -.38, .38, .905, .945, 0, .55, C, .1),
           bx("frieze", -.31, .31, .94, 1.04, 0, .48, C), bx("frieze_cap", -.33, .33, 1.035, 1.07, 0, .50, CL_, .1)]
    sh = [q for q in sh if q["name"] not in ("x", "eave")]
    sh.append(grp("fr", [ball("f", [0, .99, .485], [.05, .06, .025], CL_)], repeat=lin(8, 1, 1, .076, 0, 0)))
    sh += [turned("drum", [(0, 1.06), (.21, 1.061), (.21, 1.095), (.19, 1.11), (0, 1.111)], C, ),
           dome("dome", 1.10, .31, .255, 18, CL_, C, mid=.36),
           lotus_cap("cap", 1.385, .11, .045, 12, C, CL_), bud("finial", 1.42, .045, .15, CL_)]
    for q in sh:
        if q["name"] in ("drum", "dome", "cap", "finial"): q["at"] = [q["at"][0], q["at"][1], zm]
    sh += [bx("backplate", -.20, .20, .15, 1.05, 0, .06, C)]
    about = ("Mass: a small stone shrine .86 wide and 1.55 high, back flat on z 0. A stepped corbel with a drop, a cell with a cusped niche between two small columns, a deep eave slab, a carved frieze and a ribbed dome with a lotus cap and bud. The niche is empty.")
    return about, tags("shrine", ["wall shrine", "domed niche", "temple niche", "little shrine", "altar niche"], "wall", {"Stone": CARVED("sandstone")}, setting=["temple", "home", "village"]), [L("Stone", [grp("shrine", sh, size=.83)], .75)]

@design("windows/awning_wood_indian")
def awning_wood_indian():
    W, WL, WD = TEAK, TEAK_L, TEAK_D
    ang = 24; zf = .92; yb = 1.62; yf = yb-zf*math.tan(math.radians(ang)); ln = zf/cos(ang)
    roof = grp("roof", [bx("slab", -1.18, 1.18, -.03, .03, 0, ln, WL), grp("joints", [bx("j", -.008, .008, .012, .06, -.1, ln+.1, WD)], mode="sub", repeat=lin(7, 1, 1, .295, 0, 0)),
                        bx("course", -1.2, 1.2, .012, .06, ln*.52, ln*.52+.02, WD, mode="sub"),
                        bx("barge", 1.15, 1.21, -.055, .05, 0, ln, WL, .1, mirror="x"), bx("edge", -1.21, 1.21, -.06, .035, ln-.04, ln+.035, WL, .15)],
               at=R([0, yb, 0]), rotate=[ang, 0, 0])
    sh = [roof, bx("head", -1.22, 1.22, yb-.03, yb+.085, 0, .075, WL, .1), bx("wallbeam", -1.1, 1.1, yf-.02, yf+.08, 0, .09, W, .05)]
    for i in range(13):
        x = -1.02+.17*i
        sh.append(bx(f"slat{i}", x-.035, x+.035, yf, yb-.02, 0, .045, WD if i % 2 else W))
    ye = yf-.06
    sh.append(bx("val_top", -1.19, 1.19, ye-.04, ye+.035, zf-.035, zf+.015, W, .1))
    sh.append(grp("teeth", [bx("t", -.048, .048, ye-.12, ye-.03, zf-.028, zf+.008, WL), box("p", [0, r4(ye-.12), r4(zf-.01)], [.068, .068, .036], WL, rotate=[0, 0, 45])], repeat=lin(17, 1, 1, .14, 0, 0)))
    # side cheeks: a rail and two struts
    post = [bx("post", -.065, .065, 0, yb-.02, 0, .11, W, .05), bx("post_face", -.035, .035, .10, yf-.1, .09, .135, WL, .2),
            bx("foot", -.085, .085, .05, .13, 0, .14, WL, .2), bx("arm", -.055, .055, yf-.09, yf+.01, 0, zf-.02, WL, .1), bx("arm_end", -.07, .07, yf-.11, yf+.015, zf-.10, zf-.01, W, .2)]
    # curved brace: an arc from the post to the arm, with two cusps
    zc, yc, r = .72, .22, .62
    def d(n, z, y, rr, t, c, **k): return cyl(n, R([0, y, z]), r4(rr), r4(2*t), c, axis="x", **k)
    zz, yy = .70, yf-.08
    pz, py = .08, .28
    brace = [spl("brace", [(0, py, .08, .065), (0, py+.10, .22, .07), (0, py+.30, .27, .068), (0, py+.45, .38, .072), (0, yy-.15, .58, .068), (0, yy-.02, .76, .058)], W),
             spl("brace_in", [(0, py, .08, .03), (0, py+.02, .17, .03), (0, py+.12, .215, .025)], WL), spl("curl", [(0, py+.33, .25, .035), (0, py+.26, .34, .03), (0, py+.33, .39, .025), (0, py+.39, .34, .02)], WL),
             spl("curl2", [(0, yy-.13, .56, .033), (0, yy-.20, .63, .028), (0, yy-.13, .69, .022), (0, yy-.08, .65, .018)], WL)]
    sh.append(grp("frames", [grp("f", post+[grp("flat", brace+[bx("s", -.065, .065, 0, 2, 0, 1, W, mode="intersect")])], at=[.92, 0, 0])], mirror="x"))
    about = ("Mass: a sloping teak plank roof 2.4 m wide on a wall beam, back flat on z 0. A wall panel of slats, a toothed valance along the front, and two wall posts each carrying an arm and a curved carved brace with curls.")
    return about, tags("awning", ["wooden eave", "window canopy", "porch roof", "shade roof", "door canopy"], "wall", {"Wood": M("teak")}, setting=["home", "town", "village"]), [L("Wood", sh, .65)]

@design("stairs/railing_curved_red")
def railing_curved_red():
    half, bulge = .92, .34
    Rr = (half*half+bulge*bulge)/(2*bulge); zc = bulge-Rr; A = math.degrees(math.asin(half/Rr))
    def band(n, y0, y1, w, c, rd=0):
        return grp(n, [cyl("o", R([0, (y0+y1)/2, zc]), r4(Rr+w), r4(y1-y0), c, round=rd), cyl("i", R([0, (y0+y1)/2, zc]), r4(Rr-w), 1, c, mode="sub"),
                       bx("clip", -half, half, y0-.1, y1+.1, -.3, 1, c, mode="intersect")])
    sh = [band("base0", 0, .09, .15, RED_D, .1), band("base1", .085, .15, .115, RED_L, .3), band("base2", .145, .20, .085, RED),
          band("rail_low", .90, .95, .058, RED_L, .2), band("rail", .945, 1.03, .09, RED, .3)]
    n = 11; pos = lambda t: (Rr*sin(t), zc+Rr*cos(t))
    step = 2*(A-4.2)/n
    for i in range(n+1):
        t = -(A-4.2)+step*i; x, z = pos(t)
        if 0 < i < n:
            sh.append(turned(f"bal{i}", [(0, .19), (.046, .192), (.046, .22), (.022, .235), (.043, .31), (.046, .35), (.02, .50), (.018, .54), (.036, .56), (.036, .58), (.019, .595), (.019, .66), (.04, .69), (.04, .71), (0, .711)], RED_L))
            sh[-1]["at"] = R([x, sh[-1]["at"][1], z])
    for i in range(n-1):
        t = -(A-4.2)+step*(i+1); x, z = pos(t); ww = Rr*math.radians(step)
        arc = grp("a", [ringz("r", 0, .70, ww+.016, ww-.016, -.025, .025, RED if i % 2 else RED_L), bx("up", -.3, .3, .69, .93, -.1, .1, RED, mode="intersect")])
        sh.append(grp(f"arch{i}", [arc], at=R([x, 0, z]), rotate=[0, r4(t), 0]))
    for s in (1, -1):
        x, z = pos(s*A*.985)
        post = [bx("shaft", -.075, .075, .14, 1.09, -.075, .075, RED, .03), bx("base", -.10, .10, .09, .24, -.10, .10, RED_D, .1), bx("panel", -.045, .045, .30, .84, .05, .088, RED_L, .1),
                bx("cap", -.095, .095, 1.07, 1.12, -.095, .095, RED_L, .1), turned("ball", [(0, 1.11), (.055, 1.111), (.042, 1.14), (.08, 1.175), (.09, 1.21), (.072, 1.255), (.03, 1.285), (.012, 1.31), (0, 1.325)], RED_L)]
        sh.append(grp(f"post{'r' if s > 0 else 'l'}", post, at=R([x, 0, z]), rotate=[0, r4(s*A*.985), 0]))
    about = ("Mass: a red sandstone balustrade 2 m wide bowed .34 m forward. Curved moulded base and rail, ten turned balusters under interlaced arches, and an end post with a ball finial at each side. Posts and back ends sit flat against a balcony front.")
    return about, tags("railing", ["balustrade", "curved railing", "balcony railing", "stone railing", "bowed parapet"], "ground", {"Stone": CARVED("sandstone")}, setting=["palace", "temple", "town"]), [L("Stone", sh, .75)]

@design("roofs/finial_kalash")
def finial_kalash():
    def bulb(yc, rm, ry, n=9): return [(rm*cos(a), yc+ry*sin(a)) for a in [-68+136*i/(n-1) for i in range(n)]]
    prof = [(0, 0), (.30, .001), (.31, .02), (.31, .05), (.285, .065), (.27, .085), (.265, .13), (.24, .18), (.19, .22), (.12, .245), (.085, .27), (.08, .29), (.13, .305), (.13, .325), (.07, .34), (.065, .37)]
    prof += bulb(.49, .19, .12, 11)
    prof += [(.07, .62), (.062, .645), (.115, .66), (.115, .682), (.055, .70)]
    prof += bulb(.79, .13, .095, 9)
    prof += [(.048, .895), (.085, .91), (.085, .93), (.04, .945), (.038, .965)]
    prof += [(.062, .985), (.078, 1.02), (.074, 1.055), (.058, 1.10), (.038, 1.16), (.02, 1.23), (.006, 1.30), (0, 1.315)]
    prof = [(r, y*.97) for r, y in prof]
    sh = [turned(f"kalash{i}", [(0, prof[j][1]-.004)]+prof[j:j+19]+[(0, prof[min(j+18, len(prof)-1)][1]+.004)], BRASS) for i, j in enumerate(range(0, len(prof)-1, 18))]
    about = ("Mass: one turned brass piece 1.3 m high: a bell shaped foot with mouldings, three globes of falling size parted by ringed necks, and a pointed bud spike.")
    return about, tags("finial", ["kalash", "roof finial", "brass pinnacle", "spire top", "temple finial"], "roof", {"Brass": {"material": "brass", "hollow": True}}, setting=["temple", "palace"]), [L("Brass", sh, .25, 1)]

@design("buildings/chhatri_marble")
def chhatri_marble():
    k = math.cos(math.radians(22.5))
    def oc(n, y0, y1, ap, c, **kw): return octa(n, y0, y1, ap/k, c, **kw)
    sh = [oc("step0", 0, .22, 1.72, MAR_D), oc("die", .20, .52, 1.60, MAR), oc("lip", .50, .60, 1.68, MAR_L), oc("floor", .59, .64, 1.55, MAR)]
    ap_c = 1.40; rc = ap_c/k
    side = 2*rc*math.sin(math.radians(22.5))
    for i in range(8):
        a = 45*i
        sh.append(grp(f"pan{i}", [bx("sink", -.44, .44, .27, .46, 1.56, 1.7, MAR_D, .02, mode="sub")], rotate=[0, a, 0], mode="sub"))
    for i, a in enumerate((22.5, 67.5)):
        x, _, z = polar(rc, a, 0)
        sh.append(grp(f"col{i}", [grp("t", [post_col("c", 0, .63, 2.62, 0, .10, MAR, MAR_L)], at=R([x, 0, z]), rotate=[0, a, 0])], mirror="xz"))
    a = side/2-.10
    face = [bx("slab", -side/2, side/2, 2.24, 2.90, -.07, .07, MAR), cusped("cut", a, 2.20, .50, 2.0, 3, .5, MAR_D, mode="sub"),
            grp("rim", [cusped("o", a+.045, 2.20, .565, 2.0, 3, .18, MAR_L), cusped("i", a, 2.20, .50, 1.9, 3, .5, MAR_L, mode="sub"), bx("cl", -side/2, side/2, 2.24, 2.9, -.2, .2, MAR_L, mode="intersect")]),
            disc("rl", -side*.32, 2.72, .08, .03, .12, MAR_L, round=.4), disc("rr", side*.32, 2.72, .08, .03, .12, MAR_L, round=.4)]
    dp = [pointed("p", .075, 3.40, .11, 3.30, .10, MAR_D, x=-.36+.24*j, z=1.30) for j in range(4)]
    mer = [pointed("p", .055, 3.71, .09, 3.66, .07, MAR_L, x=-.40+.20*j, z=1.33) for j in range(5)]
    eb = [bx("a", -.06, .06, 2.80, 3.02, 1.42, 1.66, MAR, .2), bx("b", -.05, .05, 2.92, 3.04, 1.42, 1.86, MAR_L, .3)]
    for i, (an, m) in enumerate(((0, "z"), (90, "x"), (45, "xz"))):
        sh.append(grp(f"arch{i}", [grp("t", face, at=R(polar(ap_c, an, 0)), rotate=[0, an, 0])], mirror=m))
    sh.insert(len(sh), grp("merlons", [grp(f"m{i}", [grp("t", mer, rotate=[0, an, 0])], mirror=m) for i, (an, m) in enumerate(((0, "z"), (90, "x"), (45, "xz")))]))
    merl = sh.pop()
    sh += [oc("beam", 2.88, 3.02, 1.52, MAR_L),
           turned("eave_round", [(0, 2.99), (.01, 3.0), (0, 3.01)], MAR),
           oc("eave_lip", 3.01, 3.09, 2.02, MAR_L), oc("eave1", 3.08, 3.14, 1.84, MAR), oc("eave2", 3.13, 3.19, 1.64, MAR),
           oc("drum", 3.18, 3.60, 1.30, MAR), oc("drum_base", 3.18, 3.26, 1.37, MAR_L), oc("drum_cap", 3.58, 3.68, 1.39, MAR_L)]
    sh = [q for q in sh if q["name"] != "eave_round"]
    for i, (an, m) in enumerate(((0, "z"), (90, "x"), (45, "xz"))):
        sh.append(grp(f"dp{i}", [grp("t", dp, rotate=[0, an, 0])], mirror=m, mode="sub"))
    for i, a_ in enumerate((22.5, 67.5)):
        sh.append(grp(f"eb{i}", [grp("t", eb, rotate=[0, a_, 0])], mirror="xz"))
    sh.append(merl)
    sh += [turned("neck", [(0, 3.66), (1.16, 3.661), (1.16, 3.74), (1.08, 3.80), (0, 3.801)], MAR_D),
           dome("dome", 3.78, 1.42, 1.24, 24, MAR, MAR_L, mid=.34),
           lotus_cap("cap", 5.10, .46, .17, 16, MAR, MAR_L),
           turned("kalash", [(0, 5.24), (.07, 5.26), (.05, 5.30), (.14, 5.36), (.14, 5.40), (.05, 5.45), (.045, 5.47), (.09, 5.52), (.09, 5.54), (.035, 5.58), (.06, 5.62), (.045, 5.68), (.018, 5.76), (0, 5.84)], BRASS)]
    brass = [sh.pop()]
    about = ("Mass: an eight sided marble kiosk 4 m across and 5.8 m high: a moulded plinth, eight columns, eight cusped arches with rosettes, a deep eave on brackets, a panelled drum, a ribbed bulbous dome on a lotus cap and a brass finial. Open inside.")
    return about, tags("chhatri", ["kiosk", "pavilion", "domed pavilion", "cenotaph", "marble gazebo"], "ground", {"Marble": CARVED("marble"), "Brass": {"material": "brass"}}, setting=["palace", "temple"]), [L("Marble", sh, .4), L("Brass", brass, .25, 1)]

@design("roofs/dome_ribbed")
def dome_ribbed():
    C, CL_, CD = "#cdb292", "#dcc5a6", "#b0936f"
    sh = [turned("drum", [(0, 0), (.90, .001), (.93, .03), (.93, .13), (.89, .16), (.84, .18), (.84, .28), (.88, .31), (.88, .35), (.80, .38), (0, .381)], C),
          dome("dome", .36, 1.38, 1.20, 24, CL_, C, mid=.46),
          turned("waist", [(0, 1.62), (.36, 1.625), (.27, 1.72), (.26, 1.80), (0, 1.81)], C),
          lotus_cap("cap", 1.79, .62, .17, 12, C, CL_),
          turned("neck", [(0, 1.93), (.17, 1.94), (.15, 2.02), (.23, 2.06), (.23, 2.10), (.13, 2.14), (0, 2.141)], C),
          bud("finial", 2.13, .22, .50, CL_)]
    about = ("Mass: a pumpkin dome 2.4 m across on a moulded drum. Twenty four round lobes with a thin bead in each furrow, a cap of sixteen lotus petals, a ringed neck and a pointed bud.")
    return about, tags("dome", ["pumpkin dome", "ribbed dome", "onion dome", "temple dome", "lotus dome"], "roof", {"Stone": {"material": "sandstone", "finish": ["carved"], "hollow": True}}, setting=["palace", "temple"]), [L("Stone", sh, .7)]

# ================================================================ PART 2
CREAM, CREAM_L, CREAM_D = "#cdb592", "#e0cbaa", "#9c8362"
def leafpetal(n, tab, y0, y1, half, c, rim, a, lift=0.0, rib=True, mirror="xz"):
    """A broad curved petal: a slab of the turned profile cut to a pointed oval, with a rim and a midrib."""
    ym = (y0+y1)/2; b = (y1-y0)/2
    ys = [y0+(y1-y0)*i/8 for i in range(9)]
    def shell(m, l, col): return turned(m, [(0, y0)]+[(interp(tab, y)+lift+l, y+(.001 if y == y0 else 0)) for y in ys]+[(0, y1+.002)], col)
    def window(col): return almond("w", [0, r4(ym), .5], half, b, 1.0, col, mode="intersect")
    k = [grp("face", [shell("s", 0, c), window(c)]), grp("edge", [shell("s", .016, rim), window(rim), almond("in", [0, r4(ym), .5], half-.028, b-.045, 1.2, rim, mode="sub")])]
    if rib: k.append(spl("rib", [(0, y, interp(tab, y)+lift+.008, r_) for y, r_ in zip(ys[1:-1], (.012, .015, .017, .017, .015, .012, .011))], rim))
    return grp(n, [grp("t", k, rotate=[0, a, 0])], **({"mirror": mirror} if mirror else {}))

@design("roofs/roof_bangla")
def roof_bangla():
    C, CL_, CD = CREAM, CREAM_L, CREAM_D
    A, B, Cz, y0 = 2.4, 1.8, 2.0, -.20
    Y = lambda x, z, l=0: y0+l+B*math.sqrt(max(0, 1-(x/A)**2-(z/Cz)**2))
    def ell(n, grow, lift, col, **k): return ball(n, [0, r4(y0+lift), 0], R([2*(A+grow), 2*(B+grow), 2*(Cz+grow)]), col, **k)
    def tier(n, hx, hz, lift, t, col, extra=()):
        return grp(n, [ell("o", 0, lift, col), ell("i", -t, lift, CD, mode="sub"), bx("clip", -hx, hx, 0, 3, -hz, hz, col, mode="intersect"), *extra])
    sh = [tier("low", 1.8, 1.3, 0, .13, C, [grp("joints", [box("j", [0, 1, 0], [.014, 2.4, 3], CD)], mode="seam", blend=.016, repeat=lin(9, 1, 1, .42, 0, 0))]),
          tier("mid", 1.38, 1.02, .11, .15, CL_), tier("cap", .80, .62, .24, .17, C)]
    def edge(n, hx, hz, lift, r, col):
        xs = [hx*(-1+i/5) for i in range(11)]; zs = [hz*(-1+i/4) for i in range(9)]
        return grp(n, [grp("f", [spl("e", [(x, Y(x, hz, lift), hz, r) for x in xs], col)], mirror="z"), grp("s", [spl("e", [(hx, Y(hx, z, lift), z, r) for z in zs], col)], mirror="x")])
    sh += [edge("lip_low", 1.79, 1.29, -.03, .045, CL_), edge("lip_mid", 1.37, 1.01, .11, .045, C), edge("band", 1.21, .85, .12, .025, CD)]
    beads = []
    for i in range(7):
        x = .09+.18*i
        beads.append(ball(f"b{i}", R([x, Y(x, .935, .11), .935]), .085, CL_))
    sh.append(grp("beads", beads, mirror="xz"))
    ribs = []
    for i in range(6):
        x = .065+.13*i
        ribs.append(spl(f"r{i}", [(x*(1+.04*(z > .4)), Y(x, z, .25), z, rr) for z, rr in ((0, .048), (.2, .056), (.4, .066), (.56, .05), (.64, .02))], CL_))
    sh.append(grp("ribs", ribs, mirror="xz"))
    sh.append(grp("walls", [bx("body", -1.30, 1.30, 0, 2, -.90, .90, C), ell("in", -.08, 0, C, mode="intersect"), grp("door", [bx("sink", -.9, .9, .08, .52, .86, 1.2, CD)], mode="sub", mirror="z")]))
    brass = []
    for x, k in ((0, 1.0), (.55, .8), (-.55, .8)):
        yb = Y(x, 0, .27)
        brass.append(turned("f", [(0, yb-.04), (.09*k, yb-.02), (.09*k, yb+.04*k), (.03*k, yb+.07*k), (.085*k, yb+.14*k), (.03*k, yb+.21*k), (.055*k, yb+.27*k), (.025*k, yb+.31*k), (.04*k, yb+.36*k), (.012, yb+.50*k), (0, yb+.52*k)], BRASS))
        brass[-1] = grp(f"fin{len(brass)}", [brass[-1]], at=[x, 0, 0])
    about = ("Mass: a Bengal roof 3.6 x 2.6 m: three curved shells one on another, the ridge bowed and the eaves sweeping down to pointed corners. Rolled lips and a bead band on the edges, a ribbed ridge cap, three brass finials, a plain wall block inside.")
    return about, tags("roof", ["bengal roof", "curved roof", "bangla roof", "temple roof", "pavilion roof"], "roof", {"Stone": {"material": "sandstone", "finish": ["carved"], "hollow": True}, "Brass": {"material": "brass"}}, setting=["temple", "palace"]), \
        [L("Stone", sh, .7), L("Brass", brass, .25, 1)]

@design("roofs/finial_lotus_stone")
def finial_lotus_stone():
    C, CL_, CD = MAR, MAR_L, MAR_D
    sh = [octa("plate", 0, .09, .37, C), turned("base", [(0, .085), (.34, .09), (.335, .13), (.29, .19), (.22, .25), (.17, .27), (0, .271)], C),
          turned("ring", [(0, .265), (.19, .266), (.23, .285), (.23, .315), (.19, .335), (0, .336)], CL_),
          turned("waist", [(0, .33), (.15, .331), (.15, .40), (.19, .43), (0, .431)], C)]
    for i in range(3):                      # hanging leaves of the base, a quarter mirrored
        a = 15+30*i
        sh.append(grp(f"dl{i}", [grp("t", [spl("l", [(*polar(r, a, y), w) for r, y, w in ((.18, .27, .022), (.23, .23, .045), (.29, .175, .052), (.33, .125, .03))], CL_)])], mirror="xz"))
    egg = [(.40, .17), (.50, .27), (.60, .315), (.72, .315), (.85, .28), (.98, .21), (1.10, .13), (1.20, .06), (1.30, .012)]
    sh.append(turned("core", [(0, .388), (.13, .39)]+[(r-.02, y) for y, r in egg[:-1]]+[(0, 1.26)], CD))
    for i, a in enumerate((22.5, 67.5)): sh.append(leafpetal(f"a{i}", egg, .41, .84, .135, C, CL_, a, .035))
    sh += [leafpetal("b0", egg, .50, 1.02, .14, C, CL_, 0, .012, mirror="z"), leafpetal("b1", egg, .50, 1.02, .14, C, CL_, 90, .012, mirror="x"), leafpetal("b2", egg, .50, 1.02, .14, C, CL_, 45, .012)]
    for i, a in enumerate((22.5, 67.5)): sh.append(leafpetal(f"c{i}", egg, .70, 1.18, .11, C, CL_, a, .004, rib=False))
    sh += [leafpetal("d0", egg, .90, 1.31, .08, CL_, C, 0, .004, rib=False, mirror="z"), leafpetal("d1", egg, .90, 1.31, .08, CL_, C, 90, .004, rib=False, mirror="x")]
    about = ("Mass: a stone lotus bud 1.3 m high on a turned base: an eight sided plate, a skirt of down turned leaves, a ring, then four rows of broad pointed petals closed over an egg shaped core.")
    return about, tags("finial", ["lotus finial", "lotus bud", "stone finial", "roof ornament", "temple finial"], "roof", {"Stone": {"material": "marble", "finish": ["carved"]}}, setting=["temple", "palace"]), [L("Stone", [grp("finial", sh, size=.95)], .5)]

@design("roofs/eave_chajja")
def eave_chajja():
    C, CL_, CD = CREAM, CREAM_L, CREAM_D
    W = 1.5; ang = 22
    slab = grp("eave", [bx("s", -W, W, -.04, .04, 0, 1.02, CL_), grp("j", [bx("g", -.008, .008, .018, .09, -.1, 1.2, CD)], mode="sub", repeat=lin(6, 1, 1, .5, 0, 0)),
                        bx("lip", -W, W, -.075, .035, .97, 1.04, C, .15)], at=[0, .90, .08], rotate=[ang, 0, 0])
    sh = [bx("back", -W, W, 0, 1.36, 0, .14, C), slab, bx("sill", -W, W, 0, .07, 0, .20, CD), bx("sill_top", -W, W, .065, .12, 0, .17, CL_, .2),
          bx("neck", -W, W, .62, .70, 0, .24, CL_), bx("seat", -W, W, .88, 1.00, 0, .22, C),
          bx("par_low", -W, W, .97, 1.03, 0, .25, CL_, .2), bx("par", -W, W, 1.02, 1.32, 0, .19, C), bx("cap", -W, W, 1.31, 1.37, 0, .24, CL_), bx("cap_top", -W, W, 1.365, 1.41, 0, .21, C)]
    sh.append(grp("arches", [pointed("a", .08, 1.17, .11, 1.07, .08, CD, z=.19)], mode="sub", repeat=lin(12, 1, 1, .25, 0, 0)))
    br = [bx("leg", -.055, .055, .10, .66, .10, .20, C, .1), bx("s1", -.065, .065, .46, .58, .10, .36, CL_, .1), bx("s2", -.065, .065, .56, .70, .10, .70, C, .05),
          cyl("c1", [0, .46, .25], .085, .11, C, axis="x"), cyl("c2", [0, .575, .54], .10, .11, CL_, axis="x"), bx("tip", -.05, .05, .50, .64, .66, .78, C, .15),
          bud("drop", .03, .05, .10, CL_, z=.15)]
    sh.append(grp("brackets", br, repeat=lin(6, 1, 1, .5, 0, 0)))
    about = ("Mass: a length of stone eave 3 m long: a wall band, a deep sloping slab with a thick lip and joints at .5 m, six stepped brackets at .5 m pitch under it and a parapet band with twelve sunk pointed arches. Back flat on z 0. Ends flat at x +-1.5: repeats at 3 m.")
    return about, tags("eave", ["chajja", "stone eave", "sunshade", "overhang", "cornice roof"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "temple", "town"]), [L("Stone", sh, .75)]

@design("entablature/cornice_brackets")
def cornice_brackets():
    W = 1.5
    sh = [bx("back", -W, W, 0, .98, 0, .12, RED_D), bx("m0", -W, W, .73, .78, 0, .64, RED_D), bx("m1", -W, W, .775, .85, 0, .70, RED_L, .2), bx("corona", -W, W, .845, .95, 0, .78, RED),
          bx("top", -W, W, .945, 1.0, 0, .82, RED_L), bx("rail", -W, W, .20, .27, 0, .19, RED_L, .2), bx("rail2", -W, W, .265, .31, 0, .16, RED_D),
          bx("fr_top", -W, W, .11, .205, 0, .16, RED)]
    br = [bx("leg", -.075, .075, .24, .74, .10, .22, RED_L, .05), bx("s1", -.085, .085, .45, .60, .10, .42, RED, .1), bx("s2", -.085, .085, .58, .74, .10, .62, RED_L, .05),
          cyl("c1", [0, .45, .29], .13, .14, RED_L, axis="x"), cyl("c2", [0, .59, .49], .14, .14, RED, axis="x"), bx("head", -.10, .10, .69, .74, .10, .66, RED_D),
          grp("eyes", [cyl("a", [.07, .45, .29], .055, .04, RED_D, axis="x"), cyl("b", [.07, .59, .49], .06, .04, RED_D, axis="x")], mirror="x", mode="sub")]
    sh.append(grp("brackets", br, repeat=lin(6, 1, 1, .5, 0, 0)))
    sh.append(grp("fringe", [bx("h", -.085, .085, .06, .13, .08, .15, RED_L), box("p", [0, .062, .115], [.085, .085, .07], RED_L, rotate=[0, 0, 45])], repeat=lin(12, 1, 1, .25, 0, 0)))
    sh.append(grp("dentils", [bx("d", -.032, .032, .775, .85, .68, .74, RED_L)], repeat=lin(24, 1, 1, .125, 0, 0)))
    sh.append(grp("sunk", [bx("p", -.10, .10, .38, .68, .10, .2, RED_D, .1)], mode="sub", repeat=lin(5, 1, 1, .5, 0, 0)))
    sh.append(grp("flowers", [rosette("f", 0, .53, .11, .06, RED_L, RED_D)], repeat=lin(5, 1, 1, .5, 0, 0)))
    about = ("Mass: a red sandstone cornice 3 m long, 1 m high, .68 deep, back flat on z 0. Stepped corona with dentils, six double scroll brackets at .5 m pitch with flowers between them, a moulded rail and a pointed hanging fringe. Ends flat at x +-1.5: repeats at 3 m.")
    return about, tags("cornice", ["bracketed cornice", "stone cornice", "moulding", "entablature", "corbel table"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .75)]

@design("entablature/frieze_flowers")
def frieze_flowers():
    W, H = .75, .60
    Z = .075
    def vine(n, pts, r=.019): return spl(n, [(x, y, Z, r) for x, y in pts], RED_L)
    def sp(n, x, y, r, a0, hand): return spl(n, [(px, py, Z, .016) for px, py in spiral(x, y, r, a0, hand, 1.3, .018)], RED_L)
    def flower(x):
        return grp("fl", [*[grp(f"p{k}", [ball("o", [0, .078, 0], [.072, .11, .06], RED_L), ball("in", [0, .08, .03], [.026, .065, .03], RED_D, mode="sub")], rotate=[0, 0, 60*k]) for k in range(6)],
                          ball("boss", [0, 0, .01], [.085, .085, .07], RED), ball("eye", [0, 0, .045], .032, RED_L)], at=[x, .30, .078])
    # one unit of .75: a flower in the middle, scrolls towards the ends; units meet at x 0
    q = [vine("v0", ((-.375, .15), (-.27, .165), (-.20, .25), (-.15, .36), (-.08, .44), (0, .455))),
         vine("v1", ((-.375, .45), (-.27, .435), (-.20, .35), (-.15, .24), (-.08, .16), (0, .145))),
         sp("s0", -.085, .345, .062, 90, 1), sp("s1", -.085, .255, .062, -90, -1), sp("s2", -.30, .385, .05, 90, -1), sp("s3", -.30, .215, .05, -90, 1),
         ball("lf", [-.035, .30, Z], [.085, .05, .045], RED_L)]
    sh = [bx("slab", -W, W, 0, H, 0, .085, RED_D), bx("bot", -W, W, 0, .07, 0, .13, RED), bx("bot_l", -W, W, .065, .10, 0, .115, RED_L, .2),
          bx("top_l", -W, W, .50, .535, 0, .115, RED_L, .2), bx("top", -W, W, .53, H, 0, .13, RED)]
    unit = grp("half", q, mirror="x")
    carved = [grp("u", [unit, flower(0)], at=[0, 0, 0])]
    # units centred on x -.375 and .375
    half_l = [grp("m", q)]
    orn = []
    for i, cx_ in enumerate((-.375, .375)):
        orn.append(flower(cx_))
        orn[-1]["name"] = f"fl{i}"
    knot = [vine("k0", ((0, .30), (.06, .375), (.13, .455), (.21, .44))), vine("k1", ((0, .30), (.06, .225), (.13, .145), (.21, .16))),
            sp("s0", .085, .375, .06, 90, -1), sp("s1", .085, .225, .06, -90, 1), vine("v0", ((.21, .44), (.29, .455), (.36, .47))), vine("v1", ((.21, .16), (.29, .145), (.36, .13))),
            sp("s2", .185, .345, .052, 90, 1), sp("s3", .185, .255, .052, -90, -1), ball("lf", [.215, .30, Z], [.09, .045, .045], RED_L), ball("lf2", [.0, .435, Z], [.045, .085, .045], RED_L), ball("lf3", [0, .165, Z], [.045, .085, .045], RED_L),
            ball("tie", [0, .30, Z], [.065, .085, .05], RED)]
    orn.append(grp("mid", [grp("h", knot, mirror="x")]))
    orn.append(grp("ends", [grp("h", knot, mirror="x")], at=[-W, 0, 0]))
    orn.append(grp("ends2", [grp("h", knot, mirror="x")], at=[W, 0, 0]))
    sh.append(grp("carving", orn+[bx("clip", -W, W, .09, .51, -1, 1, RED_L, mode="intersect")]))
    about = ("Mass: a red sandstone frieze 1.5 m long, .6 high, back flat on z 0, between two mouldings. Carved in deep relief: a running scroll vine with two six petal flowers (.75 m apart) and curled knots between, half knots at both ends. Ends flat: repeats at 1.5 m.")
    return about, tags("frieze", ["flower frieze", "scroll frieze", "carved band", "floral border", "stone frieze"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .75)]

@design("reliefs/medallion_lotus")
def medallion_lotus():
    C, CL_, CD = CREAM, "#e8d6b6", "#8a7050"
    def ringf(n, ro, ri, z0, z1, c): return grp(n, [disc("o", 0, .5, ro, z0, z1, c), disc("i", 0, .5, ri, z0-.2, z1+.2, c, mode="sub")])
    def petal_(n, ang, r0, r1, half, z, c, cl):
        b = (r1-r0)/2; ym = (r0+r1)/2
        dome_ = grp("d", [almond("f", [0, r4(ym), z/2], half, b, z, c), ball("dm", [0, r4(ym), r4(z*.35)], R([half*2.1, b*2.3, z*1.5]), c, mode="intersect")])
        ring_ = grp("rim", [almond("o", [0, r4(ym), z*.36], half, b, z*.72, cl), almond("i", [0, r4(ym), z/2], half-.016, b-.026, z+.2, cl, mode="sub")])
        return grp(n, [grp("p", [dome_, ring_, spl("rib", [(0, r0+b*.5, z-.008, .010), (0, ym+b*.2, z-.002, .011), (0, r1-b*.55, z-.016, .009)], cl)], rotate=[0, 0, ang])], at=[0, .5, 0])
    sh = [bx("slab", -.50, .50, 0, 1.0, 0, .055, CD), grp("border", [bx("o", -.50, .50, 0, 1.0, 0, .11, C), bx("i", -.455, .455, .045, .955, -1, 1, C, mode="sub")]),
          ringf("ring_o", .452, .41, 0, .10, CL_), ringf("ring_i", .392, .372, 0, .08, C)]
    for i in range(8):
        sh.append(petal_(f"a{i}", 45*i+22.5, .12, .385, .10, .07, C, CL_))
    for i in range(8):
        sh.append(petal_(f"b{i}", 45*i, .09, .395, .118, .095, CL_, C))
    for i in range(12):
        sh.append(petal_(f"c{i}", 30*i, .05, .21, .052, .13, C, CL_))
    sh += [disc("heart", 0, .5, .085, 0, .15, C), ringf("heart_ring", .09, .065, 0, .17, CL_), ball("boss", [0, .5, .15], [.09, .09, .07], CL_)]
    corner = [spl(f"s{i}", [(px, py, .07, .015) for px, py in spiral(x, y, r, a0, h, 1.25, .016)], CL_) for i, (x, y, r, a0, h) in enumerate(((.345, .93, .042, 180, -1), (.43, .845, .042, 90, 1)))]
    corner += [spl("stem", [(.31, .91, .07, .014), (.38, .93, .07, .016), (.43, .93, .07, .016), (.43, .89, .07, .016), (.425, .82, .07, .013)], CL_),
               ball("leaf", [.395, .895, .06], [.11, .05, .05], CL_, rotate=[0, 0, 45]), ball("leaf2", [.355, .855, .06], [.07, .035, .04], CL_, rotate=[0, 0, 45])]
    sh.append(grp("corners", [grp("top", corner, mirror="x"), grp("low", [grp("flip", corner, rotate=[0, 0, 180])], at=[0, 1.0, 0], mirror="x")]))
    about = ("Mass: a square stone panel 1 m, back flat on z 0. A raised border and two rings, a lotus of three rows of pointed petals with rims and midribs round a beaded boss, scroll leaves in the four corners.")
    return about, tags("medallion", ["lotus medallion", "carved rosette", "lotus relief", "wall ornament", "flower panel"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .7)]

@design("reliefs/panel_inlay")
def panel_inlay():
    GR, RD, GD = "#4d7355", "#a9523c", "#c0943f"
    Z = .062
    def stem(n, pts, r=.015): return spl(n, [(x, y, Z, r) for x, y in pts], GR)
    def leaf(n, x, y, ang, ln=.11): return ball(n, [x, y, Z], [ln, ln*.30, .032], GR, rotate=[0, 0, ang])
    def flower(n, x, y, r, red, gold):
        red.append(grp(n, [ball(f"p{k}", [0, r4(r*.55), 0], [r*.52, r*1.0, .036], RD) if False else grp(f"p{k}", [ball("p", [0, r4(r*.55), 0], [r*.52, r*1.0, .036], RD)], rotate=[0, 0, 60*k]) for k in range(6)], at=[x, y, Z]))
        gold.append(disc(n+"g", x, y, r*.26, .05, .09, GD, round=.3))
    green, red, gold = [], [], []
    for n, pts in (("m", ((0, .14), (0, .45), (0, .70), (0, .86))), ("a", ((0, .17), (-.05, .40), (-.13, .58), (-.17, .73))), ("b", ((0, .17), (.05, .40), (.13, .58), (.17, .73))),
                   ("c", ((0, .16), (-.10, .33), (-.24, .47), (-.36, .57))), ("d", ((0, .16), (.10, .33), (.24, .47), (.36, .57))),
                   ("e", ((0, .15), (-.14, .27), (-.28, .34), (-.38, .39))), ("f", ((0, .15), (.14, .27), (.28, .34), (.38, .39)))):
        green.append(stem(n, pts))
    half = [leaf("l0", .11, .185, 15, .17), leaf("l1", .24, .22, -28, .13), leaf("l2", .075, .28, 55, .14), leaf("l3", .065, .47, 40), leaf("l4", .15, .46, -5), leaf("l5", .055, .66, 50, .09),
            leaf("l6", .25, .385, 80, .09), leaf("l7", .045, .14, -15, .11),
            stem("v", ((.50, .84), (.46, .93), (.40, .96), (.33, .99)), .012), stem("w", ((.48, .91), (.44, .87), (.43, .81)), .011), leaf("v0", .40, .91, 55, .09), leaf("v1", .47, .80, -70, .09), leaf("v2", .33, .945, 15, .08)]
    green.append(grp("leaves", half, mirror="x"))
    green.append(ball("root", [0, .14, Z], [.13, .07, .036], GR))
    flower("top", 0, .875, .085, red, gold)
    for s in (1, -1):
        flower(f"a{s}", s*.175, .755, .072, red, gold); flower(f"c{s}", s*.37, .59, .07, red, gold); flower(f"e{s}", s*.39, .40, .045, red, gold)
        flower(f"z{s}", s*.455, .945, .045, red, gold)
    def outline(n, a, y0, h, ybot, g, c, z0, z1):
        return grp(n, [cusped("o", a, y0, h, ybot, 3, z1-z0, c, z=(z0+z1)/2), cusped("i", a-g, y0, h-g*1.3, ybot-.1, 3, .4, c, z=.05, mode="sub")])
    gold.append(grp("arch", [outline("o", .52, .70, .39, .07, .028, GD, .04, .07), bx("clip", -.53, .53, .09, 1.1, 0, .1, GD, mode="intersect")]))
    red.append(grp("frame", [bx("o", -.55, .55, .05, 1.08, .04, .064, RD), bx("i", -.525, .525, .075, 1.055, -1, 1, RD, mode="sub")]))
    marble = [bx("slab", -.60, .60, 0, 1.13, 0, .055, MAR), grp("edge", [bx("o", -.60, .60, 0, 1.13, 0, .08, MAR_L, .05), bx("i", -.565, .565, .035, 1.095, -1, 1, MAR_L, mode="sub")])]
    about = ("Mass: a white marble panel 1.2 x 1.13 m, back flat on z 0, with a raised edge. Inlaid as raised stones in layers of their own: one flowering plant with green stems and leaves, red six petal flowers with gold hearts, a gold cusped arch line and a red frame line.")
    lay = {"Marble": M("marble"), "Stone_green": M("marble"), "Stone_red": M("marble"), "Stone_gold": M("marble")}
    return about, tags("panel", ["inlay panel", "flower inlay", "pietra dura", "marble panel", "mughal panel"], "wall", lay, setting=["palace", "temple"]), \
        [L("Marble", marble, .35), L("Stone_green", green, .3), L("Stone_red", red, .3), L("Stone_gold", gold, .3)]

def sqr(n, x, y, half, z0, z1, c, diag=False, **k):
    """Flat square on the floor (x, z plane); diag: turned 45 degrees."""
    return box(n, R([x, (z0+z1)/2, y]), R([2*half, z1-z0, 2*half]), c, **({"rotate": [0, 45, 0]} if diag else {}), **k)
def outline(n, x, y, half, w, c, diag=False, **k):
    return grp(n, [sqr("o", 0, 0, half+w, .06, .3, c, diag), sqr("i", 0, 0, half-w, 0, .4, c, diag, mode="sub")], at=[x, 0, y], **k)

@design("floors/floor_star_marble")
def floor_star_marble():
    J, TAN, W = "#8a7455", "#b89a74", MAR_L
    dia = [(0, .96), (.96, 0), (0, -.96), (-.96, 0)]
    def star(n, h, z0, z1, c, **k): return grp(n, [sqr("a", 0, 0, h, z0, z1, c), sqr("b", 0, 0, h, z0, z1, c, True)], **k)
    def holes(c): return [sqr(f"d{i}", x, y, .355, -.1, .5, c, True, mode="sub") for i, (x, y) in enumerate(dia)]+[star("centre", .34, -.1, .5, c, mode="sub")]
    tan = [grp("tan", [star("s", .68, 0, .105, TAN), *holes(TAN)])]
    white = [grp("field", [sqr("slab", 0, 0, 1.5, 0, .10, W), star("s", .68, .05, .5, J, mode="sub")]),
             grp("bed", [sqr("b", 0, 0, 1.0, 0, .06, J)]),
             grp("diamonds", [sqr(f"d{i}", x, y, .34, .03, .11, MAR, True) for i, (x, y) in enumerate(dia)]), star("centre", .325, .03, .11, W)]
    cuts = [box(f"gx{i}", [x, .1, 0], [.024, .05, 3.2], J, mode="sub") for i, x in enumerate((-.96, .96))]
    cuts += [box(f"gz{i}", [0, .1, z], [3.2, .05, .024], J, mode="sub") for i, z in enumerate((-.96, .96))]
    cuts += [box("ex", [1.5, .1, 0], [.024, .05, 3.2], J, mode="sub", mirror="x"), box("ez", [0, .1, 1.5], [3.2, .05, .024], J, mode="sub", mirror="z")]
    lines = [outline(f"o{i}", x, y, .355, .013, J, True) for i, (x, y) in enumerate(dia)]
    lines += [box("cross_z", [0, .1, 1.48], [.024, .05, .06], J, mirror="z"), box("cross_x", [1.48, .1, 0], [.06, .05, .024], J, mirror="x")]
    lines += [outline("corner", 1.23, 1.23, .27, .012, J, mirror="xz")]
    white.append(grp("joints", cuts+lines, mode="sub"))
    about = ("Mass: a square floor tile 3 x 3 m, .1 thick. White marble field with a central eight point star and four large diamonds, a buff stone eight point ring between them, a few mm proud, deep joints along the pattern. Edges flat: repeats at 3 m both ways.")
    return about, tags("floor", ["marble floor", "star floor", "tiled floor", "inlaid floor", "palace floor"], "ground", {"Marble": M("marble"), "Stone": M("sandstone")}, setting=["palace", "temple"]), [L("Marble", white, .35), L("Stone", tan, .5)]

@design("floors/floor_sandstone_red")
def floor_sandstone_red():
    J = RED_J
    sh = [sqr("slab", 0, 0, 1.5, 0, .10, RED),
          grp("tone_centre", [sqr("c", 0, 0, .36, .05, .108, "#9d5044")]),
          grp("tone_corner", [sqr("c", 1.5, 1.5, .70, .05, .1045, RED_L, True), sqr("clip", .75, .75, .75, 0, .2, RED_L, mode="intersect")], mirror="xz")]
    cuts = [outline("centre", 0, 0, .36, .016, J), outline("d1", 0, 0, 1.5/math.sqrt(2), .016, J, True), outline("d2", 1.5, 1.5, .70, .016, J, True, mirror="xz"),
            grp("diag", [box("l", [0, .1, 0], [.032, .08, 1.32], J)], at=[.66, 0, .66], rotate=[0, 45, 0], mirror="xz"),
            box("ex", [1.5, .1, 0], [.028, .08, 3.2], J, mirror="x"), box("ez", [0, .1, 1.5], [3.2, .08, .028], J, mirror="z")]
    sh.append(grp("joints", cuts, mode="sub"))
    about = ("Mass: a square floor tile 3 x 3 m, .1 thick, of red sandstone slabs: a small square in the middle, a large diamond to the edge middles, diagonals from the square and cut corners, all with deep joints. Edges flat: repeats at 3 m both ways.")
    return about, tags("floor", ["sandstone floor", "red floor", "paving", "stone tiles", "courtyard floor"], "ground", {"Stone": M("sandstone")}, setting=["palace", "temple", "town"]), [L("Stone", sh, .75)]

@design("temple/plinth_stepped_red")
def plinth_stepped_red():
    def lvl(n, y0, y1, a, c, rd=0.0):
        p = .05
        return grp(n, [bx("sq", -a, a, y0, y1, -a, a, c, rd), bx("px", -a-p, a+p, y0, y1, -a*.55, a*.55, c, rd), bx("pz", -a*.55, a*.55, y0, y1, -a-p, a+p, c, rd)])
    sh = [lvl("s0", 0, .12, .60, RED), lvl("s1", .115, .19, .545, RED_L), lvl("s2", .185, .25, .50, RED), lvl("s3", .245, .30, .455, RED_D), lvl("s4", .295, .34, .42, RED_L),
          lvl("die", .335, .52, .37, RED), lvl("n0", .515, .55, .40, RED_L), lvl("n1", .545, .575, .38, RED_D),
          lvl("roll", .57, .665, .47, RED_L, .06), lvl("top0", .66, .70, .43, RED), lvl("top1", .695, .76, .39, RED_L)]
    about = ("Mass: a square red sandstone pedestal 1.3 m wide and .76 high with a stepped projection in the middle of every side: a base block, four steps in, a plain die, two fillets, a rounded cornice and a top slab.")
    return about, tags("pedestal", ["plinth", "stepped pedestal", "statue base", "stone base", "altar base"], "ground", {"Stone": CARVED("sandstone")}, setting=["temple", "palace"]), [L("Stone", sh, .75)]

def main(args):
    nf = ROOT / "_scratch/sh32/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t]()
        d = TYPES[t]; cd = ROOT / d / "candidates"; cd.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (cd / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (cd / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{d}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
        nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
