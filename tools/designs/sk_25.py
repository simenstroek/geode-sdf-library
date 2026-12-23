"""Batch 25, scifi_kitbash structure. Usage: python tools/designs/sk_25.py [type ...]  (writes the next candidate of each)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, grp, lin, lathe, L
# one piece of material = one `cast` group (fillets on the adds, rounded edges on the cuts); only fittings meet hard
from scifi_kit import *
from sk_16 import clean

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/structure"
TURN = {"x": [0, 90, 0], "y": [-90, 0, 0], "z": [0, 0, 0]}   # turns a +z bolt to face that axis


def bolts(n, at, face="y", r=.018, **k):
    """Kit bolt on a face looking along +x / +y / +z. mirror / repeat go on the outer group."""
    return grp(n, [grp("turn", [bolt("b", [0, 0, 0], r)], rotate=TURN[face])], at=at, **k)


def poly(n, pts, w, c, u=0, plane="zy", soft=.003, **k):
    """Convex prism: pts counter-clockwise in (z, y) (width along x) or (x, y) (width along z), centred on `u` across.
    The bounding box, then one half-plane per slanted edge."""
    A, B = [p[0] for p in pts], [p[1] for p in pts]
    mid, size = ((min(A)+max(A))/2, (min(B)+max(B))/2), (max(A)-min(A), max(B)-min(B))
    v = lambda a, b, d: [d, b, a] if plane == "zy" else [a, b, d]
    kids = [box("body", v(*mid, u), v(*size, w), c)]
    S_ = 4.0
    for i, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])):
        da, db = q[0]-p[0], q[1]-p[1]
        if abs(da) < 1e-6 or abs(db) < 1e-6: continue
        h = math.hypot(da, db); ang = math.degrees(math.atan2(db, da))
        cen = ((p[0]+q[0])/2 - db/h*S_/2, (p[1]+q[1])/2 + da/h*S_/2)
        rot = [-ang, 0, 0] if plane == "zy" else [0, 0, ang]
        kids.append(box(f"edge{i}", v(*cen, u), v(S_, S_, w+.2), c, rotate=rot, mode="intersect", blend=soft))
    return grp(n, kids, **k)


def rounded(n, tri, r, w, c, **k):
    """Triangle (counter-clockwise, z y) with corners rounded by r: a hexagon and three cylinders across x."""
    lines = []
    for p, q in zip(tri, tri[1:] + tri[:1]):
        d = (q[0]-p[0], q[1]-p[1]); h = math.hypot(*d); n_ = (-d[1]/h, d[0]/h)
        lines.append((n_, n_[0]*p[0] + n_[1]*p[1]))
    def meet(i, j, a, b):
        (n1, c1), (n2, c2) = lines[i], lines[j]; c1 += a; c2 += b; det = n1[0]*n2[1]-n1[1]*n2[0]
        return ((c1*n2[1]-c2*n1[1])/det, (n1[0]*c2-n2[0]*c1)/det)
    centres = [meet((i-1) % 3, i, r, r) for i in range(3)]
    hexa = []
    for i, ctr in enumerate(centres):
        for j in ((i-1) % 3, i):
            nx, ny = lines[j][0]
            hexa.append((ctr[0]-nx*r, ctr[1]-ny*r))
    return grp(n, [poly("hex", hexa, w, c), *[cyl(f"corner{i}", [0, p[1], p[0]], r, w, c, axis="x") for i, p in enumerate(centres)]], **k)


def rrect_y(n, w, d, r, y0, y1, c, **k):
    """Slab lying flat with rounded corners in plan."""
    y, h = (y0+y1)/2, y1-y0
    return grp(n, [box("wide", [0, y, 0], [w, h, d-2*r], c), box("long", [0, y, 0], [w-2*r, h, d], c),
                   cyl("corner", [w/2-r, y, d/2-r], r, h, c, mirror="xz")], **k)


def cast(n, b, adds, cuts=(), hard=(), cb=.003, **k):
    """One piece of material: fillet b where `adds` meet (cast or welded inner corners); `hard` (bosses, lips, machined
    steps) and `cuts` (holes, pockets) keep crisp edges."""
    for a in adds[1:]: a["blend"] = b
    for h in hard: h["blend"] = .003
    for c in cuts: c.update(mode="sub", blend=cb)
    return grp(n, [*adds, *hard, *cuts], **k)


def pocket_x(n, x, y, z, h, d, r, w, c=HULL_D, **k):
    """Cutter with rounded corners in side view (z y), w deep across x."""
    return grp(n, [box("tall", [0, 0, 0], [w, h, d-2*r], c), box("wide", [0, 0, 0], [w, h-2*r, d], c),
                   cyl("corner", [0, h/2-r, d/2-r], r, w, c, axis="x", mirror="yz")], at=[x, y, z], **k)


def rod(n, a, b, r, c=HULL):
    """Round-ended bead from a to b."""
    return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "round": 1, "color": c, "blend": 0}


def beam_pedestal():
    body = cast("casting", .018, [
        box("base", [0, .032, 0], [.74, .064, .34], HULL, round=.2),
        box("web", [0, .41, 0], [.36, .70, .05], HULL),
        box("flange", [.195, .41, 0], [.05, .70, .26], HULL, round=.2, mirror="x"),
        box("stiff", [.155, .41, .06], [.035, .70, .08], HULL, round=.2, mirror="xz"),
        poly("low", [(.20, .05), (.34, .05), (.34, .10), (.20, .31)], .055, HULL, plane="xy", mirror="x"),
        poly("high", [(.20, .51), (.32, .72), (.32, .77), (.20, .77)], .055, HULL, plane="xy", mirror="x"),
        box("top", [0, .775, 0], [.70, .055, .30], HULL, round=.2)],
        [cyl("hole", [.075, .41, 0], .034, .3, HULL_D, axis="z", mirror="x"),
         cyl("hole_up", [0, .60, 0], .036, .3, HULL_D, axis="z"), cyl("hole_down", [0, .22, 0], .036, .3, HULL_D, axis="z"),
         pocket_x("flange_pocket", .22, .41, 0, .18, .14, .04, .05, mirror="x")], hard=[cyl("lip", [.075, .41, 0], .058, .08, HULL, axis="z", mirror="x", round=.15), cyl("lip_ends", [0, .60, 0], .06, .08, HULL, axis="z", round=.15), cyl("lip_low", [0, .22, 0], .06, .08, HULL, axis="z", round=.15), cyl("boss", [.32, .06, .12], .04, .025, HULL, mirror="xz", round=.15)])
    bl = [grp("feet", [bolts("foot", [.32, .07, .12], "y", .019)], mirror="xz"), grp("caps", [bolts("cap", [.27, .80, .09], "y", .017)], mirror="xz")]
    bl += [grp("gland", [grp("hex", [S("polygon", "nut", [0, 0, 0], [.064, .025, .064], STEEL, points=6, axis="x", round=.1)], at=[.205, .41, 0]),
                        cyl("cap", [.228, .41, 0], .021, .035, STEEL, axis="x", round=.3),
                        cyl("cable_hole", [.245, .41, 0], .01, .03, DARK, axis="x", mode="sub")], mirror="x")]
    return ("I-section pedestal, stands on y=0 and carries a deck or beam on its top plate. One casting: top plate, two I flanges and front/back stiffeners, "
            "flared gussets, base plate with bolt bosses, filleted throughout; rounded end recesses with a cable gland each, and four lipped lightening holes in the web. Eight bolts.",
            [L("Hull", [body], .45, .7), L("Metal", bl, .35, 1)])


def bracket_braced():
    cheeks = []
    for tag, pts in (("top", [(-.25, .68), (-.18, .69), (-.12, .715), (-.12, .765), (-.18, .795), (-.25, .80)]),
                     ("low", [(.06, .05), (.20, .05), (.17, .14), (.15, .165), (.11, .165), (.08, .14)])):
        cheeks.append(grp("cheeks_" + tag, [poly("cheek", pts, .025, HULL, u=.04, mirror="x")], at=[.22, 0, 0], mirror="x"))
    body = cast("weldment", .016, [
        box("plate", [0, .45, -.27], [.50, .82, .08], HULL, round=.2),
        box("ear", [.24, .82, -.27], [.18, .18, .085], HULL, round=.15, mirror="x"),
        box("rail", [.235, .036, -.06], [.11, .072, .48], HULL, round=.25, mirror="x"),
        box("front", [0, .034, .12], [.46, .062, .10], HULL, round=.25), box("back", [0, .036, -.25], [.46, .068, .12], HULL, round=.25),
        *cheeks,
        poly("heel", [(-.24, .05), (-.07, .05), (-.24, .25)], .045, HULL, u=.22, mirror="x")],
        [box("window", [0, .44, -.27], [.25, .40, .3], HULL_D, round=.45),
         box("notch", [0, .89, -.27], [.18, .15, .3], HULL_D, round=.45),
         cyl("eye", [.24, .82, -.25], .03, .3, HULL_D, axis="z", mirror="x")],
        hard=[cyl("eye_boss", [.24, .82, -.225], .062, .045, HULL, axis="z", round=.15, mirror="x"), box("lip", [0, .44, -.235], [.31, .48, .035], HULL, round=.15),
              box("toe", [.25, .032, .18], [.17, .064, .11], HULL, round=.15, mirror="x")])
    # pinned strut: forged bar and two eyes in one piece, channel on its own centre line
    A, B = (.13, .125), (-.165, .74)
    mid = [0, (A[1]+B[1])/2, (A[0]+B[0])/2]; ang = math.degrees(math.atan2(B[1]-A[1], A[0]-B[0])); ln = math.hypot(B[0]-A[0], B[1]-A[1])
    strut = cast("strut", .014, [box("bar", mid, [.045, .055, ln], HULL, rotate=[ang, 0, 0], round=.2),
                                 cyl("eye_low", [0, A[1], A[0]], .044, .055, HULL, axis="x", round=.15),
                                 cyl("eye_top", [0, B[1], B[0]], .044, .055, HULL, axis="x", round=.15)],
                 [grp("channels", [box("channel", mid, [.016, .022, ln-.18], HULL_D, rotate=[ang, 0, 0])], at=[.0225, 0, 0]),
                  grp("channels_in", [box("channel", mid, [.016, .022, ln-.18], HULL_D, rotate=[ang, 0, 0])], at=[-.0225, 0, 0])])
    struts = grp("struts", [strut], at=[.22, 0, 0])
    struts = grp("pair", [struts], mirror="x")
    pins = [grp("pins", [cyl("low", [.22, A[1], A[0]], .022, .13, STEEL, axis="x", round=.2), cyl("top", [.22, B[1], B[0]], .022, .13, STEEL, axis="x", round=.2)], mirror="x")]
    bl = [grp("feet", [bolts("f", [.27, .064, .19], "y", .022)], mirror="x"), grp("heel", [bolts("h", [.235, .072, -.285], "y", .02)], mirror="x"),
          grp("face", [bolts("t", [.12, .74, -.23], "z"), bolts("m", [.12, .15, -.23], "z")], mirror="x")]
    return ("Braced stand, stands on y=0, holds a unit on its upright plate (two eyes at the top corners). Welded frame: plate with a lipped rounded window, "
            "ladder base, clevis cheeks, heel gussets. Two forged struts (channelled, eyed both ends) pinned between the cheeks. Bolted feet and face.",
            [L("Hull", [body, struts], .45, .7), L("Metal", pins + bl, .35, 1)])


def bracket_gusset():
    hole = rounded("hole", [(.11, -.07), (.29, .16), (.11, .16)], .032, .3, HULL_D)
    body = cast("casting", .018, [
        box("wall", [0, -.02, .025], [.24, .68, .05], HULL, round=.15),
        poly("web", [(.03, -.31), (.09, -.31), (.55, .24), (.55, .29), (.03, .29)], .06, HULL),
        poly("strut", [(.035, -.335), (.09, -.335), (.57, .235), (.535, .265), (.035, -.30)], .12, HULL),
        box("shelf", [0, .30, .29], [.18, .05, .58], HULL, round=.15),
        grp("rib", [rod("bead", [.03, -.145, .125], [.03, .16, .375], .022)], mirror="x"),
        grp("roll", [rod("edge", [.055, -.325, .065], [.055, .235, .55], .024)], mirror="x")],
        [hole, cyl("ha", [0, -.21, .085], .022, .4, HULL_D, axis="x"), cyl("hb", [0, .22, .10], .022, .4, HULL_D, axis="x"),
         cyl("hc", [0, .22, .43], .022, .4, HULL_D, axis="x")], hard=[rounded("rim", [(.085, -.135), (.345, .185), (.085, .185)], .05, .09, HULL), box("lip", [0, .325, .565], [.18, .055, .035], HULL, round=.15), cyl("a", [0, -.21, .085], .042, .09, HULL, axis="x", round=.15), cyl("b", [0, .22, .10], .042, .09, HULL, axis="x", round=.15), cyl("c", [0, .22, .43], .042, .09, HULL, axis="x", round=.15)])
    bl = [grp("wall", [bolts("a", [.08, .24, .05], "z", .022), bolts("b", [.08, -.29, .05], "z", .022), bolts("c", [.08, -.02, .05], "z", .022)], mirror="x"),
          grp("top", [bolts("a", [.048, .325, .14], "y"), bolts("b", [.048, .325, .46], "y")], mirror="x")]
    return ("Gusset bracket, mounts on a wall or hull (back z=0), carries a load on its shelf. One casting: wall flange, shelf with end lip, triangular web with "
            "a rimmed rounded-triangle lightening hole and three through bosses, wider diagonal flange with rolled edges as the compression strut, a pressed rib on each face following it. Ten bolts.",
            [L("Hull", [body], .45, .7), L("Metal", bl, .35, 1)])


def bracket_shelf():
    mid = [0, -.01, .3525]; ang = -50.1; ln = .835
    body = cast("weldment", .018, [
        box("post", [0, -.02, .05], [.13, .80, .10], HULL, round=.3),
        poly("foot", [(-.10, -.42), (.10, -.42), (.10, -.37), (.064, -.30), (-.064, -.30), (-.10, -.37)], .05, HULL, u=.025, plane="xy"),
        box("head", [0, .355, .025], [.20, .12, .05], HULL, round=.3),
        box("arm", [0, .355, .39], [.13, .11, .78], HULL, round=.3),
        box("brace", mid, [.09, .08, ln], HULL, rotate=[ang, 0, 0], round=.2),
        poly("low", [(.07, -.40), (.11, -.40), (.31, -.17), (.07, -.06)], .03, HULL),
        poly("high", [(.49, .22), (.63, .22), (.76, .32), (.42, .32)], .035, HULL),
        poly("corner", [(.07, .10), (.33, .32), (.07, .32)], .035, HULL)],
        [cyl("lighten", [0, .258, .15], .03, .3, HULL_D, axis="x"),
         grp("flute", [box("channel", mid, [.06, .044, ln-.24], HULL_D, rotate=[ang, 0, 0], round=.3)], at=[.045, 0, 0]),
         grp("flute_in", [box("channel", mid, [.06, .044, ln-.24], HULL_D, rotate=[ang, 0, 0], round=.3)], at=[-.045, 0, 0]),
         pocket_x("arm_pocket", .068, .355, .35, .05, .22, .02, .03, mirror="x"),
         pocket_x("post_pocket", .068, -.03, .05, .22, .045, .02, .03, mirror="x")],
        hard=[box("cap", [0, .355, .775], [.15, .13, .04], HULL, round=.15), box("pad", [0, .41, .60], [.16, .03, .22], HULL, round=.15)])
    bl = [grp("top", [bolts("a", [.035, .41, .10], "y", .018), bolts("b", [.04, .425, .54], "y", .018), bolts("c", [.04, .425, .66], "y", .018)], mirror="x"),
          grp("wall", [bolts("a", [.07, -.385, .05], "z", .018), bolts("b", [.07, .355, .05], "z", .018)], mirror="x")]
    return ("Braced bracket, mounts on a wall or hull (back z=0), shelf arm reaching out along +z. One welded piece: upright with a flared foot plate, arm, load pad "
            "and an I-section diagonal brace with filleted roots, webs in all three corners (the big one with a lightening hole). Bolted to the wall and to the load.",
            [L("Hull", [body], .45, .7), L("Metal", bl, .35, 1)])


def mount_vibration():
    base = cast("base", .003, [rrect_y("plate", .50, .50, .07, 0, .05, HULL), cyl("seat", [0, .06, 0], .17, .035, HULL, round=.15),
                               cyl("boss", [.175, .05, .175], .048, .025, HULL, mirror="xz", round=.15)])
    top = cast("top", .003, [rrect_y("plate", .40, .40, .06, .28, .335, HULL), cyl("socket", [0, .34, 0], .085, .025, HULL, round=.15)],
               [cyl("bore", [0, .34, 0], .042, .2, HULL_D), cyl("holes", [.135, .31, .135], .026, .2, HULL_D, mirror="xz")])
    prof = [[.12, -.09], [.16, -.072], [.163, -.055], [.12, -.032], [.16, -.012], [.163, .005], [.12, .028], [.16, .048], [.163, .065], [.12, .09]]
    bl = [grp("feet", [bolts("f", [.175, .062, .175], "y", .026)], mirror="xz"), grp("ring", [bolts("c", [.063, .352, 0], "y", .011)], mirror="x"),
          cyl("low", [0, .085, 0], .155, .03, STEEL, round=.15), cyl("high", [0, .268, 0], .145, .028, STEEL, round=.15)]
    return ("Vibration mount, stands on y=0 under an engine or instrument bay. Cast foot plate with seat and four bolt bosses, three-fold rubber bellows held "
            "by two steel clamp collars, smaller cast top plate with four through holes and a centre socket for the carried unit.",
            [L("Hull", [base, top], .45, .7), L("Rubber", [lathe("bellows", [0, .175, 0], prof, RUBBER)], .9, 0), L("Metal", bl, .35, 1)])


def pylon():
    body = cast("casting", .022, [
        box("sole", [0, .025, 0], [.34, .05, 1.70], HULL, round=.3),
        poly("body", [(-.82, .03), (.82, .03), (.82, .08), (.70, .15), (-.74, .15), (-.82, .11)], .27, HULL),
        # aerofoil section: round nose, full forebody, thinner aft, fine trailing edge
        poly("main", [(-.25, .10), (.19, .10), (.49, .72), (.12, .72)], .15, HULL),
        rod("nose", [0, .09, .19], [0, .73, .50], .078),
        poly("aft", [(-.50, .10), (-.18, .10), (.17, .72), (-.01, .72)], .085, HULL),
        rod("tail", [0, .09, -.53], [0, .73, .0], .022),
        box("saddle", [0, .725, .24], [.48, .075, .60], HULL, round=.4),
        poly("neck", [(.03, .53), (.075, .53), (.23, .70), (.03, .72)], .48, HULL, u=.24, plane="xy", mirror="x"),
        poly("rail", [(-.30, .74), (-.22, .69), (.74, .69), (.84, .77), (.84, .82), (.78, .86), (-.24, .86), (-.30, .81)], .14, HULL, u=.27, mirror="x")],
        [box("window", [0, .725, .24], [.18, .3, .26], HULL_D, round=.45),
         pocket_x("rail_pocket", .345, .775, .25, .05, .46, .022, .035, mirror="x"),
         box("slot", [.27, .86, .60], [.07, .05, .10], HULL_D, round=.3, mirror="x"), box("slot_b", [.27, .86, -.08], [.07, .05, .10], HULL_D, round=.3, mirror="x"),
         pocket_x("foot_pocket", .14, .095, 0, .05, .40, .022, .04, mirror="x")], cb=.006)
    wide = {"main": .035, "nose": .045, "aft": .045, "tail": .035, "neck": .05}
    for c in body["children"]:
        if c["name"] in wide: c["blend"] = wide[c["name"]]
    body["children"].append(grp("cover_line", [box("cover", [0, .36, .06], [.4, .15, .19], DARK, round=.4),
                                               box("step", [0, .46, .13], [.4, .10, .13], DARK, round=.4)], mode="seam", blend=.008))
    bl = [grp("sole", [bolts("s", [.155, .05, 0], "y", .018, repeat=lin(nz=2, sz=1.30))], mirror="x"),
          grp("mid", [bolts("m", [.155, .05, .26], "y", .018), bolts("n", [.155, .05, -.26], "y", .018)], mirror="x"),
          grp("rail_b", [bolts("a", [.27, .86, .25], "y"), bolts("b", [.27, .86, .42], "y")], mirror="x"),
          grp("cover_screws", [bolts("a", [.074, .32, .0], "x", .014), bolts("b", [.074, .47, .15], "x", .014)], mirror="x"),
          grp("lugs", [box("lug", [.27, .852, .60], [.04, .03, .065], STEEL, round=.4), box("lug_b", [.27, .852, -.08], [.04, .03, .065], STEEL, round=.4)], mirror="x")]
    return ("Raked wing pylon, stands on y=0 (long bolted foot on the wing or hull, nose +z), twin rail head carries stores or a pod on two sway lugs per rail. "
            "One casting: a swept aerofoil blade (round leading edge, fine trailing edge) faired into the foot and through the saddle into both rails; "
            "a screwed access cover on each face of the blade.",
            [L("Hull", [body], .45, .7), L("Metal", bl, .35, 1)])


if __name__ == "__main__":
    types = {f.__name__: f for f in (beam_pedestal, bracket_braced, bracket_gusset, bracket_shelf, mount_vibration, pylon)}
    for t in sys.argv[1:] or types:
        d = DIR / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump(clean({"about": about, "layers": layers}), open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
