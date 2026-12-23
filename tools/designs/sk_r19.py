"""Batch R19: sk_19 reworked to the FORM RULES (castings, flanges welded on with `weld_ends`, no decals). Usage: python tools/designs/sk_r19.py [type ...]  (writes the next candidate of each type)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, lathe, grp, lin, rad, L
from scifi_kit import *
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sk_r17 import cast

PIPES = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/pipes"
# batch 17's standard (top of sk_17.py): main pipe radius, flange radius and thickness; scifi_kit.flange gives 8 bolts on 0.218
R, FR, FT = .08, .136, .04
AX = FR   # pipe axis height: the part rests on its flanges

TURN = {"+x": [0, 90, 0], "-x": [0, -90, 0], "+y": [-90, 0, 0], "-y": [90, 0, 0], "+z": [0, 0, 0], "-z": [0, 180, 0]}
def vec(d): return [(1 if d[0] == "+" else -1)*(a == d[1]) for a in "xyz"]


def xc(n, x0, x1, r, c, y=AX, z=0, **k): return cyl(n, [(x0+x1)/2, y, z], r, x1-x0, c, axis="x", **k)
def ring_x(n, count, r, x, c, size, y=AX, phase=0, **k):
    """`count` boxes round the x axis at radius r."""
    return grp(n, [grp("r", [box("b", [0, 0, 0], size, c, **k)], repeat=rad(count, r, "x"))], at=[x, y, 0], rotate=[phase, 0, 0])


def end(face, d): return ([e-FT*a for e, a in zip(face, vec(d))], d)     # weld_ends wants the flange back, parts give the face


def forge(n, faces, body, after=()):
    """One piece of material: (casting group, its flange nuts). `faces` = [(mating face, dir)]."""
    g, nuts = cast([end(*f) for f in faces], body, after)
    g["name"] = n
    for b in nuts: b["name"] = f"{n}_{b['name']}"
    return g, nuts


def wheel(n, at, r, c=ACCENT):
    """Spoked handwheel, its axle up: rim, spokes and hub one casting, the nut separate."""
    return grp(n, [grp("cast", [{"preset": "torus", "name": "rim", "at": [0, 0, 0], "major": r, "minor": r*.14, "axis": "z", "color": c},
                                box("spoke_a", [0, 0, 0], [2*r, r*.17, r*.13], c, round=.5, blend=r*.06),
                                box("spoke_b", [0, 0, 0], [r*.17, 2*r, r*.13], c, round=.5, blend=r*.06),
                                cyl("hub", [0, 0, 0], r*.27, r*.36, c, axis="z", round=.15, blend=r*.06)]),
                   cyl("nut", [0, 0, r*.21], r*.12, r*.14, STEEL, axis="z", round=.2)], at=at, rotate=TURN["+y"])


def bellows():
    y = .2
    ends, nuts = [], []
    for s, nm, d in ((-1, "end_a", "-x"), (1, "end_b", "+x")):
        lugs = grp("lugs", [grp("r", [box("lug", [s*.23, -.02, 0], [.05, .055, .045], HULL_L, round=.15)], repeat=rad(4, .207, "x"))],
                   at=[0, y, 0], rotate=[45, 0, 0], blend=.008)
        g, b = forge(nm, [([s*.4, y, 0], d)], [
            xc("plate", *sorted([s*.2, s*.26]), .2, HULL_L, y=y, round=.08),
            xc("plate_step", *sorted([s*.25, s*.287]), .14, HULL, y=y, round=.06, blend=.004),
            xc("neck", *sorted([s*.27, s*.375]), R*1.05, HULL, y=y, blend=.014),
            xc("neck_collar", *sorted([s*.31, s*.343]), R*1.28, HULL_L, y=y, round=.12, blend=.003), lugs])
        ends.append(g); nuts += b
    folds = grp("bellows", [xc("core", -.21, .21, .14, HULL_D, y=y),
                            cyl("fold", [0, y, 0], .182, .028, HULL, axis="x", round=.7, blend=.007, repeat=lin(nx=9, sx=.044))])
    metal = [grp("plate_bolts", [cyl("nut", [0, 0, 0], .014, .022, STEEL, axis="x", round=.25)], at=[.262, y, 0], repeat=rad(8, .172, "x"), mirror="x"),
             grp("tie_rods", [grp("r", [cyl("rod", [0, 0, 0], .011, .60, STEEL, axis="x"),
                                        cyl("nut", [.285, 0, 0], .022, .03, STEEL, axis="x", round=.2, mirror="x")], repeat=rad(4, .207, "x"))], at=[0, y, 0], rotate=[45, 0, 0])]
    return ("Expansion joint. A nine-fold formed bellows between two forged end pieces (plate, lugs, neck and main pipe flange, each one weldment), "
            "four tie rods through the lugs limit the travel. Runs along x, rests on y=0; mounts in any main pipe run.",
            [L("Hull", ends+[folds], .5, .7), L("Metal", metal+nuts, .35, 1)])


def telescoping():
    y = .25
    def lugs(*kids): return grp("lugs", list(kids), at=[0, y, 0], mirror="z", blend=.008)
    body, n1 = forge("body", [([.6, y, 0], "+x")], [
        xc("drum", -.15, .33, .215, HULL, y=y, round=.05),
        xc("drum_band_a", -.15, -.07, .25, HULL_L, y=y, round=.1, blend=.004), xc("drum_band_b", .19, .28, .25, HULL_L, y=y, round=.1, blend=.004),
        xc("tail", .31, .48, .17, HULL, y=y, round=.06, blend=.018), xc("tail_band", .40, .46, .19, HULL_L, y=y, round=.1, blend=.004),
        xc("neck_b", .46, .575, R*1.1, HULL, y=y, blend=.016),
        lugs(box("clevis_drum", [-.163, .03, .207], [.05, .018, .08], HULL_L, round=.2, mirror="y"))])
    head, n2 = forge("sliding_head", [([-.62, y, 0], "-x")], [
        xc("neck_a", -.595, -.51, R*1.1, HULL, y=y),
        xc("slide_collar", -.53, -.47, .15, HULL_L, y=y, round=.12, blend=.016),
        lugs(box("clevis_slide", [-.495, .03, .19], [.05, .018, .12], HULL_L, round=.2, mirror="y"))])
    stage = grp("stage_2", [xc("tube", -.30, -.12, .165, HULL, y=y, round=.04), xc("lip", -.30, -.25, .183, HULL_L, y=y, round=.15, blend=.003)])
    ram = grp("ram", [grp("cylinder", [xc("barrel", -.31, -.17, .032, HULL_D, y=0, z=.23, round=.12),
                                       xc("gland", -.325, -.295, .042, HULL_D, y=0, z=.23, round=.15, blend=.003),
                                       box("foot", [-.175, 0, .23], [.035, .04, .045], HULL_D, round=.35, blend=.008)]),
                      cyl("pin_drum", [-.17, 0, .23], .014, .1, STEEL, round=.2),
                      grp("rod", [xc("rod", -.49, -.31, .017, STEEL, y=0, z=.23),
                                  box("eye", [-.495, 0, .23], [.045, .042, .045], STEEL, round=.4, blend=.006)]),
                      cyl("pin_slide", [-.495, 0, .23], .014, .1, STEEL, round=.2)], at=[0, y, 0], mirror="z")
    metal = [xc("sleeve", -.53, -.28, .115, STEEL, y=y), ram,
             grp("lock_screws", [cyl("screw", [0, 0, 0], .014, .02, STEEL, axis="x", round=.25)], at=[.282, y, 0], repeat=rad(8, .232, "x"))]
    return ("Telescoping coupling. The fixed body (locking drum with two clamp bands, tail, flange and ram lugs) is one casting; a second stage and a "
            "polished sleeve slide into it from the forged sliding head, driven by two side rams. Both ends the kit's main pipe flange. Runs along x, rests on y=0.",
            [L("Hull", [body, head, stage], .5, .7), L("Metal", metal+n1+n2, .35, 1)])


def coupling_valve():
    y = .22
    ribs = [grp(f"splines{i}", [grp("r", [box("b", [0, 0, 0], [.085, .014, .018], HULL_L, round=.25)], repeat=rad(16, .105, "x"))], at=[x, y, 0], blend=.003)
            for i, x in enumerate((.19, -.19))]
    body, nuts = forge("casting", [([-.33, y, 0], "-x"), ([.33, y, 0], "+x")], [
        xc("ball_case", -.09, .09, .14, HULL, y=y, round=.18),
        xc("bolt_ring", .07, .11, .15, HULL_L, y=y, round=.15, blend=.005, mirror="x"),
        xc("sleeve", .09, .26, .105, HULL, y=y, round=.06, blend=.016, mirror="x"),
        *ribs,
        xc("neck", .245, .305, R, HULL, y=y, blend=.01, mirror="x"),
        cyl("bonnet", [0, y+.135, 0], .062, .05, HULL_L, round=.12, blend=.016),
        box("boss", [0, y, .13], [.09, .09, .04], HULL_L, round=.2, blend=.012, mirror="z"),
        cyl("gland_boss", [.19, y-.09, .03], .03, .035, HULL, round=.15, blend=.012, mirror="x")])
    packing = cyl("packing", [0, y+.175, 0], .042, .045, HULL_L, round=.12)
    lever = grp("lever", [box("hub", [0, y+.232, 0], [.07, .03, .06], ACCENT, round=.3),
                          box("arm", [.11, y+.247, 0], [.22, .022, .04], ACCENT, round=.3, blend=.01, rotate=[0, 0, 7]),
                          box("grip", [.245, y+.265, 0], [.11, .036, .052], ACCENT, round=.6, blend=.008, rotate=[0, 0, 7])])
    pts = [[-.19, y-.09, .03], [-.19, .08, .08], [-.1, .025, .1], [.05, .025, .1], [.17, .07, .09], [.19, y-.09, .03]]
    bronze = [{"name": "bypass", "points": [p+[.01] for p in pts], "color": BRONZE, "blend": 0},
              S("polygon", "fitting", [.19, y-.108, .039], [.048, .032, .048], BRONZE, points=6, round=.15, mirror="x")]
    metal = [grp("ring_bolts", [cyl("nut", [0, 0, 0], .012, .02, STEEL, axis="x", round=.25)], at=[.112, y, 0], repeat=rad(8, .125, "x"), mirror="x"),
             cyl("stem", [0, y+.21, 0], .018, .06, STEEL),
             cyl("pin", [0, y, .155], .028, .02, STEEL, axis="z", round=.2, mirror="z")]
    return ("Coupling with ball valve. One casting: ball case with bolted rings, splined grip sleeves, bonnet, side bosses and the main pipe flange at both "
            "ends. Screwed packing, stem and lever on top, a small bypass pipe in two glands below. Runs along x, rests on y=0.",
            [L("Hull", [body, packing], .5, .7), L("Metal", metal+bronze+nuts, .35, 1), L("Accent", [lever], .6, 0)])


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
    hose = [{"name": "core", "points": hose_points(z, Lx, .08, y), "color": HULL_D, "blend": 0}]
    for i in range(n):
        x = -Lx + 2*Lx*(i+.5)/n
        hose.append(grp(f"rib{i}", [cyl("r", [0, 0, 0], .105, .025, HULL_D, axis="x", round=.7)], at=[x, y, z(x)], rotate=[0, yaw(x), 0], blend=.005))
    ends, metal = [], []
    for s, nm, d in ((-1, "end_a", "-x"), (1, "end_b", "+x")):
        g, b = forge(nm, [([s*.575, y, s*A], d)], [
            xc("ferrule", *sorted([s*.355, s*.495]), .112, HULL_L, y=y, z=s*A, round=.08),
            xc("neck", *sorted([s*.475, s*.55]), R*1.05, HULL_L, y=y, z=s*A, blend=.014)])
        ends.append(g); metal += b
        metal += [grp(f"clamp_{nm}", [xc("band", -.02, .02, .122, HULL, y=0, round=.15),
                                      box("ears", [0, .12, 0], [.04, .045, .075], HULL, round=.2, blend=.01),
                                      box("slot", [0, .135, 0], [.08, .05, .012], DARK, mode="sub")], at=[s*(Lx+.065), y, s*A]),
                  cyl(f"screw_{nm}", [s*(Lx+.065), y+.125, s*A], .011, .095, STEEL, axis="z", round=.2)]
    return ("Corrugated hose. An S-bent formed metal hose (offset 0.30 m sideways over its length); each end is a swaged ferrule with neck and main pipe "
            "flange in one piece, gripped by a split screw clamp. Runs along x, rests on y=0.",
            [L("Hull", hose+ends, .55, .7), L("Metal", metal, .35, 1)])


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
    ends, metal = [], []
    for s, nm in ((-1, "a"), (1, "b")):
        g, b = forge(f"port_{nm}", [([s*(Lx+.195), y, s*A], "+x" if s > 0 else "-x")],
                     [xc("neck", *sorted([s*(Lx+.105), s*(Lx+.17)]), R, HULL_L, y=y, z=s*A)])
        ends.append(g); metal += b
        ends.append(grp(f"ferrule_{nm}", [xc("crimp", *sorted([s*Lx, s*(Lx+.12)]), .086, HULL_L, y=y, z=s*A, round=.06),
                                          xc("bead", *sorted([s*(Lx+.048), s*(Lx+.072)]), .097, HULL_L, y=y, z=s*A, round=.3, blend=.006)]))
        ends.append(S("polygon", f"union_nut_{nm}", [s*(Lx+.122), y, s*A], [.212, .042, .212], HULL, points=8, axis="x", round=.08))
    hose_clamp = grp("clamp", [grp("body", [cyl("saddle", [0, 0, 0], .088, .07, HULL_L, axis="x", round=.12),
                                            box("ears", [0, .083, 0], [.05, .035, .06], HULL_L, round=.2, blend=.01)]),
                               cyl("screw", [0, .103, 0], .014, .016, STEEL, round=.25)], at=[0, y, 0], rotate=[0, yaw(0), 0])
    spacer = [box("bar", [0, y, 0], [.055, .035, .21], FRAME, round=.2), cyl("bar_bolt", [0, y+.022, .045], .012, .012, STEEL, mirror="z")]
    pair = lambda nm, kids: [grp(nm, kids, at=[0, 0, 0], repeat=lin(nz=2, sz=gap))]
    return ("Braided hose pair. Two S-bent braided hoses side by side, each crimped into a ferrule, an octagon union nut and a forged neck with the main "
            "pipe flange; split clamps tied by a spacer bar hold them 0.34 m apart. Run along x, rest on y=0.",
            [L("Rubber", pair("hoses", hose), .7, .4), L("Hull", pair("fittings", ends), .5, .7),
             L("Metal", pair("hardware", metal + [hose_clamp]) + spacer, .35, 1)])


def gate():
    y = AX
    body, nuts = forge("body", [([-.28, y, 0], "-x"), ([.28, y, 0], "+x")], [
        xc("pipe", -.255, .255, R*1.15, HULL, y=y),
        xc("body_flange", .15, .19, .12, HULL_L, y=y, round=.15, blend=.006, mirror="x"),
        cyl("body", [0, y+.015, 0], .118, .25, HULL, axis="z", round=.3, blend=.022),
        box("gate_chest", [0, y+.09, 0], [.17, .14, .2], HULL, round=.2, blend=.022),
        cyl("lid_lo", [0, y+.17, 0], .135, .035, HULL_L, round=.1, blend=.012),
        box("face_boss", [0, y+.015, .12], [.11, .11, .03], HULL_L, round=.2, blend=.012, mirror="z")])
    bonnet = grp("bonnet", [cyl("lid_hi", [0, y+.203, 0], .12, .03, HULL_L, round=.1),
                            lathe("neck", [0, y+.265, 0], [[.088, -.052], [.062, -.022], [.055, .02], [.06, .05]], HULL, **{}),
                            cyl("gland_boss", [0, y+.31, 0], .064, .022, HULL_L, round=.15, blend=.005)])
    bonnet["children"][1]["blend"] = .012
    gland = S("polygon", "gland", [0, y+.337, 0], [.09, .032, .09], HULL_L, points=6, round=.12)
    face = grp("face_bolts", [cyl("nut", [.035, 0, 0], .012, .018, STEEL, axis="z", round=.25, mirror="x")], at=[0, y+.015, .136], repeat=lin(ny=2, sy=.075), mirror="z")
    metal = [grp("lid_bolts", [cyl("nut", [0, 0, 0], .015, .05, STEEL, round=.2)], at=[0, y+.205, 0], repeat=rad(8, .11, "y")),
             face, cyl("stem", [0, y+.41, 0], .022, .15, STEEL),
             cyl("thread", [0, y+.37, 0], .028, .008, STEEL, repeat=lin(ny=3, sy=.022))]
    return ("Gate valve. Body casting (pipe, wedge chest, side covers, main pipe flange at both ends), a bonnet casting bolted on top of it, hex gland, "
            "threaded rising stem and a spoked handwheel. Runs along x, rests on y=0.",
            [L("Hull", [body, bonnet, gland], .5, .7), L("Metal", metal+nuts, .35, 1), L("Accent", [wheel("handwheel", [0, y+.475, 0], .15)], .6, 0)])


def manifold():
    y = AX
    seats = [cyl(f"seat{i}", [x, y+.1, 0], .062, .05, HULL_L, round=.12, blend=.016) for i, x in enumerate((-.31, 0, .31))]
    body, nuts = forge("casting", [([-.5, y, 0], "-x"), ([.5, y, 0], "+x"), ([-.17, y, .235], "+z"), ([.17, y, -.235], "-z")], [
        xc("header", -.475, .475, .095, HULL, y=y),
        xc("tee_hub", .1, .24, .115, HULL, y=y, round=.12, blend=.008, mirror="x"),
        xc("mid_joint", -.022, .022, .125, HULL_L, y=y, round=.15, blend=.004),
        cyl("branch_front", [-.17, y, .115], .09, .2, HULL, axis="z", blend=.018),
        cyl("branch_back", [.17, y, -.115], .09, .2, HULL, axis="z", blend=.018),
        *seats,
        cyl("bonnet", [.31, y+.14, 0], .045, .09, HULL, round=.1, blend=.008, mirror="x"),
        cyl("bonnet_mid", [0, y+.17, 0], .052, .15, HULL, round=.1, blend=.008),
        box("square", [0, y+.19, 0], [.11, .04, .11], HULL_L, round=.12, blend=.008)])
    unions = grp("unions", [xc("nut", .39, .428, .12, HULL_L, y=y, round=.12),
                            grp("lugs", [box("lug", [0, 0, 0], [.028, .03, .04], HULL_L, round=.2)], at=[.409, y, 0], repeat=rad(6, .118, "x"), blend=.006)], mirror="x")
    blind = grp("blind", [cyl("cover", [.17, y, -.25], FR, .03, HULL_L, axis="z", round=.1),
                          cyl("boss", [.17, y, -.27], .048, .024, HULL_L, axis="z", round=.2, blend=.006)])
    glands = [S("polygon", "gland", [.31, y+.19, 0], [.085, .035, .085], HULL_L, points=6, round=.12, mirror="x"),
              S("polygon", "gland_mid", [0, y+.257, 0], [.095, .04, .095], HULL_L, points=6, round=.12)]
    metal = [cyl("stem", [.31, y+.23, 0], .017, .07, STEEL, mirror="x"), cyl("stem_mid", [0, y+.31, 0], .02, .1, STEEL),
             grp("blind_bolts", [cyl("head", [0, 0, 0], .014, .022, STEEL, axis="z", round=.25)], at=[.17, y, -.269], repeat=rad(8, .109, "z"))]
    acc = [wheel("wheel_a", [-.31, y+.265, 0], .1), wheel("wheel_b", [0, y+.36, 0], .12), wheel("wheel_c", [.31, y+.265, 0], .1)]
    return ("Valve manifold. One casting: header with tee hubs, two branches, three bonnets and four main pipe flanges; screwed union nuts, a bolted blind "
            "cover on the back flange, hex glands and three spoked handwheels, the middle one taller. Runs along x, rests on y=0.",
            [L("Hull", [body, unions, blind]+glands, .5, .7), L("Metal", metal+nuts, .35, 1), L("Accent", acc, .6, 0)])


if __name__ == "__main__":
    types = {"bellows_joint": bellows, "coupling_telescoping": telescoping, "coupling_valve": coupling_valve, "hose_braided_pair": braided,
             "hose_corrugated": corrugated, "valve_gate": gate, "valve_manifold": manifold}
    for t in sys.argv[1:] or types:
        d = PIPES / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
