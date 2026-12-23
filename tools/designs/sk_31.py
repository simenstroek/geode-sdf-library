"""Batch SK31: faceted armour plates and half shells (scifi_kitbash/parts/panels). Facets first; panel work comes from the facets.
python tools/designs/sk_31.py [type ...]   writes the next free candidates/cNN.json."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import box, cyl, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, FRAME, DARK, STEEL, bolt
from panel_lines import follow, inset
from sk_01 import cut
from sk_p01 import prism

BACK = (0, 0, -.6)


def normals(q):
    for i, a in enumerate(q):
        b = q[(i+1) % len(q)]; l = math.hypot(b[0]-a[0], b[1]-a[1])
        yield i, a, b, ((b[1]-a[1])/l, (a[0]-b[0])/l)


def boss(n, q, d, z0, z1, c=HULL, blend=.008, g=0, sym="", **k):
    """Faceted boss: outline q (CCW), walls up to z0, then one facet per edge up to the top face (q moved in by d). g grows it all round. sym ("x", "xy"): symmetric outline, built once and mirrored."""
    d = d if hasattr(d, "__len__") else [d]*len(q); h = z1-z0
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    kids = [box("core", [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (z1+g)/2], [max(xs)-min(xs)+.1, max(ys)-min(ys)+.1, z1+g], c)]
    for i, a, b, m in normals(q):
        if ("x" in sym and a[0]+b[0] < -1e-6) or ("y" in sym and a[1]+b[1] < -1e-6): continue
        kids.append(cut(f"wall{i}", [a[0]+m[0]*g, a[1]+m[1]*g, 0], [m[0], m[1], 0], c))
        if d[i] > 0:
            v = (m[0]*h, m[1]*h, d[i]); l = math.sqrt(sum(x*x for x in v))
            kids.append(dict(cut(f"facet{i}", [a[0]+v[0]/l*g, a[1]+v[1]/l*g, z0+v[2]/l*g], list(v), c), blend=blend))
    if sym: k["mirror"] = sym
    return grp(n, kids, **k)


def facets(q, d, z0, z1):
    """The faces of a boss as 3D points: (list of side facets, top face)."""
    t = inset(q, d if hasattr(d, "__len__") else [d]*len(q)); N = len(q)
    side = [[(*q[i], z0), (*q[(i+1) % N], z0), (*t[(i+1) % N], z1), (*t[i], z1)] for i in range(N)]
    return side, [(*p, z1) for p in t]


def fol(n, pts, margin, c=DARK, t=.05, **k): return follow(n, pts, margin, c=c, t=t, inside=BACK, **k)
def seam(n, kids, d=.008): return grp(n, kids, mode="seam", blend=d)
def span(n, x0, x1, y0, y1, z0, z1, c=DARK, **k): return box(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, **k)
def xy(n, q, z0, z1, c=DARK, r=.012, **k): return prism(n, q, z1-z0, c, r, at=[0, 0, (z0+z1)/2], **k)
def bolts(n, pts, z, r=.015): return [bolt(f"{n}{i}", [x, y, z], r) for i, (x, y) in enumerate(pts)]


# ---------------------------------------------------------------- armour
def armour_bipyramid():
    q = [(.07, -.49), (.3, -.11), (.3, .11), (.07, .49), (-.07, .49), (-.3, .11), (-.3, -.11), (-.07, -.49)]
    d = [.15, .17, .15, .22, .15, .17, .15, .22]; z0, z1 = .045, .17
    side, topf = facets(q, d, z0, z1)
    hull = [boss("boss", q, d, z0, z1, sym="xy"),
            # raised plates on the two upper diagonal facets
            fol("plate_r", side[2], .028, HULL_L, .026, corner=.012), fol("plate_l", side[4], .028, HULL_L, .026, corner=.012),
            # crown outline parallel to the top face, and one belt square over both side facets
            seam("lines", [fol("crown", topf, .03, corner=.02),
                           span("belt", -.5, .5, -.04, .04, -.1, .4, blend=.015),
                           fol("low_r", side[0], .032, corner=.012), fol("low_l", side[6], .032, corner=.012)])]
    metal = bolts("top", [(0, .17), (0, -.17)], z1, .014) + [cyl(f"side{i}", [s*.262, y, .075], .013, .02, STEEL, axis="z", round=.3) for i, (s, y) in enumerate((s, y) for s in (-1, 1) for y in (-.085, .085))]
    return ("Faceted armour boss, 0.6 x 1.0 x 0.17 m: a long diamond of eight folded facets on a short rim. Raised plates on the upper diagonal facets, "
            "outlines on the lower ones, a crown line parallel to the top face and a belt joint square over both flanks. Back flat on z = 0.",
            [L("Hull", hull, .55, .5), L("Metal", metal, .35, .9)])


def armour_lapped_column():
    P = 1/3
    mid = [(-.19, -.205), (.19, -.205), (.27, -.125), (.27, .16), (-.27, .16), (-.27, -.125)]
    ear = [(.25, -.205), (.4, -.205), (.45, -.155), (.45, .11), (.4, .16), (.25, .16)]
    ang = math.degrees(math.atan2(.05, .395))                      # face falls back towards the top, so each plate laps the one below
    ny, nz = math.sin(math.radians(ang)), math.cos(math.radians(ang))
    def face(q, z): return [(x, y, z - y*ny/nz) for x, y in q]
    def tilted(n, q, z, c):
        xs, ys = [p[0] for p in q], [p[1] for p in q]
        return grp(n, [xy("body", q, 0, z+.06, c, .008), cut("lap", [0, 0, z], [0, ny, nz], c)])
    plate = grp("plate", [
        tilted("centre", mid, .12, HULL), grp("ears", [tilted("ear", ear, .09, HULL)], mirror="x"),
        grp("pocket", [xy("outline", inset(mid, [.055]*6), .02, .4, HULL, .012), cut("floor", [0, 0, .1], [0, -ny, -nz], HULL)], mode="sub", blend=.004),
        grp("bolts", [bolt("b", [sx, -.12, .09+.12*ny/nz-.002], .016) for sx in (.385,)], mirror="x")])
    col = grp("column", [grp("stack", [plate], at=[0, -.5+.205+P, 0], repeat=lin(ny=3, sy=P)),
                         span("tile_top", -.6, .6, .5, .8, -.1, .4, HULL, mode="sub")])
    back = [span("backer", -.36, .36, -.5, .5, 0, .06, FRAME, round=.05)]
    return ("Lapped plate column, 0.9 x 1.00 m, tiles upward at a 1.00 m pitch: three plates with chamfered tongues, each lapping the one below, clipped side ears, "
            "a sunk panel following each chamfered outline. Back flat on z = 0.",
            [L("Hull", [col], .55, .5), L("Frame", back, .5, .5)])


def armour_octagon_framed():
    a, b = .34, .141
    octo = [(b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b), (-b, -a)]
    side, topf = facets(octo, .05, .085, .14)
    corner = [(.37, .19), (.45, .19), (.45, .32), (.32, .45), (.19, .45), (.19, .37)]
    hull = [boss("centre", octo, .05, .085, .14, sym="xy"),
            grp("corners", [boss("block", corner, [.025, .025, .025, 0, 0, 0], .1, .14),
                            box("slot", [.34, .34, .14], [.045, .15, .05], FRAME, mode="sub", rotate=[0, 0, 45], round=.3)], mirror="xy"),
            # cover outline parallel to the octagon, one joint square over the top and bottom bevels
            seam("lines", [fol("cover", topf, .04, corner=.025),
                           span("run", -.055, .055, -.6, -.2, .07, .3, blend=.02),
                           span("run_t", -.055, .055, .2, .6, .07, .3, blend=.02)])]
    n_inlay = grp("inlay", [span("cheek", -.15, .15, .355, .43, .03, .095, HULL_L, round=.12),
                            span("slot", -.115, .115, .375, .41, .065, .2, DARK, mode="sub")])
    frame = [boss("base", [(.2, -.45), (.45, -.2), (.45, .2), (.2, .45), (-.2, .45), (-.45, .2), (-.45, -.2), (-.2, -.45)], 0, .06, .06, FRAME, sym="xy"),
             grp("sides", [grp("one", [n_inlay], repeat=rad(4, 0, "z"))])]
    metal = [grp("rods", [grp("one", [cyl("rod", [0, .392, .07], .012, .25, STEEL, axis="x", round=.2)], repeat=rad(4, 0, "z"))]),
             grp("corner_bolts", [bolt("a", [.405, .25, .14]), bolt("b", [.25, .405, .14])], mirror="xy"),
             grp("cover_bolts", [cyl("c", [.212, .09, .14], .012, .02, STEEL, axis="z", round=.3), cyl("d", [.09, .212, .14], .012, .02, STEEL, axis="z", round=.3)], mirror="xy")]
    return ("Framed octagon plate, 0.9 m square: a bevelled octagon held by four chamfered corner blocks with sunk slots parallel to their edges, "
            "and a rod inlay on each of the four sides. Cover line parallel to the octagon and a joint running over the top and bottom bevels.",
            [L("Hull", hull, .55, .5), L("Frame", frame, .5, .5), L("Metal", metal, .35, .9)])


def armour_triangle():
    R = .55
    def tri(r): return [(r*math.cos(math.radians(a)), r*math.sin(math.radians(a))) for a in (-30, 90, 210)]
    v = tri(R)
    q = []
    for i in range(3):
        p, a, b = v[i], v[i-1], v[(i+1) % 3]
        for o in (a, b):
            l = math.dist(p, o); q.append((p[0]+(o[0]-p[0])*.1/l, p[1]+(o[1]-p[1])*.1/l))
    d = [.075, .11]*3; z0, z1 = .045, .13                      # edges: even = corner tips, odd = long sides
    side, _ = facets(q, d, z0, z1)
    # corner cap: a wedge from the gap's corner whose two faces are square to the two bars
    cap = xy("cap", [(0, .28), (.52, .58), (-.52, .58)], -.1, .3, DARK, .002)
    hull = [boss("boss", q, d, z0, z1),
            xy("gap", tri(.28), .098, .3, DARK, .006, mode="sub"),
            xy("plate", tri(.232), .08, z1+.012, HULL_L, .006),
            grp("inlays", [fol(f"slot{i}", side[i], [.038, .15, .032, .15], FRAME, .04, corner=.008) for i in (1, 3, 5)], mode="sub"),
            seam("lines", [grp("caps", [grp("one", [cap], repeat=rad(3, 0, "z"))])])]
    u = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (90, 210, 330)]
    metal = [cyl(f"bolt{i}", [x*.14, y*.14, z1+.016], .016, .016, STEEL, axis="z", round=.3) for i, (x, y) in enumerate(u)]
    return ("Triangle armour plate, 0.87 m: three bevelled edge bars, each with a sunk inlay, meet in three plain chamfered corner caps jointed square to "
            "the bars; a raised centre plate with an even gap all round. Back flat on z = 0.",
            [L("Hull", hull, .55, .5), L("Metal", metal, .35, .9)])


def armour_spine():
    R, cz, T = 1.0, -.89, 35                                  # skin radius and centre; rib slope below level
    def skin(n, g, c=HULL, **k): return cyl(n, [0, 0, cz], R+g, 1.0, c, **k)
    def zs(x, g=0): return cz + math.sqrt((R+g)**2 - x*x)
    wings = grp("wings", [skin("skin", 0), span("front", -.45, .45, -.47, .47, .0, .4, HULL, mode="intersect", round=.03)])
    t = math.tan(math.radians(T))
    def on_skin(n, g, kids, x0, x1):
        return grp(n, [skin("grown", g, HULL_L), grp("shape", kids, mode="intersect", blend=.012, chamfer=True),
                       span("clip", x0, x1, -.47, .47, .02, .4, HULL_L, mode="intersect")])
    # ribs leave each block at T degrees down; the pads between them are parallelograms on the same slope
    ribs_ = grp("ribs", [on_skin("rib", .026, [grp("row", [box("bar", [0, 0, .15], [.6, .036, .5], HULL_L, rotate=[0, 0, -T])],
                                                  at=[.3, .0375-.15*t, 0], repeat=lin(ny=4, sy=.245))], .13, .45)], mirror="x")
    pads = grp("pads", [on_skin("pad", .016, [grp("row", [box("para", [0, 0, .15], [.6, .158*math.cos(math.radians(T)), .5], HULL_L, rotate=[0, 0, -T])],
                                                  at=[.3, .0375-.15*t+.1225, 0], repeat=lin(ny=4, sy=.245))], .205, .39)], mirror="x")
    ang = math.atan2(.03, .22)
    seg = grp("vertebra", [boss("wedge", [(-.13, -.11), (.13, -.11), (.18, .11), (-.18, .11)], [.02, .075, .015, .075], .145, .22, HULL, .006, sym="x"),
                           cut("lap", [0, 0, .202], [0, math.sin(ang), math.cos(ang)], HULL)])
    spine = grp("spine", [grp("stack", [seg], at=[0, -.115, 0], repeat=lin(ny=3, sy=.245))])
    head = grp("head", [boss("block", [(-.19, .265), (.19, .265), (.19, .49), (-.19, .49)], [.03, .075, .03, .075], .145, .235, HULL, .006, sym="x"),
                        span("channel", -.075, .075, .2, .6, .205, .4, FRAME, mode="sub", round=.1)])
    frame = [span("keel", -.14, .14, -.48, .48, 0, .14, FRAME, round=.05)]
    metal = [grp("b", [grp("col", [bolt("h", [.418, 0, zs(.418)-.006], .014)], repeat=lin(ny=4, sy=.233))], mirror="x"),
             grp("hb", [bolt("h", [.105, .31, .235], .015), bolt("i", [.105, .445, .235], .015)], mirror="x")]
    return ("Spine armour, 0.9 x 0.97 m: three separate wedge vertebrae with 45 degree sides, each lapping the gap to the next, and a channelled head block "
            "on a keel; curved side skins with ribs running out and down from each block and chamfered parallelogram pads between them. Back flat on z = 0.",
            [L("Hull", [wings, ribs_, pads, spine, head], .55, .5), L("Frame", frame, .5, .5), L("Metal", metal, .35, .9)])


# ---------------------------------------------------------------- half shells (axis along x, open at z = 0)
RO, RI, LEN = .42, .37, .93


def tube(n, r0, r1, x0, x1, c, **k):
    return grp(n, [cyl("o", [(x0+x1)/2, 0, 0], r1, x1-x0, c, axis="x", round=.02), cyl("i", [(x0+x1)/2, 0, 0], r0, x1-x0+.1, c, axis="x", mode="sub")], **k)


def half(c=HULL): return span("open_side", -.8, .8, -.8, .8, -.8, 0, c, mode="sub")


def on_shell(n, cutters, h, c=HULL_L, **k):
    """Raised panel: the shell grown by h INTERSECT the cutter outlines (drawn in x-y, so their lines follow the cylinder)."""
    return grp(n, [tube("grown", RI+.02, RO+h, -LEN/2, LEN/2, c), grp("outline", cutters, mode="intersect", blend=.004), half(c)], **k)


def rows(n, x, r, count, start=8):
    """Bolt heads round the half circle at x."""
    return grp(n, [cyl(f"h{i}", [x, (r+.004)*math.cos(a), (r+.004)*math.sin(a)], .014, .024, STEEL, round=.3, rotate=[round(math.degrees(a), 2), 0, 0])
                   for i, a in enumerate(math.radians(start+(180-2*start)*j/(count-1)) for j in range(count))])


def lugs():
    """Mounting strips along both long edges, holed, flat on z = 0."""
    return grp("lugs", [span("strip", -.4, .4, RI-.055, RI+.02, 0, .035, FRAME, round=.08),
                        grp("holes", [cyl("h", [-.3, RI-.028, 0], .015, .2, DARK, axis="z")], mode="sub", repeat=lin(nx=4, sx=.2))], mirror="y")


def ribs(xs): return [grp(f"rib{i}", [tube("r", RI-.025, RI+.01, x-.03, x+.03, FRAME), half(FRAME)]) for i, x in enumerate(xs)]


def shell_half_banded():
    skin = grp("skin", [tube("t", RI, RO, -LEN/2, LEN/2, HULL), half()])
    bands = grp("bands", [tube("band", RI+.02, RO+.024, .23, .39, HULL_L), half(HULL_L)], mirror="x")
    pan = on_shell("panel", [xy("a", [(-.16, -.2), (-.11, -.25), (.16, -.25), (.16, .17), (.11, .22), (-.16, .22)], -.1, .7, HULL_L)], .014)
    lines = seam("lines", [
        span("mid", -.195, .195, -.26, .29, -.1, .7, round=.05),                  # parallel to the bands and the axis
        span("run", -.6, .6, .29, .345, -.1, .7, round=.2),                      # one axial joint square over both bands
        grp("ends", [span("e", .435, .7, -.16, .16, -.1, .7, round=.1)], mirror="x")], .01)
    metal = [grp("rv", [grp("pair", [rows("a", 0, RO+.024, 7)], at=[.31, 0, 0], repeat=lin(nx=2, sx=.11))], mirror="x")]
    return ("Half-pipe shell, banded, 0.93 m long, 0.42 m radius, open on z = 0: two raised bands with rivet rows, a raised panel with 45 degree corners that bends "
            "with the skin, lines along the axis and round it, one axial joint crossing both bands. Inside: ribs under the bands and holed mounting strips.",
            [L("Hull", [skin, bands, lines, pan], .55, .5), L("Frame", ribs((-.31, .31)) + [lugs()], .5, .5), L("Metal", metal, .35, .9)])


def shell_half_plated():
    skin = grp("skin", [tube("t", RI, RO, -LEN/2, LEN/2, HULL), half()])
    lips = grp("lips", [tube("lip", RI+.02, RO+.018, .415, LEN/2, HULL_L), half(HULL_L)], mirror="x")
    # joints round the ring (one side jogs at 45 degrees) and along the axis at a different height on each plate
    centre = [(-.17, -.7), (.17, -.7), (.17, .09), (.085, .175), (-.17, .175)]
    lines = seam("lines", [xy("centre", centre, -.1, .7), span("upper", -.17, .085, 0, .7, -.1, .7),
                           span("ax_l", -.7, -.17, -.7, .24, -.1, .7, round=.05),
                           span("ax_r", .17, .7, -.7, .15, -.1, .7, round=.05)], .02)
    pads = on_shell("pads", [grp("hatch", [span("a", -.125, .06, .045, .255, -.1, .7, HULL_L, round=.08),
                                           box("c", [.06, .045, .3], [.07, .07, 1], HULL_L, mode="sub", rotate=[0, 0, 45]),
                                           box("d", [-.125, .255, .3], [.07, .07, 1], HULL_L, mode="sub", rotate=[0, 0, 45])]),
                             span("crown", -.125, .045, .31, .7, .05, .7, HULL_L, round=.04)], .016)
    metal = [rows("j0", -.205, RO, 3, 24), rows("j1", .215, RO, 3, 24), grp("hb", [rows("e", .44, RO+.018, 3, 24)], mirror="x")]
    return ("Half-pipe shell, plated, 0.93 m long, 0.42 m radius, open on z = 0: skin plates with joints round the cylinder (one stepped at 45 degrees) and along its axis, "
            "offset from plate to plate, a raised hatch and a crown plate bending with the skin, rolled end lips, bolt rows. Inside: ribs under the joints and holed mounting strips.",
            [L("Hull", [skin, lips, lines, pads], .55, .5), L("Frame", ribs((-.17, .17)) + [lugs()], .5, .5), L("Metal", metal, .35, .9)])


def shell_segmented():
    skin = grp("skin", [tube("t", RI, RO-.012, -LEN/2, LEN/2, HULL), half()])
    P, w, D, y, b, g = .21, .09, .06, .25, .115, .018            # pitch, half width, tab depth, tab height, half base, gap
    def tab(n, x0, x1, b, **k):                                   # trapezoid, 45 degree sides, flat end along the ring
        return grp(n, [span("t", x0, x1, y-b, y+b, -.1, .7, HULL_L),
                       box("c", [x1, y+b, .3], [D*2**.5, D*2**.5, 1], HULL_L, mode="sub", rotate=[0, 0, 45]),
                       box("d", [x1, y-b, .3], [D*2**.5, D*2**.5, 1], HULL_L, mode="sub", rotate=[0, 0, 45])], **k)
    one = grp("band_o", [span("b", -w, w, -.7, .7, -.1, .7, HULL_L), tab("tab", w-.03, w+D, b),
                         tab("notch", w-P-.03, w+D+g-P, b+g*(2**.5-1), mode="sub")])
    bands = grp("bands", [tube("ring", RI+.02, RO+.03, -.6, .6, HULL_L),
                          grp("outlines", [grp("row", [one], repeat=lin(nx=4, sx=P))], mode="intersect", blend=.01, chamfer=True), half(HULL_L)])
    lines = seam("lines", [span("joint", -.7, .7, -.7, .06, -.1, .7, round=.02)], .012)
    metal = [grp("rv", [grp("row", [rows("b", 0, RO+.03, 6, 14)], at=[.035, 0, 0], repeat=lin(nx=4, sx=P))])]
    return ("Segmented sleeve, 0.93 m long, 0.43 m radius, open on z = 0: four bevelled bands over a half sleeve, each locking into the next with one 45 degree trapezoid tab, "
            "one joint along the axis crossing every band. Inside: ribs and holed mounting strips.",
            [L("Hull", [skin, bands, lines], .55, .5), L("Frame", ribs((-.23, 0, .23)) + [lugs()], .5, .5), L("Metal", metal, .35, .9)])


ALL = (armour_bipyramid, armour_lapped_column, armour_octagon_framed, armour_spine, armour_triangle, shell_half_banded, shell_half_plated, shell_segmented)

if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) > 1 and f.__name__ not in sys.argv[1:]: continue
        d = ROOT / "scifi_kitbash/parts/panels" / f.__name__ / "candidates"
        d.mkdir(exist_ok=True)
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = f()
        (d / f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__, f"c{n:02}")
