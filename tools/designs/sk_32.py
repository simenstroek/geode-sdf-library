"""Batch SK32: seven 1 x 1 m wall panels (flat and curved). Back on z = 0 (curved: the y = +-.5 edges), facing +z, centred.
Run: python tools/designs/sk_32.py [type ...]   (writes the next free candidate; --over rewrites the newest one)"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, ball, grp, lin, L
from scifi_kit import *

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/panels"
LINE = "#4b5057"   # groove tone


def seams(n, kids, d=.006): return grp(n, kids, mode="seam", blend=d)
def pb(n, at, size, **k): return box(n, at, size, LINE, **k)
# The size gate samples a grid as wide as the added shapes' bounding spheres, and a shape's own repeat widens its sphere on every
# axis: one 1 x 1 box makes the grid too coarse to read 1.00 m, so long pieces are split and repeated as a group.
def row(shape): return grp(shape["name"]+"_row", [shape], repeat=shape.pop("repeat"))
def sheet_1m(n, z, c): return row(box(n, [0, 0, z/2], [.504, .504, z], c, repeat=lin(2, 2, 1, .498, .498)))
def tile(c, z=.5): return box("tile", [0, 0, 0], [1, 1, z], c, mode="intersect")


def brick():
    P, H = 1/3, .25
    def plate(n, x, y, count): return clip_plate(n, P-.014, H-.014, .062, .022, HULL, at=(x, y, .012), bevel=.014, repeat=lin(nx=count, sx=P))
    def screws(n, x, y, count): return grp(n, [bolt("s", [.125, 0, .074], r=.012, mirror="x")], at=[x, y, 0], repeat=lin(nx=count, sx=P))
    rows = [(-.375, 3), (-.125, 4), (.125, 3), (.375, 4)]
    plates = grp("plates", [plate(f"row{i}", 0, y, c) for i, (y, c) in enumerate(rows)] + [
        # one access lid per tile (sunk line with a 45 degree pair of corners) and one raised pad, both square to their brick
        seams("lid", [clip_plate("cut", .19, .15, .4, .035, LINE, at=(0, .125, -.1))]),
        box("pad", [-P/2, -.125, .076], [.17, .13, .012], HULL_L, round=.08), tile(HULL)])
    metal = [grp("screws", [screws(f"r{i}", 0, y, c) for i, (y, c) in enumerate(rows)] + [tile(STEEL)])]
    return ("Running-bond armour plates, 1 x 1 m, tiles both ways: four courses of bevelled, corner-clipped plates on a backing sheet, half plates at the "
            "sides completing across the joint, two screws each, one access lid and one raised pad. Mounts on a wall or hull by its flat back.",
            [L("Hull", [plates], .5, .6), L("Frame", [box("back", [0, 0, .01], [1, 1, .02], DARK)], .6, .7), L("Metal", metal, .35, 1)])


def chevron():
    P, half, g = 1/3, .245, .024
    A = math.degrees(math.atan(P/2/half))       # each arm rises half a pitch, so the pattern repeats exactly in 1 m
    ca, sa = math.cos(math.radians(A)), math.sin(math.radians(A))
    def vee(n, length, mid, h, z, depth, c, at_y, count, **kw):
        """V pointing down, apex at y = at_y on x = 0; `count` copies, P apart upward."""
        arm = [box(f"arm{i}", [u*ca, u*sa, z], [length/2+.01, h, depth], c, rotate=[0, 0, A]) for i, u in enumerate((mid-length/4, mid+length/4))]
        return grp(n, [grp("half", arm, mirror="x")], at=[0, at_y+(count-1)*P/2, 0], repeat=lin(ny=count, sy=P), **kw)
    # one slab per column with the gaps cut in (gap apexes on the tile edges): the plate the edge cuts is completed by the next tile
    middle = grp("middle", [row(box("slab", [0, 0, .05], [2*half, .336, .07], HULL, repeat=lin(ny=3, sy=P))),
                            vee("gaps", .32, .14, g, .065, .09, DARK, -.5, 4, mode="sub", blend=.009, chamfer=True),
                            grp("ribs", [vee("v", .24, .09, .07, .09, .018, HULL_L, -P, 3), box("ends", [0, 0, .1], [.36, 1, .1], HULL_L, mode="intersect")])])
    sides = grp("sides", [row(box("slab", [.3785, 0, .054], [.243, .336, .078], HULL, repeat=lin(ny=3, sy=P))),
                          box("gap", [.376, 0, .1], [.3, g, .12], DARK, mode="sub", blend=.012, chamfer=True, repeat=lin(ny=4, sy=P))], mirror="x")
    metal = [grp("screws", [grp("col", [bolt("s", [0, .10, .092], r=.014, mirror="y")], at=[.43, 0, 0], repeat=lin(ny=3, sy=P))], mirror="x")]
    return ("Chevron armour, 1 x 1 m, tiles upward and sideways: even V plates one third of a metre apart with one gap width, each with a raised V rib "
            "parallel to its edges, between two columns of chamfered side blocks. Mounts on a wall or hull by its flat back.",
            [L("Hull", [middle, sides], .5, .6), L("Frame", [sheet_1m("back", .022, DARK)], .6, .7), L("Metal", metal, .35, 1)])


def corrugated():
    t, d = .022, .062          # sheet, rib height
    ang = math.degrees(math.atan(.032/d))
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    q = .5**.5
    rib = [row(box("rib", [0, 0, t+d/2-.006], [.136, .254, d+.012], HULL, repeat=lin(ny=4, sy=.24))),
           box("flank", [.052+.03*c, 0, t+d/2+.03*s], [.06, 1.04, .09], HULL, mode="sub", rotate=[0, -ang, 0], mirror="x"),
           # the ribs ramp down to a flat flange at both ends
           box("ramp", [0, .466+.045*q, .053+.045*q], [.16, .09, .11], HULL, mode="sub", rotate=[45, 0, 0], mirror="y")]
    sheet = grp("pressing", [sheet_1m("sheet", t, HULL), grp("ribs", [grp("one", rib)], blend=.008, repeat=lin(nx=5, sx=.2)),
                             # one straight joint square across every rib and valley
                             seams("joint", [row(pb("upper", [0, .37, 0], [.36, .30, .22], repeat=lin(nx=3, sx=.34)))], .008),
                             tile(HULL)])
    # a raised cover wrapped over one rib: the rib's section 12 mm bigger, corners clipped at 45 degrees
    h = .012
    cover = grp("cover", [box("body", [0, 0, t+(d+h)/2-.003], [.18, .40, d+h+.006], HULL_L),
                          box("flank", [.052+h+.03*c, 0, t+d/2+.03*s], [.06, .5, .12], HULL_L, mode="sub", rotate=[0, -ang, 0], mirror="x"),
                          box("corners", [.1065+.05*q, .1065+.05*q, .06], [.4, .1, .2], HULL_L, mode="sub", rotate=[0, 0, -45], mirror="xy")], at=[.2, -.12, 0])
    metal = [bolt("end_bolts", [0, 0, t], r=.016, repeat=lin(4, 2, 1, .2, .92)),
             grp("cover_bolts", [bolt("b", [0, .09, t+d+h], r=.015, mirror="y")], at=[.2, -.12, 0])]
    return ("Pressed trapezoid-corrugated shield, 1 x 1 m, tiles both ways: five ribs that ramp down to a bolted flat flange at top and bottom, the side "
            "edges on a valley centre, one straight joint square across the ribs and a bolted cover wrapped over one rib. Mounts on a wall or hull by its flat back.",
            [L("Hull", [sheet, cover], .45, .6), L("Metal", metal, .35, 1)])


# ---- curved panels: a cylinder about x; the y = +-.5 edges lie on z = 0, the middle bulges by SAG ----
SAG = .065
R = (.25+SAG**2)/(2*SAG)
ZC = SAG-R
AMAX = math.degrees(math.asin(.5/R))

def shell(n, z0, z1, c, **k):
    """Curved layer from height z0 to z1 above the back surface, trimmed to the 1 x 1 m tile."""
    return grp(n, [cyl("outer", [0, 0, ZC], R+z1, 1.2, c, axis="x"), cyl("inner", [0, 0, ZC], R+z0, 1.4, c, axis="x", mode="sub"),
                   box("tile", [0, 0, .2], [1, 1, .6], c, mode="intersect")], **k)
def on_curve(n, a, kids, **k):
    """`kids` in a frame on the curve at angle a (degrees from the middle): local z = R + height is the surface."""
    return grp(n, [grp("turn", kids, rotate=[a, 0, 0])], at=[0, 0, ZC], **k)
def curve_note(s): return s + " Gently curved about the x axis (sag %.3f m); the top and bottom edges sit on z = 0." % SAG


def blocks():
    t, h = .022, .034
    rows = [AMAX/4*i for i in (-3, -1, 1, 3)]
    rh = R*math.radians(AMAX/2)-.016
    top = R+t+h
    cut = grp("cells", [on_curve(f"row{i}", a, [box("cell", [0, 0, R+.05], [.236, rh, .3], HULL, round=.03, repeat=lin(nx=4, sx=.25))]) for i, a in enumerate(rows)],
              mode="intersect")
    slots = [on_curve(f"slots{i}", a, [grp("block", [box("slot", [0, 0, top], [.013, rh-.05, .02], LINE, repeat=lin(nx=6, sx=.033))], repeat=lin(nx=4, sx=.25))])
             for i, a in enumerate(rows)]
    tiles = grp("blocks", [shell("field", t-.004, t+h, HULL_L), cut, grp("fine_grooves", slots, mode="sub")])
    return (curve_note("Curved ribbed tiles, 1 x 1 m: a 4 x 4 field of blocks on a sheet, rows along the axis, six fine grooves in each running square to it."),
            [L("Hull", [shell("sheet", 0, t, FRAME), tiles], .5, .6)])


def diamond():
    t, h, rim = .024, .022, .022
    w, hh = .25, R*math.radians(AMAX/2)          # 4 x 4 equal cells, the height measured along the curve
    A = math.degrees(math.atan2(hh, w)); length = math.hypot(w, hh)+.02
    cells = [on_curve(f"row{i}", AMAX/4*k, [row(grp(n, [box("rib", [0, 0, R+t], [length, .028, .2], HULL_L, rotate=[0, 0, a])], repeat=lin(nx=4, sx=w)))
                                           for n, a in (("up", A), ("down", -A))]) for i, k in enumerate((-3, -1, 1, 3))]
    edges = [on_curve(f"rim{i}", a, [box("end", [0, 0, R+t], [1.2, 2*rim, .2], HULL_L)]) for i, a in enumerate((-AMAX, AMAX))]
    ribs = grp("lattice", [shell("field", t-.006, t+h, HULL_L), grp("diagonals", cells+edges+[box("side", [.5, 0, .1], [2*rim, 1.2, .5], HULL_L, mirror="x")],
                                                                  mode="intersect")], blend=.006)
    bosses = [on_curve(f"boss{i}", AMAX*k, [cyl("boss", [x, 0, R+t+h], .03, .018, HULL_L, axis="z", round=.3, **kw)])
              for i, (k, x, kw) in enumerate(((0, 0, {}), (.5, .25, {"mirror": "x"}), (-.5, .25, {"mirror": "x"})))]
    return (curve_note("Curved sheet with a pressed-on diagonal lattice, 1 x 1 m, tiles: equal diamonds, four each way, an even rim on all four sides "
                       "and round bosses on five crossings."),
            [L("Hull", [shell("sheet", 0, t, HULL), ribs, *bosses], .45, .6)])


def mesh():
    t, h = .03, .02
    rows = [-AMAX*.48, AMAX*.48]
    bh = R*math.radians(AMAX*.96)-.04
    top = R+t+h
    cut = grp("bays", [on_curve(f"row{i}", a, [box("bay", [0, 0, R+.05], [.284, bh, .3], HULL, round=.03, repeat=lin(nx=3, sx=.314))]) for i, a in enumerate(rows)],
              mode="intersect")
    dimples = []
    for i, a in enumerate(rows):
        for j in range(8):
            off = (j-3.5)*.045
            dimples.append(on_curve(f"d{i}_{j}", a+math.degrees(-off/R), [grp("bay", [ball("dimple", [.011 if j % 2 else -.011, 0, top+.006], .032, FRAME,
                                                                                         repeat=lin(nx=5, sx=.044))], repeat=lin(nx=3, sx=.314))]))
    bays = grp("plates", [shell("field", t-.004, t+h, HULL_L), cut, grp("perforation", dimples, mode="sub")])
    screws = [on_curve(f"s{i}{j}", a+s*math.degrees((bh/2-.022)/R), [grp("bay", [cyl("head", [.117, 0, top+.003], .013, .012, STEEL, axis="z", round=.3, mirror="x")],
                                                                          repeat=lin(nx=3, sx=.314))])
              for i, a in enumerate(rows) for j, s in enumerate((-1, 1))]
    return (curve_note("Curved perforated panel, 1 x 1 m: six dimpled cover plates, three along the axis and two round the curve, each screwed to a framed sheet."),
            [L("Hull", [shell("frame", 0, t, HULL), bays], .5, .6), L("Metal", screws, .35, 1)])


def quilted():
    W, H, z, top = .232, .3093, .022, .1
    rx = (W*W/4+.034**2)/.068; ry = (H*H/4+.055**2)/.11
    pillow = [box("cell", [0, 0, .06], [W, H, .09], HULL),
              cyl("across", [0, 0, top-rx], rx, H+.01, HULL, axis="y", mode="intersect", blend=.006),
              cyl("along", [0, 0, top-ry], ry, W+.01, HULL, axis="x", mode="intersect", blend=.006)]
    quilt = [box("backing", [0, 0, z/2], [.99, .99, z], HULL, round=.1), grp("pillows", [grp("one", pillow)], blend=.008, repeat=lin(4, 3, 1, W, H))]
    cord = [cyl("side", [.483, .244, .026], .017, .49, HULL_L, axis="y", mirror="xy"), cyl("end", [.244, .483, .026], .017, .49, HULL_L, axis="x", mirror="xy"),
            ball("corner", [.483, .483, .026], .036, HULL_L, mirror="xy")]
    snaps = [cyl("snap", [0, 0, .06], .015, .02, STEEL, axis="z", round=.6, repeat=lin(3, 2, 1, W, H))]
    return ("Quilted insulation blanket, 1 x 1 m, tiles: 4 x 3 soft pillows with sewn creases, a snap fastener at each inner crossing and a piped cord "
            "round the edge. Mounts on a wall or hull by its flat back.",
            [L("Hull", quilt+[grp("piping", cord)], .9, 0), L("Metal", snaps, .35, 1)])


TYPES = {"panel_brick_plates": brick, "panel_chevron": chevron, "panel_corrugated": corrugated, "panel_curved_blocks": blocks,
         "panel_curved_diamond": diamond, "panel_curved_mesh": mesh, "panel_quilted": quilted}

if __name__ == "__main__":
    over = "--over" in sys.argv
    for name in [a for a in sys.argv[1:] if a != "--over"] or TYPES:
        about, layers = TYPES[name]()
        d = PARTS / name / "candidates"; d.mkdir(exist_ok=True)
        have = sorted(int(p.stem[1:]) for p in d.glob("c*.json"))
        n = have[-1] if over and have else (have[-1]+1 if have else 1)
        json.dump({"about": about, "layers": layers}, open(d / f"c{n:02}.json", "w"), indent=1)
        print(name, f"c{n:02}")
