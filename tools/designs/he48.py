"""HE48 Chinese showpiece props: palace lantern, dragon vase, square ding, scholar's rock, pipa; chime bells, horseshoe chair, lacquer screen, guandao, tiger shield.
Usage: python tools/designs/he48.py [type ...]   (writes candidates/c01.json)

New here: hx() six-sided prisms with a flat to the front, hexroof(), small_dragon() a corner dragon in ten strokes, tassel(), taotie() a beast mask in crisp raised bands."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame, curve, Field
from sh23 import M, tags, bx, rod, count, floor, sin, cos, MARBLE
from he41 import dhead, dbody, dleg, cloud, pearl, lock, clean
from he42 import wrap, whisk
from he16 import fine, up
X = dict(mirror="x")
RW, RW_L, RW_D = "#6e3522", "#8a4a2e", "#3d1b10"      # rosewood of the pack
BR, BR_L, BR_D = "#b08d3f", "#cfa954", "#6e5420"
RED, RED_D = "#a92f24", "#741c15"
FUN, TYPES = {}, {}
def design(p):
    def f(fn): t = p.split("/")[-1]; TYPES[t] = "chinese/props/"+p; FUN[t] = fn; return fn
    return f
def part(layers, joint="loose", pivot=None, axis=None, **k):
    d = {"layers": layers, "joint": joint, **k}
    if pivot is not None: d["pivot"] = R(pivot)
    if axis: d["axis"] = axis
    return d
def cspline(pts, m):
    """m points on a smooth curve through pts (any number of columns), even in the parameter."""
    c = curve(pts) if len(pts[0]) >= 2 else pts; return c[np.linspace(0, len(c)-1, m).round().astype(int)]
def spiral(cx, cy, r, a0, turns, hand, t, z=0, k=9, end=.30, t1=.7):
    return [(cx+r*(1-(1-end)*i/k)*cos(a0+hand*360*turns*i/k), cy+r*(1-(1-end)*i/k)*sin(a0+hand*360*turns*i/k), z, t*(1-(1-t1)*i/k)) for i in range(k+1)]
def torus(n, c, r, t, col, plane="xy", a0=0, a1=360, k=12, **q):
    f = {"xy": lambda a, b: (a, b, 0), "yz": lambda a, b: (0, b, a), "xz": lambda a, b: (a, 0, b)}[plane]
    return spl(n, [(*(np.array(c)+f(r*cos(a0+(a1-a0)*i/k), r*sin(a0+(a1-a0)*i/k))), t) for i in range(k+1)], col, **q)

# ================================================================ palace lantern
HEX = 1.0                               # what a polygon's size means: half size = distance to the corner
def hx(n, r, y0, y1, c, **k): return S("polygon", n, [0, (y0+y1)/2, 0], [2*r*HEX, y1-y0, 2*r*HEX], c, points=6, rotate=[0, 30, 0], **k)
def hring(n, r, ri, y0, y1, c, **k): return grp(n, [hx("o", r, y0, y1, c, round=.12), hx("i", ri, y0-.05, y1+.05, c, mode="sub")], **k)
def hexroof(n, r0, r1, y0, y1, c):
    a = r0*cos(30); return grp(n, [box(f"slab{i}", [0, (y0+y1)/2, 0], [4*r0, y1-y0, 2*a], c, cone=1-r1/r0, rotate=[0, 60*i, 0], **({"mode": "intersect"} if i else {})) for i in range(3)])
def small_dragon(C, D, G, E):
    """Neck and head in the yz plane looking along +z, about 1 long; the neck starts at the origin."""
    s = lambda n, p, c=C, b=.02, **k: spl(n, p, c, b, **k)
    return [s("neck", [(0, -.42, -.16, .13), (0, -.14, -.02, .15), (0, .10, .12, .14), (0, .26, .34, .125)]), ball("cranium", [0, .32, .46], [.30, .28, .34], C, blend=.04), box("snout", [0, .315, .68], [.21, .12, .36], C, round=.6, blend=.04),
            ball("nose", [0, .385, .82], [.20, .13, .14], C, blend=.02), s("jaw", [(0, .19, .50, .085), (0, .115, .68, .062), (0, .125, .84, .040)]), ball("eye", [.115, .40, .58], [.10]*3, E, **X),
            s("brow", [(.03, .45, .68, .025), (.12, .48, .60, .045), (.17, .46, .45, .02)], D, 0, **X), s("horn", [(.08, .42, .46, .050), (.12, .60, .30, .042), (.14, .66, .08, .032), (.15, .80, -.05, .012)], D, 0, **X),
            s("mane", [(.13, .32, .40, .060), (.20, .36, .20, .052), (.21, .50, .0, .014)], D, 0, **X), s("mane2", [(.13, .20, .38, .060), (.21, .16, .18, .050), (.21, .26, -.04, .014)], D, 0, **X),
            s("beard", [(0, .10, .58, .045), (0, -.02, .50, .038), (0, -.08, .40, .012)], D, 0), s("fang", [(.075, .28, .79, .026), (.078, .20, .80, .012)], E, 0, **X),
            *[s(f"fin{i}", [(0, y, z, .05), (0, y+.10, z-.12, .034), (0, y+.20, z-.14, .012)], D, 0) for i, (y, z) in enumerate(((.14, .02), (-.03, -.10)))]]
def tassel(n, y1, l, r, c, cd, k=11):
    """Silk tassel hanging from y1: a bundle that swells a little and is cut into strands."""
    return grp(n, [lathe("bundle", [0, y1-l/2, 0], [[r*1.05, -l/2], [r*1.08, -l*.42], [r*1.0, -l*.1], [r*.92, l*.30], [r*.72, l*.43], [r*.45, l*.5]], c),
                   box("strands", [0, y1-l*.56, 0], [r*.13, l*.96, r*.50], cd, mode="sub", repeat=rad(k, r*1.05))])
@design("lighting/lantern_palace")
def lantern_palace():
    C, D, G = "#6b3323", "#86452f", "#2f140d"; W, B, P, T = [], [], [], []
    r1, r2, r3 = .182, .236, .30; a1, a2 = r1*cos(30), r2*cos(30); y = dict(b0=.262, b1=.292, m0=.535, m1=.560, u0=.578, u1=.690, t=.716)
    # frame
    W += [hx("floor", r1+.006, y["b0"], y["b0"]+.014, C), hring("low_rail", r1+.008, r1-.026, y["b0"], y["b1"], C), hring("low_lip", r1+.018, r1-.02, y["b0"]+.004, y["b0"]+.013, D), hring("mid_rail", r1+.008, r1-.026, y["m0"], y["m1"], C),
          hring("mid_lip", r1+.028, r1-.02, y["m1"]-.004, y["m1"]+.008, D), hring("up_foot", r2+.006, r1-.02, y["m1"]+.006, y["u0"], C), hring("up_rail", r2+.008, r2-.028, y["u1"], y["t"]-.006, C), hring("up_lip", r2+.022, r2-.03, y["t"]-.010, y["t"]+.004, D)]
    W += [grp("Posts", [cyl("post_low", [0, (y["b1"]+y["m0"])/2, 0], .0135, y["m0"]-y["b1"]+.02, C, repeat=rad(6, r1-.008)), box("post_up", [0, (y["u0"]+y["u1"])/2, 0], [.026, y["u1"]-y["u0"]+.02, .026], C, repeat=rad(6, r2-.008), round=.2),
                        *[cyl(f"collar{i}", [0, q, 0], .0175, .010, D, round=.4, repeat=rad(6, r1-.008)) for i, q in enumerate((.305, .520))]], rotate=[0, 30, 0])]
    def sides(n, kids, a): return grp(n, [grp("s", kids)], repeat=rad(6, a))
    def rect(n, w, y0, y1, t, d, c): return grp(n, [bx("o", -w/2, w/2, y0, y1, -d/2, d/2, c), bx("i", -w/2+t, w/2-t, y0+t, y1-t, -d, d, c, mode="sub")])
    W += [sides("Low_frames", [rect("f", r1-.012, y["b1"]-.006, y["m0"]+.006, .015, .014, D)], a1-.004), sides("Up_frames", [rect("f", r2-.016, y["u0"]-.006, y["u1"]+.006, .015, .014, D)], a2-.004)]
    P += [box("pane_low", [0, (y["b1"]+y["m0"])/2, 0], [r1-.014, y["m0"]-y["b1"]+.004, .006], "#ead9b2", repeat=rad(6, a1-.008)), box("pane_up", [0, (y["u0"]+y["u1"])/2, 0], [r2-.018, y["u1"]-y["u0"]+.004, .006], "#ead9b2", repeat=rad(6, a2-.008))]
    # gilt cartouches, a quarter drawn
    t = .0034
    def q(n, pts, c=BR, **k): return spl(n, pts, c, **k)
    low = grp("cart", [{**q("ring", [(.043, -.001, 0, t), (.043, .050, 0, t), (.043, .066, 0, t), (.026, .083, 0, t), (.026, .083, 0, t), (0, .091, 0, t)], BR_L), "curvature": .3}, q("c0", [(.066, .040, 0, .002), *spiral(.054, .088, .013, -20, 1.2, 1, t)]), q("c1", [(.052, .099, 0, t), *spiral(.026, .101, .010, 30, 1.1, 1, t)]),
                       ball("bud", [0, .101, 0], [.013, .015, .009], BR_L), ball("leaf", [.062, .068, 0], [.009, .024, .007], BR, rotate=[0, 0, 12]), ball("bead", [.056, .018, 0], [.008, .008, .008], BR), ball("bead2", [.056, .001, 0], [.012, .012, .008], BR_L)], mirror="xy")
    upq = grp("cart", [{**q("ring", [(-.001, .034, 0, t), (.054, .034, 0, t), (.068, .022, 0, t), (.068, -.001, 0, t)], BR_L), "curvature": .15}, q("c0", [(.052, .043, 0, .002), *spiral(.083, .033, .011, 120, 1.2, -1, t)]), ball("bead", [.085, .012, 0], [.009, .012, .007], BR), ball("bud", [.028, .042, 0], [.022, .008, .007], BR)], mirror="xy")
    B += [grp("Gilt_low", [grp("s", [fine("f", [low])], at=[0, (y["b1"]+y["m0"])/2, 0])], repeat=rad(6, a1-.0030)), grp("Gilt_up", [grp("s", [fine("f", [upq])], at=[0, (y["u0"]+y["u1"])/2, 0])], repeat=rad(6, a2-.0030))]
    # carved aprons under both boxes, a crest over the roof edge
    cv = lambda n, pts, c=D: spl(n, pts, c)
    def apron(w, s=1): return fine("f", [grp("half", [cv("arm", [(w*.98, .0, 0, .010), (w*.72, -.012*s, 0, .0085), (w*.45, -.006*s, 0, .0065), (w*.30, -.012*s, 0, .005)]), cv("curl", [(w*.94, -.004, 0, .008), *spiral(w*.70, -.022*s, .012, 60, 1.15, -1, .0052)]), cv("curl2", spiral(w*.32, -.014*s, .011, 150, 1.15, 1, .0050))], **X), ball("drop", [0, -.018*s, 0], [.020, .034*s, .013], D)])
    W += [sides("Apron_low", [grp("p", [apron(.090)], at=[0, y["b0"]+.002, 0])], a1-.006), sides("Apron_up", [grp("p", [apron(.117)], at=[0, y["m1"]+.008, 0])], a2-.008), sides("Crest", [grp("p", [apron(.110, -1)], at=[0, y["t"]+.000, 0])], a2-.002)]
    W += [hexroof("Roof", r2+.004, .040, y["t"]-.004, .775, "#7d3a28"), grp("Hips", [spl("hip", [(0, y["t"]+.004, r2-.004, .010), (0, .748, r2*.55, .009), (0, .778, .034, .009)], C)], repeat=None)]
    W[-1] = grp("Hips", [grp("h", [grp("hip", [spl("hip", [(0, .722, 0, .011), (0, .749, -.105, .010), (0, .780, -.205, .010)], C)])], repeat=rad(6, r2-.002))], rotate=[0, 30, 0])
    W += [grp("Dragons", [grp("d", [grp("k", small_dragon(C, D, G, D), size=.118, at=[0, .730, 0])], repeat=rad(6, r2-.002))], rotate=[0, 30, 0])]
    W += [grp("Knees", [grp("d", [fine("f", [spl("knee", [(0, .562, -.050, .008), (0, .535, -.040, .009), (0, .515, -.018, .006), *[(0, .522+b, -.032+a, .0045) for a, b, *_ in spiral(0, 0, .010, 0, 1.0, 1, 1, k=6)]], D)])], repeat=rad(6, r2+.004))], rotate=[0, 30, 0])]
    # crown
    B += [lathe("finial", [0, .800, 0], [[.044, -.030], [.046, -.022], [.030, -.014], [.018, -.004], [.022, .004], [.032, .014], [.032, .024], [.018, .034], [.012, .044], [.016, .052], [.010, .058]], BR), torus("eye", [0, .884, 0], .021, .0065, BR_L)]
    B += [grp("Stays", [grp("s", [fine("f", [spl("stay", [(0, .752, .020, .0045), (0, .768, -.060, .0042), (0, .800, -.140, .0042), (0, .845, -.205, .0042), (0, .853, -.226, .0045)], BR_D)])], repeat=rad(6, r2-.004))], rotate=[0, 30, 0])]
    # tassels
    rt = r2+.066
    cap = lambda y1: lathe("cap", [0, y1, 0], [[.0135, -.026], [.0165, -.020], [.0165, -.008], [.0110, -.004], [.0110, .002], [.0155, .008], [.0145, .016], [.008, .024]], BR_L)
    B += [grp("Caps", [grp("c", [cap(.487)], repeat=rad(6, rt))], rotate=[0, 30, 0]), cap(.196)]
    T += [grp("Tassels", [grp("t", [cyl("cord", [0, .620, 0], .0062, .250, RED_D), ball("knot", [0, .560, 0], [.022, .018, .022], RED), tassel("silk", .466, .205, .0165, RED, RED_D)], repeat=rad(6, rt))], rotate=[0, 30, 0]),
          cyl("cord", [0, .238, 0], .0062, .060, RED_D), tassel("silk", .175, .175, .0175, RED, RED_D)]
    X_ = [cyl("candle", [0, .315, 0], .018, .082, "#e6dcc0"), cyl("wick", [0, .361, 0], .003, .016, "#2b2b2b")]
    about = ("Mass: a tall six-sided box under a wider, lower one, both open frames: ring rails of a hexagon minus a hexagon, round posts, one framed silk pane repeated six times. Low six-sided roof cut from three tapered slabs, hips, a turned brass finial with an eye to hang it by. Each upper corner grows into a dragon head that holds a tassel; "
             "brass stays run from the heads to the finial. Gilt cartouche drawn as a quarter, mirrored and repeated; scrolled aprons under both boxes, a crest above. A candle stands inside. Lowest tassel on y 0, eye on top.")
    return about, tags("lantern", ["palace lantern", "chinese lantern", "hanging lantern", "dragon lantern", "hexagonal lantern"], "ceiling", {"Wood": M("lumber", finish=["carved", "varnished"]), "Silk": M("silk"), "Brass": M("brass"), "Silk_red": M("silk"), "Wax": M("wax")},
                       setting=["palace", "temple", "home"], sockets={"flame": {"for": "fire", "at": [0, .365, 0], "size": .02}}), [L("Wood", W, .45), L("Silk", P, .7), L("Brass", B, .35, 1), L("Silk_red", T, .7), L("Wax", X_, .5)]

# ================================================================ writing
def main(args):
    for t in args or TYPES:
        about, tg, layers = FUN[t](); d = ROOT/TYPES[t]/"candidates"
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"c01.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
if __name__ == "__main__": main(sys.argv[1:])
