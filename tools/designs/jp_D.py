"""Japanese second pass, batch D: roofed pulley well, nodate tea seat, daihachi cart.
    python tools/designs/jp_D.py [id ...]   -> writes candidates/cNN.json"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from sdfkit import *

ROOT = here.parents[2]
VERM, DT, AT, PT, PLA = "#b8432f", "#5b3b28", "#8a6242", "#b58a5c", "#e6dfcd"
TILE, TILE2, ST, ST2, DST = "#6d7787", "#59626f", "#9a9c94", "#7d8079", "#5f635f"
STRAW, THATCH, BAMB, BRZ, GOLD, IRON = "#d9bf7a", "#b09a5e", "#a8a35a", "#6f7f5f", "#c39a3c", "#3b3f45"
BLACK = "#2a2826"


def shingle_roof(w, d, y, ang, rows, per):
    """Shingle gable, ridge along x: one slope of staggered courses, mirrored in z."""
    H = d*math.tan(math.radians(ang)); LEN = d/math.cos(math.radians(ang)); st = LEN/rows; p = w/per
    side = [box("deck", [0, 0, 0], [w-.06, .05, LEN+.04], DT)]
    for i in range(rows):
        side.append(grp(f"course_{i+1}", [box("shingle", [0, 0, 0], [p-.016, .045, st*1.35], TILE if i % 2 else TILE2, repeat=lin(per+(i % 2), 1, 1, p, 0, 0))], at=[0, .045, LEN/2-st*(i+.5)], rotate=[4, 0, 0]))
    side.append(box("ends", [0, 0, 0], [w, 1, LEN+1], TILE, mode="intersect"))
    return grp("Roof", [grp("slope", side, at=[0, y+H/2, d/2], rotate=[ang, 0, 0])], mirror="z"), H


def torus(n, at, major, minor, c, **k):
    return {"name": n, "preset": "torus", "at": list(at), "major": major, "minor": minor, "color": c, **k}
def seam(n, at, size, c, d=.016, **k): return box(n, at, size, c, mode="seam", **{**k, "blend": d})


def well_tsurube():
    stone = [grp("Apron", [box("slab", [0, .08, .12], [2.6, .16, 2.3], ST2, round=.03),
                           grp("kerb", [box("o", [0, .19, .12], [2.6, .10, 2.3], ST, round=.2), box("i", [0, .19, .12], [2.34, .3, 2.04], ST, mode="sub")]),
                           box("drain", [0, .17, 1.0], [.22, .14, 1.1], DST, mode="sub"),
                           seam("joints_a", [.31, .1, .1], [1.13, .2, 3], DST, rotate=[0, 4, 0]), seam("joints_b", [-.78, .1, .5], [.72, .2, .8], DST, rotate=[0, -6, 0]),
                           seam("joints_c", [.1, .1, .86], [3, .2, .0 + .3], DST, rotate=[0, -3, 0]), seam("joints_d", [.9, .1, -.33], [.9, .2, .76], DST, rotate=[0, 5, 0])]),
             grp("Curb", [box("mass", [0, .53, 0], [1.42, .74, 1.42], ST, cone=.05, round=.02), box("rim", [0, .93, 0], [1.46, .13, 1.46], ST, round=.45),
                          box("bore", [0, .6, 0], [1.0, 1.2, 1.0], ST2, mode="sub", round=.03),
                          seam("courses", [0, .535, 0], [3, .25, 3], DST, d=.022), seam("lap_low", [0, .285, 0], [.92, .25, 3], DST, d=.022), seam("lap_mid", [0, .535, 0], [3, .25, .92], DST, d=.022), seam("lap_high", [0, .765, 0], [.92, .21, 3], DST, d=.022)]),
             grp("post_bases", [box("base", [1.02, .22, 0], [.36, .2, .42], DST, cone=.18, round=.05)], mirror="x")]
    water = [box("water", [0, .48, 0], [1.02, .04, 1.02], "#1d3540")]
    H_eave, ang, d = 2.92, 33, .62
    roof, H = shingle_roof(2.7, d, H_eave, ang, 4, 11)
    top = H_eave+H; LEN = d/math.cos(math.radians(ang))
    wood = [grp("Posts", [box("post", [1.02, 1.60, 0], [.17, 2.66, .17], AT), box("cross_arm", [1.02, H_eave, 0], [.13, .12, 1.02], DT), box("king", [1.02, H_eave+.2, 0], [.11, .40, .11], AT),
                          box("brace", [.79, 2.29, 0], [.09, .52, .10], DT, rotate=[0, 0, 45]), box("wedge", [1.18, 2.50, 0], [.055, .30, .06], PT, rotate=[0, 0, 7]), box("peg", [1.02, 2.50, .09], [.05, .05, .04], PT)], mirror="x"),
            box("tie_beam", [0, 2.50, 0], [2.52, .16, .12], DT), box("plate", [0, H_eave+.08, .44], [2.5, .09, .09], DT, mirror="z"),
            box("ridge_beam", [0, top-.05, 0], [2.5, .12, .10], DT), box("ridge_cap", [0, top+.09, 0], [2.8, .11, .20], AT, round=.2),
            grp("rafters", [box("rafter", [0, H_eave+H/2-.06, d/2], [.07, .07, LEN+.05], PT, rotate=[ang, 0, 0])], mirror="z", repeat=lin(6, 1, 1, .5, 0, 0)),
            grp("barge", [grp("b", [box("board", [1.37, H_eave+H/2+.02, d/2], [.06, .15, LEN+.06], AT, rotate=[ang, 0, 0])], mirror="z")], mirror="x"),
            grp("gegyo", [grp("turn", [almond("drop", [0, 0, 0], .11, .19, .05, PT), cyl("eye", [0, .02, 0], .038, .2, DT, axis="z", mode="sub"), cyl("boss", [0, .14, 0], .045, .09, DT, axis="z")], rotate=[0, 90, 0])], at=[1.42, top-.19, 0], mirror=None)]
    g = wood[-1]; g.pop("mirror"); wood[-1] = grp("gegyos", [g], mirror="x")
    WY, R = 2.00, .28
    wheel = grp("Wheel", [grp("rim", [cyl("o", [0, 0, 0], R+.04, .13, AT, axis="z"), cyl("i", [0, 0, 0], R-.07, .3, AT, axis="z", mode="sub"),
                                      grp("groove", [cyl("o", [0, 0, 0], R+.1, .06, DT, axis="z"), cyl("i", [0, 0, 0], R-.012, .2, DT, axis="z", mode="sub")], mode="sub")]),
                          box("spoke", [0, 0, 0], [.055, .17, .065], PT, repeat=rad(6, .14, "z")), cyl("hub", [0, 0, 0], .085, .16, DT, axis="z")], at=[0, WY, 0])
    wood += [wheel, grp("yoke", [box("cheek", [0, 2.22, .11], [.10, .50, .05], DT)], mirror="z")]
    buckets, hoops, ropes = [], [], []
    for nm, x, yb in (("low", -R, .80), ("high", R, 1.16)):
        buckets.append(grp(f"bucket_{nm}", [lathe("pail", [0, .17, 0], [[.172, -.17], [.185, .17]], PT), cyl("hollow", [0, .27, 0], .155, .26, AT, mode="sub"),
                                            box("staves", [0, .17, 0], [.012, .4, .05], DT, mode="sub", repeat=rad(12, .19)), box("ears", [.175, .37, 0], [.04, .10, .08], AT, mirror="x"),
                                            box("handle", [0, .39, 0], [.36, .035, .045], DT)], at=[x, yb, 0]))
        hoops.append(ring(f"hoops_{nm}", .06, .10, .195, .163, IRON, at=[x, yb+.09, 0], repeat=lin(1, 2, 1, 0, .18, 0)))
        ropes += [cyl(f"fall_{nm}", [x, (WY+yb+.42)/2, 0], .022, WY-yb-.42, STRAW), cyl(f"knot_{nm}", [x, yb+.392, 0], .038, .085, THATCH, axis="x", round=.4), ball(f"hitch_{nm}", [x, yb+.44, 0], [.065, .075, .065], THATCH)]
    wood += buckets
    metal = hoops + [cyl("axle", [0, WY, 0], .035, .34, IRON, axis="z"), cyl("hub_cap", [0, WY, .09], .05, .04, IRON, axis="z", mirror="z"), box("strap", [0, 2.50, 0], [.14, .19, .15], IRON)]
    straw = [grp("rope_over", [cyl("o", [0, WY, 0], R+.022, .044, STRAW, axis="z"), cyl("i", [0, WY, 0], R-.022, .2, STRAW, axis="z", mode="sub"), box("upper", [0, WY+.5, 0], [1, 1, 1], STRAW, mode="intersect")]), *ropes,
             ring("coil", .16, .20, .19, .12, STRAW, round=.3, at=[.72, 0, .92], repeat=lin(1, 3, 1, 0, .045, 0))]
    about = ("Mass: kerbed stone apron, one square stone curb with a rounded rim, two posts, shingle gable raised high. Cut: curb bore, lapped-corner and course joints (seam), worn apron joints (seam), drain channel through the kerb, wheel groove, staves. "
             "Water sits low inside. Pegged tie beam with wedged tenons, gegyo on each gable. Rope runs in the pulley groove and is hitched to both bucket handles.")
    return about, [L("Stone", stone, .95), L("Glass", water, .05), L("Wood", wood, .8), L("Tile", [roof], .7), L("Metal", metal, .4, 1), L("Straw", straw, .9)]


def scaled(o, k, p=(0, 0, 0)):
    """Scale a shape about pivot p (children are in their parent's frame, so only the top one moves)."""
    o = dict(o); o["at"] = [p[i]+(o["at"][i]-p[i])*k for i in range(3)]
    if "size" in o: o["size"] = [x*k for x in o["size"]]
    if "profile" in o: o["profile"] = [[r*k, h*k] for r, h in o["profile"]]
    if "repeat" in o:
        r = dict(o["repeat"])
        if "radius" in r: r["radius"] *= k
        if "steps" in r: r["steps"] = [x*k for x in r["steps"]]
        o["repeat"] = r
    if "children" in o: o["children"] = [scaled(c, k) for c in o["children"]]
    return o


def tea_set_nodate():
    PX, PZ, CY_, R = -.52, -.22, 2.12, 1.02
    PROF = [[R, -.20], [.82, -.07], [.56, .06], [.30, .15], [.02, .21]]
    dome = lambda n, dy, c, **k: lathe(n, [0, dy, 0], PROF, c, **k)
    band = lambda n, r0, r1, c, **k: grp(n, [cyl("o", [0, 0, 0], r1, 1, c), cyl("i", [0, 0, 0], r0, 2, c, mode="sub")], **k)
    def spokes(n, num, w, c, **k): return grp(n, [grp("s", [box("bar", [0, 0, R/2], [w, 1.2, R], c)], repeat=rad(num, .001))], **k)
    umbrella = grp("Canopy", [grp("paper", [dome("outer", 0, VERM), dome("under", -.045, "#8f2f22", mode="sub"), band("painted_band", .76, .90, "#5e1c16", mode="paint")]),
                              grp("folds", [dome("o", .012, "#d4604a"), dome("u", -.012, "#d4604a", mode="sub"), spokes("clip", 24, .02, "#d4604a", mode="intersect")])], at=[PX, CY_, PZ])
    felt = "#a8382c"
    acc = [umbrella,
           torus("rolled_rim", [PX, CY_-.215, PZ], R, .032, "#3a1a16"),
           box("ground_mat", [.08, .014, .10], [2.08, .028, 1.32], "#6a241e"),
           grp("mat_border", [box("o", [0, 0, 0], [1.98, .016, 1.22], GOLD), box("i", [0, 0, 0], [1.88, .1, 1.12], GOLD, mode="sub")], at=[.08, .032, .10]),
           grp("Felt", [box("sheet", [0, .385, 0], [1.90, .25, .84], felt, round=.12), box("inside", [0, .30, 0], [1.83, .30, .77], "#7a2a22", mode="sub"),
                        cyl("folds_front", [0, .32, .525], .13, .24, felt, mode="sub", repeat=lin(5, 1, 1, .38, 0, 0)),
                        cyl("folds_end", [1.055, .32, .08], .13, .24, felt, mode="sub"), box("hem", [0, .29, 0], [2.0, .025, 1.0], GOLD, mode="paint")], at=[.08, 0, .34]),
           box("cushion", [-.58, .545, .34], [.42, .07, .46], "#4a5578", round=.3)]
    y0 = CY_-.215
    wood = [cyl("pole", [PX, 1.21, PZ], .045, 2.22, DT), cyl("pole_joint", [PX, 1.26, PZ], .058, .10, BLACK), cyl("runner", [PX, 1.65, PZ], .085, .14, BLACK), cyl("runner_top", [PX, 1.94, PZ], .075, .10, BLACK),
            spokes_under(PX, CY_, PZ, R, PROF),
            grp("struts", [box("strut", [0, 0, .31], [.024, .024, .76], AT, rotate=[-35, 0, 0])], at=[PX, 1.885, PZ], repeat=rad(8, .001)),
            grp("struts_inner", [grp("t", [box("strut", [0, 0, .17], [.022, .022, .43], PT, rotate=[-36, 0, 0])], rotate=[0, 22.5, 0])], at=[PX, 2.065, PZ], repeat=rad(8, .001)),
            grp("rib_caps", [ball("cap", [0, 0, R+.03], [.055, .055, .07], PT)], at=[PX, y0-.03, PZ], repeat=rad(16, .001)),
            lathe("cap", [PX, CY_+.21, PZ], [[.16, -.07], [.11, 0], [.05, .03], [.05, .07], [0, .11]], BLACK),
            grp("Cross_foot", [box("beam_x", [0, .11, 0], [.72, .10, .13], DT, round=.08), box("beam_z", [0, .112, 0], [.13, .10, .72], DT, round=.08),
                               grp("wedges", [box("wedge", [0, .27, .14], [.06, .30, .07], AT, rotate=[-34, 0, 0])], repeat=rad(4, .001)), cyl("collar", [0, .20, 0], .085, .12, BLACK)], at=[PX, 0, PZ]),
            grp("Bench", [box("frame_top", [0, .455, 0], [1.80, .06, .74], AT),
                          grp("legs", [box("leg", [.85, .23, .31], [.10, .46, .10], DT)], mirror="xz"),
                          grp("lattice_long", [box("panel", [0, .23, .315], [1.62, .30, .04], AT), box("holes", [0, .23, .315], [.135, .22, .2], AT, mode="sub", repeat=lin(9, 1, 1, .175, 0, 0)), box("mid_rail", [0, .23, .315], [1.62, .03, .035], AT)], mirror="z"),
                          grp("lattice_end", [box("panel", [.845, .23, 0], [.04, .30, .54], AT), box("holes", [.845, .23, 0], [.2, .22, .12], AT, mode="sub", repeat=lin(1, 1, 3, 0, 0, .16)), box("mid_rail", [.845, .23, 0], [.035, .03, .54], AT)], mirror="x"),
                          box("foot_rail", [0, .06, .31], [1.62, .05, .05], DT, mirror="z")], at=[.08, 0, .34])]
    K, PIV = 1.3, (.40, .51, .36)
    tea_wood = [grp("Tray", [box("base", [0, .535, 0], [.62, .05, .40], BLACK, round=.04), box("well", [0, .565, 0], [.56, .04, .34], "#7a2a20", mode="sub"),
                             box("handhold", [.31, .54, 0], [.08, .025, .14], "#1c1a19", mode="sub")], at=[.40, 0, .36]),
                grp("Whisk", [lathe("handle", [0, .555, 0], [[.035, -.035], [.038, .035]], BAMB), lathe("tines", [0, .655, 0], [[.032, -.065], [.06, -.01], [.062, .03], [.048, .065]], PT),
                              box("slits", [0, .68, 0], [.008, .10, .05], AT, mode="sub", repeat=rad(12, .055)), cyl("crown", [0, .70, 0], .03, .10, AT, mode="sub"), cyl("thread", [0, .60, 0], .042, .022, BLACK)], at=[.53, 0, .30]),
                grp("Caddy", [lathe("jar", [0, .605, 0], [[.055, -.065], [.07, -.02], [.07, .03], [.05, .065]], BLACK), seam("lid_line", [0, .70, 0], [.3, .13, .3], GOLD, d=.008)], at=[.56, 0, .47]),
                cyl("ladle_shaft", [.36, .565, .50], .012, .34, BAMB, axis="x"), cyl("ladle_cup", [.20, .57, .50], .035, .06, BAMB)]
    for o in tea_wood:
        o2 = scaled(o, K, PIV)
        if o["name"] == "ladle_shaft": o2["size"] = [o["size"][0]*K, o["size"][1]*K, o["size"][2]*K]
        wood.append(o2)
    cer = [scaled(o, K, PIV) for o in [
           grp("Tea_bowl", [lathe("body", [0, .625, 0], [[.07, -.065], [.105, -.04], [.12, .02], [.115, .075]], PLA), cyl("foot_cut", [0, .555, 0], .10, .03, PLA, mode="sub"), cyl("foot", [0, .565, 0], .06, .035, "#8a6a50"),
                            cyl("hollow", [0, .69, 0], .10, .13, "#d8cdb4", mode="sub"), cyl("tea", [0, .635, 0], .102, .02, BAMB)], at=[.27, 0, .33]),
           grp("Sweets", [box("plate", [0, .525, 0], [.24, .03, .24], TILE, round=.1), ball("sweet_a", [-.04, .56, -.02], [.09, .065, .09], "#e3a0a0"), ball("sweet_b", [.05, .555, .04], [.08, .06, .08], PLA)], at=[-.01, 0, .46])]]
    stone = [grp("Foot_stone", [box("block", [0, .035, 0], [.80, .07, .80], ST, round=.08), seam("socket_line", [0, .1, 0], [.54, .2, .54], DST, d=.012)], at=[PX, 0, PZ])]
    about = ("Mass: curved red paper dome on a stout pole in a cross foot on a dressed stone, felt-draped bench, tray of tea things. Cut: dome underside, felt folds, lattice openings, tray well, bowl hollow, whisk slits. "
             "Repeats: 24 paper folds and 16 ribs under the dome with capped ends, two rings of struts, wedges. Rolled rim and dark painted band at the edge.")
    return about, [L("Accent", acc, .9), L("Wood", wood, .7), L("Ceramic", cer, .25), L("Stone", stone, .95)]


def spokes_under(px, cy, pz, R, PROF):
    d = lambda n, dy, c, **k: lathe(n, [0, dy, 0], PROF, c, **k)
    return grp("ribs", [d("o", -.035, PT), d("u", -.078, PT, mode="sub"), grp("clip", [grp("s", [box("bar", [0, 0, (R+.04)/2], [.03, 1.2, R+.04], PT)], repeat=rad(16, .001))], mode="intersect")], at=[px, cy, pz])


def cart_daihachi():
    AX, WR, AY, BZ_, WZ = -.30, .60, .625, .40, .66
    wheel = grp("wheel", [grp("felloe", [cyl("o", [0, 0, 0], WR, .13, AT, axis="z"), cyl("i", [0, 0, 0], WR-.14, .4, AT, axis="z", mode="sub"),
                                         grp("joints", [box("joint", [0, 0, 0], [.02, .18, .3], DT, repeat=rad(7, WR-.07, "z"))], mode="seam", blend=.022, rotate=[0, 0, 360/28])]),
                          box("spoke", [0, 0, 0], [.055, .37, .06], PT, repeat=rad(14, .28, "z")),
                          grp("hub", [lathe("turned", [0, 0, 0], [[.075, -.18], [.105, -.14], [.145, -.07], [.145, .07], [.105, .14], [.075, .18]], DT)], rotate=[90, 0, 0])], at=[AX, AY, WZ])
    BY = .80; TA = 6; sl = math.sin(math.radians(TA))
    shaft_y = lambda x: BY+max(0, x-.95)*sl
    wood = [grp("Wheels", [wheel], mirror="z"),
            cyl("axle", [AX, AY, 0], .062, 1.80, DT, axis="z"),
            grp("saddle", [box("block", [AX, .695, BZ_], [.52, .15, .19], DT, round=.08), box("notch", [AX, .61, BZ_], [.15, .06, .4], AT, mode="sub")], mirror="z"),
            grp("shafts", [box("beam", [-.245, BY, BZ_], [2.51, .13, .12], AT), box("sweep", [1.52, BY+.575*sl, BZ_], [1.17, .11, .105], AT, rotate=[0, 0, TA], round=.1)], mirror="z"),
            box("pull_bar", [2.02, shaft_y(2.02), 0], [.10, .10, 1.08], DT, round=.3),
            box("slats", [-.38, BY+.085, 0], [.17, .045, .96], PT, repeat=lin(11, 1, 1, .20, 0, 0)),
            box("end_beam", [-1.44, BY, 0], [.12, .13, .98], DT), box("front_beam", [.80, BY, 0], [.12, .11, .84], DT), box("shaft_tie", [1.30, shaft_y(1.30), 0], [.09, .08, .80], DT),
            grp("stakes", [box("stake", [-1.40, 1.02, .45], [.07, .34, .07], DT), box("stake_front", [.76, .99, .45], [.07, .28, .07], DT)], mirror="z"),
            box("tail_rail", [-1.40, 1.13, 0], [.06, .07, .98], AT),
            grp("Prop", [box("strut", [1.37, .42, 0], [.08, .80, .10], DT, rotate=[0, 0, 8]), box("cheek", [1.31, .80, .085], [.12, .16, .05], AT, mirror="z"), box("shoe", [1.43, .03, 0], [.16, .06, .18], AT)]),
            grp("cleats", [box("cleat", [-.81, BY, .485], [.14, .05, .07], DT, round=.3, repeat=lin(2, 1, 1, .54, 0, 0))], mirror="z")]
    TOP = BY+.107
    CASKS = dict(at=[-.81, TOP, 0], repeat=lin(2, 1, 1, .54, 0, 0))
    wood += [grp("casks", [lathe("body", [0, .27, 0], [[.205, -.27], [.245, -.12], [.255, .02], [.235, .17], [.215, .27]], PT), cyl("lid_cut", [0, .55, 0], .185, .07, AT, mode="sub"),
                           box("lid_joints", [0, .515, 0], [.012, .03, .40], DT, mode="sub", repeat=lin(3, 1, 1, .11, 0, 0)),
                           box("staves", [0, .27, 0], [.012, .6, .04], DT, mode="sub", repeat=rad(14, .255)), cyl("bung", [0, .515, .09], .035, .035, DT)], **CASKS)]
    CX, CH = .28, .44
    wood += [grp("Crate", [box("body", [0, CH/2, 0], [.58, CH, .60], PT), box("panel_z", [0, CH/2, .31], [.44, CH-.14, .05], AT, mode="sub", mirror="z"), box("panel_x", [.30, CH/2, 0], [.05, CH-.14, .46], AT, mode="sub", mirror="x"),
                            box("panel_top", [0, CH+.005, 0], [.46, .04, .48], AT, mode="sub"), box("plank_gaps", [0, CH/2, 0], [.012, CH+.1, .7], DT, mode="sub", repeat=lin(2, 1, 1, .16, 0, 0)),
                            box("diagonal", [0, CH/2, .29], [.55, .06, .025], PT, rotate=[0, 0, 31], mirror="z")], at=[CX, TOP, 0])]
    hubz = dict(axis="z")
    band = lambda n, r, z: grp(n, [cyl("o", [0, 0, 0], r, .035, IRON, **hubz), cyl("i", [0, 0, 0], r-.022, .3, IRON, mode="sub", **hubz)], at=[AX, AY, WZ], repeat=lin(1, 1, 2, 0, 0, 2*z))
    metal = [grp("Tyres", [grp("tyre", [cyl("o", [0, 0, 0], WR+.025, .10, IRON, axis="z"), cyl("i", [0, 0, 0], WR-.004, .3, IRON, axis="z", mode="sub")], at=[AX, AY, WZ]),
                           ball("nails", [AX, AY, WZ+.068], [.038, .038, .03], IRON, repeat=rad(21, WR-.055, "z")),
                           band("hub_bands", .15, .085), band("nose_bands", .108, .16),
                           cyl("washer", [AX, AY, WZ+.20], .085, .025, IRON, axis="z"), box("linchpin", [AX, AY+.01, WZ+.228], [.032, .19, .024], IRON), ball("pin_head", [AX, AY+.11, WZ+.228], .055, IRON)], mirror="z"),
             grp("beam_straps", [box("strap", [-1.44, BY, BZ_], [.135, .145, .135], IRON), box("strap_front", [.80, BY, BZ_], [.135, .145, .135], IRON), box("tip_band", [1.93, shaft_y(1.93), BZ_], [.09, .128, .122], IRON, rotate=[0, 0, TA])], mirror="z"),
             cyl("prop_pin", [1.31, .815, 0], .028, .24, IRON, axis="z")]
    hoop = lambda n, y, r: ring(n, y-.028, y+.028, r+.022, r-.03, STRAW, round=.3, repeat=lin(1, 2, 1, 0, .058, 0))
    straw = [grp("binding", [hoop("low", .105, .233), hoop("high", .43, .23), grp("ties", [box("tie", [0, .27, 0], [.03, .40, .02], THATCH, repeat=rad(4, .262))], rotate=[0, 45, 0])], **CASKS)]
    rope_ = lambda n, a, b: {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": .017, "color": STRAW, "round": 1, "blend": 0, "mirror": "z"}
    straw += [grp("lash_casks", [rope_("over", [0, .558, 0], [0, .562, .235]), rope_("shoulder", [0, .562, .235], [0, .45, .31]), rope_("fall", [0, .45, .31], [0, -.10, .49]),
                                 torus("turn", [0, -.107, .485], .045, .018, THATCH, axis="x", mirror="z")], **CASKS),
              grp("lashing", [box("over", [0, CH/2, 0], [.035, CH+.035, .63], STRAW), box("inside", [0, CH/2-.02, 0], [.2, CH+.005, .60], STRAW, mode="sub")], at=[CX, TOP, 0], repeat=lin(2, 1, 1, .30, 0, 0)),
              box("lash_knot", [CX+.15, TOP+CH+.035, .08], [.09, .05, .07], THATCH, round=.4)]
    acc = [grp("labels", [cyl("o", [0, .27, 0], .266, .17, PLA), cyl("i", [0, .27, 0], .235, .3, PLA, mode="sub"), box("clip", [0, .27, .25], [.24, .3, .2], PLA, mode="intersect"),
                          box("mark", [0, .27, .262], [.085, .085, .018], VERM, rotate=[0, 0, 45])], **CASKS),
           box("crate_tag", [CX-.09, TOP+.22, .305], [.13, .20, .03], VERM)]
    about = ("Mass: two long side beams that sweep up into the pull shafts, two heavy wheels on one axle seated in notched axle blocks, loaded with two casks and a crate lashed to cleats; one hinged forked prop holds it level. "
             "Cut: seven felloe joints (seam), cask lid and stave joints, crate panels. Repeats: 14 spokes, 21 tyre nails, 11 bed slats. Turned hubs with iron bands and linchpins.")
    return about, [L("Wood", wood, .8), L("Metal", metal, .4, 1), L("Straw", straw, .95), L("Accent", acc, .8)]


DIRS = {"well_tsurube": "architecture/village", "tea_set_nodate": "props/furniture", "cart_daihachi": "props/vehicles"}
NN = "c02"
if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        about, layers = globals()[i]()
        json.dump({"about": about, "layers": layers}, open(ROOT/"japanese"/DIRS[i]/i/"candidates"/f"{NN}.json", "w", newline="\n"), indent=1)
