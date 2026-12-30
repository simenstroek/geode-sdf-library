"""Grow 14, rows 7-8: uniforms, tags, bathroom things."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from people import Tube, bigger
from he01 import euler
from people import unit
from redo43 import wall, cutbox
from redo18 import Cloth, over_, ovals
import numpy as np

SG = (("L", 1), ("R", -1))
def dm(n, kids): return grp(n, kids, size=.1)        # clothes are drawn in decimetres
def cloth(mat, n, kids, rough=.9, lay=None): return layer(lay or n, mat, [dm(n, kids)], rough=rough, hollow=True)


# ---------------------------------------------------------------- garments (decimetres)
def jacket_base(c, hem, rows=None, sleeve_end=8.4, fat=1.0):
    rows = rows or [(hem-.3, 1.92, 1.05, 0), (9.8, 1.80, 1.02, 0), (11.4, 1.90, 1.08, .02), (12.8, 2.10, 1.10, 0), (13.6, 1.98, .94, -.05)]
    torso = [*ovals("body", rows, c), spl("shoulder", [(.35, 14.32, -.08, .45), (1.05, 14.15, -.08, .47), (1.78, 13.80, -.08, .50)], c, .3, mirror="x")]
    E = sleeve_end
    TU = {q: Tube([(s*1.90, 13.72, -.08, .60*fat), (s*2.38, 12.60, -.06, .62*fat), (s*2.66, 11.15, .02, .55*fat), (s*2.82, (11.15+E)/2, .16, .50*fat), (s*2.90, E, .30, .45*fat)]) for q, s in SG}
    return torso, TU, [TU[q].shape("sleeve"+q, c, .12) for q, _ in SG]
def open_ends(TU, c): return [rod("open"+q, TU[q].at(.95)[:3], TU[q].at(1)[:3]+TU[q].dir(1)*1.2, .95, c, mode="sub", blend=.02) for q, _ in SG]
def front(F, x, y, lift=0):
    p = F.at(F.fr, [(x, y)], lift)[0][0]; return [float(v) for v in p]
def buttons(F, n, pts, r, c, lift=.02):
    out = []
    for i, (x, y) in enumerate(pts):
        P, N = F.at(F.fr, [(x, y)], lift)
        a = [float(v) for v in P[0]-N[0]*.06]; b = [float(v) for v in P[0]+N[0]*.07]
        out.append(rod(f"{n}{i}", a, b, r, c, round_=.5))
    return out

def trousers_base(c, waist=10.0, foot=.15, ankle=.55):
    hip = ovals("hip", [(waist+.2, 1.66, .84, 0), (9.0, 1.74, .90, 0), (8.2, 1.72, .92, 0), (7.8, 1.60, .86, 0)], c, .4)
    legs = [spl("leg"+q, [(s*.90, 8.45, 0, .90), (s*.96, 6.2, .01, .78), (s*1.02, 3.6, 0, .66), (s*1.07, 1.7, 0, .60), (s*1.10, foot-.25, .03, ankle)], c, .18) for q, s in SG]
    return hip, legs
def creases(F, c, rows, deep=.4):
    return [F.line(n, v, p, w, c, -w*.66, w*.95, 3, fade=True) for n, v, p, w in rows]


@piece("army_uniform")
def army_uniform():
    # real size about 1.5 m from trouser hem to collar, 0.65 m across the sleeves
    C, D, B, T_, IN = "#80835a", "#4f5a37", "#86704c", "#aaa678", "#5c6040"
    torso, TU, sl = jacket_base(C, 8.3, fat=1.08)
    F = Cloth(torso)
    hip, legs = trousers_base(C, ankle=.56)
    G = Cloth([*hip, *legs])
    rng = random.Random(7)
    def blobs(n, col, seed):
        r = random.Random(seed); ja, tr = [], []
        def add(lst, p, k=1.0):
            lst.append(ball(f"{n}{len(lst)}", P(*p), [r.uniform(.55, 1.15)*k, r.uniform(.3, .62)*k, r.uniform(.5, 1.1)*k], col, rotate=[0, 0, r.uniform(-40, 40)]))
        for side, v in enumerate((F.fr, F.bk)):
            for y0 in (9.1, 11.0, 12.8):
                add(ja, F.at(v, [(r.uniform(-1.5, -.15), y0+r.uniform(-.45, .45))])[0][0])
                add(ja, F.at(v, [(r.uniform(.15, 1.5), y0+r.uniform(-.45, .45))])[0][0])
        for q, _ in SG:
            for u in (.25, .65): add(ja, TU[q].on(u+r.uniform(-.07, .07), r.uniform(0, 360))[0], .85)
        for side, v in enumerate((G.fr, G.bk)):
            for y0 in (1.2, 3.3, 5.6, 7.9):
                for s in (1, -1): add(tr, G.at(v, [(s*r.uniform(.7, 1.35), y0+r.uniform(-.5, .5))])[0][0], .9)
        return ja, tr
    sets = [(D, blobs("d", D, 1)), (B, blobs("b", B, 2)), (T_, blobs("t", T_, 3))]
    jp = [over_(f"Camo{i}", [*torso, *sl], s[0], .018+i*.004, col, .02) for i, (col, s) in enumerate(sets)]
    tp = [over_(f"Camo_t{i}", [*hip, *legs], s[1], .018+i*.004, col, .02) for i, (col, s) in enumerate(sets)]
    # jacket: four pockets with flaps, placket, fold down collar
    PK = ((.95, 12.0, .98, 1.0, -12), (-.95, 12.0, .98, 1.0, 12), (1.0, 9.45, 1.05, .95, 0), (-1.0, 9.45, 1.05, .95, 0))
    pk = [over_("pockets", torso, [box(f"p{i}", [x, y, 1.2], [w, h, 2.4], C, round=.12, rotate=[0, 0, rz]) for i, (x, y, w, h, rz) in enumerate(PK)], .075, C, .03),
          over_("flaps", torso, [box(f"f{i}", [x-sn(rz)*h*.5, y+cs(rz)*h*.5, 1.2], [w+.08, .34, 2.4], D, round=.12, rotate=[0, 0, rz]) for i, (x, y, w, h, rz) in enumerate(PK)], .14, D, .03)]
    placket = over_("placket", torso, [box("p", [0, 11, 1.2], [.34, 6, 2.4], C)], .085, C, .02)
    collar = over_("collar", torso, [poly("c", [(.04, 13.35), (1.0, 13.05), (1.20, 14.2), (1.0, 15.6), (.2, 15.6)], -2, 2, D, mirror="x")], .17, D, .05)
    vee = poly("vee", [(0, 13.55), (.52, 14.6), (.6, 16), (-.6, 16), (-.52, 14.6)], .0, 3, IN, mode="sub", blend=.03)
    neck = cyl("neck", [0, 15.0, -.05], 1.25, 1.6, IN, mode="sub", round=.1)
    cuffs = [TU[q].band("cuffband"+q, .94, .30, .06, D) for q, _ in SG]
    eps = [rod(f"strap{s}", (s*.62, 14.78, -.08), (s*1.6, 14.40, -.08), .13, D, round_=.5) for s in (1, -1)]
    jk = grp("Jacket", [*torso, *sl, *jp, *pk, placket, collar, *cuffs, *eps, wall([*torso, *sl], .11, IN), neck, vee, *open_ends(TU, IN), cutbox("hem", C, 8.3, blend=.02)], blend=0)
    bts = buttons(F, "button", [(0, y) for y in (9.0, 10.1, 11.2, 12.3, 13.2)], .11, "#3d4229", lift=.10)
    # trousers: belt, cargo pockets on the outer legs
    belt = over_("belt", hip, [box("b", [0, 9.85, 0], [9, .42, 9], D)], .07, D, .03)
    cargo = [over_("cargo", legs, [box(f"c{s}", [s*2.2, 5.3, .05], [2.0, 1.45, 1.15], C, round=.1) for s in (1, -1)], .14, C, .04),
             over_("cargoflap", legs, [box(f"c{s}", [s*2.2, 6.05, .05], [2.05, .36, 1.25], D, round=.1) for s in (1, -1)], .19, D, .03)]
    ankle = over_("ankle", legs, [box("a", [0, .50, 0], [9, .50, 9], D)], .05, C, .06)
    fold = creases(G, C, [("k1", G.fr, [(.55, 4.3), (1.0, 4.0), (1.5, 4.25)], .14), ("k2", G.fr, [(-1.5, 4.1), (-1.0, 3.85), (-.55, 4.15)], .14), ("a1", G.fr, [(.6, 1.35), (1.1, 1.05), (1.55, 1.3)], .13), ("a2", G.fr, [(-1.55, 1.25), (-1.1, 1.0), (-.6, 1.3)], .13), ("h1", G.fr, [(.2, 7.9), (.8, 8.4), (1.4, 8.6)], .12), ("h2", G.fr, [(-.2, 7.9), (-.8, 8.4), (-1.4, 8.6)], .12)])
    tr = grp("Trousers", [*hip, *legs, *fold, *tp, belt, *cargo, ankle, wall([*hip, *legs], .11, IN), cutbox("cut", C, .15, waist_top, blend=.02) if False else cutbox("cut", C, .15, 10.15, blend=.02)])
    return "Camouflage army uniform: jacket with four flap pockets and fold-down collar, cargo trousers, patches of three colours", [cloth("cotton", "Cotton_jacket", [jk]), cloth("cotton", "Cotton_trousers", [tr]), layer("Plastic_buttons", "plastic", [dm("b", bts)])], {"is": "army_uniform", "setting": ["camp", "battlefield"], "parts": {"jacket": part(["Cotton_jacket", "Plastic_buttons"], "loose")}}


@piece("chef_uniform")
def chef_uniform():
    # real size: trouser hem to top of the hat about 1.75 m; white double-breasted jacket, grey trousers, toque on the collar
    W, WD, IN, G, GD, BK = "#f2f1ec", "#d9d8d2", "#c6c5bf", "#9a9b9e", "#77787c", "#26282b"
    torso, TU, sl = jacket_base(W, 8.1)
    F = Cloth(torso)
    lap = grp("lap", [F.line("edge", F.fr, [(-.95, 8.15), (-.95, 10.5), (-.95, 12.5), (-.78, 13.5), (-.35, 14.25)], .045, IN, .0, .02, 4, mode="sub")])
    neck = cyl("neck", [0, 15.1, -.08], 1.16, 1.8, IN, mode="sub", round=.1)
    cuffs = [TU[q].band("cuff"+q, .90, .62, .085, W) for q, _ in SG]
    fold = creases(F, W, [("f1", F.fr, [(1.6, 12.6), (1.3, 11.4), (1.45, 10.3)], .10), ("f2", F.fr, [(-1.6, 12.6), (-1.35, 11.4), (-1.5, 10.3)], .10), ("f3", F.bk, [(-1.3, 10.8), (0, 10.4), (1.3, 10.8)], .12)])
    over = over_("breast", torso, [poly("p", [(-.95, 8.0), (1.05, 8.0), (1.05, 13.2), (.45, 14.45), (-.45, 14.45), (-.95, 13.2)], 0, 3, W)], .06, W, .03)
    hems = over_("hemband", torso, [box("h", [0, 8.33, 0], [9, .22, 9], WD)], .09, WD, .03)
    jk = grp("Jacket", [*torso, *sl, *fold, over, hems, *cuffs, *[x for x in lap["children"]], wall([*torso, *sl], .11, IN), neck, *open_ends(TU, IN), cutbox("hem", W, 8.15, blend=.02)])
    collar = grp("Collar", [lathe("c", [0, 14.45, -.08], [[.74, 0], [.70, .30], [.66, .55]], W), cyl("in", [0, 14.8, -.08], .55, 1.6, IN, mode="sub"), box("gap", [0, 15.0, .68], [.22, .8, .7], IN, mode="sub", blend=.05)])
    bts = buttons(F, "button", [(s*.52, y) for s in (1, -1) for y in (9.2, 10.2, 11.2, 12.2, 13.2)], .135, BK, lift=.07)
    hip, legs = trousers_base(G, waist=9.9, ankle=.54)
    Gc = Cloth([*hip, *legs])
    tfold = creases(Gc, G, [("k1", Gc.fr, [(.55, 4.3), (1.0, 4.05), (1.5, 4.25)], .11), ("k2", Gc.fr, [(-1.5, 4.0), (-1.0, 3.8), (-.55, 4.1)], .11), ("a1", Gc.fr, [(.65, 1.2), (1.1, .95), (1.55, 1.15)], .10), ("a2", Gc.fr, [(-1.55, 1.1), (-1.1, .9), (-.65, 1.15)], .10)])
    press = [Gc.line(f"press{s}", Gc.fr, [(s*.98, 7.0), (s*1.02, 4.8), (s*1.07, 2.4), (s*1.10, .2)], .06, "#a8a9ac", -.02, .05, 3) for s in (1, -1)]
    cuff = over_("turnup", legs, [box("a", [0, .47, 0], [9, .60, 9], GD)], .06, GD, .03)
    tr = grp("Trousers", [*hip, *legs, *tfold, *press, cuff, wall([*hip, *legs], .11, GD), cutbox("cut", G, .15, 10.05, blend=.02)])
    # toque: tall band round the collar, soft puffed crown
    band = [lathe("band", [0, 14.75, -.08], [[.82, 0], [.86, .5], [.88, 1.05]], W), grp("pleats", [box("p", [0, 0, .90], [.07, .80, .16], WD, repeat=rad(22, 0))], at=[0, 15.3, -.08], mode="sub", blend=.05)]
    crown = [ball("puff", [0, 16.25, -.08], [2.35, 1.15, 2.2], W)]+[ball(f"lobe{i}", [1.02*sn(a), 16.28, -.08+.94*cs(a)], [1.0, 1.05, 1.0], W, blend=.16) for i, a in enumerate(range(0, 360, 45))]+[ball("top", [0, 16.6, -.08], [1.6, .75, 1.5], W, blend=.25)]
    hat = grp("Toque", [*band, *crown, cyl("in", [0, 15.0, -.08], .62, 2.2, IN, mode="sub", round=.1)])
    return "Chef uniform: white double-breasted jacket with ten dark buttons and turned cuffs, grey trousers, tall pleated toque on the collar", [cloth("cotton", "Cotton_jacket", [jk, collar]), cloth("cotton", "Cotton_trousers", [tr]), cloth("cotton", "Cotton_hat", [hat]), layer("Plastic_buttons", "plastic", [dm("b", bts)])], {"is": "chef_uniform", "setting": ["kitchen"], "parts": {"hat": part(["Cotton_hat"], "loose")}}


@piece("bathrobe")
def bathrobe():
    # adult bathrobe 1.25 m long, shawl collar, tied belt, two patch pockets
    C, CL_, CD, IN = "#e6dccb", "#efe7d8", "#c9bca6", "#cfc2ab"
    rows = [(-.4, 2.45, 1.20, 0), (2.5, 2.20, 1.10, 0), (5.2, 1.80, 1.0, 0), (7.0, 1.88, 1.08, .02), (8.4, 2.08, 1.12, 0), (9.3, 1.94, .96, -.05)]
    torso = [*ovals("body", rows, C), spl("shoulder", [(.35, 9.98, -.08, .48), (1.05, 9.82, -.08, .50), (1.75, 9.48, -.08, .53)], C, .3, mirror="x")]
    TU = {q: Tube([(s*1.88, 9.40, -.08, .66), (s*2.42, 8.20, -.05, .70), (s*2.75, 6.70, .05, .66), (s*2.95, 5.50, .18, .63), (s*3.05, 4.40, .28, .62)]) for q, s in SG}
    sl = [TU[q].shape("sleeve"+q, C, .14) for q, _ in SG]
    F = Cloth(torso)
    fold = creases(F, C, [("s1", F.fr, [(.7, 4.4), (.95, 2.6), (1.25, .2)], .20), ("s2", F.fr, [(-.6, 4.4), (-.7, 2.4), (-.75, .2)], .20), ("s3", F.bk, [(-1.0, 4.6), (-1.15, 2.5), (-1.35, .2)], .22), ("s4", F.bk, [(.7, 4.6), (.8, 2.4), (.95, .2)], .22), ("c1", F.fr, [(1.55, 7.4), (.9, 6.2), (.4, 5.9)], .14), ("c2", F.fr, [(-1.55, 7.4), (-.9, 6.2), (-.4, 5.9)], .14)])
    edge = F.line("overlap", F.fr, [(.05, 7.0), (-.25, 5.6), (-.35, 3.5), (-.42, 1.5), (-.48, .05)], .06, IN, .0, .03, 4, mode="sub")
    pockets = [over_("pockets", torso, [box(f"p{s}", [s*1.25, 3.0, 1.3], [1.15, 1.35, 2.2], C, round=.1) for s in (1, -1)], .09, C, .03)]
    lips = [over_("lips", torso, [box(f"p{s}", [s*1.25, 3.70, 1.3], [1.19, .24, 2.2], CL_, round=.08) for s in (1, -1)], .14, CL_, .03)]
    belt = over_("belt", torso, [box("b", [0, 5.25, 0], [9, .52, 9], CL_)], .11, CL_, .03)
    hem = box("hemline", [0, .42, 0], [9, .05, 9], CD, mode="seam", blend=.03)
    collar = over_("collar", torso, [poly("c", [(.02, 6.6), (.55, 7.2), (1.22, 8.7), (1.20, 9.9), (.9, 11.2), (.15, 11.2)], -2, 2, CL_, mirror="x")], .20, CL_, .07)
    vee = poly("vee", [(0, 7.45), (.62, 9.6), (.68, 12), (-.68, 12), (-.62, 9.6)], .0, 3, IN, mode="sub", blend=.05)
    neck = cyl("neck", [0, 10.8, -.08], 1.2, 1.9, IN, mode="sub", round=.1)
    cuffs = [TU[q].band("cuff"+q, .91, .60, .11, CL_) for q, _ in SG]
    robe = grp("Robe", [*torso, *sl, *fold, edge, *pockets, *lips, hem, collar, belt, *cuffs, wall([*torso, *sl], .12, IN), neck, vee, *open_ends(TU, IN), cutbox("cut", C, 0, blend=.02)])
    z = front(F, .25, 5.25, .16)[2]
    ty = [ball("knot", [.25, 5.25, z+.02], [.62, .56, .42], CL_),
          spl("loopa", [(.3, 5.2, z, .17), (.85, 5.05, z+.06, .15), (.95, 4.80, z+.02, .14)], CL_, .03),
          *[spl(f"end{i}", [(.25+dx*.2, 5.1, z+.05, .16), (.25+dx, 4.2, front(F, .25+dx, 4.2, .16)[2], .16), (.25+dx*1.4, ye, front(F, .25+dx*1.4, ye, .16)[2], .17)], CL_, .02) for i, (dx, ye) in enumerate(((-.22, 2.9), (.34, 3.25)))]]
    return "Bathrobe: soft towelling robe with shawl collar, tied belt, patch pockets and turned cuffs", [cloth("cotton", "Cotton", [robe, *ty], .95)], {"is": "bathrobe", "setting": ["home", "bath"]}


@piece("cheerleader_pom_pom")
def pompom():
    # 32 cm ball of foil strips
    R_ = .165; cols = ("#c9ced3", "#eef1f4", "#9fa6ad"); strips, tips = [], []
    n = 190; rng = random.Random(3)
    for i in range(n):
        y = 1-2*(i+.5)/n; r = math.sqrt(1-y*y); a = i*2.39996
        d = np.array([r*math.cos(a), y, r*math.sin(a)])+np.array([rng.uniform(-.1, .1) for _ in range(3)]); d = d/np.linalg.norm(d)
        u = unit(np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])); v = np.cross(d, u); t = rng.uniform(0, math.pi); u, v = u*math.cos(t)+v*math.sin(t), v*math.cos(t)-u*math.sin(t)
        L_ = R_*rng.uniform(.88, 1.0); c = np.array([0, R_, 0])
        M = np.column_stack([u, d, np.cross(u, d)])
        strips.append(box(f"s{i}", P(*(c+d*(L_*.5))), [.013, L_, .0042], cols[i % 3], rotate=euler(M), round=.1))
    core = ball("core", [0, R_, 0], .15, "#8f969d")
    grip = ring("grip", R_-.004, R_+.004, .02, .012, "#8f969d")
    return "Cheerleader pom-pom: a round burst of silver foil strips", [layer("Plastic", "plastic", [core, *strips], rough=.25, metal=.6)], {"is": "pom_pom", "mount": "surface", "setting": ["arena", "school"]}


def plate_shape(n, w, h, z0, z1, c, r, **k):
    """A flat plate with rounded corners, centred on x, y."""
    return [bx(n+"a", -w/2+r, w/2-r, -h/2, h/2, z0, z1, c), bx(n+"b", -w/2, w/2, -h/2+r, h/2-r, z0, z1, c),
            cyl(n+"c", [w/2-r, h/2-r, (z0+z1)/2], 2*r, z1-z0, c, axis="z", mirror="x"), cyl(n+"d", [w/2-r, -h/2+r, (z0+z1)/2], 2*r, z1-z0, c, axis="z", mirror="x")]

def chain(n, pts, r, gap, c):
    """A ball chain: a thin core and beads along a smooth path."""
    from he01 import curve
    q = curve([(*p, 0) for p in pts], 16)[:, :3]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = int(l[-1]/gap)+1
    B = [[float(np.interp(l[-1]*i/(m-1), l, q[:, j])) for j in range(3)] for i in range(m)]
    return [ball(f"{n}{i}", P(*b), 2*r, c) for i, b in enumerate(B)] + [rod(f"{n}w{i}", a, b, r*.45, c, round_=1) for i, (a, b) in enumerate(zip(B, B[1:]))]


@piece("dog_tag")
def dog_tag():
    # two steel tags 2.9 x 5 cm on a ball chain, hung as in the picture; 11 cm in all
    S_, E, CH = "#c3c6c6", "#dadddc", "#aeb2b5"
    def tag(n, x, y, a, z):
        rim = grp(n+"rim", [*plate_shape("o", .029, .050, -.0012, .0022, E, .011), *[{**s, "mode": "sub"} for s in plate_shape("i", .0245, .0455, .0004, .004, E, .009)]])
        g = grp(n, [*plate_shape("p", .027, .048, -.0012, .001, S_, .010), rim, ball("boss", [0, .0185, .0008], [.009, .009, .003], E), cyl("hole", [0, .0185, 0], .0036, .02, S_, axis="z", mode="sub")], at=[x, y, z], rotate=[0, 0, a])
        return g
    t1 = tag("tag1", -.0150, .0278, -27, .0014); t2 = tag("tag2", .0150, .0278, 27, -.0014)
    h1 = (-.0150+.0185*sn(27), .0278+.0185*cs(27)); h2 = (.0150-.0185*sn(27), .0278+.0185*cs(27))
    path = [(h1[0], h1[1], .002), (-.012, .056, .001), (-.030, .068, 0), (-.043, .084, 0), (-.038, .102, 0), (-.024, .108, 0), (-.010, .100, 0), (0, .092, 0), (.012, .102, 0), (.026, .108, 0), (.040, .101, 0), (.043, .086, 0), (.030, .070, 0), (.012, .058, -.001), (h2[0], h2[1], -.002)]
    links = [torus("link1", [h1[0], h1[1], .002], .0036, .0008, CH, axis="x"), torus("link2", [h2[0], h2[1], -.002], .0036, .0008, CH, axis="x")]
    return "Dog tags: two rounded steel tags with raised rims on a looped ball chain", [layer("Stainless_steel", "stainless_steel", [t1, t2, *chain("bead", path, .0015, .0033, CH), *links], rough=.35, metal=.7)], {"is": "dog_tag", "mount": "surface", "setting": ["camp", "battlefield"]}


@piece("lanyard")
def lanyard():
    # ribbon loop 45 cm high with a snap hook; hangs as in the picture
    C, CD, M, MD = "#d9ccb8", "#bfae94", "#c4c7ca", "#8f9499"
    def strap(n, a, b, z, c=C):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy)
        return box(n, [(a[0]+b[0])/2, (a[1]+b[1])/2, z], [l+.004, .024, .006], c, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], round=.2)
    top = .46; wr = .085
    ribbon = [strap("top", (-.062, top), (.062, top), 0),
              strap("cl", (-.060, top+.001), (-.078, top-.030), 0), strap("cr", (.060, top+.001), (.078, top-.030), 0),
              strap("l", (-.077, top-.025), (-.010, .125), .001), strap("r", (.077, top-.025), (.010, .125), -.001),
              bx("tail", -.014, .014, .088, .135, -.006, .006, C, round=.2),
              *[bx(f"st{i}", -.015, .015, y, y+.004, -.0068, .0068, CD) for i, y in enumerate((.096, .122))]]
    metal = [bx("crimp", -.014, .014, .078, .092, -.007, .007, M, round=.3), torus("eye", [0, .072, 0], .0085, .0028, M, axis="z"),
             cyl("neckpin", [0, .058, 0], .009, .016, MD, round=.2), ball("swivel", [0, .048, 0], .012, M),
             bent("hook", [(0, .048, 0), (.012, .040, 0), (.020, .018, 0), (.014, .004, 0), (-.004, .004, 0), (-.018, .014, 0), (-.013, .030, 0), (0, .044, 0)], .0036, M, f=.008),
             rod("gate", (.0005, .043, .001), (.0135, .015, .001), .0022, MD, round_=1)]
    return "Lanyard: flat woven ribbon loop with a swivel snap hook", [layer("Cloth", "cloth", ribbon), layer("Steel", "steel", metal, rough=.3, metal=.8)], {"is": "lanyard", "mount": "surface", "setting": ["office", "school"]}


@piece("name_tag")
def name_tag():
    # badge holder 10.4 x 7 cm with card and clip, 11 cm with the strap; blank card
    PL, PE, W, M, MD = "#8f9598", "#b9bec0", "#f4f4f0", "#b7bbbe", "#6d7276"
    holder = grp("holder", [*plate_shape("f", .104, .070, -.002, .002, PL, .006), *[{**s, "mode": "sub"} for s in plate_shape("w", .098, .050, .0008, .01, PL, .002)]], at=[0, .035, 0])
    holder["children"] = holder["children"]
    cut = [cyl(f"hole{s}", [s*.027, .064, 0], .0055, .02, PL, axis="z", mode="sub") for s in (1, -1)] + [bx("slot", -.008, .008, .0615, .0655, -.01, .01, PL, mode="sub", round=.5)]
    lip = [*[bx(f"lip{i}", -.049, .049, y-.0008, y+.0008, .0, .0028, PE) for i, y in enumerate((.0605, .0095))]]
    body = grp("sleeve", [holder, *cut])
    card = grp("card", plate_shape("c", .096, .048, .0002, .0018, W, .002), at=[0, .035, 0])
    strap = grp("strap", [bx("s", -.0065, .0065, .0630, .098, .002, .0048, PE, round=.3), bx("back", -.0065, .0065, .0630, .076, -.0048, -.002, PE, round=.3), bx("bridge", -.0065, .0065, .0625, .0655, -.0048, .0048, PE)])
    clip = [bx("jaw", -.008, .008, .084, .112, .0035, .008, M, round=.4), bx("jawb", -.008, .008, .088, .112, -.0015, .0035, MD, round=.3), bx("slot", -.0035, .0035, .104, .108, .005, .02, MD, mode="sub"),
            cyl("snap", [0, .0755, .0058], .0095, .004, M, axis="z", round=.3), cyl("snap2", [0, .093, .009], .0085, .003, MD, axis="z", round=.3), cyl("snapdot", [0, .093, .0102], .0045, .002, M, axis="z", round=.4)]
    return "Name badge: clear sleeve with a blank white card, clip on a short strap", [layer("Plastic", "plastic", [body, *lip, strap], rough=.15), layer("Paper", "paper", [card]), layer("Steel", "steel", clip, rough=.3, metal=.8)], {"is": "name_tag", "mount": "surface", "setting": ["office", "school"]}


@piece("toilet_brush")
def toilet_brush():
    # holder 14 cm wide, 13 cm high; brush 40 cm tall
    C, CD, BR = "#d9d2c6", "#bdb5a6", "#e9e6df"
    pot = [shell("pot", [[.064, 0], [.069, .004], [.070, .016], [.066, .019], [.056, .118], [.059, .122], [.059, .130], [.056, .133]], .005, C, floor=.008)]
    handle = [lathe("guard", [0, 0, 0], [[.030, .112], [.033, .118], [.022, .127], [.010, .134]], BR), lathe("stem", [0, 0, 0], [[.009, .12], [.0075, .24], [.0085, .26], [.0105, .266], [.008, .272], [.0085, .34], [.0115, .395]], C),
              grp("loop", [bx("plate", -.0125, .0125, .37, .412, -.0065, .0065, C, round=.9), bx("eye", -.0045, .0045, .388, .404, -.02, .02, C, mode="sub", round=.9)], blend=0)]
    head = [cyl("core", [0, .065, 0], .012, .10, BR)] + [cyl(f"disc{i}", [0, y, 0], r, .008, BR, round=.8) for i, (y, r) in enumerate(((.024, .068), (.042, .080), (.060, .084), (.078, .084), (.096, .078), (.111, .064)))]
    head += [grp("tufts", [box("t", [0, 0, .045], [.006, .11, .02], BR, repeat=rad(18, 0))], at=[0, .067, 0], mode="sub")]
    return "Toilet brush: tapered holder, brush with long handle and hanging loop", [layer("Plastic", "plastic", pot, hollow=True), layer("Plastic_brush", "plastic", [*handle, *head], rough=.5)], {"is": "toilet_brush", "setting": ["bath", "home"], "parts": {"brush": part(["Plastic_brush"], "loose")}}


@piece("shower_head")
def shower_head():
    # hand shower: head 12 cm, 27 cm with handle, on a wall bracket, hose loop to the wall outlet; back of the rosette on z = 0
    S_, SD, FC = "#c9ced2", "#8c9399", "#dfe2e3"
    hc = np.array([-.075, .43, .105]); n = unit([-.20, -.18, 1]); u = unit(np.cross([0, 1, 0], n)); v = np.cross(n, u)
    def at(a, b=0, d=0): return [float(q) for q in hc+u*a+v*b+n*d]
    head = [rod("cup", at(0, 0, -.038), at(0, 0, -.012), .040, S_, round_=1), rod("rim", at(0, 0, -.016), at(0, 0, .008), .062, S_, round_=.35)]
    face = [rod("plate", at(0, 0, .004), at(0, 0, .012), .051, FC, round_=.2)]
    for k, (rr, m) in enumerate(((.014, 6), (.027, 12), (.040, 18))):
        face += [rod(f"noz{k}_{i}", at(rr*math.cos(6.283*i/m), rr*math.sin(6.283*i/m), .006), at(rr*math.cos(6.283*i/m), rr*math.sin(6.283*i/m), .0165), .0038, SD, round_=.5) for i in range(m)]
    neck = [spl("neck", [(*at(0, -.015, -.028), .030), (-.040, .365, .078, .019), (-.010, .295, .085, .0165), (.020, .215, .085, .0175), (.038, .160, .085, .0135)], S_, .012)]
    grip = [spl("grip", [(-.020, .315, .097, .009), (.000, .265, .102, .012), (.022, .205, .100, .008)], FC, .003)]
    holder = [rod("cradle", (.008, .236, .085), (.026, .188, .085), .026, S_, round_=.3), rod("arm", (.022, .208, .08), (.080, .222, .040), .015, S_, round_=.5),
              rod("stub", (.080, .222, .045), (.080, .222, .008), .022, S_, round_=.3), cyl("rosette", [.080, .222, .008], .085, .016, S_, axis="z", round=.3), cyl("cap", [.080, .222, .018], .044, .012, SD, axis="z", round=.6)]
    nuts = [rod("nut", (.036, .166, .085), (.044, .144, .085), .0155, SD, round_=.2), rod("outlet", (.078, .212, .035), (.080, .170, .040), .013, S_, round_=.3), rod("nut2", (.080, .180, .040), (.080, .160, .040), .0155, SD, round_=.2)]
    pts = [(.042, .150, .085), (.050, .090, .085), (.058, .035, .080), (.076, .008, .068), (.092, .030, .052), (.086, .100, .042), (.080, .163, .040)]
    hose = [spl("hose", [(*p, .0085) for p in pts], S_)]
    from he01 import curve
    q = curve([(*p, 0) for p in pts], 16)[:, :3]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = int(l[-1]/.012)
    for i in range(1, m):
        a = [float(np.interp(l[-1]*i/m+d, l, q[:, j])) for d in (-.0022, .0022) for j in range(3)]
        hose.append(rod(f"rib{i}", a[:3], a[3:], .0105, SD, round_=.8))
    return "Hand shower on a wall holder: round head with nozzles, chrome handle, ribbed hose", [layer("Stainless_steel", "stainless_steel", [*head, *neck, *holder, *nuts, *hose], rough=.22, metal=.85), layer("Plastic_face", "plastic", [*face, *grip])], {"is": "shower_head", "mount": "wall", "setting": ["bath", "home"]}


@piece("shower_curtain")
def shower_curtain():
    # rod 1.75 m, curtain 1.5 x 1.8 m with eight soft folds; 1.95 m high
    C, CD, M, MD = "#e8e0d0", "#cfc5b0", "#b9bfc4", "#80868c"
    W, folds, amp, th = 1.50, 7, .040, .021
    def z(x): return amp*math.cos((x+W/2)/W*folds*2*math.pi)
    m = folds*8; xs = [-W/2+W*i/m for i in range(m+1)]
    panel = []
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        za, zb = z(a), z(b); l = math.hypot(b-a, zb-za)
        panel.append(box(f"p{i}", [(a+b)/2, .925, (za+zb)/2], [l+.012, 1.80, th], C, rotate=[0, -math.degrees(math.atan2(zb-za, b-a)), 0], round=.3, blend=.006))
    hem = [box(f"h{i}", [(a+b)/2, .075, (z(a)+z(b))/2], [math.hypot(b-a, z(b)-z(a))+.012, .05, th+.008], CD, rotate=[0, -math.degrees(math.atan2(z(b)-z(a), b-a)), 0], round=.3) for i, (a, b) in enumerate(zip(xs, xs[1:]))]
    hem = [{**h, "at": [h["at"][0], .0 + .05, h["at"][2]]} for h in hem]
    top = [bx("tape", -W/2, W/2, 1.775, 1.815, z(-W/2)-.001, z(-W/2)+.001, CD)]
    bar = [cyl("rod", [0, 1.89, z(-W/2)], .030, 1.74, M, axis="x"), cyl("end", [.875, 1.89, z(-W/2)], .055, .035, MD, axis="x", round=.3, mirror="x"), cyl("sleeve", [.33, 1.89, z(-W/2)], .036, .02, MD, axis="x")]
    rings = []
    for i in range(folds+1):
        x = -W/2+W*i/folds; x = max(-W/2+.012, min(W/2-.012, x))
        rings.append(torus(f"ring{i}", [x, 1.852, z(-W/2)], .045, .0085, MD, axis="x"))
        rings.append(cyl(f"eye{i}", [x, 1.800, z(-W/2)], .045, th+.016, M, axis="z", round=.3))
    return "Shower curtain: folded cream curtain hung on rings from a chrome rod", [layer("Cloth", "cloth", [*panel, *hem], rough=.8), layer("Steel", "steel", [*bar, *rings], rough=.3, metal=.8)], {"is": "shower_curtain", "setting": ["bath", "home"]}


@piece("bathroom_cabinet")
def bathroom_cabinet():
    # wall cabinet 46 x 62 x 17 cm, mirror door, empty with two shelves; back on z = 0
    C, CL_, CD, MR, K = "#b98d5c", "#c89d69", "#8f693f", "#d5dde0", "#8b9095"
    case = [bx("case", -.20, .20, .045, .555, 0, .14, C, round=.01), bx("inside", -.182, .182, .063, .537, .018, .2, CD, mode="sub"),
            *[bx(f"shelf{i}", -.183, .183, y, y+.014, .012, .128, C) for i, y in enumerate((.22, .38))]]
    crown = [bx("c1", -.212, .212, .548, .564, 0, .152, CL_, round=.1), bx("c2", -.224, .224, .562, .582, 0, .164, C, round=.3), bx("c3", -.238, .238, .580, .600, 0, .178, CL_, round=.1)]
    base = [bx("b1", -.214, .214, .030, .048, 0, .155, CL_, round=.3), bx("b2", -.228, .228, .006, .032, 0, .168, C, round=.15), bx("b3", -.218, .218, 0, .008, 0, .158, CD)]
    door = [bx("door", -.180, .180, .060, .540, .140, .162, CL_, round=.08), bx("recess", -.132, .132, .108, .492, .150, .2, CD, mode="sub"),
            grp("joints", [bx("j", .130, .182, .107, .1085, .160, .17, CD)], mode="seam", blend=.0015, mirror="x"), grp("joints2", [bx("j2", .130, .182, .4915, .493, .160, .17, CD)], mode="seam", blend=.0015, mirror="x")]
    bead = [bx("bead", -.138, .138, .102, .498, .150, .158, C), bx("bin", -.128, .128, .112, .488, .12, .2, C, mode="sub")]
    mirror = [bx("glass", -.131, .131, .109, .491, .148, .1545, MR)]
    knob = [cyl("stem", [-.156, .29, .169], .010, .016, K, axis="z"), ball("knob", [-.156, .29, .181], .028, K)]
    hinges = [cyl(f"hinge{i}", [.184, y, .150], .010, .045, K, round=.3) for i, y in enumerate((.14, .46))]
    return "Bathroom cabinet: oak wall cabinet with crown and base mouldings, a mirror door and shelves", [layer("Oak", "oak", [*case, *crown, *base]), layer("Oak_door", "oak", [*door, grp("b", bead)]), layer("Mirror_glass_door", "mirror_glass", mirror), layer("Iron_knob", "iron", knob, rough=.35, metal=.7), layer("Iron", "iron", hinges, rough=.4, metal=.6)], \
        {"is": "bathroom_cabinet", "mount": "wall", "setting": ["bath", "home"], "parts": {"door": part(["Oak_door", "Mirror_glass_door", "Iron_knob"], "hinge", [.184, .30, .150], [0, 1, 0])}}


@piece("towel_rack")
def towel_rack():
    # empty chrome towel rail 66 cm on two round wall flanges; back on z = 0
    S_, SD = "#c6cbd0", "#8e959b"
    post = [cyl("flange", [.27, .045, .007], .090, .014, S_, axis="z", round=.3, mirror="x"), cyl("step", [.27, .045, .018], .062, .014, SD, axis="z", round=.3, mirror="x"),
            lathe("neck", [.27, .045, .012], [[.024, 0], [.015, .022], [.014, .050], [.018, .066]], S_, rotate=[90, 0, 0], mirror="x"),
            ball("hub", [.27, .045, .082], .044, S_, mirror="x")]
    bar = [cyl("bar", [0, .045, .082], .024, .60, S_, axis="x"), lathe("finial", [.296, .045, .082], [[.016, 0], [.020, .008], [.012, .016], [.017, .028], [.004, .038]], SD, rotate=[0, 0, -90]),
           lathe("finial2", [-.296, .045, .082], [[.016, 0], [.020, .008], [.012, .016], [.017, .028], [.004, .038]], SD, rotate=[0, 0, 90]), cyl("collar", [.235, .045, .082], .032, .012, SD, axis="x", round=.3, mirror="x")]
    return "Towel rail: chrome bar with turned ends between two round wall mounts, empty", [layer("Stainless_steel", "stainless_steel", [*post, *bar], rough=.2, metal=.85)], {"is": "towel_rack", "mount": "wall", "setting": ["bath", "home"]}


@piece("stack_of_towels")
def stack():
    # two bath towels 42 x 30 cm and a hand towel on top, folded; 24 cm high
    C, C2, CD = "#e4d9c6", "#ece3d2", "#c8bba3"
    def towel(n, w, d, h, x, y, z, ry, c):
        # the fold is at the left end: two thick layers meet round it, their open edges at front and right
        body = [bx("slab", -w/2, w/2, 0, h, -d/2, d/2, c, round=.55),
                box("gap", [.035, h*.50, 0], [w, .010, d+.05], CD, mode="sub", round=.6, blend=.006),
                grp("front_lines", [bx("l1", -w, w, h*.25-.0012, h*.25+.0012, d/2-.004, d/2+.01, CD), bx("l2", -w, w, h*.75-.0012, h*.75+.0012, d/2-.004, d/2+.01, CD)], mode="seam", blend=.004),
                ]
        band = [grp("band", [bx("b", w*.20, w*.33, -.0, h*.5-.004, -d/2-.002, d/2+.002, c, round=.45), bx("b2", w*.20, w*.33, h*.5+.004, h, -d/2-.002, d/2+.002, c, round=.45),
                             grp("lines", [bx("a", w*.215, w*.223, -.1, .2, -d, d, CD), bx("z", w*.307, w*.315, -.1, .2, -d, d, CD)], mode="seam", blend=.004)])]
        roll = [grp("rolls", [cyl(f"eye{i}", [-w/2+h*.28, yy, 0], h*.10, d+.05, CD, axis="z") for i, yy in enumerate((h*.27, h*.73))], mode="sub", blend=.004)]
        return grp(n, [*body, *band, *roll], at=[x, y, z], rotate=[0, ry, 0])
    t = [towel("big1", .42, .30, .085, 0, 0, 0, 0, C), towel("big2", .41, .29, .085, -.005, .083, 0, 2, C2), towel("hand", .27, .22, .068, -.035, .165, .01, -3, C)]
    return "Stack of folded towels: two bath towels and a hand towel with woven bands", [layer("Cotton", "cotton", t, rough=.97)], {"is": "stack_of_towels", "mount": "surface", "setting": ["bath", "home"]}


@piece("loofah")
def loofah():
    # mesh bath pouf 13 cm with a cord loop, 23 cm in all
    C, C2, CR = "#f1e7cc", "#f8f0da", "#e2d3b0"
    R_ = .066; c = np.array([0, .066, 0]); ruff = []
    rng = random.Random(5); n = 46
    for i in range(n):
        y = 1-2*(i+.5)/n; r = math.sqrt(1-y*y); a = i*2.39996
        d = np.array([r*math.cos(a), y, r*math.sin(a)])
        u = unit(np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])); v = np.cross(d, u); t = rng.uniform(0, math.pi); u, v = u*math.cos(t)+v*math.sin(t), v*math.cos(t)-u*math.sin(t)
        # a wavy open frill standing out of the ball
        pts = []
        for k in range(5):
            s = (k-2)/2; q = c+d*(R_*(.93+.07*(k % 2)))+u*(.024*s)+v*(.009*(1 if k % 2 else -1))
            pts.append((*[float(w) for w in q], .0052))
        ruff.append(spl(f"f{i}", pts, (C, C2)[i % 2], .003))
    core = ball("core", P(*c), .100, CR)
    cord = [bent("cord", [(0, .12, 0), (-.020, .165, 0), (-.022, .212, 0), (0, .232, 0), (.022, .212, 0), (.020, .165, 0), (.004, .12, 0)], .0042, CR, f=.02), ball("tie", [0, .130, 0], [.026, .016, .026], CR)]
    return "Loofah: puffy bath pouf of frilled mesh with a cord loop", [layer("Plastic", "plastic", [core, *ruff, *cord], rough=.7)], {"is": "loofah", "mount": "surface", "setting": ["bath", "home"]}


@piece("bath_bomb")
def bath_bomb():
    # 8 cm ball pressed in two halves: a ridge round the middle, clouds of three colours
    PK, BL, YE, LI = "#ebbfd6", "#a9d3e6", "#f3e3ae", "#c9bce4"
    R_ = .40; c = [0, .39, 0]; rng = random.Random(11)
    def S_(g): return [ball("s", c, 2*(R_+g), PK)]
    def cloud(n, col, seeds, g):
        reg = []
        for k, (az, el) in enumerate(seeds):
            for j in range(9):
                a = az+rng.uniform(-30, 30); e = el+rng.uniform(-18, 18)
                p = [c[0]+R_*cs(e)*sn(a), c[1]+R_*sn(e), c[2]+R_*cs(e)*cs(a)]
                reg.append(ball(f"{n}{k}_{j}", P(*p), rng.uniform(.13, .24), col))
        return grp(n, [grp("where", reg), {**grp("skin", [ball("s", c, 2*(R_+g), col)]), "mode": "intersect", "blend": .01}])
    base = [ball("body", c, 2*R_, PK), torus("seam", [0, .37, 0], .392, .032, "#e3b4cc"), bx("flat", -1, 1, -1, .008, -1, 1, PK, mode="sub", blend=.02)]
    col = [cloud("yellow", YE, [(25, 55), (75, 30), (230, 45)], .004), cloud("blue", BL, [(10, 20), (45, 0), (165, 15), (290, 30)], .007), cloud("lilac", LI, [(-45, -35), (120, -30), (215, -10)], .010)]
    return "Bath bomb: round fizz ball in pink, blue and yellow with a middle ridge", [layer("Soap", "foam", [dm("bomb", [*base, *col])], rough=.95)], {"is": "bath_bomb", "mount": "surface", "setting": ["bath", "home"]}


@piece("bubble_bath")
def bubble_bath():
    # bottle 9 cm wide, 23 cm high with a ribbed screw cap; closed, no liquid shown
    B, W, WD = "#efe6cf", "#f3f2ee", "#d8d6d0"
    body = [shell("bottle", [[.040, 0], [.046, .004], [.048, .014], [.048, .140], [.046, .156], [.038, .168], [.024, .176], [.019, .180], [.019, .192]], .003, B, floor=.005),
            torus("lip", [0, .182, 0], .021, .0028, B)]
    cap = [shell("cap", [[.0245, .185], [.0255, .188], [.0255, .222], [.0235, .226]], .003, W) if False else lathe("cap", [0, 0, 0], [[.0245, .186], [.0258, .189], [.0255, .222], [.0232, .2265]], W),
           cyl("bore", [0, .186, 0], .0215, .018, WD, mode="sub"), grp("ribs", [box("r", [0, 0, .0260], [.0018, .030, .003], WD, repeat=rad(36, 0))], at=[0, .205, 0], mode="sub", blend=.0008)]
    return "Bubble bath: cream bottle with a rounded shoulder and a white ribbed cap", [layer("Plastic", "plastic", body, rough=.18, hollow=True), layer("Plastic_cap", "plastic", cap, rough=.4)], {"is": "bubble_bath", "mount": "surface", "setting": ["bath", "home"], "parts": {"cap": part(["Plastic_cap"], "loose")}}


run(__file__)
