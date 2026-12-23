"""Batch 08: scifi_kitbash/parts/panels. All face +z, back on z = 0, centred on x, y.  python sk_08.py [name ...]"""
import itertools, json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, grp, lin, rad, L
from scifi_kit import *

def write(ident, about, layers):
    d = ROOT / "scifi_kitbash/parts/panels" / ident / "candidates"
    n = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)+1
    (d / f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(ident, f"c{n:02d}")

# Round 2. A seam lives in one group with only its own plate. Counts are construct_check's (groups included).
def at(a, r, z=0):
    return [round(r*math.cos(math.radians(a)), 4), round(r*math.sin(math.radians(a)), 4), z]

def hexa(n, apo, z0, z1, c, flat_top=True, sy=1, **k):
    d = 4*apo/3**.5
    turn = {"rotate": [90, 0, 30]} if flat_top else {"axis": "z"}
    return S("polygon", n, k.pop("at", [0, 0]) + [(z0+z1)/2], [d, z1-z0, d*sy], c, points=6, **turn, **k)

def hex_bevel(apo, z1, b, c, turn=0):
    """45 degree bevel round a hexagon: one rotated cutter repeated six times (first copy on top)."""
    w = 3*b; o = w/(2*2**.5)
    k = {"rotate": [0, 0, turn]} if turn else {}
    return grp("bevel", [box("b", [0, 0, 0], [apo*1.5, w, w], c, rotate=[45, 0, 0])], at=[0, 0, z1-b/2+o], repeat=rad(6, apo-b/2+o, "z"), mode="sub", **k)

def trap(n, H, z0, z1, b, c, sides, extra=(), **k):
    """Plate with flat top and bottom at +-H, cut by mirrored side lines (normal angle, distance, width of box), front edge bevelled b."""
    h, zm = z1-z0, (z0+z1)/2
    wx = max(x for _, _, x in sides)
    kids = [box("core", [0, 0, zm], [2*wx, 2*H, h], c)]
    w = 3*b; o = w/(2*2**.5)
    if b:
        kids.append(box("bev_tb", [0, H-b/2+o, z1-b/2+o], [2*wx, w, w], c, rotate=[45, 0, 0], mirror="y", mode="sub"))
    for i, (a, apo, _) in enumerate(sides):
        # the slanted side (i 0) is centred where it crosses y = 0, so its cutter reaches both corners; i 1 clips a corner
        length = .35 if i else 2.4*H
        mid = lambda d, z: at(a, d, z) if i else [round(d/math.cos(math.radians(a)), 4), 0, z]
        kids.append(box(f"side{i}", mid(apo+.12, zm), [.24, length, h+.1], c, rotate=[0, 0, a], mirror="x", mode="sub"))
        if b:
            kids.append(box(f"bev{i}", mid(apo-b/2+o, z1-b/2+o), [w, length, w], c, rotate=[0, 45, a], mirror="x", mode="sub"))
    return grp(n, kids+list(extra), **k)

def inlay(n, a, r, l, w, z, mirror=None):
    """Bronze trapezoid (short side outward) in a dark pocket. Returns (pocket, strip)."""
    def bar(nm, l, w, d, z, c, **k):
        q = w*2**.5
        return grp(nm, [box("s", [0, 0, 0], [w, l, d], c),
                        box("end", [w/2, l/2, 0], [q, q, .1], c, rotate=[0, 0, 45], mirror="y", mode="sub")], at=at(a, r, z), rotate=[0, 0, a], **k)
    k = {"mirror": mirror} if mirror else {}
    return bar(n+"_pocket", l+.024, w+.012, .022, z, DARK, mode="sub", **k), bar(n, l, w, .016, z-.008, BRONZE, **k)

def step_line(x, y0, y1, c=DARK):
    """One stepped line right across a plate: the outline of two boxes reaching far past it."""
    return grp("step_line", [box("left", [x-.4, y0-.3, .11], [.8, .6, .05], c), box("right", [x+.4, y1-.3, .11], [.8, .6, .05], c)], mode="seam", blend=.006)

def head(n, p, r=.014, **k):
    return cyl(n, p, r, r, STEEL, axis="z", round=.3, **k)


def panel_nine_tiles():
    P = 1/3
    tile = lambda n, x, y, w, c: clip_plate(n, w, .298, .062, .038, c, at=(x, y, .025), bevel=.026)
    hull = [box("back", [0, 0, .02], [1, 1, .04], DARK),
            grp("upper", [tile("tile", 0, 0, .298, HULL)], at=[0, P/2, 0], repeat=lin(3, 2, 1, P, P)),
            tile("double", -P/2, -P, .298+P, HULL_L), tile("single", P, -P, .298, HULL)]
    # louvred tiles: a dark opening with tilted blades
    for i, (x, y) in enumerate(((-P, P), (P, 0))):
        hull += [box(f"vent{i}", [x, y, .087], [.19, .18, .05], DARK, mode="sub"),
                 grp(f"blades{i}", [box("blade", [0, 0, 0], [.2, .036, .012], HULL_L, rotate=[-35, 0, 0])], at=[x, y, .074], repeat=lin(ny=4, sy=.046))]
    metal = []
    # recessed tiles with a bar handle
    for i, (x, y) in enumerate(((0, 0), (P, -P))):
        hull.append(box(f"recess{i}", [x, y, .087], [.17, .12, .044], HULL_D, mode="sub", round=.08))
        metal += [box(f"grip{i}", [x, y, .083], [.13, .024, .014], STEEL, round=.3),
                  grp(f"posts{i}", [box("post", [.052, 0, 0], [.022, .024, .02], STEEL, mirror="x")], at=[x, y, .073])]
    metal += [grp("bolts", [head("b", [.112, .112, .089], .012, mirror="xy")], at=[0, P/2, 0], repeat=lin(3, 2, 1, P, P)),
              grp("bolts_double", [head("b", [.278, .112, .089], .012, mirror="xy")], at=[-P/2, -P, 0]),
              grp("bolts_single", [head("b", [.112, .112, .089], .012, mirror="xy")], at=[P, -P, 0])]
    write("panel_nine_tiles", "Nine-tile wall panel, 1 x 1 m, back flat on z = 0, mounts on a hull or bulkhead and tiles on all four sides. "
          "Dark frame slab; clipped bevelled tiles in three kinds (plain, louvred, recessed with a bar handle) and one double-width tile; corner bolts.",
          [L("Hull", hull, .55, .7), L("Metal", metal, .35, 1),
           L("Accent", [box("tag", [-P/2, -P, .088], [.1, .022, .008], ACCENT)], .6, .2)])


def wall_ribbed_kick():
    hull = [box("back", [0, 0, .0175], [1, 1, .035], DARK),
            grp("slats", [box("slat", [0, 0, 0], [1, .092, .016], HULL, rotate=[-32, 0, 0])], at=[0, .085, .056], repeat=lin(ny=5, sy=.128)),
            box("rails", [0, .466, .036], [1, .068, .07], HULL, mirror="y"),
            box("posts", [.48, 0, .042], [.04, .87, .08], HULL, mirror="x"),
            grp("rib", [box("web", [.175, 0, .055], [.09, .87, .09], HULL_L), box("cap", [.175, 0, .098], [.05, .87, .022], HULL_L, round=.12),
                        box("boss", [.175, .37, .064], [.116, .1, .1], HULL_L), box("chamf", [.175, .32, .118], [.14, .045, .045], HULL_L, mode="sub", rotate=[45, 0, 0])], mirror="x")]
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
          "Dark backing, five tilted louvre slats, two light ribs with head blocks, three sloped kick boxes with service lids.",
          [L("Hull", hull, .55, .7), L("Metal", bolts, .35, 1),
           L("Accent", [box("tag", [.052, -.405, .116], [.05, .016, .008], ACCENT)], .6, .2)])


def wall_window_octagon():
    def trimmed(g):     # clip_plate's bevel cutters are twice the plate long, which coarsens the size gate's grid
        for c in g["children"]:
            if c["name"] in ("bev_x", "bev_y"):
                i = 1 if c["name"] == "bev_x" else 0
                c["size"][i] *= .55
        return g
    ring = grp("ring", [trimmed(clip_plate("moulding", .64, .9, .045, .19, HULL_L, at=(0, 0, .06), bevel=.022)),
                        clip_plate("channel_out", .554, .814, .1, .155, HULL_D, at=(0, 0, .08), mode="sub"),
                        trimmed(clip_plate("inner_lip", .515, .775, .032, .14, HULL, at=(0, 0, .065), bevel=.012)),
                        seam("joint_top", [0, .42, .1], [.008, .14, .09], .006, mirror="y"),
                        seam("joint_side", [.29, 0, .1], [.14, .008, .09], .006, mirror="x")])
    hull = [box("slab", [0, 0, .035], [1, 1, .07], HULL),
            grp("bays", [box("bay", [.401, 0, .07], [.13, .262, .08], DARK)], repeat=lin(ny=3, sy=.296), mirror="x", mode="sub"),
            grp("bay_bars", [box("r", [.401, 0, .063], [.15, .03, .014], HULL_L, round=.15)], repeat=lin(ny=3, sy=.296), mirror="x"),
            box("caps", [.13, .464, .075], [.23, .036, .05], HULL_D, mirror="xy", mode="sub"),
            ring,
            clip_plate("opening", .44, .70, .17, .115, HULL_D, at=(0, 0, -.03), mode="sub")]
    frame = [box("gusset", [.262, .385, .068], [.16, .042, .026], HULL_L, rotate=[0, 0, -45], mirror="xy")]
    bolts = [bolt("corner", [.465, .465, .069], .014, mirror="xy"), bolt("side", [.297, .2, .104], .011, mirror="xy"),
             bolt("topb", [.09, .428, .104], .011, mirror="xy")]
    write("wall_window_octagon", "Wall module with an octagonal window opening, 1 x 1 m, back flat on z = 0, tiles on all four sides. "
          "Slab with three side bays a side holding a pipe and a cable behind bars; stepped octagon moulding with radial joints; light strips in the reveal.",
          [L("Hull", hull+frame, .55, .7),
           # short lengths, not one long cylinder: the size gate pads a long shape far past itself
           L("Metal", [cyl(f"pipe{i}", [.377, y, .046], .018, .27, STEEL, mirror="x") for i, y in enumerate((-.296, 0, .296))]+bolts, .35, 1),
           L("Rubber", [cyl(f"cable{i}", [.428, y, .044], .012, .27, RUBBER, mirror="x") for i, y in enumerate((-.296, 0, .296))], .8, 0),
           L("Light", [box("strip_side", [.219, 0, .04], [.01, .42, .014], LIGHT, mirror="x"),
                       box("strip_end", [0, .349, .04], [.19, .01, .014], LIGHT, mirror="y")], .4, 0),
           L("Accent", [box("tag", [0, -.425, .105], [.07, .016, .008], ACCENT)], .6, .2)])


def armour_hex():
    A = .48*math.cos(math.radians(30))
    p1, s1 = inlay("in_top", 90, .322, .2, .048, .09, "y")
    p2, s2 = inlay("in_diag", 30, .322, .2, .048, .09, "xy")
    rim = grp("rim", [hexa("plate", A, .022, .092, HULL), hex_bevel(A, .092, .052, HULL),
                      grp("corner_joints", [box("j", [0, 0, 0], [.011, .2, .08], DARK)], at=[0, 0, .08], rotate=[0, 0, 30], repeat=rad(6, .4, "z"), mode="seam", blend=.008)])
    face = grp("face", [hexa("plate", .26, .065, .106, HULL_L), hex_bevel(.26, .106, .012, HULL_L), step_line(.02, -.07, .025)])
    bolts = [bolt("side", [.232, 0, .105], .017, mirror="x"), bolt("diag", [.116, .2, .105], .017, mirror="xy")]
    write("armour_hex", "Hexagon armour plate, 0.96 m across the points, back flat on z = 0: bolts onto a hull, alone or in a cluster. "
          "Frame backing, bevelled rim split at the corners, dark groove, raised centre plate with one stepped line and six bolts, six bronze inlays.",
          [L("Frame", [hexa("backing", A-.012, 0, .03, FRAME)], .5, .8),
           L("Hull", [rim, hexa("well", .272, .07, .14, DARK, mode="sub"), p1, p2, face], .55, .7),
           L("Metal", [s1, s2]+bolts, .4, 1),
           L("Accent", [box("tag", [0, -.15, .108], [.08, .02, .008], ACCENT)], .6, .2)])


def panel_honeycomb():
    p, q = .2, 1/6                       # 5 cells across, 6 rows up: 2% off a regular hexagon, so it tiles 1 x 1
    apo, sy = .094, q/(p*3**.5/2)
    cell = lambda: [hexa("cell", apo, .032, .078, HULL_L, flat_top=False, sy=sy), hex_bevel(apo, .078, .022, HULL_L, turn=30)]
    dark, lit, bolted = [.2, 0], [-.1, q], [-.2, -2*q]
    tiles = grp("cells", [grp("even", cell(), repeat=lin(6, 4, 1, p, 2*q)), grp("odd", cell(), repeat=lin(5, 3, 1, p, 2*q)),
                          hexa("sunk", .068, .048, .11, DARK, flat_top=False, at=list(dark), mode="sub"),
                          hexa("socket", .05, .058, .11, DARK, flat_top=False, at=list(lit), mode="sub"),
                          box("clip", [0, 0, .05], [1, 1, .2], HULL, mode="intersect")])
    write("panel_honeycomb", "Honeycomb armour wall panel, exactly 1 x 1 m, back flat on z = 0, tiles on all four sides. "
          "Square backing; one bevelled hexagon in two offset grids clipped to the square; a sunk dark cell, a bolted cell and a lit cell.",
          [L("Frame", [box("backing", [0, 0, .02], [1, 1, .04], FRAME)], .5, .8), L("Hull", [tiles], .55, .7),
           L("Metal", [grp("bolts", [cyl("b", [0, 0, 0], .011, .012, STEEL, axis="z", round=.3)], at=bolted+[.08], repeat=rad(6, .052, "z"))], .35, 1),
           L("Light", [hexa("lamp", .038, .052, .068, LIGHT, flat_top=False, at=list(lit))], .4, 0),
           L("Accent", [box("tag", bolted+[.08], [.04, .016, .008], ACCENT)], .6, .2)])


def armour_trapezoid():
    H, wb, wt = .35, .48, .25
    t = math.atan2(wb-wt, 2*H); a = math.degrees(t)
    A = wb*math.cos(t) - H*math.sin(t)
    I = .128
    sides = lambda i: [(a, A-i, wb), (-36, .545-i, wb)]
    p1, s1 = inlay("in_top", 90, H-.092, .17, .042, .09)
    p2, s2 = inlay("in_bot", 270, H-.092, .3, .042, .09)
    p3, s3 = inlay("in_side", a, A-.092, .24, .042, .09, "x")
    corner = lambda y: (A-I - y*math.sin(t))/math.cos(t)
    joints = grp("corner_joints", [box("top_j", [wt-.04, H-.05, .08], [.18, .011, .08], DARK, rotate=[0, 0, 52], mirror="x"),
                                   box("bot_j", [wb-.11, -H+.08, .08], [.2, .011, .08], DARK, rotate=[0, 0, -36], mirror="x")], mode="seam", blend=.008)
    rim = trap("rim", H, .022, .092, .05, HULL, sides(0), [joints])
    well = trap("well", H-I+.012, .07, .14, 0, DARK, [(a, A-I+.012, .4)], mode="sub")
    fh = H-I
    face = trap("face", fh, .065, .106, .012, HULL_L, [(a, A-I, .3)], [step_line(-.03, -.11, -.055)])
    yt, yb = fh-.035, -fh+.035
    slots = grp("vents", [box("slot", [0, 0, 0], [.026, .09, .04], DARK, round=.3, mode="add")], at=[0, .055, .108], repeat=lin(5, 1, 1, .048, 0, 0), mode="sub")
    face["children"].append(slots)
    bolts = [head("top", [corner(yt)-.038, yt, .108], .016, mirror="x"), head("bot", [corner(yb)-.042, yb, .108], .016, mirror="x")]
    write("armour_trapezoid", "Trapezoid armour plate, 0.95 m wide at the foot, 0.5 at the head, 0.7 high, back flat on z = 0: bolts onto a hull or shoulder. "
          "Frame backing, bevelled rim with clipped lower corners, dark groove, raised centre plate with a vent row and one stepped line, bronze inlays.",
          [L("Frame", [trap("backing", H-.012, 0, .03, 0, FRAME, [(a, A-.012, wb), (-36, .533, wb)])], .5, .8),
           L("Hull", [rim, well, p1, p2, p3, face], .55, .7),
           L("Metal", [s1, s2, s3]+bolts, .4, 1),
           L("Accent", [box("tag", [0, .15, .108], [.08, .02, .008], ACCENT)], .6, .2)])


ALL = [panel_nine_tiles, wall_ribbed_kick, wall_window_octagon, armour_hex, panel_honeycomb, armour_trapezoid]
for f in ALL:
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
        f()
