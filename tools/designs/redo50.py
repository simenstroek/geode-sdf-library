"""REDO 50: sweater, pajamas, tuxedo, swimsuit, scarf, wallet, umbrella, wig.
Usage: python tools/designs/redo50.py [name ...]   (writes the candidate; no name: all)
Clothes are drawn in decimetres inside one group with `size` per layer; they hang on a wooden hanger that fills their shoulders."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from redo43 import *
from redo43 import folds, dents, wall, cutbox, U, thread
from people import SDF
WD, WL, WX, STL = "#c08a4e", "#d3a263", "#9a6a38", "#c3c7cb"


# ================================================================ the hanger and what hangs on it (decimetres)
def hanger(y, half=2.0, drop=.72, bar=None, z=0, w=.26):
    """Wooden coat hanger, the middle of its arms at height y: a bent bow cut flat front and back, a steel hook in a ferrule. -> (wood, steel)"""
    bow = [(x*half, -drop*abs(x)**1.45, 0, r) for x, r in ((-1, .16), (-.72, .20), (-.36, .235), (0, .27), (.36, .235), (.72, .20), (1, .16))]
    wood = [grp("bow", [spl("bend", bow, WD), ball("hump", [0, .10, 0], [.95, .66, .8], WD, blend=.15), box("flat", [0, 0, 0], [9, 9, w], WD, mode="intersect", blend=.07)])]
    if bar is not None: wood += [cyl("bar", [0, bar, 0], .085, 2*half*.90, WL, axis="x"), *[spl(f"post{s}", [(s*half*.93, -drop*.90, 0, .13), (s*half*.91, (bar-drop*.9)/2, 0, .11), (s*half*.86, bar, 0, .13)], WD, .06) for s in (1, -1)]]
    hook = spl("hook", [(0, .10, 0, .055), (0, .66, 0, .055), (.05, .88, 0, .055), (.27, 1.07, 0, .055), (.41, 1.34, 0, .055), (.33, 1.64, 0, .055), (.05, 1.80, 0, .055), (-.25, 1.70, 0, .055), (-.40, 1.44, 0, .055)], STL)
    st = [hook, ball("tip", [-.40, 1.44, 0], [.17, .17, .17], STL), lathe("ferrule", [0, .44, 0], [[.12, -.06], [.12, .01], [.075, .06]], STL)]
    g = lambda n, k: grp(n, k, at=[0, y, z]); return g("Hanger", wood), g("Hook", st)
def rib_end(n, T_, c, cd, l=.70, r=.44, ribs=26, bore=.33, dark=None):
    """Knitted cuff on the end of a sleeve: a soft ring with ribs cut round it, open below."""
    e, d = T_.at(1)[:3], T_.dir(1); k = [cyl("o", [0, 0, 0], r, l, c, round=.22), grp("ribs", [box("rib", [0, 0, r+.01], [.030, l+.2, .085], cd)], repeat=rad(ribs, 0), mode="sub", blend=.02), cyl("bore", [0, 0, 0], bore, l+.4, dark or cd, mode="sub", blend=.03)]
    return put(n, basis(d, (0, 0, 1)), e+d*l*.30, k)
def cable(F, n, v, x, y0, y1, w, r, c, per=1.05, m=4):
    """Two cords that change places all the way up: one lies over at every other crossing; both sink into the cloth at the ends."""
    out = []; k = int((y1-y0)/per*m)+1; t = np.linspace(0, 1, k); end = np.clip(np.minimum(t, 1-t)*(y1-y0)/.18, 0, 1)
    for s in (0, 1):
        ph = 2*math.pi*(y1-y0)/per*t+math.pi*s; P, _ = F.at(v, [(x+w*math.sin(p), y0+(y1-y0)*u) for p, u in zip(ph, t)], [r*(-.22+.42*math.cos(p)-(1-e)) for p, e in zip(ph, end)]); out.append(spl(f"{n}{s}", np.column_stack([P, np.full(k, r)]), c, .035))
    return out
def flat(n, rows, c, m=5, blend=.3):
    """A flat hanging body: like ovals, with m columns so that front and back stay level."""
    return [spl(f"{n}{i}", [(f*max(0, a-b), y, z, b*(1 if abs(f) < 1 else .97)) for y, a, b, z in rows], c, blend if i else 0) for i, f in enumerate(sorted(np.linspace(-1, 1, m), key=abs))]
def core(shapes):
    """Fewer masses for the inside, which nobody sees up close: of a flat body its middle and outer columns, of a leg its middle one, no waves in the arms."""
    return [x for x in shapes if x["name"] not in ("body1", "body2", "hip1", "hip2", "legL1", "legL2", "legR1", "legR2")]
def near(shapes, *names): return [x for x in shapes if x["name"] in names]
def part(shapes, y0, y1):
    """Only what lies between two heights, for a stripe: whole masses, long cords cut down to that stretch."""
    out = []
    for x in shapes:
        if "points" in x and len(x["points"]) > 7:
            i = [j for j, p in enumerate(x["points"]) if y0-.2 < p[1] < y1+.2]
            if not i: continue
            x = {**x, "points": x["points"][max(0, i[0]-1):i[-1]+2]}
        elif "points" in x and not (min(p[1]-p[3] for p in x["points"]) < y1 and max(p[1]+p[3] for p in x["points"]) > y0): continue
        out.append(x)
    return out
def neckline(F, w, top, front, back, lift=0, m=9, spread=60):
    """The edge of a neck hole on a flat body: w half wide, its lowest points at `front` and `back`. -> (points round it, the cutters)"""
    pts = []
    for v, low, sg in ((Cloth.fr, front, 1), (Cloth.bk, back, -1)):
        q = [(sg*w*math.sin(a), low+(top-low)*(1-math.cos(a))) for a in np.radians(np.linspace(-spread, spread, m))]; pts += [*F.at(v, q, lift)[0]]; pts.append(F.at(Cloth.dn, [(sg*w*1.03, 0)], lift*1.6)[0][0])
    cut = lambda c, e=0: grp("neck_hole", [S("cylinder", "front", [0, top, 1.98], [2*(w+e), 4, 2*(top-front+e)], c, axis="z"), S("cylinder", "back", [0, top, -1.98], [2*(w+e), 4, 2*(top-back+e)], c, axis="z")], mode="sub", blend=.03)
    return pts, cut


# ================================================================ sweater
def sweater():
    C, CD, CI, A, AD, B_, BD = "#ded0b0", "#a8987a", "#bfb08e", "#b5533c", "#8a3c2b", "#3f6b78", "#2c4d57"; t = .13
    rows = [(-.7, 1.96, .60, .02), (.62, 1.98, .61, .02), (1.12, 2.26, .78, .03), (2.4, 2.26, .78, .03), (4.0, 2.20, .76, .03), (5.0, 2.00, .64, .0)]
    torso = [*flat("body", rows, C), spl("shoulder", [(0, 6.02, -.02, .40), (.85, 5.92, -.02, .41), (1.45, 5.72, -.02, .42), (1.98, 5.38, -.02, .43)], C, .32, **m_)]
    P = {"L": [(1.95, 5.30, -.02, .50), (2.52, 4.45, .0, .60), (2.86, 3.30, .06, .61), (2.98, 2.00, .16, .60), (3.02, .95, .28, .60), (3.02, .42, .32, .44)],
         "R": [(-1.95, 5.30, -.02, .50), (-2.48, 4.45, -.03, .60), (-2.84, 3.30, -.02, .61), (-3.02, 2.00, .02, .60), (-3.10, 1.05, .06, .61), (-3.12, .55, .07, .44)]}
    TU = {q: Tube(p) for q, p in P.items()}; sl = [TU[q].shape("sleeve"+q, C, .16) for q in "LR"]
    F0 = Cloth(torso); base = [*torso, *sl]; fr, bk = Cloth.fr, Cloth.bk
    # the body sags over its tight hem; sleeves pile up over the cuffs
    fold = folds(F0, C, [("d1", fr, [(1.72, 4.9), (1.35, 4.2), (1.05, 3.4)], .17), ("d2", fr, [(-1.74, 4.8), (-1.42, 4.0), (-1.20, 3.1)], .17), ("h1", fr, [(-1.95, 1.18), (-1.2, .98), (-.4, 1.12)], .16), ("h2", fr, [(.5, 1.05), (1.25, 1.20), (2.0, 1.02)], .16), ("b1", bk, [(-1.7, 4.8), (-1.3, 4.1), (-1.1, 3.3)], .17), ("b2", bk, [(1.7, 4.7), (1.38, 3.9), (1.2, 3.0)], .17), ("b3", bk, [(-1.8, 1.10), (-.9, 1.02), (0, 1.15)], .16)], .74)
    for q, rw in (("L", ((.30, .15, 200, 350, .03), (.56, .13, 20, 200, -.03), (.80, .15, -60, 170, .02), (.885, .14, 90, 320, -.015))), ("R", ((.28, .15, 10, 160, .03), (.50, .13, 150, 330, .03), (.76, .14, 30, 250, -.02), (.875, .15, -90, 130, .015)))):
        fold += [TU[q].ring(f"pile{q}{i}", u, r, C, a0, a1, lift=-r*.74, slant=k, m=6, fade=True, blend=r*1.2) for i, (u, r, a0, a1, k) in enumerate(rw)]
    F = Cloth([*base, *fold]); cab = []
    for i, (x, w) in enumerate(((0, .23), (1.10, .17), (-1.10, .17))): cab += cable(F, f"cable_f{i}", fr, x, .80, (5.62 if i == 0 else 5.50), w, .115, C, 1.25 if i == 0 else 1.05)
    for i, x in enumerate((.62, -.62)): cab += cable(F, f"cable_b{i}", bk, x, .80, 5.75, .19, .115, C, 1.15)
    full = [*base, *fold, *cab]
    slab = lambda c, ys, g=0: [box(f"s{i}", [0, y, 0], [9, h+g, 9], c) for i, (y, h) in enumerate(ys)]
    red = over_("Stripes_red", part(full, 2.3, 4.2), slab(A, ((3.92, .52), (2.42, .20))), .020, A, .012); blue = over_("Stripes_blue", part(full, 3.28, 4.56), slab(B_, ((3.40, .22), (4.44, .22))), .020, B_, .012)
    # hem: a ribbed band as tight as the body is there
    core = [x for x in torso if x["name"].startswith("body")]
    def ribbed(n, reg, rise, c, cd, cut): return grp(n, [over_("skin", core, reg, rise, c, .05), *cut, over_("under", core, reg, rise-.055, cd, .03)])
    hem = ribbed("Hem", [box("b", [0, .30, 0], [9, .60, 9], C)], .055, C, CD, [grp("ribs", [box("rib", [0, 0, 0], [.032, 1, 5], CD)], at=[0, .35, 0], repeat=lin(25, 1, 1, .155, 0, 0), mode="sub", blend=.02), grp("ribs_side", [box("rib", [0, 0, 0], [9, 1, .032], CD)], at=[0, .35, .02], repeat=lin(1, 1, 3, 0, 0, .15), mode="sub", blend=.02)])
    hollow = wall(core(base), t, CI); hemcut = cutbox("hem_cut", C, 0, blend=.03)
    # neck: an oval hole, deeper in front, and a thick ribbed collar on its edge
    rim, neck = neckline(Cloth(torso), .88, 6.40, 5.58, 6.08, -.04); collar = [spl("roll", [(*p, .165) for p in [*rim, rim[0]]], C)]; rc = curve([(*p, 0) for p in [*rim, rim[0]]], 9)[:, :3]
    rc = rc[np.r_[True, np.linalg.norm(np.diff(rc, axis=0), axis=1) > 1e-6]]; l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rc, axis=0), axis=1))]; rl = []; at_ = lambda u: V([np.interp(u % l_[-1], l_, rc[:, i]) for i in range(3)])
    for i in range(38):
        u = l_[-1]*i/38; c_ = at_(u); d = unit(at_(u+.04)-at_(u-.04)); rl.append(rod(f"rib{i}", c_-d*.013, c_+d*.013, .19, CD, mode="sub", blend=.012))
    collar += [*rl, spl("core", [(*p, .143) for p in [*rim, rim[0]]], CD, .02)]
    g = lambda n, v, p, w=.026: F.line(n, v, p, w, CD, .006, .02, 4, mode="sub"); seam_ = []
    for sg in (1, -1): seam_ += [g(f"raglan_f{sg}", fr, [(sg*.95, 5.98), (sg*1.42, 5.35), (sg*1.86, 4.62), (sg*2.02, 4.25)]), g(f"raglan_b{sg}", bk, [(sg*.95, 5.98), (sg*1.42, 5.35), (sg*1.86, 4.62), (sg*2.02, 4.25)])]
    cuffs = [rib_end("Cuff"+q, TU[q], C, CD, .74, .47, 26, .34, CI) for q in "LR"]
    ends = [rod("open"+q, TU[q].at(1)[:3]-TU[q].dir(1)*.2, TU[q].at(1)[:3]+TU[q].dir(1)*.4, .34, CI, mode="sub") for q in "LR"]
    wood, steel = hanger(5.92, 1.92, .60)
    body = grp("Sweater", [grp("cloth", full, blend=0), red, blue, hem, *seam_, hollow, *ends, neck(CI), hemcut])
    save(CL+"sweater", "c02", "Knitted sweater on a wooden hanger, drawn in decimetres. Mass: a flat hanging body whose shoulders take the slope of the hanger, two long sleeves that fall by their weight, one a little in front of the other. The body sags over a tight ribbed hem, the sleeves pile up over ribbed cuffs. Broad cables of two cords that change places; the stripes are the surface itself a hair proud between level planes, cables included, so they run round body and sleeves at one height. Cut: hollow, neck hole, raglan seams, ribs. Added: thick ribbed collar, bent wooden hanger with a steel hook.",
         T("sweater", ["jumper", "pullover"], {"Wool": {"material": "wool", "hollow": True}, "Wood": "wood", "Steel": "steel"}, mount="wall", setting=["home", "bedroom"]),
         [L("Wool", U("Sweater", [body, grp("Collar", collar), *cuffs]), .95), L("Wood", U("Hanger", [wood]), .55), L("Steel", U("Hook", [steel]), .3, 1)])


SH = [(0, 6.02, -.02, .40), (.85, 5.92, -.02, .41), (1.45, 5.72, -.02, .42), (1.98, 5.38, -.02, .43)]        # the line of the shoulders, as the hanger holds them
def over_top(F, x, y0, y1=None, n=4, dx=0, x1=None):
    """Places of an upright line that runs up the front at x, over the shoulder and down the back."""
    yc = float(np.interp(abs(x), [p[0] for p in SH], [p[1] for p in SH])); ys = [y0, y0+(yc-y0)*.45, yc-1.25, yc-.45, yc+.05]; w = lambda y: x+dx*(1-(y-y0)/(yc-y0))
    a = F.at(Cloth.fr, [(w(y), y) for y in ys])[0]; t = F.at(Cloth.dn, [(x, .16), (x, -.20)])[0]; b = F.at(Cloth.bk, [(w(y), y) for y in ys[::-1]])[0]; return np.vstack([a, t, b])
def waves(F0, c, rows, bottom=-.45):
    """Soft waves of hanging cloth that grow downwards and reach the hem, the inside follows them: (view, x, top, width, drift, how deep it lies)."""
    out = []
    for i, (v, x, top, w, dx, d) in enumerate(rows):
        A_, _ = F0.at(v, [(x+dx*u, top*(1-u)+bottom*u) for u in (0, .35, .7, 1)], [-w*1.02, -w*(d+.14), -w*d, -w*(d-.06)]); out.append(spl(f"wave{i}", np.column_stack([A_, [w*.80, w*.95, w, w*1.05]]), c, .22))
    return out

def btn(n, at, ro, rr, c, th):
    """Sewn button: a dished disc with four holes and a cross of thread. -> (button, thread)"""
    return grp(n, [lathe("disc", [0, 0, 0], [[rr*.86, -rr*.30], [rr, -rr*.12], [rr, rr*.14], [rr*.90, rr*.28]], c, rotate=[90, 0, 0]), S("cylinder", "dish", [0, 0, rr*.34], [rr*1.42, rr*.34, rr*1.42], c, axis="z", mode="sub", round=.25), cyl("holes", [rr*.26, rr*.26, 0], rr*.14, rr*3, "#4a4a50", axis="z", mode="sub", mirror="xy")], at=at, rotate=ro), \
        grp(n+"_thread", [box("a", [0, 0, rr*.0], [rr*.86, rr*.17, rr*.52], th, rotate=[0, 0, 45], round=.4), box("b", [0, 0, rr*.0], [rr*.86, rr*.17, rr*.54], th, rotate=[0, 0, -45], round=.4)], at=at, rotate=ro)


# ================================================================ pajamas
def pajamas():
    C, CD, CI, ST_, W, WD_, BT = "#b4cce4", "#6f8fb4", "#cddceb", "#5580b8", "#f3efe4", "#c9c2b0", "#f6f2e8"; t = .10; Y0 = 6.62
    rows = [(-.7, 2.34, .62, .02), (2.2, 2.24, .66, .03), (4.4, 2.12, .64, .02), (5.0, 1.95, .58, .0)]
    torso = [*flat("body", rows, C), spl("shoulder", SH, C, .30, **m_)]; F0 = Cloth(torso); fr, bk = Cloth.fr, Cloth.bk
    wv = waves(F0, C, ((fr, -1.55, 3.4, .30, .10, .74), (fr, .85, 2.6, .28, -.08, .76), (bk, -1.2, 3.0, .30, -.10, .74), (bk, .15, 3.8, .28, .08, .76), (bk, 1.45, 2.8, .30, .10, .74)))
    P = {"L": [(1.95, 5.28, -.02, .50), (2.46, 4.40, .02, .58), (2.84, 3.20, .10, .59), (3.04, 2.00, .20, .60), (3.16, .30, .36, .63)], "R": [(-1.95, 5.28, -.02, .50), (-2.42, 4.40, -.03, .58), (-2.80, 3.20, -.02, .59), (-3.04, 2.00, .02, .60), (-3.24, .42, .08, .63)]}
    TU = {q: Tube(p) for q, p in P.items()}; sl = [TU[q].shape("sleeve"+q, C, .16) for q in "LR"]; base = [*torso, *wv, *sl]
    fold = folds(F0, C, [("d1", fr, [(1.70, 4.95), (1.40, 4.3), (1.15, 3.5)], .15), ("d2", fr, [(-1.72, 4.9), (-1.45, 4.2), (-1.30, 3.4)], .15), ("b1", bk, [(-1.7, 4.8), (-1.3, 4.2), (-1.0, 3.6)], .15)], .76)
    for q, rw in (("L", ((.24, .13, 190, 340, .03), (.47, .12, 20, 190, -.03), (.76, .11, 40, 220, .02))), ("R", ((.26, .13, 20, 170, .03), (.45, .12, 170, 340, .03), (.74, .11, 150, 320, -.02)))):
        fold += [TU[q].ring(f"crease{q}{i}", u, r, C, a0, a1, lift=-r*.74, slant=k, m=5, fade=True, blend=r*1.2) for i, (u, r, a0, a1, k) in enumerate(rw)]
    full = [*base, *fold]; F = Cloth(full); hollow = wall(core(base), t, CI)
    # stripes: cords along the cloth, cut to a hair above its surface, so they run where the cloth runs
    lines = [spl(f"up{i}", [(*p, .105) for p in over_top(F, x, -.05, n=4, dx=.06*x)], ST_) for i, x in enumerate(np.linspace(-1.82, 1.82, 8))]
    for q in "LR": lines += [spl(f"arm{q}{i}", [(*p, .105) for p in snap(F.F, [TU[q].on(0, a, 0)[0]-TU[q].dir(0)*.22, *[TU[q].on(u, a, 0)[0] for u in (.08, .22, .43, .65, .90)]])], ST_) for i, a in enumerate(np.arange(0, 360, 60))]
    stripes = over_("Stripes", full, lines, .014, ST_, .008)
    cuffs = []
    for q in "LR":
        T_ = TU[q]; a, b = T_.at(.80), T_.at(1); d = T_.dir(.92); cuffs += [over_("Cuff"+q, sl, [rod("c", T_.at(.885)[:3], b[:3]+d*.8, .95, ST_)], .045, ST_, .03), over_("Cuff_piping"+q, sl, [rod("c", T_.at(.878)[:3], T_.at(.892)[:3], .95, W)], .075, W, .02)]
    ends = [rod("open"+q, TU[q].at(.975)[:3], TU[q].at(1)[:3]+TU[q].dir(1)*1.4, .80, ST_, mode="sub", blend=.03) for q in "LR"]
    # the front laps over: an edge with piping from the V to the hem, five buttons
    fold_edge = [F.line("front_edge", fr, [(-.30, 4.72), (-.30, 3.2), (-.31, 1.6), (-.33, -.05)], .045, CD, .01, .02, 3, mode="sub"), F.line("front_piping", fr, [(-.24, 4.72), (-.24, 3.2), (-.25, 1.6), (-.27, -.05)], .040, W, .012, 0, 3)]
    vee = lambda c, g=0: {**poly("vee", [(-.05, 4.55-g), (.05, 4.55-g), (.80+g, 6.7), (-.80-g, 6.7)], -.02, 4, c), "mode": "sub", "blend": .03}
    neckb = lambda c, g=0: S("cylinder", "neck_back", [0, 6.62, -1.98], [1.56+2*g, 4, 1.04+2*g], c, axis="z", mode="sub", blend=.03)
    # collar: a second cloth that lies on the shoulders, two pointed leaves in front with a notch above short lapels
    leaf = poly("leaf", [(.44, 5.52), (1.16, 5.40), (1.44, 5.62), (1.39, 6.6), (.30, 6.6)], -.02, 3, C); lap = poly("lapel", [(-.05, 4.50), (.10, 4.50), (.98, 5.06), (1.02, 5.36), (.40, 5.50), (.40, 6.2), (.2, 6.2)], .0, 3, C)
    rear = grp("rear", [S("cylinder", "fall", [0, 6.35, -1.98], [2.76, 4, 1.62], C, axis="z")])
    lapels = over_("Lapels", near(torso, "body0", "body1", "body2", "shoulder"), [grp("both", [lap], **m_)], .075, C, .03); collar = over_("Collar", near(torso, "body0", "body1", "body2", "shoulder"), [grp("both", [leaf], **m_), rear], .095, C, .04)
    G = Cloth(bigger(torso, .080)); G2 = Cloth(bigger(torso, .098)); pip = [G.line(f"lapel_piping{sg}", fr, [(sg*x, y) for x, y in ((.12, 4.56), (.52, 4.79), (.93, 5.05), (.97, 5.20), (.98, 5.32))], .036, W, 0, 0, 1) for sg in (1, -1)]
    side = lambda sg: np.vstack([G2.at(fr, [(sg*x, y) for x, y in ((.46, 5.55), (.80, 5.48), (1.12, 5.44), (1.32, 5.56), (1.375, 5.80))])[0], G2.at(Cloth.dn, [(sg*1.37, .22), (sg*1.36, -.12)])[0]])
    pip.append(spl("collar_piping", [(*p, .036) for p in np.vstack([side(-1), G2.at(bk, [(1.36*math.sin(a), 6.35-.79*math.cos(a)) for a in np.radians((-72, -48, -24, 0, 24, 48, 72))])[0], side(1)[::-1]])], W))
    pocket = [over_("Pocket", near(torso, "body0", "body2", "body4"), [poly("p", [(.86, 4.36), (1.72, 4.36), (1.72, 3.52), (1.62, 3.40), (.96, 3.40), (.86, 3.52)], 0, 3, C)], .055, C, .02), over_("Pocket_band", near(torso, "body0", "body2", "body4"), [box("b", [1.29, 4.30, 1.5], [.88, .22, 3], ST_)], .070, ST_, .02), over_("Pocket_piping", near(torso, "body0", "body2", "body4"), [box("b", [1.29, 4.18, 1.5], [.88, .055, 3], W)], .095, W, .02)]
    Fp = Cloth(bigger(torso, .055)); pstr = [over_("Pocket_stripes", near(torso, "body0", "body2", "body4"), [box(f"s{i}", [x, 3.77, 1.5], [.21, .72, 3], ST_) for i, x in enumerate((1.30,))], .066, ST_, .008)]
    bts, thr = [], []
    for i, y in enumerate((4.30, 3.32, 2.34, 1.36, .40)):
        o, e = F.frame(fr, (.0, y), .035); b, h = btn(f"button{i}", o, e, .125, BT, CD); bts.append(b); thr.append(h)
    g = lambda n, v, p, w=.024: F.line(n, v, p, w, CD, .004, .015, 4, mode="sub")
    s_ = [g("yoke", bk, [(-1.95, 5.05), (-1, 4.98), (0, 4.96), (1, 4.98), (1.95, 5.05)]), g("pleat0", bk, [(.10, 4.94), (.10, 4.2), (.12, 3.2)], .03), g("pleat1", bk, [(-.10, 4.94), (-.10, 4.2), (-.12, 3.2)], .03)]
    for sg in (1, -1): s_ += [g(f"armhole_f{sg}", fr, [(sg*1.86, 5.60), (sg*1.90, 5.0), (sg*1.98, 4.5), (sg*2.08, 4.1)]), g(f"armhole_b{sg}", bk, [(sg*1.86, 5.60), (sg*1.90, 5.0), (sg*1.98, 4.5), (sg*2.08, 4.1)])]
    s_.append(box("hem_line", [0, .22, 0], [5.0, .010, 9], CD, mode="seam", blend=.014))
    top_ = grp("Top", [grp("cloth", full), stripes, *cuffs, *pocket, *pstr, *s_, *fold_edge, lapels, collar, *pip, hollow, *ends, vee(CI), neckb(CI), cutbox("hem_cut", C, 0, blend=.03)])
    # trousers: hang flat, each leg on its own, turned hems with piping
    legs = []
    for q, sg, z1 in (("L", 1, .10), ("R", -1, -.06)):
        legs += [spl(f"leg{q}{j}", [(sg*.98+o, 6.6, 0, .50), (sg*1.08+o*1.02, 3.0, z1*.4, .47), (sg*(1.17+.07*(sg < 0))+o*1.06, -.7, z1*1.1, .47)], C, .22 if j == 0 else .25) for j, o in enumerate((0, .40, -.40))]
    hips = flat("hip", [(8.1, 1.62, .44, 0), (6.9, 1.84, .50, 0), (6.1, 1.92, .50, 0)], C); tb = [*hips, *legs]; H = Cloth(tb)
    tf = folds(H, C, [("t1", fr, [(.12, 5.75), (.65, 6.05), (1.3, 6.2)], .13), ("t3", fr, [(1.45, 5.2), (1.38, 4.0), (1.45, 2.6)], .15), ("t4", fr, [(-.85, 5.0), (-.95, 3.7), (-.90, 2.2)], .15), ("t5", bk, [(.12, 5.7), (.7, 5.5), (1.4, 5.7)], .13), ("t6", bk, [(-.12, 5.7), (-.7, 5.45), (-1.4, 5.6)], .13), ("t8", bk, [(-1.45, 4.6), (-1.4, 3.3), (-1.5, 1.9)], .15)], .74)
    tall = [*tb, *tf]; J = Cloth(tall); tl = []
    for sg in (1, -1):
        off = .07*(sg < 0)
        for v, nm in ((fr, "f"), (bk, "b")):
            for i, x in enumerate((.40, 1.02, 1.64)): tl.append(spl(f"leg_{nm}{sg}{i}", [(*p, .105) for p in J.at(v, [(sg*(1.02+(x-1.02)*(.95 if y > 5 else .98)+(5.6-y)*.022+off*(1-y/6)), y) for y in ((6.6, 5.4) if i else (5.50,))+(3.8, 2.1, .5)])[0]], ST_))
        tl.append(spl(f"leg_s{sg}", [(*p, .105) for p in J.at(Cloth.rt if sg > 0 else Cloth.lt, [(0, 6.6), (0, 4.6), (0, 2.5), (0, .5)])[0]], ST_))
    tst = over_("Trouser_stripes", tall, tl, .014, ST_, .008)
    th = [over_("Trouser_hems", legs, [box("h", [0, .28, 0], [9, .58, 9], ST_)], .040, ST_, .03), over_("Trouser_piping", legs, [box("h", [0, .60, 0], [9, .06, 9], W)], .070, W, .02)]
    k = lambda n, v, p: J.line(n, v, p, .024, CD, .004, .015, 4, mode="sub"); ts = [k("fly", fr, [(0, 6.9), (0, 6.3), (0, 5.8)]), k("seat", bk, [(0, 6.9), (0, 6.3), (0, 5.8)])]
    pants = grp("Trousers", [grp("cloth", tall), tst, *th, *ts, wall(core(tb), t, CI), cutbox("waist", C, y1=7.75), cutbox("hems", C, 0, blend=.03)])
    lift_ = lambda k: [grp("up", k, at=[0, Y0, 0])]; wood, steel = hanger(5.92, 1.92, .60, bar=-1.35); clip_ = [box(f"peg{s}", [s*1.2, 7.60, 0], [.22, .9, .70], WL, round=.25) for s in (1, -1)]; hang_ = [rod(f"cord{s}", (s*1.2, 7.9, 0), (s*1.2, Y0+4.60, 0), .07, WD) for s in (1, -1)]
    save(CL+"pajamas", "c02", "Blue striped pajamas on a wooden hanger, drawn in decimetres. Mass: a flat hanging top whose shoulders take the slope of the hanger, wide sleeves, and below it the matching trousers, each leg hanging on its own. The stripes are cords laid along the cloth and cut to a hair above it, so they run over the shoulders, down the sleeves and legs and through the folds. Laid on: collar with a notch over short lapels, pocket, turned cuffs and hems, all edged with white piping. Cut: hollow, V neck, lap of the front, seams, back yoke with a pleat. Added: five buttons with holes and thread, hanger with a trouser bar that carries the trousers inside the top.",
         T("pajamas", ["pyjamas", "pjs", "nightclothes"], {"Cotton": {"material": "cotton", "hollow": True}, "Wood": "wood", "Steel": "steel", "Plastic_buttons": "plastic"}, mount="wall", setting=["home", "bedroom"]),
         [L("Cotton", U("Pajamas", [*lift_([top_, *thr]), pants]), .9), L("Wood", U("Hanger", [*lift_([wood]), *clip_, *hang_]), .55), L("Steel", U("Hook", lift_([steel])), .3, 1), L("Plastic_buttons", U("Buttons", lift_(bts)), .4)])


# ================================================================ tuxedo
def shell(n, base, region, rise, c, deep=.04, edge=.03, cuts=()):
    """A patch of cloth in a layer of its own: only a skin, `deep` sunk into what it lies on."""
    return grp(n, [grp("where", region), {**grp("skin", bigger(base, rise, c)), "mode": "intersect", "blend": edge}, *cuts, {**grp("under", bigger(base, -deep, c)), "mode": "sub"}])
def tuxedo():
    B_, BD, LI, SA, SD, W, WD_, RE, RD, GR = "#31353f", "#15171c", "#6b2a35", "#4d5262", "#22242c", "#f4f1ea", "#bdb8ae", "#c5303a", "#8c1d28", "#4f7a45"; t = .10
    rows = [(-.7, 2.16, .74, .0), (1.2, 2.10, .74, .0), (3.2, 1.92, .72, .04), (5.0, 2.06, .80, .05), (5.9, 1.95, .66, .0)]
    torso = [*flat("body", rows, B_), spl("shoulder", [(0, 6.94, -.02, .42), (.85, 6.86, -.02, .44), (1.50, 6.68, -.02, .46), (2.06, 6.34, -.02, .48)], B_, .30, **m_), ball("chest", [.98, 5.0, .46], [1.6, 1.9, .95], B_, blend=.35, **m_)]
    F0 = Cloth(torso); fr, bk = Cloth.fr, Cloth.bk
    P = {"L": [(2.02, 6.24, -.02, .54), (2.52, 5.20, .0, .60), (2.78, 3.90, .10, .56), (2.86, 2.60, .28, .53), (2.86, .90, .50, .49)], "R": [(-2.02, 6.24, -.02, .54), (-2.50, 5.20, -.02, .60), (-2.76, 3.90, .0, .56), (-2.88, 2.60, .10, .53), (-2.92, 1.00, .24, .49)]}
    TU = {q: Tube(p) for q, p in P.items()}; sl = [TU[q].shape("sleeve"+q, B_, .08) for q in "LR"]; base = [*torso, *sl]
    # soft folds: pulled from the one closed button, slack below the arms, breaks at the elbows
    fold = folds(F0, B_, [("p1", fr, [(.30, 3.12), (.95, 3.30), (1.7, 3.72)], .13), ("p2", fr, [(-.35, 3.08), (-1.0, 3.22), (-1.7, 3.62)], .13), ("p3", fr, [(.32, 2.86), (.95, 2.62), (1.7, 2.55)], .12), ("p4", fr, [(-.35, 2.82), (-.95, 2.56), (-1.7, 2.46)], .12), ("b1", bk, [(-1.75, 5.7), (-1.40, 4.9), (-1.25, 4.1)], .15), ("b2", bk, [(1.75, 5.7), (1.42, 4.9), (1.3, 4.0)], .15), ("b3", bk, [(-1.3, 3.35), (-.4, 3.20), (.5, 3.32)], .14)], .76)
    for q, rw in (("L", ((.44, .11, 190, 340, .025), (.52, .11, 180, 350, -.03), (.20, .12, 20, 160, .04))), ("R", ((.46, .11, 20, 170, .025), (.54, .11, 10, 180, -.03), (.80, .10, 60, 220, .02)))):
        fold += [TU[q].ring(f"crease{q}{i}", u, r, B_, a0, a1, lift=-r*.74, slant=k, m=5, fade=True, blend=r*1.2) for i, (u, r, a0, a1, k) in enumerate(rw)]
    F = Cloth([*base, *fold]); hollow = wall(core(base), t, LI)
    vp = [(-.03, 3.12), (.05, 3.12), (.86, 7.7), (-.86, 7.7)]; vee = lambda c, g=0: {**poly("vee", [(x+(g if x > .1 else -g if x < -.1 else 0), y) for x, y in vp], -.02, 4, c), "mode": "sub", "blend": .03}
    neckb = lambda c, g=0: S("cylinder", "neck_back", [0, 7.60, -1.98], [1.70+2*g, 4, 1.16+2*g], c, axis="z", mode="sub", blend=.03)
    away = grp("cutaway", [box("gap", [0, .55, 1.98], [1.90, 2.5, 4], B_), *[S("cylinder", f"round{sg}", [sg*(1.00+o), 1.60, 1.98], [2.0, 9, 3.4], B_, axis="z", mode="sub") for sg, o in ((1, -.10), (-1, -.02))]], mode="sub", blend=.03)
    g = lambda n, v, p, w=.026: F.line(n, v, p, w, BD, .004, .015, 4, mode="sub")
    s_ = [g("front_edge", fr, [(-.16, 3.14), (-.16, 2.7), (-.17, 2.3), (-.16, 1.9)], .040), g("back_seam", bk, [(0, 6.4), (0, 5.0), (0, 3.6), (0, 2.3)])]
    for sg in (1, -1):
        s_ += [g(f"dart{sg}", fr, [(sg*1.02, 4.4), (sg*1.05, 3.6), (sg*1.08, 2.45)]), g(f"back_panel{sg}", bk, [(sg*1.86, 5.4), (sg*1.45, 4.5), (sg*1.28, 3.3), (sg*1.42, 1.8), (sg*1.46, .1)]),
               g(f"armhole_f{sg}", fr, [(sg*1.90, 6.60), (sg*1.90, 6.0), (sg*1.96, 5.4), (sg*2.08, 5.0)]), g(f"armhole_b{sg}", bk, [(sg*1.90, 6.60), (sg*1.90, 6.0), (sg*1.96, 5.4), (sg*2.08, 5.0)])]
    vent = box("vent", [.03, 1.0, -1.4], [.075, 2.4, 2.0], BD, mode="sub", rotate=[0, 0, 1.0])
    ends = [rod("open"+q, TU[q].at(.97)[:3], TU[q].at(1)[:3]+TU[q].dir(1)*1.4, .66, BD, mode="sub", blend=.03) for q in "LR"]
    half = lambda sg: near(torso, "body0", "body2" if sg > 0 else "body1", "body4" if sg > 0 else "body3")
    flaps = [over_(f"Pocket_flap{sg}", half(sg), [box("f", [sg*1.28, 2.16, 1.2], [1.18, .46, 2.4], B_, round=.16, rotate=[0, 0, sg*3])], .085, B_, .04) for sg in (1, -1)]
    collar = over_("Collar", near(torso, "body0", "body1", "body2", "shoulder"), [grp("front", [poly("sheet", [(.50, 6.12), (1.00, 6.02), (1.32, 6.42), (1.40, 7.8), (.50, 7.8)], -.02, 3, B_)], **m_), S("cylinder", "fall", [0, 7.40, -1.98], [2.80, 4, 1.84], B_, axis="z")], .130, B_, .04)
    jacket = grp("Jacket", [grp("cloth", [*base, *fold]), *flaps, *s_, collar, hollow, *ends, vee(LI), neckb(LI), away, vent, cutbox("hem_cut", B_, 0, blend=.03)])
    # satin: peaked lapels, jets over the flaps, a welt on the breast
    bs = near(torso, "body0", "body1", "body2", "chest", "shoulder")
    lap = shell("Lapels", bs, [grp("both", [poly("low", [(-.06, 3.06), (.10, 3.06), (.62, 3.86), (1.10, 4.86), (1.06, 6.4), (.40, 6.4)], .0, 3, SA), poly("peak", [(1.05, 4.75), (1.72, 6.16), (1.06, 5.92), (.70, 5.9), (.70, 4.9)], .0, 3, SA)], **m_)], .085, SA, .04, .04, [vee(SA)])
    jets = [shell(f"Jet{sg}", half(sg), [box("f", [sg*1.28, 2.43, 1.2], [1.24, .10, 2.4], SA, round=.2, rotate=[0, 0, sg*3])], .10, SA) for sg in (1, -1)]; welt = shell("Breast_welt", [*half(1), torso[-1]], [box("w", [1.62, 4.86, 1.4], [.70, .20, 2], SA, rotate=[0, 0, 8])], .06, SA)
    # shirt: only its front, neck and cuffs; pleats beside the band of the studs
    sb = near(torso, "body0", "body1", "body2", "chest", "shoulder"); S_ = Cloth(bigger(sb, -.07)); shirt = shell("Front", sb, [poly("bib", [(-.30, 2.9), (.30, 2.9), (1.18, 6.6), (1.18, 7.6), (-1.18, 7.6), (-1.18, 6.6)], -.9, 3, W)], -.07, W, .20, .02)
    pl = [S_.line(f"pleat{i}", fr, [(x0, y0), (x0, (y0+6.6)/2), (x0, 6.62)], .026, WD_, .004, .015, 3, mode="sub", **m_) for i, (x0, y0) in enumerate(((.20, 4.0), (.34, 4.6), (.48, 5.2)))]
    oval = lambda n, a, b, y, h, c, **k: S("cylinder", n, [0, y, 0], [2*a, h, 2*b], c, **k)
    neck_ = grp("Shirt_collar", [oval("stand", .63, .53, -.10, .60, W, round=.05), oval("fold", .72, .62, .0, .46, W, round=.14), {**poly("points", [(-.40, -.1), (.40, -.1), (.52, -.46), (.10, -.28), (0, -.1), (-.10, -.28), (-.52, -.46)][:3]+[(-.52, -.46)], .45, .66, W), "blend": .03}, oval("bore", .55, .45, 0, 2, WD_, mode="sub"), {**poly("open", [(-.02, -.10), (.02, -.10), (.30, .7), (-.30, .7)], 0, 2, W), "mode": "sub", "blend": .02}], at=[0, 7.10, -.02], rotate=[14, 0, 0])
    hole = S("cylinder", "neck_hole", [0, 7.4, -.02], [1.16, 1.6, .96], WD_, mode="sub"); cu = []
    for q in "LR":
        T_ = TU[q]; e, d = T_.at(1)[:3], T_.dir(1); cu.append(put("Shirt_cuff"+q, basis(d, (0, 0, 1)), e+d*.02, [cyl("o", [0, 0, 0], .43, .52, W, round=.10), cyl("bore", [0, 0, 0], .355, 2, WD_, mode="sub"), box("slit", [0, .1, -.4], [.05, 1, .3], WD_, mode="sub")]))
    # bow tie: two full wings that narrow to the knot, a second pair behind
    wing = lambda n, r, z, c, k: grp(n, [{**poly("w", [(.02, .13*k), (.72*k, .34*k), (.76*k, .30*k), (.76*k, -.30*k), (.72*k, -.34*k), (.02, -.13*k)], -1, 1, c)}, {**ball("pillow", [.42*k, 0, 0], [1.15, 1.05, .40], c), "mode": "intersect", "blend": .06}], at=[0, 0, z], rotate=[0, 0, r])
    bow = grp("Bow_tie", [grp("wings", [wing("back", 9, -.09, RD, .97), wing("wing", -3, .03, RE, 1.0), *[spl(f"tuck{i}", [(.12, y*.25, .20, .034), (.36, y*.8, .245, .030), (.56, y*1.1, .22, .012)], RD, .03, mode="sub") for i, y in enumerate((.13, -.12))]], **m_), box("knot", [0, 0, .08], [.25, .32, .32], RE, round=.55), *[box(f"line{i}", [x, 0, .245], [.018, .24, .03], RD, mode="sub", blend=.01, rotate=[0, 0, 4]) for i, x in enumerate((-.045, .05))]], at=[0, 6.76, .66], rotate=[8, 0, -3])
    # flower in the buttonhole: three rings of petals round a bud, two leaves
    Lf = Cloth(bigger(sb, .085)); o, e = Lf.frame(fr, (1.12, 5.40), .05)
    fl = grp("Flower", [grp("outer", [grp("p", [ball("petal", [0, .165, .04], [.26, .24, .09], RD, rotate=[24, 0, 0])], repeat=rad(6, 0, "z"))]), grp("mid", [grp("p", [ball("petal", [0, .105, .11], [.21, .20, .08], RE, rotate=[42, 0, 0])], repeat=rad(5, 0, "z"))], rotate=[0, 0, 25]), grp("inner", [grp("p", [ball("petal", [0, .050, .155], [.13, .15, .07], RE, rotate=[66, 0, 0])], repeat=rad(4, 0, "z"))]), ball("bud", [0, 0, .11], [.16, .16, .20], RD),
                        *[ball(f"leaf{i}", [x, y, -.01], [.13, .32, .07], GR, rotate=[0, 0, r]) for i, (x, y, r) in enumerate(((.12, -.27, 28), (-.13, -.25, -34)))], spl("stem", [(0, 0, .0, .035), (.0, -.25, .01, .032), (-.03, -.48, .0, .028)], GR)], at=o, rotate=e, size=1.12)
    # one jacket button closed, covered with satin; black studs on the shirt; three on each cuff
    pb, o_ = [], F.frame(fr, (.05, 2.92), .035); pb.append(grp("Jacket_button", [lathe("dome", [0, 0, 0], [[.13, -.06], [.155, -.02], [.155, .02], [.12, .055], [.06, .072], [0, .076]], "#33363f", rotate=[90, 0, 0])], at=o_[0], rotate=o_[1]))
    for i, y in enumerate((5.95, 5.15, 4.35)): a, b = S_.frame(fr, (0, y), 0); pb.append(ball(f"stud{i}", a, [.15, .15, .10], "#1b1d22", rotate=b))
    for q, sg in (("L", 1), ("R", -1)):
        for i, u in enumerate((.94, .90, .86)): p, nn = TU[q].on(u, 140*sg, .012); pb.append(ball(f"cuff_button{q}{i}", R(p), [.13, .13, .06], "#33363f", rotate=euler(basis(-TU[q].dir(u), nn))))
    wood, steel = hanger(6.88, 1.98, .56)
    save(CL+"tuxedo", "c02", "Black tuxedo jacket on a wooden hanger, drawn in decimetres. Mass: a flat hanging torso with squared, padded shoulders and a fuller chest, two sleeves that fall by their weight. Cut: hollow with a dark red lining, deep V down to the one closed button, fronts that curve away, back vent, darts and panel seams. Satin in a layer of its own: peaked lapels, jets over the pocket flaps, breast welt. In the V a white shirt front with pleats and black studs, a stand-up collar with a fold and cuffs that look out of the sleeves. Added: red bow tie with two pairs of wings, red flower with leaves in the lapel, buttons.",
         T("tuxedo", ["tux", "dinner suit"], {"Wool": {"material": "wool", "hollow": True}, "Cotton": {"material": "cotton", "hollow": True}, "Silk": "silk", "Wood": "wood", "Steel": "steel", "Plastic_buttons": "plastic"}, mount="wall", setting=["home", "bedroom"]),
         [L("Wool", U("Jacket", [jacket]), .85), L("Cotton", U("Shirt", [grp("Shirt", [shirt, *pl, hole]), neck_, *cu]), .8), L("Silk", U("Satin", [lap, *jets, welt, bow, fl]), .3), L("Wood", U("Hanger", [wood]), .55), L("Steel", U("Hook", [steel]), .3, 1), L("Plastic_buttons", U("Buttons", pb), .25)])


NAMES = ("sweater", "pajamas", "tuxedo", "swimsuit", "scarf", "wallet", "umbrella", "wig")
if __name__ == "__main__":
    for n in sys.argv[1:] or NAMES: globals()[n]()
