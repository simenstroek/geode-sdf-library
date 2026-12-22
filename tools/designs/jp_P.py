"""Japanese set, batch P (stone-drop bay, loophole parapet, barred keep window, ishigaki corner).
python tools/designs/jp_P.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLASTER, TRIM, HOLE = "#e6dfcd", "#f0ebdd", "#4b463e"
DKW, AGW, PALE, IRON = "#5b3b28", "#8a6242", "#b58a5c", "#3b3f45"
TILE, TILE2 = "#6d7787", "#59626f"
ST, ST2, ST3, DKST, STL = "#9a9c94", "#8b8e86", "#7d8079", "#5f635f", "#aaaca2"


def span(n, x, y, z, c, **k):
    """Box from (lo, hi) per axis."""
    return box(n, [(a+b)/2 for a, b in (x, y, z)], [b-a for a, b in (x, y, z)], c, **k)


def tiled(n, W, L, ang, ridge, px, r, course=.14, mirror=None):
    """A straight tiled slope running from the ridge (y, z) down toward +z: pan-tile deck with course grooves, round rows with
    joints, end caps and pan lips at the eave. Half rows at x = +-W/2 so modules butt together."""
    nx = max(1, round(W/px)); p = W/nx; m = int(L/course)
    kids = [box("pan_deck", [0, -.03, L/2], [W, .06, L], TILE),
            box("pan_courses", [0, 0, L/2], [W+.2, .022, .018], TILE2, mode="sub", repeat=lin(1, 1, m, 0, 0, course)),
            grp("rows", [cyl("row", [0, .012, L/2], r, L, TILE2, axis="z")], repeat=lin(nx+1, 1, 1, p)),
            box("row_joints", [0, .05, L/2], [W+.2, .12, .006], "#444c58", mode="seam", blend=.011, repeat=lin(1, 1, m, 0, 0, course)),
            grp("end_caps", [cyl("cap", [0, .012, L], r*1.3, .05, TILE, axis="z", round=.15), cyl("boss", [0, .012, L+.025], r*.6, .03, TILE2, axis="z", round=.3)],
                repeat=lin(nx+1, 1, 1, p)),
            box("pan_lip", [0, -.04, L-.01], [p-2.1*r, .05, .05], TILE, repeat=lin(nx, 1, 1, p)),
            box("ends", [0, 0, L/2], [W, 1, 2*L], TILE, mode="intersect")]
    g = grp(n+"_slope", kids, at=[0, ridge[0], ridge[1]], rotate=[ang, 0, 0])
    return grp(n, [g], mirror=mirror) if mirror else g


def framed(n, x, y, w, h, z0, z1, t, c, **k):
    """A moulded rectangular frame: a block with its middle cut out."""
    return grp(n, [box("outer", [0, 0, (z0+z1)/2], [w+2*t, h+2*t, z1-z0], c, round=.08),
                   box("inner", [0, 0, (z0+z1)/2], [w, h, z1-z0+.3], c, mode="sub")], at=[x, y, 0], **k)


def castle_ishiotoshi():
    zf = -.25
    W = (-.8, .8)
    through = lambda: [span("window_through", (-.55, .55), (1.46, 1.9), (-.7, 1), HOLE, mode="sub"),
                       span("hatch_through", (-.5, .5), (.6, 1.16), (-.7, zf+.3), HOLE, mode="sub")]
    body = [span("panel", (-1, 1), (0, 2.5), (-.5, zf), PLASTER),
            span("head_band", (-1, 1), (2.38, 2.5), (zf-.02, zf+.07), TRIM, round=.15),
            span("foot_band", (-1, 1), (0, .14), (zf-.02, zf+.05), TRIM, round=.1)]
    skirt = grp("Skirt", [span("block", W, (.45, 1.32), (zf-.02, zf+.72), PLASTER),
                          cyl("flare", [0, 1.378, 1.338], 1.27, 2.4, PLASTER, axis="x", mode="sub"),
                          span("chute", (-.68, .68), (.3, .66), (zf+.04, zf+.5), HOLE, mode="sub"),
                          span("loop_front", (-.06, .06), (.72, .94), (zf+.12, 1), HOLE, mode="sub", repeat=lin(2, 1, 1, .66)),
                          span("loop_side", (.66, 1), (.72, .94), (-.14, -.04), HOLE, mode="sub", mirror="x")])
    edges = grp("Loop_edges", [box("plate", [0, .83, .3], [.22, .32, .6], TRIM, repeat=lin(2, 1, 1, .66)),
                               cyl("surface", [0, 1.378, 1.338], 1.245, 2.4, TRIM, axis="x", mode="sub"),
                               box("hole", [0, .83, .3], [.12, .22, 1.4], TRIM, mode="sub", repeat=lin(2, 1, 1, .66))], at=[-.0, 0, 0])
    side_edge = grp("Side_edge", [span("outer", (.78, .825), (.67, .99), (-.19, .01), TRIM, round=.1),
                                  span("inner", (.7, .9), (.72, .94), (-.14, -.04), TRIM, mode="sub")], mirror="x")
    bay = grp("Bay", [span("block", W, (1.3, 2.17), (zf-.02, zf+.3), PLASTER),
                      span("opening", (-.55, .55), (1.46, 1.9), (zf-.06, 1), HOLE, mode="sub")])
    body += [skirt, edges, side_edge, bay, span("waist", (-.84, .84), (1.25, 1.35), (zf-.02, zf+.34), TRIM, round=.2),
             *through(),
             grp("bars", [box("bar", [0, 0, 0], [.07, .48, .07], TRIM, rotate=[0, 45, 0])], at=[0, 1.68, -.03], repeat=lin(5, 1, 1, .19))]
    zb = (-.512, -.47)
    wood = [span("sill", (-.66, .66), (1.39, 1.47), (0, .11), DKW, round=.1),
            span("lintel", (-.66, .66), (1.89, 1.97), (0, .11), DKW, round=.1),
            span("jamb", (.54, .62), (1.43, 1.92), (0, .09), DKW, mirror="x"),
            span("plate", (-.86, .86), (1.97, 2.05), (.02, .11), DKW),
            span("rafter", (-.04, .04), (2.02, 2.09), (0, .18), AGW, repeat=lin(7, 1, 1, .26)),
            # the tower side: timber frame round the plaster panels and the two openings
            grp("Rear_frame", [span("post", (.9, 1.0), (0, 2.5), zb, DKW, mirror="x"),
                               span("stud", (.5, .6), (.04, 2.46), zb, DKW, mirror="x"),
                               span("rail", (-.95, .95), (0, .1), zb, AGW),
                               span("sill_hatch", (-.95, .95), (.52, .61), zb, AGW),
                               span("head_hatch", (-.95, .95), (1.16, 1.27), zb, AGW),
                               span("sill_window", (-.95, .95), (1.37, 1.46), zb, AGW),
                               span("head_window", (-.95, .95), (1.9, 2.0), zb, AGW),
                               span("top_beam", (-.95, .95), (2.4, 2.5), zb, AGW)]),
            # floor of the chute: planks at the back, an open slot, the lip frame with the joist ends showing
            span("floor_back", (-.8, .8), (.39, .45), (zf, -.02), PALE),
            span("lip_beam", (-.88, .88), (.37, .48), (.38, .5), DKW, round=.1),
            span("lip_side", (.77, .89), (.37, .48), (zf, .5), DKW, mirror="x", round=.1),
            span("joist_end", (-.05, .05), (.39, .46), (.47, .56), PALE, repeat=lin(6, 1, 1, .25)),
            grp("Drop_boards", [box("leaf", [0, -.13, 0], [.46, .28, .035], AGW),
                                box("leaf_joint", [0, -.13, 0], [.006, .4, .2], DKW, mode="seam", blend=.012, repeat=lin(2, 1, 1, .15)),
                                box("ledge", [0, -.21, .028], [.42, .05, .025], DKW),
                                cyl("hinge", [0, 0, 0], .025, .36, IRON, axis="x")], at=[.25, .38, .39], rotate=[-28, 0, 0], mirror="x"),
            grp("Bracket", [span("arm", (.56, .7), (.24, .38), (zf, .56), AGW, round=.1),
                            cyl("scoop", [.63, .22, .56], .11, .3, AGW, axis="x", mode="sub"),
                            cyl("scroll", [.63, .275, .515], .045, .16, DKW, axis="x", round=.2)], mirror="x"),
            S("cylinder", "brace", [.63, .19, -.07], [.11, .48, .11], AGW, rotate=[50, 0, 0], mirror="x"),
            span("shoe", (.54, .72), (0, .2), (zf-.02, zf+.07), DKW, mirror="x"),
            grp("Nail_covers", [cyl("plate", [0, .425, .505], .038, .02, IRON, axis="z", round=.2), ball("boss", [0, .425, .517], .032, IRON)], repeat=lin(6, 1, 1, .31))]
    tile = [tiled("Hood", 1.8, .58, 26.6, (2.36, zf), .225, .045),
            span("ridge_course", (-.92, .92), (2.31, 2.4), (zf-.02, zf+.09), TILE2, round=.2),
            cyl("ridge_roll", [0, 2.405, zf+.035], .045, 1.86, TILE, axis="x", round=.2)]
    about = ("Ishiotoshi bay, 2 m module; mounts by the back of the panel. Mass: wall panel, projecting upper bay, skirt. Cut: skirt front scooped by one large "
             "cylinder, chute hollowed from below, loopholes with plaster edges, window and hatch through to the tower side. Rear: timber frame and plaster panels. "
             "Floor: open slot with two hinged drop-boards. Carried on two carved timber arms with braces; tiled hood with ridge course against the wall.")
    return about, [L("Plaster", body, .9), L("Wood", wood, .75), L("Tile", tile, .6)]


def castle_loophole_wall():
    W = 3.0
    zs = .3
    JT = dict(mode="seam", blend=.022, chamfer=True)
    def head(n, x, y0, y1, tilt): return box(n, [x, (y0+y1)/2, 0], [.006, y1-y0+.02, 1], DKST, rotate=[0, 0, tilt])
    stone = [span("footing", (-1.5, 1.5), (0, .46), (-zs, zs), ST),
             box("batter", [0, .3, .43], [3.4, .9, .2], ST, rotate=[-12, 0, 0], mode="sub", mirror="z"),
             grp("joints", [box("bed", [0, .25, 0], [3.4, .006, 1], DKST, rotate=[0, 0, .6]),
                            head("l1", -1.02, 0, .24, 8), head("l2", -.55, 0, .25, -5), head("l3", .28, 0, .25, 10), head("l4", .72, 0, .26, -7),
                            head("u1", -1.22, .24, .46, -9), head("u2", -.38, .25, .46, 7), head("u3", .02, .25, .46, -12), head("u4", .95, .26, .46, 6),
                            box("end_head", [1.5, .12, .04], [.3, .25, .006], DKST, mirror="x"),
                            box("end_head_top", [1.5, .36, -.08], [.3, .22, .006], DKST, mirror="x")], **JT)]
    PX = (-1.125, -.375, .375, 1.125)
    y = 1.08
    def tri(n, x, r, z0, z1, c, **k):
        return grp(n, [S("polygon", "tri", [0, 0, 0], [2*r, z1-z0, 2*r], c, axis="z", points=3)], at=[x, y-r*.2, (z0+z1)/2], rotate=[0, 0, 180], **k)
    def ports(n, g, z0, z1, c, **k):
        return grp(n, [tri("triangle", PX[0], .17+g*1.4, z0, z1, c),
                       cyl("round", [PX[1], y, (z0+z1)/2], .12+g, z1-z0, c, axis="z"),
                       span("square", (PX[2]-.11-g, PX[2]+.11+g), (y-.11-g, y+.11+g), (z0, z1), c),
                       span("slot", (PX[3]-.07-g, PX[3]+.07+g), (y-.2-g, y+.2+g), (z0, z1), c)], **k)
    CLAY, BAMBOO = "#9c7a50", "#c2ae68"
    cr = lambda n, x, y_, l, a: box(n, [x, y_, .2], [.006, l, .05], "#8d877b", rotate=[0, 0, a])
    plaster = [span("wall", (-1.5, 1.5), (.44, 1.66), (-.2, .2), PLASTER),
               ports("Frames", .06, -.02, .235, TRIM),
               ports("Splays", .085, -.6, -.11, "#bdb6a5", mode="sub"),
               ports("Bores", 0, -.6, .6, HOLE, mode="sub"),
               # one patch where the plaster has fallen: clay ground, bamboo lath
               grp("Fallen", [span("a", (.61, .9), (.8, 1.16), (.155, .4), CLAY),
                              box("b", [.83, 1.17, .28], [.17, .17, .25], CLAY, rotate=[0, 0, 38]),
                              box("c", [.66, .83, .28], [.14, .14, .25], CLAY, rotate=[0, 0, 25])], mode="sub"),
               box("lath_up", [.755, .99, .163], [.022, .34, .018], BAMBOO, repeat=lin(4, 1, 1, .072)),
               box("lath_across", [.755, .99, .174], [.29, .022, .014], BAMBOO, repeat=lin(1, 3, 1, 0, .115)),
               grp("cracks", [cr("a1", -.74, 1.3, .2, 24), cr("a2", -.765, 1.16, .13, -18), cr("a3", -.74, 1.05, .12, 30),
                              cr("b1", .02, .86, .16, -32), cr("b2", .075, .74, .13, -8)], mode="seam", blend=.009, chamfer=True),
               span("line_low", (-1.5, 1.5), (.68, .73), (-.218, .218), TRIM, round=.3),
               span("line_high", (-1.5, 1.5), (1.38, 1.43), (-.218, .218), TRIM, round=.3),
               span("foot_band", (-1.5, 1.5), (.44, .56), (-.235, .235), TRIM, round=.15),
               span("cornice_low", (-1.5, 1.5), (1.5, 1.6), (-.235, .235), TRIM, round=.2),
               span("cornice_high", (-1.5, 1.5), (1.58, 1.69), (-.27, .27), TRIM, round=.2),
               grp("gable_core", [span("core", (-1.5, 1.5), (1.66, 1.94), (-.27, .27), PLASTER),
                                  grp("pitch", [grp("cut", [box("above", [0, .46, .2], [3.4, 1, 1.4], PLASTER)], at=[0, 1.97, 0], rotate=[30.8, 0, 0])], mirror="z", mode="sub")])]
    DKT = AGW
    wood = [grp("Back_props", [span("post", (.66, .84), (.08, 1.34), (-.8, -.64), DKW, round=.1),
                               span("tie", (.705, .795), (.98, 1.1), (-.86, -.18), DKT),
                               S("cylinder", "brace", [.75, .72, -.43], [.09, .62, .09], DKT, rotate=[-43, 0, 0]),
                               box("wedge", [.75, 1.125, -.83], [.11, .09, .05], PALE, rotate=[18, 0, 0]),
                               cyl("peg", [.75, 1.04, -.72], .022, .24, PALE, axis="x"),
                               box("cap", [.75, 1.36, -.72], [.22, .06, .2], DKW, cone=.35)], mirror="x"),
            span("walk_board", (-1.5, 1.5), (1.1, 1.15), (-.56, -.27), PALE),
            box("board_joint", [0, 1.13, -.415], [3.4, .2, .006], DKW, mode="seam", blend=.012)]
    stone.append(span("post_foot", (.58, .92), (0, .13), (-.89, -.55), ST3, round=.25, mirror="x"))
    tile = [tiled("Coping", W, .49, 30.8, (1.97, 0), .25, .047, mirror="z"),
            span("ridge_low", (-1.5, 1.5), (1.9, 2.0), (-.1, .1), TILE2, round=.15),
            span("ridge_mid", (-1.5, 1.5), (1.99, 2.035), (-.12, .12), TILE, round=.3),
            cyl("ridge_roll", [0, 2.06, 0], .062, W, TILE2, axis="x", round=.1),
            box("ridge_joint", [0, 2.06, 0], [.008, .14, .3], "#454d59", mode="seam", blend=.012, repeat=lin(8, 1, 1, .36)),
            cyl("ridge_end", [1.475, 2.02, 0], .105, .05, TILE, axis="x", round=.2, mirror="x")]
    about = ("Dobei parapet, 3 m module, ends flush. Mass: plaster slab on a battered footing of two courses of unequal stones, joints wrapping the ends. Cut: four gun ports "
             "through raised frames, one fallen patch showing clay and bamboo lath, cracks. Added: moulded lines and cornice, tiled coping ridge to eave, timber back posts "
             "with braces, wedges and pegs on stone feet, carrying a walking board.")
    return about, [L("Stone", stone, .92), L("Plaster", plaster, .9), L("Wood", wood, .75), L("Tile", tile, .6)]


def castle_window_barred():
    Y0, Y1 = .76, 1.54
    def opening(n, g, z0, z1, c): return span(n, (-.6-g, .6+g), (Y0-g, Y1+g), (z0, z1), c, mode="sub")
    plaster = [span("wall", (-1, 1), (0, 2.5), (-.2, .2), PLASTER),
               framed("frame_outer", 0, (Y0+Y1)/2, 1.34, .92, .15, .245, .1, TRIM),
               framed("frame_inner", 0, (Y0+Y1)/2, 1.22, .8, .15, .285, .06, TRIM),
               opening("hole", 0, -1, 1, "#8d877b"),
               framed("loop_frame", .5, .34, .12, .14, .15, .235, .055, TRIM, mirror="x"),
               span("loop", (.44, .56), (.27, .41), (-1, 1), HOLE, mode="sub", mirror="x"),
               span("skirt", (-1, 1), (0, .14), (-.235, .235), TRIM, round=.15),
               span("waist", (-1, 1), (.54, .62), (-.23, .24), TRIM, round=.25),
               span("band_low", (-1, 1), (1.83, 1.93), (-.23, .24), TRIM, round=.25),
               span("top_band", (-1, 1), (2.38, 2.5), (-.25, .25), TRIM, round=.15),
               grp("bars", [box("bar", [0, 0, 0], [.1, .84, .1], TRIM, rotate=[0, 45, 0])], at=[0, (Y0+Y1)/2, .03], repeat=lin(5, 1, 1, .215)),
               span("tie", (-.62, .62), (1.02, 1.08), (.05, .115), "#d8d2c1")]
    A, H, Ln, HZ = 66, 1.87, .56, .34
    a = math.radians(A)
    def at(s_, off=0): return (H-s_*math.cos(a)+off*math.sin(a), HZ+s_*math.sin(a)+off*math.cos(a))
    leaf = grp("Shutter", [span("leaf", (-.7, .7), (-Ln, 0), (-.028, .028), AGW),
                           box("plank_joint", [0, -Ln/2, 0], [.006, Ln+.2, .2], DKW, mode="seam", blend=.015, chamfer=True, repeat=lin(6, 1, 1, .2)),
                           span("batten", (-.72, .72), (-Ln, -Ln+.07), (-.04, .05), DKW, round=.1),
                           span("end_frame", (.66, .73), (-Ln, 0), (-.04, .045), DKW, mirror="x"),
                           grp("Strap", [span("strap", (-.028, .028), (-.4, .02), (.02, .045), IRON),
                                         box("point", [0, -.4, .0325], [.052, .052, .025], IRON, rotate=[0, 0, 45]),
                                         ball("rivet", [0, -.1, .045], .035, IRON, repeat=lin(1, 3, 1, 0, .11))], at=[.42, 0, 0], mirror="x"),
                           grp("ring", [cyl("o", [0, 0, 0], .065, .018, IRON, axis="z"), cyl("i", [0, 0, 0], .042, .1, IRON, axis="z", mode="sub")], at=[0, -Ln+.04, .065]),
                           cyl("ring_eye", [0, -Ln+.11, .055], .022, .04, IRON, axis="z")],
               at=[0, H, HZ], rotate=[-A, 0, 0])
    py, pz = at(.45, -.03)
    wood = [leaf,
            cyl("hinge_bar", [0, H, HZ], .032, 1.5, IRON, axis="x", round=.2),
            span("hanger", (.56, .64), (H-.04, H+.04), (.2, HZ), IRON, mirror="x"),
            span("sill", (-.7, .7), (.69, .77), (.14, .34), DKW, round=.15),
            {"name": "prop", "brush": "cylinder", "from": [.55, .75, .31], "to": [.55, round(py, 3), round(pz, 3)], "radius": .022, "color": PALE, "blend": 0, "mirror": "x"},
            {"name": "stay_hook", "brush": "cylinder", "from": [.55, round(py-.1, 3), round(pz-.02, 3)], "to": [.55, round(py+.01, 3), round(pz+.01, 3)], "radius": .034, "color": IRON, "blend": 0, "mirror": "x"},
            grp("nail_covers", [S("polygon", "plate", [.72, .73, .252], [.085, .03, .085], IRON, axis="z", points=6, round=.2), ball("boss", [.72, .73, .268], .038, IRON),
                                S("polygon", "plate_top", [.72, 1.57, .252], [.085, .03, .085], IRON, axis="z", points=6, round=.2), ball("boss_top", [.72, 1.57, .268], .038, IRON)], mirror="x"),
            span("hood_bracket", (.78, .86), (2.05, 2.17), (.19, .4), DKW, mirror="x"),
            span("hood_plate", (-.93, .93), (2.11, 2.17), (.19, .42), DKW),
            span("in_lintel", (-.8, .8), (Y1, Y1+.11), (-.25, -.17), AGW),
            span("in_sill", (-.8, .8), (Y0-.1, Y0), (-.27, -.17), AGW),
            span("in_jamb", (.6, .7), (Y0-.04, Y1+.04), (-.235, -.17), AGW, mirror="x")]
    tile = [tiled("Hood", 1.94, .37, 27, (2.36, .19), .194, .035, course=.12),
            span("ridge_course", (-.98, .98), (2.32, 2.39), (.17, .27), TILE2, round=.25)]
    about = ("Barred keep window bay, 2 m module, ends flush, 0.4 m wall. Mass: one plaster slab. Cut: window and two loopholes through raised frames (window frame in two steps). "
             "Repeats: square bars on the diagonal with a tie, planks, rivets. Small top-hung plank shutter on iron straps with ring pull, propped with hooked stays, under a tiled hood.")
    return about, [L("Plaster", plaster, .9), L("Wood", wood, .75), L("Tile", tile, .6)]


# the straight segment's profile: fan curve from z 1.25 at the foot to vertical at z 0.15 on top
H, ZB, BATTER, TOPY = 5.0, 1.25, 1.1, 4.47
RAD = (H*H+BATTER*BATTER)/(2*BATTER)


def face(y):
    return ZB-BATTER+RAD-math.sqrt(RAD*RAD-(y-H)**2)


def fans(n, proud, c, **k):
    """Cutters for both battered faces (+z and +x)."""
    d = ZB-BATTER+RAD+proud
    return [{"name": f"{n}_{ax}", "brush": "cylinder", "from": [a[0], H, a[1]], "to": [b[0], H, b[1]], "radius": round(RAD, 3), "color": c, "blend": 0, "mode": "sub", **k}
            for ax, a, b in (("z", (-6, d), (6, d)), ("x", (d, -6), (d, 6)))]


def wall_ishigaki_corner():
    COLS = ["#9d988c", "#aba596", "#8e8a80", "#a39b8a"]
    DARK, Q = "#77746c", "#bcb9aa"
    def rock(n, x, y, w, h, sides, spin, proud, col):
        """One faceted boulder: a tapered n-gon prism laid into the battered face."""
        tilt = math.degrees(math.atan((face(y)-face(y+.05))/.05))
        D = .5
        z = face(y)+proud-D/2*math.cos(math.radians(tilt))
        b = S("polygon" if sides else "cube", n, [x, y, z], [w, D, h], col, points=sides or 4, rotate=[round(90-tilt, 2), 0, spin], cone=.32, round=.12)
        if not sides: del b["points"]
        return b
    # (u, y, width, height, sides (0: a squared block), spin, proud, colour); u runs toward the arris
    faces = (
        [(-1.1, .4, .95, .85, 6, 8, .03, 0), (-.3, .36, .85, .78, 0, -7, -.02, 1), (.45, .42, .9, .9, 7, 20, .02, 2),
         (-.95, 1.22, 1.0, .9, 0, 9, .0, 3), (-.08, 1.15, .92, .86, 6, -14, .05, 0), (.6, 1.28, .7, .8, 5, 12, -.01, 1),
         (-1.15, 2.05, .78, .9, 5, -10, .04, 2), (-.42, 2.02, .86, .96, 7, 5, .0, 1), (.25, 2.1, .7, .8, 0, 12, .02, 3),
         (-.92, 2.9, .96, .84, 6, 17, .0, 0), (-.1, 2.92, .84, .82, 0, -9, .04, 2),
         (-1.1, 3.68, .8, .86, 0, -6, .02, 3), (-.4, 3.72, .85, .9, 6, -18, .0, 1), (-.95, 4.28, .75, .5, 0, 3, .03, 0), (-.25, 4.3, .7, .48, 6, 25, .0, 2)],
        [(-1.0, .45, 1.1, .92, 0, -8, .02, 1), (-.05, .38, .95, .8, 6, 15, .03, 3), (.65, .45, .7, .88, 5, -20, -.01, 0),
         (-1.12, 1.3, .75, .86, 6, -16, .0, 0), (-.4, 1.28, .92, .95, 7, 8, .05, 2), (.4, 1.18, .86, .78, 0, 7, .0, 1),
         (-.9, 2.1, 1.02, .9, 0, 10, .02, 1), (-.02, 2.08, .88, .84, 6, -6, -.01, 0),
         (-1.1, 2.92, .8, .88, 7, 12, .04, 3), (-.38, 2.9, .84, .8, 0, -12, .0, 2), (.18, 2.82, .55, .7, 5, 9, .02, 1),
         (-.9, 3.7, .98, .85, 6, 22, .0, 0), (-.1, 3.68, .75, .8, 0, 8, .03, 3), (-.85, 4.3, .9, .5, 0, -4, .0, 2), (-.1, 4.3, .65, .46, 5, 14, .02, 0)])
    wedges = ([(-.7, .8, .3, .26, 5, 10), (-.52, 3.3, .3, .24, 5, -25)],
              [(.3, .8, .28, .3, 6, -12), (-.5, 1.72, .3, .24, 5, 35), (-.7, 3.3, .28, .28, 5, 5)])
    groups = []
    for turned, (rocks, small) in enumerate(zip(faces, wedges)):
        kids = []
        for i, (u, y, w, h, sides, spin, proud, c) in enumerate(rocks):
            u = min(u, face(y+h/2)-.25-w/2) if u > -.3 else u
            kids.append(rock(f"rock{i}", -u if turned else u, y, w, h, sides, -spin if turned else spin, proud-(.07 if u > -.45 else 0), COLS[c]))
        kids += [rock(f"wedge{i}", -u if turned else u, y, w, h, sides, spin, -.04, COLS[(i+1) % 4]) for i, (u, y, w, h, sides, spin) in enumerate(small)]
        g = grp("Face_x" if turned else "Face_z", kids)
        groups.append(grp("Turned", [g], rotate=[0, 90, 0]) if turned else g)
    infill = grp("Boulders", groups+[span("ground", (-3, 3), (-1, 0), (-3, 3), DARK, mode="sub"),
                                     span("flush_x", (-3, -ZB), (-1, 6), (-3, 3), DARK, mode="sub"),
                                     span("flush_z", (-3, 3), (-1, 6), (-3, -ZB), DARK, mode="sub")])
    core = grp("Core", [span("mass", (-ZB, 1.6), (0, TOPY), (-ZB, 1.6), DARK), *fans("fan", -.17, DARK)])
    # sangi-zumi: long stones laid alternately along one face and the other, each pillowed and set out a little differently
    rows = [0, .68, 1.3, 1.94, 2.55, 3.18, 3.82, TOPY]
    proud = [.06, .1, .07, .11, .06, .09, .07]
    quoins = []
    for k in range(7):
        ya, yb = rows[k]+(.02 if k else 0), rows[k+1]-.02
        long_, short = 1.38-.03*k, .6-.008*k
        lz, lx = (long_, short) if k % 2 == 0 else (short, long_)
        x0, z0 = max(-ZB, face(ya)-lz), max(-ZB, face(ya)-lx)
        kids = [span("stone", (x0, 1.7), (ya, yb), (z0, 1.7), Q, round=.18)]+fans("trim", proud[k], Q, blend=.055)
        quoins.append(grp(f"quoin{k}", kids))
    # chips off the arris and two rows of chisel marks
    for k, y, d in ((1, 1.28, .17), (4, 3.15, .17)):
        a = face(y)+proud[k]
        quoins[k]["children"].append(box("chip", [a, y, a], [d, d*.8, d], "#cac7b8", mode="sub", rotate=[35, 45, 25]))
    for k, y, turned in ((0, .42, False), (2, 1.66, True)):
        z = face(y)+proud[k]; u = face(y)-.75
        at_ = [z, y, u] if turned else [u, y, z]
        quoins[k]["children"].append(grp("tool_marks", [box("mark", [0, 0, 0], [.07, .2, .025] if turned else [.025, .2, .07], "#86837a", rotate=[35, 0, 0] if turned else [0, 0, -35])],
                                         at=at_, mode="sub", repeat=lin(1, 1, 7, 0, 0, .085) if turned else lin(7, 1, 1, .085)))
    top_o = face(H)+.15
    cap = grp("Capping", [span("slab", (-ZB, top_o), (TOPY+.03, H), (-ZB, top_o), Q, round=.05),
                          box("joint_x", [-.55, 4.75, 0], [.006, .8, 4], DKST, mode="seam", blend=.035, chamfer=True),
                          box("joint_z", [-.4, 4.75, -.55], [4, .8, .006], DKST, mode="seam", blend=.035, chamfer=True),
                          box("lip_bevel", [0, TOPY+.03, top_o], [6, .14, .14], Q, rotate=[45, 0, 0], mode="sub"),
                          box("lip_bevel_x", [top_o, TOPY+.03, 0], [.14, .14, 6], Q, rotate=[0, 0, 45], mode="sub")])
    MOSS = "#6f8a45"
    def moss(n, at_, d): return ball(n, at_, d, MOSS)   # added clumps: paint mode does not show in the preview
    about = ("Ishigaki corner, 2.5 x 2.5 m plan, 5 m high; same fan curve as the straight segment, flush at x -1.25 and z -1.25. Mass: dark battered core. Added: faceted "
             "boulders of mixed size on both faces with small wedge stones in the gaps; seven pillowed corner stones alternating long and short (sangi-zumi); overhanging capping course. "
             "Trim: chips, two rows of chisel marks, moss low down and in two joints.")
    return about, [L("Stone", [core, infill, *quoins, cap,
                               moss("moss_foot", [-.6, .09, face(.09)-.04], [1.0, .17, .2]), moss("moss_foot_x", [face(.09)-.04, .09, -.35], [.2, .17, .85]),
                               moss("moss_quoin", [.75, .08, face(.08)+.04], [.6, .15, .12]),
                               moss("moss_joint", [-.55, .8, face(.8)-.11], [.6, .13, .18]), moss("moss_joint_x", [face(1.65)-.11, 1.65, -.55], [.18, .13, .65])], .95)]


TYPES = {"castle_ishiotoshi": "castle", "castle_loophole_wall": "castle", "castle_window_barred": "castle", "wall_ishigaki_corner": "walls"}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "japanese/architecture" / TYPES[t] / t / "candidates"
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[t]()
        (d / f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(t, f"c{n:02}")
