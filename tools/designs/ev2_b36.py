"""ev2 batch b36: 11 animals. python tools/designs/ev2_b36.py [id ...]  (writes candidates/c01.json). Design units: decimetres."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from animal_kit import *
from animal_kit import clean

K = .1
def side(sg=1): return lambda z, y: (A([4.5*sg, y, z]), A([-sg, 0, 0]))
def front(x, y): return A([x, y, 9.]), A([0, 0, -1.])
def over(x, z): return A([x, 11., z]), A([0, -1., 0])
def B(n, at, d, c, blend=0, **k): return ball(n, R(at), R(d if isinstance(d, (list, tuple)) else [d]*3), c, blend=blend, **k)
def T(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)
def M(n, a, b, w, d, c, blend=0, long=1.15, nrm=(1, 0, 0), **k):
    "ellipsoid from a to b: w thick along nrm, d deep"
    return muscle(n, a, b, w, d, c, blend, out=nrm, long=long, **k)

def eye(sh, centre, az, el, r, iris, pupil="#0e0a08", rim="#241812", pr=.55, sink=.55):
    "eye pair (mirrored) where the ray from (az, el) meets the skin round centre"
    P, N = Hide(sh).hits([look(centre, az, el)(0, 0)]); p, n = P[0], N[0]; q = p-n*r*sink; T_ = R(frame(n, (0, 1, 0)))
    up = unit(A([0, 1, 0])-n*n[1])
    out = []
    if rim: out.append(B("rim", p-n*r*.30, (2.55*r, 2.15*r, 1.15*r), rim, rotate=T_, mirror="x"))
    out.append(B("eye", q, 2*r, iris, mirror="x"))
    out.append(B("pupil", q+n*r*(1.08-pr), 2*r*pr, pupil, mirror="x"))
    out.append(B("glint", q+n*r*1.06+up*r*.34, r*.40, "#f8f8f2", mirror="x"))
    return out

def paw(n, x, z, w, c, y=0, claws=None):
    out = [B(n+"_pad", (x, y+.30*w, z), (w, .62*w, 1.12*w), c, .12*w)]
    for i, dx in enumerate((-.31, 0, .31)): out.append(B(f"{n}_toe{i}", (x+dx*w, y+.21*w, z+.46*w-abs(dx)*.22*w), (.37*w, .42*w, .46*w), c, .04*w))
    return out

def pointed_ear(at, rotate, l, w, c, inner, blend=.08, n="head_ear"):
    k = [T("shell", [(0, -.14*l, 0, .50*w), (0, .30*l, 0, .42*w), (0, .72*l, 0, .21*w), (0, l, 0, .06*w)], c),
         T("cup", [(0, .06*l, .50*w, .27*w), (0, .36*l, .44*w, .28*w), (0, .80*l, .22*w, .07*w)], inner, .03*w, mode="sub")]
    return grp(n, k, at=R(at), rotate=list(rotate), blend=blend, mirror="x")

def surface(sh, rays, spacing, taken, keep=None, rng=None):
    "spread points on the skin, at least `spacing` apart"
    P, N = Hide(sh).hits(rays); out = []
    for i in rng.permutation(len(P)):
        p = P[i]
        if keep and not keep(p): continue
        if all(np.linalg.norm(p-q) > spacing(p) for q in taken): taken.append(p); out.append((p, N[i]))
    return out

def body_rays(sh, zr, yr, xr, nz=26, ny=20):
    rays = []
    for z in np.linspace(*zr, nz):
        for y in np.linspace(*yr, ny):
            rays += [side(1)(z, y), side(-1)(z, y)]
        for x in np.linspace(-xr, xr, 7): rays.append(over(x, z))
    return rays

def make(t, core, coat, head, about, aka=(), skin=(), eyes=(), horn=(), extra=(), coat_mat="fur", coat_name="Fur", meat="meat", thick=.2, setting=("farm",), is_=None, parts=None, K=K):
    layers = [(meat.capitalize(), meat, inflate(core, -thick, "#a8443c"), .6), (coat_name, coat_mat, [grp("coat", list(coat))], .85),
              ("Skin", "skin", list(skin), .45), ("Horn", "horn", list(horn), .4), ("Eyes", "obsidian", list(eyes), .12), *extra]
    layers = [l for l in layers if l[2]]
    solid = lambda sh: [({**x, "children": solid(x["children"])} if "children" in x else x) for x in sh if x["name"] != "spots"]
    lo, hi = zip(*[bounds(solid(l[2])) for l in layers]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2])
    lt = {l[0]: {"material": l[1]} for l in layers}; lt[coat_name]["hollow"] = True
    extra_t = {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": R((A(head[0])+off)*K), "size": round(head[1]*K, 4)}}}
    if aka: extra_t["aka"] = list(aka)
    out = [L(l[0], [grp(l[0], [grp("m", l[2], at=R(off))], size=K)], l[3]) for l in layers]
    d = ROOT/"everyday/props/animals"/t/"candidates"; d.mkdir(exist_ok=True)
    tg = tags(is_ or t, list(aka), "ground", lt, **{k: v for k, v in extra_t.items() if k != "aka"})
    if not aka: tg.pop("aka")
    json.dump(clean({"about": about, "tags": tg, "layers": out}), open(d/"c01.json", "w"), indent=1, default=float); print(t)

# ------------------------------------------------------------------ four legs from joints
def legs(c, x, front, hind, fr, hr, pw, step=(.5, .6), thigh=(1.3, 2.2), pc=None):
    """front: shoulder, elbow, wrist, foot (y, z); hind: hip, stifle, hock, foot; fr/hr: radii; step: z stagger front, hind"""
    coat, paws = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dzf, dzh = sx*step[0]/2, -sx*step[1]/2
        fz = [0, .25*dzf, .7*dzf, dzf]; hz = [0, .25*dzh, .7*dzh, dzh]
        F = [(sx*x*(.86 if i == 0 else 1), y, z+fz[i], fr[i]) for i, (y, z) in enumerate(front)]
        H = [(sx*x*(1.02 if i == 1 else 1), y, z+hz[i], hr[i]) for i, (y, z) in enumerate(hind)]
        coat += [T(f"leg_f{n}", F, c, fr[2]*.5), M(f"leg_t{n}", (sx*x*.80, H[0][1], H[0][2]), H[1][:3], thigh[0], thigh[1], c, thigh[0]*.3, long=1.3),
                 T(f"leg_h{n}", H[1:], c, hr[2]*.5)]
        paws += paw(f"paw_f{n}", sx*x, F[3][2]+.18*pw, pw, pc or c) + paw(f"paw_h{n}", sx*x, H[3][2]+.18*pw, pw, pc or c)
    return coat, paws

# ------------------------------------------------------------------ spotted cats
def big_cat(t):
    jag = t == "jaguar"
    tan, pale, dk, mid = ("#d99c48", "#f2e6cc", "#24180f", "#b9742c") if jag else ("#e2b466", "#f6ecd4", "#221810", "#c9964c")
    # build: jaguar heavy and low, cheetah leggy and deep-chested with a small head
    if jag:
        core = [B("body_chest", (0, 5.0, 2.7), (3.5, 4.1, 4.2), tan), T("body_barrel", [(0, 5.0, 2.6, 1.72), (0, 4.75, .2, 1.52), (0, 5.1, -2.6, 1.55)], tan, .7), B("body_hip", (0, 5.2, -3.0), (3.1, 3.3, 3.2), tan, .6),
                T("body_neck", [(0, 5.7, 3.8, 1.40), (0, 6.6, 5.0, 1.05)], tan, .6)]
        hc = A([0, 7.0, 5.7]); hw = 2.75
        cl, paws = legs(tan, 1.18, [(5.2, 3.3), (3.3, 2.9), (1.2, 3.35), (.45, 3.55)], [(5.5, -3.0), (3.5, -2.0), (1.75, -3.9), (.45, -3.35)], [1.05, .72, .52, .55], [1.2, .85, .50, .52], 1.35, step=(1.2, 1.4), thigh=(1.55, 2.7))
        tailp = [(0, 5.7, -4.3, .50), (0, 3.9, -5.6, .38), (0, 2.4, -6.7, .34), (0, 2.2, -8.0, .33), (0, 3.2, -8.5, .32)]
    else:
        core = [B("body_chest", (0, 5.55, 2.6), (2.75, 4.0, 3.6), tan), T("body_barrel", [(0, 5.8, 2.4, 1.38), (0, 5.75, .2, 1.02), (0, 5.8, -2.6, 1.15)], tan, .7), B("body_hip", (0, 5.82, -2.9), (2.45, 2.7, 2.8), tan, .5),
                T("body_neck", [(0, 6.4, 3.4, 1.08), (0, 8.0, 4.7, .74)], tan, .55)]
        hc = A([0, 8.45, 5.2]); hw = 2.1
        cl, paws = legs(tan, .95, [(5.8, 3.1), (3.9, 2.75), (1.3, 3.15), (.40, 3.35)], [(6.3, -2.9), (4.1, -1.9), (2.1, -3.85), (.40, -3.2)], [.80, .48, .34, .37], [.90, .60, .34, .36], .95, step=(1.3, 1.6), thigh=(1.15, 2.35))
        tailp = [(0, 6.3, -4.0, .36), (0, 4.6, -5.3, .29), (0, 3.0, -6.2, .28), (0, 2.3, -7.6, .29), (0, 3.0, -8.4, .30)]
    s = hw/2.4
    P = lambda x, y, z: hc+A([x, y, z])*s
    D = lambda *d: tuple(v*s for v in d)
    head = [B("head_skull", P(0, 0, 0), D(2.4, 2.15, 2.1), tan, .3), B("head_cheek", P(.55, -.42, .35), D(1.35, 1.2, 1.3), tan, .35*s, mirror="x"),
            T("head_muzzle", [(*P(0, -.30, .5), .66*s), (*P(0, -.42, 1.30), .48*s)], tan, .35*s)]
    lips = [B("head_lip", P(.27, -.56, 1.50), D(.66, .50, .55), pale, .06, mirror="x"), B("head_chin", P(0, -.92, 1.12), D(.72, .42, .72), pale, .15)]
    face = head + lips
    nose = [B("nose", P(0, -.27, 1.80), D(.54, .30, .30), "#b4625a" if jag else "#241a16", .03), B("nose_b", P(0, -.41, 1.79), D(.16, .25, .20), "#3a2420", .03)]
    ears = []
    ea = P(.82 if jag else .76, .78, -.30)
    ears = [grp("head_ear", [B("shell", (0, .38*s, 0), D(.86, .98, .46), tan), B("cup", (0, .36*s, .22*s), D(.56, .66, .38), "#d8a898" if jag else "#e8d6bc", .02, mode="sub")], at=R(ea), rotate=[-8, 14, -22], blend=.12, mirror="x")]
    eyes = eye(head, P(0, 0, 0), 27, 9, .24*s, "#c88a20" if jag else "#c87820", sink=.6)
    mouth = [T("mouth", [(*P(0, -.50, 1.82), .045), (*P(0, -.70, 1.72), .045)], "#3a2418"), T("mouth2", [(*P(0, -.70, 1.72), .045), (*P(.30, -.83, 1.55), .045), (*P(.56, -.74, 1.22), .04)], "#3a2418", mirror="x")]
    Hf = Hide(head)
    marks = []
    if not jag:   # tear lines from the inner eye corner to the mouth
        v = [(A(h)) for h in ()]
        pts = []
        for x, y in ((.36, .12), (.31, -.14), (.42, -.42), (.60, -.66), (.66, -.84)):
            q, _ = Hide(head+lips).hits([front(*P(x, y, 0)[:2])]); pts.append((*q[0], .09*s))
        marks = [T("tear", pts, dk, mirror="x")]
    paleg = patches("pale", core+cl+head, [B("u", (0, 3.55 if jag else 3.9, .2), (2.6, 2.3 if jag else 2.6, 7.6), pale), B("bib", (0, 4.7, 4.9 if jag else 4.5), (1.7, 3.6, 1.8), pale),
                  B("throat", (0, hc[1]-1.3*s, hc[2]+.4), (1.7*s, 1.3*s, 1.9*s), pale), B("brow", P(.48, .42, 1.0), D(.55, .30, .7), pale, mirror="x"), B("cheekw", P(.34, -.6, 1.3), D(.85, .5, .9), pale, mirror="x")],
                  pale, .012, blend=.25, only=["body", "head_", "leg_t"])
    tail = [T("tail", tailp, tan, .2)]
    # spots: spread over the body and legs
    rng = np.random.default_rng(3 if jag else 5); taken = []
    skin = core+cl
    Hs = Hide(skin)
    rays = body_rays(skin, (-4.6, 4.9), (3.2, 8.0), 1.2, 30, 22)
    far = lambda p: np.linalg.norm(p-hc) > 1.45*s
    spots = []; cent = []
    if jag:
        big = surface(skin, rays, lambda p: .98, taken, lambda p: far(p) and p[1] > 3.55, rng)
        for i, (p, n) in enumerate(big):
            d = rng.uniform(.68, .86)
            spots.append(B(f"r{i}", p, d, dk))
            cent.append(B(f"c{i}", p+A([rng.uniform(-.06, .06), rng.uniform(-.06, .06), rng.uniform(-.06, .06)]), d*.56, mid))
    else:
        for i, (p, n) in enumerate(surface(skin, rays, lambda p: .66, taken, lambda p: far(p) and p[1] > 3.9, rng)):
            spots.append(B(f"r{i}", p, rng.uniform(.34, .48), dk))
    lr = []
    for z in np.linspace(-4.6, 4.4, 40):
        for y in np.linspace(.9, 3.9, 14): lr += [side(1)(z, y), side(-1)(z, y)]
    for x in np.linspace(-1.6, 1.6, 17):
        for y in np.linspace(.9, 4.2, 14): lr.append(front(x, y))
    for i, (p, n) in enumerate(surface(cl, lr, lambda p: .66 if jag else .58, taken, lambda p: p[1] < (3.6 if jag else 4.0), rng)):
        spots.append(B(f"l{i}", p, rng.uniform(.28, .40), dk))
    # head: small dots on the forehead and cheeks
    for i, (x, y, z, d) in enumerate(((.16, .86, .8, .17), (.52, .70, .7, .17), (.20, .52, 1.0, .14), (.92, .18, .6, .19), (1.05, -.25, .45, .22), (.82, -.55, .8, .17), (.45, .95, .1, .22), (.85, .62, .1, .2), (1.1, .1, -.1, .25), (.25, .98, -.5, .28), (.8, .5, -.75, .3), (.2, .5, -1.0, .3), (1.0, -.3, -.4, .3))):
        for sx in (1, -1):
            q, _ = Hf.hits([(hc+A([sx*x, y, z])*s*2.2, -unit([sx*x, y, z]), 0)]); spots.append(B(f"hd{i}_{sx}", q[0], d*s*(1.15 if jag else 1), dk))
    dots = patches("dots", core+cl+head, spots, dk, .03, blend=0, only=["body", "leg", "head_sk", "head_ch"])
    inner = [patches("centres", core+cl, cent, mid, .045, blend=0, only=["body", "leg"])] if jag else []
    ends = []
    pt = curve(tailp, 20)
    def at(u): i = int(u*(len(pt)-1)); return pt[i]
    for i, u in enumerate((.56, .70, .83, .94)):
        p = at(u); j = min(int(u*(len(pt)-1)), len(pt)-2); d = unit(pt[j+1][:3]-pt[j][:3])
        ends.append(B(f"tr{i}", p[:3], (1.3, 1.3, .48), dk, rotate=R(frame(d, (1, 0, 0)))))
    for i, u in enumerate((.10, .19, .28, .37, .46)):
        p = at(u); ends.append(B(f"ts{i}", p[:3]+[.33 if i % 2 else -.33, .15, -.1], .40, dk)); ends.append(B(f"tu{i}", p[:3]+[-.33 if i % 2 else .33, -.1, .1], .36, dk))
    trings = patches("rings", tail, ends, dk, .025, blend=0)
    whites = [patches("tailw", tail, [B("w", tailp[-1][:3], .72 if not jag else .01, pale), B("w2", at(.77)[:3], (1.3, .6, .6), pale), B("w3", at(.885)[:3], (1.3, .55, .55), pale)], pale, .012, blend=0)]
    coat = [*core, *cl, *face, *ears, *tail, paleg, dots, *inner, trings, *whites, *paws, *marks]
    claws = []
    mouthl = mouth
    make(t, core+head, coat, (P(0, .82, -.05), 2.4*s), ("Jaguar standing: heavy golden cat with a broad head, round ears, black rosettes with brown centres, pale belly and a ringed tail curled up at the tip."
         if jag else "Cheetah standing: slim long-legged cat with a small round head, black tear lines, solid black spots, pale belly and a long tail ringed black with a white tip."),
         aka=(["panther", "big cat", "leopard cat"] if jag else ["hunting leopard", "big cat", "wild cat"]), skin=[*nose, *mouthl], eyes=eyes, setting=("forest",), meat="meat", thick=.25)

def cheetah(): big_cat("cheetah")
def jaguar(): big_cat("jaguar")

# ------------------------------------------------------------------ dogs
def mouthline(head, pts, mir=True, r=.035, c="#2a1a14"):
    "dark line lying on the side of the head through (z, y) points"
    P, N = Hide(head).hits([side(1)(z, y) for z, y in pts])
    return T("mouth", [(*(p+n*r*.2), r) for p, n in zip(P, N)], c, mirror="x" if mir else None)

def dog_beagle():
    tan, dk, wh, ear = "#c4813a", "#2b231f", "#f5f0e6", "#a65f24"
    core = [B("body_chest", (0, 2.85, .95), (1.95, 2.15, 2.3), tan), T("body_barrel", [(0, 2.9, .9, .98), (0, 2.9, -.4, .86), (0, 3.0, -1.6, .90)], tan, .5), B("body_hip", (0, 3.0, -1.75), (1.8, 1.8, 1.8), tan, .35),
            T("body_neck", [(0, 3.3, 1.55, .80), (0, 4.45, 2.25, .55)], tan, .45)]
    hc = A([0, 4.75, 2.45])
    head = [B("head_skull", hc, (1.55, 1.45, 1.55), tan, .2), T("head_muzzle", [(0, 4.48, 2.85, .50), (0, 4.42, 3.65, .39)], tan, .2), B("head_flew", (.20, 4.22, 3.40), (.50, .52, .75), tan, .1, mirror="x"),
            B("head_jaw", (0, 4.08, 3.1), (.66, .36, 1.0), tan, .15)]
    cl, paws = legs(tan, .64, [(2.85, 1.25), (1.9, .95), (.72, 1.25), (.3, 1.3)], [(3.0, -1.7), (2.05, -1.2), (1.0, -2.2), (.3, -1.95)], [.55, .36, .25, .27], [.65, .42, .24, .26], .70, step=(.45, .55), thigh=(.75, 1.4), pc=wh)
    tailp = [(0, 3.45, -2.35, .30), (0, 4.2, -2.95, .22), (0, 5.35, -3.0, .13)]
    tail = [T("tail", tailp, tan, .2)]
    nose = [B("nose", (0, 4.58, 3.99), (.46, .34, .32), "#1d1715", .03)]
    ears = [grp("head_ear", [M("e1", (.0, .05, 0), (.16, -.75, .04), .26, .85, ear, long=1.25), B("e2", (.19, -1.0, .06), (.30, .92, .98), ear, .25)], at=R((.73, 5.12, 2.3)), mirror="x", blend=.06)]
    black = patches("saddle", core, [B("s", (0, 3.85, -.75), (3.2, 2.0, 2.7), dk)], dk, .012, blend=0, only=["body_b", "body_h", "body_c"])
    white = patches("white", core+cl+head, [B("bib", (0, 2.55, 2.25), (1.45, 2.3, 1.6), wh), B("belly", (0, 1.95, 0), (1.55, .75, 3.6), wh), box("socks", [0, .9, 0], [4, 1.95, 7], wh, round=.3),
                    B("throat", (0, 3.75, 2.9), (.95, 1.5, 1.0), wh), B("muzzle", (0, 4.28, 3.6), (1.25, .86, 1.15), wh), T("blaze", [(0, 4.5, 3.55, .34), (0, 5.05, 3.1, .15), (0, 5.55, 2.6, .10)], wh)],
                    wh, .024, blend=.05, only=["body", "leg", "head_"])
    tip = patches("tip", tail, [B("t", tailp[-1][:3], 1.1, wh)], wh, .012, blend=0)
    eyes = eye(head, hc, 30, 8, .17, "#5a3216", sink=.55)
    mouth = [mouthline(head, [(3.98, 4.27), (3.6, 4.14), (3.15, 4.2)]), T("philtrum", [(0, 4.45, 4.02, .035), (0, 4.24, 3.97, .035)], "#2a1a14")]
    make("dog_beagle", core+head, [*core, *cl, *head, *ears, *tail, black, white, tip, *paws], (hc+[0, .68, 0], 1.55),
         "Beagle standing: tan head and long hanging ears, white blaze, muzzle, chest, legs and tail tip, black saddle, tail held up.",
         aka=["beagle", "hound", "puppy dog"], skin=[*nose, *mouth], eyes=eyes, setting=("home",), thick=.2, K=.09, is_="dog")

def dog_collie():
    tan, dk, wh, md = "#bd702c", "#4a3122", "#f4efe3", "#8a5426"
    core = [B("body_chest", (0, 4.6, 1.5), (2.6, 3.3, 3.2), tan), T("body_barrel", [(0, 4.55, 1.4, 1.40), (0, 4.6, -.6, 1.20), (0, 4.6, -2.4, 1.22)], tan, .6), B("body_hip", (0, 4.6, -2.6), (2.5, 2.7, 2.6), tan, .4),
            T("body_neck", [(0, 5.3, 2.3, 1.15), (0, 6.6, 3.3, .72)], tan, .55)]
    hc = A([0, 7.05, 3.55])
    head = [B("head_skull", hc, (1.75, 1.6, 1.8), tan, .25), B("head_cheek", (.40, 6.8, 3.95), (.95, .95, 1.2), tan, .3, mirror="x"),
            T("head_muzzle", [(0, 6.86, 4.0, .60), (0, 6.66, 5.45, .31)], tan, .35), T("head_jaw", [(0, 6.38, 4.0, .34), (0, 6.02, 5.05, .19)], tan, .12)]
    cl, paws = legs(tan, .92, [(4.4, 2.0), (2.9, 1.65), (1.1, 2.0), (.4, 2.1)], [(4.7, -2.6), (3.0, -1.85), (1.5, -3.25), (.4, -2.9)], [.75, .50, .34, .34], [.95, .62, .34, .34], .95, step=(.7, .9), thigh=(1.15, 2.3), pc=wh)
    tailp = [(0, 4.9, -3.4, .50), (0, 3.5, -4.35, .80), (0, 2.25, -4.8, .62), (0, 1.75, -5.55, .20)]
    tail = [T("tail", tailp, tan, .4)]
    # the long coat: a few broad soft masses
    ruff = [B("body_ruff", (0, 4.95, 2.45), (2.75, 3.1, 2.1), wh, .35), B("body_bib", (0, 3.75, 2.6), (1.9, 2.1, 1.5), wh, .35),
            M("body_mane", (.55, 6.55, 3.05), (1.05, 4.35, 2.1), .95, 1.45, wh, .28, long=1.2, mirror="x")]
    fringe = [M("leg_frf", (.80, 3.5, 1.55), (.90, 1.5, 1.45), .40, .75, wh, .15, mirror="x"), M("body_skirt", (.85, 4.1, -2.75), (.95, 2.45, -3.35), .75, 1.3, tan, .3, mirror="x"),
              B("body_under", (0, 3.45, .1), (2.0, 1.3, 3.6), tan, .4)]
    ears = [pointed_ear((.56, 7.62, 3.3), [8, 8, -20], 1.25, .80, md, "#6b4030")]
    tips = [T("head_tip", [(.96, 8.66, 3.46, .17), (1.10, 8.52, 3.80, .08)], dk, .08, mirror="x")]
    mask = patches("mask", head, [B("m", (.68, 7.45, 3.5), (.85, 1.1, 1.6), md, mirror="x")], md, .012, blend=0)
    mantle = patches("mantle", core, [B("m", (0, 6.1, -.6), (2.6, 1.6, 4.6), md)], md, .012, blend=0, only=["body_b", "body_h", "body_c"])
    white = patches("white", core+cl+head+ruff, [B("collar", (0, 5.55, 2.55), (4, 2.5, 1.9), wh, rotate=[38, 0, 0]), B("chest", (0, 4.0, 2.9), (2.3, 3.6, 2.0), wh), box("socks", [0, 1.05, 0], [5, 2.3, 10], wh, round=.3),
                    B("blaze_m", (0, 6.6, 5.2), (1.0, .95, 1.3), wh), T("blaze", [(0, 7.1, 4.85, .22), (0, 7.75, 4.2, .12), (0, 8.0, 3.6, .08)], wh), B("chin", (0, 6.1, 4.6), (.8, .5, 1.4), wh)],
                    wh, .028, blend=.06, only=["body_c", "body_n", "leg", "head_"])
    tip = patches("tip", tail, [B("t", (0, 1.6, -5.5), 1.9, wh)], wh, .012, blend=0)
    nose = [B("nose", (0, 6.75, 5.76), (.44, .36, .30), "#1d1715", .03)]
    inner = [B("maw", (0, 6.34, 4.55), (.50, .36, 1.1), "#5a2424")]
    tongue = [M("tongue", (0, 6.28, 4.55), (0, 6.02, 5.30), .34, .14, "#d96b72", long=1.2)]
    eyes = eye(head, hc, 29, 11, .16, "#6a3c14", sink=.55)
    mouth = [mouthline(head, [(5.55, 6.48), (5.0, 6.45), (4.45, 6.55)], r=.045)]
    make("dog_collie", core+head, [*core, *cl, *head, *ears, *tips, *ruff, *fringe, *tail, mask, mantle, white, tip, *paws], (hc+[0, .72, 0], 1.75),
         "Rough collie standing: long narrow muzzle, small ears with folded tips, huge white ruff and chest, sable coat with white legs and tail tip, long bushy tail.",
         aka=["collie", "rough collie", "sheepdog"], skin=[*nose, *mouth, *inner, *tongue], eyes=eyes, setting=("home", "farm"), thick=.25, K=.096, is_="dog")

def dog_dachshund():
    br, dk, tan, ear = "#59301c", "#241814", "#b4662a", "#4a281a"
    core = [B("body_chest", (0, 1.85, 1.35), (1.75, 2.0, 2.2), br), T("body_barrel", [(0, 1.85, 1.3, .90), (0, 1.8, -.4, .76), (0, 1.9, -2.3, .80)], br, .45), B("body_hip", (0, 1.95, -2.4), (1.65, 1.6, 1.7), br, .3),
            T("body_neck", [(0, 2.3, 1.85, .64), (0, 3.45, 2.5, .42)], br, .4)]
    hc = A([0, 3.75, 2.65])
    head = [B("head_skull", hc, (1.22, 1.14, 1.3), br, .2), T("head_muzzle", [(0, 3.62, 2.95, .42), (0, 3.40, 4.15, .23)], br, .22), T("head_jaw", [(0, 3.28, 2.95, .27), (0, 3.18, 3.95, .13)], br, .1)]
    cl, paws = legs(br, .66, [(1.75, 1.75), (1.05, 1.35), (.45, 1.8), (.26, 1.9)], [(1.9, -2.4), (1.2, -1.95), (.62, -2.85), (.26, -2.6)], [.50, .30, .23, .25], [.55, .36, .21, .23], .66, step=(.5, .6), thigh=(.65, 1.15), pc=tan)
    tailp = [(0, 2.25, -3.0, .23), (0, 1.75, -3.85, .14), (0, 1.55, -4.6, .07)]
    tail = [T("tail", tailp, br, .15)]
    ears = [grp("head_ear", [M("e1", (0, 0, 0), (.16, -.68, -.02), .22, .74, ear, long=1.25), B("e2", (.17, -.92, 0), (.24, .90, .86), ear, .25)], at=R((.56, 4.05, 2.45)), mirror="x", blend=.05)]
    black = patches("saddle", core+tail, [B("s", (0, 2.9, -1.3), (3, 2.0, 4.6), dk), B("nape", (0, 3.0, 1.0), (1.6, 1.3, 2.0), dk)], dk, .012, blend=.2, only=["body_b", "body_h", "body_c", "tail"])
    tans = patches("tan", core+cl+head, [B("chest", (.50, 1.75, 2.45), (.95, 1.15, 1.0), tan, mirror="x"), box("socks", [0, .42, 0], [4, 1.05, 9], tan, round=.25), B("muzzle", (0, 3.22, 3.8), (1.2, .70, 1.7), tan),
                    B("cheek", (.40, 3.35, 3.05), (.55, .60, .9), tan, mirror="x"), B("brow", (.30, 4.18, 3.22), (.25, .20, .34), tan, mirror="x"), B("throat", (0, 2.75, 2.75), (.8, 1.1, .8), tan), B("belly", (0, 1.05, -.2), (1.0, .4, 3.6), tan)],
                    tan, .022, blend=.05, only=["body", "leg", "head_"])
    nose = [B("nose", (0, 3.50, 4.36), (.38, .30, .30), "#171210", .03)]
    eyes = eye(head, hc, 33, 9, .14, "#3c2010", sink=.55)
    mouth = [mouthline(head, [(4.3, 3.28), (3.7, 3.27), (3.15, 3.36)])]
    make("dog_dachshund", core+head, [*core, *cl, *head, *ears, *tail, black, tans, *paws], (hc+[0, .55, 0], 1.22),
         "Dachshund standing: very long low body on short legs, long muzzle, long hanging ears, black and tan coat, thin tail.",
         aka=["dachshund", "sausage dog", "wiener dog"], skin=[*nose, *mouth], eyes=eyes, setting=("home",), thick=.16, K=.083, is_="dog")

def dog_husky():
    gr, dk, wh, pk = "#8b8e95", "#33353c", "#f3f1ec", "#c98a86"
    core = [B("body_chest", (0, 4.5, 1.35), (2.5, 3.0, 2.9), gr), T("body_barrel", [(0, 4.45, 1.3, 1.30), (0, 4.6, -.5, 1.08), (0, 4.65, -2.1, 1.12)], gr, .55), B("body_hip", (0, 4.65, -2.3), (2.3, 2.4, 2.4), gr, .4),
            T("body_neck", [(0, 5.1, 2.1, 1.20), (0, 6.6, 2.85, .82)], gr, .55), B("body_ruff", (0, 5.0, 2.45), (2.35, 2.5, 1.8), gr, .5)]
    hc = A([0, 7.0, 3.1])
    head = [B("head_skull", hc, (1.95, 1.75, 1.8), gr, .25), B("head_cheek", (.52, 6.68, 3.35), (1.05, 1.05, 1.15), gr, .3, mirror="x"),
            T("head_muzzle", [(0, 6.75, 3.6, .60), (0, 6.62, 4.6, .40)], gr, .3), T("head_jaw", [(0, 6.28, 3.5, .36), (0, 5.95, 4.35, .22)], gr, .12)]
    cl, paws = legs(wh, .88, [(4.3, 1.8), (2.85, 1.45), (1.05, 1.8), (.4, 1.9)], [(4.7, -2.3), (3.0, -1.6), (1.5, -3.0), (.4, -2.65)], [.75, .50, .35, .36], [.95, .60, .35, .36], 1.0, step=(.7, .9), thigh=(1.1, 2.3), pc=wh)
    tailp = [(0, 5.3, -3.05, .48), (0, 6.6, -3.65, .72), (0, 7.55, -2.85, .66), (0, 7.05, -1.75, .26)]
    tail = [T("tail", tailp, gr, .25)]
    ears = [pointed_ear((.62, 7.66, 2.9), [-6, 10, -18], 1.45, 1.05, dk, pk)]
    black = patches("back", core+head, [B("saddle", (0, 5.9, -.5), (3.0, 2.0, 4.6), dk), B("nape", (0, 7.0, 2.0), (2.6, 3.2, 1.9), dk), B("cap", (0, 7.95, 3.15), (2.4, 1.5, 2.6), dk)], dk, .012, blend=.15, only=["body_b", "body_h", "body_n", "body_c", "head_sk", "head_ch"])
    white = patches("white", core+head+tail, [B("chest", (0, 4.1, 2.9), (2.3, 3.1, 1.9), wh), B("belly", (0, 3.15, -.1), (2.2, 1.2, 5.2), wh), B("bib", (0, 5.5, 3.2), (1.5, 1.8, 1.3), wh),
                    B("muzzle", (0, 6.45, 4.3), (1.6, 1.3, 2.0), wh), B("cheek", (.62, 6.6, 3.8), (1.15, 1.05, 1.3), wh, mirror="x"), B("brow", (.40, 7.50, 3.95), (.42, .30, .6), wh, mirror="x", rotate=[0, 0, 20]),
                    T("blaze", [(0, 6.9, 4.45, .26), (0, 7.45, 4.0, .12), (0, 7.8, 3.7, .08)], wh), B("plume", (0, 7.75, -2.3), (2.4, 1.6, 2.3), wh)],
                    wh, .028, blend=.04, only=["body", "head_", "tail"])
    nose = [B("nose", (0, 6.74, 5.02), (.50, .38, .32), "#1d1715", .03)]
    inner = [B("maw", (0, 6.24, 3.95), (.60, .40, 1.0), "#5a2424")]
    tongue = [M("tongue", (0, 6.2, 3.95), (0, 5.92, 4.72), .42, .15, "#dc737a", long=1.2)]
    eyes = eye(head, hc, 28, 7, .17, "#8fb8d0", sink=.55, rim="#1c1a1c")
    mouth = [mouthline(head, [(4.75, 6.36), (4.2, 6.35), (3.75, 6.52)], r=.045)]
    make("dog_husky", core+head, [*core, *cl, *head, *ears, *tail, black, white, *paws], (hc+[0, .8, 0], 1.95),
         "Siberian husky standing: erect pointed ears, white face mask with a dark cap, pale blue eyes, grey and black back, white chest, belly and legs, bushy tail curled over the back.",
         aka=["husky", "siberian husky", "sled dog"], skin=[*nose, *mouth, *inner, *tongue], eyes=eyes, setting=("home", "mountain"), thick=.25, is_="dog")

ALL = [cheetah, jaguar, dog_beagle, dog_collie, dog_dachshund, dog_husky]

if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
