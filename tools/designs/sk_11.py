"""scifi_kitbash trims, batch 11. 1 m long in x, back on z = 0, facing +z. Repeats sit half a pitch from the ends.
Run: python tools/designs/sk_11.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import box, cyl, ball, grp, lin, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT, bolt

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/trims"
X = 1.02  # cutters stop 1 cm past the ends

def chamfers(y, z, c, ch):
    """45 degree cutter on the two long front edges of a section |y| wide, front at z."""
    return box("cham", [0, y, z], [X, ch*2**.5, ch*2**.5], c, mode="sub", rotate=[45, 0, 0], mirror="y")

def stadium(n, at, long, w, d, c, up=False, **k):
    """Round-ended slot or pad facing +z, long in x (up: in y)."""
    e = (long-w)/2
    return grp(n, [box("mid", [0, 0, 0], [w, 2*e, d] if up else [2*e, w, d], c),
                   cyl("end", [0, e, 0] if up else [e, 0, 0], w/2, d, c, axis="z", mirror="y" if up else "x")], at=at, **k)

def strip_riveted_flat():
    plate = grp("strap", [box("plate", [0, 0, .02], [1.0, .32, .04], HULL), chamfers(.16, .04, HULL, .012),
                          box("groove", [0, .072, .04], [X, .008, .012], DARK, mode="sub", mirror="y")])
    splice = grp("splice", [box("pad", [0, 0, .046], [.2, .128, .016], HULL_L),
                            box("clip", [.1, .064, .046], [.05, .05, .1], HULL_L, mode="sub", rotate=[0, 0, 45], mirror="xy")],
                 repeat=lin(2, sx=.5))
    metal = [grp("seat", [cyl("washer", [0, 0, .042], .033, .006, HULL_D, axis="z"), ball("dome", [0, 0, .043], [.05, .05, .036], STEEL)],
                 at=[0, .115, 0], repeat=lin(10, sx=.1), mirror="y"),
             grp("small", [ball("dome", [.065, .036, .054], [.022, .022, .018], STEEL, mirror="xy")], repeat=lin(2, sx=.5))]
    accent = [box("mark", [0, 0, .041], [.07, .018, .008], ACCENT)]
    return ("Riveted strap: a flat 0.32 strap with a row of big domed rivets along each edge and two clipped splice pads; "
            "straps a joint between hull plates. Back flat on z = 0, tiles along x (rivets on a 0.1 pitch, pads on 0.5).",
            [L("Hull", [plate, splice], .6, .4), L("Metal", metal, .4, .8), L("Accent", accent)])

def strip_puzzle():
    g, top = .006, .175
    cols = [(-.5, -.38, .05), (-.38, -.12, 0), (-.12, .12, -.05), (.12, .38, 0), (.38, .5, .05)]
    def plate(n, up, c):
        kids = []
        for i, (a, b, y) in enumerate(cols):
            y0, y1 = (y+g, top) if up else (-top, y-g)
            kids.append(box(f"col{i}", [(a+b)/2, (y0+y1)/2, .046], [b-a, y1-y0, .032], c))
        for x, y in ((.12, -.025), (.38, .025)):
            kids.append(box(f"riser{int(x*100)}", [x, y, .046], [2*g, .05+2*g, .1], DARK, mode="sub", mirror="x"))
        kids.append(box("butt", [.25, top/2 if up else -top/2, .046], [2*g, top, .1], DARK, mode="sub", mirror="x"))
        kids.append(chamfers(top, .062, c, .012))
        return grp(n, kids)
    frame = [box("backing", [0, 0, .017], [1.0, .33, .034], DARK)]
    keys = grp("key", [box("slot", [.25, .1, .062], [.058, .044, .02], DARK),
                       box("tab", [.25, .1, .066], [.046, .03, .018], STEEL)], mirror="x")
    keys2 = grp("key_low", [box("slot", [.25, -.1, .062], [.058, .044, .02], DARK),
                            box("tab", [.25, -.1, .066], [.046, .03, .018], STEEL)], mirror="x")
    metal = [keys, keys2, bolt("top_bolt", [.21, .13, .062], .012, mirror="x"), bolt("top_bolt2", [.29, .13, .062], .012, mirror="x"),
             bolt("low_bolt", [.21, -.13, .062], .012, mirror="x"), bolt("low_bolt2", [.29, -.13, .062], .012, mirror="x"),
             bolt("tongue_bolt", [0, -.012, .062], .014)]
    accent = [box("mark", [0, .12, .063], [.08, .018, .006], ACCENT)]
    return ("Interlocking plate strip: an upper and a lower row of flat plates locked by one stepped puzzle seam and butt joints "
            "bridged with key tabs, over a dark backing. Back flat on z = 0, tiles along x (the step pattern has a 1 m period).",
            [L("Hull", [plate("upper", True, HULL), plate("lower", False, HULL_L)], .6, .4), L("Frame", frame, .7, .4),
             L("Metal", metal, .4, .8), L("Accent", accent)])

def conduit_clamped():
    def hat(n, grow, w, c, **k):
        h, d, ch = .22+2*grow, .105+grow, .058+grow*.4
        return grp(n, [box("body", [0, 0, d/2], [w, h, d], c), chamfers(h/2, d, c, ch)], **k)
    flange = grp("flange", [box("plate", [0, 0, .011], [1.0, .31, .022], HULL_D), chamfers(.155, .022, HULL_D, .008)])
    cover = grp("cover", [hat("sec", 0, 1.0, HULL), box("line", [0, 0, .105], [X, .07, .03], DARK, mode="seam", blend=.006)])
    pitch = lin(3, sx=1/3)
    strap = grp("strap", [hat("band", .017, .064, HULL_L), box("rib_gap", [0, 0, .122], [.018, .4, .014], FRAME, mode="sub"),
                          box("foot", [0, .15, .019], [.078, .062, .038], HULL_L, mirror="y")], repeat=pitch)
    metal = [grp("foot_bolt", [bolt("b", [0, .157, .038], .017, mirror="y")], repeat=pitch),
             grp("cover_screw", [bolt("s", [0, 0, .105], .012)], at=[1/6, 0, 0], repeat=lin(2, sx=1/3))]
    accent = [box("mark", [-1/6, 0, .106], [.075, .03, .006], ACCENT)]
    return ("Clamped conduit cover: a flanged hat-section cover over a cable run, held by three bolted strap clamps. "
            "Back flat on z = 0, tiles along x (clamps on a 1/3 pitch).",
            [L("Hull", [flange, cover], .6, .4), L("Frame", [strap], .55, .45), L("Metal", metal, .4, .8), L("Accent", accent)])

def strip_segmented():
    def plate(n, c, x):
        return grp(n, [box("leaf", [0, 0, .022], [.115, .37, .02], c, round=.04),
                       grp("fold", [box("ridge", [0, 0, .05], [.115, .15, .06], c, round=.03),
                                    box("bend", [0, .075, .08], [.13, .06, .06], c, mode="sub", rotate=[45, 0, 0], mirror="y")]),
                       box("crease", [0, .024, .08], [.13, .007, .012], DARK, mode="sub", mirror="y")],
                   at=[x, 0, 0], repeat=lin(4, sx=.25))
    hull = [plate("plate_a", HULL, -.0625), plate("plate_b", HULL_L, .0625)]
    frame = [box("backing", [0, 0, .008], [1.0, .3, .016], DARK)]
    metal = [grp("leaf_bolt", [bolt("b", [0, .143, .032], .015, mirror="y")], repeat=lin(8, sx=.125)),
             grp("fold_pin", [cyl("pin", [.034, 0, .08], .009, .008, STEEL, axis="z", round=.3, mirror="x")], repeat=lin(8, sx=.125))]
    accent = [box("mark", [.0625, -.108, .033], [.06, .016, .006], ACCENT)]
    return ("Segmented folded strip: eight pressed plates side by side, each folded up into a raised middle and bolted top and "
            "bottom, with dark gaps between. Back flat on z = 0, tiles along x (0.125 pitch).",
            [L("Hull", hull, .55, .45), L("Frame", frame, .7, .4), L("Metal", metal, .4, .8), L("Accent", accent)])

def seam_gusseted():
    ys, z0, z1, hg = -.055, .028, .15, .19
    ang = math.degrees(math.atan2(hg, z1-z0))  # turn of the cutter about x
    s = .4; cy = ys+hg/2+math.cos(math.radians(ang))*s/2; cz = (z0+z1)/2+math.sin(math.radians(ang))*s/2
    wall = [grp("wall", [box("leaf", [0, .02, .014], [1.0, .36, z0], HULL_D),
                         box("cham_top", [0, .2, z0], [X, .014, .014], HULL_D, mode="sub", rotate=[45, 0, 0]),
                         box("cham_low", [0, -.16, z0], [X, .014, .014], HULL_D, mode="sub", rotate=[45, 0, 0])])]
    shelf = [grp(f"shelf{i}", [box("plate", [0, 0, z1/2+.008], [1.0, .03, z1+.016], c), chamfers(.015, z1+.016, c, .006)], at=[0, y, 0])
             for i, (y, c) in enumerate(((ys-.015, HULL), (ys-.053, HULL_D)))]
    rubber = [box("gasket", [0, ys-.034, .074], [1.0, .012, .148], RUBBER)]
    gusset = grp("cell", [grp("gusset", [box("web", [0, ys+hg/2, (z0+z1)/2], [.024, hg, z1-z0], HULL_L),
                                         box("slope", [0, cy, cz], [.1, s, s], HULL_L, mode="sub", rotate=[ang, 0, 0])],
                              at=[.072, 0, 0], mirror="x")], repeat=lin(3, sx=1/3))
    metal = [grp("wall_bolt", [cyl("washer", [0, .065, .033], .036, .01, HULL_L, axis="z", round=.15), bolt("b", [0, .065, .037], .025)], repeat=lin(3, sx=1/3)),
             grp("low_bolt", [bolt("b", [0, -.138, z0], .016)], repeat=lin(6, sx=1/6)),
             grp("shelf_bolt", [cyl("washer", [0, ys+.004, .095], .028, .008, HULL_L), cyl("head", [0, ys+.015, .095], .019, .018, STEEL, round=.2),
                                cyl("nut", [0, ys-.076, .095], .019, .018, STEEL, round=.2)], repeat=lin(3, sx=1/3))]
    return ("Gusseted flange: a wall leaf with a deep flange pair and gasket along it, stiffened by paired triangular gussets "
            "with a big bolt between each pair. Joins two hull sections; back flat on z = 0, tiles along x (1/3 pitch).",
            [L("Hull", [*shelf, gusset], .6, .4), L("Frame", wall, .65, .4), L("Rubber", rubber, .9), L("Metal", metal, .4, .8)])

def bumper_rounded():
    h, d, r = .26, .115, .055
    nose = grp("nose", [box("core", [0, 0, (d-r)/2], [1.0, h, d-r], HULL), box("face", [0, 0, d/2], [1.0, h-2*r, d], HULL),
                        cyl("roll", [0, h/2-r, d-r], r, 1.0, HULL, axis="x", mirror="y"),
                        box("groove", [0, .045, d], [X, .022, .05], DARK, mode="sub", mirror="y")])
    rubber = [box("insert", [0, .045, d-.022], [1.0, .012, .016], RUBBER, mirror="y")]
    frame = [box("mount", [0, 0, .011], [1.0, .32, .022], FRAME)]
    def band(n, grow, w, c, **k):
        hh, dd, rr = h+2*grow, d+grow, r+grow
        return grp(n, [box("core", [0, 0, (dd-rr)/2], [w, hh, dd-rr], c), box("face", [0, 0, dd/2], [w, hh-2*rr, dd], c),
                       cyl("roll", [0, hh/2-rr, dd-rr], rr, w, c, axis="x", mirror="y")], **k)
    splice = grp("splice", [band("sleeve", .009, .11, HULL_L), box("line", [.033, 0, .1], [.007, .5, .2], DARK, mode="sub", mirror="x")],
                 repeat=lin(2, sx=.5))
    metal = [grp("screw", [cyl("head", [0, 0, d+.009], .019, .012, STEEL, axis="z", round=.3),
                           box("slot", [0, 0, d+.016], [.03, .006, .008], DARK, mode="sub", rotate=[0, 0, 35])], repeat=lin(2, sx=.5)),
             grp("mount_bolt", [bolt("b", [0, .145, .022], .011, mirror="y")], repeat=lin(8, sx=.125))]
    accent = [box("mark", [0, 0, d+.001], [.1, .026, .006], ACCENT)]
    return ("Rounded bumper: a rounded rail on a mounting strip with two rubber-lined grooves and two splice sleeves with screws; "
            "guards a hull corner or flank. Back flat on z = 0, tiles along x (sleeves on a 0.5 pitch).",
            [L("Hull", [nose, splice], .55, .45), L("Frame", frame, .65, .4), L("Rubber", rubber, .9), L("Metal", metal, .4, .8), L("Accent", accent)])

def rail_notched():
    body = grp("channel", [box("web", [0, 0, .016], [1.0, .3, .032], HULL_D),
                           grp("lip", [box("bar", [0, .128, .045], [1.0, .064, .09], HULL), box("cham", [0, .16, .09], [X, .017, .017], HULL, mode="sub", rotate=[45, 0, 0])], mirror="y"),
                           grp("notch", [box("cut", [0, .1, .09], [.085, .072, .07], DARK)], mode="sub", repeat=lin(5, sx=.25), mirror="y")])
    pads = grp("eye", [stadium("rim", [0, 0, .035], .15, .09, .016, HULL_L), stadium("hole", [0, 0, .045], .11, .05, .08, DARK, mode="sub")],
               repeat=lin(4, sx=.25))
    metal = [grp("web_bolt", [bolt("b", [0, 0, .032], .018)], repeat=lin(2, sx=.5)),
             grp("floor_pin", [cyl("pin", [0, .12, .058], .011, .014, STEEL, axis="z", round=.3, mirror="y")], repeat=lin(2, sx=.5))]
    return ("Notched rail: a channel with two castellated lips and a web pierced by four rimmed oval slots; a tie-down or "
            "mounting track. Back flat on z = 0, tiles along x (0.25 pitch).",
            [L("Hull", [body, pads], .55, .45), L("Metal", metal, .4, .8)])

def rail_slotted():
    flange = grp("flange", [box("plate", [0, 0, .013], [1.0, .33, .026], FRAME), chamfers(.165, .026, FRAME, .008)])
    ch = grp("channel", [box("body", [0, 0, .045], [1.0, .22, .09], HULL), chamfers(.11, .09, HULL, .024),
                         grp("slots", [stadium("slot", [0, 0, .09], .14, .042, .12, DARK, up=True)], mode="sub", repeat=lin(10, sx=.1))])
    bars = [grp("lip", [box("bar", [0, .098, .08], [1.0, .012, .03], HULL_L)], mirror="y")]
    metal = [grp("bolt", [cyl("washer", [0, .139, .029], .022, .008, HULL_L, axis="z"), bolt("b", [0, .139, .032], .015)], repeat=lin(4, sx=.25), mirror="y")]
    return ("Slotted rail: a raised channel with ten upright round-ended slots on two bolted flanges; a vent or lashing rail. "
            "Back flat on z = 0, tiles along x (slots on a 0.1 pitch, bolts on 0.25).",
            [L("Frame", [flange], .65, .4), L("Hull", [ch, *bars], .55, .45), L("Metal", metal, .4, .8)])

PARTS = [strip_riveted_flat, strip_puzzle, conduit_clamped, strip_segmented, seam_gusseted, bumper_rounded, rail_notched, rail_slotted]

if __name__ == "__main__":
    for f in PARTS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        d = ROOT / f.__name__ / "candidates"
        (d / "c01.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
