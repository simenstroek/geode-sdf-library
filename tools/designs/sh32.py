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
    def petals(tag, tab, y0, y1, half, m, turn, c, rim, rib, roll, rimr, fat=(-.45, .45), edged=True):
        ym = (y0+y1)/2; b = (y1-y0)/2; Ra = (half*half+b*b)/(2*half)
        wid = lambda y: max(0, math.sqrt(max(0, Ra*Ra-(y-ym)**2))-(Ra-half))
        ys = [y0+(y1-y0)*t for t in (0, .12, .26, .42, .58, .72, .84, .93, 1)]
        wf = lambda y: half*min(1, (.45+.55*math.sin(math.pi/2*min(1, (y-y0)/(.55*(y1-y0))))))*(1 if y < y0+.66*(y1-y0) else math.sqrt(max(0, 1-((y-y0-.66*(y1-y0))/(.34*(y1-y0)))**2)))
        out = []
        for i in range(m):
            a = turn+360*i/m
            def P(y, x, lift):
                r = interp(tab, y)+lift
                return polar(r, a+math.degrees(x/r), y)
            # body of the petal: three fat meridians, flattened by their own overlap
            body = [spl(f"f{j}", [(*P(y, f*wf(y), -.028), max(.012, .034*min(1, wf(y)/half+.25))) for y in ys], c) for j, f in enumerate(fat)]
            edge = [spl(f"e{s}", [(*P(y, s*wf(y), .0), rimr) for y in ys[:-1]]+[(*P(y1, 0, .0), rimr)], rim) for s in ((1, -1) if edged else ())]
            mid = [spl("rib", [(*P(y, 0, .004), r_) for y, r_ in zip(ys[:-1], (.012, .015, .017, .018, .017, .015, .013, .011))], rib)]
            tip = []
            if roll:
                rt = interp(tab, y1)
                tip = [spl("roll", [(*polar(rt-.015, a, y1-.028), roll*1.0), (*polar(rt+.022, a, y1-.002), roll*1.05), (*polar(rt+.058, a, y1-.010), roll*.85),
                                    (*polar(rt+.066, a, y1-.040), roll*.6), (*polar(rt+.046, a, y1-.050), .011)], rim)]
            out.append(grp(f"{tag}{i}", body+edge+(mid if rib else [])+tip))
        return out
    bell = [(.25, .19), (.33, .215), (.41, .24), (.50, .258), (.56, .285), (.60, .32), (.64, .35)]
    sh.append(turned("bell", [(0, .248), (.17, .249)]+[(r-.055, y) for y, r in bell]+[(0, .641)], MAR_D))
    big = [(.29, .215), (.36, .258), (.45, .285), (.52, .292), (.57, .31), (.61, .345), (.64, .37)]
    sh += petals("back", [(y, r-.028) for y, r in big], .33, .635, .085, 8, 22.5, MAR_D, MAR, None, .030, .015)
    sh += petals("big", big, .30, .625, .112, 8, 0, MAR, MAR_L, MAR_L, .034, .018)
    low = [(.245, .215), (.28, .245), (.32, .262), (.345, .285)]
    sh += petals("low", low, .248, .350, .047, 16, 11.25, MAR, MAR_L, MAR_L, .0, .013, fat=(0,), edged=False)
    sh += [spl(f"lowtip{i}", [(*polar(.262, 11.25+22.5*i, .325), .02), (*polar(.292, 11.25+22.5*i, .350), .02), (*polar(.315, 11.25+22.5*i, .340), .012)], MAR_L) for i in range(16)]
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
    rib = [band("rib", Rr+.015, .135, .082, .050, W), band("bead", Rr+.028, .150, .128, .060, WL)]
    strands = []
    def scroll(z, y, r, a0, hand, turns=1.4): strands.append(spiral(z, y, r, a0, hand, turns, .018))
    scroll(.235, .655, .122, -90, 1, 1.7); scroll(.45, .735, .078, 200, -1, 1.5); scroll(.60, .765, .045, 180, 1, 1.2)
    scroll(.165, .47, .078, 90, -1, 1.5); scroll(.135, .33, .05, 70, 1, 1.2); scroll(.375, .62, .052, 20, 1, 1.3); scroll(.135, .77, .048, 0, -1, 1.2)
    strands += [[(.09, .535), (.20, .545), (.30, .555), (.355, .66), (.40, .80), (.52, .825)], [(.235, .775), (.33, .80), (.45, .815)], [(.09, .40), (.19, .395), (.235, .46), (.27, .53)],
                [(.29, .545), (.40, .565), (.44, .63)], [(.52, .72), (.565, .70), (.60, .715), (.66, .765), (.70, .80)], [(.09, .66), (.115, .665)], [(.09, .27), (.14, .25), (.165, .30)],
                [(.09, .60), (.13, .57), (.18, .555)], [(.36, .825), (.34, .76), (.30, .745)]]
    fret = [spl(f"s{i}", [(0, y, z, .019) for z, y in p], WL) for i, p in enumerate(strands)]
    fret += [disc_(f"boss{i}", z, y, r, .03, WL, round=.3) for i, (z, y, r) in enumerate(((.235, .655, .034), (.45, .735, .027), (.165, .47, .027), (.60, .765, .02), (.375, .62, .02)))]
    fret = grp("openwork", fret+[bx("slab", -.026, .026, .2, .84, .06, .72, WL, mode="intersect"),
                                 disc_("under", zc, yc, Rr, .3, WD, mode="sub")])
    frame_ = [bx("wall", -.085, .085, 0, .91, 0, .085, W, .03), bx("wall_face", -.055, .055, .20, .80, .06, .105, WL, .2),
              bx("beam", -.085, .085, .815, .905, 0, .76, W, .03), bx("beam_top", -.11, .11, .89, .935, 0, .785, WL, .05), bx("beam_low", -.06, .06, .79, .825, .08, .70, WL, .1),
              bx("beam_end", -.10, .10, .80, .895, .70, .775, WL, .1), bx("foot", -.10, .10, .10, .16, 0, .15, WL, .1), bx("foot2", -.08, .08, .155, .22, 0, .13, W, .1)]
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
          bx("back", -2.45, 2.45, .90, 2.62, 0, .09, W)]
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
        sh.append(grp(f"arch{i}", [bx("slab", -.47, .47, 1.98, 2.52, -.035, .035, W), cusped("cut", .415, 2.02, .42, 1.8, 2, .3, WD, mode="sub")], at=R([x, 0, FZ])))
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
    C, CL_, CD = "#cdb594", "#dcc8a8", "#ab9272"
    W2, H = .60, 1.62
    a, y0, h = .37, .93, .46
    sh = [bx("slab", -W2, W2, 0, H, 0, .16, C),
          bx("field", -.47, .47, .13, 1.49, .135, .3, CD, mode="sub"),
          cusped("niche", a, y0, h, .22, 3, .24, CD, z=.16, mode="sub"),
          grp("frame_o", [bx("o", -W2, W2, 0, H, .14, .20, CL_, .02), bx("i", -W2+.035, W2-.035, .035, H-.035, 0, 1, CL_, mode="sub")]),
          grp("frame_i", [bx("o", -.50, .50, .10, 1.52, .12, .19, CL_, .02), bx("i", -.465, .465, .135, 1.485, 0, 1, CL_, mode="sub")]),
          grp("arch_rim", [cusped("o", a+.06, y0, h+.085, .22, 3, .07, CL_, z=.15), cusped("i", a, y0, h, .1, 3, .4, CL_, z=.15, mode="sub")]),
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
    C, CL_, CD = "#d5c3a4", "#e4d5ba", "#b29d7e"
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
    roof = grp("roof", [bx("slab", -1.18, 1.18, -.03, .03, 0, ln, W), grp("joints", [bx("j", -.008, .008, .012, .06, -.1, ln+.1, WD)], mode="sub", repeat=lin(7, 1, 1, .295, 0, 0)),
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
    brace = [spl("brace", [(0, py, .08, .05), (0, py+.10, .20, .052), (0, py+.30, .24, .05), (0, py+.45, .34, .055), (0, yy-.15, .55, .05), (0, yy-.02, .74, .045)], W),
             spl("brace_in", [(0, py, .08, .03), (0, py+.02, .17, .03), (0, py+.12, .215, .025)], WL), spl("curl", [(0, py+.33, .25, .035), (0, py+.26, .34, .03), (0, py+.33, .39, .025), (0, py+.39, .34, .02)], WL),
             spl("curl2", [(0, yy-.13, .56, .033), (0, yy-.20, .63, .028), (0, yy-.13, .69, .022), (0, yy-.08, .65, .018)], WL)]
    sh.append(grp("frames", [grp("f", post+[grp("flat", brace+[bx("s", -.042, .042, 0, 2, 0, 1, W, mode="intersect")])], at=[.92, 0, 0])], mirror="x"))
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
    prof = [(r, y*.985) for r, y in prof]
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
          turned("waist", [(0, 1.62), (.52, 1.625), (.40, 1.72), (.30, 1.78), (0, 1.79)], C),
          lotus_cap("cap", 1.66, .60, .19, 16, C, CL_),
          turned("neck", [(0, 1.84), (.17, 1.85), (.15, 1.94), (.23, 1.98), (.23, 2.02), (.13, 2.06), (0, 2.061)], C),
          bud("finial", 2.05, .22, .50, CL_)]
    about = ("Mass: a pumpkin dome 2.4 m across on a moulded drum. Twenty four round lobes with a thin bead in each furrow, a cap of sixteen lotus petals, a ringed neck and a pointed bud.")
    return about, tags("dome", ["pumpkin dome", "ribbed dome", "onion dome", "temple dome", "lotus dome"], "roof", {"Stone": {"material": "sandstone", "finish": ["carved"], "hollow": True}}, setting=["palace", "temple"]), [L("Stone", sh, .7)]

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
