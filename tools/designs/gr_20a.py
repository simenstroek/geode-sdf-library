"""Grow sheet 20, rows 1-2: fruit and vegetables at true size."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

KITCHEN = {"mount": "surface", "setting": ["kitchen"]}
BROWN, LEAF, RIB = "#6e4a28", "#4f8a34", "#9fc468"
rnd = random.Random(20)


# ---- small maths ----
def rot(a, p):
    """p turned as Geode turns a shape: x, then y, then z."""
    x, y, z = p; ax, ay, az = a
    y, z = y*cs(ax)-z*sn(ax), y*sn(ax)+z*cs(ax)
    x, z = x*cs(ay)+z*sn(ay), -x*sn(ay)+z*cs(ay)
    x, y = x*cs(az)-y*sn(az), x*sn(az)+y*cs(az)
    return (x, y, z)


# ---- the apple: its outline from the side (radius / R, height / H), shoulders wider than the foot ----
APPLE = [(.34, 0), (.60, .035), (.82, .14), (.95, .31), (1.0, .50), (1.0, .66), (.95, .80), (.82, .91), (.60, .975), (.34, 1.0)]
def rad_at(R, t):
    for (r0, t0), (r1, t1) in zip(APPLE, APPLE[1:]):
        if t0 <= t <= t1: return R*(r0+(r1-r0)*(t-t0)/(t1-t0))
    return R*.34
def body(R, c, k=1.0, n="body"):
    """Apple standing on y 0, 2R wide, 1.82R high; k swells or shrinks it about its middle."""
    H = 1.82*R; m = H/2
    g = [lathe("skin", [0, 0, 0], [[r*R*k, m+(t*H-m)*k] for r, t in APPLE], c),
         ball("shoulder", [.20*R*k, m+.14*H*k, .04*R], [1.55*R*k, 1.22*R*k, 1.58*R*k], c, blend=.3*R),
         ball("belly", [-.10*R*k, m-.06*H*k, .09*R*k], [1.86*R*k, 1.45*R*k, 1.80*R*k], c, blend=.3*R),
         ball("dimple", [0, m+.55*H*k, 0], [.80*R, .34*R, .80*R], c, mode="sub", blend=.22*R),
         ball("eye", [0, m-.52*H*k, 0], [.40*R, .22*R, .40*R], c, mode="sub", blend=.1*R)]
    return grp(n, g)
def on(R, az, t, out=0.0):
    """Point on the apple's skin: az degrees from +z toward +x, t the height fraction."""
    r = rad_at(R, t)+out
    return [r*sn(az), t*1.82*R, r*cs(az)]
def skin(n, R, spots, c, k=1.012):
    """Patches of another colour lying in the surface."""
    return grp(n, [grp("spots", spots), grp("over", [body(R, c, k)], mode="intersect")])
def stalk(R, c=BROWN, t=.0022, lean=.3):
    H = 1.82*R
    return [rod("stalk", [0, H*.84, 0], [lean*R*.3, H+.20*R, 0], t, c, round_=.6), rod("stalk_tip", [lean*R*.3, H+.19*R, 0], [lean*R*.85, H+.50*R, 0], t*1.15, c, round_=.6)]

def cut_apple(R, peel, flesh, seed, rote, at, angle=78, core="#e6d08c"):
    """A wedge of apple: one cut face is z = 0 looking to +z, the skin side toward +x. Returns (skin shapes, flesh shapes) turned by rote and set on height at[1]."""
    H = 1.82*R
    def wedge(n, kid, d):
        # the two cut planes through the core, moved outward by d
        g = [kid, bx("front", -2*R, 2*R, -R, 3*R, -2*R, d, peel, mode="intersect")]
        if angle < 180:
            g.append(grp("second", [bx("half", -d, 3*R, -R, 3*R, -2*R, 2*R, peel)], rotate=[0, 90-angle, 0], mode="intersect"))
        return grp(n, g)
    low = []
    for az in range(90, 181, 9):
        if az-90 > angle: continue
        for r, t in APPLE:
            p = (R*r*sn(az), t*H, R*r*cs(az)); low.append(rot(rote, p)[1])
    for r, t in APPLE:
        low += [rot(rote, (R*r, t*H, 0))[1], rot(rote, (0, t*H, 0))[1]]
    pos = [at[0], at[1]-min(low), at[2]]
    sk = grp("wedge_skin", [wedge("cut", body(R, peel), 0)], at=P(*pos), rotate=rote)
    face = [wedge("cut", body(R*.93, flesh, 1.0), .0006)]
    face[0]["at"] = P(0, .07*R*.91, 0)
    marks = [ball("core", [R*.16, H*.50, .0004], [R*.46, R*.86, .0024], core),
             ball("seed", [R*.15, H*.54, .0016], [R*.14, R*.27, .0028], seed, rotate=[0, 0, -18]),
             ball("seed2", [R*.21, H*.40, .0016], [R*.13, R*.23, .0028], seed, rotate=[0, 0, 22])]
    fl = grp("wedge_flesh", face+marks, at=P(*pos), rotate=rote)
    return [sk], [fl]

def plate(R, c="#efeae0", inner="#e4ded2"):
    return grp("plate", [lathe("dish", [0, 0, 0], [[R*.62, 0], [R*.70, .003], [R*.97, .013], [R, .018]], c),
                         lathe("well", [0, 0, 0], [[R*.72, .007], [R*.82, .011], [R*.95, .022]], inner, mode="sub")])

def leaf(n, at, L, W, yaw, pitch=0, roll=0, c=LEAF, rib=RIB, t=.0028):
    """Broad folded blade from its stalk end at `at`, running to +z, with a mid rib."""
    def half(s):
        return grp(f"half{s}", [ball("a", [s*W*.20, 0, L*.46], [W*.64, t, L*.86], c), ball("b", [s*W*.08, 0, L*.66], [W*.34, t, L*.68], c, blend=.004)], rotate=[0, 0, s*13])
    return grp(n, [half(-1), half(1), rod("rib", [0, t*.2, -L*.06], [0, t*.3, L*.82], t*.42, rib, round_=1)], at=P(*at), rotate=[pitch, yaw, roll])


@piece("golden_apple")
def golden_apple():
    # apple 8 cm on a plate 17 cm across, with a cut wedge
    G = "#e0ae34"; R = .040
    ap = [grp("apple", [body(R, G), *stalk(R, "#9a7420", .0025)], at=[-.018, .007, -.012], rotate=[0, -15, 0])]
    sk, fl = cut_apple(.036, G, "#f6e8b4", "#7a4a20", [-32, 0, -68], [.012, .008, .048], angle=75)
    return "Golden apple 8 cm, gilded skin with dimple and stalk, a cut wedge with pale flesh and seeds, on a white plate", [
        layer("Gold", "gold", ap+sk, rough=.28, metal=.85), layer("Fruit", "fruit", fl, rough=.5), layer("Porcelain", "porcelain", [plate(.085)])], KITCHEN


@piece("poison_apple")
def poison_apple():
    # apple 8.6 cm: deep purple under a green glaze that runs down, a pale skull drip in front, one wedge
    PU, GR, PALE, DK = "#5a2466", "#4e8a33", "#e4e8c4", "#2c1433"; R = .043; H = 1.82*R
    cap = [bx("top", -.06, .06, H*.80, H*1.3, -.06, .06, GR)]
    for i, (az, t) in enumerate([(-145, .45), (-100, .62), (-58, .34), (-30, .66), (42, .46), (72, .68), (112, .38), (160, .60)]):
        a, b = on(R, az, .84), on(R, az, t)
        cap += [rod(f"run{i}", a, b, .0052, GR, round_=1, blend=.004), ball(f"drop{i}", on(R, az, t), .0140, GR, blend=.004)]
    glaze = skin("glaze", R, cap, GR, 1.035)
    skull = skin("skull", R, [ball("cranium", on(R, 4, .50), [.036, .031, .036], PALE), bx("jaw", -.008, .012, H*.20, H*.40, .02, .06, PALE, round=.5, blend=.004)], PALE, 1.03)
    eyes = skin("sockets", R, [ball("eye_l", on(R, -10, .475), [.0105, .012, .02], DK), ball("eye_r", on(R, 17, .475), [.0105, .012, .02], DK),
                               ball("nose", on(R, 4, .37), [.0050, .0065, .02], DK), bx("tooth", .0028, .0046, H*.19, H*.27, .02, .06, DK)], DK, 1.048)
    ap = grp("apple", [body(R, PU), glaze, skull, eyes, *stalk(R, "#4a2440", .0028, .6)], at=[-.022, 0, -.012])
    sk, fl = cut_apple(.036, PU, "#e2edb4", "#4a2a20", [-30, -8, -70], [.010, 0, .042], angle=75, core="#c8dc8c")
    return "Poison apple 8.6 cm: purple skin, green glaze running down, a pale skull drip in front, a cut wedge", [layer("Fruit", "fruit", [ap]+sk+fl, rough=.22)], KITCHEN


@piece("rotten_apple")
def rotten_apple():
    # shrivelled brown apple 8 cm and a browned half, on a stoneware plate 18 cm
    BR, DK, MID = "#a65f22", "#4e2a12", "#7e4018"; R = .040; H = 1.82*R
    g = [body(R, BR)]
    patches = skin("bruise", R, [ball("p1", on(R, -18, .42), .034, MID), ball("p2", on(R, 35, .62), .022, MID), ball("p3", on(R, -70, .66), .03, MID), ball("p4", on(R, 130, .4), .04, MID)], MID)
    rots = skin("rot", R, [ball("d1", on(R, -22, .40), .017, DK), ball("d2", on(R, 26, .52), [.012, .017, .012], DK), ball("d3", on(R, 150, .6), .02, DK)], DK, 1.02)
    holes = [ball("sink1", on(R, -22, .40, .004), .015, DK, mode="sub", blend=.006), ball("sink2", on(R, 26, .52, .005), .012, DK, mode="sub", blend=.005)]
    wr = []
    for i, (az, t, turn) in enumerate([(-35, .76, 35), (-12, .80, 10), (10, .76, -30), (-48, .62, 55), (48, .34, -55), (-6, .22, 80), (75, .7, -20), (-95, .5, 15), (110, .7, 30), (185, .5, -15)]):
        wr.append(grp(f"crease{i}", [ball("c", [0, 0, 0], [.0036, .022, .010], DK, rotate=[0, 0, turn])], at=P(*on(R, az, t, .0008)), rotate=[0, az, 0], mode="sub", blend=.004))
    ap = grp("apple", [grp("whole", g+[patches, rots]+holes+wr), *stalk(R, "#5a3a18", .0024, -.5)], at=[-.030, .007, -.014])
    sk, fl = cut_apple(.036, "#97421c", "#e8c274", "#3a2210", [-16, -14, -24], [.016, .008, .034], angle=180, core="#c4903c")
    stem = [rod("half_stalk", [.028, .058, .022], [.052, .080, .018], .0022, "#5a3a18", round_=.6)]
    return "Rotten apple: brown shrivelled skin with creases, sunken dark spots, a browned half beside it, on a plate", [
        layer("Fruit", "fruit", [ap]+sk+fl+stem, rough=.55), layer("Ceramic", "ceramic", [plate(.092, "#cfc4ae", "#c2b6a0")])], KITCHEN


@piece("apple_with_worm")
def apple_with_worm():
    # red apple 8.6 cm, a small green worm looking out of its right shoulder, one wedge
    RED, YEL, W1, W2 = "#cc2b2a", "#e8a93a", "#8ccb3c", "#a9dc58"; R = .043
    blush = skin("blush", R, [ball("y1", on(R, -12, .97), .040, YEL), ball("y2", on(R, -75, .15), .034, "#e0702c")], YEL)
    hole = ball("hole", on(R, 48, .64, .002), .017, "#5a2418", mode="sub", blend=.002)
    ap = grp("apple", [grp("whole", [body(R, RED), blush, hole]), *stalk(R, BROWN, .0026, .3)], at=[-.012, 0, -.008])
    o = [-.012, 0, -.008]; q = lambda p: [p[i]+o[i] for i in range(3)]
    a = q(on(R, 48, .63, -.012)); b = q(on(R, 48, .64, .008))
    path = [a, b, [b[0]+.011, b[1]+.008, b[2]+.004], [b[0]+.012, b[1]+.024, b[2]+.006]]
    worm = []
    for i in range(10):
        s = i/9*(len(path)-1); j = min(int(s), len(path)-2); f = s-j
        p = [path[j][k]*(1-f)+path[j+1][k]*f for k in range(3)]
        worm.append(ball(f"ring{i}", p, .0112, W1 if i % 2 else W2, blend=.0012))
    head = path[-1]; hd = [head[0]+.002, head[1]+.005, head[2]+.001]
    worm.append(ball("head", hd, .0145, W2, blend=.002))
    eyes = [ball("eye_l", [hd[0]-.0022, hd[1]+.0022, hd[2]+.0064], .0038, "#1c1a18"), ball("eye_r", [hd[0]+.0046, hd[1]+.0022, hd[2]+.0050], .0038, "#1c1a18")]
    sk, fl = cut_apple(.037, RED, "#f7ecc2", "#5a3418", [-30, -4, -68], [.008, 0, .046], angle=75)
    return "Red apple with a friendly green worm looking out of a hole, and a cut wedge", [
        layer("Fruit", "fruit", [ap]+sk+fl, rough=.35), layer("Flesh", "flesh", worm, rough=.55), layer("Obsidian", "obsidian", eyes)], KITCHEN


@piece("crabapple")
def crabapple():
    # a sprig of five crab apples 3.6 cm, long stalks to one twig, leaves, one halved fruit: 17 cm wide
    RED, YEL, TW = "#c6323a", "#e5a23c", "#6a4a2c"; R = .018
    knot = [.0, .072, -.038]
    fruit, stems = [], []
    for i, (x, y, z, rz, rx) in enumerate([(-.052, 0, .000, 14, 8), (-.022, .001, .030, 0, 24), (.012, 0, -.004, -8, 10), (.056, 0, -.008, -18, 6), (-.020, .010, -.030, 10, -8)]):
        g = grp(f"crab{i}", [body(R, RED), skin("warm", R, [ball("y", on(R, -40+i*25, .35+.1*(i % 2)), .022+.003*(i % 3), YEL)], YEL, 1.018)], at=[x, y, z], rotate=[rx, 0, rz])
        fruit.append(g)
        t = rot([rx, 0, rz], (0, 1.82*R*.86, 0)); top = [x+t[0], y+t[1], z+t[2]]
        mid = [(top[0]+knot[0])/2+(top[0]-knot[0])*.12, (top[1]+knot[1])/2+.008, (top[2]+knot[2])/2]
        stems.append(bent(f"stalk{i}", [top, mid, knot], .0016, TW, f=.02))
    stems += [rod("twig", knot, [.012, .092, -.046], .0040, TW, round_=1), rod("twig2", knot, [-.004, .060, -.046], .0032, TW, round_=1), ball("knot", knot, .010, TW)]
    leaves = [leaf("leaf_l", [-.006, .076, -.040], .064, .040, -96, -4, 0), leaf("leaf_r", [.008, .078, -.040], .060, .038, 92, -2, 0),
              leaf("leaf_bl", [-.004, .066, -.042], .056, .034, -62, 26, 0, "#5f9a3a"), leaf("leaf_br", [.002, .064, -.042], .052, .032, 48, 38, 0, "#457a2e")]
    for l, p in zip(leaves, [(55, 0), (50, 0), (40, 0), (35, 0)]):
        l["rotate"][0] = p[0]-20 if l["name"] in ("leaf_l", "leaf_r") else p[0]
    for l in leaves[:2]: l["rotate"][0] = -12; l["rotate"][2] = 0
    sk, fl = cut_apple(.019, RED, "#f6eabc", "#5a3418", [-18, -10, 14], [.026, 0, .032], angle=180)
    return "Crab apples: five small red fruits on long stalks from one twig with leaves, one cut in half", [
        layer("Fruit", "fruit", fruit+sk+fl, rough=.3), layer("Wood", "bark", stems), layer("Leaf", "leaf", leaves)], KITCHEN


def kale_leaf(n, at, L, W, yaw, pitch, seed):
    """Curly leaf running to +z: a broad blade, a frilled rim of knobs, a pale forked rib."""
    G, G2, G3, PALE = "#3f7434", "#4f8a3c", "#356a30", "#b9d488"
    r = random.Random(seed)
    half = [(.0, .22), (.16, .36), (.32, .76), (.48, .98), (.64, 1.0), (.80, .80), (.92, .48)]
    blade = []
    for i, (t, w) in enumerate(half[1:]):
        blade.append(ball(f"blade{i}", [0, .004, t*L], [w*W*.82, .0062, .25*L], G, blend=.008))
    frill = []
    i = 0
    for s in (-1, 1):
        for (t0, w0), (t1, w1) in zip(half[1:], half[2:]+[(1.0, .0)]):
            for f in (0, .5):
                t, w = t0+(t1-t0)*f, w0+(w1-w0)*f
                frill.append(ball(f"curl{i}", [s*(w*W*.46+r.uniform(-.004, .004)), .006+r.uniform(-.002, .006), t*L+r.uniform(-.004, .004)],
                                  [.017+r.uniform(-.003, .004), .011, .015], (G2, G3, G)[i % 3], rotate=[r.uniform(-20, 20), r.uniform(-40, 40), s*r.uniform(5, 35)], blend=.0022))
                i += 1
    frill.append(ball("tip", [0, .008, L*.97], [.022, .011, .018], G2, blend=.003))
    rib = [rod("stem", [0, .006, -.22*L], [0, .0075, .28*L], .0058, PALE, round_=1), rod("mid", [0, .0075, .26*L], [0, .0078, .86*L], .0030, PALE, round_=1)]
    for j, t in enumerate((.34, .50, .66)):
        rib.append(rod(f"vein{j}", [0, .0074, t*L], [W*.30, .0074, (t+.14)*L], .0018, PALE, round_=1, mirror="x"))
    return grp(n, [grp("blade", blade+frill), *rib], at=P(*at), rotate=[pitch, yaw, 0])


@piece("kale")
def kale():
    # a bunch of three curly leaves and a small one, stalks together at the front left: 30 cm
    lv = [kale_leaf("leaf_back", [-.055, .006, .040], .19, .105, 156-10, 10, 1), kale_leaf("leaf_mid", [-.050, .012, .048], .21, .112, 128-10, 7, 2),
          kale_leaf("leaf_front", [-.040, .001, .062], .17, .092, 98-8, 3, 3), kale_leaf("leaf_small", [.012, 0, .100], .105, .060, 96, 0, 4)]
    tie = [rod("join", [-.040, .009, .062], [-.020, .007, .105], .0050, "#a9c878", round_=1)]
    return "Kale: a bunch of curly frilled leaves with pale ribs, a small leaf beside", [layer("Vegetable", "vegetable", lv+tie, rough=.75)], KITCHEN


@piece("scallion")
def scallion():
    # two scallions 30 cm with roots, and cut rounds of the white end
    WH, PG, LG, G, G2, ROOT_ = "#f4f3e6", "#cfe29a", "#86b844", "#3f8030", "#56953a", "#d8c9a0"
    def one(n, base, ang, lift, seed):
        r = random.Random(seed)
        g = [spl("bulb", [[0, .0085, 0, .0058], [.022, .0095, 0, .0090], [.050, .009, 0, .0066], [.085, .009, 0, .0060]], WH),
             spl("neck", [[.080, .009, 0, .0062], [.11, .009, 0, .0062], [.14, .010, 0, .0060]], PG, blend=.003),
             spl("sheath", [[.135, .010, 0, .0062], [.155, .010, 0, .0060], [.175, .011, 0, .0056]], LG, blend=.003)]
        for i, (z, y, ln, c) in enumerate([(-.030, .010, .285, G), (.000, .022+lift, .300, G2), (.028, .009, .262, G)]):
            g.append(spl(f"blade{i}", [[.165, .010, 0, .0058], [.21, .010+(y-.009)*.45, z*.42, .0052], [ln, y, z, .0046]], c, blend=.002))
        for i in range(7):
            a = (i-3)*19+r.uniform(-6, 6)
            g.append(bent(f"root{i}", [(.004, .0085, 0), (-.012*cs(a*.6), .006+r.uniform(-.003, .004), .011*sn(a)), (-.026*cs(a*.6), .0022, .026*sn(a))], .0019, ROOT_, f=.008, seg=2))
        return grp(n, g, at=P(*base), rotate=[0, ang, 0])
    plants = [one("back", [-.125, 0, .040], 26, 0, 3), one("front", [-.095, 0, .085], 40, .004, 5)]
    cuts = []
    for i, (x, z, ry, rz) in enumerate([(.012, .070, 0, 0), (.036, .060, 20, 0), (.040, .086, 0, 0), (.018, .096, 0, 0), (.059, .074, 0, 14)]):
        cuts.append(grp(f"round{i}", [cyl("disc", [0, .006, 0], .0125, .012, WH, round=.25), ring("layer", .0105, .0128, .0085, .0058, "#bcd878"),
                                      cyl("heart", [0, .0112, 0], .0032, .0028, "#d8e898")], at=[x, 0, z], rotate=[0, ry, rz]))
    cuts.append(rod("lies_on", [-.004, .005, .052], [.012, .005, .070], .0042, PG, round_=1))
    return "Scallions: two with white bulbs, roots and hollow green tops, and cut rounds beside them", [layer("Vegetable", "vegetable", plants+cuts, rough=.6)], KITCHEN


@piece("parsnip")
def parsnip():
    # parsnip 24 cm, broad shoulder, long ringed taper; a second root cut across beside it
    C, SH, CUT, CORE, G = "#e8cd94", "#c09a5c", "#f6e8b8", "#e6cd8a", "#86a845"
    PR = [(.0045, 0), (.0075, .014), (.0105, .05), (.0150, .095), (.0215, .130), (.0285, .160), (.0325, .185), (.0305, .204), (.0220, .216), (.0120, .220)]
    def r_at(h):
        for (r0, h0), (r1, h1) in zip(PR, PR[1:]):
            if h0 <= h <= h1: return r0+(r1-r0)*(h-h0)/(h1-h0)
        return PR[0][0]
    root = [lathe("root", [0, 0, 0], [list(p) for p in PR], C), ball("lump", [.006, .166, .002], [.052, .06, .056], C, blend=.012)]
    for i, (h, a, w) in enumerate([(.034, 20, 1), (.058, -35, .9), (.080, 40, 1), (.102, -10, 1.1), (.120, 55, .9), (.138, -45, 1), (.155, 15, 1.1), (.174, -20, .9), (.188, 45, .8), (.092, 160, 1), (.15, -150, 1)]):
        r = r_at(h)+(.002 if .15 < h < .19 else 0)
        # short ring scars: a is turned from the top side (+x before the root is laid down)
        root.append(grp(f"ring{i}", [ball("s", [r+.0006, 0, 0], [.0044, .0030, r*1.5*w], SH)], at=[0, h, 0], rotate=[0, a, 0], mode="sub", blend=.0015))
    scars = []
    for i, (h, a) in enumerate([(.047, -5), (.115, 30), (.165, -35), (.135, 10)]):
        scars.append(grp(f"fleck{i}", [ball("f", [r_at(h)-.0002, 0, 0], [.0028, .0034, .012], SH)], at=[0, h, 0], rotate=[0, a, 0]))
    tops = [ball("crown", [0, .217, 0], [.028, .016, .028], "#b6b868", blend=.004)]
    for i, (x, z, lx, lz, ln) in enumerate([(0, 0, .002, 0, .040), (.008, .006, .012, .012, .036), (-.008, .004, -.014, .008, .032), (.004, -.009, .006, -.016, .034), (-.006, -.006, -.01, -.012, .026)]):
        tops.append(rod(f"stub{i}", [x, .214, z], [x+lx, .218+ln, z+lz], .0046, G if i % 2 else "#9dbc58", round_=.3))
    # laid down: y runs to +x, the lathe's +x side looks up; the thick end rests higher than the tail
    big = grp("parsnip", [grp("lie", root+scars+tops, rotate=[0, 0, -82])], at=[-.115, .0062, .040], rotate=[0, 30, 0])
    half = [lathe("stub", [0, 0, 0], [[.0245, 0], [.0240, .012], [.0170, .052], [.0120, .085], [.0100, .108], [.0060, .116]], C),
            cyl("face", [0, 0, 0], .0232, .0016, CUT, round=.2), ring("core_ring", -.0016, .0, .0125, .0100, CORE), cyl("core", [0, -.0008, 0], .004, .0016, CORE)]
    for i, (h, a) in enumerate([(.03, 80), (.055, 115), (.08, 75)]):
        half.append(grp(f"ring{i}", [ball("s", [.0245-h*.15, 0, 0], [.0038, .0028, .022], SH)], at=[0, h, 0], rotate=[0, a, 0], mode="sub", blend=.0012))
    small = grp("cut_piece", [grp("lie", half, rotate=[0, 0, -83])], at=[-.012, .0245, .088], rotate=[0, 30, 0])
    return "Parsnip with tapering ringed root and green stalk stubs, a second piece cut across showing its core", [layer("Vegetable", "vegetable", [big, small], rough=.75)], KITCHEN


OKRA, OKRA_D, OKRA_P = "#6c9a30", "#557f25", "#d9e3a0"
def okra_pod(n, L, R, at, yaw, bend=1.0, cut=None):
    """Five-ridged pod lying along +x from its stalk (x 0) to its point; built ten times larger for the thin grooves."""
    K = 10; L, R, bend = L*K, R*K, bend*K
    prof = [(.62, 0), (.93, .06), (1.0, .16), (.94, .34), (.80, .52), (.60, .70), (.38, .84), (.16, .95), (.07, 1.0)]
    zc = lambda t: .006*bend*math.sin(t*math.pi)*(1 if bend else 0)
    g = [lathe("pod", [0, 0, 0], [[r*R, t*L] for r, t in prof], OKRA)]
    for i in range(5):
        a = i*72+18
        g.append(spl(f"groove{i}", [[(r*R+.40*R*r)*cs(a), t*L, (r*R+.40*R*r)*sn(a), max(.52*R*r, .012)] for r, t in (prof[0], prof[2], prof[4], prof[6], prof[8])], OKRA_D, mode="sub", blend=.02))
    cap = [lathe("collar", [0, -.055, 0], [[R*.46, 0], [R*.80, .03], [R*.74, .085]], "#8cae45"), cyl("stalk", [0, -.10, 0], R*.30, .12, "#8cae45", round=.3)]
    kids = g+cap
    if cut:   # keep only the stalk end, show the pale inside
        h = cut*L; r = R*.96
        kids = [grp("kept", g+cap+[bx("knife", -1, 1, h, L+1, -1, 1, OKRA, mode="sub")]), grp("face", star(r*.86), at=[0, h, 0])]
    return grp(n, [grp("lie", kids, rotate=[0, 0, -90])], at=P(*[q*K for q in at]), rotate=[0, yaw, 0])
def star(r):
    """Cut face of a pod, flat on y 0: pale star, five seed holes."""
    g = [cyl("pale", [0, 0, 0], r*.78, .02, OKRA_P, round=.2)]
    for i in range(5):
        a = i*72-18
        g.append(ball(f"seed{i}", [r*.45*cs(a), .012, r*.45*sn(a)], [r*.36, .035, r*.36], "#f2efd0"))
        g.append(ball(f"gap{i}", [r*.45*cs(a), .026, r*.45*sn(a)], [r*.15, .03, r*.15], OKRA_D))
    g.append(ball("heart", [0, .012, 0], [r*.26, .03, r*.26], "#b7cc6c"))
    return g
def okra_slice(n, at, ry, tilt=0):
    K = 10; R = .0145*K; th = .011*K
    g = [cyl("disc", [0, th/2, 0], R, th, OKRA, round=.15)]
    for i in range(5):
        a = i*72+18
        g.append(cyl(f"groove{i}", [1.14*R*cs(a), th/2, 1.14*R*sn(a)], R*.40, th*2, OKRA_D, mode="sub", blend=.025))
    g.append(grp("face", star(R*.92), at=[0, th, 0]))
    return grp(n, g, at=P(*[q*K for q in at]), rotate=[tilt, ry, 0])


@piece("okra")
def okra():
    # three pods 12 cm lying crossed, a cut end and two star slices
    pods = [okra_pod("pod_back", .118, .0115, [.040, .0108, -.026], 197, .6),
            okra_pod("pod_top", .128, .0125, [.044, .0215, -.040], 222, .5),
            okra_pod("pod_front", .108, .0130, [.056, .0122, .014], 218, .7, cut=.50),
            okra_slice("slice_a", [.014, 0, .056], 10), okra_slice("slice_b", [.042, 0, .050], 40)]
    pods[1]["children"][0]["rotate"] = [0, 0, -5]
    return "Okra: ridged pods with stalk caps, one cut open, two star-shaped slices with seeds", [layer("Vegetable", "vegetable", [grp("tenfold", pods, size=.1)], rough=.65)], KITCHEN


def bowl_of(piece_, col_fill, R=.078, H=.062):
    """Stoneware bowl heaped with one small thing: piece_(i, at, rot) makes one; col_fill the shade under the top ones."""
    C, IN, RIM = "#ddd6c6", "#d2cab8", "#a9815a"
    prof = [[R*.55, 0], [R*.60, .006], [R*.82, .018], [R*.96, .037], [R, H]]
    bowl = [shell("bowl", prof, .006, C, floor=.009, inside=IN), torus("rim", [0, H, 0], R-.003, .0036, RIM)]
    top = H-.012
    fill = [lathe("heap", [0, 0, 0], [[R*.55, .012], [R*.86, .030], [R-.008, top], [R*.62, top+.010], [R*.25, top+.015]], col_fill)]
    return bowl, fill, top

def heap(n_top, R, top, make, gap):
    """A sunflower spread of n_top things on a low dome."""
    out = []
    for i in range(n_top):
        r = (R-.012)*math.sqrt((i+.5)/n_top); a = i*137.5
        y = top+.004+.018*(1-(r/R)**2)+rnd.uniform(-.0025, .0025)
        out.append(make(i, [r*cs(a)+rnd.uniform(-.001, .001), y, r*sn(a)+rnd.uniform(-.001, .001)], [rnd.uniform(-20, 20), rnd.uniform(0, 180), rnd.uniform(-20, 20)]))
    return out


@piece("black_beans")
def black_beans():
    # bowl 15 cm heaped with beans 1.4 cm, a few spilt at its foot
    A, B = "#2c2430", "#46364a"
    bean = lambda i, at, rt: ball(f"bean{i}", at, [.0158, .0106, .0118], B if i % 3 == 0 else A, rotate=rt)
    bowl, fill, top = bowl_of(None, "#1d1820")
    beans = heap(72, .074, top, bean, 0)
    for i, (x, z, a) in enumerate([(.030, .0345, 20), (.040, .045, -40), (.053, .047, 60), (.050, .062, 10), (.064, .055, -20)]):
        beans.append(ball(f"spilt{i}", [x, .0052, z], [.0158, .0106, .0118], A if i % 2 else B, rotate=[0, a, 0]))
    beans.append(ball("link", [.0282, .0052, .0315], [.012, .010, .012], A))
    return "Bowl heaped with black beans, a few spilt beside it", [layer("Ceramic", "ceramic", bowl), layer("Vegetable", "vegetable", fill+beans, rough=.3)], KITCHEN


@piece("chickpeas")
def chickpeas():
    # bowl 15 cm heaped with chickpeas 1.4 cm, a few spilt at its foot
    A, B = "#dcae62", "#e8c480"
    def pea(i, at, rt, n="pea"):
        c = B if i % 3 == 0 else A
        return grp(f"{n}{i}", [ball("seed", [0, 0, 0], [.0142, .0132, .0138], c), ball("beak", [.0040, .0030, 0], [.0085, .0070, .0064], c, blend=.0022)], at=P(*at), rotate=rt)
    bowl, fill, top = bowl_of(None, "#b98c48")
    peas = heap(56, .074, top, pea, 0)
    for i, (x, z, a) in enumerate([(.031, .035, 20), (.042, .044, -90), (.055, .044, 160), (.049, .058, 80), (.064, .053, -20)]):
        peas.append(pea(i, [x, .0064, z], [0, a, 0], "spilt"))
    peas.append(ball("link", [.0282, .0062, .0318], [.012, .011, .012], A))
    return "Bowl heaped with chickpeas, a few spilt beside it", [layer("Ceramic", "ceramic", bowl), layer("Vegetable", "vegetable", fill+peas, rough=.6)], KITCHEN


@piece("pea_pod")
def pea_pod():
    # pods 11 cm: one split open with seven peas, one closed behind it, two loose peas
    OUT_, IN_, PEA, DK, K = "#62a02e", "#a9cf62", "#86bc38", "#4a7c24", 10
    def spine(x, y0=.0):
        return 0
    def path(rs, ys, zs):
        xs = [-.55, -.40, -.19, .03, .25, .43, .55]
        return [[x, y, z, r] for x, y, z, r in zip(xs, ys, zs, rs)]
    zs = [.050, .006, -.028, -.040, -.026, .010, .048]
    ys = [.100]*7
    shellk = [spl("case", path([.020, .068, .098, .104, .096, .064, .016], ys, zs), OUT_),
              bx("lid_off", -.8, .8, .112, .5, -.4, .4, OUT_, mode="sub"),
              spl("hollow", [[x, y+.040, z, max(r-.018, .006)] for x, y, z, r in path([.020, .068, .098, .104, .096, .064, .016], ys, zs)], IN_, mode="sub", blend=.008)]
    peas = []
    for i, (x, d) in enumerate([(-.35, .112), (-.235, .132), (-.11, .142), (.02, .146), (.15, .142), (.27, .128), (.375, .106)]):
        z = .050+(.006-.050)*(x+.55)/.15 if x < -.40 else None
        pts = list(zip([-.55, -.40, -.19, .03, .25, .43, .55], zs))
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            if x0 <= x <= x1: z = z0+(z1-z0)*(x-x0)/(x1-x0)
        peas.append(ball(f"pea{i}", [x, .104, z], d, PEA))
    stem = [bent("stem", [(-.54, .10, .050), (-.62, .13, .062), (-.64, .17, .040)], .016, DK, f=.04),
            rod("sepal", [-.55, .11, .050], [-.46, .17, .028], .012, DK, round_=1), rod("sepal2", [-.55, .11, .050], [-.48, .13, .095], .012, DK, round_=1)]
    openp = grp("open_pod", shellk+peas+stem, at=[.00, 0, .13], rotate=[0, 34, 0])
    closed = grp("closed_pod", [spl("pod", [[-.52, .085, -.02, .018], [-.34, .082, .022, .066], [-.10, .085, .040, .080], [.14, .085, .040, .080], [.36, .082, .012, .064], [.55, .085, -.04, .014]], "#579428"),
                                spl("seam", [[-.50, .098, -.016, .010], [-.20, .165, .036, .010], [.14, .166, .040, .010], [.50, .095, -.030, .009]], DK, blend=.02),
                                bent("stem", [(-.50, .085, -.02), (-.61, .10, -.045), (-.66, .12, -.02)], .016, DK, f=.04)], at=[.02, 0, -.12], rotate=[0, -22, 0])
    loose = [ball("loose_a", [.19, .058, .26], .12, PEA), ball("loose_b", [.30, .055, .22], .114, "#93c445"),
             bent("tendril", [(.19, .02, .26), (.13, .02, .22), (.04, .05, .17)], .012, DK, f=.03)]
    return "Pea pods: one split open showing a row of round peas, one closed, two loose peas", [layer("Vegetable", "vegetable", [grp("tenfold", [openp, closed]+loose, size=.1)], rough=.45)], KITCHEN


@piece("jalapeno")
def jalapeno():
    # jalapeno 10 cm, thick blunt-tipped and glossy with a hooked stalk; a cut top half with its seeds
    G, ST, PALE, SEED = "#2f6e22", "#6d8c33", "#c5dc8c", "#f1e8b4"
    whole = [spl("flesh", [[-.42, .122, .020, .070], [-.30, .140, .030, .128], [-.05, .160, .030, .158], [.20, .160, .000, .160], [.38, .160, -.040, .134]], G),
             ball("shoulder", [.37, .162, -.040], [.24, .28, .30], G, blend=.06),
             lathe("cap", [0, 0, 0], [[.085, 0], [.070, .035], [.034, .060]], ST) | {"at": [.47, .168, -.060], "rotate": [0, 14, -82]},
             spl("stalk", [[.50, .170, -.066, .032], [.59, .190, -.080, .028], [.64, .260, -.078, .025], [.62, .330, -.060, .024]], ST, blend=.01)]
    big = grp("whole", whole, at=[-.08, 0, -.09], rotate=[0, 32, 0])
    # the cut half: a stubby barrel lying, face to the front left
    face = [cyl("ring", [0, 0, 0], .128, .03, PALE, round=.2), cyl("cavity", [0, -.012, 0], .085, .03, "#4f8a2c"), ball("placenta", [0, -.012, 0], [.085, .075, .095], PALE)]
    for i in range(7):
        a = i*51.4
        face.append(ball(f"seed{i}", [.050*cs(a), -.030+.004*(i % 2), .050*sn(a)], [.042, .022, .036], SEED, rotate=[0, -a, 0]))
    half = [lathe("barrel", [0, 0, 0], [[.140, 0], [.152, .05], [.150, .14], [.128, .23], [.070, .28]], G), *face,
            lathe("cap", [0, .268, 0], [[.085, 0], [.066, .035], [.032, .06]], ST),
            spl("stalk", [[0, .31, 0, .032], [-.02, .38, 0, .027], [-.09, .42, 0, .024]], ST, blend=.01)]
    small = grp("cut_half", [grp("lie", half, rotate=[0, 0, -78])], at=[.10, .142, .17], rotate=[0, 42, 0])
    return "Jalapeno: glossy green chilli with a hooked stalk, and a cut half showing ribs and pale seeds", [layer("Vegetable", "vegetable", [grp("tenfold", [big, small], size=.1)], rough=.22)], KITCHEN


@piece("yellow_pepper")
def yellow_pepper():
    # bell pepper 9 cm wide, 10 cm high, four lobes, sunk stalk; a cut quarter beside it
    Y, Y2, IN_, WH, ST = "#f4b512", "#eda40c", "#f6cf55", "#f7e9b0", "#5f8a2a"
    lobes = [grp(f"lobe{i}", [lathe("l", [0, 0, 0], [[.010, .004], [.020, .010], [.026, .030], [.0285, .058], [.027, .078], [.019, .091], [.008, .095]], Y if i % 2 else "#f7bc18")],
                 at=[.0185*cs(45+i*90), 0 if i % 2 else .002, .0185*sn(45+i*90)], blend=.006) for i in range(4)]
    peppr = [grp("fruit", [lathe("core", [0, 0, 0], [[.018, .010], [.028, .030], [.030, .070], [.022, .086]], Y2), *lobes,
                           ball("sink", [0, .104, 0], [.040, .030, .040], Y2, mode="sub", blend=.008)]),
             lathe("calyx", [0, .082, 0], [[.014, 0], [.019, .005], [.011, .010], [.007, .016]], ST),
             grp("stalk", [spl("s", [[0, .90, 0, .066], [.02, 1.08, 0, .055], [.12, 1.19, 0, .050], [.22, 1.21, 0, .055]], ST)], size=.1)]
    big = grp("pepper", peppr, at=[-.022, 0, -.014], rotate=[0, 12, 0])
    # a quarter lying on its skin, hollow side up, with a bit of white rib and its share of stalk
    q = [grp("strip", [ball("outer", [0, 0, 0], [.082, .046, .046], Y), ball("inner", [0, .002, 0], [.070, .034, .034], IN_, mode="sub"),
                       bx("top", -.06, .06, .002, .05, -.04, .04, IN_, mode="sub", round=.0)]),
         ball("core", [.033, -.001, 0], [.018, .016, .022], WH), rod("rib", [.030, -.008, 0], [-.012, -.0165, 0], .0030, WH, round_=1),
         rod("end", [.037, -.002, 0], [.056, .008, 0], .0050, ST, round_=.4)]
    small = grp("quarter", q, at=[.036, .0222, .040], rotate=[24, 28, 5])
    return "Yellow pepper: four glossy lobes, sunk green stalk, and a cut piece showing its hollow inside", [layer("Vegetable", "vegetable", [big, small], rough=.2)], KITCHEN


@piece("fruit_basket")
def fruit_basket():
    # basket 30 cm across with apples, an orange, bananas and two bunches of grapes
    W1, W2, W3 = "#b98446", "#cf9d5a", "#a06e36"
    basket = [shell("tub", [[.095, 0], [.112, .020], [.135, .055], [.148, .090]], .012, W1, floor=.012, inside=W3),
              torus("foot_band", [0, .008, 0], .101, .0065, W3), torus("band_1", [0, .036, 0], .1235, .0065, W2), torus("band_2", [0, .063, 0], .1375, .0065, W2),
              torus("rim", [0, .092, 0], .146, .0105, W2),
              rod("stake", [.099, .006, 0], [.148, .088, 0], .0055, W3, round_=1, repeat=rad(16, 0))]
    fill = [lathe("bed", [0, 0, 0], [[.09, .010], [.118, .045], [.128, .066], [.07, .072]], "#8a5c30")]
    fruit = []
    for i, (x, y, z, R, rz, rx) in enumerate([(-.066, .066, .048, .042, 10, 10), (-.008, .082, -.002, .037, -6, 8)]):
        fruit.append(grp(f"apple{i}", [body(R, "#c8262c"), skin("blush", R, [ball("y", on(R, 20+i*30, .9), .040, "#e9a234")], "#e9a234"), *stalk(R, BROWN, .0028)], at=[x, y, z], rotate=[rx, 0, rz]))
    fruit.append(grp("orange", [ball("o", [0, 0, 0], [.082, .078, .082], "#f39412"), ball("navel", [.004, .040, .006], .010, "#c9700c", mode="sub", blend=.003),
                                ball("button", [.004, .0355, .006], .006, "#8a7a20")], at=[.012, .103, .074], rotate=[20, 0, 0]))
    for i, (dz, dx, top) in enumerate([(-.040, .000, .205), (.000, .022, .198), (.034, .034, .172)]):
        pts = [[.040+dx*.5, .074, .030+dz*.9, .012], [.086+dx, .100, .006+dz, .019], [.094+dx, .150, -.022+dz, .018], [.066+dx*.3, top, -.044+dz*.3, .010]]
        fruit.append(spl(f"banana{i}", pts, ("#f4cc34", "#edc12a", "#f7d445")[i]))
        fruit.append(ball(f"tip{i}", pts[0][:3], .022, "#7a5a20", blend=.003))
    crown = [ball("crown", [.068, .200, -.050], [.030, .024, .034], "#8a7428", blend=.004), rod("crown_stem", [.068, .198, -.050], [.056, .222, -.056], .0065, "#6a5220", round_=.3)]
    def bunch(n, c, c2, at, rows):
        g = []
        for k, (x, y, z) in enumerate(rows):
            g.append(ball(f"grape{k}", [at[0]+x, at[1]+y, at[2]+z], .0265, c if k % 3 else c2))
        return grp(n, g)
    red = [(0, 0, 0), (.022, .002, 0), (-.022, .000, .006), (.008, .020, .004), (-.014, .019, .008), (.030, .021, -.006), (-.004, .038, 0), (.019, .040, -.008), (-.027, .036, .002), (.006, .056, -.012),
           (.001, .004, .023), (-.020, .006, .026), (.012, -.018, .002), (-.012, -.018, .006), (-.004, -.036, .004), (.008, .022, -.020), (-.016, .022, -.018)]
    green = [(0, 0, 0), (.022, .003, 0), (-.022, -.002, 0), (.010, .022, 0), (-.012, .021, .002), (.001, .042, -.004), (.031, .022, -.008), (.001, .004, .022), (-.022, .018, -.018),
             (.012, -.020, 0), (-.010, -.020, .002), (.002, -.040, 0), (.000, -.058, .004)]
    grapes = [bunch("red", "#7a2448", "#93325a", [-.070, .122, -.040], red), bunch("green", "#a8c83c", "#bcd858", [-.004, .150, -.070], green)]
    stems = [rod("vine_r", [-.074, .150, -.046], [-.086, .200, -.050], .0035, BROWN, round_=.5), rod("vine_g", [-.004, .180, -.074], [.006, .218, -.078], .0035, BROWN, round_=.5)]
    return "Fruit basket: a wide banded wicker basket with apples, an orange, bananas and red and green grapes", [
        layer("Wicker", "wicker", basket+fill, rough=.75), layer("Fruit", "fruit", fruit+crown+grapes+stems, rough=.35)], KITCHEN


@piece("dried_fruit")
def dried_fruit():
    # bowl 17 cm of dried apricots, dates, prunes, figs and an apple ring; two apricots at its foot
    C, RIM = "#dcd4c2", "#a9815a"; R, H = .082, .060
    bowl = [shell("bowl", [[R*.55, 0], [R*.60, .006], [R*.83, .018], [R*.96, .036], [R, H]], .006, C, floor=.009, inside="#d2cab8"), torus("rim", [0, H, 0], R-.003, .0036, RIM)]
    fill = [lathe("heap", [0, 0, 0], [[R*.55, .012], [R*.86, .030], [R-.008, .048], [R*.55, .060], [R*.2, .064]], "#5a2a1c")]
    def apricot(n, at, rt, c="#e9851c"):
        return grp(n, [ball("disc", [0, 0, 0], [.042, .017, .038], c), ball("dent", [.002, .011, 0], [.022, .010, .019], "#c96a10", mode="sub", blend=.005),
                       ball("pit", [.001, .0035, 0], [.012, .006, .010], "#d8730f", blend=.004)], at=P(*at), rotate=rt)
    def date(n, at, rt, c="#6e2c18", L=.046):
        g = [ball("skin", [0, 0, 0], [L, .021, .023], c)]
        for k, (x, a) in enumerate([(-.010, 35), (.002, -20), (.012, 25)]):
            g.append(grp(f"fold{k}", [ball("w", [0, .0125, 0], [.0038, .006, .026], c, rotate=[0, a, 0])], at=[x, 0, 0], mode="sub", blend=.002))
        return grp(n, g, at=P(*at), rotate=rt)
    pile = [apricot("a1", [-.040, .068, -.030], [18, 20, 14]), apricot("a2", [-.008, .074, .010], [16, -30, 0], "#f08c20"), apricot("a3", [-.030, .062, .044], [30, 40, 10]),
            apricot("a4", [.040, .060, .044], [32, -50, -16], "#e47c18"), apricot("a5", [-.054, .064, .010], [6, 70, 28], "#f08c20"),
            date("d1", [.022, .066, .030], [8, 55, 6]), date("d2", [.052, .064, .006], [-6, -35, -14], "#7a321a"), date("d3", [.006, .060, .056], [20, 15, 0], "#62241a"),
            date("p1", [-.052, .065, -.016], [0, -60, 10], "#42182c", .036), date("p2", [-.012, .070, -.040], [0, 25, 0], "#4c1c30", .038), date("p3", [.014, .066, -.052], [-12, -10, 0], "#42182c", .036),
            date("p4", [.050, .062, -.028], [0, 70, -18], "#5a2418", .040)]
    ringg = grp("apple_ring", [ball("o", [0, 0, 0], [.056, .013, .054], "#eecb7c"), cyl("hole", [0, 0, 0], .0095, .04, "#d9a850", mode="sub", round=0),
                               torus("crust", [0, 0, 0], .0245, .0033, "#c8903c")], at=[.022, .078, -.014], rotate=[20, 0, -10])
    for k in range(5):
        a = k*72+20
        ringg["children"].append(ball(f"core{k}", [.0135*cs(a), .0062, .0135*sn(a)], [.007, .003, .007], "#b97c30"))
    figs = [grp("fig", [ball("f", [0, 0, 0], [.032, .022, .030], "#8a4a20"), ball("neck", [.014, .004, 0], [.016, .012, .012], "#8a4a20", blend=.006)], at=[-.020, .072, -.016], rotate=[0, 140, 8])]
    out = [apricot("out1", [.058, .0085, .056], [0, 30, 0]), apricot("out2", [.084, .0085, .033], [0, -20, 0], "#f08c20"),
           ball("link", [.040, .007, .040], [.014, .013, .014], "#c96a10"), ball("link2", [.0465, .007, .046], [.016, .012, .016], "#e9851c")]
    return "Bowl of dried fruit: apricots, dates, prunes, a fig and an apple ring, two apricots beside it", [layer("Ceramic", "ceramic", bowl), layer("Fruit", "fruit", fill+pile+[ringg]+figs+out, rough=.6)], KITCHEN


run(__file__)
