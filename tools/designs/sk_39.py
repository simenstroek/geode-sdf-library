"""scifi_kitbash access parts and struts, batch 39. Run: python tools/designs/sk_39.py [cat/id ...]
Ladders: rungs .30 apart, .40 wide (stile centres). Actuators: pin dia .08 along x, eye drum .20 x .11, fork gap .12 (sk_33)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, lathe, grp, lin, rad
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT, RED, bolt
from sk_06 import layers, rod
from sk_33 import bar, pocket, pins, eye

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts"


def spline(n, pts, r, c): return {"name": n, "points": [[*p, r] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0}
def arc(n, x, y, z, R, a0, a1, r, c):
    """Elbow of constant radius in the y-z plane: centre (y, z), angles from +z toward +y."""
    k = max(4, round(abs(a1-a0)/22.5))
    a = [math.radians(a0+(a1-a0)*i/k) for i in range(k+1)]
    return spline(n, [(x, y+R*math.sin(t), z+R*math.cos(t)) for t in a], r, c)
def ycut(w, h, d, y, z, ch, c):
    """Two cutters clipping the +z corners of a plate seen from above."""
    s = ch*2**.5
    return box("clip", [w/2, y, z+d/2], [s, h+.2, s], c, mode="sub", rotate=[0, 45, 0], mirror="x")


def extinguisher():
    z, R = .145, .11
    bottle = grp("bottle", [
        lathe("shell", [0, -.06, z], [[0, -.30], [.085, -.297], [R, -.27], [R, .0], [R, .19], [.095, .245], [.055, .28], [.036, .295], [.035, .33]], RED),
        cyl("foot_ring", [0, -.34, z], R+.004, .025, RED, round=.2, blend=.006),
        cyl("neck_ring", [0, .235, z], .048, .022, RED, round=.3, blend=.012)])
    plate = grp("bracket", [
        box("plate", [0, -.07, .011], [.16, .66, .022], HULL, round=.1),
        box("clip", [.08, .26, .011], [.06, .06, .1], HULL, mode="sub", rotate=[0, 0, 45], mirror="x"),
        box("saddle_low", [0, -.235, .033], [.12, .05, .05], HULL, round=.15, blend=.012),
        box("saddle_high", [0, .085, .033], [.12, .05, .05], HULL, round=.15, blend=.012),
        box("ledge", [0, -.372, .075], [.13, .026, .14], HULL, round=.2, blend=.014)])
    straps, latch = [], []
    for n, y in (("low", -.235), ("high", .085)):
        straps.append(grp(f"strap_{n}", [cyl("band", [0, y, z], R+.014, .042, FRAME, round=.1),
                                          box("buckle", [.035, y, z+R+.012], [.07, .056, .03], FRAME, round=.25, blend=.008),
                                          cyl("bore", [0, y, z], R-.002, .2, FRAME, mode="sub")]))
        latch.append(box(f"latch_{n}", [.045, y, z+R+.031], [.05, .024, .014], STEEL, round=.4))
    valve = [cyl("stem", [0, .285, z], .042, .04, STEEL, round=.1),
             box("body", [0, .325, z], [.085, .065, .07], STEEL, round=.2, blend=.006),
             cyl("outlet", [-.055, .325, z], .024, .04, STEEL, axis="x", round=.15),
             box("post", [0, .365, z], [.035, .03, .045], STEEL, round=.2, blend=.006),
             cyl("gauge", [0, .322, z+.045], .03, .022, STEEL, axis="z", round=.2),
             cyl("gauge_face", [0, .322, z+.057], .022, .01, DARK, axis="z"),
             bolt("plate_bolts", (0, .222, .022), .014), bolt("plate_bolts_low", (.055, -.315, .022), .014, mirror="x")]
    levers = [rod("carry", (.335, z), (.352, z+.135), .013, STEEL, round=.6), rod("press", (.372, z-.01), (.418, z+.13), .014, STEEL, round=.6)]
    pin_ = [cyl("safety_pin", [.0, .368, z], .008, .09, ACCENT, axis="x", round=.4), {"preset": "torus", "name": "pull_ring", "at": [.058, .368, z], "major": .018, "minor": .005, "axis": "z", "color": ACCENT}]
    hose = [spline("hose", [[-.07, .325, z], [-.135, .315, z], [-.158, .22, z], [-.152, .02, z+.01], [-.15, -.14, z+.02]], .019, RUBBER),
            cyl("ferrule", [-.079, .325, z], .024, .025, RUBBER, axis="x", round=.2),
            lathe("nozzle", [-.15, -.205, z+.02], [[.03, -.075], [.027, -.05], [.021, .03], [.025, .045], [.025, .07]], RUBBER),
            box("hose_clip", [-.13, -.235, z+.012], [.05, .03, .036], FRAME, round=.3)]
    return ("Fire extinguisher on a wall bracket (back flat on z=0). One drawn red bottle with foot and neck rings, two clamp straps with buckles and latches on "
            "a one-piece bracket plate with saddles and a foot ledge, valve with gauge, carry and squeeze levers, pull pin, and a hose clipped down the side.",
            layers(H=[plate, bottle], F=straps, M=[*valve, *levers, *latch], Ru=hose, A=pin_))


def rung(n, y, z, c=HULL):
    """Grip rung .40 long along x: raised ribs, weld bead at each end."""
    return [cyl(n, [0, y, z], .021, .40, c, axis="x"),
            cyl(n+"_grip", [0, y, z], .028, .014, c, axis="x", round=.25, blend=.003, repeat=lin(nx=9, sx=.033)),
            cyl(n+"_bead", [.173, y, z], .029, .016, c, axis="x", round=.6, blend=.009, mirror="x")]


def ladder_grab():
    r, R, Z, Y = .03, .08, .16, .45
    stile = grp("stile", [
        cyl("run", [.2, 0, Z], r, 2*(Y-R)+.004, HULL),
        arc("elbow_top", .2, Y-R, Z-R, R, 0, 90, r, HULL),
        arc("elbow_low", .2, -Y+R, Z-R, R, -90, 0, r, HULL),
        cyl("leg_top", [.2, Y, (Z-R)/2+.005], r, Z-R-.008, HULL, axis="z"),
        cyl("leg_low", [.2, -Y, (Z-R)/2+.005], r, Z-R-.008, HULL, axis="z"),
        box("wall_plate_top", [.2, Y, .011], [.11, .11, .022], HULL, round=.08),
        box("wall_plate_low", [.2, -Y, .011], [.11, .11, .022], HULL, round=.08),
        cyl("socket_top", [.2, Y, .034], .041, .032, HULL, axis="z", round=.2, blend=.01),
        cyl("socket_low", [.2, -Y, .034], .041, .032, HULL, axis="z", round=.2, blend=.01)], mirror="x")
    rungs = [s for i, y in enumerate((-.3, 0, .3)) for s in rung(f"rung{i}", y, Z)]
    body = grp("welded", [stile, *[{**s, "blend": max(s["blend"], .008)} if s["name"].endswith("bead") else s for s in rungs]])
    nuts = [bolt(f"bolts_{n}{m}", (.2+dx, y+dy, .022), .011, mirror="x") for n, y in (("t", Y), ("b", -Y)) for m, (dx, dy) in enumerate([(-.036, .036), (.036, .036), (-.036, -.036), (.036, -.036)])]
    return ("Three-rung grab ladder, back on z=0. Two bent tube stiles (.40 apart) swept into four wall plates through cast sockets, three rungs .30 apart "
            "welded in with beads and ringed with raised grip ribs.", layers(H=[body], M=nuts))


def tread(n, y, z0, z1, c=HULL):
    """Tread plate between stiles at x = +-.2: lips, three raised grip ribs, cast socket round each stile."""
    zm, d = (z0+z1)/2, z1-z0
    return [box(n, [0, y, zm], [.40, .028, d], c, round=.2),
            box(n+"_rib", [0, y+.017, zm], [.33, .012, .014], c, round=.3, blend=.002, repeat=lin(nz=3, sz=(d-.05)/2)),
            box(n+"_end", [.183, y+.002, zm], [.026, .042, d], c, round=.2, blend=.006, mirror="x")]


def ladder_platform():
    r, R = .028, .13
    zf, zb, top = .12, .12-2*R, 1.62
    stile = grp("stile", [
        cyl("front", [.2, (.05+top)/2, zf], r, top-.05+.004, HULL),
        arc("hoop", .2, top, zf-R, R, 0, 180, r, HULL),
        cyl("hook", [.2, (1.30+top)/2, zb], r, top-1.30+.004, HULL),
        cyl("hook_end", [.2, 1.31, zb], .037, .05, HULL, round=.2, blend=.008),
        cyl("shoe_socket", [.2, .065, zf], .038, .05, HULL, round=.2, blend=.01),
        # knee brace under the platform: from the front leg back to the deck's rear edge
        rod("brace", (.80, zf), (1.035, zb+.03), .019, HULL, x=.2),
        cyl("brace_socket", [.2, .80, zf], .036, .07, HULL, round=.25, blend=.01),
        box("deck_lug", [.2, 1.043, zb+.04], [.04, .05, .08], HULL, round=.25, blend=.012)], mirror="x")
    steps = [s for i, y in enumerate((.15, .45, .75)) for s in tread(f"tread{i}", y, .045, .175)]
    deck = [box("deck", [0, 1.05, (zb+zf)/2], [.40, .032, zf-zb+.05], HULL, round=.15),
            *[box(f"slot{i}", [x, 1.05, z], [.14, .2, .024], HULL_D, mode="sub", round=.4)
              for i, (x, z) in enumerate((x, z) for x in (-.085, .085) for z in (zb+.045, zb+.092, zb+.139, zb+.186, zb+.233))],
            box("lip", [0, 1.067, zf+.012], [.40, .022, .026], HULL, round=.3, blend=.004),
            box("lip_back", [0, 1.067, zb-.012], [.40, .022, .026], HULL, round=.3, blend=.004),
            box("end", [.183, 1.05, (zb+zf)/2], [.03, .046, zf-zb+.05], HULL, round=.2, blend=.006, mirror="x")]
    shoes = [cyl("shoe", [.2, .022, zf], .043, .044, RUBBER, round=.2, mirror="x"),
             cyl("hook_pad", [.2, 1.275, zb], .033, .03, RUBBER, round=.3, mirror="x")]
    return ("Hooked ladder, base on y=0. Two bent tube stiles (.40 apart) whose tops turn over and down as hooks, three ribbed treads .30 apart and a grated "
            "deck on knee braces, all welded through cast sockets; rubber feet and hook pads.",
            layers(H=[grp("welded", [stile, grp("deck", deck, blend=.006), *steps])], Ru=shoes))


def ladder_rungs_flat():
    X, H, ys = .215, 1.20, (-.45, -.15, .15, .45)
    stile = grp("stile", [
        box("web", [X, 0, .105], [.036, H, .10], HULL),
        # sunk field, the plate's outline moved in
        box("field", [X+.022, 0, .105], [.02, H-.12, .05], HULL_D, mode="sub", round=.3),
        *[cyl(f"boss{i}", [X+.008, y, .105], .034, .026, HULL, axis="x", round=.15, blend=.006) for i, y in enumerate(ys)],
        *[s for n, y in (("top", .50), ("low", -.50)) for s in (
            box(f"tab_{n}", [X+.038, y, .011], [.11, .10, .022], HULL, round=.1, blend=.004),
            box(f"arm_{n}", [X, y, .04], [.036, .08, .07], HULL, round=.1, blend=.014))]], mirror="x")
    steps = []
    for i, y in enumerate(ys):
        steps += [box(f"tread{i}", [0, y, .11], [.41, .026, .105], HULL_L, round=.2, blend=.008),
                  box(f"tread{i}_lip", [0, y+.01, .162], [.41, .02, .018], HULL_L, round=.4, blend=.004),
                  box(f"tread{i}_rib", [0, y+.016, .106], [.014, .012, .075], HULL_L, round=.35, blend=.002, repeat=lin(nx=9, sx=.040))]
    nuts = [cyl(f"pivot{i}", [X+.022, y, .105], .018, .022, STEEL, axis="x", round=.3, mirror="x") for i, y in enumerate(ys)]
    nuts += [bolt(f"tab_bolt{i}", (X+.06, y, .022), .013, mirror="x") for i, y in enumerate((.525, .475, -.475, -.525))]
    return ("Ladder with flat treads, back on z=0. Two plate stiles (.43 apart, .40 clear tread) with a sunk field, pivot bosses, four "
            "ribbed treads .30 apart welded in, and bolted mounting tabs cast with the stiles. Tiles end to end on y every 1.20 m, rungs .30 apart across the joint.", layers(H=[grp("welded", [stile, *steps])], M=nuts))


def railing():
    T, M_ = 1.0, .55
    one = [box("strip", [0, .025, 0], [1.0, .05, .12], HULL, round=0),
           box("bevel", [0, .05, .06], [1.2, .022, .022], HULL, mode="sub", rotate=[45, 0, 0], mirror="z"),
           cyl("top", [0, T, 0], .03, 1.0, HULL_L, axis="x"),
           cyl("mid", [0, M_, 0], .019, 1.0, HULL_L, axis="x"),
           grp("posts", [cyl("post", [.25, (T+.04)/2, 0], .024, T-.04, HULL_L),
                         cyl("foot", [.25, .065, 0], .042, .04, HULL_L, round=.25, blend=.012),
                         cyl("tee_down", [.25, T-.045, 0], .033, .07, HULL_L, round=.2, blend=.012),
                         cyl("tee_along", [.25, T, 0], .038, .085, HULL_L, axis="x", round=.2, blend=.012),
                         cyl("cross", [.25, M_, 0], .032, .07, HULL_L, round=.25, blend=.01),
                         cyl("cross_along", [.25, M_, 0], .027, .072, HULL_L, axis="x", round=.25, blend=.008)], mirror="x", blend=.01)]
    nuts = [cyl(f"nut{i}", [x, .054, z], .011, .014, STEEL, round=.3) for i, (x, z) in enumerate(((-.405, 0), (0, 0), (.405, 0)))]
    return ("Railing, base on y=0, 1.00 m long on x and tiling end to end: a chamfered bolted base strip, two posts .50 apart with welded foot collars and "
            "cast tees, constant tube top rail at 1.0 and mid rail.", layers(H=[grp("welded", one)], M=nuts))


def wall_clevis(n, x, y0, y1, pin_ys, zp, H, M, w=.078):
    """Wall plate on z = 0 with two cheeks carrying pins (along x) at the heights pin_ys, depth zp."""
    ym, h = (y0+y1)/2, y1-y0
    kids = [box("plate", [x, ym, .013], [w+.012, h, .026], HULL, round=.12)]
    for i, y in enumerate(pin_ys):
        kids += [cyl(f"nose{i}", [x, y, zp], .04, w, HULL, axis="x", round=.08, blend=.008),
                 box(f"web{i}", [x, y, zp/2+.005], [w, .08, zp-.008], HULL, blend=.008)]
    kids.append(box("gap", [x, ym, zp+.012], [.038, h+.2, .09], HULL, mode="sub"))
    H.append(grp(n, kids))
    for i, y in enumerate(pin_ys):
        M += [cyl(f"{n}_pin{i}", [x, y, zp], .017, w+.016, STEEL, axis="x", round=.2),
              cyl(f"{n}_head{i}", [x, y, zp], .027, w+.006, HULL_D, axis="x", round=.25)]


def step_folding():
    H, M, Ru = [], [], []
    X, P, Q = .235, (.075, .075), (-.13, .235)
    for s, n in ((-1, "l"), (1, "r")):
        wall_clevis(f"hinge_{n}", s*X, -.05, .135, [P[0]], P[1], H, M)
        H.append(grp(f"arm_{n}", [bar("arm", P, Q, .032, .034, .034, HULL_L, x=s*X)]))
        M += [bolt(f"wall_bolt_{n}", (s*X, -.02, .026), .013)]
        M += [cyl(f"step_pin_{n}", [s*.238, Q[0], Q[1]], .018, .052, STEEL, axis="x", round=.25)]
    y, z0, z1 = -.142, .205, .43
    zm, d, W = (z0+z1)/2, z1-z0, .44
    H.append(grp("step", [
        box("pan", [0, y, zm], [W, .045, d], HULL, round=.06),
        ycut(W, .045, d, y, zm, .055, HULL),
        box("tread_field", [0, y+.026, zm+.008], [.35, .022, d-.07], HULL_D, mode="sub", round=.2),
        box("rib", [0, y+.017, zm+.008], [.31, .02, .018], HULL_L, round=.35, blend=.003, repeat=lin(nz=4, sz=.036)),
        cyl("lug", [.21, Q[0], Q[1]], .036, .04, HULL, axis="x", round=.15, mirror="x", blend=.012),
        box("stiffener", [0, y-.026, zm], [.32, .022, .05], HULL, round=.3, blend=.012)]))
    return ("Folding step, back on z=0. Two forked wall hinges, two forged arms on through pins, and a cast step pan with clipped front corners, a sunk "
            "tread field with four raised grip ribs, pivot lugs and a stiffener under it. Shown folded down.", layers(H=H, M=M))


def step_folding_ramp():
    H, F, M = [], [], []
    X = .27
    hy, hz, a = -.08, .075, 18.0
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    world = lambda y, z: (hy+y*c-z*s, hz+y*s+z*c)        # ramp frame: origin on the hinge pin, +z down the slope
    top, lug = (.12, .075), world(.045, .36)
    for sx, n in ((-1, "l"), (1, "r")):
        wall_clevis(f"hinge_{n}", sx*X, -.135, .175, [top[0], hy], hz, H, M)
        M += [bolt(f"wall_bolt_{n}", (sx*X, .02, .026), .014)]
        d = math.dist(top, lug); at = lambda t: (top[0]+(lug[0]-top[0])*t/d, top[1]+(lug[1]-top[1])*t/d)
        F.append(grp(f"damper_{n}", [cyl("eye_high", [sx*X, *top], .03, .034, FRAME, axis="x", round=.15),
                                     rod("tube", at(.015), at(d*.6), .023, FRAME, x=sx*X),
                                     rod("gland", at(d*.57), at(d*.63), .028, FRAME, x=sx*X, round=.2)]))
        M += [rod(f"rod_{n}", at(d*.6), at(d-.015), .013, STEEL, x=sx*X),
              cyl(f"eye_low_{n}", [sx*X, *lug], .028, .034, STEEL, axis="x", round=.15),
              cyl(f"lug_pin_{n}", [sx*.255, *lug], .013, .072, STEEL, axis="x", round=.25)]
    L_, W = .62, .45
    slots = [box(f"slot{i}", [0, 0, z], [.30, .2, .036], HULL_D, mode="sub", round=.45) for i, z in enumerate((.105, .175, .245, .315, .385, .455, .525))]
    ramp = grp("ramp", [
        box("plate", [0, 0, .02+L_/2], [W, .03, L_-.04], HULL, round=.1),
        ycut(W, .03, L_-.04, 0, .02+L_/2, .05, HULL),
        *slots,
        box("rail", [.205, .02, .29], [.04, .028, .50], HULL, round=.3, blend=.006, mirror="x"),
        cyl("barrel", [0, 0, 0], .027, W+.02, HULL, axis="x", round=.1, blend=.01),
        box("barrel_web", [0, 0, .025], [W, .026, .05], HULL, blend=.01),
        cyl("knuckle", [X-.02, 0, 0], .03, .05, HULL, axis="x", round=.15, mirror="x", blend=.008),
        cyl("lug", [.225, .045, .36], .032, .034, HULL, axis="x", round=.15, mirror="x"),
        box("lug_web", [.215, .02, .36], [.028, .05, .075], HULL, round=.2, mirror="x", blend=.012),
        box("toe", [0, -.006, L_], [W-.11, .022, .03], HULL_L, round=.35, blend=.006)], at=[0, hy, hz], rotate=[a, 0, 0])
    H.append(ramp)
    M += [cyl("hinge_axle", [0, hy, hz], .017, 2*X+.04, STEEL, axis="x", round=.2)]
    return ("Drop-down ramp step, back on z=0. Two forked wall hinges, a slotted one-piece ramp plate with raised side rails, hinge barrel and damper lugs, "
            "held at 18 degrees by two dampers from the upper pins.", layers(H=H, F=F, M=M))


def link_triangle():
    H, F, M = [], [], []
    A, B, C = (.11, -.34), (.11, .34), (.78, .02)          # (y, z): front foot, rear foot, apex
    sides = [("base", A, B), ("back", B, C)]
    cheeks = grp("cheeks", [grp(n, [bar("plate", p, q, .09, .09, .045, HULL, x=.085)]) for n, p, q in sides] , mirror="x")
    web = []
    for n, p, q in sides:
        m = lambda t: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)
        web.append(bar(f"web_{n}", m(.32), m(.68), .03, .03, .14, HULL, blend=.016))
    hubs = [cyl(f"hub_{n}", [.089, *p], .11, .058, HULL, axis="x", round=.08, mirror="x", blend=.018) for n, p in (("a", A), ("b", B), ("c", C))]
    fields = [pocket(f"field_{n}", p, q, .09, .09, .107, HULL_D, m=.036, hp=.14, hq=.14) for n, p, q in sides]
    H.append(grp("arm", [cheeks, *web, *hubs, *fields]))
    # damper on the third side, its eyes between the cheeks on the same pins
    d = math.dist(A, C); at = lambda t: (A[0]+(C[0]-A[0])*t/d, A[1]+(C[1]-A[1])*t/d)
    eye("damper_low", A, H, F, M, [rod("neck", at(.07), at(.17), .05, HULL, blend=.02)])
    eye("damper_high", C, H, F, M, [rod("neck", at(d-.17), at(d-.07), .042, HULL, blend=.02)])
    H.append(grp("damper", [rod("tube", at(.15), at(d*.56), .055, HULL_L),
                            rod("cap", at(.15), at(.2), .065, HULL_L, round=.15, blend=.008),
                            rod("band", at(d*.36), at(d*.40), .064, HULL_L, round=.15, blend=.006),
                            rod("gland", at(d*.53), at(d*.59), .068, HULL_L, round=.12, blend=.006)]))
    M.append(rod("rod", at(d*.58), at(d-.15), .032, STEEL))
    for n, p in (("a", A), ("b", B), ("c", C)):
        pins(n, p, .118, M, F, bush=n == "b")
        F.append(cyl(f"groove_{n}", [.119, *p], .082, .012, FRAME, axis="x", mirror="x"))
    return ("Triangular suspension arm, pins along x (dia .08, kit eye and fork sizes), stands on its two lower hubs. Two twin-plate arms forged in one piece "
            "with sunk pockets, cross webs and hubs; the third side is a damper whose eyes sit between the cheeks on the same pins.", layers(H=H, F=F, M=M))


def strut_adjustable():
    H, F, M = [], [], []
    top = .90
    for n, y0, s in (("base", 0, 1), ("head", top, -1)):
        Y = lambda v: y0+s*v
        p = .17
        kids = [box("plate", [0, Y(.017), 0], [.28, .034, .26], HULL, round=.06),
                box("corner", [.14, Y(.017), .13], [.06, .2, .06], HULL, mode="sub", rotate=[0, 45, 0], mirror="xz")]
        for side, sx in (("l", -1), ("r", 1)):
            kids += [box(f"cheek_{side}", [sx*.085, Y((.02+p)/2), 0], [.05, p-.02, .13], HULL, blend=.014),
                     cyl(f"nose_{side}", [sx*.085, Y(p), 0], .075, .05, HULL, axis="x", round=.08, blend=.008),
                     cyl(f"boss_{side}", [sx*.112, Y(p), 0], .055, .012, HULL, axis="x", round=.1, blend=.004)]
        H.append(grp(n, kids))
        pins(f"{n}_pin", (Y(p), 0), .118, M, F, bush=False)
        M += [cyl(f"{n}_bolt{i}", [x, Y(.038), z], .022, .02, STEEL, round=.3) for i, (x, z) in enumerate(((-.095, -.09), (.095, -.09), (-.095, .09), (.095, .09)))]
    for n, y, d in (("low", .17, 1), ("high", top-.17, -1)):
        eye(f"eye_{n}", (y, 0), H, F, M, [cyl("neck", [0, y+d*.105, 0], .052, .05, HULL, blend=.02),
                                          cyl("seat", [0, y+d*.13, 0], .062, .018, HULL, round=.15, blend=.006)])
    mid = top/2
    M += [cyl("thread", [0, mid, 0], .028, .30, STEEL),
          cyl("ridges_low", [0, .345, 0], .034, .006, STEEL, round=.3, repeat=lin(ny=4, sy=.012)),
          cyl("ridges_high", [0, top-.345, 0], .034, .006, STEEL, round=.3, repeat=lin(ny=4, sy=.012)),
          S("polygon", "jam_low", [0, .312, 0], [.11, .026, .11], STEEL, points=6),
          S("polygon", "jam_high", [0, top-.312, 0], [.11, .026, .11], STEEL, points=6)]
    H.append(grp("buckle", [cyl("barrel", [0, mid, 0], .056, .13, HULL_L, round=.08),
                            cyl("end_low", [0, mid-.07, 0], .064, .03, HULL_L, round=.15, blend=.006),
                            cyl("end_high", [0, mid+.07, 0], .064, .03, HULL_L, round=.15, blend=.006),
                            box("window", [0, mid, 0], [.052, .085, .2], HULL_D, mode="sub", round=.6),
                            cyl("core", [0, mid, 0], .028, .13, STEEL)]))
    return ("Turnbuckle strut, base plate on y=0, head plate on top. Two cast clevis plates with kit pins, two eyes, a threaded rod with jam nuts and an open "
            "turnbuckle barrel you can see the thread through.", layers(H=H, F=F, M=M))


def strut_ball_ends():
    H, F, M = [], [], []
    lo, hi = .10, 1.08
    for n, y, d in (("low", lo, 1), ("high", hi, -1)):
        H.append(grp(f"yoke_{n}", [
            cyl("cross", [0, y, 0], .058, .15, HULL, axis="x"),
            cyl("hub", [.105, y, 0], .10, .07, HULL, axis="x", round=.08, mirror="x", blend=.012),
            cyl("flange", [.068, y, 0], .08, .016, HULL, axis="x", round=.15, mirror="x", blend=.008),
            cyl("stem", [0, y+d*.10, 0], .05, .12, HULL, blend=.022),
            cyl("seat", [0, y+d*.155, 0], .072, .03, HULL, round=.15, blend=.008),
            cyl("face", [.145, y, 0], .072, .024, HULL, axis="x", mode="sub", blend=.003, mirror="x")]))
        F.append(cyl(f"bush_{n}", [.134, y, 0], .055, .016, FRAME, axis="x", round=.2, mirror="x"))
        M += [cyl(f"pin_{n}", [0, y, 0], .034, .30, STEEL, axis="x", round=.15),
              S("polygon", f"cap_{n}", [.152, y, 0], [.064, .022, .064], STEEL, points=6, axis="x", mirror="x")]
    H.append(grp("damper", [cyl("body", [0, .65, 0], .11, .36, HULL_L, round=.04),
                            cyl("cap_low", [0, .475, 0], .125, .06, HULL_L, round=.15, blend=.006),
                            cyl("cap_high", [0, .83, 0], .125, .07, HULL_L, round=.15, blend=.006),
                            cyl("shoulder", [0, .88, 0], .085, .05, HULL_L, round=.3, blend=.02),
                            cyl("neck", [0, .91, 0], .052, .08, HULL_L, blend=.018),
                            cyl("boss", [.10, .65, 0], .032, .04, HULL_L, axis="x", round=.2, blend=.012)]))
    M.append(cyl("rod", [0, .355, 0], .045, .20, STEEL))
    F += [cyl("wiper", [0, .433, 0], .075, .03, FRAME, round=.2),
          cyl("rod_boot", [0, .275, 0], .062, .05, FRAME, round=.2),
          cyl("boot_groove", [0, .305, 0], .054, .02, FRAME, round=.1),
          cyl("plug", [.122, .65, 0], .018, .016, FRAME, axis="x", round=.3)]
    return ("Strut with twin hubs, standing on the lower pair, pins along x (dia .07 through dia .20 hubs). Two one-piece cross yokes with faced hubs, a fat "
            "damper body with collared caps, and a chromed rod into the lower yoke.", layers(H=H, F=F, M=M))


TYPES = {"access/extinguisher": extinguisher, "access/ladder_grab": ladder_grab, "access/ladder_platform": ladder_platform,
         "access/ladder_rungs_flat": ladder_rungs_flat, "access/railing": railing, "access/step_folding": step_folding,
         "access/step_folding_ramp": step_folding_ramp, "actuators/link_triangle": link_triangle,
         "actuators/strut_adjustable": strut_adjustable, "actuators/strut_ball_ends": strut_ball_ends}

if __name__ == "__main__":
    import re
    for t in sys.argv[1:] or TYPES:
        d = PARTS / t / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json") if re.fullmatch(r"c\d+", p.stem)]
        out = d / f"c{max(nums, default=0)+1:02}.json"
        about, ls = TYPES[t]()
        out.write_text(json.dumps({"about": about, "layers": ls}, indent=1))
        print(t, out.stem)
