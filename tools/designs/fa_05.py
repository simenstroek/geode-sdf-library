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

# ---- the boat hull: bow +x. One smooth solid = plan arcs ^ round section ^ rocker ^ raked transom, sheer cut from above ----
PB, PA, X0, FL = .72, 1.78, -.1, 8          # plan arcs: half beam, half length, centre, lean (rakes the stem)
PR = (PA*PA+PB*PB)/(2*PB); CZ = PR-PB
SR = .70                                   # section: a circle of this radius resting on y 0 (rounded bilge)
RK, H = 5.4, .55                           # rocker radius; gunwale height amidships
STERN = -1.45

def shell(g, c, aft=0):
    """The hull solid grown by g (negative: the inside). aft moves the transom forward."""
    one = lambda n, k, **q: cyl(n, [X0, 0, -k*CZ], PR+g, 3, c, rotate=[k*FL, 0, 0], **q)
    return [one("port", 1), one("starboard", -1, mode="intersect"), cyl("bilge", [0, SR, 0], SR+g, 4.4, c, axis="x", mode="intersect", blend=.12),
            cyl("rocker", [0, RK, 0], RK+g, 2, c, axis="z", mode="intersect", blend=.12),
            grp("transom", [box("fwd", [2.2, .5, 0], [4.4, 2.4, 2], c)], at=[STERN+aft, 0, 0], rotate=[0, 0, 9], mode="intersect")]
def sheer(x, rs): return H+rs-math.sqrt(rs*rs-x*x)
def over(rs, d, c, mode="sub"):
    """Circle of the sheer line, lowered d below it: sub removes what is above, intersect keeps it."""
    return cyl("sheer", [0, H+rs, 0], rs+d, 3, c, axis="z", mode=mode)

def hull(rs, inside=True):
    k = shell(0, OAK)+[over(rs, 0, OAK)]
    k += [cyl(f"plank{i}", [0, H+rs, 0], rs+d, 3, OAK_D, axis="z", mode="seam", blend=.024, chamfer=True) for i, d in enumerate((.11, .21, .31, .41))]
    if inside: k.append(grp("inside", shell(-.045, OAK_L, .06), mode="sub"))
    keel = grp("keel", [cyl("under", [0, RK, 0], RK+.045, .075, OAK_D, axis="z"), box("ends", [-.02, .4, 0], [2.9, 1.2, .2], OAK_D, mode="intersect"),
                        cyl("over", [0, RK, 0], RK-.04, 1, OAK_D, axis="z", mode="sub")])
    pts = []
    for y in (None, .3, .45, "top", "cap"):
        if y is None: pts.append([1.32, RK-math.sqrt(RK*RK-1.32**2), 0, .045]); continue
        x = 1.65
        for _ in range(8):
            yy = y if not isinstance(y, str) else sheer(x, rs)+(.11 if y == "cap" else 0)
            x = X0+math.sqrt(PR**2-(CZ-yy*tan(FL))**2)
        pts.append([x, yy, 0, .042])
    rail = grp("gunwale", shell(.028, OAK_D, -.015)[:3]+[shell(0, OAK_D, -.015)[4], over(rs, .045, OAK_D, "intersect"), over(rs, -.022, OAK_D),
                                                          grp("open", shell(-.07, OAK_D, .08), mode="sub")])
    return [grp("shell", k), keel, spline("stem", pts, OAK_D, curvature=.6, spline_behavior="smooth"), rail]

RS = 6.0
def rowboat():
    ribs = grp("ribs", shell(-.038, OAK_D, .05)+[over(RS, -.0, OAK_D), grp("inner", shell(-.085, OAK_D, .0), mode="sub"),
                        grp("slabs", [box("slab", [0, .5, 0], [.06, 1.4, 2], OAK_D)], at=[.1, 0, 0], repeat=lin(nx=5, sx=.5), mode="intersect")])
    boards = grp("floorboards", [grp("strips", [box("board", [0, .2, 0], [1.9, .4, .12], OAK)], repeat=lin(nz=3, sz=.15)),
                                 cyl("lay", [0, RK, 0], RK-.07, 1, OAK, axis="z", mode="intersect"), cyl("top", [0, RK, 0], RK-.105, 2, OAK, axis="z", mode="sub")])
    xs, sy = (-.8, -.05, .72), .35
    seats = grp("thwarts", [box(f"seat{i}", [x, sy, 0], [.2, .045, 1.5], PLANK, round=.15) for i, x in enumerate(xs)]
                + [box(f"knee{i}", [x, sy-.075, z], [.09, .045, .22], OAK_D, rotate=[-42, 0, 0], mirror="z")
                   for i, x in enumerate(xs) for z in [math.sqrt(SR**2-(SR-sy+.07)**2)-.1]]
                + [grp("fit", shell(-.022, PLANK, .02), mode="intersect")])
    oy = sy+.022+.026
    def oar(n, z, x0, x1, way):
        grip, blade = (x0, x1) if way > 0 else (x1, x0)
        return grp(n, [cyl("shaft", [(x0+x1)/2, oy, z], .028, x1-x0-.1, OAK_L, axis="x", round=.5),
                       cyl("grip", [grip+way*.14, oy, z], .037, .28, PLANK, axis="x", round=.6),
                       box("blade", [blade-way*.2, oy-.004, z], [.46, .034, .15], PLANK, round=.45)])
    lx = -.3; lz = math.sqrt(SR**2-(SR-sheer(lx, RS))**2)-.01
    locks = grp("oarlocks", [box("horns", [lx, sheer(lx, RS)+.065, lz], [.1, .11, .032], IRON_L, round=.4),
                             cyl("crook", [lx, sheer(lx, RS)+.125, lz], .03, .1, IRON_L, axis="z", mode="sub")], mirror="z")
    return "Clinker rowboat: one smooth hull of intersected arcs, hollowed, plank seams following the sheer, keel, stem, gunwale, curved ribs, floorboards, three thwarts on knees, two oars lying inside.", [
        wood([grp("boat", hull(RS)+[ribs, boards, seats, oar("oar_port", .2, -1.02, 1.12, 1), oar("oar_starboard", -.2, -1.12, 1.02, -1)], at=[0, .045, 0])]),
        iron([grp("fittings", [locks], at=[0, .045, 0])])]

def rowboat_upturned():
    rs, roll = 18, 6
    under = [(x, sheer(x, rs), z) for x in (-1.2, -.8, -.4, 0, .4, .8, 1.2) for z in (-(math.sqrt(PR**2-(x-X0)**2)-CZ),) if abs(z) > 0]
    top = max(y*cos(roll)-z*sin(roll) for x, y, z in ((x, y, max(z, -SR)) for x, y, z in under))+.02
    boat = grp("boat", hull(rs, inside=False), at=[0, top, 0], rotate=[180+roll, 0, 0])
    loops = []
    for i, x in enumerate((-.55, .5)):
        half = math.sqrt(PR**2-(x-X0)**2)-CZ+sheer(x, rs)*tan(FL); half = min(half, math.sqrt(SR**2-(SR-H)**2))+.028
        y, z = H, -half                                        # boat frame: this side ends up at +z
        a = math.radians(180+roll); wy, wz = top+y*math.cos(a)-z*math.sin(a), y*math.sin(a)+z*math.cos(a)
        loops.append(grp(f"loop{i}", [cyl("o", [0, 0, 0], .11, .035, ROPE, axis="z", round=.8), cyl("i", [0, 0, 0], .075, .1, ROPE, axis="z", mode="sub")], at=[x, .11, wz+.018]))
    return "The rowboat hull turned over, rolled a little onto one gunwale: plank seams, keel and stem, two rope loops.", [wood([boat]), L("Rope", loops, .9)]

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
