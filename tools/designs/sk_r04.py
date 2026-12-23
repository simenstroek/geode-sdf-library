"""scifi_kitbash trims, batch 04 reworked to the FORM RULES (r04). 1 m long in x, back on z = 0, facing +z. Rows use an even count centred on 0, so the ends
sit half a pitch from the joint and the rhythm runs on into the next copy. Run: python tools/designs/sk_r04.py [id ...]"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import box, cyl, grp, lin, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, bolt, clip_plate

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/trims"
X = 1.02  # cutters stop 1 cm past the ends; longer ones inflate the measured length past the gate

def bar(n, y, h, z0, z1, ch, c, w=1.0, **k):
    """Bar along x, section h x (z1-z0) centred on y, both front edges chamfered by ch."""
    s = ch*2**.5; d = z1-z0
    return grp(n, [box("body", [0, 0, z0+d/2], [w, h, d], c),
                   box("cham", [0, h/2, z1], [X, s, s], c, mode="sub", rotate=[45, 0, 0], mirror="y")], at=[0, y, 0], **k)

def rivet(n, at, r=.016, **k):
    return cyl(n, [at[0], at[1], at[2]+r*.25], r, r*1.1, STEEL, axis="z", round=.6, **k)

def flat_back(c):
    """Fillets between flush faces bulge past them: trim the mounting face (z = 0) and both tiling ends flat again."""
    return box("trim", [0, 0, .5], [1.0, 1.0, 1.0], c, mode="intersect")

def strip_riveted_raised():
    body = grp("strip", [bar("flange", 0, .36, 0, .028, .008, FRAME),
                         bar("crown", 0, .23, .02, .085, .045, HULL, blend=.01),
                         box("slot", [0, 0, .085], [.32, .09, .03], FRAME, mode="sub"),
                         flat_back(FRAME),
                         box("joint", [.27, 0, .05], [.008, .5, .12], DARK, mode="seam", blend=.008, mirror="x")])
    vent = grp("vent", [clip_plate("plate", .3, .072, .014, .016, HULL_L, at=(0, 0, .068)),
                        box("slit", [0, 0, .08], [.012, .042, .016], DARK, mode="sub", repeat=lin(6, sx=.028))])
    metal = [rivet("flange_rivet", [0, .148, .028], repeat=lin(8, sx=.125), mirror="y")]
    for x in (.235, .305):
        metal.append(rivet(f"crown_rivet_{int(x*1000)}", [x, .046, .085], .013, mirror="xy"))
    return ("Raised cover strip: covers the joint between two hull plates. A pressed strip, riveted flange and chamfered crown "
            "in one piece, split square across by two plate joints, with a louvred vent plate in a pocket; mounts flat on z = 0, "
            "tiles along x (flange rivets on a 0.125 pitch).",
            [L("Hull", [body, vent], .6, .4), L("Metal", metal, .4, .8)])

def strip_rivet_pair():
    rails = grp("rails", [box("web", [0, 0, .006], [1.0, .15, .012], FRAME),
                          grp("pair", [bar("rail", .085, .09, 0, .042, .014, HULL, mirror="y")], blend=.008),
                          flat_back(FRAME)])
    rubber = [cyl("conduit", [0, 0, .035], .025, 1.0, RUBBER, axis="x")]
    clamp = grp("clamp", [cyl("saddle", [0, 0, .035], .034, .04, HULL_L, axis="x", round=.08),
                          box("foot", [0, 0, .045], [.04, .112, .014], HULL_L, round=.2, blend=.01),
                          box("bore_floor", [0, 0, -.05], [.1, .2, .1], HULL_L, mode="sub")], repeat=lin(3, sx=1/3))
    metal = [grp("rivet", [cyl("washer", [0, 0, .045], .027, .008, HULL_L, axis="z", round=.15),
                           cyl("head", [0, 0, .052], .017, .016, STEEL, axis="z", round=.5)],
                 at=[0, .085, 0], repeat=lin(8, sx=.125), mirror="y")]
    return ("Twin rivet strips: two chamfered bars with washered rivets rolled in one piece with a thin web, carrying a conduit "
            "under three pressed saddle clamps; for stiffening a hull plate or framing a panel. Back flat on z = 0, tiles along x "
            "(0.125 pitch).",
            [L("Hull", [rails, clamp], .6, .4), L("Rubber", rubber, .9), L("Metal", metal, .4, .8)])

def channel(x=1.04):
    # rounded cutter: fillets the inner corners, the mouth on z = 0 stays crisp
    return box("channel", [0, 0, .03], [x, .17, .1], FRAME, mode="sub", round=.24)

def section(grow, c, ch=.065, name="section", **k):
    h, d = .29+2*grow, .15+grow
    return grp(name, [box("body", [0, 0, d/2], [1.0, h, d], c),
                      box("cham", [0, h/2, d], [X, ch*2**.5, ch*2**.5], c, mode="sub", rotate=[45, 0, 0], mirror="y")], **k)

def edge_cover_long():
    band = grp("band", [section(.014, HULL_L),
                        grp("ribs", [box("rib", [0, 0, .1], [.024, .44, .24], HULL_L, round=.3, repeat=lin(3, sx=.044))],
                            at=[.34, 0, 0], mode="intersect")], mirror="x", blend=.009)
    body = grp("cover", [section(0, HULL), band, channel(),
                         grp("pocket", [clip_plate("cut", .49, .13, .03, .028, HULL_D, at=(0, 0, .141))], mode="sub"),
                         flat_back(HULL),
                         box("end_line", [.427, 0, .1], [.008, .5, .3], DARK, mode="seam", blend=.007, mirror="x")])
    hatch = clip_plate("hatch", .466, .108, .017, .022, HULL, at=(0, 0, .139))
    latch = box("latch", [.11, .05, .159], [.05, .05, .018], HULL_D, mirror="x", round=.15)
    metal = [cyl("latch_bar", [.11, .062, .17], .009, .062, STEEL, axis="x", mirror="x"),
             bolt("hatch_bolt", [.198, .026, .156], .013, mirror="xy"), bolt("end_bolt", [.464, .045, .15], .014, mirror="xy")]
    return ("Edge cover: caps a hull edge. A cast C section with broad chamfers and three filleted ribs near each end, a latched "
            "hatch with 45 degree corners in a pocket, and a joint square across at each end. Its two lips sit on z = 0; tiles "
            "along x (ribs and bolts stay inside the ends).",
            [L("Hull", [body, hatch, latch], .55, .45), L("Metal", metal, .4, .8)])

def tab(n, grow, ytop, c, **k):
    """Hanging tongue with 45 degree clipped lower corners, 0.22 wide, from y = -0.045 to ytop."""
    w, y0, s = .23+grow, -.05-grow, .045*2**.5
    return grp(n, [box("tongue", [0, (ytop+y0)/2, .12], [w, ytop-y0, .3], c),
                   box("clip", [w/2, y0, .12], [s, s, .5], c, mode="sub", rotate=[0, 0, 45], mirror="x")], **k)

def edge_interlocked():
    body = grp("cover", [section(0, HULL), channel(),
                         grp("step_line", [box("upper", [0, .15, .1], [X, .26, .2], DARK), tab("tongue", 0, .1, DARK, at=[.25, 0, 0], mirror="x")],
                             mode="seam", blend=.008),
                         box("lower_joint", [0, -.1, .12], [.008, .244, .2], DARK, mode="seam", blend=.008)])
    caps = grp("caps", [section(.018, HULL_L, ch=.092), tab("outline", -.022, .25, HULL_L, at=[.25, 0, 0], mirror="x", mode="intersect"),
                        channel(),
                        box("step", [0, -.05, .17], [X, .1, .022], HULL_L, mode="sub", blend=.004)])
    metal = [bolt("tab_bolt", [.25, -.008, .157], .015, mirror="x"),
             bolt("low_bolt", [0, -.055, .15], .012, repeat=lin(2, sx=.09)),
             bolt("end_bolt", [.455, -.045, .15], .012, mirror="x")]
    return ("Interlocked edge trim: a cast C-section edge with two bolted caps hanging as tongues into the lower face, the joint "
            "stepping round them at 45 degrees. Lips on z = 0; tiles along x (tongues on a 0.5 pitch).",
            [L("Hull", [body, caps], .55, .45), L("Metal", metal, .4, .8)])

def strip_teeth():
    tooth = grp("tooth", [box("block", [0, 0, .052], [.038, .214, .083], HULL_L, round=.08),
                          box("cham", [0, .107, .0935], [.1, .045, .045], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="y"),
                          box("lead", [.019, 0, .0935], [.017, .3, .017], HULL_L, mode="sub", rotate=[0, 45, 0])],
                repeat=lin(16, sx=.0625), blend=.009)
    rack = grp("rack", [box("bed", [0, 0, .014], [1.0, .24, .028], FRAME),
                        box("recess", [0, 0, .028], [X, .2, .024], FRAME, mode="sub"),
                        tooth,
                        grp("rails", [bar("rail", .135, .06, 0, .08, .016, HULL, mirror="y")]),
                        cyl("sink", [0, .135, .08], .017, .018, FRAME, axis="z", mode="sub", repeat=lin(4, sx=.25), mirror="y"),
                        flat_back(FRAME)])
    screws = grp("screw", [cyl("head", [0, 0, .074], .0135, .008, STEEL, axis="z"),
                           box("slot", [0, 0, .079], [.02, .005, .006], DARK, mode="sub", rotate=[0, 0, 30])],
                 at=[0, .135, 0], repeat=lin(4, sx=.25), mirror="y")
    return ("Toothed strip: sixteen block teeth cast in one piece with their bed, between two machined rails held by countersunk "
            "screws; a drive track, heat sink or grip edge. Back flat on z = 0, tiles along x (teeth on a 0.0625 pitch).",
            [L("Hull", [rack], .6, .45), L("Metal", [screws], .45, .7)])

def seam_bolted_flange():
    gusset = grp("gusset", [box("rib", [0, .072, .065], [.022, .066, .09], HULL_L),
                            box("slope", [0, .155, .13], [.1, .2, .2], HULL_L, mode="sub", rotate=[36.87, 0, 0])],
                 repeat=lin(2, sx=.5), blend=.009)
    angle = grp("angle", [bar("leaf", .1, .16, 0, .03, .008, FRAME),
                          bar("web", .024, .036, 0, .125, .008, HULL, blend=.012),
                          gusset, flat_back(FRAME)], mirror="y")
    rubber = [box("gasket", [0, 0, .064], [1.0, .014, .128], RUBBER)]
    big = grp("wall_bolt", [cyl("washer", [0, 0, .034], .034, .01, HULL_L, axis="z", round=.15), bolt("b", [0, 0, .037], .024)],
              at=[0, .115, 0], repeat=lin(4, sx=.25), mirror="y")
    thru = grp("web_bolt", [cyl("washer", [0, .046, 0], .033, .008, HULL_L, round=.15), cyl("head", [0, .059, 0], .024, .022, STEEL, round=.2)],
               at=[0, 0, .08], repeat=lin(4, sx=.25), mirror="y")
    return ("Bolted flange joint: two welded angle flanges with gussets, back to back over a gasket, bolted through each other "
            "and down to the hull. Joins two hull sections; back flat on z = 0, tiles along x (bolts on a 0.25 pitch, gussets on 0.5).",
            [L("Hull", [angle], .6, .4), L("Rubber", rubber, .9), L("Metal", [big, thru], .4, .8)])

PARTS = [strip_riveted_raised, strip_rivet_pair, edge_cover_long, edge_interlocked, strip_teeth, seam_bolted_flange]

if __name__ == "__main__":
    for f in PARTS:
        if [a for a in sys.argv[1:] if a != "--same"] and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        d = ROOT / f.__name__ / "candidates"
        n = max((int(p.stem[1:]) for p in d.glob("c*.json")), default=0)
        n += 0 if "--same" in sys.argv else 1
        (d / f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__, f"c{n:02}")
