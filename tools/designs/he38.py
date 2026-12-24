"""HE38 First Nations crest carvings: bear, eagle, whale and raven house posts, a beam with painted ends, the tall house with a new pole.
Usage: python tools/designs/he38.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
       python tools/designs/he38.py flat         (draws the flat designs in 2D to _scratch/he38/flat.png, no Geode)

`Post`: the pole kit of he37 on a log of any radius, with painted eye bowls (`socket`), and flat formline laid on the round log (`wrap`)."""
import json, math, sys, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import he37
from he37 import (S, box, cyl, ball, grp, lin, L, spl, R, frame, Pole, bx, sin, cos, count, Mt, CD, W, WL, WD, GR, BLK, RED, TEAL, CRM, FN)
he37.COL["cream"] = CRM; YEL = "#cf9a35"
COL = he37.COL
TYPES = {"post_bear": "posts", "post_eagle": "posts", "post_orca": "posts", "post_raven_painted": "posts", "beam_eyes": "beams", "house_tall_pole": "buildings"}
NAMES = {"w": "Wood", "k": "Wood_black", "r": "Wood_red", "b": "Wood_blue", "c": "Wood_cream", "y": "Wood_yellow"}
KEY = {"black": "k", "red": "r", "blue": "b", "cream": "c"}
CEDAR = Mt("cedar", finish=["carved"]); PAINTED = Mt("cedar", finish=["carved", "painted"])
class Des(he37.Des):
    def raster(s, w, h, px=420, bg=(178, 122, 70), mirror=True):
        im = super().raster(w, h, px, bg, mirror); e = he37.Des()
        for q in "abc": getattr(e, q)["black"] = getattr(s, q)["cream"]
        if e.a["black"]: im[(e.raster(w, h, px, (255, 255, 255), mirror) != 255).any(2)] = (220, 192, 138)
        return im


class Post(Pole):
    def __init__(s, r=.30): s.l = {k: [] for k in "wkrbcy"}; s.R = r; s.eyes = []
    def p(s, az, y, q=0): return ((s.R+q)*sin(az), y, (s.R+q)*cos(az))
    def bands(s, k, n, strokes, rise, c, blend=0, mirror="x"):
        kids = [spl(f"{n}{i}", [(*s.p(a, y, max(0, rise-.55*r)), r) for a, y, r in q], c, blend) for i, q in enumerate(strokes)]
        ys = [y for q in strokes for _, y, _ in q]; h = max(ys)-min(ys)+.4
        s.l[k].append(grp(n, kids+[cyl("log_face", R([0, (min(ys)+max(ys))/2, 0]), s.R+rise, h, c, mode="intersect", blend=.006)], **({"mirror": mirror} if mirror else {})))
    def socket(s, az, y, d=(.265, .195, .20), q=.035):
        """Eye socket cut in the wood, lined with a thin painted bowl."""
        at = R(s.p(az, y, q)); g = lambda e: R([v+e for v in d]); kw = dict(rotate=[0, az, 0])
        s.l["w"].append(ball("socket", at, g(.02), WD, mode="sub", mirror="x", **kw))
        s.l["b"].append(grp("eye_bowl", [ball("bowl", at, g(.034), TEAL, **kw), ball("hollow", at, d, TEAL, mode="sub", **kw), cyl("face", R([0, y, 0]), s.R+.007, .5, TEAL, mode="intersect")], mirror="x"))
    def face(s, y, eye, brow, d=(.265, .195, .20), rise=.034):
        """Sockets, brow; the eyes are put in at the end. eye = az, height over y, half width, half height, tilt."""
        az, ey, a, b, tl = eye; s.socket(az+2, y+ey-.005, d); s.eyes.append((az, y+ey, a, b, tl, s.R))
        s.bands("k", "brow", [[(q, y+v, r) for q, v, r in brow]], rise, BLK)
    def wrap(s, d, az, y, n, rise=.012, mirror="x"):
        """A flat design in metres laid on the log, its middle at az, y: straight prisms towards the axis, cut by a slightly larger log."""
        f = {"black": 1, "red": .72, "blue": .5, "cream": .5}
        for k, c in COL.items():
            if not d.a[k]: continue
            def pr(items, deep=0):
                out = []
                for it in items:
                    if it[0] == "st": out += [spl("stroke", [(x, v, math.sqrt(max(.001, s.R**2-x*x)), max(.010, r)) for x, v, r in it[1]], c)]
                    else: out += [x for x in d.prims([it], c, s.R-.10, .34+deep)]
                return out
            g = [grp("adds", pr(d.a[k]))]
            if d.c[k]: g.append(grp("cuts", pr(d.c[k], .1), mode="sub"))
            g += pr(d.b[k])
            g = [grp("on_log", [*g, cyl("log_face", [0, 0, 0], s.R+rise*f[k], 3, c, mode="intersect")], at=[0, y, 0], rotate=[0, az, 0])]
            s.l[KEY[k]].append(grp(n+"_"+k, g, **({"mirror": mirror} if mirror else {})))
    def done(s, y0=0):
        for *e, r in s.eyes: s.R = r; s.eye(*e)
        return s.l
def put(lays, kids, **k):
    """Adds the pole's layers to {name: shapes}, scaled and placed."""
    for q, v in kids.items():
        if v: lays.setdefault(NAMES[q], []).append(grp("pole", v, **k))
    return lays
def tg(is_, aka, mount, lay, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": ["town", "home"], "layers": {n: CEDAR if n == "Wood" else PAINTED for n in lay}, **k}
def LL(lay): return [L(n, v, .8 if n == "Wood" else .6) for n, v in lay.items()]


# ---------------------------------------------------------------- flat designs
def d_orca():
    """A whale curving down the post: head to the right, tall fin up, flukes at the foot. Metres, middle at 0; face .86 wide."""
    d = Des()
    d.st("black", [(.255, .33, .070), (.17, .43, .150), (.03, .47, .185), (-.11, .33, .205), (-.185, .08, .170), (-.17, -.20, .115), (-.10, -.42, .070), (-.01, -.58, .052)], m=2)
    d.st("black", [(-.07, .55, .125), (-.135, .72, .092), (-.205, .87, .055), (-.275, .985, .018)], m=2)                 # tall fin
    d.st("black", [(.035, .20, .070), (.13, .06, .078), (.215, -.10, .066), (.25, -.23, .030)], m=2)                     # breast fin
    d.st("black", [(-.01, -.58, .055), (-.11, -.70, .088), (-.24, -.80, .070), (-.345, -.93, .014)], m=2); d.st("black", [(-.01, -.58, .055), (.10, -.68, .088), (.24, -.76, .070), (.355, -.87, .014)], m=2)
    # blunt head: a heavy jaw under it, a narrow bare mouth with a row of teeth
    d.st("black", [(.265, .245, .050), (.19, .235, .088), (.08, .21, .110), (-.03, .18, .110)], m=2)
    d.st("black", [(.36, .322, .034), (.25, .300, .040), (.13, .262, .034), (.05, .262, .018)], m=2, cut=True)
    for x, y in ((.292, .330), (.232, .318), (.172, .300), (.116, .283)): d.st("cream", [(x, y, .021), (x-.004, y-.030, .013)])
    for x, y in ((.262, .272), (.202, .254), (.144, .238)): d.st("cream", [(x, y, .016), (x, y+.018, .012)])
    # eye
    d.ov("black", .130, .468, .270, .190, -8, cut=True); d.ov("blue", .130, .468, .238, .158, -8); d.st("blue", [(.055, .478, .008), (.095, .485, .030), (.137, .484, .042), (.178, .474, .030), (.215, .458, .008)], cut=True)
    d.ov("black", .137, .484, .085, .070, -8, late=True)
    # fin, side, tail and breast fin: split red and blue-green U forms with a bare edge
    d.st("black", [(-.085, .635, .070), (-.135, .745, .052), (-.19, .85, .022)], cut=True); d.st("red", [(-.088, .640, .054), (-.137, .745, .036), (-.185, .838, .010)])
    d.st("red", [(-.075, .60, .040), (-.105, .675, .020), (-.128, .735, .005)], cut=True)
    d.ov("black", -.120, .262, .250, .215, 62, cut=True); d.ov("red", -.120, .262, .218, .183, 62); d.ov("red", -.117, .258, .130, .098, 62, cut=True); d.ov("black", -.117, .258, .098, .068, 62, late=True)
    d.st("black", [(-.185, .075, .088), (-.180, -.06, .072), (-.155, -.19, .036)], cut=True); d.st("blue", [(-.185, .070, .070), (-.180, -.06, .055), (-.157, -.175, .020)]); d.st("blue", [(-.19, .11, .046), (-.187, .02, .022), (-.178, -.06, .005)], cut=True)
    for s in (-1, 1):
        d.st("black", [(s*.115-.01, -.695, .052), (s*.215-.005, -.775, .040), (s*.285, -.845, .010)], cut=True); d.st("red", [(s*.115-.01, -.695, .037), (s*.212-.005, -.772, .026), (s*.262, -.822, .006)])
    d.st("black", [(.115, .085, .042), (.175, -.03, .044), (.222, -.14, .022)], cut=True); d.st("red", [(.118, .080, .028), (.176, -.03, .030), (.216, -.125, .010)])
    d.st("black", [(.0, .10, .034), (-.045, -.06, .040), (-.055, -.22, .024), (-.045, -.34, .008)], cut=True, m=2); d.st("cream", [(.0, .095, .020), (-.045, -.06, .026), (-.054, -.215, .012)], m=2)      # pale belly
    d.st("black", [(.020, .608, .026), (.050, .612, .026)], cut=True); d.st("red", [(.022, .608, .013), (.048, .612, .013)])     # blowhole
    return d
def d_beam():
    """One painted end, block .96 x .56; +x is the beam's end."""
    d = Des()
    d.eye(.185, .045, .47, .40, 0, look=.0)
    d.st("black", [(.02, .235, .014), (-.10, .238, .024), (-.24, .225, .030), (-.355, .17, .036), (-.40, .07, .038), (-.375, -.03, .032), (-.29, -.075, .022), (-.17, -.075, .014)])
    d.st("red", [(-.10, .085, .098), (-.20, .080, .092), (-.285, .075, .068)]); d.st("red", [(-.06, .085, .070), (-.17, .080, .040), (-.26, .075, .008)], cut=True); d.st("blue", [(-.055, .085, .030), (-.13, .082, .018), (-.18, .08, .005)])
    d.st("black", [(.435, .10, .012), (.445, -.05, .022), (.42, -.19, .026), (.33, -.235, .024), (.15, -.245, .018), (-.05, -.245, .020), (-.22, -.235, .026), (-.34, -.19, .024), (-.42, -.12, .010)])
    d.st("red", [(.375, -.170, .036), (.29, -.195, .018), (.23, -.205, .005)]); d.st("red", [(.20, -.185, .036), (.10, -.195, .026), (.03, -.215, .006)]); d.st("red", [(.02, -.155, .040), (-.08, -.175, .030), (-.16, -.205, .006)]); d.st("blue", [(-.15, -.140, .030), (-.24, -.150, .022), (-.32, -.165, .005)])
    return d
def d_wing(sx=.84, sy=1.0):
    """The raven's folded wing, u across (+ is outwards), v up; middle at 0, .46 x .78."""
    d = Des(lambda x, y: (x*sx, y*sy, 0))
    d.eye(.0, .255, .37*sx+.01, .235, -4)
    d.st("black", [(-.165, .30, .010), (-.195, .20, .022), (-.200, .05, .026), (-.195, -.12, .026), (-.180, -.27, .022), (-.14, -.36, .010)])
    d.st("black", [(.165, .30, .010), (.200, .18, .022), (.205, .02, .024), (.195, -.13, .024), (.17, -.27, .018), (.13, -.34, .008)])
    d.st("black", [(-.20, .10, .018), (-.08, .085, .016), (.07, .085, .016), (.20, .10, .018)])
    d.u(-.092, .05, .36, .165, -90, t=.16); d.u(.080, .05, .30, .165, -90, t=.16, fill="blue")
    d.st("black", [(-.195, -.20, .020), (-.185, -.33, .030), (-.09, -.385, .036), (.03, -.36, .030), (.10, -.29, .022), (.135, -.22, .016)])
    return d
def d_breast():
    """Right half of the raven's breast: red chevron feathers under a heart line."""
    d = Des()
    for y, r in ((.13, .024), (.03, .026), (-.07, .024)): d.st("red", [(0, y-.035, r), (.045, y, r*.85), (.080, y+.050, r*.35)])
    d.st("black", [(0, -.175, .020), (.045, -.145, .018), (.085, -.09, .008)]); d.st("blue", [(0, .225, .030), (.03, .235, .014)])
    return d
def flat():
    from PIL import Image
    ims = [d_orca().raster(.86, 2.1, 400, mirror=False), d_beam().raster(.96, .60, 600, mirror=False), d_wing().raster(.5, .84, 700, mirror=False), d_breast().raster(.5, .6, 700)]
    o = Image.new("RGB", (sum(i.shape[1]+10 for i in ims), max(i.shape[0] for i in ims))); x = 0
    for i in ims: o.paste(Image.fromarray(i), (x, 0)); x += i.shape[1]+10
    o.save(ROOT/"_scratch/he38/flat.png"); print(o.size, [f().count() for f in (d_orca, d_beam, d_wing, d_breast)])

# ---------------------------------------------------------------- parts carved in the round (all bare cedar)
B = .022
def tube(n, pts, c=W, blend=B): return spl(n, pts, c, blend)
def log(P, H, y0, y1, foot=.26, back=-.06, c="#9c6536"):
    """The log; between y0 and y1 its front is hewn away to a slab at the back, where the figure is left standing."""
    r = P.R
    P.l["w"] += [grp("log", [cyl("trunk", [0, H/2, 0], r, H, c, round=.03), box("hewn", R([0, (y0+y1)/2, back+.5]), R([2, y1-y0, 1]), WD, mode="sub")]),
                 cyl("foot", [0, foot/2, 0], r+.012, foot, "#a06a3a", round=.04)]
def small_man(y, z, k=1.0, c=WL):
    """A small standing person with folded hands, .60 high; carved in one block, dignified, bare wood."""
    m = dict(mirror="x")
    g = [ball("body", [0, .265, 0], [.185, .26, .140], c), box("neck", [0, .355, 0], [.075, .08, .075], c, round=.8, blend=.02),
         grp("legs", [spl("leg", [(.036, .16, .015, .036), (.042, .10, .035, .034), (.038, .03, .015, .028)], c), box("foot", [.040, .020, .035], [.056, .042, .095], c, round=.5)], blend=.012, **m),
         grp("arms", [spl("arm", [(.075, .315, 0, .028), (.092, .245, .02, .026), (.060, .205, .065, .022), (.018, .225, .075, .020)], c)], blend=.008, **m),
         box("skull", [0, .455, .005], [.150, .185, .150], c, round=.75, blend=.012),
         ball("socket", [.036, .468, .078], [.062, .042, .040], WD, mode="sub", **m), ball("ball", [.036, .466, .058], [.042, .026, .032], c, **m), box("lid_line", [.036, .466, .080], [.034, .007, .02], GR, mode="sub", **m),
         spl("brow", [(.004, .492, .078, .010), (.036, .502, .074, .012), (.064, .488, .054, .009)], c, .004, **m),
         box("nose", [0, .452, .083], [.034, .062, .034], c, cone=.45, round=.3, blend=.004), box("mouth", [0, .402, .075], [.062, .012, .03], GR, mode="sub", round=.5),
         spl("hair", [(0, .535, .045, .026), (.050, .520, .030, .026), (.075, .455, -.005, .024), (.072, .39, -.02, .020)], WD, .004, **m), grp("kilt", [box("cloth", [0, .135, .008], [.176, .120, .140], WD, cone=.18, round=.30), box("folds", [0, .115, .08], [.010, .10, .03], GR, mode="sub", repeat=lin(4, 1, 1, .036, 0, 0))]), box("belt", [0, .195, .006], [.160, .024, .140], c, round=.5)]
    return grp("small_person", g, at=[0, y, z], size=k)
def foot3(x, y, z, c=W, n=4, w=.034, claw=True, l=.20):
    g = [ball("pad", [x, y+.045, z-.02], [w*n*1.05, .115, l], c, blend=B)]
    g += [spl(f"toe{i}", [(x+(i-(n-1)/2)*w, y+.055, z+.02, w*.56), (x+(i-(n-1)/2)*w*1.12, y+.030, z+.085, w*.52)], WL, .006) for i in range(n)]
    if claw: g += [spl(f"claw{i}", [(x+(i-(n-1)/2)*w*1.12, y+.034, z+.098, w*.30), (x+(i-(n-1)/2)*w*1.15, y+.016, z+.128, .010)], WD) for i in range(n)]
    return g

# ---------------------------------------------------------------- the three heads: barrels a little wider than the log
def bear_head(P, y, r=.335, ears=True, rl=.30):
    w = P.l["w"]; P.R = r
    w.append(cyl("head", [0, y+.27, .0], r, .56, W, round=.28))
    P.face(y, (36, .350, .094, .044, 9), ((3, .398, .030), (15, .440, .046), (38, .470, .052), (60, .438, .040), (84, .33, .014)), (.30, .200, .20), .046)
    # one heavy muzzle with the mouth cut round it, corners drawn down
    g = [box("jaws", [0, y+.150, r-.055], [.40, .285, .34], W, round=.62), box("bridge", [0, y+.315, r-.045], [.180, .25, .17], W, round=.5, rotate=[-24, 0, 0], blend=.03), ball("nose", [0, y+.262, r+.105], [.215, .125, .13], W, blend=.015),
         ball("nostril", [.062, y+.255, r+.158], [.062, .048, .07], GR, mode="sub", rotate=[0, 0, 24], mirror="x"), box("split", [0, y+.215, r+.14], [.012, .075, .10], GR, mode="sub"),
         spl("mouth", [(0, y+.120, r+.125, .036), (.10, y+.124, r+.105, .037), (.170, y+.118, r+.045, .036), (.205, y+.096, r-.030, .030), (.228, y+.066, r-.090, .018)], GR, 0, mode="sub", mirror="x"),
         spl("upper_lip", [(0, y+.172, r+.122, .018), (.095, y+.176, r+.112, .020), (.178, y+.168, r+.058, .021), (.214, y+.138, r-.020, .021), (.226, y+.098, r-.075, .018)], WL, .008, mirror="x"),
         spl("lower_lip", [(0, y+.068, r+.118, .020), (.092, y+.070, r+.106, .021), (.170, y+.062, r+.050, .021), (.210, y+.058, r-.030, .020), (.226, y+.090, r-.078, .017)], WL, .008, mirror="x")]
    w.append(grp("muzzle", g))
    P.l["c"].append(grp("teeth", [spl(f"t{i}", [(x, y+.150, r+z, .020), (x, y+.112, r+z-.004, .015)], CRM) for i, (x, z) in enumerate(((.022, .094), (.063, .088)))]+[spl("fang", [(.112, y+.158, r+.076, .025), (.114, y+.076, r+.070, .009)], CRM), spl("back", [(.162, y+.148, r+.022, .021), (.162, y+.110, r+.018, .014)], CRM)], mirror="x"))
    if ears:
        P.R = rl; e = 46
        P.bands("w", "ear", [[(e, y+.56, .104), (e, y+.640, .104)]], .055, W); P.bands("k", "ear_rim", [[(e, y+.56, .090), (e, y+.640, .090)]], .066, BLK); P.bands("w", "ear_gap", [[(e, y+.555, .064), (e, y+.632, .062)]], .074, W); P.bands("r", "ear_bowl", [[(e, y+.550, .049), (e, y+.628, .049)]], .084, RED)
def tufts(P, y, rise, k=1.0, a=0):
    for q, n, rs, e, c in (("w", "tuft", (.092, .070, .028), 0, W), ("k", "tuft_rim", (.078, .056, .020), .010, BLK), ("w", "tuft_gap", (.052, .033, .012), .016, W), ("r", "tuft_red", (.038, .021, .010), .022, RED)):
        if q == "w" and n == "tuft" and rise < .03: continue
        v = {"tuft": (.0, .13, .235), "tuft_rim": (.0, .13, .215), "tuft_gap": (-.01, .11, .165), "tuft_red": (-.01, .10, .145)}[n]
        P.bands(q, n, [[(52+a, y+v[0]*k, rs[0]*k), (48+a, y+v[1]*k, rs[1]*k), (43+a, y+v[2]*k, max(.010, rs[2]*k))]], rise+e, c)
def eagle_head(P, y, r=.335, ears=True, rl=.30):
    w = P.l["w"]; P.R = r
    w.append(cyl("head", [0, y+.25, 0], r, .52, W, round=.26))
    P.face(y, (38, .335, .104, .047, 8), ((2, .372, .032), (14, .418, .048), (37, .452, .052), (62, .420, .042), (88, .33, .016)), (.32, .205, .20), .046)
    z = r-.335; beak = [(0, y+.300, .26+z, .105), (0, y+.300, .40+z, .100), (0, y+.235, .505+z, .080), (0, y+.120, .555+z, .052), (0, y+.010, .535+z, .018)]
    P.l["y"] += [grp("beak", [spl("curve", beak, YEL), box("cheeks", [0, y+.2, .45+z], [.176, 1, 1], YEL, mode="intersect"), ball("nostril", [.090, y+.285, .425+z], [.05, .040, .070], BLK, mode="sub", mirror="x"),
                             spl("mouth_line", [(.09, y+.190, .30+z, .012), (.09, y+.185, .42+z, .012), (.075, y+.135, .485+z, .010)], BLK, 0, mode="sub", mirror="x")])]
    # the red gape springs from under the beak and falls to the corners
    P.bands("r", "lips", [[(0, y+.190, .024), (22, y+.186, .028), (46, y+.160, .032), (68, y+.085, .026)], [(68, y+.080, .024), (52, y+.062, .024), (28, y+.072, .024), (0, y+.076, .022)]], .040, RED)
    P.bands("k", "gape", [[(0, y+.132, .034), (28, y+.128, .034), (54, y+.104, .020)]], .012, BLK)
    if ears: P.R = rl; tufts(P, y+.50, .050)
def raven_head(P, y, r=.295, ears=True, rl=.27, beak=1.0):
    w = P.l["w"]; P.R = r
    w.append(cyl("head", [0, y+.21, 0], r, .46, W, round=.22))
    P.face(y, (38, .285, .090, .041, 6), ((3, .322, .028), (16, .362, .044), (38, .392, .048), (62, .362, .038), (90, .27, .014)), (.28, .178, .18), .042)
    # long straight beak, black above, red below, the tip just dipping
    q = lambda t, up: (0, y+.225-.225*t*beak+up, r-.05+.40*t*beak)
    P.l["k"].append(grp("beak_upper", [spl("bar", [(*q(0, .02), .098), (*q(.4, .012), .082), (*q(.8, .004), .056), (*q(1.1, -.012), .036), (*q(1.24, -.045), .014)], BLK), box("cheeks", [0, y+.2, r+.2], [.158, 1, 1], BLK, mode="intersect"),
                    spl("nostril", [(.082, *q(.22, .035)[1:], .016), (.078, *q(.42, .030)[1:], .012)], RED, 0, mode="sub", mirror="x")]))
    P.l["r"].append(grp("beak_lower", [spl("bar", [(*q(0, -.075), .070), (*q(.4, -.060), .062), (*q(.8, -.045), .042), (*q(1.06, -.040), .018)], RED), box("cheeks", [0, y+.2, r+.2], [.134, 1, 1], RED, mode="intersect")]))
    P.bands("r", "lips", [[(8, y+.170, .024), (30, y+.150, .034), (54, y+.110, .034), (74, y+.045, .018)]], .026, RED); P.bands("k", "lip_line", [[(12, y+.085, .012), (30, y+.072, .016), (50, y+.040, .016), (64, y+.005, .010)]], .018, BLK)
    if ears: P.R = rl; tufts(P, y+.44, .024, .86)


def post_bear():
    P = Post(.30); H, k = 2.06, 1.55; log(P, H, .26, 1.45); w = P.l["w"]
    # the seated body, one blended mass
    body = [box("trunk", [0, .72, .0], [.44, .70, .32], W, round=.6), tube("upper_arm", [(.215, 1.00, .03, .080), (.262, .88, .06, .076), (.266, .720, .12, .068)]), tube("forearm", [(.266, .720, .12, .066), (.225, .645, .215, .060), (.160, .625, .285, .054)]),
            tube("thigh", [(.12, .40, .04, .105), (.215, .455, .13, .098), (.240, .500, .195, .086)]), tube("shin", [(.240, .500, .195, .082), (.228, .41, .20, .072), (.205, .33, .17, .066)])]
    w.append(grp("body", [grp("half", body, mirror="x", blend=B)]))
    w.append(grp("feet", foot3(.200, .26, .20), mirror="x", blend=B))
    w.append(small_man(.275, .215, 1.13))
    # broad paws closed round the little one's sides
    paw = [ball("palm", [.156, .615, .295], [.125, .175, .110], W)]
    for i in range(4): paw += [spl(f"finger{i}", [(.170, .676-i*.041, .328, .024), (.126, .670-i*.041, .356, .023), (.090, .664-i*.041, .342, .019)], WL, .004), spl(f"claw{i}", [(.088, .664-i*.041, .344, .014), (.060, .654-i*.041, .334, .010)], WD)]
    w.append(grp("paws", paw, mirror="x"))
    bear_head(P, 1.02); P.R = .30
    lay = put({}, P.done(), size=k)
    return ("Bear house post. Mass: one cedar log on its uncut foot; the front is hewn away to a slab, a bear sits before it, carved from the same wood: squat blended body, thick arms and thighs, broad paws with claws closed round a small standing person. The head is a barrel wider than the log, with cut eye sockets, short wide snout, open mouth with teeth and fangs; round ears lie on the log above. Paint only on ears, brows and eyes. Mirror x. A figure of our own, no family's crest.",
            tg("post", ["house post", "bear post", "carved post", "totem pole", "bear carving", "interior post"], "ground", lay, depicts="bear"), LL(lay))

def post_eagle():
    P = Post(.30); H, k = 2.06, 1.55; log(P, H, .26, 1.45); w = P.l["w"]
    w.append(box("saddle", [0, H, 0], [.26, .26, 1], WD, mode="sub"))                                                        # seat for the roof beam
    w.append(box("trunk", [0, .74, -.02], [.46, .84, .26], WD, round=.3))
    w.append(small_man(.262, .175, 1.16))
    # wings folded forward: shoulder, coverts, long feathers in steps
    P.R = .325
    w.append(grp("wing_mass", [cyl("shell", [0, .66, 0], .318, .78, WD, round=.1), box("side", [.25, .66, .02], [.27, 1, .50], WD, mode="intersect", rotate=[0, 0, 0])], mirror="x"))
    P.bands("w", "feathers", [[(40, .86, .052), (34, .66, .050), (31, .47, .040), (33, .385, .022)]], .062, WL); P.bands("w", "feathers", [[(58, .86, .056), (54, .62, .052), (52, .42, .042), (54, .33, .022)]], .046, W)
    P.bands("w", "feathers", [[(77, .86, .056), (75, .60, .054), (74, .38, .046), (76, .29, .022)]], .030, WL); P.bands("w", "feathers", [[(98, .86, .056), (97, .58, .054), (96, .38, .046), (97, .29, .022)]], .016, W)
    for q, e in ((36, .067), (55, .051), (75, .035), (97, .021)): P.bands("w", "quills", [[(q, .74, .010), (q-2, .56, .010), (q-3, .44, .010)]], e, WD)
    P.bands("w", "coverts", [[(q, .90, .052), (q-1, .80, .046), (q-1, .755, .026)] for q in (36, 52, 68, 84, 100)], .078, W)
    P.bands("w", "shoulder", [[(34, .955, .058), (58, .975, .080), (84, .965, .080), (104, .94, .06)]], .096, W); P.bands("w", "shoulder_cut", [[(50, .965, .030), (66, .975, .042), (84, .965, .030)]], .104, WD); P.bands("w", "shoulder_eye", [[(57, .968, .020), (74, .970, .022)]], .112, WL)
    # taloned feet on the foot of the log
    f = [tube("shank", [(.205, .43, .10, .070), (.205, .34, .17, .056), (.205, .315, .22, .050)])]
    for i, a in enumerate((-30, 0, 30)): f += [spl(f"toe{i}", [(.205, .315, .215, .036), (.205+.085*sin(a), .312, .215+.085*cos(a), .034), (.205+.125*sin(a), .285, .215+.115*cos(a), .028)], WL, .006), spl(f"talon{i}", [(.205+.125*sin(a), .290, .215+.115*cos(a), .022), (.205+.150*sin(a), .265, .215+.140*cos(a), .016), (.205+.150*sin(a), .225, .215+.142*cos(a), .010)], WD)]
    w.append(grp("feet", f, mirror="x", blend=.01))
    eagle_head(P, 1.04); P.R = .30
    lay = put({}, P.done(), size=k)
    return ("Eagle house post. Mass: one cedar log on its uncut foot, with a saddle cut in the top for the roof beam; the front is hewn away behind the figure. The eagle folds its wings forward round a small standing person: shoulder ovoid, a row of short coverts, four long stepped feathers with cut quills, bare wood; two taloned feet grip the foot of the log. Barrel head with cut sockets, heavy brow, strongly hooked yellow beak, red mouth, pointed tufts on the log above. Mirror x. A figure of our own.",
            tg("post", ["house post", "eagle post", "carved post", "totem pole", "eagle carving", "thunderbird post"], "ground", lay, depicts="eagle"), LL(lay))

def post_raven_painted():
    P = Post(.27); H, k = 2.06, 1.55; w = P.l["w"]
    w += [cyl("trunk", [0, H/2, 0], P.R, H, W, round=.03), cyl("foot", [0, .13, 0], P.R+.022, .26, "#a06a3a", round=.05), cyl("foot_cut", [0, .275, 0], P.R+.004, .03, WD),
          cyl("top", [0, 1.93, 0], P.R+.018, .26, WL, round=.05)]
    # breast stands proud of the log, wings painted on its round
    P.wrap(d_wing(), 61, .735, "wing", .016); P.wrap(d_breast(), 0, .72, "breast", .016)
    P.bands("w", "breast_wood", [[(0, .92, .10), (0, .58, .075)]], .004, WL)
    P.bands("k", "claws", [[(8+i*13, .405, .020), (8+i*14, .345, .022), (9+i*15, .285, .012)] for i in range(3)], .040, BLK); P.bands("r", "shank", [[(8, .445, .024), (24, .455, .030), (36, .435, .022)]], .028, RED)
    raven_head(P, 1.10, .295); P.R = .27
    lay = put({}, P.done(), size=k)
    return ("Painted raven post. Mass: a slim round cedar log that stays whole, with a collar left at foot and head; nothing is hewn away but the eye sockets. All the pattern is flat, bold paint relief that follows the round: on each side a folded wing with an eye in its shoulder and red and blue-green split feathers in a black line, red chevrons down the breast, black claws at the foot. Head a little wider than the log; a long straight beak, black above and red below, points down to the breast. Mirror x. A figure of our own.",
            tg("post", ["house post", "raven post", "painted post", "totem pole", "raven carving", "crest pole"], "ground", lay, depicts="raven"), LL(lay))

def flat_layers(d, z, rises):
    """{layer: shapes} of a flat design as raised slabs on the plane z; strokes lie at the slab's top, so that they keep their full width there."""
    out = {}
    for k, c in COL.items():
        if not d.a[k]: continue
        h = rises[k]; q = lambda items, dz, e: [x for it in items for x in d.prims([it], c, z+(max(0, h-.45*max(r for _, _, r in it[1])) if it[0] == "st" else 0)+dz, e)]
        kids = [grp("adds", q(d.a[k], 0, .16))]
        if d.c[k]: kids.append(grp("cuts", q(d.c[k], .004, .3)+(q([i for i in d.c[k] if i[0] == "st"], -h, .3) if h > .03 else []), mode="sub"))
        out[NAMES[KEY[k]]] = [grp(k, kids+q(d.b[k], 0, .16)+[box("slab", [0, 0, z+h/2-.025], [9, 9, h+.05], c, mode="intersect")])]
    return out
def post_orca():
    H, w, dp = 3.2, .86, .62; d = d_orca(); z = dp/2
    wood = [bx("shaft", -w/2, w/2, .3, H-.3, -dp/2, dp/2, W, .02), bx("foot", -w/2-.09, w/2+.09, 0, .50, -dp/2-.09, dp/2+.09, WL, .04), bx("head", -w/2-.09, w/2+.09, H-.52, H, -dp/2-.09, dp/2+.09, WL, .04)]
    wood += [grp("adze", [ball("scoop", R([x, v, -dp/2]), [.26, .42, .04], "#92603a", rotate=[0, 0, a]) for x, v, a in ((-.2, .8, 4), (.16, 1.12, -5), (-.12, 1.5, 3), (.2, 1.86, 6), (-.18, 2.2, -4), (.12, 2.45, 2))], mode="sub"),
             grp("adze_side", [ball("scoop", R([w/2, v, q]), [.04, .42, .24], "#92603a") for v, q in ((.82, .1), (1.2, -.12), (1.62, .08), (2.0, -.1), (2.36, .1))], mode="sub", mirror="x")]
    lay = {"Wood": wood}
    for n, g in flat_layers(d, 0, {"black": .042, "red": .024, "blue": .024, "cream": .030}).items(): lay[n] = [grp("on_face", g, at=[0, 1.585, z])]
    return ("Whale house post. Mass: a squared cedar post with a thicker block left at head and foot. Added on the front: a killer whale in flat relief curving down the shaft, one swelling black form cut flat, 4 cm proud: tall fin, blowhole, open mouth with teeth, breast fin, flukes; windows cut through the black show red and blue-green split forms with bare edges. Adze scoops on the sides and back. Not symmetric. A design of our own.",
            tg("post", ["house post", "whale post", "orca post", "killer whale carving", "carved post", "crest post"], "ground", lay, depicts="orca"), LL(lay))

def beam_eyes():
    d = d_beam(); X, h, D = 1.5, .62, .62; b = .98
    wood = [bx("beam", -X, X, 0, h, -D/2, D/2, W, 0),
            grp("waist", [bx("top", -(X-b), X-b, h-.055, h+.2, -1, 1, WL), grp("arch", [cyl("round", [0, -1.32+.11, 0], 1.32, 2, WD, axis="z"), bx("span", -(X-b), X-b, -1, .3, -1, 1, WD, mode="intersect")]), bx("face", -(X-b), X-b, -1, 1, D/2-.045, D, W, mirror="z")], mode="sub"),
            grp("adze", [ball("scoop", R([x, v, D/2-.045]), [.24, .15, .03], "#92603a", rotate=[0, 0, a]) for x, v, a in ((-.36, .42, 5), (-.13, .30, -4), (.12, .44, 3), (.36, .32, -6), (.0, .19, 0))], mode="sub", mirror="z")]
    lay = {"Wood": wood}
    for n, g in flat_layers(d, 0, {"black": .020, "red": .014, "blue": .011}).items():
        lay[n] = [grp("both_faces", [grp("on_end", g, at=[X-b/2, h/2+.01, D/2])], mirror="xz")]
    return ("Beam with painted ends. Mass: one squared cedar beam 3 m long, both ends cut flat and square over the full section, so that beams run on in a row at a pitch of 3 m. Cut: the middle is hewn thinner on the top and both faces and arched underneath, adze scoops in it. Added: on each end block, front and back, one crest-style design as thin raised paint: a great ovoid eye, a red split U towards the middle, red and blue-green feathers under it, black line round all. Mirror x and z.",
            tg("beam", ["roof beam", "house beam", "carved beam", "painted beam", "crossbeam", "lintel"], "ground", lay), LL(lay))


def house_pole():
    """Three beings on one log of .30, 3.32 high: eagle over raven over bear."""
    P = Post(.30); w = P.l["w"]; f, st = .26, .96
    w += [cyl("trunk", [0, 1.6, 0], .30, 3.2, W), cyl("foot", [0, f/2, 0], .375, f, "#94603a", round=.10), cyl("neck", [0, 3.17, 0], .27, .08, WD), cyl("cap", [0, 3.255, 0], .325, .13, WL, round=.18)]
    def sunk(y, h): P.R = .30; P.body(y, h)
    # bear: drawn-up legs, arms across, broad paws
    sunk(f+.01, .37)
    P.bands("r", "arm", [[(84, f+.33, .060), (78, f+.24, .064), (56, f+.215, .052), (36, f+.24, .044)]], .030, RED); P.bands("w", "leg", [[(78, f+.07, .066), (62, f+.135, .070), (42, f+.115, .060), (32, f+.05, .050)]], .046, W)
    P.bands("w", "fingers", [[(32-i*9, f+.290, .025), (31-i*9, f+.215, .024)] for i in range(4)], .060, WL); P.bands("k", "claws", [[(31-i*9, f+.205, .017), (30-i*9, f+.165, .010)] for i in range(4)], .066, BLK); P.bands("w", "toes", [[(12+i*13, f+.060, .030), (12+i*13, f+.030, .030)] for i in range(3)], .074, WL)
    bear_head(P, f+.38, .318, False); y = f+st+.02
    # raven: black folded wings with an eye in the shoulder, claws on the bear's brow
    sunk(y, .36)
    P.bands("k", "wing", [[(58, y+.31, .062), (74, y+.32, .072), (90, y+.31, .060)], [(44, y+.28, .022), (38, y+.15, .036), (40, y+.02, .024)], [(62, y+.27, .034), (58, y+.14, .038), (60, y+.0, .024)], [(86, y+.27, .046), (81, y+.14, .040), (82, y+.0, .024)]], .040, BLK)
    P.bands("b", "wing_joint", [[(64, y+.315, .034), (74, y+.320, .042), (85, y+.315, .034)]], .050, TEAL); P.bands("k", "wing_heart", [[(71, y+.317, .019), (78, y+.317, .019)]], .058, BLK); P.bands("r", "feather", [[(48, y+.21, .010), (48, y+.12, .022), (50, y+.04, .008)], [(70, y+.21, .010), (69, y+.12, .022), (70, y+.04, .008)]], .024, RED)
    P.bands("w", "breast", [[(0, y+.30, .09), (0, y+.20, .08)]], .010, W); P.bands("r", "chevron", [[(0, y+v, .020), (9, y+v+.03, .016), (16, y+v+.07, .010)] for v in (.20, .13)], .020, RED)
    P.bands("k", "claws", [[(8+i*11, y+.075, .022), (7+i*11, y+.02, .024), (7+i*11, y-.045, .014)] for i in range(3)], .062, BLK)
    raven_head(P, y+.40, .315, False, beak=.80); y = f+2*st+.0
    # eagle: blue-green wings, talons
    sunk(y, .38)
    P.bands("b", "wing", [[(40+i*18, y+.29, .038), (36+i*18, y+.15, .042), (37+i*18, y+.02-.01*i, .022)] for i in range(3)], .040, TEAL); P.bands("k", "shoulder", [[(36, y+.335, .040), (62, y+.345, .050), (88, y+.335, .050)]], .054, BLK); P.bands("r", "shoulder_red", [[(46, y+.340, .018), (64, y+.345, .024), (82, y+.340, .018)]], .062, RED)
    P.bands("w", "breast", [[(0, y+.30, .09), (0, y+.18, .08)]], .010, W); P.bands("r", "heart", [[(0, y+.115, .024), (12, y+.165, .024), (17, y+.235, .012)]], .022, RED); P.bands("y", "talons", [[(8+i*11, y+.090, .026), (7+i*11, y+.035, .026), (7+i*11, y-.02, .012)] for i in range(3)], .064, YEL)
    eagle_head(P, y+.39, .318, False)
    return P.done()
def house_tall_pole():
    import sh20
    about, tags, layers = sh20.house_tall_pole(); old = {"foot", "trunk", "neck", "head"}; D = 1.45
    keep = [x for x in layers[0]["shapes"] if not (x["name"] in old or x["name"].startswith(("band", "g0_", "g1_", "g2_", "side0", "side1", "side2")))]
    pole = put({}, house_pole(), at=[0, 0, D+.34], size=1.2)
    lay = {"Wood": keep+pole.pop("Wood"), **pole}; lay["Wood"].append(bx("tie", -.16, .16, 3.55, 3.75, D, D+.30, "#6b4630"))
    tags = {**tags, "layers": {**{n: CEDAR if n == "Wood" else PAINTED for n in lay}, "Wood_door": CEDAR}}
    return ("Mass: a tall two storey plank house with a single sloping roof of long boards, a band beam between the floors, four square window openings with frames in the front, plank door in the side wall (moving). Against the middle of the front one round cedar pole, tied to the wall and carved into three beings that keep its cylinder: bodies sunk into the wood, limbs and wings left standing as bold bands; above an eagle with hooked beak, then a raven with a long beak and folded wings, its claws on the brow of a bear with a toothed muzzle. Heads mirrored in x. Figures of our own.",
            tags, LL(lay)+[layers[1]])


def main(args):
    if args == ["flat"]: return flat()
    nf = ROOT/"_scratch/he38/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tag, layers = globals()[t](); d = ROOT/FN/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tag, "layers": layers}, indent=1, default=float))
        print(f"{FN}{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__": main(sys.argv[1:])
