"""scifi_kitbash trims, batch 04. 1 m long in x, back on z = 0, facing +z. Rows use an even count centred on 0, so the ends
sit half a pitch from the joint and the rhythm runs on into the next copy. Run: python tools/designs/sk_04.py [id ...]"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import box, cyl, grp, lin, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT, bolt

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/trims"
X = 1.02  # cutters stop 1 cm past the ends; longer ones inflate the measured length past the gate

def bar(n, y, h, z0, z1, ch, c, w=1.0, **k):
    """Bar along x, section h x (z1-z0) centred on y, both front edges chamfered by ch."""
    s = ch*2**.5; d = z1-z0
    return grp(n, [box("body", [0, 0, z0+d/2], [w, h, d], c),
                   box("cham", [0, h/2, z1], [X, s, s], c, mode="sub", rotate=[45, 0, 0], mirror="y")], at=[0, y, 0], **k)

def rivet(n, at, r=.016, **k):
    return cyl(n, [at[0], at[1], at[2]+r*.25], r, r*1.1, STEEL, axis="z", round=.6, **k)

def strip_riveted_raised():
    crown = lambda n, x0, x1, c: grp(n, [bar("sec", 0, .23, .02, .085, .045, c, w=x1-x0)], at=[(x0+x1)/2, 0, 0])
    hull = [bar("flange", 0, .36, 0, .028, .008, FRAME),
            crown("crown", -.27, .5, HULL), crown("crown_end", -.5, -.27, HULL_D),
            box("joint", [.27, 0, .05], [.008, .5, .09], DARK, mode="sub", mirror="x"),
            box("slot", [0, 0, .085], [.3, .085, .04], FRAME, mode="sub"),
            grp("vent", [box("plate", [0, 0, .071], [.27, .062, .016], HULL_L),
                         box("slit", [-.055, 0, .079], [.012, .04, .012], DARK, mode="sub", repeat=lin(5, sx=.026))])]
    metal = [rivet("flange_rivet", [0, .148, .028], repeat=lin(8, sx=.125), mirror="y")]
    for x in (.235, .305):
        metal.append(rivet(f"crown_rivet_{int(x*1000)}", [x, .046, .085], .013, mirror="xy"))
    accent = [box("mark", [.09, 0, .08], [.045, .036, .006], ACCENT)]
    return ("Raised cover strip: covers the joint between two hull plates. A riveted base flange carries a chamfered crown split "
            "by two plate joints; mounts flat on z = 0, tiles along x (flange rivets on a 0.125 pitch).",
            [L("Hull", hull, .6, .4), L("Metal", metal, .4, .8), L("Accent", accent)])

def strip_rivet_pair():
    hull = [bar("rail", .085, .09, 0, .042, .014, HULL, mirror="y")]
    frame = [box("backing", [0, 0, .006], [1.0, .15, .012], FRAME)]
    rubber = [cyl("conduit", [0, 0, .035], .025, 1.0, RUBBER, axis="x")]
    hull.append(grp("clamp", [box("strap", [0, 0, .033], [.04, .092, .066], HULL_L),
                              box("cham", [0, .046, .066], [.1, .03, .03], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="y")],
                    repeat=lin(3, sx=1/3)))
    metal = [grp("rivet", [cyl("washer", [0, 0, .045], .027, .008, HULL_L, axis="z", round=.15),
                           cyl("head", [0, 0, .052], .017, .016, STEEL, axis="z", round=.5)],
                 at=[0, .085, 0], repeat=lin(8, sx=.125), mirror="y")]
    return ("Twin rivet strips: two slim chamfered bars with washered rivets, held on a thin recessed backing so they place as one "
            "part; for stiffening a hull plate or framing a panel. Back flat on z = 0, tiles along x (0.125 pitch).",
            [L("Hull", hull, .6, .4), L("Frame", frame, .7, .4), L("Rubber", rubber, .9), L("Metal", metal, .4, .8)])

def cover(grow, c, w=1.0, name="profile", ch=.065):
    """Edge-cover section: C channel, open to the back, two front edges broadly chamfered."""
    h, d = .29+2*grow, .15+grow
    return grp(name, [box("body", [0, 0, d/2], [w, h, d], c),
                      box("cham", [0, h/2, d], [X, ch*2**.5, ch*2**.5], c, mode="sub", rotate=[45, 0, 0], mirror="y"),
                      box("channel", [0, 0, .03], [X, .17, .1], FRAME, mode="sub")])

def edge_cover_long():
    hull = [cover(0, HULL),
            box("panel", [0, 0, .15], [.48, .12, .03], DARK, mode="seam", blend=.007),
            box("plate", [0, 0, .15], [.46, .104, .012], HULL_L),
            box("end_line", [.422, 0, .15], [.008, .32, .03], DARK, mode="seam", blend=.006, mirror="x")]
    band = grp("band", [cover(.014, HULL_L),
                        grp("ribs", [box("rib", [0, 0, .1], [.021, .44, .24], HULL_L, repeat=lin(3, sx=.042))], at=[.34, 0, 0], mode="intersect"),
                        box("bev_front", [.34, 0, .164], [.011, .5, .011], HULL_L, mode="sub", rotate=[0, 45, 0], repeat=lin(6, sx=.021)),
                        box("bev_top", [.34, .159, .08], [.011, .011, .3], HULL_L, mode="sub", rotate=[0, 0, 45], repeat=lin(6, sx=.021), mirror="y")], mirror="x")
    frame = [band]
    feet = grp("foot", [box("pad", [0, 0, .042], [.07, .18, .084], HULL_D),
                        ], at=[.28, 0, 0], mirror="x")
    frame.append(feet)
    hull.append(box("latch", [.11, .05, .159], [.05, .05, .018], HULL_D, mirror="x", round=.15))
    metal = [cyl("latch_bar", [.11, .062, .17], .009, .062, STEEL, axis="x", mirror="x"),
             bolt("panel_bolt", [.205, .03, .155], .013, mirror="xy"), bolt("end_bolt", [.458, .045, .15], .015, mirror="xy")]
    accent = [box("mark", [0, -.03, .158], [.09, .016, .007], ACCENT)]
    return ("Edge cover: caps a hull edge. A C section with broad chamfers, a panel line and bolts in the middle and a three-rib "
            "band near each end. Its two lips sit on z = 0; tiles along x (bands and bolts stay inside the ends).",
            [L("Hull", hull, .55, .45), L("Frame", frame, .5, .5), L("Metal", metal, .4, .8), L("Accent", accent)])

def tab(n, grow, ytop, c, **k):
    """Hanging tongue with 45 degree clipped lower corners, 0.22 wide, from y = -0.045 to ytop."""
    w, y0, s = .23+grow, -.05-grow, .045*2**.5
    return grp(n, [box("tongue", [0, (ytop+y0)/2, .12], [w, ytop-y0, .3], c),
                   box("clip", [w/2, y0, .12], [s, s, .5], c, mode="sub", rotate=[0, 0, 45], mirror="x")], **k)

def edge_interlocked():
    hull = [cover(0, HULL),
            grp("step_line", [box("upper", [0, .15, .1], [X, .26, .2], DARK), tab("tongue", 0, .1, DARK, at=[.25, 0, 0], mirror="x")],
                mode="seam", blend=.007),
            grp("cap_gap", [tab("side", 0, .25, DARK, at=[.25, 0, 0], mirror="x")], mode="seam", blend=.009),
            box("lower_joint", [0, -.12, .12], [.008, .2, .2], DARK, mode="sub")]
    caps = grp("caps", [cover(.018, HULL_L, ch=.092), tab("outline", -.022, .25, HULL_L, at=[.25, 0, 0], mirror="x", mode="intersect"),
                        box("step", [0, -.05, .17], [X, .1, .022], HULL, mode="sub")])
    metal = [bolt("tab_bolt", [.25, -.008, .157], .015, mirror="x"),
             bolt("low_bolt", [0, -.055, .15], .012, repeat=lin(2, sx=.09)),
             bolt("end_bolt", [.455, -.045, .15], .012, mirror="x")]
    return ("Interlocked edge trim: a chamfered C-section edge whose raised upper caps hang as tongues into the lower plate, "
            "joined by a stepped seam. Lips on z = 0; tiles along x (tongues on a 0.5 pitch).",
            [L("Hull", hull, .55, .45), L("Frame", [caps], .5, .5), L("Metal", metal, .4, .8)])

def strip_teeth():
    hull = [bar("rail", .135, .06, 0, .08, .016, HULL, mirror="y"),
            cyl("sink", [0, .135, .08], .017, .018, FRAME, axis="z", mode="sub", repeat=lin(4, sx=.25), mirror="y")]
    frame = [box("bed", [0, 0, .014], [1.0, .24, .028], FRAME),
             box("recess", [0, 0, .028], [X, .2, .024], DARK, mode="sub")]
    tooth = grp("tooth", [box("block", [0, 0, .052], [.038, .214, .083], HULL_L, round=.04),
                          box("cham", [0, .107, .0935], [.1, .045, .045], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="y"),
                          box("wear", [.019, 0, .0935], [.017, .3, .017], STEEL, mode="sub", rotate=[0, 45, 0])],
                repeat=lin(16, sx=.0625))
    screws = grp("screw", [cyl("head", [0, 0, .074], .0135, .008, STEEL, axis="z"),
                           box("slot", [0, 0, .079], [.02, .005, .006], DARK, mode="sub", rotate=[0, 0, 30])],
                 at=[0, .135, 0], repeat=lin(4, sx=.25), mirror="y")
    return ("Toothed strip: a rack of sixteen worn block teeth over a dark recess between two chamfered rails held by countersunk "
            "screws; a drive track, heat sink or grip edge. Back flat on z = 0, tiles along x (teeth on a 0.0625 pitch).",
            [L("Hull", hull, .55, .45), L("Frame", frame, .7, .4), L("Metal", [tooth, screws], .45, .7)])

def seam_bolted_flange():
    hull = [bar("leaf", .1, .16, 0, .03, .008, FRAME, mirror="y"),
            bar("web", .024, .036, 0, .125, .008, HULL, mirror="y")]
    hull.append(grp("gusset", [box("rib", [0, .072, .065], [.022, .066, .09], HULL_L),
                               box("slope", [0, .155, .13], [.1, .2, .2], HULL_L, mode="sub", rotate=[36.87, 0, 0])],
                    repeat=lin(2, sx=.5), mirror="y"))
    rubber = [box("gasket", [0, 0, .064], [1.0, .014, .128], RUBBER)]
    big = grp("wall_bolt", [cyl("washer", [0, 0, .034], .034, .01, HULL_L, axis="z", round=.15), bolt("b", [0, 0, .037], .024)],
              at=[0, .115, 0], repeat=lin(4, sx=.25), mirror="y")
    thru = grp("web_bolt", [cyl("washer", [0, .046, 0], .033, .008, HULL_L, round=.15), cyl("head", [0, .059, 0], .024, .022, STEEL, round=.2)],
               at=[0, 0, .08], repeat=lin(4, sx=.25), mirror="y")
    return ("Bolted flange joint: two angle flanges back to back over a dark gasket, bolted through each other and down to the "
            "hull. Joins two hull sections; back flat on z = 0, tiles along x (bolts on a 0.25 pitch, gussets on 0.5).",
            [L("Hull", hull, .6, .4), L("Rubber", rubber, .9), L("Metal", [big, thru], .4, .8)])

PARTS = [strip_riveted_raised, strip_rivet_pair, edge_cover_long, edge_interlocked, strip_teeth, seam_bolted_flange]

if __name__ == "__main__":
    for f in PARTS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        d = ROOT / f.__name__ / "candidates"
        (d / "c02.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
