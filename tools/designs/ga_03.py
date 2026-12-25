"""Quality redo of animals: mutt, racehorse, blue_jay (c04, c05), doe, ferret, anteater, viper, nightingale (c02, c03).
Usage: python tools/designs/ga_03.py [id ...] [a|b]     a and b are two constructions; NUM says which candidate each becomes.
Every animal is designed about 2 to 2.5 units long and put in a group of its real size, because splines are at least .01 units thick.
Coats: pelt() scatters roots evenly over the whole skin and lets every lock run along the skin by a flow field given at a few control points."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from he22 import leg, hleg, gather
from sdfkit import S

M = dict(mirror="x")
def spot(shapes, c, ro):
    """Where a hat band sits: c is the middle, ro how the hat is turned; the width is measured on the bare head (no ears, no locks)."""
    T = rot(ro); t = np.linspace(0, 1, 1001)[:, None]; F = Hide(shapes); w = sum(float(t[np.argmax(F(A(c)+T[:, 0]*sg*t) > 0)][0]) for sg in (1, -1)); assert w > .05, "the hat spot is not inside the head"
    return A(c), T, w
def pack(is_, aka, about, layers, size, setting, head):
    """layers: [(name, material, shapes, roughness, hollow)], in design units."""
    layers = [x for x in layers if x[2]]
    lt = {n: {"material": m, **({"hollow": True} if h else {})} for n, m, _, _, h in layers}
    out = finish([L(n, [grp(n, s, size=size)], r) for n, _, s, r, _ in layers]); c, T, w = head; h = dict(takes="head", at=R(c*size+A(out[0]["shapes"][0]["at"])), size=round(w*size, 4))
    if T[1, 1] < .996: h.update(up=R(T[:, 1]), front=R(T[:, 2]))
    elif abs(T[0, 2]) > .03: h["front"] = R(unit(T[:, 2]*[1, 0, 1]))
    print("head", h); return about, tags(is_, aka, "ground", lt, setting=[setting], sockets={"head": h}), out

# ---------------------------------------------------------------- coat
def flow(rows_):
    """rows_: (point, direction, length, radius, stand) with x >= 0, mirrored. -> f(P) giving the same four, blended by distance."""
    q = []
    for p, d, l, r, s in rows_:
        d = unit(d); q.append((*p, *d, l, r, s))
        if abs(p[0]) > 1e-6: q.append((-p[0], *p[1:], -d[0], *d[1:], l, r, s))
    q = A(q)
    def f(P):
        w = 1/(((P[:, None]-q[None, :, :3])**2).sum(2)+.002)**2; w /= w.sum(1)[:, None]; v = w @ q[:, 3:]
        return v[:, :3], v[:, 3], v[:, 4], v[:, 5]
    return f
def settle(F, P, n=6):
    for _ in range(n): P = P-F.normal(P)*(F(P)*.9)[:, None]
    return P
def scatter(F, fl, seed, cover, skip=None, m=36000):
    """Points spread evenly over the skin of F, as close as the locks there are long and wide."""
    g = np.random.default_rng(seed); lo, hi = bounds(F.sh); P = g.uniform(lo-.02, hi+.02, (m, 3)); P = P[abs(F(P)) < .07]; P = settle(F, P); P = P[abs(F(P)) < .004]; P = P[P[:, 1] > .02]
    if skip is not None: P = P[~skip(P)]
    _, l, r, _ = fl(P); s2 = 2*r*l*(cover(P) if callable(cover) else cover); keep = np.zeros((0, 3)); K = []
    for i, p in enumerate(P):
        if not K or ((P[K]-p)**2).sum(1).min() > s2[i]: K.append(i)
    return P[K]
def pelt(n, F, fl, tone, seed=1, cover=.5, skip=None, jit=13, lift=.30, curl=12, blend=.003, roots=None, vary=(.8, 1.2), prof=LEAF, flat=0):
    """Locks all over F. tone(p, normal, g) -> colour. skip(P) -> mask of bald places (eyes, nose, paws).
    flat: for body feathers and lying hair: how far a lock stands out of the skin, as a share of its radius; what shows is then a low scale with a real edge."""
    g = np.random.default_rng(seed); P = scatter(F, fl, seed, cover, skip) if roots is None else settle(F, A(roots)); m = len(P); D, l, r, s = fl(P); l = l*g.uniform(*vary, m); r = r*g.uniform(.88, 1.14, m)
    a = np.radians(g.normal(0, jit, m)); c = np.radians(g.normal(0, curl, m)); T = (0, .28, .55, .80, 1); N0 = F.normal(P); pts, p = [], P
    for j in range(5):
        N = F.normal(p); off = (-.75*r, (lift-.5)*r, (lift-.42)*r+s*l*.12, (lift-.25)*r+s*l*.42, .02*r+s*l)[j]
        if flat: off = (0, .7, .95, 1, .4)[j]*flat*r-np.maximum(r*prof[j], .010)+s*l*T[j]**2*.5
        q = p+N*off[:, None]; q[:, 1] = np.maximum(q[:, 1], r*prof[j]+.006); pts.append(q)
        if j == 4: break
        d, *_ = fl(p); d = d-N*(d*N).sum(1)[:, None]; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; b = a+c*(j-1); d = d*np.cos(b)[:, None]+np.cross(N, d)*np.sin(b)[:, None]
        p = settle(F, p+d*(l*(T[j+1]-T[j]))[:, None], 3)
    return [spl(f"{n}{i}", [(*pts[j][i], max(.010, r[i]*prof[j])) for j in range(5)], tone(P[i], N0[i], g), blend) for i in range(m)]
def glint(h, x=.30, y=.34, s=.30):
    """A small light spot on the eye made last by h.eye()."""
    D = h.eyes[-1]["children"][0]["size"][0]/2; v = unit([x, y, .9]); h.eyes[-1]["children"].append(ball("glint", R(v*D*1.03), [D*s]*3, "#f2f4f6"))
def pick(g, *c): return c[int(g.integers(len(c)))]
def near(P, *pr):
    """Mask: closer to (x, y, z) than r, both sides."""
    q = A(P).copy(); m = np.zeros(len(q), bool)
    for (p, r) in pr: m |= np.linalg.norm(q-A(p), axis=1) < r
    return m

# ---------------------------------------------------------------- mutt (1 unit = .25 m)
def mutt(kind):
    TAN, TAN2, TAN3, CR, CR2, G1, G2, G3, SK, EAR = "#c79f6e", "#b1875a", "#d9b98c", "#efe3cc", "#dfcba9", "#6f655c", "#544b45", "#8d8072", "#94704c", "#8a6544"
    core = trunk([(1.09, .50, .235), (1.07, .26, .275), (1.10, -.05, .255), (1.14, -.36, .235), (1.16, -.58, .175)], [(1.35, .36, .10), (1.355, .05, .10), (1.355, -.30, .10), (1.31, -.56, .10)], SK, [(.89, .36, .10), (.92, .05, .09), (1.02, -.28, .07)], blend=.06)
    nk = [spl("neck", [(0, 1.18, .40, .245), (0, 1.42, .56, .215), (.01, 1.66, .66, .19)], SK, .08), spl("throat", [(0, 1.00, .58, .15), (0, 1.24, .70, .14), (.01, 1.44, .78, .12)], SK, .08)]
    paw = dict(w=.225, l=.27, h=.125, claw=.014, horn="#3b3029", toe=TAN3)
    if kind == "a":
        legs, claws = gather(foreleg("fl", leg((.13, 1.34, .36), (.17, 1.07, .55), (.17, .86, .36), (.155, .40, .42), (.155, 0, .47)), .085, SK, TAN, paw=paw), foreleg("fr", leg((-.13, 1.34, .36), (-.17, 1.07, .53), (-.17, .86, .32), (-.155, .40, .30), (-.155, 0, .34)), .085, SK, TAN, paw=paw),
                             hindleg("hl", hleg((.13, 1.28, -.40), (.11, 1.10, -.62), (.19, .84, -.34), (.155, .42, -.70), (.155, 0, -.62)), .088, SK, TAN, paw=paw), hindleg("hr", hleg((-.13, 1.28, -.40), (-.11, 1.10, -.62), (-.19, .84, -.38), (-.155, .43, -.80), (-.155, 0, -.74)), .088, SK, TAN, paw=paw))
    else:
        legs, claws = [], []
        for n, s, z in (("fl", 1, .0), ("fr", -1, -.13)):
            legs += [muscle(n+"_blade", (s*.13, 1.34, .32), (s*.17, 1.02, .50), .17, .30, SK, .06), spl(n+"_leg", [(s*.165, 1.02, .42, .12), (s*.17, .84, .36+z*.4, .098), (s*.16, .58, .39+z*.8, .070), (s*.155, .36, .41+z, .066), (s*.155, .12, .42+z, .066)], TAN, .05)]
            a, b = paw_(n, A([s*.155, 0, .47+z]), dict(dict(toes=4, turn=4), **paw), TAN); legs += a; claws += b
        for n, s, z in (("hl", 1, 0), ("hr", -1, -.12)):
            legs += [muscle(n+"_thigh", (s*.12, 1.28, -.44), (s*.18, .84, -.38), .20, .40, SK, .07), spl(n+"_leg", [(s*.18, .92, -.36, .13), (s*.175, .70, -.48+z*.4, .095), (s*.16, .46, -.68+z, .062), (s*.155, .36, -.70+z, .060), (s*.155, .12, -.66+z, .064)], TAN, .05)]
            a, b = paw_(n, A([s*.155, 0, -.61+z]), dict(dict(toes=4, turn=4), **paw), TAN); legs += a; claws += b
    tl = [spl("tail", [(0, 1.32, -.60, .085), (0, 1.47, -.74, .075), (0, 1.70, -.82, .070), (0, 1.92, -.78, .060), (0, 2.06, -.66, .035)], SK, .05)]
    tl[0]["points"] = [R(p) for p in [(0, 1.30, -.58, .095), (0, 1.45, -.74, .105), (0, 1.66, -.84, .120), (0, 1.86, -.82, .110), (0, 2.02, -.72, .08), (0, 2.08, -.60, .04)]]
    # head
    h = Head(SK); at, ro, ln = (.01, 1.70, .56), (4, 20, -4), .80
    h.mass(ball("skull", [0, .07, .32], [.70, .62, .64], SK), ball("brow", [0, .13, .50], [.52, .28, .30], SK, blend=.08), ball("cheek", [.18, -.10, .42], [.34, .40, .42], SK, blend=.10, **M), spl("muzzle", [(0, -.08, .50, .20), (0, -.11, .68, .175), (0, -.11, .82, .145)], TAN3, .07), ball("lips", [.08, -.18, .70], [.22, .20, .32], CR2, blend=.05, **M), spl("chin", [(0, -.26, .46, .13), (0, -.29, .66, .09)], CR2, .05))
    h.eye((.155, .055, .62), 24, .066, .060, -4, iris="#2e1a0e", el=4, brow=.5, pupil=(.72, .72), rim="#241812", sink=-.02, bulge=.52); glint(h)
    hd = h.place(at, ro, ln, .05); W = lambda *p: h.world(p, at, ro, ln); wd = lambda *d: rot(ro) @ A(d)
    eyes_ = [(W(s*.165, .075, .66), .082) for s in (1, -1)]
    nose = grp("Head", [ball("nose", [0, -.055, .935], [.185, .130, .13], "#1d1715"), ball("nostril", [.055, -.065, .995], [.050, .040, .06], "#050403", mode="sub", blend=.008, **M), box("cleft", [0, -.105, .99], [.012, .06, .05], "#050403", mode="sub", blend=.006)], at=R(at), rotate=list(ro), size=ln)
    under = [*core, *nk, *legs, *tl]; F = Hide(under+hd["coat"][:]); inv = lambda p: rot(ro).T @ (A(p)-A(at))/ln
    # flow on the body, in world units; on the head, given in its frame
    B = [((.0, 1.46, .1), (0, -.2, -1), .20, .036, .05), ((.0, 1.44, -.5), (0, -.2, -1), .20, .036, .06), ((.28, 1.15, .1), (0, -.75, -.8), .24, .038, .08), ((.24, 1.15, -.4), (0, -.75, -.7), .24, .038, .08), ((.1, .85, .0), (0, -.5, -1), .22, .036, .22), ((.27, 1.15, .5), (.1, -1, -.35), .24, .038, .10),
         ((.0, 1.15, .80), (0, -1, .05), .26, .040, .12), ((.12, 1.0, .72), (.2, -1, 0), .26, .040, .14), ((.18, 1.45, .55), (.1, -1, -.4), .24, .040, .10), ((0, 1.45, .3), (0, -.3, -1), .22, .038, .08),
         *[((x, .65, z), (0, -1, -.35), .24, .036, .22) for x in (.12, .24) for z in (.25, .45)], *[((x, .28, z), (0, -1, -.15), .18, .032, .20) for x in (.10, .22) for z in (.30, .50)],
         ((.2, .9, -.45), (0, -1, -.4), .23, .037, .10), ((.12, 1.0, -.72), (0, -1, -.35), .25, .038, .20), ((.15, .62, -.60), (0, -1, -.5), .20, .033, .20), *[((x, .28, z), (0, -1, -.1), .18, .032, .20) for x in (.10, .22) for z in (-.82, -.62)],
         ((0, 1.45, -.85), (0, .7, -1), .30, .036, .40), ((0, 1.72, -.94), (0, 1, -.75), .36, .038, .45), ((.10, 1.72, -.84), (.6, 1, -.5), .30, .036, .35), ((0, 1.72, -.72), (0, 1, .1), .20, .034, .15), ((0, 1.98, -.84), (0, 1, -.35), .34, .036, .40), ((.05, 2.10, -.66), (.3, .8, .7), .26, .032, .2)]
    Hd = [((0, .06, .80), (.25, .5, -1), .10, .034, .12), ((0, .08, .68), (.35, .9, -.3), .17, .038, .45), ((.10, -.05, .84), (1, -.7, -.35), .26, .040, .25), ((.17, -.14, .72), (.7, -1, -.3), .38, .044, .25), ((.05, -.20, .86), (.7, -1, .1), .30, .040, .20), ((0, -.36, .66), (0, -1, .25), .38, .044, .30), ((.13, -.34, .54), (.3, -1, .05), .38, .046, .28),
          ((.32, -.12, .48), (.7, -1, -.35), .36, .048, .28), ((.34, .05, .30), (.5, -1, -.4), .30, .048, .15), ((.09, .27, .60), (.55, .30, .55), .24, .040, .40), ((.20, .22, .56), (.9, .0, .3), .22, .038, .35), ((0, .38, .42), (.25, .6, .5), .26, .044, .50), ((.15, .36, .30), (.6, .5, -.3), .26, .046, .40), ((0, .28, .02), (0, -.6, -1), .30, .046, .15), ((.26, .16, .50), (1, -.3, -.4), .24, .040, .20), ((.22, -.3, .3), (.3, -1, -.4), .34, .048, .22)]
    B += [(R(W(s*p[0], *p[1:])), R(wd(s*d[0], *d[1:])), l*ln, r*ln, st) for p, d, l, r, st in Hd for s in (1, -1)]
    q = []
    for p, d, l, r, s in B[:-2*len(Hd)]:
        if kind == "b": l, r = l*1.05, r*.80
        q += [(p, d, l, r, s)]+([((-p[0], *p[1:]), (-d[0], *d[1:]), l, r, s)] if p[0] else [])
    f = _flow_raw(q+B[-2*len(Hd):])
    def tone(p, N, g):
        u = inv(p)
        if u[2] > -.05 and u[1] > -.55 and p[1] > 1.32:                    # head
            if u[2] > .66 or u[1] < -.16: return pick(g, CR, CR2, TAN3)
            if u[1] > .20 and abs(u[0]) < .20: return pick(g, CR2, TAN3, TAN3, CR)
            return pick(g, TAN, TAN3, TAN2)
        if p[2] < -.62 and p[1] > 1.34: return pick(g, TAN, TAN3, TAN2) if p[2] > -.80 or p[1] > 1.85 else pick(g, G1, G2, TAN2)      # tail: dark behind
        if p[2] > .55 and p[1] > .86 and abs(p[0]) < .20: return pick(g, CR, CR, CR2)
        t = p[1]-1.10+.25*max(0, -p[2]-.35)-.9*max(0, p[2]-.42)
        if t > .05 and -.68 < p[2]: return pick(g, G1, G2, G3, G3, "#a08c74") if t > .12 else pick(g, G1, G3, TAN2, "#a08c74")
        return pick(g, TAN, TAN3, TAN2) if p[1] > .5 else pick(g, TAN, TAN3, TAN3)
    ears, efur = [], []
    for s in (1, -1):
        o = lambda x, y, z: (s*x, y, z)
        e = [muscle("root", W(*o(.20, .27, .30)), W(*o(.36, .42, .32)), .11, .20, EAR, .03, out=wd(*o(0, .3, 1))), muscle("flap", W(*o(.32, .43, .33)), W(*o(.50, .08, .44)), .065, .23, EAR, .04, out=wd(*o(.75, .30, .8)), long=1.15)]
        ears += e; E_ = Hide(e); c = W(*o(.41, .26, .38)); fe = _flow_raw([(R(W(*o(.30, .40, .33))), R(wd(*o(.9, .1, .1))), .15, .028, .12), (R(c), R(wd(*o(.35, -1, .25))), .17, .028, .10), (R(W(*o(.5, .08, .44))), R(wd(*o(.2, -1, .2))), .14, .026, .15)])
        efur += pelt(f"ear{s}_", E_, fe, lambda p, N, g: pick(g, EAR, "#6d4d33", TAN2) if p[1] < c[1]+.04 else pick(g, TAN, TAN3, TAN2), 5, .55)
    sad = patches("saddle", under, [patch("back", (0, 1.42, -.10), (.9, .56, 1.15)), patch("flank", (0, 1.18, -.12), (.9, .50, .55))], "#76685a", .008, only=("barrel", "topline", "neck", "fl_blade", "fr_blade", "hl_thigh", "hr_thigh"), blend=.1)
    bib = patches("bib", under, [patch("breast", (0, 1.05, .82), (.42, .62, .50)), patch("throat", (0, 1.36, .88), (.36, .5, .44))], CR2, .010, only=("barrel", "belly", "neck", "throat"), blend=.1)
    skip = lambda P: near(P, *eyes_, (W(0, -.05, .95), .085), ) | (P[:, 1] < .21)
    fur = pelt("fur", F, f, tone, 3, lambda P: np.where((P[:, 2] > .55) & (P[:, 1] > 1.35), .30, np.where(P[:, 1] > 1.44, .30, .44)), skip, vary=(.75, 1.25))
    print("locks", len(fur), len(efur))
    about = "Shaggy little terrier mix, standing: level back, deep chest, straight forelegs, hind legs with a clear hock, short thick neck, head turned a little. Head in its own frame: short square muzzle, folded V ears. Coat: overlapping locks scattered over the whole skin that follow the flow of the fur, long at beard, brows, breeches and the plume of the tail; coloured by place: cream face and chest, grizzled grey saddle, tan legs."
    return pack("mutt", ["dog", "mongrel", "doggy", "stray dog"], about, [("Meat", "meat", inflate(core, -.05, "#a8443c"), .6, 0), ("Fur", "fur", [grp("coat", [*under, *hd["coat"], sad, bib, *ears, *fur, *efur])], .85, 1), ("Skin", "skin", [nose], .4, 0), ("Horn", "horn", claws, .45, 0), ("Eyes", "obsidian", hd["eyes"], .12, 0)], .28, "home", spot([grp("Head", h.F.sh, at=R(at), rotate=list(ro), size=ln)], W(0, .25, .32), ro))
def _flow_raw(q):
    q = A([(*p, *unit(d), l, r, s) for p, d, l, r, s in q])
    def f(P):
        w = 1/(((P[:, None]-q[None, :, :3])**2).sum(2)+.002)**2; w /= w.sum(1)[:, None]; v = w @ q[:, 3:]; return v[:, :3], v[:, 3], v[:, 4], v[:, 5]
    return f

# ---------------------------------------------------------------- racehorse (metres)
def racehorse(kind):
    import he22
    C, C2, BLK, BLK2, MZ, WH, HF = "#b0603a", "#a75a36", "#241b17", "#382a23", "#4c332a", "#eee6d8", "#5a4a3e"
    core = trunk([(1.20, .53, .195), (1.19, .30, .250), (1.20, .0, .265), (1.24, -.28, .250), (1.30, -.50, .230), (1.30, -.67, .150)], [(1.545, .27, .050), (1.505, .10, .055), (1.465, -.12, .075), (1.49, -.38, .095), (1.41, -.65, .080)], C, [(.965, .34, .10), (.97, .08, .115), (1.06, -.22, .10)], blend=.07)
    nk = [spl("neck", [(0, 1.33, .42, .215), (0, 1.52, .66, .155), (.015, 1.73, .84, .112), (.03, 1.88, .935, .092)], C, .09), spl("crest", [(0, 1.56, .34, .055), (0, 1.75, .60, .058), (.015, 1.925, .80, .052), (.03, 1.99, .93, .055)], C, .07),
          spl("throat", [(0, 1.13, .60, .145), (0, 1.36, .77, .112), (.015, 1.58, .89, .082), (.03, 1.74, .975, .072)], C, .07), ball("breast", [.095, 1.13, .675], [.20, .26, .15], C, blend=.05, **M)]
    ht = dict(r=.066, h=.088, horn=HF); hh = dict(ht, horn="#a08562"); t = .076
    J = dict(fl=leg((.11, 1.49, .30), (.165, 1.13, .60), (.165, .92, .40), (.140, .50, .455), (.135, .165, .465), (.135, 0, .555)), fr=leg((-.11, 1.49, .30), (-.165, 1.13, .58), (-.165, .92, .36), (-.140, .50, .355), (-.135, .165, .345), (-.135, 0, .435)),
             hl=hleg((.14, 1.44, -.40), (.115, 1.27, -.71), (.185, .97, -.33), (.145, .56, -.71), (.14, .165, -.68), (.14, 0, -.59)), hr=hleg((-.14, 1.44, -.40), (-.115, 1.27, -.70), (-.185, .97, -.27), (-.145, .55, -.60), (-.14, .165, -.53), (-.14, 0, -.44)))
    legs, horn = gather(foreleg("fl", J["fl"], t, C, BLK, ht), foreleg("fr", J["fr"], t, C, BLK, ht), hindleg("hl", J["hl"], .086, C, BLK, hh), hindleg("hr", J["hr"], .086, C, BLK, hh))
    if kind == "b":        # the big muscles as masses of their own, less blended, instead of folds cut between them
        for s, dz in ((1, 0), (-1, -.02)):
            q = lambda x, y, z: (s*x, y, z+dz)
            legs += [muscle("deltoid", q(.17, 1.36, .30), q(.215, 1.08, .52), .10, .17, C, .035), muscle("triceps_long", q(.17, 1.24, .20), q(.20, .98, .36), .11, .20, C, .035), muscle("pectoral", q(.09, 1.18, .66), q(.13, .94, .50), .12, .16, C, .035),
                     muscle("gluteus", q(.12, 1.46, -.42), q(.17, 1.24, -.56), .14, .26, C, .07), muscle("biceps_fem", q(.15, 1.34, -.60), q(.19, .92, -.46), .12, .20, C, .035), muscle("tensor", q(.16, 1.38, -.28), q(.20, 1.02, -.30), .10, .16, C, .04), muscle("semitend", q(.10, 1.30, -.72), q(.15, .86, -.60), .12, .14, C, .03)]
    h = he22.horse_head(C, MZ); at, ro, ln = (.03, 1.955, .985), (47, 14, 0), .61; glint(h)
    for x in h.coat:
        if x["name"] == "ear": x["children"][1]["points"] = [[p[0], p[1], p[2]*1.12, p[3]*.80] for p in x["children"][1]["points"]]      # thicker rims: too thin ones broke up in the grid
    mass = [x for x in h.coat if x.get("mode", "add") == "add" and x["name"] in ("topline", "middle")]
    h.coat.append(patches("blaze", mass, [patch("star", (0, .24, .26), (.105, .30, .22)), patch("stripe", (0, .14, .52), (.085, .30, .46)), patch("snip", (0, .10, .78), (.06, .20, .20))], WH, .006, blend=.05))
    hd = h.place(at, ro, ln, .05); under = [*core, *nk, *legs]; F = Hide(under); FA = Hide(under+hd["coat"]); W = lambda *p: h.world(p, at, ro, ln)
    socks = patches("socks", [x for x in legs if x["name"][:3] in ("hl_", "hr_")], [patch("l", (.14, .15, -.67), (.24, .42, .34)), patch("r", (-.14, .15, -.53), (.24, .42, .34))], WH, .005, only=("hl_cannon", "hl_sinew", "hl_pastern", "hr_cannon", "hr_sinew", "hr_pastern"), blend=0)
    folds = []; K = C2
    if kind == "a":
        for n, s in (("l", 1), ("r", -1)):
            v = side(s); G = lambda nm, pts, w=.018: groove(n+nm, F, v, pts, [w, w*2, w*2, w] if len(pts) == 4 else [w, w*2, w], K, w*.75, blend=.04)
            folds += [G("_shoulder", [(.36, 1.44), (.50, 1.32), (.60, 1.18), (.60, 1.04)]), G("_triceps", [(.16, 1.26), (.22, 1.10), (.31, .97), (.42, .94)]), G("_blade", [(.30, 1.38), (.38, 1.24), (.44, 1.10)], .013), G("_flank", [(-.24, 1.30), (-.17, 1.14), (-.20, 1.00)]),
                      G("_ham", [(-.58, 1.36), (-.56, 1.16), (-.50, .96), (-.52, .84)]), G("_croup", [(-.28, 1.44), (-.38, 1.34), (-.44, 1.20)], .013), G("_neck", [(.52, 1.42), (.68, 1.56), (.84, 1.74)], .014), G("_gaskin", [(-.50, .84), (-.57, .74), (-.65, .64)], .010)]
    folds += [groove("breast_line", F, front, [(0, 1.30), (0, 1.17), (0, 1.03)], [.010, .018, .010], K, .012, blend=.02)]
    # hair: plaits along the crest, forelock, tail
    ax = wrap([(0, 1.45, .36), (0, 1.62, .62), (.015, 1.80, .82), (.03, 1.93, .93)]); P, N = FA.hits([ax(u, 0) for u in np.linspace(.10, .90, 14)])
    hair = [spl("root", [(*(p-q*.004), .017) for p, q in zip(P, N)], BLK)]
    for i, (p, q) in enumerate(zip(P, N)):
        u = unit(P[min(i+1, 13)]-P[max(i-1, 0)]); hair.append(muscle(f"plait{i}", p+q*.012-u*.018, p+q*.034+u*.020, .034, .042, (BLK, BLK2)[i % 2], .003, out=(1, 0, 0), long=1.35))
    fr = [W(0, .205, .0), W(.0, .215, .10), W(.02, .19, .22), W(.03, .155, .33)]; hair += [spl(f"forelock{i}", [(*(A(p)+A([dx*j/3, 0, 0])), r) for j, (p, r) in enumerate(zip(fr, (.026, .026, .020, .010)))], (BLK, BLK2)[i % 2], .004) for i, dx in enumerate((0, .035, -.03))]
    tc = [spl("dock", [(0, 1.445, -.70, .045), (0, 1.43, -.80, .050), (0, 1.28, -.885, .058), (.005, 1.00, -.92, .066), (.01, .72, -.915, .050), (.01, .56, -.90, .022)], BLK)]
    ft = _flow_raw([((x, y, z), (x*.6, -1, .02), .50, .024, .02 if y > .8 else .06) for y in (1.4, 1.0, .6) for x in (-.06, .06) for z in (-1.0, -.85)])
    hair += tc+pelt("tail", Hide(tc), ft, lambda p, N, g: pick(g, BLK, BLK2, "#2d211c"), 4, .30, jit=5, curl=6, lift=.45)
    # tack: pad, flaps and skirts are the body's own surface, raised and trimmed to an outline
    LE, LE2, LE3, PAD, PAD2, ST = "#5b3623", "#6f4630", "#3f2417", "#b5794c", "#8a5633", "#c3c6ca"
    torso = [x for x in under if x["name"] in ("barrel", "topline", "belly", "neck", "crest", "fl_blade", "fr_blade", "fl_triceps", "fr_triceps", "deltoid", "triceps_long")]
    shell = lambda n, d, c, cuts, **k: grp(n, [grp("skin", inflate(torso, d, c)), *cuts], **k)
    def outline(c, parts): return grp("outline", parts, mode="intersect", blend=.006)
    B_ = lambda y, z, h_, w, c, a=0, r=.5, **k: box("cut", [0, y, z], [1.6, h_, w], c, rotate=[a, 0, 0], round=r, **k)
    def rr(c, y, z, h_, w, a, q, **k):   # rounded rectangle seen from the side: a cross of boxes and four round corners
        kids = [box("a", [0, 0, 0], [1.6, h_, w-2*q], c), box("b", [0, 0, 0], [1.6, h_-2*q, w], c)]+[cyl(f"c{i}", [0, sy*(h_/2-q), sz*(w/2-q)], q, 1.6, c, axis="x") for i, (sy, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
        return grp("outline", kids, at=[0, y, z], rotate=[a, 0, 0], **k)
    pad = [shell("pad", .020, PAD, [rr(PAD, 1.39, .035, .56, .62, -6, .11, mode="intersect", blend=.008)]), shell("binding", .027, PAD2, [rr(PAD2, 1.39, .035, .57, .63, -6, .115, mode="intersect", blend=.006), rr(PAD2, 1.39, .035, .52, .58, -6, .095, mode="sub", blend=.004)])]
    flap = [shell("flap", .040, LE, [rr(LE, 1.33, .13, .50, .30, 10, .11, mode="intersect", blend=.010)]), shell("knee_roll", .055, LE2, [rr(LE2, 1.33, .13, .46, .26, 10, .10, mode="intersect", blend=.012), rr(LE2, 1.33, .070, .60, .27, 10, .10, mode="sub", blend=.012)]),
            shell("skirt", .056, LE2, [rr(LE2, 1.52, .075, .24, .27, 4, .10, mode="intersect", blend=.010)])]
    top = lambda z: F.hits([over(0, z)])[0][0][1]
    ZS = [(.27, .048, .066, .085, .020), (.225, .060, .080, .095, .024), (.17, .075, .070, .090, .026), (.11, .095, .054, .080, .028), (.05, .112, .046, .075, .028), (-.01, .130, .045, .075, .028), (-.07, .145, .053, .080, .028), (-.13, .155, .072, .090, .026), (-.18, .152, .094, .100, .022), (-.205, .140, .104, .095, .017)]
    zz = np.linspace(.27, -.205, 21); ZF = [[np.interp(-z, [-q[0] for q in ZS], [q[i] for q in ZS]) for i in range(5)] for z in zz]
    seat = [spl(f"seat{i}", [(x*w, top(z)+up-(dr+.035)*abs(x)**2.4, z+.03*x*x*(z < -.1), r) for x in (-1, -.6, 0, .6, 1)], LE, .02 if i else 0) for i, (z, w, up, dr, r) in enumerate(ZF)]
    seat += [spl("cantle_welt", [(x*.146, top(-.2)+.124-.095*abs(x)**2.4, -.214+.03*x*x, .0105) for x in (-1, -.6, 0, .6, 1)], LE3), spl("pommel_welt", [(x*.050, top(.28)+.086-.085*abs(x)**2.4, .284, .0105) for x in (-1, -.5, 0, .5, 1)], LE3), muscle("lining", (0, top(.2)+.02, .22), (0, top(-.15)+.02, -.16), .13, .07, LE, .03, long=1.0)]
    torso = [x for x in torso if x["name"] in ("barrel", "topline", "belly")]; girth = [shell("girth", .026, LE2, [box("strap", [0, .85, .185], [1.6, .86, .095], LE2, mode="intersect")]), shell("girth_edge", .033, LE3, [box("strap", [0, .85, .185], [1.6, .86, .030], LE3, mode="intersect")])]
    irons, straps = [], []
    for s in (1, -1):
        FS = Hide(inflate(torso, .058, LE)); pp, nn = FS.hits([side(s)(z, y) for z, y in ((.12, 1.46), (.125, 1.34), (.13, 1.22), (.135, 1.10))]); lo = pp[-1]; x = lo[0]+s*.016
        for j, dz in enumerate((-.009, .009)): straps.append(spl(f"leather{s}{j}", [(p[0]+s*.004, p[1], p[2]+dz, .012) for p in pp]+[(x, .98, .137+dz, .012)], LE2))
        straps.append(box(f"buckle{s}", [pp[1][0]+s*.012, 1.345, .125], [.016, .036, .044], LE3, round=.3))
        irons.append(grp(f"iron{s}", [grp("bow", [S("cylinder", "o", [0, 0, 0], [.160, .024, .130], ST, axis="x", round=.4), S("cylinder", "i", [0, -.004, 0], [.128, .1, .100], ST, axis="x", mode="sub"), box("low", [0, -.082, 0], [.2, .06, .3], ST, mode="sub")]), box("tread", [0, -.055, 0], [.052, .016, .124], ST, round=.4), box("eye", [0, .084, 0], [.022, .026, .040], ST, round=.3)], at=[x, .915, .137], rotate=[0, s*12, 0]))
    # bridle, in the head's frame
    HF_ = h.F; nose = wrap([(0, -.05, .0), (0, -.05, .95)]); w = .021; rg = lambda n, u, tilt=0, ww=w: lay(n, HF_, nose, [(u+tilt*math.cos(math.radians(a)), a) for a in range(0, 390, 30)], ww, ww*.25, LE3)
    br = [rg("noseband", .63, .03), rg("headpiece", .13, -.09), lay("cheekpiece", HF_, side(), [(.09, .06), (.28, -.02), (.52, -.06), (.80, -.085)], w, w*.25, LE3, mirror="x"), lay("browband", HF_, front, [(-.135, .13), (-.08, .19), (0, .215), (.08, .19), (.135, .13)], w, w*.25, LE2)]
    bp = HF_.hits([side(1)(.84, -.095)])[0][0]; bx = bp[0]+.020
    ringb = grp("bit", [cyl("o", [0, 0, 0], .064, .026, ST, axis="x", round=.4), cyl("i", [0, 0, 0], .042, .1, ST, axis="x", mode="sub")], at=R([bx, bp[1]-.02, .84]), mirror="x")
    rein = []
    for s in (1, -1):
        a0 = W(s*(bx+.002), bp[1]-.075, .80); nkp, nkn = F.hits([side(s)(z, y) for z, y in ((.74, 1.50), (.58, 1.52), (.42, 1.56))]); e = F.hits([over(s*.03, .33)])[0][0]
        mid = mix(a0, nkp[0], .5)+A([s*.012, -.055, 0]); rein.append(spl(f"rein{s}", [(*a0, .0105), (*mid, .0105), *[(*(p+q*.007), .0105) for p, q in zip(nkp, nkn)], (*(e+A([0, .008, 0])), .0105)], LE3))
    HG = lambda n, k: grp(n, k, at=R(at), rotate=list(ro), size=ln)
    about = "Thoroughbred standing square: deep girth, tucked flank, long arched neck, lean head, long legs with real knees, hocks, tendons and sloping pasterns. Coat in blended masses with folds between the big muscles, black points, blaze, two white hind socks. Added: plaited mane, long tail of hanging locks. Tack: pad, flaps and skirts are the body's surface raised and trimmed to a side outline; a dipped seat between pommel and cantle, girth, stirrups, bridle and reins."
    return pack("racehorse", ["race horse", "horse", "thoroughbred"], about, [("Meat", "meat", inflate(core, -.03, "#a8443c"), .6, 0), ("Fur", "fur", [grp("coat", [*under, *hd["coat"], socks, *folds])], .7, 1), ("Horn", "horn", horn, .45, 0), ("Eyes", "obsidian", hd["eyes"], .1, 0), ("Hair", "hair", hair, .7, 0),
        ("Cotton", "cotton", pad, .9, 0), ("Leather", "leather", [*flap, *seat, *girth, *straps, HG("bridle", br), *rein], .5, 0), ("Steel", "steel", [*irons, HG("bits", [ringb])], .3, 0)], 1, "farm", spot([grp("Head", h.F.sh, at=R(at), rotate=list(ro), size=ln)], W(0, .165, .14), (18, 14, 0)))

# ---------------------------------------------------------------- birds: side view measured in the picture, points as (z, y)
PLUME = (.70, 1, 1.04, .86, .42)
def feather(n, a, b, w, N, c, th=.034, fringe=None, tip=None, bars=None, shaft=None, point=0):
    """Flat feather from a to b, w wide, N its outer side. fringe: colour of a rim that shows round the vane; tip: (colour, length); bars: (colour, count, width, from, to as shares of the length)."""
    a, b, N = A(a), A(b), A(N); T = unit(b-a); N = unit(N-T*(N@T)); l = np.linalg.norm(b-a); rt = euler(np.column_stack([np.cross(N, T), N, T])); H_ = l/2
    plate = lambda nm, d, col, up=0, **k: box(nm, [0, up, 0], [w+2*d, th, l+2*d], col, bevel=1, round=.25, **k)
    kids = [plate("vane", 0, c)]
    if fringe: kids = [plate("fringe", 0, fringe), plate("vane", -.014, c, .010)]
    if shaft: kids.append(box("shaft", [0, th*.5+.004, -l*.04], [.014, .012, l*.90], shaft, round=.5))
    if bars: col, m, bw, f0, f1 = bars; st = l*(f1-f0)/max(1, m-1); kids.append(grp("bars", [box("bar", [0, .008, l*((f0+f1)/2-.5)], [w*2, th, bw], col, repeat=lin(1, 1, m, 0, 0, st), rotate=[0, 0, 0]), plate("trim", .002, col, .008, mode="intersect")]))
    if tip: kids.append(grp("tip", [plate("end", .003, tip[0], .010), box("trim", [0, 0, l/2], [w*3, 1, tip[1]*2], tip[0], mode="intersect")]))
    return grp(n, kids, at=R((a+b)/2), rotate=rt)
class Wing:
    """Folded wing: u runs from the shoulder S to the tip T, v across it towards the back; fx: half width of the bird there. q(u, v, lift) -> point, outer normal, for the side sg."""
    def __init__(s, S_, T, fx, F, bow=.9):
        s.S, s.T, s.fx, s.bow = A(S_), A(T), fx, bow; s.d = s.T-s.S; s.L = np.linalg.norm(s.d); e = s.d/s.L; s.n = A([-e[1], e[0]]); s.n = s.n if s.n[1] > 0 else -s.n
        # the inner half lies on the body: its half width there on a grid, smoothed, running over into fx towards the tip
        s.U, s.V = np.linspace(-.1, 1.1, 25), np.linspace(-.25, .25, 11); G = A([[F.hits([side(1)(*(s.S+s.d*u+s.n*v))])[0][0][0] if u < .85 else 0 for v in s.V] for u in s.U])
        for i, u in enumerate(s.U):
            t = np.clip((u-.40)/.35, 0, 1); G[i] = G[i]*(1-t)+t*A([np.interp(u, *s.fx)-s.bow*max(0, v+.06)**2-.5*min(0, v+.12)**2 for v in s.V])
        for _ in range(3): Q = np.pad(G, 1, mode="edge"); G = (Q[1:-1, 1:-1]*2+Q[:-2, 1:-1]+Q[2:, 1:-1]+Q[1:-1, :-2]+Q[1:-1, 2:])/6
        s.G = G
    def raw(s, u, v):
        p = s.S+s.d*u+s.n*v; i = np.clip((u-s.U[0])/(s.U[1]-s.U[0]), 0, 23.999); j = np.clip((v-s.V[0])/(s.V[1]-s.V[0]), 0, 9.999); a, b = int(i), int(j); f, g = i-a, j-b; G = s.G
        return A([(G[a, b]*(1-f)+G[a+1, b]*f)*(1-g)+(G[a, b+1]*(1-f)+G[a+1, b+1]*f)*g, p[1], p[0]])
    def q(s, u, v, lift=0, sg=1):
        e = .01; a = s.raw(u+e, v)-s.raw(u-e, v); b = s.raw(u, v+e)-s.raw(u, v-e); N = np.cross(a, b); N = N if N[0] > 0 else -N; N = unit(N); p = s.raw(u, v)+N*lift; m = A([sg, 1, 1]); return p*m, N*m
    def f(s, n, a, b, w, lift, c, sg, twist=.12, **k):
        """Feather between two (u, v); lift: how far above the wing its root and tip lie."""
        (p, N), (q, _) = s.q(*a, lift[0], sg), s.q(*b, lift[1], sg); D = unit(q-p); N = unit(N+np.cross(D, N)*twist*sg); return feather(n, p, q, w, N, c, **k)
def foot(n, at, heading, toe, r, c, claw, perch=None):
    """Three toes forward, one back; on a perch (axis direction, radius) they wrap round it. at: the ankle end of the foot, above the ground or on top of the perch."""
    out, cl = [ball(n+"_pad", R(at), [r*3, r*2.2, r*3], c, blend=r*.6)], []
    for i, (a, l) in enumerate(((-32, .86), (2, 1), (34, .88), (180, .72))):
        g = math.radians(heading+a); d = A([math.sin(g), 0, math.cos(g)]); l *= toe
        if perch is None:
            pts = [(*A(at), r), (*(A(at)+d*l*.35+A([0, r*.7, 0])), r*.95), (*(A(at)+d*l*.72+A([0, 0, 0])), r*.86), (*(A(at)*[1, 0, 1]+d*l+A([0, r*.8, 0])), r*.72)]; e = A(pts[-1][:3]); cl.append(spl(f"{n}_claw{i}", [(*(e-d*.01), r*.62), (*(e+d*r*1.8+A([0, r*.5, 0])), r*.46), (*(e+d*r*3.2-A([0, r*.35, 0])), .010)], claw))
        else:
            ax, pr = unit(perch[0]), perch[1]; o = A(at)-A([0, pr+r*.8, 0]); up = unit(A([0, 1., 0])-ax*ax[1]); sd = np.cross(ax, up); sd = sd if sd@d > 0 else -sd; al = ax*(ax@d); q = pr+r*.75
            P = lambda t, f_: o+up*q*math.cos(t)+sd*q*math.sin(t)+al*l*f_
            pts = [(*P(t, f_), rr) for t, f_, rr in ((0, 0, r), (.65, .4, r), (1.3, .75, r*.92), (1.95, 1, r*.78))]; cl.append(spl(f"{n}_claw{i}", [(*P(1.9, 1), r*.6), (*P(2.25, 1.05), r*.42), (*(P(2.6, 1.1)), .010)], claw))
        out.append(spl(f"{n}_toe{i}", pts, c, r*.3))
    return out, cl
def bird_eye(F, z, y, r, c="#0c0b0c", ring=None, sink=.40):
    P, N = F.hits([side(1)(z, y)]); P, N = P[0], N[0]; c0 = P-N*r*sink; T = euler(rot(frame(N, (0, 1, 0)))); eye = [ball("eyeball", R(c0), [2*r]*3, c, mirror="x"), ball("glint", R(c0+unit(N+A([0, .55, .35]))*r*.93), [r*.42]*3, "#f4f6f8", mirror="x")]
    q = r*1.10; return eye, [grp("lid", [spl("ring", [(q*math.cos(t), q*.94*math.sin(t), -r*.02, max(.0125, r*.17)) for t in np.linspace(0, 2*math.pi, 11)], ring)], at=R(c0+N*r*.38), rotate=T, mirror="x")] if ring else []
def seg(P, *pts):
    """Distance in the side view from points to a polyline of (z, y)."""
    d = np.full(len(P), 9.); q = P[:, [2, 1]]
    for a, b in zip(pts, pts[1:]): a, b = A(a), A(b); t = np.clip(((q-a)@(b-a))/((b-a)@(b-a)), 0, 1); d = np.minimum(d, np.linalg.norm(q-a-t[:, None]*(b-a), axis=1))
    return d

def blue_jay(kind):
    GV, GV2, BL, BL2, CY, CY2, WH, WH2, BF, INK, DK, LEGC = "#8f9ed0", "#7f8fc6", "#5577d6", "#4666c4", "#4d9ddb", "#3b86c6", "#f3f2ee", "#e2dfd8", "#d5cbbd", "#15161c", "#3f4757", "#2d2c31"
    Y0 = 1.10; sh = lambda p: (p[0], p[1]+Y0)
    body = [spl("torso", [(0, .60, .22, .25), (0, .36, .19, .32), (0, .11, .07, .36), (0, -.07, -.14, .31), (0, -.21, -.38, .21), (0, -.32, -.60, .13)], WH2), spl("breast", [(0, .46, .33, .20), (0, .20, .28, .25)], BF, .12), ball("head", [0, .86, .30], [.54, .48, .54], WH, blend=.10), spl("nape", [(0, .90, .16, .16), (0, .62, .07, .20), (0, .34, -.06, .25)], GV, .10)]
    for x in body:
        if "points" in x: x["points"] = [[p[0], round(p[1]+Y0, 4), *p[2:]] for p in x["points"]]
        else: x["at"][1] += Y0
    F = Hide(body)
    band = [sh(p) for p in ((.02, 1.00), (.06, .86), (.10, .72), (.16, .63), (.30, .50), (.52, .41))]
    def zone(p):
        P = A(p)[None]; z, y = p[2], p[1]-Y0; dy, dz = y-.86, z-.307
        if seg(P, *band)[0] < .050 and y > .36: return "ink"
        if seg(P, sh((.10, .87)), sh((.31, .885)), sh((.50, .84)))[0] < .030 and y > .8: return "ink"
        front_ = z > np.interp(y, [.36, .50, .63, .72, .86, 1.0], [.62, .30, .16, .10, .06, .02])
        if y > .44 and front_: return "crown" if dy > .125-.12*max(0, dz) else "white"
        k = (z-.21)*-.747+(y-.52)*.665                       # above or below the axis of the body
        if k > (.05 if y > .3 else .10 if abs(p[0]) < .20 else .24) or (y > .5 and not front_): return "back"
        return "breast" if y > .16 else "belly"
    COL = dict(ink=(INK, "#1f2028"), crown=(BL, BL2, "#6484df"), white=(WH, WH2), back=(GV, GV2, "#9aa8d6"), breast=("#d9d6d6", "#cbc8cc", WH2), belly=(WH2, BF, WH))
    tone = lambda p, N, g: pick(g, *COL[zone(p)])
    fl = _flow_raw([((x, y+Y0, z), d, l, r, st) for x in (-.25, 0, .25) for (y, z, d, l, r, st) in ((.95, .45, (0, .5, -1), .10, .034, .03), (1.05, .25, (0, .2, -1), .13, .038, .05), (.80, .42, (0, -.7, -.8), .11, .036, .02), (.72, .25, (0, -1, -.7), .13, .040, .02), (.55, .40, (0, -1, -.15), .17, .048, .03), (.25, .45, (0, -1, -.35), .20, .056, .03), (-.10, .25, (0, -.6, -1), .22, .058, .03), (-.3, -.25, (0, -.3, -1), .24, .060, .06), (.55, -.05, (0, -1, -.8), .19, .054, .02), (.2, -.30, (0, -.85, -.8), .22, .060, .02), (-.2, -.6, (0, -.7, -.9), .24, .058, .05))])
    W_ = Wing(sh((.26, .34)), sh((-.98, -.36)), ([0, .15, .35, .6, .85, 1], [.30, .375, .375, .28, .17, .11]), F)
    inwing = lambda P: ((lambda u, v: (u > .20) & (u < 1) & (abs(v+.01) < .12))(*(lambda q: (q@W_.d/W_.L**2, q@W_.n))(P[:, [2, 1]]-W_.S))) & (abs(P[:, 0]) > .12)
    P_e = F.hits([side(1)(.313, Y0+.885)])[0][0]; bald = lambda P: near(P, (P_e, .075), (P_e*[-1, 1, 1], .075), ((0, Y0+.83, .56), .10)) | inwing(P)
    skin = [grp("skin", body)]; fl2 = lambda P: (lambda d, l, r, st: (d, l*np.where(P[:, 1] > Y0+.6, 1, 1.15), r*np.where(P[:, 1] > Y0+.6, 1.15, 1.7), st))(*fl(P)); inky = lambda P: np.array([zone(q) == "ink" for q in P], bool) | (seg(P, *band) < .085) & (P[:, 1] > Y0+.36)
    if True:        # smooth body in clean colour fields with stepped edges; feathers only where the fields meet and along the flank
        cut = lambda n, c, d, ks: grp(n, [grp("skin", inflate(body, d, c)), grp("field", ks, mode="intersect", blend=.012)])
        ext = lambda n, pts, w, c: grp(n, [spl(f"s{i}", [(x, y+Y0, z, w) for z, y in pts], c) for i, x in enumerate(np.linspace(-.42, .42, 25))])
        coat = [cut("back", GV, .008, [ball("b", [0, .36+Y0, -.44], [1.4, 1.62, .68], GV, rotate=[-41, 0, 0])]), cut("face", WH, .010, [ball("f", [0, .70+Y0, .46], [1, .56, .62], WH), ball("brow", [0, .93+Y0, .40], [1, .18, .40], WH, blend=.03)]), cut("crown", BL, .016, [ball("c", [0, 1.13+Y0, .27], [1, .30, .66], BL, rotate=[-14, 0, 0])]),
                cut("band", INK, .034, [ext("line", [(p[0], p[1]-Y0) for p in band], .046, INK)]), cut("lore", INK, .024, [ext("line", [(.10, .87), (.31, .885), (.47, .85)], .023, INK)])]
        coat += pelt("plume", F, fl2, tone, 2, .30, lambda P: bald(P) | inky(P) | ((P[:, 1] > Y0+.45) & ((kind == "b") | (P[:, 2] > np.interp(P[:, 1]-Y0, [.45, .63, .86, 1.0], [.30, .12, .0, -.1])))), jit=4, curl=4, prof=PLUME, blend=.003, flat=.17)
    # crest: long narrow plumes fanned from forehead to nape, all sweeping back
    crest = [spl("crest_root", [(0, 1.04+Y0, .47, .055), (0, 1.09+Y0, .32, .115), (0, 1.08+Y0, .16, .11), (0, 1.14+Y0, .04, .05)], BL, .03)]
    for i, (z, y, tz, ty, r) in enumerate(((.44, 1.06, .16, 1.24, .040), (.38, 1.12, .06, 1.33, .046), (.30, 1.15, -.04, 1.37, .048), (.24, 1.15, -.10, 1.31, .046), (.18, 1.12, -.12, 1.23, .044), (.14, 1.05, -.13, 1.13, .042))):
        for x in ((0, .055, -.055) if i in (1, 2, 3) else (0, .04, -.04)): crest.append(spl(f"crest{i}_{x}", [(x*1.4, y-.03+Y0-abs(x)*.6, z, r), (x*1.5, (y*.55+ty*.45)+.025+Y0-abs(x)*.7, z*.5+tz*.5, r*.95), (x*.9, ty+Y0-abs(x)*1.3, tz+abs(x)*.5, .012)], (BL, BL2, "#6a8ae4")[(i+int(x*100)) % 3], .006))
    wings = []
    for sg in (1, -1):
        f = lambda n, a, b, w, up, c, **k: wings.append(W_.f(n, a, b, w, up, c, sg, **k)); 
        wings.append(muscle("wing_mass", W_.q(.10, .0, -.03, sg)[0], W_.q(.66, .0, -.03, sg)[0], .11, .32, CY2, 0, out=W_.q(.4, 0, 0, sg)[1], long=1.1))
        for i in range(5): f(f"primary{i}", (.42, -.09+.012*i), (.86+.035*i, -.085+.022*i), .085, (-.02+.005*i, .0+.006*i), DK, fringe="#5f7fae" if i % 2 else "#6b7384", shaft=INK)
        for i in range(6): f(f"secondary{i}", (.24, -.135+.040*i), (.70+.022*i, -.135+.040*i), .078, (.012+.006*i, .012+.007*i), (CY, CY2)[i % 2], tip=(WH, .045) if i > 2 else None, bars=(INK, 5, .016, .35, .85) if i > 1 else None, shaft=DK)
        for i in range(3): f(f"tertial{i}", (.26, .105+.035*i), (.74-.10*i, .10+.040*i), .115, (.050+.008*i, .040+.01*i), (CY, CY2, CY)[i], tip=(WH, .06), bars=(INK, 5, .026, .30, .82), shaft=DK)
        for i in range(6): f(f"greater{i}", (.15+.012*i, -.14+.052*i), (.375+.012*i, -.14+.052*i), .072, (.040+.004*i, .040+.004*i), BL2 if i % 2 else CY, tip=(WH, .060), bars=(INK, 2, .018, .45, .68))
        for i in range(6): f(f"median{i}", (.03+.012*i, -.13+.055*i), (.225+.012*i, -.13+.055*i), .078, (.040+.004*i, .056+.004*i), (BL, GV2, BL)[i % 3], fringe=GV)
        for i in range(5): f(f"scapular{i}", (-.03+.055*i, .12+.012*i), (.24+.075*i, .185-.004*i), .130, (.035+.006*i, .050+.005*i), (GV, GV2)[i % 2], fringe="#a3b0da")
    # tail: long, narrow, stepped at the end; the middle pair lies on top
    TB, TT = A([0, -.24+Y0, -.50]), A([0, -1.00+Y0, -1.40]); D = unit(TT-TB); N = unit(A([0, 1., 0])-D*D[1]); tail = [spl("tail_root", [(0, -.20+Y0, -.40, .19), (0, -.36+Y0, -.64, .12), (0, -.50+Y0, -.80, .05)], WH2, .05)]
    for i in range(4):
        for sg in (1, -1): b = TB+(TT-TB)*(1-.055*i)+A([sg*(.045+.062*i), 0, 0])-N*.020*i; a = TB+A([sg*(.03+.022*i), 0, 0])-N*.020*i; tail.append(feather(f"tail{i}{sg}", a+N*.004*sg, b+N*.004*sg, .135, N+A([sg*.10, 0, 0]), (CY, CY2)[i % 2], th=.036, tip=(WH, .07 if i else .035), bars=(INK, 7, .030, .30, .88), shaft=INK))
    cov = [feather(f"cover{i}", TB+A([x, .03, .16]), TB+(TT-TB)*.24+A([x*1.2, .03, 0]), .15, N, (GV, GV2)[i % 2], fringe="#a3b0da") for i, x in enumerate((-.09, .09, 0))]
    eyes, lid = bird_eye(F, .313, Y0+.885, .060, ring="#24262d", sink=.35)
    bk = lambda y, z: (0, y+Y0, z)
    beak = [grp("beak", [spl("upper", [(*bk(.855, .47), .095), (*bk(.862, .56), .072), (*bk(.842, .70), .038), (*bk(.800, .80), .011)], "#2b2d34"), spl("lower", [(*bk(.800, .48), .062), (*bk(.800, .60), .044), (*bk(.800, .74), .014)], "#3a3d46", .01), box("gape", [0, .814+Y0, .66], [.5, .010, .40], "#08080a", mode="sub", rotate=[2, 0, 0])]),
            *[spl(f"bristle{i}", [(*bk(.86+.02*i, .47), .020), (*bk(.868+.012*i, .54), .017), (*bk(.862+.006*i, .60), .010)], INK, .01) for i in range(2)]]
    # the branch: a tripod of three forks that stands by itself; feet on the main limb
    b0, b1 = A([-.62, .085, -.14]), A([.62, .72, .36]); at_ = lambda t: b0+(b1-b0)*t; ax = unit(b1-b0); BK, BK2, CUT = "#80634a", "#66503c", "#c8a87e"; br = .074
    limb = [spl("limb", [(*at_(-.10), .086), (*(at_(.22)+A([0, .012, 0])), .078), (*at_(.5), br), (*(at_(.78)-A([0, .01, 0])), .070), (*at_(1.08), .058)], BK), spl("prop", [(*at_(.80), .058), (*(at_(.80)*.45+A([.44, .0, .62])*.55), .052), (.46, .048, .66, .046)], BK, .04), spl("prop2", [(*at_(.66), .056), (*(at_(.66)*.5+A([.42, .02, -.36])*.5+A([.02, .03, 0])), .050), (.44, .046, -.42, .044)], BK, .04), spl("stub", [(*at_(.94), .048), (*(at_(.94)+A([-.05, .17, .02])), .036)], BK, .03),
            *[ball(f"knot{i}", R(at_(t)+A(d)), [.17, .15, .15], BK2, blend=.04) for i, (t, d) in enumerate(((.12, (0, .04, .04)), (.66, (.02, -.03, .02))))]]
    BF_ = Hide(limb); vb = wrap([at_(-.05), at_(.5), at_(1.05)]); limb += [groove(f"bark{i}", BF_, vb, [(t, a), (t+.09, a+14), (t+.2, a+4)], [.010, .014, .010], "#4c3a2b", .012) for i, (t, a) in enumerate(((.02, 30), (.10, 110), (.05, 200), (.12, 290), (.36, 150), (.40, 230), (.55, 60), (.62, 170), (.74, 20), (.70, 285)))]
    limb += [grp("sawn", [cyl("face", [0, 0, 0], r, .02, CUT, round=.2), cyl("heart", [0, .004, 0], r*.45, .02, "#a5835c", round=.2)], at=R(p), rotate=euler(np.column_stack([unit(np.cross(d, (0, 0, 1.))), d, np.cross(unit(np.cross(d, (0, 0, 1.))), d)]))) for p, d, r in ((at_(1.08)+ax*.046, ax, .052), (at_(-.10)-ax*.070, -ax, .070))]
    limb.append(box("ground", [0, -.5, 0], [6, 1, 6], BK2, mode="sub"))
    legs, claws = [], []
    for n, t, hip in (("r", .335, (-.17, -.16+Y0, -.12)), ("l", .565, (.17, -.12+Y0, .06))):
        q = at_(t); a = q+A([0, br+.030, 0]); hip = A(hip); kn = hip*.42+a*.58+A([0, .03, -.13])
        legs += [spl(f"tarsus_{n}", [(*hip, .050), (*kn, .036), (*mix(kn, a, .5), .029), (*a, .032)], LEGC)]; t_, c_ = foot("foot_"+n, a, -8, .27, .030, LEGC, "#1a191d", (ax, br)); legs += t_; claws += c_
        coat += [spl(f"thigh_{n}", [(*(hip+A([0, .16, .04])), .15), (*(hip+A([0, .02, .0])), .12), (*mix(hip, kn, .55), .055)], WH2, .05)]
    about = "Blue jay leaning forward at 45 degrees, measured from the side view: slender torso, round head, long stout bill, swept crest. Folded wings as rows of flat feathers with real edges (primaries, secondaries, tertials, two rows of coverts, scapulars) with black bars and white tips, long graduated barred tail, black necklace and eye line. It grips a short forked branch that stands on its own three ends."
    return pack("jay", ["blue jay", "bluejay", "bird"], about, [("Meat", "poultry", inflate(body, -.05, "#a8443c"), .6, 0), ("Feather", "feather", [grp("plumage", [*skin, *coat, *lid, *crest, *cov]), grp("wings", wings), grp("tail", tail)], .75, 1), ("Horn", "horn", [*beak, *legs, *claws], .4, 0), ("Eyes", "obsidian", eyes, .08, 0), ("Wood", "wood", limb, .9, 0)], .105, "forest", spot(body, (0, Y0+1.0, .28), (0, 0, 0)))

def nightingale(kind):
    B1, B2, B3, RU, RU2, BUFF, PALE, WH, PK, DK = "#a5764a", "#94673f", "#b48659", "#a9602f", "#8f4d24", "#d8b88f", "#ead9bd", "#f1e8d6", "#c98a72", "#5b3d25"
    body = [spl("torso", [(0, 1.42, .90, .27), (0, 1.17, .80, .36), (0, .90, .58, .41), (0, .72, .30, .34), (0, .62, .04, .21), (0, .56, -.18, .12)], BUFF), ball("breast", [0, 1.06, .82], [.68, .64, .58], BUFF, blend=.12), ball("head", [0, 1.56, .95], [.52, .55, .60], BUFF, blend=.12), spl("nape", [(0, 1.60, .78, .20), (0, 1.34, .56, .24), (0, 1.08, .30, .24)], BUFF, .12)]
    F = Hide(body)
    def tone(p, N, g):
        z, y = p[2], p[1]; dy, dz = y-1.55, z-.92
        if y > 1.30 and z > .55:
            if dy > .03-.10*dz: return pick(g, B1, "#9d6f44", "#a9703f")
            if dz > -.05 and dy < -.05: return pick(g, PALE, WH)
            return pick(g, B3, "#bf9468") if dz < .05 else pick(g, BUFF, B3)
        k = (z-.80)*-.55+(y-1.17)*.83
        if k > .06: return pick(g, B1, B2, B3)
        return pick(g, BUFF, "#d2b088", "#dec09a") if y > .98 and z > .75 else pick(g, "#d6b68e", BUFF, "#e0c5a0") if k > -.12 else pick(g, PALE, "#eee0c8", "#e4d0b0")
    fl = _flow_raw([((x, y, z), d, l, r, st) for x in (-.25, 0, .25) for (y, z, d, l, r, st) in ((1.68, 1.10, (0, .6, -1), .10, .034, .01), (1.82, .92, (0, 0, -1), .13, .038, .01), (1.45, 1.10, (0, -.7, -.8), .11, .036, .02), (1.5, .75, (0, -.8, -.9), .14, .040, .01), (1.30, 1.05, (0, -1, -.1), .16, .046, .02), (1.0, 1.15, (0, -1, -.4), .20, .056, .02), (.6, .75, (0, -.5, -1), .23, .060, .02), (.45, .3, (0, .0, -1), .24, .060, .05), (1.25, .45, (0, -.8, -1), .19, .054, .01), (.95, .1, (0, -.7, -1), .22, .060, .02), (.6, -.2, (0, -.4, -1), .24, .056, .04))])
    W_ = Wing((.72, 1.17), (-.44, .60), ([0, .15, .35, .6, .85, 1], [.355, .415, .400, .30, .18, .11]), F)
    inwing = lambda P: ((lambda u, v: (u > .20) & (u < 1) & (abs(v+.01) < .12))(*(lambda q: (q@W_.d/W_.L**2, q@W_.n))(P[:, [2, 1]]-W_.S))) & (abs(P[:, 0]) > .12)
    fl2 = lambda P: (lambda d, l, r, st: (d, l*np.where(P[:, 1] > 1.3, 1, 1.15), r*np.where(P[:, 1] > 1.3, 1.2, 1.7), st))(*fl(P))
    P_e = F.hits([side(1)(.985, 1.615)])[0][0]; bald = lambda P: near(P, (P_e, .085), (P_e*[-1, 1, 1], .085), ((0, 1.585, 1.26), .09)) | inwing(P)
    cut = lambda n, c, d, ks: grp(n, [grp("skin", inflate(body, d, c)), grp("field", ks, mode="intersect", blend=.02)])
    coat = [cut("back", B1, .008, [ball("b", [0, 1.42, .20], [1.4, 1.02, 1.75], B1, rotate=[-34, 0, 0]), ball("cap", [0, 1.80, .95], [1.4, .54, 1.2], B1, blend=.05)])]
    if kind == "a": coat += pelt("plume", F, fl2, tone, 2, .30, bald, jit=4, curl=4, prof=PLUME, blend=.003, flat=.17)
    else:
        coat += [cut("belly", PALE, .008, [ball("b", [0, .50, .55], [1.4, .62, 1.4], PALE, rotate=[-20, 0, 0])]), cut("throat", WH, .009, [ball("t", [0, 1.40, 1.18], [.7, .32, .34], WH)])]
        coat += pelt("plume", F, fl2, tone, 2, .42, lambda P: bald(P) | (P[:, 1] > 1.40), jit=5, curl=5, prof=PLUME, blend=.010, flat=.10)
    wings = []
    for sg in (1, -1):
        f = lambda n, a, b, w, up, c, **k: wings.append(W_.f(n, a, b, w, up, c, sg, **k))
        wings.append(muscle("wing_mass", W_.q(.10, .0, -.03, sg)[0], W_.q(.66, .0, -.03, sg)[0], .11, .32, B2, 0, out=W_.q(.4, 0, 0, sg)[1], long=1.1))
        for i in range(6): f(f"primary{i}", (.42, -.10+.014*i), (.84+.032*i, -.095+.024*i), .080, (-.02+.005*i, .0+.006*i), "#7a5230", fringe="#b98754", shaft=DK)
        for i in range(6): f(f"secondary{i}", (.24, -.135+.044*i), (.68+.018*i, -.130+.040*i), .080, (.012+.006*i, .012+.007*i), "#83572f", fringe="#bd8a58", shaft=DK)
        for i in range(3): f(f"tertial{i}", (.24, .10+.035*i), (.70-.10*i, .095+.040*i), .120, (.050+.008*i, .040+.01*i), "#865a33", fringe="#c0905f", shaft=DK)
        for i in range(6): f(f"greater{i}", (.15+.012*i, -.14+.052*i), (.40+.012*i, -.14+.052*i), .076, (.040+.004*i, .040+.004*i), "#8b5d34", fringe="#c79a68", shaft=DK)
        for i in range(6): f(f"median{i}", (.02+.012*i, -.13+.055*i), (.235+.012*i, -.13+.055*i), .082, (.040+.004*i, .056+.004*i), B2, fringe=B3)
        for i in range(5): f(f"scapular{i}", (-.05+.055*i, .12+.012*i), (.24+.075*i, .185-.004*i), .135, (.035+.006*i, .050+.005*i), (B1, B2)[i % 2], fringe=B3)
    TB, TT = A([0, .60, -.14]), A([0, .26, -.96]); D = unit(TT-TB); N = unit(A([0, 1., 0])-D*D[1]); tail = [spl("tail_root", [(0, .60, .0, .19), (0, .54, -.22, .11), (0, .47, -.40, .045)], "#c39a6c", .05)]
    for i in range(4):
        for sg in (1, -1): b = TB+(TT-TB)*(1-.03*i)+A([sg*(.035+.036*i), 0, 0])-N*.018*i; a = TB+A([sg*(.03+.022*i), 0, 0])-N*.018*i; tail.append(feather(f"tail{i}{sg}", a+N*.004*sg, b+N*.004*sg, .115, N+A([sg*.10, 0, 0]), (RU, RU2)[i % 2], th=.034, fringe="#bf7440", shaft="#6d3717"))
    cov = [feather(f"cover{i}", TB+A([x, .03, .16]), TB+(TT-TB)*.30+A([x*1.2, .03, 0]), .15, N, (RU, B1)[i % 2], fringe=B3) for i, x in enumerate((-.09, .09, 0))]
    eyes, lid = bird_eye(F, .985, 1.615, .068, ring="#e6d2b0")
    beak = [grp("beak", [spl("upper", [(0, 1.605, 1.17, .070), (0, 1.605, 1.27, .046), (0, 1.590, 1.38, .024), (0, 1.565, 1.46, .010)], "#5a4a42"), spl("lower", [(0, 1.560, 1.17, .046), (0, 1.560, 1.28, .030), (0, 1.560, 1.40, .011)], "#b08a70", .008), box("gape", [0, 1.575, 1.34], [.4, .010, .36], "#2a1d18", mode="sub", rotate=[4, 0, 0])])]
    legs, claws = [], []
    for n, s, ft, hip in (("l", 1, (.20, .036, .72), (.17, .60, .44)), ("r", -1, (-.20, .036, .42), (-.17, .58, .22))):
        hip, a = A(hip), A(ft); kn = A([hip[0]*1.1, .40, hip[2]-.06]); a = a+A([0, .012, -.08])
        legs.append(spl(f"tarsus_{n}", [(*mix(hip, kn, .5), .050), (*kn, .038), (*mix(kn, a, .5), .029), (*a, .033)], PK)); t_, c_ = foot("foot_"+n, a, s*8, .34, .029, PK, "#6b4a3c"); legs += t_; claws += c_
        coat.append(spl(f"thigh_{n}", [(*(hip+A([0, .14, .06])), .17), (*hip, .125), (*mix(hip, kn, .7), .052)], "#dcc3a0", .06))
    about = "Nightingale standing on its own feet, measured from the side view: plump breast, round head with a large dark eye in a pale ring, thin bill. Folded wings as rows of flat brown feathers with paler rims and real edges, straight rufous tail, pale throat and belly; long pink legs with three toes forward and one back."
    return pack("nightingale", ["songbird", "bird", "singing bird"], about, [("Meat", "poultry", inflate(body, -.05, "#a8443c"), .6, 0), ("Feather", "feather", [grp("plumage", [*body, *coat, *lid, *cov]), grp("wings", wings), grp("tail", tail)], .8, 1), ("Horn", "horn", [*beak, *legs, *claws], .45, 0), ("Eyes", "obsidian", eyes, .08, 0)], .070, "forest", spot(body, (0, 1.73, .93), (0, 0, 0)))

# ---------------------------------------------------------------- doe (1 unit = .88 m, withers 1.14 units)
def doe(kind):
    C, C2, C3, WH, WH2, NOSE, HF, PINK = "#b88455", "#a27048", "#cd9d6c", "#f1e7d5", "#e2d2b6", "#211a18", "#3a322c", "#d3a694"
    core = trunk([(.91, .43, .135), (.90, .22, .180), (.905, -.02, .190), (.935, -.25, .182), (.975, -.42, .160), (.965, -.52, .105)], [(1.105, .30, .050), (1.085, .10, .052), (1.075, -.10, .062), (1.105, -.36, .070), (1.055, -.53, .050)], C, [(.775, .28, .065), (.770, .02, .070), (.815, -.20, .068)], blend=.10)
    nk = [spl("neck", [(0, 1.00, .33, .150), (0, 1.16, .435, .112), (.01, 1.33, .50, .086), (.02, 1.47, .53, .078)], C, .06), spl("throat", [(0, .91, .43, .110), (0, 1.07, .525, .084), (.01, 1.27, .565, .066), (.02, 1.40, .585, .062)], C, .06), ball("breast", [.055, .90, .475], [.14, .20, .13], C, blend=.04, **M)]
    hf = dict(r=.042, h=.060, horn=HF, cloven=True)
    legs, horn = gather(foreleg("fl", leg((.070, 1.06, .26), (.108, .87, .43), (.108, .72, .30), (.092, .415, .345), (.088, .135, .365), (.088, 0, .425)), .050, C, C3, hf), foreleg("fr", leg((-.070, 1.06, .26), (-.108, .87, .42), (-.108, .71, .27), (-.092, .41, .245), (-.088, .135, .225), (-.088, 0, .285)), .050, C, C3, hf),
                        hindleg("hl", hleg((.090, 1.05, -.32), (.075, .95, -.51), (.120, .74, -.26), (.092, .465, -.53), (.088, .135, -.50), (.088, 0, -.435)), .057, C, C3, hf), hindleg("hr", hleg((-.090, 1.05, -.32), (-.075, .95, -.51), (-.120, .74, -.23), (-.092, .455, -.42), (-.088, .135, -.34), (-.088, 0, -.275)), .057, C, C3, hf))
    h = Head(C); at, ro, ln = (.02, 1.505, .505), (24, 24, -2), .37
    h.mass(spl("topline", [(0, .06, .00, .130), (0, .095, .22, .140), (0, .050, .44, .100), (0, .008, .68, .084), (0, -.012, .86, .074)], C), spl("middle", [(0, -.05, .10, .130), (0, -.07, .36, .108), (0, -.075, .66, .082), (0, -.075, .86, .072)], C, .05), ball("jowl", [.065, -.10, .16], [.14, .28, .34], C, blend=.04, **M), spl("jawbone", [(.055, -.18, .24, .042), (.035, -.145, .50, .038), (.015, -.13, .82, .034)], WH, .03, **M),
           spl("orbit", [(.115, .110, .20, .045), (.128, .110, .29, .046), (.100, .075, .38, .035)], C, .03, **M), ball("forehead", [0, .10, .20], [.36, .20, .42], C2, blend=.05), ball("muzzle", [0, -.055, .84], [.20, .175, .21], WH2, blend=.03), ball("chin", [0, -.135, .82], [.13, .08, .18], WH, blend=.015), ball("nose", [0, -.022, .940], [.150, .125, .10], NOSE, blend=.010))
    h.nostril((.045, -.022, .985), 34, (.036, .032), 20, c="#050404"); h.line("mouth", [(.98, -.100), (.90, -.112), (.80, -.108), (.70, -.090)], .014, "#4a332a", deep=.010); h.line("tear", [(.40, .045), (.46, .025), (.52, .005)], .014, C2, deep=.010)
    h.coat.append(ball("eye_field", [.128, .075, .30], [.10, .15, .20], WH2, blend=.012, **M))
    h.eye((.126, .085, .29), 58, .066, .056, -8, sink=.08, iris="#22130c", el=8, brow=0, pupil=(.9, .6), rim="#2c1d16"); glint(h); h.ear((.115, .150, .02), (-14, 26, -44), .46, .215, c=C2, inner=PINK)
    hd = h.place(at, ro, ln, .030); W = lambda *q: h.world(q, at, ro, ln); wd = lambda *d: rot(ro) @ A(d); under = [*core, *nk, *legs]; F = Hide(under); fur = []
    w1 = patches("belly_white", under, [patch("belly", (0, .72, .0), (.26, .17, .70)), patch("groin", (0, .74, -.30), (.22, .30, .22))], WH, .004, only=("barrel", "belly", "hl_thigh", "hr_thigh"), blend=.05)
    w2 = patches("throat_white", nk, [spl("bib", [(.02, 1.44, .655, .062), (.015, 1.34, .655, .052), (.01, 1.22, .640, .036), (0, 1.10, .625, .014)], WH)], WH, .004, blend=.03)
    w3 = patches("rump_white", under, [patch("rump", (0, .90, -.64), (.25, .40, .14))], WH, .004, only=("barrel", "topline", "hl_ham", "hr_ham"), blend=.03)
    tl = [spl("tail", [(0, 1.07, -.54, .034), (0, 1.02, -.62, .040), (0, .93, -.655, .040), (0, .83, -.655, .016)], WH, .02), spl("tail_top", [(0, 1.085, -.55, .026), (0, 1.045, -.63, .028), (0, .955, -.682, .026), (0, .87, -.690, .010)], C2, .006)]
    ft = _flow_raw([((x, y, -.65), (x*2, -1, -.15), .16, .018, .12) for x in (-.05, 0, .05) for y in (1.0, .85)]); fur += [x for x in pelt("tailfur", Hide(tl[:1]), ft, lambda q, N, g: pick(g, WH, WH2) if q[2] > -.665 else pick(g, C, C2), 3, .5, jit=6)]
    # ear hair, breast and hock tufts
    for sg in (1, -1):
        v = side(sg); G = lambda n, pts, w: groove(f"{n}{sg}", F, v, pts, [w, w*2, w*2, w] if len(pts) == 4 else [w, w*2, w], C, w*.8, blend=.03)
        fur += [G("shoulder", [(.28, 1.05), (.37, .97), (.42, .86), (.40, .77)], .010), G("elbow", [(.13, .94), (.17, .84), (.24, .76), (.31, .74)], .010), G("flank", [(-.18, .99), (-.13, .88), (-.15, .78)], .012), G("ham", [(-.42, 1.0), (-.41, .87), (-.37, .74), (-.40, .64)], .010)]
    f = _flow_raw([((x, y, z), d, l, r, st) for x in (-.18, .18) for (y, z, d, l, r, st) in ((1.12, .2, (0, -.2, -1), .11, .017, .01), (1.10, -.4, (0, -.3, -1), .12, .018, .01), (.92, .2, (0, -.6, -1), .12, .019, .01), (.92, -.2, (0, -.6, -1), .12, .019, .01), (.8, -.4, (0, -1, -.4), .12, .018, .01), (.85, .5, (0, -1, -.1), .12, .018, .03), (1.2, .5, (0, -1, -.2), .11, .017, .01), (.72, 0, (0, -.2, -1), .11, .018, .03), (.6, .3, (0, -1, 0), .09, .014, .01), (.6, -.4, (0, -1, -.3), .09, .014, .01))])
    def tone(q, N, g):
        if abs(q[0]) < .10 and .55 < q[2] and 1.27 < q[1]: return pick(g, WH, WH2)
        if q[1] < .80 and -.36 < q[2] < .30 and N[1] < -.35: return pick(g, WH, WH2)
        if q[2] < -.56 and abs(q[0]) < .10 and q[1] < 1.03: return pick(g, WH, WH2)
        return pick(g, C, C, C2 if q[1] > .95 else C, C3 if q[1] < 1.02 else C)
    skip = lambda P: (P[:, 1] < .56) | (P[:, 1] > 1.42)
    if kind == "b": fur += pelt("hair", F, lambda P: (lambda d, l, r_, st: (d, l*1.5, r_*1.35, st*0))(*f(P)), tone, 6, .55, skip, jit=5, curl=4, blend=.003, flat=.13)
    else: fur += pelt("tufts", F, f, tone, 6, .6, lambda P: skip(P) | ~(((P[:, 2] < -.50) & (P[:, 1] < 1.0) & (P[:, 1] > .7))), jit=8, lift=.25, blend=.004)
    about = "White-tailed doe standing alert: light barrel, tucked flank, long thin legs with real joints and cloven hooves, slim upright neck, head turned to the viewer with very large cupped ears. Colour fields are the body's own surface trimmed by soft shapes: white belly, throat, rump, muzzle and eye ring; short hair lies flat, longer tufts at breast, breeches and tail."
    return pack("doe", ["female deer", "mother deer", "hind"], about, [("Venison", "venison", inflate(core, -.025, "#a8443c"), .6, 0), ("Fur", "fur", [grp("coat", [*under, *hd["coat"], w1, w2, w3, *tl, *fur])], .8, 1), ("Horn", "horn", horn, .45, 0), ("Eyes", "obsidian", hd["eyes"], .1, 0)], .88, "forest", spot([grp("Head", h.F.sh, at=R(at), rotate=list(ro), size=ln)], W(0, .155, .14), (12, 24, -2)))

# ---------------------------------------------------------------- ferret (1 unit = .2 m)
def ferret(kind):
    DK, DK2, CR, CR2, CR3, MASK, WH, WH2, PK = "#43302a", "#2f211d", "#dcc394", "#cbac78", "#e8d6b0", "#7d6656", "#f4ede0", "#e3d7c4", "#dd9a92"
    core = [spl("torso", [(0, .42, .50, .185), (0, .40, .25, .205), (0, .41, -.05, .245), (0, .42, -.36, .275), (0, .34, -.62, .20), (0, .25, -.80, .10)], CR2), spl("hump", [(0, .52, .10, .11), (0, .59, -.12, .12), (0, .61, -.36, .11), (0, .50, -.60, .09)], CR2, .08)]
    nk = [spl("neck", [(0, .42, .47, .185), (.01, .58, .60, .180), (.02, .74, .68, .165)], DK, .06), ball("breast", [0, .36, .60], [.34, .34, .24], DK, blend=.06)]
    legs, claws = [], []; pw = dict(w=.155, l=.20, h=.085, claw=.045, horn="#a8937c", toes=5, toe="#5d4036")
    for n, sx, dz in (("l", 1, .03), ("r", -1, -.03)):
        legs += [muscle("shoulder_"+n, (sx*.12, .50, .44), (sx*.18, .26, .46+dz), .16, .24, DK, .05), spl("fore_"+n, [(sx*.18, .30, .42+dz, .095), (sx*.195, .18, .46+dz, .070), (sx*.19, .08, .52+dz, .058)], DK, .04)]
        a, b = paw_("fore_"+n, A([sx*.19, 0, .57+dz]), dict(pw, turn=6), DK); legs += a; claws += b
        legs += [muscle("thigh_"+n, (sx*.15, .44, -.50), (sx*.25, .20, -.26), .20, .40, CR2, .06, long=1.2), spl("shank_"+n, [(sx*.26, .18, -.26, .10), (sx*.255, .10, -.40, .075), (sx*.255, .055, -.44, .055)], DK, .05), spl("foot_"+n, [(sx*.255, .050, -.44, .052), (sx*.265, .048, -.28, .050)], DK, .02)]
        a, b = paw_("hind_"+n, A([sx*.275, 0, -.19]), dict(pw, turn=10, l=.19), DK); legs += a; claws += b
    tl = [spl("tail", [(0, .28, -.76, .085), (.02, .19, -.95, .088), (.10, .12, -1.14, .088), (.28, .092, -1.22, .080), (.46, .085, -1.12, .060), (.53, .075, -.98, .028)], DK, .04)]
    h = Head(CR3); at, ro, ln = (.02, .745, .600), (4, 22, -3), .50
    h.mass(ball("skull", [0, .06, .32], [.70, .50, .70], CR3), ball("cheek", [.17, -.07, .42], [.34, .34, .46], WH2, blend=.08, **M), spl("muzzle", [(0, -.03, .56, .19), (0, -.06, .78, .145), (0, -.065, .90, .105)], WH, .07), ball("lips", [.055, -.125, .82], [.15, .12, .20], WH, blend=.035, **M), ball("chin", [0, -.185, .72], [.17, .09, .26], WH, blend=.03))
    msk = [ball("m", [.165, .085, .60], [.27, .22, .50], MASK, blend=0, rotate=[0, 30, 14], **M), ball("bridge", [0, .185, .62], [.30, .12, .20], MASK, blend=.05), ball("crown", [0, .34, .16], [.40, .34, .62], "#8f7766", blend=.04)]
    h.coat.append(patches("mask", list(h.coat), msk, MASK, .010, only=("skull", "cheek", "muzzle"), blend=.04))
    h.line("mouth", [(.98, -.155), (.90, -.172), (.78, -.172), (.68, -.150)], .014, "#6b4a42", deep=.010); h.eye((.14, .065, .64), 34, .062, .062, 0, iris="#24140d", el=8, brow=.4, pupil=(.75, .75), rim="#2b1c17", sink=-.10, bulge=.60); glint(h)
    h.coat.append(grp("ears", [ball("shell", [.285, .235, .22], [.21, .25, .11], WH2, rotate=[-10, 24, -28]), ball("cup", [.300, .235, .275], [.14, .17, .08], PK, mode="sub", blend=.012, rotate=[-10, 24, -28])], blend=.03, mirror="x"))
    hd = h.place(at, ro, ln, .035); W = lambda *q: h.world(q, at, ro, ln); wd = lambda *d: rot(ro) @ A(d); inv = lambda q: rot(ro).T @ (A(q)-A(at))/ln
    nose = grp("Head", [ball("nose", [0, -.045, .995], [.120, .088, .075], PK, blend=0), ball("nostril", [.033, -.050, 1.030], [.030, .026, .04], "#6d3a38", mode="sub", blend=.005, **M), box("cleft", [0, -.080, 1.02], [.009, .05, .05], "#8d504c", mode="sub", blend=.004)], at=R(at), rotate=list(ro), size=ln)
    under = [*core, *nk, *legs, *tl]; F = Hide(under+hd["coat"])
    B = [((x, y, z), d, l, r, st) for x in (-.2, .2) for (y, z, d, l, r, st) in ((.62, .0, (0, -.2, -1), .22, .034, .12), (.70, -.35, (0, -.3, -1), .24, .035, .14), (.55, -.65, (0, -.6, -1), .22, .034, .12), (.40, .0, (0, -.6, -1), .24, .037, .10), (.40, -.4, (0, -.7, -1), .24, .037, .10), (.16, -.1, (0, -.4, -1), .20, .034, .15), (.55, .45, (0, -.8, -.8), .22, .035, .12), (.55, .75, (0, -1, .1), .20, .035, .12), (.35, .70, (0, -1, -.1), .20, .035, .14), (.70, .55, (0, -.9, -.6), .20, .034, .12), (.18, .45, (0, -1, -.2), .15, .028, .12), (.2, -.75, (0, -.5, -1), .18, .032, .15), (.1, -.4, (0, -.6, -.4), .14, .028, .10))]
    B += [((0, .3, -.95), (.1, -.4, -1), .22, .034, .22), ((.1, .2, -1.2), (.7, -.2, -.6), .22, .034, .22), ((.3, .18, -1.28), (1, -.1, .1), .22, .034, .22), ((.5, .15, -1.1), (.3, -.1, 1), .20, .032, .15), ((.2, .15, -1.1), (.8, .0, .3), .20, .032, .15)]
    B += [(R(W(sg*q[0], *q[1:])), R(wd(sg*d[0], *d[1:])), l*ln, r*ln, st) for q, d, l, r, st in (((0, .12, .82), (.1, .6, -1), .10, .034, .02), ((.10, -.05, .80), (.8, -.3, -1), .15, .038, .05), ((0, .24, .55), (.2, .6, -1), .20, .042, .08), ((.28, -.08, .52), (.6, -.5, -1), .26, .050, .14), ((.32, .08, .35), (.5, -.5, -1), .28, .052, .12), ((0, .32, .25), (.2, .1, -1), .28, .052, .10), ((.08, -.22, .60), (.4, -1, -.5), .24, .048, .12), ((.15, -.25, .35), (.3, -1, -.6), .28, .052, .12)) for sg in (1, -1)]
    if kind == "b": B = [(q, d, l*1.25, r*1.30, st*1.2) for q, d, l, r, st in B]
    f = _flow_raw(B)
    def tone(q, N, g):
        u = inv(q); u[0] = abs(u[0])
        if u[2] > .02 and u[1] > -.27 and q[1] > .56:
            if u[1] < .10 and u[2] < .30-.5*u[1]: return pick(g, DK, DK2)
            if np.linalg.norm((u-A([.165, .075, .62]))/A([.15, .115, .25])) < 1 or (abs(u[1]-.10) < .07 and .20 < u[0] < .30 and u[2] > .45): return pick(g, MASK, "#6a5447", "#8f7766")
            if u[1] > .20 and u[2] < .50 and u[0] < .24: return pick(g, MASK, "#9a836f", CR2)
            return pick(g, WH, "#ece2d2", WH) if u[2] > .22 else pick(g, WH2, CR3, WH2)
        if q[2] < -.80 or q[1] < .20: return pick(g, DK, DK2, "#523b32")
        t = q[2]-.22+.25*max(0, .45-q[1])                    # dark forequarters
        if t > .06: return pick(g, DK, DK, DK2, "#5a4237")
        if t > -.05: return pick(g, DK, "#7d624c", CR2)
        if q[1] > .60: return pick(g, "#6b5443", CR2, "#8f7355", CR)
        return pick(g, CR, CR2, CR3) if q[2] > -.68 else pick(g, "#7d624c", CR2, DK)
    eyes_ = [(W(sg*.145, .068, .66), .040) for sg in (1, -1)]; ears_ = [(W(sg*.30, .26, .27), .070) for sg in (1, -1)]
    skip = lambda P: near(P, *eyes_, *ears_, (W(0, -.045, .99), .055)) | (P[:, 1] < .075)
    def face(P): u = (P-A(at)) @ rot(ro)/ln; return (u[:, 2] > .02) & (u[:, 1] > -.27)
    sh_ = patches("dark_front", under, [patch("front", (0, .5, .62), (1, 1.2, .74)), patch("rear", (0, .10, -.40), (1, .16, .9)), patch("back", (0, .2, -1.1), (1.5, .5, .60))], DK, .006, only=("torso", "neck", "breast", "shoulder", "fore", "tail", "thigh"), blend=.03)
    fur = pelt("fur", F, f, tone, 4, .40, lambda P: skip(P) | face(P), jit=9, curl=8, lift=.28)
    ff = lambda P: (lambda d, l, r, st: (d, l*.85, r*.80, st*.35))(*f(P)); fur += pelt("facefur", F, ff, tone, 5, .16, lambda P: skip(P) | ~face(P) | near(P, (W(0, -.05, .86), .11)), jit=6, curl=5, flat=.20); print("locks", len(fur))
    about = "Ferret resting on its forelegs: long supple body, thick neck, arched loins over folded hind legs, tail laid round the side; flat wide head with round ears, pink nose and a dark mask. Coat: overlapping locks scattered over the whole skin along the flow of the fur, coloured by place: dark forequarters, feet and tail, cream flanks under darker guard hair, white face."
    return pack("ferret", ["ferrets", "polecat"], about, [("Meat", "meat", inflate(core, -.05, "#a8443c"), .6, 0), ("Fur", "fur", [grp("coat", [*under, *hd["coat"], sh_, *fur])], .85, 1), ("Skin", "skin", [nose], .4, 0), ("Horn", "horn", claws, .4, 0), ("Eyes", "obsidian", hd["eyes"], .1, 0)], .20, "garden", spot([grp("Head", h.F.sh, at=R(at), rotate=list(ro), size=ln)], W(0, .20, .33), ro))

# ---------------------------------------------------------------- giant anteater (1 unit = .72 m)
def anteater(kind):
    G1, G2, G3, G4, BK, BK2, WH, WH2, SN, SN2 = "#978b7b", "#80756a", "#aca08e", "#5f554c", "#25201d", "#352e2a", "#efe6d3", "#dccfb6", "#b09b86", "#8a7564"
    core = trunk([(.60, .40, .165), (.62, .20, .205), (.64, -.05, .215), (.63, -.28, .210), (.58, -.46, .155)], [(.755, .36, .070), (.820, .10, .080), (.845, -.16, .090), (.78, -.42, .090)], G1, [(.485, .28, .10), (.475, .0, .11), (.52, -.26, .10)], blend=.07)
    nk = [spl("neck", [(0, .665, .40, .160), (0, .625, .58, .122), (0, .555, .74, .092)], G1, .06), spl("throat", [(0, .52, .44, .13), (0, .525, .60, .095), (0, .49, .74, .070)], G1, .06)]
    hz = lambda y, z: (y+.055*(1-(z-.78)/.62), z-.04-(z-.78)*.1); H3 = lambda x, y, z, *r: (x, *hz(y, z), *r)      # the head was drawn lower and further forward
    hd = [spl("snout", [H3(0, .490, .78, .090), H3(0, .455, .92, .080), H3(0, .385, 1.06, .062), H3(0, .290, 1.20, .048), H3(0, .185, 1.33, .038), H3(0, .125, 1.395, .031)], SN, .03), spl("jaw", [H3(0, .415, .84, .052), H3(0, .335, 1.02, .038), H3(0, .235, 1.18, .029), H3(0, .130, 1.33, .023)], SN2, .02), ball("cheek", H3(.050, .455, .88), [.07, .12, .19], SN, blend=.03, **M), ball("brow", H3(.050, .500, .93), [.05, .05, .11], SN, blend=.025, **M)]
    fh = Hide(hd); hd += [ball("nosetip", H3(0, .118, 1.405), [.062, .052, .046], "#2a211e", blend=.008), ball("nostril", H3(.018, .118, 1.432), [.014, .014, .02], "#080606", mode="sub", **M)]
    hd += [groove("mouth", fh, side(), [hz(y, z)[::-1] for z, y in ((1.40, .098), (1.34, .130), (1.27, .178), (1.20, .230))], .0105, "#3a2c26", .008, **M)]
    hd += [grp("ears", [ball("shell", H3(.090, .575, .775), [.070, .120, .055], SN2, rotate=[-20, 35, -18]), ball("cup", H3(.100, .580, .800), [.042, .080, .040], "#4a3a32", mode="sub", blend=.006, rotate=[-20, 35, -18])], blend=.015, mirror="x")]
    ey = hz(.468, .935); eyes, lid = bird_eye(fh, ey[1], ey[0], .0165, c="#120d0b", ring="#3a2d27", sink=.2)
    legs, claws = [], []
    for n, sx, dz in (("l", 1, .03), ("r", -1, -.08)):
        legs += [muscle("shoulder_"+n, (sx*.10, .72, .26), (sx*.155, .44, .34+dz), .17, .27, G1, .06), spl("fore_"+n, [(sx*.150, .49, .31+dz, .122), (sx*.160, .32, .30+dz, .108), (sx*.153, .15, .325+dz, .090), (sx*.150, .06, .345+dz, .074)], WH, .05), ball("knuckle_"+n, [sx*.148, .048, .375+dz], [.145, .096, .16], WH2, blend=.03)]
        for i in range(3): claws.append(spl(f"claw_{n}{i}", [(sx*(.110+.038*i), .054, .430+dz, .022), (sx*(.110+.038*i), .042, .485+dz, .018), (sx*(.106+.036*i), .014, .512+dz-.006*abs(i-1), .010)], "#3a312b"))
    for n, sx, dz in (("l", 1, -.04), ("r", -1, .07)):
        legs += [muscle("thigh_"+n, (sx*.11, .70, -.32), (sx*.165, .34, -.30+dz*.6), .21, .33, G4, .06), spl("hind_"+n, [(sx*.158, .42, -.32+dz*.6, .122), (sx*.160, .24, -.37+dz, .098), (sx*.155, .09, -.38+dz, .080)], G4, .05)]
        a, b = paw_("hind_"+n, A([sx*.155, 0, -.325+dz]), dict(w=.155, l=.225, h=.088, toes=5, claw=.035, horn="#3a312b", turn=8), G4); legs += a; claws += b
    tl = [spl("tail", [(0, .70, -.42, .125), (0, .70, -.62, .115), (0, .64, -.82, .110), (0, .54, -1.02, .095), (0, .42, -1.20, .065), (0, .33, -1.32, .035)], G4, .06), spl("tail_low", [(0, .60, -.50, .10), (0, .52, -.68, .105), (0, .42, -.86, .100), (0, .33, -1.04, .075), (0, .29, -1.20, .035)], G4, .06)]
    under = [*core, *nk, *legs, *tl]; F = Hide(under)
    ST = [(.64, .49, .085), (.44, .575, .105), (.24, .665, .080), (.04, .760, .046), (-.13, .835, .014)]         # the black wedge: (z, y, half width)
    line = lambda n, g, c: spl(n, [(.19, y, z, w+g) for z, y, w in ST], c, mirror="x")
    only = ("barrel", "topline", "belly", "neck", "throat", "shoulder"); fields = [patches("white_edge", under, [line("w", .026, WH)], WH, .005, only=only, blend=0), patches("wedge", under, [line("w", 0, BK), ball("breast", [0, .47, .56], [.34, .16, .26], BK)], BK, .010, only=only, blend=.02),
        patches("wrist", under, [box("band", [0, .150, .30], [.8, .070, .40], BK, rotate=[-6, 0, 0])], BK, .006, only=("fore",), blend=0)]
    B = [((x, y, z), d, l, r, st) for x in (-.18, .18) for (y, z, d, l, r, st) in ((.74, .2, (0, -.35, -1), .13, .022, .02), (.76, -.2, (0, -.45, -1), .15, .024, .03), (.56, .0, (0, -.6, -1), .16, .025, .03), (.56, -.32, (0, -1, -.5), .17, .026, .05), (.64, .5, (0, .25, -1), .11, .020, .01), (.52, .6, (0, .1, -1), .11, .020, .02), (.50, .45, (0, -.4, -1), .12, .022, .03), (.36, .32, (0, -1, -.25), .14, .023, .08), (.15, .33, (0, -1, -.1), .11, .021, .06), (.42, -.02, (0, -.4, -1), .17, .025, .12), (.30, -.38, (0, -1, -.3), .16, .025, .08), (.12, -.38, (0, -1, 0), .11, .021, .05))]
    B += [((0, .86, z), (0, .1, -1), .13, .021, .22) for z in (.35, .1, -.15, -.35)]+[((sg*x, y, z), (sg*.10, dy, -1), l, .029, st) for sg in (1, -1) for x, y, z, dy, l, st in ((.02, .80, -.62, -.10, .30, .16), (.12, .66, -.62, -.8, .36, .12), (.10, .50, -.62, -1.6, .34, .16), (.02, .74, -.85, -.30, .34, .16), (.12, .56, -.85, -1.0, .40, .12), (.08, .36, -.85, -1.9, .36, .18), (.02, .55, -1.12, -.5, .38, .16), (.08, .40, -1.10, -1.2, .38, .14), (.02, .28, -1.12, -1.6, .30, .16))]
    if kind == "b": B = [(q, d, l*1.25, r*1.35, st*1.3) for q, d, l, r, st in B]
    f = _flow_raw(B); zs, ys, ws = [A(v)[::-1] for v in zip(*ST)]
    def tone(q, N, g):
        x, y, z = abs(q[0]), q[1], q[2]
        if z < -.52: return pick(g, G2, G4, G1, "#6d6156") if y > .58 else pick(g, G4, "#4a413b", G2)
        if y < .42 and z > .12: return pick(g, BK, BK2) if .115 < y < .20 else pick(g, WH, WH2, WH)
        if -.16 < z < .72 and y < .84:
            if z > .42 and y < .50: return pick(g, BK, BK2)
            e = abs(y-np.interp(z, zs, ys))*.9-np.interp(z, zs, ws)
            if e < .004: return pick(g, BK, BK2)
            if e < .034: return pick(g, WH, WH2)
            if z > .10 and y < .60: return pick(g, WH2, G3, WH)
        if z < -.12 and y < .50: return pick(g, G4, "#4a413b", G2)
        return pick(g, G1, G3, G1) if y < .84 else pick(g, G2, G4, G2)
    skip = lambda P: (P[:, 1] < .10) | (P[:, 2] > .74); tailz = lambda P: P[:, 2] < -.50
    if kind == "a": fur = pelt("fur", F, f, tone, 5, .30, lambda P: skip(P) | tailz(P), jit=5, curl=5, flat=.42)+pelt("tailfur", F, f, tone, 6, .20, lambda P: skip(P) | ~tailz(P), jit=6, curl=7, lift=.22)
    else: fur = pelt("fur", F, f, tone, 5, lambda P: np.where(tailz(P), .24, .42), skip, jit=7, curl=7, lift=.22)
    print("locks", len(fur))
    no = [((sg*.075, *ey), .045) for sg in (1, -1)]+[((sg*.09, *hz(.575, .775)), .06) for sg in (1, -1)]
    hf = _flow_raw([((x, *hz(y, z)), (x, .2, -1), .10, .019, .0) for x in (-.06, .06) for y, z in ((.5, .85), (.4, 1.0))]); fur += pelt("facefur", Hide(hd[:4]), hf, lambda q, N, g: pick(g, SN, "#b7a38f", SN), 2, .5, lambda P: near(P, *no) | (P[:, 2] > .96) | (P[:, 2] < .74), jit=5, flat=.3)
    about = "Giant anteater walking on its knuckles: head and tubular snout in one long tapering curve, small round ears and eyes, arched back, heavy white forelegs with a dark wrist band and curved claws, flat hind feet. Coat: low overlapping locks along the flow of the fur over colour fields trimmed from the body's own surface: the black wedge edged in white from throat to mid back; huge flag of a tail made of long hanging locks."
    return pack("anteater", ["ant eater", "ant bear"], about, [("Meat", "meat", inflate(core, -.05, "#a8443c"), .6, 0), ("Fur", "fur", [grp("coat", [*under, *hd, *lid, *fields, *fur])], .9, 1), ("Horn", "horn", claws, .45, 0), ("Eyes", "obsidian", eyes, .1, 0)], .72, "forest", spot([*hd[:4], *nk], (0, *hz(.555, .80)), (22, 0, 0)))

# ---------------------------------------------------------------- viper (1 unit = .32 m)
def zigzag_scales(P, fr, sl, body, TAN, TAN2, DK, DK2):
    """Rings of scales with a dark zigzag down the back that is made of whole dark scales."""
    # blotches as fields on the unrolled skin: (place along the body, angle from the back, half length, half width in degrees, slant)
    spots, s_, j = [], .22, 0
    while s_ < sl[-1]-.10:
        r = P(s_)[3]
        spots.append((s_, 0, r*.36, 60, .016*(1 if j % 2 else -1)*r)); spots.append((s_, 96*(1 if j % 2 else -1), r*.36, 22, 0)); s_ += r*1.08
        j += 1
    Q = A(spots)
    def dark(s_, a):
        x = (s_-Q[:, 0]-Q[:, 4]*(a-Q[:, 1]))/Q[:, 2]; y = (a-Q[:, 1])/Q[:, 3]; return np.maximum(abs(x), abs(y)).min() < 1
    # scales: rings of lens-shaped scales, every other ring turned by half a scale, so that they interlock as diamonds; the blotches are made of whole dark scales
    n = 15; scales = []; s_ = .10; i = 0
    while s_ < sl[-1]-.02:
        p, r, T = fr(s_); st = max(.026, r*.42); w = 2*math.pi*r/n; e = euler(T); size = A([w*1.02, r*.20, st*1.95])
        k = [ball("scale", [0, 0, 0], R(size), TAN if i % 2 else TAN2, repeat=rad(n, r*.965, "z"))]; kids = [grp("ring", k, rotate=[0, 0, 180/n if i % 2 else 0])]
        for q in range(n):
            a = 360/n*(q+(.5 if i % 2 else 0)); a = a-360 if a > 180 else a
            if abs(a) < 125 and dark(s_, a): t = math.radians(a); kids.append(ball("dark", R([math.sin(t)*r*.965, math.cos(t)*r*.965, 0]), R(size*[1.12, 1.30, 1.12]), DK if (q+i) % 3 else DK2, rotate=[0, 0, R([-a])[0]]))
        scales.append(grp(f"ring{i}", kids, at=R(p), rotate=e)); s_ += st; i += 1
    return [*body, *scales]
def viper(kind):
    TAN, TAN2, DK, DK2, RIM, PALE, TNG = ("#ab905f", "#c4ab7a", "#5d4632", "#483424", "#d3bd8d", "#dccdaa", "#c8352c") if kind == "a" else ("#9c9282", "#b3a998", "#332b27", "#262020", "#c6bdab", "#d5ccba", "#c8352c")
    path = [(.46, .024, 1.26, .018), (.24, .044, 1.10, .040), (-.08, .060, 1.11, .058), (-.40, .076, 1.03, .074), (-.49, .090, .81, .088), (-.25, .106, .62, .104), (.00, .122, .42, .120), (-.12, .138, .17, .136), (-.45, .152, .12, .150), (-.82, .165, .08, .163), (-1.03, .172, -.20, .170), (-.86, .175, -.50, .173), (-.42, .175, -.61, .173), (.06, .175, -.55, .173), (.50, .175, -.53, .173), (.92, .175, -.32, .173), (1.04, .175, .08, .173), (.84, .175, .43, .173), (.43, .200, .58, .172), (.03, .335, .47, .168), (-.16, .455, .16, .158), (-.02, .575, -.13, .146), (.26, .700, -.26, .134), (.46, .830, -.14, .124), (.36, .945, .08, .114), (.10, .985, .20, .104), (-.08, .975, .30, .098)]
    c = curve(path, 14); c = c[np.r_[True, np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1) > 1e-6]]; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    P = lambda s_: A([np.interp(s_, sl, c[:, i]) for i in range(4)])
    def fr(s_):                                              # point, radius, frame: columns side, up, forward (up as near to vertical as it goes)
        p = P(s_); t = unit(P(min(sl[-1], s_+.03))[:3]-P(max(0, s_-.03))[:3]); u = unit(A([0, 1., 0])-t*t[1]); return p[:3], p[3], np.column_stack([np.cross(u, t), u, t])
    body = [spl("body", path, TAN)]
    if kind == "a":      # rings of scales, and the blotches are the scaled surface raised a little inside ovals with a pale rim
        n = 15; scales = []; marks = []; s_ = .10; i = 0
        while s_ < sl[-1]-.02:
            p, r, T = fr(s_); st = max(.026, r*.40); w = 2*math.pi*r/n
            scales.append(grp(f"ring{i}", [ball("scale", [0, 0, 0], [w*1.02, r*.20, st*1.95], TAN if i % 2 else TAN2, repeat=rad(n, r*.965, "z"))], at=R(p), rotate=euler(T @ rot([0, 0, 180/n if i % 2 else 0])))); s_ += st; i += 1
        skin = [*body, *scales]
        def spot_(nm, s_, ang, la, lw):                      # an ellipsoid through the skin: la along the body, lw round it
            p, r, T = fr(s_); a = math.radians(ang); o = T @ A([math.sin(a), math.cos(a), 0]); return ball(nm, R(p+o*r), R([lw, r*1.1, la]), DK, rotate=euler(np.column_stack([np.cross(o, T[:, 2]), o, T[:, 2]])))
        s_ = .22; j = 0
        while s_ < sl[-1]-.12:
            r = P(s_)[3]; marks.append(spot_(f"saddle{j}", s_, 6*math.sin(j*2.3), r*1.28, r*1.75)); marks += [spot_(f"flank{j}{sg}", s_+r*.95, sg*82, r*.90, r*.95) for sg in (1, -1)]; s_ += r*1.95; j += 1
        rim = [{**x, "size": R([x["size"][0]*1.22, x["size"][1], x["size"][2]*1.24]), "color": RIM} for x in marks if x["name"][0] == "s"]
        skin += [grp("pattern_rim", [grp("spots", rim), grp("skin", inflate(skin, .004, RIM), mode="intersect")]), grp("pattern", [grp("spots", marks), grp("skin", inflate(skin, .009, DK), mode="intersect")])]
    else: skin = zigzag_scales(P, fr, sl, body, TAN, TAN2, DK, DK2)
    # head: flat wide wedge, heavy jaw corners, brow shields
    h = Head(TAN); at, ro, ln = (-.02, .975, .262), (6, -52, 0), .50
    h.mass(spl("spine", [(0, .00, .02, .175), (0, .02, .26, .200), (0, .02, .50, .180), (0, .00, .74, .140), (0, -.01, .90, .112)], TAN), ball("jaw_corner", [.180, -.035, .26], [.26, .28, .46], TAN, blend=.07, **M), spl("lip", [(.150, -.075, .34, .080), (.130, -.075, .60, .070), (.075, -.070, .84, .060)], PALE, .04, **M), spl("lower_jaw", [(0, -.135, .18, .13), (0, -.135, .52, .115), (0, -.120, .84, .070)], PALE, .04),
           spl("brow_ridge", [(.150, .125, .42, .035), (.158, .130, .56, .045), (.115, .108, .74, .035)], TAN2, .03, **M), box("flat_top", [0, .66, .45], [1.4, 1, 1.5], TAN, mode="sub", blend=.06, rotate=[4, 0, 0]))
    F_ = h.F; h.line("mouth", [(1.00, -.100), (.86, -.112), (.62, -.122), (.40, -.112), (.22, -.080)], .0135, "#2e2119", deep=.014)
    h.coat.append(mark("eye_stripe", F_, side(), [(.62, .055), (.46, .050), (.26, .030), (.08, .000)], [.012, .024, .030, .018], DK, .007, mirror="x")); h.coat.append(mark("crown_v", F_, over, [(.05, .62), (.10, .40), (.12, .16)], [.012, .034, .040], DK, .007, mirror="x")); h.coat.append(mark("snout_bar", F_, over, [(.09, .76), (0, .80), (-.09, .76)], [.012, .026, .012], DK, .006))
    fh = _flow_raw([((x, y, z), (x*.4, -.1*y, -1), .10, .042, .0) for x in (-.15, .15) for y in (-.1, .15) for z in (.2, .5, .8)])
    h.coat += [x for x in pelt("shield", F_, fh, lambda q, N, g: (pick(g, TAN, TAN2) if q[1] > -.05 else pick(g, PALE, TAN2)), 3, .75, lambda Q: (Q[:, 2] < .03) | (Q[:, 2] > .93) | (Q[:, 1] < -.19) | near(np.abs(Q)*[1, 1, 1], ((.17, .06, .60), .12)) | ((Q[:, 1] < .085) & (Q[:, 1] > -.05) & (Q[:, 2] < .64)) | (abs(Q[:, 1]+.11) < .035), jit=3, curl=2, prof=PLUME, flat=.2)]
    h.eye((.17, .062, .60), 68, .050, .046, 0, iris="#b98a34", el=4, brow=.6, pupil=(.30, 1.0), lid=TAN2, rim="#3a2a1e", sink=.0, bulge=.5, iris_r=1.1); glint(h, .35, .4, .26)
    h.nostril((.075, .020, .96), 40, (.030, .026), 0, c="#17100c"); hd = h.place(at, ro, ln, .03)
    T_ = lambda *q: (*h.world(q[:3], at, ro, ln), q[3]); tongue = [spl("stem", [T_(0, -.115, .84, .015), T_(0, -.105, 1.02, .014), T_(0, -.135, 1.17, .013)], TNG), *[spl(f"fork{sg}", [T_(0, -.135, 1.16, .013), T_(sg*.045, -.175, 1.25, .012), T_(sg*.075, -.165, 1.35, .010)], TNG) for sg in (1, -1)]]
    about = "Viper resting in loose coils, tail laid in front, neck rising over the pile in an S to a flat arrow-shaped head: one body curve that really lies on the ground and on itself. Scales: rings of lens-shaped scales, each ring turned half a step, so they interlock as diamonds. Pattern: the scaled surface raised a little inside a row of blotches with pale rims, or a zigzag of whole dark scales. Head: brow shields, slit pupils, heavy jaw, dark eye stripe, forked tongue."
    meat = [{**spl("flesh", [(*p[:3], max(.010, p[3]-.035)) for p in path], "#a8443c")}]
    return pack("viper", ["adder", "snake", "poisonous snake"], about, [("Meat", "meat", meat, .6, 0), ("Skin", "skin", [grp("snake", [*skin, *hd["coat"]])], .55, 1), ("Tongue", "flesh", tongue, .4, 0), ("Eyes", "obsidian", hd["eyes"], .1, 0)], .32, "forest", spot([grp("Head", h.F.sh, at=R(at), rotate=list(ro), size=ln)], h.world((0, .09, .42), at, ro, ln), ro))

# ---------------------------------------------------------------- convertible: a new body and front on the wheels, seats, dash and screen of ga_01.convertible_loft (c04)
def convertible(kind):
    import ga_01
    from ga_01 import ext
    got = {}; old = ga_01.write; ga_01.write = lambda d, c, about, tg, layers: got.update(tg=tg, layers=layers)
    try: ga_01.convertible_loft(2)
    finally: ga_01.write = old
    parts_ = {l["name"]: l["shapes"][0]["children"] for l in got["layers"]}
    RED, RED2, BK, BK2, SIL = "#de231d", "#8e1712", "#141518", "#2b2d32", "#cfd3d9"; WR, FW, RW = .355, 1.33, -1.27
    # the shell: three outlines that cut each other (side, plan, section), then wings and haunches swelling out of it
    sidep = [(2.03, .20), (2.135, .30), (2.145, .47), (2.07, .60), (1.80, .725), (1.25, .845), (.62, .905), (-.40, .935), (-1.20, .955), (-1.90, .915), (-2.10, .835), (-2.14, .56), (-2.02, .32), (-1.80, .20)]
    hp = [(.0, 2.165), (.36, 2.130), (.66, 1.985), (.82, 1.70), (.885, 1.25), (.885, .0), (.905, -1.00), (.885, -1.60), (.80, -1.95), (.58, -2.11), (0, -2.155)]; plan = hp+[(-x, z) for x, z in hp[-2:0:-1]]
    hs = [(.84, .20), (.895, .36), (.915, .615), (.860, .775), (.745, .880), (.42, .945), (0, .965)]; sect = hs+[(-x, y) for x, y in hs[-2::-1]]
    base = [ext("side", sidep, -1, 1, RED, "x", .045), ext("plan", plan, 0, 1.2, RED, "y", .05, mode="intersect", blend=.03), ext("section", sect, -2.3, 2.3, RED, "z", .022, mode="intersect", blend=.03),
            spl("wing", [(.60, .50, 1.86, .15), (.675, .575, 1.62, .20), (.695, .610, 1.33, .232), (.70, .585, .95, .205), (.70, .56, .50, .17)], RED, .09, **M), spl("haunch", [(.70, .60, -.35, .17), (.70, .665, -.80, .215), (.69, .690, -1.27, .250), (.66, .680, -1.68, .215), (.56, .66, -1.90, .15)], RED, .09, **M),
            ball("flank", [.985, .40, .02], [.26, .30, 1.90], RED, mode="sub", blend=.05, **M), box("floor", [0, -.80, 0], [3, 2, 6], RED, mode="sub", blend=.03)]
    skin = lambda g, c, n="skin": grp(n, inflate(base, g, c))
    def panel(n, g, c, region, soft=0, **k): return grp(n, [skin(g, c), {**region, "mode": "intersect", "blend": soft}], **k)      # a piece of the body's own surface, g higher, trimmed to a region
    fz = lambda n, pts, c, z0=1.55, z1=2.4, soft=.012, **k: ext(n, pts, z0, z1, c, "z", soft, **k)
    # openings of the front, as outlines (x, y)
    GR = [(-.50, .555), (.50, .555), (.47, .50), (.38, .435), (-.38, .435), (-.47, .50)]; LO = [(-.47, .345), (.47, .345), (.54, .262), (-.54, .262)]; SI = [(.60, .395), (.80, .425), (.805, .335), (.785, .305), (.625, .305)]
    gro = lambda pts, d: [(x+(d if x > cx else -d), y+(d if y > cy else -d)) for cx, cy in [(sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts))] for x, y in pts]
    # lamp outline in a plane that faces the wing: u back along the lamp, v up
    e1 = unit([.33, .20, -.52]); n_ = unit(A([.50, .62, .60])-e1*(e1@A([.50, .62, .60]))); e2 = np.cross(n_, e1); LA = euler(np.column_stack([e1, e2, n_])); LC = R([.660, .640, 1.800])
    if e2[1] < 0: raise ValueError("lamp upside down")
    LP = [(-.285, -.035), (-.255, .040), (-.08, .085), (.14, .098), (.36, .085), (.24, -.005), (.04, -.070), (-.19, -.085)]
    lamp = lambda n, d, c, **k: grp(n, [ext("o", gro(LP, d), -.40, .40, c, "z", .012)], at=LC, rotate=LA, **k)
    arches = lambda c, r: grp("arches", [cyl("arch", [.90, WR, z], r, .80, c, axis="x") for z in (FW, RW)], mode="sub", blend=.012, **M)
    ringr = lambda c: grp("region", [cyl("o", [.90, WR, z], WR+.115, .80, c, axis="x") for z in (FW, RW)], **M)
    cock = box("cockpit", [0, 1.02, -.32], [1.36, 1.02, 1.56], BK2, round=.22, mode="sub", blend=.03)
    cuts = [fz("grille_hole", GR, BK, mode="sub", blend=.012), fz("lower_hole", LO, BK, mode="sub", blend=.010), fz("side_hole", SI, BK, 1.5, mode="sub", blend=.010, **M), lamp("lamp_hole", .004, BK2, mode="sub", blend=.004, **M)]
    plate = box("plate_recess", [0, .60, -2.16], [.58, .18, .14], RED2, round=.12, mode="sub", blend=.012); pockets = cyl("pocket", [.52, .285, -2.05], .095, .34, BK, axis="z", mode="sub", blend=.010, **M)
    dome = ext("region", [(.30, 2.3), (.36, 1.90), (.50, .60), (-.50, .60), (-.36, 1.90), (-.30, 2.3)], .5, 1.3, RED, "y", .02)
    TLP = [(.40, .715), (.95, .735), (.95, .815), (.44, .815)]
    steel = [skin(0, RED), panel("bonnet_dome", .013, RED, dome, .035, blend=.030), panel("arch_lips", .016, RED, ringr(RED), .012, blend=.020),
             panel("chin", .026, RED, box("region", [0, .222, 1.90], [2.4, .050, .90], RED), .008, blend=.014), panel("sill", .020, RED, box("region", [0, .225, .03], [2.4, .060, 1.72], RED), .010, blend=.016), panel("tail_lip", .024, RED, box("region", [0, .93, -2.03], [1.50, .16, .15], RED), .02, blend=.030),
             *cuts, arches(BK, WR+.060), cock, plate, pockets, ext("tail_hole", TLP, -2.4, -1.74, BK2, "z", .01, mode="sub", blend=.006, **M),
             grp("door_seam", [box("door", [.9, .64, -.22], [.6, .72, 1.20], RED2, round=.16)], mode="seam", blend=.018, **M), ext("bonnet_seam", [(.46, 1.97), (.60, 1.74), (.70, .78), (-.70, .78), (-.60, 1.74), (-.46, 1.97)], .55, 1.4, RED2, "y", .03, mode="seam", blend=.011),
             box("boot_seam", [0, 1.0, -1.62], [1.06, .5, .56], RED2, round=.2, mode="seam", blend=.011), grp("bumper_seam", [box("line", [.80, .575, 1.72], [.50, .012, .36], RED2, rotate=[-6, 0, 0])], mode="seam", blend=.012, **M), box("rear_bumper", [0, .50, -2.0], [2.4, .012, .7], RED2, mode="seam", blend=.013),
             spl("shoulder", [(.935, .690, 1.02, .010), (.922, .676, .30, .016), (.925, .690, -.55, .016), (.945, .725, -.86, .010)], RED, .035, mode="sub", **M),
             grp("mirror", [muscle("cap", (.845, .975, .49), (1.025, .995, .455), .115, .135, RED, 0, out=(0, 0, 1), long=1.25), box("flat", [.95, .99, .33], [.5, .4, .15], RED, mode="sub", blend=.02, rotate=[0, 10, 0]), spl("stalk", [(.80, .895, .50, .030), (.84, .925, .495, .028), (.885, .955, .475, .032)], RED, .02)], **M), *[x for x in parts_["Steel"] if x["name"] == "pillar"]]
    keep = [x for x in parts_["Plastic"] if x["name"] not in ("smile_rim", "mesh", "mesh_h", "mesh_h2", "grille_surround", "front_lip", "valance", "sill")]
    def slats(n, pts, ys, h, g, c, z0=1.55, **k): return grp(n, [skin(g, c), grp("rows", [box(f"slat{i}", [0, y, 2.0], [2.4, h, 1.2], c) for i, y in enumerate(ys)], mode="intersect"), fz("trim", gro(pts, .012), c, z0, mode="intersect")], **k)
    frame = lambda n, pts, d, c, **k: panel(n, .006, c, grp("region", [fz("o", gro(pts, d), c, **k), fz("i", pts, c, 1.4, 2.6, mode="sub")]))
    black = [*keep, panel("grille_back", -.085, "#0d0e10", fz("region", gro(GR, .02), BK)), slats("grille_bars", GR, (.470, .496, .522), .0095, -.022, "#3c4047"), grp("grille_posts", [skin(-.034, BK2), grp("posts", [box("post", [0, .5, 2.0], [.012, .3, 1], BK2, repeat=lin(9, 1, 1, .105))], mode="intersect"), fz("trim", gro(GR, .012), BK2, mode="intersect")]), frame("grille_frame", GR, .017, "#1c1e22"),
             panel("lower_back", -.075, "#0d0e10", fz("region", gro(LO, .02), BK)), slats("lower_bars", LO, (.290, .318), .0095, -.026, BK2), panel("side_back", -.060, "#0d0e10", fz("region", gro(SI, .02), BK, 1.5), **M), grp("side_bars", [skin(-.022, BK2), grp("rows", [box(f"slat{i}", [.7, y, 1.9], [.4, .010, 1], BK2) for i, y in enumerate((.345, .385))], mode="intersect"), fz("trim", gro(SI, .012), BK2, 1.5, mode="intersect")], **M),
             panel("splitter", .034, BK, box("region", [0, .197, 1.95], [2.0, .022, .66], BK)), panel("diffuser", .008, BK, box("region", [0, .24, -2.0], [1.50, .12, .5], BK), 0), box("under", [0, .215, 0], [1.40, .05, 3.6], BK)]
    # lamps: dark housing sunk in the body, units standing in it, a clear cover flush with the wing
    region = lambda d, c: lamp("region", d, c)
    house = panel("lamp_housing", -.045, "#15171b", region(.010, BK), **M)
    def disc(n, u, v, r_, g, c, inner=0): return panel(n, g, c, grp("region", [grp("at", [cyl("o", [u, v, 0], r_, .8, c, axis="z")]+([cyl("i", [u, v, 0], inner, 1, c, axis="z", mode="sub")] if inner else []), at=LC, rotate=LA)]), **M)
    units = [house, disc("main_ring", -.115, .002, .064, .004, "#d9dde2", .050), disc("main_lens", -.115, .002, .046, .002, "#f6fafd"), disc("main_eye", -.115, .002, .020, .006, "#9db4c8"), disc("high_ring", .035, .022, .054, .004, "#d9dde2", .041), disc("high_lens", .035, .022, .037, .002, "#f6fafd"), disc("high_eye", .035, .022, .016, .006, "#9db4c8"),
             panel("day_strip", .003, "#ffffff", grp("region", [ext("o", gro(LP, -.004), -.4, .4, BK, "z", .008), ext("i", [(x+.004, y+.020) for x, y in gro(LP, -.004)], -.5, .5, BK, "z", .008, mode="sub")], at=LC, rotate=LA), **M), disc("indicator", .165, .045, .026, .002, "#f2a32a")]
    tails = [panel("tail_housing", -.020, "#2a0608", ext("region", gro(TLP, .01), -2.4, -1.72, BK, "z", .01), **M), panel("tail_lamp", -.002, "#c2130f", ext("region", gro(TLP, -.012), -2.4, -1.76, BK, "z", .012), **M), panel("tail_bar", .003, "#ff5a40", box("region", [.70, .765, -2.05], [.44, .018, .64], BK), **M), panel("reverse", .003, "#e9eef2", box("region", [.475, .765, -2.05], [.055, .045, .4], BK), **M), panel("third", .027, "#c2130f", box("region", [0, .925, -2.08], [.34, .022, .12], BK))]
    cover = grp("lamp_cover", [skin(-.001, "#c3d0da"), skin(-.013, "#c3d0da"), region(.002, "#c3d0da")], **M); cover["children"][1]["mode"] = "sub"; cover["children"][2]["mode"] = "intersect"
    glint_ = grp("mirror_glass", [ball("glass", [.945, .988, .402], [.17, .105, .02], "#9fb4c6", rotate=[0, 10, 0])], **M)
    trim = [x for x in parts_["Aluminium_trim"] if x["name"] in ("plate", "exhaust")]+[panel("handle", .020, SIL, box("region", [.9, .775, -.64], [.4, .030, .19], SIL), .006, **M), glint_]
    new_ = {"Steel": steel, "Plastic": black, "Aluminium_trim": trim, "Plastic_lights": [*units, *tails]}; out = []
    for l in got["layers"]:
        l = dict(l); sh = new_.get(l["name"]); K = .93
        if sh: l["shapes"] = [grp("fit", sh, size=K)]
        out.append(l)
        if l["name"] == "Clear_glass": out.append(dict(L("Clear_glass_lamps", [grp("fit", [cover], size=K)], .05), transparency=.75))
    tg = got["tg"]; tg["layers"]["Clear_glass_lamps"] = {"material": "clear_glass"}; tg["layers"]["Plastic"]["hollow"] = True
    for i in range(4): tg["layers"][f"Steel_wheel_{i+1}"]["hollow"] = True
    tg["layers"] = {"Engine": {"material": "cast_iron"}, **tg["layers"]}; out.insert(0, L("Engine", [box("block", [0, .52, 1.05], [.30, .26, .28], "#4a4d52", round=.1)], .6, .5))      # out of sight, for the weight
    about = "Open two-seater. The shell is cut from three outlines, side, plan and section, which leaves a true shoulder edge; wings and haunches swell out of it. Every panel detail is that same surface, moved in or out and trimmed: raised bonnet with two soft creases, arch lips, chin, sills, tail lip; slim trapezoid grille with bars, lower and side intakes; swept lamps with units in a sunk housing under a flush clear cover."
    return about, tg, out

TYPES = {"mutt": mutt, "racehorse": racehorse, "blue_jay": blue_jay, "nightingale": nightingale, "doe": doe, "ferret": ferret, "anteater": anteater, "viper": viper, "convertible": convertible}
NUM = {t: ("c04", "c05") if t in ("mutt", "racehorse", "blue_jay") else ("c02", "c03") for t in TYPES}
if __name__ == "__main__":
    a = sys.argv[1:]; ks = [x for x in a if x in ("a", "b")] or ["a", "b"]
    for t in [x for x in a if x not in ("a", "b")] or TYPES:
        for k in ks[:1] if t == "convertible" else ks:
            about, tg, layers = TYPES[t](k); c = "c05" if t == "convertible" else NUM[t]["ab".index(k)]
            json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(ROOT/("vehicles/props/vehicles" if t == "convertible" else "everyday/props/animals")/t/f"candidates/{c}.json", "w"), indent=1, default=float); print(t, c)
