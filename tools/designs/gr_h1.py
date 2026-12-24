"""Greek props, batch gr_h1: the showpieces (statues, bust, grave relief, helmets, cuirass, ram rhyton, lyre, klismos).
Usage: python tools/designs/gr_h1.py [name ...]   writes greek/props/.../candidates/c01.json

Shared: `nude` (an athletic body for a people.Person: one blended mass with cut muscle lines), `stone_face` (a calm carved face), `drape` (folds laid on any surface)."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lathe, lin, rad, L
from people import Person, SDF, Coat, Tube, skirt, hair_cap, oval_lathe, V, R, rot, euler, unit, basis, put, spl, rod, bigger, curve, lens, plait
from beasts import muscle
import classical_kit as K
SDF.hits.__defaults__ = (9,)                    # small things are drawn at 10 units to the metre: let rays start further off

MARBLE, MARBLE_D, BRONZE, BRONZE_L, BRONZE_D = "#dcd8cf", "#a9a498", "#85703f", "#a68c50", "#5e4f2e"
CLAY, CLAY_D = "#c26a3a", "#8d4a2a"
D = {}
def design(path):
    def reg(f): D[path.split("/")[1]] = (path, f); return f
    return reg
def T(is_, aka, mount, layers, setting, **k): return {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": list(setting), "mount": mount, "layers": layers, **k}
def M(material, *finish, **k): return {"material": material, **({"finish": list(finish)} if finish else {}), **k}


def dens(pts, m=2):
    """The same smooth line with m times as many points (curve() doubles its knots, which shows as beads)."""
    z = curve([(*q, 0) for q in pts], 12)[:, :2]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(z, axis=0), axis=1))]; t = np.linspace(0, l[-1], m*(len(pts)-1)+1); return [(float(np.interp(x, l, z[:, 0])), float(np.interp(x, l, z[:, 1]))) for x in t]


# ---------------------------------------------------------------- lines on a surface
class Skin:
    """Surface of some shapes seen along -z of a frame (at, 3x3): lay ridges and cut lines through (x, y) places of that frame, scaled by k."""
    def __init__(s, F, at=(0, 0, 0), M=np.eye(3), k=1., back=False): s.F, s.o, s.M, s.k, s.b = F, V(at), M, k, -1 if back else 1
    def hit(s, pts):
        O = [s.o+s.M@(V(x, y, 0)*s.k+V(0, 0, 2.*s.b)) for x, y in pts]; return s.F.hits(O, [s.M@V(0, 0, -s.b)]*len(pts))
    def lay(s, n, pts, r, c, lift=0., blend=.01, smooth=1, **k):
        """r, lift: a number or one per point; lift is a share of r above the skin."""
        if smooth > 1: pts = dens(pts, smooth)
        m = len(pts); e = lambda q: np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(q)), q) if isinstance(q, (list, tuple)) else np.full(m, q)
        P, N = s.hit(pts); r, l = e(r)*s.k, e(lift); return spl(n, [(*(p+q*a*b), a) for p, q, a, b in zip(P, N, r, l)], c, blend, **k)
    def cut(s, n, pts, r, c, deep=.8, blend=.008, **k):
        """A groove that fades at both ends; deep: its depth as a share of r."""
        return s.lay(n, pts, r, c, [.95, 1-deep, 1-deep, 1-deep, .95], blend, mode="sub", **k)
both = lambda pts: (pts, [(-x, y) for x, y in pts])


# ---------------------------------------------------------------- an athlete's body
def nude(P, c, d, thighs=True):
    """One blended body for P (no head, hands, feet): ribcage to ankles, muscles as flattened masses, then a few cut lines."""
    k = P.k; b = P.torso(c); o, Mc = P.chest_; po, Mp = P.pelvis_; q = lambda *v: [x*k for x in v]
    b += [put("Back", Mc, o, [ball("lat", q(.118, .150, -.040), q(.120, .30, .150), c, rotate=[0, 0, -10], mirror="x"), ball("scapula", q(.085, .255, -.082), q(.13, .17, .08), c, blend=.03, mirror="x"),
                              ball("serratus", q(.142, .125, .035), q(.07, .15, .13), c, blend=.03, mirror="x")], blend=.03),
          put("Obliques", rot(euler((Mc+Mp)/2)), P.J["waist"], [ball("oblique", q(.112, -.030, .012), q(.115, .15, .17), c, mirror="x")], blend=.03),
          put("Glutes", Mp, po, [ball("glute", q(.082, -.075, -.072), q(.165, .20, .17), c, mirror="x")], blend=.03)]
    for s in "LR":
        m = 1 if s == "L" else -1; a, e, w = (P.J[x+s] for x in ("shoulder", "elbow", "wrist")); t = P.arm_tube(s); out = t.ref; sd = np.cross(unit(e-a), out)
        b += [t.shape("arm"+s, c, .03), muscle("biceps"+s, a+(e-a)*.30-out*.020*k, a+(e-a)*.82-out*.016*k, .072*k, .070*k, c, .025, out=out), muscle("triceps"+s, a+(e-a)*.18+out*.022*k, a+(e-a)*.74+out*.022*k, .078*k, .066*k, c, .025, out=out),
              muscle("forearm"+s, e+(w-e)*.02+out*.010*k, e+(w-e)*.55+out*.006*k, .088*k, .080*k, c, .025, out=out), ball("olecranon"+s, R(e+out*.024*k), R([.045*k]*3), c, blend=.02)]
        h, n, f = (P.J[x+s] for x in ("hip", "knee", "ankle")); t = P.leg_tube(s); fr = t.ref; ax = np.cross(unit(n-h), fr); ax = ax*np.sign(ax@Mp[:, 0]*m or 1)     # ax points outward
        b += [t.shape("leg"+s, c, .03), muscle("vastus_out"+s, h+(n-h)*.30+ax*.034*k+fr*.022*k, h+(n-h)*.86+ax*.020*k+fr*.018*k, .100*k, .100*k, c, .03, out=ax), muscle("vastus_in"+s, h+(n-h)*.60-ax*.028*k+fr*.024*k, h+(n-h)*.93-ax*.026*k+fr*.016*k, .076*k, .072*k, c, .022, out=ax),
              muscle("rectus"+s, h+(n-h)*.12+fr*.034*k, h+(n-h)*.80+fr*.030*k, .090*k, .080*k, c, .03, out=fr), muscle("hamstring"+s, h+(n-h)*.18-fr*.040*k, h+(n-h)*.88-fr*.018*k, .110*k, .085*k, c, .03, out=fr),
              ball("patella"+s, R(n+fr*.040*k), R([.058*k, .066*k, .040*k]), c, blend=.018, rotate=euler(basis(n-f, fr))),
              muscle("calf_in"+s, n+(f-n)*.08-fr*.034*k-ax*.022*k, n+(f-n)*.52-fr*.030*k-ax*.016*k, .072*k, .072*k, c, .022, out=fr), muscle("calf_out"+s, n+(f-n)*.08-fr*.030*k+ax*.024*k, n+(f-n)*.46-fr*.026*k+ax*.020*k, .068*k, .070*k, c, .022, out=fr),
              ball("malleolus"+s, R(f+V(0, .0, 0)), R([.074*k, .040*k, .044*k]), c, blend=.015, rotate=euler(P.foot_[s][1]))]
    A = P.on("chest", (0, .372, -.02)); B = P.on("head", (0, .28, -.14)); b += P.neck(c)
    for m in (1, -1):
        b += [spl("sternomastoid", [(*P.on("chest", (.020*m, .350, .050)), .012*k), (*(P.on("chest", (.035*m, .39, .035))*.5+P.on("head", (.18*m, .20, .02))*.5), .016*k), (*P.on("head", (.23*m, .38, -.10)), .016*k)], c, .02),
              spl("clavicle", [(*P.on("chest", (.018*m, .338, .058)), .012*k), (*P.on("chest", (.085*m, .348, .052)), .011*k), (*P.on("chest", (.150*m, .356, .012)), .013*k)], c, .018)]
    F = SDF(b); f = Skin(F, o, Mc, k); g = Skin(F, o, Mc, k, back=True); cuts = [f.cut("midline", [(0, .30), (0, .24), (0, .15), (0, .02), (0, -.06)], [.006, .011, .010, .010, .007], c, .38)]
    for i, m in enumerate((1, -1)):
        X = lambda *p: [(x*m, y) for x, y in p]; s = "LR"[i]
        cuts += [f.cut("pec_edge"+s, X((.018, .196), (.062, .176), (.108, .184), (.150, .222), (.168, .262)), .014, c, .75), f.cut("rib_arch"+s, X((.012, .150), (.045, .132), (.080, .095), (.108, .045)), .015, c, .5, .014),
                 f.cut("rectus_edge"+s, X((.094, .080), (.101, .030), (.096, -.030), (.074, -.100)), .015, c, .45, .015),
                 *[f.cut(f"tendon{j}{s}", X((.012, y), (.042, y+.004), (.080, y-.004)), .012, c, .30, .014) for j, y in enumerate((.082, .024, -.034))],
                 f.cut("iliac"+s, X((.160, -.052), (.130, -.095), (.090, -.135), (.050, -.175)), .015, c, .7)]
    cuts += [g.cut("spine", [(0, .33), (0, .24), (0, .12), (0, .0), (0, -.09)], .018, c, .75)]
    cuts.append(ball("navel", R(f.hit([(0, -.052)])[0][0]), [.018*k, .022*k, .020*k], d, mode="sub", blend=.006))
    return b, cuts


# ---------------------------------------------------------------- cloth

def hip_wrap(P, c, d, hem=.60, knot=52, tilt=-7, n=5, grow=.020, tail=.30, top=.035, cone=None, own=False):
    """A cloak wound round the hips: rolled edge, folds that run from the knot across the lap, the loose end falling from the knot (tail=0: none).
    hem: its height above the ground, top: above the pelvis. cone=(half width, half depth, x, z at the hem) makes it long. own=True: drawn in the pelvis' own frame, for bent figures (hem from the pelvis too)."""
    k = P.k; o, Mp = P.pelvis_; o0, M0 = o, Mp; loc = lambda p: p
    if own: o, Mp = V(0, 0, 0), np.eye(3); loc = lambda p: V(*(M0.T@(p[:3]-o0)), p[3])
    legs = [spl("thigh"+s, [loc(P.leg_tube(s, grow+.012).at(u)) for u in (0, .22, .5)], c, .07) for s in "LR"]
    if cone:
        a, b, x1, z1 = cone; y1 = hem*k-.14; yt = o[1]+.20*k; mid = V((o[0]+x1)/2, (yt+y1)/2, (o[2]+z1)/2); hh = yt-y1; Mk = basis(V(o[0]-x1, hh, o[2]-z1), (0, 0, 1)); q = max((P.leg_tube("L"), P.leg_tube("R")), key=lambda t: t.at(.5)[2])
        legs = [put("fall", Mk, mid, [oval_lathe("fall", [[.150*k+(b-.150*k)*t, -hh/2+hh*(1-t)] for t in (1, .75, .5, .25, 0)], a-b, c)], blend=.06), spl("knee", [(*q.at(u)[:3], q.at(u)[3]+grow+.022) for u in (.12, .32, .5, .66)], c, .07)]
    core = [put("Hips", Mp, o, [ball("hips", R([0, -.03*k, -.012*k]), R([.355*k, .30*k, .268*k]), c), ball("seat", R([0, -.09*k, -.055*k]), R([.33*k, .24*k, .24*k]), c, blend=.05)]), *legs]
    C = Coat([*core, ball("lap", R(o+V(0, -.20*k, .0)), R([.36*k, .42*k, .27*k]), c, blend=.06)], (o[0], o[2])); core = C.F.sh; y0 = o[1]+top*k; out = []
    ty = lambda az, y: y+.22*k*math.sin(math.radians(az))*math.sin(math.radians(tilt))*1.0
    w = lambda i: (.019+.005*(i % 2))*k; prof = (.45, .9, 1.1, .95, .55); lift = (-.7, -.30, -.15, -.30, -.75); u9 = np.linspace(0, 1, 9); u5 = np.linspace(0, 1, 5)
    for i in range(n):                                                   # hanging curves: from the knot down over the lap and up again to the far hip
        t = (i+.6)/n; dn = y0-.03-hem*k; r = [w(i)*x for x in prof]; h = lambda s_: .03+.10*t+t*.90*math.sin(math.pi*min(1, .80*s_**.75))
        for nm, sg, span in (("front", -1, 150), ("back", 1, 206)):
            out.append(C.lay(f"{nm}{i}", [(knot+sg*(4+span*s_), ty(knot+sg*(4+span*s_), y0-.03-dn*h(s_))) for s_ in u9], r, c, lift=np.interp(u9, u5, lift)*w(i), blend=.013))
    low = put("low", rot((0, 0, tilt)), [o[0], hem*k-1, o[2]], [box("low", [0, 0, 0], [2, 2, 2], d)], mode="sub"); high = put("high", rot((0, 0, tilt)), [o[0], y0+1, o[2]], [box("high", [0, 0, 0], [2, 2, 2], c)], mode="sub")
    roll = C.lay("roll", [(a, ty(a, y0-.012)) for a in range(int(knot), int(knot)+361, 30)], .022, c, lift=.004); roll2 = C.lay("roll2", [(a, ty(a, y0-.040-.012*math.sin(math.radians(a-knot)))) for a in range(int(knot), int(knot)-361, -30)], .017, c, lift=.002, blend=.006)
    A, N = C.at(knot, ty(knot, y0-.03), .012); A, N = A[0], N[0]; yk = A[1]
    fall = [C.lay(f"tail{i}", [(knot+x*.45, yk), (knot+x*.8, yk-tail*.35), (knot+x, yk-tail*.72), (knot+x*1.12, yk-tail*1.02)], [.016, .021, .024, .025], c, lift=[.006, .010, .012, .012], blend=.006) for i, x in enumerate((-21, -7, 8, 24))]
    kids = [grp("wrap", [*core, *out, low, high]), roll, roll2]
    if tail: kids += [grp("tail", fall), ball("knot", R(A+N*.020), [.070, .058, .046], c, rotate=[0, 40, 25], blend=.008)]
    return put("Cloth", M0, o0, kids) if own else grp("Cloth", kids)


# ---------------------------------------------------------------- heads
def stone_face(P, c, d, smile=0, age=0, brow=1, lips=1, eye=None, white=None, **k):
    """people.Person.face as a carving: eyes of the same stone unless told otherwise."""
    return P.face(c, lip=k.pop("lip", c), eye=eye or c, dark=d, white=white or c, smile=smile, age=age, brow=brow, lips=lips, **k)
def curls(n, F, spots, r, c, d, seed=1, blend=.004):
    """Snail curls of short hair on a head surface: spots = (direction from the skull's middle), in head units."""
    rng = np.random.default_rng(seed); o = V(0, .62, -.08); kids = []
    for i, v in enumerate(spots):
        v = unit(v); p, nn = F.hits([o+v*1.6], [-v]); p, nn = p[0], nn[0]; q = r*rng.uniform(.88, 1.15); x = unit(np.cross(V(0, 1, 0) if abs(nn[1]) < .9 else V(0, 0, 1), nn)); y = np.cross(nn, x); a0 = rng.uniform(0, 6.28); h = 1 if i % 2 else -1
        kids.append(spl(f"curl{i}", [(*(p+(x*math.cos(a0+h*a)+y*math.sin(a0+h*a))*q*(1-.13*a)*.62+nn*q*(.05+.10*a)), q*(.44-.02*a)) for a in np.linspace(0, 4.6, 6)], c, blend))
    return kids
def fib_dirs(n, keep):
    """Even directions on a sphere, those that `keep(x, y, z)` accepts."""
    out = []
    for i in range(n):
        y = 1-2*(i+.5)/n; a = i*2.39996; q = math.sqrt(1-y*y); v = (q*math.sin(a), y, q*math.cos(a))
        if keep(*v): out.append(v)
    return out
def short_hair(P, c, d, n=90, r=.105, line=.62, fillet=True):
    """A cap of snail curls with a headband, for athletes. line: hairline height as a direction."""
    cap = [ball("cap", [0, .665, -.085], [.685, .73, .85], c), ball("nape", [0, .38, -.24], [.52, .50, .46], c, blend=.06), ball("face_cut", [0, .37, .44], [.66, .88, .62], c, mode="sub", blend=.015), box("low_cut", [0, -.36, 0], [2, 1, 2], c, mode="sub", blend=.02)]
    F = SDF(cap[:2]); dirs = fib_dirs(n, lambda x, y, z: (y > .42 if z > .30 else y > -.10 if z > -.1 else y > -.62) and not (fillet and abs(y-.30+.35*z*0) < .0))
    out = [grp("cap", cap), *curls("c", F, dirs, r, c, d)]
    return P.headgrp("Hair", out, blend=.004)


@design("statues/statue_athlete")
def statue_athlete():
    c, d, l = BRONZE, BRONZE_D, BRONZE_L; H = 1.74; y = .16
    P = Person(H=H, sex="m", build=1.0, head_size=.98, pelvis=dict(at=(-.045, .012), drop=.004, rot=(0, -6, -6)), chest=(1, 5, 6), head=(6, 24, -4),
               feet=dict(R=dict(at=(-.085, -.01), yaw=-14), L=dict(at=(.150, .10), yaw=28, heel=6)), knees=dict(L=(.35, 0, 1), R=(-.12, 0, 1)),
               hands=dict(L=dict(at=(.205, 1.035, .055), fwd=(-.55, -.55, .62), palm=(-.6, -.5, -.55), pose="rest"), R=dict(at=(-.330, .800, .055), fwd=(.05, -1, .18), palm=(1, 0, .1), pose="rest")),
               elbows=dict(L=(1, 0, -.55), R=(-.7, 0, -1)))
    P.report(); b, cuts = nude(P, c, d)
    body = [*b, *cuts, *P.hand("L", c), *P.hand("R", c), *P.foot("L", c), *P.foot("R", c)]
    face = stone_face(P, c, d, white="#e9e2d4", eye="#4a2f20", lip="#94603a")
    pl = [box("plinth", [0, y/2-.0, .04], [.62, y, .52], c, round=.05), box("plinth_line", [0, y*.78, .04], [.8, .02, .8], d, mode="seam", blend=.006)]
    return dict(about="Bronze athlete. Mass: one blended body, weight on the right leg, hips and shoulders tilted against each other, muscles as flattened masses; a plinth. Cut: muscle lines, navel, eyelids. "
                "Added: a cloth wound round the hips with a rolled edge, folds that hang from the knot and a falling end; snail curls; inlaid eyes and copper lips. Repeats: curls, folds. Not symmetric.",
                tags=T("statue", ["bronze athlete", "bronze statue", "greek athlete", "sculpture"], "ground", {"Bronze": M("bronze", "polished", hollow=True)}, ("garden", "temple", "arena"), depicts="athlete"), layers=[L("Bronze", [*pl, grp("Figure", [grp("Body", body), hip_wrap(P, c, d), *face, short_hair(P, c, d)], at=[0, y-.004, 0])], .35, .8)])


# ---------------------------------------------------------------- furniture and instruments
from sdfkit import horn
WOOD, WOOD_D, WOOD_L, STRAW, STRAW_D = "#8a5532", "#5a3520", "#9c6440", "#cdb06a", "#94783f"
@design("furniture/klismos")
def klismos():
    c, d = WOOD, WOOD_D; W, Dp, ys = .225, .215, .455                      # half width and depth between leg centres, seat height
    turn = lambda n, kids, x, y, z, a=0, **k: grp(n, [grp("side", kids, rotate=[0, -90+a, 0])], at=[x, y, z], mirror="x", **k)
    def arc(n, R_, t0, t1, a0, a1, w, y0, y1):                              # sdfkit's horn, but clipped level at two heights: its bounds stay small
        h_ = horn(n, [R_, 0, 0], R_+.028, t0, t1, a0, a1, w, c); h_["children"] = [*h_["children"][:2], box("level", [.07-R_, (y0+y1)/2, 0], [.26, y1-y0, w+.02], c, mode="intersect")]; return h_
    foot = -ys+.012; fl = turn("Leg_front", [arc("sabre", .84, .062, .046, 180, 214, .046, foot, .02)], W, ys-.012, Dp, 10)
    bl = grp("Leg_back", [grp("side", [arc("leg", .92, .062, .046, 180, 212, .046, foot, 0), arc("stile", .92, .040, .062, 151, 180.5, .044, -.003, .446)], rotate=[0, 90, 0])], at=[W-.012, ys-.012, -Dp], mirror="x")
    rail = lambda n, at, size, **k: box(n, at, size, c, round=.22, **k)
    seat = [rail("rail_front", [0, ys-.018, Dp], [2*W, .050, .040]), rail("rail_back", [0, ys-.018, -Dp], [2*W, .050, .040]), rail("rail_side", [W, ys-.018, 0], [.040, .050, 2*Dp], mirror="x"),
            grp("Corner", [cyl("block", [W, ys-.016, 0], .040, .066, c, round=.16), cyl("line", [W, ys-.034, 0], .041, .007, d, mode="seam", blend=.003)], at=[0, 0, Dp], mirror="x"), cyl("corner_back", [W-.006, ys-.016, -Dp], .038, .064, c, round=.16, mirror="x"),
            cyl("peg", [W, ys+.017, Dp], .012, .010, WOOD_L, round=.3, mirror="x"), cyl("peg_side", [W+.036, ys-.016, Dp], .010, .012, WOOD_L, axis="x", round=.3, mirror="x")]
    Rc, zc = .46, .083; yb = .850; h = .165                     # back board: a slice of a wide drum, higher in the middle
    board = grp("Back_board", [grp("lean", [cyl("outer", [0, 0, Rc], Rc, h, c, round=.03), cyl("inner", [0, 0, Rc], Rc-.027, 1, c, mode="sub"), box("arc", [0, 0, 0], [.63, 1, .5], c, mode="intersect", round=.03),
              cyl("line_low", [0, -h/2+.020, Rc], Rc+.02, .006, d, mode="seam", blend=.0035), cyl("line_top", [0, h/2-.020, Rc], Rc+.02, .006, d, mode="seam", blend=.0035)], rotate=[-13, 0, 0])], at=[0, yb-.012, zc-Rc])
    pins = grp("Pins", [cyl("pin", [.215, yb+y, zc-math.sqrt(Rc**2-.215**2)+.034], .0095, .030, WOOD_L, axis="z", round=.3) for y in (-.035, .035)], mirror="x")
    low = grp("Low_rail", [cyl("o", [0, .605, .145], .443, .044, c, round=.05), cyl("i", [0, .605, .145], .417, 1, c, mode="sub"), box("arc", [0, .605, -.4], [2*W-.02, 1, 1], c, mode="intersect")])
    splat = grp("Splat", [box("board", [0, 0, 0], [.105, .21, .020], c, round=.15), box("waist", [.088, 0, 0], [.09, .15, .1], c, mode="sub", round=.9, mirror="x", blend=.006)], at=[0, .690, -.311], rotate=[-17, 0, 0])
    a = .184; b = .176; cords = 9; p = b/cords                              # rush seat: four fans of cord that meet on the diagonals
    fan = lambda n, half, dep, ang: grp(n, [grp("half", [box("bed", [0, 0, dep/2], [2*half, .020, dep], STRAW_D), grp("cords", [grp("c", [cyl("cord", [0, 0, 0], p*.54, 2*half+.02, STRAW, axis="x")], repeat=lin(1, 1, cords, 0, 0, dep/cords), at=[0, .006, dep/2+.002])]),
              grp("mitre", [box("m", [0, 0, 0], [2, 1, 2], STRAW, rotate=[0, 45, 0])], at=[0, 0, 1.4142+.002], size=1, mode="intersect")], rotate=[0, ang, 0])], at=[0, ys+.004, 0])
    weave = [fan("Fan_front", a+.02, b+.012, 0), fan("Fan_back", a+.02, b+.012, 180), fan("Fan_right", a+.02, a+.012, 90), fan("Fan_left", a+.02, a+.012, -90)]
    return dict(about="Klismos. Mass: four sabre legs, each a tapering arc cut from a disc; the back pair runs on upward as the stiles of the back. Cut: the back board is a slice of a drum, its two lines are seams; the splat is waisted. "
                "Repeats: nine cords in each of the four fans of the rush seat, mitred on the diagonals. Symmetry: x. Joints: rails enter round corner blocks, pegged; pins hold the board to the stiles.",
                tags=T("chair", ["klismos", "greek chair", "side chair", "seat"], "ground", {"Wood": M("lumber", "polished"), "Reed": M("reed")}, ("home", "palace")),
                layers=[L("Wood", [fl, bl, *seat, board, pins, low, splat], .5), L("Reed", weave, .9)])


def scaled(shapes, y=0, s=.1): return [grp("Scaled", shapes, at=[0, y, 0], size=s)]
@design("instruments/lyre_tortoise")
def lyre():
    SH, SH_D, SH_L, HIDE, HORN, HORN_D, W, WD, GUT, LEA = "#8a5a2c", "#4a2c16", "#c08a45", "#dcc9a0", "#cdb483", "#6b5a48", "#7a4a2c", "#4a2f20", "#e6dabb", "#5a3320"
    cy_ = 1.52; ov = lambda n, a, b, z0, z1, c, **k: S("cylinder", n, [0, cy_, (z0+z1)/2], [2*a, z1-z0, 2*b], c, rotate=[90, 0, 0], **k)       # 1 unit = 10 cm
    dome = lambda g: grp("dome", [ball("shell", [0, cy_, -.05], [2.72+2*g, 3.02+2*g, 2.10+2*g], SH), box("back_half", [0, cy_, -1.95], [6, 6, 4], SH, mode="intersect")], blend=0)
    F = SDF([ball("shell", [0, cy_, -.05], [2.72, 3.02, 2.10], SH)]); bk = lambda x, y: (V(x, y, -4), V(0, 0, 1))
    cells = [(0, cy_+.95, .33, .34), (0, cy_+.32, .40, .33), (0, cy_-.34, .40, .33), (0, cy_-.96, .33, .32)]; sc = []
    for i, (x, y, a, b) in enumerate(cells+[(.70, cy_+.66, .30, .33), (.80, cy_, .30, .33), (.70, cy_-.66, .30, .33)]):
        P, N = F.hits([bk(x, y)[0]], [bk(x, y)[1]]); m = {} if x == 0 else {"mirror": "x"}; e = euler(basis(V(0, 1, 0), N[0]))
        sc.append(grp(f"scute{i}", [S("polygon", "plate", [0, 0, -.05], [2.55*a, .16, 2.55*b], SH, points=6, round=.35, rotate=[90, 0, 0]), S("polygon", "ring", [0, 0, .012], [1.75*a, .09, 1.75*b], SH_L, points=6, round=.6, rotate=[90, 0, 0]), S("polygon", "heart", [0, 0, .036], [1.0*a, .09, 1.0*b], SH_D, points=6, round=.6, rotate=[90, 0, 0])], at=R(P[0]), rotate=e, **m))
    rim = grp("Rim", [ov("o", 1.44, 1.59, -.30, .02, SH, round=.45), ov("i", 1.20, 1.35, -1, 1, SH, mode="sub")]); marg = grp("rim_lines", [grp("turn", [box("line", [0, 0, 0], [.05, .5, .6], SH_D, repeat=rad(22, 1.50, "z"))], at=[0, cy_, .1])], mode="sub")
    shell = [grp("Shell", [grp("d", [ball("shell", [0, cy_, -.05], [2.72, 3.02, 2.10], SH_D), box("half", [0, cy_, -2.05], [6, 6, 4], SH_D, mode="intersect"), ball("hollow", [0, cy_, -.05], [2.40, 2.70, 1.80], SH_D, mode="sub")]), *sc]), grp("Rim_all", [rim, marg])]
    hide = [grp("Belly", [ov("skin", 1.24, 1.39, -.12, .055, HIDE, round=.4)]), grp("Lacing", [cyl("stitch", [0, 0, .02], .035, .20, LEA, axis="y", round=1, repeat=rad(20, 1.26, "z"))], at=[0, cy_, .02])]
    # arms: horns that leave the shell, swing out and come together at the tips
    pts = [(.78, 2.62, -.18, .215), (1.12, 3.15, -.14, .205), (1.42, 3.72, -.04, .185), (1.36, 4.28, .06, .160), (1.12, 4.75, .10, .130), (1.08, 5.20, .10, .085), (1.24, 5.58, .08, .035)]
    Th = Tube(pts, ref=(0, 0, 1)); arms = [Th.shape("horn", HORN, mirror="x"), *[Th.ring(f"growth{i}", u, .030, HORN_D, lift=.010, m=8, mode="sub", mirror="x", blend=.012) for i, u in enumerate((.20, .26, .32, .385))]]
    sock = [grp("Socket", [spl("sleeve", [(.62, 2.36, -.20, .27), (.80, 2.64, -.18, .275), (1.00, 2.95, -.155, .265)], LEA, 0), *[Th.ring(f"cord{i}", u, .035, LEA, lift=.062, m=8) for i, u in enumerate((.02, .055, .09, .125))]], mirror="x")]
    yb = 4.70; bar = [rod("crossbar", (-1.62, yb, .22), (1.62, yb, .22), .085, W, round=.3), *[grp(f"knob{i}", [cyl("knob", [x, yb, .22], r, w, WD, axis="x", round=.5)], mirror="x") for i, (x, r, w) in enumerate(((1.60, .135, .11), (1.44, .11, .06)))]]
    lash = [grp("Lashing", [rod("a", (1.13, yb-.17, .02), (1.13, yb+.17, .26), .17, LEA, round=.4), box("x1", [1.13, yb, .33], [.40, .07, .07], LEA, rotate=[0, 0, 40], round=.6), box("x2", [1.13, yb, .33], [.40, .07, .07], LEA, rotate=[0, 0, -40], round=.6)], mirror="x")]
    xs = [(-3+i)*.205 for i in range(7)]; rolls = [ball("roll", [0, yb, .22], [.150, .30, .30], LEA, repeat=lin(7, 1, 1, .205)), box("peg", [0, yb+.18, .22], [.05, .20, .06], WD, repeat=lin(7, 1, 1, .205), round=.4)]
    ybr = 1.22; zbr = .32; strings = [rod(f"string{i}", (x, yb-.02, .375), (x*.80, ybr, zbr), .030, GUT, round=0) for i, x in enumerate(xs)]+[rod(f"tail{i}", (x*.80, ybr, zbr), (x*.62, .46, .12), .030, GUT, round=0) for i, x in enumerate(xs)]
    wood = [*bar, grp("Bridge", [box("bridge", [0, ybr, .17], [1.36, .10, .28], WD, round=.25), box("foot", [0, ybr-.0, .02], [1.44, .17, .10], WD, round=.3), cyl("arch", [0, ybr, .06], .18, 1, WD, mode="sub", axis="y")]), box("Tailpiece", [0, .42, .10], [1.0, .22, .15], WD, round=.3)]
    ls = [L("Shell", scaled(shell), .35), L("Hide", scaled(hide), .8), L("Horn", scaled(arms), .45), L("Leather", scaled([*sock, *lash, *rolls]), .75), L("Wood", scaled(wood), .5), L("Sinew", scaled(strings), .5)]
    return dict(about="Chelys lyre, drawn at 10 units to the metre. Mass: half a tortoise shell, hollowed, with a rawhide belly laced over its mouth, two horns as arms, a crossbar. Cut: the hollow of the shell, marginal lines, growth rings on the horns. "
                "Repeats: scutes, rim lines, stitches, seven tuning rolls. Symmetry: x. Added: leather sleeves that hold the horns, lashings, bridge, tailpiece, seven strings.",
                tags=T("lyre", ["harp", "tortoise shell lyre", "chelys", "string instrument"], "held", {"Shell": M("shell", "polished", hollow=True), "Hide": M("rawhide"), "Horn": M("horn", "polished"), "Leather": M("leather"), "Wood": M("lumber", "polished"), "Sinew": M("sinew")}, ("home", "theatre", "festival")), layers=ls)


# ---------------------------------------------------------------- arms and armour, 1 unit = 10 cm
import ro_h1 as RO
DARK = "#3f3620"
def ovalc(n, a, b, y0, y1, c, z=0, **k): return S("cylinder", n, [0, (y0+y1)/2, z], [2*a, y1-y0, 2*b], c, **k)
def arc_clip(col, yc, zc, f, b):
    """Two cuts that keep a ring (axis x) from f degrees in front of straight up to b degrees behind it."""
    u = lambda a: V(0, math.cos(math.radians(a)), math.sin(math.radians(a)))
    return [box("front_end", R(V(0, yc, zc)+u(f+90)*5), [4, 10, 20], col, mode="sub", rotate=[f+90, 0, 0]), box("back_end", R(V(0, yc, zc)+u(-b-90)*5), [4, 10, 20], col, mode="sub", rotate=[-b-90, 0, 0])]
@design("arms/helmet_corinthian")
def helmet_corinthian():
    c, l, d = BRONZE, BRONZE_L, DARK
    def skull(g, col, **k):                       # skull, a face that comes forward to a keel, a narrow nape that flares again
        return grp("skull", [ball("cap", [0, 2.42, -.05], [2*(1.06+g), 2*(1.14+g), 2*(1.30+g)], col), ovalc("face", .99+g, 1.24+g, -.6, 2.4, col, z=.06, blend=.10), ball("keel", [0, 1.25, 1.02], [2*(.42+g), 2*(1.15+g), 2*(.42+g)], col, blend=.22),
                             ball("flare", [0, .62, -1.16], [2*(.92+g), 2*(.34+g), 2*(.62+g)], col, blend=.30)], **k)
    def under(g, col):                            # what is cut away below: a sweep from the cheek's point up to the ear, then down to the nape
        side = lambda n, z, y, rz, ry, **k: S("cylinder", n, [0, y, z], [2*ry, 6, 2*rz], col, axis="x", **k)
        return grp("under", [side("sweep", -.36, -.10, 1.57+g, .95+g), box("nape", [0, -.62+g, -1.6], [6, 2.2, 2.0], col, blend=.10), side("ear", -.46, .92, .26+g, .30+g, blend=.10), box("below", [0, -.90+g, 0], [6, 2, 6], col)])
    def face(g, col):                             # eyes and the gap between the cheeks, seen from the front
        eye = grp("eye", [grp("slant", [cyl("low", [0, .20, 0], .47+g, 3, col, axis="z"), cyl("high", [0, -.24, 0], .47+g, 3, col, axis="z", mode="intersect")], at=[.50, 1.88, 1.5], rotate=[0, 0, 9])], mirror="x")
        return grp("face", [eye, box("gap", [0, .55, 1.5], [.50+2*g, 2.60+2*g, 3], col, blend=.04), box("between", [0, 1.80, 1.5], [.50+2*g, .36+2*g, 3], col, blend=.03)])
    def nose(g, col): return grp("nose", [ball("top", [0, 2.02, 1.5], [.36+2*g, .8, 3], col), box("bar", [0, 1.70, 1.5], [.21+2*g, .80+2*g, 3], col, round=.0), S("cylinder", "tip", [0, 1.28, 1.5], [.33+2*g, 3, .34+2*g], col, axis="z", blend=.05)])
    hollow = lambda t: skull(-t, d, mode="sub")
    sheet = grp("Sheet", [skull(0, c), face(0, c)|{"mode": "sub"}, under(0, c)|{"mode": "sub"}, hollow(.095)])
    nasal = grp("Nasal", [skull(.03, c), nose(0, c)|{"mode": "intersect"}, box("above", [0, 2.7, 0], [3, 1.0, 9], c, mode="sub"), hollow(.095), box("front", [0, 1.5, 1.9], [3, 5, 2.6], c, mode="intersect")])
    e = .062
    cutg = grp("open", [face(0, l), under(0, l)]); rim = grp("Rim", [grp("near", [face(e, l), under(e, l)]), cutg|{"mode": "sub"}, nose(.0, l)|{"mode": "sub"}, skull(.055, l, mode="intersect"), hollow(.10)|{"mode": "sub"}])
    nrim = grp("Nasal_rim", [nose(.0, l), nose(-.055, l)|{"mode": "sub"}, box("above", [0, 2.62, 0], [3, 1.0, 9], c, mode="sub"), skull(.075, l, mode="intersect"), hollow(.08), box("front", [0, 1.5, 1.9], [3, 5, 2.6], c, mode="intersect")])
    F = SDF([skull(0, c)]); fr = lambda pts: F.hits([V(math.sin(math.radians(a))*4, y, math.cos(math.radians(a))*4) for a, y in pts], [-V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for a, y in pts])
    def line(n, pts, r, lift=.1, m=2, **k):
        z = dens(pts, m); P, N = fr(z); return spl(n, [(*(p+q*r*lift), r) for p, q in zip(P, N)], l, 0, **k)
    ridge = [line("ridge_high", [(0, 3.02), (22, 2.80), (50, 2.62), (90, 2.46), (135, 2.32), (180, 2.26)], .062, mirror="x"), line("brow", [(0, 2.30), (12, 2.44), (28, 2.50), (46, 2.40), (62, 2.14)], .055, mirror="x"), line("brow_low", [(0, 2.46), (12, 2.58), (28, 2.63), (47, 2.53), (68, 2.24)], .034, mirror="x")]
    yc, zc = 2.40, -.12; cr = lambda n, r0, r1, w, col, f, b: grp(n, [cyl("o", [0, yc, zc], r1, w, col, axis="x", round=.04), cyl("i", [0, yc, zc], r0, w+1, col, axis="x", mode="sub"), *arc_clip(col, yc, zc, f, b)])
    fin = [cr("Fin", 1.0, 1.62, .15, c, 30, 74), cr("Fin_edge", 1.55, 1.68, .27, l, 31.5, 75.5), cr("Fin_foot", 1.0, 1.235, .30, l, 31.5, 75.5), grp("Fin_front", [grp("post", [box("post", [0, 1.36, 0], [.27, .64, .10], l, round=.2)], rotate=[31, 0, 0])], at=[0, yc, zc])]     # low bronze fin over the crown
    riv = []
    P, N = fr([(38, 1.05), (38, .55), (60, 1.02), (150, .84), (180, .82)])
    for i, (p, q) in enumerate(zip(P, N)): riv.append(ball(f"rivet{i}", R(p), [.085, .085, .06], l, rotate=euler(basis(V(0, 1, .1), q)), mirror="x" if i != 4 else None))
    y = .12
    return dict(about="Corinthian helmet beaten from one sheet, drawn at 10 units to the metre. Mass: skull, a face with a keel, a pinched nape, blended into one shell. Cut: hollow inside; almond eyes and the gap between the cheeks as one T; one long sweep under cheek, ear and nape. "
                "Trim: a raised rim made from the grown outline of the same cuts, brow ridges, a ridge round the skull. Symmetry: x. Added: the nose guard and a low fin on the crown.",
                tags=T("helmet", ["corinthian helmet", "greek helmet", "hoplite helmet", "spartan helmet", "armour"], "held", {"Bronze": M("bronze", "polished", hollow=True)}, ("battlefield", "arena"), style=["classical", "military"]),
                layers=[L("Bronze", scaled([sheet, nasal, rim, nrim, *ridge, *fin, *riv], .0), .35, .85)])


def attic_cheek(sg, c, l, d):
    """Hinged cheek piece: a broad leaf with one scallop for the eye and one for the mouth, a scroll on it, three knuckles on its top edge."""
    AX, AZ = RO.AX, RO.AZ; disc = lambda n, z, y, rz, ry, col, **k: S("cylinder", n, [0, y, z], [2*ry, 4, 2*rz], col, axis="x", **k)
    def outline(g, col): return [box("top", [0, 1.44, .18], [4, 1.02+2*g, .96+2*g], col), disc("leaf", .34, .98, .62+g, .98+g, col, blend=.08), disc("point", .68, .52, .40+g, .56+g, col, blend=.20), disc("eye_bay", 1.10, 1.50, .44-g, .50-g, col, mode="sub", blend=.02), disc("back_bay", -.66, .55, .52-g, .80-g, col, mode="sub", blend=.02)]
    shell = lambda g, h, col: [RO.oval("face", AX+.03+g, AZ+.03+g, -1, 3, col, mode="intersect"), RO.oval("inside", AX-.05-h, AZ-.05-h, -2, 4, col, mode="sub"), box("half", [sg*2, 1, 0], [4, 8, 8], col, mode="intersect")]
    X = lambda z: (AX+.03)*math.sqrt(1-(z/(AZ+.03))**2); on = lambda n, pts: spl(n, [(sg*(X(z)+.02), y, z, q) for z, y, q in pts], l, 0)
    ring_ = [(.36+.27*(1-.62*t)*math.cos(6.0*t+2.2), 1.02+.27*(1-.62*t)*math.sin(6.0*t+2.2), .045-.012*t) for t in np.linspace(0, 1.25, 11)]
    rel = [on("scroll", ring_), on("stem", [(.16, 1.24, .045), (.05, 1.45, .040), (.18, 1.68, .034)]), on("leaf_low", [(.40, .66, .03), (.56, .52, .055), (.66, .32, .03)]), on("leaf_low2", [(.36, .68, .03), (.36, .48, .055), (.46, .26, .03)])]
    hinge = grp("Hinge", [grp("knuckles", [cyl("knuckle", [0, 0, 0], .075, .17, l, axis="z")], repeat=lin(1, 1, 3, 0, 0, .40)), cyl("pin", [0, 0, 0], .042, 1.02, d, axis="z")], at=R((sg*(X(.18)+.03), 1.97, .18)))
    return [grp("Cheek", [grp("hang", [grp("plate", [*outline(0, c), *shell(0, 0, c)]), grp("rim", [*outline(.045, l), grp("window", outline(-.07, l), mode="sub"), *shell(.045, .03, l)]), *rel, hinge], at=[-sg*AX, -1.95, 0])], at=[sg*AX, 1.95, 0], rotate=[0, 0, -sg*7])]
@design("arms/helmet_attic")
def helmet_attic():
    c, l, d, H, HD = BRONZE, BRONZE_L, DARK, "#a03226", "#6e1f18"; AX, AZ, CY = RO.AX, RO.AZ, RO.CY; dome = RO.dome
    bowl = grp("Bowl", [dome(0, c), ball("nape", [0, 1.42, -1.02], [1.74, .62, .92], c, blend=.22), dome(-.09, d, low=.3, mode="sub"), box("face", [0, 1.0, 1.42], [4, 2.10, 3.20], d, mode="sub"), S("cylinder", "ears", [0, 1.62, -.26], [.92, 4, .66], d, axis="x", mode="sub"),
                                         grp("low", [box("b", [0, -1, 0], [6, 2, 6], c)], at=[0, 1.24, -1.2], rotate=[-10, 0, 0], mode="sub")])
    F = SDF([dome(0, c), ball("nape", [0, 1.42, -1.02], [1.74, .62, .92], c, blend=.22)]); az = lambda a, y: (V(4*math.sin(math.radians(a)), y, 4*math.cos(math.radians(a))), -V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
    def line(n, pts, r, lift=.1, m=2, col=l, **k):
        z = dens(pts, m); h = [az(*p) for p in z]; P, N = F.hits([q[0] for q in h], [q[1] for q in h]); rr = r if isinstance(r, (int, float)) else None
        rs = [r]*len(z) if rr else np.interp(np.linspace(0, 1, len(z)), np.linspace(0, 1, len(r)), r); return spl(n, [(*(p+q*w*lift), w) for p, q, w in zip(P, N, rs)], col, 0, **k)
    # brow plate: a shell over the bowl whose top edge peaks in the middle and rolls into volutes over the ears
    plate = grp("Brow_plate", [dome(.075, l, low=1.98), dome(-.05, l, low=.5, mode="sub"), box("under", [0, 1.03, 0], [6, 2.0, 6], l, mode="sub"),
                               grp("gable", [box("slope", [0, 0, 0], [8, 3, 8], l, rotate=[0, 0, -30])], at=[0, 3.02-1.5/math.cos(math.radians(30)), 0], mirror="x", mode="intersect"), box("front", [0, 2.4, 1.70], [6, 4, 3.4], l, mode="intersect")])
    edge = [line("plate_edge", [(a, 3.02-.577*x) for a, x in ((0, 0), (24, .42), (48, .80), (72, 1.06), (92, 1.13))], .060, 1.1, mirror="x"), line("plate_low", [(0, 2.08), (45, 2.08), (92, 2.08)], .055, 1.1, mirror="x"),
            line("skull_ridge", [(96, 2.34), (125, 2.30), (155, 2.24), (180, 2.22)], .055, .2, mirror="x")]
    from he01 import curl
    P, N = F.hits(*[[q] for q in az(84, 2.62)]); vol = [curl("volute", P[0], euler(basis(V(0, 1, 0), N[0])), .27, .20, l, d, turns=1.5, w=.034, start=200, hand=1, mirror="x")]
    P, N = F.hits(*[[q] for q in az(0, 2.46)]); fl = [K.palmette("palmette", .56, .62, .14, c, at=R(P[0]+N[0]*.05-V(0, .27, 0)), pairs=2)]
    scr = [line("tendril", [(14, 2.40), (24, 2.58), (36, 2.50), (46, 2.28), (58, 2.24), (66, 2.32)], [.025, .045, .05, .045, .040, .055], 1.9, 2, c, mirror="x"), line("tendril2", [(38, 2.42), (44, 2.52), (54, 2.48), (56, 2.40)], [.045, .045, .04, .05], 1.9, 2, c, mirror="x")]
    neck = [line("nape_rim", [(108, 1.36), (135, 1.30), (160, 1.265), (180, 1.26)], .060, .1, mirror="x"), RO.ear_rim(l)]
    neck[1] = grp("Ear_guard", [grp("ring", [S("cylinder", "o", [0, 1.62, -.26], [1.10, 2*(AX+.10), .84], l, axis="x", round=.03), S("cylinder", "i", [0, 1.62, -.26], [.92, 4, .66], l, axis="x", mode="sub"), box("arch", [0, 2.02, -.60], [4, .90, .98], l, mode="intersect")]), dome(-.02, l, low=.5, mode="sub")])
    # crest from brow to nape
    yc, zc = 2.36, -.10; ring_ = lambda n, r0, r1, w, col, **k: grp(n, [cyl("o", [0, yc, zc], r1, w, col, axis="x", round=.05), cyl("i", [0, yc, zc], r0, w+2, col, axis="x", mode="sub")], **k)
    clip = lambda col, f, b: arc_clip(col, yc, zc, f, b)
    holder = [grp("Crest_box", [ring_("box", 1.0, 1.62, .30, c), *clip(c, 48, 88)]), grp("Crest_lip", [ring_("lip", 1.56, 1.67, .42, l), *clip(l, 49, 89)]), grp("Crest_foot", [ring_("foot", 1.0, 1.33, .42, l), *clip(l, 49, 89)]),
              grp("Crest_studs", [grp("s", [ball("stud", [.15, 0, 0], [.08, .11, .11], l, mirror="x")], at=[0, yc, zc], repeat=rad(34, 1.445, "x")), *clip(l, 44, 84)])]
    hair = [grp("Crest", [grp("fan", [S("cylinder", "mass", [0, yc-.10, zc-.16], [4.92, .40, 5.10], H, axis="x", round=.25), box("comb", [0, yc, zc], [1.2, .042, 1.2], HD, mode="sub", repeat=rad(60, 2.30, "x")),
                               cyl("core", [0, yc-.10, zc-.16], 2.38, .27, HD, axis="x"), cyl("bore", [0, yc, zc], 1.62, 2, HD, axis="x", mode="sub")]), *clip(H, 54, 90)])]
    tail = [spl(f"tail{i}", [(x, yc+.02, zc-2.05-r_, .16), (x*1.1, yc-.55, zc-2.16-r_*1.05, .17), (x*1.2, yc-1.15, zc-2.10-r_, .15), (x*.9, yc-1.72-.12*(i % 2), zc-1.86-r_*.8, .06)], H if i % 2 else "#8a2a20", .02 if i else 0) for i, (x, r_) in enumerate(((-.09, .0), (.09, .0), (-.09, -.26), (.09, -.26), (-.08, .22), (.08, .22)))]
    hair += [grp("Tail", tail)]
    ch = {}
    for q, sg in (("left", 1), ("right", -1)):
        ch[q] = attic_cheek(sg, c, l, d)
    y = .06; ls = [L("Bronze", scaled([bowl, plate, *edge, *vol, *fl, *scr, *neck, *holder], y), .35, .85), L("Horsehair", scaled(hair, y), .95)]+[L(f"Bronze_cheek_{q}", scaled(ch[q], y), .35, .85) for q in ch]
    parts = {f"cheek_{q}": {"layers": [f"Bronze_cheek_{q}"], "joint": "hinge", "pivot": R([s*.107, .197+y, .022]), "axis": [0, 0, 1]} for q, s in (("left", 1), ("right", -1))}
    lay_ = {l_["name"]: M("bronze", "polished", hollow=True) for l_ in ls}; lay_["Horsehair"] = M("horsehair", hollow=True)
    return dict(about="Attic helmet, drawn at 10 units to the metre. Mass: a close bowl with a pinched nape. Cut: the hollow, an open face, ear arches. Added: a gabled brow plate with palmette, tendrils and side volutes; a tall crest box from brow to nape with one fan of dyed horsehair, "
                "combed by a single radial cut, its end falling behind. Repeats: crest studs, comb lines. Symmetry: x; each cheek piece hangs on its own hinge.",
                tags=T("helmet", ["attic helmet", "greek helmet", "crested helmet", "plumed helmet", "armour"], "held", lay_, ("battlefield", "arena"), style=["classical", "military", "ornate"], parts=parts), layers=ls)


@design("arms/cuirass_muscle")
def cuirass():
    c, l, d = BRONZE, BRONZE_L, DARK
    def solid(g, col, **k): return grp("body", [ball("chest", [0, 3.85, .02], [2*(1.92+g), 2*(1.70+g), 2*(1.24+g)], col), ovalc("waist", 1.50+g, 1.02+g, .2, 3.6, col, blend=.35), ball("hips", [0, .62, .0], [2*(1.86+g), 2*(.95+g), 2*(1.34+g)], col, blend=.40),
                                            ball("shoulders", [0, 4.92, -.08], [2*(1.72+g), 2*(.74+g), 2*(.86+g)], col, blend=.35)], **k)
    F = SDF([solid(0, c)]); f, b = Skin(F, (0, 0, 0)), Skin(F, (0, 0, 0), back=True); z = lambda x, y: float(f.hit([(x, y)])[0][0][2])
    lump = lambda n, x, y, w, h, t, rise, tilt=0, bl=.10, s=f, sg=1: ball(n, R(V(x, y, s.hit([(x, y)])[0][0][2])-V(0, 0, sg*(t/2-rise))), [w, h, t], c, blend=bl, rotate=[0, sg*math.degrees(math.atan(x*.45)), tilt], **({"mirror": "x"} if x else {}))
    mus = [lump("pec", .80, 4.00, 1.70, 1.36, .90, .20, -8, .10), lump("pec_low", .74, 3.62, 1.40, .72, .70, .20, 6, .10), *[lump(f"ab{i}", .37, y, .74, h, .50, .115, 0, .05) for i, (y, h) in enumerate(((2.86, .56), (2.36, .54), (1.88, .52)))], lump("belly", .33, 1.22, .72, .98, .50, .09, 6, .08),
           *[lump(f"rib{i}", 1.10+.07*i, 3.08-.36*i, .74, .32, .40, .075, 32, .05) for i in range(3)], lump("oblique", 1.18, 1.62, .70, 1.05, .50, .10, 14, .10),
           lump("scapula", .82, 4.10, 1.30, 1.40, .70, .14, 14, .14, b, -1), lump("lat", .98, 3.05, .95, 1.70, .60, .10, -10, .16, b, -1), lump("loin", .36, 1.90, .50, 1.80, .50, .09, 0, .12, b, -1)]
    F2 = SDF([solid(0, c), *mus]); g_, h_ = Skin(F2, (0, 0, 0)), Skin(F2, (0, 0, 0), back=True)
    lines = [g_.cut("midline", [(0, 4.45), (0, 3.7), (0, 2.7), (0, 1.75)], [.05, .08, .07, .05], c, .7, .04), h_.cut("spine", [(0, 4.7), (0, 3.6), (0, 2.4), (0, 1.3)], .10, c, .7, .05), g_.cut("pec_line", [(.14, 3.42), (.62, 3.22), (1.18, 3.34), (1.52, 3.72)], .065, c, .7, .04, mirror="x"),
             g_.cut("rib_arch", [(.20, 3.14), (.60, 2.98), (.92, 2.58), (.98, 2.05)], .060, c, .65, .04, mirror="x"), g_.cut("groin", [(1.48, 1.38), (1.10, .98), (.70, .66), (.40, .50)], .065, c, .7, .04, mirror="x"), ball("navel", [0, 1.60, z(0, 1.60)+.04], [.16, .20, .24], d, mode="sub", blend=.04)]
    nip = [ball("nipple", R(g_.hit([(1.02, 3.78)])[0][0]), [.12, .12, .10], l, blend=.02, mirror="x")]
    def cuts(g, col): return grp("cuts", [S("cylinder", "neck", [0, 5.5, -.10], [2*(.80+g), 3, 2*(.78+g)], col), ball("neck_scoop", [0, 5.35, .95], [2*(.88+g), 2*(.86+g), 2.2], col, blend=.10), S("cylinder", "arm", [2.90, 4.34, -.04], [2*(1.00+g), 3.2, 2*(.80+g)], col, axis="x", round=.0, mirror="x"),
                              grp("below", [box("b", [0, -1.4+g, 0], [8, 4.6, 8], col), S("cylinder", "apron", [0, 2.42+g, 0], [4.7, 8, 4.4], col, axis="z", mode="sub")])])
    sheet = grp("Sheet", [solid(0, c), *mus, *lines, *nip, cuts(0, c)|{"mode": "sub"}, box("side_seam", [1.2+1, 2, -3], [2, 9, 6], d, mode="seam", blend=.022, mirror="x"), solid(-.09, d, mode="sub")])
    rim = grp("Rim", [cuts(.085, l), cuts(0, l)|{"mode": "sub"}, solid(.075, l, mode="intersect"), solid(-.10, l, mode="sub")])
    # hips flare: a plain border with rivets above the lower edge
    pts = [(0, .52), (.52, .57), (1.00, .74), (1.40, 1.02)]; riv = []
    for s, sk in (("front", g_), ("back", h_)):
        P, N = sk.hit(pts)
        for i, (p, q) in enumerate(zip(P, N)): riv.append(ball(f"rivet_{s}{i}", R(p+q*.01), [.15, .15, .10], l, rotate=euler(basis(V(0, 1, .1), q)), mirror="x" if i else None))
    strap = grp("Shoulder_strap", [solid(.13, l), box("width", [1.09, 5, .1], [.46, 2.6, 2.6], l, mode="intersect", round=.0), box("above", [0, 6.62, .0], [9, 4, 9], l, mode="intersect"), solid(-.02, l, mode="sub"), box("line", [1.09, 5, 0], [.30, 4, 4], d, mode="seam", blend=.018)], mirror="x")
    P, N = f.hit([(1.09, 4.72)]); e = euler(basis(V(0, 1, .1), N[0])); tie = [grp("Tie", [cyl("plate", [0, 0, .12], .17, .10, l, axis="z", round=.4), cyl("knob", [0, 0, .20], .085, .14, c, axis="z", round=.6)], at=R(P[0]), rotate=e, mirror="x")]
    side = []                                                    # loops on both edges of the open sides
    for i, y in enumerate((1.75, 2.75)):
        P, N = F.hits([[4, y, 0]], [[-1, 0, 0]]); x = P[0][0]
        side.append(grp(f"Hinge{i}", [cyl("knuckle", [x+.05, y, 0], .085, .46, l, round=.25), cyl("cut", [x+.05, y, 0], .2, .03, d, mode="seam", blend=.02), box("leaf", [x-.02, y, 0], [.10, .34, .62], l, round=.2)], mirror="x"))
    return dict(about="Muscle cuirass, drawn at 10 units to the metre. Mass: chest, waist, flared hips and shoulders blended into one body; muscles are flattened masses set on its surface. Cut: hollow inside, one cutter for neck, arms and the curved lower edge; the same cutter grown gives the raised rim. "
                "Joints: a seam down each side between breast and back plate, with hinges. Trim: shoulder straps are the body's own surface, raised and clipped to a strip. Repeats: rivets. Symmetry: x.",
                tags=T("breastplate", ["cuirass", "muscle cuirass", "chest armour", "bronze armour", "armour"], "held", {"Bronze": M("bronze", "polished", hollow=True)}, ("battlefield", "arena"), style=["classical", "military"]), layers=[L("Bronze", scaled([sheet, rim, *riv, strap, *tie, *side], -.02), .35, .85)])


@design("tableware/rhyton_ram")
def rhyton_ram():
    c, d, k_ = CLAY, CLAY_D, "#6b3821"
    body = Tube([(0, 2.50, -.61, .545), (0, 2.05, -.65, .535), (0, 1.50, -.55, .515), (0, 1.05, -.18, .480), (0, .92, .30, .430), (0, .93, .62, .36)], ref=(1, 0, 0))
    z0 = -.60; prof = [(.560, 2.10), (.585, 2.30), (.600, 2.50), (.610, 2.66), (.650, 2.80), (.730, 2.92), (.790, 3.00), (.795, 3.05), (.770, 3.08)]; ym = 2.6
    cup = [body.shape("horn", c), *[spl(f"flute{i}", [(*body.on(u, a, (.050 if j in (0, 5) else .022))[0], .055) for j, u in enumerate((.15, .26, .38, .52, .66, .78))], "#a9572f", .012, mode="sub") for i, a in enumerate(np.arange(0, 360, 30)+15)],
           lathe("mouth", [0, ym, z0], [[r_, y-ym] for r_, y in prof], c), *[cyl(f"ring{i}", [0, y, z0], r_, .075, c, round=.9) for i, (y, r_) in enumerate(((2.12, .625), (2.20, .610), (2.70, .665)))]]
    # an ivy branch round the neck: a wave with a leaf in every bend
    vine = spl("vine", [(.590*math.sin(a), 2.45+.085*math.cos(5*a), z0+.590*math.cos(a), .030) for a in np.linspace(0, 2*math.pi, 41)], c, 0)
    leaves = [grp("Ivy_"+n, [grp("ring", [grp("one", [grp("leaf", [ball("lobe", [.048, .030, 0], [.080, .16, .07], c, rotate=[0, 0, -62], mirror="x"), ball("tip", [0, -.045, 0], [.10, .24, .07], c, blend=.015)], at=[0, s_*.04, .605], rotate=[0, 0, 0 if s_ > 0 else 180])], rotate=[0, a, 0])], repeat=rad(5, 0))], at=[0, 2.45, z0]) for n, s_, a in (("low", -1, 0), ("high", 1, 36))]
    bore = lathe("bore", [0, 2.4, z0], [[.10, -.75], [.36, -.60], [.46, -.2], [.50, .20], [.56, .38], [.66, .52], [.71, .60], [.72, .80]], k_, mode="sub")
    foot = [lathe("Foot", [0, .32, .02], [[.52, -.32], [.53, -.26], [.47, -.20], [.34, -.10], [.27, .06], [.30, .24], [.40, .40]], c, blend=.06), cyl("foot_line", [0, .10, .02], .6, .02, d, mode="seam", blend=.012), ball("foot_hollow", [0, -.10, .02], [.80, .40, .80], d, mode="sub")]
    # the ram
    m = [ball("skull", [0, .98, .74], [.78, .74, .86], c), spl("muzzle", [(0, 1.00, .84, .315), (0, .86, 1.14, .262), (0, .68, 1.42, .205), (0, .56, 1.56, .160)], c, .08), ball("nose_arch", [0, 1.03, 1.13], [.34, .30, .62], c, blend=.08, rotate=[28, 0, 0]), ball("jowl", [.185, .76, .86], [.28, .44, .50], c, blend=.07, mirror="x"),
         spl("jaw", [(0, .66, .86, .20), (0, .54, 1.18, .145), (0, .46, 1.42, .110)], c, .05), ball("throat", [0, .70, .56], [.62, .60, .60], c, blend=.12), ball("socket", [.330, .99, 1.02], [.18, .20, .24], c, mode="sub", blend=.05, mirror="x")]
    sd = lambda n, pts, r_, **k: (lambda P: spl(n, [(*p, r_) for p in P], k.pop("c", d), k.pop("blend", .008), mirror="x", **k))(SDF(m).hits([[3, y, z] for z, y in pts], [[-1, 0, 0]]*len(pts))[0])
    P, N = SDF(m).hits([[3, .995, 1.02]], [[-1, 0, 0]]); ex = P[0][0]; en = euler(basis(V(0, 1, 0), unit(N[0]+V(.4, 0, .25))))
    eye = [grp("Eye", [ball("ball", [0, 0, .0], [.185, .150, .15], c), spl("lid_top", [(-.11, -.015, .035, .026), (-.05, .072, .050, .030), (.05, .072, .050, .030), (.11, -.005, .03, .026)], c, .006), spl("lid_low", [(-.11, -.015, .035, .020), (0, -.070, .055, .022), (.11, -.005, .03, .020)], c, .006), cyl("pupil", [0, .004, .085], .026, .06, k_, axis="z", mode="sub")], at=R(P[0]+V(-.010, 0, 0)), rotate=en, mirror="x")]
    face = [*m, sd("mouth", [(1.52, .50), (1.38, .545), (1.20, .605), (1.06, .66)], .022, mode="sub"), sd("nostril", [(1.555, .64), (1.49, .675), (1.43, .655)], .030, mode="sub"), sd("brow", [(.86, 1.12), (1.00, 1.155), (1.14, 1.09)], .055, c=c, blend=.03), box("lip", [0, .56, 1.75], [.022, .24, .14], d, mode="sub")]
    a0 = 1.45; H_ = [(.13+.62*t**.62, .90+(.36+.10*min(1, 4*t)-.28*t)*math.sin(a0+7.6*t), .56+(.36+.10*min(1, 4*t)-.28*t)*math.cos(a0+7.6*t), .165*(1-t)**.75+.035) for t in np.linspace(0, 1, 13)]
    Hn = Tube(H_, ref=(1, 0, 0)); horn_ = [grp("Horn", [Hn.shape("core", c), *[Hn.band(f"ridge{i}", u, .060*(1-.5*u), .024*(1-.4*u), c, round=.9) for i, u in enumerate(np.linspace(.09, .93, 14))]], mirror="x")]
    wool = []; Fm = SDF(m)
    for i, (x, y) in enumerate(((0, 1.30), (.13, 1.27), (.07, 1.20), (.0, 1.13), (.18, 1.17))):
        q, nn = Fm.hits([[x, y+.6, 2.2]], [unit((0, -.5, -1.2))]); wool.append(grp(f"Curl{i}", [ball("knob", [0, 0, 0], [.155, .155, .13], c), spl("coil", [(.048*(1-.7*t)*math.cos(8*t), .048*(1-.7*t)*math.sin(8*t), .066, .014) for t in np.linspace(0, 1, 8)], d, 0, mode="sub")], at=R(q[0]), rotate=euler(basis(V(0, 1, 0), nn[0])), mirror="x" if x else None))
    all_ = [grp("Body", [*cup, *foot, grp("Head", face, blend=.07), bore]), vine, *leaves, *eye, *horn_, *wool]
    return dict(about="Drinking horn that ends in a ram's head, drawn at 10 units to the metre. Mass: one bent, tapering horn that flares to a round mouth; the head is blended onto its end. Cut: the bore, twelve flutes that follow the bend, mouth and nostrils. Repeats: ivy leaves round the neck, ridges on the horns. "
                "Symmetry: x for the head. Added: a small turned foot under the bend, on which it stands.",
                tags=T("rhyton", ["drinking horn", "ram cup", "ram's head cup", "cup", "goblet"], "surface", {"Terracotta": M("terracotta", hollow=True)}, ("home", "festival"), depicts="ram", sockets={"wine": {"for": "wine", "at": R([0, .285, z0*.1]), "size": .11}}),
                layers=[L("Terracotta", scaled(all_), .6)])


@design("statues/statue_owl")
def statue_owl():
    c, d, l = MARBLE, "#a39d90", "#e6e3dc"; T_ = 12
    base = [box("plinth", [0, .36, -.12], [2.9, .72, 3.3], c, round=.05), box("plinth_line", [0, .54, 0], [4, .07, 4], d, mode="seam", blend=.035), cyl("drum", [0, .84, 0], 1.28, .30, c, round=.35)]
    y0 = .98; hd = grp("Head_mass", [ball("skull", [0, 0, 0], [2.30, 1.72, 1.96], c), ball("crown", [.44, .56, .16], [.86, .62, .92], c, blend=.22, mirror="x"), ball("bib", [0, -.62, .30], [1.70, .80, 1.35], c, blend=.25)], at=[0, 4.72, .26], rotate=[4, T_, 0])
    body = [ball("trunk", [0, 2.86, -.10], [2.46, 3.50, 2.34], c, rotate=[-9, 0, 0]), ball("breast", [0, 3.20, .42], [1.95, 2.10, 1.60], c, blend=.30), ball("rump", [0, 1.95, -.62], [1.70, 1.90, 1.50], c, blend=.35), hd | {"blend": .38}]
    wings = [ball("wing", [1.05, 2.78, -.42], [.62, 3.30, 1.62], c, rotate=[24, -8, -7], blend=.06, mirror="x")]
    C = Coat([*body, *wings], (0, -.10), 8); B = Coat(body, (0, -.10), 8)
    def plume(n, K_, az, y, w, h, t, tip=10, turn=0, m=True, col=c, up=.25):
        """A feather lying on the bird: a flat almond, its lower end lifted, a shaft line cut in it."""
        P, N = K_.at(az, y); z_ = N[0]; u = unit(V(0, 1, 0)-z_*z_[1]); M_ = np.column_stack([np.cross(u, z_), u, z_])@rot((0, 0, turn))@rot((-tip, 0, 0))
        return put(n, M_, P[0]+z_*t*up, [ball("vane", [0, 0, 0], [w, h, t], col), ball("point", [0, -h*.30, 0], [w*.62, h*.62, t*.9], col, blend=.02), box("shaft", [0, -h*.10, t*.52], [.035, h*.75, t*.30], d, mode="sub")], **({"mirror": "x"} if m else {}))
    fe = []
    for i, (y, w, h, azs) in enumerate(((3.62, .46, .66, (0, 27, 54)), (3.16, .50, .72, (14, 41)), (2.70, .52, .76, (0, 28, 54)), (2.24, .52, .76, (14, 40)), (1.82, .48, .68, (0, 27)))):
        fe += [plume(f"breast{i}{j}", B, a, y, w, h, .20, 9, 0, a > 0) for j, a in enumerate(azs)]
    # wings: three rows of coverts, then long flight feathers that run back to the tail
    for i, (y, azs, w, h, tr) in enumerate(((3.72, (66, 88, 108), .58, .86, -14), (3.18, (66, 86, 106, 124), .58, .92, -18))): fe += [plume(f"covert{i}{j}", C, a, y, w, h, .24, 9, -tr, True) for j, a in enumerate(azs)]
    for j, (a0, y0_, a1, y1) in enumerate(((72, 2.84, 100, 1.72), (86, 2.82, 116, 1.52), (100, 2.80, 132, 1.36), (112, 2.80, 146, 1.32), (123, 2.76, 158, 1.36))):
        fe.append(C.lay(f"flight{j}", [(a0, y0_), ((a0*2+a1)/3-1, (y0_*2+y1)/3), ((a0+2*a1)/3, (y0_+2*y1)/3), (a1, y1)], [.12, .175, .165, .05], c, lift=[-.02, .02, .03, .03], blend=.012, mirror="x"))
    fe += [plume(f"back{i}{j}", B, a, y, .52, .80, .20, 8, 0, a < 180) for i, (y, azs) in enumerate(((3.86, (163,)), (3.34, (180, 154)), (2.82, (166,)), (2.32, (180, 156)))) for j, a in enumerate(azs)]
    tail = [grp("Tail", [ball(f"tail{i}", [x, 1.56, -1.14-.04*i], [.44, 1.70, .26], c, rotate=[24, x*22, x*14], blend=.02, **({"mirror": "x"} if x else {})) for i, x in enumerate((0, .30, .56))])]
    # head: two shallow dishes with a ray of short cuts round big eyes, brows that meet over the beak
    H = SDF([ball("skull", [0, 0, 0], [2.30, 1.72, 1.96], c), ball("crown", [.44, .56, .16], [.86, .62, .92], c, blend=.22, mirror="x")]); ex, ey = .50, .02; P, N = H.hits([[ex, ey, 5]], [[0, 0, -1]]); E_ = euler(basis(V(0, 1, 0), unit(N[0]+V(0, 0, .8)))); o = P[0]
    eye = grp("Eye_disc", [ball("dish_rim", [0, 0, -.06], [1.14, 1.14, .34], c), ball("dish", [0, 0, .20], [1.02, 1.02, .42], c, mode="sub"), box("rays", [0, 0, .02], [.045, .22, .30], d, mode="sub", repeat=rad(18, .40, "z")), ball("ball", [0, 0, -.04], [.62, .62, .52], l), grp("lid", [cyl("o", [0, 0, .04], .345, .16, c, axis="z", round=.5), cyl("i", [0, 0, .04], .255, 1, c, axis="z", mode="sub")]),
                              grp("iris", [cyl("o", [0, 0, .20], .175, .30, d, axis="z"), cyl("i", [0, 0, .20], .135, 1, d, axis="z", mode="sub")], mode="sub"), cyl("pupil", [0, 0, .28], .060, .22, d, axis="z", mode="sub")], at=R(o), rotate=E_, mirror="x")
    zf = lambda x, y: float(H.hits([[x, y, 5]], [[0, 0, -1]])[0][0, 2]); face = [eye, spl("brow", [(.03, -.06, zf(.03, -.06)+.16, .115), (.20, .34, zf(.2, .34)+.10, .125), (.56, .62, zf(.56, .62)+.03, .120), (.92, .74, zf(.80, .70)-.12, .055)], c, .03, mirror="x"),
            spl("beak", [(0, .04, zf(0, 0)+.05, .130), (0, -.14, zf(0, -.1)+.20, .125), (0, -.32, zf(0, -.3)+.24, .085), (0, -.46, zf(0, -.4)+.18, .035)], c, .02), box("beak_line", [.09, -.24, zf(0, -.2)+.14], [.05, .28, .025], d, mode="sub", rotate=[-24, 0, 0], mirror="x")]
    head = grp("Face", face, at=[0, 4.72, .26], rotate=[4, T_, 0])
    nk = [grp("Head_feathers", [plume(f"cap{i}", Coat([hd], (0, .2), 8), a, y, .40, .52, .15, 7, 0, False) for i, (a, y) in enumerate(((100, 4.95), (130, 4.95), (160, 4.95), (190, 4.95), (220, 4.95), (250, 4.95), (85+30, 4.52), (145, 4.52), (175, 4.52), (205, 4.52), (235, 4.52), (150, 5.25), (185, 5.25), (220, 5.25)))])]
    legs = [grp("Leg", [spl("thigh", [(.52, 1.92, .30, .42), (.52, 1.42, .44, .33), (.52, 1.12, .46, .24)], c), *[spl(f"tuft{i}", [(.52+x, 1.62, .66-abs(x)*.5, .09), (.52+x*1.1, 1.36, .74-abs(x)*.5, .11), (.52+x*1.0, 1.12, .72-abs(x)*.5, .05)], c, .01) for i, x in enumerate((-.17, .0, .17))],
                       *[spl(f"toe{i}", [(.52+x*.35, 1.10, .58, .135), (.52+x*.8, 1.12, .86, .135), (.52+x*1.1, 1.04, 1.06, .115)], c, .02) for i, x in enumerate((-.30, 0, .30))], *[spl(f"claw{i}", [(.52+x*1.12, 1.08, 1.08, .075), (.52+x*1.22, 1.04, 1.21, .055), (.52+x*1.26, .93, 1.27, .022)], d, 0) for i, x in enumerate((-.30, 0, .30))]], mirror="x", blend=.10)]
    return dict(about="Little owl of Athena in marble, drawn at 10 units to the metre. Mass: trunk, breast and a broad round head blended into one stone, folded wings laid on it. Cut: two dished eye discs with rays, iris and pupil rings, a shaft line in every feather. "
                "Repeats: breast feathers in staggered rows, coverts, five flight feathers a side. Symmetry: x for the body; the head is turned a little. Added: brows that meet over the hooked beak, feathered legs with claws, a square plinth with a drum.",
                tags=T("statue", ["owl statue", "owl of athena", "marble owl", "stone bird"], "ground", {"Marble": M("marble", "carved")}, ("temple", "garden", "library"), depicts="owl"),
                layers=[L("Marble", scaled([*base, grp("Body", body), grp("Wings", wings), *legs, *fe, *tail, *nk, head]), .6)])


@design("statues/bust_philosopher")
def bust_philosopher():
    c, d = MARBLE, "#a39d90"; P = Person(H=2.36, sex="m", build=1.02, head=(3, 0, 0), chest=(0, 0, 0)); hs = P.hs
    face = P.face(c, lip=c, eye=c, dark=d, white=c, age=1.0, brow=1.7, lips=.85, nose_w=1.12, smile=-.25, eye_h=.95, cheeks=1.05)
    F0 = SDF([x for x in face[0]["children"] if x.get("mode") != "sub" and x["name"] not in ("Eye", "Ear", "lash")][:14]); zf = lambda x, y: float(F0.hits([[x, y, 1.6]], [[0, 0, -1]])[0][0, 2])
    wr = [spl(f"forehead{i}", [(0, y, zf(0, y)+.010, .013), (.09, y+.014, zf(.09, y+.014)+.009, .014), (.19, y+.004, zf(.19, y)+.012, .010)], c, .012, mirror="x", mode="sub") for i, y in enumerate((.675, .725))]+[spl("frown", [(.030, .592, zf(.03, .592)+.012, .012), (.036, .640, zf(.036, .64)+.009, .012)], c, .008, mirror="x", mode="sub"), spl("bag", [(.075, .440, zf(.075, .44)+.010, .010), (.140, .418, zf(.14, .418)+.007, .012), (.205, .440, zf(.205, .44)+.010, .010)], c, .010, mirror="x", mode="sub")]
    cap = [ball("cap", [0, .665, -.085], [.70, .74, .87], c), ball("nape", [0, .36, -.24], [.56, .56, .48], c, blend=.06)]; Fc = SDF([*cap, ball("temple", [0, .52, -.02], [.66, .62, .62], c, blend=.05)]); o = V(0, .60, -.08)
    def lock(n, pts, r, F=Fc, o=o, lift=.30, groove=True, m=True, blend=.006):
        """A comma-shaped lock from (angle from the crown, azimuth) places, with one line down its back."""
        q = dens(pts, 2); D_ = [V(math.sin(math.radians(t))*math.sin(math.radians(a)), math.cos(math.radians(t)), math.sin(math.radians(t))*math.cos(math.radians(a))) for t, a in q]
        P_, N_ = F.hits([o+v*2 for v in D_], [-v for v in D_]); w = [r*x for x in np.interp(np.linspace(0, 1, len(q)), (0, .3, .65, 1), (.55, 1.05, .95, .30))]; mm = {"mirror": "x"} if m else {}
        out = [spl(n, [(*(p+nn*x*lift), x) for p, nn, x in zip(P_, N_, w)], c, blend, **mm)]
        if groove: out.append(spl(n+"_line", [(*(p+nn*(x*(lift+1.02))), max(.0085, x*.20)) for p, nn, x in list(zip(P_, N_, w))[1:-1]], d, .004, mode="sub", **mm))
        return out
    rng = np.random.default_rng(3); hair = []; j_ = lambda s: rng.uniform(-s, s)
    for t0, t1, azs, r, sw in ((4, 40, (15, 62, 110, 160), .068, 34), (32, 74, (38, 66, 95, 124, 153), .070, -30), (64, 104, (74, 96, 118, 140, 163), .068, 32), (96, 134, (108, 130, 152, 172), .062, -24)):
        for i, a in enumerate(azs): b = a+j_(5); s_ = sw*(1 if i % 2 else .7); hair += lock(f"lock{t0}_{i}", [(t0+j_(3), b-s_*.5), (t0*.6+t1*.4, b-s_*.1), (t0*.2+t1*.8, b+s_*.35), (t1+j_(3), b+s_*.05)], r*rng.uniform(.92, 1.08))
    for i, (a, t1, s_) in enumerate(((-30, 63, 14), (-12, 66, 13), (7, 64, -12), (25, 65, -14), (43, 68, -12), (-47, 69, 12))): hair += lock(f"fringe{i}", [(30, a*.8), (44, a-s_*.4), (56, a+s_*.4), (t1, a+s_*1.3)], .056, m=False)
    # beard: a full mass under the lip, long S-shaped locks in three tiers, the moustache over it
    bm = [ball("chin_mass", [0, 0, .225], [.42, .52, .44], c), ball("jaw_mass", [.16, .175, .11], [.24, .46, .42], c, blend=.08, mirror="x"), ball("sideburn", [.265, .40, .06], [.11, .34, .20], c, blend=.05, mirror="x")]; Fb = SDF(bm); ob = V(0, .22, .06)
    def bl(n, pts, r, m=True, lift=.28, groove=True):
        """A beard lock through front/side places (azimuth about the jaw, y)."""
        q = dens(pts, 2); D_ = [V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for a, y in q]; P_, N_ = Fb.hits([V(0, y, .06)+v*2 for v, (a, y) in zip(D_, q)], [-v for v in D_]); w = [r*x for x in np.interp(np.linspace(0, 1, len(q)), (0, .3, .7, 1), (.55, 1.05, .90, .32))]; mm = {"mirror": "x"} if m else {}
        out = [spl(n, [(*(p+nn*x*lift), x) for p, nn, x in zip(P_, N_, w)], c, .006, **mm)]
        return out+([spl(n+"_line", [(*(p+nn*(x*(lift+1.02))), max(.0085, x*.2)) for p, nn, x in list(zip(P_, N_, w))[1:-1]], d, .004, mode="sub", **mm)] if groove else [])
    beard = [grp("mass", bm)]
    for n, rows in (("side", ((88, .44, .28, 10), (80, .33, .15, -12), (64, .27, .08, 11), (96, .24, .07, -9), (47, .21, .02, -10))), ("low", ((74, .10, -.07, 10), (54, .06, -.13, -11), (36, .08, -.16, 10)))):
        for i, (a, ya, yb, s_) in enumerate(rows): beard += bl(f"{n}{i}", [(a, ya), (a-s_*.7, ya*.65+yb*.35), (a+s_*.6, ya*.3+yb*.7), (a+s_*.1, yb)], .052)
    for i, (a, ya, yb, s_) in enumerate(((-24, .125, -.10, 8), (-8, .14, -.18, -7), (9, .135, -.20, 8), (25, .12, -.12, -9), (-17, .0, -.225, -6), (17, .0, -.21, 7))): beard += bl(f"chin{i}", [(a, ya), (a-s_*.7, ya*.65+yb*.35), (a+s_*.7, ya*.3+yb*.7), (a, yb)], .050, m=False)
    mz = [spl("moustache", [(.020, .292, zf(.02, .285)+.012, .026), (.075, .272, zf(.075, .27)+.014, .038), (.140, .215, zf(.13, .215)+.022, .036), (.178, .130, .335, .024), (.165, .060, .345, .011)], c, .008, mirror="x"), spl("moustache_line", [(.055, .286, zf(.055, .28)+.048, .009), (.110, .248, zf(.11, .245)+.058, .009), (.155, .180, zf(.14, .2)+.054, .009)], d, .004, mode="sub", mirror="x"),
          spl("lip_tuft", [(0, .148, .385, .022), (0, .105, .415, .034), (.006, .05, .430, .018)], c, .008)]
    y0 = .085; k = P.k; oc = P.chest_[0]; low = oc[1]+.165*k; mid = low+.02; body = P.torso(c, arms=False, hips=False, waist=.6)
    o_, Mc = P.chest_; cx = lambda *p: R(P.on("chest", p))
    body += [ball("shoulder", cx(.165, .318, -.016), R([.17*k, .15*k, .15*k]), c, blend=.04, mirror="x"), *P.neck(c), *[spl(f"sterno{m}", [(*P.on("chest", (.018*m, .345, .055)), .013*k), (*(P.on("chest", (.035*m, .39, .035))*.5+P.on("head", (.18*m, .20, .02))*.5), .018*k), (*P.on("head", (.23*m, .36, -.10)), .018*k)], c, .02) for m in (1, -1)],
             spl("clavicle", [(*P.on("chest", (.018, .338, .062)), .013*k), (*P.on("chest", (.085, .350, .056)), .012*k), (*P.on("chest", (.150, .358, .012)), .014*k)], c, .018, mirror="x"), spl("sternum", [(*P.on("chest", (0, .31, .135)), .012*k), (*P.on("chest", (0, .25, .142)), .016*k), (*P.on("chest", (0, .18, .142)), .016*k)], c, .015, mode="sub")]
    zc = oc[2]; clip = [grp("cut_outline", [S("cylinder", "round", R([0, low+.215, zc]), R([.415, .8, .41]), c, axis="z"), box("up", R([0, low+.62, zc]), [.415, .80, .8], c)], mode="intersect"), box("arm_cut", R([.282, low+.2, zc]), [.17, .9, .9], c, rotate=[0, 0, -7], mode="sub", mirror="x"),
            ball("back_hollow", R([0, low+.02, zc-.22]), [.30, .34, .30], d, mode="sub")]
    yt = low+.012; socle = [lathe("Socle", [0, 0, 0], [[r_, y] for r_, y in ((.118, -.11), (.120, -.090), (.112, -.082), (.082, -.070), (.066, -.050), (.062, -.030), (.074, -.012), (.082, -.004), (.080, .012), (.070, .03))], c), box("Block", [0, -.128, 0], [.26, .046, .24], c, round=.08)]
    fig = [grp("Chest", [*body, *clip]), P.headgrp("Head", [*face[0]["children"], *wr], blend=.03), P.headgrp("Hair", [grp("cap", [*cap, ball("face_cut", [0, .36, .44], [.63, .90, .66], c, mode="sub", blend=.015), box("low", [0, -.36, 0], [2, 1, 2], c, mode="sub", blend=.02)]), *hair]), P.headgrp("Beard", [*beard, *mz]), grp("Foot", socle, at=R([0, yt-.0, zc]))]
    return dict(about="Bearded head in marble. Mass: head, neck and a chest cut off at the arms, blended as one stone, on a small turned socle. Cut: one round outline for the chest, eyelids, mouth, brow lines, a line down the back of every lock. "
                "Repeats: comma locks in four tiers round the crown and three tiers of beard, mirrored, with an uneven fringe and chin so that it does not look folded. Added: moustache, block.",
                tags=T("bust", ["philosopher", "marble bust", "greek bust", "stone head", "sculpture"], "surface", {"Marble": M("marble", "carved")}, ("library", "school", "palace"), depicts="man"),
                layers=[L("Marble", [grp("All", fig, at=R([0, -(yt-.151)*.82, -zc*.82]), size=.82)], .6)])


# ---------------------------------------------------------------- the discus thrower
@design("statues/statue_discus")
def statue_discus():
    c, d = MARBLE, "#a39d90"; yp = .13
    pose = dict(pelvis=dict(at=(-.03, 0), drop=.20, rot=(6, 52, -24)), chest=(10, 14, -50), head=(4, -38, -34), feet=dict(R=dict(at=(.10, .03), yaw=74), L=dict(at=(-.40, -.10), yaw=70, heel=58)), knees=dict(R=(1, 0, .30), L=(1, -.2, .10)))
    q = Person(H=1.72, sex="m", build=1.0, **pose); sR, sL, kR = q.J["shoulderR"], q.J["shoulderL"], q.J["kneeR"]
    F = unit((-.86, .44, -.26)); hands = dict(R=dict(at=sR+unit((-.93, .30, -.30))*.50, fwd=F, palm=(-.10, .20, 1), pose="rest"), L=dict(at=kR+V(.015, .125, .125), fwd=(.10, -.95, .10), palm=(.0, .1, -1), pose="rest"))
    P = Person(H=1.72, sex="m", build=1.0, **pose, hands=hands, elbows=dict(R=(.2, .1, -1), L=(.5, -.2, .9))); P.report(); k = P.k
    b, cuts = nude(P, c, d); wr, Mh, Lh, _ = P.hand_["R"]; n = Mh[:, 2]; dc = wr+Mh[:, 1]*.165+n*.054
    disc = put("Discus", basis(n, Mh[:, 1]), dc, [cyl("disc", [0, 0, 0], .118, .034, c, round=.55), cyl("ring", [0, 0, 0], .072, .1, d, mode="seam", blend=.004)])
    st = lambda *p: p; tx, tz = -.13, -.05
    stump = [grp("Stump", [spl("trunk", [(tx-.02, .06, tz, .118), (tx, .16, tz, .092), (tx+.01, .40, tz-.005, .082), (tx+.045, .66, tz, .078)], c), *[spl(f"root{i}", [(tx, .12, tz, .055), (tx+.11*math.cos(a), .045, tz+.11*math.sin(a), .048), (tx+.19*math.cos(a), .0, tz+.19*math.sin(a), .030)], c, .03) for i, a in enumerate((.5, 1.9, 3.3, 4.9))],
              *[grp(f"stub{i}", [rod("stub", p, p2, r_, c), rod("cut", V(p2)-(V(p2)-V(p))*.10, V(p2)+(V(p2)-V(p))*.2, r_*.62, d, mode="sub")], blend=.02) for i, (p, p2, r_) in enumerate((((tx, .30, tz), (tx-.10, .38, tz+.115), .040), ((tx, .46, tz), (tx-.13, .52, tz-.02), .034)))],
              *[spl(f"bark{i}", [(tx+.115*math.cos(a), .03, tz+.115*math.sin(a), .010), (tx+.094*math.cos(a+.2), .20, tz+.094*math.sin(a+.2), .013), (tx+.008+.085*math.cos(a+.1), .36, tz+.085*math.sin(a+.1), .012), (tx+.02+.084*math.cos(a+.35), .50, tz+.084*math.sin(a+.35), .010)], d, .008, mode="sub") for i, a in enumerate(np.linspace(0, 5.6, 8))]])]
    wrap = hip_wrap(P, c, d, hem=-.235, knot=70, tilt=0, n=4, grow=.012, tail=.20, top=.060, own=True)
    fig = [grp("Body", [*b, *stump, *cuts, *P.hand("R", c), *P.hand("L", c), *P.foot("R", c), *P.foot("L", c)]), disc, wrap, *stone_face(P, c, d), short_hair(P, c, d, n=80, r=.110)]
    base = [box("plinth", [-.10, yp/2, 0], [1.02, yp, .56], c, round=.08), box("plinth_line", [-.10, yp*.80, 0], [2, .016, 2], d, mode="seam", blend=.006)]
    return dict(about="Discus thrower in marble. Mass: one athletic body, bent and wound up: hips turned to the side, chest to the viewer, head back to the disc; all weight on the bent right leg, the left foot trailing on its toes. "
                "Added: a tree stump that carries the stone, a cloth wound round the hips, the discus on the open hand, a low plinth. Repeats: snail curls, folds. Not symmetric. Cut: muscle lines, bark, eyelids.",
                tags=T("statue", ["discus thrower", "discobolus", "athlete statue", "marble statue"], "ground", {"Marble": M("marble", "carved")}, ("garden", "palace", "arena"), depicts="athlete"), layers=[L("Marble", [*base, grp("Figure", fig, at=[0, yp-.004, 0])], .6)])


# ---------------------------------------------------------------- clothed women
def gown(P, c, d, hem=.02, a=.225, b=.185, folds=20, x=0, z=0, seed=3, belt=True, neck=3, sleeves=True, r=(.009, .030), waist=(.150, .118), press=True, ease=1.0):
    """A long belted chiton for P: bodice with gathers from the shoulders and hanging neck folds, short sleeves, a pleated skirt to the ground that shows the forward knee."""
    k = P.k; o, Mc = P.chest_; w = P.J["waist"]; bod = P.torso(c, grow=.010); bod[0]["children"].append(ball("bust2", R([.072*k, .205*k, .075*k]), R([.150*k, .150*k, .135*k]), c, blend=.03, mirror="x")); F = SDF(bod); f = Skin(F, o, Mc, k); g = Skin(F, o, Mc, k, back=True); out = [grp("Bodice", bod)]
    for m in (1, -1):
        for i, (x0, x1) in enumerate(((.118, .030), (.128, .070), (.142, .108))): out.append(f.lay(f"gather{i}", [(x0*m, .325), (x0*m*.92+x1*m*.08, .24), (x1*m*.75+x0*m*.25, .13), (x1*m, .035)], [.007, .013, .013, .009], c, .05, .007))
        out.append(g.lay("back_gather", [(.10*m, .33), (.085*m, .22), (.05*m, .04)], [.008, .014, .009], c, .05, .007))
    for i in range(neck): out.append(f.lay(f"neck{i}", [(-.105+.006*i, .345-.012*i), (-.055, .285-.034*i), (0, .262-.040*i), (.055, .285-.034*i), (.105-.006*i, .345-.012*i)], [.008, .012, .014, .012, .008], c, .25, .006))
    if belt:
        C = Coat(bod, (w[0], w[2])); y = w[1]+.030*k; out += [C.lay("belt", [(q, y) for q in range(0, 361, 30)], .013, c, .006), C.lay("blouse", [(q, y+.030+.006*math.sin(math.radians(q*5))) for q in range(0, 361, 24)], .017, c, 0, blend=.012)]
    if sleeves:
        for s in "LR":
            t = P.arm_tube(s); out += [grp("Sleeve"+s, [spl("sleeve", [(*t.at(u)[:3], t.at(u)[3]+e) for u, e in ((.0, .016), (.16, .022), (.33, .026))], c), *[t.ring(f"fold{i}", u, .013, c, -130, 130, lift=.020, m=6, fade=True, slant=.05) for i, u in enumerate((.10, .20))], t.ring("hem", .335, .012, c, 0, 360, lift=.022, m=8)])]
    q = max((P.leg_tube("L"), P.leg_tube("R")), key=lambda t: t.at(.5)[2]); pr = [spl("thigh", [(*q.at(u)[:3], q.at(u)[3]+.020) for u in (.14, .32, .5, .66)], c)] if press else []
    out.append(skirt("Skirt", c, (w[0], w[1]+.035*k, w[2], waist[0]*k, waist[1]*k), (x, hem, z, a*k, b*k), folds=folds, r=r, seed=seed, ease=ease, depth=.014, inner=0, drift=5, press=pr, press_blend=.05, blend=.010)); return out
def woman_hair(P, c, d, veil=False):
    """Waves swept back from a middle parting to a knot at the nape."""
    h = hair_cap(c, d, grow=.075, strands=5, part=0, line=.775, back=.16, sweep=.95)
    h += [ball("knot", [0, .42, -.56], [.36, .34, .30], c, blend=.04), *[spl(f"wave{i}", [(.02+.02*i, .800+.085*i, .375-.10*i, .036), (.14+.03*i, .770+.075*i, .325-.10*i, .046), (.245+.022*i, .650+.06*i, .20-.10*i, .046), (.300+.015*i, .52+.05*i, .04-.10*i, .038)], c, .012, mirror="x") for i in range(2)]]
    return P.headgrp("Hair", h, blend=.004)


@design("statues/statuette_goddess")
def statuette_goddess():
    c, d = CLAY, CLAY_D; sc = .195; yp = .17
    P = Person(H=1.60, sex="f", build=1.05, head_size=1.06, pelvis=dict(at=(.028, 0), drop=.012, rot=(0, 8, 5)), chest=(-1, -4, -4), head=(2, -10, 3), feet=dict(L=dict(at=(.085, -.01), yaw=12), R=dict(at=(-.110, .085), yaw=-22, heel=10)), knees=dict(R=(-.15, 0, 1), L=(.1, 0, 1)),
               hands=dict(R=dict(at=(-.335, 1.235, .165), fwd=(.05, 1, .10), palm=(.35, 0, 1), pose="hold"), L=dict(at=(.150, .985, .205), fwd=(-.96, -.02, .16), palm=(.1, .2, -1), pose="rest")), elbows=dict(R=(-.5, -1, -.2), L=(1, -.7, -.3)))
    P.report(); k = P.k; dress = gown(P, c, d, hem=-.01, a=.205, b=.175, folds=18, x=-.005, z=.02, neck=3)
    him = hip_wrap(P, c, d, hem=.30, knot=74, tilt=13, n=7, grow=.030, tail=0, top=.115, cone=(.225*k, .190*k, 0, .02))
    t = P.arm_tube("L"); A, B = t.at(.52)[:3], t.at(.86)[:3]; fall = grp("Fall", [spl(f"fall{i}", [(*(A+(B-A)*u+V(0, .035, 0)), .030), (*(A+(B-A)*u+V(.040, -.10, .0)), .032), (*(A*V(.9, 1, .75)+(B-A)*u*V(.55, 1, .7)+V(.050, -.36, .0)), .034), (*(A*V(.9, 1, .6)+(B-A)*u*V(.45, 1, .5)+V(.050, -.66-.07*(i % 2), .0)), .030)], c, .008) for i, u in enumerate((0, .24, .48, .72, .96))])
    over = [t.ring(f"over{i}", u, .024, c, 0, 360, lift=.012, m=7) for i, u in enumerate((.50, .60, .70, .80))]; shoulder = spl("shoulder_fold", [(*P.on("chest", (.10, .30, -.115)), .030*k), (*P.on("chest", (.165, .385, -.01)), .032*k), (*(P.on("chest", (.17, .20, .085))), .030*k), (*t.at(.55)[:3], .045)], c, .01)
    body = [*P.neck(c), *[P.arm_tube(s).shape("arm"+s, c, .02) for s in "LR"], *P.hand("R", c), *P.hand("L", c)]; feet = [*P.foot("L", c), *P.foot("R", c)]
    pol = P.headgrp("Polos", [lathe("crown", [0, 1.17, -.04], [[.350, -.27], [.345, -.16], [.355, -.02], [.395, .14], [.465, .27], [.480, .30]], c), cyl("band", [0, .925, -.04], .372, .055, c, round=.8), cyl("rim", [0, 1.455, -.04], .492, .050, c, round=.8), lathe("hollow", [0, 1.40, -.04], [[.30, -.05], [.42, .12]], d, mode="sub"),
                              grp("leaves", [grp("leaf", [ball("blade", [0, 0, 0], [.170, .40, .085], c), box("vein", [0, 0, .055], [.018, .30, .05], d, mode="sub")], at=[0, 1.19, .368], rotate=[14, 0, 0])], at=[0, 0, -.04], repeat=rad(13, 0))], blend=0)
    locks_ = P.headgrp("Locks", [spl(f"lock{i}", [(.285-.02*i, .34, -.10+.09*i, .055), (.275-.02*i, .12, -.08+.10*i, .060), (.30-.03*i, -.08, -.03+.09*i, .055), (.33-.04*i, -.26, .05+.09*i, .030)], c, .01, mirror="x") for i in range(2)])
    base = [box("plinth", [0, yp/2, .02], [.62, yp, .54], c, round=.06), box("foot", [0, .025, .02], [.68, .05, .60], c, round=.2), box("lip", [0, yp-.015, .02], [.65, .035, .57], c, round=.3)]
    fig = grp("Figure", [grp("Flesh", body), *feet, *dress, him, *over, fall, shoulder, *stone_face(P, c, d, smile=.2), woman_hair(P, c, d), pol, locks_], at=[0, yp-.004, 0])
    return dict(about="Clay figure of a goddess, drawn at life size and scaled down. Mass: a woman standing on her left leg, right knee forward, in a belted pleated dress. Added: a cloak rolled round the hips whose folds hang from the left hip across the lap, its end over the left arm; a tall flaring crown with a ring of leaves; "
                "the right hand raised. Repeats: crown leaves, pleats. Cut: the crown is hollow, eyelids, hair lines. Not symmetric.",
                tags=T("figurine", ["goddess", "terracotta figurine", "clay statuette", "greek goddess", "votive figure"], "surface", {"Terracotta": M("terracotta", hollow=True)}, ("temple", "shrine", "home"), depicts="goddess"), layers=[L("Terracotta", [grp("Scaled", [*base, fig], size=sc)], .8)])


@design("statues/statue_kore")
def statue_kore():
    c, d = "#ded8ca", "#a39d8d"; RED, BLUE, OCH = "#a4402f", "#3d5f82", "#a9834f"; yp = .12
    P = Person(H=1.58, sex="f", build=1.04, head_size=1.05, pelvis=dict(at=(0, 0), drop=.004), chest=(-1, 0, 0), head=(0, 0, 0), feet=dict(L=dict(at=(.075, .075), yaw=3), R=dict(at=(-.075, -.02), yaw=-3)),
               hands=dict(R=dict(at=(-.165, 1.045, .300), fwd=(.06, .10, 1), palm=(.15, 1, -.1), pose="hold"), L=dict(grip=(.265, .735, .075), along=(-.35, .2, 1), r=.020, fwd=(0, -1, .1))), elbows=dict(R=(-.35, -1, -.5), L=(.6, 0, -1)))
    P.report(); k = P.k; w = P.J["waist"]; dress = gown(P, c, d, hem=.055, a=.200, b=.165, ease=.45, folds=24, x=0, z=.02, neck=0, r=(.009, .020), waist=(.142, .112), press=True, seed=5, sleeves=True)
    sk = dress[-1]; sk["children"] += [box("border_low", [0, .085, .02], [2, .030, 2], RED, mode="seam", blend=.010), box("border_high", [0, .150, .02], [2, .030, 2], BLUE, mode="seam", blend=.007)]
    C = Coat([x for x in sk["children"] if x.get("mode") not in ("seam", "intersect")], (w[0], .01)); h = P.hand_["L"][3]["grip"]
    stripe = [C.lay(f"stripe{i}", [(a, w[1]-.02), (a*.9, .70), (a*.8, .45), (a*.75, .19)], .011, BLUE, .001) for i, a in enumerate((-11, 11))]
    pull = grp("Pulled_folds", [spl("held", [(h[0]+.030, h[1]-.016, h[2]-.080, .017), (*h, .021), (h[0]-.030, h[1]+.014, h[2]+.075, .024)], c), *[spl(f"pull{i}", [(h[0]-.012, h[1]+.01-.012*i, h[2]-.01, .017), *[(*(C.at(a1, y1, .004)[0][0]*t_+V(h[0], h[1], h[2])*(1-t_)-V(0, .02*t_, 0)), .021) for t_ in (.45,)], (*C.at(a1, y1, .004)[0][0], .020), (*C.at(a1-6, .07, .000)[0][0], .018)], c, .008) for i, (a1, y1) in enumerate(((74, .50), (58, .44), (42, .40), (26, .36), (92, .52), (112, .50)))]])
    # short mantle: a painted edge from the right shoulder under the left breast, stepped box pleats below it
    bod = dress[0]["children"]; o, Mc = P.chest_; F = SDF([*bod, sk["children"][0]]); S_ = Skin(F, V(0, o[1], o[2]), np.eye(3), k); edge = [(-.142, .335), (-.095, .262), (-.02, .165), (.07, .085), (.150, .030)]
    neckline = [S_.lay("neckline", [(-.100, .350), (-.070, .312), (0, .288), (.070, .312), (.100, .350)], .0095, RED, .3, 0, 2), S_.lay("neckline_blue", [(-.112, .335), (-.078, .292), (0, .266), (.078, .292), (.112, .335)], .0075, BLUE, .4, 0, 2)]
    mant = [*neckline, S_.lay("mantle_edge", edge, .021, c, .15, 0, 2), S_.lay("edge_red", [(x+.010, y+.018) for x, y in edge], .0085, RED, 2.1, 0, 2), S_.lay("edge_blue", [(x-.008, y-.016) for x, y in edge], .0085, BLUE, 2.1, 0, 2)]
    ends = []; E = dens(edge, 3)[1:-1]
    for i, (x, y) in enumerate(E):
        ln = (.44, .39, .34, .29, .24, .29, .34, .39, .33, .27, .21)[i % 11]; yb = y-ln; ends.append(S_.lay(f"pleat{i}", [(x, y-.01), (x-.004, (y+yb)/2), (x-.004, yb)], [.017, .023, .026], c, [.0, .35, .45], .004, 1)); q = S_.hit([(x-.004, yb+.016)])[0][0]
    # head: long crimped locks, a row of snail curls on the forehead, a painted crown
    crimp = lambda n, pts, r_, m=17, **q: (lambda z: spl(n, [(*p[:3], r_*(1.12 if i % 2 else .74)*(1 if i < m-2 else .7)) for i, p in enumerate(z)], OCH, 0, **q))([Tube([(*V(p), .02) for p in pts]).at(u) for u in np.linspace(0, 1, m)])
    ch = lambda x, y, lift=.020: S_.hit([(x, y)])[0][0]+S_.hit([(x, y)])[1][0]*lift; hd = lambda *p: P.on("head", p); tress = []
    for m in (1, -1):
        for i, (x0, x1) in enumerate(((.052, .045), (.082, .086), (.112, .126))): tress.append(crimp(f"tress{i}", [hd(m*(.31+.012*i), .34, -.05-.05*i), hd(m*(.36+.05*i), .08, -.02-.05*i), ch(m*x0, .318-.012*i, .024), ch(m*(x0+x1)/2, .25, .020), ch(m*x1, .165-.01*i, .020)], .0165))
    back = [grp("Back_hair", [spl(f"fall{i}", [hd4 for hd4 in ((*hd(x*2.2, .55, -.44), .030), (*hd(x*2.6, .20, -.40), .030), (*(P.on("chest", (x*1.05, .30, -.125))), .027), (*(P.on("chest", (x, .12, -.140))), .025), (*(P.on("chest", (x*.9, -.02, -.118))), .018))], OCH, .006) for i, x in enumerate((-.10, -.06, -.02, .02, .06, .10))]+[box("crimps", [0, P.on("chest", (0, .23, 0))[1], -.16], [.6, .018, .6], "#7d5f38", mode="seam", repeat=lin(1, 11, 1, 0, .036, 0), blend=.005)])]
    Fh = SDF([ball("cap", [0, .655, -.080], [.735, .79, .90], c)]); fr = curls("fore", Fh, [(math.sin(a), .30-.10*abs(a), math.cos(a)) for a in np.linspace(-1.05, 1.05, 9)], .095, OCH, "#7d5f38")
    hair = P.headgrp("Hair", [grp("cap", hair_cap(OCH, "#7d5f38", grow=.050, strands=5, part=None, line=.79, back=.20)), *fr], blend=.004)
    crown = P.headgrp("Crown", [grp("tilt", [grp("band", [lathe("o", [0, 0, 0], [[.418, -.09], [.440, .09]], c), lathe("i", [0, 0, 0], [[.36, -.12], [.36, .12]], c, mode="sub")]), cyl("low", [0, -.080, 0], .432, .030, RED, round=.6), cyl("high", [0, .085, 0], .452, .030, RED, round=.6), cyl("bore", [0, 0, 0], .385, 1, c, mode="sub"),
              grp("palms", [ball("palm", [0, 0, .430], [.085, .12, .045], BLUE), ball("bud", [.074, -.02, .424], [.040, .07, .04], RED)], repeat=rad(15, 0))], at=[0, .845, -.075], rotate=[-12, 0, 0])])
    ears = P.headgrp("Earrings", [cyl("disc", [.335, .335, .02], .062, .040, BLUE, axis="x", round=.4, mirror="x"), ball("boss", [.355, .335, .02], [.05, .06, .06], RED, mirror="x")])
    face = stone_face(P, c, d, smile=.6, eye="#6b3a26", lip="#b56a55", brow=.7)
    body = grp("Flesh", [*P.neck(c), *[P.arm_tube(s).shape("arm"+s, c, .02) for s in "LR"], *P.hand("R", c), *P.hand("L", c)]); feet = [*P.foot("L", c), *P.foot("R", c)]
    base = [cyl("plinth", [0, yp/2, .025], .27, yp, c, round=.08), cyl("line", [0, yp*.72, .025], .4, .014, d, mode="seam", blend=.006)]
    t = P.arm_tube("R"); brace = [t.band("bracelet", .90, .022, .006, RED)]
    return dict(about="Archaic maiden in painted marble. Mass: a straight frontal woman, left foot a little forward, in a finely pleated belted dress. Added: a short mantle, its painted edge running from the right shoulder under the left breast with stepped box pleats; the left hand pulls the skirt aside, the right is held out open. "
                "Repeats: pleats, crimped locks three a side, snail curls, crown palmettes. Trim: red and blue lines are seams that follow every pleat of the hem. Not symmetric.",
                tags=T("statue", ["kore", "maiden statue", "archaic statue", "painted marble woman"], "ground", {"Marble": M("marble", "carved", "painted")}, ("temple", "graveyard", "garden"), depicts="woman"),
                layers=[L("Marble", [*base, grp("Figure", [body, *feet, *dress, *stripe, pull, *mant, *ends, *tress, *back, *face, hair, crown, ears, *brace], at=[0, yp-.004, 0])], .6)])


@design("tombs/stele_grave_greek")
def stele_grave():
    c, d = MARBLE, MARBLE_D; g = "#c9c3b6"; W, Dp = .78, .28; y0, y1 = .20, 1.26; zf = Dp/2; zn = -.045
    base = [box("step", [0, .055, 0], [W+.16, .11, Dp+.16], c, round=.05), K.square("base_mould", W/2, [("f", .030, .045), ("o", .030, .042, .016), ("f", .030, .010)], c, b=zf, at=[0, .11, 0])]
    slab = grp("Slab", [box("block", [0, (y0+y1)/2-.01, 0], [W, y1-y0+.02, Dp], c), box("niche", [0, .225+.98/2, zn+.5], [W-.25, .98, 1], g, mode="sub"), box("back_panel", [0, .73, -zf], [W-.16, .86, .03], g, mode="sub"), box("side_panel", [W/2, .73, 0], [.03, .86, Dp-.10], g, mode="sub", mirror="x")])
    pil = [grp("Pilaster", [box("shaft", [0, .72, 0], [.100, 1.0, .030], c, round=.03), box("flutes", [0, .705, .020], [.014, .84, .018], g, mode="sub", round=.4, repeat=lin(3, 1, 1, .028)), box("foot", [0, .235, .006], [.120, .030, .044], c, round=.3), box("foot2", [0, .262, .003], [.110, .020, .036], c, round=.6),
           box("neck", [0, 1.155, .003], [.108, .016, .038], c, round=.5), box("cap1", [0, 1.188, .004], [.110, .030, .040], c, round=.1), box("cap2", [0, 1.215, .010], [.126, .024, .052], c, round=.1)], at=[W/2-.0625, 0, zf+.006], mirror="x")]
    ent = [K.square("Architrave", W/2, [("f", .045, .012), ("f", .012, .022), ("f", .030, .006), ("h", .024, .008, .034), ("f", .026, .050)], c, b=zf, at=[0, y1-.032, 0]), grp("Dentils", [box("dentil", [0, y1+.045, zf+.018], [.024, .022, .030], c, repeat=lin(18, 1, 1, .047))])]
    ya = y1+.103; hw = W/2+.052; rise = .215; ang = math.degrees(math.atan2(rise, hw)); S1 = math.hypot(hw, rise)
    tri = lambda n, dy, dep, z, col, **k: grp(n, [box("bar", [0, 0, 0], [2*hw+.12, 2*rise+.10, dep], col), grp("rake", [grp("r", [box("keep", [0, -.35, 0], [1.5, .7, .6], col)], rotate=[0, 0, -ang])], at=[0, rise+dy, 0], mirror="x", mode="intersect"), box("floor", [0, .25, 0], [1.3, .5, .6], col, mode="intersect")], at=[0, ya, z], **k)
    ped = grp("Pediment", [tri("gable", 0, Dp+.08, 0, c), grp("fields", [tri("field", -.052, .10, zf+.040, g)], at=[0, .022, 0], mode="sub"), grp("field_back", [tri("field", -.052, .05, -zf-.040, g)], at=[0, .022, 0], mode="sub")])
    lip = grp("Rake_lip", [tri("o", .016, Dp+.12, 0, c), grp("i", [tri("in", -.014, 1, 0, c)], at=[0, -.03, 0], mode="sub"), grp("i2", [tri("in", -.014, 1, 0, c)], at=[0, .0, 0], mode="sub")])
    akro = [K.palmette("Akroterion", .17, .150, .060, c, at=[0, ya+rise-.012, -.030], pairs=3), box("akro_foot", [0, ya+rise, 0], [.10, .040, .10], c, round=.1), grp("Corner", [box("post", [0, .030, 0], [.085, .062, .16], c, round=.08), K.palmette("half", .105, .110, .050, c, at=[0, .050, -.025], pairs=2)], at=[hw-.046, ya+.0, 0], mirror="x")]
    zt = zf+.040-.050; orn = [K.rosette("Rosette", .056, .034, c, at=[0, ya+.092, zt-.004], petals=8), grp("Tendril", [spl("stem", [(.055, ya+.060, zt+.004, .012), (.115, ya+.040, zt+.006, .012), (.165, ya+.066, zt+.006, .012), (.205, ya+.052, zt+.006, .0115), (.196, ya+.034, zt+.006, .011)], c, 0), ball("leaf", [.120, ya+.074, zt+.006], [.060, .026, .024], c, rotate=[0, 0, 28]), ball("leaf2", [.245, ya+.036, zt+.004], [.066, .022, .022], c, rotate=[0, 0, -8])], mirror="x")]
    f = .585; P = Person(H=1.60, sex="f", build=1.05, head_size=1.08, pelvis=dict(at=(.025, 0), drop=.012, rot=(0, -10, 5)), chest=(0, -10, -4), head=(8, -30, 2), feet=dict(L=dict(at=(.085, -.01), yaw=16), R=dict(at=(-.115, .070), yaw=-26, heel=12)), knees=dict(R=(-.15, 0, 1), L=(.1, 0, 1)),
               hands=dict(R=dict(at=(-.215, 1.255, .165), fwd=(.10, 1, .02), palm=(.75, 0, .55), pose="hold"), L=dict(at=(.165, .960, .215), fwd=(-.95, -.05, .15), palm=(.1, .3, -1), pose="rest")), elbows=dict(R=(-.7, -1, .0), L=(1, -.7, -.1)))
    P.report(); k = P.k; t = P.arm_tube("L"); A, B = t.at(.52)[:3], t.at(.86)[:3]
    wom = [grp("Flesh", [*P.neck(c), *[P.arm_tube(s).shape("arm"+s, c, .02) for s in "LR"], *P.hand("R", c), *P.hand("L", c)]), *P.foot("L", c), *P.foot("R", c), *gown(P, c, d, hem=.01, a=.215, b=.170, folds=14, x=-.005, z=.02, neck=2), hip_wrap(P, c, d, hem=.30, knot=74, tilt=13, n=5, grow=.030, tail=0, top=.105, cone=(.235*k, .185*k, 0, .02)),
           grp("Fall", [spl(f"fall{i}", [(*(A+(B-A)*u+V(0, .035, 0)), .030), (*(A+(B-A)*u+V(.035, -.12, -.01)), .032), (*(A+(B-A)*u*.6+V(.040, -.38, -.05)), .034), (*(A+(B-A)*u*.5+V(.035, -.68-.07*(i % 2), -.07)), .030)], c, .008) for i, u in enumerate((0, .32, .64, .96))]), *[t.ring(f"over{i}", u, .024, c, 0, 360, lift=.012, m=7) for i, u in enumerate((.52, .64, .76))],
           *stone_face(P, c, d), woman_hair(P, c, d)]
    hd = lambda *p: P.on("head", p); hR = P.hand_["R"][0]+P.hand_["R"][1][:, 1]*.13
    # a veil from the crown over both shoulders, its edge held out by the raised hand
    veil = grp("Veil", [spl("edge", [(*hd(0, 1.03, .12), .020), (*hd(-.24, .92, .06), .021), (*hd(-.39, .62, -.04), .022), (*hR, .018), (*(hR+V(-.03, -.20, -.03)), .024), (*P.on("chest", (-.215, .02, .02)), .026), (*P.on("chest", (-.20, -.25, .02)), .022)], c), *[spl(f"sheet{i}", [(*(hd(-.36, .70, -.10)*(1-t)+hd(-.34, .40, -.14)*t), .024), (*(hR*(1-t)+P.on('chest', (-.13, .33, -.09))*t), .026), (*(P.on('chest', (-.225, .10, .0))*(1-t)+P.on('chest', (-.15, .10, -.08))*t), .030), (*(P.on('chest', (-.21, -.22, .0))*(1-t)+P.on('chest', (-.15, -.22, -.06))*t), .028)], c, .012) for i, t in enumerate((.18, .42, .68))], spl("edge2", [(*hd(0, 1.03, .12), .020), (*hd(.24, .92, .06), .021), (*hd(.38, .62, -.04), .022), (*hd(.42, .20, -.10), .024), (*P.on("chest", (.17, .36, .03)), .026), (*P.on("chest", (.215, .18, .03)), .026)], c),
                        P.headgrp("hood", [ball("hood", [0, .66, -.14], [.84, .86, .92], c), ball("open", [0, .42, .44], [.74, 1.0, .84], c, mode="sub", blend=.03)]), *[spl(f"back{i}", [(*hd(x*2.0, .5, -.45), .05), (*P.on("chest", (x, .33, -.10)), .05), (*P.on("chest", (x*1.2, .05, -.10)), .05)], c, .02) for i, x in enumerate((-.16, -.05, .06, .17))]], blend=0)
    wom.append(veil); fig = grp("Woman", wom, at=[-.0, .238, zn+.042], size=f)
    ledge = box("Ledge", [0, .230, (zn+zf)/2], [W-.24, .028, zf-zn+.05], c, round=.2)
    return dict(about="Greek grave relief. Mass: one marble slab on a moulded step, a gable on top. Cut: the deep niche, sunk panels on sides and back, the sunk gable field. Added: fluted pilasters, architrave with dentils running round all sides, palmettes on peak and corners, a rosette with tendrils; "
                "a standing woman, half out of the ground, who draws her veil aside. Symmetry: the frame mirrors in x, the woman does not. Repeats: flutes, dentils.",
                tags=T("gravestone", ["stele", "greek stele", "grave relief", "tombstone", "memorial stone"], "ground", {"Marble": M("marble", "carved", condition=["weathered"])}, ("graveyard", "temple"), depicts="woman"),
                layers=[L("Marble", [*base, slab, *pil, *ent, ped, lip, *akro, *orn, ledge, fig], .6)])


if __name__ == "__main__":
    for name in sys.argv[1:] or D:
        path, fn = D[name]; q = ROOT/"greek/props"/path/"candidates/c01.json"; q.parent.mkdir(exist_ok=True)
        clean = lambda x: {k: ([clean(z) for z in v] if k == "children" else v) for k, v in x.items() if v is not None}
        o = fn(); o["layers"] = [{**l, "shapes": [clean(x) for x in l["shapes"]]} for l in o["layers"]]
        n = lambda x: sum(map(n, x["children"])) if "children" in x else 1
        q.write_text(json.dumps(o, indent=1), encoding="utf-8"); print(path, "shapes", sum(n(x) for l in o["layers"] for x in l["shapes"]))
