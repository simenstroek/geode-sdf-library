"""ev2 batch b34: eight animals (the church and bridge are in ev2_b34b.py). python tools/designs/ev2_b34.py [id ...]  (writes candidates/c01.json)"""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from ev2_b03 import *


def disc(n, coat_hide, ray, d, c, rise, th=None, **k):
    "flat oval spot (w, h) lying on the skin"
    return spot(n, coat_hide, ray[0], ray[1], d, c, rise, **k)

# ------------------------------------------------------------------ cobra (design in decimetres: k = .1)
def cobra():
    br, dk, tan, cr, gr = "#8f744a", "#4f3f2a", "#dcb878", "#f0e0ac", "#8d8474"
    coil = [(0, .95, .55, .42), (.55, .50, -.05, .41), (1.75, .40, -.10, .40), (2.45, .39, -1.10, .39), (1.60, .38, -2.20, .38), (0, .38, -2.55, .38),
            (-1.70, .37, -2.05, .37), (-2.35, .36, -.90, .35), (-1.70, .35, .25, .34), (-.45, .31, .85, .30), (.70, .26, 1.25, .25), (1.55, .17, 1.75, .17), (2.35, .12, 1.55, .09)]
    body = T("coil", coil, br)
    neck = T("neck", [(0, .80, .42, .42), (0, 1.55, .66, .41), (0, 2.45, .50, .38), (0, 3.30, .22, .34), (0, 4.00, .25, .29), (0, 4.38, .52, .27)], br, .12)
    hood = [B("hood", (0, 3.28, .16), (2.25, 2.20, .50), br, .22), B("hood_low", (0, 2.55, .34), (1.30, 2.00, .55), br, .25)]
    head = [B("skull", (0, 4.44, .72), (.88, .62, 1.12), br, .16), B("snout", (0, 4.39, 1.22), (.62, .42, .72), br, .14)]
    core = [body, neck, *hood, *head]
    # pale underside of the raised part, with grey bands
    front_ = [neck, *hood, head[0], head[1]]
    belly = [T("bp", [(0, .75, 1.05, .34), (0, 1.55, 1.10, .34), (0, 2.45, .92, .40), (0, 3.25, .62, .46), (0, 3.90, .58, .32), (0, 4.14, .95, .24)], cr),
             B("chin", (0, 4.08, 1.05), (.62, .34, .80), cr)]
    bel = patches("belly", front_, belly, cr, .012, blend=.05)
    bands = patches("grey", front_, [box(f"g{i}", [0, y, 1.0], [.95, h, 1.2], gr) for i, (y, h) in enumerate(((1.45, .26), (2.02, .24)))], gr, .020, blend=0)
    lines = patches("ventral", front_, [box(f"v{i}", [0, y, 1.05], [.82, .045, 1.25], "#b59a68") for i, y in enumerate((1.12, 1.74, 2.34, 2.66, 2.96, 3.26, 3.54, 3.80))], "#b59a68", .026, blend=0)
    # hood: dark rim and the two dark spots on the front
    rim = patches("edge", hood+[neck], [B("e", (sg*1.12, y, .2), (.55, h, 1.1), dk) for sg in (1, -1) for y, h in ((3.62, 1.05), (2.80, .70))], dk, .030, blend=.02)
    hoodc = patches("hood_pale", hood, [B("h", (sg*.58, 3.20, .5), (.80, 1.70, .9), "#b29460") for sg in (1, -1)], "#b29460", .022, blend=.05)
    dots = patches("dots", hood, [B("d", (sg*.66, 3.42, .5), (.30, .52, .8), dk) for sg in (1, -1)]+[B("d2", (sg*.62, 2.72, .5), (.22, .30, .9), dk) for sg in (1, -1)], dk, .045, blend=0)
    # cross bands along the coil
    cur = curve([list(p) for p in coil], 24); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cur[:, :3], axis=0), axis=1))]
    sp, sp2 = [], []
    for i, u in enumerate(np.arange(1.0, s[-1]-.45, .82)):
        p = np.array([np.interp(u, s, cur[:, j]) for j in range(3)]); q = np.array([np.interp(u+.1, s, cur[:, j]) for j in range(3)]); t = unit(q-p)
        yaw = math.degrees(math.atan2(t[0], t[2]))
        sp.append(box(f"b{i}", list(R(p+A([0, .15, 0]))), [1.05, .95, .20], tan, rotate=[0, yaw, 0]))
        p2 = np.array([np.interp(u+.41, s, cur[:, j]) for j in range(3)])
        sp2.append(box(f"c{i}", list(R(p2+A([0, .25, 0]))), [1.05, .62, .34], dk, rotate=[0, yaw, 0]))
    cb = patches("coil_tan", [body], sp, tan, .014, blend=0)
    cd = patches("coil_dark", [body], sp2, dk, .010, blend=0)
    under = patches("coil_under", [body], [box("u", [0, -.02, -.4], [7, .34, 6], cr)], cr, .020)
    hd = patches("cap", head+[neck], [B("c", (0, 4.78, .65), (.85, .42, 1.15), dk), B("c2", (0, 3.9, -.25), (1.2, 1.9, .8), dk)], "#6a5436", .016, blend=.05)
    H = Hide(head)
    mouth = [groove("mouth", H, side(sg), [(1.50, 4.34), (1.15, 4.27), (.72, 4.30)], .028, "#2a1c10", .025) for sg in (1, -1)]
    nost = [B("nostril", (.14, 4.47, 1.47), (.08, .07, .09), "#24180c", .01, mirror="x")]
    E = []
    for sg in (1, -1):
        P, N = H.hits([look((0, 4.50, .98), 66*sg, 10)(0, 0)]); p, n = P[0], N[0]; n2 = unit(n+A([0, 0, .25]))
        E += [B(f"ring{sg}", p-n*.035, .25, "#c8962e"), B(f"eye{sg}", p+n*.028, .18, "#0e0a08"), B(f"glint{sg}", p+n2*.10+A([0, .045, .02]), .055, "#f6f6f0")]
    tongue = [T("tongue", [(0, 4.28, 1.35, .055), (0, 4.20, 1.68, .05), (0, 3.98, 1.86, .048)], "#8a2f3a"),
              T("fork", [(0, 3.99, 1.855, .048), (.10, 3.76, 1.95, .030)], "#8a2f3a", mirror="x")]
    make("cobra", [("Meat", "meat", meat(core, .10), .6), ("Skin", "skin", [grp("coat", [*core, under, cd, cb, hd, rim, hoodc, bel, bands, lines, dots, *mouth, *nost]), *tongue], .42), ("Eyes", "obsidian", E, .1)],
         ["snake", "king cobra", "hooded snake", "serpent"], "Cobra reared up from its coils with the hood spread: brown with tan and dark cross bands, pale banded throat and belly, two dark hood spots, forked tongue.",
         k=.1, head=((0, 4.66, .75), .76), hollow=("Skin",), setting=("desert", "forest"), ground=True)

# ------------------------------------------------------------------ cockatoo (design in decimetres: k = .1)
def cockatoo():
    w, w2, w3, yl, yp, bk, ft, wood, wd = "#f8f6ee", "#dcd8c6", "#c3beac", "#ffe655", "#f8e688", "#565a60", "#6c7179", "#8a5f3c", "#6c482c"
    core = [B("body", (0, 2.42, -.04), (1.22, 2.05, 1.18), w, rotate=[27, 0, 0]), B("chest", (0, 2.70, .24), (1.10, 1.30, 1.00), w, .25),
            B("rump", (0, 1.75, -.46), (.78, 1.00, .66), w, .30), T("neck", [(0, 3.00, .22, .50), (0, 3.50, .46, .46)], w, .22)]
    head = [B("head", (0, 3.66, .52), (1.04, 1.02, 1.10), w, .16), B("cheek", (0, 3.44, .72), (.84, .66, .72), w, .14)]
    blush = patches("blush", head, [B("b", (sg*.52, 3.42, .66), (.42, .52, .56), yp) for sg in (1, -1)], yp, .010, blend=0)
    skin_ring = patches("orbit", head, [B("o", (sg*.50, 3.80, .82), (.34, .34, .34), "#cfe0e4") for sg in (1, -1)], "#d6e2e4", .016, blend=0)
    E = eyes(head, (0, 3.80, .60), 66, 2, .115, "#15100e", sink=.35)
    crest = []
    # (root, mid, up, tip), front feather first: they rise from the crown and fan back, the tips curling forward and up
    paths = [((0, 4.02, .86), (0, 4.62, 1.00), (0, 5.02, 1.16), (0, 5.10, 1.50)),
             ((0, 4.08, .66), (0, 4.82, .62), (0, 5.36, .68), (0, 5.56, .96)),
             ((0, 4.10, .46), (0, 4.84, .24), (0, 5.36, .14), (0, 5.62, .34)),
             ((0, 4.06, .26), (0, 4.66, -.10), (0, 5.08, -.32), (0, 5.42, -.28)),
             ((0, 3.96, .10), (0, 4.38, -.34), (0, 4.66, -.68), (0, 4.98, -.78))]
    for i, p in enumerate(paths):
        sx = (0, .42, -.42, .26, -.26)[i]
        crest.append(T(f"crest{i}", [(p[0][0], p[0][1]-.1, p[0][2], .23), (p[1][0]+sx*.6, p[1][1], p[1][2], .20), (p[2][0]+sx, p[2][1], p[2][2], .14), (p[3][0]+sx*1.3, p[3][1], p[3][2], .050)], yl, .02))
    crest += [T("fore", [(0, 3.95, .80, .28), (0, 4.24, .72, .18), (0, 4.46, .76, .06)], w, .10), T("fore2", [(0, 3.98, .52, .30), (0, 4.30, .30, .18), (0, 4.46, .14, .06)], w, .12)]
    crest.append(T("crest_base", [(0, 3.98, .92, .22), (0, 4.34, .56, .27), (0, 4.20, .10, .15)], yl, .06))
    beak = [T("beak", [(0, 3.66, .94, .30), (0, 3.62, 1.26, .255), (0, 3.34, 1.45, .15), (0, 3.04, 1.34, .035)], bk, .02),
            T("lower", [(0, 3.28, .88, .24), (0, 3.12, 1.10, .17), (0, 3.10, 1.22, .07)], "#44474d", .03),
            B("cere", (0, 3.74, 1.05), (.52, .34, .34), "#6c7076", .05), B("nostril", (.12, 3.82, 1.20), (.08, .07, .07), "#2e3034", .008, mirror="x")]
    wings = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; X_ = lambda x, y, z: (sg*x, y, z)
        wings += [F(n+"_shoulder", X_(.50, 3.18, .26), X_(.74, 1.90, -.32), .96, .28, "#eae7da", nrm=(sg, .1, .25), long=1.05),
                  F(n+"_cov", X_(.56, 2.70, -.08), X_(.68, 1.54, -.70), .66, .20, w2, nrm=(sg, 0, .1)),
                  F(n+"_sec", X_(.50, 2.20, -.22), X_(.46, 1.10, -.94), .46, .15, w, nrm=(sg, .1, -.15)),
                  F(n+"_pri", X_(.45, 2.05, -.50), X_(.20, .66, -1.20), .34, .13, w2, nrm=(sg, .1, -.3)),
                  F(n+"_pri2", X_(.38, 1.95, -.60), X_(.10, .84, -1.30), .26, .12, w3, nrm=(sg*.7, .2, -.7))]
    tail = [F("tail_c", (0, 1.70, -.62), (0, .20, -1.20), .58, .15, w, nrm=(0, .35, -1)), F("tail_s", (.18, 1.66, -.60), (.34, .34, -1.10), .40, .13, w2, nrm=(.2, .35, -1), mirror="x"),
            F("tail_under", (0, 1.60, -.50), (0, .30, -1.04), .52, .13, yp, nrm=(0, .35, -1))]
    thighs = [T("thigh", [(.34, 2.00, .00, .28), (.38, 1.56, .14, .17)], w, .14, mirror="x")]
    toes = []
    by, bz, br = 1.24, .16, .21   # the perch
    for sg in (1, -1):
        x = sg*.40
        toes += [T(f"leg{sg}", [(sg*.38, 1.66, .10, .14), (x, by+br+.06, .16, .13)], ft, .02)]
        for j, (dx, fz) in enumerate(((-.13, 1), (.14, 1), (-.11, -1), (.13, -1))):
            toes.append(T(f"toe{sg}{j}", [(x, by+br+.10, bz, .105), (x+dx*.8, by+br+.04, bz+fz*.17, .095), (x+dx, by+.06, bz+fz*(br+.06), .075), (x+dx, by-.14, bz+fz*(br-.01), .035)], ft, .015))
    perch = [T("branch", [(-1.55, by-.03, bz+.02, .20), (-.4, by, bz, .22), (.6, by+.01, bz, .21), (1.55, by+.06, bz-.02, .18)], wood),
             T("trunk", [(0, by-.08, bz, .21), (.04, .65, bz-.04, .19), (0, .10, bz, .26)], wood, .08),
             cyl("foot", [0, .09, bz], .92, .18, wd, round=.4), T("stub", [(-.9, by, bz, .09), (-1.14, by+.36, bz+.10, .07)], wood, .04),
             cyl("cut_r", [1.56, by+.06, bz-.02], .15, .05, "#c9a273", axis="x", round=.3), cyl("cut_l", [-1.56, by-.03, bz+.02], .17, .05, "#c9a273", axis="x", round=.3)]
    make("cockatoo", [("Meat", "poultry", meat(core, .08), .6), ("Feather", "feather", [grp("coat", [*core, *head, blush, skin_ring, *thighs, *crest, *wings, *tail])], .75),
                      ("Horn", "horn", [*beak, *toes], .4), ("Wood", "wood", perch, .85), ("Eyes", "obsidian", E, .1)],
         ["parrot", "white parrot", "sulphur crested cockatoo"], "White cockatoo perched on a branch stand: yellow crest fanned up from the crown, hooked dark grey beak, folded wings, long tail tinged yellow below.",
         k=.081, head=((0, 4.04, .52), 1.0), hollow=("Feather",), setting=("forest", "home"), ground=True)

# ------------------------------------------------------------------ condor (design in decimetres: k = .1)
def condor():
    bk, bk2, bk3, gy, wh, pk, pkd, iv, leg, claw = "#343137", "#55515a", "#767076", "#978d84", "#efe9da", "#ee9c86", "#c87464", "#e0cc9a", "#c2a89c", "#2a2420"
    core = [B("body", (0, 5.9, -.35), (4.0, 4.3, 6.8), bk, rotate=[-40, 0, 0]), B("chest", (0, 6.9, 1.05), (3.5, 4.0, 3.2), bk, 1.0),
            B("back", (0, 7.4, -.1), (3.3, 2.6, 3.8), bk, 1.0), B("belly", (0, 5.0, -.4), (3.0, 2.6, 3.6), bk, .9)]
    neck = [T("neck", [(0, 8.1, 1.45, 1.00), (0, 9.0, 2.20, .68), (0, 9.6, 2.60, .62), (0, 10.15, 2.95, .66)], pk, .25)]
    head = [B("skull", (0, 10.34, 3.20), (1.68, 1.62, 1.95), pk, .3), B("face", (0, 10.08, 3.80), (1.05, 1.05, 1.15), pk, .25),
            T("wattle", [(0, 9.55, 3.20, .34), (0, 9.15, 2.75, .46), (0, 8.55, 2.35, .24)], pk, .25), B("crown", (0, 10.85, 3.55), (.45, .50, 1.00), pkd, .2)]
    beak = [T("beak", [(0, 10.10, 4.05, .48), (0, 10.04, 4.65, .40), (0, 9.70, 5.07, .24), (0, 9.26, 4.97, .06)], iv, .05),
            T("lower", [(0, 9.65, 3.95, .32), (0, 9.46, 4.50, .20), (0, 9.44, 4.73, .09)], "#c9b07c", .05),
            B("nostril", (.34, 10.22, 4.40), (.16, .14, .36), "#5a4432", .02, mirror="x")]
    H = Hide(head)
    mouth = [groove("mouth", H, side(sg), [(4.20, 9.72), (3.80, 9.74), (3.40, 9.94)], .06, "#7c3a30", .06) for sg in (1, -1)]
    E = []
    for sg in (1, -1):
        P, N = H.hits([look((0, 10.45, 3.45), 70*sg, 6)(0, 0)]); p, n = P[0], N[0]; n2 = unit(n+A([0, 0, .3]))
        E += [B(f"rim{sg}", p-n*.07, .50, "#6e3226"), B(f"eye{sg}", p+n*.04, .36, "#c9a23c"), B(f"pupil{sg}", p+n*.17, .18, "#140c08"), B(f"glint{sg}", p+n2*.26+A([0, .08, .02]), .09, "#f6f6f0")]
    ruff = []
    for i in range(14):
        a = 2*math.pi*i/14+.22; s, c = math.sin(a), math.cos(a)
        y0, z0 = 8.55-c*.35, 1.75+c*.15
        ruff.append(T(f"ruff{i}", [(s*.70, y0+.25, z0+c*.70, .46), (s*1.65, y0+.10-.15*(i % 2), z0+c*1.55-.15, .34), (s*2.35, y0-.40-.30*(i % 2), z0+c*2.05-.45, .06)], bk2 if i % 2 else bk, .12))
    ruff.append(B("collar", (0, 8.25, 1.6), (2.5, 1.6, 2.2), bk2, .5))
    wings = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P_ = lambda x, y, z: (sg*x, y, z); o = (sg, .15, .05)
        wings += [F(n+"_shoulder", P_(1.62, 8.3, .9), P_(2.18, 5.9, -1.5), 2.7, .85, bk2, nrm=o, long=1.12),
                  F(n+"_cov", P_(1.85, 7.3, -.3), P_(2.05, 4.9, -2.9), 2.2, .50, gy, nrm=o),
                  F(n+"_band", P_(1.85, 6.5, -.9), P_(1.95, 4.25, -3.3), 1.75, .42, wh, nrm=o),
                  F(n+"_cov2", P_(2.02, 7.2, -.55), P_(2.22, 5.5, -2.5), 1.7, .34, bk3, nrm=o)]
        for i, (a, b, wd_) in enumerate((((1.75, 5.9, -1.3), (1.62, 2.9, -4.5), 1.05), ((1.70, 6.4, -1.8), (1.35, 3.0, -5.3), .95), ((1.55, 6.7, -2.2), (1.00, 3.35, -5.9), .80), ((1.95, 5.6, -1.0), (1.90, 3.2, -3.6), .95))):
            wings.append(F(f"{n}_pri{i}", P_(*a), P_(*b), wd_, .30, (bk, bk2, bk, bk2)[i], nrm=o))
        for i in range(3):   # long covert tips over the pale band
            wings.append(F(f"{n}_tip{i}", P_(2.20, 6.3-.55*i, -1.1-.65*i), P_(2.05, 5.2-.55*i, -2.2-.75*i), .62, .26, gy if i != 1 else bk3, nrm=o))
    tail = [F("tail", (0, 4.9, -2.2), (0, 2.4, -4.7), 1.7, .45, bk, nrm=(0, 1, -.9)), F("tail_s", (.55, 4.9, -2.2), (1.05, 2.6, -4.3), 1.1, .38, bk2, nrm=(.2, 1, -.9), mirror="x")]
    thighs, legs, claws = [], [], []
    for sg, dz in ((1, .45), (-1, -.35)):
        x = sg*1.05; n = "r" if sg > 0 else "l"; z = .25+dz
        thighs += [T(n+"_thigh", [(sg*1.0, 5.2, -.2, 1.10), (x, 3.85, z-.15, .72), (x, 2.95, z-.25, .38)], bk, .5)]
        legs += [T(n+"_tarsus", [(x, 3.15, z-.25, .34), (x, 1.75, z-.05, .27), (x, .40, z+.30, .31)], leg)]
        for i, (tx, tz) in enumerate(((-.85, 1.25), (.0, 1.75), (.85, 1.25), (-.15, -.95))):
            legs.append(T(f"{n}_toe{i}", [(x, .40, z+.30, .28), (x+tx*.55, .36, z+.30+tz*.55, .23), (x+tx, .22, z+.30+tz, .18)], leg, .08))
            claws.append(T(f"{n}_claw{i}", [(x+tx*.95, .28, z+.30+tz*.95, .15), (x+tx*1.18, .24, z+.30+tz*1.18, .10), (x+tx*1.30, .05, z+.30+tz*1.30, .045)], claw))
    make("condor", [("Meat", "poultry", meat(core, .3), .6), ("Feather", "feather", [grp("coat", [*core, *thighs, *ruff, *wings, *tail])], .75),
                    ("Skin", "skin", [grp("bare", [*neck, *head, *mouth]), *legs], .55), ("Horn", "horn", [*beak, *claws], .4), ("Eyes", "obsidian", E, .1)],
         ["vulture", "california condor", "buzzard", "scavenger bird"], "Condor standing hunched: black body with a fluffy black ruff, bare pink head and throat pouch, hooked ivory beak, folded wings with a pale bar, long tail, pale legs.",
         k=.1, head=((0, 10.85, 3.20), 1.5), hollow=("Feather",), setting=("desert", "mountain"), ground=True)

# ------------------------------------------------------------------ pheasant (design in decimetres: k = .1)
def pheasant():
    cop, mar, gold, dk, tan, tan2, wh, red, grn, blu, leg = "#a9461f", "#7d2b2c", "#d8912f", "#2c1a12", "#b59a6c", "#9a8660", "#f4f2ea", "#d42a1e", "#17705c", "#1d3566", "#a89a84"
    core = [B("body", (0, 2.98, -.15), (1.95, 2.10, 3.30), cop, rotate=[-22, 0, 0]), B("chest", (0, 3.20, .72), (1.75, 2.00, 1.70), cop, .45), B("rump", (0, 2.90, -1.35), (1.30, 1.25, 1.90), cop, .5)]
    neck = [T("neck", [(0, 3.45, .95, .72), (0, 4.30, 1.42, .44), (0, 4.95, 1.62, .34), (0, 5.25, 1.78, .34)], cop, .25)]
    head = [B("head", (0, 5.30, 1.88), (.82, .80, .98), blu, .14)]
    breast = patches("breast", core+neck, [B("m", (0, 3.45, 1.45), (2.4, 2.3, 1.5), mar)], mar, .012, blend=.05)
    flank = patches("flank", core, [B("f", (sg*1.0, 2.80, .10), (1.2, 1.35, 2.1), gold, rotate=[-22, 0, 0]) for sg in (1, -1)], gold, .022, blend=0)
    mantle = patches("mantle", core, [B("m", (0, 3.95, -.30), (1.7, 1.3, 2.5), "#a2451f", rotate=[-22, 0, 0])], "#a2451f", .030, blend=.04)
    rumpc = patches("rumpc", core, [B("r", (0, 3.35, -1.95), (1.5, 1.1, 1.5), "#8a8052")], "#8a8052", .040, blend=0)
    H = Hide(core+neck)
    spots = []
    for sg in (1, -1):
        for i, (z, y) in enumerate(((.95, 3.00), (.55, 3.22), (.62, 2.68), (.20, 2.95), (.28, 2.40), (-.15, 2.65), (.92, 2.55), (-.15, 2.22), (-.55, 2.40), (.60, 2.20))):
            spots.append(spot(f"sp{sg}{i}", H, side(sg), (z, y), (.19, .27), dk, .040, turn=-35*sg))
        for i, (z, y) in enumerate(((.55, 4.02), (.20, 3.92), (-.15, 3.80), (.35, 3.72), (-.02, 3.55), (-.50, 3.65), (.78, 3.80))):
            spots.append(spot(f"wsp{sg}{i}", H, side(sg), (z, y), (.19, .19), "#ecd7ab", .044))
    nk = [neck[0], head[0]]
    green = patches("green", nk, [box("g", [0, 4.95, 1.6], [2, 1.15, 2], grn)], grn, .022)
    nblue = patches("blue", nk, [box("b", [0, 4.62, 1.5], [2, .55, 2], blu), box("b2", [0, 5.75, 1.9], [2, .55, 2], blu)], blu, .030)
    ringw = patches("collar", neck, [box("c", [0, 4.22, 1.4], [2, .27, 2], wh, rotate=[12, 0, 0])], wh, .040)
    face_ = patches("face", head, [B("r", (sg*.42, 5.33, 2.05), (.52, .66, .74), red) for sg in (1, -1)]+[B("r2", (sg*.36, 5.12, 2.0), (.3, .42, .34), red) for sg in (1, -1)], red, .050, blend=.03)
    ear = [F("ear", (.25, 5.58, 1.70), (.38, 5.72, 1.34), .22, .14, grn, nrm=(1, .4, 0), mirror="x")]
    E = []
    Hh = Hide(head)
    for sg in (1, -1):
        P, N = Hh.hits([look((0, 5.38, 2.05), 68*sg, 6)(0, 0)]); p, n = P[0], N[0]; n2 = unit(n+A([0, 0, .25]))
        E += [B(f"ring{sg}", p+n*.012, .22, "#f0d25a"), B(f"eye{sg}", p+n*.080, .135, "#120c08"), B(f"glint{sg}", p+n2*.135+A([0, .03, .01]), .04, "#f6f6f0")]
    beak = [T("beak", [(0, 5.27, 2.25, .20), (0, 5.22, 2.60, .13), (0, 5.02, 2.80, .045)], "#e8dcbc", .03), T("lower", [(0, 5.10, 2.22, .14), (0, 5.02, 2.55, .06)], "#cdbd98", .02),
            B("nostril", (.11, 5.30, 2.46), (.06, .05, .11), "#5a4a30", .008, mirror="x")]
    wings = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P_ = lambda x, y, z: (sg*x, y, z); o = (sg, .12, 0)
        wings += [F(n+"_cov", P_(.86, 3.34, .22), P_(.98, 2.80, -1.15), .72, .26, tan, nrm=o), F(n+"_sec", P_(.86, 3.18, -.20), P_(.80, 2.62, -1.72), .66, .22, tan2, nrm=o),
                  F(n+"_pri", P_(.74, 3.12, -.55), P_(.44, 2.66, -2.25), .46, .20, "#7c6a4c", nrm=o), F(n+"_shoulder", P_(.76, 3.74, .36), P_(.88, 3.26, -.62), .66, .20, "#9c4a24", nrm=o)]
    # long barred tail: a central pair of long feathers and shorter ones beside it
    tc = [T("tail", [(0, 3.00, -1.70, .46), (0, 2.66, -3.10, .27), (0, 2.34, -4.70, .17), (0, 2.12, -6.10, .085)], "#a9743c", .15),
          T("tail2", [(.22, 2.95, -1.70, .34), (.36, 2.50, -3.00, .18), (.46, 2.02, -4.35, .08)], "#96602e", .05, mirror="x"),
          F("tail_top", (0, 3.25, -1.40), (0, 2.70, -3.30), .80, .35, "#a9743c", nrm=Y)]
    bars = patches("bars", tc, [box(f"bar{i}", [0, 2.6, z], [2, 1.8, .13], dk) for i, z in enumerate(np.arange(-2.7, -6.0, -.40))], dk, .016, blend=0)
    tail_fur = [F("cover", (sg*.30, 3.35, -1.15), (sg*.34, 2.75, -2.75), .55, .24, cop, nrm=(sg*.4, 1, 0)) for sg in (1, -1)]
    legs = []
    for sg, dz in ((1, .30), (-1, -.20)):
        x = sg*.45; z = .05+dz; n = "r" if sg > 0 else "l"
        legs += [T(n+"_tarsus", [(x, 1.85, z-.10, .16), (x, 1.05, z-.14, .13), (x, .16, z+.06, .14)], leg)]
        for i, (tx, tz) in enumerate(((-.48, .62), (0, .88), (.48, .62), (-.08, -.46))):
            legs.append(T(f"{n}_toe{i}", [(x, .16, z+.06, .125), (x+tx*.6, .13, z+.06+tz*.6, .105), (x+tx, .08, z+.06+tz, .065), (x+tx*1.15, .035, z+.06+tz*1.15, .035)], leg, .03))
        legs.append(T(n+"_spur", [(x, .66, z-.14, .07), (x, .72, z-.40, .035)], "#8c7c66", .02))
    thigh = [T("thigh", [(.38, 2.55, .00, .40), (.45, 1.90, -.02, .23), (.45, 1.55, -.06, .16)], "#a4531f", .2, mirror="x")]
    make("pheasant", [("Meat", "poultry", meat(core, .14), .6), ("Feather", "feather", [grp("coat", [*core, *neck, *head, breast, flank, mantle, rumpc, *spots, green, nblue, ringw, face_, *ear, *thigh, *wings, *tail_fur, *tc, bars])], .6),
                      ("Skin", "skin", legs, .55), ("Horn", "horn", beak, .4), ("Eyes", "obsidian", E, .1)],
         ["ring necked pheasant", "game bird"], "Cock pheasant standing: dark green head with red face patches, white neck ring, maroon breast, gold flanks with dark spots, folded tan wings and a very long barred tail.",
         k=.1, head=((0, 5.66, 1.88), .78), hollow=("Feather",), setting=("forest", "farm"), ground=True)

ALL = [cobra, cockatoo, condor, pheasant]
if __name__ == "__main__":
    import ev2_b34c
    for f in ALL+ev2_b34c.ALL:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
