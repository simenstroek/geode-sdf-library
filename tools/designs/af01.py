"""AF01: African stools, headrest, wooden door lock and three masks.
Usage: python tools/designs/af01.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he02 import front, spl, on, smooth, rod, lens
TMP = ROOT / "_scratch/af01"

def tags(is_, aka, mount, layers, **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def chain(n, pts, r, c, **k):
    return grp(n, [rod(f"{n}{i}", a, b, r, c, **k) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
def saddle(n, half, top, sag, t, depth, c, **k):
    """Seat or neck rest curved up to its ends: a ring about z, clipped to |x| < half."""
    R = (half*half+sag*sag)/(2*sag); cy = top+R
    return grp(n, [cyl("under", [0, cy, 0], R+t, depth, c, axis="z", round=.02),
                   cyl("scoop", [0, cy, 0], R, depth+1, c, axis="z", mode="sub"),
                   box("ends", [0, top+sag-t, 0], [2*half, 2*(sag+t)+.02, depth+.1], c, mode="intersect", round=.04, blend=.004)], **k)


W, WD, WL = "#8a5732", "#4a2e1b", "#a56e43"

def stool_crossed():
    seat = saddle("seat", .28, .385, .068, .046, .235, WL)
    lips = grp("lips", [cyl("lip", [.268, .433, 0], .019, .245, W, axis="z", round=.25, blend=.006)], mirror="x")
    x = grp("cross", [grp("bar_a", [box("bar", [0, 0, 0], [.068, .56, .105], W, round=.05)], at=[0, .205, 0], rotate=[0, 0, 44]),
                      grp("bar_b", [box("bar", [0, 0, 0], [.068, .56, .105], W, round=.05)], at=[0, .205, 0], rotate=[0, 0, -44]),
                      grp("grooves", [box("g", [.02, 0, 0], [.007, .5, .2], WD), box("g2", [-.02, 0, 0], [.007, .5, .2], WD)], at=[0, .205, 0], rotate=[0, 0, 44], mode="seam", blend=.005),
                      grp("grooves_b", [box("g", [.02, 0, 0], [.007, .5, .2], WD), box("g2", [-.02, 0, 0], [.007, .5, .2], WD)], at=[0, .205, 0], rotate=[0, 0, -44], mode="seam", blend=.005),
                      box("height", [0, .2, 0], [.7, .34, .3], W, mode="intersect")])
    def rh(n, a, b, d, c, **k):   # rhombus prism: half width a, half height b (a turned cube squashed by two clips)
        s = a*b/math.hypot(a, b)*2; t = math.degrees(math.atan2(a, b))
        return grp(n, [grp("p", [box("s1", [0, 0, 0], [s, 2, d], c)], rotate=[0, 0, t]),
                       grp("q", [box("s2", [0, 0, 0], [s, 2, d], c)], rotate=[0, 0, -t], mode="intersect")], **k)
    frame = grp("diamond", [rh("outer", .212, .136, .066, W), rh("inner", .135, .086, .3, WD, mode="sub")], at=[0, .207, 0])
    boss = grp("boss", [rh("plate", .056, .062, .088, WL), rh("sink", .03, .033, .2, WD, mode="seam", blend=.006)], at=[.168, .207, 0], mirror="x")
    base = [box("base", [0, .022, 0], [.47, .044, .23], W, round=.08), box("base_line", [0, .044, 0], [.41, .014, .17], WD, mode="seam", blend=.006)]
    about = "Mass: saddle seat (ring about z clipped to length), flat foot board, two crossed planks. Added: rhombus frame interlaced behind the cross with a carved boss at each side point. Seams: two grooves down each plank, inset line on the foot board. Mirror x."
    return about, tags("stool", ["crossed leg stool", "african stool", "x stool", "carved seat"], "ground", {"Wood": {"material": "lumber"}}), [L("Wood", [*base, x, frame, boss, seat, lips], .55)]

def headrest():
    top = saddle("rest", .15, .214, .044, .027, .085, WL)
    base = lathe("foot", [0, 0, 0], [[0, 0], [.066, .001], [.070, .008], [.066, .016], [.056, .024], [.047, .034], [.041, .043], [.039, .050], [0, .052]], W)
    knob = [cyl("boss", [0, .056, 0], .028, .014, W, round=.3, blend=.003)]
    cuts = [box("rib", [0, .022, 0], [.0045, .034, .17], WD, mode="seam", blend=.004, rotate=[0, a, 0]) for a in (0, 45, 90, 135)]
    band = cyl("band", [0, .041, 0], .075, .005, WD, mode="seam", blend=.004)
    legs = spl("leg", [(.034, .040, 0, .013), (.030, .085, 0, .0105), (.037, .135, 0, .0105), (.054, .175, 0, .0115), (.078, .207, 0, .014)], W, .004, mirror="x")
    strap = chain("strap", [(x, y, 0) for x, y in smooth([(-.138, .238), (-.143, .19), (-.137, .13), (-.115, .072), (-.085, .045), (-.053, .036)], 3)], .0065, "#6e3f27", blend=0)
    lug = cyl("lug", [-.137, .236, 0], .010, .095, "#5a3320", axis="z", round=.4)
    about = "Mass: crescent neck rest (ring about z clipped), a turned conical foot with a knob. Added: two bowed legs, a leather carrying loop from one end of the rest to the foot. Seams: facets and a ring round the foot. Legs mirror x; the strap is on one side."
    return about, tags("headrest", ["neck rest", "wooden pillow", "african headrest"], "ground", {"Wood": {"material": "lumber"}, "Leather": {"material": "leather"}}), [
        L("Wood", [base, *knob, *cuts, band, legs, top], .45), L("Leather", [strap, lug], .7)]

def lock_door():
    D = .064; y0 = .252
    body = [box("plank", [0, .244, 0], [.28, .345, D], W, round=.03),
            box("prong_up", [.105, .440, 0], [.062, .10, D], W, round=.07, mirror="x"),
            box("prong_down", [.105, .047, 0], [.062, .094, D], W, round=.07, mirror="x"),
            box("centre_joint", [0, .244, 0], [.009, .36, .2], WD, mode="seam", blend=.007),
            box("rail_top", [0, .386, 0], [.32, .009, .2], WD, mode="seam", blend=.007),
            box("rail_low", [0, .102, 0], [.32, .009, .2], WD, mode="seam", blend=.007)]
    def teeth(n, x, y, m, p, s, **k): return grp(n, [box("tooth", [0, 0, D/2], [s, s, .016], WD, rotate=[0, 0, 45])], at=[x, y, 0], repeat=lin(m, 1, 1, p, 0, 0), mode="sub", **k)
    body += [teeth("zig_top", 0, .4165, 6, .030, .019), teeth("zig_low", 0, .0715, 6, .030, .019)
             ]
    body += [box("ear_line", [.105, .462, 0], [.09, .008, .2], WD, mode="seam", blend=.006, mirror="x"),
             box("leg_line", [.105, .030, 0], [.09, .008, .2], WD, mode="seam", blend=.006, mirror="x")]
    # keeper straps: full-depth blocks over the bolt with rounded ends
    keep = grp("keeper", [box("bridge", [0, 0, .060], [.046, .185, .09], WL, round=.04),
                          cyl("end", [0, .092, .060], .023, .09, WL, axis="z", round=.1), cyl("end_low", [0, -.092, .060], .023, .09, WL, axis="z", round=.1),
                          box("channel", [0, 0, .056], [.2, .058, .056], WD, mode="sub")], at=[.078, y0, 0], mirror="x")
    pegs = [cyl("peg_up", [.078, y0+.09, .102], .0145, .022, "#4a4540", axis="z", round=.45, mirror="x"),
            cyl("peg_dn", [.078, y0-.09, .102], .0145, .022, "#4a4540", axis="z", round=.45, mirror="x")]
    bolt = [box("bar", [-.033, y0, .0565], [.437, .062, .059], WL, round=.05),
            box("neck", [.19, y0, .0565], [.02, .034, .034], WD),
            box("knob", [.225, y0, .0565], [.052, .066, .062], WL, round=.08),
            box("tooth", [-.215, y0, .0565], [.008, .2, .2], WD, mode="seam", blend=.006),
            box("line", [-.05, y0, .086], [.29, .007, .012], WD, mode="seam", blend=.005)]
    about = "Mass: a thick plank with two prongs above and two below. Cut: joint lines, rows of notches. Added: two keeper bridges with round ends and iron pegs, each with a channel the bolt runs in; the sliding bolt with its knob on a neck. Mirror x for body and keepers."
    t = tags("lock", ["door lock", "wooden bolt", "dogon lock", "latch", "door bolt"], "wall",
             {"Wood": {"material": "lumber"}, "Metal": {"material": "iron"}, "Wood_bolt": {"material": "lumber"}},
             parts={"bolt": {"layers": ["Wood_bolt"], "joint": "slide", "pivot": [0, y0, .056], "axis": [1, 0, 0]}})
    return about, t, [L("Wood", body+[keep], .65), L("Metal", pegs, .5, .7), L("Wood_bolt", bolt, .55)]

def stool_lattice():
    def disc(n, y, h, extra):
        return grp(n, [lathe("turned", [0, y, 0], [[0, 0], [.228, .001], [.246, h*.14], [.255, h*.34], [.256, h*.55], [.250, h*.78], [.236, h*.93], [.218, h], [0, h+.001]], W), *extra])
    top = disc("top", .375, .095, [cyl("dish", [0, .475, 0], .207, .03, WL, mode="sub", blend=.006)])
    bot = disc("bottom", 0, .085, [])
    n = 8; p = .0872; s = .0395; step = 180/n
    cutters = []
    for i in range(n):
        for nm, a, y, m in (("even", i*step, .225, 3), ("odd", (i+.5)*step, .225, 4)):
            cutters.append(grp(f"{nm}{i}", [grp("row", [box("diamond", [0, 0, 0], [.6, s, s], "#4a2a17", rotate=[45, 0, 0])], at=[0, y, 0], repeat=lin(1, m, 1, 0, p, 0))], rotate=[0, a, 0], mode="sub"))
    lattice = grp("lattice", [cyl("drum", [0, .228, 0], .224, .32, WL), cyl("hollow", [0, .228, 0], .186, .5, WD, mode="sub"), *cutters])
    lines = [cyl("line_top", [0, .392, 0], .3, .007, WD, mode="seam", blend=.006), cyl("line_low", [0, .066, 0], .3, .007, WD, mode="seam", blend=.006)]
    about = "Mass: two thick turned discs (the top one dished) joined by a thin-walled drum. Cut: the drum is pierced by one diamond cutter repeated up and round, leaving a crossing lattice. Seams: a turned line on each disc."
    return about, tags("stool", ["drum stool", "lattice stool", "bamileke stool", "african stool", "side table"], "ground", {"Wood": {"material": "lumber", "hollow": False}} if False else {"Wood": {"material": "lumber"}}), [
        L("Wood", [lattice, top, bot, *lines], .5)]

def stool_four_legs():
    seat = saddle("seat", .232, .292, .062, .047, .25, WL)
    legs = grp("legs", [spl("leg", [(.128, .266, .058, .035), (.135, .21, .070, .034), (.150, .12, .082, .032), (.168, .05, .095, .034), (.188, -.012, .106, .042)], W, .006, mirror="xz"),
                        box("floor", [0, .25, 0], [.8, .5, .6], W, mode="intersect")])
    lines = [box("end_line", [.196, .34, 0], [.007, .2, .4], WD, mode="seam", blend=.006, mirror="x")]
    about = "Mass: a saddle seat curved up to its ends (ring about z, clipped). Added: four round legs that splay and flare at the foot, cut flat on the floor. Seams: one line near each end. Mirror x and z."
    return about, tags("stool", ["four legged stool", "african stool", "curved seat", "low seat"], "ground", {"Wood": {"material": "lumber"}}), [L("Wood", [legs, seat, *lines], .55)]


# ---------------------------------------------------------------- masks
def mask_dan():
    """Polished near-black egg face, high ridged forehead, slit eyes in cut lids, parted lips, pointed chin, raffia ruff."""
    F, FD, FH = "#47291a", "#100805", "#63402a"
    mass = [ball("forehead", [0, .232, .016], [.190, .222, .160], F),
            ball("jaw", [0, .168, .016], [.176, .232, .138], F, blend=.035),
            ball("chin", [0, .058, .046], [.046, .064, .056], F, blend=.035),
            # flat planes from the cheekbones down to a pointed chin
            box("jaw_plane", [.0935, .057, 0], [.10, .24, .4], F, rotate=[0, 0, -33], mode="sub", blend=.012, mirror="x"),
            ball("socket", [.043, .193, .103], [.078, .048, .056], F, mode="sub", blend=.006, mirror="x"),
            ball("cheek_hollow", [.066, .105, .098], [.050, .070, .030], F, mode="sub", blend=.018, mirror="x"),
            box("philtrum", [0, .126, .107], [.007, .020, .016], F, mode="sub", blend=.004)]
    z = front(mass)
    # nose: a straight wedge, two flat sides meeting in a narrow ridge
    top, bot = z(0, .220)+.002, z(0, .138)+.024
    tilt = math.degrees(math.atan2(bot-top, .082))
    nose = grp("nose", [box("stock", [0, 0, 0], [.032, .086, .052], F, round=.02),
                        box("side", [.0262, 0, .0235], [.04, .2, .09], F, rotate=[0, -28, 0], mode="sub", mirror="x")],
               at=[0, .178, (top+bot)/2-.024], rotate=[-tilt, 0, 0], blend=.004)
    zt = bot
    tip = [ball("tip", [0, .140, zt-.010], [.019, .016, .020], F, blend=.005),
           ball("wing", [.0135, .1385, zt-.018], [.021, .017, .026], F, blend=.003, mirror="x"),
           ball("nostril", [.0095, .1305, zt-.010], [.010, .008, .018], FD, mode="sub", mirror="x")]
    # lids: two domed almonds under each brow, parted by a slit
    ze = z(.043, .187, 1)
    lids = [grp("eye", [lens("lid", [0, 0, 0], .0335, .0165, .017, FH),
                        lens("slit", [0, -.0025, .010], .029, .0036, .03, FD, mode="sub")],
                at=[.043, .187, ze-.003], rotate=[0, 0, 3], mirror="x")]
    brow = spl("brow", on(z, smooth([(.007, .208), (.020, .227), (.045, .235), (.072, .226), (.089, .200)], 3), .010, -.0062), FH, .0015, mirror="x")
    ridge = spl("forehead_ridge", on(z, [(0, .240), (0, .265), (0, .290), (0, .315)], .010, -.0088), F, .006)
    zm = z(0, .095)
    lips = [grp("lips", [lens("upper", [0, .1075, zm-.008], .033, .0135, .024, FH), lens("lower", [0, .0800, zm-.010], .029, .0150, .025, FH),
                         ball("cupid", [0, .1235, zm+.015], [.015, .017, .07], F, mode="sub", blend=.003)]),
            lens("mouth", [0, .0942, zm+.006], .026, .0055, .03, FD, mode="sub")]
    hollow = [ball("hollow", [0, .185, -.012], [.150, .250, .11], FD, mode="sub"), box("back", [0, .2, .5], [1, 1, 1], F, mode="intersect")]
    face = mass+[nose, *tip, *lids, brow, ridge, *lips, *hollow]

    # raffia: a thick ring, then two rows of tapered tufts combed back and down over it
    RA, RB, RC = "#c2a064", "#a3824a", "#8a6b38"
    edge = [(0, .337), (.040, .330), (.072, .309), (.092, .270), (.098, .222), (.092, .175), (.079, .132), (.056, .085), (.030, .048), (0, .030)]
    path = smooth(edge, 6)
    dist = [0.]
    for p0, p1 in zip(path, path[1:]): dist.append(dist[-1]+math.dist(p0, p1))
    def along(d):
        i = max(1, next((i for i, q in enumerate(dist) if q >= d), len(path)-1)); p0, p1 = path[i-1], path[i]
        t = (d-dist[i-1])/max(1e-9, dist[i]-dist[i-1]); l = math.dist(p0, p1); u = ((p1[0]-p0[0])/l, (p1[1]-p0[1])/l)
        return (p0[0]+u[0]*t*l, p0[1]+u[1]*t*l), u, (-u[1], u[0])
    ruff = [spl("core", [(x*1.03, y, .002, .012) for x, y in edge], RC, mirror="x")]
    low = [.030-.012]
    ruff.append(spl("crown", [(0, .357, .016, .0118), (.022, .354, .013, .0108), (.042, .343, .008, .010)], RA, .0045, mirror="x"))
    def tuft(n, d, out, zr, ze_, length, col):
        p, u, nr = along(d)
        if nr[0]*p[0]+nr[1]*(p[1]-.18) < 0: nr = (-nr[0], -nr[1])
        down = max(0., (.14-p[1])/.11)      # by the chin the tufts hang straight
        v = (u[0]*(1-down*.7)+nr[0]*.34, u[1]*(1-down*.7)+nr[1]*.34-down*.9); l = math.hypot(*v); v = (v[0]/l, v[1]/l)
        a = (max(.006, p[0]+nr[0]*out), p[1]+nr[1]*out)
        m = (max(.006, a[0]+v[0]*length*.5+nr[0]*.008), a[1]+v[1]*length*.5+nr[1]*.008)
        e = (max(.006, a[0]+v[0]*length), a[1]+v[1]*length)
        low.append(e[1]-.010)
        ruff.append(spl(n, [(*a, zr, .0118), (*m, (zr+ze_)/2+.003, .0108), (*e, ze_, .010)], col, .0045, mirror="x"))
    for i in range(21):
        tuft(f"inner{i}", dist[-1]*(i+.3)/21, .008, .022, .006, .040+.018*((i*5) % 4)/3, RA if i % 3 else RB)
    for i in range(21):
        tuft(f"outer{i}", dist[-1]*(i+.8)/21, .017, .008, -.012, .042+.024*((i*3) % 5)/4, RB if i % 3 else RA)
    about = "Mass: egg face with a high domed forehead, cut by two flat jaw planes to a pointed chin. Cut: eye sockets that leave a clean brow edge, cheek hollows, lid slits, nostrils, the parted mouth, hollow back. Added: lid almonds, arched brow edges, a faint central forehead ridge, a straight wedge nose, two sharp-edged lips. A thick raffia ring with two rows of tapered tufts lying back and down, uneven lengths. Mirror x."
    t = tags("mask", ["dan mask", "raffia mask", "face mask", "tribal mask", "african mask"], "wall",
             {"Wood": {"material": "lumber"}, "Raffia": {"material": "raffia"}}, depicts="face")
    lift = [0, round(-min(low), 4), 0]
    return about, t, [L("Wood", [grp("face", face, at=lift)], .28), L("Raffia", [grp("fringe", ruff, at=lift)], .95)]

def mask_plank():
    """Tall curved board with a U notch: painted zigzags, goggle eyes, ridge nose, round mouth."""
    B, BD, C, K = "#5a3c28", "#2b1b10", "#e2d6b8", "#2b2320"
    zc = -.135
    def outline(c, **k):
        return grp("outline", [box("sides", [0, .365, 0], [.29, .47, .8], c, round=.0),
                               S("cylinder", "chin", [0, .132, 0], [.29, .8, .264], c, axis="z", blend=.004)], mode="intersect", **k)
    def shell(n, ro, ri, c, **k):
        return grp(n, [cyl("o", [0, .3, zc], ro, .7, c), cyl("i", [0, .3, zc], ri, .8, c, mode="sub"), outline(c),
                       box("front_half", [0, .3, .1], [.5, .8, .28], c, mode="intersect"),
                       S("cylinder", "notch", [0, .605, 0], [.19, .8, .25], c, axis="z", mode="sub"),
                       cyl("eyehole", [.062, .305, 0], .021, .8, BD, axis="z", mode="sub", mirror="x")], **k)
    def bar(n, a, b, w, c, **k):
        dx, dy = b[0]-a[0], b[1]-a[1]
        return box(n, [(a[0]+b[0])/2, (a[1]+b[1])/2, .05], [math.hypot(dx, dy), w, .2], c, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], **k)
    # cream field: everything under a V
    ang = math.degrees(math.atan2(.11, .145))
    n_ = (-math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    cream = [box("field", [0, .24, .05], [.262, .48, .2], C),
             box("dark_top", [.0725+n_[0]*.1, .412+n_[1]*.1, .05], [.26, .2, .3], C, mode="sub", rotate=[0, 0, ang], mirror="x"),
             box("chin_strip", [0, .05, .05], [.064, .11, .3], C, mode="sub")]
    cream = grp("cream", cream+[shell("clip", .2225, .205, C, mode="intersect")])
    ink = []
    def band(n, a, b, teeth):
        out = [bar(n, a, b, .012, K, mirror="x")]
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); u = (dx/l, dy/l); v = (-u[1], u[0])
        if v[1] > 0: v = (-v[0], -v[1])
        if teeth:
            m = int((l-.02)/.031)
            for i in range(m):
                d = .02+i*.031; p = (a[0]+u[0]*d+v[0]*.021, a[1]+u[1]*d+v[1]*.021)
                out.append(box(f"{n}_t{i}", [p[0], p[1], .05], [.019, .019, .2], K, rotate=[0, 0, math.degrees(math.atan2(dy, dx))+45], mirror="x"))
        return out
    ink += band("brow_a", (.004, .392), (.15, .503), False)
    ink += band("brow_b", (.004, .365), (.15, .476), True)
    ink += band("jaw_a", (.0, .228), (.15, .128), True)
    ink += band("jaw_b", (.0, .172), (.15, .072), False)
    ink += band("jaw_c", (.0, .141), (.15, .041), False)
    ink = grp("ink", ink+[shell("clip", .2245, .205, K, mode="intersect")])
    def goggle(n, y, x, w, h, hw, hh, z0, z1, c, **k):
        return grp(n, [S("cylinder", "ring", [0, 0, 0], [w, z1-z0, h], c, axis="z", round=.3),
                       S("cylinder", "hole", [0, 0, 0], [hw, .4, hh], BD, axis="z", mode="sub", blend=.006, chamfer=True)], at=[x, y, (z0+z1)/2], **k)
    eyes = goggle("eye", .305, .064, .104, .084, .060, .038, .045, .097, B, mirror="x")
    mouth = goggle("mouth", .128, 0, .092, .072, .052, .032, .050, .112, B)
    lipline = cyl("lip_groove", [0, .128, .1], .030, .06, BD, axis="z", mode="seam", blend=.001)
    nose = [spl("nose", [(0, .368, .082, .010), (0, .310, .092, .0125), (0, .245, .104, .017), (0, .212, .108, .023)], B, .012),
            ball("wing", [.017, .208, .096], [.034, .030, .040], B, blend=.008, mirror="x")]
    board = shell("board", .22, .178, B)
    horn_caps = [bar("horn_line", (.095, .560), (.145, .560), .008, BD, mode="seam", blend=.005, mirror="x")]
    about = "Mass: a board curved about the upright axis (a thick shell, so its back is hollow), clipped to a rounded-chin outline. Cut: the U notch between the two horns, eye holes. Painted: a cream field under a V, black zigzag bands as thin raised relief clipped to the curve. Added: two goggle eye rims, a long ridge nose, a round open mouth rim. Mirror x."
    t = tags("mask", ["plank mask", "painted mask", "tribal mask", "african mask", "board mask"], "wall", {"Wood": {"material": "lumber", "finish": ["painted"]}}, depicts="face")
    return about, t, [L("Wood", [board, *horn_caps, cream, ink, eyes, mouth, *nose], .65)]

def mask_ram():
    """Long face with downcast eyes under two curled ram horns, a crest fin, carved ear plates and hanging tusks."""
    F, FD, H, FB = "#865433", "#2c170c", "#5c4437", "#5e3019"
    face = [ball("brow_mass", [0, .262, .016], [.190, .180, .142], F),
            ball("jaw_mass", [0, .182, .018], [.164, .244, .132], F, blend=.05),
            ball("chin", [0, .083, .040], [.074, .112, .080], F, blend=.04),
            ball("socket", [.040, .215, .100], [.072, .048, .050], F, mode="sub", blend=.018, mirror="x"),
            ball("lid", [.040, .209, .058], [.060, .038, .048], F, blend=.005, mirror="x"),
            spl("nose", [(0, .252, .080, .010), (0, .200, .092, .0105), (0, .160, .103, .013), (0, .136, .106, .016)], F, .010),
            ball("wing", [.0165, .136, .092], [.027, .026, .034], F, blend=.006, mirror="x")]
    z = front(face)
    features = [grp("slit", [almond("eye", [0, 0, 0], .0048, .027, .06, FD)], at=[.040, .203, .088], rotate=[0, 0, 82], mode="sub", mirror="x"),
                ball("nostril", [.012, .1235, .100], [.013, .011, .022], FD, mode="sub", mirror="x")]
    zm = z(0, .09)
    lips = grp("lips", [lens("upper", [0, .0955, zm-.006], .030, .013, .019, FB), lens("lower", [0, .079, zm-.007], .027, .0145, .020, FB),
                        ball("cupid", [0, .110, zm+.012], [.015, .014, .06], FB, mode="sub", blend=.004)])
    brows = spl("brow", on(z, smooth([(.006, .232), (.022, .250), (.048, .254), (.072, .240), (.082, .222)], 2), .010, -.0052), F, .005, mirror="x")
    hair = smooth([(0, .288), (.018, .310), (.047, .318), (.072, .300), (.086, .268), (.090, .235)], 2)
    hairline = spl("hairline", on(z, hair, .010, -.004), H, .003, mirror="x")
    petals = [ball("bud", [0, .321, z(0, .321)+.001], [.015, .015, .012], FB)]
    petals += [ball(f"petal{i}", [.014*math.cos(math.radians(i*60)), .321+.014*math.sin(math.radians(i*60)), z(.014*math.cos(math.radians(i*60)), .321+.014*math.sin(math.radians(i*60)))-.001], [.012, .012, .011], FB) for i in range(6)]
    hollow = [ball("hollow", [0, .20, -.014], [.138, .252, .108], FD, mode="sub"), box("back", [0, .25, .5], [1, 1, 1], F, mode="intersect")]
    # horns: a thick curl from the brow up, out and down, ridged
    pts = [(.028, .325, .030, .025), (.056, .378, .026, .027), (.098, .398, .022, .026), (.132, .372, .020, .024), (.138, .325, .020, .021), (.118, .292, .022, .018), (.092, .296, .026, .014), (.086, .320, .030, .011)]
    path = smooth(pts, 5)
    ridges = []
    for i, k in enumerate(range(4, len(path)-6, 3)):
        a, b, p = path[k-1], path[k+1], path[k]
        ridges.append(box(f"ridge{i}", [p[0], p[1], p[2]], [.0045, p[3]*2.5, .08], FD, rotate=[0, 0, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))], mode="seam", blend=.0045))
    horns = grp("horns", [spl("horn", pts, H), *ridges], mirror="x")
    crest = grp("crest", [almond("fin", [0, 0, 0], .024, .068, .034, H, round=.15), almond("keel", [0, -.004, .016], .006, .056, .016, FB)], at=[0, .382, .030])
    plate = grp("ear", [box("plate", [0, 0, 0], [.050, .086, .026], F, round=.05),
                        box("cross", [0, 0, .013], [.007, .09, .012], FD, mode="sub", rotate=[0, 0, 32]), box("cross2", [0, 0, .013], [.007, .09, .012], FD, mode="sub", rotate=[0, 0, -32]),
                        box("frame", [0, 0, .013], [.036, .070, .012], FD, mode="seam", blend=.004)], at=[.106, .200, .022], mirror="x")
    tusk = spl("tusk", [(.094, .175, .016, .018), (.108, .125, .016, .0175), (.113, .075, .016, .0145), (.106, .034, .018, .010)], H, mirror="x")
    tip = rod("tip", (.107, .040, .018), (.093, .008, .020), .0065, H, mirror="x")
    about = "Mass: long tapering face of blended brow, jaw and chin. Cut: eye sockets, downcast slit eyes, nostrils, hollow back. Added: lids, long nose, small full lips, arched brows, heart-shaped hairline, forehead rosette, two ridged ram horns curling down to the temples, a crest fin, two carved ear plates and two hanging tusk-like locks. Mirror x."
    t = tags("mask", ["ram mask", "horned mask", "senufo mask", "tribal mask", "african mask"], "wall", {"Wood": {"material": "lumber"}}, depicts="face")
    lift = [0, -.0005, 0]
    return about, t, [L("Wood", [grp("face", face+features+[lips, brows, hairline, *petals]+hollow, at=lift), horns, crest, plate, tusk, tip], .35)]


TYPES = {"stool_crossed": "african/props/furniture", "headrest": "african/props/furniture", "lock_door": "african/props/hardware", "stool_lattice": "african/props/furniture",
         "stool_four_legs": "african/props/furniture", "mask_dan": "african/props/masks", "mask_plank": "african/props/masks", "mask_ram": "african/props/masks"}

if __name__ == "__main__":
    memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
