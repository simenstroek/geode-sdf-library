"""FN03: redos of the African bird staff and throwing knife, a Maori spoon, and First Nations camp, basket, clothing, tool and fishing props.
Usage: python tools/designs/fn03.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, almond, L
from fn01 import spl, tags, paint, oring, uform
from he01 import Field, view, drape
from he04 import ovoid
from na05 import path


def seg(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": [round(float(v), 4) for v in a], "to": [round(float(v), 4) for v in b], "radius": r, "color": c, "round": k.pop("round", .3), "blend": 0, **k}
def M(m, **k): return {"material": m, **k}
def circ3(a, b, c):
    A = np.array([[2*(b[0]-a[0]), 2*(b[1]-a[1])], [2*(c[0]-a[0]), 2*(c[1]-a[1])]]); y = [b[0]**2+b[1]**2-a[0]**2-a[1]**2, c[0]**2+c[1]**2-a[0]**2-a[1]**2]
    m = np.linalg.solve(A, y); return float(m[0]), float(m[1]), math.dist(m, a)
def cvx(n, pts, t, c, z=0, **k):
    """A convex outline cut from a plate of thickness t (facing z): the bounding block, one cut per edge."""
    p = np.array(pts, float); mid = p.mean(0); lo, hi = p.min(0), p.max(0)
    kids = [box("block", [*((lo+hi)/2), 0], [*(hi-lo), t], c)]
    big = 4*float(max(hi-lo))
    for i in range(len(p)):
        a, b = p[i], p[(i+1) % len(p)]; d = (b-a)/np.linalg.norm(b-a); nm = np.array([d[1], -d[0]])
        if nm @ (a-mid) < 0: nm = -nm
        o = (a+b)/2+nm*big/2
        kids.append(box(f"edge{i}", [round(float(o[0]), 5), round(float(o[1]), 5), 0], [big, big, t+.2], c, mode="sub", rotate=[0, 0, round(math.degrees(math.atan2(d[1], d[0])), 3)]))
    return grp(n, kids, at=[0, 0, z], **k)
def rring(n, at, ro, ri, t, c, rnd=.2, **k):
    """Flat ring facing z."""
    return grp(n, [cyl("o", [0, 0, 0], ro, t, c, axis="z", round=rnd), cyl("i", [0, 0, 0], ri, t+.2, c, axis="z", mode="sub")], at=at, **k)
def hoop(n, y, R, r, c, at=(0, 0), m=24, **k):
    """Round-section ring about the upright axis."""
    pts = [(at[0]+R*math.cos(2*math.pi*i/m), y, at[1]+R*math.sin(2*math.pi*i/m), r) for i in range(m+1)]
    return spl(n, pts, c, **k)
def cord(n, pts, r, c, **k): return spl(n, [(*p, r) for p in pts], c, **k)
def interp(P, y): return float(np.interp(y, [q[1] for q in P], [q[0] for q in P]))
def off(P, d): return [[round(max(0, r+d), 4), y] for r, y in P]
def turned(n, a, kids): return grp(n, kids, rotate=[0, a, 0])


# ================================================================ PART 1
def staff_bird():
    W, WD, WL = "#b06c3c", "#4a2410", "#c4804a"
    shaft = [cyl("shaft", [0, .53, 0], .022, 1.06, W, round=.2),
             cyl("foot", [0, .040, 0], .027, .080, WL, round=.25),
             grp("foot_cuts", [hoop("g1", .028, .030, .0095, WD), hoop("g2", .060, .030, .0095, WD)], mode="sub"),
             *[hoop(f"collar{i}", y, .021, .0095, WL) for i, y in enumerate((.30, .34, .60))]]
    pts = []
    for i in range(73):
        t = i/72; a = t*4.5*2*math.pi; y = .625+t*.36
        pts.append((.029*math.cos(a), y, .029*math.sin(a), .0105))
    shaft.append(spl("spiral", pts, WD, blend=.002, mode="sub"))
    body = [spl("body", [(-.022, 1.150, 0, .060), (-.010, 1.105, 0, .080), (.020, 1.060, 0, .068), (.062, 1.005, 0, .040), (.112, .948, 0, .009)], W),
            spl("socket", [(0, .975, 0, .030), (-.008, 1.06, 0, .05)], W, blend=.02)]
    head = [spl("neck", [(-.028, 1.150, 0, .050), (-.052, 1.215, 0, .033), (-.042, 1.272, 0, .034), (-.012, 1.300, 0, .040)], W, blend=.02),
            ball("skull", [-.004, 1.303, 0], [.108, .094, .086], W, blend=.012),
            spl("beak", [(.020, 1.308, 0, .034), (.075, 1.318, 0, .025), (.122, 1.300, 0, .019), (.148, 1.265, 0, .013), (.154, 1.222, 0, .0065)], WL, blend=.008)]
    F = Field(body)
    cuts = []
    for side, az in (("f", 0), ("b", 180)):
        s = 1 if az == 0 else -1
        v = view((0, 1.07, 0), az)
        for i, pts2 in enumerate(([(-.070, .045), (-.020, .010), (.030, -.040), (.075, -.095)], [(-.072, -.005), (-.030, -.030), (.010, -.062), (.040, -.090)],
                                  [(-.030, .070), (.025, .035), (.058, -.015), (.080, -.070)])):
            cuts.append(drape(F, f"feather{side}{i}", v, [(s*a, b) for a, b in pts2], .0095, WD, sink=.006, mirror=None))
    cuts.append(cord("wing_edge", [(-.085, 1.160, 0), (.000, 1.168, .083), (.055, 1.115, .070)], .0095, WD, mode="sub", mirror="z"))
    gape = cord("gape", [(.030, 1.296, .036), (.078, 1.300, .026), (.118, 1.284, .020), (.140, 1.252, .013)], .0062, WD, mode="sub", mirror="z")
    eye = [grp("eye_socket", [rring("r", [0, 0, 0], .022, .0145, .016, WD, rnd=.2)], at=[-.002, 1.315, .043], mode="sub", mirror="z"),
           ball("pupil", [-.002, 1.315, .039], [.024, .024, .016], WD, mirror="z")]
    about = ("Mass: a turned hardwood staff with a ringed foot and collars, a spiral cut up its upper shaft. Top: one smooth carved bird, a drop-shaped feathered breast "
             "tapering to a tail tip, a calm curved neck, round head and one long down-curved beak. Cut: feather lines, wing edge, gape, ringed eyes.")
    return about, tags("staff", ["bird staff", "bird headed staff", "ceremonial staff", "walking staff", "sceptre"], "held", {"Wood": M("lumber")}), \
        [L("Wood", shaft+body+head+cuts+[gape]+eye, .4)]


def knife_throwing():
    EDGE, STEEL, DK = "#e8ecef", "#a9b0b7", "#6b7077"
    s = .00104
    P = lambda px, py: ((px-348)*s, (612-py)*s)
    def cres(n, outer, inner, clip, t, c, d=0):
        ox, oy, R = circ3(*[P(*q) for q in outer]); ix, iy, r = circ3(*[P(*q) for q in inner])
        return grp(n, [cyl("outer", [ox, oy, 0], R-d, t, c, axis="z"), cyl("inner", [ix, iy, 0], r+d, t+.1, c, axis="z", mode="sub"),
                       cvx("clip", [P(*q) for q in clip], t+.05, c, mode="intersect")])
    right = dict(outer=[(362, 366), (452, 215), (328, 109)], inner=[(350, 290), (399, 205), (328, 109)], clip=[(330, 366), (300, 290), (300, 60), (520, 60), (520, 366)])
    left = dict(outer=[(154, 381), (248, 271), (372, 300)], inner=[(154, 381), (262, 316), (330, 350)], clip=[(130, 440), (130, 220), (350, 220), (385, 300), (355, 380)])
    neck = [P(328, 450), P(368, 450), P(372, 340), P(358, 300), P(322, 310), P(330, 350)]
    guard = [[P(348, 468), P(311, 446), P(348, 420)], [P(348, 468), P(385, 446), P(348, 420)]]
    edge = [cres("horn_r", t=.009, c=EDGE, **right), cres("horn_l", t=.009, c=EDGE, **left),
            cvx("neck_edge", neck, .0089, STEEL)]
    flat_ = [cres("horn_r_flat", t=.019, c=STEEL, d=.0095, **right), cres("horn_l_flat", t=.0188, c=STEEL, d=.0095, **left),
             cvx("neck_flat", neck, .0192, STEEL), *[cvx(f"spur{i}", g, .016, STEEL) for i, g in enumerate(guard)]]
    cx, cy = P(348, 582)
    iron = edge+flat_+[rring("ring", [cx, cy, 0], 32*s, 18*s, .018, STEEL, rnd=.45), seg("tang", (0, cy+24*s, 0), (0, P(0, 455)[1], 0), .010, DK),
                       cyl("ferrule", [0, P(0, 553)[1], 0], .0165, .020, DK, round=.3)]
    y0, y1 = P(0, 548)[1], P(0, 464)[1]
    wrap = [cyl("grip", [0, (y0+y1)/2, 0], .0165, y1-y0, "#5e2f1a", round=.15), grp("turns", [hoop("w", 0, .0145, .0068, "#8a4a28")], at=[0, (y0+y1)/2, 0], repeat=lin(1, 7, 1, 0, (y1-y0)/7, 0))]
    about = ("Mass: one flat forged plate cut to two crescent horns (each a disc less an off-centre disc, meeting in a sharp point) on a straight neck with two pointed spurs. "
             "Added: a thicker flat over a thin bright edge (the bevel), a ring pommel, a ferrule and a leather-wound grip.")
    return about, tags("throwing_knife", ["throwing knife", "kpinga", "mambele", "curved blade", "throwing blade"], "held", {"Metal": M("iron"), "Leather": M("leather")}), \
        [L("Metal", iron, .35, .7), L("Leather", wrap, .75)]


def spoon_carved():
    W, WI, WD = "#c4844e", "#a9622f", "#86481f"
    bowl = [ball("bowl", [0, .066, -.002], [.128, .134, .080], W),
            cvx("neck", [(-.040, .112), (.040, .112), (.016, .178), (-.016, .178)], .022, W, blend=.014),
            box("face_cut", [0, .066, .062], [.3, .3, .10], W, mode="sub"),
            ball("hollow", [0, .064, .012], [.108, .114, .078], WI, mode="sub")]
    handle = [cvx("stem", [(-.018, .165), (.018, .165), (.031, .330), (-.031, .330)], .022, W),
              rring("eye_end", [0, .346, 0], .034, .0125, .022, W, rnd=.3)]
    cuts = []
    def curl(n, x, y, r, a0, turns, hand):
        pts = [(x+r*(1-.62*i/14)*math.cos(math.radians(a0)+hand*turns*2*math.pi*i/14), y+r*(1-.62*i/14)*math.sin(math.radians(a0)+hand*turns*2*math.pi*i/14), .0192) for i in range(15)]
        return cord(n, pts, .0042, WD, mode="sub", mirror="z")
    for i, (y, sgn) in enumerate(((.205, 1), (.245, -1), (.290, 1))):
        r = .0155+.0015*i
        cuts.append(curl(f"koru{i}", sgn*.003, y, r, -90 if sgn > 0 else 90, 1.3, sgn))
    cuts += [cord("band_a", [(-.028, .180, .0192), (.028, .180, .0192)], .0047, WD, mode="sub", mirror="z"),
             cord("band_b", [(-.032, .317, .0192), (.032, .317, .0192)], .0047, WD, mode="sub", mirror="z"),
             rring("head_ring", [0, .346, .012], .0255, .019, .008, WD, mode="sub"), rring("head_ring_b", [0, .346, -.012], .0255, .019, .008, WD, mode="sub")]
    about = ("Mass: a deep round bowl (a flattened ball, faced off and scooped) flowing through a flared neck into a flat handle with a pierced ring end. "
             "Cut: koru curls down the handle, two bands, a ring round the eye. Carved both faces.")
    return about, tags("spoon", ["carved spoon", "wooden spoon", "ladle", "serving spoon", "maori spoon"], "held", {"Wood": M("lumber")}), [L("Wood", bowl+handle+cuts, .35)]


def fishbody(n, Ln, Wd, T, skin, back=None, ribs=None):
    """A fish along local y, head at -y, flat to z."""
    a, b = Wd/2, Ln/2
    def lens(nm, c, t, grow=0):
        return grp(nm, [almond("oval", [0, 0, 0], a, b, t, c, grow=grow), ball("round", [0, 0, 0], [Wd*1.25, Ln*1.15, t], c, mode="intersect")])
    kids = [lens("body", skin, T)]
    if back: kids.append(grp("back", [lens("b", back, T+.006, .002), box("half", [-a, 0, 0], [a*1.2, Ln, T*2], back, mode="intersect")]))
    kids += [cvx("tail", [(-a*.20, b*.80), (a*.20, b*.80), (a*1.05, b*1.30), (-a*1.05, b*1.30)], T*.40, back or skin),
             cvx("notch", [(0, b*1.02), (a*.55, b*1.3), (-a*.55, b*1.3)], T+.1, back or skin, mode="sub")]
    if ribs:
        kids += [box("spine", [0, b*.05, T/2], [.012, Ln*.62, .016], ribs, mode="sub"),
                 grp("ribs", [box("r", [a*.42, 0, T/2], [a*.75, .010, .016], ribs, mode="sub", rotate=[0, 0, 32]), box("l", [-a*.42, 0, T/2], [a*.75, .010, .016], ribs, mode="sub", rotate=[0, 0, -32])],
                     at=[0, .0, 0], mode="sub", repeat=lin(1, 4, 1, 0, Ln*.14, 0))]
    else:
        kids += [rring("gill", [0, -b*.80, T/2], b*.30, b*.30-.011, .020, "#3c4a50", mode="sub"), rring("gill_b", [0, -b*.80, -T/2], b*.30, b*.30-.011, .020, "#3c4a50", mode="sub")]
    kids += [ball("eye", [a*.12, -b*.66, T*.42], [.028, .028, .022], "#1d2326", mirror="z")]
    return grp(n, kids)


def lash(n, at, r, h, c, **k):
    return grp(n, [cyl("turns", [0, 0, 0], r, h, c, round=.5), hoop("groove", 0, r+.003, .0062, "#6f5633", mode="sub")], at=at, **k)


def rack_fish_hanging():
    W, WD, C = "#b98c60", "#8a6540", "#c9a86f"
    X, H = .98, 1.36
    wood = []
    for i, x in enumerate((-X, X)):
        for j, z in enumerate((-1, 1)):
            foot = (x*1.06, .0, z*.42); top = (x*1.06-(.025*z), H*1.14, -z*.070)
            wood.append(seg(f"leg{i}{j}", foot, top, .038 if j else .036, W, round=.35))
    wood.append(seg("ridge", (-X-.21, H+.028, 0), (X+.21, H+.028, 0), .036, WD, round=.35))
    ropes = [grp("lash", [hoop("a", H+.005, .052, .014, C), hoop("b", H+.045, .050, .014, C), hoop("c", H+.085, .046, .013, C)], at=[X*1.052, 0, 0], mirror="x")]
    fish, tops = [], []
    for i in range(5):
        x = -.66+.33*i; Ln = .60+.03*((i*2) % 3); yc = H-.14-Ln*.61
        fish.append(grp(f"fish{i}", [grp("f", [fishbody("fish", Ln, .19, .085, "#b9c2c6", "#56707a")], at=[0, yc, 0])], at=[x, 0, 0], rotate=[0, (-14, 9, 0, -8, 12)[i], 0]))
        top = yc+Ln*.5*1.14
        ropes.append(cord(f"tie{i}", [(x, top-.03, 0), (x, H-.02, .0)], .0135, C))
        ropes.append(spl(f"loop{i}", [(x, H+.028+.047*math.cos(t), .047*math.sin(t), .0125) for t in np.linspace(0, 2*math.pi, 13)], C))
        ropes.append(ball(f"knot{i}", [x, top-.028, 0], [.06, .045, .075], C))
    about = ("Mass: two crossed pairs of peeled poles carrying a ridge pole, lashed at the crossings. Added: five whole fish hung by the tail on cord loops, "
             "each a lens-shaped body with a dark back, forked tail, gill line and eye.")
    return about, tags("rack", ["fish rack", "fish drying rack", "smoking rack", "hanging fish", "salmon rack"], "ground",
                       {"Wood": M("log"), "Rope": M("rope"), "Fish": M("fish_flesh")}, setting=["camp"]), \
        [L("Wood", wood, .75), L("Rope", ropes, .9), L("Fish", fish, .4)]


def rack_fish_grill():
    W, WD, C = "#b98c60", "#8a6540", "#c9a86f"
    X, Z, H = .72, .40, .50
    wood = [grp("post", [cyl("p", [0, .33, 0], .050, .66, W, round=.2), hoop("cut", .59, .056, .0095, WD, mode="sub")], at=[X, 0, Z], mirror="xz"),
            seg("rail_f", (-X-.17, H, Z+.035), (X+.17, H, Z+.035), .036, WD), seg("rail_b", (-X-.17, H, -Z-.035), (X+.17, H, -Z-.035), .036, WD),
            seg("end_r", (X-.01, H-.066, -Z-.16), (X-.01, H-.066, Z+.16), .033, W), seg("end_l", (-X+.01, H-.066, -Z-.16), (-X+.01, H-.066, Z+.16), .033, W),
            *[seg(f"stick{i}", (x-.02, H+.058, -Z-.15), (x+.02, H+.058, Z+.15), .025, W) for i, x in enumerate(np.linspace(-.585, .585, 8))]]
    ropes = [grp("lashing", [lash("l", [0, H-.025, 0], .060, .085, C)], at=[X, 0, Z], mirror="xz")]
    fish = [grp(f"fish{i}", [grp("flat", [fishbody("f", .68, .235, .070, "#d9784a", None, ribs="#f0b489"),
                                           grp("rim", [almond("o", [0, 0, 0], .1175, .34, .064, "#cfd4d6", grow=.014), almond("i", [0, 0, 0], .1175, .34, .2, "#cfd4d6", grow=-.006, mode="sub")])],
                                  rotate=[-90, 0, 0])], at=[x, H+.112, (.03, -.02, .025, -.03)[i]], rotate=[0, (5, -4, 3, -6)[i], 0]) for i, x in enumerate((-.44, -.147, .147, .44))]
    about = ("Mass: a low platform: four forked-off posts, two long rails and two end poles lashed to them, eight thin grill sticks laid across. "
             "Added: four split salmon lying open on the sticks, pink flesh with spine and rib cuts, silver skin edge.")
    return about, tags("rack", ["drying platform", "fish grill", "fish drying rack", "smoking rack", "salmon grill"], "ground",
                       {"Wood": M("log"), "Rope": M("rope"), "Fish": M("fish_flesh")}, setting=["camp"]), \
        [L("Wood", wood, .75), L("Rope", ropes, .9), L("Fish", fish, .45)]


def rope_cedar():
    C1, C2 = "#c48d52", "#a86f3a"
    turns = [(.178, .019, .000, .000), (.150, .021, .012, -.008), (.192, .052, -.008, .006), (.162, .055, .006, .010), (.180, .086, .004, -.010), (.148, .090, -.012, .004), (.170, .118, .008, .006)]
    pts = []
    m = 16
    for i, (R, y, cx, cz) in enumerate(turns):
        Rn, yn, cxn, czn = turns[min(i+1, len(turns)-1)]
        for j in range(m):
            t = j/m; a = 2*math.pi*t; k = max(0, (t-.6)/.4)
            r = R+(Rn-R)*k
            pts.append((cx+(cxn-cx)*k+r*math.cos(a), y+(yn-y)*k, cz+(czn-cz)*k+r*math.sin(a)))
    pts += [(.20, .112, .045), (.215, .075, .105), (.205, .030, .165), (.215, .019, .215), (.255, .019, .245)]
    pts = [pts[0]]+pts
    p = path(pts[1:], .011)
    out, strands = [], [[], []]
    s = 0
    for i, q in enumerate(p):
        d = p[min(i+1, len(p)-1)]-p[max(i-1, 0)]; d /= np.linalg.norm(d)
        u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
        if i: s += np.linalg.norm(q-p[i-1])
        a = 2*math.pi*s/.100
        for j in (0, 1): strands[j].append((*(q+(u*math.cos(a+j*math.pi)+v*math.sin(a+j*math.pi))*.0080), .0118))
    for j, col in enumerate((C1, C2)):
        for k, a in enumerate(range(0, len(strands[j])-1, 36)):
            out.append(spl(f"strand{j}_{k}", strands[j][a:a+37], col))
    e = np.array(pts[-1]); d = e-np.array(pts[-2]); d /= np.linalg.norm(d)
    out.append(seg("whip", e-d*.012, e+d*.022, .023, "#8a5a30"))
    for i, a in enumerate((-.55, -.18, .2, .55)):
        dd = np.array([d[0]*math.cos(a)-d[2]*math.sin(a), 0, d[0]*math.sin(a)+d[2]*math.cos(a)])
        tip = e+d*.015+dd*.068; tip[1] = .0105
        out.append(spl(f"fray{i}", [(*(e+d*.012), .0125), (*tip, .0105)], C1 if i % 2 else C2))
    about = "Mass: one two-strand laid cedar-bark rope wound in a loose coil of seven turns, stacked unevenly. Added: its free end trailing to the floor, whipped and frayed."
    return about, tags("rope", ["rope coil", "cedar rope", "coil of rope", "cordage"], "ground", {"Rope": M("rope")}, setting=["camp"]), [L("Rope", out, .95)]


def rim_twist(n, y, R, r, c, c2, turns):
    out = []
    for k, col in enumerate((c, c2)):
        pts = []
        for i in range(turns*6+1):
            t = i/(turns*6); a = 2*math.pi*t; b = 2*math.pi*turns*t/2+k*math.pi
            rr = R+r*.55*math.cos(b)
            pts.append((rr*math.cos(a), y+r*.55*math.sin(b), rr*math.sin(a), r*.78))
        for m, a in enumerate(range(0, len(pts)-1, 40)):
            out.append(spl(f"{n}{k}_{m}", pts[a:a+41], col))
    return out


def basket_patterned():
    C, C2, D_, IN = "#dcae6a", "#c4944a", "#6a3c1c", "#9a7040"
    H = .300
    P = [[.122, 0], [.134, .012], [.144, .05], [.156, .12], [.167, .20], [.177, .27], [.181, H]]
    body = [lathe("wall", [0, 0, 0], P, C)]
    cav = lathe("cav", [0, 0, 0], [[0, .028], [.118, .030]]+[[interp(P, y)-.020, y] for y in (.06, .14, .22, H)]+[[.162, H+.05]], IN, mode="sub")
    grooves = grp("weft", [hoop(f"g{i}", y, interp(P, y)+.0055, .0092, "#94682f") for i, y in enumerate((.034, .251, .276))], mode="sub")
    skin = [lathe("skin", [0, 0, 0], off(P, .0035), D_)]
    pat = []
    for y0, y1 in ((.047, .060), (.214, .227)):
        pat.append(cyl(f"band{int(y0*1000)}", [0, (y0+y1)/2, 0], .3, y1-y0, D_))
    mid, hh = .137, .066
    for k in range(6):
        u = .0155
        dia = [grp("outer", [box("o", [0, mid, .17], [hh*1.414, hh*1.414, .16], D_, rotate=[0, 0, 45]), box("i", [0, mid, .17], [(hh-u)*1.414, (hh-u)*1.414, .3], D_, rotate=[0, 0, 45], mode="sub")]),
               grp("inner", [box("o", [0, mid, .17], [.034*1.414, .034*1.414, .16], D_, rotate=[0, 0, 45]), box("i", [0, mid, .17], [.015*1.414, .015*1.414, .3], D_, rotate=[0, 0, 45], mode="sub")]),
               box("between", [.0, mid, .17], [.018, .018, .16], D_, rotate=[0, 0, 45])]
        pat.append(turned(f"dia{k}", 60*k, dia[:2]))
        pat.append(turned(f"dot{k}", 60*k+30, dia[2:]+[box("top", [0, mid+.052, .17], [.022, .022, .16], D_, rotate=[0, 0, 45]), box("low", [0, mid-.052, .17], [.022, .022, .16], D_, rotate=[0, 0, 45])]))
    pattern = grp("pattern", [grp("marks", pat), grp("clip", skin, mode="intersect")])
    ticks = grp("ticks", [box("t", [0, 0, 0], [.012, .016, .022], D_)], at=[0, .2425, 0], repeat=rad(40, interp(P, .2425)-.007))
    inside = grp("inner_bands", [hoop(f"i{i}", y, interp(P, y)-.020, .0075, "#6b451f") for i, y in enumerate((.215, .255))])
    rim = rim_twist("rim", H+.004, .175, .0125, "#e2b876", C2, 40)
    about = ("Mass: a tall twined basket flaring gently to the mouth, hollow, with a two-strand twisted rim. Pattern: six concentric stepped-style diamonds in dark root between two bands, "
             "small diamonds between them, a ticked band under the rim. Cut: weft rows.")
    return about, tags("basket", ["patterned basket", "twined basket", "woven basket", "spruce root basket", "storage basket"], "ground", {"Root": M("spruce_root", hollow=True)}, setting=["home"]), \
        [L("Root", body+[grooves, pattern, ticks, cav, inside]+rim, .8)]


def basket_square():
    A, B, D_, IN = "#d8975a", "#bb7a40", "#7a4a25", "#9c6434"
    W, H = .300, .310
    cols, rows = 5, 7
    cw, rh = W/cols, (H-.04)/rows
    def tiles(nm, parity, c, sx, sy, t):
        out = []
        for oi, oj in ((0, parity), (1, 1-parity)):
            nx = (cols-oi+1)//2; ny = (rows-oj+1)//2
            x0 = -W/2+cw*(oi+.5); y0 = .008+rh*(oj+.5)
            out.append(box(f"{nm}{oi}", [x0+(nx-1)*cw, y0+(ny-1)*rh, W/2-.004], [cw*sx, rh*sy, t], c, round=.35, repeat=lin(nx, ny, 1, 2*cw, 2*rh, 0)))
        return out
    face = tiles("weft", 0, A, 1.16, .90, .018)+tiles("warp", 1, B, .86, 1.2, .014)
    core = [box("core", [0, (H-.02)/2, 0], [W-.006, H-.02, W-.006], D_, round=.06)]
    faces = [grp(f"face{k}", face, rotate=[0, 90*k, 0]) for k in range(4)]
    posts = grp("corner", [box("p", [W/2-.006, (H-.02)/2, W/2-.006], [.022, H-.022, .022], B, round=.6)], mirror="xz")
    cav = box("cav", [0, H/2+.03, 0], [W-.046, H, W-.046], IN, mode="sub", round=.05)
    inner = [grp(f"in{k}", [box("slat", [-.095+.063*3/2, .15, -(W/2-.024)], [.050, .28, .008], B, round=.3, repeat=lin(2, 1, 1, .126, 0, 0)),
                            box("row", [0, .145, -(W/2-.022)], [W-.05, .040, .008], A, round=.3, repeat=lin(1, 4, 1, 0, .070, 0))], rotate=[0, 90*k, 0]) for k in range(4)]
    a, y = W/2+.002, H-.010
    rim = [grp("rim_bar", [seg("bar", (-a, y, a), (a, y, a), .0165, "#d0904e"), *[cyl(f"wrap{i}", [x, y, a], .0190, .013, "#a8682f", axis="x", round=.5) for i, x in enumerate(np.linspace(-.12, .12, 7))]], rotate=[0, 90*k, 0]) for k in range(4)]
    about = ("Mass: an upright square basket woven of wide flat cedar splints in an over-and-under checker, the raised tiles of weft and warp alternating cell by cell. "
             "Added: corner splints, a square rim bar with spaced wrappings. Hollow, splints inside.")
    return about, tags("basket", ["square basket", "splint basket", "cedar bark basket", "woven basket", "storage basket"], "ground", {"Cedar": M("cedar", hollow=True)}, setting=["home"]), \
        [L("Cedar", core+faces+[posts, cav]+inner+rim, .75)]


def hoop_x(n, x, y, z, R, r, c):
    return spl(n, [(x+.008*math.sin(t/2), y+R*math.cos(t), z+R*math.sin(t), r) for t in np.linspace(0, 2*math.pi, 11)], c)


def basket_grass():
    A, B, D_, IN = "#e0b670", "#cda055", "#a57c3c", "#a8843c"
    H = .264
    P = [[.104, 0], [.135, .016], [.166, .058], [.180, .105], [.175, .160], [.160, .208], [.150, .240], [.150, H]]
    n = 12; h = H/n
    rows = []
    for i in range(n):
        y = h*i; R = [interp(P, y+h*f) for f in (0, .5, 1)]
        col = A if i % 2 else B
        prof = [[round(R[0]-.010, 4), round(y, 4)], [round(R[0]-.001, 4), round(y+h*.14, 4)], [round(R[1]+.003, 4), round(y+h*.5, 4)], [round(R[2]-.001, 4), round(y+h*.86, 4)], [round(R[2]-.010, 4), round(y+h+.001, 4)]]
        rows.append(grp(f"row{i}", [lathe("r", [0, 0, 0], prof, col),
                                    grp("stakes", [box("s", [0, y+h/2, 0], [.0075, h*.92, .016], D_)], rotate=[0, (i % 2)*4.5, 0], mode="sub", repeat=None) if False else
                                    box("stake", [0, y+h/2, 0], [.0090, h*.98, .014], D_, mode="sub", repeat=rad(34, R[1]+.003))]))
        if i % 2: rows[-1] = grp(f"turn{i}", [rows[-1]], rotate=[0, 4.5, 0])
    core = [lathe("core", [0, 0, 0], off(P, -.009), D_)]
    cav = lathe("cav", [0, 0, 0], [[0, .026], [.095, .028], [.148, .062], [.160, .105], [.155, .160], [.140, .208], [.131, .240], [.131, H+.06]], IN, mode="sub")
    inner = grp("inner_rows", [hoop(f"i{i}", y, interp(P, y)-.022, .0070, "#a98440") for i, y in enumerate((.165, .192, .218, .243))])
    rim = rim_twist("rim", H+.008, .147, .0145, "#e6c080", "#c49a52", 34)
    about = ("Mass: a squat round-bellied basket drawn in at the neck, hollow. Built of twelve rounded weft rows with upright warp cuts staggered row by row, "
             "like brickwork, under a thick two-strand twisted rim.")
    return about, tags("basket", ["grass basket", "round basket", "woven basket", "berry basket", "storage basket"], "ground", {"Grass": M("grass", hollow=True)}, setting=["home"]), \
        [L("Grass", core+rows+[cav, inner]+rim, .85)]


def disc(n, x, y, r, c, z=0, d=.4): return cyl(n, [x, y, z], r, d, c, axis="z")
def flower(n, x, y, r, petal, centre, k=6, a0=90):
    return grp(n, [disc(f"p{i}", x+r*.62*math.cos(math.radians(a0+360*i/k)), y+r*.62*math.sin(math.radians(a0+360*i/k)), r*.42, petal) for i in range(k)]+[disc("c", x, y, r*.33, centre)])
def leaf(n, x, y, ln, w, ang, c, depth=.4):
    return almond(n, [x, y, 0], w/2, ln/2, depth, c, rotate=[0, 0, ang])


def bag_beaded_fringed():
    HIDE, HD, TH = "#c99546", "#a5742f", "#b07c36"
    skin = [box("sack", [0, .238, 0], [.245, .230, .085], HIDE, round=.55),
            ball("belly", [0, .188, 0], [.262, .200, .100], HIDE, blend=.035),
            box("throat", [0, .352, 0], [.215, .070, .052], HIDE, round=.35, blend=.02)]
    folds = [grp("gather", [ball("p", [0, .383, 0], [.046, .042, .048], HIDE)], at=[0, 0, 0], repeat=lin(5, 1, 1, .045, 0, 0)),
             box("fold", [0, .372, .034], [.009, .090, .022], HD, mode="sub", repeat=lin(4, 1, 1, .045, 0, 0)),
             box("fold_b", [0, .372, -.034], [.009, .090, .022], HD, mode="sub", repeat=lin(4, 1, 1, .045, 0, 0))]
    seam_ = [hoop("tie_band", .352, .0, .001, TH)][:0]
    tie = [box("casing", [0, .345, 0], [.228, .020, .066], HD, round=.8)]
    fr = []
    for i in range(17):
        t = -1+2*i/16; x = .122*t
        ytop = .162-.070*math.sqrt(max(0, 1-(t*.93)**2))
        x1 = x*1.22; y1 = .006+.050*t*t
        fr.append(seg(f"f{i}", (x, ytop+.020, .026), (x1, y1, .028), .0068, TH if i % 2 else HIDE, round=.2))
        fr.append(seg(f"b{i}", (x, ytop+.020, -.026), (x1, y1, -.028), .0068, HD, round=.2))
    fr += [seg(f"side{s}{i}", (s*.112, .25-.05*i, 0), (s*(.168+.004*i), .17-.05*i, 0), .0068, TH) for s in (1, -1) for i in range(3)]
    fr.append(spl("welt", [(.125*math.sin(t), .162-.070*math.cos(t)+.004, 0, .011) for t in np.linspace(-1.5, 1.5, 13)], HD))
    strings = [grp("drawstring", [cord("c", [(.100, .347, 0), (.150, .335, .012), (.166, .285, .014), (.168, .235, .012)], .0075, HD), ball("knot", [.168, .235, .012], [.026, .03, .026], TH),
                                  seg("t0", (.168, .232, .012), (.156, .190, .012), .0068, TH), seg("t1", (.168, .232, .012), (.172, .186, .012), .0068, TH), seg("t2", (.168, .232, .012), (.186, .194, .012), .0068, TH)], mirror="x")]
    RD, BL, GR, W_ = "#a92f2a", "#8fa8d8", "#2f7a50", "#e8e0cc"
    def layer(n, shapes, c, rise): return paint(n, skin, shapes, c, rise)
    stems = [cord("s1", [(.0, .165, .06), (.045, .150, .06), (.070, .185, .06), (.070, .262, .06)], .0058, GR, mirror="x")]
    leaves = [grp("lv", [leaf("a", .048, .212, .052, .022, -55, GR), leaf("b", .092, .215, .050, .022, 40, GR), leaf("c", .050, .143, .048, .022, 70, GR), leaf("d", .083, .160, .042, .019, 130, GR)], mirror="x")]
    beads = [layer("stems", stems+leaves, GR, .0035),
             layer("red", [flower("red", 0, .182, .048, RD, RD, 6)], RD, .006),
             layer("blue", [grp("b", [flower("blue", .072, .272, .032, BL, BL, 7)], mirror="x")], BL, .006),
             layer("white", [flower("w", 0, .182, .020, W_, W_, 6, 60), grp("c", [disc("d", .072, .272, .009, W_)], mirror="x")], W_, .0095)]
    about = ("Mass: a soft pouch, round-bottomed and gathered into pleats above a drawstring casing. Added: two rows of cut-hide fringe round the foot and sides, side drawstrings with tassels. "
             "Beadwork: a red flower, two blue ones, green stems and leaves in raised patches.")
    return about, tags("bag", ["beaded bag", "fringed bag", "pouch", "medicine bag", "purse"], "surface", {"Leather": M("leather", hollow=True), "Beads": M("glass")}), \
        [L("Leather", skin+folds+tie+fr+strings, .85), L("Beads", beads, .35)]


# ================================================================ PART 2
def moccasins():
    HIDE, HD, TH, ST = "#bd813a", "#8f5c25", "#d09a52", "#ece3cf"
    RD, TQ, DK = "#a82f2b", "#3f8fa0", "#33261f"
    def upper(c, d=0):
        return [ball("sole", [0, .050, .02], [.224+2*d, .120+2*d, .480+2*d], c),
                ball("vamp", [0, .075, .115], [.212+2*d, .135+2*d, .290+2*d], c, blend=.03),
                ball("heel", [0, .085, -.110], [.205+2*d, .165+2*d, .230+2*d], c, blend=.03),
                box("trim_floor", [0, -.090, 0], [.6, .2, .8], c, mode="sub")]
    def shoe():
        body = upper(HIDE)
        collar = [cyl("ankle", [0, .150, -.095], .102, .120, HIDE, round=.15),
                  cyl("cuff", [0, .213, -.095], .110, .036, TH, round=.6),
                  cyl("mouth", [0, .200, -.095], .082, .19, "#5f3c18", mode="sub", round=.1),
                  box("front_slit", [0, .225, .010], [.050, .110, .060], HD, mode="sub", round=.3),
                  box("sole_seam", [0, .030, 0], [.5, .007, .7], HD, mode="seam", blend=.006)]
        tongue = [box("tongue", [0, .165, .020], [.085, .020, .115], TH, round=.7, rotate=[28, 0, 0])]
        # puckered seam round the toe
        U = [(.066*math.sin(t), .115+.115*math.cos(t)) for t in np.linspace(-1.55, 1.55, 21)]
        U = [(-.066, -.000)]+U+[(.066, -.000)]
        F = Field(upper(HIDE))
        def top(x, z): p, nn = F.hit(np.array([x, .5, z]), np.array([0, -1., 0])); return p
        pk = [spl("welt", [(*(top(x, z)+[0, .000, 0]), .0095) for x, z in U], TH)]
        stitches = [seg(f"st{i}", top(x*.80, .115+(z-.115)*.87)+[0, .001, 0], top(x*1.20, .115+(z-.115)*1.10)+[0, .001, 0], .0055, ST) for i, (x, z) in enumerate(U[1:-1:2])]
        def onv(n, shapes, c, d): return grp(n, [grp("m", shapes), grp("skin", upper(c, d), mode="intersect")])
        def dot(n, x, z, r, c): return cyl(n, [x, .2, z], r, .24, c)
        petals = [dot(f"p{i}", .034*math.cos(math.radians(60*i+90)), .145+.040*math.sin(math.radians(60*i+90)), .022, RD) for i in range(6)]
        flow = [onv("red", petals, RD, .0050), onv("white", [dot("c", 0, .145, .022, ST)], ST, .0080), onv("eye", [dot("e", 0, .145, .011, TQ)], RD, .0105),
                onv("leaves", [dot("l1", 0, .212, .017, TQ), dot("l2", .034, .098, .015, TQ), dot("l3", -.034, .098, .015, TQ)], TQ, .0055)]
        band = [grp("band", [cyl("o", [0, .160, -.095], .108, .052, DK), cyl("i", [0, .160, -.095], .096, .2, DK, mode="sub"), box("front", [0, .16, .03], [.11, .2, .14], DK, mode="sub")])]
        marks = [grp("mk", [box("m", [0, 0, 0], [.028, .028, .016], RD, rotate=[0, 0, 45])], at=[0, .160, -.095], repeat=rad(13, .1065)),
                 grp("mk2", [box("m", [0, 0, 0], [.012, .042, .015], ST)], at=[0, .160, -.095], rotate=[0, 13.8, 0], repeat=rad(13, .1065))]
        marks[1] = grp("mk2t", [grp("mk2", [box("m", [0, 0, 0], [.012, .042, .015], ST)], repeat=rad(13, .1065))], at=[0, .160, -.095], rotate=[0, 13.8, 0])
        bow = [cord("lace_l", [(0, .185, .020), (-.050, .215, .040), (-.082, .192, .062), (-.040, .172, .050), (0, .187, .028)], .0090, HD),
               cord("lace_r", [(0, .185, .020), (.050, .215, .040), (.082, .192, .062), (.040, .172, .050), (0, .187, .028)], .0090, HD),
               cord("end_l", [(0, .185, .028), (-.040, .170, .060), (-.072, .148, .070)], .0090, HD), cord("end_r", [(0, .185, .028), (.040, .166, .062), (.070, .140, .074)], .0090, HD),
               ball("knot", [0, .186, .030], [.032, .028, .032], HD)]
        return body+collar+tongue+pk+bow, flow[:]+stitches, band+marks
    leather, beadw, band = shoe()
    pl = lambda kids, nm: [grp(nm+"r", kids, at=[.108, 0, .035], rotate=[0, 9, 0]), grp(nm+"l", kids, at=[-.108, 0, -.035], rotate=[0, -5, 0])]
    about = ("Mass: a pair of soft ankle moccasins: flat rounded sole, puckered vamp and heel, a raised hollow ankle with a rolled cuff and tongue. Added: welt and sinew stitches round the toe, "
             "tied lace, a beaded flower on each vamp and a dark beaded ankle band. Cut: sole seam, ankle opening.")
    return about, tags("moccasins", ["moccasin", "shoes", "slippers", "beaded shoes", "footwear"], "ground", {"Leather": M("leather", hollow=True), "Beads": M("glass")}, scale=2), \
        [L("Leather", pl(leather, "shoe"), .85), L("Beads", pl(beadw, "beads")+pl(band, "band"), .4)]


def mittens_fur():
    HIDE, HD, FUR, FUR2 = "#c48c48", "#8d5c28", "#eee3ca", "#e0d1b0"
    RD, GR, W_ = "#a62f2d", "#2f8c64", "#f0e9d6"
    def one(k):
        def hand(c, d=0):
            return [ball("palm", [0, .098, 0], [.140+2*d, .196+2*d, .066+2*d], c),
                    box("wrist", [0, .168, 0], [.112+2*d, .120+2*d, .056+2*d], c, round=.6, blend=.03),
                    spl("thumb", [(k*.038, .160, 0, .030+d), (k*.078, .134, 0, .024+d), (k*.090, .098, 0, .022+d)], c, blend=.012)]
        leather = hand(HIDE)+[cord("crease", [(k*.024, .170, .032), (k*.052, .134, .032), (k*.064, .098, .030)], .0062, HD, mode="sub", mirror="z")]
        tufts = []
        rng = np.random.default_rng(3)
        for i in range(22):
            a = 2*math.pi*i/22
            for j, y in enumerate((.220, .264)):
                tufts.append(ball(f"t{i}_{j}", [.064*math.copysign(abs(math.cos(a))**.7, math.cos(a)), y+rng.uniform(-.006, .006), .034*math.copysign(abs(math.sin(a))**.7, math.sin(a))],
                                  [.034]*3, FUR if (i+j) % 2 else FUR2, blend=.005))
        fur = [box("cuff", [0, .242, 0], [.154, .082, .090], FUR, round=.65)]+tufts+[box("open", [0, .305, 0], [.096, .075, .042], "#8a7a5c", mode="sub", round=.6)]
        def on(n, shapes, c, rise): return paint(n, hand(HIDE), shapes, c, rise)
        fx, fy = -k*.004, .140
        beads = [on("stem", [cord("s", [(fx, .140, .04), (k*.006, .100, .04), (-k*.004, .044, .04)], .0052, GR), leaf("l1", -k*.028, .076, .050, .023, k*55, GR),
                             leaf("l2", k*.028, .064, .048, .022, -k*50, GR), leaf("l3", -k*.020, .040, .040, .018, k*40, GR)], GR, .0035),
                 on("outline", [flower("o", fx, fy, .050, W_, W_, 6)], W_, .0045),
                 on("petals", [flower("r", fx, fy, .043, RD, RD, 6)], RD, .0070),
                 on("centre", [disc("c", fx, fy, .011, W_)], W_, .0095)]
        return leather, fur, beads
    left, right = one(1), one(-1)
    out = [[grp(nm+"_left", left[i], at=[-.083, 0, 0], rotate=[0, 0, 5]), grp(nm+"_right", right[i], at=[.083, 0, .008], rotate=[0, 0, -5])] for i, nm in enumerate(("hide", "fur", "bead"))]
    about = ("Mass: a pair of hide mittens, thumbs towards each other: a padded palm blending into wrist and thumb. Added: deep tufted fur cuffs, open at the top, and on each back a beaded flower "
             "with green leaves. Cut: thumb crease.")
    return about, tags("mittens", ["gloves", "fur mittens", "beaded mittens", "winter mitts"], "surface", {"Leather": M("leather", hollow=True), "Fur": M("fur"), "Beads": M("glass")}), \
        [L("Leather", out[0], .85), L("Fur", out[1], .95), L("Beads", out[2], .35)]


def bag_quilled():
    HIDE, HD, TH, Q, QB = "#b77c3c", "#8a5626", "#99652f", "#eee6d0", "#7c3526"
    TQ, RD = "#4a9aa0", "#b5402f"
    skin = [box("sack", [0, .180, 0], [.260, .260, .064], HIDE, round=.3),
            ball("bottom", [0, .085, 0], [.260, .170, .076], HIDE, blend=.02),
            ball("belly", [0, .130, 0], [.250, .250, .092], HIDE, blend=.035),
            box("floor", [0, -.1, 0], [.6, .2, .4], HIDE, mode="sub")]
    U = [(-.136, .330), (-.134, .285), (-.112, .240), (-.070, .212), (0, .198), (.070, .212), (.112, .240), (.134, .285), (.136, .330)]
    flap = [grp("flap", [grp("shape", [box("top", [0, .305, 0], [.272, .060, .112], HD, round=.1), cvx("low", [(-.136, .292), (-.110, .238), (-.060, .206), (.060, .206), (.110, .238), (.136, .292)], .112, HD)]),
                         box("skin", [0, .262, .0], [.290, .190, .092], HD, mode="intersect", round=.6)]),
            cyl("fold", [0, .325, 0], .024, .266, HD, axis="x", round=.4)]
    P = path([(x, y, .047) for x, y in U], .0165)
    beads = [ball(f"b{i}", [p[0], p[1]+.004, .041], [.019, .019, .022], TQ if i % 3 else RD) for i, p in enumerate(P[1:-1])]
    quills = []
    F = Field(skin)
    front = lambda x, y: (x, y, float(F.hit(np.array([x, y, .5]), np.array([0, 0, -1.]))[0][2])+.004)
    for i in range(17):
        x = -.104+.013*i; y = .108+abs(x)*.46
        quills.append(seg(f"q{i}", front(x, y-.030), front(x, y+.030), .0064, Q, round=.6))
    rows = []
    for dy, c in ((-.040, QB), (.040, QB)):
        rows.append(paint(f"line{int(dy*100)}", skin, [cord("l", [(0, .110+dy, .05), (.108, .160+dy, .05)], .0070, c, mirror="x")], c, .006))
    backing = paint("backing", skin, [cord("l", [(0, .110, .05), (.104, .158, .05)], .026, "#6a3a1c", mirror="x")], "#6a3a1c", .002)
    strap = [cord("strap", [(-.122, .292, 0), (-.165, .300, 0), (-.182, .220, 0), (-.176, .100, 0), (-.150, .070, 0), (-.140, .115, 0), (-.150, .215, 0), (-.142, .270, 0), (-.122, .285, 0)], .0062, TH),
             cord("strap_r", [(.122, .292, 0), (.168, .290, 0), (.180, .200, 0), (.158, .090, 0), (.158, .040, 0)], .0062, TH), ball("knot", [.158, .044, 0], [.028, .030, .028], TH),
             cord("end1", [(.158, .045, 0), (.125, .008, 0)], .0075, TH), cord("end2", [(.158, .045, 0), (.185, .008, 0)], .0075, TH)]
    tie = [ball("toggle", [0, .218, .060], [.034, .030, .024], TH), cord("loop_l", [(0, .218, .060), (-.028, .260, .060), (-.008, .268, .058), (0, .222, .062)], .0070, TH),
           cord("loop_r", [(0, .218, .060), (.028, .260, .060), (.008, .268, .058), (0, .222, .062)], .0070, TH),
           cord("tail_l", [(0, .216, .060), (-.008, .160, .062), (-.018, .085, .056)], .0070, TH), cord("tail_r", [(0, .216, .060), (.010, .165, .062), (.012, .100, .056)], .0070, TH)]
    stitch = grp("edge_stitch", [box("s", [.122, .150, 0], [.014, .009, .12], HD, mode="sub", repeat=lin(1, 8, 1, 0, .028, 0))], mode="sub", mirror="x")
    stitch = box("st", [.126, .135, 0], [.018, .008, .14], "#6f4019", mode="sub", mirror="x", repeat=lin(1, 7, 1, 0, .027, 0))
    about = ("Mass: a flat soft hide bag with a U-shaped fold-over flap. Added: a chevron band of seventeen white quills between two dyed lines, a beaded flap edge, a thong tie, "
             "cord loops at the sides. Cut: side stitches.")
    return about, tags("bag", ["quilled bag", "satchel", "pouch", "hide bag", "strike-a-light bag"], "surface",
                       {"Leather": M("leather", hollow=True), "Quill": M("quill"), "Beads": M("glass")}), \
        [L("Leather", skin+[stitch, backing]+rows+flap+strap+tie, .85), L("Quill", quills, .35), L("Beads", beads, .3)]


def awl_needle():
    BN, BN2, BD, ST = "#ded0ac", "#cdbb92", "#9a8360", "#a7adb3"
    bone = [lathe("haft", [0, 0, 0], [[.030, .030], [.036, .055], [.028, .095], [.024, .140], [.0235, .200], [.026, .232], [0, .238]], BN),
            ball("knuckle_a", [-.024, .034, 0], [.064, .068, .058], BN, blend=.014), ball("knuckle_b", [.022, .030, 0], [.056, .060, .052], BN, blend=.014),
            box("groove", [-.001, .000, 0], [.010, .060, .10], BD, mode="sub", round=.6, blend=.008),
            cord("grain_a", [(.012, .075, .030), (.008, .130, .0255), (.010, .190, .025)], .0062, BD, mode="sub", mirror="z")]
    metal = [lathe("collar", [0, 0, 0], [[0, .214], [.0285, .216], [.0285, .246], [0, .248]], "#777d83"),
             lathe("point", [0, 0, 0], [[.0165, .240], [.0155, .330], [.012, .400], [.0065, .475], [0, .520]], ST)]
    # the needle leans against the haft
    nd = [cvx("blade", [(0, 0), (.0075, .06), (.0135, .30), (.0150, .385), (-.0150, .385), (-.0135, .30), (-.0075, .06)], .018, BN2),
          cyl("round_end", [0, .385, 0], .0150, .018, BN2, axis="z"),
          box("eye", [0, .360, 0], [.010, .042, .10], BD, mode="sub", round=.9)]
    needle = [grp("needle", nd, at=[.102, .003, 0], rotate=[0, 0, 9.0])]
    bind = [cord("thong", [(.040, .220, 0), (.080, .155, 0)], .0085, "#7a5230")][:0]
    needle.append(box("rest", [.0, .0, -1], [.001, .001, .001], BN2))
    needle = needle[:1]+[seg("toe", (.040, .026, 0), (.102, .012, 0), .0075, BN2)]
    about = ("Mass: an awl with a knuckle-bone haft (two condyles and a turned shank), an iron collar and a long sharp spike; beside it a flat bone needle with a slot eye, resting against the knuckle. "
             "Cut: knuckle cleft, grain lines, needle eye.")
    needle = [grp("needle", nd, at=[.088, 0, 0], rotate=[0, 0, 4.0]), ball("stopper", [.066, .045, 0], [.048, .030, .018], BN2)]
    return about, tags("awl", ["bone needle", "awl and needle", "sewing tools", "leather punch", "needle"], "held", {"Bone": M("bone"), "Metal": M("iron")}, scale=2), \
        [L("Bone", bone+needle, .5), L("Metal", metal, .35, .8)]


def rrect(n, x, y, w, h, rc, t, c, **k):
    return grp(n, [box("x", [0, 0, 0], [w-2*rc, h, t], c), box("y", [0, 0, 0], [w, h-2*rc, t-.0003], c),
                   grp("corners", [cyl("c", [w/2-rc, h/2-rc, 0], rc, t-.0006, c, axis="z")], mirror="x"), grp("corners_low", [cyl("c", [w/2-rc, -h/2+rc, 0], rc, t-.0009, c, axis="z")], mirror="x")], at=[x, y, 0], **k)


def panel_argillite():
    BASE, HI, HI2, G, E = "#555d66", "#737e89", "#8b96a1", "#2a2f35", "#3a4046"
    W, H, T = .420, .320, .040
    slab = [rrect("slab", 0, H/2, W, H, .060, T, BASE),
            grp("border", [rrect("o", 0, 0, W-.036, H-.032, .048, .012, G), rrect("i", 0, 0, W-.056, H-.052, .038, .1, G, mode="sub")], at=[0, H/2, T/2], mode="sub")]
    z = T/2
    u = .0035
    r = []
    # brow and head
    r += [grp("brows", [spl("brow", [(.012, .236, z, .0085), (.040, .270, z, .0140), (.105, .274, z, .0140), (.150, .245, z, .0105), (.158, .205, z, .0075)], HI2)], mirror="x")]
    r += [grp("eyes", [grp("socket", [ovoid("o", [0, 0, 0], .112, .076, HI, depth=.013), ovoid("i", [0, -.002, 0], .088, .054, HI, depth=.2, mode="sub")]),
                       almond("lid", [0, -.003, 0], .023, .040, .012, HI2, rotate=[0, 0, 90]), almond("in", [0, -.003, 0], .013, .027, .016, E, rotate=[0, 0, 90]),
                       cyl("pupil", [0, -.003, 0], .0100, .022, HI2, axis="z", round=.3)], at=[.083, .210, z], mirror="x")]
    r += [grp("nose", [cvx("bridge", [(-.012, .222), (.012, .222), (.030, .148), (0, .132), (-.030, .148)], .016, HI), cyl("nostril", [.020, .147, 0], .009, .024, E, axis="z", mirror="x")], at=[0, 0, z])]
    r += [grp("mouth", [grp("lips", [ovoid("o", [0, 0, 0], .190, .084, HI2, depth=.015), ovoid("i", [0, -.002, 0], .150, .050, HI2, depth=.2, mode="sub")]),
                        ovoid("tongue", [0, -.004, 0], .132, .036, HI, depth=.008), box("gap", [0, 0, 0], [.0065, .060, .05], G, mode="sub", repeat=lin(3, 1, 1, .034, 0, 0)),
                        box("bite", [0, -.004, 0], [.120, .0065, .05], G, mode="sub")], at=[0, .092, z])]
    r += [grp("cheek", [uform("u", 0, 0, .042, .082, u, c=HI), uform("v", 0, -.002, .017, .040, u, c=HI2, k=2.2)], at=[.141, .100, z], mirror="x")]
    r += [grp("ear", [uform("u", 0, 0, .040, .046, u, c=HI, ang=-90)], at=[.170, .163, z], mirror="x")]
    r += [grp("forehead", [uform("u", 0, .276, .040, .030, u, c=HI, ang=180)], at=[0, 0, z])]
    r += [grp("chin", [uform("u", .050, .040, .050, .022, u, c=HI)], at=[0, 0, z], mirror="x")]
    chips = [box(f"chip{i}", [x, y, z], [.05, .009, .016], E, mode="sub", rotate=[0, 0, a]) for i, (x, y, a) in enumerate(((-.21, .25, 60), (.21, .09, 75), (.12, .320, 20), (-.16, .0, -15)))]
    about = ("Mass: a thick slab of black argillite with rounded corners, a border groove and a few edge nicks. Relief in formline: heavy brows, ovoid eye sockets with almond eyes, "
             "a broad nose, a wide toothed mouth, U forms on cheeks, ears, forehead and chin.")
    return about, tags("plaque", ["carved plaque", "stone carving", "argillite carving", "relief panel", "wall art"], "surface", {"Stone": M("slate")}), \
        [L("Stone", slab+chips+r, .3)]


def rrect_groove(n, x, y, w, h, g, z, c):
    return grp(n, [box("o", [0, 0, 0], [w, h, .012], c, round=.18), box("i", [0, 0, 0], [w-2*g, h-2*g, .1], c, mode="sub", round=.18)], at=[x, y, z], mode="sub")


def pendant_argillite():
    BASE, HI, HI2, G = "#596169", "#7a8590", "#929da8", "#272c31"
    H, T = .268, .040
    z = T/2
    slab = [rrect("slab", 0, .098, .170, .196, .040, T, BASE),
            rrect("top", 0, .178, .150, .180, .058, T-.0012, BASE),
            cyl("hole", [0, .228, 0], .0165, .2, G, axis="z", mode="sub"),
            rring("hole_boss", [0, .228, z-.002], .028, .0185, .008, HI)]
    u = .003
    r = [grp("brows", [spl("brow", [(.006, .186, z, .0062), (.026, .202, z, .0095), (.052, .196, z, .0085), (.062, .178, z, .0062)], HI2)], mirror="x"),
         grp("eyes", [almond("lid", [0, 0, 0], .016, .029, .012, HI2, rotate=[0, 0, 90]), almond("in", [0, 0, 0], .009, .019, .017, G, rotate=[0, 0, 90]),
                      cyl("pupil", [0, 0, 0], .0068, .022, HI2, axis="z", round=.3)], at=[.035, .168, z], mirror="x"),
         grp("nose", [cvx("bridge", [(-.008, .185), (.008, .185), (.020, .126), (0, .118), (-.020, .126)], .017, HI)], at=[0, 0, z]),
         grp("mouth", [ovoid("o", [0, 0, 0], .104, .046, HI2, depth=.014), ovoid("i", [0, -.001, 0], .076, .022, G, depth=.2, mode="sub"), box("t", [0, -.001, 0], [.070, .0062, .012], HI)], at=[0, .092, z]),
         grp("hands", [uform("u", 0, 0, .046, .048, u, c=HI), uform("v", 0, -.002, .020, .022, u, c=HI2, k=2)], at=[.040, .040, z], mirror="x"),
         grp("mid", [uform("u", 0, .034, .022, .030, u, c=HI, ang=180)], at=[0, 0, z]),
         box("chin_line", [0, .066, z], [.135, .007, .012], G, mode="sub")]
    THC = "#a57a48"
    cords = [cord("loop", [(0, .228, -.028), (0, .212, 0), (0, .228, .028), (0, .250, .018), (0, .262, 0), (0, .250, -.018), (0, .228, -.028)], .0075, THC),
             ball("knot", [0, .268, 0], [.030, .028, .030], THC),
             cord("end_l", [(0, .268, 0), (-.018, .305, 0), (-.034, .345, 0)], .0072, THC), cord("end_r", [(0, .268, 0), (.016, .308, 0), (.030, .350, 0)], .0072, THC)]
    about = ("Mass: a small round-cornered argillite tablet with a pierced, rimmed hole. Relief: a calm human face (brows, almond eyes, long nose, open lips) over two hands as U forms. "
             "Added: a knotted thong through the hole.")
    return about, tags("pendant", ["necklace", "amulet", "argillite pendant", "carved charm"], "wall", {"Stone": M("slate"), "Rope": M("leather")}, scale=3), \
        [L("Stone", slab+r, .28), L("Rope", cords, .8)]


def harpoon_head():
    BN, BN2, BD, ST, C = "#f2e6c4", "#dcc595", "#a48a5e", "#d2ccbc", "#c4a474"
    bone = [cvx("shank", [(-.024, .075), (.024, .075), (.030, .150), (.021, .385), (-.021, .385), (-.030, .150)], .040, BN2),
            box("flat_f", [0, .23, .021], [.018, .24, .010], BD, mode="sub", round=.8)]
    def barb(n, sd, y, ln, w):
        return cvx(n, [(sd*.012, y+.040), (sd*.012, y+.112), (sd*.048, y+.068), (sd*w, y-ln)], .024, BN)
    bone += [barb("barb_a", -1, .160, .040, .100), barb("barb_b", 1, .215, .040, .094), barb("barb_c", -1, .285, .036, .088)]
    point = [cvx("blade", [(0, .545), (.040, .455), (.030, .405), (-.030, .405), (-.040, .455)], .022, ST),
             cvx("tang", [(-.022, .372), (.022, .372), (.030, .420), (-.030, .420)], .030, ST),
             *[cvx(f"wing{s}", [(s*.020, .452), (s*.082, .368), (s*.020, .410)], .018, ST) for s in (1, -1)],
             box("ridge", [0, .465, .0], [.0105, .120, .028], "#cfc9ba", round=.6),
             cyl("hole", [0, .430, 0], .0105, .2, "#5a564c", axis="z", mode="sub")]
    rope_ = [cyl("core", [0, .082, 0], .030, .080, "#86683f", round=.2)]
    rope_ += [grp("turns", [hoop("w", 0, .028, .0100, C)], at=[0, .082, 0], repeat=lin(1, 5, 1, 0, .0170, 0))]
    rope_ += [cord("tail_l", [(-.012, .050, 0), (-.034, .026, 0), (-.078, .008, 0)], .0085, C), cord("tail_r", [(.012, .050, 0), (.026, .022, 0), (.048, .008, 0)], .0085, C)]
    about = ("Mass: a flat bone shank carrying three down-swept barbs at staggered heights, with a pierced, ridged point and two rear spurs let into its head. "
             "Added: sinew whipping at the butt with two loose ends. Cut: a flat along the shank, the line hole.")
    return about, tags("harpoon", ["harpoon head", "barbed point", "fishing point", "spear tip", "bone harpoon"], "held", {"Bone": M("bone"), "Stone": M("slate"), "Rope": M("sinew")}, scale=2), \
        [L("Bone", bone, .55), L("Stone", point, .35), L("Rope", rope_, .9)]


def harpoon_toggle():
    AN, AND, W, ST, C = "#eadab2", "#a88c60", "#c08e52", "#c3c9ce", "#d2b07a"
    x0 = .055
    wood = [seg("shaft", (x0, .006, 0), (x0, .250, 0), .0165, W, round=.25)]
    iron = [cvx("tang", [(x0-.013, .225), (x0+.013, .225), (x0+.018, .300), (x0-.018, .300)], .018, ST),
            cvx("blade", [(x0-.020, .285), (x0+.022, .285), (x0+.042, .375), (x0+.010, .470), (x0-.038, .365)], .014, ST),
            cvx("barb", [(x0-.014, .300), (x0-.012, .340), (x0-.050, .272), (x0-.044, .270)], .014, ST),
            box("ridge", [x0+.002, .358, 0], [.007, .165, .020], "#c4cacf", round=.6)]
    x1 = -.072
    antler = [spl("beam", [(x1+.008, .016, 0, .030), (x1-.004, .080, 0, .0235), (x1-.004, .160, 0, .023), (x1+.014, .225, 0, .019), (x1+.050, .285, 0, .0125), (x1+.070, .345, 0, .0065)], AN),
              spl("tine", [(x1-.004, .160, 0, .0170), (x1-.030, .215, 0, .015), (x1-.042, .275, 0, .0065)], AN, blend=.008),
              cyl("burr", [x1+.008, .018, 0], .036, .026, AN, round=.45),
              grp("pearls", [ball("p", [0, 0, 0], [.014, .014, .014], AND)], at=[x1+.008, .030, 0], repeat=rad(11, .033)),
              cord("groove", [(x1-.002, .050, .024), (x1-.006, .110, .0225), (x1-.002, .175, .0215)], .0050, AND, mode="sub", mirror="z")]
    cordage = [cyl("core", [x0, .225, 0], .0185, .065, "#8a6c42", round=.2), grp("turns", [hoop("w", 0, .0185, .0078, C)], at=[x0, .225, 0], repeat=lin(1, 5, 1, 0, .0140, 0)),
               hoop("tie_antler", .150, .024, .0072, C, at=(x1-.004, 0)),
               cord("line", [(x1+.010, .150, .014), (-.028, .132, .016), (.008, .165, .018), (.030, .205, .018), (x0-.008, .222, .016)], .0068, C)]
    about = ("Two pieces joined by a line: a forked antler toggle with a burr butt, and a short foreshaft carrying a long leaf point with one rear barb. "
             "Added: whippings on shaft and antler, the slack thong between them. Cut: antler grooves.")
    return about, tags("harpoon", ["toggle harpoon", "harpoon and hook", "antler hook", "fishing spear", "sealing harpoon"], "held",
                       {"Antler": M("antler"), "Wood": M("lumber"), "Metal": M("iron"), "Rope": M("sinew")}), \
        [L("Antler", antler, .6), L("Wood", wood, .6), L("Metal", iron, .35, .8), L("Rope", cordage, .9)]


def knife_ulu():
    HS, HS2, BL, EDGE, G = "#8f8d7e", "#77766a", "#adb1b4", "#e2e5e7", "#4a4940"
    handle = [lathe("grip", [0, 0, 0], [[0, 0], [.036, .006], [.054, .026], [.058, .055], [.052, .095], [.045, .140], [.044, .175], [.050, .212], [0, .216]], HS),
              lathe("collar", [0, 0, 0], [[0, .208], [.056, .214], [.060, .240], [.055, .266], [0, .270]], HS2)]
    def fan(n, t, c, dr):
        return grp(n, [cyl("arc", [0, .320, 0], .180-dr, t, c, axis="z"),
                       cvx("clip", [(-.040+dr*.3, .250), (.040-dr*.3, .250), (.052, .380), (.165-dr, .470), (.165, .60), (-.165, .60), (-.165+dr, .470), (-.052, .380)][:2]+[(.175-dr, .470-dr*.4), (.175, .60), (-.175, .60), (-.175+dr, .470-dr*.4)], t+.05, c, mode="intersect")])
    def blade_(n, t, c, d):
        ox, oy, R = circ3((-.150, .448), (0, .512), (.150, .448))
        def clip(nm, pts): return cvx(nm, pts, t, c)
        body = grp("flare", [grp("poly", [clip("neck", [(-.040+d, .255), (.040-d, .255), (.050-d, .390), (-.050+d, .390)]),
                                          clip("wing", [(-.050+d, .380), (.050-d, .380), (.150-d*1.6, .448), (.140, .56), (-.140, .56), (-.150+d*1.6, .448)])]),
                             cyl("edge_arc", [ox, oy, 0], R-d, .2, c, axis="z", mode="intersect")])
        return grp(n, [body])
    blade = [blade_("edge", .010, EDGE, 0), blade_("flat", .022, BL, .017),
             grp("notches", [box("n", [0, 0, 0], [.006, .030, .1], HS2, mode="sub")], at=[0, 0, 0])]
    ox, oy, R = circ3((-.150, .448), (0, .512), (.150, .448))
    blade = blade[:2]
    about = ("Mass: a broad ground-slate blade flaring from a narrow tang to a wide curved edge, a thicker flat over a thin pale bevel; "
             "a heavy rounded stone-grey grip with a stepped collar.")
    return about, tags("knife", ["ulu", "broad knife", "fish knife", "skinning knife", "scraper"], "held", {"Stone": M("slate"), "Stone_grip": M("stone")}, scale=2), \
        [L("Stone", blade, .3), L("Stone_grip", handle, .7)]


def dish_grease():
    W, WI, WD = "#b06c3c", "#c8854c", "#6a381a"
    body = [ball("hull", [0, .092, 0], [.330, .220, .220], W),
            box("top_cut", [0, .218, 0], [.6, .2, .4], WI, mode="sub"),
            box("foot_cut", [0, -.089, 0], [.6, .2, .4], W, mode="sub")]
    lug = grp("handles", [grp("lug", [cvx("plate", [(-.050, -.052), (.040, -.066), (.040, .066), (-.050, .052)], .030, W)], at=[.190, .112, 0], rotate=[-90, 0, 0])], mirror="x")
    lug = grp("handles", [grp("lug", [box("plate", [0, 0, 0], [.092, .030, .104], W, round=.3), box("flare", [.034, 0, 0], [.028, .030, .134], W, round=.3)], at=[.185, .108, 0], rotate=[0, 0, 12])], mirror="x")
    hollow = [ball("hollow", [0, .126, 0], [.270, .180, .166], WI, mode="sub")]
    cuts = [box("notch", [.210, .132, 0], [.011, .016, .16], WD, mode="sub", mirror="x", rotate=None) if False else
            grp("notch", [box("n", [.208, .130, 0], [.010, .018, .16], WD)], mode="sub", mirror="x"),
            spl("line", [(.155*math.cos(a), .076, .104*math.sin(a), .0068) for a in np.linspace(0, 2*math.pi, 33)], WD, mode="sub")]
    about = ("Mass: a deep oval bowl carved from one block, flat footed and hollowed, with a flaring up-turned lug at each end. Cut: a groove round the belly and across each lug. Empty, with a socket for grease.")
    return about, tags("dish", ["grease dish", "wooden bowl", "two handled dish", "feast dish", "serving bowl"], "surface", {"Wood": M("cedar")},
                       sockets={"grease": {"for": "oil", "at": [0, .088, 0], "size": .22}}), \
        [L("Wood", body+[lug]+hollow+cuts, .3)]


TYPES = {"staff_bird": "african/props/ceremonial", "knife_throwing": "african/props/weapons", "spoon_carved": "maori/props/kitchen",
         "rack_fish_hanging": "first_nations/props/camp", "rack_fish_grill": "first_nations/props/camp", "rope_cedar": "first_nations/props/travel",
         "basket_patterned": "first_nations/props/containers", "basket_square": "first_nations/props/containers", "basket_grass": "first_nations/props/containers",
         "bag_beaded_fringed": "first_nations/props/clothing", "moccasins": "first_nations/props/clothing", "mittens_fur": "first_nations/props/clothing",
         "bag_quilled": "first_nations/props/clothing", "awl_needle": "first_nations/props/tools", "panel_argillite": "first_nations/props/decor",
         "pendant_argillite": "first_nations/props/jewellery", "harpoon_head": "first_nations/props/fishing", "harpoon_toggle": "first_nations/props/fishing",
         "knife_ulu": "first_nations/props/tools", "dish_grease": "first_nations/props/kitchen"}

def main(names):
    memo = ROOT / "_scratch/fn03/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in names:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))

if __name__ == "__main__":
    main(sys.argv[1:] or list(TYPES))
