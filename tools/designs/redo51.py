"""REDO 51, insects at true size: bee, wasp, ant, cockroach; moth, dragonfly, grasshopper, mosquito.
Usage: python tools/designs/redo51.py [name ...]   (writes the candidate; no name: all)
Every insect is drawn about 3 units long and shrunk as a whole. Shared: `limb` (thigh, shin, ringed foot, two claws), `rings` (an abdomen of overlapping plates along a curve), `wing` (outline of arcs, raised veins)."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lathe, L
from people import basis, spl, unit, V, save, T, bigger, put, rod
from he01 import rot, euler, R, curve
import beasts as B
from he04 import inflate
from animal_kit import patches
from redo07 import flat
from redo30 import head_spot, facing, line
from redo45 import arc_edge
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
SHIFT = {"bee": (0, .12), "wasp": (0, -.08), "ant": (0, 0), "cockroach": (0, 0), "moth": (0, -.14), "dragonfly": (0, -.03), "grasshopper": (0, -.205), "mosquito": (0, -.045)}   # (x, z) in drawing units, from the measured bounds


def out(d, about, aka, layers, mats, size, floor=(), setting="garden", cand="c02"):
    """layers: [(name, shapes, roughness)]; centred, drawn at 1/size of life; the layers in `floor` are cut flat at y 0."""
    Ls = [(n, [grp(n, k), box("ground", [0, -3, 0], [16, 6, 16], "#8a8078", mode="sub")] if n in floor else k, r) for n, k, r in layers if k]
    Ls = B.finish([L(n, k, r) for n, k, r in Ls]); s = SHIFT[d]
    for l in Ls: g = l["shapes"][0]; g["at"] = R(V(*g["at"])+V(s[0], 0, s[1]))
    save(AN+d, cand, about, T(d, aka, mats, setting=[setting]), [{**l, "shapes": [grp(l["name"], l["shapes"], size=size)]} for l in Ls])
def mix(a, b, t): return V(a)*(1-t)+V(b)*t
def limb(n, a, b, c, d, r, cols, beads=4, bow=.05, thick=1.2, shin=.70, claw=None, foot=.60, toe=1.0, stand=True):
    """Leg: a in the body, b knee, c ankle, d toe tip. cols: thigh, shin, foot. foot: thickness of the foot in r."""
    a, b, c, d = map(V, (a, b, c, d)); up = V(0, bow, 0); q = shin
    k = [spl(n+"_thigh", [(*a, r*.85), (*(mix(a, b, .38)+up), r*thick), (*(mix(a, b, .80)+up*.5), r*.82), (*b, r*.74)], cols[0]),
         spl(n+"_shin", [(*b, r*q*.92), (*mix(b, c, .30), r*q*.86), (*mix(b, c, .78), r*q*1.12), (*c, r*q*.95)], cols[1], r*.10)]
    l = np.linalg.norm(d-c); w = r*foot; pr = []
    for i in range(beads): y = -l/2+l*i/beads; f = 1-.14*i/beads; pr += [[w*.80*f, y+.0005], [w*1.12*f, y+l/beads*.72]]
    k.append(put(n+"_foot", basis(d-c, (0, 1, .01)), (c+d)/2, [lathe("beads", [0, 0, 0], [R(p) for p in [*pr, [w*.7, l/2]]], cols[2])], blend=r*.08))
    if not stand: return k
    h = unit((d-c)*V(1, 0, 1)); s = V(h[2], 0, -h[0]); cl = claw or cols[2]
    k += [spl(f"{n}_claw{i}", [(*(d-h*w*.5), w*.80), (*(d+h*w*1.3*toe+s*g*w*.9), w*.66), (*(d+h*w*2.6*toe+s*g*w*1.7+V(0, w*.62-d[1]-.01, 0)), w*.50)], cl, w*.2) for i, g in enumerate((1, -1))]
    return k
def flipped(p): return [V(q)*V(-1, 1, 1) for q in p]
def legs(rows_, r, cols, **k):
    """rows_: per pair (points of the left leg, (dx, dz) of the right one's foot, factor of thickness, extra keywords)."""
    o = []
    for i, (p, (dx, dz), f, *e) in enumerate(rows_):
        e = {**k, **(e[0] if e else {})}; w = V(dx, 0, dz); q = flipped(p); q = [q[0], q[1]+w*.35, q[2]+w*.8, q[3]+w]
        o += limb(f"legL{i}", *p, r*f, cols, **e)+limb(f"legR{i}", *q, r*f, cols, **e)
    return o
class Tube:
    """A curve with radii: at(s) -> point, direction, radius; s 0..1 along its length."""
    def __init__(t, pts): t.c = curve(pts, 16); d = np.linalg.norm(np.diff(t.c[:, :3], axis=0), axis=1); t.s = np.r_[0, np.cumsum(d)]; t.l = t.s[-1]; t.s /= t.l
    def __call__(t, s): return V(*[np.interp(s, t.s, t.c[:, i]) for i in range(3)])
    def r(t, s): return float(np.interp(s, t.s, t.c[:, 3]))
def ring_(n, tb, s0, s1, c, lip=.05, grow=0, m=6, lap=.030):
    """One plate of the abdomen from s0 to s1: narrow in front, where the plate before covers it, its hind edge a small lip. -> matrix, middle, length, profile group"""
    a, b = tb(max(0, s0-lap)), tb(s1); d = unit(b-a); l = np.linalg.norm(b-a); M = basis(d, (0, 1, 0)); o = (a+b)/2; pr = []
    for i in range(m):
        u = i/(m-1); s = max(0, s0-lap)*(1-u)+s1*u; pr.append([tb.r(s)*(1+lip*(u-.35))+grow, -l/2+l*u])
    pr.append([max(.003, pr[-1][0]-tb.r(s1)*lip*1.1-.012), l/2+.012]); return M, o, l, lathe(n, [0, 0, 0], [R(p) for p in pr], c)
def rings(n, tb, cut, cols, lip=.05, **k):
    o = []
    for i, (s0, s1) in enumerate(zip(cut, cut[1:])): M, p, l, x = ring_("plate", tb, s0, s1, cols[i % len(cols)], lip, **k); o.append(put(f"{n}{i}", M, p, [x]))
    return o
def sheet(n, edges, inside, t, c, frame_, tip=.12, soft_=.02, insets=None, extra=()):
    """Thin plate bounded by arcs; its outer edge (the second) comes last and is blended wide, so that only the tip is rounded and the narrow root stays."""
    x0, x1, z0, z1 = frame_; k = [box("plate", R([(x0+x1)/2, 0, (z0+z1)/2]), [x1-x0, 2.4, z1-z0], c)]; ins = insets or [0]*len(edges)
    for i in [0, *range(2, len(edges)), 1]:
        a, b, sg = edges[i]; o, r_ = arc_edge(a, b, sg, inside); k.append(cyl(f"edge{i}", R([o[0], 0, o[1]]), r_-ins[i] if sg > 0 else r_+ins[i], 6, c, mode="intersect" if sg > 0 else "sub", blend=tip if i == 1 else soft_))
    return grp(n, [*k, *extra, box("slab", [0, 0, 0], [12, t, 12], c, mode="intersect", blend=.015)])
def wing(n, edges, inside, t, c, veins, vc, frame_, at, u, nn, soft_=.20, vr=.040, mirror=True, more=()):
    """Drawn flat with its root at 0, tip along +x, front edge at +z. veins: point lists, raised ribs on both faces; u: direction of the wing, nn: its upper side. -> plate and veins in one group"""
    u = unit(u); nn = V(nn); nn = unit(nn-u*(nn@u)); M = np.column_stack([u, nn, np.cross(u, nn)])
    k = [sheet("sheet", edges, inside, t, c, frame_, soft_)]
    for i, v in enumerate(veins):
        w = vr*(1.25 if i == 0 else 1); q = curve([(x, 0, z, 0) for x, z in v], 3)[:, [0, 2]]; q = q[::2] if len(q) > 5 else q
        k += [box(f"vein{i}_{j}", R([(a[0]+b[0])/2, 0, (a[1]+b[1])/2]), R([w*(1-.06*j), t+.030-.0015*i, math.dist(a, b)+w*.7]), vc, round=.35, rotate=[0, round(math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])), 2), 0]) for j, (a, b) in enumerate(zip(q, q[1:]))]
    return put(n, M, at, [*k, *more], **(m_ if mirror else {}))
def bug_eye(F, at, az, el, size, c="#1d1412", sink=.30, light=.055, turn=0):
    """Large domed eye lying on the side of the head, with a glint towards the front. size: (deep along the head, high, thick)"""
    P, N = F.hits([look(at, az, el)(0, 0)]); p, q = P[0], N[0]; M = basis(unit(V(0, 1, 0)-q*q[1]), q)@rot((0, 0, turn)); o = p-q*size[2]*(sink)
    g = unit(q*.8+V(-.1, .62, .55)); h = (M.T@g)/(V(size[0], size[1], size[2])/2); e = o+g/np.linalg.norm(h)
    return [ball("eye", R(o), list(size), c, rotate=euler(M), **m_), ball("glint", R(e-g*light*.10), [light]*3, "#f8f5ec", **m_)]
def tufts(n, F, v, rows_, g, cols, skip=None, swing=9, blend=.30, tip=.45):
    """Soft pointed tufts in rings: rows_ (t, how many, half width, length in t). They lie like roof tiles towards falling t."""
    o = []
    for j, (t0, m, q, ln) in enumerate(rows_):
        for i in range(m):
            a = 360*(i+.5*(j % 2))/m; l = ln*float(g.uniform(.82, 1.18)); da = float(g.uniform(-swing, swing)); w = q*float(g.uniform(.88, 1.12))
            if skip and skip(t0, a): continue
            o.append(B.lay(f"{n}{j}_{i}", F, v, [(min(.99, max(.01, t0-l*x)), a+da*x) for x in (0, .3, .65, 1)], [w*.62, w, w*.74, w*.26], [-.8*w, -.45*w, -.10*w, tip*w], cols[(i+j) % len(cols)], w*blend))
    return o


# ================================================================ bee (1 unit = 8 mm)
def bee():
    Y, Y2, AM, K, K2, WG, VN = "#f2bd45", "#dfa232", "#eda23a", "#5a463a", "#6f5444", "#dde6e8", "#a98f66"
    tho = [ball("thorax", [0, .82, .30], [.84, .80, .88], Y, rotate=[-6, 0, 0]), ball("shoulder", [0, .90, .16], [.66, .62, .60], Y, blend=.10)]
    F = B.Hide(tho); v = wrap([(0, .80, -.18), (0, .82, .30), (0, .80, .78)]); g = np.random.default_rng(3)
    skip = lambda t, a: 146 < a < 214
    fur = tufts("fur", F, v, [(.97, 10, .115, .30), (.80, 13, .125, .31), (.60, 14, .130, .31), (.40, 13, .125, .31)], g, (Y, Y2), skip, tip=.95, blend=.22)
    ab = Tube([(0, .80, -.02, .22), (0, .80, -.22, .37), (0, .76, -.52, .455), (0, .67, -.86, .405), (0, .55, -1.16, .255), (0, .47, -1.36, .090), (0, .45, -1.42, .025)])
    cut = [0, .20, .30, .43, .53, .655, .745, .85, 1]; pl = rings("ring", ab, cut, [AM, K], .06)
    at, ro = (0, .72, .90), (14, 0, 0)
    hd = [ball("crown", [0, .06, 0], [.70, .54, .44], K), ball("snout", [0, -.17, .06], [.44, .46, .36], K, blend=.12)]; hF = B.Hide(hd); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    eyes = bug_eye(hF, (.18, .03, 0), 66, 6, (.32, .46, .22), sink=.22, light=.075, turn=8)
    face = [ball("face", [0, -.075, .150], [.42, .42, .22], Y), B.lay("brow_tuft", hF, front, [(-.10, .10), (0, .14), (.10, .10)], [.05, .08, .05], 0, Y2, .03), B.lay("top_tuft0", hF, over, [(0, .06), (0, .0), (0, -.10)], [.07, .10, .05], [-.03, .01, .06], Y, .03), B.lay("top_tuft1", hF, over, [(.12, .05), (.15, -.01), (.18, -.09)], [.06, .085, .04], [-.03, 0, .05], Y2, .03, **m_)]
    FF = B.Hide(face[:1]); smile = [B.groove("smile", FF, front, [(-.11, -.095), (-.058, -.143), (0, -.158), (.058, -.143), (.11, -.095)], [.013, .017, .018, .017, .013], K, .024)]
    jaw = [spl("jaw", [(.13, -.27, .15, .060), (.12, -.37, .21, .052), (.045, -.425, .235, .036)], K2, .01, **m_), spl("tongue", [(0, -.32, .13, .052), (0, -.44, .16, .042), (0, -.53, .13, .036)], K2, .01)]
    feel = [spl("scape", [(.075, .12, .19, .042), (.100, .27, .27, .040), (.140, .41, .30, .046)], K2, .01, **m_), spl("whip", [(.140, .41, .30, .044), (.19, .43, .44, .048), (.26, .37, .62, .050), (.31, .26, .74, .044)], K2, .004, **m_)]
    lg = legs([([(.22, .56, .60), (.47, .56, .84), (.60, .24, .98), (.68, .045, 1.24)], (.02, -.07), .90), ([(.26, .54, .32), (.66, .60, .30), (.84, .25, .22), (.99, .045, .00)], (.03, .10), .95),
               ([(.24, .56, .06), (.62, .68, -.24), (.78, .27, -.52), (.90, .045, -.84)], (-.01, .08), 1.05, dict(shin=1.15, foot=.62))], .092, (K2, K, K2))
    pol = []
    for sg, dz in ((1, 0), (-1, .06)): p = V(sg*.755, .455, -.405+dz); d = V(sg*.16, -.41, -.28); pol += [B.muscle(f"pollen{sg}", p-d*.26+V(sg*.045, 0, 0), p+d*.24+V(sg*.045, 0, 0), .21, .25, "#ffd84f", 0, long=1.40), *[ball(f"lump{sg}{i}", R(p+d*a+V(sg*x, .0, z)), [s, s*1.1, s], "#ffd84f", blend=.035) for i, (a, x, z, s) in enumerate(((-.26, .10, .03, .19), (-.02, .12, -.05, .20), (.02, .10, .08, .17), (.22, .09, .0, .16)))]]
    FE = [((0, .08), (1.42, .13), .10), ((1.42, .13), (1.16, -.38), .035), ((1.16, -.38), (0, -.09), .12)]
    HE = [((0, .07), (.96, .06), .06), ((.96, .06), (.70, -.30), .028), ((.70, -.30), (0, -.08), .10)]
    fv = [[(0, .02), (.45, .11), (.95, .165), (1.22, .15)], [(0, -.01), (.40, .00), (.78, .03), (1.08, .02)], [(.40, .00), (.62, -.14), (.96, -.27)], [(.66, .13), (.78, .03), (.90, -.10), (1.18, -.17)], [(.22, -.02), (.50, -.16), (.80, -.32)]]
    hv = [[(0, .02), (.40, .06), (.82, .07)], [(.12, .00), (.42, -.08), (.76, -.10)], [(.30, -.04), (.50, -.20)]]
    ws = [wing("fore_wing", FE, (.7, -.05), .066, WG, fv, VN, (-.02, 1.7, -.7, .5), (.25, 1.10, .22), (.66, .46, -.62), (-.25, 1, .35)), wing("hind_wing", HE, (.5, -.05), .066, WG, hv, VN, (-.02, 1.3, -.6, .4), (.27, 1.02, .02), (.70, .16, -.70), (-.15, 1, .1))]
    out("bee", "Honey bee standing on six legs, its four wings half spread. True size, 2 cm, drawn in units of 8 mm inside a shrunk group. Mass: round thorax, a drooping abdomen turned as eight overlapping rings along a curve, amber and dark in turn, a heart-shaped head. Added: a collar and back of soft pointed tufts laid like roof tiles, big dark eyes, elbowed feelers, jaws, jointed legs with ringed feet and claws, yellow pollen on the broad hind shins, thin wings with raised veins. Cut: a small smile. Mirror: head and wings; the legs differ in their stance.",
        ["bumblebee"], [("Felt_yellow", [grp("Coat", [*tho, *fur]), *pl[0::2], *pol, H("Face", [*face, *smile])], .9), ("Felt_black", [*pl[1::2], H("Head", [*hd, *jaw, *feel]), *lg], .85), ("Silk_wings", ws, .35), ("Obsidian_eyes", [H("Eyes", eyes)], .08)],
        {"Felt_yellow": {"material": "felt", "hollow": True}, "Felt_black": {"material": "felt", "hollow": True}, "Silk_wings": "silk", "Obsidian_eyes": "obsidian"}, .0076, ("Felt_black",))
    head_spot(AN+"bee", "c02", V(at)+rot(ro)@V(0, .24, -.02), .68, .0076)


# ================================================================ wasp (1 unit = 8.5 mm)
def wasp():
    Y, Y2, K, K2, WG, VN, OR = "#f6cb35", "#eab52c", "#4a4240", "#5d524e", "#e4cf9f", "#b07f3c", "#e39a36"
    tho = [ball("chest", [0, .88, .36], [.66, .66, .74], K), ball("rear", [0, .86, .08], [.50, .54, .46], K, blend=.10), ball("neck", [0, .88, .72], [.34, .34, .30], K, blend=.06)]
    F = B.Hide(tho); v = wrap([(0, .86, -.20), (0, .88, .36), (0, .88, .76)])
    seams = [B.groove("collar_line", F, v, [(.76, a) for a in range(-150, 151, 30)], .020, K2, .022), B.groove("shield_line", F, v, [(.40, a) for a in range(-110, 111, 22)], .020, K2, .022), line("back_line", F, over, [(.13, .56), (.12, .36), (.14, .20)], .014, K2, .014, 6, **m_)]
    marks = [B.mark("collar", F, v, [(.80, 22), (.79, 50), (.73, 80), (.68, 104)], [.02, .050, .060, .03], Y, .022, **m_), B.spot("shield", F, over, (.115, .135), (.15, .11), Y, .024, **m_), B.spot("shield_low", F, back, (.10, .93), (.13, .09), Y, .024, **m_), B.spot("flank", F, side(1), (.30, .84), (.15, .12), Y, .024, **m_), B.spot("flank_low", F, side(1), (.06, .78), (.12, .13), Y, .024, **m_), B.spot("tile", F, side(1), (.36, 1.045), (.13, .09), OR, .035, **m_)]
    waist = [spl("waist", [(0, .85, -.06, .15), (0, .86, -.22, .070), (0, .87, -.36, .064), (0, .87, -.48, .10)], K, .03)]
    ab = Tube([(0, .87, -.44, .09), (0, .88, -.52, .26), (0, .87, -.72, .375), (0, .82, -1.04, .385), (0, .74, -1.36, .275), (0, .66, -1.62, .130), (0, .63, -1.74, .045)])
    cut = [0, .20, .40, .59, .76, .90, 1]; yel, blk = [], []
    for i, (s0, s1) in enumerate(zip(cut, cut[1:])):
        M, p, l, x = ring_("plate", ab, s0, s1, Y, .045); yel.append(put(f"plate{i}", M, p, [x])); r_ = ab.r((s0+s1)/2); e = -l/2+l*(.42, .36, .34, .34, .36, .30)[i]
        tooth = lambda a, q, s: grp(f"tooth{a}", [box("t", [0, 0, .5], [q, q*s, 1], K, rotate=[0, 0, 45])], at=[0, e, 0], rotate=[0, a, 0])
        q = r_*(.62, .60, .60, .62, .6, .5)[i]; k = [box("band", [0, e-1, 0], [2, 2, 2], K), tooth(0, q, 1), tooth(68, q*.52, 1), tooth(-68, q*.52, 1), tooth(125, q*.42, 1), tooth(-125, q*.42, 1)]
        if 0 < i < 4: k += [grp(f"dot{a}", [ball("d", [0, 0, .5], [r_*.24, r_*.24, 1.2], K)], at=[0, e+l*.20, 0], rotate=[0, a, 0]) for a in (36, -36)]
        M, p, l, x = ring_("skin", ab, s0, s1, K, .045, .012); x["mode"] = "intersect"; blk.append(put(f"band{i}", M, p, [grp("teeth", k), x]))
    sting = [spl("sting", [(0, .645, -1.70, .050), (0, .615, -1.83, .043), (0, .575, -1.93, .036)], "#7a5a3a")]
    at, ro = (0, .88, .98), (10, 9, 0); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    hd = [ball("crown", [0, .06, 0], [.76, .56, .40], K), ball("muzzle", [0, -.18, .05], [.46, .44, .34], K, blend=.12)]; hF = B.Hide(hd)
    eyes = bug_eye(hF, (.20, .04, 0), 62, 6, (.27, .47, .20), sink=.22, light=.075, turn=14)
    mask = [patches("mask", hd, [box("shield", [0, -.15, .22], [.34, .34, .50], Y, round=.45), box("top", [0, .0, .22], [.20, .20, .50], Y, round=.4), ball("horn", [.10, .135, .22], [.13, .10, .30], Y, **m_), ball("cheek", [.29, -.17, .06], [.12, .30, .36], Y, **m_)], Y, .022)]
    mF = B.Hide(bigger(hd, .022)); mask.append(B.groove("smile", mF, front, [(-.11, -.170), (-.055, -.212), (0, -.225), (.055, -.212), (.11, -.170)], [.011, .014, .015, .014, .011], K, .022))
    jaw = [spl("jaw", [(.17, -.32, .12, .070), (.15, -.42, .19, .060), (.045, -.46, .22, .040)], Y2, .01, **m_)]
    feel = [spl("scape", [(.09, .10, .18, .046), (.12, .24, .26, .044), (.16, .39, .30, .050)], Y2, .01, **m_), spl("whip", [(.16, .39, .30, .046), (.24, .47, .48, .050), (.36, .47, .72, .054), (.47, .36, .94, .056), (.53, .22, 1.06, .046)], K2, .004, **m_)]
    rw = [([(.18, .64, .62), (.48, .70, .86), (.62, .32, 1.02), (.72, .05, 1.30)], (.04, -.09), .88), ([(.24, .62, .34), (.74, .78, .34), (.96, .34, .22), (1.12, .05, -.06)], (-.02, .12), .94), ([(.20, .64, .04), (.70, .90, -.30), (.94, .38, -.70), (1.08, .05, -1.10)], (.02, .10), 1.05)]
    lg = legs(rw, .090, (Y, Y2, OR), claw="#8a5a30"); hips = []
    for i, (p, w, f) in enumerate(rw):
        for sg in (1, -1): a, b = V(p[0])*V(sg, 1, 1), V(p[1])*V(sg, 1, 1)+(V(w[0], 0, w[1])*.35 if sg < 0 else 0); hips.append(spl(f"hip{i}{sg}", [(*a, .125*f), (*(mix(a, b, .30)+V(0, .04, 0)), .128*f), (*(mix(a, b, .52)+V(0, .045, 0)), .110*f)], K, .0))
    FE = [((0, .08), (1.72, .02), .10), ((1.72, .02), (1.50, -.26), .010), ((1.50, -.26), (0, -.09), .11)]; HE = [((0, .07), (1.16, .02), .06), ((1.16, .02), (.92, -.22), .012), ((.92, -.22), (0, -.08), .09)]
    fv = [[(0, .02), (.5, .085), (1.1, .115), (1.5, .085)], [(0, -.01), (.5, -.01), (1.0, .02), (1.56, -.03)], [(.50, -.01), (.80, -.13), (1.36, -.22)], [(.95, .11), (1.08, .02), (1.30, -.10), (1.54, -.13)]]; hv = [[(0, .02), (.5, .045), (.98, .03)], [(.18, -.01), (.55, -.09), (.92, -.12)]]
    ws = [wing("fore_wing", FE, (.8, -.05), .078, WG, fv, VN, (-.02, 2.0, -.6, .4), (.26, 1.13, .34), (.23, .05, -1), (.55, 1, 0)), wing("hind_wing", HE, (.6, -.05), .078, WG, hv, VN, (-.02, 1.5, -.5, .4), (.31, 1.01, .16), (.34, -.05, -1), (.95, 1, 0))]
    out("wasp", "Yellow jacket standing alert, its narrow wings folded back along both sides. True size, 3 cm, drawn in units of 8.5 mm inside a shrunk group. Mass: black thorax in three swellings, a thread of a waist, a smooth pointed abdomen of six overlapping plates turned along a curve, wide head. Added: yellow plates under black bands, each band the same plate a little larger, clipped by a slab with teeth and two dots; yellow mask with a smile, collar and shield spots, kidney eyes, long feelers, black hips on yellow legs, a small sting, amber wings with raised veins. Cut: seams of the thorax. Mirror: head, wings; the legs differ in their stance.",
        ["hornet", "yellow jacket"], [("Meat", inflate(tho[:2], -.07, "#a8443c"), .6), ("Shell", [grp("Thorax", [*tho, *waist, *seams]), *marks, *yel, *blk, *sting, *hips, *lg, H("Head", [*hd, *jaw, *feel]), H("Mask", mask)], .35), ("Skin_wings", ws, .3), ("Eyes", [H("Eyes", eyes)], .08)],
        {"Meat": "meat", "Shell": {"material": "shell", "hollow": True}, "Skin_wings": "skin", "Eyes": "obsidian"}, .0078, ("Shell",))
    head_spot(AN+"wasp", "c02", V(at)+rot(ro)@V(0, .23, -.01), .72, .0078, facing(ro))


# ================================================================ ant (1 unit = 4.5 mm)
def ant():
    C, C2, D, HN = "#7d615a", "#946650", "#4d3a38", "#b08360"
    al = [spl("trunk", [(0, .80, .56, .17), (0, .86, .34, .27), (0, .83, .10, .235)], C), spl("hind_trunk", [(0, .78, .08, .20), (0, .77, -.10, .205), (0, .68, -.28, .13)], C, .03)]
    F = B.Hide(al); v = wrap([(0, .80, .56), (0, .86, .34), (0, .80, .0), (0, .70, -.26)])
    lines = [B.groove("collar", F, v, [(.22, a) for a in range(-120, 121, 24)], .020, D, .022), B.groove("saddle", F, v, [(.55, a) for a in range(-130, 131, 26)], .024, D, .028)]
    node = [spl("stalk", [(0, .68, -.26, .085), (0, .66, -.42, .075), (0, .70, -.60, .085)], C2, .03), ball("node", [0, .77, -.42], [.25, .36, .15], C2, rotate=[-10, 0, 0], blend=.05)]
    ga = Tube([(0, .70, -.54, .07), (0, .76, -.62, .27), (0, .82, -.86, .405), (0, .81, -1.12, .410), (0, .76, -1.36, .335), (0, .70, -1.54, .205), (0, .67, -1.62, .100), (0, .66, -1.65, .030)])
    pl = rings("plate", ga, [0, .40, .60, .77, .90, 1], [C, shade(C, 1.07)], .055, lap=.075, m=9)
    at, ro = (0, .84, .98), (16, 12, 0); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    hd = [ball("brow", [0, .02, .10], [.80, .56, .70], C), ball("lobe", [.20, .06, -.16], [.46, .50, .46], C, blend=.10, **m_), ball("snout", [0, -.10, .34], [.56, .40, .36], C, blend=.10)]; hF = B.Hide(hd)
    eyes = bug_eye(hF, (.16, .06, .16), 48, 16, (.24, .30, .16), sink=.18, light=.080, turn=8)
    cutl = [line("crown_line", hF, over, [(0, -.26), (0, -.08), (0, .10)], .018, D, .020, 6), B.groove("smile", hF, front, [(-.17, -.085), (-.09, -.145), (0, -.165), (.09, -.145), (.17, -.085)], [.016, .021, .023, .021, .016], D, .028)]
    jaw = [spl("jaw", [(.215, -.215, .40, .085), (.255, -.245, .57, .080), (.200, -.26, .71, .066), (.060, -.265, .785, .044)], HN, .02, **m_), *[spl(f"tooth{i}", [(x, -.26, z, .050), (x-.075, -.265, z-.030, .040)], HN, .008, **m_) for i, (x, z) in enumerate(((.205, .60), (.150, .69)))], ball("lip", [0, -.270, .40], [.24, .12, .16], C2, blend=.02)]
    feel = [ball("socket", [.140, .09, .425], [.15, .15, .13], C2, **m_), spl("scape", [(.140, .09, .43, .050), (.19, .33, .56, .050), (.27, .56, .60, .058)], C2, .01, **m_), spl("whip", [(.27, .56, .60, .050), (.35, .58, .78, .054), (.43, .47, .98, .062), (.46, .31, 1.10, .062)], C2, .004, **m_)]
    lg = legs([([(.15, .66, .44), (.52, .92, .72), (.76, .36, .98), (.92, .05, 1.28)], (.02, -.10), .95), ([(.17, .64, .18), (.70, 1.00, .18), (1.02, .38, .10), (1.24, .05, -.10)], (.0, .13), 1.0), ([(.15, .62, -.08), (.62, 1.06, -.42), (.98, .44, -.84), (1.18, .05, -1.22)], (.02, .11), 1.08)], .082, (C2, C2, HN), shin=.76, foot=.66)
    coxa = [ball(f"hip{i}", [.165, .64, z], [.20, .28, .22], C, rotate=[0, 0, 24], blend=.0, **m_) for i, z in enumerate((.44, .18, -.08))]
    out("ant", "Friendly ant in mid stride, its big head turned a little. True size, 1.5 cm, drawn in units of 4.5 mm inside a shrunk group. Mass: three clear parts: heart-shaped head, arched trunk in two swellings, egg-shaped abdomen of five overlapping plates turned along a curve; between them a thin stalk with its upright scale. Added: toothed jaws, eyes with a glint, elbowed feelers in round sockets, six legs with high knees, ringed feet and claws. Cut: smile, line over the crown, seams of the trunk. Mirror: head; the legs differ in their stance.",
        ["ants"], [("Felt", [grp("Trunk", [*al, *node, *lines]), *coxa, *pl, *lg, H("Head", [*hd, *cutl, *feel, *jaw])], .8), ("Eyes", [H("Eyes", eyes)], .08)],
        {"Felt": {"material": "felt", "hollow": True}, "Eyes": "obsidian"}, .0045, ("Felt",))
    j_spot("ant", V(at)+rot(ro)@V(0, .255, .02), .78, .0045, facing(ro), 0)
def j_spot(d, p, w, size, front_, layer):
    """head_spot of redo30 reads the centring from the second layer; the same for all layers here."""
    head_spot(AN+d, "c02", p, w, size, front_)


# ================================================================ cockroach (1 unit = 2.2 cm)
def cockroach():
    C, C2, D, PL, LG, SP = "#b05f31", "#c4763c", "#6d351f", "#e0a862", "#b8693a", "#8a4a2a"
    bd = Tube([(0, .27, .62, .20), (0, .27, .40, .30), (0, .27, -.3, .30), (0, .27, -1.0, .22), (0, .27, -1.30, .06)])
    belly = [grp("belly", [ball("mass", [0, .25, -.32], [.96, .30, 1.92], C2), *[B.groove(f"joint{i}", B.Hide([ball("mass", [0, .25, -.32], [.96, .30, 1.92], C2)]), wrap([(0, .25, .5), (0, .25, -1.2)]), [(t, a) for a in range(80, 281, 25)], .018, D, .02) for i, t in enumerate((.30, .42, .54, .66, .78, .89))]])]
    # wing covers: one low dome cut along two slanting lines, the left half over the right one
    dome = lambda n, g, c: ball(n, [0, .315, -.46], [1.06+2*g, .42+2*g, 2.16+2*g], c)
    half = lambda n, g, c, sg, x0: grp(n, [dome("dome", g, c), box("rim", [0, 1.27, 0], [4, 2, 6], c, mode="intersect"), box("middle", [sg*2+x0, 0, -.4], [4, 4, 6], c, mode="intersect", rotate=[0, -sg*2.4, 0], blend=.02), box("front_edge", [0, 0, -2.62], [4, 4, 6], c, mode="intersect")])
    left, right = half("left", .026, C2, 1, -.035), half("right", 0, C, -1, .09)
    vf = lambda sg: [[(sg*.10, .30), (sg*.16, -.10), (sg*.18, -.62), (sg*.12, -1.16)], [(sg*.20, .30), (sg*.31, -.06), (sg*.36, -.52), (sg*.31, -1.02)], [(sg*.31, .24), (sg*.42, -.04), (sg*.465, -.42)], [(sg*.17, -.24), (sg*.255, -.62), (sg*.23, -1.18)]]
    covers = [left, right]
    for sg, g_, who in ((1, .026, left), (-1, 0, right)): FC = B.Hide([dome("d", g_, C)]); who["children"] += [line(f"vein{i}", FC, over, p, .011, shade(C, .72), .011, 9) for i, p in enumerate(vf(sg))]
    shield = [ball("shield", [0, .335, .74], [1.02, .34, .74], PL, rotate=[5, 0, 0])]; sF = B.Hide(shield)
    blot = [patches("blot", shield, [ball("b", [.165, .52, .76], [.36, .5, .42], D, rotate=[0, 18, 0], **m_), ball("mid", [0, .52, .60], [.30, .5, .16], D), ball("nose", [0, .52, .98], [.13, .5, .22], D)], D, .014, blend=.04)]; rim = [B.groove("rim", sF, over, [(.43*math.sin(math.radians(a)), .735+.29*math.cos(math.radians(a))) for a in range(-150, 151, 25)], .016, LG, .016)]
    at, ro = (0, .285, 1.00), (24, 0, 0); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    hd = [ball("skull", [0, 0, 0], [.48, .40, .34], LG), ball("mouth", [0, -.14, .04], [.28, .22, .24], C2, blend=.05)]; hF = B.Hide(hd); eyes = bug_eye(hF, (.14, .04, .02), 48, 14, (.17, .24, .14), sink=.20, light=.055, turn=18)
    jaw = [spl("palp", [(.09, -.20, .10, .042), (.17, -.15, .22, .038), (.21, -.09, .30, .038)], PL, .01, **m_), B.groove("smile", hF, front, [(-.09, -.10), (0, -.135), (.09, -.10)], [.012, .016, .012], D, .02)]
    feel = [spl("feelerL", [(.075, .36, 1.06, .058), (.125, .52, 1.16, .048), (.31, .63, 1.42, .044), (.66, .62, 1.52, .042), (.96, .58, 1.20, .040), (1.04, .54, .66, .039), (.98, .49, .12, .038), (.86, .42, -.34, .037)], LG), spl("feelerR", [(-.075, .36, 1.06, .058), (-.135, .52, 1.15, .048), (-.36, .64, 1.36, .044), (-.74, .63, 1.38, .042), (-1.02, .59, 1.02, .040), (-1.06, .55, .50, .039), (-.97, .49, .04, .038), (-.86, .42, -.36, .037)], LG)]
    rw = [([(.20, .20, .74), (.60, .30, .92), (.80, .20, 1.14), (.93, .045, 1.40)], (.03, -.08), .92), ([(.26, .20, .30), (.80, .35, .28), (1.12, .20, .06), (1.30, .045, -.20)], (-.03, .08), 1.0), ([(.24, .20, -.06), (.80, .37, -.42), (1.08, .22, -.98), (1.20, .045, -1.40)], (.0, .10), 1.12)]
    lg = legs(rw, .092, (LG, C2, LG), thick=1.18, shin=.74, foot=.56, claw=SP); spine = []
    for i, (p, w, f) in enumerate(rw):
        for sg in (1, -1):
            q = [V(x)*V(sg, 1, 1)+(V(w[0], 0, w[1])*k if sg < 0 else 0) for x, k in zip(p, (0, .35, .8, 1))]; d = unit(q[2]-q[1]); s = unit(np.cross(d, V(0, 1, 0)))
            for j, t in enumerate((.22, .42, .62, .82)): g = 1 if j % 2 else -1; o = q[1]*(1-t)+q[2]*t; e = unit(d*.75+s*g*.8+V(0, .25, 0)); spine.append(spl(f"spine{i}{sg}{j}", [(*(o+e*.03), .042), (*(o+e*.17), .024)], SP))
    tail = [spl("cercus", [(.15, .24, -1.10, .050), (.27, .27, -1.34, .056), (.35, .32, -1.54, .036)], LG, **m_)]
    out("cockroach", "Cockroach standing flat on six spread legs. True size, 7.5 cm with its feelers, drawn in units of 2.2 cm inside a shrunk group. Mass: a flat oval belly; a low broad dome over it cut along two slanting lines into the wing covers, the left one lying over the right one with the line down the middle. Added: a wide pale shield with a dark mask-shaped blot, small tucked head with palps, spiny shins, ringed feet, two tail prongs; long feelers that swing out and back and rest on the middle legs. Cut: veins of the covers, joints of the belly, rim of the shield. Mirror: head; legs and feelers differ from side to side.",
        ["roach", "bug"], [("Meat", [ball("flesh", [0, .25, -.30], [.78, .18, 1.6], "#a8443c")], .6), ("Shell", [*belly, *covers, grp("Shield", [*shield, *rim]), *blot, H("Head", [*hd, *jaw]), *feel, *lg, *spine, *tail], .22), ("Eyes", [H("Eyes", eyes)], .08)],
        {"Meat": "meat", "Shell": {"material": "shell", "hollow": True}, "Eyes": "obsidian"}, .0235, ("Shell",), "home")
    head_spot(AN+"cockroach", "c02", V(at)+rot(ro)@V(0, .15, -.03), .42, .0235)


# ================================================================ moth (1 unit = 2.7 cm)
def comb(n, pts, m, ln, r, c, across, c2=None, u0=.16, **k):
    """Feather-like feeler: a curved shaft with stout teeth on both sides, longest in the middle, that lean to its tip."""
    q = curve([(*p, r) for p in pts], 12)[:, :3]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s /= s[-1]; at = lambda t: V(*[np.interp(t, s, q[:, i]) for i in range(3)])
    o = [spl(n+"_shaft", [(*p, r*(1.15-.35*i/(len(pts)-1))) for i, p in enumerate(pts)], c, **k)]
    for i in range(m):
        t = u0+(.95-u0)*i/(m-1); p = at(t); d = unit(at(min(1, t+.04))-at(max(0, t-.04))); a = V(across); a = unit(a-d*(a@d)); l = ln*(.42+.58*math.sin(math.pi*min(1, .22+.78*i/(m-1))))
        o += [spl(f"{n}_tooth{i}{g}", [(*p, r*.86), (*(p+a*g*l*.62+d*l*.36), r*.80), (*(p+a*g*l+d*l*.72), r*.62)], c2 or c, r*.2, **k) for g in (1, -1)]
    return o
def lobes(n, edge, inside, d, m, r, t, c, k0=0):
    """Discs along an edge, side by side: a scalloped border."""
    a, b, sg = edge; o, r_ = arc_edge(a, b, sg, inside); q = [math.atan2(*(V(*p)-o)[::-1]) for p in (a, b)]; dq = (q[1]-q[0]+math.pi) % (2*math.pi)-math.pi; r1 = r_-d if sg > 0 else r_+d
    return [cyl(f"{n}{i}", R([o[0]+r1*math.cos(q[0]+dq*x), 0, o[1]+r1*math.sin(q[0]+dq*x)]), r, t, c, round=.12) for i, x in enumerate((np.arange(m)+.5)/m)]
def band(n, edges, inside, t, c, frame_, d0, d1, side_=.03):
    """Raised stripe that follows the outer edge, from d0 to d1 inside it."""
    a, b, sg = edges[1]; o, r_ = arc_edge(a, b, sg, inside); ins = [side_, d0]+[side_]*(len(edges)-2)
    return sheet(n, edges, inside, t, c, frame_, .02, .02, ins, [cyl("inner", R([o[0], 0, o[1]]), r_-d1 if sg > 0 else r_+d1, 6, c, mode="sub" if sg > 0 else "intersect")])
def eye_spot(n, x, z, r, t, cols):
    """Eye spot of a moth: a dark ring, an amber one, a dark middle with a pale fleck, each a step higher."""
    return [cyl(f"{n}{i}", [x+dx, 0, z+dz], r*q, t+.022+.018*i, c, round=.06) for i, (q, dx, dz, c) in enumerate(zip((1, .76, .44, .17), (0, 0, 0, r*.14), (0, 0, 0, r*.14), cols))]
def moth():
    CR, CR2, TAN, TAN2, DK, PALE, PALE2, AMB, WD, WD2 = "#f3e6cb", "#e6d2ab", "#c79f6e", "#a97f50", "#6b4a34", "#eddcba", "#d6bd92", "#e8953f", "#8a6a4c", "#6a4e37"
    tho = [ball("thorax", [0, .70, .16], [.60, .56, .72], CR), ball("nape", [0, .72, .44], [.42, .40, .36], CR, blend=.08)]
    abp = [(0, .70, -.06, .22), (0, .69, -.34, .245), (0, .66, -.66, .205), (0, .62, -.94, .115), (0, .60, -1.06, .040)]; ab = [spl("abdomen", abp, CR2, .06)]
    F, FA = B.Hide(tho), B.Hide(ab); v = wrap([(0, .69, -.24), (0, .70, .16), (0, .72, .58)]); va = wrap([p[:3] for p in abp]); vb = lambda t, a: va(1-t, a); g = np.random.default_rng(8)
    skip = lambda t, a: 128 < a < 232
    fur = tufts("fur", F, v, [(.97, 9, .100, .30), (.76, 11, .108, .32), (.52, 11, .110, .34)], g, (CR, CR2), skip, tip=.70, blend=.24)
    fur += tufts("belt", FA, vb, [(.92, 9, .085, .22), (.76, 10, .085, .22), (.60, 10, .080, .22), (.44, 9, .072, .22), (.28, 7, .062, .22)], g, (CR, shade(TAN, 1.08), CR2), skip, swing=6, tip=.55, blend=.22)
    at, ro = (0, .72, .66), (10, 8, 0); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    hd = [ball("head", [0, 0, 0], [.42, .38, .32], CR), ball("muzzle", [0, -.08, .10], [.24, .20, .18], CR2, blend=.05)]; hF = B.Hide(hd); eyes = bug_eye(hF, (.13, .01, .03), 52, 8, (.18, .23, .14), sink=.20, light=.055)
    hair = [B.lay(f"fringe{i}", hF, over, [(x, .08), (x*1.2, -.01), (x*1.4, -.12)], [.05, .07, .03], [-.03, .005, .05], (CR, CR2)[i % 2], .02) for i, x in enumerate((0, .10, -.10))]
    smile = [B.groove("smile", hF, front, [(-.055, -.085), (0, -.115), (.055, -.085)], [.010, .014, .010], DK, .018)]
    feel = [grp("feeler", comb("comb", [(0, 0, 0), (.02, .20, .20), (.12, .40, .34), (.27, .56, .40)], 7, .165, .036, TAN2, (1, -.35, .2), TAN), at=[.075, .10, .10], **m_)]
    t = .074
    FE = [((0, .13), (1.42, .86), .15), ((1.42, .86), (1.16, -.24), .035), ((1.16, -.24), (0, -.17), .05)]; FI, FB = (.7, .2), (-.02, 1.7, -.7, 1.2)
    HE = [((0, .12), (1.02, -.08), .09), ((1.02, -.08), (.40, -1.06), .21), ((.40, -1.06), (0, -.14), .10)]; HI, HB = (.5, -.4), (-.02, 1.4, -1.5, .4)
    rib = lambda v_, w, c, t_: [box(f"rib{i}", R([(a[0]+b[0])/2, 0, (a[1]+b[1])/2]), R([w, t_, math.dist(a, b)]), c, round=.4, rotate=[0, round(math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])), 2), 0]) for i, (a, b) in enumerate(v_)]
    fore = [*lobes("scallop", FE[1], FI, .045, 8, .083, t, TAN2), sheet("sheet", FE, FI, t, TAN, FB, .05, .02, [0, .055, 0]), band("pale_band", FE, FI, t+.026, CR2, FB, .11, .20), band("dark_band", FE, FI, t+.030, DK, FB, .235, .275), sheet("front_edge", FE, FI, t+.034, TAN2, FB, .02, .02, [.0, .10, 0], [cyl("inner", R([*(lambda o: (o[0][0], 0, o[0][1]))(arc_edge(*FE[0], FI))]), arc_edge(*FE[0], FI)[1]-.060, 6, TAN2, mode="sub")]),
            *rib([((.08, .02), (1.02, .22)), ((.10, -.04), (.98, -.02)), ((.10, .10), (.60, .38)), ((.92, .47), (1.12, .52))], .030, shade(TAN, .86), t+.020), *eye_spot("eye", .76, .39, .165, t, (DK, AMB, "#3a2620", CR))]
    hind = [*lobes("scallop", HE[1], HI, .045, 9, .084, t, TAN2), sheet("sheet", HE, HI, t, PALE, HB, .05, .02, [0, .055, 0]), band("tan_band", HE, HI, t+.026, TAN, HB, .10, .20), band("dark_band", HE, HI, t+.030, DK, HB, .235, .272),
            *rib([((.08, -.02), (.74, -.16)), ((.05, -.10), (.28, -.74)), ((.10, -.10), (.34, -.30))], .030, PALE2, t+.020), *eye_spot("eye", .47, -.44, .150, t, (DK, AMB, "#3a2620", CR))]
    ws = []
    for n, k, p, u, nn in (("fore_wing", fore, (.13, .80, .22), (1, .13, .0), (-.13, 1, .06)), ("hind_wing", hind, (.13, .70, .00), (1, .08, .0), (-.08, 1, .03))): u = unit(u); nn = V(nn); nn = unit(nn-u*(nn@u)); ws.append(put(n, np.column_stack([u, nn, np.cross(u, nn)]), p, k, **m_))
    lg = [spl(f"leg{i}", [(.16, .54, z, .062), (.30, .50, z+dz*.5, .058), (.285, .34, z+dz, .050), (.19, .27, z+dz*1.5, .046)], CR2, .02, **m_) for i, (z, dz) in enumerate(((.40, .16), (.18, .02), (-.04, -.16)))]
    # a piece of branch under it
    bp = [(-.10, .235, 1.02, .200), (-.03, .245, .55, .235), (.02, .235, .0, .225), (.03, .240, -.55, .245), (.10, .235, -1.10, .215)]
    br = [spl("branch", [(-.13, .235, 1.25, .195), *bp, (.13, .235, -1.32, .21)], WD), spl("stub", [(.05, .26, -.50, .135), (.32, .33, -.70, .105), (.56, .40, -.86, .095)], WD, .06), ball("knot", [-.17, .30, -.28], [.20, .24, .30], WD, blend=.06)]
    BF = B.Hide(br[:1]); bv = wrap([p[:3] for p in bp]); bark = [B.groove(f"bark{i}", BF, bv, [(t0, a), (t0+l*.35, a+9), (t0+l*.7, a-5), (t0+l, a+4)], [.012, .020, .018, .010], WD2, .022) for i, (t0, l, a) in enumerate(((.02, .30, 62), (.40, .34, 74), (.70, .28, 52), (.05, .36, 112), (.52, .40, 118), (.03, .34, -64), (.44, .30, -78), (.72, .26, -50), (.12, .40, -112), (.58, .36, -120), (.02, .16, 14), (.80, .19, -8)))]
    cuts_ = [box("end0", [-.12, .3, 1.56], [1.4, 1.4, 1.0], "#c9a578", mode="sub", rotate=[0, 9, 0]), box("end1", [.12, .3, -1.62], [1.4, 1.4, 1.0], "#c9a578", mode="sub", rotate=[6, 5, 0]), box("stub_end", R(V(.56, .40, -.86)+unit(V(.62, .2, -.6))*.19), [.4, .4, .4], "#c9a578", mode="sub", rotate=euler(basis((0, 1, .2), (.62, .2, -.6))))]
    out("moth", "Moth with its wings spread, sitting on a piece of branch, the head a little turned. True size, 8 cm from tip to tip, drawn in units of 2.7 cm inside a shrunk group. Mass: each wing a sheet bounded by three arcs with a border of round scallops; thick thorax and abdomen under soft tufts laid in belts. Added: raised bands that follow the outer edge, a dark front edge, ribs, eye spots of four stepped rings; feather-like feelers as stout combs, big dark eyes, short furry legs. Branch: one thick bent stem with a stub and a knot. Cut: bark furrows, sawn ends, a small smile. Mirror: wings, feelers, legs.",
        ["night butterfly", "moths"], [("Meat", inflate(ab, -.09, "#a8443c"), .6), ("Fur", [grp("Body", [*tho, *ab, *fur, H("Head", [*hd, *hair, *smile], blend=.05)]), *lg, H("Feelers", feel)], .9), ("Fur_wings", ws, .85), ("Eyes", [H("Eyes", eyes)], .08), ("Wood", [grp("Branch", [*br, *bark, *cuts_])], .85)],
        {"Meat": "meat", "Fur": {"material": "fur", "hollow": True}, "Fur_wings": "fur", "Eyes": "obsidian", "Wood": "wood"}, .0265, ("Wood",))
    head_spot(AN+"moth", "c02", V(at)+rot(ro)@V(0, .13, -.01), .40, .0265, facing(ro))


# ================================================================ dragonfly (1 unit = 3.1 cm)
def dragonfly():
    BL, BL2, K, GR, YG, WG, VN, ST, STM, CAT, LF = "#4f9fe0", "#6fb7ee", "#3b4450", "#62b06a", "#b9d35c", "#dbe8ea", "#7f98a6", "#9c988e", "#8fae58", "#96633c", "#7ea24c"
    tho = [ball("chest", [0, 1.82, .26], [.48, .54, .70], BL, rotate=[-12, 0, 0]), ball("hump", [0, 1.94, .12], [.38, .36, .46], BL, blend=.08), ball("neck", [0, 1.84, .60], [.24, .24, .24], K, blend=.04)]; F = B.Hide(tho); s1 = side(1)
    stripes = [B.mark(f"stripe{i}", F, s1, p, w, c, .020, **m_) for i, (p, w, c) in enumerate((([(.48, 1.98), (.40, 1.84), (.36, 1.66)], [.03, .062, .035], YG), ([(.24, 2.04), (.18, 1.86), (.16, 1.64)], [.03, .070, .035], YG), ([(.37, 2.03), (.285, 1.85), (.255, 1.64)], [.018, .030, .018], K), ([(.10, 2.02), (.055, 1.86), (.05, 1.70)], [.018, .030, .018], K)))]
    stripes += [B.mark("back", F, over, [(.075, .44), (.085, .30), (.07, .16)], [.02, .042, .02], YG, .020, **m_)]
    tl = Tube([(0, 1.86, -.02, .155), (0, 1.88, -.14, .150), (0, 1.905, -.34, .096), (0, 1.93, -.62, .085), (0, 1.95, -1.0, .088), (0, 1.955, -1.38, .098), (0, 1.94, -1.66, .100), (0, 1.93, -1.80, .070)])
    cut = [0]; n = 9
    for i in range(n): e = (i+1)/n; cut += [e-.030, e]
    tail = rings("ring", tl, cut, [BL, K], .06, m=5, lap=.012); tail = [x if i % 4 else x for i, x in enumerate(tail)]
    tail += [spl("clasper", [(.035, 1.935, -1.78, .042), (.060, 1.94, -1.90, .042), (.050, 1.935, -2.01, .036)], K, **m_)]
    at, ro = (0, 1.86, .84), (4, 14, 0); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    hd = [ball("skull", [0, -.02, -.02], [.40, .36, .30], K), ball("brow", [0, .0, .13], [.23, .20, .22], YG, blend=.02), ball("lip", [0, -.135, .10], [.26, .17, .22], shade(YG, 1.08), blend=.01)]; hF = B.Hide(hd)
    smile = [B.groove("smile", hF, front, [(-.075, -.105), (0, -.140), (.075, -.105)], [.011, .015, .011], K, .02)]; feel = [spl("feeler", [(.035, .10, .20, .036), (.040, .21, .27, .035), (.075, .31, .30, .033)], K, **m_)]
    eyes = [ball("eye", [.150, .060, .020], [.410, .42, .43], "#3f9d78", rotate=[0, 0, -10], **m_), ball("shine", [.215, .040, .125], [.265, .30, .235], "#2b5f5a", rotate=[0, 24, -10], **m_), ball("glint", [.235, .120, .215], [.052]*3, "#f8f5ec", **m_)]
    t = .078; FE = [((0, .07), (1.50, .13), .09), ((1.50, .13), (1.42, -.17), .010), ((1.42, -.17), (0, -.09), .13)]; HE = [((0, .07), (1.40, .09), .07), ((1.40, .09), (1.28, -.24), .012), ((1.28, -.24), (0, -.13), .20)]
    mk = lambda x, z, a: [box("mark", [x, 0, z], [.20, t+.044, .075], K, round=.3, rotate=[0, a, 0])]
    fv = [[(0, .045), (.5, .108), (.90, .135), (1.24, .118)], [(0, -.01), (.5, .02), (.95, .05), (1.40, .02)], [(.10, -.03), (.50, -.12), (.95, -.17), (1.30, -.13)], [(.40, .10), (.42, -.09)], [(.72, .14), (.74, -.14)], [(1.02, .16), (1.05, -.15)]]
    hv = [[(0, .045), (.5, .090), (.85, .105), (1.12, .085)], [(0, -.02), (.5, -.03), (.90, -.01), (1.30, -.05)], [(.08, -.06), (.42, -.22), (.85, -.29), (1.18, -.23)], [(.36, .09), (.36, -.18)], [(.66, .11), (.68, -.25)], [(.96, .12), (.98, -.25)]]
    ws = [wing("fore_wing", FE, (.8, 0), t, WG, fv, VN, (-.02, 1.8, -.6, .5), (.10, 2.03, .26), (1, .10, .16), (-.1, 1, 0), .14, .036, more=mk(1.17, .098, 3)), wing("hind_wing", HE, (.7, -.05), t, WG, hv, VN, (-.02, 1.7, -.7, .5), (.10, 2.00, .02), (1, .05, -.22), (-.05, 1, 0), .16, .036, more=mk(1.05, .066, 4))]
    # legs round a bulrush that grows from a stone
    cat = [spl("stem", [(-.16, .20, -.10, .072), (-.10, .60, -.02, .066), (-.03, 1.02, .10, .062)], STM), spl("rush", [(-.035, .98, .09, .120), (-.02, 1.05, .11, .160), (.0, 1.28, .17, .168), (.01, 1.52, .235, .158), (.012, 1.60, .255, .10)], CAT)]
    lf = []
    for i, (p, w) in enumerate((([(-.24, .22, .02), (-.48, .66, .12), (-.70, 1.00, .30), (-.96, 1.12, .52)], .10), ([(-.08, .22, -.22), (.14, .58, -.40), (.34, .92, -.62), (.62, 1.06, -.86)], .095), ([(-.20, .20, -.26), (-.34, .52, -.46), (-.46, .84, -.62)], .085))):
        lf.append(spl(f"blade{i}", [(*q, w*(.62+.38*math.sin(math.pi*(j+.6)/(len(p)-.2)))*(1 if j < len(p)-1 else .42)) for j, q in enumerate(p)], (LF, shade(LF, 1.12), shade(LF, .92))[i]))
    lg = []
    for i, (p, w) in enumerate((([(.12, 1.62, .46), (.33, 1.60, .56), (.30, 1.40, .44), (.135, 1.25, .30)], .04), ([(.14, 1.60, .28), (.40, 1.50, .28), (.34, 1.24, .22), (.150, 1.10, .17)], -.05), ([(.12, 1.62, .08), (.35, 1.52, -.10), (.31, 1.28, -.05), (.135, 1.14, .02)], .04))):
        for sg in (1, -1): q = [V(x)*V(sg, 1, 1)+V(.005, (w if sg < 0 else 0)*k, 0) for x, k in zip(p, (0, .3, .8, 1))]; lg += limb(f"leg{sg}{i}", *q, .062, (K, K, K), 3, .02, foot=.68, shin=.76, stand=False)
    stone = [grp("pebble", [ball("stone", [-.10, .02, -.06], [1.42, .62, 1.18], ST, rotate=[0, 16, 0]), ball("swell", [.18, .04, .12], [.90, .54, .80], ST, blend=.18), box("ground", [0, -1, 0], [4, 2, 4], ST, mode="sub")])]
    out("dragonfly", "Blue dragonfly resting on a bulrush, wings spread flat. True size, 10 cm from tip to tip, drawn in units of 3.1 cm inside a shrunk group. Mass: humped chest, a long tail turned as nine overlapping blue rings with dark ones between, two huge green eyes that meet over a small face. Added: slanting yellow stripes, claspers, four long glassy plates with raised veins and a dark mark near each tip, six kneed legs that grip the brown rush; stem and three blades grow from a flat-bottomed stone. Cut: a small smile. Mirror: wings, head; the legs differ a little.",
        ["dragon fly", "damselfly"], [("Meat", inflate(tho[:1], -.08, "#a8443c"), .6), ("Shell", [grp("Chest", tho), *stripes, *tail, *lg, H("Head", [*hd, *smile, *feel])], .3), ("Eyes", [H("Eyes", eyes)], .1), ("Skin_wings", ws, .25), ("Plant", [*cat, *lf], .8), ("Stone", stone, .85)],
        {"Meat": "meat", "Shell": {"material": "shell", "hollow": True}, "Eyes": "obsidian", "Skin_wings": "skin", "Plant": "plant", "Stone": "stone"}, .0305)
    head_spot(AN+"dragonfly", "c02", V(at)+rot(ro)@V(0, .20, .0), .52, .0305, facing(ro))


# ================================================================ grasshopper (1 unit = 2.4 cm)
def grasshopper():
    G, G2, YL, D, WC, WV, BR, KN = "#86bb48", "#9fcb5a", "#c6d777", "#557f30", "#a9a464", "#7d7a44", "#a8703c", "#6f8f3a"
    ab = Tube([(0, .74, .18, .24), (0, .74, -.10, .285), (0, .72, -.50, .270), (0, .70, -.90, .205), (0, .70, -1.22, .120), (0, .72, -1.38, .050)])
    pl = rings("plate", ab, [0, .16, .30, .44, .57, .69, .80, .90, 1], [YL, shade(YL, .93)], .06, lap=.02)
    chest = [ball("chest", [0, .70, .34], [.52, .52, .66], G)]
    # collar: a saddle with a keel, its hind edge a blunt point over the wings
    sad = [ball("saddle", [0, .80, .40], [.64, .66, .84], G2, rotate=[-4, 0, 0]), ball("keel", [0, 1.02, .36], [.20, .28, .86], G2, rotate=[-4, 0, 0], blend=.05)]; sF = B.Hide(sad); sv = wrap([(0, .80, -.02), (0, .80, .40), (0, .80, .82)])
    collar = [grp("Saddle", [*sad, box("under", [0, .32, .4], [2, .56, 2], G2, mode="sub", rotate=[-10, 0, 0], blend=.03), *[box(f"hind{s}", [s*.62, .8, -.36], [1.2, 2, .8], G2, mode="sub", rotate=[0, s*-34, 0], blend=.02) for s in (1, -1)],
              *[B.groove(f"fold{i}", sF, sv, [(t+.02*math.cos(math.radians(a*2)), a) for a in range(-105, 106, 21)], .017, D, .020) for i, t in enumerate((.42, .60, .76))]]), B.lay("side_line", sF, side(1), [(.70, .92), (.40, .955), (.08, .93)], [.026, .036, .026], [-.012]*3, YL, .005, **m_)]
    at, ro = (0, .84, .90), (-6, 10, 0); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    hd = [ball("crown", [0, .06, .0], [.50, .46, .44], G), ball("face", [0, -.14, .06], [.42, .52, .36], G, blend=.08), ball("brow", [0, .16, .16], [.22, .20, .20], G2, blend=.05)]; hF = B.Hide(hd)
    ridge = [B.lay("ridge", hF, front, [(.055, .12), (.060, -.02), (.085, -.20)], [.024, .028, .020], [.0, .002, -.006], G2, .012, **m_), B.groove("cheek_line", hF, side(1), [(.12, -.02), (.10, -.16), (.05, -.30)], [.010, .013, .010], D, .014, **m_), B.groove("lip_line", hF, front, [(-.15, -.215), (-.07, -.262), (0, -.275), (.07, -.262), (.15, -.215)], [.012, .015, .016, .015, .012], D, .022)]
    mouth = [ball("lip", [0, -.345, .10], [.24, .15, .20], YL, blend=.02), spl("palp", [(.12, -.33, .11, .042), (.16, -.40, .18, .040), (.13, -.45, .23, .036)], YL, .01, **m_)]
    eyes = bug_eye(hF, (.14, .06, .04), 66, 10, (.23, .31, .19), "#4a2a1e", sink=.16, light=.062, turn=12)
    feel = [spl("feeler", [(.075, .17, .20, .052), (.13, .34, .36, .042), (.22, .54, .56, .040), (.34, .70, .80, .042), (.40, .74, .92, .036)], BR, **m_)]
    # wing covers: roof-like along the back, over the abdomen
    WE = [((0, .09), (1.86, .07), .10), ((1.86, .07), (1.70, -.20), .010), ((1.70, -.20), (0, -.12), .10)]
    wv = [[(0, .05), (.6, .13), (1.2, .150), (1.70, .085)], [(0, -.01), (.6, .03), (1.2, .03), (1.76, -.03)], [(.10, -.05), (.6, -.10), (1.2, -.14), (1.62, -.15)], [(.60, .03), (.85, -.12)], [(1.05, .03), (1.30, -.14)], [(.85, .14), (1.05, .03)], [(1.35, .13), (1.50, .0)]]
    ws = [wing("cover", WE, (.9, -.03), .080, WC, wv, WV, (-.02, 2.1, -.5, .5), (.215, .86, .16), (.030, -.012, -1), (.80, .60, 0), .16, .036), wing("inner", WE, (.9, -.03), .074, shade(WC, 1.12), [], WV, (-.02, 2.1, -.5, .5), (.085, .955, .10), (.012, -.030, -1), (.35, 1, 0), .16)]
    # front and middle legs; the great hind legs with a herringbone relief on the thigh
    lg = legs([([(.17, .56, .62), (.44, .66, .82), (.54, .30, .94), (.62, .05, 1.20)], (.03, -.09), .92), ([(.20, .54, .30), (.56, .66, .24), (.68, .30, .12), (.80, .05, -.12)], (-.02, .12), .98)], .088, (G, G2, KN), claw=BR, shin=.74, foot=.62)
    hl = []; sp = []
    for sg, dz, dy in ((1, 0, 0), (-1, .10, -.05)):
        a, b = V(sg*.32, .60, -.02+dz*.4), V(sg*.47, 1.42+dy, -.86+dz); c, d = V(sg*.52, .16, -1.12+dz), V(sg*.60, .05, -1.46+dz); ax = unit(b-a); ot = V(sg, 0, 0); ot = unit(ot-ax*(ot@ax)); L_ = np.linalg.norm(b-a); up = np.cross(ax, ot)*sg
        th = [B.muscle("thigh", a+(b-a)*.02, a+(b-a)*.70, .24, .40, G, 0, out=ot, long=1.28), spl("shank", [(*(a+(b-a)*.45), .115), (*(a+(b-a)*.75), .082), (*b, .078)], G, .06)]
        M = np.column_stack([np.cross(ax, ot), ax, ot]); w = [box(f"barb{i}{q}", R(V(0, 0, 0)+a+ax*L_*(.02+.095*i)+M@V(q*.085, 0, .12)), [.026, .24, .5], YL, rotate=euler(M@rot((0, 0, q*-52)))) for i in range(8) for q in (1, -1)]+[box("spine", R(a+ax*L_*.42+M@V(0, 0, .12)), [.030, L_*.86, .5], YL, rotate=euler(M))]
        hl += [grp(f"thigh{sg}", th), patches(f"herringbone{sg}", th, w, YL, .015, blend=0), ball(f"knee{sg}", R(b), [.185, .21, .20], KN), B.muscle(f"knee_plate{sg}", b-ax*.10, b+ax*.07, .205, .15, G2, 0, out=ot, long=1.1)]
        sh = limb(f"hind{sg}", b, b+(c-b)*.02, c, d, .098, (BR, G2, KN), shin=.60, foot=.56, claw=BR); hl += sh[1:]
        q = unit(c-b); bk = unit(np.cross(q, V(1, 0, 0))); bk = bk if bk[2] < 0 else -bk
        for i, u in enumerate((.36, .50, .64, .78, .92)): o = b+(c-b)*u; e = unit(bk*.8+q*.55+ot*(.35 if i % 2 else -.2)); sp.append(spl(f"spine{sg}{i}", [(*(o+e*.03), .040), (*(o+e*.155), .024)], BR))
    out("grasshopper", "Green grasshopper standing with its great hind legs folded, the knees above its back. True size, 7 cm, drawn in units of 2.4 cm inside a shrunk group. Mass: a tapering abdomen of eight overlapping plates, a deep chest, a blunt upright head. Added: a saddle-shaped collar with a keel, cut to a blunt point behind; long wing covers with raised veins laid like a roof; hind thighs as flattened clubs with a herringbone of raised bars (the thigh a little larger, clipped by crossed boxes), spiny shins; large eyes, sturdy feelers, jointed legs with ringed feet. Cut: three folds of the collar, lines of the face. Mirror: head and wings; the legs differ in their stance.",
        ["cricket", "locust"], [("Meat", inflate(chest, -.07, "#a8443c"), .6), ("Shell", [*chest, *pl, *collar, *lg, *hl, *sp, H("Head", [*hd, *ridge, *mouth, *feel])], .4), ("Shell_wings", ws, .4), ("Eyes", [H("Eyes", eyes)], .08)],
        {"Meat": "meat", "Shell": {"material": "shell", "hollow": True}, "Shell_wings": "shell", "Eyes": "obsidian"}, .024, ("Shell",))
    head_spot(AN+"grasshopper", "c02", V(at)+rot(ro)@V(0, .20, -.01), .46, .024, facing(ro))


# ================================================================ mosquito (1 unit = 5.4 mm)
def mosquito():
    C, C2, CR, K, WG, VN, RED = "#8f745c", "#a98a6c", "#e6d9bf", "#5e4a3e", "#dfe4df", "#a08e74", "#a8332a"
    tho = [ball("hump", [0, 1.26, .26], [.52, .58, .66], C, rotate=[16, 0, 0]), ball("under", [0, 1.10, .22], [.40, .38, .46], C, blend=.08), spl("neck", [(0, 1.20, .52, .11), (0, 1.13, .66, .085)], C, .03)]; F = B.Hide(tho); s1 = side(1)
    mk = [B.mark("back0", F, over, [(0, .50), (0, .30), (0, .06)], [.02, .034, .02], CR, .018), B.mark("back1", F, over, [(.13, .46), (.155, .30), (.13, .08)], [.018, .032, .018], CR, .018, **m_), *[B.spot(f"flank{i}", F, s1, p, q, CR, .018, **m_) for i, (p, q) in enumerate((((.36, 1.20), (.10, .15)), ((.20, 1.10), (.10, .14)), ((.05, 1.20), (.09, .13))))]]
    ab = Tube([(0, 1.18, .02, .135), (0, 1.15, -.20, .150), (0, 1.08, -.58, .158), (0, .99, -.98, .140), (0, .91, -1.28, .095), (0, .88, -1.40, .045)]); cut = [0]
    for i in range(7): cut += [(i+.66)/7, (i+1)/7]
    pl = rings("ring", ab, cut, [K, CR], .05, m=5, lap=.014)
    at, ro = (0, 1.08, .78), (14, 0, 0); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    hd = [ball("skull", [0, 0, 0], [.36, .34, .34], C), ball("snout", [0, -.08, .13], [.17, .15, .18], C2, blend=.04)]; hF = B.Hide(hd); eyes = bug_eye(hF, (.10, .02, .03), 54, 10, (.20, .25, .15), RED, sink=.20, light=.058)
    needle = [spl("sheath", [(0, -.09, .18, .062), (0, -.20, .38, .050), (0, -.42, .74, .044), (0, -.53, .92, .034)], K), spl("needle", [(0, -.52, .90, .032), (0, -.60, 1.03, .018)], CR), spl("palp", [(.065, -.085, .17, .042), (.105, -.13, .30, .040), (.120, -.19, .42, .040)], C2, .01, **m_)]
    feel = [grp("feeler", comb("plume", [(0, 0, 0), (.04, .18, .13), (.10, .34, .25), (.19, .45, .39)], 5, .125, .038, K, (1, -.5, 0), C2, .28), at=[.065, .07, .13], **m_)]
    WE = [((0, .07), (1.62, .04), .06), ((1.62, .04), (1.50, -.16), .008), ((1.50, -.16), (0, -.08), .10)]
    wv = [[(0, .035), (.5, .070), (1.0, .072), (1.38, .040)], [(0, -.01), (.5, .01), (.95, .00), (1.54, -.03)], [(.10, -.04), (.55, -.11), (1.0, -.14), (1.36, -.13)], [(.95, .00), (1.18, -.09), (1.42, -.11)]]
    ws = [wing("wing", WE, (.8, -.02), .080, WG, wv, VN, (-.02, 1.9, -.4, .4), (.15, 1.46, .14), (.27, .02, -1), (.12, 1, 0), .13, .036)]
    rw = [([(.12, 1.02, .42), (.50, 1.44, .74), (.80, .60, 1.04), (.98, .05, 1.36)], (.05, -.12), 1), ([(.14, 1.00, .24), (.66, 1.60, .28), (1.02, .66, .14), (1.26, .05, -.10)], (-.03, .14), 1), ([(.12, 1.02, .06), (.50, 1.74, -.46), (.90, .74, -.98), (1.14, .05, -1.42)], (-.04, .14), 1.04)]
    lg = legs(rw, .064, (C2, K, K), beads=5, bow=.03, thick=1.15, shin=.80, foot=.78, toe=.9); jn = []
    for i, (p, w, f) in enumerate(rw):
        for sg in (1, -1):
            q = [V(x)*V(sg, 1, 1)+(V(w[0], 0, w[1])*k if sg < 0 else 0) for x, k in zip(p, (0, .35, .8, 1))]
            for j, d in ((1, .120), (2, .118)): jn.append(ball(f"joint{i}{sg}{j}", R(q[j]), [d]*3, CR))
            m = (q[2]+q[3])/2; jn.append(put(f"band{i}{sg}", basis(q[3]-q[2], (0, 1, .01)), m, [cyl("band", [0, 0, 0], .060, .085, CR, round=.3)]))
    out("mosquito", "Mosquito standing on six long kneed legs, back humped, head low. True size, 1.7 cm, drawn in units of 5.4 mm inside a shrunk group. Mass: high round chest, small hanging head, a thin abdomen turned as fourteen overlapping rings, dark and pale in turn, that slopes down behind. Added: pale stripes and flank spots, red eyes, a long needle in its sheath, palps, two feathery feelers as small combs, narrow glassy wings laid back over the abdomen with raised veins, pale bands at knee, ankle and foot. Mirror: head, wings; the legs differ in their stance.",
        ["mozzie", "skeeter"], [("Meat", inflate(tho[:1], -.08, "#a8443c"), .6), ("Shell", [grp("Chest", tho), *mk, *pl, *lg, *jn, H("Head", [*hd, *needle, *feel])], .4), ("Skin_wings", ws, .3), ("Eyes", [H("Eyes", eyes)], .1)],
        {"Meat": "meat", "Shell": {"material": "shell", "hollow": True}, "Skin_wings": "skin", "Eyes": "obsidian"}, .0054, ("Shell",))
    head_spot(AN+"mosquito", "c02", V(at)+rot(ro)@V(0, .125, -.01), .32, .0054)


FUN = {k: v for k, v in list(globals().items()) if k in SHIFT and callable(v)}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
