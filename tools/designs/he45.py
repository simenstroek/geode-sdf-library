"""HE45 Chinese large architecture: spirit screen, two memorial gates, seven-storey pagoda, bell tower, city gate, palace hall.
Usage: python tools/designs/he45.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)

Roof kit (after he29): slope() a shell between two huge ellipsoids with rounded tile rows and end discs; hipped() four of them, hip-and-gable with Xg, skirt with zi;
ridges with chiwen(), hip ridges with a horn and a file of beasts. octo(kids) and quad(kids) fold space by mirrors, so one half face makes all eight (four) sides."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, _arc
from he01 import spl, R, curve
from he29 import band, up_
from sh23 import M, tags, bx, count, sin, cos, r4, brickwork, LAC, LAC_D, OCH, OCH_D, OCH_L, GRN, TILE, TILE_D, TILE_L, MARBLE, MARBLE_D, GOLD, GRAN, GRAN_D, BRICK, MORTAR
from sh24 import BLUE
from sh27 import mrun, mpost, mslope, ML
FUN, TYPES = {}, {}
CH = "chinese/architecture/"; R2 = math.sqrt(2)
def design(p):
    def f(fn): t = p.split("/")[-1]; TYPES[t] = CH+p; FUN[t] = fn; return fn
    return f
YEL, MAR, GRY = (OCH, OCH_L, OCH_D), (MARBLE, ML, "#a9a59a"), (TILE, TILE_L, TILE_D)
GRN_L, GRN_D, BLU_D, CRM, SCREEN, DARK = "#56957b", "#2c5a47", "#24496b", "#ddd5c0", "#7d2a22", "#35130f"
def lum(**k): return M("lumber", finish=["lacquered"], **k)
def pnt(**k): return M("lumber", finish=["painted"], **k)
def glz(**k): return M("roof_tile", finish=["glazed"], hollow=True, **k)
def turn(n, kids, a, **k): return grp(n, kids, rotate=[0, a, 0], **k)
def at_(n, kids, p, **k): return grp(n, kids, at=R(p), **k)
def seam(q, b=.02): return {**q, "mode": "seam", "blend": b}

# ================================================================ folding
def octo(n, kids):
    """All eight faces from the half face 0 <= x <= z tan 22.5 (facing +z): three nested mirrors."""
    return grp(n, [grp("fold2", [grp("fold3", kids, mirror="x", rotate=[0, 157.5, 0])], mirror="x", rotate=[0, -22.5, 0])], mirror="xz", rotate=[0, -135, 0])
def quad(n, kids):
    """All four faces of a square from the half face 0 <= x <= z."""
    return grp(n, [grp("fold2", kids, mirror="x", rotate=[0, 135, 0])], mirror="xz", rotate=[0, -135, 0])
def both(n, f, a, b): return [grp(n+"_fb", f(*a), mirror="z"), grp(n+"_lr", [turn("turned", f(*b), 90)], mirror="x")]

# ================================================================ roofs
def slope(Wd, B, H, YE, LIFT, step, clip, gl, zi=0, wood=None, OUT=.16, raft=.30, course=.36, real=False):
    """One slope facing +z: its eave lifts and swings out to both ends (x +-Wd). wood: (rafter, tip, boards) or None. Gives tile, wood, ys(x, z)."""
    c, cl, cd = gl; sag = .066*math.hypot(B, H); zc, yc, RS = _arc(B, H, sag); k0 = RS*RS-(B-zc)**2; ax = RS*Wd/math.sqrt(k0-(math.sqrt(k0)-LIFT)**2); Rp = Wd*Wd/(2*OUT)
    ys = lambda x, z, g=0: YE+yc-math.sqrt(max(0, (RS+g)**2*(1-x*x/(ax+g)**2)-(z-zc)**2))
    ell = lambda n, g, col, **k: ball(n, [0, YE+yc, zc], [2*(ax+g), 2*(RS+g), 2*(RS+g)], col, **k)
    ext = lambda col, z=B: grp("extent", [bx("b", -Wd-.02, Wd+.02, YE-.55, YE+H+LIFT+.35, zi, B+.3, col), cyl("swing", [0, YE, z-OUT+Rp], Rp, 12, col, mode="sub")], mode="intersect")
    zeave = lambda x, z=B: z-OUT+x*x/(2*Rp); nr = 2*round(Wd/step)+1; pit = 2*Wd/nr; m = math.ceil(B/course)
    keep = lambda col, z, t: cyl("near_eave", [0, YE, z-OUT+Rp-t], Rp, 12, col, mode="intersect")
    def fins(n, w, st, g0, g1, col, z1, t, bl=0):
        """Rows running up the slope: slabs of width w at pitch st between two shells (g0 below, g1 above), from t inside the eave line z1 out to it."""
        nn = 2*round(Wd/st)+1; q = 2*Wd/nn; return grp(n, [box("slabs", [0, YE+H/2, B/2], [w, H+2.4, B+1], col, repeat=lin(nn, 1, 1, q)), ell("top", g0, col, mode="intersect", blend=bl), ell("under", g1, col, mode="sub", blend=bl), ext(col, z1), *([keep(col, z1, t)] if t else []), *clip(col)])
    tile = [grp("shell", [ell("low", .10, cd), ell("up", 0, cd, mode="sub"), ext(cd), *clip(cd)]),
            grp("rolls", [box("slabs", [0, YE+H/2, B/2], [pit*.56, H+2.4, B+1], c, repeat=lin(nr, 1, 1, pit)), ell("top", .03, c, mode="intersect"), ell("under", -.36*pit, c, mode="sub", blend=pit*.20),
                          box("courses", [0, YE+1, B/2], [2*Wd+1, 8, .006], cd, mode="seam", blend=.024, repeat=lin(1, 1, m, 0, 0, course)), ext(c), *clip(c)]),
            fins("discs", pit*.72, step, .37*pit, -.38*pit, cl, B+.05, .10, pit*.36)]
    if real:            # small roofs seen close: every end disc its own, sunk field and boss (one half, mirrored)
        q = []
        for i in range(nr//2+1): x = pit*i; z = zeave(x); q += [cyl(f"disc{i}", R([x, ys(x, z)+.02, z+.02]), pit*.37, .10, cl, axis="z", round=.12), cyl(f"boss{i}", R([x, ys(x, z)+.02, z+.07]), pit*.17, .05, c, axis="z", round=.3)]
        tile[-1] = grp("discs", [grp("half", q, mirror="x"), *clip(cl)])
    w = []
    if wood:
        c0, c1, c2 = wood; za = B-min(B*.62, 1.3)
        w = [*([grp("boards", [ell("low", .15, c2), ell("up", .09, c2, mode="sub"), ext(c2, B-.06), *clip(c2)])] if c2 else []),
             fins("rafters", .13, raft, .27, .10, c0, B-.20, min(B*.6, 1.4)), *([fins("tips", .14, raft, .28, .10, c1, B-.18, .05)] if c1 else [])]
    return dict(tile=tile, wood=w, ys=ys, ell=ell, zeave=zeave)

def lean_slope(Wd, B, H, YE, LIFT, step, gl, zi=0, wood=None, raft=.36, course=.40):
    """The same slope for a fold: straight eave in plan, sides left to the fold's mirrors; 13 shapes with rafters."""
    c, cl, cd = gl; sag = .066*math.hypot(B, H); zc, yc, RS = _arc(B, H, sag); k0 = RS*RS-(B-zc)**2; ax = RS*Wd/math.sqrt(k0-(math.sqrt(k0)-LIFT)**2)
    ys = lambda x, z, g=0: YE+yc-math.sqrt(max(0, (RS+g)**2*(1-x*x/(ax+g)**2)-(z-zc)**2)); ell = lambda n, g, col, **k: ball(n, [0, YE+yc, zc], [2*(ax+g), 2*(RS+g), 2*(RS+g)], col, **k)
    nr = 2*round(Wd/step)+1; pit = 2*Wd/nr; m = math.ceil((B-zi)/course); yt = ys(0, zi)+LIFT+.25; ym = (YE-.5+yt)/2; hh = yt-YE+.5
    def fins(n, w, n_, q, g0, g1, col, z0, z1, bl=0): return [box("slabs", [0, ym, (z0+z1)/2], [w, hh, z1-z0], col, repeat=lin(n_, 1, 1, q)), ell("top", g0, col, mode="intersect", blend=bl), ell("under", g1, col, mode="sub", blend=bl)]
    nf = 2*round(Wd/raft)+1
    return dict(ys=ys, tile=[grp("shell", [ell("low", .10, cd), ell("up", 0, cd, mode="sub"), bx("b", -Wd-.1, Wd+.1, ym-hh/2, ym+hh/2, zi, B, cd, mode="intersect")]), grp("rolls", fins("rolls", pit*.56, nr, pit, .03, -.36*pit, c, zi, B, pit*.20)+[box("courses", [0, ym, (zi+B)/2], [2*Wd+1, 8, .006], cd, mode="seam", blend=.024, repeat=lin(1, 1, m, 0, 0, course))]),
                             grp("discs", fins("discs", pit*.72, nr, pit, .37*pit, -.38*pit, cl, B-.06, B+.06, pit*.36))], wood=[grp("rafters", fins("rafters", .13, nf, 2*Wd/nf, .27, .09, wood, max(zi, B-1.5), B-.16))])

def chiwen(n, gl, s, p=(0, 0, 0)):
    """Ridge-end dragon 1 unit high: bites the ridge toward -x, the tail curls over inward."""
    c, cl, cd = gl; Z = dict(mirror="z")
    return grp(n, [box("body", [.10, .32, 0], [.40, .66, .30], c, round=.18), box("snout", [-.17, .43, 0], [.36, .20, .27], c, round=.35), box("nose", [-.30, .52, 0], [.13, .10, .22], cl, round=.6), box("jaw", [-.15, .10, 0], [.36, .16, .27], c, round=.3),
                   spl("lip", [(-.33, .34, .13, .028), (-.12, .33, .15, .028), (.0, .25, .15, .03), (-.10, .19, .15, .028), (-.31, .17, .13, .024)], cl, **Z), ball("eye", [-.06, .50, .13], [.11, .11, .09], cl, **Z), spl("brow", [(-.18, .56, .11, .03), (-.05, .60, .14, .04), (.10, .60, .14, .025)], cl, **Z),
                   spl("tail", [(.14, .56, 0, .17), (.24, .78, 0, .14), (.17, .98, 0, .115), (.0, 1.03, 0, .09), (-.09, .93, 0, .07), (-.02, .85, 0, .045)], c), spl("fin", [(.27, .10, 0, .07), (.37, .36, 0, .06), (.40, .56, 0, .045), (.34, .72, 0, .02)], cl),
                   cyl("whorl", [.14, .27, 0], .10, .34, cl, axis="z", round=.1), cyl("whorl_in", [.14, .27, 0], .055, .6, cd, axis="z", mode="seam", blend=.02), spl("sword", [(.06, .60, 0, .05), (-.02, .80, 0, .035)], cl)], at=R(p), size=s)
def beast(n, y, z, s, gl, big=False):
    """Little seated figure on a hip ridge, looking out along +z; the big one is the horned guardian."""
    c, cl, cd = gl
    k = [spl("body", [(0, .02, -.16, .15), (0, .28, -.06, .19), (0, .55, .0, .16), (0, .72, .12, .15), (0, .68, .33, .085)], cl)]
    k.append(spl("tail", [(0, .06, -.26, .09), (0, .40, -.36, .08), (0, .66, -.30, .04)], c) if not big else spl("horn", [(.08, .82, .10, .07), (.13, .93, -.08, .06), (.14, .90, -.28, .03)], cl, mirror="x"))
    return grp(n, k, at=R([0, y, z]), size=s)
def hip_ridge(hy, d0, d1, gl, k=1., beasts=0, sp=.36):
    """Ridge on the diagonal, in the plane x = 0, from d0 out to the eave corner at d1; hy(d) is the height of the tiles there. Ends in an upturned horn."""
    c, cl, cd = gl; ds = np.linspace(d0, d1-.02, 7); p = [(0, hy(d)+.03, d) for d in ds]; y, z = p[-1][1:]
    out = [band("hip_wall", up_(p, .05*k), .20*k, .17*k, c), band("hip_line", up_(p, .175*k), .25*k, .032*k, cl), spl("hip_roll", up_and(p, .255*k, .088*k)+[(0, y+.32*k, z+.13*k, .085*k), (0, y+.50*k, z+.26*k, .072*k), (0, y+.64*k, z+.27*k, .052*k)], c),
           cyl("hip_disc", [0, y+.06*k, z+.05*k], .16*k, .14*k, cl, axis="z", round=.12), cyl("hip_disc_in", [0, y+.06*k, z+.10*k], .10*k, .10*k, cd, axis="z")]
    if beasts:
        for i in range(beasts): q = d1-.10*k-sp*k*(i+.55); out.append(beast(f"beast{i}", hy(q)+.33*k, q, .34*k, gl))
        q = d1-.10*k-sp*k*(beasts+.9); out.append(beast("guardian", hy(q)+.33*k, q, .52*k, gl, True))
    return out
def up_and(p, d, r): return [(a, b+d, c, r) for a, b, c in p]
def hipped(A, B, H, YE, LIFT, step, gl=YEL, Xg=None, zi=0, k=1., beasts=0, wood=(GRN, None, None), gable=LAC, cw=1.0, **o):
    """Roof over half sizes A (x) >= B (z), eave at YE, ridge at YE+H. Xg: gable planes at x +-Xg over the hips. zi: skirt round a storey. Gives tile, wood, gilt, ys, e."""
    c, cl, cd = gl; e = A-B; Q = A+.6; hb = lambda off, col, **q: box("hip_clip", [0, YE+(H+LIFT)/2, Q-off], R([Q*R2, H+LIFT+2, Q*R2]), col, rotate=[0, 45, 0], **q)
    front = (lambda col: [grp("region", [hb(e, col), bx("gabled", -Xg, Xg, YE-6, YE+9, -1, 9, col)], mode="intersect")]) if Xg else (lambda col: [hb(e, col, mode="intersect")])
    f = slope(A, B, H, YE, LIFT, step, front, gl, zi, wood, **o); yf = f["ys"]; zs = max(zi, Xg-.34-e) if Xg else zi
    s = slope(B, B, H, YE, LIFT, step, lambda col: [hb(0, col, mode="intersect")], gl, zs, wood, **o); ysd = s["ys"]
    fb = lambda q: grp("fb", q, mirror="z"); lr = lambda q: grp("lr", [grp("turned", q, at=[r4(e), 0, 0], rotate=[0, 90, 0])], mirror="x")
    tile = [fb(f["tile"]), lr(s["tile"])]; w = [fb(f["wood"]), lr(s["wood"])] if wood else []; gilt = []
    hy = lambda d: max(ysd(d/R2, d/R2), yf(d/R2+e, d/R2)); d0 = (Xg-e-.12 if Xg else max(zi, .04))*R2
    tile.append(grp("hips", [grp("hip", hip_ridge(hy, d0, B*R2, gl, k, beasts), at=[r4(e), 0, 0], rotate=[0, 45, 0])], mirror="xz")); Xe = Xg or e
    if not zi:
        yr = yf(0, 0); X = Xe+.05*k
        if yf(Xe, 0)-yr < .06: ridge = [bx("ridge", -X, X, yr-.10, yr+.27*k, -.13*k, .13*k, c), bx("ridge_line", -X, X, yr+.10*k, yr+.15*k, -.165*k, .165*k, cl, .2), bx("ridge_line2", -X, X, yr+.25*k, yr+.30*k, -.165*k, .165*k, cl, .2), cyl("ridge_roll", [0, yr+.36*k, 0], .10*k, 2*X, c, axis="x", round=.05)]
        else: xs = np.linspace(-X, X, 9); p = [(x, yf(x, 0), 0) for x in xs]; ridge = [band("ridge", up_(p, .10*k), .26*k, .20*k, c, 2), band("ridge_line", up_(p, .28*k), .33*k, .035*k, cl, 2), spl("ridge_roll", up_and(p, .37*k, .10*k), c)]
        tile += [grp("Ridge", ridge), grp("ends", [chiwen("chiwen", gl, 1.05*k*cw, (X-.10*k, yf(Xe, 0)+.02*k, 0))] if cw else
                 [spl("ridge_horn", [(X-.12*k, yf(Xe, 0)+.05*k, 0, .16*k), (X+.02*k, yf(Xe, 0)+.36*k, 0, .15*k), (X+.10*k, yf(Xe, 0)+.62*k, 0, .10*k), (X-.02*k, yf(Xe, 0)+.80*k, 0, .06*k), (X-.14*k, yf(Xe, 0)+.74*k, 0, .035*k)], cl)], mirror="x")]
    if Xg:
        zz = np.linspace(.06, B-(A-Xg)+.05, 6); x = Xg-.09*k; dp = [(x, yf(x, z)+.03, z) for z in zz]; y, z = dp[-1][1:]
        tile.append(grp("descending", [band("desc", up_(dp, .05*k), .19*k, .16*k, c), band("desc_line", up_(dp, .17*k), .24*k, .032*k, cl), spl("desc_roll", up_and(dp, .245*k, .085*k), c), beast("desc_beast", y+.22*k, z-.02, .50*k, gl, True)], mirror="xz"))
        tile[-1]["children"][-1]["at"][0] = r4(x); yb = ysd(0, Xg-.3-e)-.12; back = lambda nn, g, col, **q: grp(nn, [f["ell"]("b", g, col)], rotate=[0, 180, 0], **q)
        w.append(grp("gable", [bx("board", Xg-.36, Xg-.28, yb, YE+H+LIFT, -B, B, gable), box("boards", [Xg, YE+H/2, 0], [2, 9, .008], LAC_D, repeat=lin(1, 1, 9, 0, 0, .30), mode="seam", blend=.02), f["ell"]("under_f", .10, gable, mode="sub"), back("under_b", .10, gable, mode="sub")], mirror="x"))
        w.append(grp("barge", [f["ell"]("low", .34, gable), f["ell"]("up", .09, gable, mode="sub"), bx("strip", Xg-.15, Xg-.05, YE-1, YE+H+LIFT+.2, 0, B-(A-Xg)+.02, gable, mode="intersect")], mirror="xz"))
        yg = yf(0, 0)-.62*k; gilt += [grp("gable_gilt", [ball("knob", [Xg-.27, yg, 0], [.10, .34*k, .34*k], GOLD), ball("ribbon", [Xg-.27, yg-.30*k, .20*k], [.08, .42*k, .15*k], GOLD, rotate=[-28, 0, 0], mirror="z"), ball("drop", [Xg-.27, yg-.42*k, 0], [.08, .40*k, .16*k], GOLD)], mirror="x")]
    return dict(tile=tile, wood=w, gilt=gilt, ys=yf, e=e)
def scaled(r, s, p=(0, 0, 0)):
    """The same roof s times as large, set at p."""
    g = lambda q: [grp("roof", q, at=R(p), size=s)] if q else []
    return dict(tile=g(r["tile"]), wood=g(r["wood"]), gilt=g(r["gilt"]), ys=lambda x, z, y_=r["ys"]: p[1]+s*y_((x-p[0])/s, (z-p[2])/s))

# ================================================================ painted carpentry (facing +z, centred on x = 0)
PAINT = dict(beam=GRN, blue=BLUE, dark=GRN_D, core="#7a2b23", gap=LAC, line=GOLD)
def brackets(X, Z, y, nx, nz, k=1., tiers=2, C=PAINT, h=.23, out=.27):
    """Bracket sets round a block X by Z (half sizes): every arm is one bar right through, so front and back, left and right come from one repeat. nx, nz: sets along x and z.
    Gives painted wood, gilt, height of the top, reach."""
    qx, qz = 2*X/nx, 2*Z/nz; rx, rz = lin(nx+1, 1, 1, qx), lin(1, 1, nz+1, 0, 0, qz); H = (tiers*h+.30)*k
    w = [box("core", [0, y+H/2, 0], [2*X, H, 2*Z], C["core"]), box("block_x", [0, y+.07*k, 0], [.24*k, .14*k, 2*Z+.26*k], C["blue"], repeat=rx), box("block_z", [0, y+.07*k, 0], [2*X+.26*k, .14*k, .24*k], C["blue"], repeat=rz)]; ax, az = min(qx*.66, .62*k), min(qz*.66, .62*k)
    for j in range(tiers):
        yy = y+(.20+h*j)*k; o = out*(j+1)*k
        w += [box(f"arm_x{j}", [0, yy, 0], [.12*k, .13*k, 2*(Z+o)+.16*k], C["beam"], repeat=rx), box(f"arm_z{j}", [0, yy, 0], [2*(X+o)+.16*k, .13*k, .12*k], C["beam"], repeat=rz),
              box(f"cross_x{j}", [0, yy+.115*k, 0], [ax, .10*k, .12*k], C["blue"], repeat=lin(nx+1, 1, 2, qx, 0, 2*(Z+o))), box(f"cross_z{j}", [0, yy+.115*k, 0], [.12*k, .10*k, az], C["blue"], repeat=lin(2, 1, nz+1, 2*(X+o), 0, qz))]
    yt = y+(.20+h*tiers)*k+.03*k; o = out*tiers*k
    w += [box("purlin_x", [0, yt, 0], [2*(X+o)+.16*k, .14*k, .15*k], C["beam"], bevel=.2, repeat=lin(1, 1, 2, 0, 0, 2*(Z+o))), box("purlin_z", [0, yt, 0], [.15*k, .14*k, 2*(Z+o)+.16*k], C["beam"], bevel=.2, repeat=lin(2, 1, 1, 2*(X+o)))]
    yy = y+(.20+h*(tiers-1))*k
    g = [box("nose_x", [0, yy, 0], [.13*k, .14*k, 2*(Z+o)+.24*k], C["line"], repeat=rx), box("nose_z", [0, yy, 0], [2*(X+o)+.24*k, .14*k, .13*k], C["line"], repeat=rz)] if C["line"] else []
    if g: w += [box("nose_cut_x", [0, yy, 0], [.145*k, .15*k, 2*(Z+o)+.18*k], C["beam"], repeat=rx), box("nose_cut_z", [0, yy, 0], [2*(X+o)+.18*k, .15*k, .145*k], C["beam"], repeat=rz)]
    return w, g, yt+.07*k, o
def eaves(X, Z, y, nx, nz, k=1., sets=3, tiers=2, C=PAINT, setsz=None):
    """Painted beams on the columns of an X by Z hall (half sizes; nx, nz bays), a gold-lined blue panel in every bay, a plate, then the bracket sets. y: underside of the lower beam."""
    px, pz = 2*X/nx, 2*Z/nz; rx, rz = lin(nx, 1, 1, px), lin(1, 1, nz, 0, 0, pz); d = lambda e: [2*X+e*k, 2*Z+e*k]
    sl = lambda n, y0, y1, e, c, **q: box(n, [0, y+(y0+y1)/2*k, 0], [2*X+e*k, (y1-y0)*k, 2*Z+e*k], c, **q)
    w = [sl("beam_low", 0, .26, .22, C["beam"], bevel=.03), sl("gap", .25, .37, .08, C["gap"]), sl("beam", .36, .70, .30, C["beam"], bevel=.03), sl("plate", .70, .79, .46, C["dark"])]
    for nm, yy, h, e, f in (("panel", .53, .22, .335, .50), ("panel_low", .13, .16, .250, .42)): w += [box(nm+"_x", [0, y+yy*k, 0], [px*f, h*k, 2*Z+e*k], C["blue"], repeat=rx), box(nm+"_z", [0, y+yy*k, 0], [2*X+e*k, h*k, pz*f], C["blue"], repeat=rz)]
    g = [box("lines_x", [0, y+.53*k, 0], [px*.54, .035*k, 2*Z+.35*k], C["line"], repeat=lin(nx, 2, 1, px, .25*k)), box("lines_z", [0, y+.53*k, 0], [2*X+.35*k, .035*k, pz*.54], C["line"], repeat=lin(1, 2, nz, 0, .25*k, pz)),
         box("ends_x", [0, y+.53*k, 0], [.05*k, .345*k, 2*Z+.325*k], C["line"], repeat=lin(2*nx, 1, 1, px/2)), box("ends_z", [0, y+.53*k, 0], [2*X+.325*k, .345*k, .05*k], C["line"], repeat=lin(1, 1, 2*nz, 0, 0, pz/2)), sl("low_line", .235, .265, .245, C["line"])]
    b, bg, yt, o = brackets(X, Z, y+.785*k, nx*sets, nz*(setsz or sets), k, tiers, C); return w+b, g+bg, yt, o
def seat(ys, YE, z, s=1.): """How far the tiles lie above the eave level at depth z."""; return ys(0, z)-YE

def wing(n, x, y, z, w, h, d, hand, c=GRN, cg=GOLD):
    """Carved bracket under a beam, its corner at (x, y), reaching along hand*x and down: a scalloped board with a curl."""
    k = [bx("board", 0, w, -h, 0, -d/2, d/2, c), cyl("bow", [w*1.02, -h*1.02, 0], h*.62, 2, c, axis="z", mode="sub"), cyl("bow2", [w*.36, -h*1.12, 0], h*.30, 2, c, axis="z", mode="sub"), cyl("bow3", [w*1.02, -h*.20, 0], h*.17, 2, c, axis="z", mode="sub")]
    g = [cyl("curl", [w*.27, -h*.40, 0], h*.21, d+.05, cg, axis="z", round=.1), cyl("curl_in", [w*.27, -h*.40, 0], h*.12, d+.2, c if c != MARBLE else MARBLE_D, axis="z", mode="seam", blend=.012), cyl("curl2", [w*.62, -h*.24, 0], h*.13, d+.05, cg, axis="z", round=.1)]
    t = lambda q: [grp(n, q, at=R([x, y, z]), rotate=[0, 0 if hand > 0 else 180, 0])]
    return t(k), t(g)
def screen(X, Z, y0, y1, n, door=None, leaves=4):
    """Lattice screens in n bays between y0 and y1: a red board with sunk lights, bars in them, raised lower panels and a transom. door: half width and height of an opening in the middle."""
    p = 2*X/n; q = p*.90/leaves; h = y1-y0; ya, yb, yt = y0+h*.36, y0+h*.76, y0+h*.82
    def rows(nm, w, yy0, yy1, z, d, c, **k): return grp(nm, [box("leaf", R([0, (yy0+yy1)/2, z]), R([w, yy1-yy0, d]), c, repeat=lin(leaves, 1, 1, q))], repeat=lin(n, 1, 1, p), **k)
    dr = [] if not door else [bx("door", -door[0], door[0], y0-.2, y0+door[1], Z-1, Z+1, DARK, mode="sub")]
    nb = max(4, round(2*X/.17)); board = [bx("board", -X, X, y0, y1, Z-.09, Z+.07, LAC), rows("lights", q*.74, ya, yb, Z+.07, .16, DARK, mode="sub"), rows("transom", q*.74, yt, y1-h*.05, Z+.07, .16, DARK, mode="sub"),
             box("bars", R([0, (ya+y1)/2, Z+.012]), R([.045, y1-ya, .055]), SCREEN, repeat=lin(nb, 1, 1, 2*X/nb)), box("cross", R([0, (ya+yb)/2, Z+.012]), R([2*X, .045, .05]), SCREEN, repeat=lin(1, max(3, round((yb-ya)/.2)), 1, 0, (yb-ya)/max(3, round((yb-ya)/.2)))),
             box("rails", R([0, y0+h*.06, Z]), R([2*X, h*.05, .22]), LAC_D), rows("panels", q*.70, y0+h*.12, y0+h*.31, Z+.07, .06, "#a23a2c"), *dr]
    return board
def columns(X, Z, y0, y1, n, r, ends=True, c=LAC):
    p = 2*X/n; m = n+1 if ends else n-1
    return [cyl("columns", [0, (y0+y1)/2, Z], r*1.02, y1-y0, c, cone=.10, repeat=lin(m, 1, 1, p))]
def drums(X, Z, y, n, r, h=.16, ends=True):
    p = 2*X/n; m = n+1 if ends else n-1
    return [cyl("drums", [0, y+h/2-.02, Z], r*1.5, h+.04, MARBLE, round=.35, repeat=lin(m, 1, 1, p)), box("pads", [0, y+.02, Z], [r*3.6, .07, r*3.6], MARBLE_D, repeat=lin(m, 1, 1, p))]
def railing(X, Z, y, n, h=.95, c=LAC):
    """Wooden balustrade: posts with gilt caps, three rails, short bars and a cross-barred lower field."""
    p = 2*X/n
    return [box("post", [0, y+h/2, Z], [.13, h+.10, .13], c, repeat=lin(n+1, 1, 1, p)), box("hand", [0, y+h*.93, Z], [2*X+.24, .10, .13], c, round=.3), box("mid", [0, y+h*.66, Z], [2*X, .06, .08], c), box("foot", [0, y+h*.10, Z], [2*X, .08, .09], c),
            box("struts", [0, y+h*.80, Z], [.06, h*.24, .06], c, repeat=lin(n*2, 1, 1, p/2)), box("bars", [0, y+h*.38, Z], [.045, h*.56, .05], c, repeat=lin(n*5, 1, 1, p/5)), box("bar_mid", [0, y+h*.38, Z], [2*X, .045, .05], c)], \
           [ball("caps", [0, y+h+.09, Z], [.17, .17, .17], GOLD, repeat=lin(n+1, 1, 1, p))]

# ================================================================ spirit screen
@design("walls/screen_wall")
def screen_wall():
    from he41 import dhead, dbody, dleg, cloud, pearl, scroll
    from he42 import drop
    BL, BD, BK = "#7b7d7b", "#565957", "#4a4d4c"; P = dict(C="#858884", G=BK, D="#929590", E="#9fa19b", F=BD)
    X, Z = 2.22, .30; ST, SD = "#a5a39b", "#7d7b74"
    stone = [bx("foot", -2.40, 2.40, 0, .20, -.50, .50, ST, .05), bx("step", -2.34, 2.34, .19, .34, -.45, .45, ST, .1), bx("waist", -2.26, 2.26, .33, .56, -.37, .37, "#96948c"), bx("lip", -2.35, 2.35, .55, .68, -.46, .46, ST, .12), bx("lip2", -2.29, 2.29, .67, .74, -.40, .40, ST, .1),
             box("panels", [0, .445, 0], [.60, .13, .80], ST, round=.1, repeat=lin(6, 1, 1, .74)), box("panels_side", [0, .445, 0], [4.58, .13, .46], ST, round=.1),
             box("joints", [0, .17, 0], [.012, .34, 4], SD, mode="seam", blend=.018, repeat=lin(5, 1, 1, .92))]
    # body: brick piers and frame round a sunk field of square tiles set on the diagonal
    y0, y1 = .73, 2.62; fx, f0, f1 = 1.80, .93, 2.44; yc = (f0+f1)/2
    grid = lambda a: grp(f"grid{a}", [box("g", [0, 0, 0], [6, .010, 1.2], BD, repeat=lin(1, 11, 1, 0, .30, 0))], at=[0, yc, 0], rotate=[0, 0, a], mode="seam", blend=.013)
    field = grp("field", [bx("field", -fx-.05, fx+.05, f0-.05, f1+.05, -.215, .215, BRICK), grid(45), grid(-45)])
    pier = brickwork("bricks", -X, X, y0, y1, 2*Z, ch=.09, bl=.37, j=.011, deep=.010, tone=False, c=BRICK, m="#8f8f89")
    side = [box("bed_s", [0, (y0+y1)/2, 0], [2*X+.02, .011, 2*Z-.03], "#8f8f89", mode="seam", blend=.010, repeat=lin(1, 20, 1, 0, .09, 0))]
    wall = grp("wall", [pier, *side, bx("hole", -fx, fx, f0, f1, -1, 1, BD, mode="sub")])
    fr = lambda n, g, w, z, c: grp(n, [bx("o", -fx-g, fx+g, f0-g, f1+g, -z, z, c, .02), bx("i", -fx-g+w, fx+g-w, f0-g+w, f1+g-w, -1, 1, c, mode="sub")])
    frame = [fr("frame", .10, .11, Z+.035, BL), fr("frame_in", .0, .05, Z-.025, "#6a6d6b"), *[bx(f"cap_course{i}", -X-g, X+g, ya, yb, -Z-g, Z+g, c, .08) for i, (g, ya, yb, c) in enumerate(((.035, 2.60, 2.68, BL), (.07, 2.67, 2.73, "#626564"), (.13, 2.90, 2.97, BL)))],
             bx("frieze", -X-.03, X+.03, 2.70, 2.93, -Z-.03, Z+.03, "#626564"), box("blocks", [0, 2.815, 0], [.17, .15, 2*Z+.26], BL, repeat=lin(13, 1, 1, .365)), box("blocks_side", [0, 2.815, 0], [2*X+.26, .15, .17], BL, repeat=lin(1, 1, 2, 0, 0, .33)), box("arms", [0, 2.86, 0], [.27, .07, 2*Z+.20], BL, repeat=lin(13, 1, 1, .365))]
    # relief on both faces: a dragon after its pearl among clouds, in a long lens; a fan of curls in every corner
    path = [(1.00, .16, .140), (.74, -.26, .165), (.34, -.50, .180), (-.04, -.16, .188), (-.24, .38, .188), (-.64, .68, .182), (-1.04, .40, .170), (-1.20, -.12, .155), (-1.50, -.44, .130), (-1.90, -.34, .100), (-2.16, -.02, .070), (-2.42, .06, .040)]
    k = [grp("Body", dbody(path, P, -1, .0, step=2.05, t0=.25, fin=2.9, belly=2.3, fl=-.03)),
         *dleg("fore", [(.62, -.28), (.92, -.62), (1.26, -.60), (1.42, -.50)], 20, P, r=.105, cl=.15), *dleg("fore2", [(.40, -.30), (.38, .12), (.62, .40), (.60, .56)], 80, P, r=.10, cl=.14, elbow=150),
         *dleg("hind", [(-1.02, .20), (-1.36, .46), (-1.64, .40), (-1.78, .34)], 190, P, r=.100, cl=.14), *dleg("hind2", [(-1.10, -.18), (-.86, -.56), (-.56, -.66), (-.42, -.66)], 5, P, r=.095, cl=.14)]
    hd = drop(dhead(P), "incisor", "bridge", "molar", "tine", "beard3", "whisker", "crest", "tooth")
    k += [grp("Head", [grp("h", hd, rotate=[0, 90, 0])], at=[1.20, .42, .02], rotate=[0, 0, -4], size=.86), *pearl("pearl", 2.17, .10, .17, P, (100, 160, 20))]
    for i, (x, y, s, t) in enumerate(((.20, .82, 1.15, 0), (-1.56, .82, .95, 10), (1.96, -.46, .95, 170), (.06, -.94, 1.0, 180), (-1.06, -.86, 1.0, 185), (1.86, .72, .85, -10), (-2.12, -.62, .75, 200))): k.append(cloud(f"cloud{i}", x, y, s, P, t, tail=i in (0, 3, 5)))
    rel = grp("Relief", [grp("r", [*k, box("behind", [0, 0, -2.05], [9, 9, 4], BD, mode="sub")], at=[.06, yc+.02, .205], size=.655)], mirror="z")
    cl_ = lambda n, x, y, r: grp(n, [cyl("boss", [0, 0, 0], r, .07, P["C"], axis="z", round=.2), cyl("ring", [0, 0, 0], r*.60, 1, BK, axis="z", mode="seam", blend=.014), ball("eye", [0, 0, .03], [r*.6, r*.6, .05], P["E"])], at=[x, y, 0])
    fan = [box("tri", [0, 0, 0], [.78, .78, .035], P["C"], rotate=[0, 0, 45]), box("tri_in", [0, 0, .02], [.66, .66, .03], BD, rotate=[0, 0, 45], mode="sub"), cl_("c0", -.125, -.125, .092), cl_("c1", -.33, -.095, .062), cl_("c2", -.095, -.33, .062), ball("leaf", [-.235, -.235, .0], [.17, .07, .06], P["E"], rotate=[0, 0, 45]), box("keep", [-.5, -.5, 0], [1, 1, 1], BD, mode="intersect")]
    corner = grp("Corners", [at_("top", [grp("t", fan)], (fx-.03, f1-.03, .222)), at_("low", [grp("t", fan, rotate=[0, 0, -90])], (fx-.03, f0+.03, .222))], mirror="xz")
    r = scaled(hipped(4.05, 1.32, .86, 0, .20, .30, YEL, k=1.0, beasts=0, wood=None, OUT=.10, course=.34, cw=.9, real=True), .62, (0, 2.985, 0))
    tile = r["tile"]+[bx("bed", -X-.10, X+.10, 2.95, 3.10, -Z-.12, Z+.12, OCH_D), bx("bed2", -X+.35, X-.35, 3.05, 3.30, -.20, .20, OCH_D)]
    about = ("Mass: a free-standing grey brick wall 4.44 m long and .60 thick on a moulded stone base, both faces alike (built once, mirrored in z). Cut: a sunk field inside a stepped brick frame, floor of square tiles laid on the diagonal (seams), running-bond joints. Relief on both faces: a scaled dragon runs after its flaming pearl among clouds, "
             "in a long lens, and a fan of curls in every corner (one, mirrored). Brick frieze of bracket blocks (repeat); hipped roof of ochre tiles whose corners lift, stacked ridge with dragon ends, hip ridges with horns. Garden walls can end against its sides: sockets at x +-2.22.")
    return about, tags("wall", ["spirit screen", "screen wall", "dragon wall", "chinese screen", "carved brick wall", "yingbi"], "ground", {"Stone": M("granite"), "Brick": M("brick", finish=["carved"]), "Tile": glz()}, setting=["palace", "temple", "home"], depicts="dragon",
                       sockets={"left": {"joins": "wall", "at": [-X, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [X, 0, 0], "dir": [1, 0, 0]}}), \
        [L("Stone", stone, .85), L("Brick", [wall, field, *frame, rel, corner], .9), L("Tile", tile, .3)]

# ================================================================ memorial gates
def beam3(n, x0, x1, y0, y1, d, C=PAINT, m=1):
    """Painted tie beam between posts: green, blue panels, gold lines; both faces."""
    x, y, h = (x0+x1)/2, (y0+y1)/2, y1-y0; p = (x1-x0)/m
    return [bx(n, x0, x1, y0, y1, -d/2, d/2, C["beam"], bevel=.06), box(n+"_panel", R([x, y, 0]), R([p*.44, h*.60, d+.04]), C["blue"], repeat=lin(m, 1, 1, p), bevel=.1)], \
           [box(n+"_line", R([x, y, 0]), R([p*.50, h*.075, d+.055]), C["line"], repeat=lin(m, 2, 1, p, h*.66)), box(n+"_ends", R([x, y, 0]), R([h*.12, h*1.0, d+.03]), C["line"], repeat=lin(2*m, 1, 1, p*.64 if m == 1 else p/2))]
@design("gates/paifang_wood")
def paifang_wood():
    XI, XO = 1.90, 4.50; r = .23; D = .30; stone, wood, beam, gilt, tile = [], [], [], [], []
    TEAL, OR = "#3b8a86", "#b5722b"
    def foot(x):
        k = [bx("sole", -.56, .56, 0, .16, -.62, .62, MARBLE_D, .04), box("low", [0, .52, 0], [.98, .74, 1.08], MARBLE, cone=.07), bx("band", -.49, .49, .86, .97, -.54, .54, ML, .3), box("high", [0, 1.24, 0], [.88, .58, .98], MARBLE, cone=.05), bx("cap", -.47, .47, 1.50, 1.64, -.52, .52, ML, .2), box("cap_top", [0, 1.70, 0], [.84, .14, .94], MARBLE, cone=.25)]
        for i, (y, h, z) in enumerate(((.50, .44, .535), (1.23, .36, .485))): k += [box(f"sunk{i}", [0, y, 0], [.60, h, 2*z], MARBLE_D, mode="sub", repeat=None) if 0 else grp(f"sunk{i}", [bx("f", -.30, .30, y-h/2, y+h/2, z-.05, z+.3, MARBLE_D)], mode="sub", mirror="z"), grp(f"rosette{i}", [ball("petals", [0, 0, 0], [.085, .15, .08], ML, repeat=rad(8, h*.24, "z")), ball("heart", [0, 0, .01], [.12, .12, .10], ML), cyl("rim", [0, 0, 0], h*.42, .5, "#9a968b", axis="z", mode="seam", blend=.01)][:2], at=R([0, y, z-.05]), mirror="z")]
        return at_(f"foot{x}", k, (x, 0, 0))
    mx = lambda n, q: [grp(n, q, mirror="x")]
    stone += mx("feet", [foot(XI), foot(XO)])
    wood += mx("posts", [lathe("inner", [XI, 0, 0], [[r*1.03, 1.70], [r*1.03, 3.0], [r*.95, 5.0]], LAC), lathe("outer", [XO, 0, 0], [[r, 1.70], [r, 2.9], [r*.93, 4.3]], LAC), cyl("ring", [XI, 1.80, 0], r+.035, .10, LAC_D, round=.3), cyl("ring2", [XO, 1.80, 0], r+.035, .10, LAC_D, round=.3)])
    def add(q, m=False): beam.extend(mx("m", q[0]) if m else q[0]); gilt.extend(mx("m", q[1]) if m else q[1])
    # middle opening: two tie beams with a panelled board between, side openings a step lower
    add(beam3("tie", -XI, XI, 3.70, 4.08, D, m=2)); add(beam3("top", -XI-.05, XI+.05, 4.50, 4.92, D+.06, m=2)); add(beam3("tie_s", XI, XO, 3.10, 3.42, D-.04), True); add(beam3("top_s", XI, XO, 3.82, 4.16, D), True)
    wood += [bx("board", -XI, XI, 4.05, 4.53, -.07, .07, LAC), *mx("board_s", [bx("b", XI, XO, 3.40, 3.85, -.07, .07, LAC)])]
    fr = lambda n, x, y, w, h, m, p, c: ([box(n+"_field", R([x, y, 0]), R([w-.08, h-.08, .19]), c, repeat=lin(m, 1, 1, p), bevel=.1)], [box(n+"_frame", R([x, y, 0]), R([w, h, .165]), GOLD, repeat=lin(m, 1, 1, p))])
    add(fr("mid_panels", 0, 4.29, .74, .34, 4, .86, OR)); add(fr("side_panels", 3.20, 3.62, .62, .30, 3, .76, OR), True)
    for x, y, h_, w_ in ((XI-.15, 3.71, -1, .78), (XI+.15, 3.11, 1, .60), (XO-.15, 3.11, -1, .60)): add(wing("wing", x, y, 0, w_, .42, .13, h_), True)
    # storeys over the beams: red posts, blank tablet in a gilt frame, brackets, a little hipped roof
    s = .60
    def storey(n, x, y0, y1, X, A, B, H, k, nx, nz, tab=None, lift=.20, cw=.82, pit=.31):
        Z = .20; w, b, g = [], [], []
        if tab:
            w += [box("jamb", R([X-.09, (y0+y1)/2, 0]), R([.19, y1-y0, .32]), LAC, mirror="x"), bx("back", -X+.1, X-.1, y0, y1, -.10, .10, LAC_D)]; tw, th = 2*X-.62, y1-y0-.22; yc = (y0+y1)/2
            g += [box("frame", R([0, yc, 0]), R([tw, th, .30]), GOLD, bevel=.05), box("frame_cut", R([0, yc, 0]), R([tw-.20, th-.20, .60]), GOLD, mode="sub")]; b += [box("tablet", R([0, yc, 0]), R([tw-.18, th-.18, .23]), TEAL), bx("rail", -X-.04, X+.04, y1-.10, y1+.04, -.20, .20, GRN)]
        bw, bg, yt, o = brackets(X, Z, y1, nx, nz, k, 2); b += bw; g += bg
        rf = hipped(A/s, B/s, H/s, 0, lift, pit, YEL, k=1.0, wood=None, OUT=.10, course=.36, cw=cw); up = rf["ys"](0, (Z+o)/s)*s-.11*s; rr = scaled(rf, s, (0, yt-up-.01, 0)); t = rr["tile"]+[bx("seat", -X, X, yt-.10, yt+.14, -Z, Z, OCH_D)]
        for dst, q in ((wood, w), (beam, b), (gilt, g), (tile, t)):
            if q: dst.append(grp(n, [at_("s", q, (x, 0, 0))], mirror="x") if x else grp(n, q))
    storey("centre", 0, 4.90, 6.30, 1.42, 2.12, .98, .70, .95, 7, 1, True); storey("side", 3.20, 4.14, 5.42, .92, 1.48, .90, .60, .85, 5, 1, True)
    storey("small", XI, 4.90, 4.98, .34, .74, .74, .46, .70, 2, 1, cw=0); storey("outer", XO, 4.14, 4.30, .40, .80, .76, .48, .70, 2, 1, cw=0)
    about = ("Mass: a street gate 11 m wide of four red columns in carved marble feet, three openings, the middle one wider and higher. Painted tie beams with a gilt-panelled board between them (repeats), scalloped brackets in the corners (cut), over them storeys with blank teal tablets in gilt frames, rows of bracket sets (bars right through, repeated) "
             "and little hipped roofs of ochre tiles with lifted corners, stacked ridges and dragon ends: one in the middle, one over each side opening and a small one on each column, as in the picture. One side built and mirrored in x, front and back alike.")
    return about, tags("gate", ["paifang", "pailou", "memorial gate", "chinatown gate", "chinese arch", "temple gate"], "ground", {"Stone": M("marble", finish=["carved"]), "Wood": lum(), "Wood_beam": pnt(), "Gilt": M("gold", hollow=True), "Tile": glz()}, setting=["town", "temple", "street"]), \
        [L("Stone", stone, .6), L("Wood", wood, .35), L("Wood_beam", beam, .6), L("Gilt", gilt, .3, .8), L("Tile", tile, .3)]


@design("gates/paifang_stone")
def paifang_stone():
    from he41 import cloud, MB
    XI, XO = 1.86, 4.30; a = .25; C, CL, CD, CS = MARBLE, ML, MARBLE_D, "#8b877c"; MC = dict(beam=C, blue=CL, dark=CD, core="#a9a59a", gap=CD, line=None); st = []
    def post(x, h):
        """Square post with sunk edges, its carved cap, and in front and behind the clasping stone with a drum."""
        k = [bx("shaft", -a, a, .2, h-.62, -a, a, C, .03), bx("groove", -a+.07, a-.07, 2.45, h-1.0, a-.02, a+.2, CD, mode="sub", mirror="z"), bx("ledge", -a-.05, a+.05, h-.66, h-.56, -a-.05, a+.05, CL, .2),
             lathe("cap", [0, h-.56, 0], [[.20, 0], [.20, .05], [.255, .09], [.265, .16], [.225, .21], [.225, .33], [.265, .37], [.255, .44], [.19, .50], [.10, .545], [0, .56]], C), box("cap_flutes", [0, h-.29, 0], [.035, .12, .06], CS, mode="sub", repeat=rad(12, .235))]
        cl = [bx("plinth", -.50, .50, 0, .20, 0, .98, C, .04), bx("plinth2", -.44, .44, .19, .34, 0, .90, CL, .12), bx("neck", -.36, .36, .33, .52, 0, .80, "#c2bfb5"), bx("table", -.42, .42, .50, .62, 0, .87, CL, .15),
              bx("web", -.20, .20, .60, 2.05, 0, .42, C, .04), cyl("drum", [0, 1.03, .42], .42, .46, C, axis="x", round=.10), cyl("drum_ring", [0, 1.03, .42], .32, 2, CS, axis="x", mode="seam", blend=.02), cyl("drum_eye", [0, 1.03, .42], .15, .54, CL, axis="x", round=.25),
              cyl("scroll", [0, 1.62, .40], .22, .40, C, axis="x", round=.12), cyl("scroll_ring", [0, 1.62, .40], .13, 2, CS, axis="x", mode="seam", blend=.018), cyl("scroll2", [0, 1.98, .30], .15, .36, C, axis="x", round=.12), cyl("scroll2_ring", [0, 1.98, .30], .08, 2, CS, axis="x", mode="seam", blend=.016), box("slant", [0, 2.12, .20], [.34, .42, .30], C, rotate=[-28, 0, 0], round=.1)]
        return at_(f"post{x}", k+[grp("clasp", cl, mirror="z")], (x, 0, 0))
    mx = lambda n, q: grp(n, q, mirror="x"); st.append(mx("posts", [post(XI, 8.40), post(XO, 7.45)]))
    def tie(n, x0, x1, y0, y1, d, m):      # a beam with sunk panels on both faces
        x, y = (x0+x1)/2, (y0+y1)/2; p = (x1-x0)/m; return grp(n, [bx("b", x0, x1, y0, y1, -d/2, d/2, C, .04), grp("sunk", [box("s", R([x, y, d/2]), R([p*.84, (y1-y0)*.52, .07]), CD, repeat=lin(m, 1, 1, p))], mode="sub", mirror="z"), box("lozenge", R([x, y, 0]), R([p*.46, (y1-y0)*.26, d-.012]), CL, repeat=lin(m, 1, 1, p), round=.4)])
    def board(n, x, w, y0, y1, d, relief):     # a carved board: sunk field, bead, clouds and a flower
        y = (y0+y1)/2; h = y1-y0; P = dict(MB); k = [bx("b", x-w/2, x+w/2, y0, y1, -d/2, d/2, C), grp("sunk", [bx("s", x-w/2+.10, x+w/2-.10, y0+.07, y1-.07, d/2-.05, d, CD)], mode="sub", mirror="z")]
        if relief == "blank": return grp(n, k+[bx("tablet", x-w/2+.22, x+w/2-.22, y0+.14, y1-.14, -d/2+.01, d/2-.01, CL, .06)])
        q = [grp("flower", [ball("petals", [0, 0, 0], [h*.17, h*.27, .09], CL, repeat=rad(8, h*.18, "z")), ball("heart", [0, 0, .02], [h*.20, h*.20, .10], CL)], at=R([0, 0, d/2-.045])), cloud("cloud", w*.27, -.03*h, h*1.55, P)]; q[1]["at"][2] = r4(d/2-.05)
        return grp(n, k+[at_("relief", [grp("fold", q, mirror="xz")], (x, y, 0))])
    st += [tie("lintel", -XI, XI, 4.05, 4.52, .40, 3), board("frieze", 0, 2*XI-2*a+.02, 4.50, 5.08, .28, "cloud"), tie("beam", -XI, XI, 5.06, 5.46, .40, 3), board("tablet", 0, 2*XI-2*a+.02, 5.44, 6.10, .28, "blank")]
    xm, ws = (XI+XO)/2, XO-XI-2*a+.02
    st.append(mx("sides", [tie("lintel", XI, XO, 3.42, 3.82, .38, 2), board("frieze", xm, ws, 3.80, 4.36, .26, "cloud"), tie("beam", XI, XO, 4.34, 4.72, .38, 2), bx("stub", XO, XO+.46, 4.83, 5.07, -.13, .13, C, .12), bx("stub2", XI-.42, XI, 6.0, 6.0+.01, -.02, .02, C)][:4]))
    for x, y, sg, w in ((XI-a+.01, 4.06, -1, .72), (XI+a-.01, 3.43, 1, .52), (XO-a+.01, 3.43, -1, .52)): q = wing("wing", x, y, 0, w, .42, .22, sg, C, CL); st.append(mx("wings", q[0]+q[1]))
    s = .60
    def roof(n, x, y, X, A, B, H, k, nx, cw):
        Z = .20; b, _, yt, o = brackets(X, Z, y, nx, 1, k, 2, MC); rf = hipped(A/s, B/s, H/s, 0, .10, .34, MAR, k=1.0, wood=None, OUT=.08, course=.36, cw=cw); up = rf["ys"](0, (Z+o)/s)*s-.11*s
        q = [*b, *scaled(rf, s, (0, yt-up-.01, 0))["tile"], bx("seat", -X, X, yt-.1, yt+.14, -Z, Z, CD)]; return grp(n, [at_("s", q, (x, 0, 0))], mirror="x") if x else grp(n, q)
    st += [roof("roof", 0, 6.08, 1.18, 1.57, .92, .66, .92, 6, .85), roof("roof_side", xm, 4.70, .60, .96, .68, .50, .74, 3, .62)]
    about = ("Mass: a white marble gate 10 m wide of four square posts that rise past the roofs to carved caps, the middle pair higher; three openings. Every post is clasped in front and behind by a stone with a drum and two scrolls on a plinth (one, mirrored). Between the posts tie beams with sunk panels, friezes of clouds round a flower on both faces, a blank tablet, "
             "scalloped brackets in the corners (cut), then bracket sets (bars right through, repeated) and three small hipped roofs cut in marble tiles, with ridges, horns and dragon ends. Mirrored in x, front and back alike.")
    return about, tags("gate", ["paifang", "pailou", "marble gate", "memorial arch", "stone gate", "chinese arch"], "ground", {"Marble": M("marble", finish=["carved"])}, setting=["palace", "temple", "graveyard"]), [L("Marble", st, .55)]

# ================================================================ seven-storey pagoda
T8 = math.tan(math.radians(22.5))
def octa(n, y0, y1, ap, c, **k): return S("polygon", n, R([0, (y0+y1)/2, 0]), R([2*ap/cos(22.5), y1-y0, 2*ap/cos(22.5)]), c, points=8, rotate=[0, 22.5, 0], **k)
def band8(X, Z, y, n, k=1.):
    """Painted beam and one row of two-step brackets on a face of an octagon; everything runs past the corner and is mitred by the fold. Top at y + 1.18 k, reach .52 k."""
    q = 2*X/n; W = 2*X+3; m = 3*n; h = lin(m+1, 1, 1, 2*X/m); a = min(2*X/m*.66, .6*k)
    return [box("beam", [0, y+.17*k, Z], [W, .34*k, .26*k], GRN), box("panel", [0, y+.17*k, Z], [q*.52, .20*k, .30*k], BLUE, repeat=lin(n, 1, 1, q), bevel=.1), box("core", [0, y+.76*k, Z-.23], [W, .88*k, .5], "#7a2b23"),
            box("arm", [0, y+.58*k, Z+.12*k], [.13*k, .16*k, .50*k], GRN, repeat=h), box("cross", [0, y+.76*k, Z+.24*k], [a, .13*k, .13*k], BLUE, repeat=h), box("arm2", [0, y+.90*k, Z+.24*k], [.13*k, .15*k, .80*k], GRN, repeat=h), box("purlin", [0, y+1.09*k, Z+.52*k], [W, .18*k, .16*k], GRN, bevel=.1)], \
           [box("line", [0, y+.30*k, Z], [W, .035*k, .29*k], GOLD), box("nose", [0, y+.90*k, Z+.65*k], [.14*k, .16*k, .05*k], GOLD, repeat=h)]
@design("buildings/pagoda_seven")
def pagoda_seven():
    sc = 1.5; stone, wood, beam, gilt, tile = [], [], [], [], []; F, BL, CR = [], [], []; fold_w, fold_b, fold_g, fold_t, fold_s = [], [], [], [], []
    def roof8(B, zi, H, top, z0, lift, hip=True, step=.29):
        """Roof over all eight sides; its underside meets the point (z0, top). Returns the height function."""
        b = B/sc; r = lean_slope(b*T8, b, H/sc, 0, lift/sc, step, YEL, zi/sc, GRN); YE = top+.12*sc-r["ys"](0, z0/sc)*sc+.14*sc; ys = r["ys"]
        hy = lambda d: ys(d*sin(22.5), d*cos(22.5)); d0 = max(zi/sc-.1, .10)/cos(22.5)
        hipk = [q_ for q_ in hip_ridge(hy, d0, b/cos(22.5), YEL, 1.0, 0) if q_["name"] not in ("hip_line", "hip_disc_in")]; q = b/cos(22.5)-.80; hipk.append(beast("beast", hy(q)+.33, q, .55, YEL, True))
        fold_t.append(at_("roof", r["tile"]+[turn("hip", hipk, 22.5)], (0, YE, 0), size=sc)); fold_w.append(at_("eaves", r["wood"], (0, YE, 0), size=sc))
        fold_g.append(turn("bell", [lathe("bell", R([0, YE+(hy(b/cos(22.5))-.36)*sc, (b/cos(22.5)-.10)*sc]), [[.18, -.22], [.14, -.12], [.12, .06], [.085, .12], [.08, .34]], GOLD)], 22.5))
        return lambda z: YE+ys(0, z/sc)*sc
    # terrace with a stair on every side
    HT = 1.44; AT = 8.3
    stone += [octa("foot", 0, .26, AT, MARBLE_D), octa("foot2", .25, .38, AT-.14, ML), octa("waist", .37, 1.05, AT-.32, "#c2bfb5"), octa("lip", 1.04, 1.18, AT-.14, ML), octa("top", 1.17, HT, AT, MARBLE), octa("floor", HT-.02, HT+.14, 6.75, MARBLE_D)]
    fold_s += [box("sunk", [0, .71, AT-.32], [1.35, .40, .12], ML, round=.1, repeat=lin(5, 1, 1, 1.62)), box("paving", [0, HT, 0], [.02, .06, 2*AT], MARBLE_D, mode="seam", blend=.03, repeat=lin(9, 1, 1, .9))]
    for i in range(7): fold_s.append(bx(f"step{i}", -1.25, 1.25, 0, HT*(7-i)/8, AT-.1, AT+.34*(i+1), MARBLE if i % 2 else "#c4c1b7"))
    a = math.degrees(math.atan2(HT, 2.72)); fold_s.append(grp("cheek", [bx("c", 1.22, 1.58, 0, HT+.16, AT-.1, AT+2.75, ML), box("cut", R([1.4, HT+.16+1.5*cos(a)-.02, AT+1.5*sin(a)]), [2, 3, 12], ML, rotate=[r4(a), 0, 0], mode="sub"), bx("end", 1.2, 1.6, -.1, .34, AT+2.30, AT+2.75, ML)][:2]+[bx("newel", 1.18, 1.62, 0, .44, AT+2.42, AT+2.86, MARBLE, .1)]))
    # ground storey: an open gallery round the wall
    y0 = HT+.12; ZC, ZW = 6.1, 4.55; yb = y0+3.55; X, XW = ZC*T8, ZW*T8
    fold_w += columns(X, ZC, y0, yb+.1, 3, .21)+screen(XW, ZW, y0, yb+.55, 3, None, 2)+columns(XW, ZW, y0, yb+.5, 3, .17); fold_s += [cyl("drums", [0, y0+.07, ZC], .33, .20, MARBLE, round=.35, repeat=lin(4, 1, 1, 2*X/3))]
    b_, g_ = band8(X, ZC, yb, 3, 1.0); fold_b += b_; fold_g += g_; w_ = wing("wing", X/3-.16, yb+.01, ZC, .50, .42, .12, -1); fold_b += w_[0]
    walls = [4.35, 4.05, 3.75, 3.45, 3.15, 2.85]; top = yb+1.18; Z = ZC; B = 8.1; decks = []
    for i, zw in enumerate(walls):
        zd = zw+.85; ys = roof8(B, zd-.45, B*.52, top, Z+.52, .62); y = ys(zd-.30)+.10; k = .84
        decks += [octa(f"deck{i}", y-.25, y+.16, zd, LAC_D)]; fold_b.append(box(f"edge{i}", [0, y+.02, zd-.06], [9, .20, .24], GRN)); y += .16
        Xr = (zd-.12)*T8; Xw = zw*T8; h = 1.72; p = 2*Xr/3
        fold_w += [box(f"r_post{i}", R([0, y+.44, zd-.12]), [.14, .92, .14], LAC, repeat=lin(4, 1, 1, r4(p))), box(f"r_hand{i}", R([0, y+.82, zd-.12]), [9, .10, .13], LAC), box(f"r_mid{i}", R([0, y+.335, zd-.12]), [9, .075, .08], LAC, repeat=lin(1, 2, 1, 0, .43)), box(f"r_bars{i}", R([0, y+.34, zd-.12]), [.06, .44, .06], LAC, repeat=lin(15, 1, 1, r4(p/5)))]
        s_ = screen(Xw, zw, y, y+h+.35, 3, None, 2); fold_w += [grp(f"wall{i}", [s_[0], s_[1], s_[3], s_[4]])]+columns(Xw, zw, y, y+h+.3, 3, .15)
        b_, g_ = band8(Xw, zw, y+h, 3, k); fold_b += b_; fold_g += g_[:1] if i % 2 == 9 else g_; top = y+h+1.18*k; Z = zw; B = zw+2.45
    ys = roof8(B, .0, 3.9, top, Z+.52*k, .60); yt = ys(.0)
    prof = lambda q: [[max(0, r_), h_] for r_, h_ in q]
    gilt += [octa("seat", yt-.45, yt+.20, .62, OCH), lathe("lotus", [0, yt+.18, 0], [[.66, 0], [.72, .10], [.50, .24], [.36, .36], [.58, .52], [.66, .72], [.52, .94], [.26, 1.06], [.20, 1.20]], GOLD), lathe("pearl", [0, yt+4.0, 0], [[.42, 0], [.40, .10], [.10, .16], [.24, .32], [.30, .52], [.20, .76], [.07, .95], [.05, 1.5], [0, 1.8]], GOLD),
             lathe("rings", [0, yt+1.3, 0], [q for i in range(8) for q in ([.13, .33*i], [.50-.035*i, .33*i+.13], [.48-.035*i, .33*i+.21])][:22], GOLD), cyl("mast", [0, yt+2.7, 0], .12, 3.2, GOLD)]
    # front door: the lattice of the front face is opened, two leaves on hinges
    dw, dh = .80, 2.35; cut = lambda n: bx(n, -dw, dw, y0+.10, y0+dh, ZW-.5, ZW+.5, DARK, mode="sub"); jamb = [bx("jamb", dw-.02, dw+.13, y0, y0+dh+.1, ZW-.12, ZW+.16, LAC_D, mirror="x"), bx("head", -dw-.13, dw+.13, y0+dh-.02, y0+dh+.13, ZW-.12, ZW+.16, LAC_D), bx("sill", -dw-.05, dw+.05, y0, y0+.11, ZW-.12, ZW+.2, LAC_D)]
    layers, mats, parts = leaves(dw, y0+.12, y0+dh-.03, ZW+.02)
    about = ("Mass: an eight-sided tower of seven storeys, 34 m to the tip, on a moulded marble terrace with a stair on every side. One half face is built and folded by three mirrors, so that beams, rails, eaves and roofs are mitred at the corners. Every storey: a ring of red columns, lattice walls (sunk lights with bars), painted beam, rows of bracket sets, rafters, a curved roof of ochre tile rows (repeat) "
             "with lifted corners, horned hip ridges, two little beasts and a wind bell; above it a balcony with a rail; each storey a little narrower. Gilt mast with a lotus, eight rings and a pearl. The ground floor has an open gallery and a front door with two leaves that turn.")
    return about, tags("pagoda", ["seven storey pagoda", "chinese pagoda", "temple tower", "buddhist tower", "octagonal tower", "stupa tower"], "ground", {"Stone": M("marble", hollow=True), "Wood": lum(hollow=True), "Wood_beam": pnt(hollow=True), "Gilt": M("gold", hollow=True), "Tile": glz(), **mats}, setting=["temple", "town", "mountain"], parts=parts), \
        [L("Stone", [*stone, octo("sides", fold_s)], .7), L("Wood", [octo("sides", fold_w), cut("door_cut"), *jamb, *decks], .4), L("Wood_beam", [octo("sides", fold_b)], .6), L("Gilt", [octo("sides", fold_g), *gilt], .3, .8), L("Tile", [octo("sides", fold_t)], .3), *layers]
def fringe(X, Z, y, n, k=1.):
    """Scalloped green valance under a beam: one board, one repeated cut per bay."""
    p = 2*X/n; return [grp("fringe", [box("board", [0, y-.27*k, Z], [2*X, .56*k, .09*k], GRN), ball("bow", [0, y-.62*k, Z], [p*.84, .86*k, 1], GRN, mode="sub", repeat=lin(n, 1, 1, p)), ball("bow2", [0, y-.40*k, Z], [p*.60, .72*k, 1], GRN, mode="sub", repeat=lin(n, 1, 1, p))])]
def under(rf, s, z, top):
    """The roof rf, s times as large, set so that its rafters rest on a purlin whose top is `top` at depth z."""
    return scaled(rf, s, (0, top+.21*s-rf["ys"](0, z/s)*s, 0))
def leaves(dw, y0, y1, z, ang=0):
    """Two studded red door leaves hinged at x +-dw, closed. Gives layers, materials, parts."""
    ls, ms, ps = [], {}, {}
    for sd, sg in (("left", -1), ("right", 1)):
        x = sg*dw/2; h = y1-y0; ls.append(L(f"Wood_{sd}", [box("leaf", R([x, (y0+y1)/2, z]), R([dw-.02, h, .09]), LAC), box("fields", R([x, y0+h*.5, z]), R([dw*.74, h*.40, .13]), "#a23a2c", bevel=.1, repeat=lin(1, 2, 1, 0, h*.47))], .4))
        ls.append(L(f"Metal_{sd}", [ball("studs", R([x, y0+h*.5, z+.065]), R([.05+.045*dw, .05+.045*dw, .06]), GOLD, repeat=lin(4, 7, 1, dw*.20, h*.12)), cyl("ring", R([sg*.11, y0+h*.47, z+.08]), .075, .05, GOLD, axis="z", round=.3)], .3, .9))
        if ang:
            for q in ls[-2:]: q["shapes"] = [grp("open", [at_("leaf", q["shapes"], (-sg*dw, 0, -z))], at=R([sg*dw, 0, z]), rotate=[0, -sg*ang, 0])]
        ms.update({f"Wood_{sd}": lum(), f"Metal_{sd}": M("brass")}); ps[f"{sd}_leaf"] = {"layers": [f"Wood_{sd}", f"Metal_{sd}"], "joint": "hinge", "pivot": R([sg*dw, y0, z]), "axis": [0, 1, 0]}
    return ls, ms, ps

# ================================================================ bell tower
def cross_roof(B, H, YE, LIFT, Xg, gl, rg, k=1., step=.27):
    """Square roof with crossing ridges and a gable on all four sides, as kids for quad(). gl: tiles, rg: ridges."""
    lo = lean_slope(B, B, H, YE, LIFT, step, gl, Xg-.30, GRN); up = lean_slope(B, B, H, YE, LIFT, step, gl, 0, None); ys = lo["ys"]; c, cl, cd = rg
    tile = [*lo["tile"], grp("cross", [turn("turned", up["tile"][:2], 90), bx("front", -B, B, YE-3, YE+H+3, 0, Xg, gl[0], mode="intersect")])]
    d0 = (Xg-.1)*R2; hy = lambda d: ys(d/R2, d/R2); hip = hip_ridge(hy, d0, B*R2, rg, k, 2); yr = ys(0, 0)
    tile += [turn("hip", hip, 45), grp("ridge", [bx("wall", -.13*k, .13*k, yr-.1, yr+.27*k, 0, Xg+.03, c), bx("line", -.165*k, .165*k, yr+.10*k, yr+.15*k, 0, Xg+.04, cl), bx("line2", -.165*k, .165*k, yr+.25*k, yr+.30*k, 0, Xg+.04, cl), cyl("roll", [0, yr+.36*k, Xg/2], .10*k, Xg+.06, c, axis="z")]),
             grp("chi", [chiwen("chiwen", rg, 1.0*k)], at=R([0, yr+.02*k, Xg-.10*k]), rotate=[0, -90, 0])]
    zz = np.linspace(.06, Xg+.10, 5); p = [(z, ys(0, z)+.03, Xg-.08) for z in zz]; q = p[-1]
    desc = [spl("desc_wall", up_and(p, .08*k, .115*k), c), spl("desc_roll", up_and(p, .23*k, .08*k), cl)]; tile += desc
    yb = ys(0, Xg-.3)-.15; el = lean_ell(ys, B, H, YE, LIFT); zg = Xg-.30
    board = grp("gable", [bx("board", -B, B, yb, yr+.3, zg-.05, zg+.05, LAC), box("boards", [0, yr-.8, Xg], [.010, 6, 2], LAC_D, mode="seam", blend=.02, repeat=lin(15, 1, 1, .28)), turn("under", [el("e", .06, LAC)], 90, mode="sub")])
    barge = grp("barge", [turn("low", [el("e", .34, LAC)], 90), turn("up", [el("e", .06, LAC)], 90, mode="sub"), bx("strip", 0, Xg+.05, yb-.3, yr+.3, Xg-.14, Xg-.04, LAC, mode="intersect")])
    gilt = [ball("knob", [0, yr-.60*k, zg+.05], [.36*k, .36*k, .10], GOLD), ball("ribbon", [.24*k, yr-.88*k, zg+.05], [.46*k, .17*k, .08], GOLD, rotate=[0, 0, -28]), ball("drop", [0, yr-1.02*k, zg+.05], [.17*k, .44*k, .08], GOLD)]
    return dict(tile=tile, wood=[*lo["wood"], board, barge], gilt=gilt, ys=ys)
def lean_ell(ys, B, H, YE, LIFT):
    """The ellipsoid of lean_slope(B, B, ...), grown by g."""
    sag = .066*math.hypot(B, H); zc, yc, RS = _arc(B, H, sag); k0 = RS*RS-(B-zc)**2; ax = RS*B/math.sqrt(k0-(math.sqrt(k0)-LIFT)**2)
    return lambda n, g, col, **k: ball(n, [0, YE+yc, zc], [2*(ax+g), 2*(RS+g), 2*(RS+g)], col, **k)
@design("buildings/bell_tower")
def bell_tower():
    GY = (OCH, GRN_L, OCH_D); GG = (GRN, GRN_L, GRN_D); F = .85; XC, XM = 3.35, 1.30; P = 4.25
    stone = [bx("foot", -P, P, 0, .16, -P, P, MARBLE_D, .02), bx("die", -P+.10, P-.10, .15, F-.17, -P+.10, P-.10, "#c2bfb5"), bx("top", -P, P, F-.18, F, -P, P, MARBLE, .03), box("die_x", [0, .42, 0], [1.15, .34, 2*P-.14], ML, round=.1, repeat=lin(6, 1, 1, 1.38)), box("die_z", [0, .42, 0], [2*P-.14, .34, 1.15], ML, round=.1, repeat=lin(1, 1, 6, 0, 0, 1.38)),
             box("pave_x", [0, F, 0], [.02, .06, 2*P-.5], MARBLE_D, mode="seam", blend=.022, repeat=lin(9, 1, 1, .92)), box("pave_z", [0, F, 0], [2*P-.5, .06, .02], MARBLE_D, mode="seam", blend=.022, repeat=lin(1, 1, 9, 0, 0, .92))]
    for i in range(5): stone.append(bx(f"step{i}", -1.35, 1.35, 0, F*(5-i)/6, P-.05, P+.32*(i+1), MARBLE if i % 2 else "#c4c1b7"))
    a = math.degrees(math.atan2(F, 1.92)); stone.append(grp("cheeks", [bx("c", 1.33, 1.65, 0, F+.12, P-.05, P+1.72, ML), box("cut", R([1.5, F+.10+1.5*cos(a), P+1.5*sin(a)]), [2, 3, 12], ML, rotate=[r4(a), 0, 0], mode="sub"), bx("newel", 1.29, 1.69, 0, .34, P+1.50, P+1.86, MARBLE, .1)], mirror="x"))
    stone.append(quad("drums", [cyl("d", [XM, F+.06, XC], .31, .18, MARBLE, round=.35), cyl("d2", [XC, F+.06, XC], .31, .18, MARBLE, round=.35)]))
    # ground storey: brick dado, lattice windows in the side bays, a lattice wall with a door in the middle one
    y0, y1, ZW = F, 3.62, 3.20; w4, b4, g4, br4, t4 = [], [], [], [], []
    w4 += [cyl("c", [XM, (y0+y1)/2, XC], .20, y1-y0, LAC), cyl("c2", [XC, (y0+y1)/2, XC], .20, y1-y0, LAC)]
    br4 += [bx("dado", XM, XC+.1, y0, 1.72, ZW-.12, ZW+.10, "#8b8d8a"), box("bed", [2.3, 1.28, ZW], [3, .012, .4], MORTAR, mode="seam", blend=.014, repeat=lin(1, 6, 1, 0, .145)), box("head", [2.3, 1.285, ZW], [.012, .145, .4], MORTAR, mode="seam", blend=.014, repeat=lin(8, 3, 1, .36, .29)), box("head2", [2.48, 1.14, ZW], [.012, .145, .4], MORTAR, mode="seam", blend=.014, repeat=lin(8, 3, 1, .36, .29))]
    s_ = screen((XC-XM)/2+.05, ZW, 1.70, y1+.1, 1, None, 3); xm = (XC+XM)/2
    w4 += [at_("window", [s_[0], bx("hole", -.86, .86, 1.92, 3.40, ZW-.02, ZW+.3, DARK, mode="sub"), *[{**q, "at": [0, 2.66, ZW+.02], "size": [.045, 1.5, .055], "repeat": lin(11, 1, 1, .158)} if q["name"] == "bars" else {**q, "at": [0, 2.66, ZW+.02], "size": [1.74, .045, .05], "repeat": lin(1, 8, 1, 0, .18)} for q in s_[3:5]], box("mull", [0, 2.66, ZW+.02], [.10, 1.5, .10], LAC, repeat=lin(2, 1, 1, .58)), bx("sill", -.95, .95, 1.70, 1.80, ZW-.1, ZW+.16, LAC_D)], (xm, 0, 0))]
    w4 += [grp("middle", screen(XM, ZW, y0, y1+.1, 1, None, 4))]; b4 += [at_("f1", fringe(XM-.1, XC, y1-.02, 1, .62), (0, 0, 0)), at_("f2", fringe((XC-XM)/2-.1, XC, y1-.02, 1, .50), (xm, 0, 0))]
    dw, dh = .84, 2.35; wood = [bx("door_cut", -dw, dw, y0+.08, y0+dh, ZW-.5, ZW+.5, DARK, mode="sub"), bx("jamb", dw-.02, dw+.12, y0, y0+dh+.1, ZW-.12, ZW+.16, LAC_D, mirror="x"), bx("door_head", -dw-.12, dw+.12, y0+dh-.02, y0+dh+.12, ZW-.12, ZW+.16, LAC_D)]
    b, g, yt, o = eaves(XC, XC, y1, 3, 3, .72, 3); beam, gilt = [*b], [*g]
    sc = 1.15; Zu = 2.55; B1 = 4.85; f1 = lean_slope(B1/sc, B1/sc, 2.55/sc, 0, .42/sc, .27, GY, (Zu+.12)/sc, GRN); YE = yt+.21*sc-f1["ys"](0, (XC+o)/sc)*sc; ysl = lambda z: YE+f1["ys"](0, z/sc)*sc
    hip = hip_ridge(lambda d: f1["ys"](d/R2, d/R2), (Zu+.15)/sc*R2, B1/sc*R2, GG, .95, 2); t4.append(at_("skirt", f1["tile"]+[turn("hip", hip, 45), bx("top_ridge", -4, 4, ysl(Zu+.2)/sc-YE/sc-.1, ysl(Zu+.2)/sc-YE/sc+.22, (Zu)/sc, (Zu+.26)/sc, GRN)], (0, YE, 0), size=sc)); w4.append(at_("skirt_eaves", f1["wood"], (0, YE, 0), size=sc))
    # gallery on its own brackets, open bell storey
    yb = ysl(Zu+.2)+.12; b, g, yd, o = brackets(Zu, Zu, yb, 8, 8, .66, 2); beam += b; gilt += g; D = 3.30
    wood += [bx("deck", -D, D, yd-.02, yd+.16, -D, D, LAC_D), box("planks", [0, yd+.16, 0], [.015, .05, 2*D+.1], "#4a1712", mode="seam", blend=.018, repeat=lin(17, 1, 1, .38))]; beam.append(bx("deck_edge", -D-.05, D+.05, yd+.01, yd+.11, -D-.05, D+.05, GRN)); yd += .16
    r, caps = railing(D-.12, D-.12, yd, 6, .92); w4 += r; g4 += caps; y2 = yd+2.55; U, UM = 2.55, 1.20
    w4 += [cyl("u", [UM, (yd+y2)/2, U], .17, y2-yd+.1, LAC), cyl("u2", [U, (yd+y2)/2, U], .17, y2-yd+.1, LAC)]; b4 += [at_("f3", fringe(UM-.1, U, y2+.02, 1, .60), (0, 0, 0)), at_("f4", fringe((U-UM)/2-.1, U, y2+.02, 1, .45), ((U+UM)/2, 0, 0))]
    b, g, yt, o = eaves(U, U, y2, 3, 3, .70, 3); beam += b; gilt += g
    B2 = 4.05; cr = cross_roof(B2/sc, 3.0/sc, 0, .42/sc, 2.05/sc, GY, GG, .92); YE = yt+.21*sc-cr["ys"](0, (U+o)/sc)*sc
    t4.append(at_("roof", cr["tile"], (0, YE, 0), size=sc)); w4.append(at_("roof_wood", cr["wood"], (0, YE, 0), size=sc)); g4.append(at_("gable_gilt", cr["gilt"], (0, YE, 0), size=sc)); yr = YE+cr["ys"](0, 0)*sc
    gilt.append(lathe("finial", [0, yr+.20, 0], [[.36, 0], [.38, .20], [.22, .30], [.17, .42], [.30, .54], [.32, .66], [.16, .80], [.13, .90], [.24, 1.04], [.27, 1.20], [.18, 1.38], [.06, 1.50], [0, 1.56]], GOLD))
    # the bell: a hollow bronze casting with bosses, on an iron hook under the beams
    yc = y2-.12; hb = 1.45; yb = yc-.42-hb; BR = "#8a6d3a"; BD = "#6b532b"
    bell = [lathe("bell", [0, yb, 0], [[.70, 0], [.69, .06], [.635, .20], [.60, .45], [.575, .75], [.54, 1.0], [.46, 1.22], [.32, 1.38], [.12, 1.445], [0, 1.45]], BR), lathe("inside", [0, yb-.05, 0], [[.64, 0], [.60, .12], [.53, .5], [.49, .9], [.38, 1.2], [.18, 1.36], [0, 1.37]], BD, mode="sub"),
            *[cyl(f"band{i}", [0, yb+y, 0], q, .05, BR, round=.4) for i, (y, q) in enumerate(((.10, .695), (.62, .615), (.99, .572)))], box("ribs", [0, yb+.36, 0], [.045, .46, .05], BR, repeat=rad(8, .612)), box("ribs2", [0, yb+.80, 0], [.04, .34, .05], BR, repeat=rad(8, .572)), ball("bosses", [0, yb+.75, 0], [.075, .075, .10], BR, repeat=rad(24, .592)), ball("bosses2", [0, yb+.86, 0], [.075, .075, .10], BR, repeat=rad(24, .575)), cyl("strike", [0, yb+.30, .60], .11, .09, BR, axis="z", round=.3),
            grp("loop", [cyl("o", [0, yb+hb+.10, 0], .19, .11, BR, axis="z", round=.3), cyl("i", [0, yb+hb+.10, 0], .10, 1, BR, axis="z", mode="sub")])]
    iron = [cyl("rod", [0, yb+hb+.34, 0], .05, .50, "#4a4d50"), cyl("hook", [0, yb+hb+.17, 0], .06, .24, "#4a4d50", axis="z", round=.3), box("plate", [0, y2-.04, 0], [.40, .10, .40], "#4a4d50")]
    layers, mats, parts = leaves(dw, y0+.10, y0+dh-.03, ZW-.02, 78); parts["bell"] = {"layers": ["Bronze_bell"], "joint": "hinge", "pivot": R([0, yb+hb+.17, 0]), "axis": [1, 0, 0]}
    about = ("Mass: a square tower of two storeys on a marble platform with a stair; one half side is built and folded by mirrors, so beams, rails and roofs meet cleanly at the corners. Below: red columns, brick dado (seams), lattice windows (cut, bars repeated), a door with two leaves that stand open; painted beams, bracket sets, a skirt roof of ochre tiles with green ridges and edges. "
             "Above: a railed gallery on brackets, an open storey with twelve columns and scalloped valances, and a roof with crossing ridges and a gable on every side, dragon ends, gilt finial. A hollow bronze bell with ribs and bosses hangs from an iron hook and can swing.")
    return about, tags("bell_tower", ["chinese bell tower", "temple tower", "belfry", "bell pavilion", "watch tower"], "ground", {"Stone": M("marble", hollow=True), "Brick": M("brick"), "Wood": lum(hollow=True), "Wood_beam": pnt(hollow=True), "Gilt": M("gold", hollow=True), "Tile": glz(), "Iron": M("iron"), "Bronze_bell": M("bronze"), **mats}, setting=["temple", "town"], parts=parts), \
        [L("Stone", stone, .7), L("Brick", [quad("sides", br4), bx("door_cut", -dw, dw, y0+.08, y0+dh, ZW-.5, ZW+.5, BRICK, mode="sub")], .9), L("Wood", [quad("sides", w4), *wood], .4), L("Wood_beam", [quad("sides", b4), *beam], .6), L("Gilt", [quad("sides", g4), *gilt], .3, .8), L("Tile", [quad("sides", t4)], .3), L("Iron", iron, .6, .8), L("Bronze_bell", bell, .4, .8), *layers]

# ================================================================ city gate
@design("gates/gate_tower_city")
def gate_tower_city():
    G1, G2, GD, SL = "#7d7e7a", "#8a8b86", "#5b5c57", "#a5a29a"; X0, Z0, H, k0 = 8.9, 5.0, 7.7, .078; sx = lambda y: 1-k0*y/H; J_ = lambda n, p, q, r_, b=.034, c="#4c4d49": box(n, p, q, c, mode="seam", blend=b, repeat=r_)
    ch, bl = .42, 1.15; nc = 15; yb = 1.40; yc = yb+ch*nc/2
    # battered block, brick courses as seams, stone foot
    brick = [box("block", [0, H/2, 0], [2*X0, H, 2*Z0], G1, cone=k0), J_("beds", [0, yb+ch*(nc-1)/2, 0], [2*X0+.2, .014, 2*Z0+.2], lin(1, nc, 1, 0, ch, 0)),
             J_("heads_a", [0, yb+ch*(nc-2)/2, 0], [.014, ch, 2*Z0+.2], lin(16, nc//2, 1, bl, 2*ch, 0)), J_("heads_b", [0, yb+ch*nc/2, 0], [.014, ch, 2*Z0+.2], lin(15, nc//2, 1, bl, 2*ch, 0)),
             J_("heads_c", [0, yb+ch*(nc-2)/2, 0], [2*X0+.2, ch, .014], lin(1, nc//2, 9, 0, 2*ch, bl)), J_("heads_d", [0, yb+ch*nc/2, 0], [2*X0+.2, ch, .014], lin(1, nc//2, 8, 0, 2*ch, bl))]
    r, ys_ = 2.0, 2.95                               # arch: half width and springing
    hole = lambda n, g, c, d=2*Z0+.6: grp(n, [box("way", [0, (ys_)/2-.5, 0], [2*(r+g), ys_+1.02, d], c), cyl("vault", [0, ys_, 0], r+g, d, c, axis="z")], mode="sub")
    brick.append(hole("arch_cut", .30, G1))
    stone = [grp("foot", [box("foot", [0, .70, 0], [2*X0+.24, 1.40, 2*Z0+.24], SL, cone=k0*1.4/H), J_("fbed", [0, .72, 0], [2*X0+.4, .016, 2*Z0+.4], None, .03, "#77756d"), J_("fh", [0, .36, 0], [.016, .72, 2*Z0+.4], lin(15, 1, 1, 1.24), .03, "#77756d"), J_("fh2", [0, 1.08, 0], [.016, .72, 2*Z0+.4], lin(14, 1, 1, 1.24), .03, "#77756d"), J_("fz", [0, .36, 0], [2*X0+.4, .72, .016], lin(1, 1, 9, 0, 0, 1.24), .03, "#77756d"), J_("fz2", [0, 1.08, 0], [2*X0+.4, .72, .016], lin(1, 1, 8, 0, 0, 1.24), .03, "#77756d"), hole("arch_cut", .30, SL)]),
             grp("arch", [box("jambs", [0, ys_/2, 0], [2*r+1.0, ys_, 2*Z0+2], SL), cyl("ring", [0, ys_, 0], r+.50, 2*Z0+2, SL, axis="z"), hole("open", 0, "#8f8c84"), grp("rays", [box("ray", [0, 0, 0], [.018, 1.2, 2*Z0+.5], "#77756d", repeat=rad(26, r+.25, "z"))], at=[0, ys_, 0], mode="seam", blend=.03), J_("jj", [0, ys_/2, 0], [2*r+1.2, .018, 2*Z0+.5], lin(1, 5, 1, 0, .56, 0), .03, "#77756d"),
                          box("batter", [0, H/2, 0], [2*X0+.40, H, 2*Z0+.40], SL, cone=k0, mode="intersect")]), bx("road", -r-.2, r+.2, 0, .14, -Z0-.05, Z0+.05, "#8f8c84"), box("road_j", [0, .14, 0], [2*r+.3, .06, .018], "#6f6d65", mode="seam", blend=.022, repeat=lin(1, 1, 12, 0, 0, .8)),
             bx("tablet", -1.55, 1.55, 5.85, 6.65, 3.5, Z0*sx(6.3)+.10, SL, .03, mirror="z"), bx("tablet_in", -1.40, 1.40, 5.98, 6.52, Z0*sx(6.3)+.03, Z0+1, "#77756d", mode="sub", mirror="z")]
    # parapet with merlons all round, on a string course
    XT, ZT = X0*sx(H), Z0*sx(H); t = .50
    brick += [bx("string", -XT-.14, XT+.14, H-.05, H+.17, -ZT-.14, ZT+.14, G2, .02), bx("string2", -XT-.06, XT+.06, H-.22, H-.03, -ZT-.06, ZT+.06, GD), grp("parapet", [bx("p", -XT, XT, H+.15, H+.92, -ZT, ZT, G1), bx("in", -XT+t, XT-t, H+.16, H+3, -ZT+t, ZT-t, G1, mode="sub"), J_("pj", [0, H+.52, 0], [2*XT+.1, .014, 2*ZT+.1], lin(1, 2, 1, 0, .33, 0)), box("loops", [0, H+.50, 0], [.16, .26, 2*ZT+.2], GD, mode="sub", repeat=lin(8, 1, 1, 2.05)), box("loops_z", [0, H+.50, 0], [2*XT+.2, .26, .16], GD, mode="sub", repeat=lin(1, 1, 4, 0, 0, 2.05))])]
    m, pm = 8, 2*(XT-.52)/8; mz, pz = 4, 2*(ZT-.52)/4; Xm, Zm = XT-t/2, ZT-t/2
    brick += [box("merlons", [0, H+1.20, 0], [1.05, .62, t], G1, repeat=lin(m+1, 1, 2, pm, 0, 2*Zm)), box("merlons_z", [0, H+1.20, 0], [t, .62, 1.05], G1, repeat=lin(2, 1, mz+1, 2*Xm, 0, pz)), box("caps", [0, H+1.54, 0], [1.17, .13, t+.12], G2, round=.2, repeat=lin(m+1, 1, 2, pm, 0, 2*Zm)), box("caps_z", [0, H+1.54, 0], [t+.12, .13, 1.17], G2, round=.2, repeat=lin(2, 1, mz+1, 2*Xm, 0, pz)),
              box("spouts", [0, H-.42, 0], [.24, .20, 2*ZT+.75], G2, repeat=lin(4, 1, 1, 4.4))]
    F = H+.34; stone += [bx("terrace", -6.9, 6.9, H+.1, F, -3.6, 3.6, SL, .02), bx("walk", -XT+.2, XT-.2, H+.1, H+.19, -ZT+.2, ZT-.2, "#8f8c84")]
    # tower: gallery of red columns round a lattice hall, skirt roof, upper hall, hip-and-gable roof
    X1, Z1, XW, ZW = 6.25, 2.95, 5.0, 1.85; n1, n2 = 5, 3; y1 = F+2.95; wood, beam, gilt, tile = [], [], [], []
    ring = lambda nm, f, X, Z, nx, nz: both(nm, f, (X, Z, nx), (Z, X, nz))
    wood += [cyl("columns", [0, (F+y1)/2, 0], .21, y1-F+.1, LAC, repeat=lin(n1+1, 1, 2, 2*X1/n1, 0, 2*Z1)), cyl("columns_z", [0, (F+y1)/2, 0], .21, y1-F+.1, LAC, repeat=lin(2, 1, n2-1, 2*X1, 0, 2*Z1/n2))]
    stone += [cyl("drums", [0, F+.07, 0], .33, .22, MARBLE_D, round=.35, repeat=lin(n1+1, 1, 2, 2*X1/n1, 0, 2*Z1)), cyl("drums_z", [0, F+.07, 0], .33, .22, MARBLE_D, round=.35, repeat=lin(2, 1, n2-1, 2*X1, 0, 2*Z1/n2))]
    dw, dh = .85, 2.35; wood += [*ring("hall", lambda X, Z, n: screen(X, Z, F, y1+.3, n, None, 4), XW, ZW, 5, 2), bx("door_cut", -dw, dw, F+.08, F+dh, ZW-.5, ZW+.5, DARK, mode="sub"), bx("jamb", dw-.02, dw+.13, F, F+dh+.1, ZW-.12, ZW+.16, LAC_D, mirror="x"), bx("door_head", -dw-.13, dw+.13, F+dh-.02, F+dh+.13, ZW-.12, ZW+.16, LAC_D),
             cyl("hall_posts", [0, (F+y1)/2, 0], .17, y1-F+.1, LAC, repeat=lin(6, 1, 2, 2*XW/5, 0, 2*ZW+.06))]
    beam += ring("fringe", lambda X, Z, n: fringe(X, Z, y1+.02, n, .75), X1, Z1, n1, n2)
    b, g, yt, o = eaves(X1, Z1, y1, n1, n2, .82, 3); beam += b; gilt += g; sc = 1.32; X2, Z2 = 4.95, 1.75
    rl = hipped(7.75/sc, 4.45/sc, 2.75/sc, 0, .42/sc, .29, YEL, zi=(Z2-.02)/sc, k=.95, beasts=4, cw=1); r1 = under(rl, sc, Z1+o, yt); tile += r1["tile"]; wood += r1["wood"]; ya = r1["ys"](0, Z2)
    tile.append(bx("skirt_ridge", -X2-.27, X2+.27, ya-.30, ya+.26, -Z2-.27, Z2+.27, OCH)); tile.append(bx("skirt_line", -X2-.33, X2+.33, ya+.20, ya+.27, -Z2-.33, Z2+.33, OCH_L, .1))
    y2a = ya+.20; y2 = y2a+1.62; wood += [*ring("upper", lambda X, Z, n: screen(X, Z, y2a-.2, y2+.2, n, None, 4), X2, Z2, 5, 2), cyl("upper_posts", [0, (y2a+y2)/2, 0], .17, y2-y2a+.3, LAC, repeat=lin(6, 1, 2, 2*X2/5, 0, 2*Z2+.12)), cyl("upper_posts_z", [0, (y2a+y2)/2, 0], .17, y2-y2a+.3, LAC, repeat=lin(2, 1, 3, 2*X2+.12, 0, Z2+.06))]
    b, g, yt, o = eaves(X2+.05, Z2+.05, y2, 5, 2, .76, 3); beam += b; gilt += g
    ru = hipped(6.40/sc, 3.20/sc, 2.55/sc, 0, .42/sc, .29, YEL, Xg=4.55/sc, k=.95, beasts=3); r2 = under(ru, sc, Z2+o, yt); tile += r2["tile"]; wood += r2["wood"]; gilt += r2["gilt"]
    zb = Z2+o+.12; nb = lambda q: [grp("name_board", q, at=R([0, y2+.34, Z2+.56]), rotate=[12, 0, 0])]
    gilt += nb([box("frame", [0, 0, 0], [2.0, .92, .14], GOLD, bevel=.1), box("frame_cut", [0, 0, .1], [1.70, .62, .16], GOLD, mode="sub")]); beam += nb([box("board", [0, 0, .03], [1.72, .64, .10], "#2a4f9a"), box("arm", [0, .1, -.25], [1.2, .14, .5], GRN)])
    # two great leaves that stand open against the sides of the passage
    layers, mats, parts = leaves(dw, F+.10, F+dh-.03, ZW-.02, 0); lg, mg, pg = leaves(r-.02, .18, ys_+.02, -1.2, 86)
    for l in lg: l["name"] = l["name"].replace("_left", "_gate_left").replace("_right", "_gate_right")
    layers += lg; mats.update({k_.replace("_left", "_gate_left").replace("_right", "_gate_right"): v for k_, v in mg.items()}); parts.update({"gate_"+k_: {**v, "layers": [q.replace("_left", "_gate_left").replace("_right", "_gate_right") for q in v["layers"]]} for k_, v in pg.items()})
    about = ("Mass: a battered block of grey brick 17.8 m wide on a stone foot, pierced by a vaulted passage 4 m wide with a ring of arch stones (one long cut; joints, courses and voussoirs are seams that follow the slope); two studded leaves stand open against its sides. A string course, spouts and a parapet with loopholes and capped merlons (repeats) round the top. "
             "On it a tower: a gallery of red columns round a lattice hall with a door, painted beams with bracket sets, a skirt roof, an upper hall and a hip-and-gable roof of ochre tiles with dragon ends and little beasts, blank name board. City walls run in on both sides: sockets at x +-8.2, inside the block, so that a wall 6 m high meets its sloping sides.")
    return about, tags("gate", ["city gate", "gatehouse", "chinese gate", "gate tower", "fortress gate", "town gate"], "ground", {"Brick": M("brick", hollow=True), "Stone": M("granite", hollow=True), "Wood": lum(hollow=True), "Wood_beam": pnt(hollow=True), "Gilt": M("gold", hollow=True), "Tile": glz(), **mats}, setting=["town", "fortress"], parts=parts,
                       sockets={"left": {"joins": "wall", "at": [-8.2, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [8.2, 0, 0], "dir": [1, 0, 0]}}), \
        [L("Brick", brick, .9), L("Stone", stone, .85), L("Wood", wood, .4), L("Wood_beam", beam, .6), L("Gilt", gilt, .3, .8), L("Tile", tile, .3), *layers]

# ================================================================ palace hall
@design("buildings/hall_palace")
def hall_palace():
    from he41 import cloud, MB
    HT, XT, ZT = 4.20, 16.8, 10.8; DZ = -3.0; ring = lambda nm, f, X, Z, nx, nz: both(nm, f, (X, Z, nx), (Z, X, nz)); CW = "#bfbcb2"
    # terrace: moulded marble base, paving, balustrade, spouts under the posts
    sl = lambda n, y0, y1, g, c, **k: bx(n, -XT-g, XT+g, y0, y1, -ZT-g, ZT+g, c, **k)
    stone = [sl("foot", 0, .42, .30, MARBLE_D), sl("foot2", .41, .80, .18, MARBLE), sl("bevel", .79, 1.02, .04, ML), sl("waist", 1.0, 2.95, -.22, CW), sl("corn", 2.92, 3.18, .02, ML), sl("corn2", 3.16, 3.50, .16, MARBLE), sl("top", 3.48, HT, .02, MARBLE), sl("lip", HT-.22, HT, .20, ML),
             box("panel_x", [0, 1.98, 0], [1.90, 1.30, 2*ZT-.32], ML, round=.06, repeat=lin(14, 1, 1, 2.36)), box("panel_z", [0, 1.98, 0], [2*XT-.32, 1.30, 1.90], ML, round=.06, repeat=lin(1, 1, 9, 0, 0, 2.36)), box("lozenge_x", [0, 1.98, 0], [1.10, .50, 2*ZT-.20], MARBLE, round=.5, repeat=lin(14, 1, 1, 2.36)), box("lozenge_z", [0, 1.98, 0], [2*XT-.20, .50, 1.10], MARBLE, round=.5, repeat=lin(1, 1, 9, 0, 0, 2.36)),
             box("pave_x", [0, HT, 0], [.025, .08, 2*ZT-1], MARBLE_D, mode="seam", blend=.03, repeat=lin(25, 1, 1, 1.30)), box("pave_z", [0, HT, 0], [2*XT-1, .08, .025], MARBLE_D, mode="seam", blend=.03, repeat=lin(1, 1, 16, 0, 0, 1.30))]
    xs = 8.15; Xr, Zr = XT-.05, ZT-.05; big = 1.22                 # rails are drawn at 1/big and enlarged
    rail = lambda n, x0, x1, z, nb: at_(n, [mrun("r", x0/big, x1/big, 0, 0, nb)], (0, HT, z), size=big)
    stone += [grp("rail_f", [rail("r", xs, Xr, Zr, 5)], mirror="x"), rail("rail_b", -Xr, Xr, -Zr, 18), grp("rail_s", [at_("t", [mrun("r", -Zr/big, Zr/big, 0, 0, 12)], (Xr, HT, 0), rotate=[0, 90, 0], size=big)], mirror="x"),
              box("spouts_b", [0, 3.70, -ZT], [.26, .24, .95], ML, round=.3, repeat=lin(18, 1, 1, 1.95)), grp("spouts_f", [box("s", [12.68, 3.70, ZT], [.26, .24, .95], ML, round=.3, repeat=lin(4, 1, 1, 1.95))], mirror="x"), box("spouts_z", [0, 3.70, 0], [2*XT+.95, .24, .26], ML, round=.3, repeat=lin(1, 1, 11, 0, 0, 1.95))]
    # three flights of steps side by side, the middle one round a carved ramp; four sloping balustrades
    n, run = 16, .39; L0 = n*run; a = math.degrees(math.atan2(HT, L0)); ln = math.hypot(HT, L0); up = [cos(a), sin(a)]
    for i in range(n): stone.append(bx(f"step{i}", -xs, xs, 0, HT*(n-i)/(n+1), ZT-.1, ZT+run*(i+1), MARBLE if i % 2 else "#c8c5bb"))
    tilt = lambda nm, q, x=0, off=0.: at_(nm, q, (x, HT/2+off*cos(a), ZT+L0/2+off*sin(a)), rotate=[r4(a), 0, 0])
    ramp = [box("slab", [0, 0, 0], [2.30, .50, ln-.20], ML), box("fields", [0, .27, 0], [1.90, .12, ln/3-.45], MARBLE_D, mode="sub", repeat=lin(1, 1, 3, 0, 0, ln/3-.10))]
    P = dict(MB); rel = [cloud("cloud_l", 0, -.12, 3.4, P, 0, tail=False), ball("petals", [0, -2.30, 0], [.26, .52, .16], ML, repeat=rad(8, .42, "z")), ball("heart", [0, -2.30, .02], [.36, .36, .20], ML), ball("petals2", [0, 2.30, 0], [.26, .52, .16], ML, repeat=rad(8, .42, "z")), ball("heart2", [0, 2.30, .02], [.36, .36, .20], ML)]
    ramp.append(grp("relief", rel, at=[0, .22, 0], rotate=[-90, 0, 0])); stone.append(tilt("ramp", ramp, 0, .13))
    sr = []
    for x in (2.60, xs):
        sr.append(grp(f"cheek{x}", [bx("c", x-.26, x+.26, 0, HT+.10, ZT-.1, ZT+L0+.02, ML), box("cut", R([x, HT+.12+3*cos(a), ZT+3*sin(a)]), [2, 6, 24], ML, rotate=[r4(a), 0, 0], mode="sub")]))
        sr.append(tilt(f"srail{x}", [box("slab", [0, .30, 0], [.13, .56, ln+.1], MARBLE), box("panels", [0, .30, 0], [.18, .32, 1.25], ML, round=.12, repeat=lin(1, 1, 5, 0, 0, ln/5)), box("struts", [0, .72, 0], [.12, .36, .26], ML, round=.4, repeat=lin(1, 1, 5, 0, 0, ln/5)), box("hand", [0, .92, 0], [.17, .16, ln+.35], MARBLE, round=.4)], x, .0))
        for i in range(5): q = (i+.0)/5+.10*0; yy = HT*(1-(i+1)/5)+.04; zz = ZT+L0*(i+1)/5; sr.append(grp(f"p{i}", mpost("p", 0, 0, 0, 1.0), at=R([x, yy, zz-.05]), size=big))
        sr.append(grp("p_top", mpost("p", 0, 0, 0, 1.0), at=R([x, HT, Zr]), size=big))
    stone.append(grp("stair_rails", sr, mirror="x"))
    # hall: a gallery of columns, seven bays by four, round a lattice hall on a low plinth
    F = HT+.32; X1, Z1, XW, ZW = 13.2, 6.7, 11.9, 5.3; nx, nz = 7, 4; h1 = 3.95; y1 = F+h1; r = .30; wood, beam, gilt, tile = [], [], [], []
    stone += [bx("plinth", -X1-.75, X1+.75, HT-.05, F, -Z1-.75, Z1+.75, "#c8c5bb", .03), cyl("drums", [0, F+.09, 0], .47, .28, MARBLE, round=.35, repeat=lin(nx+1, 1, 2, 2*X1/nx, 0, 2*Z1)), cyl("drums_z", [0, F+.09, 0], .47, .28, MARBLE, round=.35, repeat=lin(2, 1, nz-1, 2*X1, 0, 2*Z1/nz))]
    wood += [cyl("columns", [0, (F+y1)/2, 0], r, h1+.1, LAC, repeat=lin(nx+1, 1, 2, 2*X1/nx, 0, 2*Z1)), cyl("columns_z", [0, (F+y1)/2, 0], r, h1+.1, LAC, repeat=lin(2, 1, nz-1, 2*X1, 0, 2*Z1/nz)), cyl("hall_posts", [0, (F+y1)/2, 0], .24, h1+.3, LAC, repeat=lin(nx+1, 1, 2, 2*XW/nx, 0, 2*ZW+.08))]
    wood += ring("hall", lambda X, Z, m: screen(X, Z, F, y1+.4, m, None, 4), XW, ZW, nx, 3); dw, dh = 1.15, 3.0
    wood += [bx("door_cut", -dw, dw, F+.10, F+dh, ZW-.5, ZW+.5, DARK, mode="sub"), bx("jamb", dw-.02, dw+.18, F, F+dh+.1, ZW-.14, ZW+.20, LAC_D, mirror="x"), bx("door_head", -dw-.18, dw+.18, F+dh-.02, F+dh+.18, ZW-.14, ZW+.20, LAC_D)]
    p = 2*XW/nx; gilt += [grp("panel_gilt", [box("g", [0, F+.215*(h1+.4), 0], [p*.90/4*.42, .30, 2*ZW+.22], GOLD, bevel=.1, repeat=lin(4, 1, 1, p*.90/4))], repeat=lin(3, 1, 1, p), at=R([2*p, 0, 0]), mirror="x")]
    beam += ring("fringe", lambda X, Z, m: fringe(X, Z, y1+.02, m, 1.15), X1, Z1, nx, nz); k1 = 1.25; sc = 1.7
    b, g, yt, o = eaves(X1, Z1, y1, nx, nz, k1, 3); beam += b; gilt += g; X2, Z2 = 11.0, 4.75
    rl = hipped(16.1/sc, 9.6/sc, 5.5/sc, 0, .40/sc, .29, YEL, zi=(Z2-.05)/sc, k=.95, beasts=5); r1 = under(rl, sc, Z1+o, yt); tile += r1["tile"]; wood += r1["wood"]; ya = r1["ys"](0, Z2)
    tile += [bx("skirt_ridge", -X2-.32, X2+.32, ya-.40, ya+.38, -Z2-.32, Z2+.32, OCH), bx("skirt_line", -X2-.40, X2+.40, ya+.30, ya+.40, -Z2-.40, Z2+.40, OCH_L, .1)]
    y2 = ya+1.35; wood += [bx("upper", -X2+.1, X2-.1, ya-.2, y2+.3, -Z2+.1, Z2-.1, LAC_D), box("slats_x", [0, (ya+y2)/2+.2, 0], [.13, y2-ya, 2*Z2-.10], LAC, repeat=lin(77, 1, 1, 2*X2/77)), box("slats_z", [0, (ya+y2)/2+.2, 0], [2*X2-.10, y2-ya, .13], LAC, repeat=lin(1, 1, 33, 0, 0, 2*Z2/33)), bx("slat_rail", -X2+.02, X2-.02, ya+.72, ya+.82, -Z2+.02, Z2-.02, LAC), cyl("upper_posts", [0, (ya+y2)/2, 0], .25, y2-ya+.3, LAC, repeat=lin(nx+1, 1, 2, 2*X2/nx, 0, 2*Z2-.1)), cyl("upper_posts_z", [0, (ya+y2)/2, 0], .25, y2-ya+.3, LAC, repeat=lin(2, 1, 4, 2*X2-.1, 0, 2*Z2/3))]
    b, g, yt, o = eaves(X2, Z2, y2, nx, 3, k1, 3); beam += b; gilt += g
    ru = hipped(13.9/sc, 7.65/sc, 6.4/sc, 0, .40/sc, .29, YEL, k=1.05, beasts=5, cw=1.05); r2 = under(ru, sc, Z2+o, yt); tile += r2["tile"]; wood += r2["wood"]
    nb = lambda q: [grp("name_board", q, at=R([0, y2+.62, Z2+.95]), rotate=[10, 0, 0])]
    gilt += nb([box("frame", [0, 0, 0], [1.4, 1.9, .20], GOLD, bevel=.12), box("frame_cut", [0, 0, .12], [.96, 1.46, .20], GOLD, mode="sub")]); beam += nb([box("board", [0, 0, .04], [.98, 1.48, .14], "#2a4f9a"), box("arm", [0, .2, -.40], [.9, .2, .8], GRN)])
    layers, mats, parts = leaves(dw, F+.12, F+dh-.03, ZW-.02, 80)
    ls = [L("Stone", stone, .7), L("Wood", wood, .4), L("Wood_beam", beam, .6), L("Gilt", gilt, .3, .8), L("Tile", tile, .3), *layers]
    for l in ls: l["shapes"] = [at_("set", l["shapes"], (0, 0, DZ))]
    for v in parts.values(): v["pivot"][2] = r4(v["pivot"][2]+DZ)
    about = ("Mass: a hall of seven bays by four on a moulded marble terrace 34 m wide; two roofs. Terrace: foot, waist with raised panels, cornice with spouts, paving (seams), balustrades of bud-topped posts (repeats). In front three flights of steps side by side, between four sloping balustrades, the middle one round a ramp with sunk, carved fields. "
             "Hall: a gallery of red columns, lattice screens (sunk lights, bars, gilt lower panels) and a door with two leaves that stand open; scalloped valances, painted beams with blue and gilt panels, bracket sets. A skirt roof and a hip roof of ochre tile rows, slopes that lift at the corners, stacked ridge with dragon ends, files of beasts on the hips, a blank blue name board. Mirrored in x.")
    return about, tags("palace", ["chinese palace", "palace hall", "throne hall", "great hall", "forbidden city hall", "temple hall"], "ground", {"Stone": M("marble", hollow=True), "Wood": lum(hollow=True), "Wood_beam": pnt(hollow=True), "Gilt": M("gold", hollow=True), "Tile": glz(), **mats}, setting=["palace", "temple"], parts=parts), ls

# ================================================================ writing
def tidy(x):
    if isinstance(x, dict): return {k: tidy(v) for k, v in x.items() if v is not None}
    if isinstance(x, (list, tuple)): return [tidy(v) for v in x]
    return round(float(x), 4) if isinstance(x, (float, np.floating)) else x
def main(args):
    nf = ROOT / "_scratch/he45/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = TYPES[t]; cd = ROOT / d / "candidates"; cd.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (cd / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (cd / f"{nums[t]}.json").write_text(json.dumps(tidy({"about": about, "tags": tg, "layers": layers}), indent=1))
        print(f"{d}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]), {l["name"]: sum(count(x) for x in l["shapes"]) for l in layers}); nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
