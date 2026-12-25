"""REDO12: repairs (motorcycle, sun, newspaper, chocolate_bar, jet) and new ruby ... juice.
Usage: python tools/designs/redo12.py [type[:cNN] ...]   (writes candidates/cNN.json)"""
import itertools, json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from redo10 import P, r4, sn, cs, rod, spl, plane, poly, rrect

DIRS = {"motorcycle": "vehicles/props/vehicles/motorcycle", "sun": "everyday/props/nature/sun",
        "newspaper": "everyday/props/household/newspaper", "chocolate_bar": "food/props/food/chocolate_bar",
        "jet": "vehicles/props/vehicles/jet", "ruby": "everyday/props/nature/ruby", "daisy": "everyday/props/nature/daisy",
        "mountain": "everyday/props/nature/mountain", "rainbow": "everyday/props/nature/rainbow",
        "island": "everyday/props/nature/island", "magic_wand": "everyday/props/toys/magic_wand",
        "paintbrush": "everyday/props/tools/paintbrush", "toast": "food/props/food/toast",
        "rice_bowl": "food/props/food/rice_bowl", "juice": "food/props/food/juice"}
FUN = {}
def design(t, c):
    def f(fn): FUN.setdefault(t, {})[c] = fn; return fn
    return f
def load(t, c): return json.loads((ROOT / DIRS[t] / "candidates" / f"{c}.json").read_text(encoding="utf-8"))
def old(t):
    d = json.loads((ROOT / DIRS[t] / "meta.json").read_text(encoding="utf-8"))["tags"]
    d.pop("scale", None); return d
def find(shapes, name):
    for s in shapes:
        if s["name"] == name: return s
        f = find(s.get("children", []), name)
        if f: return f
def V(*a): return [float(x) for x in a]
def add(a, b): return [x+y for x, y in zip(a, b)]
def mul(a, s): return [x*s for x in a]
def dif(a, b): return [x-y for x, y in zip(a, b)]
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def crs(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def nrm(a):
    l = math.sqrt(dot(a, a)) or 1; return [x/l for x in a]
def aim(n):
    """rotate that turns local +Z onto n."""
    x, y, z = nrm(n)
    return P(-math.degrees(math.asin(max(-1, min(1, y)))), math.degrees(math.atan2(x, z)), 0)

def hull(n, pts, col, shade=None, extra=(), **k):
    """Convex solid through pts: a box clipped by one plane per face. shade(normal, i) may give each face its colour."""
    faces, seen = [], []
    cen = mul([sum(p[i] for p in pts) for i in range(3)], 1/len(pts))
    for a, b, c in itertools.combinations(pts, 3):
        m = crs(dif(b, a), dif(c, a))
        if dot(m, m) < 1e-16: continue
        m = nrm(m)
        if dot(m, dif(a, cen)) < 0: m = mul(m, -1)
        d = dot(m, a)
        if any(dot(m, s[0]) > .9995 and abs(d-s[1]) < 1e-3*(1+abs(d)) for s in seen): continue
        if max(dot(m, p) for p in pts) > d+1e-6: continue
        seen.append((m, d)); faces.append((m, a))
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    ext = [h-l for h, l in zip(hi, lo)]; big = 3*max(ext)
    kids = [box("body", P(*[(l+h)/2 for l, h in zip(lo, hi)]), P(*ext), col)]
    for i, (m, a) in enumerate(faces):
        kids.append(plane(f"face{i}", m, a, shade(m, i) if shade else col, big))
    return grp(n, kids + list(extra), **k)

# ============================================================== MOTORCYCLE
@design("motorcycle", "c04")
def motorcycle():
    s = load("motorcycle", "c03")
    RY, ZF = .315, .71
    hb = next(l for l in s["layers"] if l["name"] == "Steel_handlebar")["shapes"]
    RED, RED_D, FRAME = "#d32a25", "#9d1b19", "#2a2c31"
    def cut_at(n, ang, sign):
        a = math.radians(ang)
        return plane(n, (0, -sign*math.cos(a), sign*math.sin(a)), (0, RY, ZF), RED, 3)
    Ri, Ro = RY+.016, RY+.038
    f = find(hb, "fender")
    f["children"] = [grp("shell", [cyl("o", [0, RY, ZF], Ro, .128, RED, axis="x", round=.12), cyl("i", [0, RY, ZF], Ri, .4, RED_D, axis="x", mode="sub")]),
                     cut_at("front_end", 52, 1), cut_at("rear_end", 158, -1),
                     cyl("rib_l", [.034, RY, ZF], Ro+.002, .006, RED_D, axis="x", mode="seam", blend=.004),
                     cyl("rib_r", [-.034, RY, ZF], Ro+.002, .006, RED_D, axis="x", mode="seam", blend=.004)]
    a = math.radians(122)
    end = (.056, RY+(Ri+.01)*math.sin(a), ZF+(Ri+.01)*math.cos(a))
    stay = find(hb, "fender_stay"); stay["from"] = P(.096, .47, .71-(.47-RY)*.555); stay["to"] = P(*end); stay["radius"] = .011
    st_ = find(hb, "mirror_stem"); st_["radius"] = .0125; st_["to"] = P(.315, 1.212, .298)
    glass = find(hb, "mirror")["children"][2]; glass["size"] = [.108, .06, .022]
    s["about"] += " Front mudguard: a concentric shell 16 mm clear of the tyre, stayed to the fork legs."
    return s["about"], s["tags"], s["layers"]

# ===================================================================== SUN
@design("sun", "c03")
def sun():
    s = load("sun", "c02")
    RAY, RAY_L = "#f0a51c", "#ffc43a"
    R = .285; Q = .4                      # rays drawn 2.5 times large, so that their points can be fine
    rays = find(s["layers"][0]["shapes"], "rays")
    out = []
    for i in range(12):
        long_ = i % 2 == 1; bend = 1 if i % 2 else -1
        r1 = .64 if long_ else .55
        y0 = R-.045
        path = [(off*bend*(1 if long_ else .85), y0+(r1-y0)*u, rr) for u, off, rr in ((0, 0, .078), (.25, .042, .060), (.50, .012, .042), (.74, -.034, .025), (1.0, .016, .0045))]
        # half thickness falls from .040 at the root to .004 at the point
        za, zb = (y0+.05, .040), (r1+.004, .0035)
        def wedge(n, sg):
            m = (0, (za[1]-zb[1]), sg*(zb[0]-za[0]))
            return plane(n, m, (0, za[0]/Q, sg*za[1]/Q), RAY, 6)
        blade = [spl("blade", [(x/Q, y/Q, 0, max(.0105, r/Q)) for x, y, r in path], RAY), wedge("face_f", 1), wedge("face_b", -1)]
        ridge = [spl(f"ridge{j}", [(x/Q, y/Q, sg*(za[1]+(zb[1]-za[1])*min(1, max(0, (y-za[0])/(zb[0]-za[0]))))*.62/Q, max(.0105, r*.30/Q)) for x, y, r in path[:4]], RAY_L, blend=.03)
                 for j, sg in enumerate((1, -1))]
        out.append(grp(f"ray{i}", [grp("small", [grp("flat", blade), *ridge], size=Q)], rotate=[0, 0, i*30]))
    rays["children"] = out
    s["about"] += " Every ray tapers in width and in thickness to a soft point."
    return s["about"], s["tags"], s["layers"]

# ================================================================ NEWSPAPER
@design("newspaper", "c03")
def newspaper():
    PAPER, PAPER_D, PAPER_L, INK, GREY, PALE, DARK = "#e8e5dc", "#cbc7ba", "#f3f1ea", "#55575c", "#85878c", "#b4b5b7", "#34363b"
    W = .372
    ZF, ZB = .128, -.150                  # fold, open edge
    PITCH, TH = .0042, .0030
    def sm(u): u = min(1, max(0, u)); return u*u*(3-2*u)
    def wave(z): return .0075*math.sin(2*math.pi*(z-.035)/.21)*sm((ZF-z)/.07)
    N = 4
    yc = (N-.5)*PITCH+TH/2+.0078          # middle of the fold
    def y_of(k, up, z):
        """Height of leaf k (0 innermost) above or below the fold's middle at z."""
        r = (k+.5)*PITCH
        fan = sm((.01-z)/(.01-ZB))**2
        lift = (k*.0036+.001)*fan if up else -(k*.0004)*fan
        squeeze = 1-.12*sm((ZF-z)/.12)     # pages lie closer than the bend
        return yc+(r*squeeze if up else -r*squeeze)+wave(z)+lift
    def strip(n, zs, fy, x, w, th, c, **k):
        kids = []
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            ya, yb = fy(a), fy(b)
            ang = math.degrees(math.atan2(yb-ya, b-a))
            kids.append(box(f"{n}{i}", P(x, (ya+yb)/2, (a+b)/2), P(w, th, math.hypot(b-a, yb-ya)+th*.45), c, rotate=[r4(-ang), 0, 0], round=.3, blend=.0006))
        return grp(n, kids, **k)
    def span(a, b, n): return [a+(b-a)*i/n for i in range(n+1)]
    rnd = random.Random(3)
    k = []
    for leaf in range(N):
        r = (leaf+.5)*PITCH
        for up in (True, False):
            z_end = ZB+rnd.uniform(-.004, .010)+(0 if up else .006)
            w = W-rnd.uniform(0, .009)
            c = PAPER if (leaf+up) % 2 else PAPER_L
            k.append(strip(f"leaf{leaf}{'u' if up else 'd'}", span(z_end, ZF, 16), lambda z: y_of(leaf, up, z), rnd.uniform(-.003, .003), w, TH, c))
        # the round bend joining the two halves
        k.append(grp(f"bend{leaf}", [cyl("o", [0, yc, ZF], r+TH/2, W-.004-leaf*.001, PAPER if leaf % 2 else PAPER_L, axis="x"),
                                     cyl("i", [0, yc, ZF], max(.0006, r-TH/2), W+.1, PAPER_D, axis="x", mode="sub"),
                                     box("front", [0, yc, ZF+.05], [W+.1, .12, .1], PAPER, mode="intersect")]))
    # the pages' inner body, drawn in from the edges: holds the leaves together
    zs = span(ZB+.045, ZF+.001, 12)
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        zm = (a+b)/2
        hi, lo = y_of(N-1, True, zm), y_of(N-1, False, zm)
        k.append(box(f"core{i}", P(0, (hi+lo)/2, zm), P(W-.034, hi-lo-.001, b-a+.002), PAPER_D))
    # print, lying on the top leaf and following its wave
    top = lambda z: y_of(N-1, True, z)+TH/2+.0001
    def bar(n, x0, x1, z, h, c, t=.0011):
        a, b = z-h/2, z+h/2
        return strip(n, span(a, b, max(1, int(h/.012))), top, (x0+x1)/2, x1-x0, t, c)
    L0, R0 = -W/2+.022, W/2-.024
    ink = [bar("mast", L0+.02, R0-.02, -.108, .019, DARK, .0015), bar("ear_l", L0, L0+.012, -.108, .019, GREY), bar("ear_r", R0-.012, R0, -.108, .019, GREY),
           bar("rule_top", L0, R0, -.092, .0024, INK), bar("headline", L0, R0-.085, -.076, .012, INK, .0015), bar("subhead", L0, R0-.12, -.062, .0055, GREY),
           bar("side_head", R0-.070, R0, -.075, .009, INK)]
    px0, px1, pz0, pz1 = L0, L0+.19, -.050, .034
    ink.append(bar("frame", px0, px1, (pz0+pz1)/2, pz1-pz0, PALE, .0009))
    for i in range(7):                    # hills and sun in the picture, as stepped bars
        h0 = .010+.007*i
        ink.append(bar(f"hill{i}", px0+.008+h0*.55, px0+.125-h0*.55, pz1-.004-.0055*i-.003, .0058, GREY, .0017))
        if i < 5: ink.append(bar(f"hill_b{i}", px0+.095+h0*.6, px1-.008-h0*.6, pz1-.004-.0055*i-.003, .0058, INK, .0022))
    ink.append(cyl("sun", P(px1-.038, top(pz0+.018), pz0+.018), .010, .0022, PAPER_L))
    ink.append(bar("caption", px0, px1-.03, pz1+.008, .0035, GREY))
    def column(n, x0, x1, z0, z1, seed):
        r = random.Random(seed); z, i, out = z0, 0, []
        while z <= z1:
            short = r.random() < .15
            out.append(bar(f"{n}{i}", x0, x1-(x1-x0)*r.uniform(.3, .6) if short else x1-r.uniform(0, .004), z, .0030, GREY))
            z += .0105 if short else .0068; i += 1
        return out
    a = px1+.010; b = (a+R0)/2
    ink += column("side_a", a, b-.004, -.060, .040, 3)+column("side_b", b+.004, R0, -.060, .040, 4)
    w3 = (R0-L0-.016)/3
    for i in range(3):
        x0 = L0+i*(w3+.008)
        if i == 1:
            ink.append(bar("small_photo", x0, x0+w3, .066, .030, PALE))
            ink.append(bar("small_dark", x0+.012, x0+w3*.55, .069, .018, GREY, .0017))
            ink += column(f"col{i}", x0, x0+w3, .088, .112, 11)
        else:
            ink.append(bar(f"cross{i}", x0, x0+w3*.8, .052, .0065, INK))
            ink += column(f"col{i}", x0, x0+w3, .064, .112, 10+i)
    k += ink
    # settle: lowest point of the under side on y = 0
    low = min(y_of(N-1, False, z)-TH/2 for z in span(ZB, ZF, 80))
    about = "Mass: a newspaper folded once: four pairs of leaves, each a thin sheet waving gently and joined by its own round bend at the fold. The leaves fan a little at the open edge. Added: masthead, rules, headlines, a picture and columns of grey lines that follow the wave."
    return about, old("newspaper"), [L("Paper", [grp("paper", k, at=[0, r4(-low), .004])], .92)]

# ============================================================ CHOCOLATE BAR
@design("chocolate_bar", "c03")
def chocolate_bar():
    s = load("chocolate_bar", "c02")
    FO, FO_L, FO_D = "#e2e7ee", "#f6f9fc", "#bcc4ce"
    Q = .1                                # foil drawn ten times large
    def U(*p): return P(*[q/Q for q in p])
    def flap(n, pts, c, th=.0036, blend=.03, lift=.0018):
        """A folded-back lobe of foil: a sheet with a rounded outline and a soft belly, so that its two slopes catch the light differently."""
        for _ in range(2):                       # cut the corners round
            pts = [tuple(a+(b-a)*u for a, b in zip(p, q)) for p, q in zip(pts, pts[1:]+pts[:1]) for u in (.25, .75)]
        pts = pts[::2] + []
        cen = [sum(p[i] for p in pts)/len(pts) for i in range(3)]
        top = [U(*p) for p in pts]+[U(cen[0], cen[1]+lift, cen[2])]
        bot = [U(p[0], p[1]-th, p[2]) for p in pts]
        sheet_ = hull("sheet", top+bot, c, lambda m, i: (c, FO_L, c, FO_D, FO_L)[i % 5] if m[1] > .5 else c)
        for f in sheet_["children"][1:]: f["blend"] = .014
        return grp(n, [sheet_], blend=blend)
    def roll(n, pts, c, blend=.035): return spl(n, [(x/Q, y/Q, z/Q, r/Q) for x, y, z, r in pts], c, blend=blend)
    k = [box("bed", U(0, .0018, .006), U(.094, .0036, .078), FO, round=.4)]
    # the collar: one thick soft roll lying round the paper's mouth, up one side, over the top and down the other
    k.append(roll("collar", [(-.0515, .0035, .030, .0030), (-.0525, .016, .027, .0036), (-.049, .0285, .024, .0042), (-.033, .0315, .019, .0036), (-.015, .0275, .024, .0032),
                             (.002, .0262, .027, .0030), (.019, .0292, .021, .0036), (.036, .0318, .019, .0042), (.050, .028, .025, .0040), (.0525, .015, .029, .0034), (.0515, .0035, .032, .0030)], FO, .025))
    k.append(box("throat", U(0, .022, .032), U(.092, .010, .014), FO_D, round=.3, blend=.02))
    for sg in (-1, 1):
        nm = "r" if sg > 0 else "l"
        # foil still standing up round the bar, its rim turned outwards
        k.append(box(f"wall_{nm}", U(sg*.0470, .0090, .010), U(.0044, .018, .040), FO, round=.7, blend=.035))
        k.append(roll(f"rim_{nm}", [(sg*.0478, .0130, -.012, .0022), (sg*.0495, .0185, .002, .0030), (sg*.0505, .0200, .016, .0034), (sg*.0515, .0235, .028, .0034)], FO_L))
    # broad lobes folded back off the chocolate: two over the wrapper in a V, two falling beside the bar
    k += [flap("back_l", [(.000, .0318, .030), (-.012, .0326, .052), (-.040, .0340, .060), (-.060, .0322, .046), (-.064, .0285, .012), (-.040, .0312, .010)], FO, th=.0042),
          flap("back_r", [(-.006, .0314, .028), (.036, .0318, .008), (.062, .0280, .012), (.062, .0330, .040), (.038, .0345, .056), (.012, .0328, .048)], FO, th=.0042),
          flap("side_l", [(-.049, .0270, .032), (-.049, .0200, -.022), (-.066, .0070, -.028), (-.078, .0045, .000), (-.068, .0140, .034)], FO, th=.0040),
          flap("side_r", [(.049, .0260, .030), (.064, .0140, .032), (.076, .0045, .006), (.066, .0050, -.016), (.049, .0200, -.010)], FO, th=.0040)]
    for i, (x, y, z, a, l) in enumerate(((-.040, .0332, .022, 40, .018), (-.008, .0285, .027, -55, .012), (.030, .0338, .020, 65, .016), (-.0535, .019, .028, 100, .014), (.0535, .018, .030, 75, .014))):
        k.append(grp(f"crease{i}", [ball("c", [0, 0, 0], U(l, .0034, .0035), FO_D, rotate=[0, a, 0])], at=U(x, y+.0012, z), mode="sub", blend=.014))
    k.append(box("floor", U(0, -.02, 0), U(.4, .04, .4), FO, mode="sub"))
    foil = next(l for l in s["layers"] if l["name"] == "Aluminium")
    foil["shapes"] = [grp("foil", [grp("at_size", k, size=Q)])]
    foil["roughness"] = .32; foil["metallic"] = .75
    s["about"] = "Mass: a slab of bevelled squares, a paper sleeve and a collar of crumpled foil. Cut: a bite with tooth scallops, the sleeve's mouth and folds, soft dents in the foil. Added: a thick soft foil roll lying round the sleeve's mouth, foil turned down beside the bar and broad rounded lobes folded back."
    return s["about"], s["tags"], s["layers"]

# ====================================================================== JET
@design("jet", "c03")
def jet():
    s = load("jet", "c02")
    st = json.loads((ROOT / DIRS["jet"] / "status.json").read_text())["c02"]["dims"]
    K = r4(15.0/max(st))
    for l in s["layers"]:
        l["shapes"] = [grp("to_size", l["shapes"], size=K)]
    t = s["tags"]
    for p in t.get("parts", {}).values():
        if "pivot" in p: p["pivot"] = P(*[q*K for q in p["pivot"]])
    for so in t.get("sockets", {}).values():
        so["at"] = P(*[q*K for q in so["at"]])
        if "size" in so: so["size"] = r4(so["size"]*K)
    s["about"] += " Built at 15 m."
    return s["about"], t, s["layers"]

# ====================================================================== RUBY
@design("ruby", "c02")
def ruby():
    # a cushion-cut stone, drawn in centimetres: 1.5 wide, table up, on a small flat culet
    A, B = .75, .63
    def outline(f, n, off=0.0):
        out = []
        for i in range(n):
            t = 2*math.pi*(i+off)/n; c, s_ = math.cos(t), math.sin(t); e = 2/2.9
            out.append((A*f*math.copysign(abs(c)**e, c), B*f*math.copysign(abs(s_)**e, s_)))
        return out
    pts = []
    pts += [(x, .27, z) for x, z in outline(.56, 8, .5)]            # table
    pts += [(x, .175, z) for x, z in outline(.82, 8, 0)]            # star points
    pts += [(x, .045, z) for x, z in outline(1.0, 16)]              # girdle top
    pts += [(x, -.015, z) for x, z in outline(1.0, 16)]             # girdle foot
    pts += [(x, -.33, z) for x, z in outline(.64, 8, .5)]           # pavilion break
    pts += [(x, -.60, z) for x, z in outline(.15, 8, .5)]           # culet
    REDS = ["#a8062a", "#ee1446", "#c90a35", "#ff3c66", "#830220", "#dc0f3e", "#ff7a98", "#b4082e"]
    def shade(m, i):
        if m[1] > .99: return "#e81848"
        a = int((math.degrees(math.atan2(m[2], m[0]))+360)/22.5+.5)
        band = int((m[1]+1)*4)
        return REDS[(a*3+band*5) % len(REDS)]
    stone = hull("stone", pts, "#a5082c", shade)
    about = "Mass: one cushion-cut ruby, 1.5 cm across, standing on a small flat culet. Cut: table, a ring of crown facets, girdle, two rows of pavilion facets, deep reds facet by facet."
    return about, old("ruby"), [L("Ruby", [grp("cushion", [grp("cut", stone["children"], at=[0, .60, 0])], size=.01)], .05, .2)]

# ===================================================================== DAISY
@design("daisy", "c02")
def daisy():
    WH, WH2, WH3, YE, YE_D, YE_L, GR, GR_D, GR_L, SO, SO_D = "#f7f5ee", "#ebe9e0", "#fffdf8", "#e9a80c", "#c98508", "#ffc928", "#4f8f2c", "#3a6e20", "#6aa83c", "#6b4628", "#543419"
    rnd = random.Random(4)
    # drawn in centimetres
    H = 17.2                                  # middle of the flower
    TILT = -24                                # the face tips up
    head = []
    for ring_, (n, off, ln, z, lift, c) in enumerate(((13, 0, 2.05, -.16, 4, WH2), (13, .5, 1.88, .12, 13, WH))):
        for i in range(n):
            a = (i+off)*360/n+rnd.uniform(-4, 4)
            l = ln*rnd.uniform(.90, 1.08)
            y0 = .55; ym = y0+l*.58
            petal = [ball("blade", [0, ym, 0], [.70, l*.86, .30], c),
                     ball("tip", [0, y0+l*.80, 0], [.62, l*.42, .27], WH3 if ring_ else c, blend=.2),
                     ball("claw", [0, y0+l*.20, 0], [.34, l*.55, .28], c, blend=.25),
                     cyl("groove", [0, ym+.12, .19], .055, l*.72, "#d9d6ca", mode="sub", round=1, blend=.07)]
            head.append(grp(f"petal{ring_}_{i}", [grp("cup", [grp("p", petal)], rotate=[lift+rnd.uniform(-4, 5), 0, 0])], at=[0, 0, z], rotate=[0, 0, r4(a)]))
    centre = [ball("dome", [0, 0, .24], [1.62, 1.62, .86], YE_D)]
    for i in range(62):
        r = .76*math.sqrt((i+.6)/62); a = i*137.508
        zz = .24+.43*math.sqrt(max(0, 1-(r/.81)**2))
        d = .13+.085*(r/.76)
        centre.append(ball(f"floret{i}", P(r*cs(a), r*sn(a), zz-d*.18), [r4(d), r4(d), r4(d*.9)], YE_L if r < .34 else YE))
    calyx = [ball("cup", [0, 0, -.42], [1.35, 1.35, .75], GR_D)]
    calyx.append(grp("bracts", [ball("bract", [0, .66, -.38], [.36, .85, .22], GR)], repeat=rad(11, 0, "z")))
    flower = [grp("head", head+[grp("centre", centre)], at=[0, H, .5], rotate=[TILT, 0, 0])]
    plant = [grp("calyx", calyx, at=[0, H, .5], rotate=[TILT, 0, 0]),
             spl("stem", [(0, .5, 0, .30), (.25, 4.5, .1, .25), (.15, 9.5, -.25, .23), (-.1, 13.8, -.35, .22), (0, 16.3, -.25, .22), (0, H-.05, .12, .26)], GR)]
    def leaf(n, ln, col):
        """Toothed leaf lying along +y in the x-y plane, thickness along z."""
        kids = [spl("stalk", [(0, 0, 0, .18), (0, ln*.3, .08, .12), (0, ln*.62, .06, .08), (0, ln*.95, -.1, .04)], GR_L),
                ball("blade", [0, ln*.58, 0], [ln*.26, ln*.82, .22], col, blend=.1),
                ball("point", [0, ln*.90, -.04], [ln*.13, ln*.28, .18], col, blend=.15)]
        for j, (u, sz, ang) in enumerate(((.34, .26, 56), (.52, .34, 48), (.70, .28, 40))):
            tooth = [ball("t", [0, ln*sz*.46, 0], [ln*.085, ln*sz, .18], col), ball("t2", [0, ln*sz*.2, 0], [ln*.13, ln*sz*.55, .19], col, blend=.12)]
            for sg in (-1, 1):
                kids.append(grp(f"tooth{j}{sg}", tooth, at=[sg*ln*.045, ln*u, 0], rotate=[0, 0, -sg*ang], blend=.1))
        return grp(n, kids)
    def place(n, at, yaw, lean, ln, col): return grp(n, [grp("lean", [leaf("leaf", ln, col)], rotate=[0, 0, lean])], at=list(at), rotate=[0, yaw, 0])
    plant += [place("leaf_r", (.22, 4.3, .05), 14, -62, 6.0, GR), place("leaf_l", (-.02, 6.6, 0), -20, 58, 5.3, GR_D),
              place("leaf_back", (.1, 1.0, -.1), 95, 72, 4.2, GR_D), place("leaf_front", (.05, 1.0, .1), -80, 70, 3.8, GR)]
    # a closed bud on a side stalk
    plant.append(spl("bud_stalk", [(.2, 7.8, -.05, .17), (-1.3, 9.9, .1, .13), (-2.0, 11.8, .35, .12)], GR))
    plant.append(ball("bud_cup", [-2.02, 12.05, .38], [.90, 1.0, .90], GR_D))
    plant.append(grp("bud_bracts", [ball("b", [0, .25, .34], [.34, 1.05, .24], GR)], at=[-2.02, 12.1, .38], repeat=rad(7, 0, "y")))
    flower.append(ball("bud_white", [-2.04, 12.55, .4], [.66, .92, .66], WH))
    flower.append(grp("bud_folds", [ball("f", [0, .0, .24], [.20, .82, .18], WH3)], at=[-2.04, 12.62, .4], repeat=rad(6, 0, "y")))
    soil = [lathe("mound", [0, 0, 0], [[2.6, 0], [2.75, .18], [2.3, .62], [1.4, .98], [.5, 1.12], [0, 1.14]], SO)]
    for i in range(16):
        a = i*137.5; r = .7+1.6*((i*7) % 16)/16
        y = max(.12, 1.12-.36*r*r/2.2)
        d = rnd.uniform(.28, .62)
        pts = [add((r*cs(a), y, r*sn(a)), (rnd.uniform(-1, 1)*d*.6, rnd.uniform(-.5, .7)*d*.5, rnd.uniform(-1, 1)*d*.6)) for _ in range(8)]
        soil.append(hull(f"crumb{i}", pts, SO_D if i % 2 else SO, blend=.08))
    g = lambda n, k: [grp(n, [grp("at_size", k, size=.01)])]
    about = "Mass: one daisy, 20 cm tall with a 5 cm flower. Two rings of grooved, cupped petals of unequal length, a domed centre with florets in a spiral, green bracts, a bent stem with toothed leaves and a bud, in a crumbly soil mound."
    return about, old("daisy"), [L("Flower", g("flower", flower), .6), L("Plant", g("plant", plant), .7), L("Soil", g("soil", soil), .95)]

# ================================================================== MOUNTAIN
@design("mountain", "c02")
def mountain():
    ROCK = ["#77726c", "#69645f", "#827c74", "#5e5a57", "#8b847a"]
    rnd = random.Random(21)
    stone, snow = [], []
    def rib(n, apex, az, length, foot_y=0.0, width=1.0, col=ROCK[0], bends=2):
        """One ridge running down from apex: a chain of faceted wedges with a jagged crest."""
        ax, ay, az_ = apex
        d = (sn(az), cs(az)); s_ = (d[1], -d[0])
        nodes = [(0.0, 0.0, ay)]           # along, sideways, height
        for j, (u, hf) in enumerate(((.30, .60), (.60, .33), (1.0, 0.0))):
            nodes.append((length*u, rnd.uniform(-.28, .28) if j < 2 else rnd.uniform(-.4, .4), foot_y+(ay-foot_y)*hf*rnd.uniform(.88, 1.12) if hf else .16))
        def at(u, sd, y): return (ax+d[0]*u+s_[0]*sd, y, az_+d[1]*u+s_[1]*sd)
        parts = []
        for j, (p, q) in enumerate(zip(nodes, nodes[1:])):
            pts = [at(p[0], p[1], p[2]), at(q[0], q[1], q[2])]
            for u, sd, y in (p, q):
                w = width*(.46+.80*(u/length)**.7)*rnd.uniform(.85, 1.2)
                for sg in (-1, 1):
                    pts.append(at(u+rnd.uniform(-.12, .12), sd+sg*w, 0))
                    if sg > 0 or j == 0: pts.append(at(u+rnd.uniform(-.15, .15), sd+sg*w*.55*rnd.uniform(.8, 1.2), y*rnd.uniform(.38, .55)))
                pts.append(at(u, sd, 0))
            parts.append(hull(f"{n}_{j}", pts, ROCK[(j+len(n)) % 5], lambda m, i: ROCK[(int(math.degrees(math.atan2(m[0], m[2]))//47)+i//5) % 5]))
        return parts
    peaks = [((0.0, 6.3, -.2), [(8, 4.2), (68, 3.9), (122, 4.3), (178, 3.6), (232, 4.1), (303, 4.4)], 1.05),
             ((-2.35, 4.15, .75), [(330, 2.4), (262, 2.2), (35, 2.3), (190, 1.9)], .75),
             ((2.25, 4.55, -.7), [(58, 2.4), (135, 2.3), (200, 2.2), (345, 2.1)], .75),
             ((1.35, 2.95, 1.85), [(20, 1.7), (100, 1.7), (285, 1.5)], .6)]
    for p, (apex, ribs, width) in enumerate(peaks):
        for r, (a, ln) in enumerate(ribs):
            stone += rib(f"ridge{p}_{r}", (apex[0]+rnd.uniform(-.05, .05), apex[1]-(0 if r == 0 else rnd.uniform(.02, .2)), apex[2]), a, ln, width=width*rnd.uniform(.9, 1.1))
        # the inner body that fills the gullies, well below the crests
        base = [(apex[0]+ln*.62*sn(a+30), 0, apex[2]+ln*.62*cs(a+30)) for a, ln in ribs]
        mid = [(apex[0]+ln*.26*sn(a+30), apex[1]*.40, apex[2]+ln*.26*cs(a+30)) for a, ln in ribs]
        stone.append(hull(f"core{p}", base+mid+[(apex[0], apex[1]-.45, apex[2])], ROCK[3], lambda m, i: ROCK[(i*3+1) % 5]))
    # rocky foot: broken blocks
    for i in range(24):
        a = i*137.5; rr = rnd.uniform(2.9, 4.3)
        cx, cz = rr*sn(a)*1.08, rr*cs(a)*.9
        d = rnd.uniform(.2, .55)
        pts = [(cx+rnd.uniform(-1, 1)*d, rnd.choice((0, 0, rnd.uniform(.4, 1.1)*d)), cz+rnd.uniform(-1, 1)*d) for _ in range(4)]
        pts += [(cx-d*.6, 0, cz), (cx+d*.6, 0, cz+d*.3), (cx, 0, cz-d*.6), (cx+rnd.uniform(-.2, .2), d*1.05, cz)]
        stone.append(hull(f"block{i}", pts, ROCK[i % 5]))
    # snow: a faceted mantle lying between the crests, its lower edge hanging in unequal tongues down the gullies
    for p, (apex, ribs, width) in enumerate(peaks[:3]):
        ax, ay, az_ = apex
        big = p == 0
        low = ay*(.50 if big else .60)
        order = sorted(ribs)
        angs = [a for a, _ in order]
        pts = [(ax, ay-.06, az_)]
        for i, a in enumerate(angs):
            gap = ((angs[(i+1) % len(angs)]-a) % 360)
            g = a+gap/2
            for u, ang, hf in ((.21, a, .66), (.20, g, .78), (.48, a, .40), (.40, g, .56)):
                r = order[i][1]*u
                pts.append((ax+r*sn(ang), ay*hf, az_+r*cs(ang)))
        keep = [box("top", [ax, (ay+low)/2+1.0, az_], [9, ay-low+2.0-.9, 9], "#eef3f8")]
        ybase = ay*(.50 if big else .60)
        keep = [box("top", [ax, ybase+3, az_], [10, 6, 10], "#eef3f8")]
        for i, a in enumerate(angs):
            gap = ((angs[(i+1) % len(angs)]-a) % 360)
            for j, (f, drop, wd) in enumerate(((.50, 1.0, .46), (.22, .55, .28), (.76, .40, .24), (.0, .30, .22))):
                g = a+gap*f+rnd.uniform(-5, 5)
                dp = drop*(1.5 if big else .9)*rnd.uniform(.75, 1.15)
                w = wd*(1.6 if big else 1.0)
                keep.append(grp(f"tongue{i}_{j}", [box("tooth", [0, 0, 2.6], [r4(dp*1.41), r4(dp*1.41), 4.8], "#dfe8f2", rotate=[0, 0, 45])], at=[ax, r4(ybase), az_], rotate=[0, r4(g), 0]))
        snow.append(hull(f"snow{p}", pts, "#eef3f8", lambda m, i: ("#eef3f8", "#f8fbff", "#dde7f2")[i % 3], extra=[]))
        snow[-1] = grp(f"snowcap{p}", [snow[-1], grp("ragged", keep, mode="intersect")])
    about = "Mass: a main summit and three side peaks, each a fan of jagged faceted ridges with gullies between, over a lower core. Added: broken blocks round the foot, a snow mantle that lies in the gullies with the rock crests showing through and a ragged lower edge of tongues."
    return about, old("mountain"), [L("Stone", [grp("rock", stone)], .95), L("Snow", snow, .8)]

# =================================================================== RAINBOW
@design("rainbow", "c02")
def rainbow():
    COLS = ["#e8323a", "#f8861c", "#fcd21f", "#46b648", "#26a9e0", "#3b55c4", "#8a48b8"]
    Ro, W = 1.36, .092
    Y0 = .24
    bands = []
    for i, c in enumerate(COLS):
        ro, ri = Ro-i*W, Ro-(i+1)*W
        d = .42-i*.022
        bands.append(grp(f"band{i}", [cyl("o", [0, Y0, 0], ro+.002, d, c, axis="z", round=.06), cyl("i", [0, Y0, 0], ri, d+.2, c, axis="z", mode="sub"),
                                      box("half", [0, Y0+1.5, 0], [3.4, 3.0, 1.0], c, mode="intersect")]))
    WHT, SH = "#f6f8fb", "#dfe6ef"
    def cloud(n, x, mirrored):
        sg = -1 if mirrored else 1
        puffs = [((0, .27, .00), (.64, .54, .60)), ((-.34, .20, .05), (.46, .38, .48)), ((.31, .23, -.03), (.52, .44, .52)),
                 ((-.55, .12, -.02), (.30, .24, .34)), ((.55, .13, .04), (.32, .26, .36)), ((.10, .38, -.09), (.40, .34, .40)),
                 ((-.17, .36, .08), (.34, .30, .34)), ((.12, .17, .20), (.48, .32, .34)), ((-.14, .15, -.22), (.52, .30, .32))]
        k = [ball(f"puff{i}", P(px*sg, py, pz), list(d), WHT, blend=.075 if i else 0) for i, ((px, py, pz), d) in enumerate(puffs)]
        k.append(box("sole", [0, 1.0, 0], [2.0, 1.96, 1.4], SH, mode="intersect", round=.05, blend=.05))
        return grp(n, k, at=[x, 0, 0])
    xm = Ro-3.5*W
    about = "Mass: seven half rings, each a little shallower than the one outside it so the bands step. Added: a soft cloud at each foot, puffs of unlike size melted together with a flat sole."
    return about, old("rainbow"), [L("Lumber", [grp("arch", [grp("to_size", bands, size=.84)])], .4), L("Cloth_clouds", [grp("sky", [grp("to_size", [cloud("cloud_r", xm, False), cloud("cloud_l", -xm, True)], size=.84)])], .95)]

# ==================================================================== ISLAND
@design("island", "c02")
def island():
    SAND, SAND_L, SAND_W, BARK, BARK_D, LEAF, LEAF_D, LEAF_L, COCO, SHELL, SHELL_D, STAR, STAR_L, ROCK, ROCK_D = \
        "#e8cc8c", "#f4dfa8", "#cdb076", "#96693c", "#73502d", "#3f9a36", "#2c7a2c", "#62b444", "#7a5128", "#f6b9a4", "#d98a78", "#ea6a2a", "#ff9a52", "#8d8a86", "#6f6c69"
    rnd = random.Random(9)
    def flat(n, x, z, sx, sz, h, c, y=0, blend=0):
        return grp(n, [lathe("disc", [0, 0, 0], [[.93, 0], [1.0, .06], [.95, .14], [.80, .38], [.62, .72], [.36, .94], [0, 1.0]], c)], at=[x, y, z], blend=blend) if False else \
               ball(n, P(x, y, z), P(sx, h*2, sz), c, blend=blend)
    sand = [ball("shore_a", [0, -.02, 0], [5.1, .36, 4.3], SAND_W), ball("shore_b", [1.35, -.02, .65], [2.7, .30, 2.4], SAND_W, blend=.18),
            ball("shore_c", [-1.5, -.02, -.45], [2.6, .32, 2.7], SAND_W, blend=.18), ball("shore_d", [-.55, -.02, 1.25], [2.4, .28, 2.0], SAND_W, blend=.18),
            ball("bank", [-.15, .02, -.1], [3.9, .66, 3.2], SAND, blend=.14), ball("mound", [-.45, .10, -.35], [2.5, 1.05, 2.1], SAND_L, blend=.22),
            ball("knoll", [.75, .10, -.45], [1.6, .66, 1.4], SAND, blend=.2),
            box("floor", [0, -1.0, 0], [9, 2.0, 9], SAND_W, mode="sub")]
    for i, (x, z, a) in enumerate(((1.55, 1.05, 20), (1.2, 1.35, 28), (-1.7, .95, -34))):
        sand.append(grp(f"ripple{i}", [ball("r", [0, 0, 0], [.85, .07, .08], SAND_W, rotate=[0, a, 0])], at=[x, .17 if abs(x) < 1.4 else .15, z], mode="sub", blend=.05))
    wood, leaves, fruit = [], [], []
    def bez(p, u):
        q = list(p)
        while len(q) > 1: q = [add(mul(a, 1-u), mul(b, u)) for a, b in zip(q, q[1:])]
        return q[0]
    def palm(n, ctrl, rr, fronds, seed):
        rnd = random.Random(seed)
        N = 13
        for i in range(N):
            a, b = bez(ctrl, i/N), bez(ctrl, (i+1)/N)
            d = nrm(dif(b, a)); ln = math.sqrt(dot(dif(b, a), dif(b, a)))
            r = rr*(1-.42*i/N)
            tilt_z = -math.degrees(math.atan2(d[0], d[1])); tilt_x = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
            seg = lathe("ring", [0, 0, 0], [[r*.80, -ln*.58], [r*.90, -ln*.2], [r*1.22, ln*.42], [r*1.10, ln*.55], [r*.55, ln*.6]], BARK if i % 2 else BARK_D)
            wood.append(grp(f"{n}_seg{i}", [grp("zx", [seg], rotate=[r4(tilt_x), 0, 0])], at=P(*mul(add(a, b), .5)), rotate=[0, 0, r4(tilt_z)]))
        top = ctrl[-1]
        wood.append(ball(f"{n}_heart", P(*top), [rr*1.7, rr*2.0, rr*1.7], BARK_D))
        for f, (az, ln, up) in enumerate(fronds):
            d = (sn(az), 0, cs(az)); side = (d[2], 0, -d[0])
            c = [top, add(top, add(mul(d, ln*.34), (0, up, 0))), add(top, add(mul(d, ln*.74), (0, up*.95, 0))), add(top, add(mul(d, ln), (0, up*.95-ln*.48, 0)))]
            col = (LEAF, LEAF_D, LEAF_L)[f % 3]
            pts = [bez(c, u) for u in (0, .2, .42, .64, .84, 1.0)]
            leaves.append(spl(f"{n}_rib{f}", [(*p, r) for p, r in zip(pts, (.065, .052, .042, .032, .024, .016))], LEAF_L))
            for j in range(8):
                u = .11+.115*j
                p = bez(c, u); t = nrm(dif(bez(c, u+.02), bez(c, u-.02)))
                length = ln*.34*math.sin(math.pi*(.12+.82*u))**.7*rnd.uniform(.9, 1.1)
                for sg in (-1, 1):
                    v = nrm(add(add(mul(side, sg*.80), mul(t, .62)), (0, -.34-.25*u, 0)))
                    w = nrm(crs(t, v)); w = w if w[1] > 0 else mul(w, -1)
                    mid = add(p, mul(v, length*.46))
                    leaves.append(ball(f"{n}_leaflet{f}_{j}_{sg}", P(*mid), P(.17, .065, length), col, rotate=aim(v)))
            leaves.append(ball(f"{n}_end{f}", P(*add(c[-1], mul(nrm(dif(c[-1], bez(c, .96))), .04))), [.05, .14, .05], col, blend=.02))
        leaves.append(spl(f"{n}_spear", [(*top, .07), (*add(top, (.06, .35, 0)), .045), (*add(top, (.18, .62, .02)), .014)], LEAF_L))
        for i, az in enumerate((20, 140, 265)):
            fruit.append(ball(f"{n}_nut{i}", P(*add(top, (rr*1.35*sn(az), -.17-.04*(i % 2), rr*1.35*cs(az)))), [.25, .29, .25], COCO))
    palm("tall", [(-.45, .50, -.40), (-.55, 1.55, -.42), (-.15, 2.45, -.35), (.42, 3.15, -.22)], .175,
         [(5, 1.65, .50), (52, 1.55, .42), (103, 1.70, .38), (155, 1.50, .55), (205, 1.62, .45), (258, 1.72, .40), (312, 1.55, .52)], 2)
    palm("short", [(-.95, .48, -.20), (-1.45, 1.05, -.05), (-1.90, 1.45, .10), (-2.05, 2.05, .25)], .13,
         [(340, 1.10, .32), (45, 1.00, .36), (120, .95, .40), (190, 1.02, .30), (262, 1.15, .30), (305, 1.0, .42)], 5)
    def bush(n, x, y, z, s_, cnt, seed):
        r = random.Random(seed)
        for i in range(cnt):
            a = i*360/cnt+r.uniform(-18, 18); el_ = r.uniform(22, 68) if i % 3 else r.uniform(58, 80)
            ln = s_*r.uniform(.72, 1.1)
            col = (LEAF_D, LEAF, LEAF_L)[i % 3]
            blade = [ball("b", [0, 0, ln*.5], [ln*.34, ln*.13, ln], col), ball("tip", [0, -ln*.04, ln*.9], [ln*.13, ln*.08, ln*.36], col, blend=.03),
                     cyl("vein", [0, ln*.085, ln*.55], .012, ln*.7, LEAF_D, axis="z", mode="sub", round=1, blend=.02)]
            leaves.append(grp(f"{n}{i}", [grp("lift", blade, rotate=[r4(-el_), 0, 0])], at=[x, y, z], rotate=[0, r4(a), 0]))
    bush("bush_a", -.45, .52, .02, .66, 11, 11); bush("bush_b", .15, .50, -.55, .58, 9, 12); bush("bush_c", -1.05, .42, -.55, .52, 8, 13); bush("bush_d", .72, .36, -.45, .40, 7, 14)
    # a scallop shell
    sh = [ball("fan", [0, 0, .13], [.46, .13, .40], SHELL), grp("ribs", [ball("rib", [0, .042, .14], [.05, .06, .36], SHELL_D if False else "#fcd3c4")], repeat=None) if False else box("hinge", [0, 0, -.06], [.17, .06, .07], SHELL_D, round=.4, blend=.03)]
    for i, a in enumerate(range(-48, 49, 16)):
        sh.append(grp(f"rib{i}", [ball("r", [0, .040, .19], [.038, .060, .27], "#fdd8c8")], at=[0, 0, -.04], rotate=[0, a, 0]))
        if a < 48: sh.append(grp(f"groove{i}", [ball("g", [0, .072, .24], [.016, .045, .30], SHELL_D)], at=[0, 0, -.04], rotate=[0, a+8, 0], mode="sub"))
    shell = [grp("scallop", sh, at=[.95, .31, .95], rotate=[0, 25, 0])]
    star = [ball("middle", [0, .02, 0], [.22, .12, .22], STAR)]
    for i in range(5):
        a = i*72+12
        star.append(grp(f"arm{i}", [spl("a", [(0, .02, 0, .085), (.012, .012, .16, .058), (-.02, .0, .30, .032), (.01, -.005, .39, .018)], STAR),
                                    ball("knob_a", [.006, .075, .12], [.05, .03, .05], STAR_L), ball("knob_b", [-.012, .048, .23], [.038, .026, .038], STAR_L)], rotate=[0, a, 0], blend=.04))
    shell.append(grp("starfish", star, at=[.25, .335, 1.22]))
    stones = []
    for i, (x, y, z, d) in enumerate(((1.45, .20, -.25, .40), (1.75, .15, .12, .25), (1.30, .17, -.70, .28), (-1.55, .17, .85, .27), (-1.85, .14, .60, .17))):
        pts = [(x+d*f*cs(a)*rnd.uniform(.7, 1.1), y+h*d, z+d*f*sn(a)*rnd.uniform(.6, 1.0)) for h, f in ((-.35, 1), (.25, 1), (.62, .6)) for a in range(int(h*90), 360+int(h*90), 60)]
        stones.append(hull(f"rock{i}", pts, ROCK if i % 2 else ROCK_D))
    about = "Mass: a low sand mound with a soft irregular beach. Two leaning palms with flared ringed trunks and drooping feathered fronds, coconuts, clumps of pointed leaves, a ribbed scallop shell, a starfish and faceted rocks. No water."
    K = lambda n, k: [grp(n, [grp("to_size", k, size=.92)])]
    return about, old("island"), [L("Sand", K("isle", sand), .95), L("Wood", K("trunks", wood), .95), L("Leaf", K("green", leaves), .7),
                                  L("Fruit", K("nuts", fruit), .7), L("Shell", K("shore", shell), .5), L("Stone", K("rocks", stones), .9)]

# ================================================================ MAGIC WAND
@design("magic_wand", "c02")
def magic_wand():
    PU, PU_D, PU_L, WHT, WH2, GOLD, GOLD_L, GOLD_D = "#7a3fc0", "#552590", "#9a62da", "#f6f2fa", "#d9d0e6", "#f2b81e", "#ffd75a", "#b8820e"
    Q = .1                                 # drawn ten times large (units: metres x 10)
    plastic = [lathe("pommel", [0, 0, 0], [[0, 0], [.10, .03], [.17, .12], [.175, .21], [.11, .29], [.09, .31]], WHT),
               lathe("collar_a", [0, 0, 0], [[.09, .29], [.135, .32], [.135, .36], [.10, .39]], PU_D),
               lathe("grip", [0, 0, 0], [[.10, .38], [.128, .50], [.135, .68], [.118, .90], [.098, 1.05], [.105, 1.14]], PU),
               lathe("collar_b", [0, 0, 0], [[.10, 1.12], [.145, 1.15], [.145, 1.20], [.10, 1.23]], WHT),
               lathe("bead", [0, 0, 0], [[.09, 1.22], [.13, 1.27], [.13, 1.31], [.085, 1.36]], PU_D),
               lathe("shaft", [0, 0, 0], [[.085, 1.34], [.076, 2.20], [.068, 2.90], [.070, 2.96]], PU)]
    # raised cord wound round the grip, white spiral up the shaft
    def helix(n, y0, y1, turns, rf, r, c, phase):
        out = []
        per = 8
        m = int(turns*per)
        pts = []
        for i in range(m+1):
            y = y0+(y1-y0)*i/m; a = phase+360*i/per
            end = min(1, min(i, m-i)/2)
            R_ = rf(y)-(1-end)*r*.9
            pts.append((R_*cs(a), y, R_*sn(a), r))
        for j in range(0, m, 8):
            out.append(spl(f"{n}{j}", pts[max(0, j):j+10], c))
        return out
    def interp(tab):
        def f(y):
            for (r0, h0), (r1, h1) in zip(tab, tab[1:]):
                if h0 <= y <= h1: return r0+(r1-r0)*(y-h0)/(h1-h0)
            return tab[-1][0]
        return f
    grip_r = interp([(.10, .38), (.128, .50), (.135, .68), (.118, .90), (.098, 1.05), (.105, 1.14)])
    shaft_r = interp([(.085, 1.34), (.076, 2.20), (.068, 2.90), (.070, 2.96)])
    plastic += helix("cord", .42, 1.09, 3, grip_r, .024, PU_L, 0)
    plastic += helix("stripe", 1.42, 2.86, 4.5, shaft_r, .027, WHT, 90)
    gold = [lathe("socket", [0, 0, 0], [[.07, 2.90], [.135, 2.94], [.135, 3.00], [.095, 3.04], [.085, 3.12], [.11, 3.24], [.085, 3.40], [.10, 3.66]], GOLD),
            cyl("socket_line", [0, 2.99, 0], .15, .012, GOLD_D, mode="seam", blend=.02)]
    cy_ = 3.80
    arms = [ball("heart", [0, 0, 0], [.62, .62, .40], GOLD)]
    for i in range(5):
        a = i*72
        d = (sn(a), cs(a))
        arms.append(spl(f"arm{i}", [(d[0]*u, d[1]*u, 0, r) for u, r in ((0, .22), (.20, .17), (.38, .112), (.54, .065), (.64, .04))], GOLD, blend=.06))
    arms.append(ball("lens", [0, 0, 0], [1.45, 1.45, .40], GOLD, mode="intersect", blend=.05))
    gold.append(grp("star", arms, at=[0, cy_, 0]))
    gold.append(grp("gem", [ball("seat", [0, 0, .185], [.27, .27, .09], GOLD_L, blend=.02), ball("stone", [0, 0, .215], [.17, .17, .09], "#ffe9a0"),
                            ball("seat_b", [0, 0, -.185], [.27, .27, .09], GOLD_L, blend=.02), ball("stone_b", [0, 0, -.215], [.17, .17, .09], "#ffe9a0")], at=[0, cy_, 0]))
    g = lambda n, k: [grp(n, [grp("at_size", k, size=Q)])]
    about = "Mass: a turned wand: a pommel knob, a swelling grip with a wound cord, ringed collars, a tapering shaft with a white spiral, a golden socket and one pillowy five-point star with soft rounded tips and a gem on each face."
    return about, old("magic_wand"), [L("Plastic", g("stick", plastic), .35), L("Brass", g("tip", gold), .3, .8)]

# ================================================================ PAINTBRUSH
@design("paintbrush", "c02")
def paintbrush():
    W1, W2, W3, ST, ST_D, ST_L, HA, HA_D, HA_L, BL, BL_D, BL_L = "#d99a58", "#b97c3c", "#e8b276", "#cdd4da", "#8d969f", "#e8edf1", "#d9bd84", "#b8985e", "#ead39d", "#2474d4", "#155aab", "#3d8ee8"
    # drawn in centimetres, lying along x, flat on the table
    TH = 1.35
    def disc(n, x, z, rx, c, blend=0): return cyl(n, [x, .8, z], rx, TH, c, round=.45, blend=blend)
    wood = [box("shoulder", [-1.3, .8, 0], [3.4, TH, 5.3], W1, round=.3),
            box("shoulder_round", [-3.0, .8, 0], [2.6, TH, 3.4], W1, round=.5, blend=.9),
            box("neck", [-6.4, .8, 0], [6.0, TH, 2.0], W1, round=.5, blend=1.2),
            disc("bulb", -11.6, 0, 1.85, W1, 1.4), box("bulb_in", [-10.2, .8, 0], [3.0, TH, 2.7], W1, round=.5, blend=1.0),
            cyl("hole", [-11.8, .8, 0], .58, 4, W2, mode="sub"),
            ringy_("hole_ring", .80, .70, 1.48, -11.8),
            box("tang", [.6, .8, 0], [1.4, TH*.8, 4.9], W2)]
    for i, (x, z, ln, a) in enumerate(((-5.0, .45, 5.5, 2), (-7.8, -.4, 4.0, -3), (-2.3, -1.2, 2.8, 4), (-10.0, 1.1, 2.0, 12))):
        wood.append(box(f"grain{i}", [x, 1.48, z], [ln, .10, .07], W2, rotate=[0, a, 0], mode="seam", blend=.05))
    fer = [box("band", [2.2, .9, 0], [3.3, 1.75, 5.75], ST, round=.18)]
    for x in (.95, 3.05, 3.55):
        fer.append(box(f"crimp{x}", [x, .9, 0], [.22, 2.5, 6.5], ST_D, mode="seam", blend=.17))
    fer += [box("rolled_lip", [.62, .9, 0], [.30, 1.90, 5.9], ST_L, round=.5), box("lap_joint", [2.0, 1.8, 1.9], [2.6, .10, .10], ST_D, mode="seam", blend=.09)]
    for sg in (1, -1):
        for i, z in enumerate((-1.6, 1.6)):
            y = .9+sg*.86
            fer.append(cyl(f"nail{sg}{i}", [1.9, y, z], .24, .16, ST_L, round=.6))
            fer.append(cyl(f"nail_ring{sg}{i}", [1.9, y, z], .24, .2, ST_D, mode="seam", blend=.06))
    fer.append(box("shine", [2.0, 1.78, -.2], [1.0, .06, 3.0], ST_L, round=.3))
    hair = [box("root", [4.3, .9, 0], [1.2, 1.35, 5.4], HA_D, round=.15)]
    rnd = random.Random(8)
    n = 13; w = 5.5/n
    for row, (y, th) in enumerate(((1.22, .80), (.56, .80))):
        for i in range(n+(row == 1)):
            z = -2.75+w*(i+.5)-(w*.5 if row else 0)
            if abs(z) > 2.55: continue
            end = 8.55+rnd.uniform(-.30, .30)-.10*(abs(z)/2.7)**4*3
            mid = 6.65+rnd.uniform(-.45, .45)
            sp = 1+.05*rnd.random()
            yy = y+rnd.uniform(-.05, .05)
            col = (HA, HA_L, HA_D)[(i+row) % 3] if i % 4 else HA
            hair.append(box(f"tuft{row}_{i}", [(4.2+mid)/2, yy, z*sp], [mid-4.2+.1, th, w*1.04], col, round=.55))
            hair.append(box(f"dip{row}_{i}", [(mid+end)/2, yy, z*sp*1.015], [end-mid, th+.14, w*1.12], (BL, BL_D, BL_L)[(i*2+row) % 3], round=.6))
    g = lambda nm, k: [grp(nm, [grp("at_size", k, size=.01)])]
    about = "Mass: a shaped beech handle with a waisted neck and a round end with a hanging hole, a steel ferrule with rolled lip, crimps, lap joint and nails, and two rows of slightly uneven bristle tufts whose blue dipped ends stand a little fatter than the dry hair."
    return about, old("paintbrush"), [L("Wood", g("handle", wood), .55), L("Steel", g("ferrule", fer), .3, .7), L("Hair", g("bristles", hair), .7)]

def ringy_(n, ro, ri, h, x):
    return grp(n, [cyl("o", [x, .8, 0], ro, h, "#b97c3c"), cyl("i", [x, .8, 0], ri, h+.3, "#b97c3c", mode="sub")], mode="seam", blend=.08)

# ===================================================================== TOAST
@design("toast", "c02")
def toast():
    CR, CR_D, CR_L, CB, CB_L, CB_D, GOLD, BU, BU_L = "#9a5418", "#7d3f0e", "#b56a24", "#e9b350", "#f6cc72", "#cf8a2c", "#d99a38", "#ffe27a", "#fff0ac"
    # drawn in centimetres, standing, faces towards +-z
    TH = 1.9
    def shape(n, g, th, c, rd):
        """The slice's outline grown by g (negative: inside the crust)."""
        return grp(n, [box("body", [0, 4.3+0*g, 0], [9.0+2*g, 8.6+2*g, th], c, round=rd),
                       cyl("dome_l", [-2.45, 8.25, 0], 2.55+g, th, c, axis="z", round=rd, blend=.35),
                       cyl("dome_r", [2.45, 8.25, 0], 2.55+g, th, c, axis="z", round=rd, blend=.35),
                       box("crown", [0, 8.6, 0], [4.6, 3.2+2*g, th], c, round=rd, blend=.5)])
    bread = [shape("crust", 0, TH, CR, .22)]
    bread.append(grp("crumb_bed", [shape("cut", -.55, 1.0, CB_D, .0)], at=[0, 0, TH/2+.36], mode="sub"))
    bread.append(grp("crumb_bed_b", [shape("cut", -.55, 1.0, CB_D, .0)], at=[0, 0, -TH/2-.36], mode="sub"))
    bread.append(grp("crumb", [shape("face", -.62, TH-.18, CB, .2)], blend=.08))
    rnd = random.Random(14)
    for sg in (1, -1):
        z = sg*(TH-.18)/2
        for i, (x, y, rx, ry) in enumerate(((0, 4.4, 5.4, 5.8), (-1.6, 7.0, 3.0, 2.4), (1.9, 3.0, 2.6, 3.0))):
            bread.append(ball(f"toasted{sg}{i}", [x, y, z-sg*.20], [rx, ry, .52], GOLD if i == 0 else CB_L, blend=.1))
        placed = []
        tries = 0
        while len(placed) < 24 and tries < 900:
            tries += 1
            x, y = rnd.uniform(-3.6, 3.6), rnd.uniform(.9, 9.6)
            if y > 8.6 and abs(x) < .8: continue
            d = rnd.uniform(.22, .62)
            if any(math.hypot(x-a, y-b) < (d+c)*.62 for a, b, c in placed): continue
            placed.append((x, y, d))
            bread.append(grp(f"pore{sg}{len(placed)}", [ball("p", [0, 0, 0], P(d*1.35, d*.8, .26), CB_D, rotate=[0, 0, rnd.randint(-70, 70)])], at=P(x, y, z+sg*.09), mode="sub", blend=.09))
    bread.append(box("foot", [0, -1.0, 0], [14, 2.0, 5], CR_D, mode="sub"))
    for i, (x, y, a) in enumerate(((-4.5, 3.0, 4), (4.5, 5.6, -6), (-3.2, 10.6, 50), (1.6, 10.9, -30))):
        bread.append(box(f"crack{i}", [x, y, 0], [.9, .10, 3], CR_D, rotate=[0, 0, a], mode="seam", blend=.07))
    zb = TH/2
    butter = [ball("melt", [.15, 4.5, zb-.02], [4.0, 3.3, .34], "#f7cc44"),
              ball("run", [.95, 3.05, zb-.02], [.95, 1.9, .32], "#f7cc44", blend=.3), ball("drop", [1.02, 2.2, zb+.02], [.62, .75, .36], "#f7cc44", blend=.2),
              ball("lobe", [-1.35, 5.2, zb-.02], [1.8, 1.3, .30], "#f7cc44", blend=.3),
              grp("pat", [box("block", [0, 0, 0], [2.45, 2.25, .95], BU, round=.2), box("top", [-.1, .1, .42], [2.0, 1.8, .18], BU_L, round=.5, blend=.12),
                          box("knife", [.3, .0, .58], [.10, 2.0, .14], "#f4d860", rotate=[0, 0, 38], mode="seam", blend=.09)], at=[-.05, 4.7, zb+.40], rotate=[0, 0, 12], blend=.28)]
    g = lambda nm, k: [grp(nm, [grp("at_size", k, size=.01)])]
    about = "Mass: a slice with a domed two-lobed top, its crust a thick rim round a slightly sunk crumb. Cut: soft uneven pores of many sizes, small splits in the crust. Added: browned swells on both faces and a butter pat melting into a soft pool with one run."
    return about, old("toast"), [L("Bread", g("slice", bread), .85), L("Butter", g("butter", butter), .3)]

# ================================================================= RICE BOWL
@design("rice_bowl", "c02")
def rice_bowl():
    PO, PO_D, PO_L, BLUE, RI, RI2, RI3, RI_D = "#eceae2", "#c9c5b8", "#fbfaf6", "#2d4f8c", "#f7f4e9", "#fffdf5", "#ebe6d6", "#ddd7c4"
    # drawn in centimetres
    bowl = [lathe("wall", [0, 0, 0], [[3.05, 0], [3.2, .12], [3.05, .75], [3.5, 1.05], [5.0, 2.2], [6.05, 3.9], [6.55, 5.7], [6.72, 7.05], [6.66, 7.22]], PO),
            lathe("inside", [0, 0, 0], [[0, 1.45], [2.6, 1.55], [4.5, 2.6], [5.6, 4.1], [6.12, 5.8], [6.34, 7.0], [6.5, 7.6]], PO_L, mode="sub"),
            cyl("foot_hollow", [0, 0, 0], 2.6, .9, PO_D, mode="sub", round=.3),
            ring_("lip", 6.74, 6.30, .24, 7.12, BLUE, .9),
            ring_("line_a", 7.2, 6.60, .22, 6.25, BLUE, 0, mode="seam", blend=.09),
            ring_("line_b", 7.2, 6.40, .14, 5.72, BLUE, 0, mode="seam", blend=.07),
            ring_("foot_line", 3.7, 3.20, .16, 1.0, PO_D, 0, mode="seam", blend=.08)]
    Y0, RX, HY = 5.9, 6.05, 3.55
    rice = [lathe("bed", [0, 0, 0], [[0, 2.0], [4.0, 3.0], [5.45, 4.3], [5.98, 5.9], [5.55, 7.0], [4.5, 8.0], [3.0, 8.75], [1.4, 9.2], [0, 9.35]], RI3)]
    prof = [(5.95, 6.05), (5.75, 6.85), (4.55, 8.02), (3.05, 8.78), (1.45, 9.22), (0.0, 9.36)]
    lens = [math.dist(a, b) for a, b in zip(prof, prof[1:])]
    area = [l*(a[0]+b[0])/2+1e-3 for l, a, b in zip(lens, prof, prof[1:])]
    rnd = random.Random(12)
    N = 230
    for i in range(N):
        # spread evenly over the surface by a golden-angle walk, then jostled
        t = (i+.5)/N*sum(area)
        for (a, b, w) in zip(prof, prof[1:], area):
            if t <= w: break
            t -= w
        u = t/w
        r = a[0]+(b[0]-a[0])*u+rnd.uniform(-.14, .14); y = a[1]+(b[1]-a[1])*u
        az = i*137.508+rnd.uniform(-14, 14)
        ny, nr = (a[0]-b[0]), (b[1]-a[1])
        nl = math.hypot(ny, nr); nr, ny = nr/nl, ny/nl
        out = rnd.uniform(.02, .20)
        r += nr*out; y += ny*out
        lean = math.degrees(math.atan2(nr, ny))           # 0 = faces up
        ln, th = rnd.uniform(.82, 1.02), rnd.uniform(.36, .44)
        nvec = (nr*sn(az), ny, nr*cs(az)); t1 = nrm(crs(nvec, (0, 1, 0) if abs(ny) < .95 else (1, 0, 0))); t2 = crs(nvec, t1)
        turn = rnd.uniform(0, 180)
        d = nrm(add(add(mul(t1, cs(turn)), mul(t2, sn(turn))), mul(nvec, rnd.uniform(-.4, .4))))
        c_ = (r*sn(az), y, r*cs(az))
        half = (ln-th)/2
        rice.append(rod(f"grain{i}", add(c_, mul(d, -half)), add(c_, mul(d, half)), th*.52, (RI, RI2, RI, RI3)[i % 4], 1.0) | {"blend": .05})
    g = lambda nm, k: [grp(nm, [grp("at_size", k, size=.01)])]
    about = "Mass: a thin-walled porcelain bowl with a foot ring, a blue rim and two blue lines, heaped with rice: a soft mound covered in elongated grains turned every way."
    return about, old("rice_bowl"), [L("Rice", g("heap", rice), .7), L("Porcelain_bowl", g("bowl", bowl), .18)]

def ring_(n, ro, ri, h, y, c, rd, **k):
    return grp(n, [cyl("o", [0, y, 0], ro, h, c, round=rd), cyl("i", [0, y, 0], ri, h+.5, c, mode="sub")], **k)

# ===================================================================== JUICE
@design("juice", "c02")
def juice():
    GL, GL_D, GL_L, ST, ST_L, PEEL, PITH, PULP, PULP_D = "#dceef2", "#b2d2dc", "#f4fbfd", "#1f9e8a", "#e9f6f0", "#f58a0c", "#fff0d0", "#ffa81e", "#e98a08"
    # drawn in centimetres: a tall faceted-foot glass, heavier and straighter than a tumbler
    glass = [lathe("wall", [0, 0, 0], [[3.05, 0], [3.3, .25], [3.3, 1.0], [3.22, 2.2], [3.42, 5.0], [3.72, 10.0], [3.90, 14.1], [3.86, 14.3]], GL),
             grp("flats", [box("flat", [0, 2.6, 3.98], [1.8, 6.4, 1.2], GL_D, rotate=[2, 0, 0], round=.45)], repeat=rad(10, 0, "y"), mode="sub"),
             lathe("inside", [0, 0, 0], [[0, 2.5], [2.4, 2.55], [2.86, 3.0], [3.10, 5.0], [3.45, 10.0], [3.66, 14.0], [3.74, 14.6]], GL_L, mode="sub"),
             ball("punt", [0, -.35, 0], [4.2, 1.9, 4.2], GL_D, mode="sub"),
             ring_("lip", 3.95, 3.62, .34, 14.18, GL_L, 1.0)]
    def mix(p, q, u): return tuple(a+(b-a)*u for a, b in zip(p, q))
    A, B, C_, D_ = (1.55, 3.0, -.5), (-1.55, 14.9, -.9), (-2.15, 16.05, -1.0), (-4.7, 17.6, -1.5)
    M = (-1.85, 15.75, -.95)
    straw = [rod("low", A, B, .43, ST, .0), rod("high", C_, D_, .43, ST, .0)]
    def q(u): return mix(mix(B, M, u), mix(M, C_, u), u)
    for i in range(7):
        straw.append(ball(f"elbow{i}", P(*q(i/6)), .80, ST))
    for i in range(5):
        a = q((i+.5)/5); d = nrm(dif(q(min(1, (i+.8)/5)), q((i+.2)/5)))
        straw.append(ball(f"rib{i}", P(*a), .99, ST_L if False else ST))
    for k, (p0, p1, cnt) in enumerate(((A, B, 5), (C_, D_, 2))):
        for i in range(cnt):
            u = (i+.5)/cnt
            straw.append(rod(f"stripe{k}{i}", mix(p0, p1, u-.14/cnt*1.6), mix(p0, p1, u+.14/cnt*1.6), .455, ST_L, .0))
    straw.append(rod("mouth", mix(C_, D_, .86), mix(C_, D_, 1.12), .28, "#0f5c50", .0, mode="sub"))
    # half a wheel of orange and a bit more, slit over the rim
    R = 3.0
    fr = [cyl("peel", [0, 0, 0], R, .80, PEEL, axis="z", round=.4), cyl("pith_step", [0, 0, 0], R*.89, 2, PITH, axis="z", mode="sub"),
          cyl("pith", [0, 0, 0], R*.90, .76, PITH, axis="z", round=.08)]
    for i in range(10):
        a = i*36+9
        fr.append(grp(f"seg{i}", [poly("wedge", [(-.10, .36), (.10, .36), (R*.235, R*.70), (R*.17, R*.815), (-R*.17, R*.815), (-R*.235, R*.70)], -.44, .44, PULP if i % 2 else "#ffb02e"),
                                  box("juice_line", [0, R*.54, 0], [.06, R*.40, 1.1], PULP_D, mode="seam", blend=.05)], rotate=[0, 0, a]))
    fr.append(cyl("eye", [0, 0, 0], .26, .92, PITH, axis="z", round=.3))
    fr += [ball(f"pore{i}", P((R-.02)*cs(i*23+4), (R-.02)*sn(i*23+4), (.26 if i % 2 else -.22)), .16, "#d86f02", mode="sub") for i in range(16)]
    xs, ys = 4.55, 14.9
    slice_ = [grp("wheel", fr, at=[xs, ys, .3], rotate=[0, 0, -16]),
              box("slit", [3.78, 12.55, .3], [.42, 3.9, 2], PITH, rotate=[0, 0, 3.2], mode="sub")]
    t = old("juice")
    t["layers"].pop("Food", None)
    t["sockets"] = {"juice": {"for": "juice", "at": [0, .115, 0], "size": .068}}
    g = lambda nm, k: [grp(nm, [grp("at_size", k, size=.01)])]
    about = "Mass: a tall glass with a heavy foot, flat-cut facets round its lower part, left empty for the game's juice. Cut: inside, punt, facets, slit in the orange wheel. Added: rounded lip, a green bent straw with ringed bands, a wheel of orange with rind, pith and ten segments on the rim."
    return about, t, [L("Clear_glass", g("glass", glass), .04, .1), L("Plastic", g("straw", straw), .35), L("Fruit", g("orange", slice_), .5)]

def count(x):
    if isinstance(x, list): return sum(count(q) for q in x)
    if "shapes" in x: return count(x["shapes"])
    if "children" in x: return count(x["children"])
    return 1

if __name__ == "__main__":
    for a in (sys.argv[1:] or list(FUN)):
        t, _, only = a.partition(":")
        for c, fn in FUN[t].items():
            if only and c != only: continue
            about, tags, layers = fn()
            (ROOT / DIRS[t] / "candidates" / f"{c}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}), encoding="utf-8")
            print(t, c, count(layers), "shapes")
