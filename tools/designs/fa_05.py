"""Fantasy batch FA05: boats, carts, wagon, broken wheel. python tools/designs/fa_05.py [type ...] writes the next free candidate."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from fantasy_kit import *

sin, cos, tan = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a)), lambda a: math.tan(math.radians(a))
def wood(shapes): return L("Wood", shapes, .8)
def iron(shapes): return L("Iron", shapes, .5, .8)
def beam(n, a, b, w, h, c, **k):
    """Sawn beam from a to b (in the y-z plane, x constant)."""
    dy, dz = b[1]-a[1], b[2]-a[2]
    return box(n, [a[0], (a[1]+b[1])/2, (a[2]+b[2])/2], [w, h, math.hypot(dy, dz)], c, rotate=[-math.degrees(math.atan2(dy, dz)), 0, 0], **k)
def spline(n, pts, c, **k): return {"name": n, "color": c, "blend": 0, "points": [list(p) for p in pts], **k}

# ---- the boat hull: bow +x, transom -x. Plan = two big leaning arcs, strakes = concentric rings in side view ----
A, B, X0, FL = 1.4, .45, -.15, 20          # half length and half beam of the plan arcs at y 0, their centre, flare
PR = (A*A+B*B)/(2*B); CZ = PR-B; YC = 6.6    # arc radius, its centre offset, radius of the rocker / sheer
STERN, H = -1.5, .55
BANDS = [(0, .11, -.15), (.11, .22, -.07), (.22, .33, -.025), (.33, .44, .012), (.44, .55, .045)]

def lens(g, c): 
    one = lambda n, s, **k: cyl(n, [X0, 0, -s*CZ], PR+g, 4, c, rotate=[s*FL, 0, 0], **k)
    return [one("side_a", 1), one("side_b", -1, mode="intersect"), box("bounds", [.15, .4, 0], [3.7, 1.8, 1.8], c, mode="intersect")]
def band(lo, hi, c):
    """Clip everything before to the curved layer lo..hi (heights at mid length)."""
    out = [cyl("under", [0, YC, 0], YC-lo, 4, c, axis="z", mode="intersect")]
    if hi is not None: out.append(cyl("over", [0, YC, 0], YC-hi, 5, c, axis="z", mode="sub"))
    return out
def aft(off, c): return grp("transom", [box("fwd", [3+off, 0, 0], [6, 5, 4], c)], at=[STERN, 0, 0], rotate=[0, 0, 8], mode="intersect")
def half(x, y, g): return math.sqrt((PR+g)**2-(x-X0)**2)-CZ+y*tan(FL)
def sheer(x): return YC-math.sqrt((YC-H)**2-x*x)
def bowx(y, g): return X0+math.sqrt((PR+g)**2-(CZ-y*tan(FL))**2)
def floor(x): return YC-math.sqrt((YC-.09)**2-x*x)

def hull(flat=None):
    """Strakes, keel, stem and gunwale. flat: cut the gunwale level at that height (the upturned boat lies on it)."""
    strakes = [grp(f"strake{i}", lens(g, c)+band(lo-.004, hi, c)+[aft(0, c)]) for i, ((lo, hi, g), c) in enumerate(zip(BANDS, [OAK_D, OAK, OAK_L, OAK, OAK_L]))]
    if flat: strakes[-1] = grp("strake4", lens(.045, OAK_L)+band(.44, None, OAK_L)+[aft(0, OAK_L)])
    keel = grp("keel", [box("web", [-.05, .4, 0], [3.0, 1.1, .08], OAK_D)]+band(-.04, .08, OAK_D)+[aft(-.03, OAK_D)])
    pts = []
    for y in (.0, .12, .27, .42, H+.02, H+.13):          # stem post up the meeting line of the two sides
        x = bowx(y, .02)
        for _ in range(3): x = bowx(min(y+sheer(x)-H, .9), .02)
        pts.append([x, y+sheer(x)-H, 0, .045])
    pts[0] = [1.15, .1, 0, .045]
    return [grp("strakes", strakes), keel, spline("stem", pts, OAK_D, curvature=.6, spline_behavior="smooth")]

def rail(flat=None):
    clip = [box("level", [0, flat-.03, 0], [5, .07, 3], OAK_D, mode="intersect")] if flat else band(H-.045, H+.025, OAK_D)
    return grp("gunwale", lens(.085, OAK_D)+clip+[aft(-.02, OAK_D), grp("inside", lens(-.075, OAK_D)+[aft(.09, OAK_D)], mode="sub")])

def core(n, shrink, c, **k):
    """The hull's inside, stepping with the strakes: each layer is its strake's outline pulled in by shrink."""
    return grp(n, [grp(f"layer{i}", lens(g-shrink, c)+band(max(lo-.012, .09), None if hi == H else hi, c)) for i, (lo, hi, g) in enumerate(BANDS)]
               + [aft(.04+shrink/2, c)], **k)

def rowboat():
    hollow = core("hollow", .055, OAK, mode="sub")
    ribs = grp("ribs", [core("outer", .045, OAK_D), core("inner", .095, OAK_D, mode="sub"), box("below_rail", [0, 0, 0], [5, 2*(H+.2), 3], OAK_D, mode="intersect"),
        band(H-.02, None, OAK_D)[0] | {"name": "not_above", "mode": "sub"},
        grp("slabs", [box("slab", [0, .5, 0], [.07, 1.4, 2], OAK_D)], at=[.04, 0, 0], repeat=lin(nx=7, sx=.42), mode="intersect")])
    seats = []
    for i, (x, w, y) in enumerate(((-1.24, .34, .36), (-.55, .2, .37), (.3, .2, .37), (1.1, .18, .42))):
        seats.append(grp(f"seat{i}", [box("plank", [x, y, 0], [w, .055, 1.5], PLANK, round=.15)]+[grp("fit", lens(-.01, OAK_L), mode="intersect")]))
    keel_fl = box("floorboard", [-.1, .1, 0], [1.6, .025, .3], OAK_L, round=.2)
    stern_knee = box("transom_cap", [STERN-.075, sheer(1.5)-.005, 0], [.1, .05, 2*half(STERN, sheer(1.5), .07)], OAK_D, round=.2)
    def oar(n, grip, tip, roll):
        d = [b-a for a, b in zip(grip, tip)]; l = math.sqrt(sum(v*v for v in d)); u = [v/l for v in d]
        at = lambda t: [a+v*t for a, v in zip(grip, u)]
        return grp(n, [cyl("shaft", [0, 0, 0], 0, 0, OAK_L) | {"from": at(0), "to": at(l-.42), "radius": .028, "at": None},
                       cyl("handle", [0, 0, 0], 0, 0, PLANK) | {"from": at(0), "to": at(.3), "radius": .036, "at": None},
                       spline("blade_neck", [at(l-.6)+[.028], at(l-.38)+[.035]], OAK_L),
                       box("blade", at(l-.23), [.5, .032, .17], PLANK, round=.4, rotate=[roll, -math.degrees(math.atan2(u[2], u[0])), math.degrees(math.asin(u[1]))])])
    def clean(g):
        for s in g["children"]:
            if s.get("at", 0) is None: del s["at"], s["size"]
        return g
    # oar 1: grip over the middle seat, rests on the near gunwale, blade on the ground
    zg = half(.62, sheer(.62), .05); p = [.62, sheer(.62)+.05, zg]; t = [1.12, .04, zg+.72]
    g1 = [a-(b-a)*.95 for a, b in zip(p, t)]
    # oar 2: grip on the aft seat, over the far gunwale, blade out past the side
    g2 = [-.62, .425, -.02]; p2 = [.05, sheer(.05)+.048, -half(.05, sheer(.05), .04)]
    t2 = [a+(b-a)*2.3 for a, b in zip(g2, p2)]
    body = hull()+[hollow, ribs, rail(), keel_fl, stern_knee]+seats
    oars = [clean(oar("oar_near", g1, t, 0)), clean(oar("oar_far", g2, t2, 0))]
    pins = grp("tholes", [cyl("pin", [-.3, sheer(.3)+.06, half(-.3, sheer(.3), .0)], .018, .1, OAK_D, round=.5)], mirror="z")
    return "Clinker rowboat: two leaning big arcs for the plan, five concentric strakes each proud of the one below, hollowed, ribs, four seats, gunwale, stem and keel, two oars.", [
        wood([grp("boat", body+[pins]+oars, at=[0, .04, 0])])]

def rowboat_upturned():
    top = .52
    boat = grp("boat", hull(top)+[rail(top)], at=[0, top, 0], rotate=[180, 0, 0])
    boat["children"][0]["children"]  # strakes
    # level cut at the gunwale, in the boat's own frame
    boat["children"] = [grp("body", boat["children"][:3]+[box("ground", [0, top-1, 0], [6, 2, 4], OAK_D, mode="intersect")]), boat["children"][3]]
    rings, straps = [], []
    for i, x in enumerate((-.85, -.15, .55)):
        z = half(x, top, .085)
        straps.append(box(f"eye{i}", [x, .13, z], [.07, .09, .09], IRON, round=.2))
        rings.append(grp(f"ring{i}", [cyl("o", [0, 0, 0], .09, .035, IRON_L, axis="z", round=.8), cyl("i", [0, 0, 0], .056, .1, IRON_L, axis="z", mode="sub")], at=[x, .09, z+.06]))
    return "The rowboat hull turned over, lying on its level gunwale: clinker strakes, keel and stem, three iron mooring rings.", [wood([boat]), iron(straps+rings)]

def cart_two_wheel():
    R, X, tilt = .55, .76, 5
    body = [box("axle", [0, 0, 0], [1.66, .11, .11], OAK_D),
            grp("bed_rails", [box("rail", [.44, .1, .05], [.1, .1, 1.62], OAK)], mirror="x"),
            box("floor", [0, .17, .02], [1.06, .05, 1.56], PLANK),
            grp("floor_gaps", [box("j", [0, .2, 0], [.012, .04, 1.6], OAK_D)], at=[0, 0, .02], repeat=lin(nx=5, sx=.19), mode="sub")]
    body = [grp("bed", body)]
    side = [box(f"plank{i}", [0, .09+i*.15, 0], [.045, .138, 1.6-.0*i], c, round=.08) for i, c in enumerate((OAK, OAK_L, OAK))]
    side += [grp("posts", [box("post", [.045, .25, 0], [.07, .56, .075], OAK_D), ball("knob", [.045, .555, 0], [.085, .085, .085], OAK_D)], repeat=lin(nz=3, sz=.72))]
    body.append(grp("sides", [grp("side", side, at=[.54, .15, .02], rotate=[0, 0, -9])], mirror="x"))
    for n, z, lean in (("front", .76, 8), ("tail", -.74, -8)):
        body.append(grp(n, [box(f"plank{i}", [0, .09+i*.14, 0], [1.14+i*.045, .128, .045], c, round=.08) for i, c in enumerate((OAK_L, OAK, OAK_L))]
                         + [grp("cleat", [box("c", [.4, .2, .03 if lean > 0 else -.03], [.06, .42, .04], OAK_D)], mirror="x")], at=[0, .15, z], rotate=[lean, 0, 0]))
    frame = grp("body", body, at=[0, R, 0], rotate=[tilt, 0, 0])
    y0 = R+.1*cos(tilt)-.6*sin(tilt); z0 = .1*sin(tilt)+.6*cos(tilt)
    shafts = grp("shafts", [beam("shaft", [.44, y0, z0], [.44, .045, 2.02], .085, .085, OAK_L),
                            beam("grip", [.44, .125, 1.86], [.44, .045, 2.02], .105, .105, OAK_D, round=.5)], mirror="x")
    w, ir = wheel("wheel", [X, R, 0], R, w=.09, spokes=12)
    bands = grp("corner_irons", [box("strap", [.565, .3, .75], [.07, .06, .09], IRON_L)], mirror="x")
    return "Farm cart: flared plank box with posts on an axle and two spoked wheels, shafts running down to rest on the ground.", [
        wood([frame, shafts, grp("wheels", [w], mirror="x")]), iron([grp("wheel_irons", [ir], mirror="x"), grp("body_irons", [bands], at=[0, R, 0], rotate=[tilt, 0, 0])])]

def barrow_market():
    R, XA, Z = .38, .42, .53
    lid = lambda c: grp("slope", [box("above", [0, .5, 0], [3, 1, 2], c)], at=[0, .27, 0], rotate=[14, 0, 0], mode="sub")
    bay = grp("bays", [grp("bay", [box("hole", [0, .5, 0], [.44, 1, .76], PLANK)], at=[0, .1, 0], rotate=[9, 0, 0])], repeat=lin(nx=3, sx=.49), mode="sub")
    tray = grp("tray", [box("block", [0, .2, 0], [1.54, .4, .86], OAK_L), lid(OAK_D), bay,
                        grp("plank_line", [box("o", [0, .1, 0], [1.6, .014, .92], OAK_D)], mode="seam", blend=.012)], at=[0, .6, 0])
    lip = box("floor_slab", [0, .59, 0], [1.6, .05, .92], OAK)
    frame = [grp("rails", [box("rail", [0, .53, .4], [1.6, .09, .08], OAK), spline("handle", [[-.75, .53, .4, .04], [-.95, .55, .42, .033], [-1.14, .58, .44, .036]], OAK_L)], mirror="z"),
             grp("cross", [box("bar", [0, .52, 0], [.08, .07, .86], OAK_D)], at=[-.05, 0, 0], repeat=lin(nx=3, sx=.6)),
             box("axle", [XA, R, 0], [.09, .09, 1.14], OAK_D),
             grp("hangers", [box("h", [XA, .46, .4], [.12, .18, .08], OAK_D)], mirror="z"),
             grp("legs", [box("leg", [-.55, .27, .36], [.085, .54, .085], OAK), box("brace", [-.4, .36, .36], [.055, .42, .055], OAK_D, rotate=[0, 0, -45]),
                          box("brace2", [-.68, .41, .36], [.05, .3, .05], OAK_D, rotate=[0, 0, 42])], mirror="z"),
             box("stretcher", [-.55, .2, 0], [.055, .055, .72], OAK_D)]
    w, ir = wheel("wheel", [XA, R, Z], R, w=.08, spokes=10, axis_x=False)
    straps = grp("straps", [grp("s", [box("strap", [0, .69, .432], [.055, .2, .016], IRON), studs("nails", [0, .63, .443], 3, .065, r=.012, along="y")], repeat=lin(nx=2, sx=1.44)),
                            grp("m", [box("strap", [0, .67, .432], [.04, .16, .016], IRON)], repeat=lin(nx=2, sx=.49))], mirror="z")
    return "Market barrow: one tray block sloped on top and cut into three tilted bays, rails running into handles, braced legs, two spoked wheels.", [
        wood([tray, lip]+frame+[grp("wheels", [w], mirror="z")]), iron([grp("wheel_irons", [ir], mirror="z"), straps])]

def wagon_covered():
    XW, ZR, ZF, RR, RF = .78, -.72, .82, .56, .42
    bed = [box("floor", [0, .82, .02], [1.24, .09, 2.5], PLANK),
           grp("sides", [box("wall", [.62, 1.07, -.15], [.06, .46, 2.16], OAK), box("top_rail", [.63, 1.3, -.15], [.1, .06, 2.22], OAK_D),
                         grp("stakes", [box("stake", [.665, 1.04, 0], [.06, .56, .08], OAK_D)], at=[0, 0, -.15], repeat=lin(nz=5, sz=.52)),
                         grp("plank_lines", [box("o", [.62, 1.07, -.15], [.3, .014, 2.4], OAK_D)], mode="seam", blend=.012)], mirror="x"),
           box("tail_board", [0, 1.07, -1.21], [1.3, .46, .07], OAK_L, round=.06), box("front_board", [0, 1.05, .9], [1.3, .42, .06], OAK_L, round=.06)]
    bench = [box("seat", [0, 1.17, 1.06], [1.34, .06, .28], OAK_L, round=.15), grp("seat_legs", [box("l", [.56, .99, 1.06], [.07, .34, .2], OAK_D)], mirror="x"),
             box("footboard", [0, .82, 1.37], [1.36, .05, .3], PLANK, round=.1), grp("foot_irons", [box("b", [.5, .81, 1.24], [.09, .08, .5], OAK_D)], mirror="x")]
    gear = [box("axle_r", [0, RR, ZR], [1.7, .11, .11], OAK_D), box("axle_f", [0, RF, ZF], [1.7, .1, .1], OAK_D),
            box("bolster_r", [0, .69, ZR], [1.1, .2, .17], OAK_D), box("bolster_f", [0, .62, ZF], [.9, .34, .16], OAK_D),
            box("perch", [0, .55, .05], [.12, .09, 1.6], OAK_D, rotate=[5, 0, 0]), box("perch_post", [0, .55, ZR], [.14, .14, .14], OAK_D),
            grp("shafts", [beam("shaft", [.34, RF, ZF], [.34, .045, 2.35], .08, .08, OAK_L), beam("grip", [.34, .11, 2.18], [.34, .045, 2.35], .1, .1, OAK_D, round=.5)], mirror="x"),
            beam("swingle", [0, .28, 1.65], [0, .28, 1.73], .76, .06, OAK_D)]
    wr, ir = wheel("wheel_r", [XW, RR, ZR], RR, w=.09, spokes=12)
    wf, jf = wheel("wheel_f", [XW, RF, ZF], RF, w=.09, spokes=10)
    # cover: an arch shell, swollen over four hoops so the cloth sags between them
    CY, z0, z1 = 1.68, -1.27, .72; zc, ln = (z0+z1)/2, z1-z0; step = (ln-.1)/3
    def arch(n, r, z, l, c, **k): return grp(n, [cyl("crown", [0, CY, z], r, l, c, axis="z"), box("walls", [0, (1.27+CY)/2, z], [2*r, CY-1.27, l], c)], **k)
    swell = grp("swell", [arch("rib", .73, 0, .07, CANVAS)], at=[0, 0, zc], repeat=lin(nz=4, sz=step), blend=.11)
    wrinkle = grp("folds", [cyl("fold", [.71, 1.72, 0], .028, .5, CANVAS, rotate=[0, 0, 8], round=1)], at=[0, 0, zc], repeat=lin(nz=3, sz=step), blend=.05)
    cover = grp("cover", [arch("sheet", .69, zc, ln, CANVAS), swell, grp("fold_pair", [wrinkle], mirror="x"),
                          arch("inside", .645, zc, ln+.6, "#8d8064", mode="sub"),
                          grp("scallops", [cyl("s", [0, 1.27, 0], .09, 2, CANVAS, axis="x")], at=[0, 0, zc], repeat=lin(nz=7, sz=ln/7), mode="sub")])
    back = grp("gathered_back", [arch("flap", .68, z0+.03, .045, CANVAS), cyl("mouth", [0, 1.72, z0], .19, .4, "#8d8064", axis="z", mode="sub"),
                                 cyl("pucker", [0, 1.72, z0+.01], .22, .07, CANVAS, axis="z", round=1, blend=.02), cyl("mouth2", [0, 1.72, z0], .15, .4, "#8d8064", axis="z", mode="sub"),
                                 grp("creases", [box("c", [0, 0, 0], [.02, .26, .05], "#a8987a", round=.5)], at=[0, 1.72, z0], repeat=rad(11, .34, "z"), mode="sub", blend=.015)])
    hem = grp("front_hem", [arch("o", .735, z1-.02, .08, CANVAS), arch("i", .655, z1-.02, .3, CANVAS, mode="sub"), box("cut", [0, 1.0, z1], [2, .66, .4], CANVAS, mode="sub")])
    hoop = grp("hoop", [arch("o", .655, z1-.09, .05, OAK_L), arch("i", .605, z1-.09, .3, OAK_L, mode="sub"), box("cut", [0, .8, z1], [2, .8, .5], OAK_L, mode="sub")])
    ties = grp("ties", [cyl("tie", [.7, 1.24, 0], .014, .14, ROPE, round=1)], at=[0, 0, zc], repeat=lin(nz=4, sz=step), mirror="x")
    return "Covered wagon: plank box with stakes on bolsters, two big and two small spoked wheels, driver's bench and footboard, shafts, canvas sagging between four hoops, open front, gathered back.", [
        wood(bed+bench+gear+[hoop, grp("wheels", [wr, wf], mirror="x")]), iron([grp("wheel_irons", [ir, jf], mirror="x")]),
        L("Cloth", [cover, back, hem, ties], .95)]

def wheel_broken():
    R, w = .6, .1
    wd, ir = wheel("wheel", [0, R, 0], R, w=w, spokes=12, axis_x=False)
    def gap(c, a0, a1, rin):
        """Wedge of the angles a0..a1 (degrees from +x) outside radius rin, cut away."""
        hp = lambda n, a: grp(n, [box("h", [0, 1, 0], [4, 2, 1], c)], rotate=[0, 0, a])
        return grp("gap", [hp("from", a0), grp("to", [hp("h", a1-180)], mode="intersect"), cyl("keep", [0, 0, 0], rin, 2, c, axis="z", mode="sub")], at=[0, R, 0], mode="sub")
    bore = lambda c: cyl("bore", [0, R, 0], .055, 1, c, axis="z", mode="sub")
    splinter = grp("splinters", [box("n", [R*.88*cos(a), R+R*.88*sin(a), 0], [.13, .035, .3], OAK_D, rotate=[0, 0, a+s]) for a, s in ((28, 25), (80, -20))], mode="sub")
    wg = grp("wood", [wd, gap(OAK_D, 28, 80, .3), splinter, bore("#2a1d14")])
    ig = grp("iron", [ir, gap(IRON, 24, 75, .3), bore("#1d1e20")])
    lean = lambda g: grp("lean_"+g["name"], [g], rotate=[-9, 0, 0])
    pieces = [grp("spoke_piece", [box("s", [0, 0, 0], [.46, .055, .065], OAK_L, round=.25), box("tenon", [.25, 0, 0], [.08, .035, .04], OAK_D), box("snap", [-.25, .02, 0], [.08, .05, .1], OAK_D, mode="sub", rotate=[0, 30, 35])], at=[.3, .028, .15], rotate=[0, -28, 0]),
              grp("felloe_piece", [box("f", [0, 0, 0], [.3, .07, .09], OAK, round=.1), box("shoe", [0, -.02, 0], [.28, .03, .1], OAK_D)], at=[.55, .036, .29], rotate=[0, 35, 0])]
    return "Broken cart wheel leaning a little: twelve spokes, a wedge of rim and tyre broken out with its spoke, the pieces lying by its foot.", [
        wood([lean(wg)]+pieces), iron([lean(ig)])]

if __name__ == "__main__":
    for t in sys.argv[1:] or ["rowboat", "rowboat_upturned", "cart_two_wheel", "barrow_market", "wagon_covered", "wheel_broken"]:
        about, layers = globals()[t]()
        d = ROOT / "fantasy/props/transport" / t / "candidates"
        n = next(i for i in range(1, 99) if not (d / f"c{i:02d}.json").exists())
        json.dump({"about": about, "layers": layers}, open(d / f"c{n:02d}.json", "w"), indent=1)
        print(t, f"c{n:02d}")
