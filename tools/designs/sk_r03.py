"""Form-rule rework (R03) of sk_03.py: cast/pressed bodies, soft facet edges, fillets, designed seam groups, no decals.
Run: python tools/designs/sk_r03.py name ...   Batch 03 was: shield plate, hull block, faceted cap, two armour pods, six-plate panel.
python tools/designs/sk_r03.py [type ...]   writes the next free candidates/cNN.json in each panels folder."""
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


CUT = {"mode": "sub", "blend": .036}   # facet edge: 4 to 5 % of the 0.82 body


def soft(g, b, *names):
    """Blend the named cutters (by prefix) of a group: a soft edge between planes that stay readable."""
    for c in g["children"]:
        if c["name"].startswith(names): c["blend"] = b
    return g


def joint(n, kids, d=.009):
    return grp(n, kids, mode="seam", blend=d)


# ---------------------------------------------------------------- shield
def shield_radiation():
    zc = .19                                   # mid plane of the main leaf
    zf = zc + .035
    clip = lambda x, a, c: box("clip", [x, .5, 0], [a * 2 ** .5, a * 2 ** .5, .4], c, mode="sub", rotate=[0, 0, 45], mirror="y", blend=.014)
    main = grp("main", [box("leaf", [.14, 0, 0], [.56, 1.0, .07], HULL, round=.2), clip(.42, .11, HULL)], at=[0, 0, zc])
    wing = grp("wing", [box("leaf", [-.15, 0, 0], [.30, 1.0, .07], HULL, round=.2), clip(-.30, .14, HULL),
                        box("slot", [-.16, 0, .035], [.15, .036, .1], DARK, mode="sub", round=.6, blend=.008, repeat=lin(1, 6, 1, 0, .085, 0))],
               at=[-.14, 0, zc], rotate=[0, -32, 0])
    zp = zf + .016                              # pressed face surface
    pad = soft(clip_plate("face_pad", .44, .88, .026, .05, HULL, bevel=.012, at=[.13, 0, zf - .01]), .007, "clip", "bev")
    pad["blend"] = .008
    pressing = grp("pressing", [
        wing, main, cyl("bend", [-.14, 0, zc], .036, .98, HULL, round=.1, blend=.016), pad,
        grp("ears", [cyl("boss", [.428, .2, zc], .042, .03, HULL, axis="x", round=.15)], mirror="y", blend=.008),
        # the dense shielding insert: a round boss grown out of the pressing, with a machined ring groove
        cyl("insert", [.13, 0, zp], .158, .036, HULL, axis="z", round=.2, blend=.008),
        grp("ring", [cyl("o", [0, 0, 0], .122, .03, HULL_D, axis="z"), cyl("i", [0, 0, 0], .096, .1, HULL_D, axis="z", mode="sub")], at=[.13, 0, zp + .02], mode="sub", blend=.004)])
    # two skin joints: cover plates above and below the insert, stepping in round the bolts, run off the pad's inner edge
    lines = joint("covers", [box("a", [.135, .34, zp], [.21, .15, .07], DARK, round=.15), box("b", [.17, .24, zp], [.09, .1, .07], DARK, round=.2)])
    low = joint("low_cover", [box("a", [.18, -.31, zp], [.17, .17, .07], DARK, round=.15), box("b", [.09, -.35, zp], [.14, .09, .07], DARK, round=.2)])
    frame = [grp("stubs", [cyl("stub", [.45, .2, zc], .026, .12, FRAME, axis="x", round=.2)], mirror="y")]
    grip = [cyl("grip", [.505, 0, zc], .028, .452, ACCENT, round=.5)]
    metal = [b4("plate_bolts", [.13, 0, zp], .17, .39, .022),
             grp("insert_bolts", [cyl("head", [0, 0, 0], .014, .016, STEEL, axis="z", round=.3)], at=[.13, 0, zp + .018], repeat={"radial": 6, "radius": .14, "axis": "z"})]
    about = ("Folded radiation shield, carried or clipped on a hull edge. One pressed 7 cm plate bent once along its height (wing swept 32 deg back to the hull plane, "
             "with rounded deep slots), a raised face with a round bolted shielding insert and two cover joints, tube handle on the right edge.")
    return about, [L("Hull", [pressing, lines, low], .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1), L("Accent", grip, .5, .2)]


# ---------------------------------------------------------------- long hex block
def plate_hex_long():
    W, H, D = 1.12, .74, .16
    lips = box("lip", [0, .372, .065], [.52, .07, .10], HULL, round=.15, mirror="y", blend=.01)
    body = soft(clip_plate("body", W, H, D, .21, HULL, bevel=.044), .018, "clip", "bev")
    mid = grp("mid", [box("p", [0, 0, D], [.56, .58, .036], HULL, round=.3),
                      box("notch_side", [.28, 0, D], [.12, .24, .2], HULL, mode="sub", mirror="x", round=.2, blend=.012),
                      box("notch_corner", [.28, .29, D], [.13, .13, .2], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy", blend=.012)], blend=.008)
    pads = grp("end_pad", [box("p", [.48, 0, D], [.13, .36, .036], HULL, round=.2)], mirror="x", blend=.008)
    cuts = [box("slot", [.485, 0, D + .02], [.055, .25, .11], DARK, mode="sub", round=.35, blend=.008, mirror="x"),
            box("socket", [W / 2, 0, .075], [.18, .26, .09], DARK, mode="sub", round=.3, blend=.012, mirror="x")]
    casting = grp("casting", [body, lips, mid, pads] + cuts)
    zt = D + .018
    # the access cover on the raised middle: one stepped outline; the end castings join on a stepped line
    cover = joint("cover_line", [box("a", [-.07, .04, zt], [.26, .42, .07], DARK, round=.2), box("b", [.09, -.06, zt], [.18, .32, .07], DARK, round=.2),
                                 box("tab", [-.14, .26, zt], [.08, .07, .07], DARK, round=.2)])
    ends = grp("end_joint", [box("a", [.69, 0, D / 2], [.64, 1.0, .4], DARK, round=.05), box("step", [.37, .19, D / 2], [.08, .2, .4], DARK, round=.1)],
               mode="seam", blend=.009, mirror="x")
    metal = [cyl("socket_pin", [W / 2 - .045, 0, .075], .018, .29, STEEL, mirror="x"), cyl("slot_pin", [.485, 0, D - .022], .013, .28, STEEL, mirror="x"),
             b4("end_bolts_out", [0, 0, D], .44, .215, .017),
             b4("mid_bolts", [0, 0, zt], .215, .235, .016), b4("lip_bolts", [0, 0, .115], .2, .372, .014)]
    about = ("Long clipped-octagon hull block: one 16 cm casting with a broad soft bevel, raised centre with a stepped access cover, two end bosses with deep slot sockets over "
             "a bright pin, deep grab sockets with a pin in both end faces, lipped tongues top and bottom. Back flat on z = 0.")
    return about, [L("Hull", [casting, cover, ends], .55, .6), L("Metal", metal, .35, 1)]


# ---------------------------------------------------------------- faceted cap
def armour_cap_pyramid():
    R, el = .48, 36
    k = T(math.radians(el))
    y = .175; r = R - y * k
    lu = .27                                     # pad length up the slope
    pad = grp("tilt", [box("p", [-.004, 0, 0], [.04, lu, .17], HULL, round=.3),
                       box("clip", [0, lu / 2, .085], [.1, .07, .07], HULL, mode="sub", rotate=[45, 0, 0], mirror="yz", blend=.008)], rotate=[0, 0, el])
    bev = lambda g: soft(g, .008, "clip", "bev")
    pads = [bev(clip_plate("front_pad", .29, .30, .036, .055, HULL, bevel=.012, at=[0, -.205, R - .016])),
            bev(clip_plate("side_pad", .13, .30, .036, .03, HULL, bevel=.012, at=[R - .016, -.205, .1], rotate=[0, 90, 0], mirror="x")),
            grp("diag_pad", [grp("turn", [pad], at=[r * .7071, y, r * .7071], rotate=[0, -45, 0])], mirror="x")]
    for p in pads: p["blend"] = .007
    casting = grp("casting", [box("block", [0, 0, R / 2], [2 * R, .82, R], HULL, round=.02),
                              half("vert_diag", [R * .7071, 0, R * .7071], 45, 0, mirror="x", **CUT),
                              half("sh_front", [0, 0, R], 90, el, **CUT), half("sh_side", [R, 0, 0], 0, el, mirror="x", **CUT), diag("sh_diag", (R, 0), el, mirror="x", **CUT),
                              cyl("notch", [0, .41, 0], .12, .14, DARK, mode="sub", blend=.01)] + pads)
    # joint between the base and shoulder castings, stepping up over the front pad's neighbours
    waist = joint("waist", [box("low", [0, -.6, .3], [2, 1.2, 1.4], DARK), box("step", [0, .0, .5], [.19, .09, .5], DARK, round=.2)])
    # hatch on the front shoulder facet
    hz = lambda yy: round(R - yy * k, 4)
    hatch = grp("hatch_line", [box("a", [0, -.01, 0], [.17, .2, .06], DARK, round=.2), box("b", [0, .1, 0], [.11, .07, .06], DARK, round=.2)],
                at=[0, .18, hz(.18)], rotate=[-el, 0, 0], mode="seam", blend=.009)
    bolt_x = [cyl("head", [0, 0, 0], .018, .02, STEEL, axis="x", round=.3), S("polygon", "socket", [.01, 0, 0], [.02, .022, .02], DARK, points=6, axis="x", mode="sub")]
    metal = [b4("front_bolts", [0, -.205, R + .02], .095, .1, .018),
             grp("side_bolts", bolt_x, at=[R + .022, -.205, .1], mirror="x", repeat=lin(1, 2, 1, 0, .2, 0)),
             grp("diag_bolts", [grp("turn", [grp("tilt", [grp("row", bolt_x, at=[.02, 0, 0], repeat=lin(1, 2, 1, 0, .17, 0))], rotate=[0, 0, el])],
                                      at=[r * .7071, y, r * .7071], rotate=[0, -45, 0])], mirror="x")]
    frame = [grp("collar", [cyl("o", [0, 0, 0], .172, .042, FRAME, round=.15), cyl("i", [0, 0, 0], .118, .2, FRAME, mode="sub"),
                            box("front_half", [0, 0, .1], [.4, .2, .2], FRAME, mode="intersect")], at=[0, .412, 0])]
    about = ("Faceted cap for a hull end or shoulder: half-octagon base (0.96 wide, 0.48 deep) under a truncated half pyramid, cast in one with soft facet edges and raised bolt pads "
             "on every second face, a stepped base joint, a hatch on the front shoulder and a crisp collar ring at the back of the top. Flat back on z = 0.")
    return about, [L("Hull", [casting, waist, hatch], .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1)]


# ---------------------------------------------------------------- faceted pod
def armour_pod_faceted():
    X, Y, D, C = .59, .41, .46, .90
    a, b, c = X + D - .25, X + Y - .22, Y + D - .18
    low = (C - c, C - a, C - b)
    g = [v + (C - sum(low)) / 3 for v in low]       # centre of the corner facet
    tri = face("f", g, 45, 35.26, [S("polygon", "tri", [0, 0, 0], [.17, .15, .17], DARK, points=3, axis="x", round=.12)])
    casting = grp("casting", [
        box("block", [0, 0, D / 2], [2 * X, 2 * Y, D], HULL, round=.02),
        half("long", [0, Y, D - .18], 90, 45, mirror="y", **CUT),
        half("end_front", [X - .25, 0, D], 45, 0, mirror="x", **CUT),
        half("end_tb", [X - .22, Y, 0], 0, 45, mirror="xy", **CUT),
        grp("corners", [face("f", g, 45, 35.26, [box("half", [.18, 0, 0], [.36, 1.0, 1.0], HULL)])], mirror="xy", **CUT),
        grp("triangles", [tri], mirror="xy", mode="sub", blend=.012),
        box("end_window", [X - .125, 0, D - .125], [.09, .24, .2], DARK, rotate=[0, -45, 0], mirror="x", mode="sub", round=.25, blend=.014),
        box("end_boss", [X - .14, 0, D - .14], [.032, .17, .13], HULL, rotate=[0, -45, 0], mirror="x", round=.25, blend=.007),
        box("end_socket", [X, 0, .12], [.08, .2, .1], DARK, mirror="x", mode="sub", round=.25, blend=.012)])
    front = joint("front_hatch", [box("a", [-.04, -.04, D], [.46, .31, .08], DARK, round=.2), box("b", [.14, .0, D], [.28, .31, .08], DARK, round=.2),
                                  box("tab", [-.12, .13, D], [.14, .09, .08], DARK, round=.2),
                                  box("notch", [-.27, -.19, D], [.1, .08, .2], DARK, mode="sub", round=.2)])
    s = .7071
    tp = [0, Y - .09, D - .09]
    lid = lambda n, v, x, sz: box(n, [x, round(tp[1] + v * s, 4), round(tp[2] - v * s, 4)], sz, DARK, rotate=[-45, 0, 0], round=.2)
    top = joint("top_line", [lid("base", -.025, 0, [.46, .15, .07]), lid("neck", .06, -.05, [.22, .09, .07])])
    frame = [clip_plate("flange", 2 * X + .09, 2 * Y + .09, .035, .235, FRAME, bevel=.008)]
    metal = [b4("front_bolts", [.02, -.045, D], .2, .11, .018),
             grp("top_bolts", [cyl("head", [0, 0, .006], .018, .02, STEEL, axis="z", round=.3), S("polygon", "socket", [0, 0, .018], [.02, .022, .02], DARK, points=6, axis="z", mode="sub")],
                 at=[0, tp[1] - .018, tp[2] + .018], rotate=[-45, 0, 0], repeat=lin(2, 1, 1, .37, 0, 0)),
             b4("rim_tb", [0, 0, .035], .2, Y + .023), b4("rim_ends", [0, 0, .035], X + .023, .1), b4("rim_corners", [0, 0, .035], X - .092, Y - .092)]
    about = ("Long faceted armour pod on a bolted base flange: one casting, long edges and ends folded into soft facets with rounded square pockets (a boss in each) and "
             "triangle pockets on the corner facets, a large stepped front hatch and a top cover joint. Flat back on z = 0.")
    return about, [L("Hull", [casting, front, top], .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1)]


# ---------------------------------------------------------------- strapped pod
def armour_pod_strapped():
    X, Y, D = .60, .42, .46
    block = lambda o, c: box("block", [0, 0, (D + o) / 2], [2 * X, 2 * (Y + o), D + o], c, round=.02)
    chamfer = lambda o, c: half("long", [0, Y + o, D - .19 + o * .41], 90, 45, c, mirror="y", **CUT)
    pad = soft(clip_plate("plate", .66, .38, .038, .075, HULL, bevel=.015, at=[0, -.01, D - .01]), .008, "clip", "bev")
    pad["blend"] = .008
    casting = grp("casting", [block(0, HULL), chamfer(0, HULL),
            half("end_front", [X - .13, 0, D], 45, 0, mirror="x", **CUT),
            half("end_tb", [X - .13, Y, 0], 0, 45, mirror="xy", **CUT),
            pad,
            box("skirt", [0, -(Y - .095), D - .095], [.62, .21, .034], HULL, rotate=[45, 0, 0], round=.4, blend=.008),
            box("end_recess", [X, 0, .15], [.15, .44, .2], DARK, mirror="x", mode="sub", round=.15, blend=.018)])
    zt = D + .028
    front = joint("plate_hatch", [box("a", [-.06, -.02, zt], [.30, .25, .06], DARK, round=.2), box("b", [.09, -.05, zt], [.24, .19, .06], DARK, round=.2),
                                  box("tab", [-.06, .11, zt], [.12, .06, .06], DARK, round=.2)])
    s = .7071
    ty, tz = Y - .095, D - .095
    top = grp("top_hatch", [box("a", [0, 0, 0], [.42, .17, .06], DARK, round=.2), box("b", [.0, -.09, 0], [.2, .08, .06], DARK, round=.2)],
              at=[0, ty, tz], rotate=[-45, 0, 0], mode="seam", blend=.009)
    ends = grp("end_joint", [box("a", [.7, 0, D / 2], [.41, 2, D * 3], DARK), box("step", [.49, -.0, D / 2], [.05, .24, D * 3], DARK, round=.1)],
               mode="seam", blend=.009, mirror="x")
    o = .022
    zs = D + o
    frame = [grp("straps", [block(o, FRAME), chamfer(o, FRAME), box("slab", [.39, 0, D / 2], [.095, 2, D * 3], FRAME, mode="intersect")], mirror="x"),
             # ratchet buckle: base, two cheeks; loose strap end below
             grp("buckle", [box("base", [0, 0, .008], [.13, .15, .02], FRAME, round=.2),
                            box("cheek", [.052, 0, .038], [.02, .12, .055], FRAME, round=.3, mirror="x"),
                            box("tongue", [0, -.14, .022], [.07, .17, .014], FRAME, rotate=[-9, 0, 0], round=.2)], at=[.39, .07, zs], mirror="x"),
             box("anchor", [.39, -.215, zs + .012], [.12, .055, .03], FRAME, round=.3, mirror="x")]
    metal = [grp("ratchet", [cyl("drum", [0, 0, .045], .024, .135, STEEL, axis="x", round=.15),
                             S("polygon", "wheel", [.074, 0, .045], [.066, .014, .066], STEEL, points=10, axis="x")], at=[.39, .07, zs], mirror="x"),
             grp("handle", [cyl("stub", [X - .046, .13, .15], .016, .06, STEEL, axis="x", mirror="y"), cyl("grip", [X - .022, 0, .15], .019, .3, STEEL, round=.4)], mirror="x"),
             b4("plate_bolts", [0, -.01, D + .028], .27, .14, .016),
             grp("top_bolts", [cyl("head", [0, 0, .004], .014, .016, STEEL, axis="z", round=.3)], at=[0, ty, tz], rotate=[-45, 0, 0], repeat=lin(2, 1, 1, .48, 0, 0)),
             grp("skirt_bolts", [cyl("head", [0, 0, .021], .016, .018, STEEL, axis="z", round=.3)], at=[0, -ty, tz], rotate=[45, 0, 0], repeat=lin(2, 2, 1, .54, .13, 0))]
    levers = [box("lever", [.39, .135, zs + .068], [.08, .13, .018], ACCENT, rotate=[14, 0, 0], round=.3, mirror="x")]
    about = ("Strapped hull pod: one pressed octagonal-section case with soft facets, raised front face with a stepped hatch, a cover joint on the upper facet and a skirt pad on the lower one, "
             "held by two clamp bands with ratchet buckles and loose strap ends, a grab handle inside each rounded end pocket. Flat back on z = 0.")
    return about, [L("Hull", [casting, front, top, ends], .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1), L("Accent", levers, .5, .2)]


# ---------------------------------------------------------------- plate panel
def panel_six_plates():
    def plate(n, w, h, d, at, ch=.022, b=.024 * 2 ** .5):
        # clip_plate with short bevel cutters: the validator pads the size by cutter length
        q = ch * 2 ** .5
        return grp(n, [box("plate", [0, 0, d / 2], [w, h, d], HULL), box("clip", [w / 2, h / 2, d / 2], [q, q, d * 3], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy", blend=.01),
                       box("bev_x", [w / 2, 0, d], [b, h / 2 + .03 if h > .6 else h + .04, b], HULL, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.011,
                           **({"repeat": lin(1, 2, 1, 0, h / 2, 0)} if h > .6 else {})),
                       box("bev_y", [0, h / 2, d], [w + .04, b, b], HULL, mode="sub", rotate=[45, 0, 0], mirror="y", blend=.011)], at=at)
    g = .009                                     # half gap: joints are 18 mm, half at the tile edges
    cells = [("tall", -.5, 0, -.5, .5, .085), ("wide", 0, .5, 0, .5, .098), ("low_mid", 0, .3, -.5, 0, .082), ("low_right", .3, .5, -.5, 0, .082)]
    hull = [box("back", [0, 0, .02], [1.0, 1.0, .04], FRAME)]
    metal = []
    for n, x0, x1, y0, y1, z in cells:
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 2 * g, y1 - y0 - 2 * g
        hull.append(plate(n, w, h, z - .035, [cx, cy, .035]))
        metal.append(b4(n + "_bolts", [cx, cy, z], w / 2 - .05, h / 2 - .05, .016))
    hull += [
        # tall plate: one access hatch with a stepped latch side
        joint("hatch", [box("a", [-.27, -.1, .085], [.31, .46, .05], DARK, round=.2), box("b", [-.22, .17, .085], [.21, .16, .05], DARK, round=.2),
                        box("notch", [-.11, -.1, .085], [.08, .14, .2], DARK, mode="sub", round=.2)]),
        # wide plate: a stepped skin joint running off its top and right edges
        joint("step", [box("a", [.36, .42, .098], [.46, .36, .05], DARK, round=.15), box("b", [.46, .24, .098], [.34, .22, .05], DARK, round=.15)]),
        joint("lower", [box("a", [.15, -.42, .082], [.19, .34, .05], DARK, round=.2), box("b", [.11, -.22, .082], [.11, .14, .05], DARK, round=.2)]),
        box("vents", [.4, -.25, .082], [.11, .028, .06], DARK, mode="sub", round=.6, blend=.008, repeat=lin(1, 3, 1, 0, .065, 0))]
    about = ("1 x 1 m wall panel: four pressed plates with soft shoulders (one tall half-width, one square and proud, two narrow ones below it), each on four bolts, over a backing frame with "
             "18 mm joints (half at the edges, so it tiles). Stepped access hatch, skin joints and rounded vent slots. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Metal", metal, .35, 1)]


def prims(x):
    return 1 + sum(prims(c) for c in x.get("children", []))


if __name__ == "__main__":
    for t in sys.argv[1:]:
        d = ROOT / "scifi_kitbash/parts/panels" / t
        about, layers = globals()[t]()
        n = 1 + max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")] or [0])
        json.dump({"about": about, "layers": layers}, open(d / "candidates" / f"c{n:02}.json", "w"), indent=1)
        print(t, f"c{n:02}", sum(prims(x) for l in layers for x in l["shapes"]), "prims")
