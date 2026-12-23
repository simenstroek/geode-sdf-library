"""scifi_kitbash trims, batch R11: sk_11 reworked to the form rules. 1 m long in x, back on z = 0, facing +z. Repeats sit half a pitch from the ends.
Run: python tools/designs/sk_r11.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import box, cyl, ball, grp, lin, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, bolt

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
                          box("channel", [0, 0, .044], [X, .144, .04], HULL_D, mode="sub", blend=.006),
                          box("joint", [.3, 0, .03], [.6, .6, .2], DARK, mode="seam", blend=.006)])
    splice = grp("splice", [box("pad", [0, 0, .03], [.26, .128, .024], HULL_L),
                            box("clip", [.13, .064, .03], [.05, .05, .1], HULL_L, mode="sub", rotate=[0, 0, 45], mirror="xy")],
                 repeat=lin(2, sx=.5))
    metal = [grp("seat", [cyl("washer", [0, 0, .042], .033, .006, HULL_D, axis="z"), ball("dome", [0, 0, .043], [.05, .05, .036], STEEL)],
                 at=[0, .115, 0], repeat=lin(10, sx=.1), mirror="y"),
             grp("small", [ball("dome", [.09, .036, .042], [.022, .022, .018], STEEL, mirror="xy")], repeat=lin(2, sx=.5))]
    return ("Riveted strap: a flat 0.32 strap with a sunk middle channel, a row of big domed rivets on each land and two clipped "
            "splice plates sitting in the channel. Back flat on z = 0, tiles along x (rivets on a 0.1 pitch, plates on 0.5).",
            [L("Hull", [plate, splice], .6, .4), L("Metal", metal, .4, .8)])

def strip_puzzle():
    g, top = .006, .175
    cols = [(-.5, -.38, .05), (-.38, -.12, 0), (-.12, .12, -.05), (.12, .38, 0), (.38, .5, .05)]
    def plate(n, up, c):
        kids = []
        for i, (a, b, y) in enumerate(cols):
            y0, y1 = (y+g, top) if up else (-top, y-g)
            kids.append(box(f"col{i}", [(a+b)/2, (y0+y1)/2, .05 if up else .046], [b-a, y1-y0, .04 if up else .032], c))
        for x, y in ((.12, -.025), (.38, .025)):
            kids.append(box(f"riser{int(x*100)}", [x, y, .046], [2*g, .05+2*g, .1], DARK, mode="sub", mirror="x"))
        kids.append(box("butt", [.25, top/2 if up else -top/2, .046], [2*g, top, .1], DARK, mode="sub", mirror="x"))
        kids.append(chamfers(top, .07 if up else .062, c, .012))
        kids.append(box("pocket", [.25, .1 if up else -.1, .078 if up else .07], [.07, .048, .036], HULL_D, mode="sub", mirror="x"))
        return grp(n, kids)
    frame = [box("backing", [0, 0, .017], [1.0, .33, .034], DARK)]
    keys = box("key", [.25, .1, .066], [.056, .034, .016], STEEL, mirror="x", round=.25)
    keys2 = box("key_low", [.25, -.1, .058], [.056, .034, .016], STEEL, mirror="x", round=.25)
    metal = [keys, keys2, bolt("top_bolt", [.21, .13, .07], .012, mirror="x"), bolt("top_bolt2", [.29, .13, .07], .012, mirror="x"),
             bolt("low_bolt", [.21, -.13, .062], .012, mirror="x"), bolt("low_bolt2", [.29, -.13, .062], .012, mirror="x"),
             bolt("tongue_bolt", [0, -.012, .07], .014)]
    return ("Interlocking plate strip: an upper and a lower row of flat plates locked by one stepped puzzle seam and butt joints "
            "bridged with key tabs, over a dark backing. Back flat on z = 0, tiles along x (the step pattern has a 1 m period).",
            [L("Hull", [plate("upper", True, HULL), plate("lower", False, HULL)], .6, .4), L("Frame", frame, .7, .4),
             L("Metal", metal, .4, .8)])

def conduit_clamped():
    trough = grp("trough", [box("floor", [0, 0, .011], [1.0, .31, .022], HULL),
                            grp("wall", [box("bar", [0, .083, .036], [1.0, .056, .072], HULL)], mirror="y", blend=.01),
                            chamfers(.111, .072, HULL, .026), chamfers(.155, .022, HULL, .008),
                            box("joint", [0, 0, .05], [1/3, .6, .2], DARK, mode="seam", blend=.006)])
    pipe = [cyl("pipe", [0, 0, .066], .046, 1.0, FRAME, axis="x")]
    pitch = lin(3, sx=1/3)
    strap = grp("strap", [box("saddle", [0, 0, .043], [.07, .246, .086], HULL_L), chamfers(.123, .086, HULL_L, .03),
                          cyl("hoop", [0, 0, .066], .062, .07, HULL_L, axis="x", blend=.008),
                          box("block", [0, 0, .132], [.05, .056, .026], HULL_L, blend=.005),
                          box("foot", [0, .146, .019], [.078, .07, .038], HULL_L, mirror="y", blend=.008)], repeat=pitch)
    metal = [grp("foot_bolt", [bolt("b", [0, .157, .038], .017, mirror="y")], repeat=pitch),
             grp("block_bolt", [bolt("s", [0, 0, .145], .018)], repeat=pitch)]
    return ("Clamped conduit: a round cable pipe lying in an open chamfered channel, held by three solid saddle clamps with a "
            "bolt block on top. Back flat on z = 0, tiles along x (clamps on a 1/3 pitch).",
            [L("Hull", [trough, strap], .6, .4), L("Frame", pipe, .55, .45), L("Metal", metal, .4, .8)])

def strip_segmented():
    def plate(n, c, x, up=0, rep=8):
        return grp(n, [box("leaf", [0, 0, .022], [.115, .37, .02], c, round=.04),
                       grp("fold", [box("ridge", [0, 0, .05], [.115, .15, .06], c, round=.03),
                                    box("bend", [0, .075, .08], [.118, .06, .06], c, mode="sub", rotate=[45, 0, 0], mirror="y")], blend=.008),
                       box("line", [0, 0, .03], [.3, .22, .2], DARK, mode="seam", blend=.005)],
                   at=[x, 0, up], repeat=lin(rep, sx=1/rep))
    hull = [plate("plates", HULL, 0), plate("raised", HULL, .0625, .018, 2)]
    frame = [box("backing", [0, 0, .008], [1.0, .3, .016], DARK)]
    pins = lambda n, z: cyl(n, [.03, 0, z], .017, .014, STEEL, axis="z", round=.3, mirror="x")
    metal = [grp("leaf_bolt", [bolt("b", [0, .143, .032], .015, mirror="y")], repeat=lin(8, sx=.125)),
             grp("fold_pin", [pins("pin", .082)], repeat=lin(8, sx=.125)),
             grp("top", [cyl("b", [0, .143, .05], .018, .016, STEEL, axis="z", round=.3, mirror="y"), pins("pin", .1)], at=[.0625, 0, 0], repeat=lin(2, sx=.5))]
    return ("Segmented folded strip: eight pressed plates side by side, each folded up into a raised middle, every fourth one "
            "standing higher, bolted and pinned over a dark backing. Back flat on z = 0, tiles along x (0.125 pitch, raised on 0.5).",
            [L("Hull", hull, .55, .45), L("Frame", frame, .7, .4), L("Metal", metal, .4, .8)])

def seam_gusseted():
    ys, z0, z1, hg = -.055, .028, .15, .19
    ang = math.degrees(math.atan2(hg, z1-z0))  # turn of the cutter about x
    s = .4; cy = ys+hg/2+math.cos(math.radians(ang))*s/2; cz = (z0+z1)/2+math.sin(math.radians(ang))*s/2
    wall = grp("wall", [box("leaf", [0, .02, .014], [1.0, .36, z0], HULL),
                        box("cham_top", [0, .2, z0], [X, .014, .014], HULL, mode="sub", rotate=[45, 0, 0]),
                        box("cham_low", [0, -.16, z0], [X, .014, .014], HULL, mode="sub", rotate=[45, 0, 0]),
                        box("line", [0, -.1, 0], [1.2, .52, .2], DARK, mode="seam", blend=.006)])
    shelf = [grp(f"shelf{i}", [box("plate", [0, 0, z1/2+.008], [1.0, .03, z1+.016], HULL), chamfers(.015, z1+.016, HULL, .006)],
                 at=[0, y, 0], blend=.009) for i, y in enumerate((ys-.015, ys-.053))]
    rubber = [box("gasket", [0, ys-.034, .074], [1.0, .012, .148], RUBBER)]
    gusset = grp("cell", [grp("gusset", [box("web", [0, ys+(hg-.012)/2, (z0-.012+z1)/2], [.024, hg+.012, z1-z0+.012], HULL),
                                         box("slope", [0, cy, cz], [.1, s, s], HULL, mode="sub", rotate=[ang, 0, 0]),
                                         cyl("hole", [0, ys+.047, z0+.043], .028, .1, HULL_D, axis="x", mode="sub")],
                              at=[.072, 0, 0], mirror="x")], repeat=lin(3, sx=1/3), blend=.009)
    metal = [grp("wall_bolt", [cyl("washer", [0, .065, .033], .036, .01, HULL_L, axis="z", round=.15), bolt("b", [0, .065, .037], .025)], repeat=lin(3, sx=1/3)),
             grp("low_bolt", [bolt("b", [0, -.138, z0], .016)], repeat=lin(6, sx=1/6)),
             grp("shelf_bolt", [cyl("washer", [0, ys+.004, .095], .028, .008, HULL_L), cyl("head", [0, ys+.015, .095], .019, .018, STEEL, round=.2),
                                cyl("nut", [0, ys-.076, .095], .019, .018, STEEL, round=.2)], repeat=lin(3, sx=1/3))]
    return ("Gusseted flange: a wall leaf with a deep flange pair and gasket along it, stiffened by paired triangular gussets "
            "with a big bolt between each pair. Joins two hull sections; back flat on z = 0, tiles along x (1/3 pitch).",
            [L("Hull", [wall, *shelf, gusset], .6, .4), L("Rubber", rubber, .9), L("Metal", metal, .4, .8)])

def bumper_rounded():
    h, d, r = .26, .115, .055
    nose = grp("nose", [box("core", [0, 0, (d-r)/2], [1.0, h, d-r], HULL), box("face", [0, 0, d/2], [1.0, h-2*r, d], HULL),
                        cyl("roll", [0, h/2-r, d-r], r, 1.0, HULL, axis="x", mirror="y"),
                        box("seat", [0, 0, d], [X, .136, .05], HULL_D, mode="sub"),
                        box("mount", [0, 0, .011], [1.0, .32, .022], HULL, blend=.01),
                        box("line", [0, 0, .1], [1.2, .192, .2], DARK, mode="seam", blend=.006)])
    rubber = [box("pad", [0, 0, d-.012], [1.0, .136, .034], RUBBER, round=0),
              box("tread", [0, .023, d+.005], [X, .01, .014], DARK, mode="sub", mirror="y")]
    def band(n, grow, w, c, **k):
        hh, dd, rr = h+2*grow, d+grow, r+grow
        return grp(n, [box("core", [0, 0, (dd-rr)/2], [w, hh, dd-rr], c), box("face", [0, 0, dd/2], [w, hh-2*rr, dd], c),
                       cyl("roll", [0, hh/2-rr, dd-rr], rr, w, c, axis="x", mirror="y")], **k)
    splice = grp("splice", [band("sleeve", .012, .11, HULL_L), box("line", [.033, 0, .1], [.007, .5, .2], DARK, mode="sub", mirror="x")],
                 repeat=lin(2, sx=.5))
    metal = [grp("screw", [cyl("head", [0, 0, d+.012], .019, .012, STEEL, axis="z", round=.3),
                           box("slot", [0, 0, d+.019], [.03, .006, .008], DARK, mode="sub", rotate=[0, 0, 35])], repeat=lin(2, sx=.5)),
             grp("mount_bolt", [bolt("b", [0, .145, .022], .011, mirror="y")], repeat=lin(8, sx=.125))]
    return ("Rounded bumper: a thick rubber pad between two rounded metal bands on a mounting strip, clamped by two splice "
            "sleeves with screws; guards a hull corner or flank. Back flat on z = 0, tiles along x (sleeves on a 0.5 pitch).",
            [L("Hull", [nose, splice], .55, .45), L("Rubber", rubber, .9), L("Metal", metal, .4, .8)])

def rail_notched():
    body = grp("channel", [box("web", [0, 0, .016], [1.0, .3, .032], HULL),
                           grp("lip", [box("bar", [0, .128, .045], [1.0, .064, .09], HULL), box("cham", [0, .16, .09], [X, .017, .017], HULL, mode="sub", rotate=[45, 0, 0])], mirror="y", blend=.01),
                           grp("notch", [box("cut", [0, .11, .09], [.085, .104, .12], HULL_D)], mode="sub", repeat=lin(5, sx=.25), mirror="y"),
                           grp("eye", [stadium("hole", [0, 0, .02], .14, .066, .1, HULL_L)], mode="sub", blend=.012, chamfer=True,
                               repeat=lin(4, sx=.25)),
                           box("joint", [.3, 0, .05], [.6, .6, .4], DARK, mode="seam", blend=.006)])
    metal = [grp("web_bolt", [bolt("b", [0, 0, .032], .018)], repeat=lin(2, sx=.5)),
             grp("floor_pin", [cyl("pin", [0, .12, .034], .014, .014, STEEL, axis="z", round=.3, mirror="y")], repeat=lin(2, sx=.5))]
    return ("Notched rail: a channel with two deeply castellated lips and a web cut through by four bevelled oval slots; a tie-down "
            "or mounting track. Back flat on z = 0, tiles along x (0.25 pitch).",
            [L("Hull", [body], .55, .45), L("Metal", metal, .4, .8)])

def rail_slotted():
    flange = grp("flange", [box("plate", [0, 0, .013], [1.0, .33, .026], HULL), chamfers(.165, .026, HULL, .008)])
    ch = grp("channel", [box("body", [0, 0, .045], [1.0, .22, .09], HULL), chamfers(.11, .09, HULL, .024)], blend=.009)
    lip = box("lip", [0, .094, .09], [1.0, .026, .056], HULL, blend=.005)
    slots = grp("slots", [stadium("slot", [0, 0, .06], .14, .046, .2, HULL_D, up=True)], mode="sub", repeat=lin(10, sx=.1))
    back = [box("back", [0, 0, .006], [1.0, .18, .01], DARK)]
    metal = [grp("bolt", [cyl("washer", [0, .139, .029], .022, .008, HULL_L, axis="z"), bolt("b", [0, .139, .032], .015)], repeat=lin(4, sx=.25), mirror="y")]
    return ("Slotted rail: a raised channel with ten upright round-ended slots cut through to a dark back, a raised lip along its "
            "top edge, on two bolted flanges; a vent or lashing rail. Back flat on z = 0, tiles along x (slots on 0.1, bolts on 0.25).",
            [L("Hull", [grp("rail", [flange, ch, lip, slots, box("joint", [.3, 0, .05], [.6, .6, .4], DARK, mode="seam", blend=.006)])], .55, .45), L("Frame", back, .65, .4), L("Metal", metal, .4, .8)])

PARTS = [strip_riveted_flat, strip_puzzle, conduit_clamped, strip_segmented, seam_gusseted, bumper_rounded, rail_notched, rail_slotted]

if __name__ == "__main__":
    for f in PARTS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        d = ROOT / f.__name__ / "candidates"
        n = 1 + max(int(c.stem[1:]) for c in d.glob("c*.json"))
        print(f.__name__, f"c{n:02}")
        (d / f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
