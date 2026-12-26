"""HE47 Chinese showpieces: six-sided pavilion, two-storey lake pavilion, junk, crane on a tortoise, terracotta warrior, Tang horse, seated Buddha, lamellar armour.
Usage: python tools/designs/he47.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)

Six-sided roofs: hexroof() (one curved face with lifted corners, repeated six times round y). Everything six-sided stands on a face frame: face toward +z, apothem along z, corners at x = +-z*tan 30."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, _arc
from he01 import spl, R
import he29 as h29
from sh23 import M, tags, r4, sin, cos, bx, rod, count, LAC, LAC_D, OCH, OCH_D, OCH_L, GRN, TILE, TILE_D, TILE_L, MARBLE, MARBLE_D, TIMB, GOLD, GRAN, GRAN_D
from sh24 import brace, BLUE

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
CH = "chinese/"
T30 = math.tan(math.pi/6); C30 = math.cos(math.pi/6)
ML, STN = "#e2dfd7", "#b3afa5"
def lum(**k): return M("lumber", finish=["lacquered"], **k)
def PT(**k): return M("lumber", finish=["painted"], **k)
def turn(n, kids, a, **k): return grp(n, kids, rotate=[0, a, 0], **k)

# ================================================================ six-sided kit
def hexa(n, y0, y1, a, c, **k):
    """Hexagonal slab with apothem a, a face toward +z."""
    d = 2*a/C30; return grp(n, [S("polygon", "o", [0, 0, 0], R([d, y1-y0, d]), c, points=6, rotate=[0, HEXROT, 0], **k)], at=R([0, (y0+y1)/2, 0]))
HEXROT = 30
def SX(n, at, size, c, ax, m, step, **k):
    """Box leaning about x, repeated along x (its own x axis is the world's): the repeat stays on the shape."""
    q = box(n, at, size, c, rotate=[ax, 0, 0], **k); q["repeat"] = lin(m, 1, 1, step); return q
def six(n, kids, skip=()):
    if not skip: return grp(n, [grp("f", kids)], repeat=rad(6, 0))
    return grp(n, [turn(f"f{i}", kids, 60*i) for i in range(6) if i not in skip])
def corner(n, kids, skip=()):
    """Kids drawn with the corner direction along +z."""
    return grp(n, [turn("half", [six("s", kids)], 30)])
def wedge(c): return [box(f"w{s}", R([-s*12*C30, 0, 6]), [24, 40, 24], c, rotate=[0, 30*s, 0], mode="intersect") for s in (1, -1)]
def hexroof(ae, H, YE, LIFT, gl, ai=0, pitch=.25, r=.062, OUT=.12, sag=1.5, hr=.10, horn=1.0, drip=True, wood=(LAC, GRN, TIMB)):
    """Six curved faces, eave apothem ae at height YE, rise H at the axis (concave: sag), corners lifted by LIFT, sprung from apothem ai (a skirt round a storey).
    Returns tile shapes, wood shapes and the height function ys(x, z) of a face."""
    c, cl, cd = gl; Wd = ae*T30; old, arc = h29.T_D, h29._arc; h29.T_D = cd; h29._arc = lambda D, h, s: arc(D, h, s*sag)
    shell, _, under, ys, _ = h29.slope(Wd, ae, H, YE, LIFT, .25, wedge, zi=ai, wood=wood, raft=.27, OUT=OUT); h29.T_D, h29._arc = old, arc
    Rp = Wd*Wd/(2*OUT); ze = lambda x: ae-OUT+x*x/(2*Rp); n = max(2, round(2*Wd/pitch)); p = 2*Wd/n; rows = []
    for i in range(n):
        x = -Wd+p*(i+.5); z1 = ze(x); z0 = max(ai, abs(x)/T30, .1)
        if z1-z0 < .12: continue
        zs = np.linspace(z0, z1, 5 if z1-z0 > 1.4 else 3)
        rows += [spl(f"row{i}", [(x, ys(x, z)+.022, z, r) for z in zs], c if i % 2 else cl), cyl(f"disc{i}", R([x, ys(x, z1)+.008, z1+.02]), r*1.3, .06, c, axis="z", round=.12),
                 ball(f"boss{i}", R([x, ys(x, z1)+.008, z1+.05]), [r*1.3, r*1.3, .035], cl)]
    for i in range(n-1 if drip else 0):   # drip tiles between the rows
        x = -Wd+p*(i+1); z1 = ze(x); rows.append(S("sphere", f"drip{i}", R([x, ys(x, z1)-.055, z1+.005]), [p*.62, .17, .05], cd))
    ts = np.linspace(max(ai, .12), ae, 7); hp = [(ys(t*T30, t)+hr*.75, t/C30) for t in ts]; (y1, zc) = hp[-1]
    hip = [spl("hip", [(0, y, z, hr) for y, z in hp], c), spl("hip_top", [(0, y+hr*1.05, z, hr*.55) for y, z in hp], cl),
           spl("horn", [(0, y1-.02, zc-.16, hr*1.02), (0, y1+.05*horn, zc+.10*horn, hr*.98), (0, y1+.22*horn, zc+.27*horn, hr*.78), (0, y1+.44*horn, zc+.32*horn, hr*.55), (0, y1+.60*horn, zc+.27*horn, hr*.34)], c),
           cyl("hip_end", R([0, y1-.10, zc-.02]), hr*1.25, .10, cl, axis="z", round=.2)]
    yb = lambda t: ys(t*T30, t)-.20
    a, b = max(ai, ae*.42), ae-.10
    wood_ = [six("under", under), corner("hip_rafter", [spl("raft", [(0, yb(t), t/C30, .085) for t in np.linspace(a, b, 4)], wood[2]), box("nose", R([0, yb(b)+.02, b/C30]), [.15, .17, .16], wood[1], round=.1)])]
    return [six("faces", shell+rows), corner("hips", hip)], wood_, ys
def finial(y0, s, c, cl):
    """Turned ball finial: skirt, two rings, neck, ball."""
    p = [(.0, 0), (.36, .001), (.37, .05), (.27, .11), (.20, .17), (.19, .23), (.27, .26), (.275, .30), (.18, .34), (.15, .40), (.14, .46)]
    p += [(.25*sin(t), .67-.25*cos(t)) for t in (36, 55, 75, 95, 115, 135, 155)] + [(.045, .93), (0, .95)]
    return [lathe("finial", [0, r4(y0), 0], [[r4(a*s), r4(b*s)] for a, b in p], c), cyl("ring", [0, r4(y0+.28*s), 0], .285*s, .035*s, cl, round=.8), cyl("ring2", [0, r4(y0+.05*s), 0], .385*s, .04*s, cl, round=.8)]
def beams(ap, RC, y0, y1, ytop, br=True):
    """Painted lintel band on a face between two columns: beam y0..y1, bracket blocks and a plate up to ytop. Returns beam, blue, gilt."""
    h = RC/2; m = (y0+y1)/2
    beam = [bx("beam", -h, h, y0, y1, ap-.08, ap+.08, GRN), bx("plate", -h-.05, h+.05, y1, y1+.07, ap-.13, ap+.13, "#2f5f4c"), bx("frieze", -h, h, y1+.05, ytop, ap-.05, ap+.05, "#2f5f4c")]
    n = max(3, round(2*h/.42)); pb = 2*h/n
    beam += [box("dou", [0, r4(y1+.13), r4(ap+.04)], [.13, .13, .24], GRN, cone=0, round=.05, repeat=lin(n, 1, 1, pb)), box("dou2", [0, r4(y1+.24), r4(ap+.08)], [.24, .09, .30], "#56957b", round=.05, repeat=lin(n, 1, 1, pb))]
    blue = [bx("field", -h*.5, h*.5, y0+.04, y1-.04, ap-.092, ap+.092, BLUE, .15), box("gong", [0, r4(y1+.165), r4(ap+.13)], [.17, .06, .12], BLUE, repeat=lin(n, 1, 1, pb))]
    gilt = [bx("lo", -h, h, y0-.012, y0+.02, ap-.095, ap+.095, GOLD), bx("hi", -h, h, y1-.025, y1+.005, ap-.095, ap+.095, GOLD), box("t", [0, m, ap], [.035, y1-y0, .19], GOLD, repeat=lin(2, 1, 1, h*1.12)),
            ball("fl", [0, m, ap], [.16, .16, .23], GOLD), ball("fl2", [0, m, ap], [.10, .10, .215], GOLD, repeat=lin(2, 1, 1, h*1.40))]
    return beam, blue, gilt

@design(CH+"architecture/garden/pavilion_six")
def pavilion_six():
    F, RC = .62, 1.95; AP = RC*C30; h = RC/2; PA = 2.20
    stone = [hexa("foot", 0, .10, PA+.05, GRAN_D), hexa("die", .08, .50, PA-.06, STN), hexa("top", .47, F, PA+.06, MARBLE, round=.03),
             six("head_joints", [box("hj", [0, .29, PA-.06], [.018, .40, .06], GRAN_D, repeat=lin(3, 1, 1, .72)), box("tj", [0, F-.05, PA+.06], [.018, .20, .08], MARBLE_D, repeat=lin(2, 1, 1, .92))])]
    stone[-1]["mode"] = "sub"
    stone += [grp("paving", [box("pj", [0, F, 0], [.016, .05, 3.6], MARBLE_D, repeat=lin(6, 1, 1, .60)), box("pj2", [0, F, 0], [3.6, .05, .016], MARBLE_D, repeat=lin(1, 1, 6, 0, 0, .60))], mode="seam", blend=.018)]
    z0 = PA+.05; run = .30; W = .86
    stone += [bx(f"step{i}", -W, W, 0, F-.155*(i+1), z0-.1, z0+run*(i+1), [MARBLE, "#c4c1b8"][i % 2], .03) for i in range(3)]
    ang = math.degrees(math.atan2(F, run*4)); ln = math.hypot(F, run*4)
    cheek = grp("cheek", [bx("b", W-.01, W+.24, 0, F-.02, z0-.12, z0+run*4, STN), box("slope", R([W+.1, F/2+.5*cos(ang), z0+run*2+.5*sin(ang)]), [1, 1, ln+1.2], STN, rotate=[r4(ang), 0, 0], mode="sub"),
                          box("cap", R([W+.115, F/2-.03, z0+run*2-.02]), [.29, .09, r4(ln-.02)], MARBLE, rotate=[r4(ang), 0, 0], round=.08), box("toe", R([W+.115, .06, z0+run*4]), [.31, .12, .16], MARBLE, round=.12), box("ground", [W, -.5, z0+1], [2, 1, 4], MARBLE, mode="sub")], mirror="x")
    stone += [cheek, corner("bases", [cyl("b", [0, F+.03, RC], .235, .08, MARBLE, round=.2), ball("d", [0, F+.08, RC], [.44, .16, .44], ML)])]
    wood = [corner("cols", [lathe("col", [0, 0, RC], [[.145, F+.10], [.148, 1.6], [.143, 2.8], [.128, 4.12]], LAC)])]
    # benches with a leaning back on five sides, a hanging frieze on all six
    b = h-.10; n = 9; p = 2*b/n
    bench = [bx("seat", -b, b, F+.42, F+.49, AP-.24, AP+.12, "#a23a2c", .15), bx("apron", -b, b, F+.33, F+.43, AP-.03, AP+.03, LAC), bx("low", -b, b, F+.09, F+.15, AP-.03, AP+.03, LAC, .1),
             box("leg", [0, F+.21, AP], [.05, .42, .05], LAC, repeat=lin(n-1, 1, 1, p)), 
             SX("bal", R([0, F+.68, AP+.19]), [.042, .46, .045], LAC, 24, n, r4(p)),
             bx("mid", -b-.05, b+.05, F+.66, F+.70, AP+.155, AP+.205, LAC, .1), bx("hand", -b-.15, b+.15, F+.86, F+.94, AP+.235, AP+.335, "#a23a2c", .3)]
    wood += [six("bench", bench, skip=(0,)), six("frieze", [bx("r1", -h, h, 3.19, 3.24, AP-.035, AP+.035, LAC, .1), bx("r2", -h, h, 2.98, 3.03, AP-.035, AP+.035, LAC, .1), box("st", [0, 3.11, AP], [.04, .20, .045], LAC, repeat=lin(9, 1, 1, .19)), box("sm", [0, 3.11, AP], [.20, .035, .04], LAC, repeat=lin(5, 1, 1, .38))])]
    B, H, YE = 2.64, 2.25, 3.74
    tile, rw, ys = hexroof(B, H, YE, .40, (OCH, OCH_L, OCH_D), pitch=.235, r=.060)
    yt = ys(0, AP)-.10
    beam, blue, gilt = beams(AP, RC, 3.32, 3.60, yt)
    beam = [six("beam", beam+[grp("l", [brace("b", 0, 0, 0, .95, "#4c8f77")], at=R([-h+.13, 2.985, AP])), grp("r", [brace("b", 0, 0, 0, .95, "#4c8f77")], at=R([h-.13, 2.985, AP]), rotate=[0, 180, 0])])]
    # inside: tie beams through the middle and the hanging king post under the peak
    beam += [grp("ties", [box("tie", [0, 3.72, 0], [.17, .22, 2*RC-.1], GRN, round=.05)], repeat=rad(3, 0))] if False else [turn(f"tie{a}", [box("tie", [0, 3.72, 0], [.16, .20, 2*RC-.1], GRN, round=.05)], a) for a in (30, 90, 150)]
    ya = ys(0, 0)
    beam += [cyl("king", [0, r4((3.45+ya-.1)/2), 0], .13, ya-.1-3.45, GRN), lathe("bud", [0, 3.40, 0], [[0, -.14], [.07, -.12], [.13, -.04], [.14, .03], [.10, .09], [.16, .11], [.16, .15], [0, .16]], "#56957b")]
    tile += finial(ya-.02, 1.05, OCH, OCH_L)
    about = ("Mass: a six-sided garden pavilion on a hexagonal stone platform with paved top and a front stair between sloped cheek stones. Six red columns on marble bases, 1.95 m apart; bench seats with leaning baluster backs on five sides, open at the front; a pierced frieze, painted lintels "
             "with bracket blocks and scroll braces; tie beams and a hanging king post inside. Roof: one concave face with tile rows, end discs and drip tiles, clipped to a 60 degree wedge and repeated six times, its eaves lifting to horned corners; round hip ridges and a ball finial. Yellow glaze.")
    mats = {"Stone": M("marble"), "Wood": lum(), "Wood_beam": PT(), "Wood_blue": PT(), "Gilt": M("gold", hollow=True), "Tile": M("roof_tile", finish=["glazed"], hollow=True), "Wood_roof": lum()}
    return about, tags("pavilion", ["hexagonal pavilion", "garden pavilion", "chinese pavilion", "gazebo", "yellow roof pavilion", "tea pavilion"], "ground", mats, setting=["garden", "palace", "temple"]), \
        [L("Stone", stone, .75), L("Wood", wood, .35), L("Wood_beam", beam, .5), L("Wood_blue", [six("blue", blue)], .5), L("Gilt", [six("gilt", gilt)], .3, .8), L("Tile", tile, .3), L("Wood_roof", rw, .6)]

@design(CH+"architecture/garden/pavilion_lake")
def pavilion_lake():
    F, RC, RU = .72, 3.10, 2.46; AP, AU = RC*C30, RU*C30; PA = 3.12
    PAPER = "#cfc6ab"; LT = "#a04334"
    stone = [hexa("core", 0, .40, 2.05, "#77756d"), hexa("core_rim", .28, .44, 2.75, GRAN_D), hexa("under", .40, .54, PA-.08, STN), hexa("deck", .52, F, PA+.06, MARBLE, round=.03),
             corner("piers", [box("p", [0, .21, 3.22], [.36, .43, .36], STN, round=.05), box("pc", [0, .37, 3.22], [.46, .10, .46], ML, round=.1), box("pf", [0, .06, 3.22], [.48, .12, .48], GRAN, round=.1)]),
             six("mid_piers", [box("p", [0, .21, PA-.42], [.36, .43, .36], STN, round=.05), box("pc", [0, .37, PA-.42], [.46, .10, .46], ML, round=.1), box("pf", [0, .06, PA-.42], [.48, .12, .48], GRAN, round=.1)]),
             six("joints", [box("tj", [0, F-.05, PA+.06], [.018, .30, .5], MARBLE_D, repeat=lin(4, 1, 1, .86))], ), corner("bases", [cyl("b", [0, F+.03, RC], .235, .08, MARBLE, round=.2), ball("d", [0, F+.07, RC], [.44, .14, .44], ML)])]
    stone[6]["mode"] = "sub"
    wood = [corner("cols", [lathe("col", [0, 0, RC], [[.150, F+.08], [.152, 1.9], [.132, 4.20]], LAC), lathe("colu", [0, 0, RU], [[.125, 4.2], [.125, 5.5], [.112, 6.95]], LAC)])]
    paper, dl, dr, pl, pr = [], [], [], [], []
    def panels(n, half, y0, y1, ys0, yt, z, m, arch, door=False, py=.21):
        """A bay of m lattice leaves between two columns: y0..y1 the wall, ys0..yt the glazed part. Returns wood and paper shapes; door: the middle two leaves apart."""
        p = 2*half/m; w = p-.15; r = w/2; ytop = yt-(r if arch else 0)
        hole = lambda c: [grp("holes", [box("h", [0, (ys0+ytop)/2, z], [w, ytop-ys0, 1], c)]+([cyl("a", [0, ytop, z], r, 1, c, axis="z")] if arch else []), mode="sub", repeat=lin(m, 1, 1, p))]
        k = [grp("board", [bx("b", -half, half, y0, y1, z-.045, z+.045, LAC)]+hole(LT)+[
             box("recess", R([0, (y0+.10+ys0-.10)/2, z+.045]), R([w, ys0-y0-.20, .05]), LAC_D, mode="sub", repeat=lin(m, 1, 1, p)),
             box("leaf", [0, (y0+y1)/2, z], [.012, y1-y0+.1, .2], LAC_D, mode="seam", blend=.012, repeat=lin(m-1, 1, 1, p))])]
        ny = max(2, round((yt-ys0)/py)); hy = (yt-ys0)/ny
        bars = [box("mv", R([0, (ys0+yt)/2, z]), R([.026, yt-ys0+.06, .05]), LT, repeat=lin(3*m-1, 1, 1, p/3)), box("mh", R([0, (ys0+yt)/2, z]), R([2*half-.1, .026, .05]), LT, repeat=lin(1, ny-1, 1, 0, hy)),
                grp("boss", [box("sq", R([0, (ys0+ytop)/2, z]), [w*.50, w*.62, .066], LT), box("sqh", R([0, (ys0+ytop)/2, z]), [w*.50-.06, w*.62-.06, .2], LT, mode="sub")], repeat=lin(m, 1, 1, p))]
        sheet = [bx("paper", -half+.02, half-.02, ys0-.03, yt+.03, z-.012, z+.012, PAPER)]
        if not door: return k+bars, sheet
        # the two middle leaves, from the threshold to the wall's head, are layers of their own
        dy = y1-.02; out = []
        for s in (-1, 1):
            a, b = sorted((s*.006, s*(p-.008))); clip = lambda c: bx("own", a, b, y0+.02, dy-.02, z-.3, z+.3, c, mode="intersect")
            out.append(([grp("leaf", k+bars+[clip(LAC)]), cyl("ring", R([s*.075, y0+1.0, z+.05]), .045, .03, GOLD, axis="z", round=.3), cyl("ring_b", R([s*.075, y0+1.0, z-.05]), .045, .03, GOLD, axis="z", round=.3)], [grp("leaf", sheet+[clip(PAPER)])]))
        gap = lambda c: bx("doorway", -p, p, y0-.1, dy, z-.5, z+.5, c, mode="sub")
        return [grp("fixed", k+bars+[gap(LT)])], [grp("fixed", sheet+[gap(PAPER)])], out
    H1 = RC/2-.12; Z1 = AP-.03
    w, pa = panels("low", H1, F, 3.42, F+.86, 3.05, Z1, 4, True); wd, pd, leaves = panels("low", H1, F, 3.42, F+.86, 3.05, Z1, 4, True, door=True)
    wood += [six("wall1", w, skip=(3,)), turn("wall1_back", wd, 180)]; paper += [six("p1", pa, skip=(3,)), turn("p1_back", pd, 180)]
    ZR = AP+.13; b = RC/2+.02; n = 14
    rail = [bx("hand", -b, b, F+.74, F+.82, ZR-.05, ZR+.05, "#a23a2c", .2), bx("mid", -b, b, F+.56, F+.605, ZR-.03, ZR+.03, LAC), bx("mid2", -b, b, F+.34, F+.38, ZR-.028, ZR+.028, LAC), bx("low", -b, b, F+.08, F+.15, ZR-.04, ZR+.04, LAC),
            box("bal", [0, F+.40, ZR], [.036, .72, .045], LAC, repeat=lin(9, 1, 1, .32)), box("bal2", [0, F+.235, ZR], [.034, .25, .04], LAC, repeat=lin(8, 1, 1, .32)), box("post", [0, F+.40, ZR], [.075, .80, .08], LAC, repeat=lin(2, 1, 1, 2*b-.62))]
    wood += [six("rail", rail, skip=(3,)), turn("sill", [bx("sill", -H1, H1, F-.02, F+.02, Z1-.08, Z1+.08, LAC_D)], 180)]
    # lower skirt roof, upper storey, top roof
    t1, w1, y1 = hexroof(3.86, 2.62, 3.78, .42, GREY, ai=AU+.02, pitch=.28, r=.068, sag=1.35, drip=False)
    yf = y1(0, AU)+.02
    H2 = RU/2-.10; Z2 = AU-.03
    w, pa = panels("up", H2, yf-.25, 6.42, yf+.42, 6.08, Z2, 4, False, py=.19); wood += [six("wall2", w), six("sill2", [bx("s", -RU/2, RU/2, yf+.02, yf+.13, AU-.08, AU+.10, "#a23a2c", .1), bx("s2", -H2, H2, yf+.30, yf+.35, Z2, AU+.03, LT)])]; paper += [six("p2", pa)]
    wood += [grp("floor2", [hexa("f", 4.36, 4.50, AU-.02, "#7a4a34"), bx("hatch", -.45, .45, 4, 5, -1.55, .55, "#5a3426", mode="sub")])]
    ys0, ys1, zs0, zs1 = F, 4.42, 1.62, -1.50; m = 11
    wood += [rod("string", (.42, ys0-.02, zs0), (.42, ys1, zs1), .05, "#7a4a34", .05, mirror="x")]+[box(f"tread{i}", R([0, ys0+(ys1-ys0)*(i+.6)/m, zs0+(zs1-zs0)*(i+.6)/m]), [.84, .045, .24], "#8a5a40", round=.05) for i in range(m)]
    t2, w2, y2 = hexroof(3.12, 2.45, 6.76, .40, GREY, pitch=.28, r=.068, drip=False)
    b1, u1, g1 = beams(AP, RC, 3.40, 3.68, y1(0, AP)-.10); b2, u2, g2 = beams(AU, RU, 6.40, 6.64, y2(0, AU)-.10)
    ya = y2(0, 0); beam = [six("beam1", b1), six("beam2", b2)]
    beam += [turn(f"tie{a}", [box("tie", [0, 6.74, 0], [.16, .20, 2*RU-.1], GRN, round=.05)], a) for a in (30, 90, 150)]+[cyl("king", [0, r4((6.5+ya-.1)/2), 0], .12, ya-.1-6.5, GRN), ball("bud", [0, 6.48, 0], [.26, .24, .26], "#56957b")]
    tile = t1+t2+finial(ya-.02, 1.0, "#6c7072", "#7d8283")
    p = 2*H1/4; mats = {"Stone": M("marble"), "Wood": lum(hollow=True), "Paper": M("paper"), "Wood_beam": PT(), "Wood_blue": PT(), "Gilt": M("gold", hollow=True), "Tile": M("roof_tile", hollow=True), "Wood_roof": lum()}
    lay, parts = [], {}
    for (kw, kp), nm, s in zip(leaves, ("l", "r"), (-1, 1)):
        mats[f"Wood_door_{nm}"] = lum(); mats[f"Paper_door_{nm}"] = M("paper")
        lay += [L(f"Wood_door_{nm}", [turn("back", kw, 180)], .35), L(f"Paper_door_{nm}", [turn("back", kp, 180)], .9)]
        parts[f"door_{nm}"] = {"layers": [f"Wood_door_{nm}", f"Paper_door_{nm}"], "joint": "hinge", "pivot": R([-s*p, F, -Z1]), "axis": [0, 1, 0]}
    about = ("Mass: a six-sided two-storey pavilion for a lake: a marble deck .72 m up (the height of the zigzag bridge) on stone piers round a dark stone core, no water. Below six red columns 3.1 m apart with bays of four arched lattice leaves over panelled feet and a fretted balustrade; the back bay is open to a bridge "
             "and has a double door. A stair inside goes up through a hatch to the smaller upper storey, lattice windows all round. Two roofs of grey tile rows, each one concave face repeated six times, with lifted eaves, horned hips, painted lintels and bracket blocks; a ball finial.")
    return about, tags("pavilion", ["lake pavilion", "water pavilion", "two storey pavilion", "chinese pavilion", "teahouse", "garden tower"], "water", mats, parts=parts, setting=["garden", "palace"]), \
        [L("Stone", stone, .75), L("Wood", wood, .35), L("Paper", paper, .9), L("Wood_beam", beam, .5), L("Wood_blue", [six("b1", u1), six("b2", u2)], .5), L("Gilt", [six("g1", g1), six("g2", g2)], .3, .8), L("Tile", tile, .45), L("Wood_roof", w1+w2, .6)]+lay
GREY = (TILE, TILE_L, TILE_D)

# ================================================================ junk
def tilt(n, kids, rot, at=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=[r4(a) for a in rot], **k)
@design(CH+"props/vehicles/junk")
def junk():
    H1, H2, HD, DK, RED, GR2 = "#74482b", "#85563a", "#4a2e1d", "#a1784d", "#94342a", "#3b7460"
    RR = 16.4; PH = 11; YS = 1.62; ZS = .9; RS = 11.5; sheer = lambda z: YS+RS-math.sqrt(RS*RS-(z-ZS)**2)
    a0 = 1.72
    def hull(n, g, c, bot=0, ends=True, lim=False, **k):
        q = [cyl("p", R([(a0+g)-RR*cos(PH), YS+RR*sin(PH), 0]), RR, 8.4, c), cyl("p2", R([RR*cos(PH)-(a0+g), YS+RR*sin(PH), 0]), RR, 8.4, c, mode="intersect")]
        q[0]["rotate"] = [0, 0, -PH]; q[1]["rotate"] = [0, 0, PH]
        q.append(cyl("rocker", R([0, 12.2-g*.9+bot, .2]), 12.2, 9, c, axis="x", mode="intersect", blend=.34))
        if ends: q += [tilt("bow", [box("b", [0, 0, -10], [20, 20, 20], c)], (32, 0, 0), (0, 2.5, 5.62+g), mode="intersect"), tilt("stern", [box("b", [0, 0, 10], [20, 20, 20], c)], (-10, 0, 0), (0, 3.4, -5.72-g), mode="intersect")]
        if lim: q.append(bx("lim", -3, 3, -.5, 4.2, -7, 7, c, mode="intersect"))      # keeps the measured bounds tight
        return grp(n, q, **k)
    halfb = lambda z, y=None: a0-RR+math.sqrt(RR*RR-z*z)+((y if y is not None else sheer(z))-YS)*math.tan(math.radians(PH))
    above = lambda d, c, mode="sub": cyl("sheer", R([0, YS+RS+d, ZS]), RS, 9, c, axis="x", mode=mode)
    def wale(n, d0, d1, g, c):   # a rubbing strake that follows the sheer, from d0 to d1 above it
        return grp(n, [hull("o", g, c, lim=True), hull("in", -.05, c, mode="sub"), grp("band", [cyl("lo", R([0, YS+RS+d0, ZS]), RS, 9, c, axis="x"), above(d1, c)], mode="intersect")])
    Y1, YP, YF = 1.22, 2.80, 1.72; ZP, ZF = -2.35, 3.75
    well = grp("well", [grp("rooms", [bx("mid", -4, 4, Y1-.04, 9, ZP, ZF+.01, DK), bx("fore", -4, 4, YF-.04, 9, ZF, 9, DK), bx("aft", -4, 4, YP-.04, 9, -9, ZP+.01, DK), bx("cabin", -.34, .34, Y1-.04, Y1+1.35, ZP-1.0, ZP+.02, "#2c1b12"), bx("cabin_w", -1.12, 1.12, Y1+.62, Y1+1.14, ZP-.10, ZP+.02, "#2c1b12")]), grp("in", [hull("i", -.11, DK)], mode="intersect")], mode="sub")
    lines = [cyl(f"line{i}", R([0, YS+RS-d, ZS]), RS, 9, HD, axis="x", mode="seam", blend=.018) for i, d in enumerate((.48, .72, .96, 1.20))]
    wood = [grp("Hull", [hull("shell", 0, H1, lim=True), above(0, H1), *lines, well]), wale("wale", -.36, -.20, .075, H2), wale("wale2", -.88, -.76, .05, HD)]
    rail = grp("gunwale", [hull("o", .07, H2, lim=True), hull("i", -.15, H2, mode="sub"), grp("band", [cyl("lo", R([0, YS+RS-.13, ZS]), RS, 9, H2, axis="x"), above(.07, H2)], mode="intersect")]); wood.append(rail)
    wood.append(grp("deck_lines", [bx("d", -2, 2, Y1-.08, Y1, ZP, ZF, DK), bx("df", -2, 2, YF-.08, YF, ZF, 6, DK), box("g", [0, Y1, 0], [.014, .05, 7.5], HD, mode="sub", repeat=lin(13, 1, 1, .235)), box("gf", [0, YF, 5], [.014, .05, 2.5], HD, mode="sub", repeat=lin(13, 1, 1, .235)), hull("fit", -.10, DK, mode="intersect")]))
    # frames showing inside the bulwark
    wood.append(grp("frames", [box("f", [0, 1.6, .75], [5, 1.2, .10], H2, repeat=lin(1, 1, 8, 0, 0, .74)), hull("fit", -.09, H2, mode="intersect"), hull("in", -.20, H2, mode="sub"), above(-.03, H2)]))
    # after house: its sides stand on the sheer, a doorway and windows to the deck, the poop deck over it
    house = [grp("house", [bx("h", -4, 4, Y1-.05, YP-.08, -5.3, ZP+.04, "#8a5a3a"), hull("fit", -.115, "#8a5a3a", mode="intersect"), bx("door", -.34, .34, Y1, Y1+1.35, ZP-1.0, ZP+.2, "#2c1b12", mode="sub"),
                           box("win", R([.86, Y1+.88, ZP]), [.52, .52, .20], "#2c1b12", mode="sub", mirror="x"), box("winside", R([0, 2.42, -3.05]), [6, .32, .46], "#2c1b12", mode="sub", repeat=lin(1, 1, 2, 0, 0, .8)) if False else box("vj", [0, 2, ZP], [.012, 3, .3], HD, mode="seam", blend=.012, repeat=lin(9, 1, 1, .30))]),
             grp("lat", [box("lv", R([.86, Y1+.88, ZP-.04]), [.035, .54, .05], H2, repeat=lin(3, 1, 1, .13)), box("lh", R([.86, Y1+.88, ZP-.04]), [.54, .035, .05], H2, repeat=lin(1, 3, 1, 0, .13))], mirror="x"),
             grp("poopdeck", [bx("p", -4, 4, YP-.12, YP, -5.45, ZP+.32, DK), box("g", [0, YP, -4], [.014, .05, 6], HD, mode="sub", repeat=lin(13, 1, 1, .235)), hull("fit", .02, DK, ends=False, mode="intersect")])]
    wood += house
    # poop rail
    pts = [(halfb(z, YP)-.06, z) for z in (ZP+.26, -3.15, -3.9, -4.6)]
    for i, (x, z) in enumerate(pts): wood.append(rod(f"rp{i}", (x, YP-.05, z), (x+.05, max(YP+.72, sheer(z)+.35), z), .045, H2, .2, mirror="x"))
    wood += [spl("rtop", [(x+.05, max(YP+.72, sheer(z)+.35), z, .055) for x, z in pts]+[(halfb(-5.4, 3.6)-.02, sheer(-5.4)+.42, -5.45, .055)], RED, mirror="x"),
             spl("rmid", [(x+.025, YP+.36, z, .032) for x, z in pts], H2, mirror="x"), rod("front_rail", (-pts[0][0]-.05, YP+.72, ZP+.26), (pts[0][0]+.05, YP+.72, ZP+.26), .05, RED, .2), rod("front_mid", (-pts[0][0], YP+.36, ZP+.26), (pts[0][0], YP+.36, ZP+.26), .032, H2),
             box("fr_post", [0, YP+.34, ZP+.26], [.07, .76, .07], H2, repeat=lin(2, 1, 1, .95))]
    st = 6; wood += [rod("lad", (-.62, Y1, ZP+.95), (-.62, YP+.02, ZP+.34), .04, H2, .1), rod("lad2", (-1.12, Y1, ZP+.95), (-1.12, YP+.02, ZP+.34), .04, H2, .1)]
    wood += [box(f"rung{i}", R([-.87, Y1+(YP-Y1)*(i+.7)/st, ZP+.95-.61*(i+.7)/st]), [.52, .05, .16], DK) for i in range(st-1)]
    # hatch, windlass, mast steps, bitts, stem beam
    wood += [bx("coam", -.62, .62, Y1-.02, Y1+.24, -1.35, -.05, H2, .05), box("hatch", [0, Y1+.27, -.70], [1.36, .10, 1.42], "#8f6540", round=.1), box("hbat", [0, Y1+.33, -.70], [1.30, .05, .07], HD, repeat=lin(1, 1, 3, 0, 0, .44)),
             cyl("windlass", [0, YF+.42, 4.55], .13, 1.30, DK, axis="x", round=.1), grp("wbars", [box("wb", [0, YF+.42, 4.55], [.05, .62, .05], H2, rotate=[a, 0, 0]) for a in (20, 110)], repeat=lin(2, 1, 1, .74)), bx("wcheek", .60, .74, YF-.05, YF+.66, 4.38, 4.72, H2, .15, mirror="x"),
             box("stern_beam", R([0, 3.93, -5.86]), [2.22, .20, .24], H2, round=.2), box("bow_beam", R([0, 2.62, 5.36]), [2.1, .17, .22], H2, round=.2), rod("bitt", (.52, 2.4, 5.2), (.52, 2.98, 5.2), .07, HD, .3, mirror="x")]
    # painted trim: bow panel, eyes, stern board
    bowp = tilt("bowp", [grp("t", [S("prism", "x", [0, 0, 0], [1, 1, 1], RED)]) if False else box("pan", [0, -.62, .0], [1.16, .72, .07], RED, round=.05), box("pin", [0, -.62, .02], [.96, .52, .07], GR2, round=.05), cyl("sun", [0, -.62, .03], .19, .09, "#d9b45a", axis="z", round=.2)], (32, 0, 0), (0, 2.5, 5.62))
    zs = -5.72; stern = tilt("sternp", [box("frame", [0, -.72, 0], [1.62, 1.10, .08], RED, round=.05), box("field", [0, -.72, -.02], [1.40, .88, .08], GR2, round=.04), cyl("disc", [0, -.72, -.03], .33, .10, "#d9b45a", axis="z", round=.1), cyl("disc2", [0, -.72, -.04], .25, .10, RED, axis="z"),
                                       grp("petals", [ball("pt", [0, 0, 0], [.10, .22, .12], "#d9b45a")], at=[0, -.72, -.08], repeat=rad(6, .12, "z")), ball("cloud", [.52, -.72, -.05], [.22, .50, .09], "#d9b45a", mirror="x")], (-10, 0, 0), (0, 3.4, zs))
    ze = 4.55; ye = 1.98; xe = halfb(ze, ye); ny = math.degrees(math.asin(ze/RR)); paint = [bowp, stern]
    eye = tilt("eye", [cyl("white", [0, 0, 0], .25, .10, "#e2dccb", axis="z", round=.2), cyl("iris", [0, -.02, .03], .13, .10, "#23211f", axis="z", round=.2), cyl("rim", [0, 0, -.09], .29, .24, RED, axis="z", round=.1)], (0, 90-ny, 0), (xe+.05, ye, ze+.015))
    paint.append(grp("eyes", [tilt("lean", [], (0, 0, 0))] if False else [eye], mirror="x"))
    paint.append(wale("stripe", -.195, -.055, .022, RED))
    # rudder: a deep plank blade with diamond holes, its stock through the poop
    zr = -5.68; rd = [rod("stock", (0, .25, zr+.42), (0, 3.62, zr-.30), .085, HD, .2), tilt("blade", [box("b", [0, 0, 0], [.12, 1.95, 1.05], H2, round=.06), box("j", [0, 0, 0], [.2, 3, .012], HD, mode="seam", blend=.014, repeat=lin(1, 1, 3, 0, 0, .27)),
             *[box(f"hole{i}", [0, y, z], [.5, .13, .13], HD, rotate=[45, 0, 0], mode="sub") for i, (y, z) in enumerate(((.5, .22), (.5, -.22), (.12, 0), (-.26, .22), (-.26, -.22), (-.62, 0)))], box("strap", [0, 0, 0], [.17, .09, 1.07], "#565a5f", repeat=lin(1, 2, 1, 0, 1.6))], (-12, 0, 0), (0, .98, zr-.30)),
             rod("tiller", (0, 3.50, zr-.26), (0, 3.62, -4.35), .05, H2, .3)]
    # sails: u aft from the luff, v up; battens fan out to the yard; each panel is a shallow arc of cloth between two battens
    CL, CL2, BAM = ("#c0633b", "#c96e44"), "#a04d2c", "#c9a75e"
    masts, cloth, bam, ropes, parts = [], {}, {}, [], {}
    def sail(tag, zm, y0, s, turn_, lean, mast_h, base_y, sheet):
        ch = 3.75*s; n = 7; vs = [0, .78, 1.55, 2.32, 3.08, 3.82, 4.55, 5.22]; th = [2, 5, 8, 11.5, 15.5, 20.5, 27, 37]; Rl, cu, cv = 4.75*s, -.75*s, 3.2*s; ul = -1.0*s
        P0 = [np.array([0, v*s]) for v in vs]
        def end(i):
            d = np.array([cos(th[i]), sin(th[i])]); q = P0[i]-np.array([cu, cv]); b = q@d; t = -b+math.sqrt(b*b-(q@q-Rl*Rl)); return P0[i]+d*t
        E = [end(i) for i in range(n+1)]; W = lambda p, x=0: (x, p[1], -(p[0]+ul))   # sail frame: mast at u = 1.0 s behind the luff
        k = []
        for i in range(n):
            mid = (th[i]+th[i+1])/2; pm = (P0[i]+P0[i+1])/2; h = .92*s; sag = .10*s; r = h*h/(8*sag)+sag/2
            # half planes: under batten i+1 and over batten i
            up = lambda nm, p, a, sg: tilt(nm, [box("b", [0, sg*5, 0], [4, 10, 40], CL[i % 2])], (a, 0, 0), W(p), mode="intersect")
            arc = tilt("arc", [cyl("o", R([sag-r, 0, -2.4*s]), r, 5.6*s, CL[i % 2], axis="z"), cyl("i", R([sag-r, 0, -2.4*s]), r-.055, 9*s, CL[i % 2], axis="z", mode="sub"), box("half", [.97, 0, 0], [2.0, 3, 20], CL[i % 2], mode="intersect")], (mid, 0, 0), W(pm))
            k.append(grp(f"panel{i}", [arc, up("over", P0[i], th[i], 1), up("under", P0[i+1], th[i+1], -1)]))
        k.append(grp("outline", [cyl("leech", R([0, cv, -(cu+ul)]), Rl, 3, CL2, axis="x"), box("luff", R([0, 3*s, -(10+ul)]), [3, 30, 20], CL2, mode="intersect")], mode="intersect"))
        b = [rod(f"bat{i}", W(P0[i]+(P0[i]-E[i])*.03), W(E[i]+(E[i]-P0[i])*.02), (.045 if 0 < i < n else .075)*(.6+.4*s), BAM if i < n else "#8a5c3c", .4) for i in range(n+1)]
        b += [spl("luff_rope", [(*W(p), .045) for p in P0], "#b89a66"), spl("leech_rope", [(*W(p), .045) for p in E], "#b89a66")]
        f = lambda kids: [tilt(tag, [tilt("turned", [grp("sail", kids, at=[0, y0-base_y, .0])], (0, turn_, 0))], (lean, 0, 0), (0, base_y, zm))]
        cloth[tag], bam[tag] = f(k), f(b)
        M_ = lambda p: np.array([0, base_y, zm])+rotm(lean, turn_)@(np.array(p)+np.array([0, y0-base_y, 0]))
        top = np.array([0, base_y, zm])+rotm(lean, 0)@np.array([0, mast_h, 0]); foot = np.array([0, base_y-.3, zm])
        rm = .15*(.55+.45*s); off = rotm(lean, turn_)@np.array([-.09-rm, 0, 0])
        masts.append(rod(f"mast_{tag}", foot+off, top+off, rm, "#8a6340", .15)); masts.append(ball(f"truck_{tag}", R(top+off), [rm*2.7, rm*2.0, rm*2.7], HD))
        masts.append(cyl(f"step_{tag}", R([off[0], base_y+.05, zm+off[2]]), rm*1.8, .16, H2, round=.2))
        for i in range(1, n+1, 2):   # parrels: a rope hoop round the mast at every second batten
            t = -ul/cos(th[i]); p = M_(W(P0[i]+np.array([cos(th[i]), sin(th[i])])*t)); ropes.append(cyl(f"par_{tag}{i}", R(p+off*.8), rm*1.35, .06, "#b89a66", round=.5, rotate=[lean, 0, 0]))
        eu = np.array(sheet); ropes.append(ball(f"block_{tag}", R(eu), [.12, .24, .12], HD))
        for i in range(0, 5, 2): ropes.append(rod(f"sheet_{tag}{i}", M_(W(E[i])), eu, .042, "#b89a66"))
        ropes.append(rod(f"fall_{tag}", eu, eu+np.array([0, -sheet_drop[tag], .12]), .042, "#b89a66"))
        parts[f"sail_{tag}"] = {"layers": [f"Cloth_{tag}", f"Bamboo_{tag}"], "joint": "hinge", "pivot": R([0, base_y, zm]), "axis": R(rotm(lean, 0)@np.array([0, 1, 0]))}
    def rotm(a, b):
        ca, sa, cb, sb = cos(a), sin(a), cos(b), sin(b); Rx = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]); Ry = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]); return Ry@Rx if ORDER else Rx@Ry
    ORDER = False; sheet_drop = {"main": .62, "fore": 1.1, "mizzen": .9}
    sail("main", .95, 3.10, 1.0, -30, -1.5, 9.0, Y1, (.95, 3.6, -3.0)); sail("fore", 4.15, 2.95, .70, -34, 6, 6.6, YF, (1.15, 2.5, 1.35)); sail("mizzen", -3.95, 3.95, .56, -26, -4, 5.0, YP, (.75, 3.85, -5.45))
    wood += masts
    mats = {"Wood": M("lumber", hollow=True), "Wood_paint": PT(), "Wood_rudder": M("lumber"), "Rope": M("rope")}; lay = [L("Wood", wood, .7), L("Wood_paint", paint, .5), L("Wood_rudder", rd, .7), L("Rope", ropes, .95)]
    for t in ("main", "fore", "mizzen"):
        mats[f"Cloth_{t}"] = M("canvas"); mats[f"Bamboo_{t}"] = M("bamboo"); lay += [L(f"Cloth_{t}", cloth[t], .95), L(f"Bamboo_{t}", bam[t], .6)]
    parts["rudder"] = {"layers": ["Wood_rudder"], "joint": "hinge", "pivot": R([0, .25, zr+.42]), "axis": R(np.array([0, 3.37, -.72])/math.hypot(3.37, .72))}
    about = ("Mass: a sea-going junk 12 m long, bow toward +z: one flat-bottomed flared hull (two leaning cylinders clipped by a rocker), cut off by a raked flat bow and stern board, its sheer an arc that climbs to a high stern. Cut: a decked well with bulwarks, frames and plank lines. Wales and a painted stripe are the same hull "
             "a little larger between two arcs. After house with doorway and lattice windows, poop with rails and ladder, hatch, windlass, painted eyes and a carved stern board. Three pole masts carry fan-shaped lug sails: seven bellied cloth panels between bamboo battens, with parrels and sheets, each sail turning on its mast. A pierced hanging rudder with a tiller.")
    return about, tags("ship", ["junk", "chinese junk", "sailing ship", "junk boat", "trading ship", "pirate junk"], "water", mats, parts=parts, setting=["harbour", "ship"]), lay

# ================================================================ crane on a tortoise
BZ, BZ_D, BZ_L, BZ_DD = "#86703f", "#64522d", "#9d8650", "#463a22"
def scutes(n, ell, half, table, c, steps=((1, .014), (.66, .026), (.32, .036))):
    """Six-sided plates standing on an ellipsoid (centre ell, half sizes half): table [(x angle, z along, wide, long, mirrored)]. Each step: a share of the size, a height."""
    from people import basis
    out = []; e, h = np.array(ell, float), np.array(half, float)
    for j, (f, g) in enumerate(steps):
        k = []
        for i, (ax, zz, w, l, m) in enumerate(table):
            r = math.sqrt(max(0, 1-zz*zz)); q = np.array([r*sin(ax), r*cos(ax), zz]); nn = q/h; nn /= np.linalg.norm(nn); M = basis(nn, (0, 0, 1))
            k.append(S("polygon", f"s{i}", R(e+q*h), R([w*f, .16, l*f]), c[j], points=6, rotate=h_euler(M), **({"mirror": "x"} if m else {})))
        k.append(ball("skin", R(e), R(2*(h+g)), c[j], mode="intersect")); out.append(grp(f"{n}{j}", k))
    return out
def h_euler(M):
    from he01 import euler
    return euler(M)
@design(CH+"props/statues/statue_crane")
def statue_crane():
    import beasts as B
    from redo13 import plate, plume, leg_bird
    from redo48 import wing_rows, rows_on
    m_ = dict(mirror="x"); C, D, LT, DD = BZ, BZ_D, BZ_L, BZ_DD; Y0 = .09
    stone = [bx("low", -.52, .52, 0, .035, -.63, .67, MARBLE_D, .1), bx("slab", -.49, .49, .03, Y0, -.60, .64, MARBLE, .12)]
    # tortoise
    ec, hf = (0, .295, -.02), (.345, .225, .455)
    tort = [grp("shell", [ball("dome", ec, [2*q for q in hf], D), bx("cut", -1, 1, -1, .245, -1, 1, D, mode="sub")]), 
            grp("rim", [ball("brim", [0, .262, -.02], [.80, .11, 1.04], C), box("gap", [0, .262, -.02], [.012, .2, .34], DD, mode="seam", blend=.008, repeat=rad(24, .45))]),
            ball("belly", [0, .205, -.02], [.60, .16, .84], C)]
    tab = [(0, -.80, .17, .17, 0), (0, -.41, .235, .205, 0), (0, 0, .25, .205, 0), (0, .41, .235, .205, 0), (0, .80, .17, .17, 0), (46, -.62, .235, .215, 1), (50, -.205, .255, .21, 1), (50, .205, .255, .21, 1), (46, .62, .235, .215, 1)]
    tort += scutes("scute", ec, hf, tab, (C, LT, C))
    tort += [grp("limbs", [spl("fore", [(.20, .24, .30, .10), (.32, .225, .37, .086), (.375, .165, .43, .070), (.385, .125, .45, .060)], C, .02), ball("fpaw", [.390, .118, .468], [.13, .075, .15], C, blend=.025),
                           spl("hind", [(.20, .22, -.36, .10), (.31, .20, -.43, .080), (.345, .145, -.47, .066), (.35, .12, -.47, .058)], C, .02), ball("hpaw", [.355, .115, -.462], [.125, .07, .14], C, blend=.025)], **m_)]
    for nm, x, z in (("f", .39, .535), ("h", .355, -.398)):
        for i, dx in enumerate((-.042, -.014, .014, .042)): tort.append(spl(f"claw{nm}{i}", [(x+dx, .118, z-.018-abs(dx)*.4, .016), (x+dx*1.15, .108, z+.012-abs(dx)*.5, .013), (x+dx*1.2, .096, z+.030-abs(dx)*.5, .008)], LT, **m_))
    for i, (x, y, z) in enumerate(((.355, .235, .425), (.40, .20, .435), (.36, .19, .475), (.405, .165, .47))): tort.append(ball(f"scale{i}", [x, y, z], [.05, .042, .035], LT, rotate=[-20, 40, 0], **m_))
    HT = (0, .475, .635)
    head = [ball("skull", [0, 0, 0], [.165, .140, .20], C), ball("snout", [0, -.012, .085], [.125, .105, .125], C, blend=.035), ball("cheek", [.05, -.02, .0], [.09, .09, .13], C, blend=.02, **m_), ball("brow", [.045, .045, .045], [.07, .04, .11], LT, rotate=[8, -14, 0], blend=.012, **m_),
            spl("mouth", [(0, -.030, .152, .007), (.040, -.030, .132, .007), (.068, -.026, .085, .007), (.080, -.006, .030, .006)], DD, mode="sub", **m_), ball("socket", [.066, .016, .070], [.040, .044, .05], D, mode="sub", **m_), ball("nostril", [.018, .012, .145], [.012, .012, .02], DD, mode="sub", **m_)]
    tort += [spl("neck", [(0, .27, .34, .115), (0, .315, .48, .098), (0, .395, .57, .082), (0, .455, .615, .074)], C, .03), *[cyl(f"fold{i}", [0, y, z], r, .014, D, round=.9, rotate=[a, 0, 0]) for i, (y, z, r, a) in enumerate(((.312, .475, .102, 58), (.352, .525, .094, 46), (.394, .567, .087, 36)))],
             grp("Head", head+[ball("eye", [.062, .016, .070], [.034, .038, .040], LT, **m_)], at=HT, rotate=[-8, 0, 0]),
             spl("tail", [(0, .235, -.46, .055), (.02, .20, -.55, .036), (.05, .17, -.61, .022), (.08, .165, -.645, .010)], C)]
    # crane, drawn from the shell's crest up
    UP = .500
    core = [ball("body", [0, .72, -.06], [.255, .29, .57], C, rotate=[-26, 0, 0]), ball("breast", [0, .80, .085], [.215, .25, .24], C, blend=.07)]
    rear = [spl("rump", [(0, .66, -.20, .10), (0, .575, -.32, .065), (0, .52, -.40, .035)], C, .05)]
    neck = [spl("neck", [(0, .84, .12, .090), (0, .955, .205, .062), (0, 1.065, .215, .048), (0, 1.175, .170, .040), (0, 1.29, .130, .036), (0, 1.395, .140, .035), (0, 1.445, .165, .036)], C, .05)]
    th = [spl(f"thigh{q}", [(sg*.055, .66, .03+dz, .085), (sg*.066, .54, .02+dz, .050), (sg*.070, .42, -.005+dz, .026), (sg*.070, .335, -.03+dz, .020)], C, .03) for q, sg, dz in (("L", 1, .035), ("R", -1, -.03))]
    body = [*core, *rear, *neck, *th]; F = B.Hide(body)
    wing = ball("wing", [.108, .715, -.095], [.095, .275, .60], C, rotate=[-27, -5, 5], blend=.015); Fw = B.Hide([*body, wing, {**wing, "mirror": "x"}])
    al = lambda c, n: [B.shade(c, (1.0, 1.13)[i % 2]) for i in range(n)]
    fw = wing_rows(Fw, (.125, .845), 28, [("primary", .37, [-.055, -.018, .020, .058, .092], .050, [.29, .30, .29, .27, .23], .015, al(D, 5), None, 0, .15, 0), ("secondary", .255, [-.080, -.035, .010, .055, .098], .060, [.22, .23, .23, .22, .19], .017, al(C, 5), None, 2, .2, .3),
        ("greater", .155, [-.088, -.040, .008, .056, .100], .064, .155, .017, al(LT, 5), None, 5, .35, .35), ("median", .065, [-.070, -.020, .030, .078], .066, .130, .017, al(C, 4), None, 7, .35, .35), ("lesser", -.015, [-.036, .010, .052], .064, .110, .017, al(LT, 3), None, 8, .35, .3)])
    crane = [*body, {**wing, "mirror": "x"}, grp("feathers", fw, **m_)]
    crane += rows_on("breast", F, [(B.front, .865, (-.055, 0, .055)), (B.front, .80, (-.075, -.025, .025, .075)), (B.front, .735, (-.055, 0, .055)), (B.front, .67, (-.07, -.023, .023, .07))], lambda x: (x*.6, -1, -.15), .066, .095, .014, C, None, 7, .45, (1.12, .96))
    crane += rows_on("back", F, [(B.over, -.02, (-.05, 0, .05)), (B.over, -.12, (-.045, 0, .045))], lambda x: (x*.5, -.4, -1), .066, .12, .015, LT, None, 6, .4, (1.0, .9))
    # drooping plumes over the tail
    for i, (x, dx, ln) in enumerate(((0, 0, .27), (.035, .10, .27), (.068, .20, .24))): crane.append(plate(f"tail{i}", (x, .565-.01*i, -.30), (dx, -.95, -.80), (dx*.5, .8, -.95), .060, ln, .016, B.shade(D, (1, 1.15)[i % 2]), **({} if i == 0 else m_)))
    for i, (x, dx, h) in enumerate(((.018, .01, .02), (.050, .03, .0), (.080, .05, -.025))): crane.append(spl(f"plume{i}", [(x, .69+h, -.27, .020), (x+dx*.4, .67+h, -.38, .024), (x+dx, .59+h, -.47, .021), (x+dx*1.4, .48+h, -.505, .012), (x+dx*1.5, .42+h, -.485, .010)], al(LT, 3)[i], **m_))
    at, ro = (0, 1.468, .195), (-8, 14, 0)
    hd = [ball("skull", [0, 0, 0], [.088, .088, .135], C), ball("lore", [0, -.004, .055], [.056, .054, .10], C, blend=.02), grp("crown", [ball("cap", [0, .012, .005], [.082, .086, .125], LT), box("up", [0, .10, 0], [.3, .15, .3], LT, mode="intersect")]),
          ball("socket", [.040, .010, .034], [.022, .030, .034], D, mode="sub", **m_), ball("eye", [.034, .010, .034], [.022, .022, .024], LT, **m_),
          spl("upper", [(0, .004, .085, .026), (0, .004, .160, .018), (0, .002, .245, .013), (0, .000, .310, .010)], D), spl("lower", [(0, -.016, .080, .020), (0, -.019, .160, .013), (0, -.017, .235, .010), (0, -.015, .292, .010)], D)]
    crane.append(grp("Head", hd, at=at, rotate=list(ro)))
    for q, sg, dz in (("L", 1, .035), ("R", -1, -.03)):
        a, b = leg_bird("leg"+q, (sg*.070, .325, -.032+dz), (sg*.070, .045, .012+dz), .0165, [(.115, 34+sg*4), (.135, sg*3), (.115, -34+sg*4)], D, LT, 6, back=.6); crane += a+b
    bronze = [grp("Tortoise", tort), grp("Crane", crane, at=[0, UP, 0])]
    hy = np.array(at)+np.array([0, .030+UP, 0])
    about = ("Mass: a bronze crane standing on the back of a tortoise, on a thin marble slab. Tortoise: a low dome with a scalloped brim, its horn plates six-sided prisms clipped by three inflated copies of the dome, stepped like carved plates; bent legs with claws, a raised wrinkled neck. Crane: slender raised body, S-shaped neck, long ringed legs with knobbed hocks and spread toes, "
             "folded wings in five rows of cast feathers, breast and back feathers, plumes drooping over the tail, a raised crown patch and a long straight bill. Mirrored except the legs and the tortoise's tail.")
    return about, tags("statue", ["crane statue", "bronze crane", "tortoise statue", "bird statue", "longevity statue", "palace ornament"], "ground", {"Bronze": M("bronze", hollow=True), "Stone": M("marble")}, depicts="crane", setting=["palace", "garden", "temple"],
        sockets={"head": {"takes": "head", "at": R(hy), "size": .082, "front": R([sin(14), 0, cos(14)])}}), [L("Bronze", bronze, .38, .85), L("Stone", stone, .75)]

# ================================================================ terracotta warrior
def plates_on(F, n, table, size, c, tilt=5, mirror=True, lift=0):
    """Lamellae on a surface F (people.SDF): table [(origin, direction, up)] rays; each plate's lower edge stands off over the next row. Those on x 0 are not mirrored."""
    from he01 import frame
    O = [t[0] for t in table]; D = [t[1] for t in table]; P, N = F.hits(O, D); k = []
    for i, (q, nn, t) in enumerate(zip(P, N, table)):
        k.append(box(f"{n}{i}", R(q+nn*lift), size, c[i % len(c)], round=.25, rotate=frame(nn, np.array(t[2], float)+[0, 0, .03], -tilt), **({"mirror": "x"} if mirror and abs(q[0]) > .01 else {})))
    return k
@design(CH+"props/statues/warrior_terracotta")
def warrior_terracotta():
    import people as Q
    from people import Person, Tube, SDF, Coat, skirt, bigger, field_of_pins, hair_cap, put, basis, V, unit
    SK, ROBE, ARM, ARM2, HR, DK, SL = "#b58d6b", "#a47a5a", "#97705a", "#a07a62", "#8a6650", "#6d4c3a", "#9b7253"; UP = .045
    P = Person(1.80, "m", 1.06, chest=(0, 0, 0), head=(2, -7, 0), feet=dict(R=dict(at=(-.105, -.01), yaw=-13), L=dict(at=(.105, .02), yaw=13)),
               hands=dict(R=dict(grip=(-.285, 1.02, .235), along=(0, 1, .06), r=.020, fwd=(.10, -.12, 1)), L=dict(at=(.300, .845, .055), fwd=(.02, -1, .10), palm=(-1, .02, -.15), pose="rest")), elbows=dict(R=(-.5, -.3, -1), L=(.6, -.2, -1)))
    P.report()
    skin = P.face(SK, lip=SK, eye=SK, white=SK, dark=DK, eye_h=.62, nose=.92, nose_w=1.10, cheeks=1.10, brow=.9, wide=1.03, jaw=1.06)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)+[P.brows(HR, .9, -.1)]
    z = P.zf; tash = P.headgrp("Moustache", [spl("tash", [(.010, .262, z(.01, .262)+.010, .014), (.060, .256, z(.06, .256)+.010, .018), (.112, .236, z(.112, .236)+.008, .014), (.150, .246, z(.15, .24)+.004, .010)], HR, mirror="x"), ball("tuft", [0, .125, z(0, .125)+.0, ], [.070, .085, .040], HR)])
    # hair: combed back, a flat plait round the back, the knot to the figure's right
    hair = [P.headgrp("Hair", hair_cap(HR, DK, grow=.040, line=.83, temple=.26, back=.12, part=None, strands=7)),
            P.headgrp("Knot", [lathe("knot", [0, 0, 0], [[.075, -.12], [.085, -.07], [.150, -.02], [.172, .05], [.155, .12], [.095, .17], [0, .19]], HR), cyl("band", [0, -.075, 0], .108, .055, SL, round=.5), box("wrap", [0, .07, 0], [.030, .26, .4], DK, mode="seam", blend=.012, repeat=rad(4, .06)),
                               spl("ribbon", [(.02, -.08, -.10, .022), (.05, -.13, -.19, .026), (.06, -.23, -.24, .020)], SL)], )]
    kn = hair[-1]; kn["children"] = [grp("k", kn["children"], at=[-.165, 1.085, -.075], rotate=[-10, 0, 17])]
    hair.append(P.headgrp("Plaits", [Q.plait("plait", [(-.36, .64, -.10, 1), (-.31, .50, -.36, 1), (-.11, .41, -.525, 1), (.09, .54, -.545, 1), (.05, .79, -.525, 1), (-.10, 1.02, -.30, .9)], .050, 3.2, "#94705a", ref=(0, 0, -1))]))
    # robe under the armour, thick rolled scarf at the neck
    torso = P.torso(ROBE, .020); sl = {q: P.arm_tube(q, r=[.066, .066, .062, .056, .052], sag=.010, over=-.012) for q in "LR"}
    sk = skirt("Skirt", ROBE, (0, 1.06, 0, .180, .142), (0, .475, .005, .262, .215), folds=15, r=(.018, .042), depth=.012, seed=5, drift=4, press=[P.leg_tube(q, .024).shape("thigh"+q, ROBE) for q in "LR"], press_blend=.06); sk["blend"] = .03
    robe = torso+[sl[q].shape("sleeve"+q, ROBE, .025) for q in "LR"]+[sk]
    robe += [t.ring(f"fold{q}{i}", u, .010, ROBE, a, a+190, slant=.03*(-1)**i, fade=True) for q, t in sl.items() for i, (u, a) in enumerate(((.50, 60), (.60, 150), (.70, 40), (.82, 160)))]+[sl[q].cuff("cuff"+q, 1.0, .035, .009, SL, dark=DK) for q in "LR"]
    C_ = Coat(torso+[sk], (0, 0)); robe += [C_.lay("wrap_edge", [(-10, .86), (-6, .72), (0, .58), (4, .49)], .012, SL, lift=-.003)]
    nb = P.on("chest", (0, .395, -.020)); ringpt = lambda a, r, dy: (nb[0]+r*sin(a), nb[1]+dy+.030*(-cos(a)), nb[2]+.012+r*cos(a)*.92)
    scarf = [spl(f"scarf{j}", [(*ringpt(a, rr, dy), w) for a in range(0, 361, 40)], [ROBE, SL][j % 2]) for j, (rr, dy, w) in enumerate(((.122, .004, .034), (.100, .042, .029)))]+[spl("scarf_end", [(*ringpt(-30, .125, .0), .028), (*ringpt(-6, .150, -.030), .030), (.034, nb[1]-.088, nb[2]+.170, .020)], SL)]
    # lamellar armour: body plates in rows on front, back and sides, laced caps over the shoulders
    under = P.torso(ARM2, .030, arms=False); GR = [*under, grp("skirt_up", bigger([sk], .010, ARM2))]; F = SDF(GR); PX, PY = .074, .070
    cover = grp("Armour", [*GR, box("hem_low", [0, .76+1, 0], [2, 2, 2], ARM2, mode="intersect"), ])
    y0 = 1.375; fr, bk, sd = [], [], []
    for j in range(9, -3, -1):
        y = y0-PY*j; up = (0, 1, 0)
        for i in range(3):
            if j == -2 and i != 1: continue
            if j == 9 and i == 2: continue
            fr.append(((PX*i, y, 1), (0, 0, -1), up)); 
            if j < 9: bk.append(((PX*i, y, -1), (0, 0, 1), up))
        if 2 <= j <= 8:
            for i in (-.5, .5): sd.append(((1, y, PX*i), (-1, 0, 0), up))
    fr += [((.150, 2, .030), (0, -1, 0), (0, 0, -1)), ((.150, 2, -.055), (0, -1, 0), (0, 0, 1))]
    sz = [PX*.965, PY*1.20, .013]; plates = [grp("Body_plates", plates_on(F, "f", fr, sz, (ARM, ARM2), lift=.001)+plates_on(F, "b", bk, sz, (ARM, ARM2), lift=.001)+plates_on(F, "s", sd, sz, (ARM2, ARM), lift=.001))]
    pins = grp("Rivets", [grp("grids", [field_of_pins("front", "cylinder", (.0125, .0125), SL, 10, 11, PX/2, PY, at=(0, y0-PY*3+.012, 0)), grp("side", [field_of_pins("side", "cylinder", (.0125, .0125), SL, 4, 7, PX/2, PY, "x", at=(0, y0-PY*5+.012, 0)), box("mid", [0, 1, 0], [.36, 3, 3], SL, mode="sub")])]),
                          grp("clip", [*bigger([x for x in GR], .0115, SL)], mode="intersect")])
    caps = []
    for q, t in sl.items():
        m = 1 if q == "L" else -1; cap = Tube([[*t.at(u)[:3], t.at(u)[3]+.020] for u in (0, .12, .24, .36, .46)], t.ref); out = np.array([m, 0, 0.])
        base = grp("cap"+q, [cap.shape("shell", ARM2), *[ball("top", R(P.J["shoulder"+q]+np.array([0, .022, 0])), [.17, .14, .185], ARM2, blend=.03)]]); caps.append(base); FC = SDF([base]); tb = []
        for j, u in enumerate((.90, .66, .42, .18)):
            o = cap.at(u)[:3]; d = cap.dir(u)
            for a in (-63, -21, 21, 63):
                f = unit(np.array([m*math.cos(math.radians(a)), .0, math.sin(math.radians(a))])); f = unit(f-d*(f@d)); tb.append((o+f*.5, -f, tuple(-d)))
        c0 = P.J["shoulder"+q]+np.array([0, .022, 0])
        for el, az in ((28, -58), (28, 0), (28, 58), (61, 0)):
            f = np.array([m*cos(el)*cos(az), sin(el), cos(el)*sin(az)]); tb.append((c0+f*.5, -f, (-m, 0, -.30*sin(az)-.12) if el > 60 else (-m*.5, 1, .02)))
        caps.append(grp("cap_plates"+q, plates_on(FC, "p", tb, [.071, .078, .012], (ARM, ARM2, ARM), mirror=False, lift=.002)))
        for j, u in enumerate((.86, .62, .38)):
            for a in (-21, 21):
                f = unit(np.array([m*math.cos(math.radians(a)), .0, math.sin(math.radians(a))])); d = cap.dir(u); f = unit(f-d*(f@d)); pt, nn = FC.hits([cap.at(u)[:3]+f*.5], [-f]); caps.append(ball(f"cr{q}{j}{a}", R(pt[0]+nn[0]*.0075), [.015]*3, SL))
    # legs: short trousers, bound shins, square-toed shoes
    legs = []
    for q in "LR":
        t = P.leg_tube(q, .014); legs.append(t.shape("leg"+q, SL)); legs += [t.ring(f"bind{q}{i}", u, .009, ROBE, 0, 360, slant=.018, m=9) for i, u in enumerate((.66, .725, .79, .855, .92))]
        o, M = P.foot_[q]; legs.append(put("shoe"+q, M, o, [grp("cut", [spl("upper", [(0, .085, -.02, .050), (0, .055, .060, .046), (0, .036, .130, .040)], ROBE), ball("heel", [0, .040, -.035], [.098, .10, .105], ROBE, blend=.02), box("toe", [0, .030, .120], [.108, .062, .155], ROBE, round=.45, blend=.025), box("ground", [0, .5, .05], [1, 1, 1], ROBE, mode="intersect")]),
                                                      box("sole", [0, .008, .055], [.112, .018, .285], SL, round=.4), spl("mouth", [(-.046, .078, .035, .010), (0, .083, .072, .010), (.046, .078, .035, .010)], SL)]))
    base = [bx("slab", -.29, .29, 0, UP, -.22, .29, "#9a7458", .12)]
    clay = [grp("Figure", skin+[tash]+hair+robe+scarf+[cover]+plates+[pins]+caps+legs, at=[0, UP, 0])]+base
    hc = P.on("head", (0, .66, -.05))+np.array([0, UP, 0]); M = P.head_[1]
    about = ("Mass: a standing infantryman in fired clay, life size, on a thin square slab: posed body (people.py), calm face with narrow eyes and a moustache, hair combed back, a plait laid round the back of the head and the topknot tied to one side. Knee-long robe with folds and a hollow hem, rolled scarf, bound shins, square-toed shoes. "
             "Armour: rows of overlapping lamellae laid on the body's own surface on front, back and sides, each lower edge standing over the next, with one grid of rivets clipped by the body; the same as caps over the shoulders. The right fist is closed round the lost shaft of a weapon, the left arm hangs. Mirrored: only the body plates.")
    return about, tags("statue", ["terracotta warrior", "terracotta army", "clay soldier", "qin soldier", "tomb guardian", "chinese warrior"], "ground", {"Terracotta": M_("terracotta", hollow=True)}, depicts="soldier", setting=["tomb", "palace"],
        sockets={"head": {"takes": "head", "at": R(hc), "size": .165, "front": R(M[:, 2]), "up": R(M[:, 1])}}), [L("Terracotta", clay, .85)]
def M_(m, **k): return {"material": m, **k}

# ================================================================ Tang horse
@design(CH+"props/statues/horse_tang")
def horse_tang():
    """Drawn 2.2 units high, shrunk to .73 m."""
    import beasts as B
    from he22 import leg, hleg, gather
    from he01 import frame
    from redo07 import beast_eye
    m_ = dict(mirror="x"); side, front, back, over, wrap = B.side, B.front, B.back, B.over, B.wrap
    AM, CR, GR_, CL, DK, AM2 = "#a9642a", "#e3d3a4", "#4c7a48", "#cdb48c", "#5b3317", "#bd7a36"
    body = B.trunk([(1.10, .56, .225), (1.13, .30, .300), (1.10, .0, .325), (1.125, -.28, .320), (1.19, -.52, .285), (1.165, -.68, .19)], [(1.455, .37, .085), (1.425, .18, .085), (1.385, -.08, .10), (1.395, -.40, .115), (1.355, -.68, .085)], AM, [(.89, .42, .13), (.84, .10, .15), (.885, -.22, .15)])
    neck = [spl("neck", [(0, 1.24, .42, .235), (.02, 1.50, .60, .195), (.06, 1.76, .70, .150), (.10, 1.95, .76, .110)], AM, .07), spl("crest", [(0, 1.48, .30, .085), (.02, 1.76, .43, .085), (.06, 1.96, .575, .080), (.10, 2.03, .71, .066)], AM, .06),
            spl("throat", [(0, 1.04, .62, .175), (.02, 1.30, .76, .145), (.06, 1.58, .81, .110), (.10, 1.76, .82, .085)], AM, .07), ball("breast", [.105, 1.04, .690], [.25, .33, .22], AM, blend=.035, **m_)]
    hf = dict(r=.082, h=.095, horn=CL); hh = dict(r=.080, h=.090, horn=CL)
    fl, fr = (B.foreleg("f"+q, leg((sg*.12, 1.41, .36), (sg*.185, 1.06, .60), (sg*.180, .87, .42), (sg*.160, .50, .455+dz), (sg*.155, .195, .465+dz*1.2), (sg*.155, 0, .535+dz*1.2)), .092, AM, AM, hf) for q, sg, dz in (("l", 1, .02), ("r", -1, -.045)))
    hl, hr = (B.hindleg("h"+q, hleg((sg*.15, 1.35, -.42), (sg*.125, 1.19, -.70), (sg*.195, .92, -.34), (sg*.165, .565, -.68+dz), (sg*.16, .200, -.665+dz), (sg*.16, 0, -.59+dz)), .102, AM, AM, hh) for q, sg, dz in (("l", 1, .06), ("r", -1, -.03)))
    legs, horn = gather(fl, fr, hl, hr); hind = [ball("croup", [.135, 1.25, -.47], [.30, .40, .46], AM, blend=.06, **m_)]
    h = B.Head(CR)
    h.mass(spl("topline", [(0, .08, -.02, .118), (0, .100, .20, .128), (0, .055, .50, .092), (0, .015, .80, .078), (0, -.02, .93, .070)], CR), spl("middle", [(0, -.05, .10, .135), (0, -.05, .35, .122), (0, -.055, .62, .086), (0, -.06, .88, .084)], CR, .05), ball("jowl", [.078, -.095, .150], [.145, .37, .38], CR, blend=.035, **m_),
           spl("orbit", [(.108, .130, .16, .044), (.124, .145, .25, .046), (.104, .108, .35, .038)], CR, .03, **m_), spl("cheekbone", [(.124, .020, .24, .036), (.104, .000, .42, .028), (.074, -.012, .60, .020)], CR, .025, **m_), ball("muzzle", [0, -.050, .900], [.215, .205, .215], CR, blend=.05), ball("chin", [0, -.140, .865], [.120, .090, .140], CR, blend=.02), ball("nose_wing", [.068, -.012, .945], [.080, .115, .110], CR, blend=.03, rotate=[0, 0, 25], **m_))
    ec, ey = beast_eye(h.F, (.13, .088, .26), 66, 8, .066, .048, .042, -13, CR, CR, DK, (.9, .9), .012); h.coat += ec
    h.nostril((.074, -.008, .960), 50, (.042, .070), -28, c=DK, rim=CR); h.line("mouth", [(1.0, -.100), (.94, -.106), (.86, -.104), (.77, -.088)], .018, DK, deep=.018)
    h.ear([.082, .225, -.005], [-4, 26, -12], .29, .120, CR, AM2)
    # bridle: straps on the head with round bosses
    s1 = side(1); st = lambda n, pts, r=.017: h.coat.append(B.lay(n, h.F, s1, pts, r, .004, GR_, **m_))
    st("noseband", [(.60, .15), (.605, .07), (.61, .02), (.62, -.06), (.62, -.135)]); st("cheek", [(.135, .19), (.24, .04), (.42, -.02), (.60, -.02), (.82, -.085)]); st("brow", [(.08, .235), (.10, .15), (.06, .02), (.0, -.12)])
    for i, q in enumerate(((.61, -.02), (.10, .13), (.82, -.085))): P, N = h.F.hits([s1(*q)]); h.coat.append(ball(f"boss{i}", R(P[0]), [.055]*3, AM2, **m_))
    at, ro, ln = (.125, 2.035, .800), (50, 24, -4), .60; hd = h.place(at, ro, ln, .06)
    coat = [*body, *hind, *neck, *legs]; F = B.Hide(coat+[{**hd["coat"][0], "children": [x for x in h.coat[:7]]}]); lay_ = []; s2 = side(-1)
    for n, v in (("l", s1), ("r", s2)):
        g = lambda nm, pts, w, dp: lay_.append(B.groove(n+nm, F, v, pts, [w*.7, *[w]*(len(pts)-2), w*.6], AM, dp, blend=w*1.2))
        g("_shoulder", [(.35, 1.36), (.49, 1.24), (.60, 1.10), (.61, .97)], .024, .020); g("_blade", [(.19, .98), (.25, .90), (.34, .84)], .024, .018); g("_ham", [(-.585, 1.28), (-.565, 1.10), (-.52, .93), (-.50, .80)], .022, .020); g("_flank", [(-.24, 1.05), (-.20, .96), (-.22, .87)], .022, .016)
    # saddle: a green cloth over the back with an amber border and long pleats, saddle flap, seat with raised pommel and cantle, all dripping glaze
    def cloth(n, gr, z0, z1, ylow, c, rnd=.35):
        return grp(n, [*[{**x, "color": c} for x in B_inflate([*body, *hind], gr, c)], box("cut", [0, 1.60, (z0+z1)/2], [2, 2*(1.60-ylow), z1-z0], c, mode="intersect", round=rnd, blend=.012)])
    sad = [cloth("border", .020, -.41, .27, .855, AM2, .22), cloth("cloth", .034, -.375, .235, .895, GR_, .22), cloth("flap", .052, -.27, .14, 1.06, CR, .30)]
    fc = B.Hide(B_inflate([*body, *hind], .034, GR_)); pl = []
    for i, z in enumerate((-.34, -.305, .165, .205)):
        for v, n in ((s1, "l"), (s2, "r")): pl.append(B.groove(f"pleat{n}{i}", fc, v, [(z, 1.28), (z-.004, 1.10), (z+.004, .91)], [.008, .013, .013], DK if 0 else "#38603a", .010))
    for i, z in enumerate((-.27, -.20, -.13, -.06, .01, .08, .14)):
        for v, n in ((s1, "l"), (s2, "r")): pl.append(B.groove(f"fold{n}{i}", fc, v, [(z, 1.03), (z+.003, .97), (z, .91)], [.008, .013, .013], "#38603a", .010))
    seat = [ball("pad", [0, 1.475, -.065], [.40, .17, .46], AM2), spl("pommel", [(-.20, 1.42, .10, .036), (-.12, 1.56, .125, .042), (0, 1.625, .14, .046), (.12, 1.56, .125, .042), (.20, 1.42, .10, .036)], AM), spl("cantle", [(-.215, 1.42, -.24, .036), (-.14, 1.555, -.275, .044), (0, 1.60, -.295, .048), (.14, 1.555, -.275, .044), (.215, 1.42, -.24, .036)], AM),
            ball("knot", [0, 1.565, -.065], [.10, .06, .10], CR)]
    # chest strap and crupper with apricot-leaf pendants
    har = []
    f1 = B.Hide([*body, *hind, *neck])
    for v, n in ((s1, "l"), (s2, "r")):
        har += [B.lay("breast_"+n, f1, v, [(.25, 1.20), (.40, 1.15), (.55, 1.12), (.68, 1.10)], .022, .002, GR_), B.lay("crupper_"+n, f1, v, [(-.38, 1.30), (-.50, 1.27), (-.62, 1.245), (-.74, 1.25)], .022, .002, GR_)]
        for i, (z, y) in enumerate(((.33, 1.09), (.51, 1.045), (-.46, 1.20), (-.61, 1.165))):
            P, N = f1.hits([v(z, y)]); T = frame(N[0], np.array([0, 1, .03])); har.append(grp(f"leaf{n}{i}", [ball("leaf", [0, 0, 0], [.088, .125, .040], AM2), ball("eye", [0, 0, .008], [.048, .072, .044], CR), ball("hook", [0, .062, 0], [.034, .034, .034], GR_)], at=R(P[0]+N[0]*.010), rotate=T))
    q = [(x, 1.075+.55*x*x) for x in (-.27, -.20, -.13, -.06, 0, .06, .13, .20, .27)]; har.append(B.lay("breast_mid", f1, front, q, .022, .002, GR_))
    P, N = f1.hits([front(x, .995) for x in (-.13, 0, .13)])
    for i in range(3): har.append(grp(f"cleaf{i}", [ball("leaf", [0, 0, 0], [.088, .125, .040], AM2), ball("eye", [0, 0, .008], [.048, .072, .044], CR)], at=R(P[i]+N[i]*.010), rotate=frame(N[i], (0, 1, 0))))
    # hogged mane in notched tufts, forelock, bound tail
    nk = [(0, 1.47, .235), (.012, 1.63, .315), (.030, 1.79, .39), (.055, 1.94, .48), (.085, 2.03, .59), (.110, 2.075, .69)]; mane = [spl("mane", [(x, y+.035, z-.035, .044) for x, y, z in nk], CR, .01)]
    from he01 import curve
    cv = curve([(*p, 0) for p in nk], 4)[:, :3]
    for i in range(0, len(cv)-1, 2):
        d = cv[min(i+1, len(cv)-1)]-cv[max(0, i-1)]; a = math.degrees(math.atan2(d[1], d[2])); mane.append(ball(f"tuft{i}", R(cv[i]+np.array([0, .055, -.055])), [.072, .20, .150], CR, rotate=[90-a-50, 0, 0], blend=.006))
    W = lambda p: h.world(p, at, ro, ln)
    for i, x in enumerate((-.045, .045)): mane.append(spl(f"forelock{i}", [(*W((0, .235, -.05)), .030), (*W((x*.8, .270, .07)), .034), (*W((x*1.6, .215, .22)), .026), (*W((x*2.0, .185, .33)), .012)], CR, .006))
    tail = [spl("dock", [(0, 1.37, -.74, .070), (0, 1.40, -.86, .066), (0, 1.32, -.96, .070), (0, 1.16, -.985, .076), (0, 1.03, -.965, .058), (0, .95, -.94, .026)], CR, .02)]+[cyl(f"wrap{i}", [0, y, z], .082, .032, AM2, round=.8, rotate=[a, 0, 0]) for i, (y, z, a) in enumerate(((1.315, -.955, 20), (1.27, -.968, 12)))]
    # running glaze: tongues that start under the saddle cloth, on the rump and down the neck
    run = []
    for v, n, k in ((s1, "l", 0), (s2, "r", 1)):
        for i, (z, y0, y1, w, c, q) in enumerate(((-.33, .92, .74+.03*k, .030, GR_, 0), (-.23, .90, .80, .034, CR, 0), (-.12, .90, .745-.02*k, .032, GR_, 0), (.0, .90, .79, .036, CR, 0), (.11, .90, .735+.03*k, .030, GR_, 0), (.21, .92, .81, .034, CR, 0),
                                                       (-.56, 1.10, .84-.04*k, .034, CR, 1), (-.47, 1.13, .93, .030, GR_, 1), (.42, 1.02, .76+.05*k, .032, CR, 1), (.53, .99, .84, .026, GR_, 1))):
            run.append(B.mark(f"run{n}{i}", F, v, [(z, y0+.02), (z+.004, y0-(y0-y1)*.4), (z-.004, y0-(y0-y1)*.75), (z, y1)], [w*1.1, w*.72, w*.86, w*1.0], c, .012))
        nw = wrap([(0, 1.40, .36), (.02, 1.68, .55), (.06, 1.92, .68)]); sg = 1-2*k
        for i, (t, a0, a1, w) in enumerate(((.12, 24, 88, .034), (.34, 22, 72, .030), (.56, 22, 92, .034), (.78, 22, 70, .028))): run.append(B.mark(f"nrun{n}{i}", F, nw, [(t, sg*a0), (t-.02, sg*(a0+(a1-a0)*.4)), (t-.045, sg*(a0+(a1-a0)*.75)), (t-.06, sg*a1)], [w*1.2, w*.75, w*.85, w], CR, .012))
    slab = [box("base", [0, -.045, -.03], [.66, .11, 1.62], CL, round=.18), box("base_run", [0, -.01, -.03], [.645, .05, 1.60], AM2, round=.2, blend=0)][:1]
    parts_ = [grp("horse", [*coat, *hd["coat"], *lay_]), *run, *horn, grp("Eyes", ey, at=R(at), rotate=list(ro), size=ln), *sad, *pl, *seat, *har, *mane, *tail, *slab]
    f = .325; hy = W((0, .165, .14))
    about = ("Mass: a stout glazed tomb horse standing square on a thin slab, drawn 2.2 units high and shrunk to .73 m: barrel, arched neck and legs as tapered blended masses on real joints, small bent head turned to one side. Saddle cloth, border and flap are the body's own surface in three steps, cut to size; seat with raised pommel and cantle, knotted ties, pleats cut in. "
             "Added: bridle, breast strap and crupper with apricot-leaf pendants, hogged mane in notched tufts, bound tail. The three glazes, amber, cream and green, run down in tongues a little proud of the skin. Not mirrored: head, feet and drips differ.")
    return about, tags("statue", ["tang horse", "glazed horse", "sancai horse", "ceramic horse", "clay horse", "tomb horse"], "surface", {"Ceramic": M("ceramic", finish=["glazed"], hollow=True)}, depicts="horse", setting=["palace", "home"],
        sockets={"head": {"takes": "head", "at": R((hy+np.array([0, .10, 0]))*f), "size": r4(.25*ln*f), "front": R(B.rot((0, ro[1], 0))[:, 2])}}), [L("Ceramic", [grp("Horse", [grp("all", parts_, at=[0, .10, .0])], size=f)], .22)]
def B_inflate(shapes, g, c):
    from he04 import inflate
    return inflate(shapes, g, c)

# ================================================================ seated Buddha
@design(CH+"props/religious/statue_buddha_chinese")
def statue_buddha_chinese():
    from he01 import Field, drape, round_y
    from he04 import inflate
    from he26 import fine
    from people import Tube
    m_ = dict(mirror="x"); G, GD, GL = "#a39c8a", "#6f695b", "#b3ac9a"; YT = .80; FR = lambda x, y: (np.array([x, y, 3.]), np.array([0, 0, -1.])); BK = lambda x, y: (np.array([x, y, -3.]), np.array([0, 0, 1.]))
    # figure, seat at y 0: broad shoulders, both hands resting in the lap, legs crossed under the robe
    body = [ball("waist", [0, .40, -.02], [.60, .58, .44], G), ball("chest", [0, .66, -.01], [.72, .52, .45], G, blend=.09), spl("shoulders", [(-.33, .775, -.03, .122), (-.16, .865, -.03, .118), (0, .90, -.03, .112), (.16, .865, -.03, .118), (.33, .775, -.03, .122)], G, .06), ball("pec", [.135, .675, .13], [.31, .25, .17], G, blend=.06, **m_)]
    leg = Tube([(.13, .17, -.04, .180), (.39, .175, .10, .175), (.625, .145, .26, .140), (.47, .130, .44, .128), (.19, .125, .515, .118), (-.02, .125, .525, .110)], ref=(0, 1, 0)); arm = Tube([(.375, .765, -.03, .128), (.475, .60, -.045, .128), (.505, .42, .03, .118), (.38, .315, .225, .104), (.235, .285, .355, .080)])
    lap = [leg.shape("leg", G, **m_), ball("lap", [0, .10, .15], [.90, .26, .70], G, blend=.05)]
    robe_s = inflate(body, .022, G); RF = Field(robe_s); robe = grp("robe", [*robe_s, ball("opening", [0, .840, .24], [.300, .500, .40], G, mode="sub")])
    U = lambda y0, w, a, n=7: [(x, y0+a*x*x) for x in np.linspace(-w, w, n)]
    folds = [drape(RF, f"ufold{i}", FR, U(.535-.070*i, .30-.006*i, 2.6-.28*i), [.010, .017, .021, .022, .021, .017, .010], GD, sink=.017, mirror=None) for i in range(4)]
    folds += [drape(RF, f"bfold{i}", BK, U(.70-.115*i, .29, 1.5), [.010, .016, .020, .020, .020, .016, .010], GD, sink=.015, mirror=None) for i in range(4)]
    BF = Field(body); inner = [drape(RF, "collar", FR, [(.158, .945), (.170, .86), (.150, .745), (.100, .650), (.035, .598), (0, .590)], .027, GL, rise=.011, taper=False), drape(BF, "under_edge", FR, [(-.125, .705), (-.05, .672), (.04, .690), (.125, .745)], .018, GL, rise=.018, mirror=None, taper=False),
             ball("bow", [0, .640, .245], [.060, .050, .050], GL), spl("ribbon", [(.012, .630, .255, .016), (.055, .585, .268, .018), (.060, .520, .272, .013)], GL, **m_)]
    sleeve = [arm.ring(f"sleeve{i}", u, .019, GD, a, a+215, lift=.004, slant=.05, fade=True, mode="sub", **m_) for i, (u, a) in enumerate(((.14, -110), (.27, -95), (.40, -110), (.53, -95), (.66, -110), (.79, -100)))]
    cuff = [grp("cuffs", [arm.cuff("cuff", .97, .05, .020, G, bore=.075, dark=GD), spl("fall", [(.42, .30, .28, .070), (.44, .20, .36, .066), (.41, .13, .44, .050)], G)], **m_)]
    legf = [leg.ring(f"legfold{i}", u, (.012, .016)[i % 2], GD, -95+20*(i % 3), 70+15*(i % 2), lift=.004, slant=(.07, .03, .10)[i % 3], fade=True, mode="sub", **m_) for i, u in enumerate((.18, .28, .39, .52, .62, .72, .82))]
    hands = [ball("palms", [0, .275, .435], [.27, .075, .15], G, blend=.02), ball("palm2", [0, .318, .430], [.24, .062, .14], G)]
    for i in range(4):
        z = .385+.033*i; hands += [spl(f"low{i}", [(.02, .290, z, .021), (-.09, .292, z+.004, .020), (-.165+.012*abs(i-1.3), .300, z+.006, .014)], G, .003), spl(f"up{i}", [(-.03, .335, z-.004, .021), (.075, .337, z, .020), (.150-.012*abs(i-1.3), .334, z+.002, .014)], G, .003)]
    hands.append(spl("thumb", [(.140, .330, .470, .026), (.082, .372, .488, .022), (.022, .398, .490, .017), (0, .400, .490, .016)], G, .006, **m_))
    # cloth of the robe spread on the seat and hanging over its front edge in scalloped tongues
    cloth = [S("cylinder", "spread", [0, .022, .10], [1.68, .070, 1.68], G, round=.5)]; edge = []
    for i, (x, l, w) in enumerate(((0, .33, .36), (24, .27, .33), (47, .21, .31))):
        q = m_ if x else {}
        cloth.append(grp(f"tongue{i}", [ball("t", [0, -l*.42, 0], [w, l*1.35, .115], G, blend=.02), ball("roll", [0, .0, -.05], [w*1.02, .10, .20], G, blend=.03), *[spl(f"v{j}", [(sx*w*.30, -.01, .050, .010), (sx*w*.20, -l*.45, .062, .015), (sx*w*.04, -l*.86, .050, .013)], GD, mode="sub", blend=.006) for j, sx in enumerate((-1, 1))]], at=R([.845*sin(x), .010, .10+.845*cos(x)]), rotate=[0, x, 0], blend=.02, **q))
    # head: full oval face, heavy lids, small mouth, wavy hair with a parting and a broad bun
    hd = [ball("cranium", [0, 1.170, -.015], [.335, .375, .370], G), ball("face", [0, 1.095, .055], [.315, .375, .280], G, blend=.05), ball("jaw", [0, 1.010, .070], [.255, .180, .215], G, blend=.05), ball("cheek", [.082, 1.062, .118], [.140, .140, .115], G, blend=.035, **m_),
          ball("socket", [.068, 1.140, .224], [.122, .052, .072], G, mode="sub", blend=.022, **m_), ball("chin", [0, .968, .143], [.100, .070, .072], G, blend=.03), ball("chin2", [0, .925, .085], [.190, .075, .130], G, blend=.03)]
    HF = Field(hd); z = lambda x, y: float(HF.hit(*FR(x, y))[0][2])
    face = [spl("nose", [(0, 1.165, z(0, 1.165)-.006, .012), (0, 1.12, z(0, 1.12)+.007, .016), (0, 1.072, z(0, 1.072)+.015, .021)], G, .012), ball("wing", [.022, 1.066, z(0, 1.066)+.006], [.032, .026, .034], G, blend=.008, **m_), drape(HF, "brow", FR, [(.012, 1.156), (.045, 1.184), (.088, 1.186), (.128, 1.156)], [.011, .013, .012, .010], G, rise=.008, blend=.004),
            ball("lid", [.067, 1.130, z(.067, 1.130)-.010], [.098, .052, .058], G, blend=.004, **m_), ball("urna", [0, 1.208, z(0, 1.208)], [.026, .026, .016], G),
            spl("upper_lip", [(0, 1.030, z(0, 1.030)+.003, .0130), (.020, 1.034, z(.020, 1.034)+.001, .0125), (.043, 1.028, z(.043, 1.028)-.004, .010)], G, .004, **m_), spl("lower_lip", [(0, 1.006, z(0, 1.006)+.003, .0155), (.024, 1.008, z(.024, 1.008)-.001, .0130), (.039, 1.020, z(.039, 1.020)-.005, .010)], G, .004, **m_)]
    H2 = Field(hd+face); fv = [drape(H2, "slit", FR, [(.021, 1.120), (.045, 1.1135), (.070, 1.112), (.094, 1.118), (.116, 1.129)], [.004, .0060, .0068, .006, .004], GD, sink=.007), drape(H2, "mouth", FR, [(0, 1.0195), (.022, 1.0195), (.049, 1.028)], [.0055, .0055, .004], GD, sink=.007)]
    for q in fv: q.pop("mode")
    face.append(fine("lines", fv, mode="sub"))
    ears = [grp("ear", [spl("shell", [(.163, 1.175, -.005, .026), (.176, 1.13, .0, .031), (.170, 1.07, .010, .025), (.163, 1.00, .018, .024), (.158, .950, .02, .020)], G), ball("bowl", [.199, 1.135, .010], [.03, .085, .040], GD, mode="sub"), ball("lobe_hole", [.184, .990, .02], [.05, .055, .020], GD, mode="sub")], **m_)]
    cap = [ball("cap", [0, 1.190, -.022], [.385, .425, .395], G), ball("bun", [0, 1.405, -.035], [.230, .200, .230], G, blend=.018)]; KF = Field(cap); hr = []; ry = round_y(-.022)
    for i, y in enumerate((1.235, 1.268, 1.300, 1.330)):   # waves that run from the parting round to the back
        hr.append(drape(KF, f"wave{i}", ry, [(a, y+.016*math.sin(math.radians(a*4+40*i))-.10*(1-.16*i)*(a/180)**1.0) for a in (3, 25, 47, 70, 95, 120, 146, 172)], .0125, GD, sink=.012))
    for i, y in enumerate((1.395, 1.440)): hr.append(drape(KF, f"bunwave{i}", round_y(-.035), [(a, y+.010*math.sin(math.radians(a*5+90*i))) for a in (4, 40, 76, 112, 148, 176)], .0115, GD, sink=.011))
    hair = grp("hair", [*cap, *hr, S("cylinder", "band", [0, 1.352, -.032], [.222, .030, .222], GL, round=.6), ball("jewel", [0, 1.352, .078], [.050, .050, .035], GL), ball("face_cut", [0, 1.040, .180], [.345, .400, .37], G, mode="sub"), box("ear_cut", [.18, 1.10, .035], [.10, .20, .085], G, mode="sub", **m_), box("nape", [0, .62, 0], [1, .95, 1], G, mode="sub")])
    neck = [cyl("neck", [0, .94, .005], .108, .20, G, blend=.02), *[S("cylinder", f"neck_line{i}", [0, y, .005], [.5, .006, .5], GD, mode="seam", blend=.010) for i, y in enumerate((.912, .940))]]
    fig = grp("Figure", [grp("lap", [*lap, *legf]), *cloth, grp("trunk", [*body, *neck]), robe, *folds, *inner, grp("arms", [arm.shape("arm", G, .04, **m_), *sleeve]), *cuff, *hands, grp("Head", [*hd, *face]), hair, *ears], at=[0, YT, -.10])
    # halo: two plain stone discs, one behind the body and one behind the head, with rings, petals and beads, no flames
    zs, th = -.50, .13; zf = zs+th/2; hy, by = YT+1.17, YT+.62
    disc = lambda n, y, r, c=G, d=th: S("cylinder", n, [0, y, zs], [2*r, d, 2*r], c, axis="z", round=.06)
    ringz = lambda n, y, ro, w, d, c=GL: grp(n, [cyl("o", [0, y, zf], ro, d, c, axis="z", round=.25), cyl("i", [0, y, zf], ro-w, 1, c, axis="z", mode="sub")])
    halo = grp("Halo", [grp("body_disc", [disc("disc", by, .74), cyl("field", [0, by, zf], .655, .05, GD, axis="z", mode="sub"), box("cut", [0, YT-1.05, 0], [4, 2, 4], G, mode="sub")]), grp("bead_row", [ball("bead", [0, by, zf-.02], [.075, .075, .06], GL, repeat=rad(30, .600, "z"))]), ringz("b1", by, .545, .030, .05),
                        disc("head_disc", hy, .475, G, th+.05), ringz("h1", hy, .475, .040, .13), ringz("h2", hy, .335, .026, .10), ringz("h3", hy, .205, .022, .11), grp("vine", [ball("rosette", [0, hy, zf+.030], [.070, .070, .05], GL, repeat=rad(16, .385, "z"))]), grp("petals", [ball("petal", [0, hy, zf+.018], [.092, .125, .06], G, repeat=rad(14, .268, "z"))]),
                        grp("backring", [cyl("s", [0, by, zs-th/2], .60, .02, GD, axis="z")], mode="seam", blend=.014), grp("backring2", [cyl("s", [0, hy, zs-th/2-.02], .37, .04, GD, axis="z")], mode="seam", blend=.014), box("stem", [0, YT+.10, zs+.02], [.80, .60, .18], G, round=.1)])
    # throne: a square waisted pedestal, on it the round lotus of two rows of petals
    sq = lambda n, y0, y1, a, c=G, rd=.08: box(n, R([0, (y0+y1)/2, 0]), R([2*a, y1-y0, 2*a]), c, round=rd)
    pet = lambda n, y, r, m, sz, tilt, half: turn(n, [grp("p", [ball("petal", [0, 0, 0], sz, G, rotate=[tilt, 0, 0]), ball("inner", [0, .008, sz[2]*.32], [sz[0]*.62, sz[1]*.66, sz[2]*.62], GL, rotate=[tilt, 0, 0]), ball("tip", [0, sz[1]*.46*cos(tilt), sz[2]*.10+sz[1]*.46*sin(tilt)], [sz[0]*.24, sz[1]*.20, sz[2]*.50], G, blend=.02)], at=[0, y, 0], repeat=rad(m, r))], 180/m if half else 0)
    ped = [sq("step1", 0, .09, .93), sq("step2", .08, .17, .84), grp("waist", [sq("block", .16, .40, .66), *[turn(f"pan{a}", [box("panel", [0, .285, .66], [.94, .135, .06], GD, mode="add")], a) for a in ()]]), sq("top1", .39, .455, .80), sq("top2", .45, .51, .86, GL, .1), sq("fillet", .165, .205, .74), sq("fillet2", .36, .395, .73)]
    for a in (0, 90, 180, 270): ped[2]["children"].append(turn(f"cut{a}", [box("panel", [0, .283, .665], [.96, .125, .07], GD, round=.1)], a, mode="sub"))
    for a in (0, 90, 180, 270): ped.append(turn(f"orn{a}", [ball("boss", [0, .283, .64], [.15, .105, .06], GL), ball("leafy", [.17, .283, .635], [.20, .060, .045], G, **m_), ball("leafy2", [.35, .283, .635], [.13, .085, .045], G, **m_)], a))
    ped.append(grp("posts", [box("post", [.635, .283, .635], [.10, .16, .10], GL, round=.2)], mirror="xz"))
    lotus = [lathe("cup", [0, .65, 0], [[.55, -.16], [.68, -.12], [.78, -.03], [.815, .06], [.82, .13]], G), pet("back_row", .665, .790, 14, [.33, .27, .10], 14, True), pet("front_row", .610, .775, 14, [.345, .27, .14], 20, False), cyl("seat", [0, .775, 0], .815, .055, G, round=.3)]
    about = ("Mass: a stone Buddha seated in meditation, 2.2 m high with its throne: a mirrored figure of blended masses, both shoulders covered. Cut: U-shaped robe folds over chest and back, rings of folds on sleeves and shins, eyelid slits, wavy hair lines, panels of the pedestal. The robe is the body a little larger, opened at the breast over an under-robe tied in a bow; its cloth spreads on the seat and hangs over the front in tongues. "
             "Behind, two round halo discs with rings, a petal wreath and beads, without flames. Repeats: two rows of lotus petals round a cup on a square waisted pedestal, beads, halo petals. All sides finished.")
    f = .92
    return about, tags("statue", ["buddha", "seated buddha", "stone buddha", "chinese buddha", "temple statue", "meditating buddha"], "ground", {"Stone": M("limestone", finish=["carved"])}, depicts="buddha", setting=["temple", "shrine"], style=["sacred_buddhist"],
        sockets={"head": {"takes": "head", "at": R(np.array([0, YT+1.215, -.115])*f), "size": r4(.37*f)}}), [L("Stone", [grp("Statue", [grp("Throne", ped+lotus), halo, fig], size=f)], .85)]

# ================================================================ lamellar armour on its stand
@design(CH+"props/arms/armour_lamellar")
def armour_lamellar():
    from he01 import frame
    m_ = dict(mirror="x"); IR = ("#666b6e", "#5a5f63", "#70757a"); LE, LD, RED, REDL, GI, GD, WO, WD, HAIR = "#4b3122", "#2f2019", "#8f2b25", "#a8372f", "#b48c42", "#6b4f22", "#6a4128", "#4f2f1d", "#a02a24"
    E = lambda n, y, rx, rz, h, c, **k: S("cylinder", n, R([0, y, 0]), R([2*rx, h, 2*rz]), c, **k)
    def around(n, y, rx, rz, m, a0, a1, h, th, tilt, jit=0):
        """m plates by equal arc length on an ellipse, from angle a0 (0 = front) to a1, on the +x side."""
        t = np.linspace(a0, a1, 200); P = np.array([[rx*sin(q), 0, rz*cos(q)] for q in t]); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; w = s_[-1]/m; out = []
        for i in range(m):
            q = float(np.interp((i+.5)*w, s_, t)); nn = np.array([sin(q)/rx, 0, cos(q)/rz]); nn /= np.linalg.norm(nn)
            out.append(box(f"{n}_{i}", R(np.array([rx*sin(q), y, rz*cos(q)])+nn*th*.35), R([w*.95, h, th]), IR[(i*2+jit) % 3], round=.22, rotate=frame(nn, (0, 1, .02), -tilt), **m_))
        return out
    # rows: height, half width, half depth
    tor = [(1.280-.072*i, rx, rz) for i, (rx, rz) in enumerate(((.200, .140), (.200, .142), (.194, .139), (.186, .133), (.180, .128), (.182, .130)))]
    ski = [(.825-.070*i, .196+.0135*i, .144+.0125*i) for i in range(6)]
    plates = sum([around(f"torso{j}", y, rx, rz, 9, 0, 180, .082, .010, 5, j) for j, (y, rx, rz) in enumerate(tor)], [])+sum([around(f"skirt{j}", y, rx, rz, 9, 7, 173, .080, .010, 9, j) for j, (y, rx, rz) in enumerate(ski)], [])
    hide = grp("lining", [*[E(f"o{j}", y, rx, rz, .074, LE) for j, (y, rx, rz) in enumerate(tor+ski)], E("waist", .872, .186, .134, .06, LE), *[E(f"i{j}", y, rx-.014, rz-.014, .076, RED, mode="sub") for j, (y, rx, rz) in enumerate(tor+ski)], E("wi", .872, .172, .120, .08, RED, mode="sub"),
        box("split", [0, .55, 0], [.030, .56, 1], RED, mode="sub"), cyl("armhole", [.20, 1.300, 0], .062, .16, LD, axis="x", mode="sub", **m_)])
    cords = grp("cords", [*[E(f"o{j}", y+.022, rx+.0135, rz+.0135, .010, REDL, round=.5) for j, (y, rx, rz) in enumerate(tor)], *[E(f"p{j}", y+.022, rx+.0145, rz+.0145, .010, REDL, round=.5) for j, (y, rx, rz) in enumerate(ski)],
        *[E(f"i{j}", y+.022, rx-.004, rz-.004, .03, REDL, mode="sub") for j, (y, rx, rz) in enumerate(tor+ski)], box("split", [0, .55, 0], [.034, .56, 1], REDL, mode="sub")])
    hem = grp("hem", [E("o", .437, .272, .215, .030, RED, round=.4), E("i", .437, .248, .191, .1, RED, mode="sub"), box("split", [0, .5, 0], [.034, .3, 1], RED, mode="sub")])
    edge = [box("split_edge", [.026, .640, z*1.0], [.018, .43, .016], RED, round=.4, rotate=[-10.2*g, 0, 0], **m_) for z, g in ((.186, 1), (-.186, -1))]
    # straps over the shoulders and the leather yoke round the neck
    straps = grp("straps", [grp("s", [S("cylinder", "o", [.112, 1.300, 0], [.262, .078, .300], LE, axis="x", round=.1), S("cylinder", "i", [.112, 1.300, 0], [.230, .2, .268], LE, axis="x", mode="sub"), box("low", [.112, 1.18, 0], [.2, .2, .5], LE, mode="sub")], **m_)])
    straps_e = grp("strap_edges", [grp("s", [S("cylinder", "o", [.112, 1.300, 0], [.272, .012, .310], REDL, axis="x"), S("cylinder", "o2", [.112, 1.300, 0], [.268, .058, .306], LD, axis="x"), S("cylinder", "i", [.112, 1.300, 0], [.24, .2, .28], LE, axis="x", mode="sub"), box("low", [.112, 1.20, 0], [.2, .2, .5], LE, mode="sub")], **m_)])
    # shoulder guards: a leather cap with a hanging curved sheet of lamellae
    def guard():
        k = []; r = .098
        for j in range(4):
            y = -.055-.066*j
            for i in range(5):
                a = -72+36*i; nn = np.array([cos(a), 0, sin(a)]); k.append(box(f"g{j}_{i}", R(nn*(r+.003*j+.004)+np.array([0, y, 0])), [.060, .076, .010], IR[(i*2+j) % 3], round=.22, rotate=frame(nn, (0, 1, .02), -6)))
        back = grp("sheet", [cyl("o", [0, -.150, 0], r+.004, .290, LE), cyl("i", [0, -.150, 0], r-.010, .4, RED, mode="sub"), box("half", [-.11, -.15, 0], [.2, .5, .5], LE, mode="sub")])
        cord = grp("gcords", [*[cyl(f"c{j}", [0, -.033-.066*j, 0], r+.0135+.003*j, .010, REDL, round=.5) for j in range(4)], cyl("i", [0, -.15, 0], r-.002, .5, REDL, mode="sub"), box("half", [-.10, -.15, 0], [.2, .5, .5], REDL, mode="sub")])
        cap = grp("cap", [ball("dome", [-.012, -.030, 0], [.235, .165, .235], LE), box("flat", [-.02, -.13, 0], [.4, .2, .4], LE, mode="sub"), ball("in", [-.012, -.040, 0], [.200, .130, .200], RED, mode="sub"), box("cut", [-.155, 0, 0], [.1, .4, .4], LE, mode="sub")])
        rim = grp("rim", [cyl("hem", [0, -.292, 0], r+.016, .022, RED, round=.4), cyl("i", [0, -.292, 0], r-.006, .1, RED, mode="sub"), box("half", [-.10, -.29, 0], [.2, .5, .5], RED, mode="sub")])
        G_ = dict(at=[.246, 1.392, 0], rotate=[0, 0, 9], **m_); return grp("Guard_plates", k, **G_), grp("Guard_hide", [back, cap], **G_), grp("Guard_cords", [cord, rim], **G_), grp("Guard_boss", [ball("boss", [.048, .034, 0], [.060, .040, .060], GI), ball("pin", [.056, .056, 0], [.024, .022, .024], GI), S("cylinder", "collar", [.040, .024, 0], [.090, .014, .090], GD, round=.5, rotate=[0, 0, -26])], **G_)
    gp, gh, gc, gb = guard()
    # belt with the lion mask, two round chest mirrors
    belt = grp("belt", [E("o", .872, .206, .154, .062, LD, round=.15), E("i", .872, .180, .128, .2, LD, mode="sub"), E("g1", .890, .3, .3, .004, LD, mode="seam", blend=.005), E("g2", .854, .3, .3, .004, LD, mode="seam", blend=.005)])
    studs = [];
    for i, q in enumerate((46, 78, 110, 142)):
        nn = np.array([sin(q)/.206, 0, cos(q)/.154]); nn /= np.linalg.norm(nn); studs.append(grp(f"plaque{i}", [box("p", [0, 0, 0], [.044, .044, .014], GI, round=.25), ball("b", [0, 0, .006], [.022, .022, .014], GD)], at=R([.206*sin(q), .872, .154*cos(q)]), rotate=frame(nn, (0, 1, .02)), **m_))
    mir = [grp("mirror", [cyl("disc", [0, 0, 0], .056, .016, GI, axis="z", round=.35), grp("ring", [cyl("o", [0, 0, .009], .046, .010, GD, axis="z"), cyl("i", [0, 0, .009], .036, .03, GD, axis="z", mode="sub")]), ball("mid", [0, 0, .006], [.050, .050, .022], GI)], at=[.088, 1.214, .144], rotate=[-2, 26, 0], **m_)]
    knot = [spl("cord_v", [(0, 1.300, .150, .0075), (0, 1.20, .160, .0075), (0, 1.05, .152, .0075), (0, .945, .146, .0075)], REDL), spl("loop", [(.004, 1.155, .162, .008), (.038, 1.180, .170, .009), (.052, 1.150, .166, .009), (.028, 1.130, .164, .009), (.004, 1.150, .162, .008)], REDL, **m_), ball("knot", [0, 1.152, .164], [.030, .032, .026], REDL), spl("end", [(.004, 1.145, .164, .008), (.022, 1.085, .162, .009), (.026, 1.035, .158, .010)], REDL, **m_)]
    face = [ball("skull", [0, .012, -.006], [.128, .118, .070], GI), ball("brow", [.028, .030, .026], [.056, .026, .030], GI, blend=.008, rotate=[0, 0, 16], **m_), ball("cheek", [.034, -.012, .018], [.050, .046, .042], GI, blend=.01, **m_), ball("muzzle", [.015, -.018, .032], [.042, .034, .036], GI, blend=.008, **m_), spl("nose", [(0, .032, .030, .009), (0, .004, .042, .011), (0, -.004, .046, .012)], GI, .006), ball("nostril", [.007, -.007, .056], [.007, .006, .008], GD, mode="sub", **m_),
            ball("eye", [.028, .012, .030], [.024, .020, .018], GI, **m_), ball("pupil", [.027, .011, .040], [.009, .009, .008], GD, mode="sub", **m_), ball("mouth", [0, -.040, .028], [.066, .022, .050], GD, mode="sub", blend=.003), ball("jaw", [0, -.056, .016], [.070, .020, .048], GI, blend=.004), *[ball(f"tooth{i}", [x, -.034, .036-.010*i], [.010, l, .010], "#d8c48c", **m_) for i, (x, l) in enumerate(((.008, .014), (.024, .024)))],
            ball("ear", [.058, .048, .0], [.030, .036, .020], GI, rotate=[0, 0, -35], **m_), *[ball(f"curl{i}", R([.070*sin(a), .010+.066*cos(a), -.004]), [.036, .036, .030], (GI, GD)[i % 2], **m_) for i, a in enumerate((12, 38, 76, 102, 128, 152))]]
    lion = grp("Lion", face, at=[0, .872, .160], size=1.12)
    # stand: crossed feet, post, shoulder bar, turned block for the helmet
    wood = [box("foot_x", [0, .035, 0], [.52, .058, .075], WO, round=.15), box("foot_z", [0, .034, 0], [.075, .056, .52], WO, round=.15), *[box(f"pad{i}", p, [.095, .030, .095], WD, round=.2, **m) for i, (p, m) in enumerate((([.225, .015, 0], m_), ([0, .015, .225], {}), ([0, .015, -.225], {})))],
            box("post", [0, .74, 0], [.056, 1.40, .056], WO, round=.12), *[rod(f"brace{i}", a, b, .015, WD, **m) for i, (a, b, m) in enumerate((((.17, .055, 0), (.0, .24, 0), m_), ((0, .055, .17), (0, .24, 0), {}), ((0, .055, -.17), (0, .24, 0), {})))],
            spl("bar", [(-.335, 1.365, 0, .022), (-.16, 1.405, 0, .025), (0, 1.41, 0, .026), (.16, 1.405, 0, .025), (.335, 1.365, 0, .022)], WO), box("waist_x", [0, .872, 0], [.366, .034, .034], WD, round=.2), box("waist_z", [0, .872, 0], [.034, .034, .262], WD, round=.2), lathe("block", [0, 1.52, 0], [[.0, -.10], [.050, -.095], [.060, -.06], [.086, -.02], [.092, .03], [.080, .078], [.040, .104], [0, .108]], WO)]
    # helmet: ribbed bowl, brim, brow plate, tall socket with a horsehair plume, neck guard of two rows of plates
    H = 1.500
    bowl = grp("bowl", [lathe("skull", [0, H, 0], [[.128, 0], [.129, .03], [.124, .070], [.107, .108], [.076, .136], [.036, .152], [0, .156]], IR[1]), lathe("in", [0, H, 0], [[.114, -.05], [.114, .03], [.108, .066], [.092, .096], [.062, .110], [0, .112]], LD, mode="sub")])
    ribs = grp("ribs", [spl("rib", [(0, H+.010, .128, .0065), (0, H+.070, .125, .0065), (0, H+.110, .106, .006), (0, H+.138, .074, .006), (0, H+.156, .030, .006)], GI, rotate=[0, 45*i, 0]) for i in range(8)])
    band = [grp("band", [cyl("o", [0, H+.010, 0], .1345, .030, GI, round=.2), cyl("i", [0, H+.010, 0], .114, .1, GI, mode="sub")]), grp("brim", [lathe("o", [0, H, 0], [[.162, -.030], [.166, -.022], [.150, -.010], [.128, .004]], GI), lathe("i", [0, H, 0], [[.158, -.034], [.148, -.020], [.118, -.004]], GI, mode="sub"), box("back", [0, H, -.13], [.5, .2, .30], GI, mode="sub")]),
            ball("brow_leaf", [0, H+.040, .127], [.062, .078, .022], GI, rotate=[-4, 0, 0]), ball("brow_eye", [0, H+.038, .137], [.026, .034, .014], REDL), ball("side_leaf", [.034, H+.026, .124], [.044, .034, .018], GI, rotate=[0, 16, 24], **m_),
            lathe("socket", [0, H+.150, 0], [[.046, 0], [.044, .010], [.024, .018], [.015, .030], [.021, .042], [.015, .052], [.014, .074], [.022, .082], [.020, .092], [0, .093]], GI), *[ball("rivet", [0, H+.010, 0], [.011]*3, GD, repeat=rad(24, .1345))]]
    drop = []
    for j, (y, r) in enumerate(((H-.034, .127), (H-.088, .137))):
        for i in range(5): a = 58+26*i-(0 if i < 4 else 0); nn = np.array([sin(a), 0, cos(a)]); drop.append(box(f"n{j}_{i}", R(nn*r+np.array([0, y, 0])), [.056, .062, .010], IR[(i*2+j) % 3], round=.22, rotate=frame(nn, (0, 1, .02), -8), **m_))
    nape = grp("nape", [lathe("o", [0, H, 0], [[.141, -.118], [.128, -.06], [.122, .004]], LE), lathe("i", [0, H, 0], [[.130, -.122], [.117, -.06], [.112, .008]], LE, mode="sub"), box("open", [0, H-.06, .15], [.5, .3, .19], LE, mode="sub")])
    nc = grp("nape_cords", [*[cyl(f"c{j}", [0, y, 0], r, .010, REDL, round=.5) for j, (y, r) in enumerate(((H-.018, .1365), (H-.070, .1455), (H-.120, .148)))], cyl("i", [0, H-.07, 0], .124, .3, REDL, mode="sub"), box("open", [0, H-.06, .15], [.5, .3, .165], LE, mode="sub")])
    ties = [spl("tie", [(.108, H-.010, .056, .006), (.112, H-.060, .072, .006), (.106, H-.110, .080, .007), (.110, H-.150, .078, .008)], REDL, **m_)]
    pl = [spl("core", [(0, H+.230, 0, .014), (0, H+.275, 0, .022), (0, H+.315, -.012, .020)], HAIR)]
    for i in range(11):
        a = 360*i/11+9; rr = (.062, .050, .070)[i % 3]; lo = (.10, .15, .125)[i % 3]; x, z = sin(a), cos(a); b = -.030
        pl.append(spl(f"hair{i}", [(x*.006, H+.236, z*.006, .010), (x*.026, H+.292, z*.026+b*.2, .015), (x*rr, H+.300, z*rr+b*.8, .016), (x*(rr+.020), H+.300-lo*.55, z*(rr+.020)+b, .013), (x*(rr+.018), H+.300-lo, z*(rr+.018)+b, .004)], (HAIR, "#8b231f")[i % 2], .003))
    f = .93; Z = lambda k: [grp("All", k, size=f)]
    about = ("Mass: an empty lamellar coat on a wooden stand: hollow elliptical rows of leather, waist drawn in, long skirt split before and behind. Repeats: iron plates by equal arc length in overlapping rows, each tilted over the next, with a red lacing cord per row; the shoulder guards and the helmet's neck guard are curved sheets of the same plates. "
             "Added: straps, two chest mirrors with a knotted cord between, belt with plaques and a lion mask that bites it. The helmet is a loose part: ribbed bowl, brim, brow leaf and a falling red horsehair plume in a tall socket. The stand is feet, braced post, shoulder bar and a turned block.")
    return about, tags("armor", ["armour", "lamellar armour", "chinese armour", "suit of armour", "general's armour", "body armor", "armour stand"], "ground", {"Wood": M("wood", finish=["polished"]), "Iron": M("iron"), "Leather": M("leather"), "Silk": M("silk"), "Bronze": M("bronze", finish=["gilded"]),
        "Iron_helmet": M("iron"), "Bronze_helmet": M("bronze", finish=["gilded"]), "Leather_helmet": M("leather"), "Silk_helmet": M("silk"), "Horsehair_plume": M("horsehair")}, setting=["palace", "battlefield"],
        parts={"helmet": {"layers": ["Iron_helmet", "Bronze_helmet", "Leather_helmet", "Silk_helmet", "Horsehair_plume"], "joint": "loose"}}, sockets={"worn": {"fits": "head", "at": R([0, (H+.004)*f, 0]), "size": r4(.228*f)}}), \
        [L("Wood", Z(wood), .55), L("Iron", Z([*plates, gp]), .42, .9), L("Leather", Z([hide, straps, gh, belt]), .7), L("Silk", Z([cords, hem, *edge, straps_e, gc, *knot]), .8), L("Bronze", Z([lion, *studs, *mir, gb]), .35, .9),
         L("Iron_helmet", Z([bowl, *drop]), .42, .9), L("Bronze_helmet", Z([ribs, *band]), .35, .9), L("Leather_helmet", Z([nape]), .7), L("Silk_helmet", Z([nc, *ties]), .8), L("Horsehair_plume", Z(pl), .85)]

def main(args):
    nf = ROOT / "_scratch/he47/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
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
