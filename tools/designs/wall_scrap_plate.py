"""Post-apocalypse batch 115: scrap plate wall, tyre rampart, breached concrete wall.  python tools/designs/wall_scrap_plate.py [id ...]"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
RUST, RUST2, STEEL, DARK, PAINT, YEL = "#8a4b2c", "#6e3b26", "#6f7375", "#3f4244", "#4f7a78", "#d0a02c"
CON, CON2, AGG, OAK, OAK2, RUB, SOIL = "#a3a098", "#8e8b83", "#7a746a", "#7b5a3a", "#5f452d", "#2c2d2f", "#6b5338"

def corr(n, at, w, h, c, axis="y", pitch=.13, t=.075, **k):
    """Corrugated sheet facing +Z: a slab fluted on both faces, the back flutes half a pitch over. Ribs run along `axis`."""
    L_, W = (h, w) if axis == "y" else (w, h)
    m = int(W/pitch)+2
    kids = [box("sheet", [0, 0, 0], [W, L_, t], c),
            cyl("flutes_front", [0, 0, t/2+.018], .052, L_+.2, c, mode="sub", blend=.012, repeat=lin(m, 1, 1, pitch, 0, 0)),
            cyl("flutes_back", [pitch/2, 0, -t/2-.018], .052, L_+.2, c, mode="sub", blend=.012, repeat=lin(m, 1, 1, pitch, 0, 0))]
    r = k.pop("tilt", 0) + (90 if axis == "x" else 0)
    return grp(n, kids, at=at, rotate=[0, 0, r], **k)
def plate(n, at, w, h, c, t=.05, nx=4, ny=3, tilt=0, extra=(), bolt=.034):
    """Bolted plate: chamfered slab with domed bolts along its edges (each edge one repeated bolt)."""
    b = lambda nm, a, s, r: S("polygon", nm, a, [2*bolt, .05, 2*bolt], STEEL, axis="z", points=6, round=.15, repeat=r)
    sx, sy = w-.16, h-.16
    return grp(n, [box("slab", [0, 0, 0], [w, h, t], c, round=.25), *extra,
                   grp("bolts_rows", [b("bolt", [0, 0, t/2+.012], 0, lin(nx, 2, 1, sx/(nx-1), sy, 0))]),
                   *([grp("bolts_sides", [b("bolt", [0, 0, t/2+.012], 0, lin(2, ny-2, 1, sx, sy/(ny-1), 0))])] if ny > 2 else [])], at=at, rotate=[0, 0, tilt])
def ibeam(n, at, L_, c, w=.2, d=.24, **k):
    """I-beam along local Y, flanges facing +-Z: a bar with both sides hollowed by one mirrored cut."""
    return grp(n, [box("bar", [0, 0, 0], [w, L_, d], c), box("web_cut", [w/2, 0, 0], [w*.68, L_+.1, d*.66], c, mode="sub", mirror="x", round=.1)], at=at, **k)

def scrap_plate():
    slit = lambda n, c, g=0: box(n, [-.72, 1.86, .1], [.86+g, .17+g, .8], c, mode="sub", round=.1)
    metal = [grp("Posts", [ibeam("post", [0, 0, 0], 2.85, RUST2, repeat=lin(3, 1, 1, 1.3, 0, 0))], at=[0, 1.525, -.02]),
             grp("Rails", [box("rail", [0, 0, 0], [3.0, .16, .1], RUST2, repeat=lin(1, 3, 1, 0, 1.05, 0))], at=[0, 1.62, .10]),
             corr("Sheet_right", [.76, 1.72, .185], 1.48, 2.36, RUST), corr("Sheet_top_left", [-.74, 2.42, .19], 1.52, .88, STEEL, axis="x"),
             plate("Plate_low_left", [-.76, .98, .215], 1.50, 1.36, RUST2, nx=5, ny=4, tilt=1.5, extra=[box("weld_seam", [.22, 0, .02], [.03, 1.26, .05], STEEL, round=1)]),
             plate("Plate_slit", [-.74, 1.86, .245], 1.50, .60, STEEL, nx=5, ny=2, t=.07), slit("Slit_cut", DARK),
             grp("Slit_hood", [box("hood", [-.72, 2.02, .32], [1.0, .05, .2], RUST, rotate=[18, 0, 0], round=.2)]),
             plate("Patch_right", [.88, 1.28, .265], .92, .74, RUST2, nx=4, ny=3, tilt=-5),
             plate("Patch_small", [.42, 2.38, .262], .56, .50, STEEL, nx=3, ny=2, tilt=7),
             box("Top_channel", [-.74, 2.90, .16], [1.52, .14, .22], RUST2, round=.1), box("Top_channel_lip", [-.74, 2.88, .28], [1.40, .05, .06], STEEL, round=.2),
             # torn top of the tall sheet
             grp("Torn_top", [box("tear_a", [.42, 2.98, .19], [.5, .22, .3], RUST, rotate=[0, 0, 14]), box("tear_b", [1.22, 3.0, .19], [.6, .22, .3], RUST, rotate=[0, 0, -11])], mode="sub"),
             grp("Brace_shoes", [box("shoe", [0, 2.02, -.20], [.26, .34, .10], STEEL, round=.1), cyl("pin", [0, 2.02, -.22], .05, .16, STEEL, axis="z", round=.2)], repeat=lin(3, 1, 1, 1.3, 0, 0)),
             box("Side_clip_l", [-2, 1.6, 0], [1, 4, 2], RUST, mode="sub"), box("Side_clip_r", [2, 1.6, 0], [1, 4, 2], RUST, mode="sub")]
    # car door reused as a patch, in faded paint
    accent = [grp("Car_door", [box("skin", [0, 0, 0], [.98, .74, .10], PAINT, round=.75), box("lower_crease", [0, -.12, .05], [1.1, .025, .03], PAINT, mode="sub"),
                               box("handle_cup", [.30, .10, .055], [.2, .08, .06], DARK, mode="sub", round=.6), box("handle", [.30, .115, .05], [.18, .028, .035], STEEL, round=.6),
                               box("panel", [-.08, -.23, .055], [.6, .12, .03], PAINT, mode="sub", round=.4),
                               cyl("bolts", [0, 0, .05], .035, .05, STEEL, axis="z", round=.3, repeat=lin(2, 2, 1, .82, .56, 0))], at=[.62, .62, .285], rotate=[0, 0, 4])]
    conc = [grp("Footing", [box("block", [0, .17, 0], [3, .34, .66], CON, round=.0), box("chamfer", [0, .36, .36], [3.2, .16, .16], CON, mode="sub", rotate=[45, 0, 0]), box("chamfer_b", [0, .36, -.36], [3.2, .16, .16], CON, mode="sub", rotate=[45, 0, 0]),
                            box("joints", [0, .17, .33], [.035, .4, .07], CON2, mode="sub", repeat=lin(3, 1, 1, 1.0, 0, 0)),
                            box("chip_a", [-.9, .30, .38], [.34, .2, .2], AGG, mode="sub", rotate=[20, 30, 25]), box("chip_b", [1.2, .32, .36], [.26, .2, .2], AGG, mode="sub", rotate=[-10, 40, 15])]),
            grp("Rear_pads", [box("pad", [0, .11, -.62], [.40, .22, .40], CON2, round=.12)], repeat=lin(3, 1, 1, 1.3, 0, 0)), box("Rear_tie", [0, .08, -.42], [3.0, .16, .3], CON2)]
    wood = [grp("Braces", [box("strut", [0, 1.1, -.42], [.16, 2.02, .16], OAK, rotate=[13, 0, 0], round=.08)], repeat=lin(3, 1, 1, 1.3, 0, 0)),
            grp("Rear_rail", [box("sleeper", [0, 1.05, -.20], [2.96, .20, .13], OAK2, round=.08, repeat=lin(1, 2, 1, 0, 1.0, 0))])]
    return {"about": "Mass: three I-beam posts on a cast footing. Skin: two fluted sheets (one slab, repeated flute cutters), three bolted plates, a car door. Cut: vision slit, torn top, flutes, web hollows, footing chips. Repeats: posts, braces, flutes, bolts. Not mirrored: a patchwork.",
            "layers": [L("Metal", metal, .7, .8), L("Concrete", conc, .95), L("Wood", wood, .85), L("Accent", accent, .5)]}

def tyre_rampart():
    TR, TH, Y0, N = .375, .235, .20, 7
    def tyre():
        return [cyl("carcass", [0, 0, 0], TR, TH-.004, RUB, round=.42), cyl("hole", [0, 0, 0], .19, .6, RUB, mode="sub", blend=.02),
                grp("sidewall", [cyl("o", [0, TH/2, 0], .29, .03, RUB), cyl("i", [0, TH/2, 0], .235, .1, RUB, mode="sub")], mode="sub", mirror="y"),
                box("tread", [0, 0, 0], [.035, .30, .055], RUB, mode="sub", repeat=rad(16, TR+.004)), 
                grp("tread_groove", [ring("g", -.014, .014, TR+.1, TR-.026, RUB)], mode="sub")]
    ya, yb = Y0+TH*(0+3), Y0+TH*(1+2)
    rows = [grp("Tyres_even", tyre(), at=[0, ya+TH/2, 0], repeat=lin(4, 4, 1, .75, 2*TH, 0)), grp("Tyres_odd", tyre(), at=[0, yb+TH/2, 0], repeat=lin(3, 3, 1, .75, 2*TH, 0))]
    top = Y0+N*TH
    soil = [grp("Fill", [cyl("plug", [0, ya+TH/2, 0], .2, TH*.72, SOIL, round=.2, repeat=lin(4, 4, 1, .75, 2*TH, 0)), cyl("plug_odd", [0, yb+TH/2, 0], .2, TH*.72, SOIL, round=.2, repeat=lin(3, 3, 1, .75, 2*TH, 0)),
                         box("packed_core", [0, (Y0+top)/2, 0], [2.7, top-Y0-.02, .30], SOIL)]),
            ]
    conc = [grp("Kerb", [box("base", [0, .105, 0], [3.0, .21, .98], CON), box("edge", [0, .23, .51], [3.2, .13, .13], CON, mode="sub", rotate=[45, 0, 0], mirror="z"),
                         box("joint", [0, .1, .49], [.035, .4, .07], CON2, mode="sub", mirror="z", repeat=lin(2, 1, 1, 1.5, 0, 0)), box("chip", [.95, .2, .5], [.3, .18, .2], AGG, mode="sub", rotate=[20, 35, 10])]),
            grp("End_blocks", [grp("block", [box("b", [0, 0, 0], [.355, TH-.02, .66], CON, round=.12), box("core_hole", [.0, 0, .33], [.15, .10, .16], CON2, mode="sub", round=.2), box("core_hole_b", [0, 0, -.33], [.15, .10, .16], CON2, mode="sub", round=.2)],
                                    at=[1.32, yb+TH/2, 0], repeat=lin(1, 3, 1, 0, 2*TH, 0))], mirror="x")]
    wood = [grp("Cap", [box("sleepers", [0, top+.085, 0], [.97, .17, .27], OAK, round=.10, repeat=lin(3, 1, 3, 1.0, 0, .285)), box("end_split", [1.32, top+.17, .28], [.5, .03, .02], OAK2, mode="sub", rotate=[0, 6, 0]), box("end_split_b", [-.45, top+.17, -.25], [.6, .03, .02], OAK2, mode="sub", rotate=[0, -5, 0])]),
            grp("Rails", [box("rail", [0, Y0+TH*1.5, .435], [2.98, .17, .11], OAK2, round=.1), box("rail_top", [0, Y0+TH*5.5, .435], [2.98, .17, .11], OAK2, round=.1)], mirror="z")]
    metal = [grp("Clamps", [box("post", [.75, 1.02, .53], [.14, 1.78, .09], RUST, round=.08, mirror="x"), box("post_groove", [.75, 1.02, .58], [.06, 1.9, .05], RUST2, mode="sub", mirror="x"),
                            S("polygon", "bolts", [.75, Y0+TH*3.5, .585], [.10, .05, .10], STEEL, axis="z", points=6, round=.15, mirror="x", repeat=lin(1, 2, 1, 0, TH*4, 0))], mirror="z"),
             box("Clamp_foot", [.75, .16, 0], [.26, .10, 1.14], RUST2, mirror="x", round=.1),
             grp("Cap_straps", [box("strap", [.75, top+.12, 0], [.14, .15, 1.15], RUST, round=.06), box("strap_bolts", [.75, top+.20, 0], [.07, .04, .07], STEEL, round=.2, repeat=lin(1, 1, 3, 0, 0, .285))], mirror="x")]
    return {"about": "Mass: one tyre, repeated in two staggered blocks (4x4 and 3x3). Cut: tread notches, groove, sidewall ring. Ends closed by one repeated concrete block, mirrored. Clamp posts, rails and straps are mirrored x and z.",
            "layers": [L("Plastic", rows, .95), L("Ground", soil, 1), L("Concrete", conc, .95), L("Wood", wood, .85), L("Metal", metal, .7, .8)]}

def concrete_breach():
    T, HT = .35, 3.0
    def hole(g, c):
        """The breach: overlapping tilted blocks; g shrinks it, so the rebar is cut later than the concrete and sticks out."""
        b = lambda n, x, y, w, h, r: box(n, [x, y, 0], [w-2*g, h-2*g, 2], c, rotate=[0, 0, r])
        return [b("a", .42, 1.55, 1.05, .92, 17), b("b", .74, 1.98, .80, .78, -24), b("c", .08, 1.36, .66, .56, 38), b("d", .60, 1.08, .62, .50, -12)]
    def corner(g, c):
        b = lambda n, x, y, w, h, r: box(n, [x, y, 0], [w-2*g, h-2*g, 2], c, rotate=[0, 0, r])
        return [b("a", -1.35, 3.05, .95, .62, 24), b("b", -.75, 3.10, .75, .42, -14), b("c", -1.55, 2.62, .40, .62, -20)]
    conc = [box("Panel", [0, HT/2, 0], [3, HT, T], CON),
            grp("Formwork", [box("lift_joint", [0, 0, T/2], [3.2, .035, .05], CON2, repeat=lin(1, 2, 1, 0, 1.0, 0)), box("panel_joint", [0, 0, T/2], [.035, 3.2, .05], CON2, repeat=lin(2, 1, 1, 1.5, 0, 0))], at=[0, 1.5, 0], mode="sub", mirror="z"),
            grp("Tie_holes", [cyl("tie", [0, 1.5, T/2], .05, .09, CON2, axis="z", repeat=lin(4, 3, 1, .75, 1.0, 0))], mode="sub", mirror="z"),
            grp("Breach", hole(0, AGG), mode="sub"), grp("Broken_corner", corner(0, AGG), mode="sub"),
            # spalled skin round the breach on both faces
            grp("Spall", [box("s1", [.10, 1.95, .175], [.62, .50, .11], AGG, rotate=[0, 0, 33]), box("s2", [1.10, 1.42, .175], [.44, .70, .09], AGG, rotate=[0, 0, -14]), box("s3", [-1.0, 2.62, .175], [.80, .40, .10], AGG, rotate=[0, 0, 12]),
                          box("s4", [.35, 2.36, -.175], [1.0, .42, .11], AGG, rotate=[0, 0, -9]), box("s5", [-.98, .66, .20], [.50, .34, .14], AGG, rotate=[14, -8, 28]), box("s6", [-.74, .50, .21], [.34, .26, .16], AGG, rotate=[-12, 14, -18]), box("s7", [-1.16, .52, .20], [.22, .20, .12], AGG, rotate=[10, 16, 50])], mode="sub"),
            grp("Kerb", [box("base", [0, .15, 0], [3, .30, .62], CON2), box("edge", [0, .32, .33], [3.2, .13, .13], CON2, mode="sub", rotate=[45, 0, 0], mirror="z")]),
            grp("Rubble", [box("r1", [.50, .36, .36], [.52, .30, .30], CON, rotate=[18, 24, 14]), box("r2", [.98, .16, .44], [.36, .26, .34], CON, rotate=[-12, 50, 8]), box("r3", [.08, .13, .46], [.34, .24, .26], CON2, rotate=[10, -30, 20]),
                           box("r4", [.72, .12, .60], [.26, .20, .22], CON2, rotate=[25, 10, -15]), box("r5", [.45, .15, -.42], [.44, .28, .30], CON, rotate=[14, -24, 10]), box("r6", [.95, .11, -.46], [.28, .2, .24], CON2, rotate=[-20, 30, 0]),
                           box("ground", [0, 2.5, 0], [6, 5, 4], CON, mode="intersect")])]
    bars = lambda n, z: grp(n, [cyl("vertical", [0, 1.5, z], .027, 2.8, RUST, repeat=lin(11, 1, 1, .27, 0, 0)), cyl("horizontal", [0, 1.5, z-.045], .027, 2.92, RUST, axis="x", repeat=lin(1, 10, 1, 0, .28, 0)),
                                grp("cut", hole(.15, RUST), mode="sub"), box("cut_loose_end", [.51, 1.22, z-.03], [.24, .24, .2], RUST, mode="sub"), grp("cut_corner", corner(.12, RUST), mode="sub")])
    metal = [bars("Rebar", .10),
             plate("Patch_plate", [.92, 1.05, .235], .92, .78, RUST2, t=.06, nx=4, ny=3, tilt=-7, bolt=.04),
             grp("Plank_bolts", [S("polygon", "bolt", [-.18, 0, 0], [.09, .06, .09], STEEL, axis="z", points=6, round=.15, repeat=lin(1, 2, 1, 0, .52, 0))], at=[0, 1.93, .27]),
             grp("Plank_bolts_r", [S("polygon", "bolt", [0, 0, 0], [.09, .06, .09], STEEL, axis="z", points=6, round=.15, repeat=lin(1, 2, 1, 0, .52, 0))], at=[1.26, 1.93, .27])]
    wood = [grp("Planks", [box("plank_low", [.53, 1.66, .215], [1.78, .22, .085], OAK, rotate=[0, 0, 2], round=.1), box("plank_high", [.55, 2.18, .215], [1.72, .20, .085], OAK2, rotate=[0, 0, -3], round=.1),
                           box("grain", [.5, 1.70, .26], [1.5, .014, .02], OAK2, mode="sub", rotate=[0, 0, 2])]),
            grp("Rear_prop", [box("post", [.35, 1.35, -.23], [.18, 2.7, .12], OAK2, round=.08), box("rail", [.45, 2.42, -.24], [1.7, .20, .13], OAK, round=.08), box("rail_low", [.45, .92, -.24], [1.7, .20, .13], OAK, round=.08)])]
    return {"about": "Mass: one cast panel on a kerb. Cut: the breach and broken corner (one group of tilted blocks each), form joints, tie holes, spalls. The rebar mat is one bar repeated each way, cut by the SAME breach shrunk 15 cm, so ends stick out. Added: planks, plate, prop, rubble. Not mirrored: damage.",
            "layers": [L("Concrete", conc, .95), L("Metal", metal, .7, .8), L("Wood", wood, .85)]}

D = {"wall_scrap_plate": scrap_plate, "wall_tyre_rampart": tyre_rampart, "wall_concrete_breach": concrete_breach}
if __name__ == "__main__":
    for i in sys.argv[1:] or D:
        json.dump(D[i](), open(ROOT/f"post_apocalypse/architecture/walls/{i}/candidates/c01.json", "w", newline="\n"), indent=1); print(i)
