"""Batch 19, scifi_kitbash pipes. Usage: python tools/designs/sk_19.py [type ...]  (writes the next candidate of each type)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, lathe, grp, lin, rad, L
from scifi_kit import *

PIPES = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/pipes"
# batch 17's standard (top of sk_17.py): main pipe radius, flange radius and thickness; scifi_kit.flange gives 8 bolts on 0.218
R, FR, FT = .08, .136, .04
AX = FR   # pipe axis height: the part rests on its flanges

TURN = {"+x": [0, 90, 0], "-x": [0, -90, 0], "+y": [-90, 0, 0], "-y": [90, 0, 0], "+z": [0, 0, 0], "-z": [0, 180, 0]}
def vec(d): return [(1 if d[0] == "+" else -1)*(a == d[1]) for a in "xyz"]


def port(n, end, d):
    """Open end of the main pipe: flange 0.272 x 0.04, mating face at `end` facing d, completely flat (bore and 8 sunk holes on a
    0.218 circle only), nuts on the back, pipe side."""
    return grp(n, [grp("fl", [cyl("disc", [0, 0, FT/2], FR, FT, HULL_L, axis="z", round=.15),
                              cyl("bore", [0, 0, FT/2], .8*R, FT*3, DARK, axis="z", mode="sub"),
                              grp("holes", [cyl("hole", [0, 0, FT], .015, .03, DARK, axis="z")], repeat=rad(8, .109, "z"), mode="sub"),
                              grp("nuts", [cyl("nut", [0, 0, -.01], .0136, .024, STEEL, axis="z", round=.2)], repeat=rad(8, .109, "z")),
                              cyl("dark", [0, 0, .005], .8*R+.004, .01, DARK, axis="z")], rotate=TURN[d])],
               at=[e-FT*a for e, a in zip(end, vec(d))])


def xc(n, x0, x1, r, c, y=AX, z=0, **k): return cyl(n, [(x0+x1)/2, y, z], r, x1-x0, c, axis="x", **k)
def ring_x(n, count, r, x, c, size, y=AX, phase=0, **k):
    """`count` boxes round the x axis at radius r."""
    return grp(n, [grp("r", [box("b", [0, 0, 0], size, c, **k)], repeat=rad(count, r, "x"))], at=[x, y, 0], rotate=[phase, 0, 0])


def wheel(n, at, r, d="+y", c=ACCENT):
    """Spoked handwheel, its axle along d, centred on `at`."""
    return grp(n, [{"preset": "torus", "name": "rim", "at": [0, 0, 0], "major": r, "minor": r*.14, "axis": "z", "color": c},
                   box("spoke_a", [0, 0, 0], [2*r, r*.17, r*.13], c), box("spoke_b", [0, 0, 0], [r*.17, 2*r, r*.13], c),
                   cyl("hub", [0, 0, 0], r*.27, r*.36, FRAME, axis="z", round=.15), cyl("nut", [0, 0, r*.2], r*.11, r*.14, STEEL, axis="z", round=.2)],
               at=at, rotate=TURN[d])


def bellows():
    H, y = .5, .2
    metal = [port("port_a", [-.4, y, 0], "-x"), port("port_b", [.4, y, 0], "+x"),
             xc("neck", .25, .362, R*1.05, HULL, y=y, mirror="x"),
             xc("neck_collar", .31, .345, R*1.28, HULL_L, y=y, mirror="x", round=.2),
             xc("plate", .2, .26, .2, HULL_L, y=y, mirror="x", round=.12),
             xc("plate_step", .255, .285, .14, HULL, y=y, mirror="x", round=.15),
             grp("plate_bolts", [cyl("nut", [0, 0, 0], .014, .022, STEEL, axis="x")], at=[.262, y, 0], repeat=rad(8, .172, "x"), mirror="x"),
             xc("core", -.21, .21, .14, DARK, y=y),
             cyl("fold", [0, y, 0], .182, .028, HULL, axis="x", round=.7, repeat=lin(nx=9, sx=.044)),
             grp("tie_rods", [grp("r", [cyl("rod", [0, 0, 0], .011, .60, STEEL, axis="x"),
                                        cyl("nut", [.285, 0, 0], .022, .03, FRAME, axis="x", round=.15, mirror="x"),
                                        box("lug", [.23, -.02, 0], [.05, .055, .045], FRAME, round=.1, mirror="x")], repeat=rad(4, .207, "x"))], at=[0, y, 0], rotate=[45, 0, 0])]
    acc = [xc("mark", .212, .232, .203, ACCENT, y=y)]
    return ("Expansion joint. A nine-fold bellows between two bolted end plates, four tie rods through lugs limit the travel; a short neck "
            "at each end carries the kit's main pipe flange. Runs along x, rests on y=0; mounts in any main pipe run.",
            [L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def telescoping():
    y = .25
    def tube(n, x0, x1, r, c=HULL):
        return [xc(n, x0, x1, r, c, y=y, round=.04), xc(n+"_lip", x0, x0+.05, r+.018, HULL_L, y=y, round=.15)]
    hull = [*tube("stage_2", -.30, -.12, .165),
            xc("drum", -.15, .33, .215, HULL, y=y, round=.05),
            xc("drum_band_a", -.15, -.07, .25, HULL_L, y=y, round=.12), xc("drum_band_b", .19, .28, .25, HULL_L, y=y, round=.12),
            xc("tail", .31, .48, .17, HULL, y=y, round=.06), xc("tail_band", .40, .46, .19, HULL_L, y=y, round=.12)]
    frame = [xc("neck_a", -.583, -.52, R*1.1, FRAME, y=y), xc("neck_b", .47, .56, R*1.1, FRAME, y=y),
             xc("slide_collar", -.53, -.47, .15, HULL_L, y=y, round=.15),
             grp("ram", [xc("barrel", -.31, -.17, .032, HULL_D, y=0, z=.23, round=.12), xc("gland", -.325, -.295, .04, FRAME, y=0, z=.23, round=.15),
                         box("clevis_drum", [-.163, .03, .207], [.05, .018, .08], FRAME, round=.15, mirror="y"),
                         cyl("pin_drum", [-.17, 0, .23], .014, .1, STEEL, round=.2),
                         box("clevis_slide", [-.495, .03, .19], [.05, .018, .12], FRAME, round=.15, mirror="y"),
                         cyl("pin_slide", [-.495, 0, .23], .014, .1, STEEL, round=.2)], at=[0, y, 0], mirror="z")]
    sleeve = [xc("sleeve", -.53, -.28, .115, STEEL, y=y),
              grp("rod", [xc("rod", -.48, -.31, .017, STEEL, y=0, z=.23), box("eye", [-.495, 0, .23], [.045, .042, .045], STEEL, round=.4)], at=[0, y, 0], mirror="z")]
    metal = sleeve + [port("port_a", [-.62, y, 0], "-x"), port("port_b", [.6, y, 0], "+x")]
    acc = [xc("mark", .10, .135, .222, ACCENT, y=y)]
    return ("Telescoping coupling. Two sliding stages step up into a wide locking drum with two clamp bands; a bright inner sleeve slides between two side rams, and a short tail; "
            "both ends are the kit's main pipe flange with open bore. Runs along x, rests on y=0.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def coupling_valve():
    y = .22
    hull = [xc("sleeve_a", -.26, -.10, .105, HULL, y=y, round=.06), xc("sleeve_b", .10, .26, .105, HULL, y=y, round=.06),
            xc("ball_case", -.09, .09, .14, HULL, y=y, round=.18),
            xc("bolt_ring", .07, .11, .15, HULL_L, y=y, round=.15, mirror="x"),
            cyl("bonnet", [0, y+.135, 0], .062, .05, HULL_L, round=.12),
            cyl("packing", [0, y+.175, 0], .042, .045, HULL, round=.12),
            box("boss", [0, y, .13], [.09, .09, .04], HULL_L, round=.15, mirror="z")]
    frame = [xc("neck", .25, .29, R, FRAME, y=y, mirror="x"),
             ring_x("grip_ribs", 16, .105, .19, FRAME, [.085, .014, .018], y=y),
             ring_x("grip_ribs_a", 16, .105, -.19, FRAME, [.085, .014, .018], y=y),
             grp("ring_bolts", [cyl("nut", [0, 0, 0], .012, .02, STEEL, axis="x")], at=[.112, y, 0], repeat=rad(8, .125, "x"), mirror="x"),
             cyl("stem", [0, y+.21, 0], .018, .06, STEEL),
             cyl("pin", [0, y, .155], .028, .02, STEEL, axis="z", round=.2, mirror="z")]
    acc = [box("lever_hub", [0, y+.232, 0], [.07, .03, .06], ACCENT, round=.3),
           box("lever", [.11, y+.247, 0], [.22, .022, .04], ACCENT, round=.2, rotate=[0, 0, 7]),
           box("grip", [.245, y+.265, 0], [.11, .036, .052], ACCENT, round=.6, rotate=[0, 0, 7])]
    pts = [[-.19, y-.09, .03], [-.19, .08, .08], [-.1, .025, .1], [.05, .025, .1], [.17, .07, .09], [.19, y-.09, .03]]
    bronze = [{"name": "bypass", "points": [p+[.01] for p in pts], "color": BRONZE, "blend": 0},
              S("polygon", "fitting", [.19, y-.102, .037], [.048, .045, .048], BRONZE, points=6, mirror="x")]
    metal = [port("port_a", [-.33, y, 0], "-x"), port("port_b", [.33, y, 0], "+x")]
    return ("Coupling with ball valve. Ribbed grip sleeves either side of a ball case with bolted rings, lever on the stem above, a small bypass "
            "pipe in two glands below; main pipe flange at both ends. Runs along x, rests on y=0.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal+bronze, .35, 1), L("Accent", acc, .6, 0)])


def s_path(A, Lx):
    z = lambda x: -A*math.cos(math.pi*(x+Lx)/(2*Lx))
    a = lambda x: -math.degrees(math.atan(A*math.pi/(2*Lx)*math.sin(math.pi*(x+Lx)/(2*Lx))))  # yaw that follows the path
    return z, a

def hose_points(z, Lx, r, y):
    xs = [-Lx-.05] + [-Lx+2*Lx*i/12 for i in range(13)] + [Lx+.05]
    return [[round(x, 4), y, round(z(max(-Lx, min(Lx, x))), 4), r] for x in xs]


def corrugated():
    A, Lx, y = .15, .36, AX
    z, yaw = s_path(A, Lx)
    n = 19
    ribs = []
    for i in range(n):
        x = -Lx + 2*Lx*(i+.5)/n
        ribs.append(grp(f"rib{i}", [cyl("r", [0, 0, 0], .105, .026, HULL_D, axis="x", round=.75)], at=[x, y, z(x)], rotate=[0, yaw(x), 0]))
    rubber = [{"name": "core", "points": hose_points(z, Lx, .08, y), "color": RUBBER, "blend": 0}, *ribs]
    def end(n, s):
        ez = s*A
        return grp(n, [xc("collar", -.07, .07, .112, HULL_L, y=0, round=.1), xc("band", -.015, .015, .122, HULL, y=0, round=.2),
                       box("ears", [0, .118, 0], [.05, .045, .075], FRAME, round=.15),
                       cyl("screw", [0, .122, 0], .012, .1, STEEL, axis="z", round=.2),
                       xc("neck", .055, .112, R*1.05, FRAME, y=0)], at=[s*(Lx+.065), y, ez], rotate=[0, 0 if s > 0 else 180, 0])
    metal = [end("end_a", -1), end("end_b", 1), port("port_a", [-.575, y, -A], "-x"), port("port_b", [.575, y, A], "+x")]
    acc = [xc("mark", Lx+.098, Lx+.115, .114, ACCENT, y=y, z=A)]
    return ("Corrugated hose. An S-bent bellows hose (offset 0.30 m sideways over its length) with a screwed clamp collar at each end and the kit's "
            "main pipe flange. Runs along x, rests on y=0.",
            [L("Rubber", rubber, .8, 0), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def braided():
    A, Lx, y, gap = .12, .36, AX, .34
    z, yaw = s_path(A, Lx)
    n = 15
    hose = [{"name": "core", "points": hose_points(z, Lx, .066, y), "color": HULL_D, "blend": 0}]
    for i in range(n):
        x = -Lx + 2*Lx*(i+.5)/n
        for t in (1, -1):
            f, w = math.radians(90+40*t), math.radians(yaw(x))
            d = [-math.sin(f)*math.cos(w), math.cos(f), math.sin(f)*math.sin(w)]
            c = [x, y, z(x)]
            hose.append({"name": f"braid{i}{'ab'[t < 0]}", "brush": "cylinder", "from": [round(a-.011*b, 5) for a, b in zip(c, d)],
                         "to": [round(a+.011*b, 5) for a, b in zip(c, d)], "radius": .095, "color": DARK, "mode": "seam", "blend": .006})
    metal = []
    for s, nm in ((-1, "a"), (1, "b")):
        piece = lambda n, d, w, r, c: cyl(f"{n}_{nm}", [s*(Lx+d), y, s*A], r, w, c, axis="x", round=.1)
        metal += [piece("crimp", .06, .12, .086, HULL_L), piece("crimp_ring", .06, .024, .095, FRAME), piece("nut", .105, .04, .095, HULL), piece("neck", .137, .042, R, FRAME),
                  port(f"port_{nm}", [s*(Lx+.195), y, s*A], "+x" if s > 0 else "-x")]
    hose_clamp = grp("clamp", [cyl("saddle", [0, 0, 0], .084, .07, HULL_L, axis="x", round=.15),
                               box("ears", [0, .083, 0], [.05, .035, .06], FRAME, round=.15), cyl("screw", [0, .103, 0], .014, .016, STEEL)],
                     at=[0, y, 0], rotate=[0, yaw(0), 0])
    spacer = [box("bar", [0, y, 0], [.055, .035, .21], FRAME, round=.1), cyl("bar_bolt", [0, y+.022, .045], .012, .012, STEEL, mirror="z")]
    pair = lambda nm, kids: [grp(nm, kids, at=[0, 0, 0], repeat=lin(nz=2, sz=gap))]
    acc = [xc("mark", Lx+.025, Lx+.045, .09, ACCENT, y=y, z=A)]
    return ("Braided hose pair. Two S-bent braided hoses side by side, crimped into collars and union nuts, each end a main pipe flange. "
            "Run along x, 0.34 m apart, rest on y=0.",
            [L("Rubber", pair("hoses", hose), .7, .4), L("Metal", pair("fittings", metal + [hose_clamp]) + spacer, .35, 1), L("Accent", pair("marks", acc), .6, 0)])


def gate():
    y = AX
    hull = [xc("pipe", -.244, .244, R*1.15, HULL, y=y),
            xc("body_flange", .15, .19, .12, HULL_L, y=y, round=.15, mirror="x"),
            cyl("body", [0, y+.015, 0], .118, .25, HULL, axis="z", round=.3),
            box("gate_chest", [0, y+.09, 0], [.17, .14, .2], HULL, round=.2),
            cyl("lid_lo", [0, y+.17, 0], .135, .035, HULL_L, round=.12), cyl("lid_hi", [0, y+.202, 0], .12, .03, HULL, round=.12),
            lathe("bonnet", [0, y+.265, 0], [[.085, -.05], [.062, -.02], [.055, .02], [.06, .05]], HULL),
            cyl("gland", [0, y+.33, 0], .045, .03, HULL_L, round=.15),
            box("face_boss", [0, y+.015, .12], [.11, .11, .025], HULL_L, round=.12, mirror="z")]
    frame = [grp("lid_bolts", [cyl("nut", [0, 0, 0], .015, .05, STEEL, round=.2)], at=[0, y+.205, 0], repeat=rad(8, .11, "y")),
             grp("face_bolts", [cyl("nut", [0, 0, 0], .012, .018, STEEL, axis="z", mirror="x")], at=[0, y+.015, .133], repeat=lin(ny=2, sy=.075), mirror="z"),
             cyl("stem", [0, y+.41, 0], .022, .15, STEEL),
             cyl("thread", [0, y+.37, 0], .028, .008, FRAME, repeat=lin(ny=3, sy=.022))]
    for s in frame[1]["children"]:
        s["at"] = [.035, 0, 0]
    metal = [port("port_a", [-.28, y, 0], "-x"), port("port_b", [.28, y, 0], "+x")]
    acc = [wheel("handwheel", [0, y+.475, 0], .15)]
    return ("Gate valve. Flanged body with a wedge chest, bolted bonnet lid, neck and gland, threaded rising stem and a spoked handwheel; main pipe "
            "flange at both ends. Runs along x, rests on y=0.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .5, .9), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def manifold():
    y = AX
    hull = [xc("header", -.464, .464, .095, HULL, y=y),
            xc("union", .39, .425, .12, HULL_L, y=y, round=.15, mirror="x"),
            xc("tee_hub", .1, .24, .115, HULL, y=y, round=.15, mirror="x"),
            xc("mid_joint", -.02, .02, .125, HULL_L, y=y, round=.15),
            cyl("branch_front", [-.17, y, .11], .09, .18, HULL, axis="z"),
            cyl("branch_back", [.17, y, -.11], .09, .18, HULL, axis="z"),
            cyl("seat", [0, y+.1, 0], .06, .05, HULL_L, round=.12, repeat=lin(nx=3, sx=.31)),
            cyl("bonnet", [.31, y+.14, 0], .045, .09, HULL, round=.1, mirror="x"),
            cyl("bonnet_mid", [0, y+.17, 0], .052, .15, HULL, round=.1),
            box("hex", [0, y+.19, 0], [.11, .04, .11], HULL_L, round=.08)]
    frame = [cyl("stem", [.31, y+.215, 0], .017, .09, STEEL, mirror="x"), cyl("stem_mid", [0, y+.29, 0], .02, .13, STEEL),
             S("polygon", "gland", [.31, y+.185, 0], [.085, .035, .085], FRAME, points=6, mirror="x"),
             S("polygon", "gland_mid", [0, y+.255, 0], [.095, .04, .095], FRAME, points=6),
             grp("union_lugs", [box("lug", [0, 0, 0], [.028, .03, .04], FRAME, round=.15)], at=[.407, y, 0], repeat=rad(6, .118, "x"), mirror="x")]
    metal = [port("port_a", [-.5, y, 0], "-x"), port("port_b", [.5, y, 0], "+x"),
             port("port_front", [-.17, y, .235], "+z"), port("port_back", [.17, y, -.235], "-z"),
             cyl("blind", [.17, y, -.249], FR, .03, HULL, axis="z", round=.1), cyl("blind_boss", [.17, y, -.27], .045, .02, HULL_L, axis="z", round=.2),
             grp("blind_bolts", [cyl("head", [0, 0, 0], .016, .022, STEEL, axis="z", round=.2)], at=[.17, y, -.27], repeat=rad(8, .109, "z"))]
    acc = [wheel("wheel_a", [-.31, y+.265, 0], .1), wheel("wheel_b", [0, y+.36, 0], .12), wheel("wheel_c", [.31, y+.265, 0], .1, c=RED)]
    return ("Valve manifold. A header pipe with four main pipe flanges (both ends, one front, one back with a bolted blind cover), three bonnets with hex glands and spoked "
            "handwheels, the middle one taller. Runs along x, rests on y=0.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .5, .9), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


if __name__ == "__main__":
    types = {"bellows_joint": bellows, "coupling_telescoping": telescoping, "coupling_valve": coupling_valve, "hose_braided_pair": braided,
             "hose_corrugated": corrugated, "valve_gate": gate, "valve_manifold": manifold}
    for t in sys.argv[1:] or types:
        d = PIPES / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
