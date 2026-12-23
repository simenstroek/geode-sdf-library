"""Native American baskets, pots, hide and bark containers.  python tools/designs/na01.py [id ...]
Geode's paint mode has no effect, so painted patterns are thin raised shapes: pattern clipped to the surface inflated by a millimetre or two."""
import sys, json, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

def off(prof, d): return [[round(max(0, r+d), 4), y] for r, y in prof]
def radius(prof, y):
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
    return prof[-1][0]
def turn(n, a, kids, **k): return grp(n, kids, rotate=[0, a, 0], **k)
def paint(n, shapes, prof, h, c, **k):
    """`shapes` (colour c) laid on the turned surface `prof`, h proud."""
    return grp(n, shapes+[lathe("skin", [0, 0, 0], off(prof, h), c, mode="intersect")], **k)
def band(n, y0, y1, prof, h, c): return paint(n, [cyl("band", [0, (y0+y1)/2, 0], .4, y1-y0, c)], prof, h, c)
def half_ring(n, cx, cy, r, w, z, d, c, up=True, **k):
    return grp(n, [cyl("o", [cx, cy, z], r+w/2, d, c, axis="z"), cyl("i", [cx, cy, z], r-w/2, d+.05, c, axis="z", mode="sub"),
                   box("half", [cx, cy+(.2 if up else -.2), z], [.4, .4, d+.1], c, mode="intersect")], **k)

# ---------------------------------------------------------------- coiled basket
def basket_coiled():
    STRAW, LIGHT, DARK, IN = "#ddbd7c", "#ecd497", "#74402b", "#bd9a5e"
    P = [(.112, 0), (.150, .035), (.172, .09), (.178, .15), (.170, .21), (.163, .265), (.163, .30)]
    n, h = 13, .0215
    coils = []
    for i in range(n):
        y0 = i*h; r = radius(P, y0+h/2) + (.004 if i == n-1 else 0); c = LIGHT if i == n-1 else STRAW
        prof = [[r-.011, y0-.001], [r, y0+.007], [r, y0+h-.007], [r-.011, y0+h+.001]]
        coils.append(lathe(f"coil{i}", [0, 0, 0], prof, c))
        if i < n-1:
            t = (i % 8)/4; a = 5+22*(t if t <= 1 else 2-t)
            angs = [a, -a] + ([30] if i in (2, 3, 4) else [])
            pats = [turn(f"at{j}", q, [box("stitch", [0, y0+h/2, 0], [r*math.radians(9.5 if q != 30 else 14), h*1.05, .05], DARK, repeat=rad(6, r-.012))]) for j, q in enumerate(angs)]
            coils.append(paint(f"dark{i}", pats, prof, .0018, DARK))
    core = lathe("core", [0, 0, 0], [[r-.012, y] for r, y in P[:-1]]+[[.15, n*h-.008]], STRAW)
    cav = lathe("cavity", [0, 0, 0], [[.08, .022], [.128, .045], [.150, .09], [.156, .15], [.149, .22], [.142, .27], [.144, .32]], IN, mode="sub")
    grooves = grp("inner_coils", [cyl("g", [0, .1475, 0], .3, .0045, "#9a7a44", repeat=lin(1, 11, 1, 0, h, 0)),
                                  grp("wall", [lathe("o", [0, 0, 0], [[.132, .045], [.154, .09], [.160, .15], [.153, .22], [.146, .262]], "#9a7a44"),
                                               lathe("i", [0, 0, 0], [[.08, .02], [.12, .045], [.14, .09], [.146, .15], [.139, .22], [.132, .29]], "#9a7a44", mode="sub")], mode="intersect")], mode="sub")
    stitch = box("stitches", [0, .15, 0], [.004, .4, .03], IN, mode="sub", repeat=rad(40, .178))
    return ("Mass: 13 stacked coils (lathe discs with rounded edges) over a lathe core. Paint: dark stitched segments, six-fold, their angle walking "
            "up and down the rows to make stepped diamonds. Cut: one hollow inside. Symmetry: six-fold repeats.",
            {"schema": 1, "is": "basket", "aka": ["coiled basket", "woven basket", "gathering basket", "straw bowl"], "mount": "ground", "layers": {"Straw": {"material": "straw"}}},
            [L("Straw", [core, *coils, cav, grooves], .9)])

# ---------------------------------------------------------------- painted pueblo jar
def jar_pueblo_painted():
    RED, CREAM, BLK = "#bd6143", "#eaddba", "#37302b"
    P = [(.074, 0), (.104, .018), (.142, .065), (.162, .125), (.158, .17), (.132, .22), (.100, .258), (.086, .283), (.085, .305), (.096, .332), (.104, .346)]
    body = lathe("body", [0, 0, 0], [list(p) for p in P], RED, round=0)
    Z = .15
    cav = lathe("cavity", [0, 0, 0], [[0, .02], [.085, .032], [.128, .07], [.146, .125], [.142, .17], [.117, .218], [.082, .258], [.072, .285], [.071, .305], [.082, .335], [.091, .36]], "#8a3f2e", mode="sub")
    # one clipped group per colour (black under red), every motif once and repeated round the jar
    def round_(n, count, R, shapes, a=0): return turn(n, a, [grp("one", shapes, repeat=rad(count, R))])
    def tongue(w, y0, y1, c): return box("tongue", [0, (y0+y1)/2, 0], [w, y1-y0, .12], c, cone=.72)
    Y = .152
    def spiral(w, c):
        return [half_ring("a", 0, Y, .047, w, 0, .09, c, True), half_ring("b", -.008, Y, .039, w, 0, .09, c, False),
                half_ring("c", .001, Y, .030, w, 0, .09, c, True), half_ring("d", -.006, Y, .023, w, 0, .09, c, False),
                half_ring("tail", .078, Y, .031, w, 0, .09, c, False)]
    lines = [cyl(f"line{i}", [0, (p+q)/2, 0], .4, q-p, BLK) for i, (p, q) in enumerate([(.075, .084), (.090, .095), (.210, .219), (.225, .230), (.288, .294), (.301, .307)])]
    stairs = lambda n, x, y: [box(f"{n}{i}", [x+i*.017, y-i*.0125, -.03], [.018, .025, .12], BLK) for i in range(4)]
    black = lines + [round_("tongue_edges", 8, .12, [tongue(.074, .228, .288, BLK)]),
                     round_("ticks", 8, .12, [box("tick", [0, .262, 0], [.013, .055, .12], BLK)], 22.5),
                     round_("scroll_edges", 4, Z, spiral(.021, BLK)),
                     round_("steps", 4, Z, stairs("up", -.026, .206)+stairs("low", -.022, .122), 45)]
    red = [cyl("red_line", [0, .285, 0], .4, .006, RED), round_("tongues", 8, .12, [tongue(.056, .228, .276, RED)]),
           round_("scrolls", 4, Z, spiral(.0125, RED)+[cyl("eye", [-.001, Y, 0], .009, .09, RED, axis="z")])]
    pat = [band("cream", .078, .304, P, .001, CREAM), paint("black_paint", black, P, .002, BLK), paint("red_paint", red, P, .0034, RED)]
    return ("Mass: one lathe jar, narrow foot, round belly, flared neck, hollowed. Paint as thin raised relief: cream ground, black lines, eight shoulder "
            "tongues, four running two-centre scrolls with stair steps between them. Symmetry: four- and eight-fold.",
            {"schema": 1, "is": "jar", "aka": ["pueblo pot", "painted pot", "pottery", "water jar", "olla"], "mount": "ground",
             "layers": {"Terracotta": {"material": "terracotta", "finish": ["painted"]}}},
            [L("Terracotta", [body, *pat, cav], .65)])

# ---------------------------------------------------------------- blackware bowl
def bowl_blackware():
    BLK, MAT, DIM = "#333438", "#63666d", "#2a2b2f"
    P = [(.078, 0), (.104, .009), (.137, .038), (.156, .088), (.155, .118), (.145, .148), (.128, .176), (.123, .187), (.124, .194), (.119, .199)]
    body = lathe("body", [0, 0, 0], [list(p) for p in P], BLK)
    cav = lathe("cavity", [0, 0, 0], [[0, .022], [.082, .030], [.122, .055], [.142, .095], [.139, .130], [.123, .165], [.109, .188], [.111, .225]], DIM, mode="sub")
    def carve(n, shapes, depth, c=MAT):
        return grp(n, shapes+[grp("skin", [cyl("all", [0, .10, 0], .3, .4, c), lathe("keep", [0, 0, 0], off(P, -depth), c, mode="sub")], mode="intersect")])
    N, R, Y, w = 7, .155, .104, .0125
    r = R*math.sin(math.pi/N)/2
    # one period: a crest and a trough that meet upright, each with a smaller curl nested inside
    wave = [half_ring("crest", -r, Y, r, w, 0, .09, MAT, True), half_ring("trough", r, Y, r, w, 0, .09, MAT, False),
            half_ring("curl_a", -r, Y, r*.52, w*.6, 0, .09, MAT, True), half_ring("curl_b", -r*1.17, Y, r*.35, w*.6, 0, .09, MAT, False),
            half_ring("curl_c", r, Y, r*.52, w*.6, 0, .09, MAT, False), half_ring("curl_d", r*1.17, Y, r*.35, w*.6, 0, .09, MAT, True)]
    lines = [cyl(f"line{i}", [0, y, 0], .3, .0055, MAT) for i, y in enumerate([.047, .058, .150, .161])]
    cuts = [grp("grooves", [carve("lines", lines, .003)], mode="sub"),
            grp("wave", [carve("w", [grp("one", wave, repeat=rad(N, R))], .0035)], mode="sub")]
    return ("Mass: one low wide lathe bowl, small foot, round belly, rim slightly drawn in, hollowed. Cut: two ring lines above and below and one continuous "
            "running wave of seven identical S-waves, matt against the polish. Symmetry: seven-fold.",
            {"schema": 1, "is": "bowl", "aka": ["black pottery", "blackware pot", "carved bowl", "clay bowl"], "mount": "ground",
             "layers": {"Terracotta": {"material": "terracotta", "finish": ["polished"]}}},
            [L("Terracotta", [body, cav, *cuts], .28)])

# ---------------------------------------------------------------- pillowed hide (round 2)
def spl(n, pts, c, **k): return {"name": n, "points": [[round(v, 4) for v in p] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}

class Pillow:
    """Front and back bulge: two crossed elliptical cylinders, so the hide is full in the middle and pinched toward every edge."""
    def __init__(s, wx, hy, yc, d, outline): s.wx, s.hy, s.yc, s.d, s.outline = wx, hy, yc, d, outline
    def lens(s, grow, c, **k):
        return grp("lens", [S("cylinder", "across", [0, s.yc, 0], [s.wx+2*grow, 1.0, s.d+2*grow], c),
                            S("cylinder", "down", [0, s.yc, 0], [s.hy+2*grow, 1.4, s.d+2*grow], c, rotate=[0, 0, 90], mode="intersect", blend=.05)], **k)
    def body(s, c): return grp("pillow", [s.lens(0, c), grp("outline", s.outline(c, 0), mode="intersect")])
    def skin(s, n, art, lo, hi, c, clip=(), cut=()):
        """`art` (extruded along z) laid on the bulge between `lo` and `hi` proud of it: beads, seams, the flap."""
        return grp(n, [grp("art", art), s.lens(hi, c, mode="intersect"), s.lens(lo, c, mode="sub"), grp("outline", s.outline(c, 0 if hi < .006 else .004), mode="intersect"), *clip, *cut])
    def z(s, x, y, grow=0):
        a = s.d/2+grow-.008
        return min(a*math.sqrt(max(0, 1-(x/(s.wx/2+grow))**2)), a*math.sqrt(max(0, 1-((y-s.yc)/(s.hy/2+grow))**2)))

def plate(n, x, y, w, h, c, r=0, side=1, **k): return box(n, [x, y, side*.1], [w, h, .2], c, **({"rotate": [0, 0, r]} if r else {}), **k)

def tri(n, x, y, w, h, r, c):
    a = math.degrees(math.atan2(h, w/2)); sn, cs = math.sin(math.radians(a)), math.cos(math.radians(a))
    cut = lambda nm, s_: box(nm, [s_*(w/4+.1*sn), .1*cs, 0], [.3, .2, .6], c, mode="sub", rotate=[0, 0, -s_*a])
    return grp(n, [box("plate", [0, 0, 0], [w, h, .2], c), cut("left", -1), cut("right", 1)], at=[x, y, .1], rotate=[0, 0, r])

def beads(pw, n, y0, y1, w, ys, lift, cream, red, blue, clip=(), cut=()):
    """Beaded band following the bulge: cream ground, blue borders, red edges, a column of diamonds."""
    ym, h = (y0+y1)/2, y1-y0
    def lay(nm, art, up, c): return pw.skin(nm, art, lift-.003, lift+up, c, clip, cut)
    return grp(n, [lay("ground", [plate("g", 0, ym, w, h, cream)], .0016, cream),
                   lay("blue", [plate("b", w/2-.005, ym, .010, h, blue, mirror="x"), *[plate(f"d{i}", 0, y, w*.42, w*.42, blue, 45) for i, y in enumerate(ys) if i % 2 == 0]], .0028, blue),
                   lay("red", [plate("r", w/2-.015, ym, .007, h, red, mirror="x"), *[plate(f"d{i}", 0, y, w*.42, w*.42, red, 45) for i, y in enumerate(ys) if i % 2]], .0029, red),
                   lay("eyes", [plate(f"e{i}", 0, y, w*.19, w*.19, cream, 45) for i, y in enumerate(ys)], .0040, cream)])

# ---------------------------------------------------------------- handled hide bag
def bag_parfleche_handled():
    HIDE, FLAP, SEAM, WELT = "#e6ce9c", "#f8e7bd", "#9a784c", "#c9ab74"
    RED, BLUE, CREAM, LEA = "#a63a2b", "#2f4f7a", "#efe3c2", "#8a5a32"
    a = math.degrees(math.atan2(.024, .30))
    def outline(c, g):
        return [box("field", [0, .15+g/2, 0], [.344+2*g, .30+g, 1], c),
                cyl("corners", [0, .128, 0], .212+g, 1, c, axis="z", mode="intersect", blend=.035),
                box("taper", [.172+g+.1, .15, 0], [.2, .7, 1.2], c, mode="sub", rotate=[0, 0, a], mirror="x")]
    pw = Pillow(.372, .46, .11, .136, outline)
    welt = grp("welt", [grp("o", outline(WELT, .006)), box("thin", [0, .15, 0], [1, 1, .018], WELT, mode="intersect", round=.5)])
    body = [pw.body(HIDE), welt,
            beads(pw, "Bead_lower", .012, .19, .070, [.046, .095, .144], 0, CREAM, RED, BLUE)]
    def motif(n, x, y, r, lift):
        dx, dy = math.sin(math.radians(-r)), math.cos(math.radians(r))
        return [pw.skin(n+"_red", [tri("t", x, y, .080, .064, r, RED)], lift-.003, lift+.0016, RED),
                pw.skin(n+"_cream", [tri("t", x-dx*.004, y-dy*.004, .052, .042, r, CREAM)], lift-.003, lift+.0027, CREAM),
                pw.skin(n+"_blue", [tri("t", x-dx*.008, y-dy*.008, .032, .027, r, BLUE)], lift-.003, lift+.0038, BLUE)]
    body.append(grp("Motifs_low", motif("low", .083, .085, -145, 0), mirror="x"))
    # the flap: a thin sheet over the bulge, its lower edge a curve
    edge_y, R = .150, .62
    disc = lambda c, dy, **k: cyl("curve", [0, edge_y+R+dy, .0], R, .6, c, axis="z", **k)
    front = lambda c: grp("front_and_top", [box("front", [0, .2, .1], [.5, .4, .2], c), box("top", [0, .39, 0], [.5, .2, .4], c)], mode="intersect")
    clip = [disc(FLAP, 0, mode="intersect", blend=.025), box("sides", [0, .25, 0], [.306, .4, .6], FLAP, mode="intersect", blend=.025), front(FLAP)]
    flap = [pw.skin("sheet", [plate("s", 0, .23, .5, .2, FLAP), plate("sb", 0, .34, .5, .12, FLAP, side=-1)], .001, .017, FLAP, clip),
            grp("top_fold", [pw.lens(.017, FLAP), box("cap", [0, .299, 0], [.3, .016, .4], FLAP, mode="intersect"), grp("o", outline(FLAP, .004), mode="intersect")]),
            pw.skin("hem", [plate("s", 0, .23, .5, .2, SEAM)], .012, .0182, SEAM, clip, [disc(SEAM, .008, mode="sub")]),
            beads(pw, "Bead_flap", edge_y, .307, .070, [.188, .236, .280], .017, CREAM, RED, BLUE, clip),
            grp("Motifs_high", motif("high", .087, .238, -35, .017), mirror="x")]
    ky = .156; kz = pw.z(0, ky, .018)+.007
    flap += [ball("knot", [0, ky, kz], [.032, .026, .024], LEA),
             grp("thongs", [spl("cord", [(.004, ky, kz, .0075), (.018, .124, pw.z(.018, .124)+.012, .007), (.024, .082, pw.z(.024, .082)+.008, .0065)], LEA)], mirror="x")]
    def handle(n, side):
        return spl(n, [(x, y, side*z, .0105) for x, y, z in [(-.072, .282, .020), (-.060, .335, .030), (-.038, .388, .035), (0, .406, .036), (.038, .388, .035), (.060, .335, .030), (.072, .282, .020)]], LEA)
    strap = [handle("front", 1), handle("back", -1),
             grp("anchors", [ball("a", [.071, .299, .024], [.030, .030, .024], LEA), ball("b", [.071, .299, -.024], [.030, .030, .024], LEA)], mirror="x")]
    hinge = {"flap": {"layers": ["Leather_flap"], "joint": "hinge", "pivot": [0, .30, -.03], "axis": [1, 0, 0]}}
    return ("Mass: a pillowed hide sack (crossed elliptical cylinders, full in the middle, pinched to a welt at the edges, corners pulled in). Added: a thin flap "
            "lying over the bulge with a curved hem, two round cord handles, knot and thongs. Paint as thin relief following the bulge: beaded band, four triangle motifs. Symmetry: mirror x.",
            {"schema": 1, "is": "bag", "aka": ["hide bag", "beaded bag", "satchel", "pouch", "handbag"], "mount": "ground",
             "layers": {"Leather": {"material": "leather", "hollow": True}, "Leather_flap": {"material": "leather"}, "Leather_strap": {"material": "leather"}},
             "parts": hinge},
            [L("Leather", body, .85), L("Leather_flap", flap, .85), L("Leather_strap", strap, .7)])

# ---------------------------------------------------------------- parfleche envelope
def envelope_parfleche():
    HIDE, FLAP, SEAM, WELT = "#dcc392", "#f7e6bc", "#8f7148", "#c5a771"
    RED, BLUE, CREAM, LEA = "#a63a2b", "#35587f", "#efe3c2", "#9a7240"
    def outline(c, g):
        return [box("field", [0, .2, 0], [.60+2*g, .40+2*g, 1], c),
                cyl("corners", [0, .2, 0], .350+g, 1, c, axis="z", mode="intersect", blend=.05),
                cyl("waist_sides", [.30+1.3-.006+g, .2, 0], 1.3, 1.2, c, axis="z", mode="sub", mirror="x"),
                cyl("waist_top", [0, .40+1.6-.005+g, 0], 1.6, 1.2, c, axis="z", mode="sub"),
                cyl("waist_foot", [0, -1.6+.005-g, 0], 1.6, 1.2, c, axis="z", mode="sub")]
    pw = Pillow(.632, .43, .2, .112, outline)
    welt = grp("welt", [grp("o", outline(WELT, .007)), box("thin", [0, .2, 0], [1, 1, .016], WELT, mode="intersect", round=.5)])
    # side folds: the edge of the hide laid over from each side, running from the bottom corner to the middle
    ang = math.degrees(math.atan2(.20, .275)); ln = math.hypot(.275, .20)
    lip = plate("lip", .1375, .115, ln, .010, SEAM, -ang)
    ties = [plate(f"tie{i}", .275-.275*t, .015+.20*t, .009, .046, LEA, 90-ang-90+20) for i, t in enumerate([.34, .66])]
    body = [pw.body(HIDE), welt,
            grp("folds", [pw.skin("lip", [lip], -.003, .0022, SEAM), pw.skin("ties", ties, -.003, .0045, LEA)], mirror="x"),
            beads(pw, "Bead_lower", .012, .185, .086, [.052, .116], 0, CREAM, RED, BLUE),
            pw.skin("back_seam", [plate("s", .17, .2, .009, .5, SEAM, side=-1, mirror="x")], -.003, .002, SEAM)]
    # flap: a thin sheet over the bulge, pointed, its two edges gently curved
    R = .62
    def vee(c, dy, **k): return grp("vee", [cyl("r", [-.108, .758+dy, 0], R, .6, c, axis="z"), cyl("l", [.108, .758+dy, 0], R, .6, c, axis="z", mode="intersect")], **k)
    front = lambda c: grp("front_and_top", [box("front", [0, .25, .1], [.8, .5, .2], c), box("top", [0, .48, 0], [.8, .18, .4], c)], mode="intersect")
    clip = [vee(FLAP, 0, mode="intersect"), front(FLAP)]
    tip = .758-math.sqrt(R*R-.108**2)
    flap = [pw.skin("sheet", [plate("s", 0, .30, .7, .30, FLAP), plate("sb", 0, .43, .7, .10, FLAP, side=-1)], .001, .015, FLAP, clip),
            grp("top_fold", [pw.lens(.015, FLAP), box("cap", [0, .395, 0], [.7, .018, .4], FLAP, mode="intersect"), grp("o", outline(FLAP, .004), mode="intersect")]),
            pw.skin("hem", [plate("s", 0, .30, .7, .30, SEAM)], .010, .0162, SEAM, clip, [vee(SEAM, .010, mode="sub")]),
            beads(pw, "Bead_flap", tip, .405, .086, [.222, .288, .354], .015, CREAM, RED, BLUE, clip)]
    ky = tip+.006; kz = pw.z(0, ky, .016)+.006
    flap += [ball("knot", [0, ky, kz], [.040, .030, .026], LEA),
             grp("thongs", [spl("cord", [(.004, ky, kz, .008), (.012, .11, pw.z(.012, .11)+.011, .0075), (.018, .045, pw.z(.018, .045)+.008, .007)], LEA)], mirror="x")]
    return ("Mass: a pillowed rawhide pack (crossed elliptical cylinders, full in the middle, pinched to a thin welt, edges drawn in). Added: a thin pointed flap with "
            "curved edges lying over the bulge. Paint as thin relief following the bulge: side fold lips and ties, beaded band with diamonds. Knot and two thongs. Symmetry: mirror x.",
            {"schema": 1, "is": "envelope", "aka": ["parfleche", "rawhide case", "hide pouch", "satchel", "packet"], "mount": "ground",
             "layers": {"Leather": {"material": "leather", "hollow": True}, "Leather_flap": {"material": "leather"}},
             "parts": {"flap": {"layers": ["Leather_flap"], "joint": "hinge", "pivot": [0, .395, -.02], "axis": [1, 0, 0]}}},
            [L("Leather", body, .85), L("Leather_flap", flap, .85)])

# ---------------------------------------------------------------- birchbark box
def box_birchbark():
    BARK, LID, DARK, CORD, WHITE, BLK = "#c4844f", "#d29560", "#4d2e1c", "#d0b07a", "#e8e0cb", "#3a271c"
    W, D, H = .36, .23, .165
    base = [box("walls", [0, H/2, 0], [W, H, D], BARK, round=.12),
            grp("gussets", [box("g", [W/2-.03, .045, D/2], [.006, .13, .012], DARK, rotate=[0, 0, 34])], mirror="x", mode="seam", blend=.005),
            grp("gussets_back", [box("g", [W/2-.03, .045, -D/2], [.006, .13, .012], DARK, rotate=[0, 0, 34])], mirror="x", mode="seam", blend=.005)]
    def bar(n, x, y, z, l, w, r, c, d=.006): return box(n, [x, y, z], [l, w, d], c, rotate=[0, 0, r])
    def chevrons(n, z, s):
        k = []
        for i, (c, grow, lift) in enumerate([(BLK, .010, 0), (WHITE, 0, .0016*s)]):
            h = [grp("v", [bar("up", -.095, .093, z+lift, .062+grow, .015+grow, -40, c), bar("dn", -.095, .055, z+lift, .062+grow, .015+grow, 40, c)]),
                 grp("v2", [bar("up", .095, .093, z+lift, .062+grow, .015+grow, 40, c), bar("dn", .095, .055, z+lift, .062+grow, .015+grow, -40, c)]),
                 box("mid", [0, .074, z+lift], [.014+grow, .056+grow, .006], c, round=.3)]
            k.append(grp(f"c{i}", h))
        return grp(n, k)
    wraps = grp("wraps", [box("turn", [W/2-.022, .075, D/2-.022], [.050, .009, .050], CORD, round=.2)], repeat=lin(1, 3, 1, 0, .013, 0))
    base += [chevrons("front", D/2+.001, 1), chevrons("back", -D/2-.001, -1)]
    corner = [grp("corner_wraps", [wraps], mirror="xz")]
    y0 = .150
    lid = [grp("Lid", [box("slab", [0, y0+.029, 0], [.384, .058, .254], LID, round=.13),
                       box("hem_line", [0, y0+.017, 0], [.5, .006, .4], DARK, mode="seam", blend=.005),
                       box("top_line", [0, y0+.06, 0], [.344, .02, .214], DARK, mode="seam", blend=.005, round=.12)]),
           grp("stitch_front", [box("s", [0, y0+.0545, .1185], [.007, .012, .016], DARK, rotate=[45, 0, 0], repeat=lin(13, 1, 1, .026, 0, 0))]),
           grp("stitch_back", [box("s", [0, y0+.0545, -.1185], [.007, .012, .016], DARK, rotate=[-45, 0, 0], repeat=lin(13, 1, 1, .026, 0, 0))]),
           grp("stitch_ends", [box("s", [.1835, y0+.0545, 0], [.016, .012, .007], DARK, rotate=[0, 0, -45], repeat=lin(1, 1, 7, 0, 0, .027))], mirror="x")]
    top = y0+.058
    def arm(n, c, grow, h): return grp(n, [box("a", [.055, top+h, .032], [.11+grow, .006, .016+grow], c, rotate=[0, -30, 0]),
                                           box("b", [.055, top+h, -.032], [.11+grow, .006, .016+grow], c, rotate=[0, 30, 0])], mirror="x")
    lid += [arm("cross_edge", BLK, .010, .0), arm("cross", WHITE, 0, .0018)]
    knot = [grp("knot", [box("k", [0, top+.005, 0], [.034, .010, .008], CORD, rotate=[0, 35, 0], round=.3), box("k2", [0, top+.006, 0], [.034, .010, .008], CORD, rotate=[0, -35, 0], round=.3)])]
    ties = [grp("latch", [box("cord", [.075, y0+.028, .129], [.010, .062, .008], CORD, round=.4, repeat=lin(3, 1, 1, .013, 0, 0)),
                          box("over", [.075, top+.001, .112], [.010, .008, .036], CORD, repeat=lin(3, 1, 1, .013, 0, 0)),
                          box("band", [.075, y0+.010, .132], [.044, .009, .008], CORD, round=.4)])]
    return ("Mass: a rounded bark box and an overhanging slab lid. Cut: slanted gusset seams at the corners, seams round the lid. Added: slanted stitches round "
            "the lid rim, cord wraps at the four corners, cord latch. Paint as thin relief: white chevrons front and back, crossed bars on the lid. Symmetry: mirror x.",
            {"schema": 1, "is": "box", "aka": ["birchbark box", "bark container", "lidded box", "trinket box"], "mount": "ground",
             "layers": {"Bark": {"material": "birchbark", "hollow": True}, "Rope": {"material": "rope"}, "Bark_lid": {"material": "birchbark", "hollow": True}, "Rope_lid": {"material": "rope"}},
             "parts": {"lid": {"layers": ["Bark_lid", "Rope_lid"], "joint": "loose"}}},
            [L("Bark", base, .85), L("Rope", corner, .9), L("Bark_lid", lid, .85), L("Rope_lid", ties+knot, .9)])

# ---------------------------------------------------------------- open splint basket
def basket_splint():
    GAP, WEFT, STAVE, RIM, IN = "#94693a", "#cda266", "#e2bc80", "#d4aa70", "#96703f"
    P = [(.104, 0), (.138, .02), (.167, .07), (.178, .128), (.172, .175), (.156, .218), (.148, .248)]
    body = lathe("body", [0, 0, 0], [list(p) for p in P], GAP)
    weft = paint("weavers", [cyl("w", [0, .128, 0], .3, .0125, WEFT, repeat=lin(1, 12, 1, 0, .019, 0))], P, .0045, WEFT)
    def staves(n, ang, c):
        return grp(n, [grp("one", [box("stave", [0, .125, 0], [.0085, .36, .12], c, rotate=[0, 0, ang])], repeat=rad(22, .145)),
                       lathe("skin", [0, 0, 0], off(P, .0085), c, mode="intersect")])
    cav = lathe("cavity", [0, 0, 0], [[0, .02], [.11, .03], [.146, .07], [.160, .128], [.154, .175], [.138, .218], [.132, .29]], IN, mode="sub")
    inner = grp("inner_weave", [cyl("g", [0, .128, 0], .3, .006, GAP, repeat=lin(1, 11, 1, 0, .019, 0)),
                                grp("shell", [lathe("o", [0, 0, 0], [[.117, .032], [.151, .07], [.165, .128], [.159, .175], [.143, .218], [.137, .24]], GAP),
                                              box("all", [0, .5, 0], [1, .0001, 1], GAP, mode="sub")], mode="intersect")], mode="sub")
    twist = grp("twist", [grp("lobes", [grp("one", [ball("lobe", [0, 0, 0], [.050, .022, .030], RIM, rotate=[0, 0, 32])], repeat=rad(34, .147))], at=[0, .254, 0])])
    core = grp("rim_core", [cyl("o", [0, .252, 0], .157, .022, RIM, round=.6), cyl("i", [0, .252, 0], .136, .1, RIM, mode="sub")])
    foot = grp("foot", [cyl("o", [0, .008, 0], .116, .016, RIM, round=.5), cyl("i", [0, .008, 0], .09, .1, RIM, mode="sub")])
    return ("Mass: a round lathe wall, hollow and open. Repeats: raised horizontal weavers, 22 slanted splints standing proud of them, grooves inside. "
            "Added: twisted rim of tilted lobes, foot ring. Symmetry: radial.",
            {"schema": 1, "is": "basket", "aka": ["splint basket", "woven basket", "wicker basket", "gathering basket"], "mount": "ground", "layers": {"Wicker": {"material": "wicker"}}},
            [L("Wicker", [body, weft, staves("splints", 24, STAVE), cav, core, twist, foot], .85)])

TYPES = {f.__name__: (cat, f) for cat, f in [("containers", basket_coiled), ("ceramics", jar_pueblo_painted), ("ceramics", bowl_blackware), ("containers", bag_parfleche_handled),
                                              ("containers", envelope_parfleche), ("containers", box_birchbark), ("containers", basket_splint)]}

ROUND2 = {"bowl_blackware", "bag_parfleche_handled", "envelope_parfleche"}

if __name__ == "__main__":
    for name in sys.argv[1:] or TYPES:
        cat, f = TYPES[name]
        d = ROOT / "native_american/props" / cat / name / "candidates"
        about, tags, layers = f()
        (d / ("c02.json" if name in ROUND2 else "c01.json")).write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
        print("wrote", name)
