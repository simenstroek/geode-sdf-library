"""HE07 (hero pieces, Maori): canoe sternpost, calm face with moko, two-faced head post, whalebone patu, hei matau, heru comb.
Usage: python tools/designs/he07.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, horn, L
from he01 import view, round_y, spl, R, curve
from he02 import W, WD, WM, smooth, offset, scaled, spiral
from he05 import WL, TAG_EYE, coil, meander, Skin, face, ridge
B1, B2, BD = "#e3d6b4", "#d3c299", "#b09764"               # bone: body, raised, cut
CORD = "#8a6a42"


def circle3(a, b, c):
    A = np.array([[2*(b[0]-a[0]), 2*(b[1]-a[1])], [2*(c[0]-a[0]), 2*(c[1]-a[1])]]); y = [b[0]**2+b[1]**2-a[0]**2-a[1]**2, c[0]**2+c[1]**2-a[0]**2-a[1]**2]
    m = np.linalg.solve(A, y); return float(m[0]), float(m[1]), math.dist(m, a)
def arc(c, p, q, n):
    """n points from p to q on circle c (the short way)."""
    a, b = [math.atan2(t[1]-c[1], t[0]-c[0]) for t in (p, q)]; b = a+(b-a+math.pi) % (2*math.pi)-math.pi
    return [(c[0]+c[2]*math.cos(t), c[1]+c[2]*math.sin(t)) for t in np.linspace(a, b, n)]
def groove(s, n, pts, w, c, mirror="x", r=.0105, taper=True, **k):
    """A tapering cut of width about w: a tube of radius r whose axis lies above the surface."""
    m = len(pts); o = math.sqrt(max(0, r*r-(w/2)**2)); off = [o]*m
    if taper:
        off[-1] = r*.97; off[-2] = (o+r*.97)/2
        if taper == 2: off[0] = r*.97; off[1] = off[-2]
    return s.lay(n, pts, r, off, c, mode="sub", mirror=mirror, **k)


# ---------------------------------------------------------------- canoe stern (built with the stern to +x, then turned round)
def waka_stern():
    HC, HD, HB = "#8a4a2b", "#43210f", "#6b3820"
    XB = -1.30; A, B, C, D, CX, CY = 2.50, 1.30, .95, .40, -1.60, 1.24; SX, SY, SR = -1.45, 13.15, 12.0
    hz = lambda x, y, g=0: -D+(C+g)*math.sqrt(max(0, 1-((x-CX)/(A+g))**2-((y-CY)/(B+g))**2))
    sheer = lambda x, d: SY-math.sqrt((SR+d)**2-(x-SX)**2)
    hull = lambda n, g, c, **k: grp(n, [ball("side", [CX, CY, -D], [2*(A+g), 2*(B+g), 2*(C+g)], c)], mirror="z", **k)
    top = lambda n, d, c, **k: cyl(n, [SX, SY, 0], SR+d, 6, c, axis="z", **k)
    H = grp("Hull", [hull("shell", 0, HC), top("sheer", 0, HC, mode="sub")])
    def strip(n, g, d0, d1, c): return grp(n, [hull("skin", g, c), top("above", d0, c, mode="sub"), top("below", d1, c, mode="intersect")])
    strakes = [strip("rail", .055, -.035, .055, WL), strip("strake", .030, .05, .31, W), strip("batten", .050, .315, .375, HB)]
    hollow = grp("hollow", [hull("inside", -.075, HB), box("fore", [-1.2, 1.5, 0], [1.75, 4, 3], HB, mode="intersect", blend=.03)], mode="sub")
    section = box("section", [XB+2, 1.5, 0], [4, 6, 4], W, mode="intersect")
    # strake: leaning S leaves, each one bold cut with a shorter one inside its bend
    on = lambda x, d, g, off=0: (x, sheer(x, d), hz(x, sheer(x, d), g)+off)
    leaves = []; xs = np.linspace(-1.20, .36, 9)
    for i, x in enumerate(xs):
        leaves.append(spl(f"leaf{i}", [(*on(x+dx, d, .030, .001), r) for dx, d, r in [(-.105, .262, .012), (-.045, .268, .022), (.005, .215, .024), (.035, .140, .024), (.085, .100, .021), (.120, .125, .012)]], HD, mode="sub", mirror="z"))
    zz = [(*on(x, .300 if i % 2 else .392, .050, .006), .020) for i, x in enumerate(np.linspace(-1.26, .44, 25))]
    # ---- the upright board: between two arcs, cut level at the top
    T, TOP = .060, 2.96
    fa, fb, ft = (-.46, 1.30), (.44, 1.98), (.72, TOP); ab, am, at_ = (.70, 1.14), (1.05, 2.05), (1.30, TOP)
    CF, CA = circle3(fa, fb, ft), circle3(ab, am, at_)
    board = grp("board", [box("plank", [.5, 2.0, 0], [2.2, 2*(TOP-2.0), 2*T], WM), cyl("front_arc", [CF[0], CF[1], 0], CF[2], 1, WM, axis="z", mode="sub"), cyl("aft_arc", [CA[0], CA[1], 0], CA[2], 1, WM, axis="z", mode="intersect")])
    ins = lambda path, d: offset(path, d)
    ye = TOP-.07; F = arc(CF, fa, (CF[0]+math.sqrt(CF[2]**2-(ye-CF[1])**2), ye), 15); K = arc(CA, ab, (CA[0]+math.sqrt(CA[2]**2-(ye-CA[1])**2), ye), 11)
    F = ins(F, -.040); K = ins(K, .045)
    rim = lambda n, p, r, z=T-.01: spl(n, [(x, y, z, r) for x, y in p], WL, mirror="z")
    frame_ = [rim("front_rim", F, .060), rim("aft_rim", K, .062)]
    cut = lambda n, p, r, z, **k: {**spl(n, [(x, y, z, r) for x, y in p], HD, mode="sub", mirror="z"), **k}
    lines = [cut("front_notches", meander(smooth(F[1:-1], 3), .034, .066, .8), .013, T+.046, curvature=0), cut("aft_line", K, .013, T+.050)]
    cap = [box("cap", [1.01, TOP-.03, 0], [.64, .11, 2*T+.13], WL, round=.25), box("cap_line", [1.02, TOP-.03, 0], [1, .02, 1], HD, mode="seam", blend=.012)]
    # running spirals up the middle, joined two and two into an S
    xa = lambda y: CF[0]+math.sqrt(CF[2]**2-(y-CF[1])**2); xb = lambda y: CA[0]+math.sqrt(CA[2]**2-(y-CA[1])**2)
    V = [((xa(y)+xb(y))/2+dx, y, r, t) for y, dx, r, t in ((1.570, .02, .225, .050), (2.000, 0, .205, .046), (2.375, 0, .192, .043), (2.710, 0, .180, .041))]
    co = [coil(x, y, r*.80, .014, 1.75, a, h, t, t*.62, T) for (x, y, r, t), a, h in zip(V, (0, 180, 0, 180), (-1, -1, -1, -1))]
    strands = []
    for n, a, b in (("low", 0, 1), ("high", 2, 3)): strands.append(co[a][::-1]+co[b])
    mid = [(1.00, 2.150, T, .020), (.93, 2.180, T, .034), (.82, 2.190, T, .038), (.72, 2.235, T, .030), (.665, 2.33, T, .014)]
    toe = coil(.17, 1.475, .085, .012, 1.4, 20, 1, .032, .022, T, lead=[(.34, 1.40, .030), (.29, 1.42, .032)])
    strands += [mid, toe]
    rel = [q for i, p in enumerate(strands) for q in ridge(f"strand{i}", p, T, line=[(0, len(p))] if i < 2 else ())]
    rel = [{**q, "mirror": "z"} for q in rel]
    # holes right through where the relief leaves room
    P = np.vstack([curve(p, 8)[:, [0, 1, 3]] for p in strands]+[np.array([(x, y, .062) for x, y in smooth(q, 6)]) for q in (F, K)]); holes = []
    G = [(x, y) for y in np.arange(1.36, TOP-.12, .012) for x in np.arange(xa(y)+.05, xb(y)-.05, .012)]
    dist = np.array([(np.hypot(P[:, 0]-x, P[:, 1]-y)-P[:, 2]).min() for x, y in G])
    for _ in range(9):
        i = int(dist.argmax()); r = dist[i]-.004
        if r < .026: break
        holes.append(cyl(f"pierce{len(holes)}", [*map(lambda v: round(v, 4), G[i]), 0], round(r, 4), 1, HD, axis="z"))
        dist = np.minimum(dist, np.array([math.hypot(G[i][0]-x, G[i][1]-y) for x, y in G])-r-.03)
    keel = [(x, CY-1.179*math.sqrt(1-((x-CX)/2.267)**2)) for x in (-1.45, -1.1, -.7, -.35, -.02, .24)]
    stem = [spl("stem", [(x, y+.02, 0, q) for (x, y), q in zip(keel, (.052, .054, .058, .064, .072, .080))]+[(.44, .70, 0, .088), (.60, .95, 0, .092), (.70, 1.18, 0, .092), (.76, 1.36, 0, .07)], W)]
    foot = [cyl("foot_scroll", [-.43, 1.335, 0], .085, 2*T+.10, WL, axis="z", round=.2), cyl("foot_ring", [-.43, 1.335, 0], .045, 1, HD, axis="z", mode="seam", blend=.013)]
    # guardian at the foot of the board, looking forward along the canoe
    hb = [ball("skull", [0, .46, -.10], [.90, 1.12, .74], W)]
    ff, fs = face(hb, view([0, 0, 0]), g=.024, wide=1.15, pitch=.10, tongue=(.24, .42), fine=False)
    sk = Skin(hb, round_y(-.10)); ff.append(sk.cut("temple", [(82+26*x, .48+.17*y) for x, y in spiral(0, 0, 1, .10, 1.9, 180, -1)], .026))
    fh = lambda x: grp("Guardian", scaled(x, .52), at=[-.40, 1.10, 0], rotate=[0, -90, 0])
    thwart = box("seat", [-1.02, .98, 0], [.17, .07, 1.02], WL, round=.2)
    turn = lambda n, x: grp(n, x, rotate=[0, 180, 0], at=[-.04, 0, 0])
    B_ = grp("Sternpost", [grp("pierced", [board, grp("holes", holes, mode="sub")]), *frame_, *rel, *foot, *cap, *lines])
    wood = [grp("Canoe", [H, *strakes, *stem, hollow, *leaves, section]), thwart, B_, fh(ff)]
    about = "Mass: a hull of two ellipsoids meeting in a keel, hollowed and cut flat at the front; rail, carved strake and batten are the same hull a little larger, clipped by concentric sheer rings. Sternpost: one tall plank between two arcs, rising from the stem, with thick rims, two S strands of double spirals in relief and holes right through between them; notches run up the front rim. A guardian head sits at its foot and looks forward. Mirror z. Shell eyes, lashing over the batten."
    tags = {"schema": 1, "is": "boat_stern", "aka": ["taurapa", "waka", "war canoe", "canoe stern", "sternpost", "ship stern"], "style": ["ornate"], "mount": "water",
            "layers": {"Wood": {"material": "lumber", "finish": ["carved"]}, "Rope": {"material": "rope"}, "Shell": TAG_EYE}}
    return about, tags, [L("Wood", [turn("Stern", wood)], .6), L("Rope", [turn("Lashing", [{**spl("lashing", zz, "#e6dcc0", mirror="z"), "curvature": .6}])], .9), L("Shell", [turn("Eyes", [fh(fs)])], .25)]


# ---------------------------------------------------------------- calm face with moko
def mask_carved():
    """.68 high, .43 wide."""
    base = [ball("skull", [0, .395, 0], [.420, .560, .350], W), ball("temples", [0, .490, .0], [.480, .430, .310], W, blend=.05), ball("jaw", [0, .190, .020], [.315, .380, .320], W, blend=.06), ball("muzzle", [0, .180, .125], [.180, .150, .130], W, blend=.04),
            ball("chin", [0, .062, .120], [.115, .085, .100], W, blend=.03), ball("cheekbone", [.115, .305, .118], [.125, .095, .100], W, blend=.04, mirror="x")]
    s = Skin(base, view([0, 0, 0]))
    brow = smooth([(0, .398), (.045, .432), (.100, .447), (.155, .428), (.188, .385)], 2)
    M = [s.blob("socket", .088, .376, .004, [.158, .104, .098], W, mode="sub", blend=.014),
         s.lay("brow", brow, [.022]*len(brow), [.012-.02*x for x, _ in brow], W, .007),
         s.lay("nose", [(0, .425), (0, .365), (0, .310), (0, .278)], [.019, .019, .024, .029], [.006, .020, .034, .038], W, .014, mirror=None),
         s.blob("wing", .036, .264, .016, [.048, .046, .060], W, blend=.008), s.blob("nostril", .021, .243, .030, [.026, .024, .045], WD, mode="sub", blend=.003)]
    p, _ = s.at(.088, .374, -.036); at = R(p); rt = [-3, 17, 7]
    eye = [ball("eyeball", at, [.122, .070, .066], WL, rotate=rt, mirror="x"),
           grp("lid", [ball("shell", [0, 0, 0], [.140, .088, .082], W), box("edge", [0, .052, 0], [.3, .1, .3], W, mode="intersect")], at=at, rotate=rt, mirror="x"),
           grp("lower_lid", [ball("shell", [0, 0, 0], [.140, .086, .078], W), box("edge", [0, -.068, 0], [.3, .1, .3], W, mode="intersect")], at=at, rotate=rt, mirror="x")]
    mouth = [s.lay("upper_lip", [(0, .190), (.022, .199), (.050, .188), (.078, .172)], [.0135, .0155, .0125, .010], [.004, .004, .001, -.004], W, .003),
             s.lay("lower_lip", [(0, .148), (.030, .150), (.056, .159), (.078, .171)], [.0185, .0175, .0135, .010], [.004, .003, .000, -.004], W, .003),
             s.lay("mouth_line", [(0, .1715), (.022, .175), (.050, .172), (.074, .170)], [.0115, .0115, .0105, .010], [.0065, .0065, .005, .003], WD, mode="sub"),
             groove(s, "philtrum", [(0, .232), (0, .220), (0, .211)], .014, W, mirror=None, taper=False)]
    k = Skin(base+M, view([0, 0, 0])); g = lambda n, pts, w=.0155, **q: groove(k, n, pts, w, WD, **q)
    # forehead: rays that spring from between the brows and sweep over them to the temple, one band notched
    up = lambda d0, d1, m=3: smooth([(.012, .428+d0), (.050, .470+d0), (.105, .490+d1), (.160, .478+d1), (.196, .440+d1)], m)
    r0, r1, r2 = up(.012, .004), up(.050, .040), up(.102, .086)
    mid = [((a[0]+b[0])/2, (a[1]+b[1])/2) for a, b in zip(r0, r1)]
    C = [g("ray0", r0), g("ray1", r1), {**g("ray_notches", meander(mid[1:-1], .0085, .023, .7), .012, taper=False), "curvature": 0}, g("ray2", r2[7:-1], taper=2)]
    C += [g("crest0", smooth([(0, .545), (.022, .572), (.050, .592), (.090, .600)], 2)), g("crest1", smooth([(0, .580), (.020, .604), (.048, .620)], 2)),
          g("crest_scroll", smooth([(.010, .478), (.018, .508), (.036, .530)], 2)[:-1]+spiral(.070, .540, .026, .006, 1.4, 170, -1))]
    # lines from the nose round the mouth to the chin
    n0 = smooth([(.064, .262), (.094, .225), (.108, .178), (.098, .128), (.074, .104)], 3)
    C += [g("fold0", n0), g("fold1", offset(n0, .021)), g("fold2", offset(n0, .042)[1:-1])]
    # cheek and jaw: spirals; chin: two scrolls back to back
    C += [g("cheek", [(.120, .252)][:0]+spiral(.158, .292, .034, .006, 1.7, 215, -1)), g("cheek_sweep", smooth([(.118, .315), (.140, .338), (.172, .342), (.196, .322)], 3)),
          g("chin", [(.012, .108), (.010, .085)]+spiral(.044, .073, .030, .006, 1.6, 170, 1)), g("jaw", smooth([(.176, .222), (.166, .170), (.140, .120)], 3))]
    C += [g("nose_scroll", [(.011, .372), (.017, .335), (.020, .305)], .012), groove(Skin(base+M, view([0, .264, .16], 48)), "wing_scroll", spiral(.004, .002, .014, .004, 1.1, 90, 1), .010, WD)]
    trim = grp("outline", [S("cylinder", "crown", [0, .290, 0], [.740, 1, .740], W, axis="z"), S("cylinder", "chin_arc", [0, .425, 0], [.432, 1, .850], W, axis="z", mode="intersect", blend=.035)], mode="intersect", blend=.008)
    hollow = [ball("hollow", [0, .36, -.03], [.31, .52, .25], WM, mode="sub"), box("wall_side", [0, .5, .5], [2, 2, 1], W, mode="intersect")]
    about = "Mass: skull, jaw, muzzle, chin and cheekbones blended into one calm human face. Cut: eye sockets, nostrils, parted lips, hollow back, flat wall side. Added: brow arch, nose with wings, eyeballs under heavy lids cut to a clean edge, full lips. Moko: tapering grooves laid on the surface that follow the muscles, rays over the brows, folds round the mouth, spirals on cheek and chin. Mirror x."
    tags = {"schema": 1, "is": "mask", "depicts": "human_face", "aka": ["carved face", "moko", "tattooed face", "wooden mask", "whakairo", "wall carving"], "mount": "wall", "layers": {"Wood": {"material": "lumber", "finish": ["carved"]}}}
    return about, tags, [L("Wood", [grp("Face", base+M+eye+mouth+C+[trim]+hollow)], .5)]


# ---------------------------------------------------------------- two-faced head post
def post_head():
    """1.86 high, .80 wide: plain log below and above, between them a head with a face to the front and one to the back."""
    RT = .355; rv = round_y(0); v = lambda u, y: rv(math.degrees(u/RT), y); y0 = .47
    base = [cyl("head_log", [0, .47, 0], RT, .98, W, round=.12), ball("cheeks", [0, .36, .08], [.76, .80, .66], W, blend=.06), ball("brow_mass", [0, .72, .06], [.70, .36, .66], W, blend=.05)]
    F, shell = face(base, v, g=.0155, wide=1.34, pitch=.060, tongue=(.235, .35))
    s = Skin(base, v)
    C = [s.cut("fore1", smooth([(0, .765), (.12, .835), (.26, .880), (.44, .872)], 3), .017), s.cut("fore2", smooth([(0, .850), (.12, .905), (.24, .935)], 3), .016),
         s.cut("temple", spiral(.455, .655, .082, .012, 1.9, 200, -1), .016), s.cut("ear", spiral(.470, .400, .070, .012, 1.7, 160, 1), .015), s.cut("jaw", spiral(.430, .150, .085, .012, 1.9, 120, -1), .016)]
    head = lambda n, x: grp(n, x, at=[0, y0, 0], mirror="z")
    log = lambda n, y, h, hd: [lathe(n, [0, y, 0], [[.33, -h/2], [.40, -h/2+.06], [.405, -h/2+.10], [.405, h/2-.10], [.40, h/2-.06], [.33, h/2]] if hd == 0 else [[.395, -h/2], [.405, -h/2+.02], [.405, h/2-.07], [.33, h/2]] if hd < 0 else [[.33, -h/2], [.405, -h/2+.07], [.405, h/2-.035], [.375, h/2]], W)]
    facets = lambda n, y, h: box(n, [0, y, 0], [.30, h, .10], W, mode="sub", repeat=rad(9, .448))
    top_y, th = 1.62, .46; low_h = .50
    low = [grp("Foot", log("foot_log", low_h/2, low_h, -1)+[facets("adze_flats", low_h/2-.05, low_h)])]
    cap = [grp("Cap", log("cap_log", top_y, th, 1)+[facets("adze_flats", top_y+.05, th), cyl("growth_ring", [0, top_y+th/2, 0], .22, .5, WD, mode="seam", blend=.012)])]
    splits = grp("splits", [box(f"split{i}", [.405*math.sin(a), y, .405*math.cos(a)], [w, h, d], WD, rotate=[0, math.degrees(a), 0]) for i, (a, y, h, w, d) in enumerate(
        [(.35, 1.75, .34, .030, .26), (-.75, 1.71, .42, .036, .34), (1.9, 1.76, .30, .030, .26), (3.6, 1.72, .40, .034, .30), (.9, .10, .36, .030, .20), (-.3, .06, .30, .028, .18), (3.0, .10, .36, .032, .22)])], mode="sub")
    about = "Mass: one log, left plain and adzed below and above, necked in to a head in the round between. Cut: necks, adze flats, drying splits, sockets, open mouth, scrolls at temple, ear and jaw. Added: bulging cheeks and brow mass, brow, nose, lips, long tongue. Built as a half and mirrored in z, so that a face looks out both ways; each face mirrored in x. Shell eyes."
    tags = {"schema": 1, "is": "post", "depicts": "ancestor_face", "aka": ["carved head post", "pou", "tiki post", "tiki head", "totem", "gate post"], "mount": "ground", "layers": {"Wood": {"material": "lumber", "finish": ["carved"]}, "Shell": TAG_EYE}}
    return about, tags, [L("Wood", [*low, *cap, splits, head("Head", F+C)], .6), L("Shell", [head("Eyes", shell)], .25)]


# ---------------------------------------------------------------- bone work
def relief(s, n, pts, r=.0105, h=.0055, mirror="x", taper=True, c=B2):
    """A raised rounded strand of height h on the surface, its ends running out into it."""
    m = len(pts); off = [h-r]*m
    if taper: off[-1] = -r*.80
    return s.lay(n, pts, r, off, c, mirror=mirror)
def loop(n, pts, r, c=CORD): return spl(n, [(*p, r) for p in pts], c)


def patu_whalebone():
    """.50 high. Lens-shaped blade, round grip, butt knob with a cord."""
    Y = .365
    lens = ball("lens", [0, .325, 0], [.240, .470, .062], B1, mode="intersect", blend=.010)
    blade = grp("blade", [cyl("round", [.004, Y+.030, 0], .100, .2, B1, axis="z"), spl("shoulder", [(.004, Y+.03, 0, .098), (0, .300, 0, .088), (-.002, .245, 0, .066), (0, .195, 0, .044), (0, .150, 0, .030)], B1, .02),
                         cyl("bite", [-.106, .326, 0], .036, .3, B1, axis="z", mode="sub"), cyl("bite2", [-.088, .250, 0], .029, .3, B1, axis="z", mode="sub"),
                         cyl("nick", [.103, .290, 0], .012, .3, B1, axis="z", mode="sub"), cyl("nick2", [.083, .238, 0], .010, .3, B1, axis="z", mode="sub"), lens])
    grip = [spl("grip", [(0, .215, 0, .020), (0, .165, 0, .0245), (0, .115, 0, .0235), (0, .075, 0, .0250), (0, .050, 0, .028)], B1, .022), ball("butt", [0, .038, 0], [.088, .076, .058], B1, blend=.014)]
    body = [blade, *grip]
    s = Skin([ball("lens", [0, .325, 0], [.240, .470, .062], B1)], view([0, 0, 0])); rl = lambda n, p, **k: relief(s, n, p, mirror="z", **k); gr = lambda n, p, w=.015: groove(s, n, p, w, BD, mirror="z", taper=2)
    stem_ = smooth([(.004, .168), (.012, .205), (.004, .250), (-.030, .292), (-.056, .345)], 4)
    big = stem_[:-1]+spiral(.006, .388, .064, .008, 2.0, 215, -1, per=12)[1:]
    fern = smooth([(.013, .212), (.026, .232), (.052, .246), (.066, .268)], 3)[:-1]+spiral(.046, .278, .021, .006, 1.0, 330, 1, per=10)
    carve = [rl("sweep", big, h=.0065), rl("fern", fern, h=.0055), gr("under", offset(stem_, .0215)[4:14]), gr("over", smooth([(-.012, .312), (.012, .306), (.040, .314), (.066, .336), (.080, .368)], 3)), gr("over2", smooth([(.078, .318), (.092, .346), (.096, .378)], 3))]
    hole = cyl("cord_hole", [0, .036, 0], .0125, .3, BD, axis="z", mode="sub", blend=.005)
    ring = cyl("grip_ring", [0, .085, 0], .2, .009, BD, mode="seam", blend=.005)
    ring["repeat"] = lin(1, 2, 1, 0, .018, 0)
    c = .0068
    r = .0100
    cord = [loop("loop", [(0, .036, -.034), (0, .034, 0), (0, .034, .036), (.026, .022, .050), (.060, .016, .046), (.086, .020, .030)], r), loop("loop_back", [(0, .036, -.034), (.028, .022, -.040), (.062, .014, -.014), (.086, .020, .022)], r),
            ball("knot", [.092, .021, .027], [.034, .032, .034], CORD), loop("end", [(.094, .021, .027), (.118, .020, .034), (.138, .012, .036)], r), loop("end2", [(.094, .021, .027), (.116, .030, .020), (.134, .034, .016)], r)]
    about = "Mass: a bone club, its blade an outline of a disc and a tapered strand clipped by a flat ellipsoid, so it is thick in the middle and thin at the edge; blended into a round grip and butt knob. Cut: two bites and two nicks in the edges, cord hole, grip lines. Added: a raised double spiral and a fern curl that follow the bulge, on both sides (mirror z). The outline is not symmetric. Cord with a knot through the butt."
    tags = {"schema": 1, "is": "club", "aka": ["patu", "patu paraoa", "bone club", "whalebone club"], "mount": "held", "layers": {"Bone": {"material": "bone", "finish": ["polished"]}, "Rope": {"material": "rope"}}}
    return about, tags, [L("Bone", [grp("Patu", body+[ring]+carve+[hole])], .28), L("Rope", cord, .9)]


def pendant_hei_matau():
    """Hook .30 high, .18 wide, with cord .40 (3 x life size)."""
    lens = ball("lens", [-.002, .135, 0], [.206, .410, .072], B1)
    shank = spl("shank", [(.006, .266, 0, .0300), (-.012, .232, 0, .0285), (-.036, .185, 0, .0300), (-.052, .130, 0, .0320), (-.038, .076, 0, .0400), (.002, .044, 0, .0430), (.036, .052, 0, .0400), (.057, .082, 0, .0270)], B1)
    tip = (.0487, .2337); q = circle3(tip, (.047, .122), (.030, .055))       # two arcs that cross in the point
    point = grp("point", [cyl("outer", [-.105, .122, 0], .190, .2, B1, axis="z"), box("right_side", [.25, .15, 0], [.44, .22, 1], B1, mode="intersect"), cyl("inner", [q[0], q[1], 0], q[2], 1, B1, axis="z", mode="sub")])
    barb = almond("barb", [.033, .152, 0], .019, .049, .2, B1, rotate=[0, 0, -30], blend=.010)
    tooth = almond("shank_barb", [-.032, .247, 0], .017, .038, .2, B1, rotate=[0, 0, -45], blend=.012)
    clip = {**lens, "mode": "intersect", "blend": .010}
    limb = grp("limb", [point, barb, ball("thin", [.052, .112, 0], [.120, .262, .066], B1, mode="intersect", blend=.004)], blend=.010)
    outline = [shank, limb, tooth, cyl("throat", [.019, .105, 0], .0225, .3, B1, axis="z", mode="sub", blend=.002),
               cyl("shank_notch", [-.061, .208, 0], .0135, .3, B1, axis="z", mode="sub", blend=.002), cyl("foot_bite", [.030, .012, 0], .0175, .3, B1, axis="z", mode="sub", blend=.002), clip]
    body = [grp("hook", outline)]
    s = Skin([shank, clip], view([0, 0, 0]))
    line = smooth([(-.016, .226), (-.034, .188), (-.049, .145), (-.050, .102)], 3)
    koru = line[:-1]+spiral(-.016, .058, .036, .007, 1.45, 140, 1, per=12)
    carve = [relief(s, "koru", koru, h=.0050, mirror="z"),
             groove(s, "leaf0", offset(line, .0175)[2:9], .012, BD, mirror="z", taper=2), groove(s, "leaf1", offset(line, -.0175)[3:9], .012, BD, mirror="z", taper=2)]
    hole = cyl("cord_hole", [.004, .272, 0], .0125, .3, BD, axis="z", mode="sub", blend=.004)
    r = .0068; hy = .272; r = .010
    cord = [loop("loop", [(.004, hy+.004, -.036), (.004, hy+.002, 0), (.004, hy+.004, .036), (.004, hy+.026, .036), (.004, hy+.050, .012)], r), loop("loop_back", [(.004, hy+.004, -.036), (.004, hy+.026, -.034), (.004, hy+.050, -.008)], r),
            ball("knot", [.004, hy+.056, .002], [.036, .026, .036], CORD), cyl("whip", [.004, hy+.070, .002], .0165, .012, CORD, round=.4),
            loop("end_l", [(.002, hy+.066, .002), (-.012, hy+.086, .002), (-.028, hy+.104, .002)], r), loop("end_r", [(.006, hy+.066, .002), (.020, hy+.086, .002), (.036, hy+.104, .002)], r)]
    about = "Mass: a fat tapered strand for shank and bend, with the point an arc that narrows to nothing; the whole hook clipped by a flat ellipsoid, so it is full in the middle and thin at the edges. Cut: round throat that leaves a clean barb, bite in the foot, cord hole. Added: barbs on point and shank, one raised koru strand down the shank with leaf cuts beside it, on both faces (mirror z). The outline is not symmetric."
    tags = {"schema": 1, "is": "pendant", "depicts": "fish_hook", "aka": ["hei matau", "fish hook necklace", "bone hook", "amulet"], "mount": "held", "scale": 3, "layers": {"Bone": {"material": "bone", "finish": ["polished"]}, "Rope": {"material": "rope"}}}
    return about, tags, [L("Bone", [grp("Matau", body+carve+[hole])], .25), L("Rope", cord, .9)]


def comb_heru():
    """.38 high, .21 wide (2 x life size)."""
    yt = .205                                                  # root of the teeth
    lens = ball("lens", [0, .262, 0], [.250, .330, .050], B1)
    out = [box("shoulders", [0, .222, 0], [.208, .068, .2], B1, round=.30), ball("body", [0, .262, 0], [.150, .120, .2], B1, blend=.012), ball("crown", [0, .338, 0], [.150, .084, .2], B1, blend=.012),
           ball("lobe", [.062, .326, 0], [.054, .058, .2], B1, blend=.010, mirror="x"), cyl("waist", [.083, .283, 0], .0275, .4, B1, axis="z", mode="sub", mirror="x", blend=.002),
           {**lens, "mode": "intersect", "blend": .014}]
    teeth = grp("Teeth", [lathe("tooth", [0, 0, 0], [[0, -.112], [.0035, -.108], [.0062, -.080], [.0086, -.030], [.0094, .015], [.0094, .096]], B1)], at=[0, .112, 0], repeat=lin(8, 1, 1, .0266, 0, 0))
    s = Skin([lens], view([0, 0, 0])); q = lambda n, p, h=.0055: {**relief(s, n, p, h=h), "mirror": "xz"}; g = lambda n, p, w=.0115, **k: {**groove(s, n, p, w, BD, **k), "mirror": "xz"}
    carve = [q("shoulder_koru", smooth([(.016, .300), (.022, .270), (.030, .240), (.050, .216)], 2)[:-1]+spiral(.066, .232, .0225, .006, 1.2, 230, 1, per=10)),
             q("crown_koru", smooth([(.016, .300), (.024, .318), (.040, .336)], 2)[:-1]+spiral(.054, .330, .017, .006, 1.0, 140, -1, per=10)),
             g("chevron0", [(0, .214), (.012, .224), (.022, .240)], taper=False), g("chevron1", [(0, .240), (.008, .248), (.013, .260)], taper=False), g("chevron2", [(0, .266), (.004, .274), (.005, .286)], taper=False)]
    hole = S("cylinder", "cord_hole", [0, .338, 0], [.026, .3, .034], BD, axis="z", mode="sub", blend=.004)
    line = box("tooth_line", [0, yt-.004, 0], [1, .008, 1], BD, mode="seam", blend=.0045)
    about = "Mass: a bone plate, its outline of shoulders, body, crown and two lobes blended and clipped by a flat ellipsoid, so it swells in the middle and thins to the edge. Cut: two round waists, cord hole, a line above the teeth. Repeat: one turned, tapering tooth, eight times. Added: raised koru strands that branch from the waist to shoulder and crown, chevrons between. Mirror x and z."
    tags = {"schema": 1, "is": "comb", "aka": ["heru", "hair comb", "bone comb", "hair ornament"], "mount": "held", "scale": 2, "layers": {"Bone": {"material": "bone", "finish": ["polished"]}}}
    return about, tags, [L("Bone", [grp("Heru", [grp("plate", out), teeth, line]+carve+[hole])], .28)]


TYPES = {"waka_stern": "maori/props/vehicles", "mask_carved": "maori/architecture/carvings", "post_head": "maori/architecture/posts", "patu_whalebone": "maori/props/weapons", "pendant_hei_matau": "maori/props/jewellery", "comb_heru": "maori/props/jewellery"}
if __name__ == "__main__":
    TMP = ROOT / "_scratch/he07"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
