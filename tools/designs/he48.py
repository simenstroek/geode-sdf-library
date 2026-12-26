"""HE48 Chinese showpiece props: palace lantern, dragon vase, square ding, scholar's rock, pipa; chime bells, horseshoe chair, lacquer screen, guandao, tiger shield.
Usage: python tools/designs/he48.py [type ...]   (writes candidates/c01.json)

New here: hx() six-sided prisms with a flat to the front, hexroof(), small_dragon() a corner dragon in ten strokes, tassel(), taotie() a beast mask in crisp raised bands."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame, curve, Field, rot, euler
from kr01 import nspline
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
            s("brow", [(.03, .45, .68, .025), (.12, .48, .60, .045), (.17, .46, .45, .02)], D, 0, **X), s("horn", [(.08, .42, .46, .050), (.12, .60, .30, .042), (.14, .66, .08, .034), (.15, .75, .0, .034)], D, 0, **X),
            s("mane", [(.13, .32, .40, .060), (.20, .36, .20, .052), (.21, .47, .04, .038)], D, 0, **X), s("mane2", [(.13, .20, .38, .060), (.21, .16, .18, .050), (.21, .24, .0, .038)], D, 0, **X),
            s("beard", [(0, .10, .58, .045), (0, -.02, .50, .038), (0, -.07, .42, .030)], D, 0), s("fang", [(.075, .28, .79, .026), (.078, .20, .80, .012)], E, 0, **X),
            *[s(f"fin{i}", [(0, y, z, .05), (0, y+.10, z-.12, .034), (0, y+.18, z-.14, .034)], D, 0) for i, (y, z) in enumerate(((.14, .02), (-.03, -.10)))]]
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
    W += [sides("Apron_low", [grp("p", [apron(.090)], at=[0, y["b0"]+.002, 0])], a1-.006), sides("Apron_up", [grp("p", [apron(.117)], at=[0, y["m1"]+.008, 0])], a2-.008), sides("Crest", [grp("p", [apron(.110, -1), ball("ruyi", [0, .030, 0], [.040, .024, .014], D), ball("ruyi_low", [0, .008, 0], [.060, .022, .014], D)], at=[0, y["t"]+.000, 0])], a2-.002)]
    W += [grp("Roof", [hexroof("body", r2+.004, .040, y["t"]-.004, .775, "#7d3a28"), *[box(f"batten{i}", [0, .75, 0], [.0025, .3, 1], "#4e2116", rotate=[0, 15*i, 0], mode="seam", blend=.0035) for i in range(12) if i % 4 != 2]]), grp("Hips", [spl("hip", [(0, y["t"]+.004, r2-.004, .010), (0, .748, r2*.55, .009), (0, .778, .034, .009)], C)], repeat=None)]
    W[-1] = grp("Hips", [grp("h", [grp("hip", [spl("hip", [(0, .722, 0, .011), (0, .749, -.105, .010), (0, .780, -.205, .010)], C)])], repeat=rad(6, r2-.002))], rotate=[0, 30, 0])
    W += [grp("Dragons", [grp("d", [grp("k", small_dragon(C, D, G, "#b98d5a"), size=.118, at=[0, .730, 0])], repeat=rad(6, r2-.002))], rotate=[0, 30, 0])]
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

# ================================================================ dragon vase
def bend(k, f, rm):
    """Lay a flat relief on a turned body of radius f(y): x is measured round it at radius rm, z along the surface normal. Groups turn as one piece."""
    out = []
    def P(x, y, z):
        th = x/rm; dy = (f(y+.002)-f(y-.002))/.004; n = np.array([1, -dy])/math.hypot(1, dy); r = f(y)+z*n[0]
        return np.array([r*math.sin(th), y+z*n[1], r*math.cos(th)]), rot([0, math.degrees(th), 0]) @ rot([-math.degrees(math.asin(n[1])), 0, 0])
    for q in k:
        q = dict(q)
        if "points" in q:
            p = np.array(q["points"], float); span = np.abs(np.diff(p[:, 0])).sum()
            if span > .5*rm: c = curve(p); m = max(len(p), math.ceil(span/(rm*.40))+1); p = c[np.linspace(0, len(c)-1, m).round().astype(int)]
            q["points"] = [R((*P(*a[:3])[0], a[3])) for a in p]
        else:
            at, B = P(*q["at"])
            if "axis" in q: g = {x: q.pop(x) for x in ("mode", "blend") if x in q}; q = grp(q["name"], [{**q, "at": [0, 0, 0], "blend": 0}], at=R(at), rotate=euler(B), **g)
            else: q["at"] = R(at); q["rotate"] = euler(B @ rot(q.get("rotate", [0, 0, 0])))
        out.append(q)
    return out
def oneside(k):
    """The visible half of a mirrored head laid in profile."""
    return [{a: b for a, b in q.items() if a != "mirror"} for q in k]
@design("ceramics/vase_dragon")
def vase_dragon():
    H = .72; BL, BLD, WH, WD = "#2b4a86", "#1d3363", "#e3e0d5", "#c9c8c0"
    f = nspline([(0, .098), (.03, .094), (.10, .106), (.22, .138), (.36, .177), (.45, .190), (.52, .180), (.57, .150), (.605, .105), (.63, .070), (.655, .062), (.685, .070), (H, .094)])
    ys = [H*(i/21) for i in range(22)]; prof = lambda g, a, b, m, d=0: [R((max(0, g(a+(b-a)*i/(m-1))+d), a+(b-a)*i/(m-1))) for i in range(m)]
    body = [lathe("body", [0, 0, 0], prof(f, 0, H-.004, 22), BL), cyl("foot", [0, .009, 0], .101, .018, WH, round=.3), torus("lip", [0, H-.006, 0], .091, .0085, WH, "xz", k=16),
            lathe("neck", [0, 0, 0], prof(f, .628, H-.006, 10, .0030), WH), cyl("neck_ring", [0, .630, 0], .076, .010, WH, round=.5)]
    sc = .205; rm = .165; g = lambda y: f(y*sc)/sc; P = dict(C="#e6e3d8", G="#4a6299", D="#f0eee5", E="#f3efe2", F="#c9c8c0")
    U = lambda th, y: (math.radians(th)*rm/sc, y/sc)
    way = [(14, .470, .110), (34, .505, .128), (62, .500, .140), (88, .435, .150), (112, .365, .152), (145, .340, .152), (175, .390, .152), (203, .455, .150), (235, .470, .148), (265, .410, .146), (288, .320, .142), (318, .255, .136), (355, .262, .128), (392, .290, .112), (420, .240, .088), (445, .180, .062), (472, .170, .042), (495, .200, .028)]
    path = [(*U(a, b), r) for a, b, r in way]
    k = dbody(path, P, 1, .035, step=1.78, t0=.22, fin=2.5, belly=2.1, fl=-.02)
    def leg(n, pts, aim, **q): return dleg(n, [U(*p) for p in pts], aim, P, z=.02, **q)
    k += [*leg("fore", [(78, .455), (56, .425), (40, .372), (20, .368)], 185, r=.092, cl=.15), *leg("fore2", [(118, .375), (128, .300), (108, .245), (92, .222)], 215, r=.092, cl=.14), *leg("hind", [(250, .440), (276, .480), (296, .440), (312, .420)], -20, r=.092, cl=.14),
          *leg("hind2", [(335, .262), (322, .195), (345, .165), (366, .172)], 20, r=.086, cl=.14, elbow=200)]
    for i, (a, y, s, t, tl) in enumerate(((-46, .345, .80, 0, False), (150, .245, .95, 10, True), (228, .335, .95, 0, True), (165, .485, .80, -8, True), (30, .160, .85, 0, True))): k.append({**(c := cloud(f"cloud{i}", *U(a, y), s, P, t, tail=tl)), "at": [*c["at"][:2], -.045]})
    k += pearl("pearl", *U(-52, .478), .115, P, (150, 85, 215))
    k = bend(k, g, rm/sc)
    hd = grp("Head", [grp("h", oneside(whisk(dhead(P))), rotate=[0, -90, 0])], at=[0, 0, 0], rotate=[0, 0, -8], size=.72)
    k += bend([{**hd, "at": [*U(0, .462), .06]}], g, rm/sc)
    # breaking waves round the foot, a cloud collar on the shoulder: one lobe each, repeated
    wv = [grp("wave", [cyl("hump", [0, 0, 0], .034, .012, WH, axis="z", round=.3), cyl("w1", [0, 0, .006], .0255, .012, BL, axis="z", mode="sub"), cyl("h2", [0, 0, 0], .0205, .012, WH, axis="z", round=.3), cyl("w2", [0, 0, .006], .0125, .012, BL, axis="z", mode="sub"), cyl("h3", [0, 0, 0], .0080, .012, WH, axis="z", round=.3)])]
    n = 10
    def row(y, turn, s=1): a = -math.degrees(math.atan((f(y+.005)-f(y-.005))/.01)); return grp(f"Waves{y}", [grp("ring", [grp("t", wv, rotate=[-a, 0, 0], size=s)], at=[0, y, 0], repeat=rad(n, f(y)-.0015))], rotate=[0, turn, 0])
    a = -math.degrees(math.atan((f(.578)-f(.568))/.01))
    lob = [grp("lobe", [cyl("stem", [0, .034, 0], .026, .012, WH, axis="z"), cyl("side", [.021, .000, 0], .0235, .012, WH, axis="z", round=.3, blend=.004, **X), cyl("tip", [0, -.026, 0], .0215, .012, WH, axis="z", round=.3, blend=.004), box("point", [0, -.040, 0], [.022, .022, .011], WH, rotate=[0, 0, 45], blend=.004)]),
           fine("c", [spl("curl", [(.003, .030, .0065, .0030), *[(x, y, .0065, .0028) for x, y, *_ in spiral(.021, .001, .0145, 100, 1.1, -1, 1, k=8)]], BL, mode="add", **X), spl("curl2", [(.0, -.012, .0065, .0030), (.011, -.024, .0065, .0030), (0, -.036, .0065, .0030)], BL, **X)])]
    col = grp("Collar", [grp("t", lob, rotate=[-a, 0, 0])], at=[0, .582, 0], repeat=rad(8, f(.582)-.0045))
    body += [lathe("collar_band", [0, 0, 0], prof(f, .594, .628, 5, .0045), WH), row(.036, 0), row(.056, 18), col, lathe("band_low", [0, 0, 0], prof(f, .086, .094, 3, .0035), WH), grp("Dragon", k, size=sc)]
    body += [lathe("mouth", [0, 0, 0], [(0, .04), (.082, .05), (.12, .20), (.165, .40), (.170, .47), (.150, .53), (.075, .60), (.050, .64), (.049, .665), (.058, .69), (.080, .722), (.084, .75)], WD, mode="sub")]
    about = ("Mass: one turned body, narrow foot, high broad shoulder, short waisted neck and flared lip, bored out through the mouth. Relief in white on deep blue glaze: a five-clawed dragon winds once and a half round it, head in profile in high relief on the shoulder, scaled body in waves, belly plates, back fin, four legs, clouds and a flaming pearl. "
             "The relief is drawn flat and laid on the curve of the body. Repeats: two rows of breaking waves round the foot, a collar of nine lobes round the neck.")
    return about, tags("vase", ["dragon vase", "chinese vase", "porcelain vase", "floor vase", "ming vase"], "ground", {"Porcelain": M("porcelain", finish=["glazed"])}, setting=["palace", "home", "temple"], depicts="dragon"), [L("Porcelain", body, .22)]

# ================================================================ square ding
def bands(n, paths, h, c, x=1.0, m="x"):
    """Flat-topped raised bands (x, y, half width) h high on the plane z 0, facing +z; mirrored."""
    ks = [spl(f"{n}{i}", [(a*x, b, 0, r) for a, b, r in p], c, **({"mirror": m} if m else {})) for i, p in enumerate(paths)]
    return grp(n, ks+[box("top", [0, 0, 0], [3, 3, 2*h], c, mode="intersect")])
def lines(n, paths, h, w, c, x=1.0): return [spl(f"{n}{i}", [(a*x, b, h+.0012, w) for a, b in p], c, mode="sub", **X) for i, p in enumerate(paths)]
def curlin(cx, cy, r, a0, turns, hand, k=7, end=.25): return [(q[0], q[1]) for q in spiral(cx, cy, r, a0, turns, hand, 1, k=k, end=end)]
def taotie(C, D, G, x=1.0, h=.015):
    """Beast mask, about .62 wide (times x) and .29 high, centred on its eyes: horns, brows, bulging eyes, nose, jaws, ears, a body that curls up at each side, clawed legs. Three levels of relief."""
    low = [[(.150, .018, .015), (.195, -.004, .019), (.240, .004, .019), (.278, .040, .017), (.285, .090, .015), (.262, .118, .013), (.238, .102, .010), (.245, .084, .007)],
           [(.205, -.012, .015), (.232, -.052, .016), (.222, -.096, .015), (.190, -.116, .012), (.172, -.100, .007)], [(.226, -.100, .010), (.252, -.120, .010), (.272, -.108, .006)], [(.255, -.060, .010), (.285, -.062, .010), (.294, -.036, .006)],
           [(.196, .062, .015), (.222, .068, .013), (.224, .040, .010), (.203, .034, .006)]]
    mid = [[(.030, .070, .016), (.036, .118, .022), (.085, .142, .024), (.145, .138, .023), (.182, .106, .019), (.170, .072, .015), (.137, .076, .011), (.139, .094, .007)],
           [(.040, .044, .010), (.080, .062, .013), (.128, .056, .013), (.158, .030, .008)],
           [(.052, -.056, .014), (.095, -.046, .018), (.142, -.054, .018), (.162, -.090, .016), (.142, -.122, .013), (.112, -.118, .010), (.110, -.098, .007)], [(.088, -.052, .012), (.084, -.086, .010), (.074, -.112, .006)]]
    nose = [[(.0, .128, .017), (.0, .06, .015), (.0, -.02, .019), (0, -.058, .021)], [(.010, -.062, .017), (.036, -.074, .015), (.044, -.048, .010), (.030, -.040, .006)]]
    k = [bands("Low", low, h*.62, C, x), bands("Mid", mid, h, D, x), bands("Nose", nose, h*1.45, D, x),
         ball("eye", [.096*x, .012, h*.4], [.074, .054, .046], D, **X), ball("pupil", [.096*x, .012, h*.4+.020], [.026, .018, .02], G, mode="sub", **X), spl("canthus", [(.128*x, .008, h*.5, .009), (.150*x, -.010, h*.5, .007), (.166*x, -.008, h*.4, .003)], D, **X), spl("canthus_in", [(.064*x, .006, h*.5, .008), (.048*x, -.014, h*.5, .003)], D, **X)]
    k += lines("g", [[(.034, .072), (.040, .118), (.085, .143), (.143, .139), (.180, .106), (.170, .074), (.140, .078)], [(.055, -.055), (.095, -.046), (.142, -.055), (.161, -.090), (.142, -.121), (.114, -.117)]], h, .0036, G, x)
    k += lines("l", [[(.160, .014), (.195, -.004), (.240, .005), (.277, .041), (.284, .090), (.262, .117), (.240, .102)], [(.210, -.020), (.231, -.052), (.221, -.096), (.192, -.114)]], h*.62, .0032, G, x)
    k += [spl("nose_line", [(0, .120, h*1.45+.001, .003), (0, .02, h*1.45+.001, .003)], G, mode="sub"), spl("nose_v", [(0, .012, h*1.45+.001, .003), (.012, .032, h*1.45+.001, .003)], G, mode="sub", **X)]
    return fine("Taotie", k)
def kui(C, D, G, w, h=.011):
    """A pair of one-legged dragons nose to nose in a narrow band, w half its length."""
    p = [[(w*.10, .010, .011), (w*.24, .012, .012), (w*.42, -.008, .011), (w*.62, -.006, .011), (w*.80, .010, .010), (w*.90, .002, .008), (w*.84, -.012, .005)], [(w*.10, -.002, .008), (w*.09, -.016, .005)], [(w*.34, .004, .007), (w*.44, .018, .007), (w*.54, .013, .004)], [(w*.46, -.010, .007), (w*.42, -.022, .005)]]
    return fine("Kui", [bands("b", p, h, C), ball("eye", [w*.20, .012, h*.8], [.017, .015, .014], D, **X), *lines("l", [[(w*.30, .009), (w*.42, -.007), (w*.62, -.005), (w*.79, .010)]], h, .0026, G)])
def ribflange(n, h, d, c, g, t=.020, m=5):
    """Upright notched flange standing out to +z, bottom at y 0."""
    p = h/m
    return grp(n, [bx("rib", -t/2, t/2, 0, h, -.02, d, c, .1), box("notch", [0, h/2, d], [t+.05, .010, d*1.1], g, mode="sub", repeat=lin(1, m-1, 1, 0, p, 0)), box("hook", [0, h/2-p*.12, d*.98], [t+.05, p*.30, d*.62], g, mode="sub", repeat=None) if 0 else
                   box("slot", [0, h/2, d*.42], [t+.05, p*.36, .007], g, mode="sub", repeat=lin(1, m, 1, 0, p, 0))])
BZ, BZ_L, BZ_D = "#77794f", "#979463", "#3d4a3d"          # patinated bronze
@design("religious/ding_bronze")
def ding_bronze():
    C, D, G = BZ, BZ_L, BZ_D; y0, y1 = .365, .800; wx, wz = .395, .300; dw = .030; H = y1-y0; tilt = math.degrees(math.atan(dw/H))
    body = [box("tub", [0, (y0+y1)/2, 0], [2*wx, H, 2*wz], C, rotate=[180, 0, 0], cone=dw/wz, round=.05)]
    def face(z, turn, w, kids):       # a frame on one wall: local x along it, y up from its middle, z out
        return grp("face", [grp("tilted", kids, at=[0, (y0+y1)/2, z-dw/2], rotate=[tilt, 0, 0])], rotate=[0, turn, 0])
    # sunk fields with a ground of nested squares, the frieze above
    def fields(w):
        nx = int((2*w-.05)/.0375); k = [bx("field", -w+.034, w-.034, -.188, .118, -.008, .1, G, mode="sub"), bx("frieze", -w+.034, w-.034, .132, .182, -.008, .1, G, mode="sub")]
        return k, nx
    for turn, z, w in ((0, wz, wx), (180, wz, wx), (90, wx, wz), (-90, wx, wz)):
        k, nx = fields(w-.010); q = face(z, turn, w, k); q["mode"] = "sub"
        for a in q["children"][0]["children"]: a["mode"] = "add"
        body.append(q)
    for turn, z, w in ((0, wz, wx), (180, wz, wx), (90, wx, wz), (-90, wx, wz)):
        nx = 2*round((w-.06)/.0375)-1
        ground = [grp("squares", [box("sq", [0, -.035, -.008], [.026, .026, .006], "#4d5a49", repeat=lin(nx, 8, 1, .0375, .0375, 0)), box("sq_in", [0, -.035, -.005], [.0135, .0135, .010], G, mode="sub", repeat=lin(nx, 8, 1, .0375, .0375, 0))])]
        body.append(face(z, turn, w, [*ground, grp("mask", [taotie(C, D, G, 1.0 if w == wx else .735)], at=[0, -.034, -.008]), grp("kui", [kui(C, D, G, w-.045)], at=[0, .157, -.008]), grp("rib", [ribflange("flange", .326, .034, D, G)], at=[0, -.202, -.004])]))
    e = (wx-dw/2, wz-dw/2)
    body.append(grp("Corner_ribs", [grp("c", [ribflange("flange", .40, .040, D, G, m=6)], at=[e[0]-.012, y0+.012, e[1]-.012], rotate=[0, 45, 0])], mirror="xz"))
    body += [grp("Rim", [bx("rim", -wx-.022, wx+.022, y1-.030, y1+.022, -wz-.022, wz+.022, D, .12), bx("rim_line", -2, 2, y1-.006, y1-.001, -2, 2, G, mode="seam", blend=.004)]),
             grp("Cavity", [box("hole", [0, .708, 0], [2*wx-.12, .59, 2*wz-.12], "#4b5344", round=.12)], mode="sub"), bx("base", -wx+.045, wx-.045, y0-.012, y0+.03, -wz+.045, wz-.045, C, .2)]
    # handles: upright loops on the short sides
    hx_ = wx-.012
    loop = [grp("loop", [box("arch", [0, .065, 0], [.052, .250, .235], D, bevel=0, round=.25), bx("opening", -.1, .1, -.2, .132, -.066, .066, G, .28, mode="sub"),
                         grp("groove", [box("o", [.026, .060, 0], [.012, .222, .202], G, round=.25), box("i", [.026, .050, 0], [.03, .212, .170], C, mode="sub", round=.25)], mode="sub")])]
    body.append(grp("Handles", [grp("h", loop, at=[hx_, y1+.020, 0], rotate=[0, 0, -3])], mirror="x"))
    # legs with a small mask at the top, three rings, a spread foot
    f = nspline([(0, .066), (.02, .064), (.07, .054), (.16, .053), (.24, .060), (.32, .073), (.40, .076)])
    legk = [lathe("leg", [0, 0, 0], [R((f(.40*i/16), .40*i/16)) for i in range(17)], C), *[cyl(f"ring{i}", [0, y, 0], f(y)+.0065, .011, D, round=.4) for i, y in enumerate((.105, .128, .151))], cyl("sole", [0, .008, 0], .069, .016, D, round=.2)]
    z = .066
    legm = [spl("lhorn", [(.012, .322, z+.008, .013), (.030, .346, z+.004, .015), (.058, .340, z-.014, .013), (.068, .318, z-.026, .010), (.060, .306, z-.020, .007)], D, **X), ball("leye", [.030, .292, z-.002], [.036, .027, .034], D, **X), ball("lpupil", [.032, .292, z+.018], [.012, .009, .014], G, mode="sub", **X),
            spl("ljaw", [(.012, .240, z-.002, .011), (.038, .246, z-.010, .012), (.058, .228, z-.028, .010), (.048, .208, z-.024, .006)], D, **X), spl("lear", [(.060, .284, z-.028, .010), (.076, .272, z-.048, .008), (.072, .256, z-.048, .005)], D, **X)]
    body.append(grp("Legs", [grp("leg", [*legk, grp("mask", [fine("f", legm), grp("rib", [ribflange("flange", .150, .026, D, G, .016, 3)], at=[0, .205, z-.014])], rotate=[0, 45, 0])], at=[wx-.115, 0, wz-.105])], mirror="xz"))
    about = ("Mass: a rectangular bronze tub that widens to the top, hollowed out, under a thick flat rim, on four round legs, with two upright loops on the short sides. Cut: a sunk field and a narrow frieze on each wall, ground of nested squares (two repeated shapes). Relief in three crisp levels: on every wall a beast mask with curling horns, brows, staring eyes, nose, jaws, "
             "ears, a body curling up beside it and clawed legs, incised along the bands; a pair of small dragons in the frieze. Notched flanges up the middle of each wall and up each corner. Leg: one, mirrored in x and z, small mask on its outer corner, three rings.")
    return about, tags("cauldron", ["ding", "bronze ding", "ritual cauldron", "chinese cauldron", "bronze vessel", "fangding"], "ground", {"Bronze": M("bronze", condition=["weathered"])}, setting=["temple", "palace", "ruins"], sockets={"liquid": {"for": "stew", "at": [0, .66, 0], "size": .48}}), [L("Bronze", body, .5, .8)]

# ================================================================ scholar's rock
def many(shapes):
    """The distance field of balls and splines for many points at once (as Geode blends them)."""
    sh = [(x, curve(x["points"]) if "points" in x else (np.array(x["at"]), rot(x.get("rotate", [0, 0, 0])), np.array(x["size"], float)/2)) for x in shapes]
    def f(p):
        d = None
        for x, q in sh:
            if "points" in x: e = np.min([np.linalg.norm(p-c[:3], axis=1)-c[3] for c in q], axis=0)
            else: e = (np.linalg.norm(((p-q[0]) @ q[1])/q[2], axis=1)-1)*q[2].min()
            k = x.get("blend", 0) or 1e-6
            if d is None: d = e; continue
            if x.get("mode") == "sub": e = -e; h = np.clip(.5-.5*(d-e)/k, 0, 1); d = d*(1-h)+e*h+k*h*(1-h)
            else: h = np.clip(.5+.5*(d-e)/k, 0, 1); d = d*(1-h)+e*h-k*h*(1-h)
        return d
    return f
@design("garden/rock_scholar")
def rock_scholar():
    C, C2, G = "#a3a29a", "#97968f", "#83827c"; rng = np.random.default_rng(11); s = lambda n, p, b=.045: spl(n, p, C, b)
    mass = [s("trunk", [(.03, .10, 0, .20), (-.06, .32, .02, .150), (-.11, .55, .0, .150), (-.05, .80, -.02, .165), (.08, 1.00, 0, .19), (.10, 1.20, 0, .135)]), ball("root_r", [.20, .22, .05], [.34, .30, .38], C, blend=.05), ball("root_l", [-.20, .20, -.04], [.34, .30, .36], C, blend=.05),
            s("arm", [(-.12, .60, 0, .14), (-.30, .70, .06, .125), (-.375, .86, .05, .10), (-.31, 1.0, .02, .055)]), s("hook", [(-.05, .44, 0, .12), (.14, .43, .07, .100), (.30, .50, .06, .098), (.36, .65, .02, .070), (.29, .745, .0, .042)]),
            s("head", [(.08, 1.06, 0, .19), (.29, 1.02, -.05, .150), (.40, .88, -.05, .085)]), s("shoulder", [(.02, 1.08, .03, .15), (-.13, 1.17, .05, .10), (-.17, 1.29, .04, .055)]), s("peak", [(.12, 1.20, 0, .13), (.16, 1.33, -.02, .080), (.11, 1.44, -.02, .040)]),
            ball("lump_b", [-.03, .86, -.15], [.28, .34, .24], C, blend=.05), ball("lump_f", [.11, .98, .15], [.26, .30, .20], C, blend=.05), ball("lump_b2", [.02, .36, -.14], [.24, .30, .20], C, blend=.05)]
    # holes right through, each its own size, shape and slant
    T = [((.17, 1.07, 0), (.150, .205, .9), (8, 14, 28)), ((-.03, .90, 0), (.115, .090, .9), (-12, -18, 20)), ((-.245, .825, .03), (.110, .170, .7), (5, 20, -16)), ((-.09, .625, 0), (.175, .115, .8), (10, 10, -32)), ((.305, .925, -.05), (.062, .080, .7), (-10, 24, 0)),
         ((.06, .265, 0), (.165, .125, 1.0), (4, -16, 22)), ((-.20, .245, 0), (.060, .085, .9), (0, 14, 10)), ((.03, 1.215, 0), (.055, .070, .7), (14, -20, 0)), ((-.115, .425, 0), (.070, .055, .8), (-8, 8, 0)), ((.245, .345, .0), (.045, .060, .9), (10, -24, 0))]
    cut = [ball(f"hole{i}", p, z, G, rotate=a, mode="sub", blend=.012) for i, (p, z, a) in enumerate(T)]
    cut += [spl("tunnel", [(.5, 1.10, .10, .050), (.20, 1.02, .02, .055), (-.02, .74, .05, .060), (-.10, .52, .30, .065)], G, .012, mode="sub"), spl("tunnel2", [(-.40, .16, .16, .050), (-.10, .27, .0, .055), (.10, .50, -.30, .060)], G, .012, mode="sub")]
    # knobs first, then wide shallow scoops side by side that leave sharp crests, then a few deeper hollows of unlike size
    norm = lambda v: v/np.linalg.norm(v)
    mass += [ball(f"knob{i}", p, [2*r, 2.6*r, 1.9*r], C, rotate=R(rng.uniform(-50, 50, 3)), blend=.030) for i, (p, r) in enumerate((([.15, 1.30, .07], .070), ([.30, 1.13, .04], .085), ([.40, 1.02, -.12], .070), ([.44, .84, -.02], .065), ([-.03, 1.10, .15], .080), ([-.15, .96, .08], .075), ([-.42, .80, .10], .065),
             ([-.36, .97, -.02], .055), ([-.22, .60, .13], .075), ([-.20, .50, -.06], .070), ([.37, .56, .12], .060), ([.20, .38, .14], .075), ([-.33, .28, .03], .075), ([.33, .20, -.06], .080), ([.05, .24, .19], .075), ([-.10, .22, -.20], .080), ([.02, .66, -.17], .075), ([.14, 1.08, -.17], .080)))]
    F0 = many(mass+cut); surf = []
    P_ = np.stack(np.meshgrid(np.arange(-.60, .62, .02), np.arange(.12, 1.52, .02), np.arange(-.44, .44, .02), indexing="ij"), -1).reshape(-1, 3); V_ = F0(P_); inside = P_[V_ < -.004]
    Q = P_[np.abs(V_) < .02]
    for _ in range(4):                        # slide the grid points on to the surface
        g = np.stack([F0(Q+d)-F0(Q-d) for d in np.eye(3)*.004], -1); g /= np.linalg.norm(g, axis=1)[:, None]+1e-9; Q = Q-g*F0(Q)[:, None]
    ok = (np.abs(F0(Q)) < .003) & (Q[:, 1] > .13); Q, g = Q[ok], g[ok]; o = rng.permutation(len(Q)); Q, g = Q[o], g[o]; cur = np.full(len(Q), -9.); hol, put = [], []
    def ell(x, c, B, ax): return (np.linalg.norm(((x-c) @ B)/ax, axis=-1)-1)*ax.min()
    def hollows(m, rs, gap, dep, room, tries, tone):
        n0 = len(hol); idx = rng.permutation(len(Q))[:tries]
        for i, j in enumerate(idx):
            if len(hol)-n0 >= m: break
            p, nn = Q[j], g[j]; r = rs(i/len(idx)); d = r*rng.uniform(*dep); deep = p-nn*(d+room)
            if cur[j] > .002 or any(np.linalg.norm(p-c) < gap*(r+t) for c, t in put) or F0(deep[None])[0] > -room or any(-ell(deep, *h) > -room*.7 for h in cuts): continue
            Rs = (r*r+d*d)/(2*d); e = rng.uniform(1.0, 1.55); B = rot(frame(nn, rng.normal(size=3), rng.uniform(-10, 10))); c = p+nn*(Rs-d); ax = np.array([Rs, Rs*e, Rs])
            if ((ell(inside, c, B, ax) < 0) & (np.linalg.norm(inside-p, axis=1) > 1.25*r*e)).any(): continue        # it would bite into another limb
            put.append((p, r)); cuts.append((c, B, ax)); cur[:] = np.maximum(cur, -ell(Q, c, B, ax)); hol.append(ball(f"hollow{len(hol)}", R(c), R(2*ax), tone[len(hol) % len(tone)], rotate=euler(B), mode="sub", blend=.004))
    cuts = []
    hollows(100, lambda t: .110-.072*t**.6, .60, (.26, .42), .030, 6000, (C, C2, C)); put = [(c, t*.35) for c, t in put]
    hollows(32, lambda t: float(rng.choice([.018, .024, .030, .042, .055], p=[.2, .25, .25, .2, .1])), 1.0, (.6, .95), .020, 3000, (G, C2))
    rock = mass+cut+hol+[ball("crumb0", [.13, .25, -.15], [.04]*3, G, mode="sub"), ball("crumb1", [-.26, .23, .13], [.04]*3, G, mode="sub"), box("flat", [0, -.396, 0], [3, 1, 3], C2, mode="sub")]
    # carved foot: an oval tray on scrolled feet
    W, WL, WD = "#5e2c1c", "#7a402a", "#34160c"; A, B = .43, .325; ov = lambda n, a, b, y0, y1, c, **k: S("cylinder", n, [0, (y0+y1)/2, 0], [2*a, y1-y0, 2*b], c, **k)
    foot = [ov("tray", A, B, .070, .118, W, round=.3), ov("lip", A+.016, B+.016, .112, .134, WL, round=.4), ov("well", A-.045, B-.045, .122, .2, WD, mode="sub"), ov("bead", A-.012, B-.012, .055, .072, WL, round=.4), ov("skirt", A-.004, B-.004, .040, .058, W)]
    legs = []
    n = 8
    for i in range(n):
        a = 360/n*(i+.5); x, z = (A-.030)*sin(a), (B-.030)*cos(a); t = math.degrees(math.atan2(sin(a)/A, cos(a)/B))
        legs.append(grp(f"foot{i}", [spl("leg", [(0, .078, .0, .034), (0, .050, .030, .032), (0, .022, .032, .024), (0, .020, .052, .020)], W, .01), ball("toe", [0, .020, .056], [.054, .040, .040], WL), fine("f", [*bands("b", [[(.030, .062, .011), (.060, .052, .011), (.086, .060, .010), (.092, .078, .008), (.078, .083, .006)]], .042, WL)["children"][:1]])], at=R([x, 0, z]), rotate=[0, round(t, 2), 0]))
    for i in range(n):
        a = 360/n*i; t = math.degrees(math.atan2(sin(a)/A, cos(a)/B)); hw = .098 if i % 4 == 2 else .115 if i % 4 else .125
        legs.append(grp(f"apron{i}", [fine("f", [spl("sweep", [(hw, .004, -.006, .010), (hw*.72, -.010, .002, .011), (hw*.42, -.004, .004, .009), (hw*.24, -.016, .004, .008), *[(x, y, .004, .0062) for x, y, *_ in spiral(hw*.27, -.030, .013, 110, 1.05, 1, 1, k=6)]], WL, **X), ball("leaf", [0, -.018, .003], [.030, .042, .018], WL)])], at=R([(A-.004)*sin(a), .066, (B-.004)*cos(a)]), rotate=[0, round(t, 2), 0]))
    foot += legs+[ball("mound", [0, .108, 0], [2*A-.10, .070, 2*B-.10], W)]
    about = ("Mass: one tall leaning limestone rock drawn with a few thick tapering limbs, blended: spread root, narrow waist, an arm to the left, a hook to the right, an overhanging head and a peak. Cut: ten holes right through and two long tunnels, no two of one size or slant; then hollows from hand-size to thumb-size set side by side, so that sharp crests stay between them. "
             "It stands in the well of a carved rosewood foot: an oval tray with a lip and beads on eight scrolled feet. The rock lifts off.")
    return about, tags("rock", ["scholar's rock", "gongshi", "taihu stone", "garden rock", "viewing stone", "spirit stone"], "ground", {"Stone": M("limestone"), "Wood": M("lumber", finish=["carved", "varnished"])}, parts={"rock": part(["Stone"])}, setting=["garden", "home", "palace"]), [L("Stone", rock, .8), L("Wood", foot, .4)]

# ================================================================ pipa
@design("instruments/pipa")
def pipa():
    W, WL, WD, BD, BO, BA = "#6b3420", "#874a2e", "#341a10", "#cfa971", "#ddd0ae", "#a8823f"
    out = [(.176, .172), (.235, .169), (.32, .147), (.41, .112), (.50, .078), (.58, .053), (.66, .036), (.72, .031)]
    def pear(n, d, z0, z1, c, y1=.70, extra=()): return grp(n, [spl("outline", [(0, y, 0, r-d) for y, r in out], c), bx("slab", -1, 1, -.1, y1, z0, z1, c, mode="intersect"), *extra])
    wood = [pear("Back", 0, -.075, .006, W, extra=[ball("bulge", [0, .335, .006], [.41, .73, .150], W, mode="intersect", blend=.006)]),
            grp("Rim", [pear("o", -.001, -.006, .0125, WL), pear("i", .0075, -.1, .1, WL)], repeat=None)]
    wood[1]["children"][1]["mode"] = "sub"
    wood += [ball("heel", [0, .655, -.016], [.076, .20, .056], W, blend=.012), grp("Neck", [spl("neck", [(0, .60, -.004, .036), (0, .70, -.004, .0315), (0, .82, -.004, .0265)], W), bx("front", -1, 1, .5, .822, -.1, .012, W, mode="intersect")], blend=.004)]
    seam = [box(f"stave{i}", [x, .3, -.05], [.0015, 1, .07], WD, mode="seam", blend=.0025) for i, x in enumerate(())]
    board = [pear("Board", .0070, -.004, .0115, BD, y1=.622)]
    board += [bx(f"joint{i}", x-.0004, x+.0004, -.1, .62, .0, .05, "#a9824e", mode="seam", blend=.0016) for i, x in enumerate((-.075, .075))]
    # tailpiece, bamboo frets, six bone wedges on the neck, nut
    y = .100; bridge = [box("tail", [0, y, .020], [.128, .030, .022], WD, round=.35), box("tail_lip", [0, y-.011, .0325], [.104, .007, .006], WL, round=.4), ball("tail_end", [.068, y, .017], [.026, .040, .018], WD, **X)]
    ys = [.262, .284, .307, .331, .356, .382, .409, .437, .466, .497, .530, .566]
    fr = [box(f"fret{i}", [0, q, .0165], [2*max(.026, .062-.115*(q-.25)), .0062, .0115], BA, round=.35) for i, q in enumerate(ys)]
    bone = [grp("Wedges", [grp(f"w{i}", [box("wedge", [0, 0, 0], [2*(.0335-.055*(q-.63)), .021, .021], BO, rotate=[45, 0, 0]), box("under", [0, 0, -.045], [.2, .1, .09], BO, mode="sub")], at=[0, q, .0105]) for i, q in enumerate((.632, .664, .697, .731, .766))]),
            box("nut", [0, .809, .0165], [.050, .013, .020], BO, round=.3)]
    # pegbox leaning back, slotted, four pegs, a scroll head turned over backwards
    tilt = -24; L_ = .128
    peg = lambda s: grp("peg", [lathe("p", [0, 0, 0], [R(v) for v in [(.0070, -.030), (.0070, .024), (.0062, .030), (.0085, .046), (.0125, .072), (.0140, .092), (.0120, .102), (.0050, .107)]], W), cyl("collar", [0, .027, 0], .0098, .006, BO, round=.3), box("flutes", [0, .082, 0], [.0034, .046, .006], WD, mode="sub", repeat=rad(8, .0150)), ball("tip", [0, .108, 0], [.013]*3, BO)], rotate=[0, 0, -90*s])
    pb = [box("box", [0, L_/2, -.013], [.050, L_+.02, .044], W, round=.16), box("slot", [0, L_/2+.004, .010], [.022, L_-.030, .060], WD, mode="sub", round=.2), bx("edge", -.0165, .0165, .010, L_-.004, -.1, .1, WD, mode="seam", blend=.002)]
    pb += [grp(f"at{i}", [peg(1 if i % 2 else -1)], at=[.0, .026+.0265*i, -.010]) for i in range(4)]
    hd = [box("neck", [0, .010, -.014], [.044, .05, .040], W, round=.3), box("block", [0, .044, -.008], [.070, .060, .046], W, round=.22, blend=.006), cyl("roll", [0, .070, -.020], .0235, .074, WL, axis="x", round=.12), grp("eyes", [cyl("eye", [.0375, .070, -.020], .0125, .008, BO, axis="x", round=.3), ], mirror="x")]
    inl = [grp("inlay", [box("plate", [0, 0, 0], [.044, .036, .006], BO, round=.5), ], at=[0, .040, .0150]), grp("flower", [ball("petal", [0, 0, 0], [.0105, .0125, .006], "#b8452f"), ], at=[0, .040, .0185], repeat=rad(5, .0085, "z")), ball("heart", [0, .040, .0185], [.008, .008, .007], BO)]
    G1 = lambda n, k: grp(n, k, at=[0, .818, 0], rotate=[tilt, 0, 0]); G2 = lambda n, k: G1(n, [grp("t", k, at=[0, L_+.004, 0], rotate=[-22, 0, 0])])
    split = lambda k, c: [q for q in k if (q.get("color") or q["children"][0].get("color")) == c]
    wood += [G1("Pegbox", pb), G2("Head", [q for q in hd if q["name"] != "eyes"])]; bone += [G2("Inlay", [*inl, *[q for q in hd if q["name"] == "eyes"]])]
    a = math.radians(tilt)
    def pegpt(i, x): v = np.array([.026+.0265*i, .004]); return (x, .818+v[0]*math.cos(a)-v[1]*math.sin(a)*1, v[0]*math.sin(a)+v[1]*math.cos(a))
    strings = [fine("Strings", [{**spl(f"string{i}", [(x*1.0, y-.004, .0335, .0021), (x*.40, .809, .0275, .0019), (*pegpt((0, 2, 3, 1)[i], x*.20), .0019)], "#e4dcc2"), "curvature": 0} for i, x in enumerate((-.036, -.012, .012, .036))])]
    about = ("Mass: a pear-shaped rosewood body, its outline swept by a tapering round and cut flat in front, the shallow back cut from one long bulge; heel and neck run on from it. A pale soundboard in three boards is let into the rim. Repeats of unequal pitch: twelve bamboo frets on the board, five bone wedges up the neck. "
             "Pegbox leaning back with a slot, four fluted pegs that enter from alternate sides, a scrolled head turned over backwards with a bone inlay. Four silk strings run from the tailpiece over the nut to their pegs. Stands on its lower edge, soundboard to the front.")
    return about, tags("lute", ["pipa", "chinese lute", "string instrument", "pear-shaped lute", "guitar"], "held", {"Wood": M("lumber", finish=["varnished"], hollow=True), "Wood_board": M("lumber", hollow=True), "Bamboo": M("bamboo"), "Bone": M("bone"), "Silk": M("silk")}, setting=["palace", "home", "tavern"]), \
        [L("Wood", wood+bridge, .35), L("Wood_board", board, .55), L("Bamboo", fr, .5), L("Bone", bone, .4), L("Silk", strings, .5)]

# ================================================================ chime bells
RL, RL_L, RL_D = "#7a261b", "#96382a", "#451009"      # red lacquer
def bell(C, D, G, big=False):
    """A chime bell 1 high, almond-shaped in plan (two cones that meet in a ridge at each side), arched lower edge, ears on y 1 to 1.24."""
    c = .131; R0, R1 = .421, .352; rr = lambda y: R0+(R1-R0)*y; zz = lambda x, y: math.sqrt(max(0, rr(y)**2-x*x))-c
    def lens(n, d, y0, y1, col, **k): return grp(n, [lathe("front", [0, 0, -c], [R((rr(y)+d, y)) for y in (y0, y1)], col), lathe("back", [0, 0, c], [R((rr(y)+d, y)) for y in (y0, y1)], col, mode="intersect")], **k)
    dep = lambda y: rr(y)-c
    k = [lens("body", 0, 0, .985, C), lens("cap", .012, .955, 1.0, D)]
    # raised rules: three rows of studs between four bands, a plain middle panel, an edge band
    k += [grp("Rules", [*lens("skin", .012, .03, .97, D)["children"], grp("where", [box("bands", [0, .665, 0], [2, .020, 2], D, repeat=lin(1, 4, 1, 0, .142, 0)), box("panel", [.118, .665, 0], [.022, .44, 2], D, **X), bx("edge", -2, 2, .17, .192, -2, 2, D)], mode="intersect"), box("panel_free", [0, .665, 0], [.214, .40, 2], D, mode="sub")])]
    for j, y in enumerate((.594, .736, .878-.142+.142)):
        y = (.523, .665, .807)[j]
        for i, u in enumerate((.172, .235, .292)):
            x = u*(rr(y)/rr(.5)); z = zz(x, y); a = math.degrees(math.atan2(x, z+c)); k.append(grp(f"stud{j}{i}", [cyl("s", [0, 0, .022], .0215, .060, D, axis="z", round=.35)], at=R([x, y, z]), rotate=R([-9, a, 0]), mirror="xz"))
    # a coiled beast in the striking field
    P3 = lambda pts, t: [(x, y, zz(x, y)+.002, t*(1-.4*i/len(pts))) for i, (x, y) in enumerate(pts)]
    k += [spl("coil", P3([(.018, .355), (.075, .400), (.145, .395), (.185, .345), (.160, .290), (.110, .285), (.090, .325), (.118, .345)], .019), D, mirror="xz"), spl("coil2", P3([(.045, .335), (.040, .270), (.085, .235), (.150, .240), (.235, .270), (.265, .330), (.240, .385)], .016), D, mirror="xz"), ball("eye", [.045, .318, zz(.045, .318)], [.036, .030, .030], D, mirror="xz")]
    k += [lens("hollow", -.045, -.1, .93, G, mode="sub"), cyl("arch", [0, -.75, 0], .85, 2, C, axis="z", mode="sub")]
    # the loop: two ears that meet, with a small beast curl at each side on the big ones
    k += [grp("loop", [box("ear", [0, 1.10, 0], [.235, .27, .070], D, round=.35), box("eye", [0, 1.085, 0], [.120, .150, .3], G, mode="sub", round=.4)])]
    if big: k += [spl("side", [(.105, 1.02, 0, .034), (.165, 1.05, 0, .032), (.185, 1.11, 0, .026), (.150, 1.135, 0, .020), (.135, 1.105, 0, .014)], D, **X)]
    return k
@design("instruments/bells_bianzhong")
def bells_bianzhong():
    C, D, G = "#6f744c", "#8f8e5c", "#33402f"; W, WL, WD = RL, RL_L, RL_D; yu, yl = 1.545, .930; hb = .048; xp = .84; F_ = .87
    wood = [grp("Side", [bx("post", xp-.042, xp+.042, .07, yu+.02, -.042, .042, W, .10), bx("post_line", xp-.022, xp+.022, .47, .82, -1, 1, WD, mode="seam", blend=.004), bx("post_line2", xp-.022, xp+.022, 1.04, 1.45, -1, 1, WD, mode="seam", blend=.004),
                         bx("sled", xp-.062, xp+.062, 0, .085, -.29, .29, W, .16), bx("sled_cut", 0, 2, -.02, .026, -.17, .17, WD, .5, mode="sub"), bx("sled_top", xp-.052, xp+.052, .080, .118, -.175, .175, WL, .25),
                         grp("brace", [cyl("lobe0", [xp, .135, .100], .062, .052, WL, axis="x", round=.15), cyl("lobe1", [xp, .225, .072], .050, .052, WL, axis="x", round=.15), cyl("lobe2", [xp, .305, .052], .038, .052, WL, axis="x", round=.15), cyl("lobe3", [xp, .368, .040], .028, .052, WL, axis="x", round=.15),
                                       *[cyl(f"eye{i}", [xp, y, z], r, .2, WD, axis="x", mode="sub") for i, (y, z, r) in enumerate(((.145, .112, .017), (.232, .082, .013), (.310, .060, .009)))], bx("back", xp-.026, xp+.026, .08, .39, 0, .055, W)], mirror="z")], mirror="x"),
            bx("beam_up", -.80, .80, yu-hb, yu+hb, -.040, .040, W, .10), bx("beam_low", -xp, xp, yl-hb, yl+hb, -.036, .036, W, .10), bx("rail", -xp, xp, .150, .205, -.030, .030, W, .12),
            bx("line_up", -.76, .76, yu-.020, yu+.020, -1, 1, WD, mode="seam", blend=.004), bx("line_low", -.76, .76, yl-.020, yl+.020, -1, 1, WD, mode="seam", blend=.004)]
    # bronze ends of the upper beam, turned up; collars where the lower beam meets the posts
    fit = [grp("End", [spl("tip", [(.90, yu+.002, 0, .052), (.965, yu+.012, 0, .054), (1.02, yu+.048, 0, .050), (1.055, yu+.105, 0, .036)], C), bx("flat", 0, 2, yu-.056, yu+.16, -.046, .046, C, mode="intersect"), box("tip_cut", [1.222, yu+.066, 0], [.30, .50, 1], C, rotate=[0, 0, -28], mode="sub"), box("under", [1.03, yu-.100, 0], [.30, .10, 1], C, rotate=[0, 0, 33], mode="sub"), bx("sleeve", .745, .945, yu-.056, yu+.056, -.046, .046, C, .12), bx("cut", 0, 2, yu-.3, yu-.056, -1, 1, C, mode="sub"),
                       *[bx(f"bead{i}", x, x+.014, yu-.062, yu+.062, -.052, .052, D, .3) for i, x in enumerate((.745, .915))],
                       fine("scrolls", [spl("s0", [(x, y, .045, r) for x, y, z, r in spiral(.805, yu+.004, .030, 160, 1.25, 1, .0065)], D, mirror="z"), spl("s1", [(x, y, .045, r) for x, y, z, r in spiral(.872, yu-.004, .028, 340, 1.25, 1, .0065)], D, mirror="z"), spl("s2", [(.945, yu-.030, .045, .007), (.985, yu-.005, .045, .007), (1.020, yu+.042, .045, .006), (1.000, yu+.058, .045, .005), (.985, yu+.038, .045, .004)], D, mirror="z")])], mirror="x"),
           grp("Collars", [bx("collar", xp-.052, xp+.052, yl-.062, yl+.062, -.052, .052, C, .12), cyl("boss", [xp, yl, .052], .030, .024, D, axis="z", round=.4), cyl("boss2", [xp, yl, -.052], .030, .024, D, axis="z", round=.4)], mirror="x")]
    def row(sizes, yb, half, big):
        gap = (2*half-sum(.80*h for h in sizes))/(len(sizes)-1); x = -half; hang, bl = [], []
        for i, h in enumerate(sizes):
            x += .40*h; top = yb-hb-.050-.20*h*(1 if big else 1.0); w = .012 if big else .009
            hang += [grp(f"strap{i}", [bx("o", x-w, x+w, yb-hb-.012, yb+hb+.012, -.054, .054, C, .15), bx("i", -2, 2, yb-hb+.006, yb+hb-.006, -.034, .034, C, mode="sub")]), torus(f"ring{i}", [x, yb-hb-.030, 0], .024 if big else .021, .0062 if not big else .0075, D, "yz", k=8)]
            bl.append(grp(f"Bell{i}", bell(C, D, G, big), at=R([x, top-h, 0]), size=h)); x += .40*h+gap
        return hang, bl
    h1, b1 = row((.275, .252, .230, .208, .188, .170), yu, .735, False); h2, b2 = row((.415, .375, .335, .295), yl, .735, True)
    about = ("Mass: a lacquered frame, two posts on sledge feet, two beams one above the other and a rail. Ten bells in two tiers, six small above and four large below, each row graded from left to right. A bell is almond-shaped in plan: two cones that meet in a ridge at each side, hollow, the lower edge cut by one big arc so that its corners point down; raised rules, "
             "nine studs in each quarter, a coiled beast where it is struck, a loop on top. One bell drawn, set down at ten sizes. Straps round the beams carry them by rings. Turned-up bronze ends on the upper beam with sunk scrolls, stepped carved braces at the feet. Each tier of bells is a part that swings.")
    return about, tags("chime_bells", ["bianzhong", "chime bells", "bronze bells", "bell set", "temple bells", "bell rack"], "ground", {"Wood": M("lumber", finish=["lacquered"]), "Bronze": M("bronze"), "Bronze_upper": M("bronze", condition=["tarnished"]), "Bronze_lower": M("bronze", condition=["tarnished"])},
                       parts={"bells_upper": part(["Bronze_upper"], "hinge", [0, F_*(yu-hb-.050), 0], [1, 0, 0]), "bells_lower": part(["Bronze_lower"], "hinge", [0, F_*(yl-hb-.050), 0], [1, 0, 0])}, setting=["palace", "temple"]), \
        [L("Wood", up(wood, F_), .35), L("Bronze", up(fit+h1+h2, F_), .45, .8), L("Bronze_upper", [grp("Tier", b1, size=F_)], .45, .8), L("Bronze_lower", [grp("Tier", b2, size=F_)], .45, .8)]

# ================================================================ horseshoe chair
def circle3(a, b, c):
    """Centre and radius of the circle through three points of a plane."""
    (x1, y1), (x2, y2), (x3, y3) = a, b, c; d = 2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2)); q = [x*x+y*y for x, y in (a, b, c)]
    u = (q[0]*(y2-y3)+q[1]*(y3-y1)+q[2]*(y1-y2))/d; v = (q[0]*(x3-x2)+q[1]*(x1-x3)+q[2]*(x2-x1))/d; return u, v, math.hypot(x1-u, y1-v)
@design("furniture/armchair_horseshoe")
def armchair_horseshoe():
    C, D, G = "#8b4d2b", "#9d5c36", "#4a2413"; sx, sz, sy = .310, .240, .505
    half = [(.0, .972, -.268, .0205), (.115, .966, -.257, .0205), (.215, .938, -.212, .0200), (.283, .890, -.130, .0195), (.316, .836, -.020, .0190), (.327, .790, .085, .0185), (.330, .762, .170, .0190), (.342, .750, .235, .0205), (.372, .750, .272, .0225), (.402, .752, .262, .0205)]
    rail = [(-a, b, c, r) for a, b, c, r in half[:0:-1]]+half; X_ = X
    W = [spl("rail", rail, D), ball("hand", [.404, .752, .254], [.046, .048, .046], D, **X), *[torus(f"joint{i}", p, .0205, .0014, G, "yz") for i, p in enumerate(())]]
    # legs run through the seat and carry the rail
    fl = [(.300, 0, .232, .0205), (.291, .25, .224, .0195), (.286, .50, .218, .0185), (.287, .60, .212, .0170), (.309, .69, .188, .0150), (.327, .752, .162, .0150)]; bl = [(.300, 0, -.232, .0205), (.291, .25, -.224, .0195), (.286, .50, -.218, .0185), (.290, .70, -.206, .0165), (.279, .895, -.152, .0155)]
    W += [spl("leg_front", fl, C, **X), spl("leg_back", bl, C, **X), spl("side_post", [(.292, .50, .0, .0125), (.322, .575, .004, .0140), (.330, .655, .010, .0125), (.312, .735, .022, .0110), (.317, .818, .030, .0110)], C, **X), cyl("post_foot", [.300, .531, .001], .019, .012, D, round=.4, **X)]
    # seat: a frame with moulded edge round a cane panel
    W += [grp("Seat", [box("frame", [0, sy, 0], [2*sx, .044, 2*sz], C, round=.35), bx("hole", -sx+.062, sx-.062, sy-.1, sy+.1, -sz+.062, sz-.062, G, mode="sub"), bx("moulding", -2, 2, sy-.012, sy-.007, -2, 2, G, mode="seam", blend=.0045), *[box(f"mitre{i}", [s*(sx-.031), sy, q*(sz-.031)], [.0012, .2, .0865], G, rotate=[0, 45*s*q, 0], mode="seam", blend=.0022) for i, (s, q) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]])]
    cane = [bx("panel", -sx+.058, sx-.058, sy-.004, sy+.013, -sz+.058, sz-.058, "#c39a5c", .05)]
    nx, nz = 13, 9; px, pz = (2*sx-.124)/nx, (2*sz-.124)/nz
    cane += [box("strips_x", [0, sy+.0135, 0], [px*.62, .0055, 2*sz-.124], "#cfa96c", repeat=lin(nx, 1, 1, px, 0, 0), round=.3), box("strips_z", [0, sy+.0125, 0], [2*sx-.124, .0055, pz*.62], "#b88d50", repeat=lin(1, 1, nz, 0, 0, pz), round=.3)]
    # aprons under the seat with an ogee edge, front, sides, back
    def apron(w, h):       # half width w, facing +z
        return grp("ap", [bx("board", 0, w, sy-.020-h, sy-.018, -.007, .007, D), grp("ogee", [cyl("a", [0, sy-.030-h*1.02, 0], h*.72, 1, G, axis="z"), cyl("b", [w*.42, sy-.030-h*.98, 0], h*.60, 1, G, axis="z"), bx("c", 0, w*.86, -.2, sy-.035-h*.72, -1, 1, G)], mode="sub", blend=.006), bx("leg_strip", w-.032, w, .235, sy-.02, -.007, .007, D), cyl("foot_cut", [w-.036, .235, 0], .026, 1, G, axis="z", mode="sub"),
                          fine("f", [spl("bead", [(w*.10, sy-.029-h*.30, .007, .0035), (w*.32, sy-.027-h*.55, .007, .0035), (w*.60, sy-.026-h*.30, .007, .0035), (w*.86, sy-.028-h*.62, .007, .0035), (w*.915, sy-.028-h*1.3, .007, .0032), (w*.915, .275, .007, .0025)], C), spl("leaf", [(x, y, .007, r) for x, y, z, r in spiral(w*.62, sy-.034-h*.52, .0135, 90, 1.1, -1, .0036, k=7)], C)])], mirror="x")
    W += [grp("Apron_front", [apron(.272, .058)], at=[0, 0, .220]), grp("Apron_back", [apron(.272, .058)], at=[0, 0, -.220], rotate=[0, 180, 0]), grp("Apron_side", [grp("s", [apron(.205, .058)], at=[.287, 0, 0], rotate=[0, 90, 0])], mirror="x")]
    # stretchers, each pair higher than the last, the front one a foot rail
    W += [box("foot_rail", [0, .082, .232], [.585, .026, .046], D, round=.35), bx("foot_apron", -.28, .28, .045, .072, .224, .236, C, .1), box("side_rail", [.297, .128, 0], [.026, .034, .45], C, round=.5, **X), box("back_rail", [0, .175, -.226], [.58, .034, .026], C, round=.5)]
    # back board: a strip of a wide ring that leans and hollows for the back
    p0, p1, p2 = (.515, -.212), (.740, -.262), (.962, -.268); cy, cz, Rb = circle3(p0, p1, p2)
    def shell(n, d0, d1, w, y0, y1, c, **k): return [cyl("o", [0, cy, cz], Rb+d1, w, c, axis="x"), cyl("i", [0, cy, cz], Rb+d0, 3, c, axis="x", mode="sub"), bx("cut", -1, 1, y0, y1, -.4, -.12, c, mode="intersect")]
    zb = lambda y, d=0: cz-math.sqrt((Rb+d)**2-(y-cy)**2)
    board = grp("Back_board", [*shell("b", -.009, .009, .165, .515, .965, D), bx("sunk_line", -.066, .066, .545, .925, -1, 1, G, .03, mode="seam", blend=.003)])
    tilt = lambda y: math.degrees(math.asin((y-cy)/Rb))
    med = [cyl("disc", [0, 0, 0], .054, .012, D, axis="z", round=.3), cyl("sink", [0, 0, .008], .046, .010, G, axis="z", mode="sub")]
    med += [fine("curls", [spl("s", [(x, y, .004, r) for x, y, z, r in spiral(.0195, .012, .0165, 200, 1.35, -1, .0050, k=9)], D, **X), spl("t", [(x, y, .004, r) for x, y, z, r in spiral(.0170, -.022, .0135, 150, 1.3, 1, .0046, k=9)], D, **X), spl("stem", [(0, -.040, .004, .0035), (0, -.004, .004, .0060), (0, .028, .004, .0050), (0, .042, .004, .0028)], D), ball("bud", [0, .010, .006], [.013, .020, .010], D), spl("side", [(.012, -.002, .004, .0040), (.030, -.004, .004, .0042), (.043, .004, .004, .0025)], D, **X)])]
    low = [fine("ruyi", [spl("r", [(0, .024, 0, .0045), (.018, .020, 0, .0045), (.034, .004, 0, .0045), *[(x, y, 0, r) for x, y, z, r in spiral(.024, -.012, .013, 20, 1.2, -1, .0045, k=7)]], D, **X), spl("p", [(0, .024, 0, .005), (0, -.004, 0, .0045), (0, -.028, 0, .003)], D)])]
    W += [board, grp("Medallion", med, at=R([0, .848, zb(.848, -.009)]), rotate=R([tilt(.848), 0, 0])), grp("Ruyi", low, at=R([0, .645, zb(.645, -.009)]), rotate=R([tilt(.645), 0, 0]))]
    # little brackets: beside the board under the rail, and behind the front posts
    W += [fine("Ears", [spl("ear", [(.0815, .845, zb(.845), .0075), (.092, .895, zb(.895), .0085), (.112, .935, zb(.935)-.0, .0095), (.150, .950, -.246, .008)], C, .002, **X), spl("ear2", [(.0815, .800, zb(.80), .0045), (.094, .830, zb(.83), .0060), (.086, .862, zb(.862), .0070)], C, .002, **X)]),
          fine("Front_ears", [spl("fe", [(.302, .672, .206, .0060), (.312, .700, .216, .0070), (.326, .730, .226, .0080), (.335, .748, .238, .0080)], C, .002, **X)])]
    W.append(floor(C, 3))
    about = ("Mass: one round rail that sweeps from hand to hand in a horseshoe, falling from the back to the arms, its ends turned out into scrolled grips. Round splayed legs run through the seat and carry it, with a bent post at each side. Seat: moulded frame with mitred corners round a woven cane panel (two repeated strips). "
             "Back board cut from a wide ring, so that it leans and hollows; a sunk line, a carved medallion of mirrored scrolls and a lower ruyi head. Aprons with an ogee edge on all four sides (one half, mirrored and turned); stretchers that step up from the front foot rail to the back.")
    return about, tags("armchair", ["horseshoe chair", "chinese chair", "quanyi", "round-back chair", "ming chair"], "ground", {"Wood": M("lumber", finish=["carved", "varnished"]), "Cane": M("cane")}, setting=["home", "palace", "library"]), [L("Wood", W, .35), L("Cane", cane, .7)]

# ================================================================ lacquer screen
GO = dict(C="#c49b3e", D="#dab65c", G="#6f5118", E="#e3c676", F="#94732c")
def feather(n, x, y, a, l, r, c, z=.004, bow=10): return spl(n, [(x, y, z, r*.7), (x+l*.55*cos(a-bow*.4), y+l*.55*sin(a-bow*.4), z, r), (x+l*cos(a+bow*.4), y+l*sin(a+bow*.4), z*.6, .0026)], c)
def wing(y0, up, C, D, F):
    """One spread wing of a flying crane that heads for +x: arm, two rows of feathers."""
    s = up; wx, wy = .030, y0+s*.100
    k = [feather(f"quill{j}", wx-.004*j, wy-s*.010*j, s*(82+18*j), .125-.010*j, .0108, F if j < 3 else D) for j in range(5)]
    k += [feather(f"second{j}", .012-.006*j, y0+s*(.066-.022*j), s*(158+5*j), .085-.006*j, .0098, D) for j in range(3)]
    return k+[spl("arm", [(-.004, y0, .006, .018), (.034, y0+s*.050, .006, .015), (wx+.002, wy+s*.006, .006, .010), (.026, wy+s*.050, .005, .004)], C)]
def crane_fly(P=GO):
    C, D, G, F = P["C"], P["D"], P["G"], P["F"]
    return wing(.010, 1, C, D, F)+wing(-.010, -1, C, D, F)+[feather(f"tail{j}", -.050, .004-.006*j, 172+9*j, .075, .0095, F) for j in range(3)]+[spl("legs", [(-.05, -.002, .004, .0052), (-.13, -.010, .004, .0044), (-.205, -.020, .003, .0034)], C), spl("legs2", [(-.05, .008, .004, .0052), (-.13, .008, .004, .0044), (-.200, .0, .003, .0034)], C),
        spl("body", [(-.070, .002, .002, .014), (-.020, .0, .004, .027), (.040, .002, .004, .022), (.085, .014, .006, .0125), (.125, .020, .006, .0095), (.160, .030, .006, .0095)], C), ball("head", [.170, .033, .007], [.030, .024, .022], D), ball("crown", [.172, .044, .008], [.018, .010, .014], "#a8382a"), spl("beak", [(.180, .032, .006, .0055), (.225, .034, .005, .0026)], F)]
def crane_stand(P=GO, low=False):
    C, D, G, F = P["C"], P["D"], P["G"], P["F"]
    neck = [(.040, .232, .004, .018), (.078, .275, .006, .0125), (.066, .325, .006, .0100), (.082, .368, .006, .0098)] if not low else [(.040, .232, .004, .018), (.088, .240, .006, .0125), (.118, .200, .006, .0100), (.128, .150, .006, .0098)]
    hx_, hy, b = (.090, .376, (.140, .366)) if not low else (.130, .140, (.140, .092))
    return [spl("leg_a", [(-.006, .205, .003, .0060), (.004, .105, .004, .0046), (-.004, .004, .003, .0042)], F), spl("leg_b", [(.016, .205, .003, .0060), (.040, .110, .004, .0046), (.026, .004, .003, .0042)], F), ball("toes", [.014, .004, .003], [.062, .010, .010], F),
            *[feather(f"tail{j}", -.035, .215-.004*j, 190+16*j, .100-.008*j, .0125, F) for j in range(3)], spl("body", [(-.062, .205, .0, .016), (-.012, .222, .002, .036), (.044, .238, .002, .022)], C), *[feather(f"cover{j}", .020-.012*j, .236-.013*j, 186+5*j, .080, .0100, D, z=.026-.002*j) for j in range(3)],
            spl("neck", neck, C), ball("head", [hx_, hy, .007], [.028, .024, .022], D), ball("crown", [hx_-.002 if not low else hx_+.008, hy+.011, .008], [.018, .010, .014], "#a8382a"), spl("beak", [(hx_+.004, hy-.002, .006, .0055), (*b, .005, .0026)], F)]
def pine_fan(n, x, y, r, turn=0, P=GO):
    """A pad of pine needles: a fan on a flat foot, cut into needles."""
    return grp(n, [cyl("pad", [0, 0, 0], r, .016, P["C"], axis="z", round=.35), box("needles", [0, 0, .010], [.0042, r*.92, .012], P["G"], mode="sub", repeat=rad(18, r*.62, "z")), cyl("bud", [0, 0, .004], r*.20, .016, P["D"], axis="z", round=.5), bx("foot", -1, 1, -1, -r*.28, -1, 1, P["G"], mode="sub")], at=R([x, y, 0]), rotate=[0, 0, turn])
def limb(n, pts, P=GO):
    q = bands(n, [pts], .011, P["F"], m=None); q["children"][-1]["size"][:2] = [.42, 1.8]; q["children"][-1]["at"] = [0, .5, 0]; return q
def cloud2(n, x, y, s, P, tail=True, th=.085):
    """The lucky cloud in one flat group, lower: three round curls and a tail."""
    cs_ = ((-.105, 0, .095, 1, -60), (.105, 0, .095, -1, 240), (0, .115, .088, 1, 200)); k = [cyl("boss", [a, b, 0], r, th, P["C"], axis="z", round=.35) for a, b, r, *_ in cs_]
    k += [spl("curl", [(a+r*(1.02-.72*i/7)*cos(q+h*430*i/7), b+r*(1.02-.72*i/7)*sin(q+h*430*i/7), th/2+.004, r*.17*(1-.25*i/7)) for i in range(8)], P["G"], .004, mode="sub") for a, b, r, h, q in cs_]
    if tail: k.append(spl("tail", [(.02, -.04, .0, .062), (-.05, -.13, .0, .048), (-.20, -.17, .0, .037), (-.34, -.12, .0, .014)], P["C"]))
    return grp(n, k, at=R([x, y, 0]), size=s)
BEHIND = lambda c: box("behind", [0, 0, -.044], [2, 3, .08], c, mode="sub")
def rocks(P, pts):
    return [q for i, (x, y, a, b, t) in enumerate(pts) for q in (ball(f"rock{i}", [x, y, -.004], [a, b, .040], P["F"], rotate=[0, 0, t]), spl(f"crack{i}", [(x-a*.16, y+b*.40, .013, .0032), (x+a*.02, y+b*.12, .0165, .0036), (x-a*.05, y-b*.2, .0165, .0030)], P["G"], mode="sub"))]
def ripple(P, x0, x1, y, m):
    p = (x1-x0)/m; return [grp(f"wave{y}", [cyl("o", [0, 0, 0], p*.56, .013, P["C"], axis="z", round=.3), cyl("i", [0, 0, .008], p*.42, .010, P["G"], axis="z", mode="sub"), cyl("c", [0, 0, 0], p*.27, .013, P["D"], axis="z", round=.3)], at=[(x0+x1)/2, y, 0], repeat=lin(m, 1, 1, p, 0, 0))]
@design("furniture/screen_lacquer")
def screen_lacquer():
    P = GO; W, WL, BK, BKL = "#7a261b", "#96382a", "#211819", "#38292a"; w, H, t, th = .488, 1.92, .036, 16; hw = w/2; fw = .195
    Y = dict(low=(.175, .455), main=(.505, 1.525), top=(1.575, 1.835))
    def panel():
        k = [grp("Leaf", [bx("board", -hw, hw, .10, H-.035, -t/2, t/2, W, .10), *[bx(f"field_{n}", -fw, fw, a, b, t/2-.008, 1, BK, mode="sub", mirror="z") for n, (a, b) in Y.items()]])]
        k[0]["children"] += [bx(f"line_{n}", -fw-.011, fw+.011, a-.011, b+.011, -1, 1, "#4a130c", mode="seam", blend=.004) for n, (a, b) in Y.items()]
        k += [bx("top_rail", -hw, hw, H-.045, H, -t/2-.007, t/2+.007, W, .35), bx("foot", hw-.050, hw, 0, .14, -t/2-.004, t/2+.004, W, .12, mirror="x"),
              grp("Apron", [bx("a", 0, hw-.03, .050, .13, -.010, .010, W), cyl("c0", [0, .030, 0], .062, 1, W, axis="z", mode="sub"), cyl("c1", [.108, .034, 0], .052, 1, W, axis="z", mode="sub", blend=.004), bx("c2", 0, .160, -.1, .060, -1, 1, W, mode="sub")], mirror="x")]
        return k
    zf = t/2-.009
    # the picture runs over the four main fields: (x, y) of each field from its lower middle
    cl = lambda n, x, y, s, turn=0, tail=True: cloud2(n, x, y, s, P, tail)
    p1 = [*rocks(P, [(-.125, .060, .17, .15, 8), (.02, .035, .20, .085, -4), (.13, .030, .14, .070, 6)]), limb("trunk", [(-.115, .09, .040), (-.085, .25, .034), (-.120, .42, .030), (-.050, .58, .026), (.040, .70, .020), (.120, .79, .013), (.186, .815, .008)]), limb("branch", [(-.095, .47, .018), (.02, .475, .014), (.10, .52, .009), (.15, .515, .006)]), limb("branch2", [(-.045, .59, .018), (-.110, .70, .013), (-.145, .80, .008)]),
          *[pine_fan(f"fan{i}", x, y, r, a) for i, (x, y, r, a) in enumerate(((-.135, .845, .056, 0), (-.060, .800, .050, -8), (.035, .775, .052, 6), (.075, .885, .055, 0), (.140, .845, .050, -6), (.115, .575, .054, 0), (.030, .535, .046, 6), (-.150, .620, .042, 10)))], grp("Crane", crane_stand(P, True), at=[.028, .068, .002], size=1.0)]
    p2 = [limb("branch", [(-.190, .835, .010), (-.12, .86, .009), (-.05, .84, .006)]), *[pine_fan(f"fan{i}", x, y, r, a) for i, (x, y, r, a) in enumerate(((-.130, .915, .052, 0), (-.045, .880, .050, -8)))],
          grp("Crane", crane_fly(P), at=[.005, .560, .002], rotate=[0, 0, 24], size=.92), cl("cloud0", .090, .270, .42), cl("cloud1", -.095, .165, .36, 0, False), *ripple(P, -.180, .180, .030, 5)]
    p3 = [cyl("sun", [.075, .860, 0], .072, .018, P["D"], axis="z", round=.3), cyl("sun_ring", [.075, .860, .004], .056, 1, P["G"], axis="z", mode="seam", blend=.0035), cl("cloud0", -.030, .800, .42), grp("Crane", [grp("c", crane_fly(P), rotate=[0, 0, -20])], at=[-.015, .580, .002], size=.86), cl("cloud2", -.045, .245, .38), *ripple(P, -.180, .180, .030, 5)]
    p4 = [*rocks(P, [(.110, .075, .19, .19, -8), (-.05, .035, .22, .085, 4)]), limb("trunk", [(.130, .12, .032), (.095, .26, .027), (.135, .41, .023), (.080, .55, .018), (-.010, .65, .012), (-.090, .67, .007)]), limb("branch", [(.110, .46, .013), (.150, .58, .010), (.150, .68, .006)]),
          *[pine_fan(f"fan{i}", x, y, r, a) for i, (x, y, r, a) in enumerate(((-.115, .710, .054, 4), (-.030, .705, .052, -4), (.045, .640, .046, 0), (.140, .735, .054, 0), (.070, .800, .052, 6)))], grp("Crane", crane_stand(P), at=[-.075, .066, .002], size=1.02), cl("cloud0", -.045, .895, .38)]
    low = [fine("Low", [grp("q", [spl("frame", [(0, .098, .001, .0045), (.120, .098, .001, .0045), (.150, .070, .001, .0045), (.150, 0, .001, .0045)], P["C"]), spl("c0", [(.022, .0, .001, .0050), (.050, .040, .001, .0055), *[(x, y, .001, r) for x, y, z, r in spiral(.088, .034, .024, 130, 1.3, -1, .0055, k=6)]], P["D"]), ball("petal", [.0, .030, .001], [.026, .048, .014], P["C"]), ball("side", [.030, 0, .001], [.048, .022, .014], P["C"])], mirror="xy"), ball("heart", [0, 0, .003], [.022, .022, .016], P["D"])])]
    low[0]["children"][0]["children"][0]["curvature"] = .25
    G4 = []
    for i, pic in enumerate((p1, p2, p3, p4)):
        up4 = [grp("Picture", up([*pic, BEHIND(P["F"])], 4), at=[0, Y["main"][0]+.012, zf], size=.25), grp("Low_field", low, at=[0, sum(Y["low"])/2, zf]), grp("Top_field", [grp("pair", [cloud2("a", .092, -.004, .58, P, False)]+[spl("tail", [(.012, -.068, .006, .008), (.050, -.066, .008, .018), (.120, -.068, .008, .020), (.172, -.048, .006, .009)], P["C"])], mirror="x"), ball("pearl", [0, .020, .004], [.050, .050, .028], P["D"]), BEHIND(P["F"])], at=[0, sum(Y["top"])/2, zf]),
               grp("Back", [fine("m", [grp("ring", [cyl("o", [0, 0, 0], .118, .012, P["F"], axis="z", round=.3), cyl("i", [0, 0, 0], .104, 1, P["F"], axis="z", mode="sub")]), grp("q", [spl("c", [(.010, .078, .001, .005), (.044, .070, .001, .0065), *[(x, y, .001, r) for x, y, z, r in spiral(.046, .036, .024, 60, 1.25, -1, .0062, k=6)]], P["C"])], mirror="xy"), ball("h", [0, 0, 0], [.040, .040, .016], P["D"])])], at=[0, 1.05, -zf], rotate=[0, 180, 0])]
        G4.append(up4)
    step = .5; Ls, lt, parts = [], {}, {}; xz = [(step*cos(th)*(i-2), step*sin(th)*(.5 if i % 2 else -.5)) for i in range(5)]
    for i in range(4):
        (x0, z0), (x1, z1) = xz[i], xz[i+1]; a = -math.degrees(math.atan2(z1-z0, x1-x0)); place = lambda k: [grp("Panel", k, at=R([(x0+x1)/2, 0, (z0+z1)/2]), rotate=R([0, a, 0]))]
        n = i+1; Ls += [L(f"Wood_{n}", place(panel()), .3), L(f"Gilt_{n}", place(G4[i]), .35, .9)]; lt.update({f"Wood_{n}": M("lumber", finish=["lacquered"]), f"Gilt_{n}": M("lumber", finish=["gilded", "carved"])})
        if i:
            Ls.append(L(f"Brass_{n}", [grp("Hinges", [cyl("barrel", [0, 0, 0], .0125, .085, BR, round=.15, repeat=lin(1, 3, 1, .1, .72, .1)), cyl("line", [0, 0, 0], .0140, .010, BR_L, repeat=lin(1, 3, 1, .1, .72, .1), round=.3)], at=R([x0, 1.0, z0]))], .35, 1)); lt[f"Brass_{n}"] = M("brass")
            parts[f"panel_{n}"] = part([f"Wood_{n}", f"Gilt_{n}", f"Brass_{n}"], "hinge", [x0, 0, z0], [0, 1, 0], **({"on": f"panel_{i}"} if i > 1 else {}))
    about = ("Four leaves of red lacquer, 1.92 m high, set in a zigzag of 16 degrees and joined by three brass hinge barrels each; one leaf drawn. Leaf: a board with a thick top rail and two feet, an apron with an ogee edge between them, three black fields sunk in front and back with a moulding let into each. Gold relief runs over the four tall fields: a bent pine on rocks with a feeding crane, "
             "two cranes in flight between clouds, a sun, waves along the foot, a second pine with a standing crane. Pine needles are cut into round pads, feathers laid one by one. Clouds in the top fields, mirrored scrolls below, a round medallion on each back. Every leaf after the first is a part hinged to the one before.")
    return about, tags("folding_screen", ["lacquer screen", "room divider", "chinese screen", "crane screen", "coromandel screen", "screen"], "ground", lt, parts=parts, setting=["palace", "home"], depicts="crane"), Ls

# ================================================================ crescent-blade polearm
ST, ST_L, ST_D = "#9aa0a6", "#c3c8cc", "#5f666c"
def horned(n, pts, th, c): return fine(n, [spl("p", [(x, y, 0, r) for x, y, r in pts], c), box("flat", [pts[0][0], pts[0][1], 0], [.6, .6, th], c, mode="intersect")])
@design("arms/guandao")
def guandao():
    A, B, T = (1.585, .040), (1.900, .135), (2.205, -.040)       # the edge: heel, belly, tip (y, x)
    cy, cx, Rb = circle3(A, B, T); by, bx_, Ra = circle3((2.215, -.050), (2.045, .022), (1.850, -.040))
    a = math.radians
    disc = {"name": "disc", "brush": "lathe", "at": R([cx, cy, 0]), "rotate": [90, 0, 0], "profile": [R(p) for p in ((Rb-.060, -.0105), (Rb-.052, -.0092), (Rb-.001, -.0034), (Rb-.001, .0034), (Rb-.052, .0092), (Rb-.060, .0105))], "color": ST_L, "blend": 0}
    blade = [disc, cyl("flat", [cx, cy, 0], Rb-.052, .1, ST, axis="z", mode="seam", blend=.0022), cyl("back", [bx_, by, 0], Ra, 1, ST_D, axis="z", mode="sub"), bx("behind", -3, -.036, 0, 1.852, -1, 1, ST_D, mode="sub"), bx("below", -3, 3, 0, 1.535, -1, 1, ST_D, mode="sub"), bx("point", -1, 1, 2.186, 3, -1, 1, ST_D, mode="sub"), bx("far", -3, -.0405, 1.8, 3, -1, 1, ST_D, mode="sub"),
             horned("Spur", [(.004, 1.790, .034), (-.034, 1.800, .030), (-.072, 1.826, .021), (-.092, 1.868, .012), (-.090, 1.908, .002)], .018, ST), horned("Spur_low", [(.0, 1.710, .026), (-.036, 1.712, .018), (-.060, 1.732, .010), (-.064, 1.758, .002)], .018, ST),
             cyl("ring_hole", [-.046, 1.812, 0], .0095, 1, ST_D, axis="z", mode="sub")]
    # sunk line inside the edge and a sunk cloud scroll, both faces
    ln = [(cx+(Rb-.066)*math.cos(t), cy+(Rb-.066)*math.sin(t), .0030) for t in np.linspace(math.asin((1.66-cy)/Rb), math.asin((2.10-cy)/Rb), 9)]
    sc = [[(.010, 1.690, .0040), (.030, 1.735, .0042), *[(x, y, .0040) for x, y, *_ in spiral(.020, 1.775, .021, -10, 1.25, 1, 1, k=8)]], [(.036, 1.785, .0030), (.050, 1.835, .0042), *[(x, y, .0040) for x, y, *_ in spiral(.030, 1.885, .023, -20, 1.25, 1, 1, k=8)]]]
    blade.append({**fine("Engraving", [spl(f"cut{i}", [(x, y, .0118 if i else .0112, r) for x, y, r in p], ST_D, mirror="z") for i, p in enumerate([ln, *sc])]), "mode": "sub"})
    # dragon head: jaws round the heel of the blade, back of the head to the back of the blade
    P = dict(C=BR, G=BR_D, D=BR_L, E="#e2c373", F=BR_D)
    hd = [q for q in dhead(P, whisker=False) if not q["name"].startswith(("tongue", "molar", "incisor", "beard3"))]
    for q in hd:
        if q["name"] in ("horn", "tine", "tine_front"): a_, b_ = q["points"][-2:]; q["points"][-1] = R([*(np.array(a_[:3])*.4+np.array(b_[:3])*.6), .034]); q["points"] = [[*v[:3], round(v[3]*1.25, 4)] for v in q["points"]]
    brass = [grp("Head", [grp("h", hd, rotate=[0, 90, 0])], at=[-.010, 1.515, 0], rotate=[0, 0, 90], size=.205)]
    brass += [lathe("socket", [0, 1.40, 0], [R(p) for p in ((.026, -.105), (.030, -.098), (.030, -.080), (.0265, -.074), (.0265, -.030), (.033, -.022), (.036, -.008), (.033, .006), (.034, .040), (.044, .075), (.046, .105))], BR), *[cyl(f"collar{i}", [0, y, 0], r, .012, BR_L, round=.45) for i, (y, r) in enumerate(((1.302, .0335), (1.350, .0315), (1.394, .041)))],
              lathe("guard", [0, 1.425, 0], [(.030, -.014), (.060, -.008), (.066, 0), (.060, .008), (.030, .014)], BR), grp("petals", [ball("petal", [0, 0, 0], [.030, .012, .024], BR_L)], at=[0, 1.425, 0], repeat=rad(10, .062))]
    brass += [lathe("butt", [0, 0, 0], [R(p) for p in ((.002, 0), (.012, .018), (.021, .050), (.027, .078), (.024, .100), (.028, .112), (.033, .122), (.033, .140), (.0275, .150), (.0275, .232), (.031, .238), (.031, .252), (.026, .258))], BR), *[cyl(f"butt_ring{i}", [0, y, 0], .0305, .010, BR_L, round=.45) for i, y in enumerate((.170, .190, .210))]]
    shaft = [cyl("shaft", [0, .78, 0], .0225, 1.10, "#6e2d1e"), *[cyl(f"band{i}", [0, y, 0], .0238, .012, "#3d1b10", round=.3) for i, y in enumerate((.300, .322, 1.232, 1.254))]]
    # cord grip: one tilted turn, repeated
    cord = [grp("wrap", [cyl("turn", [0, 0, 0], .0262, .0155, RED, round=.7, rotate=[0, 0, 9])], at=[0, .80, 0], repeat=lin(1, 15, 1, 0, .0172, 0)), cyl("core", [0, .80, 0], .0238, .262, RED_D), *[cyl(f"end{i}", [0, y, 0], .0280, .014, RED_D, round=.5) for i, y in enumerate((.665, .935))]]
    about = ("Mass: a straight round shaft with a broad crescent blade. Blade: a disc turned with a bevelled rim gives the whole curved edge; its back is cut by a second circle, a hooked spur with a hole and a lower prong stand out behind. Sunk line and two cloud scrolls on both faces. "
             "A brass dragon head in profile holds the heel of the blade between its jaws, horns and mane swept down along the socket; flat lobed guard, collars, a pointed butt. Cord grip from one tilted turn, repeated. Stands on its butt, broad face to the front, edge to the right.")
    return about, tags("polearm", ["guandao", "glaive", "dragon blade", "chinese halberd", "crescent blade", "reclining moon blade"], "held", {"Steel": M("steel", finish=["polished"]), "Brass": M("brass", hollow=True), "Wood": M("lumber", finish=["lacquered"]), "Cord": M("rope")}, style=["military", "ornate"], setting=["battlefield", "palace"]), \
        [L("Steel", blade, .28, 1), L("Brass", brass, .35, 1), L("Wood", shaft, .35), L("Cord", cord, .8)]

# ================================================================ tiger shield
def tiger(P):
    """A snarling tiger's face in high relief, about 1 wide and 1.05 high, centred between nose and brow, on the plane z 0."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s = lambda n, p, c=C, b=.015, **k: spl(n, p, c, b, **k)
    k = [ball("skull", [0, .10, -.02], [.80, .78, .50], C), ball("forehead", [0, .25, .08], [.56, .36, .34], C, blend=.05), ball("cheek", [.255, -.10, .06], [.32, .46, .34], C, blend=.05, **X), ball("jowl", [.235, -.29, .04], [.26, .38, .30], C, blend=.05, **X),
         ball("muzzle", [.105, -.115, .235], [.27, .20, .24], C, blend=.04, **X), box("bridge", [0, .07, .22], [.17, .34, .20], C, round=.7, blend=.05, rotate=[14, 0, 0]), ball("chin", [0, -.455, .15], [.32, .16, .26], C, blend=.04), s("jaw", [(.245, -.27, .08, .075), (.215, -.40, .11, .070), (.10, -.475, .15, .062), (0, -.485, .16, .060)], C, .04, **X)]
    k += [grp("mouth", [ball("gape", [0, -.300, .24], [.37, .27, .34], G), box("gape_top", [0, -.255, .28], [.33, .11, .24], G, round=.5, blend=.02)], mode="sub", blend=.012), s("tongue", [(0, -.36, .10, .065), (0, -.375, .17, .065), (0, -.385, .215, .040)], D),
          s("lip", [(0, -.185, .350, .022), (.06, -.200, .350, .026), (.135, -.205, .310, .028), (.190, -.235, .240, .030), (.210, -.310, .195, .028), (.180, -.385, .205, .026), (.10, -.425, .235, .025), (0, -.432, .245, .025)], C, .010, **X),
          s("fang", [(.118, -.215, .295, .034), (.121, -.285, .300, .026), (.116, -.350, .285, .010)], E, 0, **X), s("fang_low", [(.092, -.415, .235, .030), (.095, -.355, .250, .023), (.092, -.305, .245, .010)], E, 0, **X),
          *[ball(f"tooth{i}", [x, -.222, .318-.010*i], [.036, .052, .034], E, **X) for i, x in enumerate((.020, .058))], *[ball(f"tooth_low{i}", [x, -.408, .240], [.034, .050, .034], E, **X) for i, x in enumerate((.018, .053))]]
    k += [ball("nose", [0, -.045, .335], [.185, .110, .13], D, blend=.012), s("nose_top", [(0, .015, .325, .040), (.045, -.005, .330, .034), (.082, -.030, .315, .026)], D, .010, **X), ball("nostril", [.050, -.068, .385], [.060, .040, .06], G, mode="sub", blend=.005, **X), s("philtrum", [(0, -.095, .385, .010), (0, -.18, .368, .010)], G, .004, mode="sub"),
          *[ball(f"pit{i}", p, [.020]*3, G, mode="sub", **X) for i, p in enumerate(([.095, -.105, .355], [.135, -.090, .340], [.120, -.135, .348], [.165, -.120, .318]))]]
    # eyes under a frowning brow
    k += [ball("socket", [.160, .100, .225], [.200, .120, .14], G, mode="sub", blend=.014, rotate=[0, 0, 18], **X), ball("eyeball", [.162, .098, .185], [.118]*3, E, **X), cyl("iris", [.158, .095, .245], .022, .03, G, axis="z", mode="sub", **X),
          s("lid_up", [(.062, .062, .262, .012), (.110, .125, .268, .021), (.170, .160, .250, .022), (.250, .150, .195, .014)], C, .008, **X), s("lid_low", [(.062, .060, .265, .012), (.115, .047, .262, .017), (.180, .066, .235, .018), (.250, .125, .190, .012)], C, .008, **X),
          s("brow", [(.030, .120, .310, .030), (.080, .195, .300, .048), (.160, .245, .270, .052), (.250, .235, .200, .042), (.320, .270, .110, .018)], D, .014, **X),
          *[s(f"frown{i}", [(0, y, z, r), (.055, y+.030, z-.008, r), (.130, y+.010, z-.030, r*.95), (.215, y+.035, z-.085, r*.45)], D, .008, **X) for i, (y, z, r) in enumerate(((.265, .262, .024), (.330, .240, .024), (.392, .200, .020), (.446, .145, .016)))],
          s("crease", [(.055, .030, .310, .012), (.105, -.005, .310, .013), (.180, -.020, .265, .012), (.240, -.080, .215, .009)], G, .006, mode="sub", **X)]
    # cheek folds and ruff: long tapering strokes that sweep round the face
    k += [s(f"fold{i}", p, D, .010, **X) for i, p in enumerate(([(.225, .020, .220, .020), (.300, -.040, .205, .032), (.320, -.150, .190, .030), (.280, -.255, .180, .014)], [(.300, .060, .165, .020), (.375, -.020, .140, .034), (.390, -.170, .120, .032), (.340, -.320, .110, .014)]))]
    k += [s(f"ruff{i}", p, C, .010, **X) for i, p in enumerate(([(.330, .180, .06, .045), (.425, .140, .05, .042), (.475, .040, .035, .030), (.485, -.050, .02, .010)], [(.370, .020, .05, .045), (.450, -.050, .045, .042), (.480, -.160, .03, .030), (.465, -.250, .02, .010)], [(.350, -.140, .05, .045), (.430, -.215, .045, .042), (.430, -.320, .03, .030), (.390, -.400, .02, .010)], [(.300, -.280, .05, .045), (.365, -.365, .045, .040), (.340, -.460, .03, .028), (.280, -.520, .02, .010)]))]
    k += [grp("ear", [ball("shell", [0, .055, 0], [.215, .275, .130], C), ball("tip", [.010, .150, 0], [.110, .150, .09], C, blend=.03), ball("cup", [0, .050, .060], [.135, .195, .110], G, mode="sub", blend=.006), *[s(f"tuft{i}", [(x, -.045, .035, .024), (x*.8, .030, .050, .020), (x*.4+.01, .100, .040, .009)], D, 0) for i, x in enumerate((-.032, .028))]], at=[.325, .375, .055], rotate=[-10, 16, -34], **X)]
    return k
@design("arms/shield_tiger")
def shield_tiger():
    C, D, G, E, F = "#a5823a", "#bd9a4c", "#4f3b18", "#cfb067", "#59441f"; R0 = .40; P = dict(C=C, D=D, G=G, E=E, F=F); lp = lambda *p: [R(q) for q in p]
    turn = lambda n, prof, c, **k: grp(n, [lathe("t", [0, 0, 0], prof, c)], rotate=[90, 0, 0], **k)
    # turned about z: radius against depth; the dish is hollow behind
    dish = [turn("Dish", lp((.398, -.040), (.400, -.030), (.340, .000), (.300, .010), (.150, .026), (0, .030)), F), turn("Rim", lp((.352, -.045), (.400, -.041), (.4035, -.030), (.4035, -.004), (.398, .006), (.350, .010)), C), torus("edge", [0, 0, .004], .393, .0105, D, "xy", k=24), torus("inner", [0, 0, .010], .335, .0095, D, "xy", k=24),
            cyl("rim_line", [0, 0, 0], .378, 1, G, axis="z", mode="seam", blend=.003)]
    dish += [grp("Studs", [cyl("stud", [0, .3625, .010], .0145, .018, D, axis="z", round=.6)])] if 0 else [grp("Studs", [ball("stud", [0, 0, 0], [.030, .030, .022], E)], at=[0, 0, .011], repeat=rad(16, .3645, "z")), grp("Stud_rings", [cyl("seat", [0, 0, 0], .0185, .010, C, axis="z", round=.3)], at=[0, 0, .009], repeat=rad(16, .3645, "z"))]
    # flame scrolls round the face on the sunk ground
    fl = lambda a, r, h: (r*sin(a), r*cos(a), .018, h); band = []
    for i, a in enumerate((9, 24, 76, 92, 112, 130, 147, 160, 173)):
        t = 1 if i % 2 else -1; band.append(spl(f"flame{i}", [fl(a-6*t, .248 if a < 100 else .262, .010), fl(a+3*t, .272, .0120), fl(a+5.5*t, .300, .0090), fl(a-.5*t, .312, .0065), fl(a-2*t, .294, .0050)], D, **X))
    face = grp("Tiger", tiger(P), at=[0, -.006, .000], size=.505)
    back = [turn("Hollow", lp((.36, -.3), (.352, -.10), (.345, -.036), (.300, -.012), (.150, .004), (0, .008)), F, mode="sub")]
    # behind: two leather straps on riveted plates
    grip = [spl("arm_strap", [(-.085, -.13, -.002, .014), (-.092, -.06, -.062, .013), (-.092, .04, -.066, .013), (-.085, .13, -.002, .014)], "#6e3d22"), spl("hand_strap", [(.105, -.10, -.002, .014), (.108, -.05, -.056, .013), (.108, .05, -.056, .013), (.105, .10, -.002, .014)], "#6e3d22")]
    plates = [grp(f"plate{i}", [box("p", [0, 0, 0], [.060, .044, .016], C, round=.3), cyl("r", [0, 0, -.008], .009, .010, E, axis="z", round=.5)], at=[x, y, .000]) for i, (x, y) in enumerate(((-.085, .13), (-.085, -.13), (.105, .10), (.105, -.10)))]
    about = ("Mass: a round bronze dish turned about its middle, hollow behind, with a heavy rolled rim, an inner bead and a sunk line. Repeats: sixteen domed studs in the rim. On the sunk ground a tiger's face in high relief: smooth masses blended into one head, then eye sockets, nostrils, ears and a deep open mouth cut in, "
             "fangs, frowning brow with three folds, cheek folds and a ruff of long strokes, one half mirrored; flame scrolls round it. Behind: two leather straps on riveted plates. Stands on its lower edge, face to +z.")
    return about, tags("shield", ["tiger shield", "round shield", "chinese shield", "bronze shield", "beast shield"], "held", {"Bronze": M("bronze", hollow=True), "Leather": M("leather")}, style=["military", "ornate"], setting=["battlefield", "palace"], depicts="tiger"), \
        [L("Bronze", [grp("Shield", dish+band+[face]+back+plates, at=[0, R0+.0035, .045])], .4, 1), L("Leather", [grp("Straps", grip, at=[0, R0+.0035, .045])], .7)]

# ================================================================ writing
def main(args):
    for t in args or TYPES:
        about, tg, layers = FUN[t](); d = ROOT/TYPES[t]/"candidates"
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"c01.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
if __name__ == "__main__": main(sys.argv[1:])
