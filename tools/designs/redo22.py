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
    W, D, y0 = 3.42, 2.30, .78                     # half width, half depth, height of the seam
    def vault(h, up, bow=.20):
        """One face: two spool-shaped drums, one along x and one along z; where they meet the edge draws in along the sides and runs out to the corners."""
        out = []
        for ax, w, l in (("z", W, D), ("x", D, W)):
            r = (h*h+w*w)/(2*h); q = bow*w/r; n = 7; pr = [[r+q*(t*t)**1.15, t*l*1.12] for t in np.linspace(-1, 1, n)]
            out.append({**lathe("drum_"+ax, [0, y0-up*(r-h), 0], [R(p) for p in pr], WH, rotate=[0, 0, 90] if ax == "x" else [90, 0, 0]), "blend": .42, **({"mode": "intersect"} if out else {})})
        return grp("face_up" if up > 0 else "face_down", out)
    base = [vault(1.42, 1), {**vault(.92, -1), "mode": "intersect", "blend": .05}]
    F = SDFL(base)
    # the edge itself, for the piping
    def edge(a):
        d = V(math.cos(a), 0, math.sin(a)); lo, hi = 0, 6
        f = lambda t: F(V(0, y0, 0)[None]+d*t)[0]
        for _ in range(40): m = (lo+hi)/2; lo, hi = (m, hi) if f(m) < 0 else (lo, m)
        return d*lo
    ang = []; ca = math.atan2(D, W)
    for k0, k1 in ((-ca, ca), (ca, math.pi-ca), (math.pi-ca, math.pi+ca), (math.pi+ca, 2*math.pi-ca)): ang += [k0+(k1-k0)*(.5-.5*math.cos(math.pi*i/8)) for i in range(8)]
    seam = [edge(a) for a in ang]; seam.append(seam[0])
    # creases: valleys that run in from the corners and from the seam, each with a soft roll beside it
    v = over; cr = []
    HD = B.Hide(base); top = lambda p: HD.hits([over(p[0], p[1])])[0][0]
    def valley(n, pts, w, deep):
        m = len(pts); f = [math.sin(math.pi*(i+.55)/(m+.1)) for i in range(m)]; P = [top(p) for p in pts]; r = [w*(.55+.45*q) for q in f]
        return spl(n, [(*(p+V(0, rr-deep*q, 0)), rr) for p, rr, q in zip(P, r, f)], WH, w*1.15, mode="sub")
    def roll(n, pts, w, high):
        m = len(pts); f = [math.sin(math.pi*(i+.55)/(m+.1)) for i in range(m)]; P = [top(p) for p in pts]; r = [w*(.55+.45*q) for q in f]
        return spl(n, [(*(p-V(0, rr-high*q, 0)), rr) for p, rr, q in zip(P, r, f)], WH, w*1.2)
    X, Z = W+.05, D+.05
    for i, (sx, sz, l1, l2) in enumerate(((1, 1, 1.0, .72), (-1, 1, .8, 1.05), (1, -1, .75, .9), (-1, -1, 1.05, .7))):
        c = V(sx*X, sz*Z)
        for j, (a, l, w, dp) in enumerate(((24, 1.75*l1, .16, .085), (46, 1.35*l2, .13, .070))):
            d = V(-sx*math.cos(math.radians(a)), -sz*math.sin(math.radians(a))); s = V(-d[1], d[0])*(.10 if (i+j) % 2 else -.10)
            cr.append(valley(f"corner{i}{j}", [c+d*t+s*math.sin(math.pi*u) for u, t in ((0, .42), (.35, .42+l*.35), (.7, .42+l*.72), (1, .42+l))], w, dp))
        d = V(-sx*math.cos(math.radians(35)), -sz*math.sin(math.radians(35))); cr.append(roll(f"corner_roll{i}", [c+d*t for t in (.50, 1.0, 1.55, 2.1)], .20, .07))
    for i, (x, sz, l, dx) in enumerate(((-1.95, 1, .62, .16), (-1.1, 1, .95, -.12), (.15, 1, .70, .10), (.72, 1, 1.0, -.14), (2.0, 1, .60, -.18), (-1.6, -1, .8, .14), (-.35, -1, .62, -.1), (1.0, -1, .95, .12), (1.75, -1, .55, -.1))):
        cr.append(valley(f"seam_z{i}", [(x, sz*(D-.50)), (x+dx*.3, sz*(D-.50-l*.45)), (x+dx, sz*(D-.50-l))], .115, .055))
    for i, (z, sx, l, dz) in enumerate(((-.95, 1, .7, .12), (.10, 1, .95, -.12), (.85, 1, .55, -.1), (-.6, -1, .9, -.1), (.55, -1, .7, .12))):
        cr.append(valley(f"seam_x{i}", [(sx*(W-.55), z), (sx*(W-.55-l*.45), z+dz*.3), (sx*(W-.55-l), z+dz)], .12, .055))
    dent = [ball("dent", [-.25, 2.62, .10], [3.0, 1.25, 2.1], WH, mode="sub", blend=.55, rotate=[0, 12, 3])]
    dent += [valley("dent_fold1", [(1.02, -.62), (1.28, -.12), (1.22, .52)], .15, .07), valley("dent_fold2", [(-1.60, .72), (-1.82, .15), (-1.62, -.42)], .15, .07)]
    mass = [*base, *dent, *cr]
    pipe = {**fine("piping", [spl("cord", [(*p, .058+.004*(i % 3)) for i, p in enumerate(seam)], PI)], 1), "blend": 0}
    slabs = grp("bands", [box("a", [x, y0, 0], [w, 6, 8], BL) for x, w in ((-2.30, .40), (-1.90, .13), (1.90, .13), (2.30, .40))])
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
    k = [ball("ball", [0, y, 0], [.93, .89, .92], c)]
    # handfuls pressed on one after another: broad pats whose edges still show
    for i, (az, el, w, h, t, off, r_) in enumerate(((22, 22, .56, .44, .20, .385, 20), (-48, 8, .46, .58, .19, .388, -15), (78, -8, .50, .46, .18, .392, 40), (-15, 68, .60, .46, .18, .372, 10), (140, 30, .56, .50, .20, .385, 0), (-120, 18, .50, .56, .20, .383, 30), (185, -10, .52, .48, .18, .392, -20), (55, 58, .42, .36, .17, .392, -30))):
        d = nrm(az, el); k.append(ball(f"pat{i}", R(V(0, y, 0)+d*off), [w, h, t], (c, c3)[i % 2], rotate=euler(basis(V(0, 1, .01), d)@rot((0, 0, r_))), blend=.018))
    # flats where the palms pressed
    for i, (az, el, h, s) in enumerate(((8, 38, .435, .020), (-62, 30, .437, .016), (58, 12, .438, .018), (-28, -14, .441, .014), (112, 24, .436, .020), (-105, -8, .439, .018), (165, 48, .436, .020), (205, 8, .438, .016), (30, 80, .430, .024), (100, -28, .440, .02))): k.append(half(f"flat{i}", nrm(az, el), h, (c, c2, c3)[i % 3], s))
    # hollows: broken places, each scooped by a clod so that its edge is ragged
    for i, (az, el, s, o) in enumerate(((36, 2, .15, .475), (28, -6, .10, .462), (-34, 44, .13, .470), (-24, 50, .09, .462), (-84, 2, .13, .468), (80, 40, .14, .474), (150, 0, .15, .470), (160, 8, .09, .46), (-150, 40, .14, .470), (4, -30, .11, .465))): k.append({**clod(f"hollow{i}", V(0, y, 0)+nrm(az, el)*o, s, c2), "mode": "sub", "blend": .012})
    # clefts between two handfuls: short, bent, deepest in the middle
    F = SDF(k[:9])
    for i, q in enumerate((((-18, 24), (-14, 12), (-20, 2), (-15, -10)), ((44, 44), (52, 36), (66, 34)), ((-92, 40), (-84, 30), (-88, 20)), ((120, 2), (130, -6), (128, -18)))):
        o = V(0, y, 0); P = F.hits([o+nrm(*a)*2 for a in q], [-nrm(*a) for a in q])[0]; m = len(q)
        k.append(grp(f"cleft{i}", [grp("w", [spl("line", [(*(p+unit(p-o)*(.012 if j in (0, m-1) else -.002)), .0125 if j in (0, m-1) else .017) for j, p in enumerate(P)], shade(c2, .93))])], mode="sub", blend=.006))
    # clods and crumbs stuck on, in loose heaps
    F = SDF(k[:19]); spots = [(14, 8, .085), (20, 14, .050), (9, 16, .042), (-40, 26, .075), (-46, 20, .045), (48, 26, .060), (54, 22, .038), (-6, 52, .070), (2, 57, .040), (-12, 46, .036), (66, -6, .070), (72, 1, .040), (-30, -8, .055), (-23, -13, .036), (-70, 14, .065), (-76, 20, .038), (95, 12, .075), (-110, 34, .080), (-103, 28, .044), (180, 26, .085), (172, 32, .046), (188, 20, .040), (140, -14, .070), (-140, 4, .070), (-60, 58, .055), (120, 56, .065), (26, -20, .046), (34, 34, .034)]
    for i, (az, el, s) in enumerate(spots):
        d = nrm(az, el); p = F.hits([V(0, y, 0)+d*2], [-d])[0][0]; k.append(clod(f"clod{i}", p+d*s*.10, s, (c3, c)[i % 2], blend=s*.14))
    k.append(box("rest", [0, -.98+.012, 0], [4, 2, 4], c2, mode="sub", blend=.02))
    save("everyday/props/nature/snowball", "c03", "A snowball packed by hand, at its true size of about nine centimetres. Drawn at ten times its size inside a shrunk group. Mass: a ball with broad handfuls pressed on, their edges still showing. Cut: flats where the palms pressed, ragged hollows where a piece broke out, short clefts between handfuls, the foot where it rests. Added: clods and crumbs in loose heaps. Not mirrored: nothing repeats.",
         T("snowball", ["snow ball"], {"Snow": "snow"}, setting=["mountain"]), [L("Snow", [grp("Ball", k, at=[0, -.0012, 0], size=.1)], .95)])


# ================================================================ pizza (drawn in decimetres)
def pizza():
    CR, CR2, CR3, BA, SA, SA2, CH, CH2, CH3 = "#d79a50", "#b87333", "#7d451f", "#e0b573", "#b5301c", "#96230f", "#f0c65c", "#f6d67e", "#c98634"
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
    gold = blots("golden", [(8, 1.53, .32, .22, .50, 8), (30, 1.58, .27, .14, .30, -10), (66, 1.57, .32, .24, .42, 0), (98, 1.53, .33, .24, .56, 5), (118, 1.60, .27, .13, .26, 0), (150, 1.55, .32, .20, .40, -12), (181, 1.53, .33, .25, .48, 6), (200, 1.60, .26, .14, .24, 0), (231, 1.58, .31, .20, .40, 9), (262, 1.52, .33, .24, .55, -6), (299, 1.50, .32, .20, .36, 12), (320, 1.57, .32, .23, .46, 0), (345, 1.60, .25, .12, .28, 0)], CR2, .004, .05)
    dk = []
    for a, r, h, s in ((5, 1.52, .345, .13), (15, 1.58, .33, .085), (64, 1.57, .34, .115), (72, 1.60, .32, .06), (93, 1.51, .345, .12), (103, 1.55, .345, .15), (112, 1.52, .33, .055), (147, 1.55, .34, .10), (178, 1.51, .35, .14), (188, 1.56, .34, .08), (229, 1.58, .325, .09), (236, 1.61, .31, .05), (257, 1.50, .34, .13), (268, 1.54, .34, .085), (300, 1.49, .33, .10), (317, 1.55, .345, .125), (326, 1.59, .33, .06), (49, 1.45, .29, .07), (213, 1.45, .30, .075), (341, 1.44, .28, .05)): dk.append((a, r, h, s*1.0, s*g.uniform(1.0, 1.9), g.uniform(-40, 40)))
    dark = blots("charred", dk, CR3, .008, .02)
    bread = [grp("Crust", [*crust, under]), gold, dark]
    # sauce: a wet red sheet that shows in an uneven border
    sauce = [lathe("sheet", [0, .125, 0], [[1.36, -.06], [1.40, 0], [1.38, .025], [1.30, .040], [.0, .045]], SA)]
    for i in range(17): a = i*360/17+g.uniform(-8, 8); s = g.uniform(.10, .22); sauce.append(ball(f"lump{i}", R(P(a, g.uniform(1.27, 1.38), .150)), [s*1.2, .085, s*g.uniform(1.1, 2)], (SA, SA2)[i % 2], rotate=[0, a+90, 0], blend=.035))
    # cheese: one melted sheet with a lobed edge, soft hills, and a rise round every slice
    pep = [(20, .47, .235), (96, .56, .225), (168, .50, .240), (243, .58, .225), (312, .52, .235), (2, 1.02, .235), (43, 1.05, .225), (80, 1.10, .235), (121, 1.02, .240), (158, 1.09, .220), (199, 1.04, .240), (238, 1.12, .225), (272, 1.02, .235), (318, 1.07, .230)]
    cheese = [lathe("sheet", [0, .165, 0], [[1.17, -.06], [1.22, -.015], [1.20, .018], [1.12, .040], [.6, .050], [0, .054]], CH)]
    a = 0; i = 0
    while a < 350: s = g.uniform(.24, .46); a += s*17; cheese.append(ball(f"lobe{i}", R(P(a, 1.17+g.uniform(-.04, .07), .165)), [s*.95, .095, s*1.25], CH, rotate=[0, a+90, 0], blend=.07)); a += s*17; i += 1
    for i, (a, r, w, l, h) in enumerate(((60, .30, .55, .75, .13), (205, .22, .50, .62, .12), (290, .82, .42, .60, .14), (140, .78, .46, .66, .14), (60, .80, .44, .60, .13), (215, .80, .40, .56, .13), (22, .78, .34, .50, .12), (340, .78, .36, .44, .13), (180, .80, .34, .40, .12), (258, .30, .36, .50, .12))): cheese.append(ball(f"hill{i}", R(P(a, r, .205)), [w, h, l], (CH, CH2)[i % 2], rotate=[0, a*1.7, 0], blend=.09))
    lay_ = [(P(a, r), s, V(g.uniform(-7, 7), g.uniform(0, 360), g.uniform(-7, 7))) for a, r, s in pep]
    for i, (p, s, t) in enumerate(lay_): cheese.append(ball(f"rise{i}", R(p+V(0, .195, 0)), [s*2.45, .105, s*2.35], CH, rotate=[0, t[1], 0], blend=.06))
    melt = [box("floor", [0, .02, 0], [6, .16, 6], CH, mode="sub")]
    toast = grp("toasted", [grp("where", [ball(f"t{i}", R(P(a, r, .24)), [w, .26, l], CH3, rotate=[0, t, 0], blend=.03 if i else 0) for i, (a, r, w, l, t) in enumerate(((58, .34, .15, .26, 20), (70, .27, .10, .13, 70), (208, .24, .17, .12, 10), (288, .84, .13, .24, 60), (297, .78, .09, .11, 0), (141, .80, .15, .23, 100), (62, .82, .12, .18, 30), (216, .82, .11, .20, 80), (256, .29, .10, .15, 45), (181, .78, .11, .14, 0), (20, .77, .10, .16, 120), (338, .82, .09, .12, 0)))]), {**grp("skin", grow(cheese, .0035, "#dc9f43")), "mode": "intersect", "blend": .006}])
    # pepperoni: dished slices, rim up and browned, tilted, one side under a tongue of cheese
    PM, PR, PF = "#b23a24", "#7f2114", "#d8735a"; meat, tong = [], []
    for i, (p, s, t) in enumerate(lay_):
        e = 1+g.uniform(-.05, .05); Rb = s*g.uniform(1.9, 2.8); th = .038; hh = s*s/(2*Rb)
        k = [S("cylinder", "slice", [0, .06, 0], [2*s*e, .24, 2*s/e], PM, round=.12), ball("dish_low", [0, Rb, 0], 2*Rb, PM, mode="intersect"), ball("dish_top", [0, Rb+th, 0], 2*Rb, PM, mode="sub", blend=.006)]
        rim_ = grp("rim", [S("cylinder", "slice", [0, .06, 0], [2*s*e+.012, .25, 2*s/e+.012], PR, round=.12), ball("dish_low", [0, Rb-.003, 0], 2*Rb+.006, PR, mode="intersect"), ball("dish_top", [0, Rb+th+.007, 0], 2*Rb, PR, mode="sub", blend=.004), S("cylinder", "inner", [0, .06, 0], [2*s*e*.90, 1, 2*s/e*.89], PR, mode="sub")])
        fat = [ball(f"fat{j}", R([q*math.sin(b), th+q*q/(2*Rb)-.004, q*math.cos(b)]), R([f, .016, f*1.4]), PF, rotate=[0, 50*j, 0]) for j, (q, b, f) in enumerate(((s*g.uniform(.15, .45), g.uniform(0, 6), .042), (s*g.uniform(.45, .7), g.uniform(0, 6), .034), (s*g.uniform(.3, .75), g.uniform(0, 6), .028)))]
        meat.append(grp(f"Pepperoni{i}", [grp("body", k), rim_, *fat], at=R(p+V(0, .212, 0)), rotate=R(t)))
        # tongue of cheese over the low side
        if i % 3 != 2: b = math.radians(g.uniform(0, 360)); q = s*.98; tong.append(ball(f"tongue{i}", R(p+V(q*math.sin(b), .226+hh*.55, q*math.cos(b))), R([s*g.uniform(.6, .9), .075, s*.42]), CH2, rotate=[0, math.degrees(b)+g.uniform(-15, 15), 0], blend=.045))
    # vegetables: rings of green pepper with three lobes, rings of olive, a few mushroom slices
    def pepper(n, a, r, s, t, half_=None):
        lob = lambda q, c, h, md: grp("out" if md is None else "in", [S("cylinder", f"l{i}", R([s*.36*math.sin(2.094*i), 0, s*.36*math.cos(2.094*i)]), [2*(s*.62-q), h, 2*(s*.62-q)], c, round=.25 if md is None else 0, blend=.03 if i else 0) for i in range(3)], **({"mode": md} if md else {}))
        k = [lob(0, "#3c8a32", .075, None), lob(.045, "#9cc765", .30, "sub")]
        if half_: k.append(box("half", [0, 0, 2+half_], [4, 4, 4], "#9cc765", mode="sub"))
        k2 = [lob(.012, "#a9cf72", .083, None), lob(.045, "#a9cf72", .30, "sub")]+([box("half", [0, 0, 2+half_], [4, 4, 4], "#a9cf72", mode="sub")] if half_ else [])
        return grp(n, [grp("skin", k), grp("flesh", k2)], at=R(P(a, r, .278)), rotate=t)
    olive = lambda n, a, r, t: grp(n, [grp("ring", [cyl("o", [0, 0, 0], .088, .062, "#2f2a2c", round=.55), cyl("hole", [0, 0, 0], .040, .3, "#544a42", mode="sub", blend=.008)]), grp("cut_face", [cyl("o", [0, 0, 0], .072, .068, "#5d5348", round=.1), cyl("hole", [0, 0, 0], .044, .3, "#5d5348", mode="sub")])], at=R(P(a, r, .272)), rotate=t)
    veg = [pepper("Pepper0", 60, .74, .215, [6, 20, -5]), pepper("Pepper1", 218, .80, .20, [-5, 75, 4]), pepper("Pepper2", 338, .80, .20, [4, 150, 6], .06), pepper("Pepper3", 142, .76, .21, [-6, 240, -3], .04), pepper("Pepper4", 292, .84, .185, [5, 300, 3]),
           olive("Olive0", 20, .80, [8, 0, 5]), olive("Olive1", 180, .80, [-9, 0, 4]), olive("Olive2", 225, .30, [6, 0, -8]), olive("Olive3", 100, .86, [10, 0, 0]), olive("Olive4", 262, .72, [-6, 0, 9]), olive("Olive5", 62, .26, [5, 0, 7]), olive("Olive6", 318, .22, [0, 0, -7])]
    U = lambda n, k: [grp(n, k, size=.1)]
    t = T("pizza", ["pizza pie", "pepperoni pizza"], {"Bread": "bread", "Vegetable_sauce": "vegetable", "Cheese": "cheese", "Meat_pepperoni": "meat", "Vegetable_topping": "vegetable"}, setting=["kitchen"])
    save("food/props/food/pizza", "c05", "Whole round pepperoni pizza. Drawn in decimetres inside a shrunk group. Mass: a crust that is one rope of dough of changing thickness with bubbles of all sizes, browned and charred in uneven blots that are its own surface a hair proud. Added: tomato sauce that shows in a ragged border, cheese as one melted sheet with a lobed edge, soft hills and toasted places, risen round each slice; pepperoni as dished slices with a browned rim, tilted and half sunk; pepper and olive rings. Not mirrored: nothing repeats.",
         t, [L("Bread", U("Bread", bread), .8), L("Vegetable_sauce", U("Sauce", sauce), .35), L("Cheese", U("Cheese", [grp("Sheet", [*cheese, *tong, *melt]), toast]), .4), L("Meat_pepperoni", U("Meat", meat), .4), L("Vegetable_topping", U("Veg", veg), .4)])


ALL = dict(pillow=pillow, snowball=snowball, pizza=pizza)
def main(names):
    for n in names or ALL: ALL[n]()
if __name__ == "__main__": main(sys.argv[1:])
