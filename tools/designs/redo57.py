"""REDO 57: raincoat, overalls, vest, apron, bib, handbag, sunglasses, wool hat, top hat.
Usage: python tools/designs/redo57.py [name ...]   (writes the candidate; no name: all)
Clothes are drawn in decimetres inside one group with `size` per layer."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from redo43 import *
from redo43 import folds, dents, wall, cutbox, U, thread
from redo50 import hanger, flat, core, near, part, neckline, waves, btn, rplate, shell
from people import SDF, ribbon, locks
fr, bk, rt, lt, dn = Cloth.fr, Cloth.bk, Cloth.rt, Cloth.lt, Cloth.dn
zc = lambda n, x, y, a, b, c, z0=0, l=9, **k: S("cylinder", n, [x, y, z0], [2*a, l, 2*b], c, axis="z", **k)


# ================================================================ raincoat (decimetres)
def raincoat():
    Y, YD, YL, CI, CO, WT = "#efbf2f", "#b8871a", "#f4ca45", "#e6e0cd", "#4a4238", "#8a5a34"; t = .10; T0 = 7.75
    rows = [(-.7, 2.72, 1.02, .02), (1.5, 2.52, .96, .02), (4.2, 2.24, .84, .02), (5.8, 2.16, .74, .02), (6.7, 1.98, .58, .0)]
    sh = [(0, T0, -.02, .42), (.85, T0-.10, -.02, .43), (1.50, T0-.32, -.02, .45), (2.05, T0-.68, -.02, .47)]
    torso = [*flat("body", rows, Y), spl("shoulder", sh, Y, .32, **m_)]; F0 = Cloth(torso)
    # stiff cloth: few, broad flutes that open out to the hem
    wv = waves(F0, Y, ((fr, -1.62, 4.6, .48, -.16, .48), (fr, 1.72, 5.0, .50, .14, .48), (fr, .88, 2.6, .38, .10, .60), (fr, -.80, 2.3, .36, -.08, .60), (bk, -1.75, 4.8, .50, -.14, .46), (bk, -.62, 3.6, .44, -.10, .50), (bk, .66, 4.0, .46, .08, .50), (bk, 1.80, 4.6, .48, .16, .46)))
    P = {"L": [(2.02, T0-.80, -.02, .56), (2.62, 5.90, .02, .70), (3.02, 4.70, .10, .70), (3.24, 3.60, .24, .70), (3.38, 2.35, .46, .72)], "R": [(-2.02, T0-.80, -.02, .56), (-2.58, 5.90, -.03, .70), (-2.98, 4.70, .0, .70), (-3.24, 3.60, .06, .70), (-3.44, 2.30, .18, .72)]}
    TU = {q: Tube(p) for q, p in P.items()}; sl = [TU[q].shape("sleeve"+q, Y, .14) for q in "LR"]; base = [*torso, *wv, *sl]
    fold = folds(F0, Y, [("d1", fr, [(1.80, 6.7), (1.45, 5.9), (1.25, 5.0)], .20), ("d2", fr, [(-1.80, 6.6), (-1.50, 5.8), (-1.35, 4.8)], .20), ("b1", bk, [(-1.8, 5.35), (-1.45, 4.7), (-1.3, 3.9)], .20), ("b2", bk, [(1.8, 5.4), (1.5, 4.7), (1.4, 4.0)], .20)], .72)
    for q, rw in (("L", ((.26, .20, 190, 345, .04), (.45, .18, 10, 190, -.05), (.52, .17, 190, 350, .05), (.68, .16, 40, 220, .04))), ("R", ((.28, .20, 15, 170, .04), (.46, .18, 170, 350, -.05), (.54, .17, 10, 170, .05), (.70, .16, 140, 320, .04)))):
        fold += [TU[q].ring(f"crease{q}{i}", u, r, Y, a0, a1, lift=-r*.66, slant=k, m=5, fade=True, blend=r*1.0) for i, (u, r, a0, a1, k) in enumerate(rw)]
    full = [*base, *fold]; F = Cloth(full); g = lambda n, v, p, w=.030, m=4: F.line(n, v, p, w, YD, .006, .015, m, mode="sub"); hollow = wall([*torso, *wv, *sl], t, CI)
    trunk = [x for x in full if not x["name"].startswith(("sleeve", "crease"))]; half = lambda sg: [x for x in trunk if x["name"] in (("body0", "body2", "body4") if sg > 0 else ("body0", "body1", "body3")) or x["name"] in (("wave1", "wave2") if sg > 0 else ("wave0", "wave3"))]
    # the front laps over: a broad flap, sewn along its edge
    mid = near(trunk, "body0", "body1", "body2", "wave2", "wave3"); flap = over_("Storm_flap", mid, [box("f", [.06, 2.95, 2], [1.16, 7.9, 4], Y)], .085, Y, .035); G = Cloth(bigger(mid, .085))
    flap_line = [G.line(f"flap_line{i}", fr, [(x, .02), (x, 1.6), (x, 3.2), (x, 4.8), (x, 6.35)], .024, YD, .004, .012, 5, mode="sub") for i, x in enumerate((-.42, .54))]
    pk = []
    for sg in (1, -1):
        h = half(sg); x = sg*1.72; r_ = sg*3
        pk += [over_(f"Pocket{sg}", h, [box("p", [x, 2.02, 1.6], [1.32, 1.66, 3.2], Y, round=.14, rotate=[0, 0, r_])], .085, Y, .035), over_(f"Pocket_flap{sg}", h, [{**poly("pf", [(-.74, .30), (.74, .30), (.74, -.20), (.62, -.36), (-.62, -.36), (-.74, -.20)], 0, 3, YL)} | {"at": [x+sg*.0, 2.82, 0], "rotate": [0, 0, r_]}], .185, YL, .045)]
        H = Cloth(bigger(h, .085)); K = Cloth(bigger(h, .185)); q = lambda px, py: (x+px-py*math.radians(r_), 2.0+py+px*math.radians(r_))
        pk += [H.line(f"pocket_line{sg}", fr, [q(-.57, .55), q(-.57, -.60), q(-.47, -.74), q(.47, -.74), q(.57, -.60), q(.57, .55)], .024, YD, .001, .01, 6, mode="sub"), K.line(f"flap_line{sg}", fr, [q(-.65, .98), q(-.65, .64), q(-.56, .56), q(.56, .56), q(.65, .64), q(.65, .98)], .024, YD, .001, .01, 6, mode="sub")]
    # back: a cape over the shoulder blades, a deep pleat under it
    cape = over_("Back_cape", [*torso, *sl], [zc("arc", 0, 9.8, 4.4, 4.55, Y, -2, 4)], .065, Y, .035)
    bs = [g("pleat", bk, [(0, 5.6), (0, 4), (0, 2.2), (0, .0)], .055)]
    Q = Cloth(bigger([*torso, *sl], .065)); bs.append(Q.line("cape_line", bk, [(x, 9.8-4.44*math.sqrt(1-(x/4.29)**2)) for x in np.linspace(-2.1, 2.1, 7)], .024, YD, .001, .01, 6, mode="sub"))
    for sg in (1, -1): bs += [g(f"raglan_f{sg}", fr, [(sg*1.02, 7.75), (sg*1.45, 7.0), (sg*1.90, 6.2), (sg*2.10, 5.75)]), g(f"raglan_b{sg}", bk, [(sg*1.95, 6.3), (sg*2.05, 6.0), (sg*2.12, 5.75)])]
    bs += [box("hem_line", [0, .30, 0], [5.2, .010, 9], YD, mode="seam", blend=.018)]
    # cuffs: a turned band with a strap
    cf = []
    for q, one, sg in zip("LR", sl, (1, -1)):
        T_ = TU[q]; b, d = T_.at(1)[:3], T_.dir(.95); cf.append(over_("Cuff"+q, [one], [rod("c", T_.at(.865)[:3], b+d*.8, 1.05, Y)], .060, Y, .035)); cf.append(over_("Cuff_strap"+q, [one], [grp("k", [rod("c", T_.at(.905)[:3], T_.at(.955)[:3], 1.05, YL), box("side", [b[0]+sg*.50, b[1]+.4, b[2]+1.0], [1.5, 3, 2], YL, mode="intersect")])], .120, YL, .03))
    ends = [rod("open"+q, TU[q].at(.985)[:3], TU[q].at(1)[:3]+TU[q].dir(1)*1.5, .90, CI, mode="sub", blend=.03) for q in "LR"]
    vee = {**poly("vee", [(-.04, 6.25), (.12, 6.25), (1.04, 7.95), (1.04, 9), (-.96, 9), (-.96, 7.95)], -.02, 4, CI), "mode": "sub", "blend": .035}; nb = zc("neck_back", 0, T0+.55, .80, .62, CI, -1.98, 4, mode="sub", blend=.03)
    # hood: a sack that hangs from the neck down the back, its edge runs round to the front
    H0 = [spl("cowl", [(-.20, 6.28, .60, .11), (-.52, 6.85, .60, .17), (-.90, 7.45, .56, .24), (-1.20, 7.98, .28, .33), (-1.20, 8.20, -.35, .42), (-.70, 8.22, -.86, .48), (0, 8.20, -1.02, .50), (.70, 8.22, -.86, .48), (1.20, 8.20, -.35, .42), (1.22, 7.98, .28, .33), (.94, 7.45, .56, .24), (.58, 6.85, .60, .17), (.28, 6.28, .60, .11)], Y), ball("sack", [0, 7.55, -1.00], [2.75, 2.30, 1.55], Y, blend=.35), ball("tip", [.05, 6.72, -1.10], [1.45, 1.30, .95], Y, blend=.45)]
    HF = Cloth(H0); hf = folds(HF, Y, [("h1", bk, [(-1.15, 8.0), (-.55, 7.35), (.05, 7.18), (.62, 7.38), (1.18, 8.0)], .15), ("h2", bk, [(-.95, 7.35), (-.40, 6.86), (.10, 6.76), (.55, 6.92), (.95, 7.40)], .14)], .66)
    op = lambda e, c: grp("mouth", [ball("over", [0, 8.72, -.36], [2.30+2*e, 1.80+2*e, 1.92+2*e], c), S("cylinder", "neck", [0, 8.2, -.10], [1.72+2*e, 3.0, 1.42+2*e], c, blend=.2), {**poly("front", [(-.10-e, 6.5), (.16+e, 6.5), (.86+e, 8.0), (1.0+e, 9.2), (-.94-e, 9.2), (-.80-e, 8.0)], -.3, 3, c), "blend": .12}])
    hood = grp("Hood", [*H0, *hf, {**op(.13, YD), "name": "edge_line", "mode": "seam", "blend": .018}, Cloth([*H0, *hf]).line("hood_seam", bk, [(.02, 8.6), (.02, 8.0), (.03, 7.2), (.04, 6.5)], .030, YD, .002, .012, 9, mode="sub"),
                        {**grp("inside", [*bigger(H0[1:], -.11, CI)]), "mode": "sub", "blend": .03}, {**op(0, CI), "mode": "sub", "blend": .04}])
    # toggles: a wooden barrel on a cord, sewn on under a patch at each side
    tog, cord, patch = [], [], []
    for i, y in enumerate((6.02, 4.62, 3.22, 1.82)):
        a, b = G.at(fr, [(.62, y), (-.50, y)], .0)[0]; tl = (-6, 4, -3, 5)[i]
        o, e = G.frame(fr, (.06, y), .15); M = rot(e)@rot([0, 0, 90+tl]); tog.append(grp(f"toggle{i}", [lathe("barrel", [0, 0, 0], [[.045, -.40], [.085, -.36], [.118, -.20], [.122, -.09], [.090, -.045], [.090, .045], [.122, .09], [.118, .20], [.085, .36], [.045, .40]], WT)], at=o, rotate=euler(M)))
        L_ = lambda pts, li: [(*p, .040) for p in G.at(fr, pts, li)[0]]
        cord += [spl(f"loop{i}", L_([(-.58, y+.07), (-.34, y+.09), (-.08, y+.12), (.10, y+.09), (.14, y), (.10, y-.09), (-.08, y-.12), (-.34, y-.09), (-.58, y-.07)], [.03, .04, .055, .06, .06, .06, .055, .04, .03]), CO), spl(f"tie{i}", L_([(.66, y), (.40, y+.01), (.20, y), (.06, y)], [.03, .035, .045, .10]), CO), spl(f"wrap{i}", [(*(V(o)+M@V(.105*math.sin(w), 0, .105*math.cos(w))), .034) for w in np.linspace(0, 2*math.pi, 7)], CO)]
        patch += [box(f"p{i}{sg}", [sg*.77+.04, y, 2], [.36, .40, 4], YL, round=.10) for sg in (1, -1)]
    pa = over_("Patches", near(trunk, "body0", "body1", "body2", "wave1", "wave0"), patch, .165, YL, .035)
    wood, steel = hanger(T0-.10, 2.0, .60)
    coat = grp("Coat", [grp("cloth", full), flap, *flap_line, *pk, cape, *bs, *cf, pa, hollow, *ends, vee, nb, cutbox("hem_cut", Y, 0, blend=.03)])
    save(CL+"raincoat", "c02", "Yellow oilcloth raincoat on a wooden hanger, drawn in decimetres. Mass: a flat hanging body that flares to the hem, shoulders on the slope of the hanger, two wide sleeves. The cloth is stiff, so its folds are few and broad flutes that open out downwards; the hollow follows them and the hem runs in waves. The hood is a sack hanging from the neck down the back, its edge runs round to the front. Laid on as the cloth's own surface a little proud: storm flap, pockets with flaps, back cape over a pleat, cuffs with straps. Added: four wooden toggles in cord loops on sewn patches.",
         T("raincoat", ["rain coat", "mackintosh", "waterproof"], {"Plastic": {"material": "plastic", "hollow": True}, "Cotton_loops": "cotton", "Wood_toggles": "wood", "Wood": "wood", "Steel": "steel"}, mount="wall", setting=["home"]),
         [L("Plastic", U("Raincoat", [coat, hood]), .35), L("Cotton_loops", U("Loops", cord), .9), L("Wood_toggles", U("Toggles", tog), .45), L("Wood", U("Hanger", [wood]), .55), L("Steel", U("Hook", [steel]), .3, 1)])


# ================================================================ overalls (decimetres; built at .86, a small adult size)
def overalls():
    D, DD, DL, IN, TH, BR, BD = "#4a6f9e", "#2c4767", "#5b80ae", "#8ea4ba", "#d39a4c", "#c9a24f", "#8a6a2c"; t = .10; top = 9.55
    hip = ovals("hip", [(10.4, 1.62, .98, .02), (9.5, 1.74, 1.04, .0), (8.8, 1.92, 1.14, -.05), (8.0, 2.02, 1.20, -.06)], D, .45)
    P = {"L": [(1.00, 7.95, -.04, 1.08), (1.14, 6.8, .04, 1.03), (1.20, 5.4, .16, .93), (1.23, 4.35, .24, .88), (1.27, 3.0, .10, .88), (1.32, 1.5, .04, .86), (1.34, -.7, .12, .86)],
         "R": [(-1.00, 7.95, -.06, 1.08), (-1.11, 6.8, -.07, 1.03), (-1.13, 5.4, -.06, .93), (-1.15, 4.35, -.05, .88), (-1.19, 3.0, -.20, .88), (-1.23, 1.5, -.26, .86), (-1.25, -.7, -.24, .86)]}
    TU = {q: Tube(p) for q, p in P.items()}; legs = [spl("leg"+q, P[q], D, .22) for q in "LR"]; seat = [ball("seat", [.84, 8.15, -.62], [1.60, 1.9, 1.40], D, blend=.35, **m_)]
    base = [*hip, *legs, *seat]; F = Cloth(base)
    fold = folds(F, D, [("w1", fr, [(.14, 7.35), (.72, 7.78), (1.50, 7.98)], .15), ("w2", fr, [(-.16, 7.30), (-.78, 7.66), (-1.55, 7.76)], .15), ("w3", fr, [(.26, 6.92), (.85, 7.16), (1.62, 7.12)], .13), ("w4", fr, [(-.28, 6.84), (-.80, 7.00), (-1.45, 6.88)], .13), ("s1", bk, [(.16, 7.25), (.80, 7.02), (1.55, 7.16)], .16), ("s2", bk, [(-.16, 7.20), (-.85, 6.90), (-1.55, 7.00)], .16),
        ("t1", fr, [(.45, 6.65), (.66, 5.9), (.74, 4.9)], .17), ("t2", fr, [(-1.60, 6.8), (-1.50, 6.0), (-1.38, 5.0)], .17), ("t3", bk, [(1.35, 6.4), (1.40, 5.8), (1.30, 5.3)], .16), ("g1", bk, [(-1.0, 9.0), (-1.05, 8.5), (-1.2, 8.0)], .14), ("g2", bk, [(1.05, 9.0), (1.1, 8.45), (1.22, 7.9)], .14)], .70)
    for q, rows in (("L", [(.475, .14, -80, 75, .010), (.525, .13, -60, 95, -.012), (.500, .14, 105, 255, .010), (.545, .14, 95, 245, -.012), (.590, .12, 120, 265, .012), (.80, .12, -60, 110, .010), (.845, .13, 60, 250, -.008), (.875, .11, -110, 60, .008)]), ("R", [(.480, .14, -95, 60, .012), (.530, .13, -70, 80, -.010), (.505, .14, 100, 250, -.010), (.552, .13, 115, 262, .012), (.60, .12, 95, 235, -.014), (.81, .13, 110, 280, -.010), (.850, .12, -80, 90, .010), (.880, .11, 90, 260, .008)])):
        fold += [TU[q].ring(f"crease{q}{i}", u, r, D, a0, a1, lift=-r*.60, slant=sl, m=5, fade=True, blend=r*1.1) for i, (u, r, a0, a1, sl) in enumerate(rows)]
    fold += dents(F, D, [("k1", fr, [(.62, 6.5), (.95, 6.0), (1.05, 5.3)], .24), ("k2", fr, [(-.55, 6.45), (-.85, 5.9), (-.95, 5.2)], .24), ("k3", fr, [(1.66, 3.7), (1.48, 3.0), (1.52, 2.2)], .22), ("k4", fr, [(-.88, 3.6), (-1.02, 2.9), (-.92, 2.1)], .22), ("k5", bk, [(.70, 3.6), (.85, 2.8), (.75, 1.9)], .22), ("k6", bk, [(-1.45, 3.5), (-1.35, 2.7), (-1.5, 1.8)], .22)], .16)
    F = Cloth([*base, *fold]); hollow = wall(base, t, IN)
    # turned-up legs: a second cloth, wider at its upper edge, the pale wrong side out
    turn = []
    for q in "LR":
        b, sg = P[q][-1], 1 if q == "L" else -1; TP, TS = "#8ea6bf", "#5f7b99"; c0 = [b[0]*.995, 0, b[2]*.93]; ly = lambda y, h: box("l", [0, y, 0], [4, h, 4], TS)
        turn.append(grp("Turn_up"+q, [grp("roll", [lathe("o", [0, 0, 0], [[.90, -.2], [.925, .02], [.950, .12], [.985, .45], [.995, .78], [.980, .86], [.94, .89]], TP), lathe("gap", [0, 0, 0], [[.885, .52], [.905, .7], [.945, .895], [.95, 1.4]], TS, mode="sub"), ball("dent", [.55*sg, .55, 1.12], [.85, .70, .42], TP, mode="sub", blend=.10), ball("dent2", [-.75*sg, .35, -1.0], [.8, .6, .45], TP, mode="sub", blend=.10),
            cyl("bore", [0, .3, 0], .765, 3, TS, mode="sub"), {**ly(.16, .010), "mode": "seam", "blend": .022}, box("seam", [2*sg, .42, 0], [4, 3, .012], TS, mode="seam", blend=.022)], rotate=[2*sg, 0, 2.2*sg]), box("floor", [0, -2, 0], [9, 4, 9], TP, mode="sub")], at=c0))
    # bib and back rise out of the waist: a taller body of which only the front and a dipping back are kept
    up = ovals("up", [(9.0, 1.78, 1.07, .0), (9.9, 1.71, 1.03, .03), (11.0, 1.60, .92, .10), (12.6, 1.55, .84, .12)], D, .45); UF = Cloth(up)
    bib_pts = [(-1.62, 9.2), (1.62, 9.2), (1.50, 9.9), (1.18, 10.7), (1.02, 11.3), (.98, 12.02), (-.98, 12.02), (-1.02, 11.3), (-1.18, 10.7), (-1.50, 9.9)]
    def panel(e, c, z0=.0): # outline with hollowed armholes: a block minus two rounds
        return grp("p", [box("b", [0, 10.4-e/2, 2+z0], [2*(1.72), 3.24-e, 4], c), grp("arm", [zc("a", 2.62+e*0, 12.02, 1.62+e, 2.40+e, c, 2, 6)], mode="sub", **m_)])
    def backp(e, c): return grp("p", [box("b", [0, 9.8, -2], [2*1.72, 1.9-e, 4], c), grp("arm", [zc("a", 2.40, 10.75, 1.85+e, 1.22+e, c, -2, 6)], mode="sub", **m_)])
    bibf = folds(UF, D, [("b1", fr, [(-1.15, 10.0), (-.55, 9.92), (0, 10.02)], .12), ("b2", fr, [(1.2, 10.12), (.75, 9.95), (.30, 9.98)], .12)], .70); inn = {**grp("in", bigger(up, -t, IN)), "mode": "sub"}
    bib = grp("Bib", [grp("skin", [*up, *bibf]), {**panel(0, D), "mode": "intersect", "blend": .03}, inn])
    rear = grp("Back", [grp("skin", up), {**backp(0, D), "mode": "intersect", "blend": .03}, inn])
    hemb = over_("Bib_hem", up, [box("h", [0, 11.86, 2], [2.04, .34, 4], DL)], .050, DL, .03); hemb["children"].append(inn)
    U1 = Cloth(bigger(up, .050)); UT = Cloth([*up, *bibf])
    band = over_("Waistband", hip, [box("b", [0, top-.20, 0], [9, .44, 9], DL)], .070, DL, .045); Bn = Cloth(bigger(hip, .070)); Bh = Cloth(hip)
    pocket = over_("Bib_pocket", up, [box("p", [0, 10.85, 2], [1.22, 1.12, 4], D, round=.10)], .060, D, .03); pflap = over_("Bib_pocket_hem", up, [box("p", [0, 11.32, 2], [1.26, .20, 4], DL)], .085, DL, .03); Pk = Cloth(bigger(up, .060)); [x["children"].append(inn) for x in (pocket, pflap)]
    g = lambda n, v, p, w=.028, m=6, Q=F: Q.line(n, v, p, w, DD, .004, .015, m, mode="sub")
    s_ = [g("fly", fr, [(0, 9.3), (0, 8.7), (0, 8.0), (0, 7.36)], .034), g("seat_seam", bk, [(0, 9.3), (0, 8.7), (0, 8.0), (0, 7.3)])]; th = [thread(F, f"fly_thread{i}", fr, [(.40-x, 9.28), (.405-x, 8.8), (.38-x*.9, 8.35), (.27-x*.6, 8.02+x*.4), (.05, 7.86+x*.7)], TH) for i, x in enumerate((0, .07))]
    bt = [thread(Pk, "pocket_thread", fr, [(-.55, 11.18), (-.55, 10.42), (-.50, 10.36), (.50, 10.36), (.55, 10.42), (.55, 11.18)], TH, m=5), thread(Pk, "pocket_mid", fr, [(.24, 11.18), (.24, 10.8), (.24, 10.38)], TH), thread(U1, "hem_thread", fr, [(-.96, 11.75), (0, 11.75), (.96, 11.75)], TH, m=6), thread(U1, "hem_thread2", fr, [(-.96, 11.96), (0, 11.96), (.96, 11.96)], TH, m=6)]
    edge = lambda e: [(2.62-(1.62+e)*math.cos(a), 12.02-(2.40+e)*math.sin(a)) for a in np.radians((13, 22, 32, 42, 50))]
    for sg in (1, -1):
        q = "L" if sg > 0 else "R"; z = lambda u: TU[q].at(u)[2]; sd = rt if sg > 0 else lt
        bt.append(thread(UT, f"bib_edge{sg}", fr, [(sg*x, y) for x, y in edge(.075)][:5], TH, m=4))
        bt.append(thread(UF, f"back_edge{sg}", bk, [(sg*(2.40-1.925*math.cos(a)), 10.75-1.295*math.sin(a)) for a in np.radians((8, 24, 40, 56))], TH, m=4))
        s_ += [g(f"side_seam{sg}", sd, [(-.06, 9.3), (-.08, 8.4), (z(.22)-.04, 6.8), (z(.5)-.02, 4.6), (z(.75)-.02, 2.6), (z(.95)-.02, .85)], m=3), F.line(f"pocket_mouth{sg}", fr, [(sg*.92, 9.32), (sg*1.02, 9.0), (sg*1.26, 8.70), (sg*1.56, 8.54), (sg*1.84, 8.50)], .060, DD, .016, .02, 5, mode="sub")]
        th += [thread(F, f"pocket_thread{sg}{i}", fr, [(sg*(.82-o), 9.32), (sg*(.92-o), 8.94-o*.4), (sg*(1.20-o*.7), 8.60-o), (sg*(1.54-o*.2), 8.435-o), (sg*1.84, 8.395-o)], TH) for i, o in enumerate((0, .065))]
        v = lambda z_, y: ((0, y, z_), (sg, 0, 0)); s_.append(g(f"inseam{sg}", v, [(z(.36)+.02, 6.1), (z(.55)+.02, 4.3), (z(.75)+.02, 2.5), (z(.95)+.02, .85)]))
        # side vents with two buttons at the hip
    bp = []; bk_b = [*hip, *legs, *seat]; Hb = Cloth(bigger(bk_b, .055))
    for sg in (1, -1):
        c, w, y1, y0 = sg*.96, .60, 8.62, 7.45; bp.append(over_(f"Back_pocket{sg}", bk_b, [poly("p", [(c-w, y1), (c+w, y1), (c+w*.90, y0+.14), (c, y0-.02), (c-w*.90, y0+.14)], -3, -.1, D)], .055, DL, .03)); i_ = .055
        th += [thread(Hb, f"back_pocket_thread{sg}", bk, [(c-w+i_, y1-.02), (c-w*.90+i_, y0+.18), (c-.02, y0+.045), (c+.02, y0+.045), (c+w*.90-i_, y0+.18), (c+w-i_, y1-.02)], TH, m=4), thread(Hb, f"back_pocket_hem{sg}", bk, [(c-w+.02, y1-.15), (c, y1-.16), (c+w-.02, y1-.15)], TH)]
    ring_ = lambda n, *ys: grp(n, [*[box(f"strip{i}", [0, y, 0], [9, .022, 9], TH) for i, y in enumerate(ys)], {**grp("skin", bigger(hip, .078, TH)), "mode": "intersect"}, {**grp("core", bigger(hip, .02, TH)), "mode": "sub"}])
    bt += [ring_("band_thread", top-.045, top-.355)]
    # straps: from the back they cross, arch over the shoulders that are not there, and end in brass clips on the bib
    brass, st = [], []
    B0 = UF.at(bk, [(.62, 10.55), (-.62, 10.55)], .05)[0]
    for sg in (1, -1):
        e = .035 if sg > 0 else -.035; a = UF.at(bk, [(-sg*.60, 10.30), (-sg*.36, 10.85)], [.045, .06+e])[0]; f_ = UF.at(fr, [(sg*.78, 12.55), (sg*.76, 12.14)], [.10, .10])[0]
        pts = [a[0], a[1], (-sg*.02, 11.62, -.98-e), (sg*.52, 12.55, -.88), (sg*.84, 13.18, -.42), (sg*.92, 13.32, .10), (sg*.88, 13.12, .62), f_[0], f_[1]]
        c_ = curve([(*p, 0) for p in pts], 4)[:, :3]; c_ = c_[np.r_[True, np.linalg.norm(np.diff(c_, axis=0), axis=1) > 1e-6]]; tg = np.gradient(c_, axis=0); W_ = []
        for p, d in zip(c_, tg): d = unit(d); n_ = unit(V(p[0]*.3, max(0, p[1]-11.6)*1.2, p[2]) - d*(V(p[0]*.3, max(0, p[1]-11.6)*1.2, p[2])@d)); W_.append(unit(np.cross(d, n_)))
        cords = [spl(f"cord{j}", [(*(p+w*o), .058) for p, w in zip(c_[::3], W_[::3])], DL, .05 if j else 0) for j, o in enumerate((0, -.085, .085, -.165, .165))]
        st.append(grp(f"Strap{sg}", cords))
        st.append(spl(f"strap_line{sg}", [(*(p+np.cross(w, unit(d))*(-.056 if (np.cross(w, unit(d))@V(p[0]*.3, max(0, p[1]-11.6)*1.2, p[2])) < 0 else .056)), .020) for p, d, w in zip(c_[1:-1:3], tg[1:-1:3], W_[1:-1:3])], TH))
        # slider and hook round the bib button
        o, ro = U1.frame(fr, (sg*.74, 11.86), .02); brass.append(grp(f"Clip{sg}", [spl("wire", [(-.23, .46, .07, .036), (-.23, .30, .07, .036), (-.115, .10, .075, .036), (-.10, -.06, .075, .036), (0, -.14, .075, .036), (.10, -.06, .075, .036), (.115, .10, .075, .036), (.23, .30, .07, .036), (.23, .46, .07, .036)], BR), rod("bar", (-.25, .46, .07), (.25, .46, .07), .036, BR, round=1), lathe("button", [0, 0, .0], [[.06, -.05], [.065, .08], [.125, .10], [.135, .13], [.115, .15], [.06, .156], [0, .162]], BR, rotate=[90, 0, 0])], at=o, rotate=ro))
        q_ = [box("frame", [0, 0, 0], [.52, .34, .09], BR, round=.35), box("slot", [0, .075, 0], [.38, .075, 1], BD, mode="sub"), box("slot2", [0, -.075, 0], [.38, .075, 1], BD, mode="sub")]; p = V(f_[0]); brass.append(grp(f"Slider{sg}", q_, at=R(p+V(0, .10, .045)), rotate=[-12, 0, 0]))
    dom = lambda n, o, e, r: grp(n, [lathe("b", [0, 0, 0], [[r*.5, -r*.6], [r*.55, r*.1], [r*.95, r*.25], [r, r*.45], [r*.85, r*.6], [r*.45, r*.62], [0, r*.68]], BR, rotate=[90, 0, 0])], at=o, rotate=e)
    for sg in (1, -1):
        for i, y in enumerate((top-.20, 9.02)): o, e = (Bn if i == 0 else F).frame(rt if sg > 0 else lt, (.30, y), .0); brass.append(dom(f"Hip_button{sg}{i}", o, e, .115))
        for i, (Q, v, p) in enumerate(((F, fr, (sg*.86, 9.20)), (F, fr, (sg*1.74, 8.40)), (Pk, fr, (sg*.55, 11.16)), (Hb, bk, (sg*.42, 8.55)), (Hb, bk, (sg*1.50, 8.57)))): o, e = Q.frame(v, p, 0); brass.append(dom(f"Rivet{sg}{i}", o, e, .050))
    s_ += [F.line(f"side_gap{sg}", rt if sg > 0 else lt, [(.12, 9.6), (.12, 9.2), (.12, 8.75)], .030, DD, .006, .02, 3, mode="sub") for sg in (1, -1)]
    body = grp("Trousers", [grp("cloth", [*base, *fold]), *s_, band, *bp, hollow, box("top_cut", [0, top+5, 0], [20, 10, 20], D, mode="sub", blend=.035), cutbox("hem_cut", D, .06)], blend=.03); inside = lambda k: grp("Threads", k)
    save(CL+"overalls", "c02", "Blue denim overalls, empty but filled out as if worn, standing on their turned-up legs; drawn in decimetres, a small size. Mass: hips and seat of rounded-oval section and two wide legs, one a step ahead. The bib and the low back are parts of a taller body kept by an outline with hollowed armholes. Cut: hollow, fly, seams, curved pocket mouths, side openings. Laid on: waistband, bib hem, chest pocket, back pockets, all a little proud with ochre thread. Added: straps that cross at the back, arch over the shoulders and end in sliders and wire clips round brass buttons; deep turn-ups with the pale side out; folds that fan from the crotch, bunch at the knees and pile up on the turn-ups.",
         T("overalls", ["dungarees", "overall"], {"Cotton": {"material": "cotton", "hollow": True}, "Brass": "brass"}, mount="ground", setting=["farm", "workshop"]),
         [L("Cotton", U("Overalls", [body, bib, rear, hemb, pocket, pflap, *turn, inside(th), *bt, *st], .086), .85), L("Brass", U("Buttons", brass, .086), .35, 1)])


# ================================================================ vest (decimetres)
def vest():
    C, CD, CL2, S_, SD, SL, BR, BD = "#4d7a55", "#2c4a34", "#5b8c63", "#b3ab8d", "#746c52", "#c6bf9f", "#c9a24f", "#7d6128"; T0 = 5.95; HM = 1.02
    rows = [(-.6, 2.20, .66, .02), (1.0, 2.14, .68, .02), (2.5, 1.98, .66, .03), (4.0, 2.22, .74, .04), (5.0, 2.06, .62, .0)]
    sh = [(0, T0+.06, -.02, .37), (.85, T0-.04, -.02, .38), (1.45, T0-.24, -.02, .38), (1.95, T0-.55, -.02, .38)]
    torso = [*flat("body", rows, C), spl("shoulder", sh, C, .28, **m_), ball("chest", [1.0, 4.0, .40], [1.7, 1.9, .85], C, blend=.35, **m_)]; F0 = Cloth(torso)
    # drag lines run to the closed buttons in front, to the buckle at the back
    ff = folds(F0, C, [("p1", fr, [(.40, 2.78), (1.0, 2.98), (1.75, 3.35)], .12), ("p2", fr, [(-.42, 2.74), (-1.0, 2.90), (-1.75, 3.22)], .12), ("p3", fr, [(.45, 1.72), (1.1, 1.52), (1.8, 1.45)], .11), ("p4", fr, [(-.45, 1.68), (-1.1, 1.46), (-1.8, 1.36)], .11), ("s1", fr, [(1.35, 5.3), (1.18, 4.7), (.95, 4.1)], .13), ("s2", fr, [(-1.35, 5.3), (-1.20, 4.65), (-1.02, 3.95)], .13)], .74)
    bf = folds(F0, S_, [("g1", bk, [(.32, 2.52), (.70, 3.05), (.88, 3.75)], .13), ("g2", bk, [(-.32, 2.52), (-.66, 3.10), (-.92, 3.85)], .13), ("g3", bk, [(.30, 2.10), (.66, 1.62), (.80, 1.05)], .12), ("g4", bk, [(-.30, 2.10), (-.62, 1.66), (-.84, 1.10)], .12), ("g5", bk, [(.10, 2.55), (.14, 3.2), (.05, 4.0)], .11), ("g6", bk, [(1.75, 4.2), (1.2, 4.35), (.6, 4.7)], .12), ("g7", bk, [(-1.75, 4.1), (-1.2, 4.3), (-.6, 4.7)], .12)], .70)
    front = [*torso, *ff]; F = Cloth(front); back = [*bigger(torso, -.045, S_), *bigger(bf, -.02, S_)]; Bk = Cloth(back)
    arm = lambda e, c: grp("armholes", [zc("a", 2.62, 4.42, .86+e, 1.12+e, c), zc("b", 2.54, 5.30, .84+e, 1.60+e, c, blend=.12)], mode="sub", blend=.03, **m_)
    vee = lambda e, c: {**poly("vee", [(-.04-e, 3.28-e), (.08+e, 3.28-e), (.60+e, 4.55), (.86+e, 7.2), (-.86-e, 7.2), (-.56-e, 4.55)], -.10, 4, c), "mode": "sub", "blend": .03}
    neck = lambda e, c: zc("neck_back", 0, T0+.52, .86+e, .66+e, c, -2.0, 4.2, mode="sub", blend=.03)
    def hem(e, c, z1=4): return grp("hem", [grp("side", [{**poly("s", [(.60, .0+e), (2.02, HM+e), (4, HM+e), (4, -3), (.60, -3)], -.10, z1, c)}, {**poly("mid", [(-.4, .86+e), (0, .86+e), (.60, .0+e), (.60, -3), (-.4, -3)], -.10, z1, c)}], **m_), box("low", [0, e+.004-2, 2], [9, 4, 4.2], c), box("back", [0, HM+e-2, -2], [9, 4, 4.1], c)], mode="sub", blend=.02)
    g = lambda n, v, p, w=.024, m=5, Q=F, c=CD: Q.line(n, v, p, w, c, .003, .012, m, mode="sub")
    wool = [grp("cloth", front), g("front_edge", fr, [(-.20, 3.34), (-.20, 2.6), (-.20, 1.8), (-.20, 1.1), (-.22, .62)], .042)]
    for sg in (1, -1):
        wool += [g(f"dart{sg}", fr, [(sg*1.12, 3.75), (sg*1.14, 3.2), (sg*1.16, 2.62)], .026), g(f"dart_low{sg}", fr, [(sg*1.16, 2.0), (sg*1.16, 1.4), (sg*1.15, .5)], .026),
                 g(f"vee_line{sg}", fr, [(sg*.17+(0 if sg > 0 else -.02), 3.32), (sg*.44, 3.92), (sg*.69, 4.54), (sg*.82, 5.2), (sg*.92, 5.75)], .018), g(f"arm_line{sg}", fr, [(sg*(2.62-.965*math.cos(a)), 4.42-1.225*math.sin(a)) for a in np.radians((-25, 0, 20, 38, 50))], .018),
                 g(f"hem_line{sg}", fr, [(sg*.62, .125), (sg*1.2, .54), (sg*1.75, .95)], .018)]
        r_ = sg*8; x, y = sg*1.16, 2.18; wool += [over_(f"Welt{sg}", near(torso, "body0", "body2" if sg > 0 else "body1", "body4" if sg > 0 else "body3"), [box("w", [x, y, 1.6], [1.10, .25, 3.2], CL2, round=.12, rotate=[0, 0, r_])], .060, CL2, .03)]
        k = math.tan(math.radians(r_)); wool.append(g(f"slit{sg}", fr, [(x-.52, y+.155-.52*k), (x, y+.155), (x+.52, y+.155+.52*k)], .040))
    keep = lambda n, z, c, **k: box(n, [0, 3, z], [9, 9.4, 8], c, mode="intersect", **k)
    fronts = grp("Fronts", [*wool, keep("front_half", 3.86, C, blend=.03), {**grp("inside", bigger(torso, -.085, SD)), "mode": "sub"}, vee(0, C), neck(-.02, C), arm(0, C), hem(0, C)])
    bl = lambda n, v, p, w=.024: g(n, v, p, w, 6, Bk, SD)
    strap = [over_("Buckle_strap", near(back, "body0", "body1", "body2", "body3", "body4"), [box("l", [0, 2.30, -2], [2.60, .34, 4], SL, round=.0)], .062, SL, .03)]
    Sk = Cloth(bigger(near(back, "body0", "body1", "body2", "body3", "body4"), .062))
    strap += [Sk.line(f"strap_line{i}", bk, [(-1.24, 2.30+d), (0, 2.30+d), (1.24, 2.30+d)], .014, SD, .002, .008, 6, mode="sub") for i, d in enumerate((.115, -.115))]
    lining = grp("Back_and_lining", [grp("cloth", back), bl("back_seam", bk, [(0, 5.4), (0, 4.4), (0, 3.4), (0, 2.6)]), bl("back_seam2", bk, [(0, 2.05), (0, 1.6), (0, 1.0)]), *[bl(f"back_dart{sg}{i}", bk, [(sg*1.05, a), (sg*1.03, (a+b)/2), (sg*1.05, b)]) for sg in (1, -1) for i, (a, b) in enumerate(((3.9, 2.55), (2.05, 1.0)))], *[bl(f"arm_back{sg}", bk, [(sg*(2.62-.965*math.cos(a)), 4.42-1.225*math.sin(a)) for a in np.radians((-25, 0, 20, 38, 50))], .018) for sg in (1, -1)], bl("hem_back", bk, [(-1.9, HM+.14), (0, HM+.14), (1.9, HM+.14)], .018), *strap,
                 {**grp("inside", bigger(torso, -.135, SL)), "mode": "sub"}, vee(.03, SL), neck(0, S_), arm(.012, S_), hem(.03, SL)])
    # strap: its loose end runs through a small brass buckle
    o, e = Sk.frame(bk, (.10, 2.30), .03); buckle = grp("Buckle", [box("frame", [0, 0, 0], [.42, .52, .085], BR, round=.30), box("hole", [0, 0, 0], [.27, .36, 1], BD, mode="sub", round=.1), rod("prong", (-.18, 0, .045), (.20, 0, .065), .030, BR, round=.6)], at=o, rotate=e)
    tail = over_("Strap_end", near(back, "body0", "body1", "body2"), [box("t", [-.42, 2.27, -2], [1.02, .25, 4], S_, round=.05, rotate=[0, 0, 2])], .105, S_, .02)
    tail["children"].append({**grp("under", bigger(near(torso, "body0", "body1", "body2"), -.03, S_)), "mode": "sub"})
    bts, bth = [], []
    for i, y in enumerate((3.02, 2.52, 2.02, 1.52, 1.02)):
        o, e = F.frame(fr, (-.0, y), .035); a, b = btn(f"button{i}", o, e, .115, BR, CD); bts.append(a); bth.append(b)
    wood, steel = hanger(T0-.05, 1.95, .62)
    save(CL+"vest", "c02", "Green wool waistcoat on a wooden hanger, drawn in decimetres. Mass: a flat hanging body with a waist and a fuller chest; its front half is wool, its back and lining a satin body a little smaller inside it, so the wool ends in a real edge along the shoulders and sides. Cut: hollow, V neck, deep armholes, two points at the front hem, lap of the front, darts, centre seam. Laid on: two slanted welts over open slits, a strap across the back that runs through a brass buckle and gathers the satin. Added: five brass buttons.",
         T("vest", ["waistcoat", "gilet"], {"Wool": {"material": "wool", "hollow": True}, "Silk_back": {"material": "silk", "hollow": True}, "Brass": "brass", "Wood": "wood", "Steel": "steel"}, mount="wall", setting=["home", "bedroom"]),
         [L("Wool", U("Fronts", [fronts, *bth]), .95), L("Silk_back", U("Back", [lining, tail]), .35), L("Brass", U("Buttons", [*bts, buckle]), .35, 1), L("Wood", U("Hanger", [wood]), .55), L("Steel", U("Hook", [steel]), .3, 1)])


# ================================================================ apron (decimetres)
def apron():
    C, CD, CL2, CI, W = "#c23a36", "#84211f", "#cf4a44", "#a8302d", "#f6f1e6"; t = .11
    rows = [(-.9, 3.55, 1.55, -.95), (2.5, 3.45, 1.50, -.98), (4.9, 3.25, 1.38, -.98), (6.6, 3.05, 1.32, -.96), (9.2, 2.85, 1.25, -.98)]
    form = flat("form", rows, C); F0 = Cloth(form)
    wv = waves(F0, C, ((fr, -2.25, 4.7, .44, -.10, .44), (fr, -1.05, 3.6, .38, -.10, .56), (fr, .25, 2.6, .36, .05, .60), (fr, 1.20, 3.9, .40, .08, .52), (fr, 2.30, 4.6, .44, .12, .44)), -.6)
    ff = folds(F0, C, [("p1", fr, [(2.55, 4.95), (1.8, 5.02), (1.0, 5.35)], .15), ("p2", fr, [(-2.55, 4.95), (-1.85, 5.08), (-1.1, 5.50)], .15), ("p3", fr, [(2.5, 4.75), (1.7, 4.55), (.9, 4.62)], .13), ("p4", fr, [(-2.5, 4.72), (-1.7, 4.48), (-.8, 4.55)], .13), ("n1", fr, [(1.12, 8.0), (.90, 7.3), (.92, 6.6)], .13), ("n2", fr, [(-1.12, 8.0), (-.95, 7.2), (-1.0, 6.4)], .13), ("n3", fr, [(-.95, 7.95), (-.2, 7.66), (.6, 7.80)], .11)], .66)
    full = [*form, *wv, *ff]; F = Cloth(full); inner = {**grp("behind", bigger([*form, *wv], -t, CI)), "mode": "sub"}
    side = lambda e, c: grp("sides", [box("skirt", [2.86-e+2, 2.4, 0], [4, 5.4+2*e, 9], c), box("beyond", [2.98-e+2, 7, 0], [4, 8, 9], c), zc("arm", 3.00, 8.10, 1.62+e, 3.02+e, c), box("over", [3.6-e, 9.0, 0], [4.4, 1.9, 9], c)], mode="sub", blend=.03, **m_)
    trim = lambda e, c: [side(e, c), box("top", [0, 8.10-e+2, 0], [9, 4, 9], c, mode="sub", blend=.03), box("hem", [0, e-2, 0], [9, 4, 9], c, mode="sub", blend=.03), box("rear", [0, 4, -2.90], [12, 12, 4], c, mode="sub")]
    dots = lambda n, base, rise, x0, y0, nx, ny, extra: grp(n, [zc("a", x0, y0, .150, .150, W, 2, 4, repeat=lin(nx, ny, 1, .92, .92, 0)), zc("b", x0+.46, y0+.46, .150, .150, W, 2, 4, repeat=lin(nx, ny, 1, .92, .92, 0)), {**grp("skin", bigger(base, rise, W)), "mode": "intersect", "blend": .010}, *extra])
    PX, PY, PW, PH = .0, 3.10, 3.30, 1.90; pbase = [*form, *wv]; plow = Cloth(bigger(pbase, .075))
    pbox = lambda e, c, **k: box("pocket_area", [PX, PY, 2], [PW+2*e, PH+2*e, 4], c, round=.10 if e <= 0 else 0, **k)
    cloth_dots = dots("Dots", full, .014, 0, 4.07, 7, 10, [pbox(.10, W, mode="sub"), {**grp("behind", bigger([*form, *wv], -.05, W)), "mode": "sub"}, *trim(.10, W)])
    pocket = over_("Pocket", pbase, [pbox(0, C)], .075, C, .035); pdots = dots("Pocket_dots", pbase, .089, 0, 2.92, 5, 3, [{**grp("behind", bigger(pbase, .04, W)), "mode": "sub"}, box("keep", [PX, PY-.20, 2], [PW-.20, PH-.50, 9], W, mode="intersect")])
    phem = over_("Pocket_hem", pbase, [box("h", [PX, PY+PH/2-.13, 2], [PW+.04, .28, 4], CL2)], .110, CL2, .03)
    g = lambda n, p, w=.024, m=8, Q=F, l=.002: Q.line(n, fr, p, w, CD, l, .012, m, mode="sub")
    l_ = [g("hem_line", [(-2.7, .24), (0, .24), (2.7, .24)], .022, 24), g("top_line", [(-1.32, 7.78), (0, 7.78), (1.32, 7.78)], .022, 12), g("pocket_mouth", [(-1.62, PY+PH/2+.045), (0, PY+PH/2+.045), (1.62, PY+PH/2+.045)], .055, 16)]
    for sg in (1, -1): l_ += [g(f"side_line{sg}", [(sg*2.72, .24), (sg*2.72, 1.8), (sg*2.72, 3.4), (sg*2.72, 4.98)], .022, 6), g(f"arm_line{sg}", [(sg*(3.00-1.75*math.cos(a)), 8.10-3.15*math.sin(a)) for a in np.radians((6, 20, 36, 52, 68, 80))], .022, 4)]
    pl = [g("pocket_line", [(-1.54, 3.7), (-1.54, 2.35), (-1.44, 2.25), (0, 2.25), (1.44, 2.25), (1.54, 2.35), (1.54, 3.7)], .022, 9, plow), g("pocket_mid", [(0, 3.72), (0, 3.0), (0, 2.27)], .022, 8, plow)]
    sheet = grp("Sheet", [grp("cloth", full), pocket, phem, *l_, *pl, inner, *trim(0, C)])
    # neck loop: a flat band sewn behind the bib's corners
    z0 = float(F0.at(fr, [(1.12, 7.8)])[0][0][2])-.07
    loop = [ribbon("Neck_loop", [(-1.13, 7.45, z0+.0), (-1.14, 7.95, z0-.01), (-1.10, 8.7, z0-.16), (-.92, 9.45, z0-.42), (-.52, 10.02, z0-.62), (0, 10.20, z0-.70), (.52, 10.02, z0-.62), (.92, 9.45, z0-.42), (1.10, 8.7, z0-.16), (1.14, 7.95, z0-.01), (1.13, 7.45, z0+.0)], .34, C, across=(.0, .35, 1), r=.060, blend=.05)]
    # waist ties: sewn on at the corners, they turn over and hang down, each in its own way
    P = {s_: F0.at(fr, [(s_*2.74, 5.0)])[0][0] for s_ in (1, -1)}; ties = []
    for s_, dy, k in ((1, 0, 1), (-1, -.55, .9)):
        x, y, z = P[s_]; z -= .06; ties.append(ribbon(f"Tie{s_}", [(x-s_*.18, y-.06, z+.04), (x+s_*.12, y+.0, z-.06), (x+s_*.40*k, y-.22, z-.20), (x+s_*.52*k, y-.85, z-.22), (x+s_*.40*k, y-1.75, z-.08), (x+s_*.50*k, y-2.7, z-.16), (x+s_*.34*k, y-3.45-dy*.4, z-.02), (x+s_*.42*k, y-4.15-dy*.55, z-.10)], .34, C, across=(s_*.25, .18, 1), r=.060, blend=.05))
        ties.append(F.line(f"tack{s_}", fr, [(s_*2.60, 5.02), (s_*2.60, 4.88), (s_*2.60, 4.76)], .022, CD, .002, .01, 3))
    save(CL+"apron", "c02", "Red kitchen apron with white dots, drawn in decimetres. Mass: a broad curved form of which only the front skin is kept, so the cloth has one thickness and a plain back; the outline is cut from it: straight skirt, hollowed armholes, level bib. Waves grow downwards from the waist and the hem runs through them; drag lines come from the ties and the neck loop. The dots are discs of the cloth's own surface a hair proud, so they follow the folds. Laid on: big pocket with a turned hem and an open mouth, with its own dots. Added: flat neck loop, two ties that hang from the waist.",
         T("apron", ["pinafore", "cooking apron"], {"Cotton": "cotton"}, mount="wall", setting=["kitchen"]), [L("Cotton", U("Apron", [sheet, cloth_dots, pdots, *loop, *ties]), .9)])


# ================================================================ bib (decimetres)
def bib():
    W, WD, WI, B, BD, Y_, YD, OR, K = "#f5f1e6", "#e3dccb", "#e4ddcb", "#4f86bd", "#35608c", "#f2c33c", "#c9962a", "#e58a35", "#2b2a2c"; t = .15
    rows = [(-.3, 2.20, 1.30, -1.16), (.8, 2.18, 1.30, -1.27), (1.8, 2.16, 1.30, -1.33), (2.7, 2.16, 1.30, -1.38), (3.8, 2.16, 1.30, -1.46)]; form = flat("form", rows, W); F0 = Cloth(form)
    wv = waves(F0, W, ((fr, -.62, 1.5, .26, -.06, .66), (fr, .70, 1.25, .28, .05, .64)), -.3); base = [*form, *wv]; F = Cloth(base)
    # outline: a tongue with round corners below, a ring round the neck above
    def out(e, c): return [zc("ring", 0, 2.36, 1.09+e, 1.00+e, c, 0, 3), box("mid", [0, 1.40, 0], [2*(1.15+e), 1.2, 3], c, blend=.10), zc("low", .33, .82, .82+e, .82+e, c, 0, 3, **m_), box("foot", [0, .82, 0], [.66, 2*(.82+e), 3], c)]
    hole = lambda e, c: zc("neck", 0, 2.45, .60+e, .62+e, c, 0, 9, mode="sub", blend=.02)
    q = []
    k = .44
    for i in range(-4, 5):
        for sg in (1, -1):
            # lines at 45 degrees, clipped to the tongue
            pts = [(x, 1.12+sg*(x-i*k)) for x in np.linspace(-1.3, 1.3, 27)]; ok = [p for p in pts if ((abs(p[0]) < 1.08 and .8 < p[1] < 2.15) or (p[1] <= .8 and (abs(p[0]) < .33 and p[1] > .06 or math.hypot(abs(p[0])-.33, p[1]-.82) < .75))) and math.hypot(p[0]/.68, (p[1]-2.45)/.70) > 1]
            runs = []
            for p in ok:
                if runs and abs(p[0]-runs[-1][-1][0]) < .11: runs[-1].append(p)
                else: runs.append([p])
            for j, r_ in enumerate(runs):
                if len(r_) > 2: q.append(F.line(f"quilt{sg}{i}{j}", fr, [r_[0], *r_[2:-2:3], r_[-1]],   .022, WD, .010, .065, 3, mode="sub"))
    inner = {**grp("behind", bigger(base, -t, WI)), "mode": "sub", "blend": .03}
    cloth = grp("Cloth", [grp("form", base), *q, {**grp("outline", out(0, W)), "mode": "intersect", "blend": .05}, hole(0, W), inner])
    # binding: a tape folded over the edge all the way round, stitched
    E1 = [(.0, .0)]; th = lambda a: math.radians(a); edge = [(.33+.82*math.sin(th(a)), .82-.82*math.cos(th(a))) for a in np.linspace(0, 90, 7)]+[(1.15, 1.2), (1.15, 1.65), (1.14, 1.95)]+[(1.09*math.cos(th(a)), 2.36+1.00*math.sin(th(a))) for a in (0, 15, 30, 45, 60, 75, 90)]
    loop = [(0, .0)]+edge+[(-x, y) for x, y in edge[::-1][1:]]+[(0, .0)]; mid = lambda pts, l=-t/2: F.at(fr, pts, l)[0]
    neck = [(.60*math.sin(a), 2.45-.62*math.cos(a)) for a in np.radians(np.linspace(0, 360, 21))]; bd = []
    for n, pts in (("edge", loop), ("neck", neck)):
        P_ = mid(pts); bd.append(spl(n, [(*p, .106) for p in P_], B))
        s_ = -1 if n == "neck" else 1; c_ = V(0, 1.4 if n == "edge" else 2.45); ins = [(x-(x-c_[0])*.0, y) for x, y in pts]
    Fb = lambda pts, l: F.at(fr, pts, l)[0]
    # appliqued duckling, the plain form's surface a little proud, so the patch lies smooth over the quilting
    DX, DY = .0, .98; e_ = lambda n, x, y, a, b, c, r=0, **k: S("cylinder", n, [DX+x, DY+y, 1], [2*a, 3, 2*b], c, rotate=[90, 0, 0] if not r else None, axis=None if not r else None, **k)
    disc = lambda n, x, y, a, b, c, r=0, **k: grp(n, [S("cylinder", "d", [0, 0, 0], [2*a, 3, 2*b], c, axis="z")], at=[DX+x, DY+y, 1], rotate=[0, 0, r], **k)
    duck = lambda g, c: [disc("body", -.06, -.16, .47+g, .33+g, c, 6), disc("breast", .12, -.10, .30+g, .30+g, c, blend=.06), disc("head", .22, .30, .265+g, .255+g, c, blend=.08), disc("tail", -.47, .06, .20+g, .10+g, c, -38, blend=.06)]
    edge_ = over_("Duck_edge", base, duck(.030, YD), .022, YD, .012); body = over_("Duck", base, duck(0, Y_), .048, Y_, .028)
    wing = over_("Wing", base, [disc("w", -.13, -.13, .24, .15, Y_, -14), disc("w2", -.29, -.05, .13, .075, Y_, -34, blend=.05)], .078, "#f7d264", .03)
    beak = over_("Beak", base, [disc("b", .50, .275, .13, .058, OR, 8), disc("b2", .47, .225, .10, .045, OR, -10)], .066, OR, .02); eye = over_("Eye", base, [disc("e", .285, .365, .038, .046, K)], .072, K, .015)
    feet = over_("Feet", base, [disc("f1", .06, -.52, .11, .045, OR, -4), disc("l1", .02, -.46, .032, .08, OR), disc("f2", -.20, -.51, .11, .045, OR, 4), disc("l2", -.24, -.45, .032, .08, OR)], .034, OR, .015)
    for x in (edge_, body, wing, beak, eye, feet): x["children"].append({**grp("under", bigger(base, -.05, x["children"][0]["children"][0]["children"][0]["color"])), "mode": "sub"})
    stitch = [F.sew("stitch_neck", fr, [(.735*math.sin(a), 2.45-.755*math.cos(a)) for a in np.radians(np.linspace(-62, 62, 7))], BD, .012, .06, .045, .0)]
    # the ring closes at the back of the neck with a popper on a lapped tab
    o, e = F.frame(fr, (.12, 3.215), .07); tab = grp("Tab", [box("t", [0, 0, -.045], [.54, .27, .10], B, round=.75), lathe("popper", [0, 0, .02], [[.10, -.03], [.105, .0], [.085, .030], [.05, .034], [0, .036]], W, rotate=[90, 0, 0])], at=o, rotate=e)
    save(CL+"bib", "c02", "Padded baby bib at true size, standing upright, drawn in decimetres. Mass: a gently waved form of which a front skin of one thickness is kept, soft at its edges; the outline is a tongue with round corners below and a ring round the neck above. Cut: quilting lines in diamonds that sink softly into the padding, neck hole. Laid on: a duckling as an applique, the plain form's surface a little proud in steps: edge, body, wing, beak, eye. Added: blue binding folded over every edge, a lapped tab with a popper that closes the neck loop.",
         T("bib", ["baby bib"], {"Cotton": "cotton"}, mount="surface", setting=["kitchen"]), [L("Cotton", U("Bib", [cloth, edge_, body, wing, beak, eye, feet, *bd, *stitch, tab]), .9)])


# ================================================================ handbag (decimetres)
def handbag():
    C, CD, CL2, ED, TH, BR, BD = "#b06a3c", "#6e3d20", "#bd7746", "#7f4827", "#e0bd8a", "#d0a955", "#80642c"
    H = 2.30; Y0 = .10; dz = lambda y: .66-.26*(y/H)**1.15
    # the bag: a soft wedge, wide at the foot; front and back sheets stand out past the gussets between them
    zr = [(.0, .52), (.25, .665), (.8, .670), (1.5, .555), (2.1, .400), (2.30, .30)]
    prof = lambda g, c, x, n: grp(n, [spl(f"c{i}", [(f*x, Y0+y+(.36 if y == 0 else 0)*0+.0, 0, 1) for y, _ in zr], c) for i, f in enumerate((0,))])
    bodyy = lambda g, w, c, r=.12: [box("block", [0, Y0+H/2, 0], [2*(w+g), H+2*g, 1.34+2*g], c, round=.20), {**poly("wedge", [(-.70-g, -.5), (.70+g, -.5), (.72+g, .55), (.37+g, 2.42), (.30+g, 3.2), (-.30-g, 3.2), (-.37-g, 2.42), (-.72-g, .55)], -(w+g+.02), w+g+.02, c), "rotate": [0, 90, 0], "mode": "intersect", "blend": r},
                                         ball("full", [0, .92, .03], [2.6+2*g, 1.5+2*g, 1.18+2*g], c, blend=.22), ball("full_back", [0, .92, -.03], [2.6+2*g, 1.5+2*g, 1.18+2*g], c, blend=.22)]
    side = lambda g, c: grp("taper", [{**poly("t", [(-1.60-g, 0), (1.60+g, 0), (1.44+g, 2.6), (-1.44-g, 2.6)], -1.2, 1.2, c)}], mode="intersect", blend=.10)
    base = [*bodyy(0, 1.60, C), side(0, C)]; grown = lambda g, c: [*bodyy(g, 1.60, c), side(g, c)]
    B0 = Cloth(base); g_ = lambda Q, n, v, p, w=.018, c=CD, m=4, **k: Q.line(n, v, p, w, c, .002, .010, m, mode="sub", **k)
    gus = [{**grp("gusset", [box("deep", [1.955, 1.25, 0], [1.02, 4, 3], ED, rotate=[0, 0, 3.5]), {**poly("inset", [(-.60, .16), (.60, .16), (.60, .5), (.27, 2.9), (-.27, 2.9), (-.60, .5)], -3, 3, ED), "rotate": [0, 90, 0], "mode": "intersect", "blend": .05}]), "mode": "sub", "blend": .035, **m_}]
    fold = [{**grp("gusset_fold", [spl("v", [(1.50, .55, 0, .02), (1.47, 1.1, 0, .10), (1.42, 1.8, 0, .17), (1.38, 2.6, 0, .20)], ED)]), "mode": "sub", "blend": .12, **m_}]
    sag = [ball("sag_front", [.52, 1.35, 1.02], [1.9, .8, .95], C, mode="sub", blend=.16, rotate=[0, 0, 7]), ball("sag_low", [-.72, .62, 1.12], [1.1, .62, .86], C, mode="sub", blend=.16, rotate=[0, 0, -10]), ball("sag_back", [-.2, 1.25, -1.05], [2.1, .7, .95], C, mode="sub", blend=.16)]
    wr = [B0.line("crease0", fr, [(-1.40, .55), (-1.15, .74), (-.80, .80)], .05, C, .02, .05, 3, fade=True, mode="sub"), B0.line("crease1", fr, [(1.42, .42), (1.18, .60), (.90, .64)], .05, C, .02, .05, 3, fade=True, mode="sub"), B0.line("crease2", bk, [(-1.35, .5), (-1.0, .68), (-.6, .70)], .05, C, .02, .05, 3, fade=True, mode="sub")]
    bag = grp("Bag", [*base, *sag, *wr, *gus, *fold, box("floor", [0, Y0-1, 0], [9, 2, 9], C, mode="sub")])
    # piping where the sheets are sewn to the gussets
    pipe = []
    for v, nm in ((fr, "f"), (bk, "b")):
        up_ = [(1.505, 2.24), (1.525, 1.95), (1.545, 1.5), (1.565, 1.0), (1.575, .60), (1.535, .38), (1.40, .27), (1.20, .25)]; P_ = B0.at(v, [*[(x-.085, y) for x, y in up_], *[(-(x-.085), y) for x, y in up_[::-1]]], -.012)[0]; pipe.append(spl("piping_"+nm, [(*p, .042) for p in P_], ED))
    # flap: from the back over the top and down the front, its lower edge a shallow curve
    soft = [*base, *[dict(x) for x in sag]]
    fo = lambda e: grp("flap", [grp("front", [box("b", [0, 2.0, 1.4], [2*(1.37+e), 2*(1.02+e), 3.0], CL2), zc("curve", 0, 3.02, 2.62+e, 2.06+e, CL2, 1.4, 3.2, mode="intersect", blend=.10)]), box("rear", [0, 2.7, -.9], [2*(1.37+e), 1.3+2*e, 2.04], CL2)])
    big = grown(.075, CL2); flap = grp("Flap", [fo(0), {**grp("skin", big), "mode": "intersect", "blend": .04}, {**grp("in", grown(-.03, CD)), "mode": "sub"}]); B1 = Cloth(big)
    lipx = lambda x, e=0: 3.02-(2.06+e)*math.sqrt(max(0, 1-(x/(2.62+e))**2)); xs = np.linspace(-1.27, 1.27, 9)
    stitches = [B1.sew("flap_stitch", fr, [(-1.27, 2.10), (-1.27, 1.75), (-1.26, lipx(1.26)+.13), *[(x, lipx(x)+.10) for x in xs[1:-1]], (1.26, lipx(1.26)+.13), (1.27, 1.75), (1.27, 2.10)], TH, .014, .075, .055, .003)]
    stitches += [g_(B0, "back_pocket", bk, [(-1.05, 1.62), (0, 1.66), (1.05, 1.62)], .030, CD, 6)]
    stitches += [B1.sew("flap_back_stitch", bk, [(-1.27, 2.16), (0, 2.16), (1.27, 2.16)], TH, .014, .075, .055, .003)]
    # handle: a rolled arch, its ends folded round rings, the rings held by tabs on the top
    ht = float(B1.at(dn, [(.80, 0)])[0][0][1]); rx, ry = .86, ht+.125
    hd = [(rx, ry+.13, 0, .075), (rx+.02, ry+.32, 0, .098), (rx-.02, ry+.62, .0, .112), (rx-.24, ry+.90, .0, .118), (rx*.36, ry+1.07, .0, .120), (0, ry+1.12, 0, .120)]; path = hd+[(-x, y, z, r) for x, y, z, r in hd[::-1][1:]]; TT = Tube(path)
    handle = [spl("arch", path, CL2), *[put(f"wrap{sg}", basis(TT.dir(u), (0, 0, 1)), TT.at(u)[:3], [cyl("w", [0, 0, 0], .128, .22, ED, round=.22), cyl("l", [0, .075*sg, 0], .4, .008, CD, mode="seam", blend=.010)]) for sg, u in ((1, .925), (-1, .075))],
              spl("seam_in", [(*TT.on(u, 90, .0)[0], .016) for u in np.linspace(.13, .87, 15)], CD, .008, mode="sub"),
              *[grp(f"eye{sg}", [box("e", [0, 0, 0], [.17, .20, .19], ED, round=.55), cyl("h", [0, -.045, 0], .044, 1, CD, axis="x", mode="sub")], at=[sg*rx, ry+.105, 0]) for sg in (1, -1)]]
    brass = [grp(f"Ring{sg}", [spl("r", [(.125*math.sin(a)*1.05, .118*math.cos(a), 0, .031) for a in np.linspace(0, 2*math.pi, 13)], BR)], at=[sg*rx, ry, 0]) for sg in (1, -1)]
    tabs = []
    for sg in (1, -1):
        for v, zz in ((fr, 1), (bk, -1)):
            tabs.append(grp(f"Tab{sg}{zz}", [grp("where", [grp("t", [box("b", [0, 2.40, zz*1.0], [.34, .74, 2.0], ED), zc("tip", 0, 2.04, .17, .17, ED, zz*1.0, 2.0)], at=[sg*rx, 0, 0])]), {**grp("skin", grown(.130, ED)), "mode": "intersect", "blend": .025}])); tabs[-1]["children"].append({**grp("in", grown(-.02, CD)), "mode": "sub"})
            o, e = Cloth(grown(.13, C)).frame(v, (sg*rx, 2.06), 0); brass.append(lathe(f"rivet{sg}{zz}", o, [[.05, -.05], [.052, .008], [.040, .022], [.020, .030], [0, .032]], BR) | {"rotate": euler(rot(e)@rot([90, 0, 0]))})
        tabs.append(grp(f"Tab_loop{sg}", [cyl("o", [0, 0, 0], .088, .30, ED, axis="x", round=.15), cyl("i", [0, 0, 0], .036, 1, CD, axis="x", mode="sub")], at=[sg*rx, ry-.112, 0]))
    # turn clasp: plate and knob on the flap
    o, e = B1.frame(fr, (0, lipx(0)+.30), .0); brass.append(grp("Clasp", [box("plate", [0, 0, 0], [.50, .32, .07], BR, round=.35), box("inner", [0, 0, .04], [.38, .20, .02], BD, mode="seam", blend=.012), cyl("neck", [0, 0, .05], .055, .12, BD, axis="z"), box("knob", [0, 0, .115], [.115, .29, .07], BR, round=.6), *[ball(f"screw{s_}", [s_*.195, 0, .036], [.05, .05, .03], BD) for s_ in (1, -1)]], at=o, rotate=e))
    brass += [grp("Feet", [lathe("foot", [1.25, 0, .42], [[.05, 0], [.085, .022], [.105, .06], [.105, .10], [.07, .16]], BR, mirror="xz")])]
    save(CL+"handbag", "c02", "Tan leather handbag, drawn in decimetres. Mass: a soft wedge, wide at the foot and narrow at the top, a little fuller low down where its contents would sit; the leather sags in shallow hollows. Cut: gussets set back between front and back sheet with a fold that lets the bag open, creases at the corners, stitch lines, slip pocket behind. Laid on: a flap from the back over the top and down the front with a curved lower edge and separate stitches, tabs. Added: piping round both sheets, rolled handle with wrapped ends on two brass rings, turn clasp, rivets, four feet.",
         T("handbag", ["purse", "bag"], {"Leather": {"material": "leather", "hollow": True}, "Leather_handle": "leather", "Brass": "brass"}, mount="surface", setting=["home"]),
         [L("Leather", U("Bag", [bag, *pipe, flap, *stitches, *tabs]), .5), L("Leather_handle", U("Handle", handle), .5), L("Brass", U("Fittings", brass), .3, 1)])


# ================================================================ sunglasses (centimetres)
def sunglasses():
    C, CD, CL2, G, GD, ST, SD = "#93532f", "#54301a", "#a05c36", "#383432", "#1c1b1a", "#c6c9cc", "#7b7f84"; cx, cy = 3.38, 2.42; RC = 15.0
    zf = lambda x, z1=0: z1-RC+math.sqrt(RC*RC-x*x); HX, HY = 6.95, cy+2.06; zh = zf(HX)
    # lens outline: a soft square, narrower below; everything on the front is this outline grown
    def eye(e, c, z=0, l=4): return grp("eye", [box("sq", [0, 0, 0], [5.10+2*e, 4.25+2*e, max(l, 4.6+2*e)], c, round=.66), S("cylinder", "low", [-.12, .62, 0], [6.1+2*e, 9, 5.50+2*e], c, axis="z", mode="intersect", blend=.45)], at=[cx, cy, z], rotate=[0, 0, 4])
    # the face curve: a shell round an upright axis
    def curved(z1, th_, c): return [cyl("o", [0, 2.6, z1-RC], RC, 6.6, c), cyl("i", [0, 2.6, z1-RC], RC-th_, 8, c, mode="sub")]
    region = lambda c: grp("region", [eye(.38, c), {**grp("brow", [box("b", [0, 0, 0], [6.1, 1.10, 5], c, round=.45)], at=[cx+.88, cy+1.93, 0], rotate=[0, 0, 4]), "blend": .40}], **m_)
    bridge = grp("bridge", [box("bar", [0, cy+.92, 0], [2.2, 1.12, 5], C, round=.1), zc("nose", 0, cy-.75, 1.02, 1.52, C, 0, 6, mode="sub", blend=.15), zc("dip", 0, cy+2.95, 1.5, 1.62, C, 0, 6, mode="sub", blend=.2)], blend=.30)
    front = grp("Front", [grp("where", [region(C), bridge]), {**grp("shell", curved(0, .46, C)), "mode": "intersect", "blend": .10}, {**grp("holes", [eye(-.03, CD)], **m_), "mode": "sub", "blend": .05}, {**grp("bevel_line", [eye(.20, CD)], **m_), "mode": "seam", "blend": .0} if False else box("under", [0, -3, 0], [20, 5.6, 20], C, mode="sub", blend=.02), {**grp("ends", [box("e", [HX+.12, HY, zh-.40], [.62, 1.12, .86], C, round=.30)], **m_), "blend": .14}])
    lens = grp("Lenses", [grp("where", [eye(.05, G)], **m_), {**grp("shell", curved(-.15, .19, G)), "mode": "intersect", "blend": .02}])
    zf = lambda x, z1=0: z1-RC+math.sqrt(RC*RC-x*x)
    pads = grp("Nose_pads", [spl("pad", [(.50, cy+.50, zf(1)-.42, .17), (.56, cy-.05, zf(1)-.66, .27), (.80, cy-.75, zf(1)-.54, .21)], C), ], **m_)
    # arms: a cord cut flat on both sides, deep at the hinge, thin before the ear, then hooked down
    arm_ = [(0, 0, -.35, .60), (0, -.02, -1.6, .54), (0, -.10, -4.5, .43), (0, -.22, -8.0, .37), (0, -.42, -10.2, .39), (0, -1.10, -11.9, .43), (0, -2.70, -13.3, .47), (0, -4.03, -14.1, .43)]
    slab = box("flat", [0, -1.9, -7.3], [.36, 6.0, 15.6], C, mode="intersect", blend=.10)
    temple = grp("Temple", [spl("arm", arm_, C), slab, box("mitre", [0, 0, .20], [2, 3, .6], C, mode="sub", blend=.02), S("cylinder", "line", [0, 0, 0], [.01, .01, .01], CD) if False else spl("inlay", [(.19, .0, -2.6, .045), (.19, -.06, -4.2, .045), (.19, -.14, -6.2, .045)], CD, .02, mode="sub")], at=[HX+.10, HY, zh-.32], rotate=[0, -1.6, 0])
    # hinge: three knuckles round a pin, screwed to end piece and arm; two small studs on the front
    hz = zh-.58; hx = HX-.20; hinge = grp("Hinge", [cyl("k", [hx-.06, HY, hz], .135, .84, ST, round=.12), *[box(f"gap{i}", [hx-.06, HY+y, hz], [.6, .035, .6], SD, mode="sub") for i, y in enumerate((.14, -.14))], cyl("pin", [hx-.06, HY, hz], .06, .92, SD), box("leaf", [hx-.01, HY, hz-.62], [.10, .52, 1.10], ST, round=.2), box("leaf_front", [hx-.30, HY, hz+.20], [.62, .52, .12], ST, round=.2), *[ball(f"screw{i}", [hx-.06, HY, hz-z], [.06, .17, .17], SD) for i, z in enumerate((.55, .92))]], **m_)
    studs = grp("Studs", [ball(f"s{i}", [6.50, HY+y-.10, zf(6.50)+.0], [.20, .20, .13], ST) for i, y in enumerate((.20, -.20))], **m_)
    k = .01; tl = [0, 0, 0]
    save(CL+"sunglasses", "c02", "Folding sunglasses at true size with the arms open, standing on the rims and the tips of the arms; drawn in centimetres. Mass: a front cut from a shell round an upright axis, so it curves round the face; its outline is the lens shape grown, with a stronger brow, corner pieces and a keyhole bridge. Cut: the two lens holes, a thin inlay line on the arms. The lenses are a second, darker shell set back in the holes. The arms are tapering cords cut flat on both sides, thin before the ear and hooked down behind it. Added: nose pads, steel hinges with three knuckles, a pin, leaves and screws, two studs on each corner.",
         T("sunglasses", ["shades", "glasses"], {"Plastic": "plastic", "Clear_glass": "clear_glass", "Steel_hinges": "steel"}, mount="surface", setting=["home"]),
         [L("Plastic", U("Frame", [front, pads, grp("Temples", [temple], **m_)], .01), .25), L("Clear_glass", U("Lenses", [lens], .01), .08), L("Steel_hinges", U("Hinges", [hinge, studs], .01), .3, 1)])


# ================================================================ wool hat (decimetres)
def wool_hat():
    C, CD, CI, W, WD, R_, RD, P1, P2 = "#3f7396", "#27506c", "#325f7e", "#efe6d2", "#b9ad94", "#c4483f", "#8a2f2a", "#f1e9d8", "#ddd1b8"; g = np.random.default_rng(57)
    dome = [(1.045, .20), (1.075, .60), (1.075, .95), (1.02, 1.30), (.90, 1.60), (.70, 1.84), (.44, 1.99), (.20, 2.05), (0, 2.06)]
    crown = lathe("crown", [0, 0, 0], [[r, y] for r, y in dome], C); ys, rs = [p[1] for p in dome], [p[0] for p in dome]
    # a point on the dome: u runs from the cuff to the top, a is the angle to the middle of the repeated strip
    c_ = curve([(r, y, 0, 0) for r, y in dome], 8)[:, :2]; c_ = c_[np.r_[True, np.linalg.norm(np.diff(c_, axis=0), axis=1) > 1e-6]]; l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))]; l_ /= l_[-1]
    def on(u, a, lift):
        r, y = np.interp(u, l_, c_[:, 0]), np.interp(u, l_, c_[:, 1]); d = V(np.interp(min(1, u+.02), l_, c_[:, 0])-np.interp(max(0, u-.02), l_, c_[:, 0]), np.interp(min(1, u+.02), l_, c_[:, 1])-np.interp(max(0, u-.02), l_, c_[:, 1])); d /= np.linalg.norm(d); r, y = r+d[1]*lift, y-d[0]*lift; return (r*math.sin(a), y, r*math.cos(a))
    N = 7; half = math.pi/N; strip = []; U0, U1 = .12, .93
    for s_ in (0, 1):       # a cable: two cords that change places, narrower as the strip narrows
        pts = []; m = 17
        for i in range(m):
            t = i/(m-1); u = .225+(U1-.225)*t; ph = 2*math.pi*2.0*t+math.pi*s_; k = max(.30, np.interp(u, l_, c_[:, 0])/1.075); pts.append((*on(u, half*.30*math.sin(ph), .012+.040*math.cos(ph)*k-.075*max(0, 1-t/.13)), .085*k*min(1, .60+3.2*t)))
        strip.append(spl(f"cable{s_}", pts, C, .02))
    for i, (a, r) in enumerate(((.62, .034), (.86, .034), (-.62, .034), (-.86, .034))): strip.append(spl(f"rib{i}", [(*on(u, half*a, .006), max(.012, r*max(.35, np.interp(u, l_, c_[:, 0])/1.075))) for u in np.linspace(U0, .95, 8)], C, .012))
    for i, a in enumerate((.48, .74, 1.0, -.48, -.74)): strip.append(spl(f"purl{i}", [(*on(u, half*a, .012), max(.010, .020*max(.5, np.interp(u, l_, c_[:, 0])/1.075))) for u in np.linspace(U0, .90, 7)], CD, .010, mode="sub"))
    top = grp("Crown", [crown, grp("Strips", [grp("cloth", strip[:6])], repeat=rad(N, 0)), grp("Purls", [grp("lines", [{**x, "mode": None} for x in strip[6:]])], repeat=rad(N, 0), mode="sub", blend=.012)])
    # cuff: the edge turned up, a thick soft band with ribs; the stripes are the band itself a hair proud
    cp = lambda e: [[1.06, .0], [1.135+e, .035], [1.175+e, .14], [1.185+e, .40], [1.180+e, .66], [1.150+e, .77], [1.09, .80], [1.02, .815]]
    ribs = lambda n, c: grp(n, [grp("rib", [spl("r", [(0, -.04, 1.06, .036), (0, .02, 1.160, .036), (0, .14, 1.208, .036), (0, .42, 1.216, .036), (0, .66, 1.210, .036), (0, .78, 1.150, .036), (0, .86, 1.06, .034)], c)])], repeat=rad(44, 0), mode="sub", blend=.030)
    cuff = grp("Cuff", [lathe("band", [0, 0, 0], cp(0), C), ribs("ribs", CD)])
    band = lambda n, y0, y1, c, d: grp(n, [lathe("band", [0, 0, 0], cp(.006), c), box("where", [0, (y0+y1)/2, 0], [2.6, y1-y0, 2.6], c, mode="intersect", blend=.010), ribs("ribs", d), cyl("core", [0, .4, 0], 1.10, 2, d, mode="sub")])
    ins = lathe("inside", [0, 0, 0], [[1.03, -.30], [1.005, .02], [.985, .20], [.985, .95], [.93, 1.28], [.81, 1.55], [.62, 1.77], [.38, 1.90], [0, 1.95]], CI, mode="sub"); inr = grp("inside_ribs", [grp("r", [spl("r", [(0, -.1, 1.0, .018), (0, .4, .985, .018), (0, .95, .985, .018), (0, 1.55, .81, .014)], CD)])], repeat=rad(24, 0), mode="sub", blend=.012)
    # pom-pom: tufts of yarn from one middle, each clump with its own length and lean
    pc = V(0, 2.50, 0); pom = [ball("heart", R(pc), .86, P2)]; n = 170
    for i in range(n):
        y = 1-2*(i+.5)/n; a = i*math.pi*(3-math.sqrt(5)); d = unit(V(math.sqrt(1-y*y)*math.cos(a), y, math.sqrt(1-y*y)*math.sin(a))+g.normal(0, .05, 3)); s_ = unit(np.cross(d, g.normal(0, 1, 3))); l = .520+g.uniform(-.030, .035); w = g.uniform(.058, .074)
        if d[1] < -.80: continue
        pom.append(spl(f"tuft{i}", [(*(pc+d*.34), w*.85), (*(pc+d*l*.84+s_*.012), w), (*(pc+d*l+s_*g.uniform(.01, .045)-V(0, .012, 0)), w*.62)], P1 if g.random() < .7 else P2, .008))
    hat = grp("Hat", [top, cuff, band("Stripe_white", .24, .36, W, WD), band("Stripe_red", .40, .52, R_, RD), band("Stripe_white2", .56, .68, W, WD), ins, inr])
    save(CL+"wool_hat", "c02", "Knitted wool hat with a pom-pom, hollow, drawn in decimetres. Mass: a soft dome turned as one profile. The knitting is one strip repeated seven times round: a cable of two cords that change places and grow thinner towards the top, ribs beside it, sunken lines between. The turned-up cuff is a thick soft band with ribs cut all round and three stripes that are the band itself a hair proud. Cut: the hollow, ribbed inside. Added: a big pom-pom of some hundred and sixty tufts of yarn from one middle, each with its own length and lean.",
         T("wool_hat", ["beanie", "bobble hat", "winter hat"], {"Wool": "wool"}, mount="surface", setting=["home"], sockets={"worn": {"fits": "head", "at": [0, .02, 0], "size": .200}}), [L("Wool", U("Wool_hat", [hat, grp("Pom_pom", pom)]), .95)])


# ================================================================ top hat (decimetres)
def top_hat():
    B, BD, BL, SB, SBD, RE, RD, IV, IVD, LE = "#3a3c46", "#202127", "#40424d", "#2a2b33", "#17181c", "#c03038", "#861f27", "#e9e0cc", "#b9ae97", "#8a5a36"; oz = .11
    RB = 3.10; Y = .016      # the brim is a sheet bent round an axis that runs from front to back: low in front and behind, high at the sides
    two = lambda n, prof, c, bl=.20: [lathe(n, [0, 0, z], prof, c, blend=b) for z, b in ((oz, 0), (-oz, bl))]
    cr = [[.985, -.1], [.975, .22], [.945, .62], [.930, 1.05], [.950, 1.46], [.995, 1.82], [1.012, 1.97], [.998, 2.04], [.945, 2.075], [.6, 2.09], [0, 2.095]]
    crown = grp("crown", [*two("wall", cr, B), ball("tip_dip", [0, 2.42, 0], [2.6, .76, 2.8], BL, mode="sub", blend=.07), box("tip_line", [0, 1.975, 0], [2.6, .012, 2.8], BD, mode="seam", blend=.022), S("cylinder", "foot", [0, Y+RB, 0], [2*RB-.03, 3.1, 2*RB-.03], B, axis="z", mode="intersect")])
    bend = lambda n, r, l, c, **k: S("cylinder", n, [0, Y+RB, 0], [2*r, l, 2*r], c, axis="z", **k)
    plate = grp("Brim", [S("cylinder", "plan", [0, .45, 0], [3.02, 1.1, 3.27], B), {**grp("sheet", [bend("o", RB, 3.35, B), bend("i", RB-.075, 3.42, B, mode="sub")]), "mode": "intersect", "blend": .015}])
    yb = lambda x, r=RB: Y+RB-math.sqrt(r*r-x*x)
    # rolled edge: bound in silk, curled up and in at the sides
    edge = []
    for a in np.linspace(0, 2*math.pi, 25):
        s_ = abs(math.sin(a))**2.2; x, z = (1.500-.02*s_)*math.sin(a), 1.630*math.cos(a); y = yb(x)+.036; k_ = .052+.050*s_; edge.append((x-math.copysign(.045*s_, x), y+.045*s_, z, k_))
    # band of red silk that follows the brim, in two soft pleats, and a flat bow at the side
    cg = lambda e, c: two("skin", [[r+e, y] for r, y in cr[:6]], c)
    zone = lambda y0, y1, c: grp("zone", [bend("low", RB-.075-y0, 3.1, c), bend("high", RB-.075-y1, 3.3, c, mode="sub"), box("half", [0, .60, 0], [2.5, 1.4, 2.8], c, mode="intersect")])
    band = grp("Band", [zone(.0, .40, RE), {**grp("skin", cg(.040, RE)), "mode": "intersect", "blend": .025}, *[{**grp(f"pleat{i}", [bend("p", RB-.075-y, 3.2, RD)]), "mode": "seam", "blend": .018} for i, y in enumerate((.135, .27))], {**grp("core", cg(-.02, RD)), "mode": "sub"}])
    az = 58; M = rot([0, az, 0]); r_ = 1.02+oz*math.cos(math.radians(az))**2; bx = V(r_*math.sin(math.radians(az)), 0, r_*math.cos(math.radians(az))); by = yb(bx[0])+.075+.235
    wing = grp("wings", [{**poly("wing", [(.03, .10), (.46, .205), (.49, .17), (.49, -.17), (.46, -.205), (.03, -.10)], -.045, .045, RE), "blend": .02}, spl("tuck", [(.09, .02, .05, .022), (.24, .05, .055, .018), (.36, .065, .055, .010)], RD, .015, mode="sub"), spl("tuck2", [(.09, -.03, .05, .020), (.22, -.06, .055, .016), (.33, -.08, .055, .010)], RD, .015, mode="sub")], **m_)
    under = grp("under", [{**poly("wing", [(.0, .12), (.55, .15), (.50, .0), (.55, -.15), (.0, -.12)], -.02, .03, RD)}, ] , **m_)
    # the bow lies against the round crown: its wings lean back
    side = lambda sg: grp(f"side{sg}", [{**poly("wing", [(0, .10), (.46*sg, .200), (.495*sg, .165), (.495*sg, -.165), (.46*sg, -.200), (0, -.10)], -.040, .040, RE)}, {**ball("pad", [.27*sg, 0, 0], [.62, .50, .17], RE), "mode": "intersect", "blend": .02} if False else spl("tuck", [(.10*sg, .02, .043, .020), (.24*sg, .05, .043, .016), (.36*sg, .065, .043, .010)], RD, .015, mode="sub"), spl("tuck2", [(.10*sg, -.03, .043, .018), (.22*sg, -.06, .043, .014), (.33*sg, -.08, .043, .010)], RD, .015, mode="sub"), {**poly("back", [(0, .13), (.56*sg, .165), (.51*sg, .0), (.56*sg, -.165), (0, -.13)], -.085, -.035, RD)}], rotate=[0, 15*sg, 0])
    bow = grp("Bow", [side(1), side(-1), box("knot", [0, 0, .015], [.17, .27, .15], RE, round=.45), box("knot_line", [.03, 0, .09], [.014, .20, .03], RD, mode="sub", blend=.01)], at=R(bx+V(0, by, 0)+V(math.sin(math.radians(az)), 0, math.cos(math.radians(az)))*.075), rotate=[0, az, 0], size=.90)
    # inside: leather sweatband, ivory lining with a round tip
    inner = lambda e, c, top=1.94: two("bore", [[.895+e, -.6], [.895+e, .55], [.885+e, .90], [.900+e, 1.46], [.935+e, top-.06], [.90+e, top]], c)
    felt = grp("Hat", [plate, crown, {**grp("bore", inner(.0, BD)), "mode": "sub"}])
    lining = grp("Lining", [*[{**x, "profile": [[p[0], max(p[1], .36)] if i else [p[0], .34] for i, p in enumerate(x["profile"])]} for x in inner(.012, IV, 1.952)], {**grp("in", inner(-.030, IV, 1.905)), "mode": "sub"}, grp("pleats", [grp("p", [box("l", [0, 1.12, .93], [.012, 1.40, .20], IVD)])], repeat=rad(16, 0), mode="sub", blend=.012)])
    sweat = grp("Sweatband", [*[{**x, "profile": [[p[0], y] for p, y in zip(x["profile"], (.05, .20, .32, .42, .46, .47))]} for x in inner(.0, LE)], {**grp("in", [S("cylinder", "c", [0, .3, z], [2*.845, 3, 2*.845], LE, blend=.2 if z < 0 else 0) for z in (oz, -oz)]), "mode": "sub"}, {**box("fold", [0, .415, 0], [2.4, .008, 2.4], BD), "mode": "seam", "blend": .012}, S("cylinder", "foot", [0, Y+RB, 0], [2*RB-.08, 2.6, 2*RB-.08], LE, axis="z", mode="intersect")])
    save(CL+"top_hat", "c02", "Black felt top hat, hollow, drawn in decimetres. Mass: a tall crown, two turned profiles a little apart so that it is longer than wide, slightly waisted and wider at the tip, which is sunk in a shallow dish. The brim is a sheet bent round an axis from front to back, so it dips in front and behind and rises at the sides; its edge curls up and in there and is bound in silk. Cut: hollow, seam under the tip. Laid on: a red silk band in soft pleats that follows the brim, with a flat bow at the side. Inside: leather sweatband and pleated ivory lining.",
         T("top_hat", ["magician hat", "hat"], {"Felt": "felt", "Silk": "silk", "Leather_sweatband": "leather"}, mount="surface", setting=["home"], sockets={"worn": {"fits": "head", "at": [0, .04, 0], "size": .179}}),
         [L("Felt", U("Hat", [felt]), .7), L("Silk", U("Silk", [spl("binding", edge, SB), band, bow, lining]), .35), L("Leather_sweatband", U("Sweatband", [sweat]), .6)])


NAMES = ("raincoat", "overalls", "vest", "apron", "bib", "handbag", "sunglasses", "wool_hat", "top_hat")
if __name__ == "__main__":
    for n in sys.argv[1:] or NAMES: globals()[n]()
