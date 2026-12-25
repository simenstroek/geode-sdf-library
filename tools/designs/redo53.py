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
            if abs(F((a+b)/2)[0]) > .95*r: full.append(drop([(x+y)/2])[0])
            full.append(b)
        s_ = full; mid = drop([sum(ring[:-1])/len(ring[:-1]) if len(ring) > 2 else ring[0]])[0]
        if len(ring) > 2 and np.linalg.norm(curve([[*q, 0] for q in s_], 8)[:, :3]-mid, axis=1).min() > .92*r: s_.append(mid)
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
    tuft = [spl("tuft", [(.014, 1.480, -.932, .028), (.018, 1.300, -.930, .050), (.024, 1.080, -.920, .046), (.030, .880, -.905, .013)], DK), *[spl(f"strand{i}", [(.014+x*.4, 1.46, -.93+z*.4, .020), (.018+x, 1.26, -.93+z, .028), (.026+x*1.2, 1.06, -.92+z*1.2, .022), (.030+x*.7, l, -.90+z*.6, .0102)], (DK, "#5d463a")[i % 2], .006) for i, (x, z, l) in enumerate(((.034, .010, .86), (-.030, -.022, .94)))]]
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
    size = lambda p: {"neck": float(np.interp(p[1], (2.75, 3.4, 4.4), (.35, .250, .178))), "leg": float(np.interp(p[1], (1.1, 1.6, 2.05), (.115, .165, .27))), "body": .42}[zone(p)]
    def keep(p):
        x, y, z = p
        if zone(p) == "leg": return 0 if y < 1.24 or (abs(x) < .15) else float(np.interp(y, (1.20, 1.7, 2.0), (.50, .80, 1)))
        if zone(p) == "body" and (y < 2.0+.07*math.sin(9*z) or (y < 2.13 and abs(x) < .16)): return 0
        return 1.
    DBG.update(locals()); cells = net(F, rays, size, keep, .0165, K, 5); print("cells", len(cells))
    brown = patches("patches", up, cells, K, .009, blend=0)
    HM = B.Hide(mass); hp = [ball("blaze", [0, .200, .24], [.190, .24, .62], K, rotate=[14, 0, 0]), *[B.lay(f"cheek{sg}{i}", HM, side(sg), p, r, 0, K) for sg in (1, -1) for i, (p, r) in enumerate((([(.100, -.045), (.150, -.105)], [.038, .034]), ([(.245, -.085), (.290, -.120)], [.032, .026]), ([(.365, .010), (.420, -.030)], [.026, .022]), ([(.070, -.170), (.110, -.200)], [.026, .024])))]]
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
def crease(n, F, v, pts, w, d, c, dark, lip=.5, by=(0, 0)):
    """A deep fold of thick skin: a soft valley that runs out at its ends, a darker line in its bottom, and beside it (`by` away in the numbers of v) the thick rolled edge of the plate that hangs over it. -> (lips, cuts)"""
    q = [tuple(x) for x in curve([(*p, 0, .02) for p in pts], 5)[::2, :2]]; m = len(q); f = [max(.30, math.sin(math.pi*t)**.55) for t in np.linspace(.03, .97, m)]
    e = [0 if i in (0, m-1) else 1 for i in range(m)]; r1, r2 = [w*1.7*x for x in f], [max(.0102, w*.62*x) for x in f]      # the ends lie outside the skin, so that a cut fades out
    rl = [B.lay(n+"_lip", F, v, [(a+by[0], b+by[1]) for a, b in q], [w*2.2*x for x in f], [-w*2.2*x*(1-lip*x*.62) if y else -w*2.2*x*1.05 for x, y in zip(f, e)], c, w*3)] if by != (0, 0) else []
    return rl, [B.lay(n+"_valley", F, v, q, r1, [r*.9-d*x*.75 if y else r*1.1+w*1.2 for r, x, y in zip(r1, f, e)], c, w*2.2, mode="sub"), B.lay(n, F, v, q, r2, [r*.8-d*x*1.05 if y else r*1.1+w*.5 for r, x, y in zip(r2, f, e)], dark, w*.5, mode="sub")]
def vale(n, F, v, pts, w, d, c, blend):
    """A soft shallow furrow round a limb; its ends lie outside the skin, so that it fades out."""
    return B.lay(n, F, v, pts, w, [w[0]+blend, *[x-d for x in w[1:-1]], w[-1]+blend], c, blend, mode="sub")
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
    h.mass(ball("cranium", [0, .100, .10], [.460, .420, .500], C), spl("topline", [(0, .200, -.02, .135), (0, .130, .30, .125), (0, .120, .56, .125), (0, .085, .82, .130)], C, .07), spl("middle", [(0, -.030, .12, .215), (0, -.050, .42, .165), (0, -.060, .70, .150), (0, -.080, .86, .145)], C, .07), ball("jowl", [.105, -.120, .20], [.210, .400, .440], C, blend=.07, **m_), ball("orbit", [.165, .090, .39], [.115, .140, .270], C, blend=.07, **m_),
           box("square", [0, -.120, .885], [.385, .200, .230], C, round=.75, blend=.06), ball("lip_side", [.125, -.145, .860], [.170, .190, .300], C, blend=.05, **m_), spl("jaw", [(0, -.185, .30, .110), (0, -.215, .58, .092), (0, -.232, .82, .078)], C, .04), ball("chin", [0, -.250, .840], [.280, .110, .190], C, blend=.04))
    ep = ((.190, .060, .385), 70, 2); swell(h, *ep, .046, .30, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .050, .042, .034, -17, "#6b4527", C, "#3b332d", (.80, .85), .010, face=.32)
    cutl = [B.lay("mouth", hF, side(), [(1.0, -.205), (.93, -.206), (.80, -.196), (.68, -.176), (.60, -.190)], [.012, .014, .015, .014, .010], [.0, -.004, -.004, -.004, .002], "#5d5047", .008, mode="sub", **m_), B.lay("nostril", hF, look((.10, -.03, .92), 58, 10), [(-.040, .010), (-.005, .026), (.034, .004), (.030, -.026)], [.015, .022, .020, .012], [.004, -.006, -.006, .004], "#4a3f38", .008, mode="sub", **m_)]
    ck = look((.19, .07, .385), 72, 2); HF = lambda n, v, pts, w, d: B.groove(n, hF, v, pts, [w*.6, *[w]*(len(pts)-2), w*.6], D, d, blend=.012, **m_)
    cutl += [HF("under_eye", ck, [(-.095, -.030), (-.040, -.078), (.035, -.078), (.095, -.030)], .012, .013), HF("under_eye2", ck, [(-.080, -.095), (.0, -.130), (.085, -.092)], .011, .010), HF("nose_fold", side(), [(.715, .060), (.690, -.010), (.705, -.080)], .012, .010), HF("nose_fold2", side(), [(.640, .050), (.620, -.010), (.630, -.070)], .011, .009)]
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
    for sg in (1, -1):
        k = .012*sg; fold(f"behind_shoulder{sg}", bw, [(zt(.22+k), sg*8), (zt(.18), sg*28), (zt(.15+k), sg*56), (zt(.17), sg*90), (zt(.13), sg*122)], .026, .044, (-.034, 0), .42)
        fold(f"collar{sg}", bw, [(zt(.72-k), sg*4), (zt(.68), sg*30), (zt(.665), sg*68), (zt(.70), sg*102)], .022, .038, (-.030, 0), .45); fold(f"collar_b{sg}", bw, [(zt(.84), sg*10), (zt(.81+k), sg*40), (zt(.80), sg*74), (zt(.83), sg*110)], .015, .026)
    for sg in (1, -1):
        v = side(sg); j = .02*sg
        fold(f"hip{sg}", v, [(-.40+j, 1.46), (-.45, 1.24), (-.47+j, 1.00), (-.42, .78)], .025, .046, (-.060, 0)); fold(f"thigh{sg}", v, [(-.56, .80+j), (-.74, .80), (-.94, .86), (-1.10, .97)], .017, .028); fold(f"arm{sg}", v, [(.30, .79), (.44, .745-j), (.60, .745), (.76, .81)], .018, .030); fold(f"tail_fold{sg}", back, [(sg*.115, 1.28), (sg*.155, 1.08), (sg*.140, .88)], .016, .022)
        for i, z in enumerate((.02, -.10, -.22, -.33)): deep.append(B.groove(f"rib{sg}{i}", F, v, [(z+j, 1.17-.02*i), (z-.035, 1.00), (z-.02, .82)], [.024, .034, .020], C, .017, blend=.05))
        q = "l" if sg > 0 else "r"
        for p, ys in (("f"+q, (.52, .40, .27)), ("h"+q, (.52, .40, .27))):
            lw = wrap([x[:3] for x in J[p][1:]], up=(0, 0, 1)); T_, Bt = J[p][1][1], J[p][-1][1]
            for i, y in enumerate(ys): t = (T_-y)/(T_-Bt); w = 88+14*(-1)**i; deep.append(vale(f"ring_{p}{i}", F, lw, [(t-.03, sg*16-w), (t+.012*(-1)**i, sg*16-w*.4), (t+.015, sg*16+w*.4), (t-.03, sg*16+w)], [.013, .019, .019, .013], .014, tone(C, D, .55), .030))
    Ls = [("Meat", inflate(core, -.07, MEAT), .6), ("Skin_grey", [grp("skin", [*coat, *lips, *tail, H("Head", [*ec, ear(1, ear_turn(ro, (.42, 1, -.10), (.55, .12, 1))), ear(-1, ear_turn(ro, (-.50, 1, -.22), (-.75, .10, .7)))], blend=.012), *deep, H("Cuts", solid(cutl), mode="sub", blend=.006)])], .85), ("Horn_horns", [H("Horns", horns), *nails], .5), ("Hair_tail", tuft, .8), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("rhino", "c02", "White rhinoceros standing, its long head carried low and a little turned. Mass: deep barrel with a hump over the shoulders, pillar legs with elbow, knee, stifle and hock on round feet of three toes; long head with a dished brow, deep jowl and a wide square lip. Cut: deep folds that divide the hide into plates (collar, behind the shoulder, before the hip, over arm and thigh), each with the rolled edge of the plate beside it; faint ribs, rings round the legs, folds of the eye, mouth, nostrils, lids. Added: two horns with growth rings, tube ears, broad nails, tail with a tuft. Mirror: face; ears, legs and folds differ.",
        "rhino", ["rhinoceros"], ["forest"], Ls, {"Meat": "meat", "Skin_grey": FUR("skin"), "Horn_horns": "horn", "Hair_tail": "hair", "Obsidian_eyes": "obsidian"}, floor=("Skin_grey", "Horn_horns"))
    head_spot(AN+"rhino", "c02", V(at)+rot(ro)@(V(0, .195, .24)*ln), .45*ln, 1, facing(ro))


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
           box("block", [0, -.045, .795], [.640, .360, .440], C, round=.95, blend=.10), ball("pad", [.165, -.020, .840], [.330, .350, .360], C, blend=.07, **m_), ball("lip_side", [.230, -.150, .740], [.190, .260, .400], C, blend=.06, **m_), ball("nose_rise", [.105, .120, .880], [.170, .130, .180], C, blend=.05, **m_),
           ball("eye_rise", [.190, .245, .180], [.200, .200, .250], C, blend=.07, **m_), ball("ear_root", [.215, .245, -.050], [.150, .150, .150], C, blend=.06, **m_))
    jaw = [ball("jaw", [0, -.255, .640], [.500, .200, .560], P_), ball("jaw_front", [0, -.262, .800], [.480, .165, .300], P_, blend=.05), ball("jaw_side", [.150, -.232, .560], [.230, .165, .380], P_, blend=.06, **m_)]
    ep = ((.205, .275, .200), 62, 14); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .054, .040, .036, -4, "#6d4326", P_, "#7a4a46", (.72, .82), .012, face=.36)
    JF = B.Hide([*mass, *jaw]); LC = "#7b4d4d"
    def two(n, F_, v, pts, w, d, c, b=.010): return B.groove(n, F_, v, pts, [w*.6, *[w]*(len(pts)-2), w*.6], c, d, blend=b, **m_)
    WF = B.Hide([*core, *neck, *flat(mass, at, ro, ln)]); WF.sh[len(core)+len(neck)]["blend"] = .15; world = []
    def FC(n, p, az, el, pts, w, d, c, b=.010):
        for sg in (1, -1): world.append(B.groove(f"{n}{sg}", WF, inside(at, ro, ln, look((sg*p[0], p[1], p[2]), sg*az, el)), [(sg*x, y) for x, y in pts], [ln*w*x for x in (.6, *[1]*(len(pts)-2), .6)], c, ln*d, blend=ln*b))
        return None
    cutl = [B.lay("nostril", hF, look((.105, .13, .90), 28, 40), [(-.034, .022), (-.004, .012), (.026, -.018)], [.018, .026, .016], [.004, -.008, .004], "#5c4349", .010, mode="sub", **m_), FC("eye_fold", ep[0], 62, 14, [(-.105, -.030), (-.045, -.092), (.045, -.092), (.110, -.030)], .015, .016, PD, .015), FC("eye_fold2", ep[0], 62, 14, [(-.090, -.115), (.0, -.150), (.095, -.115)], .013, .012, PD, .015), FC("cheek_fold", (.25, -.05, .38), 78, 0, [(-.05, .10), (.0, .02), (.005, -.07)], .014, .012, D, .018), FC("mouth_corner", (.25, -.15, .42), 80, 0, [(-.10, -.08), (-.03, -.075), (.035, -.035), (.060, .015)], .012, .017, LC, .012)]
    cutl = [x for x in cutl if x]
    teeth = [spl("tusk", [(.190, -.260, .885, .034), (.205, -.195, .925, .030), (.208, -.140, .925, .015)], IV, **m_), *[spl(f"incisor{i}", [(x, -.250, .950, .022), (x, -.205, .985, .018)], IV, **m_) for i, x in enumerate((.050,))]]
    ear = lambda sg, r_: grp("ear", [spl("shell", [(0, -.03, 0, .040), (0, .045, 0, .062), (0, .110, -.004, .055), (0, .160, 0, .022)], C), spl("cup", [(0, .020, .048, .020), (0, .060, .050, .044), (0, .115, .042, .034), (0, .150, .024, .012)], P_, .006, mode="sub")], at=[sg*.225, .300, -.060], rotate=r_, blend=.025)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .15; tail = [spl("tail", [(0, 1.020, -1.330, .075), (0, .900, -1.420, .060), (0, .760, -1.440, .048), (0, .680, -1.435, .022)], C, .06)]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); lips, deep = [], []; bw = wrap([(0, .92, 1.10), (0, .92, .60), (0, .90, -.10), (0, .90, -1.05)]); zt = lambda z: (1.10-z)/2.15
    def fold(n, v, pts, w, d, by=(0, 0), lip=.45, c=PD): a, b = crease(n, F, v, pts, w, d, C, c, lip, by); lips.extend(a); deep.extend(b)
    fold("neck1", bw, [(zt(.80), -106), (zt(.78), -72), (zt(.80), -32), (zt(.81), 0), (zt(.80), 32), (zt(.77), 72), (zt(.80), 106)], .020, .036, (-.028, 0)); fold("neck2", bw, [(zt(.63), -104), (zt(.62), -70), (zt(.64), -32), (zt(.65), 0), (zt(.64), 32), (zt(.61), 70), (zt(.63), 104)], .018, .032, (-.026, 0)); fold("neck3", bw, [(zt(.49), -86), (zt(.50), -50), (zt(.51), -16), (zt(.51), 16), (zt(.50), 50), (zt(.48), 86)], .014, .022)
    for sg in (1, -1):
        v = side(sg); j = .02*sg; q = "l" if sg > 0 else "r"
        fold(f"arm{sg}", v, [(.22, .63+j), (.35, .575), (.50, .57), (.64, .63)], .017, .028); fold(f"thigh{sg}", v, [(-.54, .61), (-.70, .57+j), (-.90, .60), (-1.05, .69)], .017, .026); fold(f"flank{sg}", v, [(-.46+j, 1.12), (-.52, .92), (-.51, .70)], .020, .032, (-.05, 0))
        for p in ("f"+q, "h"+q):
            lw = wrap([x[:3] for x in J[p][1:]], up=(0, 0, 1)); T_, Bt = J[p][1][1], J[p][-1][1]
            for i, y in enumerate((.36, .265, .19)): t = (T_-y)/(T_-Bt); w = 95+12*(-1)**i; deep.append(vale(f"ring_{p}{i}", F, lw, [(t-.03, sg*10-w), (t+.012*(-1)**i, sg*10-w*.4), (t+.012, sg*10+w*.4), (t-.03, sg*10+w)], [.012, .017, .017, .012], .013, tone(C, PD, .8), .022))
    pink = [patches("belly", [*core, *neck], [spl("under", [(0, .52, .98, .25), (0, .36, .62, .29), (0, .27, .20, .32), (0, .26, -.30, .335), (0, .32, -.75, .30), (0, .42, -1.02, .20)], P_), ball("throat", [0, .62, 1.12], [.62, .46, .50], P_), *[ball(f"edge{i}", [sg*x, y, z], [.34, .26, l], P_) for sg in (1, -1) for i, (x, y, z, l) in enumerate(((.34, .44, .16, .42), (.36, .44, -.24, .40), (.35, .45, -.60, .36)))]], P_, .007, blend=.12)]
    Ls = [("Meat", inflate(core, -.08, MEAT), .6), ("Skin_grey_purple", [grp("skin", [*coat, *lips, *tail, H("Head", [ear(1, ear_turn(ro, (.62, 1, -.15), (.50, .05, 1))), ear(-1, ear_turn(ro, (-.55, 1, -.35), (-.65, .10, .8)))], blend=.012), *deep, *world, H("Cuts", solid(cutl), mode="sub", blend=.006)])], .7), ("Skin_pink", [*pink, H("Jaw", jaw), H("Lids", ec)], .7), ("Ivory_teeth", [H("Teeth", teeth), *nails], .4), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("hippo", "c02", "Hippopotamus standing on short legs, its enormous head low and a little turned, mouth closed. Mass: one long barrel that hangs close to the ground, thick neck without a waist, pillar legs on feet of four toes; head with a narrow bridge between a broad skull and a swollen square muzzle, eyes, ears and nostrils raised on top. Cut: pink folds round the neck, over the legs and under the eyes, slit nostrils, ear cups, lids. Added: pink lower jaw, belly, lids and ear insides, the tips of two tusks and two teeth between the lips, nails, short flat tail. Mirror: face; ears, legs and folds differ.",
        "hippo", ["hippopotamus"], ["forest"], Ls, {"Meat": "meat", "Skin_grey_purple": FUR("skin"), "Skin_pink": FUR("skin"), "Ivory_teeth": "ivory", "Obsidian_eyes": "obsidian"}, floor=("Skin_grey_purple", "Ivory_teeth"))
    head_spot(AN+"hippo", "c02", V(at)+rot(ro)@(V(0, .345, .02)*ln), .60*ln, 1, facing(ro))


# ================================================================ gorilla
def gorilla():
    C, C2, SV, SK, SD, SH, SB = "#5a5a61", "#65656c", "#b4b5b8", "#7a706c", "#5a514e", "#958a85", "#6a6463"
    core = [spl("trunk", [(0, .590, -.440, .205), (0, .680, -.270, .275), (0, .830, -.020, .305), (0, .975, .150, .265)], C), ball("belly", [0, .640, -.080], [.60, .50, .62], C, blend=.10)]
    rest = [spl("shoulders", [(0, 1.110, .110, .180), (.170, 1.095, .135, .175), (.300, 1.010, .165, .165)], C, .10, **m_), spl("nape", [(0, 1.080, .020, .190), (0, 1.200, .160, .175), (.006, 1.270, .270, .150)], C, .10), ball("pec", [.120, .960, .330], [.300, .270, .200], C, blend=.07, **m_), ball("rump", [.130, .560, -.440], [.300, .340, .300], C, blend=.08, **m_)]
    limbs, skin = [], []; J = {}
    for q, sg, dz in (("L", 1, .055), ("R", -1, -.060)):
        s_, e, w = V(sg*.340, .985, .165), V(sg*.475, .600, .150+dz*.4), V(sg*.400, .205, .360+dz); J["arm"+q] = (s_, e, w)
        limbs += [ball("deltoid"+q, R(s_+V(sg*.030, -.045, 0)), [.300, .400, .340], C, blend=.08, rotate=[0, 0, sg*14]), spl("upper"+q, [(*s_, .135), (*(s_+(e-s_)*.55), .128), (*e, .108)], C, .07), spl("fore"+q, [(*e, .108), (*(e+(w-e)*.30+V(sg*.010, 0, -.010)), .122), (*(e+(w-e)*.68), .098), (*w, .072)], C, .05)]
        h, k, a = V(sg*.170, .560, -.400), V(sg*.330, .400, -.120-dz*.6), V(sg*.270, .120, -.350-dz); J["leg"+q] = (h, k, a)
        limbs += [B.muscle("thigh"+q, h, k, .230, .310, C, .08, long=1.35), spl("shin"+q, [(*k, .110), (*(k+(a-k)*.4), .100), (*a, .068)], C, .06), ball("knee"+q, R(k), [.20, .22, .20], C, blend=.05)]
        # hand: the weight on the middle joints of four curled fingers
        o = V(w[0], 0, w[2]+.018); yaw = rot((0, sg*-9, 0)); G = lambda x, y, z: R(o+yaw@V(x, y, z)); hd = [spl("wrist", [(*G(0, .215, -.015), .058), (*G(0, .165, .004), .066)], SK), ball("back", G(0, .128, .012), [.176, .120, .108], SK, blend=.03)]
        for i, (x, l) in enumerate(((-.062, .92), (-.021, 1.05), (.021, 1.04), (.062, .90))): hd.append(spl(f"finger{i}", [(*G(x, .128, .036), .030), (*G(x*1.04, .092, .064+.022*l), .0275), (*G(x*1.06, .033, .072+.026*l), .0285), (*G(x*1.02, .027, .022), .0255), (*G(x, .050, -.004), .020)], SK, .007))
        hd.append(spl("thumb", [(*G(-sg*.072, .150, .006), .030), (*G(-sg*.106, .110, .030), .026), (*G(-sg*.106, .066, .052), .019)], SK, .012)); skin.append(grp("hand"+q, hd))
        # foot: flat, the big toe stands apart
        o = V(a[0], 0, a[2]); yw = rot((0, sg*22, 0)); G = lambda x, y, z: R(o+yw@V(x, y, z)); ft = [spl("sole", [(*G(0, .052, -.050), .052), (*G(0, .056, .060), .056), (*G(0, .048, .150), .056)], SK), spl("ankle", [(*G(0, .150, -.005), .064), (*G(0, .080, -.010), .060)], SK, .03)]
        for i, (x, l) in enumerate(((-.022, .245), (.010, .250), (.040, .236), (.066, .212))): x *= sg; ft.append(spl(f"toe{i}", [(*G(x*.9, .052, .140), .027), (*G(x*1.05, .050, l-.030), .024), (*G(x*1.1, .026, l), .021)], SK, .010))
        ft.append(spl("big_toe", [(*G(-sg*.040, .050, .060), .034), (*G(-sg*.092, .042, .130), .030), (*G(-sg*.108, .030, .186), .028)], SK, .016)); skin.append(grp("foot"+q, ft))
    # head: a high crested hood of fur round a bare face
    at, ro, ln = (.010, 1.205, .375), (7, 12, -2), .385; h = B.Head(C)
    h.mass(ball("cranium", [0, .120, -.080], [.780, .780, .900], C), ball("crest", [0, .380, -.130], [.560, .560, .800], C, blend=.12), spl("ridge", [(0, .510, .020, .130), (0, .570, -.150, .150), (0, .470, -.400, .160)], C, .10), ball("temple", [.240, .000, .040], [.360, .640, .480], C, blend=.10, **m_), ball("beard", [0, -.300, .080], [.560, .420, .460], C, blend=.10))
    skull = list(h.coat)
    face = [ball("face", [0, -.040, .215], [.590, .640, .480], SK), spl("brow", [(0, .160, .410, .070), (.110, .182, .405, .082), (.210, .155, .345, .074), (.275, .080, .255, .050)], SK, .05, **m_), ball("cheek", [.150, -.130, .330], [.250, .260, .220], SK, blend=.06, **m_), ball("muzzle", [0, -.260, .350], [.470, .340, .420], SK, blend=.08), ball("chin", [0, -.405, .320], [.270, .160, .260], SK, blend=.05), spl("bridge", [(0, .110, .420, .046), (0, .010, .465, .050), (0, -.070, .520, .056)], SK, .045),
            ball("socket", [.128, .040, .500], [.190, .130, .170], SK, mode="sub", blend=.06, **m_)]
    FF = B.Hide(face); ec, ey = eye_pair(FF, (.128, .040, .38), 12, 0, .066, .045, .038, 2, "#8a5327", SD, "#2a201d", (.68, .74), .012, face=.55)
    mk = [spl("nose_wing", [(.022, -.052, .520, .034), (.082, -.056, .510, .040), (.112, -.118, .490, .038), (.074, -.172, .508, .032)], SK, .022, **m_), spl("septum", [(0, -.070, .545, .036), (0, -.140, .550, .028), (0, -.185, .540, .024)], SK, .018)]
    NF = B.Hide(face+mk); mk += [B.lay("nostril", NF, front, [(.036, -.104), (.064, -.104), (.080, -.126)], [.018, .024, .018], [.0, -.004, .0], "#2e2624", .006, mode="sub", **m_), B.lay("upper_lip", NF, front, [(0, -.292), (.080, -.288), (.150, -.282)], [.026, .025, .014], -.008, SH, .020, **m_), B.lay("lower_lip", NF, front, [(0, -.352), (.070, -.346), (.135, -.324)], [.028, .026, .014], -.008, SH, .020, **m_)]
    FL = B.Hide(face+mk); mk.append(B.groove("mouth", FL, front, [(-.195, -.282), (-.140, -.312), (-.065, -.321), (0, -.320), (.065, -.321), (.140, -.312), (.195, -.282)], [.010, .013, .015, .015, .015, .013, .010], "#352b28", .016))
    mk += [B.groove(f"face_fold{i}", FF, front, p, [w*.6, w, w*.6], SD, w*.7, blend=.02, **m_) for i, (p, w) in enumerate((([(.125, -.060), (.175, -.150), (.215, -.235)], .017), ([(.060, -.010), (.120, -.055), (.200, -.070)], .012), ([(.030, .245), (.110, .262), (.200, .235)], .012), ([(.028, .160), (.030, .120), (.026, .085)], .011)))]
    ears = [grp("ear", [ball("shell", [0, 0, 0], [.090, .220, .165], SK), ball("bowl", [.034, .008, .016], [.055, .135, .095], SD, mode="sub", blend=.012)], at=[.428, .030, -.020], rotate=[0, -32, -10], **m_)]
    H = head_group(at, ro, ln); sk = flat(skull, at, ro, ln); sk[0]["blend"] = .07; hF = B.Hide(skull); coat = [*core, *rest, *limbs, *sk]; F = B.Hide(coat); tf = []
    hood = [{**x, **m_} for x in soft("cheek_lock", hF, look((.25, -.05, .05), 62, 0), [(.10, .14, .07, -.26), (.11, -.10, .05, -.25), (.02, .06, .04, -.28), (.03, -.20, .06, -.24)], .085, C, .25, .8)]
    chest = [patches("chest", [x for x in [*core, *rest] if x["name"] in ("trunk", "belly", "shoulders", "pec", "nape")], [ball("pecs", [.085, .950, .420], [.230, .230, .300], SB, **m_), ball("mid", [0, .850, .400], [.200, .320, .300], SB), ball("throat", [0, 1.06, .400], [.24, .20, .30], SB)], SB, .002, blend=.10)]
    tf += relief(F, front, [([(.05, .835), (.11, .825), (.18, .855)], .018, .010), ([(-.05, .835), (-.11, .825), (-.18, .855)], .018, .010)], C, "chest_fold")
    # silver saddle: across the back and over the flanks, its border in long locks
    fur = [*core, *[x for x in rest if x["name"] != "pec"], *[x for x in limbs if x["name"][:5] == "thigh"]]; bt = wrap([(0, .86, .20), (0, .80, 0), (0, .70, -.25), (0, .58, -.50)]); bF = B.Hide([*core, *rest]); g = np.random.default_rng(4); fringe = []
    for sg in (1, -1):
        for i, (t, a) in enumerate(((.10, 34), (.14, 58), (.22, 80), (.33, 96), (.45, 104), (.57, 108), (.70, 112), (.82, 116))):
            q = g.uniform(.85, 1.15); fringe.append(B.lay(f"lock{sg}{i}", bF, bt, [(t+.030, sg*(a-30)), (t+.015, sg*(a-8)), (t-.02*q, sg*(a+13*q))], [.052, .044, .013], [0, 0, 0], SV))
    mantle = [B.lay(f"mantle{i}", bF, bt, [(max(0, t-.06), a*.97), (t+.06, a), (t+l+.13, a*1.03)], [.090, .058, .012], [0, 0, 0], SV, mode="sub") for i, (a, t, l) in enumerate(((-84, .10, .13), (-63, .12, .17), (-42, .14, .13), (-21, .15, .19), (0, .16, .13), (20, .15, .20), (41, .14, .13), (62, .12, .17), (83, .10, .12)))]
    mantle.insert(0, spl("cape", [(-.32, .97, .00, .105), (-.17, 1.14, -.05, .125), (0, 1.21, -.09, .130), (.17, 1.14, -.05, .125), (.32, .97, .00, .105)], SV, mode="sub"))
    spots = [spl("back", [(0, 1.09, -.27, .170), (0, 1.02, -.38, .200), (0, .82, -.54, .200)], SV), spl("flank", [(.15, .94, -.17, .18), (.17, .86, -.30, .19), (.16, .68, -.52, .17)], SV, **m_), *fringe, *mantle]; MID = tone(C, SV, .48)      # a half-grey rim under it, so that the edge is soft
    silver = [patches("saddle_rim", fur, inflate(spots, .026, MID), MID, .0035, blend=.022), patches("saddle", fur, spots, SV, .007, blend=.022)]
    for sg, q in ((1, "L"), (-1, "R")):
        s_, e, w = J["arm"+q]; aw = wrap([s_, s_+(e-s_)*.5, e, e+(w-e)*.5, w], up=(0, 0, 1))
        tf += soft("arm"+q, F, aw, [(t, sg*a, dt, sg*da) for t, a, dt, da in ((.26, 160, .24, 6), (.36, 100, .24, 8), (.46, 200, .22, 0), (.52, 140, .24, 4), (.62, 75, .24, 6), (.68, 180, .22, 0), (.72, 120, .20, 4))], .068, C, .22, .9)
        tf += soft("thigh"+q, F, side(sg), [(-.30, .58, .06, -.17), (-.42, .52, .05, -.17), (-.18, .50, .03, -.17)], .062, C, .22, .9)
    fl = box("ground", [0, -2, 0], [9, 4, 9], SK, mode="sub")
    Ls = [("Meat", inflate(core, -.050, MEAT), .6), ("Fur_black", [grp("coat", [*coat, *tf, H("Hood", hood, blend=.012)])], .85), ("Skin_face_hands", [H("Face", [*face, *mk, *ec, *ears]), grp("limbs", [*skin, fl]), grp("breast", chest)], .55), ("Fur_silver_back", silver, .85), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out("gorilla", "c02", "Silverback gorilla on all fours, its weight on the knuckles, calm. Mass: sloping trunk from high shoulders to a low rump, huge arms from joint to joint, short bent legs on flat feet; hood of fur with a high crest, heavy brow over deep-set eyes, wide nose, broad lips. Bare skin is a layer of its own: face, ears, breast, hands with four curled fingers and a thumb, feet with the big toe apart. Cut: lids, nostrils, mouth, ear bowls, folds of the face. Added: long tufts down the arms, silver saddle whose border ends in locks. Mirror: head; arms and legs stand unlike.",
        "gorilla", ["ape"], ["forest"], Ls, {"Meat": "meat", "Fur_black": FUR(), "Skin_face_hands": "skin", "Fur_silver_back": FUR(), "Obsidian_eyes": "obsidian"})
    head_spot(AN+"gorilla", "c02", V(at)+rot(ro)@(V(0, .270, .0)*ln), .74*ln, 1, facing(ro))


# ================================================================ panda
def grip(n, p, d, palm, r, c, w=.024, k=4, step=.031, span=(-35, 200)):
    """Paw closed round a stem of radius r: k short toes along the stem's direction d at p, from the palm's side over the front."""
    d = unit(V(d)); a = unit(V(palm)-d*(V(palm)@d)); b = np.cross(d, a); out_ = [ball(n+"_palm", R(V(p)+a*(r+.034)), [.125, .125, .105], c)]
    for i in range(k):
        o = V(p)+d*step*(i-(k-1)/2); T_ = np.radians(np.linspace(*span, 4)); out_.append(spl(f"{n}_toe{i}", [(*(o+(a*math.cos(t)+b*math.sin(t))*(r+w*.72)), w*q) for t, q in zip(T_, (1.1, 1.05, 1, .82))], c, .010))
    return out_
def panda():
    W, W2, K, K2, PD, NO, BG, LF = "#f2ece0", "#e6decf", "#434147", "#504e55", "#8c756d", "#29262a", "#86a548", "#6c9a3f"
    core = [spl("trunk", [(0, .190, -.110, .200), (0, .300, -.110, .262), (0, .470, -.080, .235), (0, .610, -.040, .185)], W), ball("belly", [0, .290, .040], [.540, .480, .440], W, blend=.09), ball("seat", [.130, .130, -.100], [.300, .260, .340], W, blend=.06, **m_)]
    neck = [spl("neck", [(0, .600, -.030, .180), (0, .720, .000, .165)], W, .07)]; tail = [ball("tail", [0, .115, -.345], [.120, .110, .110], W, blend=.03)]
    # stem of bamboo through both paws, up to the mouth
    s0, s1 = V(-.300, .275, .330), V(.205, .640, .345); sd = unit(s1-s0); at_ = lambda t: s0+(s1-s0)*t
    pl, pr = at_(.76), at_(.27); arms = []
    for q, sg, s_, e, w in (("L", 1, V(.185, .585, -.020), V(.345, .395, .120), pl+V(.030, -.040, -.050)), ("R", -1, V(-.185, .580, -.020), V(-.352, .345, .090), pr+V(-.030, -.020, -.055))):
        arms += [B.muscle("upper"+q, s_, e, .175, .200, K, .05, long=1.32), spl("fore"+q, [(*e, .084), (*(e+(w-e)*.45), .080), (*w, .062)], K, .045)]
    arms += [{**x, "blend": .025 if i == 0 else x["blend"]} for g_ in (grip("paw_l", pl, sd, (.55, -.55, -.60), .017, K), grip("paw_r", pr, sd, (-.35, -.45, -.80), .017, K)) for i, x in enumerate(g_)]
    legs, pads, claws = [], [], []
    for q, sg, yaw, dx, tip in (("L", 1, 20, .0, -14), ("R", -1, 27, .010, -22)):
        h, k, a = V(sg*.160, .160, -.020), V(sg*(.275+dx), .165, .190), V(sg*(.262+dx), .112, .395); legs += [B.muscle("thigh"+q, h, k, .225, .250, K, .05, long=1.35), spl("shin"+q, [(*k, .108), (*(k+(a-k)*.5), .100), (*a, .088)], K, .05)]
        kids = [ball("sole", [0, .105, .010], [.172, .225, .125], K)]
        for i, x in enumerate((-.062, -.031, 0, .031, .062)): y = .205-.9*x*x*6; kids.append(ball(f"toe{i}", [x, y, .018], [.047, .066, .066], K, blend=.012)); pads.append((q, ball(f"pad{i}", [x*.98, y, .054], [.028, .034, .014], PD))); claws.append((q, spl(f"claw{i}", [(x, y+.026, .026, .0105), (x*1.05, y+.046, .036, .0100)], "#7d6f67")))
        pads.append((q, ball("heel_pad", [0, .062, .068], [.082, .072, .026], PD))); pads.append((q, ball("ball_pad", [0, .134, .072], [.112, .046, .022], PD)))
        pose = dict(at=R([a[0]+sg*.012, .0, a[2]+.068]), rotate=[tip, sg*yaw, 0]); legs.append(grp("foot"+q, kids, blend=.045, **pose))
        J_ = lambda src, n: grp(n+q, [x for z, x in src if z == q], **pose)
        if q == "L": PL, CL = J_(pads, "pads"), J_(claws, "claws")
        else: PR, CR = J_(pads, "pads"), J_(claws, "claws")
    at, ro, ln = (.004, .800, -.055), (5, 9, 4), .425; h = B.Head(W)
    h.mass(ball("cranium", [0, .100, .270], [.880, .760, .780], W), ball("cheek", [.250, -.080, .280], [.480, .560, .520], W, blend=.10, **m_), ball("brow", [.120, .175, .500], [.260, .240, .240], W, blend=.08, **m_), spl("muzzle", [(0, -.075, .500, .200), (0, -.105, .700, .158), (0, -.110, .775, .132)], W, .06), spl("bridge", [(0, .080, .560, .110), (0, -.005, .740, .090)], W, .05), ball("chin", [0, -.235, .660], [.230, .130, .230], W, blend=.04))
    mass = list(h.coat); hF = B.Hide(mass); ep = ((.172, .052, .58), 26, 4)
    spots = [patches("eye_patch", mass, [ball("patch", R(hF.hits([look(*ep)(0, 0)])[0][0]+V(.016, -.022, 0)), [.190, .275, .300], K, rotate=[0, 0, 34], **m_)], K, .012)]; PF = B.Hide(bigger(mass, .012)); ec, ey = eye_pair(PF, *ep, .044, .040, .032, -6, "#5d3a20", K, "#1c191b", (.70, .80), .010, face=.42)
    nose = [ball("pad", [0, -.030, .880], [.155, .100, .095], NO), ball("point", [0, -.064, .882], [.075, .070, .070], NO, blend=.02), ball("nostril", [.046, -.040, .918], [.036, .024, .034], "#0f0d0f", mode="sub", **m_)]
    cutl = [B.groove("philtrum", hF, front, [(0, -.080), (0, -.120), (0, -.165)], [.010, .012, .011], NO, .014), B.groove("mouth", hF, front, [(0, -.165), (.048, -.196), (.110, -.196), (.160, -.165)], [.012, .013, .013, .010], NO, .015, **m_)]
    ear = grp("ears", [ball("shell", [0, .070, 0], [.270, .290, .135], K), ball("cup", [0, .085, .066], [.170, .190, .110], K2, mode="sub", blend=.02)], at=[.325, .385, .200], rotate=[-6, 22, -32], **m_)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05; coat = [*core, *neck, *tail, *sk]; F = B.Hide(coat); tf = []
    cheek = [{**x, **m_} for x in soft("cheek_lock", hF, look((.25, -.05, .28), 66, 0), [(.02, .02, .05, -.24), (-.06, -.10, .05, -.22), (.10, -.10, .02, -.20)], .100, W, .25, .8)]
    tf += relief(F, front, [([(-.17, .235), (-.08, .200), (.04, .198), (.16, .230)], .022, .012)], W, "belly_fold")+relief(F, back, [([(-.15, .30), (0, .275), (.15, .30)], .026, .012)], W, "back_fold")
    # the black yoke: over the shoulders, across breast and back, with a pointed border
    yoke = patches("yoke", [*core, *neck], [spl("band", [(-.26, .515, -.02, .125), (0, .555, -.02, .110), (.26, .515, -.02, .125)], K), spl("front", [(-.22, .500, .10, .090), (0, .545, .14, .070), (.22, .500, .10, .090)], K), spl("rear", [(-.22, .510, -.14, .095), (0, .550, -.22, .085), (.22, .510, -.14, .095)], K), *[ball(f"point{i}", R(p), [.050, .110, .20], K, rotate=[0, 0, r_]) for i, (p, r_) in enumerate((((-.085, .470, .16), 8), ((-.025, .485, .18), -4), ((.040, .480, .18), 6), ((.100, .465, .15), -8), ((-.115, .475, -.27), 6), ((-.040, .488, -.29), -5), ((.034, .478, -.29), 4), ((.105, .478, -.27), -6)))]], K, .007, blend=.02)
    KF = B.Hide(arms); blk = []
    # bamboo: a jointed stem with a tuft of leaves
    bam = [cyl("stem", [0, .300, 0], .0165, .640, BG), cyl("node", [0, .30, 0], .0205, .010, LF, round=.4, repeat=lin(1, 4, 1, 0, .150, 0))]
    for i, (y, a, l, t) in enumerate(((.560, 20, .150, 38), (.590, 140, .160, 46), (.605, 255, .150, 40), (.618, 60, .175, 16), (.610, 320, .130, 62))):
        d = rot((0, a, 0))@V(0, math.cos(math.radians(t)), math.sin(math.radians(t))); o = V(0, y, 0); bam.append(B.muscle(f"leaf{i}", o-d*.012, o+d*l, .025, .044, LF, .002, out=unit(np.cross(np.cross(d, V(0, 1, .01)), d)), long=1.0))
    bamboo = [grp("bamboo", bam, at=R(s0-sd*.02), rotate=euler(basis(sd, (0, .4, 1))))]
    flr = box("ground", [0, -2, 0], [9, 4, 9], K, mode="sub")
    Ls = [("Meat", inflate(core, -.030, MEAT), .6), ("Fur_white", [grp("coat", [*coat, *tf, H("Head", cheek, blend=.008), H("Cuts", solid(cutl), mode="sub", blend=.004)])], .9), ("Fur_black", [grp("limbs", [yoke, *arms, *blk]), grp("legs", legs), H("Head_black", [*spots, *ec, ear])], .9), ("Skin_nose_pads", [H("Nose", nose), PL, PR], .45), ("Horn_claws", [CL, CR], .45), ("Bamboo", bamboo, .6), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out("panda", "c02", "Giant panda sitting upright on its round seat, legs stretched forward with the soles showing, both paws closed round a stem of bamboo that it lifts to its mouth, the big head a little tilted. Mass: pear-shaped trunk and belly, short thick limbs from joint to joint, wide round head with a short muzzle. Black is a layer of its own: limbs, a yoke over shoulders, breast and back with a pointed border, drooping eye patches and round ears. Cut: ear bowls, lids, nostrils, mouth. Added: soft tufts, pads and claws, stub of a tail; the bamboo is loose. Mirror: face; the pose is not.",
        "panda", ["panda bear", "giant panda"], ["forest"], Ls, {"Meat": "meat", "Fur_white": FUR(), "Fur_black": FUR(), "Skin_nose_pads": "skin", "Horn_claws": "horn", "Bamboo": "bamboo", "Obsidian_eyes": "obsidian"}, floor=("Fur_white", "Fur_black", "Skin_nose_pads"))
    part_of("panda", "c02", dict(bamboo=dict(layers=["Bamboo"], joint="loose")))
    head_spot(AN+"panda", "c02", V(at)+rot(ro)@(V(0, .235, .30)*ln), .84*ln, 1, facing(ro))
def part_of(d, c, parts):
    import json
    f = ROOT/AN/d/f"candidates/{c}.json"; j = json.loads(f.read_text(encoding="utf8")); j["tags"]["parts"] = parts; f.write_text(json.dumps(j, indent=1), encoding="utf8")


# ================================================================ polar bear
def polar_bear():
    W, W2, N, HN = "#f0eadb", "#ebe4d3", "#2b2729", "#5a5048"
    core = B.trunk([(.800, .44, .245), (.790, .14, .310), (.800, -.20, .345), (.850, -.54, .335), (.840, -.76, .245)], [(1.000, .46, .130), (1.050, .22, .145), (1.080, -.08, .150), (1.130, -.40, .170), (1.090, -.68, .165), (.930, -.86, .120)], W, [(.600, .34, .170), (.555, .00, .205), (.570, -.36, .200)], W, .10)
    legs, claws = [], []; paw = dict(w=.285, l=.360, h=.120, toes=5, claw=.040, turn=5, horn=HN)
    for n, sg, dz in (("fl", 1, -.080), ("fr", -1, .120)):
        a, b = B.foreleg(n, dict(top=(sg*.130, 1.030, .22), sho=(sg*.235, .770, .47), elb=(sg*.250, .510, .280+dz*.3), wri=(sg*.232, .220, .340+dz), foot=(sg*.238, 0, .400+dz)), .108, W, paw=paw, blend=.075); legs += a; claws += b
        legs.append(spl(n+"_thick", [(sg*.250, .560, .31+dz*.3, .130), (sg*.240, .36, .325+dz*.7, .118), (sg*.234, .20, .345+dz, .108), (sg*.234, .10, .355+dz, .104)], W, .05))
    for n, sg, dz in (("hl", 1, .100), ("hr", -1, -.090)):
        a, b = B.hindleg(n, dict(hip=(sg*.160, 1.010, -.42), but=(sg*.135, .800, -.76), sti=(sg*.275, .510, -.350+dz*.4), hock=(sg*.228, .235, -.680+dz), foot=(sg*.236, 0, -.560+dz)), .112, W, paw={**paw, "w": .262, "l": .345, "claw": .034}, blend=.075); legs += a; claws += b
        legs.append(spl(n+"_thick", [(sg*.262, .52, -.44+dz*.4, .165), (sg*.240, .33, -.56+dz*.8, .126), (sg*.230, .20, -.64+dz, .108), (sg*.230, .10, -.62+dz, .102)], W, .05))
    neck = [spl("neck", [(0, .900, .42, .240), (-.004, .960, .66, .205), (-.014, 1.010, .86, .172), (-.020, 1.030, .96, .155)], W, .10), spl("throat", [(0, .690, .54, .150), (-.004, .800, .74, .130), (-.014, .890, .92, .110)], W, .08)]
    tail = [ball("tail", [0, .850, -.975], [.120, .180, .110], W, blend=.04, rotate=[-14, 0, 0])]
    at, ro, ln = (-.020, 1.030, .860), (11, -17, 2), .500; h = B.Head(W)
    h.mass(ball("cranium", [0, .055, .22], [.560, .470, .640], W), ball("cheek", [.140, -.070, .26], [.320, .400, .460], W, blend=.08, **m_), spl("topline", [(0, .175, .10, .115), (0, .175, .36, .110), (0, .125, .60, .100), (0, .060, .82, .082)], W, .06), spl("muzzle", [(0, -.045, .42, .175), (0, -.058, .66, .138), (0, -.062, .860, .112)], W, .06), ball("brow", [.095, .130, .44], [.170, .130, .240], W, blend=.05, **m_), ball("flew", [.055, -.105, .800], [.150, .150, .270], W, blend=.04, **m_), spl("jaw", [(0, -.150, .34, .110), (0, -.180, .60, .078), (0, -.176, .760, .060)], W, .035))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.128, .092, .490), 44, 8, .054, .046, .038, -6, "#4b2d1a", W, "#2a2322", (.80, .88), .020, face=.36)
    cutl = [B.groove("lip", hF, side(), [(.50, -.118), (.58, -.142), (.70, -.150), (.81, -.142), (.90, -.122)], [.012, .0155, .016, .016, .014], N, .020, **m_), B.groove("lip_front", hF, front, [(0, -.122), (.038, -.140), (.078, -.136)], [.013, .015, .014], N, .018, **m_), B.groove("philtrum", hF, front, [(0, -.055), (0, -.090), (0, -.120)], [.009, .011, .009], N, .014)]
    ear = grp("ear", [ball("shell", [0, .060, 0], [.170, .200, .095], W), ball("cup", [0, .066, .046], [.100, .124, .080], "#b9a99a", mode="sub", blend=.012), ball("root", [0, -.030, 0], [.15, .13, .13], W, blend=.03)], at=[.205, .245, .080], rotate=[-10, 26, -34], blend=.03, **m_)
    nose = [ball("pad", [0, .000, .955], [.150, .115, .110], N), ball("bridge", [0, .030, .925], [.115, .070, .10], N, blend=.02), ball("nostril", [.040, .000, .998], [.040, .034, .048], "#0d0b0c", mode="sub", **m_), box("cleft", [0, -.040, 1.008], [.010, .075, .045], "#0d0b0c", mode="sub")]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .07; coat = [*core, *legs, *neck, *tail, *sk]; F = B.Hide(coat); tf = []
    for sg in (1, -1):
        v = side(sg); j = .02*sg; f, b_ = (-.080, .100) if sg > 0 else (.120, -.090)
        tf += soft(f"skirt{sg}", F, v, [(z+j, y, -.05, -.20) for z, y in ((.17, .52), (.06, .49), (-.05, .48), (-.16, .48), (-.27, .51))], .066, W2, .80)
        tf += soft(f"fore{sg}", F, v, [(z+f*k, y, -.02, -.20) for z, y, k in ((.240, .60, .3), (.255, .46, .6), (.275, .32, .9))], .070, W2, .62)
        tf += soft(f"ham{sg}", F, v, [(z+b_*k, y, dz, dy) for z, y, dz, dy, k in ((-.76, .86, -.05, -.23, 0), (-.70, .68, -.05, -.21, .2), (-.66, .50, -.05, -.18, .6), (-.70, .35, -.03, -.16, .9))], .070, W2, .62)
        tf += soft(f"flank{sg}", F, v, [(.10+j, .84, -.17, -.17), (-.12, .78, -.18, -.16), (-.32-j, .88, -.17, -.19), (.42, .86, -.10, -.22), (-.50, .72, -.10, -.22)], .090, W, .20, .8)
        tf += soft(f"ruff{sg}", F, v, [(.74+j, .90, -.08, -.18), (.60-j, .82, -.09, -.18)], .066, W, .30, .8)
    tf += soft("rump", F, back, [(x, y, x*.15, -.22) for x, y in ((-.15, 1.02), (.15, 1.00), (-.21, .80), (.21, .79))], .080, W, .18, .8)
    tf = [x for x in tf if np.linalg.norm(np.diff(np.array(x["points"])[:, :3], axis=0), axis=1).max() < .16]      # a lock that slipped off its limb
    cheek = [{**x, **m_} for x in soft("cheek_lock", hF, side(), [(.22, -.02, -.16, -.18), (.32, -.12, -.16, -.16)], .080, W, .25, .8)]
    Ls = [("Meat", inflate(core, -.050, MEAT), .6), ("Fur_white", [grp("coat", [*coat, *tf, H("Head", [*ec, ear, *cheek], blend=.010), H("Cuts", solid(cutl), mode="sub", blend=.004)])], .9), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out("polar_bear", "c02", "Polar bear walking slowly, its long neck stretched forward and the narrow head turned aside. Mass: long body that rises from low shoulders to high hips, blended muscles over true joints, thick legs on huge flat paws; long head with a flat brow in one line with the nose, small ears set far back. Cut: ear cups, lids, lips, nostrils. Added: shaggy skirts at the belly and behind the legs, broad soft tufts on neck, flank and rump, black nose, short dark claws. Mirror: head; the legs stride.",
        "polar_bear", ["polar bear", "ice bear", "white bear"], ["mountain"], Ls, {"Meat": "meat", "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, floor=("Fur_white", "Horn_claws"))
    head_spot(AN+"polar_bear", "c02", V(at)+rot(ro)@(V(0, .200, .26)*ln), .56*ln, 1, facing(ro))


# ================================================================ kangaroo
def roo_head(C, W, N, IN, DK, turns, young=0):
    """Head of a kangaroo in its own frame: long narrow muzzle, big eyes, tall leaf ears. young: shorter muzzle, rounder skull. -> masses, dict of parts."""
    y = young; z_ = lambda z: z*(1-.16*y) if z > .4 else z
    mass = [ball("cranium", [0, .080, .22], [.470+.06*y, .480+.05*y, .580], C), spl("topline", [(0, .150, .20, .130), (0, .105, z_(.48), .110), (0, .030, z_(.76), .082), (0, -.005, z_(.90), .072)], C, .06), spl("middle", [(0, -.040, .22, .180), (0, -.060, z_(.50), .130), (0, -.065, z_(.80), .096)], C, .06), ball("jowl", [.095, -.090, .24], [.200, .310, .400], C, blend=.06, **m_), ball("muzzle", [0, -.050, z_(.850)], [.220, .210, .240], C, blend=.05), ball("chin", [0, -.140, z_(.740)], [.140, .100, .260], C, blend=.03), ball("brow", [.120, .130, .400], [.140, .120, .230], C, blend=.05, **m_)]
    F = B.Hide(mass); a = .074+.014*y; ec, ey = eye_pair(F, (.150, .075, .400), 58, 6, a, a*.76, a*.64, -10, "#4a2c18", C, "#241713", (1.0, .84), .020, face=.36)
    nose = [ball("pad", [0, .020, z_(.955)], [.140, .100, .090], N), ball("point", [0, -.018, z_(.960)], [.066, .070, .066], N, blend=.02), ball("nostril", [.042, .008, z_(.955)+.030], [.034, .024, .034], "#120e0d", mode="sub", **m_)]
    cutl = [B.groove("mouth", F, side(), [(z_(.94), -.095), (z_(.86), -.112), (z_(.74), -.104), (z_(.62), -.078)], [.010, .012, .012, .009], DK, .014, **m_), B.groove("philtrum", F, front, [(0, -.045), (0, -.075), (0, -.100)], [.009, .010, .009], DK, .012)]
    pale = [patches("pale_cheek", mass, [spl("cheek", [(.120, -.085, z_(.88), .055), (.130, -.095, z_(.62), .070), (.170, -.130, .36, .090), (.170, -.180, .16, .080)], W, **m_), ball("jaw", [0, -.250, .50], [.42, .26, .96], W), ball("lower_lip", [0, -.185, z_(.86)], [.30, .16, .30], W)], W, .010, blend=.03)]; PF = B.Hide(bigger(mass, .010)); lipc = [B.groove("mouth", PF, side(), [(z_(.94), -.095), (z_(.86), -.112), (z_(.74), -.104), (z_(.62), -.078)], [.012, .014, .014, .011], DK, .018, **m_)]; pale.append(grp("mouth_cut", solid(lipc), mode="sub", blend=.003))
    def ear(sg, r_): return grp("ear", [spl("shell", [(0, -.06, 0, .056), (0, .08, 0, .096), (0, .28, -.014, .108), (0, .46, -.014, .068), (0, .580, 0, .020)], C), spl("cup", [(0, .030, .084, .036), (0, .14, .098, .072), (0, .29, .086, .080), (0, .46, .046, .040), (0, .530, .028, .018)], IN, .010, mode="sub")], at=[sg*.140, .245, .120], rotate=r_, blend=.035)
    return mass, dict(coat=[*ec, ear(1, turns[0]), ear(-1, turns[1])], cuts=solid(cutl), eyes=ey, nose=nose, pale=[grp("pale", pale)])
def kangaroo():
    C, W, N, HN, IN, DK, C2 = "#c98a55", "#f0e0c4", "#3a2b27", "#4a3b34", "#e6bfa0", "#4b342a", "#bb7c49"
    core = [spl("trunk", [(0, .585, -.200, .175), (0, .700, -.120, .190), (0, .860, -.020, .160), (0, 1.010, .055, .130), (0, 1.100, .085, .112)], C), spl("belly", [(0, .610, .000, .130), (0, .760, .070, .120), (0, .930, .110, .095)], C, .07)]
    neck = [spl("neck", [(0, 1.090, .080, .108), (0, 1.220, .125, .080), (.003, 1.340, .150, .070)], C, .05)]
    limbs, claws, hands = [], [], []
    for q, sg, dz in (("L", 1, .030), ("R", -1, -.035)):
        h, k, a = V(sg*.105, .690, -.170), V(sg*.205, .455, .115+dz), V(sg*.165, .135, -.165+dz)
        limbs += [B.muscle("thigh"+q, h, k, .195, .350, C, .06, long=1.38), B.muscle("ham"+q, V(sg*.120, .560, -.260), V(sg*.190, .400, .020+dz), .160, .220, C, .06, long=1.30), ball("knee"+q, R(k), [.140, .160, .150], C, blend=.04), spl("shank"+q, [(*k, .078), (*(k+(a-k)*.35+V(0, 0, -.012)), .066), (*(k+(a-k)*.75), .040), (*a, .036)], C, .04), spl("tendon"+q, [(*(k+(a-k)*.45+V(0, 0, -.050)), .030), (*(k+(a-k)*.80+V(0, 0, -.024)), .020), (*(a+V(0, -.040, -.030)), .032)], C, .025)]
        yw = rot((0, sg*7, 0)); G = lambda x, y, z: R(V(a[0], 0, a[2])+yw@V(sg*x, y, z)); limbs += [spl("foot"+q, [(*G(0, .046, -.035), .040), (*G(0, .056, .080), .036), (*G(0, .045, .230), .036)], C, .03), spl("toe"+q, [(*G(0, .044, .210), .037), (*G(.003, .050, .300), .034), (*G(.004, .030, .372), .029)], C, .02), spl("toe_out"+q, [(*G(.030, .040, .150), .026), (*G(.052, .040, .225), .025), (*G(.060, .026, .280), .021)], C, .014), spl("toe_in"+q, [(*G(-.028, .038, .150), .018), (*G(-.042, .032, .220), .016)], C, .010)]
        claws += [spl("claw"+q, [(*G(.004, .036, .386), .020), (*G(.005, .020, .438), .0105)], HN), spl("claw_out"+q, [(*G(.061, .030, .290), .016), (*G(.064, .016, .328), .0102)], HN)]
        s_, e, w = V(sg*.110, 1.045, .095), V(sg*.200, .880, .070+dz*.4), V(sg*.172, .790, .240+dz*.6); limbs += [B.muscle("upper"+q, s_, e, .078, .095, C, .03, long=1.35), spl("fore"+q, [(*e, .038), (*(e+(w-e)*.35), .038), (*w, .025)], C, .025)]
        t = unit(V(-sg*.05, -.86, .50)); r_ = unit(np.cross(t, V(0, .5, .86))); hands.append(spl("wrist"+q, [(*(w-t*.012), .026), (*(w+t*.030), .031)], DK, .0))
        for i, u in enumerate((-1.5, -.75, 0, .75, 1.5)): b = w+t*.036+r_*u*.013; f = b+t*(.052-.006*abs(u))+r_*u*.006; hands.append(spl(f"finger{q}{i}", [(*b, .0135), (*f, .0115)], DK, .004)); claws.append(spl(f"nail{q}{i}", [(*(f+t*.004), .0105), (*(f+t*.024+V(0, -.004, -.004)), .0100)], HN))
    tl = [(0, .580, -.290, .130), (0, .400, -.420, .108), (.005, .215, -.560, .082), (.020, .095, -.730, .066), (.045, .057, -.920, .053), (.070, .048, -1.080, .042), (.085, .036, -1.210, .020)]; tail = [spl("tail", tl, C, .08)]
    # pouch: a sagging pocket with a thick lip; the joey looks out of it
    PY, PZ = .755, .100; pouch = [ball("pouch", [0, .625, .095], [.300, .330, .330], C, blend=.05)]
    at, ro, ln = (.003, 1.375, .085), (9, 15, -2), .285; mass, hd = roo_head(C, W, N, IN, DK, (ear_turn(ro, (.42, 1, -.12), (.30, .05, 1)), ear_turn(ro, (-.34, 1, -.16), (-.50, .05, 1)))); H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .035
    aj, rj, lj = (.006, .815, .235), (6, -14, 5), .180; jm, jd = roo_head(tone(C, W, .12), W, N, IN, DK, (ear_turn(rj, (.66, 1, .22), (.25, -.15, 1)), ear_turn(rj, (-.72, 1, .20), (-.35, -.15, 1))), 1); HJ = head_group(aj, rj, lj)
    coat = [*core, *neck, *pouch, *limbs, *tail, *sk]; F = B.Hide(coat); fd = []
    under = [x for x in [*core, *neck, *pouch]]
    pale = [patches("front", under, [spl("a", [(0, .470, .28, .110), (0, .640, .30, .135), (0, .860, .22, .115), (0, 1.020, .22, .100), (0, 1.160, .23, .072), (0, 1.310, .26, .052)], W)], W, .005, blend=.02)]
    FP = B.Hide(bigger(under, .005)); mouth = [ball("opening", [0, PY+.020, .195], [.225, .110, .170], DK, mode="sub", blend=.010, rotate=[26, 0, 0])]
    lip = [spl("pouch_lip", [(-.104, PY+.060, .085, .015), (-.112, PY+.006, .180, .017), (-.058, PY-.030, .252, .020), (0, PY-.038, .264, .021), (.058, PY-.030, .252, .020), (.112, PY+.006, .180, .017), (.104, PY+.060, .085, .015)], W, .012)]
    paws = [grp(f"joey_paw{sg}", [spl("paw", [(sg*.058, PY+.030, .215, .015), (sg*.062, PY+.010, .262, .014), (sg*.063, PY-.012, .286, .013)], C2), *[spl(f"finger{i}", [(sg*.063+u, PY-.012, .287, .0102), (sg*.063+u*1.5, PY-.034, .291, .0100)], DK) for i, u in enumerate((-.010, .0, .010))]]) for sg in (1, -1)]
    for sg in (1, -1): fd += relief(F, side(sg), [([(-.060, .800), (.020, .690), (.060, .560), (.040, .430)], .020, .013), ([(.000, 1.120), (-.030, 1.000), (.010, .900)], .018, .009)], C, f"fold{sg}_")
    tf = []
    for sg in (1, -1): tf += soft(f"flank{sg}", F, side(sg), [(-.16, .84, -.05, -.13), (-.24, .72, -.05, -.13), (-.08, .92, -.05, -.13)], .046, C, .20, .9)
    room = [{**x, "size": R(V(x["size"])+.060), "color": MEAT, "blend": 0} for x in mouth]
    Ls = [("Meat", [*inflate(core, -.030, MEAT), *room], .6), ("Fur_tan", [grp("coat", [*coat, H("Head", hd["coat"], blend=.008), H("Cuts", hd["cuts"], mode="sub", blend=.004), *fd, *tf, *mouth]), HJ("Joey", [grp("joey", [*jm, ball("joey_neck", [0, -.24, .12], [.50, .60, .50], C, blend=.08), *jd["coat"], grp("cuts", jd["cuts"], mode="sub", blend=.004)], blend=.008)]), *paws], .85), ("Fur_cream", [grp("front", [*pale, *mouth, *lip]), H("Face", hd["pale"]), HJ("Joey_face", jd["pale"])], .85), ("Skin_nose", [H("Nose", hd["nose"]), HJ("Joey_nose", jd["nose"]), *hands], .5), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", hd["eyes"]), HJ("Joey_eyes", jd["eyes"])], .08)]
    out("kangaroo", "c02", "Red kangaroo standing upright on its long feet and heavy tail, a joey looking out of the pouch. Mass: pear-shaped trunk, haunches as large blended muscles, true knee and heel, feet of one great toe with a smaller one beside it, thin arms with dark five-fingered hands hanging before the breast; narrow head with tall leaf ears turned a little apart. Cut: the pouch's opening, ears, lids, nostrils, mouths, soft folds. Added: cream front, cheeks and pouch lip, joey's head and paws, claws. Mirror: faces; the limbs stand unlike.",
        "kangaroo", ["wallaby", "roo"], ["forest"], Ls, {"Meat": "meat", "Fur_tan": FUR(), "Fur_cream": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, floor=("Fur_tan",))
    head_spot(AN+"kangaroo", "c02", V(at)+rot(ro)@(V(0, .200, .24)*ln), .46*ln, 1, facing(ro))


# ================================================================ walrus
def walrus():
    C, D, FL, IV, BR, NO, NA = "#b98d6f", "#7e5946", "#9a7460", "#f3ead2", "#ecdcb6", "#4a352d", "#d9c3a6"
    core = [spl("body", [(0, .190, -1.300, .130), (0, .270, -1.080, .235), (0, .390, -.720, .375), (0, .520, -.280, .500), (0, .660, .120, .520), (0, .880, .390, .450), (0, 1.110, .500, .355), (0, 1.260, .530, .270)], C), ball("chest", [0, .620, .420], [.900, 1.000, .640], C, blend=.16, rotate=[-10, 0, 0]), ball("belly", [0, .260, -.260], [1.020, .560, 1.300], C, blend=.16)]
    at, ro = (.012, 1.330, .600), (3, 15, -2); M = rot(ro)
    skull = [ball("skull", [0, .040, -.020], [.500, .460, .520], C), ball("brow", [.115, .130, .110], [.210, .150, .230], C, blend=.07, **m_), ball("snout", [0, -.040, .200], [.380, .300, .300], C, blend=.08), ball("pad", [.116, -.085, .330], [.276, .290, .270], C, blend=.022, **m_), ball("pad_side", [.180, -.110, .260], [.210, .260, .240], C, blend=.04, **m_), ball("nose_top", [0, .060, .340], [.200, .130, .190], C, blend=.04), ball("chin", [0, -.230, .170], [.250, .170, .230], C, blend=.05)]
    sk = flat(skull, at, ro, 1); sk[0]["blend"] = .10
    arms, nails = [], []; hands = []
    for sg, tw, dz in ((1, 4, .05), (-1, -8, -.04)):
        E, W_ = V(sg*.610, .330, .400+dz), V(sg*.690, .115, .470+dz); arms += [spl(f"arm{sg}", [(sg*.360, .640, .330, .240), (*E, .170), (*W_, .118)], C, .12)]; kids = []
        for i, (a, l) in enumerate(((-36, .330), (-18, .385), (0, .390), (18, .350), (36, .285))):
            b = math.radians(sg*(44+tw)-sg*a); d = V(math.sin(b), 0, math.cos(b)); o = V(W_[0], 0, W_[2]); p, q = o+d*.02+V(0, .085, 0), o+d*l+V(0, .034, 0); kids.append(B.muscle(f"finger{i}", p, q, .078, .128, FL, .014 if i else 0, out=(0, 1, 0), long=1.10)); nails.append(B.muscle(f"nail{sg}{i}", o+d*(l-.045)+V(0, .068, 0), o+d*(l-.005)+V(0, .054, 0), .016, .030, NA, 0, out=(0, 1, 0), long=1.2))
        hands.append(grp(f"hand{sg}", kids, blend=.045))
    hind = []
    for sg, yw in ((1, 38), (-1, 24)):      # tail flippers, turned outward on the ground
        kids = [spl("foot", [(sg*.080, .170, -1.180, .120), (sg*.130, .105, -1.330, .084)], C)]; o = V(sg*.130, 0, -1.330)
        for i, (a, l) in enumerate(((-40, .330), (-20, .290), (0, .270), (20, .290), (40, .340))):
            b = math.radians(180-sg*yw+a); d = V(math.sin(b), 0, math.cos(b)); kids.append(B.muscle(f"toe{i}", o+d*.02+V(0, .070, 0), o+d*l+V(0, .032, 0), .066, .100, FL, .014, out=(0, 1, 0), long=1.10))
        hind.append(grp(f"hind{sg}", kids, blend=.04))
    body = [*core, *sk, *arms]; F = B.Hide(body); lips, deep = [], []; nx = [(0, .52, -.28), (0, .66, .12), (0, .88, .39), (0, 1.11, .51), (0, 1.30, .57)]; nk = wrap(nx, up=(0, 0, -1)); bw = wrap([(0, .52, .10), (0, .46, -.40), (0, .36, -.80), (0, .24, -1.20)])
    def fold(n, v, pts, w, d, by=(0, 0), lip=.5): a, b = crease(n, F, v, pts, w, d, C, D, lip, by); lips.extend(a); deep.extend(b)
    for i, (t, a, w, d) in enumerate(((.88, 150, .017, .030), (.77, 158, .021, .040), (.655, 150, .020, .036), (.54, 128, .022, .040), (.43, 84, .017, .028))):      # rolls of the neck, open or shallow under the chin
        j = .012*(-1)**i; fold(f"neck{i}", nk, [(t-.045+j, -a), (t-.015, -a*.62), (t+j, -a*.28), (t+.006, 0), (t-j, a*.28), (t-.012, a*.64), (t-.050-j, a*.98)], w, d, (-.040, 0))
    fold("breast", front, [(-.24, .86), (-.10, .80), (.06, .795), (.23, .85)], .018, .030, (0, .050)); fold("breast2", front, [(-.28, .63), (-.10, .565), (.10, .57), (.27, .64)], .017, .026, (0, .050))
    for i, (t, a, w) in enumerate(((.24, 112, .015), (.46, 118, .015), (.66, 108, .013), (.84, 98, .012))): fold(f"back{i}", bw, [(t+.05, -a), (t+.012, -a*.5), (t, 0), (t+.016, a*.5), (t+.055, a)], w, .018)
    for sg in (1, -1):
        v = side(sg); fold(f"arm{sg}", v, [(.12, .56), (.20, .72), (.36, .80), (.50, .74)], .019, .030)
        aw = wrap([(sg*.45, .56, .36), (sg*.61, .33, .40), (sg*.69, .12, .47)], up=(0, 0, 1))
        for i, t in enumerate((.40, .62, .82)): deep.append(vale(f"arm_ring{sg}{i}", F, aw, [(t, sg*-70), (t+.02, sg*-20), (t+.01, sg*40), (t-.02, sg*95)], [.012, .017, .017, .012], .014, tone(C, D, .6), .026))
    # head
    SF = B.Hide(skull); ec, ey = eye_pair(SF, (.158, .095, .140), 44, 8, .040, .035, .030, 0, "#4b2c1a", C, "#33241d", (.88, .90), .012, face=.30); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    cutf = [B.lay("nostril", SF, look((.05, .080, .36), 14, 34), [(-.022, -.006), (.004, .012), (.028, .002)], [.012, .017, .011], [.004, -.004, .004], NO, .006, mode="sub", **m_), B.groove("philtrum", SF, front, [(0, .030), (0, -.060), (0, -.160)], [.010, .014, .012], D, .016, blend=.010), B.groove("eye_fold", SF, look((.158, .095, .14), 44, 8), [(-.060, -.030), (-.020, -.066), (.036, -.062), (.076, -.020)], .011, D, .011, blend=.012, **m_), B.groove("eye_fold2", SF, look((.158, .095, .14), 44, 8), [(-.050, .046), (.0, .066), (.060, .046)], .010, D, .009, blend=.012, **m_), B.lay("mouth", SF, front, [(.0, -.195), (.070, -.215), (.150, -.205)], [.014, .016, .012], [0, -.006, .004], NO, .008, mode="sub", **m_)]
    tusk = [spl("tusk", [(.100, -.110, .330, .040), (.114, -.260, .375, .041), (.120, -.420, .385, .037), (.114, -.570, .365, .029), (.102, -.690, .330, .0130)], IV, **m_)]
    hair = []; g = np.random.default_rng(6); vw = look((.116, -.085, .330), 20, -6); k = 0
    for j, (y, xs) in enumerate(((.072, (-.030, .025, .078)), (.036, (-.062, -.012, .042, .096)), (-.004, (-.074, -.024, .028, .082, .130)), (-.044, (-.066, -.014, .040, .094, .140)), (-.084, (-.050, .004, .060, .112)))):
        P, N = SF.hits([vw(x+.004*(-1)**j, y) for x in xs])
        for p, n in zip(P, N): d = unit(n+V(.10, -.42, .10)); l = .052+.018*g.random()+.10*max(0, p[0]-.17); hair.append(spl(f"bristle{k}", [(*(p-n*.030), .0125), (*(p+d*l*.9), .0095)], BR, **m_)); k += 1
    Ls = [("Meat", inflate(core, -.090, MEAT), .6), ("Skin_brown", [grp("skin", [*body, *lips, *deep, H("Head", ec, blend=.008), H("Cuts", solid(cutf), mode="sub", blend=.008)]), *hands, *hind], .7), ("Ivory_tusks", [H("Tusks", tusk)], .35), ("Hair_bristles", [H("Bristles", [fine("bristles", hair, 8)])], .6), ("Horn_nails", nails, .5), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out("walrus", "c02", "Walrus resting on its belly, the heavy fore part propped on its front flippers, the head raised and a little turned. Mass: one great spindle that rises into a neck as thick as the chest, small head, two swollen whisker pads under a flat nose. Cut: deep folds round neck, breast and back, each with a rolled edge, lids, nostrils, the line between the pads. Added: arms with flat hands of five joined fingers and small nails, tail flippers turned out on the ground, two long tusks, rows of short stiff bristles. Mirror: face; flippers and folds differ.",
        "walrus", ["tusked seal", "walruses"], ["harbour"], Ls, {"Meat": "meat", "Skin_brown": FUR("skin"), "Ivory_tusks": "ivory", "Hair_bristles": "hair", "Horn_nails": "horn", "Obsidian_eyes": "obsidian"}, floor=("Skin_brown",))
    head_spot(AN+"walrus", "c02", V(at)+M@V(0, .165, -.02), .46, 1, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("giraffe", "rhino", "hippo", "gorilla", "panda", "polar_bear", "kangaroo", "walrus")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
