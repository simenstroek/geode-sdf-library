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
    toe = over_("Toe_cap", foot, [S("cylinder", "c", [.01, .6, 1.65], [1.50, 4, 1.60], G)], .034, G, .025)
    counter = over_("Counter", base, [grp("k", [S("cylinder", "c", [0, .30, -1.45], [1.60, 4, 1.80], G, axis="x"), box("low", [0, .2, -1.62], [4, .9, 1.9], G, blend=.1)])], .034, G, .025)
    stay = over_("Eyestay", base, [F.line("s", up, [(0, .62), (0, .36), (0, .10)], .39, G, 0, 0, 3), F.line("s2", up, [(0, .10), (0, -.10), (0, -.25)], .325, G, 0, .10, 3)], .036, G, .025)
    side = [over_(f"Side_panel{sg}", base, [grp("p", [S("cylinder", "front", [sg*-1.02, .30, 0], [3.0, 6, 2.7], G, axis="z"), S("cylinder", "rear", [sg*-1.10, .10, 0], [2.0, 9, 2.5], G, axis="z", mode="sub"), box("top", [0, .5, 0], [3, 1.4, 5], G, mode="intersect")], rotate=[0, 90*sg, 0], at=[sg*2.5, 0, 0])], .030, G, .025) for sg in (1, -1)]
    slot = F.line("slot", up, [(0, .75), (0, .30), (0, 0), (0, -.16), (0, -.27)], .150, MD, .03, .02, 3, mode="sub")
    collar = grp("Collar", [over_("pad", base, [grp("rim", [S("cylinder", "rim", [0, 2.22, -.85], [2*1.375, 3, 2*1.375], CO, axis="x")])], .052, CO, .10)])
    tabF = Cloth(bigger(base, .05)); tab = over_("Heel_tab", base, [grp("w", [box("b", [0, 1.10, -1.6], [.27, .74, 1.2], CO, round=.25)])], .088, CO, .03)
    hollow = wall(base, t, IN); hollow["children"].append(box("floor", [0, -1.42, 0], [8, 4, 8], IN, mode="sub"))
    mth = {**mouth(0, CO), "mode": "sub", "blend": .055}
    low = cutbox("low", M, .30)
    # panel edges stitched as sunken lines, creases over the ball of the foot
    Gc = Cloth(bigger(base, .034)); ln = lambda n, Q, v, p, c, w=.0145: Q.line(n, v, p, w, c, .003, .008, 4, mode="sub")
    sew = [ln("cap_line", Gc, F.dn, [(-.40, 1.03), (-.26, .95), (0, .915), (.27, .95), (.42, 1.03)], GD)]
    for sg in (1, -1):
        sew += [ln(f"counter_line{sg}", Gc, sd(sg), [(-.83, .52), (-.865, .74), (-.97, .92)], GD), ln(f"stay_line{sg}", Gc, up, [(sg*.335, .42), (sg*.335, .16), (sg*.290, -.12), (sg*.225, -.40), (0, -.525)], GD), ln(f"quarter{sg}", F, sd(sg), [(.74, .42), (.69, .56), (.56, .70), (.42, .80)], MD, .018)]
    crease = [F.line(f"crease{i}", F.dn, p, w, M, w*.5, w*1.2, 3, mode="sub", fade=True) for i, (p, w) in enumerate((([(-.40, .56), (-.05, .60), (.36, .53)], .040), ([(-.38, .40), (0, .45), (.38, .36)], .032)))]
    upper = grp("Upper", [*base, *crease, *side, toe, counter, stay, collar, tab, *sew, slot, hollow, mth, low], blend=.02)
    # tongue: a padded strip that stands out of the throat
    ts = lambda x, w, d=0: [(x, 1.52, -.23+d, .075*w), (x, 1.36, -.165+d, .098*w), (x, 1.17, -.02+d, .105*w), (x*.95, 1.015, .20+d, .100*w), (x*.8, .90, .44+d, .085*w)]
    tongue = grp("Tongue", [spl("mid", ts(0, 1), M), *[spl(f"wing{sg}", [(sg*.17, 1.50, -.27, .070), (sg*.19, 1.35, -.215, .088), (sg*.19, 1.155, -.065, .095), (sg*.17, .985, .15, .09), (sg*.12, .88, .40, .075)], M, .09) for sg in (1, -1)], spl("rim", [(-.20, 1.515, -.285, .062), (0, 1.555, -.235, .062), (.20, 1.515, -.285, .062)], CO, .02)])
    # eyelets are holes with a flat ring; laces cross and end in a bow
    ys, xw = (.395, .255, .115, -.025, -.155, -.275), (.235, .240, .240, .230, .215, .195); G3 = Cloth(bigger(base, .036)); eye, E = [], {}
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
    mid = grp("Midsole", [plan("side", .035, .085, .80, SO), dish(.035, SO, blend=.05), *[{**grp(f"line{i}", [S("cylinder", "l", [0, 6.30+y, -.10], [12, 6, 12], SD, axis="x")]), "mode": "seam", "blend": .016} for i, y in enumerate((-.055,))], *spring(SO, .085)])
    cuts = [grp(f"lug{i}{sg}", [box("g", [sg*.60, .02, z], [.62, .20, .085], OD, rotate=[0, sg*a, 0])], mode="sub", blend=.01) for i, (z, a) in enumerate(((1.20, -34), (.98, -20), (.76, -12), (.54, -8), (.32, -8), (.10, -6), (-.60, 6), (-.82, 10), (-1.04, 16), (-1.26, 30))) for sg in (1, -1)]
    cuts += [box("groove", [0, .0, .72], [.09, .12, 1.5], OD, mode="sub", blend=.01), box("arch", [0, -.03, -.26], [3, .16, .44], OD, mode="sub", blend=.05), box("heel_groove", [0, 0, -.95], [.09, .12, .70], OD, mode="sub", blend=.01)]
    out = grp("Outsole", [plan("tread", .050, .0, .62, OU), *spring(OU), {**grp("above", [box("a", [0, 1.115, 0], [6, 2, 6], OU), *spring(OU, .115)]), "mode": "sub"}, *cuts, cutbox("ground", OU, 0)])
    bump = over_("Toe_bumper", [plan("b", .035, -.1, .9, OU)], [grp("w", [S("cylinder", "front", [.02, .30, 1.46], [1.5, .9, .62], OU)])], .0, OU)
    save(CL+"sneaker", "c03", "One low running shoe, drawn in decimetres. Mass: heel and ankle as two columns, an instep that falls to a low round toe. Cut: hollow down to an insole, opening that dips at the ankle, throat, creases over the ball of the foot; the sole's upper edge is a dish, its toe curves up, lugs cut from below. Laid on: toe cap, heel counter, side panel, eyestay, padded collar and heel tab, all the last's own surface a little proud with sunken stitch lines. Added: padded tongue, twelve eyelets, laces that cross and end in a bow.",
         T("sneaker", ["shoe", "trainer", "running shoe", "gym shoe"], {"Canvas": "canvas", "Rubber_sole": "rubber", "Cotton_laces": "cotton"}, setting=["home"]), [L("Canvas", U("Upper", [upper, tongue, *eye]), .8), L("Rubber_sole", U("Sole", [mid, out]), .75), L("Cotton_laces", U("Laces", lace), .85)])


# ================================================================ backpack (decimetres)
def tape(n, pts, w, th, c, side=(1, 0, 0), m=6, blend=0, **k):
    """Webbing: a flat strip w wide and th thick that follows the points, one thin box per bend; side: the direction of its width."""
    q = curve([(*p,) for p in pts], m); keep = [0]+[i for i in range(1, len(q)) if np.linalg.norm(q[i]-q[i-1]) > 1e-6]; q = q[keep]; out = []
    for i, (a, b) in enumerate(zip(q, q[1:])):
        d = b-a; l = np.linalg.norm(d); y = d/l; x = unit(V(side)-y*(V(side)@y)); out.append(box(f"s{i}", R((a+b)/2), [w, round(l+th*.35, 4), th], c, round=.3, rotate=euler(np.column_stack([x, y, np.cross(x, y)])), blend=.02 if i else 0))
    return grp(n, out, **k)
def buckle(n, at, ro, w, c, h=.30, t=.10):
    """Ladder-lock: a frame with two slots and a lifted lip."""
    return grp(n, [box("frame", [0, 0, 0], [w+.16, h, t], c, round=.35), box("slot", [0, h*.22, 0], [w+.02, h*.20, 1], c, mode="sub"), box("slot2", [0, -h*.20, 0], [w+.02, h*.20, 1], c, mode="sub"), box("lip", [0, -h*.46, t*.55], [w+.10, h*.16, t*1.1], c, round=.5, rotate=[-25, 0, 0])], at=R(at), rotate=ro)
def puller(n, at, ro, c, cord, l=.34):
    """Zip slider with a tab hanging from it."""
    return [grp(n, [box("slider", [0, .02, .03], [.13, .19, .09], c, round=.4), box("bridge", [0, .02, .08], [.05, .15, .05], c, round=.5), grp("tab", [box("t", [0, -l*.5, .085], [.10, l*.72, .04], c, round=.5), box("eye", [0, -l*.72, .085], [.045, l*.16, .2], c, mode="sub", round=.5)])], at=R(at), rotate=ro),
            grp(n+"_cord", [spl("c", [(-.022, -l*.70, .085, .022), (-.030, -l*1.1, .07, .026), (0, -l*1.42, .06, .040), (.030, -l*1.1, .07, .026), (.022, -l*.70, .085, .022)], cord)], at=R(at), rotate=ro)]
def backpack():
    O, OD, OL, K, KD, KL, B_, BD, ST, PL, CO = "#76834a", "#525c32", "#87945a", "#3a3d42", "#26282c", "#4b4f56", "#9c6b40", "#6f4a2a", "#b4b6b8", "#2a2c30", "#d98b3a"
    body = [*ovals("body", [(.70, 1.40, .78, .02), (1.8, 1.48, .84, .06), (2.9, 1.42, .80, .04), (3.62, 1.18, .70, -.02)], O, .45), ball("full", [0, 1.7, .35], [2.7, 3.2, 1.5], O, blend=.35)]
    flatb = box("flat_back", [0, 2, -5.70], [9, 9, 10], O, mode="sub", blend=.30); foot_ = cutbox("floor", O, 0, blend=.16); F = Cloth([*body, flatb]); fr, bk = F.fr, F.bk
    pock = [box("pocket", [0, .97, .72], [2.30, 1.98, 1.06], O, round=.62), ball("stuffed", [0, .86, .92], [1.95, 1.65, .98], O, blend=.25), ball("low", [.25, .50, .98], [1.5, .95, .80], O, blend=.25)]; P = Cloth(pock); pfr = P.fr
    zy, zz = 2.55, .34
    rim = lambda n, a, b, h, c, y0=1.95: over_(n, body, [box("strip", [0, y0+2.5, (a+b)/2], [9, 5, b-a], c)], h, c, .02)
    # the main zip runs over the top from hip to hip: a tape in a sunken lane, two rows of teeth as one ring of spokes
    lane = rim("Zip_tape", zz-.12, zz+.12, .022, K); welt = [rim(f"Zip_welt{i}", zz+s_*.165-.05, zz+s_*.165+.05, .060, OL, 1.90) for i, s_ in enumerate((-1, 1))]
    teeth = grp("Zip_teeth", [box("spokes", [0, zy, zz], [.034, 3.4, .10], ST, repeat=rad(150, 1.7, "z")), {**grp("skin", bigger(body, .050, ST)), "mode": "intersect"}, cutbox("ends", ST, 1.97), {**grp("core", bigger(body, -.01, ST)), "mode": "sub"}])
    # a real skin: two walls of cloth are not needed, the bag is closed; base in a tougher cloth, piping round front and back
    base = over_("Base", [*body, flatb], [box("b", [0, -.2, 0], [9, 1.44, 9], B_)], .035, B_, .03, [box("line", [0, .44, 0], [9, .012, 9], BD, mode="seam", blend=.018)])
    pip = [over_(f"Piping{i}", [*body, flatb], [box("p", [0, 2.9, z], [9, 4.8, .05], OD)], .045, OD, .03) for i, z in enumerate((-.50,))]
    # front pocket with its own curved zip and a flap of cloth over it
    arc = lambda n, r0, r1, c: [S("cylinder", "o", [0, -.10, 1.2], [2*(1.55+r1), 3, 2*(1.62+r1)], c, axis="z"), S("cylinder", "i", [0, -.10, 1.2], [2*(1.55+r0), 4, 2*(1.62+r0)], c, axis="z", mode="sub"), box("up", [0, 2.35, 1.2], [9, 2.4, 9], c, mode="intersect"), box("fr", [0, 0, 5.62], [9, 9, 10], c, mode="intersect")]
    ptape = over_("Pocket_tape", pock, arc("t", -.07, .07, K), .018, K, .01); pw = [over_(f"Pocket_welt{i}", pock, arc("w", a, b, OL), .050, OL, .02) for i, (a, b) in enumerate(((.075, .15), (-.15, -.075)))]
    pteeth = grp("Pocket_teeth", [box("spokes", [0, -.10, 1.2], [.030, 3.4, 3], ST, repeat=rad(170, 1.7, "z")), {**grp("lane", arc("l", -.038, .038, ST)), "mode": "intersect"}, {**grp("skin", bigger(pock, .042, ST)), "mode": "intersect"}, {**grp("core", bigger(pock, -.01, ST)), "mode": "sub"}])
    pbase = over_("Pocket_base", pock, [box("b", [0, -.2, 0], [9, 1.30, 9], B_)], .030, B_, .03, [box("line", [0, .37, 0], [9, .012, 9], BD, mode="seam", blend=.018)])
    # side pockets: stretchy cloth pulled over the body, a gathered band along the dipping mouth
    sp = []
    for sg in (1, -1):
        reg = lambda y1, d, c: [box("r", [sg*2.0, y1/2-.2, -.06], [1.9, y1+.4, d], c, round=.10), S("cylinder", "dip", [sg*2.0, y1+1.06, .10], [2.3, 3, 2.5], c, axis="x", mode="sub", blend=.05)]
        sp += [over_(f"Side_pocket{sg}", body, reg(1.72, .98, K), .10, K, .07), over_(f"Side_band{sg}", body, [*reg(1.72, 1.00, KD), S("cylinder", "keep", [sg*2.0, 2.78, .10], [2.62, 2.9, 2.82], KD, axis="x", mode="intersect")], .135, KD, .05)]
        Q = Cloth(bigger(body, .10)); v = Q.rt if sg > 0 else Q.lt
        sp += [Q.line(f"gather{sg}{i}", v, [(z, y), (z*.94, y-.20), (z*.90, y-.46)], .040, K, -.012, .05, 3, fade=True) for i, (z, y) in enumerate(((-.40, 1.50), (-.18, 1.40), (.06, 1.36), (.28, 1.42)))]
    # soft hollows and folds: the cloth hangs from its top seam and is pushed out by what lies in it
    sag = dents(F, O, [("d1", fr, [(-.98, 2.25), (-.35, 2.42), (.40, 2.36)], .26), ("d3", F.rt, [(-.25, 2.2), (.0, 2.45), (.12, 2.8)], .16), ("d4", F.lt, [(-.20, 2.0), (.02, 2.4), (.10, 2.75)], .16)], .16)
    sag += folds(F, O, [("f1", fr, [(1.10, 2.30), (.62, 2.62), (.05, 2.74)], .16)], .86)
    # back: two pads and a channel, padded shoulder straps bent round a big drum, webbing, buckles, haul loop
    pads = [over_(f"Back_pad{i}", [*body, flatb], [box("p", [x, y, -1.2], [w, h, 1.5], K, round=.18)], .085, K, .09) for i, (x, y, w, h) in enumerate(((.60, 2.72, .92, 1.62), (-.60, 2.72, .92, 1.62), (0, 1.22, 1.72, .92)))]
    drum = lambda t0, t1, c: [S("cylinder", "o", [0, 2.75, .25], [2*(1.55+t1), 6, 2*(1.55+t1)], c, axis="x"), S("cylinder", "i", [0, 2.75, .25], [2*(1.55+t0), 7, 2*(1.55+t0)], c, axis="x", mode="sub")]
    def strap(n, t0, t1, g, c, b): return grp(n, [*drum(t0, t1, c), S("cylinder", "wo", [-3.5, 1.9, -1], [2*(4.77+g), 6, 2*(4.77+g)], c, axis="z", mode="intersect", blend=b), S("cylinder", "wi", [-3.5, 1.9, -1], [2*(4.21-g), 7, 2*(4.21-g)], c, axis="z", mode="sub", blend=b), box("len", [.9, 2.92, -1.6], [2, 2.38+2*g, 3.7], c, mode="intersect", blend=b)], **m_)
    straps = [strap("Strap_binding", -.01, .065, .045, KD, .02), strap("Strap_pad", -.06, .125, 0, "#50555c", .07)]
    def on(x, th, t): a = math.radians(th); return V(x, 2.75+(1.55+t)*math.sin(a), .25-(1.55+t)*math.cos(a))      # a place on the drum, th degrees below its middle, and the frame there
    def fr_(th): a = math.radians(th); nn = V(0, math.sin(a), -math.cos(a)); y = V(0, math.cos(a), math.sin(a)); return euler(np.column_stack([np.cross(y, nn), y, nn]))
    web, bks = [], []
    for sg in (1, -1):
        s_ = 0 if sg > 0 else .10; e = on(sg*1.00, -48, .03)
        web += [tape(f"Web_up{sg}", [tuple(on(sg*x, th, t)) for x, th, t in ((.985, -25, .135), (.99, -33, .135), (1.0, -40, .125), (1.0, -45, .06), (1.0, -49, .02))], .26, .05, "#6a7078", m=4),
                tape(f"Web_down{sg}", [tuple(e), (sg*1.03, 1.28, -.93), (sg*1.10, .95, -.97-s_*.5), (sg*1.16, .62, -.86), (sg*1.18, .40, -.62)], .26, .05, "#6a7078", m=6),
                tape(f"Web_tail{sg}", [tuple(e+V(0, -.05, -.06)), (sg*.98, 1.30, -1.10), (sg*(.95-s_*.4), 1.00, -1.16), (sg*(.93-s_), .70+s_, -1.11)], .25, .05, "#6a7078", m=6),
                box(f"Tail_hem{sg}", [sg*(.93-s_), .71+s_, -1.11], [.27, .12, .085], KD, round=.3, rotate=[-8, 0, 0]), box(f"Bar_tack{sg}", R(on(sg*.985, -26, .150)), [.28, .10, .07], KD, round=.3, rotate=fr_(-26))]
        bks.append(buckle(f"Buckle{sg}", on(sg*1.0, -46, .04), fr_(-46), .28, PL))
    # sternum strap would tie the two together: only its sliders are here
    loop = grp("Haul_loop", [cyl("o", [0, 0, 0], .50, .30, K, axis="z", round=.12), cyl("i", [0, 0, 0], .405, 1, K, axis="z", mode="sub"), box("up", [0, 1, 0], [3, 2, 3], K, mode="intersect")], at=[0, 4.13, -.42]); wrap_ = grp("Loop_grip", [cyl("o", [0, 0, 0], .535, .34, KD, axis="z", round=.2), cyl("i", [0, 0, 0], .37, 1, KD, axis="z", mode="sub"), box("up", [0, .82, 0], [.52, 1, 3], KD, mode="intersect", blend=.03)], at=[0, 4.13, -.42])
    anchor = [over_("Strap_yoke", [*body, flatb], [box("y", [0, 3.98, -.95], [1.80, .50, 1.3], KD, round=.2)], .07, KD, .04)]
    # sliders
    Bz = Cloth(bigger(body, .05)); top_ = lambda a, y: ((9*math.sin(math.radians(a)), zy+9*math.cos(math.radians(a)), zz), (-math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); pl, cd = [], []
    for i, a in enumerate((31, 62)):
        Pt, N = Bz.at(top_, [(a, 0)], .0); t_ = unit(np.cross(V(0, 0, 1), N[0])); t_ = t_ if t_[1] > 0 else -t_; M = np.column_stack([np.cross(t_, N[0]), t_, N[0]]); x, y = puller(f"Main_pull{i}", Pt[0], euler(M), ST, CO); pl.append(x); cd.append(y)
    o, e_ = Cloth(bigger(pock, .04)).frame(Cloth.fr, (-.62, -.10+1.62*math.sqrt(1-(.62/1.55)**2))); x, y = puller("Pocket_pull", o, e_, ST, CO, .30); pl.append(x); cd.append(y)
    shell = grp("Body", [*body, *sag, flatb, foot_, *pip, *welt, lane, *anchor, *pads, base, cutbox("floor2", B_, 0, blend=.05)], blend=.0)
    front_ = grp("Front_pocket", [*pock, pbase, ptape, *pw, cutbox("floor3", B_, 0, blend=.05)])
    sides_ = grp("Side_pockets", [*sp, cutbox("floor4", K, 0, blend=.05)])
    save(CL+"backpack", "c02", "School backpack that stands by itself, drawn in decimetres. Mass: a full, soft body of rounded-oval section that narrows to a round top, flat at the back. Laid on as the body's own surface a little proud: tough base, zip lane with welts over the top from hip to hip, stretch side pockets with a dipping gathered mouth, back pads. Added: a front pocket with its own curved zip, haul loop, two padded straps bent round a drum and bound at the edge, webbing with ladder-lock buckles and loose tails, sliders with cord pulls. Repeats: teeth as spokes clipped to a thin lane. Soft hollows where the cloth hangs.",
         T("backpack", ["rucksack", "school bag", "bag"], {"Canvas": {"material": "canvas", "hollow": True}, "Canvas_straps": "canvas", "Steel_zips": "steel", "Plastic_buckles": "plastic"}, mount="surface", setting=["home"]), [L("Canvas", U("Bag", [shell, front_, sides_, *cd]), .85), L("Canvas_straps", U("Straps", [*straps, *web, loop, wrap_]), .8), L("Steel_zips", U("Zips", [teeth, pteeth, *pl]), .35, 1), L("Plastic_buckles", U("Buckles", bks), .4)])


# ================================================================ jeans (decimetres)
def thread(F, n, v, p, c, w=.0125, lift=.004, m=4): return F.line(n, v, p, w, c, lift, 0, m)
def jeans():
    D, DD, DL, IN, TH, BR, BD = "#4b72a3", "#2d4a6b", "#567eaf", "#8ea4ba", "#d39a4c", "#c9a24f", "#8a6a2c"; t = .10; top = 9.92
    hip = ovals("hip", [(10.6, 1.66, .98, .02), (9.7, 1.72, 1.02, .0), (9.0, 1.90, 1.12, -.05), (8.2, 2.00, 1.18, -.06)], D, .45)
    P = {"L": [(.98, 8.15, -.04, 1.06), (1.10, 7.0, .03, .98), (1.17, 5.6, .13, .845), (1.20, 4.55, .19, .785), (1.24, 3.2, .06, .795), (1.29, 1.6, .02, .755), (1.32, -.7, .10, .760)],
         "R": [(-.98, 8.15, -.06, 1.06), (-1.07, 7.0, -.07, .98), (-1.10, 5.6, -.06, .845), (-1.12, 4.55, -.05, .785), (-1.16, 3.2, -.20, .795), (-1.20, 1.6, -.26, .755), (-1.22, -.7, -.24, .760)]}
    TU = {q: Tube(p) for q, p in P.items()}; legs = [spl("leg"+q, P[q], D, .20) for q in "LR"]; seat = [ball("seat", [.84, 8.35, -.62], [1.60, 1.9, 1.35], D, blend=.35, **m_)]
    base = [*hip, *legs, *seat]; F = Cloth(base); fr, bk, rt, lt = F.fr, F.bk, F.rt, F.lt; sd = lambda sg: rt if sg > 0 else lt; tilt = [3, 0, 0]
    band = over_("Waistband", hip, [box("b", [0, top-.20, 0], [9, .42, 9], DL, rotate=tilt)], .060, DL, .045); Bn = Cloth(bigger(hip, .060)); by = lambda z=0: top-.20-z*math.tan(math.radians(3))
    hollow = wall(base, t, IN); cut = [box("top_cut", [0, top+5, 0], [20, 10, 20], D, mode="sub", blend=.035, rotate=tilt), cutbox("hem_cut", D, 0, blend=.03)]
    hem = over_("Hems", legs, [box("h", [0, .18, 0], [9, .40, 9], D)], .030, D, .03)
    g = lambda n, v, p, w=.028, m=4, Q=F: Q.line(n, v, p, w, DD, .004, .015, m, mode="sub"); s_, th = [], []
    # wrinkles: whiskers that fan from the crotch, slack behind the knees, cloth that piles up on the ankles
    fold = folds(F, D, [("w1", fr, [(.14, 7.62), (.72, 8.02), (1.50, 8.20)], .13), ("w2", fr, [(-.16, 7.56), (-.78, 7.90), (-1.55, 7.98)], .13), ("w3", fr, [(.26, 7.22), (.85, 7.44), (1.62, 7.40)], .11), ("w4", fr, [(-.28, 7.14), (-.80, 7.28), (-1.45, 7.16)], .11), ("s1", bk, [(.16, 7.55), (.80, 7.32), (1.55, 7.46)], .14), ("s2", bk, [(-.16, 7.50), (-.85, 7.20), (-1.55, 7.30)], .14), ("s3", bk, [(.30, 7.02), (.85, 6.88), (1.40, 7.00)], .11)], .70)
    for q, sg, rows in (("L", 1, [(.505, .12, 105, 255, .010), (.545, .13, 95, 245, -.012), (.590, .10, 120, 265, .012), (.855, .10, -60, 110, .010), (.890, .11, 60, 250, -.008), (.920, .10, -110, 60, .008), (.80, .09, 150, 290, .012)]), ("R", -1, [(.510, .12, 100, 250, -.010), (.552, .12, 115, 262, .012), (.60, .10, 95, 235, -.014), (.850, .11, 110, 280, -.010), (.885, .10, -80, 90, .010), (.917, .10, 90, 260, .008), (.79, .09, -50, 70, .012)])):
        fold += [TU[q].ring(f"crease{q}{i}", u, r, D, a0, a1, lift=-r*.62, slant=sl, m=6, fade=True, blend=r*1.1) for i, (u, r, a0, a1, sl) in enumerate(rows)]
    fold += dents(F, D, [("k1", fr, [(.62, 6.75), (.95, 6.25), (1.05, 5.55)], .22), ("k2", fr, [(-.55, 6.70), (-.85, 6.1), (-.95, 5.4)], .22), ("k3", fr, [(1.62, 4.1), (1.45, 3.3), (1.50, 2.3)], .20), ("k4", fr, [(-.85, 3.9), (-1.0, 3.1), (-.90, 2.2)], .20), ("k5", bk, [(.70, 3.7), (.85, 2.9), (.75, 2.0)], .20), ("k6", bk, [(-1.45, 3.6), (-1.35, 2.8), (-1.5, 1.9)], .20)], .16)
    fold += folds(F, D, [("t1", fr, [(.40, 6.95), (.62, 6.2), (.70, 5.2)], .15), ("t2", fr, [(-1.55, 7.1), (-1.45, 6.3), (-1.30, 5.3)], .15), ("t3", bk, [(1.35, 6.7), (1.40, 6.1), (1.30, 5.6)], .14), ("t4", fr, [(.75, 4.55), (1.10, 4.72), (1.55, 4.62)], .11), ("t5", fr, [(-1.5, 4.62), (-1.10, 4.76), (-.72, 4.58)], .11)], .76)
    F = Cloth([*base, *fold]); fr, bk, rt, lt = F.fr, F.bk, F.rt, F.lt
    # fly: a lap with a J of thread, seat seam, side and inner seams, yoke
    s_ += [g("fly", fr, [(0, 9.62), (0, 9.0), (0, 8.3), (0, 7.62)], .034, Q=F), g("seat_seam", bk, [(0, 9.62), (0, 9.0), (0, 8.2), (0, 7.55)], Q=F)]
    th += [thread(F, f"fly_thread{i}", fr, [(.40-x, 9.60), (.405-x, 9.1), (.38-x*.9, 8.62), (.27-x*.6, 8.28+x*.4), (.05, 8.12+x*.7)], TH) for i, x in enumerate((0, .07))]+[thread(F, "seat_thread", bk, [(.07, 9.58), (.07, 9.0), (.07, 8.2), (.06, 7.65)], TH)]
    for sg, q in ((1, "L"), (-1, "R")):
        z = lambda u: TU[q].at(u)[2]
        s_ += [g(f"side_seam{sg}", sd(sg), [(-.06, 9.58), (-.08, 8.6), (z(.22)-.04, 7.0), (z(.5)-.02, 4.8), (z(.75)-.02, 2.6), (z(.95)-.02, .42)], Q=F), g(f"yoke{sg}", bk, [(sg*.02, 8.98), (sg*.85, 9.17), (sg*1.66, 9.36)], .026, Q=F)]
        th += [thread(F, f"yoke_thread{sg}", bk, [(sg*.02, 8.92), (sg*.85, 9.11), (sg*1.66, 9.30)], TH)]
        inn = (TU[q].at(.5)[0]-sg*9, 0); v = (lambda c: lambda z_, y: ((c, y, z_), (sg, 0, 0)))(0)
        s_ += [g(f"inseam{sg}", v, [(z(.36)+.02, 6.4), (z(.55)+.02, 4.5), (z(.75)+.02, 2.6), (z(.95)+.02, .42)], Q=F)]
        # front pocket: the mouth a deep curved step from waistband to side seam, two rows of thread below it, rivets at its ends
        mouth = [(sg*.92, 9.62), (sg*1.00, 9.30), (sg*1.24, 9.03), (sg*1.56, 8.95), (sg*1.80, 8.96)]
        s_ += [F.line(f"pocket_mouth{sg}", fr, mouth, .060, DD, .016, .02, 4, mode="sub")]
        th += [thread(F, f"pocket_thread{sg}{i}", fr, [(sg*(.82-o), 9.60), (sg*(.90-o), 9.24-o*.4), (sg*(1.18-o*.7), 8.93-o), (sg*(1.54-o*.2), 8.845-o), (sg*1.80, 8.855-o)], TH) for i, o in enumerate((0, .065))]
    # coin pocket inside the right mouth
    s_ += [g("coin_pocket", fr, [(-1.18, 9.34), (-1.42, 9.35), (-1.66, 9.36)], .022, Q=F)]; th += [thread(F, "coin_thread", fr, [(-1.18, 9.29), (-1.42, 9.30), (-1.66, 9.31)], TH)]
    # back pockets: a second cloth, five corners, hem on top, thread all round
    bp = []; Hb = Cloth(bigger([*hip, *legs, *seat], .055))
    for sg in (1, -1):
        c, w, y1, y0, r_ = sg*.95, .57, 8.90, 7.78, sg*2; q = lambda pts: [(c+x*math.cos(math.radians(r_))-(y-8.4)*math.sin(math.radians(r_)), y+x*math.sin(math.radians(r_))) for x, y in pts]
        bp += [over_(f"Back_pocket{sg}", [*hip, *legs, *seat], [poly("p", q([(-w, y1), (w, y1), (w*.90, y0+.14), (0, y0-.02), (-w*.90, y0+.14)]), -3, -.1, D)], .055, DL, .03)]
        i_ = .055; th += [thread(Hb, f"back_pocket_thread{sg}", bk, q([(-w+i_, y1-.02), (-w*.90+i_, y0+.18), (-w*.86+i_, y0+.165), (-.02, y0+.045), (.02, y0+.045), (w*.86-i_, y0+.165), (w*.90-i_, y0+.18), (w-i_, y1-.02)]), TH, m=3), thread(Hb, f"back_pocket_hem{sg}", bk, q([(-w+.02, y1-.15), (0, y1-.16), (w-.02, y1-.15)]), TH)]
    # waistband: two rows of thread, loops, button and its hole
    ring_ = lambda n, y: grp(n, [box("strip", [0, y, 0], [9, .022, 9], TH, rotate=tilt), {**grp("skin", bigger(hip, .068, TH)), "mode": "intersect"}, {**grp("core", bigger(hip, .02, TH)), "mode": "sub"}])
    bt = [grp("hem_thread", [box("strip", [0, .285, 0], [9, .024, 9], TH), {**grp("skin", bigger(legs, .038, TH)), "mode": "intersect"}, {**grp("core", bigger(legs, -.02, TH)), "mode": "sub"}]), ring_("band_thread0", top-.055), ring_("band_thread1", top-.355)]; loops = []
    for a in (30, -30, 88, -88, 148, -148, 180):
        P_, N = Bn.at(Bn.az((0, 0)), [(a, by(math.cos(math.radians(a))))]); nn = unit(V(N[0][0], 0, N[0][2])); u = V(0, 1, 0); loops.append(grp(f"Loop{a}", [box("strap", [0, -.02, .015], [.16, .47, .15], DL, round=.32), box("line", [.045, -.02, .092], [.016, .44, .02], TH), box("line2", [-.045, -.02, .092], [.016, .44, .02], TH), box("tack", [0, .165, .085], [.12, .035, .03], TH), box("tack2", [0, -.215, .085], [.12, .035, .03], TH)], at=R(P_[0]), rotate=euler(np.column_stack([np.cross(u, nn), u, nn]))))
    o, e = Bn.frame(fr, (.10, by(1)), .0); hole = [Bn.line("buttonhole", fr, [(-.10, by(1)), (.05, by(1)), (.22, by(1))], .024, DD, .006, .01, 2, mode="sub"), Bn.line("band_end", fr, [(-.24, top-.06), (-.24, top-.25), (-.24, top-.45)], .024, DD, .006, .01, 3, mode="sub")]
    btn = [grp("Button", [lathe("shank", [0, 0, 0], [[.07, -.08], [.075, .02], [.130, .035], [.138, .062], [.118, .080], [.07, .084], [0, .088]], BR, rotate=[90, 0, 0])], at=o, rotate=e)]
    for sg in (1, -1):
        for i, (Q, v, p) in enumerate(((F, fr, (sg*.86, 9.44)), (F, fr, (sg*1.70, 8.86)), (Hb, bk, (sg*.42, 8.84)), (Hb, bk, (sg*1.46, 8.87)))):
            o, e = Q.frame(v, p, 0); btn.append(lathe(f"Rivet{sg}{i}", o, [[.036, -.03], [.040, .010], [.030, .020], [.016, .026], [0, .038]], BR, rotate=None) | {"rotate": euler(rot(e)@rot([90, 0, 0]))})
    body = grp("Jeans", [grp("cloth", [*base, *fold]), *s_, band, hem, *bp, *hole, hollow, *cut], blend=.03); inside = lambda k: grp("Threads", [*k, {**hollow, "name": "hollow2"}])
    save(CL+"jeans", "c02", "Blue jeans, empty but filled out as if worn, standing on their hems; drawn in decimetres. Mass: hips and seat of rounded-oval section, two legs that narrow to the knee, one a step ahead. Cut: hollow at waist and legs, fly, seat, side and inner seams, yoke, curved pocket mouths. Laid on: waistband, hems and five-cornered back pockets as the cloth's own surface a little proud; ochre thread along every seam. Added: belt loops, brass button and rivets, folds that fan from the crotch, sag behind the knees and pile up on the ankles.",
         T("jeans", ["pants", "trousers", "denim"], {"Cotton": {"material": "cotton", "hollow": True}, "Brass_button": "brass"}, setting=["home", "shop"]), [L("Cotton", U("Jeans", [body, inside(th), *bt, *loops]), .85), L("Brass_button", U("Buttons", btn), .35, 1)])


# ================================================================ puffer jacket (decimetres)
def jacket():
    Y, YD, K, KL, IN, ST, CO = "#d9952c", "#a96a18", "#34383f", "#474c55", "#6c727b", "#c3c6c9", "#34383f"; q_ = np.random.default_rng(43)
    # the lining is the form: chest and arms of an empty body; round it lie tubes of down, each a closed loop of its own thickness
    rows = [(-.3, 1.86, 1.12, .0), (.9, 1.90, 1.16, .0), (2.6, 1.90, 1.14, .02), (4.3, 1.98, 1.14, .02), (5.15, 1.72, .96, -.02), (5.75, 1.16, .80, -.06)]
    core = [*ovals("body", rows, Y), spl("shoulder", [(.35, 6.02, -.10, .56), (1.05, 5.80, -.08, .58), (1.72, 5.42, -.06, .58)], Y, .30, **m_)]
    ab = lambda y: (float(np.interp(y, [r[0] for r in rows], [r[1] for r in rows])), float(np.interp(y, [r[0] for r in rows], [r[2] for r in rows])))
    TB, tubes = [(.62, .400), (1.32, .425), (2.08, .455), (2.82, .420), (3.55, .440), (4.27, .425), (4.93, .375)], []
    for i, (y, r) in enumerate(TB):
        a, b = ab(y); a, b = a+.24-r*.62, b+.24-r*.62; pts = []; m = 15
        for j in range(m):
            t = j/(m-1); th = math.radians(5+350*t); e = min(1, .66+3.2*min(t, 1-t)); w = 1+q_.uniform(-.055, .055); sx, cz = math.sin(th), math.cos(th); k = (abs(sx)**2.5+abs(cz)**2.5)**(-1/2.5)
            pts.append((a*k*sx+(r-r*e*w)*.3*sx, y+q_.uniform(-.025, .025)-.05*abs(sx), b*k*cz+(r-r*e*w)*.6*cz, r*e*w))
        tubes.append(spl(f"tube{i}", pts, Y, .035 if i else .10))
    AR = {"L": [(1.62, 5.30, -.05, .60), (2.18, 4.55, -.04, .66), (2.62, 3.50, .10, .60), (2.80, 2.55, .32, .55), (2.86, 1.35, .62, .50)], "R": [(-1.62, 5.30, -.05, .60), (-2.16, 4.55, -.05, .66), (-2.58, 3.50, .02, .60), (-2.77, 2.55, .18, .55), (-2.85, 1.35, .42, .50)]}
    TU = {q: Tube(p) for q, p in AR.items()}; arms, cuffs, ends = [], [], []
    for q, sg in (("L", 1), ("R", -1)):
        T_ = TU[q]; arms.append(T_.shape("sleeve"+q, Y, .10))
        for i, (u, r) in enumerate(((.10, .36), (.255, .390), (.415, .355), (.565, .375), (.715, .345), (.855, .325))):
            pts = []; m = 11
            for j in range(m): a = 360*j/(m-1)-90*sg; w = 1+(q_.uniform(-.06, .06) if 0 < j < m-1 else 0); pts.append((*T_.on(u+.012*math.cos(math.radians(a+40)), a, .16-r*.66)[0], r*w))
            arms.append(spl(f"arm_tube{q}{i}", pts, Y, .035))
        e, d = T_.at(1)[:3], T_.dir(1)
        cuffs.append(grp("Cuff"+q, [rod("knit", e-d*.26, e+d*.42, .475, K, round=.28), *[rod(f"line{i}", e+d*x, e+d*(x+.012), 1, "#1f2226", mode="seam", blend=.018) for i, x in enumerate((.10, .20, .30))]]))
        ends += [rod("arm", e-d*1.0, e-d*.6, .40, IN), rod("wrist", e-d*1.6, e+d*1.5, .365, IN)]
    # hood: four rolls that run over the head from side to side, a stand-up collar below it
    hood, cx = [], 6.95
    for i, (z, R_, r, y0, ea) in enumerate(((.62, .98, .345, 6.98, 128), (.10, 1.06, .395, 6.98, 126), (-.45, .96, .400, 6.90, 122), (-.92, .62, .385, 6.72, 118))):
        pts = []; m = 11
        for j in range(m): a = math.radians(-ea+2*ea*j/(m-1)); w = 1+q_.uniform(-.045, .045); lean = .34*(1-math.cos(a))*.5; pts.append((R_*math.sin(a)*.94, y0+R_*1.08*math.cos(a), z-lean*(.8 if i < 2 else -.2), r*w))
        hood.append(spl(f"hood{i}", pts, Y, .05 if i else 0))
    hood += [ball("hood_back", [0, 6.75, -.92], [1.75, 2.1, 1.15], Y, blend=.10)]
    neck = [spl(f"collar{i}", [(A*math.sin(t_), y+.13*math.cos(t_)*-1, -.10+B_*math.cos(t_), r) for t_ in np.radians(np.linspace(16, 344, 12))], Y, .04) for i, (A, B_, y, r) in enumerate(((1.02, .86, 5.86, .33), (.90, .80, 6.30, .29)))]
    edge_ = [(.98*.94*math.sin(a), 6.98+1.06*math.cos(a), .60-.17*(1-math.cos(a))+.20) for a in np.radians(np.linspace(-134, 134, 13))]
    face = grp("Hood_edge", [spl("binding", [(x*.96, y-.02, .955+(z-.80)*.80, .125) for x, y, z in edge_], K)])
    hollow_h = [ball("head", [0, 6.98, -.12], [1.62, 1.86, 2.00], IN), ball("face", [0, 6.98, .75], [1.56, 1.84, 2.4], IN, blend=.1), S("cylinder", "neck", [0, 6.1, -.10], [1.42, 1.6, 1.22], IN, blend=.1)]
    hollow = {**grp("hollow", [*bigger(core, -.02, IN), *hollow_h, *[bigger([TU[q].shape("arm", IN)], -.06, IN)[0] for q in "LR"], *ends, box("down", [0, -.6, 0], [.1, .1, .1], IN)]), "mode": "sub"}
    # the front opens above the slider: a V between chest and chin
    vp = [(-.03, 4.55), (.03, 4.55), (.62, 6.62), (-.62, 6.62)]; V_ = lambda c, z0=-.05: {**poly("vee", vp, z0, 4, c), "mode": "sub"}
    F = Cloth([*core, *tubes, *neck]); fr, bk = F.fr, F.bk
    band = grp("Hem_band", [*bigger(core, .15, K), box("strip", [0, .17, 0], [9, .40, 9], K, mode="intersect", blend=.07), *[box(f"line{i}", [0, y, 0], [9, .012, 9], "#1f2226", mode="seam", blend=.018) for i, y in enumerate((.10, .20))], {**hollow, "name": "hollow4"}])
    # zip: a dark tape on the form in the gap between the tube ends, teeth as one ladder clipped to it
    tz = bigger(core, .16, K); lane = lambda n, w, c, e=0: grp(n, [box("gap", [0, 2.25, 2], [2*w, 4.7, 4], c), {**poly("open", [(-.03-w, 4.50), (.03+w, 4.50), (.62+w, 6.45), (-.62-w, 6.45)], 0, 4, c), "blend": .0}], mode="intersect")
    form = lambda g, c: bigger([*core, S("cylinder", "neck", [0, 6.0, -.10], [1.46, 1.1, 1.30], c, blend=.25)], g, c)
    tape_ = grp("Zip_tape", [*form(.17, K), lane("lane", .175, K), {**hollow, "name": "hollow3"}, V_(K), cutbox("low", K, .02)])
    teeth = grp("Zip_teeth", [*form(.205, ST), lane("lane", .055, ST), {**grp("ladder", [box("bar", [0, 3.3, 1.5], [3, .040, 3], ST, repeat=lin(1, 82, 1, 0, .080, 0))]), "mode": "intersect"}, {**grp("core", form(.10, ST)), "mode": "sub"}, V_(ST), cutbox("low", ST, .04)])
    o, e = Cloth(form(.20, ST)).frame(fr, (0, 4.50)); sl = puller("Slider", o, e, ST, KL, .40)
    # slanting pockets with a welt and a short zip; tucks in the seams between the tubes
    det, pt = [], []
    for sg in (1, -1):
        w = [(sg*1.02, 2.78), (sg*1.14, 2.25), (sg*1.27, 1.72), (sg*1.36, 1.38)]
        W_ = Cloth(bigger(core, .385)); det += [over_(f"welt{sg}", core, [box("w", [0, 0, 1.5], [.30, 1.62, 3], Y, round=.0, rotate=[0, 0, 0]) | {"at": [sg*1.17, 2.10, 1.5], "rotate": [0, 0, sg*13]}], .385, Y, .07), W_.line(f"pocket{sg}", fr, w, .040, K, .012, .01, 4, mode="sub")]
        o, e = W_.frame(fr, (w[0][0], w[0][1]-.10), -.01); a_, b_ = puller(f"Pocket_pull{sg}", o, e, ST, KL, .26); pt += [a_, b_]
    tuck = []
    for i, (y, r) in enumerate(TB[1:-1]):
        ys = (TB[i][0]+y)/2
        for v, n_, xs in ((fr, "f", (.52, .95, 1.42, -.48, -1.02, -1.45)), (bk, "b", (-1.35, -.75, -.15, .45, 1.10, 1.5))):
            for j, x in enumerate(xs):
                if (i+j) % 2: continue
                x += q_.uniform(-.10, .10); l = q_.uniform(.15, .24); up_ = 1 if j % 4 < 2 else -1; tuck.append(F.line(f"tuck{n_}{i}{j}", v, [(x, ys-.03*up_), (x+.03, ys+up_*l*.5), (x+q_.uniform(-.05, .09), ys+up_*l)], .034, Y, .008, .05, 2, fade=True, mode="sub"))
    # hanging loop inside the neck; drawcords out of the hood
    cords = []
    for sg in (1, -1):
        x0, y0, z0 = [float(np.interp(.955 if sg > 0 else .045, np.linspace(0, 1, 13), [p[i] for p in edge_])) for i in range(3)]; P_, N = F.at(fr, [(sg*.60, 5.55), (sg*.64, 5.0+.12*(sg < 0)), (sg*.62, 4.62+.18*(sg < 0))], .045)
        cords += [spl(f"cord{sg}", [(x0, y0, z0+.12, .034), (sg*.66, 6.02, float(P_[0][2])+.10, .034), *[(*p, .034) for p in P_]], KL), rod(f"stop{sg}", P_[-1]+V(0, .02, 0), P_[-1]-V(0, .20, -.01), .055, K, round=.5)]
    body = grp("Jacket", [*core, *tubes, *arms, *neck, *tuck, *det, grp("hood", hood, blend=.05), hollow, {**poly("wide_vee", [(-.13, 4.50), (.13, 4.50), (.75, 6.62), (-.75, 6.62)], -.05, 4, Y), "mode": "sub", "blend": .04}, box("zip_lane", [0, 2.3, 1.95], [.27, 4.9, 3.8], Y, mode="sub", blend=.05), cutbox("hem_cut", Y, .10)], blend=0)
    face_ = grp("Face", [face, {**hollow, "name": "hollow5"}])
    save(CL+"jacket", "c02", "Puffer jacket with hood, empty but filled out as if worn, standing on its hem; drawn in decimetres. Mass: a plain form of chest, shoulders and bent sleeves; round it tubes of down, each one loop of its own thickness that swells and shrinks along its way and is pinched at the zip. Hood of four rolls from ear to ear with a bound edge, stand-up collar of two. Cut: hollow with its lining, V open above the slider, slanting pockets, short tucks in the quilting seams. Added: hem band, cuffs, zip with teeth and pullers, drawcords.",
         T("jacket", ["coat", "puffer jacket", "hoodie", "winter coat"], {"Synthetic": {"material": "synthetic", "hollow": True}, "Steel_zip": "steel"}, setting=["home", "shop"]), [L("Synthetic", U("Jacket", [body, face_, band, *cuffs_open(cuffs, ends), tape_, *cords, sl[1], *pt[1::2]]), .6), L("Steel_zip", U("Zip", [teeth, sl[0], *pt[::2]]), .3, 1)])
def cuffs_open(cuffs, ends): return [grp(c["name"], [*c["children"], {**ends[2*i+1], "mode": "sub"}]) for i, c in enumerate(cuffs)]


# ================================================================ t-shirt (decimetres)
def t_shirt():
    C, CD, CI, CL_ = "#c4483f", "#8f2f2a", "#a53a33", "#cf5a4e"; t = .10
    rows = [(-.8, 2.02, .82, .02), (.4, 2.00, .82, .02), (2.2, 1.93, .80, .02), (3.9, 1.98, .85, .03), (5.1, 2.06, .86, .01), (5.9, 1.86, .74, -.04)]
    torso = [*ovals("body", rows, C), spl("shoulder", [(.35, 6.62, -.10, .40), (1.05, 6.45, -.09, .42), (1.72, 6.13, -.07, .45)], C, .30, **m_), ball("chest", [.92, 4.85, .50], [1.5, 1.8, .80], C, blend=.35, **m_), ball("blade", [.90, 5.05, -.50], [1.5, 1.9, .85], C, blend=.35, **m_)]
    P = {"L": [(1.62, 5.86, -.05, .62), (2.12, 5.42, -.02, .665), (2.62, 4.84, .05, .70), (3.10, 4.22, .10, .725)], "R": [(-1.62, 5.86, -.05, .62), (-2.10, 5.40, -.05, .665), (-2.57, 4.80, -.02, .70), (-3.02, 4.16, .02, .725)]}
    TU = {q: Tube(p) for q, p in P.items()}; sl = [TU[q].shape("sleeve"+q, C, .16) for q in "LR"]
    # big soft waves of the hanging cloth: they reach the hem and the inside follows them, so the hem runs in waves
    F0 = Cloth(torso); wave = []
    for i, (v, x, top, w, dx, d) in enumerate(((F0.fr, -1.45, 2.9, .34, .10, .72), (F0.fr, -.55, 1.9, .30, -.06, .74), (F0.fr, .62, 2.4, .32, .05, .73), (F0.fr, 1.55, 3.1, .33, -.12, .72), (F0.bk, -1.30, 2.6, .33, .08, .72), (F0.bk, -.25, 3.2, .32, .05, .74), (F0.bk, .85, 2.2, .31, -.05, .73), (F0.bk, 1.62, 3.0, .32, -.10, .72))):
        A_, _ = F0.at(v, [(x+dx*u, top*(1-u)-.35*u) for u in (0, .35, .7, 1)], [-w*1.02, -w*(d+.14), -w*d, -w*(d-.06)]); wave.append(spl(f"wave{i}", np.column_stack([A_, [w*.80, w*.95, w, w*1.05]]), C, .22))
    base = [*torso, *wave, *sl]; F = Cloth(base); fr, bk = F.fr, F.bk
    fold = folds(F, C, [("d1", fr, [(1.42, 5.75), (1.12, 5.05), (.62, 4.42)], .15), ("d2", fr, [(-1.38, 5.80), (-1.15, 5.15), (-.78, 4.55)], .15), ("d3", fr, [(1.78, 4.45), (1.25, 4.05), (.55, 3.85)], .15), ("d4", fr, [(-1.80, 4.35), (-1.30, 3.88), (-.60, 3.62)], .16), ("d5", fr, [(1.80, 3.75), (1.35, 3.42), (.85, 3.35)], .12),
        ("b1", bk, [(-1.75, 4.40), (-1.2, 4.05), (-.45, 3.98)], .15), ("b2", bk, [(1.78, 4.35), (1.25, 3.92), (.55, 3.72)], .15), ("b3", bk, [(-1.30, 5.85), (-1.10, 5.25), (-.95, 4.65)], .14), ("b4", bk, [(1.32, 5.80), (1.08, 5.15), (.98, 4.6)], .14), ("b5", bk, [(-.55, 5.98), (0, 5.82), (.55, 5.96)], .12)], .79)
    for q, rows_ in (("L", ((.40, .13, 20, 200, .05), (.62, .12, 60, 240, -.05), (.52, .11, 220, 380, .06))), ("R", ((.42, .13, 140, 330, -.05), (.60, .11, 160, 340, .06), (.50, .11, -40, 120, .05)))):
        fold += [TU[q].ring(f"sleeve_fold{q}{i}", u, r, C, a0, a1, lift=-r*.70, slant=k, m=6, fade=True, blend=r*1.1) for i, (u, r, a0, a1, k) in enumerate(rows_)]
    ends = [rod("open"+q, TU[q].at(.93)[:3], TU[q].at(1)[:3]+TU[q].dir(1)*1.4, 1.2, C, mode="sub", blend=.03) for q in "LR"]
    hollow = wall(base, t, CI); hem = cutbox("hem_cut", C, 0, blend=.03)
    # neck hole, deeper in front; a ribbed band sewn round it
    nk = lambda n, e, c, **k: grp(n, [S("cylinder", "front", [0, 6.92, .95], [2*(.86+e), 2.0, 2*(1.02+e)], c, axis="z"), S("cylinder", "back", [0, 6.92, -1.05], [2*(.86+e), 2.0, 2*(.40+e)], c, axis="z", blend=.04)], **k)
    band = grp("Neck_band", [grp("where", [nk("o", .235, CL_)]), {**grp("skin", bigger(torso, .050, CL_)), "mode": "intersect", "blend": .06}, grp("ribs", [box("rib", [0, 0, 0], [.020, 3, .9], CD, repeat=rad(92, 1.05))], at=[0, 6.6, -.02], mode="sub", blend=.012), over_("under", torso, [nk("o2", .225, CL_)], .030, CL_, .03), {**hollow, "name": "hollow2"}, nk("hole", 0, CL_, mode="sub", blend=.03)])
    # the ribs' cuts go through the band only: the shirt's own cloth lies under it
    g = lambda n, v, p, w=.024, m=4: F1.line(n, v, p, w, CD, .004, .015, m, mode="sub"); F1 = Cloth([*base, *fold]); s_ = []
    for sg, v in ((1, F.rt), (-1, F.lt)):
        s_ += [g(f"side_seam{sg}", v, [(0, 3.6), (0, 2.6), (0, 1.4), (0, .02)])]
        T_ = TU["L" if sg > 0 else "R"]; e, d = T_.at(1)[:3], T_.dir(1)
        for i, u in enumerate((.735, .765)): q = T_.at(u); s_.append(grp(f"cuff_line{sg}{i}", [rod("r", q[:3], q[:3]+T_.dir(u)*3, 1.15, CD)], mode="seam", blend=.016))
        s_ += [grp(f"armhole{sg}", [S("cylinder", "c", [sg*4.60, 5.15, -.02], [2*2.86, 6, 2*4.2], CD, axis="z")], mode="seam", blend=.018), F1.line(f"shoulder_seam{sg}", F.dn, [(sg*1.02, -.16), (sg*1.45, -.15), (sg*1.85, -.13)], .022, CD, .004, .01, 4, mode="sub")]
    s_ += [box(f"hem_line{i}", [0, y, 0], [9, .010, 9], CD, mode="seam", blend=.016) for i, y in enumerate((.27, .33))]
    shirt = grp("Shirt", [grp("cloth", [*base, *fold]), *s_, hollow, *ends, nk("neck_hole", .03, C, mode="sub"), hem])
    save(CL+"t_shirt", "c02", "Plain red T-shirt, empty but filled out as if worn, standing on its hem; drawn in decimetres. Mass: a flat torso of rounded-oval section with soft shoulders, two short wide sleeves that hang down. Big soft waves run to the hem and the inside follows them, so the hem runs in waves. Cut: hollow at hem, neck and sleeves; side, shoulder and armhole seams, double stitch lines. Laid on: ribbed neck band, the shirt's own surface a little proud with ribs cut round it. Added: drag folds from shoulders, armpits and sides.",
         T("t_shirt", ["shirt", "tee", "top"], {"Cotton": {"material": "cotton", "hollow": True}}, setting=["home", "shop"]), [L("Cotton", U("T_shirt", [shirt, band]), .9)])


# ================================================================ sock (decimetres)
def sock():
    W, WD, IN, A, AD, B_ = "#efe6d3", "#c9bda3", "#d8ccb3", "#2f7d80", "#22595c", "#e0893c"; t = .075; ax = -.60
    leg = [spl(f"leg{i}", [(x, 3.30, ax, .455), (x, 2.55, ax-.01, .450), (x, 1.80, ax+.01, .400), (x, 1.15, ax+.03, .375), (x, .62, ax+.02, .400)], W, .30 if i else 0) for i, x in enumerate((-.045, .045))]
    foot = [ball("heel", [0, .42, -.69], [.84, .84, .90], W, blend=.25), box("sole", [0, .33, .05], [.76, .64, 1.70], W, round=.85, blend=.20), spl("instep", [(0, 1.02, -.42, .36), (0, .74, -.02, .385), (0, .52, .42, .40), (0, .44, .88, .385)], W, .25), ball("ball", [.02, .37, .78], [.98, .72, 1.10], W, blend=.22), ball("toe", [.03, .36, 1.14], [.88, .68, .82], W, blend=.18)]
    TL = Tube([(0, 3.30, ax, .455), (0, 2.55, ax-.01, .450), (0, 1.80, ax+.01, .400), (0, 1.15, ax+.03, .375), (0, .62, ax+.02, .400)]); low = lambda c: cutbox("floor", c, .03, blend=.14); top = 3.02
    fold = [TL.ring(f"sag{i}", u, r, W, a0, a1, lift=-r*.44, slant=k, m=7, fade=True, blend=r*1.05) for i, (u, r, a0, a1, k) in enumerate(((.625, .150, -120, 115, .024), (.690, .155, 60, 300, -.022), (.755, .150, -110, 130, .026), (.815, .130, 90, 270, -.016), (.570, .125, 40, 240, .018)))]
    F0 = Cloth([*leg, *foot]); fold += folds(F0, W, [("arch1", F0.rt, [(-.30, .95), (-.05, .70), (.12, .40)], .085), ("arch2", F0.lt, [(-.34, .92), (-.08, .66), (.08, .36)], .085), ("arch3", F0.rt, [(-.05, 1.02), (.18, .80), (.36, .55)], .070)], .60)
    base = [*leg, *foot, *fold]; F = Cloth(base); skin = lambda g, c: bigger(base, g, c)
    # colour: bands and pockets of another yarn, each the sock's own surface a hair proud, so that there is a real edge
    slab = lambda y, z, h, tilt, c, keep=None: [grp("s", [box("b", [0, 0, 0], [3, h, 3 if keep is None else keep], c, rotate=[tilt, 0, 0])], at=[0, y, z])]
    band = lambda n, reg, c, g=.020: over_(n, base, reg, g, c, .012)
    stripes = [band("Stripe1", slab(2.16, ax, .20, 0, A), A), band("Stripe2", slab(1.93, ax, .085, 2, B_), B_), band("Stripe3", slab(1.70, ax, .20, 4, A), A)]
    around = lambda n, z, y, a, h, c: band(n, slab(y, z, h, a, c, 2.6), c)
    stripes += [around("Stripe4", .20, .50, 112, .17, A), around("Stripe5", .40, .48, 107, .080, B_), around("Stripe6", .60, .46, 102, .17, A)]
    heel = band("Heel", [grp("pocket", [S("cylinder", "c", [0, .20, -1.02], [1.62, 3, 1.42], B_, axis="x"), box("behind", [0, 0, -1.32], [3, 3, 1.9], B_, mode="intersect", blend=.10)])], B_, .034); toe = band("Toe", [box("t", [0, .4, 1.78], [3, 3, 1.70], B_, rotate=[-6, 0, 0])], B_, .034)
    G = Cloth(skin(.034, B_)); hd = "#b06524"
    ln = [G.line(f"gore{sg}", v, [(-1.02, .16), (-.86, .40), (-.62, .60), (-.42, .74)], .018, hd, .004, .012, 4, mode="sub") for sg, v in ((1, F.rt), (-1, F.lt))]+[G.line("toe_seam", F.dn, [(-.41, 1.10), (-.24, 1.21), (.02, 1.26), (.28, 1.21), (.45, 1.10)], .020, hd, .004, .012, 4, mode="sub")]
    # cuff: thick ribs with a rolled hem line, a little wider than the leg
    cuff = grp("Cuff", [*bigger(leg, .055, W), box("strip", [0, top-.33, ax], [3, .70, 3], W, mode="intersect", blend=.05), grp("ribs", [box("rib", [0, 0, 0], [.042, .56, .20], WD, repeat=rad(30, .565))], at=[0, top-.37, ax], mode="sub", blend=.035)])
    inner = {**grp("hollow", [*bigger([*leg, *foot], -t, IN), box("k", [0, 0, 0], [.02, .02, .02], IN)]), "mode": "sub"}
    body = grp("Sock", [*base, *stripes, heel, toe, *ln, cuff, inner, cutbox("top_cut", W, None, top, blend=.045), low(W)])
    save(CL+"sock", "c02", "Striped cotton sock standing on its sole as if worn, drawn in decimetres. Mass: a leg of slightly oval section that turns through the ankle into a foot with a full heel and a flat round toe. Cut: hollow from the cuff to the toe, ribs in the cuff, gore and toe seams. Laid on: heel, toe and stripes of other yarn, each the sock's own surface a hair proud, square to the leg and to the foot. Added: folds where it sags at the ankle and pulls over the arch.",
         T("sock", ["socks", "stocking"], {"Cotton": {"material": "cotton", "hollow": True}}, mount="surface", setting=["home"]), [L("Cotton", U("Sock", [body], at=(0, -.003, -.018)), .9)])


# ================================================================ glove (decimetres)
def glove():
    P, PD, PL, C, IN = "#6a6fb4", "#474b85", "#7b80c4", "#e9dfc8", "#474a80"
    palm = [spl(f"palm{i}", [(x*.90, .62, 0, .232), (x*.95, .90, .0, .215), (x, 1.20, .0, .215), (x*1.02, 1.44, -.005, .185)], P, .16 if i else 0) for i, x in enumerate((-.27, 0, .27))]+[ball("heel", [-.12, 1.0, -.10], [.80, .85, .42], P, blend=.15), ball("mount", [.24, 1.02, -.10], [.50, .72, .46], P, blend=.15)]
    # fingers of an easy hand: they fan a little and bend towards the palm (-z), each by its own amount
    fg = {"index": [(.330, 1.42, 0, .152), (.385, 1.74, .015, .146), (.430, 2.02, -.015, .142), (.455, 2.27, -.095, .132)], "middle": [(.110, 1.45, .01, .155), (.130, 1.82, .03, .149), (.140, 2.14, .0, .145), (.145, 2.42, -.085, .134)],
          "ring": [(-.110, 1.44, .005, .152), (-.140, 1.79, .015, .145), (-.170, 2.08, -.03, .141), (-.190, 2.33, -.125, .131)], "little": [(-.325, 1.36, -.01, .140), (-.400, 1.64, -.01, .131), (-.465, 1.87, -.055, .127), (-.510, 2.07, -.140, .118)],
          "thumb": [(.24, .88, -.04, .190), (.46, 1.08, -.07, .178), (.645, 1.33, -.09, .160), (.735, 1.58, -.125, .150), (.770, 1.75, -.165, .136)]}
    TF = {n: Tube(p) for n, p in fg.items()}; fingers = [spl(n, p, P, .045 if n != "thumb" else .12) for n, p in fg.items()]
    base = [*palm, *fingers]; F = Cloth(base); fr, bk = F.fr, F.bk
    # soft creases at the joints: stretched over the knuckle, pushed together on the palm side; pulls at the wrist and the thumb
    soft = []
    for n, us in (("index", (.40, .72)), ("middle", (.40, .72)), ("ring", (.40, .72)), ("little", (.40, .70)), ("thumb", (.62,))):
        for i, u in enumerate(us): soft.append(TF[n].ring(f"joint_{n}{i}", u, .030, P, 95, 265, lift=.008, m=5, fade=True, blend=.045, mode="sub")); soft.append(TF[n].ring(f"roll_{n}{i}", u+.075, .036, P, 110, 250, lift=-.022, m=5, fade=True, blend=.04))
    soft += folds(F, P, [("p1", fr, [(-.36, .76), (-.33, .90), (-.27, 1.06)], .055), ("p2", fr, [(-.14, .75), (-.13, .88), (-.09, .99)], .050), ("p3", fr, [(.10, .75), (.12, .90), (.10, 1.04)], .055), ("p4", fr, [(.32, .78), (.40, .92), (.50, 1.06)], .055), ("q1", bk, [(-.30, .77), (-.24, .92), (-.16, 1.04)], .055), ("q2", bk, [(0, .76), (.02, .90), (.02, 1.02)], .05), ("q3", bk, [(.26, .76), (.27, .88), (.24, 1.0)], .05), ("web", fr, [(.40, 1.38), (.47, 1.26), (.55, 1.22)], .05)], .72)
    soft += dents(F, P, [("life", bk, [(-.38, 1.30), (-.20, 1.12), (-.13, .88)], .05), ("cross", bk, [(.36, 1.26), (.05, 1.24), (-.30, 1.34)], .045), ("g1", fr, [(.22, 1.52), (.22, 1.40), (.20, 1.25)], .045), ("g2", fr, [(0, 1.54), (0, 1.40), (.01, 1.26)], .045), ("g3", fr, [(-.225, 1.50), (-.215, 1.38), (-.18, 1.24)], .045)], .34)
    G = Cloth([*base, *soft]); seam = [G.line("gusset_front", fr, [(.10, .80), (.22, .98), (.36, 1.20), (.47, 1.35)], .014, PD, .003, .008, 4, mode="sub"), G.line("gusset_back", bk, [(-.05, .80), (-.16, 1.02), (-.32, 1.22), (-.46, 1.35)], .014, PD, .003, .008, 4, mode="sub")]
    # colour block: the tips of the fingers and one band over the knuckles, a hair proud
    tips = [over_("Tip_"+n, [spl(n, p, C)], [rod("w", TF[n].at(u)[:3], TF[n].at(1)[:3]+TF[n].dir(1)*.4, .4, C)], .014, C, .010) for (n, p), u in zip(fg.items(), (.80, .81, .80, .78, .83))]
    # cuff: upright ribs round an oval, drawn in at the wrist, a stripe of the second yarn, a rolled edge
    a_, b_ = .400, .205; ribs = []; m = 26; oval = lambda n, g, y0, y1, c: grp(n, [S("cylinder", "o", [0, (y0+y1)/2, 0], [2*(a_+g), y1-y0, 2*(b_+g)], c)])
    th = np.linspace(0, 2*math.pi, 721); arc = np.r_[0, np.cumsum(np.hypot(np.diff(a_*np.sin(th)), np.diff(b_*np.cos(th))))]
    for i in range(m):
        q = float(np.interp(arc[-1]*i/m, arc, th)); sx, cz = math.sin(q), math.cos(q); ribs.append(spl(f"rib{i}", [((a_+e)*sx, y, (b_+e)*cz, .044) for y, e in ((-.05, .030), (.30, .012), (.58, -.004), (.80, -.022))], P, .012))
    cuff = grp("Cuff", [oval("core", .012, -.05, .76, P), *ribs, cutbox("top", P, None, .755, blend=.03)]); stripe = lambda i, y0, y1: grp(f"Cuff_stripe{i}", [oval("core", .024, -.05, .76, C), *[{**x, "color": C, "points": [[*p[:3], round(p[3]+.010, 4)] for p in x["points"]]} for x in ribs[::1]], box("k", [0, (y0+y1)/2, 0], [3, y1-y0, 3], C, mode="intersect")])
    edge = spl("Roll", [((a_+.032)*math.sin(q), .052, (b_+.032)*math.cos(q), .054) for q in np.linspace(0, 2*math.pi, 17)], PL)
    hollow = {**grp("hollow", [S("cylinder", "wrist", [0, .28, 0], [2*(a_-.035), 1.1, 2*(b_-.035)], IN), *bigger(palm[:3], -.075, IN)]), "mode": "sub"}
    save(CL+"glove", "c02", "Knitted woollen glove standing on its cuff as if a hand were in it, back of the hand to the front; drawn in decimetres. Mass: a flat palm, four fingers that fan a little and each bend by their own amount, a thumb out of the side of the palm. Cut: hollow from the cuff, creases at the joints, seam round the thumb. Laid on: finger tips of a second yarn, a hair proud. Added: cuff of 26 upright ribs that draws the wrist in, with a stripe and a rolled edge, soft pulls where cuff and thumb gather the knitting.",
         T("glove", ["gloves", "mitten"], {"Wool": {"material": "wool", "hollow": True}}, mount="surface", setting=["home"]), [L("Wool", U("Glove", [grp("Hand", [*base, *soft, *seam, cutbox("low", P, .60), hollow]), *tips, grp("Cuff_open", [cuff, stripe(0, .27, .47), edge, {**hollow, "name": "hollow2"}, cutbox("floor", P, 0)])], at=(-.012, 0, 0)), .95)])


# ================================================================ spinach (decimetres)
def spinach():
    GA, GB, GC, PA, PB, BN, BD = "#2c6630", "#377537", "#43843c", "#c3d58c", "#a9c56f", "#d9b45f", "#a98336"; TH = .052
    def blade(n, form, c, seed):
        """One blade, its base at the origin, along +y, face to +z: a cap of an ellipsoid less the same cap TH deeper, folded along the middle, waves that grow to the edge, cut to its outline."""
        g = np.random.default_rng(seed); w, l, bow, tipw, lobe = form; A = V(.98, 1.35, bow); y0 = l*.46; ell = lambda e, cc: ball("cap", [0, y0, -A[2]], R(2*(A-e)), cc); F = Cloth([ell(0, c)])
        rows = []
        for i, (sx, y, r, ad) in enumerate(((.80, .16, .110, 1), (.95, .46, .090, 0), (.80, .78, .115, 1))):
            for sg in (1, -1):
                f = g.uniform(.80, 1.20); yy = l*(y+g.uniform(-.05, .05)); x = sg*w*sx; Pn, _ = F.at(F.fr, [(x*.46, yy-l*.13), (x*.80, yy-.02), (x*1.18, yy+l*.06)], [(-1 if ad else 1)*r*f*k for k in ((1.0, .78, .42) if ad else (1.0, .72, .38))]); rows.append((Pn, r*f, ad))
        def solid(e, cc):
            out = [ell(e, cc)]
            for i, (Pn, r, ad) in enumerate(rows): out.append(spl(f"wave{i}", np.column_stack([Pn, np.full(3, max(.012, r-e if ad else r+e))]), cc, .07, **({} if ad else dict(mode="sub"))))
            Pm, _ = F.at(F.fr, [(0, -.12), (0, l*.35), (0, l*.70), (0, l*.98)], [.030, .038, .050, .075]); out.append(spl("fold", np.column_stack([Pm, np.full(4, .085+e)]), cc, .06, mode="sub")); return out
        S0 = Cloth(solid(.0, c)); rib, _ = S0.at(F.fr, [(0, -.06), (0, l*.20), (0, l*.48), (0, l*.74), (0, l*.93)], [-.030, -.022, -.018, -.014, -.012])
        out = [ball("low", [0, l*.36, 0], [2*w, l*.86, 6], c)]
        outline = grp("outline", [S("cylinder", "broad", [0, l*.40, 0], [2*w, 3, l*.92], c, axis="z"), S("cylinder", "tip", [0, l*.62, 0], [2*w*tipw, 3, l*.78], c, axis="z", blend=.10), *([S("cylinder", "lobe", [w*.50, l*.12, 0], [w*.86, 3, l*.42], c, axis="z", blend=.08, **m_)] if lobe else [])], mode="intersect", blend=.022)
        veins = []
        for i, u in enumerate((.18, .42, .66)):
            veins.append(S0.line(f"vein{i}", F.fr, [(.035, l*u), (w*.40, l*(u+.13)), (w*(.80-.10*i), l*(u+.20))], .020, tone_(c), .008, .022, 2, mode="sub", fade=True, **{}) | m_)
        return [grp("sheet", [*solid(0, c), {**grp("inner", solid(TH, c)), "mode": "sub"}, box("front", [0, y0, 2.0-.55], [6, 6, 4], c, mode="intersect"), outline, *veins]), spl("midrib", np.column_stack([rib, [.050, .044, .036, .027, .016]]), PA)]
    tone_ = lambda c: "#"+"".join(f"{int(int(c[i:i+2], 16)*.88+int(PB[i:i+2], 16)*.12):02x}" for i in (1, 3, 5))
    A_, B_, C_ = (.56, 1.20, .60, .74, 0), (.46, 1.32, .50, .66, 1), (.52, 1.04, .72, .86, 0)
    #        turn, rise, roll, reach, blade droop, form, colour, size, where the stem sits in the tie
    rows = [(-72, 3, -8, .42, 2, C_, GA, 1.10, (-.10, -.12)), (-34, 2, -4, .62, 1, B_, GA, 1.12, (-.03, -.16)), (26, 2, 6, .66, 1, C_, GA, 1.22, (.08, -.13)), (68, 3, 10, .42, 2, B_, GA, 1.0, (.15, -.06)),
            (-54, 20, -10, .44, 6, A_, GB, 1.04, (-.14, -.02)), (-17, 19, -4, .68, 6, C_, GB, 1.18, (-.05, -.02)), (17, 21, 5, .62, 8, B_, GB, 1.12, (.05, -.01)), (52, 20, 10, .44, 6, A_, GB, 1.0, (.14, .04)),
            (-38, 44, -8, .42, 12, B_, GC, 1.0, (-.09, .09)), (-2, 41, 0, .52, 10, A_, GC, 1.06, (.0, .12)), (34, 47, 8, .40, 13, C_, GC, 1.0, (.09, .10))]
    leaves, stems = [], []; B0 = V(-.42, .33, 0); g = np.random.default_rng(5)
    for i, (az, el, roll, d_, droop, form, c, k, (oz, oy)) in enumerate(rows):
        a, e = math.radians(az), math.radians(el); d = V(math.cos(a)*math.cos(e), math.sin(e), math.sin(a)*math.cos(e)); p0 = B0+V(0, oy, oz); q0 = B0+V(.10, oy*.8, oz*.8)+d*d_
        e2 = math.radians(el-droop); yv = V(math.cos(a)*math.cos(e2), math.sin(e2), math.sin(a)*math.cos(e2)); up_ = V(0, 1, 0)+V(0, 0, math.sin(math.radians(roll)))-V(.0, 0, 0); M = basis(yv, up_); kids = blade(f"b{i}", form, c, 20+i)
        q0 = V(q0[0], max(q0[1], .235), q0[2]); leaves.append(put(f"Leaf{i}", M, q0, kids, size=k))
        t_ = V(-1.22+g.uniform(-.10, .14), max(.055, .16+oy*.55+g.uniform(-.03, .05)), oz*2.5+g.uniform(-.06, .06)); mid = p0+(q0-p0)*.5+V(-.0, .03, 0)
        stems.append(spl(f"stem{i}", [(*t_, .060), (*(t_+(p0-t_)*.55+V(0, -.01, 0)), .053), (*p0, .050), (*mid, .049), (*(q0-yv*.10-M[:, 2]*.02*k), .047), (*(q0+yv*.06*k-M[:, 2]*.035*k), .042), (*(q0+yv*.24*k-M[:, 2]*.045*k), .026)], PA if i % 3 else "#cfdf9d", 0))
    tie = [spl(f"loop{j}", [(B0[0]+x+.02*math.sin(3*q), B0[1]+.235*math.sin(q)+.0, .270*math.cos(q), .034) for q in np.linspace(0, 2*math.pi, 13)], BN) for j, x in enumerate((-.045, .030))]
    kt = B0+V(-.01, .175, .185); tie += [ball("knot", kt, [.13, .11, .11], BN), spl("end0", [(*kt, .030), (*(kt+V(.10, .06, .07)), .028), (*(kt+V(.20, -.02, .13)), .026)], BN), spl("end1", [(*kt, .030), (*(kt+V(-.10, .05, .08)), .028), (*(kt+V(-.17, -.06, .13)), .026)], BN)]
    ends = box("cut_ends", [-1.19-5, .2, 0], [10, 6, 8], "#dbe6b4", mode="sub", rotate=[0, 0, 0])
    turn = lambda n, k: [grp(n, k, size=.091, at=[-.015, 0, .012], rotate=[0, 40, 0])]      # the open side of the fan looks to the front right
    save(FO+"spinach", "c03", "Tied bunch of spinach lying on its side, drawn in decimetres. Mass: eleven leaves of three unlike outlines in three layers that fan out from the tie; each blade is a thin sheet, a cap of an ellipsoid less the same cap a little deeper, folded along its middle, with waves that grow to the edge. Cut: outline, soft furrows for the side veins, stem ends cut straight. Added: pale midribs that run on into long round stems, gathered by a twine wound twice and knotted, and spreading below it.",
         {"schema": 1, "is": "spinach", "aka": ["spinach leaves", "greens"], "mount": "surface", "setting": ["kitchen"], "layers": {"Vegetable": {"material": "vegetable"}, "Leaf": {"material": "leaf"}, "Rope_tie": {"material": "rope"}}},
         [L("Vegetable", turn("Stems", [grp("stems", stems), ends, cutbox("floor", PA, 0)]), .55), L("Leaf", turn("Leaves", [*leaves, cutbox("floor", GA, 0)]), .5), L("Rope_tie", turn("Tie", tie), .9)])


ONE = {k: v for k, v in list(globals().items()) if k in ("sneaker", "backpack", "jacket", "jeans", "t_shirt", "sock", "glove", "spinach")}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(ONE): ONE[n]()
