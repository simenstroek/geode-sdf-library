"""Posed, clothed human figures (metres, y up, the figure faces +z, so its LEFT side is +x).

    P = Person(H=1.80, sex="m", build=1.05,
               pelvis=dict(at=(0, 0), drop=.02, rot=(0, 8, 3)), chest=(4, -6, -4), head=(0, 20, 0),   # rot = x: bow, y: turn to +x, z: lean to -x
               feet=dict(L=dict(at=(.16, .10), yaw=20, heel=0), R=...), knees=dict(L=(.2, 0, 1), R=...),
               hands=dict(R=dict(grip=(x, y, z), along=(0, 1, 0), r=.017, fwd=(0, 0, 1)),              # fist round a shaft: `along` points to the thumb
                          L=dict(at=(x, y, z), fwd=(0, -1, 0), palm=(-1, 0, 0), pose="rest")),         # wrist at `at`; pose rest | flat | open | fist | hold
               elbows=dict(R=(-1, -.5, -.3), L=...))
Sitting, kneeling: pelvis drop about .8, feet=dict(L=dict(ankle=(x, y, z), yaw, heel, roll)): the ankle's own place, heel 170 = instep on the ground, toes behind.
Joints come from two-bone IK, so limb lengths are always right; P.report() prints stretch and wrist bend. P.J holds every joint ("hipL", "kneeR", "wristL" ...),
P.pelvis_, P.chest_, P.head_ the frames (at, 3x3): P.on("chest", (x, y, z)) gives a world point (head units: chin y 0, crown y 1, nose z .5).

Body (each returns shapes for ONE layer; `grow` inflates, so the same masses make skin and cloth):
    P.torso(c, grow)  P.neck(c)  P.arm(side, c, grow, u0, u1)  P.leg(side, c, grow, u0, u1)  P.hand(side, c)  P.face(c, ...)  P.foot(side, c)  P.shoe(side, c, sole)
    P.arm_tube / P.leg_tube -> Tube: .shape(c) .ring(u, a0, a1, ...) .wrap(...) .band(...) .cuff(...): anything that runs round a limb.
Cloth: skirt() (core + real folds), P.belt(), Coat (surface of a layer: .fold(), .press(), .at() lay things on it), cloak(), plait(), hair_cap().
Limits: a spline is never thinner than .01 m unless its group is scaled down (hands and head are)."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from he01 import rot, euler, curve, R
V = lambda *a: np.array(a if len(a) > 1 else a[0], float)
unit = lambda v: V(v)/np.linalg.norm(v)


# ---------------------------------------------------------------- basic shapes
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": k.pop("curvature", 1), **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 5), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 0), **k}
def lens(n, at, a, b, d, c, **k):
    """Pointed eye shape, half width a, half height b, d deep, facing z."""
    q = (a*a+b*b)/(2*b); o = q-b; g = {x: k.pop(x) for x in ("rotate", "mirror", "mode", "blend") if x in k}
    dz = d*q/math.sqrt(q*q-o*o)
    return grp(n, [ball("low", [0, -o, 0], [2*q, 2*q, dz], c), ball("high", [0, o, 0], [2*q, 2*q, dz], c, mode="intersect")], at=R(at), **g)
def basis(y, z):
    """Rotation matrix with local y along `y` and local z as near `z` as it goes."""
    y = unit(y); z = V(z); z = z-y*(z@y); z = unit(z); return np.column_stack([np.cross(y, z), y, z])
def put(n, M, at, kids, **k): return grp(n, kids, at=R(at), rotate=euler(M), **k)
def oval_lathe(n, prof, d, c, at=(0, 0, 0), **k):
    """A lathe widened by 2d along x (waists, robes): two halves of it, d apart."""
    m = (prof[0][1]+prof[-1][1])/2; p = [R([r, y-m]) for r, y in prof]
    return grp(n, [{**lathe("half", R([d, m, 0]), p, c), "mirror": "x"}], at=R(at), **k)
def oval_ring(n, a, b, y, h, t, c, **k):
    """A band round an oval of half axes a, b."""
    return grp(n, [S("cylinder", "o", [0, y, 0], [2*(a+t), h, 2*(b+t)], c, round=k.pop("round", .3)), S("cylinder", "i", [0, y, 0], [2*a, h+.1, 2*b], c, mode="sub")], **k)


# ---------------------------------------------------------------- the field on the CPU, for many points at once
class SDF:
    def __init__(s, shapes): s.sh = list(shapes); s.c = {}
    def __call__(s, P): return s.many(s.sh, np.atleast_2d(np.asarray(P, float)))
    def many(s, sh, P):
        d = None
        for x in sh:
            m = x.get("mode", "add")
            if m not in ("add", "sub", "intersect"): continue
            e = s.one(x, P); k = x.get("blend", 0) or 1e-9
            if d is None: d = e
            elif m == "add": h = np.clip(.5+.5*(d-e)/k, 0, 1); d = d*(1-h)+e*h-k*h*(1-h)
            else:
                e = -e if m == "sub" else e; h = np.clip(.5-.5*(d-e)/k, 0, 1); d = d*(1-h)+e*h+k*h*(1-h)
        return d
    def one(s, x, P):
        for i, a in enumerate("xyz"):
            if a in (x.get("mirror") or ""): P = P.copy(); P[:, i] = abs(P[:, i])
        if "points" in x:
            c = s.c.setdefault(id(x), curve(x["points"], 9)); e = np.full(len(P), 9.)
            a, b = c[:-1], c[1:]; ab = b[:, :3]-a[:, :3]; l2 = np.maximum((ab**2).sum(1), 1e-12)
            for j in range(len(a)):
                t = np.clip(((P-a[j, :3])@ab[j])/l2[j], 0, 1); e = np.minimum(e, np.linalg.norm(P-a[j, :3]-t[:, None]*ab[j], axis=1)-(a[j, 3]+t*(b[j, 3]-a[j, 3])))
            return e
        if "from" in x:
            a, b = V(x["from"]), V(x["to"]); l = np.linalg.norm(b-a); u = (b-a)/l; t = (P-a)@u; q = np.linalg.norm(P-a-t[:, None]*u, axis=1); r = x["radius"]
            return np.linalg.norm(P-a-np.clip(t, 0, l)[:, None]*u, axis=1)-r if x.get("round", 0) >= 1 else np.maximum(q-r, abs(t-l/2)-l/2)
        Q = P-V(x["at"])
        if "rotate" in x: Q = Q@rot(x["rotate"])
        if "children" in x:
            g = x.get("size", 1); return s.many(x["children"], Q/g)*g
        if x["brush"] == "lathe":
            y = [p[1] for p in x["profile"]]; r = [p[0] for p in x["profile"]]; q = np.hypot(Q[:, 0], Q[:, 2])
            return np.maximum((q-np.interp(Q[:, 1], y, r))*.8, np.maximum(y[0]-Q[:, 1], Q[:, 1]-y[-1]))
        h = V(x["size"])/2
        if x["brush"] == "sphere": return (np.linalg.norm(Q/h, axis=1)-1)*h.min()
        if x["brush"] == "cylinder":
            Q = Q[:, [1, 0, 2]] if x.get("axis") == "x" else Q[:, [0, 2, 1]] if x.get("axis") == "z" else Q
            return np.maximum((np.hypot(Q[:, 0]/h[0], Q[:, 2]/h[2])-1)*min(h[0], h[2]), abs(Q[:, 1])-h[1])
        r = x.get("round", 0)*h.min(); w = abs(Q)-h+r
        return np.linalg.norm(np.maximum(w, 0), axis=1)+np.minimum(w.max(1), 0)-r
    def hits(s, O, D, far=3):
        """Rays -> (points, normals)."""
        O, D = np.atleast_2d(O).astype(float), np.atleast_2d(D).astype(float); t = np.zeros(len(O))
        for _ in range(160):
            e = s(O+D*t[:, None]); t += np.where(e > .0003, np.maximum(e*.7, .0003), 0)
            if (e <= .0003).all(): break
        if (t > far).any(): raise ValueError(f"{(t > far).sum()} rays miss")
        P = O+D*t[:, None]; g = np.stack([s(P+v)-s(P-v) for v in np.eye(3)*.003], 1); return P, g/np.linalg.norm(g, axis=1)[:, None]

def snap(F, pts, lift=0):
    """Points moved onto the surface of an SDF, `lift` above it: for collars and straps that no single axis can reach."""
    P = np.atleast_2d(np.asarray(pts, float)).copy()
    for _ in range(40): g = np.stack([F(P+v)-F(P-v) for v in np.eye(3)*.004], 1); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]; P -= g*np.clip(F(P)-lift, -.02, .02)[:, None]*.7
    return P
def field_of_pins(n, brush, size, c, nx, ny, px, py, axis="z", at=(0, 0, 0), **k):
    """A grid of long pins (nx across, ny up) seen end on from `axis`: clip it with bigger(coat) for studs, scales, rings. One repeated shape, so it is cheap."""
    z = axis == "z"; return {"name": n, "brush": brush, "at": R(at), "size": [size[0], 1.3, size[1]] if z else [size[1], 1.3, size[0]], "color": c, "blend": 0, "round": 0, "rotate": [90, 0, 0] if z else [0, 0, 90],
                             "repeat": {"linear": [nx, 1, ny] if z else [ny, 1, nx], "steps": [px, 1, py] if z else [py, 1, px]}, **k}

class Coat:
    """The surface of some shapes seen from an upright axis through (x, z): places are (azimuth in degrees: 0 front, 90 = +x; y)."""
    def __init__(s, shapes, axis=(0, 0), out=1.2): s.F = SDF(shapes); s.x = axis; s.out = out
    def at(s, az, y, lift=0):
        a = np.radians(np.atleast_1d(az)); y = np.broadcast_to(y, a.shape); d = np.stack([np.sin(a), 0*a, np.cos(a)], 1)
        o = np.stack([0*a+s.x[0], y, 0*a+s.x[1]], 1)+d*s.out; P, N = s.F.hits(o, -d); return P+N*np.reshape(lift, (-1, 1)), N
    def lay(s, n, pts, r, c, lift=0, dense=0, **k):
        """A spline along (az, y) places; r and lift: numbers or lists."""
        if dense: pts = curve([(*p, 0) for p in pts], dense)[:, :2]
        m = len(pts); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(r)), r) if isinstance(r, (list, tuple)) else np.full(m, r)
        P, _ = s.at([p[0] for p in pts], [p[1] for p in pts], lift); return spl(n, np.column_stack([P, r]), c, k.pop("blend", 0), **k)
    def fold(s, n, pts, w, c, blend=None, **k):
        """A raised fold that fades at both ends, about w wide."""
        m = len(pts); r = [w*(.45+.55*math.sin(math.pi*(i+.5)/m)) for i in range(m)]
        return s.lay(n, pts, r, c, lift=[-.62*q for q in r], blend=w*.9 if blend is None else blend, **k)
    def press(s, n, pts, w, c, depth=.6, **k):
        """A soft crease pressed in: w wide, fading at both ends."""
        m = len(pts); r = [max(.010, w*(.5+.5*math.sin(math.pi*(i+.5)/m))) for i in range(m)]
        return s.lay(n, pts, r, c, lift=[q*(1-depth*math.sin(math.pi*(i+.5)/m)) for i, q in enumerate(r)], blend=w*.6, mode="sub", **k)
    def frame(s, az, y, lift=0, up=(0, 1, 0)):
        """(at, rotate) of something lying on the surface: local z out of it."""
        P, N = s.at(az, y, lift); z = N[0]; u = V(up); u = unit(u-z*(u@z)); return R(P[0]), euler(np.column_stack([np.cross(u, z), u, z]))


# ---------------------------------------------------------------- limbs
class Tube:
    """A limb or sleeve: points (x, y, z, r). u = 0..1 along it. Azimuth 0 looks along `ref`, 90 to the side."""
    def __init__(s, pts, ref=(0, 0, 1)):
        s.p = [V(p) for p in pts]; s.c = curve(s.p, 12); keep = [0]+[i for i in range(1, len(s.c)) if np.linalg.norm(s.c[i, :3]-s.c[i-1, :3]) > 1e-6]; s.c = s.c[keep]
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.c[:, :3], axis=0), axis=1))]; s.len = l[-1]; s.l = l/l[-1]; s.ref = V(ref)
    def at(s, u): return V([np.interp(u, s.l, s.c[:, i]) for i in range(4)])
    def dir(s, u): return unit(s.at(min(1, u+.02))[:3]-s.at(max(0, u-.02))[:3])
    def on(s, u, az, lift=0):
        """Point and normal on the surface."""
        q = s.at(u); d = s.dir(u); x = unit(s.ref-d*(s.ref@d)); y = np.cross(d, x); a = math.radians(az); n = x*math.cos(a)+y*math.sin(a); return q[:3]+n*(q[3]+lift), n
    def shape(s, n, c, blend=0, **k): return spl(n, s.p, c, blend, **k)
    def ring(s, n, u, r, c, a0=0, a1=360, lift=None, slant=0, m=None, fade=False, **k):
        """Raised (or with mode="sub" cut) line round the limb; slant tips it along the limb (fraction of its length); fade thins the ends (folds)."""
        m = m or max(4, int(abs(a1-a0)/40)+1); lift = -r*.5 if lift is None else lift; out = []
        for i in range(m):
            t = i/(m-1); a = a0+(a1-a0)*t; f = math.sin(math.pi*(i+.35)/(m-.3)) if fade else 1
            out.append([*s.on(u+slant*math.cos(math.radians(a)), a, lift-(1-f)*r*.8)[0], max(r*(.4+.6*f), .0100 if r >= .01 else r)])
        return spl(n, out, c, k.pop("blend", r*.8 if fade else 0), **k)
    def wrap(s, n, u0, u1, turns, r, c, lift=None, a0=0, per=7, **k):
        """A strip wound round the limb."""
        m = int(turns*per)+1; lift = -r*.4 if lift is None else lift
        return spl(n, [[*s.on(u0+(u1-u0)*i/(m-1), a0+360*turns*i/(m-1), lift)[0], r] for i in range(m)], c, **k)
    def band(s, n, u, w, t, c, **k):
        """A stiff ring round the limb, w wide, t proud: cuff trims, bracelets, straps."""
        q = s.at(u); d = s.dir(u); return rod(n, q[:3]-d*w/2, q[:3]+d*w/2, q[3]+t, c, round=k.pop("round", .25), **k)
    def cuff(s, n, u, w, t, c, bore=None, dark=None, **k):
        """Open end of a sleeve at u: a flared band and the bore in it."""
        q = s.at(u); d = s.dir(u); b = bore or q[3]-.010
        return grp(n, [rod("rim", q[:3]-d*w, q[:3], q[3]+t, c, round=.12), rod("bore", q[:3]-d*w*.55, q[:3]+d*.05, b, dark or c, mode="sub")], **k)
    def studs(s, n, u, count, size, c, lift=0, a0=0, a1=360, **k):
        full = abs(a1-a0) >= 360; out = []
        if full and not a0: q = s.at(u); return [put(n, basis(s.dir(u), s.ref), q[:3], [ball("stud", [0, 0, q[3]+lift], size, c)], repeat=rad(count, 0))]
        for i in range(count):
            p, nn = s.on(u, a0+(a1-a0)*i/(count if full else count-1), lift); out.append(ball(f"{n}{i}", R(p), size, c, **k))
        return out


def ik(a, b, l1, l2, pole):
    """Elbow or knee between a and b, bent towards `pole`. Returns (joint, stretch): stretch > 1 means that the target was too far."""
    a, b = V(a), V(b); d = b-a; D = np.linalg.norm(d); u = d/D; s = D/(l1+l2); D = min(D, (l1+l2)*.998); x = (l1*l1-l2*l2+D*D)/(2*D); h = math.sqrt(max(0, l1*l1-x*x))
    p = V(pole); p = p-u*(p@u); return a+u*x+unit(p)*h, s


FINGERS = [("index", .168, .058, .44), ("middle", .056, .060, .49), ("ring", -.056, .057, .45), ("little", -.160, .050, .36)]
CURL = {"rest": [(18, 26, 18), (24, 30, 20), (30, 34, 22), (36, 38, 24)], "flat": [(4, 5, 4), (3, 4, 3), (4, 5, 4), (7, 6, 5)], "open": [(-6, 10, 6), (2, 10, 6), (6, 12, 8), (10, 14, 10)],
        "fist": [(78, 92, 50)]*4, "hold": [(42, 40, 30), (50, 44, 32), (58, 48, 34), (62, 50, 36)]}
THUMB = {"rest": [(.15, .16, .05), (.27, .34, .10), (.30, .50, .15), (.28, .62, .19)], "flat": [(.15, .16, .03), (.29, .32, .04), (.37, .46, .05), (.41, .57, .06)], "open": [(.15, .16, .04), (.32, .31, .09), (.43, .43, .12), (.50, .53, .13)],
         "fist": [(.15, .16, .06), (.27, .34, .15), (.22, .46, .27), (.08, .50, .31)], "hold": [(.15, .16, .06), (.24, .32, .17), (.22, .46, .27), (.17, .58, .33)]}

class Person:
    def __init__(s, H=1.80, sex="m", build=1.0, pelvis=None, chest=(0, 0, 0), head=(0, 0, 0), feet=None, knees=None, hands=None, elbows=None, head_size=1.0, shrug=None):
        k = s.k = H/1.8; f = s.f = sex == "f"; s.H, s.b = H, build; pelvis = pelvis or {}; knees = knees or {}; elbows = elbows or {}; shrug = shrug or {}
        s.w = dict(sh=.170 if f else .188, hip=.092 if f else .088); J = s.J = {}
        Mp = rot(pelvis.get("rot", (0, 0, 0))); px, pz = pelvis.get("at", (0, 0)); Pp = V(px, (.98-pelvis.get("drop", 0))*k, pz); s.pelvis_ = (Pp, Mp)
        W = J["waist"] = Pp+Mp@V(0, .11, 0)*k; Mc = rot(chest); s.chest_ = (W, Mc)
        N = J["neck"] = W+Mc@V(0, .395, -.022)*k; Mh = rot(head); s.hs = .243*k*head_size*(.97 if f else 1); s.head_ = (N+Mc@V(0, .030, .008)*k+Mh@V(0, .034, .022)*k, Mh)
        s.foot_, s.hand_, s.note, s.zoomk = {}, {}, [], 1
        for q, m in (("L", 1), ("R", -1)):
            J["hip"+q] = Pp+Mp@V(m*s.w["hip"], -.045, 0)*k
            ft = (feet or {}).get(q, dict(at=(m*.11, 0), yaw=m*10)); x, z = ft.get("at", (0, 0)); p = ft.get("heel", 0); M = rot((0, ft.get("yaw", 0), 0))@rot((p, 0, 0))@rot((0, 0, ft.get("roll", 0))); t = V(0, 0, .125)*k
            o = V(ft["ankle"])-M@V(0, .085, 0)*k if "ankle" in ft else V(x, ft.get("y", 0), z)+rot((0, ft.get("yaw", 0), 0))@t-M@t; s.foot_[q] = (o, M); J["ankle"+q] = o+M@V(0, .085, 0)*k
            J["knee"+q], st = ik(J["hip"+q], J["ankle"+q], .435*k, .42*k, knees.get(q, M[:, 2]+V(m*.15, 0, 0))); s.note.append(f"leg{q} {st:.2f}")
            J["shoulder"+q] = S0 = W+Mc@(V(m*s.w["sh"], .326, -.014)+V(shrug.get(q, (0, 0, 0))))*k
            h = (hands or {}).get(q, dict(at=S0+V(m*.05, -.53, .04)*k, fwd=(0, -1, .1), palm=(-m, 0, 0), pose="rest")); Lh = (.178 if f else .194)*k; F = unit(h.get("fwd", (0, 0, 1)))
            if "grip" in h:
                D = unit(h["along"]); F = unit(F-D*(F@D)); X = -m*D; Z = np.cross(X, F); Mh_ = np.column_stack([X, F, Z]); rs = h["r"]/Lh; wr = V(h["grip"])-Mh_@V(0, .47, .082+rs)*Lh
            else:
                Mh_ = basis(F, h["palm"]); wr = V(h["at"]); far = np.linalg.norm(wr-S0); wr = S0+(wr-S0)*min(1, .985*.562*k/far)      # a free hand never overstretches
            s.hand_[q] = (wr, Mh_, Lh, h); J["wrist"+q] = wr
            J["elbow"+q], st = ik(S0, wr, .300*k, .262*k, elbows.get(q, (m*.4, -.4, -1))); fa = unit(wr-J["elbow"+q]); s.note.append(f"arm{q} {st:.2f} wrist {math.degrees(math.acos(np.clip(fa@Mh_[:, 1], -1, 1))):.0f}deg")
    def report(s): print(f"H {s.H} heads {s.H/s.hs:.2f} | "+" | ".join(s.note))
    def on(s, part, p):
        """World point of a place given in a part's own frame (head: in head units)."""
        o, M = getattr(s, part+"_"); return o+M@(V(p)*(s.hs if part == "head" else s.k))
    def frame(s, part): o, M = getattr(s, part+"_"); return dict(at=R(o), rotate=euler(M))
    # ---------------- body
    def torso(s, c, grow=0, bust=1, arms=True, waist=1, hips=True):
        k, b, f, g = s.k, s.b, s.f, 2*grow; d = lambda *v: [x*k*(b if i != 1 else 1)+g for i, x in enumerate(v)]; q = lambda *v: [x*k for x in v]
        ch = [ball("ribcage", q(0, .175, 0), d(*((.285, .42, .205) if f else (.335, .43, .240))), c), ball("upper_chest", q(0, .285, .002), d(*((.300, .20, .175) if f else (.365, .23, .205))), c, blend=.05)]
        if f and bust: ch.append(ball("bust", q(.068, .205, .068), d(.140, .145, .125), c, blend=.035, mirror="x"))
        if not f: ch.append(ball("pecs", q(.080, .245, .070), d(.175, .135, .090), c, blend=.04, mirror="x"))
        ch.append(spl("trapezius", [(0, .395*k, -.040*k, (.044 if f else .054)*k*b+grow), (.075*k, .374*k, -.036*k, (.036 if f else .046)*k*b+grow), (.150*k, .322*k, -.022*k, (.036 if f else .044)*k*b+grow)], c, .03, mirror="x"))
        o, M = s.chest_; out = [put("Chest", M, o, ch)]; pc, Mp = s.pelvis_; w = s.J["waist"]
        if hips: out += [put("Pelvis", Mp, pc, [ball("hips", q(0, -.015, 0), d(*((.352, .27, .235) if f else (.335, .27, .235))), c), ball("seat", q(.078, -.065, -.045), d(.175, .19, .165), c, blend=.03, mirror="x")], blend=.05)]
        out.append(put("Waist", rot(euler((M+Mp)/2)), w, [ball("waist", q(0, .02, .004), d(*((.245*waist, .34, .185*waist) if f else (.300*waist, .36, .215*waist))), c)], blend=.06))
        if arms:
            for m in "LR": out.append(ball("deltoid"+m, R(s.J["shoulder"+m]+(s.J["elbow"+m]-s.J["shoulder"+m])*.16), d(*((.100, .13, .104) if f else (.122, .15, .128))), c, blend=.04))
        return out
    def neck(s, c, grow=0):
        f = s.f; r = (.0430 if f else .0535)*s.k*(.5+.5*s.b)+grow; a = s.on("chest", (0, .375, -.026)); b = s.on("head", (0, .30, -.16)); m = (a+b)/2+s.chest_[1]@V(0, 0, .004)
        return [spl("neck", [(*a, r*1.18), (*m, r), (*b, r*1.0)], c, .02)]
    def arm_tube(s, q, grow=0, r=None, sag=0, over=0):
        """r: five radii (shoulder, biceps, elbow, forearm, wrist) for a sleeve; sag drops the cloth, over runs it past the wrist (m)."""
        k = s.k*(s.b if not r else 1)*(.86 if s.f and not r else 1); a, e, w = (s.J[x+q] for x in ("shoulder", "elbow", "wrist")); r = r or [x*k for x in (.048, .053, .043, .045, .031)]
        up, lo = unit(e-a), unit(w-e); inner = unit(lo-up) if np.linalg.norm(lo-up) > .05 else V(0, 0, 1); G = V(0, -1, 0)
        g = lambda i, x: [*(x+G*sag*(.3, .8, 1, .9, .5)[i]), r[i]+grow]
        s_ = w+lo*over; pts = [g(0, a), g(1, a+(e-a)*.42+inner*.006), g(2, e+inner*.012-(up-lo)*.0), g(3, e+(w-e)*.34), g(4, s_)]
        return Tube(pts, ref=-inner)                    # azimuth 0 = the point of the elbow, 180 = the crook
    def leg_tube(s, q, grow=0, r=None):
        """r: hip, thigh, knee, calf, ankle."""
        k = s.k*(s.b if not r else 1)*(.97 if s.f and not r else 1); a, n, w = (s.J[x+q] for x in ("hip", "knee", "ankle")); fw = unit(s.foot_[q][1][:, 2]); kn = unit((n-a)/np.linalg.norm(n-a)-(w-n)/np.linalg.norm(w-n)+fw*.15)
        r = r or [x*k for x in (.090, .080, .057, .060, .037)]; up, lo = n-a, w-n
        pts = [[*a, r[0]+grow], [*(a+up*.45+kn*.012), r[1]+grow], [*(n-kn*.004), r[2]+grow], [*(n+lo*.34-kn*.016), r[3]+grow], [*(n+lo*.70-kn*.006), (r[3]*.35+r[4]*.65)+grow], [*w, r[4]+grow]]
        return Tube(pts, ref=kn)                        # azimuth 0 = shin
    def arm(s, q, c, grow=0, **k): return [s.arm_tube(q, grow).shape("arm"+q, c, .03)]
    def leg(s, q, c, grow=0, **k): return [s.leg_tube(q, grow).shape("leg"+q, c, .03)]
    # ---------------- hands and feet
    def hand(s, q, c, blend=.012, nails=None):
        """The hand of the pose, with four fingers and a thumb. In its own group in units of the hand's length."""
        wr, M, Lh, h = s.hand_[q]; m = -1 if q == "L" else 1; b = (.90 if s.f else 1)*(.6+.4*s.b); X = lambda p: [m*p[0], *p[1:]]
        kids = [box("palm", [0, .285, 0], [.445*b, .47, .185*b], c, round=.85), ball("thumb_ball", X([.125, .22, .055]), [.21*b, .36, .20*b], c, blend=.05), ball("little_ball", X([-.13, .20, .040]), [.17*b, .34, .17*b], c, blend=.05),
                spl("wrist", [(0, -.16, 0, .148*b), (0, .02, 0, .138*b), (0, .16, 0, .125*b)], c, .06)]
        grip = "grip" in h; pose = h.get("pose", "rest")
        if grip: rs = h["r"]/Lh; C = V(0, .47, .082+rs)
        for i, (n, x, r, l) in enumerate(FINGERS):
            r *= b; x *= b; pts = [(x, .43, -.005, r*1.02)]
            if grip:
                Q = rs+r*.92; a0 = math.radians(52); arc = min(math.radians(232), l*1.02/Q); n_ = 6
                pts += [(x*.98, C[1]+Q*math.sin(a), C[2]-Q*math.cos(a), r*(1.04-.16*j/(n_-1))) for j in range(n_) for a in [a0+(arc)*j/(n_-1)]]
            else:
                cu = CURL[pose]; cu = cu[min(i, len(cu)-1)]; p = V(x, .52, 0); pts.append((*p, r*1.04)); phi = 0; sp = {"flat": .10, "open": .16, "rest": .05}.get(pose, 0)*(1.5-i)
                for a, fr, t in zip(cu, (.46, .30, .24), (1, .95, .84)):
                    phi += math.radians(a); d = V(math.sin(sp)*math.cos(phi), math.cos(phi), math.sin(phi)); p = p+d*l*fr; pts.append((*p, r*t))
            kids.append(spl(n, [X(p) for p in pts], c, .022))
        if grip:
            Q = rs+.066*b; T = [(.13, .17, .06, .082)]+[(x*b, C[1]+Q*math.sin(a), C[2]-Q*math.cos(a), r*b) for a, x, r in ((math.radians(-62), .255, .072), (math.radians(-100), .285, .066), (math.radians(-140), .275, .064), (math.radians(-178), .235, .056))]
        else: T = [(*p, r*b) for p, r in zip(THUMB[pose], (.085, .074, .066, .056))]
        kids.append(spl("thumb", [X(p) for p in T], c, .03))
        return [put("Hand"+q, M, wr, kids, size=round(Lh, 5), blend=blend)]
    def foot(s, q, c, toes=True):
        """A bare foot."""
        o, M = s.foot_[q]; k = s.k*(.93 if s.f else 1); m = 1 if q == "L" else -1; sh = [ball("heel", [0, .042, -.032], [.074, .090, .090], c), spl("instep", [(0, .100, -.004, .040), (m*.002, .068, .055, .037), (m*.004, .040, .115, .030)], c, .03), ball("ball_of_foot", [m*.002, .026, .118], [.098, .058, .100], c, blend=.03),
              ball("outer", [m*.018, .026, .045], [.062, .052, .150], c, blend=.03)]
        if toes: sh += [spl(f"toe{i}", [(m*x, .022, .145-.006*i, r), (m*x*1.06, .021+.004*(i == 0), z, r), (m*x*1.07, .012, z+.012, r*.9)], c, .006) for i, (x, z, r) in enumerate([(-.032, .186, .0155), (-.008, .186, .0115), (.011, .178, .0110), (.028, .168, .0105), (.042, .154, .0100)])]
        return [put("Foot"+q, M, o, [grp("sole_cut", [*sh, box("ground", [0, .5, .05], [1, 1, 1], c, mode="intersect")])], size=round(k, 5), blend=.02)]
    def shoe(s, q, c, sole=None, toe=0, shaft=None, wide=1):
        """A soft shoe; toe > 0 turns its tip up, shaft = (u, grow) makes it a boot that follows the leg from u (knee .5, ankle 1). Returns (upper, sole shapes)."""
        o, M = s.foot_[q]; k = s.k*(.93 if s.f else 1); m = 1 if q == "L" else -1; w = wide
        def body(g, c):
            out = [ball("heel", [0, .046, -.030], [.092*w+2*g, .105, .105+2*g], c), spl("vamp", [(0, .098, -.004, .047), (m*.002, .070, .060, .044), (m*.002, .046, .120, .038), (m*-.004, .034+toe*.35, .172, .028), (m*-.006, .034+toe, .194+toe*.5, .014 if toe else .024)], c, .03),
                   ball("tread", [m*.003, .030, .112], [.110*w+2*g, .070, .150+2*g], c, blend=.03), ball("waist", [m*.010, .030, .040], [.080*w+2*g, .064, .160], c, blend=.03)]
            return out
        up = [grp("cut", [*body(0, c), box("ground", [0, .508, .05], [1, 1, 1], c, mode="intersect")])]
        A = [put("Shoe"+q, M, o, up, size=round(k, 5))]; B = []
        if shaft: tb = s.leg_tube(q, shaft[1]); A.append(spl("shaft"+q, [tb.at(u) for u in np.linspace(shaft[0], .99, 5)], c, .02))
        if sole: B = [put("Sole"+q, M, o, [grp("cut", [*body(.007, sole), box("slab", [0, .008, .06], [1, .016, 1], sole, mode="intersect")])], size=round(k, 5))]
        return A, B
    # ---------------- head
    def headgrp(s, n, kids, **k): return put(n, s.head_[1], s.head_[0], kids, size=round(s.hs, 5), **k)
    def face(s, c, lip=None, eye="#3a2a1e", dark="#2a1a14", white="#e9e2d4", jaw=1, wide=1, nose=1, nose_w=1, lips=1, brow=1, age=0, eye_h=1, lid=None, smile=0, ears=True, cheeks=1, look=0, mouth=True):
        """The whole head in head units: chin y 0, crown y 1, ears at z 0. age 0..1 hollows the cheeks and adds lines. look turns the eyes to +x. eye_h < 1 narrows them.
        Returns shapes for the skin layer; hair, brows and beard are hair()'s business (P.brows, hair_cap, beard)."""
        f = s.f; w = wide*(.96 if f else 1); j = jaw*(.88 if f else 1.04); lid = lid or c; lip = lip or c; la = 1 if f else .55
        m = [ball("cranium", [0, .655, -.075], [.635*w, .69, .80], c), ball("face", [0, .455, .085], [.545*w, .80, .600], c, blend=.08), ball("jaw", [0, .190, .100], [.440*j, .330, .460], c, blend=.08), ball("chin", [0, .062, .275], [.185*j, .130, .150], c, blend=.055),
             ball("cheekbone", [.168*w, .405, .215], [.180, .150*cheeks, .190], c, blend=.05, mirror="x"), ball("mouth_mass", [0, .225, .290], [.260, .200, .160], c, blend=.05),
             ball("socket", [.142*w, .515, .435], [.215, .130, .170], c, mode="sub", blend=.035, mirror="x")]
        if age: m.append(ball("cheek_hollow", [.235*w, .250, .285], [.130, .260, .110*age], c, mode="sub", blend=.08, mirror="x"))
        F = SDF(m); z = lambda x, y: float(F.hits([[x, y, 1.5]], [[0, 0, -1]])[0][0, 2]); s.zf = z; s.wf = w
        br = .012+.010*brow*(.4 if f else 1)
        m.append(spl("brow_ridge", [(.030, .578, z(.03, .578)-.012, br), (.110*w, .600, z(.11*w, .600)-.012, br*1.15), (.200*w, .588, z(.2*w, .588)-.014, br), (.250*w, .545, z(.25*w, .545)-.018, br*.8)], c, .025, mirror="x"))
        z0 = z(0, .56); zt = z(0, .34)
        m += [spl("nose", [(0, .590, z0-.022, .026), (0, .510, z(0, .51)+.004*nose, .030*nose_w**.5), (0, .425, z(0, .425)+.040*nose, .034*nose_w**.5), (0, .352, zt+.068*nose, .043*nose_w**.5)], c, .022), ball("wing", [.044*nose_w, .334, zt+.030*nose], [.066*nose_w, .062, .085], c, blend=.016, mirror="x"),
              ball("nostril", [.028*nose_w, .306, zt+.050*nose], [.030*nose_w, .022, .044], dark, mode="sub", mirror="x")]
        ex, ey = .138*w, .506; ez = z(ex, ey); yaw = 14
        lids = [ball("ball_lid", [0, 0, -.030], [.196, .125, .130], lid, blend=0), lens("opening", [0, -.004, .030], .080, .034*eye_h, .10, dark, mode="sub"), ball("white", [0, -.002, -.026], [.168, .110, .112], white), ]
        m.append(grp("Eye", lids, at=R([ex, ey, ez+.006]), rotate=[0, yaw, 0], mirror="x", blend=.012))
        for q, sg in (("l", 1), ("r", -1)): m.append(ball("iris_"+q, R([sg*ex+look*.030, ey-.004+.002, ez+.006+.0215]), [.066, .060*min(1, eye_h+.15), .022], eye))
        m.append(spl("lash", [(ex-.072, ey+.004, ez+.020, .008+.002*la), (ex-.030, ey+.030*eye_h, ez+.040, .009+.004*la), (ex+.026, ey+.031*eye_h, ez+.030, .009+.004*la), (ex+.070, ey+.008, ez+.004, .008+.004*la)], dark, 0, mirror="x"))
        if mouth:
            zm = z(0, .205); wd = .098*(1+.10*smile); u = .030*smile; h = lips
            m += [spl("upper_lip", [(0, .226, zm+.004, .0215*h), (.034, .231, zm+.001, .0225*h), (.070, .216+u*.5, z(.07, .216)-.004, .0165*h), (wd, .204+u, z(wd, .204)-.006, .0110)], lip, .010, mirror="x"), spl("lower_lip", [(0, .180, zm+.002, .0270*h), (.045, .184, z(.045, .184)-.003, .0235*h), (wd-.006, .202+u, z(wd, .2)-.006, .0110)], lip, .008, mirror="x")]
            Q = SDF(m); y = lambda x: .2045+u*(x/wd)**2+.004*math.sin(math.pi*x/wd)
            m.append(spl("mouth_line", [(x, y(x), float(Q.hits([[x, y(x), 1.5]], [[0, 0, -1]])[0][0, 2])+.004, .0115-.003*x/wd) for x in np.linspace(0, wd+.004, 7)], dark, 0, mirror="x", mode="sub"))
        if age or smile > .6:
            d = max(age, smile*.6); m.append(spl("smile_line", [(.075, .345, z(.075, .345)+.010, .012), (.112, .290, z(.112, .29)+.008-.004*d, .014), (.130, .225, z(.13, .225)+.008-.003*d, .012)], c, .012, mirror="x", mode="sub"))
        if ears: m.append(grp("Ear", [ball("shell", [0, 0, 0], [.085, .225, .150], c), ball("bowl", [.040, .015, .012], [.055, .125, .080], c, mode="sub", blend=.012), ball("lobe", [-.004, -.095, .022], [.050, .070, .066], c, blend=.015)], at=R([.300*w, .455, -.030]), rotate=[0, -22, -8], mirror="x", blend=.012))
        return [s.headgrp("Head", m, blend=.010)]
    def brows(s, c, th=1, tilt=0):
        w, z = s.wf, s.zf; return s.headgrp("Brows", [spl("eyebrow", [(.050, .588-tilt*.02, z(.05, .588)+.006, .0125*th), (.115*w, .616, z(.115*w, .612)+.006, .0165*th), (.185*w, .610+tilt*.01, z(.185*w, .608)+.003, .0135*th), (.245*w, .575+tilt*.02, z(.245*w, .575)+.0, .0100)], c, 0, mirror="x")])
    # ---------------- cloth that follows the body
    def belt(s, under, c, y, h, lift=.010, tilt=None):
        """A belt round shapes `under` (already grown): the same shapes a little bigger, clipped to a slab at height y above the pelvis centre."""
        o, M = s.pelvis_; M = M if tilt is None else rot(tilt)
        under = [{**x, "children": x["children"][:1]} if x["name"] == "Chest" else x for x in under if not x["name"].startswith("deltoid")]
        return grp("Belt", [*bigger(under, lift, c), put("slab", M, o+M@V(0, y, 0), [box("slab", [0, 0, 0], [1.2, h, 1.2], c)], mode="intersect")])

def bigger(shapes, g, c=None):
    """The same shapes g larger all round (cuts stay out): belts, trims, coats over coats."""
    out = []
    for x in shapes:
        if x.get("mode") == "sub": continue
        y = dict(x)
        if c and "color" in y: y["color"] = c
        q = g/(x.get("size", 1) if "children" in x else 1)
        if x.get("mode") == "intersect": out.append(y); continue
        if "children" in x: y["children"] = bigger(x["children"], q, c)
        elif "points" in x: y["points"] = [R([*p[:3], p[3]+g]) for p in x["points"]]
        elif "radius" in x and "from" in x: y["radius"] = round(x["radius"]+g, 5)
        elif x["brush"] == "lathe": y["profile"] = [R([r+g, h]) for r, h in x["profile"]]
        else: y["size"] = R([v+2*g for v in x["size"]])
        out.append(y)
    return out
def recolor(shapes, c): return bigger(shapes, 0, c)


# ---------------------------------------------------------------- hanging cloth
def skirt(n, c, top, hem, folds=16, r=(.012, .045), ease=1.0, seed=1, depth=.02, under=None, arc=(0, 360), inner=.022, hem_wave=0, blend=.022, press=(), press_blend=.05, mids=(.35, .7), drift=6, flat=()):
    """Cloth falling from an oval top (x, y, z, a, b) to an oval hem (x, y, z, a, b): an oval core with `folds` tapering ridges, each its own depth, clipped level at the hem and hollow below.
    ease < 1 swells early (bell skirt), > 1 late. press: shapes (thighs, knees) that push through the cloth. flat: azimuth ranges without folds. under: colour of the inside."""
    rng = np.random.default_rng(seed); T, H = V(top), V(hem); under = under or c; N = lambda t: T+(H-T)*np.r_[t, t, t, t**ease, t**ease]
    core = []; ts = np.linspace(0, 1, 7); d = max(0, max(T[3]-T[4], H[3]-H[4])*.8)
    ax = lambda t: N(t)
    prof = [[min(ax(t)[4], ax(t)[3]-d)-(r[0]+(r[1]-r[0])*t)*.80, ax(t)[1]] for t in ts][::-1]
    lean = (H[[0, 2]]-T[[0, 2]])                          # the hem may swing away from the top: shear by rotating the core
    M = basis(V(-lean[0], T[1]-H[1], -lean[1]), (0, 0, 1)); mid = (T+H)/2
    core = put("core", M, [mid[0], mid[1], mid[2]], [oval_lathe("core", [[p[0], p[1]-mid[1]-(.02 if i == 0 else 0)] for i, p in enumerate(prof)], d, c)])
    kids = [core]
    for i in range(folds):
        a = arc[0]+(arc[1]-arc[0])*(i+.5*(arc[1]-arc[0] < 360))/(folds-(arc[1]-arc[0] < 360)) + rng.uniform(-.28, .28)*(arc[1]-arc[0])/folds
        if any(p <= a % 360 <= q for p, q in flat): continue
        dr = rng.uniform(-drift, drift); q = rng.uniform(.72, 1.15); off = rng.uniform(-depth, depth*.4); pts = []
        for t in (0, *mids, 1.0):
            e = N(t); th = math.radians(a+dr*t); rr = (r[0]+(r[1]-r[0])*t**.9)*(q if t > 0 else 1); o = off*t-rr*.72
            pts.append((e[0]+(e[3]+o)*math.sin(th), e[1]-(.05 if t == 1 else 0), e[2]+(e[4]+o)*math.cos(th), max(rr, .0100)))
        kids.append(spl(f"fold{i}", pts, c, blend))
    kids += [{**p, "blend": press_blend} for p in press]
    q_ = H[4]-r[1]*.8-inner
    kids.append(box("hem", [H[0], H[1]+2, H[2]], [4, 4, 4], c, mode="intersect"))
    if inner: kids.append(grp("inside", [oval_lathe("inside", [[q_, -.10], [q_, .04], [q_*.6, .10]], max(0, H[3]-H[4]), under)], at=R([H[0], H[1], H[2]]), mode="sub"))
    return grp(n, kids)
def cloak(n, c, path, folds=13, r=(.016, .036), seed=2, blend=.024, hem_y=None):
    """A hanging sheet: path(s, t) -> (x, y, z), s = 0..1 across, t = 0..1 down. Vertical ridges side by side, blended to one wavy sheet: keep their spacing below 1.7 r."""
    rng = np.random.default_rng(seed); kids = []
    for i in range(folds):
        q = rng.uniform(.8, 1.15); j = rng.uniform(-.2, .2)/folds; kids.append(spl(f"fall{i}", [(*path(min(1, max(0, i/(folds-1)+j*t)), t), (r[0]+(r[1]-r[0])*t)*q) for t in (0, .3, .65, 1)], c, blend if i else 0))
    if hem_y is not None: kids.append(box("hem", [0, hem_y+2, 0], [6, 4, 6], c, mode="intersect"))
    return grp(n, kids)


# ---------------------------------------------------------------- hair
def plait(n, pts, r, turns, c, per=4, tail=None, core=True, **k):
    """A three-strand plait along points (x, y, z) or (x, y, z, scale); r = half its width; `out` faces ref. tail = points of a loose end."""
    ref = V(k.pop("ref", (0, 0, 1))); P = [V([*p, 1]) if len(p) == 3 else V(p) for p in pts]; t = Tube([[*p[:3], r*p[3]] for p in P], ref); m = int(turns*per)+1; kids = []
    for s in range(3):
        q = []
        for i in range(m):
            u = i/(m-1); a = 2*math.pi*(turns*u+s/3); o = t.at(u); d = t.dir(u); x = unit(ref-d*(ref@d)); y = np.cross(d, x)
            q.append([*(o[:3]+y*o[3]*.52*math.sin(a)+x*o[3]*.34*math.sin(2*a)), o[3]*.50])
        kids.append(spl(f"strand{s}", q, c, 0))
    if tail: kids.append(spl("tail", tail, c, 0))
    return grp(n, kids, **k)
def hair_cap(c, dark, grow=.045, line=.80, temple=.30, back=.10, part=0, strands=7, sweep=1, width=1):
    """Hair combed back over the skull, in head units (put it in P.headgrp): line = height of the hairline at the front, temple = z of its edge at the side, back = its lowest y at the nape; part = x of the parting (None: none)."""
    g = 2*grow; kids = [ball("cap", [0, .655, -.080], [.635*width+g, .69+g, .80+g], c), ball("nape", [0, .36, -.235], [.50*width+g, .52, .46+g], c, blend=.06),
        ball("face_cut", [0, line-.445, .43], [.66*width, .89, .66-temple*.4], c, mode="sub", blend=.015), box("low_cut", [0, back-.5, 0], [2, 1, 2], c, mode="sub", blend=.02)]
    F = SDF(kids); x0 = part or 0; o = V(0, .60, -.06)
    for i in range(strands):
        b = math.radians(9+62*i/max(1, strands-1)); pts = []                # combed back over the skull, about the ear axis
        for ph in np.radians(np.linspace(34-20*i/strands, 34+154*sweep, 9)):
            d = V(math.sin(b), math.cos(b)*math.sin(ph), math.cos(b)*math.cos(ph)); p, nn = F.hits([o+d*1.6], [-d]); pts.append((*(p[0]+nn[0]*.006), .016))
        kids.append(spl(f"comb{i}", pts, dark, .008, mirror="x", mode="sub"))
    if part is not None: kids.append(spl("parting", [(x0, line+.03, .36, .014), (x0, .985, .20, .014), (x0*.9, 1.045, -.05, .014), (x0*.6, 1.0, -.27, .012)], dark, .006, mode="sub"))
    return kids


def ribbon(n, pts, w, c, across=(1, 0, 0), r=.010, blend=.010, **k):
    """A flat band of cloth along points, w wide in the direction `across`: two or three soft cords side by side."""
    m = max(2, math.ceil((w-2*r)/(1.5*r))+1); a = unit(across)
    return grp(n, [spl(f"cord{i}", [(*(V(p[:3])+a*(w/2-r)*(2*i/(m-1)-1)), r) for p in pts], c, blend if i else 0) for i in range(m)], **k)
def locks(n, rows, c, blend=.012, **k):
    """Tapering tufts of hair or fur: each row = [root, middle, tip, r_root, r_tip]."""
    return grp(n, [spl(f"lock{i}", [(*a, r0), (*b, r0*.85+r1*.15), (*d, r1)], c, blend if i else 0) for i, (a, b, d, r0, r1) in enumerate(rows)], **k)


# ---------------------------------------------------------------- writing it out
def T(is_, aka, mats, mount="ground", **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, **k, "layers": {n: ({"material": v} if isinstance(v, str) else v) for n, v in mats.items()}}
def save(d, cand, about, tags, layers):
    p = ROOT / d / "candidates"; p.mkdir(exist_ok=True); clean = lambda x: {k: ([clean(q) for q in v] if k == "children" else v) for k, v in x.items() if v is not None}
    layers = [{**l, "shapes": [clean(x) for x in l["shapes"]]} for l in layers]; json.dump({"about": about, "tags": tags, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    n = lambda x: sum(n(q) for q in x["children"]) if "children" in x else 1
    print(d.split("/")[-1], cand, "shapes", sum(n(x) for l in layers for x in l["shapes"]), {l["name"]: sum(n(x) for x in l["shapes"]) for l in layers})
