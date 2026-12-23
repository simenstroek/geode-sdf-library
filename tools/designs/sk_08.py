"""Batch 08: scifi_kitbash/parts/panels. All face +z, back on z = 0, centred on x, y.  python sk_08.py [name ...]"""
import itertools, json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, grp, lin, L
from scifi_kit import *

def write(ident, about, layers):
    d = ROOT / "scifi_kitbash/parts/panels" / ident / "candidates"
    n = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)+1
    (d / f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(ident, f"c{n:02d}")

def poly(n, edges, z0, z1, b, c, **k):
    """Convex plate z0..z1, its front edge bevelled b. edges: (normal angle, distance from centre, mirror or None)."""
    zm, h = (z0+z1)/2, z1-z0
    # core = the polygon's own bounding box: Geode's bounds ignore cuts, so a big core fails the size gate
    hp = []
    for a, apo, m in edges:
        for sx in ((1, -1) if m and "x" in m else (1,)):
            for sy in ((1, -1) if m and "y" in m else (1,)):
                hp.append((sx*math.cos(math.radians(a)), sy*math.sin(math.radians(a)), apo))
    pts = []
    for (a1, b1, d1), (a2, b2, d2) in itertools.combinations(hp, 2):
        det = a1*b2-a2*b1
        if abs(det) > 1e-6:
            x, y = (d1*b2-d2*b1)/det, (a1*d2-a2*d1)/det
            if all(u*x+v*y <= d+1e-6 for u, v, d in hp):
                pts.append((x, y))
    lo = [min(q[i] for q in pts) for i in (0, 1)]; hi = [max(q[i] for q in pts) for i in (0, 1)]
    kids = [box("core", [(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, zm], [hi[0]-lo[0], hi[1]-lo[1], h], c)]
    for i, (a, apo, m) in enumerate(edges):
        # cutters no larger than needed: the size gate's sampling cell grows with the largest shape
        d = max(hi[0]-lo[0], hi[1]-lo[1])
        cuts = [box("side", [apo+d*.25, 0, zm], [d*.5, d*1.1, h+.1], c)]
        if b:
            w = 3*b
            o = w/(2*2**.5)
            cuts.append(box("bev", [apo-b/2+o, 0, z1-b/2+o], [w, d*1.1, w], c, rotate=[0, 45, 0]))
        kids.append(grp(f"edge{i}", [grp("turn", cuts, rotate=[0, 0, a])], mode="sub", **({"mirror": m} if m else {})))
    return grp(n, kids, **k)

def at(a, r, z=0):
    return [round(r*math.cos(math.radians(a)), 4), round(r*math.sin(math.radians(a)), 4), z]

def inlay(n, a, r, l, w, z, mirror=None):
    """Bronze strip in a dark pocket, lying along the edge whose normal is at angle a. Returns (pocket, strip)."""
    k = {"mirror": mirror} if mirror else {}
    def bar(nm, l, w, d, z, c):     # trapezoid, the short side outward
        q = w*2**.5
        return grp(nm, [box("s", [0, 0, 0], [w, l, d], c),
                        box("end", [w/2, l/2, 0], [q, q, .1], c, rotate=[0, 0, 45], mode="sub"),
                        box("end2", [w/2, -l/2, 0], [q, q, .1], c, rotate=[0, 0, 45], mode="sub")], at=at(a, r, z), rotate=[0, 0, a])
    pocket = grp(n+"_pocket", [bar("p", l+.024, w+.012, .022, z, DARK)], mode="sub", **k)
    strip = grp(n, [bar("t", l, w, .016, z-.008, BRONZE)], **k)
    return pocket, strip


def panel_nine_tiles():
    P = 1/3
    back = [box("back", [0, 0, .02], [1, 1, .04], HULL_D),
            grp("seat", [box("s", [0, 0, .04], [.318, .318, .016], DARK, mode="add")], repeat=lin(3, 3, 1, P, P), mode="sub")]
    tile = grp("tiles", [clip_plate("tile", .298, .298, .062, .038, HULL, at=(0, 0, .025), bevel=.026)], repeat=lin(3, 3, 1, P, P))
    crown = grp("faces", [clip_plate("face", .214, .214, .018, .022, HULL_L, at=(0, 0, .08), bevel=.008)], repeat=lin(3, 3, 1, P, P))
    lines = [seam("step_a", [-P-.1, P+.1, .09], [.22, .16, .06], .007), seam("step_b", [-P+.02, P-.13, .09], [.12, .2, .06], .007),
             seam("hatch", [0, 0, .095], [.15, .12, .06], .007),
             seam("split", [P, -P-.04, .09], [.4, .2, .06], .004),
             seam("short", [-P-.035, -P, .09], [.07, .3, .06], .004),
             grp("slots", [box("slot", [0, 0, .098], [.14, .018, .03], DARK, round=.3)], at=[P, P, 0], repeat=lin(ny=4, sy=.038), mode="sub"),
             box("latch_cut", [0, -.037, .098], [.08, .022, .02], DARK, mode="sub", round=.2)]
    bolts = grp("bolts", [grp("four", [bolt("b", [.114, .114, .086], .012)], mirror="xy")], repeat=lin(3, 3, 1, P, P))
    write("panel_nine_tiles", "Nine-tile wall panel, 1 x 1 m, back flat on z = 0, mounts on a hull or bulkhead and tiles on all four sides (half gap at every edge). "
          "Built: backing slab with nine shallow seats; one clipped, bevelled tile and one raised face repeated 3x3; corner bolts; a few broken panel lines, one vent and a latch.",
          [L("Hull", back+[tile, crown]+lines, .55, .7), L("Metal", [bolts], .35, 1),
           L("Accent", [box("tag", [0, -.037, .09], [.064, .012, .012], ACCENT), box("mark", [-P+.06, -P-.075, .098], [.05, .018, .008], ACCENT)], .6, .2)])


def wall_ribbed_kick():
    hull = [box("back", [0, 0, .0175], [1, 1, .035], HULL_D),
            grp("slats", [box("slat", [0, 0, .042], [1, .085, .03], HULL)], at=[0, .085, 0], repeat=lin(ny=5, sy=.128)),
            box("rails", [0, .466, .036], [1, .068, .07], HULL_L, mirror="y"),
            box("posts", [.478, 0, .033], [.044, .87, .064], HULL, mirror="x"),
            grp("rib", [box("web", [.175, 0, .05], [.09, .87, .08], HULL), box("cap", [.175, 0, .09], [.05, .87, .024], HULL_L, round=.12),
                        box("boss", [.175, .37, .064], [.116, .1, .1], HULL_L), box("chamf", [.175, .32, .118], [.14, .045, .045], HULL_L, mode="sub", rotate=[45, 0, 0])], mirror="x"),
            seam("rib_line", [.175, -.02, .1], [.3, .3, .06], .006, mirror="x"),
            grp("rail_line", [box("g", [.335, .466, .07], [.012, .1, .04], DARK)], mirror="xy", mode="seam", blend=.006)]
    def kick(n, x, w):
        return grp(n, [box("body", [x, -.351, .058], [w, .168, .116], HULL),
                       box("slope", [x, -.267, .118], [w+.05, .09, .09], HULL, mode="sub", rotate=[45, 0, 0]),
                       box("toe", [x, -.435, .118], [w+.05, .03, .03], HULL, mode="sub", rotate=[45, 0, 0]),
                       seam("lid", [x, -.37, .116], [w-.07, .082, .05], .007),
                       box("grip", [x, -.352, .116], [w*.36, .016, .024], DARK, mode="sub", round=.3)])
    hull += [kick("kick_mid", 0, .244), grp("kick_side", [kick("k", .338, .212)], mirror="x"),
             grp("foot", [box("f", [.175, -.35, .06], [.108, .17, .12], HULL_L), box("s", [.175, -.265, .12], [.15, .1, .1], HULL_L, mode="sub", rotate=[45, 0, 0])], mirror="x")]
    bolts = [bolt("rail_bolts", [.42, .466, .069], .014, mirror="xy"), bolt("mid_bolts", [.085, .466, .069], .014, mirror="xy"),
             bolt("rib_bolts", [.175, .385, .112], .016, mirror="x"), bolt("foot_bolts", [.175, -.385, .118], .014, mirror="x")]
    write("wall_ribbed_kick", "Ribbed wall module, 1 x 1 m, back flat on z = 0; tiles on all four sides (same rail top and bottom, half posts at the sides). "
          "Built: backing, five horizontal slats (one repeat), two vertical ribs with head blocks (mirrored), three sloped kick boxes with service lids at the foot.",
          [L("Hull", hull, .55, .7), L("Metal", bolts, .35, 1),
           L("Accent", [box("tag", [.052, -.405, .116], [.05, .016, .008], ACCENT)], .6, .2)])


def wall_window_octagon():
    hole = lambda n, w, h, ch: clip_plate(n, w, h, .4, ch, HULL_D, at=(0, 0, -.2), mode="sub")
    hull = [box("slab", [0, 0, .035], [1, 1, .07], HULL),
            grp("bays", [box("bay", [.401, 0, .075], [.13, .262, .08], HULL_D)], repeat=lin(ny=3, sy=.296), mirror="x", mode="sub"),
            grp("bay_ribs", [box("r", [.401, 0, .037], [.15, .034, .026], HULL_L, round=.15)], repeat=lin(ny=3, sy=.296), mirror="x"),
            grp("caps", [box("c", [.13, .464, .075], [.23, .036, .05], HULL_D)], mirror="xy", mode="sub"),
            clip_plate("moulding", .64, .9, .045, .19, HULL_L, at=(0, 0, .06), bevel=.022),
            clip_plate("channel_out", .554, .814, .1, .155, HULL_D, at=(0, 0, .08), mode="sub"),
            clip_plate("inner_lip", .515, .775, .032, .14, HULL, at=(0, 0, .065), bevel=.012),
            hole("opening", .44, .70, .115),
            grp("moulding_joints", [box("h", [.29, .13, .1], [.12, .012, .06], DARK), box("v", [0, .42, .1], [.012, .12, .06], DARK)], mirror="xy", mode="seam", blend=.006),
            seam("edge_line", [0, 0, .07], [.95, .95, .03], .004)]
    frame = [box("strut", [.323, .148, .068], [.07, .036, .024], FRAME, mirror="xy"),
             box("gusset", [.262, .385, .068], [.16, .042, .026], HULL_L, rotate=[0, 0, -45], mirror="xy")]
    bolts = [bolt("corner", [.465, .465, .069], .014, mirror="xy"), bolt("side", [.297, .2, .104], .011, mirror="xy"),
             bolt("topb", [.09, .428, .104], .011, mirror="xy")]
    write("wall_window_octagon", "Wall module with an octagonal window opening, 1 x 1 m, back flat on z = 0, tiles on all four sides; glass or a hatch can be set behind the hole. "
          "Built: slab; three recessed bays each side (one repeat, mirrored) with a rib; stepped octagon moulding (clipped plates) with a dark channel and inner lip; through cut.",
          [L("Hull", hull, .55, .7), L("Frame", frame, .5, .8), L("Metal", bolts, .35, 1),
           L("Accent", [box("tag", [0, -.425, .105], [.07, .016, .008], ACCENT)], .6, .2)])


def armour_hex():
    R = .48; A = R*math.cos(math.radians(30))
    E = lambda d: [(90, d, "y"), (30, d, "xy")]
    p1, s1 = inlay("in_top", 90, .322, .2, .048, .09, "y")
    p2, s2 = inlay("in_diag", 30, .322, .2, .048, .09, "xy")
    hull = [poly("rim", E(A), .022, .092, .052, HULL),
            poly("well", E(.272), .07, .14, 0, DARK, mode="sub"),
            grp("corner_joints", [box("j", at(60, .4, .08), [.2, .011, .08], DARK, rotate=[0, 0, 60])], mirror="xy", mode="seam", blend=.008),
            box("side_joint", [.4, 0, .08], [.2, .011, .08], DARK, mode="seam", blend=.008, mirror="x"),
            p1, p2,
            poly("face", E(.26), .065, .106, .012, HULL_L),
            grp("face_step", [box("a", [-.1, .17, .11], [.3, .2, .05], DARK), box("b", [.12, .12, .11], [.16, .14, .05], DARK)], mode="seam", blend=.005),
            seam("low_line", [0, -.25, .11], [.2, .2, .05], .004)]
    bolts = [bolt("side", [.232, 0, .105], .017, mirror="x"), bolt("diag", [.116, .2, .105], .017, mirror="xy")]
    write("armour_hex", "Hexagon armour plate, 0.96 m across the points, back flat on z = 0: bolts onto a hull, alone or in a honeycomb cluster. "
          "Built: frame backing, bevelled hex rim split at the corners, dark groove, raised inner plate with six bolts, six bronze inlays in pockets (mirrored).",
          [L("Frame", [poly("backing", E(A-.012), 0, .03, 0, FRAME)], .5, .8), L("Hull", hull, .55, .7),
           L("Metal", [s1, s2]+bolts, .4, 1),
           L("Accent", [box("tag", [0, -.175, .108], [.08, .02, .008], ACCENT)], .6, .2)])


def panel_honeycomb():
    p = .212; q = p*3**.5/2
    E = lambda d: [(0, d, "x"), (60, d, "xy")]
    def rows(n, sub):
        return grp(n, [grp("even", [sub("a")], at=[-p/4, 0, 0], repeat=lin(4, 3, 1, p, 2*q)),
                       grp("odd", [sub("b")], at=[p/4, 0, 0], repeat=lin(4, 2, 1, p, 2*q))])
    back = rows("backing", lambda n: poly(n, E(p/2+.005), 0, .042, 0, FRAME))
    tiles = rows("tiles", lambda n: poly(n, E(p/2-.007), .032, .075, .022, HULL))
    c = lambda i, j: [(i-1.5)*p+(p/4 if j % 2 else -p/4), j*q, .08]
    lines = [None,
             grp("lid2", [poly("h", E(.066), .06, .11, 0, DARK)], at=c(3, -1)[:2]+[0], mode="seam", blend=.006),
             seam("cut_a", [c(2, 1)[0], c(2, 1)[1]+.06, .08], [.09, .06, .05], .004),
             seam("cut_b", [c(0, -2)[0]-.06, c(0, -2)[1], .08], [.12, .3, .05], .004),
             grp("sunk", [poly("h", E(.07), .065, .11, 0, HULL_D)], at=c(1, 1)[:2]+[0], mode="sub")]
    lines[0] = grp("lid", [poly("h", E(.066), .06, .11, 0, DARK)], at=c(1, 0)[:2]+[0], mode="seam", blend=.006)
    x, y, _ = c(1, 1)
    plug = poly("plug", E(.052), .055, .08, .008, HULL_L, at=[x, y, 0])
    bx, by, _ = c(1, 0); cx, cy, _ = c(3, -1)
    bolts = [bolt("b1", [bx, by+.04, .074], .011), bolt("b2", [bx, by-.04, .074], .011), bolt("b3", [cx+.04, cy, .074], .011), bolt("b4", [cx-.04, cy, .074], .011)]
    write("panel_honeycomb", "Honeycomb armour panel, about 1 x 1 m with a stepped hexagon outline, back flat on z = 0, mounts as cladding on a hull. "
          "Built: one hex backing and one bevelled hex tile, each repeated in offset rows (4 wide, 5 high); a sunk tile with a plug, two bolted lids and a few short cuts.",
          [L("Frame", [back], .5, .8), L("Hull", [tiles]+lines+[plug], .55, .7), L("Metal", bolts, .35, 1),
           L("Accent", [box("tag", [x, y, .08], [.05, .014, .01], ACCENT)], .6, .2)])


def armour_trapezoid():
    H, wb, wt = .35, .48, .25
    t = math.atan2(wb-wt, 2*H); a = math.degrees(t)
    A = wb*math.cos(t) - H*math.sin(t)
    E = lambda i, clip=True: [(90, H-i, None), (270, H-i, None), (a, A-i, "x")] + ([(-36, .545-i, "x")] if clip else [])
    p1, s1 = inlay("in_top", 90, H-.092, .17, .042, .09)
    p2, s2 = inlay("in_bot", 270, H-.092, .3, .042, .09)
    p3, s3 = inlay("in_side", a, A-.092, .24, .042, .09, "x")
    I = .128
    corner = lambda y: (A-I - y*math.sin(t))/math.cos(t)     # x of the inner plate's side edge at height y
    hull = [poly("rim", E(0), .022, .092, .05, HULL),
            poly("well", E(I-.012, False), .07, .14, 0, DARK, mode="sub"),
            grp("corner_joints", [box("top_j", [wt-.04, H-.05, .08], [.18, .011, .08], DARK, rotate=[0, 0, 52]),
                                  box("bot_j", [wb-.11, -H+.08, .08], [.2, .011, .08], DARK, rotate=[0, 0, -36])], mirror="x", mode="seam", blend=.008),
            p1, p2, p3,
            poly("face", E(I, False), .065, .106, .012, HULL_L),
            grp("face_step", [box("a", [-.1, -.17, .11], [.26, .14, .05], DARK), box("b", [.05, -.2, .11], [.14, .14, .05], DARK)], mode="seam", blend=.005),
            seam("top_line", [.06, .17, .11], [.012, .14, .05], .004)]
    yt, yb = H-I-.035, -H+I+.035
    bolts = [bolt("top", [corner(yt)-.035, yt, .105], .016, mirror="x"), bolt("bot", [corner(yb)-.042, yb, .105], .016, mirror="x")]
    write("armour_trapezoid", "Trapezoid armour plate, 0.95 m wide at the foot, 0.5 at the head, 0.7 high, back flat on z = 0: bolts onto a hull or a shoulder, pairs head to foot into a band. "
          "Built: frame backing, bevelled rim with clipped lower corners split by joints, dark groove, raised inner plate with four bolts, bronze inlays in pockets.",
          [L("Frame", [poly("backing", E(.012), 0, .03, 0, FRAME)], .5, .8), L("Hull", hull, .55, .7),
           L("Metal", [s1, s2, s3]+bolts, .4, 1),
           L("Accent", [box("tag", [0, .1, .108], [.08, .02, .008], ACCENT)], .6, .2)])


ALL = [panel_nine_tiles, wall_ribbed_kick, wall_window_octagon, armour_hex, panel_honeycomb, armour_trapezoid]
for f in ALL:
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
        f()
