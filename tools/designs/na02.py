"""Native American bow, quiver, tomahawk, flute, spear, flint knife, ball-headed club, hide drum.  python tools/designs/na02.py [id ...]"""
import sys, json, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond

WOOD, WOOD_P, WOOD_D, RED = "#9a6236", "#bd8a52", "#4a2f20", "#a63a2b"
LEATHER, LEATHER_D, THONG, SINEW = "#8a4f2a", "#5e3620", "#b98d5a", "#d8c49a"
HIDE, HIDE_D = "#c9a05e", "#a98046"
STONE, STONE_D, STONE_L = "#8d9093", "#6f7377", "#a9acad"
CREAM, BROWN, BLUE, PALEBLUE = "#eee4cc", "#54382a", "#2f6f96", "#8fbccb"

def R(v): return [round(float(x), 4) for x in v]
def spl(n, pts, c, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": 0, "curvature": 1, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 1), **k}
def wrap(n, y0, y1, r, pitch, c, x=0, z=0, tilt=4):
    """Cord wound round a shaft of radius r from y0 to y1: a sleeve and one ring repeated."""
    m = max(1, round((y1-y0)/pitch)); p = (y1-y0)/m
    return grp(n, [cyl("sleeve", [0, (y0+y1)/2, 0], r, y1-y0, c, round=.1),
                   grp("turns", [cyl("turn", [0, 0, 0], r+p*.3, p*.82, c, round=.9, rotate=[0, 0, tilt])], at=[0, (y0+y1)/2, 0], repeat=lin(1, m, 1, 0, p, 0))], at=[x, 0, z])
def poly(n, pts, t, c, extra=(), **k):
    """Flat convex polygon in the xy plane (points counter-clockwise), thickness t: a slab with every edge cut off."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; B = 2*max(max(xs)-min(xs), max(ys)-min(ys))
    kids = [box("slab", [(max(xs)+min(xs))/2, (max(ys)+min(ys))/2, 0], [max(xs)-min(xs)+.004, max(ys)-min(ys)+.004, t], c)]
    for i, (p, q) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy); nx, ny = dy/l, -dx/l
        kids.append(box(f"edge{i}", R([(p[0]+q[0])/2+nx*B/2, (p[1]+q[1])/2+ny*B/2, 0]), [2*B, B, t*4], c, mode="sub", rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 2)]))
    return grp(n, kids+list(extra), **k)

def feather(n, at, l, w, d, c=CREAM, tip=BROWN, tilt=0, turn=0, quill=THONG):
    """Leaf-shaped blade of length l hanging its root at the origin, pointing to +y; rotate with tilt. Dark tip, raised quill, notches."""
    a, b = w/2, l*.44
    def blade(m, col, dd): return almond(m, [0, l*.54, 0], a, b, dd, col)
    k = [blade("vane", c, d),
         grp("tip", [blade("t", tip, d*1.12), box("upper", [0, l*1.02, 0], [w*2, l*.62, d*3], tip, mode="intersect", rotate=[0, 0, 10])])]
    for i, (s, y, ang) in enumerate(((1, .40, 38), (-1, .56, -38), (1, .70, 38))):
        k.append(box(f"notch{i}", [s*a*.98, l*y, 0], [w*.55, l*.028, d*4], tip if y > .65 else c, mode="sub", rotate=[0, 0, ang*1]))
    k.append(rod("quill", [0, 0, 0], [0, l*.9, 0], max(.0065, d*.36), quill))
    k.append(rod("rib", [0, l*.06, d*.42], [0, l*.82, d*.42], d*.22, quill))
    k.append(rod("rib_back", [0, l*.06, -d*.42], [0, l*.82, -d*.42], d*.22, quill))
    return grp(n, k, at=at, rotate=[0, turn, tilt])

def T(is_, aka, layers, mount="held", **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}

# ---------------------------------------------------------------- bow
def bow_wood():
    H = .76
    half = [(0, -.150, .034), (.09, -.156, .031), (.20, -.215, .034), (.34, -.250, .033), (.48, -.205, .029), (.60, -.115, .025), (.68, -.062, .021), (.725, -.064, .018), (.76, -.100, .016)]
    pts = [[x, H-y, 0, r] for y, x, r in half[::-1]] + [[x, H+y, 0, r] for y, x, r in half[1:]]
    wood = [spl("limbs", pts, WOOD_P), ball("nock_top", [-.103, H+.762, 0], .040, WOOD), ball("nock_bottom", [-.103, H-.762, 0], .040, WOOD),
            grp("grip_core", [cyl("core", [-.151, H, 0], .031, .2, WOOD)])]
    wraps = [wrap("grip", H-.12, H+.12, .040, .020, "#b98d5a", x=-.151),
             wrap("nock_wrap_top", H+.655, H+.700, .021, .015, LEATHER_D, x=-.066, tilt=-10), wrap("nock_wrap_bottom", H-.700, H-.655, .021, .015, LEATHER_D, x=-.066, tilt=10)]
    string = [rod("string", [-.052, H-.69, 0], [-.052, H+.69, 0], .0105, SINEW)]
    return ("Mass: one tapering spline, double-curved, recurved tips. Added: wound grip, nock wraps, nock knobs, straight sinew string. Symmetry: mirrored top and bottom.",
            T("bow", ["hunting bow", "wooden bow", "recurve bow", "archery"], {"Wood": {"material": "lumber"}, "Leather": {"material": "leather"}, "Sinew": {"material": "sinew"}}),
            [L("Wood", wood, .45), L("Leather", wraps, .7), L("Sinew", string, .7)])

# ---------------------------------------------------------------- quiver
def quiver_arrows():
    P = [(.048, 0), (.072, .006), (.080, .03), (.082, .09), (.088, .20), (.096, .34), (.104, .46), (.112, .53), (.114, .555)]
    def off(d, y0, y1):
        def r(y):
            for (r0, a), (r1, b) in zip(P, P[1:]):
                if a <= y <= b: return r0+(r1-r0)*(y-a)/(b-a)
            return P[-1][0]
        ys = [y0]+[y for _, y in P if y0 < y < y1]+[y1]
        return [[round(r(y)+d, 4), round(y, 4)] for y in ys]
    body = lathe("body", [0, 0, 0], [list(p) for p in P], HIDE)
    mouth = lathe("mouth", [0, 0, 0], [[0, .12], [.06, .16], [.084, .34], [.100, .53], [.104, .60]], "#5b3f24", mode="sub")
    rim = grp("rim", [cyl("o", [0, .548, 0], .122, .026, HIDE_D, round=.7), cyl("i", [0, .548, 0], .100, .1, HIDE_D, mode="sub")])
    base_seam = cyl("base_seam", [0, .045, 0], .2, .007, HIDE_D, mode="seam", blend=.006)
    side_seam = box("side_seam", [-.1, .27, 0], [.06, .5, .005], HIDE_D, mode="seam", blend=.005)
    hide = [body, mouth, rim, base_seam, side_seam]
    bands = []
    for n, y0, y1 in (("low", .085, .170), ("high", .400, .490)):
        ym = (y0+y1)/2
        bands.append(lathe(f"{n}_ground", [0, 0, 0], off(.005, y0, y1), CREAM))
        for j, (a, b) in enumerate(((y0, y0+.014), (y1-.014, y1))): bands.append(lathe(f"{n}_edge{j}", [0, 0, 0], off(.009, a, b), BLUE))
        for j, (col, a0, size) in enumerate(((BLUE, 0, .036), (RED, 22.5, .030))):
            ringg = grp("ring", [box("diamond", [0, 0, 0], [size, size, .05], col, rotate=[0, 0, 45])], repeat=rad(8, .09))
            bands.append(grp(f"{n}_motif{j}", [grp("at", [ringg], at=[0, ym, 0], rotate=[0, a0, 0]), lathe("skin", [0, 0, 0], off(.010, y0, y1), col, mode="intersect")]))
    strap = [spl("strap", [[-.100, .505, -.01, .016], [-.20, .50, -.02, .016], [-.235, .40, -.025, .016], [-.19, .27, -.025, .016], [-.205, .15, -.02, .016], [-.155, .07, -.01, .016], [-.070, .075, 0, .016]], LEATHER)]
    fringe = [cyl("knot", [.035, .405, .108], .018, .02, THONG, axis="z", round=.6)]
    for i, (dx, l, dz) in enumerate(((-.030, .25, 0), (-.008, .31, .006), (.015, .27, 0), (.040, .22, .004))):
        fringe.append(spl(f"fringe{i}", [[.035+dx*.3, .41, .108, .009], [.035+dx, .34, .120+dz, .009], [.035+dx*1.3, .41-l, .112+dz, .0085]], THONG))
    arrows, fl, heads = [], [], []
    for i, (x, z, tx, tz, top) in enumerate(((-.040, .0, -.085, -.01, .84), (-.005, .040, -.012, .05, .91), (.015, -.040, .055, -.055, .95), (.045, .020, .135, .03, .87), (.052, -.020, .205, -.025, .80))):
        a, b = [x*.4, .22, z*.4], [tx, top, tz]
        arrows.append(rod(f"shaft{i}", a, b, .0105, WOOD_P))
        d = [q-p for p, q in zip(a, b)]; tilt = -math.degrees(math.atan2(d[0], d[1]))
        f = lambda t: [p+q*t for p, q in zip(a, d)]
        t0 = (top-.25-.22)/d[1]
        fl.append(feather(f"fletch{i}", R(f(t0)), .235, .072, .018, tilt=round(tilt, 1), turn=(-20, 0, 15, -5, 20)[i], quill=WOOD_P))
        arrows.append(rod(f"nock{i}", f(.985), f(1.02), .014, RED, round=.3))
    return ("Mass: a tapered hide tube (lathe), hollow mouth, rim roll. Trim: two painted bands with diamonds, clipped to the skin. Added: looping strap, "
            "hanging fringe, five arrows fanned in the mouth with leaf-shaped fletching (quill, notches, dark tips). Symmetry: none.",
            T("quiver", ["arrows", "arrow holder", "quiver of arrows", "archery"], {"Rawhide": {"material": "rawhide", "finish": ["painted"]}, "Leather": {"material": "leather"}, "Wood": {"material": "lumber"}, "Feather": {"material": "feather"}}),
            [L("Rawhide", hide+bands, .9), L("Leather", strap+fringe, .75), L("Wood", arrows, .6), L("Feather", fl, .85)])

# ---------------------------------------------------------------- tomahawk
def tomahawk():
    haft = lathe("haft", [0, 0, 0], [[.010, .028], [.026, .034], [.027, .048], [.019, .062], [.019, .20], [.020, .33], [.023, .42], [.026, .47], [.026, .535], [.022, .548]], WOOD)
    pommel_seam = cyl("butt_seam", [0, .052, 0], .06, .006, WOOD_D, mode="seam", blend=.004)
    y = .475
    edge = [(.200, y-.098), (.216, y-.058), (.218, y-.012), (.210, y+.026), (.196, y+.056)]
    under = [cyl("under", [.072, y-.140, 0], .094, .2, STONE_D, axis="z", mode="sub")]
    pts = [(0, y-.050), (.170, y-.142)] + edge + [(.080, y+.040), (0, y+.042)]
    blade = poly("blade", pts, .046, STONE, extra=[*under,
        box("grind_f", [.168, y-.02, .061], [.20, .34, .08], "#c2c4c4", mode="sub", rotate=[0, 17, 0]), box("grind_b", [.168, y-.02, -.061], [.20, .34, .08], "#c2c4c4", mode="sub", rotate=[0, -17, 0])])
    poll = grp("poll", [ball("nose", [-.062, y, 0], [.105, .060, .048], STONE_D), box("neck", [-.033, y, 0], [.06, .056, .046], STONE_D, round=.3)])
    socket = cyl("socket", [0, y, 0], .032, .098, STONE_D, round=.25)
    stone = [poll, socket, blade]
    lash = [wrap("collar_low", y-.062, y-.040, .033, .012, THONG), wrap("collar_high", y+.040, y+.060, .033, .012, THONG)]
    for i, a in enumerate((40, -40)):
        lash.append(grp(f"cross{i}", [cyl("o", [0, 0, 0], .040, .10, THONG), box("band", [0, 0, 0], [.14, .014, .14], THONG, mode="intersect", rotate=[0, 0, a])], at=[0, y, 0]))
    grip = [wrap("grip", .075, .200, .022, .0135, LEATHER, tilt=7),
            spl("loop", [[.012, .045, .012, .0085], [.052, .030, .016, .0085], [.058, .002+.0085, .012, .0085], [.030, .012, .008, .0085], [.010, .036, .006, .0085]], THONG)]
    return ("Mass: turned haft with a knob butt; ground stone axe head (flared blade cut from a slab, hollow under-curve, bevelled edge, rounded poll). "
            "Added: crossed rawhide lashing, wound grip, wrist loop. Symmetry: none.",
            T("tomahawk", ["axe", "hatchet", "war axe", "stone axe"], {"Wood": {"material": "lumber"}, "Stone": {"material": "stone"}, "Sinew": {"material": "sinew"}, "Leather": {"material": "leather"}}),
            [L("Wood", [haft, pommel_seam], .45), L("Stone", stone, .6), L("Sinew", lash, .8), L("Leather", grip, .7)])

# ---------------------------------------------------------------- courting flute
def flute_courting():
    r = .034
    body = lathe("body", [0, 0, 0], [[.033, 0], [.037, .006], [.037, .030], [r, .042], [r, .30], [r+.001, .50], [r, .545], [.026, .575], [.019, .600], [.021, .615], [.016, .625]], WOOD)
    bore = cyl("bore", [0, .03, 0], .021, .14, "#2a1a10", mode="sub")
    mouth = cyl("mouth", [0, .63, 0], .007, .08, "#2a1a10", mode="sub")
    rings = [cyl(f"ring{i}", [0, y, 0], .2, .006, WOOD_D, mode="seam", blend=.005) for i, y in enumerate((.052, .066, .545, .558))]
    holes = grp("holes", [cyl("hole", [0, 0, .03], .0105, .03, "#241509", axis="z")], at=[0, .205, 0], repeat=lin(1, 6, 1, 0, .043, 0), mode="sub")
    window = box("window", [0, .505, .030], [.022, .024, .022], "#241509", mode="sub", round=.15)
    flat = box("nest", [0, .46, .056], [.08, .072, .05], WOOD_D, mode="sub")
    # the bird block riding on the nest
    bird = grp("bird", [box("saddle", [0, .457, .032], [.030, .068, .016], WOOD_P, round=.25),
                        ball("breast", [0, .462, .047], [.034, .060, .032], WOOD_P),
                        ball("head", [0, .492, .058], [.028, .030, .030], WOOD_P, blend=.008),
                        rod("beak", [0, .494, .064], [0, .484, .088], .006, WOOD_P),
                        rod("tail", [0, .450, .048], [0, .412, .064], .009, WOOD_P, blend=.008),
                        ball("eye", [.012, .496, .062], .008, "#1d120a", mirror="x")])
    tie = [wrap("band_low", .085, .112, r+.003, .009, LEATHER_D, tilt=3), wrap("band_top", .522, .538, r+.003, .008, LEATHER_D, tilt=3), wrap("tie", .428, .448, r+.0045, .0095, LEATHER_D, tilt=3), ball("knot", [.028, .436, .024], .022, LEATHER_D),
           spl("thong_a", [[.030, .434, .024, .007], [.056, .40, .026, .007], [.052, .33, .020, .007], [.066, .27, .018, .007]], THONG),
           spl("thong_b", [[.028, .432, .024, .007], [.042, .38, .034, .007], [.036, .32, .034, .007], [.046, .30, .032, .007]], THONG)]
    return ("Mass: one turned wooden tube (lathe) with tapered mouthpiece. Cut: foot bore, mouth hole, six finger holes (one repeat), sound window, flat nest, "
            "incised rings. Added: carved bird block tied on with a wound thong, two hanging ends. Symmetry: none.",
            T("flute", ["courting flute", "wooden flute", "pipe", "instrument", "whistle"], {"Wood": {"material": "cedar"}, "Leather": {"material": "leather"}}),
            [L("Wood", [body, bore, mouth, *rings, holes, window, flat, bird], .35), L("Leather", tie, .75)])

def knapped(n, pts, t, c, scars, edge_scars, lens_r):
    """A knapped blade: a convex outline, a lens cross-section, shallow flake scars on both faces and nibbled edges."""
    ys = [p[1] for p in pts]; ym = (max(ys)+min(ys))/2
    lens = [cyl(f"lens{s}", [0, ym, s*(lens_r-t/2)], lens_r, (max(ys)-min(ys))*1.3, c, mode="intersect") for s in (1, -1)]
    k = lens[:]
    for i, (x, y, w, h, a, col) in enumerate(scars):
        d = .5*t*(1-(abs(x)/(max(p[0] for p in pts)*1.5))**2)-.0006
        k.append(ball(f"scar{i}", [x, y, d+.008], [w, h, .020], col, mode="sub", rotate=[0, 0, a]))
        k.append(ball(f"scar_back{i}", [-x*.8, y+h*.3, -d-.008], [w, h, .020], col, mode="sub", rotate=[0, 0, -a]))
    for i, (x, y, d) in enumerate(edge_scars): k.append(ball(f"nib{i}", [x, y, 0], [d, d*1.25, .1], c, mode="sub"))
    return poly(n, pts, t, c, extra=k)

def nibs(pts, i0, i1, step, d):
    """Scallops bitten out of the edges i0..i1 of an outline."""
    out = []
    for i in range(i0, i1):
        p, q = pts[i], pts[(i+1) % len(pts)]; dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy); m = max(1, int(l/step))
        for j in range(m):
            f = (j+.5)/m; out.append((round(p[0]+dx*f+dy/l*d*.34, 4), round(p[1]+dy*f-dx/l*d*.34, 4), d))
    return out

# ---------------------------------------------------------------- spear
def spear_feathered():
    Y = 1.66
    shaft = lathe("shaft", [0, 0, 0], [[.020, 0], [.031, .012], [.031, .5], [.033, 1.2], [.031, Y+.04], [.020, Y+.08]], WOOD)
    def q(x, dy): return (round(x*1.3, 4), round(Y+.025+(dy-.025)*1.22, 4))
    pts = [q(*v) for v in ((-.026, .025), (.026, .025), (.092, .085), (.080, .17), (.048, .27), (0, .36), (-.048, .27), (-.080, .17), (-.092, .085))]
    scars = []
    for i, (dy, x) in enumerate(((.09, .050), (.16, .046), (.23, .034), (.30, .020))):
        scars += [(x*1.1, Y+dy, .17, .060, 32, STONE if i % 2 else STONE_L), (-x*1.1, Y+dy+.035, .17, .060, -32, STONE_D if i % 2 else STONE)]
    head = knapped("head", pts, .056, STONE, scars, nibs(pts, 2, 5, .06, .030)+nibs(pts, 6, 8, .06, .030), .26)
    tang = box("tang", [0, Y+.03, 0], [.048, .09, .030], STONE_D, round=.3)
    lash = [wrap("lashing", Y-.055, Y+.055, .040, .022, THONG, tilt=8),
            rod("cross_a", [-.036, Y+.02, .034], [.036, Y+.085, .030], .012, THONG), rod("cross_b", [.036, Y+.02, .034], [-.036, Y+.085, .030], .012, THONG)]
    grip = [wrap("band_low", 1.085, 1.115, .037, .014, LEATHER_D), cyl("red", [0, 1.18, 0], .039, .13, RED, round=.1), wrap("band_high", 1.245, 1.275, .037, .014, LEATHER_D)]
    cords = [ball("knot", [.028, Y-.03, .022], .034, LEATHER),
             spl("cord_a", [[.028, Y-.03, .022, .008], [.075, Y-.075, .035, .008], [.078, Y-.17, .035, .008]], LEATHER),
             spl("cord_b", [[.028, Y-.03, .022, .008], [.140, Y-.055, .020, .009], [.200, Y-.14, .018, .009]], LEATHER),
             spl("tail", [[-.02, Y-.03, .022, .008], [-.075, Y-.05, .02, .008], [-.085, Y-.12, .02, .008]], LEATHER)]
    beads = [cyl("bead_a", [.078, Y-.155, .035], .016, .035, RED, round=.5), cyl("bead_b", [.198, Y-.13, .018], .016, .035, RED, round=.5, rotate=[0, 0, 24])]
    fl = [feather("feather_a", [.078, Y-.17, .035], .50, .140, .028, tilt=178, quill=SINEW), feather("feather_b", [.200, Y-.14, .018], .46, .132, .028, tilt=-167, turn=8, quill=SINEW)]
    return ("Mass: a long straight shaft; a broad knapped leaf head (outline cut from a slab, lens section, flake scars, scalloped edges, barbed base). "
            "Added: wound lashing, red painted grip with wraps, two cords with beads carrying two notched feathers. Symmetry: none.",
            T("spear", ["lance", "feathered spear", "stone spear", "ceremonial spear"], {"Wood": {"material": "lumber"}, "Flint": {"material": "flint"}, "Sinew": {"material": "sinew"}, "Leather": {"material": "leather"}, "Feather": {"material": "feather"}}),
            [L("Wood", [shaft], .45), L("Flint", [tang, head], .45), L("Sinew", lash, .8), L("Leather", grip+cords+beads, .7), L("Feather", fl, .85)])

# ---------------------------------------------------------------- flint knife
def knife_flint():
    F, FD, FL = "#868a90", "#666a71", "#b0b3b6"
    handle = lathe("handle", [0, 0, 0], [[.014, 0], [.026, .005], [.028, .020], [.022, .040], [.0215, .09], [.024, .14], [.026, .172], [.022, .180]], "#a8713f")
    hole = cyl("thong_hole", [0, .022, 0], .0065, .1, "#3b2614", axis="z", mode="sub")
    bands = []
    for n, y0 in (("a", .046), ("b", .100)):
        bands.append(cyl(f"{n}_ground", [0, y0+.012, 0], .0265, .024, CREAM, round=.1))
        bands += [cyl(f"{n}_edge{j}", [0, y0+y, 0], .0275, .005, BLUE, round=.2) for j, y in enumerate((.0005, .0235))]
        bands.append(grp(f"{n}_beads", [grp("one", [ball("bead", [0, 0, 0], [.010, .011, .010], BLUE)], repeat=rad(10, .0258))], at=[0, y0+.012, 0]))
    sheath = [lathe("collar", [0, 0, 0], [[.028, .128], [.0325, .134], [.034, .176], [.037, .192], [.033, .196]], LEATHER),
              wrap("collar_cord", .132, .142, .033, .0075, LEATHER_D), wrap("collar_cord_top", .181, .190, .036, .0075, LEATHER_D),
              grp("stitches", [box("stitch", [0, 0, .0335], [.012, .0045, .005], THONG, rotate=[0, 0, 30])], at=[0, .161, 0], repeat=lin(1, 4, 1, 0, .009, 0)),
              spl("thong_a", [[.031, .140, .014, .0042], [.050, .118, .014, .0042], [.047, .085, .010, .0042], [.064, .048, .008, .0042]], THONG),
              spl("thong_b", [[.028, .138, .022, .0042], [.040, .110, .028, .0042], [.035, .080, .030, .0042], [.040, .060, .030, .0042]], THONG)]
    pts = [(-.027, .175), (.027, .175), (.044, .215), (.047, .262), (.034, .308), (-.012, .365), (-.030, .325), (-.042, .265), (-.040, .215)]
    scars = []
    for i, y in enumerate((.208, .240, .272, .304, .334)):
        x = (.028, .030, .026, .014, .000)[i]
        scars += [(x, y, .092, .031, 30, (FD, FL)[i % 2]), (x-.048, y+.016, .092, .031, -30, (FL, F)[i % 2])]
    blade = knapped("blade", pts, .026, F, scars, nibs(pts, 2, 9, .024, .011), .11)
    return ("Mass: turned bone-and-wood handle with a lanyard hole; knapped flint blade (cut outline, lens section, flake scars both faces, scalloped edges). "
            "Added: two beaded bands, leather sheath collar with cord wraps and stitches, two thongs. Symmetry: none.",
            T("knife", ["dagger", "flint knife", "stone knife", "blade", "sheath"], {"Wood": {"material": "lumber"}, "Stone": {"material": "stone"}, "Leather": {"material": "leather"}, "Glass": {"material": "clear_glass"}}),
            [L("Wood", [handle, hole], .4), L("Stone", [blade], .35), L("Leather", sheath, .7), L("Glass", bands, .35)])

# ---------------------------------------------------------------- ball-headed club
def club_ball_head():
    W, WD = "#a86238", "#6e3a22"
    T_ = .046
    # the board: tapered splines melted together (haft, gooseneck to the ball, top spur, back point), then sawn flat by a slab
    soft = grp("board", [
        spl("haft", [[.008, .045, 0, .022], [.006, .20, 0, .026], [-.012, .36, 0, .034], [-.016, .46, 0, .050], [.020, .515, 0, .052], [.085, .510, 0, .036]], W),
        spl("spur", [[-.010, .485, 0, .046], [-.008, .560, 0, .030], [-.030, .648, 0, .010]], W, blend=.022),
        spl("point", [[-.020, .470, 0, .038], [-.065, .478, 0, .022], [-.108, .515, 0, .010]], W, blend=.018),
        box("flat", [0, .35, 0], [.6, .8, T_], W, mode="intersect", round=.2)])
    knob = lathe("butt", [0, 0, 0], [[.008, 0], [.028, .010], [.034, .028], [.028, .046], [.020, .056]], WD)
    orb = ball("ball", [.130, .505, 0], .140, "#8c4526")
    collar = cyl("ball_seat", [.072, .505, 0], .038, .030, WD, axis="x", round=.4)
    rivet = grp("rivet", [cyl("seat", [.012, .502, 0], .019, T_+.010, WD, axis="z", round=.3), grp("domes", [ball("dome", [0, 0, .029], [.022, .022, .014], "#c07a48")], at=[.012, .502, 0]),
                          grp("domes_back", [ball("dome", [0, 0, -.029], [.022, .022, .014], "#c07a48")], at=[.012, .502, 0])])
    wood = [knob, soft, collar, orb, rivet]
    grip = [wrap("grip", .062, .215, .0285, .013, THONG, tilt=6), wrap("butt_tie", .048, .062, .024, .007, LEATHER),
            spl("thong_a", [[.018, .055, .016, .0085], [.052, .045, .020, .0085], [.052, .020, .018, .0085], [.064, .0085, .016, .0085]], LEATHER),
            spl("thong_b", [[.014, .052, .020, .0085], [.030, .034, .032, .0085], [.030, .0085, .030, .0085]], LEATHER)]
    return ("Mass: a flat curved wooden board (haft widening into a head with a top spur and back point, hollows cut with cylinders) holding a big ball. "
            "Added: turned butt knob, rivet both sides, wound grip, wrist thongs. Symmetry: front and back.",
            T("club", ["war club", "ball headed club", "mace", "cudgel"], {"Wood": {"material": "lumber"}, "Rawhide": {"material": "rawhide"}}),
            [L("Wood", wood, .3), L("Rawhide", grip, .75)])

# ---------------------------------------------------------------- hide frame drum
def drum_frame():
    HD, SKIN, LACE, W = "#e2cd9c", "#d3b77f", "#a97c48", "#8a5630"
    R0 = .29
    frame = [lathe("shell", [0, 0, 0], [[R0-.02, .004], [R0-.004, .012], [R0-.004, .028], [R0-.014, .040], [R0-.010, .08], [R0-.012, .13], [R0-.02, .165]], W),
             cyl("foot_groove", [0, .040, 0], 1, .006, WOOD_D, mode="seam", blend=.005)]
    head = [lathe("head", [0, 0, 0], [[R0, .098], [R0+.008, .105], [R0+.008, .155], [R0+.003, .172], [R0-.012, .183], [R0-.05, .188], [0, .190]], SKIN)]
    top = .1875
    def stripe(n, x, z, w, l, c, h=.008): return box(n, [x, top, z], [w, h, l], c)
    def cut_tri(n, z0, w, l, c, h=.012):
        a = math.degrees(math.atan2(w/2, l))
        k = [box("b", [0, 0, z0+l/2], [w, h, l], c)]
        for s in (1, -1):
            nx, nz = s*math.cos(math.radians(a)), math.sin(math.radians(a))
            k.append(box(f"cut{s}", [round(s*w/4+nx*.1, 4), 0, round(z0+l/2+nz*.1, 4)], [.2, h*3, .5], c, mode="sub", rotate=[0, round(-s*a, 2), 0]))
        return grp(n, k, at=[0, top, 0])
    arrow = grp("arrow", [stripe("shaft_a", .017, .145, .012, .17, RED), stripe("shaft_b", -.017, .145, .012, .17, RED), stripe("shaft", 0, .145, .009, .17, BROWN),
                          cut_tri("point", .205, .076, .060, "#56646c")])
    paint = [grp("arrows", [grp("turn", [arrow], rotate=[0, a, 0]) for a in (0, 90, 180, 270)])]
    def hoop(n, r, w, c, h): return grp(n, [cyl("o", [0, top, 0], r, h, c), cyl("i", [0, top, 0], r-w, .1, c, mode="sub")])
    paint += [hoop("ring_outer", .086, .015, RED, .008), hoop("ring_mid", .058, .010, BROWN, .009), cyl("centre", [0, top, 0], .030, .010, "#5d6b45"), cyl("dot", [0, top, 0], .012, .012, RED),
              grp("dots", [cyl("d", [0, 0, 0], .006, .009, BROWN)], at=[0, top, 0], repeat=rad(16, .0715))]
    head_edge = [cyl("skirt_hem", [0, .112, 0], 1, .006, "#b69761", mode="seam", blend=.005)]
    n = 10; step = 2*math.pi/n; rr = R0+.014
    def p(a, y, r=rr): return [r*math.sin(a), y, r*math.cos(a)]
    lace = [grp("foot_cord", [cyl("o", [0, .022, 0], R0+.008, .018, LACE, round=.8), cyl("i", [0, .022, 0], R0-.012, .1, LACE, mode="sub")])]
    for i in range(n):
        a = i*step
        up = p(a, .118)
        for s in (-1, 1):
            mid = p(a+s*step*.25, .070, rr-.002); low = p(a+s*step*.5, .024)
            lace.append(spl(f"lace{i}_{s}", [up+[.009], mid+[.009], low+[.009]], LACE, curvature=0))
        lace.append(ball(f"knot{i}", p(a, .116, R0+.012), .030, LACE))
        lace.append(rod(f"toggle{i}", p(a-.045, .132, R0+.010), p(a+.045, .100, R0+.010), .007, LACE))
        lace.append(ball(f"low_knot{i}", p(a+step*.5, .024, R0+.012), .026, LACE))
    return ("Mass: a shallow wooden hoop, a hide head stretched over it with a skirt down the side. Paint: four arrows and central rings in thin relief. "
            "Added: zigzag lacing with knots and toggles down to a foot cord. Symmetry: radial (ten laces, four arrows).",
            T("drum", ["hand drum", "hide drum", "frame drum", "tom", "instrument"], {"Wood": {"material": "cedar", "hollow": True}, "Rawhide": {"material": "rawhide", "finish": ["painted"], "hollow": True}, "Leather": {"material": "leather"}}, mount="ground"),
            [L("Wood", frame, .45), L("Rawhide", head+head_edge+paint, .85), L("Leather", lace, .75)])

# ---------------------------------------------------------------- round 2
def circle_cut(n, p, q, r, c, **k):
    """Cylinder (axis z) through three points: a concave edge."""
    (ax, ay), (bx, by), (cx, cy) = p, q, r
    d = 2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux = ((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
    uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    return cyl(n, R([ux, uy, 0]), round(math.hypot(ax-ux, ay-uy), 4), .2, c, axis="z", mode="sub", **k)

def club_round2():
    W, WD = "#a05c36", "#6e3a22"
    k = .00074
    def v(px, py): return (round((px-197)*k, 4), round((885-py)*k, 4))
    e = .006     # rounding of every edge of the board
    board = poly("board", [v(*p) for p in ((165, 800), (235, 800), (374, 198), (320, 96), (205, 14), (180, 14), (100, 176), (100, 196))], .046, W)
    for x in board["children"][1:]: x["blend"] = e
    def oval(n, px, py, a, b): return S("cylinder", n, [*v(px, py), 0], [2*a*k, .2, 2*b*k], W, axis="z", mode="sub", blend=e)
    board["children"] += [oval("back_of_haft", 18, 520, 150, 405), oval("front_of_haft", 414, 520, 200, 330), box("front_of_grip", [*v(335, 710), 0], [round(200*k, 4), round(300*k, 4), .2], W, mode="sub", blend=e), oval("throat", 336, 392, 120, 200),
                          circle_cut("crest_back", v(178, 16), v(153, 108), v(101, 175), W, blend=e),
                          circle_cut("crest_front", v(206, 15), v(235, 72), v(311, 99), W, blend=e)]
    bx, by = v(351, 139)
    orb = ball("ball", [bx, by, 0], 124*k, "#8c4526")
    seat = cyl("ball_seat", [round(bx-53*k, 4), by, 0], 37*k, 22*k, "#98552f", axis="x", round=.5)
    rivet = grp("rivet", [cyl("seat", [*v(186, 184), 0], .019, .052, WD, axis="z", round=.3),
                          ball("dome", [*v(186, 184), .027], [.024, .024, .014], "#c07a48"), ball("dome_back", [*v(186, 184), -.027], [.024, .024, .014], "#c07a48")])
    knob = lathe("butt", [0, 0, 0], [[.008, .022], [.026, .030], [.033, .050], [.028, .068], [.022, .078]], WD)
    grip = [wrap("grip", .080, .212, .033, .012, THONG, tilt=5), wrap("butt_tie", .066, .080, .029, .008, LEATHER),
            rod("thong_a", [.022, .068, .022], [.062, .030, .024], .0075, LEATHER), rod("thong_a2", [.062, .030, .024], [.090, .018, .024], .0075, LEATHER),
            rod("thong_b", [.012, .064, .028], [.036, .024, .034], .0075, LEATHER), rod("thong_b2", [.036, .024, .034], [.056, .0075, .034], .0075, LEATHER)]
    return ("Mass: one flat board of even thickness (an outline cut from a slab: two short stout corner points, hollow crest edges, a haft sweeping forward into a throat "
            "that cups the ball), every edge slightly rounded. Added: ball on a visible seat collar, rivet, turned butt knob, wound grip, thongs. Symmetry: front and back.",
            T("club", ["war club", "ball headed club", "mace", "cudgel"], {"Wood": {"material": "lumber"}, "Rawhide": {"material": "rawhide"}}),
            [L("Wood", [knob, board, seat, orb, rivet], .3), L("Rawhide", grip, .75)])

def knife_round2():
    F, FL, FD = "#8b9096", "#adb2b7", "#70757c"
    k = .00041
    def v(px, py): return (round((px-1052)*k, 4), round((890-py)*k, 4))
    t = .026
    pts = [v(*p) for p in ((968, 420), (1122, 420), (1119, 228), (1064, -50), (984, 130), (963, 252))]
    def flake(n, x, y, down, ry, h, side, col):
        """A tilted plane: starts at the ridge point (x, y) and cuts ever deeper toward one edge."""
        rz = -down if side[0] > 0 else 180+down
        zf = side[1]; a, b = math.radians(rz), math.radians(ry)
        ex = (math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), -zf*math.sin(b))
        ez = (zf*math.cos(a)*math.sin(b), zf*math.sin(a)*math.sin(b), math.cos(b))
        P = (x, y, zf*(t/2-.0004)); Lx, D = .085 if h < .1 else .06, .04
        at = [P[i]+ex[i]*Lx/2+zf*ez[i]*D/2 for i in range(3)]
        return box(n, R(at), [Lx, h, D], col, mode="sub", rotate=[0, zf*ry, round(rz, 1)])
    cuts = []
    for zf in (1, -1):
        for side, col in ((1, FL), (-1, F)):
            cuts.append(flake(f"bevel{side}_{zf}", .001, .25, 0, 11, .30, (side, zf), col))
    for i in range(4):
        y = v(1052, 330-i*88)[1]
        for zf in (1, -1):
            cuts.append(flake(f"r{zf}_{i}", .002, y, 26, 15, .024, (1, zf), "#a2a7ac"))
            cuts.append(flake(f"l{zf}_{i}", -.002, y+.018, 26, 15, .024, (-1, zf), "#81868d"))
    nib = [ball(f"nib{i}", [x, y, 0], [d, d*1.6, .1], F, mode="sub") for i, (x, y, d) in enumerate(nibs(pts, 1, 6, .026, .008)) if y < v(1052, 30)[1]]
    blade = poly("blade", pts, t, F, extra=cuts+nib)
    handle = lathe("handle", [0, 0, 0], [[.012, 0], [.024, .004], [.027, .016], [.022, .040], [.023, .085], [.025, .140], [.022, .175]], "#a8713f")
    butt = ball("butt_flare", [-.013, .014, 0], [.044, .028, .040], "#a8713f", blend=.008)
    hole = cyl("thong_hole", [0, .022, 0], .0062, .12, "#3b2614", axis="z", mode="sub")
    carve = []
    for i, y in enumerate((.069, .083, .097)):
        carve.append(grp(f"chevron{i}", [box("arm", [.0075, y, .024], [.021, .0042, .011], "#4a2a14", rotate=[0, 0, 36], mirror="x")], mode="sub"))
        carve.append(grp(f"chevron_back{i}", [box("arm", [.0075, y, -.024], [.021, .0042, .011], "#4a2a14", rotate=[0, 0, 36], mirror="x")], mode="sub"))
    bands = []
    for n, y0 in (("a", .042), ("b", .108)):
        r = .0255
        bands.append(cyl(f"{n}_ground", [0, y0+.009, 0], r, .018, CREAM, round=.1))
        bands += [cyl(f"{n}_edge{j}", [0, y0+y, 0], r+.001, .0045, BLUE, round=.2) for j, y in enumerate((.0005, .0175))]
        bands.append(grp(f"{n}_beads", [grp("one", [ball("bead", [0, 0, 0], [.008, .009, .008], BLUE)], repeat=rad(10, r-.0008))], at=[0, y0+.009, 0]))
    collar = [box("collar", [0, .175, 0], [.074, .070, .046], LEATHER, round=.4),
              box("rim_low", [0, .141, 0], [.084, .013, .052], LEATHER_D, round=.5), box("rim_top", [0, .210, 0], [.084, .013, .052], LEATHER_D, round=.5),
              box("side_lacing", [-.038, .1755, 0], [.012, .013, .050], LEATHER_D, round=.4, repeat=lin(1, 3, 1, 0, .018, 0))]
    for i, (x0, x1, y1, z) in enumerate(((-.052, -.056, .052, .012), (-.062, -.070, .074, -.004))):
        y0 = .172-i*.010
        collar += [rod(f"thong{i}_out", [-.038, y0+.012, z], [x0, y0-.012, z], .0036, THONG), rod(f"thong{i}", [x0, y0-.012, z], [x1, y1, z], .0036, THONG)]
    tacks = [grp(f"tacks{i}", [box("tack", [0, y, .026], [.006, .011, .004], BLUE)], repeat=lin(3, 1, 1, .026, 0, 0)) for i, y in enumerate((.141, .210))]
    return ("Mass: turned handle with a flared butt and lanyard hole; a long flint blade with straight tapers to a sharp point, its faces knapped by tilted planes running "
            "from both edges to a central ridge. Cut: carved chevrons on the grip. Added: two beaded bands, leather sheath collar with rims and lacing, two thin thongs hanging straight.",
            T("knife", ["dagger", "flint knife", "stone knife", "blade", "sheath"], {"Wood": {"material": "lumber"}, "Flint": {"material": "flint"}, "Leather": {"material": "leather"}, "Glass": {"material": "clear_glass"}}),
            [L("Wood", [handle, butt, hole, *carve], .4), L("Flint", [blade], .35), L("Leather", collar, .7), L("Glass", bands+tacks, .35)])

ROUND2 = {"club_ball_head": club_round2, "knife_flint": knife_round2}

TYPES = {f.__name__: (c, f) for c, f in [("weapons", bow_wood), ("weapons", quiver_arrows), ("weapons", tomahawk), ("instruments", flute_courting),
                                         ("weapons", spear_feathered), ("weapons", knife_flint), ("weapons", club_ball_head), ("instruments", drum_frame)]}

if __name__ == "__main__":
    for name in sys.argv[1:] or TYPES:
        cat, f = TYPES[name]
        d = ROOT / "native_american/props" / cat / name / "candidates"
        about, tags, layers = ROUND2.get(name, f)()
        (d / ("c02.json" if name in ROUND2 else "c01.json")).write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
        print("wrote", name)
