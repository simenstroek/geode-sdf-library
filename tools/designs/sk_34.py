"""Batch SK34: three solar arrays and five sensors. Run: python tools/designs/sk_34.py [type ...]  (writes the next free cNN)."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import *
from panel_lines import follow

PARTS = ROOT / "scifi_kitbash/parts"
LINE = "#5d636b"


def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "blend": 0, **k}
def cable(n, pts, r, curv=.7): return {"name": n, "points": [[*p, r] for p in pts], "color": RUBBER, "blend": 0, "curvature": curv}
def lines(n, kids, depth=.012): return grp(n, kids, mode="seam", blend=depth, chamfer=True)
def rect(x0, x1, y0, y1, z): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
def screws(n, at, r=.016, **k):
    return grp(n, [cyl("head", [0, 0, r*.3], r, r, STEEL, axis="z", round=.3)], at=at, **k)


def module(name, w, h, nx, ny, z):
    """One solar module, back face at z (.05 thick): (cast frame, raised glass tiles)."""
    b = .035; iw, ih = w-2*b, h-2*b; px, py = iw/nx, ih/ny
    frame = grp(name, [box("case", [0, 0, z+.025], [w, h, .05], HULL_L, round=.2),
                       box("well", [0, 0, z+.055], [iw, ih, .05], DARK, mode="sub", blend=.004)])
    tiles = grp(name+"_cells", [box("cell", [0, 0, z+.035], [px-.012, py-.012, .016], BLUE, round=.35, repeat=lin(nx, ny, 1, px, py, 0))])
    return frame, tiles


def solar_array_flat():
    Frame, Hull, Glass = [], [], []
    for i, x in enumerate((-.75, 0, .75)):
        for j, y in enumerate((-.38, .38)):
            f, t = module(f"m{i}{j}", .7, .7, 5, 5, .09)
            f["at"] = t["at"] = [x, y, 0]; Hull.append(f); Glass.append(t)
    # carrier: two tube rails and three spars welded into one, on four feet whose faces lie on z = 0
    Frame.append(grp("carrier", [
        box("rail", [0, .38, .065], [2.3, .09, .06], FRAME, round=.3, mirror="y"),
        box("spar", [0, 0, .065], [.08, 1.3, .06], FRAME, round=.3, blend=.015),
        box("spar_side", [.75, 0, .065], [.08, 1.0, .06], FRAME, round=.3, blend=.015, mirror="x"),
        box("foot", [.75, .38, .02], [.2, .16, .04], FRAME, round=.1, blend=.015, mirror="xy"),
        cyl("foot_hole", [.82, .38, .02], .018, .2, DARK, axis="z", mode="sub", mirror="xy")]))
    Frame.append(grp("clips", [box("clip", [.375, 0, .112], [.09, .14, .03], FRAME, round=.3, mirror="x"),
                               box("tongue", [.375, .0, .095], [.04, .14, .03], FRAME, mirror="x"),
                               box("end_clip", [1.11, 0, .1], [.05, .16, .05], FRAME, round=.3, mirror="x"),
                               box("end_tie", [1.08, 0, .1], [.06, .05, .03], FRAME, mirror="x")]))
    Frame.append(grp("jbox", [box("body", [0, 0, .035], [.34, .22, .05], HULL_D, round=.2),
                              lines("lid", [follow("lid", rect(-.17, .17, -.11, .11, .01), .025, t=.05, c=DARK, corner=.03, inside=(0, 0, .05))], .008)]))
    Metal = [screws("end_bolt", [1.11, .045, .125], mirror="xy"), screws("clip_bolt", [.375, .04, .127], mirror="xy")]
    Rubber = [grp("glands", [cyl("gland", [.18, 0, .035], .025, .04, RUBBER, axis="x", round=.2, mirror="x")]),
              cable("run", [(.19, 0, .035), (.34, -.03, .04), (.42, -.2, .06), (.62, -.3, .075), (.75, -.36, .08)], .018),
              cable("run2", [(-.19, 0, .035), (-.34, .03, .04), (-.42, .2, .06), (-.62, .3, .075), (-.75, .36, .08)], .018)]
    return ("Six-cell solar panel: three by two modules, each a cast frame round a grid of raised blue glass tiles, on a welded tube carrier. "
            "Mounts by four feet on z = 0; junction box and two cables on the back."), [
        L("Hull", Hull, .6, .5), L("Frame", Frame, .6, .6), L("Metal", Metal, .4, .9), L("Rubber", Rubber, .9, 0), L("Glass", Glass, .12, .3)]


def hexa(n, R, z0, z1, c, **k): return S("polygon", n, [0, 0, (z0+z1)/2], [R/.52, z1-z0, R/.52], c, points=6, axis="z", **k)


def solar_hexagon():
    # one cast frame: rim, six spokes to the corners, a ring round the centre cell
    rim = [hexa("outer", .89, .03, .12, HULL, round=.04), hexa("well", .79, .07, .3, DARK, mode="sub", blend=.006),
           grp("spokes", [box("spoke", [0, .56, .085], [.065, .53, .055], HULL, round=.25)], repeat=rad(6, 0, "z"), blend=.02),
           grp("hub", [hexa("o", .37, .06, .1125, HULL, round=.06), hexa("i", .305, .0, .2, DARK, mode="sub", blend=.004)], blend=.02),
           grp("lugs", [cyl("lug", [0, .855, .075], .085, .09, HULL, axis="z", round=.2)], repeat=rad(6, 0, "z"), blend=.025),
           grp("lug_holes", [cyl("hole", [0, .88, .08], .026, .2, DARK, axis="z")], repeat=rad(6, 0, "z"), mode="sub", blend=.004),
           # back: flat mounting hub with ribs out to the corners
           cyl("boss", [0, 0, .02], .24, .04, HULL, axis="z", round=.08, blend=.015),
           grp("ribs", [box("rib", [0, .47, .025], [.07, .62, .03], HULL, round=.2)], repeat=rad(6, 0, "z"), blend=.02),
           grp("boss_holes", [cyl("h", [0, .18, 0], .022, .08, DARK, axis="z")], repeat=rad(6, 0, "z"), mode="sub"),
           cyl("back_pocket", [0, 0, 0], .1, .04, DARK, axis="z", mode="sub", blend=.004)]
    Hull = [grp("frame", rim)]
    # one slab, the frame divides it into the cells; three groove sets parallel to the rim make triangles.
    # Plain dicts: a turned shape's own repeat steps along its turned axes, and costs far less than a group repeat.
    Glass = [hexa("slab", .775, .07, .088, BLUE)]
    Glass += [{"name": f"grooves{a}", "brush": "cube", "at": [0, 0, .088], "size": [2, .012, .016], "color": GLASS, "mode": "sub",
               "blend": .004, "rotate": [0, 0, a], "repeat": lin(1, 13, 1, 0, .13, 0)} for a in (30, 90, 150)]
    Metal = [grp("nuts", [cyl("nut", [0, .812, .128], .022, .02, STEEL, axis="z", round=.25)], repeat=rad(6, 0, "z"))]
    Frame = [grp("cap", [cyl("c", [0, 0, .0], .07, .03, FRAME, axis="z", round=.2)], at=[0, 0, .016])]
    return ("Hexagonal energy panel: six trapezoid cells round a hexagonal one in a cast frame, each cell blue glass cut into a grid of triangular solar cells. "
            "Back: a flat ribbed hub with six holes on z = 0; six corner lugs for struts."), [
        L("Hull", Hull, .55, .6), L("Frame", Frame, .6, .6), L("Metal", Metal, .4, .9), L("Glass", Glass, .12, .3)]


def solar_tracker():
    y = 1.15; tilt = -35
    Hull = [grp("mast", [clip_plate("base", .62, .62, .07, .12, HULL, bevel=.02, rotate=[-90, 0, 0]),
                         lathe("column", [0, .5, 0], [[.19, -.45], [.17, -.38], [.095, -.2], [.08, .2], [.11, .36], [.11, .45]], HULL, blend=.02),
                         grp("gussets", [grp("four", [box("g", [0, .16, .16], [.045, .2, .17], HULL, round=.2)], repeat=rad(4, 0, "y")),
                                         lathe("slope", [0, .17, 0], [[.27, -.12], [.09, .1]], HULL, mode="intersect")], blend=.015),
                         cyl("holes", [.23, .05, .23], .03, .2, DARK, mode="sub", mirror="xz"),
                         box("head", [0, y-.06, -.02], [.28, .32, .26], HULL, round=.25, blend=.03),
                         cyl("drive", [0, y, 0], .13, .36, HULL, axis="x", round=.12, blend=.012),
                         lines("head_cover", [follow("cover", [(-.14, y-.22, -.15), (.14, y-.22, -.15), (.14, y+.1, -.15), (-.14, y+.1, -.15)], .045, t=.08, c=LINE, corner=.035, inside=(0, y, 0))], .01)])]
    Frame = [grp("motor", [cyl("can", [0, y-.2, -.2], .085, .24, FRAME, axis="x", round=.15),
                           box("neck", [0, y-.18, -.13], [.14, .1, .1], FRAME, round=.3, blend=.015)]),
             cyl("bearing", [.19, y, 0], .095, .05, FRAME, axis="x", round=.15, mirror="x")]
    Metal = [cyl("tube", [0, y, 0], .055, 2.45, STEEL, axis="x", round=.15),
             grp("base_bolts", [cyl("b", [.23, .08, .23], .026, .03, STEEL, round=.25)], mirror="xz")]
    wing, glass = [], []
    for i, x in enumerate((-.3, .3)):
        for j, v in enumerate((-.34, .34)):
            f, t = module(f"m{i}{j}", .56, .64, 4, 5, .085)
            f["at"] = t["at"] = [x, v, 0]; wing.append(f); glass.append(t)
    frame = [box("strut", [.3, 0, .07], [.07, 1.2, .04], FRAME, round=.3, mirror="x"),
             box("tie", [0, .34, .07], [1.1, .06, .035], FRAME, round=.3, mirror="y", blend=.012),
             box("clamp", [.3, 0, .02], [.11, .16, .11], FRAME, round=.3, blend=.012, mirror="x"),
             cyl("bore", [0, 0, 0], .054, 1.2, DARK, axis="x", mode="sub")]
    tip = dict(at=[0, y, 0], rotate=[tilt, 0, 0])
    Hull.append(grp("panels", [grp("side", wing, at=[.79, 0, 0])], **tip))
    Hull.append(grp("panels_l", [grp("side", wing, at=[-.79, 0, 0])], **tip))
    Frame.append(grp("carriers", [grp("c", frame, at=[.79, 0, 0]), grp("cl", frame, at=[-.79, 0, 0])], **tip))
    Glass = [grp("glass", [grp("side", glass, at=[.79, 0, 0]), grp("side_l", glass, at=[-.79, 0, 0])], **tip)]
    # tilt actuator from a lug on the mast to an arm on the torque tube
    Frame.append(grp("lever", [box("arm", [0, y-.1, .12], [.06, .06, .28], FRAME, round=.3, rotate=[40, 0, 0]),
                               box("lug", [0, .66, .11], [.08, .09, .1], FRAME, round=.3)]))
    Metal += [rod("ram", (0, .66, .14), (0, y-.19, .21), .022, STEEL)]
    Frame.append(rod("barrel", (0, .66, .14), (0, .84, .17), .042, FRAME, round=.1))
    return ("Solar array on a tracker: two wings of four modules each, grids of raised blue glass tiles, on a torque tube turned by a drive head "
            "with motor and tilt ram, on a cast mast. Stands on y = 0, four bolt holes."), [
        L("Hull", Hull, .6, .5), L("Frame", Frame, .6, .6), L("Metal", Metal, .4, .9), L("Glass", Glass, .12, .3)]


def antenna_blades():
    Hull = [grp("mast", [clip_plate("base", .5, .5, .07, .1, HULL, bevel=.022, rotate=[-90, 0, 0]),
                         lathe("column", [0, .57, 0], [[.17, -.52], [.155, -.42], [.085, -.3], [.07, 0], [.065, .5], [.065, .6]], HULL, blend=.022),
                         cyl("flange", [0, .34, 0], .12, .04, HULL_L, round=.2),
                         cyl("head", [0, 1.22, 0], .11, .22, HULL, round=.12, blend=.006),
                         box("arms", [0, 1.22, 0], [.62, .075, .06], HULL, round=.25, blend=.016),
                         box("arms_low", [0, .93, 0], [.62, .05, .05], HULL, round=.25, blend=.012),
                         lathe("finial", [0, 1.42, 0], [[.075, -.1], [.06, -.02], [.032, .04], [.028, .1]], HULL_L, blend=.004),
                         cyl("holes", [.18, .05, .18], .028, .2, DARK, mode="sub", mirror="xz")])]
    w, h, c = .24, .95, .06; x0, yc = .4, 1.2
    face = lambda z: [(-w/2, -h/2+c, z), (-w/2+c, -h/2, z), (w/2-c, -h/2, z), (w/2, -h/2+c, z),
                      (w/2, h/2-c, z), (w/2-c, h/2, z), (-w/2+c, h/2, z), (-w/2, h/2-c, z)]
    up = [(-w/2, .17, .035), (w/2, .17, .035), (w/2, h/2-c, .035), (w/2-c, h/2, .035), (-w/2+c, h/2, .035), (-w/2, h/2-c, .035)]
    blade = [box("slab", [0, 0, 0], [w, h, .07], HULL, round=.25),
             box("clip", [w/2, h/2, 0], [c*1.414, c*1.414, .3], HULL, mode="sub", rotate=[0, 0, 45], blend=.006, mirror="xy"),
             follow("pad", up, .035, t=.022, c=HULL_L, corner=.008, cut=[0], inside=(0, .3, 0), blend=.004),
             lines("joints", [box("lower", [0, -h/2-.16, 0], [.6, .64, .3], LINE),      # its top face crosses the blade at y = -.31
                              box("mid", [0, .0, 0], [.6, .16, .3], LINE)], .01)]
    Hull.append(grp("blades", [grp("blade", blade, at=[x0, yc, 0])], mirror="x"))
    Frame = [grp("clamps", [box("shoe", [.285, 1.22, 0], [.05, .14, .1], FRAME, round=.25, mirror="x"),
                            box("shoe_low", [.285, .93, 0], [.05, .1, .09], FRAME, round=.25, mirror="x")]),
             cyl("collar", [0, 1.09, 0], .09, .045, FRAME, round=.2)]
    Metal = [lathe("spike", [0, 1.88, 0], [[.02, -.38], [.016, .1], [.01, .38]], STEEL), ball("tip", [0, 2.26, 0], .05, STEEL),
             grp("bolts", [cyl("b", [.18, .08, .18], .025, .03, STEEL, round=.25)], mirror="xz"),
             grp("shoe_bolts", [cyl("b", [.285, 1.265, .05], .014, .02, STEEL, axis="z", mirror="x")], mirror="z")]
    Rubber = [cable("feed", [(.05, 1.14, .08), (.09, .98, .14), (.06, .7, .12), (.1, .45, .11), (.1, .34, .09)], .017),
              cyl("gland", [.1, .375, .09], .026, .04, RUBBER, round=.2)]
    return ("Blade antenna: cast mast with two cross arms carrying two flat blades, a spike above, a feed cable to the mast flange. "
            "Stands on y = 0, four bolt holes."), [L("Hull", Hull, .55, .6), L("Frame", Frame, .6, .6), L("Metal", Metal, .4, .9), L("Rubber", Rubber, .9, 0)]


def antenna_relay():
    Hull = [grp("post", [clip_plate("base", .42, .42, .05, .09, HULL, bevel=.015, rotate=[-90, 0, 0]),
                         lathe("flare", [0, .2, 0], [[.12, -.17], [.085, -.1], [.062, .03], [.06, .17]], HULL, blend=.018),
                         grp("gussets", [grp("four", [box("g", [0, .11, .1], [.03, .15, .13], HULL, round=.2)], repeat=rad(4, 0, "y")),
                                         lathe("slope", [0, .12, 0], [[.18, -.08], [.055, .07]], HULL, mode="intersect")], blend=.012),
                         cyl("tube", [0, .65, 0], .045, .66, HULL, blend=.01),
                         cyl("socket", [0, .97, 0], .066, .12, HULL_L, round=.15, blend=.004),
                         cyl("holes", [.145, .03, .145], .027, .2, DARK, mode="sub", mirror="xz")])]
    face = rect(-.15, .15, 1.01, 1.47, .08)
    body = grp("unit", [box("case", [0, 1.24, 0], [.3, .46, .16], HULL_L, round=.3),
                        follow("lid", face, .035, t=.024, c=HULL, corner=.03, cut=[2], inside=(0, 1.24, 0), blend=.004),
                        lines("split", [box("back_half", [0, 1.24, -.215], [.6, .8, .4], LINE)], .01),
                        lines("back_cover", [follow("cover", rect(-.15, .15, 1.01, 1.47, -.08), .05, t=.06, c=LINE, corner=.03, inside=(0, 1.24, 0))], .008),
                        box("lug", [.17, 1.17, 0], [.1, .13, .1], HULL, round=.2, blend=.012),
                        box("louvre", [0, 1.075, .095], [.16, .014, .03], DARK, mode="sub", repeat=lin(1, 3, 1, 0, .032, 0))])
    Hull.append(body)
    Frame = [cyl("whip_base", [.21, 1.27, 0], .033, .13, FRAME, round=.2),
             cyl("cap", [0, 1.49, 0], .03, .04, FRAME, round=.3)]
    Metal = [lathe("whip", [.21, 1.50, 0], [[.015, -.2], [.012, .05], [.009, .2]], STEEL), ball("tip", [.21, 1.70, 0], .038, STEEL),
             grp("bolts", [cyl("b", [.145, .055, .145], .022, .025, STEEL, round=.25)], mirror="xz"),
             screws("lid_bolt", [.085, 1.41, .093], mirror="x")]
    Rubber = [cyl("gland_top", [-.07, .995, 0], .026, .05, RUBBER, round=.2), cyl("gland_low", [-.075, .25, 0], .026, .06, RUBBER, round=.2),
              cable("lead", [(-.07, .99, 0), (-.13, .82, 0), (-.16, .55, 0), (-.12, .34, 0), (-.075, .27, 0)], .018)]
    return ("Relay post: flared cast post with gussets, a radio unit with a raised lid and vent slots, a side lug with a whip, "
            "a lead from the unit down to the post foot. Stands on y = 0."), [
        L("Hull", Hull, .55, .5), L("Frame", Frame, .6, .6), L("Metal", Metal, .4, .9), L("Rubber", Rubber, .9, 0)]


def antenna_whips():
    top = [(-.34, .06, .2), (.34, .06, .2), (.34, .06, -.2), (-.34, .06, -.2)]
    def base(n, x, r, h):
        return lathe(n, [x, .05+h/2, 0], [[r*1.12, -h/2], [r, -h/2+.04], [r, h*.12], [r*.92, h*.25], [r*.5, h*.4], [r*.42, h/2]], HULL, blend=.016)
    Hull = [grp("plate", [clip_plate("p", .68, .4, .06, .08, HULL, bevel=.018, rotate=[-90, 0, 0]),
                          follow("pad", top, .035, t=.02, c=HULL_L, corner=.015, cut=[0, 2], inside=(0, 0, 0), blend=.004),
                          cyl("holes", [.275, .05, .14], .026, .2, DARK, mode="sub", mirror="xz"),
                          base("big", -.1, .11, .34), base("small", .14, .075, .27)])]
    Frame = [grp("coil_big", [cyl("rib", [-.1, .14, 0], .122, .022, FRAME, round=.4, repeat=lin(1, 3, 1, 0, .045, 0))]),
             grp("coil_small", [cyl("rib", [.14, .11, 0], .085, .018, FRAME, round=.4, repeat=lin(1, 3, 1, 0, .036, 0))]),
             cyl("ferrule_big", [-.1, .46, 0], .04, .14, FRAME, round=.2), cyl("ferrule_small", [.14, .39, 0], .033, .15, FRAME, round=.2),
             cyl("lock_big", [-.1, .43, 0], .052, .035, FRAME, round=.2), cyl("lock_small", [.14, .35, 0], .043, .03, FRAME, round=.2)]
    Metal = [lathe("whip_big", [-.1, 1.2, 0], [[.022, -.7], [.018, -.1], [.016, -.08], [.011, .7]], STEEL),
             lathe("whip_small", [.14, .75, 0], [[.018, -.31], [.012, .31]], STEEL),
             ball("tip_big", [-.1, 1.91, 0], .05, STEEL), ball("tip_small", [.14, 1.07, 0], .044, STEEL),
             grp("bolts", [cyl("b", [.275, .07, .14], .022, .024, STEEL, round=.25)], mirror="xz")]
    return ("Two whip antennas with ribbed coil bases on one plate with a raised clipped-corner pad. Stands on y = 0, four bolt holes."), [
        L("Hull", Hull, .55, .5), L("Frame", Frame, .6, .6), L("Metal", Metal, .4, .9)]


def lidar_puck():
    foot = [box("block", [0, .07, 0], [.36, .14, .34], HULL, round=.1),
            box("corners", [.18, .07, .17], [.09, .3, .09], HULL, mode="sub", rotate=[0, 45, 0], mirror="xz", blend=.006),
            cyl("socket", [-.05, .065, .17], .035, .05, DARK, axis="z", mode="sub", blend=.003),
            box("port", [.06, .065, .17], [.08, .045, .05], DARK, mode="sub", round=.2),
            lines("lid", [box("lid_line", [0, .2, 0], [1, .18, 1], LINE)], .007),       # parallel to the top edge, all the way round
            lines("side", [follow("skin", [(.18, .0, .125), (.18, .0, -.125), (.18, .11, -.125), (.18, .11, .125)], [.025, .03, -.04, .03], t=.05, c=LINE, corner=.02, inside=(0, .07, 0))], .007),
            cyl("neck_seat", [0, .15, 0], .125, .03, HULL, round=.2, blend=.008)]
    Hull = [grp("foot", foot),
            grp("carrier", [lathe("lower", [0, .225, 0], [[.095, -.07], [.085, -.035], [.12, -.01], [.21, .025], [.215, .045]], HULL_L)]),
            grp("cap", [cyl("disc", [0, .42, 0], .225, .09, HULL, round=.1),
                        cyl("lid", [0, .47, 0], .15, .024, HULL_L, round=.25, blend=.003),
                        lines("ring", [cyl("inner", [0, .42, 0], .19, .3, LINE)], .007)])]
    Glass = [cyl("window", [0, .324, 0], .205, .11, GLASS, round=.04)]
    Metal = [grp("screws", [cyl("s", [0, .483, .115], .013, .012, STEEL, round=.3)], repeat=rad(4, 0, "y"), at=[0, 0, 0]),
             cyl("pin", [-.05, .065, .15], .014, .03, STEEL, axis="z"),
             grp("foot_bolts", [cyl("b", [.13, .143, .12], .016, .014, STEEL, round=.3)], mirror="xz")]
    return ("Lidar puck: cast box foot with a connector socket and port, a neck, a dark glass window band under a machined cap with a screwed lid. "
            "Stands on y = 0."), [L("Hull", Hull, .5, .7), L("Glass", Glass, .08, .4), L("Metal", Metal, .4, .9)]


def rangefinder_box():
    W, H, ch, yc = .36, .25, .065, .2
    def oct_(n, w, h, z0, z1, cc, c, **k):
        return grp(n, [box("b", [0, yc, (z0+z1)/2], [w, h, z1-z0], c, round=.06),
                       box("c", [w/2, yc+h/2, (z0+z1)/2], [cc*1.414, cc*1.414, 2], c, mode="sub", rotate=[0, 0, 45], blend=.008, mirror="x"),
                       box("c3", [w/2, yc-h/2, (z0+z1)/2], [cc*1.414, cc*1.414, 2], c, mode="sub", rotate=[0, 0, 45], blend=.008, mirror="x")], **k)
    side = lambda x: [(x, yc-H/2+ch, -.36), (x, yc-H/2+ch, .34), (x, yc+H/2-ch, .34), (x, yc+H/2-ch, -.36)]
    body = oct_("shell", W, H, -.4, .39, ch, HULL)
    body["children"] += [
        lines("frames", [box("front_cut", [0, yc, .45], [1, 1, .34], LINE),      # crosses every face at z = .28
                         box("rear_cut", [0, yc, -.45], [1, 1, .36], LINE)], .01),
        lines("side_line", [follow("skin", side(-W/2), [.02, .11, .02, .1], t=.06, c=LINE, corner=.02, cut=[2], inside=(0, yc, 0))], .008)]
    Hull = [body,
            oct_("bezel", W+.04, H+.04, .39, .46, ch+.01, HULL_L),
            grp("rear_cap", [oct_("o", W-.05, H-.05, -.44, -.39, ch-.015, HULL_D)])]
    Hull[1]["children"] += [cyl("seat", [x, yc, .46], r, .05, DARK, axis="z", mode="sub", blend=.004) for x, r in ((-.085, .068), (.085, .068))]
    foot = [clip_plate("plate", .26, .44, .03, .05, FRAME, bevel=.008, rotate=[-90, 0, 0]),
            box("web", [0, .06, 0], [.12, .06, .3], FRAME, round=.15, blend=.012),
            cyl("holes", [.09, .02, .17], .018, .1, DARK, mode="sub", mirror="xz")]
    Frame = [grp("foot", foot),
             grp("rail", [box("bar", [0, yc+H/2+.035, -.03], [.1, .028, .46], FRAME, round=.15),
                          box("notch", [0, yc+H/2+.055, -.03], [.2, .024, .035], FRAME, mode="sub", repeat=lin(1, 1, 6, 0, 0, .07)),
                          box("post", [0, yc+H/2+.012, -.03], [.07, .04, .06], FRAME, repeat=lin(1, 1, 2, 0, 0, .34))]),
             grp("control", [box("pod", [W/2+.018, yc, -.04], [.045, .11, .2], FRAME, round=.2),
                             box("slot", [W/2+.04, yc-.022, -.04], [.02, .016, .13], DARK, mode="sub")]),
             grp("barrels", [cyl("o", [x, yc, .45], .062, .04, FRAME, axis="z", round=.1) for x in (-.085, .085)] +
                 [cyl("i", [x, yc, .47], .045, .05, DARK, axis="z", mode="sub") for x in (-.085, .085)])]
    Glass = [ball(f"lens{i}", [x, yc, .438], [.09, .09, .04], GLASS) for i, x in enumerate((-.085, .085))]
    Metal = [grp("knobs", [cyl("k", [W/2+.045, yc+.025, -.09], .022, .022, STEEL, axis="x", round=.3, repeat=lin(1, 1, 2, 0, 0, .1))]),
             cyl("jack", [0, yc, -.45], .035, .035, STEEL, axis="z", round=.2),
             grp("bezel_bolts", [cyl("b", [.155, yc+.075, .462], .012, .012, STEEL, axis="z", round=.3)], mirror="x"),
             grp("bezel_bolts_low", [cyl("b", [.155, yc-.075, .462], .012, .012, STEEL, axis="z", round=.3)], mirror="x")]
    return ("Twin-lens rangefinder: long chamfered case with a lens bezel, two glass lenses in barrels, a notched top rail, a side control pod "
            "and a rear connector, on a bolted foot. Stands on y = 0, looks along +z."), [
        L("Hull", Hull, .5, .6), L("Frame", Frame, .6, .6), L("Metal", Metal, .4, .9), L("Glass", Glass, .05, .4)]


ALL = {"power": [solar_array_flat, solar_hexagon, solar_tracker],
       "sensors": [antenna_blades, antenna_relay, antenna_whips, lidar_puck, rangefinder_box]}

if __name__ == "__main__":
    for cat, fs in ALL.items():
        for f in fs:
            if sys.argv[1:] and f.__name__ not in sys.argv[1:]:
                continue
            d = PARTS / cat / f.__name__ / "candidates"
            n = max((int(p.stem[1:]) for p in d.glob("c*.json")), default=0)+1
            about, layers = f()
            (d / f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
            print(f.__name__, f"c{n:02d}")
