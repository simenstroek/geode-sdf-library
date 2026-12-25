"""REDO 53: giraffe, rhino, hippo, gorilla, panda, polar_bear, kangaroo, walrus.
Usage: python tools/designs/redo53.py [name ...]   (writes the candidate; no name: all)
`net` lays an irregular network of patches over a body: a relaxed Voronoi division of the skin, every cell one closed tube loop that fills it."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import basis, spl, unit, V, save, T, bigger, put
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches
from redo07 import flat, flip, soft
from redo18 import eye_pair
from redo30 import head_spot, facing, line, locks
from redo37 import gather, inside
from redo46 import relief, head_group, solid, hoofed, swell, ear_turn
from redo49 import out
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FUR = lambda m="fur": {"material": m, "hollow": True}
MEAT = "#a8443c"
DBG = {}


# ================================================================ giraffe
def net(F, rays, size, keep, gap, c, seed=1, relax=7, n="cell"):
    """rays: many of them, all over the skin. size(p): how wide a cell is there; keep(p): how much of its cell a patch fills (0: none); gap: half the pale line."""
    g = np.random.default_rng(seed); P, N = F.hits(rays); ok = abs(F(P)) < .004; P, N = P[ok], N[ok]; sz = np.array([size(p) for p in P])
    order = g.permutation(len(P)); seeds = []
    for i in order:      # dart throwing: no two seeds nearer than the size of the cell
        if all(np.linalg.norm(P[i]-P[j]) > .80*min(sz[i], sz[j])*(1 if N[i]@N[j] > -.2 else .3) for j in seeds): seeds.append(i)
    Q, M, Z = P[seeds].copy(), N[seeds].copy(), sz[seeds].copy()
    for _ in range(relax):
        d = np.linalg.norm(P[:, None]-Q[None], axis=2)/Z[None]+2.*(N@M.T < -.1); own = d.argmin(1)
        for k in range(len(Q)):
            a = own == k
            if a.sum() > 3: q = P[a].mean(0); j = np.where(a)[0][np.linalg.norm(P[a]-q, axis=1).argmin()]; Q[k], M[k], Z[k] = P[j], N[j], sz[j]
    out_ = []
    for k in range(len(Q)):
        f = keep(Q[k])
        if f <= 0: continue
        u = unit(np.cross(M[k], (0, 1, .01))); v = np.cross(M[k], u); poly = [V(x, y)*Z[k]*1.1 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        def clip(poly, h, e):
            r = []
            for a, b in zip(poly, poly[1:]+poly[:1]):
                da, db = a@h-e, b@h-e
                if da <= 0: r.append(a)
                if da*db < 0: r.append(a+(b-a)*(da/(da-db)))
            return r
        near = [j for j in np.argsort(np.linalg.norm(Q-Q[k], axis=1))[1:14] if M[j]@M[k] > -.1]; cut = []
        for j in near:
            w = Q[j]-Q[k]; h = V(w@u, w@v); l = np.linalg.norm(h)
            if l > 1e-6: cut.append((h/l, np.linalg.norm(w)*Z[k]/(Z[k]+Z[j])))
        def cell(e, poly=poly):
            for h, x in cut: poly = clip(poly, h, x-e) if len(poly) > 2 else poly
            return poly
        whole = cell(gap)
        if len(whole) < 3: continue
        cen = np.mean(whole, 0); inr = min(abs((b-a)[0]*(cen-a)[1]-(b-a)[1]*(cen-a)[0])/max(1e-6, np.linalg.norm(b-a)) for a, b in zip(whole, whole[1:]+whole[:1]) if np.linalg.norm(b-a) > .1*Z[k])
        inr = max(inr, .20*Z[k])*f; r = max(.012, .66*inr); loop = [cen+(p-cen)*f*g.uniform(.95, 1.06) for p in cell(gap+r*(1/f if f < 1 else 1))]
        while len(loop) > 3:      # corners that lie close together become one
            e_ = [np.linalg.norm(loop[i]-loop[i-1]) for i in range(len(loop))]; i = int(np.argmin(e_))
            if e_[i] > .32*Z[k] and len(loop) < 6: break
            loop[i-1] = (loop[i]+loop[i-1])/2; loop.pop(i)
        if len(loop) < 2: continue
        ring = loop+[loop[0]] if len(loop) > 2 else loop
        drop = lambda q: F.hits([(Q[k]+u*x+v*y-M[k]*.05, M[k], 1) for x, y in q])[0]; s_ = list(drop(ring)); full = [s_[0]]
        for a, b, x, y in zip(s_, s_[1:], ring, ring[1:]):      # a chord that would dive under a curved skin gets a point in the middle
            if abs(F((a+b)/2)[0]) > .72*r: full.append(drop([(x+y)/2])[0])
            full.append(b)
        s_ = full; mid = drop([sum(ring[:-1])/len(ring[:-1]) if len(ring) > 2 else ring[0]])[0]
        if len(ring) > 2 and np.linalg.norm(curve([[*q, 0] for q in s_], 8)[:, :3]-mid, axis=1).min() > .80*r: s_.append(mid)
        out_.append(spl(f"{n}{k}", [(*p, r) for p in s_], c, curvature=.35))
    return out_


def giraffe():
    C, K, MN, HF, IN, DK = "#efd9ac", "#bb6c34", "#a5602f", "#5b4b40", "#d9b594", "#4b372c"
    body = B.trunk([(2.440, .50, .235), (2.350, .30, .335), (2.290, .02, .365), (2.310, -.26, .345), (2.390, -.50, .285), (2.400, -.66, .190)], [(2.900, .36, .110), (2.930, .20, .115), (2.780, -.04, .120), (2.655, -.30, .115), (2.560, -.56, .105), (2.440, -.74, .075)], C, [(2.080, .42, .160), (2.010, .12, .170), (2.080, -.20, .150), (2.200, -.46, .120)], None, .10)
    np_ = [(0, 2.62, .42, .285), (0, 2.95, .62, .215), (.008, 3.36, .80, .172), (.018, 3.80, .93, .145), (.024, 4.18, 1.005, .126), (.024, 4.40, 1.045, .110)]
    neck = [spl("neck", np_, C, .12), spl("crest", [(0, 2.96, .32, .085), (0, 3.24, .56, .085), (.012, 3.70, .78, .080), (.022, 4.14, .895, .072), (.024, 4.42, .960, .060)], C, .10), ball("breast", [0, 2.36, .60], [.34, .46, .30], C, blend=.10)]
    legs, horn, J = hoofed(C, ((.13, 2.84, .24), (.205, 2.36, .560), (.200, 1.980, .370), (.168, 1.060, .430), (.156, .285, .420), (.156, 0, .505)), ((.150, 2.50, -.40), (.125, 2.240, -.740), (.215, 1.820, -.330), (.176, 1.060, -.660), (.160, .285, -.600), (.160, 0, -.510)), .112, .118, dict(r=.088, h=.130, horn=HF, cloven=True, turn=5), dict(r=.084, h=.125, horn=HF, cloven=True, turn=5), (.10, -.09, -.12, .10), .065)
    for q in ("fl", "fr"): w = V(J[q]["wri"]); legs.append(ball(q+"_knee", R(w+V(0, .0, .028)), [.125, .20, .110], C, blend=.03))
    at, ro, ln = (.024, 4.440, 1.060), (28, 17, -2), .680; h = B.Head(C)
    h.mass(ball("cranium", [0, .070, .10], [.340, .370, .420], C), spl("topline", [(0, .115, .06, .135), (0, .150, .24, .110), (0, .085, .46, .088), (0, .035, .70, .070), (0, .000, .88, .066)], C, .05), spl("middle", [(0, -.030, .14, .140), (0, -.045, .38, .108), (0, -.045, .64, .084), (0, -.055, .86, .084)], C, .05), ball("jowl", [.070, -.085, .18], [.140, .270, .33], C, blend=.05, **m_),
           spl("orbit", [(.125, .110, .17, .050), (.142, .118, .27, .050), (.112, .098, .39, .038)], C, .035, **m_), ball("muzzle", [0, -.060, .885], [.215, .205, .250], C, blend=.05), ball("chin", [0, -.150, .845], [.130, .090, .170], C, blend=.03), ball("lip", [0, -.090, .965], [.170, .125, .120], C, blend=.03), ball("horn_base", [.072, .235, .06], [.130, .160, .150], C, blend=.05, **m_), ball("forehead", [0, .200, .260], [.130, .110, .200], C, blend=.05))
    ep = ((.145, .098, .28), 64, 4); swell(h, *ep, .070, .32, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .072, .056, .046, -4, "#3f2616", C, "#241812", (1.05, .85), .010, face=.34)
    cutl = [B.groove("mouth", hF, side(), [(.985, -.118), (.92, -.122), (.82, -.112), (.70, -.088)], [.010, .012, .012, .009], DK, .014, **m_), B.lay("nostril", hF, look((.07, -.02, .92), 48, 22), [(-.034, .020), (.0, .006), (.026, -.022)], [.013, .017, .012], .002, "#33231c", mode="sub", **m_)]
    lash = [B.lay("lashes", B.Hide([*mass, ec[0]]), look(*ep), [(-.070, .040), (-.030, .068), (.020, .070), (.068, .040)], [.010, .014, .015, .011], .010, DK, **m_)]
    ear = lambda sg, r_: grp("ear", [spl("shell", [(0, -.05, 0, .040), (0, .07, 0, .066), (0, .19, -.006, .070), (0, .30, -.006, .040), (0, .365, 0, .014)], C), spl("cup", [(0, .03, .064, .028), (0, .11, .066, .050), (0, .20, .056, .052), (0, .30, .030, .021)], IN, .008, mode="sub")], at=[sg*.135, .160, .010], rotate=r_, blend=.03)
    oss = [spl("ossicone", [(.070, .22, .055, .058), (.078, .35, .025, .044), (.086, .455, -.005, .044)], K, **m_)]; knob = [spl("knob", [(.0855, .438, .000, .052), (.090, .490, -.015, .054), (.092, .515, -.022, .040)], DK, .0, **m_)]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06
    tl = [(0, 2.440, -.780, .070), (0, 2.300, -.880, .052), (.004, 2.000, -.930, .036), (.010, 1.640, -.940, .028), (.014, 1.440, -.930, .026)]; tail = [spl("tail", tl, C, .05)]
    tuft = [spl("tuft", [(.014, 1.480, -.932, .028), (.018, 1.300, -.930, .050), (.024, 1.080, -.920, .046), (.030, .880, -.905, .013)], DK), *[spl(f"strand{i}", [(.014+x*.4, 1.46, -.93+z*.4, .020), (.018+x, 1.26, -.93+z, .028), (.026+x*1.2, 1.06, -.92+z*1.2, .022), (.030+x*.7, l, -.90+z*.6, .0102)], (DK, "#5d463a")[i % 2], .006) for i, (x, z, l) in enumerate(((.034, .0, .86), (-.034, .004, .94), (.0, -.036, .90), (.0, .034, .83)))]]
    coat = [*body, *neck, *legs, *sk]; F = B.Hide(coat); fd = []
    for sg in (1, -1):
        j = .02*sg; fd += relief(F, side(sg), [([(.13+j, 2.80), (.10, 2.52), (.17, 2.22), (.26, 2.04)], .034, .018), ([(-.26, 2.52), (-.18+j, 2.28), (-.20, 2.08)], .032, .014)], C, f"fold{sg}_")
    # ---- patches
    up = [x for x in [*body, *neck, *legs] if not any(k in x["name"] for k in ("cannon", "sinew", "pastern", "dewclaws", "shank"))]
    bz = wrap([(0, 2.34, .72), (0, 2.34, .20), (0, 2.36, -.30), (0, 2.38, -.80)]); nk = wrap([p[:3] for p in np_], up=(0, 0, -1)); rays = [bz(t, a) for t in np.linspace(0, 1, 46) for a in np.linspace(-180, 180, 61)[:-1]]+[nk(t, a) for t in np.linspace(.10, 1, 56) for a in np.linspace(-180, 180, 37)[:-1]]
    for q, jj in J.items(): a, b = ("elb", "wri") if q[0] == "f" else ("sti", "hock"); lw = wrap([V(jj[a])+V(0, .28, 0), jj[a], jj[b]], up=(0, 0, 1)); rays += [lw(t, x) for t in np.linspace(0, 1, 30) for x in np.linspace(-180, 180, 21)[:-1]]
    def zone(p):
        x, y, z = p
        if y > 2.75 and z > .15: return "neck"
        return "leg" if y < 2.0 else "body"
    size = lambda p: {"neck": float(np.interp(p[1], (2.75, 3.4, 4.4), (.34, .27, .19))), "leg": float(np.interp(p[1], (1.1, 1.6, 2.05), (.115, .165, .27))), "body": .35}[zone(p)]
    def keep(p):
        x, y, z = p
        if zone(p) == "leg": return 0 if y < 1.24 or (abs(x) < .15) else float(np.interp(y, (1.20, 1.7, 2.0), (.50, .80, 1)))
        if zone(p) == "body" and (y < 2.0+.07*math.sin(9*z) or (y < 2.13 and abs(x) < .16)): return 0
        return 1.
    DBG.update(locals()); cells = net(F, rays, size, keep, .0165, K, 5); print("cells", len(cells))
    brown = patches("patches", up, cells, K, .009, blend=0)
    HM = B.Hide(mass); hp = [ball("blaze", [0, .200, .24], [.190, .24, .62], K, rotate=[14, 0, 0]), *[B.lay(f"cheek{sg}{i}", HM, side(sg), p, r, 0, K) for sg in (1, -1) for i, (p, r) in enumerate((([(.100, -.045), (.150, -.105)], [.038, .034]), ([(.245, -.085), (.290, -.120)], [.032, .026]), ([(.365, .010), (.420, -.030)], [.026, .022]), ([(.070, -.170), (.110, -.200)], [.026, .024]), ([(.395, -.105), (.440, -.115)], [.020, .016])))]]
    face = [patches("face", mass, hp, K, .011, blend=0)]
    # mane: short stiff tufts from between the ears to the withers
    mane = []; m = 19; mw = wrap([p[:3] for p in np_], up=(0, 0, -1))
    for i in range(m):
        t = i/(m-1); u = .17+.83*t; (o, d, _), (o2, _, _) = mw(u, 0), mw(min(1, u+.02), 0); p = F.hits([mw(u, 0)])[0][0]; l = .050+.040*math.sin(math.pi*min(1, t*.9+.10)); d = unit(unit(d)+V(0, .28, 0))
        mane.append(B.muscle(f"mane{i}", p-d*.045, p+d*l*(1.08 if i % 3 else .92),   .046, .138, MN if i % 2 else tone(MN, K, .45), .004, out=(1, 0, 0), long=1.16))
    HB = lambda q: V(at)+rot(ro)@(V(q)*ln); mane += [spl(f"poll{i}", [(*HB((0, .235-.05*i, -.02-.06*i)), .030), (*HB((0, .310-.05*i, -.075-.07*i)), .022), (*HB((0, .340-.05*i, -.115-.07*i)), .0102)], MN, .006) for i in range(2)]
    Ls = [("Meat", inflate(body, -.06, MEAT), .6), ("Fur_cream", [grp("coat", [*coat, *tail, *fd, H("Cuts", solid(cutl), mode="sub"), H("Head", [*ec, ear(1, ear_turn(ro, (.86, .42, -.20), (.35, .1, 1))), ear(-1, ear_turn(ro, (-.80, .52, -.10), (-.05, .1, 1)))], blend=.006)])], .85),
          ("Fur_brown_patches", [brown, H("Face_patches", face), H("Ossicones", oss)], .85), ("Hair_mane", [*mane, *tuft, H("Knobs", [*knob, *lash])], .8), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("giraffe", "c02", "Giraffe standing tall, its long neck in a slight S and the head a little turned. Mass: short deep body whose back slopes from high withers to a low croup, long legs on true joints (shoulder blade, elbow, knee, stifle, hock, fetlock) with cloven hooves. Added: an irregular net of brown patches, every cell of a relaxed division of the skin filled by one closed loop and clipped to a skin 9 mm proud, large on the body, longer and smaller up the neck, shrinking to nothing above knee and hock; blaze and cheek spots, two horn knobs, lashes, short upright mane, thin tail with a dark tuft. Cut: ears, lids, nostrils, mouth, hoof clefts, soft folds. Mirror: face only.",
        "giraffe", ["baby giraffe"], ["forest"], Ls, {"Meat": "meat", "Fur_cream": FUR(), "Fur_brown_patches": FUR(), "Hair_mane": "hair", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"giraffe", "c02", V(at)+rot(ro)@(V(0, .195, .22)*ln), .38*ln, 1, facing(ro))


# ================================================================ rhino, hippo: thick skin on pillars
def crease(n, F, v, pts, w, d, c, dark, lip=.55, by=(0, 0)):
    """A deep fold of thick skin: a cut that runs out at its ends, and beside it (`by` away in the numbers of v) the rolled edge of the plate that hangs over it. -> (lips, cuts)"""
    q = [tuple(x) for x in curve([(*p, 0, .02) for p in pts], 5)[::2, :2]]; m = len(q); f = [math.sin(math.pi*min(1, .12+.88*t if t < .5 else 1-.88*(t-.12)))**.6 for t in np.linspace(0, 1, m)]
    rl = [B.lay(n+"_lip", F, v, [(a+by[0], b+by[1]) for a, b in q], [w*1.7*max(.35, x) for x in f], [-w*1.7*max(.35, x)*(1-lip*x*.6) for x in f], c, w*1.6)] if by != (0, 0) else []
    return rl, [B.lay(n, F, v, q, [w*max(.4, x) for x in f], [w*max(.4, x)*.55-d*x*.8 for x in f], dark, w*.9, mode="sub")]
def pillar_foot(q, f, r, h, rays, c, nail, nw, legs):
    """Round foot at f = (x, z) with toes along `rays` (degrees off straight ahead) and a broad nail on each. -> (skin, nails)"""
    sk = [ball(q+"_foot", [f[0], h*.42, f[1]], [2.05*r, h*1.05, 2.15*r], c, blend=r*.35)]; nails = []; D = [V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for a in rays]
    for i, d in enumerate(D): sk.append(ball(f"{q}_toe{i}", R(V(f[0], h*.36, f[1])+d*r*.80), [r*.80, h*.84, r*.80], c, blend=r*.12))
    TF = B.Hide([*legs, *sk])
    for i, d in enumerate(D): nails.append(B.spot(f"{q}_nail{i}", TF, lambda x, y, d=d: (V(f[0], h*.27, f[1]), unit(d+V(0, .12, 0)), 1), (0, 0), nw, nail, .014))
    return sk, nails


def rhino():
    C, D, HN, NA, HR = "#b0a99e", "#7d766d", "#cbb692", "#d3c7b1", "#4f4740"
    core = B.trunk([(1.030, .66, .400), (1.000, .30, .505), (.970, -.16, .545), (1.010, -.62, .520), (1.070, -.95, .420), (1.040, -1.14, .300)], [(1.440, .62, .220), (1.500, .38, .200), (1.370, .00, .200), (1.390, -.50, .210), (1.350, -.88, .205), (1.140, -1.20, .165)], C, [(.760, .52, .270), (.660, .08, .300), (.680, -.42, .300), (.830, -.86, .230)], C, .14)
    legs, nails, J = [], [], {}
    for q, sg, dz in (("fl", 1, .10), ("fr", -1, -.09)):
        J[q] = [(sg*x, y, z, w) for x, y, z, w in ((.27, 1.20, .52, .300), (.345, .88, .58, .245), (.350, .60, .59+dz*.5, .172), (.345, .36, .60+dz, .140), (.345, .16, .63+dz, .150))]
        legs += [spl(q+"_leg", J[q], C, .12), ball(q+"_elbow", [sg*.375, .74, .43+dz*.3], [.24, .34, .30], C, blend=.09), ball(q+"_knee", [sg*.348, .42, .645+dz*.9], [.25, .28, .24], C, blend=.07)]
    for q, sg, dz in (("hl", 1, -.10), ("hr", -1, .09)):
        J[q] = [(sg*x, y, z, w) for x, y, z, w in ((.26, 1.08, -.78, .390), (.350, .80, -.72+dz*.3, .275), (.360, .56, -.84+dz*.6, .178), (.350, .35, -.965+dz, .135), (.350, .16, -.93+dz, .145))]
        legs += [spl(q+"_leg", J[q], C, .12), ball(q+"_stifle", [sg*.385, .72, -.60+dz*.3], [.28, .36, .30], C, blend=.10), ball(q+"_hock", [sg*.352, .43, -1.03+dz], [.19, .28, .18], C, blend=.07)]
    for q, x in J.items():
        a, b = pillar_foot(q, (x[-1][0], x[-1][2]+.02), .160, .200, [y+6*np.sign(x[-1][0]) for y in (-52, 0, 52)], C, NA, (.115, .120), [y for y in legs if y["name"].startswith(q)]); legs += a; nails += b
    neck = [spl("neck", [(0, 1.200, .66, .410), (.004, 1.215, .92, .345), (.012, 1.220, 1.08, .300)], C, .13), spl("throat", [(0, .92, .74, .220), (.006, 1.00, 1.00, .180)], C, .10)]
    at, ro, ln = (.018, 1.250, 1.020), (21, 13, -1), .960; h = B.Head(C)
    h.mass(ball("cranium", [0, .100, .10], [.460, .420, .500], C), spl("topline", [(0, .200, -.02, .135), (0, .130, .30, .125), (0, .120, .56, .125), (0, .085, .82, .130)], C, .07), spl("middle", [(0, -.030, .12, .215), (0, -.050, .42, .165), (0, -.060, .70, .150), (0, -.080, .86, .145)], C, .07), ball("jowl", [.105, -.120, .20], [.210, .400, .440], C, blend=.07, **m_), spl("orbit", [(.185, .135, .30, .050), (.200, .140, .40, .050), (.165, .125, .50, .042)], C, .05, **m_),
           grp("lip", [box("square", [0, -.120, .885], [.385, .200, .230], C, round=.75)], blend=.06), ball("lip_side", [.125, -.145, .860], [.170, .190, .300], C, blend=.05, **m_), spl("jaw", [(0, -.185, .30, .110), (0, -.215, .58, .092), (0, -.232, .82, .078)], C, .04), ball("chin", [0, -.250, .840], [.280, .110, .190], C, blend=.04))
    ep = ((.190, .070, .385), 72, 2); swell(h, *ep, .046, .30, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .047, .034, .030, -8, "#5a3a22", C, "#3b332d", (.80, .85), .010, face=.32)
    cutl = [B.lay("mouth", hF, side(), [(1.0, -.205), (.93, -.206), (.80, -.196), (.68, -.176), (.60, -.190)], [.012, .014, .015, .014, .010], [.0, -.004, -.004, -.004, .002], "#5d5047", .008, mode="sub", **m_), B.lay("nostril", hF, look((.10, -.03, .92), 58, 10), [(-.040, .010), (-.005, .026), (.034, .004), (.030, -.026)], [.015, .022, .020, .012], [.004, -.006, -.006, .004], "#4a3f38", .008, mode="sub", **m_)]
    ck = look((.19, .07, .385), 72, 2); HF = lambda n, v, pts, w, d: B.groove(n, hF, v, pts, [w*.6, *[w]*(len(pts)-2), w*.6], D, d, blend=.012, **m_)
    cutl += [HF("under_eye", ck, [(-.085, -.020), (-.040, -.066), (.030, -.066), (.085, -.025)], .012, .011), HF("under_eye2", ck, [(-.075, -.085), (.0, -.112), (.080, -.080)], .011, .009), HF("over_eye", ck, [(-.075, .055), (.0, .078), (.070, .050)], .011, .010), HF("face_fold", side(), [(.10, .02), (.135, -.10), (.215, -.22), (.33, -.26)], .016, .014), HF("nose_fold", side(), [(.715, .060), (.690, -.010), (.705, -.080)], .012, .010), HF("nose_fold2", side(), [(.640, .050), (.620, -.010), (.630, -.070)], .011, .009)]
    horns = []
    for n, pts in (("nose_horn", [(0, .130, .800, .118), (0, .235, .855, .100), (0, .400, .885, .078), (0, .570, .860, .052), (0, .700, .800, .028), (0, .760, .760, .0110)]), ("brow_horn", [(0, .160, .525, .096), (0, .245, .550, .078), (0, .345, .552, .048), (0, .425, .530, .0115)])):
        b = pts[0]; k = [spl(n, pts, HN), spl(n+"_root", [(0, b[1], b[2]-.004, b[3]*1.16), (0, b[1]+.045, b[2]+.020, b[3]*1.06)], shade(HN, .82), .020)]; NF = B.Hide(k); nw = wrap([p[:3] for p in pts], up=(0, 0, 1))
        k += [B.lay(f"{n}_ring{i}", NF, nw, [(t, a) for a in range(0, 390, 60)], .011, .005, shade(HN, .72), .010, mode="sub") for i, t in enumerate((.20, .31, .43) if n[0] == "n" else (.30, .46))]; horns.append(grp(n, k))
    def ear(sg, r_): return grp("ear", [spl("stalk", [(0, -.06, 0, .062), (0, .04, 0, .062)], C), spl("shell", [(0, .02, 0, .060), (0, .11, -.004, .086), (0, .21, -.004, .076), (0, .285, 0, .036), (0, .315, .002, .014)], C, .02), spl("cup", [(0, .060, .070, .026), (0, .12, .072, .062), (0, .21, .062, .056), (0, .285, .034, .020)], "#8d8076", .010, mode="sub")], at=[sg*.165, .250, .020], rotate=r_, blend=.05)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .12; tl = [(0, 1.190, -1.300, .070), (0, 1.060, -1.375, .050), (.004, .860, -1.395, .038), (.010, .700, -1.390, .034)]; tail = [spl("tail", tl, C, .05)]
    tuft = [spl("tuft", [(.010, .720, -1.390, .034), (.014, .610, -1.392, .046), (.018, .470, -1.385, .014)], HR), *[spl(f"strand{i}", [(.010+x*.4, .70, -1.39+z*.4, .018), (.014+x, .58, -1.39+z, .022), (.018+x*1.1, l, -1.385+z, .0102)], HR, .006) for i, (x, z, l) in enumerate(((.026, 0, .46), (-.026, .008, .50), (0, -.028, .44)))]]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); lips, deep = [], []; bw = wrap([(0, 1.02, .95), (0, 1.02, .40), (0, 1.02, -.30), (0, 1.02, -1.10)])
    zt = lambda z: (.95-z)/2.05
    def fold(n, v, pts, w, d, by=(0, 0), lip=.55): a, b = crease(n, F, v, pts, w, d, C, D, lip, by); lips.extend(a); deep.extend(b)
    fold("behind_shoulder", bw, [(zt(.13), -128), (zt(.20), -96), (zt(.14), -60), (zt(.17), -25), (zt(.18), 0), (zt(.17), 25), (zt(.16), 60), (zt(.22), 96), (zt(.15), 128)], .022, .040, (-.030, 0))
    fold("collar", bw, [(zt(.74), -112), (zt(.66), -80), (zt(.67), -40), (zt(.70), 0), (zt(.67), 40), (zt(.67), 80), (zt(.76), 112)], .020, .036, (-.028, 0)); fold("collar2", bw, [(zt(.86), -120), (zt(.80), -80), (zt(.82), -35), (zt(.84), 0), (zt(.82), 35), (zt(.79), 80), (zt(.88), 120)], .015, .024)
    for sg in (1, -1):
        v = side(sg); j = .02*sg
        fold(f"hip{sg}", v, [(-.44+j, 1.42), (-.47, 1.20), (-.50+j, .98), (-.46, .76)], .021, .038, (-.052, 0)); fold(f"thigh{sg}", v, [(-.50, .86+j), (-.72, .84), (-.98, .90), (-1.12, .98)], .016, .024, (0, .042)); fold(f"arm{sg}", v, [(.28, .80), (.44, .735-j), (.64, .745), (.80, .82)], .018, .030, (0, .046)); fold(f"tail_fold{sg}", back, [(sg*.115, 1.28), (sg*.155, 1.08), (sg*.140, .88)], .016, .022)
        for i, z in enumerate((.02, -.10, -.22, -.33)): deep.append(B.groove(f"rib{sg}{i}", F, v, [(z+j, 1.17-.02*i), (z-.035, 1.00), (z-.02, .82)], [.022, .030, .018], C, .010, blend=.05))
        q = "l" if sg > 0 else "r"
        for p, ys in (("f"+q, (.52, .40, .27)), ("h"+q, (.52, .40, .27))):
            lw = wrap([x[:3] for x in J[p][1:]], up=(0, 0, 1)); T_, Bt = J[p][1][1], J[p][-1][1]
            for i, y in enumerate(ys): t = (T_-y)/(T_-Bt); w = 88+14*(-1)**i; deep.append(B.groove(f"ring_{p}{i}", F, lw, [(t-.03, sg*16-w), (t+.012*(-1)**i, sg*16-w*.4), (t+.015, sg*16+w*.4), (t-.03, sg*16+w)], [.010, .015, .015, .010], D, .013, blend=.016))
    Ls = [("Meat", inflate(core, -.07, MEAT), .6), ("Skin_grey", [grp("skin", [*coat, *lips, *tail, H("Head", [*ec, ear(1, ear_turn(ro, (.42, 1, -.10), (.55, .12, 1))), ear(-1, ear_turn(ro, (-.50, 1, -.22), (-.75, .10, .7)))], blend=.012), *deep, H("Cuts", solid(cutl), mode="sub", blend=.006)])], .85), ("Horn_horns", [H("Horns", horns), *nails], .5), ("Hair_tail", tuft, .8), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("rhino", "c02", "White rhinoceros standing, its long head carried low and a little turned. Mass: deep barrel with a hump over the shoulders, pillar legs with elbow, knee, stifle and hock on round feet of three toes; long head with a dished brow, deep jowl and a wide square lip. Cut: deep folds that divide the hide into plates (collar, behind the shoulder, before the hip, over arm and thigh), each with the rolled edge of the plate beside it; faint ribs, rings round the legs, folds of the eye, mouth, nostrils, lids. Added: two horns with growth rings, tube ears, broad nails, tail with a tuft. Mirror: face; ears, legs and folds differ.",
        "rhino", ["rhinoceros"], ["forest"], Ls, {"Meat": "meat", "Skin_grey": FUR("skin"), "Horn_horns": "horn", "Hair_tail": "hair", "Obsidian_eyes": "obsidian"}, floor=("Skin_grey", "Horn_horns"))
    head_spot(AN+"rhino", "c02", V(at)+rot(ro)@(V(0, .235, .24)*ln), .42*ln, 1, facing(ro))


def hippo():
    C, D, P_, PD, IV, NA = "#a3929a", "#7c6a73", "#dda39b", "#c07f7a", "#f0e6cd", "#d8c0b2"
    core = B.trunk([(.900, .55, .460), (.870, .15, .565), (.850, -.35, .600), (.880, -.80, .550), (.900, -1.06, .420)], [(1.240, .50, .210), (1.265, .10, .205), (1.250, -.40, .220), (1.190, -.85, .230), (1.000, -1.17, .210)], C, [(.620, .45, .270), (.555, .00, .285), (.555, -.50, .290), (.650, -.90, .240)], C, .16)
    legs, nails, J = [], [], {}
    for q, sg, dz in (("fl", 1, .09), ("fr", -1, -.08)):
        J[q] = [(sg*x, y, z, w) for x, y, z, w in ((.30, .92, .44, .310), (.385, .62, .48, .240), (.390, .40, .50+dz*.6, .168), (.385, .24, .52+dz, .142), (.385, .13, .54+dz, .145))]; legs += [spl(q+"_leg", J[q], C, .13), ball(q+"_elbow", [sg*.41, .50, .37+dz*.3], [.24, .28, .28], C, blend=.09)]
    for q, sg, dz in (("hl", 1, -.09), ("hr", -1, .08)):
        J[q] = [(sg*x, y, z, w) for x, y, z, w in ((.30, .88, -.80, .380), (.390, .60, -.76+dz*.3, .265), (.395, .40, -.84+dz*.6, .172), (.385, .24, -.92+dz, .140), (.385, .13, -.89+dz, .145))]; legs += [spl(q+"_leg", J[q], C, .13), ball(q+"_hock", [sg*.388, .31, -.98+dz], [.19, .22, .18], C, blend=.07)]
    for q, x in J.items():
        a, b = pillar_foot(q, (x[-1][0], x[-1][2]+.02), .155, .170, [y+5*np.sign(x[-1][0]) for y in (-66, -22, 22, 66)], C, NA, (.082, .082), [y for y in legs if y["name"].startswith(q)]); legs += a; nails += b
    neck = [spl("neck", [(0, .980, .62, .470), (.006, .985, .88, .425), (.014, .990, 1.06, .370)], C, .15)]
    at, ro, ln = (.022, 1.050, 1.040), (13, 13, -1), .900; h = B.Head(C)
    h.mass(ball("cranium", [0, .060, .06], [.620, .520, .560], C), ball("jowl", [.170, -.130, .12], [.320, .480, .480], C, blend=.09, **m_), spl("bridge", [(0, .110, .15, .190), (0, .055, .42, .165), (0, .040, .68, .160)], C, .09), spl("middle", [(0, -.080, .22, .240), (0, -.095, .48, .205), (0, -.090, .72, .220)], C, .09),
           grp("muzzle", [box("block", [0, -.045, .795], [.640, .360, .440], C, round=.95)], blend=.10), ball("pad", [.165, -.020, .840], [.330, .350, .360], C, blend=.07, **m_), ball("lip_side", [.230, -.150, .740], [.190, .260, .400], C, blend=.06, **m_), ball("nose_rise", [.105, .120, .880], [.170, .130, .180], C, blend=.05, **m_),
           ball("eye_rise", [.190, .245, .180], [.200, .200, .250], C, blend=.07, **m_), ball("ear_root", [.215, .245, -.050], [.150, .150, .150], C, blend=.06, **m_))
    jaw = [ball("jaw", [0, -.255, .600], [.520, .200, .640], P_), ball("jaw_front", [0, -.262, .800], [.480, .165, .300], P_, blend=.05), ball("jaw_side", [.150, -.235, .420], [.240, .240, .420], P_, blend=.06, **m_)]
    ep = ((.205, .275, .200), 62, 14); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .054, .040, .036, -4, "#6d4326", P_, "#7a4a46", (.72, .82), .012, face=.36)
    JF = B.Hide([*mass, *jaw]); LC = "#7b4d4d"
    def two(n, F_, v, pts, w, d, c, b=.010): return B.groove(n, F_, v, pts, [w*.6, *[w]*(len(pts)-2), w*.6], c, d, blend=b, **m_)
    cutl = [B.lay("nostril", hF, look((.105, .13, .90), 28, 40), [(-.034, .022), (-.004, .012), (.026, -.018)], [.018, .026, .016], [.004, -.008, .004], "#5c4349", .010, mode="sub", **m_), two("eye_fold", hF, look(ep[0], 62, 14), [(-.080, -.030), (-.030, -.078), (.040, -.076), (.090, -.030)], .012, .012, PD), two("eye_fold2", hF, look(ep[0], 62, 14), [(-.080, -.095), (.0, -.128), (.085, -.095)], .011, .009, PD), two("cheek_fold", hF, side(), [(.42, .06), (.365, -.04), (.36, -.13)], .017, .014, D), two("cheek_fold2", hF, side(), [(.34, .09), (.285, .0), (.275, -.10)], .014, .010, D), two("nose_line", hF, side(), [(.60, .06), (.575, -.03), (.585, -.12)], .013, .009, D), two("chin_fold", hF, side(), [(.16, -.24), (.05, -.12), (.03, .02)], .018, .015, PD)]
    teeth = [spl("tusk", [(.190, -.260, .885, .034), (.205, -.195, .925, .030), (.208, -.140, .925, .015)], IV, **m_), *[spl(f"incisor{i}", [(x, -.250, .950, .022), (x, -.205, .985, .018)], IV, **m_) for i, x in enumerate((.050,))]]
    ear = lambda sg, r_: grp("ear", [spl("shell", [(0, -.03, 0, .040), (0, .045, 0, .062), (0, .110, -.004, .055), (0, .160, 0, .022)], C), spl("cup", [(0, .020, .048, .020), (0, .060, .050, .044), (0, .115, .042, .034), (0, .150, .024, .012)], P_, .006, mode="sub")], at=[sg*.225, .300, -.060], rotate=r_, blend=.025)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .15; tail = [spl("tail", [(0, 1.020, -1.330, .075), (0, .900, -1.420, .060), (0, .760, -1.440, .048), (0, .680, -1.435, .022)], C, .06)]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); lips, deep = [], []; bw = wrap([(0, .92, 1.10), (0, .92, .60), (0, .90, -.10), (0, .90, -1.05)]); zt = lambda z: (1.10-z)/2.15
    def fold(n, v, pts, w, d, by=(0, 0), lip=.45, c=PD): a, b = crease(n, F, v, pts, w, d, C, c, lip, by); lips.extend(a); deep.extend(b)
    fold("neck1", bw, [(zt(.80), -118), (zt(.77), -80), (zt(.80), -35), (zt(.82), 0), (zt(.80), 35), (zt(.76), 80), (zt(.82), 118)], .020, .032, (-.026, 0)); fold("neck2", bw, [(zt(.64), -112), (zt(.62), -78), (zt(.65), -35), (zt(.67), 0), (zt(.64), 35), (zt(.61), 78), (zt(.66), 112)], .018, .028, (-.026, 0)); fold("neck3", bw, [(zt(.50), -88), (zt(.505), -50), (zt(.53), -14), (zt(.53), 14), (zt(.50), 50), (zt(.49), 90)], .014, .018)
    for sg in (1, -1):
        v = side(sg); j = .02*sg; q = "l" if sg > 0 else "r"
        fold(f"arm{sg}", v, [(.20, .66+j), (.34, .57), (.52, .56), (.68, .64)], .017, .026, (0, .044)); fold(f"thigh{sg}", v, [(-.52, .62), (-.70, .56+j), (-.92, .60), (-1.08, .70)], .017, .024, (0, .044)); fold(f"flank{sg}", v, [(-.50+j, .98), (-.55, .82), (-.54, .66)], .017, .020)
        for p in ("f"+q, "h"+q):
            lw = wrap([x[:3] for x in J[p][1:]], up=(0, 0, 1)); T_, Bt = J[p][1][1], J[p][-1][1]
            for i, y in enumerate((.36, .265, .19)): t = (T_-y)/(T_-Bt); w = 95+12*(-1)**i; deep.append(B.groove(f"ring_{p}{i}", F, lw, [(t-.03, sg*10-w), (t+.012*(-1)**i, sg*10-w*.4), (t+.012, sg*10+w*.4), (t-.03, sg*10+w)], [.010, .015, .015, .010], PD, .012, blend=.014))
    pink = [patches("belly", [*core, *neck], [spl("under", [(0, .46, .86, .24), (0, .30, .40, .28), (0, .24, -.10, .30), (0, .24, -.55, .30), (0, .34, -.98, .20)], P_), ball("throat", [0, .60, 1.10], [.60, .44, .50], P_), *[ball(f"edge{i}", [sg*x, y, z], [.30, .22, l], P_) for sg in (1, -1) for i, (x, y, z, l) in enumerate(((.40, .42, .12, .34), (.42, .40, -.22, .40), (.42, .44, -.48, .28), (.34, .54, .76, .26)))]], P_, .007, blend=.05)]
    Ls = [("Meat", inflate(core, -.08, MEAT), .6), ("Skin_grey_purple", [grp("skin", [*coat, *lips, *tail, H("Head", [ear(1, ear_turn(ro, (.62, 1, -.15), (.50, .05, 1))), ear(-1, ear_turn(ro, (-.55, 1, -.35), (-.65, .10, .8)))], blend=.012), *deep, H("Cuts", solid(cutl), mode="sub", blend=.006)])], .7), ("Skin_pink", [*pink, H("Jaw", jaw), H("Lids", ec)], .7), ("Ivory_teeth", [H("Teeth", teeth), *nails], .4), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("hippo", "c02", "Hippopotamus standing on short legs, its enormous head low and a little turned, mouth closed. Mass: one long barrel that hangs close to the ground, thick neck without a waist, pillar legs on feet of four toes; head with a narrow bridge between a broad skull and a swollen square muzzle, eyes, ears and nostrils raised on top. Cut: pink folds round the neck, over the legs and under the eyes, slit nostrils, ear cups, lids. Added: pink lower jaw, belly, lids and ear insides, the tips of two tusks and two teeth between the lips, nails, short flat tail. Mirror: face; ears, legs and folds differ.",
        "hippo", ["hippopotamus"], ["forest"], Ls, {"Meat": "meat", "Skin_grey_purple": FUR("skin"), "Skin_pink": FUR("skin"), "Ivory_teeth": "ivory", "Obsidian_eyes": "obsidian"}, floor=("Skin_grey_purple", "Ivory_teeth"))
    head_spot(AN+"hippo", "c02", V(at)+rot(ro)@(V(0, .270, .04)*ln), .56*ln, 1, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("giraffe", "rhino", "hippo", "gorilla", "panda", "polar_bear", "kangaroo", "walrus")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
