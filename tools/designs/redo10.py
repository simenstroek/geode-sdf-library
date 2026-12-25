"""REDO10: everyday, food and vehicles redo (motorcycle ... sun).
Usage: python tools/designs/redo10.py [type[:cNN] ...]   (writes candidates/cNN.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

DIRS = {"motorcycle": "vehicles/props/vehicles/motorcycle", "trailer": "vehicles/props/vehicles/trailer",
        "library": "everyday/architecture/buildings/library", "restaurant": "everyday/architecture/buildings/restaurant",
        "store": "everyday/architecture/buildings/store", "toy_robot": "everyday/props/toys/toy_robot",
        "baseball_bat": "everyday/props/toys/baseball_bat", "gift_box": "everyday/props/containers/gift_box",
        "lemonade": "food/props/food/lemonade", "diamond": "everyday/props/nature/diamond",
        "moon": "everyday/props/nature/moon", "sun": "everyday/props/nature/sun"}
FUN = {}
def design(t, c):
    def f(fn): FUN.setdefault(t, {})[c] = fn; return fn
    return f
def r4(v): return round(float(v), 5)
def P(*v): return [r4(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def old(t):
    """The present tags: what the game depends on."""
    return json.loads((ROOT / DIRS[t] / "meta.json").read_text(encoding="utf-8"))["tags"]
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def spl(n, pts, c, **k): return {"name": n, "points": [P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def plane(n, normal, point, c, big, **k):
    """Intersect cutter: keeps the side of the plane through `point` that lies against `normal`."""
    l = math.hypot(*normal); nx, ny, nz = (q/l for q in normal)
    ctr = [p-v*big/2 for p, v in zip(point, (nx, ny, nz))]
    k.setdefault("mode", "intersect")
    return box(n, P(*ctr), [r4(big)]*3, c, rotate=P(-math.degrees(math.asin(max(-1, min(1, ny)))), math.degrees(math.atan2(nx, nz)), 0), **k)
def poly(n, pts, z0, z1, c, **k):
    """Convex outline [(x, y)] (either winding) extruded from z0 to z1."""
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])) < 0: pts = pts[::-1]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; w, h = max(xs)-min(xs), max(ys)-min(ys); big = 2.2*max(w, h, z1-z0)
    kids = [box("body", P((max(xs)+min(xs))/2, (max(ys)+min(ys))/2, (z0+z1)/2), P(w, h, z1-z0), c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dx, dy = b[0]-a[0], b[1]-a[1]
        if abs(dx) < 1e-6 or abs(dy) < 1e-6: continue
        ang = math.degrees(math.atan2(-dx, dy)); l = math.hypot(dx, dy); nx, ny = dy/l, -dx/l
        kids.append(box(f"edge{i}", P((a[0]+b[0])/2-nx*big/2, (a[1]+b[1])/2-ny*big/2, (z0+z1)/2), P(big, big, big), c, rotate=[0, 0, r4(ang)], mode="intersect"))
    return grp(n, kids, **k)
def side(n, pts, hx, c, x=0, **k):
    """Convex side outline [(z, y)] extruded across x from x-hx to x+hx."""
    return grp(n, [poly("outline", pts, -hx, hx, c)], at=[x, 0, 0], rotate=[0, -90, 0], **k)
def front(n, pts, z0, z1, c, **k): return poly(n, pts, z0, z1, c, **k)
def rrect(n, w, h, r, z0, z1, c, at=(0, 0, 0), rd=0, **k):
    """Rectangle w x h (x-y) with corner radius r, extruded from z0 to z1."""
    z, d = (z0+z1)/2, z1-z0
    return grp(n, [box("wide", P(0, 0, z), P(w, h-2*r, d), c), box("tall", P(0, 0, z), P(w-2*r, h, d), c),
                   *[cyl(f"corner{i}", P(sx*(w/2-r), sy*(h/2-r), z), r4(r), r4(d), c, axis="z", round=rd) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]], at=P(*at), **k)
def onside(n, kids, x, z=0, y=0, **k):
    """Things drawn facing +Z (at the origin plane) laid on the +x side: local x becomes -z."""
    return grp(n, kids, at=P(x, y, z), rotate=[0, 90, 0], **k)
def ringz(n, ro, ri, z0, z1, c, at=(0, 0, 0), rd=0, **k):
    return grp(n, [cyl("o", [0, 0, (z0+z1)/2], ro, z1-z0, c, axis="z", round=rd), cyl("i", [0, 0, (z0+z1)/2], ri, z1-z0+.2, c, axis="z", mode="sub")], at=P(*at), **k)
def ringx(n, ro, ri, w, c, at=(0, 0, 0), rd=0, **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, w, c, axis="x", round=rd), cyl("i", [0, 0, 0], ri, w+.3, c, axis="x", mode="sub")], at=P(*at), **k)
def ringy(n, ro, ri, h, c, at=(0, 0, 0), rd=0, **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, h, c, round=rd), cyl("i", [0, 0, 0], ri, h+.3, c, mode="sub")], at=P(*at), **k)
def pipe(n, pts, r, c, **k):
    """A bent tube as a chain of straight rods with a ball at each bend."""
    kids = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        kids.append(rod(f"run{i}", a, b, r, c, .05))
        if i: kids.append(ball(f"bend{i}", P(*a), r4(2*r), c))
    return grp(n, kids, **k)

# ============================================================== MOTORCYCLE
RY, ZF, ZR = .315, .71, -.69

def moto_wheel(z, w, discs, sprocket):
    R = RY; TY, RIM, SP, DISC, HUB = "#222428", "#34373d", "#3b3f46", "#b9bfc6", "#1d1f23"
    h = w/2
    prof = [[R-.105, -h], [R-.07, -h*.97], [R-.035, -h*.86], [R-.01, -h*.55], [R, 0], [R-.01, h*.55], [R-.035, h*.86], [R-.07, h*.97], [R-.105, h]]
    tyre = [lathe("tyre", [0, RY, z], [[r4(a), r4(b)] for a, b in prof], TY, rotate=[0, 0, 90]),
            cyl("bore", [0, RY, z], R-.1, .4, TY, axis="x", mode="sub"),
            cyl("centre_groove", [0, RY, z], R+.004, .012, "#0f1012", axis="x", mode="seam", blend=.008),
            grp("tread", [grp("pair", [box("slot", [h*.55, 0, 0], [h*.62, .02, .010], "#0f1012", rotate=[0, 35, 0])], mirror="x")], at=[0, RY, z], repeat=rad(22, R-.008, "x"), mode="sub")]
    ro = R-.098
    st = [ringx("rim", ro, ro-.035, w*.62, RIM, at=(0, RY, z), rd=.2),
          grp("rim_lips", [ringx("lip", ro+.006, ro-.012, .014, "#8c939b", at=(w*.31, 0, 0), rd=.4)], at=[0, RY, z], mirror="x"),
          grp("spokes", [box("spoke_a", [0, (ro-.02)/2, .016], [.02, ro-.035, .017], SP, rotate=[7, 0, 0], round=.2),
                         box("spoke_b", [0, (ro-.02)/2, -.016], [.02, ro-.035, .017], SP, rotate=[-7, 0, 0], round=.2)], at=[0, RY, z], repeat=rad(5, 0, "x")),
          cyl("hub", [0, RY, z], .055, .11, HUB, axis="x", round=.15),
          cyl("axle", [0, RY, z], .019, .25, "#9ba2aa", axis="x", round=.25)]
    for s in discs:
        st.append(grp("disc", [cyl("plate", [0, 0, 0], .155, .012, DISC, axis="x", round=.1), cyl("centre", [0, 0, 0], .09, .1, DISC, axis="x", mode="sub"),
                               grp("holes", [cyl("hole", [0, 0, 0], .011, .1, "#5a6068", axis="x")], repeat=rad(14, .122, "x"), mode="sub"),
                               grp("carrier", [box("arm", [0, .065, 0], [.016, .09, .022], HUB, round=.2)], repeat=rad(6, 0, "x")),
                               grp("bolts", [cyl("bolt", [0, 0, 0], .009, .024, "#c9ced4", axis="x", round=.3)], repeat=rad(6, .095, "x"))], at=[s, RY, z]))
    if sprocket:
        st.append(grp("sprocket", [cyl("plate", [0, 0, 0], .1, .012, "#8d939a", axis="x"), grp("gaps", [cyl("g", [0, 0, 0], .009, .1, "#4a4f55", axis="x")], repeat=rad(28, .1, "x"), mode="sub"),
                                   grp("lightening", [cyl("h", [0, 0, 0], .02, .1, "#4a4f55", axis="x")], repeat=rad(5, .062, "x"), mode="sub")], at=[sprocket, RY, z]))
    return tyre, st

@design("motorcycle", "c03")
def motorcycle():
    RED, RED_D, BLK, FRAME, SILVER, CHROME, ENG, SEAT = "#d32a25", "#9d1b19", "#1c1d20", "#2a2c31", "#aeb4bb", "#d6dbe0", "#4b4f56", "#222126"
    # ---- painted body: frame, tank, tail, side panels, hugger
    body = []
    # tank: a full shoulder forward, waisting to the seat, knee hollows cut in
    body.append(grp("tank", [ball("shell", [0, .862, .10], [.30, .235, .50], RED, rotate=[-7, 0, 0]),
                             ball("shoulder", [0, .885, .185], [.35, .205, .27], RED, blend=.055),
                             ball("waist", [0, .83, -.09], [.19, .15, .24], RED, blend=.06),
                             plane("under", (0, -1, .10), (0, .80, .1), BLK, 2),
                             grp("knees", [ball("knee", [.20, .815, -.055], [.14, .17, .24], RED_D)], mirror="x", mode="sub"),
                             cyl("tank_seam", [0, .835, .08], .62, .002, RED_D, mode="seam", blend=.0, rotate=[7, 0, 0])]))
    body += [cyl("filler_ring", [0, .985, .10], .042, .018, SILVER, round=.3, rotate=[-4, 0, 0]), cyl("filler", [0, .992, .10], .029, .018, BLK, round=.4, rotate=[-4, 0, 0])]
    # tank shrouds
    body.append(grp("shroud", [side("panel", [(.33, .855), (.27, .72), (.10, .63), (.06, .70), (.19, .85)], .012, RED, x=.135),
                               side("vent", [(.27, .80), (.245, .74), (.14, .70), (.20, .79)], .006, BLK, x=.150)], mirror="x"))
    # tail: a sharp wedge rising behind the seat
    body.append(grp("tail", [side("wedge", [(-.20, .72), (-.54, .755), (-.94, .915), (-.93, .955), (-.50, .87), (-.20, .80)], .12, RED),
                             ball("taper", [0, .84, -.48], [.23, .5, 1.12], RED, mode="intersect"),
                             side("crease", [(-.30, .755), (-.56, .785), (-.86, .905), (-.56, .80), (-.30, .765)], .2, RED_D, mode="seam", blend=.008)]))
    body.append(grp("side_panel", [side("tri", [(.02, .775), (-.42, .775), (-.25, .56), (-.06, .55)], .014, RED, x=.118),
                                   side("inlay", [(-.06, .735), (-.33, .74), (-.23, .61), (-.10, .60)], .006, BLK, x=.134),
                                   cyl("screw", [.14, .72, -.28], .012, .012, SILVER, axis="x", round=.4)], mirror="x"))
    # frame: head tube, twin spars, cradle and subframe
    body.append(rod("head_tube", (0, .93, .365), (0, .77, .46), .042, FRAME, .1))
    body.append(grp("rails", [pipe("spar", [(.035, .86, .40), (.105, .74, .17), (.115, .56, -.17), (.11, .42, -.21)], .028, FRAME),
                              pipe("cradle", [(.03, .80, .43), (.09, .60, .30), (.095, .28, .17), (.10, .25, -.08), (.11, .42, -.21)], .019, FRAME),
                              pipe("sub", [(.105, .72, .02), (.085, .78, -.35), (.065, .87, -.76)], .019, FRAME),
                              rod("stay", (.11, .50, -.20), (.082, .79, -.46), .016, FRAME),
                              side("pivot_plate", [(-.14, .55), (-.26, .50), (-.25, .37), (-.15, .36)], .012, FRAME, x=.115),
                              cyl("pivot_cap", [.133, .43, -.21], .027, .022, SILVER, axis="x", round=.35),
                              rod("peg", (.12, .375, -.11), (.235, .375, -.11), .019, BLK, .4),
                              side("peg_hanger", [(-.13, .44), (-.19, .44), (-.13, .36), (-.09, .37)], .009, SILVER, x=.125),
                              rod("pillion_peg", (.11, .55, -.46), (.20, .55, -.46), .014, BLK, .4),
                              rod("pillion_hanger", (.10, .73, -.33), (.115, .55, -.46), .011, SILVER)], mirror="x"))
    body += [box("battery_box", [0, .66, -.22], [.17, .20, .22], BLK, round=.25), box("airbox", [0, .77, .02], [.19, .13, .24], BLK, round=.3),
             box("undertray", [0, .775, -.50], [.13, .05, .42], BLK, round=.4, rotate=[9, 0, 0])]
    # rear hugger, plate holder, lamp and indicators
    body.append(grp("hugger", [ringx("band", RY+.055, RY+.035, .205, BLK, at=(0, RY, ZR)), plane("keep_top", (0, -1, -.15), (0, .50, ZR), BLK, 2),
                               plane("keep_front", (0, -.3, -1), (0, .47, ZR+.14), BLK, 2), plane("keep_back", (0, 0, 1), (0, .5, ZR-.20), BLK, 2)]))
    body += [rod("plate_arm", (0, .86, -.82), (0, .66, -1.03), .022, BLK), box("plate", [0, .625, -1.045], [.19, .13, .014], BLK, round=.1, rotate=[20, 0, 0]),
             box("plate_face", [0, .626, -1.056], [.16, .10, .008], "#e6e8ea", round=.1, rotate=[20, 0, 0]),
             box("tail_lamp", [0, .93, -.945], [.11, .042, .045], "#ff3b30", round=.6),
             grp("rear_blinker", [rod("stalk", (.02, .76, -.94), (.12, .765, -.955), .010, BLK), ball("lens", [.135, .766, -.957], [.055, .040, .065], "#ff9d1e"),
                                  ball("housing", [.122, .765, -.94], [.04, .044, .05], BLK)], mirror="x")]
    # ---- engine and pipes
    eng = [grp("crankcase", [cyl("drum", [0, .385, -.015], .135, .27, ENG, axis="x", round=.2), cyl("front_drum", [0, .37, .10], .095, .25, ENG, axis="x", round=.2, blend=.02),
                             box("gearbox", [0, .39, -.10], [.22, .18, .16], ENG, round=.3, blend=.02),
                             box("sump", [0, .265, .03], [.17, .07, .22], FRAME, round=.25),
                             cyl("split", [0, .385, .0], .2, .004, BLK, axis="x", mode="seam", blend=.006)])]
    eng.append(grp("barrels", [box("core", [0, .0, 0], [.24, .235, .15], ENG, round=.1),
                               box("fin", [0, -.012, 0], [.315, .015, .215], SILVER, round=.15, repeat=lin(1, 6, 1, 0, .031, 0)),
                               box("fin_splits", [0, -.01, .11], [.006, .2, .04], BLK, mode="sub", repeat=lin(3, 1, 1, .075, 0, 0)),
                               box("head", [0, .135, 0], [.29, .06, .19], ENG, round=.25),
                               box("cam_cover", [0, .180, 0], [.27, .055, .15], FRAME, round=.6),
                               grp("plug", [cyl("p", [.09, .205, 0], .016, .02, SILVER, round=.3)], mirror="x")], at=[0, .555, .085], rotate=[17, 0, 0]))
    cover = lambda n, x, y, z, r: [cyl(f"{n}_plate", [x, y, z], r, .045, SILVER, axis="x", round=.45), ringx(f"{n}_step", r*.66, r*.52, .014, ENG, at=(x+math.copysign(.022, x), y, z)),
                                   cyl(f"{n}_cap", [x+math.copysign(.024, x), y, z], r*.28, .016, CHROME, axis="x", round=.4),
                                   grp(f"{n}_bolts", [cyl("b", [0, 0, 0], .0085, .016, CHROME, axis="x", round=.3)], at=[x+math.copysign(.02, x), y, z], repeat=rad(6, r*.84, "x"))]
    eng += cover("clutch", -.142, .385, -.025, .11) + cover("stator", .142, .39, -.005, .095)
    eng += [cyl("drive_sprocket", [.135, .39, -.14], .045, .014, FRAME, axis="x")]
    # four headers sweeping down into a collector, then a megaphone on the right
    for i, x in enumerate((-.105, -.038, .038, .105)):
        eng.append(spl(f"header{i}", [(x, .60, .175, .022), (x*1.05, .57, .27, .022), (x*1.08, .45, .315, .022), (x*1.05, .31, .285, .022), (x*.8, .215, .19, .022), (x*.5-.03, .195, .06, .023)], "#c3c6c8"))
        eng.append(rod(f"collar{i}", (x, .607, .16), (x*1.02, .595, .205), .030, CHROME, .3))
    eng += [spl("collector", [(-.03, .195, .06, .037), (-.07, .20, -.12, .035), (-.15, .255, -.32, .030), (-.175, .31, -.45, .030)], "#c3c6c8"),
            rod("muffler", (-.178, .312, -.46), (-.205, .475, -.90), .062, SILVER, .15), rod("muffler_band", (-.181, .333, -.515), (-.183, .345, -.545), .067, FRAME, .2),
            rod("muffler_cap", (-.204, .470, -.885), (-.208, .495, -.95), .058, FRAME, .2), rod("muffler_bore", (-.206, .480, -.90), (-.212, .510, -.99), .031, "#101113", .0, mode="sub"),
            rod("muffler_hanger", (-.11, .56, -.62), (-.185, .43, -.77), .012, FRAME),
            # radiator, its guard and hoses
            box("radiator", [0, .60, .285], [.25, .15, .035], FRAME, round=.1, rotate=[10, 0, 0]),
            box("rad_slots", [0, .60, .30], [.21, .008, .03], BLK, mode="sub", rotate=[10, 0, 0], repeat=lin(1, 5, 1, 0, .026, 0))]
    # swing arm, chain, shocks, side stand
    swing = [grp("arm", [side("beam", [(-.18, .455), (-.19, .385), (-.71, .29), (-.74, .33), (-.70, .355)], .019, SILVER, x=.105),
                         side("beam_cut", [(-.30, .41), (-.60, .345), (-.58, .33), (-.32, .385)], .03, FRAME, x=.125, mode="sub"),
                         cyl("adjuster", [.132, RY, ZR], .026, .02, CHROME, axis="x", round=.3)], mirror="x"),
             cyl("cross", [0, .41, -.29], .025, .2, SILVER, axis="x")]
    swing.append(grp("chain", [rod("top", (0, .438, -.14), (0, .418, ZR), .0085, "#55585e", .0), rod("bottom", (0, .343, -.14), (0, .213, ZR+.02), .0085, "#55585e", .0),
                               grp("links_top", [ball("l", [0, 0, 0], [.02, .022, .024], "#80868e")], at=[0, .428, -.415], rotate=[-2.1, 0, 0], repeat=lin(1, 1, 16, 0, 0, .033)),
                               grp("links_bottom", [ball("l", [0, 0, 0], [.02, .022, .024], "#80868e")], at=[0, .278, -.40], rotate=[13.4, 0, 0], repeat=lin(1, 1, 16, 0, 0, .033))], at=[.128, 0, 0]))
    swing.append(grp("chain_guard", [side("g", [(-.20, .49), (-.55, .47), (-.56, .445), (-.20, .465)], .02, BLK, x=.125)]))
    a, b = (.0, .355, -.585), (.0, .755, -.43)
    u = [(q-p) for p, q in zip(a, b)]; l = math.hypot(*u); u = [q/l for q in u]; tilt = math.degrees(math.atan2(u[2], u[1]))
    at = lambda d: (0, a[1]+u[1]*d, a[2]+u[2]*d)
    swing.append(grp("shock", [rod("rod", a, b, .014, CHROME), rod("body", at(.22), at(.40), .026, SILVER, .2), rod("foot", at(-.02), at(.05), .022, FRAME),
                               grp("coils", [ringy("coil", .033, .018, .013, RED, rd=.6)], at=P(*at(.15)), rotate=[r4(tilt), 0, 0], repeat=lin(1, 7, 1, 0, .027, 0)),
                               cyl("eye_top", P(*b), .025, .06, FRAME, axis="x", round=.3), cyl("eye_low", P(*a), .025, .06, FRAME, axis="x", round=.3)], at=[.142, 0, 0], mirror="x"))
    swing += [rod("stand", (.11, .30, -.02), (.305, .022, -.10), .017, FRAME), box("stand_foot", [.31, .012, -.11], [.085, .024, .11], FRAME, round=.3),
              rod("stand_tang", (.27, .075, -.085), (.33, .085, -.06), .009, FRAME), cyl("stand_pivot", [.11, .30, -.02], .027, .05, SILVER, axis="x", round=.3),
              rod("shift_lever", (.155, .36, -.02), (.205, .33, .09), .010, SILVER), rod("shift_peg", (.18, .33, .09), (.235, .33, .09), .012, BLK)]
    # ---- front end (turns)
    def fk(y, x=.0): return (x, y, .71-(y-RY)*.555)       # the fork line, raked
    hb = [grp("fork", [rod("slider", fk(RY-.03, .096), fk(.58, .096), .031, "#26282c", .2), rod("dust_seal", fk(.575, .096), fk(.605, .096), .034, BLK, .3),
                       rod("stanchion", fk(.58, .096), fk(1.0, .096), .022, CHROME, .1), rod("top_cap", fk(.99, .096), fk(1.025, .096), .028, FRAME, .3),
                       cyl("axle_boss", P(.103, RY, ZF), .040, .05, "#26282c", axis="x", round=.3), cyl("axle_nut", P(.133, RY, ZF), .019, .016, SILVER, axis="x", round=.2),
                       box("caliper", [.082, .385, .585], [.048, .105, .07], "#c8a23a", round=.35, rotate=[-32, 0, 0]),
                       rod("fender_stay", fk(.50, .09), (.072, .60, .62), .012, FRAME)], mirror="x"),
          grp("yoke_low", [box("y", [0, 0, 0], [.255, .045, .085], FRAME, round=.45)], at=P(*fk(.785)), rotate=[-29, 0, 0]),
          grp("yoke_top", [box("y", [0, 0, 0], [.265, .038, .08], SILVER, round=.45)], at=P(*fk(.955)), rotate=[-29, 0, 0]),
          rod("stem", fk(.76), fk(.99), .025, FRAME), rod("stem_nut", fk(.97), fk(.99), .03, CHROME, .3),
          # front mudguard hugging the tyre
          grp("fender", [ringx("shell", RY+.045, RY+.012, .165, RED, at=(0, RY, ZF), rd=.15),
                         plane("front_end", (0, -.66, .75), (0, RY+.17, ZF+.30), RED, 3), plane("rear_end", (0, -.20, -1), (0, RY+.2, ZF-.23), RED, 3),
                         plane("low", (0, -1, 0), (0, RY+.12, ZF), RED, 3),
                         box("rib", [0, RY+.36, ZF], [.07, .03, .55], RED_D, mode="seam", blend=.007)]),
          # headlamp bowl, chrome ring and lens
          grp("headlamp", [ball("bowl", [0, 0, -.035], [.185, .185, .17], BLK), plane("face", (0, 0, 1), (0, 0, .025), BLK, 2),
                           ringz("ring", .094, .072, .012, .045, CHROME, rd=.4), ball("lens", [0, 0, .022], [.146, .146, .065], "#fff6d0"),
                           ball("bulb", [0, 0, .052], [.05, .05, .014], "#ffffff")], at=[0, .862, .555]),
          grp("lamp_bracket", [rod("arm", fk(.86, .10), (.085, .862, .53), .012, FRAME)], mirror="x"),
          grp("blinker", [rod("stalk", (.09, .835, .515), (.175, .835, .515), .011, BLK), ball("housing", [.19, .835, .505], [.05, .046, .065], BLK),
                          ball("lens", [.195, .835, .528], [.046, .042, .042], "#ff9d1e")], mirror="x"),
          grp("dials", [cyl("pod", [.048, 0, 0], .045, .06, BLK, round=.3), cyl("face", [.048, .031, 0], .034, .006, "#d9dde2", round=.2),
                        box("needle", [.052, .035, .006], [.006, .006, .032], "#e0342c", rotate=[0, 35, 0])], at=[0, .985, .475], rotate=[-32, 0, 0], mirror="x"),
          # bars
          grp("bar", [pipe("tube", [(.0, 1.005, .345), (.075, 1.01, .345), (.14, 1.065, .32), (.27, 1.07, .295)], .0145, FRAME),
                      box("riser", [.05, .99, .345], [.04, .05, .045], SILVER, round=.3),
                      box("switch", [.265, 1.07, .296], [.05, .05, .05], BLK, round=.3), box("start", [.265, 1.10, .296], [.022, .014, .022], "#e0342c", round=.3),
                      rod("lever", (.255, 1.072, .335), (.375, 1.066, .345), .008, SILVER), rod("lever_root", (.26, 1.07, .30), (.255, 1.072, .34), .011, FRAME),
                      box("reservoir", [.21, 1.11, .31], [.05, .03, .045], FRAME, round=.3),
                      rod("mirror_stem", (.215, 1.075, .31), (.30, 1.20, .30), .0095, BLK),
                      grp("mirror", [ball("shell", [0, 0, 0], [.125, .075, .05], BLK), plane("cut", (0, 0, -1), (0, 0, -.006), BLK, 1),
                                     ball("glass", [0, 0, -.006], [.108, .06, .012], "#a9c4d6")], at=[.335, 1.22, .295], rotate=[0, 12, 8])], mirror="x"),
          spl("brake_hose", [(.215, 1.10, .33, .01), (.17, .96, .50, .01), (.13, .74, .55, .01), (.115, .55, .57, .01), (.095, .40, .59, .01)], BLK)]
    grips = [grp("grip", [rod("g", (.285, 1.07, .294), (.395, 1.072, .288), .022, BLK, .25), rod("end", (.39, 1.072, .288), (.412, 1.072, .287), .020, "#5a5f66", .5),
                          ringx("flange", .027, .012, .01, BLK, at=(.29, 1.07, .294))], mirror="x")]
    seat = [grp("rider", [side("pad", [(.015, .85), (-.09, .775), (-.42, .775), (-.50, .875), (-.44, .885), (-.10, .87)], .13, SEAT),
                          ball("shape", [0, .815, -.24], [.27, .2, .62], SEAT, mode="intersect", blend=.015),
                          cyl("stitch", [0, .80, -.335], .5, .002, "#55535c", axis="z", mode="seam", blend=.004)]),
            grp("pillion", [side("pad", [(-.47, .845), (-.52, .92), (-.77, .955), (-.82, .945), (-.80, .915), (-.60, .855)], .095, SEAT),
                            ball("shape", [0, .90, -.64], [.20, .22, .46], SEAT, mode="intersect", blend=.02),
                            box("strap", [0, .9, -.62], [.3, .2, .028], "#45434c", mode="seam", blend=.006)])]
    tf, sf = moto_wheel(ZF, .11, (.064, -.064), None)
    tr, sr = moto_wheel(ZR, .165, (-.085,), .122)
    # the rear disc is smaller
    for g in sr:
        if g["name"] == "disc": g["size"] = .78
    t = old("motorcycle")
    t["parts"]["handlebar"].update(pivot=P(*fk(.86)), axis=P(0, .874, -.486))
    t["parts"]["wheel_1"].update(pivot=[0, RY, ZF], on="handlebar"); t["parts"]["wheel_2"].update(pivot=[0, RY, ZR])
    about = "Mass: a naked road bike, 1.4 m between axles. Tank with knee hollows, stepped two-part saddle, wedge tail; finned engine with side covers, four headers and a muffler; raked twin fork with yokes, headlamp, dials, bars, mirrors; swing arm, chain, two coil shocks, side stand; five twin-spoke wheels with discs."
    return about, t, [L("Steel", body, .3, .25), L("Steel_chrome", eng+swing, .3, .6), L("Leather_seat", seat, .75), L("Rubber_grips", grips, .85), L("Steel_handlebar", hb, .3, .35),
                      L("Rubber_wheel_1", tf, .85), L("Steel_wheel_1", sf, .35, .5), L("Rubber_wheel_2", tr, .85), L("Steel_wheel_2", sr, .35, .5)]


# ================================================================= TRAILER
THW, TF, TR = 1.12, .55, 2.50          # half width, floor, roof
def tbody(n, g, c, **k):
    """The caravan shell grown by g: rounded tail, a long curved nose, soft shoulders."""
    zr, y0, y1, r, q, w = -2.15-g, TF-g, TR+g, .24+g, .17+g, THW+g
    rear = grp("tail_outline", [box("main", [0, (y0+y1)/2, (zr+r+2.4)/2], [2*w+.02, y1-y0, 2.4-zr-r], c), box("end", [0, (y0+y1)/2, zr+r/2+.01], [2*w+.02, y1-y0-2*r, r+.02], c),
                                cyl("top_corner", [0, y1-r, zr+r], r, 2*w+.02, c, axis="x"), cyl("low_corner", [0, y0+r, zr+r], r, 2*w+.02, c, axis="x")])
    nose = grp("nose", [box("rear_half", [0, 1.5, -.83], [3, 3, 2.86], c), cyl("curve", [0, 1.28, .55], 1.58+g, 3, c, axis="x")], mode="intersect", blend=.10)
    cross = grp("section", [box("low", [0, (y0+y1-q)/2, 0], [2*w, y1-q-y0, 6], c), box("top", [0, y1-q/2-.005, 0], [2*(w-q), q+.01, 6], c), cyl("shoulder", [w-q, y1-q, 0], q, 6, c, axis="z", mirror="x")], mode="intersect", blend=.03)
    return grp(n, [rear, nose, cross], **k)

def caravan_wheel(x, z):
    R, y, s = .34, .34, math.copysign(1, x)
    prof = [[R-.115, -.098], [R-.06, -.095], [R-.02, -.08], [R, -.05], [R, .05], [R-.02, .08], [R-.06, .095], [R-.115, .098]]
    tyre = [lathe("tyre", [x, y, z], prof, "#26282c", rotate=[0, 0, 90]), cyl("bore", [x, y, z], R-.11, .4, "#26282c", axis="x", mode="sub"),
            grp("grooves", [ringx("g", R+.02, R-.007, .014, "#101114")], at=[x, y, z], mode="sub", repeat=lin(3, 1, 1, .042, 0, 0))]
    st = [ringx("rim", R-.105, R-.14, .165, "#c3c9cf", at=(x, y, z), rd=.15),
          cyl("dish", [x+s*.035, y, z], R-.13, .03, "#cfd5da", axis="x", round=.3),
          grp("slots", [cyl("slot", [0, 0, 0], .032, .2, "#4c535b", axis="x")], at=[x+s*.035, y, z], repeat=rad(8, .148, "x"), mode="sub"),
          cyl("hubcap", [x+s*.068, y, z], .078, .05, "#e1e5e9", axis="x", round=.6),
          grp("studs", [cyl("stud", [0, 0, 0], .014, .03, "#6b737c", axis="x", round=.4)], at=[x+s*.055, y, z], repeat=rad(5, .105, "x")),
          cyl("axle", [x-s*.04, y, z], .045, .16, "#565c63", axis="x")]
    return tyre, st

@design("trailer", "c02")
def trailer():
    WHITE, SEAM, TEAL, NAVY, FRAME, GREY, DARK, GLASS, STEEL = "#eef0ec", "#a9b0b4", "#2a9d96", "#2d4a6e", "#dfe3e6", "#8d959c", "#2c3036", "#47647a", "#8b9299"
    WZ = -.45
    arches = lambda c, r=.43: grp("arches", [cyl("arch", [THW, .36, WZ], r, .46, c, axis="x", mirror="x")], mode="sub")
    # window openings: (name, side, z centre, y centre, width, height)
    wins = [("dinette", 1, 1.28, 1.72, .56, .50), ("kitchen", 1, -.62, 1.86, .46, .30), ("bed", 1, -1.45, 1.76, .66, .44),
            ("lounge", -1, 1.02, 1.74, .86, .50), ("bunk", -1, -.35, 1.86, .46, .32), ("bath", -1, -1.42, 1.80, .50, .40)]
    def onface(s_, kids, z, y, **k): return grp("wall", kids, at=[s_*THW, y, z], rotate=[0, 90*s_, 0], **k)
    door_z, door_y, dw, dh = .42, 1.45, .66, 1.62
    cuts = [onface(s_, [rrect("hole", w, h, .09, -.035, .2, "#2b3742")], z, y, mode="sub") for _, s_, z, y, w, h in wins]
    door_hole = lambda c: onface(1, [rrect("hole", dw+.016, dh+.016, .10, -.07, .2, c)], door_z, door_y, mode="sub")
    def nose_window(n, w, h, r, y, out, inn, c, hole=None, **k):
        kids = [rrect("outline", w, h, r, .6, 3, c, at=(0, y, 0))]
        kids += [tbody("skin_limit", out, c, mode="intersect"), tbody("skin_inner", inn, c, mode="sub")]
        if hole: kids.append(rrect("inner", hole[0], hole[1], hole[2], .5, 3.2, c, at=(0, y, 0), mode="sub"))
        return grp(n, kids, **k)
    shell = [tbody("shell", 0, WHITE),
             box("skirt_seam", [0, .80, 0], [3, .002, 5], SEAM, mode="seam", blend=.010),
             box("end_seam_f", [0, 1.5, 1.44], [3, 3, .002], SEAM, mode="seam", blend=.008),
             box("end_seam_r", [0, 1.5, -1.90], [3, 3, .002], SEAM, mode="seam", blend=.008),
             arches(DARK), *cuts, door_hole(DARK),
             nose_window("front_hole", 1.62, .62, .14, 1.73, .1, -.035, "#2b3742", mode="sub")]
    body = [grp("shell", shell)]
    # stripes: thin skins standing proud, their steps make the colour edge
    stripe = [grp("stripes", [tbody("skin", .007, TEAL), box("bands", [0, 1.10, 0], [3, .15, 6], TEAL, mode="intersect"), tbody("inner", -.012, TEAL, mode="sub"), arches(TEAL), door_hole(TEAL)]),
              grp("pinstripe", [tbody("skin", .006, NAVY), box("band", [0, 1.245, 0], [3, .045, 6], NAVY, mode="intersect"), tbody("inner", -.012, NAVY, mode="sub"), arches(NAVY), door_hole(NAVY)])]
    body += stripe
    glass, glass_door = [], []
    for n, s_, z, y, w, h in wins:
        body.append(onface(s_, [rrect("o", w+.09, h+.09, .12, -.012, .022, FRAME, rd=.2), rrect("i", w-.02, h-.02, .08, -.1, .1, DARK, mode="sub")], z, y))
        body.append(onface(s_, [box("lid", [0, h/2+.075, .018], [w+.02, .045, .04], GREY, round=.4)], z, y))
        glass.append(onface(s_, [rrect("pane", w+.01, h+.01, .09, -.022, -.004, GLASS), box("glint", [-w*.22, h*.08, -.005], [.045, h*.75, .004], "#8fb1c6", rotate=[0, 0, -28])], z, y))
    body.append(nose_window("front_frame", 1.71, .71, .18, 1.73, .016, -.03, FRAME, hole=(1.56, .56, .11)))
    glass.append(nose_window("front_pane", 1.63, .63, .14, 1.73, -.006, -.026, GLASS))
    # rear window, lamps, bumper
    body += [rrect("rear_frame", 1.05, .50, .11, -2.175, -2.14, FRAME, at=(0, 1.78, 0))]
    body[-1] = grp("rear_window", [rrect("o", 1.05, .50, .11, -2.175, -2.14, FRAME, at=(0, 1.78, 0)), rrect("i", .94, .39, .07, -2.3, -2.0, DARK, at=(0, 1.78, 0), mode="sub")])
    glass.append(rrect("rear_pane", .96, .41, .08, -2.162, -2.148, GLASS, at=(0, 1.78, 0)))
    body += [grp("tail_lamps", [rrect("housing", .15, .34, .05, -2.172, -2.14, DARK, at=(.86, .92, 0)), rrect("red", .11, .15, .04, -2.19, -2.165, "#d8332b", at=(.86, .99, 0), rd=.2),
                                rrect("amber", .11, .09, .035, -2.19, -2.165, "#f2a01e", at=(.86, .84, 0), rd=.2)], mirror="x"),
             grp("top_lamps", [box("r", [.82, 2.30, -2.16], [.14, .045, .035], "#d8332b", round=.6)], mirror="x"),
             box("plate_panel", [0, .93, -2.155], [.54, .15, .025], FRAME, round=.1),
             grp("front_lamps", [box("marker", [.74, 2.265, 1.63], [.13, .045, .07], "#f2a01e", round=.8, rotate=[36, 0, 0]),
                                 box("low", [.80, .90, 2.085], [.17, .075, .05], "#f4f4e8", round=.8, rotate=[-10, 0, 0])], mirror="x"),
             # awning rails and a lip round each wheel arch
             box("awning_rail", [THW+.004, 2.28, -.45], [.03, .035, 3.0], GREY, round=.5, mirror="x"),
             grp("arch_lips", [ringx("lip", .49, .425, .07, DARK, at=(THW, .36, WZ), rd=.25), box("keep", [THW, .93, WZ], [.3, .9, 1.4], DARK, mode="intersect")], mirror="x"),
             grp("vent", [box("grille", [THW+.006, .97, -1.55], [.025, .22, .34], FRAME, round=.15), box("slots", [THW+.02, .97, -1.55], [.02, .018, .28], GREY, mode="sub", repeat=lin(1, 4, 1, 0, .045, 0))]),
             grp("hatch_service", [rrect("o", .50, .28, .06, -.004, .012, FRAME), rrect("i", .46, .24, .045, -.1, .1, SEAM, mode="sub"), rrect("leaf", .455, .235, .043, -.01, .008, WHITE), cyl("lock", [.16, 0, .012], .022, .012, GREY, axis="z", round=.3)], at=[-THW, 1.45, -.95], rotate=[0, -90, 0]),
             # roof: skylights, the cooler hood and a flue
             grp("skylight", [box("base", [0, 2.505, .42], [.82, .05, .82], FRAME, round=.3), box("dome", [0, 2.55, .42], [.70, .09, .70], WHITE, round=.7), box("seam", [0, 2.54, .42], [1, .002, 1], SEAM, mode="seam", blend=.006)]),
             grp("cooler", [box("hood", [0, 2.56, -.78], [.66, .17, .92], WHITE, round=.55), box("louvres", [.33, 2.55, -.78], [.05, .022, .5], GREY, mode="sub", repeat=lin(1, 2, 1, 0, .045, 0)), box("foot", [0, 2.50, -.78], [.72, .045, 1.0], FRAME, round=.3)]),
             grp("small_vent", [box("frame", [0, 2.505, -1.68], [.46, .05, .40], FRAME, round=.3), box("cap", [0, 2.54, -1.68], [.34, .07, .28], GREY, round=.6)]),
             cyl("flue", [-.6, 2.54, -1.3], .06, .09, GREY, round=.2), cyl("flue_cap", [-.6, 2.60, -1.3], .085, .035, FRAME, round=.5),
             # gas locker on the drawbar
             grp("locker", [rrect("box", .80, .52, .14, 2.08, 2.50, WHITE, at=(0, .86, 0), rd=.3), box("lid_seam", [0, 1.01, 2.29], [1.2, .002, .8], SEAM, mode="seam", blend=.009),
                            box("latch", [0, .98, 2.505], [.09, .07, .03], GREY, round=.3)])]
    # ---- door
    d = lambda kids: grp("door_at", kids, at=[THW, door_y, door_z], rotate=[0, 90, 0])
    wy, wh, ww = .38, .50, .34
    door = [d([rrect("leaf", dw, dh, .095, -.05, .008, WHITE), rrect("window", ww, wh, .09, -.2, .2, DARK, at=(0, wy, 0), mode="sub"),
               rrect("panel", dw-.11, dh-.11, .07, .008, .03, SEAM, mode="seam", blend=.006),
               grp("frame", [rrect("o", ww+.07, wh+.07, .12, 0, .022, FRAME, rd=.2), rrect("i", ww-.01, wh-.01, .085, -.1, .1, DARK, mode="sub")], at=[0, wy, 0]),
               # stripes carried across the leaf (local y of the door)
               box("stripe", [0, 1.10-door_y, .006], [dw-.004, .15, .012], TEAL), box("pin", [0, 1.245-door_y, .006], [dw-.004, .045, .011], NAVY),
               box("lock_plate", [-.24, -.05, .014], [.09, .16, .016], GREY, round=.3), rod("handle", (-.24, -.05, .035), (-.13, -.05, .035), .016, DARK, .4), rod("handle_boss", (-.24, -.05, .01), (-.24, -.05, .04), .022, DARK),
               grp("hinge", [box("leafplate", [dw/2-.035, 0, .012], [.07, .055, .012], GREY, round=.2), cyl("knuckle", [dw/2, 0, .014], .016, .09, GREY, round=.3)], repeat=lin(1, 3, 1, 0, .55, 0))])]
    glass_door.append(d([rrect("pane", ww+.01, wh+.01, .09, -.022, -.006, GLASS, at=(0, wy, 0)), box("glint", [-.06, wy, -.007], [.035, .36, .004], "#8fb1c6", rotate=[0, 0, -28])]))
    # ---- chassis, drawbar, jockey wheel, step, steadies
    fr = [grp("rails", [box("rail", [.72, .52, -.05], [.08, .09, 3.9], DARK, round=.1)], mirror="x"),
          grp("cross", [box("c", [0, .52, -.05], [1.5, .07, .08], DARK)], repeat=lin(1, 1, 4, 0, 0, 1.15)),
          rod("axle", (-.95, .34, WZ), (.95, .34, WZ), .045, DARK),
          grp("trailing", [rod("arm", (.80, .53, WZ+.35), (.82, .34, WZ), .05, DARK)], mirror="x"),
          grp("drawbar", [rod("beam", (.68, .52, 1.75), (.05, .52, 3.05), .048, STEEL, .15)], mirror="x"),
          box("spine", [0, .545, 2.38], [.14, .05, 1.0], STEEL, round=.2),
          rod("coupler_tube", (0, .52, 2.95), (0, .52, 3.17), .055, STEEL, .2), ball("coupler", [0, .515, 3.21], [.14, .12, .17], DARK),
          ball("cup", [0, .465, 3.22], .085, "#15171a", mode="sub"),
          rod("lever_pivot", (-.05, .57, 3.08), (.05, .57, 3.08), .022, STEEL), rod("lever", (0, .57, 3.09), (0, .71, 3.19), .016, STEEL), rod("lever_grip", (0, .69, 3.175), (0, .735, 3.208), .024, "#c7342c", .5),
          rod("jockey_post", (.20, .16, 2.80), (.20, .74, 2.80), .030, STEEL, .15), rod("jockey_sleeve", (.20, .40, 2.80), (.20, .62, 2.80), .048, DARK, .2), box("jockey_clamp", [.13, .52, 2.80], [.14, .075, .09], DARK, round=.2),
          rod("winder", (.20, .755, 2.80), (.32, .755, 2.80), .011, STEEL), rod("winder_grip", (.32, .755, 2.80), (.32, .80, 2.80), .019, DARK, .5),
          box("cheek_r", [.252, .12, 2.80], [.018, .12, .05], STEEL, round=.3), box("cheek_l", [.148, .12, 2.80], [.018, .12, .05], STEEL, round=.3), box("jockey_crown", [.20, .185, 2.80], [.12, .035, .06], STEEL, round=.3),
          cyl("jockey_tyre", [.20, .11, 2.80], .11, .075, "#222428", axis="x", round=.45), cyl("jockey_hub", [.20, .11, 2.80], .048, .13, "#c3c9cf", axis="x", round=.3),
          # door step on two hangers
          grp("step", [box("tread", [1.25, .34, door_z], [.30, .045, .62], STEEL, round=.2), box("grip", [1.25, .365, door_z], [.022, .014, .56], DARK, repeat=lin(4, 1, 1, .065, 0, 0)),
                       box("hanger", [1.12, .43, door_z-.25], [.05, .20, .04], DARK), box("hanger2", [1.12, .43, door_z+.25], [.05, .20, .04], DARK), box("bracket", [.93, .51, door_z], [.45, .05, .56], DARK)]),
          grp("steadies", [rod("leg", (.80, .50, -1.95), (.93, .24, -2.02), .028, STEEL), box("foot", [.94, .22, -2.02], [.12, .03, .12], STEEL, round=.3)], mirror="x")]
    t1, s1 = caravan_wheel(1.02, WZ); t2, s2 = caravan_wheel(-1.02, WZ)
    t = old("trailer")
    t["layers"]["Clear_glass_door"] = M("clear_glass")
    t["parts"] = {"door": {"layers": ["Aluminium_door", "Clear_glass_door"], "joint": "hinge", "pivot": [THW+.014, door_y, door_z+dw/2], "axis": [0, 1, 0]},
                  "wheel_1": {"layers": ["Rubber_wheel_1", "Steel_wheel_1"], "joint": "spin", "pivot": [1.02, .34, WZ], "axis": [1, 0, 0]},
                  "wheel_2": {"layers": ["Rubber_wheel_2", "Steel_wheel_2"], "joint": "spin", "pivot": [-1.02, .34, WZ], "axis": [1, 0, 0]}}
    about = "Mass: a caravan shell with a long curved nose and soft tail. Cut: wheel arches, window and door openings, panel seams. Added: framed windows with rain lids, proud stripes, door with window, hinges and handle, roof skylight and cooler hood, lamps, drawbar with gas locker, coupling, brake lever and jockey wheel, step, corner steadies."
    K = .925                              # the whole caravan drawn a little large, set to its true length here
    for part in t["parts"].values(): part["pivot"] = [r4(v*K) for v in part["pivot"]]
    fit = lambda k: [grp("fit", k, size=K)]
    body, door, glass, glass_door, fr, t1, s1, t2, s2 = map(fit, (body, door, glass, glass_door, fr, t1, s1, t2, s2))
    return about, t, [L("Aluminium", body, .35, .5), L("Aluminium_door", door, .35, .5), L("Clear_glass", glass, .08, .1), L("Clear_glass_door", glass_door, .08, .1),
                      L("Steel_frame", fr, .4, .55), L("Rubber_wheel_1", t1, .85), L("Steel_wheel_1", s1, .3, .6), L("Rubber_wheel_2", t2, .85), L("Steel_wheel_2", s2, .3, .6)]

# =============================================================== BUILDINGS
def face(n, x, y, z, turn, kids, **k):
    """Kids drawn on a wall facing +Z (x along the wall, z out of it, z = 0 the wall face), set at (x, y, z) facing `turn` degrees."""
    return grp(n, kids, at=P(x, y, z), rotate=[0, turn, 0], **k) if turn else grp(n, kids, at=P(x, y, z), **k)

# ================================================================= LIBRARY
@design("library", "c02")
def library():
    BUFF, BUFF_D, MORTAR, STONE, STONE_D, STONE_L = "#d9c49a", "#c2ab80", "#b6a178", "#e6ded0", "#c9c0b0", "#f0eadf"
    SLATE, SLATE_D, CONC, CONC_D, WHITE, GLASS, GREEN, GREEN_D, BRASS = "#61758c", "#455566", "#b9b6ae", "#99968f", "#f4f1e8", "#557a92", "#24624a", "#174532", "#d9a43a"
    FL, ZW, ZB, XW, ZC = .90, 1.50, -3.40, 5.10, 2.45        # floor, front wall, back wall, half width, column line
    brick, stone, lumber, glass, conc, roof = [], [], [], [], [], []
    # ---- masses
    core = [box("block", [0, 2.75, (ZW+ZB)/2], [2*XW, 5.2, ZW-ZB], BUFF)]
    core.append(box("parapet", [0, 5.62, (ZW+ZB)/2], [2*XW-.10, .66, ZW-ZB-.10], BUFF))
    core.append(box("roof_well", [0, 5.95, (ZW+ZB)/2], [2*XW-.52, .5, ZW-ZB-.52], CONC_D, mode="sub"))
    # rusticated ground storey: deep bed joints round all four walls
    core.append(grp("rustic", [grp("joint", [box("outer", [0, 0, (ZW+ZB)/2], [2*XW+.2, .045, ZW-ZB+.2], MORTAR), box("inner", [0, 0, (ZW+ZB)/2], [2*XW-.08, .2, ZW-ZB-.08], MORTAR, mode="sub")])],
                              at=[0, 1.95, 0], repeat=lin(1, 6, 1, 0, .34, 0), mode="sub"))
    cuts = []
    def window(n, turn, x, y, z, w, h, cap=True, crown=False, cnt=1, step=0, mir=None):
        def put(kids, **k):
            if cnt > 1: kids = [grp("row", kids, repeat=lin(cnt, 1, 1, step, 0, 0))]
            if mir: k["mirror"] = mir
            return face(n, x, y, z, turn, kids, **k)
        cuts.append(put([box("hole", [0, 0, -.02], [w, h, .42], "#4a3f33")], mode="sub"))
        sur = [grp("ring", [box("o", [0, 0, .02], [w+.20, h+.20, .09], STONE), box("i", [0, 0, 0], [w, h, .5], STONE_D, mode="sub")]),
               box("sill", [0, -h/2-.11, .08], [w+.34, .09, .18], STONE_L, round=.1),
               box("key", [0, h/2+.09, .085], [.14, .24, .07], STONE_L, round=.08)]
        if cap: sur.append(box("hood", [0, h/2+.22, .085], [w+.34, .08, .19], STONE_L, round=.1))
        if crown: sur.append(grp("crown", [front("tri", [(-(w+.3)/2, 0), ((w+.3)/2, 0), (0, .24)], 0, .10, STONE)], at=[0, h/2+.25, 0]))
        stone.append(put(sur))
        lumber.append(put([grp("sash", [box("o", [0, 0, -.14], [w+.02, h+.02, .07], WHITE), box("i", [0, 0, -.14], [w-.11, h-.11, .5], WHITE, mode="sub")]),
                                              box("mullion", [0, 0, -.14], [.05, h-.06, .06], WHITE),
                                              box("transom", [0, h*.20, -.14], [w-.06, .06, .065], WHITE),
                                              box("bars", [0, -h*.18, -.14], [w-.06, .035, .05], WHITE)]))
        glass.append(put([box("pane", [0, 0, -.165], [w+.02, h+.02, .025], GLASS),
                                             box("glint", [-w*.2, 0, -.150], [w*.10, h*.7, .006], "#8fb3c8", rotate=[0, 0, -30])]))
    lo, up_ = 2.05, 4.05
    window("front_low", 0, 4.0, lo, ZW, .56, 1.20, cap=False, cnt=2, step=.9, mir="x")
    window("front_up", 0, 4.0, up_, ZW, .56, 1.08, cnt=2, step=.9, mir="x")
    window("side_low", 90, XW, lo, -.95, .70, 1.20, cap=False, cnt=3, step=1.5, mir="x")
    window("side_up", 90, XW, up_, -.95, .70, 1.08, cnt=3, step=1.5, mir="x")
    stone.append(grp("side_crown", [front("tri", [(-.50, 0), (.50, 0), (0, .24)], 0, .10, STONE)], at=[XW, up_+.79, -.95], rotate=[0, 90, 0], mirror="x"))
    window("back_low", 180, 3.1, lo, ZB, .72, 1.20, cap=False, cnt=2, step=1.6, mir="x")
    window("back_up", 180, 3.1, up_, ZB, .72, 1.08, cnt=2, step=1.6, mir="x")
    window("back_stair", 180, 0, 3.35, ZB, 1.1, 2.3, crown=True)
    window("porch", 0, 1.85, 2.35, ZW, .68, 1.70, crown=True, mir="x")
    window("porch_up", 0, 1.85, 4.10, ZW, .68, .52, cap=False, mir="x")
    # ---- the door
    cuts.append(box("door_hole", [0, 2.22, ZW], [1.64, 2.66, .60], "#3a2e22", mode="sub"))
    stone += [grp("door_frame", [box("o", [0, 2.29, ZW+.03], [2.0, 2.80, .14], STONE), box("i", [0, 2.20, ZW], [1.64, 2.62, .6], STONE_D, mode="sub")]),
              box("door_lintel", [0, 3.76, ZW+.09], [2.24, .13, .28], STONE_L, round=.1),
              grp("door_brackets", [box("bracket", [.90, 3.58, ZW+.13], [.14, .24, .17], STONE_L, round=.2)], mirror="x"),
              box("door_step", [0, FL+.03, ZW+.13], [2.0, .06, .34], STONE_D, round=.1),
              front("overdoor", [(-1.08, 3.82), (1.08, 3.82), (0, 4.22)], ZW, ZW+.18, STONE)]
    def leaf(n, x0, x1, knob):
        c = (x0+x1)/2; w = x1-x0
        return [box("leaf", [c, 2.225, ZW-.14], [w, 2.63, .09], GREEN),
                *[grp(f"panel{i}", [box("o", [0, 0, 0], [w-.20, h, .05], GREEN_D), box("i", [0, 0, 0], [w-.30, h-.10, .2], GREEN_D, mode="sub"), box("field", [0, 0, -.004], [w-.40, h-.20, .05], GREEN)], at=[c, y, ZW-.09])
                  for i, (y, h) in enumerate(((1.30, .60), (2.06, .72), (3.00, .86)))],
                ball("knob", [knob, 2.02, ZW-.05], .10, BRASS), cyl("rose", [knob, 2.02, ZW-.09], .07, .025, BRASS, axis="z", round=.3),
                box("kick", [c, 1.0, ZW-.09], [w-.08, .14, .03], BRASS, round=.2)]
    door_l, door_r = leaf("l", -.815, -.006, -.11), leaf("r", .006, .815, .11)
    brick.append(grp("walls", core+cuts))
    # ---- stone trim round the walls
    def band(n, y, h, out, c=STONE, rd=.08):
        return grp(n, [box("o", [0, y, (ZW+ZB)/2], [2*(XW+out), h, ZW-ZB+2*out], c, round=0), box("i", [0, y, (ZW+ZB)/2], [2*XW-.12, h+.2, ZW-ZB-.12], c, mode="sub")])
    stone += [band("water_table", 1.02, .16, .09, STONE_D), band("string", 3.12, .17, .09), band("frieze", 4.99, .26, .045), band("cornice_bed", 5.17, .10, .13, STONE_L), band("cornice", 5.29, .15, .23, STONE_L)]
    stone.append(grp("dentils_f", [box("d", [0, 5.09, ZW+.09], [.10, .10, .10], STONE_L)], repeat=lin(8, 1, 1, .27, 0, 0), at=[4.02, 0, 0]))
    stone.append(grp("dentils_f2", [box("d", [0, 5.09, ZW+.09], [.10, .10, .10], STONE_L)], repeat=lin(8, 1, 1, .27, 0, 0), at=[-4.02, 0, 0]))
    stone.append(grp("dentils_s", [box("d", [XW+.09, 5.09, 0], [.10, .10, .10], STONE_L)], repeat=lin(1, 1, 17, 0, 0, .27), at=[0, 0, (ZW+ZB)/2], mirror="x"))
    stone.append(band("coping", 6.01, .12, .03, STONE_L))
    stone.append(box("parapet_die_f", [4.02, 5.66, ZW-.02], [1.45, .36, .08], STONE, round=.05, mirror="x"))
    stone.append(grp("corner_dies", [box("die", [XW-.12, 5.72, ZW-.12], [.34, .78, .34], STONE, round=.04), box("cap", [XW-.12, 6.15, ZW-.12], [.44, .10, .44], STONE_L, round=.2)], mirror="x"))
    stone.append(grp("corner_dies_b", [box("die", [XW-.12, 5.72, ZB+.12], [.34, .78, .34], STONE, round=.04), box("cap", [XW-.12, 6.15, ZB+.12], [.44, .10, .44], STONE_L, round=.2)], mirror="x"))
    # corner pilasters on all four corners
    def pil(n, x, z, turn):
        return face(n, x, 0, z, turn, [box("shaft", [0, 3.0, .02], [.42, 3.95, .10], STONE, round=.04), box("base", [0, 1.15, .045], [.52, .24, .14], STONE_L, round=.1),
                                     box("neck", [0, 4.66, .045], [.48, .06, .14], STONE_L, round=.3), box("cap", [0, 4.90, .05], [.54, .15, .16], STONE_L, round=.15),
                                     box("flutes", [0, 2.95, .075], [.06, 3.0, .05], STONE_D, mode="sub", repeat=lin(3, 1, 1, .11, 0, 0))])
    stone.append(grp("pilasters", [pil("pf", XW-.24, ZW, 0), pil("pb", XW-.24, ZB, 180), pil("psf", XW, ZW-.24, 90), pil("psb", XW, ZB+.24, 90), pil("pc", 2.85, ZW, 0)], mirror="x"))
    stone.append(band("plinth_wall", .50, .80, .05, STONE_D))
    # ---- the portico: platform, six fluted columns, entablature, pediment
    stone += [box("platform", [0, (FL+.12)/2, (ZW+2.85)/2], [6.1, FL-.12, 2.85-ZW], STONE_D),
              box("platform_lip", [0, FL-.045, 2.83], [6.16, .09, .12], STONE_L, round=.15)]
    for i in range(5):
        top = FL-.13*(i+1); z = 2.85+.27*i
        stone.append(box(f"step{i}", [0, (top+.06)/2, z+.12], [5.0, top-.06, .30], STONE if i % 2 else STONE_L, round=.02))
    stone.append(grp("cheeks", [box("wall", [2.80, .52, 3.34], [.52, .84, 1.50], STONE), box("cap", [2.80, .99, 3.34], [.64, .12, 1.62], STONE_L, round=.2),
                                box("panel", [2.80, .50, 4.09], [.34, .48, .05], STONE_D, mode="sub"),
                                lathe("urn", [2.80, 1.33, 3.80], [[.16, -.28], [.16, -.24], [.07, -.18], [.08, -.12], [.22, .02], [.25, .14], [.20, .17], [.22, .22], [.10, .27], [0, .30]], STONE_D)], mirror="x"))
    def column(i, x):
        return grp(f"column{i}", [box("plinth", [0, FL+.06, 0], [.62, .12, .62], STONE_D, round=.05),
                                  lathe("base", [0, FL+.20, 0], [[.29, -.08], [.30, -.03], [.27, .01], [.235, .03], [.255, .06], [.225, .085]], STONE_L),
                                  grp("shaft", [lathe("s", [0, 2.75, 0], [[.225, -1.57], [.228, -.9], [.218, 0], [.200, .9], [.180, 1.57]], STONE),
                                                grp("flutes", [cyl("f", [0, 0, 0], .030, 2.90, STONE_D, round=.5)], at=[0, 2.75, 0], repeat=rad(14, .232), mode="sub")]),
                                  lathe("capital", [0, 4.38, 0], [[.182, -.08], [.215, -.05], [.19, -.02], [.21, .03], [.29, .09]], STONE_L),
                                  box("abacus", [0, 4.51, 0], [.62, .10, .62], STONE_L, round=.05)], at=[x, 0, ZC])
    stone.append(grp("colonnade", [column(i, x) for i, x in enumerate((.90, 1.72, 2.66))], mirror="x"))
    stone += [box("architrave", [0, 4.70, (ZW+2.76)/2], [5.96, .28, 2.76-ZW], STONE, round=.02),
              box("archi_line", [0, 4.77, 2.76], [6.2, .002, .2], STONE_D, mode="seam", blend=.018),
              box("frieze_p", [0, 4.99, (ZW+2.73)/2], [5.90, .30, 2.73-ZW], STONE),
              box("bed_p", [0, 5.18, (ZW+2.83)/2], [6.12, .10, 2.83-ZW], STONE_L, round=.1),
              box("cornice_p", [0, 5.30, (ZW+2.95)/2], [6.40, .15, 2.95-ZW], STONE_L, round=.08),
              grp("dentils_p", [box("d", [0, 5.09, 2.76], [.11, .11, .11], STONE_L)], repeat=lin(21, 1, 1, .28, 0, 0))]
    H0, H1, HW = 5.36, 6.90, 3.14
    stone += [grp("pediment", [front("tri", [(-HW, H0), (HW, H0), (0, H1)], ZW-.1, 2.72, STONE),
                               front("tympanum", [(-HW+.55, H0+.11), (HW-.55, H0+.11), (0, H1-.21)], 2.58, 3.2, STONE_D, mode="sub")])]
    rl = math.hypot(HW, H1-H0); ang = math.degrees(math.atan2(H1-H0, HW))
    def rake(n, z0, z1, c, up__, th):
        return grp(n, [box("bar", [HW/2*1.01, (H0+H1)/2+up__, (z0+z1)/2], [rl+.20, th, z1-z0], c, rotate=[0, 0, -ang], round=.05),
                       box("apex_cut", [-1, H1, (z0+z1)/2], [2, 2, 2], c, mode="sub")], mirror="x")
    stone += [rake("rake_front", 2.50, 2.95, STONE_L, .055, .15), rake("rake_back", ZB-.20, ZB+.14, STONE_L, .055, .15),
              front("gable_back", [(-HW, H0), (HW, H0), (0, H1)], ZB, ZB+.14, STONE),
              cyl("back_oculus", [0, 5.95, ZB], .30, .10, STONE_L, axis="z", round=.2), cyl("back_oculus_in", [0, 5.95, ZB-.05], .20, .10, STONE_D, axis="z", mode="sub"),
              box("acroterion", [0, H1+.20, 2.72], [.34, .22, .30], STONE_L, round=.3)]
    glass.append(cyl("oculus_pane", [0, 5.95, ZB-.015], .21, .03, GLASS, axis="z"))
    # ---- slate roof over the middle, standing seams and a ridge roll
    for sx in (1, -1):
        roof.append(grp(f"slope{sx}", [box("sheet", [0, 0, (2.55+ZB+.1)/2], [rl+.02, .11, 2.55-ZB-.1], SLATE),
                                       box("ribs", [0, .06, (2.55+ZB+.1)/2], [rl-.1, .045, .05], SLATE_D, repeat=lin(1, 1, 13, 0, 0, .43), round=.4),
                                       box("courses", [0, .056, (2.55+ZB+.1)/2], [.035, .03, 2.55-ZB-.2], SLATE_D, mode="sub", repeat=lin(6, 1, 1, .50, 0, 0))],
                        at=[sx*HW/2, (H0+H1)/2+.085, 0], rotate=[0, 0, -sx*ang]))
    roof += [cyl("ridge", [0, H1+.17, (2.55+ZB+.1)/2], .085, 2.55-ZB-.1, SLATE_D, axis="z", round=.2)]
    conc += [box("pavement", [0, .06, .40], [11.0, .12, 7.95], CONC, round=.01), box("joints", [0, .12, .40], [.02, .03, 9], CONC_D, mode="sub", repeat=lin(9, 1, 1, 1.22, 0, 0)),
             box("joints_z", [0, .12, .40], [12, .03, .02], CONC_D, mode="sub", repeat=lin(1, 1, 7, 0, 0, 1.14)),
             grp("wing_roof", [box("slab", [4.02, 5.69, (ZW+ZB)/2], [1.65, .05, ZW-ZB-.5], CONC_D)], mirror="x"),
             grp("roof_hatch", [box("box", [4.1, 5.83, -1.9], [.75, .26, .75], CONC, round=.15), box("lid", [4.1, 5.98, -1.9], [.86, .07, .86], CONC_D, round=.3)]),
             grp("roof_unit", [box("unit", [-4.1, 5.90, -1.4], [.95, .40, 1.2], CONC, round=.1), box("louvres", [-4.1, 5.90, -.79], [.75, .04, .05], CONC_D, mode="sub", repeat=lin(1, 4, 1, 0, .075, 0)), cyl("fan", [-4.1, 6.11, -1.4], .30, .05, CONC_D, round=.2)])]
    # ---- an open book in relief in the pediment
    pl = [(-.04, 5.62), (-.74, 5.70), (-.74, 6.13), (-.40, 6.20), (-.04, 6.09)]
    cover = [front("cover_l", [(-.01, 5.55), (-.83, 5.65), (-.83, 6.14), (-.01, 6.04)], 2.52, 2.63, "#2b4f8c"),
             front("cover_r", [(.01, 5.55), (.83, 5.65), (.83, 6.14), (.01, 6.04)], 2.52, 2.63, "#2b4f8c"),
             box("spine", [0, 5.77, 2.60], [.07, .48, .09], "#1d3763", round=.5)]
    paper = []
    for s_ in (1, -1):
        paper.append(front(f"page{s_}", [(s_*x, y) for x, y in pl], 2.58, 2.68, "#f6f1de"))
        paper.append(front(f"leaf{s_}", [(s_*x*.93, y+(.0)) for x, y in pl], 2.64, 2.71, "#fbf7ea"))
        for j in range(3):
            paper.append(box(f"line{s_}{j}", [s_*.38, 5.82+j*.10, 2.71], [.46, .022, .04], "#8d8778", mode="sub", rotate=[0, 0, s_*5]))
    cover = [grp("book", cover, size=1.22, at=[0, -5.55*.22, -2.62*.22+.03])]
    paper = [grp("book", paper, size=1.22, at=[0, -5.55*.22, -2.62*.22+.03])]
    t = old("library")
    t["layers"] = {"Brick": M("brick", hollow=True), "Stone": M("stone"), "Concrete": M("concrete"), "Lumber": M("lumber", "painted"), "Clear_glass": M("clear_glass"),
                   "Wood_door": M("wood", "painted"), "Wood_door_right": M("wood", "painted"), "Lumber_book": M("lumber", "painted"), "Paper": M("paper"), "Roof_tile_roof": M("roof_tile")}
    t["parts"] = {"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.815, 2.2, ZW-.14], "axis": [0, 1, 0]},
                  "door_right": {"layers": ["Wood_door_right"], "joint": "hinge", "pivot": [.815, 2.2, ZW-.14], "axis": [0, 1, 0]}}
    about = "Mass: a two-storey block with parapet, a projecting portico of six fluted columns under a pediment, a slate gable roof behind it. Cut: rusticated joints, windows and door set deep, flutes, tympanum. Added: stone window surrounds, sashes, cornice with dentils, corner pilasters, broad steps with cheek walls and urns, an open book carved in the pediment."
    return about, t, [L("Brick", brick, .85), L("Stone", stone, .8), L("Concrete", conc, .9), L("Lumber", lumber, .6), L("Clear_glass", glass, .08, .1),
                      L("Wood_door", door_l, .5), L("Wood_door_right", door_r, .5), L("Lumber_book", cover, .6), L("Paper", paper, .8), L("Roof_tile_roof", roof, .7)]

def count(s): return sum(count(c) for c in s["children"]) if "children" in s else 1

if __name__ == "__main__":
    for t in (sys.argv[1:] or list(FUN)):
        t, _, only = t.partition(":")
        for c, fn in FUN[t].items():
            if only and c != only: continue
            about, tg, layers = fn()
            json.dump({"about": about, "tags": tg, "layers": layers}, open(ROOT / DIRS[t] / "candidates" / f"{c}.json", "w"), indent=1)
            print(t, c, sum(count(s) for l in layers for s in l["shapes"]), "shapes")
