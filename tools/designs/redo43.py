"""REDO 43: sneaker, backpack, jacket, jeans, t-shirt, sock, glove, spinach.
Usage: python tools/designs/redo43.py [name ...]   (writes the candidate; no name: all)
Clothes are drawn in decimetres inside one group with `size` per layer: masses of an empty form, a skin of cloth round them."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Coat, Tube, snap
from he01 import rot, euler, R, curve
from redo18 import Cloth, over_, button4, ovals
from redo10 import poly
m_ = dict(mirror="x")
CL, FO = "everyday/props/clothing/", "food/props/food/"
def U(n, k, s=.1, at=(0, 0, 0)): return [grp(n, k, size=s, at=list(at))]
def cutbox(n, c, y0=None, y1=None, **k):
    """Everything below y0 or above y1 taken away."""
    return box(n, [0, y0-10 if y1 is None else y1+10, 0], [40, 20, 40], c, mode="sub", **k)
def wall(inner, t, c, n="hollow"): return {**grp(n, bigger(inner, -t, c)), "mode": "sub"}
def folds(F, c, rows, flat=.62, bl=.9):
    """Soft raised folds: (name, view, points, width)."""
    return [F.line(n, v, p, w, c, -w*flat, w*bl, 3, fade=True) for n, v, p, w in rows]
def dents(F, c, rows, deep=.45):
    """Soft hollows between folds: (name, view, points, width)."""
    return [F.line(n, v, p, w, c, w*(1-deep), w*1.1, 3, fade=True, mode="sub") for n, v, p, w in rows]


# ================================================================ sneaker (decimetres)
def sneaker():
    M, MD, G, GD, CO, CD, IN, SO, SD, OU, OD, LA = "#4f7f9a", "#335a70", "#dfe3e2", "#aeb6b8", "#e2694a", "#a84530", "#c9d3d6", "#f1ede2", "#b3ac9b", "#c98d55", "#9a6638", "#f7f5ee"; t = .085
    # last: heel and ankle as two upright columns, the instep falls away to a low round toe
    heel = [spl("heel", [(0, 1.45, -1.02, .315), (0, 1.15, -1.03, .330), (0, .80, -.99, .375), (0, .45, -.98, .400)], M), spl("ankle", [(0, 1.45, -.52, .335), (0, 1.15, -.50, .355), (0, .80, -.48, .395), (0, .45, -.46, .400)], M, .35)]
    foot = [spl("instep", [(0, 1.02, -.28, .350), (.005, .835, .16, .380), (.015, .650, .57, .385), (.02, .520, .93, .320)], M, .30), ball("toe", [.015, .500, 1.00], [.90, .60, .98], M, blend=.22), ball("tread", [.02, .46, .62], [1.09, .70, 1.45], M, blend=.22), box("waist", [-.01, .50, -.25], [.84, .74, 1.30], M, round=.8, blend=.22)]
    base = [*heel, *foot]; F = Cloth(base); rt, lt, bk = F.rt, F.lt, F.bk; sd = lambda sg: rt if sg > 0 else lt
    up = F.el((0, 1.0, .30), 62)
    mouth = lambda e, c, w=6: S("cylinder", "mouth", [0, 2.22, -.70], [2*(1.17+e), w, 2*(1.17+e)], c, axis="x")
    # second cloths on the last
    toe = over_("Toe_cap", foot, [S("cylinder", "c", [.01, .6, 1.62], [1.50, 4, 1.60], G)], .034, G, .025)
    counter = over_("Counter", base, [grp("k", [S("cylinder", "c", [0, .30, -1.45], [1.60, 4, 1.80], G, axis="x"), box("low", [0, .2, -1.62], [4, .9, 1.9], G, blend=.1)])], .034, G, .025)
    stay = over_("Eyestay", base, [F.line("s", up, [(0, .62), (0, .30), (0, 0), (0, -.24), (0, -.44)], .40, G, 0, 0, 3)], .036, G, .025)
    side = [over_(f"Side_panel{sg}", base, [grp("p", [S("cylinder", "front", [sg*-1.02, .30, 0], [3.0, 6, 2.7], G, axis="z"), S("cylinder", "rear", [sg*-1.10, .10, 0], [2.0, 9, 2.5], G, axis="z", mode="sub"), box("top", [0, .5, 0], [3, 1.4, 5], G, mode="intersect")], rotate=[0, 90*sg, 0], at=[sg*2.5, 0, 0])], .030, G, .025) for sg in (1, -1)]
    slot = F.line("slot", up, [(0, .75), (0, .30), (0, 0), (0, -.20), (0, -.33)], .155, MD, .03, .02, 3, mode="sub")
    collar = grp("Collar", [over_("pad", heel, [grp("rim", [mouth(.24, CO, 3)])], .052, CO, .10)])
    tabF = Cloth(bigger(base, .05)); tab = over_("Heel_tab", base, [grp("w", [box("b", [0, 1.10, -1.6], [.27, .74, 1.2], CO, round=.25)])], .088, CO, .03)
    hollow = wall(base, t, IN); hollow["children"].append(box("floor", [0, -1.42, 0], [8, 4, 8], IN, mode="sub"))
    mth = {**mouth(0, CO), "mode": "sub", "blend": .055}
    low = cutbox("low", M, .30)
    # panel edges stitched as sunken lines, creases over the ball of the foot
    Gc = Cloth(bigger(base, .034)); ln = lambda n, Q, v, p, c, w=.0145: Q.line(n, v, p, w, c, .003, .008, 4, mode="sub")
    sew = [ln("cap_line", Gc, F.dn, [(-.40, 1.03), (-.26, .93), (0, .885), (.27, .93), (.42, 1.03)], GD)]
    for sg in (1, -1):
        sew += [ln(f"counter_line{sg}", Gc, sd(sg), [(-.83, .52), (-.865, .74), (-.97, .92)], GD), ln(f"stay_line{sg}", Gc, up, [(sg*.335, .36), (sg*.335, .10), (sg*.325, -.20), (sg*.24, -.52), (0, -.72)], GD), ln(f"quarter{sg}", F, sd(sg), [(.74, .42), (.69, .56), (.56, .70), (.42, .80)], MD, .018)]
    crease = [F.line(f"crease{i}", F.dn, p, w, M, w*.5, w*1.2, 3, mode="sub", fade=True) for i, (p, w) in enumerate((([(-.40, .56), (-.05, .60), (.36, .53)], .040), ([(-.38, .40), (0, .45), (.38, .36)], .032)))]
    upper = grp("Upper", [*base, *crease, *side, toe, counter, stay, collar, tab, *sew, slot, hollow, mth, low], blend=.02)
    # tongue: a padded strip that stands out of the throat
    ts = lambda x, w, d=0: [(x, 1.52, -.23+d, .075*w), (x, 1.36, -.165+d, .098*w), (x, 1.17, -.02+d, .105*w), (x*.95, 1.015, .20+d, .100*w), (x*.8, .90, .44+d, .085*w)]
    tongue = grp("Tongue", [spl("mid", ts(0, 1), M), *[spl(f"wing{sg}", [(sg*.17, 1.50, -.27, .070), (sg*.19, 1.35, -.215, .088), (sg*.19, 1.155, -.065, .095), (sg*.17, .985, .15, .09), (sg*.12, .88, .40, .075)], M, .09) for sg in (1, -1)], spl("rim", [(-.20, 1.515, -.285, .062), (0, 1.555, -.235, .062), (.20, 1.515, -.285, .062)], CO, .02)])
    # eyelets are holes with a flat ring; laces cross and end in a bow
    ys, xw = (.365, .215, .065, -.085, -.225, -.355), (.235, .240, .242, .240, .232, .215); G3 = Cloth(bigger(base, .036)); eye, E = [], {}
    for i, (y, x) in enumerate(zip(ys, xw)):
        for sg in (1, -1):
            o, e = G3.frame(up, (sg*x, y)); E[i, sg] = V(o), rot(e)[:, 2]
            eye.append(grp(f"eyelet{i}{sg}", [cyl("ring", [0, 0, 0], .058, .034, GD, axis="z", round=.3), cyl("bore", [0, 0, .02], .034, .06, MD, axis="z", mode="sub")], at=o, rotate=e))
    cr, lace = .034, []
    for i in range(5):
        for sg in (1, -1):
            a, na = E[i+1, sg]; b, nb = E[i, -sg]; nm = unit(na+nb); hi = .072 if (sg > 0) == (i % 2 == 0) else .012; q = lambda f, l: a+(b-a)*f+nm*l
            lace.append(spl(f"lace{i}{sg}", [(*(a-na*.045), cr), (*(a+na*.040+(b-a)*.05), cr), (*q(.28, .062+hi*.5), cr), (*q(.5, .060+hi), cr), (*q(.72, .062+hi*.5), cr), (*(b+nb*.040-(b-a)*.05), cr), (*(b-nb*.05), cr)], LA))
    a, na = E[5, 1]; b, nb = E[5, -1]; nm = unit(na+nb); lace.append(spl("lace_low", [(*(a-na*.05), cr), (*(a+na*.045-(a-b)*.1), cr), (*((a+b)/2+nm*.055), cr), (*(b+nb*.045+(a-b)*.1), cr), (*(b-nb*.05), cr)], LA))
    a, na = E[0, 1]; b, nb = E[0, -1]; nm = unit(na+nb); k = (a+b)/2+nm*.165; dn_ = unit(np.cross(V(1, 0, 0), nm)); dn_ = dn_ if dn_[1] < 0 else -dn_; on = lambda x, d, h: k+V(1, 0, 0)*x+dn_*d+nm*h
    hull = Cloth([*bigger(base, .036), *tongue["children"]])
    for sg, (p, n_) in ((1, (a, na)), (-1, (b, nb))):
        lace += [spl(f"tie{sg}", [(*(p-n_*.05), cr), (*(p+n_*.045-V(sg*.03, 0, 0)), cr), (*on(sg*.10, -.01, -.035), cr), (*k, cr)], LA)]
        s_ = 1 if sg > 0 else .92; lp = [(0, 0, .02), (sg*.15, -.09, .075), (sg*.35*s_, -.06, .075), (sg*.50*s_, .08, -.035), (sg*.42*s_, .21, -.07), (sg*.20, .125, .02), (0, .02, .03)]; lace.append(spl(f"loop{sg}", [(*on(*q), cr) for q in lp], LA))
        g = [(sg*.10, .17), (sg*.23, .36), (sg*(.36 if sg > 0 else .30), .56 if sg > 0 else .50)]; pt = [on(0, .02, .02)]
        for x, d in g: w = k+V(x, 0, 0)+dn_*d; P, N = hull.F.hits([w+nm*2], [-nm], 9); pt.append(P[0]+N[0]*(cr+(.075 if abs(x) < .2 else .012)))
        lace += [spl(f"end{sg}", [(*q, cr) for q in pt], LA), rod(f"aglet{sg}", pt[-1], pt[-1]+unit(pt[-1]-pt[-2])*.11, .034, CO, round=.4)]
    lace.append(ball("knot", R(k+nm*.02), [.15, .13, .13], LA, blend=.02))
    # sole: the foot's outline; its upper edge dips at the waist and climbs at toe and heel, its toe curves up off the floor
    def plan(n, g, y0_, y1_, c, **k):
        h = y1_-y0_; m = (y0_+y1_)/2; return grp(n, [S("cylinder", "ball_", [.02, m, .70], [2*(.545+g), h, 2*(.80+g)], c), box("waist", [-.01, m, -.20], [2*(.415+g), h, 1.5], c, blend=.25), S("cylinder", "heel_", [0, m, -.93], [2*(.455+g), h, 2*(.555+g)], c, blend=.12)], **k)
    dish = lambda e, c, **k: S("cylinder", "dish", [0, 6.30+e, -.10], [12, 6, 12], c, axis="x", mode="sub", **k)
    spring = lambda c, e=0: [box("toe_spring", [0, -.985+e, 1.55], [4, 2, 1.9], c, mode="sub", rotate=[-17, 0, 0], blend=.25), box("heel_spring", [0, -.985+e, -1.72], [4, 2, 1], c, mode="sub", rotate=[12, 0, 0], blend=.10)]
    mid = grp("Midsole", [plan("side", .035, .02, .80, SO), dish(.035, SO, blend=.05), *[{**grp(f"line{i}", [S("cylinder", "l", [0, 6.30+y, -.10], [12, 6, 12], SD, axis="x")]), "mode": "seam", "blend": .016} for i, y in enumerate((-.055,))], box("in", [0, 3, 0], [.1, .1, .1], SO), *spring(SO, .06)][:-3]+spring(SO, .06))
    dim = [grp(f"dent{sg}", [box("d", [sg*x, .245, z], [.10, .030, .17], SD, round=.6, rotate=[0, sg*a, 0]) for x, z, a in ((.455, -1.02, 6), (.440, -.74, -8), (.432, -.46, -3), (.475, -.18, 9))], mode="sub") for sg in (1, -1)]
    mid["children"] += dim
    cuts = [grp(f"lug{i}{sg}", [box("g", [sg*.60, .02, z], [.62, .20, .085], OD, rotate=[0, sg*a, 0])], mode="sub", blend=.01) for i, (z, a) in enumerate(((1.20, -34), (.98, -20), (.76, -12), (.54, -8), (.32, -8), (.10, -6), (-.60, 6), (-.82, 10), (-1.04, 16), (-1.26, 30))) for sg in (1, -1)]
    cuts += [box("groove", [0, .0, .72], [.09, .12, 1.5], OD, mode="sub", blend=.01), box("arch", [0, -.03, -.26], [3, .16, .44], OD, mode="sub", blend=.05), box("heel_groove", [0, 0, -.95], [.09, .12, .70], OD, mode="sub", blend=.01)]
    out = grp("Outsole", [plan("tread", .050, .0, .62, OU), *spring(OU), {**grp("above", [box("a", [0, 1.115, 0], [6, 2, 6], OU), *spring(OU, .115)][:1]), "mode": "sub"}, *cuts, cutbox("ground", OU, 0)])
    bump = over_("Toe_bumper", [plan("b", .035, -.1, .9, OU)], [grp("w", [S("cylinder", "front", [.02, .30, 1.46], [1.5, .9, .62], OU)])], .0, OU)
    save(CL+"sneaker", "c03", "One low running shoe, drawn in decimetres. Mass: heel and ankle as two columns, an instep that falls to a low round toe. Cut: hollow down to an insole, opening that dips at the ankle, throat, creases over the ball of the foot; the sole's upper edge is a dish, its toe curves up, lugs cut from below. Laid on: toe cap, heel counter, side panel, eyestay, padded collar and heel tab, all the last's own surface a little proud with sunken stitch lines. Added: padded tongue, twelve eyelets, laces that cross and end in a bow.",
         T("sneaker", ["shoe", "trainer", "running shoe", "gym shoe"], {"Canvas": "canvas", "Rubber_sole": "rubber", "Cotton_laces": "cotton"}, setting=["home"]), [L("Canvas", U("Upper", [upper, tongue, *eye]), .8), L("Rubber_sole", U("Sole", [mid, out]), .75), L("Cotton_laces", U("Laces", lace), .85)])


ONE = {k: v for k, v in list(globals().items()) if k in ("sneaker", "backpack", "jacket", "jeans", "t_shirt", "sock", "glove", "spinach")}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(ONE): ONE[n]()
