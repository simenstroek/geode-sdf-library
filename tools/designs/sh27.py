"""SH27: Chinese kit, railings, floor, walls, gates, shrine, covered walks, pavilion, bridges, terraces, stairs, well, side hall.
Usage: python tools/designs/sh27.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import numpy as np
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R
import he29 as h29
import sh23 as n3, sh24 as n4
from sh23 import M, tags, r4, sin, cos, bx, rod, count, floor, walls, LAC, LAC_D, OCH, OCH_D, OCH_L, GRN, TILE, TILE_D, TILE_L, MARBLE, MARBLE_D, TIMB, GOLD, GRAN, GRAN_D, BRICK, MORTAR, PLAST
from sh24 import bar, rect_ring, fret, curl, sc, brace, carved_panel, BLUE, WF, WD, WL_

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
CH = "chinese/architecture/"
ML, GREY_L = "#e2dfd7", "#80827f"
G_GLAZE = (GRN, "#56957b", "#2c5a47"); Y_GLAZE = (OCH, OCH_L, OCH_D); GREY = (TILE, TILE_L, TILE_D)
def lum(**k): return M("lumber", finish=["lacquered"], **k)
def turn(n, kids, a, **k): return grp(n, kids, rotate=[0, a, 0], **k)
def clipx(n, kids, x0, x1, c): return grp(n, [grp("all", kids), bx("ends", x0, x1, -1, 12, -9, 9, c, mode="intersect")])

# ---------------------------------------------------------------- roofs with lifted corners
def xroof(Wd, B, H, YE, LIFT, gl, pitch=.25, r=.062, hip=False, OUT=.12, step=.25, wood=(LAC, GRN, TIMB)):
    """One slope facing +z of a curved roof with round tile rows and end discs; eaves lift toward x +-Wd. Turn copies for the other sides."""
    c, cl, cd = gl; old = h29.T_D; h29.T_D = cd
    Q = 24/math.sqrt(2)
    clip = (lambda col: [box("hip_clip", [0, 0, Q], [24, 40, 24], col, rotate=[0, 45, 0], mode="intersect")]) if hip else (lambda col: [])
    shell, _, under, ys, ell = h29.slope(Wd, B, H, YE, LIFT, step, clip, wood=wood, raft=.32, OUT=OUT)
    h29.T_D = old
    Rp = Wd*Wd/(2*OUT); ze = lambda x: B-OUT+x*x/(2*Rp); n = max(2, round(2*Wd/pitch)); p = 2*Wd/n; rows = []
    for i in range(n):
        x = -Wd+p*(i+.5); z1 = ze(x); z0 = abs(x) if hip else .02
        if z1-z0 < .12: continue
        zs = np.linspace(z0, z1, 4 if z1-z0 > .7 else 3)
        rows.append(spl(f"row{i}", [(r4(x), r4(ys(x, z)+.022), r4(z), r) for z in zs], c if i % 2 else cl))
        rows.append(cyl(f"disc{i}", R([x, ys(x, z1)+.008, z1+.02]), r*1.3, .06, c, axis="z", round=.12)); rows.append(ball(f"boss{i}", R([x, ys(x, z1)+.008, z1+.05]), [r*1.3, r*1.3, .035], cl))
    return dict(tile=shell+rows, wood=under, ys=ys, ell=ell, ze=ze)
def ridge_end(n, x, y, z, c, cl, s=1.0):
    """Upturned ridge-end ornament at x, curling back toward the middle (for +x end)."""
    return grp(n, [box("block", [0, .10, 0], [.24, .28, .22], c, round=.25),
                   spl("horn", [(.02, .18, 0, .10), (.10, .36, 0, .085), (.06, .52, 0, .065), (-.08, .57, 0, .048), (-.15, .48, 0, .032)], cl),
                   spl("fin", [(.11, .10, 0, .06), (.22, .20, 0, .042), (.24, .32, 0, .025)], c), ball("eye", [0, .14, .11], [.08, .08, .05], cl, mirror="z")], at=R([x, y, z]), size=s)
def gable_roof(Wd, B, H, YE, LIFT, gl, ridge_w=True, **o):
    """Both slopes, ridge with end ornaments, descending ridges at the gable ends. Returns (tile shapes, wood shapes, xroof dict)."""
    c, cl, cd = gl; s = xroof(Wd, B, H, YE, LIFT, gl, **o); ys = s["ys"]
    tile = [grp("front", s["tile"]), turn("back", [grp("b", s["tile"])], 180)]
    xs = np.linspace(-Wd+.14, Wd-.14, 9)
    tile += [spl("ridge_low", [(r4(x), r4(ys(x, 0)+.08), 0, .13) for x in xs], c), spl("ridge_band", [(r4(x), r4(ys(x, 0)+.20), 0, .065) for x in xs], cl), spl("ridge_top", [(r4(x), r4(ys(x, 0)+.29), 0, .078) for x in xs], c)]
    e = ridge_end("end", Wd-.17, ys(Wd-.17, 0)+.14, 0, c, cl, .95); tile += [e, turn("end2", [e], 180)]
    zs = np.linspace(.08, s["ze"](Wd-.08)-.1, 6); x = Wd-.09
    d = [spl("desc", [(r4(x), r4(ys(x, z)+.10), r4(z), .095) for z in zs], c), spl("desc_top", [(r4(x), r4(ys(x, z)+.20), r4(z), .055) for z in zs], cl),
         spl("tip", [(x, r4(ys(x, zs[-1])+.12), r4(zs[-1]), .085), (x, r4(ys(x, zs[-1])+.28), r4(zs[-1]+.07), .055), (x, r4(ys(x, zs[-1])+.36), r4(zs[-1]+.02), .03)], c)]
    tile += [grp("desc_front", d, mirror="x"), turn("desc_back", [grp("m", d, mirror="x")], 180)]
    wood = [grp("front", s["wood"]), turn("back", [grp("b", s["wood"])], 180)]
    return tile, wood, s
def _unused(q):
    q = dict(q)
    if "points" in q: q["points"] = [[-p[0], *p[1:]] for p in q["points"]]
    else: return grp("mx", [q], mirror="x") if False else q
    return q
def gable_wall(s, n, x0, x1, y0, ytop, zh, c):
    """A wall slab up to the underside of the roof."""
    ell = s["ell"]
    return grp(n, [bx("w", x0, x1, y0, ytop, -zh, zh, c), ell("uf", .11, c, mode="sub"), turn("ub", [ell("u", .11, c)], 180, mode="sub")])

# ---------------------------------------------------------------- doorway
@design(CH+"doors/doorframe_red")
def doorframe_red():
    D = .52; z = D/2
    w = []
    for s in (-1, 1):
        a, b = sorted((s*.80, s*.98))
        w += [bx(f"post{s}", a, b, 0, 2.60, -z, z, LAC, .1), bx(f"foot{s}", a-.015, b+.015, 0, .16, -z-.015, z+.015, LAC_D, .15),
              bx(f"groove{s}", s*.89-.02, s*.89+.02, .26, 1.92, z-.018, z+.1, LAC_D, mode="sub"), bx(f"grooveb{s}", s*.89-.02, s*.89+.02, .26, 1.92, -z-.1, -z+.018, LAC_D, mode="sub")]
    w += [bx("lintel", -1.20, 1.20, 2.54, 2.74, -z-.03, z+.03, LAC, .1), bx("lintel_step", -1.02, 1.02, 2.49, 2.55, -z+.04, z-.04, LAC_D, .1),
          bx("rail", -.82, .82, 1.96, 2.08, -z+.05, z-.05, LAC, .1)]
    board = [rect_ring("tframe", -.82, .82, 2.07, 2.51, .055, .34, c=LAC, rd=.1), bx("board", -.77, .77, 2.11, 2.47, -.04, .04, LAC_D)]
    car = []
    q = [curl("a", .12, 2.29, .10, 180, 1.4, -1, .02, 0, LAC), curl("b", .34, 2.31, .09, 0, 1.35, 1, .02, 0, LAC), curl("c", .57, 2.27, .095, 180, 1.4, -1, .02, 0, LAC),
         sc("s", [(0, 2.16), (.12, 2.20), (.23, 2.14), (.34, 2.19), (.46, 2.15), (.57, 2.17), (.70, 2.16), (.75, 2.29), (.70, 2.43)], .017, 0, LAC),
         sc("t", [(0, 2.42), (.12, 2.38), (.23, 2.44), (.34, 2.41), (.46, 2.44), (.57, 2.38), (.70, 2.43)], .017, 0, LAC), ball("leaf", [.235, 2.29, 0], [.06, .14, .05], LAC), ball("leaf2", [.46, 2.30, 0], [.055, .13, .05], LAC)]
    for s, zz in ((1, .052), (-1, -.052)):
        car.append(grp(f"rel{s}", [grp("half", q, mirror="x"), ball("boss", [0, 2.29, 0], [.12, .17, .06], GOLD if False else LAC)], at=[0, 0, zz]))
    br = [brace("bl", -.80, 1.965, 0, 1.0, LAC), turn("br", [brace("b", -.80, 1.965, 0, 1.0, LAC)], 180)]
    about = ("Mass: a timber door frame in red lacquer: two slender square posts with a sunk line and a foot, a broad head beam overhanging both, a middle rail, above it a framed openwork transom of mirrored scroll carving, and a pierced scroll bracket in each upper corner. No wall around it.")
    return about, tags("doorway", ["door frame", "red doorway", "chinese doorway", "wooden door frame", "archway", "portal"], "opening", {"Wood": lum(), "Wood_carving": lum()},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.76, 2.60]}, setting=["home", "temple"]), [L("Wood", w+br, .35), L("Wood_carving", board+car, .4)]

# ---------------------------------------------------------------- marble railings
def cloud_post(n, x, y0, h=.86, top=True):
    a = .105; k = [bx("shaft", -a, a, y0, y0+h, -a, a, MARBLE, .08)]
    for f in range(4):
        k.append(turn(f"p{f}", [bx("sunk", -.05, .05, y0+.08, y0+h-.17, a-.022, a+.1, MARBLE_D, mode="sub"), box("pt", [0, y0+h-.17, a+.04], [.0707, .0707, .124], MARBLE_D, rotate=[0, 0, 45], mode="sub")], 90*f, mode="sub"))
    y = y0+h
    k += [bx("neck", -.085, .085, y-.01, y+.05, -.085, .085, MARBLE, .1), cyl("plate", [0, y+.065, 0], .125, .045, ML, round=.4), cyl("waist", [0, y+.10, 0], .08, .05, MARBLE),
          cyl("drum", [0, y+.26, 0], .112, .29, MARBLE, round=.18), cyl("lo", [0, y+.135, 0], .128, .035, ML, round=.6), cyl("hi", [0, y+.39, 0], .128, .04, ML, round=.6), cyl("crown", [0, y+.425, 0], .085, .035, MARBLE, round=.6)]
    for f in range(6):
        k.append(turn(f"c{f}", [curl("u", -.018, y+.305, .042, 0, 1.3, 1, .013, .112, ML), curl("l", .03, y+.215, .038, 180, 1.3, 1, .012, .112, ML)], 60*f))
    return grp(n, k, at=[x, 0, 0])
def vase_strut(n, x, y0, y1):
    h = y1-y0
    return grp(n, [lathe("vase", [x, y0+h*.40, 0], [[.075, -h*.40], [.08, -h*.33], [.045, -h*.24], [.092, -h*.05], [.095, h*.08], [.05, h*.24], [.04, h*.34], [.06, h*.40]], MARBLE),
                   box("cap", [x, y1-h*.13, 0], [.20, h*.22, .13], MARBLE, round=.7), ball("leaves", [x+.085, y1-h*.11, 0], [.11, h*.26, .11], MARBLE), ball("leaves2", [x-.085, y1-h*.11, 0], [.11, h*.26, .11], MARBLE)])
def cloud_ear(n, x, y, s):
    """A scrolled cloud head hanging under the handrail, curling toward s."""
    return grp(n, [curl("c", x, y, .066, 90, 1.5, -s, .026, 0, MARBLE), ball("core", [x, y, 0], [.06, .06, .09], ML), sc("t", [(x-s*.015, y+.065), (x+s*.07, y+.07), (x+s*.13, y+.085)], .022, 0, MARBLE),
                   sc("d", [(x-s*.06, y+.01), (x-s*.07, y-.06), (x-s*.11, y-.085)], .022, 0, MARBLE)])
def panel(n, x0, x1, y0, y1, zf):
    """Raised octagonal-cornered moulding on the face zf of a slab, mirrored to the back."""
    cx, cy, hx, hy = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2; c = .06
    def oc(nm, g, d, col, **q): 
        k = [bx("r", -hx+g, hx-g, -hy+g, hy-g, -d, d, col)]
        for sx in (-1, 1):
            for sy in (-1, 1): k.append(cyl(f"n{sx}{sy}", [sx*(hx-g), sy*(hy-g), 0], c*.75, 2*d+.1, col, axis="z", mode="sub"))
        return grp(nm, k, **q)
    return grp(n, [grp("m", [oc("o", 0, .022, ML), oc("i", .032, .08, ML, mode="sub")]), oc("field", .068, .016, MARBLE)], at=[cx, cy, zf])
@design(CH+"stairs/railing_marble")
def railing_marble():
    P = .93
    k = [bx("base", -P-.14, P+.14, 0, .17, -.16, .16, MARBLE, .06), bx("base_step", -P-.13, P+.13, .16, .20, -.13, .13, ML, .2),
         cloud_post("postl", -P, .18), cloud_post("postr", P, .18),
         bx("slab", -P+.08, P-.08, .19, .62, -.055, .055, MARBLE), bx("sill", -P+.08, P-.08, .60, .66, -.075, .075, ML, .2),
         bx("hand", -P+.08, P-.08, .86, .98, -.082, .082, MARBLE, .45), bx("under", -P+.08, P-.08, .835, .87, -.05, .05, ML, .2),
         vase_strut("vase", 0, .65, .85)]
    for zf in (.055, -.055): k += [panel(f"pl{zf}", -.80, -.04, .235, .565, zf), panel(f"pr{zf}", .04, .80, .235, .565, zf)]
    for x, s in ((-.75, 1), (.75, -1), (-.27, -1), (.27, 1)): k.append(cloud_ear(f"ear{x}", x, .765, s))
    about = ("Mass: a white marble balustrade bay on a base slab: two square posts with sunk pointed panels carrying carved cloud drums, a solid lower slab with two moulded panels on each face, an open upper band with a vase strut and four cloud scrolls, and a rounded handrail. Post axes at x +-.93: copies set 1.86 m apart share a post.")
    return about, tags("railing", ["marble railing", "balustrade", "stone fence", "palace railing", "banister", "guard rail"], "ground", {"Marble": M("marble", finish=["carved"])}, setting=["temple", "palace"]), [L("Marble", k, .45)]

@design(CH+"stairs/railing_marble_stair")
def railing_marble_stair():
    X0, X1 = -1.05, .42; A = 27.0; T = math.tan(math.radians(A))
    yb = lambda x: .36+(X1-x)*T                     # top of the sloping base curb
    def sl(n, x0, x1, o0, o1, d, c, z=0, **k):
        cx = (x0+x1)/2; h = (o1-o0)*cos(A); ln = (x1-x0)/cos(A)+.6
        return grp(n, [box("b", R([cx, yb(cx)+(o0+o1)/2, z]), R([ln, h, d]), c, rotate=[0, 0, -A]), box("c", R([cx, 1.2, z]), R([x1-x0, 4, d+.3]), c, mode="intersect")], **k)
    k = [sl("curb", -1.20, .80, -.17, .0, .32, MARBLE), sl("curb_lip", -1.20, .74, -.02, .025, .28, ML),
         bx("foot", .66, 1.36, 0, .19, -.16, .16, MARBLE, .08)]
    k += [cloud_stair_post("top", X0, yb(X0)-.02), cloud_stair_post("low", X1, yb(X1)-.02)]
    a, b = X0+.08, X1-.08
    k += [sl("slab", a, b, 0, .40, .11, MARBLE), sl("sill", a, b, .39, .45, .15, ML), sl("hand", a, b, .66, .79, .165, MARBLE), sl("under", a, b, .635, .67, .10, ML)]
    m = (a+b)/2
    for zf in (.055, -.055):
        for i, (p, q) in enumerate(((a+.06, m-.04), (m+.04, b-.06))):
            k.append(grp(f"mould{i}{zf}", [sl("o", p, q, .065, .335, .045, ML, zf), sl("i", p+.035, q-.035, .10, .30, .2, ML, zf, mode="sub")]))
            k.append(sl(f"field{i}{zf}", p+.075, q-.075, .135, .265, .03, MARBLE, zf))
    k.append(vase_strut("vase", m, yb(m)+.44, yb(m)+.66))
    for x, s in ((a+.13, 1), (b-.13, -1), (m-.25, -1), (m+.25, 1)): k.append(cloud_ear(f"ear{r4(x)}", x, yb(x)+.565, s))
    # drum stone and tail
    dx, dy = X1+.36, .44
    k += [cyl("drum", [dx, dy, 0], .27, .17, MARBLE, axis="z", round=.12), cyl("drum_rim", [dx, dy, 0], .225, .21, ML, axis="z", round=.1), cyl("drum_sink", [dx, dy, .105], .19, .05, MARBLE_D, axis="z", mode="sub"), cyl("drum_sinkb", [dx, dy, -.105], .19, .05, MARBLE_D, axis="z", mode="sub"),
          bx("neck", X1+.05, dx, .16, .58, -.085, .085, MARBLE, .1), cyl("lobe", [dx+.27, .28, 0], .125, .17, MARBLE, axis="z", round=.15), cyl("lobe2", [dx+.42, .22, 0], .085, .17, MARBLE, axis="z", round=.2), bx("seat", X1, dx+.45, .12, .24, -.10, .10, MARBLE, .1)]
    for zz in (.092, -.092): k += [curl(f"spiral{zz}", dx, dy, .155, 90, 2.2, -1, .022, zz, ML), ball(f"eye{zz}", [dx, dy, zz], [.07, .07, .05], ML), curl(f"sp2{zz}", dx+.27, .28, .075, 90, 1.4, -1, .016, zz*.95, ML)]
    # the stair cheek under the curb
    st = [grp("cheek", [bx("body", -1.20, .80, 0, 2, -.14, .14, "#b9b5aa"), box("cut", R([-.1+1.5*sin(A), yb(-.1)-.15+1.5*cos(A), 0]), [5, 3, 1], "#b9b5aa", rotate=[0, 0, -A], mode="sub"),
                        box("bed", [-.2, .22, .14], [3, .014, .03], GRAN, mirror="z", mode="sub", repeat=lin(1, 5, 1, 0, .25)),
                        grp("heads", [box("h", [0, .095, .14], [.014, .23, .03], GRAN, mirror="z", repeat=lin(4, 1, 1, .55))], at=[-.3, 0, 0], mode="sub"),
                        grp("heads2", [box("h", [0, .345, .14], [.014, .23, .03], GRAN, mirror="z", repeat=lin(3, 1, 1, .55))], at=[-.5, 0, 0], mode="sub")])]
    about = ("Mass: a marble stair balustrade falling to +x at 27 degrees: the same cloud-drum posts, moulded panels, vase strut, cloud scrolls and handrail as the level railing, on a sloping curb over a dressed stone cheek; below the lower post a big drum stone with a spiral and two falling scrolls.")
    return about, tags("railing", ["stair railing", "marble stair rail", "drum stone railing", "balustrade", "handrail", "banister"], "ground", {"Marble": M("marble", finish=["carved"]), "Stone": M("granite")}, setting=["temple", "palace"]), [L("Marble", k, .45), L("Stone", st, .85)]
def cloud_stair_post(n, x, y0): return cloud_post(n, x, y0, .80)

# ---------------------------------------------------------------- carved floor
@design(CH+"floors/floor_brick_carved")
def floor_brick_carved():
    C, Lt, D = "#6d6f6e", "#8a8c89", "#525453"; A = 1.5; T = .12
    def ry(n, x, z, w, d, c, a=0, y=T, hh=.05, **k): return box(n, R([x, y+.012, z]), R([w, hh, d]), c, rotate=[0, a, 0], **k)
    def sq(n, half, w, c, a=0, y=T, hh=.05, x=0, z=0, **k):
        return grp(n, [box("o", [0, 0, 0], [2*half, hh, 2*half], c, round=.02), box("i", [0, 0, 0], [2*half-2*w, hh+.2, 2*half-2*w], c, mode="sub")], at=R([x, y+.012, z]), rotate=[0, a, 0], **k)
    def ringf(n, x, z, r, w, c, hh=.05, **k): return grp(n, [cyl("o", [0, 0, 0], r, hh, c), cyl("i", [0, 0, 0], r-w, hh+.2, c, mode="sub")], at=R([x, T+.012, z]), **k)
    def flat(n, pts, r, c=Lt): return spl(n, [(r4(x), T+.008, r4(z), r*1.3) for x, z in pts], c)
    body = [bx("slab", -A, A, 0, T, -A, A, C, .03), box("seamx", [0, T, 0], [.02, .06, 3.2], D, mode="sub"), box("seamz", [0, T, 0], [3.2, .06, .02], D, mode="sub")]
    k = [sq("border", 1.40, .075, Lt), sq("border2", 1.24, .035, Lt)]
    k += [sq("diamond", .34, .075, Lt, 45, hh=.066), sq("inner", .19, .055, Lt, 0), sq("inner2", .15, .05, Lt, 45, hh=.07), cyl("boss", [0, T+.02, 0], .075, .06, Lt, round=.4), ball("dot", [0, T+.05, 0], [.07, .05, .07], Lt)]
    for f in range(4):
        k.append(turn(f"loop{f}", [ringf("lobe", 0, .52, .27, .085, Lt, .056), sq("tip", .13, .06, Lt, 45, x=0, z=.90, hh=.062), ringf("bud", .43, .43, .10, .05, Lt),
                                   flat("tie", [(0, .79), (0, 1.0)], .026), flat("t2", [(.19, .72), (.33, .80), (.36, .66), (.27, .62)], .03), flat("t3", [(-.19, .72), (-.33, .80), (-.36, .66), (-.27, .62)], .03)], 90*f))
    q = []
    def sp(n, cx, cz, r, a0, turns, hand):
        m = int(12*turns); return flat(n, [(cx+r*(1-.6*j/m)*cos(a0+hand*360*turns*j/m), cz+r*(1-.6*j/m)*sin(a0+hand*360*turns*j/m)) for j in range(m+1)], .032)
    q = [sp("a", .98, .98, .17, 225, 1.4, 1), sp("b", .63, 1.09, .09, 90, 1.3, -1), sp("c", 1.09, .63, .09, 0, 1.3, 1), flat("s1", [(.86, .86), (.72, 1.10), (.40, 1.12), (.36, .98)], .03),
         flat("s2", [(.86, .86), (1.10, .72), (1.12, .40), (.98, .36)], .03), flat("s3", [(1.10, 1.10), (1.16, 1.16)], .04)]
    for f in range(4): k.append(turn(f"corner{f}", [grp("q", q)], 90*f))
    about = ("Mass: a square floor block 3 m wide of grey fired brick, parted in four tiles by cross joints. Carved in raised relief: a double border, a knotted flower medallion of crossed squares and four loops, and a cloud scroll in each corner. Ends flat so copies lie side by side.")
    return about, tags("floor", ["brick floor", "flower tile", "carved paving", "courtyard paving", "floor tile", "stone floor"], "ground", {"Brick": M("brick", finish=["carved"])}, setting=["temple", "home", "palace"]), [L("Brick", body+k, .85)]

# ---------------------------------------------------------------- walls
def garden_wall(x0, x1, hole=None):
    """Layers of the kit's plaster wall between x0 and x1 (plinth, white panel, frieze, tile coping). hole: cutter shapes."""
    cx, w = (x0+x1)/2, x1-x0
    white = [bx("panel", x0, x1, .58, 2.55, -.19, .19, PLAST)]
    brick = [n3.brickwork("plinth", x0, x1, .30, .66, .42, tone=False, ch=.12, bl=.375 if w > 1 else w/2), bx("sill", x0, x1, .66, .72, -.225, .225, "#626564", .1),
             bx("frieze", x0, x1, 2.45, 2.57, -.22, .22, BRICK), bx("corbel", x0, x1, 2.57, 2.64, -.25, .25, "#7b7d7a")]
    nb = 4 if w > 1 else 1
    stone = [n3.blocks("foot", x0, x1, 0, .30, .48, lens=(.75, .6, .9, .75)[:nb])]
    return white, brick, stone
def octo(n, hx, hy, d, c, cham, **k):
    return grp(n, [box("r", [0, 0, 0], [2*hx, 2*hy, d], c), box("di", [0, 0, 0], [(hx+hy-cham)*math.sqrt(2)]*2+[d+.3], c, rotate=[0, 0, 45], mode="intersect")], **k)
def blossom(n, x, y, r, c, a=90, d=.08):
    pet = grp("petal", [cyl("o", [0, 0, 0], r*.52, d, c, axis="z"), cyl("i", [0, 0, 0], r*.52-.035, d+.2, c, axis="z", mode="sub")])
    k = [turn_z(f"p{i}", [grp("at", [pet], at=R([0, r*.60, 0]))], 72*i) for i in range(5)]
    k += [cyl("eye", [0, 0, 0], r*.24, d+.02, c, axis="z", round=.2)]
    return grp(n, k, at=R([x, y, 0]))
def turn_z(n, kids, a, **k): return grp(n, kids, rotate=[0, 0, a], **k)
@design(CH+"walls/wall_gallery_window")
def wall_gallery_window():
    cy, hx, hy, ch = 1.58, .64, .60, .24
    white, brick, stone = garden_wall(-1.5, 1.5)
    white = [bx("panel", -1.5, 1.5, .58, 2.55, -.19, .19, PLAST), octo("hole", hx+.02, hy+.02, 1.0, PLAST, ch, at=[0, cy, 0], mode="sub")]
    frame = grp("frame", [octo("o", hx+.12, hy+.12, .46, "#626564", ch+.07), octo("i", hx-.01, hy-.01, 1.0, "#626564", ch, mode="sub")], at=[0, cy, 0])
    lip = grp("lip", [octo("o", hx+.045, hy+.045, .50, GREY_L, ch+.03), octo("i", hx-.01, hy-.01, 1.0, GREY_L, ch, mode="sub")], at=[0, cy, 0])
    T = "#666a69"
    tr = [blossom("mid", 0, cy, .36, T)]
    for sx in (-1, 1):
        for sy in (-1, 1): tr.append(blossom(f"c{sx}{sy}", sx*.45, cy+sy*.41, .20, T))
        tr += [bar(f"h{sx}", sx*.30, cy, sx*.66, cy, .045, .07, 0, T), blossom(f"s{sx}", sx*.48, cy, .12, T)]
    for sy in (-1, 1): tr += [bar(f"v{sy}", 0, cy+sy*.32, 0, cy+sy*.62, .045, .07, 0, T), blossom(f"t{sy}", 0, cy+sy*.46, .115, T)]
    for sx in (-1, 1):
        for sy in (-1, 1): tr.append(bar(f"d{sx}{sy}", sx*.22, cy+sy*.22, sx*.37, cy+sy*.33, .045, .07, 0, T))
    tile = [n3.coping("coping", 2.64, .36, .19)]
    about = ("Mass: a white plastered garden wall 3 m long and 3 m high on a brick plinth and stone foot under a grey tile coping, ends flat at x +-1.5. Cut: an eight-cornered window right through, in a moulded grey brick frame, filled with plum-blossom tracery of tile.")
    return about, tags("wall", ["garden wall with window", "lattice window wall", "plum blossom window", "pierced wall", "leak window", "chinese wall"], "ground", {"Plaster": M("plaster"), "Brick": M("brick"), "Stone": M("granite"), "Tile_tracery": M("roof_tile"), "Tile": M("roof_tile")}, sockets=walls(), setting=["home", "town"]), \
        [L("Plaster", white, .95), L("Brick", brick+[frame, lip], .9), L("Stone", stone, .85), L("Tile_tracery", tr, .7), L("Tile", tile, .55)]

@design(CH+"walls/wall_great")
def wall_great():
    X = 3.0; C, D, Lt = "#7f807a", "#55564f", "#8f9089"; YW = 4.72
    k0 = .105                                     # batter, metres per metre
    zf = lambda y: 1.45-k0*y; an = math.degrees(math.atan(k0))
    def face_cuts():
        def g(n, kids): return grp(n, kids, at=[0, 0, 1.45], rotate=[-an, 0, 0])
        ch, bl = .235, .60; nc = int((YW-.66)/ch)
        cut = [box("off", [0, 2.6, .5], [7, 7, 1.0], C)]
        cut += [box("bed", [0, .66+ch*(nc-1)/2, 0], [6.4, .026, .07], D, repeat=lin(1, nc, 1, 0, ch, 0)),
                box("h0", [0, .66+ch/2+ch*((nc+1)//2-1), 0], [.024, ch, .07], D, repeat=lin(11, (nc+1)//2, 1, bl, 2*ch, 0)),
                box("h1", [0, .66+ch*1.5+ch*(nc//2-1), 0], [.024, ch, .07], D, repeat=lin(10, nc//2, 1, bl, 2*ch, 0))]
        return grp("cuts", [g("face", cut)], mirror="z", mode="sub")
    body = [bx("body", -X, X, .55, YW, -1.6, 1.6, C), face_cuts()]
    toner = []
    rn = random.Random(5)
    for i in range(44):
        row = rn.randrange(17); col = rn.randrange(9); s = 1 if i < 26 else -1; y = .66+.235*(row+.5)-.117; x = -2.7+.6*col+(.3 if row % 2 else 0)
        toner.append(box(f"t{i}", R([x, y+.117, s*(zf(y+.117)-.028)]), [.575, .21, .07], [Lt, "#72736d", "#87887f"][i % 3], rotate=[r4(-an*s), 0, 0], round=.08))
    top = [bx("course", -X, X, YW-.02, YW+.14, -zf(YW)-.12, zf(YW)+.12, Lt, .06), bx("course2", -X, X, YW-.12, YW, -zf(YW)-.05, zf(YW)+.05, D)]
    zt = zf(YW)+.03; t = .34
    par = [bx("pf", -X, X, YW+.10, 5.55, zt-t, zt, C), bx("pb", -X, X, YW+.10, 5.55, -zt, -zt+t, C),
           bx("walk", -X, X, YW+.05, YW+.18, -zt+t-.02, zt-t+.02, "#73746d")]
    par += [box("wj", [0, YW+.18, 0], [.02, .05, 2.2], D, mode="sub", repeat=lin(10, 1, 1, .6)), box("wj2", [0, YW+.18, 0], [6.2, .05, .02], D, mode="sub", repeat=lin(1, 3, 1, 0, 0, .6) if False else lin(1, 1, 3, 0, 0, .55))]
    par += [box("pbed", [0, 5.14, 0], [6.4, .022, 2*zt+.02], D, mode="seam", blend=.03, repeat=lin(1, 2, 1, 0, .23, 0)),
            box("loop", [0, 5.20, 0], [.14, .18, 4], D, mode="sub", repeat=lin(8, 1, 1, .75))]
    mer = []
    for sz in (1, -1):
        zc = sz*(zt-t/2)
        mer += [box(f"merlon{sz}", [0, 5.78, zc], [.50, .50, t], C, round=.04, repeat=lin(8, 1, 1, .75)),
                box(f"mcap{sz}", [0, 6.03, zc], [.56, .09, t+.09], Lt, round=.3, repeat=lin(8, 1, 1, .75)),
                box(f"mj{sz}", [0, 5.76, zc], [.62, .018, t+.04], D, mode="seam", blend=.025, repeat=lin(1, 1, 1))]
    drains = [box("drain", [0, 4.30, 0], [.17, .17, 3.4], "#2f302c", mode="sub", repeat=lin(4, 1, 1, 1.5))]
    lips = [bx(f"sill{i}{s}", x-.13, x+.13, 4.17, 4.23, *sorted((s*(zf(4.2)-.08), s*(zf(4.2)+.07))), Lt, .2) for i, x in enumerate((-2.25, -.75, .75, 2.25)) for s in (1, -1)]
    foot = [bx("foot", -X, X, 0, .60, -1.55, 1.55, GRAN, .03), box("fbed", [0, .30, 0], [6.4, .026, 3.14], GRAN_D, mode="seam", blend=.03),
            box("fh0", [0, .15, 0], [.026, .30, 3.14], GRAN_D, mode="seam", blend=.03, repeat=lin(6, 1, 1, 1.0)),
            grp("fh1", [box("h", [0, .45, 0], [.026, .30, 3.14], GRAN_D, repeat=lin(5, 1, 1, 1.0))], mode="seam", blend=.03)]
    about = ("Mass: a rampart 6 m long and 6 m high with battered faces of grey brick on a stone foot, ends flat at x +-3 so copies run on. A projecting string course, drain holes with spouts, a paved walkway and on both edges a parapet with loopholes and capped merlons.")
    return about, tags("wall", ["great wall", "great wall of china", "rampart", "fortress wall", "battlement", "city wall", "crenellated wall"], "ground", {"Brick": M("brick"), "Stone": M("granite")}, sockets=walls(3.0), setting=["castle", "town"]), \
        [L("Brick", [grp("wall", body+drains+toner)]+top+[grp("parapet", par), grp("merlons", mer)]+lips, .9), L("Stone", foot, .85)]

# ---------------------------------------------------------------- courtyard gate
@design(CH+"gates/gate_courtyard")
def gate_courtyard():
    plast, brick, stone = [], [], []
    for a, b in ((-2.0, -1.55), (1.55, 2.0)):
        w, br, st = garden_wall(a, b); plast += w; brick += br; stone += st
    wing = grp("wingcap", [n3.coping("cap", 2.64, .36, .19, L_=.6)], at=[1.80, 0, 0])
    tile_w = [grp("caps", [wing, turn("o", [wing], 180)])]
    for s in (-1, 1):
        a, b = sorted((s*.98, s*1.62))
        brick += [n3.brickwork(f"pier{s}", a, b, .45, 3.30, .84, tone=False, ch=.19, bl=.32), bx(f"pcap{s}", a-.04, b+.04, 3.28, 3.38, -.46, .46, "#7b7d7a", .1), bx(f"pcap2{s}", a-.07, b+.07, 3.37, 3.46, -.50, .50, "#626564", .1)]
        stone += [bx(f"pfoot{s}", a-.04, b+.04, 0, .46, -.47, .47, GRAN, .06), bx(f"ppan{s}", a+.08, b-.08, .09, .37, .44, .50, GRAN_D, .1)]
    stone += [bx("floor", -1.0, 1.0, 0, .30, -.50, .50, GRAN, .04), bx("step1", -.95, .95, 0, .20, .48, .78, "#96948b", .08), bx("step2", -1.05, 1.05, 0, .10, .76, 1.04, GRAN, .08),
              bx("bstep", -.95, .95, 0, .20, -.78, -.48, "#96948b", .08), bx("sill", -.84, .84, .30, .42, -.09, .09, "#96948b", .2)]
    for s in (-1, 1):
        x = s*.92; stone += [cyl(f"drum{s}", [x, .52, .30], .17, .14, MARBLE, axis="x", round=.25), bx(f"dblock{s}", x-.09, x+.09, .29, .42, .13, .48, MARBLE, .1)]
    wood = [bx("jl", -1.02, -.80, .28, 3.20, -.20, .20, LAC, .08), bx("jr", .80, 1.02, .28, 3.20, -.20, .20, LAC, .08), bx("head", -1.0, 1.0, 2.72, 2.90, -.19, .19, LAC, .08),
            bx("transom", -.82, .82, 2.86, 3.20, -.05, .05, LAC_D), bx("plate", -1.66, 1.66, 3.44, 3.56, -.40, .40, LAC, .06)]
    wood += [cyl("peg", [0, 2.81, 0], .055, .48, GOLD if False else LAC_D, axis="z", mirror="x")]
    wood[-1]["at"] = [.40, 2.81, 0]
    beam = [bx("beam", -1.62, 1.62, 3.17, 3.46, -.30, .30, GRN, .03)]
    blue = [bx("panels", -.34, .34, 3.21, 3.42, -.315, .315, BLUE, .1), box("p2", [1.27, 3.315, 0], [.44, .21, .63], BLUE, round=.1, mirror="x")]
    gilt = [box("line", [.42, 3.315, 0], [.035, .27, .625], GOLD, mirror="x"), box("line2", [.99, 3.315, 0], [.035, .27, .625], GOLD, mirror="x"), box("lo", [0, 3.19, 0], [3.2, .025, .62], GOLD), ball("flower", [.70, 3.315, .30], [.14, .14, .05], GOLD, mirror="x"),
            ball("flowerb", [.70, 3.315, -.30], [.14, .14, .05], GOLD, mirror="x")]
    br = [brace("bl", -.80, 2.72, .08, .85, "#3f7a62"), turn("br", [brace("b", -.80, 2.72, -.08, .85, "#3f7a62")], 180)]
    layers = {}
    Z = .0
    for side, s in (("left", -1), ("right", 1)):
        a, b = sorted((s*.006, s*.815)); cx = (a+b)/2
        leaf = [bx("leaf", a, b, .40, 2.74, -.045, .045, "#9a342a", .05)]
        leaf += [bx(f"pan{y}", a+.09, b-.09, y, y+.52, .03, .2, LAC_D, mode="sub") for y in (.55,)] if False else []
        leaf += [box("boards", [cx-.135, 1.57, 0], [.012, 2.4, .1], LAC_D, mode="seam", blend=.02, repeat=lin(2, 1, 1, .27))]
        g = [ball("stud", [cx, 2.05, .05], [.085, .085, .075], GOLD, repeat=lin(4, 4, 1, .18, .17)), cyl("plate", [s*.12, 1.38, .05], .085, .035, GOLD, axis="z", round=.3),
             grp("ring", [cyl("o", [0, 0, 0], .075, .03, GOLD, axis="z"), cyl("i", [0, 0, 0], .048, .2, GOLD, axis="z", mode="sub")], at=[s*.12, 1.31, .08]),
             bx("band", a+.02, b-.02, .46, .56, .03, .058, GOLD, .2), bx("band2", a+.02, b-.02, 2.56, 2.66, .03, .058, GOLD, .2)]
        layers[f"Wood_{side}"] = leaf; layers[f"Metal_{side}"] = g
    tile, rw, s = gable_roof(1.93, 1.12, .82, 3.60, .22, GREY, pitch=.24, r=.056)
    gables = [gable_wall(s, "gl", -1.56, -1.34, 3.45, 4.6, .80, "#737572"), gable_wall(s, "gr", 1.34, 1.56, 3.45, 4.6, .80, "#737572"), gable_wall(s, "tymp", -1.4, 1.4, 3.54, 4.5, .08, LAC_D)]
    brick += gables[:2]; wood.append(gables[2])
    about = ("Mass: a small gatehouse in a garden wall: two grey brick piers on stone feet, between them a red frame with two studded door leaves over a stone sill, a painted beam, and a curved gable roof of grey tile rows with upturned ridge ends. Short stubs of the plaster wall reach the wall sockets at x +-2; steps and drum stones in front.")
    parts = {"left": {"layers": ["Wood_left", "Metal_left"], "joint": "hinge", "pivot": [-.815, .40, 0], "axis": [0, 1, 0]}, "right": {"layers": ["Wood_right", "Metal_right"], "joint": "hinge", "pivot": [.815, .40, 0], "axis": [0, 1, 0]}}
    mats = {"Plaster": M("plaster"), "Brick": M("brick"), "Stone": M("granite"), "Wood": lum(), "Wood_beam": M("lumber", finish=["painted"]), "Wood_blue": M("lumber", finish=["painted"]), "Gilt": M("gold"), "Tile_wing": M("roof_tile"), "Tile": M("roof_tile", hollow=True), "Wood_roof": M("lumber", finish=["painted"]),
            "Wood_left": lum(), "Metal_left": M("brass"), "Wood_right": lum(), "Metal_right": M("brass")}
    return about, tags("gate", ["courtyard gate", "garden gate", "chinese gate", "gatehouse", "red doors", "entrance"], "ground", mats, parts=parts, sockets=walls(2.0), setting=["home", "town"]), \
        [L("Plaster", plast, .95), L("Brick", brick, .9), L("Stone", stone, .85), L("Wood", wood, .4), L("Wood_beam", beam+br, .5), L("Wood_blue", blue, .5), L("Gilt", gilt, .3, .8), L("Tile_wing", tile_w, .55), L("Tile", tile, .55), L("Wood_roof", rw, .7)]+[L(n, v, .35 if n.startswith("Wood") else .3, 0 if n.startswith("Wood") else .8) for n, v in layers.items()]

# ---------------------------------------------------------------- small gate shrine
@design(CH+"buildings/shrine_small")
def shrine_small():
    F = .48; ZC = 1.42; ZW = .80
    tile, rw, s = gable_roof(2.78, 2.30, 1.45, 3.50, .30, Y_GLAZE, pitch=.265, r=.066, OUT=.16)
    stone = [bx("plinth", -2.72, 2.72, 0, F-.08, -1.95, 1.85, "#b3afa5", .04), bx("edge", -2.78, 2.78, F-.10, F, -2.01, 1.91, MARBLE, .15),
             box("pj", [0, .19, 0], [.022, .38, 4.2], MARBLE_D, mode="seam", blend=.025, repeat=lin(6, 1, 1, .85))]
    stone += [bx(f"step{i}", -.95, .95, 0, F-.12*(i+1), 1.85+.27*i, 2.14+.27*i, [MARBLE, "#c4c1b8"][i % 2], .08) for i in range(3)]
    stone += [cyl(f"base{x}", [x, F+.07, ZC], .20, .16, MARBLE, round=.5) for x in (-1.93, -.78, .78, 1.93)]
    brick, mortar = [], MORTAR
    for sg in (-1, 1):
        a, b = sorted((sg*2.14, sg*2.54))
        def side(n, c=BRICK):
            return grp(n, [bx("w", a, b, F, 5.3, -1.80, 1.62, c), s["ell"]("uf", .11, c, mode="sub"), turn("ub", [s["ell"]("u", .11, c)], 180, mode="sub"),
                           box("bed", [(a+b)/2, 2.45, -.09], [b-a+.04, .022, 3.6], mortar, mode="seam", blend=.022, repeat=lin(1, 17, 1, 0, .23)),
                           box("head", [(a+b)/2, 2.45, -.09], [b-a+.04, 4.4, .022], mortar, mode="seam", blend=.018, repeat=lin(1, 1, 7, 0, 0, .50)),
                           cyl("vent", [(a+b)/2+sg*.2, 4.0, -.09], .22, .12, "#55584f", axis="x", mode="sub")])
        brick.append(side(f"side{sg}"))
        brick += [bx(f"head{sg}", a-.04, b+.04, 2.98, 3.20, 1.56, 1.72, "#7b7d7a", .1), bx(f"foot{sg}", a-.03, b+.03, F, F+.42, -1.83, 1.66, "#626564", .04)]
    brick += [n3.brickwork("back", -2.2, 2.2, F, 3.45, .30, z=-1.62, tone=False, ch=.2, bl=.4)]
    wood = [bx("front_wall", -2.18, 2.18, F, 3.12, ZW-.10, ZW+.02, LAC, .02), bx("door_hole", -.56, .56, F, 2.66, ZW-.5, ZW+.3, "#3a1712", mode="sub")]
    wood += [bx("inner", -.7, .7, F, 2.8, -.3, -.2, "#3a1712")] if False else []
    wood += [bx("jl", -.70, -.55, F, 2.80, ZW-.08, ZW+.09, LAC_D, .1), bx("jr", .55, .70, F, 2.80, ZW-.08, ZW+.09, LAC_D, .1), bx("dhead", -.70, .70, 2.64, 2.80, ZW-.08, ZW+.10, LAC_D, .1), bx("sill", -.60, .60, F-.02, F+.12, ZW-.09, ZW+.10, LAC_D, .15)]
    for x in (-1.93, -.78, .78, 1.93):
        wood.append(lathe(f"col{x}", [x, 1.95, ZC], [[.135, -1.45], [.14, -.6], [.12, 1.3]], LAC))
    wood += [bx("plate", -2.2, 2.2, 3.33, 3.45, ZC-.14, ZC+.14, LAC, .06), bx("tie", -2.2, 2.2, 3.05, 3.11, ZW-.02, ZC, LAC_D, .1) if False else bx("wplate", -2.2, 2.2, 3.08, 3.45, ZW-.10, ZW+.02, LAC_D)]
    lat = []
    for sg in (-1, 1):
        a, b = sorted((sg*.90, sg*1.90))
        wood += [bx(f"apron{sg}", a, b, F+.08, 1.28, ZW+.01, ZW+.07, LAC_D, .1), rect_ring(f"ap{sg}", a+.08, b-.08, F+.18, 1.16, .045, .05, ZW+.075, LAC, .1),
                 rect_ring(f"wf{sg}", a-.02, b+.02, 1.34, 2.74, .08, .12, ZW+.05, LAC, .1)]
        lat += [bx(f"paper{sg}", a+.02, b-.02, 1.38, 2.70, ZW+.005, ZW+.035, "#3f1d17"), fret(f"fr{sg}", a+.05, b-.05, 1.41, 2.67, .23, .18, .04, .05, ZW+.06, "#a8452f")]
    door = []
    for side_, sg in (("left", -1), ("right", 1)):
        a, b = sorted((sg*.004, sg*.556)); hx = sg*.556; d = bx("leaf", a, b, F+.10, 2.66, ZW-.04, ZW+.04, "#9a342a", .05)
        d2 = rect_ring("lat", a+.07, b-.07, 1.55, 2.50, .04, .03, ZW+.05, "#7a261d", 0)
        layers_ = [d, d2, fret("f", a+.09, b-.09, 1.57, 2.48, .2, .16, .032, .03, ZW+.048, "#7a261d"), rect_ring("low", a+.07, b-.07, F+.24, 1.38, .04, .03, ZW+.05, "#7a261d", 0), ball("knob", [sg*.09, 1.47, ZW+.05], [.09, .09, .07], GOLD)]
        door.append((f"Wood_{side_}", layers_, {"layers": [f"Wood_{side_}"], "joint": "hinge", "pivot": [r4(hx), F, ZW], "axis": [0, 1, 0]}))
    beam = [bx("beam", -2.16, 2.16, 2.96, 3.34, ZC-.09, ZC+.09, GRN, .03)]
    blue = [box("p", [0, 3.15, ZC], [.62, .26, .20], BLUE, round=.1, repeat=lin(3, 1, 1, 1.355)), box("bk", [0, 3.385, ZC+.13], [.15, .11, .30], BLUE, round=.15, repeat=lin(13, 1, 1, .34))]
    gilt = [box("g1", [0, 3.15, ZC], [.035, .34, .195], GOLD, repeat=lin(2, 1, 1, .74)), box("g2", [1.355, 3.15, ZC], [.74, .025, .21], GOLD, mirror="x"), box("g0", [0, 2.975, ZC], [4.3, .03, .20], GOLD), ball("fl", [0, 3.15, ZC+.10], [.16, .16, .05], GOLD),
            box("bkg", [0, 3.385, ZC+.285], [.10, .07, .03], GOLD, repeat=lin(13, 1, 1, .34))]
    br = []
    for x in (-1.93, -.78, .78, 1.93):
        for sg in (-1, 1):
            if abs(x+sg*.4) > 2.1: continue
            b_ = brace("b", 0, 0, 0, .72, "#3f7a62"); br.append(grp(f"br{x}{sg}", [b_], at=[x+sg*.11, 2.97, ZC], rotate=[0, 0 if sg > 0 else 180, 0]))
    ridge_ = []
    mats = {"Stone": M("marble"), "Brick": M("brick", hollow=True), "Wood": lum(hollow=True), "Wood_lattice": lum(), "Wood_beam": M("lumber", finish=["painted"]), "Wood_blue": M("lumber", finish=["painted"]), "Gilt": M("gold"), "Tile": M("roof_tile", finish=["glazed"], hollow=True), "Wood_roof": M("lumber", finish=["painted"])}
    parts = {}
    for i, (n_, k_, p_) in enumerate(door): mats[n_] = lum(); parts[n_.split("_")[1]] = p_
    about = ("Mass: a one-room shrine on a stone plinth with steps: grey brick gable walls run out to the front, four red columns carry a painted beam with bracket blocks, behind them a red wall with a double door and two lattice windows, under a curved gable roof of yellow glazed tile rows with horned ridge ends. Empty inside.")
    return about, tags("shrine", ["gate shrine", "small temple", "chinese temple", "earth god temple", "temple hall", "yellow roof house"], "ground", mats, parts=parts, setting=["temple", "town"]), \
        [L("Stone", stone, .8), L("Brick", brick, .9), L("Wood", wood, .4), L("Wood_lattice", lat, .5), L("Wood_beam", beam+br, .5), L("Wood_blue", blue, .5), L("Gilt", gilt, .3, .8), L("Tile", tile, .3), L("Wood_roof", rw, .7)]+[L(n_, k_, .35) for n_, k_, p_ in door]

# ---------------------------------------------------------------- covered walks
FL, CZ, YB, YE_, RH, RB = .36, .75, 2.66, 3.05, .78, 1.22   # floor, column half width, underside of the beam, eave, roof rise, roof half depth
def ry_(z): t = min(1, abs(z)/RB); return YE_+RH*(1-t)**1.5+.0
def disc_row(n, x, y, z, r, nx, p, c, cd, cl):
    rp = lin(nx, 1, 1, p, 0, 0)
    return grp(n, [cyl("disc", [x, y, z], r, .05, c, axis="z", round=.1, repeat=rp), cyl("field", [x, y, z+.028], r*.68, .02, cd, axis="z", mode="sub", repeat=rp), ball("boss", [x, y, z+.016], [r*.8, r*.8, .03], cl, repeat=rp)])
def walk_roof(x0, x1, gl=G_GLAZE, pitch=.25, n=4):
    """Two curved slopes along x from x0 to x1 (whole tile rows): tile shapes and wood shapes, ends flat."""
    c, cl, cd = gl; zs = [RB*i/n for i in range(n+1)]; nx = round((x1-x0)/pitch); p = (x1-x0)/nx; cx = (x0+x1)/2
    def seg(nm, za, zb, off, th, col, w, x=cx, lap=.02):
        ya, yb = ry_(za)+off, ry_(zb)+off; d = math.hypot(zb-za, yb-ya)
        return box(nm, R([x, (ya+yb)/2, (za+zb)/2]), R([w, th, d+lap]), col, rotate=[r4(math.degrees(math.atan2(ya-yb, zb-za))), 0, 0])
    half = [seg(f"pan{i}", zs[i], zs[i+1], -.035, .07, cd, x1-x0) for i in range(n)]
    x0r = x0+p/2
    def along(nm, za, zb, off, r, col, lap=0):
        ya, yb = ry_(za)+off, ry_(zb)+off; d = math.hypot(zb-za, yb-ya)
        return {"name": nm, "brush": "cylinder", "at": R([cx, (ya+yb)/2, (za+zb)/2]), "size": R([2*r, d+lap, 2*r]), "color": col, "round": .05, "blend": 0,
                "rotate": [r4(90+math.degrees(math.atan2(ya-yb, zb-za))), 0, 0], "repeat": lin(nx, 1, 1, p, 0, 0)}
    for i in range(n):
        half.append(along(f"tile{i}", zs[i], zs[i+1], .012, .06, c, .03))
        zc = zs[i+1]-.05; half.append(along(f"collar{i}", zc, zs[i+1]+.008, .012, .069, cl))
    half += [disc_row("disc", cx, ry_(RB)+.008, RB+.02, .078, nx, p, c, cd, cl)]
    half.append(box("drips", R([cx, ry_(RB)-.075, RB-.01]), [.14, .10, .04], c, round=.55, repeat=lin(nx-1, 1, 1, p, 0, 0)))
    wood = []
    for i in range(n): wood.append(seg(f"board{i}", zs[i], zs[i+1], -.095, .06, TIMB, x1-x0))
    for i in range(n): q = seg(f"raft{i}", zs[i], zs[i+1]-(.06 if i == n-1 else 0), -.15, .08, LAC, .075); q["repeat"] = lin(nx//2, 1, 1, 2*p); wood.append(q)
    ridge = [bx("rb", x0, x1, YE_+RH-.06, YE_+RH+.09, -.11, .11, c, .2), cyl("rr", [cx, YE_+RH+.12, 0], .085, x1-x0, cl, axis="x")]
    tile = [grp("front", half), turn("back", [grp("b", half)], 180) if abs(cx) < .01 else grp("back", [grp("b", [mz(q) for q in half])])]+ridge
    wood2 = [grp("wfront", wood), turn("wback", [grp("b", wood)], 180) if abs(cx) < .01 else grp("wback", [grp("b", [mz(q) for q in wood])])]
    return tile, wood2
def mz(q):
    """Mirror a shape across the plane z = 0 (turned about x for slopes, facing -z for discs)."""
    q = dict(q)
    if "children" in q:
        q["children"] = [mz(c) for c in q["children"]]
        if "at" in q: q["at"] = [q["at"][0], q["at"][1], -q["at"][2]]
        return q
    if "from" in q: q["from"] = [q["from"][0], q["from"][1], -q["from"][2]]; q["to"] = [q["to"][0], q["to"][1], -q["to"][2]]; return q
    q["at"] = [q["at"][0], q["at"][1], -q["at"][2]]
    if "rotate" in q: q["rotate"] = [-q["rotate"][0], q["rotate"][1], q["rotate"][2]]
    return q
def post(n, x, z, y0=FL, y1=3.0, r=.11):
    w = [lathe(n, [x, 0, z], [[r, y0+.06], [r*1.02, (y0+y1)/2], [r*.92, y1]], LAC)]
    s = [cyl(n+"_base", [x, y0+.05, z], r*1.45, .12, MARBLE, round=.5)]
    return w, s
def walk_side(x0, x1, z, cols=()):
    """One side of a walk along x from x0 to x1 at depth z: beam, painted band, hanging fret and bench rail. Layers as lists."""
    l_ = x1-x0; cx = (x0+x1)/2
    beam = [bx("beam", x0, x1, 2.82, 3.02, z-.07, z+.07, GRN), bx("top", x0, x1, 3.01, 3.08, z-.09, z+.09, "#2f5f4c")]
    blue = [bx("field", cx-l_*.22, cx+l_*.22, 2.85, 2.99, z-.08, z+.08, BLUE, .1)]
    gilt = [bx("line", x0, x1, 2.815, 2.84, z-.08, z+.08, GOLD), box("tick", [cx, 2.92, z], [.03, .18, .165], GOLD, repeat=lin(2, 1, 1, l_*.48)), ball("fl", [cx, 2.92, z+.075], [.11, .11, .04], GOLD), ball("flb", [cx, 2.92, z-.075], [.11, .11, .04], GOLD)]
    wood = [bx("rail", x0, x1, 2.62, 2.69, z-.035, z+.035, LAC, .1), bx("rail2", x0, x1, 2.78, 2.83, z-.05, z+.05, LAC, .1)]
    ns = max(2, round(l_/.3))
    wood.append(box("stile", [cx, 2.73, z], [.04, .12, .05], LAC, repeat=lin(ns-1, 1, 1, l_/ns)))
    wood += [bx("seat", x0, x1, FL+.44, FL+.52, z-.13, z+.13, "#a23a2c", .2), bx("low", x0, x1, FL+.12, FL+.18, z-.035, z+.035, LAC, .1), bx("hand", x0, x1, FL+.66, FL+.72, z-.045, z+.045, LAC, .2)]
    nb = max(3, round(l_/.19))
    wood += [box("bal", [cx, FL+.24, z], [.05, .46, .05], LAC, repeat=lin(nb-1, 1, 1, l_/nb)), box("upb", [cx, FL+.60, z], [.05, .18, .05], LAC, repeat=lin(max(2, nb//3), 1, 1, l_/max(3, nb//3+1)))]
    return wood, beam, blue, gilt
def deck(x0, x1, z0, z1):
    return [bx("base", x0, x1, 0, FL-.08, z0+.07, z1-.07, "#b3afa5", .02), bx("top", x0, x1, FL-.10, FL, z0, z1, MARBLE, .1)]
WALK_MATS = {"Stone": M("marble"), "Wood": lum(), "Wood_beam": M("lumber", finish=["painted"]), "Wood_blue": M("lumber", finish=["painted"]), "Gilt": M("gold"), "Tile": M("roof_tile", finish=["glazed"], hollow=True), "Wood_roof": lum()}
def walk_layers(stone, wood, beam, blue, gilt, tile, rw):
    return [L("Stone", stone, .7), L("Wood", wood, .35), L("Wood_beam", beam, .5), L("Wood_blue", blue, .5), L("Gilt", gilt, .3, .8), L("Tile", tile, .3), L("Wood_roof", rw, .5)]
def gather(parts, sides):
    for w, b, u, g in sides:
        parts[0].extend(w); parts[1].extend(b); parts[2].extend(u); parts[3].extend(g)

@design(CH+"garden/corridor_covered")
def corridor_covered():
    wood, beam, blue, gilt = [], [], [], []
    stone = deck(-1.5, 1.5, -1.0, 1.0)+[box("j", [0, .18, 0], [.02, .34, 1.9], MARBLE_D, mode="seam", blend=.025, repeat=lin(3, 1, 1, .75))]
    gather([wood, beam, blue, gilt], [walk_side(-1.5, 1.5, z) for z in (CZ, -CZ)])
    cw, cs_ = [], []
    for x in (-1.5, 1.5):
        for z in (-CZ, CZ):
            w, s = post(f"col{x}{z}", x, z); cw += w; cs_ += s
        wood.append(bx(f"cross{x}", x-.06, x+.06, 2.88, 3.02, -CZ, CZ, LAC, .1))
    for x, a in ((-1.39, 0), (1.39, 180)):
        for z in (-CZ, CZ): wood.append(grp(f"br{x}{z}", [brace("b", 0, 0, 0, .8, "#a23a2c")], at=[x, 2.63, z], rotate=[0, a, 0]))
    wood.append(clipx("cols", cw, -1.5, 1.5, LAC)); stone.append(clipx("bases", cs_, -1.5, 1.5, MARBLE))
    tile, rw = walk_roof(-1.5, 1.5)
    about = ("Mass: one bay of a covered walk, 3 m along x: a stone floor, four red columns cut in half at the ends so that bays set 3 m apart make whole ones, bench rails on both sides, painted beams with a hanging fret, and a curved two-slope roof of green glazed tile rows. Open ends, flat at x +-1.5.")
    return about, tags("corridor", ["covered walkway", "garden corridor", "gallery", "covered walk", "colonnade", "veranda"], "ground", WALK_MATS, setting=["garden", "palace", "temple"]), walk_layers(stone, wood, beam, blue, gilt, tile, rw)

@design(CH+"garden/corridor_corner")
def corridor_corner():
    Xa, Xb = -3.5, RB; O = (1.25, -1.25); E = -Xa
    tile, rw = walk_roof(Xa, RB, pitch=.25)
    q = 10/math.sqrt(2)
    def diag(c, sg): return box("mitre", [-q, 3.5, -q*sg], [20, 6, 20], c, rotate=[0, 45, 0], mode="intersect")
    def arms(n, shapes, c): return [grp(n+"_a", [grp("s", shapes), diag(c, 1)]), grp(n+"_bm", [turn("b", [grp("s", [grp("s2", shapes), diag(c, -1)])], 90)])]
    tl = arms("tile", tile, TILE)
    hip = [spl("hip", [(-t, ry_(t)+.05, -t*-1 if False else t, .09) for t in (0, .3, .6, .9, RB)], G_GLAZE[1])]
    hip_o = spl("hip_out", [(r4(t), r4(ry_(t)+.07), r4(-t), .10) for t in (0, .3, .6, .9, RB)], G_GLAZE[1])
    hip_i = spl("hip_in", [(r4(-t), r4(ry_(t)+.05), r4(t), .08) for t in (0, .3, .6, .9, RB)], G_GLAZE[1])
    tl += [hip_o, hip_i, ball("knob", [0, YE_+RH+.2, 0], [.28, .26, .28], G_GLAZE[0]), ball("knob2", [0, YE_+RH+.36, 0], [.13, .16, .13], G_GLAZE[1]),
           spl("horn", [(RB, ry_(RB)+.08, -RB, .09), (RB+.07, ry_(RB)+.24, -RB-.07, .06), (RB+.05, ry_(RB)+.36, -RB-.05, .03)], G_GLAZE[0])]
    wd = arms("wood", rw, TIMB)
    stone = [*deck(Xa, 1.0, -1.0, 1.0), bx("base_b", -.93, .93, 0, FL-.08, .9, E, "#b3afa5"), bx("top_b", -1.0, 1.0, FL-.10, FL, .9, E, MARBLE, .1)]
    wood, beam, blue, gilt = [], [], [], []
    gather([wood, beam, blue, gilt], [walk_side(Xa, CZ, -CZ), walk_side(Xa, -CZ, CZ)])
    side = [walk_side(Xa, CZ, CZ), walk_side(Xa, -CZ, -CZ)]
    for i, (w, b, u, g) in enumerate(side):
        for tgt, src in ((wood, w), (beam, b), (blue, u), (gilt, g)): tgt.append(turn(f"arm{i}", [grp("g", src)], 90))
    cw, cs_ = [], []
    for n, x, z in (("e1", Xa, -CZ), ("e2", Xa, CZ), ("e3", -CZ, E), ("e4", CZ, E), ("out", CZ, -CZ), ("in", -CZ, CZ), ("m1", -CZ, -CZ), ("m2", CZ, CZ)):
        w, s = post(n, x, z); cw += w; cs_ += s
    keep = lambda nm, k, c: grp(nm, [grp("all", k), bx("cut", Xa, 3, -1, 9, -3, E, c, mode="intersect")])
    wood.append(keep("cols", cw, LAC)); stone.append(keep("bases", cs_, MARBLE))
    wood += [bx("cross_a", Xa, Xa+.06, 2.88, 3.02, -CZ, CZ, LAC), bx("cross_b", -CZ, CZ, 2.88, 3.02, E-.06, E, LAC)]
    def shift(k): return [grp("piece", k, at=[O[0], 0, O[1]])]
    about = ("Mass: the corner of the covered walk: the same floor, columns, bench rails, painted beams and green tile roof turning a right angle, the two roof runs mitred along a hip with a knob at the crossing. Open flat ends to -x and +z that butt against corridor_covered.")
    return about, tags("corridor", ["covered walkway corner", "garden corridor corner", "gallery corner", "covered walk", "l shaped corridor"], "ground", WALK_MATS, setting=["garden", "palace", "temple"]), \
        walk_layers(*[shift(k) for k in (stone, wood, beam, blue, gilt, tl, wd)])

# ================================================================ PART 2
def poly(n, at, r, h, c, pts=8, **k): return S("polygon", n, R(at), R([2*r, h, 2*r]), c, points=pts, **k)
def mpost(n, x, y, z, h=1.0, **k):
    """Marble baluster post standing at (x, y, z) with a ringed bud cap. k: repeat etc."""
    return [box(n+"s", R([x, y+h*.45, z]), [.18, R([h*.9])[0], .18], MARBLE, round=.12, **k), cyl(n+"n", R([x, y+h*.93, z]), .10, .07, ML, round=.4, **k),
            ball(n+"b", R([x, y+h*1.07, z]), [.19, .25, .19], MARBLE, **k), cyl(n+"r", R([x, y+h*1.04, z]), .10, .035, ML, round=.5, **k)]
def mrun(n, x0, x1, y, z, nb, posts=True):
    """Level marble balustrade along x in nb bays: posts, curb, pierced panel, vase strut and rail, each one repeated shape."""
    l_ = (x1-x0)/nb; cx = (x0+x1)/2; rb = lin(nb, 1, 1, l_); rp = lin(nb+1, 1, 1, l_)
    k = [bx("curb", x0, x1, y-.02, y+.10, z-.11, z+.11, ML, .15),
         box("slab", R([cx, y+.28, z]), R([l_-.1, .38, .09]), MARBLE, repeat=rb), box("panel", R([cx, y+.28, z]), R([l_-.34, .22, .13]), ML, round=.12, repeat=rb),
         bx("rail", x0, x1, y+.72, y+.84, z-.065, z+.065, MARBLE, .45), box("strut", R([cx, y+.59, z]), [.11, .28, .09], MARBLE, repeat=rb), ball("belly", R([cx, y+.57, z]), [.22, .14, .12], ML, repeat=rb),
         box("cloud", R([cx, y+.69, z]), [.44, .11, .08], ML, round=.8, repeat=rp)]
    if posts: k += mpost("p", cx, y, z, 1.0, repeat=rp)
    return grp(n, k)
def mslope(n, xa, ya, xb, yb, z=0):
    """One sloping bay of balustrade from the foot (xa, ya) to (xb, yb), posts apart."""
    h = xb-xa; d = yb-ya; ln = math.hypot(h, d); a = r4(math.degrees(math.atan2(d, h))); mx, my = (xa+xb)/2, (ya+yb)/2
    def sb(nm, off, ht, dp, c, l=None, **k): return box(nm, R([mx, my+off, z]), R([l or ln, ht*cos(a), dp]), c, rotate=[0, 0, a], **k)
    return grp(n, [sb("curb", .03, .13, .22, ML), sb("slab", .28, .38, .09, MARBLE), sb("panel", .28, .22, .13, ML, max(.2, ln-.34), round=.12), sb("rail", .78, .12, .13, MARBLE, round=.4),
                   box("strut", R([mx, my+.58, z]), [.11, .30, .09], MARBLE), ball("belly", R([mx, my+.56, z]), [.22, .14, .12], ML)])
def turnz(n, X, kids):
    """Lay a run made along local x onto a line along z at x = X: local x = -z."""
    return grp(n, kids, at=[X, 0, 0], rotate=[0, 90, 0])

def mtags(is_, aka, **k): return tags(is_, aka, "ground", k.pop("layers", {"Marble": M("marble", finish=["carved"])}), setting=k.pop("setting", ["garden", "palace", "temple"]), **k)

@design(CH+"garden/corridor_stairs")
def corridor_stairs():
    stone, wood, beam, blue, gilt, tile, rw = [], [], [], [], [], [], []
    secs = [(-3.0, -1.0, 0.0), (-1.0, 1.0, .6), (1.0, 3.0, 1.2)]
    for i, (a, b, dy) in enumerate(secs):
        stone += deck(a, b, -1.0, 1.0) if i == 0 else [bx(f"base{i}", a, b, 0, FL+dy-.08, -.93, .93, "#b3afa5"), bx(f"top{i}", a, b, FL+dy-.10, FL+dy, -1.0, 1.0, MARBLE, .1)]
        if i < 2:
            for j in range(3): stone.append(bx(f"step{i}{j}", b-.78+.26*j, b, FL+dy-.02, FL+dy+.2*(j+1), -.70, .70, [MARBLE, "#c4c1b8"][j % 2], .05))
        sw, sb_, su, sg = [], [], [], []
        gather([sw, sb_, su, sg], [walk_side(a, b, z) for z in (CZ, -CZ)])
        for tgt, src in ((wood, sw), (beam, sb_), (blue, su), (gilt, sg)): tgt.append(grp(f"sec{i}", src, at=[0, dy, 0]))
        t, w = walk_roof(a, b)
        tile.append(grp(f"roof{i}", t, at=[0, dy, 0])); rw.append(grp(f"rw{i}", w, at=[0, dy, 0]))
        tile.append(grp(f"ends{i}", [ridge_end("e", x-sg_*.13, YE_+RH+.02, 0, G_GLAZE[0], G_GLAZE[1], .7) if sg_ > 0 else turn("w", [ridge_end("e", -x-.13, YE_+RH+.02, 0, G_GLAZE[0], G_GLAZE[1], .7)], 180) for x, sg_ in ((b, 1), (a, -1)) if (i == 2 and sg_ > 0) or (sg_ < 0 and i > 0)], at=[0, dy, 0])) if i else None
    cw, cs_ = [], []
    for x, f, top in ((-3.0, 0, 3.0), (-1.0, 0, 3.6), (1.0, .6, 4.2), (3.0, 1.2, 4.2)):
        for z in (-CZ, CZ):
            w, s = post(f"col{x}{z}", x, z, FL+f, top); cw += w; cs_ += s
        wood.append(bx(f"cross{x}", x-.06, x+.06, top-.14, top, -CZ, CZ, LAC, .1))
    for x, dy in ((-1.0, .6), (1.0, 1.2)):
        for z in (-CZ, CZ): wood.append(bx(f"gbar{x}{z}", x-.04, x+.04, 2.62+dy-.6, 3.08+dy, z-.07, z+.07, LAC_D, .1))
        wood.append(bx(f"gable{x}", x-.02, x+.04, 3.0+dy-.6, 3.08+dy, -CZ, CZ, LAC_D))
    for x, a_, dy in ((-2.89, 0, 0), (2.89, 180, 1.2)):
        for z in (-CZ, CZ): wood.append(grp(f"br{x}{z}", [brace("b", 0, 0, 0, .8, "#a23a2c")], at=[x, 2.63+dy, z], rotate=[0, a_, 0]))
    wood.append(clipx("cols", cw, -3.0, 3.0, LAC)); stone.append(clipx("bases", cs_, -3.0, 3.0, MARBLE))
    stone.append(box("j", [0, .18, 0], [.02, .34, 1.9], MARBLE_D, mode="seam", blend=.025, repeat=lin(7, 1, 1, .75)))
    about = ("Mass: a covered stair walk 6 m along x climbing 1.2 m in three level bays joined by short flights of steps, the green tile roof stepping up with each bay. Same floor, columns, bench rails, beams and roof section as corridor_covered: the low end fits it at floor level, the high end 1.2 m up. Open flat ends.")
    return about, tags("corridor", ["covered stairway", "climbing corridor", "stepped walkway", "covered stairs", "garden gallery"], "ground", WALK_MATS, setting=["garden", "palace", "temple"]), walk_layers(stone, wood, beam, blue, gilt, tile, rw)

@design(CH+"garden/pavilion_square_chinese")
def pavilion_square_chinese():
    F = .62; P = 1.35
    stone = [bx("slab", -1.95, 1.95, .38, F, -1.95, 1.95, MARBLE, .05), bx("under", -1.82, 1.82, .24, .40, -1.82, 1.82, "#b3afa5", .04), bx("lip", -2.0, 2.0, F-.09, F-.02, -2.0, 2.0, ML, .2),
             box("foot", [1.6, .14, 1.6], [.42, .28, .42], "#b3afa5", round=.12, mirror="xz"), box("footb", [1.6, .03, 1.6], [.5, .07, .5], MARBLE, round=.2, mirror="xz"), box("mid", [0, .14, 0], [1.6, .28, 1.6], GRAN_D),
             box("pj", [0, F, 0], [.018, .05, 4.2], MARBLE_D, mode="seam", blend=.02, repeat=lin(5, 1, 1, .78)), box("pj2", [0, F, 0], [4.2, .05, .018], MARBLE_D, mode="seam", blend=.02, repeat=lin(1, 1, 5, 0, 0, .78)),
             bx("step", -.7, .7, 0, .42, 1.93, 2.22, MARBLE, .06), bx("step2", -.75, .75, 0, .21, 2.2, 2.5, "#c4c1b8", .08)]
    stone += [cyl(f"base{x}{z}", [x*P, F+.06, z*P], .22, .16, MARBLE, round=.5) for x in (-1, 1) for z in (-1, 1)]
    wood = [lathe(f"col{x}{z}", [x*P, 0, z*P], [[.14, F+.08], [.142, 1.9], [.125, 3.42]], LAC) for x in (-1, 1) for z in (-1, 1)]
    def side(gap):
        k = []
        spans = [(-P, -.62), (.62, P)] if gap else [(-P, P)]
        for i, (a, b) in enumerate(spans):
            n = max(3, round((b-a)/.2)); cx = (a+b)/2
            k += [bx(f"seat{i}", a, b, F+.40, F+.49, -.20, .16, "#a23a2c", .2), bx(f"low{i}", a, b, F+.10, F+.17, -.05, .03, LAC, .1),
                  box(f"leg{i}", R([cx, F+.22, -.01]), [.06, .42, .06], LAC, repeat=lin(n-1, 1, 1, (b-a)/n)),
                  box(f"back{i}", R([cx, F+.70, .25]), [.05, .50, .05], LAC, rotate=[27, 0, 0])] if False else []
            k += [bx(f"seat{i}", a, b, F+.40, F+.49, -.20, .18, "#a23a2c", .2), bx(f"low{i}", a, b, F+.10, F+.17, -.05, .03, LAC, .1),
                  box(f"leg{i}", R([cx, F+.21, -.01]), [.06, .42, .06], LAC, repeat=lin(n-1, 1, 1, (b-a)/n)),
                  grp(f"back{i}", [box("bal", [0, 0, 0], [.05, .52, .05], LAC, rotate=[27, 0, 0])], at=R([cx, F+.70, .24]), repeat=lin(n+1, 1, 1, (b-a)/n)),
                  bx(f"hand{i}", a-.03, b+.03, F+.90, F+.99, .31, .43, "#a23a2c", .3)]
        if gap: k += [bx(f"end{x}", x-.06, x+.06, F, F+1.0, -.07, .09, LAC, .2) for x in (-.62, .62)]
        return k
    wood += [turn(f"side{a}", [grp("s", side(a == 0), at=[0, 0, P])], a) for a in (0, 90, 180, 270)]
    beam, blue, gilt, br = [], [], [], []
    for a in (0, 90, 180, 270):
        beam.append(turn(f"b{a}", [bx("beam", -P, P, 3.10, 3.38, P-.08, P+.08, GRN), bx("plate", -P-.15, P+.15, 3.38, 3.47, P-.13, P+.13, "#2f5f4c")], a))
        blue.append(turn(f"u{a}", [bx("f", -.55, .55, 3.14, 3.34, P-.092, P+.092, BLUE, .15), box("bk", [0, 3.425, P+.15], [.13, .09, .14], BLUE, repeat=lin(9, 1, 1, .34))], a))
        gilt.append(turn(f"g{a}", [bx("lo", -P, P, 3.09, 3.12, P-.095, P+.095, GOLD), box("t", [0, 3.24, P], [.035, .28, .19], GOLD, repeat=lin(2, 1, 1, 1.2)), ball("fl", [0, 3.24, P+.09], [.15, .15, .05], GOLD)], a))
        br.append(turn(f"w{a}", [bx("rail", -P, P, 2.88, 2.94, P-.035, P+.035, LAC, .1), box("st", [0, 3.01, P], [.045, .16, .05], LAC, repeat=lin(7, 1, 1, .33)),
                                 grp("l", [brace("b", 0, 0, 0, .8, "#3f7a62")], at=[-P+.11, 2.89, P]), grp("r", [brace("b", 0, 0, 0, .8, "#3f7a62")], at=[P-.11, 2.89, P], rotate=[0, 180, 0])], a))
    B, H, YE, LIFT = 2.45, 1.55, 3.38, .42
    s = xroof(B, B, H, YE, LIFT, GREY, pitch=.29, r=.068, hip=True, OUT=.16); ys = s["ys"]
    tile = [turn(f"r{a}", [grp("g", s["tile"])], a) for a in (0, 90, 180, 270)]; rw = [turn(f"w{a}", [grp("g", s["wood"])], a) for a in (0, 90, 180, 270)]
    ts = [.14, .5, .9, 1.35, 1.8, 2.15, B-.02]
    hp = [(t, ys(t, t)+.07, t) for t in ts]; tip = hp[-1]
    hip = [spl("hip", [(r4(x), r4(y), r4(z), .10) for x, y, z in hp], TILE), spl("hip_top", [(r4(x), r4(y+.10), r4(z), .052) for x, y, z in hp], TILE_L),
           spl("horn", [(r4(B-.08), r4(tip[1]+.02), r4(B-.08), .095), (r4(B+.08), r4(tip[1]+.16), r4(B+.08), .065), (r4(B+.07), r4(tip[1]+.34), r4(B+.07), .032)], TILE)]
    tile += [turn(f"h{a}", [grp("g", hip)], a) for a in (0, 90, 180, 270)]
    ya = ys(0, 0)
    tile += [lathe("finial", [0, 0, 0], [[.34, ya-.08], [.36, ya+.04], [.20, ya+.10], [.14, ya+.18], [.22, ya+.24], [.12, ya+.31], [.09, ya+.36], [.17, ya+.42], [.21, ya+.52], [.17, ya+.62], [.07, ya+.68], [0, ya+.71]], "#6c7072")]
    about = ("Mass: a square pavilion on a footed stone platform with two steps: four red columns, bench seats with leaning back rails on all sides (open in the front), painted beams with bracket blocks and pierced corner braces, and a four-slope roof of grey tile rows with upturned corners, hip ridges and a knob finial.")
    return about, tags("pavilion", ["square pavilion", "chinese pavilion", "gazebo", "garden pavilion", "kiosk", "tea pavilion"], "ground", {**WALK_MATS, "Tile": M("roof_tile", hollow=True)}, setting=["garden", "palace", "temple"]), walk_layers(stone, wood, beam+br, blue, gilt, tile, rw)

# ---------------------------------------------------------------- bridges
def arch_bridge(L2, ye, yc, W2, arches, posts):
    """Humped stone bridge along x, half length L2, deck a circle arc from height ye at the posts' end to yc in the middle. arches: (x, spring height, radius)."""
    xe = posts[-1]; Rd = (xe*xe+(yc-ye)**2)/(2*(yc-ye)); cy = yc-Rd
    y = lambda x: cy+math.sqrt(Rd*Rd-x*x)
    def arc(n, r, d, c, **k): return cyl(n, [0, cy, 0], r, d, c, axis="z", **k)
    def holes(c, grow=0, d=8):
        out = []
        for i, (x, ys_, r) in enumerate(arches):
            out += [cyl(f"h{i}", [x, ys_, 0], r+grow, d, c, axis="z"), bx(f"hl{i}", x-r-grow, x+r+grow, -.5, ys_, -d/2, d/2, c)]
        return out
    ST, SD = "#b9b4a8", "#8f8b80"
    body = [arc("hump", Rd-.14, 2*W2, ST), bx("clip", -L2, L2, 0, 9, -3, 3, ST, mode="intersect"),
            box("beds", [0, yc/2, 0], [2*L2+.2, .024, 2*W2+.02], SD, mode="seam", blend=.03, repeat=lin(1, int(yc/.32)+1, 1, 0, .32, 0)),
            box("heads", [0, yc/2, 0], [.024, yc+1, 2*W2+.02], SD, mode="seam", blend=.024, repeat=lin(int(2*L2/.75)+1, 1, 1, .75)),
            grp("holes", holes(SD), mode="sub")]
    ring = []
    for i, (x, ys_, r) in enumerate(arches):
        t = .26+r*.05
        v = [cyl("o", [0, ys_, 0], r+t, 2*W2+.14, MARBLE, axis="z"), bx("legs", -r-t, r+t, 0, ys_, -W2-.07, W2+.07, MARBLE),
             cyl("i", [0, ys_, 0], r, 9, ML, axis="z", mode="sub"), bx("il", -r, r, -.5, ys_, -3, 3, ML, mode="sub")]
        nv = max(9, round(math.pi*(r+t/2)/.34)); 
        for j in range(nv+1):
            a = 180*j/nv
            v.append(box(f"j{j}", R([(r+t/2)*cos(a), ys_+(r+t/2)*sin(a), 0]), [r4(t+.05), .022, 2*W2+.3], SD, rotate=[0, 0, r4(a)], mode="seam", blend=.03))
        v.append(bx("floor", -9, 9, -3, 0, -4, 4, MARBLE, mode="sub"))
        ring.append(grp(f"ring{i}", v, at=[x, 0, 0]))
    course = grp("course", [grp("band", [arc("o", Rd-.02, 2*W2+.16, ML), arc("i", Rd-.20, 9, ML, mode="sub")]), bx("c", -L2, L2, max(0, y(xe)-.6), 9, -3, 3, ML, mode="intersect")])
    # steps: level treads following the arc
    steps = []; tw = .34; m = int(L2/tw)
    for i in range(m+1):
        x0, x1 = i*tw, min(L2, (i+1)*tw); top = y(min(xe+.3, (x0+x1)/2)) if x0 < xe else max(.12, y(xe)-.14*(i-int(xe/tw)))
        if x1-x0 < .05: continue
        for sg in (1, -1):
            a, b = sorted((sg*x0, sg*x1))
            steps.append(bx(f"s{i}{sg}", a, b, max(0, top-.34), top, -W2+.02, W2-.02, [MARBLE, "#cbc8be"][i % 2], .03))
    rails = []
    for z in (-W2+.04, W2-.04):
        for i, (a, b) in enumerate(zip(posts, posts[1:])):
            for sg in (1, -1):
                k = mslope(f"sp{i}", a, y(a), b, y(b))
                rails.append(grp(f"m{i}{z}{sg}", [k], at=[0, 0, z], rotate=[0, 0 if sg > 0 else 180, 0]))
        rails.append(grp(f"mid{z}", [mslope("sp", -posts[0], y(posts[0]), posts[0], y(posts[0]))], at=[0, 0, z]))
        for i, x in enumerate(posts):
            for sg in (1, -1): rails += mpost(f"p{i}{z}{sg}", sg*x, y(x)-.03, z, 1.05)
        for sg in (1, -1):
            x = sg*(xe+.30)
            rails += [cyl(f"drum{z}{sg}", [x, y(xe)+.12, z], .30, .16, MARBLE, axis="z", round=.2), cyl(f"boss{z}{sg}", [x, y(xe)+.12, z], .15, .20, ML, axis="z", round=.3),
                      bx(f"dfoot{z}{sg}", x-.3, x+.3, max(0, y(xe)-.5), y(xe)-.08, z-.1, z+.1, MARBLE, .15)]
    return body, ring+[course], steps, rails

@design(CH+"bridges/bridge_moon_marble")
def bridge_moon_marble():
    body, ring, steps, rails = arch_bridge(5.0, .95, 3.35, 1.35, [(0, .50, 2.15)], [.45, 1.35, 2.25, 3.15, 4.1])
    about = ("Mass: a high humped bridge of dressed stone 10 m long with one great round arch of jointed marble voussoirs, a moulded deck course, stone steps climbing both sides and a marble balustrade with bud-capped posts, pierced panels and drum stones at the four ends.")
    return about, mtags("bridge", ["moon bridge", "marble bridge", "arched bridge", "stone bridge", "chinese bridge", "humpback bridge"], layers={"Stone": M("limestone"), "Marble": M("marble", finish=["carved"])}), [L("Stone", body, .85), L("Marble", ring+steps+rails, .5)]

@design(CH+"bridges/bridge_three_arches")
def bridge_three_arches():
    body, ring, steps, rails = arch_bridge(7.6, .95, 3.15, 1.45, [(0, .65, 1.75), (3.95, .30, 1.05), (-3.95, .30, 1.05)], [.5, 1.6, 2.7, 3.8, 4.9, 6.0, 6.95])
    about = ("Mass: a long gently humped stone bridge 15 m with a wide middle arch and a smaller one either side, ringed with jointed marble voussoirs, a moulded deck course, low steps and a marble balustrade with bud-capped posts, pierced panels and drum stones at the ends.")
    return about, mtags("bridge", ["three arch bridge", "marble bridge", "arched bridge", "stone bridge", "palace bridge", "long bridge"], layers={"Stone": M("limestone"), "Marble": M("marble", finish=["carved"])}), [L("Stone", body, .85), L("Marble", ring+steps+rails, .5)]

@design(CH+"bridges/bridge_zigzag")
def bridge_zigzag():
    Y = .72
    deck_, piles, rails = [], [], []
    for i, (x0, x1, z0, z1) in enumerate(((-4.0, .8, -1.55, .0), (-.8, 4.0, -.001, 1.55))):
        deck_ += [bx(f"d{i}", x0, x1, Y-.16, Y, z0, z1, MARBLE, .06), bx(f"e{i}", x0+.07, x1-.07, Y-.30, Y-.15, z0+.09, z1-.09, "#b3afa5", .03)]
        deck_.append(box(f"j{i}", R([(x0+x1)/2, Y, (z0+z1)/2]), R([.018, .05, z1-z0-.3]), MARBLE_D, mode="seam", blend=.02, repeat=lin(7, 1, 1, .62)))
        cz = (z0+z1)/2
        for x in (x0+.45, (x0+x1)/2, x1-.45):
            piles += [bx(f"pile{i}{x}", x-.16, x+.16, 0, Y-.34, cz-.52, cz+.52, "#99958a", .12), bx(f"cap{i}{x}", x-.24, x+.24, Y-.42, Y-.29, cz-.66, cz+.66, "#b3afa5", .15), bx(f"pf{i}{x}", x-.23, x+.23, 0, .12, cz-.60, cz+.60, "#99958a", .2)]
    rails += [mrun("as", -3.88, .68, Y, -1.43, 4), mrun("an", -3.88, -.80, Y, -.12, 3), turnz("ae", .68, [mrun("r", .12-.0, 1.43, Y, 0, 1)]),
              mrun("bn", -.68, 3.88, Y, 1.43, 4), mrun("bs", .80, 3.88, Y, .12, 3), turnz("bw", -.68, [mrun("r", -1.43, -.12, Y, 0, 1)])]
    about = ("Mass: a low zigzag garden bridge 8 m long: two flat marble decks offset sideways by their own width, on square stone piers with caps, edged by a low marble balustrade with bud-capped posts that turns the corners of the zigzag. Open at both ends.")
    return about, mtags("bridge", ["zigzag bridge", "garden bridge", "nine turn bridge", "flat stone bridge", "pond walkway"], layers={"Stone": M("limestone"), "Marble": M("marble", finish=["carved"])}), [L("Stone", piles, .85), L("Marble", deck_+rails, .5)]

# ---------------------------------------------------------------- terraces and stairs
@design(CH+"temple/terrace_marble")
def terrace_marble():
    H = 1.40; X, Z = 6.0, 3.9
    b = [bx("plinth", -X, X, 0, .26, -Z, Z, MARBLE, .03), bx("plinth2", -X+.10, X-.10, .25, .40, -Z+.10, Z-.10, ML, .15), bx("waist", -X+.26, X-.26, .38, 1.02, -Z+.26, Z-.26, "#c6c3b9"),
         bx("corn", -X+.10, X-.10, 1.0, 1.14, -Z+.10, Z-.10, ML, .15), bx("top", -X, X, 1.12, H, -Z, Z, MARBLE, .05),
         box("pan", [0, .70, 0], [.78, .38, 2*Z-.46], ML, round=.1, repeat=lin(11, 1, 1, 1.0)), box("pans", [0, .70, 0], [2*X-.46, .38, .78], ML, round=.1, repeat=lin(1, 1, 7, 0, 0, 1.0)),
         box("jx", [0, H, 0], [.022, .06, 2*Z-.6], MARBLE_D, mode="seam", blend=.025, repeat=lin(11, 1, 1, 1.0)), box("jz", [0, H, 0], [2*X-.6, .06, .022], MARBLE_D, mode="seam", blend=.025, repeat=lin(1, 1, 7, 0, 0, 1.0))]
    n = 7; tr = .34; rise = H/n
    for i in range(n-1):
        b.append(bx(f"st{i}", -1.55, 1.55, 0, H-rise*(i+1), Z+tr*i-.02, Z+tr*(i+1), [MARBLE, "#c9c6bc"][i % 2], .06))
    ln = tr*(n-1)+.3; a = math.degrees(math.atan2(H-.14, ln-.1))
    for sx in (-1.72, 1.72):
        b.append(grp(f"string{sx}", [box("s", R([sx, H/2+.05, Z+ln/2]), R([.34, .34, math.hypot(ln, H)+.5]), ML, rotate=[r4(a), 0, 0]),
                                     bx("keep", sx-.3, sx+.3, 0, H, Z-.05, Z+ln, ML, mode="intersect")]))
        b.append(bx(f"sfill{sx}", sx-.14, sx+.14, 0, .2, Z, Z+ln, MARBLE, .1))
        b.append(grp(f"wedge{sx}", [bx("w", sx-.13, sx+.13, 0, H-.1, Z-.05, Z+ln-.1, "#c6c3b9"), box("cut", R([sx, H/2+.05+1.55*cos(a), Z+ln/2+1.55*sin(a)]), [1, 3, 8], "#c6c3b9", rotate=[r4(a), 0, 0], mode="sub")]))
    ex, ez = X-.18, Z-.18
    r = [mrun("back", -ex, ex, H, -ez, 9), turnz("east", ex, [mrun("r", -ez, ez, H, 0, 6)]), turnz("west", -ex, [mrun("r", -ez, ez, H, 0, 6)]),
         mrun("fw", -ex, -1.72, H, ez, 3), mrun("fe", 1.72, ex, H, ez, 3)]
    zs = [ez, Z+1.05, Z+ln-.12]; ys_ = [H, H-(Z+1.05-Z)*(H-.14)/(ln-.1)+.06, .22]
    for sx in (-1.72, 1.72):
        for i in (0, 1):
            r.append(turnz(f"sr{sx}{i}", sx, [mslope("s", -zs[i+1], ys_[i+1]-.03, -zs[i], ys_[i]-.03)]))
        for i in (1, 2): r += mpost(f"sp{sx}{i}", sx, ys_[i]-.12, zs[i], 1.05)
    about = ("Mass: a marble terrace 12 by 8 m and 1.4 m high with a moulded sumeru base (plinth, panelled waist, cornice), paved top, a broad front stair between sloping strings, and a balustrade of bud-capped posts and pierced panels all round the top and down the stair.")
    return about, mtags("terrace", ["marble terrace", "temple platform", "raised platform", "palace terrace", "podium", "altar base"]), [L("Marble", [grp("t", b+r, at=[0, 0, -1.0])], .5)]

@design(CH+"temple/terrace_round")
def terrace_round():
    b, r = [], []
    def drum(n, R0, y0, h):
        prof = [[R0, 0], [R0, .2*h], [R0-.08, .24*h], [R0-.08, .32*h], [R0-.22, .37*h], [R0-.22, .70*h], [R0-.08, .75*h], [R0-.08, .83*h], [R0, .86*h], [R0, h]]
        return [lathe(n, [0, y0, 0], prof, MARBLE),
                box(n+"panel", [0, y0+.535*h, 0], [.62, h*.20, .08], ML, round=.15, repeat=rad(int(2*math.pi*R0/.95), R0-.22))]
    R1, R2_, H1, H2 = 5.0, 3.6, .95, .95
    b += drum("low", R1, 0, H1)+drum("up", R2_, H1-.02, H2)
    Y2 = H1+H2-.02
    for n_, R0, y in (("l", R1, H1), ("u", R2_, Y2)):
        b += [grp(f"ring{n_}{i}", [cyl("o", [0, 0, 0], R0*f, .06, MARBLE_D), cyl("i", [0, 0, 0], R0*f-.022, .2, MARBLE_D, mode="sub")], at=[0, y, 0], mode="seam", blend=.025) for i, f in enumerate((.3, .55) if n_ == "u" else (.86,))]
    b.append(box("spokes", [0, Y2, 0], [.022, .06, R2_*.55], MARBLE_D, mode="seam", blend=.025, repeat=rad(12, R2_*.55)))
    for n_, R0, y, m in (("low", R1-.2, H1, 26), ("up", R2_-.2, Y2, 18)):
        st = 2*math.pi/m; ch = 2*R0*math.sin(st/2); rm = R0*math.cos(st/2)
        posts = [q for i in range(m) for q in mpost(f"p{i}", R0*math.sin(st*(i+.5)), y-.02, R0*math.cos(st*(i+.5)), .95)]
        spans = []
        for i in range(m):
            a = 360*i/m
            spans.append(turn(f"s{i}", [bx("curb", -ch/2, ch/2, y-.02, y+.09, rm-.10, rm+.10, ML), bx("slab", -ch/2, ch/2, y+.08, y+.46, rm-.045, rm+.045, MARBLE), bx("panel", -ch/2+.2, ch/2-.2, y+.17, y+.37, rm-.065, rm+.065, ML, .12),
                                        bx("rail", -ch/2, ch/2, y+.68, y+.80, rm-.065, rm+.065, MARBLE, .4), bx("strut", -.07, .07, y+.44, y+.70, rm-.045, rm+.045, MARBLE), ball("belly", R([0, y+.54, rm]), [.22, .14, .12], ML)], a))
        hw = R0*math.sin(st*2.5)-.1
        r.append(grp(n_, posts+spans+[bx("gap", -hw, hw, y-.5, y+2, 0, R0+1, MARBLE, mode="sub")]))
    stairs = []
    hw1 = (R1-.2)*math.sin(2*math.pi/26*2.5)-.28; hw2 = (R2_-.2)*math.sin(2*math.pi/18*2.5)-.28; hw_ = min(hw1, hw2)
    zl = math.sqrt(R1*R1-hw_*hw_); 
    for i in range(4):
        stairs.append(bx(f"a{i}", -hw_, hw_, 0, H1-.19*(i+1), R1-.3, R1+.30*(i+1), [MARBLE, "#c9c6bc"][i % 2], .06))
        stairs.append(bx(f"b{i}", -hw_, hw_, H1-.05, Y2-.19*(i+1), R2_-.3, R2_+.28*(i+1), [MARBLE, "#c9c6bc"][i % 2], .06))
    for sx in (-hw_-.12, hw_+.12):
        for n_, z0, z1, y0, y1 in (("a", R1-.1, R1+1.3, H1, 0), ("b", R2_-.1, R2_+1.2, Y2, H1)):
            a = math.degrees(math.atan2(y0-y1, z1-z0))
            stairs.append(grp(f"str{n_}{sx}", [box("s", R([sx, (y0+y1)/2-.02, (z0+z1)/2]), R([.24, .34, math.hypot(z1-z0, y0-y1)+.4]), ML, rotate=[r4(a), 0, 0]), bx("keep", sx-.2, sx+.2, y1, y0+.2, z0-.05, z1, ML, mode="intersect")]))
    about = ("Mass: a round marble altar terrace 10 m across in two tiers, each a moulded drum with carved panels, ringed by its own balustrade of bud-capped posts and pierced panels, with a stair up the front through gaps in both rings; paving cut in rings.")
    return about, mtags("terrace", ["round terrace", "altar", "circular platform", "temple of heaven", "marble altar", "dais"]), [L("Marble", b+r+stairs, .5)]

@design(CH+"stairs/stairs_wall")
def stairs_wall():
    H = 2.20; X0, XL, X1 = -2.6, 1.2, 2.6; ST, SD = "#aba79b", "#7f7b71"
    n = 11; rise = H/n; tr = (XL-X0)/n
    wall = [bx("wall", X0, X1, 0, H-.14, -1.35, -.35, ST), bx("land", XL, X1, 0, H-.14, -.4, .85, ST),
            grp("under", [bx("u", X0, XL+.05, 0, H, -.4, .85, ST), box("cut", R([(X0+XL)/2-1.5*sin(30.11), (H)/2-.12+1.5*cos(30.11), .2]), [7, 3, 2], ST, rotate=[0, 0, r4(math.degrees(math.atan2(H, XL-X0)))], mode="sub")]),
            box("beds", [0, H/2, -.25], [5.4, .022, 2.25], SD, mode="seam", blend=.03, repeat=lin(1, 6, 1, 0, .34, 0)),
            box("h0", [0, .17, -.25], [.022, .34, 2.25], SD, mode="seam", blend=.026, repeat=lin(7, 1, 1, .72)),
            grp("h1", [box("h", [0, .51, -.25], [.022, .34, 2.25], SD, repeat=lin(7, 1, 1, .72))], at=[.36, 0, 0], mode="seam", blend=.026),
            grp("h2", [box("h", [0, .85, -.25], [.022, .34, 2.25], SD, repeat=lin(6, 1, 1, .72))], at=[.1, 0, 0], mode="seam", blend=.026),
            grp("h3", [box("h", [0, 1.19, -.25], [.022, .34, 2.25], SD, repeat=lin(6, 1, 1, .72))], at=[.55, 0, 0], mode="seam", blend=.026),
            grp("h4", [box("h", [0, 1.53, -.25], [.022, .34, 2.25], SD, repeat=lin(5, 1, 1, .72))], at=[.3, 0, 0], mode="seam", blend=.026),
            grp("h5", [box("h", [0, 1.87, -.25], [.022, .34, 2.25], SD, repeat=lin(5, 1, 1, .72))], at=[.7, 0, 0], mode="seam", blend=.026)]
    m = [bx("cop", X0-.04, X1+.04, H-.15, H, -1.40, -.35, MARBLE, .08), bx("lcop", XL, X1+.04, H-.15, H, -.40, .90, MARBLE, .08)]
    for i in range(n):
        m.append(bx(f"st{i}", X0+tr*i, XL+.02, max(0, rise*(i+1)-.30), rise*(i+1), -.36, .74, [MARBLE, "#c9c6bc"][i % 2], .08))
    a = math.atan2(H, XL-X0); deg = math.degrees(a)
    m.append(grp("string", [box("s", R([(X0+XL)/2, H/2-.02, .80]), R([math.hypot(XL-X0, H)+.8, .30, .20]), ML, rotate=[0, 0, r4(deg)]), bx("keep", X0, XL, 0, H+.02, .5, 1.1, ML, mode="intersect")]))
    y = lambda x: H*(x-X0)/(XL-X0)+.04
    xs = [X0+.12, X0+1.38, X0+2.58, XL]
    for i, (p, q) in enumerate(zip(xs, xs[1:])): m.append(mslope(f"sr{i}", p, min(H, y(p))-.03, q, min(H, y(q))-.03, .80))
    for i, x in enumerate(xs[:-1]): m += mpost(f"sp{i}", x, y(x)-.12, .80, 1.05)
    m += [mrun("lf", XL, X1-.1, H, .77, 1), turnz("le", X1-.1, [mrun("r", -.77, 1.22, H, 0, 2)]), mrun("bk", X0+.1, X1-.1, H, -1.22, 4)]
    about = ("Mass: a dressed stone rampart 5.2 m long and 2.2 m high with a stair climbing along its front face to a landing, under-stair solid ashlar. Marble copings, steps and a sloping string carry a balustrade of bud-capped posts up the stair, round the landing and along the wall top.")
    return about, mtags("stairs", ["stone stairs", "wall stair", "rampart steps", "stairway", "outdoor stairs"], layers={"Stone": M("limestone"), "Marble": M("marble")}), [L("Stone", [mx(q) for q in wall], .85), L("Marble", [mx(q) for q in m], .55)]

def mx(q):
    """The shape mirrored across x = 0, so that the stair climbs away from the usual view."""
    q = dict(q)
    for k in ("at", "from", "to"):
        if k in q: q[k] = [-q[k][0], q[k][1], q[k][2]]
    if "points" in q: q["points"] = [[-v[0], *v[1:]] for v in q["points"]]
    if "rotate" in q: q["rotate"] = [q["rotate"][0], -q["rotate"][1], -q["rotate"][2]]
    if "children" in q: q["children"] = [mx(c) for c in q["children"]]
    return q

# ---------------------------------------------------------------- well
@design(CH+"town/well_chinese")
def well_chinese():
    ST, SD, SL_ = "#9a988e", "#6e6c64", "#b4b1a6"; W1, W2 = "#6e4630", "#8a5c3c"; IR = "#4a4d50"
    stone = [poly("pave", [0, .05, 0], .98, .10, ST), poly("pave2", [0, .12, 0], .80, .08, SL_),
             grp("curb", [poly("body", [0, .42, 0], .58, .56, ST), poly("foot", [0, .19, 0], .66, .10, SL_), poly("lip", [0, .71, 0], .67, .12, SL_), poly("band", [0, .59, 0], .61, .06, SD),
                          grp("panels", [box("p", [0, .39, .545], [.30, .24, .09], SD, mode="sub", round=.1)], mode="sub") if False else poly("bore", [0, .55, 0], .42, 1.0, SD, mode="sub")]),
             box("joint", [0, .71, 0], [.016, .2, 1.5], SD, mode="seam", blend=.02, rotate=[0, 22.5, 0])]
    stone += [turn(f"pan{i}", [bx("p", -.13, .13, .29, .52, .50, .56, SL_, .2), bx("s", -.085, .085, .34, .47, .52, .60, SD, mode="sub")], 45*i+22.5) for i in range(8)]
    stone += [bx(f"socket{s}", s*.80-.14, s*.80+.14, .08, .32, -.16, .16, SD, .2) for s in (-1, 1)]
    wood = []
    for s in (-1, 1):
        x = s*.80
        wood += [bx(f"post{s}", x-.075, x+.075, .25, 1.95, -.075, .075, W1, .15), rod(f"brace_f{s}", (x, .18, .46), (x, .95, .02), .045, W2), rod(f"brace_b{s}", (x, .18, -.46), (x, .95, -.02), .045, W2),
                 bx(f"cap{s}", x-.10, x+.10, 1.92, 2.02, -.10, .10, W2, .3)]
    wood += [bx("head", -1.0, 1.0, 1.98, 2.12, -.085, .085, W1, .15), bx("headcap", -1.04, 1.04, 2.11, 2.16, -.11, .11, W2, .3)]
    AY = 1.52
    drum = [cyl("drum", [0, AY, 0], .14, .92, W2, axis="x", round=.08), cyl("axle", [0, AY, 0], .05, 1.92, W1, axis="x"),
            grp("flanges", [cyl("f", [.45, AY, 0], .19, .06, W1, axis="x", round=.2)], mirror="x")]
    crank = [bx("arm", .93, .98, AY-.30, AY+.04, -.04, .04, IR, .2), cyl("hub", [.93, AY, 0], .07, .07, IR, axis="x"), cyl("grip", [1.07, AY-.28, 0], .035, .22, IR, axis="x", round=.3), cyl("band", [-.93, AY, 0], .065, .06, IR, axis="x")]
    rope = [cyl("coil", [-.14, AY, 0], .165, .05, "#b0905c", axis="x", round=.6, repeat=lin(6, 1, 1, .055)), rod("fall", (0, AY, .15), (0, 1.29, .0), .024, "#b0905c"),
            ]
    bk = [lathe("pail", [0, 1.02, 0], [[.15, -.17], [.17, -.10], [.195, .05], [.205, .17]], W2), lathe("in", [0, 1.07, 0], [[.12, -.15], [.175, .14], [.185, .2]], W1, mode="sub"),
          box("staves", [0, 1.02, 0], [.014, .34, .46], W1, mode="seam", blend=.012, repeat=rad(5, 0))] if False else \
         [lathe("pail", [0, 1.02, 0], [[.15, -.17], [.17, -.10], [.195, .05], [.205, .17]], W2), lathe("in", [0, 1.07, 0], [[.12, -.15], [.172, .14], [.182, .2]], W1, mode="sub"),
          bx("yoke", -.20, .20, 1.165, 1.205, -.025, .025, W1, .2)]
    bk += [rod("bail_l", (-.185, 1.17, 0), (0, 1.31, 0), .018, W1), rod("bail_r", (.185, 1.17, 0), (0, 1.31, 0), .018, W1)]
    iron_b = [grp(f"hoop{i}", [cyl("o", [0, 0, 0], r+.014, .035, IR, round=.3), cyl("i", [0, 0, 0], r-.01, .1, IR, mode="sub")], at=[0, y, 0]) for i, (y, r) in enumerate(((.90, .163), (1.12, .200)))]
    about = ("Mass: an eight-sided stone curb with carved panels and a broad lip on an eight-sided paved step. Two timber posts with side braces carry a head beam and a winch drum wound with rope, iron crank at one end; a hooped wooden bucket hangs over the open shaft. Water socket inside the curb.")
    parts = {"winch": {"layers": ["Wood_winch", "Iron_winch", "Rope"], "joint": "spin", "pivot": [0, AY, 0], "axis": [1, 0, 0]}, "bucket": {"layers": ["Wood_bucket", "Iron_bucket"], "joint": "slide", "pivot": [0, 1.02, 0], "axis": [0, 1, 0]}}
    mats = {"Stone": M("granite"), "Wood": M("lumber"), "Wood_winch": M("lumber"), "Iron_winch": M("iron"), "Rope": M("rope"), "Wood_bucket": M("lumber", hollow=True), "Iron_bucket": M("iron")}
    return about, tags("well", ["stone well", "water well", "winch well", "wishing well", "village well", "draw well"], "ground", mats, parts=parts, setting=["town", "home"],
                       sockets={"water": {"for": "water", "at": [0, .30, 0], "size": .7}}), \
        [L("Stone", stone, .9), L("Wood", wood, .75), L("Wood_winch", drum, .75), L("Iron_winch", crank, .45, .8), L("Rope", rope, .95), L("Wood_bucket", bk, .7), L("Iron_bucket", iron_b, .45, .8)]

# ---------------------------------------------------------------- side hall
@design(CH+"buildings/hall_side")
def hall_side():
    F = .75; ZC = 2.45; ZW = 1.55; X = 6.6; B, H, YE = 3.55, 2.05, 4.35
    gl = G_GLAZE; c, cl, cd = gl
    pr = lambda z: YE+H*(1-min(1, abs(z)/B))**1.45
    n = 4; zs = [B*i/n for i in range(n+1)]; pitch = .36; W2 = 6.84; nx = round(2*W2/pitch); p = 2*W2/nx
    def cylz(nm, za, zb, off, r, col, extra=0, x=0, rep=None):
        ya, yb = pr(za)+off, pr(zb)+off; d = math.hypot(zb-za, yb-ya)
        return {"name": nm, "brush": "cylinder", "at": R([x, (ya+yb)/2, (za+zb)/2]), "size": R([2*r, d+extra, 2*r]), "color": col, "round": .05, "blend": 0, "rotate": [r4(90+math.degrees(math.atan2(ya-yb, zb-za))), 0, 0], "repeat": rep or lin(nx, 1, 1, p)}
    def slab(nm, za, zb, off, th, col, w, x=0):
        ya, yb = pr(za)+off, pr(zb)+off; d = math.hypot(zb-za, yb-ya)
        return box(nm, R([x, (ya+yb)/2, (za+zb)/2]), R([w, th, d+.03]), col, rotate=[r4(math.degrees(math.atan2(ya-yb, zb-za))), 0, 0])
    half = [slab(f"pan{i}", zs[i], zs[i+1], -.04, .09, cd, 2*W2) for i in range(n)]
    for i in range(n):
        half += [cylz(f"tile{i}", zs[i], zs[i+1], .02, .085, c, .03), cylz(f"collar{i}", zs[i+1]-.07, zs[i+1]+.01, .02, .098, cl)]
    half += [disc_row("disc", 0, pr(B)+.015, B+.02, .11, nx, p, c, cd, cl), box("drips", R([0, pr(B)-.10, B-.02]), [.19, .14, .05], c, round=.55, repeat=lin(nx-1, 1, 1, p))]
    wd = [slab(f"bd{i}", zs[i], zs[i+1], -.12, .08, TIMB, 2*W2-.1) for i in range(n)]
    for i in range(n):
        q = slab("r", zs[i], zs[i+1]-(.08 if i == n-1 else 0), -.21, .11, LAC, .11); q["name"] = f"raft{i}"; q["repeat"] = lin(nx//2, 1, 1, 2*p); wd.append(q)
    tile = [grp("front", half), grp("back", [grp("b", half)], rotate=[0, 180, 0])]
    rw = [grp("wfront", wd), grp("wback", [grp("b", wd)], rotate=[0, 180, 0])]
    yr = YE+H
    tile += [bx("ridge", -W2+.05, W2-.05, yr-.06, yr+.30, -.17, .17, c, .12), bx("ridge_b", -W2+.05, W2-.05, yr+.06, yr+.14, -.20, .20, cl, .3), cyl("ridge_r", [0, yr+.36, 0], .12, 2*W2-.1, cl, axis="x"),
             box("rj", [0, yr+.36, 0], [.025, .3, .3], cd, mode="seam", blend=.03, repeat=lin(25, 1, 1, .52))]
    e = ridge_end("end", W2-.25, yr+.20, 0, c, cl, 1.6); tile += [e, turn("end2", [e], 180)]
    dz = [.2, .9, 1.8, 2.7, B-.1]; x = W2-.12
    d = [spl("desc", [(x, r4(pr(z)+.16), z, .14) for z in dz], c), spl("desc_t", [(x, r4(pr(z)+.30), z, .075) for z in dz], cl),
         spl("tip", [(x, r4(pr(B-.1)+.20), B-.1, .12), (x, r4(pr(B)+.42), B+.05, .08), (x, r4(pr(B)+.56), B-.02, .04)], c)]
    tile += [grp("desc_front", d, mirror="x"), turn("desc_back", [grp("m", d, mirror="x")], 180)]
    def under(col): return [grp(f"above{a}", [slab("s", zs[i], zs[i+1]+.01, 2.0-.10, 4.0, col, 20) for i in range(n)], rotate=[0, a, 0], mode="sub") for a in (0, 180)]
    stone = [bx("plinth", -7.0, 7.0, 0, F-.14, -3.05, 3.0, "#b3afa5", .02), bx("edge", -7.08, 7.08, F-.16, F, -3.13, 3.08, MARBLE, .12),
             box("pj", [0, .3, 0], [.03, .6, 6.2], MARBLE_D, mode="seam", blend=.03, repeat=lin(13, 1, 1, 1.05))]
    stone += [bx(f"step{i}", -1.7, 1.7, 0, F-.187*(i+1), 3.0+.34*i, 3.38+.34*i, [MARBLE, "#c4c1b8"][i % 2], .08) for i in range(3)]
    cols = [-6.1, -3.75, -1.4, 1.4, 3.75, 6.1]
    stone += [cyl(f"base{x}", [x, F+.09, ZC], .28, .20, MARBLE, round=.5) for x in cols]
    brick = []
    for sg in (-1, 1):
        a, bb = sorted((sg*6.35, sg*6.80))
        brick.append(grp(f"side{sg}", [*[bx(f"w{k}", a, bb, F, pr(abs(-2.95+.15*(k+.5)))-.16, -2.95+.15*k-.001, -2.95+.15*(k+1)+.001, BRICK) for k in range(38)],
                                       box("bed", [(a+bb)/2, 3.5, -.1], [bb-a+.04, .03, 5.9], MORTAR, mode="seam", blend=.028, repeat=lin(1, 19, 1, 0, .30, 0)),
                                       box("head", [(a+bb)/2, 3.5, -.1], [bb-a+.04, 6, .03], MORTAR, mode="seam", blend=.022, repeat=lin(1, 1, 9, 0, 0, .65)),
                                       cyl("vent", [sg*6.8, 5.35, 0], .28, .2, "#55584f", axis="x", mode="sub")]))
        brick += [bx(f"head{sg}", a-.05, bb+.05, 3.80, 4.08, 2.66, 2.86, "#7b7d7a", .1), bx(f"foot{sg}", a-.04, bb+.04, F, F+.6, -3.0, 2.80, "#626564", .04)]
    brick += [n3.brickwork("back", -6.4, 6.4, F, 4.45, .36, z=-2.55, tone=False, ch=.3, bl=.64)]
    wood = [bx("front", -6.4, 6.4, F, 4.45, ZW-.12, ZW+.02, LAC, .02), bx("dhole", -.85, .85, F, 3.45, ZW-.6, ZW+.3, "#3a1712", mode="sub")]
    wood += [lathe(f"col{x}", [x, 0, ZC], [[.19, F+.15], [.195, 2.4], [.17, 4.25]], LAC) for x in cols]
    wood += [bx("plate", -6.4, 6.4, 4.24, 4.40, ZC-.18, ZC+.18, LAC, .06), bx("wplate", -6.4, 6.4, 3.75, 4.30, ZW-.12, ZW+.05, LAC_D),
             bx("jl", -1.05, -.84, F, 3.65, ZW-.1, ZW+.12, LAC_D, .1), bx("jr", .84, 1.05, F, 3.65, ZW-.1, ZW+.12, LAC_D, .1), bx("dhead", -1.05, 1.05, 3.43, 3.65, ZW-.1, ZW+.14, LAC_D, .1), bx("sill", -.9, .9, F-.02, F+.18, ZW-.1, ZW+.14, LAC_D, .15)]
    wood += [box("tie", [0, 3.9, (ZC+ZW)/2], [.14, .22, ZC-ZW], LAC_D, repeat=None)] if False else [bx(f"tie{x}", x-.07, x+.07, 3.82, 4.02, ZW, ZC, LAC_D, .1) for x in cols]
    lat = []
    for i, cx in enumerate((-4.92, -2.57, 2.57, 4.92)):
        a, bb = cx-.90, cx+.90
        wood += [bx(f"apron{i}", a, bb, F+.12, 1.75, ZW+.01, ZW+.10, LAC_D, .1), rect_ring(f"ap{i}", a+.14, cx-.05, F+.28, 1.58, .07, .06, ZW+.11, LAC, .1), rect_ring(f"ap2{i}", cx+.05, bb-.14, F+.28, 1.58, .07, .06, ZW+.11, LAC, .1),
                 rect_ring(f"wf{i}", a-.03, bb+.03, 1.83, 3.60, .12, .16, ZW+.07, LAC, .1), bx(f"mul{i}", cx-.05, cx+.05, 1.9, 3.52, ZW+.02, ZW+.13, LAC, .1)]
        lat += [bx(f"paper{i}", a+.03, bb-.03, 1.90, 3.52, ZW+.005, ZW+.04, "#3f1d17")]
        for j, (u, v) in enumerate(((a+.1, cx-.05), (cx+.05, bb-.1))): lat.append(fret(f"fr{i}{j}", u, v, 1.95, 3.48, .30, .24, .05, .06, ZW+.08, "#a8452f"))
    doors = []
    for side_, sg in (("left", -1), ("right", 1)):
        a, bb = sorted((sg*.006, sg*.846))
        k = [bx("leaf", a, bb, F+.16, 3.45, ZW-.05, ZW+.05, "#9a342a", .05), rect_ring("lr", a+.11, bb-.11, 2.05, 3.22, .06, .04, ZW+.065, "#7a261d", 0),
             fret("f", a+.14, bb-.14, 2.08, 3.19, .28, .22, .045, .04, ZW+.065, "#7a261d"), rect_ring("low", a+.11, bb-.11, F+.34, 1.72, .06, .04, ZW+.065, "#7a261d", 0), ball("knob", [sg*.13, 1.88, ZW+.07], [.13, .13, .1], GOLD)]
        doors.append((side_, k, r4(sg*.846)))
    beam = [bx("beam", -6.35, 6.35, 3.80, 4.24, ZC-.12, ZC+.12, GRN, .03)]
    blue = [box("p", [0, 4.02, ZC], [1.15, .34, .26], BLUE, round=.1, repeat=lin(5, 1, 1, 2.45)), box("bk", [0, 4.34, ZC+.20], [.20, .17, .36], BLUE, round=.15, repeat=lin(25, 1, 1, .50))]
    gilt = [box("g1", [0, 4.02, ZC], [.05, .44, .255], GOLD, repeat=lin(2, 1, 1, 1.3)), bx("g0", -6.35, 6.35, 3.79, 3.84, ZC-.135, ZC+.135, GOLD), ball("fl", [0, 4.02, ZC+.13], [.24, .24, .07], GOLD, repeat=lin(5, 1, 1, 2.45)),
            box("bkg", [0, 4.34, ZC+.39], [.13, .11, .04], GOLD, repeat=lin(25, 1, 1, .50))]
    br = []
    for x in cols:
        for sg in (-1, 1):
            if abs(x+sg*.5) > 6.3: continue
            br.append(grp(f"br{x}{sg}", [brace("b", 0, 0, 0, 1.1, "#3f7a62")], at=[r4(x+sg*.16), 3.82, ZC], rotate=[0, 0 if sg > 0 else 180, 0]))
    mats = {"Stone": M("marble"), "Brick": M("brick", hollow=True), "Wood": lum(hollow=True), "Wood_lattice": lum(), "Wood_beam": M("lumber", finish=["painted"]), "Wood_blue": M("lumber", finish=["painted"]), "Gilt": M("gold"), "Tile": M("roof_tile", finish=["glazed"], hollow=True), "Wood_roof": lum(), "Wood_left": lum(), "Wood_right": lum()}
    parts = {s_: {"layers": [f"Wood_{s_}"], "joint": "hinge", "pivot": [hx, F, ZW], "axis": [0, 1, 0]} for s_, _, hx in doors}
    about = ("Mass: a long side hall on a stone plinth with a front stair: grey brick gable walls and back, a porch of six red columns carrying a painted beam with bracket blocks, a red front with a double door between four lattice windows, under a long curved gable roof of green glazed tile rows with horned ridge ends. Empty inside.")
    return about, tags("hall", ["side hall", "chinese hall", "temple hall", "palace hall", "green roof house", "chinese house"], "ground", mats, parts=parts, setting=["temple", "palace", "town"]), \
        [L("Stone", stone, .8), L("Brick", brick, .9), L("Wood", wood, .4), L("Wood_lattice", lat, .5), L("Wood_beam", beam+br, .5), L("Wood_blue", blue, .5), L("Gilt", gilt, .3, .8), L("Tile", tile, .3), L("Wood_roof", rw, .7)]+[L(f"Wood_{s_}", k, .35) for s_, k, _ in doors]

def main(args):
    nf = ROOT / "_scratch/sh27/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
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
