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
            T("bracelet", ["turquoise cuff", "cuff bracelet", "jewellery", "silver bracelet", "bangle"], {"Silver": M("silver"), "Turquoise": M("turquoise")}, mount="surface", scale=5),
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
            T("sage_bundle", ["sage", "smudge stick", "herbs", "herb bundle", "dried herbs"], {"Herb": M("sage"), "Cord": M("sinew")}, mount="surface", scale=2),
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
            T("sweetgrass", ["braid", "sweetgrass braid", "grass braid", "herbs", "smudge"], {"Grass": M("sweetgrass"), "Cord": M("sinew")}),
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

# ============================================================ part 2
def circle_spl(n, cx, y, cz, r0, r1, a0, turn, rad_, c, m=12, wob=0, seed=0):
    rr = random.Random(seed); pts = []
    for i in range(m+1):
        f = i/m; a = a0+turn*f; r = r0+(r1-r0)*f+rr.uniform(-wob, wob)
        pts.append([cx+r*math.cos(a), y+rr.uniform(-wob, wob)*.5, cz+r*math.sin(a), rad_])
    return spl(n, pts, c)

# ------------------------------------------------------------ 11 lariat
@design("travel")
def rope_lariat():
    C, CD, CL = "#b99a68", "#8f7248", "#cbb07e"
    r = .0145; k = []
    for i, (dx, dz, y, R0) in enumerate(((0, 0, .016, .215), (.012, -.008, .038, .20), (-.016, .006, .058, .212), (.006, .012, .078, .19), (-.004, -.012, .034, .178), (.014, .004, .016, .185), (-.01, .006, .060, .176))):
        k.append(grp(f"turn{i}", [circle_spl("t", dx, y, dz, R0, R0+.004, i*.9, 2*math.pi+.35, r, (C, CL, C, CD)[i % 4], wob=.004, seed=i),
                                  box("lay", [0, y, 0], [.040, .05, .0045], CD, mode="seam", blend=.0045, rotate=[0, 40, 0], repeat=rad(44, R0, "y"))]))
    # the honda eye and its end
    k.append(spl("lead", [[-.19, .03, .08, r], [-.21, .016, .155, r], [-.17, .016, .215, r], [-.125, .016, .235, r]], C))
    k.append(spl("eye", [[-.125, .016, .235, r], [-.10, .016, .285, r], [-.045, .016, .29, r], [-.045, .016, .235, r], [-.085, .018, .218, r], [-.125, .016, .235, r]], C))
    k.append(grp("honda", [cyl(f"w{j}", [0, 0, j*.014], .024, .012, CL, axis="z", round=.6) for j in (-1, 0, 1)], at=[-.127, .022, .233], rotate=[0, 55, 0]))
    k.append(spl("tail", [[.19, .03, .08, r], [.212, .016, .15, r], [.18, .016, .215, r], [.14, .016, .24, r]], C))
    k.append(grp("whip", [cyl("w", [0, 0, 0], .022, .034, CL, axis="x", round=.5)]+[rod(f"s{j}", [0, 0, 0], [-.09, -.008, (j-2)*.02], .0075, (C, CL)[j % 2]) for j in range(5)], at=[.138, .019, .241], rotate=[0, 20, 0]))
    return ("Mass: seven loose turns of laid rope stacked in a coil (one spline each). Cut: the lay of the strands as repeated grooves. Added: eye loop with a wound knot, "
            "a whipped end with a tassel. Symmetry: none.",
            T("lariat", ["rope", "lasso", "coiled rope", "rope coil"], {"Rope": M("rope")}, mount="surface"),
            [L("Rope", k, .9)])

# ------------------------------------------------------------ 12 tent stakes
@design("camp")
def stakes_tent():
    cols = ("#9a6236", "#8a5530", "#a56d3e", "#7f4d2c")
    wood = []
    def stake(i, x, z, y0, tilt, lean, c):
        H = .42
        return grp(f"stake{i}", [S("polygon", "shaft", [0, .24, 0], [.062, H*.72, .062], c, points=8),
                                 lathe("point", [0, 0, 0], [[.002, 0], [.031, .092]], c),
                                 S("polygon", "neck", [0, .405, 0], [.046, .034, .046], "#6b4128", points=8),
                                 S("polygon", "head", [0, .448, 0], [.078, .054, .078], c, points=8, round=.12),
                                 cyl("crown", [0, .476, 0], .026, .012, "#c29a6a", round=.4),
                                 box("chop", [.038, .15, 0], [.022, .12, .1], "#c29a6a", mode="sub", rotate=[0, 0, 4])],
                   at=[x, y0, z], rotate=[lean, i*37, tilt])
    for i, (x, z, y0, tilt, lean) in enumerate(((-.050, 0, .014, 6, 0), (-.018, .022, .0, 2, 2), (.020, -.012, .036, -2, -1), (.052, .012, .002, -6, 1))):
        wood.append(stake(i, x, z, y0, tilt, lean, cols[i]))
    cord = []
    for i, y in enumerate((.188, .208, .228, .288, .308)):
        x, z = (.082 if y < .25 else .098), .056
        pts = [(-x, 0), (-x*.8, z), (0, z+.004), (x*.8, z), (x, 0), (x*.8, -z), (0, -z-.004), (-x*.8, -z), (-x, 0), (-x*.8, z)]
        cord.append(spl(f"turn{i}", [[px, y+px*.07, pz, .0102] for px, pz in pts], ("#c2a070", "#d2b482")[i % 2]))
    cord.append(ball("knot", [.02, .212, .054], .036, THONG))
    cord.append(spl("end_a", [[.02, .212, .058, .008], [.055, .17, .06, .008], [.06, .13, .052, .008]], THONG))
    return ("Mass: four eight-sided stakes side by side, each with a cone point, a waisted neck and a struck head. Cut: a flat chopped face. Added: two lashings of cord "
            "round the bundle, knot and end. Symmetry: none.",
            T("stakes", ["tent pegs", "tent stakes", "wooden pegs", "bundle of stakes"], {"Wood": M("lumber"), "Cord": M("sinew")}, mount="surface"),
            [L("Wood", wood, .7), L("Cord", cord, .85)])

# ------------------------------------------------------------ 13 bone comb
@design("household")
def comb_bone():
    BONE, BD = "#e3d4ae", "#8c7550"
    t = .034
    k = [box("plate", [0, .185, 0], [.19, .07, t], BONE, round=.12),
         box("grip", [0, .255, 0], [.13, .10, t], BONE),
         grp("lobes", [cyl("l", [.040, .318, 0], .044, t, BONE, axis="z", mirror="x", round=.15)]),
         cyl("waist", [.112, .262, 0], .058, .2, BONE, axis="z", mode="sub", mirror="x"),
         ball("notch", [0, .372, 0], [.03, .04, .2], BONE, mode="sub")]
    for i in range(8):
        x = -.082+i*.02343
        k.append(box(f"tooth{i}", [rnd(x), .11, 0], [.0145, .09, t*.82], BONE, round=.5))
        k.append(lathe(f"tip{i}", [rnd(x), 0, 0], [[.0022, 0], [.0055, .03], [.0072, .066]], BONE))
    def groove(n, at, r, w=.006, keep=None):
        kids = [cyl("o", [0, 0, 0], r+w/2, .02, BD, axis="z"), cyl("i", [0, 0, 0], r-w/2, .1, BD, axis="z", mode="sub")]
        if keep: kids.append(box("half", [keep[0]*r, keep[1]*r, 0], [2*r, 2*r, .2], BD, mode="intersect"))
        return grp(n, kids, at=at, mode="sub")
    for f, z in (("f", t/2), ("b", -t/2)):
        for s in (1, -1):
            k += [groove(f"eye{f}{s}", [s*.040, .318, z], .022), groove(f"dot{f}{s}", [s*.040, .318, z], .005, .008),
                  groove(f"scroll{f}{s}", [s*.022, .268, z], .024, .006, (s*.5, 0)), groove(f"scroll2{f}{s}", [s*.040, .212, z], .026), groove(f"core{f}{s}", [s*.040, .212, z], .008, .007)]
        k += [box(f"stem{f}", [0, .268, z], [.006, .07, .02], BD, mode="sub"), box(f"line{f}", [0, .163, z], [.168, .0065, .02], BD, mode="sub"),
              box(f"dia{f}", [0, .212, z], [.022, .022, .02], BD, mode="sub", rotate=[0, 0, 45])]
    return ("Mass: one flat carved bone: toothed bar, waisted grip, twin rounded lobes. Cut: the waist, the top notch, incised rings, scrolls and lines on both faces. "
            "Added: eight pointed teeth. Symmetry: about x.",
            T("comb", ["bone comb", "hair comb", "carved comb"], {"Bone": M("bone")}, mount="surface", scale=2),
            [L("Bone", k, .4)])

def turned(f, ys): return [[round(f(y), 4), round(y, 4)] for y in ys]
def spline_prof(pts, n=4):
    """Catmull-Rom through (r, y) points."""
    out = []
    P = [pts[0]]+pts+[pts[-1]]
    for i in range(1, len(P)-2):
        for j in range(n):
            t = j/n
            q = [0.5*(2*P[i][d]+(-P[i-1][d]+P[i+1][d])*t+(2*P[i-1][d]-5*P[i][d]+4*P[i+1][d]-P[i+2][d])*t*t+(-P[i-1][d]+3*P[i][d]-3*P[i+1][d]+P[i+2][d])*t**3) for d in (0, 1)]
            out.append([round(max(0, q[0]), 4), round(q[1], 4)])
    out.append(list(pts[-1]))
    res = [out[0]]
    for p in out[1:]:
        if p[1] > res[-1][1]+.001: res.append(p)
    return res
def rat(P, y):
    for (r0, a), (r1, b) in zip(P, P[1:]):
        if a <= y <= b: return r0+(r1-r0)*(y-a)/(b-a)
    return P[-1][0]
def shell(n, P, out, y0, y1, c, **k):
    ys = [y0]+[y for _, y in P if y0 < y < y1]+[y1]
    if len(ys) > 22: ys = [ys[round(i*(len(ys)-1)/21)] for i in range(22)]
    return lathe(n, [0, 0, 0], [[round(rat(P, y)+out, 4), round(y, 4)] for y in ys], c, **k)

# ------------------------------------------------------------ 14 cooking pot
@design("ceramics")
def pot_cooking():
    C, CD, SOOT = "#a65a38", "#6d3420", "#7c432d"
    P = spline_prof([(.085, 0), (.155, .028), (.198, .095), (.205, .155), (.185, .215), (.142, .258), (.128, .285), (.145, .315), (.168, .335)], 2)
    body = lathe("body", [0, 0, 0], P, C)
    lip = grp("lip", [cyl("o", [0, .337, 0], .174, .022, C, round=.8), cyl("i", [0, .337, 0], .140, .1, CD, mode="sub")])
    hollow = lathe("hollow", [0, 0, 0], [[.0, .03], [.11, .045], [.172, .10], [.182, .155], [.162, .215], [.120, .255], [.108, .285], [.125, .315], [.146, .34], [.15, .37]], CD, mode="sub")
    y0, y1 = .135, .215; ym = (y0+y1)/2; n = 14; w = 2*math.pi*.20/n
    ang = math.degrees(math.atan2(y1-y0-.02, w/2)); ln = math.hypot(w/2, y1-y0-.02)
    bars = []
    for j, dy in enumerate((-.014, .014)):
        bars.append(grp(f"zig{j}", [box("a", [-w/4, ym+dy, .19], [ln, .0075, .1], CD, rotate=[0, 0, ang]), box("b", [w/4, ym+dy, .19], [ln, .0075, .1], CD, rotate=[0, 0, -ang])]))
    incise = grp("incised", [grp("ring", [grp("unit", bars)], repeat=rad(n, .0001)),
                             cyl("l0", [0, .118, 0], .3, .008, CD), cyl("l1", [0, .232, 0], .3, .008, CD), shell("keep", P, -.007, .09, .26, CD, mode="sub")], mode="sub")
    base = cyl("scorch", [0, .075, 0], .3, .006, SOOT, mode="seam", blend=.003)
    return ("Mass: a turned round-bellied pot with a waisted neck and flared lip. Cut: the hollow inside, two incised lines and a doubled zigzag band. "
            "Added: rolled lip. Symmetry: round.",
            T("pot", ["cooking pot", "clay pot", "jar", "cauldron"], {"Terracotta": M("terracotta")}, mount="ground",
              sockets={"stew": {"for": "stew", "at": [0, .24, 0], "size": .23}}),
            [L("Terracotta", [body, lip, hollow, incise], .75)])

# ------------------------------------------------------------ 15 canteen
@design("ceramics")
def canteen_clay():
    C, CD, CK = "#a9603c", "#7a3f26", "#b08a58"
    y = .15
    clay = [ball("belly", [0, y, 0], [.30, .30, .235], C),
            lathe("neck", [0, 0, 0], [[.075, .272], [.047, .30], [.040, .335], [.044, .358], [.052, .366], [.050, .378]], C, blend=.012),
            box("base", [0, -.092, 0], [.6, .2, .6], C, mode="sub"),
            cyl("bore", [0, .37, 0], .03, .06, CD, mode="sub"),
            cyl("collar", [0, .340, 0], .048, .013, CD, round=.7),
            grp("lug", [cyl("o", [0, 0, 0], .036, .034, C, axis="z", round=.5), cyl("i", [0, 0, 0], .015, .1, CD, axis="z", mode="sub")], at=[.122, .255, 0], rotate=[0, 0, -40], mirror="x"),
            ball("burn", [0, y, 0], [.302, .302, .237], C, mode="intersect") if False else cyl("ridge", [0, y, 0], .3, .006, CD, axis="z", mode="seam", blend=.004)]
    cork = [lathe("cork", [0, 0, 0], [[.026, .35], [.030, .378], [.040, .382], [.043, .418], [.038, .424]], CK)]
    rope_ = []
    for s in (1, -1):
        rope_.append(spl(f"sling{s}", [[s*x, yy, z, .0105] for x, yy, z in ((.13, .262, .0), (.172, .232, .012), (.170, .14, .025), (.188, .05, .035), (.20, .012, .06), (.16, .012, .10), (.10, .012, .085), (.04, .012, .035))], "#b0905c"))
        rope_.append(cyl(f"tie{s}", [s*.135, .262, 0], .019, .03, "#8a6c42", round=.5, rotate=[0, 0, -40*s]))
    return ("Mass: a flattened round clay flask on a flat foot, turned neck blended on. Cut: foot, mouth, lug eyes, the joining line of the two halves. "
            "Added: pierced lugs, cork stopper, rope sling lying round the foot. Symmetry: about x.",
            T("canteen", ["water flask", "clay flask", "water jug", "bottle", "gourd"], {"Terracotta": M("terracotta", hollow=True), "Cork": M("cork"), "Rope": M("rope")}, mount="ground"),
            [L("Terracotta", clay, .6), L("Cork", cork, .85), L("Rope", rope_, .9)])

# ------------------------------------------------------------ 16 painted bowl
@design("ceramics")
def bowl_painted():
    CR, IN, RU, DK = "#ddc79c", "#a9522f", "#a5432b", "#3d2a22"
    P = spline_prof([(.088, 0), (.138, .022), (.186, .075), (.198, .128), (.188, .165), (.172, .192)], 3)
    body = lathe("body", [0, 0, 0], P, CR)
    hollow = lathe("hollow", [0, 0, 0], [[.0, .022], [.10, .032], [.152, .065], [.176, .12], [.170, .165], [.156, .195], [.155, .22]], IN, mode="sub")
    rim = grp("rim", [cyl("o", [0, .191, 0], .1765, .013, DK, round=.6), cyl("i", [0, .191, 0], .157, .1, DK, mode="sub")])
    foot = shell("foot_paint", P, .0012, .001, .03, IN)
    def paint(n, shapes, c, out=.0022, y0=.04, y1=.19):
        return grp(n, shapes+[shell("skin", P, out, y0, y1, c, mode="intersect"), shell("in", P, -.012, y0, y1, c, mode="sub")])
    ring = lambda n, y, h, c, out=.0025: paint(n, [cyl("b", [0, y, 0], .3, h, c)], c, out)
    bands = [ring("top", .172, .011, DK), ring("top2", .156, .006, RU), ring("low", .074, .011, DK), ring("low2", .060, .006, DK)]
    n = 7; w = 2*math.pi*.192/n; h = .060; ym = .116
    ang = math.degrees(math.atan2(h, w/2)); ln = math.hypot(w/2, h)+.008
    def around(nm, unit, c, out): return paint(nm, [grp("ring", [grp("unit", unit)], repeat=rad(n, .0001))], c, out)
    zig = [box("a", [-w/4, ym, .19], [ln, .019, .12], DK, rotate=[0, 0, ang]), box("b", [w/4, ym, .19], [ln, .019, .12], DK, rotate=[0, 0, -ang])]
    tri = lambda nm, x, y, wd, ht, flip, c: box(nm, [x, y, .19], [wd, ht, .12], c, cone=.95, **({"rotate": [0, 0, 180]} if flip else {}))
    bands += [around("zigzag", zig, DK, .003),
              around("up", [tri("t", 0, ym-.016, .085, .036, False, RU)], RU, .002),
              around("down", [tri("t", w/2, ym+.017, .085, .034, True, RU)], RU, .002)]
    return ("Mass: a turned round bowl. Cut: deep inside, terracotta slip showing. Trim: painted bands, a zigzag with stepped red triangles above and below, "
            "dark rim, red foot. Symmetry: round.",
            T("bowl", ["painted bowl", "pottery bowl", "clay bowl", "dish"], {"Pottery": M("terracotta", finish=["painted"])}, mount="surface",
              sockets={"water": {"for": "water", "at": [0, .14, 0], "size": .32}}),
            [L("Pottery", [body, hollow, rim, foot]+bands, .45)])

# ------------------------------------------------------------ 17 woven tote
@design("containers")
def bag_woven():
    ST, SD, SL = "#c2a062", "#8d6f3c", "#d3b477"
    H = .30
    def body(g, c, n="body"):
        return grp(n, [box("main", [0, H/2, 0], [.37+2*g, H+2*g*0, .15+2*g], c, round=.3),
                       ball("belly", [0, .11, 0], [.40+2*g, .24, .19+2*g], c, blend=.04),
                       box("foot", [0, .04, 0], [.37+2*g, .08, .15+2*g], c, round=.45, blend=.03)])
    k = [body(0, ST), box("mouth", [0, .31, 0], [.33, .12, .11], SD, mode="sub", round=.3)]
    k.append(box("rows", [0, .15, 0], [.6, .006, .4], SD, mode="seam", blend=.007, repeat=lin(1, 11, 1, 0, .024, 0)))
    for i in range(11):
        yy = .03+i*.024
        k.append(grp(f"stitch{i}", [box("s", [0, 0, 0], [.0055, .03, .4], SD, rotate=[0, 0, 36 if i % 2 else -36])], at=[.008 if i % 2 else 0, yy, 0], repeat=lin(17, 1, 1, .025, 0, 0), mode="seam", blend=.0055))
    rim = [grp(f"rim{s}", [spl("r", [[-.162, H-.004, s*.045, .014], [-.10, H, s*.068, .014], [0, H-.006, s*.072, .014], [.10, H, s*.068, .014], [.162, H-.004, s*.045, .014]], SL),
                           box("lay", [0, H, s*.066], [.006, .05, .08], SD, mode="seam", blend=.005, rotate=[0, 0, 35], repeat=lin(13, 1, 1, .025, 0, 0))]) for s in (1, -1)]
    rim.append(spl("end", [[.162, H-.004, -.045, .014], [.175, H-.006, 0, .014], [.162, H-.004, .045, .014]], SL, mirror="x"))
    handles = []
    for s in (1, -1):
        pts = [(-.092, H-.075, .083), (-.095, H, .080), (-.083, .40, .064), (-.045, .462, .055), (0, .478, .052), (.045, .462, .055), (.083, .40, .064), (.095, H, .080), (.092, H-.075, .083)]
        handles.append(spl(f"handle{s}", [[x, yy, s*z, .0135] for x, yy, z in pts], SL))
        handles.append(cyl(f"anchor{s}", [.093, H-.055, s*.083], .021, .03, SD, round=.5, mirror="x"))
    return ("Mass: a soft rounded bag, wider at the foot. Cut: the open mouth, the woven courses (rows and slanted stitches). Added: braided rim roll, two arched braided handles "
            "sewn on. Symmetry: about x and z.",
            T("bag", ["tote bag", "woven bag", "basket bag", "basket", "carrier"], {"Fibre": M("raffia")}, mount="ground"),
            [L("Fibre", k+rim+handles, .9)])

# ------------------------------------------------------------ 18 moccasins
@design("clothing")
def moccasins():
    TAN, TD, SOLE = "#b08a55", "#8a6638", "#6a4526"
    SKY, WH, BL = "#7fc0cc", "#eee6d4", "#2d5f95"
    def body(g, c, n="body"):
        return grp(n, [ball("toe", [0, .062, .11], [.19+2*g, .13+2*g, .28+2*g], c),
                       ball("mid", [0, .072, -.005], [.185+2*g, .15+2*g, .28+2*g], c, blend=.05),
                       ball("heel", [0, .078, -.12], [.18+2*g, .17+2*g, .19+2*g], c, blend=.05),
                       lathe("ankle", [0, 0, -.11], [[.084+g, .07], [.072+g, .14], [.074+g, .19], [.088+g, .245]], c, blend=.035),
                       box("flat", [0, -.19, 0], [.6, .4, .9], c, mode="sub")])
    def clipped(n, g, c, art): return grp(n, [body(g, c), grp("clip", art, mode="intersect")])
    mouth = lambda c: grp("mouth", [ball("o", [0, .255, -.11], [.13, .12, .125], c), box("slit", [0, .20, -.04], [.028, .12, .09], c, rotate=[28, 0, 0])], mode="sub")
    def place(n, k): return grp(n, [grp("turn", k, at=[.108, 0, 0], rotate=[0, 7, 0])], mirror="x")
    leather = [body(0, TAN), mouth(TD),
               box("vamp_seam", [0, .14, .09], [.2, .2, .2], TD, mode="seam", blend=.001) if False else grp("vamp", [cyl("o", [0, .1, .09], .066, .3, TD), cyl("i", [0, .1, .09], .060, .4, TD, mode="sub")], mode="seam", blend=.006),
               ball("tongue", [0, .165, -.02], [.075, .06, .10], TAN, blend=.01)]
    sole = [clipped("sole", .006, SOLE, [box("s", [0, .012, 0], [.5, .024, .8], SOLE)])]
    band = [clipped("band", .0045, SKY, [box("s", [0, .045, 0], [.5, .042, .8], SKY)]),
            clipped("edge", .0065, WH, [box("s", [0, .069, 0], [.5, .008, .8], WH)])]
    for i, z in enumerate((-.17, -.10, -.03, .04, .11, .18)):
        band.append(clipped(f"tri{i}", .0075, RED, [box("t", [0, .046, z], [.6, .038, .048], RED, cone=.0), box("cut_a", [0, .066, z+.028], [.7, .06, .036], RED, mode="sub", rotate=[38, 0, 0]),
                                                       box("cut_b", [0, .066, z-.028], [.7, .06, .036], RED, mode="sub", rotate=[-38, 0, 0])]))
    band.append(clipped("tri_toe", .0075, RED, [box("t", [0, .045, .23], [.035, .036, .2], RED, rotate=[0, 0, 45])]))
    star = lambda nm, g, c, w, l, ang: clipped(nm, g, c, [box("a", [0, .15, .125], [w, .2, l], c, rotate=[0, ang, 0]), box("b", [0, .15, .125], [w, .2, l], c, rotate=[0, ang+90, 0])])
    band += [star("star_red", .005, RED, .018, .105, 0), star("star_blue", .0065, BL, .016, .085, 45), clipped("disc", .008, WH, [cyl("c", [0, .15, .125], .022, .2, WH)]), clipped("dot", .0095, RED, [cyl("c", [0, .15, .125], .009, .2, RED)])]
    lace = [ball("knot", [0, .197, -.008], .032, "#d0ae74"),
            spl("bow_a", [[0, .197, -.008, .0085], [-.05, .214, .012, .0085], [-.062, .19, .028, .0085], [0, .195, -.002, .0085]], "#d0ae74", mirror="x"),
            spl("end", [[.004, .194, -.002, .0085], [.028, .172, .045, .0085], [.052, .145, .06, .0085]], "#d0ae74", mirror="x")]
    collar = grp("cuff", [cyl("o", [0, .228, -.11], .094, .016, TD, round=.6), cyl("i", [0, .228, -.11], .076, .1, TD, mode="sub"), box("front", [0, .228, -.02], [.05, .1, .08], TD, mode="sub")])
    return ("Mass: a pair of soft shoes (toe, instep, heel and ankle blended, flat sole). Cut: the foot opening and slit, the vamp stitch line. Trim: beaded side band with "
            "red triangles, starburst on each toe, all clipped copies of the upper. Added: tongue, collar, laced bow. Symmetry: the pair mirrored.",
            T("moccasins", ["shoes", "beaded moccasins", "slippers", "footwear", "boots"], {"Leather": M("leather"), "Sole": M("rawhide"), "Beads": M("glass"), "Laces": M("leather")}, mount="surface", scale=2),
            [L("Leather", [place("shoes", leather+[collar])], .85), L("Sole", [place("soles", sole+[mouth(SOLE)])], .9), L("Beads", [place("beads", band+[mouth(SKY)])], .4), L("Laces", [place("laces", lace)], .8)])

# ------------------------------------------------------------ 19 sash
@design("clothing")
def sash_beaded():
    SKY, WH, BL, TAN = "#a9d0cc", "#efe8d8", "#2f5d86", "#a57f52"
    W = .13
    back, beads, fringe = [], [], []
    def seg(nm, a, b, z, t=.024, ext=.04):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); ang = math.degrees(math.atan2(-dx, dy)); cx, cy = (a[0]+b[0])/2, (a[1]+b[1])/2
        fr = z+t/2
        def put(n, along, across, w, h, c, depth, lift, r=0):
            u, v = dx/l, dy/l; x = cx+u*along+v*across; y = cy+v*along-u*across
            return box(n, [rnd(x), rnd(y), rnd(fr+lift-depth/2)], [w, h, depth], c, rotate=[0, 0, rnd(ang+r)])
        back.append(box(nm, [rnd(cx), rnd(cy), z], [W+.012, l+ext, t], TAN, round=.12, rotate=[0, 0, rnd(ang)]))
        k = [put("field", 0, 0, W-.004, l+ext*.6, SKY, .012, .006)]
        for s in (1, -1):
            k.append(put(f"edge{s}", 0, s*(W/2-.012), .018, l+ext*.6, WH, .012, .009))
            k.append(put(f"rim{s}", 0, s*(W/2-.012), .0075, l+ext*.6, RED, .012, .012))
        m = max(1, int(l/.125))
        for i in range(m):
            al = -l/2+(i+.5)*l/m
            k += [put(f"sq{i}", al, 0, .052, .052, BL, .012, .010, 45), put(f"sq_in{i}", al, 0, .034, .034, WH, .012, .013, 45), put(f"sq_c{i}", al, 0, .018, .018, RED, .012, .016, 45)]
        for i in range(m+1):
            al = -l/2+i*l/m
            if 0 < i < m: k.append(put(f"bar{i}", al, 0, .07, .012, RED, .012, .009))
        beads.extend(grp(f"{nm}_{x['name']}", [x]) for x in k)
    XY = .42
    for nm, s, z in (("a", 1, .016), ("b", -1, -.010)):
        foot = (-s*.155, .17); top = (s*.215, .72); peak = (s*.225, .86)
        seg(f"{nm}_low", foot, top, z)
        seg(f"{nm}_up", top, peak, z, ext=.03)
        for i in range(7):
            f = -1+2*i/6; u = (s*.155+s*.215, XY*0+.72-.17); l = math.hypot(*u); u = (u[0]/l, u[1]/l); n = (u[1], -u[0])
            p = [foot[0]+n[0]*f*.06-u[0]*.02, foot[1]+n[1]*f*.06-u[1]*.02, z]
            q = [p[0]-u[0]*.16+n[0]*f*.025, max(.009, p[1]-u[1]*.17-(.01 if i % 2 else 0)), z]
            fringe.append(rod(f"{nm}_fr{i}", R(p), R(q), .009, "#c7a671"))
    back.append(box("yoke", [0, .862, -.045], [.56, .12, .022], TAN, round=.2))
    back.append(box("yoke_l", [.232, .855, -.012], [.11, .11, .062], TAN, round=.3, mirror="x"))
    back.append(box("yoke_line", [0, .862, -.034], [.43, .012, .012], "#8a6a42", mode="seam", blend=.006))
    beads += [ball("medal", [0, XY+.015, .036], [.155, .155, .022], WH), ball("m_red", [0, XY+.015, .043], [.128, .128, .022], RED), ball("m_sky", [0, XY+.015, .048], [.100, .100, .022], SKY),
              ball("m_blue", [0, XY+.015, .053], [.062, .062, .022], BL), ball("m_eye", [0, XY+.015, .058], [.028, .028, .022], WH)]
    return ("Mass: a wide band laid crossed: two diagonal straps rising to a plain yoke behind. Trim: beaded field, striped borders, stepped squares, a round medallion at the "
            "crossing. Added: long fringe at both ends. Symmetry: about x but one strap lies over the other.",
            T("sash", ["beaded sash", "belt", "bandolier", "beadwork"], {"Leather": M("leather"), "Beads": M("glass"), "Fringe": M("leather")}, mount="wall"),
            [L("Leather", back, .85), L("Beads", beads, .4), L("Fringe", fringe, .85)])

# ------------------------------------------------------------ 20 metate
@design("kitchen", "c02")
def metate_mano():
    ST, SD, SL, MA = "#a7a296", "#918c81", "#bcb7aa", "#8d877b"
    top, th = .21, .10
    stone = [box("slab", [0, top-th/2, 0], [.36, th, .52], ST, round=.03)]
    # rough hewn faces: shallow tilted planes knocked off the corners and edges
    for i, (at, size, rot) in enumerate((((.205, .24, .1), (.08, .14, .7), (0, 3, 24)), ((-.205, .235, -.05), (.08, .14, .7), (0, -4, -21)), ((.20, .13, 0), (.08, .12, .7), (0, 2, -30)),
                                         ((-.20, .13, .02), (.08, .12, .7), (0, -2, 32)), ((.17, top-.05, .29), (.14, .3, .09), (0, 42, 6)), ((-.175, top-.05, .29), (.14, .3, .09), (0, -38, -5)),
                                         ((.175, top-.05, -.29), (.14, .3, .09), (0, -40, 4)), ((-.17, top-.05, -.29), (.14, .3, .09), (0, 45, -7)), ((0, .265, .29), (.5, .09, .09), (38, 0, 3)),
                                         ((0, .13, -.285), (.5, .09, .09), (40, 0, -4)), ((0, .13, .285), (.5, .09, .09), (-36, 0, 2)))):
        stone.append(box(f"facet{i}", list(at), list(size), ST, mode="sub", rotate=list(rot)))
    # broad shallow hammer scars on the flanks and ends, and two unequal knocked-off corners
    for i, (at, size) in enumerate((((.245, .165, .12), (.16, .11, .20)), ((.248, .19, -.11), (.17, .09, .17)), ((-.247, .17, .02), (.16, .12, .22)), ((-.245, .2, -.18), (.15, .09, .14)),
                                    ((.06, .15, .325), (.2, .11, .15)), ((-.11, .19, .322), (.16, .09, .14)), ((-.03, .15, -.323), (.24, .12, .15)))):
        stone.append(ball(f"scar{i}", list(at), list(size), ST, mode="sub"))
    stone.append(box("corner_a", [.19, top-.05, .27], [.085, .3, .085], ST, mode="sub", rotate=[0, 38, 8]))
    stone.append(box("corner_b", [-.19, top-.05, -.27], [.11, .3, .11], ST, mode="sub", rotate=[0, 50, -9]))
    stone.append(cyl("trough", [0, top+.205, 0], .252, .8, SL, axis="z", mode="sub"))
    for i, (x, z, ry) in enumerate(((.115, .17, 8), (-.115, .17, -10), (.11, -.17, -6), (-.112, -.172, 12))):
        stone.append(grp(f"leg{i}", [box("leg", [0, 0, 0], [.102, .145, .116], SD, cone=.38, rotate=[180, 0, 0], round=.02)], at=[x, .0725, z], rotate=[0, ry, 0]))
    mano = [grp("mano", [lathe("roll", [0, 0, 0], [[.024, -.215], [.041, -.20], [.048, -.12], [.050, 0], [.047, .13], [.040, .20], [.022, .215]], MA, axis="x"),
                         box("worn", [0, -.075, 0], [.6, .08, .2], MA, mode="sub")], at=[.0, top+.027, .03], rotate=[0, 24, 0])]
    return ("Mass: a thick hewn stone slab on four tapered squarish legs. Cut: rough facets round edges and corners, an open trough worn from end to end. Added: a long mano "
            "with a ground flat lying across the trough on its rims. Symmetry: none (hewn by hand).",
            T("metate", ["grinding stone", "quern", "mill stone", "mano", "corn grinder"], {"Stone": M("basalt"), "Stone_mano": M("basalt")}, mount="ground"),
            [L("Stone", stone, .9), L("Stone_mano", mano, .85)])

FIT = {"canteen_clay": .84, "bowl_painted": .94}
def scaled(o, k):
    if isinstance(o, list): return [scaled(x, k) for x in o]
    if not isinstance(o, dict): return o
    def num(v): return [num(x) for x in v] if isinstance(v, list) else round(v*k, 5)
    out = {}
    for key, v in o.items():
        if key in ("at", "size", "from", "to", "radius", "profile", "points", "steps", "blend"): out[key] = num(v)
        elif key in ("children", "shapes", "repeat"): out[key] = scaled(v, k)
        else: out[key] = v
    if "radial" in o and "radius" in o: out["radius"] = num(o["radius"])
    return out

def main(names):
    for name in names or OUT:
        cat, cand, f = OUT[name]
        d = ROOT / "native_american/props" / cat / name / "candidates"
        d.mkdir(parents=True, exist_ok=True)
        about, tags, layers = f()
        if name in FIT:
            k = FIT[name]; layers = scaled(layers, k)
            for so in tags.get("sockets", {}).values(): so["at"] = [round(v*k, 4) for v in so["at"]]; so["size"] = round(so["size"]*k, 4)
        (d / f"{cand}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")

if __name__ == "__main__":
    main(sys.argv[1:])
