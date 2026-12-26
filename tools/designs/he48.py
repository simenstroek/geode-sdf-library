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
    C, D, G = "#6f744c", "#8f8e5c", "#33402f"; W, WL, WD = RL, RL_L, RL_D; yu, yl = 1.545, .930; hb = .048; xp = .84
    wood = [grp("Side", [bx("post", xp-.042, xp+.042, .07, yu+.02, -.042, .042, W, .10), bx("post_line", xp-.022, xp+.022, .47, .82, -1, 1, WD, mode="seam", blend=.004), bx("post_line2", xp-.022, xp+.022, 1.04, 1.45, -1, 1, WD, mode="seam", blend=.004),
                         bx("sled", xp-.062, xp+.062, 0, .085, -.29, .29, W, .16), bx("sled_cut", 0, 2, -.02, .026, -.17, .17, WD, .5, mode="sub"), bx("sled_top", xp-.052, xp+.052, .080, .118, -.175, .175, WL, .25),
                         grp("brace", [cyl("lobe0", [xp, .135, .100], .062, .052, WL, axis="x", round=.15), cyl("lobe1", [xp, .225, .072], .050, .052, WL, axis="x", round=.15), cyl("lobe2", [xp, .305, .052], .038, .052, WL, axis="x", round=.15), cyl("lobe3", [xp, .368, .040], .028, .052, WL, axis="x", round=.15),
                                       *[cyl(f"eye{i}", [xp, y, z], r, .2, WD, axis="x", mode="sub") for i, (y, z, r) in enumerate(((.145, .112, .017), (.232, .082, .013), (.310, .060, .009)))], bx("back", xp-.026, xp+.026, .08, .39, 0, .055, W)], mirror="z")], mirror="x"),
            bx("beam_up", -.80, .80, yu-hb, yu+hb, -.040, .040, W, .10), bx("beam_low", -xp, xp, yl-hb, yl+hb, -.036, .036, W, .10), bx("rail", -xp, xp, .150, .205, -.030, .030, W, .12),
            bx("line_up", -.76, .76, yu-.020, yu+.020, -1, 1, WD, mode="seam", blend=.004), bx("line_low", -.76, .76, yl-.020, yl+.020, -1, 1, WD, mode="seam", blend=.004)]
    # bronze ends of the upper beam, turned up; collars where the lower beam meets the posts
    fit = [grp("End", [spl("tip", [(.90, yu+.002, 0, .052), (.965, yu+.012, 0, .054), (1.02, yu+.048, 0, .050), (1.055, yu+.105, 0, .036)], C), bx("flat", 0, 2, yu-.056, yu+.16, -.046, .046, C, mode="intersect"), bx("sleeve", .745, .945, yu-.056, yu+.056, -.046, .046, C, .12), bx("cut", 0, 2, yu-.3, yu-.056, -1, 1, C, mode="sub"),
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
                       parts={"bells_upper": part(["Bronze_upper"], "hinge", [0, yu-hb-.050, 0], [1, 0, 0]), "bells_lower": part(["Bronze_lower"], "hinge", [0, yl-hb-.050, 0], [1, 0, 0])}, setting=["palace", "temple"]), \
        [L("Wood", wood, .35), L("Bronze", fit+h1+h2, .45, .8), L("Bronze_upper", b1, .45, .8), L("Bronze_lower", b2, .45, .8)]

# ================================================================ writing
def main(args):
    for t in args or TYPES:
        about, tg, layers = FUN[t](); d = ROOT/TYPES[t]/"candidates"
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"c01.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
if __name__ == "__main__": main(sys.argv[1:])
