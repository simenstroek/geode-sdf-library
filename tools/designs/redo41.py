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
from redo38 import facet, top, surface_line, flecks

CAND = dict(teddy_bear="c02", scarecrow="c02")
DIR = dict(teddy_bear="everyday/props/toys", scarecrow="everyday/props/garden")
OUT = {}
def piece(f): OUT[f.__name__] = f; return f
def tags(n):
    t = json.loads((ROOT / DIR.get(n, "food/props/food") / n / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None); return t
m_ = dict(mirror="x")
def shift(layers, d):
    """Move finished layers by d (cm), so that the piece stands on y 0 about the middle."""
    for l in layers:
        for g in l["shapes"]: g["at"] = R(V(g["at"])+V(d)*.01)
    return layers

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
    body += [grp("leg", [tube("thigh", [(3.6, 4.0, 6.0, 2.6), (6.0, 4.3, 2.2, 3.2), (7.0, 5.6, -.6, 2.5)], SKIN)], blend=.5, **m_)]
    legs = [(1, .62, .5), (-1, -.62, -.35)]                # the right one lies a little higher and further out, so the ends are no pair of eyes
    for sg, hi, out_ in legs:
        body.append(grp(f"drum{'lr'[sg < 0]}", [tube("drum", [(sg*7.0, 6.0, -.8, 2.2), (sg*6.7, 6.9, 2.2, 3.05), (sg*5.3, 7.9+hi*.3, 5.6, 2.8), (sg*2.8, 9.3+hi*.7, 9.2, 1.7), (sg*.98, 10.3+hi, 11.7+out_, .98)], SKIN),
                                                tube("cuff", [(sg*.98, 10.3+hi, 11.7+out_, .85), (sg*1.15, 10.75+hi, 13.0+out_, 1.36), (sg*1.4, 11.1+hi, 13.8+out_, 1.05)], TONE, .2)], blend=.5))
    # wings: upper arm, forearm folded back along it, the tip turned in under the back
    body += [grp("wing", [tube("arm", [(5.4, 7.6, -8.2, 2.0), (7.2, 5.4, -6.0, 2.0), (7.9, 3.4, -3.8, 1.6)], SKIN),
                          tube("fore", [(7.9, 3.2, -3.7, 1.55), (8.0, 2.4, -6.2, 1.5), (7.2, 1.9, -9.0, 1.15)], SKIN, .4),
                          tube("tip", [(7.2, 1.8, -9.0, 1.05), (5.6, 1.2, -10.5, .92), (3.4, .9, -10.8, .5)], TONE, .3)], blend=.55, **m_)]
    body += [facet("under", (0, .15, 0), (0, -1, 0), SKIN, .8),
             sub(tube("groin", [(3.0, 9.8, 2.2, .06), (3.6, 8.7, 5.0, .22), (2.7, 7.4, 7.4, .06)], SKIN), blend=.7, **m_),
             sub(tube("vent", [(-1.9, 5.7, 9.4, .1), (0, 6.3, 9.2, .5), (1.9, 5.7, 9.4, .1)], FOLD), blend=.4)]
    # twine: two turns laid tight round both ankles (the outline of two circles), a knot on top with short ends
    c0, ax = V(0, 10.38, 11.85), unit(V(0, .38, 1)); u = unit(V(.98, .62*ax[2], -.62*ax[1])); w = unit(np.cross(ax, u)); hl = math.hypot(.98, .62)
    for i, s_ in enumerate((-.2, .2)):
        pts = []
        for a in np.radians([0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360]):
            q = math.cos(a); p = c0+ax*s_+u*(hl*np.sign(round(q, 3))+1.06*q)+w*1.06*math.sin(a); pts.append((*p, .2))
        body.append(tube(f"twine{i}", pts, STRING))
    k = c0+w*1.26
    body += [el("knot", k, (.9, .55, .95), STRING), tube("end_a", [(*k, .2), (*(k+V(.7, .12, .2)), .19), (*(k+V(1.35, -.1, .75)), .16)], STRING), tube("end_b", [(*k, .2), (*(k+V(-.6, .12, .35)), .19), (*(k+V(-1.0, .0, 1.1)), .16)], STRING)]
    bone = []
    for sg, hi, out_ in legs:
        e, d = V(sg*1.4, 11.1+hi, 13.8+out_), unit(V(sg*.28, .46, 1.0))
        bone.append(grp(f"knuckle{'lr'[sg < 0]}", [tube("shaft", [(*(e-d*.6), .62), (*(e+d*.7), .55), (*(e+d*1.25), .6)], BONE),
                        el("knob_a", e+d*1.4+V(.40, .12*sg, 0), (.85, 1.15, 1.05), BONE, blend=.2), el("knob_b", e+d*1.4+V(-.40, -.12*sg, 0), (.85, 1.15, 1.05), BONE, blend=.2)]))
    return body, bone

def bird(name, raw, about):
    meat, bone = chicken(raw)
    return about, tags(name), shift([lay("Poultry", meat, .5 if raw else .32), lay("Bone_drumsticks", bone, .5)], (0, -.2, -1.8))

@piece
def roast_chicken():
    return bird("roast_chicken", False, "Mass: a whole roast bird on its back: one egg-shaped carcass, two high breast swells with a soft keel line between them. Added: thighs folded along the flanks into drumsticks that rise close together, one a little higher, wings folded flat with the tip tucked under, tail, neck flap, two turns of twine with a knot. Cut: flat underside, neck opening, folds. Mirror: carcass, thighs and wings.")
@piece
def raw_chicken():
    return bird("raw_chicken", True, "Mass: the uncooked twin of the roast chicken in pale skin: one egg-shaped carcass, two high breast swells with a soft keel line. Added: thighs into drumsticks side by side, wings folded flat with the tip tucked under, tail, neck flap, two turns of twine. Cut: flat underside, neck opening, folds. Mirror: carcass, thighs and wings.")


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
            sub(tube("mouth", [(.40, .45, 14.42, .2), (.42, .8, 14.28, .24), *on([(.45, 13.9, .17), (.62, 13.2, .17), (1.0, 12.4, .17), (1.5, 11.5, .13), (1.7, 10.9, .05)], .05)], SEAR), blend=.12),
            sub(el("nostril", (-1.0, top(F, -1.0, 12.4), 12.4), (.34, .4, .5), SEAR), blend=.1)]
    ex, ez = -.62, 11.0; ey = top(F, ex, ez)+.10; tilt = [6, 0, 10]
    eye = [sub(grp("socket", [cyl("ring", [0, 0, 0], .84, .5, RAY, round=.3)], at=R((ex, ey+.02, ez)), rotate=tilt), blend=.12),
           grp("eye", [cyl("white", [0, -.20, 0], .72, .46, EYE_W, round=.6), cyl("pupil", [.03, -.13, .03], .37, .40, BLACK, round=.4)], at=R((ex, ey-.02, ez)), rotate=tilt)]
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


# ================================================================ pork chops (lying flat, the rib along the back edge, its end out to +x)
def onto(F, pts, lift=0.0, dense=0):
    """(x, z, r) laid on the upper surface of F."""
    if dense:
        q = curve([(x, 0, z, 0) for x, z, r in pts], dense); w = np.interp(np.linspace(0, len(pts)-1, len(q)), range(len(pts)), [p[2] for p in pts]); pts = [(a[0], a[2], b) for a, b in zip(q, w)][::2]+[pts[-1]]
    out = [(x, top(F, x, z), z, r) for x, z, r in pts]
    return [(x, round(y+lift, 3), z, round(r, 3)) for x, y, z, r in out if y is not None]
def lens_wall(n, x, z, ln, w, turn, c, y=2, h=9):
    """An upright wall whose plan is a slender lens, ln long and w wide, turned about y: a grill mark."""
    q = (ln*ln/4+w*w/4)/w; return grp(n, [cyl("a", [q-w/2, y, 0], q, h, c), cyl("b", [w/2-q, y, 0], q, h, c, mode="intersect")], at=R((x, 0, z)), rotate=[0, turn, 0])
def disc_plan(circles, T, c, k): return [cyl(f"plan{i}", [x, T/2, z], r, T+5, c, blend=k if i else 0) for i, (x, z, r) in enumerate(circles)]

CHOP = ((-3.0, .5, 4.4), (-1.3, .5, 4.3), (.9, -.5, 3.3), (2.9, -1.55, 2.2), (4.9, -1.7, 1.3))
EYE_P = ((-3.0, .1, 3.35), (-1.9, .1, 3.4))
def chop_pork(raw):
    MEAT, EYE, FAT, BONE, BONE2 = ("#d3727a", "#e39598", "#f6e4d8", "#efe0c6", "#c98f7c") if raw else ("#9c5526", "#b0672f", "#d6a35c", "#e0c595", "#8f5a36")
    SEAR, T = "#6b3614", 2.7
    body = [grp("slab", [*disc_plan(CHOP, T, FAT, 1.6), sub(el("notch", (4.0, T/2, 2.5), (4.6, 12, 3.6), FAT), blend=1.2), sub(el("nick", (-5.4, T/2, 4.9), (1.5, 12, 2.6), FAT, rotate=[0, 50, 0]), blend=.7),
                         box("faces", [0, T/2, 0], [34, T, 34], FAT, mode="intersect", blend=.55 if raw else .8),
                         el("crown", (-1.2, 0, 0), (25, 2*(T+(.05 if raw else .45)), 19), FAT, mode="intersect", blend=.6)])]
    F = Field(body)
    inner = disc_plan([(x+.35, z-.62, r+.02) for x, z, r in CHOP]+[(6.2, -1.9, 2.0)], T, MEAT, 1.6)
    meat = body+[inlay("muscle", body, inner, MEAT, .05, 1.6), inlay("eye", body, disc_plan(EYE_P, T, EYE, 1.5), EYE, .09, 1.5)]
    # thin seams of fat between the eye and the muscles round it
    lines = [("seam_eye", ((-6.3, -1.0, .05), (-5.0, -2.75, .15), (-2.6, -3.35, .16), (-.2, -3.0, .19), (1.35, -1.5, .22), (1.75, .5, .19), (.9, 2.6, .14), (-.5, 3.9, .05))),
             ("seam_tail", ((1.6, -1.2, .16), (2.7, -1.5, .15), (3.8, -1.35, .10), (4.8, -1.5, .04)))]
    fat = [tube(n, onto(F, q), FAT) for n, q in lines]
    if raw: fat += [lens_wall(f"fleck{i}", x, z, ln, w, a, FAT) for i, (x, z, ln, w, a) in enumerate(((-4.6, -.9, .9, .13, 50), (-3.5, -1.6, .7, .11, 80), (-2.2, -1.2, 1.1, .15, 65), (-4.9, .8, .7, .11, 20), (-3.4, .4, 1.0, .14, 35), (-1.5, .3, .8, .12, 20), (-2.6, 1.7, 1.0, .14, 70), (-3.9, 2.0, .6, .10, 55), (-.6, 1.5, .7, .11, -20), (-.7, -1.4, .7, .11, 30)))]
    meat.append(inlay("fat_seams", body, fat, FAT, .16, 0))
    if not raw:
        marks = [lens_wall(f"mark{i}", x, .1+dz, ln, .50, 36, SEAR) for i, (x, dz, ln) in enumerate(((-4.9, -.3, 4.6), (-3.35, .1, 6.6), (-1.75, .1, 6.6), (-.2, .2, 4.8)))]
        meat.append(inlay("grill", body, marks, SEAR, .13, 0))
    # the rib: a flat bone bent along the back edge, let into the meat, level with its top
    path = [(-2.9, -2.75, .28), (-1.0, -3.4, .56), (1.6, -3.62, .74), (4.1, -3.15, .74), (6.2, -2.05, .72), (7.7, -.85, .84), (8.6, .1, .84)]
    e, d = V(7.75, 0, -.80), unit(V(1, 0, .95)); yaw = math.degrees(math.atan2(-d[2], d[0]))
    def rib(c, g=0): return [tube(f"rib{i}", [(x, y, z, r+g) for x, z, r in path], c, .3 if i else 0) for i, y in enumerate((.75, 1.35, 1.95))]
    top_ = T+(.10 if raw else .20)
    meat.append(grp("rib_slot", rib(FAT, .07), mode="sub", blend=.10))
    half = box("saw_cut", R(e+d*5+V(0, 1.5, 0)), [10, 12, 12], BONE, rotate=[0, yaw, 0], mode="sub", blend=.16)
    bone = [grp("rib", [*rib(BONE), box("faces", [0, .08+top_/2, 0], [40, top_-.12, 40], BONE, mode="intersect", blend=.30), half,
                        sub(tube("line", [(3.2, top_+.03, -3.35, .05), (5.4, top_+.03, -2.55, .15), (7.2, top_+.03, -1.3, .05)], BONE), blend=.3)]),
            grp("marrow", [S("cylinder", "face", [0, 1.35, 0], [1.5, .16, .72], BONE2, axis="x")], at=R(e), rotate=[0, yaw, 0])]
    return meat, bone

@piece
def pork_chop():
    meat, bone = chop_pork(False)
    about = "Mass: a browned pork chop, twin of the raw one: a round eye of loin drawn out along the bone. Cut: a slot for the rib, a notch under the tail, a nick in the rim. Inlaid flush: the eye, thin fat seams, tapered grill marks; a narrow fat rim on the outer edge only. Added: one flat curved rib let into the back edge, level with the top, its sawn end standing out."
    return about, tags("pork_chop"), shift([lay("Pork", meat, .42), lay("Bone", bone, .5)], (-.4, 0, -.3))
@piece
def raw_pork_chop():
    meat, bone = chop_pork(True)
    about = "Mass: a raw pork chop: a round pale eye of loin drawn out along the bone. Cut: a slot for the rib, a notch under the tail, a nick in the rim. Inlaid flush: the eye, thin fat seams and a few streaks; a narrow fat rim on the outer edge only. Added: one flat curved rib let into the back edge, level with the top, its sawn end standing out."
    return about, tags("raw_pork_chop"), shift([lay("Pork", meat, .42), lay("Bone", bone, .5)], (-.4, 0, -.3))


# ================================================================ raw meat
@piece
def raw_meat():
    RED, GRAIN, FAT = "#b3303f", "#c44c58", "#f0d9c8"
    def sheet(n, x, z, rr, t, a=0, tilt=0):
        """A curved upright sheet of fat: a thin shell of a big cylinder, so its line runs on over top, front and ends."""
        return grp(n, [cyl("o", [0, 0, -rr], rr+t/2, 40, FAT), cyl("i", [0, 0, -rr], rr-t/2, 41, FAT, mode="sub")], at=[x, 3, z], rotate=[tilt, a, 0])
    body = [box("block", [0, 3.0, 0], [13.6, 6.4, 9.4], RED, round=.45),
            el("belly", (-2.6, 4.0, .4), (9.4, 6.0, 8.6), RED, blend=1.2), el("round", (3.6, 3.6, -.9), (8.6, 5.8, 8.8), RED, blend=1.2),
            facet("cut_under", (0, .1, 0), (0, -1, 0), RED, .5), facet("cut_right", (5.9, 3, 0), (1, .24, .12), RED, .5), facet("cut_left", (-6.4, 3, 0), (-1, .03, -.16), RED, .5),
            facet("cut_front", (0, 3, 4.35), (-.06, .20, 1), RED, .5), facet("cut_slope", (4.6, 5.6, 2.6), (.55, 1, .62), RED, .9), facet("cut_corner", (-5.4, 3.2, 4.0), (-.9, .25, .9), RED, .8),
            facet("cut_back", (0, 3, -4.5), (.05, .30, -1), RED, .9)]
    def muscle(n, at, d, t, ro, shift, c=FAT):
        """The fat round one muscle: the shell of a long egg, a little thicker on one side."""
        return grp(n, [el("o", at, V(d)+t, c, rotate=ro), el("i", V(at)+V(shift), V(d)-t, c, rotate=ro, mode="sub")])
    seams = lambda t: [muscle("seam_front", (-.1, 1.6, 4.2), (17.5, 11.8, 8.6), t, [0, 9, 4], (.05, 0, .07)),
                       grp("seam_back", [sheet("s", -1.6, -1.6, 7.5, t*.9, 58, -10), el("outside", (-.1, 1.6, 4.2), (17.5, 11.8, 8.6), FAT, rotate=[0, 9, 4], mode="sub"), box("inside", [0, 3, 7.15], [40, 40, 20], FAT, mode="intersect", blend=.02)])]
    body.append(grp("valley", seams(.08), mode="sub", blend=.42))
    # fibres: long flat lenses that only just break the surface, along the muscle on top and front
    rng = random.Random(12); grain = []
    for i in range(20):
        a, b = i % 5, i//5
        x, z = -5.0+2.45*a+rng.uniform(-.6, .6), -2.6+1.75*b+rng.uniform(-.3, .3)
        grain.append(el(f"top{i}", (x, 5.6, z), (rng.uniform(2.2, 3.8), 5, .13), GRAIN, rotate=[0, 6+rng.uniform(-3, 3)+(8 if z > .9 else 0), 0]))
    for i in range(9):
        a, b = i % 3, i//3; grain.append(el(f"front{i}", (-3.2+3.5*a+rng.uniform(-.8, .8), 1.2+1.35*b+rng.uniform(-.2, .2), 4.2), (rng.uniform(2.2, 3.6), .13, 4), GRAIN, rotate=[0, 0, rng.uniform(-5, 5)]))
    for i in range(8):
        a, b = i % 4, i//4; grain.append(el(f"end{i}", (6.0 if i < 8 else -6, 1.6+2.0*b+rng.uniform(-.2, .2), -2.6+1.8*a+rng.uniform(-.3, .3)), (4, rng.uniform(.8, 1.3), .13), GRAIN, rotate=[rng.uniform(-25, 25), 0, 0]))
    cap = [box("rind", [0, 3, -8.0], [30, 20, 8.6], FAT, rotate=[-9, 3, 0]), el("swell_a", (-3.6, 5, -3.6), (6.4, 9, 1.9), FAT), el("swell_b", (3.0, 4, -3.7), (5.4, 9, 2.0), FAT)]
    meat = body+[inlay("grain", body, grain, GRAIN, .05, 0), inlay("fat_seams", body, seams(.26), FAT, .07, 0), inlay("fat_cap", body, cap, FAT, .16, 1.0)]
    about = "Mass: one thick chunk of raw meat, a soft-edged block with two slight swells. Cut: seven flat knife faces at odd angles, a shallow valley where the muscles meet. Inlaid flush: curved sheets of fat that divide three muscles and run on over top, front and ends, long fine fibre lines, a fat cap along the back."
    return about, tags("raw_meat"), [lay("Meat", meat, .42)]


# ================================================================ teddy bear (cm, sitting, facing +z)
def laid(F, pts, o, axis, r, lift=0.0, dense=0):
    """Points given as (u, v) on a plane before the shape, cast onto F along -axis ("x", "y", "z", "-z"); r a number or a list."""
    if dense: q = curve([(*p, 0, 0) for p in pts], dense); pts = [tuple(a[:2]) for a in q[::max(1, dense//4)]]+[tuple(q[-1][:2])]
    sg = -1 if axis[0] == "-" else 1; ax = axis[-1]; out = []
    rr = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(r)), r) if isinstance(r, (list, tuple)) else [r]*len(pts)
    for (u, v), q in zip(pts, rr):
        P0 = V(u, v, sg*o) if ax == "z" else V(sg*o, v, u) if ax == "x" else V(u, sg*o, v); d = {"x": V(-sg, 0, 0), "y": V(0, -sg, 0), "z": V(0, 0, -sg)}[ax]
        h, n = F.hit(P0, d); out.append((*(h+n*lift), q))
    return out

@piece
def teddy_bear():
    FUR, SEAM, FELT, THREAD, NOSE, EYE = "#b67f4c", "#8d5c33", "#e6cba4", "#9c6b3e", "#4b2c1f", "#1d1310"
    # torso: a pear that has settled a little, belly forward, shoulders narrow and sloping
    torso = [el("seat", (0, 5.6, -1.0), (16.6, 11.6, 14.6), FUR), el("belly", (0, 8.6, .4), (15.4, 13.4, 13.4), FUR, blend=2.5), el("chest", (0, 14.2, -.8), (12.4, 11.0, 10.8), FUR, blend=3.0),
             facet("sit", (0, .1, 0), (0, -1, 0), FUR, 1.6)]
    # legs: slack sausages lying out to the side, the feet turned up, their soles to the front
    foot_at, foot_ro = V(8.5, 4.95, 11.6), [-14, 17, -5]
    leg = [tube("leg", [(4.0, 4.2, 1.0, 3.7), (6.3, 3.9, 5.0, 3.85), (8.0, 3.7, 9.0, 3.45), (8.4, 3.9, 11.0, 3.2)], FUR),
           grp("foot", [el("sole", (0, .3, .4), (7.0, 9.4, 5.0), FUR), el("toes", (.1, 2.4, .5), (6.2, 5.0, 5.4), FUR, blend=1.0), facet("flat", (0, 0, 2.35), (0, 0, 1), FUR, 1.3)], at=R(foot_at), rotate=foot_ro, blend=1.2),
           facet("lie", (0, .1, 0), (0, -1, 0), FUR, 1.0)]
    # arms: sewn on at a sloping shoulder, hanging, the paws resting on the thighs
    paw_at, paw_ro = V(9.2, 7.5, 5.5), [38, 24, 12]
    arm = [tube("arm", [(5.3, 16.6, -.9, 2.3), (7.6, 14.0, -.3, 3.0), (9.3, 10.8, 1.6, 2.95), (9.4, 8.4, 4.3, 2.75), (9.0, 7.4, 6.2, 2.45)], FUR),
           el("paw", paw_at+V(0, 0, .3), (6.0, 5.6, 6.0), FUR, blend=1.0)]
    body = [*torso, grp("leg", leg, blend=.55, **m_), grp("arm", arm, blend=.5, **m_)]
    # head: broad, low in the cheeks, a soft brow; tipped a little forward and to one side
    H_at, H_ro = (.25, 23.7, .6), [7, 6, -4]
    head = [el("skull", (0, .7, -.2), (16.0, 13.6, 14.0), FUR), el("cheek", (2.9, -2.2, 1.4), (10.4, 9.2, 10.6), FUR, blend=2.6, **m_), el("brow", (0, 2.2, 2.0), (11.4, 7.6, 10.2), FUR, blend=2.2),
            tube("neck", [(0, -4.6, -.6, 5.0), (0, -8.6, -1.0, 4.8)], FUR, 1.4)]
    ear = [el("ear", (0, 0, 0), (7.4, 7.2, 3.3), FUR), el("root", (-1.4, -2.2, -.1), (5.0, 3.6, 3.4), FUR, blend=1.0), sub(el("cup", (.1, .15, 2.3), (5.2, 5.0, 3.6), FELT), blend=.7)]
    ears = grp("ear", ear, at=[6.35, 6.25, -.7], rotate=[-4, 20, -30], blend=.6, **m_)
    HF = Field(head)
    mz = [el("muzzle", (0, -2.7, 6.9), (8.2, 6.0, 5.8), FELT), el("chin", (0, -4.3, 6.2), (5.6, 3.6, 5.0), FELT, blend=1.2), el("bridge", (0, -.9, 6.7), (4.8, 3.6, 5.0), FELT, blend=1.2)]
    MF = Field(mz)
    # seams: a fine sunk line over the head from muzzle to nape, down the belly and the back, round the muzzle
    def groove(n, pts, c=SEAM, blend=.28, **k): return sub(tube(n, pts, c), blend=blend, **k)
    BF = Field(torso)
    yz = lambda F, x, angs, c, r, lift=0: [(*(lambda hn: hn[0]+hn[1]*lift)(F.hit(V(x, c[0]+22*math.sin(math.radians(a)), c[1]+22*math.cos(math.radians(a))), -V(0, math.sin(math.radians(a)), math.cos(math.radians(a))))), r) for a in angs]
    head += [groove("crown_seam", yz(HF, 0, (8, 28, 45, 65, 85, 105, 125, 145, 165, 185), (0, 0), .11, .02), blend=.5)]
    body += [groove("belly_seam", yz(BF, 0, (62, 48, 32, 16, 0, -16, -32), (8, 0), .11, .02), blend=.5), groove("back_seam", yz(BF, 0, (122, 135, 150, 165, 180, 195, 208), (8, 0), .11, .02), blend=.5)]
    # slack: shallow folds where the stuffing gives, at groin, armpit, elbow and under the belly
    WF = Field(body)
    def crease(n, at, d, size, ro, deep=.0):
        h, nn = WF.hit(V(at)+V(d)*25, -unit(V(d))); return sub(el(n, h-nn*deep, size, FUR, rotate=ro), blend=.55, **m_)
    body += [crease("elbow", (9.6, 10.4, 3.0), (-.1, .35, 1), (4.0, .75, 1.5), [30, 10, 12]), crease("elbow_low", (9.7, 9.0, 4.0), (.1, .8, 1), (3.0, .6, 1.2), [40, 10, 8]),
             crease("ankle", (8.0, 6.0, 8.6), (-.35, 1, 0), (4.4, 1.3, .8), [0, 12, 14]), crease("flank", (5, 8.4, -4.4), (1, 0, -.5), (1.4, 5.6, .9), [8, 25, 6])]
    body.append(el("tail", (0, 4.0, -8.6), (4.4, 4.2, 3.6), FUR, blend=.5))
    # stitches down the belly seam: short threads drawn across it
    st = []
    for i, a in enumerate(range(56, -33, -11)):
        p = [F_ for F_ in (yz(BF, x, (a,), (8, 0), .15, l)[0] for x, l in ((-.62, -.02), (0, .10), (.62, -.02)))]; st.append(tube(f"stitch{i}", p, THREAD))
    # felt: muzzle, pads on soles and paws with their stitched edge
    def pad(n, at, ro, w, h, z, k):
        a, b = w/2, h/2
        ticks = [tube(f"tick{i}", [((a-.75)*math.cos(t), (b-.75)*math.sin(t), z+.26, .13), ((a-.25)*math.cos(t), (b-.25)*math.sin(t), z+.30, .14), ((a+.15)*math.cos(t), (b+.15)*math.sin(t), z-.08, .13)], THREAD) for i, t in enumerate(np.linspace(0, 2*math.pi, k, endpoint=False))]
        return grp(n, [S("cylinder", "felt", [0, 0, z-.45], [w, 1.4, h], FELT, axis="z", round=.35), *ticks], at=R(at), rotate=list(ro), **m_)
    felt = [grp("head_felt", [grp("muzzle", mz)], at=list(H_at), rotate=H_ro), pad("sole_pad", foot_at, foot_ro, 5.2, 7.2, 2.5, 18), pad("paw_pad", paw_at+V(0, 0, .3), paw_ro, 3.7, 4.0, 2.88, 12)]
    # nose: a rounded triangle worked in close satin stitches; under it a stitched smile
    nose = [grp("nose", [el("base", (0, 0, 0), (3.3, 1.5, 1.3), NOSE), el("low", (0, -.65, .05), (1.7, 1.7, 1.2), NOSE, blend=.7),
                         *[sub(tube(f"satin{i}", [(x, .95, .3, .1), (x*.92, .1, .82, .1), (x*.55, -1.4, .3, .1)], "#38201a"), blend=.14) for i, x in enumerate((-1.2, -.8, -.4, 0, .4, .8, 1.2))]], at=[0, -1.15, 9.35], rotate=[-16, 0, 0]),
            tube("lip_line", laid(MF, [(0, -2.2), (0, -3.0), (0, -3.75)], 20, "z", .17, .05), NOSE),
            tube("smile", laid(MF, [(0, -3.75), (.75, -4.25), (1.6, -4.3), (2.35, -3.85), (2.75, -3.25)], 20, "z", [.17, .17, .16, .13], .05), NOSE, **m_)]
    felt[0]["children"] += nose
    eyes = []
    for sg in (1, -1):
        h, n = HF.hit(V(sg*3.55, 1.0, 20), V(0, 0, -1)); eyes.append(el(f"eye{sg}", h-n*.12, (1.75, 1.85, 1.5), EYE, rotate=[0, sg*14, 0]))
        head.append(sub(el(f"socket{sg}", h+n*.15, (2.0, 2.1, 1.3), FUR), blend=.7))
    head_g = grp("head", [*head, ears], at=list(H_at), rotate=H_ro, blend=.5)
    cloth = [grp("bear", [*body, head_g]), *st]
    t = tags("teddy_bear"); t["sockets"] = {"head": {"takes": "head", "at": [.004, .263, -.016], "size": .158}}
    about = "Mass: a pear-shaped stuffed body with a broad soft head. Added: slack legs lying out with the feet turned up, arms hanging with paws on the thighs, round cupped ears, muzzle and pads of felt with stitched edges, a satin-stitched nose and smile, button eyes, a stub tail. Cut: fine sunk seams over head, belly and back, shallow folds where the stuffing gives. Mirror: limbs and ears; the head is tipped a little."
    return about, t, shift([lay("Cloth", cloth, .95), lay("Felt_muzzle", felt, .9), lay("Plastic_eyes", [grp("eyes", eyes, at=list(H_at), rotate=H_ro)], .12)], (0, -.4, -2.5))


# ================================================================ scarecrow (cm, life size)
def tuft(n, p, d, ln, r0, spread, count, seed, c, c2, thick=1.05, droop=.0, flat=1.0, core=.55):
    """A sturdy bunch of straw out of `p` along `d`: a solid heart and tapering stalks that fan out, ends uneven."""
    rng = random.Random(seed); d = unit(V(d)); a = V(0, 1, 0) if abs(d[1]) < .8 else V(0, 0, 1); u = unit(np.cross(d, a)); w = np.cross(u, d); p = V(p)
    out = [tube("heart", [(*(p-d*3), r0*.8), (*(p+d*ln*.25), r0), (*(p+d*ln*core), r0*.62)], c2)]
    for i in range(count):
        k = i/count; ring_ = (.55, 1.0, .8)[i % 3]; t = 2*math.pi*(i*.618+rng.uniform(-.04, .04)); o = u*math.cos(t)+w*math.sin(t)*flat
        l = ln*rng.uniform(.78, 1.12)*(1.06 if ring_ < .6 else 1); q0 = p+o*r0*ring_*.72; q1 = q0+d*l*.5+o*spread*ring_*.42; q2 = q0+d*l*(.98-.12*ring_)+o*spread*ring_*1.15+V(0, -droop*rng.uniform(.6, 1.3), 0)
        out.append(tube(f"stalk{i}", [(*(q0-d*2), thick*.8), (*q1, thick), (*q2, thick*.45)], c if i % 3 else c2, .25))
    return grp(n, out)

@piece
def scarecrow():
    from redo10 import poly
    SHIRT, SHIRT2, TROU, TROU2, SACK, SACK2, DARK, RUST, MUST, BLUE = "#a24a3b", "#7f362b", "#52647d", "#3c4a5f", "#d3b588", "#a98a5c", "#2b211c", "#b5562f", "#d6a23e", "#5f7f94"
    STRAW, STRAW2, HAT, HAT2, WOOD, WOOD2, ROPE, BAND = "#dcb653", "#c29a3c", "#cfa24a", "#9d7730", "#8a6640", "#5e4429", "#c2a06a", "#4c5f48"
    # ---- the cross: a squared post, a round-edged bar let into it
    wood = [grp("post", [box("post", [0, 78, -2], [6.6, 156, 6.6], WOOD, round=.12), box("point", [0, 157, -2], [9, 8, 9], WOOD, mode="sub"),
                         *[sub(tube(f"shake{i}", [(x, y0, z, .1), (x+.3, (y0+y1)/2, z, .32), (x-.2, y1, z, .1)], WOOD2), blend=.2) for i, (x, z, y0, y1) in enumerate(((-1.2, 1.3, 3, 24), (1.4, 1.3, 14, 33), (-3.3, -2.6, 6, 30), (3.3, -1.4, 1, 17), (.6, -5.3, 4, 28)))],
                         sub(el("knot", (.4, 9, 1.5), (1.6, 2.6, .8), WOOD2), blend=.2)]),
            grp("bar", [cyl("bar", [0, 137, -2], 2.7, 150, WOOD, axis="x", round=.1), sub(tube("split", [(68, 137.4, .6, .1), (72, 137, .7, .3), (76, 136.8, .7, .3)], WOOD2), blend=.15, **m_)])]
    # ---- shirt: a stuffed sack of a trunk, sloping shoulders, sleeves that sag along the bar, gathered by a rope and flaring below it
    shirt = [el("chest", (0, 122, .5), (43, 44, 26), SHIRT), el("paunch", (1.0, 109, 2.5), (38, 28, 27), SHIRT, blend=6), tube("yoke", [(-19, 137, -1, 7.6), (0, 140.5, -1, 8.4), (19, 137, -1, 7.6)], SHIRT, 5),
             tube("waist", [(0, 102, .5, 13.2), (0, 97, .5, 13.0)], SHIRT, 4),
             grp("sleeve", [tube("sleeve", [(14, 135.5, -1, 9.0), (26, 134.2, -.8, 8.8), (38, 131.6, -.4, 9.4), (48, 131.8, -.6, 8.7), (55.5, 135.6, -1.6, 6.0), (59.0, 136.8, -2, 4.7)], SHIRT),
                            tube("frill", [(59.0, 136.8, -2, 4.6), (62.0, 136.9, -2, 5.9), (64.2, 137, -2, 7.2)], SHIRT, .8), box("cuff_cut", [73.6, 137, -2], [20, 30, 30], SHIRT, mode="sub", blend=.4)], blend=3.5, **m_)]
    skirt = [S("cylinder", "skirt", [0, 88.5, .5], [40, 17, 33], SHIRT, round=.1, cone=0), grp("flare", [el("bell", (0, 79, .5), (47, 42, 38), SHIRT), box("low", [0, 60, 0], [80, 41, 80], SHIRT, mode="sub")], mode="intersect", blend=1.5)]
    rng = random.Random(3); folds = []
    for i in range(15):
        a = 2*math.pi*(i+rng.uniform(-.22, .22))/15; r = rng.uniform(1.5, 2.3); lo = 80.2 if i % 2 else 81.5
        folds.append(tube(f"pleat{i}", [(12.8*math.sin(a), 97, .5+11.4*math.cos(a), .7), (17.0*math.sin(a), 90, .5+14.0*math.cos(a), r), (21.3*math.sin(a), lo+r, .5+17.6*math.cos(a), r*1.25)], SHIRT, 1.3))
    hem = grp("hem", [*skirt, *folds], blend=1.2)
    shirt.append(hem)
    SF = Field(shirt)
    def crease(n, q, ax, r, c, bl=1.6, F=None, **k): return sub(tube(n, laid(F or SF, q, 45, ax, [r*.25, r, r*.8, r*.2][:len(q)] if len(q) == 4 else [r*.25, r, r*.25], -.05), c), blend=bl, **k)
    # folds: drawn from the armpits, from the belt upward, bunched along the sleeves
    shirt += [crease("pit", [(18.5, 124), (15.5, 128.5), (11.5, 131)], "z", .75, SHIRT, **m_), crease("pit2", [(17.5, 118), (14.5, 123), (10.5, 125.5)], "z", .6, SHIRT, **m_), crease("pit_b", [(18.5, 124), (15, 129), (10, 131)], "-z", .75, SHIRT, **m_), crease("mid_b", [(17, 116), (13, 120), (8, 121)], "-z", .6, SHIRT, **m_)]
    shirt += [crease(f"up{i}", [(x, 100), (x*1.03+dx, 105), (x*1.06+dx*2, 109.5)], ax, r, SHIRT) for i, (x, dx, ax, r) in enumerate(((-9.5, .6, "z", .6), (-5.0, -.3, "z", .5), (6.4, .4, "z", .6), (10.6, -.7, "z", .5), (-8.4, .4, "-z", .6), (-2.0, .2, "-z", .5), (4.5, -.4, "-z", .6), (9.6, .4, "-z", .5)))]
    shirt += [crease(f"slv{i}", [(x-dx, 125.5), (x, 132), (x+dx, 138)], ax, r, SHIRT, **m_) for i, (x, dx, ax, r) in enumerate(((28, 1.8, "z", .6), (34, -1.4, "z", .7), (44.5, 2.2, "z", .75), (50.5, 1.2, "z", .6), (30, -1.6, "-z", .7), (40, 1.8, "-z", .7), (49, -1.4, "-z", .7)))]
    # front opening with its placket and buttons, collar laid open
    shirt += [sub(tube("opening", laid(SF, [(1.9, 135), (2.2, 126), (2.4, 114), (2.2, 103)], 45, "z", .25, .05), SHIRT2), blend=.35), sub(tube("placket", laid(SF, [(-2.6, 134), (-2.3, 126), (-2.1, 114), (-2.2, 103)], 45, "z", .12, .05), SHIRT2), blend=.25)]
    CL = []
    for i, y in enumerate((129, 120.5, 112)):
        h, n_ = SF.hit(V(-.1, y, 45), V(0, 0, -1)); M = basis(n_, (0, 1, 0)); CL.append(grp(f"button{i}", [cyl("disc", [0, .25, 0], 1.45, 1.0, MUST, round=.5), *[cyl(f"eye{j}", [sx*.45, .8, 0], .22, 1, DARK, mode="sub") for j, sx in enumerate((1, -1))]], at=R(h), rotate=euler(M)))
    collar = [grp("collar", [tube("fall", [(2.0, 146.0, 6.2, 1.2), (7.2, 146.2, 3.4, 1.5), (9.4, 146.0, -2.5, 1.6), (6.6, 146.4, -8.0, 1.6), (0, 146.8, -9.8, 1.6)], SHIRT, 0), grp("point", [box("leaf", [0, 0, 0], [8.4, 9.6, 1.5], SHIRT, round=.6), box("nip", [5.6, -3.0, 0], [8, 14, 4], SHIRT, rotate=[0, 0, -32], mode="sub", blend=.3)], at=[6.6, 141.6, 8.1], rotate=[-38, 22, 16], blend=.9)], **m_)]
    shirt += collar
    # ---- trousers
    trou = [el("seat", (0, 88, .2), (34, 26, 25), TROU), grp("leg", [tube("leg", [(7.0, 88, .3, 10.2), (9.4, 72, .8, 9.6), (10.6, 56, 1.4, 9.1), (10.4, 43, .6, 8.9), (10.0, 36.0, 0, 6.6), (10.0, 32.6, 0, 5.4)], TROU),
                                                                     tube("frill", [(10.0, 32.6, 0, 5.3), (10.0, 29.6, 0, 6.8), (10.0, 26.5, 0, 8.2)], TROU, .8), box("cuff_cut", [10, 17.6, 0], [30, 20, 30], TROU, mode="sub", blend=.4)], blend=2.0, **m_)]
    TF = Field(trou)
    trou += [crease("knee", [(4.2, 60), (9.5, 57.5), (15.5, 60.5)], "z", .7, TROU, F=TF, **m_), crease("knee_b", [(4.2, 61), (10, 58), (16.5, 62)], "-z", .8, TROU, F=TF, **m_), crease("knee_b2", [(5.2, 55), (10.5, 53), (16.0, 56)], "-z", .6, TROU, F=TF, **m_),
             crease("bag", [(4.5, 44.5), (10, 42.2), (16, 45)], "z", .75, TROU, F=TF, **m_), crease("bag_b", [(4.5, 45), (10, 43), (16, 46)], "-z", .7, TROU, F=TF, **m_), crease("thigh", [(3.6, 76.5), (8, 74.5), (13, 76)], "z", .6, TROU, F=TF, **m_),
             *[crease(f"gather{i}", [(10+x*1.25, 41), (10+x, 36), (10+x*.9, 33)], ax, .5, TROU, 1.0, F=TF, **m_) for i, (x, ax) in enumerate(((-3.2, "z"), (.2, "z"), (3.4, "z"), (-2.4, "-z"), (1.8, "-z")))],
             sub(tube("outseam", laid(TF, [(0, 78), (.8, 64), (1.0, 50), (.4, 41)], 45, "x", .14, .03), TROU2), blend=.4, **m_)]
    # ---- sack head: tied at the neck, a frill below the tie, tipped a little
    H_at, H_ro = (0, 164, 0), [1, 5, -5]
    head = [el("sack", (0, .5, .3), (24.5, 27, 24), SACK), el("jowl", (.4, -4.2, 1.0), (22.5, 17, 22), SACK, blend=5), tube("gather", [(0, -10, 0, 7.6), (0, -13.6, -.3, 5.5)], SACK, 3), tube("frill", [(0, -13.6, -.3, 5.4), (0, -16.4, -.2, 7.0), (0, -18.2, 0, 8.6)], SACK, 1.0),
            box("frill_cut", [0, -28.2, 0], [40, 20, 40], SACK, mode="sub", blend=.4), el("nose_swell", (0, -.6, 11.2), (5.6, 5.6, 4.6), SACK, blend=1.8)]
    HF = Field(head)
    for i in range(12):
        a = 2*math.pi*(i+.3*(-1)**i)/12; q = []
        for y, r in ((-5.4+1.6*(i % 3), .1), (-10.2, .5), (-13.4, .42), (-17.6, .5)):
            h, _ = HF.hit(V(0, y, 0)+V(math.sin(a), 0, math.cos(a))*40, -V(math.sin(a), 0, math.cos(a))); q.append((*h, r))
        head.append(sub(tube(f"pucker{i}", q, SACK), blend=1.0))
    head += [sub(tube("side_seam", laid(HF, [(-.4, 11.0), (-.8, 5), (-.6, -2), (-.2, -8)], 40, "x", .13, .03), SACK2), blend=.35, **m_)]
    def ticks(F, n, pts, ln, r, c, lift=.05, ax="z", start=0, lean=0):
        """Short stitches across a line of (u, v) places."""
        out = []
        for i, (u, v) in enumerate(pts):
            a = V(pts[min(i+1, len(pts)-1)])-V(pts[max(i-1, 0)]); a = unit(a); q = V(-a[1], a[0])*math.cos(lean)+a*math.sin(lean); P = V(u, v)
            out.append(tube(f"{n}{i}", laid(F, [tuple(P-q*ln/2), tuple(P), tuple(P+q*ln/2)], 40, ax, [r*.85, r, r*.85], [lift]*1 and lift), c))
        return out
    smile = [(-6.6, -3.6), (-4.9, -5.8), (-2.6, -7.2), (0, -7.7), (2.6, -7.2), (4.9, -5.8), (6.6, -3.6)]
    face = [tube("smile", laid(HF, smile, 40, "z", .32, .06), DARK), *ticks(HF, "smile_stitch", smile[1:-1]+[(-6.5, -3.7), (6.5, -3.7)], 2.1, .27, DARK, .22)]
    face[1:] = [f for f in face[1:] if f["name"] not in ("smile_stitch5", "smile_stitch6")]
    for sg in (1, -1):
        h, n_ = HF.hit(V(sg*4.7, 2.7, 40), V(0, 0, -1)); M = basis(n_, (0, 1, 0))
        face.append(grp(f"eye{sg}", [cyl("button", [0, .2, 0], 1.95, 1.3, DARK, round=.6), S("cylinder", "dish", [0, 1.0, 0], [2.7, .7, 2.7], DARK, mode="sub", blend=.15), *[cyl(f"hole{j}", [sx*.55, .5, 0], .27, 1.2, SACK, mode="sub") for j, sx in enumerate((1, -1))]], at=R(h), rotate=euler(M)))
        face += [tube(f"brow{sg}", laid(HF, [(sg*2.9, 5.9), (sg*4.7, 6.8), (sg*6.6, 6.0)], 40, "z", [.22, .32, .2], .05), DARK)]
    tri = poly("tri", [(-2.7, 1.9), (2.7, 1.6), (.2, -3.3)], 4, 30, RUST)
    nose = inlay("nose_patch", head[:6], [tri], RUST, .75, 0)
    # ---- patches: cloth laid on, sewn round with big stitches
    def patch(F, u, v, w, h, turn, ax):
        """(the upright prism that cuts it out, its stitches)."""
        t = math.radians(turn); rx = lambda a, b: (u+a*math.cos(t)-b*math.sin(t), v+a*math.sin(t)+b*math.cos(t)); st = []
        sg = -1 if ax[0] == "-" else 1
        for a0, b0, a1, b1 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            for f in (.24, .76):
                a, b = (a0+(a1-a0)*f)*w/2, (b0+(b1-b0)*f)*h/2; o = V(-(b1-b0), a1-a0)/2; o = V(o[0], o[1]); o = -o if o@V(a, b) < 0 else o
                q = [rx(a+o[0]*k, b+o[1]*k) for k in (-1.0, 0, .9)]; pts = laid(F, q, 45, ax, .3, .5)
                pts = [tuple(V(p[:3])-V(0, 0, sg*(0 if j < 2 else .5)))+(p[3],) for j, p in enumerate(pts)]; st.append(tube("st", pts, "#efe0bd"))
        return box("p", [u, v, sg*20], [w, h, 40], "#000000", rotate=[0, 0, turn], round=.02), st
    sbase = shirt[:5]                     # the plain masses are enough under a patch: the thicker cloth bridges the small folds
    PA = dict(rust=[patch(SF, 9.6, 115.5, 9, 10, 9, "z"), patch(SF, -36.5, 131.5, 9, 8.6, -12, "z"), patch(SF, 6.0, 122, 11, 10, -8, "-z")], blue=[patch(SF, -10.5, 124.5, 8.4, 8.6, -10, "z"), patch(SF, 33.0, 132, 8.4, 8.2, 11, "z"), patch(SF, -30, 132.5, 9, 8, 8, "-z")])
    PT = [patch(TF, -10.8, 58.5, 9.4, 10.4, 8, "z"), patch(TF, 9.8, 67, 8.6, 9.4, -11, "z"), patch(TF, -6, 84, 9.4, 9, 6, "-z")]
    shirt_all = [grp("shirt", [*shirt, *[inlay(f"patch_{k}", sbase, [q[0] for q in v], c, .45, 0) for (k, v), c in zip(PA.items(), (MUST, BLUE))]]), *CL, *[t for v in PA.values() for q in v for t in q[1]]]
    trou_all = [grp("trousers", [*trou, inlay("patches", trou[:2], [q[0] for q in PT], RUST, .45, 0)]), *[t for q in PT for t in q[1]]]
    cloth = [*shirt_all, *trou_all, grp("head", [grp("sack_head", [*head, nose]), *face], at=list(H_at), rotate=H_ro)]
    # ---- straw: hands, feet, collar, hair, a few stalks at the hem
    straw = [grp("hands", [tuft("hand", (63.5, 137, -2), (1, -.03, .03), 16, 4.8, 9.0, 19, 5, STRAW, STRAW2, 1.05, 1.0)], **m_), grp("feet", [tuft("foot", (10, 27.5, 0), (.04, -1, .10), 15.5, 5.6, 5.6, 19, 8, STRAW, STRAW2, 1.1)], **m_)]
    neck = []
    rn = random.Random(21)
    for i in range(22):
        a = 2*math.pi*(i+rn.uniform(-.35, .35))/22; o = V(math.sin(a), 0, math.cos(a)*.86); l = rn.uniform(.0, 1); tw = rn.uniform(-.22, .22); o2 = V(math.sin(a+tw), 0, math.cos(a+tw)*.9)
        p0 = V(0, 147.2, -.6)+o*5.2; p1 = V(0, 147.8-.6*l, -.6)+o*(9.6+1.2*l); q2 = V(0, 0, -.6)+o2*(13.2+4.6*l); h, n_ = SF.hit(V(q2[0], 185, q2[2]), V(0, -1, 0)); p2 = h+n_*(1.0+1.3*(i % 3))
        neck.append(tube(f"neck{i}", [(*p0, .8), (*p1, .95), (*p2, .42)], STRAW if i % 3 else STRAW2))
    neck.append(tube("neck_heart", [(0, 141, -.6, 7), (0, 146, -.6, 6.6)], STRAW2))
    hair = []
    for i, (az, l) in enumerate(((52, 9), (66, 11.5), (80, 10), (95, 12.5), (110, 10.5), (126, 12), (142, 10), (158, 11.5), (-50, 10.5), (-64, 9), (-78, 12), (-93, 10), (-108, 12), (-124, 10), (-141, 12), (-160, 10), (178, 12))):
        a = math.radians(az); o = V(math.sin(a), 0, math.cos(a)); q = []
        for y, r, lf in ((8.2, .9, .1), (8.2-l*.5, 1.0, .75), (8.2-l, .45, 1.7)):
            h, n_ = HF.hit(V(0, y, 0)+o*40, -o); q.append((*(h+n_*lf), r))
        hair.append(tube(f"hair{i}", q, STRAW if i % 2 else STRAW2, .2))
    straw += [*neck, grp("hair", hair, at=list(H_at), rotate=H_ro)]
    # ---- rope: belt with a knot and hanging ends, ties at wrists, ankles and neck; two strands that wind round each other
    def twist(n, path, r, turns, closed=True):
        """Two strands winding along a smooth path of (x, y, z)."""
        c_ = curve([(*p, 0) for p in path], 14)[:, :3]; m = max(9, int(turns*5)); idx = np.linspace(0, len(c_)-1, m); out = []
        for s_ in (0, math.pi):
            pts = []
            for k, f in enumerate(idx):
                p = np.array([np.interp(f, range(len(c_)), c_[:, j]) for j in range(3)]); f0, f1 = max(0, f-1), min(len(c_)-1, f+1); t = unit(np.array([np.interp(f1, range(len(c_)), c_[:, j])-np.interp(f0, range(len(c_)), c_[:, j]) for j in range(3)]))
                u = unit(np.cross(t, V(.13, 1, .07) if abs(t[1]) < .8 else V(1, .1, 0))); w = np.cross(t, u); a = s_+2*math.pi*turns*k/(m-1); pts.append((*(p+(u*math.cos(a)+w*math.sin(a))*r*.52), r*.72))
            out.append(tube(f"{n}_{'ab'[s_ > 0]}", pts, ROPE))
        return out
    belt = []
    for k in range(13):
        a = 2*math.pi*k/12; o = V(math.sin(a), 0, math.cos(a)); h, n_ = SF.hit(V(0, 97.6-.8*math.cos(a), .5)+o*45, -o); belt.append(h+n_*.55)
    rope = [*twist("belt", belt, 1.35, 13)]
    k0 = V(3.0, 97.0, belt[0][2]+1.1)
    rope += [el("knot", k0, (4.4, 3.8, 3.4), ROPE, rotate=[0, 0, 24]), *twist("end_a", [k0, k0+V(1.6, -4, 1.6), k0+V(2.2, -9, 3.0), k0+V(2.6, -14.5, 3.9)], 1.15, 3), *twist("end_b", [k0, k0+V(-1.2, -3.4, 1.5), k0+V(-2.2, -8, 2.8), k0+V(-2.0, -11.5, 3.5)], 1.15, 2.4),
             el("tassel_a", k0+V(2.6, -15.2, 4.0), (2.9, 3.4, 2.9), ROPE), el("tassel_b", k0+V(-2.0, -12.2, 3.6), (2.9, 3.4, 2.9), ROPE)]
    loop = lambda c, r, ax, n=8: [V(c)+(V(0, r*math.cos(t), r*math.sin(t)) if ax == "x" else V(r*math.sin(t), 0, r*math.cos(t))) for t in np.linspace(0, 2*math.pi, n+1)]
    rope += [grp("ties", [*twist("wrist", loop((59.1, 136.8, -2), 5.0, "x"), 1.0, 6), *twist("ankle", loop((10, 32.7, 0), 5.7, "y"), 1.05, 6), el("wrist_knot", (59.2, 135.0, 3.2), (2.4, 2.6, 2.2), ROPE), el("ankle_knot", (12.0, 32.5, 5.6), (2.6, 2.4, 2.2), ROPE)], **m_),
             grp("neck_tie", [*twist("neck", loop((0, -13.6, -.3), 5.9, "y"), 1.05, 6), el("neck_knot", (-2.2, -13.6, 5.6), (2.8, 2.6, 2.4), ROPE)], at=list(H_at), rotate=H_ro)]
    # ---- the hat: a floppy straw hat, crown dented, brim waved, its plaits as sunk rings; hollow, so it lifts off
    crown = [(24.4, -.2), (24.0, .9), (17.5, 2.2), (13.9, 3.2), (13.3, 5.4), (12.9, 9.0), (11.9, 13.0), (9.4, 15.8), (5.0, 17.0), (0, 17.2)]
    out_ = [lathe("shape", [0, 8.5, 0], [[r, round(y-8.5, 3)] for r, y in ((23.2, -1.0), *crown)], HAT),
            *[el(f"wave{i}", (22.5*math.sin(a), y, 22.5*math.cos(a)), (14, 4.2, 9.5), HAT, rotate=[0, math.degrees(a), 0], blend=2.2) for i, (a, y) in enumerate(((.35, -1.2), (2.2, 1.6), (3.9, -1.4), (5.3, 1.5)))]]
    under = [lathe("bore", [0, 4.6, 0], [[r, round(y-4.6, 3)] for r, y in ((13.6, -8), (12.6, -1.5), (12.1, 3), (11.7, 8), (10.4, 12), (7.4, 14.4), (0, 15.4))], HAT2, mode="sub"),
             sub(lathe("brim_under", [0, -2.6, 0], [[27, -3], [26.5, .6], [22.5, 1.5], [17, 2.6], [12, 3.6]], HAT2), blend=.4)]
    hat = [*out_, sub(el("dent", (0, 18.6, 1.0), (6.5, 5.4, 17), HAT), blend=2.0), sub(el("pinch", (11.6, 14.6, 5.5), (5, 8, 8), HAT), blend=2.0, **m_)]
    hat += [cyl(f"plait{i}", [0, 1.2, 0], r, 6.0, HAT2, mode="seam", blend=.32) for i, r in enumerate((16.2, 18.4, 20.6, 22.7))]
    hat += [box(f"coil{i}", [0, y+20, 0], [40, 40, 40], HAT2, mode="seam", blend=.30) for i, y in enumerate((8.6, 10.6, 12.6, 14.5))]
    hat += [grp("nick", [box("v", [24.6, 0, 0], [5.6, 9, 5.6], HAT, rotate=[0, 45, 0])], rotate=[0, a, 0], mode="sub", blend=.3) for a in (-38, 118)]
    hat += under
    fray = [tube(f"fray{i}", [(20*math.sin(a), .6, 20*math.cos(a), .7), (25*math.sin(a+.03), .0+dy, 25*math.cos(a+.03), .75), (28.4*math.sin(a+t), dy-.8, 28.4*math.cos(a+t), .4)], HAT) for i, (a, t, dy) in enumerate(((.78, .1, .2), (.9, .04, -.1), (2.9, .06, .3), (3.05, .14, .5), (4.6, -.05, -.2), (5.9, .08, .6)))]
    band = [grp("band", [lathe("o", [0, 5.2, 0], [[14.35, -2.0], [14.2, -1.5], [13.95, .6], [13.7, 2.0]], BAND), lathe("i", [0, 5.2, 0], [[13.0, -3], [12.8, 0], [12.6, 3]], BAND, mode="sub"), sub(tube("fold", [(-10, 5.8, 10.6, .1), (0, 5.2, 14.4, .3), (10, 5.6, 10.6, .1)], BAND), blend=.5)]),
            el("band_knot", (12.6, 5.0, 6.8), (3.0, 3.6, 3.6), BAND, rotate=[0, 60, 0], blend=.3), tube("tail_a", [(12.8, 4.8, 7.0, .9), (15.4, 3.9, 9.6, 1.25), (17.6, 2.9, 12.6, 1.0)], BAND), tube("tail_b", [(13.0, 4.8, 6.4, .9), (17.0, 3.9, 7.4, 1.25), (20.6, 2.6, 8.6, 1.0)], BAND)]
    HM = rot(H_ro); hat_at = V(H_at)+HM@V(0, 7.6, -.6); hat_ro = euler(HM@rot([-15, 0, 4])); put_ = lambda k: [grp("on_head", k, at=R(hat_at), rotate=hat_ro, size=.88)]
    t = tags("scarecrow"); L_ = t["layers"]; L_.update({"Rope": {"material": "rope"}, "Straw_hat": {"material": "straw"}, "Cloth_hat": {"material": "cloth"}})
    t["parts"] = {"hat": {"layers": ["Straw_hat", "Cloth_hat"], "joint": "loose"}}
    t["sockets"] = {"head": {"takes": "head", "at": [0, 1.665, 0], "size": .24}}
    about = "Mass: clothes stuffed with straw hung on a squared post with a crossbar. Added: bulging shirt with sagging sleeves, pleated skirt below a twisted rope belt, baggy trousers tied at the ankles, a sack head tied at the neck with button eyes, triangle nose and stitched smile, sturdy straw at wrists, ankles, collar and under the hat, sewn-on patches. Cut: folds from armpits, belt and knees, placket, seams. The straw hat with its band is hollow and lifts off. Mirror: limbs."
    return about, t, [lay("Wood", wood, .85), lay("Cloth", cloth, .9), lay("Straw", straw, .85), lay("Rope", rope, .9), lay("Straw_hat", put_([grp("hat", [*hat]), *fray]), .85), lay("Cloth_hat", put_(band), .9)]


if __name__ == "__main__":
    for name in sys.argv[1:] or list(OUT):
        about, tg, layers = OUT[name]()
        path = ROOT / DIR.get(name, "food/props/food") / name / "candidates" / (CAND.get(name, "c03")+".json")
        path.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float), encoding="utf-8")
        print(name, path.stem, path.stat().st_size//1024, "KB")
