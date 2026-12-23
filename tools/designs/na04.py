"""Native American batch 4: twenty small props.  python tools/designs/na04.py [id ...]"""
import sys, json, math, pathlib, random
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from na02 import feather, wrap, rod, spl, poly, T, R

OUT = {}   # id: (category, cand, function)
def design(cat, n="c01"):
    def d(f): OUT[f.__name__] = (cat, n, f); return f
    return d
def hoop(n, at, ro, ri, t, c, **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, t, c, axis="z", round=.5), cyl("i", [0, 0, 0], ri, t+.2, c, axis="z", mode="sub")], at=at, **k)
def M(m, **k): return {"material": m, **k}
def rnd(v): return round(v, 4)

WOOD, WOOD_P, WOOD_D = "#8d5a34", "#b98d5a", "#4a2f20"
RED, RUST, TEAL, CREAM, DARK = "#a63a2b", "#b5603a", "#3fa7a0", "#e2d6b8", "#3a2a24"
HIDE, HIDE_D, LEATHER, LEATHER_D, THONG = "#d9bd8c", "#bf9a68", "#8a4f2a", "#5e3620", "#c2a070"

# ------------------------------------------------------------ 1 shield
@design("weapons")
def shield_hide():
    Y, Rr = .45, .255
    face = [cyl("skin", [0, Y, 0], Rr-.004, .034, HIDE, axis="z", round=.2), ball("swell", [0, Y, 0], [Rr*1.7, Rr*1.7, .07], HIDE, blend=.02)]
    def on(n, art, c, z=.040):   # paint: a proud copy of the face
        return grp(n, art+[cyl("f", [0, Y, 0], Rr-.004, .034+.006, c, axis="z", mode="intersect") if False else ball("f", [0, Y, 0], [Rr*1.7+.006, Rr*1.7+.006, .077], c, mode="intersect")])
    teeth = [ball(f"tooth{i}", [rnd(math.cos(i*math.pi/9)*.192), rnd(Y+math.sin(i*math.pi/9)*.192), .0], [.062, .062, .2], HIDE, mode="sub") for i in range(18)]
    border = [hoop("ring", [0, Y, 0], .232, .186, .2, RUST)] + teeth
    paint = [grp("border", border+[cyl("f", [0, Y, 0], Rr-.004, .046, RUST, axis="z", mode="intersect")]), on("teal", [hoop("t", [0, Y, 0], .096, .064, .2, TEAL)], TEAL),
             on("sun", [cyl("s", [0, Y, 0], .05, .2, RUST, axis="z")], RUST)]
    for q, (dx, dy) in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0))):
        strokes = []
        for j, off in enumerate((-.027, 0, .027)):
            d = .146 if j == 1 else .140; l = .072 if j == 1 else .056
            strokes.append(ball(f"k{j}", [rnd(dx*d+dy*off), rnd(Y+dy*d+dx*off), 0], [l if dx else .018, l if dy else .018, .2], RED))
        paint.append(on(f"rays{q}", strokes, RED))
    hoop_w = [hoop("rim", [0, Y, 0], Rr+.02, Rr-.016, .052, WOOD_P)]
    ties = []
    for i, a in enumerate((90, 40, 140, -5, 185, 220, 320)):
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
        ties.append(grp(f"lash{i}", [box("a", [0, 0, 0], [.014, .072, .066], LEATHER_D, round=.4, rotate=[0, 0, 24]), box("b", [0, 0, 0], [.014, .072, .066], LEATHER_D, round=.4, rotate=[0, 0, -24])],
                        at=[rnd(u*Rr), rnd(Y+v*Rr), 0], rotate=[0, 0, a-90]))
    fl, caps = [], []
    for i, a in enumerate((197, 222, 247, 270, 293, 318, 343)):
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y = u*(Rr+.012), Y+v*(Rr+.012)
        caps.append(cyl(f"cap{i}", [rnd(x), rnd(y-.025), .012], .017, .055, RED, round=.3))
        fl.append(feather(f"feather{i}", R([x, y-.045, .012]), .192, .070, .022, tilt=180+(a-270)*.12, quill=CREAM))
    return ("Mass: a domed hide disc in a bent wooden hoop. Trim: painted scalloped border, turquoise ring, sun disc, four sets of strokes (shallow relief). "
            "Added: crossed rim lashings, seven notched feathers on red-wrapped ties. Symmetry: about x.",
            T("shield", ["hide shield", "painted shield", "war shield", "round shield"], {"Rawhide": M("rawhide", finish=["painted"]), "Wood": M("lumber"), "Leather": M("leather"), "Feather": M("feather")}, mount="wall"),
            [L("Rawhide", face+paint, .85), L("Wood", hoop_w, .6), L("Leather", ties+caps, .7), L("Feather", fl, .85)])

# ------------------------------------------------------------ 2 stretching frame
@design("workshop")
def frame_hide_stretching():
    W, H = .80, 1.0   # pole centres at x = +-W, rails at y = 1.05 +- .88
    ymid = 1.06; yt, yb = ymid+.86, ymid-.86
    wood = [rod("pole", [W, 0, 0], [W, 2.1, 0], .045, WOOD, round=.25, mirror="x"),
            rod("rail_top", [-.95, yt, .06], [.95, yt, .06], .042, WOOD, round=.25), rod("rail_low", [-.95, yb, .06], [.95, yb, .06], .042, WOOD, round=.25)]
    lash = []
    for n, y in (("t", yt), ("b", yb)):
        lash.append(grp(f"corner_{n}", [box("a", [0, 0, 0], [.035, .17, .165], THONG, round=.3, rotate=[0, 0, 45]), box("b", [0, 0, 0], [.035, .17, .165], THONG, round=.3, rotate=[0, 0, -45])], at=[W, y, .03], mirror="x"))
    a, b = .54, .66
    side = [(1.00, .98), (.86, .60), (.92, .25), (.86, -.10), (.94, -.45), (.88, -.74), (1.02, -1.0)]
    top = [-1.0, -.52, -.17, .17, .52, 1.0]
    pts = [(x*a*s, y*b) for (x, y), s in zip(side, [1]*7)]
    # outline: hide tongues at the tie points, scallops bitten out between them
    right = [(a*1.06, b*1.04), (a*.92, b*.62), (a*.98, b*.24), (a*.90, -b*.12), (a*.97, -b*.50), (a*1.08, -b*1.04)]
    topx = [(-a*1.06, b*1.04), (-a*.45, b*1.02), (a*.45, b*1.02), (a*1.06, b*1.04)]
    botx = [(-a*1.08, -b*1.04), (-a*.45, -b*1.0), (a*.45, -b*1.0), (a*1.08, -b*1.04)]
    outline = [right, topx, botx, [(-x, y) for x, y in right]]
    hide = [box("sheet", [0, ymid, 0], [2*a*1.09, 2*b*1.07, .035], HIDE, round=.1)]
    cuts = []
    def bite(p, q, depth, horiz, sign):
        mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2; l = math.hypot(q[0]-p[0], q[1]-p[1])
        ex, ey = sign*a*1.09, sign*b*1.07
        if horiz: c, size = [mx, ymid+ey], [l*.8, 2*(abs(ey-my)+depth), .3]
        else: c, size = [ex, ymid+my], [2*(abs(ex-mx)+depth), l*.8, .3]
        cuts.append(ball(f"bite{len(cuts)}", [rnd(c[0]), rnd(c[1]), 0], [rnd(v) for v in size], HIDE_D, mode="sub"))
    for p, q in zip(right, right[1:]): bite(p, q, .075, False, 1); bite((-p[0], p[1]), (-q[0], q[1]), .075, False, -1)
    for p, q in zip(topx, topx[1:]): bite(p, q, .07, True, 1)
    for p, q in zip(botx, botx[1:]): bite(p, q, .07, True, -1)
    hide += cuts
    hide += [ball("spine", [0, ymid+.02, .012], [.07, 1.2, .04], "#cfaf78", blend=.04)]
    hide += [box("extent", [0, ymid, 0], [2*a*1.12, 1.62, .3], HIDE, mode="intersect")]
    thong = []
    def tie(p, q): thong.append(rod(f"tie{len(thong)}", [rnd(p[0]), rnd(p[1]), .005], [rnd(q[0]), rnd(q[1]), rnd(q[2])], .016, THONG))
    for x, y in right:
        for s in (1, -1): tie((s*(x-.025), ymid+y*.99), (s*W, ymid+y*1.10, 0))
    for x, y in topx[1:-1]: tie((x, ymid+y-.02), (x*1.25, yt, .06))
    for x, y in botx[1:-1]: tie((x, ymid+y+.02), (x*1.25, yb, .06))
    for s in (1, -1):
        tie((s*a*1.02, ymid+b*1.0), (s*a*1.2, yt, .06)); tie((s*a*1.04, ymid-b*1.0), (s*a*1.2, yb, .06))
    loops = [grp(f"loop{i}", [cyl("o", [0, 0, 0], .058, .022, THONG, axis="x"), cyl("i", [0, 0, 0], .042, .1, THONG, axis="x", mode="sub")], at=[x, yt, .06]) for i, x in enumerate((-.67, -.31, .31, .67))]
    return ("Mass: four peeled poles lashed in a rectangle; a hide sheet with tie tongues. Cut: scalloped bites between the ties. "
            "Added: crossed corner lashings, rawhide thongs from each tongue to the frame, a raised spine and two mottles. Symmetry: about x, except mottles.",
            T("frame", ["hide frame", "tanning rack", "stretching rack", "drying hide", "pelt frame"], {"Wood": M("lumber"), "Rawhide": M("rawhide"), "Leather": M("leather")}, mount="ground"),
            [L("Wood", wood, .7), L("Rawhide", hide, .9), L("Leather", lash+thong+loops, .8)])

# ------------------------------------------------------------ 3 rolled blanket
@design("household")
def blanket_rolled():
    r, Lx, zc, cy = .145, .54, -.09, .145
    W_CREAM, W_RED, W_DARK, W_RUST = "#ddd0b4", "#9c3428", "#3a2b28", "#c0603a"
    roll = [cyl("roll", [0, cy, zc], r, Lx, W_CREAM, axis="x", round=.12)]
    flat = [box("flap", [0, .022, .065], [Lx-.006, .042, .31], W_CREAM, round=.4), box("lap", [0, .052, -.04], [Lx-.01, .05, .14], W_CREAM, round=.8, blend=.02)]
    def sector(n, a, w, c, h=.004):   # a stripe round the roll at angle a (0 = front, 90 = top)
        t = math.radians(a)
        return grp(n, [cyl("s", [0, cy, zc], r+h, Lx-.02, c, axis="x"), cyl("in", [0, cy, zc], r-.012, Lx+.1, c, axis="x", mode="sub"),
                       box("w", [0, rnd(cy+math.sin(t)*r), rnd(zc+math.cos(t)*r)], [Lx+.1, w, .11], c, rotate=[rnd(-a), 0, 0], mode="intersect")])
    paint = []
    for i, (a, w, c) in enumerate(((8, .030, W_DARK), (22, .034, W_RED), (36, .012, W_DARK), (104, .012, W_DARK), (118, .034, W_RED), (134, .03, W_DARK), (156, .014, W_RED), (-18, .024, W_RED), (188, .036, W_RED), (215, .03, W_DARK))):
        paint.append(sector(f"stripe{i}", a, w, c))
    steps = [(0, .030, .082), (.038, .026, .056), (.068, .03, .030), (.103, .026, .016), (.13, .02, .040)]
    t = 70
    def diamond(n, grow, c, parts, h):
        k = []
        for i, (x, w, hh) in enumerate(parts):
            k.append(box(f"d{i}", [x, 0, 0], [w+grow, hh+grow, .2], c, **({"mirror": "x"} if x else {})))
        a = math.radians(t)
        return grp(n, [grp("art", k, at=[0, rnd(cy+math.sin(a)*r), rnd(zc+math.cos(a)*r)], rotate=[-t, 0, 0]),
                       cyl("clip", [0, cy, zc], r+h, Lx, c, axis="x", mode="intersect"), cyl("in", [0, cy, zc], r-.012, Lx+.1, c, axis="x", mode="sub")])
    paint += [diamond("diamond", 0, W_DARK, steps, .006), diamond("heart", 0, W_RUST, [(0, .03, .046), (.027, .024, .024)], .009)]
    for i, (z, w, c) in enumerate(((.20, .016, W_DARK), (.172, .030, W_RED), (.137, .016, W_DARK), (.085, .012, W_RED), (.052, .034, W_DARK), (.022, .012, W_RED))):
        paint.append(box(f"band{i}", [0, .0245, z], [Lx-.03, .044, w], c, round=.08))
    # the rolled end: rings of the wound cloth on both ends
    ends = []
    for n, (rr, c) in enumerate(((.122, W_DARK), (.100, W_RED), (.078, W_CREAM), (.058, W_DARK), (.038, W_RUST), (.018, W_DARK))):
        x = Lx/2+.001+n*.0022
        ends.append(cyl(f"coil{n}", [x-.006, cy-(.006 if n % 2 else 0), zc], rr, .012, c, axis="x", mirror="x"))
    cut = [grp("spiral", [cyl("o", [0, 0, 0], .105, .05, W_DARK, axis="x"), cyl("i", [0, 0, 0], .095, .2, W_DARK, axis="x", mode="sub")], at=[Lx/2+.012, cy-.01, zc+.006], mode="sub", mirror="x")]
    fr = []
    rr = random.Random(4)
    for i in range(17):
        x = -Lx/2+.02+i*(Lx-.04)/16
        fr.append(rod(f"fr{i}", [x, .022, .205], [x+rr.uniform(-.012, .012), .010, .30+rr.uniform(-.012, .012)], .010, "#cdb992"))
    knot = [cyl("hem_knot", [0, .022, .222], .012, Lx-.02, "#b89c74", axis="x", round=.5)]
    return ("Mass: a rolled cylinder of cloth with its loose end lying flat in front. Cut: a groove round each rolled end. Trim: woven stripes wrapped round the roll "
            "and across the flap, a stepped diamond, wound rings on the ends. Added: knotted fringe. Symmetry: about x.",
            T("blanket", ["rolled blanket", "woven blanket", "bedroll", "rug"], {"Cloth": M("wool")}, mount="surface"),
            [L("Cloth", roll+flat+paint+ends+cut+fr+knot, .95)])

# ------------------------------------------------------------ 4 turquoise cuff
@design("jewellery")
def cuff_turquoise():
    A, B, y = .200, .160, .082
    SIL, SILD, TQ, TQD = "#d6d9dc", "#585c61", "#35a9a4", "#1f6f6c"
    def shell(n, g, t, c): return grp(n, [S("cylinder", "o", [0, y, 0], [2*(A+g), .3, 2*(B+g)], c), S("cylinder", "i", [0, y, 0], [2*(A-t), .5, 2*(B-t)], c, mode="sub")])
    clip = lambda h, c: ball("clip", [0, y, .15], [.95, h, .72], c, mode="intersect")
    gap = lambda c: box("gap", [0, y, -.19], [.19, .4, .16], c, mode="sub")
    band = grp("band", [shell("s", 0, .022, SIL), clip(.158, SIL), gap(SIL)])
    field = grp("field", [S("cylinder", "o", [0, y, 0], [2*(A+.008), .3, 2*(B+.008)], SILD, mode="add"), S("cylinder", "i", [0, y, 0], [2*(A-.001), .5, 2*(B-.001)], SILD, mode="sub"), clip(.116, SILD), gap(SILD)], mode="sub")
    band = grp("body", [band, field])
    rims = []
    for i, h in enumerate((.158, .122)):
        pass
    rim = grp("rims", [shell("s", .006, .02, SIL), clip(.160, SIL), ball("mid", [0, y, .15], [.95, .128, .72], SIL, mode="sub"), gap(SIL)])
    ends = []
    stones, bez, beads = [], [], []
    for i, (deg, w, h) in enumerate(((0, .098, .112), (37, .068, .082), (68, .056, .064))):
        a = math.radians(deg); x, z = A*math.sin(a), B*math.cos(a); n = math.degrees(math.atan2(math.sin(a)/A, math.cos(a)/B))
        mir = {"mirror": "x"} if deg else {}
        bez.append(grp(f"bezel{i}", [grp("b", [S("cylinder", "o", [0, 0, 0], [w+.016, h+.016, .024], SIL, round=.2, rotate=[0, 0, 0]) if False else ball("o", [0, 0, 0], [w+.02, h+.02, .036], SIL),
                                               box("back", [0, 0, -.1], [.3, .3, .2], SIL, mode="sub"), ball("seat", [0, 0, .012], [w, h, .04], SILD, mode="sub")], at=[x, y, z], rotate=[0, rnd(n), 0])], **mir))
        stones.append(grp(f"stone{i}", [grp("s", [ball("gem", [0, 0, .004], [w-.004, h-.004, .042], TQ),
                                                  ball("fleck", [w*.14, h*.16, .022], [w*.22, h*.12, .012], TQD, rotate=[0, 0, 35]),
                                                  ball("fleck2", [-w*.16, -h*.12, .022], [w*.14, h*.2, .012], TQD, rotate=[0, 0, -20])], at=[x, y, z], rotate=[0, rnd(n), 0])], **mir))
    for i, deg in enumerate((19.5, 53)):
        a = math.radians(deg); n = math.degrees(math.atan2(math.sin(a)/A, math.cos(a)/B))
        beads.append(ball(f"bead{i}", [rnd(A*math.sin(a)), y+.028, rnd(B*math.cos(a))], .024, SIL, mirror="x"))
        beads.append(ball(f"bead_low{i}", [rnd(A*math.sin(a)), y-.028, rnd(B*math.cos(a))], .024, SIL, mirror="x"))
    return ("Mass: an open oval silver band, taller at the front (clipped by an ellipsoid). Cut: the back gap, a dark recessed channel. "
            "Added: raised bezels with domed veined turquoise, bead pairs between them. Symmetry: about x.",
            T("bracelet", ["turquoise cuff", "cuff bracelet", "jewellery", "silver bracelet", "bangle"], {"Silver": M("silver"), "Turquoise": M("gemstone")}, mount="surface", scale=5),
            [L("Silver", [band]+bez+beads, .35, .8), L("Turquoise", stones, .2)])

# ------------------------------------------------------------ 5 concho
@design("jewellery")
def buckle_concho():
    A, B, Y = .174, .134, .162
    SIL, SILD, SILL = "#cdd0d3", "#686c72", "#e4e6e8"
    def oval(n, a, b, t, c, z=0, **k): return S("cylinder", n, [0, Y, z], [2*a, t, 2*b], c, axis="z", **k)
    body = [oval("plate", A, B, .032, SIL, round=.2)]
    for i in range(20):
        t = 2*math.pi*(i+.5)/20; x, y = A*math.cos(t), Y+B*math.sin(t)
        body.append(cyl(f"scallop{i}", [rnd(x), rnd(y), 0], .030, .030, SIL, axis="z", round=.25))
    for i in range(20):
        t = 2*math.pi*(i+.5)/20; x, y = (A+.002)*math.cos(t), Y+(B+.002)*math.sin(t)
        body.append(cyl(f"punch{i}", [rnd(x), rnd(y), .016], .0095, .024, SILD, axis="z", mode="sub", round=.2))
    body += [grp("groove", [oval("o", A-.020, B-.020, .02, SILD, z=.018), oval("i", A-.031, B-.031, .05, SILD, z=.018, mode="sub")], mode="sub")]
    body += [ball("dome", [0, Y, .006], [2*(A-.040), 2*(B-.038), .082], SIL), box("flat", [0, Y, -.11], [.6, .6, .188], SIL, mode="sub")]
    flutes = []
    for i in range(18):
        t = 2*math.pi*i/18; c, s = math.cos(t), math.sin(t)
        r = 1/math.hypot(c/(A-.040), s/(B-.038))      # distance to the dome's edge along this ray
        m = r*.62; ln = r*.66
        flutes.append(ball(f"petal{i}", [rnd(c*m), rnd(Y+s*m), rnd(.030+.012*(1-r/.15))], [rnd(ln), .030, .030], SILL, rotate=[0, 0, rnd(math.degrees(t))]))
    boss = [grp("boss", [box("base", [0, 0, 0], [.068, .068, .05], SIL, rotate=[0, 0, 45]), box("facet", [0, 0, .056], [.11, .11, .05], SIL, rotate=[0, 26, 0]), box("facet2", [0, 0, .056], [.11, .11, .05], SIL, rotate=[0, -26, 0])], at=[0, Y, .044])]
    boss = [grp("boss", [box("d", [0, 0, 0], [.066, .05, .066], "#eceef0", cone=.94, rotate=[0, 45, 0])], at=[0, Y, .062], rotate=[90, 0, 0])]
    return ("Mass: an oval silver plate with a scalloped edge and a low dome, flat back. Cut: a punch in every scallop, an engraved oval groove. "
            "Added: eighteen raised flutes radiating on the dome, a faceted diamond boss. Symmetry: about x and y.",
            T("concho", ["buckle", "belt buckle", "silver concho", "brooch", "jewellery"], {"Silver": M("silver")}, mount="surface", scale=3),
            [L("Silver", body+flutes+boss, .32, .8)])

# ------------------------------------------------------------ 6 feather fan
def quillf(n, at, l, w, tilt, z=0):
    BR, BRD, WH = "#6b5545", "#4a3a30", "#ece7da"
    def blade(m, col, d): return ball(m, [0, l*.52, 0], [w, l*.96, d], col)
    k = [blade("vane", BR, .016),
         grp("white", [blade("t", WH, .020), box("low", [0, l*.12, 0], [w*2, l*.62, .1], WH, mode="intersect", rotate=[0, 0, 22])]),
         grp("tip", [blade("t", BRD, .019), box("up", [0, l*1.03, 0], [w*2, l*.42, .1], BRD, mode="intersect", rotate=[0, 0, -14])])]
    for i, (s, y, a) in enumerate(((1, .46, 38), (-1, .62, -38), (1, .76, 38))):
        k.append(box(f"notch{i}", [s*w*.5, l*y, 0], [w*.6, l*.02, .1], BR, mode="sub", rotate=[0, 0, a]))
    k.append(rod("rib", [0, 0, .008], [0, l*.9, .008], .0065, "#d8cdb4"))
    return grp(n, k, at=[at[0], at[1], z], rotate=[0, 0, tilt])
@design("ceremonial")
def fan_feather():
    wood = [cyl("handle", [0, .11, 0], .021, .19, WOOD_P, round=.2)]
    wr = [wrap("binding", .045, .185, .024, .017, "#cdb27c", tilt=12), wrap("butt", .008, .040, .026, .012, LEATHER)]
    cuff = [lathe("cuff", [0, 0, 0], [[.026, .18], [.034, .19], [.036, .215], [.047, .262], [.052, .288], [.038, .298]], "#9a5a34"),
            cyl("band_a", [0, .196, 0], .039, .012, LEATHER_D, round=.6), cyl("band_b", [0, .270, 0], .0525, .012, LEATHER_D, round=.6),
            grp("dia", [box("d", [0, 0, .046], [.022, .022, .014], CREAM, rotate=[0, 0, 45])], at=[0, .232, 0], repeat=lin(3, 1, 1, .026, 0, 0))]
    fl = [quillf(f"q{i}", [a*-.0006, .275], l, .084, a, z) for i, (a, l, z) in enumerate(((-40, .27, -.016), (-27, .32, .004), (-13, .35, -.014), (0, .365, .008), (13, .35, -.014), (27, .32, .004), (40, .27, -.016)))]
    down = []
    for i in range(13):
        a = -54+i*9; l = (.095, .14, .11, .125)[i % 4]
        down.append(grp(f"down{i}", [ball("d", [0, l*.5, 0], [.022, l, .016], "#f2eee4")], at=[rnd(a*.0004), .278, .024+.007*(i % 3)], rotate=[0, 0, -a]))
    thong = [spl("thong_a", [[0, .022, .02, .0095], [-.055, .012, .022, .0095], [-.11, .030, .022, .0095], [-.15, .012, .022, .0095]], LEATHER),
             spl("thong_b", [[0, .03, .02, .0095], [.05, .055, .022, .0095], [.085, .035, .022, .0095], [.12, .040, .022, .0095]], LEATHER)]
    return ("Mass: a wrapped turned handle, a flared leather cuff. Added: seven notched feathers fanned (white base, dark tips, ribs), a ruff of white down, cuff diamonds, "
            "two loose thong ends. Symmetry: fan about x.",
            T("fan", ["feather fan", "ceremonial fan", "feathers", "smudge fan"], {"Wood": M("lumber"), "Leather": M("leather"), "Feather": M("feather")}),
            [L("Wood", wood, .5), L("Leather", wr+cuff+thong, .75), L("Feather", fl+down, .9)])

# ------------------------------------------------------------ 7 sage bundle
@design("ceremonial")
def bundle_sage():
    G, GD, GL, TIP = "#75874a", "#5d6e3c", "#93a25f", "#55524c"
    rr = random.Random(7)
    herb = [lathe("core", [0, 0, 0], [[.040, .03], [.062, .06], [.055, .17], [.066, .36], [.084, .52], [.06, .56]], GD)]
    tips = []
    i = 0
    for ring_r, n, a0 in ((.0, 1, 0), (.038, 6, 20), (.074, 13, 0)):
        for j in range(n):
            a = math.radians(a0+360*j/n); c, s = math.cos(a), math.sin(a)
            y0 = rr.uniform(.0, .035); y1 = rr.uniform(.55, .60)+(.075-ring_r)*.7
            p = [ring_r*c*.95, y0, ring_r*s*.95]; m = [ring_r*c*.70, .19, ring_r*s*.70]; q = [ring_r*c*1.30, y1, ring_r*s*1.30]
            col = (G, GL, G, GD)[i % 4]
            herb.append(rod(f"low{i}", p, m, .0135, col, round=.5)); herb.append(rod(f"stem{i}", m, q, .0135, col, round=.5))
            tips.append(grp(f"bud{i}", [ball("b", [0, .012, 0], [.032, .068, .032], TIP if i % 3 else "#6e6a5c"), ball("b2", [.012, -.014, .004], [.022, .034, .022], "#7d8266")],
                            at=R(q), rotate=[rnd(s*ring_r*180), 0, rnd(-c*ring_r*180)]))
            i += 1
    def turnr(y): return .0895 if y < .09 else (.070+.0*y if y < .25 else .070+(y-.25)*.06)
    cord = []
    for i, (y, tilt, rz) in enumerate(((.115, 0, 0), (.135, 6, 0), (.215, 28, 0), (.285, -30, 0), (.355, 28, 0), (.425, -20, 0), (.465, 3, 0))):
        r = turnr(y)+.010 if y < .2 else .070+max(0, y-.2)*.075+.008
        cord.append(grp(f"turn{i}", [S("cylinder", "o", [0, 0, 0], [2*r, .020, 2*r], THONG, round=.5), cyl("i", [0, 0, 0], r-.018, .2, THONG, mode="sub")] , at=[0, y, 0], rotate=[0, 0, tilt]))
    return ("Mass: a tapering sheaf of stems (core plus three rings of stems, waisted where tied, uneven cut ends). Added: dried leafy tips, seven turns of cord crossing each other. "
            "Symmetry: none.",
            T("sage_bundle", ["sage", "smudge stick", "herbs", "herb bundle", "dried herbs"], {"Herb": M("herb"), "Cord": M("sinew")}, mount="surface", scale=2),
            [L("Herb", herb+tips, .95), L("Cord", cord, .85)])

# ------------------------------------------------------------ 8 sweetgrass braid
@design("ceremonial")
def braid_sweetgrass():
    G, GD, GL = "#8b9a4e", "#6c7c3a", "#a9b466"
    y0, y1, step = .135, .50, .031
    n = int((y1-y0)/step)+1
    lobes = []
    for i in range(n):
        s = 1 if i % 2 else -1; f = i/(n-1); w = .80+.30*f; y = y0+i*step
        col = (G, GL, GD)[i % 3]
        lobes.append(grp(f"lobe{i}", [ball("l", [0, 0, 0], [.056*w, .132*w, .060], col),
                                      cyl("g", [0, 0, .030], .0035, .2, GD, mode="seam", blend=.006),
                                      box("g2", [.012*w, 0, 0], [.004, .2, .2], GD, mode="seam", blend=.004)],
                         at=[s*.021*w, y, .004*s], rotate=[0, 0, s*41]))
    rr = random.Random(3)
    ends = [cyl("neck_low", [0, .125, 0], .026, .06, GD, round=.4), cyl("neck_top", [0, .515, 0], .038, .06, GD, round=.4)]
    for i in range(13):
        a = (i-6)/6
        ends.append(rod(f"tail{i}", [a*.018, .125, rr.uniform(-.012, .012)], [a*.085+rr.uniform(-.008, .008), rr.uniform(.0, .035), rr.uniform(-.025, .025)], .0085, (G, GL, GD)[i % 3]))
        ends.append(rod(f"head{i}", [a*.026, .50, rr.uniform(-.012, .012)], [a*.11+rr.uniform(-.01, .01), rr.uniform(.615, .665), rr.uniform(-.028, .028)], .0085, (GL, G, GD)[i % 3]))
    tie = [wrap("tie", .105, .140, .033, .012, THONG), wrap("tie_top", .508, .524, .042, .012, GL)]
    return ("Mass: a three-strand braid as alternating slanted lobes that widen upward, grooved along their grass. Added: fanned cut ends below and above, wound ties. "
            "Symmetry: none (a braid alternates).",
            T("sweetgrass", ["braid", "sweetgrass braid", "grass braid", "herbs", "smudge"], {"Grass": M("grass"), "Cord": M("sinew")}),
            [L("Grass", lobes+ends, .9), L("Cord", tie, .85)])

# ------------------------------------------------------------ 9 lashed pole frame
@design("camp")
def tripod_poles():
    AY = 1.34
    feet = [(-.60, .52), (.60, .52), (.60, -.52), (-.60, -.52)]
    def at(i, y):
        fx, fz = feet[i]; t = y/AY
        return [rnd(fx*(1-t)+(-fx*.07)*t), rnd(y), rnd(fz*(1-t)+(-fz*.07)*t)]
    wood = [rod(f"pole{i}", at(i, .0), at(i, 1.64), .032, WOOD_P, round=.3) for i in range(4)]
    ry = .34
    for i in range(4):
        p, q = at(i, ry+.02*(i % 2)), at((i+1) % 4, ry+.02*(i % 2)); d = [b-a for a, b in zip(p, q)]; l = math.hypot(*d)
        ex = [a-b/l*.11 for a, b in zip(p, d)], [a+b/l*.11 for a, b in zip(q, d)]
        wood.append(rod(f"rail{i}", R(ex[0]), R(ex[1]), .027, WOOD, round=.3))
    lash = [wrap("apex", AY-.07, AY+.07, .085, .028, THONG, tilt=9)]
    for i in range(4):
        p = at(i, ry+.01)
        lash.append(grp(f"joint{i}", [box("a", [0, 0, 0], [.11, .034, .11], THONG, round=.5, rotate=[0, 0, 35]), box("b", [0, 0, 0], [.11, .034, .11], THONG, round=.5, rotate=[0, 0, -35])], at=p))
    # hide on the front face (between poles 0 and 1)
    tilt = math.degrees(math.atan2(.52*1.07, AY)); c = math.cos(math.radians(tilt))
    def face(y): return [0, y, .52-.52*1.07*y/AY]
    hy = .72; ch = .56
    half = lambda y: .60-.642*y/AY
    top, bot = hy+ch/2, hy-ch/2
    pts = [(-half(bot)-.01, -ch/2/c), (half(bot)+.01, -ch/2/c), (half(top)+.035, ch/2/c), (-half(top)-.035, ch/2/c)]
    bites = []
    def bite(mx, my, r, depth, nx, ny): bites.append(cyl(f"bite{len(bites)}", [rnd(mx+nx*(r-depth)), rnd(my+ny*(r-depth)), 0], r, .3, HIDE_D, axis="z", mode="sub"))
    for x in (-.11, .11): bite(x, -ch/2/c, .14, .035, 0, -1)
    bite(0, ch/2/c, .12, .035, 0, 1)
    for s in (1, -1): bite(s*(half(hy)+.02), 0, .24, .04, s, 0)
    sheet = poly("sheet", [(rnd(x), rnd(y)) for x, y in pts], .026, HIDE, extra=bites)
    f = face(hy)
    hide = [grp("hide", [sheet], at=[0, hy, rnd(f[2]+.02)], rotate=[rnd(-tilt), 0, 0])]
    for i, y in enumerate((bot+.03, hy, top-.03)):
        for s in (1, -1):
            j = 1 if s > 0 else 0
            p = at(j, y); q = [rnd(s*(half(y)-.07)), y, rnd(face(y)[2]+.03)]
            lash.append(rod(f"tie{i}{j}", p, q, .016, THONG))
    return ("Mass: four poles leaning to a lashed crossing, four rails lashed round them near the ground. Added: a notched hide panel tied across the front, wound lashings. "
            "Symmetry: about x.",
            T("rack", ["pole frame", "tripod", "drying rack", "camp frame", "hide rack", "lodge frame"], {"Wood": M("lumber"), "Leather": M("leather"), "Rawhide": M("rawhide")}, mount="ground"),
            [L("Wood", wood, .7), L("Leather", lash, .8), L("Rawhide", hide, .9)])

# ------------------------------------------------------------ 10 saddlebag
@design("travel")
def saddlebag():
    LE, LED, LEL = "#8c522c", "#5f361e", "#a86a3c"
    def body(g, c, n="body"):
        return grp(n, [box("core", [0, .185, 0], [.39+2*g, .35+2*g, .14+2*g], c, round=.7),
                       ball("belly", [0, .15, .022], [.42+2*g, .30+2*g, .19+2*g], c, blend=.05),
                       box("seat", [0, .065, 0], [.35+2*g, .12+2*g, .13+2*g], c, round=.8, blend=.04)])
    clip = lambda kids, c: grp("clip", kids, mode="intersect")
    def lid(g, c, y0):
        return grp("lid", [body(g, c), clip([box("up", [0, .40, .06], [.6, .30, .34], c), ball("hang", [0, .29, .06], [.50, 2*(.29-y0), .5], c)], c)])
    leather = [body(0, LE), lid(.014, LEL, .145)]
    leather.append(grp("stitch", [body(.0165, LED), clip([box("up", [0, .40, .06], [.6, .30, .34], LED), ball("hang", [0, .29, .06], [.47, .262, .5], LED)], LED),
                                  grp("inner", [box("up", [0, .40, .06], [.6, .30, .34], LED), ball("hang", [0, .29, .06], [.45, .245, .5], LED)], mode="sub")]))
    leather += [box("gusset", [0, .15, -.015], [.6, .5, .012], LED, mode="seam", blend=.008)]
    for s in (1, -1):
        leather.append(grp(f"strap{s}", [body(.022, LEL), clip([box("w", [s*.115, .21, .1], [.052, .30, .2], LEL)], LEL)]))
        leather.append(grp(f"tail{s}", [box("t", [s*.115, .065, .098], [.042, .13, .016], LED, round=.35), box("point", [s*.115, .0, .098], [.04, .04, .04], LED, mode="sub", rotate=[0, 0, 45]) if False else box("tip", [s*.115, .025, .096], [.032, .032, .014], LED, rotate=[0, 0, 45])]))
        leather.append(grp(f"loop{s}", [box("o", [0, 0, 0], [.085, .16, .03], LE, round=1), box("i", [0, -.012, 0], [.04, .095, .1], LE, round=1, mode="sub")], at=[s*.11, .39, -.045]))
    leather.append(box("tongue", [0, .155, .108], [.034, .075, .016], LED, round=.4))
    beads = []
    for s in (1, -1):
        beads.append(grp(f"beadband{s}", [body(.028, "#7fc4d0"), clip([box("w", [s*.115, .27, .1], [.044, .17, .2], "#7fc4d0")], "#7fc4d0")]))
        beads.append(grp(f"diamonds{s}", [body(.033, RED), grp("d", [box("q", [0, 0, .1], [.022, .022, .2], RED, rotate=[0, 0, 45])], at=[s*.115, .27, 0], repeat=lin(1, 3, 1, 0, .052, 0), mode="intersect")]))
    beads += [ball("rosette", [0, .215, .112], [.064, .064, .03], "#2c8f8a"), ball("ro_ring", [0, .215, .122], [.042, .042, .02], CREAM), ball("ro_eye", [0, .215, .130], [.022, .022, .014], RED)]
    metal = []
    for s in (1, -1):
        metal.append(grp(f"buckle{s}", [box("o", [0, 0, 0], [.066, .058, .020], "#b4b8bc", round=.25), box("i", [0, 0, 0], [.038, .032, .1], "#b4b8bc", mode="sub"),
                                       box("pin", [0, .006, .008], [.010, .046, .012], "#b4b8bc", round=.4)], at=[s*.115, .10, .124]))
    return ("Mass: a pillowy leather bag (rounded core, belly, seat). Trim: the flap and two straps are clipped copies of the body, a stitch line along the flap, a gusset seam. "
            "Added: hanging loops, strap tails with buckles, bead bands with diamonds, a bead rosette. Symmetry: about x.",
            T("saddlebag", ["bag", "beaded bag", "satchel", "leather bag", "pannier"], {"Leather": M("leather"), "Beads": M("glass"), "Silver": M("silver")}, mount="surface"),
            [L("Leather", leather, .75), L("Beads", beads, .35), L("Silver", metal, .3, 1)])

def main(names):
    for name in names or OUT:
        cat, cand, f = OUT[name]
        d = ROOT / "native_american/props" / cat / name / "candidates"
        d.mkdir(parents=True, exist_ok=True)
        about, tags, layers = f()
        (d / f"{cand}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")

if __name__ == "__main__":
    main(sys.argv[1:])
