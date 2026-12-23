"""NO02: Norse containers, tankard, horn, clay pot, cauldron on a tripod.
Usage: python tools/designs/no02.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

WOOD, WOOD_L, WOOD_D, GROOVE = "#85573a", "#a8764b", "#5c3a26", "#3e281b"
IRON, IRON_L, IRON_D = "#5b6066", "#868c93", "#3f4348"
BRASS, BRASS_L, BRASS_D = "#a98a42", "#c7a85a", "#6e5a2c"
TYPES = {}
def design(path):
    def f(fn): TYPES[path.split("/")[-1]] = (path, fn); return fn
    return f
OAK, OAK_L, OAK_D = "#976a44", "#b58558", "#6a4730"
def tags(is_, mount, layers, **k): return {"schema": 1, "is": is_, "mount": mount, "setting": k.pop("setting", ["home"]), "layers": layers, **k}
def mat(m, **k): return {"material": m, **k}
def M(n, shapes, rough=.45, metal=.8): return L(n, shapes, rough, metal)
def tube(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": [round(v, 4) for v in a], "to": [round(v, 4) for v in b], "radius": r, "color": c, "blend": 0, "round": k.pop("round", .3), **k}
def torus(n, at, R, r, c, axis="y", **k): return {"name": n, "preset": "torus", "at": [round(v, 4) for v in at], "major": R, "minor": r, "axis": axis, "color": c, "blend": 0, **k}
def spline(n, pts, c, **k): return {"name": n, "points": [[round(v, 4) for v in p] for p in pts], "color": c, "blend": 0, "curvature": 1, **k}


# ---------------------------------------------------------------- domed chest
@design("containers/chest_domed")
def chest_domed():
    W, D, Y, y0 = .88, .52, .36, .025
    R = .285; yc = Y - math.sqrt(R*R-(D/2)**2)                      # lid: a segment of a cylinder along x
    XS = [.19, W/2-.018]                                            # strap centres (mirrored)
    top = yc+R
    def above(c): return box("above_seam", [0, Y+.5, 0], [2, 1, 2], c, mode="intersect")
    wood = [box("body", [0, (y0+Y)/2, 0], [W, Y-y0, D], WOOD, round=.04),
            box("planks", [0, .133, D/2], [W+.1, .009, .022], GROOVE, mode="sub", mirror="z"),
            box("planks2", [0, .247, D/2], [W+.1, .009, .022], GROOVE, mode="sub", mirror="z"),
            grp("end_planks", [box("g", [W/2, 0, 0], [.022, .009, D+.1], GROOVE)], at=[0, .19, 0], repeat=lin(1, 2, 1, 0, .114, 0), mirror="x", mode="sub")]
    lidw = [cyl("dome", [0, yc, 0], R, W, WOOD_L, axis="x"), box("above", [0, Y-.004+.5, 0], [2, 1, 2], WOOD_L, mode="intersect")]
    for i, a in enumerate((-48, -29, -10, 10, 29, 48)):
        lidw.append(grp(f"board_gap{i}", [box("g", [0, R, 0], [W+.1, .026, .01], GROOVE)], at=[0, yc, 0], rotate=[a, 0, 0], mode="sub"))
    lidw.append(grp("lid_end_boards", [box("g", [W/2, 0, 0], [.02, .009, D], GROOVE)], at=[0, Y+.085, 0], mirror="x", mode="sub"))
    metal, lidm = [], []
    for i, x in enumerate(XS):
        w = .056 if i == 0 else .06
        strap = box(f"strap{i}", [x, (y0+Y)/2-.004, 0], [w, Y-y0-.006, D+.022], IRON, round=.04, mirror="x")
        if i == 1:
            strap = grp("end_strap", [box("s", [x, (y0+Y)/2-.004, 0], [w, Y-y0-.006, D+.022], IRON, round=.04),
                                      box("open", [x, (y0+Y)/2, 0], [w+.1, Y, D-.09], IRON, mode="sub")], mirror="x")
        metal += [strap,
                  grp(f"rivets{i}", [ball("r", [0, 0, D/2+.011], .024, IRON_L, mirror="z")], at=[x, .19, 0], repeat=lin(1, 3, 1, 0, .115, 0), mirror="x")]
        band = grp(f"arch{i}", [cyl("o", [0, yc, 0], R+.013, w, IRON, axis="x", round=.06), cyl("i", [0, yc, 0], R-.04, w+.1, IRON, axis="x", mode="sub"), above(IRON)], at=[x, 0, 0])
        lidm.append(grp(f"band{i}", [band], mirror="x"))
        for j, a in enumerate((-46, -16, 16, 46)):
            lidm.append(grp(f"nail{i}_{j}", [grp("t", [ball("r", [x, R+.013, 0], .024, IRON_L)], at=[0, yc, 0], rotate=[a, 0, 0])], mirror="x"))
    metal += [grp("corner", [box("plate", [W/2-.04, y0+.05, D/2-.03], [.105, .10, .085], IRON_D, round=.08),
                             box("clip", [W/2-.115, y0+.125, D/2], [.11, .11, .3], IRON_D, mode="sub", rotate=[0, 0, 45])], mirror="xz"),
              grp("feet", [box("foot", [W/2-.045, .018, D/2-.035], [.10, .036, .085], IRON_D, round=.2)], mirror="xz"),
              grp("lock", [box("plate", [0, Y-.095, D/2+.008], [.085, .10, .024], IRON_D, round=.15),
                           box("point", [0, Y-.145, D/2+.008], [.06, .06, .022], IRON_D, rotate=[0, 0, 45]),
                           cyl("hole", [0, Y-.11, D/2+.03], .012, .05, "#17181a", axis="z", mode="sub"), box("slot", [0, Y-.13, D/2+.03], [.011, .036, .05], "#17181a", mode="sub")]),
              grp("handle", [box("boss", [W/2+.012, Y-.11, .085], [.03, .06, .05], IRON_D, round=.3, mirror="z"),
                             tube("drop", [W/2+.035, Y-.11, .085], [W/2+.035, Y-.185, .072], .016, IRON_L, mirror="z"),
                             tube("grip", [W/2+.035, Y-.185, .075], [W/2+.035, Y-.185, -.075], .017, IRON_L)], mirror="x")]
    lidm += [box("hasp", [0, Y+.01, D/2+.018], [.062, .13, .022], IRON_L, round=.1),
             box("hasp_tip", [0, Y-.052, D/2+.018], [.044, .044, .022], IRON_L, rotate=[0, 0, 45]),
             box("hasp_knuckle", [0, Y+.075, D/2+.005], [.09, .028, .045], IRON_D, round=.4),
             ball("staple", [0, Y-.035, D/2+.03], .026, IRON_D),
             grp("hinge", [cyl("knuckle", [XS[0], Y+.004, -D/2-.012], .019, .09, IRON_D, axis="x", round=.2)], mirror="x")]
    t = tags("chest", "ground", {"Wood": mat("oak", hollow=True), "Metal": mat("wrought_iron"), "Wood_lid": mat("oak", hollow=True), "Metal_lid": mat("wrought_iron")},
             aka=["treasure chest", "trunk", "coffer", "storage box"],
             parts={"lid": {"layers": ["Wood_lid", "Metal_lid"], "joint": "hinge", "pivot": [0, Y, -D/2-.012], "axis": [1, 0, 0]}})
    return ("Mass: plank box and a lid that is a shallow cylinder segment. Cut: board gaps round the box and along the dome. Mirror: four iron straps that run over the lid, corner plates, drop handles on the ends. "
            "Added: nail heads, hasp over a pointed lock plate, two hinge knuckles.", t, [L("Wood", wood, .75), M("Metal", metal), L("Wood_lid", lidw, .75), M("Metal_lid", lidm)])


# ---------------------------------------------------------------- interlace chest
def bar(n, a, b, w, d, c):
    dx, dy = b[0]-a[0], b[1]-a[1]
    return box(n, [(a[0]+b[0])/2, (a[1]+b[1])/2, 0], [math.hypot(dx, dy)+w*.25, w, d], c, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 2)], round=.12)
def plait(name, n, p, w, d, c):
    """A four-strand plait in the xy plane, centred, n periods long (period 2p, height about 3.7p). Every ribbon stops short where it dives under."""
    g = w*.95; x0 = -n*p
    def seg(m, a, b, under_a=False, under_b=False):
        l = math.dist(a, b); u = ((b[0]-a[0])/l, (b[1]-a[1])/l)
        if under_a: a = (a[0]+u[0]*g, a[1]+u[1]*g)
        if under_b: b = (b[0]-u[0]*g, b[1]-u[1]*g)
        return bar(m, a, b, w, d, c)
    P = lambda i, j: (i*p, j*p)
    # crossings at i+j even; "/" passes over where j is even, "\" where j is odd
    cell = [seg("up_a", P(0, 0), P(1, 1), under_b=True), seg("down_a", P(0, 0), P(1, -1), under_a=True),
            seg("down_b", P(1, 1), P(2, 0), under_b=True), seg("up_b", P(1, -1), P(2, 0), under_a=True)]
    r = .7071*p
    for s in (1, -1):
        under_start = s > 0; under_end = s < 0
        cell += [seg(f"rise{s}", P(1, s), P(1.5, 1.5*s), under_a=under_start), seg(f"fall{s}", P(2.5, 1.5*s), P(3, s), under_b=under_end),
                 grp(f"turn{s}", [cyl("o", [2*p, s*p, 0], r+w/2, d, c, axis="z"), cyl("i", [2*p, s*p, 0], r-w/2, d+.1, c, axis="z", mode="sub"),
                                  box("half", [2*p, s*(1.5*p+p), 0], [3*p, 2*p, d+.1], c, mode="intersect")])]
    out = []
    if n > 1:                                   # turns span two crossings, so there is one fewer than there are periods
        inner = [x for x in cell[:4]]; turns = cell[4:]
        out += [grp("cells", inner, repeat=lin(nx=n, sx=2*p), at=[0, 0, 0]),
                grp("edge", [grp("t", turns, at=[-2*p, 0, 0])], repeat=lin(nx=n-1, sx=2*p))]
    ends = []
    for side, sx in ((-1, x0), (1, -x0)):
        for s in (1, -1):
            pts = [(1*p, s*p), (.45*p, 1.55*s*p), (-.25*p, 1.65*s*p), (-.7*p, 1.15*s*p), (-.6*p, .6*s*p), (0, 0)]
            pts = [(sx-side*x, y) for x, y in pts]
            ends += [seg(f"end{side}{s}_{i}", pts[i], pts[i+1], under_a=(i == 0 and s > 0 if side < 0 else i == 0 and s < 0)) for i in range(len(pts)-1)]
    return grp(name, out+ends)

@design("containers/chest_carved")
def chest_carved():
    W, D, y0, Y, H = .78, .44, .07, .345, .435
    FIELD = "#53341f"; RIB = "#b07d50"; d = .018
    fw, fh, sw = .665, .205, .315
    wood = [box("body", [0, (y0+Y)/2, 0], [W, Y-y0, D], WOOD, round=.03),
            box("front_field", [0, .207, D/2], [fw, fh, 2*d], FIELD, mode="sub", mirror="z"),
            box("side_field", [W/2, .207, 0], [2*d, fh, sw], FIELD, mode="sub", mirror="x"),
            grp("front_knot", [grp("k", [plait("knot", 5, .0525, .023, d+.004, RIB)], at=[0, .207, D/2-d/2-.001])], mirror="z"),
            grp("side_knot", [grp("k", [plait("knot", 2, .0525, .023, d+.004, RIB)], at=[W/2-d/2-.001, .207, 0], rotate=[0, 90, 0])], mirror="x"),
            grp("foot", [box("post", [W/2-.045, .045, D/2-.04], [.11, .09, .10], WOOD_D, round=.08),
                         cyl("bite", [W/2-.115, .0, D/2], .042, .4, WOOD_D, axis="z", mode="sub")], mirror="xz"),
            box("base_rail", [0, y0+.012, 0], [W+.012, .024, D+.012], WOOD_D, round=.15)]
    lid = [box("slab", [0, (Y+H)/2-.002, 0], [W+.045, H-Y+.004, D+.045], WOOD_L, round=.08),
           box("under_step", [0, Y+.022, D/2+.025], [W+.1, .012, .022], GROOVE, mode="sub", mirror="z"),
           box("under_step_x", [W/2+.025, Y+.022, 0], [.022, .012, D+.1], GROOVE, mode="sub", mirror="x"),
           box("top_field", [0, H, 0], [.68, 2*d, .345], FIELD, mode="sub"),
           grp("top_knot", [plait("knot", 4, .07, .029, d+.004, RIB)], at=[0, H-d/2-.001, 0], rotate=[-90, 0, 0])]
    lidm = [box("hasp", [0, Y+.015, D/2+.028], [.07, .14, .022], IRON, round=.1),
            box("hasp_tip", [0, Y-.052, D/2+.028], [.05, .05, .022], IRON, rotate=[0, 0, 45]),
            box("hasp_top", [0, H-.001, D/2+.005], [.07, .014, .07], IRON, round=.2),
            ball("staple", [0, Y-.03, D/2+.04], .03, IRON_L),
            cyl("hole", [0, Y-.058, D/2+.04], .009, .05, "#17181a", axis="z", mode="sub")]
    metal = [box("keeper", [0, Y-.045, D/2-.004], [.095, .085, .024], IRON_D, round=.15)]
    t = tags("chest", "ground", {"Wood": mat("oak", hollow=True, finish=["carved"]), "Wood_lid": mat("oak", finish=["carved"]), "Metal": mat("wrought_iron"), "Metal_lid": mat("wrought_iron")},
             aka=["carved box", "casket", "coffer", "knotwork chest"],
             parts={"lid": {"layers": ["Wood_lid", "Metal_lid"], "joint": "hinge", "pivot": [0, Y, -D/2], "axis": [1, 0, 0]}})
    return ("Mass: box on four bracket feet with a flat overhanging lid. Cut: a sunk field in each face and the lid. Added in the fields: a four-strand plait raised to the face, ribbons broken where they pass under; "
            "one period repeated along the panel, front/back and ends mirrored. Iron hasp over a keeper.", t, [L("Wood", wood, .7), L("Wood_lid", lid, .7), M("Metal", metal), M("Metal_lid", lidm)])


# ---------------------------------------------------------------- barrel
@design("containers/barrel")
def barrel():
    H = .9; r = lambda y: .268+.082*(1-(2*y/H-1)**2)**.9 if 0 < y < H else .268
    prof = lambda a, b, off, n: [[round(r(a+(b-a)*i/n)+off, 4), round(a+(b-a)*i/n, 4)] for i in range(n+1)]
    def hoop(n, y, h):
        return grp(n, [lathe("band", [0, 0, 0], prof(y-h/2, y+h/2, .012, 4), IRON), cyl("bore", [0, y, 0], r(y)-.035, h+.1, IRON, mode="sub"),
                       grp("nails", [ball("r", [0, 0, 0], .028, IRON_L)], at=[0, y, 0], repeat=rad(8, r(y)+.012, "y"))])
    wood = [lathe("staves", [0, 0, 0], prof(0, H, 0, 18), OAK),
            cyl("head_top", [0, H, 0], .232, .11, OAK_L, mode="sub"),
            cyl("head_bottom", [0, 0, 0], .232, .05, OAK_D, mode="sub"),
            grp("head_boards", [box("g", [0, 0, 0], [.009, .03, .5], GROOVE)], at=[0, H-.055, 0], repeat=lin(nx=4, sx=.115), mode="sub")]
    for i in range(20):
        wood.append(grp(f"joint{i}", [box("g", [0, H/2, .36], [.007, H+.1, .24], GROOVE)], rotate=[0, i*18+9, 0], mode="seam", blend=.009))
    wood += [cyl("bung", [0, .45, r(.45)], .032, .03, OAK_D, axis="z", round=.2)]
    metal = [hoop("hoop_top", .835, .055), hoop("hoop_upper", .665, .05), hoop("hoop_lower", .235, .05), hoop("hoop_bottom", .062, .06)]
    t = tags("barrel", "ground", {"Wood": mat("oak", hollow=True), "Metal": mat("wrought_iron")}, aka=["cask", "keg", "tun"], setting=["harbour", "ship", "home"])
    return ("Mass: a bellied lathe. Cut: both heads sunk inside the chime, head boards, twenty stave joints as seams. Added: four nailed iron hoops that follow the belly, a bung.",
            t, [L("Wood", wood, .75), M("Metal", metal)])


# ---------------------------------------------------------------- bucket
@design("containers/bucket")
def bucket():
    H, rb, rt = .285, .128, .165
    r = lambda y: rb+(rt-rb)*y/H
    wood = [lathe("body", [0, 0, 0], [[rb, 0], [rt, H]], OAK),
            grp("ears", [box("ear", [rt-.014, H+.018, 0], [.032, .10, .072], OAK_L, round=.45)], mirror="x"),
            lathe("inside", [0, 0, 0], [[rb-.026, .045], [rt-.024, H+.001], [rt-.024, H+.2]], OAK_D, mode="sub")]
    for i in range(16):
        wood.append(grp(f"joint{i}", [box("g", [0, H/2, .17], [.004, H+.015, .12], GROOVE)], rotate=[0, i*22.5+11.25, 0], mode="seam", blend=.005))
    wood += [grp("rim_nicks", [box("n", [0, H, 0], [.006, .016, .4], GROOVE)], rotate=[0, a, 0], mode="sub") for a in (11.25, 56.25, 123.75, 168.75)]
    def hoop(n, y, h):
        return grp(n, [lathe("band", [0, 0, 0], [[r(y-h/2)+.008, y-h/2], [r(y+h/2)+.008, y+h/2]], IRON), cyl("bore", [0, y, 0], r(y)-.02, h+.1, IRON, mode="sub"),
                       grp("nails", [ball("r", [0, 0, 0], .016, IRON_L)], at=[0, y, 0], repeat=rad(6, r(y)+.008, "y"))])
    cy, R = H+.035, rt+.012
    metal = [hoop("hoop_up", .212, .034), hoop("hoop_low", .048, .036),
             grp("bail", [cyl("o", [0, cy, 0], R+.009, .018, IRON, axis="z", round=.3), cyl("i", [0, cy, 0], R-.009, .1, IRON_D, axis="z", mode="sub"),
                          box("upper", [0, cy+.25, 0], [.6, .5, .1], IRON, mode="intersect")]),
             grp("pins", [tube("pin", [rt-.035, cy, 0], [R+.022, cy, 0], .011, IRON_D), torus("eye", [R+.022, cy-.004, 0], .014, .007, IRON_D, axis="z")], mirror="x")]
    t = tags("bucket", "ground", {"Wood": mat("oak", hollow=False), "Metal": mat("wrought_iron")}, aka=["pail", "water bucket"], setting=["farm", "home", "ship"],
             sockets={"water": {"for": "water", "at": [0, .24, 0], "size": .26}})
    del t["layers"]["Wood"]["hollow"]
    return ("Mass: a flaring lathe. Cut: hollowed inside, sixteen stave joints as seams, nicks in the rim. Added: two tall ear staves, two nailed hoops, an arched iron bail on pins through the ears.",
            t, [L("Wood", wood, .75), M("Metal", metal)])


# ---------------------------------------------------------------- tankard (2x)
@design("tableware/tankard")
def tankard():
    H, rb, rt = .39, .15, .126
    r = lambda y: rb+(rt-rb)*y/H
    def ell(n, x, y, a, b, t, c, **k): return S("cylinder", n, [x, y, 0], [2*a, t, 2*b], c, axis="z", **k)
    wood = [lathe("body", [0, 0, 0], [[rb, 0], [rt, H]], OAK),
            lathe("inside", [0, 0, 0], [[rt-.032, .06], [rt-.022, H+.001], [rt-.022, H+.2]], OAK_D, mode="sub")]
    for i in range(14):
        wood.append(grp(f"joint{i}", [box("g", [0, H/2, .16], [.005, H+.02, .11], GROOVE)], rotate=[0, i*360/14+12, 0], mode="seam", blend=.008))
    wood.append(grp("handle", [ell("outer", .128, .212, .11, .135, .056, OAK_L, round=.2),
                               box("thumb", [.168, .334, 0], [.075, .05, .056], OAK_L, round=.6, rotate=[0, 0, 24], blend=.022),
                               box("foot", [.15, .10, 0], [.07, .045, .056], OAK_L, round=.5, blend=.02),
                               ell("eye", .132, .212, .066, .092, .2, OAK_D, mode="sub", blend=.008),
                               lathe("keep_out", [0, 0, 0], [[rb-.006, 0], [rt-.006, H]], OAK_L, mode="sub")]))
    def hoop(n, y, h):
        return grp(n, [lathe("band", [0, 0, 0], [[r(y-h/2)+.009, y-h/2], [r(y+h/2)+.009, y+h/2]], IRON), cyl("bore", [0, y, 0], r(y)-.018, h+.1, IRON, mode="sub"),
                       grp("nails", [ball("r", [0, 0, 0], .019, IRON_L)], at=[0, y, 0], rotate=[0, 18, 0], repeat=rad(7, r(y)+.009, "y"))])
    metal = [hoop("hoop_up", .292, .04), hoop("hoop_low", .068, .042)]
    t = tags("tankard", "surface", {"Wood": mat("oak"), "Metal": mat("wrought_iron")}, aka=["mug", "drinking cup", "ale mug", "stein"], setting=["tavern", "home"], scale=2,
             sockets={"drink": {"for": "wine", "at": [0, .34, 0], "size": .2}})
    return ("Mass: a staved cup, wider at the foot. Cut: hollow inside, fourteen stave joints. Added: two riveted hoops and a sawn wooden D handle with a thumb rest, one piece.",
            t, [L("Wood", wood, .7), M("Metal", metal)])


# ---------------------------------------------------------------- blowing horn
@design("instruments/horn_blowing")
def horn_blowing():
    path = [(-.150, .355, .066), (-.135, .285, .058), (-.098, .200, .049), (-.040, .128, .039), (.030, .078, .030), (.105, .046, .024), (.165, .035, .020), (.235, .035, .016)]
    P = [(x, y, 0, r) for x, y, r in path]
    body = spline("bone", P[:6], "#ddd2b4")
    tip = spline("tip", [(x, y, 0, r*1.01) for x, y, r in path[5:]], "#5b4a39")
    horn = [body, tip]
    # the brass mouth follows the horn's line at its wide end
    ax, ay = -.150, .355; ux, uy = -.19, .982
    ang = math.degrees(math.atan2(-ux, uy))
    at = lambda s: (ax+ux*s, ay+uy*s, 0)
    bell = grp("mouth", [lathe("cup", [0, 0, 0], [[.069, -.045], [.071, .03], [.069, .06], [.072, .095], [.083, .125], [.088, .14]], BRASS),
                         cyl("rim", [0, .137, 0], .092, .014, BRASS_L, round=.4),
                         cyl("band_low", [0, -.043, 0], .077, .016, BRASS_L, round=.4), cyl("band_mid", [0, .037, 0], .078, .014, BRASS_L, round=.4),
                         grp("chevron_a", [box("s", [0, 0, 0], [.011, .08, .012], BRASS_L, rotate=[0, 0, 36])], at=[0, -.003, 0], repeat=rad(10, .07, "y")),
                         grp("chevron_b", [box("s", [0, 0, 0], [.011, .08, .012], BRASS_L, rotate=[0, 0, -36])], at=[0, -.003, 0], repeat=rad(10, .07, "y")),
                         lathe("hollow", [0, 0, 0], [[.035, -.02], [.06, .06], [.074, .12], [.081, .16]], BRASS_D, mode="sub")], at=list(at(0)), rotate=[0, 0, round(ang, 2)])
    hollow = grp("bore", [lathe("hole", [0, 0, 0], [[.035, -.02], [.06, .06], [.074, .12], [.081, .16]], "#4a3c2c")], at=list(at(0)), rotate=[0, 0, round(ang, 2)], mode="sub")
    horn.append(hollow)
    def collar(n, x, y, deg, rr, w, c): return grp(n, [cyl("c", [0, 0, 0], rr, w, c, round=.25), cyl("e1", [0, w/2, 0], rr+.004, .009, BRASS_L, round=.4), cyl("e2", [0, -w/2, 0], rr+.004, .009, BRASS_L, round=.4)], at=[x, y, 0], rotate=[0, 0, deg])
    metal = [bell, collar("tip_band", .105, .046, 66, .028, .038, BRASS), collar("mouthpiece", .235, .035, 90, .019, .028, BRASS),
             cyl("lip", [.258, .035, 0], .022, .022, BRASS_L, axis="x", round=.3),
             torus("staple", [-.098, .318, .062], .017, .007, BRASS_D, axis="x")]
    pts = [(-.098, .300, .068), (-.104, .274, .072), (-.110, .248, .072), (-.117, .222, .070), (-.124, .196, .068), (-.131, .170, .064), (-.138, .144, .060), (-.145, .118, .056),
           (-.151, .092, .052), (-.156, .066, .048), (-.158, .040, .044), (-.152, .017, .040), (-.130, .009, .036), (-.104, .009, .030), (-.080, .018, .024), (-.064, .042, .018), (-.056, .072, .012), (-.052, .098, .008)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        ang2 = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        metal.append(grp(f"link{i}", [torus("l", [0, 0, 0], .013, .0058, BRASS if i % 2 else BRASS_D, axis="z" if i % 2 else "y")], at=[(a[k]+b[k])/2 for k in range(3)], rotate=[0, 0, round(ang2, 1)]))
    t = tags("horn", "held", {"Horn": mat("horn"), "Metal": mat("brass")}, aka=["blowing horn", "war horn", "signal horn"], setting=["battlefield", "ship"])
    return ("Mass: one curved tapering cow horn (spline: organic). Cut: the wide end bored. Added: flared brass mouth with raised bands and a cross-hatched frieze, a tip collar, mouthpiece, and a hanging chain from a staple.",
            t, [L("Horn", horn, .3), M("Metal", metal, .32, 1)])


# ---------------------------------------------------------------- clay pot
def catmull(pts, m):
    q = [tuple(2*a-b for a, b in zip(pts[0], pts[1]))]+pts+[tuple(2*a-b for a, b in zip(pts[-1], pts[-2]))]; out = []
    for i in range(1, len(q)-2):
        for j in range(m):
            t = j/m; a, b, c, d = q[i-1:i+3]
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in range(2)))
    return out+[pts[-1]]
@design("kitchen/pot_clay")
def pot_clay():
    CLAY, CLAY_D, IN = "#a8603e", "#8d4c32", "#6e3b28"
    keys = [(.086, 0.0), (.122, .030), (.150, .085), (.153, .128), (.135, .180), (.105, .214), (.094, .232), (.101, .254), (.114, .268)]
    pts = catmull(keys, 3); pts = [pts[i] for i in range(0, len(pts), 2) if i < len(pts)-1][:20]+[keys[-1]]
    prof = [[round(x, 4), round(y, 4)] for x, y in pts]
    body = [lathe("belly", [0, 0, 0], prof, CLAY),
            torus("rim", [0, .268, 0], .107, .017, CLAY, blend=.008),
            cyl("foot", [0, .008, 0], .09, .016, CLAY_D, round=.3),
            grp("handles", [grp("loop", [cyl("o", [.142, .188, 0], .046, .032, CLAY, axis="z", round=.7), cyl("i", [.142, .188, 0], .022, .1, CLAY, axis="z", mode="sub", blend=.008)])], mirror="x", blend=.012),
            lathe("inside", [0, 0, 0], [[0, .04], [.08, .048], [.125, .09], [.134, .128], [.118, .175], [.085, .215], [.078, .235], [.09, .262], [.098, .32]], IN, mode="sub"),
            torus("throw_ring", [0, .183, 0], .1345, .0035, CLAY_D), torus("throw_ring2", [0, .199, 0], .121, .0035, CLAY_D)]
    t = tags("pot", "surface", {"Terracotta": mat("terracotta")}, aka=["cooking pot", "jar", "crock", "clay jar"], setting=["kitchen", "home"],
             sockets={"stew": {"for": "stew", "at": [0, .18, 0], "size": .22}})
    return ("Mass: one thrown lathe profile, round belly, narrow neck, everted rolled lip. Cut: hollow to the thickness of a pot. Blended on: two loop handles (mirrored) and two raised throwing rings.",
            t, [L("Terracotta", body, .65)])


# ---------------------------------------------------------------- cauldron on a tripod
@design("kitchen/cauldron_tripod")
def cauldron_tripod():
    A, B, C = "#72767c", "#5f6369", "#90959b"
    top = 1.44; stand = []
    for i, az in enumerate((80, 200, 320)):
        u = (math.sin(math.radians(az)), math.cos(math.radians(az)))
        P = lambda rr, y: (u[0]*rr, y, u[1]*rr)
        stand += [tube(f"leg{i}", P(.045, top+.02), P(.62, .045), .028, A),
                  tube(f"toe{i}", P(.613, .055), P(.665, .020), .028, A, round=1),
                  tube(f"toe_tip{i}", P(.66, .022), P(.72, .022), .028, A, round=1),
                  tube(f"collar{i}", P(.066, top-.02), P(.09, top-.068), .04, C, round=.3)]
    stand += [cyl("hub", [0, top+.01, 0], .07, .075, B, round=.2), cyl("hub_band", [0, top+.01, 0], .08, .025, C, round=.3),
              torus("top_ring", [0, top+.115, 0], .058, .018, C, axis="z"), tube("ring_neck", (0, top+.03, 0), (0, top+.07, 0), .022, B),
              torus("hang_eye", [0, top-.05, 0], .03, .012, B, axis="x")]
    K = 1.15; hang = .222+K*(.876-.222); n = 9; y_hi, y_lo = top-.085, hang+.043
    for i in range(n):
        stand.append(torus(f"link{i}", [0, y_hi-(y_hi-y_lo)*i/(n-1), 0], .03, .0115, C if i % 2 else A, axis="x" if i % 2 else "z"))
    stand.append(torus("hook", [0, hang-.004, 0], .033, .014, B, axis="x"))
    keys = [(0, .30), (.11, .315), (.19, .365), (.228, .44), (.217, .52), (.19, .565), (.196, .595), (.212, .615)]
    pts = catmull(keys, 2)
    pot = [lathe("bowl", [0, 0, 0], [[round(x, 4), round(y, 4)] for x, y in pts], "#62656a"),
           torus("lip", [0, .615, 0], .215, .019, A, blend=.006),
           torus("waist", [0, .55, 0], .206, .009, A),
           lathe("inside", [0, 0, 0], [[0, .345], [.12, .36], [.19, .42], [.203, .47], [.19, .54], [.17, .57], [.19, .62], [.2, .7]], "#3a3b3f", mode="sub")]
    for i, az in enumerate((0, 120, 240)):
        u = (math.sin(math.radians(az)), math.cos(math.radians(az)))
        pot += [tube(f"foot{i}", (u[0]*.12, .35, u[1]*.12), (u[0]*.155, .225, u[1]*.155), .028, B, blend=.015), ball(f"pad{i}", [u[0]*.158, .222, u[1]*.158], .062, B, blend=.01)]
    cy, R = .60, .235
    pot += [grp("ears", [box("tab", [.215, .600, 0], [.05, .075, .06], A, round=.35), torus("eye", [.236, .612, 0], .022, .011, C, axis="z")], mirror="x"),
            grp("bail", [S("cylinder", "o", [0, cy, 0], [2*(R+.014), .03, 2*(.262+.014)], C, axis="z", round=.3), S("cylinder", "i", [0, cy, 0], [2*(R-.012), .1, 2*(.262-.012)], C, axis="z", mode="sub"),
                         box("upper", [0, cy+.305, 0], [.8, .6, .1], C, mode="intersect")])]
    t = tags("cauldron", "ground", {"Metal": mat("wrought_iron"), "Metal_pot": mat("cast_iron")}, aka=["cooking pot", "tripod cauldron", "stew pot", "kettle"], setting=["camp", "kitchen", "home"],
             sockets={"stew": {"for": "stew", "at": [0, .58, 0], "size": .45}, "flame": {"for": "fire", "at": [0, 0, 0], "size": .3}},
             parts={"pot": {"layers": ["Metal_pot"], "joint": "loose"}})
    def grow(x, o):
        y = dict(x)
        if "at" in y: y["at"] = [y["at"][0]*K, o+K*(y["at"][1]-o), y["at"][2]*K]
        for k in ("from", "to"):
            if k in y: y[k] = [y[k][0]*K, o+K*(y[k][1]-o), y[k][2]*K]
        for k in ("radius", "major", "minor"):
            if k in y: y[k] = y[k]*K
        if "size" in y: y["size"] = [v*K for v in y["size"]]
        if "profile" in y: y["profile"] = [[a*K, b*K] for a, b in y["profile"]]
        if "children" in y: y["children"] = [grow(c, 0) for c in y["children"]]
        if y.get("blend"): y["blend"] = y["blend"]*K
        return y
    pot = [grow(x, .222) for x in pot]
    return ("Mass: three forged legs meeting in a banded hub with a ring, a chain, and a hollow round cauldron on three stubby feet hung by an arched bail. Repeats: legs round the axis, chain links turned in turn.",
            t, [M("Metal", stand, .5), M("Metal_pot", pot, .45, .7)])


if __name__ == "__main__":
    for k in sys.argv[1:] or TYPES:
        path, fn = TYPES[k]; about, t, layers = fn()
        d = ROOT / "norse/props" / path / "candidates"; d.mkdir(exist_ok=True)
        (d / "c01.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
        print(path, "written")
