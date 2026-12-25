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
    for s_ in (1, -1):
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

def awning(n, x0, x1, yt, depth, drop, ca, cb, w=.28, valance=.14):
    """A striped canvas awning on a wall face (z = 0), from x0 to x1: slope out to `depth`, dropping `drop`, with a scalloped edge."""
    cnt = round((x1-x0)/w); w = (x1-x0)/cnt; cx = (x0+x1)/2; L_ = math.hypot(depth, drop); ang = math.degrees(math.atan2(drop, depth))
    na, nb = (cnt+1)//2, cnt//2
    first = lambda k: x0+w/2+k*w
    slopek = [box("cloth", [cx, 0, L_/2], [x1-x0, .045, L_], cb),
              box("stripes", [(first(0)+first(2*(na-1)))/2, .010, L_/2], [w, .05, L_+.004], ca, repeat=lin(na, 1, 1, 2*w, 0, 0))]
    hang = [box("band", [cx, yt-drop-valance/2+.012, depth], [x1-x0, valance, .030], cb),
            box("band_stripes", [(first(0)+first(2*(na-1)))/2, yt-drop-valance/2+.012, depth], [w, valance, .044], ca, repeat=lin(na, 1, 1, 2*w, 0, 0)),
            cyl("scallop_a", [(first(0)+first(2*(na-1)))/2, yt-drop-valance+.014, depth], w*.49, .044, ca, axis="z", repeat=lin(na, 1, 1, 2*w, 0, 0)),
            cyl("scallop_b", [(first(1)+first(2*nb-1))/2, yt-drop-valance+.014, depth], w*.49, .030, cb, axis="z", repeat=lin(nb, 1, 1, 2*w, 0, 0))]
    return [grp(n+"_slope", slopek, at=[0, yt, 0], rotate=[r4(ang), 0, 0]), grp(n+"_valance", hang)]

def shopwindow(turn, at, w, h, frame, glass, cuts, frames, panes, name, bars=2, transom=True, sill=None, sills=None, depth=.36):
    """A framed shop window set into a wall: cut, frame, mullions, pane."""
    x, y, z = at
    put = lambda kids, **k: face(name, x, y, z, turn, kids, **k)
    cuts.append(put([box("hole", [0, 0, 0], [w, h, depth], "#3a2f28")], mode="sub"))
    k = [grp("ring", [box("o", [0, 0, -.045], [w+.02, h+.02, .10], frame), box("i", [0, 0, -.045], [w-.14, h-.14, .5], frame, mode="sub")])]
    for i in range(1, bars):
        k.append(box(f"mullion{i}", [-w/2+w*i/bars, 0, -.05], [.065, h-.10, .08], frame))
    if transom: k.append(box("transom", [0, h*.24, -.052], [w-.10, .065, .082], frame))
    frames.append(put(k))
    panes.append(put([box("pane", [0, 0, -.10], [w-.04, h-.04, .025], glass), box("glint", [-w*.22, 0, -.083], [.09, h*.62, .008], "#9cc0d2", rotate=[0, 0, -30]),
                      box("glint2", [-w*.22+.16, -.02, -.083], [.035, h*.46, .008], "#9cc0d2", rotate=[0, 0, -30])]))
    if sills is not None:
        sills.append(put([box("sill", [0, -h/2-.04, .05], [w+.16, .09, .16], sill, round=.15), box("lintel", [0, h/2+.05, .025], [w+.12, .10, .09], sill, round=.1)]))

# ============================================================== RESTAURANT
@design("restaurant", "c02")
def restaurant():
    CREAM, CREAM_D, TRIM, RED, RED_D, ROOF, ROOF_D = "#efdcb4", "#d9c293", "#f8ecd0", "#bd4a36", "#98382a", "#8f9499", "#6d7278"
    BRICK, MORTAR, WOOD, WOOD_D, DECK, DECK_D, GLASS, AWN, AWN_W, METAL, DARK = "#b0583f", "#d2b79a", "#6e3f26", "#4f2c1a", "#bb8a55", "#8c623a", "#4f7a90", "#cf4434", "#f6ecd8", "#c3cbd2", "#3b4046"
    X0, X1, Z0, Z1, FL = -3.9, 2.5, -3.6, 1.4, .14
    cx, cz, W, D = (X0+X1)/2, (Z0+Z1)/2, X1-X0, Z1-Z0
    cuts, frames, glass, sills, door_w, door_g = [], [], [], [], [], []
    walls = [box("block", [cx, (FL+4.40)/2, cz], [W, 4.40-FL, D], CREAM),
             box("roof_well", [cx, 4.55, cz], [W-.36, .80, D-.36], ROOF, mode="sub"),
             box("roof_joints", [cx, 4.15, cz], [.02, .05, D-.5], ROOF_D, mode="seam", blend=.012)]
    W_ = lambda turn, at, w, h, name, **k: shopwindow(turn, at, w, h, WOOD, GLASS, cuts, frames, glass, name, sill=TRIM, sills=sills, **k)
    W_(0, (-2.5, 1.72, Z1), 2.0, 1.62, "front_left", bars=3)
    W_(0, (1.35, 1.72, Z1), 1.50, 1.62, "front_right", bars=2)
    W_(90, (X1, 1.72, -.15), 1.80, 1.62, "side_front", bars=3)
    W_(90, (X1, 1.72, -2.35), 1.40, 1.62, "side_back", bars=2)
    W_(-90, (X0, 1.85, -.3), 1.30, 1.25, "left_front", bars=2)
    W_(-90, (X0, 1.85, -2.3), 1.30, 1.25, "left_back", bars=2)
    W_(180, (-2.4, 2.05, Z0), 1.10, .90, "back_a", bars=2, transom=False)
    W_(180, (-.6, 2.05, Z0), .80, .90, "back_b", bars=1, transom=False)
    # front door (glazed, on its hinge) and the back door
    DX, DW = -.55, 1.04
    cuts.append(box("door_hole", [DX, 1.36, Z1], [DW+.02, 2.44, .50], "#3a2f28", mode="sub"))
    cuts.append(box("back_hole", [1.3, 1.22, Z0], [.98, 2.16, .24], "#3a2f28", mode="sub"))
    door_w += [grp("leaf", [box("slab", [DX, 1.35, Z1-.09], [DW-.01, 2.40, .07], WOOD), box("glazing", [DX, 1.66, Z1-.09], [DW-.24, 1.52, .3], WOOD_D, mode="sub")]),
               box("bar", [DX, 1.66, Z1-.085], [DW-.22, .055, .055], WOOD), box("panel", [DX, .52, Z1-.052], [DW-.30, .52, .02], WOOD_D, mode="add"),
               box("panel_field", [DX, .52, Z1-.045], [DW-.44, .38, .02], WOOD),
               rod("handle", (DX+.34, 1.00, Z1-.01), (DX+.34, 1.45, Z1-.01), .022, "#e0ae3f", .5), rod("handle_a", (DX+.34, 1.05, Z1-.07), (DX+.34, 1.05, Z1-.01), .016, "#e0ae3f"),
               rod("handle_b", (DX+.34, 1.40, Z1-.07), (DX+.34, 1.40, Z1-.01), .016, "#e0ae3f")]
    door_g += [box("pane", [DX, 1.66, Z1-.10], [DW-.20, 1.56, .02], GLASS), box("glint", [DX-.15, 1.66, -.088+Z1], [.07, .9, .008], "#9cc0d2", rotate=[0, 0, -30])]
    frames += [grp("door_surround", [box("o", [DX, 1.40, Z1+.0], [DW+.20, 2.62, .09], WOOD), box("i", [DX, 1.34, Z1], [DW+.015, 2.44, .5], WOOD_D, mode="sub"),
                                     box("foot", [DX, .02, Z1], [DW+.015, .24, .5], WOOD_D, mode="sub")]),
               grp("back_door", [box("leaf", [1.3, 1.21, Z0+.07], [.96, 2.14, .08], WOOD), box("p1", [1.3, 1.7, Z0+.02], [.62, .78, .03], WOOD_D), box("p2", [1.3, .70, Z0+.02], [.62, .78, .03], WOOD_D),
                                 ball("knob", [1.0, 1.15, Z0-.0], .08, "#e0ae3f")])]
    walls += cuts
    # pilasters, band and coping
    def pil(n, x, z): return grp(n, [box("shaft", [x, 1.72, z], [.30, 3.1, .30], TRIM, round=.03), box("cap", [x, 3.19, z], [.38, .14, .38], TRIM, round=.15)])
    trim = [pil("p_fl", X0+.09, Z1-.09), pil("p_fr", X1-.09, Z1-.09), pil("p_bl", X0+.09, Z0+.09), pil("p_br", X1-.09, Z0+.09)]
    def band(n, y, h, out, c): return grp(n, [box("o", [cx, y, cz], [W+2*out, h, D+2*out], c, round=0), box("i", [cx, y, cz], [W-.2, h+.2, D-.2], c, mode="sub")])
    trim += [band("band_red", 3.38, .22, .07, RED), band("band_lip", 3.52, .08, .12, RED_D), band("band_low", 3.23, .08, .04, TRIM), band("coping", 4.43, .14, .08, TRIM),
             box("back_hood", [1.3, 2.44, Z0-.18], [1.35, .09, .44], RED, round=.2),
             rod("downpipe", (X0+.3, FL, Z0-.07), (X0+.3, 3.3, Z0-.07), .06, DARK, .1), box("hopper", [X0+.3, 3.25, Z0-.07], [.20, .22, .18], DARK, round=.3),
             box("wall_vent", [X0+1.2, 2.9, Z0-.01], [.42, .30, .05], ROOF_D, round=.2)]
    # brick base, its joints, gaps at the doors
    base = [grp("skirting", [box("o", [cx, .50, cz], [W+.09, .72, D+.09], BRICK), box("i", [cx, .5, cz], [W-.14, 1, D-.14], BRICK, mode="sub"),
                             grp("beds", [grp("j", [box("o", [cx, 0, cz], [W+.2, .022, D+.2], MORTAR), box("i", [cx, 0, cz], [W+.05, .1, D+.05], MORTAR, mode="sub")])], at=[0, .50, 0], mode="sub", repeat=lin(1, 3, 1, 0, .18, 0)),
                             box("heads_f", [cx, .50, Z1+.055], [.022, .72, .05], MORTAR, mode="sub", repeat=lin(17, 1, 1, .37, 0, 0)),
                             box("heads_b", [cx, .50, Z0-.055], [.022, .72, .05], MORTAR, mode="sub", repeat=lin(17, 1, 1, .37, 0, 0)),
                             box("heads_r", [X1+.055, .50, cz], [.05, .72, .022], MORTAR, mode="sub", repeat=lin(1, 1, 13, 0, 0, .37)),
                             box("heads_l", [X0-.055, .50, cz], [.05, .72, .022], MORTAR, mode="sub", repeat=lin(1, 1, 13, 0, 0, .37)),
                             box("door_gap", [DX, .5, Z1], [DW+.20, 1, .6], MORTAR, mode="sub"), box("back_gap", [1.3, .5, Z0], [.98, 1, .5], MORTAR, mode="sub")]),
            box("step", [DX, FL+.02, Z1+.22], [1.40, .09, .44], "#c9c4ba", round=.15)]
    # ---- awnings, mitred at the corner
    fa = grp("front_awning", [face("f", 0, 0, Z1, 0, awning("a", X0+.02, X1+1.0, 3.14, .98, .58, AWN, AWN_W)), plane("mitre", (1, 0, -1), (X1, 0, Z1), AWN_W, 30)])
    sa = grp("side_awning", [face("s", X1, 0, Z1, 90, awning("a", -1.0, D-.02, 3.14, .98, .58, AWN, AWN_W)), plane("mitre", (-1, 0, 1), (X1, 0, Z1), AWN_W, 30)])
    canvas = [fa, sa]
    hip = rod("corner_seam", (X1, 3.165, Z1), (X1+.98, 2.585, Z1+.98), .032, AWN_W, .4)
    canvas.append(hip)
    iron = [rod("arm_f", (x, 2.30, Z1), (x, 2.56, Z1+.93), .022, DARK) for x in (X0+.12, -1.33, .40, 2.3)] + [rod("arm_s", (X1, 2.30, z), (X1+.93, 2.56, z), .022, DARK) for z in (.95, -1.30, -3.45)]
    # ---- the blank board on the parapet, arched, with fork, plate and knife
    SX, SZ = -.7, Z1+.10
    def arch(n, g, z0, z1, c, **k):
        return grp(n, [box("low", [SX, 4.45, (z0+z1)/2], [2.5+2*g, .76+2*g, z1-z0], c),
                       grp("top", [cyl("round", [SX, 3.30, (z0+z1)/2], 1.98+g, z1-z0, c, axis="z"), box("clip", [SX, 5.6+.0, (z0+z1)/2], [2.5+2*g, 1.6, z1-z0+.1], c, mode="intersect")])], **k)
    sign = [grp("board", [arch("rim", .10, SZ-.10, SZ+.06, RED), arch("sink", -.02, SZ+.03, SZ+.3, RED_D, mode="sub")]),
            arch("face", -.02, SZ-.02, SZ+.045, TRIM)]
    z_ = SZ+.06
    steel = [ringz("plate", .34, .27, z_-.04, z_+.02, METAL, at=(SX, 4.62, 0)), ringz("plate_in", .17, .13, z_-.04, z_+.015, METAL, at=(SX, 4.62, 0)),
             grp("fork", [box("handle", [0, -.20, 0], [.085, .44, .05], METAL, round=.5), box("neck", [0, .05, 0], [.055, .14, .045], METAL), box("root", [0, .14, 0], [.23, .09, .05], METAL, round=.3),
                          box("tines", [0, .30, 0], [.042, .28, .045], METAL, round=.4, repeat=lin(4, 1, 1, .062, 0, 0))], at=[SX-.66, 4.60, z_-.005]),
             grp("knife", [box("handle", [0, -.22, 0], [.09, .42, .055], METAL, round=.5),
                           grp("blade", [front("b", [(-.05, -.01), (.05, -.01), (.095, .20), (.085, .36), (.02, .46), (-.05, .44)], -.022, .022, METAL)])], at=[SX+.66, 4.60, z_-.005]),
             *iron]
    # ---- roof machines
    plaster_roof = [grp("unit_a", [box("skid", [-2.6, 3.79, -2.4], [1.2, .10, .95], ROOF_D), box("case", [-2.6, 4.20, -2.4], [1.1, .75, .85], METAL, round=.08),
                                   cyl("fan_well", [-2.6, 4.60, -2.4], .30, .12, DARK, mode="sub"), box("guard", [-2.6, 4.565, -2.4], [.62, .03, .035], METAL), box("guard2", [-2.6, 4.565, -2.4], [.035, .03, .62], METAL),
                                   box("louvres", [-2.6, 4.18, -1.96], [.82, .045, .06], DARK, mode="sub", repeat=lin(1, 5, 1, 0, .11, 0))]),
                    grp("unit_b", [box("case", [-.9, 4.0, -2.6], [.70, .52, .60], METAL, round=.1), box("lid", [-.9, 4.28, -2.6], [.78, .06, .68], ROOF_D, round=.3)]),
                    rod("duct", (-2.1, 4.05, -2.5), (-1.2, 4.05, -2.55), .11, METAL, .1),
                    rod("flue", (1.3, 3.7, -2.7), (1.3, 4.75, -2.7), .13, ROOF_D, .1), cyl("flue_cap", [1.3, 4.82, -2.7], .21, .10, DARK, round=.5),
                    box("hatch", [.9, 3.82, -.5], [.8, .16, .8], ROOF_D, round=.15)]
    # ---- terrace
    deck = [box("boards", [0, .07, 0], [8.9, FL, 8.5], DECK),
            box("gaps", [0, FL, 0], [.026, .06, 8.7], DECK_D, mode="sub", repeat=lin(27, 1, 1, .33, 0, 0)),
            box("ends", [0, FL, 1.4], [9.1, .05, .022], DECK_D, mode="sub", repeat=lin(1, 1, 3, 0, 0, 2.3)),
            grp("edge", [box("o", [0, .08, 0], [9.0, .17, 8.6], DECK_D), box("i", [0, .08, 0], [8.84, .5, 8.44], DECK_D, mode="sub")])]
    posts, chairs, tops = [], [], []
    def table(n, x, z, turn):
        tops.append(face(n, x, 0, z, turn, [cyl("top", [0, .86, 0], .44, .06, "#d8a768", round=.25), cyl("rim_line", [0, .89, 0], .37, .004, WOOD, mode="seam", blend=.012)]))
        posts.append(face(n, x, 0, z, turn, [cyl("post", [0, .50, 0], .045, .70, DARK), cyl("foot", [0, .17, 0], .26, .055, DARK, round=.3)]))
        chairs.append(face(n, x, 0, z, turn, [grp("chair", [box("seat", [.72, .58, 0], [.42, .07, .42], RED, round=.3),
                                                           grp("legs", [box("leg", [.17, 0, .17], [.055, .46, .055], DARK, mirror="xz")], at=[.72, .36, 0]),
                                                           box("stile", [.91, .86, .17], [.055, .55, .055], RED, round=.3, mirror="z"),
                                                           box("rail_top", [.915, 1.08, 0], [.055, .14, .42], RED, round=.4), box("rail_mid", [.915, .86, 0], [.045, .07, .38], RED, round=.4)], mirror="x")]))
    table("t1", -2.55, 3.15, 0)
    table("t2", 1.30, 3.30, 8)
    table("t3", 3.60, -1.55, 90)
    tubs = [grp("tubs", [lathe("tub", [-1.45, .38, Z1+.30], [[.17, -.25], [.23, .18], [.25, .20], [.25, .24], [.0, .245]], WOOD), cyl("hoop", [-1.45, .30, Z1+.30], .225, .04, DARK, round=.4)]),
            grp("tubs2", [lathe("tub", [.35, .38, Z1+.30], [[.17, -.25], [.23, .18], [.25, .20], [.25, .24], [.0, .245]], WOOD), cyl("hoop", [.35, .30, Z1+.30], .225, .04, DARK, round=.4)])]
    greens = []
    for i, x in enumerate((-1.45, .35)):
        greens.append(grp(f"bush{i}", [ball("a", [x, .80, Z1+.30], [.42, .46, .40], "#3f8a3c"), ball("b", [x-.11, .98, Z1+.27], [.28, .30, .28], "#4f9e46", blend=.04),
                                       ball("c", [x+.12, .90, Z1+.36], [.26, .27, .26], "#347a34", blend=.04), ball("d", [x+.04, 1.10, Z1+.31], [.19, .22, .19], "#57a94c", blend=.03)]))
    t = old("restaurant")
    t["layers"] = {"Plaster": M("plaster", hollow=True), "Brick_base": M("brick", hollow=True), "Lumber_deck": M("lumber"), "Wood": M("wood"), "Clear_glass": M("clear_glass"),
                   "Wood_door": M("wood"), "Clear_glass_door": M("clear_glass"), "Canvas": M("canvas"), "Lumber_sign": M("lumber", "painted"), "Steel_sign": M("steel"),
                   "Plastic": M("plastic"), "Steel_roof": M("steel", "painted", hollow=True), "Leaf": M("leaf")}
    t["parts"] = {"door": {"layers": ["Wood_door", "Clear_glass_door"], "joint": "hinge", "pivot": [DX-DW/2, 1.35, Z1-.09], "axis": [0, 1, 0]}}
    about = "Mass: a low corner building with a red band and parapet. Cut: windows, doors and roof well. Added: brick base, framed shop windows, glazed door, mitred striped awnings with scalloped edges on two sides, arched blank board with fork, plate and knife, roof machines, a plank terrace with three tables, chairs and tubs."
    plaster_roof = [grp("on_the_roof", plaster_roof, at=[0, .36, 0])]
    return about, t, [L("Plaster", [grp("walls", walls), *trim, *sills], .85), L("Brick_base", base, .85), L("Lumber_deck", deck, .75), L("Wood", frames+tubs+tops, .6), L("Clear_glass", glass, .08, .1),
                      L("Wood_door", door_w, .55), L("Clear_glass_door", door_g, .08, .1), L("Canvas", canvas, .85), L("Lumber_sign", sign, .7), L("Steel_sign", steel+posts, .35, .55),
                      L("Plastic", chairs, .4), L("Steel_roof", plaster_roof, .45, .4), L("Leaf", greens, .9)]

# =================================================================== STORE
@design("store", "c02")
def store():
    CREAM, CREAM_D, TRIM, TRIM_D, ROOF, ROOF_D = "#e9d6ac", "#cdb787", "#f5ead0", "#d8c8a4", "#8f9296", "#6d7176"
    BRICK, MORTAR, WOOD, WOOD_D, GLASS, ORANGE, AWN_W, TEAL, TEAL_D, METAL, DARK, CONC, CONC_D = "#a8503a", "#d0b498", "#7a4529", "#54301d", "#4f7a90", "#d9822c", "#f7eeda", "#2f8c85", "#216b66", "#c3cbd2", "#3b4046", "#c4c0b6", "#a29e95"
    X0, X1, Z0, Z1, C, FL = -3.3, 2.9, -3.3, 2.9, 1.60, .14
    n45 = (1, 0, 1)
    def solid(n, g, y0, y1, c, **k):
        """The footprint with its corner cut off, grown by g, from y0 to y1."""
        d = g*math.sqrt(2)
        return grp(n, [box("block", [(X0+X1)/2, (y0+y1)/2, (Z0+Z1)/2], [X1-X0+2*g, y1-y0, Z1-Z0+2*g], c),
                       plane("corner", n45, (X1+d, 0, Z1-C), c, 30)], **k)
    def band(n, y0, y1, out, c, inn=-.20): return grp(n, [solid("o", out, y0, y1, c), solid("i", inn, y0-.1, y1+.1, c, mode="sub")])
    cuts, frames, glass, stone, goods = [], [], [], [], []
    walls = [solid("block", 0, FL, 4.85, CREAM), solid("roof_well", -.22, 4.32, 6, ROOF, mode="sub"), box("roof_joint", [0, 4.32, -.3], [6, .05, .02], ROOF_D, mode="seam", blend=.012)]
    CM = (X1-C/2, Z1-C/2)                                 # the middle of the corner face
    CL = C*math.sqrt(2)
    rnd = random.Random(7)
    def display(turn, at, w, name):
        """A deep window: the pane at the back, goods on a stepped shelf in front of it, the frame at the face."""
        x, y, z = at; h = 1.80
        put = lambda kids, **k: face(name, x, y, z, turn, kids, **k)
        cuts.append(put([box("hole", [0, 0, 0], [w, h, .72], "#41362c")], mode="sub"))
        frames.append(put([grp("ring", [box("o", [0, 0, -.02], [w+.06, h+.06, .10], WOOD), box("i", [0, 0, 0], [w-.12, h-.12, .5], WOOD, mode="sub")]),
                           *[box(f"mullion{i}", [-w/2+w*i/3, .0, -.02], [.06, h-.08, .06], WOOD) for i in (1, 2)],
                           box("transom", [0, h*.30, -.02], [w-.08, .06, .062], WOOD),
                           box("shelf", [0, -h/2+.16, -.19], [w, .10, .34], "#c99a63"), box("shelf_back", [0, -h/2+.34, -.28], [w-.3, .28, .18], "#b4854f")]))
        glass.append(put([box("pane", [0, 0, -.345], [w+.02, h+.02, .03], GLASS), box("glint", [-w*.27, .12, -.325], [.11, h*.6, .008], "#9cc0d2", rotate=[0, 0, -30]),
                          box("glint2", [-w*.27+.2, .10, -.325], [.04, h*.45, .008], "#9cc0d2", rotate=[0, 0, -30])]))
        stone.append(put([box("sill", [0, -h/2-.04, .06], [w+.22, .10, .20], TRIM, round=.15), box("lintel", [0, h/2+.07, .035], [w+.18, .12, .12], TRIM, round=.1)]))
        items, x_ = [], -w/2+.26
        cols = ("#d8433a", "#f0b52e", "#3f79c4", "#4ea355", "#e8772e", "#8a5bb0", "#efe7d2")
        i = 0
        while x_ < w/2-.2:
            kind = rnd.choice("bjcrb"); col = rnd.choice(cols); y0 = -h/2+.21
            if abs(abs(x_)-w/6) < .12: x_ += .2; continue
            if kind == "b":
                bw, bh = rnd.uniform(.17, .27), rnd.uniform(.20, .38); items.append(box(f"box{i}", [x_, y0+bh/2, -.13], [bw, bh, .14], col, round=.12, rotate=[0, rnd.uniform(-18, 18), 0]))
                items.append(box(f"label{i}", [x_, y0+bh*.5, -.055], [bw*.6, bh*.28, .012], "#f4efe0"))
            elif kind == "j":
                items += [cyl(f"jar{i}", [x_, y0+.12, -.12], .085, .24, col, round=.35), cyl(f"lid{i}", [x_, y0+.26, -.12], .065, .05, "#d9dce0", round=.3)]
            elif kind == "c":
                items += [lathe(f"bottle{i}", [x_, y0+.22, -.12], [[.070, -.22], [.075, .05], [.028, .14], [.028, .22], [0, .23]], col), cyl(f"cap{i}", [x_, y0+.45, -.12], .034, .045, DARK)]
            else:
                items.append(ball(f"ball{i}", [x_, y0+.13, -.10], .26, col)); items.append(cyl(f"stripe{i}", [x_, y0+.13, -.10], .134, .045, "#f4efe0", round=.5))
            x_ += rnd.uniform(.29, .36); i += 1
        goods.append(put(items))
    display(0, (-1.0, 1.82, Z1), 3.50, "front_window")
    display(90, (X1, 1.82, -1.0), 3.50, "side_window")
    def plain(turn, at, w, h, name):
        shopwindow(turn, at, w, h, WOOD, GLASS, cuts, frames, glass, name, sill=TRIM, sills=stone, transom=False)
    plain(-90, (X0, 2.1, 1.0), 1.0, 1.15, "left_a"); plain(-90, (X0, 2.1, -1.4), 1.0, 1.15, "left_b")
    plain(180, (-1.7, 2.1, Z0), 1.2, 1.0, "back_a")
    # ---- the corner entrance
    DW, DH = 1.10, 2.42
    at_c = lambda n, y, kids, **k: face(n, CM[0], y, CM[1], 45, kids, **k)
    cuts.append(at_c("door_hole", 0, [box("hole", [0, FL+DH/2+.02, 0], [DW+.02, DH+.04, .60], "#3a2f28")], mode="sub"))
    door = [at_c("leaf", 0, [box("slab", [0, FL+DH/2+.015, -.12], [DW-.02, DH-.01, .08], WOOD), box("glazing", [0, 1.78, -.12], [DW-.26, 1.28, .4], WOOD_D, mode="sub"),
                             box("panel", [0, .66, -.075], [DW-.30, .62, .025], WOOD_D), box("panel_in", [0, .66, -.065], [DW-.44, .48, .025], WOOD),
                             box("bar", [0, 1.62, -.12], [DW-.24, .055, .055], WOOD),
                             box("plate", [DW/2-.17, 1.22, -.072], [.09, .24, .02], "#e0ae3f", round=.3), rod("handle", (DW/2-.17, 1.25, -.03), (DW/2-.30, 1.25, -.03), .022, "#e0ae3f", .5),
                             rod("handle_root", (DW/2-.17, 1.25, -.08), (DW/2-.17, 1.25, -.03), .022, "#e0ae3f")])]
    door_g = [at_c("pane", 0, [box("pane", [0, 1.78, -.13], [DW-.22, 1.32, .02], GLASS), box("glint", [-.18, 1.78, -.117], [.07, .85, .008], "#9cc0d2", rotate=[0, 0, -30])])]
    frames.append(at_c("door_frame", 0, [grp("ring", [box("o", [0, FL+DH/2+.06, -.01], [DW+.18, DH+.14, .11], WOOD), box("i", [0, FL+DH/2, 0], [DW+.015, DH+.02, .6], WOOD_D, mode="sub"),
                                                       box("foot", [0, 0, 0], [DW+.015, .4, .6], WOOD_D, mode="sub")])]))
    stone.append(at_c("threshold", 0, [box("step", [0, FL+.02, .16], [DW+.34, .09, .46], CONC, round=.2)]))
    sign = [at_c("signboard", 0, [box("frame", [0, 3.02, .07], [CL-.42, .56, .12], TEAL_D, round=.12), box("sink", [0, 3.02, .17], [CL-.58, .40, .10], TEAL, mode="sub"),
                                  box("field", [0, 3.02, .095], [CL-.60, .38, .05], TEAL)])]
    lamps = [at_c("lamps", 0, [grp("lamp", [box("plate", [0, 0, .02], [.12, .22, .04], DARK, round=.3), rod("arm", (0, .04, .02), (0, .12, .16), .022, DARK),
                                            lathe("shade", [0, .07, .17], [[.11, -.04], [.095, .0], [.05, .06], [0, .08]], DARK), ball("bulb", [0, .02, .17], .11, "#fff0b8")], at=[CL/2-.14, 2.28, 0], mirror="x")])]
    # ---- walls: cuts last, then the brick plinth and joints
    walls += cuts
    plinth = [band("plinth", FL, .86, .05, BRICK)]
    plinth.append(grp("beds", [band("joint", -.012, .012, .2, MORTAR, inn=.035)], at=[0, .50, 0], repeat=lin(1, 3, 1, 0, .18, 0), mode="sub"))
    plinth += [box("heads_f", [-.95, .50, Z1+.055], [.022, .72, .05], MORTAR, mode="sub", repeat=lin(13, 1, 1, .36, 0, 0)),
               box("heads_b", [-.20, .50, Z0-.055], [.022, .72, .05], MORTAR, mode="sub", repeat=lin(17, 1, 1, .37, 0, 0)),
               box("heads_r", [X1+.055, .50, -1.0], [.05, .72, .022], MORTAR, mode="sub", repeat=lin(1, 1, 13, 0, 0, .36)),
               box("heads_l", [X0-.055, .50, -.20], [.05, .72, .022], MORTAR, mode="sub", repeat=lin(1, 1, 17, 0, 0, .37)),
               at_c("door_gap", 0, [box("gap", [0, .4, 0], [DW+.18, 1.2, .7], MORTAR)], mode="sub"),
               box("back_gap", [1.0, .5, Z0], [1.0, 1.0, .5], MORTAR, mode="sub")]
    # piers at the ends of each face
    def pier(n, x, z, turn, w=.34):
        return face(n, x, 0, z, turn, [box("shaft", [0, 2.22, .01], [w, 2.75, .13], TRIM, round=.03), box("foot", [0, .50, .03], [w+.08, .74, .17], TRIM_D, round=.05),
                                       box("cap", [0, 3.55, .03], [w+.10, .14, .18], TRIM, round=.2), box("flute", [0, 2.2, .08], [.09, 2.3, .05], TRIM_D, mode="sub", round=.4)])
    stone += [pier("p_front_l", X0+.20, Z1, 0), pier("p_front_r", X1-C-.20, Z1, 0), pier("p_side_f", X1, Z1-C-.20, 90), pier("p_side_b", X1, Z0+.20, 90),
              pier("p_back_l", X0+.20, Z0, 180), pier("p_back_r", X1-.20, Z0, 180), pier("p_left_f", X0, Z1-.20, -90), pier("p_left_b", X0, Z0+.20, -90)]
    # entablature and cornice round the whole footprint, and the coping of the parapet
    stone += [band("architrave", 3.62, 3.76, .07, TRIM), band("frieze", 3.75, 3.98, .035, CREAM_D), band("bed", 3.97, 4.07, .11, TRIM), band("cornice", 4.06, 4.20, .22, TRIM), band("cyma", 4.19, 4.25, .17, TRIM_D),
              band("coping", 4.82, 4.94, .09, TRIM, inn=-.28)]
    stone += [grp("dentils_f", [box("d", [0, 3.94, Z1+.08], [.09, .09, .09], TRIM)], at=[(X0+X1-C)/2, 0, 0], repeat=lin(18, 1, 1, .25, 0, 0)),
              grp("dentils_s", [box("d", [X1+.08, 3.94, 0], [.09, .09, .09], TRIM)], at=[0, 0, (Z0+Z1-C)/2], repeat=lin(1, 1, 18, 0, 0, .25)),
              at_c("dentils_c", 0, [box("d", [0, 3.94, .08], [.09, .09, .09], TRIM, repeat=lin(8, 1, 1, .25, 0, 0))]),
              # sunk panels in the parapet
              grp("panel_f", [box("o", [0, 4.53, Z1], [3.6, .34, .07], TRIM), box("i", [0, 4.53, Z1+.05], [3.4, .18, .08], CREAM_D, mode="sub")], at=[-1.0, 0, 0]),
              grp("panel_s", [box("o", [X1, 4.53, 0], [.07, .34, 3.6], TRIM), box("i", [X1+.05, 4.53, 0], [.08, .18, 3.4], CREAM_D, mode="sub")], at=[0, 0, -1.0]),
              at_c("panel_c", 0, [box("o", [0, 4.53, 0], [1.3, .34, .07], TRIM), box("i", [0, 4.53, .05], [1.1, .18, .08], CREAM_D, mode="sub")])]
    canvas = [face("awn_f", 0, 0, Z1, 0, awning("a", X0-.05, X1-C+.14, 3.30, .85, .52, ORANGE, AWN_W, w=.27)),
              face("awn_s", X1, 0, Z1, 90, awning("a", C-.14, Z1-Z0+.05, 3.30, .85, .52, ORANGE, AWN_W, w=.27))]
    iron = [rod("arm", (x, 2.55, Z1), (x, 2.78, Z1+.80), .02, DARK) for x in (X0+.22, X1-C-.04)] + [rod("arm", (X1, 2.55, z), (X1+.80, 2.78, z), .02, DARK) for z in (Z1-C-.04, Z0+.22)]
    # ---- back: door under a little tiled hood, a chimney and roof machines
    cuts_back = box("back_hole", [1.0, 1.22, Z0], [.98, 2.16, .24], "#3a2f28", mode="sub")
    walls.append(cuts_back)
    frames.append(grp("back_door", [box("leaf", [1.0, 1.21, Z0+.07], [.96, 2.14, .08], WOOD), box("p1", [1.0, 1.7, Z0+.02], [.62, .78, .03], WOOD_D), box("p2", [1.0, .70, Z0+.02], [.62, .78, .03], WOOD_D), ball("knob", [.70, 1.15, Z0], .08, "#e0ae3f")]))
    tiles = [grp("hood", [box("deck", [0, 0, 0], [1.5, .07, .66], "#9e4532"),
                          cyl("rolls", [0, .045, 0], .055, .68, "#bd5a3e", axis="z", round=.3, repeat=lin(8, 1, 1, .19, 0, 0)),
                          box("courses", [0, .09, 0], [1.7, .06, .022], "#7e3426", mode="sub", repeat=lin(1, 1, 2, 0, 0, .22))], at=[1.0, 2.62, Z0-.29], rotate=[-24, 0, 0])]
    stone.append(grp("hood_brackets", [rod("b", (.52, 2.15, 0), (.52, 2.56, -.46), .035, TRIM_D)], at=[1.0-1.0, 0, Z0], mirror=None) if False else
                 grp("hood_brackets", [rod("l", (.38, 2.15, Z0), (.38, 2.58, Z0-.48), .035, TRIM_D), rod("r", (1.62, 2.15, Z0), (1.62, 2.58, Z0-.48), .035, TRIM_D)]))
    chim = [box("stack", [-2.3, 5.02, -2.3], [.56, 1.44, .56], "#a8503a"), box("cap", [-2.3, 5.78, -2.3], [.70, .12, .70], "#7c3527", round=.1),
            grp("beds", [grp("j", [box("o", [0, 0, 0], [.7, .022, .7], MORTAR), box("i", [0, 0, 0], [.52, .1, .52], MORTAR, mode="sub")])], at=[-2.3, 5.03, -2.3], mode="sub", repeat=lin(1, 7, 1, 0, .18, 0)),
            cyl("flue", [-2.3, 5.95, -2.3], .13, .24, "#c46a45"), cyl("bore", [-2.3, 6.02, -2.3], .085, .2, "#241612", mode="sub")]
    machines = [grp("unit", [box("skid", [-.7, 4.40, -1.1], [1.25, .14, 1.05], ROOF_D), box("case", [-.7, 4.85, -1.1], [1.15, .80, .95], METAL, round=.08),
                             box("louvres", [-.7, 4.83, -.62], [.9, .045, .07], DARK, mode="sub", repeat=lin(1, 5, 1, 0, .11, 0)),
                             cyl("fan_well", [-.7, 5.27, -1.1], .32, .12, DARK, mode="sub"), box("guard", [-.7, 5.23, -1.1], [.66, .03, .035], METAL), box("guard2", [-.7, 5.23, -1.1], [.035, .03, .66], METAL)]),
                rod("duct", (-.2, 4.62, -1.3), (.9, 4.62, -1.3), .14, METAL, .1), rod("duct_down", (.9, 4.62, -1.3), (.9, 4.25, -1.3), .14, METAL, .1),
                cyl("vent", [1.4, 4.50, .5], .16, .40, ROOF_D, round=.1), cyl("vent_cap", [1.4, 4.75, .5], .25, .10, DARK, round=.5),
                box("skylight", [-1.6, 4.39, .7], [1.0, .16, .8], ROOF_D, round=.2), box("sky_pane", [-1.6, 4.48, .7], [.82, .06, .62], "#7fa6bd", round=.2)]
    # ---- pavement and tubs
    pave = [grp("slab", [box("b", [.2, FL/2, .2], [7.9, FL, 7.9], CONC), plane("corner", n45, (4.15, 0, 2.55), CONC, 30)]),
            box("joints_x", [.2, FL, .2], [.022, .04, 9], CONC_D, mode="sub", repeat=lin(7, 1, 1, 1.12, 0, 0)),
            box("joints_z", [.2, FL, .2], [9, .04, .022], CONC_D, mode="sub", repeat=lin(1, 1, 7, 0, 0, 1.12))]
    tubs, greens = [], []
    for i, (x, z) in enumerate(((X0+.25, Z1+.42), (X1-C-.05, Z1+.42), (X1+.42, Z1-C-.05))):
        tubs.append(grp(f"tub{i}", [box("tub", [x, .34, z], [.42, .42, .42], WOOD, round=.1), box("rim", [x, .55, z], [.48, .07, .48], WOOD_D, round=.2)]))
        greens.append(grp(f"bush{i}", [ball("a", [x, .76, z], [.40, .42, .40], "#3f8a3c"), ball("b", [x-.09, .93, z-.02], [.27, .30, .27], "#4f9e46", blend=.04), ball("c", [x+.11, .85, z+.05], [.24, .24, .25], "#347a34", blend=.04)]))
    t = old("store")
    t["layers"].update({"Concrete_stone": M("concrete"), "Concrete_pavement": M("concrete"), "Plastic_goods": M("plastic"), "Clear_glass_door": M("clear_glass"),
                        "Steel_sign": M("steel", "painted"), "Steel_roof": M("steel", "painted", hollow=True), "Leaf": M("leaf")})
    hinge = (CM[0]-(DW/2)*.7071-.12*.7071, 1.35, CM[1]+(DW/2)*.7071-.12*.7071)
    t["parts"] = {"door": {"layers": ["Wood_door", "Clear_glass_door"], "joint": "hinge", "pivot": P(*hinge), "axis": [0, 1, 0]}}
    t["sockets"] = {"chimney": {"for": "smoke", "at": [-2.3, 6.08, -2.3], "size": .18}}
    about = "Mass: a corner shop with its entrance on a chamfered corner. Cut: deep display windows, door, plinth joints, roof well. Added: brick plinth, piers, deep cornice with dentils, parapet panels, two striped awnings, window shelves with goods, a blank teal signboard over the door, two lamps, chimney, tiled hood over the back door, roof unit, pavement and tubs."
    return about, t, [L("Brick", [grp("walls", walls), grp("plinth", plinth)], .85), L("Concrete_stone", stone, .85), L("Concrete_pavement", pave, .9),
                      L("Wood_frames", frames+tubs, .6), L("Clear_glass_window", glass, .08, .1), L("Wood_door", door, .55), L("Clear_glass_door", door_g, .08, .1),
                      L("Canvas_awning", canvas, .85), L("Wood_sign", sign, .6), L("Steel_sign", lamps+iron, .4, .5), L("Plastic_goods", goods, .45),
                      L("Roof_tile_roof", tiles, .8), L("Brick_chimney", chim, .85), L("Steel_roof", machines, .45, .4), L("Leaf", greens, .9)]

# =============================================================== TOY ROBOT
@design("toy_robot", "c02")
def toy_robot():
    TIN, TIN_D, TIN_L, RED, RED_D, DARK, BLK, YEL, WHITE, BLUE = "#bcc4cc", "#8a939c", "#dde3e8", "#d8332b", "#9e211c", "#3a4047", "#17191d", "#f5bd2c", "#f2efe4", "#2f7fd8"
    steel, lens = [], []
    def rbox(n, at, size, c, r, **k):
        """A pressed tin box: rounded edges of radius r."""
        w, h, d = size
        return grp(n, [box("x", [0, 0, 0], [w, h-2*r, d-2*r], c), box("y", [0, 0, 0], [w-2*r, h, d-2*r], c), box("z", [0, 0, 0], [w-2*r, h-2*r, d], c),
                       *[cyl(f"ex{i}", [0, a*(h/2-r), b*(d/2-r)], r, w-2*r, c, axis="x") for i, (a, b) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))],
                       *[cyl(f"ey{i}", [a*(w/2-r), 0, b*(d/2-r)], r, h-2*r, c) for i, (a, b) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))],
                       *[cyl(f"ez{i}", [a*(w/2-r), b*(h/2-r), 0], r, d-2*r, c, axis="z") for i, (a, b) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))],
                       ball("corner", [w/2-r, h/2-r, d/2-r], 2*r, c, mirror="xz"), ball("corner_low", [w/2-r, -(h/2-r), d/2-r], 2*r, c, mirror="xz")], at=P(*at), **k)
    # ---- feet and legs
    foot = [rbox("shoe", [0, .022, .008], [.054, .032, .084], RED, .010), box("sole", [0, .005, .008], [.060, .010, .090], BLK, round=.25),
            box("sole_seam", [0, .024, .008], [.08, .0012, .11], RED_D, mode="seam", blend=.0022),
            cyl("toe_cap", [0, .024, .040], .017, .05, RED, axis="x", round=.4),
            cyl("ankle", [0, .044, -.004], .017, .016, TIN_D, round=.2),
            rbox("shin", [0, .072, -.004], [.038, .048, .040], TIN, .006),
            box("shin_band", [0, .060, -.004], [.042, .008, .044], TIN_L, round=.2), box("shin_band2", [0, .085, -.004], [.042, .006, .044], TIN_D, round=.2),
            cyl("knee", [0, .100, -.004], .015, .044, TIN_D, axis="x", round=.2), cyl("knee_pin", [.023, .100, -.004], .007, .006, TIN_L, axis="x", round=.4),
            rbox("thigh", [0, .121, -.004], [.034, .034, .036], TIN, .005)]
    steel.append(grp("legs", [grp("leg", foot, at=[.038, 0, 0])], mirror="x"))
    steel += [rbox("hips", [0, .148, -.002], [.104, .028, .058], TIN_D, .008), cyl("waist", [0, .165, -.002], .030, .014, DARK, round=.2)]
    # ---- the body: two pressed halves, lapped at the sides
    steel += [rbox("torso", [0, .222, 0], [.122, .108, .082], TIN, .014),
              box("halves", [0, .222, 0], [.2, .2, .0012], DARK, mode="seam", blend=.0025),
              box("belt_seam", [0, .180, 0], [.2, .0012, .2], DARK, mode="seam", blend=.0022),
              grp("tabs", [box("tab", [.062, .205, 0], [.004, .012, .018], TIN_L, round=.3)], repeat=lin(1, 3, 1, 0, .026, 0), at=[0, 0, 0]),
              grp("tabs_l", [box("tab", [-.062, .205, 0], [.004, .012, .018], TIN_L, round=.3)], repeat=lin(1, 3, 1, 0, .026, 0)),
              # chest panel
              rbox("panel", [0, .228, .041], [.092, .080, .008], TIN_L, .003),
              box("panel_well", [0, .228, .046], [.082, .070, .006], DARK, mode="sub"),
              box("plate_blue", [0, .228, .0425], [.080, .068, .003], BLUE)]
    for i, x in enumerate((-.020, .020)):
        steel += [box(f"window{i}", [x, .250, .0445], [.033, .019, .004], WHITE, round=.1),
                  box(f"win_line{i}", [x, .254, .047], [.024, .0028, .003], DARK), box(f"win_bar{i}", [x-.006+.012*i, .246, .047], [.012, .0045, .003], RED),
                  ringz(f"gauge{i}", .0175, .0132, .043, .051, TIN_L, at=(x, .218, 0), rd=.3),
                  cyl(f"dial{i}", [x, .218, .0455], .0135, .004, WHITE if i else "#f7d9a0", axis="z"),
                  box(f"needle{i}", [x+(-.0035 if i else .003), .2215, .0482], [.0024, .0125, .002], RED, rotate=[0, 0, 40 if i else -35]),
                  cyl(f"hub{i}", [x, .218, .0485], .0032, .003, DARK, axis="z", round=.4),
                  grp(f"ticks{i}", [box("t", [0, 0, 0], [.0016, .004, .002], DARK)], at=[x, .218, .0475], repeat=rad(8, .0102, "z"))]
    for i, (x, c) in enumerate(zip((-.030, -.010, .010, .030), (YEL, RED, WHITE, YEL))):
        steel += [cyl(f"knob_ring{i}", [x, .1905, .0445], .0080, .005, TIN_L, axis="z", round=.3), cyl(f"knob{i}", [x, .1905, .048], .0055, .007, c, axis="z", round=.5)]
    steel += [grp("rivets", [cyl("r", [.050, .262, .042], .0036, .004, TIN_D, axis="z", round=.5), cyl("r2", [.050, .174, .040], .0036, .004, TIN_D, axis="z", round=.5)], mirror="x"),
              grp("back_vents", [box("v", [0, .248, -.041], [.052, .0045, .006], DARK, mode="sub", repeat=lin(1, 4, 1, 0, .010, 0))]),
              rbox("back_door", [0, .202, -.040], [.070, .048, .006], TIN_D, .002), cyl("key_boss", [0, .202, -.043], .012, .006, TIN_L, axis="z", round=.3),
              cyl("screw", [.028, .202, -.043], .0042, .003, DARK, axis="z"), cyl("screw2", [-.028, .202, -.043], .0042, .003, DARK, axis="z")]
    # ---- neck and head
    steel += [cyl("neck_low", [0, .279, 0], .028, .010, TIN_D, round=.3), cyl("neck", [0, .287, 0], .020, .014, TIN_L, round=.1),
              rbox("head", [0, .327, 0], [.096, .070, .072], TIN, .012),
              box("head_halves", [0, .327, -.004], [.2, .2, .0012], DARK, mode="seam", blend=.0022),
              box("brow", [0, .3485, .035], [.082, .006, .006], TIN_D, round=.45),
              rbox("jaw", [0, .304, .035], [.060, .018, .010], TIN_L, .003),
              box("grille", [0, .304, .041], [.0045, .012, .006], DARK, mode="sub", repeat=lin(6, 1, 1, .0085, 0, 0)),
              grp("eyes", [ringz("rim", .0165, .0112, .034, .043, TIN_L, at=(.022, .331, 0), rd=.35), cyl("socket", [.022, .331, .035], .0125, .006, DARK, axis="z")], mirror="x"),
              grp("ears", [cyl("base", [.050, .327, 0], .018, .010, RED_D, axis="x", round=.2), cyl("knob", [.058, .327, 0], .013, .012, RED, axis="x", round=.5),
                           rod("antenna", (.057, .330, 0), (.063, .388, 0), .0040, TIN_D, .1), ball("tip", [.063, .390, 0], .016, RED)], mirror="x"),
              cyl("lamp_seat", [0, .364, 0], .023, .008, TIN_L, round=.3),
              lathe("dome", [0, .374, 0], [[.018, -.007], [.0185, .0], [.015, .008], [.008, .013], [0, .0145]], RED), cyl("dome_nub", [0, .389, 0], .004, .006, TIN_L, round=.5),
              grp("head_bolts", [cyl("b", [.039, .352, .036], .0034, .004, TIN_D, axis="z", round=.5), cyl("b2", [.040, .302, .036], .0034, .004, TIN_D, axis="z", round=.5)], mirror="x")]
    lens += [grp("eyes", [ball("lens", [.022, .331, .0385], [.0225, .0225, .010], "#f39a2b"), ball("pupil", [.022, .331, .0432], [.0095, .0095, .003], BLK),
                          ball("glint", [.019, .335, .0446], [.0035, .0035, .0015], "#ffffff")], mirror="x")]
    # ---- jointed arms with claw hands
    def arm(s_):
        def X(v): return s_*v
        k = [cyl("shoulder", [X(.069), .252, 0], .023, .018, TIN_D, axis="x", round=.3), cyl("shoulder_cap", [X(.080), .252, 0], .013, .008, TIN_L, axis="x", round=.4),
             cyl("shoulder_pin", [X(.085), .252, 0], .0045, .004, DARK, axis="x"),
             rod("upper", (X(.079), .246, 0), (X(.088), .208, -.002), .0125, TIN, .2), rod("upper_band", (X(.0815), .235, -.001), (X(.0835), .227, -.001), .0150, TIN_L, .2),
             ball("elbow", [X(.089), .201, -.002], .030, TIN_D), cyl("elbow_pin", [X(.103), .201, -.002], .0055, .005, TIN_L, axis="x", round=.4),
             rod("fore", (X(.090), .197, 0), (X(.092), .158, .016), .0140, TIN, .2), rod("cuff", (X(.0917), .166, .0128), (X(.092), .154, .018), .0170, TIN_L, .15),
             rod("wrist", (X(.092), .155, .0175), (X(.092), .143, .0225), .0085, DARK, .1),
             grp("claw", [ringz("jaw", .0215, .0115, -.0085, .0085, TIN_L, rd=.25), box("gap", [0, -.021, 0], [.016, .026, .03], TIN_D, mode="sub"),
                          cyl("claw_pin", [0, .0155, 0], .0045, .022, DARK, axis="z", round=.4)], at=[X(.092), .128, .024], rotate=[-20, 0, 0])]
        return k
    kx = -.064
    key = [rod("shaft", (0, .202, -.040), (0, .202, -.070), .0055, TIN_L, .1), cyl("collar", [0, .202, -.066], .0085, .006, TIN_D, axis="z", round=.3),
           grp("wing", [ringz("loop", .0175, .0085, -.0035, .0035, TIN_L, rd=.3)], at=[.019, .202, -.072], mirror="x"), box("bridge", [0, .202, -.072], [.016, .012, .007], TIN_L, round=.3)]
    t = old("toy_robot")
    t["layers"]["Plastic_dome"] = M("plastic")
    t["parts"] = {"arm_l": {"layers": ["Steel_arm_l"], "joint": "hinge", "pivot": [.069, .252, 0], "axis": [1, 0, 0]},
                  "arm_r": {"layers": ["Steel_arm_r"], "joint": "hinge", "pivot": [-.069, .252, 0], "axis": [1, 0, 0]},
                  "key": {"layers": ["Steel_key"], "joint": "spin", "pivot": [0, .202, -.043], "axis": [0, 0, 1]}}
    dome = [g for g in steel if g["name"] in ("dome",)]
    steel = [g for g in steel if g["name"] != "dome"]
    about = "Mass: a tin robot of pressed boxes with rounded seams. Cut: chest panel, seams, vents, mouth grille, claw gaps. Added: two gauges with needles, lamp windows, knobs, rimmed eyes, red ear knobs with antennae, dome lamp, jointed arms with C claws, jointed legs on big red shoes, a butterfly key in the back."
    return about, t, [L("Steel", steel, .28, .55), L("Plastic_eyes", lens, .2), L("Plastic_dome", dome, .15), L("Steel_arm_l", arm(1), .28, .55), L("Steel_arm_r", arm(-1), .28, .55), L("Steel_key", key, .3, .6)]

# ============================================================ BASEBALL BAT
@design("baseball_bat", "c02")
def baseball_bat():
    ASH, ASH_D, TAPE, TAPE_E, TAPE_G = "#d9a864", "#b98545", "#2f3542", "#66718c", "#101218"
    prof = [[0, -.430], [.021, -.4285], [.0258, -.420], [.0252, -.410], [.0185, -.401], [.0137, -.388], [.0126, -.36], [.0126, -.25], [.0135, -.16], [.0158, -.07],
            [.0195, .02], [.0248, .11], [.0298, .19], [.0328, .27], [.0338, .34], [.0334, .39], [.0318, .412], [.0290, .424], [.0245, .430]]
    def r_at(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return .0126
    wood = [lathe("turned", [0, 0, 0], prof, ASH),
            ball("cup", [0, .4375, 0], [.043, .034, .043], ASH_D, mode="sub"),
            ball("knob_dimple", [0, -.4335, 0], [.016, .010, .016], ASH_D, mode="sub"),
            # a few long grain lines, each on its own tilted plane
            *[box(f"grain{i}", [0, .20+dy, dz], [.001, .34, .08], ASH_D, rotate=[rx, ry, rz], mode="seam", blend=.0011) for i, (dy, dz, rx, ry, rz) in
              enumerate(((.02, .0, 1.5, 24, 2), (-.03, .0, -2.0, 71, -1.5), (.05, .0, 2.5, -38, 1), (-.02, .0, -1.0, -76, -3)))]]
    # the tape: a sleeve, then the overlapping edge and its shadow line wound round as true helices
    y0, y1, pitch, K = -.386, -.150, .021, 20.0
    sleeve = [[r_at(y)+.0017, y] for y in (-.386, -.37, -.34, -.29, -.25, -.20, -.175, -.150)]
    def helix(n, off, lift, r, c, **k):
        out, turns = [], int((y1-y0-.004)/pitch)
        for j in range(turns):
            pts = []
            for i in range(9):
                u = j+i/8; y = y0+.004+off+pitch*u; a = u*2*math.pi; R_ = r_at(y)+lift
                pts.append((R_*math.cos(a)*K, y*K, R_*math.sin(a)*K, r*K))
            out.append(spl(f"{n}{j}", pts, c, **k))
        return out
    wound = helix("edge", 0, .0022, .0012, TAPE_E)+helix("shade", .0046, .0025, .0011, TAPE_G, mode="sub")
    tape = [lathe("sleeve", [0, 0, 0], sleeve, TAPE), ball("bore", [0, 0, 0], [.001, .001, .001], TAPE, mode="sub"),
            grp("wound", wound, size=1/K),
            lathe("end_band", [0, 0, 0], [[.0120, -.156], [r_at(-.150)+.0027, -.154], [r_at(-.140)+.0027, -.141], [.0125, -.139]], TAPE_G)]
    tape.pop(1)
    # lying along z, both the barrel and the knob touching the ground
    lie = lambda k: [grp("lying", k, at=[0, .0305, 0], rotate=[89.4, 0, 0])]
    t = old("baseball_bat")
    about = "Mass: one turned profile from knob to barrel, life size 86 cm, lying down. Cut: cupped barrel end, dimple in the knob, grain lines. Added: grip tape as a sleeve with its overlapping edge wound in a true spiral and a closing band."
    return about, t, [L("Wood", lie(wood), .5), L("Leather_grip", lie(tape), .65)]

# ================================================================ GIFT BOX
@design("gift_box", "c02")
def gift_box():
    RED, RED_F, RED_D, LID, LID_F, GOLD, GOLD_D = "#cf2c38", "#da3a44", "#8e1822", "#d9333f", "#e4454e", "#f2bd3a", "#c28d1f"
    W, H = .220, .198; h = W/2
    body = [box("case", [0, H/2, 0], [W, H, W], RED, round=.015)]
    def flap(n, pts, out, c):
        return grp(n, [front("sheet", pts, h-.002, h+out, c)])
    ends = []
    for turn in (90, -90):
        k = [flap("side_l", [(-h+.001, .004), (-.012, .095), (-h+.001, .178)], .0012, RED_F), flap("side_r", [(h-.001, .004), (.012, .095), (h-.001, .178)], .0012, RED_F),
             flap("bottom", [(-h+.001, .001), (h-.001, .001), (0, .122)], .0022, LID_F)]
        ends.append(grp(f"end{turn}", k, rotate=[0, turn, 0]))
    body += ends
    # creases where the paper is folded round the faces
    body += [box("crease_f", [-.062, .048, h], [.0009, .128, .006], RED_D, rotate=[0, 0, -49], mode="seam", blend=.0012),
             box("crease_b", [.064, .050, -h], [.0009, .130, .006], RED_D, rotate=[0, 0, 50], mode="seam", blend=.0012),
             box("lap", [.052, H/2, -h], [.0009, H, .006], RED_D, mode="seam", blend=.0012)]
    RW = .040
    ribbon = [box("band_front", [0, .094, h+.0009], [RW, .187, .0044], GOLD, round=.08),
              box("band_back", [0, .094, -h-.0009], [RW, .187, .0044], GOLD, round=.08),
              box("band_side", [h+.0012, .094, 0], [.0044, .187, RW], GOLD, round=.08, mirror="x"),
              box("under_x", [0, .0015, 0], [W+.004, .003, RW], GOLD), box("under_z", [0, .0015, 0], [RW, .003, W+.004], GOLD),
              *[box(f"sel{i}", at, size, GOLD_D, mode="seam", blend=.0011) for i, (at, size) in enumerate((([.0145, .1, h+.003], [.0008, .2, .006]), ([-.0145, .1, h+.003], [.0008, .2, .006]),
                                                                                                        ([h+.0034, .1, .0145], [.006, .2, .0008]), ([h+.0034, .1, -.0145], [.006, .2, .0008])))]]
    # the lid: a shallow cap with a wrapped edge
    LW, LY0, LY1 = .234, .176, .224; lh = LW/2
    lid = [box("cap", [0, (LY0+LY1)/2, 0], [LW, LY1-LY0, LW], LID, round=.05),
           box("hollow", [0, LY0, 0], [W+.003, .052, W+.003], RED_D, mode="sub"),
           *[grp(f"fold{turn}", [front("tri", [(-lh+.004, LY1-.003), (-lh+.004, LY0+.001), (-.050, LY0+.001)], lh-.002, lh+.0011, LID_F),
                                 front("tri2", [(lh-.004, LY1-.003), (lh-.004, LY0+.001), (.050, LY0+.001)], lh-.002, lh+.0011, LID_F)], rotate=[0, turn, 0]) for turn in (90, -90)],
           box("edge_fold", [0, LY0+.007, lh], [LW+.01, .0009, .006], RED_D, mode="seam", blend=.0011),
           box("edge_fold_b", [0, LY0+.007, -lh], [LW+.01, .0009, .006], RED_D, mode="seam", blend=.0011)]
    TOP = LY1
    bow = [box("top_x", [0, TOP+.0006, 0], [LW+.004, .0034, RW], GOLD), box("top_z", [0, TOP+.0009, 0], [RW, .0034, LW+.004], GOLD),
           box("drop_x", [lh+.0012, (LY0+LY1)/2+.001, 0], [.0042, LY1-LY0, RW], GOLD, mirror="x"), box("drop_z", [0, (LY0+LY1)/2+.001, lh+.0012], [RW, LY1-LY0, .0042], GOLD),
           box("drop_zb", [0, (LY0+LY1)/2+.001, -lh-.0012], [RW, LY1-LY0, .0042], GOLD)]
    def loop(n, yaw, lift, ln, rr, width, c):
        """A hollow teardrop of ribbon: from the knot out along x, its open eye facing the sides."""
        def drop(nm, shrink, wid, col, **k):
            r = rr-shrink; x = ln-rr
            a = math.asin(r/math.hypot(x, 0)) if r < x else 1.2
            tx, ty = x-r*math.sin(a), r*math.cos(a)
            x0 = shrink*2.0
            return grp(nm, [cyl("round", [x, 0, 0], r, wid, col, axis="z"), front("neck", [(x0, -.0045+shrink), (tx, -ty), (x+.001, 0), (tx, ty), (x0, .0045-shrink)], -wid/2, wid/2, col)], **k)
        kids = [drop("outer", 0, width, c), drop("inner", .0036, width+.02, GOLD_D, mode="sub"),
                box("pinch_a", [.006, 0, width/2+.006], [.052, .09, .016], c, rotate=[0, 24, 0], mode="sub"),
                box("pinch_b", [.006, 0, -width/2-.006], [.052, .09, .016], c, rotate=[0, -24, 0], mode="sub"),
                box("fold_line", [.035, 0, 0], [.05, .2, .0009], GOLD_D, mode="seam", blend=.0012)]
        return grp(n, [grp("tilt", kids, rotate=[0, 0, lift])], at=[0, TOP+.012, 0], rotate=[0, yaw, 0])
    bow += [loop("loop_r", -8, 17, .100, .025, .046, GOLD), loop("loop_l", 188, 20, .095, .024, .046, GOLD),
            loop("loop_back", 104, 28, .062, .018, .036, "#e9b132")]
    def tail(n, yaw, ln, wob):
        k = [box("root", [0, .006, .024], [.026, .0042, .052], GOLD, rotate=[12, 0, 0], round=.1),
             box("run", [0, .0006, .045+(ln-.045)/2], [.031, .0038, ln-.038], GOLD, round=.08),
             box("notch", [0, 0, ln+.014], [.027, .03, .027], GOLD_D, rotate=[0, 45, 0], mode="sub"),
             box("centre", [0, .003, ln*.6], [.0009, .03, ln*.55], GOLD_D, mode="seam", blend=.0012)]
        return grp(n, k, at=[0, TOP+.0028, 0], rotate=[0, yaw, 0])
    bow += [tail("tail_r", 33, .112, 1), tail("tail_l", -40, .104, -1),
            grp("knot", [ball("core", [0, TOP+.015, 0], [.034, .032, .050], GOLD), box("wrap_a", [.009, TOP+.016, 0], [.0012, .05, .06], GOLD_D, rotate=[0, 6, -18], mode="seam", blend=.002),
                         box("wrap_b", [-.009, TOP+.016, 0], [.0012, .05, .06], GOLD_D, rotate=[0, -6, 18], mode="seam", blend=.002)])]
    t = old("gift_box")
    about = "Mass: a wrapped box and a shallow lid. Cut: lid hollow, paper creases, ribbon edge lines, hollow bow loops, notched tail ends. Added: folded paper flaps at both ends, ribbon standing on the paper, three bow loops, knot and two tails on the lid."
    return about, t, [L("Cardboard", body, .7), L("Silk_ribbon", ribbon, .35), L("Cardboard_lid", lid, .7), L("Silk_bow", bow, .35)]

# ================================================================ LEMONADE
@design("lemonade", "c02")
def lemonade():
    GL, GL_D, GL_L, RED, WHT, PEEL, PITH, PULP, PULP_D, PEEL_D = "#dff0f5", "#b4d4e0", "#f4fbfd", "#dc3038", "#fbf6ea", "#f4c614", "#fbf3cf", "#f7df4e", "#efcf2e", "#dba90c"
    glass = [lathe("wall", [0, 0, 0], [[.0300, 0], [.0338, .0016], [.0345, .006], [.0355, .024], [.0400, .085], [.0448, .149], [.0452, .1525]], GL),
             lathe("inside", [0, 0, 0], [[0, .0215], [.024, .022], [.0300, .0245], [.0322, .031], [.0368, .085], [.0426, .160]], GL_L, mode="sub"),
             ball("punt", [0, -.0065, 0], [.046, .022, .046], GL_D, mode="sub"),
             ringy("base_line", .06, .0338, .0016, GL_D, at=(0, .0185, 0)) | {"mode": "seam", "blend": .0009},
             ringy("lip", .0456, .0424, .0036, GL_L, at=(0, .1515, 0), rd=1.0)]
    # the straw: two runs and a ribbed elbow, striped
    A, B, C_, D_ = V3(-.014, .026, .006), V3(.030, .172, -.004), V3(.036, .1855, -.0052), V3(.078, .208, -.008)
    def mix(p, q, u): return tuple(a+(b-a)*u for a, b in zip(p, q))
    straw = []
    for nm, p, q, cnt in (("low", A, B, 13), ("high", C_, D_, 5)):
        for i in range(cnt):
            col = RED if i % 2 else WHT
            straw.append(rod(f"{nm}{i}", mix(p, q, i/cnt), mix(p, q, (i+1)/cnt), .00505 if i % 2 else .0048, col, .0))
    for i in range(6):
        u = i/5; p = mix(mix(B, (.032, .181, -.0045), u), mix((.032, .181, -.0045), C_, u), u); straw.append(ball(f"rib{i}", p, .0112, WHT))
    for i in range(5):
        u = (i+.5)/5; p = mix(mix(B, (.032, .181, -.0045), u), mix((.032, .181, -.0045), C_, u), u); straw.append(ball(f"pinch{i}", p, .0084, "#e9e1cf"))
    straw.append(rod("mouth_bore", mix(C_, D_, .86), mix(C_, D_, 1.1), .0028, "#8b8778", .0, mode="sub"))
    # the lemon wheel, slit over the rim
    R = .0335
    sl = [cyl("peel", [0, 0, 0], R, .0082, PEEL, axis="z", round=.45), cyl("pith_step", [0, 0, 0], R*.875, .02, PITH, axis="z", mode="sub"),
          cyl("pith", [0, 0, 0], R*.88, .0078, PITH, axis="z", round=.1)]
    for i in range(9):
        a = i*40+8; grow = (1, .96, 1.02, .98, 1, .95, 1.01, .97, 1)[i]
        sl.append(grp(f"seg{i}", [front("wedge", [(0, .0045), (-.0062, .0165*grow), (-.0082, .0235*grow), (-.0046, .0262*grow), (.0046, .0262*grow), (.0082, .0235*grow), (.0062, .0165*grow)], -.0047, .0047, PULP),
                                  box("juice", [0, .019*grow, 0], [.0006, .012, .0104], PULP_D, mode="seam", blend=.0006)], rotate=[0, 0, a]))
    sl.append(cyl("eye", [0, 0, 0], .0028, .0096, PITH, axis="z", round=.3))
    slice_ = [grp("wheel", sl, at=[-.0475, .1605, .004], rotate=[0, 0, 12]),
              box("slit", [-.0441, .1315, .004], [.0040, .046, .03], PITH, rotate=[0, 0, -3.5], mode="sub")]
    t = old("lemonade")
    about = "Mass: a tapering tumbler with a heavy base, left empty for the game's drink. Cut: inside, punt under the foot, base line, slit in the lemon wheel. Added: rounded lip, a striped bent straw with a ribbed elbow, a lemon wheel with rind, pith and nine segments on the rim."
    return about, t, [L("Glass", glass, .04, .1), L("Paper_straw", straw, .5), L("Fruit_slice", slice_, .35)]
def V3(*p): return tuple(p)

# ================================================================= DIAMOND
@design("diamond", "c02")
def diamond():
    Rg, Rt = .5, .28; yg0 = .0; yg1 = .032
    th_c = math.radians(34.5); th_p = math.radians(40.9)
    def pt(r, y, a): return (r*sn(a), y, r*cs(a))
    yt = yg1+(Rg-Rt)*math.tan(th_c)
    rm = .392; ym = yg1+(Rg-rm*cs(22.5))*math.tan(th_c)          # where two kites and a star meet
    yc = yg0-Rg*math.tan(th_p)
    rp = .135; yp = yg0-(Rg-rp*cs(22.5))*math.tan(th_p)          # tips of the long lower girdle facets
    def facet(n, p, q, r_, c, inside=(0, -.1, 0)):
        u = [b-a for a, b in zip(p, q)]; v = [b-a for a, b in zip(p, r_)]
        nr = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
        cen = [(a+b+d)/3 for a, b, d in zip(p, q, r_)]
        if sum(a*(b-d) for a, b, d in zip(nr, cen, inside)) < 0: nr = [-a for a in nr]
        return plane(n, nr, cen, c, 4)
    cuts = [box("stone", [0, (yt+yc)/2, 0], [1.02, yt-yc, 1.02], "#e8f7ff")]
    cuts.append(plane("table", (0, 1, 0), (0, yt, 0), "#dff2fd", 4))
    for k in range(8):
        a = 45*k; S_ = pt(rm, ym, a+22.5); S0 = pt(rm, ym, a-22.5); T0 = pt(Rt, yt, a); T1 = pt(Rt, yt, a+45); Mk = pt(Rg, yg1, a); M1 = pt(Rg, yg1, a+45); G = pt(Rg, yg1, a+22.5)
        cuts.append(facet(f"kite{k}", T0, Mk, S_, ("#b6dbf4", "#e4f4fd")[k % 2]))
        cuts.append(facet(f"star{k}", T0, T1, S_, ("#ffffff", "#98c4e8")[k % 2]))
        cuts.append(facet(f"upper_a{k}", Mk, S_, G, ("#d3ecfb", "#a9d2f0", "#f4fbff", "#c2e2f7")[k % 4]))
        cuts.append(facet(f"upper_b{k}", M1, S_, G, ("#f4fbff", "#c9e6f9", "#a0cbec", "#e2f3fd")[k % 4]))
        Bk = pt(Rg, yg0, a); B1 = pt(Rg, yg0, a+45); Gb = pt(Rg, yg0, a+22.5); Pk = pt(rp, yp, a+22.5); C_ = (0, yc, 0)
        cuts.append(facet(f"main{k}", Bk, C_, Pk, ("#a9dcff", "#e6f6ff")[k % 2]))
        cuts.append(facet(f"low_a{k}", Bk, Pk, Gb, ("#d2efff", "#a4d8ff", "#f4fbff", "#bfe4ff")[k % 4]))
        cuts.append(facet(f"low_b{k}", B1, Pk, Gb, ("#f4fbff", "#c4e8ff", "#98d0ff", "#dcf2ff")[k % 4]))
        for j, (p, q) in enumerate(((Bk, Gb), (Gb, B1))):
            m = [(p[0]+q[0])/2, 0, (p[2]+q[2])/2]
            cuts.append(plane(f"girdle{k}_{j}", m, (m[0], 0, m[2]), ("#f7fcff", "#bfdff6")[(k+j) % 2], 4))
    cuts.append(plane("culet", (0, -1, 0), (0, yc+.022, 0), "#cfe9fa", 4))
    D = .02
    stone = [grp("brilliant", [grp("cut", cuts, at=[0, -(yc+.022), 0])], size=D)]
    t = old("diamond")
    t.pop("scale", None)
    about = "Mass: one brilliant cut stone, 2 cm across, standing on a tiny culet. Cut: table, eight star and eight kite facets, sixteen upper girdle facets, a faceted girdle, sixteen long lower facets and eight pavilion mains."
    return about, t, [L("Diamond", stone, .04, .15)]

# ==================================================================== MOON
def aim(nr):
    """rotate that turns local +Z onto the direction nr."""
    l = math.hypot(*nr); x, y, z = (q/l for q in nr)
    return P(-math.degrees(math.asin(max(-1, min(1, y)))), math.degrees(math.atan2(x, z)), 0)

@design("moon", "c02")
def moon():
    BASE, HI, LOW, DEEP, MARE, MARE_D = "#cdcbc4", "#dddbd3", "#b0aea7", "#9a9891", "#a5a4a0", "#9b9a96"
    a, c = .535, .165                      # half width, half depth of the lens
    CX, CY, CR = .215, .185, .445          # the bite
    def surf(x, y, sg=1): return sg*c*math.sqrt(max(0, 1-(x*x+y*y)/(a*a)))
    def nrm(x, y, z): return (x/a**2, y/a**2, z/c**2)
    def on(x, y, rr): return math.hypot(x, y) < a-rr*.9 and math.hypot(x-CX, y-CY) > CR+rr*.9
    body = [ball("lens", [0, 0, 0], [2*a, 2*a, 2*c], BASE),
            ball("rim_trim", [0, 0, 0], [2*a-.026, 2*a-.026, 1.5], BASE, mode="intersect", blend=.008),
            ball("bite", [CX, CY, 0], [2*CR, 2*CR, 2.2], LOW, mode="sub", blend=.012)]
    rnd = random.Random(11)
    # dark seas: clumps of very shallow hollows with ragged outlines
    for sg in (1, -1):
        blots = []
        for i, (mx, my, mr) in enumerate(((-.335, -.07, .095), (-.28, -.21, .085), (-.25, -.31, .070), (-.36, .15, .060), (-.345, .22, .045), (-.05, -.385, .055), (-.15, -.39, .050))):
            for j in range(4):
                q = j*1.6+rnd.uniform(-.5, .5); d = 0 if j == 0 else mr*rnd.uniform(.45, .80); r = mr*(.92 if j == 0 else rnd.uniform(.35, .60))
                blots.append(ball(f"blot{i}{j}", [mx+d*math.cos(q), my+d*math.sin(q)*sg, sg*.35], [2*r, 2*r*rnd.uniform(.65, .95), .7], MARE, rotate=[0, 0, rnd.uniform(0, 180)], blend=.035))
        body.append(grp(f"seas{sg}", [grp("outline", blots), ball("floor", [0, 0, 0], [2*a-.005, 2*a-.005, 2*c-.0065], MARE, mode="sub")], mode="sub", blend=.001))
    def crater(n, x, y, r, sg, peak=False):
        z = surf(x, y, sg); nr = nrm(x, y, z); l = math.hypot(*nr); nr = [q/l for q in nr]
        k = [ball("rim", [0, 0, -.22*r], [2.7*r, 2.55*r, .74*r], BASE, blend=.55*r),
             ball("bowl", [.05*r, .03*r, .60*r], [1.90*r, 1.78*r, 1.30*r], DEEP if r > .035 else LOW, mode="sub", blend=.14*r)]
        if peak: k.append(ball("peak", [.05*r, -.08*r, .0], [.5*r, .5*r, .42*r], BASE, blend=.1*r))
        return grp(n, k, at=P(x, y, z), rotate=aim(nr))
    big = [(-.24, -.20, .068, True), (-.40, .03, .040, False), (.10, -.42, .052, True), (-.27, .27, .036, False), (-.06, -.33, .028, False), (-.43, -.18, .030, False),
           (.27, -.39, .026, False), (-.16, .41, .025, False), (-.36, -.31, .018, False), (-.21, -.02, .022, False), (.02, -.48, .017, False), (-.45, .14, .018, False)]
    for sg in (1, -1):
        for i, (x, y, r, pk) in enumerate(big):
            x2, y2 = (x, y) if sg > 0 else (x*.96+.02*math.sin(i*2.1), y*.95-.025*math.cos(i*1.7))
            if on(x2, y2, r*.8): body.append(crater(f"crater{sg}_{i}", x2, y2, r, sg, pk))
        k = 0
        while k < 24:
            x, y = rnd.uniform(-.53, .45), rnd.uniform(-.53, .5); r = .006+.012*rnd.random()**2
            if not on(x, y, r*1.6): continue
            z = surf(x, y, sg); n = nrm(x, y, z); l = math.hypot(*n); n = [q/l for q in n]
            body.append(ball(f"pit{sg}_{k}", [x+n[0]*r*.45, y+n[1]*r*.45, z+n[2]*r*.45], 2*r, DEEP, mode="sub", blend=.002)); k += 1
    y_floor = -.522
    body.append(box("sole", [0, y_floor-.3, 0], [2, .6, 1], LOW, mode="sub"))
    t = old("moon")
    about = "Mass: a thick lens-shaped disc with a round bite, leaving a crescent with two sharp horns, standing on its belly. Cut: ragged shallow seas, crater bowls, many small pits of unlike size, a flat sole. Added: raised crater rims and central peaks."
    return about, t, [L("Lumber", [grp("moon", body, at=[0, -y_floor, 0])], .75)]

# ===================================================================== SUN
@design("sun", "c02")
def sun():
    GOLD, GOLD_L, GOLD_D, RAY, RAY_L, EYE, MOUTH, CHEEK, WHITE = "#f6bd22", "#ffd04a", "#c98a10", "#f0a51c", "#ffc43a", "#5a3310", "#7a3d10", "#f58a3a", "#ffffff"
    R = .285
    rays = []
    for i in range(12):
        long_ = i % 2 == 1; bend = 1 if i % 2 else -1
        r1 = .625 if long_ else .535
        def pts(z, rs):
            out = []
            for j, (u, off, rr) in enumerate(((0, 0, .078), (.25, .042, .060), (.50, .012, .043), (.74, -.036, .028), (1.0, .018, .0115))):
                out.append((off*bend*(1 if long_ else .85), R-.045+(r1-R+.045)*u, z, rr*rs))
            return out
        ray = grp("flat", [spl("blade", pts(0, 1.0), RAY), box("slab", [0, .45, 0], [.5, .6, .078], RAY, mode="intersect", blend=.02)])
        ridge = [spl("ridge_f", [(x, y, .022, max(.0102, r*.34)) for x, y, z, r in pts(0, 1.0)], RAY_L, blend=.012),
                 spl("ridge_b", [(x, y, -.022, max(.0102, r*.34)) for x, y, z, r in pts(0, 1.0)], RAY_L, blend=.012)]
        rays.append(grp(f"ray{i}", [ray, *ridge], rotate=[0, 0, i*30]))
    def fz(x, y): return .112*math.sqrt(max(0, 1-(x*x+y*y)/.34**2))
    def arc(n, cx, cy, r, a0, a1, th, z, c, **k):
        pts = [(cx+r*cs(a0+(a1-a0)*j/6), cy+r*sn(a0+(a1-a0)*j/6)) for j in range(7)]
        return spl(n, [(x, y, z if z is not None else fz(x, y)+.001, th*(1 if 0 < j < 6 else .82)) for j, (x, y) in enumerate(pts)], c, **k)
    face_ = [ball("dome", [0, 0, 0], [.68, .68, .224], GOLD), cyl("trim", [0, 0, 0], R, .3, GOLD, axis="z", mode="intersect", blend=.012),
             ringz("rim", R+.022, R-.026, -.055, .055, GOLD_L, rd=.45),
             ringz("rim_line", R-.040, R-.050, -.2, .2, GOLD_D) | {"mode": "seam", "blend": .007}]
    front_face = [ball("eye", [.095, .045, fz(.095, .045)-.010], [.062, .082, .042], EYE),
                  ball("glint", [.083, .065, fz(.083, .065)+.0095], [.022, .022, .012], WHITE),
                  arc("lid", .095, .045, .052, 28, 152, .0105, None, GOLD_D),
                  arc("brow", .100, .070, .072, 52, 128, .0115, None, GOLD_D),
                  ball("cheek", [.150, -.045, fz(.150, -.045)-.018], [.085, .065, .048], CHEEK, blend=.012)]
    mid = [arc("smile", 0, .035, .128, 232, 308, .0135, None, MOUTH),
           arc("dimple_l", -.080, -.062, .024, 110, 200, .0102, None, MOUTH), arc("dimple_r", .080, -.062, .024, -20, 70, .0102, None, MOUTH),
           arc("lower_lip", 0, -.048, .060, 245, 295, .012, None, GOLD_D),
           ball("nose", [0, -.008, fz(0, -.008)-.012], [.050, .068, .052], GOLD_L, blend=.022)]
    both = [grp("front", [grp("pair", front_face, mirror="x"), *mid])]
    both.append(grp("back", [grp("turned", [grp("pair", front_face, mirror="x"), *mid], rotate=[0, 180, 0])]))
    LOW = .556
    sunk = [grp("rays", rays), grp("face", face_), *both]
    t = old("sun")
    about = "Mass: a domed golden disc with a raised rim. Added: twelve flat wavy tapering rays, long and short in turn and bending opposite ways, each with a ridge; a calm face in relief on both sides with open eyes, lids, brows, nose, smile and cheeks."
    K = .915
    return about, t, [L("Lumber", [grp("sun", [grp("at_size", sunk, size=K)], at=[0, LOW*K, 0])], .42, .25)]

def count(s): return sum(count(c) for c in s["children"]) if "children" in s else 1

if __name__ == "__main__":
    for t in (sys.argv[1:] or list(FUN)):
        t, _, only = t.partition(":")
        for c, fn in FUN[t].items():
            if only and c != only: continue
            about, tg, layers = fn()
            json.dump({"about": about, "tags": tg, "layers": layers}, open(ROOT / DIRS[t] / "candidates" / f"{c}.json", "w"), indent=1)
            print(t, c, sum(count(s) for l in layers for s in l["shapes"]), "shapes")
