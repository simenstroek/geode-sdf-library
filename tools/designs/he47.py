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
    eye = tilt("eye", [cyl("white", [0, 0, 0], .25, .10, "#e2dccb", axis="z", round=.2), cyl("iris", [0, -.02, .03], .13, .10, "#23211f", axis="z", round=.2), cyl("rim", [0, 0, -.02], .29, .10, RED, axis="z", round=.2)], (0, 90-ny, 0), (xe+.05, ye, ze+.015))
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
        sockets={"head": {"takes": "head", "at": R(hy), "size": .082}}), [L("Bronze", bronze, .38, .85), L("Stone", stone, .75)]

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
