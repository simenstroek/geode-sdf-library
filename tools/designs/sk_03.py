"""scifi_kitbash batch 03: shield plate, hull block, faceted cap, two armour pods, six-plate panel.
python tools/designs/sk_03.py [type ...]   writes the next free candidates/cNN.json in each panels folder."""
import json, pathlib, sys, math
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, grp, lin, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, STEEL, ACCENT, YELLOW, bolt, clip_plate, seam

M, m = .008, .0045   # main and minor seam depth
T = math.tan


def face(n, p, az, el, kids, **k):
    """Frame on a facet: local +x = the normal (azimuth az from +x toward +z, elevation el toward +y), y up the facet, z across."""
    return grp(n, [grp("tilt", kids, rotate=[0, 0, el])], at=p, rotate=[0, -az, 0], **k)


def cut(n, p, az, el, c=HULL, b=.018, mirror=None):
    """Chamfered plane cut: removes everything beyond the plane through p."""
    f = face(n, p, az, el, [box("half", [.18, 0, 0], [.36, 1.0, 1.35], c)])
    k = {"mode": "sub", "blend": b, "chamfer": True}
    if mirror: return grp(n + "_m", [f], mirror=mirror, **k)
    return {**f, **k}


def fline(n, p, az, el, size, depth, at=(0, 0, 0), **k):
    """Seam outline on a facet."""
    return face(n, p, az, el, [box("s", at, size, DARK)], mode="seam", blend=depth, **k)


def fplate(n, h, w, c, at=(0, 0, 0), t=.03, ch=.03, **k):
    """Clipped-corner plate lying on a facet (thickness along local x, half sunk)."""
    s = ch * 2 ** .5
    return grp(n, [box("plate", [0, 0, 0], [t, h, w], c, round=.06),
                   *[box(f"clip{i}", [0, a * h / 2, d * w / 2], [t * 3, s, s], c, mode="sub", rotate=[45, 0, 0]) for i, (a, d) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)])]], at=at, **k)


def fbolts(n, x, pts, r=.016):
    """Socket-head bolts facing the facet normal."""
    return grp(n, [grp(f"b{i}", [cyl("head", [x, y, z], r, r * 1.4, STEEL, axis="x", round=.3),
                                 S("polygon", "socket", [x + r * .7, y, z], [r, r, r], DARK, points=6, axis="x", mode="sub")]) for i, (y, z) in enumerate(pts)])


def bolts(n, pts, z, r=.016, **k):
    return grp(n, [bolt(f"b{i}", [x, y, z], r) for i, (x, y) in enumerate(pts)], **k)


def four(a, b): return [(a, b), (a, -b), (-a, b), (-a, -b)]


# ---------------------------------------------------------------- shield
def shield_radiation():
    zc = .19                                   # mid plane of the main leaf
    zf = zc + .035
    def clipc(n, x, y, a=.11, c=HULL):
        return box(n, [x, y, 0], [a * 2 ** .5, a * 2 ** .5, .4], c, mode="sub", rotate=[0, 0, 45])
    main = grp("main", [box("leaf", [.14, 0, 0], [.56, 1.0, .07], HULL, round=.08),
                        clipc("ct", .42, .5), clipc("cb", .42, -.5)], at=[0, 0, zc])
    wing = grp("wing", [box("leaf", [-.15, 0, 0], [.30, 1.0, .07], HULL_D, round=.08),
                        clipc("ct", -.30, .5, .14, HULL_D), clipc("cb", -.30, -.5, .14, HULL_D),
                        seam("line", [-.19, 0, .035], [.14, .66, .05], M),
                        seam("tick", [-.19, .1, .035], [.3, .004, .05], m)], at=[-.14, 0, zc], rotate=[0, -32, 0])
    hull = [wing, main, cyl("bend", [-.14, 0, zc], .036, 1.0, HULL, round=.05),
            grp("face_plate", [clip_plate("p", .44, .88, .02, .05, HULL_L, bevel=.008)], at=[.13, 0, zf - .006]),
            seam("step_hi", [.13, .46, zf], [.30, .24, .09], M), seam("step_lo", [.13, -.46, zf], [.30, .24, .09], M),
            seam("edge_slot", [.42, 0, zf], [.08, .5, .05], M)]
    zp = zf + .014                              # face plate surface
    def blade(a):
        half = lambda n, q: grp(n, [box("h", [0, .15, 0], [.3, .3, .1], DARK)], rotate=[0, 0, q], mode="intersect")
        return grp(f"blade{a}", [cyl("o", [0, 0, 0], .128, .012, DARK, axis="z"), cyl("i", [0, 0, 0], .044, .1, DARK, axis="z", mode="sub"),
                                 half("from", a - 30), half("to", a + 30 - 180)])
    sign = [cyl("disc", [.13, 0, zp], .165, .014, YELLOW, axis="z", round=.1),
            grp("trefoil", [blade(90), blade(210), blade(330), cyl("dot", [0, 0, 0], .028, .012, DARK, axis="z")], at=[.13, 0, zp + .006])]
    frame = [grp("handle", [cyl("stub", [.45, .2, zc], .026, .12, FRAME, axis="x"), cyl("boss", [.428, .2, zc], .042, .03, FRAME, axis="x", round=.15)], mirror="y"),
             cyl("grip", [.505, 0, zc], .028, .452, FRAME, round=.5)]
    metal = [bolts("plate_bolts", [(.13 + x, y) for x, y in four(.17, .39)], zp, .022)]
    about = ("Folded radiation shield, carried or clipped on a hull edge. A 7 cm plate bent once along its height (the wing swept 32 deg back to the hull plane), "
             "bolted face plate with the radiation sign, tube handle on the right edge. Mounts by the wing tip and handle side.")
    return about, [L("Hull", hull, .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1), L("Accent", sign, .5, .1)]


# ---------------------------------------------------------------- long hex block
def plate_hex_long():
    W, H, D = 1.12, .74, .16
    lips = grp("lips", [grp("lip", [box("bar", [0, .372, .065], [.52, .07, .10], HULL_D, round=.1),
                                    box("ch", [.26, .41, .065], [.07, .07, .3], HULL_D, mode="sub", rotate=[0, 0, 45], mirror="x")])], mirror="y")
    body = clip_plate("body", W, H, D, .21, HULL, bevel=.04)
    mid = grp("mid", [box("p", [0, 0, D], [.56, .58, .03], HULL_L, round=.06),
                      box("notch_side", [.28, 0, D], [.12, .24, .2], HULL_L, mode="sub", mirror="x"),
                      box("notch_corner", [.28, .29, D], [.13, .13, .2], HULL_L, mode="sub", rotate=[0, 0, 45], mirror="x"),
                      box("notch_corner_lo", [.28, -.29, D], [.13, .13, .2], HULL_L, mode="sub", rotate=[0, 0, 45], mirror="x")])
    ends = grp("end_joint", [box("outer", [.49, 0, D / 2], [.26, .9, .4], DARK), box("jog", [.37, 0, D / 2], [.08, .34, .5], DARK)], mode="seam", blend=M, mirror="x")
    hull = [lips, body, mid, ends,
            grp("end_pad", [box("p", [.47, 0, D], [.15, .36, .034], HULL_D, round=.08),
                            box("slot", [.485, 0, D + .02], [.045, .24, .06], DARK, mode="sub", blend=.008, chamfer=True)], mirror="x"),
            grp("socket", [box("s", [W / 2, 0, .075], [.11, .26, .085], DARK)], mode="sub", blend=.008, chamfer=True, mirror="x"),
            seam("top_hatch", [0, .25, D], [.34, .09, .08], m), seam("bot_hatch", [0, -.25, D], [.34, .09, .08], m),
            seam("mid_line", [-.06, -.03, D + .015], [.20, .50, .04], m),
            seam("back_frame", [0, 0, 0], [.8, .46, .03], M)]
    frame = [grp("socket_bar", [box("bar", [.555, 0, .075], [.03, .30, .03], FRAME, round=.2)], mirror="x")]
    metal = [bolts("end_bolts", four(.355, .26) + four(.47, .215), D, .017), bolts("mid_bolts", four(.215, .205), D + .015, .015),
             bolts("lip_bolts", four(.2, .372), .115, .014)]
    accent = [box("tag", [.175, -.15, D + .017], [.05, .085, .008], ACCENT, round=.15)]
    about = ("Long clipped-octagon hull block: a 16 cm slab with broad front bevel, raised centre plate, two end plates behind stepped seams with slot sockets, "
             "barred grab sockets in both end faces and lipped tongues top and bottom. Back flat on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1), L("Accent", accent, .5, .2)]


# ---------------------------------------------------------------- faceted cap
def armour_cap_pyramid():
    R, el = .48, 36
    k = T(math.radians(el))
    body = [box("block", [0, 0, R / 2], [2 * R, .82, R], HULL, round=.02),
            cut("vert_diag", [R * .7071, 0, R * .7071], 45, 0, mirror="x"),
            cut("sh_front", [0, 0, R], 90, el), cut("sh_side", [R, 0, 0], 0, el, mirror="x"), cut("sh_diag", [R * .7071, 0, R * .7071], 45, el, mirror="x"),
            cyl("notch", [0, .42, 0], .12, .14, DARK, mode="sub", blend=.015, chamfer=True),
            seam("waist", [0, -.6, .3], [2, 1.2, 1.4], M, DARK)]
    def at(az, y, r):
        a = math.radians(az); return [r * math.cos(a), y, r * math.sin(a)]
    hull, metal = list(body), []
    y = .19; r = R - y * k
    for name, az, n in (("front", 90, 1), ("side", 0, 2), ("diag", 45, 2)):
        mir = {"mirror": "x"} if n == 2 else {}
        p = at(az, y, r)
        if name == "side": p[2] = .085
        if name != "diag":
            hull.append(grp(name + "_hatch", [face("f", p, az, el, [fplate("p", .25, .15 if name == "front" else .11, HULL_L, ch=.035)])], **mir))
            metal.append(grp(name + "_hb", [face("f", p, az, el, [fbolts("b", .018, [(.085, 0), (-.085, 0)])])], **mir))
        else:
            hull.append(grp("diag_line", [face("f", p, az, el, [box("s", [0, -.04, 0], [.07, .16, .19], DARK)])], mirror="x", mode="seam", blend=m))
            metal.append(grp("diag_b", [face("f", p, az, el, [fbolts("b", .0, [(.12, 0)], .022)])], mirror="x"))
        q = at(az, -.215, R)
        if name == "side": q[2] = .095
        if name == "front":
            hull.append(face("front_base", q, az, 0, [fplate("p", .17, .27, HULL_D, at=[0, .06, 0], ch=.04)]))
            hull.append(fline("front_foot_line", q, az, 0, [.08, .11, .28], M, at=[0, -.135, 0]))
            metal.append(face("front_bb", q, az, 0, [fbolts("b", .018, [(.11, .1), (.11, -.1), (.01, .1), (.01, -.1)])]))
        else:
            hull.append(grp(name + "_base", [face("f", q, az, 0, [fplate("p", .30, .14 if name == "side" else .23, HULL_D if name == "side" else HULL, ch=.055, t=.026)])], mirror="x"))
            metal.append(grp(name + "_bb", [face("f", q, az, 0, [fbolts("b", .016, [(.105, .035), (-.105, -.035)])])], mirror="x"))
    frame = [box("foot_front", [0, -.4, R - .02], [.3, .05, .08], FRAME, round=.2)]
    about = ("Faceted cap for a hull end or shoulder: half-octagon base (1.0 wide, 0.5 deep) under a truncated half pyramid, notched at the back of the top. "
             "Waist seam, corner plates and bolted hatches on every face. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1)]


# ---------------------------------------------------------------- faceted pod
def armour_pod_faceted():
    X, Y, D, C = .62, .41, .46, .93
    body = [box("block", [0, 0, D / 2], [2 * X, 2 * Y, D], HULL, round=.02),
            cut("long_top", [0, Y, D - .18], 90, 45), cut("long_bot", [0, -Y, D - .18], 90, -45),
            cut("end_front", [X - .25, 0, D], 45, 0, mirror="x"),
            cut("end_top", [X - .22, Y, 0], 0, 45, mirror="x"), cut("end_bot", [X - .22, -Y, 0], 0, -45, mirror="x"),
            cut("corner_top", [X, Y, C - X - Y], 45, 35.26, mirror="x"), cut("corner_bot", [X, -Y, C - X - Y], 45, -35.26, mirror="x")]
    # corner facet: x+y+z = C between the three edge chamfers, so its centre is their minima plus a third of the rest
    a, b, c = X + D - .25, X + Y - .22, Y + D - .18
    low = (C - c, C - a, C - b)
    g = [v + (C - sum(low)) / 3 for v in low]
    hull = list(body)
    for s, n in ((1, "tri_top"), (-1, "tri_bot")):
        hull.append(grp(n, [face("f", [g[0], s * g[1], g[2]], 45, s * 35.26,
                                 [S("polygon", "tri", [0, 0, 0], [.21, .06, .21], DARK, points=3, axis="x")])], mode="sub", blend=.008, chamfer=True, mirror="x"))
    # square recess in each slanted end face and in the end face itself
    ex, ez = X - .125, D - .125
    hull.append(grp("end_window", [face("f", [ex, 0, ez], 45, 0, [box("r", [0, 0, 0], [.07, .24, .2], DARK)])], mode="sub", blend=.008, chamfer=True, mirror="x"))
    hull.append(grp("end_plate", [face("f", [ex - .02, 0, ez - .02], 45, 0, [box("p", [0, 0, 0], [.028, .17, .13], HULL_D, round=.1)])], mirror="x"))
    hull.append(grp("end_socket", [box("r", [X, 0, .1], [.08, .2, .1], DARK)], mode="sub", blend=.008, chamfer=True, mirror="x"))
    # front face: raised hatch, stepped lines
    hull += [clip_plate("hatch", .36, .22, .022, .035, HULL_L, bevel=.008, at=[0, -.06, D - .006]),
             grp("front_line", [box("a", [0, -.03, D], [.52, .42, .1], DARK), box("b", [0, .2, D], [.34, .1, .1], DARK)], mode="seam", blend=M)]
    tp = [0, Y - .09, D - .09]
    hull += [face("top_lines", tp, 90, 45, [box("base", [0, -.04, 0], [.08, .12, .24], DARK), box("neck", [0, .06, 0], [.08, .12, .14], DARK)], mode="seam", blend=M),
             fline("branch", tp, 90, 45, [.08, .006, .14], m, at=[0, .06, .2]), fline("branch2", tp, 90, 45, [.08, .006, .14], m, at=[0, .06, -.2])]
    bp = [0, -Y + .09, D - .09]
    hull.append(fline("bot_lines", bp, 90, -45, [.08, .15, .46], m))
    metal = [bolts("front_bolts", four(.215, .12), D, .019),
             face("top_bolts", tp, 90, 45, [fbolts("b", 0, [(.0, .17), (.0, -.17)], .018)]),
             face("bot_bolts", bp, 90, -45, [fbolts("b", 0, [(0, .27), (0, -.27)], .018)])]
    about = ("Long faceted armour pod on a hull: 1.24 x 0.82 x 0.46, long edges chamfered at 45 deg, ends folded into facets with square recesses on the slopes "
             "and triangle recesses on the corner facets, raised hatch and broken seam lines. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Metal", metal, .35, 1)]


# ---------------------------------------------------------------- strapped pod
def armour_pod_strapped():
    X, Y, D = .60, .42, .46
    def section(o, c, X_):
        return [box("block", [0, 0, (D + o) / 2], [2 * X_, 2 * (Y + o), D + o], c, round=.02),
                cut("fr_top", [0, Y + o, D - .19 + o * .41], 90, 45, c), cut("fr_bot", [0, -Y - o, D - .19 + o * .41], 90, -45, c)]
    body = section(0, HULL, X) + [cut("end_front", [X - .13, 0, D], 45, 0, mirror="x"),
                                  cut("end_top", [X - .13, Y, 0], 0, 45, mirror="x"), cut("end_bot", [X - .13, -Y, 0], 0, -45, mirror="x")]
    hull = body + [
        grp("end_recess", [box("r", [X, 0, .15], [.09, .44, .2], DARK)], mode="sub", blend=.012, chamfer=True, mirror="x"),
        grp("end_rib", [box("r", [X - .04, 0, .15], [.035, .46, .07], HULL_D, round=.15)], mirror="x"),
        clip_plate("plate", .66, .40, .032, .075, HULL_L, bevel=.012, at=[0, -.035, D - .004]),
        seam("plate_step", [0, -.035, D + .03], [.34, .28, .05], m),
        face("top_access", [0, Y - .095, D - .095], 90, 45, [fplate("p", .19, .30, HULL_D, ch=.028, t=.026), seam("s", [.012, 0, 0], [.04, .12, .22], m)]),
        seam("end_joint", [0, 0, .2], [.98, 2, 1], M),
        seam("waist", [0, -.6, .2], [2, .74, 1], m)]
    def strap(n, x, c, o, w):
        return grp(n, section(o, c, X) + [box("slab", [x, 0, D / 2], [w, 2, D * 3], c, mode="intersect")])
    frame = [grp("straps", [strap("strap", .39, FRAME, .022, .095)], mirror="x"),
             grp("buckles", [box("b", [.39, .255, D + .026], [.125, .07, .035], FRAME, round=.2), box("b2", [.39, -.255, D + .026], [.125, .07, .035], FRAME, round=.2)], mirror="x"),
             grp("top_lug", [box("l", [.39, Y + .03, .13], [.125, .045, .08], FRAME, round=.2)], mirror="xy")]
    metal = [bolts("buckle_bolts", four(.39, .255), D + .043, .02), bolts("plate_bolts", [(x, y - .035) for x, y in four(.27, .15)], D + .027, .014),
             face("top_b", [0, Y - .095, D - .095], 90, 45, [fbolts("b", .014, four(.065, .12), .013)])]
    accent = [box("tag", [-.19, -.16, D + .029], [.11, .035, .008], ACCENT, round=.15)]
    about = ("Strapped hull pod: octagonal-section case (1.2 x 0.84 x 0.46) held by two clamp bands with buckles and lugs, a raised front plate, a bolted access "
             "cover on the upper facet and ribbed recesses in both ends. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Frame", frame, .5, .7), L("Metal", metal, .35, 1), L("Accent", accent, .5, .2)]


# ---------------------------------------------------------------- six plates
def panel_six_plates():
    z = .08
    plate = clip_plate("p", .317, .484, .045, .022, HULL, bevel=.011, at=[0, 0, z - .045])
    hull = [box("back", [0, 0, .02], [1.0, 1.0, .04], DARK),
            grp("plates", [plate], repeat=lin(3, 2, 1, 1 / 3, .5, 0)),
            # broken lines, two depths
            grp("step_tl", [box("a", [-.47, .09, z], [.26, .08, .05], DARK), box("b", [-.36, .11, z], [.10, .12, .05], DARK)], mode="seam", blend=m),
            grp("step_br", [box("a", [.47, -.09, z], [.26, .08, .05], DARK), box("b", [.36, -.11, z], [.10, .12, .05], DARK)], mode="seam", blend=m),
            seam("hatch", [0, -.25, z], [.18, .26, .05], M), seam("hatch_in", [0, -.25, z], [.12, .20, .05], m),
            grp("vents", [box("slot", [0, 0, 0], [.15, .022, .05], DARK)], at=[.333, .25, z], mode="sub", blend=.006, chamfer=True, repeat=lin(1, 3, 1, 0, .055, 0)),
            clip_plate("pad", .17, .24, .018, .03, HULL_L, bevel=.006, at=[0, .25, z - .008])]
    metal = [grp("bolts", [grp("four", [bolt("b", [0, 0, z], .015)], repeat=lin(2, 2, 1, .24, .40, 0))], repeat=lin(3, 2, 1, 1 / 3, .5, 0))]
    accent = [box("tag", [-.333, -.34, z + .001], [.09, .024, .008], ACCENT, round=.15)]
    about = ("1 x 1 m wall panel: 3 x 2 bevelled plates, each on four bolts, over a dark backing with 16 mm joints (half at the edges, so it tiles). "
             "Vent slots, a small raised pad, a double-line hatch and two stepped lines break the grid. Flat back on z = 0.")
    return about, [L("Hull", hull, .55, .6), L("Metal", metal, .35, 1), L("Accent", accent, .5, .2)]


if __name__ == "__main__":
    for t in sys.argv[1:]:
        d = ROOT / "scifi_kitbash/parts/panels" / t
        about, layers = globals()[t]()
        n = 1 + max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")] or [0])
        json.dump({"about": about, "layers": layers}, open(d / "candidates" / f"c{n:02}.json", "w"), indent=1)
        print(t, f"c{n:02}")
