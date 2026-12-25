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
    for i, (a, r, h, w, l, t) in enumerate(scorch([(14, 1.50, .345, .085), (61, 1.60, .33, .10), (104, 1.50, .345, .11), (90, 1.58, .33, .055), (156, 1.57, .33, .075), (176, 1.49, .345, .10), (226, 1.55, .325, .07), (270, 1.55, .345, .10), (256, 1.48, .33, .05), (303, 1.47, .32, .06), (315, 1.59, .335, .095), (47, 1.45, .29, .05), (338, 1.46, .28, .045)])): p = P(a, r*rim(a)); dark.append(B.spot(f"char{i}", CF, over, (p[0], p[2]), (w, l), CR3, .010, a+90+t, (1, 0, 0)))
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
    for a, r, w in ((62, .32, .17), (207, .24, .14), (290, .82, .15), (142, .80, .16), (62, .82, .13), (217, .82, .14), (256, .30, .11), (183, .78, .12), (20, .77, .12), (338, .82, .11), (118, .80, .09), (100, .28, .10)):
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
        if i % 2: b = math.radians(g.uniform(0, 360)); q = s*.98; tong.append(ball(f"tongue{i}", R(p+V(q*math.sin(b), .034+hh, q*math.cos(b))), R([s*g.uniform(.7, 1.0), .060, s*.62]), CH, rotate=[0, math.degrees(b)+g.uniform(-15, 15), 0], blend=.07))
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


ALL = dict(pillow=pillow, snowball=snowball, pizza=pizza)
def main(names):
    for n in names or ALL: ALL[n]()
if __name__ == "__main__": main(sys.argv[1:])
