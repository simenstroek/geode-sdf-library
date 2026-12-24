"""FN02, First Nations props: plain canoe, cedar hat and headband, blankets, copper, copper vase, hand drum, rattles (part 1);
hooks, traps, adzes, maul, pestle, snowshoes (part 2). Generic forms, not copies of one real work.
Usage: python tools/designs/fn02.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, almond, L
from fn01 import inflate, spl, wood, tags, D, oring, uform, eye_, ovoid, BLACK, RED, CREAM

def turns(n, kid, count, R, at=(0, 0, 0), **k):
    """One shape (turned freely) repeated round y at radius R."""
    return grp(n, [kid], at=at, repeat=rad(count, R), **k)
def seg(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": [round(float(v), 4) for v in a], "to": [round(float(v), 4) for v in b], "radius": r, "color": c, "round": k.pop("round", .3), "blend": 0, **k}
def row(n, a, b, r, c, nx=1, ny=1, nz=1, sx=0, sy=0, sz=0, **k):
    return grp(n, [seg(n+"_one", a, b, r, c, **k)], repeat=lin(nx, ny, nz, sx, sy, sz))
def mat(m, **k): return {"material": m, **k}


# ================================================================ PART 1
def canoe_plain():
    C, IN, RAIL, TH = "#ab5d37", "#cc9465", "#5a4638", "#c9a06a"
    HL, HB = 3.12, .66
    sheer = lambda x: .74+.84*(abs(x)/3.3)**3.4
    dsheer = lambda x: .84*3.4*(abs(x)/3.3)**2.4/3.3
    keel = lambda x: 1.12*(abs(x)/3.3)**4.5
    dkeel = lambda x: 1.12*4.5*(abs(x)/3.3)**3.5/3.3
    def tangent(n, f, df, x, c, below):
        a = math.degrees(math.atan(df(x))); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        h = -3 if below else 3
        return box(n, [x-h*sa, f(x)+h*ca, 0], [16, 6, 3], c, rotate=[0, 0, a])
    xs = [0, 1.0, 1.6, 2.1, 2.5, 2.8, 3.05, 3.3]
    def sheer_clip(c, d=0):
        f = lambda x: sheer(x)+d
        kids = []
        for i, x in enumerate(xs):
            for s in ((1,) if x == 0 else (1, -1)):
                kids.append(tangent(f"t{i}{'ab'[s < 0]}", f, lambda t: s*dsheer(t), s*x, c, True))
        return grp("sheer", kids, mode="intersect")
    def keel_clip(c):
        out = []
        for i, x in enumerate(xs[1:]):
            for s in (1, -1):
                out.append(tangent(f"k{i}{'ab'[s < 0]}", keel, lambda t: s*dkeel(t), s*x, c, False) | {"mode": "intersect"})
        return [box("floor", [0, 3, 0], [8, 6, 3], c, mode="intersect"), *out]
    def plan(c, d=0, fin=True):
        kids = [grp("oval", [almond("a", [0, 0, 0], HB, HL, 4.0, c, grow=d, rotate=[0, 0, 90])], rotate=[90, 0, 0])]
        if fin: kids.append(box("cutwater", [0, 1, 0], [6.9, 4, .13], c))
        return grp("plan", kids, mode="intersect")
    Ry, Rz, yc = .84, .66, .82
    def section(c, d=0):
        return grp("u_section", [cyl("bilge", [0, yc, 0], 1, 7.4, c, axis="x") | {"size": [2*(Rz+d), 7.4, 2*(Ry+d)]},
                                 box("upper", [0, yc+1.1, 0], [7.4, 2.2, 2*(Rz+d)], c)], mode="intersect", blend=.12)
    stem = lambda c: grp("stem_rake", [box("a", [0, 0, 0], [8, 8, 3], c)], mode="intersect")
    def body(c): return [box("log", [0, 1, 0], [6.9, 2.4, 1.6], c), plan(c), section(c)]
    cavity = grp("cavity", [box("log", [0, 1.3, 0], [5.55, 2.4, 1.6], IN), plan(IN, -.085, False), section(IN, -.085)], mode="sub")
    hull = grp("hull", body(C)+[*keel_clip(C), sheer_clip(C), cavity])
    half = lambda x, y: max(0, math.sqrt(max(0, ((HB*HB+HL*HL)/(2*HB))**2-x*x))-((HB*HB+HL*HL)/(2*HB)-HB)) * min(1, math.sqrt(max(0, 1-((min(y, yc)-yc)/Ry)**2)))
    X = [0, .5, 1.0, 1.5, 2.0, 2.4, 2.75, 3.02, 3.22]
    rail = spl("gunwale", [(x, sheer(x)-.02, max(.03, half(x, sheer(x))-.025), .072 if x < 2.9 else .058) for x in X], RAIL, mirror="xz")
    wale = spl("strake", [(x, sheer(x)-.17, max(.02, half(x, sheer(x)-.17)-.004), .022) for x in X[:-1]], "#6b3a24", mirror="xz")
    head = spl("prow_cap", [(3.08, sheer(3.08)-.02, 0, .09), (3.24, sheer(3.24), 0, .085), (3.36, sheer(3.36)+.03, 0, .055)], RAIL, mirror="x")
    cut = spl("cut_edge", [(x, keel(x)+.055, 0, .075) for x in (2.7, 2.95, 3.15)]+[(3.27, keel(3.3)+.12, 0, .07), (3.34, sheer(3.3)-.20, 0, .065), (3.36, sheer(3.3)+.02, 0, .055)], C, mirror="x")
    thwarts = [box(f"thwart{i}", [x, sheer(x)-.10, 0], [.17, .07, 2*half(x, sheer(x)-.10)-.06], TH, round=.4) for i, x in enumerate((-1.45, 0, 1.45))]
    ribs = grp("ribs", [box("slat", [0, .7, 0], [.10, 1.6, 1.6], "#8d4c2f", repeat=lin(9, 1, 1, .56, 0, 0)),
                        grp("outer", [box("log", [0, 1.3, 0], [5.5, 2.4, 1.6], C), plan(C, -.07, False), section(C, -.07)], mode="intersect"),
                        grp("inner", [box("log", [0, 1.3, 0], [5.6, 2.4, 1.6], C), plan(C, -.125, False), section(C, -.125)], mode="sub"),
                        sheer_clip(C, -.08), *keel_clip(C)])
    shapes = [hull, ribs, cut, head, rail, wale, *thwarts]
    return ("Mass: one deep log: a rounded U section, a pointed oval plan with a thin broad cutwater fin fore and aft, the keel rising into the stems and the sheer sweeping up "
            "(both curves as tangent planes). Cut: the dug-out hull, ribs left standing inside. Added: thick gunwales, a strake, three thwarts, rounded stem posts. Symmetric in x and z.",
            tags("canoe", ["dugout canoe", "boat", "log canoe", "war canoe", "cedar canoe"], "water", {"Wood": wood()}),
            [L("Wood", shapes, .55)])


def plaits(n, y0, y1, R, count, c, w, d, tilt, phase=False):
    """Slanted grooves round a row at radius R (repeated as a group, so each stays tangent)."""
    return turns(n, box("cut", [0, 0, 0], [w, (y1-y0)*1.35, d], c, rotate=[0, 0, tilt], round=.3), count, R, at=[0, (y0+y1)/2, 0], mode="sub")


def hat_cedar():
    C, C2, DK = "#c38a50", "#b37b44", "#7d4f2a"
    rows = []
    def row(i, y0, r0, y1, r1, th, count, tilt, c):
        """One plaited course: a sloped ring with rounded lip, grooved in a slant."""
        body = lathe("ring", [0, 0, 0], [[r0-th, y0-.002], [r0, y0+.004], [(r0+r1)/2+.004, (y0+y1)/2], [r1, y1], [r1-th, y1+.006]], c)
        rm = (r0+r1)/2
        a = math.degrees(math.atan2(r0-r1, y1-y0))
        cuts = turns("slits", box("cut", [0, 0, 0], [.0065, math.hypot(r0-r1, y1-y0)*.95, .016], DK, rotate=[0, 0, tilt]), count, rm+.003, at=[0, (y0+y1)/2, 0], mode="sub") if a < 40 else None
        if cuts is None:
            # flat brim rows: slits lie in the slope
            cuts = turns("slits", grp("lay", [box("cut", [0, 0, 0], [.0065, math.hypot(r0-r1, y1-y0)*.95, .016], DK, rotate=[0, 0, tilt])], rotate=[-a, 0, 0]), count, rm, at=[0, (y0+y1)/2+.002, 0], mode="sub")
        return grp(f"row{i}", [body, cuts])
    brim = [(.250, .000), (.222, .022), (.194, .040), (.166, .056), (.138, .074)]
    for i, ((r0, y0), (r1, y1)) in enumerate(zip(brim, brim[1:])):
        rows.append(row(i, y0, r0, y1, r1, .022, int(2*math.pi*(r0+r1)/2/.034), 40 if i % 2 else -40, C if i % 2 else C2))
    crown = [(.140, .068), (.118, .100), (.103, .134), (.094, .168), (.088, .202), (.084, .232)]
    for i, ((r0, y0), (r1, y1)) in enumerate(zip(crown, crown[1:])):
        rows.append(row(10+i, y0, r0+.003, y1, r1+.003, .020, int(2*math.pi*(r0+r1)/2/.030), 40 if i % 2 else -40, C if i % 2 == 0 else C2))
    band = lathe("band", [0, 0, 0], [[.128, .066], [.150, .072], [.146, .086], [.124, .092]], DK)
    band_cuts = grp("bandg", [band, turns("slits", box("cut", [0, 0, 0], [.006, .03, .02], "#5a3a20", rotate=[0, 0, 35]), 36, .149, at=[0, .079, 0], mode="sub")])
    core = lathe("core", [0, 0, 0], [[.212, .014], [.160, .048], [.118, .086], [.098, .130], [.086, .180], [.078, .232]], C2)
    top = grp("top", [cyl("disc", [0, .239, 0], .086, .026, C, round=.35)]+[cyl(f"ring{i}", [0, .253, 0], r, .012, DK, mode="sub") if j == 0 else cyl(f"in{i}", [0, .250, 0], r-.006, .014, C) for i, r in enumerate((.062, .034)) for j in (0, 1)])
    hollow = lathe("head", [0, 0, 0], [[.205, -.03], [.150, .025], [.103, .07], [.082, .12], [.072, .18], [.062, .210], [0, .214]], DK, mode="sub")
    return ("Mass: a wide shallow brim under a tall flaring crown with a flat top, built as stacked plaited courses over a lathe core. Cut: slanted plait slits, alternating each course; the head hollow. "
            "Added: a darker plaited band where brim meets crown. Round.",
            tags("hat", ["cedar hat", "woven hat", "basket hat", "rain hat", "bark hat"], "surface", {"Straw": mat("cedar", hollow=True)}),
            [L("Straw", [core, *rows, band_cuts, top, hollow], .85)])


def headband_cedar():
    C, DK, HI = "#b9773f", "#70431f", "#cd8d50"
    R, H, T = .205, .100, .030
    ring = [cyl("outer", [0, H/2, 0], R, H, C, round=.12), cyl("bore", [0, H/2, 0], R-T, H+.1, HI, mode="sub")]
    n = 22
    def tiles(nm, y, r, c, phase):
        t = turns("t", box("tile", [0, 0, 0], [.037, .037, .012], c, rotate=[0, 0, 45], round=.25), n, r, at=[0, y, 0])
        return grp(nm, [t], rotate=[0, 180/n if phase else 0, 0])
    weave_ = [tiles(f"{s}{i}", y, r, HI if i % 2 else C, i % 2) for s, r in (("out", R+.001), ("in", R-T)) for i, y in enumerate((.022, .050, .078))]
    lips = [grp(f"lip{i}", [cyl("o", [0, y, 0], R+.006, .014, C, round=.5), cyl("i", [0, y, 0], R-T-.005, .1, C, mode="sub")]) for i, y in enumerate((.008, H-.008))]
    knot = grp("tie", [box("wrap", [0, H/2, R-.008], [.055, H+.012, .040], "#8a5329", round=.35),
                       box("g", [0, H/2, R+.012], [.008, H+.03, .012], DK, mode="sub", repeat=lin(2, 1, 1, .018, 0, 0))])
    body = grp("band", [cyl("outer", [0, H/2, 0], R, H-.008, DK), cyl("bore", [0, H/2, 0], R-T, H+.1, DK, mode="sub")])
    return ("Mass: one flat ring of plaited bark. Added: three staggered courses of diamond-set strips inside and out, so it reads as a diagonal weave. Added: rolled edges and a wrapped join at the front. Round.",
            tags("headband", ["cedar bark headband", "head ring", "circlet", "woven band", "crown"], "surface", {"Straw": mat("bark")}, scale=2),
            [L("Straw", [body, grp("weave", [*weave_, cyl("band", [0, H/2, 0], R+.05, H-.006, C, mode="intersect")]), *lips, knot], .85)])


def blanket_woven():
    W, K, Y, W2 = "#dfd4ba", "#2f2b28", "#d3ab45", "#cdbf9f"
    r, Ln, cz, cy = .150, .60, -.07, .150
    roll = [cyl("roll", [0, cy, cz], r, Ln, W, axis="x", round=.05)]
    def band(n, x, w, c, rr=r+.0045): return grp(n, [cyl("o", [x, cy, cz], rr, w, c, axis="x"), cyl("i", [x, cy, cz], r-.012, w+.1, c, axis="x", mode="sub")])
    bands = [band("k1", .262, .028, K), band("y1", .215, .052, Y), band("k2", .172, .024, K), band("k3", -.262, .028, K), band("y2", -.215, .052, Y), band("k4", -.172, .024, K),
             band("k5", .137, .012, K, r+.0045), band("k6", -.137, .012, K)]
    # motif on the middle of the roll: flat drawings projected onto the roll from three directions
    def motif(n, ang, kids):
        a = math.radians(ang)
        clip = grp("shell", [cyl("o", [0, 0, 0], r+.0055, 1, K, axis="x"), cyl("i", [0, 0, 0], r-.012, 1.2, K, axis="x", mode="sub")], mode="intersect")
        front = grp("flat", kids, rotate=[-ang, 0, 0])
        half = box("half", [0, math.sin(a)*.3, math.cos(a)*.3], [1, .6, .6], K, rotate=[-ang, 0, 0], mode="intersect")
        return grp(n, [front, clip, half], at=[0, cy, cz])
    def face(u=.003):
        def at(kids): return grp("z", kids, at=[0, 0, r])
        return [at([oring("eye_r", .052, .028, .085, .064, .050, .034, K, .05), ovoid("pr", [.052, .026, 0], .030, .022, K, depth=.1),
                    oring("eye_l", -.052, .028, .085, .064, .050, .034, K, .05), ovoid("pl", [-.052, .026, 0], .030, .022, K, depth=.1),
                    oring("mouth", 0, -.045, .15, .052, .115, .024, K, .05), box("teeth", [0, -.045, 0], [.010, .03, .1], K, repeat=lin(4, 1, 1, .026, 0, 0)),
                    box("brow", [.055, .074, 0], [.095, .016, .1], K, rotate=[0, 0, -8], mirror="x", round=.5),
                    box("frame", [.112, 0, 0], [.012, .18, .1], K, mirror="x")])]
    motifs = [motif("face", 48, face()), motif("back", -115, face())]
    spiral = []
    for i in range(40):
        t = i/39; a = -math.pi/2+t*2*math.pi*2.35; q = .133*(1-.83*t)
        spiral.append((Ln/2+.003, cy+q*math.sin(a), cz+q*math.cos(a), .009-.002*t))
    ends = [spl("spiral", spiral, "#8c7c5e", mode="sub", mirror="x")]
    # the loose end, flat on the ground in front, fringed
    z0, z1 = cz, .235
    flap = [box("flap", [0, .014, (z0+z1)/2], [.57, .028, z1-z0], W, round=.3),
            box("s_k", [0, .028, z1-.022], [.575, .006, .016], K), box("s_y", [0, .028, z1-.052], [.575, .006, .032], Y), box("s_k2", [0, .028, z1-.080], [.575, .006, .012], K),
            box("s_side", [.245, .028, (z0+z1)/2], [.034, .006, z1-z0-.006], K, mirror="x"),
            box("s_sidey", [.207, .028, (z0+z1)/2], [.026, .006, z1-z0-.006], Y, mirror="x")]
    fringe = [row("strand", [0, .012, z1-.012], [.022, .010, z1+.108], .0112, W, nx=11, sx=.0536),
              row("strand_b", [0, .012, z1-.012], [-.006, .010, z1+.090], .0112, W2, nx=10, sx=.0536),
              seg("strand2", [-.268+.0134, .012, z1-.012], [-.268+.026, .009, z1+.082], .009, W2) if False else oring("flap_eye", -.10, 0, .10, .058, .066, .032, K, .003), oring("flap_eye2", .10, 0, .10, .058, .066, .032, K, .003)]
    fringe[2:] = [grp("flap_motif", [fringe[2], fringe[3], ovoid("p1", [-.10, -.002, 0], .034, .022, K, depth=.0102), ovoid("p2", [.10, -.002, 0], .034, .022, K, depth=.0102),
                                     box("bar", [0, 0, 0], [.035, .060, .0102], K, round=.5)], at=[0, .028, .125], rotate=[-90, 0, 0])]
    under = [box("seat", [0, .03, cz], [.55, .045, .10], W2, round=.3)]
    return ("Mass: a robe rolled into a cylinder, its loose end lying flat in front. Cut: the spiral of the roll on both ends. Trim: black and yellow border bands round the roll and along the flap, a woven formline face on the roll. "
            "Added: a row of fringe strands. Mirror-symmetric ends.",
            tags("blanket", ["woven robe", "rolled blanket", "dancing blanket", "bedroll", "wool robe"], "ground", {"Cloth": mat("wool")}),
            [L("Cloth", [*under, *flap, *fringe, *roll, *bands, *motifs, *ends], .95)])


def blanket_button():
    NAVY, RD, WH = "#2e3458", "#a83530", "#e8e0cc"
    W, Dp = .60, .44
    def fold(n, y, w, d, t, gap, c, inner):
        """One folded thickness: two flat layers joined by a rounded fold at the front (+z)."""
        H = 2*t+gap
        return grp(n, [box("low", [0, y+t/2, -.01], [w-.012, t, d-H/2], c, round=.35), box("high", [0, y+t+gap+t/2, -.02], [w, t, d-H/2-.02], c, round=.35),
                       cyl("bend", [0, y+H/2, d/2-H/2-.015], H/2, w-.004, c, axis="x", round=.25),
                       box("slot", [0, y+H/2, d/2-H/2+.09], [w+.1, gap+.004, .20], inner, mode="sub", round=.5),
                       cyl("throat", [0, y+H/2, d/2-H/2-.012], (gap+.004)/2, w+.1, inner, axis="x", mode="sub")])
    t, g = .048, .016
    low = fold("lower", 0, W, Dp, t, g, NAVY, "#1f2440")
    top_y = 2*t+g-.006
    up = fold("upper", top_y, W-.02, Dp-.01, t, g, NAVY, RD)
    h = top_y+2*t+g
    fz = (Dp-.01)/2-.015
    bw = .085
    # red border: along the front fold and down one side, on the upper layer
    red = [box("front_band", [0, h-.002, fz-t-g/2-.025], [W-.016, .012, bw+.01], RD, round=.3),
           grp("front_bend", [cyl("o", [0, top_y+t+g/2, fz-(t+g/2)], t+g/2+.005, W-.016, RD, axis="x", round=.15),
                              box("front", [0, top_y+t+g/2, fz-(t+g/2)+.1], [W, .2, .2], RD, mode="intersect"),
                              box("slot", [0, top_y+t+g/2, fz+.05], [W+.1, g+.004, .20], RD, mode="sub", round=.5)]),
           box("side_band", [.165, h-.001, -.05], [bw, .012, Dp-.13], RD, round=.3),
           box("low_band", [.165, 2*t+g-.040, Dp/2-.045], [bw, .075, .060], RD, round=.4)]
    def dots(n, at, nx, nz, sx, sz): return box(n, at, [.019, .012, .019], WH, round=.3, repeat=lin(nx, 1, nz, sx, 0, sz))
    by = h+.006
    buttons = [dots("front_a", [-.045, by, fz-t-.075], 9, 1, .040, 0), dots("side_a", [.165-.033, by, -.075], 1, 6, 0, .040), dots("side_b", [.165+.033, by, -.055], 1, 7, 0, .040),
               dots("front_b", [0, by-.004, fz-t+.004], 14, 1, .040, 0),
               box("edge_low", [.165+.030, .050, Dp/2-.014], [.018, .020, .012], WH, round=.3, repeat=lin(1, 3, 1, 0, .028, 0), mirror=None) if False else
               box("edge_low", [.165+.026, .046, Dp/2-.016], [.019, .019, .012], WH, round=.3, repeat=lin(1, 2, 1, 0, .032, 0)),
               box("edge_low2", [.165-.026, .046, Dp/2-.016], [.019, .019, .012], WH, round=.3, repeat=lin(1, 2, 1, 0, .032, 0))]
    crease = [box("crease", [0, h+.004, -.17], [.30, .006, .008], "#232848", mode="sub")]
    return ("Mass: two folded thicknesses stacked, each two flat layers joined by a rounded fold with the gap showing. Trim: a red border along the front fold and down one side, "
            "edged with rows of white shell buttons. Not symmetric.",
            tags("blanket", ["button blanket", "folded blanket", "ceremonial robe", "button robe", "folded cloth"], "surface",
                 {"Cloth": mat("wool"), "Shell": mat("shell")}),
            [L("Cloth", [low, up, *red, *crease], .95), L("Shell", buttons, .35)])


def copper_shield():
    CU, EDGE, PAT, DK = "#b86f42", "#8e5530", "#6f7458", "#7a4328"
    def outline(c, d=0, depth=.1):
        # upper flaring half and a lower, slightly flaring half, with concave sides and bowed ends
        up = grp("upper", [box("b", [0, .665, 0], [.76+2*d, .45+2*d, depth], c),
                           cyl("top", [0, .36, 0], .565+d, depth+.1, c, axis="z", mode="intersect"),
                           cyl("side", [0.7119, 0.46, 0], 0.507-d, depth+.1, c, axis="z", mode="sub", mirror="x")])
        low = grp("lower", [box("b", [0, .235, 0], [.62+2*d, .47+2*d, depth], c),
                            cyl("bottom", [0, .55, 0], .55+d, depth+.1, c, axis="z", mode="intersect"),
                            cyl("side", [1.1613, 0.4241, 0], 0.9568-d, depth+.1, c, axis="z", mode="sub", mirror="x")])
        return [up, low]
    plate = grp("plate", outline(CU, 0, .030))
    rim = grp("rim", outline(EDGE, 0, .052)+[grp("inner", outline(EDGE, -.020, .2), mode="sub")])
    border = grp("patina", outline(PAT, -.015, .036)+[grp("inner", outline(PAT, -.062, .2), mode="sub")])
    ticks = grp("ticks", [box("t", [0, y, 0], [.9, .012, .05], DK) for y in (.09, .16, .23, .30, .52, .59, .66, .73)])
    notches = grp("border", [border, grp("cut", [ticks], mode="sub") if False else box("gap", [0, .41, .0], [.9, .007, .2], CU, mode="sub", repeat=lin(1, 11, 1, 0, .072, 0))])
    T = [box("bar", [0, .455, .010], [.40, .045, .058], "#c98054", round=.4), box("post", [0, .235, .010], [.046, .45, .058], "#c98054", round=.4)]
    # hammered mottling: low irregular patches of a second and third tone
    def patches(n, c, th, pts):
        return grp(n, [grp("spots", [ball(f"s{i}", [x, y, 0], [w, h, .3], c) for i, (x, y, w, h) in enumerate(pts)]), grp("sheet", outline(c, -.05, th), mode="intersect")])
    face = grp("mottle", [patches("light", "#c0754a", .0335, [(-.12, .73, .17, .12), (.04, .66, .20, .14), (.14, .76, .12, .09), (-.06, .56, .13, .09), (.11, .33, .10, .15), (-.10, .18, .11, .12), (.08, .12, .09, .08)]),
                          patches("dark", "#a9603a", .0345, [(.08, .72, .08, .06), (-.15, .62, .09, .11), (.12, .55, .11, .07), (-.03, .76, .09, .05), (-.11, .33, .09, .09), (.13, .20, .08, .10), (-.06, .09, .12, .06)])])
    return ("Mass: one hammered plate, flaring above with bowed top, waisted, flaring a little below. Added: a raised rim all round, the T-shaped ridge, low hammered mottling. "
            "Trim: a patina border band broken into hammered segments. Symmetric in x.",
            tags("shield", ["copper", "ceremonial copper", "copper shield", "potlatch copper", "treasure plate"], "ground", {"Copper": mat("copper", hollow=True)}),
            [L("Copper", [plate, notches, face, rim, *T], .35, .8)])


def smooth(pts, n=20):
    """Catmull-Rom through (radius, height)."""
    P = [pts[0]]+pts+[pts[-1]]; out = []
    m = len(pts)-1
    for k in range(n):
        u = k/(n-1)*m; i = min(int(u), m-1); t = u-i
        p0, p1, p2, p3 = P[i], P[i+1], P[i+2], P[i+3]
        out.append([round(.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t**3), 4) for j in (0, 1)])
    return out


def vase_copper():
    CU, IN, HI = "#b9704a", "#8a4c30", "#c98460"
    P = [(.072, 0), (.118, .022), (.150, .068), (.156, .112), (.138, .162), (.102, .200), (.082, .235), (.080, .275), (.094, .325), (.120, .368), (.140, .392)]
    prof = smooth(P, 22)
    body = lathe("body", [0, 0, 0], prof, CU)
    cav = lathe("cavity", [0, 0, 0], [[0, .016], [.092, .026], [.138, .070], [.143, .112], [.126, .156], [.090, .197], [.069, .235], [.067, .275], [.081, .325], [.108, .368], [.130, .400]], IN, mode="sub")
    lip = grp("lip", [cyl("o", [0, .389, 0], .146, .016, HI, round=.6), cyl("i", [0, .389, 0], .124, .05, HI, mode="sub")])
    def rad_at(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return prof[-1][0]
    marks = []
    y = .030; i = 0
    while y < .355:
        r = rad_at(y); d = .048
        n = max(8, int(2*math.pi*r/.040))
        marks.append(turns(f"dent{i}", ball("d", [0, 0, 0], [d, d*.92, .011], CU), n, r+.0048, at=[0, y, 0], mode="sub"))
        y += .034; i += 1
    return ("Mass: one lathe vessel: narrow foot, round belly, pinched neck, flared mouth, hollow. Cut: courses of shallow hammer dents all round. Added: a rolled lip. Round.",
            tags("vase", ["copper vessel", "copper pot", "hammered vase", "jug", "urn"], "surface", {"Copper": mat("copper", hollow=True)}),
            [L("Copper", [body, *marks, lip, cav], .28, .85)])


def drum_hand():
    HIDE, HIDE2, WD, LACE = "#e6d3a6", "#d3bb8a", "#8c5a32", "#a9824f"
    R, H = .250, .115
    frame = lathe("frame", [0, 0, 0], [[.215, 0], [.238, .004], [.245, .030], [.245, .085], [.236, .105]], WD)
    head = grp("head", [cyl("cap", [0, .086, 0], R+.004, .070, HIDE, round=.25), cyl("in", [0, .03, 0], .236, .08, HIDE, mode="sub")])
    hem = grp("hem", [cyl("o", [0, .057, 0], R+.010, .016, HIDE2, round=.5), cyl("i", [0, .057, 0], .236, .1, HIDE2, mode="sub")])
    lace = [turns("lace_a", box("l", [0, 0, 0], [.013, .064, .016], HIDE, rotate=[0, 0, 50], round=.6), 18, R-.003, at=[0, .029, 0]),
            turns("lace_b", box("l", [0, 0, 0], [.013, .064, .016], HIDE, rotate=[0, 0, -50], round=.6), 18, R-.003, at=[0, .029, 0])]
    u = .0022
    def wing(s):
        def q(x): return s*x
        return grp(f"wing{'r' if s > 0 else 'l'}", [
            box("arm", [q(.098), .030, 0], [.130, .070, D(u, 1.5)], BLACK, rotate=[0, 0, s*14], round=.55),
            box("light", [q(.118), .047, 0], [.070, .012, D(u, 2.3)], CREAM, rotate=[0, 0, s*14], round=.7),
            box("warm", [q(.120), .016, 0], [.075, .016, D(u, 2.3)], RED, rotate=[0, 0, s*14], round=.7),
            oring("joint", q(.085), .030, .062, .050, .042, .030, RED, u*1.9), ovoid("dot", [q(.085), .029, 0], .024, .019, BLACK, depth=D(u, 3.4)),
            box("bar", [q(.135), .040, 0], [.040, .022, D(u, 2.6)], CREAM, rotate=[0, 0, s*14], round=.7),
            *[almond(f"f{i}", [q(x), y, 0], .016, .052-.004*i, D(u, 1.5+.1*i), BLACK, rotate=[0, 0, s*(14+9*i)]) for i, (x, y) in enumerate(((.070, -.028), (.103, -.020), (.136, -.008), (.166, .010)))],
            *[almond(f"g{i}", [q(x), y, 0], .006, .024, D(u, 2.6), RED, rotate=[0, 0, s*(14+9*i)]) for i, (x, y) in enumerate(((.073, -.037), (.107, -.028), (.142, -.016)))]])
    bird = [wing(1), wing(-1),
            ovoid("body", [0, -.010, 0], .100, .140, BLACK, depth=D(u, 2.0)), ovoid("belly", [0, -.008, 0], .068, .100, RED, depth=D(u, 2.6)),
            oring("chest_eye", 0, .010, .054, .042, .038, .028, CREAM, u*2.1), ovoid("chest_pupil", [0, .009, 0], .022, .018, BLACK, depth=D(u, 4.2)),
            box("belly_line", [0, -.035, 0], [.050, .010, D(u, 3.2)], BLACK, round=.6),
            box("neck", [.004, .072, 0], [.050, .050, D(u, 2.0)], BLACK, round=.3),
            ovoid("head", [.014, .120, 0], .098, .078, BLACK, depth=D(u, 2.2)), ovoid("face", [.012, .119, 0], .066, .050, CREAM, depth=D(u, 2.7)),
            ovoid("pupil", [.016, .120, 0], .030, .026, BLACK, depth=D(u, 3.4)),
            box("beak", [.082, .120, 0], [.075, .034, D(u, 2.4)], BLACK, round=.4), box("beak_red", [.084, .119, 0], [.050, .012, D(u, 3.0)], RED, round=.5),
            box("hook", [.114, .106, 0], [.022, .040, D(u, 2.4)], BLACK, rotate=[0, 0, -15], round=.5),
            *[almond(f"tail{i}", [x, -.115, 0], .016, .050, D(u, 1.6+abs(x)*4), BLACK, rotate=[0, 0, x*500]) for i, x in enumerate((-.034, 0, .034))],
            almond("tail_red", [0, -.120, 0], .006, .028, D(u, 2.7), RED)]
    def big(x, k):
        y = dict(x)
        for key in ("at", "size"):
            if key in y: y[key] = [y[key][0]*k, y[key][1]*k, y[key][2]]
        if "children" in y: y["children"] = [big(c, k) for c in y["children"]]
        return y
    paint = grp("bird", [big(x, 1.2) for x in bird], at=[0, .121, 0], rotate=[-90, 45, 0])
    return ("Mass: a shallow wooden hoop with a hide head drawn over it, lying face up. Added: the hide's scalloped hem and crossed lacing round the side; a flat painted thunderbird with spread wings on the head. "
            "Round drum, mirrored wings.",
            tags("drum", ["hand drum", "frame drum", "painted drum", "hide drum", "tambourine"], "surface",
                 {"Wood": wood(), "Leather": mat("rawhide", finish=["painted"], hollow=True)}),
            [L("Wood", [frame, cyl("bore", [0, .07, 0], .218, .16, "#6d4222", mode="sub")], .6), L("Leather", [head, hem, *lace, paint], .8)])


def rattle(body_c, dark, line, beak, head_kind):
    """Bird rattle drawn in the bird's own frame (x forward, y up, side view), then stood on its handle (x up)."""
    def grooves(n, body, outline):
        """Carved lines: `outline` cut only into the outer 6 mm of `body`."""
        return grp(n, [*outline, grp("core", inflate(body, -.006, line), mode="sub")], mode="sub")
    ring = lambda n, x, y, a, b, w, ang=0: grp(n, [cyl("o", [0, 0, 0], 1, .4, line, axis="z") | {"size": [2*a, .4, 2*b]},
                                                   cyl("i", [0, 0, 0], 1, .5, line, axis="z", mode="sub") | {"size": [2*(a-w), .5, 2*(b-w)]}], at=[x, y, 0], rotate=[0, 0, ang])
    body = [ball("body", [.005, 0, 0], [.200, .140, .120], body_c)]
    bodyg = [ball("body", [.005, 0, 0], [.200, .142, .122], body_c),
             grooves("carve", [ball("body", [.005, 0, 0], [.200, .142, .122], line)],
                     [ring("belly", .012, -.012, .075, .042, .007, -8), ring("belly_in", .025, -.020, .040, .022, .006, -8)])]
    wing_shape = lambda c, d=0: [grp("plan", [ball("w", [0, 0, 0], [.166+2*d, .090+2*d, .3], c)], at=[-.012, .016, 0], rotate=[0, 0, 4]),
                                 grp("skin", [ball("s", [.005, 0, 0], [.214+2*d, .154+2*d, .140+2*d], c)], mode="intersect")]
    wing = [grp("wing", wing_shape(dark)),
            grooves("wing_carve", [grp("w", wing_shape(line))],
                    [ring("shoulder", .026, .022, .034, .024, .0065), ring("shoulder_in", .030, .022, .016, .011, .006),
                     box("q1", [-.052, .026, 0], [.085, .0065, .4], line, rotate=[0, 0, -5]), box("q2", [-.056, .010, 0], [.085, .0065, .4], line, rotate=[0, 0, 2]),
                     box("q3", [-.052, -.006, 0], [.075, .0065, .4], line, rotate=[0, 0, 10]),
                     ring("edge", -.008, .016, .072, .032, .006, 4)])]
    tail = [grp("tail", [box("fan", [-.046, 0, 0], [.092, .034, .074], dark, round=.5),
                         box("slit", [-.070, .004, .016], [.07, .06, .006], line, mode="sub", mirror="z"),
                         box("under", [-.028, -.022, 0], [.060, .018, .056], body_c, round=.5)], at=[-.082, .012, 0], rotate=[0, 0, -20])]
    handle = [seg("grip", [-.172, -.028, 0], [-.060, -.012, 0], .018, body_c, round=.2),
              grp("pommel", [cyl("disc", [-.180, -.030, 0], .031, .040, body_c, axis="z", round=.4), cyl("eye", [-.180, -.030, 0], .012, .1, line, axis="z", mode="sub")]),
              cyl("collar", [-.092, -.016, 0], .024, .016, dark, axis="x", round=.5)]
    neck = spl("neck", [(.060, .006, 0, .042), (.100, .034, 0, .031), (.122, .062, 0, .027), (.142, .076, 0, .030)], body_c)
    if head_kind == "raven":
        hx, hy = .146, .078
        head = [neck, ball("head", [hx, hy, 0], [.090, .068, .062], dark),
                spl("upper_beak", [(.170, .086, 0, .025), (.205, .087, 0, .018), (.238, .080, 0, .012), (.258, .068, 0, .0075)], beak),
                spl("lower_beak", [(.170, .064, 0, .017), (.205, .064, 0, .011), (.234, .063, 0, .007)], beak),
                grp("mouth_line", [spl("m", [(.165, .073, 0, .0048), (.205, .075, 0, .0048), (.240, .069, 0, .0045)], line)]) if False else
                spl("mouth_red", [(.176, .074, .017, .0055), (.208, .0745, .0125, .005), (.238, .070, .0075, .0045)], line, mirror="z"),
                grp("eye", [cyl("o", [0, 0, 0], 1, .066, line, axis="z") | {"size": [.040, .066, .028]},
                            cyl("w", [0, 0, 0], 1, .070, dark, axis="z") | {"size": [.028, .070, .019]},
                            ball("pupil", [.002, 0, .034], [.016, .013, .012], line, mirror="z")], at=[.150, .086, 0], rotate=[0, 0, 8]),
                spl("brow", [(.120, .092, .024, .0055), (.146, .106, .028, .0065), (.178, .098, .020, .0055)], line, mirror="z")]
        crest = []
    else:
        head = [neck, ball("head", [.148, .080, 0], [.082, .080, .064], body_c),
                spl("upper_beak", [(.168, .082, 0, .027), (.198, .080, 0, .020), (.218, .066, 0, .013), (.220, .045, 0, .0065)], beak),
                spl("lower_beak", [(.168, .058, 0, .015), (.188, .054, 0, .010), (.204, .052, 0, .0065)], beak),
                spl("mouth_line", [(.165, .068, .024, .0042), (.192, .064, .017, .004), (.208, .057, .008, .0038)], line, mirror="z"),
                grp("eye", [cyl("o", [0, 0, 0], .0215, .066, line, axis="z"), cyl("m", [0, 0, 0], .0155, .069, body_c, axis="z"),
                            cyl("p", [0, 0, 0], .0080, .072, line, axis="z")], at=[.150, .088, 0])]
        crest = []
    # the head nods: the beak leans out to the belly side once the rattle stands
    piv = (.135, .068)
    def shift(x):
        y = dict(x)
        if "points" in y: y["points"] = [[p[0]-piv[0], p[1]-piv[1], *p[2:]] for p in y["points"]]
        else: y["at"] = [y["at"][0]-piv[0], y["at"][1]-piv[1], y["at"][2]]
        return y
    head = [head[0], grp("skull", [shift(x) for x in head[1:]], at=[piv[0], piv[1], 0], rotate=[0, 0, -38])]
    stand = lambda n, kids: grp(n, kids, at=[0, .211, 0], rotate=[0, 0, 90])
    return stand("bird", [*handle, *tail, *bodyg, *wing, *head, *crest])


def rattle_raven():
    sh = rattle("#51433b", "#3c332f", "#c56a38", "#3c332f", "raven")
    return ("Mass: an egg-shaped hollow body and a head on a bent neck, on a turned handle with a pierced end, the whole rattle upright. Added: folded wings, tail fan, long heavy beak. Cut: ovoid and feather lines carved through the black paint to red wood. "
            "Mirror-symmetric across the side faces.",
            tags("rattle", ["raven rattle", "shaker", "dance rattle", "bird rattle", "carved raven"], "held", {"Wood": wood(painted=True, hollow=True)}, depicts="raven"),
            [L("Wood", [sh], .5)])


def rattle_bird():
    sh = rattle("#cb8c52", "#b97a43", "#77401f", "#a8602f", "bird")
    return ("Mass: an egg-shaped hollow body and a round head on a bent neck, on a turned handle with a pierced end, upright. Added: folded wings, tail fan, short hooked beak. Cut: concentric eye, feather and belly lines, all plain wood. "
            "Mirror-symmetric across the side faces.",
            tags("rattle", ["bird rattle", "shaker", "wooden rattle", "dance rattle", "carved bird"], "held", {"Wood": wood(hollow=True)}, depicts="bird"),
            [L("Wood", [sh], .45)])


# ================================================================ PART 2
def along(a, b):
    d = [b[0]-a[0], b[1]-a[1]]; return math.hypot(*d), math.degrees(math.atan2(-d[0], d[1]))
def wrap(n, a, b, r, c, pitch=.019, z=0):
    """Cord lashing: rounded turns stacked from a to b (in the x, y plane)."""
    ln, ang = along(a, b); k = max(2, round(ln/pitch)); p = ln/k
    return grp(n, [cyl("turn", [0, 0, 0], r, p*.98, c, round=.7, repeat=lin(1, k, 1, 0, p, 0)),
                   cyl("core", [0, 0, 0], r-p*.3, ln-p*.3, c)], at=[(a[0]+b[0])/2, (a[1]+b[1])/2, z], rotate=[0, 0, ang])


def hook_halibut():
    W, BN, RP, DK = "#9a5a32", "#e3d5b2", "#b99860", "#3d2516"
    wd = spl("shank", [(.100, .470, 0, .029), (.090, .390, 0, .026), (.074, .280, 0, .027), (.062, .170, 0, .031), (.045, .095, 0, .034), (.000, .040, 0, .038), (-.055, .048, 0, .036), (-.092, .092, 0, .030), (-.090, .140, 0, .026)], W)
    eye = cyl("eye", [.096, .440, 0], .011, .2, DK, axis="z", mode="sub")
    bone = spl("point", [(-.090, .125, 0, .025), (-.080, .185, 0, .022), (-.055, .245, 0, .023), (-.028, .295, 0, .019), (-.004, .345, 0, .0095)], BN)
    barb = spl("barb", [(-.038, .268, 0, .018), (-.012, .232, 0, .013), (.000, .196, 0, .0085)], BN)
    ties = [wrap("tie_top", (.082, .320), (.095, .400), .038, RP), wrap("tie_low", (.052, .125), (.064, .178), .043, RP),
            wrap("tie_bend", (-.030, .040), (.018, .048), .048, RP), wrap("tie_joint", (-.094, .098), (-.087, .160), .037, RP)]
    cord = spl("cord", [(.104, .335, 0, .0085), (.128, .280, 0, .0085), (.124, .180, 0, .0085), (.108, .125, 0, .0085), (.070, .115, 0, .0085), (.052, .135, 0, .009)], RP)
    tail = seg("end", (.012, .035, .030), (.070, .012, .040), .009, RP)
    return ("Mass: a steam-bent wooden U with a bone point set in the short arm. Cut: the line hole at the top. Added: a barb on the bone, four cord lashings, a short leader loop. Not symmetric.",
            tags("fishhook", ["halibut hook", "wooden hook", "fishing hook", "bone hook"], "held", {"Wood": mat("cedar"), "Bone": mat("bone"), "Rope": mat("rope")}, scale=2),
            [L("Wood", [wd, eye], .5), L("Bone", [bone, barb], .45), L("Rope", [*ties, cord, tail], .9)])


def hook_iron():
    FE, FE2, RP = "#8d857b", "#9b9288", "#b99860"
    bend = spl("hook", [(.060, .350, 0, .0175), (.066, .280, 0, .018), (.084, .200, 0, .019), (.086, .130, 0, .020), (.060, .060, 0, .0205), (.010, .024, 0, .021), (-.044, .034, 0, .021),
                        (-.080, .075, 0, .020), (-.091, .130, 0, .019), (-.084, .185, 0, .015), (-.068, .235, 0, .0095)], FE)
    barb = spl("barb", [(-.086, .175, 0, .014), (-.064, .148, 0, .011), (-.050, .120, 0, .008)], FE)
    ring_ = grp("eye", [cyl("o", [.056, .382, 0], .040, .034, FE2, axis="z", round=.4), cyl("i", [.056, .382, 0], .018, .1, FE2, axis="z", mode="sub")])
    ties = [wrap("tie", (.064, .290), (.059, .342), .028, RP, .0145),
            spl("leader", [(.056, .378, 0, .0095), (.050, .415, 0, .0095), (.052, .480, 0, .0095)], RP), wrap("knot", (.050, .408), (.051, .440), .017, RP, .011)]
    return ("Mass: one bent iron rod, round in section, tapering to the point. Added: the barb, a forged eye ring, a cord lashing and a leader through the eye. Not symmetric.",
            tags("fishhook", ["iron hook", "fishing hook", "fish hook", "trade hook"], "held", {"Metal": mat("iron"), "Rope": mat("rope")}, scale=2),
            [L("Metal", [bend, barb, ring_], .4, .6), L("Rope", ties, .9)])


def trap_crab():
    W, W2, RP = "#b0814e", "#9c6f40", "#a58a58"
    Ln, H, Dp, r = .80, .34, .42, .015
    y0, y1, z = .030, .030+H, Dp/2
    rods = [row("top", (-Ln/2, y1, 0), (Ln/2, y1, 0), r, W, nz=6, sz=(Dp-.03)/5),
            row("bottom", (-Ln/2, y0, 0), (Ln/2, y0, 0), r, W2, nz=6, sz=(Dp-.03)/5),
            row("side_f", (-Ln/2, (y0+y1)/2, z), (Ln/2, (y0+y1)/2, z), r, W, ny=4, sy=H/5),
            row("side_b", (-Ln/2, (y0+y1)/2, -z), (Ln/2, (y0+y1)/2, -z), r, W, ny=4, sy=H/5)]
    def frame_at(n, x, c, out, wd, th):
        yy = (y0+y1)/2
        return grp(n, [box("o", [x, yy, 0], [wd, H+2*out, Dp+2*out], c, round=.12), box("i", [x, yy, 0], [wd+.1, H+2*out-2*th, Dp+2*out-2*th], c, mode="sub", round=.1)])
    hoops = [frame_at(f"hoop{i}", x, W2, .022, .030, .032) for i, x in enumerate((-.37, -.13, .13, .37))]
    binds = []
    for i, x in enumerate((-.37, -.13, .13, .37)):
        binds.append(grp(f"bind{i}", [box("k", [0, 0, 0], [.044, .040, .044], RP, round=.6, repeat=lin(1, 2, 2, 0, H+.012, Dp+.012))], at=[x, (y0+y1)/2, 0]))
        binds.append(grp(f"mid{i}", [box("k", [0, 0, 0], [.040, .032, .032], RP, round=.6, repeat=lin(1, 4, 2, 0, H/5, Dp+.018))], at=[x, (y0+y1)/2, 0]))
    # the funnel mouth: four rods leading in to a small inner frame; the far end is barred
    yy = (y0+y1)/2
    funnel = [seg(f"funnel{i}", (.385, yy+sy*H/2, sz*z), (.20, yy+sy*.070, sz*.090), r, W2) for i, (sy, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
    inner = grp("throat", [box("o", [.20, yy, 0], [.028, .175, .215], W, round=.15), box("i", [.20, yy, 0], [.2, .115, .155], W, mode="sub", round=.1)])
    end = [seg("end_bar", (-Ln/2+.015, yy, 0), (-Ln/2+.015, yy, z-.01), r, W, mirror="z"),
           row("end_up", (-Ln/2+.015, y0, 0), (-Ln/2+.015, y1, 0), r, W, nz=3, sz=.12)]
    bridle = spl("bridle", [(-.13, y1+.020, 0, .012), (-.09, y1+.085, 0, .012), (-.03, y1+.13, 0, .012), (.01, y1+.20, 0, .012), (.06, y1+.225, 0, .012), (.095, y1+.195, 0, .012)], RP)
    return ("Mass: an open box of round slats on four bent hoops. Added: cord bindings at the hoop crossings, a funnel of rods into a small inner frame at one end, a barred far end, a rope bridle on top. Symmetric front to back.",
            tags("trap", ["crab trap", "lobster pot", "slat trap", "fish cage", "crab pot"], "ground", {"Wood": wood(), "Rope": mat("rope")}),
            [L("Wood", [*rods, *hoops, *funnel, inner, *end], .7), L("Rope", [*binds, bridle], .9)])


def trap_fish():
    W, W2, RP, DK = "#b57f4c", "#a06c3e", "#8d5c34", "#6d4526"
    P = [(.185, -.60), (.212, -.52), (.262, -.34), (.288, -.10), (.284, .10), (.240, .32), (.165, .50), (.085, .60)]
    prof = smooth(P, 20)
    def radius(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return prof[-1][0] if y > 0 else prof[0][0]
    t = .020
    shell = grp("staves", [lathe("o", [0, 0, 0], prof, W), lathe("i", [0, 0, 0], [[r-t, y*1.04] for r, y in prof], W, mode="sub"),
                           turns("slot", box("s", [0, 0, 0], [.025, 1.04, .26], DK, round=.4), 30, .245, mode="sub")])
    hoops = []
    for i, y in enumerate((-.50, -.40, -.30, -.20, -.10, .0, .10, .20, .30, .40, .50)):
        r = radius(y); th = .009 if i % 3 else .013
        hoops.append(grp(f"hoop{i}", [cyl("o", [0, y, 0], r+.004, th*2, RP if i % 3 == 0 else W2, round=.5), cyl("i", [0, y, 0], r-t+.002, .1, W2, mode="sub")]))
    rim = grp("rim", [cyl("o", [0, -.585, 0], .212, .045, RP, round=.5), cyl("i", [0, -.585, 0], .170, .1, RP, mode="sub"),
                      turns("twist", box("n", [0, 0, 0], [.009, .07, .03], DK, rotate=[0, 0, 40]), 24, .213, at=[0, -.585, 0], mode="sub")])
    funnel = grp("funnel", [lathe("o", [0, 0, 0], [[.180, -.59], [.085, -.35]], W2), lathe("i", [0, 0, 0], [[.166, -.61], [.066, -.33]], W2, mode="sub"),
                            turns("slot", box("s", [0, 0, 0], [.018, .19, .2], DK), 16, .13, at=[0, -.47, 0], mode="sub")])
    cap = cyl("tail", [0, .600, 0], .092, .040, RP, round=.5)
    body = grp("trap", [shell, *hoops, rim, funnel, cap], at=[0, .292, 0], rotate=[0, 0, 90])
    return ("Mass: a long barrel basket of split staves, narrow at the far end. Cut: thirty slots between the staves. Added: woven hoops, a thick twisted mouth rim, an inner funnel cone and a knot closing the tail. Round about its length.",
            tags("trap", ["fish trap", "basket trap", "fish basket", "eel trap", "weir basket"], "ground", {"Wicker": mat("wicker")}),
            [L("Wicker", [body], .8)])


def adze_iron():
    W, FE, FE2, RP = "#b4733f", "#7d7b78", "#96938d", "#ad8a55"
    handle = spl("handle", [(-.085, .026, 0, .024), (-.062, .080, 0, .0215), (-.020, .140, 0, .022), (.000, .210, 0, .022), (.004, .280, 0, .024), (.020, .340, 0, .028), (.030, .400, 0, .029)], W)
    butt = seg("butt", (-.093, .012, 0), (-.077, .044, 0), .028, W, round=.3)
    crown = cyl("crown", [.034, .405, 0], .031, .038, "#a86c40", round=.35) | {"rotate": [0, 0, -12]}
    collar = grp("socket", [box("c", [.022, .362, 0], [.085, .070, .082], FE, round=.35, rotate=[0, 0, -18]),
                            box("lip", [.022, .362, 0], [.094, .016, .090], FE2, round=.5, rotate=[0, 0, -18])])
    blade = grp("blade", [box("b", [0, -.085, 0], [.100, .180, .026], FE, round=.06),
                          box("taper_l", [-.095, -.02, 0], [.09, .36, .1], FE, rotate=[0, 0, 9], mode="sub"),
                          box("taper_r", [.108, -.02, 0], [.09, .36, .1], FE, rotate=[0, 0, -9], mode="sub"),
                          box("edge", [0, -.182, .024], [.2, .06, .03], "#c3c4c4", rotate=[30, 0, 0], mode="sub")], at=[.055, .355, 0], rotate=[0, 0, 48])
    ties = [wrap("lash", (.052, .335), (.094, .304), .033, RP, .012), wrap("neck", (.008, .300), (.018, .335), .033, RP, .012)]
    return ("Mass: a curved wooden haft, a forged iron socket at the elbow and a broad flat blade flaring down from it. Cut: the edge bevel. Added: cord lashings, butt knob. Not symmetric in profile.",
            tags("adze", ["elbow adze", "carving adze", "iron adze", "woodworking tool"], "held", {"Wood": wood("lumber"), "Metal": mat("iron"), "Rope": mat("rope")}),
            [L("Wood", [handle, butt, crown], .55), L("Metal", [collar, blade], .5, .8), L("Rope", ties, .9)])


def adze_bone():
    BN, BN2, ST, HD, HD2 = "#eee0bd", "#d3c29b", "#7d8086", "#9a6b3e", "#b6884f"
    handle = spl("shaft", [(-.070, .040, 0, .025), (-.050, .095, 0, .0195), (-.022, .170, 0, .0185), (-.004, .250, 0, .022), (.000, .330, 0, .030), (.002, .385, 0, .032)], BN)
    knuckles = [ball("knob_a", [-.096, .030, 0], [.060, .058, .052], BN, blend=.014), ball("knob_b", [-.052, .022, 0], [.050, .046, .044], BN, blend=.014)]
    joint = grp("foot", [spl("neck", [(-.070, .040, 0, .025), (-.062, .062, 0, .022)], BN), *knuckles, ball("pit", [-.076, -.004, 0], [.022, .032, .2], BN2, mode="sub")])
    head = [ball("head", [-.012, .408, 0], [.066, .060, .056], BN), ball("head_b", [.028, .398, 0], [.052, .048, .048], BN)]
    wrap_ = grp("binding", [box("pad", [.012, .352, 0], [.098, .078, .080], HD, round=.55, rotate=[0, 0, -20]),
                            box("g", [.012, .352, 0], [.2, .006, .2], "#6d4826", mode="sub", rotate=[0, 0, 32])])
    ties = [wrap_, wrap("shaft_tie", (-.002, .272), (.001, .322), .037, HD2, .0125), wrap("blade_tie", (.044, .344), (.082, .318), .033, HD2, .0125)]
    crv = spl("stone", [(.048, .345, 0, .027), (.100, .312, 0, .028), (.138, .262, 0, .025), (.160, .205, 0, .017), (.170, .150, 0, .0095)], ST)
    blade = grp("blade", [crv, box("flat", [.1, .25, 0], [.4, .4, .032], ST, mode="intersect", blend=.006)])
    return ("Mass: a long bone with its knuckle ends as the haft, a rawhide-bound elbow and a curved ground-stone blade hooking down to a point. Cut: the knuckle notch, binding lines. Not symmetric in profile.",
            tags("adze", ["bone adze", "bone handled adze", "stone bladed adze", "carving tool"], "held", {"Bone": mat("bone"), "Leather": mat("rawhide"), "Stone": mat("slate")}),
            [L("Bone", [handle, joint, *head], .5), L("Leather", ties, .85), L("Stone", [blade], .4)])


def maul_stone():
    G, G2 = "#9a9d92", "#5d6059"
    block = [box("block", [0, .100, 0], [.215, .200, .185], G, round=.28)]
    for i, (p, r) in enumerate((((.150, .19, 0), (0, 0, 40)), ((-.152, .192, 0), (0, 0, -38)), ((.0, .200, .135), (40, 0, 0)), ((0, .196, -.132), (-38, 0, 0)), ((.146, .1, .125), (0, 45, 0)), ((-.147, .1, -.126), (0, 45, 0)))):
        block.append(box(f"chip{i}", list(p), [.075, .12, .3] if i < 2 else [.3, .075, .075] if i < 4 else [.07, .3, .07], G, rotate=list(r), mode="sub", round=.1))
    block.append(box("sole", [0, -.05, 0], [.5, .1, .5], G, mode="sub"))
    grip = lathe("grip", [0, 0, 0], smooth([(.086, .180), (.062, .215), (.048, .262), (.054, .305), (.078, .338), (.092, .366), (.084, .396), (.052, .416), (.002, .424)], 20), G, blend=.02)
    collar = grp("ring", [cyl("g", [0, .345, 0], .14, .008, G2), cyl("k", [0, .345, 0], .082, .1, G2, mode="sub")], mode="sub")
    carve = grp("carving", [grp("eye", [almond("o", [0, 0, 0], .032, .058, .03, G2, rotate=[0, 0, 90]), almond("i", [0, 0, 0], .019, .046, .05, G2, rotate=[0, 0, 90], mode="sub")], at=[0, .108, .092]),
                            ball("pupil", [0, .108, .093], [.030, .026, .016], G2),
                            box("brow", [0, .158, .092], [.135, .012, .03], G2, round=.5)], mode="sub")
    return ("Mass: a squared stone striking block, a waisted grip and a domed pommel, one piece of pecked stone. Cut: chipped arrises, a carved eye and brow on the face, a groove under the pommel. Stands on its striking face.",
            tags("maul", ["stone maul", "hand maul", "hammer stone", "stone hammer", "mallet"], "held", {"Stone": mat("granite")}, scale=2),
            [L("Stone", [*block, grip, carve, collar], .65)])


def pestle_stone():
    G, G2 = "#94968c", "#62655e"
    prof = smooth([(.040, .000), (.084, .014), (.094, .050), (.080, .100), (.058, .160), (.048, .240), (.046, .310), (.048, .370), (.068, .418), (.070, .446), (.050, .472), (.002, .484)], 22)
    body = lathe("body", [0, 0, 0], prof, G)
    cuts = [box("wear_a", [.135, .03, 0], [.08, .2, .3], G, rotate=[0, 0, -28], mode="sub", round=.2),
            box("wear_b", [-.08, -.028, .02], [.2, .05, .3], "#8d9087", rotate=[0, 0, -10], mode="sub", round=.2)]
    band = grp("band", [cyl("g", [0, .388, 0], .12, .009, G2), cyl("k", [0, .388, 0], .051, .1, G2, mode="sub")], mode="sub")
    return ("Mass: one ground stone turned as a solid of revolution: a heavy bulbous grinding end, a slim waist and a small flared knob. Cut: wear facets on the grinding end. Stands on its grinding end.",
            tags("pestle", ["stone pestle", "grinding stone", "pounder", "food grinder"], "held", {"Stone": mat("stone")}, scale=2),
            [L("Stone", [body, *cuts], .6)])


def chord(poly, ang, off):
    """Where the line at angle ang, `off` from the origin, crosses the closed outline: pairs of points."""
    d = (math.cos(math.radians(ang)), math.sin(math.radians(ang))); n = (-d[1], d[0]); ts = []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        fa, fb = a[0]*n[0]+a[1]*n[1]-off, b[0]*n[0]+b[1]*n[1]-off
        if (fa < 0) != (fb < 0):
            k = fa/(fa-fb); x, y = a[0]+k*(b[0]-a[0]), a[1]+k*(b[1]-a[1]); ts.append((x*d[0]+y*d[1], (x, y)))
    ts.sort()
    return [(ts[i][1], ts[i+1][1]) for i in range(0, len(ts)-1, 2)]
def lacing(n, poly, gap, c, r, ang=58):
    out = []
    for s in (ang, -ang):
        nx, ny = -math.sin(math.radians(s)), math.cos(math.radians(s))
        v = [x*nx+y*ny for x, y in poly]; o = min(v)+gap*.7
        while o < max(v)-gap*.3:
            for a, b in chord(poly, s, o):
                if math.dist(a, b) > .025: out.append(seg(f"{n}{len(out)}", (*a, 0), (*b, 0), r, c, round=0))
            o += gap
    return out
def snowshoe(half, bars, hw, gap):
    """One shoe in the x, y plane: `half` = the right side of the frame from toe (top) down."""
    WD, HIDE, LTH = "#c8924f", "#dcc798", "#6b4630"
    full = half+[(-x, y) for x, y in reversed(half) if x > 1e-6]
    frame_ = spl("frame", [(x, y, 0, .0185) for x, y in half], WD, mirror="x")
    def width(y):
        xs = []
        for (x0, y0), (x1, y1) in zip(half, half[1:]):
            if min(y0, y1) <= y <= max(y0, y1) and y0 != y1: xs.append(x0+(x1-x0)*(y-y0)/(y1-y0))
        return max(xs)
    cross = [box(f"bar{i}", [0, y, 0], [2*width(y)+.012, .036, .026], WD, round=.3) for i, y in enumerate(bars)]
    wraps = [box(f"lash{i}", [width(y), y, 0], [.052, .020, .046], HIDE, round=.5, mirror="x", repeat=lin(1, 2, 1, 0, .058, 0)) for i, y in enumerate(bars)]
    lace = lacing("l", full, gap, HIDE, .0075)
    lo, hi = bars
    # binding: the toe hole with its cords, a foot pad and two straps
    hole = box("toe_hole", [0, hi-.062, 0], [.100, .088, .2], HIDE, mode="sub")
    lace_grp = grp("lacing", [*lace, hole])
    toe_cord = [seg("toe_side", (.056, hi-.012, 0), (.056, hi-.115, 0), .010, HIDE, mirror="x"), seg("toe_low", (-hw, hi-.112, 0), (hw, hi-.112, 0), .010, HIDE),
                seg("heel_line", (-hw, hi-.205, 0), (hw, hi-.205, 0), .010, HIDE)]
    pad = [box("pad", [0, hi-.165, .012], [.105, .105, .016], LTH, round=.25),
           box("strap_a", [0, hi-.140, .022], [.180, .028, .018], "#7d5438", rotate=[0, 0, 12], round=.4),
           box("strap_b", [0, hi-.190, .022], [.175, .028, .018], "#7d5438", rotate=[0, 0, -10], round=.4)]
    return [frame_, *cross], [lace_grp, *toe_cord, *wraps], pad
def pair(half, bars, hw, gap, dx, lift):
    parts = snowshoe(half, bars, hw, gap)
    return [grp(f"pair{i}", p, at=[dx, lift, 0], mirror="x") for i, p in enumerate(parts)]


def snowshoe_tailed():
    half = [(0, 1.090), (.075, 1.070), (.130, 1.005), (.158, .900), (.160, .780), (.142, .660), (.108, .540), (.066, .420), (.030, .320), (.016, .250), (.016, .020)]
    w, h, p = pair(half, (.480, .880), .130, .060, .166, .0185-.020)
    return ("Mass: a pair of bent-wood teardrop frames ending in a long tail, each with two crossbars. Added: diagonal rawhide lacing, lashings at the bars, a foot pad and straps. Cut: the toe hole in the lacing. The two shoes mirror each other and touch.",
            tags("snowshoes", ["snow shoes", "tailed snowshoes", "winter shoes", "pair of snowshoes"], "ground",
                 {"Wood": wood("lumber"), "Rawhide": mat("rawhide"), "Leather": mat("leather")}),
            [L("Wood", [w], .55), L("Rawhide", [h], .8), L("Leather", [p], .8)])


def snowshoe_bearpaw():
    a, b, cy = .192, .385, .4035
    half = [(a*math.sin(t), cy+b*math.copysign(abs(math.cos(t))**.86, math.cos(t))) for t in [math.pi*i/12 for i in range(13)]]
    half = [(max(0, x), y) for x, y in half]
    w, h, p = pair(half, (.215, .590), .165, .064, .200, 0)
    return ("Mass: a pair of broad oval bent-wood frames without tails, each with two crossbars. Added: diagonal rawhide lacing, lashings at the bars, a foot pad and straps. Cut: the toe hole. The two shoes mirror each other and touch.",
            tags("snowshoes", ["bear paw snowshoes", "oval snowshoes", "snow shoes", "winter gear"], "ground",
                 {"Wood": wood("lumber"), "Rawhide": mat("rawhide"), "Leather": mat("leather")}),
            [L("Wood", [w], .55), L("Rawhide", [h], .8), L("Leather", [p], .8)])


TYPES = {"canoe_plain": "vehicles", "hat_cedar": "clothing", "headband_cedar": "clothing", "blanket_woven": "household", "blanket_button": "household",
         "copper_shield": "ceremonial", "vase_copper": "containers", "drum_hand": "instruments", "rattle_raven": "instruments", "rattle_bird": "instruments",
         "hook_halibut": "fishing", "hook_iron": "fishing", "trap_crab": "fishing", "trap_fish": "fishing", "adze_iron": "tools", "adze_bone": "tools",
         "maul_stone": "tools", "pestle_stone": "tools", "snowshoe_tailed": "travel", "snowshoe_bearpaw": "travel"}

def main(names):
    memo = ROOT / "_scratch/fn02/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in names:
        d = ROOT / "first_nations/props" / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))

if __name__ == "__main__":
    main(sys.argv[1:] or [t for t in TYPES if t in globals()])
