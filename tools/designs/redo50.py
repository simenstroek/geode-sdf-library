"""REDO 50: sweater, pajamas, tuxedo, swimsuit, scarf, wallet, umbrella, wig.
Usage: python tools/designs/redo50.py [name ...]   (writes the candidate; no name: all)
Clothes are drawn in decimetres inside one group with `size` per layer; they hang on a wooden hanger that fills their shoulders."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from redo43 import *
from redo43 import folds, dents, wall, cutbox, U, thread
from people import SDF, ribbon, locks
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
    """Fewer masses for the inside, which nobody sees up close: of a flat body its middle and outer columns, no waves."""
    return [x for x in shapes if x["name"] not in ("body1", "body2", "hip1", "hip2") and not x["name"].startswith("wave")]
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
    trunk = [x for x in torso if x["name"].startswith("body")]
    def ribbed(n, reg, rise, c, cd, cut): return grp(n, [over_("skin", trunk, reg, rise, c, .05), *cut, over_("under", trunk, reg, rise-.055, cd, .03)])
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
    UP = (0, .0176, 0)      # the longer sleeve is what hangs lowest
    save(CL+"sweater", "c02", "Knitted sweater on a wooden hanger, drawn in decimetres. Mass: a flat hanging body whose shoulders take the slope of the hanger, two long sleeves that fall by their weight, one a little in front of the other. The body sags over a tight ribbed hem, the sleeves pile up over ribbed cuffs. Broad cables of two cords that change places; the stripes are the surface itself a hair proud between level planes, cables included, so they run round body and sleeves at one height. Cut: hollow, neck hole, raglan seams, ribs. Added: thick ribbed collar, bent wooden hanger with a steel hook.",
         T("sweater", ["jumper", "pullover"], {"Wool": {"material": "wool", "hollow": True}, "Wood": "wood", "Steel": "steel"}, mount="wall", setting=["home", "bedroom"]),
         [L("Wool", U("Sweater", [body, grp("Collar", collar), *cuffs], at=UP), .95), L("Wood", U("Hanger", [wood], at=UP), .55), L("Steel", U("Hook", [steel], at=UP), .3, 1)])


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
    wv = waves(F0, C, ((fr, -1.55, 3.4, .30, .10, .74), (fr, .95, 2.6, .28, -.08, .76), (bk, -1.2, 3.0, .30, -.10, .74), (bk, 1.45, 2.8, .30, .10, .74)))
    P = {"L": [(1.95, 5.28, -.02, .50), (2.46, 4.40, .02, .58), (2.84, 3.20, .10, .59), (3.04, 2.00, .20, .60), (3.16, .30, .36, .63)], "R": [(-1.95, 5.28, -.02, .50), (-2.42, 4.40, -.03, .58), (-2.80, 3.20, -.02, .59), (-3.04, 2.00, .02, .60), (-3.24, .42, .08, .63)]}
    TU = {q: Tube(p) for q, p in P.items()}; sl = [TU[q].shape("sleeve"+q, C, .16) for q in "LR"]; base = [*torso, *wv, *sl]
    fold = folds(F0, C, [("d1", fr, [(1.70, 4.95), (1.40, 4.3), (1.15, 3.5)], .15), ("b1", bk, [(-1.7, 4.8), (-1.3, 4.2), (-1.0, 3.6)], .15)], .76)
    for q, rw in (("L", ((.24, .13, 190, 340, .03), (.47, .12, 20, 190, -.03))), ("R", ((.26, .13, 20, 170, .03), (.45, .12, 170, 340, .03)))):
        fold += [TU[q].ring(f"crease{q}{i}", u, r, C, a0, a1, lift=-r*.74, slant=k, m=5, fade=True, blend=r*1.2) for i, (u, r, a0, a1, k) in enumerate(rw)]
    full = [*base, *fold]; F = Cloth(full); hollow = wall(core(base), t, CI)
    # stripes: cords along the cloth, cut to a hair above its surface, so they run where the cloth runs
    lines = [spl(f"up{i}", [(*p, .105) for p in over_top(F, x, -.30, n=4, dx=.06*x)], ST_) for i, x in enumerate(np.linspace(-1.82, 1.82, 8))]
    for q in "LR":      # down the arms, from the armhole on
        for i, a in enumerate(np.arange(0, 360, 60)):
            w = np.array([TU[q].on(0, a, 0)[0]-TU[q].dir(0)*e for e in (.5, .4, .3, .2, .1)]+[TU[q].on(u, a, 0)[0] for u in np.linspace(0, .90, 28)]); w = snap(F.F, w); j = max(np.argmax(abs(w[:, 0]) > 2.0), 1); w = w[j:]
            lines.append(spl(f"arm{q}{i}", [(*w[int(round(v*(len(w)-1)))], .105) for v in (0, .12, .36, .66, 1)], ST_))
    stripes = over_("Stripes", full, lines, .014, ST_, .008)
    cuffs = []
    for q, one in zip("LR", sl):
        T_ = TU[q]; b = T_.at(1); d = T_.dir(.92); cuffs += [over_("Cuff"+q, [one], [rod("c", T_.at(.885)[:3], b[:3]+d*.8, .95, ST_)], .045, ST_, .03), over_("Cuff_piping"+q, [one], [rod("c", T_.at(.878)[:3], T_.at(.892)[:3], .95, W)], .075, W, .02)]
    ends = [rod("open"+q, TU[q].at(.975)[:3], TU[q].at(1)[:3]+TU[q].dir(1)*1.4, .80, ST_, mode="sub", blend=.03) for q in "LR"]
    # the front laps over: an edge with piping from the V to the hem, five buttons
    fold_edge = [F.line("front_edge", fr, [(-.30, 4.72), (-.30, 3.2), (-.31, 1.6), (-.33, -.05)], .045, CD, .01, .02, 3, mode="sub"), F.line("front_piping", fr, [(-.24, 4.72), (-.24, 3.2), (-.25, 1.6), (-.27, -.05)], .040, W, .012, 0, 3)]
    vee = lambda c, g=0: {**poly("vee", [(-.05, 4.55-g), (.05, 4.55-g), (.80+g, 6.7), (-.80-g, 6.7)], -.02, 4, c), "mode": "sub", "blend": .03}
    neckb = lambda c, g=0: S("cylinder", "neck_back", [0, 6.62, -1.98], [1.56+2*g, 4, 1.04+2*g], c, axis="z", mode="sub", blend=.03)
    # collar: a second cloth that lies on the shoulders, two pointed leaves in front with a notch above short lapels
    leaf = poly("leaf", [(.44, 5.52), (1.16, 5.40), (1.44, 5.62), (1.39, 6.6), (.30, 6.6)], -.02, 3, C); lap = poly("lapel", [(-.05, 4.50), (.10, 4.50), (.98, 5.06), (1.02, 5.36), (.40, 5.50), (.40, 6.2), (.2, 6.2)], .0, 3, C)
    rear = grp("rear", [S("cylinder", "fall", [0, 6.35, -1.98], [2.76, 4, 1.62], C, axis="z")])
    lapels = over_("Lapels", near(torso, "body0", "body1", "body2"), [grp("both", [lap], **m_)], .075, C, .03); collar = over_("Collar", near(torso, "body0", "body1", "body2", "shoulder"), [grp("both", [leaf], **m_), rear], .095, C, .04)
    G = Cloth(bigger(torso, .080)); G2 = Cloth(bigger(torso, .098)); pip = [G.line(f"lapel_piping{sg}", fr, [(sg*x, y) for x, y in ((.12, 4.56), (.52, 4.79), (.93, 5.05), (.97, 5.20), (.98, 5.32))], .036, W, 0, 0, 1) for sg in (1, -1)]
    side = lambda sg: np.vstack([G2.at(fr, [(sg*x, y) for x, y in ((.46, 5.55), (.80, 5.48), (1.12, 5.44), (1.32, 5.56), (1.375, 5.80))])[0], G2.at(Cloth.dn, [(sg*1.37, .22), (sg*1.36, -.12)])[0]])
    pip.append(spl("collar_piping", [(*p, .036) for p in np.vstack([side(-1), G2.at(bk, [(1.36*math.sin(a), 6.35-.79*math.cos(a)) for a in np.radians((-72, -48, -24, 0, 24, 48, 72))])[0], side(1)[::-1]])], W))
    pocket = [over_("Pocket", near(torso, "body2", "body4"), [poly("p", [(.86, 4.36), (1.72, 4.36), (1.72, 3.52), (1.62, 3.40), (.96, 3.40), (.86, 3.52)], 0, 3, C)], .055, C, .02), over_("Pocket_band", near(torso, "body2", "body4"), [box("b", [1.29, 4.30, 1.5], [.88, .22, 3], ST_), box("s", [1.30, 3.77, 1.5], [.21, .72, 3], ST_)], .068, ST_, .01), over_("Pocket_piping", near(torso, "body2", "body4"), [box("b", [1.29, 4.18, 1.5], [.88, .055, 3], W)], .095, W, .02)]
    bts, thr = [], []
    for i, y in enumerate((4.30, 3.32, 2.34, 1.36, .40)):
        o, e = F.frame(fr, (.0, y), .035); b, h = btn(f"button{i}", o, e, .125, BT, CD); bts.append(b); thr.append(h)
    g = lambda n, v, p, w=.024: F.line(n, v, p, w, CD, .004, .015, 3 if n[0] == "a" else 2, mode="sub")
    s_ = [g("yoke", bk, [(-1.95, 5.05), (-1, 4.98), (0, 4.96), (1, 4.98), (1.95, 5.05)]), g("pleat0", bk, [(.10, 4.94), (.10, 4.2), (.12, 3.2)], .03), g("pleat1", bk, [(-.10, 4.94), (-.10, 4.2), (-.12, 3.2)], .03)]
    for sg in (1, -1): s_ += [g(f"armhole_f{sg}", fr, [(sg*1.86, 5.60), (sg*1.90, 5.0), (sg*1.98, 4.5), (sg*2.08, 4.1)]), g(f"armhole_b{sg}", bk, [(sg*1.86, 5.60), (sg*1.90, 5.0), (sg*1.98, 4.5), (sg*2.08, 4.1)])]
    s_.append(box("hem_line", [0, .22, 0], [5.0, .010, 9], CD, mode="seam", blend=.014))
    top_ = grp("Top", [grp("cloth", full), stripes, *cuffs, *pocket, *s_, *fold_edge, lapels, collar, *pip, hollow, *ends, vee(CI), neckb(CI), cutbox("hem_cut", C, 0, blend=.03)])
    # trousers: hang flat, each leg on its own, turned hems with piping
    legs = []
    for q, sg, z1 in (("L", 1, .10), ("R", -1, -.06)):
        legs += [spl(f"leg{q}{j}", [(sg*.98+o, 6.75, 0, .36), (sg*1.0+o, 5.9, 0, .49), (sg*1.08+o*1.02, 3.0, z1*.4, .47), (sg*(1.17+.07*(sg < 0))+o*1.06, -.7, z1*1.1, .47)], C, .22 if j == 0 else .42) for j, o in enumerate((-.38, .38))]
    hips = flat("hip", [(8.1, 1.62, .34, 0), (6.7, 1.84, .37, 0), (6.0, 1.92, .47, 0)], C); tb = [*hips, *legs]; H = Cloth(tb)
    tf = folds(H, C, [("t1", fr, [(.12, 5.75), (.65, 6.05), (1.3, 6.2)], .13), ("t4", fr, [(-.85, 5.0), (-.95, 3.7), (-.90, 2.2)], .15), ("t5", bk, [(.12, 5.7), (.7, 5.5), (1.4, 5.7)], .13), ("t6", bk, [(-.12, 5.7), (-.7, 5.45), (-1.4, 5.6)], .13)], .74)
    tall = [*tb, *tf]; J = Cloth(tall); tl = []
    for sg in (1, -1):
        off = .07*(sg < 0)
        for v, nm in ((fr, "f"), (bk, "b")):
            for i, x in enumerate((.40, 1.02, 1.64)): tl.append(spl(f"leg_{nm}{sg}{i}", [(*p, .105) for p in J.at(v, [(sg*(1.02+(x-1.02)*(.95 if y > 5 else .98)+(5.6-y)*.022+off*(1-y/6)), y) for y in ((6.6, 5.4) if i else (5.50,))+(3.8, 2.1, .5)])[0]], ST_))
        tl.append(spl(f"leg_s{sg}", [(*p, .105) for p in J.at(Cloth.rt if sg > 0 else Cloth.lt, [(0, 6.6), (0, 4.6), (0, 2.5), (0, .5)])[0]], ST_))
    tst = over_("Trouser_stripes", tall, tl, .014, ST_, .008)
    th = [over_("Trouser_hems", legs, [box("h", [0, .28, 0], [9, .58, 9], ST_)], .040, ST_, .03), over_("Trouser_piping", legs, [box("h", [0, .60, 0], [9, .06, 9], W)], .070, W, .02)]
    k = lambda n, v, p: J.line(n, v, p, .024, CD, .004, .015, 2, mode="sub"); ts = [k("fly", fr, [(0, 6.9), (0, 6.3), (0, 5.8)]), k("seat", bk, [(0, 6.9), (0, 6.3), (0, 5.8)])]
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
    s_ = [g("front_edge", fr, [(-.16, 3.14), (-.16, 2.7), (-.17, 2.3), (-.16, 1.9)], .040), g("back_seam", bk, [(0, 6.6), (0, 6.35), (0, 6.1), (0, 5.8), (0, 5.4), (0, 4.4), (0, 3.3), (0, 2.3)])]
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
    lap = shell("Lapels", bs, [grp("both", [poly("low", [(-.06, 3.06), (.10, 3.06), (.62, 3.86), (1.12, 4.90), (1.12, 5.98), (.40, 6.06)], .0, 3, SA), poly("peak", [(1.02, 4.70), (1.74, 6.16), (1.12, 5.93), (.70, 5.9), (.70, 4.9)], .0, 3, SA)], **m_)], .085, SA, .04, .04, [vee(SA)])
    jets = [shell(f"Jet{sg}", half(sg), [box("f", [sg*1.28, 2.43, 1.2], [1.24, .10, 2.4], SA, round=.2, rotate=[0, 0, sg*3])], .10, SA) for sg in (1, -1)]; welt = shell("Breast_welt", [*half(1), torso[-1]], [box("w", [1.62, 4.86, 1.4], [.70, .20, 2], SA, rotate=[0, 0, 8])], .06, SA)
    # shirt: only its front, neck and cuffs; pleats beside the band of the studs
    sb = near(torso, "body0", "body1", "body2", "chest", "shoulder"); S_ = Cloth(bigger(sb, -.07)); shirt = shell("Front", sb, [poly("bib", [(-.30, 2.9), (.30, 2.9), (1.18, 6.6), (1.18, 7.6), (-1.18, 7.6), (-1.18, 6.6)], -.9, 3, W)], -.07, W, .20, .02)
    pl = [S_.line(f"pleat{i}", fr, [(x0, y0), (x0, (y0+6.6)/2), (x0, 6.62)], .026, WD_, .004, .015, 3, mode="sub", **m_) for i, (x0, y0) in enumerate(((.20, 4.0), (.34, 4.6), (.48, 5.2)))]
    oval = lambda n, a, b, y, h, c, **k: S("cylinder", n, [0, y, 0], [2*a, h, 2*b], c, **k)
    neck_ = grp("Shirt_collar", [oval("stand", .62, .46, -.10, .60, W, round=.05), oval("fold", .71, .54, .0, .46, W, round=.14), {**poly("points", [(-.40, -.1), (.40, -.1), (.52, -.46), (.10, -.28), (0, -.1), (-.10, -.28), (-.52, -.46)][:3]+[(-.52, -.46)], .36, .58, W), "blend": .03}, oval("bore", .54, .39, 0, 2, WD_, mode="sub"), {**poly("open", [(-.02, -.10), (.02, -.10), (.30, .7), (-.30, .7)], 0, 2, W), "mode": "sub", "blend": .02}], at=[0, 7.10, .06], rotate=[14, 0, 0])
    hole = S("cylinder", "neck_hole", [0, 7.4, -.02], [1.16, 1.6, .96], WD_, mode="sub"); cu = []
    for q in "LR":
        T_ = TU[q]; e, d = T_.at(1)[:3], T_.dir(1); cu.append(put("Shirt_cuff"+q, basis(d, (0, 0, 1)), e+d*.02, [cyl("o", [0, 0, 0], .43, .52, W, round=.10), cyl("bore", [0, 0, 0], .355, 2, WD_, mode="sub"), box("slit", [0, .1, -.4], [.05, 1, .3], WD_, mode="sub")]))
    # bow tie: two full wings that narrow to the knot, a second pair behind
    wing = lambda n, r, z, c, k: grp(n, [{**poly("w", [(.02, .13*k), (.72*k, .34*k), (.76*k, .30*k), (.76*k, -.30*k), (.72*k, -.34*k), (.02, -.13*k)], -1, 1, c)}, {**ball("pillow", [.42*k, 0, 0], [1.15, 1.05, .40], c), "mode": "intersect", "blend": .06}], at=[0, 0, z], rotate=[0, 0, r])
    bow = grp("Bow_tie", [grp("wings", [wing("back", 9, -.09, RD, .97), wing("wing", -3, .03, RE, 1.0), *[spl(f"tuck{i}", [(.12, y*.25, .20, .034), (.36, y*.8, .245, .030), (.56, y*1.1, .22, .012)], RD, .03, mode="sub") for i, y in enumerate((.13, -.12))]], **m_), box("knot", [0, 0, .08], [.25, .32, .32], RE, round=.55), *[box(f"line{i}", [x, 0, .245], [.018, .24, .03], RD, mode="sub", blend=.01, rotate=[0, 0, 4]) for i, x in enumerate((-.045, .05))]], at=[0, 6.76, .645], rotate=[8, 0, -3])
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


# ================================================================ swimsuit
def swimsuit():
    C, CD, CI, W, WD_, CO = "#2b8f98", "#176069", "#8fc4c6", "#f3eee0", "#c6bda8", "#ee7b5b"; t = .085; fr, bk = Cloth.fr, Cloth.bk
    rows = [(.52, 1.10, .50, .0), (1.5, 1.66, .60, -.03), (2.3, 1.68, .62, -.04), (3.35, 1.30, .52, .0), (4.5, 1.54, .58, .02), (5.9, 1.50, .46, .0)]
    body = [*flat("body", rows, C), ball("bust", [0, 4.45, .20], [2.85, 1.40, 1.12], C, blend=.35), ball("seat", [0, 1.75, -.20], [2.9, 1.7, 1.12], C, blend=.35)]
    F0 = Cloth(body)
    fold = folds(F0, C, [("w1", fr, [(-1.25, 3.62), (-.7, 3.42), (-.05, 3.50)], .09), ("w2", fr, [(1.25, 3.38), (.75, 3.20), (.15, 3.24)], .09), ("h1", fr, [(1.45, 2.25), (.85, 1.75), (.35, 1.10)], .13), ("h2", fr, [(-1.45, 2.15), (-.88, 1.70), (-.36, 1.05)], .13), ("s1", fr, [(1.12, 5.05), (.98, 4.5), (.72, 4.0)], .12), ("s2", fr, [(-1.12, 5.05), (-1.02, 4.45), (-.82, 3.9)], .12),
        ("b1", bk, [(-1.2, 3.35), (-.6, 3.12), (.1, 3.20)], .12), ("b2", bk, [(1.25, 3.05), (.7, 2.84), (.1, 2.90)], .12), ("b3", bk, [(1.35, 2.2), (.8, 1.65), (.35, 1.05)], .13), ("b4", bk, [(-1.35, 2.1), (-.8, 1.6), (-.35, 1.0)], .13)], .74)
    full = [*body, *fold]; F = Cloth(full)
    # openings: legs, arms, a round neck in front and a deeper one at the back
    z = lambda n, x, y, a, b, c, z0=0, l=9, **k: S("cylinder", n, [x, y, z0], [2*a, l, 2*b], c, axis="z", **k)
    holes = lambda c, e=0, l=1: [z("leg", 2.02*l, .42, 1.60*l+e, 1.72+e, c, **m_), z("arm", 2.18*l, 5.62, .92+e, 1.10+e, c, **m_), z("neck_front", 0, 5.62, .98+e, 1.02+e, c, 5, 10), z("neck_back", 0, 5.62, .98+e, 1.95+e, c, -5, 10)]
    trim = over_("Binding", full, holes(W, .115), .035, W, .02); line_ = grp("Binding_line", holes(CD, .125), mode="seam", blend=.016)
    slab = lambda n, y, h, c, rise: over_(n, full, [box("s", [0, y, 0], [9, h, 9], c, rotate=[0, 0, 16])], rise, c, .012)
    bands = [slab("Band_coral", 2.92, 1.02, CO, .014), slab("Band_white", 2.92, .62, W, .026)]
    g = lambda n, v, p, w=.030: F.line(n, v, p, w, CD, .010, .012, 4, mode="sub")
    s_ = [g(f"side{sg}", Cloth.rt if sg > 0 else Cloth.lt, [(-.02, 4.4), (0, 3.4), (-.04, 2.3)]) for sg in (1, -1)]+[g("gusset", fr, [(-.45, .88), (0, .80), (.45, .88)]), g("gusset_back", bk, [(-.45, .98), (0, .90), (.45, .98)]), g("back_seam", bk, [(0, 3.6), (0, 2.6), (0, 1.0)])]
    # straps: flat bands, pulled tight over the arms of the hanger
    a, b = F0.at(fr, [(1.13, 5.12), (1.13, 4.80)], [.015, .0])[0], F0.at(bk, [(1.13, 5.12), (1.13, 4.80)], [.015, .0])[0]
    pts = [a[1], a[0], (1.12, 5.95, .40), (1.10, 6.66, .20), (1.10, 6.88, .0), (1.10, 6.66, -.20), (1.12, 5.95, -.38), b[0], b[1]]
    straps = grp("Straps", [ribbon("strap", pts, .36, C, r=.062, blend=.05)], **m_)
    # sliders on the straps
    sl_ = [grp("Slider", [box("o", [0, 0, 0], [.50, .30, .20], W, round=.35), box("bar", [0, 0, .09], [.40, .05, .06], CD, mode="sub", blend=.01)], at=[1.115, 6.02, -.40], rotate=[-14, 0, 0], **m_)]
    suit = grp("Suit", [grp("cloth", full), *bands, trim, line_, *s_, wall(body, t, CI), box("top", [0, 8.62, 0], [9, 6.6, 9], C, mode="sub", blend=.03), {**grp("holes", holes(C)), "mode": "sub", "blend": .025}])
    wood, steel = hanger(6.90, 2.0, .62)
    UP = (0, .0055, 0)
    save(CL+"swimsuit", "c02", "One-piece swimsuit on a wooden hanger, drawn in decimetres. Mass: a flat, soft body with a waist, a little fuller at chest and hips. Cut: hollow with a pale lining, leg and arm openings, a round neck in front and a deeper one at the back. Laid on as the cloth's own surface a hair proud: one slanting band in white and coral that runs right round, white bindings along every opening. Added: flat straps pulled tight over the arms of the hanger with sliders behind, soft folds at the waist and hips, side seams and gusset lines.",
         T("swimsuit", ["swimming costume", "bathing suit"], {"Cloth": {"material": "cloth", "hollow": True}, "Wood": "wood", "Steel": "steel"}, mount="wall", setting=["home", "bedroom"]),
         [L("Cloth", U("Swimsuit", [suit, straps, *sl_], at=UP), .7), L("Wood", U("Hanger", [wood], at=UP), .55), L("Steel", U("Hook", [steel], at=UP), .3, 1)])


# ================================================================ scarf
def scarf():
    C, CD, W, B_ = "#b3403a", "#7d2925", "#ece3cf", "#2f4d6b"
    # the loop: rolls of cloth that lie round an empty neck and sag in front, none of them level
    ring_, m = [], 13
    for i, (a, b, y, sag, r, ph) in enumerate(((1.00, .92, 6.52, .30, .30, .3), (1.24, 1.12, 6.18, .52, .36, 1.7), (1.20, 1.10, 5.80, .62, .35, 3.1), (1.02, 1.02, 5.52, .66, .30, 4.4))):
        pts = []
        for u in np.linspace(0, 2*math.pi, m): f = math.cos(u); pts.append((a*math.sin(u), y-sag*(.5+.5*f)**1.5+.07*math.sin(2*u+ph), b*f+.05*math.sin(3*u+ph), r*(1+.13*math.sin(2*u+ph*2))))
        pts[-1] = pts[0]; ring_.append(spl(f"roll{i}", pts, C, .12))
    # the ends come from behind over both sides and fall in front: each a sheet of five soft folds that opens out downwards
    ribs_ = {"L": [], "R": []}
    def end(q, sg, hem, dz, x0):
        path = [(sg*.35, 6.05, -1.12), (sg*1.12, 6.25, -.72), (sg*1.50, 6.12, .15), (sg*1.38, 5.35, .98), (sg*x0, 3.9, 1.06+dz), (sg*(x0+.02), (3.9+hem)/2, .98+dz), (sg*(x0+.07), hem-.25, .92+dz)]
        wd = [(0, 1, .1), (.35, .8, -.4), (.85, .25, .3), (1, 0, -.1*sg), (1, 0, 0), (1, 0, .05), (1, 0, -.05)]; sc = (.42, .42, .50, .62, .86, .98, 1.04); th = (.24, .24, .25, .24, .215, .205, .20); out = []
        for j, o in enumerate((0, -.36, .36, -.72, .72)):
            pts, ws = [], []
            for k, (p, w, s_, r_) in enumerate(zip(path, wd, sc, th)):
                w = unit(V(w)*V(sg if k < 3 else 1, 1, 1)); z_ = (.11 if j in (1, 2) else -.03)*(1 if k > 2 else .3)*(1 if sg > 0 else (-1 if j == 1 else 1)); pts.append((*(V(p)+w*o*s_+V(0, 0, z_)), r_)); ws.append(w)
            out.append(spl(f"fold{q}{j}", pts, C, .13 if j else 0)); P = V([p_[:3] for p_ in pts]); tg_ = np.gradient(P, axis=0)
            for e_, fs in ((.5, 1), (-.5, 1), (0, -1)):      # the ribs of the knitting: lines along every fold, two on the face, one behind
                line_ = []
                for k in range(1, len(pts)):
                    nn = np.cross(ws[k], unit(-tg_[k])); nn = -nn if k > 2 and nn[2] < 0 else nn; w = ws[k]; line_.append((*(P[k]+unit(nn*fs*math.cos(e_)+w*math.sin(e_))*(pts[k][3]+.004)), .024))
                ribs_[q].append(spl(f"rib{j}{fs}{e_}", line_, CD, .012, mode="sub"))
        return out
    HL, HR = 1.02, 2.15; EL, ER = end("L", 1, HL, .0, 1.16), end("R", -1, HR, .06, 1.12)
    def ends(n, E, hem, sg):
        rows = lambda c, ys: over_("Stripes_"+n+c[1:3], E, [box(f"s{i}", [sg*1.2, hem+y, 1.0], [2.3, h, 2.2], c) for i, (y, h) in enumerate(ys)], .022, c, .015)
        return grp("End_"+n, [*E, *ribs_[n], rows(W, ((.42, .26), (1.36, .26), (2.60, .22))), rows(B_, ((.89, .44), (3.02, .30))), box("hem", [0, hem-3, 1.0], [9, 6, 9], C, mode="sub", blend=.05)])
    # stripes on the loop run across it: wedges round the neck
    wedge = lambda n, az, w, c: grp(n, [box("w", [0, 5.9, 2], [w, 4, 4], c)], rotate=[0, az, 0])
    lines = []
    for i, e in enumerate(ring_):
        c_ = curve(e["points"], 3); c_ = c_[np.r_[True, np.linalg.norm(np.diff(c_[:, :3], axis=0), axis=1) > 1e-6]][::2]
        for j, a in enumerate((-.35, .15, .65, 1.2) if i == 0 else (-.45, .0, .45)): lines.append(spl(f"rib{i}{j}", [(*(V(q[:3])+(unit(V(q[0], 0, q[2]))*math.cos(a)+V(0, math.sin(a), 0))*(q[3]+.004)), .024) for q in c_], CD, .012, mode="sub"))
    hoop = grp("Loop", [*ring_, *lines, over_("Loop_white", ring_, [wedge("a", 28, .24, W), wedge("b", -20, .24, W), wedge("c", 118, .26, W), wedge("d", -124, .26, W)], .022, W, .015), over_("Loop_blue", ring_, [wedge("a", 4, .42, B_), wedge("c", 146, .42, B_), wedge("d", -98, .40, B_)], .022, B_, .015),
                        S("cylinder", "neck", [0, 6.3, -.02], [1.42, 6, 1.28], CD, mode="sub", blend=.08)])
    # fringe: twisted tassels, each knotted under the hem, none hangs quite like its neighbour
    g = np.random.default_rng(7); fr_ = []
    for n, E, hem in (("L", EL, HL), ("R", ER, HR)):
        A = sorted([V(e["points"][-1]) for e in E], key=lambda p: p[0]); xs = [p[0] for p in A]
        for i, x in enumerate(np.linspace(xs[0]-.06, xs[-1]+.06, 8)):
            z = float(np.interp(x, xs, [p[2] for p in A])); l = .86+g.uniform(-.08, .10); dx, dz = g.uniform(-.07, .07), g.uniform(-.08, .08)
            fr_ += [spl(f"fringe{n}{i}", [(x, hem+.12, z, .085), (x+dx*.2, hem-.14, z, .088), (x+dx*.7, hem-l*.6, z+dz*.6, .082), (x+dx, max(hem-l, .06), z+dz, .058)], C), ball(f"knot{n}{i}", R((x, hem-.12, z)), [.235, .17, .235], C)]
    save(CL+"scarf", "c02", "Thick striped scarf, looped once as if round a neck, drawn in decimetres. Mass: four soft rolls of cloth that lie round an empty neck and sag in front, and two ends that come from behind over both sides and fall in front, each a sheet of five folds that opens out towards the hem. The stripes are the cloth's own surface a hair proud, level on the ends and in wedges across the loop. One end hangs a hand lower than the other. Cut: fine lines along the cloth, the ribs of the knitting. Added: knotted fringe, every tassel a little unlike its neighbour.",
         T("scarf", ["muffler"], {"Wool": "wool"}, mount="surface", setting=["home"]), [L("Wool", U("Scarf", [hoop, ends("L", EL, HL, 1), ends("R", ER, HR, -1), *fr_]), .95)])


# ================================================================ wallet (centimetres)
def rplate(n, x0, x1, y0, y1, z0, z1, r, c, rd=.5, **k):
    """A flat piece with rounded corners and soft edges: two crossed boxes and four corner discs."""
    w, h, d = x1-x0, y1-y0, z1-z0
    return grp(n, [box("wide", [0, 0, 0], [w, h-2*r, d], c, round=rd), box("tall", [0, 0, 0], [w-2*r, h, d], c, round=rd), cyl("corners", [w/2-r, h/2-r, 0], r, d, c, axis="z", round=rd, mirror="xy")], at=[(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], **k)
def flip(shapes):
    """The mirror image in x, worked out in the numbers."""
    out = []
    for x in shapes:
        y = dict(x)
        if "at" in y and "x" not in y.get("mirror", ""): y["at"] = [-y["at"][0], *y["at"][1:]]
        if "rotate" in y: y["rotate"] = [y["rotate"][0], -y["rotate"][1], -y["rotate"][2]]
        if "points" in y: y["points"] = [[-p[0], *p[1:]] for p in y["points"]]
        if "children" in y: y["children"] = flip(y["children"])
        out.append(y)
    return out
def wallet():
    B_, BD, BL, IN, TH, BR = "#8c512e", "#552d19", "#aa6d45", "#9c6039", "#d9b98a", "#c9a24f"; H, Wd, A = 9.0, 10.4, 40
    def stitches(n, x0, x1, y0, y1, z, sides="lrtb"):
        """Rows of slanting stitches round a piece."""
        o = []; g = .40
        for q in sides:
            if q in "tb": m_n = round((x1-x0-.6)/g); o.append(grp(n+q, [box("s", [0, 0, 0], [.25, .085, .10], TH, round=.6, rotate=[0, 0, 9])], at=[(x0+x1)/2, y1 if q == "t" else y0, z], repeat=lin(m_n, 1, 1, g, 0, 0)))
            else: m_n = round((y1-y0-.6)/g); o.append(grp(n+q, [box("s", [0, 0, 0], [.085, .25, .10], TH, round=.6, rotate=[0, 0, 9])], at=[x0 if q == "l" else x1, (y0+y1)/2, z], repeat=lin(1, m_n, 1, 0, g, 0)))
        return o
    def lane(n, x0, x1, y0, y1, z, sides): return grp(n, [box(f"g{q}", [(x0+x1)/2, y1 if q == "t" else y0, z] if q in "tb" else [x0 if q == "l" else x1, (y0+y1)/2, z], [x1-x0, .16, .12] if q in "tb" else [.16, y1-y0, .12], BD, round=.5) for q in sides], mode="sub", blend=.05)
    # one half drawn flat: x from the fold outwards, z towards the inside
    def half(right):
        dent = ([(2.2, 7.3, -.76, .16), (4.0, 7.0, -.90, .20), (6.0, 7.2, -.80, .16)], [(6.2, 1.7, -.78, .16), (7.8, 2.1, -.76, .18), (9.0, 1.8, -.62, .14)]) if right else ([(1.8, 2.4, -.72, .16), (3.6, 2.0, -.86, .20), (5.2, 2.3, -.90, .16)], [(5.6, 6.6, -.92, .16), (7.0, 7.1, -.80, .18), (8.6, 6.9, -.66, .14)])
        cover = [rplate("Cover", .10, Wd, 0, H, -.36, .08, .75, B_, .8), ball("bulge", [5.6, 4.3, -.16], [8.0, 7.0, 1.15], B_, blend=.35), *[spl(f"wear{i}", p, B_, .18, mode="sub") for i, p in enumerate(dent)]]
        k = [*cover, lane("Cover_lane", .3, Wd-.42, .42, H-.42, -.40, "rtb"), *stitches("Cover_stitch", .3, Wd-.42, .42, H-.42, -.34, "rtb")]
        k += [box("foot", [5.6, .28, .28], [9.4, .56, .60], B_, round=.4), box("side", [Wd-.32, 4.0, .28], [.60, 8.0, .60], B_, round=.4), rplate("Lining", 1.0, Wd, 0, 8.0, .46, .74, .60, IN, .7)]
        if right:
            for i, (y, z) in enumerate(((6.5, .74), (5.0, .94), (3.5, 1.14))): k += [grp(f"Slot{i}", [rplate("plate", 1.35, Wd-.12, .12, y, z-.12, z+.20, .35, (IN, BL, IN)[i], .7), box("lip", [5.85, y-.24, z+.21], [8.3, .07, .10], BD, mode="sub", blend=.03, round=.5)])]
            k += [lane("Slot_lane", 1.72, Wd-.48, .46, 3.0, 1.35, "lrb"), *stitches("Slot_stitch", 1.72, Wd-.48, .46, 3.0, 1.33, "lrb")]
        else:
            k += [rplate("Coin_pocket", 1.5, Wd-.25, .30, 5.3, .60, 1.25, .8, IN, .8), ball("coins", [5.8, 2.4, 1.0], [6.8, 3.4, 1.0], IN, blend=.3), rplate("Flap", 1.4, Wd-.15, 2.9, 6.3, 1.18, 1.50, 1.3, BL, .8), box("flap_root", [5.9, 6.0, 1.0], [8.3, .66, .84], BL, round=.6), lane("Flap_lane", 1.9, Wd-.65, 3.36, 5.9, 1.51, "b"), *stitches("Flap_stitch", 2.6, Wd-1.35, 3.36, 5.9, 1.49, "b")]
        return k
    place = lambda n, k, right, **q: grp(n, [grp("turned", k if right else flip(k), at=[.42 if right else -.42, 0, -3.9], rotate=[0, (A-90) if right else (90-A), 0])], **q)
    ov = lambda n, a, b, h, c, **k: S("cylinder", n, [0, H/2, -3.78], [2*a, h, 2*b], c, **k)
    spine = grp("Spine", [ov("o", .80, .62, H-.06, B_, round=.15), ov("i", .46, .26, H+1, BD, mode="sub"), box("back", [0, H/2, -5.68], [4, H+2, 4], B_, mode="intersect"), *[spl(f"wrinkle{i}", [(-.6, y, -4.32, .10), (0, y+d, -4.52, .14), (.6, y-.05, -4.32, .10)], BD, .10, mode="sub") for i, (y, d) in enumerate(((2.2, .12), (4.1, -.10), (6.4, .08)))]], blend=.12)
    # notes: plain, a border line and nothing else; they are folded once with the wallet
    pap, tones = [], (("#a9c29a", "#7f9c72"), ("#d8c795", "#ab9760"), ("#a5bccb", "#738fa2"))
    for i, (top, dx, (c, d)) in enumerate(zip((9.95, 9.45, 10.35), (.0, .35, -.25), tones)):
        z = .15+.125*i
        for right in (True, False):
            t_ = top+(-.22 if right else .10)*(1 if i != 1 else -1); x1 = 9.75-dx*(1 if right else -1); pap.append(place(f"Note{i}{'RL'[not right]}", [box("sheet", [(x1+.1)/2, (t_+.6)/2, z], [x1-.1, t_-.6, .115], c, round=.1), box("border", [(x1+.1)/2-.3, (t_+.6)/2, z], [x1-.6, t_-1.3, 1], d, mode="seam", blend=.045)], right))
        pap.append(box(f"note_fold{i}", [0, (top+.6)/2, -3.80+.17*i], [.98-.10*i, top-.6, .14], c, round=.3))
    card = lambda n, x, y1, z, c, s_: place(n, [rplate("card", x, x+8.2, y1-5.2, y1, z, z+.13, .32, c, .5), box("band", [x+4.1, y1-.62, z+.13], [8.05, .16, .05], s_)] , True)
    cards = [card("Card0", 1.85, 7.45, .73, "#3f7f9c", "#e8e3d4"), card("Card1", 1.60, 5.85, .92, "#d8683f", "#f0dcc0")]
    snap_ = [place("Snap", [lathe("snap", [5.85, 4.55, 1.46], [[.52, -.10], [.56, .04], [.50, .12], [.36, .14], [.33, .20], [.20, .27], [0, .30]], BR, rotate=[90, 0, 0])], False)]
    Uc = lambda n, k: [grp(n, k, size=.0096, at=[-.012, .001, -.010], rotate=[0, 22, 0])]      # turned a little, so that both halves are seen
    save(CL+"wallet", "c02", "Brown leather wallet that stands half open like a book, at real size, drawn in centimetres. Each half is drawn flat and then turned about the fold: a cover with soft worn edges and a bulge from what lies inside, a lining that is open at the top and holds three folded notes, on the right three stepped card slots with two cards, on the left a coin pocket with a flap and a brass snap. Cut: sunken lanes for the stitches, lips of the slots, shallow dents of wear, wrinkles on the spine. Repeats: rows of slanting stitches. The notes are plain, with a border line only.",
         T("wallet", ["purse", "billfold"], {"Leather": "leather", "Paper": "paper", "Plastic_cards": "plastic", "Brass": "brass"}, mount="surface", setting=["home"]),
         [L("Leather", Uc("Wallet", [place("Right_half", half(True), True), place("Left_half", half(False), False), spine]), .6), L("Paper", Uc("Notes", pap), .85), L("Plastic_cards", Uc("Cards", cards), .35), L("Brass", Uc("Snap", snap_), .3, 1)])


# ================================================================ umbrella (decimetres)
def umbrella():
    RE, YE, DK, STL_, SD, WO, WOD, PL, PLD = "#c93a36", "#efb93a", "#8e2623", "#c6cacd", "#8e9499", "#a4693a", "#7a4a26", "#30343b", "#1f2227"
    AP, RIM, RR = 9.62, 7.12, 5.05; h = AP-RIM; R0 = (RR*RR+h*h)/(2*h); yc = AP-R0; a_ = math.radians(22.5); cz, wx = math.cos(a_), RR*math.sin(a_); lone = lambda r: yc+math.sqrt(max(0, R0*R0-r*r))
    # one panel facing +z: the ribs' own curve drawn out sideways, pulled a little inwards between them, clipped to its wedge
    def skin(n, g, c, **k): return grp(n, [S("cylinder", "dome", [0, yc, 0], [2*(R0+g), 4.4, 2*(R0*cz+g)], c, axis="x"), ball("taut", [0, 11.35, 5.9], [3.3-2*g, 6.4-2*g, 7.4-2*g], c, mode="sub", blend=.9)], **k)
    def panel(n, c, turn):
        k = [skin("outside", .045, c), skin("inside", -.055, c, mode="sub"), grp("clip_r", [box("half", [-2.2, 8.4, 2.6], [4.4, 4, 5.8], c)], rotate=[0, 22.5, 0], mode="intersect"), grp("clip_l", [box("half", [2.2, 8.4, 2.6], [4.4, 4, 5.8], c)], rotate=[0, -22.5, 0], mode="intersect"),
             box("height", [0, (RIM+AP)/2+.1, 2.35], [3.94, AP-RIM+.24, 4.74], c, mode="intersect"), S("cylinder", "scallop", [0, RIM-.52, 5], [2*wx*1.17, 10, 2.0], c, axis="z", mode="sub")]
        return grp(n, [grp("quarter", k, repeat=rad(4, 0))], rotate=[0, turn, 0])
    rib_arc = lambda n, r1, r0, w, c, far, **k: grp(n, [cyl("o", [0, yc, 0], R0+r1, w, c, axis="x"), cyl("i", [0, yc, 0], R0+r0, w+1, c, axis="x", mode="sub"), box("reach", [0, RIM+1.47, far/2], [1, 3, far], c, mode="intersect")], **k)
    eight = lambda n, k: grp(n, [grp("one", k, repeat=rad(8, 0))], rotate=[0, 22.5, 0])
    # a felled seam over every rib, a hem that follows the scallops, a cap where the panels meet
    seams = eight("Seams", [rib_arc("seam", .075, -.12, .085, DK, 5.06)])
    cap = grp("Cap", [lathe("cap", [0, AP, 0], [[.62, -.05], [.60, .035], [.40, .085], [.14, .11]], DK)])
    cloth = [panel("Panels_red", RE, 0), panel("Panels_yellow", YE, 45), seams, cap]
    # frame: ribs under the seams, stretchers from the runner, a shaft in two tubes
    m_ = 2.75; ym = lone(m_)-.26; run = 7.42
    ribs = eight("Ribs", [rib_arc("rib", -.09, -.20, .11, STL_, 5.0), rod("stretcher", (0, run, .17), (0, ym, m_), .042, SD, round=1), box("joint", [0, ym+.05, m_], [.17, .20, .24], SD, round=.4, rotate=[26, 0, 0])])
    shaft = [cyl("shaft", [0, 5.6, 0], .105, 8.0, STL_, round=.05), cyl("lower_tube", [0, 3.75, 0], .135, 2.9, STL_, round=.15), cyl("spring", [.10, 7.05, 0], .045, .20, SD, axis="x", round=.4), lathe("ferrule", [0, 9.98, 0], [[.17, -.36], [.15, -.05], [.10, .24], [.055, .36], [0, .40]], STL_)]
    notch = [grp("Runner", [lathe("runner", [0, run-.10, 0], [[.17, -.40], [.19, -.34], [.19, .02], [.29, .06], [.29, .20], [.20, .24]], PL), box("slots", [0, run+.03, 0], [.09, .16, .10], PLD, mode="sub", repeat=rad(8, .28)), box("button", [0, run-.32, .19], [.12, .22, .10], RE, round=.5)]), lathe("Crown", [0, AP-.32, 0], [[.20, -.18], [.30, -.10], [.30, .06], [.18, .16]], PL),
             eight("Tips", [ball("tip", [0, RIM, RR+.02], [.17, .17, .20], PL)])]
    # handle: a bent stick with a collar; its bend lies in the saddle of the foot
    bend = [(0, 2.45, 0, .185), (0, 1.75, 0, .195), (0, 1.25, 0, .20), (.13, .82, 0, .20), (.45, .53, 0, .20), (.85, .47, 0, .20), (1.22, .68, 0, .20), (1.38, 1.05, 0, .195), (1.38, 1.38, 0, .185)]
    grain = [spl(f"grain{i}", [(x+dx, y, z_+dz, .02) for (x, y, z_, r_), dz in zip(bend, d_)], WOD, .02, mode="sub") for i, (dx, d_) in enumerate(((.03, (.185, .20, .20, .20, .205, .205, .20, .20, .19)), (-.04, (-.185, -.19, -.20, -.205, -.20, -.205, -.20, -.195, -.185))))]
    handle = grp("Handle", [spl("bend", bend, WO), *grain]); collar = lathe("Collar", [0, 2.42, 0], [[.21, -.16], [.225, -.10], [.225, .10], [.16, .18]], SD)
    groove = lambda g, c: spl("groove", [(x, y, z_, r_+g) for x, y, z_, r_ in bend[2:]], c, 0, mode="sub")
    foot = grp("Foot", [lathe("disc", [.45, .16, 0], [[1.72, -.16], [1.76, -.10], [1.74, .02], [1.55, .10], [.90, .16], [0, .19]], PL), box("saddle", [.68, .33, 0], [1.20, .46, .76], PL, round=.22, blend=.12), cyl("ring", [.45, .22, 0], 1.30, .10, PLD, mode="seam", blend=.035), groove(-.015, PLD)])
    save(CL+"umbrella", "c02", "Open umbrella in a small foot, drawn in decimetres. Mass: a canopy of eight panels, red and yellow in turn; each panel is the curve of the ribs drawn out sideways, pulled inwards between them and clipped to its wedge, so the cloth stands taut from rib to rib. Cut: scalloped lower edge, hollow below. Repeats: one panel four times in each colour, one rib with seam, stretcher, joint and tip eight times. Added: steel shaft of two tubes, runner with its slots and button, crown, cap and ferrule, a bent wooden handle whose bend lies in the saddle of a round foot.",
         T("umbrella", ["parasol", "brolly"], {"Cloth": "cloth", "Steel": "steel", "Plastic": "plastic", "Wood": "wood"}, setting=["home"]),
         [L("Cloth", U("Canopy", cloth), .75), L("Steel", U("Frame", [ribs, *shaft, collar]), .3, 1), L("Plastic", U("Fittings", [*notch, foot]), .45), L("Wood", U("Handle", [handle]), .4)])


# ================================================================ wig (decimetres)
def wig():
    H1, H2, H3, HD = "#c9652b", "#b5531f", "#d97d3c", "#7d3714"; WO, WOL, WOD = "#c79a63", "#d8b07a", "#8e6637"; g = np.random.default_rng(12)
    skull = [ball("cranium", [0, 3.58, -.10], [1.54, 1.84, 1.96], WO), spl("face", [(0, 3.45, .16, .71), (0, 2.95, .20, .66), (0, 2.52, .34, .42)], WO, .40), ball("nape", [0, 2.95, -.34], [1.00, 1.5, 1.0], WO, blend=.35)]
    neck = lathe("neck", [0, 1.5, -.10], [[.98, -1.16], [.80, -1.08], [.54, -.80], [.43, -.35], [.42, .20], [.45, .75], [.46, 1.1]], WO, blend=.16)
    stand = [lathe("foot", [0, .20, -.10], [[1.30, -.20], [1.34, -.15], [1.34, -.02], [1.26, .04], [1.18, .05], [1.16, .13], [.98, .18]], WOL), cyl("ring", [0, .62, -.10], .71, .10, WOL, round=.5), cyl("ring2", [0, .80, -.10], .58, .07, WOL, round=.5)]
    rings = [cyl(f"turned{i}", [0, y, 0], 3, .02, WOD, mode="seam", blend=.022) for i, y in enumerate((1.28, 1.40))]
    F = SDF(skull); o0 = V(0, 3.55, -.10)
    def at(az, el, lift=0):
        """A place on the head: az 0 front, 90 = +x; el up from the ears."""
        a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); P, N = F.hits([o0+d*3], [-d], 9); return P[0]+N[0]*lift
    cap = grp("Cap", [*bigger(skull[:1], .15, H2), {**ball("back", [0, 3.05, -.42], [1.50, 1.7, 1.30], H2), "blend": .25}, box("low", [0, 1.75, 0], [6, 1.4, 6], H2, mode="sub", blend=.1), ball("face", [0, 2.95, 1.10], [1.44, 2.05, 1.9], HD, mode="sub", blend=.05)])
    def lock(n, pts, r, w, turns, c, ph=0, tail=.35, start=.55):
        """A springy ringlet: a cord wound round a hanging line, wide in the middle, thin at the tip."""
        q = curve([(*p, 0) for p in pts], 8)[:, :3]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]]; l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; l_ /= l_[-1]; m = int(turns*4.4)+2; out = []
        for t in np.linspace(0, 1, m):
            p = V([np.interp(t, l_, q[:, i]) for i in range(3)]); p2 = V([np.interp(min(1, t+.05), l_, q[:, i]) for i in range(3)]); p1 = V([np.interp(max(0, t-.05), l_, q[:, i]) for i in range(3)]); d = unit(p2-p1)
            x = V(p[0], 0, p[2]+.1); x = unit(x-d*(x@d)); y = np.cross(d, x); f = min(1, t/.22+.15)*(1-.35*max(0, t-.6)/.4); b = 2*math.pi*turns*t+ph; hand = 1 if pts[0][0] >= 0 else -1
            out.append((*(p+(x*math.cos(b)+y*math.sin(b)*hand)*w*f), r*(start+(1-start)*min(1, t/.25))*(1-(1-tail)*max(0, (t-.65)/.35)**1.4)))
        return spl(n, out, c, 0)
    part = 14; locks_ = []; tone = lambda: (H1, H1, H3, H2)[int(g.integers(4))]
    # lower row: long ringlets from ear to ear round the back; upper row over them; then short springy ones along the parting
    for i, az in enumerate(np.linspace(68, 292, 10)):
        a = az+g.uniform(-4, 4); p0 = at(a, 12, .12); d = unit(V(p0[0], 0, p0[2]+.1)); y1 = g.uniform(1.70, 2.15); k = g.uniform(.88, 1.15); f_ = V(p0[0], 0, p0[2]); hang = lambda o, y: f_+d*o+V(0, y, 0)
        locks_.append(lock(f"long{i}", [p0, hang(.30, 3.15), hang(.36, 2.65), hang(.30, y1)], .108*k, .185*k, g.uniform(5.2, 6.4), tone(), g.uniform(0, 6.3)))
    for i, az in enumerate(np.linspace(50, 310, 11)):
        a = az+g.uniform(-5, 5); k = g.uniform(.9, 1.2); q = at(a, 8, .42); d = unit(V(q[0], 0, q[2]+.1))
        locks_.append(lock(f"mid{i}", [at(a, 48, .10), at(a, 28, .36), q+d*.12, q+d*(.18+.05*k)+V(0, -.50, 0), q+d*.12+V(0, -g.uniform(.80, 1.20), 0)], .115*k, .195*k, g.uniform(4.8, 5.8), tone(), g.uniform(0, 6.3)))
    for i, (a0, e0, a1, e1, k, n_) in enumerate(((17, 42, 60, 12, .92, 4.6), (10, 42, -58, 14, 1.0, 5.4), (20, 60, 64, 26, 1.0, 4.4), (2, 60, -60, 28, 1.05, 4.6), (28, 76, 70, 34, 1.1, 3.8), (-14, 76, -66, 38, 1.15, 3.8), (112, 78, 102, 40, 1.15, 3.6), (-112, 78, -104, 38, 1.1, 3.6), (165, 74, 146, 34, 1.15, 3.8), (195, 74, 206, 32, 1.1, 3.8))):
        locks_.append(lock(f"top{i}", [at(a0, e0, .12), at(a0+(a1-a0)*.4, e0+(e1-e0)*.3, .30 if i > 1 else .21), at(a0+(a1-a0)*.8, e0+(e1-e0)*.75, .34 if i > 1 else .27), at(a1, e1-10, .38), at(a1, e1-24, .40)], .120*k, .180*k, n_, tone(), g.uniform(0, 6.3)))
    crown = [spl("parting", [(*at(part, e, .15), .042) for e in (42, 58, 74, 90, 106)], HD, .03, mode="sub")]
    hair = [grp("Hair_cap", [*cap["children"], *crown]), *locks_]
    tg = T("wig", ["hair piece", "fake hair"], {"Wood": "wood", "Hair": "hair"}, mount="surface", setting=["theatre", "home"], parts={"wig": {"layers": ["Hair"], "joint": "loose"}}, sockets={"worn": {"fits": "head", "at": [0, .335, -.01], "size": .156}})
    save(CL+"wig", "c02", "Curly ginger wig on a wooden head without a face, drawn in decimetres. Mass: a smooth head of three masses, on a turned neck and foot with rings. The wig is a close cap, open at the face, on which springy ringlets sit in three rows: long ones from ear to ear round the back, wider ones over them, short ones that spring from the parting to both sides. Every ringlet is a cord wound round its own hanging line, unlike the next in length, width, turns and tone, and thins out at the tip. The wig is a loose part.",
         tg, [L("Wood", U("Stand", [grp("Head", [neck, *skull, *rings]), *stand]), .5), L("Hair", U("Wig", hair), .7)])


NAMES = ("sweater", "pajamas", "tuxedo", "swimsuit", "scarf", "wallet", "umbrella", "wig")
if __name__ == "__main__":
    for n in sys.argv[1:] or NAMES: globals()[n]()
