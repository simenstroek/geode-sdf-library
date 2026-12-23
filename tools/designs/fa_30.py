"""Fantasy batch FA30: books, scrolls, map, quill, letter, armillary, keys.  python tools/designs/fa_30.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *

PAGE, PAGE_D, INK, CORD, CORD_D, BR, BR_L, BR_D = "#d9c79c", "#b7a478", "#6d5c46", "#8a6c42", "#6a5032", BRASS, "#c29d52", "#7c602c"


def cap(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": [round(v, 4) for v in a], "to": [round(v, 4) for v in b], "radius": r, "color": c, "round": 1, "blend": k.pop("blend", 0), **k}

def path(n, pts, r, c, blend=.002):
    return grp(n, [cap(f"s{i}", a, b, r, c, blend=blend) for i, (a, b) in enumerate(zip(pts, pts[1:]))])

def torus(n, at, R, r, c, axis="y", **k):
    return grp(n, [cyl("o", [0, 0, 0], R+r, 2*r, c, axis=axis, round=1), cyl("i", [0, 0, 0], R-r, 6*r, c, axis=axis, mode="sub")], at=at, **k)

def spiral(c, a, turn, w, depth, turns):
    """Seam arcs (in x-y, cut along z) stepping out in radius: upper halves about 0, lower halves about turn/2."""
    out = []
    for k in range(turns):
        for j, (cx, R, s) in enumerate(((0, a+turn*k, 1), (turn/2, a+turn*k+turn/2, -1))):
            out.append(grp(f"arc{k}{j}", [cyl("o", [0, 0, 0], R+w/2, depth, c, axis="z"), cyl("i", [0, 0, 0], R-w/2, depth+.1, c, axis="z", mode="sub"),
                                          box("half", [0, s*.5, 0], [2, 1, 1], c, mode="intersect")], at=[cx, 0, 0]))
    return out


# ---- closed book ----
def book_closed():
    y0, t, bt, hx, hz = .003, .092, .013, .12, .16
    def spine(n, r, z, lz, c):
        return grp(n, [cyl("round", [-.104, (y0+t)/2, z], r, lz, c, axis="z", round=.12), box("half", [-.155, (y0+t)/2, z], [.102, .2, lz+.02], c, mode="intersect")])
    cover = [grp("boards", [box("bottom", [0, y0+bt/2, 0], [2*hx, bt, 2*hz], LEATHER, round=.3), box("top", [0, t-bt/2, 0], [2*hx, bt, 2*hz], LEATHER, round=.3)]),
             spine("spine", (t-y0)/2, 0, 2*hz, LEATHER),
             grp("bands", [spine("band", (t-y0)/2+.005, 0, .018, LEATHER_D)], repeat=lin(nz=4, sz=.082)),
             grp("tooling", [box("o", [.004, t, 0], [.19, .007, .27], LEATHER_D), box("i", [.004, t, 0], [.178, .02, .258], LEATHER_D, mode="sub")], mode="sub"),
             box("strap_top", [.093, t+.002, 0], [.066, .007, .036], LEATHER_D, round=.4),
             box("strap_edge", [.1235, .051, 0], [.008, .09, .036], LEATHER_D, round=.4)]
    pz = hz-.012
    pages = [box("block", [-.003, (y0+t)/2, 0], [.222, t-y0-2*bt+.002, 2*pz], PAGE),
             cyl("fore_hollow", [.108+.135, (y0+t)/2, 0], .14, 1, PAGE_D, axis="z", mode="sub"),
             grp("lines_fore", [box("g", [.104, 0, 0], [.012, .003, 2*pz-.012], PAGE_D)], at=[0, (y0+t)/2, 0], repeat=lin(ny=6, sy=.0095), mode="sub"),
             grp("lines_ends", [box("g", [0, 0, pz], [.21, .003, .006], PAGE_D, mirror="z")], at=[0, (y0+t)/2, 0], repeat=lin(ny=6, sy=.0095), mode="sub")]
    def corner(n, y, sy):
        L = .05                                                          # leg of the triangle; the diagonal cut keeps the outer half
        m = math.sqrt(.5)*.05
        return grp(n, [box("plate", [hx+.004-L/2, y, hz+.004-L/2], [L, bt+.006, L], BR, round=.08),
                       box("diag", [hx+.004-L/2-m, y, hz+.004-L/2-m], [.2, .2, .1], BR, rotate=[0, 45, 0], mode="sub"),
                       ball("stud", [hx-.01, y+sy*(bt/2+.003), hz-.01], [.012, .007, .012], BR_L)], mirror="z")
    brass = [corner("corners_top", t-bt/2, 1), corner("corners_bottom", y0+bt/2, -1),
             grp("boss", [box("diamond", [.004, t+.001, 0], [.044, .006, .044], BR, rotate=[0, 45, 0], round=.15), ball("knob", [.004, t+.004, 0], [.022, .01, .022], BR_L)]),
             grp("clasp", [box("plate", [.085, t+.006, 0], [.036, .007, .046], BR, round=.3), cyl("tip", [.064, t+.006, 0], .017, .007, BR, round=.3),
                           ball("pin", [.072, t+.01, 0], [.016, .012, .016], BR_L), box("catch", [.127, .03, 0], [.007, .024, .046], BR, round=.3)])]
    def strip(n, a, b):
        d = [q-p for p, q in zip(a, b)]; l = math.hypot(d[1], d[2])
        return box(n, [(p+q)/2 for p, q in zip(a, b)], [.026, .007, l+.006], VELVET, rotate=[math.degrees(math.atan2(-d[1], d[2])), 0, 0], round=.3)
    ribbon = [grp("ribbon", [strip("out", [-.055, .05, .13], [-.055, .048, .17]), strip("down", [-.055, .048, .17], [-.055, .0035, .195]),
                             strip("flat", [-.055, .0035, .195], [-.055, .0035, .235]),
                             box("notch", [-.055, .004, .238], [.018, .03, .018], VELVET, rotate=[0, 45, 0], mode="sub")])]
    tags = {"is": "book", "aka": ["tome", "clasped book", "grimoire"], "setting": ["library", "church"], "mount": "surface",
            "layers": {"Leather": {"material": "leather"}, "Paper": {"material": "parchment"}, "Metal": {"material": "brass"}, "Cloth": {"material": "velvet"}}}
    return ("Mass: two leather boards, a half-round spine with four raised bands, page block set back one board with a hollow fore edge. Cut: tooled frame, page grooves. "
            "Mirror: brass corners on both boards. Added: strap clasp over the fore edge, ribbon.", tags,
            [L("Leather", cover, .7), L("Paper", pages, .9), L("Metal", brass, .4, 1), L("Cloth", ribbon, .9)])


# ---- open book ----
def book_open():
    def body(s, dy=0, c=PAGE):
        return grp("body", [box("stack", [s*.119, .027+dy, 0], [.236, .03, .31], c, round=.12),
                            cyl("swell", [s*.07, .003+dy, 0], .06, .31, c, axis="z", blend=.03),
                            box("floor", [s*.119, .112+dy, 0], [.236, .2, .31], c, mode="intersect")])
    def follow(n, cutters, s, depth):
        """Cutter reaching `depth` into the curved page: the boxes minus the page lowered by depth."""
        low = body(s, -depth, INK); low["mode"] = "sub"
        return grp(n, cutters+[low], mode="sub")
    def half(n, s, initial):
        line = lambda nm, x0, x1, z, m: box(nm, [s*(x0+x1)/2, .07, z], [x1-x0, .08, .006], INK, repeat=lin(nz=m, sz=.022))
        lines = [line("l", .036, .205, 0, 12)] if not initial else [line("beside", .036, .104, -.088, 4), line("below", .036, .205, .044, 8)]
        k = [body(s), cyl("gutter", [0, .078, 0], .046, .5, PAGE_D, axis="z", mode="sub", blend=.012), follow("lines", lines, s, .0025)]
        if initial: k.append(follow("panel", [box("p", [s*.163, .07, -.088], [.084, .08, .084], INK)], s, .004))
        k.append(grp("edges", [box("g", [s*.238, 0, 0], [.012, .0028, .4], PAGE_D)], at=[0, .027, 0], repeat=lin(ny=3, sy=.008), mode="sub"))
        return grp(n, k)
    leaf = grp("leaf", [almond("blade", [0, 0, 0], .019, .03, .007, INK),
                        box("vein", [0, -.008, .003], [.004, .06, .005], PAGE_D)], at=[-.163, .0385, -.088], rotate=[-90, 0, 0])
    leaf["children"].append(cap("stalk", [0, -.03, 0], [.012, -.04, 0], .003, INK))
    pages = [half("right", 1, False), half("left", -1, True), leaf]
    leather = [box("cover", [0, .007, 0], [.51, .014, .344], LEATHER, round=.25), cyl("spine", [0, .012, 0], .012, .35, LEATHER_D, axis="z", round=.3),
               box("tooling", [.247, .014, 0], [.004, .006, .33], LEATHER_D, mode="sub", mirror="x")]
    brass = [grp("clasps", [box("tab", [.255, .01, .07], [.02, .018, .034], BR, round=.3), ball("pin", [.259, .02, .07], .012, BR_L)], mirror="x")]
    tags = {"is": "book", "aka": ["open book", "tome", "spellbook"], "setting": ["library", "church"], "mount": "surface",
            "layers": {"Leather": {"material": "leather"}, "Paper": {"material": "parchment"}, "Metal": {"material": "brass"}}}
    return ("Mass: leather cover showing round two swelling page blocks that meet in a gutter. Cut: gutter, line grooves following the curve, a sunk initial panel with a raised leaf, page edges. Added: clasp tabs.",
            tags, [L("Paper", pages, .9), L("Leather", leather, .7), L("Metal", brass, .4, 1)])


# ---- scrolls ----
def scrolls_tied():
    R = .042
    def scroll(n, at, ln, turn):
        return grp(n, [cyl("roll", [0, 0, 0], R, ln, PAGE, axis="x", round=.06),
                       grp("ends", [grp("face", spiral(INK, .013, .014, .004, .022, 2), at=[ln/2, 0, 0], rotate=[0, 90, 0])], mirror="x", mode="sub"),
                       cyl("bore", [0, 0, 0], .0065, ln+.1, INK, axis="x", mode="sub"),
                       box("flap", [0, R*math.cos(turn), R*math.sin(turn)], [ln+.1, .006, .006], PAGE_D, rotate=[math.degrees(turn), 0, 0], mode="sub")], at=at)
    cs = [(R, R+.002), (R, -R-.002), (R+.07, 0)]                     # (y, z) of the three axes
    paper = [scroll("front", [.012, *cs[0]], .36, .7), scroll("back", [-.015, *cs[1]], .34, -.5), scroll("top", [0, *cs[2]], .38, .25)]
    # cord: rounded triangle round the three rolls, pulled tight (hull of the three circles)
    rr = R+.003
    pts = []
    for i, (y, z) in enumerate(cs):
        pts += [(y+rr*math.cos(a), z+rr*math.sin(a)) for a in [2*math.pi*j/12 for j in range(12)]]
    def hull(p):
        p = sorted(set((round(z, 5), round(y, 5)) for y, z in p)); cr = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
        out = []
        for q in (p, p[::-1]):
            h = []
            for v in q:
                while len(h) > 1 and cr(h[-2], h[-1], v) <= 0: h.pop()
                h.append(v)
            out += h[:-1]
        return out
    ring_ = [(0, max(y, .006), z) for z, y in hull(pts)]; ring_.append(ring_[0])
    cord = [grp("wraps", [grp("turn", [path("loop", ring_, .0055, CORD)], at=[.085, 0, 0], repeat=lin(nx=2, sx=.0125))], mirror="x")]
    ky, kz = .097, .045
    def knot(n, x):
        return grp(n, [ball("knot", [x, ky, kz], [.022, .018, .018], CORD_D),
                       path("tail_a", [(x, ky, kz+.003), (x+.018, .075, kz+.035), (x+.028, .045, kz+.047), (x+.04, .01, kz+.052), (x+.065, .006, kz+.062)], .0055, CORD, .004),
                       path("tail_b", [(x, ky, kz+.003), (x-.012, .07, kz+.04), (x-.01, .038, kz+.049)], .0055, CORD_D, .004)])
    cord += [knot("knot_r", .09), knot("knot_l", -.085)]
    tags = {"is": "scroll", "aka": ["scrolls", "parchments", "rolled documents"], "setting": ["library"], "mount": "surface",
            "layers": {"Paper": {"material": "parchment"}, "Rope": {"material": "rope"}}}
    return ("Mass: three rolled parchments, two below one above. Cut: spiral seam ends, centre bore, outer flap line. Added: cord wrapped twice round the bundle at two places, knotted with tails.",
            tags, [L("Paper", paper, .85), L("Rope", cord, .95)])


# ---- map ----
def map_scroll():
    X, R, hz = .29, .04, .2
    roll = grp("rolls", [cyl("roll", [X, R, 0], R, 2*hz+.03, PAGE, axis="z", round=.08),
                         grp("face", spiral(INK, .011, .01, .0035, .024, 3), at=[X, R, hz+.015]),
                         grp("face_back", spiral(INK, .011, .01, .0035, .024, 3), at=[X, R, -hz-.015]),
                         cyl("bore", [X, R, 0], .0065, 1, INK, axis="z", mode="sub")], mirror="x")
    def tear(i, x, z, s, a): return box(f"tear{i}", [x, 0, z], [s, .06, s*.8], PAGE_D, rotate=[0, a, 0], mode="sub")
    sheet = grp("sheet", [box("sheet", [0, .005, 0], [2*X, .01, 2*hz], PAGE)] +
                [tear(i, x, z, s, a) for i, (x, z, s, a) in enumerate((
                    (-.19, hz, .03, 45), (-.07, hz+.004, .018, 30), (.05, hz, .026, 52), (.17, hz+.006, .022, 38),
                    (-.15, -hz-.004, .022, 40), (-.02, -hz, .032, 55), (.12, -hz, .016, 45), (.2, -hz-.004, .024, 35)))])
    LAND, PEAK = "#b08f55", "#7c6440"
    slab = lambda n, x, z, w, d, a, brush="cube": S(brush, n, [x, .012, z], [w, .008, d], LAND, rotate=[0, a, 0])
    def bite(n, x, z, w, a, d=None): return box(n, [x, .012, z], [w, .05, d or w], LAND, rotate=[0, a, 0], mode="sub")
    # one plate, its coast cut out of it, then the headlands
    land = grp("land", [slab("core", -.072, -.02, .205, .15, 4),
                        bite("corner_nw", -.178, -.098, .085, 38), bite("corner_ne", .035, -.096, .08, 52), bite("corner_se", .037, .052, .082, 30),
                        bite("corner_sw", -.176, .062, .062, 55), bite("bay_n", -.078, -.104, .046, 28), bite("bay_e", .034, -.022, .036, 45),
                        bite("fjord_w", -.175, -.012, .06, 14, .02), bite("bay_s", -.105, .063, .044, 62),
                        slab("cape", .022, -.048, .048, .048, 28), slab("spit", .002, .05, .085, .024, -34), slab("head_n", -.118, -.09, .042, .042, 38)])
    course = [(-.072, -.03), (-.085, -.008), (-.07, .012), (-.08, .034), (-.066, .08)]
    for i, (a, b) in enumerate(zip(course, course[1:])):
        dx, dz = b[0]-a[0], b[1]-a[1]
        land["children"].append(box(f"river{i}", [(a[0]+b[0])/2, .017, (a[1]+b[1])/2], [math.hypot(dx, dz)+.004, .008, .0055], INK,
                                    rotate=[0, math.degrees(math.atan2(-dz, dx)), 0], mode="sub"))
    isles = [grp("isle_a", [slab("a", .095, .085, .045, .032, 25), slab("b", .118, .1, .032, .02, -30), bite("c", .1, .066, .018, 45)]),
             grp("isle_b", [slab("a", .165, .04, .028, .022, -35), slab("b", .156, .056, .016, .026, 15)])]
    peaks = [lathe(f"peak{i}", [x, .02, z], [[r, -.006], [r*.45, h*.45], [0, h]], PEAK) for i, (x, z, r, h) in enumerate(
        ((-.135, -.012, .014, .012), (-.108, -.038, .018, .018), (-.078, -.058, .021, .022), (-.045, -.062, .016, .015), (-.018, -.048, .012, .011)))]
    def dash(i, x, z, a): return box(f"dash{i}", [x, .011, z], [.018, .004, .007], "#8c2b2b", rotate=[0, a, 0])
    route = [dash(i, x, z, a) for i, (x, z, a) in enumerate(((-.21, .09, -35), (-.186, .11, -28), (-.158, .125, -12), (-.128, .128, 5), (-.098, .122, 18), (-.068, .116, 0),
                                                             (-.038, .122, -22), (-.01, .134, -20)))]
    route += [box("cross_a", [.028, .011, .142], [.038, .005, .009], "#8c2b2b", rotate=[0, 45, 0]), box("cross_b", [.028, .011, .142], [.038, .005, .009], "#8c2b2b", rotate=[0, -45, 0])]
    star = grp("compass", [almond("ns", [0, 0, 0], .0135, .072, .007, INK), almond("ew", [0, 0, 0], .0135, .072, .007, INK, rotate=[0, 0, 90]),
                           almond("d1", [0, 0, 0], .009, .042, .006, INK, rotate=[0, 0, 45]), almond("d2", [0, 0, 0], .009, .042, .006, INK, rotate=[0, 0, -45]),
                           torus("ring", [0, 0, 0], .044, .0035, INK, "z")], at=[.155, .0105, -.095], rotate=[-90, 0, 0])
    tags = {"is": "map", "aka": ["treasure map", "chart", "map scroll"], "setting": ["library", "ship"], "mount": "surface",
            "layers": {"Paper": {"material": "parchment"}}}
    return ("Mass: a thin sheet with both ends curled into rolls (mirrored). Cut: spiral seam roll ends, torn notches in the long edges. Added: one raised coastline with bays, a sunk river, a mountain ridge, two islands, a dotted route to a cross, a ringed compass star.",
            tags, [L("Paper", [sheet, roll, land, *isles, *peaks, *route, star], .9)])


# ---- quill and inkwell ----
def quill_inkwell():
    k = .72                                                              # pot scale: the tall feather must stay inside 0.4 m
    def turned(n, prof, c, **kw):
        ys = [y*k for y, _ in prof]; mid = (ys[0]+ys[-1])/2
        return lathe(n, [0, mid, 0], [[r*k, y*k-mid] for y, r in prof], c, **kw)
    pot = [turned("body", [(0, .056), (.008, .065), (.03, .069), (.05, .06), (.063, .04), (.072, .027), (.083, .025), (.089, .033), (.096, .034), (.103, .028)], BR),
           turned("well", [(.012, .012), (.02, .046), (.034, .052), (.048, .043), (.062, .022), (.074, .016), (.115, .016)], BR_D, mode="sub")]
    top = .372
    def P(u):
        v = min(max((u-.16)/.84, 0), 1)
        return (.07*u*u-.022*math.sin(2*math.pi*v), .008+(top-.008)*u, .06*v*v)
    us = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .98]
    shaft = [cap(f"s{i}", P(a), P(b), .0049-.0002*i, "#cbbf9f", blend=.003) for i, (a, b) in enumerate(zip(us, us[1:]))]
    u0, u1, n = .36, 1.0, 13
    step = (u1-u0)/n
    vane, slits = [], []
    def frame(nm, u, kids, **kw):
        """Group whose local +y runs along the shaft at u."""
        d = [q-p for p, q in zip(P(u-.02), P(u+.02))]
        rz = math.degrees(math.atan2(-d[0], d[1])); rx = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
        return grp(nm, [grp("in_plane", kids, rotate=[0, 0, rz])], at=P(u), rotate=[rx, 0, 0], **kw)
    half = lambda t: .033*math.sin(math.pi*min(max(t, .04), .97)**.85)**.9
    length = (top-.008)*(u1-u0)
    for i in range(n):
        t = (i+.5)/n; w = half(t)
        for side, nm in ((1, "r"), (-1, "l")):
            # each half is a lens turned about the shaft, so the vane is cupped, thick at the shaft and thin at the edge
            vane.append(frame(f"{nm}{i}", u0+(u1-u0)*t, [grp("cup", [ball("web", [side*w*.46, 0, 0], [w*1.15, length/n*3, .0085], "#e8e2d2")],
                                                              rotate=[0, -side*20, 0])], blend=.004))
    for i, (t, side) in enumerate(((.24, 1), (.5, 1), (.72, 1), (.38, -1), (.64, -1))):
        w = half(t)
        slits.append(frame(f"slit{i}", u0+(u1-u0)*t, [box("cut", [side*w*.86, .004, 0], [.0048, w*1.15, .07], "#8b7d68", rotate=[0, 0, -side*42])], mode="sub"))
    tags = {"is": "inkwell", "aka": ["quill", "quill and ink", "feather pen"], "setting": ["library", "office"], "mount": "surface",
            "layers": {"Metal": {"material": "brass"}, "Feather": {"material": "feather"}},
            "sockets": {"ink": {"for": "ink", "at": [0, round(.05*k, 3), 0], "size": round(.09*k, 3)}},
            "parts": {"quill": {"layers": ["Feather"], "joint": "loose"}}}
    return ("Mass: one turned brass pot (belly, shoulder, neck, rolled lip). Cut: the well, through the neck only. Added: a long S-curved quill leaning out of plane, cupped vane with slits along the barbs, bare shaft.",
            tags, [L("Metal", pot, .35, 1), L("Feather", [grp("vane", vane+slits)]+shaft, .8)])


# ---- letter ----
def letter_sealed():
    hx, hz = .15, .1
    y0, top = .003, .017
    def beyond(n, p, q, side, c):
        """Cutter: everything on one side (+1: left of p to q seen with +z down) of the line p-q in x-z."""
        dx, dz = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dz); nx, nz = -dz/l*side, dx/l*side
        return box(n, [(p[0]+q[0])/2+nx*.5, .02, (p[1]+q[1])/2+nz*.5], [2, .2, 1], c, rotate=[0, math.degrees(math.atan2(-dz, dx)), 0], mode="sub")
    def crease(n, p, q, y, w=.004):
        dx, dz = q[0]-p[0], q[1]-p[1]
        return box(n, [(p[0]+q[0])/2, y, (p[1]+q[1])/2], [math.hypot(dx, dz), .005, w], INK, rotate=[0, math.degrees(math.atan2(-dz, dx)), 0], mode="sub")
    flap = grp("flap", [box("plate", [0, top+.0015, -.04], [2*hx, .007, .12], "#ecdcb4"),
                        beyond("l", (-hx, -hz), (0, .02), 1, "#ecdcb4"), beyond("r", (0, .02), (hx, -hz), 1, "#ecdcb4")])
    body = grp("body", [box("sheet", [0, (y0+top)/2, 0], [2*hx, top-y0, 2*hz], PAGE, round=.08),
                        crease("cl", (-hx, hz), (0, -.002), top), crease("cr", (hx, hz), (0, -.002), top),
                        box("fold_edge", [0, .01, hz], [2*hx-.02, .002, .006], PAGE_D, mode="sub")])
    y = top+.0035
    cord = [grp("across", [cap("top", (.0, y, -hz-.003), (0, y, hz+.003), .0045, CORD), cap("front", (0, y, hz+.003), (0, .0045, hz+.003), .0045, CORD),
                           cap("back", (0, y, -hz-.003), (0, .0045, -hz-.003), .0045, CORD), cap("under", (0, .0045, -hz-.003), (0, .0045, hz+.003), .0045, CORD)]),
            grp("along", [cap("top", (-hx-.003, y, .02), (hx+.003, y, .02), .0045, CORD_D), cap("side", (hx+.003, y, .02), (hx+.003, .0045, .02), .0045, CORD_D, mirror="x"),
                          cap("under", (-hx-.003, .0045, .02), (hx+.003, .0045, .02), .0045, CORD_D)])]
    W1, W2 = "#8c2b2b", "#a03a36"
    wax = [grp("seal", [lathe("disc", [0, y+.002, .02], [[.037, -.008], [.04, -.002], [.036, .006], [.031, .008]], W1),
                        ball("drip", [.028, y-.001, .042], [.028, .012, .024], W1, blend=.008), ball("drip2", [-.034, y-.001, .008], [.02, .011, .02], W1, blend=.008),
                        cyl("press", [0, y+.014, .02], .027, .018, "#6f1f22", mode="sub"),
                        grp("petals", [ball("petal", [0, 0, 0], [.015, .008, .015], W2)], at=[0, y+.006, .02], repeat=rad(5, .0135)),
                        ball("heart", [0, y+.007, .02], [.012, .01, .012], W2)])]
    tags = {"is": "letter", "aka": ["envelope", "sealed message", "note"], "setting": ["library", "office"], "mount": "surface",
            "layers": {"Paper": {"material": "parchment"}, "Rope": {"material": "rope"}, "Wax": {"material": "wax"}}}
    return ("Mass: a folded parchment slab. Added: the raised pointed top flap, a cord cross round the letter, a wax seal with pressed rim and five-petal flower. Cut: lower flap creases.",
            tags, [L("Paper", [body, flap], .9), L("Rope", cord, .95), L("Wax", wax, .4)])


# ---- armillary ----
def armillary():
    Y = .37
    def hoop(n, R, t, d, c, axis="z"):
        return [cyl("o", [0, 0, 0], R+t/2, d, c, axis=axis, round=.15), cyl("i", [0, 0, 0], R-t/2, d+.1, c, axis=axis, mode="sub")]
    foot = [lathe("foot", [0, .095, 0], [[.115, -.095], [.118, -.075], [.085, -.062], [.036, -.04], [.022, -.01], [.038, .012], [.018, .034], [.016, .07], [.03, .095]], BR),
            torus("foot_bead", [0, .022, 0], .11, .008, BR_D), torus("collar", [0, .15, 0], .02, .008, BR_L),
            grp("meridian", hoop("m", .185, .022, .016, BR)+[grp("marks", [box("m", [0, 0, .008], [.004, .012, .007], BR_D, mirror="z")], repeat=rad(36, .185, "z"), mode="sub")], at=[0, Y, 0]),
            grp("horizon", hoop("h", .197, .024, .014, BR_L, "y")+[grp("marks", [box("m", [0, .007, 0], [.005, .006, .005], BR_D)], repeat=rad(24, .197, "y"), mode="sub")], at=[0, Y, 0])]
    T = 30; u = (math.sin(math.radians(T)), math.cos(math.radians(T)))
    meridians = grp("colures", [grp("a", hoop("a", .16, .012, .012, BR_L)), grp("b", hoop("b", .16, .012, .012, BR_L, "x"))], rotate=[0, 40, 0])
    cage = [grp("cage", [meridians, grp("equator", hoop("e", .16, .012, .016, BR, "y")), grp("ecliptic", hoop("c", .156, .012, .022, BR_D, "y"), rotate=[23, 0, 0]),
                         cyl("axle", [0, 0, 0], .007, .408, BR_D), ball("globe", [0, 0, 0], .095, BR_L), torus("band", [0, 0, 0], .047, .004, BR_D),
                         ball("knob_n", [0, .208, 0], .028, BR), ball("knob_s", [0, -.208, 0], .028, BR)], at=[0, Y, 0], rotate=[0, 0, -T])]
    tags = {"is": "armillary_sphere", "aka": ["armillary", "astrolabe", "celestial globe", "orrery"], "setting": ["library", "laboratory"], "mount": "surface",
            "layers": {"Metal": {"material": "brass"}, "Metal_cage": {"material": "brass"}},
            "parts": {"cage": {"layers": ["Metal_cage"], "joint": "spin", "pivot": [0, Y, 0], "axis": [round(u[0], 4), round(u[1], 4), 0]}}}
    return ("Mass: a turned brass foot carrying a graduated meridian ring and a level horizon ring. Added: a spinning cage of two pole rings, equator and tilted ecliptic on a 30 degree axle with a small globe.",
            tags, [L("Metal", foot, .35, 1), L("Metal_cage", cage, .35, 1)])


# ---- keys ----
def key_ring():
    Y, R, zc = .039, .075, -.1
    def ring_(n, at, Ro, c, t=.011):
        return grp(n, [cyl("o", [0, 0, 0], Ro, t, c, round=.5), cyl("i", [0, 0, 0], Ro-.011, .05, c, mode="sub")], at=at)
    def shaft(ln, c, z0=.024):
        return [cap("shaft", (0, 0, z0), (0, 0, ln), .0078, c), cyl("collar", [0, 0, .037], .013, .009, c, axis="z", round=.3),
                cyl("collar2", [0, 0, .051], .011, .006, c, axis="z", round=.3)]
    def bit(z, w, l, cuts, c):
        return grp("bit", [box("plate", [w/2, 0, z], [w, .009, l], c, round=.1)]+[box(f"cut{i}", [x, 0, zz], [sx, .05, sz], c, mode="sub") for i, (x, zz, sx, sz) in enumerate(cuts)])
    def key(n, fan, roll, bow, ln, b, c, shift, z0=.024):
        a = math.radians(fan)
        return grp(n, [grp("key", bow+shaft(ln, c, z0)+[b], rotate=[0, 0, roll])], at=[(R+shift)*math.sin(a), Y, zc+(R+shift)*math.cos(a)], rotate=[0, fan, 0])   # shift: bow inner rim rests on the ring
    C1, C2 = IRON_L, "#8a8378"
    keys = [
        key("round", -60, -48, [ring_("bow", [0, 0, 0], .029, C1)], .138, bit(.123, .034, .034, [(.034, .123, .016, .009)], C1), C1, .013),
        key("trefoil", -21, -48, [ring_("l", [-.017, 0, -.002], .022, C2), ring_("r", [.017, 0, -.002], .022, C2), ring_("t", [0, 0, -.024], .022, C2)], .158,
            bit(.141, .033, .042, [(.022, .133, .03, .007), (.022, .15, .03, .007)], C2), C2, .029, .008),
        key("square", 19, -48, [grp("bow", [box("o", [0, 0, 0], [.044, .011, .044], C1, rotate=[0, 45, 0], round=.2), box("i", [0, 0, 0], [.024, .05, .024], C1, rotate=[0, 45, 0], mode="sub")]),
                                ball("tip", [0, 0, -.033], .014, C1)], .135, bit(.118, .036, .038, [(.036, .118, .02, .016), (.008, .099, .007, .016)], C1), C1, .012),
        key("oval", 59, -48, [grp("bow", [S("cylinder", "o", [0, 0, 0], [.076, .011, .05], C2, round=.4), S("cylinder", "i", [0, 0, 0], [.052, .05, .028], C2, mode="sub"),
                                          box("bar", [0, 0, -.018], [.008, .01, .018], C2)])], .118, bit(.102, .03, .036, [(.03, .102, .03, .012)], C2), C2, .009)]
    iron = [torus("ring", [0, Y, zc], R, .0075, "#5c6167")]+keys
    tags = {"is": "keys", "aka": ["key ring", "key", "jailer's keys"], "setting": ["dungeon", "castle"], "mount": "held",
            "layers": {"Metal": {"material": "iron"}}}
    return ("Mass: one iron ring. Added: four chunky keys threaded on it and fanned, each with its own bow (round, trefoil, square, oval) and bit, collars on the shafts.",
            tags, [L("Metal", iron, .45, 1)])


DIRS = {"book_closed": "writing", "book_open": "writing", "scrolls_tied": "writing", "map_scroll": "writing", "quill_inkwell": "writing", "letter_sealed": "writing",
        "armillary": "decor", "key_ring": "treasure"}
ROUND2 = ("book_closed", "map_scroll", "quill_inkwell")
if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        about, tags, layers = globals()[i]()
        p = ROOT/"fantasy/props"/DIRS[i]/i/f"candidates/c0{2 if i in ROUND2 else 1}.json"
        p.write_text(json.dumps({"about": about, "tags": {"schema": 1, **tags}, "layers": layers}, indent=1))
        print(i, p.relative_to(ROOT).as_posix())
