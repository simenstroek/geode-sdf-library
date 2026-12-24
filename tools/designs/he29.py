"""HE29 Korean showpieces: three-bay gate, two-storey pavilion, watchtower, L-shaped hanok, throne hall, dragon ridge plaque.
Usage: python tools/designs/he29.py [type ...]   (writes candidates/cNN.json; NUM holds the numbers)
The roof kit (`slope`, `hipped`, `gabled`) is that of he26.gate_palace made general: hip, hip-and-gable, skirt, plain gable, one-ended wing."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, _arc
from he01 import spl, R, frame, curl, curve
from he08 import tags
sn, cs = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a))
ST, ST_D, ST_W = "#a8a092", "#59534a", "#b09b80"; W, W_D, GR, GR_D, BLU, CRM, YL, RED = "#8a3428", "#54201a", "#3d8068", "#265547", "#355f8c", "#ddd5c0", "#d3a13c", "#a83b2b"
T1, T_D, T_L, PL = "#565b60", "#3f4347", "#737a7f", "#d6d0c1"; HW, HW_D, PAPER, IR = "#7a4a2c", "#4a2f20", "#e4dcc6", "#4a4d50"
J = dict(mode="seam", blend=.024); R2 = math.sqrt(2)
def rect(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, **k)
def both(n, f, a, b): return [grp(n+"_fb", f(*a), mirror="z"), grp(n+"_lr", [grp("turned", f(*b), rotate=[0, 90, 0])], mirror="x")]


# ================================================================ roofs
def slope(Wd, B, H, YE, LIFT, step, clip, zi=0, wood=(RED, GR, GR_D), raft=.27, OUT=.16, boards=True):
    """One slope facing +z, a shell of a huge ellipsoid: its eave lifts and swings out to both ends (x +-Wd). clip(c): intersect shapes.
    zi: the slope starts at that depth (a skirt round an upper storey). Gives shell, rolls (with eave discs), underside, height function."""
    sag = .062*math.hypot(B, H); zc, yc, RS = _arc(B, H, sag); k0 = RS*RS-(B-zc)**2; ax = RS*Wd/math.sqrt(k0-(math.sqrt(k0)-LIFT)**2); Rp = Wd*Wd/(2*OUT)
    ys = lambda x, z, g=0: YE+yc-math.sqrt(max(0, (RS+g)**2*(1-x*x/(ax+g)**2)-(z-zc)**2))
    ell = lambda n, g, c, **k: ball(n, [0, YE+yc, zc], [2*(ax+g), 2*(RS+g), 2*(RS+g)], c, **k)
    ext = lambda c, z=B: grp("extent", [rect("b", -Wd, Wd, YE-.55, YE+H+LIFT+.35, zi, B+.3, c), cyl("swing", [0, YE, z-OUT+Rp], Rp, 12, c, mode="sub")], mode="intersect")
    zeave = lambda x, z=B: z-OUT+x*x/(2*Rp); nr = 2*round(Wd/step)+1; pit = 2*Wd/nr; m = math.ceil(B/.34)
    def eave_ring(n, kids, y0, z0, tilt, lift, c, cut=0):
        Re = (Wd*Wd+lift*lift)/(2*lift); return grp(n, [grp("ring", [grp("row", kids(Re), at=[0, Re, 0]), box("near", [0, 0, 0], [2*(Wd-cut), 2.4, 2.6], c, mode="intersect")], at=[0, y0, z0], rotate=[tilt, 0, 0])])
    xm = Wd*.75; lift = lambda zf_, g, tilt: (ys(xm, zf_(xm), g)-ys(0, zf_(0), g))/.75**2/cs(tilt); cnt = lambda Re, st: round(2*math.pi*Re/st)
    shell = [grp("shell", [ell("low", .10, T_D), ell("up", 0, T_D, mode="sub"), ext(T_D), *clip(T_D)])]
    rolls = [grp("rolls", [box("slabs", [0, YE+H/2, B/2], [pit*.50, H+2.4, B+1], T1, repeat=lin(nr, 1, 1, pit)), ell("top", .03, T1, mode="intersect"), ell("under", -.075, T1, mode="sub"), box("courses", [0, YE+1, B/2], [2*Wd+1, 8, .006], T_D, mode="seam", blend=.026, repeat=lin(1, 1, m, 0, 0, .34)), ext(T1), *clip(T1)]),
             grp("ends", [eave_ring("discs", lambda Re: [cyl("disc", [0, 0, 0], pit*.31, .12, T_L, axis="z", repeat=rad(cnt(Re, pit), Re, "y"))], ys(0, zeave(0))-.005, zeave(0)+.012, 14, lift(zeave, 0, 14), T1), *clip(T1)])]
    gb = .15 if boards else .10; zr = B-.62; ar = 15; rf = lambda x: zr+x*x/(2*Rp); c0, c1, c2 = wood
    under = [*([grp("boards", [ell("low", .15, c2), ell("up", .09, c2, mode="sub"), ext(c2, B-.06), *clip(c2)])] if boards else []),
             grp("rafters", [eave_ring("poles", lambda Re: [cyl("pole", [0, 0, -.40], .062, 1.50, c0, axis="z", repeat=rad(cnt(Re, raft), Re, "y")), cyl("tip", [0, 0, .37], .068, .07, c1, axis="z", repeat=rad(cnt(Re, raft), Re, "y"))], ys(0, zr, gb)-.055, zr, ar, lift(rf, gb, ar), c0, .14), *clip(c0)])]
    return shell, rolls, under, ys, ell
def band(n, pts, w, r, c, ax=0):
    """Ridge wall: a swept spline with two flat faces, w thick across axis ax."""
    P = np.array(pts, float); lo, hi = P.min(0)-1, P.max(0)+1; q = 2 if ax == 0 else 0; lo[q] += 1; hi[q] -= 1     # cut square at both ends
    s = (hi-lo)[:]; s[ax] = w; m = (lo+hi)/2; m[ax] = P[0][ax]
    return grp(n, [spl("sweep", [(*p, r) for p in pts], c), box("faces", R(m), R(s), c, mode="intersect")])
def up_(pts, d): return [(x, y+d, z) for x, y, z in pts]
def hipped(n, A, B, H, YE, LIFT, step, Xg=None, zi=0, ridge=PL, k=1., ends="both", x0=None, guard=0, wood=(RED, GR, GR_D), gable=W, **o):
    """Roof over half sizes A (x) >= B. Xg: gable planes at x +-Xg over the hips (hip-and-gable). zi: skirt. ends="plus": only the +x end is hipped and
    the ridge starts at x0 (a wing whose other end is cut on a diagonal). k scales the ridges. Gives dict shell, rolls, wood, plaster, tile, ys."""
    e = A-B; Q = 24/R2; hipbox = lambda off, c, **q: box("hip_clip", [0, 0, Q-off], [24, 40, 24], c, rotate=[0, 45, 0], **q); one = ends == "plus"; far = 14 if one else 0
    if Xg: front = lambda c: [grp("region", [hipbox(e, c), rect("gabled", -(far or Xg), Xg, YE-6, YE+9, -1, 9, c)], mode="intersect")]
    else: front = lambda c: [hipbox(e, c, mode="intersect")]
    sf, rf_, uf, yf, ell = slope(A, B, H, YE, LIFT, step, front, zi, wood, **o)
    zs = max(zi, Xg-.34-e) if Xg else zi; ss, rs, us, ys_, _ = slope(B, B, H, YE, LIFT, step, lambda c: [hipbox(0, c, mode="intersect")], zs, wood, **o)
    mx = {} if one else dict(mirror="x"); mxz = dict(mirror="z") if one else dict(mirror="xz")
    side = lambda q: grp("lr", [grp("turned", q, at=[e, 0, 0], rotate=[0, 90, 0])], **mx); fb = lambda q: grp("fb", q, mirror="z")
    out = dict(shell=[fb(sf), side(ss)], rolls=[fb(rf_), side(rs)], wood=[fb(uf), side(us)], plaster=[], tile=[], ys=yf, e=e); wall = out["plaster"] if ridge == PL else out["tile"]
    def hip(nm, ds, ends_, sx=1):
        hp = [(0, max(ys_(t, t), yf(t+e, t))+.05, t*R2) for t in ds]; g = lambda nn, kids: grp(nn, [grp("hip", kids, at=[e*sx, 0, 0], rotate=[0, 45 if sx > 0 else -135, 0])], **(ends_ or {}))
        wall.append(g(nm+"_wall", [band("w", up_(hp, .05*k), .19*k, .17*k, ridge)])); y, z = hp[-1][1:]; hy = lambda q: float(np.interp(q, [p[2] for p in hp], [p[1] for p in hp]))
        out["tile"].append(g(nm+"_cap", [spl("cap", [(*p, .085*k) for p in up_(hp, .215*k)], T1), cyl("end", [0, y+.06*k, z+.02], .165*k, .12, T1, axis="z", round=.15), box("horn", [0, y+.31*k, z-.03], [.15*k, .26*k, .19*k], T1, rotate=[24, 0, 0], round=.2),
            *[spl(f"guardian{i}", [(0, hy(q)+.27*k, q-.03, .055*k), (0, hy(q)+.38*k, q, .050*k), (0, hy(q)+.45*k, q+.03, .036*k)], T_L) for i, q in enumerate(B*R2-.42-.27*j for j in range(guard))]]))
    hip("hip", np.linspace(Xg-e-.12 if Xg else (zi+.02 if zi else .06), B, 7), mxz)
    Xe = Xg or e
    if Xg or (e > .1 and not zi):
        a = x0 if one else -Xe-.04; mid = 0; xs = np.linspace(a, Xe+.04, 9); rp = [(x, yf(x, 0)+(.13+.10*(max(x, 0 if one else x)/Xe)**2)*k, 0) for x in xs]
        wall.append(band("main_ridge", rp, .24*k, .24*k, ridge, 2)); y = rp[-1][1]
        out["tile"] += [spl("ridge_cap", [(*p, .10*k) for p in up_(rp, .235*k)], T1), grp("chwidu", [box("block", [Xe+.04, y+.14*k, 0], [.22*k, .60*k, .32*k], T1, bevel=.2), spl("horn", [(Xe+.02, y+.40*k, 0, .11*k), (Xe-.08*k, y+.58*k, 0, .080*k), (Xe-.24*k, y+.60*k, 0, .042*k)], T1)], **mx)]
    if Xg:                                                  # descending ridges, gable board, barge boards
        zz = np.linspace(.06, B-(A-Xg)+.05, 6); dp = [(Xg-.09, yf(Xg-.09, z)+.05, z) for z in zz]; y, z = dp[-1][1:]
        wall.append(grp("descending", [band("w", up_(dp, .05*k), .17*k, .15*k, ridge)], **mxz))
        out["tile"].append(grp("descending_cap", [spl("cap", [(*p, .080*k) for p in up_(dp, .20*k)], T1), box("stop", [Xg-.09, y+.12*k, z+.04], [.24*k, .34*k, .14*k], T1, bevel=.2)], **mxz))
        yb = ys_(0, Xg-.3-e)-.12; back = lambda nn, g, c, **q: grp(nn, [ell("b", g, c)], rotate=[0, 180, 0], **q)
        out["wood"].append(grp("gable", [rect("board", Xg-.36, Xg-.28, yb, YE+H+LIFT, -B, B, gable), box("boards", [Xg, YE+H/2, 0], [2, 9, .008], W_D, repeat=lin(1, 1, 9, 0, 0, .26), **J), ell("under_f", .10, gable, mode="sub"), back("under_b", .10, gable, mode="sub")], **mx))
        out["wood"].append(grp("barge", [ell("low", .30, wood[0]), ell("up", .09, wood[0], mode="sub"), rect("strip", Xg-.15, Xg-.05, YE-1, YE+H+LIFT+.2, 0, B-(A-Xg)+.02, wood[0], mode="intersect")], **mxz))
    return out
def gabled(n, Wd, B, H, YE, LIFT, step, x0=None, xw=None, k=1., ridge=PL, **o):
    """Two slopes to straight gable ends at x +-Wd. x0: starts there instead and has only the +x end (a roof that dies against a higher bay). xw: the gable wall."""
    one = x0 is not None; mx = {} if one else dict(mirror="x"); mxz = dict(mirror="z") if one else dict(mirror="xz")
    clip = (lambda c: [rect("start", x0, 20, YE-9, YE+9, -5, 20, c, mode="intersect")]) if one else (lambda c: [])
    s, r, u, yf, ell = slope(Wd, B, H, YE, LIFT, step, clip, **o); fb = lambda q: grp("fb", q, mirror="z"); X = Wd-.06
    out = dict(shell=[fb(s)], rolls=[fb(r)], wood=[fb(u)], plaster=[], tile=[], ys=yf)
    xs = np.linspace(x0 if one else -X, X, 9); rp = [(x, yf(x, 0)+(.13+.06*(x/X)**2)*k, 0) for x in xs]; y = rp[-1][1]; wall = out["plaster"]
    wall.append(band("main_ridge", rp, .22*k, .24*k, ridge, 2)); dp = [(Wd-.10, yf(Wd-.10, z)+.05, z) for z in np.linspace(.06, B-.10, 7)]; wall.append(grp("descending", [band("w", up_(dp, .05*k), .17*k, .15*k, ridge)], **mxz)); yd, zd = dp[-1][1:]
    out["tile"] += [spl("ridge_cap", [(*p, .10*k) for p in up_(rp, .235*k)], T1), grp("chwidu", [box("block", [X, y+.12*k, 0], [.20*k, .56*k, .30*k], T1, bevel=.2), spl("horn", [(X-.02, y+.36*k, 0, .10*k), (X+.06*k, y+.52*k, 0, .070*k), (X+.18*k, y+.62*k, 0, .035*k)], T1)], **mx),
                    grp("descending_cap", [spl("cap", [(*p, .080*k) for p in up_(dp, .20*k)], T1), cyl("end", [Wd-.10, yd+.07*k, zd+.05], .16*k, .12, T1, axis="z", round=.15), box("horn", [Wd-.10, yd+.31*k, zd-.02], [.14*k, .24*k, .18*k], T1, rotate=[24, 0, 0], round=.2)], **mxz)]
    back = lambda nn, g, c, **q: grp(nn, [ell("b", g, c)], rotate=[0, 180, 0], **q)
    out["wood"] += [grp("gable", [rect("board", xw-.05, xw+.05, yf(0, B*.55)-.35, YE+H+LIFT, -B*.55, B*.55, CRM), rect("post", xw-.08, xw+.08, beam_y(yf, .78, .95*k), YE+H+.1, -.08, .08, W), ell("under_f", .10, W, mode="sub"), back("under_b", .10, W, mode="sub")], **mx),
                    grp("barge", [ell("low", .32, W), ell("up", .09, W, mode="sub"), rect("strip", Wd-.12, Wd-.03, YE-1, YE+H+LIFT+.2, 0, B-.10, W, mode="intersect")], **mxz)]
    return out
def tiles(*rs): return [grp(f"roof{i}", [*r["shell"], *r["rolls"], *r["tile"]]) for i, r in enumerate(rs)]


# ================================================================ painted carpentry, lattice
def beam_y(ys, Zh, k): return ys(0, Zh+.62*k)-.28-.475*k
def beams(Xh, Zh, y, nb, k=1., top=None):
    """Painted beam on pillars, facing +z: stripes, plate, a row of three-tier brackets, a board up to the roof."""
    s = 2*Xh/nb; r = lambda n: lin(n, 1, 1, s); h = lin(2*nb+1, 1, 1, s/2)
    return [box("beam", [0, y, Zh], [2*Xh+.30*k, .24*k, .20*k], GR, bevel=.1), box("stripe_w", [0, y, Zh], [.34*k, .252*k, .212*k], CRM, repeat=r(nb+1)), box("stripe_r", [0, y, Zh], [.24*k, .262*k, .222*k], RED, repeat=r(nb+1)), box("panel", [0, y, Zh], [s*.34, .12*k, .214*k], BLU, repeat=r(nb)), box("plate", [0, y+.17*k, Zh], [2*Xh+.44*k, .08*k, .30*k], RED),
            box("arm_low", [0, y+.27*k, Zh+.12*k], [.12*k, .13*k, .52*k], BLU, repeat=h, bevel=.2), box("arm_high", [0, y+.41*k, Zh+.20*k], [.12*k, .13*k, .84*k], GR, repeat=h, bevel=.2), box("arm_tip", [0, y+.41*k, Zh+.63*k], [.13*k, .10*k, .05*k], YL, repeat=h), box("wall_arm", [0, y+.34*k, Zh+.03*k], [min(s*.36, .5*k), .12*k, .12*k], RED, repeat=h),
            rect("infill", -Xh, Xh, y+.15*k, top or y+.6*k, Zh-.05, Zh+.04, GR_D)]
def pillar(n, x, z, y0, y1, r, c=W, base=0, **k):
    """Swelling pillar with a painted collar; base: height of a stone foot below it (returned apart)."""
    h = y1-y0; w = [lathe(n, [x, 0, z], [[r*.96, y0], [r*1.04, y0+h*.33], [r*1.0, y0+h*.66], [r*.88, y1]], c, **k)]
    s = [lathe(n+"_foot", [x, 0, z], [[r*1.75, y0-base], [r*1.75, y0-base*.62], [r*1.62, y0-base*.52], [r*1.25, y0+.015]], ST, **k)] if base else []
    return w, s
def lattice(n, w, h, z, nx, ny, c, cb, fr=.075, d=.08, panel=0, c2=None):
    """Framed lattice leaf, foot in the middle of its lower edge: frame, bars, and a sheet (given apart). panel: height of a solid lower board."""
    y0 = panel or fr; c2 = c2 or c; ih = h-fr-y0-(fr if panel else 0); yc = (y0+(fr if panel else 0)+h-fr)/2; iw = w-2*fr
    kids = [grp("frame", [box("f", [0, h/2, z], [w, h, d], c), box("hole", [0, yc, z], [iw, ih, 1], c, mode="sub")]),
            box("upright", [0, yc, z], [.034, ih+.04, d*.6], cb, repeat=lin(nx, 1, 1, iw/(nx+1))), box("cross", [0, yc, z], [iw+.04, .034, d*.5], cb, repeat=lin(1, ny, 1, 0, ih/(ny+1)))]
    if panel: kids += [box("field", [0, (fr+panel)/2, z+d*.42], [iw-.05, panel-fr-.04, .05], c2, bevel=.3)]
    return grp(n, kids), box("sheet", [0, yc, z-d*.12], [iw+.03, ih+.03, .045], PAPER)
def place(n, g, at, turn=0, **k): return grp(n, [g] if isinstance(g, dict) else g, at=R(at), rotate=[0, turn, 0], **k)
PINE = {"material": "pine", "finish": ["painted"]}; ROOFT = {"material": "roof_tile", "hollow": True}; SH = {"material": "plaster", "hollow": True}


# ================================================================ three-bay gate
def gate_three_bay():
    X1, X2, Z, F, r = 1.42, 3.0, .78, .22, .165; GS = .95
    mid = gabled("mid", 2.22, 1.80, 1.42, 4.10, .22, .225, xw=X1, k=.82); XS = 1.30
    sd = gabled("side", 3.72-XS, 1.56, 1.18, 2.92, .26, .225, x0=.0, xw=X2-XS, k=.74)
    k1, k2 = .80, .68; y1, y2 = beam_y(mid["ys"], Z, k1), beam_y(sd["ys"], Z, k2); s_ = lambda q: grp("side", [grp("bay", q, at=[XS, 0, 0])], mirror="x"); wx = X2-X1
    p1, f1 = pillar("tall", X1, Z, F+.26, y1+.05, r, base=.26, mirror="xz"); p2, f2 = pillar("short", X2, Z, F+.26, y2+.05, r*.92, base=.26, mirror="xz")
    wood = [*mid["wood"], s_(sd["wood"]), *p1, *p2, grp("beams_mid", beams(X1, Z, y1, 3, k1, mid["ys"](0, Z)-.22), mirror="z"),
            grp("beams_side", [grp("b", beams(wx/2, Z, y2, 2, k2, sd["ys"](0, Z)-.20), at=[(X1+X2)/2, 0, 0])], mirror="xz"),
            box("tie_mid", [X1, y1, 0], [.16, .20, 2*Z], GR, mirror="x"), box("tie_side", [X2, y2, 0], [.15, .18, 2*Z], GR, mirror="x"), box("tie_low", [X1, y2, 0], [.14, .18, 2*Z], GR, mirror="x"),
            # the middle bay: a lower painted beam, slats between, knee brackets, blank name board
            grp("mid_screen", [box("low_beam", [0, y1-.62, Z], [2*X1, .20, .16], GR, bevel=.1), box("low_stripe", [0, y1-.62, Z], [.12, .212, .172], CRM, repeat=lin(2, 1, 1, 1.9)), box("low_panel", [0, y1-.62, Z], [1.1, .10, .175], RED), box("slats", [0, y1-.32, Z], [.055, .44, .06], RED, repeat=lin(15, 1, 1, .178)), box("rail", [0, y1-.32, Z], [2*X1, .05, .05], GR_D),
                               grp("knee", [box("k", [X1-.30, y1-.86, Z], [.40, .32, .11], GR), cyl("bite", [X1-.52, y1-1.06, Z], .34, 1, GR, axis="z", mode="sub"), cyl("eye", [X1-.23, y1-.80, Z], .055, .13, YL, axis="z")], mirror="x")], mirror="z"),
            grp("name_board", [box("frame", [0, 0, 0], [1.02, .46, .08], W_D, bevel=.3), box("board", [0, 0, .03], [.82, .28, .07], YL)], at=[0, y1-.28, Z+.13], rotate=[8, 0, 0]),
            grp("side_screen", [box("flower_board", [(X1+X2)/2, y2-.24, Z], [wx-.2, .20, .07], GR_D), box("eye", [(X1+X2)/2, y2-.24, Z], [.42, .13, .10], RED, bevel=.4), box("low", [(X1+X2)/2, y2-.38, Z], [wx, .09, .11], W)], mirror="xz")]
    stone = [*f1, *f2, grp("terrace", [box("slab", [0, F/2, 0], [7.0, F, 2.75], ST, bevel=.10), box("border", [0, F, 0], [6.4, .3, 2.15], ST_D, **J), box("jx", [0, .1, 0], [.012, .5, 9], ST_D, repeat=lin(6, 1, 1, 1.08), **J), box("jz", [0, .1, 0], [9, .5, .012], ST_D, repeat=lin(1, 1, 2, 0, 0, .9), **J)])]
    about = ("Mass: a granite slab, eight swelling red pillars in two rows of four, a high gabled roof over the middle bay and two lower ones that die against its pillars. Slopes are shells of huge ellipsoids, so the eaves and ridges lift to the ends. Repeats: tile rolls, eave discs, rafters, brackets, slats. "
             "Joints: slab stones and tile courses are seams. Symmetry: x and z. Added: white plastered ridges with tile caps and horned ends, barge boards, blank name board, knee brackets. All three passages are open.")
    return about, tags("gate", ["shrine gate", "three bay gate", "korean gate", "temple gate", "palace gate", "archway"], "ground", {"Stone": {"material": "granite"}, "Wood": PINE, "Tile": ROOFT, "Plaster": SH}, setting=["shrine", "palace"],
                       sockets={"left": {"joins": "wall", "at": R([(-X2-.15)*GS, 0, 0]), "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": R([(X2+.15)*GS, 0, 0]), "dir": [1, 0, 0]}}), \
        [L(n, [grp("Gate", x, size=GS)], q) for n, x, q in (("Stone", stone, .9), ("Wood", wood, .7), ("Tile", [*tiles(mid), s_(tiles(sd))], .7), ("Plaster", [*mid["plaster"], s_(sd["plaster"])], .9))]


# ================================================================ two-storey pavilion
def pavilion_two_storey():
    P, F, YD, r = 1.42, .26, 2.42, .185; rf = hipped("roof", 2.75, 2.75, 1.72, 4.85, .44, .235, ridge=T_L, k=.85); k = .80; yb = beam_y(rf["ys"], P, k)
    ped = [grp("pedestal", [box("block", [P, F+.30, P], [.50, .60, .50], ST, cone=.12, bevel=.06), box("foot", [P, F+.05, P], [.60, .10, .60], ST, bevel=.3), box("collar", [P, F+.56, P], [2, .006, 2], ST_D, **J)], mirror="xz")]
    pil, _ = pillar("pillar", P, P, F+.60, yb+.05, r, mirror="xz")
    # deck: crossed beams, boards, a hatch over a steep stair
    XD = 1.92; hx, hz = -.55, -.35; hatch = lambda c: box("hatch", [hx, YD, hz], [.80, 1, 1.45], c, mode="sub")
    deck = [grp("deck", [box("boards", [0, YD-.05, 0], [2*XD, .10, 2*XD], "#9a5a3c"), box("joints", [0, YD, 0], [.006, .08, 2*XD+1], W_D, repeat=lin(14, 1, 1, .27), **J), hatch(W_D)]), *both("girders", lambda: [box("girder", [0, YD-.24, P], [2*XD-.06, .26, .20], W), box("girder_end", [XD-.03, YD-.24, P], [.04, .20, .14], GR, mirror="x")], (), ()),
            grp("joists", [box("joist", [0, YD-.15, 0], [.10, .13, 2*XD-.1], W_D, repeat=lin(6, 1, 1, .62)), hatch(W_D)])]
    # flared parapet: a box that widens upwards, hollowed; posts, slots and rail follow the flare
    hp, fl = .78, .115; Xt = XD+.02; wide = Xt/(1-fl); lean = math.degrees(math.atan((wide-Xt)/hp)); ym = YD-.06+hp/2; flare = lambda n, x, h, c, y=ym, **q: box(n, [0, y, 0], [2*x, h, 2*x], c, cone=fl, rotate=[180, 0, 0], **q)
    par = [grp("parapet", [flare("outer", wide, hp, W), flare("inner", wide-.09, hp+.02, W, mode="sub"), *both("slots", lambda: [grp("s", [box("slot", [0, .12, 0], [.30, .26, .13], GR, bevel=.1)], at=[0, ym, (Xt+wide)/2], rotate=[lean, 0, 0], repeat=None)], (), ())])][:0]
    side = lambda: [grp("lean", [box("board", [0, -.02, 0], [2*Xt+.10, hp-.06, .05], GR), box("skirt", [0, -.27, .022], [2*Xt, .26, .06], W), box("posts", [0, 0, .055], [.085, hp, .09], W, repeat=lin(11, 1, 1, .376)), box("mid", [0, -.10, .03], [2*Xt+.12, .075, .08], W), box("foot", [0, -hp/2+.02, .05], [2*Xt+.02, .10, .12], W_D)], at=[0, ym, (Xt+wide)/2], rotate=[round(lean, 2), 0, 0]),
                    box("hand", [0, ym+hp/2+.01, wide+.01], [2*wide+.16, .09, .15], W, bevel=.25)]
    m = 60; clipw = lambda c: box("mitre", [0, 0, m/R2], [m, m, m], c, mode="intersect", rotate=[0, 45, 0]); par = both("parapet", lambda: [*side(), clipw(W)], (), ())
    # stair
    y0, y1 = F, YD; za, zb = 1.25, hz-.62; dv = np.array([0, y1-y0, zb-za]); ln = float(np.linalg.norm(dv)); an = math.degrees(math.atan2(y1-y0, za-zb)); mid = [hx, (y0+y1)/2-.03, (za+zb)/2]
    stair = [box("string", [0, 0, 0], [.07, .22, ln], W)]; n = 9
    stair = [grp("stair", [box("string", [.31, 0, 0], [.07, .22, ln+.05], W, mirror="x")], at=mid, rotate=[round(an, 2), 0, 0]), *[box(f"tread{i}", R([hx, y0+(i+1)*(y1-y0)/(n+1), za+(zb-za)*(i+1)/(n+1)]), [.60, .05, .22], "#9a5a3c") for i in range(n)]]
    top = rf["ys"](0, P)-.22
    wood = [*rf["wood"], *pil, *both("beams", beams, (P, P, yb, 3, k, top), (P, P, yb, 3, k, top)), *both("low", lambda: [box("low_beam", [0, yb-.36, P], [2*P, .12, .12], GR_D), box("slats", [0, yb-.22, P], [.06, .18, .07], RED, repeat=lin(9, 1, 1, .28)), box("eye", [0, yb-.22, P], [.52, .17, .10], RED, bevel=.3)], (), ()), *deck, *par, *stair]
    F0 = 2.32; stone = [*ped, grp("terrace", [box("slab", [0, F/2, 0], [2*F0, F, 2*F0], ST, bevel=.08), box("border", [0, F, 0], [2*F0-.7, .3, 2*F0-.7], ST_D, **J), box("jx", [0, .1, 0], [.012, .6, 9], ST_D, repeat=lin(4, 1, 1, 1.16), **J), box("jz", [0, .1, 0], [9, .6, .012], ST_D, repeat=lin(1, 1, 4, 0, 0, 1.16), **J)])]
    ya = rf["ys"](0, 0); fin = [box("base1", [0, ya+.10, 0], [.62, .34, .62], T1, cone=.12), box("base2", [0, ya+.30, 0], [.74, .09, .74], T_L, bevel=.3), box("base3", [0, ya+.42, 0], [.50, .18, .50], T1, cone=.2), box("base4", [0, ya+.53, 0], [.56, .07, .56], T_L, bevel=.3),
                                lathe("spire", [0, ya+.54, 0], [[.16, 0], [.23, .08], [.23, .15], [.11, .21], [.19, .28], [.19, .34], [.09, .40], [.15, .47], [.15, .52], [.07, .58], [.11, .64], [.10, .69], [.045, .76], [.075, .84], [.045, .92], [.01, 1.06]], T_L)]
    about = ("Mass: a pyramid roof of four ellipsoid shells on four swelling pillars that stand on tall granite blocks; halfway up a deck with a parapet that leans outward. Cut: hatch in deck and joists. Repeats: tile rolls, eave discs, rafters, brackets, parapet posts, slats. "
             "Joints: slab stones, deck boards. Symmetry: x and z, except the steep stair and its hatch. Added: tile hips with horned ends, stepped spire. The bell and goods of the picture are assets of their own.")
    return about, tags("pavilion", ["two storey pavilion", "bell pavilion", "korean pavilion", "lookout", "temple pavilion", "gazebo"], "ground", {"Stone": {"material": "granite"}, "Wood": PINE, "Tile": ROOFT}, setting=["temple", "garden", "palace"]), \
        [L("Stone", stone, .9), L("Wood", wood, .7), L("Tile", [*tiles(rf), *fin], .7)]


# ================================================================ fortress watchtower
def tower_watch():
    HB, CN, X0, Z0 = 3.15, .13, 2.45, 2.15; BR, BR_D = "#8f8a80", "#5b5752"; tx, tz = X0*(1-CN), Z0*(1-CN); X1, Z1, X2, Z2 = 1.72, 1.42, 1.40, 1.10; TS = .765
    lo = hipped("lower", 2.84, 2.54, 1.46, 5.20, .38, .225, zi=Z2-.05, k=.70, boards=False); hi = hipped("upper", 2.56, 2.26, 1.55, 7.02, .40, .225, Xg=1.55, k=.70, boards=False)
    k = .58; yb1, yb2 = beam_y(lo["ys"], Z1, k), beam_y(hi["ys"], Z2, k)
    base_ = lambda n, g, c, **q: box(n, [0, HB/2, 0], [2*(X0+g), HB, 2*(Z0+g)], c, cone=CN, **q); rx, sy = .66, 1.74; ch = HB/8; dz = Z0*(1-CN*.3)
    arch = lambda n, r, c, z0, z1, **q: grp(n, [cyl("round", [0, sy, (z0+z1)/2], r, z1-z0, c, axis="z"), rect("straight", -r, r, -1, sy, z0, z1, c)], **q)
    stone = [grp("base", [base_("body", 0, ST), box("beds", [0, HB/2, 0], [12, .008, 8], ST_D, repeat=lin(1, 7, 1, 0, ch, 0), **J), box("heads_a", [0, HB/2-ch/2, 0], [.008, ch-.02, 8], ST_D, repeat=lin(6, 4, 1, .66, 2*ch), **J), box("heads_b", [0, HB/2+ch/2, 0], [.008, ch-.02, 8], ST_D, repeat=lin(7, 4, 1, .66, 2*ch), **J),
                          box("side_a", [0, HB/2-ch/2, 0], [12, ch-.02, .008], ST_D, repeat=lin(1, 4, 7, 0, 2*ch, .58), **J), box("side_b", [0, HB/2+ch/2, 0], [12, ch-.02, .008], ST_D, repeat=lin(1, 4, 6, 0, 2*ch, .58), **J),
                          arch("doorway", rx, ST_D, .8, 4, mode="sub"), rect("room", -1.35, 1.35, .10, 2.62, -1.3, 1.25, ST, mode="sub")]),
             grp("warm_stones", [*[box(f"s{i}", [x, ch*(q+.5), z], [w-.05, ch-.05, .9], ST_W) for i, (x, q, z, w) in enumerate(((-1.65, 1, 2, .66), (1.65, 3, 2, .66), (-1.32, 4, 2, .66), (1.98, 0, 2, .66), (.99, 5, 2, .66), (-1.65, 5, 2, .66), (1.32, 2, -2, .66), (-1.32, 4, -2, .66), (.33, 1, -2, .66)))],
                                 *[box(f"t{i}", [s*2.3, ch*(q+.5), z], [.9, ch-.05, .53], ST_W) for i, (s, q, z) in enumerate(((1, 1, .58), (1, 4, -.87), (1, 2, -1.45), (1, 5, .58), (-1, 3, .58), (-1, 0, -.87)))], base_("skin", .006, ST_W, mode="intersect")]),
             grp("arch_ring", [arch("outer", rx+.27, ST, .9, 4), box("jamb_joints", [0, .92, 2], [4, .03, 5], ST_D, repeat=lin(1, 4, 1, 0, .46), mode="sub"), grp("radials", [box("r", [0, 0, 0], [.030, .8, 5], ST_D, repeat=rad(22, rx+.35, "z")), box("upper", [0, 2.02, 0], [8, 4, 8], ST_D, mode="intersect")], at=[0, sy, 2], mode="sub"), base_("skin", .05, ST, mode="intersect"), arch("bore", rx, ST_D, .4, 5, mode="sub")]),
             box("sill", [0, .05, dz-.05], [1.5, .10, .34], ST, bevel=.2), box("cornice", [0, HB+.05, 0], [2*tx+.16, .14, 2*tz+.16], ST_W, bevel=.2)]
    hp = .46; yt = HB+.12
    stone += [grp("parapet", [rect("outer", -tx, tx, yt, yt+hp, -tz, tz, ST), rect("inner", -tx+.22, tx-.22, yt, yt+2, -tz+.22, tz-.22, ST, mode="sub"), box("bed", [0, yt+.24, 0], [9, .006, 9], ST_D, **J), box("heads", [0, yt+.12, 0], [.006, .22, 9], ST_D, repeat=lin(9, 1, 1, .48), **J), box("heads_s", [0, yt+.12, 0], [9, .22, .006], ST_D, repeat=lin(1, 1, 8, 0, 0, .48), **J),
                              box("notch", [0, yt+hp, 0], [.20, .44, 9], ST, repeat=lin(4, 1, 1, 1.02), mode="sub"), box("notch_s", [0, yt+hp, 0], [9, .44, .20], ST, repeat=lin(1, 1, 3, 0, 0, 1.10), mode="sub")]),
              box("floor", [0, yt+.05, 0], [2*X1+.44, .12, 2*Z1+.44], ST_D)]
    # pavilion: two open tiers, the upper stands on four through pillars
    yf = yt+.11; wood, feet = [*lo["wood"], *hi["wood"]], []
    for i, (x, z, m) in enumerate(((X1, Z1, "xz"), (.56, Z1, "xz"), (X1, 0, "x"))):
        w, s = pillar(f"pillar{i}", x, z, yf+.10, yb1+.04, .115, base=.10, mirror=m); wood += w; feet += s
    stone += feet; y2 = lo["ys"](0, Z2)+.02
    pan = lambda Xh, Zh, m: [box("boards", [0, yf+.32, Zh], [2*Xh, .38, .07], W), box("rail", [0, yf+.54, Zh], [2*Xh, .08, .12], W_D), box("eyes", [0, yf+.32, Zh], [2*Xh/m*.55, .20, .09], GR, repeat=lin(m, 1, 1, 2*Xh/m), bevel=.2)]
    wood += [*both("low_rail", pan, (X1, Z1, 3), (Z1, X1, 2)), *both("beams1", beams, (X1, Z1, yb1, 3, k, lo["ys"](0, Z1)-.2), (Z1, X1, yb1, 2, k, lo["ys"](0, Z1)-.2)), *both("beams2", beams, (X2, Z2, yb2, 3, k, hi["ys"](0, Z2)-.2), (Z2, X2, yb2, 2, k, hi["ys"](0, Z2)-.2)),
             cyl("through", [X2, (yf+yb2)/2, Z2], .105, yb2-yf, W, mirror="xz"), cyl("up_pillar", [.44, (y2+yb2)/2-.1, Z2], .095, yb2-y2+.2, W, mirror="xz"), cyl("up_side", [X2, (y2+yb2)/2-.1, 0], .095, yb2-y2+.2, W, mirror="x"),
             box("up_floor", [0, y2-.08, 0], [2*X2, .10, 2*Z2], W_D),
             *both("up_wall", lambda Xh, Zh, m: [box("boards", [0, y2+.13, Zh], [2*Xh, .46, .08], W), box("rail", [0, y2+.38, Zh+.02], [2*Xh+.2, .07, .14], GR), box("panel", [0, y2+.15, Zh], [2*Xh/m*.62, .22, .11], GR_D, repeat=lin(m, 1, 1, 2*Xh/m), bevel=.2)], (X2, Z2, 3), (Z2, X2, 2)),
             box("core", [0, (yf+yb1)/2+.25, 0], [1.25, yb1-yf+.6, .95], W_D), *both("core_lattice", lambda a, b, m: [box("green", [0, yf+.95, b], [a*1.7, 1.0, .05], GR), box("bar", [0, yf+.95, b+.01], [.05, 1.0, .07], W, repeat=lin(m, 1, 1, a*1.7/m))], (.625, .475, 6), (.475, .625, 5))]
    # door leaves in the arch
    z = dz-.36; lw = rx-.006
    def leaf(s):
        x0, x1 = sorted((s*.006, s*lw)); cl = lambda c: arch("arch", rx-.008, c, z-1, z+1, mode="intersect")
        wd = [grp("Leaf", [rect("boards", x0, x1, .11, 2.5, z-.04, z+.04, W), box("joints", [s*lw/2, 1, z], [.006, 4, 1], W_D, repeat=lin(3, 1, 1, .17), **J), cl(W)])]
        mt = [grp("Iron", [box("strap", [s*lw/2, 1.10, z+.05], [lw-.04, .09, .035], IR, repeat=lin(1, 3, 1, 0, .64)), ball("studs", [s*lw/2, 1.10, z+.07], [.065, .065, .045], "#5f6367", repeat=lin(3, 3, 1, .20, .64)), cl(IR)]), cyl("pull", [s*.10, 1.18, z+.07], .062, .03, "#5f6367", axis="z", round=.3)]
        return wd, mt
    (wl, ml), (wr, mr) = leaf(-1), leaf(1); iron = {"material": "iron", "hollow": True}
    about = ("Mass: a battered granite block with an arched door and a bare room behind it, a parapet, an open pillared tier, a skirt roof, a second smaller tier and a hip-and-gable roof; slopes are ellipsoid shells whose corners lift. Cut: doorway, room, parapet notches. "
             "Repeats: tile rolls, eave discs, rafters, brackets, panels, courses. Joints: stone courses, arch stones and door boards are seams. Symmetry: x and z, but for the door. Added: white ridges with tile caps, warm stones, straps and studs. The two leaves swing on the door jambs.")
    return about, tags("watchtower", ["fortress tower", "guard tower", "korean watchtower", "lookout tower", "castle tower", "fort"], "ground", {"Stone": {"material": "granite"}, "Wood": PINE, "Tile": ROOFT, "Plaster": SH, "Wood_left": PINE, "Metal_left": iron, "Wood_right": PINE, "Metal_right": iron}, setting=["castle", "town"],
                       parts={f"{q}_leaf": {"layers": [f"Wood_{q}", f"Metal_{q}"], "joint": "hinge", "pivot": R([s*rx*TS, 0, z*TS]), "axis": [0, 1, 0]} for q, s in (("left", -1), ("right", 1))}), \
        [L(n, [grp("Tower", x, size=TS)], r_, m_) for n, x, r_, m_ in (("Stone", stone, .9, 0), ("Wood", wood, .7, 0), ("Tile", tiles(lo, hi), .7, 0), ("Plaster", [*lo["plaster"], *hi["plaster"]], .9, 0), ("Wood_left", wl, .7, 0), ("Metal_left", ml, .5, 1), ("Wood_right", wr, .7, 0), ("Metal_right", mr, .5, 1))]


# ================================================================ L-shaped house. K = where the ridges cross = origin; wing Q runs to +x, wing P to +z, the yard is +x +z
def house_hanok_l():
    B, H, YE, LF = 2.12, 1.62, 2.98, .34; q, b, r = 1.36, 1.26, .62; QX, PZ = (1.36, 2.95, 4.55), (1.36, 3.35, 5.30); F, YF = .30, .66; wc = ("#8a5534", "#9c673d", "#6b4329")
    tile, wood, stone, plaster, paper = [], [], [], [], []
    def wing(nm, far, turn, sgn):
        A = (far+B)/2; cx = (far-B)/2; Xg = A-1.12; rf = hipped(nm, A, B, H, YE, LF, .235, Xg=Xg, ridge=T_L, k=.72, ends="plus", boards=False, x0=-cx, wood=wc, gable="#8f4a30")
        half = lambda c, o=0.: box("diagonal", R([sgn*(20+o)/R2, 0, -sgn*(20+o)/R2]), [40, 60, 40], c, rotate=[0, 45, 0], mode="intersect")
        put = lambda n, kids, o, c: grp(n, [grp("w", [grp("c", kids, at=[cx, 0, 0])], rotate=[0, turn, 0]), half(c, o)])
        tile.extend([put(nm+"_shell", rf["shell"], 0, T_D), put(nm+"_rolls", rf["rolls"], .085, T1), grp(nm+"_ridges", [grp("c", rf["tile"], at=[cx, 0, 0])], rotate=[0, turn, 0])]); wood.append(put(nm+"_under", rf["wood"], 0, wc[0]))
        return lambda x, z: rf["ys"](x-cx, z)
    yq = wing("wing_q", QX[2]+.78, 0, 1); yp = wing("wing_p", PZ[2]+.78, -90, -1)
    hy = lambda t: max(yq(-t, t), yp(-t, t)); hp = [(0, hy(t)+.05, t*R2) for t in np.linspace(0, B, 7)]; y, z = hp[-1][1:]; kk = .72
    tile += [grp("outer_hip", [band("w", up_(hp, .05*kk), .19*kk, .17*kk, T_L), spl("cap", [(*p, .085*kk) for p in up_(hp, .215*kk)], T1), cyl("end", [0, y+.06*kk, z+.02], .165*kk, .12, T1, axis="z", round=.15), box("horn", [0, y+.31*kk, z-.03], [.15*kk, .26*kk, .19*kk], T1, rotate=[24, 0, 0], round=.2)], rotate=[0, -135, 0]),
             ball("crossing", [0, yq(0, 0)+.20, 0], [.34, .40, .34], T_L), spl("valley", [(t, (yq(t, t)+yp(t, t))/2-.078, t, .085) for t in np.linspace(.12, B-.10, 6)], T_L)]
    yt = min(yq(QX[1], q), yp(PZ[1], q))-.27
    # bodies: rooms behind the veranda, end rooms flush with the pillars
    rooms = [(-b, QX[2], -b, r), (QX[1], QX[2], -b, q), (-b, r, -b, PZ[2]), (-b, q, PZ[1], PZ[2])]
    body = [rect(f"body{i}", a, c, YF-.12, yt, d, f, CRM) for i, (a, c, d, f) in enumerate(rooms)]+[rect(f"room{i}", a+.13, c-.13, YF, yt+1, d+.13, f-.13, CRM, mode="sub") for i, (a, c, d, f) in enumerate(rooms)]
    stone += [rect(f"footing{i}", a+.03, c-.03, F-.05, YF-.10, d+.03, f-.03, "#8f897d") for i, (a, c, d, f) in enumerate(rooms)]
    wood += [rect(f"floor{i}", a+.10, c-.10, YF-.13, YF+.02, d+.10, f-.10, "#9a6440") for i, (a, c, d, f) in enumerate(rooms) if i in (0, 2)]
    m = .56; plin = [(-b-m, QX[2]+m, -b-m, q+m-.05), (-b-m, q+m-.05, -b-m, PZ[2]+m)]
    stone += [grp("terrace", [*[rect(f"slab{i}", a, c, 0, F, d, f, ST, bevel=.04) for i, (a, c, d, f) in enumerate(plin)], box("jx", [1.65, .1, 1], [.012, .6, 14], ST_D, repeat=lin(6, 1, 1, 1.12), **J), box("jz", [1, .1, 2.15], [14, .6, .012], ST_D, repeat=lin(1, 1, 7, 0, 0, 1.12), **J),
                             grp("border", [rect(f"b{i}", a+.34, c-.34, .1, 1, d+.34, f-.34, ST_D) for i, (a, c, d, f) in enumerate(plin)], **J)]),
              grp("steps", [rect("low", q, q+m+.50, 0, .16, q, q+m+.50, ST, bevel=.1), rect("stone", 1.62, 2.02, F-.02, F+.17, 2.0, 2.75, ST_W, bevel=.15), rect("stone2", 1.72, 2.46, F-.02, F+.17, 1.55, 1.86, ST_W, bevel=.15)])]
    # timber frame
    pw = .19; posts = [(q, q), (QX[1], q), (QX[2], q), (QX[2], -b), (QX[1], -b), (q, -b), (-b, -b), (-b, q), (-b, PZ[1]), (-b, PZ[2]), (q, PZ[2]), (q, PZ[1])]
    wood += [rect(f"post{i}", x-pw/2, x+pw/2, F+.08, yt+.02, z_-pw/2, z_+pw/2, HW, bevel=.06) for i, (x, z_) in enumerate(posts)]
    stone += [grp("pads", [lathe(f"pad{i}", [x, 0, z_], [[.20, F-.02], [.20, F+.05], [.155, F+.12]], ST_W) for i, (x, z_) in enumerate(posts)])]
    t = .075; lines = [(-b, QX[2], -b, -b, 1), (QX[2], QX[2], -b, q, 1), (-b, -b, -b, PZ[2], 1), (-b, q, PZ[2], PZ[2], 1), (QX[1], QX[2], q, q, 1), (q, q, PZ[1], PZ[2], 1), (q, QX[1], q, q, 0), (q, q, q, PZ[1], 0)]
    for i, (a, c, d, f, full) in enumerate(lines):
        rail = lambda n, y_, h, w_: rect(f"{n}{i}", a-w_, c+w_, y_-h/2, y_+h/2, d-w_, f+w_, HW)
        wood += [rail("plate", yt-.07, .19, t+.01)]+([rail("sill", YF, .15, t), rail("girt", 1.36, .085, t-.004)] if full else [])
    yl = YF+1.95                                             # lintel line over the doors
    wood += [rect("lintel_q", r, QX[1], yl, yl+.12, r-.07, r+.04, HW), rect("lintel_p", r-.07, r+.04, yl, yl+.12, r, PZ[1], HW), rect("head_q", r, QX[1], yt-.16, yt, r-.07, r+.045, HW), rect("head_p", r-.07, r+.045, yt-.16, yt, r, PZ[1], HW)]
    # veranda, one deck round the inner corner
    wood += [grp("veranda", [rect("deck_q", r-.05, QX[1]-.10, YF-.09, YF, r-.05, q+.10, "#9a6440"), rect("deck_p", r-.05, q+.10, YF-.09, YF, r-.05, PZ[1]-.10, "#9a6440"), box("bj", [2.14, YF, q-.2], [.006, .1, 1.0], HW_D, repeat=lin(5, 1, 1, .27), **J), box("bk", [q-.2, YF, 2.41], [1.0, .1, .006], HW_D, repeat=lin(1, 1, 7, 0, 0, .26), **J)]),
             rect("fascia_q", q, QX[1], YF-.24, YF-.07, q-.05, q+.07, HW), rect("fascia_p", q-.05, q+.07, YF-.24, YF-.07, q, PZ[1], HW)]
    # windows (fixed) and doors (own layers)
    def window(nm, at, turn, w, h, nx, ny):
        g, s = lattice(nm, w, h, .0, nx, ny, HW, HW_D, fr=.08, d=.13); s["size"][2] = .20; s["at"][2] = -.085; wood.append(place(nm, g, at, turn)); paper.append(place(nm+"_paper", s, at, turn))
    ym = 1.45; window("win_q", [(QX[1]+QX[2])/2, ym, q+.05], 0, 1.05, .80, 5, 3); window("win_p", [q+.05, ym, (PZ[1]+PZ[2])/2], 90, 1.30, .80, 6, 3)
    window("win_qe", [QX[2]+.05, ym, .05], 90, 1.0, .66, 5, 2); window("win_pe", [.05, ym, PZ[2]+.05], 0, 1.0, .66, 5, 2)
    window("win_qb", [2.9-.8, ym, -b-.05], 180, .90, .60, 4, 2)
    layers, mats, parts = [], {}, {}; dw = .66; dh = yl-YF-.01
    for nm, at, turn, fx in (("hall", [1.80, YF, r], 0, lambda x: [1.80+x, 0, r]), ("room", [r, YF, 2.05], 90, lambda x: [r, 0, 2.05-x])):
        body.append(place(nm+"_opening", [rect("cut", -dw, dw, .0, dh+.01, -.4, .3, CRM)], at, turn, mode="sub")); wood.append(place(nm+"_jambs", [box("jamb", [dw+.045, dh/2, -.01], [.09, dh, .13], HW, mirror="x")], at, turn))
        for sd, s in (("left", -1), ("right", 1)):
            g, sh = lattice("leaf", dw-.008, dh-.01, .0, 4, 6, "#8f5a36", HW_D, fr=.065, d=.07, panel=.42, c2="#9c673d"); o = R([at[0]+(s*dw/2 if not turn else 0), at[1], at[2]-(s*dw/2 if turn else 0)]); u = f"{nm}_{sd}"
            layers += [L(f"Wood_{u}", [place("Leaf", g, o, turn)], .7), L(f"Paper_{u}", [place("Sheet", sh, o, turn)], .95)]; mats.update({f"Wood_{u}": {"material": "pine"}, f"Paper_{u}": {"material": "paper"}})
            parts[u] = {"layers": [f"Wood_{u}", f"Paper_{u}"], "joint": "hinge", "pivot": fx(s*dw), "axis": [0, 1, 0]}
    plaster = [grp("walls", body)]; mv = R([-(QX[2]+.78-B)/2, 0, -(PZ[2]+.78-B)/2]); GS = .905; sh_ = lambda x: [grp("Scale", [grp("House", x, at=mv)], size=GS)]
    for p in parts.values(): p["pivot"] = R([(c+d)*GS for c, d in zip(p["pivot"], mv)])
    for l in layers: l["shapes"] = sh_(l["shapes"])
    about = ("Mass: two wings at a right angle, white rooms in a timber frame on an L-shaped granite terrace. The roof of each wing is a pair of ellipsoid shells with a hip-and-gable end; one diagonal plane cuts both wings, which gives the hip outside and a clean valley with its gutter over the yard. Cut: rooms, door openings. "
             "Repeats: tile rolls, eave discs, rafters, lattice bars. Joints: terrace stones, floor boards. Not symmetric. Added: veranda round the inner corner, lattice windows, tile ridges with horned ends, stepping stones. Two pairs of lattice doors have their own layers; the rooms are bare.")
    return about, tags("house", ["hanok", "korean house", "l-shaped house", "courtyard house", "farmhouse", "traditional house"], "ground", {"Stone": {"material": "granite"}, "Wood": {"material": "pine"}, "Plaster": {"material": "plaster"}, "Tile": ROOFT, "Paper": {"material": "paper"}, **mats}, setting=["home", "town"], parts=parts), \
        [L("Stone", sh_(stone), .9), L("Wood", sh_(wood), .75), L("Plaster", sh_(plaster), .9), L("Tile", sh_(tile), .7), L("Paper", sh_(paper), .95), *layers]


# ================================================================ throne hall
def hall_throne():
    e = 1.6; X1, Z1, X2, Z2 = 4.1, 2.5, 3.45, 1.85; Y0 = 1.34
    lo = hipped("lower", 5.55, 3.95, 2.35, 4.20, .50, .27, zi=Z2-.05, k=.95, guard=4, boards=False); hi = hipped("upper", 4.95, 3.35, 2.35, 6.42, .52, .27, Xg=3.70, k=1.0, guard=4, boards=False)
    k = .95; yb1, yb2 = beam_y(lo["ys"], Z1, k), beam_y(hi["ys"], Z2, k); s = 2*X1/5; dw, dh = .66, 2.30
    # terrace: two steps with balustrades, a stair with a carved ramp between its flights
    XA, ZA, HA, XB, ZB, HB = 6.35, 4.75, .60, 5.10, 3.50, 1.20; J2 = dict(mode="seam", blend=.03); sw = 1.25
    step = lambda n, X, Z, y0, y1: grp(n, [rect("body", -X, X, y0, y1, -Z, Z, ST), rect("neck", -X-1, X+1, y1-.22, y1-.17, -Z-1, Z+1, ST_D, mode="seam", blend=.03), box("jx", [0, y1-.4, 0], [.012, .36, 20], ST_D, repeat=lin(11, 1, 1, 2*X/11), **J2), box("jz", [0, y1-.4, 0], [20, .36, .012], ST_D, repeat=lin(1, 1, 8, 0, 0, 2*Z/8), **J2), rect("paving", -X+.35, X-.35, y1-.1, y1+1, -Z+.35, Z-.35, ST_D, **J2)])
    stone = [step("terrace_low", XA, ZA, 0, HA), step("terrace_high", XB, ZB, HA-.1, HB), rect("stylobate", -X1-.32, X1+.32, HB-.05, Y0, -Z1-.32, Z1+.32, ST_W, bevel=.12)]
    def rail(n, x0, x1, z, y, m):
        c = (x0+x1)/2; l = x1-x0; p = l/m
        return [box("hand", [c, y+.47, z], [l, .10, .13], ST, bevel=.3), box("foot", [c, y+.07, z], [l, .16, .16], ST), box("post", [c, y+.30, z], [.17, .62, .17], ST, repeat=lin(m+1, 1, 1, p)), ball("bud", [c, y+.66, z], [.19, .22, .19], ST_W, repeat=lin(m+1, 1, 1, p)), box("baluster", [c, y+.28, z], [.16, .34, .10], ST, repeat=lin(m, 1, 1, p), bevel=.3)]
    for nm, X, Z, y, m1, m2, m3 in (("a", XA-.13, ZA-.13, HA, 4, 9, 7), ("b", XB-.13, ZB-.13, HB, 3, 7, 5)):
        stone += [grp("rail_f"+nm, rail("f", sw+.12, X, Z, y, m1), mirror="x"), grp("rail_b"+nm, rail("b", -X, X, -Z, y, m2)), grp("rail_s"+nm, [grp("t", rail("s", -Z, Z, X, y, m3), rotate=[0, 90, 0])], mirror="x")]
    for nm, Z, y0, h in (("a", ZA, 0, HA), ("b", ZB, HA, HB-HA)):
        run = .30; stone += [*[rect(f"step_{nm}{i}", -sw, sw, y0-.05 if i else y0, y0+h*(i+1)/4, Z-.1, Z+run*(3-i), ST, bevel=.05) for i in range(3)],
                             grp("cheek_"+nm, [rect("c", sw-.02, sw+.24, y0, y0+h+.10, Z-.1, Z+run*3+.12, ST), box("slope", [sw, y0+h+.52, Z+run*3+.02], [1, 1, 2.6], ST, rotate=[round(math.degrees(math.atan2(h-.05, run*3)), 1), 0, 0], mode="sub")], mirror="x"),
                             grp("ramp_"+nm, [box("slab", [0, y0+h/2-.02, Z+run*1.5], [.86, .22, math.hypot(h, run*3)+.02], ST_W), box("field", [0, y0+h/2+.09, Z+run*1.5], [.60, .06, .8], ST_D, mode="sub")] [:1], at=[0, 0, 0]),]
    # tilt the ramps: slab in its own turned group, with a sunk field and a boss
    stone = [x for x in stone if not x["name"].startswith("ramp_")]
    for nm, Z, y0, h in (("a", ZA, 0, HA), ("b", ZB, HA, HB-HA)):
        a = math.degrees(math.atan2(h, .90)); stone.append(grp("ramp_"+nm, [box("slab", [0, 0, 0], [.90, .20, math.hypot(h, .90)], ST_W), box("field", [0, .10, 0], [.66, .07, .80], ST_D, mode="sub"), cyl("boss", [0, .075, 0], .21, .07, ST_W, round=.3), cyl("boss_ring", [0, .1, 0], .13, .2, ST_D, **J)], at=[0, y0+h/2+.03, Z+.45], rotate=[round(a, 1), 0, 0]))
    # hall: a hollow red box, pillars, lattice screens in every bay, the middle one open
    yt1 = lo["ys"](0, Z1)-.24; door = lambda c: rect("door", -dw, dw, Y0-.1, Y0+dh, Z1-1, Z1+1, c, mode="sub")
    walls = grp("walls", [rect("body", -X1, X1, Y0-.02, yb1+.5, -Z1+.02, Z1-.02, W), rect("room", -X1+.2, X1-.2, Y0+.03, yb1+.35, -Z1+.2, Z1-.2, "#2c1512", mode="sub"), door(W)])
    wood = [*lo["wood"], *hi["wood"], walls]; feet = []
    for i, (x, z, m) in enumerate(((X1, Z1, "xz"), (1.5*s, Z1, "xz"), (.5*s, Z1, "xz"), (X1, Z1/3, "xz"))):
        w, f = pillar(f"pillar{i}", x, z, Y0+.10, yb1+.05, .16, base=.12, mirror=m); wood += w; feet += f
    stone += feet; hs = yb1-Y0-.95
    def screens(xs, Zh, bw, mir):          # one bay: four green leaves over a low panel, a transom above
        k_ = lambda c: [box("frame", [c, Y0+.10+hs/2, Zh], [bw, hs, .10], W), box("leaves", [c, Y0+.10+hs*.60, Zh], [bw/4*.80, hs*.68, .13], GR, repeat=lin(4, 1, 1, bw/4)), box("bars", [c, Y0+.10+hs*.60, Zh], [.030, hs*.68, .165], "#8fb09a", repeat=lin(8, 1, 1, bw/8)), box("cross", [c, Y0+.10+hs*.60, Zh], [bw-.06, .032, .155], "#8fb09a", repeat=lin(1, 5, 1, 0, hs*.12)), box("panel", [c, Y0+.10+hs*.13, Zh], [bw/4*.74, hs*.15, .14], GR, repeat=lin(4, 1, 1, bw/4), bevel=.2)]
        return [grp("bay", [x_ for c in xs for x_ in k_(c)], **({"mirror": mir} if mir else {}))]
    bw = s-.36; rails_ = lambda Xh, Zh, m, bw_: [box("head", [0, Y0+.18+hs, Zh], [2*Xh, .13, .16], W_D), box("transom", [0, Y0+.43+hs, Zh], [bw_, .30, .10], CRM, repeat=lin(m, 1, 1, 2*Xh/m)), box("tbar", [0, Y0+.43+hs, Zh], [.05, .34, .13], GR, repeat=lin(m*5, 1, 1, 2*Xh/m/5)), box("rail2", [0, Y0+.66+hs, Zh], [2*Xh, .10, .15], GR)]
    wood += [grp("front_screens", screens((s, 2*s), Z1, bw, "x")), grp("back_screens", [grp("t", screens((s, 2*s), Z1, bw, "x")+screens((0,), Z1, bw, None), rotate=[0, 180, 0])]), grp("side_screens", [grp("t", screens((2*Z1/3,), X1, 2*Z1/3-.36, "x")+screens((0,), X1, 2*Z1/3-.36, None), rotate=[0, 90, 0])], mirror="x"),
             *both("rails", rails_, (X1, Z1, 5, s-.34), (Z1, X1, 3, 2*Z1/3-.34)), box("door_jamb", [dw+.07, Y0+dh/2, Z1], [.14, dh, .22], W_D, mirror="x"), box("door_head", [0, Y0+dh+.03, Z1], [2*dw+.28, .10, .22], W_D),
             *both("beams1", beams, (X1, Z1, yb1, 5, k, yt1), (Z1, X1, yb1, 3, k, yt1)), *both("beams2", beams, (X2, Z2, yb2, 5, k, hi["ys"](0, Z2)-.24), (Z2, X2, yb2, 3, k, hi["ys"](0, Z2)-.24))]
    y2 = lo["ys"](0, Z2)-.2; hu = yb2-y2
    wood += [rect("upper_body", -X2, X2, y2, yb2+.55, -Z2, Z2, W), *both("upper", lambda Xh, Zh, m: [box("sill", [0, y2+.32, Zh], [2*Xh+.1, .12, .18], GR), box("win", [0, (y2+.38+yb2-.12)/2, Zh], [2*Xh/m-.30, yb2-y2-.50, .07], CRM, repeat=lin(m, 1, 1, 2*Xh/m)), box("wbar", [0, (y2+.38+yb2-.12)/2, Zh], [.045, yb2-y2-.50, .11], GR_D, repeat=lin(m*6, 1, 1, 2*Xh/m/6)), cyl("post", [0, (y2+yb2)/2, Zh], .12, hu, W, repeat=lin(m+1, 1, 1, 2*Xh/m))], (X2, Z2, 5), (Z2, X2, 3)),
             grp("name_board", [box("frame", [0, 0, 0], [1.10, .66, .10], W_D, bevel=.3), box("board", [0, 0, .04], [.86, .44, .08], YL)], at=[0, yb2+.16, Z2+.78], rotate=[14, 0, 0]), box("board_arm", [.36, yb2+.16, Z2+.42], [.08, .10, .74], W_D, mirror="x")]
    layers, mats, parts = [], {}, {}; pz = Z1+.19; ang = 163
    for sd, sg in (("left", -1), ("right", 1)):
        g, sh = lattice("leaf", dw-.02, dh-.08, .0, 4, 7, W, W_D, fr=.07, d=.08, panel=.48, c2=GR); u = lambda q_: [grp("Open", [grp("t", [q_], at=[-sg*dw/2, 0, 0])], at=R([sg*dw, Y0+.03, pz]), rotate=[0, -sg*-ang if sg < 0 else ang, 0] if 0 else [0, sg*ang, 0])]
        layers += [L(f"Wood_{sd}", u(g), .7), L(f"Paper_{sd}", u(sh), .95)]; mats.update({f"Wood_{sd}": PINE, f"Paper_{sd}": {"material": "paper"}}); parts[f"{sd}_leaf"] = {"layers": [f"Wood_{sd}", f"Paper_{sd}"], "joint": "hinge", "pivot": R([sg*dw*.80, 0, (pz-.35)*.80]), "axis": [0, 1, 0]}
    GS = .80; mv = lambda x: [grp("Scale", [grp("Hall", x, at=[0, 0, -.35])], size=GS)]
    for l in layers: l["shapes"] = mv(l["shapes"])
    about = ("Mass: a two-step granite terrace, a hollow red hall of five by three bays, a skirt roof, an upper storey and a hip-and-gable roof; slopes are ellipsoid shells whose corners lift. Cut: the room, the doorway, sunk fields in the ramps. Repeats: tile rolls, eave discs, rafters, brackets, lattice screens, balusters, steps. "
             "Joints: terrace blocks and paving are seams. Symmetry: x, mostly z. Added: white ridges with tile caps, small guardians on the hips, horned ridge ends, blank name board, bud-topped balustrades. The two leaves of the middle bay stand open; the hall is bare.")
    return about, tags("palace", ["throne hall", "korean palace", "royal hall", "temple", "great hall", "geunjeongjeon"], "ground", {"Stone": {"material": "granite"}, "Wood": {**PINE, "hollow": True}, "Tile": ROOFT, "Plaster": SH, **mats}, setting=["palace"], parts=parts), \
        [L("Stone", mv(stone), .9), L("Wood", mv(wood), .7), L("Tile", mv(tiles(lo, hi)), .7), L("Plaster", mv([*lo["plaster"], *hi["plaster"]]), .9), *layers]


# ================================================================ dragon plaque, modelled 4 x, field plane at z 0, rim front at z .15
def tile_ridge_dragon():
    C, G, D, E = "#666b70", "#34383c", "#7d8388", "#8b9196"; sc = .25; zb, zr = -.20, .15
    def outline(n, i, z0, z1, c, **k):
        z, d = (z0+z1)/2, z1-z0; cy = lambda nn, x, y, r, **q: cyl(nn, [x, y, z], r, d, c, axis="z", **q)
        return grp(n, [cy("lobe", 0, 1.06, .74-i), cy("shoulder", .742, .827, .36-i, mirror="x"), rect("mid", -.74, .74, 0, .90, z0, z1, c), rect("low", -1.102+i, 1.102-i, 0, .827, z0, z1, c), cyl("foot", [0, -1.777, z], 2.09+i, d+.2, c, axis="z", mode="sub")], **k)
    plate = grp("Plaque", [outline("slab", 0, zb, zr, C), grp("joints", [box("r", [0, 0, 0], [.010, 3, 3], G)], at=[0, 1.06, 0], rotate=[0, 0, 32], mode="seam", blend=.012), grp("joints2", [box("r", [0, 0, 0], [.010, 3, 3], G)], at=[0, 1.06, 0], rotate=[0, 0, -32], mode="seam", blend=.012),
                            outline("line", .045, zr-.02, zr+.2, G, mode="seam", blend=.012), outline("field", .150, 0, .6, G, mode="sub"), outline("lip", .115, .105, .6, C, mode="sub"), outline("back", .22, -1, -.13, G, mode="sub")])
    # body: one long tapering coil
    path = [(.02, 1.10, .125), (-.05, .93, .150), (-.055, .76, .162), (.09, .640, .160), (.28, .650, .155), (.42, .775, .146), (.545, .885, .132), (.70, .875, .116), (.800, .740, .098), (.775, .580, .078), (.655, .500, .058), (.560, .555, .042), (.590, .640, .022)]
    zc = lambda r: .030; body = spl("body", [(x, y, zc(r), r) for x, y, r in path], C); cv = np.array(curve(body["points"])); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :2], axis=0), axis=1))]; LN = seg[-1]
    def at(t): p = np.array([np.interp(t, seg, cv[:, j]) for j in range(4)]); q = np.array([np.interp(t+.01, seg, cv[:, j])-np.interp(t-.01, seg, cv[:, j]) for j in range(2)]); return p, q/np.linalg.norm(q)
    scales, spines, belly = [], [], []; t = .15; i = 0
    while t < LN-.22:
        p, d = at(t); rr = p[3]; n = np.array([d[1], -d[0]])               # n: the outer side (back) of the first bend
        for a in ((-8, 32, 72) if i % 2 else (12, 52)):
            nn = np.array([-n[0]*sn(a), -n[1]*sn(a), cs(a)]); q = p[:3]+nn*rr; scales.append(ball(f"scale{len(scales)}", R(q), R([rr*.74, rr*.84, rr*.20]), D, rotate=frame(nn, (-d[0], -d[1], 0), 9)))
        nn = np.array([n[0]*sn(42), n[1]*sn(42), cs(42)]); belly.append(ball(f"belly{i}", R(p[:3]+nn*rr*.96), R([rr*.80, rr*.62, rr*.18]), E, rotate=frame(nn, (-d[0], -d[1], 0), 9)))
        if i % 2 == 0:
            o = -n; a0 = p[:2]+o*rr*.92; a1 = a0+o*rr*.42-d*(-.02); a2 = a0+o*rr*.62+d*rr*.55; spines.append(spl(f"spine{i}", [(*a0, .03, rr*.30), (*a1, .03, rr*.20), (*a2, .03, .010)], E))
        t += rr*.54; i += 1
    B_ = lambda n, pts, c=C, b=0, **k: spl(n, pts, c, b, **k)
    # head in profile, looking left
    skull = [ball("cranium", [-.115, 1.185, .06], [.36, .31, .30], C), B_("snout", [(-.18, 1.155, .06, .120), (-.33, 1.130, .07, .092), (-.46, 1.140, .07, .080)], C, .04), ball("nose", [-.505, 1.180, .075], [.155, .135, .17], C, blend=.025), ball("cheek", [-.075, 1.06, .085], [.24, .24, .22], C, blend=.04),
             B_("jaw", [(-.09, 1.00, .07, .085), (-.24, .930, .07, .062), (-.37, .915, .07, .052), (-.455, .945, .07, .046)], C, .03)]
    head = [*skull, B_("mouth", [(-.62, 1.035, .20, .050), (-.42, 1.018, .20, .060), (-.26, 1.020, .20, .045), (-.17, 1.050, .20, .022)], G, .008, mode="sub"),
            ball("nostril", [-.530, 1.195, .160], [.055, .042, .06], G, mode="sub", blend=.006), ball("socket", [-.195, 1.215, .205], [.155, .115, .10], G, mode="sub", blend=.008)]
    face = [ball("eyeball", [-.195, 1.212, .165], [.100, .092, .10], E), cyl("pupil", [-.200, 1.212, .213], .020, .03, G, axis="z"), B_("lid", [(-.275, 1.190, .185, .014), (-.215, 1.160, .205, .018), (-.135, 1.172, .195, .014)], D),
            B_("brow", [(-.305, 1.235, .165, .022), (-.225, 1.290, .190, .038), (-.130, 1.290, .180, .040), (-.050, 1.240, .150, .020)], D), *[ball(f"brow_tuft{j}", [x, y, .165], [.075, .065, .08], D) for j, (x, y) in enumerate(((-.255, 1.322), (-.180, 1.345), (-.105, 1.335)))],
            B_("lip_up", [(-.560, 1.105, .10, .020), (-.44, 1.070, .150, .026), (-.30, 1.066, .160, .026), (-.175, 1.095, .165, .022), (-.125, 1.040, .165, .022), (-.18, .985, .150, .018)], D), B_("lip_low", [(-.475, .985, .10, .018), (-.36, .955, .125, .022), (-.235, .975, .135, .020)], D),
            *[B_(f"fang{j}", [(x, y, .115, r), (x-.004, y+s*l*.6, .122, r*.7), (x-.012, y+s*l, .118, .010)], E) for j, (x, y, r, l, s) in enumerate(((-.475, 1.075, .028, .115, -1), (-.345, 1.055, .022, .065, -1), (-.270, 1.055, .020, .055, -1), (-.425, .960, .026, .105, 1), (-.305, .965, .018, .055, 1)))],
            *[ball(f"bridge{j}", [-.335-.062*j, 1.235-.010*j, .100], [.070, .055, .10], D) for j in range(3)], B_("tongue", [(-.24, 1.005, .11, .024), (-.40, 1.010, .125, .024), (-.53, 1.000, .125, .018), (-.60, 1.040, .115, .010)], E)]
    horn = [B_("horn", [(-.055, 1.300, .08, .046), (.045, 1.400, .085, .040), (.175, 1.462, .085, .032), (.300, 1.468, .08, .022), (.375, 1.435, .07, .010)], E), B_("tine", [(.075, 1.415, .085, .030), (.085, 1.505, .085, .022), (.140, 1.565, .075, .010)], E), B_("horn_far", [(.03, 1.270, .05, .040), (.150, 1.345, .05, .034), (.300, 1.350, .05, .024), (.420, 1.290, .05, .010)], D),
            grp("ear", [B_("e", [(0, 0, 0, .030), (.075, .030, 0, .046), (.165, .020, 0, .010)], C), B_("cup", [(.03, .012, .045, .016), (.080, .032, .048, .022), (.130, .024, .03, .010)], G, mode="sub")], at=[-.015, 1.205, .150], rotate=[0, 0, 12])]
    lock = lambda n, a, m, b, c, r: [B_(n, [(*a, .10, r), (*m, .105, r*1.05), (*b, .09, r*.70), (*c, .07, .010)], D), B_(n+"_line", [(a[0], a[1], .10+r, .010), (m[0], m[1], .105+r*1.05, .011), (b[0], b[1], .09+r*.7, .010)], G, mode="sub")]
    mane = [*lock("mane0", (.03, 1.165), (.19, 1.215), (.34, 1.185), (.455, 1.215), .042), *lock("mane1", (.02, 1.095), (.18, 1.115), (.31, 1.065), (.425, 1.095), .044), *lock("mane2", (.00, 1.025), (.14, 1.020), (.245, .955), (.345, .965), .042), *lock("mane3", (-.03, .965), (.08, .930), (.155, .855), (.245, .845), .036)]
    beard = [B_(f"beard{j}", [(x, y, .07, .034), (x-.018, y-.075, .07, .028), (x+dx, y-.150, .06, .010)], D) for j, (x, y, dx) in enumerate(((-.375, .895, -.065), (-.300, .890, -.045), (-.225, .905, -.020)))]
    whisk = [B_("whisker", [(-.515, 1.120, .14, .026), (-.620, 1.085, .11, .024), (-.690, .985, .07, .022), (-.660, .885, .06, .020), (-.730, .800, .06, .018), (-.830, .815, .05, .015), (-.850, .885, .05, .010)], E), B_("whisker_up", [(-.500, 1.235, .13, .022), (-.520, 1.310, .09, .021), (-.440, 1.385, .06, .019), (-.340, 1.375, .06, .016), (-.330, 1.420, .06, .010)], E)]
    # legs with four claws; the front one reaches for the pearl
    def leg(n, pts, claws, r0=.062):
        m = len(pts); return [B_(n, [(*p, .10, r) for p, r in zip(pts, (r0*1.5, r0*1.05, r0*.80, r0*.95))], C, .02), *[B_(f"{n}_claw{j}", [(*pts[-1], .10, .034), (*a, .125, .030), (*b, .085, .010)], E) for j, (a, b) in enumerate(claws)]]
    legs = [*leg("fore", [(-.115, .800), (-.275, .705), (-.400, .640), (-.505, .655)], [((-.575, .725), (-.655, .725)), ((-.600, .670), (-.690, .640)), ((-.580, .610), (-.655, .560)), ((-.500, .580), (-.535, .505))]), *leg("hind", [(.470, .830), (.385, .965), (.470, 1.055), (.540, 1.075)], [((.555, 1.155), (.520, 1.225)), ((.615, 1.135), (.650, 1.195)), ((.625, 1.075), (.705, 1.080)), ((.590, 1.015), (.660, .985))], .050)]
    pearl = [ball("pearl", [-.775, .655, .06], [.150]*3, E), cyl("pearl_ring", [-.775, .655, .06], .046, 1, G, axis="z", mode="seam", blend=.008)]
    cloud = lambda n, x, y, r, hand, st, tail: [curl(n, [x, y, .035], [0, 0, 0], r, .11, C, G, turns=1.5, w=.016, start=st, hand=hand), B_(n+"_tail", [(*tail[0], .02, r*.55), (*tail[1], .02, r*.42), (*tail[2], .015, .010)], C)]
    clouds = [*cloud("cloud0", -.800, .420, .098, 1, 200, ((-.76, .345), (-.60, .375), (-.42, .445))), *cloud("cloud1", -.640, .465, .072, -1, 0, ((-.62, .42), (-.52, .43), (-.40, .50))), *cloud("cloud2", -.855, .550, .055, 1, 90, ((-.86, .50), (-.87, .44), (-.88, .36))), *cloud("cloud3", .885, .455, .066, -1, 0, ((.90, .40), (.86, .335), (.74, .355))), *cloud("cloud4", .350, .505, .052, 1, 180, ((.38, .465), (.48, .455), (.57, .425))), *cloud("cloud5", .820, .945, .052, 1, 0, ((.80, .92), (.74, .985), (.69, 1.02)))]
    tuft = [B_(f"tuft{j}", [(.590, .630, .04, .030), (*a, .05, .028), (*b, .04, .010)], E) for j, (a, b) in enumerate((((.600, .700), (.560, .755)), ((.650, .685), (.680, .735)), ((.640, .640), (.705, .650))))]
    drg = grp("Dragon", [grp("coil", [body]), *spines, *belly, *scales, *tuft, *clouds, *pearl[:0], grp("pearl", pearl), *legs, *mane, grp("head", head), *horn, *face, *beard, *whisk, box("cut_back", [0, 1, -.75], [4, 4, 1.4], G, mode="intersect") if 0 else grp("behind", [box("b", [0, 1, -1.10], [4, 4, 2.0], G)], mode="sub")])
    low = .313-(1.102**2)/(2*2.09)
    about = ("Mass: an upright fired plaque with a high middle lobe, two shoulders and an arched foot that sits astride the ridge. Cut: field sunk inside a stepped rim, hollow back, rim joints. Relief: one tapering tube coils from the head to a curled tail, "
             "with three staggered rows of tilted scales, belly plates and back spines; the head in profile has a cut mouth, eye socket and nostril, fangs, tongue, lumpy brow, branched horns, parted mane, beard and two long whiskers. The claws reach for a pearl; clouds are volutes with a tail.")
    solid = [grp("Tile", [plate, grp("fit", [drg], at=[.012, .045, 0], size=.95)], at=[0, 0, -zb*sc], size=sc)]
    return about, tags("roof_tile", ["ridge plaque", "dragon tile", "dragon relief", "ridge end tile", "dragon plaque", "mangwa"], "roof", {"Tile": {"material": "roof_tile"}}, setting=["palace", "shrine"], depicts="dragon"), [L("Tile", solid, .7)]


K = "korean/architecture/"
TYPES = {"gate_three_bay": K+"gates", "pavilion_two_storey": K+"buildings", "tower_watch": K+"buildings", "house_hanok_l": K+"buildings", "hall_throne": K+"buildings", "tile_ridge_dragon": K+"roofs"}
NUM = {"tile_ridge_dragon": "c02"}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x if v is not None]
    return x.item() if isinstance(x, np.generic) else round(x, 5) if isinstance(x, float) else x
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True); json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{NUM.get(t, 'c01')}.json", "w"), indent=1)
        n = lambda x: sum(n(q) for q in x["children"]) if "children" in x else 1
        print(t, NUM.get(t, "c01"), sum(n(x) for l in layers for x in l["shapes"]), "shapes")
