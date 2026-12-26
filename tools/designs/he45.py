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
             fins("rafters", .12, raft, .27, .10, c0, B-.22, min(B*.6, 1.4)), fins("tips", .135, raft, .28, .10, c1, B-.18, .05)]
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
    out = [band("hip_wall", up_(p, .05*k), .20*k, .17*k, c), band("hip_line", up_(p, .175*k), .25*k, .032*k, cl), spl("hip_roll", up_and(p, .255*k, .088*k)+[(0, y+.32*k, z+.13*k, .085*k), (0, y+.50*k, z+.27*k, .062*k), (0, y+.72*k, z+.30*k, .032*k)], c),
           cyl("hip_disc", [0, y+.06*k, z+.05*k], .16*k, .14*k, cl, axis="z", round=.12), cyl("hip_disc_in", [0, y+.06*k, z+.10*k], .10*k, .10*k, cd, axis="z")]
    if beasts:
        for i in range(beasts): q = d1-.10*k-sp*k*(i+.55); out.append(beast(f"beast{i}", hy(q)+.33*k, q, .34*k, gl))
        q = d1-.10*k-sp*k*(beasts+.9); out.append(beast("guardian", hy(q)+.33*k, q, .52*k, gl, True))
    return out
def up_and(p, d, r): return [(a, b+d, c, r) for a, b, c in p]
def hipped(A, B, H, YE, LIFT, step, gl=YEL, Xg=None, zi=0, k=1., beasts=0, wood=(GRN, GRN_L, LAC_D), gable=LAC, cw=1.0, **o):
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
    r = scaled(hipped(4.05, 1.32, .98, 0, .22, .30, YEL, k=1.0, beasts=0, wood=None, OUT=.10, course=.34, cw=.9, real=True), .62, (0, 2.985, 0))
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
        fold_g.append(turn("bell", [lathe("bell", R([0, YE+(hy(b/cos(22.5))-.36)*sc, (b/cos(22.5)-.10)*sc]), [[.17, -.22], [.13, -.12], [.11, .06], [.05, .13], [.04, .30]], GOLD)], 22.5))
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
def leaves(dw, y0, y1, z, ang=0):
    """Two studded red door leaves hinged at x +-dw, closed. Gives layers, materials, parts."""
    ls, ms, ps = [], {}, {}
    for sd, sg in (("left", -1), ("right", 1)):
        x = sg*dw/2; h = y1-y0; ls.append(L(f"Wood_{sd}", [box("leaf", R([x, (y0+y1)/2, z]), R([dw-.02, h, .09]), LAC), box("fields", R([x, y0+h*.5, z]), R([dw*.74, h*.40, .13]), "#a23a2c", bevel=.1, repeat=lin(1, 2, 1, 0, h*.47))], .4))
        ls.append(L(f"Metal_{sd}", [ball("studs", R([x, y0+h*.5, z+.065]), [.085, .085, .06], GOLD, repeat=lin(4, 7, 1, dw*.20, h*.12)), cyl("ring", R([sg*.11, y0+h*.47, z+.08]), .075, .05, GOLD, axis="z", round=.3)], .3, .9))
        ms.update({f"Wood_{sd}": lum(), f"Metal_{sd}": M("brass")}); ps[f"{sd}_leaf"] = {"layers": [f"Wood_{sd}", f"Metal_{sd}"], "joint": "hinge", "pivot": R([sg*dw, y0, z]), "axis": [0, 1, 0]}
    return ls, ms, ps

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
