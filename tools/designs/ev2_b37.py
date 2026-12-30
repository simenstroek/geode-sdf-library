"""ev2 batch b37: three animals, then trees and plants. python tools/designs/ev2_b37.py [id ...]  (writes candidates/c01.json)
Designs are in their own units (k = metres per unit). Trees: only the wood; leaves are `leafy` sockets (TAGS.md)."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from animal_kit import *
from animal_kit import clean

X = (1, 0, 0); Y = (0, 1, 0); Z = (0, 0, 1)
def B(n, at, d, c, blend=0, **k): return ball(n, R(at), R(d if isinstance(d, (list, tuple)) else [d]*3), c, blend=blend, **k)
def T(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)
def F(n, a, b, w, th, c, nrm=X, long=1.08, blend=0, **k): return muscle(n, a, b, th, w, c, blend, out=nrm, long=long, **k)
def CY(n, a, b, r, c, rd=.2, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 4), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def BX(n, at, s, c, **k): return box(n, R(at), R(s), c, **k)
def LA(n, at, prof, c, **k): return lathe(n, R(at), prof, c, **k)
def eyes(coat, centre, az, el, r, iris="#171210", sink=.45):
    P, N = Hide(coat).hits([look(centre, az, el)(0, 0)]); p, n = P[0], N[0]; q = p-n*r*sink
    return [B("eye", q, 2*r, iris, mirror="x"), B("glint", q+n*r*1.0+A([0, r*.34, 0]), r*.44, "#f6f6f0", mirror="x")]
def solid(sh): return [({**x, "children": solid(x["children"])} if "children" in x else x) for x in sh if x["name"] != "spots"]

def make(t, layers, aka, about, pack="everyday/props/animals", is_=None, k=1.0, head=None, leafy=(), hollow=(), mount="ground", setting=("forest",), centre=None):
    """layers: [(name, material, shapes, roughness)] in design units; k: metres per unit; head: (at, size); leafy: [(socket, twig, land, [(at, dir, size in metres)])].
    centre: (x, z) of the design that goes to the origin (default: middle of the bounds)."""
    layers = [l for l in layers if l[2]]
    lo, hi = zip(*[bounds(solid(l[2])) for l in layers]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, 0, -(lo[2]+hi[2])/2]) if centre is None else A([-centre[0], 0, -centre[1]])
    lt = {l[0]: {"material": l[1], **({"hollow": True} if l[0] in hollow else {})} for l in layers}
    so = {}
    if head: so["head"] = {"takes": "head", "at": R((A(head[0])+off)*k), "size": round(head[1]*k, 4)}
    for n, twig, land, places in leafy:
        so[n] = {"leafy": twig, "land": land, "places": [[round(float(v), 4) for v in (*((A(p)+off)*k), *unit(d), s)] for p, d, s in places]}
    extra = {"setting": list(setting)}
    if so: extra["sockets"] = so
    out = [L(l[0], [grp(l[0], [grp("m", l[2], at=R(off))], size=round(k, 5))] if k != 1 else [grp(l[0], l[2], at=R(off))], l[3]) for l in layers]
    d = ROOT/pack/t/"candidates"; d.mkdir(parents=True, exist_ok=True)
    tg = tags(is_ or t, aka, mount, lt, **extra)
    json.dump(clean({"about": about, "tags": tg, "layers": out}), open(d/"c01.json", "w"), indent=1, default=float); print(t)

def meat(core, d, c="#a8443c"): return inflate(core, -d, c)


# ------------------------------------------------------------------ mongoose (decimetres)
def mongoose():
    g, dk, lt, mz, claw = "#c29f6e", "#9a7b54", "#dcbf8e", "#e2d0a8", "#40332a"
    core = [T("barrel", [(0, 1.52, .85, .52), (0, 1.66, .15, .61), (0, 1.66, -.55, .60), (0, 1.50, -1.10, .46)], g),
            B("chest", (0, 1.50, .85), (1.02, 1.22, 1.25), g, .15), B("rump", (0, 1.57, -.90), (1.08, 1.14, 1.30), g, .15),
            T("neck", [(0, 1.62, 1.05, .47), (0, 2.05, 1.50, .37), (0, 2.42, 1.78, .33)], g, .18),
            B("skull", (0, 2.55, 1.90), (.98, .80, .90), g, .14)]
    face = [B("cheek", (.20, 2.40, 2.05), (.52, .46, .56), g, .10, mirror="x"), T("muzzle", [(0, 2.45, 2.15, .27), (0, 2.36, 2.62, .135)], g, .10)]
    legs, toes, claws = [], [], []
    for sx, fz, hz in ((1, .14, -.10), (-1, -.14, .16)):
        n = "r" if sx > 0 else "l"; P = lambda x, y, z, r: (sx*x, y, z, r)
        legs += [B(n+"_shoulder", (sx*.34, 1.42, .92), (.52, 1.05, .72), g, .14, rotate=[14, 0, 0]),
                 T(n+"_fore", [P(.37, 1.28, .92, .24), P(.39, .72, .92+fz*.5, .155), P(.39, .25, 1.00+fz, .115), P(.39, .14, 1.10+fz, .12)], g, .10),
                 B(n+"_thigh", (sx*.38, 1.32, -.86), (.62, 1.18, .92), g, .14, rotate=[-20, 0, 0]),
                 T(n+"_shin", [P(.42, 1.12, -.66, .25), P(.43, .78, -.82+hz*.3, .17), P(.43, .46, -1.18+hz, .125), P(.43, .14, -1.00+hz, .11)], g, .08)]
        for m, z in (("f", 1.17+fz), ("h", -.90+hz)):
            toes += [B(n+m+"_paw", (sx*.40, .12, z), (.34, .22, .42), dk, .05)]
            for i, a in enumerate((-.12, 0, .12)):
                x = sx*.40+a; toes.append(T(f"{n}{m}_toe{i}", [(x-a*.3, .11, z+.10, .075), (x, .075, z+.28, .062)], dk, .03))
                claws.append(T(f"{n}{m}_claw{i}", [(x, .085, z+.30, .035), (x+a*.1, .045, z+.42, .014)], claw, .005))
    tail = [T("tail", [(0, 1.62, -1.25, .40), (0, 1.22, -1.95, .29), (0, .80, -2.55, .21), (0, .72, -3.10, .15), (0, .84, -3.55, .055)], g, .14)]
    skin = core+face+legs+tail
    back = patches("back", skin, [B("u", (0, 2.25, -.35), (1.6, .62, 2.6), dk), T("ut", [(0, 1.93, -1.3, .25), (0, 1.35, -2.2, .2), (0, .95, -3.0, .15)], dk)], dk, .006,
                   only=["barrel", "rump", "tail", "r_thigh", "l_thigh", "chest"], blend=.2)
    rng = np.random.default_rng(3); sp = []
    for i in range(20):
        z = .75-.125*i+rng.uniform(-.06, .06); a = (.55, .95, 1.3, .75)[i % 4]+rng.uniform(-.12, .12)
        sp.append(B(f"m{i}", (.60*math.sin(a), 1.62+.64*math.cos(a), z), (rng.uniform(.08, .11), rng.uniform(.08, .11), rng.uniform(.2, .32)), "#ad8d60", mirror="x"))
    fleck = patches("fleck", skin, sp, "#ad8d60", .006, only=["barrel", "rump", "chest", "r_thigh", "l_thigh"], blend=0)
    belly = patches("belly", skin, [B("bib", (0, 1.45, 1.75), (.9, 1.5, .8), lt), B("under", (0, .95, .1), (.9, .5, 2.3), lt)], lt, .012, only=["barrel", "chest", "neck"], blend=.1)
    muz = patches("muzzle_pale", core+face, [B("mz", (0, 2.20, 2.50), (.85, .42, .85), mz), B("spec", (.22, 2.64, 2.30), (.30, .25, .3), "#d3b98a", mirror="x")], mz, .008, only=["muzzle", "cheek", "skull"], blend=.02)
    ears = [grp("ear", [B("shell", [0, 0, 0], (.35, .37, .16), g), B("in", [0, -.02, .07], (.21, .23, .09), "#8a6250")], at=[.38, 2.89, 1.82], rotate=[0, 18, -22], mirror="x")]
    H = Hide(core+face)
    mouth = [groove(f"mouth{sg}", H, side(sg), [(2.60, 2.26), (2.40, 2.23), (2.20, 2.27)], .022, "#4a362a", .022) for sg in (1, -1)]
    nose = [B("nose", (0, 2.40, 2.73), (.23, .17, .16), "#7a4a42", .03), B("nostril", (.055, 2.39, 2.805), (.05, .045, .05), "#3a201c", .005, mirror="x", mode="sub")]
    E = eyes(core+face, (0, 2.56, 1.90), 31, 8, .115, "#2a1a10", .50)
    make("mongoose", [("Meat", "meat", meat(core, .08), .6),
                      ("Fur", "fur", [grp("coat", [*core, *face, *legs, *tail, back, fleck, belly, muz, *ears, *mouth, *nose, *toes])], .85),
                      ("Horn", "horn", claws, .45), ("Eyes", "obsidian", E, .12)],
         ["meerkat cousin", "snake hunter"], "Mongoose standing on four slim legs: long low grizzled tan body, pointed face with small round ears and dark eyes, long thick tail tapering to a point.",
         k=.1, head=((0, 2.82, 1.90), .94), hollow=("Fur",), setting=("forest",))

# ------------------------------------------------------------------ orca (metres)
def orca():
    bk, wh, sd = "#232a36", "#eef0ea", "#8b93a0"
    core = [T("body", [(0, 1.52, 2.55, .40), (0, 1.66, 1.65, .70), (0, 1.74, .45, .80), (0, 1.62, -.75, .62), (0, 1.22, -1.75, .34), (0, .62, -2.45, .15)], bk),
            B("head", (0, 1.56, 2.15), (.98, .90, 1.60), bk, .25), T("snout", [(0, 1.50, 2.55, .34), (0, 1.43, 3.02, .17)], bk, .14),
            B("belly", (0, 1.46, .75), (1.36, 1.30, 2.40), bk, .30)]
    def fin(n, pts, th, c, centre, big=4.0, ax=0):
        sz = [big]*3; sz[ax] = th
        return grp(n, [T("o", pts, c), B("lens", centre, sz, c, mode="intersect")], blend=.05)
    dorsal = [fin("dorsal", [(0, 2.20, .25, .56), (0, 2.85, -.02, .33), (0, 3.38, -.36, .17), (0, 3.70, -.66, .045)], .22, bk, (0, 2.6, -.1))]
    flip = [F("flipper", (.55, 1.22, 1.30), (1.38, .42, .66), .66, .17, bk, nrm=(.72, .68, .12), long=1.22, blend=.07, mirror="x")]
    fluke = [F("fluke", (0, .63, -2.40), (.78, .42, -2.98), .50, .13, bk, nrm=Y, long=1.15, blend=.06, mirror="x"),
             F("fluke_tip", (.55, .46, -2.86), (1.20, .32, -3.30), .24, .09, bk, nrm=Y, long=1.15, blend=.05, mirror="x")]
    skin = core
    belly = patches("belly", skin, [B("chin", (0, .98, 2.45), (1.7, .84, 2.0), wh, rotate=[-4, 0, 0]),
                                    B("throat", (0, .90, 1.35), (1.30, .86, 1.9), wh),
                                    T("mid", [(0, .84, 1.0, .42), (0, .84, -.1, .30), (0, .86, -1.0, .30), (0, .60, -1.9, .24)], wh),
                                    T("flank", [(.55, .98, -.75, .30), (.62, 1.36, -1.15, .34), (.50, 1.50, -1.62, .17)], wh, mirror="x")], wh, .010, blend=.08)
    spot = patches("eyepatch", skin, [B("e", (.50, 1.88, 1.92), (.60, .28, .72), wh, rotate=[-14, 0, 0], mirror="x")], wh, .012, only=["body", "head"], blend=0)
    saddle = patches("saddle", skin, [T("s", [(.22, 2.56, -.38, .14), (.50, 2.22, -.66, .22), (.50, 2.02, -1.05, .10)], sd, mirror="x")], sd, .012, only=["body"], blend=0)
    under = [F("fluke_under", (.12, .585, -2.52), (.72, .39, -2.98), .38, .09, wh, nrm=Y, long=1.08, mirror="x"),
             F("fluke_under2", (.55, .425, -2.88), (1.05, .31, -3.20), .16, .065, wh, nrm=Y, long=1.0, mirror="x")]
    H = Hide(core)
    mouth = [groove(f"mouth{sg}", H, side(sg), [(3.12, 1.42), (2.75, 1.35), (2.35, 1.34), (2.10, 1.42)], .032, "#11141a", .03) for sg in (1, -1)]
    blow = [B("blowhole", (0, 2.10, 1.95), (.16, .10, .10), "#11141a", .02, mode="sub")]
    E = []
    for sg in (1, -1):
        P, N = H.hits([side(sg)(2.30, 1.62)]); p, n = P[0], N[0]; q = p-n*.025
        E += [B(f"eye{sg}", q, .13, "#0b0d10"), B(f"glint{sg}", q+n*.062+A([0, .025, .012]), .036, "#f4f6f4")]
    make("orca", [("Meat", "meat", meat(core, .07), .6), ("Skin", "skin", [grp("coat", [*core, belly, spot, saddle, *dorsal, *flip, *fluke, *under, *mouth, *blow])], .3), ("Eyes", "obsidian", E, .1)],
         ["killer whale", "whale", "black and white whale"], "Orca in a swimming pose, tail dipping: glossy black back, white chin and belly that sweeps up the flank, white eye patch, grey saddle, tall curved back fin, paddle flippers and white-bottomed flukes.",
         head=((0, 2.02, 2.15), .98), hollow=("Skin",), setting=("harbour",))

# ------------------------------------------------------------------ puppy (decimetres)
def puppy():
    g, lt, ea, pw = "#dfb473", "#f0d8a8", "#c58a44", "#e8c58c"
    core = [B("chest", (0, 1.62, .18), (1.38, 1.60, 1.20), g),
            T("trunk", [(0, .78, -.52, .72), (0, 1.20, -.32, .68), (0, 1.75, .02, .60), (0, 2.25, .22, .50)], g, .22),
            B("haunch", (.58, .76, -.38), (.82, 1.18, 1.35), g, .12, rotate=[24, 0, 0], mirror="x"),
            B("skull", (0, 2.90, .38), (1.52, 1.34, 1.30), g, .20), B("brow", (0, 3.02, .72), (1.10, .72, .70), g, .14)]
    face = [B("muzzle", (0, 2.63, .98), (.84, .60, .76), g, .10), B("jowl", (.21, 2.53, 1.05), (.45, .42, .54), g, .06, mirror="x"),
            B("chin", (0, 2.33, .94), (.52, .28, .52), g, .06), B("cheek", (.45, 2.64, .66), (.62, .60, .60), g, .14, mirror="x")]
    legs = [T("fore", [(.44, 1.70, .42, .36), (.47, 1.10, .66, .27), (.48, .55, .76, .245), (.49, .28, .80, .26)], g, .10, mirror="x"),
            T("hind", [(.62, .62, -.35, .34), (.90, .30, -.05, .24), (.92, .20, .35, .21)], g, .08, mirror="x")]
    paws = [B("paw", (.50, .22, .94), (.62, .44, .74), pw, .08, mirror="x"), B("hpaw", (.93, .19, .48), (.54, .38, .80), pw, .08, mirror="x")]
    for n, x0, z0, y0 in (("f", .50, 1.20, .19), ("h", .93, .80, .16)):
        for i, a in enumerate((-.19, 0, .19)):
            paws.append(B(f"{n}toe{i}", (x0+a, y0-.04, z0-.04-.9*a*a), (.22, .24, .28), pw, .025, mirror="x"))
    tail = [T("tail", [(0, .62, -.80, .34), (.55, .30, -1.18, .27), (1.40, .24, -1.10, .21), (2.05, .20, -.78, .12), (2.40, .17, -.55, .05)], g, .10)]
    ears = [grp("ear", [B("flap", [0, -.42, .02], (.40, 1.06, .80), ea), B("root", [-.10, -.06, -.02], (.44, .46, .62), ea, .16)], at=[.74, 3.26, .34], rotate=[-6, -10, 15], mirror="x", blend=.05)]
    skin = core+face+legs
    bib = patches("bib", skin, [B("b", (0, 1.60, .95), (.95, 1.70, .9), lt)], lt, .010, only=["chest", "trunk"], blend=.1)
    muz = patches("muzzle_pale", core+face, [B("mz", (0, 2.50, 1.20), (.90, .55, .70), lt), B("bro", (.34, 3.20, .98), (.28, .2, .3), "#e8c488", mirror="x")], lt, .008, only=["muzzle", "jowl", "chin", "brow", "cheek"], blend=.08)
    tufts = [T(f"tuft{i}", [(x, y, z, .15), (x*1.1, y-.22, z-.02, .04)], lt, .16) for i, (x, y, z) in enumerate(((0, 1.62, .66), (.20, 1.84, .60), (-.20, 1.84, .60)))]
    tufts += [T("tailtuft", [(1.10, .27, -1.14, .20), (1.75, .13, -1.04, .03)], lt, .08)]
    H = Hide(core+face)
    nose = [B("nose", (0, 2.77, 1.36), (.36, .26, .22), "#1d1614", .03), B("nose_tip", (0, 2.70, 1.38), (.22, .2, .18), "#1d1614", .04),
            B("nostril", (.09, 2.76, 1.46), (.08, .07, .08), "#080606", .01, mode="sub", mirror="x")]
    mouth = [T("philtrum", [(0, 2.68, 1.37, .022), (0, 2.50, 1.345, .018)], "#5a3a28", .008)]
    lips = [groove(f"lip{sg}", H, front, [(0, 2.50), (sg*.17, 2.42), (sg*.34, 2.47)], .026, "#5a3a28", .03) for sg in (1, -1)]
    P, N = Hide(core+face).hits([(A([x, 2.475, 4.]), A([0, 0, -1.])) for x in (0, .10, .20, .31)])
    lipline = [T("lipdark", [(*(p-n*.006), r) for p, n, r in zip(P + np.array([[0,0,0],[0,0,0],[0,.02,0],[0,.06,0]]), N, (.024, .024, .022, .015))], "#6a4430", .006, mirror="x")]
    toes = [B("toegap", (x+a, y, z), (.035, .26, .16), "#9a7448", .008, mode="sub", mirror="x") for x, y, z in ((.50, .16, 1.31), (.93, .13, .88)) for a in (-.095, .095)]
    E = eyes(core+face, (0, 2.95, .40), 25, 3, .135, "#2b170c", .52)
    P, N = Hide(core+face).hits([look((0, 2.95, .40), 25, 3)(0, 0)])
    lid = [T("lid", [(P[0][0]-.15, P[0][1]+.14, P[0][2]+.02, .020), (P[0][0]+.0, P[0][1]+.175, P[0][2]+.035, .024), (P[0][0]+.14, P[0][1]+.10, P[0][2]-.05, .018)], "#cf9f5c", .015, mirror="x")]
    make("puppy", [("Meat", "meat", meat(core, .09), .6),
                   ("Fur", "fur", [grp("coat", [*core, *face, *legs, *paws, *tail, bib, muz, *ears, *tufts, *toes, *nose, *lipline, *lid])], .85),
                   ("Eyes", "obsidian", E, .1)],
         ["dog", "baby dog", "golden retriever puppy"], "Golden puppy sitting: big round head with floppy darker ears, dark eyes and black nose, cream chest, chunky paws and the tail laid out to one side.",
         k=.1, head=((0, 3.36, .42), 1.45), hollow=("Fur",), setting=("farm",))


# ================================================================== trees and plants
from trees01 import Tree, sphere, UP, V
NAT = "everyday/props/nature"
def ground(c, w=20): return box("ground", [0, -w/2, 0], [w, w, w], c, mode="sub")
def leafy_of(t): return [("leaves" if len(t.leaves) == 1 else f"leaves_{i+1}", k, l, [(q[:3], q[3:6], q[6]) for q in pl]) for i, ((k, l), pl) in enumerate(t.leaves.items())]

def apple_tree():
    t = Tree(21, "#7a5a40", "#86664a", "#4a3628")
    t.trunk([(0, -.05, 0, .32), (0, .25, 0, .22), (.02, .70, 0, .175), (0, 1.15, .01, .175), (0, 1.45, 0, .185)], 6, .10, .55)
    for h, a, o, u, r in ((1.22, 1.55, 1.30, 1.25, .12), (1.22, 4.75, 1.30, 1.20, .12), (1.30, .25, 1.05, 1.55, .11), (1.30, 3.35, 1.05, 1.65, .11), (1.38, 2.3, .75, 2.1, .11), (1.38, 5.6, .7, 2.15, .10), (1.42, 1.0, .15, 2.35, .13)): t.limb(h, a, o, u, r, 0, .08)
    M = (0, 2.45, 0); ends = []
    for p in sphere(27, (0, 2.65, 0), (1.75, 1.25), -.62):
        l = t.branch(p, .065, .4, .028); ends.append(l); t.spread("oaktwig", "meadow", l, .68, M, side=1)
    t.grooves(8, .2, 1.15, .025)
    red = []; k = 0
    low = sorted(range(len(ends)), key=lambda i: ends[i][-1][1])
    for i in [j for j in range(27) if j % 4 != 2]:
        e = V(*ends[i][-1][:3]); o = unit(V(e[0], 0, e[2])+V(1e-3, 0, 0)); c = e+o*.03-UP*.062
        red += [ball(f"apple{k}", R(c), [.09, .085, .09], ("#b8241e", "#c93a26")[k % 2]),
                ball(f"dimple{k}", R(c+UP*.044), [.03, .018, .03], "#7a1c14", mode="sub", blend=.005)]
        t.wood.append(spl(f"stalk{k}", [(*e, .018), (*(c+UP*.028), .010)], "#5a4030", 0)); k += 1
    make("apple_tree", [("Wood", "wood", t.wood+[ground("#4a3628")], .9), ("Fruit", "fruit", red, .35)], ["apple", "fruit tree", "orchard tree"],
         "Apple tree: a short straight trunk on flared roots, limbs that fork low into a round crown, red apples hanging at the ends of the branches.",
         pack=NAT, leafy=leafy_of(t), setting=("garden", "farm"), centre=(0, 0))

def banana_plant():
    st, st2, br, leaf1, leaf2, rib = "#8d9a3e", "#a5a84a", "#8a6030", "#62a838", "#479038", "#bcd76c"
    stem = [spl("stem", [(0, -.05, 0, .165), (0, .45, 0, .135), (.01, 1.2, 0, .12), (0, 1.90, 0, .085)], st, 0),
            spl("foot", [(0, -.05, 0, .17), (0, .55, .005, .137)], br, .06)]
    for i, (a, y0, y1) in enumerate(((0.3, .05, 1.0), (2.4, .1, 1.3), (4.5, .2, 1.55), (1.4, .5, 1.75), (3.5, .7, 1.95), (5.6, .9, 1.8))):
        d = V(math.sin(a), 0, math.cos(a)); side = V(math.cos(a), 0, -math.sin(a))
        stem.append(spl(f"sheath{i}", [(*(d*.085+side*.07+UP*y0), .06), (*(d*.11+UP*(y0+y1)/2), .045), (*(d*.14-side*.04+UP*y1), .014)], (st2, br, st)[i % 3], .025))
    leaves = []
    def blade(i, az, base, e0, bend, long, wide, col, pet):
        "leaf: a thin arched shell (ring) with a pointed oval outline, a midrib on top and a few tears"
        d = V(math.cos(math.radians(az)), 0, -math.sin(math.radians(az))); e0r, b = math.radians(e0), math.radians(bend)
        start = V(0, base, 0)+(d*math.cos(e0r)+UP*math.sin(e0r))*pet
        Rr = long/b; c = 2*Rr*math.sin(b/2); cy = -Rr*math.cos(b/2); sag = Rr+cy
        arc = lambda u, up=0.: (c/2+(Rr+up)*math.sin((u-.5)*b), cy+(Rr+up)*math.cos((u-.5)*b))
        outline = grp("outline", [ball("oval", [c*.50, 0, 0], [c*.985, 6, wide], col),
                                  ball("oval2", [c*.64, 0, 0], [c*.68, 6, wide*.93], col, blend=.05)], mode="intersect")
        kids = [cyl("outer", [c/2, cy, 0], Rr+.042, wide+.2, col, axis="z"), cyl("inner", [c/2, cy, 0], Rr-.042, wide+.4, col, axis="z", mode="sub"),
                box("above", [c/2, 2+min(0, sag)-.12, 0], [c+.4, 4, wide+.3], col, mode="intersect"), outline]
        for j, (u, sd) in enumerate(((.36, 1), (.60, -1), (.74, 1))[:0 if i in (5, 6, 7, 8) else 3]):
            u += .05*((i % 3)-1); x, y = arc(u)
            kids.append(box(f"tear{j}", [x+.07, y, sd*wide*.38], [.034, .5, wide*.46], col, mode="sub", rotate=[0, sd*32, 0]))
        rb = spl("midrib", [(*arc(u, .030), 0, r) for u, r in ((0, .040), (.3, .030), (.62, .022), (.96, .012))], rib, .012)
        rb["points"] = [[*arc(u, .022), 0, r] for u, r in ((0, .042), (.3, .033), (.62, .026), (.97, .028))]
        tilt = e0-bend/2
        leaves.append(grp(f"leaf{i}", [grp("blade", [grp("roll", [grp("turn", [grp("shell", kids), rb], rotate=[0, 0, -bend/2])], rotate=[44*math.cos(math.radians(az))*(1-e0/160), 0, 0])], rotate=[0, 0, e0])], at=R(start), rotate=[0, az, 0]))
        mid = V(0, base, 0)+(d*math.cos(e0r)*.45+UP*math.sin(e0r)*.62)*pet
        stem.append(spl(f"petiole{i}", [(0, base-.30, 0, .055), (*mid, .040), (*(start+(d*math.cos(e0r)+UP*math.sin(e0r))*.22), .030)], rib if i % 2 else st2, .03))
    for i, q in enumerate(((8, 1.90, 74, 52, 1.55, .56, leaf1, .42), (172, 1.88, 76, 56, 1.62, .62, leaf1, .46),
                           (-22, 1.82, 46, 56, 1.66, .56, leaf2, .42), (203, 1.80, 48, 60, 1.68, .58, leaf1, .46),
                           (14, 1.70, 24, 66, 1.45, .50, leaf1, .40), (164, 1.68, 24, 62, 1.55, .54, leaf2, .44),
                           (222, 1.62, 16, 80, 1.30, .48, leaf1, .36), (92, 1.82, 55, 75, 1.60, .54, leaf2, .42),
                           (132, 1.72, 27, 68, 1.48, .50, leaf2, .40), (48, 1.66, 20, 75, 1.35, .48, leaf2, .36))): blade(i, *q)
    fruit, sx, sz = [], .48, .22
    stem.append(spl("stalk", [(0, 1.70, 0, .055), (.26, 2.02, .12, .042), (sx, 1.86, sz, .038), (sx+.01, 1.35, sz, .034), (sx, .84, sz, .022)], st2, .02))
    for tier, (y, n, ln) in enumerate(((1.64, 6, .25), (1.42, 6, .27), (1.20, 5, .25))):
        for j in range(n):
            a = math.tau*(j+.5*(tier % 2))/n; d = V(math.sin(a), 0, math.cos(a)); o = V(sx, y, sz)
            fruit.append(spl(f"banana{tier}_{j}", [(*(o+d*.035), .030), (*(o+d*.135-UP*.035), .060), (*(o+d*.185+UP*ln*.32), .057), (*(o+d*.165+UP*ln*.68), .022)], ("#f0cc30", "#e6b824")[(j+tier) % 2], .006))
    bud = [ball("bud", [sx, .80, sz], [.13, .20, .13], "#9a2c34"), ball("bud_tip", [sx, .71, sz], [.07, .12, .07], "#c4582e", blend=.03),
           *[ball(f"floret{j}", R(V(sx, .90, sz)+V(math.sin(j*1.26), 0, math.cos(j*1.26))*.055), [.085, .08, .085], "#d8a028", blend=.008) for j in range(5)]]
    make("banana_plant", [("Stem", "plant", stem+[ground("#6a5024")], .7), ("Leaf", "leaf", leaves, .55), ("Fruit", "fruit", fruit+bud, .45)], ["banana tree", "bananas", "banana palm"],
         "Banana plant: a layered green-brown false stem, a fan of broad torn leaves with pale midribs, and a hanging bunch of yellow bananas with a red bud.",
         pack=NAT, setting=("garden", "farm"), centre=(0, 0))

def bonsai_tree():
    """design in decimetres"""
    ba, ba2, dk, pot, rim = "#76563e", "#8c6a4c", "#4c382a", "#a08a74", "#b09a84"
    pts = [(0, .86, 0, .34), (.02, 1.12, 0, .27), (.28, 1.45, .06, .215), (.22, 1.86, -.02, .185), (-.14, 2.20, -.04, .165), (-.22, 2.55, .04, .150), (.02, 2.90, .06, .130), (.20, 3.22, -.02, .11), (.14, 3.60, 0, .085), (.16, 3.92, 0, .060)]
    wood = [T("trunk", pts, ba)]
    for i, (off, c) in enumerate(((0, ba2), (2.1, dk), (4.2, ba2))):
        q = []
        for j, (x, y, z, r) in enumerate(pts[:-2]):
            a = off+j*.75; q.append((x+math.sin(a)*r*.72, y, z+math.cos(a)*r*.72, r*.45))
        wood.append(T(f"cord{i}", q, c, .05))
    for i, (a, l, r) in enumerate(((.2, .95, .13), (1.35, 1.10, .14), (2.3, .80, .11), (3.3, .85, .11), (4.4, 1.05, .14), (5.5, .90, .12), (.8, .70, .10))):
        d = V(math.sin(a), 0, math.cos(a)); e = V(math.sin(a+.35), 0, math.cos(a+.35))
        wood.append(T(f"root{i}", [(*(d*.10+UP*1.36), r), (*(d*.36+UP*1.02), r*.85), (*(e*l*.72+UP*.90), r*.55), (*(e*l+UP*.84), r*.28)], (ba, ba2)[i % 2], .09))
    pads = []
    def limb(n, p, r):
        wood.append(T(n, [(x, y, z, rr) for (x, y, z), rr in zip(p, r)], ba, .06))
    limb("low_l", [(-.16, 2.20, 0), (-.55, 2.16, .10), (-.95, 2.34, .02), (-1.42, 2.36, .06)], (.11, .085, .07, .045))
    limb("low_r", [(-.12, 2.52, 0), (.35, 2.70, -.05), (.62, 2.40, .04), (1.50, 2.30, .02)], (.095, .08, .065, .042))
    limb("mid_l", [(.0, 2.90, 0), (-.30, 3.02, -.12), (-.52, 3.22, .02), (-.92, 3.28, .06)], (.085, .065, .055, .04))
    limb("mid_r", [(.18, 3.18, 0), (.46, 3.16, .10), (.70, 3.30, -.02), (1.04, 3.30, -.04)], (.08, .062, .052, .04))
    limb("back", [(-.05, 2.78, 0), (.05, 2.95, -.42), (-.10, 3.02, -.75), (.05, 3.05, -.95)], (.08, .06, .05, .038))
    def pad(x, y, z, w, ax=0., seed=1):
        "a flat cloud: twigs fanned from the end of a limb, each on its own little fork"
        g = random.Random(seed); o = V(x, y, z)
        for i in range(4):
            a = math.tau*i/4+seed+g.uniform(-.4, .4); d = V(math.sin(a), 0, math.cos(a)*.75); q = o+d*w*g.uniform(.26, .36)+UP*g.uniform(.06, .26); m = (o+q)/2+UP*g.uniform(-.05, .09)
            wood.append(T(f"twig{seed}_{i}", [(*o, .044), (*m, .032), (*q, .020)], ba2, .03))
            sd = V(d[2], 0, -d[0])*(1 if i % 2 else -1); f = m+sd*w*.13+UP*.10; wood.append(T(f"fk{seed}_{i}", [(*m, .028), (*f, .018)], ba, .02))
            pads.append((q, d+UP*.12, w*.11*g.uniform(.9, 1.1))); pads.append((f, sd+UP*.1, w*.08))
        q = o+V(w*.05, w*.19, w*.03); wood.append(T(f"top{seed}", [(*o, .045), (*((o+q)/2+V(.05, 0, 0)), .030), (*q, .019)], ba2, .03)); pads.append((q, V(1, .1, .3), w*.12))
    pad(-1.42, 2.36, .06, 1.30, seed=1); pad(1.50, 2.30, .02, 1.30, seed=2); pad(-.92, 3.28, .06, 1.20, seed=3); pad(1.04, 3.30, -.04, 1.15, seed=4)
    pad(.05, 3.05, -.95, 1.0, seed=5); pad(.16, 3.95, 0, 1.45, seed=6)
    body = [box("body", [0, .52, 0], [2.80, .70, 1.85], pot, round=.45), box("upper", [0, .72, 0], [2.90, .40, 1.95], pot, round=.25, blend=.12),
            box("rim", [0, .97, 0], [3.10, .17, 2.14], rim, round=.55), box("hollow", [0, 1.08, 0], [2.76, .62, 1.80], "#6e5c4c", round=.2, mode="sub"),
            grp("feet", [box("foot", [1.00, .10, .68], [.52, .24, .34], pot, round=.2)], mirror="xz")]
    soil = [box("soil", [0, .80, 0], [2.82, .22, 1.86], "#4e3a26", round=.15)]
    g = random.Random(7); moss = [ball(f"moss{i}", R(V(x, .90, z)), [g.uniform(.55, .85), .13, g.uniform(.4, .6)], ("#6d7c2c", "#5c6e28")[i % 2], blend=.05)
                                  for i, (x, z) in enumerate(((-.95, .45), (-.30, .55), (.55, .50), (1.0, .10), (-.95, -.30), (.35, -.50), (-.25, -.45), (.9, -.45)))]
    make("bonsai_tree", [("Wood", "wood", wood, .9), ("Pot", "ceramic", body, .45), ("Soil", "soil", soil, .95), ("Moss", "moss", moss, .9)], ["bonsai", "miniature tree", "potted tree"],
         "Bonsai: a gnarled S-bent trunk on spreading roots, limbs ending in flat clouds, in a shallow stoneware tray with soil and moss.",
         pack=NAT, k=.1, leafy=[("leaves", "pinepad", "meadow", pads)], setting=("home", "garden"), centre=(0, 0))

def bush():
    t = Tree(31, "#6e5138", "#7d5e42", "#4a3628")
    t.wood.append(ball("stool", [0, .02, 0], [.22, .16, .22], "#4a3628"))
    g = random.Random(5); n = 0
    def stem(pts, c): t.wood.append(spl(f"stem{len(t.wood)}", pts, c, .015))
    for i, p in enumerate(sphere(15, (0, .52, 0), (.50, .34), -.50)):
        d = unit(V(p[0], 0, p[2])+V(1e-4, 0, 0)); e = V(*p); a = d*.06+UP*.05; side = unit(np.cross(d, UP))*(1 if i % 2 else -1)
        m1 = a+(e-a)*.30+UP*.09+side*.06; m2 = a+(e-a)*.66+UP*.02-side*.04
        stem([(*(d*.03+UP*.02), .040), (*m1, .028), (*m2, .020), (*e, .012)], t.c[i % 2])
        for k, (o0, sg, ln, up) in enumerate(((m1, 1, .24, .13), (m2, -1, .18, .10), (m1, -1, .15, .20))):
            f = o0+side*sg*ln*.6+d*ln*.45+UP*up; mid = o0+(f-o0)*.5+side*sg*.04-UP*.01
            stem([(*o0, .019), (*mid, .014), (*f, .011)], t.c[(i+k) % 2])
            t.leaf("oaktwig", "meadow", f, unit(f-V(0, .3, 0))+UP*.3, .22*g.uniform(.85, 1.1))
        t.leaf("oaktwig", "meadow", e, unit(e-V(0, .35, 0))+UP*.45, .28*g.uniform(.9, 1.1))
    for i in range(6):
        a = math.tau*i/6+.3; d = V(math.sin(a), 0, math.cos(a)); stem([(*(d*.05+UP*.08), .050), (*(d*.15+UP*.035), .035), (*(d*.26+UP*.0), .016)], t.c[i % 2])
    make("bush", [("Wood", "wood", t.wood+[ground("#4a3628", 4)], .9)], ["shrub", "hedge bush", "plant"], "Round bush: many short forking stems from one stool, filling a low dome.",
         pack=NAT, leafy=leafy_of(t), setting=("garden", "forest"), centre=(0, 0))

def fern():
    """design in decimetres: arching fronds of paired leaflets in a grey pot"""
    greens = ("#4f9632", "#66b23c", "#428230")
    pot = [lathe("pot", [0, 1.35, 0], [[.82, -1.35], [1.06, -1.20], [1.36, -.20], [1.36, .55], [1.26, 1.05], [1.36, 1.20], [1.32, 1.35]], "#8f887f"),
           cyl("hollow", [0, 2.55, 0], 1.20, .9, "#6c665e", mode="sub", round=.1)]
    soil = [cyl("soil", [0, 2.16, 0], 1.26, .24, "#4a3624", round=.3)]
    frond = []; g = random.Random(11)
    def one(i, az, out, up, drop, c):
        "an arched blade (ring) with a pointed outline, sawn into leaflets by one repeated cut on each side"
        a_, b_ = V(0, 2.2, 0), V(out, 2.2+up-drop, 0); ch = b_-a_; cl = np.linalg.norm(ch); tilt = math.degrees(math.atan2(ch[1], ch[0]))
        sag = min(cl*.42, up*.80+drop*.20); Rr = (cl*cl/4+sag*sag)/(2*sag); cy = sag-Rr; w = g.uniform(1.15, 1.35); n = 9; dx = cl*.76/n
        outline = grp("outline", [ball("lens_a", [cl*.5, 0, w*.5], [cl*1.17, 9, 2*w], c), ball("lens_b", [cl*.5, 0, -w*.5], [cl*1.17, 9, 2*w], c, mode="intersect")], mode="intersect")
        saw = grp("saw", [grp("cut", [box("v", [0, 0, w*.50], [dx*.36, 6, w*.80], c, rotate=[0, 26, 0])], mirror="z")], at=[cl*0.62, 0, 0], mode="sub", repeat=lin(n, 1, 1, dx, 0, 0))
        shell = grp("shell", [cyl("outer", [cl/2, cy, 0], Rr+.08, w+.3, c, axis="z"), cyl("inner", [cl/2, cy, 0], Rr-.08, w+.6, c, axis="z", mode="sub"),
                              box("above", [cl/2, 3-.25, 0], [cl+.5, 6, w+.4], c, mode="intersect"), outline, saw])
        arc = lambda u: (cl/2+(Rr+.05)*math.sin((u-.5)*2*math.asin(min(1, cl/2/Rr))), cy+(Rr+.05)*math.cos((u-.5)*2*math.asin(min(1, cl/2/Rr))), 0)
        rb = T("rib", [(*arc(u), r) for u, r in ((0, .085), (.36, .062), (.70, .045), (.97, .025))], "#79a83e", .02)
        frond.append(grp(f"frond{i}", [grp("tilted", [shell, rb], rotate=[0, 0, tilt])], at=R(a_), rotate=[0, math.degrees(az)-90, 0]))
    spec = [(0, 2.6, 2.5, 1.8), (1, 3.3, 1.7, 2.6), (2, 2.9, 2.6, 1.5)]
    for i in range(9): one(i, math.tau*i/9+.25+0, g.uniform(3.9, 4.4), g.uniform(1.6, 2.2), g.uniform(2.3, 3.1), greens[i % 3])
    for i in range(7): one(9+i, math.tau*i/7+.6, g.uniform(2.8, 3.4), g.uniform(3.0, 3.7), g.uniform(1.1, 1.8), greens[(i+1) % 3])
    for i in range(3): one(16+i, math.tau*i/3+1.1, g.uniform(.8, 1.3), g.uniform(3.9, 4.4), g.uniform(.35, .8), greens[1])
    make("fern", [("Plant", "plant", frond, .65), ("Pot", "ceramic", pot, .5), ("Soil", "soil", soil, .95)], ["boston fern", "potted fern", "house plant"],
         "Fern in a grey pot: a fountain of arching fronds with paired leaflets that hang over the rim.",
         pack=NAT, k=.073, setting=("home", "garden"), centre=(0, 0))


# ------------------------------------------------------------------ small plants and wood
from sdfkit import almond

def ivy():
    """design in decimetres, from the picture's pixels; back towards the wall (-z)"""
    P = lambda px, py, z=0.: V((px-255)*.017, (460-py)*.017, z)
    greens = ("#3f7a34", "#4d8c3a", "#356a2e", "#5c9a3e"); vein = "#a6c47c"
    leaves, stems = [], []
    def leaf(at, sz, turn, yaw, pitch, c):
        w = .17
        kids = [almond("mid", [0, -.52, 0], .29, .50, w, c), ball("fill", [0, -.34, 0], [.56, .48, w], c)]
        for sg in (1, -1):
            kids += [almond(f"side{sg}", [sg*.25, -.39, 0], .20, .40, w, c, rotate=[0, 0, sg*57]), almond(f"top{sg}", [sg*.20, -.17, 0], .17, .29, w, c, rotate=[0, 0, sg*103])]
        kids += [box("vein", [0, -.47, .0], [.040, .80, w+.035], vein)]+[box(f"vein{sg}", [sg*.19, -.32, 0], [.032, .44, w+.03], vein, rotate=[0, 0, sg*58]) for sg in (1, -1)]
        leaves.append(grp(f"leaf{len(leaves)}", kids, at=R(at), rotate=[pitch, yaw, turn], size=round(sz, 3)))
    g = random.Random(8); hub = P(258, 100, .45)
    stems.append(ball("crown", R(hub), [.55, .45, .55], "#4a6a2a"))
    # the bush: (px, py of the leaf's stalk end, length in px, turn, depth)
    bush = [(236, 205, 74, 8, 2.0), (180, 170, 64, -30, 1.75), (172, 215, 60, -12, 1.35), (155, 130, 56, -55, 1.3), (210, 140, 52, -10, 2.1), (285, 120, 58, 25, 2.1), (330, 135, 54, 50, 1.5),
            (250, 85, 54, -5, 2.0), (185, 90, 50, -60, 1.55), (315, 85, 56, 40, 1.65), (140, 100, 46, -80, .8), (365, 120, 50, 75, .8), (225, 62, 46, -125, 1.3), (285, 55, 48, 130, 1.25),
            (345, 185, 52, 30, 1.0), (290, 185, 56, 14, 1.75), (270, 232, 46, 5, 1.0), (150, 62, 36, -130, .55), (325, 55, 40, 140, .6), (365, 90, 36, 115, .45), (122, 140, 40, -75, .7),
            (380, 170, 38, 30, .5), (205, 110, 50, -35, 1.9), (300, 150, 52, 30, 1.95), (255, 150, 56, -8, 2.3), (200, 60, 38, -150, .7), (255, 45, 40, 175, .8), (135, 190, 34, -40, .6),
            (240, 120, 60, -40, .8), (300, 130, 56, 45, .8)]
    for i, (px, py, ln, turn, z) in enumerate(bush):
        at = P(px, py-ln*.35, z); out = V((px-255)/130, (130-py)/110, 0)
        leaf(at, ln*.017*1.12, turn+g.uniform(-6, 6), max(-45, min(45, out[0]*34))+g.uniform(-10, 10), max(-40, min(25, -out[1]*30))+g.uniform(-8, 8), greens[i % 4])
        mid = (hub+at)/2+V(0, .15, -.1)
        stems.append(spl(f"petiole{i}", [(*hub, .085), (*mid, .060), (*at, .050)], "#5f7c2e", 0))
    trails = {"lt": [(215, 150, .9), (185, 240, 1.1), (185, 330, .8), (178, 385, .7), (135, 440, .6), (85, 452, .5)],
              "rt": [(300, 160, .9), (318, 260, 1.1), (322, 345, .8), (352, 395, .7), (388, 440, .6), (424, 448, .5)],
              "ls": [(165, 140, .8), (128, 178, .9), (92, 212, .7), (48, 232, .5)], "rs": [(350, 160, .8), (385, 225, .9), (415, 248, .7), (455, 250, .5)]}
    for n, t in trails.items():
        pts = [(*P(x, y, z), r) for (x, y, z), r in zip(t, (.085, .075, .068, .062, .058, .055))]
        stems.append(spl("trail_"+n, [(*hub, .09), *pts], "#6f8c34", 0))
    on = [("lt", 176, 265, 46, -32), ("lt", 205, 262, 40, 48), ("lt", 188, 318, 38, -55), ("lt", 190, 352, 42, 30), ("lt", 160, 395, 34, -50), ("lt", 143, 432, 26, 40), ("lt", 100, 446, 28, -100),
          ("rt", 318, 262, 42, 38), ("rt", 305, 300, 40, -42), ("rt", 345, 325, 36, 40), ("rt", 326, 355, 40, -35), ("rt", 362, 375, 34, 36), ("rt", 378, 420, 26, -30), ("rt", 412, 440, 24, 110),
          ("ls", 112, 190, 26, 20), ("ls", 82, 214, 24, -130), ("ls", 56, 230, 20, -80), ("rs", 398, 228, 28, 95), ("rs", 428, 248, 22, 150), ("rs", 452, 248, 20, 80)]
    for i, (n, px, py, ln, turn) in enumerate(on):
        t = trails[n]; k = min(range(len(t)), key=lambda j: math.hypot(t[j][0]-px, t[j][1]-py))
        at = P(px, py-ln*.30, t[k][2]+.12); line = curve([(*P(x, y, z), .05) for x, y, z in [(258, 100, .45), *t]], 16)
        near = min(line, key=lambda q: np.linalg.norm(q[:3]-at))[:3]
        leaf(at, ln*.017*1.2, turn, g.uniform(-25, 25), g.uniform(-20, 10), greens[(i+1) % 4])
        stems.append(CY(f"stalk{i}", near, at+V(0, -.08, 0), .055, "#6f8c34"))
    make("ivy", [("Stem", "plant", stems, .7), ("Leaf", "ivy", leaves, .5)], ["ivy plant", "creeper", "trailing plant", "vine"],
         "Ivy: a clump of five-lobed leaves with pale veins and four trailing shoots that hang down with smaller leaves.",
         pack=NAT, k=.1, mount="wall", setting=("garden", "ruins"))

def lavender():
    """design in decimetres, from the picture's pixels"""
    P = lambda px, py, z=0.: V((px-255)*.0133, (460-py)*.0133, z)
    st, fl = ("#7d9a5a", "#6c8a4c"), ("#8a6cc8", "#7a5cbc", "#9c82d6")
    stems, flowers = [], []; g = random.Random(4)
    #       tip              depth  whorls
    spikes = [(122, 162, .25, 5), (158, 92, -.45, 6), (212, 150, .75, 5), (271, 52, .05, 7), (318, 142, -.75, 5), (362, 90, .35, 6), (394, 165, -.20, 5), (240, 215, -.95, 4), (295, 205, .95, 4)]
    for i, (px, py, z, n) in enumerate(spikes):
        base = V(g.uniform(-.14, .14)+(px-255)*.0022, -.02, z*.18); tip = P(px, py, z); mid = base+(tip-base)*.5-V((px-255)*.0028, -.1, z*.12)
        stems.append(spl(f"stem{i}", [(*base, .062), (*mid, .056), (*tip, .040)], st[i % 2], 0))
        line = curve([(*base, .05), (*mid, .05), (*tip, .05)], 40)[:, :3]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        at = lambda d: A([np.interp(d, arc, line[:, c]) for c in range(3)])
        d = arc[-1]-.10
        for w in range(n+1):
            c = at(d); ax = unit(at(d+.05)-at(d-.05)); u = unit(np.cross(ax, A([0, 0, 1.]))); v = np.cross(u, ax)
            grow = min(1, .55+.16*w)
            if w == n: c = at(d-.34); grow = .8
            for j in range(5):
                a = math.tau*(j+.5*(w % 2))/5; out = u*math.cos(a)+v*math.sin(a); dr = unit(out*.8+ax*.75)
                flowers.append(F(f"f{i}_{w}_{j}", c+out*.02, c+dr*.30*grow, .155*grow, .155*grow, fl[(i+j+w) % 3], nrm=out, long=1.15))
            d -= .245+.022*w
        flowers.append(F(f"bud{i}", at(arc[-1]-.08), at(arc[-1])+unit(at(arc[-1])-at(arc[-1]-.1))*.17, .15, .15, fl[2], nrm=X))
    for i, (px, py, z) in enumerate(((192, 368, .35), (316, 372, .25), (222, 350, -.5), (292, 345, -.4), (245, 372, .55))):
        a = V((px-255)*.0015, .35, z*.2); b = P(px, py, z)
        stems.append(F(f"leaf{i}", a, b, .19, .11, st[(i+1) % 2], nrm=unit(V(0, .3, 1)), long=1.1))
    make("lavender", [("Stem", "herb", stems, .75), ("Flower", "flower", flowers, .65)], ["lavender bunch", "lavender flowers", "herb"],
         "Lavender: a bunch of slim sage-green stems fanning out, each ending in a spike of whorled purple florets, with a few narrow leaves low down.",
         pack=NAT, k=.1, setting=("garden", "farm"), centre=(0, 0))

def log():
    bk, bk2, wd, ring_, core = "#978470", "#685544", "#d9b27a", "#b4865a", "#c49a66"
    R0, Lh, y = .27, .70, .268
    def skin(n, r, c): return spl(n, [(-Lh-.3, y, 0, r*1.03), (-.25, y+.006, .004, r*.985), (.22, y-.004, -.004, r*1.02), (Lh+.3, y, 0, r*.97)], c, 0)
    def clip(c, h=Lh): return BX("ends", [0, y, 0], [2*h, 1.5, 1.5], c, mode="intersect")
    bark = [skin("trunk", R0, bk), clip(bk)]
    stubs = [((.12, y+.10, .06), (.30, y+.47, .12), .125, .095), ((.20, y-.02, .15), (.36, y-.07, .48), .105, .085)]
    for i, (a, b, r0, r1) in enumerate(stubs):
        a, b = A(a), A(b); bark.append(spl(f"stub{i}", [(*a, r0*1.35), (*(a+(b-a)*.4), r0*.98), (*b, r1)], bk, .06))
        bark.append(BX(f"stubend{i}", R(b+unit(b-a)*.25), [.5, .5, .5], bk, mode="sub", rotate=frame(unit(b-a), (0, 1, 0) if abs(unit(b-a)[1]) < .9 else (1, 0, 0))))
    g = random.Random(9)
    for i in range(20):
        a = math.tau*i/20+g.uniform(-.1, .1); x0 = g.uniform(-.78, .1); ln = g.uniform(.45, .9); r = R0+.012
        pts = [(x0+ln*u, y+r*math.cos(a+w), r*math.sin(a+w), rr) for u, w, rr in ((0, 0, .006), (.35, .05, .021), (.68, -.04, .019), (1, .03, .006))]
        bark.append(spl(f"furrow{i}", pts, bk2, .012, mode="sub"))
    bark.append(cyl("bore", [0, y, 0], R0-.035, 2.2, core, axis="x", mode="sub"))
    bark.append(ball("knot", [-.02, y+.10, .245], [.11, .11, .09], bk2))
    wood = [cyl("heart", [0, y, 0], R0-.030, 2*Lh+.004, wd, axis="x", round=0), ball("knot_face", [-.02, y+.103, .283], [.072, .072, .05], wd, blend=.01)]
    for sg in (1, -1):
        for j, r in enumerate((.19, .13, .07)):
            wood.append(grp(f"ring{sg}{j}", [cyl("o", [0, 0, 0], r, .010, ring_, axis="x"), cyl("i", [0, 0, 0], r-.014, .1, ring_, axis="x", mode="sub")], at=[sg*(Lh+.001), y+.008*j, .006*j]))
        wood.append(ball(f"pith{sg}", [sg*(Lh+.0), y+.024, .018], [.012, .045, .045], ring_))
        for j, (a, l) in enumerate(((.4, .24), (2.7, .20), (4.3, .26))):
            wood.append(BX(f"crack{sg}{j}", [sg*Lh, y+math.cos(a)*(R0-l/2), math.sin(a)*(R0-l/2)], [.05, l, .009], "#6e4c30", rotate=[math.degrees(a), 0, 0], mode="sub"))
    for i, (a, b, r0, r1) in enumerate(stubs):
        a, b = A(a), A(b); d = unit(b-a)
        wood.append(CY(f"stubwood{i}", a+(b-a)*.4, b+d*.006, r1*.80, wd, 0))
        bark.append(CY(f"stubbore{i}", a+(b-a)*.75, b+d*.1, r1*.80, core, 0, mode="sub"))
    make("log", [("Bark", "bark", bark, .95), ("Wood", "log", wood, .8)], ["wooden log", "tree trunk", "firewood", "timber"],
         "Log: a thick sawn length of trunk lying on the ground with furrowed grey-brown bark, two branch stubs and pale end grain with rings and cracks.",
         pack=NAT, setting=("forest", "camp"), centre=(0, 0))

def pine_cone():
    """design in centimetres"""
    dk, br, br2, tip = "#4a3022", "#7a5236", "#8a5f3e", "#c4986c"
    scales = [LA("core", [0, 0, 0], [[.6, .35], [2.2, .9], [2.6, 3.0], [2.0, 6.0], [.9, 8.4], [.25, 9.4]], dk)]
    ys, rs = [0.3, 1.2, 2.6, 4.0, 5.6, 7.2, 8.6, 10], [2.7, 3.8, 4.35, 4.1, 3.3, 2.3, 1.3, .5]
    n = 62
    for i in range(n):
        u = (i+.5)/n; y = .55+8.6*u**1.04; a = i*2.399963; Ro = float(np.interp(y, ys, rs))
        el = -4+78*u**1.4; e = math.radians(el); d = V(math.sin(a), 0, math.cos(a))
        start = V(0, y-.1, 0)+d*Ro*.22; end = V(0, y, 0)+d*Ro*.93+UP*math.sin(e)*Ro*.35
        dr = unit(end-start); side = V(math.cos(a), 0, -math.sin(a)); nrm = unit(np.cross(dr, side)); nrm = nrm if nrm[1] > 0 else -nrm
        w = 1.95*min(1, .42+Ro/5.2)*(1 if u < .9 else .65)
        scales.append(F(f"scale{i}", start, end, w, .62, (br, br2)[i % 2], nrm=nrm, long=1.18))
        lip = end+dr*.10+nrm*.20
        scales.append(ball(f"lip{i}", R(lip), [w*.86, .46, .74], tip, rotate=euler(np.column_stack([np.cross(nrm, dr), nrm, dr]))))
    scales += [F(f"top{i}", V(0, 8.6, 0), V(math.sin(i*2.1)*.55, 10.2, math.cos(i*2.1)*.55), .85, .6, br, nrm=V(math.sin(i*2.1), .2, math.cos(i*2.1))) for i in range(3)]
    scales.append(ball("seat", [0, .42, 0], [2.6, .85, 2.6], br))
    make("pine_cone", [("Wood", "wood", scales+[box("ground", [0, -5, 0], [20, 10, 20], dk, mode="sub")], .85)], ["pinecone", "conifer cone", "fir cone"],
         "Pine cone standing upright: an egg-shaped spiral of open brown scales with pale tips round a dark core.",
         pack=NAT, k=.01, setting=("forest",), centre=(0, 0))

def sunflower():
    """design in decimetres, from the picture's pixels"""
    P = lambda px, py, z=0.: V((px-255)*.040, (462-py)*.040, z)
    ye, ye2, yd, gr, gr2, vein = "#ffdc18", "#ffea3a", "#f7c010", "#5f8f3a", "#4c7c30", "#9cc066"
    hy = P(255, 170)[1]
    petals = []
    for row, (m, b, a, rad_, z, c, off) in enumerate(((22, 1.55, .47, 3.55, -.06, yd, 0), (22, 1.45, .46, 3.35, .20, ye, .5))):
        for i in range(m):
            ang = 360*(i+off)/m; t = math.radians(ang); q = (1, .93, 1.04, .96)[(i*3+row) % 4]
            petals.append(grp(f"petal{row}_{i}", [grp("tipped", [almond("p", [0, rad_*q, 0], a, b*q, .19, c if (i+row) % 3 else ye2, grow=.035), box("crease", [0, rad_*q-.2, .09], [.05, b*1.3, .05], yd, mode="sub")], rotate=[5-6*row, 0, 0])],
                              at=[0, hy, z], rotate=[0, 0, ang]))
    disc = [cyl("plate", [0, hy, .14], 2.38, .46, "#5c3414", axis="z", round=.7),
            ball("dome", [0, hy, .24], [4.15, 4.15, .95], "#7a4618"),
            ball("eye", [0, hy, .55], [2.05, 2.05, .60], "#5a5418"), ball("pit", [0, hy, .84], [.75, .75, .14], "#3e4214"),
            *[ball(f"bead{i}", [2.14*math.sin(math.tau*i/34), hy+2.14*math.cos(math.tau*i/34), .38], [.36, .36, .34], ("#6a3a10", "#8a5418")[i % 2]) for i in range(34)],
            *[ball(f"seed{i}", [1.45*math.sin(math.tau*(i+.5)/22), hy+1.45*math.cos(math.tau*(i+.5)/22), .62], [.30, .30, .22], "#53300f") for i in range(22)]]
    back = [ball("cup", [0, hy, -.30], [4.2, 4.2, 1.15], gr2)]
    for i in range(16):
        back.append(grp(f"bract{i}", [almond("b", [0, 2.55, 0], .46, 1.05, .20, gr if i % 2 else gr2)], at=[0, hy, -.27], rotate=[0, 0, 360*(i+.3)/16]))
    stem = [spl("stem", [(0, -.05, 0, .27), (.03, 3.5, .0, .235), (-.02, 6.5, -.15, .215), (0, 9.4, -.55, .21), (0, hy, -.55, .30)], gr, 0)]
    leaves = []
    #        node y   base of the blade   tip          half width  depth
    for i, (ny, b, tp, w, z) in enumerate(((5.7, (213, 284), (108, 313), .92, .35), (6.0, (298, 284), (408, 301), .90, -.35), (1.9, (222, 362), (110, 437), 1.42, .15), (2.6, (288, 362), (394, 440), 1.46, -.1))):
        B0, T0 = P(*b, z), P(*tp, z*1.6+.5); d = T0-B0; ln = np.linalg.norm(d); yv = unit(d); zv = unit(V(0, .75, 1)-yv*(V(0, .75, 1)@yv)); M = np.column_stack([np.cross(yv, zv), yv, zv])
        hl = ln/2
        kids = [almond("blade", [0, hl, 0], w, hl, .18, gr if i % 2 else "#679a3e"),
                *[cyl(f"lobe{sg}", [sg*w*.36, hl*.56, 0], w*.64, .18, gr if i % 2 else "#679a3e", axis="z") for sg in (1, -1)],
                box("midrib", [0, hl*.92, 0], [.09, ln*.86, .24], vein)]
        for j, u in enumerate((.42, .78, 1.14)):
            kids += [box(f"vein{j}{sg}", [sg*w*.30, hl*u+w*.20, 0], [.055, w*.72, .22], vein, rotate=[0, 0, -sg*52]) for sg in (1, -1)]
        leaves.append(grp(f"leaf{i}", kids, at=R(B0), rotate=euler(M)))
        a = V(0, ny, -.1 if ny > 5 else 0)
        stem.append(spl(f"petiole{i}", [(*a, .15), (*((a+B0)/2+V(0, .45, 0)), .10), (*(B0+yv*.15), .085)], gr, .06))
    make("sunflower", [("Stem", "plant", stem, .7), ("Leaf", "leaf", leaves, .65), ("Flower", "flower", [*back, *petals, *disc], .6)], ["sunflower plant", "flower", "tall flower"],
         "Sunflower: a tall green stalk with four broad heart-shaped leaves and one big head facing front, two rings of yellow petals round a brown seed disc.",
         pack=NAT, k=.1, setting=("garden", "farm"), centre=(0, 0))

def tree_stump():
    bk, bk2, bk3, wd, ring_ = "#9a8266", "#675440", "#ac906c", "#dcb57e", "#b88a5c"
    bark = [LA("trunk", [0, 0, 0], [[.325, -.05], [.320, .06], [.312, .17], [.310, .34], [.318, .50], [.310, .535]], bk)]
    g = random.Random(12)
    for i, a in enumerate((.35, 1.5, 2.55, 3.7, 4.75, 5.7)):
        d = V(math.sin(a), 0, math.cos(a)); l = g.uniform(.418, .452)
        bark.append(spl(f"root{i}", [(*(d*.24+UP*.36), .055), (*(d*.32+UP*.15), .072), (*(d*l*.86+UP*.04), .052), (*(d*l*1.05+UP*.006), .018)], (bk, bk3)[i % 2], .045))
    F_ = Hide(list(bark))
    for i in range(19):
        a = math.tau*i/19+g.uniform(-.07, .07); lo, hi = g.uniform(.02, .2), g.uniform(.38, .62); pts = []
        for j in range(4):
            yy = lo+(hi-lo)*j/3; d = V(math.sin(a+.05*math.sin(j*2+i)), 0, math.cos(a+.05*math.sin(j*2+i))); h = F_.hits([(V(0, yy, 0)+d*2, -d)])[0][0]
            pts.append((*(h+d*.008), (.007, .019, .018, .007)[j]))
        if len(pts) > 2: bark.append(spl(f"furrow{i}", pts, bk2, .010, mode="sub"))
    bark.append(cyl("bore", [0, .55, 0], .275, .96, "#a8825a", mode="sub"))
    bark.append(box("ground", [0, -.5, 0], [3, 1, 3], bk2, mode="sub"))
    wood = [cyl("heart", [0, .29, 0], .286, .50, wd, round=0)]
    for j, r in enumerate((.225, .165, .105, .05)):
        wood.append(grp(f"ring{j}", [cyl("o", [0, 0, 0], r, .008, ring_), cyl("i", [0, 0, 0], r-.013, .1, ring_, mode="sub")], at=[.008*j, .541, .006*j]))
    for j, (a, l) in enumerate(((.5, .25), (2.3, .17), (3.6, .22), (5.2, .15))):
        wood.append(BX(f"crack{j}", [math.sin(a)*(.285-l/2), .54, math.cos(a)*(.285-l/2)], [.010, .05, l], "#75522f", rotate=[0, math.degrees(a), 0], mode="sub"))
    for a in (.9, 2.9, 4.2):
        bark.append(BX(f"notch{a}", [math.sin(a)*.315, .55, math.cos(a)*.315], [.028, .13, .09], bk2, rotate=[0, math.degrees(a), 0], mode="sub"))
    make("tree_stump", [("Bark", "bark", bark, .95), ("Wood", "log", wood, .8)], ["stump", "chopping block", "cut tree"],
         "Tree stump: a short furrowed trunk on six spreading roots, sawn flat on top with pale end grain, rings and cracks.",
         pack=NAT, setting=("forest", "camp"), centre=(0, 0))


TYPES = {f.__name__: f for f in (mongoose, orca, puppy, apple_tree, banana_plant, bonsai_tree, bush, fern, ivy, lavender, log, pine_cone, sunflower, tree_stump)}
if __name__ == "__main__":
    for n in sys.argv[1:] or TYPES: TYPES[n]()
