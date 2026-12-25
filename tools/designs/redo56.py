"""REDO 56: poodle, dalmatian, bulldog, pug, chihuahua, coyote, badger, piglet.
Usage: python tools/designs/redo56.py [name ...]   (writes the candidate; no name: all)
Every animal has a body, skull, ears and stance of its own; the small ones are drawn larger inside one group with `size` per layer."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import basis, spl, unit, V, save, T, bigger
from he01 import rot, euler, R, curve
import beasts as B
from he04 import inflate
from animal_kit import patches
from redo07 import flat, flip, soft
from redo18 import eye_pair
from redo30 import head_spot, facing, line
from redo37 import gather, inside
from redo46 import relief, eye_at, swell, head_group
from redo49 import out
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FUR = lambda m="fur": {"material": m, "hollow": True}
FL = ("Fur_white", "Fur_cream", "Fur_tan", "Fur_fawn", "Fur_black", "Fur_sandy", "Fur_grey", "Horn_claws")


def sub(shapes): return [{k: v for k, v in x.items() if k != "mode"} for x in shapes]      # cutters to go inside a `sub` group
def fib(n, a0=0., lo=-1., hi=1.):
    """n directions spread over a ball, from height lo to hi."""
    out = []
    for i in range(n):
        y = lo+(hi-lo)*(i+.5)/n; a = i*2.39996+a0; q = math.sqrt(1-y*y); out.append(V(q*math.sin(a), y, q*math.cos(a)))
    return out
def curly(n, F, dirs, s, r, tones, seed, blend=.35, reps=None):
    """Tight soft curls of wool: from each (point inside, direction) one strand that winds nearly once round itself on the surface F and sinks away.
    s: how wide a curl is, r: how thick; no two are of one size or turn. reps: for each curl how often it stands round the y axis (a round puff)."""
    g = np.random.default_rng(seed); rays, meta = [], []; H0, N0 = F.hits([(o, d, 1) for o, d in dirs])
    for (o, d), p, nn in zip(dirs, H0, N0):
        u = unit(np.cross(nn, V(.3, 1, .2))); w = np.cross(nn, u); a0 = g.uniform(0, 2*math.pi); sg = 1 if g.random() < .5 else -1; q = s*g.uniform(.80, 1.22)
        for t, f in zip((0, .30, .60, .88), (1.05, 1, .86, .40)):
            a = a0+sg*t*2*math.pi*.92; x = p+(u*math.cos(a)*1.12+w*math.sin(a)*.92)*q*f*.62; e = x-o; rays.append((o, unit(e), 1))
        meta.append((r*q/s, tones[int(g.integers(len(tones)))]))
    P, N = F.hits(rays); out_ = []
    for i, (rr, c) in enumerate(meta):
        x = spl(f"{n}{i}", [(*(P[4*i+j]+N[4*i+j]*rr*f), rr*k) for j, (f, k) in enumerate(((-.55, .75), (0, 1.02), (.08, 1), (-.05, .70)))], c, rr*blend)
        out_.append(grp(f"{n}{i}s", [x], repeat={"radial": reps[i], "radius": 0, "axis": "y"}, blend=rr*blend) if reps else x)
    return out_
def strew(F, axis, dmin, n, keep=lambda p, q: True, seed=0, half=True):
    """Rays from a path inside F to n places evenly but not regularly spread over it, at least dmin apart. -> [(o, d)]"""
    g = np.random.default_rng(seed); A_ = curve([(*p[:3], 0) for p in axis], 14)[:, :3]; rays = []
    for _ in range(1400):
        o = A_[int(g.integers(len(A_)))]; d = unit(g.normal(size=3)); d = V(abs(d[0]), d[1], d[2]) if half else d; rays.append((o, d, 1))
    P, N = F.hits(rays); ok = [i for i in range(len(P)) if keep(P[i], N[i])]; got = [ok[0]]; D = np.linalg.norm(P[ok]-P[ok[0]], axis=1)
    while len(got) < n and D.max() > dmin: j = int(D.argmax()); got.append(ok[j]); D = np.minimum(D, np.linalg.norm(P[ok]-P[ok[j]], axis=1))
    return [rays[i][:2] for i in got]
def puff(n, base, rows_, s, r, tones, seed, c=(0, 0, 0)):
    """A round tuft about its own y axis through c: rows (height of the ray, [angles], times round, slope of the ray)."""
    dirs, reps = [], []
    for y, As, m, dy in rows_:
        for a in np.radians(As): dirs.append((V(c[0], c[1]+y, c[2]), unit(V(math.sin(a), dy, math.cos(a))))); reps.append(m)
    return [*base, *curly(n+"_", B.Hide(base), dirs, s, r, tones, seed, reps=reps)]
def limb(legs, q, *names): return [x for x in legs if x["name"][:2] == q and x["name"].split("_")[1] in names]
def nose_(w, h, d, N, at, ro=(0, 0, 0), hole="#090707"):
    """Leathery nose: pad, bridge, comma nostrils that open to the side, a parting."""
    return grp("nose", [ball("pad", [0, 0, 0], [w, h, d], N), ball("bridge", [0, h*.26, -d*.32], [w*.74, h*.62, d*.95], N, blend=w*.10), ball("nostril", [w*.27, h*.02, d*.40], [w*.25, h*.30, d*.5], hole, mode="sub", **m_), spl("slit", [(w*.30, 0, d*.36, .010), (w*.46, h*.10, d*.12, .010)], hole, 0, mode="sub", **m_), box("cleft", [0, -h*.30, d*.46], [w*.055, h*.62, d*.3], hole, mode="sub")], at=list(at), rotate=list(ro))
def mouth(F, side_pts, front_pts, w, c, deep, top=None):
    """Lip line along the side and round the front, with the parting under the nose. -> cutters."""
    k = [B.groove("lip", F, side(), side_pts, [w*.8, *[w]*(len(side_pts)-2), w*.85], c, deep, **m_), B.groove("lip_front", F, front, front_pts, [w*.9, *[w]*(len(front_pts)-2), w*.85], c, deep*.9, **m_)]
    if top: k.append(B.groove("philtrum", F, front, [(0, y) for y in top], [w*.85]*len(top), c, deep*.85))
    return sub(k)


# ================================================================ poodle
def poodle():
    C, WO, N, HN, PK, PK2 = "#ecdfd3", ("#f6f1e6", "#efe8da", "#f9f5ec"), "#231d1c", "#3a312d", "#e88fb0", "#cf6f94"; SZ = .90
    core = B.trunk([(.565, .215, .102), (.548, .12, .116), (.552, 0, .108), (.578, -.12, .094), (.596, -.22, .090), (.596, -.285, .070)], [(.662, .17, .042), (.655, .04, .042), (.652, -.10, .043), (.655, -.21, .046), (.630, -.305, .042)], C, [(.470, .21, .060), (.456, .10, .064), (.492, -.05, .050), (.535, -.18, .042)], C, .042)
    legs, claws, J = gather(C, ((.044, .650, .140), (.064, .505, .238), (.070, .400, .135), (.066, .195, .158), (.066, 0, .176), (.030, -.030)), ((.050, .605, -.190), (.044, .550, -.318), (.078, .405, -.140), (.068, .200, -.350), (.068, 0, -.306), (-.045, .040)), .0315, .0345, dict(w=.076, l=.100, h=.046, claw=.009), dict(w=.074, l=.098, h=.046, claw=.009), HN, .026, .030)
    neck = [spl("neck", [(0, .620, .160, .098), (0, .740, .205, .082), (.004, .855, .232, .074)], C, .045), spl("throat", [(0, .530, .225, .076), (0, .665, .262, .064), (.004, .790, .285, .058)], C, .04)]
    at, ro, ln = (.010, .905, .205), (9, 17, -2), .285; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .22], [.50, .46, .54], C), ball("cheek", [.130, -.055, .25], [.24, .28, .36], C, blend=.06, **m_), ball("brow", [.095, .130, .400], [.17, .12, .18], C, blend=.05, **m_),
           spl("muzzle", [(0, -.030, .38, .122), (0, -.058, .60, .094), (0, -.062, .850, .077)], C, .05), spl("bridge", [(0, .085, .42, .070), (0, .030, .62, .054), (0, .010, .865, .047)], C, .04), ball("flew", [.042, -.090, .765], [.096, .100, .26], C, blend=.03, **m_), spl("jaw", [(0, -.125, .26, .095), (0, -.150, .52, .058), (0, -.140, .775, .043)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ep = (.115, .075, .475), 38, 6; ec, ey = eye_pair(hF, *ep, .064, .054, .043, -3, "#6b4326", C, "#2a1d1a", (.66, .90), .010, face=.38)
    cut = mouth(hF, [(.47, -.090), (.54, -.104), (.65, -.108), (.77, -.106), (.86, -.098)], [(0, -.108), (.035, -.116), (.078, -.108)], .009, "#5b443e", .016, (-.03, -.07, -.108))
    nose = [nose_(.115, .092, .095, N, (0, .000, .925))]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .035; M = rot(ro); W = lambda *p: V(at)+M@(V(p)*ln)
    tp = [(0, .625, -.315, .024), (0, .700, -.360, .020), (0, .790, -.392, .017)]; tail = [spl("tail", tp, C, .02)]
    coat = [*core, *neck, *legs, *sk, *tail]
    # the wool: a mane from the neck to the last rib, topknot, ears, rosettes on the hips, four cuffs and the tail
    c0 = WO[0]; ax = [(0, .57, -.03), (0, .575, .10), (0, .62, .19), (0, .74, .215), (0, .83, .21)]
    mane = [spl("mane", [(0, .575, -.030, .118), (0, .580, .070, .148), (0, .590, .165, .156), (0, .660, .215, .138), (0, .760, .218, .112), (0, .840, .205, .092)], c0), spl("breast", [(0, .490, .080, .106), (0, .490, .190, .116), (0, .570, .275, .096), (0, .665, .290, .084), (0, .745, .288, .072)], c0, .05), ball("sleeve", [.082, .505, .165], [.125, .24, .20], c0, blend=.05, **m_)]
    MH = B.Hide(mane); wool = [grp("mane", [*mane, *[{**x, **m_} for x in curly("mane", MH, strew(MH, ax, .058, 34, lambda p, q: p[0] > .050 and p[1] < .80 and not (q[1] < -.8), 5), .056, .0255, WO, 1)], *curly("mid", MH, strew(MH, ax, .062, 16, lambda p, q: abs(p[0]) < .040 and p[1] < .80 and q[1] > -.5 and q[2] > -.6, 7, False), .054, .0250, WO, 2)])]
    E_ = lambda n, p, d, r_=(0, 0, 0), bl=0: ball(n, R(V(p)*ln), R(V(d)*ln), c0, rotate=list(r_), blend=bl)
    hg = lambda n, k, p=(0, 0, 0), **w: grp(n, k, at=R(W(*p)), rotate=list(ro), **w)
    kp = (0, .375, .150); wool.append(hg("topknot", puff("knot", [ball("dome", [0, 0, 0], R(V(.72, .62, .72)*ln), c0)], ((0, (10,), 3, 2.6), (0, (0, 48), 4, .85), (0, (20, 58), 5, .16), (0, (0, 33), 5, -.42)), .042, .0180, WO, 2), kp))
    ear = [E_("top", (.285, .190, .130), (.29, .40, .34), (0, 0, 20)), E_("flap", (.375, -.130, .150), (.27, .56, .40), (0, 0, 9), .03), E_("end", (.400, -.330, .165), (.27, .30, .38), (0, 0, 0), .03)]; EH = B.Hide(ear)
    wool.append(grp("ears", [hg("ear", [*ear, *curly("ear", EH, strew(EH, [V(p)*ln for p in ((.33, .10, .14), (.375, -.13, .15), (.40, -.33, .165))], .040, 17, lambda p, q: q[0] > -.55, 6, False), .038, .0168, WO, 3)], **m_)]))
    for i, q in enumerate(J):
        f = q[0] == "f"; a = V(J[q]["wri" if f else "hock"]); b = V(J[q]["foot"]); s_ = np.sign(a[0]); c = V(b[0]+s_*.002, .165 if f else .178, (a[2]*.62+b[2]*.38-.006) if f else (a[2]*.70+b[2]*.30-.004))
        base = [ball("cuff", [0, .012, 0], [.122, .165, .122], c0), ball("foot", [0, -.040, 0], [.112, .110, .112], c0, blend=.03)]
        wool.append(grp("cuff_"+q, puff("c", base, ((.030, (0+40*i,), 4, .9), (.012, (45+30*i, 80+30*i), 3, .05), (-.036, (15+50*i, 72+50*i), 3, -.12)), .038, .0168, WO, 10+i), at=R(c), rotate=[0 if f else 9, 0, 0]))
    hip = [ball("rosette", [.082, .600, -.215], [.105, .165, .165], c0)]
    wool.append(grp("hips", [*hip, *curly("hip", B.Hide(hip), [(V(.055, .600+.045*math.cos(a)*f, -.215+.045*math.sin(a)*f), unit(V(1, .55*math.cos(a)*f, .55*math.sin(a)*f))) for a, f in [(0, 0)]+[(2*math.pi*i/6+.3, 1) for i in range(6)]], .038, .0165, WO, 20)], **m_))
    wool.append(grp("pom", puff("pom", [ball("pom", [0, 0, 0], [.165, .180, .165], c0)], ((0, (0,), 3, 2.6), (0, (0, 50), 4, .75), (0, (20, 62), 4, 0), (0, (10, 48), 4, -.80)), .040, .0180, WO, 30), at=[0, .860, -.415], rotate=[-20, 0, 0]))
    # bow: two loops and two ends tied round the front of the topknot
    loop = lambda s: grp(f"loop{s}", [ball("loop", [s*.052, .008, 0], [.098, .066, .040], PK, rotate=[0, s*12, s*14]), ball("hollow", [s*.066, .010, .020], [.052, .034, .034], PK2, mode="sub", rotate=[0, s*12, s*14], blend=.006), B.muscle("end", (s*.012, -.008, .004), (s*.050, -.046, .008), .018, .032, PK, .006)])
    bp, bn = B.Hide([ball("k", R(W(*kp)), R(V(.72, .62, .72)*ln), c0)]).hits([(W(*kp), M@unit(V(.10, .48, 1)), 1)]); bow = [grp("bow", [loop(1), loop(-1), ball("knot", [0, 0, .010], [.036, .040, .034], PK2, blend=0)], at=R(bp[0]+bn[0]*.020), rotate=euler(basis((0, 1, 0), bn[0]*V(1, .55, 1))))]
    # collar is hidden in the wool; the tongue stays in
    Ls = [("Meat", inflate(core, -.018, "#a8443c"), .6), ("Fur_white", [grp("coat", [*coat, H("Lips", cut, mode="sub", blend=.002), H("Head", ec, blend=.004)])], .8), ("Wool", wool, .95), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10), ("Cloth_bow", bow, .7)]
    out("poodle", "c02", "White standard poodle in its show clip, standing proud on straight legs, neck upright, head a little turned. Mass: a slim square body over true joints, shaved smooth at face, loin, legs and feet; long fine muzzle. Added: the wool as rounded masses (mane from neck to last rib, topknot, hanging ears, a rosette on each hip, four cuffs, tail pompom), each covered with tight curls that wind once round themselves, none alike; pink bow with loops and ends at the front of the topknot. Cut: lids, lips, nostrils, loops of the bow. Mirror: face; the wool and legs are not.",
        "poodle", ["dog", "show poodle"], ["home"], Ls, {"Meat": "meat", "Fur_white": FUR(), "Wool": FUR("wool"), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian", "Cloth_bow": "cloth"}, SZ, FL)
    head_spot(AN+"poodle", "c02", W(0, .23, .16), .62*ln, SZ, facing(ro))


# ================================================================ dalmatian
def dog_dalmatian():
    C, K, N, HN = "#eeeae2", "#2b2827", "#1f1b1b", "#4a403a"; g = np.random.default_rng(21); SZ = .795
    core = B.trunk([(.545, .270, .110), (.520, .16, .134), (.528, .02, .126), (.565, -.12, .102), (.592, -.24, .096), (.592, -.325, .074)], [(.672, .19, .042), (.650, .05, .040), (.646, -.10, .041), (.652, -.24, .045), (.615, -.345, .042)], C, [(.425, .250, .062), (.402, .12, .072), (.440, -.02, .056), (.510, -.16, .042)], C, .042)
    legs, claws, J = gather(C, ((.050, .665, .165), (.074, .505, .290), (.080, .390, .172), (.070, .190, .196), (.070, 0, .218), (.050, -.045)), ((.058, .605, -.215), (.050, .545, -.360), (.090, .400, -.165), (.072, .190, -.395), (.072, 0, -.345), (-.070, .055)), .0345, .0385, dict(w=.072, l=.100, h=.046, claw=.008), dict(w=.067, l=.094, h=.044, claw=.008), HN, .028, .032)
    neck = [spl("neck", [(0, .600, .205, .122), (0, .715, .295, .094), (.006, .825, .365, .078)], C, .045), spl("throat", [(0, .500, .290, .088), (0, .625, .352, .070), (.006, .745, .405, .060)], C, .04)]
    at, ro, ln = (.012, .858, .355), (9, 20, -3), .290; h = B.Head(C)
    h.mass(ball("cranium", [0, .070, .25], [.54, .48, .60], C), ball("cheek", [.140, -.065, .27], [.27, .34, .40], C, blend=.07, **m_), ball("brow", [.105, .140, .430], [.19, .13, .20], C, blend=.05, **m_),
           spl("muzzle", [(0, -.035, .42, .148), (0, -.058, .64, .124), (0, -.062, .840, .106)], C, .05), spl("bridge", [(0, .085, .46, .080), (0, .038, .64, .066), (0, .020, .860, .060)], C, .04), ball("flew", [.066, -.120, .735], [.130, .165, .32], C, blend=.03, **m_), spl("jaw", [(0, -.150, .28, .110), (0, -.180, .52, .076), (0, -.176, .745, .056)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.135, .080, .50), 36, 5, .064, .051, .041, -4, "#8a5a30", C, "#211a18", (.62, .88), .010, face=.38)
    cut = mouth(hF, [(.47, -.112), (.55, -.138), (.66, -.148), (.77, -.146), (.86, -.132)], [(0, -.142), (.045, -.154), (.100, -.144)], .010, "#3b2c29", .018, (-.02, -.09, -.142))
    nose = [nose_(.150, .110, .110, N, (0, .008, .925))]
    # ears: they rise at the root, fold over and hang half down
    def ear(s):
        a = [spl("root", [(s*.015, -.02, -.02, .070), (s*.070, .045, .0, .066), (s*.120, .020, .02, .052)], C), ball("flap", [s*.150, -.090, .02], [.080, .310, .270], C, blend=.035, rotate=[-8, s*-6, s*13]), ball("tip", [s*.178, -.220, .060], [.060, .170, .150], C, blend=.05, rotate=[-14, 0, s*10])]
        return a, dict(at=[s*.190, .200, .170], rotate=[0, 0, 0])
    earC, earK = [], []
    for s, sp in ((1, [ball("a", [.17, -.20, .06], [.22, .26, .26], K), ball("b", [.12, .03, .05], [.12, .14, .15], K), ball("c", [.17, -.06, -.08], [.2, .12, .11], K)]), (-1, [ball("a", [-.16, -.12, -.01], [.24, .30, .24], K), ball("b", [-.17, -.27, .09], [.2, .10, .09], K), ball("c", [-.08, .06, -.01], [.12, .10, .10], K)])):
        a, k = ear(s); earC.append(grp(f"ear{s}", a, blend=.03, **k)); earK.append(grp(f"ear_dark{s}", [patches("dark", a, sp, K, .007, blend=0)], **k))
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .038
    tp = [(0, .600, -.350, .036), (0, .555, -.440, .030), (.004, .505, -.530, .025), (.012, .505, -.620, .019), (.022, .560, -.700, .014), (.028, .625, -.735, .0105)]; tail = [spl("tail", tp, C, .025)]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fd = []
    for s in (1, -1): fd += relief(F, side(s), [([(.120, .640), (.080, .560), (.105, .460)], .013, .007), ([(-.115, .585), (-.090, .530), (-.100, .480)], .012, .006), ([(.285, .600), (.275, .530), (.300, .460)], .012, .006)], C, f"fold{s}_")
    done, st = [], []
    def spot(n, v, p, w, l, turn, rise=.0032, F=F, gap=.013, lim=None):
        P, Nn = F.hits([v(*p)]); c3 = P[0]; r = max(w, l)/2
        if abs(F(P)[0]) > .002 or (lim is not None and abs(Nn[0]@V(*lim)) < .35) or any(np.linalg.norm(c3-q) < r+k_+gap for q, k_ in done): return False
        done.append((c3, r)); st.append(B.spot(n, F, v, p, (w, l), K, rise, turn)); return True
    lo_ = lambda z: float(np.interp(z, (-.40, -.20, 0, .15, .30), (.42, .47, .40, .345, .40))); hi_ = lambda z: float(np.interp(z, (-.40, -.24, .0, .19, .28, .40), (.63, .685, .678, .70, .80, .86)))
    for s in (1, -1):
        v = side(s); k = 0
        for size, tries in (((.046, .060), 60), ((.030, .042), 90), ((.017, .026), 90)):
            made = 0
            for _ in range(tries):
                z = g.uniform(-.385, .385); y = g.uniform(lo_(z), hi_(z)); d = g.uniform(*size); q = g.uniform(1.0, 1.45)
                if made < {.046: 6, .030: 13, .017: 10}[size[0]] and spot(f"spot{s}_{k}", v, (z, y), d/q**.5, d*q**.5, g.uniform(-60, 60), lim=(1, 0, 0)): k += 1; made += 1
        q = "l" if s > 0 else "r"
        for a_, b_, leg, items in (("elb", "wri", "f"+q, ((.20, 90, .026), (.42, 30, .022), (.60, 120, .020), (.80, 70, .017), (.97, 0, .015))), ("sti", "hock", "h"+q, ((.10, 80, .032), (.40, 130, .024), (.62, 60, .020), (.86, 100, .017)))):
            a, b = V(J[leg][a_]), V(J[leg][b_]); lw = wrap([a, (a+b)/2, b, b+(b-a)*.3], up=(0, 0, 1))
            for i, (u, an, d) in enumerate(items): spot(f"{leg}{i}", lw, (u*.77, s*(an+g.uniform(-15, 15))), d*.85, d*1.2, g.uniform(-30, 30), .003)
    for i, (x, y, d) in enumerate(((-.040, .600, .032), (.045, .560, .040), (.000, .500, .026), (-.055, .490, .030), (.030, .670, .024), (.050, .455, .020))): spot(f"chest{i}", front, (x, y), d*.85, d*1.2, 20*(-1)**i)
    for i, (x, z, d) in enumerate(((.010, .09, .040), (-.020, -.04, .030), (.022, -.13, .044), (-.012, -.235, .034), (.012, .185, .026), (0, -.305, .024))): spot(f"back{i}", over, (x, z), d*.9, d*1.2, g.uniform(-60, 60))
    st += [B.spot("tail_spot", B.Hide(tail), side(1), (-.45, .550), (.022, .034), K, .003, 60), B.spot("tail_spot2", B.Hide(tail), side(-1), (-.53, .505), (.020, .032), K, .003, 70), B.spot("tail_spot3", B.Hide(tail), over, (.006, -.60), (.018, .030), K, .003, 0)]
    fs = []; done.clear(); dn = done
    for i, (vw, p, d) in enumerate(((side(1), (.40, .240), .075), (side(1), (.62, -.045), .034), (side(1), (.70, -.085), .026), (side(1), (.38, -.050), .062), (side(1), (.24, -.120), .070), (side(-1), (.47, .215), .058), (side(-1), (.58, -.050), .044), (side(-1), (.33, -.080), .072), (side(-1), (.72, -.070), .026), (over, (.02, .38), .070), (over, (-.075, .27), .055), (over, (.085, .22), .050), (over, (.018, .64), .032), (side(1), (.52, -.115), .030), (side(-1), (.45, -.125), .034))): fs.append(B.spot(f"face{i}", hF, vw, p, (d*.9, d*1.15), K, .009, 40*(-1)**i))
    Ls = [("Meat", inflate(core, -.026, "#a8443c"), .6), ("Fur_white", [grp("coat", [*coat, *tail, *fd, H("Lips", cut, mode="sub", blend=.002), H("Head", [*earC, *ec], blend=.004)])], .8), ("Fur_black_spots", [grp("spots", st), H("Face_spots", fs), H("Ear_dark", earK)], .8), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("dog_dalmatian", "c02", "Dalmatian standing in an easy stride like the runner it is, head up and a little turned. Mass: narrow deep chest, tucked belly, long legs over true joints (shoulder blade, elbow, wrist, stifle, hock), arched neck; long head with a flat skull and square muzzle; ears that rise at the root and hang half down. Cut: lids, lips, nostrils, soft valleys between the muscles. Added: black spots of three sizes strewn at random, close to flush, smaller on legs and face, dark patches on the ears; a thin tail in a low curve. Mirror: head shape; spots, ears' marks and legs are not.",
        "dalmatian", ["spotty dog", "spotted dog", "fire dog"], ["home"], Ls, {"Meat": "meat", "Fur_white": FUR(), "Fur_black_spots": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, SZ, FL)
    head_spot(AN+"dog_dalmatian", "c02", V(at)+rot(ro)@(V(0, .215, .30)*ln), .52*ln, SZ, facing(ro))


# ================================================================ bulldog
def legs4(C, fore, hind, t, th, pf, ph, HN, b1, b2):
    """`gather` with paws that may turn: fore = (top, sho, elb, wri, foot, (left, right stride)), hind = (hip, but, sti, hock, foot, stride)."""
    legs, claws, J = [], [], {}
    for q, src, names, f, r, paw, b in (("f", fore, ("top", "sho", "elb", "wri", "foot"), B.foreleg, t, pf, b1), ("h", hind, ("hip", "but", "sti", "hock", "foot"), B.hindleg, th, ph, b2)):
        for n, sg, dz in ((q+"l", 1, src[-1][0]), (q+"r", -1, src[-1][1])):
            J[n] = {k: (sg*x, y, z+dz*(0, 0, .25, .8, 1)[i]) for i, (k, (x, y, z)) in enumerate(zip(names, src[:-1]))}
            a, c = f(n, J[n], r, C, paw={**dict(toes=4, turn=4, horn=HN), **paw}, blend=b); legs += a; c[0]["at"][1] += round(.04*r*2, 5); claws += c
    return legs, claws, J
def collar(skin, p, d, w, c, metal, rise, tag=.030):
    """A leather strap round the neck through p, square to d, w wide, with two edge lines, a buckle on the left and a round tag that hangs at the throat. -> (leather, metal)"""
    p, d = V(p), unit(V(d)); M = basis(d, (1, 0, 0)); slab = lambda n, w_, k, col: cyl(n, R(p+d*k), .60, w_, col, rotate=euler(M)); F = B.Hide(bigger([x for x in skin if x.get("mode", "add") == "add"], rise))
    strap = grp("strap", [patches("band", skin, [slab("s", w, 0, c)], c, rise, blend=0), *[patches(f"edge{k}", skin, [slab("s", w*.10, k*w*.36, shade(c, .72))], shade(c, .72), rise+.0025, blend=0) for k in (1, -1)]])
    f = unit(V(0, 0, 1)-d*d[2])-V(0, 1, 0)*.35; f = unit(f-d*(f@d)); f = f if f[1] < 0 else -f
    P, N = F.hits([(p, f, 1), (p, unit(V(.80, 0, 0)+f*.62), 1)]); a, n = P[0], unit(N[0]+V(0, 0, .35)); r = tag; down = unit(V(0, -1, 0)-n*(V(0, -1, 0)@n)); T_ = basis(-down, n)
    ring = grp("ring", [cyl("o", [0, 0, 0], r*.46, r*.22, metal, axis="z", round=.4), cyl("i", [0, 0, 0], r*.24, r, metal, axis="z", mode="sub")], at=R(a+down*r*.25+n*r*.15), rotate=euler(T_))
    disc = grp("tag", [cyl("disc", [0, 0, 0], r, r*.30, metal, axis="z", round=.25), cyl("sunk", [0, 0, r*.16], r*.74, r*.12, shade(metal, .82), axis="z", mode="sub")], at=R(a+down*r*1.50+n*r*.28), rotate=euler(T_))
    b, nb = P[1], N[1]; t = np.cross(d, nb); Mb = basis(d, nb); buckle = grp("buckle", [box("frame", [0, 0, 0], [w*.95, w*1.28, w*.24], metal, round=.4), box("hole", [0, 0, 0], [w*.55, w*.86, w], metal, mode="sub", round=.2), box("pin", [0, 0, w*.06], [w*.70, w*.13, w*.16], metal, round=.4)], at=R(b+nb*w*.05), rotate=euler(Mb))
    return [strap], [ring, disc, buckle]


def bulldog():
    C, W, N, HN, PI, RD, DK = "#cd9258", "#f1e9dd", "#292221", "#57483f", "#c98f84", "#b8342f", "#4b3530"; SZ = .62
    core = B.trunk([(.440, .270, .185), (.430, .14, .194), (.452, -.02, .166), (.485, -.17, .146), (.505, -.30, .136), (.505, -.385, .100)], [(.610, .20, .075), (.590, .06, .072), (.612, -.12, .070), (.630, -.26, .070), (.585, -.395, .060)], C, [(.315, .255, .112), (.300, .11, .112), (.372, -.08, .085), (.425, -.22, .065)], C, .055)
    legs, claws, J = legs4(C, ((.110, .580, .180), (.188, .440, .325), (.222, .300, .195), (.186, .150, .240), (.212, 0, .268), (.022, -.026)), ((.085, .570, -.250), (.078, .505, -.405), (.140, .365, -.200), (.108, .165, -.395), (.116, 0, -.345), (-.045, .035)), .058, .052, dict(w=.140, l=.150, h=.070, claw=.012, turn=14), dict(w=.112, l=.132, h=.062, claw=.012, turn=8), HN, .045, .045)
    for x in legs:                                      # the front legs are thick bowed posts
        if x["name"].endswith("_shank") and x["name"][0] == "f": x["points"] = [[*p[:3], round(p[3]*1.32, 4)] for p in x["points"]]
    neck = [spl("neck", [(0, .540, .230, .178), (0, .600, .330, .170), (.006, .640, .400, .150)], C, .06), spl("throat", [(0, .420, .330, .142), (0, .500, .420, .135)], C, .05)]
    at, ro, ln = (.014, .665, .330), (7, 15, -2), .430; h = B.Head(C)
    h.mass(ball("cranium", [0, .110, .270], [.76, .56, .62], C), ball("cheek", [.265, -.115, .310], [.42, .50, .48], C, blend=.09, **m_), ball("brow", [.185, .232, .455], [.27, .15, .24], C, blend=.06, rotate=[0, 0, -20], **m_),
           ball("snout", [0, -.015, .600], [.40, .32, .36], C, blend=.05), ball("flew", [.125, -.115, .690], [.30, .33, .34], C, blend=.04, **m_), ball("jowl", [.215, -.275, .600], [.22, .46, .36], C, blend=.05, rotate=[8, 0, 8], **m_),
           spl("jaw", [(0, -.260, .34, .150), (0, -.330, .58, .118), (0, -.325, .740, .100)], C, .02), ball("chin", [0, -.312, .775], [.330, .150, .175], C, blend=.03))
    F0 = B.Hide(h.coat); rg = lambda n, v, pts, r, lift=-.15, **k: B.lay(n, F0, v, pts, [r*q for q in np.interp(np.linspace(0, 1, len(pts)), (0, .3, .7, 1), (.45, 1, 1, .45))], [r*lift*q for q in np.interp(np.linspace(0, 1, len(pts)), (0, .2, .8, 1), (4, 1, 1, 4))], C, .024, **k)
    h.mass(rg("nose_roll", front, [(-.225, -.055), (-.170, .060), (-.075, .125), (0, .138), (.075, .125), (.170, .060), (.225, -.055)], .046), rg("roll2", front, [(-.130, .165), (-.060, .205), (0, .212), (.060, .205), (.130, .165)], .034),
           rg("cheek_fold", side(), [(.555, .000), (.520, -.110), (.500, -.230), (.520, -.340)], .036, **m_), rg("cheek_fold2", side(), [(.400, -.090), (.365, -.210), (.375, -.330)], .032, **m_))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.215, .110, .52), 34, 2, .074, .058, .046, -10, "#7a4c2a", C, "#2b1d1a", (.72, .90), .012, face=.42)
    white = lambda: [ball("muzzle", [0, -.150, .760], [.74, .62, .56], W), ball("jowls", [.240, -.330, .620], [.30, .50, .44], W, **m_), ball("roll", [0, .120, .69], [.32, .16, .28], W), ball("under", [0, -.420, .50], [.52, .30, .80], W), spl("blaze", [(0, .05, .70, .12), (0, .24, .56, .085), (0, .40, .40, .070), (.01, .44, .20, .050), (.01, .42, .06, .015)], W)]
    PF = B.Hide(bigger(mass, .010))
    gr = [("mouth", front, [(0, -.205), (.060, -.212), (.115, -.232), (.150, -.262)], .0135, DK, .030, m_), ("part", front, [(0, -.06), (0, -.13), (0, -.205)], .010, DK, .020, {}), ("furrow", front, [(0, .240), (.004, .310), (0, .385)], .014, shade(W, .80), .016, {})]
    face = [grp("pale", [patches("mask", mass, white(), W, .010, blend=.03), *[B.groove(n, PF, v, q, w, c, d, **k) for n, v, q, w, c, d, k in gr]])]; deep = sub([B.groove(n, hF, v, q, w*2.1, c, d*1.7, **k) for n, v, q, w, c, d, k in gr])
    nose = [nose_(.205, .145, .125, N, (0, .036, .812), (-14, 0, 0))]
    PC, _ = PF.hits([front(.098, -.255)]); teeth = [lathe("tooth", R(PC[0]+V(0, .018, -.002)), [[.027, -.050], [.024, -.012], [.014, .020], [.004, .035]], "#f6f0df", rotate=[-6, 0, -4], **m_)]
    ear = lambda s: grp(f"ear{s}", [spl("shell", [(s*-.02, -.06, 0, .075), (s*.075, .065, .0, .092), (s*.175, .080, .015, .080), (s*.250, .010, .055, .058), (s*.268, -.060, .085, .022)], C), spl("cup", [(s*.045, .010, .090, .048), (s*.115, .055, .105, .062), (s*.185, .045, .110, .046), (s*.225, .010, .122, .022)], PI, .010, mode="sub"), box("back", [0, 0, -.240], [1.2, 1, .37], C, mode="sub", blend=.03)], at=[s*.270, .285, .215], rotate=[(-6 if s > 0 else 2), s*16, s*(2 if s > 0 else -4)], blend=.035)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06
    tail = [spl("tail", [(0, .595, -.420, .044), (.008, .600, -.475, .036), (.020, .570, -.510, .026), (.030, .535, -.515, .0135)], C, .03)]
    coat = [*core, *neck, *legs, *sk, *tail]; F = B.Hide(coat); fd = []
    for s in (1, -1):
        v = side(s); fd += [B.lay(f"roll{s}_{i}", F, v, pts, [r*.5, r, r, r*.5], [-r*1.2, -r*.45, -r*.45, -r*1.2], C, r*.8) for i, (pts, r) in enumerate((([(.205, .690), (.225, .590), (.250, .480), (.250, .390)], .030), ([(.120, .640), (.135, .550), (.130, .450), (.100, .370)], .028)))]
        fd += relief(F, v, [([(-.140, .630), (-.115, .550), (-.130, .470)], .018, .011), ([(.05, .420), (.075, .340), (.140, .275)], .016, .011)], C, f"fold{s}_")
    # white: chest, throat, belly, front legs to above the elbow, hind feet; crisp, a little uneven at the border
    cs = [*core, *neck, *[x for x in legs if x["name"].endswith(("point", "blade"))]]
    wh = [patches("bib", cs, [ball("chest", [.010, .400, .480], [.36, .46, .34], W), ball("throat", [.05, .56, .50], [.36, .30, .24], W), spl("under", [(0, .30, .32, .13), (0, .20, .14, .13), (0, .285, -.06, .100), (0, .37, -.22, .070)], W)], W, .007, blend=.03)]
    for q, y in (("fl", .265), ("fr", .315), ("hl", .085), ("hr", .120)):
        a = V(J[q]["wri" if q[0] == "f" else "hock"]); b = V(J[q]["foot"]); wh.append(patches("sock_"+q, limb(legs, q, *(("forearm", "joint", "shank", "paw") if q[0] == "f" else ("shank", "paw", "joint"))), [box("s", R([a[0], y-.2, (a[2]+b[2])/2]), [.26, .40, .46], W, rotate=[6, 0, 5*np.sign(a[0])]), ball("up", R([a[0], y+.004, a[2]+.045]), [.10, .10, .09], W)], W, .006, blend=.02))
    le, me = collar([*core, *neck, *[x for x in legs if x["name"].endswith(("point", "blade"))]], (0, .590, .315), (0, .44, .80), .058, RD, "#cdb26a", .017, .034)
    Ls = [("Meat", inflate(core, -.030, "#a8443c"), .6), ("Fur_fawn", [grp("coat", [*coat, *fd, H("Lines", deep, mode="sub"), H("Head", [*ec, ear(1), ear(-1)], blend=.006)])], .85), ("Fur_white", [grp("white", wh), H("Face", face)], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Bone_teeth", [H("Teeth", teeth)], .3), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10), ("Leather_collar", le, .6), ("Metal_collar", me, .35)]
    out("bulldog", "c02", "Bulldog standing square and heavy, the huge head low and a little turned. Mass: barrel chest slung between wide bowed front legs, narrower loin with a roached back, lighter hind legs over true stifle and hock; broad skull, short upturned muzzle set back over a projecting lower jaw, jowls hanging past it. Cut: mouth line, parting under the nose, furrow in the brow, lids, ear cups, nostrils. Added: rolls over the nose, at cheeks and shoulders, two lower teeth, small rose ears, a stub of a tail, white face, chest and legs proud of the fawn coat, red leather collar with buckle, ring and blank tag. Mirror: face; ears, white and stance differ left and right.",
        "bulldog", ["dog", "english bulldog"], ["home"], Ls, {"Meat": "meat", "Fur_fawn": FUR(), "Fur_white": FUR(), "Skin_nose": "skin", "Bone_teeth": "bone", "Horn_claws": "horn", "Obsidian_eyes": "obsidian", "Leather_collar": FUR("leather"), "Metal_collar": "brass"}, SZ, FL)
    head_spot(AN+"bulldog", "c02", V(at)+rot(ro)@(V(0, .24, .30)*ln), .70*ln, SZ, facing(ro))


# ================================================================ pug
def pug():
    C, K, K2, N, HN, TG, BL = "#dcbc90", "#3b322f", "#4a3f3a", "#1f1a19", "#3b312d", "#dd8583", "#3f74b5"; SZ = .47
    core = B.trunk([(.445, .225, .150), (.435, .10, .163), (.440, -.05, .158), (.455, -.18, .147), (.465, -.28, .130), (.465, -.345, .095)], [(.588, .17, .062), (.576, 0, .062), (.576, -.16, .062), (.556, -.325, .056)], C, [(.345, .215, .100), (.325, .06, .106), (.345, -.08, .096), (.390, -.22, .075)], C, .05)
    legs, claws, J = legs4(C, ((.075, .580, .140), (.116, .425, .262), (.124, .310, .150), (.108, .160, .172), (.110, 0, .194), (.024, -.024)), ((.078, .540, -.200), (.066, .475, -.350), (.122, .340, -.160), (.098, .165, -.345), (.101, 0, -.298), (-.034, .030)), .043, .045, dict(w=.098, l=.112, h=.054, claw=.010, turn=6), dict(w=.090, l=.106, h=.050, claw=.010, turn=6), HN, .034, .038)
    neck = [spl("neck", [(0, .530, .190, .148), (0, .625, .255, .136), (.004, .700, .285, .124)], C, .05), spl("throat", [(0, .430, .275, .116), (0, .540, .330, .110)], C, .045)]
    at, ro, ln = (.010, .755, .175), (4, 14, -4), .385; h = B.Head(C)
    h.mass(ball("cranium", [0, .100, .300], [.80, .70, .70], C), ball("cheek", [.215, -.110, .350], [.40, .46, .46], C, blend=.09, **m_), ball("muzzle", [0, -.090, .600], [.44, .34, .28], C, blend=.05), ball("flew", [.110, -.150, .635], [.25, .27, .24], C, blend=.03, **m_), ball("jaw", [0, -.255, .560], [.36, .19, .30], C, blend=.025))
    F0 = B.Hide(h.coat); rg = lambda n, v, pts, r, lift=-.2, c=C, **k: B.lay(n, F0, v, pts, [r*q for q in np.interp(np.linspace(0, 1, len(pts)), (0, .3, .7, 1), (.45, 1, 1, .45))], [r*lift*q for q in np.interp(np.linspace(0, 1, len(pts)), (0, .2, .8, 1), (3.6, 1, 1, 3.6))], c, .024, **k)
    folds = [rg("nose_roll", front, [(-.190, -.045), (-.135, .055), (-.060, .098), (0, .106), (.060, .098), (.135, .055), (.190, -.045)], .040)]; h.mass(*folds)
    h.mass(rg("brow_v", front, [(.030, .185), (.075, .245), (.090, .325), (.070, .390)], .034, **m_), rg("brow_o", front, [(.130, .235), (.195, .275), (.270, .270), (.330, .215)], .036, **m_), rg("cheek", side(), [(.470, -.115), (.445, -.190), (.450, -.280)], .036, **m_), rg("cheek2", side(), [(.340, -.050), (.300, -.170), (.310, -.280)], .034, **m_))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.200, .085, .56), 32, 2, .092, .074, .062, 6, "#5a3823", K, "#191413", (.72, .86), .014, face=.40)
    dark = [ball("muzzle", [0, -.120, .680], [.56, .52, .46], K), ball("around_eye", [.205, .075, .600], [.30, .25, .28], K, rotate=[0, 0, -14], **m_), ball("fold", [0, .080, .66], [.24, .15, .30], K)]
    PF = B.Hide(bigger(mass, .010)); gr = [("mouth", front, [(0, -.175), (.060, -.182), (.120, -.200), (.165, -.240)], .0120, "#151110", .022, m_), ("part", front, [(0, -.045), (0, -.11), (0, -.175)], .009, "#151110", .018, {})]
    roll = B.lay("roll_line", PF, front, [(-.165, -.075), (-.120, .012), (-.055, .048), (0, .054), (.055, .048), (.120, .012), (.165, -.075)], [.010, .012, .012, .012, .012, .012, .010], -.002, "#1d1716", .006, mode="sub")
    face = [grp("mask", [patches("dark", mass, dark, K, .010, blend=.03), *[B.groove(n, PF, v, q, w, c, d, **k) for n, v, q, w, c, d, k in gr], roll])]; deep = sub([B.lay("roll_deep", hF, front, [(-.172, -.090), (-.120, .012), (-.055, .048), (0, .054), (.055, .048), (.120, .012), (.172, -.090)], [.016, .026, .028, .028, .028, .026, .016], .002, K, .004, mode="sub"), *[B.groove(n, hF, v, q, w*1.6, c, d*1.4, **k) for n, v, q, w, c, d, k in gr]])
    nose = [nose_(.165, .110, .100, N, (0, .000, .758), (-10, 0, 0))]
    tp_, _ = PF.hits([front(0, -.205), front(0, -.262)]); tongue = [spl("tongue", [(0, -.200, tp_[0][2]-.06, .036), (0, -.215, tp_[0][2]+.006, .042), (.004, -.275, tp_[1][2]+.020, .046), (.006, -.330, tp_[1][2]+.012, .034)], TG), spl("crease", [(0, -.225, tp_[0][2]+.050, .010), (.004, -.280, tp_[1][2]+.068, .011), (.005, -.315, tp_[1][2]+.056, .010)], shade(TG, .82), .006, mode="sub")]
    ear = lambda s: grp(f"ear{s}", [spl("root", [(s*-.03, -.04, -.04, .060), (s*.040, .040, -.01, .062), (s*.090, .035, .045, .050)], K2), ball("flap", [s*.105, -.055, .070], [.085, .260, .235], K2, blend=.030, rotate=[-22, s*-26, s*12]), ball("tip", [s*.112, -.170, .150], [.060, .170, .105], K2, blend=.035, rotate=[-34, s*-26, s*10])], at=[s*.290, .330, .270], rotate=[(0 if s > 0 else 5), 0, s*(0 if s > 0 else -5)])
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05
    a = np.linspace(0, 1, 9); cx = lambda t: math.radians(-160-560*t); ct = V(.030, .688, -.280); r_ = lambda t: .082-.048*t
    tail = [spl("tail", [(0, .530, -.345, .046), (0, .605, -.375, .047), *[(ct[0]-.020+.085*t, ct[1]-r_(t)*math.sin(math.radians(-10+470*t))*-1, ct[2]-r_(t)*math.cos(math.radians(-10+470*t)), .046-.024*t) for t in np.linspace(.06, 1, 9)]], C, .022)]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fd = []
    for s in (1, -1):
        v = side(s); fd += [B.lay(f"roll{s}_{i}", F, v, pts, [r*.5, r, r, r*.5], [-r*1.2, -r*.40, -r*.40, -r*1.2], C, r*.7) for i, (pts, r) in enumerate((([(.120, .730), (.165, .640), (.235, .560), (.300, .500)], .030), ([(.075, .655), (.120, .570), (.185, .490), (.250, .430)], .028)))]
        fd += relief(F, v, [([(-.120, .575), (-.095, .500), (-.108, .430)], .015, .009), ([(.045, .430), (.060, .350), (.110, .290)], .014, .009)], C, f"fold{s}_")
    le, me = collar([*core, *neck, *[x for x in legs if x["name"].endswith(("point", "blade"))], *[x for x in fd if x["name"].startswith("roll")]], (0, .600, .235), (0, .80, .52), .050, BL, "#c9cdd2", .016, .030)
    Ls = [("Meat", inflate(core, -.028, "#a8443c"), .6), ("Fur_tan", [grp("coat", [*coat, *fd, *tail, H("Lines", deep, mode="sub"), H("Head", [x for x in ec], blend=.005)])], .85), ("Fur_black_mask", [H("Face", face), H("Ears", [ear(1), ear(-1)])], .8), ("Skin_nose", [H("Nose", nose)], .35), ("Skin_tongue", [H("Tongue", tongue)], .4), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10), ("Leather_collar", le, .6), ("Metal_collar", me, .35)]
    out("pug", "c02", "Pug standing four-square, its round head up and tilted. Mass: a short cobby barrel on straight legs with true joints, thick neck with rolls; a ball of a skull with a short flat muzzle. Cut: mouth line, parting, the deep fold over the nose, lids, nostrils. Added: brow and cheek wrinkles as soft rolls, black mask proud of the coat with a crisp border, black button ears that fold forward, big round eyes, tip of the tongue, tail in a double curl lying on the back, blue leather collar with buckle, ring and blank tag. Mirror: face; legs, ears and tail are not.",
        "pug", ["dog", "lap dog"], ["home"], Ls, {"Meat": "meat", "Fur_tan": FUR(), "Fur_black_mask": FUR(), "Skin_nose": "skin", "Skin_tongue": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian", "Leather_collar": FUR("leather"), "Metal_collar": "steel"}, SZ, FL)
    head_spot(AN+"pug", "c02", V(at)+rot(ro)@(V(0, .25, .32)*ln), .74*ln, SZ, facing(ro))


# ================================================================ chihuahua
def dog_chihuahua():
    C, W, N, HN, IN = "#d9a263", "#f2e4cd", "#231c1b", "#4a3a32", "#e6b3a0"; SZ = .32
    core = B.trunk([(.440, .200, .098), (.432, .09, .108), (.440, -.04, .102), (.455, -.16, .092), (.462, -.25, .084), (.460, -.30, .062)], [(.542, .15, .040), (.532, .02, .038), (.532, -.10, .040), (.525, -.22, .042), (.500, -.31, .038)], C, [(.360, .19, .058), (.350, .07, .060), (.374, -.06, .050), (.408, -.18, .040)], C, .045)
    pf, ph = dict(w=.066, l=.086, h=.040, claw=.010), dict(w=.062, l=.082, h=.038, claw=.010); fore = ((.040, .530, .125), (.058, .400, .215), (.064, .305, .125), (.058, .150, .143), (.058, 0, .158), (0, -.012))
    legs, claws, J = legs4(C, fore, ((.046, .490, -.170), (.040, .440, -.288), (.074, .315, -.128), (.060, .155, -.302), (.060, 0, -.262), (-.030, .026)), .0245, .0275, pf, ph, HN, .024, .027)
    # the left front paw is lifted: elbow forward, wrist bent, toes hanging
    legs = [x for x in legs if not x["name"].startswith("fl_")]; claws = claws[1:]
    J["fl"] = dict(top=(.040, .530, .125), sho=(.058, .405, .220), elb=(.066, .318, .168), wri=(.060, .232, .290), foot=(.058, .128, .300)); a, b = B.foreleg("fl", J["fl"], .0245, C, paw={**dict(toes=4, turn=4, horn=HN), **pf, "pitch": 62}, blend=.024); legs += a; claws += b
    neck = [spl("neck", [(0, .505, .150, .088), (0, .605, .200, .070), (.004, .690, .225, .064)], C, .04), spl("throat", [(0, .420, .215, .070), (0, .530, .250, .058), (.004, .630, .262, .052)], C, .035)]
    at, ro, ln = (.008, .745, .150), (6, 18, -5), .320; h = B.Head(C)
    h.mass(ball("skull", [0, .125, .300], [.76, .70, .72], C), ball("cheek", [.165, -.070, .360], [.34, .34, .38], C, blend=.08, **m_), ball("brow", [.140, .180, .530], [.22, .13, .20], C, blend=.05, **m_),
           spl("muzzle", [(0, -.050, .54, .128), (0, -.082, .70, .098), (0, -.086, .840, .080)], C, .05), spl("bridge", [(0, .030, .58, .070), (0, -.018, .72, .052), (0, -.030, .850, .046)], C, .035), ball("flew", [.045, -.108, .770], [.100, .100, .22], C, blend=.03, **m_), spl("jaw", [(0, -.150, .36, .090), (0, -.170, .58, .058), (0, -.160, .770, .044)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.195, .055, .55), 34, 3, .092, .076, .064, 0, "#5b3821", C, "#251a16", (.76, .88), .014, face=.34)
    pale = [ball("muzzle", [0, -.120, .800], [.34, .25, .42], W), ball("cheeks", [.215, -.150, .47], [.30, .22, .40], W, **m_), ball("under", [0, -.230, .52], [.36, .18, .74], W), ball("brow_spot", [.115, .205, .600], [.100, .065, .16], W, rotate=[0, 0, -14], **m_), spl("blaze", [(0, .02, .74, .034), (0, .15, .66, .030), (0, .27, .60, .014)], W)]
    PF = B.Hide(bigger(mass, .010)); gr = [("lip", side(), [(.50, -.105), (.58, -.128), (.68, -.136), (.78, -.132), (.850, -.120)], .009, m_), ("philtrum", front, [(0, -.05), (0, -.10), (0, -.135)], .008, {}), ("lip_front", front, [(0, -.134), (.036, -.146), (.080, -.136)], .009, m_)]
    face = [grp("pale", [patches("mask", mass, pale, W, .010, blend=.02), *[B.groove(n, PF, v, q, w, "#5d4139", .014, **k) for n, v, q, w, k in gr]])]; deep = sub([B.groove(n, hF, v, q, w*1.8, "#5d4139", .026, **k) for n, v, q, w, k in gr])
    nose = [nose_(.118, .090, .090, N, (0, -.026, .905))]
    ear = lambda s, r_: grp(f"ear{s}", [spl("shell", [(0, -.09, 0, .130), (0, .10, 0, .176), (0, .30, -.012, .160), (0, .47, -.022, .098), (0, .610, -.028, .026)], C), spl("cup", [(0, .01, .182, .100), (0, .13, .182, .146), (0, .30, .160, .128), (0, .46, .108, .072), (0, .55, .060, .022)], IN, .010, mode="sub"), box("back", [0, .2, -.270], [1, 1.8, .36], C, mode="sub", blend=.035)], at=[s*.255, .340, .225], rotate=r_, blend=.04)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .035
    tp = [(0, .488, -.315, .030), (0, .530, -.390, .030), (0, .620, -.440, .032), (.004, .715, -.440, .027), (.010, .800, -.400, .0115)]; tail = [spl("tail", tp, C, .025)]
    coat = [*core, *neck, *legs, *sk, *tail]; F = B.Hide(coat); fd = []
    for s in (1, -1): fd += relief(F, side(s), [([(.105, .510), (.070, .440), (.090, .370)], .010, .005), ([(-.090, .475), (-.070, .420), (-.085, .375)], .010, .005)], C, f"fold{s}_")
    tt = wrap([p[:3] for p in tp], up=(0, 0, -1)); tuft = soft("tailhair", B.Hide(tail), tt, [(.30, 10, .22, 0), (.46, 40, .22, 4), (.44, -35, .22, -4), (.62, 5, .22, 0)], .020, C, .5, .5)
    wh = [patches("bib", [*core, *neck, *[x for x in legs if x["name"].endswith("point")]], [ball("throat", [.004, .600, .300], [.105, .26, .12], W), ball("chest", [0, .445, .305], [.125, .24, .13], W), spl("under", [(0, .335, .24, .040), (0, .290, .10, .046), (0, .318, -.05, .042), (0, .370, -.17, .034)], W)], W, .005, blend=.02)]
    for q, y in (("fr", .090), ("hl", .075), ("hr", .085)):
        b = V(J[q]["foot"]); wh.append(patches("sock_"+q, limb(legs, q, "shank", "paw"), [box("s", R([b[0], y-.2, b[2]]), [.14, .40, .30], W, rotate=[8, 0, 0])], W, .0045, blend=.01))
    b = V(J["fl"]["foot"]); wh.append(patches("sock_fl", limb(legs, "fl", "shank", "paw"), [ball("s", R(b+V(0, -.022, .010)), [.14, .125, .16], W)], W, .0045, blend=.01))
    ch = B.Hide([*coat, wh[0]]); wh += soft("chesthair", ch, front, [(-.030, .520, -.002, -.080), (.034, .515, .003, -.085), (.002, .470, 0, -.085)], .024, W, .35, .5)
    Ls = [("Meat", inflate(core, -.020, "#a8443c"), .6), ("Fur_tan", [grp("coat", [*coat, *fd, *tuft, H("Lines", deep, mode="sub"), H("Head", [*ec, ear(1, [-4, 26, -36]), ear(-1, [-8, -20, 33])], blend=.006)])], .85), ("Fur_cream", [grp("white", wh), H("Face", face)], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("dog_chihuahua", "c02", "Chihuahua standing with one front paw lifted, head tilted, listening. Drawn larger inside a shrunk group. Mass: a tiny fine body on thin legs with true elbow, wrist, stifle and hock; round apple skull with a sharp stop and a short fine muzzle. Cut: ear cups, lids, lips, nostrils. Added: huge upright ears, large round eyes, cream muzzle, brow spots, bib, belly and feet proud of the tan coat, a tail carried up in a sickle. Mirror: face; ears, legs and stance differ left and right.",
        "chihuahua", ["small dog", "tiny dog", "puppy"], ["home"], Ls, {"Meat": "meat", "Fur_tan": FUR(), "Fur_cream": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, SZ, FL)
    head_spot(AN+"dog_chihuahua", "c02", V(at)+rot(ro)@(V(0, .235, .30)*ln), .72*ln, SZ, facing(ro))


# ================================================================ coyote
def coyote():
    C, D, D2, W, RU, K, N, HN = "#cba87a", "#87715a", "#a08a6d", "#efe3cd", "#bd8550", "#3a322f", "#221c1b", "#3a322d"
    core = B.trunk([(.500, .245, .098), (.490, .13, .112), (.500, .0, .104), (.527, -.13, .092), (.542, -.25, .088), (.546, -.33, .066)], [(.614, .18, .046), (.602, .05, .044), (.598, -.10, .043), (.604, -.24, .046), (.572, -.345, .044)], C, [(.396, .235, .060), (.386, .10, .064), (.426, -.05, .050), (.478, -.19, .040)], C, .045)
    legs, claws, J = legs4(C, ((.044, .615, .150), (.062, .475, .262), (.066, .365, .155), (.056, .185, .185), (.056, 0, .208), (.090, -.085)), ((.050, .570, -.215), (.044, .510, -.350), (.078, .365, -.170), (.058, .190, -.385), (.058, 0, -.345), (-.100, .080)), .0270, .0305, dict(w=.066, l=.096, h=.040, claw=.010), dict(w=.060, l=.090, h=.038, claw=.010), HN, .026, .028)
    neck = [spl("neck", [(0, .555, .190, .112), (0, .628, .300, .104), (-.006, .690, .390, .086)], C, .05), spl("throat", [(0, .462, .265, .084), (0, .545, .365, .084), (-.006, .620, .430, .070)], C, .045)]
    at, ro, ln = (-.012, .715, .395), (9, -22, 3), .290; h = B.Head(C)
    h.mass(ball("cranium", [0, .060, .22], [.52, .42, .52], C), ball("cheek", [.160, -.065, .21], [.32, .36, .40], C, blend=.07, **m_), ball("brow", [.095, .115, .400], [.17, .11, .19], C, blend=.05, **m_),
           spl("muzzle", [(0, -.035, .38, .124), (0, -.064, .62, .088), (0, -.070, .870, .068)], C, .05), spl("bridge", [(0, .068, .42, .070), (0, .012, .64, .051), (0, -.012, .885, .044)], C, .04), ball("flew", [.040, -.094, .790], [.090, .096, .28], C, blend=.03, **m_), spl("jaw", [(0, -.130, .26, .096), (0, -.152, .52, .060), (0, -.144, .785, .042)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.122, .062, .47), 36, 6, .062, .047, .040, 6, "#dba63f", C, "#231a17", (.56, .84), .010, face=.38)
    pale = [ball("lip", [.105, -.125, .62], [.17, .105, .66], W, **m_), ball("jowl", [.250, -.140, .26], [.28, .22, .36], W, rotate=[0, 0, 16], **m_), ball("under", [0, -.215, .50], [.30, .17, .86], W), ball("tip", [0, -.120, .880], [.16, .085, .18], W), ball("eye_ring", [.150, .085, .470], [.155, .135, .17], W, **m_)]
    PF = B.Hide(bigger(mass, .010)); gr = [("lip", side(), [(.44, -.105), (.53, -.124), (.66, -.128), (.78, -.122), (.880, -.110)], .009, m_), ("philtrum", front, [(0, -.03), (0, -.07), (0, -.115)], .008, {}), ("lip_front", front, [(0, -.114), (.032, -.126), (.072, -.118)], .008, m_)]
    face = [grp("pale", [patches("mask", mass, pale, W, .010, blend=.012), *[B.groove(n, PF, v, q, w, N, .013, **k) for n, v, q, w, k in gr]])]; deep = sub([B.groove(n, hF, v, q, w*1.8, N, .024, **k) for n, v, q, w, k in gr])
    nose = [nose_(.106, .084, .088, N, (0, -.014, .940))]
    E_ = lambda s, r_: dict(at=[s*.185, .200, .130], rotate=r_)
    turns = {1: [-6, 30, -20], -1: [-2, -16, 24]}
    ears = [grp(f"ear{s}", [spl("shell", [(0, -.08, 0, .120), (0, .09, 0, .146), (0, .24, -.010, .122), (0, .375, -.016, .074), (0, .480, -.018, .024)], C), spl("cup", [(0, .01, .150, .080), (0, .12, .148, .120), (0, .24, .122, .096), (0, .36, .078, .050), (0, .43, .044, .018)], "#e9d8bf", .010, mode="sub"), box("back", [0, .2, -.260], [1, 1.6, .36], C, mode="sub", blend=.03)], blend=.035, **E_(s, t)) for s, t in turns.items()]
    backs = [grp(f"ear_back{s}", [spl("shell", [(0, .06, -.012, .132), (0, .20, -.018, .118), (0, .355, -.026, .070), (0, .475, -.030, .022)], RU), box("front", [0, .2, .410], [1, 1.6, .84], RU, mode="sub"), box("flat", [0, .2, -.270], [1, 1.6, .36], RU, mode="sub", blend=.03)], **E_(s, t)) for s, t in turns.items()]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .042
    tp = [(0, .575, -.360, .036), (0, .535, -.435, .046), (.004, .435, -.505, .062), (.012, .320, -.550, .066), (.022, .215, -.585, .048), (.028, .140, -.615, .0145)]; tail = [spl("tail", tp, C, .03)]
    coat = [*core, *neck, *legs, *sk, *tail]; F = B.Hide(coat); tf, tw = [], []
    for s in (1, -1):
        v = side(s); u = inside(at, ro, ln, v); j = .010*s
        tw += soft(f"cheek_ruff{s}", F, u, [(.23, -.06+j, -.24, -.16), (.25-j, -.16, -.22, -.22)], .034, W, .10, .6)
        tf += soft(f"ruff{s}", F, v, [(.340+j, .640, -.075, -.100), (.270, .560, -.070, -.110), (.360-j, .545, -.060, -.105)], .032, C, .35, .6)
        tf += soft(f"flank{s}", F, v, [(.04+j, .440, -.080, -.055), (-.10-j, .475, -.075, -.060)], .024, C, .3, .7)
        tf += soft(f"ham{s}", F, v, [(-.325, .500, -.030, -.095), (.120, .420, -.055, -.060)], .024, C, .5)
    tt = wrap([p[:3] for p in tp], up=(0, 0, -1)); tf += soft("brush", F, tt, [(.22, 90, .24, 0), (.26, -90, .24, 0), (.20, 5, .26, 0), (.40, 45, .24, 0), (.42, -45, .24, 0), (.36, 170, .22, 0)], .032, C, .35, .6)
    # grizzled back: long dark-tipped hairs that lie along it from the nape to the tail, thinning out down the sides
    F2 = B.Hide([*coat, *tf]); sp = wrap([(-.004, .690, .385), (0, .610, .28), (0, .545, .15), (0, .540, -.05), (0, .560, -.24), (0, .545, -.36)]); g = np.random.default_rng(5); roots = []
    for a, m, t0 in ((0, 9, .06), (24, 8, .10), (-24, 8, .12), (50, 7, .16), (-50, 7, .14)): roots += [(t0+i*(.86-t0)/m+g.uniform(-.015, .015), a+g.uniform(-5, 5)) for i in range(m)]
    griz = B.shag("grizzle", F2, sp, roots, lambda t, a: (.150, 5*np.sign(a)), .021, [D, D2, D], lift=.34, tip=.006, wave=(.004, 3), seed=4, blend=.006)
    # pale throat, belly and inside of the legs; rusty shins; black end of the tail
    wh = [patches("bib", [*core, *neck, *[x for x in legs if x["name"].endswith("point")]], [ball("throat", [-.004, .575, .465], [.150, .26, .19], W), ball("chest", [0, .455, .350], [.130, .24, .15], W), spl("under", [(0, .355, .28, .050), (0, .318, .13, .054), (0, .365, -.04, .050), (0, .430, -.18, .044)], W), *[ball(f"lock{i}", p, [.050, .150, .12], W, rotate=[12, 0, z]) for i, (p, z) in enumerate((([.062, .505, .40], 14), ([-.066, .505, .40], -14), ([.050, .420, .33], 10), ([-.050, .420, .33], -10)))]], W, .006, blend=.012)]
    WF = B.Hide([*coat, wh[0]]); wh += soft("tuft", WF, front, [(-.045, .590, -.004, -.100), (.050, .585, .004, -.100), (.004, .545, 0, -.110), (-.022, .465, .002, -.090)], .028, W, .35, .5)
    rust = []
    for q, y in (("fl", .200), ("fr", .205), ("hl", .165), ("hr", .185)):
        a = V(J[q]["wri" if q[0] == "f" else "hock"]); b = V(J[q]["foot"]); y0 = y; rr = .026
        rust.append(patches("shin_"+q, limb(legs, q, "joint", "shank", "tendon", "forearm", "gaskin"), [box("s", R([a[0], y0-.135, (a[2]+b[2])/2]), [.12, .23, .26], RU), *[ball(f"lock{i}", R(V(a[0]+rr*math.sin(e), y0-.012+.012*(-1)**i, a[2]+rr*math.cos(e))), [.034, .090, .034], RU) for i, e in enumerate(np.radians([20, 140, 260]))]], RU, .004, blend=.010))
    black = [patches("tail_end", tail, [ball("end", [.030, .130, -.610], [.24, .17, .24], K), *[ball(f"lock{i}", p, [.040, .140, .040], K, rotate=[14, 0, 0]) for i, p in enumerate(([.062, .215, -.575], [-.028, .225, -.575], [.018, .235, -.535], [.018, .220, -.630]))]], K, .007, blend=.010)]
    Ls = [("Meat", inflate(core, -.020, "#a8443c"), .6), ("Fur_sandy", [grp("coat", [*coat, H("Lips", deep, mode="sub"), H("Head", [*ec, *ears], blend=.004), *tf]), grp("rust", rust), H("Ear_backs", backs)], .85), ("Fur_cream", [grp("white", [*wh, *tw]), H("Face", face)], .85), ("Fur_grey", griz, .9), ("Fur_black_tail", black, .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("coyote", "c02", "Coyote at a halt in mid walk, lean and leggy, head level and turned to the right, tail held low. Mass: a narrow body with deep chest and high tucked belly on long thin legs, true elbow, wrist, stifle and hock; small flat skull with a long narrow muzzle and very large ears. Cut: ear cups, lids, lips, nostrils. Added: long dark hairs laid along the back, cream throat, belly, cheeks and eye rings, rusty shins and ear backs, tufts at neck, flank and thigh, a bushy hanging tail with a black end. Mirror: face; ears, legs and fur differ left and right.",
        "coyote", ["prairie wolf", "coyotes"], ["desert"], Ls, {"Meat": "meat", "Fur_sandy": FUR(), "Fur_cream": FUR(), "Fur_grey": FUR(), "Fur_black_tail": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, 1, FL)
    head_spot(AN+"coyote", "c02", V(at)+rot(ro)@(V(0, .190, .26)*ln), .49*ln, 1, facing(ro))


# ================================================================ badger
def badger():
    G, G2, G3, W, K, N, HN = "#8f8b85", "#a8a49d", "#77726c", "#efeae0", "#35302e", "#1d1918", "#d5c6a8"; SZ = .80; g = np.random.default_rng(9)
    core = B.trunk([(.235, .250, .120), (.242, .11, .150), (.250, -.06, .165), (.250, -.24, .158), (.238, -.370, .115)], None, G)
    hull = [*core, spl("topline", [(.0, .300, .240, .085), (0, .335, .09, .096), (0, .352, -.08, .102), (0, .345, -.25, .098), (0, .285, -.385, .078)], G, .07), spl("broad", [(.080, .215, .235, .098), (.112, .222, .08, .118), (.122, .228, -.09, .128), (.112, .225, -.26, .122), (.066, .220, -.385, .088)], G, .07, **m_)]
    legs, claws, J = legs4(K, ((.080, .270, .150), (.125, .205, .275), (.138, .160, .175), (.132, .085, .225), (.138, 0, .252), (.026, -.022)), ((.080, .260, -.230), (.090, .220, -.350), (.150, .165, -.205), (.132, .085, -.350), (.138, 0, -.300), (-.024, .028)), .052, .050, dict(w=.118, l=.112, h=.056, claw=.062, turn=8), dict(w=.100, l=.118, h=.050, claw=.026, turn=12), HN, .035, .035)
    neck = [spl("neck", [(0, .265, .230, .125), (.004, .262, .340, .108)], G, .05)]
    at, ro, ln = (.010, .252, .345), (12, 17, -2), .345; h = B.Head(W)
    h.mass(ball("cranium", [0, .050, .24], [.60, .48, .66], W), ball("cheek", [.180, -.070, .26], [.36, .40, .46], W, blend=.08, **m_), spl("muzzle", [(0, -.030, .44, .172), (0, -.055, .66, .126), (0, -.058, .860, .092)], W, .06), spl("bridge", [(0, .075, .46, .090), (0, .025, .68, .066), (0, .005, .885, .056)], W, .04), ball("flew", [.055, -.095, .770], [.110, .110, .26], W, blend=.03, **m_), spl("jaw", [(0, -.150, .26, .120), (0, -.172, .52, .078), (0, -.160, .770, .054)], W, .03))
    mass = list(h.coat); BF = B.Hide(bigger(mass, .012)); ec, ey = eye_pair(BF, (.150, .070, .53), 42, 8, .052, .042, .036, 6, "#6a4425", K, "#0f0c0b", (.66, .86), .010, face=.36)
    st = [spl("stripe", [(.080, .020, .860, .030), (.108, .050, .700, .066), (.158, .080, .530, .092), (.225, .110, .330, .104), (.275, .120, .130, .115), (.300, .100, -.080, .125)], K, **m_)]
    stripe = [patches("stripes", mass, st, K, .012, blend=0)]
    cut = mouth(B.Hide(mass), [(.50, -.112), (.60, -.132), (.72, -.134), (.82, -.126), (.885, -.112)], [(0, -.118), (.040, -.132), (.090, -.122)], .0095, "#4a3733", .016, (-.03, -.075, -.118))
    nose = [nose_(.150, .110, .105, N, (0, .000, .945))]
    ears = [grp("ear", [ball("shell", [0, .050, 0], [.190, .200, .100], K), ball("cup", [0, .055, .055], [.125, .130, .085], "#5a4a45", mode="sub", blend=.010)], at=[.262, .215, .135], rotate=[-8, 34, -30], blend=.03, **m_)]
    tips = [grp("ear_tip", [spl("rim", [(-.080, .085, .012, .016), (-.045, .135, .012, .024), (0, .152, .010, .027), (.045, .135, .012, .024), (.080, .085, .012, .016)], W)], at=[.262, .215, .135], rotate=[-8, 34, -30], **m_)]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln)
    tp = [(0, .275, -.420, .056), (.004, .250, -.490, .054), (.012, .215, -.560, .040), (.018, .185, -.610, .0145)]; tail = [spl("tail", tp, G, .03)]
    body = [*hull, *neck, *tail]; F = B.Hide(body); wool = []
    # coat: long hair combed back and down in overlapping rows; the lowest hangs as a skirt nearly to the ground
    ax = wrap([(0, .262, .30), (0, .262, .10), (0, .262, -.12), (0, .262, -.40)])
    rows_ = [(0, 6, .10, .82, .20, 0, .034), (26, 7, .06, .84, .19, 9, .035), (52, 7, .10, .88, .18, 14, .036), (78, 8, .06, .90, .16, 20, .036), (101, 8, .10, .93, .13, 26, .035)]
    for i, (a, m, t0, t1, l, dr, rr) in enumerate(rows_):
        for s in ((1, -1) if a else (1,)):
            its = [(t0+(t1-t0)*(k_+(.5 if (i+(s > 0)) % 2 else 0))/m+g.uniform(-.018, .018), s*(a+g.uniform(-4, 4)), l*g.uniform(.82, 1.18), s*(dr+g.uniform(-4, 4))) for k_ in range(m)]
            tn = [G, G2, G3] if a < 90 else [G2, G2, G]
            for k_, it in enumerate(its): wool += [{**x, "name": f"hair{i}{s}{k_}"} for x in soft("h", F, ax, [it], rr*g.uniform(.86, 1.12), tn[int(g.integers(3))], .55, .45)]
    skirt = []
    for s in (1, -1):
        for k_, z in enumerate(np.linspace(.130, -.330, 8)): skirt += [{**x, "name": f"skirt{s}{k_}"} for x in soft("s", F, side(s), [(z+g.uniform(-.012, .012), .195, -.045+g.uniform(-.015, .015), -.120*g.uniform(.85, 1.12))], .034, [G2, G][k_ % 2], .4, .45)]
    ruff = []
    white = [H("Face", [grp("face", [*mass, *cut])]), H("Ear_tips", tips), *soft("cheek", B.Hide([*body, *sk]), inside(at, ro, ln, side(1)), [(.18, -.12, -.34, -.10), (.20, -.24, -.30, -.10)], .034, W, .15, .5), *soft("cheekr", B.Hide([*body, *sk]), inside(at, ro, ln, side(-1)), [(.18, -.12, -.34, -.10), (.20, -.24, -.30, -.10)], .034, W, .15, .5)]
    tipd = [spl("tail_end", [(.008, .238, -.515, .044), (.013, .212, -.570, .046), (.020, .178, -.630, .0145)], W), *[spl(f"tail_lock{i}", [(.004+x*.5, .250+y*.5, -.490, .026), (.012+x, .215+y, -.560, .026), (.018+x*.8, .180+y*.6, -.625, .0120)], W, .010) for i, (x, y) in enumerate(((.036, .006), (-.032, .006), (.002, .038), (0, -.030)))]]
    under = [ball("chest", [0, .195, .330], [.230, .200, .190], K, blend=.04), spl("belly", [(0, .175, .27, .085), (0, .150, .08, .085), (0, .150, -.14, .085), (0, .175, -.32, .075)], K, .04)]
    Ls = [("Meat", inflate(core, -.030, "#a8443c"), .6), ("Fur_grey", [grp("coat", [*body, *wool, *skirt])], .9), ("Fur_black", [grp("legs", [*under, *legs]), H("Stripes", [*stripe, *ec, *ears])], .85), ("Fur_white", [*white, *tipd], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("badger", "c02", "Badger on the move, low and broad, its long wedge of a head near the ground and a little turned. Mass: a flat wide barrel on short strong legs with true elbow, wrist, stifle and hock, the front feet broad with long pale digging claws. Cut: lids, lips, nostrils, ears. Added: long hair combed back in overlapping rows and a shaggy skirt that hangs over the legs, white face with a black band through each eye to the ear, small round white-tipped ears, black chest, belly and legs, short tail with a white end. Mirror: face; hair and stride are not.",
        "badger", ["brock", "badgers"], ["forest"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_black": FUR(), "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, SZ, FL)
    head_spot(AN+"badger", "c02", V(at)+rot(ro)@(V(0, .200, .30)*ln), .58*ln, SZ, facing(ro))


# ================================================================ piglet
def piglet():
    from redo46 import hoofed
    C, C2, SN, IN, HF, CR = "#f4beb3", "#eaaca1", "#e79c93", "#e6a097", "#8d6d60", "#d98f86"; SZ = .45
    core = B.trunk([(.385, .195, .112), (.376, .07, .126), (.376, -.06, .127), (.387, -.18, .122), (.398, -.275, .096)], [(.474, .15, .060), (.482, .0, .060), (.482, -.15, .062), (.446, -.285, .055)], C, [(.302, .170, .074), (.286, .03, .082), (.290, -.10, .078), (.328, -.21, .060)], C, .05)
    legs, horn, J = hoofed(C, ((.058, .470, .110), (.090, .355, .205), (.092, .250, .125), (.076, .148, .145), (.074, .062, .142), (.076, 0, .166)), ((.066, .445, -.165), (.052, .385, -.288), (.096, .272, -.140), (.076, .160, -.268), (.074, .064, -.250), (.076, 0, -.222)), .035, .039, dict(r=.027, h=.036, horn=HF, cloven=True, turn=6), dict(r=.026, h=.035, horn=HF, cloven=True, turn=6), (-.034, .040, .046, -.038), .030)
    neck = [spl("neck", [(0, .430, .155, .116), (-.004, .470, .225, .112)], C, .05), ball("jowl", [-.004, .385, .255], [.17, .13, .14], C, blend=.04), *[ball(f"ham{s}", [s*.066, .385, -.215], [.135, .215, .19], C, blend=.05) for s in (1, -1)]]
    at, ro, ln = (-.010, .515, .175), (9, -19, 4), .365; h = B.Head(C)
    h.mass(ball("cranium", [0, .090, .27], [.72, .66, .70], C), ball("cheek", [.195, -.105, .33], [.40, .42, .46], C, blend=.09, **m_), ball("brow", [.150, .150, .500], [.22, .14, .22], C, blend=.06, **m_), spl("snout", [(0, -.030, .50, .200), (0, -.055, .66, .156), (0, -.062, .800, .134)], C, .07), spl("jaw", [(0, -.190, .36, .120), (0, -.212, .56, .084), (0, -.198, .720, .058)], C, .035))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.205, .070, .55), 40, 4, .068, .056, .046, 0, "#5f3d2b", C, "#8e4f49", (.92, .92), .010, face=.34)
    ear = lambda s, tip, r_: grp(f"ear{s}", [spl("shell", [(0, -.07, -.01, .110), (0, .09, -.015, .150), (0, .250, -.010, .144), (0, .400, .012, .096), tip[0]], C), spl("cup", [(0, .01, .128, .076), (0, .11, .126, .120), (0, .250, .124, .112), (0, .380, .100, .062), tip[1]], IN, .014, mode="sub"), box("back", [0, .2, -.345], [1, 1.8, .46], C, mode="sub", blend=.03)], at=[s*.250, .295, .190], rotate=r_, blend=.045)
    ears = [ear(1, ((0, .530, .060, .028), (0, .470, .098, .020)), [4, 20, -40]), ear(-1, ((.010, .500, .100, .030), (0, .450, .120, .020)), [10, -28, 32])]
    deep = [line("smile", hF, side(), [(.745, -.150), (.66, -.166), (.56, -.168), (.47, -.150), (.42, -.105)], .0115, "#a35c55", .016, 10, **m_)]
    top = look((0, .1, .6), 0, 55); deep += [line(f"wrinkle{i}", hF, top, [(-x, y+.010), (0, y-.010), (x, y+.010)], .012, C2, .007, 7) for i, (x, y) in enumerate(((.072, -.110), (.070, -.165)))]
    disc = grp("disc", [S("cylinder", "pad", [0, 0, 0], [.300, .100, .250], SN, axis="z", round=.55), ball("face", [0, 0, .026], [.270, .222, .080], SN, blend=.015), S("cylinder", "rim", [0, 0, -.036], [.310, .035, .260], C, axis="z", round=.8, blend=.014), ball("nostril", [.056, .004, .068], [.054, .080, .100], "#97534e", mode="sub", rotate=[0, 0, -10], blend=.010, **m_)], at=[0, -.052, .895], rotate=[-8, 0, 0], blend=.012)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05
    tl = [(0, .455, -.325, .019), (0, .490, -.362, .0165), (.012, .530, -.378, .0155), (.040, .545, -.392, .0145), (.054, .520, -.408, .0135), (.036, .494, -.418, .0128), (.010, .505, -.430, .0120), (.004, .532, -.440, .0110), (.020, .552, -.450, .0102)]
    tail = [spl("tail", tl, C2, .015)]; coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fold = []
    ln_ = lambda n, v, pts, w, dp: line(n, F, v, pts, w, C, dp, 8, blend=w*2)
    for s in (1, -1):
        v = side(s); n = f"s{s}"; fold += [B.lay(n+"neck", F, v, [(.115, .520), (.135, .455), (.130, .385), (.100, .330)], [.013, .021, .021, .013], [-.010, -.012, -.012, -.010], C, .022), ln_(n+"elbow", v, [(.050, .350), (.058, .295), (.090, .250)], .010, .010), ln_(n+"ham", v, [(-.085, .430), (-.080, .360), (-.100, .305)], .011, .010)]
    fold.append(line("ham_line", F, back, [(0, .415), (0, .36), (0, .30)], .010, C, .012, 8, blend=.02))
    Ls = [("Pork", inflate(core, -.022, "#d9857c"), .6), ("Skin_pink", [grp("coat", [*coat, *fold, H("Lines", sub(deep), mode="sub", blend=.003), H("Head", [*ec, *ears, disc], blend=.006), *tail])], .6), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("piglet", "c02", "Piglet in mid step, looking to its right. Drawn larger inside a shrunk group. Young proportions: a big round head on a short slim barrel, thin legs with true joints. Mass: barrel, small hams, round skull with full cheeks and a short snout. Cut: cloven hooves, nostrils, ear cups, lids, smile, soft folds at elbow, ham and across the snout. Added: snout disc with its rim, long ears that spread, one tip bent forward, a tail in one loose curl. Mirror: face; ears and legs differ left and right.",
        "piglet", ["piggy", "baby pig", "little pig"], ["farm"], Ls, {"Pork": "pork", "Skin_pink": FUR("skin"), "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"}, SZ, ("Horn_hooves",))
    head_spot(AN+"piglet", "c02", V(at)+rot(ro)@(V(0, .215, .30)*ln), .68*ln, SZ, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("poodle", "dog_dalmatian", "bulldog", "pug", "dog_chihuahua", "coyote", "badger", "piglet")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
