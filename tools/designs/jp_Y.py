"""Japanese set, batch Y (namako wall, shinkabe bay, tsuijibei, hasamibako).
python tools/designs/jp_Y.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *
from jp_P import tiled, span, TILE, TILE2, ROOT

PLASTER, TRIM, DKW, AGW, PALE = "#e6dfcd", "#f0ebdd", "#5b3b28", "#8a6242", "#b58a5c"
ST, ST3, DKST, BAMBOO = "#9a9c94", "#7d8079", "#5f635f", "#a8a35a"


def wall_namako():
    KAWARA, CAP, P, IRON = "#667286", "#b9c1cc", .5, "#3b3f45"
    def family(n, a, **k):
        return grp(n, [grp("row", [cyl("bead", [0, 0, 0], .055, 4.6, TRIM, axis="x")], repeat=lin(1, 11, 1, 0, P/math.sqrt(2), 0))],
                   at=[0, 1.25, .11], rotate=[0, 0, a], **k)
    seam = dict(mode="seam", blend=.02, chamfer=True)
    plaster = [span("core", (-1, 1), (0, 3), (-.15, .09), PLASTER),
               box("window_recess", [0, 2.47, .09], [.42, .26, .12], "#a9a290", mode="sub"),
               grp("Window_frame", [span("outer", (-.29, .29), (2.29, 2.65), (.06, .15), TRIM, round=.15),
                                    span("inner", (-.21, .21), (2.34, 2.6), (0, .3), TRIM, mode="sub")]),
               span("window_sill", (-.33, .33), (2.27, 2.32), (.07, .175), TRIM, round=.2),
               grp("Namako_joints", [family("rising", 45), family("falling", -45, blend=.035),
                                     span("clip", (-1, 1), (.25, 2.0), (-.2, .4), TRIM, mode="intersect")]),
               span("field_top", (-1, 1), (1.98, 2.06), (.06, .15), TRIM, round=.3),
               span("field_foot", (-1, 1), (.22, .29), (.06, .175), TRIM, round=.3),
               span("cornice_low", (-1, 1), (2.7, 2.83), (-.17, .12), TRIM, round=.15),
               span("cornice_mid", (-1, 1), (2.81, 2.9), (-.19, .15), PLASTER, round=.1),
               span("cornice_high", (-1, 1), (2.88, 3.0), (-.21, .18), TRIM, round=.2)]
    wood = [grp("Back_frame", [span("end_post", (.91, 1.0), (.2, 2.72), (-.185, -.14), DKW, mirror="x"),
                               span("mid_post", (-.06, .06), (.2, 2.72), (-.183, -.14), DKW),
                               span("sill", (-1, 1), (.24, .35), (-.19, -.14), AGW),
                               span("rail_low", (-1, 1), (1.0, 1.1), (-.178, -.14), AGW),
                               span("rail_high", (-1, 1), (1.85, 1.95), (-.178, -.14), AGW),
                               span("head", (-1, 1), (2.6, 2.72), (-.19, -.14), AGW),
                               ball("peg", [.955, 1.05, -.186], .03, PALE, mirror="x", repeat=lin(1, 2, 1, 0, .85))])]
    cap = lambda: cyl("cap", [0, 0, .118], .045, .035, CAP, axis="z", round=.6)
    tile = [span("tiles", (-1, 1), (.25, 2.0), (.07, .11), KAWARA),
            grp("Nail_caps", [grp("cols", [cap()], repeat=lin(4, 4, 1, P, P, 0)), grp("stagger", [cap()], repeat=lin(5, 3, 1, P, P, 0)),
                              span("clip", (-1, 1), (-1, 1), (0, .3), CAP, mode="intersect")], at=[0, 1.0, 0]),
            box("window_bar", [0, 2.47, .085], [.035, .3, .035], IRON, repeat=lin(4, 1, 1, .1)),
            box("window_rail", [0, 2.47, .072], [.46, .03, .02], IRON),
            tiled("Drip", 2, .24, 30, (2.2, .08), .2, .032, course=.12),
            span("drip_flashing", (-1, 1), (2.17, 2.25), (.06, .125), TILE2, round=.3),
            span("drip_bed", (-1, 1), (2.03, 2.09), (.07, .17), DKST)]
    stone = [grp("Footing", [span("course", (-1, 1), (0, .24), (-.19, .18), ST3),
                             box("chamfer", [0, .24, .18], [2.4, .045, .045], ST3, rotate=[45, 0, 0], mode="sub"),
                             box("chamfer_back", [0, .24, -.19], [2.4, .045, .045], ST3, rotate=[45, 0, 0], mode="sub"),
                             grp("joints", [box("head", [0, .12, 0], [.006, .3, .6], DKST, repeat=lin(4, 1, 1, .5)),
                                            box("end", [1.0, .12, 0], [.3, .3, .006], DKST, mirror="x")], **seam)])]
    about = ("Kura namako wall, 2 m module, 3 m high, ends flush; mounts on its ends. Mass: plaster slab. Field: dark tiles with two repeated families of half-round "
             "plaster beads at 45 degrees (0.5 m diagonal pitch, half diamonds at the edges), softly blended crossings, one nail cap per tile. Above: tiled drip ledge, "
             "framed barred vent window, stepped cornice. Back: timber frame with posts and rails over plaster panels. Foot: chamfered stone course, joints wrapping the ends.")
    return about, [L("Plaster", plaster, .9), L("Tile", tile, .55), L("Wood", wood, .75), L("Stone", stone, .92)]


def wall_shinkabe():
    W = .91
    wx, wy = .2, 1.76
    CLAY, STRAW, LINE = "#9c7a50", "#d9bf7a", "#8f8268"
    def window(n, g, z, c, **k): return box(n, [wx, wy, 0], [.62+2*g, .56+2*g, z], c, round=k.pop("round", .35), **k)
    def inset(n, y0, y1): return span(n, (-.79, .79), (y0, y1), (-.3, .3), LINE)
    plaster = [span("panel", (-W, W), (.34, 2.84), (-.07, .07), "#d9c9a6"),
               grp("Shadow_lines", [inset("low", 1.31, 2.18), inset("mid", 2.34, 2.52), inset("top", 2.64, 2.78)], mode="seam", blend=.016),
               window("window_cut", 0, .5, "#b9a47c", mode="sub"),
               grp("Window_lip", [window("outer", .035, .16, TRIM), window("inner", 0, .5, TRIM, mode="sub")]),
               grp("Crack", [box("a", [.67, 2.08, .07], [.004, .19, .03], LINE, rotate=[0, 0, -32]),
                             box("b", [.62, 1.95, .07], [.004, .12, .03], LINE, rotate=[0, 0, 14])], mode="seam", blend=.007, chamfer=True),
               grp("Fallen", [span("a", (-.82, -.56), (1.28, 1.56), (.038, .2), CLAY),
                              box("b", [-.57, 1.36, .09], [.15, .15, .104], CLAY, rotate=[0, 0, 38]),
                              box("c", [-.69, 1.55, .09], [.16, .16, .104], CLAY, rotate=[0, 0, 24])], mode="sub"),
               box("straw_a", [-.67, 1.39, .042], [.19, .009, .012], STRAW, rotate=[0, 0, 24]),
               box("straw_b", [-.7, 1.47, .042], [.14, .009, .012], STRAW, rotate=[0, 0, 33])]
    def tenon(n, y): return grp(n, [span("stub", (W-.075, W-.025), (y-.03, y+.03), (.08, .118), PALE),
                                    box("wedge", [W-.05, y+.042, .108], [.085, .022, .018], AGW, rotate=[0, 0, 10])], mirror="xz")
    front = [span("koshi_rail", (-W, W), (1.17, 1.29), (0, .1), AGW, round=.1),
             span("nageshi", (-W, W), (2.2, 2.32), (0, .095), AGW, round=.1),
             span("nuki", (-W, W), (2.54, 2.62), (0, .087), AGW),
             span("boards", (-W, W), (.36, 1.19), (0, .075), PALE),
             grp("board_joints", [box(f"j{i}", [x, .77, .075], [.008, .9, .03], DKW) for i, x in enumerate([.11, .39, .55])],
                 mirror="x", mode="seam", blend=.013),
             span("batten_tie", (-W, W), (.72, .78), (.05, .092), DKW, round=.1),
             grp("Nails", [ball(f"n{i}", [x, .75, .092], .028, "#3b3f45") for i, x in enumerate([.055, .25, .47, .69])], mirror="x")]
    shutter = grp("Shutter", [span("leaf", (-.31, .31), (-.33, .33), (-.011, .011), AGW),
                              span("open", (-.265, .265), (-.285, .285), (-.1, .1), AGW, mode="sub"),
                              box("slat", [0, 0, 0], [.026, .59, .016], PALE, repeat=lin(5, 1, 1, .095)),
                              box("cross", [0, 0, .004], [.55, .026, .016], PALE, repeat=lin(1, 3, 1, 0, .16))], at=[-.1, wy, .101])
    wood = [grp("Faces", front, mirror="z"),
            span("sill_beam", (-W, W), (.22, .38), (-.1, .1), DKW, round=.06),
            span("head_beam", (-W, W), (2.8, 3.0), (-.1, .1), DKW, round=.06),
            grp("Posts", [span("post", (W-.1, W), (.36, 2.82), (0, .1), DKW),
                          box("bevel", [W-.1, 1.6, .1], [.03, 2.6, .03], DKW, rotate=[0, 45, 0], mode="sub")], mirror="xz"),
            tenon("tenon_koshi", 1.23), tenon("tenon_nageshi", 2.26),
            grp("Lath", [grp("up", [cyl("cane", [0, 0, -.012], .012, .62, BAMBOO)], repeat=lin(5, 1, 1, .115)),
                         grp("across", [cyl("cane", [0, 0, .008], .012, .66, BAMBOO, axis="x")], repeat=lin(1, 4, 1, 0, .13))], at=[wx, wy, 0]),
            span("track_low", (-.47, .6), (1.385, 1.445), (.06, .116), DKW),
            span("track_high", (-.47, .6), (2.075, 2.135), (.06, .116), DKW),
            shutter]
    stone = [span("course", (-W, W), (0, .23), (-.13, .13), ST, round=.08),
             grp("joints", [box("a", [-.42, .11, 0], [.012, .3, .5], DKST, rotate=[0, 0, 7]),
                            box("b", [.3, .11, 0], [.012, .3, .5], DKST, rotate=[0, 0, -5])], mode="seam", blend=.022, chamfer=True)]
    about = ("Shinkabe bay, 1.82 m, half post at each end so bays tile. Frame: stone sill course, sill and head beams, bevelled posts standing 3 cm proud, rails "
             "with through-tenons and wedges. Thin plaster panels with a shadow line round each, one crack, one fallen corner cut down to clay and straw. Both faces: "
             "wainscot of uneven boards with nails. Front: lath window with a half-open lattice shutter on a track.")
    return about, [L("Wood", wood, .75), L("Plaster", plaster, .9), L("Stone", stone, .92)]


def wall_tsuijibei():
    EARTH, LINE, HOLLOW = "#c4ab7c", "#f1ecdf", "#8e744c"
    lean = math.degrees(math.atan(.09/1.45))
    def batter(n, z, c): return box(n, [0, 1.1, z+.2/math.cos(math.radians(lean))], [3.4, 2.4, .4], c, rotate=[-lean, 0, 0], mode="sub", mirror="z")
    plaster = [span("body", (-1.5, 1.5), (.4, 1.82), (-.36, .36), EARTH),
               batter("batter", .31, EARTH),
               grp("Bands", [span("band", (-1.502, 1.502), (1.105, 1.135), (-.4, .4), LINE, repeat=lin(1, 5, 1, 0, .25)), batter("trim", .328, LINE)]),
               box("layer_a", [0, .99, 0], [3.4, .004, 1], "#a58c60", rotate=[0, 0, .4], mode="seam", blend=.008, repeat=lin(1, 5, 1, 0, .25)),
               box("layer_b", [0, 1.055, 0], [3.4, .004, 1], "#a58c60", rotate=[0, 0, -.3], mode="seam", blend=.006, repeat=lin(1, 5, 1, 0, .25)),
               grp("gable_core", [span("core", (-1.5, 1.5), (1.9, 2.3), (-.27, .27), PLASTER),
                                  grp("pitch", [grp("cut", [box("above", [0, .5, .2], [3.4, 1, 1.4], PLASTER)], at=[0, 2.21, 0], rotate=[28, 0, 0])], mirror="z", mode="sub")]),
               grp("Eroded", [ball("main", [.52, .52, .39], [.46, .25, .24], HOLLOW),
                              ball("lobe", [.69, .47, .385], [.22, .15, .17], HOLLOW),
                              box("break", [.34, .48, .39], [.15, .13, .12], HOLLOW, rotate=[0, 0, 33])], mode="sub")]
    stone = [grp("Footing", [span("block", (-1.5, 1.5), (0, .42), (-.42, .42), ST),
                             box("batter", [0, .3, .52], [3.4, .9, .2], ST, rotate=[-9, 0, 0], mode="sub", mirror="z"),
                             grp("joints", [box("bed", [0, .22, 0], [3.4, .006, 1], DKST, rotate=[0, 0, .5]),
                                            *[box(f"l{i}", [x, .1, 0], [.006, .25, 1], DKST, rotate=[0, 0, a]) for i, (x, a) in enumerate([(-1.05, 9), (-.45, -6), (.22, 11), (.86, -8)])],
                                            *[box(f"u{i}", [x, .33, 0], [.006, .23, 1], DKST, rotate=[0, 0, a]) for i, (x, a) in enumerate([(-1.27, -7), (-.72, 8), (-.08, -11), (.52, 6), (1.18, -9)])],
                                            box("end", [1.5, .11, .05], [.3, .24, .006], DKST, mirror="x")], mode="seam", blend=.024, chamfer=True)])]
    wood = [span("plate", (-1.5, 1.5), (1.8, 1.9), (-.33, .33), DKW),
            grp("Posts", [box("post", [0, 1.12, .325], [.11, 1.4, .08], DKW, rotate=[-lean, 0, 0]),
                          span("shoe", (-.085, .085), (.4, .49), (.31, .41), AGW, round=.15)], repeat=lin(3, 1, 1, 1.0), mirror="z"),
            grp("Brackets", [span("arm", (-.055, .055), (1.78, 1.89), (.25, .46), AGW),
                             cyl("chin", [0, 1.775, .47], .065, .2, AGW, axis="x", mode="sub"),
                             span("corbel", (-.045, .045), (1.68, 1.8), (.24, .37), DKW, round=.2)], repeat=lin(3, 1, 1, 1.0), mirror="z"),
            span("purlin", (-1.5, 1.5), (1.87, 1.95), (.37, .45), DKW, mirror="z"),
            grp("Rafters", [grp("slope", [box("rafter", [0, -.09, .35], [.065, .065, .7], AGW),
                                          box("tip", [0, -.09, .713], [.073, .073, .028], LINE)], at=[0, 2.27, 0], rotate=[28, 0, 0])],
                repeat=lin(12, 1, 1, .25), mirror="z")]
    tile = [tiled("Coping", 3, .55, 28, (2.27, 0), .25, .045, mirror="z"),
            span("ridge_low", (-1.5, 1.5), (2.22, 2.3), (-.1, .1), TILE2, round=.15),
            span("ridge_mid", (-1.5, 1.5), (2.29, 2.335), (-.12, .12), TILE, round=.3),
            cyl("ridge_roll", [0, 2.355, 0], .06, 3, TILE2, axis="x", round=.1),
            box("ridge_joint", [0, 2.355, 0], [.008, .14, .3], "#454d59", mode="seam", blend=.012, repeat=lin(8, 1, 1, .36))]
    about = ("Tsuijibei, 3 m module, ends flush. Mass: battered rammed-earth body with faint tamping layers on a battered fitted-stone footing. Added: five raised white "
             "bands, timber posts on shoes at 1 m spacing with a bracket arm over each, purlins, rafters with white-painted ends showing below a tiled two-slope coping. "
             "Cut: one eroded hollow low on the front face.")
    return about, [L("Plaster", plaster, .92), L("Stone", stone, .92), L("Wood", wood, .75), L("Tile", tile, .6)]


def box_hasamibako():
    LAC, STAND, BRZ, GILT, IRON, EDGE, SILK, POLE = "#8a3a2a", "#7a5236", "#9a7b38", "#c39a3c", "#3b3f45", "#201c1b", "#3f4f8f", "#b58a5c"
    HX, HZ, Y0, Y1 = .27, .19, .17, .47
    def lid(n, g, c, **k):
        return grp(n, [span("block", (-HX-g, HX+g), (Y1, Y1+.2), (-HZ-g, HZ+g), c, round=.04),
                       cyl("dome", [0, Y1+.14-.32, 0], .32+g, 1, c, axis="x", mode="intersect")], **k)
    top = Y1+.14
    py = top+.07
    wood = [span("body", (-HX, HX), (Y0, Y1), (-HZ, HZ), LAC, round=.05),
            box("panel", [0, .315, HZ], [.36, .2, .016], "#732e22", mode="sub", mirror="z"),
            span("corner_edge", (HX-.014, HX+.004), (Y0, Y1), (HZ-.014, HZ+.004), EDGE, round=.2, mirror="xz"),
            lid("Lid", .012, LAC),
            grp("Lid_edge", [lid("arc", .019, EDGE), cyl("inner", [0, Y1+.14-.32, 0], .302, 1, EDGE, axis="x", mode="sub"), span("ends", (HX-.012, .4), (Y1, 1), (-1, 1), EDGE, mode="intersect")], mirror="x"),
            span("lid_rim", (-HX-.022, HX+.022), (Y1, Y1+.032), (-HZ-.022, HZ+.022), EDGE, round=.2),
            cyl("pole", [0, py, 0], .033, 1.2, POLE, axis="x", round=.15),
            grp("Stand", [span("top", (-.32, .32), (.13, Y0), (-.23, .23), STAND, round=.15),
                          grp("Legs", [span("leg", (.23, .3), (0, .14), (.15, .215), STAND, round=.1)], mirror="xz"),
                          grp("Aprons", [span("long", (-.25, .25), (.075, .135), (.165, .2), DKW),
                                         cyl("scoop", [0, -.33, .18], .43, .2, DKW, axis="z", mode="sub")], mirror="z")])]
    def corner(n, y0, y1, notch):
        m = (y0+y1)/2
        return grp(n, [span("cap", (HX-.08, HX+.008), (y0, y1), (HZ-.08, HZ+.008), BRZ, round=.06),
                       cyl("cusp_front", [HX-.083, notch, HZ], .038, .1, BRZ, axis="z", mode="sub"),
                       cyl("cusp_side", [HX, notch, HZ-.083], .038, .1, BRZ, axis="x", mode="sub"),
                       cyl("pierce_front", [HX-.043, m, HZ+.008], .013, .03, EDGE, axis="z", mode="sub"),
                       cyl("pierce_side", [HX+.008, m, HZ-.043], .013, .03, EDGE, axis="x", mode="sub")], mirror="xz")
    crest = grp("Crest", [cyl("plate", [0, .315, HZ-.002], .072, .02, BRZ, axis="z", round=.15),
                          grp("rim", [cyl("o", [0, .315, HZ+.01], .062, .014, GILT, axis="z"), cyl("i", [0, .315, HZ+.01], .048, .1, GILT, axis="z", mode="sub")]),
                          cyl("boss", [0, .315, HZ+.008], .03, .012, GILT, axis="z", round=.3)], mirror="z")
    handles = grp("End_handles", [cyl("backplate", [HX+.003, .34, 0], .052, .016, BRZ, axis="x", round=.2),
                                  grp("ring", [cyl("o", [HX+.022, .298, 0], .055, .016, IRON, axis="x", round=.3),
                                               cyl("i", [HX+.022, .298, 0], .038, .1, IRON, axis="x", mode="sub")])], mirror="x")
    X = .17
    strap = grp("Pole_fittings", [grp("band", [lid("over", .022, IRON), span("slice", (X-.022, X+.022), (Y1, 1), (-1, 1), IRON, mode="intersect")]),
                                  span("tongue", (X-.022, X+.022), (.34, Y1+.02), (HZ-.01, HZ+.018), IRON),
                                  grp("buckle", [span("o", (X-.036, X+.036), (.385, .44), (HZ+.014, HZ+.03), GILT, round=.2),
                                                 span("i", (X-.022, X+.022), (.398, .427), (0, .4), GILT, mode="sub")]),
                                  grp("eye", [span("saddle", (X-.028, X+.028), (top-.02, py), (-.04, .04), IRON),
                                              cyl("collar", [X, py, 0], .056, .056, IRON, axis="x", round=.1),
                                              cyl("bore", [X, py, 0], .033, .2, IRON, axis="x", mode="sub")])], mirror="x")
    back = span("back_tongue", (X-.022, X+.022), (.36, Y1+.02), (-HZ-.018, -HZ+.01), IRON, mirror="x")
    cord = [grp("Cord_over", [lid("over", .032, SILK), span("slice", (-.011, .011), (Y1, 1), (-1, 1), SILK, mode="intersect")]),
            span("cord_drop", (-.011, .011), (.43, Y1+.02), (HZ+.01, HZ+.034), SILK, round=.5, mirror="z"),
            ball("knot", [0, .438, HZ+.032], [.05, .04, .034], SILK),
            grp("Bow", [grp("loop", [cyl("o", [.045, .448, HZ+.03], .03, .016, SILK, axis="z", round=.5),
                                     cyl("i", [.045, .448, HZ+.03], .016, .1, SILK, axis="z", mode="sub")]),
                        box("tail", [.06, .412, HZ+.03], [.016, .1, .014], SILK, rotate=[0, 0, 50]),
                        lathe("tassel", [.098, .345, HZ+.03], [[.021, -.042], [.017, -.005], [.007, .018], [.012, .028], [0, .038]], SILK)], mirror="x")]
    grip = grp("Grip", [cyl("wrap", [0, py, 0], .039, .24, DKW, axis="x", round=.1),
                        box("turns", [0, py, 0], [.006, .2, .2], EDGE, mode="seam", blend=.008, repeat=lin(9, 1, 1, .025))])
    metal = [corner("Foot_corners", Y0-.002, Y0+.082, Y0+.084), corner("Top_corners", Y1-.082, Y1+.002, Y1-.084), crest, handles, strap, back,
             cyl("pole_cap", [.585, py, 0], .039, .045, BRZ, axis="x", round=.15, mirror="x")]
    about = ("Hasamibako on a low stand. Mass: vermilion lacquer box with black edges, slightly wider barrel-domed lid with raised end arcs. Cut: recessed side panels, "
             "cusped and pierced corner fittings, stand apron arch. Added: ring handles on round backplates at the ends, buckled iron straps ending in eyes that carry "
             "the 1.2 m pole (wrapped grip), silk cord over the lid tied in a bow with tassels, crests front and back.")
    return about, [L("Wood", wood, .4), L("Metal", metal, .4, 1), L("Accent", cord + [grip], .7)]


TYPES = {"wall_namako": "architecture/walls", "wall_shinkabe": "architecture/walls", "wall_tsuijibei": "architecture/walls", "box_hasamibako": "props/containers"}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "japanese" / TYPES[t] / t / "candidates"
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[t]()
        (d / f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(t, f"c{n:02}")
