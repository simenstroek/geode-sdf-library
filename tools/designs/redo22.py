"""REDO 22: doctor, woman, monkey, fish, frog, pizza, pillow, snowball.
Usage: python tools/designs/redo22.py [name ...]   (writes the candidate; no name: all)
Small things are drawn larger inside one group with `size` per layer."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Person, Coat, Tube, snap, lens, skirt
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches, patch
from redo07 import animal_out, flat, flip, soft, softfold, stitch, ground, tier, Env, cutring
from redo13 import plate, plume
from redo18 import eye_pair, over_
from redo10 import side as slab_
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN, PE, HH = "everyday/props/animals/", "everyday/props/people/", "everyday/props/household/"
def spot(d, c, at, size, front_=None):
    """Where a hat sits: the middle of the head just above the eyes, and its width there."""
    f = ROOT/d/f"candidates/{c}.json"; j = json.loads(f.read_text(encoding="utf8"))
    j["tags"]["sockets"] = {"head": {"takes": "head", "at": R(at), "size": round(size, 4), **({"front": R(front_)} if front_ else {})}}; f.write_text(json.dumps(j, indent=1), encoding="utf8")
def grow(shapes, g, c):
    """The same surface g proud in one colour, cuts and creases kept in place."""
    out = []
    for x in shapes:
        y = dict(x); e = -g if x.get("mode") == "sub" else g
        if "children" in x: y["children"] = grow(x["children"], e/x.get("size", 1), c); out.append(y); continue
        y["color"] = c
        if "points" in x: y["points"] = [R([*p[:3], max(.0101, p[3]+e)]) for p in x["points"]]
        elif x["brush"] == "lathe": y["profile"] = [R([max(0, r+e), h]) for r, h in x["profile"]]
        else: y["size"] = R([max(.001, v+2*e) for v in x["size"]])
        out.append(y)
    return out


# ================================================================ pillow (drawn in decimetres, lying down)
def pillow():
    WH, BL, PI, IN = "#f3f1ec", "#4f82c4", "#3f6fae", "#e6e4de"
    W, D, y0 = 3.05, 2.05, .80                     # half width, half depth, height of the seam
    def vault(h, up, bow=.30):
        """One face: two spool-shaped drums, one along x and one along z; where they meet the edge draws in along the sides and runs out to the corners."""
        out = []
        for ax, w, l in (("z", W, D), ("x", D, W)):
            r = (h*h+w*w)/(2*h); q = bow*w/r; n = 7; pr = [[r+q*(t*t)**1.15, t*l*1.12] for t in np.linspace(-1, 1, n)]
            out.append({**lathe("drum_"+ax, [0, y0-up*(r-h), 0], [R(p) for p in pr], WH, rotate=[0, 0, 90] if ax == "x" else [90, 0, 0]), "blend": .42, **({"mode": "intersect"} if out else {})})
        return grp("face_up" if up > 0 else "face_down", out)
    base = [vault(1.55, 1), {**vault(.92, -1), "mode": "intersect", "blend": .05}]
    F = SDFL(base)
    # the edge itself, for the piping
    def edge(a):
        d = V(math.cos(a), 0, math.sin(a)); lo, hi = 0, 6
        f = lambda t: F(V(0, y0, 0)[None]+d*t)[0]
        for _ in range(40): m = (lo+hi)/2; lo, hi = (m, hi) if f(m) < 0 else (lo, m)
        return V(0, y0, 0)+d*lo
    ang = []; ca = math.atan2(D, W)
    for k0, k1 in ((-ca, ca), (ca, math.pi-ca), (math.pi-ca, math.pi+ca), (math.pi+ca, 2*math.pi-ca)): ang += [k0+(k1-k0)*(.5-.5*math.cos(math.pi*i/8)) for i in range(8)]
    seam = [edge(a) for a in ang]; seam.append(seam[0])
    # creases: long hollows that die out by themselves, run in from the corners and from the seam, some with a soft roll beside them
    HD = B.Hide(base)
    def crease(n, a, b, w, deep, up=False):
        """From near the seam (a) inwards (b): a slender ellipsoid lying in the skin (up: standing out of it)."""
        (p, q), (n1, n2) = HD.hits([over(*a), over(*b)]); d = q-p; l = np.linalg.norm(d); nn = unit(n1+n2); m = HD.hits([((p+q)/2+nn*2, -nn)])[0][0]; M = np.column_stack([np.cross(unit(d), unit(nn-unit(d)*(nn@unit(d)))), unit(d), unit(nn-unit(d)*(nn@unit(d)))])
        return ball(n, R(m+nn*((w*.62-deep) if not up else -(w*.62-deep))), R([w*2, l*1.25, w*1.24]), WH, rotate=euler(M), blend=w*.85, **({} if up else {"mode": "sub"}))
    X, Z = W+.10, D+.10; cr = []
    for i, (sx, sz, l1, l2) in enumerate(((1, 1, 1.0, .72), (-1, 1, .8, 1.05), (1, -1, .75, .9), (-1, -1, 1.05, .7))):
        c = V(sx*X, sz*Z); at = lambda a, t: c+V(-sx*math.cos(math.radians(a)), -sz*math.sin(math.radians(a)))*t
        cr += [crease(f"corner{i}0", at(27, .85), at(25+4*l1, .85+1.75*l1), .14, .090), crease(f"corner{i}1", at(50, .80), at(46, .80+1.35*l2), .115, .070)]
    for i, (x, sz, l, dx, w) in enumerate(((-1.62, 1, .75, .16, .11), (-.62, 1, 1.05, -.12, .13), (.18, 1, .62, .10, .09), (.86, 1, .95, -.14, .12), (1.72, 1, .60, -.18, .10), (-1.3, -1, .9, .14, .12), (-.25, -1, .62, -.1, .10), (1.05, -1, .95, .12, .12))):
        cr.append(crease(f"seam_z{i}", (x, sz*(D-.30)), (x+dx, sz*(D-.30-l)), w, w*.55))
    for i, (z, sx, l, dz, w) in enumerate(((-.75, 1, .7, .12, .10), (.12, 1, 1.0, -.12, .13), (.80, 1, .6, -.1, .09), (-.5, -1, .95, -.1, .12), (.55, -1, .7, .12, .10))):
        cr.append(crease(f"seam_x{i}", (sx*(W-.36), z), (sx*(W-.36-l), z+dz), w, w*.55))
    dent = [ball("dent", [-.15, 3.08, .12], [2.0, 1.62, 1.6], WH, mode="sub", blend=.50, rotate=[4, 12, 4])]
    clip = box("extent", [0, 1.2, 0], [6.5, 2.7, 4.5], WH, mode="intersect")
    mass = [*base, clip, *dent, *cr]
    pipe = {**fine("piping", [spl("cord", [(*p, .058+.004*(i % 3)) for i, p in enumerate(seam)], PI)], 1), "blend": 0}
    slabs = grp("bands", [box("a", [x, y0, 0], [w, 6, 8], BL) for x, w in ((-1.72, .36), (-1.36, .12), (1.36, .12), (1.72, .36))])
    stripes = grp("Stripes", [slabs, {**grp("skin", grow(mass, .014, BL)), "mode": "intersect"}])
    kids = [grp("Cloth", mass), stripes, pipe]
    t = T("pillow", ["cushion"], {"Cotton": "cotton"}, mount="surface", setting=["home", "bedroom"])
    save(HH+"pillow", "c03", "Plump white pillow with blue stripes, lying down. Drawn in decimetres inside a shrunk group. Mass: two faces, each the meeting of two spool-shaped drums, so that it is fullest in the middle, thin at the seam all round, with sides that draw in and corners that run out to points; the lower face is flatter from its own weight. Cut: a shallow dent where a head lay, soft creases running in from corners and seam. Added: piping along the seam; stripes as the pillow's own surface a little proud, so they follow every swell. Not mirrored: the creases differ.",
         t, [L("Cotton", [grp("Pillow", kids, size=.1)], .95)])
class SDFL(SDF):
    """SDF with turned lathes: groups and lathes with a rotate already work; only the smooth radius is linear here."""


# ================================================================ snowball (drawn in units of 10 cm)
def snowball():
    c, c2, c3 = "#eef3f9", "#e2eaf3", "#f8fbff"; g = np.random.default_rng(12); y = .43
    def nrm(az, el): a, e = math.radians(az), math.radians(el); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))
    def half(n, d, h, col, soft_, w=2, **k): d = unit(d); return box(n, R(V(0, y, 0)+d*(h+w/2)), [w, w, w], col, rotate=euler(basis(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))), mode="sub", blend=soft_, **k)
    def clod(n, at, s, col, d=None, **k):
        """A crumb of packed snow: a knob broken off by three or four planes."""
        kids = [ball("knob", [0, 0, 0], R(s*g.uniform(.85, 1.2, 3)), col)]
        for i in range(4): u = unit(g.normal(size=3)); kids.append(box(f"break{i}", R(u*(s*g.uniform(.30, .40)+s)), [2*s]*3, col, rotate=euler(basis(u, (.3, .2, 1))), mode="sub", blend=s*.10))
        return grp(n, kids, at=R(at), **k)
    O = V(0, y, 0); k = [ball("ball", [0, y, 0], [.90, .87, .89], c)]
    # handfuls pressed on one after another: broad low pats whose edges still show here and there
    for i, (az, el, w, h, t, off, r_, bl) in enumerate(((22, 20, .50, .40, .20, .362, 20, .02), (-48, 8, .42, .54, .19, .368, -15, .02), (78, -8, .46, .42, .18, .370, 40, .03), (-15, 66, .52, .42, .18, .325, 10, .03), (140, 30, .50, .46, .20, .362, 0, .02), (-120, 18, .46, .52, .20, .360, 30, .015), (185, -10, .48, .44, .18, .370, -20, .025), (60, 56, .38, .34, .17, .372, -30, .014))):
        d = nrm(az, el); k.append(ball(f"pat{i}", R(O+d*off), [w, h, t], c, rotate=euler(basis(V(0, 1, .01), d)@rot((0, 0, r_))), blend=bl))
    # flats where the palms pressed
    for i, (az, el, h, s) in enumerate(((2, 34, .434, .045), (-66, 34, .434, .035), (54, 4, .436, .04), (112, 24, .434, .045), (-108, -10, .436, .04), (165, 46, .434, .045), (205, 8, .436, .035), (40, 74, .432, .05), (-22, -22, .436, .035))): k.append(half(f"flat{i}", nrm(az, el), h, c, s))
    # the grain of packed snow: low lumps and shallow dimples of every size, thrown at random, thinner on the flats
    F = SDF(k); n_ = 150
    for i in range(n_):
        d = V(0, 1-2*(i+.5)/n_, 0); a = i*2.39996; q = math.sqrt(1-d[1]**2); d = unit(V(q*math.sin(a), d[1], q*math.cos(a))+g.normal(size=3)*.09)
        if d[1] < -.70: continue
        s = float(np.exp(g.uniform(np.log(.055), np.log(.19)))); p, nn = F.hits([O+d*2], [-d]); p, nn = p[0], nn[0]; M = euler(basis(V(.1, 1, .2), nn)@rot((0, 0, g.uniform(0, 180)))) if abs(nn[1]) < .95 else [0, 0, 0]
        t = s*.7; u = s*g.uniform(.02, .075); e = g.uniform(.85, 1.7)
        k.append(ball(f"lump{i}", R(p-nn*(t*.5-u)), R([s*e, s, t]), c, rotate=M, blend=s*.30) if i % 5 not in (1, 3) else ball(f"dimple{i}", R(p+nn*(t*.5-u*1.15)), R([s*e, s, t]), c, rotate=M, mode="sub", blend=s*.28))
    # hollows: broken places with a ragged edge
    for i, (az, el, s, o) in enumerate(((37, 0, .15, .478), (29, -9, .10, .470), (45, -11, .08, .465), (-34, 46, .13, .470), (-25, 53, .09, .462), (150, -4, .15, .482), (161, 5, .10, .472), (143, -12, .08, .466))): k.append({**clod(f"hollow{i}", O+nrm(az, el)*o, s, c2), "mode": "sub", "blend": .016})
    # clefts between two handfuls: short, bent, deepest in the middle
    F = SDF(k[:18])
    for i, q in enumerate((((-26, 24), (-22, 14), (-21, 6), (-16, -4), (-15, -12)), ((-96, 44), (-90, 37), (-88, 28), (-82, 22)), ((118, 8), (124, 0), (126, -10), (132, -17)))):
        P = F.hits([O+nrm(*a)*2 for a in q], [-nrm(*a) for a in q])[0]; m = len(q)
        k.append(spl(f"cleft{i}", [(*(p+unit(p-O)*(.016 if j in (0, m-1) else .001)), .0125 if j in (0, m-1) else (.019, .014)[j % 2]) for j, p in enumerate(P)], c2, .010, mode="sub"))
    # clods and crumbs stuck on, in loose heaps, half sunk
    F = SDF(k[:18]); spots = [(12, 10, .090), (20, 15, .050), (-42, 27, .075), (-49, 21, .042), (50, 28, .060), (-4, 58, .070), (4, 62, .040), (68, -8, .070), (-72, 14, .055), (95, 12, .075), (-110, 34, .080), (-102, 28, .044), (180, 26, .085), (171, 32, .046), (140, -16, .070), (-140, 4, .070), (28, -26, .044)]
    for i, (az, el, s) in enumerate(spots):
        d = nrm(az, el); p = F.hits([O+d*2], [-d])[0][0]
        kids = [ball(f"knob{j}", R(g.uniform(-.30, .30, 3)*s*(j > 0)), R(s*(1, .72, .55)[j]*g.uniform(.8, 1.2, 3)), c, rotate=R(g.uniform(0, 180, 3)), blend=s*.07 if j else 0) for j in range(3 if s > .055 else 2)]
        u = unit(d+g.normal(size=3)*.6); kids.append(box("break", R(u*(s*.30+s)), [2*s]*3, c, rotate=euler(basis(u, (.3, .2, 1))), mode="sub", blend=s*.12)); k.append(grp(f"clod{i}", kids, at=R(p-d*s*.06), blend=s*.30))
    k.append(box("rest", [0, -.98+.012, 0], [4, 2, 4], c2, mode="sub", blend=.02))
    save("everyday/props/nature/snowball", "c03", "A snowball packed by hand, at its true size of about nine centimetres. Drawn at ten times its size inside a shrunk group. Mass: a ball with broad handfuls pressed on, their edges still showing. Cut: flats where the palms pressed, ragged hollows where a piece broke out, short clefts between handfuls, the foot where it rests. Added: clods and crumbs in loose heaps. Not mirrored: nothing repeats.",
         T("snowball", ["snow ball"], {"Snow": "snow"}, setting=["mountain"]), [L("Snow", [grp("Ball", k, at=[0, -.0012, 0], size=.1)], .95)])


# ================================================================ pizza (drawn in decimetres)
def pizza():
    CR, CR2, CR3, BA, SA, SA2, CH, CH2, CH3 = "#e2a95e", "#c07c38", "#80471f", "#e6bf80", "#bb3520", "#9d2814", "#f8d676", "#fae3a0", "#d9973f"
    g = np.random.default_rng(5); P = lambda a, r, y=0: V(math.sin(math.radians(a))*r, y, math.cos(math.radians(a))*r)
    rim = lambda a: 1.0+.016*math.sin(math.radians(2*a+40))+.014*math.sin(math.radians(3*a-70))+.009*math.sin(math.radians(7*a))
    # crust: one rope of dough of changing thickness, bubbles of all sizes melting into it
    A_ = np.linspace(0, 360, 31)[:-1]; pts = []
    for i, a in enumerate(A_): r = .150+.018*math.sin(math.radians(3*a+20))+.012*math.sin(math.radians(5*a+100))+g.uniform(-.008, .008); pts.append((*P(a, 1.50*rim(a), .150+.5*(r-.150)), r))
    pts.append(pts[0]); foot = [(*P(a, 1.55*rim(a), .085), .085) for a in np.linspace(0, 360, 25)]
    crust = [spl("rope", pts, CR), spl("foot", foot, CR, .06), {**lathe("base", [0, .055, 0], [[1.50, -.055], [1.56, -.02], [1.52, .055]], CR), "blend": .05}]
    bub = [(12, 1.52, .22, .30, .20, 10), (47, 1.44, .15, .19, .13, -30), (63, 1.57, .20, .27, .17, 15), (101, 1.50, .25, .40, .19, 5), (128, 1.42, .12, .16, .12, 40), (149, 1.55, .18, .24, .18, -20), (183, 1.50, .24, .33, .20, 12), (214, 1.45, .16, .20, .15, 30), (232, 1.58, .16, .22, .14, 0), (262, 1.50, .23, .36, .18, -8), (296, 1.46, .17, .22, .16, 25), (318, 1.56, .22, .29, .19, -12), (341, 1.43, .11, .15, .11, 0), (84, 1.60, .12, .15, .11, 0), (281, 1.60, .13, .17, .12, 20)]
    for i, (a, r, w, l, h, t) in enumerate(bub): crust.append(ball(f"bubble{i}", R(P(a, r*rim(a), .205+.015*(i % 3))), [w*1.25, h*1.05, l*1.25], CR, rotate=[0, a+90+t, 0], blend=.075))
    under = box("flat", [0, -1, 0], [9, 2, 9], BA, mode="sub", blend=.02)
    # browned places: the crust's own surface a hair proud, in clusters of uneven blots
    def blots(n, rows, c, up, mel): return grp(n, [grp("where", [ball(f"b{i}", R(P(a, r*rim(a), h)), [w, .30, l], c, rotate=[0, a+90+t, 0], blend=mel if i else 0) for i, (a, r, h, w, l, t) in enumerate(rows)]), {**grp("skin", grow(crust, up, c)), "mode": "intersect", "blend": .008}])
    def scorch(rows):
        """Uneven blots: each a loose cluster of three or four ovals of different size, drawn out along the crust."""
        out = []
        for a, r, h, s in rows:
            for q in range(2 if s < .08 else 3): f = (1, .72, .55, .42)[q]; out.append((a+(q > 0)*g.uniform(-1, 1)*s*42, r+(q > 0)*g.uniform(-.55, .55)*s, h, s*f*g.uniform(.8, 1.2), s*f*g.uniform(1.0, 2.0), g.uniform(-50, 50)))
        return out
    gold = blots("golden", scorch([(10, 1.54, .32, .23), (33, 1.58, .28, .14), (66, 1.57, .32, .22), (97, 1.53, .33, .25), (122, 1.60, .27, .12), (150, 1.55, .32, .21), (182, 1.53, .33, .24), (207, 1.60, .26, .13), (232, 1.57, .31, .21), (263, 1.52, .33, .25), (298, 1.51, .32, .20), (321, 1.57, .32, .23), (347, 1.58, .27, .12)]), CR2, .004, .035)
    CF = B.Hide(crust[:3]+[{**x} for x in crust[3:]]); dark = []
    for i, (a, r, h, w, l, t) in enumerate(scorch([(14, 1.50, .345, .085), (61, 1.60, .33, .10), (104, 1.50, .345, .11), (90, 1.58, .33, .055), (156, 1.57, .33, .075), (176, 1.49, .345, .10), (226, 1.55, .325, .07), (270, 1.55, .345, .10), (256, 1.48, .33, .05), (303, 1.47, .32, .06), (315, 1.59, .335, .095), (47, 1.45, .29, .05), (338, 1.46, .28, .045)])): p = P(a, r*rim(a)); dark.append(B.spot(f"char{i}", CF, over, (p[0], p[2]), (l, w), CR3, .010, a+90+t, (1, 0, 0)))
    dark = grp("charred", dark)
    bread = [grp("Crust", [*crust, under]), gold, dark]
    # sauce: a wet red sheet that shows in an uneven border
    sauce = [lathe("sheet", [0, .125, 0], [[1.36, -.06], [1.40, 0], [1.38, .025], [1.30, .040], [.0, .045]], SA)]
    for i in range(12): a = i*360/12+g.uniform(-8, 8); s = g.uniform(.10, .22); sauce.append(ball(f"lump{i}", R(P(a, g.uniform(1.27, 1.38), .150)), [s*1.2, .085, s*g.uniform(1.1, 2)], (SA, SA2)[i % 2], rotate=[0, a+90, 0], blend=.035))
    # cheese: one melted sheet with a lobed edge, soft hills, and a rise round every slice
    pep = [(20, .47, .235), (96, .56, .225), (168, .50, .240), (243, .58, .225), (312, .52, .235), (2, 1.02, .235), (43, 1.05, .225), (82, 1.08, .235), (125, 1.02, .240), (162, 1.09, .220), (199, 1.04, .240), (238, 1.12, .225), (272, 1.02, .235), (318, 1.07, .230)]
    cheese = [lathe("sheet", [0, .165, 0], [[1.04, -.06], [1.09, -.015], [1.07, .018], [.99, .040], [.6, .050], [0, .054]], CH)]
    a = 0; i = 0
    while a < 350: s = g.uniform(.24, .46); a += s*17; cheese.append(ball(f"lobe{i}", R(P(a, 1.09+g.uniform(-.09, .10), .165)), [s*.95, .095, s*1.25], CH, rotate=[0, a+90, 0], blend=.07)); a += s*17; i += 1
    for i, (a, r, w, l, h) in enumerate(((60, .30, .55, .75, .13), (205, .22, .50, .62, .12), (290, .82, .42, .60, .14), (140, .78, .46, .66, .14), (60, .80, .44, .60, .13), (215, .80, .40, .56, .13), (22, .78, .34, .50, .12), (340, .78, .36, .44, .13), (180, .80, .34, .40, .12), (258, .30, .36, .50, .12))): cheese.append(ball(f"hill{i}", R(P(a, r, .205)), [w, h, l], CH, rotate=[0, a*1.7, 0], blend=.09))
    lay_ = [(P(a, r), s, V(g.uniform(-7, 7), g.uniform(0, 360), g.uniform(-7, 7))) for a, r, s in pep]
    H_ = B.Hide(cheese); lay_ = [(H_.hits([over(p[0], p[2])])[0][0]-V(0, .012, 0), s, t) for p, s, t in lay_]
    for i, (p, s, t) in enumerate(lay_):
        for j in range(1): b = math.radians(g.uniform(0, 360)); cheese.append(ball(f"rise{i}{j}", R(p+V(s*math.sin(b), .010, s*math.cos(b))), R([s*g.uniform(1.0, 1.6), .075, s*.55]), CH, rotate=[0, math.degrees(b), 0], blend=.05))
    melt = [box("floor", [0, .02, 0], [6, .16, 6], CH, mode="sub")]
    ts = []; TF = B.Hide(cheese)
    for a, r, w in ((62, .32, .17), (207, .24, .14), (290, .82, .15), (142, .80, .16), (62, .82, .13), (217, .82, .14), (256, .30, .11), (183, .78, .12), (20, .77, .12), (338, .82, .11), (110, .82, .08)):
        for q in range(3): f = (1, .6, .42)[q]; b = g.uniform(0, 6.28); c_ = P(a, r)+V(math.sin(b), 0, math.cos(b))*w*(q > 0)*g.uniform(.45, .85); ts.append(B.spot(f"t{len(ts)}", TF, over, (c_[0], c_[2]), (w*f, w*f*g.uniform(1.0, 1.7)), "#e3a548", .004, g.uniform(0, 180), (1, 0, 0)))
    toast = grp("toasted", ts)
    # pepperoni: dished slices, rim up and browned, tilted, one side under a tongue of cheese
    PM, PR, PF = "#b23a24", "#7f2114", "#d8735a"; meat, tong = [], []
    for i, (p, s, t) in enumerate(lay_):
        e = 1+g.uniform(-.05, .05); Rb = s*g.uniform(2.4, 3.6); th = .040; hh = s*s/(2*Rb)
        k = [S("cylinder", "slice", [0, .06, 0], [2*s*e, .24, 2*s/e], PR, round=.12), ball("dish_low", [0, Rb, 0], 2*Rb, PR, mode="intersect"), ball("dish_top", [0, Rb+th, 0], 2*Rb, PR, mode="sub", blend=.010)]
        rim_ = grp("face", [S("cylinder", "slice", [0, .06, 0], [2*s*e*.90, .24, 2*s/e*.89], PM, round=.12), ball("dish_low", [0, Rb+.01, 0], 2*Rb, PM, mode="intersect"), ball("dish_top", [0, Rb+th+.005, 0], 2*Rb, PM, mode="sub", blend=.004)])
        fat = [ball(f"fat{j}", R([q*math.sin(b), th+.002+q*q/(2*Rb), q*math.cos(b)]), R([f, .016, f*1.4]), PF, rotate=[0, 50*j, 0]) for j, (q, b, f) in enumerate(((s*g.uniform(.15, .45), g.uniform(0, 6), .042), (s*g.uniform(.45, .7), g.uniform(0, 6), .034)))]
        meat.append(grp(f"Pepperoni{i}", [grp("body", k), rim_, *fat], at=R(p), rotate=R(t)))
        # tongue of cheese over the low side
        if i % 3 == 1: b = math.radians(g.uniform(0, 360)); q = s*.98; tong.append(ball(f"tongue{i}", R(p+V(q*math.sin(b), .034+hh, q*math.cos(b))), R([s*g.uniform(.7, 1.0), .060, s*.62]), CH, rotate=[0, math.degrees(b)+g.uniform(-15, 15), 0], blend=.07))
    # vegetables: rings of green pepper with three lobes, rings of olive, a few mushroom slices
    def pepper(n, a, r, s, t, half_=None):
        lob = lambda q, c, h, md: grp("out" if md is None else "in", [S("cylinder", f"l{i}", R([s*.36*math.sin(2.094*i), 0, s*.36*math.cos(2.094*i)]), [2*(s*.62-q), h, 2*(s*.62-q)], c, round=.25 if md is None else 0, blend=.03 if i else 0) for i in range(3)], **({"mode": md} if md else {}))
        k = [lob(0, "#3c8a32", .075, None), lob(.045, "#9cc765", .30, "sub")]
        if half_: k.append(box("half", [0, 0, 2+half_], [4, 4, 4], "#9cc765", mode="sub"))
        k2 = [lob(.012, "#a9cf72", .083, None), lob(.045, "#a9cf72", .30, "sub")]+([box("half", [0, 0, 2+half_], [4, 4, 4], "#a9cf72", mode="sub")] if half_ else [])
        return grp(n, [grp("skin", k), grp("flesh", k2)], at=R(P(a, r, .278)), rotate=t)
    olive = lambda n, a, r, t: grp(n, [grp("ring", [cyl("o", [0, 0, 0], .088, .062, "#2f2a2c", round=.55), cyl("hole", [0, 0, 0], .040, .3, "#544a42", mode="sub", blend=.008)])], at=R(P(a, r, .272)), rotate=t)
    veg = [pepper("Pepper0", 60, .74, .215, [6, 20, -5]), pepper("Pepper1", 218, .80, .20, [-5, 75, 4]), pepper("Pepper2", 338, .80, .20, [4, 150, 6], .06), pepper("Pepper4", 292, .84, .185, [5, 300, 3]),
           olive("Olive0", 20, .80, [8, 0, 5]), olive("Olive1", 180, .80, [-9, 0, 4]), olive("Olive2", 225, .30, [6, 0, -8]), olive("Olive3", 100, .86, [10, 0, 0]), olive("Olive4", 143, .78, [-6, 0, 9]), olive("Olive5", 62, .26, [5, 0, 7]), olive("Olive6", 318, .22, [0, 0, -7])]
    U = lambda n, k: [grp(n, k, size=.1)]
    t = T("pizza", ["pizza pie", "pepperoni pizza"], {"Bread": "bread", "Vegetable_sauce": "vegetable", "Cheese": "cheese", "Meat_pepperoni": "meat", "Vegetable_topping": "vegetable"}, setting=["kitchen"])
    save("food/props/food/pizza", "c05", "Whole round pepperoni pizza. Drawn in decimetres inside a shrunk group. Mass: a crust that is one rope of dough of changing thickness with bubbles of all sizes, browned and charred in uneven blots that are its own surface a hair proud. Added: tomato sauce that shows in a ragged border, cheese as one melted sheet with a lobed edge, soft hills and toasted places, risen round each slice; pepperoni as dished slices with a browned rim, tilted and half sunk; pepper and olive rings. Not mirrored: nothing repeats.",
         t, [L("Bread", U("Bread", bread), .8), L("Vegetable_sauce", U("Sauce", sauce), .35), L("Cheese", U("Cheese", [grp("Sheet", [*cheese, *tong, *melt]), toast]), .4), L("Meat_pepperoni", U("Meat", meat), .4), L("Vegetable_topping", U("Veg", veg), .4)])


# ================================================================ animals
def spot_in(d, c, p, width, size, front_=None):
    """Head spot given in the drawing's own units, before `finish` centred it."""
    j = json.loads((ROOT/d/f"candidates/{c}.json").read_text(encoding="utf8")); o = V(j["layers"][1]["shapes"][0]["children"][0]["at"]); spot(d, c, (V(p)+o)*size, width*size, front_)
FUR = lambda m="fur": {"material": m, "hollow": True}

def frog():
    """Drawn twenty times life size: 1 = 5 cm."""
    C, C2, C3, W, WS, IR = "#69b23c", "#4f9330", "#3d7a2a", "#ece3bd", "#dccf9f", "#dba53a"
    core = [ball("pelvis", [0, .40, -.36], [.74, .56, .78], C, rotate=[-18, 0, 0]), ball("belly", [0, .47, .02], [1.02, .70, .96], C, blend=.14, rotate=[-16, 0, 0]), ball("chest", [0, .60, .32], [.92, .60, .62], C, blend=.12)]
    hump = [spl("spine", [(0, .56, -.62, .10), (0, .73, -.36, .15), (0, .84, -.08, .17), (0, .92, .18, .17)], C, .14), ball("shoulder", [.30, .62, .24], [.36, .42, .42], C, blend=.10, **m_)]
    head = [ball("skull", [0, .88, .50], [.94, .44, .86], C, blend=.08, rotate=[-7, 0, 0]), ball("snout", [0, .865, .80], [.50, .27, .36], C, blend=.10), ball("jaw_side", [.30, .81, .52], [.36, .30, .62], C, blend=.08, rotate=[0, -20, 0], **m_), ball("throat", [0, .72, .58], [.70, .34, .60], C, blend=.08)]
    mound = [ball("mound", [.285, 1.050, .545], [.36, .35, .37], C, blend=.055, **m_)]
    legs, toes, webs = [], [], []
    pad = lambda n, p, r, c: ball(n, R(p), [r*2.5, r*1.55, r*2.7], c, blend=r*.35)
    def digits(n, o, rows, r, c):
        """Toes on the ground from the wrist or heel o: (azimuth, length); each with two joints, a knuckle and a round pad."""
        for i, (a, l) in enumerate(rows):
            d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); q = lambda t, y: (*(V(o[0], 0, o[2])+d*l*t+V(0, y, 0)),)
            toes.append(spl(f"{n}_toe{i}", [(*q(0, o[1]*.75), r*1.35), (*q(.30, r*2.1), r*1.10), (*q(.62, r*1.15), r*.92), (*q(.92, r*.95), r*.85)], c, r*.9)); toes.append(ball(f"{n}_knuckle{i}", R(q(.60, r*1.2)), [r*2.35, r*2.2, r*2.35], c, blend=r*.4)); toes.append(pad(f"{n}_pad{i}", q(1.0, r*.95), r, "#a9c96b"))
    for q, sg, dz, dx in (("L", 1, .07, .03), ("R", -1, -.05, 0)):
        # foreleg: elbow out, hand turned in a little
        sh, el, wr = V(sg*.36, .56, .30), V(sg*(.66+dx), .36, .26+dz*.5), V(sg*(.56+dx), .095, .60+dz)
        legs += [B.muscle("arm"+q, sh, el, .22, .26, C, .06, long=1.25), spl("fore"+q, [(*el, .105), (*(el*.6+wr*.4+V(sg*.02, .02, 0)), .112), (*(el*.2+wr*.8), .080), (*wr, .066)], C, .045)]
        digits("hand"+q, wr, [(sg*-42, .27), (sg*-8, .33), (sg*24, .34), (sg*62, .27)], .036, C)
        # hind leg folded flat: thigh forwards and out, shank back again, the long foot forwards
        hp, kn, he = V(sg*.24, .44, -.46), V(sg*.76, .47, -.02-dz*.4), V(sg*.60, .115, -.56-dz*.4)
        legs += [B.muscle("thigh"+q, hp, kn, .34, .40, C, .06, out=(0, 1, 0), long=1.26), B.muscle("shank"+q, kn*.96+he*.04, he, .24, .27, C, .035, out=(sg, 0, 0), long=1.22), ball("heel"+q, R(he), [.17, .17, .19], C, blend=.05)]
        md = V(sg*.80, .070, -.22-dz*.3); legs.append(spl("foot"+q, [(*he, .070), (*((he+md)/2+V(sg*.03, .01, 0)), .066), (*md, .062)], C, .04))
        digits("foot"+q, md, [(sg*-22, .27), (sg*0, .36), (sg*20, .44), (sg*42, .38), (sg*72, .26)], .036, C)
        webs += [ball(f"web{q}", R(md+V(sg*.055, -.030, .14)), [.30, .045, .30], C, blend=.03)]
    body = [*core, *hump, *head, *mound, *legs]; F = B.Hide(body); mass = [*core, *hump, *head, *mound]
    # pale underside: chin, throat, belly and the inside of the legs, up to a wavy line on the flank
    under = [ball("belly", [0, .12, .02], [1.04, .74, 1.30], W), ball("throat", [0, .655, .62], [.96, .30, .74], W, blend=.06, rotate=[-7, 0, 0]), ball("chest", [0, .40, .40], [.80, .60, .56], W, blend=.08)]
    pale = patches("underside", [*core, *head], under, W, .010, blend=.06)
    FM = Coat([*mass], (0, .42)); PF = Coat(inflate([*core, *head], .010, W), (0, .42))
    # mouth: one broad line round the whole snout, turned up at its ends
    my = lambda a: .800+.045*(abs(a)/100)**2.2-.018*math.sin(math.radians(abs(a)*1.8)); az = np.linspace(-104, 104, 19)
    cutm = lambda c: FM.lay("mouth", [(a, my(a)) for a in az], [.012, *[.021]*5, .021, .012], c, lift=.004, blend=.006, mode="sub")
    lip = FM.lay("lip", [(a, my(a)+.034) for a in np.linspace(-98, 98, 17)], [.012, *[.026]*5, .012], C, lift=-.012, blend=.03)
    # eyes: a big ball in a mound, half lidded, gold with a lying pupil; a ridge over each
    ec, ey = eye_pair(F, (.300, 1.065, .575), 48, 6, .150, .112, .110, 0, IR, C2, "#23331a", (.92, .50), .022, face=.10)
    ridge = [B.lay("brow", F, look((.285, 1.05, .545), 48, 40), [(-.17, -.06), (-.11, .045), (0, .085), (.11, .050), (.17, -.05)], [.014, .026, .030, .026, .014], [-.006, .004, .008, .004, -.006], C2, .016, **m_)]
    # ear drum, fold from the eye down the flank, nostrils
    drum = [grp("drum", [B.spot("rim", F, side(1), (.33, .900), (.150, .165), C3, .012), B.spot("skin", F, side(1), (.33, .900), (.110, .125), "#a5773f", .020)], **m_)]
    fold = [B.lay("fold", F, look((0, .75, .0), 62, 32), [(-.30, .115), (-.18, .120), (.03, .055), (.30, -.035), (.55, -.12)], [.014, .034, .036, .032, .014], [-.012, -.004, -.004, -.006, -.012], C2, .035, **m_)]
    nost = [ball("nostril", R(F.hits([look((.075, .955, .90), 22, 35)(0, 0)])[0][0]), [.040, .028, .050], "#25401a", mode="sub", blend=.010, **m_)]
    # darker blots down the back and bars on the legs, a few low warts
    tp = over; bl = lambda n, x, z, w, l, t: ball(n, [x, .85, z], [w, 1.1, l], C2, rotate=[0, t, 0])
    marks = [patches("back", [*core, *hump], [bl(f"b{i}", *q) for i, q in enumerate(((.10, .12, .15, .24, 20), (.19, .04, .11, .13, -30), (-.13, -.03, .15, .22, -25), (.14, -.24, .15, .19, 5), (-.10, -.36, .12, .19, 30), (-.02, -.44, .09, .11, 0), (-.27, .20, .10, .17, -10), (-.20, .11, .08, .09, 0), (.28, -.10, .08, .13, 30)))], C2, .006, blend=.03)]
    marks += [patches("bars", [x for x in legs if x["name"].startswith(("thigh", "shank"))], [ball(f"bar{sg}{i}", [sg*x, y, z], [.060, .9, .60], C2, rotate=[0, sg*t, 0]) for sg in (1, -1) for i, (x, y, z, t) in enumerate(((.37, .75, -.34, -47), (.50, .75, -.22, -50), (.62, .75, -.12, -54)))], C2, .006, blend=.012)]
    warts = []
    for i, (x, z, s) in enumerate(((.22, .05, .060), (-.24, -.18, .055), (.27, -.12, .045), (-.05, .24, .050), (-.21, .36, .042), (.20, .30, .045), (.02, -.14, .040), (-.18, -.50, .045), (.19, -.40, .050), (-.33, .03, .045))): p, n = F.hits([tp(x, z)]); warts.append(ball(f"wart{i}", R(p[0]-n[0]*s*.18), [s, s, s], C, blend=s*.45))
    skin = [*body, *toes, *webs, *ec, *ridge, *drum, *fold, *marks, *warts, lip, cutm("#2c4a1e"), *nost]
    floor = box("ground", [0, -2, 0], [9, 4, 9], C, mode="sub")
    animal_out(AN+"frog", "c02", "Bright green frog sitting squat, head up, at true size: the body is about seven and a half centimetres. Drawn at twenty times its size inside a shrunk group. Mass: broad low body with an arched back, wide flat head, eyes in mounds of their own; forelegs with the elbows out, hind legs folded in three with long feet. Added: ridge over each eye, fold down the flank, ear drum, darker blots, low warts, toes with knuckles and round pads. Cut: one broad mouth line round the snout, lids, nostrils. Pale throat and belly are the body's own surface a little proud. Mirror: head; the legs differ a little.",
               "frog", ["toad", "tree frog", "froggy"], ["garden"], [("Meat", inflate(core, -.060, "#d9988a"), .6), ("Skin_green", [grp("frog", [*skin, floor])], .45), ("Skin_belly", [grp("under", [pale, cutm("#b8a878"), floor])], .5), ("Obsidian_eyes", ey, .08)],
               {"Meat": "meat", "Skin_green": FUR("skin"), "Skin_belly": FUR("skin"), "Obsidian_eyes": "obsidian"}, .05)
    spot_in(AN+"frog", "c02", (0, 1.215, .47), 1.03, .05)


def fish():
    """Drawn in decimetres: a trout 3.4 long on a turned wooden stand."""
    SI, SI2, WH, BL, BL2, BL3, FI, WD, WD2 = "#b9c6d0", "#93a5b4", "#e3e7e6", "#4a7ba6", "#386590", "#274a6d", "#6d95b5", "#9a6a3c", "#7c5230"
    yb = 1.34; rows = [(1.70, -.035, .055, .060), (1.58, -.025, .125, .100), (1.38, -.010, .200, .145), (1.10, .0, .285, .185), (.72, .010, .355, .212), (.25, .010, .380, .222), (-.22, .005, .345, .195), (-.62, .0, .260, .145), (-.96, .005, .180, .095), (-1.24, .010, .140, .062), (-1.42, .010, .150, .040)]
    def body(c):
        out = []
        for i, f in enumerate((0, 1, -1)): out.append(spl(f"body{i}", [(0, yb+m+f*max(0, h-w*.92), z, w*(1 if f == 0 else .92)) for z, m, h, w in rows], c, .10 if i else 0))
        return out
    base = body(SI); F = B.Hide(base); s1 = side(1)
    # colour fields: blue back with a wavy border, white belly
    top = patches("back", base, [spl("where", [(0, yb+.62, 1.75, .56), (0, yb+.62, 1.1, .50), (0, yb+.66, .55, .52), (0, yb+.62, 0, .48), (0, yb+.54, -.55, .46), (0, yb+.44, -1.1, .40), (0, yb+.42, -1.5, .38)], BL)], BL, .010)
    belly = patches("belly", base, [spl("where", [(0, yb-.52, 1.75, .42), (0, yb-.58, 1.1, .42), (0, yb-.66, .4, .42), (0, yb-.62, -.2, .40), (0, yb-.52, -.8, .36)], WH)], WH, .008)
    # scales: overlapping rows of round-ended plates from the gill cover to the tail, root towards the head
    sc_s, sc_b = [], []; cols = [(.76, 8), (.62, 8), (.48, 8), (.34, 8), (.20, 8), (.06, 8), (-.08, 8), (-.22, 7), (-.36, 7), (-.50, 6), (-.64, 6), (-.77, 5), (-.90, 5), (-1.02, 4), (-1.13, 4), (-1.23, 4)]
    for j, (z, m) in enumerate(cols):
        h = float(np.interp(-z, [-r[0] for r in rows], [r[2] for r in rows])); k = h*2/m
        for i in range(m):
            y = yb+h*.93-(i+(.5 if j % 2 else 1.0)*.8)*k*.93
            if y < yb-h*.93: continue
            f = (y-yb)/h; blue = f > .33+.10*((i+j) % 2); w = max(.075, min(.135, k*1.36)); col = ((BL, BL2)[(i+j) % 2] if f < .72 else BL2) if blue else (WH if f < -.62 else (SI, SI2, "#d2dce3")[(i+2*j) % 3])
            (sc_b if blue else sc_s).extend({**x, **m_} for x in plume(f"scale{j}_{i}_", F, [s1(z+.06, y)], (0, 0, -1), w, .215, .026, col, 5.0, .55, bevel=1))
    # head: gill cover, jaw, mouth, eye
    cover = patches("gill_cover", base, [ball("round", [0, yb-.03, 1.13], [.9, .52, .50], SI), ball("cheek", [0, yb-.04, 1.33], [.9, .32, .30], SI, blend=.05)], "#d3dade", .024, blend=.03)
    slit = [B.lay("slit", F, s1, [(.985, yb+.200), (.895, yb+.12), (.855, yb-.03), (.90, yb-.17), (1.02, yb-.262)], [.012, .020, .024, .022, .012], .004, "#70525c", .010, mode="sub", **m_)]
    plate_l = [B.groove("cover_line", B.Hide(bigger(base, .024)), s1, [(1.20, yb+.175), (1.155, yb+.06), (1.150, yb-.07), (1.21, yb-.17)], [.010, .014, .014, .010], "#8d9aa5", .012, **m_), B.groove("cover_line2", B.Hide(bigger(base, .024)), s1, [(1.150, yb-.08), (1.03, yb-.115), (.94, yb-.13)], [.010, .013, .010], "#8d9aa5", .010, **m_)]
    jaw = [spl("lower_jaw", [(0, yb-.150, 1.20, .100), (0, yb-.150, 1.42, .078), (0, yb-.115, 1.62, .058), (0, yb-.070, 1.735, .042)], WH, .02)]
    mouth = [B.lay("mouth", B.Hide(base+jaw), s1, [(1.76, yb-.045), (1.68, yb-.055), (1.56, yb-.075), (1.42, yb-.115), (1.33, yb-.150)], [.016, .020, .020, .018, .012], .002, "#5b2f36", .006, mode="sub", **m_), box("gape", [0, yb-.048, 1.74], [.3, .022, .16], "#5b2f36", mode="sub", rotate=[10, 0, 0], blend=.006)]
    lip = [B.lay("upper_jaw", F, s1, [(1.70, yb-.015), (1.58, yb-.040), (1.44, yb-.080), (1.35, yb-.120)], [.018, .026, .030, .018], -.012, SI2, .012, **m_)]
    P, N = F.hits([look((.12, yb+.070, 1.43), 74, 6)(0, 0)]); P, N = P[0], N[0]; Me = basis((0, 1, 0), N); Me = np.column_stack([np.cross(unit(V(0, 1, 0)-N*N[1]), N), unit(V(0, 1, 0)-N*N[1]), N]); E = lambda k, **w: put("eye", Me, P, k, **m_, **w)
    rim = E([S("cylinder", "ring", [0, 0, 0], [.146, .048, .138], "#8fa1ae", axis="z", round=.8), S("cylinder", "hole", [0, 0, .03], [.122, .08, .116], "#39434b", axis="z", mode="sub")], blend=.012)
    eyes = [E([ball("iris", [0, 0, -.012], [.124, .118, .084], "#d9b45a"), ball("pupil", [.004, 0, .010], [.074, .078, .064], "#0c0b0c"), ball("light", [.018, .022, .036], [.018, .018, .012], "#f5f5f0")])]
    nost = [ball("nostril", R(F.hits([look((.07, yb+.085, 1.60), 50, 40)(0, 0)])[0][0]), [.022, .020, .034], BL3, mode="sub", blend=.004, **m_)]
    # fins: a thin web with a rib along every ray, the edge scalloped by the ray tips; they taper from root to edge
    def fin(n, root, tips, c, c2, r0=.024, r1=.0125, t=.030, out=.975, **k):
        """root, tips: matching points (z, y) in the fin's own plane x = 0."""
        edge = [tuple(V(a)+(V(p)-V(a))*out) for a, p in zip(root, tips)]
        out_ = [slab_(n+"_web", [root[0], *edge, root[-1]], t/2, c2)]
        for i, (a, p) in enumerate(zip(root, tips)):
            m = V(a)*.5+V(p)*.5+V(.02, 0); out_.append(spl(f"{n}_ray{i}", [(0, a[1], a[0], r0), (0, m[1], m[0], (r0+r1)/2), (0, p[1], p[0], r1)], c, .016))
        return grp(n, out_, **k)
    li = lambda a, b, m, f=1.0: [tuple(V(a)+(V(b)-V(a))*(i/(m-1))**f) for i in range(m)]
    dorsal = fin("dorsal", li((.42, yb+.33), (-.20, yb+.29), 9), [(.36, yb+.50), (.24, yb+.66), (.12, yb+.72), (.01, yb+.715), (-.09, yb+.68), (-.18, yb+.62), (-.26, yb+.555), (-.33, yb+.485), (-.38, yb+.41)], BL2, FI)
    adip = grp("adipose", [spl("fin", [(0, yb+.17, -.86, .034), (0, yb+.27, -.95, .032), (0, yb+.31, -1.05, .020)], BL2)])
    anal = fin("anal", li((-.62, yb-.22), (-.92, yb-.14), 6), [(-.70, yb-.44), (-.80, yb-.475), (-.90, yb-.44), (-.98, yb-.38), (-1.05, yb-.31), (-1.10, yb-.24)], SI2, "#d5dbde")
    pelv = fin("pelvic", li((.03, 0), (-.13, 0), 5), [(-.06, -.27), (-.16, -.30), (-.24, -.265), (-.29, -.21), (-.32, -.14)], SI2, "#d5dbde", at=[.095, yb-.335, .04], rotate=[0, 0, 24], **m_)
    pect = fin("pectoral", li((.0, .05), (.0, -.09), 6), [(-.40, .10), (-.44, .03), (-.43, -.05), (-.39, -.12), (-.31, -.17), (-.21, -.19)], SI2, "#d5dbde", at=[.185, yb-.185, .87], rotate=[0, -26, 12], **m_)
    tail = grp("tail", [grp("lobe", [fin("tail", [(-1.36, .005+.018*i) for i in range(8)], [(-1.70, .0), (-1.74, .075), (-1.80, .155), (-1.86, .235), (-1.92, .315), (-1.95, .385), (-1.93, .440), (-1.84, .450)], BL2, FI, r0=.030, t=.026), spl("edge", [(0, .12, -1.28, .034), (0, .24, -1.52, .032), (0, .42, -1.83, .014)], BL2, .02)], mirror="y")], at=[0, yb+.010, 0])
    # dark flecks on the back and the back fin
    FB = B.Hide(bigger(base, .024)); fleck = [B.spot(f"fleck{i}", FB, look((0, yb, z), a, 0) if False else s1, (z, yb+y), (s, s*.85), BL3, .010, 0, (0, 1, 0), **m_) for i, (z, y, s, a) in enumerate(((1.30, .125, .045, 0), (1.02, .20, .055, 0), (.80, .225, .060, 0), (.56, .27, .055, 0), (.38, .20, .050, 0), (.16, .27, .060, 0), (-.06, .19, .050, 0), (-.24, .235, .055, 0), (-.46, .16, .050, 0), (-.66, .165, .045, 0), (-.86, .09, .042, 0), (.68, .12, .042, 0), (-.30, .10, .040, 0)))]
    fleck += [ball(f"fin_fleck{i}", [0, yb+y, z], [.085, .042, .055], BL3) for i, (z, y) in enumerate(((.20, .56), (.02, .54), (-.12, .50), (.12, .44), (-.04, .42), (.30, .46)))]
    # stand: oval foot with a moulded edge, turned post, a cradle that takes the belly
    foot = [S("cylinder", "foot", [0, .07, 0], [.84, .14, 1.28], WD, round=.25), S("cylinder", "step", [0, .165, 0], [.70, .08, 1.10], WD, round=.4), S("cylinder", "line", [0, .135, 0], [.90, .012, 1.40], WD2, mode="seam", blend=.012)]
    post = [lathe("post", [0, .56, .10], [[.150, -.38], [.150, -.33], [.085, -.27], [.066, -.10], [.090, -.02], [.066, .06], [.075, .22], [.12, .33], [.12, .42]], WD), box("cradle", [0, .985, .10], [.22, .13, .34], WD, round=.6, blend=.03), *[{**x, "mode": "sub"} for x in bigger(base, .004, WD2)]]
    Ls = [("Fish", inflate(base, -.045, "#e39a86"), .6), ("Skin_silver", [grp("silver", [*base, belly, *sc_s, cover, *lip, *jaw, *slit, *plate_l, *mouth, rim]), pelv, pect, anal], .35), ("Skin_blue", [grp("blue", [top, *sc_b, *nost, *slit]), dorsal, adip, tail, *fleck], .4), ("Obsidian_eyes", eyes, .08), ("Wood_stand", [grp("stand", foot+[grp("post", post)])], .7)]
    animal_out(AN+"fish", "c02", "A trout on a turned wooden stand. Drawn in decimetres inside a shrunk group. Mass: a body of oval section, deepest before the back fin, narrow at the root of the tail. Added: scales as overlapping rows of round-ended plates that follow the body, blue on the back and silver on the flank; gill cover, upper and lower jaw, eye in a bony ring; fins as a thin web with a rib along every ray. Cut: gill slit, mouth, nostrils, lines of the gill cover. Mirror: everything but the fins on the middle line; the tail also top to bottom.",
               "fish", ["fishy", "trout", "salmon"], ["harbour"], Ls, {"Fish": "fish", "Skin_silver": FUR("skin"), "Skin_blue": FUR("skin"), "Obsidian_eyes": "obsidian", "Wood_stand": "wood"}, .1)
    spot_in(AN+"fish", "c02", (0, yb+.17, 1.20), .35, .1)


def monkey():
    """Drawn twice life size."""
    C, C2, CB, FA, FB_, LP, HN = "#9a6d43", "#7f5734", "#c9a67c", "#e3b295", "#d69c82", "#b9746a", "#5b463c"
    core = [spl("trunk", [(0, .185, -.235, .185), (0, .33, -.225, .200), (0, .52, -.150, .185), (0, .67, -.075, .150)], C)]
    rest = [ball("belly", [0, .30, -.09], [.35, .38, .30], C, blend=.08), ball("chest", [0, .56, -.03], [.33, .30, .26], C, blend=.08), spl("shoulders", [(0, .715, -.075, .100), (.13, .690, -.065, .088)], C, .06, **m_), spl("neck", [(0, .70, -.05, .125), (.01, .82, .02, .115)], C, .06), ball("rump", [.10, .13, -.27], [.24, .24, .28], C, blend=.05, **m_)]
    limbs = []; at, ro, ln = (.02, .925, .085), (6, 14, -5), .345
    J = {}
    # left hand on the ground between the feet, right hand laid over the knee
    J["armL"] = (V(.175, .680, -.045), V(.262, .420, -.030), V(.150, .125, .235)); J["armR"] = (V(-.175, .680, -.045), V(-.345, .480, -.060), V(-.272, .548, .160))
    J["legL"] = (V(.110, .150, -.200), V(.300, .425, .095), V(.262, .085, .085)); J["legR"] = (V(-.110, .150, -.200), V(-.285, .440, .120), V(-.235, .085, .130))
    for q in "LR":
        s, e, w = J["arm"+q]; up, lo = unit(e-s), unit(w-e); limbs += [B.muscle("upper"+q, s, e, .115, .140, C, .05, long=1.30), spl("fore"+q, [(*(e-up*.015), .054), (*(e+(w-e)*.30), .058), (*(e+(w-e)*.70), .044), (*w, .043)], C, .035), ball("elbow"+q, R(e), [.10, .11, .10], C, blend=.03)]
        h, k, a = J["leg"+q]; limbs += [B.muscle("thigh"+q, h, k, .155, .205, C, .05, long=1.24), spl("shin"+q, [(*k, .066), (*(k+(a-k)*.32), .064), (*(k+(a-k)*.72), .046), (*a, .040)], C, .035), ball("knee"+q, R(k), [.13, .13, .13], C, blend=.03)]
    # tail: from the rump round to the right along the ground, its end curled up
    tp = [(0, .115, -.40, .044), (.10, .055, -.51, .043), (.27, .040, -.52, .040), (.43, .037, -.42, .037), (.52, .036, -.25, .036), (.545, .060, -.09, .035), (.535, .150, .015, .034), (.510, .245, -.010, .032), (.490, .265, -.095, .031), (.480, .205, -.150, .029), (.478, .145, -.110, .026), (.480, .150, -.060, .018)]
    tail = [spl("tail", tp, C, .03)]
    # head: fur hood, bare face with a brow ridge, short muzzle
    h = B.Head(C); h.mass(ball("cranium", [0, .12, -.05], [.86, .80, .94], C), ball("side", [.20, -.10, .06], [.50, .58, .56], C, blend=.10, **m_), ball("crown", [0, .30, .10], [.56, .40, .56], C, blend=.10))
    skull = list(h.coat)
    face = [ball("face", [0, -.04, .235], [.60, .62, .50], FA), spl("brow", [(0, .135, .455, .060), (.13, .150, .425, .068), (.235, .100, .335, .058)], FA, .05, **m_), ball("cheek", [.150, -.150, .330], [.27, .26, .24], FA, blend=.05, **m_), ball("muzzle", [0, -.235, .455], [.385, .320, .370], FA, blend=.07), spl("bridge", [(0, .09, .455, .042), (0, -.04, .500, .044), (0, -.130, .575, .046)], FA, .045), ball("chin", [0, -.365, .400], [.240, .160, .240], FA, blend=.05),
            ball("socket", [.128, .035, .500], [.190, .130, .130], FA, mode="sub", blend=.05, **m_)]
    FF = B.Hide(face); ec, ey = eye_pair(FF, (.128, .030, .40), 14, 2, .072, .052, .046, 4, "#a9682f", FB_, "#2a1712", (.62, .66), .012, face=.55)
    ey = ey; mk = [B.lay("nose_wing", FF, front, [(.018, -.120), (.050, -.140), (.058, -.170)], [.018, .022, .014], .0, FA, .015, **m_), B.lay("nostril", FF, front, [(.014, -.150), (.032, -.160), (.046, -.182)], [.010, .013, .010], .006, "#5a2f2a", .004, mode="sub", **m_),
        B.lay("upper_lip", FF, front, [(0, -.262), (.07, -.258), (.13, -.250)], [.020, .020, .011], -.006, FB_, .015, **m_), B.lay("lower_lip", FF, front, [(0, -.312), (.06, -.306), (.115, -.285)], [.022, .020, .011], -.006, FB_, .015, **m_)]
    FL = B.Hide(face+mk); mk.append(B.groove("mouth", FL, front, [(-.170, -.225), (-.13, -.262), (-.06, -.286), (0, -.288), (.06, -.286), (.13, -.262), (.170, -.225)], [.010, .013, .014, .014, .014, .013, .010], "#5a2f2a", .014))
    mk += [B.groove(f"cheek_fold{i}", FF, front, p, [.010, .016, .010], FB_, .010, blend=.018, **m_) for i, p in enumerate(([(.060, -.085), (.105, -.150), (.165, -.205)], [(.055, .010), (.095, -.040), (.160, -.055)]))]
    ears = grp("ears", [ball("shell", [0, 0, 0], [.13, .270, .215], FA), ball("bowl", [.050, .010, .020], [.090, .185, .140], FB_, mode="sub", blend=.015), ball("inner", [.004, -.010, .030], [.050, .090, .040], FA, blend=.012)], at=[.435, -.010, -.030], rotate=[0, -30, -10], blend=.02, **m_)
    hF = B.Hide(skull+[{**x} for x in face]); vf = look((0, 0, .05), 0, 0); hs_ = side(1); hood = []
    # big locks: a parted fringe over the brow and long whiskers down the cheeks that hide the border of the face
    vt = look((0, .15, .1), 0, 42); hood += [B.lock(f"fringe{i}", hF, vt, pts, r, C, .30, .015, .035, **m_) for i, (pts, r) in enumerate((([(.050, .44), (.075, .27), (.045, .08)], .095), ([(.150, .42), (.190, .25), (.215, .06)], .100), ([(.250, .36), (.300, .20), (.350, .02)], .095)))]
    hood += [{**x, **m_} for x in soft("whisker", hF, look((.2, -.05, .1), 58, 0), [(.02, .20, .115, -.20), (.02, .04, .110, -.24), (-.02, -.12, .115, -.23), (-.03, -.26, .150, -.16)], .072, C, .55, .7)]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(skull, at, ro, ln); sk[0]["blend"] = .05
    coat = [*core, *rest, *limbs, *sk]; F = B.Hide(coat); FU = B.Hide([*core, *rest]); tf = []
    # pale front as a proud patch, its lower edge in tufts
    pale = patches("front", [*core, *rest], [ball("a", [0, .54, .06], [.25, .44, .26], CB), ball("b", [0, .32, .06], [.23, .40, .30], CB), ball("top", [0, .745, .10], [.22, .22, .30], CB)]+[ball(f"lock{i}", [sg*x, y, .10], [.050, .150, .30], CB, rotate=[0, 0, sg*r_]) for sg in (1, -1) for i, (x, y, r_) in enumerate(((.045, .735, 8), (.105, .690, 22), (.128, .600, 14), (.126, .490, 8), (.122, .370, 5), (.112, .250, -10)))], CB, .006, blend=.012)
    for sg, q in ((1, "L"), (-1, "R")):
        s, e, w = J["arm"+q]; ax = unit(w-e); T_ = Tube([[*s, .05], [*e, .054], [*w, .038]], (0, 0, 1))
        for i, (u, a) in enumerate(((.49, 205), (.53, 160))): p, n = T_.on(u, a, -.012); d = V(0, -.055, 0)+n*.022; tf.append(spl(f"elbow{q}{i}", [(*p, .030), (*(p+d*.5), .024), (*(p+d*1.05), .010)], C, .02))
        tf += soft("flank"+q, F, side(sg), [(-.20, .60, -.06, -.13), (-.30, .46, -.05, -.13), (-.36, .30, -.03, -.13)], .050, C, .30, .7)
    tf += soft("back", F, back, [(-.09, .66, -.01, -.15), (.09, .64, .01, -.15), (0, .54, 0, -.16), (-.12, .42, -.01, -.15), (.12, .41, .01, -.15)], .055, C, .22, .7)
    # hands and feet: real fingers with a thumb; the feet grip like hands
    from types import SimpleNamespace as NS
    def hand(n, q, w, fwd, palm, l, pose, nail=True):
        h = NS(f=False, b=.92, hand_={q: (V(w), basis(fwd, palm), l, dict(pose=pose))}); return {**Person.hand(h, q, FB_, blend=.008)[0], "name": n}
    skin = [hand("hand_l", "L", J["armL"][2]+V(-.004, -.045, .010), (-.05, -.42, .90), (-.10, -.92, -.38), .205, "open"), hand("hand_r", "R", J["armR"][2]+V(.004, -.004, .010), (.12, -.52, .84), (-.02, -.85, -.52), .200, "rest")]
    for q, sg, yaw in (("L", 1, 16), ("R", -1, 10)):
        a = J["leg"+q][2]; M = rot((0, sg*yaw, 0)); f = M@V(0, -.10, 1); fo = hand("foot_"+q.lower(), "R" if sg > 0 else "L", a+M@V(0, -.040, -.005), f, (0, -1, -.10), .275, "flat"); skin.append(grp("foot"+q, [fo, ball("heel", R(a+M@V(0, -.040, -.030)), [.085, .085, .11], FB_, blend=.025, rotate=[0, sg*yaw, 0])]))
    skin += [ball("seat_pad", [.055, .045, -.36], [.085, .10, .07], "#c98677", rotate=[-25, 20, 0], **m_)]
    fl = box("ground", [0, -2, 0], [9, 4, 9], C, mode="sub")
    animal_out(AN+"monkey", "c02", "Brown monkey sitting with its knees drawn up, one hand on the ground, the other over its knee, the long tail curled up beside it. Drawn at twice life size inside a shrunk group. Mass: leaning trunk, limbs from joint to joint with elbow, knee and heel; round skull in a hood of fur. Bare skin is a layer of its own: face with brow ridge, short muzzle and lips, round ears, hands and feet with four fingers and a thumb. Cut: lids, nostrils, mouth, ear bowls. Added: large tufts at cheek, fringe, elbow, flank and back, a pale front. Mirror: head; the pose is not.",
               "monkey", ["chimp", "chimpanzee", "ape", "macaque"], ["forest"], [("Meat", inflate(core, -.040, "#a8443c"), .6), ("Fur_brown", [grp("coat", [*coat, *tail, *tf, H("Hood", hood, blend=.01)])], .85), ("Fur_pale", [pale], .85), ("Skin_face_hands", [H("Face", [*face, *mk, *ec, ears]), grp("limbs", [*skin, fl])], .55), ("Obsidian_eyes", [H("Eyes", ey)], .08)],
               {"Meat": "meat", "Fur_brown": FUR(), "Fur_pale": FUR(), "Skin_face_hands": "skin", "Obsidian_eyes": "obsidian"}, .5)
    w = V(at)+rot(ro)@(V(0, .23, .02)*ln); spot_in(AN+"monkey", "c02", w, .84*ln, .5, [math.sin(math.radians(ro[1])), 0, math.cos(math.radians(ro[1]))])


# ================================================================ people: painted figures of the family of the man, girl and boy
from redo01 import dressed, torso_part, button, patch_on, shoes, collar, swept, hs
def adult_head(c, eye, lip, sex="f", nose=1.0, nose_w=1.0, wide=1.0, jaw=1.0, chin=1.0, smile=1.0, lash=1.0, age=0.0, look_=(0, 0), lips=1.0, dark="#33211a"):
    """A bald adult head in head units (chin y 0, crown y 1, nose along z), lidded eyes as the children have -> (shapes, SDF of the plain skull, z(x, y))."""
    f = sex == "f"; w = wide*(.97 if f else 1); j = jaw*(.93 if f else 1.06)
    m = [ball("cranium", [0, .650, -.075], [.680*w, .70, .83], c), ball("face", [0, .455, .080], [.590*w, .78, .620], c, blend=.08), ball("jaw", [0, .205, .095], [.480*j, .350, .470], c, blend=.08), ball("chin", [0, .062, .270], [.185*j*(1 if f else 1.15), .130, .150*chin], c, blend=.055),
         ball("cheekbone", [.160*w, .365, .220], [.215, .190, .205], c, blend=.06, **m_), ball("muzzle", [0, .222, .300], [.250, .190, .160], c, blend=.055), ball("socket", [.140*w, .505, .450], [.225, .145, .130], c, mode="sub", blend=.05, **m_)]
    if not f: m += [ball("jaw_corner", [.185*j, .205, .030], [.130, .180, .240], c, blend=.06, **m_)]
    if f: m += [ball("cheek", [.150*w, .290, .235], [.230, .230, .200], c, blend=.07, **m_)]
    if age: m.append(ball("cheek_hollow", [.235*w, .240, .280], [.12, .24, .09*age], c, mode="sub", blend=.08, **m_))
    skull = list(m); F = SDF(skull); z = lambda x, y: float(F.hits([[x, y, 1.5]], [[0, 0, -1]])[0][0, 2]); zt = z(0, .335)
    br = .010 if f else .024
    m.append(spl("brow_ridge", [(.045, .575, z(.045, .575)-.020, br*.8+.006), (.120*w, .600, z(.12*w, .60)-.020, br+.006), (.215*w, .585, z(.215*w, .585)-.022, br*.7+.006)], c, .035, **m_))
    m += [spl("bridge", [(0, .560, z(0, .56)-.030, .028), (0, .470, z(0, .47)-.006+.010*nose, .027), (0, .390, z(0, .39)+.020*nose, .030)], c, .032), ball("tip", [0, .336, zt+.040*nose], [.090*nose_w, .078, .084], c, blend=.028), ball("wing", [.038*nose_w, .322, zt+.014], [.056*nose_w, .054, .064], c, blend=.015, **m_),
          ball("nostril", [.022*nose_w, .298, zt+.036*nose], [.024*nose_w, .016, .034], shade(c, .45), mode="sub", **m_)]
    ex, ey = .140*w, .497; ez = z(ex, ey); A_, Bu, Bl = .069, .036, .029; D = V(.166, .130, .124)/2; zc = -.044
    zs = lambda x, y, g: zc+(D[2]+g)*math.sqrt(max(0, 1-(x/(D[0]+g))**2-(y/(D[1]+g))**2)); up = lambda x: Bu*math.sqrt(max(0, 1-(abs(x)/A_)**2.2))
    half_ = lambda n, b, y: grp(n, [ball("o", [0, 0, .06], [2*A_, 2*b, .4], dark), box("half", [0, y, 0], [1, 1, 1], dark, mode="intersect")])
    kids = [ball("lid", [0, 0, zc], R(2*(D+.010)), c, blend=.016), grp("opening", [half_("upper", Bu, .5), half_("lower", Bl, -.496)], mode="sub"), ball("white", [0, 0, zc], R(2*D), "#f4efe6")]
    X = np.linspace(-1, 1, 9)*A_; lashes = [fine("lash", [spl("line", [(x*1.03, up(x)+.001, zs(x, up(x), .011), r*(1+.45*lash*(x > -.03))) for x, r in zip(X, (.0038, .0046, .0055, .0062, .0066, .0068, .0068, .0060, .0044))]+([(A_*1.15, .012, zs(A_, 0, .010)-.010, .0046)] if lash > .5 else []), dark)], 4)]
    crease = fine("crease", [spl("line", [(x*1.04, up(x)+.017, zs(x*.98, min(up(x)+.015, D[1]*.9), .010)-.001, r) for x, r in zip(X[1:-1], (.0030, .0036, .0040, .0042, .0042, .0038, .0030))], shade(c, .72), 0)], 5)
    iris = lambda n, r, g, col, at=(0, 0): grp(n, [ball("shell", [0, 0, zc], R(2*(D+g)), col), S("cylinder", "disc", [at[0], at[1], 0], [2*r, .5, 2*r], col, axis="z", mode="intersect")])
    E = lambda sg: put("eye_l" if sg > 0 else "eye_r", rot((0, sg*13, 0)), [sg*ex, ey, ez-.004], [*[({**k} if sg > 0 else flip(k)) for k in [*kids, {**crease, "mode": "sub"}, *lashes]],
        *[iris(n, r, g, col, (look_[0]-sg*.006+dx, look_[1]+.002+dy)) for n, r, g, col, dx, dy in (("iris_rim", .0405, .0018, shade(eye, .45), 0, 0), ("iris", .0345, .0029, eye, 0, 0), ("pupil", .0185, .0041, "#120c0a", 0, 0), ("light", .0085, .0056, "#ffffff", -.012, .014))]], blend=.004)
    m += [E(1), E(-1)]
    F2 = SDF(skull); wd = .090+.008*smile; u = .022*smile; y0 = .205; y = lambda x: y0+u*(x/wd)**2-.004*math.cos(math.pi*x/wd); Z = lambda x, yy: float(F2.hits([[x, yy, 1.5]], [[0, 0, -1]])[0][0, 2])
    m += [spl("upper_lip", [(x, y(x)+h*lips, Z(x, y(x)+h*lips)-d, r*lips) for x, h, d, r in ((0, .012, .008, .0150), (.028, .016, .008, .0160), (.060, .010, .009, .0130), (wd-.004, .002, .008, .0092))], lip, .012, **m_), spl("lower_lip", [(x, y(x)-h*lips, Z(x, y(x)-h*lips)-d, r*lips) for x, h, d, r in ((0, .018, .010, .0200), (.034, .016, .010, .0182), (.066, .009, .010, .0130), (wd-.006, .001, .009, .0092))], lip, .012, **m_)]
    G = SDF(m[:len(skull)]+m[-2:]); m.append({**fine("mouth_line", [spl("line", [(x, y(x), float(G.hits([[x, y(x), 1.5]], [[0, 0, -1]])[0][0, 2])+.0005, .0056) for x in np.linspace(0, wd+.006, 7)], shade(lip, .42), 0, **m_)], 3), "mode": "sub"})
    m += [ball("corner", [wd+.014, y(wd)+.004, Z(wd+.012, y(wd))+.007], [.022, .036, .020], c, mode="sub", blend=.022, **m_)]
    if age: m += [spl("smile_line", [(.074, .325, Z(.074, .325)+.010, .012), (.112, .270, Z(.112, .27)+.0075, .013), (.128, .205, Z(.128, .205)+.009, .011)], c, .014, mode="sub", **m_), spl("under_eye", [(.085, .435, Z(.085, .435)+.010, .011), (.140, .420, Z(.14, .42)+.009, .012), (.195, .435, Z(.195, .435)+.010, .011)], c, .012, mode="sub", **m_)]
    m.append(grp("Ear", [ball("shell", [0, 0, 0], [.082, .215, .145], c), ball("bowl", [.036, .014, .014], [.052, .125, .080], shade(c, .82), mode="sub", blend=.013), ball("tragus", [.018, -.010, .060], [.034, .048, .032], c, blend=.012), ball("lobe", [-.002, -.088, .022], [.050, .064, .062], c, blend=.015)], at=R([.313*w, .455, -.030]), rotate=[0, -23, -8], blend=.015, **m_))
    return m, F, z
def adult_brows(c, z, th=1.0, tilt=0, y=0):
    return fine("Brows", [spl("eyebrow", [(x, .588+y+h+q*tilt*.01, z(x, .588+y+h)+.003, r*th) for x, h, q, r in ((.052, .000, -2, .0085), (.092, .017, -1, .0125), (.145, .025, 0, .0125), (.195, .015, 1, .0090), (.232, -.004, 1, .0042))], c, 0, **m_)], 3)
def people_out(d, cand, about, what, aka, lay, up=0):
    save(d, cand, about, T("figurine", aka, {n: {"material": "ceramic", "finish": ["painted"]} for n in lay}, setting=["home"], depicts=what), [L(n, [grp("Figure", k, at=[0, up, 0])], .25) for n, k in lay.items()])

def woman():
    SK, LIP, TOP, TD, SKT, SD, SHO, SO, HA, HL = "#e3ab86", "#c2604f", "#dca63c", "#a87a22", "#2f7d7c", "#205a5b", "#a85f38", "#5a3420", "#8a4326", "#9d5231"
    P = Person(1.62, "f", 1.0, head_size=1.04, pelvis=dict(at=(.022, 0), drop=.010, rot=(0, -6, 6)), chest=(-3, 5, -5), head=(-2, 12, 5),
               feet=dict(R=dict(at=(-.110, .042), yaw=-24, heel=4), L=dict(at=(.072, -.020), yaw=10, heel=4)), knees=dict(R=(-.45, 0, 1), L=(.05, 0, 1)),
               hands=dict(L=dict(at=(.262, .965, -.045), fwd=(-.20, -.30, .93), palm=(-.95, -.10, -.24), pose="flat"), R=dict(at=(-.292, .775, .085), fwd=(.06, -1, .22), palm=(1, .0, -.30), pose="rest")), elbows=dict(L=(1, .1, -.75), R=(-.55, -.2, -1)))
    P.report(); k = P.k; head, HF, z = adult_head(SK, "#5d7a45", LIP, "f", nose=.90, nose_w=.92, smile=1.1, lash=1, lips=1.12, look_=(.004, 0))
    AR, LG = [x*k*.90 for x in (.050, .049, .041, .042, .029)], [x*k for x in (.088, .078, .055, .057, .035)]
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *[x for x in P.torso(SK, 0) if x["name"][:4] == "Ches"]]
    for q in "LR": skin += [P.arm_tube(q, 0, AR).shape("arm"+q, SK, .02), *P.hand(q, SK), P.leg_tube(q, 0, LG).shape("leg"+q, SK, 0)]
    neckl = Coat([*P.neck(SK), *P.torso(SK, 0)[:1]], (P.J["neck"][0], P.J["neck"][2]-.02)); yn = P.on("chest", (0, .436, 0))[1]
    skin += [fine("Chain", [neckl.lay("chain", [(a, yn-.022-.042*math.cos(math.radians(a))) for a in np.linspace(-95, 95, 11)], .0021, "#d9b252", .0004)], 5), ball("pendant", R(neckl.at(0, yn-.072, .004)[0][0]), [.012, .016, .009], "#d9b252")]
    # flat shoes with a low heel, open over the instep, a strap round the ankle
    shoe = []
    for q, m in (("L", 1), ("R", -1)):
        o, M = P.foot_[q]; bd = lambda g, c: [ball("heel", [0, .044, -.028], [.078+2*g, .080, .090+2*g], c), spl("vamp", [(0, .040, .02, .033+g), (m*.002, .040, .075, .036+g), (m*-.001, .037, .125, .036+g), (m*-.004, .030, .172, .025+g), (m*-.005, .026, .194, .014+g)], c, .02), ball("tread", [m*.003, .030, .118], [.088+2*g, .058, .130+2*g], c, blend=.02)]
        cut_ = box("ground", [0, .506, .05], [1, 1, 1], SHO, mode="intersect"); t = P.leg_tube(q, 0, LG)
        shoe.append(put("Shoe"+q, M, o, [grp("upper", [*bd(0, SHO), ball("mouth", [0, .105, .040], [.066, .090, .170], shade(SHO, .6), mode="sub"), cut_]), grp("sole", [*bd(.004, SO), box("slab", [0, .006, .05], [1, .012, 1], SO, mode="intersect")]), box("heel_block", [0, .010, -.034], [.050, .036, .046], SO, round=.2)], size=round(k*.95, 5)))
        skin.append(put("Foot"+q, M, o, [spl("foot", [(0, .085, -.008, .036), (0, .066, .045, .032), (0, .050, .105, .029), (0, .036, .150, .022)], SK, .01), ball("heel", [0, .052, -.026], [.060, .080, .070], SK, blend=.02)], size=round(k*.95, 5), blend=.015))
        shoe += [t.band("strap"+q, .955, .013, .0045, SHO, round=.5), ball("strap_buckle"+q, R(t.on(.955, 90*m, .004)[0]), [.010, .014, .014], "#d9b252")]
    # top: a soft knitted shirt tucked in, wide neck, sleeves to just over the elbow
    body = [x for x in P.torso(TOP, .010, waist=.95) if x["name"][:4] != "delt"]; body = [{**x, "children": [y for q in x["children"] for y in (({k_: v_ for k_, v_ in q.items() if k_ != "mirror"}, {**flip({k_: v_ for k_, v_ in q.items() if k_ != "mirror"}), "name": q["name"]+"_"}) if "mirror" in q else (q,))]} for x in body]; body[0]["children"].append(ball("front", R(V(0, .205, .078)*k), R(V(.215, .140, .128)*k), TOP, blend=.05)); W = P.J["waist"]; wy = W[1]-.004; C_ = Coat(body, (W[0], W[2])); arms = []; sl = [x*k for x in (.060, .062, .054, .052, .047)]
    F_ = [(.30, 60, 240, .013, .12), (.52, 100, 270, .014, .06), (.70, 100, 262, .013, -.06), (.84, 90, 250, .011, .05)]; ends = []
    for q in "LR":
        full = P.arm_tube(q, 0, sl); t = Tube([full.at(u) for u in (0, .17, .34, .50, .64)], full.ref); e = t.at(1); d = t.dir(1)
        arms += [t.shape("sleeve"+q, TOP, .022), *[t.ring(f"fold{q}{i}", u, w, TOP, a0, a1, lift=-w*.62, slant=s_, m=5, fade=True, blend=w*1.1) for i, (u, a0, a1, w, s_) in enumerate(F_)]]
        ends += [rod("end"+q, e[:3], e[:3]+d*.14, e[3]*1.6, TOP, mode="sub"), rod("hem"+q, e[:3]-d*.022, e[:3]+d*.001, e[3]+.0035, TOP, round=.4), rod("bore"+q, e[:3]-d*.028, e[:3]+d*.06, e[3]-.007, shade(TOP, .5), mode="sub")]
    neck = lambda c, g=0, **w: put("neck", P.chest_[1]@rot((14, 0, 0)), P.on("chest", (0, .388, .030)), [ball("scoop", [0, 0, 0], [.196+2*g, .120+2*g, .185+2*g], c)], **w)
    folds = [softfold(C_, f"tuck{i}", p, w, TOP, .13) for i, (p, w) in enumerate((([(-18, wy+.012), (-24, wy+.060), (-36, wy+.115), (-50, wy+.150)], .016), ([(14, wy+.012), (24, wy+.055), (42, wy+.100), (58, wy+.125)], .017), ([(56, wy+.012), (64, wy+.060), (82, wy+.110), (94, wy+.140)], .016), ([(-58, wy+.012), (-68, wy+.055), (-82, wy+.095), (-94, wy+.12)], .016), ([(-3, wy+.012), (2, wy+.055), (-2, wy+.100), (-8, wy+.13)], .013), ([(150, wy+.012), (160, wy+.07), (176, wy+.13)], .016), ([(214, wy+.012), (206, wy+.06), (198, wy+.12)], .015)))]
    waist_cut = put("tucked", P.pelvis_[1], [W[0], wy, W[2]], [box("cut", [0, -.5, 0], [1.2, 1, 1.2], TOP)], mode="sub")
    top = grp("Top", [*body, *arms, *folds, neck(TOP, 0, mode="sub"), *ends, waist_cut]); shell = [*body, *[x for x in arms if x["name"][:6] == "sleeve"]]
    trim = grp("Neckband", [*bigger(shell, .0035, TOP), neck(TOP, .012, mode="intersect"), neck(TD, .0, mode="sub")])
    # skirt: A-line to the knee, a waistband, a few deep soft folds that swing with the hip
    pc, Mp = P.pelvis_; hem = .475; sk_ = skirt("Folds", SKT, (W[0]-.002, wy-.012, W[2]+.004, .126, .098), (pc[0]-.004, hem-.025, pc[2]+.034, .240, .212), folds=12, r=(.016, .044), ease=.72, seed=9, depth=.022, under=SD, inner=.038, blend=.040, drift=8,
        press=[ball("hip_l", R(P.J["hipL"]+V(.022, .010, -.004)), [.205, .28, .215], SKT), ball("hip_r", R(P.J["hipR"]+V(-.022, .010, -.004)), [.205, .28, .215], SKT), ball("thigh_r", R(P.J["hipR"]*.45+P.J["kneeR"]*.55+V(0, 0, .010)), [.17, .36, .19], SKT)], press_blend=.07, mids=(.30, .65)); sk_["children"].append(box("level", [0, hem+1, 0], [3, 2, 3], SD, mode="intersect"))
    band = put("Waistband", Mp, [W[0], wy, W[2]+.003], [S("cylinder", "band", [0, 0, 0], [.306, .044, .244], SKT, round=.35), S("cylinder", "line", [0, -.014, 0], [.40, .003, .40], SD, mode="seam", blend=.003), ball("button", [.030, 0, .121], [.014, .014, .010], "#d9b252")])
    # hair: parted on her left, thick waves to the shoulder, each lock a tapering spline on an envelope
    E = Env(ax=.385, az=.455, zc=-.070, yc=.62, top=.440, flare=.06); hp = .105
    cap = [ball("cap", [0, .655, -.080], [.750, .795, .900], HA), ball("nape", [0, .38, -.215], [.62, .62, .52], HA, blend=.08), ball("face_cut", [.015, .375, .450], [.590, .870, .760], HA, mode="sub", blend=.02), box("low", [0, -.36, 0], [2, 1, 2], HA, mode="sub", blend=.02)]
    lk = []
    for i, az in enumerate((74, 98, 122, 146, 169, 191, 214, 238, 262, 286)):
        w = 1+.10*(-1)**i; tip = (.02, -.05, .03, -.03, -.06, -.02, -.055, .02, -.04, .01)[i]; s_ = 1 if i % 2 else -1; p0 = V(hp, 1.045, .10-.28*min(1, i/4 if i < 5 else (9-i)/4))
        lk.append(spl(f"lock{i}", [(*p0, .046), (*E(az, .92), .076), (*E(az+4*s_, .70, .008), .092*w), (*E(az-5*s_, .45, .014), .100*w), (*E(az+6*s_, .20+tip, .030), .098*w), (*E(az-4*s_, -.02+tip, .010), .080*w), (*E(az+5*s_, -.17+tip, .050), .046), (*E(az+14*s_, -.215+tip, .110), .013)], HL if i % 2 else HA, .008))
    front_ = [*[spl("fringe_"+n_, pts_, c_, .012) for n_, pts_, c_ in (("r", [(hp, 1.00, .235, .040), (-.045, .950, .330, .058), (-.165, .825, .350, .064), (-.262, .660, .300, .062), (-.312, .480, .235, .052), (-.330, .330, .200, .018)], HA), ("l", [(hp+.012, 1.00, .235, .038), (.190, .900, .320, .054), (.270, .740, .300, .060), (.318, .560, .235, .056), (.335, .400, .195, .020)], HL))], spl("sweep1", [(hp, 1.03, .17, .044), (-.05, 1.00, .275, .068), (-.205, .870, .305, .076), (-.315, .680, .235, .076), (-.372, .470, .160, .074), (-.350, .250, .165, .072), (-.395, .040, .150, .064), (-.360, -.110, .175, .042), (-.300, -.170, .215, .013)], HL, .006),
              spl("sweep2", [(hp, 1.05, .07, .046), (-.12, 1.03, .160, .074), (-.290, .880, .180, .080), (-.385, .680, .115, .080), (-.420, .460, .060, .080), (-.400, .230, .050, .078), (-.445, .010, .040, .068), (-.410, -.140, .060, .044), (-.350, -.215, .100, .013)], HA, .006),
              spl("side1", [(hp+.012, 1.03, .17, .042), (.210, .945, .265, .064), (.310, .770, .250, .074), (.365, .550, .170, .074), (.350, .320, .165, .072), (.395, .100, .150, .066), (.365, -.080, .165, .046), (.300, -.165, .205, .013)], HA, .006),
              spl("side2", [(hp+.012, 1.045, .06, .044), (.265, .950, .140, .072), (.385, .740, .110, .080), (.420, .500, .060, .080), (.400, .260, .055, .078), (.445, .040, .045, .068), (.415, -.120, .060, .046), (.360, -.200, .100, .013)], HL, .006)]
    hair = [P.headgrp("Hair", [*cap, *lk, *front_]), P.headgrp("Brows", [adult_brows("#6b3823", z, .85, .3)])]
    lay = {"Ceramic": [grp("Skin", skin), *shoe], "Ceramic_hair": hair, "Ceramic_top": [top, trim], "Ceramic_skirt": [sk_, band]}
    people_out(PE+"woman_figure", "c02", "Painted figurine of a woman standing with her weight on one leg, one hand on her hip: mustard knitted top with a wide neck, tucked into a teal A-line skirt to the knee, brown strap shoes, wavy auburn hair to the shoulder from a side parting. Mass: a posed body, every garment that body a little larger; the skirt an oval cone pushed out by hips and thigh. Cut: neck, sleeve ends, hollow skirt, lids, mouth, shoe openings. Added: folds at sleeve and waist, deep skirt folds, big overlapping locks, necklace. Not mirrored: the pose is not.",
               "woman", ["woman", "lady", "mom", "mum", "woman figure"], lay, .010)
    a = P.on("head", (0, .660, -.085))+V(0, .010, 0); f_ = P.head_[1][:, 2]; spot(PE+"woman_figure", "c02", a, .96*P.hs, [f_[0], 0, f_[2]])


def doctor():
    SK, LIP, CO, CD, SHT, SHD, TIE, TI2, TR, TRD, SH, HA, HG, ST, SM = "#dca17c", "#bd7763", "#f3f3ef", "#b9bfc6", "#8fb7dc", "#6d95bb", "#8c2f3f", "#6d2230", "#4a4f5a", "#343842", "#5e3a26", "#4a3b33", "#8d857d", "#2d3440", "#c3c8ce"
    P = Person(1.72, "m", 1.07, head_size=1.05, pelvis=dict(at=(.0, 0), drop=.006, rot=(0, -4, 2)), chest=(0, -6, -1), head=(3, -9, -2),
               feet=dict(L=dict(at=(.110, -.015), yaw=16), R=dict(at=(-.125, .040), yaw=-20)), knees=dict(L=(.15, 0, 1), R=(-.25, 0, 1)),
               hands=dict(L=dict(at=(.200, .915, .120), fwd=(-.20, -.95, .10), palm=(-.6, .1, -.7), pose="rest"), R=dict(at=(-.268, 1.090, .275), fwd=(.10, .26, .95), palm=(.30, .92, -.20), pose="open")), elbows=dict(L=(.75, -.1, -1), R=(-.45, -.8, -.5)))
    P.report(); k = P.k; head, HF, z = adult_head(SK, "#4f6f86", LIP, "m", nose=1.12, nose_w=1.12, wide=1.03, jaw=1.03, smile=.9, lash=.2, age=.7, lips=.82)
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *P.hand("R", SK), rod("wrist_l", P.J["wristL"]+V(.010, .05, -.02), P.J["wristL"]+V(-.012, -.055, .006), .029, SK, round=1)]
    # round glasses
    ex, ey = .140*1.03, .497; gz = z(ex, ey)+.052; GL = "#2a2320"; rim = lambda sg: grp(f"rim{sg}", [cyl("o", [0, 0, 0], .098, .020, GL, axis="z", round=.4), cyl("i", [0, 0, 0], .083, .1, GL, axis="z", mode="sub")], at=R([sg*ex, ey-.006, gz]), rotate=[0, sg*10, 0])
    skin.append(P.headgrp("Glasses", [rim(1), rim(-1), fine("bridge", [spl("b", [(-.052, .515, gz+.012, .0085), (0, .530, gz+.020, .0085), (.052, .515, gz+.012, .0085)], GL)], 3), fine("temple", [spl("t", [(ex+.094, .515, gz-.020, .0085), (.292, .520, .22, .0085), (.330, .520, .04, .0085), (.336, .480, -.065, .0075)], GL, 0, **m_)], 3)]))
    # shirt, tie
    from redo10 import poly
    N0 = P.on("chest", (0, .37, 0)); body = torso_part(P, SHT, .012, ("Chest", "Waist", "Pelvis")); Fs = Coat(body, (0, 0)); shirt = [grp("Shirt", [*body, hs("tail", (0, .93, 0), (0, -1, 0), SHD), *[stitch(Fs, f"placket{a}", [(a, y) for y in np.linspace(.97, 1.33, 6)], .0022, SHD) for a in (-11, 11)]]), over_("Collar", [*body, *P.neck(SHT, .007)], [*[poly(f"leaf{sg}", [(N0[0]+sg*x_, y_) for x_, y_ in ((.006, 1.432), (.050, 1.338), (.084, 1.366), (.074, 1.462), (.030, 1.450))], -.02, .4, SHT) for sg in (1, -1)], box("stand", [0, 1.436, -.06], [.24, .050, .26], SHT, rotate=[8, 0, 0])], .0075, SHT, .004)]
    ty = P.on("chest", (0, .366, 0))[1]; tx = P.on("chest", (0, .366, 0))[0]
    from redo10 import poly
    tie = [over_("Tie", body, [poly("blade", [(tx-.017, ty-.012), (tx+.017, ty-.012), (.036, 1.03), (.002, .985), (-.032, 1.03)], -.05, .4, TIE)], .011, TIE, .006), over_("Stripes", body, [grp("clip", [grp("bars", [box("bar", [0, 0, .1], [.2, .010, .6], TI2)], at=[0, 1.19, 0], rotate=[0, 0, 32], repeat=lin(1, 9, 1, 0, .042, 0)), poly("blade", [(tx-.0165, ty-.012), (tx+.0165, ty-.012), (.0355, 1.03), (.002, .986), (-.0315, 1.03)], -.05, .4, TI2, mode="intersect")])], .0118, TI2, .002)]
    kn = Fs.at(0, ty-.004, .008)[0][0]; tie.append(grp("Knot", [box("knot", [0, 0, 0], [.040, .036, .026], TIE, cone=0, round=.45), box("s1", [.030, -.004, 0], [.030, .08, .08], TIE, rotate=[0, 0, -16], mode="sub"), box("s2", [-.030, -.004, 0], [.030, .08, .08], TIE, rotate=[0, 0, 16], mode="sub")], at=R(kn), rotate=[-14, 0, 0]))
    # trousers, belt, shoes
    legs = torso_part(P, TR, .012, ("Pelvis", "Waist")); lk = []; fl = [(.42, 100, 260, .013, .03), (.49, 110, 250, .014, -.03), (.55, -60, 70, .012, .03), (.88, -80, 90, .014, .02), (.925, 60, 250, .013, -.02)]
    for q in "LR":
        t, a = dressed(P, q, TR, [x*k for x in (.100, .090, .073, .070, .068)], .002, "leg", fl); lk += a; lk += [t.band("hem"+q, .968, .030, .0030, TR, round=.3), spl("crease"+q, [[*t.on(u, 0, -.0030)[0], .0100] for u in np.linspace(.20, .92, 6)], TR, .008)]
    trousers = [*legs, *lk, hs("waist", (0, .985, 0), (0, 1, 0), TR), P.belt(torso_part(P, SH, .016, ("Pelvis", "Waist")), "#3d271b", .034, .034, .006)]; bz = Coat(legs, (0, 0)).frame(0, P.pelvis_[0][1]+.034, .014)
    trousers.append(grp("buckle", [box("o", [0, 0, 0], [.044, .038, .010], "#c8ccd0", round=.3), box("i", [0, 0, 0], [.027, .021, .05], "#3d271b", mode="sub")], at=bz[0], rotate=bz[1])); up_, so = shoes(P, SH, "#2a1d16", "#3a2418", True)
    # coat: upper body and sleeves as the body a little larger, below the waist an open bell with a wall, slit behind
    cb = torso_part(P, CO, .036, ("Chest", "Waist", "Pelvis")); arms, bands = [], []; fd = [(.22, 60, 230, .014, .10), (.40, 95, 265, .015, .05), (.48, 105, 255, .017, -.04), (.55, 95, 260, .014, .05), (.80, 40, 200, .012, .03)]
    for q in "LR":
        t, a = dressed(P, q, CO, [x*k for x in (.070, .073, .064, .060, .053)], 0, "arm", fd); e = t.at(.955); d = t.dir(.955)
        arms.append(grp("Sleeve"+q, [*a, rod("end"+q, e[:3], e[:3]+d*.10, e[3]*1.6, CO, mode="sub"), rod("bore"+q, e[:3]-d*.030, e[:3]+d*.05, e[3]-.011, shade(CO, .55), mode="sub"), t.ring("cuff_seam"+q, .87, .0100, CD, m=9, lift=.0075, mode="sub")], blend=.035))
        g_ = P.arm_tube(q, 0, [x*k for x in (.05, .05, .045, .042, .040)]); shirt.append(g_.band("cuff"+q, .965, .045, .0015, SHT, round=.3))
    yw, ye = 1.075, .575; W = P.J["waist"]; prof = [(yw, .198, .152), (.96, .208, .162), (.84, .222, .174), (.70, .240, .188), (ye-.08, .258, .202)]; seg = lambda g, c, lo=0: [{**lathe("bell", [.050, (yw+ye)/2, .004], [R([b+g, y-(yw+ye)/2]) for y, a, b in prof[::-1]], c), **m_}]
    from people import oval_lathe
    bell = lambda g, c, y1=0: oval_lathe("bell", [[b+g, y-(0 if i else y1)] for i, (y, a, b) in enumerate(prof[::-1])], .050, c, at=(0, 0, .004))
    Cb = Coat([bell(0, CO)], (0, 0)); hang = []
    for i, (a, w, y0, da) in enumerate(((48, .026, 1.00, 5), (78, .030, .96, 7), (106, .028, 1.00, 4), (134, .032, .98, 3), (160, .026, 1.02, 0), (200, .028, 1.00, 0), (228, .032, .97, -4), (256, .028, 1.00, -5), (284, .030, .95, -7), (313, .026, .98, -5))): hang.append(Cb.lay(f"fall{i}", [(a, y0), (a+da*.4, .84), (a+da*.8, .70), (a+da, ye-.03)], [w*.45, w*.8, w, w*1.05], CO, lift=[-w*.40, -w*.50, -w*.48, -w*.42], blend=w*1.2))
    front_edge = lambda g=0: grp("opening", [box("gap", [0, 1.24, .22], [.108-2*g, .76, .44], CD), box("gap_low", [0, .72, .25], [.16, .56, .46], CD), box("gap_l", [.034, .75, .24], [.130-2*g, .62, .48], CD, rotate=[0, 0, 7]), box("gap_r", [-.034, .75, .24], [.130-2*g, .62, .48], CD, rotate=[0, 0, -7]), ball("neck_hole", R(P.on("chest", (0, .42, .015))), [.160, .14, .160], CD)], mode="sub")
    lower = grp("Skirt", [bell(0, CO), *hang, bell(-.013, shade(CO, .62), .05) | {"mode": "sub"}, box("top", [0, yw+.47, 0], [2, 1, 2], CO, mode="sub"), box("hem", [0, ye-.5, 0], [2, 1, 2], CO, mode="sub"), box("vent", [0, .66, -.2], [.008, .26, .3], CD, mode="sub")])
    upper = [*cb, *arms]; J = Coat(cb, (0, 0)); hem_ = hs("join", (0, yw-.10, 0), (0, -1, 0), CO)
    wf = [J.fold("waist_fold1", [(45, 1.17), (62, 1.13), (84, 1.135)], .015, CO), J.fold("waist_fold2", [(-48, 1.19), (-66, 1.14), (-86, 1.15)], .015, CO), J.fold("back_fold", [(150, 1.17), (180, 1.14), (208, 1.175)], .016, CO), J.fold("chest_fold", [(-60, 1.29), (-48, 1.25), (-34, 1.235)], .013, CO)]
    lapel = lambda x0, sg: [poly("leaf", [(x0+sg*q[0], q[1]) for q in ((.040, 1.035), (.128, 1.262), (.142, 1.300), (.052, 1.392))], -.02, .4, CO)]
    lapels = [over_("LapelL", cb, lapel(0, 1), .012, CO, .007), over_("LapelR", cb, lapel(0, -1), .012, CO, .007)]
    turned = over_("Turned_collar", [*cb, *P.neck(CO, .020)], [*[poly(f"leaf{sg}", [(sg*x_, y_) for x_, y_ in ((.046, 1.402), (.112, 1.326), (.156, 1.352), (.128, 1.440), (.080, 1.490), (.046, 1.490))], -.05, .4, CO) for sg in (1, -1)], box("behind", [0, 1.452, -.20], [.196, .080, .36], CO, rotate=[-8, 0, 0], round=.3)], .013, CO, .006)
    coat = [grp("Coat", [grp("Body", [*cb, hem_, *wf]), *arms, {**lower, "blend": .025}, front_edge(), box("yoke", R(P.on("chest", (0, .255, -.19))), [.7, .002, .3], CD, mode="seam", blend=.003), *lapels, turned, front_edge()])]
    BL = Coat([bell(0, CO), *hang], (0, 0)); skirt_ = [bell(0, CO), *hang]
    def region(n, a, y, w, h, F_=BL): at, ro = F_.frame(a, y, 0); return grp(n, [box("where", [0, 0, .035], [w, h, .100], CO, round=.2)], at=at, rotate=ro)
    bulge = ball("hand", R(BL.at(46, .800, .004)[0][0]), [.115, .150, .070], CO, blend=.040, rotate=[0, 46, 0])
    coat += [over_("Pockets", [*skirt_, bulge], [region("pocket_r", -47, .800, .135, .170), region("pocket_l", 47, .800, .140, .170)], .008, CO, .006), over_("Pocket_tops", [*skirt_, bulge], [region("top_r", -47, .876, .142, .026), region("top_l", 47, .876, .147, .026)], .013, CO, .005), over_("Breast", cb, [region("breast", 38, 1.215, .090, .098, J)], .009, CO, .005)]
    pa, pr = J.frame(37, 1.272, .012); coat += [grp("Pens", [rod("pen1", (-.012, -.03, 0), (-.012, .022, 0), .0050, "#2f5fa0", round=.5), rod("pen2", (.006, -.03, .001), (.006, .016, .001), .0050, "#2b2b30", round=.5), box("clip", [-.012, .006, .006], [.003, .028, .003], "#c8ccd0")], at=pa, rotate=pr)]
    ba, br_ = J.frame(-42, 1.205, .008); coat.append(grp("Badge", [box("card", [0, 0, 0], [.050, .070, .008], "#ffffff", round=.3), box("band", [0, .022, .003], [.040, .010, .008], "#4f8fc4", round=.2), box("photo", [-.010, -.006, .003], [.017, .024, .008], "#9fb4c6", round=.2), box("lines", [.011, -.004, .003], [.014, .0035, .007], "#9aa3ab", repeat=lin(1, 3, 1, 0, .009, 0)), box("clip", [0, .040, .002], [.012, .016, .010], "#aab0b6", round=.3)], at=ba, rotate=br_))
    # stethoscope: tube round the neck over the collar, chest piece on his right, ear pieces on his left
    SF = SDF(bigger([*cb, *P.neck(CO, .020)], .013)); N_ = P.J["neck"]; q_ = lambda x, y, zz, l=.010: snap(SF, [V(x, y, zz)], l)[0]
    pts = [q_(-.090, 1.150, .20), q_(-.098, 1.215, .19), q_(-.104, 1.30, .17), q_(-.102, 1.375, .12), q_(-.088, 1.428, .045), q_(-.074, 1.455, -.02), q_(-.044, 1.466, -.085), q_(N_[0], 1.468, -.115), q_(.050, 1.466, -.085), q_(.080, 1.455, -.02), q_(.094, 1.428, .045), q_(.108, 1.375, .12), q_(.108, 1.30, .17), q_(.104, 1.225, .19)]
    tube_ = [spl("tube", [(*p_, .0100) for p_ in pts], ST)]; b0 = pts[-1]; bn = q_(-.088, 1.115, .20, .012); f0 = SF; n0 = unit(np.array([SF([bn+v])[0]-SF([bn-v])[0] for v in np.eye(3)*.004]))
    tube_ += [put("Chest_piece", basis(n0, (0, 1, 0)), bn, [cyl("drum", [0, 0, 0], .027, .014, SM, round=.35), cyl("rim", [0, .006, 0], .029, .007, ST, round=.4), cyl("face", [0, .009, 0], .022, .006, "#e4e7ea", round=.2), rod("stem", (0, 0, .020), (0, .002, .045), .0065, SM, round=.6)])]
    ear = lambda sg: [(*b0, .0065), (*q_(b0[0]+sg*.020, 1.190, .19, .010), .0062), (*q_(b0[0]+sg*.034, 1.130, .19, .010), .0062), (*q_(b0[0]+sg*.026, 1.075, .19, .012), .0062), (*q_(b0[0]+sg*.012, 1.052, .19, .014), .0062)]
    tube_ += [rod("yoke", b0-V(0, .012, 0), b0+V(0, .014, 0), .0125, ST, round=.5), *[fine(f"spring{sg}", [spl("s", ear(sg), SM)], 3) for sg in (1, -1)], *[ball(f"tip{sg}", R(V(ear(sg)[-1][:3])+V(-sg*.003, -.006, 0)), [.018, .020, .018], ST) for sg in (1, -1)]]
    # hair: short, combed over from a side parting, thin at the temples and grey there
    HA2 = shade(HA, 1.14); cap = [ball("cap", [0, .662, -.082], [.735, .755, .885], HA), ball("nape", [0, .38, -.225], [.60, .50, .50], HA, blend=.06), ball("face_cut", [0, .385, .440], [.640, .860, .700], HA, mode="sub", blend=.02), box("low", [0, -.32, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.36, .43, .01], [.20, .30, .26], HA, mode="sub", blend=.02, **m_)]
    hair = [P.headgrp("Hair", [*cap, *swept(HA, SDF(cap[:3]), .15, 7, .30, -.24, .056, 76, .42), *[spl(f"side{i}", [(.285, .80-.02*i, .14-.12*i, .026), (.322, .70-.02*i, .10-.13*i, .036), (.326, .58-.03*i, .04-.14*i, .028), (.318, .49-.02*i, -.01-.14*i, .012)], tone(HA, HG, (.55, .35, .15)[i]), .016, **m_) for i in range(3)], box("sideburn", [.306, .500, .062], [.034, .170, .060], tone(HA, HG, .7), round=.5, blend=.01, **m_)]), P.headgrp("Brows", [adult_brows(HA, z, 1.35, -.4, .018)])]
    lay = {"Ceramic": [grp("Skin", skin), *up_, *so], "Ceramic_hair": hair, "Ceramic_trousers": trousers, "Ceramic_shirt": shirt, "Ceramic_tie": tie, "Ceramic_coat": coat, "Ceramic_stethoscope": tube_}
    people_out(PE+"doctor_figure", "c02", "Painted figurine of a friendly doctor of about fifty, one hand in his coat pocket, the other held out as he explains: open white coat to the knee over a blue shirt and dark red tie, grey trousers, brown shoes, round glasses, greying hair, a stethoscope round his neck. Mass: a posed body, every garment that body a little larger; the coat below the waist is an open bell with a wall. Cut: the coat's opening, cuffs, vent, seams, lids, mouth. Added: collar and lapels, pockets, badge, pens, folds. Not mirrored: the pose is not.",
               "doctor", ["doctor", "nurse", "physician", "medic"], lay, -.009)
    a = P.on("head", (0, .660, -.05))-V(0, .009, 0); f_ = P.head_[1][:, 2]; spot(PE+"doctor_figure", "c02", a, .755*P.hs, [f_[0], 0, f_[2]])


ALL = dict(woman=woman, doctor=doctor, frog=frog, fish=fish, monkey=monkey, pillow=pillow, snowball=snowball, pizza=pizza)
def main(names):
    for n in names or ALL: ALL[n]()
if __name__ == "__main__": main(sys.argv[1:])
