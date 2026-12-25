"""REDO02: everyday redo, batch ev02: pizza, wrist watch, picnic table, bicycle, sailboat.
Usage: python tools/designs/redo02.py [type ...]   (writes candidates/c02.json and c03.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

DIRS = {"pizza": "food/props/food/pizza", "wrist_watch": "everyday/props/clothing/wrist_watch",
        "picnic_table": "everyday/props/garden/picnic_table", "bicycle": "vehicles/props/vehicles/bicycle",
        "sailboat": "vehicles/props/vehicles/sailboat"}
FUN = {}
def design(t, c):
    def f(fn): FUN.setdefault(t, {})[c] = fn; return fn
    return f
def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def spl(n, pts, c, **k): return {"name": n, "points": [P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def up(x, f):
    """The same shapes at f times the size."""
    if isinstance(x, list): return [up(q, f) for q in x]
    y = dict(x); m = lambda v: [round(q*f, 5) for q in v]
    for k in ("at", "from", "to"):
        if k in y: y[k] = m(y[k])
    if isinstance(y.get("size"), list): y["size"] = m(y["size"])
    for k in ("radius", "blend"):
        if k in y: y[k] = round(y[k]*f, 5)
    for k in ("points", "profile"):
        if k in y: y[k] = [m(p) for p in y[k]]
    if "repeat" in y:
        r = dict(y["repeat"])
        if "steps" in r: r["steps"] = m(r["steps"])
        if "radius" in r: r["radius"] = round(r["radius"]*f, 5)
        y["repeat"] = r
    if "children" in y: y["children"] = up(y["children"], f)
    return y
def fine(n, shapes, f=8, **k): return grp(n, up(shapes, f), size=1/f, **k)

def half(n, ang, off, c, at=(0, 0, 0), big=6, **k):
    """Half space in the y-z plane: keeps what lies on the far side of the line through `at` + off*n, towards direction ang (degrees from +Z to +Y)."""
    d = off+big/2
    return box(n, P(at[0], at[1]+d*sn(ang), at[2]+d*cs(ang)), [big, big, big], c, rotate=[r4(-ang), 0, 0], **k)
def keep(n, pts, c, big=6):
    """Intersect cutters for a convex polygon [(z, y), ...] given counter-clockwise in (z, y)."""
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dz, dy = b[0]-a[0], b[1]-a[1]; ln = math.hypot(dz, dy)
        nz, ny = -dy/ln, dz/ln          # inward normal
        out.append(box(f"{n}{i}", P(0, a[1]+dy/2+ny*big/2, a[0]+dz/2+nz*big/2), [big, big, big], c, rotate=[r4(math.degrees(math.atan2(-ny, nz))), 0, 0], mode="intersect"))
    return out

# ====================================================================== PIZZA
BD, BD_L, BD_D, CRUMB = "#e0a046", "#f0c272", "#a35e24", "#f6dfa6"
SAU, CH, CH_L, CH_G = "#c9301a", "#ffd465", "#ffeaa4", "#ee9a2c"
PEP, PEP_D, PEP_L = "#b3291b", "#841a10", "#d4583c"
BAS, BAS_D = "#3f8a2c", "#2b6420"

def crust(rnd, R, y, t, c, n=40):
    pts = []
    for i in range(n+1):
        a = 360*(i % n)/n
        q = random.Random(100+(i % n)); r = t*q.uniform(.84, 1.16); rr = R+q.uniform(-.003, .003)
        pts.append((rr*cs(a), y+r*.25-t*.25, rr*sn(a), r))
    return [spl("rim_a", pts[:n//2+1], c, blend=.008), spl("rim_b", pts[n//2:], c, blend=.008)]

def blisters(rnd, R, y, t, k):
    out = []
    for i in range(k):
        a = 360*i/k+rnd.uniform(-7, 7); rr = R+rnd.uniform(-.008, .008); d = rnd.uniform(.014, .026)
        out.append(ball(f"bl{i}", P(rr*cs(a), y+t*.62, rr*sn(a)), [d, d*.6, d], BD_L if i % 3 else BD, blend=.006))
    for i in range(k):
        a = 360*i/k+rnd.uniform(4, 14); rr = R+rnd.uniform(-.006, .006); d = rnd.uniform(.009, .018)
        out.append(ball(f"char{i}", P(rr*cs(a), y+t*.86, rr*sn(a)), [d, d*.42, d*.8], BD_D, rotate=[0, -a, 0]))
    return out

def cheese_pool(rnd, R, y, h, k=26):
    out = [cyl("melt", [0, y+h/2, 0], R-.012, h, CH, round=.5)]
    for i in range(k):
        a = 360*i/k+rnd.uniform(-4, 4); rr = R-.016+rnd.uniform(-.007, .008); d = rnd.uniform(.028, .044)
        out.append(ball(f"edge{i}", P(rr*cs(a), y+h*.45, rr*sn(a)), [d, h*1.15, d], CH, blend=.008))
    for i in range(22):
        a = rnd.uniform(0, 360); rr = math.sqrt(rnd.random())*(R-.025); d = rnd.uniform(.016, .034)
        out.append(ball(f"gold{i}", P(rr*cs(a), y+h-.001, rr*sn(a)), [d, .0065, d*rnd.uniform(.6, 1)], CH_G if i % 3 == 0 else CH_L, rotate=[0, rnd.uniform(0, 180), 0]))
    return out

def pepperoni(n, x, y, z, r, rnd, tilt=7):
    return grp(n, [cyl("disc", [0, 0, 0], r, .0085, PEP, round=.35),
                   ball("dish", [0, .0134, 0], [r*1.75, .019, r*1.75], "#a92215", mode="sub"),
                   *[ball(f"fat{i}", P(r*.42*cs(a), .0008, r*.42*sn(a)), [.0075, .004, .0065], PEP_L) for i, a in enumerate((rnd.uniform(0, 90), rnd.uniform(130, 210), rnd.uniform(250, 330)))]],
               at=P(x, y, z), rotate=P(rnd.uniform(-tilt, tilt), rnd.uniform(0, 360), rnd.uniform(-tilt, tilt)))

def basil(n, x, y, z, a, s=1.0):
    return grp(n, [cyl("l", [0, 0, .014*s], .027*s, .0075, BAS, round=.4), cyl("r", [0, 0, -.014*s], .027*s, .03, BAS, mode="intersect"),
                   box("rib", [0, .0045, 0], [.05*s, .0035, .0028], BAS_D, mode="sub")], at=P(x, y, z), rotate=[6, r4(a), 4])

def pizza_tags():
    return tags("pizza", ["pizza pie", "pepperoni pizza"], "ground",
                {"Bread": M("bread"), "Cheese": M("cheese"), "Meat_pepperoni": M("meat"), "Vegetable_topping": M("vegetable")}, setting=["kitchen"])

@design("pizza", "c02")
def pizza_classic():
    rnd = random.Random(3); R, t, y = .152, .0170, .0165
    slits = lambda c, y0, w, ln: [box(f"slit{a}", [0, y0+.03, 0], [w, .06, ln], c, rotate=[0, a, 0], mode="sub") for a in (0, 45, 90, 135)]
    bread = [cyl("base", [0, .008, 0], R+.012, .016, BD, round=.4), *crust(rnd, R, y, t, BD), *blisters(rnd, R, y, t, 17)]
    # slices: deep cuts across the crust, shallow ones through the dough under the cheese
    bread += [grp("cuts", [box(f"c{a}", [0, .045, 0], [.0055, .056, .42], "#dca452", rotate=[0, a, 0]) for a in (0, 45, 90, 135)], mode="sub")]
    ch = [cyl("sauce", [0, .0165, 0], .144, .007, SAU, round=.3), *cheese_pool(rnd, .128, .018, .0085)]
    ch += [grp("cuts", [box(f"c{a}", [0, .044, 0], [.0042, .05, .42], "#d9822a", rotate=[0, a, 0]) for a in (0, 45, 90, 135)], mode="sub")]
    pep = []
    for i in range(8):
        a = 22.5+45*i+rnd.uniform(-5, 5); rr = .098+rnd.uniform(-.006, .006)
        pep.append(pepperoni(f"p{i}", rr*cs(a), .0285, rr*sn(a), .025, rnd))
    for i, a in enumerate((67, 157, 247, 337)):
        pep.append(pepperoni(f"q{i}", .047*cs(a), .0285, .047*sn(a), .0235, rnd))
    veg = [basil(f"b{i}", rr*cs(a), .0298, rr*sn(a), rnd.uniform(0, 360), s) for i, (a, rr, s) in enumerate(((20, .052, 1), (112, .062, .9), (198, .055, 1.05), (292, .066, .95), (0, .103, .7), (225, .112, .7)))]
    about = "Mass: a thin base with an uneven puffed rim (one closed spline of changing thickness) and blisters with toasted tops. Cut: eight slices. Added: sauce ring, a soft-edged pool of melted cheese with browned spots, twelve cupped pepperoni slices, basil leaves."
    return about, pizza_tags(), [L("Bread", bread, .8), L("Cheese", ch, .45), L("Meat_pepperoni", pep, .5), L("Vegetable_topping", veg, .7)]

@design("pizza", "c03")
def pizza_pan():
    """Deep pan pizza with one slice drawn out, cheese strands."""
    rnd = random.Random(11); H = .030; h = 22.5; pull = .035
    def wedge(mode, gap=0):
        d = .20                   # a three-sided prism with its point on the pie's centre, opening to +Z
        return box("wedge", [0, .04, d/2], [r4(2*d*math.tan(math.radians(h))-gap), d, .2], CRUMB, rotate=[-90, 0, 0], mode=mode) | {"brush": "prism"}
    def near(q):
        """Degrees from the drawn slice's middle (+Z), or None for shapes about the centre."""
        x, z = (q["at"][0], q["at"][2]) if "at" in q else (0, 0)
        if math.hypot(x, z) < .03: return None
        return abs(math.degrees(math.atan2(x, z)))
    def two(n, kids):
        rest = grp(n+"_pie", [k for k in kids if near(k) is None or near(k) > 13]+[wedge("sub")])
        part = [k for k in kids if near(k) is None or near(k) < 40]
        piece = grp(n+"_slice", [grp("body", part+[wedge("intersect", .0008)])], at=[0, 0, pull])
        return [rest, piece]
    def whole(n, items):
        mine = [k for k in items if near(k) is not None and near(k) < h]
        return [grp(n+"_pie", [k for k in items if k not in mine]), grp(n+"_slice", mine, at=[0, 0, pull])]
    dough = [cyl("base", [0, .014, 0], .162, .028, BD, round=.25), *crust(rnd, .150, .031, .020, BD), *blisters(rnd, .150, .031, .020, 15),
             ball("pan_shade", [0, .006, 0], [.30, .012, .30], BD_D)]
    ch = [cyl("sauce", [0, .030, 0], .144, .010, SAU, round=.2), *cheese_pool(rnd, .129, .033, .010)]
    cuts = lambda w, c, y0: grp("cuts", [box(f"c{a}", [0, y0+.03, 0], [w, .06, .36], c, rotate=[0, a, 0]) for a in (22.5, 67.5, 112.5, 157.5)], mode="sub")
    dough.append(cuts(.0045, CRUMB, .022)); ch.append(cuts(.004, "#d9822a", .026))
    pep = []
    for i in range(8):
        a = 90+45*i+rnd.uniform(-4, 4); rr = .096
        pep.append(pepperoni(f"p{i}", rr*cs(a), .046, rr*sn(a), .0245, rnd))
    for i, a in enumerate((135, 225, 315, 45)):
        pep.append(pepperoni(f"q{i}", .045*cs(a), .046, .045*sn(a), .021, rnd))
    def pepper(n, a, rr, turn):
        x, z = rr*cs(a), rr*sn(a)
        return grp(n, [cyl("o", [0, 0, 0], .019, .0085, "#4f9e32", round=.4), cyl("i", [0, 0, 0], .0125, .03, "#4f9e32", mode="sub"), box("clip", [.012, 0, 0], [.034, .03, .044], "#4f9e32", mode="intersect")], at=P(x, .0468, z), rotate=[0, turn, 0])
    def olive(n, a, rr):
        return grp(n, [cyl("o", [0, 0, 0], .0105, .0085, "#2b2420", round=.5), cyl("i", [0, 0, 0], .0042, .03, "#6b5a3a", mode="sub")], at=P(rr*cs(a), .047, rr*sn(a)))
    veg = [pepper(f"g{i}", a, rr, rnd.uniform(0, 360)) for i, (a, rr) in enumerate(((112, .07), (157, .105), (202, .065), (248, .11), (292, .072), (338, .105), (23, .07), (68, .112), (90, .045), (80, .11)))]
    veg += [olive(f"o{i}", a, rr) for i, (a, rr) in enumerate(((100, .118), (180, .12), (225, .085), (270, .048), (315, .122), (0, .118), (45, .092), (135, .085), (98, .08)))]
    strings = []
    edge = lambda r, s: (s*r*sn(h), r*cs(h))
    for i, (r, s, th, sag) in enumerate(((.045, 1, .0036, .012), (.082, 1, .003, .018), (.125, 1, .0022, .016), (.06, -1, .0034, .016), (.11, -1, .0028, .02))):
        x, z = edge(r, s)
        pts = [(x*.93, .038, z*.93-.004), (x*1.0, .038-sag*.7, z+pull*.25), (x*.985, .038-sag, z+pull*.55), (x*.94, .038-sag*.6, z+pull*.8), (x*.9, .038, z+pull+.006)]
        for j, (p, q) in enumerate(zip(pts, pts[1:])):
            strings.append(rod(f"s{i}_{j}", p, q, th*(1.5 if j in (0, 3) else 1), CH_L, 1, blend=.004) if False else
                           {"name": f"s{i}_{j}", "brush": "cylinder", "from": P(*p), "to": P(*q), "radius": r4(th*(1.45 if j in (0, 3) else 1)), "color": CH_L, "round": 1, "blend": .003})
    ch_all = two("cheese", ch)+[grp("strands", strings)]
    about = "Mass: a tall pan pizza with a thick puffed rim, one slice drawn out to the front and still joined by strands of melted cheese. Cut: eight slices; the drawn slice's cut faces show the crumb. Added: cupped pepperoni, green pepper half rings, olive rings."
    return about, pizza_tags(), [L("Bread", two("bread", dough), .8), L("Cheese", ch_all, .45), L("Meat_pepperoni", whole("pep", pep), .5), L("Vegetable_topping", whole("veg", veg), .7)]

@design("pizza", "c04")
def pizza_hand():
    """Hand-thrown: low wide uneven crust, one melted sheet, thin sunk pepperoni, V cuts, one slice drawn out."""
    rnd = random.Random(21); h = 22.5; pull = .015
    C1, C2, C3, CB = "#fbcd52", "#ffd766", "#f6c046", "#dd9230"
    CR, CR_L, CR_B, CR_D = "#dc9e50", "#ebbc72", "#ad6a2c", "#8a4c1e"
    def pol(a, r, y): return P(r*cs(a), y, r*sn(a))
    # ---- dough
    dough = [cyl("base", [0, .006, 0], .167, .012, CR, round=.5)]
    wob = lambda a: .0035*sn(3*a+40)+.0022*sn(5*a)
    for i in range(34):
        a = 360*i/34+rnd.uniform(-3, 3); w = rnd.uniform(.031, .043); t = rnd.uniform(.019, .027)+.002*sn(2*a)
        dough.append(ball(f"rim{i}", pol(a, .159+wob(a), .0125), [w, t, rnd.uniform(.042, .052)], CR, rotate=[0, r4(-a), 0], blend=.011))
    for i in range(10):
        a = 36*i+rnd.uniform(-11, 11); d = rnd.uniform(.014, .024)
        dough.append(ball(f"blister{i}", pol(a, .159+wob(a)+rnd.uniform(-.006, .006), .0215), [d, d*.6, d*rnd.uniform(.8, 1.1)], CR_L, blend=.005))
    for i in range(11):
        a = 360*i/11+rnd.uniform(-10, 10); d = rnd.uniform(.012, .022)
        dough.append(ball(f"toast{i}", pol(a, .160+wob(a)+rnd.uniform(-.006, .006), .0232), [d, .007, d*rnd.uniform(.55, .9)], CR_B if i % 3 else CR_D, rotate=[0, r4(rnd.uniform(0, 180)), 0], blend=.004))
    # ---- pepperoni: (angle, radius); some sit on a cut
    spots = [(90, .098), (90, .042), (44, .097), (2, .093), (-22.5, .100), (-48, .066), (-88, .100), (-112.5, .060), (-134, .101), (180, .094), (157.5, .098), (137, .052), (22.5, .050), (-176, .034)]
    def clear(a, r, m):
        x, _, z = pol(a, r, 0)
        return all(math.hypot(x-pol(b, q, 0)[0], z-pol(b, q, 0)[2]) > m for b, q in spots)
    # ---- sauce and one melted sheet
    ch = [cyl("sauce", [0, .0135, 0], .149, .007, "#8c1f0e", round=.3), cyl("sheet", [0, .0168, 0], .117, .0085, C1, round=.8, blend=.008)]
    for i in range(26):
        a = 13.85*i+rnd.uniform(-5, 5); d = rnd.uniform(.028, .044); r = .119+rnd.uniform(-.006, .006)+(.010 if i % 7 in (0, 1) else 0)
        ch.append(ball(f"edge{i}", pol(a, r, .0165), [d, .0085, d*rnd.uniform(.7, 1)], (C1, C1, C2)[i % 3], rotate=[0, r4(rnd.uniform(0, 180)), 0], blend=.007))
    k = 0; i = 0
    while k < 20 and i < 300:           # thick lumps of cheese in the gaps
        a = i*137.5; r = .008+.108*math.sqrt(((i*7) % 40+.5)/40); i += 1
        if not clear(a, r, .030): continue
        d = rnd.uniform(.022, .034)
        ch.append(ball(f"lump{k}", pol(a, r, .0188), [d, rnd.uniform(.010, .0125), d*rnd.uniform(.65, 1)], (C2, C3, C2, C1)[k % 4], rotate=[0, r4(rnd.uniform(0, 180)), 0], blend=.007)); k += 1
    k = 0; i = 0
    while k < 14 and i < 300:           # browned patches
        a = i*137.5+61; r = .02+.098*math.sqrt(((i*11) % 37+.5)/37); i += 1
        if not clear(a, r, .027): continue
        d = rnd.uniform(.014, .025)
        ch.append(ball(f"brown{k}", pol(a, r, .0212+.0012*(k % 2)), [d, .0055, d*rnd.uniform(.55, .85)], (CB, "#e8a236")[k % 2], rotate=[0, r4(rnd.uniform(0, 180)), 0], blend=.003)); k += 1
    pep = []
    for i, (a, r) in enumerate(spots):
        R_ = rnd.uniform(.0215, .0252); y = .0238+rnd.uniform(-.0004, .0008); x, _, z = pol(a, r, 0)
        col = ("#d6432a", "#df4d30", "#cc3b24")[i % 3]
        pep.append(grp(f"pep{i}", [cyl("disc", [0, 0, 0], R_, .0046, col, round=.3),
                                   grp("curl", [cyl("o", [0, .0017, 0], R_+.0006, .0042, "#ab2a16", round=.7), cyl("i", [0, .0017, 0], R_-.0035, .02, "#ab2a16", mode="sub")]),
                                   *[ball(f"fat{k}", pol(rnd.uniform(0, 360), R_*rnd.uniform(.15, .55), .0019), [.0058, .0022, .0046], "#ee8a66") for k in range(2)]],
                       at=P(x, y, z), rotate=P(rnd.uniform(-6, 6), rnd.uniform(0, 360), rnd.uniform(-6, 6))))
        ch.append(ball(f"collar{i}", P(x, .0172, z), [2*R_+.011, .0092, 2*R_+.011], C2 if i % 2 else C1, blend=.005))
    # ---- basil: two folded halves and a midrib
    def leaf(n, a, r, turn, s):
        def side(k):
            return grp(f"side{k}", [cyl("a", [0, 0, k*-.008*s], .019*s, .0042, "#46902f", round=.3), cyl("b", [0, 0, k*.008*s], .019*s, .02, "#46902f", mode="intersect"),
                                    box("half", [0, 0, k*.02], [.08, .04, .04], "#46902f", mode="intersect")], rotate=[r4(-k*18), 0, 0])
        x, _, z = pol(a, r, 0)
        return grp(n, [side(1), side(-1), rod("rib", (-.016*s, .0004, 0), (.018*s, .0004, 0), .0017, "#2d6a1e", 1)], at=P(x, .0272, z), rotate=[0, turn, 6])
    veg = [leaf(f"basil{i}", a, r, t, sc) for i, (a, r, t, sc) in enumerate(((66, .070, 25, 1.0), (115, .108, 130, .8), (-64, .045, 75, 1.1), (-156, .072, 200, .95), (12, .060, 310, .85), (-30, .112, 160, .75)))]
    # ---- V cuts, a little crooked
    def cuts(n, c, which=range(8)):
        kids = []
        for k in which:
            a = 22.5+45*k; q = random.Random(60+k)
            for j, (r0, r1) in enumerate(((-.006, .096), (.088, .200))):
                da = q.uniform(-1.6, 1.6); off = q.uniform(-.0014, .0014); r = (r0+r1)/2; aa = a+da
                x = r*cs(aa)-off*sn(aa); z = r*sn(aa)+off*cs(aa)
                kids.append({"name": f"v{k}_{j}", "brush": "prism", "at": P(x, .0255, z), "size": P(.0118, .040, r1-r0), "color": c, "round": 0, "blend": 0, "rotate": P(0, 90-aa, 180)})
        return grp(n, kids, mode="sub")
    # ---- the drawn slice
    def wedge(mode, gap=0):
        d = .21
        return {"name": "wedge", "brush": "prism", "at": [0, .04, d/2], "size": P(2*d*math.tan(math.radians(h))-gap, d, .2), "color": "#e8c07a", "round": 0, "blend": 0, "rotate": [-90, 0, 0], "mode": mode}
    def near(q):
        x, z = (q["at"][0], q["at"][2]) if "at" in q else (0, 0)
        return None if math.hypot(x, z) < .03 else abs(math.degrees(math.atan2(x, z)))
    def two(n, kids, c):
        rest = grp(n+"_pie", [k for k in kids if near(k) is None or near(k) > 9]+[wedge("sub")])
        part = [k for k in kids if near(k) is None or near(k) < 46]
        return [rest, grp(n+"_slice", [grp("body", part+[wedge("intersect", .0006)])], at=[0, 0, pull])]
    def mine(k): return near(k) is not None and near(k) < h
    edges = (1, 2)                # the two cuts that bound the drawn slice (67.5 and 112.5 degrees)
    def cutpair(n, kids, col):
        rest, part = two(n, kids, col)
        return [grp("cut_pie", [rest, cuts("cuts", col)]), grp("cut_slice", [grp("body", part["children"]+[cuts("cuts", col, edges)])], at=[0, 0, pull])]
    bread = cutpair("bread", dough, "#e0a658")
    cheese = cutpair("cheese", ch, "#e3a434")
    # cuts 0, 3, 4, 7 (22.5, 157.5, -157.5, -22.5) and 5 (-112.5) run through pepperoni
    pepp = [grp("pep_pie", [k for k in pep if not mine(k)]+[cuts("cuts", "#b83420", (0, 3, 5, 7))]), grp("pep_slice", [k for k in pep if mine(k)], at=[0, 0, pull])]
    basil = [grp("veg_pie", [k for k in veg if not mine(k)])]+([grp("veg_slice", [k for k in veg if mine(k)], at=[0, 0, pull])] if any(mine(k) for k in veg) else [])
    # strands of cheese still joining the drawn slice
    for i, (r, sg, th, sag) in enumerate(((.040, 1, .0034, .004), (.092, 1, .0027, .006), (.070, -1, .0030, .005), (.122, -1, .0026, .004))):
        x = sg*r*sn(h); z = r*cs(h)
        pts = [(x*.93, .0185, z-.006), (x*.99, .0185-sag, z+pull*.5), (x*.93, .0185, z+pull+.006)]
        for j, (a_, b_) in enumerate(zip(pts, pts[1:])):
            cheese.append({"name": f"strand{i}_{j}", "brush": "cylinder", "from": P(*a_), "to": P(*b_), "radius": th, "color": C2, "round": 1, "blend": .003})
    about = "Mass: a thin base with a low wide crust built of overlapping lumps of unequal width and height, blistered and browned. Added: a dark red sauce rim, one soft melted cheese sheet with lumps and browned patches risen round thin cupped pepperoni, folded basil leaves. Cut: eight crooked V grooves through crust, cheese and topping; one slice drawn out, still joined by cheese."
    return about, pizza_tags(), [L("Bread", bread, .8), L("Cheese", cheese, .45), L("Meat_pepperoni", pepp, .5), L("Vegetable_topping", basil, .7)]

# ====================================================================== WRIST WATCH
STL, STL_L, STL_D = "#b9c1c8", "#e3e8ec", "#6f7880"
LEA, LEA_D, STITCH = "#94522a", "#5c2f17", "#efd9ae"
GLS = "#cfeaf5"
def watch_tags(**k):
    return tags("wrist_watch", ["watch", "wristwatch"], "held", {"Steel": M("steel"), "Clear_glass": M("clear_glass"), "Leather_strap": M("leather")}, setting=["home"], **k)

def watch_head(R, dial, mark, hand, subs=False, lug_w=.5, tilt=-14, back=-.06, depth=.44, horns=False):
    """A watch head of case radius R facing +Z, centred on the origin, back at z = -0.22R."""
    D = depth*R
    st = [cyl("case", [0, 0, -.02*R], R, D*.82, STL, axis="z", round=.35), cyl("back", [0, 0, -(D*.41+.05*R)], R*.84, D*.22, STL_D, axis="z", round=.5),
          grp("bezel", [cyl("o", [0, 0, .2*R], R*.965, .14*R, STL_L, axis="z", round=.7), cyl("i", [0, 0, .2*R], R*.80, R, STL_L, axis="z", mode="sub")]),
          cyl("well", [0, 0, .29*R], R*.80, .26*R, dial, axis="z", mode="sub"),
          grp("lugs", [box("lug", [R*(lug_w+.11), R*.98, back*R], [R*.2, R*.66, D*.55], STL, round=.5, rotate=[tilt, 0, 0])], mirror="x"),
          grp("lugs_b", [box("lug", [R*(lug_w+.11), -R*.98, back*R], [R*.2, R*.66, D*.55], STL, round=.5, rotate=[-tilt, 0, 0])], mirror="x"),
          grp("crown", [cyl("stem", [R*1.04, 0, -.02*R], R*.09, R*.14, STL_D, axis="x"),
                        cyl("knob", [R*1.14, 0, -.02*R], R*.17, R*.17, STL, axis="x", round=.25),
                        grp("knurl", [box("k", [0, 0, 0], [R*.2, R*.045, R*.045], STL_D, mode="sub")], at=[R*1.155, 0, -.02*R], repeat=rad(10, R*.17, "x")),
                        cyl("cap", [R*1.235, 0, -.02*R], R*.09, R*.05, STL_L, axis="x", round=.4)])]
    if horns:          # lugs that leave the case side and curve back and down into the strap
        st = [x for x in st if x["name"] not in ("lugs", "lugs_b")]
        def bez(t): return tuple((1-t)**2*p0+2*t*(1-t)*p1+t*t*p2 for p0, p1, p2 in zip((.74, -.03), (1.16, -.07), (1.22, -.62)))
        pts = [bez(i/9) for i in range(10)]
        for sg in (1, -1):
            segs = [rod(f"h{j}", (R*(lug_w+.035), sg*R*a[0], R*a[1]), (R*(lug_w+.035), sg*R*b[0], R*b[1]), R*(.11-.006*j), STL, 1, blend=R*.02)
                    for j, (a, b) in enumerate(zip(pts, pts[1:]))]
            st.append(grp(f"horn{sg}", segs, mirror="x"))
    z0 = .165*R
    st.append(cyl("dial_floor", [0, 0, z0-.03*R], R*.805, .06*R, dial, axis="z"))
    for i in range(12):
        a = 90-30*i; big = i % 3 == 0
        rr = R*(.62 if big else .65); ln = R*(.21 if big else .14); w = R*(.085 if i == 0 else .06 if big else .042)
        if subs and i in (3, 6, 9): rr, ln = R*.69, R*.10
        st.append(box(f"mark{i}", P(rr*cs(a), rr*sn(a), z0+.015*R), P(ln, w, .05*R), mark, rotate=[0, 0, r4(a)]))
    st.append(grp("minute_ticks", [box("t", [0, 0, 0], [R*.05, R*.022, R*.03], mark)], at=[0, 0, z0], repeat=rad(48, R*.755, "z")))
    if subs:
        for i, a in enumerate((0, 180, 270)):
            x, y = R*.38*cs(a), R*.38*sn(a)
            st.append(grp(f"sub{i}", [grp("rim", [cyl("o", [0, 0, 0], R*.21, R*.05, STL_L, axis="z"), cyl("i", [0, 0, 0], R*.168, R, STL_L, axis="z", mode="sub")]),
                                       cyl("face", [0, 0, -.006*R], R*.17, R*.03, "#d8dde0", axis="z"),
                                       box("needle", [R*.05*cs(50+110*i), R*.05*sn(50+110*i), .025*R], [R*.14, R*.028, R*.03], "#20262b", rotate=[0, 0, 50+110*i]),
                                       cyl("pin", [0, 0, .03*R], R*.035, R*.04, "#20262b", axis="z")], at=P(x, y, z0+.008*R)))
    def needle(n, a, ln, w, z, c, tail=.14):
        return grp(n, [box("blade", [ln*.38, 0, 0], [ln*.78, w, R*.035], c), box("tip", [ln*.84, 0, 0], [w*.75, w*.75, R*.035], c, rotate=[0, 0, 45]),
                       box("tail", [-tail*R/2, 0, 0], [tail*R, w*.8, R*.035], c)], at=P(0, 0, z), rotate=[0, 0, a])
    st += [needle("hour", 148, R*.42, R*.085, z0+.075*R, hand), needle("minute", 32, R*.62, R*.06, z0+.115*R, hand),
           needle("second", -112, R*.66, R*.028, z0+.15*R, "#d8462c", .24), cyl("cap", [0, 0, z0+.165*R], R*.065, R*.06, STL_L, axis="z", round=.6)]
    gl = [grp("crystal", [cyl("o", [0, 0, .285*R], R*.815, .07*R, GLS, axis="z", round=.5), cyl("i", [0, 0, .285*R], R*.755, R, GLS, axis="z", mode="sub")])]
    return st, gl

@design("wrist_watch", "c02")
def watch_loop(true=False):
    """Strap closed in its natural curve, standing, head to the front. Modelled three times life size."""
    R = .058; W = .058; T = .011
    a, b = .068, .104          # half depth (z) and half height (y) of the loop's centre line
    cy = b+T/2
    def pt(t, off=0): return (cy+(b+off)*sn(t), (a+off)*cs(t))     # (y, z), t from the front
    def tang(t): return math.degrees(math.atan2(-b*cs(t), -a*sn(t)))  # rotate x that lays local +Z along the loop
    def band(n, w, extra, c, **k):
        return grp(n, [cyl("o", [0, cy, 0], 1, w, c, axis="x", round=.04), cyl("i", [0, cy, 0], 1, w+.1, c, axis="x", mode="sub")], **k)
    def oval(n, ay, az, w, c, x=0, **k): return S("cylinder", n, [x, cy, 0], [2*ay, w, 2*az], c, axis="x", **k)
    leather = [grp("loop", [oval("outer", b+T/2, a+T/2, W, LEA, round=.12), oval("inner", b-T/2, a-T/2, W+.1, LEA_D, mode="sub")])]
    for s in (-1, 1):
        for i, t in enumerate(range(0, 360, 8)):
            if 320 < t or t < 40: continue
            y, z = pt(t, T/2)
            leather.append(box(f"st{s}_{i}", P(s*(W/2-.0065), y, z), [.0028, .0026, .0062], STITCH, round=.5, rotate=[r4(tang(t)), 0, 0]))
    # keepers, buckle and holes at the back of the wrist
    for i, t in enumerate((136, 156)):
        y, z = pt(t)
        leather.append(grp(f"keeper{i}", [box("band", [0, 0, 0], [W+.008, T+.008, .012], LEA_D, round=.35)], at=P(0, y, z), rotate=[r4(tang(t)), 0, 0]))
    y, z = pt(124)
    leather.append(box("tip_step", P(0, y+.001, z), [W*.86, T+.004, .016], LEA, round=.8, rotate=[r4(tang(124)), 0, 0]))
    for i, t in enumerate((222, 235, 248, 261)):
        y, z = pt(t, T/2)
        leather.append(box(f"hole{i}", P(0, y, z), [.0085, .012, .0085], "#2a1409", round=1, mode="sub", rotate=[r4(tang(t)), 0, 0]))
    y, z = pt(180, .002)
    buckle = grp("buckle", [grp("frame", [box("o", [0, 0, 0], [W+.02, .012, .046], STL_L, round=.45), box("i", [0, 0, 0], [W-.004, .05, .028], STL_L, mode="sub", round=.2)]),
                            cyl("bar", [0, 0, .006], .0045, W+.008, STL_D, axis="x"), box("tongue", [0, .0055, -.008], [.008, .006, .036], STL, round=.5)],
                 at=P(0, y, z), rotate=[r4(tang(180)), 0, 0])
    hz = a+T/2+(.008 if true else .004)
    head, gl = watch_head(R, "#f4efe2", "#2a3238", "#1f2a33", lug_w=.5, tilt=-34, back=-.24, **({"depth": .34, "horns": True} if true else {}))
    st = [grp("head", head, at=P(0, cy, hz)), buckle]
    about = "Mass: a leather strap closed in the curve of a wrist, standing on its underside, the steel head upright at the front. Cut: the dial well, buckle holes. Added: bezel, lugs, knurled crown, raised hour bars, shaped hands, stitching, two keepers, buckle with tongue. Modelled three times life size."
    if true:
        third = lambda n, x: [grp(n, x, size=r4(1/3))]
        about = about.replace("lugs, knurled crown", "curved lugs, knurled crown").replace("Modelled three times life size.", "True size: a case 4 cm across (designed at three times that inside a group).")
        return about, watch_tags(), [L("Steel", third("steel", st), .3, 1), L("Clear_glass", third("glass", [grp("g", gl, at=P(0, cy, hz))]), .05), L("Leather_strap", third("strap", leather), .65)]
    return about, watch_tags(scale=3), [L("Steel", st, .3, 1), L("Clear_glass", [grp("g", gl, at=P(0, cy, hz))], .05), L("Leather_strap", leather, .65)]

@design("wrist_watch", "c04")
def watch_loop_true():
    return watch_loop(True)

@design("wrist_watch", "c03")
def watch_open():
    """Chronograph with a dark dial, strap open in a shallow bow, as laid on a display."""
    R = .0335; W = .033; T = .0075
    Ra = .26                  # radius of the strap's bow
    top, bot = .118, .128     # arc lengths above and below the centre
    cy = Ra*sn(math.degrees(bot/Ra))+T/2
    deg = lambda s: math.degrees(s/Ra)
    zc = -.010
    def at(s, off=0): return (cy+(Ra+off)*sn(deg(s)), zc-Ra+(Ra+off)*cs(deg(s)))
    def piece(n, s0, s1, w0, w1, c, th=T):
        a0, a1 = deg(s0), deg(s1)
        kids = [cyl("o", [0, cy, zc-Ra], Ra+th/2, .12, c, axis="x"), cyl("i", [0, cy, zc-Ra], Ra-th/2, .2, c, axis="x", mode="sub"),
                half("from", a0+90, 0, c, at=(0, cy, zc-Ra), mode="intersect"), half("to", a1-90, 0, c, at=(0, cy, zc-Ra), mode="intersect")]
        y0, y1 = at(s0)[0], at(s1)[0]
        kids.append(box("width", P(0, (y0+y1)/2, zc), [max(w0, w1), y1-y0+.02, .16], c, mode="intersect", cone=r4(1-w1/w0) if w1 < w0 else 0))
        return grp(n, kids)
    leather = [piece("upper", R*.9, top, W, W*.84, LEA), piece("lower", -bot+.012, -R*.9, W, W, LEA)]
    # pointed tip
    ya, za = at(-bot+.012)
    leather.append(grp("tip", [cyl("round", [0, 0, 0], W*.39, T, LEA, axis="z", round=.15)], at=P(0, ya, za), rotate=[r4(deg(-bot+.012)*-1), 0, 0]))
    for s, lo, hi, w0, w1 in ((1, .042, .104, W*.97, W*.85), (-1, -.110, -.042, W*.72, W*.97)):
        k = int((hi-lo)/.0085)
        for i in range(k+1):
            u = lo+(hi-lo)*i/k; w = w0+(w1-w0)*i/k
            y, z = at(u, T/2)
            leather.append(grp(f"st{s}_{i}", [box("s", [0, 0, 0], [.0022, .0052, .0022], STITCH, round=.5)], at=P(0, y, z), rotate=[r4(-deg(u)), 0, 0]) if False else
                           grp(f"st{s}_{i}", [box("s", [w/2-.0046, 0, 0], [.0022, .0052, .0024], STITCH, round=.5)], at=P(0, y, z), rotate=[r4(-deg(u)), 0, 0], mirror="x"))
    for i, u in enumerate((-.062, -.075, -.088, -.101)):
        y, z = at(u)
        leather.append(cyl(f"hole{i}", P(0, y, z), .0028, .05, "#2a1409", axis="z", mode="sub"))
    for i, u in enumerate((.074, .093)):
        y, z = at(u)
        leather.append(grp(f"keeper{i}", [box("b", [0, 0, 0], [W*.93+.006, .0085, T+.0065], LEA_D, round=.35)], at=P(0, y, z), rotate=[r4(-deg(u)), 0, 0]))
    y, z = at(top+.004)
    buckle = grp("buckle", [grp("frame", [box("o", [0, 0, 0], [W*.84+.012, .022, .007], STL_L, round=.45), box("i", [0, -.0005, 0], [W*.84-.002, .012, .05], STL_L, mode="sub", round=.2)]),
                            box("tongue", [0, -.003, .0035], [.0045, .018, .0035], STL, round=.5), cyl("bar", [0, -.0085, 0], .0028, W*.84+.004, STL_D, axis="x")],
                 at=P(0, y, z), rotate=[r4(-deg(top)), 0, 0])
    head, gl = watch_head(R, "#3b2c24", "#f1ead6", "#f1ead6", subs=True, lug_w=.5)
    for s in (1, -1):
        head.append(grp(f"push{s}", [cyl("stem", [R*1.03, 0, 0], R*.09, R*.16, STL_D, axis="x"), cyl("cap", [R*1.14, 0, 0], R*.12, R*.12, STL_L, axis="x", round=.35)], rotate=[0, 0, 32*s]))
    st = [grp("head", head, at=P(0, cy, 0)), buckle]
    about = "Mass: a steel chronograph head on a two-part leather strap bowed gently back, buckle end up. Cut: dial well, strap holes. Added: bezel, lugs, knurled crown and two pushers, three sub-dials, raised hour bars and minute ticks, shaped hands, stitching, keepers, buckle with tongue."
    return about, watch_tags(), [L("Steel", st, .3, 1), L("Clear_glass", [grp("g", gl, at=P(0, cy, 0))], .05), L("Leather_strap", leather, .65)]

# ====================================================================== PICNIC TABLE
W1, W2, W3, W4, WE = "#d3a064", "#c48f55", "#dfb076", "#bb864c", "#99683a"
BOLT = "#8f979e"
def plank(n, at, size, c, rnd, axis="x", **k):
    """A board with eased edges and a couple of grain grooves in its top."""
    kids = [box("board", [0, 0, 0], size, c, round=.16)]
    ln, wd = (size[0], size[2]) if axis == "x" else (size[2], size[0])
    for i in range(2):
        u = rnd.uniform(-.3, .3)*wd; a = rnd.uniform(-.25, .25)*ln; l2 = rnd.uniform(.25, .55)*ln
        pos, sz = ([a, size[1]/2, u], [l2, .005, .006]) if axis == "x" else ([u, size[1]/2, a], [.006, .005, l2])
        kids.append(box(f"grain{i}", P(*pos), sz, WE, mode="sub"))
    ck = rnd.choice((-1, 1)); d = rnd.uniform(-.2, .2)*wd
    pos, sz = ([ck*ln/2, 0, d], [.11, .08, .006]) if axis == "x" else ([d, 0, ck*ln/2], [.006, .08, .11])
    kids.append(box("check", P(*pos), sz, WE, mode="sub"))
    return grp(n, kids, at=P(*at), **k)

def table_tags(extra=None):
    return tags("picnic_table", ["picnic bench", "table"], "ground", {"Lumber": M("lumber"), "Steel": M("steel")}, setting=["home"])

@design("picnic_table", "c02")
def table_a_frame():
    rnd = random.Random(5); wood = []; st = []
    Lx = 1.80; TY, BY = .755, .455
    for i, c in enumerate((W1, W3, W2, W1, W4)):
        wood.append(plank(f"top{i}", (rnd.uniform(-.008, .008), TY-.022+rnd.uniform(-.002, .002), (i-2)*.152), [Lx, .044, .142], c, rnd))
    for s in (1, -1):
        for j, c in enumerate((W2, W3) if s > 0 else (W1, W2)):
            wood.append(plank(f"seat{s}{j}", (rnd.uniform(-.01, .01), BY-.02, s*(.565+j*.142)), [Lx, .042, .132], c, rnd))
    xf = .66
    def leg(n, s, x, c):
        z0, z1, y1 = .60, .235, TY-.044
        ang = math.degrees(math.atan2(z0-z1, y1))
        ln = math.hypot(z0-z1, y1)+.12
        return grp(n, [box("leg", P(0, y1/2, s*(z0+z1)/2), [.052, r4(ln), .115], c, round=.1, rotate=[r4(-s*ang), 0, 0]),
                       box("foot", [0, -.2, s*z0], [.2, .4, .4], c, mode="sub"),
                       box("head", [0, y1+.2, s*z1], [.2, .4, .4], c, mode="sub")], at=P(x, 0, 0))
    for x, s in ((-xf, -1), (xf, 1)):
        for k in (1, -1):
            wood.append(leg(f"leg{s}{k}", k, x, W4))
        wood.append(grp(f"top_rail{s}", [box("r", [0, 0, 0], [.048, .09, .74], W2, round=.1),
                                         box("chamf", [0, -.05, .37], [.1, .07, .1], W2, mode="sub", rotate=[45, 0, 0], mirror="z")], at=P(x+s*.050, TY-.089, 0)))
        wood.append(grp(f"seat_rail{s}", [box("r", [0, 0, 0], [.048, .095, 1.52], W2, round=.1),
                                          box("chamf", [0, -.052, .76], [.1, .09, .09], W2, mode="sub", rotate=[45, 0, 0], mirror="z")], at=P(x+s*.050, BY-.088, 0)))
        # brace from the middle of the top down to the leg frame
        a, b = (s*.12, TY-.055), (x-s*.02, .36)
        wood.append(rod(f"brace_core{s}", (a[0], a[1], 0), (b[0], b[1], 0), .001, W4))
        dx, dy = b[0]-a[0], b[1]-a[1]
        wood[-1] = box(f"brace{s}", P((a[0]+b[0])/2, (a[1]+b[1])/2, 0), [r4(math.hypot(dx, dy)+.05), .045, .09], W4, round=.12, rotate=[0, 0, r4(math.degrees(math.atan(dy/dx)))])
        wood.append(box(f"tie{s}", P(x-s*.005, .36, 0), [.07, .09, .84], W2, round=.12))
        for z, y in ((.27, TY-.090), (-.27, TY-.090), (.405, BY-.088), (-.405, BY-.088), (.62, BY-.088), (-.62, BY-.088), (.06, TY-.09), (-.06, TY-.09)):
            st.append(grp(f"bolt{s}{y:.2f}{z}", [cyl("washer", [0, 0, 0], .022, .012, "#6e767d", axis="x", round=.2), cyl("head", [s*.009, 0, 0], .012, .014, BOLT, axis="x", round=.4)], at=P(x+s*.077, y, z)))
        for z in (-.304, -.152, 0, .152, .304):
            st.append(cyl(f"nail_t{s}{z}", P(x+s*.05, TY-.001, z), .009, .006, "#6e767d", round=.4))
        for z in (.565, .707):
            for k in (1, -1):
                st.append(cyl(f"nail_s{s}{z}{k}", P(x+s*.05, BY, z*k), .009, .006, "#6e767d", round=.4))
    wood.append(box("mid_batten", [0, TY-.062, 0], [.09, .038, .72], W4, round=.12))
    about = "Mass: a five-board top and two two-board benches on a pair of A-frames. Cut: leg feet and heads sawn level, chamfered rail ends, grain checks. Added: seat bearers through the frames, leg ties, diagonal braces to the middle, a middle batten, bolt and nail heads."
    return about, table_tags(), [L("Lumber", wood, .75), L("Steel", st, .4, 1)]

@design("picnic_table", "c03")
def table_octagon():
    rnd = random.Random(9); wood = []; st = []
    TY, BY = .75, .45
    def octa(rr, c, mode="intersect", y=TY): return S("polygon", "oct", [0, y, 0], [2*rr/cs(22.5), .5, 2*rr/cs(22.5)], c, points=8, mode=mode, rotate=[0, 22.5, 0])
    boards = []
    for i in range(7):
        c = (W1, W3, W2, W1, W4, W3, W2)[i]
        boards.append(plank(f"b{i}", (0, TY-.022+rnd.uniform(-.0015, .0015), (i-3)*.146), [1.3, .044, .137], c, rnd))
    top = [grp("boards", boards), octa(.50, WE)]
    wood.append(grp("top", top))
    # four benches, each two mitred boards
    for k, a in enumerate((0, 90, 180, 270)):
        kids = []
        for j, (rr, c) in enumerate(((.735, W2), (.875, W3))):
            ln = 2*(rr+.065)*math.tan(math.radians(36))
            kids.append(grp(f"p{j}", [plank("p", (0, BY-.022, rr), [r4(ln), .044, .130], c, rnd),
                                      box("mitre_r", [.5, BY, 0], [1, .4, 3], c, mode="sub", rotate=[0, 0, 0]) if False else
                                      box("cut_r", P(.5*cs(36), BY, -.5*sn(36)), [1, .4, 2.6], c, rotate=[0, 36, 0], mode="intersect") if False else
                                      grp("trim", [box("a", P(-.6*cs(38), BY, .6*sn(38)), [1.2, .4, 3], c, rotate=[0, 180+38, 0]),
                                                   box("b", P(.6*cs(38), BY, .6*sn(38)), [1.2, .4, 3], c, rotate=[0, -38, 0], mode="intersect")], mode="intersect")]))
        wood.append(grp(f"bench{k}", kids, rotate=[0, a, 0]))
    # crossed frames on the diagonals of the benches
    def leg(n, c):
        z0, z1, y1 = .56, .25, TY-.044
        ang = math.degrees(math.atan2(z0-z1, y1))
        return grp(n, [box("leg", P(0, y1/2, (z0+z1)/2), [.085, r4(math.hypot(z0-z1, y1)+.12), .095], c, round=.1, rotate=[r4(-ang), 0, 0]),
                       box("foot", [0, -.2, z0], [.3, .4, .4], c, mode="sub"), box("head", [0, y1+.2, z1], [.3, .4, .4], c, mode="sub")])
    for k, a in enumerate((0, 90, 180, 270)):
        wood.append(grp(f"leg{k}", [leg("l", W4)], rotate=[0, a, 0]))
        wood.append(grp(f"seat_arm{k}", [box("arm", [0, BY-.087, .47], [.08, .088, .94], W2, round=.1),
                                         box("chamf", [0, BY-.135, .94], [.2, .08, .08], W2, mode="sub", rotate=[45, 0, 0])], rotate=[0, a, 0]))
        wood.append(grp(f"top_arm{k}", [box("arm", [0, TY-.080, .22], [.075, .075, .44], W2, round=.12)], rotate=[0, a, 0]))
        for y, z in ((BY-.043, .735), (BY-.043, .875), (TY, .34), (TY, .15)):
            st.append(grp(f"nail{k}{y}{z}", [cyl("n", P(0, y+.001 if y == TY else BY, z), .011, .007, "#6e767d", round=.4)], rotate=[0, a, 0]))
        st.append(grp(f"bolt{k}", [cyl("washer", [.045, BY-.087, .455], .023, .012, "#6e767d", axis="x", round=.2), cyl("head", [.055, BY-.087, .455], .012, .014, BOLT, axis="x", round=.4)], rotate=[0, a, 0]))
    wood.append(cyl("king_post", [0, TY-.2, 0], .055, .34, W4, round=.1))
    about = "Mass: an eight-sided plank table with a mitred two-board bench on each of four sides, on four splayed legs and crossed bearers. Cut: the top trimmed to an octagon, mitred bench ends, sawn feet, chamfered bearer ends. Added: centre post, bolt and nail heads."
    return about, table_tags(), [L("Lumber", wood, .75), L("Steel", st, .4, 1)]

# ====================================================================== BICYCLE
TYRE, ALU, ALU_D, BLK = "#2c2e33", "#cfd5da", "#80878e", "#33373d"
R_W, ZW = .34, .52

def wheel(z, fat=.024, knob=False, rimc=ALU, spokes=20):
    R = R_W; y = R_W
    prof = [[R-fat*2.0, -fat], [R-fat*1.1, -fat*.96], [R-fat*.45, -fat*.78], [R-fat*.12, -fat*.45], [R, 0], [R-fat*.12, fat*.45], [R-fat*.45, fat*.78], [R-fat*1.1, fat*.96], [R-fat*2.0, fat]]
    tk = [lathe("tube", [0, y, z], [[r4(a), r4(b)] for a, b in prof], TYRE, rotate=[0, 0, 90]),
          cyl("bore", [0, y, z], R-fat*1.75, .2, TYRE, axis="x", mode="sub")]
    if knob:
        tk += [grp("knobs_c", [box("k", [0, 0, 0], [.03, .016, .022], TYRE, round=.2)], at=[0, y, z], repeat=rad(34, R-.006, "x")),
               grp("knobs_s", [grp("pair", [box("k", [fat*.78, 0, 0], [.016, .02, .026], TYRE, round=.2)], mirror="x")], at=[0, y, z], rotate=[5.3, 0, 0], repeat=rad(34, R-.018, "x"))]
    else:
        tk += [cyl("tread", [0, y, z], R+.002, .006, "#1d1f22", axis="x", mode="seam", blend=.005),
               grp("wall", [cyl("o", [0, 0, 0], R-fat*1.1, fat*2.3, "#4a4640", axis="x"), cyl("i", [0, 0, 0], R-fat*1.45, .2, "#4a4640", axis="x", mode="sub")], at=[0, y, z]) if False else
               cyl("wall_line", [0, y, z], R-fat*1.05, fat*1.9, "#6a645a", axis="x", mode="seam", blend=.004)]
    ro = R-fat*1.62
    st = [grp("rim", [cyl("o", [0, 0, 0], ro, fat*1.45, rimc, axis="x", round=.35), cyl("i", [0, 0, 0], ro-.028, .2, ALU_D, axis="x", mode="sub"),
                      grp("channel", [cyl("o", [0, 0, 0], ro-.008, .008, ALU_D, axis="x"), cyl("i", [0, 0, 0], ro-.02, .02, ALU_D, axis="x", mode="sub")], at=[fat*.73, 0, 0], mode="sub")], at=[0, y, z]),
          cyl("hub", [0, y, z], .022, .085, ALU_D, axis="x", round=.2),
          grp("flange", [cyl("f", [.033, y, z], .036, .01, ALU, axis="x", round=.3)], mirror="x"),
          cyl("axle", [0, y, z], .011, .15, ALU_D, axis="x", round=.3),
          grp("nuts", [cyl("n", [.074, y, z], .017, .012, ALU, axis="x", round=.2)], mirror="x"),
          rod("valve", (0, y-ro+.03, z), (0, y-ro+.065, z), .007, ALU)]
    for i in range(spokes):
        a = 360*i/spokes; side = 1 if i % 2 else -1; lead = 52 if (i//2) % 2 else -52
        st.append(rod(f"spoke{i}", (side*.034, y+.031*sn(a+lead), z+.031*cs(a+lead)), (side*.006, y+(ro-.022)*sn(a), z+(ro-.022)*cs(a)), .0068, ALU, .2))
    return tk, st

def sector(n, a0, a1, ro, ri, w, c, at, rd=.0):
    """Curved band about an x axis, from angle a0 to a1 (degrees from +Z towards +Y, span < 180)."""
    y, z = at[1], at[2]
    return grp(n, [cyl("o", [0, y, z], ro, w, c, axis="x", round=rd), cyl("i", [0, y, z], ri, w+.1, c, axis="x", mode="sub"),
                   half("from", a0+90, 0, c, at=(0, y, z), mode="intersect"), half("to", a1-90, 0, c, at=(0, y, z), mode="intersect")])

def drivetrain(BBy, BBz, frame_c, ped_c, crank_a=-35, ringr=.098):
    """Chainring and cranks (spin), pedals (spin), chain and rear sprocket (fixed), on the +X side."""
    rz, ry, sr = -ZW, R_W, .046
    crank = [cyl("spindle", [0, BBy, BBz], .014, .2, ALU_D, axis="x", round=.2),
             grp("ring", [cyl("o", [0, 0, 0], ringr, .011, ALU, axis="x", round=.15),
                          grp("windows", [box("w", [0, 0, 0], [.05, .036, .036], ALU, round=.7, mode="sub")], at=[0, 0, 0], repeat=rad(5, ringr*.56, "x")),
                          grp("teeth_gaps", [box("t", [0, 0, 0], [.05, .012, .012], ALU_D, mode="sub", rotate=[45, 0, 0])], at=[0, 0, 0], repeat=rad(24, ringr, "x"))], at=[.058, BBy, BBz]),
             cyl("boss", [.07, BBy, BBz], .026, .018, ALU_D, axis="x", round=.3)]
    peds = []
    for s in (1, -1):
        a = crank_a if s > 0 else crank_a+180
        py, pz = BBy+.165*sn(a), BBz+.165*cs(a)
        x = s*(.085 if s > 0 else .072)
        crank += [rod(f"arm{s}", (x, BBy, BBz), (x, py, pz), .0135, ALU), cyl(f"eye{s}", [x, py, pz], .019, .022, ALU, axis="x", round=.3), cyl(f"hubend{s}", [x, BBy, BBz], .023, .022, ALU, axis="x", round=.3)]
        cx = x+s*.063
        peds += [rod(f"pin{s}", (x, py, pz), (cx+s*.02, py, pz), .0085, ALU_D),
                 grp(f"pedal{s}", [box("body", [0, 0, 0], [.092, .03, .082], ped_c, round=.3), box("slot", [0, 0, 0], [.058, .06, .018], BLK, mode="sub", repeat=lin(1, 1, 2, 0, 0, .033)),
                                   box("ridge", [0, 0, .042], [.07, .014, .008], "#f2a21b", mode="add")], at=P(cx, py, pz))]
    x = .058
    top0, top1 = (x, BBy+ringr, BBz), (x, ry+sr, rz)
    bot0, bot1 = (x, BBy-ringr, BBz), (x, ry-sr, rz)
    chain = []
    for n, a, b in (("top", top0, top1), ("bot", bot0, bot1)):
        m = 16
        chain.append(rod(f"chain_{n}", a, b, .0055, "#55595f"))
        for i in range(1, m):
            u = i/m
            chain.append(ball(f"link_{n}{i}", P(x, a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u), [.012, .017, .019], "#6c7178"))
    chain += [sector("wrap_back", 90, 268, sr+.008, sr-.004, .014, "#55595f", (x, ry, rz)) , sector("wrap_front", -89, 89, ringr+.008, ringr-.004, .006, "#55595f", (0, BBy, BBz))]
    chain[-1]["children"][0]["at"][0] = x; chain[-1]["children"][1]["at"][0] = x
    chain[-2]["children"][0]["at"][0] = x; chain[-2]["children"][1]["at"][0] = x
    chain += [cyl("sprocket", [x, ry, rz], sr, .012, ALU_D, axis="x", round=.1), cyl("sprocket_hub", [.045, ry, rz], .022, .03, ALU_D, axis="x")]
    return crank, peds, chain

def bike_tags(pivot_head, axis_head, BB, extra=None, steel_fin="painted"):
    ly = {"Steel": M("steel", steel_fin), "Leather_seat": M("leather"), "Rubber_grips": M("rubber"), "Plastic_pedals": M("plastic"), "Steel_crank": M("steel"),
          "Steel_handlebar": M("steel"), "Rubber_wheel_1": M("rubber", hollow=True), "Steel_wheel_1": M("steel"), "Rubber_wheel_2": M("rubber", hollow=True), "Steel_wheel_2": M("steel")}
    parts = {"pedals": {"layers": ["Plastic_pedals", "Steel_crank"], "joint": "spin", "pivot": P(0, *BB), "axis": [1, 0, 0]},
             "handlebar": {"layers": ["Steel_handlebar", "Rubber_grips"], "joint": "hinge", "pivot": P(*pivot_head), "axis": axis_head},
             "wheel_1": {"layers": ["Rubber_wheel_1", "Steel_wheel_1"], "joint": "spin", "pivot": [0, R_W, ZW], "axis": [1, 0, 0]},
             "wheel_2": {"layers": ["Rubber_wheel_2", "Steel_wheel_2"], "joint": "spin", "pivot": [0, R_W, -ZW], "axis": [1, 0, 0]}}
    return tags("bicycle", ["bike", "push bike", "cycle"], "ground", ly, setting=["street"], parts=parts)

def saddle(y, z, c, cd):
    """Sprung saddle: broad rear, long nose, a stitched skirt."""
    return [grp("saddle", [ball("rear", [0, 0, -.045], [.165, .062, .135], c), ball("mid", [0, .002, .005], [.10, .052, .14], c, blend=.03), ball("nose", [0, .004, .085], [.052, .042, .13], c, blend=.035),
                           box("under", [0, -.05, 0], [.3, .075, .4], cd, mode="sub"),
                           box("groove", [0, -.006, -.01], [.3, .005, .34], cd, mode="seam", blend=.005),
                           *[grp(f"rivet{i}", [ball("r", [x, -.004, zz], [.011, .011, .011], "#c79a4a")], mirror="x") for i, (x, zz) in enumerate(((.069, -.07), (.044, -.104), (.012, -.112)))]],
                at=P(0, y, z), rotate=[-3, 0, 0])]

@design("bicycle", "c02")
def bike_city():
    G, GD = "#2f9a57", "#1f6e3d"
    BBy, BBz = .29, -.075
    seat_top = (.79, -.215); head_top = (.83, .295); head_bot = (.685, .343)
    def tube(n, a, b, r=.0215, c=G, x=0): return [rod(n, (x, a[0], a[1]), (x, b[0], b[1]), r, c, .25)]
    def lug(n, p, q, r=.028, ln=.05):
        d = (q[0]-p[0], q[1]-p[1]); l = math.hypot(*d)
        return rod(n, (0, p[0], p[1]), (0, p[0]+d[0]/l*ln, p[1]+d[1]/l*ln), r, GD, .2)
    hdir = ((head_top[0]-head_bot[0])/.1527, (head_top[1]-head_bot[1])/.1527)
    fr = []
    top_a, top_b = (.755, -.205), (.793, .307)
    fr += tube("top", top_a, top_b) + tube("down", (BBy, BBz), (.70, .338), .026) + tube("seat_tube", (BBy, BBz), seat_top, .024)
    fr += tube("head", head_bot, head_top, .031)
    fr.append(spl("lower", [(0, .66, .338, .019), (0, .50, .17, .019), (0, .44, .04, .019), (0, .45, -.12, .018)], G))
    fr += [lug("lug_top_s", top_a, top_b), lug("lug_top_h", top_b, top_a, .03), lug("lug_down_h", (.70, .338), (BBy, BBz), .034), lug("lug_down_b", (BBy, BBz), (.70, .338), .033, .065), lug("lug_seat_b", (BBy, BBz), seat_top, .031, .065),
           cyl("bb_shell", [0, BBy, BBz], .04, .105, GD, axis="x", round=.25), cyl("seat_clamp", [0, .80, -.218], .03, .03, ALU_D, round=.3)]
    fr += [grp("stays", [rod("chain_stay", (.028, BBy, BBz), (.056, R_W, -ZW), .0125, G), rod("seat_stay", (.022, .752, -.205), (.056, R_W, -ZW), .0115, G),
                         box("dropout", [.056, R_W, -ZW], [.014, .046, .05], GD, round=.4)], mirror="x"),
           cyl("bridge", [0, .60, -.31], .009, .085, G, axis="x")]
    fr += [rod("seat_post", (0, .77, -.21), (0, .875, -.237), .0145, ALU)]
    # rear mudguard and carrier
    fr += [sector("guard_r", 38, 193, R_W+.036, R_W+.022, .068, G, (0, R_W, -ZW), .1),
           rod("guard_tie", (0, .60, -.31), (0, R_W+.27, -ZW+.21), .011, G),
           grp("guard_wire", [rod("w", (.03, R_W, -ZW), (.03, R_W+.02, -ZW-.35), .0065, ALU_D)], mirror="x")]
    fr += [grp("carrier", [rod("side", (.062, .752, -.36), (.062, .752, -.77), .0105, G), rod("leg", (.062, .752, -.64), (.058, R_W, -ZW), .0095, G), rod("front", (.062, .752, -.36), (.02, .70, -.235), .0095, G)], mirror="x"),
           *[rod(f"slat{i}", (-.062, .752, z), (.062, .752, z), .0095, G) for i, z in enumerate((-.37, -.50, -.64, -.765))],
           rod("deck", (0, .755, -.37), (0, .755, -.765), .0095, G),
           ball("reflector", [0, .725, -.772], [.04, .045, .022], "#d8382c")]
    # springs under the saddle
    fr += [rod("rail", (0, .875, -.30), (0, .880, -.16), .012, ALU_D),
           grp("springs", [*[grp(f"coil{i}", [cyl("o", [0, 0, 0], .022, .009, ALU, round=.8), cyl("i", [0, 0, 0], .010, .03, ALU, mode="sub")], at=[.038, .857+i*.0125, -.292]) for i in range(4)],
                           rod("core", (.038, .852, -.292), (.038, .90, -.292), .007, ALU_D), rod("cross", (0, .856, -.268), (.038, .852, -.292), .009, ALU_D)], mirror="x")]
    crank, peds, chain = drivetrain(BBy, BBz, G, BLK)
    fr += chain
    fr.append(grp("chainguard", [sector("front", -78, 92, .128, .110, .016, G, (.074, BBy, BBz), .1) if False else spl("g", [(.078, BBy+.112, BBz+.055, .012), (.078, BBy+.128, BBz-.02, .012), (.078, R_W+.088, -.30, .012), (.078, R_W+.064, -ZW+.02, .012)], G),
                                  rod("stay", (.03, .42, -.10), (.078, BBy+.126, BBz-.02), .007, G), rod("stay2", (.05, .39, -.40), (.078, R_W+.079, -.38), .007, G)]))
    # kickstand, folded back along the chain stay
    fr += [rod("stand", (-.052, BBy-.02, BBz-.10), (-.085, .20, -.43), .011, ALU_D), ball("foot", [-.086, .197, -.438], [.035, .022, .05], ALU_D), rod("stand_pin", (0, BBy-.005, BBz-.09), (-.055, BBy-.02, BBz-.10), .012, ALU_D)]
    # ---- steering: fork, stem, bar (all turn)
    ax = lambda t: (head_bot[0]+hdir[0]*t, head_bot[1]+hdir[1]*t)
    hb = []
    cr = ax(-.018)
    hb += [grp("blades", [spl("blade", [(.052, cr[0]-.005, cr[1]+.002, .017), (.055, .52, .415, .0145), (.056, .42, .465, .0125), (.058, R_W, ZW, .012)], G),
                          box("dropout", [.059, R_W, ZW], [.013, .038, .038], GD, round=.5)], mirror="x"),
           box("crown", P(0, cr[0], cr[1]), [.135, .036, .055], GD, round=.45, rotate=[-17, 0, 0]),
           rod("steer", (0, cr[0], cr[1]), (0, ax(.175)[0], ax(.175)[1]), .02, ALU_D),
           cyl("headset_l", P(0, ax(-.003)[0], ax(-.003)[1]), .034, .016, ALU, rotate=[-17.5, 0, 0], round=.3), cyl("headset_u", P(0, ax(.158)[0], ax(.158)[1]), .034, .016, ALU, rotate=[-17.5, 0, 0], round=.3)]
    q = ax(.245)
    hb += [rod("quill", (0, ax(.16)[0], ax(.16)[1]), (0, q[0], q[1]), .016, ALU), rod("reach", (0, q[0], q[1]), (0, q[0]+.012, q[1]+.055), .018, ALU)]
    by, bz = q[0]+.012, q[1]+.055
    bar = [(0, by, bz, .0145), (.07, by+.004, bz+.008, .0135), (.15, by+.045, bz+.012, .013), (.225, by+.058, bz-.035, .013), (.25, by+.055, bz-.10, .013)]
    hb += [grp("bar", [spl("half", bar, ALU)], mirror="x"), cyl("clamp", [0, by, bz], .022, .045, ALU_D, axis="x", round=.3)]
    hb += [grp("lever", [cyl("perch", [.232, by+.057, bz-.05], .019, .022, BLK, rotate=[90, 0, 0], round=.3),
                         spl("blade", [(.232, by+.056, bz-.04, .010), (.248, by+.040, bz-.005, .010), (.262, by+.028, bz-.055, .010), (.268, by+.026, bz-.11, .010)], ALU_D)], mirror="x"),
           spl("cable_f", [(-.225, by+.055, bz-.04, .010), (-.13, by+.02, bz+.09, .010), (-.03, .86, .46, .010), (-.02, .73, .43, .010)], BLK),
           spl("cable_b", [(.225, by+.055, bz-.04, .010), (.12, by+.01, bz+.075, .010), (.035, .86, .38, .010), (0, .79, .32, .010)], BLK),
           grp("bell", [cyl("base", [0, -.012, 0], .012, .02, ALU_D), ball("dome", [0, .006, 0], [.062, .05, .062], ALU), box("cut", [0, -.03, 0], [.1, .052, .1], ALU_D, mode="sub"), ball("top", [0, .03, 0], [.016, .016, .016], ALU_D)], at=[-.085, by+.042, bz+.008])]
    lz = cr[1]+.075
    hb += [rod("lamp_arm", (0, cr[0], cr[1]), (0, cr[0]+.012, lz), .011, ALU_D),
           cyl("lamp", [0, cr[0]+.02, lz+.008], .035, .06, G, axis="z", round=.7), cyl("lens", [0, cr[0]+.02, lz+.042], .028, .012, "#fff1b8", axis="z", round=.4)]
    hb += [sector("guard_f", 45, 165, R_W+.036, R_W+.022, .068, G, (0, R_W, ZW), .1),
           grp("guard_f_wire", [rod("w", (.056, R_W, ZW), (.025, R_W+.35*sn(52), ZW+.35*cs(52)), .0065, ALU_D), rod("u", (.056, R_W, ZW), (.025, R_W+.357*sn(152), ZW+.357*cs(152)), .0065, ALU_D)], mirror="x")]
    # brakes: a calliper arm each side of the rim
    hb.append(grp("brake_f", [rod("arm", (.043, .63, .40), (.028, .575, .452), .010, ALU_D), box("shoe", [.033, .572, .455], [.014, .024, .05], BLK, round=.3)], mirror="x"))
    fr.append(grp("brake_r", [rod("arm", (.046, .64, -.285), (.028, .60, -.36), .010, ALU_D), box("shoe", [.033, .597, -.37], [.014, .024, .05], BLK, round=.3)], mirror="x"))
    grips = [grp("grip", [rod("g", (.246, by+.056, bz-.07), (.256, by+.054, bz-.175), .0205, BLK, .5),
                          *[cyl(f"ring{i}", P(.247+.0027*i, by+.0556-.0006*i, bz-.078-.028*i), .0235, .008, "#1f2226", axis="z", round=.6) for i in range(4)]], mirror="x")]
    s1, w1 = wheel(ZW, .027, spokes=20); s2, w2 = wheel(-ZW, .027, spokes=20)
    about = "Mass: a town bicycle: diamond frame of round tubes with lugs and a curved second tube, raked fork, two spoked wheels. Added: mudguards, carrier, lamp, bell, swept handlebar with grips, levers, cables and brakes, sprung leather saddle, toothed chainring, chain, chain guard, cranks, pedals, folded stand."
    head_axis = [0, .9537, -.3007]
    return about, bike_tags((0, head_bot[0], head_bot[1]), head_axis, (BBy, BBz)), [
        L("Steel", fr, .35, .3), L("Leather_seat", saddle(.918, -.235, "#8a4b24", "#5d2f15"), .5), L("Rubber_grips", grips, .8), L("Plastic_pedals", peds, .6), L("Steel_crank", crank, .35, 1),
        L("Steel_handlebar", hb, .3, .5), L("Rubber_wheel_1", s1, .85), L("Steel_wheel_1", w1, .3, 1), L("Rubber_wheel_2", s2, .85), L("Steel_wheel_2", w2, .3, 1)]

@design("bicycle", "c03")
def bike_mtb():
    O, OD, DK = "#e06a1e", "#a8480f", "#3d4249"
    BBy, BBz = .31, -.09
    seat_top = (.72, -.215); head_top = (.85, .285); head_bot = (.72, .325)
    def tube(n, a, b, r, c=O): return rod(n, (0, a[0], a[1]), (0, b[0], b[1]), r, c, .25)
    fr = [tube("top", (.685, -.205), (.818, .292), .025), tube("down", (BBy, BBz), (.735, .322), .037), tube("seat_tube", (BBy, BBz), seat_top, .027), tube("head", head_bot, head_top, .038),
          tube("top_band", (.738, -.008), (.763, .085), .028, DK), tube("down_band", (.45, .05), (.56, .157), .040, DK),
          cyl("head_cap_l", [0, .722, .325], .045, .025, DK, rotate=[-17, 0, 0], round=.3), cyl("head_cap_u", [0, .848, .286], .045, .025, DK, rotate=[-17, 0, 0], round=.3),
          cyl("bb_shell", [0, BBy, BBz], .046, .105, OD, axis="x", round=.25), cyl("seat_clamp", [0, .722, -.216], .034, .03, DK, round=.3),
          grp("stays", [rod("chain_stay", (.028, BBy, BBz), (.056, R_W, -ZW), .016, O), rod("seat_stay", (.022, .68, -.203), (.056, R_W, -ZW), .013, O),
                        box("dropout", [.056, R_W, -ZW], [.016, .055, .058], OD, round=.35)], mirror="x"),
          cyl("bridge", [0, .545, -.335], .011, .085, O, axis="x"),
          rod("seat_post", (0, .71, -.212), (0, .875, -.256), .0165, ALU), rod("rail", (0, .873, -.295), (0, .878, -.215), .013, ALU_D),
          rod("bottle_cage", (0, .47, .11), (0, .57, .21), .012, DK) if False else ball("boss", [0, .5, .09], [.02, .02, .02], DK)]
    bottle = [grp("bottle", [cyl("b", [0, 0, 0], .034, .14, "#2f8fbf", round=.4), cyl("neck", [0, .082, 0], .019, .03, "#e9eef2", round=.3), cyl("band", [0, 0, 0], .0345, .018, "#e9eef2", mode="seam", blend=.006),
                             grp("cage", [rod("c", (.036, -.06, 0), (.036, .03, 0), .007, DK)], mirror="x")], at=[0, .535, .09], rotate=[44, 0, 0])]
    fr += bottle
    crank, peds, chain = drivetrain(BBy, BBz, O, BLK, -30, .092)
    fr += chain
    fr += [rod("derail_arm", (.062, R_W, -ZW), (.064, .25, -ZW+.012), .012, DK), cyl("jockey", [.064, .235, -ZW+.016], .025, .016, ALU_D, axis="x", round=.3), rod("chain_low", (.064, .21, -ZW+.016), (.058, BBy-.09, BBz-.02), .0055, "#55595f"),
           grp("disc_r", [cyl("d", [0, 0, 0], .08, .006, ALU, axis="x"), cyl("hole", [0, 0, 0], .018, .02, ALU_D, axis="x", mode="sub", repeat=rad(8, .058, "x"))], at=[-.05, R_W, -ZW]) if False else
           grp("caliper_r", [box("c", [-.056, R_W+.078, -ZW+.04], [.03, .048, .055], DK, round=.4), rod("m", (-.052, R_W+.07, -ZW+.04), (-.03, R_W+.09, -ZW+.08), .012, DK)])]
    def disc(z):
        return grp("disc", [cyl("d", [0, 0, 0], .085, .008, "#b9c0c6", axis="x"), cyl("in", [0, 0, 0], .062, .05, ALU_D, axis="x", mode="sub"),
                            grp("holes", [cyl("h", [0, 0, 0], .0085, .05, ALU_D, axis="x", mode="sub")], repeat=rad(12, .0735, "x")),
                            *[rod(f"arm{i}", (0, .02*sn(60*i), .02*cs(60*i)), (0, .068*sn(60*i+32), .068*cs(60*i+32)), .008, ALU_D) for i in range(6)]], at=[-.048, R_W, z])
    # ---- suspension fork, stem, flat bar
    hdir = (.9558, -.294)
    ax = lambda t: (head_bot[0]+hdir[0]*t, head_bot[1]+hdir[1]*t)
    cr = ax(-.035)
    mid = (.56, cr[1]+(cr[0]-.56)*.42)
    hb = [box("crown", P(0, cr[0], cr[1]), [.18, .05, .075], DK, round=.4, rotate=[-17, 0, 0]),
          rod("steer", (0, cr[0], cr[1]), (0, ax(.19)[0], ax(.19)[1]), .022, ALU_D),
          grp("legs", [rod("stanchion", (.068, cr[0], cr[1]), (.068, mid[0], mid[1]), .0165, ALU),
                       rod("slider", (.068, mid[0]+.01, mid[1]-.004), (.068, R_W, ZW), .027, DK, .35), cyl("seal", [.068, mid[0]+.008, mid[1]-.003], .031, .02, O, rotate=[-22, 0, 0], round=.3),
                       box("dropout", [.066, R_W, ZW], [.018, .05, .05], DK, round=.5)], mirror="x"),
          rod("arch", (-.068, .53, .438), (.068, .53, .438), .015, DK),
          box("caliper", [-.066, R_W+.075, ZW-.05], [.03, .05, .055], OD, round=.4)]
    q = ax(.20)
    hb += [cyl("stem_clamp", P(0, q[0], q[1]), .03, .052, DK, rotate=[-17, 0, 0], round=.3), rod("stem", (0, q[0], q[1]), (0, q[0]+.04, q[1]+.085), .022, DK)]
    by, bz = q[0]+.04, q[1]+.085
    hb += [grp("bar", [spl("half", [(0, by, bz, .017), (.08, by, bz, .0155), (.15, by+.028, bz-.008, .014), (.31, by+.036, bz-.045, .0135)], ALU_D)], mirror="x"),
           cyl("clamp", [0, by, bz], .026, .055, O, axis="x", round=.3),
           grp("controls", [box("perch", [.172, by+.03, bz-.012], [.026, .044, .044], BLK, round=.4), spl("blade", [(.175, by+.028, bz, .010), (.20, by+.024, bz+.045, .010), (.265, by+.02, bz+.028, .010), (.305, by+.02, bz+.012, .010)], ALU),
                            box("shifter", [.145, by+.005, bz-.02], [.045, .022, .05], DK, round=.4)], mirror="x"),
           spl("cable_f", [(-.17, by+.04, bz, .010), (-.11, by+.01, bz+.095, .010), (-.11, .76, .47, .010), (-.092, .55, .47, .010), (-.075, R_W+.09, ZW-.05, .010)], BLK),
           spl("cable_b", [(.17, by+.04, bz, .010), (.10, by+.02, bz+.085, .010), (.035, .86, .39, .010), (0, .78, .31, .010)], BLK)]
    grips = [grp("grip", [rod("g", (.228, by+.0325, bz-.0255), (.335, by+.0372, bz-.051), .023, BLK, .4), rod("end", (.328, by+.037, bz-.0495), (.343, by+.0376, bz-.053), .026, O, .3),
                          rod("collar", (.222, by+.032, bz-.024), (.236, by+.033, bz-.027), .027, O, .3)], mirror="x")]
    s1, w1 = wheel(ZW, .037, True, DK, 16); s2, w2 = wheel(-ZW, .037, True, DK, 16)
    w1.append(disc(ZW)); w2.append(disc(-ZW))
    hb.append(sector("fender", 55, 125, R_W+.036, R_W+.022, .075, DK, (0, R_W, ZW), .1))
    hb.append(rod("fender_stay", (0, .62, .42), (0, R_W+.365*sn(78), ZW+.365*cs(78)), .012, DK))
    seat = [grp("saddle", [ball("rear", [0, 0, -.05], [.145, .055, .14], "#2f3136"), ball("mid", [0, .003, .005], [.085, .048, .15], "#2f3136", blend=.03), ball("nose", [0, .006, .09], [.052, .042, .13], "#2f3136", blend=.035),
                           box("under", [0, -.048, 0], [.3, .072, .4], "#1d1f22", mode="sub"), box("stripe", [0, -.003, -.01], [.3, .006, .34], O, mode="seam", blend=.006)], at=[0, .912, -.25], rotate=[-4, 0, 0])]
    about = "Mass: a mountain bicycle: sloping diamond frame with a fat down tube, suspension fork, two knobbed wheels. Added: flat bar with grips, levers and shifters, disc brakes, front fender, water bottle in a cage, chainring, chain and rear mech, cranks, pedals, saddle."
    return about, bike_tags((0, head_bot[0], head_bot[1]), [0, .9558, -.294], (BBy, BBz)), [
        L("Steel", fr, .35, .3), L("Leather_seat", seat, .5), L("Rubber_grips", grips, .8), L("Plastic_pedals", peds, .6), L("Steel_crank", crank, .35, 1),
        L("Steel_handlebar", hb, .3, .5), L("Rubber_wheel_1", s1, .85), L("Steel_wheel_1", w1, .3, 1), L("Rubber_wheel_2", s2, .85), L("Steel_wheel_2", w2, .3, 1)]

# ====================================================================== SAILBOAT
HW, HB_, HD = "#eef1f2", "#1f5f9e", "#d5dade"
TK, TK_L, TK_D, VAR, VAR_D = "#b9854c", "#cf9f66", "#7d5229", "#8f4f27", "#5f3017"
SAIL, SAIL_D, ALUM, WIRE, WIN = "#f6f4ec", "#cfccc0", "#c5ccd2", "#8b939b", "#24405a"

def interp(prof, z):
    if z <= prof[0][1]: return prof[0][0]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z <= z1:
            return r0+(r1-r0)*(z-z0)/(z1-z0)
    return prof[-1][0]

class Hull:
    """A round-bilged hull: a turned body along z, its axis at deck height Yd; the sheer is a long circular arc."""
    def __init__(s, prof, Yd, low, z_low, rise):
        s.prof, s.Yd, s.low, s.z_low = prof, Yd, low, z_low
        d = prof[-1][1]-z_low; s.Rs = (d*d+rise*rise)/(2*rise)
    def sheer(s, z): return s.Yd+s.low+s.Rs-math.sqrt(s.Rs**2-(z-s.z_low)**2)
    def half(s, z, off=0.0):
        r = max(0, interp(s.prof, z)+off); h = s.sheer(z)-s.Yd
        return math.sqrt(max(0, r*r-h*h))
    def body(s, n, c, off=0.0, **k):
        last = len(s.prof)-1
        pr = [[r4(max(0, r+off) if i < last else 0), z] for i, (r, z) in enumerate(s.prof)]
        return lathe(n, [0, s.Yd, 0], pr, c, rotate=[90, 0, 0], **k)
    def above(s, n, c, d=0.0, mode="sub", **k):
        """Everything above sheer+d."""
        return cyl(n, [0, s.Yd+s.low+s.Rs+d, s.z_low], s.Rs, 5, c, axis="x", mode=mode, **k)
    def band(s, n, c, off, d0, d1, inner=None):
        """A strip that follows the sheer, from sheer+d0 to sheer+d1."""
        kids = [s.body("b", c, off), s.above("top", c, d1, "sub"), s.above("bot", c, d0, "intersect")]
        if inner is not None: kids.append(s.body("in", c, inner, mode="sub"))
        return grp(n, kids)

def sail(n, poly, c, axis_a, axis_b, chord, sag, th, roach=None, battens=(), seams=()):
    """A curved sail: poly [(z, y), ...] counter-clockwise; the surface is a cylinder parallel to the luff (axis_a -> axis_b, in (z, y)), bellying to +x."""
    R = (chord*chord/4+sag*sag)/(2*sag)
    dz, dy = axis_b[0]-axis_a[0], axis_b[1]-axis_a[1]; ln = math.hypot(dz, dy); dz, dy = dz/ln, dy/ln
    # unit normal of the luff in the (z, y) plane, pointing to the leech side
    nz, ny = dy, -dz
    if nz > 0: nz, ny = -nz, -ny
    mz = (axis_a[0]+axis_b[0])/2+nz*chord/2; my = (axis_a[1]+axis_b[1])/2+ny*chord/2
    tilt = math.degrees(math.atan2(dz, dy))
    def shell(nm, t, col):
        return grp(nm, [S("cylinder", "o", P(-(R-sag), my, mz), [2*(R+t/2), 9, 2*(R+t/2)], col, rotate=[r4(tilt), 0, 0]),
                        S("cylinder", "i", P(-(R-sag), my, mz), [2*(R-t/2), 10, 2*(R-t/2)], col, rotate=[r4(tilt), 0, 0], mode="sub")])
    clips = keep("clip", poly, c)
    body = [shell("cloth", th, c)]
    for i, y in enumerate(seams):
        body.append(box(f"seam{i}", P(0, y, mz), [2, .016, 5], SAIL_D, mode="seam", blend=.008))
    near_x = box("near", [0, 3, 0], [.9, 8, 8], c, mode="intersect")
    body += clips+(roach or [])+[near_x]
    out = [grp(n, body)]
    for i, y in enumerate(battens):
        out.append(grp(f"{n}_batten{i}", [shell("s", th+.014, SAIL_D), box("strip", P(0, y, mz), [2, .034, 5], SAIL_D, mode="intersect"), *keep("clip", poly, SAIL_D), *(roach or []), {**near_x, "color": SAIL_D}]))
    return out

def arc3(p0, p1, bulge):
    """Circle through p0 and p1 (in (z, y)) bulging `bulge` to the aft side: (z, y, R)."""
    mz, my = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2; dz, dy = p1[0]-p0[0], p1[1]-p0[1]; c = math.hypot(dz, dy)
    nz, ny = dy/c, -dz/c
    if nz > 0: nz, ny = -nz, -ny
    R = c*c/(8*bulge)+bulge/2
    return mz-nz*(R-bulge), my-ny*(R-bulge), R

def boat_tags(layers):
    return tags("sailboat", ["sailing boat", "yacht", "boat"], "ground", layers, setting=["harbour"])

@design("sailboat", "c02")
def sloop():
    h = Hull([[.44, -1.72], [.55, -1.25], [.63, -.55], [.64, .0], [.57, .55], [.43, 1.05], [.26, 1.48], [0, 1.95]], 1.18, -.15, -.35, .15)
    wl = .77
    hull = [grp("topsides", [h.body("hull", HW), h.above("sheer_cut", HW), box("keep", [0, wl+1, 0], [3, 2, 5], HW, mode="intersect")]),
            grp("bottom", [h.body("hull", HB_, -.008), box("keep", [0, wl-1, 0], [3, 2, 5], HB_, mode="intersect")]),
            grp("boot", [h.body("hull", HB_, .004), box("keep", [0, wl+.055, 0], [3, .04, 5], HB_, mode="intersect")]),
            h.band("rub", "#3a4650", .016, -.085, -.045, -.05),
            grp("well", [h.body("in", HD, -.055), h.above("top", HD, -.075, "intersect")], mode="sub")]
    # fin keel with a bulb, and the rudder
    keel = grp("keel", [box("fin", [0, .32, -.05], [.075, .62, .80], HB_, round=.5), *keep("k", [(-.30, -.1), (.02, -.1), (.42, .66), (-.40, .66)], HB_, 3)])
    bulb = grp("bulb", [ball("b", [0, .045, -.12], [.19, .14, .72], HB_), box("flat", [0, -.5, 0], [1, 1, 2], HB_, mode="sub")])
    rudder = grp("rudder", [box("blade", [0, .55, -1.55], [.055, .7, .34], HB_, round=.6), *keep("r", [(-1.68, .22), (-1.46, .22), (-1.34, .95), (-1.70, .95)], HB_, 3)])
    hull += [keel, bulb, rudder]
    deck = [h.band("deck", TK, -.03, -.095, -.052),]
    deck[0]["children"].append(box("plank_seams", [0, 1.1, 0], [.011, .9, 4], TK_D, mode="seam", blend=.006, repeat=lin(13, 1, 1, .095, 0, 0)))
    ck_z0, ck_z1 = -1.45, -.62
    sy = h.sheer(-1.0)
    cockpit_cut = box("cockpit", [0, sy, (ck_z0+ck_z1)/2], [.62, .48, ck_z1-ck_z0], TK_D, mode="sub", round=.05)
    deck.append(cockpit_cut); hull.append({**cockpit_cut, "color": HD})
    deck += [box("cockpit_sole", [0, sy-.245, -1.035], [.66, .04, .86], TK_L, round=.1),
             grp("bench", [box("b", [.235, sy-.14, -1.035], [.17, .17, .86], TK_L, round=.12)], mirror="x"),
             grp("coaming", [box("c", [.33, sy-.005, -1.035], [.045, .13, .90], VAR, round=.35)], mirror="x"),
             box("coam_aft", [0, sy-.01, -1.47], [.70, .10, .045], VAR, round=.35),
             rod("tiller", (0, sy+.04, -1.66), (0, sy+.09, -1.08), .024, VAR_D), rod("rudder_head", (0, sy-.12, -1.66), (0, sy+.05, -1.66), .03, VAR_D)]
    # cabin trunk
    cy0 = h.sheer(.2)-.09
    def trunk(n, c, grow, y0, y1, z0, z1, w, rd=.2):
        return grp(n, [box("b", P(0, (y0+y1)/2, (z0+z1)/2), P(w+2*grow, y1-y0, z1-z0+2*grow), c, round=rd),
                       *keep("t", [(z0-grow-.02, y0-.1), (z1+grow+.22, y0-.1), (z1+grow-.22, y1+.1), (z0-grow+.04, y1+.1)], c, 4)])
    cab_top = cy0+.30
    hull += [trunk("cabin", HW, 0, cy0, cab_top, -.60, .82, .66, .35),
             trunk("cabin_fore", HW, 0, cy0, cy0+.21, .55, 1.12, .44, .4),
             box("roof_step", [0, cab_top, -.02], [.46, .05, .92], HW, round=.45),
             box("companion", [0, cy0+.17, -.60], [.24, .22, .06], HD, mode="sub", round=.08)]
    hull += [grp("win_cut", [box("w", [.33, cy0+.17, z], [.05, .085, ln], HD, round=.7) for z, ln in ((-.30, .30), (.10, .30), (.46, .22))], mode="sub", mirror="x")]
    glass = [grp("win", [box("w", [.303, cy0+.17, z], [.016, .082, ln-.004], WIN, round=.7) for z, ln in ((-.30, .30), (.10, .30), (.46, .22))], mirror="x"),
             box("hatch_glass", [0, cy0+.212, .93], [.20, .016, .17], WIN, round=.3)]
    deck += [box("washboard", [0, cy0+.165, -.585], [.23, .21, .025], VAR, round=.1), box("board_lines", [0, cy0+.165, -.60], [.3, .012, .03], VAR_D, mode="sub", repeat=lin(1, 3, 1, 0, .06, 0)),
             box("sliding_hatch", [0, cab_top+.038, -.36], [.34, .045, .40], VAR, round=.3),
             grp("hand_rail", [rod("r", (.245, cab_top+.05, -.05), (.245, cab_top+.05, .48), .016, VAR),
                               *[rod(f"p{i}", (.245, cab_top-.03, z), (.245, cab_top+.05, z), .015, VAR) for i, z in enumerate((-.03, .21, .46))]], mirror="x")]
    # ---- spars, rigging, hardware
    mz = .24; boom_y = cab_top+.33; top = 4.34
    metal = [rod("mast", (0, cab_top-.1, mz), (0, top, mz), .036, ALUM, .15), box("mast_step", [0, cab_top+.03, mz], [.13, .05, .14], WIRE, round=.4),
             rod("boom", (0, boom_y, mz), (0, boom_y+.04, -1.34), .03, ALUM, .2), box("gooseneck", [0, boom_y, mz-.02], [.05, .07, .09], WIRE, round=.4),
             grp("spreader", [rod("s", (0, 2.9, mz), (.33, 2.87, mz-.06), .016, ALUM)], mirror="x"),
             box("masthead", [0, top, mz-.02], [.06, .05, .13], WIRE, round=.3), rod("aerial", (0, top, mz), (0, top+.12, mz), .017, WIRE),
             rod("forestay", (0, h.sheer(1.86)-.02, 1.86), (0, top-.14, mz+.02), .017, WIRE),
             rod("backstay", (0, h.sheer(-1.68)-.02, -1.68), (0, top, mz-.02), .017, WIRE),
             grp("shrouds", [rod("a", (h.half(mz-.08, -.04), h.sheer(mz-.08)-.04, mz-.10), (.33, 2.87, mz-.06), .017, WIRE), rod("b", (.33, 2.87, mz-.06), (0, top-.2, mz), .017, WIRE),
                             box("chainplate", [h.half(mz-.08, -.04), h.sheer(mz-.08)-.045, mz-.10], [.03, .06, .07], WIRE, round=.4)], mirror="x"),
             rod("sheet", (0, boom_y+.03, -1.10), (0, sy-.02, -1.50), .017, "#d9d2bc"),
             ball("block", [0, boom_y-.02, -1.10], [.05, .07, .07], WIRE)]
    def winch(n, x, y, z):
        return grp(n, [lathe("drum", [0, 0, 0], [[.052, 0], [.052, .012], [.034, .024], [.03, .055], [.04, .07], [.042, .085]], ALUM),
                       cyl("cap", [0, .092, 0], .022, .016, WIRE, round=.3)], at=P(x, y, z))
    metal += [grp("winches", [winch("w", .335, sy+.052, -.80)], mirror="x"), winch("w_roof", .15, cab_top+.01, -.12)]
    def rail(n, zs, hgt, end=None):
        pts = [(h.half(z, -.05), h.sheer(z)-.05, z) for z in zs]
        out = [rod(f"{n}_post{i}", p, (p[0], p[1]+hgt, p[2]), .013, ALUM) for i, p in enumerate(pts)]
        out += [rod(f"{n}_rail{i}", (a[0], a[1]+hgt, a[2]), (b[0], b[1]+hgt, b[2]), .0125, ALUM) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        out += [rod(f"{n}_low{i}", (a[0], a[1]+hgt*.55, a[2]), (b[0], b[1]+hgt*.55, b[2]), .011, ALUM) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        return out
    metal.append(grp("lifelines", rail("pulpit", (1.25, 1.55, 1.82), .26)+rail("side", (-1.66, -1.2, -.55, .12, .70, 1.25), .24), mirror="x"))
    zf = 1.82; metal += [rod("pulpit_front", (-h.half(zf, -.05), h.sheer(zf)+.21, zf), (h.half(zf, -.05), h.sheer(zf)+.21, zf), .0125, ALUM),
                         rod("pushpit", (-h.half(-1.66, -.05), h.sheer(-1.66)+.19, -1.66), (h.half(-1.66, -.05), h.sheer(-1.66)+.19, -1.66), .0125, ALUM),
                         box("anchor_roller", [0, h.sheer(1.86)-.04, 1.86], [.09, .045, .16], WIRE, round=.4),
                         grp("cleat", [box("c", [.30, h.sheer(1.2)-.035, 1.2], [.035, .04, .12], WIRE, round=.7)], mirror="x"),
                         grp("cleat_aft", [box("c", [.34, h.sheer(-1.55)-.035, -1.55], [.035, .04, .12], WIRE, round=.7)], mirror="x")]
    # ---- sails
    head, clew = (mz-.035, top-.22), (-1.26, boom_y+.09)
    lz, ly_, lR = arc3(clew, head, .17)
    roach = [cyl("roach", [0, ly_, lz], lR, 2, SAIL, axis="x", mode="intersect")]
    mpoly = [(mz-.028, boom_y+.035), (mz-.028, head[1]+.05), (head[0]-.10, head[1]+.05), (-1.55, clew[1])]
    cv = sail("mainsail", mpoly, SAIL, (mz, boom_y), (mz, top), mz+1.26, .11, .022, roach, battens=(2.15, 2.7, 3.25), seams=(1.85, 2.4, 2.95, 3.5))
    tack, jhead, jclew = (1.76, h.sheer(1.76)+.13), (mz+.19, top-.55), (.40, boom_y-.06)
    jpoly = [jclew, tack, jhead]
    # counter-clockwise in (z, y)
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(jpoly, jpoly[1:]+jpoly[:1]))
    if area < 0: jpoly = jpoly[::-1]
    dz, dy = jhead[0]-tack[0], jhead[1]-tack[1]; chord = abs((jclew[0]-tack[0])*dy-(jclew[1]-tack[1])*dz)/math.hypot(dz, dy)
    cv += sail("jib", jpoly, SAIL, tack, jhead, chord, .13, .022, seams=(1.9, 2.45, 3.0, 3.55))
    cv += [grp("sail_slides", [box("s", [0, 0, 0], [.03, .05, .05], SAIL_D, round=.4)], at=[0, (boom_y+head[1])/2, mz-.033], repeat=lin(1, 8, 1, 0, .34, 0))]
    metal += [rod("jib_sheet", (0.0, jclew[1], jclew[0]), (.30, sy-.0, -.75), .016, "#d9d2bc"), rod("jib_tack", (0, tack[1], tack[0]), (0, h.sheer(1.84)-.03, 1.84), .018, WIRE),
              rod("jib_head", (0, jhead[1], jhead[0]), (0, top-.14, mz+.02), .017, WIRE)]
    about = "Mass: a fibreglass-style sloop: a round-bilged hull with rising sheer and flat transom, fin keel with ballast bulb, rudder. Cut: cockpit, deck well, cabin windows, companionway. Added: planked wooden deck, two-step cabin, coamings, tiller, winches, rails, mast with spreaders and stays, boom, full mainsail with battens and jib."
    ly = {"Wood_hull": M("lumber", "painted", hollow=True), "Wood": M("lumber"), "Metal": M("aluminium"), "Clear_glass": M("clear_glass"), "Canvas": M("canvas")}
    return about, boat_tags(ly), [L("Wood_hull", hull, .35), L("Wood", deck, .65), L("Metal", metal, .3, 1), L("Clear_glass", glass, .05), L("Canvas", cv, .9)]

@design("sailboat", "c03")
def cutter():
    """A wooden gaff cutter with a long keel, bowsprit and tan sails."""
    h = Hull([[.46, -1.45], [.59, -1.05], [.68, -.4], [.69, .1], [.62, .6], [.47, 1.05], [.26, 1.42], [0, 1.68]], 1.19, -.22, -.3, .22)
    TAN, TAN_D = "#c4603a", "#8e3f22"
    CREAM, GRN, RED_ = "#efe4c8", "#22604f", "#a8382a"
    wl = .72
    planks = lambda: [h.above(f"strake{i}", VAR_D, -d, "seam", blend=.014) for i, d in enumerate((.19, .29))]
    hull = [grp("topsides", [h.body("hull", GRN), h.above("sheer_cut", GRN), box("keep", [0, wl+1, 0], [3, 2, 5], GRN, mode="intersect"), *planks()]),
            grp("bottom", [h.body("hull", RED_, -.006), box("keep", [0, wl-1, 0], [3, 2, 5], RED_, mode="intersect"), box("plank", [0, .50, 0], [3, .012, 5], "#7a241b", mode="seam", blend=.012)]),
            grp("boot", [h.body("hull", CREAM, .008), box("keep", [0, wl+.008, 0], [3, .055, 5], CREAM, mode="intersect")]),
            h.band("sheer_strake", CREAM, .012, -.135, -.035, -.05),
            grp("well", [h.body("in", VAR, -.06), h.above("top", VAR, -.09, "intersect")], mode="sub")]
    keel = grp("keel", [box("k", [0, .32, -.2], [.12, .66, 2.9], RED_, round=.25), *keep("k", [(-1.30, 0), (.55, 0), (1.40, .94), (-1.45, .80)], RED_, 5)])
    rudder = grp("rudder", [box("blade", [0, .55, -1.55], [.07, 1.1, .34], RED_, round=.3), *keep("r", [(-1.66, .05), (-1.34, .05), (-1.46, 1.0), (-1.70, 1.0)], RED_, 4)])
    hull += [keel, rudder]
    wood = [h.band("deck", TK_L, -.035, -.11, -.062), h.band("cap_rail", VAR, .022, -.035, .028, -.065)]
    wood[0]["children"].append(box("plank_seams", [0, 1.1, 0], [.012, .9, 4], TK_D, mode="seam", blend=.007, repeat=lin(13, 1, 1, .105, 0, 0)))
    sy = h.sheer(-.85)
    cut = box("cockpit", [0, sy, -.92], [.64, .52, .72], VAR_D, mode="sub", round=.06)
    wood.append(cut); hull.append({**cut})
    wood += [box("sole", [0, sy-.27, -.92], [.68, .04, .76], TK, round=.1), grp("bench", [box("b", [.245, sy-.16, -.92], [.17, .19, .74], TK, round=.12)], mirror="x"),
             grp("coaming", [box("c", [.34, sy-.015, -.90], [.05, .14, .82], VAR, round=.35)], mirror="x"), box("coam_aft", [0, sy-.02, -1.30], [.72, .11, .05], VAR, round=.35),
             rod("tiller", (0, sy+.07, -1.60), (0, sy+.13, -.98), .028, VAR_D), rod("rudder_head", (0, .95, -1.55), (0, sy+.10, -1.60), .04, VAR_D)]
    cy0 = h.sheer(.0)-.11
    # deckhouse with an arched roof
    wood += [grp("house", [box("b", [0, cy0+.13, -.12], [.66, .28, .86], VAR, round=.08), box("panel", [.335, cy0+.13, -.12], [.02, .17, .74], VAR_D, mode="sub", mirror="x", round=.1),
                           *[box(f"port_cut{i}", [.31, cy0+.145, z], [.08, .09, .11], VAR_D, mode="sub", mirror="x", round=.9) for i, z in enumerate((-.33, -.12, .09))]]),
             grp("roof", [cyl("o", [0, cy0+.27-.62+.09, -.12], .62, .96, CREAM, axis="z", round=.04), box("keep", [0, cy0+.45, -.12], [.76, .36, 1.1], CREAM, mode="intersect")]),
             box("hatch", [0, cy0+.37, -.34], [.30, .05, .32], VAR, round=.3), box("door", [0, cy0+.12, -.555], [.22, .21, .025], TK, round=.1),
             box("door_line", [0, cy0+.12, -.57], [.012, .2, .03], VAR_D, mode="sub"),
             box("fore_hatch", [0, h.sheer(.9)-.05, .9], [.30, .09, .30], VAR, round=.25)]
    glass = [grp("ports", [ball(f"g{i}", [.318, cy0+.145, z], [.025, .085, .105], WIN) for i, z in enumerate((-.33, -.12, .09))], mirror="x")]
    metal = [grp("port_rims", [grp(f"r{i}", [cyl("o", [0, 0, 0], .066, .024, "#c9a24a", axis="x", round=.5), cyl("i", [0, 0, 0], .042, .1, "#c9a24a", axis="x", mode="sub")], at=[.33, cy0+.145, z]) for i, z in enumerate((-.33, -.12, .09))], mirror="x")]
    mz = .38; deck_y = h.sheer(mz)-.07
    boom_y = cy0+.66; top = 4.50
    wood += [rod("mast", (0, deck_y-.1, mz), (0, top, mz), .045, TK_L, .1), cyl("mast_partner", [0, deck_y+.02, mz], .085, .06, VAR, round=.3), ball("truck", [0, top+.01, mz], [.11, .07, .11], VAR),
             rod("boom", (0, boom_y, mz), (0, boom_y+.07, -1.68), .034, TK_L), rod("gaff", (0, 3.12, mz-.02), (0, 4.20, -.93), .03, TK_L),
             rod("bowsprit", (0, h.sheer(1.35)-.0, 1.15), (0, h.sheer(1.62)+.15, 2.40), .034, TK_L),
             box("sprit_bitts", [0, h.sheer(1.2)-.02, 1.2], [.13, .12, .08], VAR, round=.25),
             grp("bands", [cyl(f"b{y}", [0, y, mz], .054, .05, VAR_D, round=.3) for y in (boom_y, 3.12, 4.30)])]
    stay = "#4c4a45"; tip = (0, h.sheer(1.62)+.15, 2.38)
    metal += [rod("forestay", (0, h.sheer(1.62)-.03, 1.60), (0, 3.62, mz+.03), .017, stay), rod("jibstay", tip, (0, 4.34, mz+.02), .017, stay), rod("bobstay", (0, 1.06, 1.48), tip, .013, stay),
              grp("shrouds", [rod("a", (h.half(mz-.1, -.02), h.sheer(mz-.1)-.03, mz-.12), (0, 4.05, mz), .017, stay), rod("b", (h.half(mz-.32, -.02), h.sheer(mz-.32)-.03, mz-.36), (0, 3.55, mz), .017, stay),
                              box("plate", [h.half(mz-.2, -.02), h.sheer(mz-.2)-.06, mz-.24], [.035, .09, .34], stay, round=.3),
                              ball("eye1", [h.half(mz-.1, -.02), h.sheer(mz-.1)+.05, mz-.11], [.06, .08, .06], VAR_D)], mirror="x"),
              rod("peak_halyard", (0, 3.78, -.50), (0, 4.40, mz), .017, "#d8cda8"), rod("sheet", (0, boom_y+.02, -1.45), (0, sy-.02, -1.34), .018, "#d8cda8"),
              ball("block", [0, boom_y-.03, -1.45], [.06, .085, .085], VAR_D),
              grp("cleat", [box("c", [.34, h.sheer(1.05)-.045, 1.05], [.04, .045, .13], "#c9a24a", round=.7)], mirror="x"),
              grp("cleat_aft", [box("c", [.34, h.sheer(-1.38)-.045, -1.38], [.04, .045, .13], "#c9a24a", round=.7)], mirror="x")]
    def ccw(p):
        return p if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1])) > 0 else p[::-1]
    def chord_of(tack, head, clew):
        dz, dy = head[0]-tack[0], head[1]-tack[1]; return abs((clew[0]-tack[0])*dy-(clew[1]-tack[1])*dz)/math.hypot(dz, dy)
    def recolor(x):
        if "children" in x: return {**x, "children": [recolor(q) for q in x["children"]]}
        return {**x, "color": TAN if x["color"] == SAIL else TAN_D if x["color"] == SAIL_D else x["color"]}
    mp = ccw([(mz-.04, boom_y+.04), (mz-.04, 3.10), (-.90, 4.17), (-1.62, boom_y+.10)])
    cv = sail("mainsail", mp, SAIL, (mz, boom_y), (mz, top), mz+1.62, .13, .024, seams=(1.85, 2.30, 2.75, 3.20, 3.65))
    # jib on the bowsprit and staysail on the forestay
    for n, tack, head, clew, sg in (("jib", (2.22, tip[1]+.17), (.66, 4.02), (.86, 1.78), .10), ("staysail", (1.54, h.sheer(1.54)+.14), (mz+.20, 3.28), (mz+.0, boom_y-.0), .09)):
        cv += sail(n, ccw([tack, head, clew]), SAIL, tack, head, chord_of(tack, head, clew), sg, .024, seams=(1.9, 2.4, 2.9, 3.4))
        metal += [rod(f"{n}_tack", (0, tack[1], tack[0]), (0, tack[1]-.19, tack[0]+.06), .018, stay), rod(f"{n}_sheet", (0, clew[1], clew[0]), (.32, h.sheer(-.6)-.02, -.55), .017, "#d8cda8")]
    cv = [recolor(x) for x in cv]
    cv.append(grp("lacing", [cyl("o", [0, 0, 0], .062, .028, "#d8cda8", round=.6), cyl("i", [0, 0, 0], .043, .1, "#d8cda8", mode="sub")], at=[0, (boom_y+3.0)/2, mz], repeat=lin(1, 8, 1, 0, .24, 0)))
    wood.append(grp("pennant", [box("p", [0, top-.08, mz-.2], [.022, .16, .40], RED_), *keep("p", [(mz, top-.16), (mz, top), (mz-.40, top-.08)], RED_, 3)]))
    about = "Mass: a small wooden gaff cutter: a planked round hull on a long straight keel she stands on, outboard rudder. Cut: cockpit, deck well, deckhouse panels and portholes, plank seams. Added: capping rail, laid deck, arched-roof deckhouse with brass ports, bowsprit, mast, boom, gaff, rigging, three tan sails."
    ly = {"Wood_hull": M("lumber", "painted", hollow=True), "Wood": M("lumber"), "Metal": M("iron"), "Clear_glass": M("clear_glass"), "Canvas": M("canvas")}
    return about, boat_tags(ly), [L("Wood_hull", hull, .5), L("Wood", wood, .65), L("Metal", metal, .45, 1), L("Clear_glass", glass, .05), L("Canvas", cv, .9)]

def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
if __name__ == "__main__":
    for t in (sys.argv[1:] or FUN):
        t, _, only = t.partition(":")
        for c, fn in FUN[t].items():
            if only and c != only: continue
            about, tg, layers = fn()
            json.dump({"about": about, "tags": tg, "layers": layers}, open(ROOT / DIRS[t] / "candidates" / f"{c}.json", "w"), indent=1)
            print(t, c, sum(count(s) for l in layers for s in l["shapes"]), "shapes")
