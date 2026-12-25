"""REDO 41: roast and raw chicken, grilled fish, pork chop cooked and raw, raw meat, teddy bear, scarecrow.
Usage: python tools/designs/redo41.py [name ...]   (writes the candidate; no name: all)
Food is designed in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from he01 import R, euler, rot, curve
from people import unit, V, spl, rod, basis, lens
from redo15 import Field, el, sub, tube, inlay, inflate, lay
from redo38 import facet, top, surface_line

CAND = dict(teddy_bear="c02", scarecrow="c02")
DIR = dict(teddy_bear="everyday/props/toys", scarecrow="everyday/props/garden")
OUT = {}
def piece(f): OUT[f.__name__] = f; return f
def tags(n):
    t = json.loads((ROOT / DIR.get(n, "food/props/food") / n / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None); return t
m_ = dict(mirror="x")

# ================================================================ birds (on the back, breast up, legs to +z)
def chicken(raw):
    SKIN, TONE, FOLD, BONE, STRING = ("#f3c5b9", "#e8ab9f", "#d79a8c", "#efe3cd", "#e6dcc0") if raw else ("#c9791f", "#b0601a", "#8a4512", "#ecd9ac", "#e2cf9c")
    body = [el("carcass", (0, 5.4, -.8), (13.4, 10.8, 21.0), SKIN),
            *[el(f"breast{q}", (sg*2.55, 7.7, -3.7), (9.0, 10.8, 15.8), SKIN, blend=2.4) for q, sg in (("l", 1), ("r", -1))],
            el("saddle", (0, 5.0, 6.2), (9.0, 7.6, 8.4), SKIN, blend=2.0),
            el("tail", (0, 3.5, 10.0), (4.6, 2.9, 5.4), SKIN, rotate=[-12, 0, 0], blend=1.3), el("tail_tip", (0, 4.0, 12.0), (3.0, 1.7, 2.6), SKIN, rotate=[-24, 0, 0], blend=.8),
            sub(tube("keel", [(0, 12.6, -9.6, .1), (0, 13.75, -6.4, .3), (0, 13.6, -1.6, .34), (0, 11.6, 3.6, .1)], SKIN), blend=1.0)]
    # neck end: the skin drawn down over a low wide opening as a flap
    body += [sub(el("neck_open", (.2, 3.0, -11.0), (6.4, 2.6, 3.6), TONE), blend=.9),
             tube("flap", [(-4.6, 3.4, -8.6, .9), (-2.2, 4.5, -10.2, 1.15), (.8, 4.7, -10.7, 1.25), (4.6, 3.2, -8.6, .9)], SKIN, 1.2),
             sub(tube("flap_fold", [(-3.4, 7.2, -10.3, .06), (-.6, 6.9, -11.3, .24), (2.9, 7.4, -10.4, .06)], SKIN), blend=.6)]
    # legs: thigh along the flank to the knee, then the club of the drumstick back and up, ankles side by side
    body += [grp("leg", [tube("thigh", [(3.6, 4.0, 6.0, 2.6), (6.0, 4.3, 2.2, 3.2), (7.0, 5.6, -.6, 2.5)], SKIN),
                         tube("drum", [(7.0, 6.0, -.8, 2.2), (6.7, 6.9, 2.2, 3.05), (5.3, 7.9, 5.6, 2.8), (2.9, 9.3, 9.2, 1.75), (1.2, 10.4, 11.9, 1.14)], SKIN, 1.0),
                         tube("cuff", [(1.2, 10.4, 11.9, 1.0), (1.3, 10.85, 13.0, 1.32), (1.55, 11.2, 13.8, 1.05)], TONE, .25)], blend=.5, **m_)]
    # wings: upper arm, forearm folded back along it, the tip turned in under the back
    body += [grp("wing", [tube("arm", [(5.4, 7.6, -8.2, 2.0), (7.2, 5.4, -6.0, 2.0), (7.9, 3.4, -3.8, 1.6)], SKIN),
                          tube("fore", [(7.9, 3.2, -3.7, 1.55), (8.0, 2.4, -6.2, 1.5), (7.2, 1.9, -9.0, 1.15)], SKIN, .4),
                          tube("tip", [(7.2, 1.8, -9.0, 1.05), (5.6, 1.2, -10.5, .92), (3.4, .9, -10.8, .5)], TONE, .3)], blend=.55, **m_)]
    body += [facet("under", (0, .15, 0), (0, -1, 0), SKIN, .8),
             sub(tube("groin", [(3.0, 9.8, 2.2, .06), (3.6, 8.7, 5.0, .22), (2.7, 7.4, 7.4, .06)], SKIN), blend=.7, **m_),
             sub(tube("vent", [(-1.9, 5.7, 9.4, .1), (0, 6.3, 9.2, .5), (1.9, 5.7, 9.4, .1)], FOLD), blend=.4)]
    # twine: two turns laid tight round both ankles (the outline of two circles), a knot on top with short ends
    c0, ax = V(0, 10.42, 11.95), unit(V(0, .38, 1)); u, w = V(1, 0, 0), V(0, ax[2], -ax[1])
    for i, s_ in enumerate((-.21, .21)):
        pts = []
        for a in np.radians([0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360]):
            q = math.cos(a); p = c0+ax*s_+u*(1.2*np.sign(round(q, 3))+1.2*q)+w*1.2*math.sin(a); pts.append((*p, .21))
        body.append(tube(f"twine{i}", pts, STRING))
    k = c0+w*1.42
    body += [el("knot", k, (.9, .55, .95), STRING), tube("end_a", [(*k, .2), (*(k+V(.7, .12, .2)), .19), (*(k+V(1.35, -.1, .75)), .16)], STRING), tube("end_b", [(*k, .2), (*(k+V(-.6, .12, .35)), .19), (*(k+V(-1.0, .0, 1.1)), .16)], STRING)]
    e, d = V(1.55, 11.2, 13.8), unit(V(.28, .40, 1.0))
    bone = [grp("knuckle", [tube("shaft", [(*(e-d*.6), .62), (*(e+d*.7), .56), (*(e+d*1.3), .62)], BONE),
                            el("knob_a", e+d*1.45+V(.36, .05, 0), (.95, 1.2, 1.1), BONE, blend=.25), el("knob_b", e+d*1.45+V(-.36, .05, 0), (.95, 1.2, 1.1), BONE, blend=.25)], **m_)]
    return body, bone

def bird(name, raw, about):
    meat, bone = chicken(raw)
    return about, tags(name), [lay("Poultry", meat, .5 if raw else .32), lay("Bone_drumsticks", bone, .5)]

@piece
def roast_chicken():
    return bird("roast_chicken", False, "Mass: a whole roast bird on its back: one egg-shaped carcass, two high breast swells with a soft keel line between them. Added: thighs folded along the flanks into drumsticks that rise side by side, wings folded flat with the tip tucked under, tail, neck flap, two turns of twine with a knot. Cut: flat underside, neck opening, folds. Mirror: everything but the twine.")
@piece
def raw_chicken():
    return bird("raw_chicken", True, "Mass: the uncooked twin of the roast chicken in pale skin: one egg-shaped carcass, two high breast swells with a soft keel line. Added: thighs into drumsticks side by side, wings folded flat with the tip tucked under, tail, neck flap, two turns of twine. Cut: flat underside, neck opening, folds. Mirror: everything but the twine.")


# ================================================================ grilled fish (on its side, head to +z, back to -x)
FISH = [(13.7, .30, .50, .50), (12.7, .18, 1.35, .90), (10.9, .02, 2.55, 1.45), (8.3, -.10, 3.70, 1.85), (5.0, -.15, 4.45, 2.10), (1.4, -.10, 4.45, 2.08), (-2.2, .0, 3.75, 1.80), (-5.4, .05, 2.60, 1.35), (-7.9, .05, 1.65, .95), (-9.7, .05, 1.30, .68), (-11.0, .05, 1.50, .50)]
def fish_y(w): return .30+.70*w
@piece
def grilled_fish():
    from redo10 import poly
    SKIN, BACK, FIN, RAY, SEAR, FLESH, EYE_W, BLACK = "#c8a062", "#a47b42", "#94682f", "#71491d", "#4a2c14", "#dcb888", "#ddd3ba", "#3a3230"
    body = [tube(f"body{i}", [(m+f*(h-w*q), fish_y(w), z, w*q) for z, m, h, w in FISH], SKIN, .9 if i else 0) for i, (f, q) in enumerate(((0, 1), (.52, .93), (-.52, .93), (1, .62), (-1, .62)))]
    body.append(facet("under", (0, .05, 0), (0, -1, 0), SKIN, .4))
    F = Field(body)
    def on(pts, lift=0.0, dense=0):
        if dense: pts = [tuple(p) for p in np.column_stack([curve([(x, 0, z, 0) for x, z, r in pts], dense)[:, [0, 2]], np.interp(np.linspace(0, 1, (len(pts)-1)*dense), np.linspace(0, 1, len(pts)), [p[2] for p in pts])])]
        out = [(x, top(F, x, z), z, r) for x, z, r in pts]
        return [(x, round(y+lift, 3), z, r) for x, y, z, r in out if y is not None]
    # colour: a darker back with a soft long border; the cooked skin elsewhere
    back = [tube("back_band", [(-1.7, 1.6, -12, 1.2), (-2.5, 1.8, -8.5, 1.55), (-4.0, 2.2, -4.5, 1.9), (-5.2, 2.7, 0, 2.3), (-5.5, 2.9, 5, 2.4), (-4.6, 2.7, 9, 2.3), (-2.7, 2.2, 12.4, 1.7), (-1.2, 1.7, 14.8, 1.1)], BACK)]
    # head: the gill cover stands a little proud, a deep slit behind it, a curved line on the cheek, jaws and lips
    cover = inlay("gill_cover", body, [cyl("round", [.15, 2, 9.1], 2.75, 9, SKIN), cyl("cheek", [.2, 2, 11.2], 2.6, 9, SKIN), box("nose", [.2, 2, 15], [6, 9, 6], SKIN)], SKIN, .28, .4)
    head = [sub(tube("slit", on([(-2.5, 7.9, .06), (-1.9, 6.9, .22), (-.6, 6.05, .3), (.9, 6.1, .3), (2.1, 6.9, .24), (2.9, 8.2, .06)], .02), SEAR), blend=.18),
            sub(tube("cheek_line", on([(-.9, 8.5, .05), (.3, 8.1, .15), (1.5, 8.6, .16), (1.9, 10.2, .12), (1.5, 11.4, .05)], .14), RAY), blend=.14),
            tube("lip_up", on([(-.35, 13.5, .20), (.35, 12.7, .26), (1.05, 11.7, .22), (1.35, 11.0, .08)], -.02), SKIN, .15),
            sub(tube("mouth", [(.42, .35, 14.35, .15), (.42, .7, 14.22, .17), *on([(.45, 13.9, .17), (.62, 13.2, .17), (1.0, 12.4, .17), (1.5, 11.5, .13), (1.7, 10.9, .05)], .05)], SEAR), blend=.12),
            sub(el("nostril", (-1.0, top(F, -1.0, 12.4), 12.4), (.34, .4, .5), SEAR), blend=.1)]
    ex, ez = -.62, 11.0; ey = top(F, ex, ez)+.10; tilt = [6, 0, 10]
    eye = [sub(grp("socket", [cyl("ring", [0, 0, 0], .84, .5, RAY, round=.3)], at=R((ex, ey+.02, ez)), rotate=tilt), blend=.12),
           grp("eye", [cyl("white", [0, -.12, 0], .70, .46, EYE_W, round=.6), cyl("pupil", [.03, -.06, .03], .37, .40, BLACK, round=.4)], at=R((ex, ey-.02, ez)), rotate=tilt)]
    # four scored cuts slanting over the flank, open to the pale flesh; grill marks across them bend with the form
    cuts = [sub(tube(f"{q}{i}", on([(-2.9*k, z-1.5, .03), (-1.5*k, z-.85, .75*w), (0, z, w), (1.5*k, z+.95, .8*w), (2.8*k, z+1.9, .03)], up), c), blend=bl) for i, (z, k) in enumerate(((-5.0, .66), (-2.0, .86), (1.1, 1.0), (4.1, .98))) for q, w, up, c, bl in (("score", .50, .10, RAY, .16), ("flesh", .30, -.24, FLESH, .03))]
    marks = [tube(f"mark{i}", on([(-3.1*k, z+1.9, .05), (-1.6*k, z+.75, .24), (0, z, .28), (1.5*k, z-.5, .24), (2.7*k, z-.8, .05)], .0, 4), SEAR) for i, (z, k) in enumerate(((-6.6, .5), (-3.6, .72), (-.6, .95), (2.4, 1.0), (4.95, .85)))]
    lateral = sub(tube("lateral_line", on([(-.9, 5.4, .05), (-.75, 2, .1), (-.3, -3, .1), (.05, -8.6, .05)], .05, 4), RAY), blend=.1)
    skin = body+[inlay("back", body, back, BACK, .05, .8), cover, *head, lateral, inlay("grill", body, marks, SEAR, .16, 0), *cuts, *eye]
    # fins: a thin web, a rib along every ray, the edge scalloped by the ray tips
    def fin(n, root, tips, y0, y1, r0=.24, r1=.11, t=.28, out=1.0, fork=False):
        edge = [tuple(V(a)+(V(p)-V(a))*out) for a, p in zip(root, tips)]
        parts = [(root[i], edge[i], edge[i+1], root[i+1]) for i in range(len(edge)-1)] if fork else [(root[0], *edge, root[-1])]
        kids = [grp("web", [poly("p", [(x, -z) for x, z in part], -t/2, t/2, FIN) for part in parts], at=[0, (y0+y1)/2, 0], rotate=[-90, 0, 0])]
        for i, (a, p) in enumerate(zip(root, tips)):
            m = (V(a)+V(p))/2; kids.append(tube(f"ray{i}", [(a[0], y0, a[1], r0), (m[0], (y0+y1)/2, m[1], (r0+r1)/2), (p[0], y1, p[1], r1)], RAY if i % 2 else FIN, .05))
        return grp(n, kids)
    li = lambda a, b, m: [tuple(V(a)+(V(b)-V(a))*i/(m-1)) for i in range(m)]
    fins = [fin("dorsal", li((-4.0, 6.0), (-2.7, -4.4), 11), [(-5.2, 5.0), (-6.0, 3.6), (-6.3, 2.3), (-6.25, 1.1), (-6.0, -.1), (-5.7, -1.2), (-5.4, -2.3), (-5.1, -3.4), (-4.7, -4.5), (-4.2, -5.4), (-3.5, -6.0)], 1.5, 1.25),
            fin("anal", li((3.2, -2.6), (1.9, -6.2), 6), [(5.0, -4.2), (5.1, -5.1), (4.7, -5.9), (4.2, -6.6), (3.6, -7.2), (2.9, -7.6)], 1.1, .9),
            fin("pelvic", li((3.9, 5.2), (3.9, 3.6), 5), [(5.7, 2.9), (5.8, 2.2), (5.5, 1.7), (5.1, 1.5), (4.6, 1.6)], 1.2, .8),
            fin("tail", li((-1.1, -10.4), (1.2, -10.4), 11), [(-4.0, -15.2), (-3.5, -15.0), (-2.8, -14.3), (-2.0, -13.6), (-1.1, -13.1), (0, -12.9), (1.2, -13.1), (2.1, -13.6), (2.9, -14.3), (3.6, -15.0), (4.1, -15.2)], .72, .75, .26, .13, fork=True)]
    pect_y = lambda x, z: (top(F, x, z) or 1)+.10
    root = li((1.9, 5.4), (2.7, 5.2), 5); tips = [(2.1, 2.9), (2.5, 2.6), (2.9, 2.6), (3.3, 2.9), (3.6, 3.4)]
    fins.append(grp("pectoral", [tube(f"ray{i}", [(a[0], pect_y(*a), a[1], .24), *[((a[0]+(p[0]-a[0])*f), pect_y(a[0]+(p[0]-a[0])*f, a[1]+(p[1]-a[1])*f), a[1]+(p[1]-a[1])*f, r) for f, r in ((.5, .24), (1, .14))]], FIN if i % 2 else RAY, .1 if i else 0) for i, (a, p) in enumerate(zip(root, tips))]))
    about = "Mass: a whole grilled fish lying on its side, head forward: a deep flat body lofted from snout to tail root. Cut: four slanting scores open to pale flesh, gill slit, cheek line, mouth, lateral line. Added: raised gill cover, flat eye in its ring, dorsal, anal, belly, side and forked tail fins with a rib along every ray. Inlaid: a darker back and grill marks that bend with the flank."
    return about, tags("grilled_fish"), [lay("Fish", skin+fins, .38)]


if __name__ == "__main__":
    for name in sys.argv[1:] or list(OUT):
        about, tg, layers = OUT[name]()
        path = ROOT / DIR.get(name, "food/props/food") / name / "candidates" / (CAND.get(name, "c03")+".json")
        path.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float), encoding="utf-8")
        print(name, path.stem, path.stat().st_size//1024, "KB")
