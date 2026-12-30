"""ev2 batch b35: eleven animals. python tools/designs/ev2_b35.py [id ...]  (writes candidates/c01.json)"""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from ev2_b03 import *

def slab(n, y0, y1, z0, z1, c, x=4, **k): return box(n, [0, (y0+y1)/2, (z0+z1)/2], [x, y1-y0, z1-z0], c, **k)
def cut(n, kids, **k): return grp(n, kids, **k)
def spike(n, a, b, w, c, cone=.92, **k):
    "pointed four-sided spike from a to b, w wide at the root"
    a, b = A(a), A(b); y = unit(b-a); x = unit(np.cross(y, (0, 0, 1) if abs(y[2]) < .9 else (1, 0, 0))); M = np.column_stack([x, y, np.cross(x, y)])
    return box(n, R((a+b)/2), R([w, np.linalg.norm(b-a), w]), c, cone=cone, rotate=euler(M), **k)

# ------------------------------------------------------------------ puffin (dm)
def puffin():
    bk, wh, gw, og, og2, slate, yl, red = "#232126", "#f7f5ef", "#e2e3e2", "#f2741c", "#d9531a", "#5b6676", "#f0c23a", "#e2421f"
    body = [B("body", (0, 1.30, -.04), (1.28, 1.30, 2.05), bk, rotate=[-36, 0, 0]), B("chest", (0, 1.52, .22), (1.14, 1.22, 1.02), bk, .25),
            T("neck", [(0, 1.70, .26, .52), (0, 2.30, .42, .40)], bk, .16), T("rear", [(0, 1.00, -.55, .42), (0, .80, -1.05, .19), (0, .72, -1.36, .07)], bk, .14)]
    head = [B("head", (0, 2.42, .48), (.98, .94, 1.08), bk, .14)]
    core = body+head
    belly = patches("belly", body, [B("b", (0, 1.04, .46), (1.55, 1.62, 1.36), wh, rotate=[-30, 0, 0]), B("b2", (0, .80, -.35), (1.2, .55, 1.3), wh, .2, rotate=[-18, 0, 0])], wh, .014, blend=0)
    face = patches("face", head, [B("f", (.50, 2.44, .64), (.70, .70, .98), gw, rotate=[-12, 0, 0], mirror="x")], gw, .014, blend=0)
    bill_ = [cut("bill", [B("e", (0, 2.31, .93), (.44, 1.24, 2.02), og), slab("keep", 1.4, 3.3, .90, 1.82, og, mode="intersect", round=.02),
                          box("top", [0, 1.63, .84], [4, 2, 4], og, rotate=[30, 0, 0], mode="intersect", round=.04), box("bot", [0, 2.97, 1.06], [4, 2, 4], og, rotate=[-16, 0, 0], mode="intersect", round=.04)])]
    tips = patches("tip", bill_, [slab("t", 1.5, 3.2, 1.34, 2.2, red)], red, .006, blend=0)
    base = patches("base", bill_, [slab("s", 1.5, 3.2, .80, 1.10, slate)], slate, .010, blend=0)
    lines = patches("lines", bill_, [slab("l1", 1.5, 3.2, 1.10, 1.17, yl), slab("l2", 1.5, 3.2, 1.34, 1.40, yl), slab("gape", 2.215, 2.255, 1.10, 1.8, "#8a2a12")], yl, .015, blend=0)
    H = Hide(head)
    E = []
    for sg in (1, -1):
        P, N = H.hits([look((0, 2.48, .62), 66*sg, 10)(0, 0)]); p, n = P[0], N[0]
        E += [B(f"ring{sg}", p-n*.040, .18, "#d8402a"), B(f"eye{sg}", p+n*.002, .125, "#171012"), B(f"glint{sg}", p+n*.055+A([0, .03, .01]), .040, "#f6f6f0")]
    marks = [T("brow", [(.445, 2.62, .76, .022), (.475, 2.64, .62, .030), (.485, 2.56, .46, .012)], "#3a3a42", .006, mirror="x"),
             T("stripe", [(.485, 2.46, .60, .022), (.470, 2.42, .30, .016), (.41, 2.40, .14, .010)], "#3a3a42", .006, mirror="x")]
    wings = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P = lambda x, y, z: (sg*x, y, z)
        wings += [F(n+"_wing", P(.55, 1.90, .12), P(.55, 1.12, -.78), .80, .24, bk, nrm=(sg, .25, 0), long=1.15),
                  F(n+"_wing2", P(.54, 1.55, -.30), P(.30, .94, -1.34), .46, .17, "#35323a", nrm=(sg, .3, -.1)),
                  F(n+"_wtip", P(.36, 1.20, -.80), P(.07, .90, -1.66), .24, .12, bk, nrm=(sg*.8, .4, -.2))]
    tail = [F("tail", (0, .92, -.95), (0, .60, -1.62), .50, .14, bk, nrm=(0, 1, -.45))]
    feet = []
    for sg, dz in ((1, .12), (-1, -.10)):
        x = sg*.36; z = .08+dz
        feet += [T(f"leg{sg}", [(sg*.33, .86, z-.10, .13), (x, .42, z-.06, .095), (x+sg*.01, .10, z+.02, .095)], og, .02),
                 B(f"web{sg}", (x+sg*.02, .060, z+.30), (.50, .085, .58), og2, .03)]
        for j, dx in enumerate((-.24, 0, .25)):
            feet += [T(f"toe{sg}{j}", [(x, .10, z, .085), (x+sg*.02+dx, .065, z+.60-abs(dx)*.4, .062)], og, .03)]
    feet += [cyl("flat", [0, -.5, .1], 1.5, 1.0, og, mode="sub")]
    make("puffin", [("Meat", "poultry", meat(core, .08), .6), ("Feather", "feather", [grp("coat", [*core, belly, face, *wings, *tail, *marks])], .7),
                    ("Horn", "horn", [grp("beak", [*bill_, base, tips, lines]), grp("feet", feet)], .4), ("Eyes", "obsidian", E, .1)],
         ["atlantic puffin", "sea parrot"], "Atlantic puffin standing: black back and crown, white belly and face, deep triangular orange, grey and yellow bill, orange webbed feet.",
         k=.094, head=((0, 2.62, .5), .98), hollow=("Feather",), setting=("harbour",), ground=True)

# ------------------------------------------------------------------ quail (dm)
def quail():
    br, br2, blue, cr, dk, wh, leg, rust = "#8a6c4c", "#64492f", "#7f8ca3", "#dcc595", "#241c18", "#f4f0e4", "#8c7a68", "#7a3f20"
    body = [B("body", (0, 1.02, -.10), (1.18, 1.14, 1.72), br, rotate=[-22, 0, 0]), B("chest", (0, 1.18, .30), (1.06, 1.08, .98), br, .22),
            T("neck", [(0, 1.38, .42, .42), (0, 1.90, .66, .27)], br, .14), T("rear", [(0, .95, -.70, .34), (0, .78, -1.12, .15)], br, .15)]
    head = [B("head", (0, 1.99, .72), (.64, .62, .74), br, .10)]
    core = body+head
    breast = patches("breast", body, [B("b", (0, 1.30, .66), (1.5, 1.16, 1.0), blue, rotate=[-18, 0, 0])], blue, .012, blend=0)
    belly = patches("belly", body, [B("u", (0, .58, .28), (1.5, .84, 1.6), cr, rotate=[-16, 0, 0])], cr, .020, blend=0)
    scal = patches("scallop", body, [B(f"s{i}", (0, .86-.155*i, .25), (1.6, .040, 2.0), br2, rotate=[14, 0, 0]) for i in range(4)], br2, .027, blend=0)
    back = patches("back", body, [B("u", (0, 1.72, -.35), (1.0, .75, 1.7), br2, rotate=[-22, 0, 0])], br2, .016, blend=0)
    mask = patches("mask", head, [B("m", (0, 1.93, 1.02), (.90, .56, .66), dk)], dk, .010, blend=0)
    cap = patches("cap", head, [B("c", (0, 2.34, .66), (.72, .34, .86), rust)], rust, .016, blend=0)
    H = Hide(core)
    white = []
    for sg in (1, -1):
        v = side(sg)
        white += [mark(f"brow{sg}", H, v, [(1.00, 2.10), (.80, 2.18), (.56, 2.16), (.44, 2.08)], [.012, .040, .040, .012], wh, .022),
                  mark(f"chin{sg}", H, v, [(.64, 2.00), (.60, 1.84), (.72, 1.73), (.90, 1.70), (1.02, 1.74)], [.020, .042, .046, .042, .022], wh, .028)]
    E = eyes(head, (0, 2.02, .80), 68, 4, .065, "#1a1310", sink=.3)
    E += [B("eyering", E[0]["at"] and tuple(np.array(E[0]["at"])-np.array([.022, 0, .006])), .16, "#4a3a30", mirror="x")]
    beak = [T("beak", [(0, 1.98, 1.04, .115), (0, 1.95, 1.22, .060), (0, 1.89, 1.31, .018)], "#3a3432", .02), T("lower", [(0, 1.89, 1.03, .070), (0, 1.88, 1.20, .022)], "#4a423e", .01)]
    plume = [T("plume", [(0, 2.24, .80, .045), (0, 2.55, .84, .050), (0, 2.66, 1.02, .085), (0, 2.55, 1.18, .085), (0, 2.45, 1.19, .040)], "#2c1c16", .02)]
    wings, streak = [], []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P = lambda x, y, z: (sg*x, y, z)
        wings += [F(n+"_wing", P(.51, 1.36, .14), P(.46, 1.00, -.80), .66, .22, "#7a5c3e", nrm=(sg, .3, 0), long=1.15),
                  F(n+"_wing2", P(.44, 1.16, -.45), P(.14, .80, -1.28), .36, .15, br2, nrm=(sg, .4, -.1))]
        for i, (y, z) in enumerate(((1.40, -.02), (1.28, -.28), (1.20, .00), (1.08, -.30), (1.12, -.56), (.93, -.02), (.90, -.56))):
            streak.append(F(f"{n}_st{i}", P(.615-.03*abs(z), y+.03, z+.13), P(.615-.11*abs(z), y-.075, z-.14), .060, .065, "#e8dcc0", nrm=(sg, .2, 0)))
    tail = [F("tail", (0, .95, -.85), (0, .66, -1.62), .46, .15, "#6c6258", nrm=(0, 1, -.4))]
    feet = []
    for sg, dz in ((1, .14), (-1, -.14)):
        x = sg*.27
        feet += [T(f"leg{sg}", [(sg*.26, .64, -.05+dz*.4, .12), (x, .34, -.12+dz, .068), (x, .07, .02+dz, .065)], leg, .03)]
        for j, (dx, fz) in enumerate(((-.20, .34), (0, .44), (.22, .34), (-.02, -.24))):
            feet.append(T(f"toe{sg}{j}", [(x, .085, .02+dz, .062), (x+dx, .045, .02+dz+fz, .036)], leg, .02))
    make("quail", [("Meat", "poultry", meat(core, .07), .6), ("Feather", "feather", [grp("coat", [*core, breast, belly, scal, back, mask, cap, *white, *wings, *streak, *tail, *plume])], .75),
                   ("Horn", "horn", [*beak, *feet], .4), ("Eyes", "obsidian", E, .1)],
         ["california quail", "partridge", "game bird"], "California quail standing: round body, curled black topknot, black face edged in white, blue-grey breast, scalloped cream belly, streaked brown flanks.",
         k=.078, head=((0, 2.17, .72), .64), hollow=("Feather",), setting=("forest", "farm"), ground=True)

# ------------------------------------------------------------------ toucan (dm)
def toucan():
    bk, bk2, cr, og, yl, red, blue, wood, wd = "#1d1c22", "#2c2b36", "#fbefb4", "#f58a1c", "#fcd22c", "#d92e1c", "#4a86b4", "#8a5f3c", "#66472e"
    body = [B("body", (0, 3.02, -.12), (1.48, 2.40, 1.50), bk, rotate=[30, 0, 0]), B("chest", (0, 3.38, .20), (1.30, 1.45, 1.20), bk, .25),
            B("belly", (0, 2.50, -.25), (1.20, 1.30, 1.15), bk, .25), T("neck", [(0, 3.60, .25, .60), (0, 4.25, .46, .52)], bk, .2)]
    head = [B("head", (0, 4.42, .50), (1.14, 1.10, 1.22), bk, .16)]
    core = body+head
    bib = patches("bib", core, [B("b", (0, 3.90, 1.02), (1.36, 1.46, 1.30), cr, rotate=[18, 0, 0]), B("cheek", (0, 4.28, .98), (1.30, .80, .90), cr)], cr, .016, blend=0)
    skin_ = patches("orbit", head, [B("o", (sg*.55, 4.58, .80), (.44, .46, .50), og) for sg in (1, -1)], og, .026, blend=0)
    bill = [B("base", (0, 4.43, 1.35), (.50, .86, 1.10), og), B("mid", (0, 4.46, 1.88), (.44, .80, 1.45), og, .14),
            B("end", (0, 4.30, 2.42), (.36, .66, 1.00), og, .14, rotate=[18, 0, 0]), B("point", (0, 4.02, 2.74), (.22, .50, .42), og, .10, rotate=[30, 0, 0])]
    ytop = patches("yellow", bill, [B("y", (0, 4.90, 1.70), (1.0, .80, 2.30), yl, rotate=[5, 0, 0])], yl, .008, blend=0)
    under = patches("under", bill, [B("u", (0, 3.96, 1.85), (1.0, .52, 2.4), "#ee5a18", rotate=[6, 0, 0])], "#ee5a18", .012, blend=0)
    tipred = patches("tipred", bill, [B("t", (0, 3.98, 2.90), (1.0, 1.0, .72), red)], red, .016, blend=0)
    tipblk = patches("tipblk", bill, [B("k", (0, 4.38, 2.74), (1.0, .46, .66), "#35303a", rotate=[34, 0, 0])], "#35303a", .022, blend=0)
    basel = patches("baseline", bill, [slab("s", 3.5, 5.4, .80, 1.20, bk)], bk, .020, blend=0)
    gape = patches("gape", bill, [B("g", (0, 4.25, 1.75), (1.0, .055, 2.0), "#7a2a10", rotate=[6, 0, 0])], "#7a2a10", .026, blend=0)
    H = Hide(head)
    E = []
    for sg in (1, -1):
        P, N = H.hits([look((0, 4.58, .72), 72*sg, 6)(0, 0)]); p, n = P[0], N[0]; q = p+n*.02
        E += [B(f"ring{sg}", q-n*.055, .27, blue), B(f"eye{sg}", q+n*.01, .19, "#100c0c"), B(f"glint{sg}", q+n*.095+A([0, .045, .02]), .055, "#f6f6f0")]
    wings = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P = lambda x, y, z: (sg*x, y, z)
        wings += [F(n+"_wing", P(.56, 3.90, .10), P(.72, 2.66, -.42), 1.05, .34, bk2, nrm=(sg, .1, .2), long=1.12),
                  F(n+"_sec", P(.62, 3.20, -.34), P(.48, 1.92, -.92), .66, .24, bk, nrm=(sg, .1, -.2)),
                  F(n+"_pri", P(.52, 2.70, -.60), P(.16, 1.38, -1.28), .40, .18, "#34323e", nrm=(sg, .2, -.5))]
    tail = [F("tail", (0, 2.30, -.62), (0, .36, -1.36), .82, .22, bk, nrm=(0, .35, -1), long=1.06), F("tail_s", (.18, 2.20, -.60), (.28, .55, -1.24), .40, .16, bk2, nrm=(.1, .35, -1), mirror="x")]
    vent = [F("vent", (0, 2.55, -.50), (0, 1.66, -.80), .82, .34, red, nrm=(0, .35, -1))]
    by, bz, br = 1.80, .08, .20
    feet, thigh = [], [T("thigh", [(.34, 2.60, -.05, .30), (.40, 2.16, .10, .17)], bk, .14, mirror="x")]
    for sg in (1, -1):
        x = sg*.44
        feet += [T(f"leg{sg}", [(sg*.40, 2.26, .08, .13), (x, by+br+.08, bz, .14)], blue, .02)]
        for j, (dx, fz) in enumerate(((-.14, 1), (.15, 1), (-.12, -1), (.15, -1))):
            feet.append(T(f"toe{sg}{j}", [(x, by+br+.09, bz, .12), (x+dx*.8, by+br+.04, bz+fz*.18, .11), (x+dx, by+.06, bz+fz*(br+.07), .085), (x+dx, by-.13, bz+fz*br, .04)], blue, .02))
    perch = [T("branch", [(-1.70, by-.08, bz+.04, .18), (-.5, by, bz, .21), (.6, by+.02, bz, .20), (1.70, by+.14, bz-.04, .17)], wood),
             T("trunk", [(0, by-.06, bz, .20), (.06, .95, bz+.16, .18), (-.02, .12, bz+.20, .25)], wood, .08),
             cyl("foot", [0, .09, bz+.18], .72, .18, wd, round=.4),
             cyl("cut_r", [1.71, by+.14, bz-.04], .14, .05, "#c9a273", axis="x", round=.3), cyl("cut_l", [-1.71, by-.08, bz+.04], .15, .05, "#c9a273", axis="x", round=.3)]
    make("toucan", [("Meat", "poultry", meat(core, .09), .6), ("Feather", "feather", [grp("coat", [*core, bib, skin_, *thigh, *wings, *tail, *vent])], .7),
                    ("Horn", "horn", [grp("beak", [*bill, ytop, under, tipred, tipblk, basel, gape]), grp("feet", feet)], .35), ("Wood", "wood", perch, .85), ("Eyes", "obsidian", E, .1)],
         ["toco toucan", "tropical bird"], "Toco toucan on a branch: black body, cream throat and chest, very large orange and yellow beak with a red and black tip, blue eye ring and feet, red under the tail.",
         k=.094, head=((0, 4.70, .50), 1.12), hollow=("Feather",), setting=("forest",), ground=True)

# ------------------------------------------------------------------ woodpecker (dm)
def woodpecker():
    bk, wh, cr, red, horn, wood, wd, pale = "#201e22", "#f6f4ec", "#efe6c8", "#d9281e", "#5c5e66", "#8c6a48", "#5e4632", "#c7a474"
    body = [B("body", (0, 1.76, -.02), (.90, 1.70, .90), cr, rotate=[34, 0, 0]), B("chest", (0, 1.98, .20), (.84, .96, .80), cr, .18),
            T("neck", [(0, 2.10, .22, .36), (0, 2.48, .48, .29)], cr, .12), T("rear", [(0, 1.40, -.30, .30), (0, 1.05, -.62, .15)], cr, .12)]
    head = [B("head", (0, 2.56, .56), (.70, .68, .80), wh, .08)]
    core = body+head
    mantle = patches("mantle", body, [B("m", (0, 1.86, -.46), (1.3, 1.90, .72), bk, rotate=[34, 0, 0]), B("m2", (0, 2.40, .00), (.9, .8, .8), bk)], bk, .012, blend=0)
    crown = patches("crown", head, [B("c", (0, 2.95, .50), (.90, .44, .92), bk)], bk, .010, blend=0)
    cap = patches("redcap", head, [B("r", (0, 2.99, .50), (.74, .44, .66), red)], red, .020, blend=0)
    H = Hide(core)
    lines = []
    for sg in (1, -1):
        v = side(sg)
        lines += [mark(f"moust{sg}", H, v, [(.93, 2.44), (.68, 2.34), (.44, 2.36), (.20, 2.54)], [.030, .068, .062, .050], bk, .014),
                  mark(f"down{sg}", H, v, [(.46, 2.34), (.46, 2.12), (.36, 1.92), (.20, 1.82)], [.055, .065, .060, .030], bk, .016),
                  mark(f"eyeline{sg}", H, v, [(.20, 2.54), (.12, 2.72), (.20, 2.88)], [.060, .060, .040], bk, .018)]
    E = eyes(head, (0, 2.63, .66), 68, 4, .070, "#180c0a", sink=.3)
    beak = [T("beak", [(0, 2.56, .90, .115), (0, 2.54, 1.24, .062), (0, 2.52, 1.52, .016)], horn, .01), B("nasal", (0, 2.58, .94), (.17, .17, .24), "#3a3a40", .02)]
    wings, spots = [], []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P = lambda x, y, z: (sg*x, y, z)
        wings += [F(n+"_wing", P(.38, 2.18, .02), P(.40, 1.34, -.52), .66, .20, bk, nrm=(sg, 0, -.15), long=1.14),
                  F(n+"_pri", P(.34, 1.70, -.42), P(.13, .76, -1.04), .36, .14, bk, nrm=(sg, .1, -.45)),
                  F(n+"_shoulder", P(.455, 2.10, -.10), P(.485, 1.62, -.40), .22, .11, wh, nrm=(sg, 0, -.15), long=1.0)]
        for i, (y, z, w) in enumerate(((1.62, -.11, .075), (1.45, -.23, .075), (1.29, -.36, .070), (1.13, -.50, .060))):
            for j, (dy, dz) in enumerate(((0, 0), (-.13, -.16))):
                x = .485-.035*i-.015*j
                spots.append(B(f"{n}_sp{i}{j}", P(x, y+dy, z+dz), (.085, w, .11), wh, rotate=[34, 0, 0]))
    tail = [F("tail", (0, 1.30, -.46), (0, .34, -1.14), .42, .17, bk, nrm=(0, .6, -.8), long=1.08),
            F("tail_w", (.19, 1.05, -.62), (.19, .56, -.96), .13, .15, wh, nrm=(.1, .6, -.8), mirror="x")]
    vent = [B("vent", (0, 1.20, -.34), (.66, .66, .60), red, .02, rotate=[34, 0, 0])]
    feet = []
    for sg, dz in ((1, .10), (-1, -.08)):
        x = sg*.27; y, z = 1.10+dz*.9, .02+dz
        feet += [T(f"leg{sg}", [(sg*.22, 1.52, -.02+dz*.5, .11), (x, y+.12, z+.12, .07)], "#70727a", .02)]
        for j, (dx, f) in enumerate(((-.10, 1), (.13, 1), (-.06, -1), (.16, -1))):
            feet.append(T(f"toe{sg}{j}", [(x, y+.12, z+.12, .070), (x+dx*.8, y+.11*f+.02, z+.13*f+.12, .060), (x+dx, y+.19*f-.06, z+.22*f+.08, .030)], "#70727a", .015))
    log = [rod("log", (0, .06, -.42), (0, 1.50, .90), .34, wood, .08), cyl("foot", [0, .10, -.42], .52, .20, wd, round=.35),
           spike("sp1", (-.13, 1.30, .74), (-.25, 2.06, 1.28), .34, pale), spike("sp2", (.13, 1.32, .76), (.22, 1.84, 1.32), .34, pale),
           spike("sp3", (.0, 1.20, .76), (.02, 1.58, 1.48), .46, wood)]
    log += [T(f"bark{i}", [(x, .28+.1*i, -.20+.09*i, .035), (x*1.04, .92+.1*i, .38+.09*i, .030)], wd, .01) for i, x in enumerate((.33, -.33, .24))]
    make("woodpecker", [("Meat", "poultry", meat(core, .06), .6), ("Feather", "feather", [grp("coat", [*core, mantle, *vent, crown, cap, *lines, *wings, *spots, *tail])], .7),
                        ("Horn", "horn", [*beak, *feet], .4), ("Wood", "wood", log, .88), ("Eyes", "obsidian", E, .1)],
         ["great spotted woodpecker", "bird"], "Great spotted woodpecker gripping a slanting broken log: red cap and vent, black and white face, black wings barred with white, stiff tail, chisel beak.",
         k=.105, head=((0, 2.77, .56), .68), hollow=("Feather",), setting=("forest",), ground=True)

# ------------------------------------------------------------------ vulture (dm)
def vulture():
    br, br2, br3, dk, pk, pk2, ruffc, grey, leg = "#6a5342", "#85694f", "#a98a68", "#43342b", "#c99a9c", "#b07f84", "#e8dcbc", "#8d8a86", "#a89a8c"
    core = [B("body", (0, 4.05, -.45), (2.75, 2.90, 4.60), br, rotate=[-44, 0, 0]), B("chest", (0, 4.80, .55), (2.45, 2.80, 2.30), br, .7),
            B("belly", (0, 3.40, -.45), (2.15, 1.90, 2.60), br, .6)]
    neck = [T("neck", [(0, 5.55, .95, .74), (0, 6.45, 1.68, .45), (0, 7.30, 1.66, .38), (0, 8.05, 2.00, .42)], pk, .18)]
    head = [B("skull", (0, 8.22, 2.26), (1.10, 1.08, 1.34), pk, .2), B("face", (0, 8.04, 2.70), (.74, .72, .90), pk, .18)]
    beak = [T("beak", [(0, 8.06, 2.95, .34), (0, 8.05, 3.40, .29), (0, 7.82, 3.68, .19), (0, 7.50, 3.66, .05)], grey, .04),
            T("lower", [(0, 7.76, 2.88, .22), (0, 7.62, 3.30, .12), (0, 7.62, 3.48, .06)], "#77726e", .04),
            B("cere", (0, 8.16, 3.00), (.62, .52, .62), "#8b7376", .08), B("nostril", (.27, 8.22, 3.15), (.11, .10, .22), "#3c2c2c", .01, mirror="x")]
    H = Hide(head)
    mouth = [groove("mouth", H, side(sg), [(3.10, 7.90), (2.82, 7.86), (2.45, 8.00)], .045, "#6e4448", .045) for sg in (1, -1)]
    brow = [T("brow", [(.36, 8.45, 2.90, .09), (.52, 8.55, 2.55, .12), (.48, 8.48, 2.18, .07)], pk2, .07, mirror="x")]
    E = []
    for sg in (1, -1):
        P, N = H.hits([look((0, 8.30, 2.50), 70*sg, 4)(0, 0)]); p, n = P[0], N[0]; q = p+n*.01
        E += [B(f"rim{sg}", q-n*.07, .36, "#6e3a36"), B(f"eye{sg}", q+n*.02, .24, "#7a4a1c"), B(f"pupil{sg}", q+n*.11, .13, "#100a08"), B(f"glint{sg}", q+n*.165+A([0, .06, .02]), .065, "#f6f6f0")]
    ruff = [B("collar", (0, 5.70, 1.02), (1.90, 1.05, 1.60), ruffc, .2, rotate=[30, 0, 0])]
    for i in range(16):
        a = 2*math.pi*i/16+.2; s, c = math.sin(a), math.cos(a); l = 1+.22*(i % 2)
        ruff.append(T(f"ruff{i}", [(s*.52, 5.92-c*.20, 1.18+c*.42, .30), (s*1.00*l, 5.70-c*.55*l, 1.12+c*.90*l, .19), (s*1.22*l, 5.30-c*.70*l, 1.02+c*1.06*l, .05)], ruffc, .09))
    ruff += [T("bib", [(0, 5.40, 1.82, .34), (0, 4.75, 1.90, .08)], ruffc, .12)]
    wings = []
    for sg in (1, -1):
        n = "r" if sg > 0 else "l"; P = lambda x, y, z: (sg*x, y, z); o = (sg, .12, .05)
        wings += [F(n+"_shoulder", P(1.06, 5.90, .62), P(1.46, 4.20, -1.02), 1.95, .66, br2, nrm=o, long=1.12),
                  F(n+"_cov", P(1.32, 5.05, -.18), P(1.50, 3.40, -1.95), 1.55, .42, br, nrm=o)]
        for i in range(5):   # one row of long covert tips
            z = .15-.48*i
            wings.append(F(f"{n}_c{i}", P(1.60, 4.95-.36*i, z), P(1.63, 3.95-.34*i, z-.66), .50, .26, br3 if i % 2 else br2, nrm=o))
        for i, (a, b, w) in enumerate((((1.30, 4.40, -1.1), (1.20, 2.35, -3.05), .80), ((1.20, 4.70, -1.5), (.88, 2.20, -3.65), .72), ((1.00, 4.85, -1.8), (.52, 2.30, -4.00), .60), ((1.40, 4.10, -.70), (1.34, 2.50, -2.35), .70))):
            wings.append(F(f"{n}_pri{i}", P(*a), P(*b), w, .28, (dk, br, dk, br)[i], nrm=o))
    tail = [F("tail", (0, 3.30, -1.90), (0, 1.70, -3.45), 1.30, .42, dk, nrm=(0, 1, -.9))]
    thighs, legs, claws = [], [], []
    for sg, dz in ((1, .36), (-1, -.30)):
        x = sg*.80; n = "r" if sg > 0 else "l"; z = .12+dz
        thighs += [T(n+"_thigh", [(sg*.72, 3.70, -.30, .80), (x, 2.70, z-.20, .52), (x, 2.05, z-.22, .29)], br, .3)]
        legs += [T(n+"_tarsus", [(x, 2.20, z-.22, .25), (x, 1.20, z-.06, .20), (x, .30, z+.20, .23)], leg)]
        for i, (tx, tz) in enumerate(((-.62, .90), (.0, 1.25), (.62, .90), (-.10, -.66))):
            legs.append(T(f"{n}_toe{i}", [(x, .30, z+.20, .21), (x+tx*.55, .27, z+.20+tz*.55, .17), (x+tx, .17, z+.20+tz, .135)], leg, .06))
            d = unit((tx, 0, tz)); e = A([x+tx, .17, z+.20+tz])
            claws.append(T(f"{n}_claw{i}", [tuple(e)+(.115,), tuple(e+d*.20+A([0, -.02, 0]))+(.07,), tuple(e+d*.32+A([0, -.15, 0]))+(.015,)], "#3a302a", .01))
    make("vulture", [("Meat", "poultry", meat(core+neck+head, .12), .6), ("Feather", "feather", [grp("coat", [*core, *thighs, *wings, *tail, *ruff])], .8),
                     ("Skin", "skin", [grp("bare", [*neck, *head, *brow, *mouth]), grp("legs", legs)], .55), ("Horn", "horn", [*beak, *claws], .4), ("Eyes", "obsidian", E, .1)],
         ["buzzard", "griffon vulture"], "Vulture standing hunched: bare pink head and neck, pale feather ruff, broad folded brown wings, hooked grey beak and strong pale legs.",
         k=.1, head=((0, 8.62, 2.30), 1.12), hollow=("Feather",), setting=("desert",), ground=True)

# ------------------------------------------------------------------ sea urchin (cm)
def sea_urchin():
    dk, mid, lt, shell_ = "#2a1a30", "#4c2856", "#8a5590", "#35223c"
    c = A((0, 4.6, 0)); test = [B("test", tuple(c), (6.6, 5.4, 6.6), shell_)]
    dots = patches("plates", test, [B(f"band{i}", tuple(c+A((2.6*math.sin(a), 1.4, 2.6*math.cos(a)))), (1.1, 4.6, 1.1), "#57405e") for i, a in enumerate(np.arange(5)*2*math.pi/5)], "#57405e", .03, blend=0)
    knobs = []
    g = np.random.default_rng(7)
    def fib(n, turn=0): return [A((math.sqrt(1-y*y)*math.sin(i*2.39996+turn), y, math.sqrt(1-y*y)*math.cos(i*2.39996+turn))) for i, y in ((i, 1-2*(i+.5)/n) for i in range(n))]
    spines = []
    for k_, (n, L0, w, cols) in enumerate(((150, 7.1, .58, (mid, lt, mid)), (150, 5.4, .54, (dk, mid, dk)))):
        for i, d in enumerate(fib(n, k_*1.3)):
            d = unit(d+g.uniform(-.09, .09, 3)); l = L0*g.uniform(.86, 1.06)
            if d[1] < -.3: l = min(l, 4.55/max(.01, -d[1]))
            spines.append(spike(f"sp{k_}_{i}", tuple(c+d*2.3), tuple(c+d*l), w, cols[i % 3], cone=.68, bevel=1))
    for i, d in enumerate(fib(70, .7)):
        knobs.append(B(f"knob{i}", tuple(c+d*A((3.25, 2.65, 3.25))), .50, "#8d7a92"))
    make("sea_urchin", [("Meat", "fish", [B("roe", tuple(c), (5.6, 4.4, 5.6), "#a8643c")], .6), ("Shell", "shell", [grp("coat", [*test, dots, *knobs])], .55),
                        ("Spines", "quill", spines, .35)],
         ["urchin", "sea hedgehog"], "Purple sea urchin: a round dark shell thickly set all round with long and short pointed spines, resting on the lower ones.",
         k=.01, head=((0, 7.2, 0), 6.0), hollow=("Shell",), setting=("harbour",), ground=True)

# ------------------------------------------------------------------ snail shell (cm)
def snail_shell():
    base, br, dk, cr, pale = "#d3a873", "#96602f", "#5f3a1e", "#f4e4c0", "#ecd8b2"
    cz, cy, turns = .42, 2.02, 2.4
    ang = lambda u: math.radians(218)-2*math.pi*turns*(1-u)
    out_ = lambda u: .30*(1.62/.30)**u
    at = lambda u, r: (cz+r*math.cos(ang(u)), cy+r*math.sin(ang(u)))
    coil = []
    for i in range(15):
        u = i/14; rho = .53*out_(u)+.04; z, y = at(u, out_(u)-rho)
        coil.append((1.86-.36*u-rho, y, z, rho))
    whorls = [T("coil", coil, base), B("body", (-.10, 1.74, -.12), (2.66, 3.30, 3.50), base), T("last", [(0, 1.70, -.55, 1.36), (0, 1.22, -1.35, 1.06), (0, .86, -1.75, .84)], base, .25)]
    lip = [T("lip", [(x, y, z, .15) for x, y, z in ((.0, 1.72, -2.20), (.62, 1.36, -2.32), (.82, .78, -2.36), (.55, .24, -2.22), (0, .10, -2.10))], pale, .08, mirror="x")]
    mouth = [B("mouth", (0, .86, -2.45), (1.36, 1.52, 1.30), "#6a4228", mode="sub", blend=.06)]
    core = whorls+mouth
    H = Hide(whorls)
    def line(name, f, w, col, rise, u0=0, u1=1, n=34):
        us = np.linspace(u0, u1, n)
        return mark(name, H, side(1), [at(u, out_(u)*f) for u in us], [w*(.25+.75*u) for u in us], col, rise)
    bands = [line("suture", 1.0, .060, dk, .030, 0, .93), line("band", .72, .15, br, .018), line("light", .88, .050, cr, .024, .1)]
    rays = lambda nm, angs, w, col: [box(f"{nm}{i}", [0, cy+2.25*math.sin(math.radians(a)), cz+2.25*math.cos(math.radians(a))], [9, w, 2.7], col, rotate=[14-a, 0, 0]) for i, a in enumerate(angs)]
    warm = patches("warm", whorls, rays("w", (18, 52, 92, 140, 196, 262, 318), .30, "#b07a44"), "#b07a44", .008, blend=0)
    fine = patches("fine", whorls, rays("f", (4, 33, 70, 112, 168, 232, 290, 342), .060, cr), cr, .012, blend=0)
    seam_ = patches("streak", whorls, rays("s", (62, 156, 304), .11, br), br, .010, blend=0)
    under = [B("sole", (.10, .24, -1.55), (1.30, .44, 1.60), "#a9885c", .10), B("sole2", (.10, .20, -2.25), (.85, .34, .80), "#a9885c", .15)]
    make("snail_shell", [("Shell", "shell", [grp("coat", [*core, warm, seam_, fine, *bands, *lip])], .35), ("Skin", "skin", under, .6)],
         ["shell", "snail"], "Garden snail shell lying on its side: a plump spiral of brown, tan and cream bands with a dark seam winding to the tip and a pale lipped mouth.",
         k=.0092, hollow=("Shell",), setting=("forest",), ground=True)

if __name__ == "__main__":
    for t in (sys.argv[1:] or [n for n in ("puffin", "quail", "toucan", "woodpecker", "vulture", "sea_urchin", "snail_shell", "aardvark", "armadillo", "baboon", "bison") if n in globals()]):
        globals()[t]()
