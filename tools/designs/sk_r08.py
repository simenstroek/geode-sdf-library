"""Form-rule rework of batch 08 (sk_08.py): pressed/cast one-piece panels, soft shoulders, designed seam groups, no colour plates.
Writes the next candidate. Run: python tools/designs/sk_r08.py [name ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, grp, lin, rad, L
from scifi_kit import *
PANELS = ROOT / "scifi_kitbash/parts/panels"


def prims(x):
    return 1 + sum(prims(c) for c in x.get("children", []))


def write(ident, about, layers):
    d = PANELS / ident / "candidates"
    name = f"c{max([int(p.stem[1:]) for p in d.glob('c*.json')], default=0)+1:02d}"
    n = sum(prims(x) for l in layers for x in l["shapes"])
    print(ident, name, n, "primitives"); assert n <= 60
    (d / f"{name}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))


def soft(g, b, *names):
    """Give the named cutters (by prefix) of a group a blend: a soft edge between two planes that stay readable."""
    for c in g["children"]:
        if c["name"].startswith(names):
            c["blend"] = b
    return g


def at(a, r, z=0):
    return [round(r*math.cos(math.radians(a)), 4), round(r*math.sin(math.radians(a)), 4), z]


def hexa(n, apo, z0, z1, c, flat_top=True, sy=1, **k):
    d = 4*apo/3**.5
    turn = {"rotate": [90, 0, 30]} if flat_top else {"axis": "z"}
    return S("polygon", n, k.pop("at", [0, 0]) + [(z0+z1)/2], [d, z1-z0, d*sy], c, points=6, **turn, **k)


def hex_bevel(apo, z1, b, c, turn=0, **k):
    w = 3*b; o = w/(2*2**.5)
    if turn:
        k["rotate"] = [0, 0, turn]
    return grp("bevel", [box("b", [0, 0, 0], [apo*1.5, w, w], c, rotate=[45, 0, 0])], at=[0, 0, z1-b/2+o], repeat=rad(6, apo-b/2+o, "z"), mode="sub", **k)


def trap(n, H, z0, z1, b, c, sides, **k):
    h, zm = z1-z0, (z0+z1)/2
    wx = max(x for _, _, x in sides)
    kids = [box("core", [0, 0, zm], [2*wx, 2*H, h], c)]
    w = 3*b; o = w/(2*2**.5)
    if b:
        kids.append(box("bev_tb", [0, H-b/2+o, z1-b/2+o], [2*wx, w, w], c, rotate=[45, 0, 0], mirror="y", mode="sub"))
    for i, (a, apo, _) in enumerate(sides):
        length = .35 if i else 2.4*H
        mid = lambda d, z: at(a, d, z) if i else [round(d/math.cos(math.radians(a)), 4), 0, z]
        kids.append(box(f"side{i}", mid(apo+.12, zm), [.24, length, h+.1], c, rotate=[0, 0, a], mirror="x", mode="sub"))
        if b:
            kids.append(box(f"bev{i}", mid(apo-b/2+o, z1-b/2+o), [w, length, w], c, rotate=[0, 45, a], mirror="x", mode="sub"))
    return grp(n, kids, **k)


def pocket(n, a, r, l, w, z, mirror=None):
    """Pressed trapezoid pocket with a rib of the same skin standing in it. Returns (pocket, rib)."""
    def bar(nm, l, w, d, z, c, **k):
        q = w*2**.5
        return grp(nm, [box("s", [0, 0, 0], [w, l, d], c),
                        box("end", [w/2, l/2, 0], [q, q, .1], c, rotate=[0, 0, 45], mirror="y", mode="sub", blend=.006)],
                   at=at(a, r, z), rotate=[0, 0, a], **k)
    k = {"mirror": mirror} if mirror else {}
    return (bar(n+"_pocket", l+.03, w+.02, .024, z, HULL_D, mode="sub", blend=.008, **k),
            bar(n+"_rib", l-.03, w-.022, .02, z-.008, HULL, blend=.007, **k))


def hatch(n, x, y, w, h, ch, tab, c=DARK, depth=.006, z=(.09, .14)):
    """Seam group: a clipped-corner cover plus a latch tab (x, y, w, h), drawn as one line."""
    zm, d = (z[0]+z[1])/2, z[1]-z[0]
    tx, ty, tw, th = tab
    return grp(n, [clip_plate("cover", w, h, d, ch, c, at=(x, y, z[0])),
                   box("tab", [tx, ty, zm], [tw, th, d], c, round=.15)], mode="seam", blend=depth)


def head(n, p, r=.014, **k):
    return cyl(n, p, r, r, STEEL, axis="z", round=.3, **k)


def panel_nine_tiles():
    P = 1/3
    tile = lambda n, x, y, w, **k: soft(clip_plate(n, w, .298, .062, .04, HULL, at=(x, y, .025), bevel=.032, **k), .01, "clip", "bev")
    cast = [box("back", [0, 0, .02], [1, 1, .04], FRAME),
            grp("upper", [tile("tile", 0, 0, .298, blend=.012)], at=[0, P/2, 0], repeat=lin(3, 2, 1, P, P)),
            tile("double", -P/2, -P, .298+P, blend=.012), tile("single", P, -P, .298, blend=.012)]
    for i, (x, y) in enumerate(((-P, P), (P, 0))):
        cast += [box(f"vent{i}", [x, y, .087], [.19, .18, .05], DARK, mode="sub", round=.12, blend=.008),
                 grp(f"blades{i}", [box("blade", [0, 0, 0], [.2, .034, .012], HULL_L, rotate=[-35, 0, 0])], at=[x, y, .072], repeat=lin(ny=4, sy=.044))]
    metal = []
    for i, (x, y) in enumerate(((0, 0), (P, -P))):
        cast.append(box(f"recess{i}", [x, y, .087], [.18, .125, .044], HULL_D, mode="sub", round=.25, blend=.01))
        metal += [box(f"grip{i}", [x, y, .083], [.13, .022, .014], STEEL, round=.4),
                  grp(f"posts{i}", [box("post", [.052, 0, 0], [.022, .022, .02], STEEL, mirror="x")], at=[x, y, .073])]
    # the wide tile carries the access hatch; a stepped skin joint runs off the two upper right tiles
    cast.append(hatch("hatch_line", -P/2, -P, .46, .2, .04, (-P/2+.1, -P+.105, .12, .05), z=(.06, .12)))
    cast.append(grp("joint_line", [box("a", [P-.11, P+.1, .075], [.22, .32, .05], DARK),
                                   box("b", [P+.04, P+.16, .075], [.14, .28, .05], DARK, round=.2)], mode="seam", blend=.006))
    handle = [cyl("handle", [-P/2, -P-.035, .097], .011, .12, ACCENT, axis="x", round=.4),
              box("handle_posts", [.048, 0, .0], [.018, .022, .034], ACCENT, mirror="x", round=.2)]
    handle[1] = grp("hp", [handle[1]], at=[-P/2, -P-.035, .08])
    metal += [grp("bolts", [head("b", [.108, .108, .09], .012, mirror="xy")], at=[0, P/2, 0], repeat=lin(3, 2, 1, P, P)),
              grp("bolts_double", [head("b", [.274, .108, .09], .012, mirror="xy")], at=[-P/2, -P, 0]),
              grp("bolts_single", [head("b", [.108, .108, .09], .012, mirror="xy")], at=[P, -P, 0])]
    write("panel_nine_tiles", "Nine-tile wall panel, 1 x 1 m, back flat on z = 0, mounts on a hull or bulkhead and tiles on all four sides. "
          "One pressed skin: pillowed tiles rising from the plate in three kinds (plain, louvred, recessed with a bar handle), one wide tile "
          "with a latched access hatch, a stepped skin joint, corner bolts.",
          [L("Hull", [grp("pressing", cast)], .55, .7), L("Metal", metal, .35, 1), L("Accent", handle, .6, .2)])


def wall_ribbed_kick():
    rib = grp("rib", [box("web", [.175, 0, .055], [.09, .87, .09], HULL),
                      box("cap", [.175, 0, .098], [.046, .87, .024], HULL, round=.2, blend=.007),
                      box("boss", [.175, .37, .064], [.122, .1, .1], HULL, round=.1, blend=.012),
                      box("chamf", [.175, .32, .118], [.14, .045, .045], HULL, mode="sub", rotate=[45, 0, 0], blend=.008)], mirror="x", blend=.014)
    def kick(n, x, w, lid):
        kids = [box("body", [x, -.351, .058], [w, .168, .116], HULL, round=.08),
                box("slope", [x, -.262, .118], [w+.05, .09, .09], HULL, mode="sub", rotate=[45, 0, 0], blend=.01),
                box("toe", [x, -.438, .118], [w+.05, .034, .034], HULL, mode="sub", rotate=[45, 0, 0], blend=.008),
                box("grip", [x, -.358, .116], [w*.42, .034, .028], HULL_D, mode="sub", round=.4, blend=.007)]
        if lid:
            kids.append(hatch("lid_line", x, -.368, w-.05, .09, .022, (x, -.318, w*.34, .03), depth=.005, z=(.095, .14)))
        return grp(n, kids, blend=.012)
    feet = grp("foot", [box("f", [.175, -.35, .06], [.12, .17, .12], HULL, round=.08),
                        box("s", [.175, -.262, .12], [.15, .1, .1], HULL, mode="sub", rotate=[45, 0, 0], blend=.01)], mirror="x", blend=.012)
    cast = grp("casting", [box("back", [0, 0, .0175], [1, 1, .035], HULL_D),
                           box("rails", [0, .466, .036], [1, .068, .07], HULL, mirror="y", blend=.012),
                           box("posts", [.48, 0, .042], [.04, .87, .08], HULL, mirror="x", blend=.012),
                           rib, kick("kick_mid", 0, .25, True), grp("kick_side", [kick("k", .335, .21, True)], mirror="x", blend=.012), feet])
    slats = grp("slats", [box("slat", [0, 0, 0], [.94, .092, .016], HULL_L, rotate=[-32, 0, 0])], at=[0, .085, .056], repeat=lin(ny=5, sy=.128))
    handle = cyl("lever", [0, -.358, .112], .009, .075, ACCENT, axis="x", round=.4)
    bolts = [bolt("rail_bolts", [.42, .466, .069], .014, mirror="xy"), bolt("mid_bolts", [.085, .466, .069], .014, mirror="xy"),
             bolt("rib_bolts", [.175, .385, .112], .016, mirror="x"), bolt("foot_bolts", [.175, -.385, .118], .014, mirror="x")]
    write("wall_ribbed_kick", "Ribbed wall module, 1 x 1 m, back flat on z = 0; tiles on all four sides (same rail top and bottom, half posts at the sides). "
          "One casting (backing, rails, two ribs with head blocks, three sloped kick boxes with latched service lids) and five tilted louvre slats.",
          [L("Hull", [cast, slats], .55, .7), L("Metal", bolts, .35, 1), L("Accent", [handle], .6, .2)])


def wall_window_octagon():
    def trimmed(g):     # clip_plate's bevel cutters are twice the plate long, which coarsens the size gate's grid
        for c in g["children"]:
            if c["name"] in ("bev_x", "bev_y"):
                c["size"][1 if c["name"] == "bev_x" else 0] *= .55
        return g
    moulding = soft(trimmed(clip_plate("moulding", .64, .9, .05, .19, HULL, at=(0, 0, .058), bevel=.03, blend=.016)), .012, "clip", "bev")
    lip = soft(trimmed(clip_plate("inner_lip", .515, .775, .034, .14, HULL_L, at=(0, 0, .064), bevel=.014, blend=.006)), .016, "clip")
    ring = grp("casting", [
        box("slab", [0, 0, .035], [1, 1, .07], HULL),
        grp("bays", [box("bay", [.401, 0, .07], [.13, .262, .08], DARK, round=.2)], repeat=lin(ny=3, sy=.296), mirror="x", mode="sub", blend=.01),
        grp("bay_bars", [box("r", [.401, 0, .06], [.15, .032, .018], HULL, round=.3)], repeat=lin(ny=3, sy=.296), mirror="x", blend=.01),
        box("caps", [.13, .464, .075], [.23, .036, .05], HULL_D, mirror="xy", mode="sub", round=.4, blend=.008),
        moulding,
        soft(clip_plate("channel_out", .554, .814, .1, .155, HULL_D, at=(0, 0, .082), mode="sub", blend=.008), .016, "clip"),
        lip,
        box("gusset", [.262, .385, .068], [.16, .046, .028], HULL, rotate=[0, 0, -45], mirror="xy", round=.3, blend=.012),
        soft(clip_plate("opening", .44, .70, .17, .115, HULL_D, at=(0, 0, -.03), mode="sub", blend=.014), .035, "clip"),
        # two cast halves of the moulding: a jogged joint top and bottom, another each side
        grp("joint_ends", [box("a", [-.2, .42, .11], [.4, .16, .08], DARK), box("b", [.01, .456, .11], [.06, .088, .08], DARK, round=.2)],
            mirror="y", mode="seam", blend=.006),
        grp("joint_sides", [box("a", [.29, -.2, .11], [.16, .4, .08], DARK), box("b", [.318, .01, .11], [.1, .06, .08], DARK, round=.2)],
            mirror="x", mode="seam", blend=.006)])
    bolts = [bolt("corner", [.465, .465, .069], .014, mirror="xy"), bolt("side", [.297, .2, .106], .011, mirror="xy"),
             bolt("topb", [.09, .428, .106], .011, mirror="xy")]
    write("wall_window_octagon", "Wall module with an octagonal window opening, 1 x 1 m, back flat on z = 0, tiles on all four sides. "
          "One casting: slab with three side bays a side behind cast bars, a stepped octagon moulding with rounded opening, corner gussets and "
          "jogged casting joints; pipe and cable in the bays, lamps in the reveal.",
          [L("Hull", [ring], .55, .7),
           L("Metal", [cyl(f"pipe{i}", [.377, y, .046], .018, .27, STEEL, mirror="x") for i, y in enumerate((-.296, 0, .296))]+bolts, .35, 1),
           L("Rubber", [cyl(f"cable{i}", [.428, y, .044], .012, .27, RUBBER, mirror="x") for i, y in enumerate((-.296, 0, .296))], .8, 0),
           L("Light", [box("strip_side", [.219, 0, .04], [.012, .4, .014], LIGHT, mirror="x", round=.4),
                       box("strip_end", [0, .349, .04], [.18, .012, .014], LIGHT, mirror="y", round=.4)], .4, 0)])


def armour_hex():
    A = .48*math.cos(math.radians(30))
    p1, r1 = pocket("in_top", 90, .322, .2, .052, .092, "y")
    p2, r2 = pocket("in_diag", 30, .322, .2, .052, .092, "xy")
    rim = grp("rim", [hexa("plate", A, .022, .092, HULL), hex_bevel(A, .092, .05, HULL, blend=.012),
                      hexa("well", .274, .074, .14, HULL_D, mode="sub", blend=.008), p1, r1, p2, r2,
                      grp("corner_joints", [box("j", [0, 0, 0], [.011, .2, .08], DARK)], at=[0, 0, .08], rotate=[0, 0, 30], repeat=rad(6, .4, "z"), mode="seam", blend=.007)])
    face = grp("face", [hexa("plate", .262, .06, .108, HULL), hex_bevel(.262, .108, .028, HULL, blend=.009),
                        hatch("hatch_line", 0, -.025, .25, .17, .045, (.035, .07, .1, .07))], blend=.01)
    bolts = [bolt("side", [.228, 0, .106], .017, mirror="x"), bolt("diag", [.114, .197, .106], .017, mirror="xy"),
             bolt("hatch", [.085, -.07, .106], .012, mirror="x"), bolt("latch", [.035, .072, .106], .012)]
    write("armour_hex", "Hexagon armour plate, 0.96 m across the points, back flat on z = 0: bolts onto a hull, alone or in a cluster. "
          "Frame backing, one pressed skin: bevelled rim split at the corners with six ribbed pockets, raised centre field with a bolted hatch.",
          [L("Frame", [hexa("backing", A-.012, 0, .03, FRAME)], .5, .8),
           L("Hull", [grp("pressing", [rim, face])], .55, .7),
           L("Metal", bolts, .4, 1)])


def armour_trapezoid():
    H, wb, wt = .35, .48, .25
    t = math.atan2(wb-wt, 2*H); a = math.degrees(t)
    A = wb*math.cos(t) - H*math.sin(t)
    I = .128
    sides = lambda i: [(a, A-i, wb), (-36, .545-i, wb)]
    p1, r1 = pocket("in_top", 90, H-.092, .17, .046, .092)
    p2, r2 = pocket("in_bot", 270, H-.092, .3, .046, .092)
    p3, r3 = pocket("in_side", a, A-.092, .24, .046, .092, "x")
    corner = lambda y: (A-I - y*math.sin(t))/math.cos(t)
    joints = grp("corner_joints", [box("top_j", [wt-.04, H-.05, .08], [.18, .011, .08], DARK, rotate=[0, 0, 52], mirror="x"),
                                   box("bot_j", [wb-.11, -H+.08, .08], [.2, .011, .08], DARK, rotate=[0, 0, -36], mirror="x")], mode="seam", blend=.007)
    rim = soft(trap("rim", H, .022, .092, .048, HULL, sides(0)), .012, "bev", "side")
    rim["children"] += [soft(trap("well", H-I+.014, .074, .14, 0, HULL_D, [(a, A-I+.014, .4)], mode="sub", blend=.008), .012, "side"),
                        p1, r1, p2, r2, p3, r3, joints]
    fh = H-I
    face = soft(trap("face", fh, .06, .108, .028, HULL, [(a, A-I, .3)], blend=.01), .009, "bev", "side")
    face["children"] += [grp("vents", [box("slot", [0, 0, 0], [.028, .092, .04], DARK, round=.45)], at=[0, .055, .11], repeat=lin(5, 1, 1, .048, 0, 0), mode="sub", blend=.007),
                         hatch("hatch_line", 0, -.122, .27, .13, .035, (.05, -.2, .1, .09))]
    yt, yb = fh-.035, -fh+.04
    bolts = [head("top", [corner(yt)-.04, yt, .108], .016, mirror="x"), head("bot", [corner(yb)-.044, yb, .108], .016, mirror="x"),
             head("hatch", [.095, -.095, .108], .011, mirror="x")]
    write("armour_trapezoid", "Trapezoid armour plate, 0.95 m wide at the foot, 0.5 at the head, 0.7 high, back flat on z = 0: bolts onto a hull or shoulder. "
          "Frame backing, one pressed skin: bevelled rim with clipped lower corners and ribbed pockets, raised centre field with a vent row and a bolted hatch.",
          [L("Frame", [trap("backing", H-.012, 0, .03, 0, FRAME, [(a, A-.012, wb), (-36, .533, wb)])], .5, .8),
           L("Hull", [grp("pressing", [rim, face])], .55, .7),
           L("Metal", bolts, .4, 1)])


def panel_honeycomb():
    p, q = .2, 1/6                       # 5 cells across, 6 rows up: 2% off a regular hexagon, so it tiles 1 x 1
    apo, sy = .09, q/(p*3**.5/2)
    cell = lambda: [hexa("cell", apo, .032, .078, HULL, flat_top=False, sy=sy), hex_bevel(apo, .078, .024, HULL, turn=30, blend=.007)]
    dark, lit = [.2, 0], [-.1, q]
    hy = -2*q                            # the hatch takes the place of three cells in the lower row
    field = grp("pressing", [box("plate", [0, 0, .035], [1, 1, .02], HULL_D),
                             grp("even", cell(), repeat=lin(6, 4, 1, p, 2*q), blend=.009), grp("odd", cell(), repeat=lin(5, 3, 1, p, 2*q), blend=.009),
                             hexa("sunk", .066, .048, .11, DARK, flat_top=False, at=list(dark), mode="sub", blend=.008),
                             hexa("socket", .052, .058, .11, DARK, flat_top=False, at=list(lit), mode="sub", blend=.008),
                             soft(clip_plate("moat", .58, .21, .08, .075, HULL_D, at=(0, hy, .045), mode="sub", blend=.008), .02, "clip"),
                             soft(clip_plate("pad", .54, .174, .05, .06, HULL, at=(0, hy, .032), bevel=.022, blend=.009), .008, "clip", "bev"),
                             hatch("hatch_line", -.02, hy, .38, .104, .03, (.19, hy, .06, .05), z=(.06, .12)),
                             box("clip", [0, 0, .05], [1, 1, .2], HULL, mode="intersect")])
    handle = [cyl("handle", [-.02, hy, .1], .011, .13, ACCENT, axis="x", round=.4),
              grp("handle_posts", [box("post", [.052, 0, 0], [.018, .022, .026], ACCENT, mirror="x", round=.2)], at=[-.02, hy, .088])]
    write("panel_honeycomb", "Honeycomb armour wall panel, exactly 1 x 1 m, back flat on z = 0, tiles on all four sides. "
          "One pressing: bevelled hexagon cells rising from the plate, clipped to the square, with a sunk cell, a lit cell and a bolted "
          "access hatch with a handle in place of three cells.",
          [L("Frame", [box("backing", [0, 0, .0125], [1, 1, .025], FRAME)], .5, .8), L("Hull", [field], .55, .7),
           L("Metal", [grp("bolts", [head("b", [.215, .045, 0], .012, mirror="xy")], at=[0, hy, .083])], .35, 1),
           L("Light", [hexa("lamp", .038, .052, .068, LIGHT, flat_top=False, at=list(lit))], .4, 0),
           L("Accent", handle, .6, .2)])


ALL = [panel_nine_tiles, wall_ribbed_kick, wall_window_octagon, armour_hex, panel_honeycomb, armour_trapezoid]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
