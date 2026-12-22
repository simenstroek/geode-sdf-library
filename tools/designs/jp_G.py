"""Japanese set, batch G (bridges, palisade gate).  python tools/designs/jp_G.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *
from jp_A import Arc

ROOT = pathlib.Path(__file__).resolve().parents[2]
VERM, DKW, AGW, PALE, PLAS = "#b8432f", "#5b3b28", "#8a6242", "#b58a5c", "#e6dfcd"
TILE, TILE2, ST, ST2, DKST = "#6d7787", "#59626f", "#9a9c94", "#7d8079", "#5f635f"
STRAW, BAM, BRZ, IRON, EMBER = "#d9bf7a", "#a8a35a", "#6f7f5f", "#3b3f45", "#d96a2b"


def band(n, cy, r0, r1, z, dz, half, c, **k):
    """A curved timber or stone course: the annulus r0..r1 about (0, cy), depth dz at z, clipped to |x| < half."""
    lo = cy+math.sqrt(r0*r0-half*half)-.02
    return grp(n, [cyl("outer", [0, cy, z], r1, dz, c, axis="z"), cyl("inner", [0, cy, z], r0, dz+1, c, axis="z", mode="sub"),
                   box("clip", [0, (lo+cy+r1)/2, z], [2*half, cy+r1-lo, dz+.2], c, mode="intersect")], **k)


def scaled(x, k):
    """Uniform scale of a spec: lengths only. The bridges' validator bounds are padded well past the geometry."""
    if isinstance(x, list): return [scaled(v, k) for v in x]
    if not isinstance(x, dict): return x
    mul = lambda v: [mul(i) for i in v] if isinstance(v, list) else v*k
    return {key: mul(v) if key in ("at", "size", "profile", "steps", "radius", "blend", "from", "to") else scaled(v, k) for key, v in x.items()}


def bridge_megane():
    LT, BODY, MID, DARK, MOSS = "#b9bbb0", "#9a9c94", "#74776f", "#54594f", "#66794a"
    L_, CROWN, END = 4.0, 2.55, 1.75
    drop = CROWN-END; R = (L_*L_+drop*drop)/(2*drop); cy = CROWN-R
    deck = lambda x: cy+math.sqrt(R*R-x*x)
    AX, vy, ra, W = 1.75, .35, 1.35, .95
    beds = [.0, .30, .66, 1.20, 1.54, 1.98, 2.26, 2.60]
    heads = [(0, 0), (.24, 1), (0, 2), (.30, 3), (.0, 4), (.52, 4), (.34, 5), (.0, 6), (.95, 5), (1.60, 6), (3.62, 2), (3.30, 3), (3.90, 3), (3.48, 4), (2.95, 4)]
    joints = [box(f"bed{i}", [0, y, W], [2*L_+.2, .032, .11], BODY, mirror="z") for i, y in enumerate(beds[1:-1])]
    joints += [box(f"head{i}", [x, (beds[c]+beds[c+1])/2, W], [.032, beds[c+1]-beds[c], .11], BODY, **({"mirror": "xz"} if x else {"mirror": "z"})) for i, (x, c) in enumerate(heads)]
    body = grp("Body", [
        box("mass", [0, 1.4, 0], [2*L_, 2.8, 2*W], BODY),
        cyl("hump", [0, cy, 0], R-.02, 3, BODY, axis="z", mode="intersect"),
        grp("Courses", joints, mode="sub"),
        box("base_course", [0, .15, 0], [2*L_, .30, 2*W+.12], DARK, round=.08)])
    ringg = grp("Arch_rings", [
        cyl("ring", [AX, vy, 0], ra+.30, 2*W+.14, LT, axis="z", round=.02),
        box("joints", [AX, vy, 0], [.035, .50, 2.4], LT, mode="sub", repeat=rad(24, ra+.14, "z")),
        box("springing", [2, vy+2, 0], [6, 4, 3], LT, mode="intersect")], mirror="x")
    bore = grp("Bores", [cyl("round", [AX, vy, 0], ra, 4, MID, axis="z"), box("legs", [AX, vy/2-.1, 0], [2*ra-.06, vy+.2, 4], MID)], mode="sub", mirror="x")
    soffit = grp("Soffit_joints", [cyl("line", [AX, vy, 0], ra+.035, .03, DARK, axis="z", repeat=lin(1, 1, 3, 0, 0, .56))], mode="sub", mirror="x")
    imposts = grp("Imposts", [box("pier", [0, vy+.03, 0], [.84, .12, 2*W+.24], LT, round=.04),
                              box("outer", [AX+ra+.18, vy+.03, 0], [.42, .12, 2*W+.24], LT, round=.04, mirror="x")])
    keys = grp("Keystones", [box("key", [AX, vy+ra+.19, 0], [.40, .50, 2*W+.26], LT, rotate=[180, 0, 0], cone=.3, round=.04),
                             box("boss", [AX, vy+ra+.19, W+.14], [.14, .22, .07], MID, round=.1, mirror="z")], mirror="x")
    cut = grp("Cutwaters", [box("foot", [0, .15, W], [.64, .30, .64], DARK, rotate=[0, 45, 0], round=.04),
                            box("prow", [0, .72, W], [.56, .90, .56], BODY, rotate=[0, 45, 0], round=.03),
                            box("joint", [0, .72, W], [.9, .5, .9], DARK, mode="seam", blend=.035),
                            box("cope", [0, 1.21, W], [.66, .12, .66], LT, rotate=[0, 45, 0], round=.08),
                            box("cap", [0, 1.40, W], [.58, .28, .58], BODY, rotate=[0, 45, 0], cone=.85)], mirror="z")
    string = grp("Deck_course", [band("course", cy, R-.15, R, 0, 2*W+.16, L_, LT),
                                 box("slab_joints", [0, 2.2, 0], [.024, 1.4, 2.6], MID, mode="sub", repeat=lin(15, 1, 1, .55, 0, 0)),
                                 box("row_joints", [0, 2.2, .62], [2*L_, 1.4, .024], MID, mode="sub", mirror="z")])
    centre = grp("Centre_row", [band("row", cy, R-.08, R+.022, 0, .60, L_-.02, "#c7c6b8"),
                                box("joints", [.19, 2.2, 0], [.026, 1.4, .8], MID, mode="sub", repeat=lin(10, 1, 1, .84, 0, 0))])
    abut = grp("Abutments", [box("batter", [3.70, .55, 0], [1.14, 1.10, 2*W+.56], MID, cone=.16, round=.03),
                             box("foot", [3.70, .15, 0], [1.14, .30, 2*W+.62], DARK, round=.06),
                             box("cap", [3.70, 1.16, 0], [1.00, .14, 2*W+.40], LT, round=.04),
                             box("course", [3.70, .74, 0], [1.24, .46, 3], DARK, mode="seam", blend=.04),
                             box("head", [3.60, .52, W+.27], [.028, .40, .18], DARK, mode="sub", mirror="z"),
                             box("head_up", [3.90, .93, W+.24], [.028, .34, .18], DARK, mode="sub", mirror="z"),
                             box("end_head", [4.22, .52, .40], [.18, .40, .028], DARK, mode="sub", mirror="z"),
                             box("end_head_up", [4.19, .93, -.05], [.18, .34, .028], DARK, mode="sub")], mirror="x")
    z = W-.07
    panel = grp("Panels", [band("panel", cy, R+.10, R+.60, z, .11, 3.8, BODY),
                           *[box(f"open{i}", [x, deck(x)+.35, z], [w, .24, .5], MID, round=.45, rotate=[0, 0, -math.degrees(math.asin(x/R))], mode="sub", mirror="x")
                             for i, (x, w) in enumerate([(.675, .86), (2.00, .80), (3.22, .66)])]], mirror="z")
    rail = grp("Rails", [band("curb", cy, R-.02, R+.14, z, .24, 3.8, MID), band("hand_rail", cy, R+.58, R+.72, z, .20, 3.8, LT)], mirror="z")
    gib = [[.072, 0], [.08, .028], [.052, .056], [.092, .112], [.10, .16], [.076, .216], [.028, .256], [0, .296]]
    def post(n, x, s, h, **k):
        y = deck(x)
        return grp(n, [box("shaft", [x, y+h/2-.06, z], [s, h+.12, s], LT, round=.06),
                       box("collar", [x, y+h+.02, z], [s+.05, .08, s+.05], MID, round=.1),
                       lathe("giboshi", [x, y+h+.208, z], [[r*s/.22, v-.148] for r, v in gib], LT)], **k)
    def patch(n, at, d): return S("cylinder", n, at, d, "#7c9a4a")
    moss = [box("moss_abut", [3.70, .34, 0], [1.16, .09, 2*W+.62], MOSS, mirror="x", round=0),
            box("moss_pier", [0, .34, W], [.66, .09, .66], MOSS, rotate=[0, 45, 0], mirror="z", round=0),
            patch("m1", [.05, 1.27, 1.21], [.40, .11, .30]), patch("m2", [-.14, 1.27, -1.18], [.28, .10, .34]), patch("m3", [3.55, 1.23, 1.05], [.60, .08, .34]),
            patch("m4", [-3.95, 1.23, .80], [.44, .08, .56]), patch("m5", [-1.15, deck(1.15)+.72, z+.02], [.55, .08, .24]), patch("m6", [2.30, deck(2.30)+.72, -z], [.42, .08, .24])]
    stone = [body, ringg, bore, soffit, imposts, keys, cut, string, centre, abut, panel, rail,
             post("Post_crown", 0, .22, .84, mirror="z"), post("Post_in", 1.35, .22, .84, mirror="xz"), post("Post_mid", 2.65, .22, .84, mirror="xz"), post("Post_end", 3.78, .30, .90, mirror="xz"), *moss]
    about = ("Meganebashi: a battered stone mass clipped to a flat humped arc with two equal round bores (spectacles), proud voussoir rings, a pier with pointed cutwaters. "
             "Irregular spandrel joints, soffit lines, dark base course and mossy waterline. Deck slabs with a raised centre row. Railing: posts, turned giboshi, pierced panels.")
    return about, scaled([L("Stone", stone, .9)], .95)


def bridge_roofed():
    L_, CROWN, END = 3.4, 1.45, 1.10
    drop = CROWN-END; R = (L_*L_+drop*drop)/(2*drop); cy = CROWN-R
    deck = lambda x: cy+math.sqrt(R*R-x*x)
    PZ, PX, plate = .92, (.95, 2.82), 3.75
    a = Arc(1.22, .78, .07); eave = plate - a.under(PZ, .07); W = 6.5
    ST3 = "#878a82"
    stone = [grp("Abutments", [box("batter", [3.45, .39, 0], [.90, .78, 2.60], ST2, cone=.12, round=.03),
                               box("cap", [3.45, .80, 0], [.84, .14, 2.44], ST, round=.04),
                               box("course", [3.45, .39, 0], [1.6, .26, 3.2], DKST, mode="seam", blend=.04),
                               box("head", [3.45, .13, 1.28], [.028, .26, .20], DKST, mode="sub", mirror="z"),
                               box("head_mid", [3.22, .39, 1.25], [.028, .26, .20], DKST, mode="sub", mirror="z"),
                               box("end_head", [3.88, .13, .45], [.18, .26, .028], DKST, mode="sub", mirror="z")], mirror="x"),
             grp("Steps", [box("low", [4.45, .145, 0], [.44, .29, 2.0], ST, round=.06), box("mid", [4.08, .29, 0], [.42, .58, 2.0], ST3, round=.04),
                           box("top", [3.68, .95, 0], [.36, .18, 1.90], ST, round=.08),
                           ], mirror="x"),
             grp("Footings", [box("base", [1.45, .09, .86], [.60, .18, .60], ST2, round=.06), box("block", [1.45, .26, .86], [.46, .18, .46], ST, cone=.16, round=.04)], mirror="xz")]
    top_y = deck(1.45)-.34
    lo, hi = .42, top_y-.20
    ang = math.degrees(math.atan((hi-lo)/1.46)); blen = math.hypot(hi-lo, 1.46)
    trestle = grp("Trestles", [
        box("post", [1.45, (top_y+.30)/2, .84], [.26, top_y-.30, .26], AGW, round=.08, mirror="z"),
        box("cap_beam", [1.45, top_y+.01, 0], [.32, .24, 2.34], DKW, round=.08),
        box("sill_beam", [1.45, .46, 0], [.13, .15, 2.10], DKW, round=.08),
        box("brace", [1.50, (lo+hi)/2+.02, 0], [.09, .12, blen], AGW, rotate=[ang, 0, 0]),
        box("brace_b", [1.40, (lo+hi)/2+.02, 0], [.09, .12, blen], AGW, rotate=[-ang, 0, 0]),
        cyl("pegs", [1.62, top_y, .84], .045, .08, PALE, axis="x", mirror="z", round=.2)], mirror="x")
    planks = grp("Planks", [band("deck", cy, R-.09, R, 0, 2.20, L_, PALE),
                            box("joints", [0, 1.28, 0], [.022, .5, 2.4], AGW, mode="sub", repeat=lin(21, 1, 1, .32, 0, 0))])
    beams = grp("Side_beams", [band("beam", cy, R-.34, R-.07, .98, .18, 3.50, DKW)], mirror="z")
    lattice = grp("Lattice", [box("bar", [0, 1.62, PZ], [.065, 1.3, .065], AGW, repeat=lin(29, 1, 1, .20, 0, 0)),
                              cyl("top_clip", [0, cy, PZ], R+.66, 1, AGW, axis="z", mode="intersect"),
                              cyl("foot_clip", [0, cy, PZ], R, 1.2, AGW, axis="z", mode="sub")], mirror="z")
    rails = grp("Rails", [band("foot", cy, R+.06, R+.16, PZ, .12, 2.9, DKW), band("hand", cy, R+.66, R+.79, PZ, .17, 3.30, VERM)], mirror="z")
    bench = grp("Benches", [band("seat", cy, R+.38, R+.45, .66, .40, 2.72, PALE),
                            box("slat_gaps", [0, deck(0)+.2, .66], [7, 1.6, .035], DKW, mode="sub", repeat=lin(1, 1, 2, 0, 0, .13)),
                            band("back_low", cy, R+.56, R+.65, .84, .05, 2.72, PALE), band("back_high", cy, R+.71, R+.82, .85, .05, 2.72, PALE),
                            box("leg", [1.9, deck(1.9)+.19, .62], [.09, .42, .30], DKW, mirror="x"),
                            box("leg_mid", [0, deck(0)+.19, .62], [.09, .42, .30], DKW),
                            box("back_post", [.48, deck(.48)+.62, .87], [.06, .48, .06], DKW, mirror="x")], mirror="z")
    def post(n, x):
        y0 = deck(x)-.32
        return box(n, [x, (y0+plate-.1)/2, PZ], [.19, plate-.1-y0, .19], VERM, round=.06, mirror="xz")
    def bracket(n, x):
        return grp(n, [box("arm", [x, plate-.22, PZ], [.70, .17, .15], DKW, round=.04),
                       cyl("scallop", [x+.36, plate-.33, PZ], .11, .4, DKW, axis="z", mode="sub"),
                       cyl("scallop_b", [x-.36, plate-.33, PZ], .11, .4, DKW, axis="z", mode="sub")], mirror="xz")
    ty = plate-.44
    frame = [post("post_in", PX[0]), post("post_out", PX[1]), box("newel", [3.30, deck(3.3)+.36, PZ], [.22, 1.04, .22], VERM, round=.08, mirror="xz"),
             box("plate_beam", [0, plate-.07, PZ], [6.1, .15, .16], DKW, round=.05, mirror="z"),
             bracket("bracket_in", PX[0]), bracket("bracket_out", PX[1]),
             grp("Ties", [box("tie", [PX[0], ty, 0], [.12, .16, 2.20], DKW, round=.05), box("tie_end", [PX[1], ty, 0], [.12, .16, 2.20], DKW, round=.05),
                          box("strut", [PX[0], (ty+plate)/2+.2, 0], [.12, .55, .12], AGW)], mirror="x"),
             box("tie_mid", [0, plate-.14, 0], [.13, .16, 2.20], DKW, round=.05),
             grp("Knees", [box("knee", [PX[1]-.25, plate-.45, PZ], [.10, .62, .10], AGW, rotate=[0, 0, 45]), box("knee_in", [PX[0]+.25, plate-.45, PZ], [.10, .62, .10], AGW, rotate=[0, 0, -45])], mirror="xz"),
             grp("Under_roof", a.timber(W, 19, PALE, DKW), at=[0, eave, 0], mirror="z"),
             grp("Gables", [box("infill", [PX[1], (ty+eave+a.H)/2+.06, 0], [.07, eave+a.H-ty-.12, 2*PZ], PLAS),
                            cyl("under_cut", [PX[1], eave+a.yc, a.zc], a.R+a.t-.01, 1, PLAS, axis="x", mode="sub", mirror="z"),
                            box("king_post", [PX[1]+.04, (ty+eave+a.H)/2, 0], [.07, eave+a.H-ty-.14, .13], DKW),
                            box("collar", [PX[1]+.04, plate, 0], [.07, .11, 1.6], DKW)], mirror="x"),
             grp("Pendant", [box("gegyo", [W/2+.01, eave+a.H-.27, 0], [.07, .26, .26], DKW, rotate=[45, 0, 0], round=.1)], mirror="x")]
    wood = [trestle, planks, beams, lattice, rails, bench, *frame]
    tile = [gable_roof("Roof", W, a.D, a.H, TILE, TILE2, at=(0, eave, 0), pitch=.25)]
    gib = [[.10, 0], [.11, .035], [.07, .07], [.12, .14], [.13, .19], [.10, .26], [.04, .31], [0, .36]]
    ly = ty-.52
    metal = [grp("Giboshi", [lathe("cap", [3.30, deck(3.3)+1.05, PZ], [[r, v-.18] for r, v in gib], BRZ),
                             box("band", [3.30, deck(3.3)+.86, PZ], [.25, .08, .25], IRON, round=.1),
                             box("beam_shoe", [3.50, deck(3.4)-.21, .98], [.10, .30, .22], IRON, round=.1)], mirror="xz"),
             grp("Lantern_iron", [cyl("rod", [0, (ly+.34+plate-.14)/2, 0], .045, plate-.14-ly-.34, IRON), lathe("hat", [0, ly+.29, 0], [[.33, -.07], [.20, .01], [.05, .09]], IRON),
                                  cyl("foot", [0, ly-.26, 0], .18, .08, IRON, round=.2),
                                  box("ribs", [0, ly, 0], [.035, .48, .035], IRON, repeat=rad(6, .225)),
                                  lathe("knob", [0, ly-.35, 0], [[0, -.07], [.06, 0], [.05, .06]], BRZ)])]
    accent = [lathe("paper", [0, ly, 0], [[.15, -.24], [.22, -.10], [.23, .05], [.19, .18], [.14, .24]], "#ffd27a")]
    about = ("Rokyo covered bridge: a humped plank deck on curved side beams, on fitted stone abutments with steps and two post-and-cap-beam trestles with crossed braces, pegs and cut footings. "
             "Lattice railing with slatted benches and backs. Vermilion posts with carved bracket arms, tiled gable roof, plaster gables, a hanging lantern in the middle bay.")
    return about, scaled([L("Wood", wood, .75), L("Tile", tile, .6), L("Stone", stone, .9), L("Metal", metal, .4, 1), L("Accent", accent, .5)], .93)


def gate_palisade_kido():
    PX, H = 1.28, 3.42
    POST, SH = "#7a5238", "#9a7452"
    bx, bz = 3.42, .74
    stone = [grp("Footings", [box("stone", [PX, .14, 0], [.66, .28, .66], ST2, cone=.18, round=.08),
                              box("end_stone", [3.30, .11, 0], [.44, .22, .44], ST2, cone=.18, round=.08)], mirror="x"),
             grp("Hearth_slabs", [box("slab", [bx, .06, .62], [.88, .12, 1.06], ST, round=.12)], mirror="x"),
             grp("Sill", [box("sill", [0, .05, 0], [2.3, .10, .50], ST, round=.1), box("joint", [0, .05, 0], [.022, .3, .8], ST, mode="seam", blend=.03)])]
    posts = grp("Posts", [grp("gate_post", [box("post", [0, H/2+.1, 0], [.36, H-.2, .36], POST, round=.03),
                                            box("chamfer", [.18, 1.55, .18], [.10, 1.85, .10], SH, rotate=[0, 45, 0], mode="sub", mirror="xz"),
                                            box("adze", [0, .98, .215], [.5, .30, .10], SH, rotate=[14, 0, 0], mode="sub", mirror="z")], at=[PX, 0, 0]),
                          box("end_post", [3.30, 1.20, 0], [.24, 2.25, .24], POST, round=.06),
                          box("end_cap", [3.30, 2.38, 0], [.28, .14, .28], AGW, cone=.4, round=.05)], mirror="x")
    cross = grp("Crossbar", [box("nuki", [0, 2.80, 0], [3.50, .24, .18], AGW, round=.04),
                             box("lintel", [0, 2.48, 0], [2.3, .13, .14], DKW, round=.04),
                             box("wedge", [PX+.24, 2.95, 0], [.10, .10, .24], DKW, mirror="x"),
                             box("end_cut", [1.75, 2.68, 0], [.20, .16, .4], AGW, mode="sub", rotate=[0, 0, 38], mirror="x")])
    ridge, th = 3.80, 28
    cap = grp("Cap_roof", [grp("slope", [box("slab", [0, 0, .36], [3.52, .09, .76], "#8d7355"),
                                         box("courses", [0, .05, .45], [3.6, .045, .022], DKW, mode="sub", repeat=lin(1, 1, 4, 0, 0, .165)),
                                         box("splits", [0, .05, .38], [.018, .045, .9], DKW, mode="sub", repeat=lin(15, 1, 1, .23, 0, 0))], at=[0, ridge, 0], rotate=[th, 0, 0])], mirror="z")
    frame_top = grp("Roof_frame", [box("ridge_beam", [0, ridge+.045, 0], [3.66, .12, .18], DKW, round=.1),
                                   box("barge", [1.78, ridge-.20, .35], [.07, .13, .80], DKW, rotate=[th, 0, 0], mirror="xz"),
                                   box("block", [PX, 3.57, 0], [.18, .40, .18], DKW, mirror="x"),
                                   box("eave_beam", [PX, 3.40, 0], [.16, .13, .98], DKW, round=.06, mirror="x")])
    board = grp("Name_board", [box("frame", [0, 2.70, .17], [1.00, .46, .07], DKW, round=.06),
                               box("panel", [0, 2.70, .215], [.86, .32, .05], SH, mode="sub"),
                               box("glyph", [0, 2.70, .185], [.12, .22, .03], IRON, repeat=lin(3, 1, 1, .24, 0, 0)),
                               box("hanger", [.34, 2.97, .12], [.05, .16, .07], IRON, mirror="x")])
    leaf = grp("Leaf", [box("stile_hinge", [1.00, 1.22, 0], [.18, 2.24, .16], AGW, round=.06),
                        box("stile_latch", [.135, 1.22, 0], [.18, 2.24, .16], AGW, round=.06),
                        box("rail_low", [.565, .36, 0], [.90, .22, .14], AGW, round=.05),
                        box("rail_mid", [.565, 1.26, 0], [.90, .20, .14], AGW, round=.05),
                        box("rail_top", [.565, 2.02, 0], [.90, .20, .14], AGW, round=.05),
                        grp("bars", [box("bar", [0, 1.27, 0], [.09, 2.14, .09], PALE, round=.04),
                                     box("point", [0, 2.42, 0], [.09, .17, .09], PALE, cone=.85)], at=[.565, 0, 0], repeat=lin(3, 1, 1, .19, 0, 0)),
                        grp("brace", [box("brace", [.565, .81, .085], [.13, 1.02, .07], DKW, rotate=[0, 0, 43], round=.05)]),
                        grp("brace_up", [box("brace", [.565, 1.64, .085], [.13, .92, .07], DKW, rotate=[0, 0, 52], round=.05)])], mirror="x")
    metal_gate = grp("Straps", [box("strap_low", [.72, .36, .09], [.78, .11, .045], IRON, round=.1),
                                box("strap_top", [.72, 2.02, .09], [.78, .11, .045], IRON, round=.1),
                                cyl("strap_tip", [.33, 1.19, .09], .085, .045, IRON, axis="z", round=.2, repeat=lin(1, 2, 1, 0, 1.66, 0)),
                                box("studs", [.74, 1.19, .12], [.06, .06, .05], IRON, round=.3, repeat=lin(3, 2, 1, .22, 1.66, 0)),
                                cyl("pintle", [1.11, .36, .06], .08, .26, IRON, round=.1), cyl("pintle_top", [1.11, 2.02, .06], .08, .26, IRON, round=.1),
                                ring_pull("pull", [.17, 1.27, .11]),
                                box("shoe", [PX, .43, 0], [.40, .32, .40], IRON, round=.05),
                                box("post_band", [PX, 3.12, 0], [.40, .11, .40], IRON, round=.08),
                                box("bracket", [.62, 1.50, -.16], [.14, .34, .22], IRON, round=.05)], mirror="x")
    lockbar = box("Lock_bar", [0, 1.50, -.195], [1.90, .18, .15], DKW, round=.05)
    fence_rails = grp("Fence_rails", [box("rail_low", [2.35, .60, .11], [1.95, .12, .08], DKW, round=.1),
                                      box("rail_high", [2.35, 1.60, .11], [1.95, .12, .08], DKW, round=.1)], mirror="x")
    def stake(n, h, m):
        return grp(n, [cyl("culm", [0, h/2, 0], .080, h, BAM),
                       box("slice", [0, h+.02, 0], [.3, .16, .42], PLAS, mode="sub", rotate=[38, 0, 0]),
                       cyl("node", [0, h*.5-.08, 0], .092, .04, AGW, round=.2, repeat=lin(1, 3, 1, 0, h*.31, 0))],
                   at=[2.33, 0, 0], repeat=lin(m, 1, 1, .36, 0, 0))
    bamboo = grp("Palisade", [stake("tall", 2.22, 5), stake("short", 2.02, 4)], mirror="x")
    knot = lambda n, y: grp(n, [cyl("band", [0, y, 0], .096, .08, STRAW, round=.2),
                                box("front_a", [0, y, .165], [.045, .27, .04], STRAW, rotate=[0, 0, 42], round=.3),
                                box("front_b", [0, y, .165], [.045, .27, .04], STRAW, rotate=[0, 0, -42], round=.3),
                                box("back_a", [0, y, -.09], [.045, .22, .04], STRAW, rotate=[0, 0, 42], round=.3),
                                box("back_b", [0, y, -.09], [.045, .22, .04], STRAW, rotate=[0, 0, -42], round=.3)], at=[2.33, 0, 0], repeat=lin(5, 1, 1, .36, 0, 0))
    straw = [grp("Lashings", [knot("low", .60), knot("high", 1.60)], mirror="x"),
             grp("Post_ties", [box("wrap", [PX, 2.80, 0], [.40, .07, .40], STRAW, round=.3, repeat=lin(1, 3, 1, 0, .085, 0))], mirror="x")]
    legs = [{"name": f"leg{i}", "brush": "cylinder", "from": [bx+.36*c, .10, bz+.36*s], "to": [bx+.06*c, 1.00, bz+.06*s], "radius": .075, "color": IRON, "blend": 0, "round": .2}
            for i, (c, s) in enumerate([(0, 1), (.866, -.5), (-.866, -.5)])]
    basket = [grp("Basket", [grp("cage", [lathe("bowl", [bx, 1.19, bz], [[.20, -.22], [.34, -.06], [.39, .22]], IRON),
                                          lathe("hollow", [bx, 1.27, bz], [[.12, -.20], [.28, -.06], [.34, .22]], IRON, mode="sub"),
                                          box("slots", [bx, 1.22, bz], [.075, .24, .12], IRON, mode="sub", round=.3, repeat=rad(9, .34))]),
                             ring("rim", 1.38, 1.47, .43, .34, IRON, at=(bx, 0, bz)),
                             ring("foot_ring", .42, .50, .27, .18, IRON, at=(bx, 0, bz)), *legs], mirror="x")]
    log = lambda n, p, q, c: grp(n, [{"name": "round", "brush": "cylinder", "from": p, "to": q, "radius": .075, "color": c, "blend": 0, "round": .1}])
    fire = [grp("Fire", [lathe("embers", [bx, 1.33, bz], [[.14, -.17], [.33, .02], [.30, .10], [.14, .19], [0, .21]], "#ff7a1e"),
                         log("log_a", [bx-.24, 1.30, bz-.08], [bx+.24, 1.86, bz+.06], "#d9a066"),
                         log("log_b", [bx+.25, 1.32, bz+.06], [bx-.22, 1.82, bz-.06], "#b9783f"),
                         log("log_c", [bx-.02, 1.32, bz+.26], [bx+.05, 1.84, bz-.18], "#e8b478"),
                         box("glow", [bx, 1.54, bz], [.10, .10, .10], "#ffc23c", rotate=[35, 45, 0], round=.2, repeat=rad(5, .19))], mirror="x")]
    wood = [posts, cross, cap, frame_top, board, leaf, lockbar, fence_rails, bamboo]
    about = ("Kido: two chamfered squared posts in iron shoes on stone footings, a through nuki with wedges, a small shingled two-slope cap roof on blocks and eave beams, a hanging name board. "
             "Heavy barred leaves (one built, mirrored) with braces and iron strap hinges; a heavy bar in brackets on the back. Cut bamboo runs on front rails with crossed knots at every second pole. "
             "Two stocky slotted iron fire baskets with embers and split logs.")
    return about, [L("Wood", wood, .8), L("Metal", [metal_gate, *basket], .4, 1), L("Straw", straw, .9), L("Stone", stone, .9), L("Accent", fire, .5)]


def ring_pull(n, at):
    return grp(n, [cyl("o", [0, 0, 0], .09, .03, IRON, axis="z", round=.2), cyl("i", [0, 0, 0], .055, .2, IRON, axis="z", mode="sub")], at=at)


TABLE = {"bridge_megane": ("bridges", bridge_megane), "bridge_roofed": ("bridges", bridge_roofed), "gate_palisade_kido": ("gates", gate_palisade_kido)}
if __name__ == "__main__":
    for i in sys.argv[1:] or TABLE:
        cat, f = TABLE[i]
        d = ROOT/"japanese/architecture"/cat/i/"candidates"
        n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = f()
        json.dump({"about": about, "layers": layers}, open(d/f"c{n:02d}.json", "w", newline="\n"), indent=1)
        print(i, f"c{n:02d}")
