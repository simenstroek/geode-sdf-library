"""scifi_kitbash batch 03: shield plate, hull block, faceted cap, two armour pods, six-plate panel.
python tools/designs/sk_03.py [type ...]   writes the next free candidates/cNN.json in each panels folder."""
import json, pathlib, sys, math
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, grp, lin, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, STEEL, ACCENT, YELLOW, clip_plate, seam

M, m = .006, .0045   # main and minor seam depth
T = math.tan


def b4(n, at, dx, dy, r=.016, **k):
    """Kit bolt, 2 x 2 (or 2 in a line when dx or dy is 0) round `at`, facing +z of the group, in 3 primitives."""
    return grp(n, [cyl("head", [0, 0, r * .35], r, r * 1.1, STEEL, axis="z", round=.3),
                   S("polygon", "socket", [0, 0, r], [r * 1.1, r * 1.2, r * 1.1], DARK, points=6, axis="z", mode="sub")],
               at=at, repeat=lin(2 if dx else 1, 2 if dy else 1, 1, 2 * dx, 2 * dy), **k)


def half(n, p, az, el, c=HULL, **k):
    """One rotated half-box cutter beyond the plane through p (normal: azimuth from +x to +z, elevation). Small: the validator pads by cutter size."""
    d, a, e = .36, math.radians(az), math.radians(el)
    nv = (math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a))
    at = [round(v + q * d / 2, 4) for v, q in zip(p, nv)]
    if az == 90: return box(n, at, [1.35, 1.0, d], c, rotate=[-el, 0, 0], **k)
    rot = [0, 0, el] if az == 0 else [0, -az, 0]
    assert az == 0 or el == 0
    return box(n, at, [d, 1.0, 1.35], c, rotate=rot, **k)


def diag(n, p, el, c=HULL, **k):
    """Tilted cutter at azimuth 45 (needs a turned group). p: (radius from the y axis, y)."""
    d, e = .36, math.radians(el)
    return grp(n, [box("half", [p[0] + d / 2 * math.cos(e), p[1] + d / 2 * math.sin(e), 0], [d, 1.0, 1.0], c, rotate=[0, 0, el])], rotate=[0, -45, 0], **k)


def face(n, p, az, el, kids, **k):
    """Frame on a facet: local +x = the normal (azimuth az from +x toward +z, elevation el toward +y), y up the facet, z across."""
    return grp(n, [grp("tilt", kids, rotate=[0, 0, el])], at=p, rotate=[0, -az, 0], **k)


CUT = {"mode": "sub", "blend": .018, "chamfer": True}


# ---------------------------------------------------------------- shield
def shield_radiation():
    zc = .19                                   # mid plane of the main leaf
    zf = zc + .035
    clip = lambda x, a, c: box("clip", [x, .5, 0], [a * 2 ** .5, a * 2 ** .5, .4], c, mode="sub", rotate=[0, 0, 45], mirror="y")
    main = grp("main", [box("leaf", [.14, 0, 0], [.56, 1.0, .07], HULL, round=.08), clip(.42, .11, HULL)], at=[0, 0, zc])
    wing = grp("wing", [box("leaf", [-.15, 0, 0], [.30, 1.0, .07], HULL_L, round=.08), clip(-.30, .14, HULL_L),
                        box("slot", [-.16, 0, .035], [.15, .035, .1], DARK, mode="sub", blend=.006, chamfer=True, repeat=lin(1, 6, 1, 0, .085, 0))],
               at=[-.14, 0, zc], rotate=[0, -32, 0])
    hull = [wing, main, cyl("bend", [-.14, 0, zc], .036, 1.0, HULL, round=.05),
            clip_plate("face_plate", .44, .88, .02, .05, HULL_L, bevel=.008, at=[.13, 0, zf - .006]),
            seam("step_hi", [.13, .46, zf], [.30, .24, .09], M), seam("step_lo", [.13, -.46, zf], [.30, .24, .09], M),
            seam("edge_slot", [.42, 0, zf], [.08, .5, .05], M)]
    zp = zf + .014                              # face plate surface
    gap = lambda a: grp(f"gap{a}", [S("polygon", "tri", [0, .18, 0], [.36, .1, .36], YELLOW, points=3, axis="z", mode="sub")], rotate=[0, 0, a], mode="sub")
    sign = [cyl("disc", [.13, 0, zp], .165, .014, YELLOW, axis="z", round=.1),
            grp("trefoil", [cyl("ring", [0, 0, 0], .128, .012, DARK, axis="z"), cyl("hole", [0, 0, 0], .044, .1, YELLOW, axis="z", mode="sub"),
                            gap(180), gap(300), gap(60), cyl("dot", [0, 0, 0], .028, .012, DARK, axis="z")], at=[.13, 0, zp + .006])]
    frame = [grp("handle", [cyl("stub", [.45, .2, zc], .026, .12, FRAME, axis="x"), cyl("boss", [.428, .2, zc], .042, .03, FRAME, axis="x", round=.15)], mirror="y"),
             cyl("grip", [.505, 0, zc], .028, .452, FRAME, round=.5),
             grp("sign_rim", [cyl("o", [0, 0, 0], .182, .022, FRAME, axis="z", round=.2), cyl("i", [0, 0, 0], .163, .1, FRAME, axis="z", mode="sub")], at=[.13, 0, zp + .002])]
    metal = [b4("plate_bolts", [.13, 0, zp], .17, .39, .022)]
    about = ("Folded radiation shield, carried or clipped on a hull edge. A 7 cm plate bent once along its height (the wing swept 32 deg back to the hull plane, "
             "with a row of deep slots), bolted face plate with a rimmed radiation sign, tube handle on the right edge.")
    return about, [L("Hull", hull, .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1), L("Accent", sign, .5, .1)]


# ---------------------------------------------------------------- long hex block
def plate_hex_long():
    W, H, D = 1.12, .74, .16
    lips = box("lip", [0, .372, .065], [.52, .07, .10], HULL_D, round=.1, mirror="y")
    body = clip_plate("body", W, H, D, .21, HULL, bevel=.04)
    mid = grp("mid", [box("p", [0, 0, D], [.56, .58, .03], HULL_L, round=.06),
                      box("notch_side", [.28, 0, D], [.12, .24, .2], HULL_L, mode="sub", mirror="x"),
                      box("notch_corner", [.28, .29, D], [.13, .13, .2], HULL_L, mode="sub", rotate=[0, 0, 45], mirror="xy")])
    step = grp("step_line", [box("a", [-.2, -.34, .218], [.42, .54, .1], DARK), box("b", [.2, -.26, .218], [.4, .7, .1], DARK)], mode="seam", blend=M)
    hull = [lips, body, mid, step,
            box("end_joint", [.66, 0, D / 2], [.64, 1.0, .4], DARK, mode="seam", blend=M, mirror="x"),
            grp("end_pad", [box("p", [.48, 0, D], [.13, .36, .034], HULL_D, round=.08),
                            box("slot", [.485, 0, D + .02], [.055, .25, .11], DARK, mode="sub", blend=.008, chamfer=True)], mirror="x"),
            box("socket", [W / 2, 0, .075], [.18, .26, .09], DARK, mode="sub", blend=.008, chamfer=True, mirror="x"),
            seam("back_frame", [0, 0, 0], [.8, .46, .03], M)]
    metal = [cyl("socket_pin", [W / 2 - .045, 0, .075], .018, .29, STEEL, mirror="x"), cyl("slot_pin", [.485, 0, D - .022], .013, .28, STEEL, mirror="x"),
             b4("end_bolts_in", [0, 0, D], .34, .26, .017), b4("end_bolts_out", [0, 0, D], .46, .215, .017),
             b4("mid_bolts", [0, 0, D + .015], .215, .205, .015), b4("lip_bolts", [0, 0, .115], .2, .372, .014)]
    accent = [box("tag", [.175, -.15, D + .017], [.05, .085, .008], ACCENT, round=.15)]
    about = ("Long clipped-octagon hull block: a 16 cm slab with broad front bevel, raised centre plate with one stepped line, two end plates with deep slot sockets over "
             "a bright pin, deep grab sockets with a pin in both end faces, lipped tongues top and bottom. Back flat on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Metal", metal, .35, 1), L("Accent", accent, .5, .2)]


# ---------------------------------------------------------------- faceted cap
def armour_cap_pyramid():
    R, el = .48, 36
    k = T(math.radians(el))
    hull = [box("block", [0, 0, R / 2], [2 * R, .82, R], HULL, round=.02),
            half("vert_diag", [R * .7071, 0, R * .7071], 45, 0, mirror="x", **CUT),
            half("sh_front", [0, 0, R], 90, el, **CUT), half("sh_side", [R, 0, 0], 0, el, mirror="x", **CUT), diag("sh_diag", (R, 0), el, mirror="x", **CUT),
            cyl("notch", [0, .41, 0], .12, .14, DARK, mode="sub", blend=.012, chamfer=True),
            seam("waist", [0, -.6, .3], [2, 1.2, 1.4], .008),
            # one bolted plate on every second face, checkerboard: base front and sides, shoulder diagonals
            clip_plate("front_plate", .29, .30, .032, .055, HULL_L, bevel=.009, at=[0, -.205, R - .012]),
            clip_plate("side_plate", .13, .30, .032, .03, HULL_L, bevel=.009, at=[R - .012, -.205, .1], rotate=[0, 90, 0], mirror="x")]
    y = .175; r = R - y * k
    lu = .27                                     # plate length up the slope
    plate = grp("tilt", [box("p", [0, 0, 0], [.032, lu, .17], HULL_L, round=.06),
                         box("clip", [0, lu / 2, .085], [.1, .07, .07], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="yz")], rotate=[0, 0, el])
    hull.append(grp("diag_plate", [grp("turn", [plate], at=[r * .7071, y, r * .7071], rotate=[0, -45, 0])], mirror="x"))
    bolt_x = [cyl("head", [0, 0, 0], .018, .02, STEEL, axis="x", round=.3), S("polygon", "socket", [.01, 0, 0], [.02, .022, .02], DARK, points=6, axis="x", mode="sub")]
    metal = [b4("front_bolts", [0, -.205, R + .02], .095, .1, .018),
             grp("side_bolts", bolt_x, at=[R + .024, -.205, .1], mirror="x", repeat=lin(1, 2, 1, 0, .2, 0)),
             grp("diag_bolts", [grp("turn", [grp("tilt", [grp("row", bolt_x, at=[.022, 0, 0], repeat=lin(1, 2, 1, 0, .17, 0))], rotate=[0, 0, el])],
                                      at=[r * .7071, y, r * .7071], rotate=[0, -45, 0])], mirror="x")]
    frame = [grp("collar", [cyl("o", [0, 0, 0], .172, .042, FRAME, round=.15), cyl("i", [0, 0, 0], .118, .2, FRAME, mode="sub"),
                            box("front_half", [0, 0, .1], [.4, .2, .2], FRAME, mode="intersect")], at=[0, .412, 0])]
    about = ("Faceted cap for a hull end or shoulder: half-octagon base (0.96 wide, 0.48 deep) under a truncated half pyramid, a collar ring round the notch at the back of the top. "
             "Waist seam, one large bolted plate on every second face. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1)]


# ---------------------------------------------------------------- faceted pod
def armour_pod_faceted():
    X, Y, D, C = .59, .41, .46, .90
    a, b, c = X + D - .25, X + Y - .22, Y + D - .18
    low = (C - c, C - a, C - b)
    g = [v + (C - sum(low)) / 3 for v in low]       # centre of the corner facet
    tri = face("f", g, 45, 35.26, [S("polygon", "tri", [0, 0, 0], [.17, .15, .17], DARK, points=3, axis="x")])
    hull = [box("block", [0, 0, D / 2], [2 * X, 2 * Y, D], HULL, round=.02),
            half("long", [0, Y, D - .18], 90, 45, mirror="y", **CUT),
            half("end_front", [X - .25, 0, D], 45, 0, mirror="x", **CUT),
            half("end_tb", [X - .22, Y, 0], 0, 45, mirror="xy", **CUT),
            grp("corners", [face("f", g, 45, 35.26, [box("half", [.18, 0, 0], [.36, 1.0, 1.0], HULL)])], mirror="xy", **CUT),
            grp("triangles", [tri], mirror="xy", mode="sub", blend=.016, chamfer=True),
            box("end_window", [X - .125, 0, D - .125], [.09, .24, .2], DARK, rotate=[0, -45, 0], mirror="x", mode="sub", blend=.008, chamfer=True),
            box("end_plate", [X - .14, 0, D - .14], [.028, .17, .13], HULL_D, rotate=[0, -45, 0], mirror="x", round=.1),
            box("end_socket", [X, 0, .12], [.08, .2, .1], DARK, mirror="x", mode="sub", blend=.008, chamfer=True),
            clip_plate("hatch", .38, .24, .024, .04, HULL_L, bevel=.009, at=[0, -.06, D - .006]),
            grp("front_line", [box("a", [0, -.03, D], [.52, .42, .1], DARK), box("b", [0, .2, D], [.34, .1, .1], DARK)], mode="seam", blend=M)]
    s = .7071
    tp = [0, Y - .09, D - .09]
    lid = lambda n, v, sz: box(n, [0, round(tp[1] + v * s, 4), round(tp[2] - v * s, 4)], sz, DARK, rotate=[-45, 0, 0])
    hull.append(grp("top_line", [lid("base", -.04, [.24, .12, .08]), lid("neck", .06, [.14, .12, .08])], mode="seam", blend=M))
    frame = [clip_plate("flange", 2 * X + .09, 2 * Y + .09, .035, .235, FRAME, bevel=.008)]
    metal = [b4("front_bolts", [0, -.06, D], .215, .15, .019),
             grp("top_bolts", [cyl("head", [0, 0, .006], .018, .02, STEEL, axis="z", round=.3), S("polygon", "socket", [0, 0, .018], [.02, .022, .02], DARK, points=6, axis="z", mode="sub")],
                 at=tp, rotate=[-45, 0, 0], repeat=lin(2, 1, 1, .34, 0, 0)),
             b4("rim_tb", [0, 0, .035], .2, Y + .023), b4("rim_ends", [0, 0, .035], X + .023, .1), b4("rim_corners", [0, 0, .035], X - .092, Y - .092)]
    about = ("Long faceted armour pod on a bolted base flange: long edges chamfered at 45 deg, ends folded into facets with square recesses on the slopes and deep "
             "bevelled triangle recesses on the corner facets, raised hatch and two broad seam lines. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1)]


# ---------------------------------------------------------------- strapped pod
def armour_pod_strapped():
    X, Y, D = .60, .42, .46
    block = lambda o, c: box("block", [0, 0, (D + o) / 2], [2 * X, 2 * (Y + o), D + o], c, round=.02)
    chamfer = lambda o, c: half("long", [0, Y + o, D - .19 + o * .41], 90, 45, c, mirror="y", **CUT)
    hull = [block(0, HULL), chamfer(0, HULL),
            half("end_front", [X - .13, 0, D], 45, 0, mirror="x", **CUT),
            half("end_tb", [X - .13, Y, 0], 0, 45, mirror="xy", **CUT),
            box("end_recess", [X, 0, .15], [.15, .44, .2], DARK, mirror="x", mode="sub", blend=.012, chamfer=True),
            clip_plate("plate", .66, .38, .032, .075, HULL_L, bevel=.012, at=[0, -.01, D - .004]),
            seam("plate_step", [0, -.01, D + .03], [.34, .28, .05], M),
            box("top_access", [0, Y - .095, D - .095], [.30, .17, .028], HULL_L, rotate=[-45, 0, 0], round=.2),
            # skirt plate on the lower chamfer
            box("skirt", [0, -(Y - .095), D - .095], [.62, .21, .034], HULL_L, rotate=[45, 0, 0], round=.15),
            seam("end_joint", [0, 0, .2], [.99, 2, 1], M)]
    o = .022
    zs = D + o
    frame = [grp("straps", [block(o, FRAME), chamfer(o, FRAME), box("slab", [.39, 0, D / 2], [.095, 2, D * 3], FRAME, mode="intersect")], mirror="x"),
             # ratchet buckle: base, two cheeks, lever; loose strap end below
             grp("buckle", [box("base", [0, 0, .008], [.13, .15, .02], FRAME, round=.2),
                            box("cheek", [.052, 0, .038], [.02, .12, .055], FRAME, round=.3, mirror="x"),
                            box("lever", [0, .065, .068], [.08, .13, .018], FRAME, rotate=[14, 0, 0], round=.3),
                            box("tongue", [0, -.14, .022], [.07, .17, .014], FRAME, rotate=[-9, 0, 0], round=.2)], at=[.39, .07, zs], mirror="x"),
             box("anchor", [.39, -.215, zs + .012], [.12, .055, .03], FRAME, round=.3, mirror="x")]
    metal = [grp("ratchet", [cyl("drum", [0, 0, .045], .024, .135, STEEL, axis="x", round=.15),
                             S("polygon", "wheel", [.074, 0, .045], [.066, .014, .066], STEEL, points=10, axis="x")], at=[.39, .07, zs], mirror="x"),
             grp("handle", [cyl("stub", [X - .046, .13, .15], .016, .06, STEEL, axis="x", mirror="y"), cyl("grip", [X - .022, 0, .15], .019, .3, STEEL, round=.4)], mirror="x"),
             b4("plate_bolts", [0, -.01, D + .027], .27, .14, .016),
             grp("top_bolts", [cyl("head", [0, 0, .018], .014, .016, STEEL, axis="z", round=.3)], at=[0, Y - .095, D - .095], rotate=[-45, 0, 0], repeat=lin(2, 2, 1, .24, .11, 0)),
             grp("skirt_bolts", [cyl("head", [0, 0, .021], .016, .018, STEEL, axis="z", round=.3)], at=[0, -(Y - .095), D - .095], rotate=[45, 0, 0], repeat=lin(2, 2, 1, .54, .13, 0))]
    accent = [box("tag", [-.19, -.14, D + .029], [.11, .035, .008], ACCENT, round=.15)]
    about = ("Strapped hull pod: octagonal-section case held by two clamp bands with ratchet buckles (cheeks, drum, toothed wheel, lever) and loose strap ends, raised front plate, "
             "access cover on the upper facet, skirt plate on the lower one, a grab handle inside each end recess. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1), L("Accent", accent, .5, .2)]


# ---------------------------------------------------------------- plate panel
def panel_six_plates():
    def plate(n, w, h, d, c, at, ch=.022, b=.011 * 2 ** .5):
        # clip_plate with short bevel cutters: the validator pads the size by cutter length
        q = ch * 2 ** .5
        return grp(n, [box("plate", [0, 0, d / 2], [w, h, d], c), box("clip", [w / 2, h / 2, d / 2], [q, q, d * 3], c, mode="sub", rotate=[0, 0, 45], mirror="xy"),
                       box("bev_x", [w / 2, 0, d], [b, h / 2 + .03 if h > .6 else h + .04, b], c, mode="sub", rotate=[0, 45, 0], mirror="x", **({"repeat": lin(1, 2, 1, 0, h / 2, 0)} if h > .6 else {})),
                       box("bev_y", [0, h / 2, d], [w + .04, b, b], c, mode="sub", rotate=[45, 0, 0], mirror="y")], at=at)
    g = .008                                     # half gap: joints are 16 mm, half at the tile edges
    # a plate over about 2:1 throws the validator's size off, so the tall one is half the tile wide
    cells = [("tall", -.5, 0, -.5, .5, .08), ("wide", 0, .5, 0, .5, .095), ("low_mid", 0, .3, -.5, 0, .08), ("low_right", .3, .5, -.5, 0, .08)]
    hull = [box("back", [0, 0, .02], [1.0, 1.0, .04], DARK)]
    metal = []
    for n, x0, x1, y0, y1, z in cells:
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 2 * g, y1 - y0 - 2 * g
        hull.append(plate(n, w, h, z - .035, HULL_L if n == "wide" else HULL, [cx, cy, .035]))
        metal.append(b4(n + "_bolts", [cx, cy, z], w / 2 - .045, h / 2 - .045, .015))
    hull += [seam("hatch", [-.25, -.14, .08], [.3, .36, .05], M),
             grp("step", [box("a", [.11, .32, .095], [.24, .4, .05], DARK), box("b", [.37, .34, .095], [.3, .36, .05], DARK)], mode="seam", blend=M),
             box("vents", [.4, -.25, .08], [.1, .024, .05], DARK, mode="sub", blend=.006, chamfer=True, repeat=lin(1, 3, 1, 0, .06, 0))]
    accent = [box("tag", [-.25, .25, .081], [.12, .03, .008], ACCENT, round=.15)]
    about = ("1 x 1 m wall panel: four bevelled plates of different size (one tall half-width, one square and 15 mm higher, two narrow ones below it), each on four bolts, over a dark backing with "
             "16 mm joints (half at the edges, so it tiles). Hatch line, stepped line and vent slots. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Metal", metal, .35, 1), L("Accent", accent, .5, .2)]


if __name__ == "__main__":
    for t in sys.argv[1:]:
        d = ROOT / "scifi_kitbash/parts/panels" / t
        about, layers = globals()[t]()
        n = 1 + max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")] or [0])
        json.dump({"about": about, "layers": layers}, open(d / "candidates" / f"c{n:02}.json", "w"), indent=1)
        print(t, f"c{n:02}")
