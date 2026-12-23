"""Batch SK42: five turrets on one shared base ring (dia .90, .08 high, 12 bolts on .80). Gun toward +z.
python tools/designs/sk_42.py [type ...]   writes the next free candidates/cNN.json."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, grp, rad, L
from scifi_kit import *
from panel_lines import follow

R2 = 2**.5


def base_ring():
    """The shared mount: (Hull casting, Metal bolts). Flat on y = 0."""
    ring = grp("base_ring", [cyl("disc", [0, .04, 0], .45, .08, HULL_D, round=.12),
                             cyl("race", [0, .09, 0], .33, .03, HULL_L, round=.15, blend=.006),
                             cyl("scallop", [0, .08, 0], .355, .024, HULL_D, mode="sub"),
                             cyl("race_back", [0, .085, 0], .32, .035, HULL_L, round=.1, blend=.004),
                             cyl("underside", [0, 0, 0], .24, .04, HULL_D, mode="sub", blend=.004),
                             cyl("spigot", [0, .022, 0], .11, .044, HULL_D, round=.1)])
    bolts = grp("base_bolts", [cyl("head", [0, 0, 0], .024, .024, STEEL, round=.25),
                               cyl("socket", [0, .012, 0], .011, .014, DARK, mode="sub")], at=[0, .087, 0], repeat=rad(12, .40, "y"))
    return ring, bolts


def housing(n, w, y0, y1, z0, z1, e, ft, rt, fb, rb, x=0, c=HULL, cross=None, side=True, top=True, extra=()):
    """Faceted armour box: long top and bottom edges chamfered by e, side profile corners clipped ft/rt/fb/rb (all > e).
    Lines: a panel parallel to each side face's edges, one on the roof, and `cross` = (za, zb) running over the shoulders."""
    ym, zm, h = (y0+y1)/2, (z0+z1)/2, w/2
    kids = [box("block", [0, ym, zm], [w, y1-y0, z1-z0], c)]
    for nm, y, z, k in (("ft", y1, z1, ft), ("rt", y1, z0, rt), ("fb", y0, z1, fb), ("rb", y0, z0, rb)):
        kids.append(box("cut_"+nm, [0, y, z], [w+.2, k*R2, k*R2], c, mode="sub", rotate=[45, 0, 0], blend=.012))
    for nm, y in (("top", y1), ("bot", y0)):
        kids.append(box("edge_"+nm, [h, y, zm], [e*R2, e*R2, z1-z0+.2], c, mode="sub", rotate=[0, 0, 45], mirror="x", blend=.012))
    kids += list(extra)
    lines = []
    if side:
        a, b = y0+e, y1-e
        # a clip barely past the edge chamfer leaves too short a face edge to inset: that corner stays square
        pts = []
        for c_, p, q, sq in ((fb, (a, z1-fb+e), (y0+fb, z1), (a, z1)), (ft, (y1-ft, z1), (b, z1-ft+e), (b, z1)),
                             (rt, (b, z0+rt-e), (y1-rt, z0), (b, z0)), (rb, (y0+rb, z0), (a, z0+rb-e), (a, z0))):
            pts += [(h, *p), (h, *q)] if c_-e > .045 else [(h, *sq)]
        lines.append(follow("side", pts, .035, inside=(0, ym, zm), corner=.025, t=.05, c=DARK, mirror="x"))
    if top:
        pts = [(-h+e, y1, z0+rt), (h-e, y1, z0+rt), (h-e, y1, z1-ft), (-h+e, y1, z1-ft)]
        lines.append(follow("roof", pts, .03, inside=(0, ym, zm), corner=.02, t=.05, c=DARK))
    if cross:
        lines.append(box("over_shoulder", [0, y1+.05, (cross[0]+cross[1])/2], [w+.2, .1+2*(e+.06), cross[1]-cross[0]], DARK, blend=.025))
    if lines:
        kids.append(grp("lines", lines, mode="seam", blend=.009, chamfer=True))
    return grp(n, kids, at=[x, 0, 0])


def turntable():
    return [cyl("drum", [0, .135, 0], .27, .09, HULL, round=.12),
            cyl("deck", [0, .19, 0], .23, .04, HULL_L, round=.15, blend=.012)]


def yoke(x, ty, t=.09):
    """Two cast cheeks on the turntable, trunnion axis along x at height ty, inner faces at |x| = x - t/2."""
    mid = (ty+.17)/2
    a = math.degrees(math.atan(.07/(ty-.17)))
    zf = .155
    cheek = grp("cheek", [box("leg", [x, mid, 0], [t, ty-.17, .34], HULL, round=.08),
                          box("rake_f", [x, mid, zf+.12], [.3, .8, .24], HULL, mode="sub", rotate=[-a, 0, 0], blend=.012),
                          box("rake_r", [x, mid, -zf-.12], [.3, .8, .24], HULL, mode="sub", rotate=[a, 0, 0], blend=.012),
                          cyl("hub", [x, ty, 0], .122, t, HULL, axis="x", round=.1, blend=.02),
                          cyl("boss", [x+t/2+.008, ty, 0], .088, .03, HULL_L, axis="x", round=.12, blend=.012),
                          box("pocket", [x+t/2+.02, mid-.05, 0], [.07, .13, .13], HULL_D, mode="sub", round=.2, blend=.006),
                          box("lid", [x+t/2-.012, mid-.05, 0], [.022, .09, .09], HULL_L, round=.2)], mirror="x", blend=.028)
    pins = grp("trunnion_pins", [cyl("pin", [x+t/2+.028, ty, 0], .042, .026, STEEL, axis="x", round=.25),
                                 grp("nuts", [cyl("nut", [0, 0, 0], .011, .02, STEEL, axis="x", round=.2)], at=[x+t/2+.024, ty, 0], repeat=rad(6, .064, "x"))], mirror="x")
    return cheek, pins


def barrel(n, x, y, z0, z1, r, ports=(.11, .065), groove=True):
    """Machined barrel from z0 to the muzzle z1: recoil sleeve, shoulder collar, tube, muzzle brake with four ports."""
    s = z0+(z1-z0)*.36
    def z(nm, a, b, rr, col=HULL_D, **k): return cyl(nm, [0, 0, (a+b)/2], rr, b-a, col, axis="z", **k)
    kids = [z("sleeve", z0, s, r*1.65, HULL, round=.06), z("collar", s-.045, s, r*1.9, HULL_L, round=.12, blend=.004),
            z("tube", s-.02, z1-.05, r, blend=.01), z("brake", z1-.16, z1, r*1.5, HULL, round=.08, blend=.006),
            *([z("groove_a", z0+.06, z0+.075, r*3, HULL, mode="seam", blend=.008)] if groove else []),
            z("bore", z1-.2, z1+.1, r*.58, DARK, mode="sub")]
    for i, q in enumerate(ports):
        kids.append(box(f"port{i}", [0, 0, z1-q], [r*4, r*.8, .022], DARK, mode="sub", round=.2, blend=.003))
    return grp(n, kids, at=[x, y, 0])


def nuts(n, pts, axis, r=.014, **k):
    return grp(n, [cyl(f"nut{i}", p, r, .022, STEEL, axis=axis, round=.25) for i, p in enumerate(pts)], **k)


def finish(about, hull, frame, metal, glass=()):
    ring, bolts = base_ring()
    layers = [L("Hull", [ring]+hull, .55, .6), L("Frame", frame, .5, .8), L("Metal", [bolts]+metal, .3, 1)]
    if glass: layers.append(L("Glass", list(glass), .1, 0))
    return about+" Stands on the shared turret ring (dia .90, 12 bolts on .80, flat on y=0).", layers


def turret_single():
    ty = .52
    cheek, pins = yoke(.232, ty)
    mount = grp("yoke_casting", turntable()+[cheek])
    gun = housing("receiver", .34, .37, .72, -.40, .30, .075, .15, .10, .11, .13, cross=(-.21, -.07))
    ammo = grp("ammo_box", [box("case", [0, .53, -.485], [.27, .24, .19], HULL_D, round=.08),
                            box("clip_t", [0, .65, -.58], [.5, .11, .11], HULL_D, mode="sub", rotate=[45, 0, 0], blend=.01),
                            box("clip_b", [0, .41, -.58], [.5, .11, .11], HULL_D, mode="sub", rotate=[45, 0, 0], blend=.01),
                            grp("lid_line", [box("p", [0, .53, -.485], [.5, .15, .11], DARK, round=.2)], mode="seam", blend=.008)])
    sight = grp("sight", [box("body", [0, .735, .0], [.08, .08, .16], HULL_L, round=.2),
                          box("hood", [0, .735, .095], [.06, .05, .05], HULL_L, mode="sub", blend=.004)])
    face = grp("mantlet", [box("plate", [0, ty, .31], [.24, .23, .07], HULL_L, round=.12),
                           cyl("socket", [0, ty, .35], .115, .06, HULL_L, axis="z", round=.1, blend=.012)])
    frame = [barrel("gun_barrel", 0, ty, .34, 1.20, .062),
             grp("recoil", [cyl("tube", [0, ty-.12, .48], .036, .40, HULL_D, axis="z", round=.15),
                            box("lug", [0, ty-.075, .60], [.07, .10, .06], HULL_D, round=.2, blend=.012)])]
    metal = [pins, cyl("trunnion", [0, ty, 0], .06, .40, STEEL, axis="x"), cyl("rod", [0, ty-.12, .70], .02, .10, STEEL, axis="z"),
             nuts("face_nuts", [[.092, ty+.085, .347], [-.092, ty+.085, .347], [.092, ty-.085, .347], [-.092, ty-.085, .347]], "z")]
    return finish("Single heavy gun turret. Cast yoke on a turntable, faceted armour receiver on two trunnions, bolted ammunition box behind, "
                  "sleeved barrel with ported muzzle brake and a recoil cylinder under it, roof sight.",
                  [mount, gun, ammo, sight, face], frame, metal, [box("lens", [0, .735, .076], [.058, .048, .012], GLASS, round=.2)])


def turret_twin():
    ty, px = .53, .285
    neck = grp("pedestal", turntable()+[box("neck", [0, .33, -.01], [.25, .27, .28], HULL, round=.1, blend=.03),
                                        box("rake", [0, .33, .24], [.5, .5, .16], HULL, mode="sub", rotate=[-20, 0, 0], blend=.012),
                                        cyl("bearing", [0, ty, 0], .12, .27, HULL, axis="x", round=.06, blend=.025),
                                        box("door", [0, .31, .14], [.14, .12, .05], HULL_D, mode="sub", round=.2, blend=.005)])
    head = housing("head", .24, .48, .75, -.26, .19, .055, .11, .09, .08, .08, cross=(-.12, -.02), side=False)
    pods = [housing(f"pod_{s}", .21, .39, .66, -.34, .27, .055, .10, .08, .075, .10, x=sg*px, top=False, side=False, cross=(-.20, -.09) if sg > 0 else (-.02, .08))
            for s, sg in (("r", 1), ("l", -1))]
    for pod, sg in zip(pods, (1, -1)):
        # outer side face of the pod, edges as housing() leaves them; added after the lines so they stop at the plate
        e, y0, y1, z0, z1, fb, ft, rt, rb, h = .055, .39, .66, -.34, .27, .075, .10, .08, .10, sg*.105
        a, b = y0+e, y1-e
        yz = [(a, z1), (y1-ft, z1), (b, z1-ft+e), (b, z0+rt-e), (y1-rt, z0), (y0+rb, z0), (a, z0+rb-e)]
        pts = [(h, y, z) for y, z in yz]
        pod["children"].append(follow("armour", pts, .028, inside=(0, (y0+y1)/2, (z0+z1)/2), corner=.022, cut=range(len(pts)), t=.04, c=HULL_L, blend=.004))
    neck["children"] += [box("side_pocket", [.125, .30, -.035], [.034, .12, .17], HULL_D, mode="sub", mirror="x", round=.1, blend=.005),
                         box("back_pocket", [0, .30, -.15], [.16, .12, .034], HULL_D, mode="sub", round=.1, blend=.005)]
    hubs = grp("pod_hubs", [cyl("flange", [.165, ty, 0], .095, .04, HULL_L, axis="x", round=.12),
                            cyl("collar", [.14, ty, 0], .075, .03, HULL_L, axis="x", round=.15, blend=.01)], mirror="x")
    frame = [barrel(f"barrel_{i}{j}", sg*px, y, .25, 1.12, .036, ports=(.09,), groove=False) for i, sg in enumerate((1, -1)) for j, y in enumerate((.575, .475))]
    frame.append(grp("clamps", [box("yoke", [px, ty, .52], [.075, .165, .055], FRAME, round=.25)], mirror="x"))
    metal = [cyl("trunnion", [0, ty, 0], .055, .40, STEEL, axis="x"),
             grp("hub_nuts", [grp("ring", [cyl("nut", [0, 0, 0], .01, .018, STEEL, axis="x", round=.2)], at=[.188, ty, 0], repeat=rad(8, .072, "x"))], mirror="x")]
    return finish("Twin turret. A cast central pedestal carries the trunnion shaft and a faceted head; a gun pod with two stacked barrels hangs "
                  "outboard on each side on a bolted hub.", [neck, head, hubs]+pods, frame, metal)


def turret_dual_dome():
    ty, px = .34, .34
    neck = grp("pedestal", turntable()+[cyl("neck", [0, .245, 0], .17, .09, HULL, round=.1, blend=.02),
                                        cyl("swivel", [0, .285, 0], .25, .03, HULL_D, round=.2, blend=.005)])
    prof = [[.245, -.24], [.27, -.13], [.27, .03], [.225, .15], [.13, .22], [0, .245]]
    # front facet: through (y .60, z .21), leaning back 30 degrees
    s, c = .5, math.cos(math.radians(30))
    P = (0, .60, .205)
    on = lambda d: [0, P[1]+s*d, P[2]+c*d]
    front = box("panel", [0, P[1]-c*.02, P[2]+s*.02], [.25, .20, .16], DARK, round=.12)
    front["rotate"] = [-30, 0, 0]
    dome = grp("dome", [{"name": "shell", "brush": "lathe", "at": [0, .54, 0], "profile": prof, "color": HULL_L, "blend": 0},
                        box("flats", [.36, .55, 0], [.28, .8, .8], HULL_L, mode="sub", mirror="x", blend=.022),
                        box("back", [0, .55, -.36], [.8, .8, .24], HULL_L, mode="sub", blend=.022),
                        box("front", on(.15), [.8, .8, .3], HULL_L, mode="sub", rotate=[-30, 0, 0], blend=.02),
                        box("recess", on(0), [.17, .13, .07], HULL_D, mode="sub", rotate=[-30, 0, 0], round=.15, blend=.008),
                        grp("lines", [front], mode="seam", blend=.009, chamfer=True),
                        grp("split_ring", [box("upper", [0, .985, 0], [1, 1, 1], DARK)], mode="seam", blend=.02),
                        grp("hatch", [box("lid", [0, .72, -.22], [.19, .56, .36], DARK, round=.12)], mode="seam", blend=.016)])
    bezel = grp("sensor", [box("frame", [0, 0, -.022], [.15, .11, .03], HULL_D, round=.25),
                           box("window", [0, 0, -.008], [.11, .075, .02], DARK, mode="sub", blend=.004)], at=on(0), rotate=[-30, 0, 0])
    pods = [housing(f"pod_{n}", .17, .245, .47, -.30, .20, .045, .085, .07, .06, .09, x=sg*px, c=HULL, top=False,
                    cross=(-.17, -.08)) for n, sg in (("r", 1), ("l", -1))]
    hubs = grp("pod_hubs", [cyl("flange", [.235, ty, 0], .10, .045, HULL_D, axis="x", round=.12),
                            cyl("collar", [.215, ty, 0], .12, .016, HULL_D, axis="x", round=.2, blend=.006)], mirror="x")
    frame = [hubs]+[barrel(f"barrel_{n}", sg*px, ty, .18, 1.14, .042) for n, sg in (("r", 1), ("l", -1))]
    metal = [grp("hub_nuts", [grp("ring", [cyl("nut", [0, 0, 0], .01, .022, STEEL, axis="x", round=.2)], at=[.252, ty, 0], repeat=rad(8, .08, "x"))], mirror="x"),
             cyl("shaft", [0, ty, 0], .05, .54, STEEL, axis="x")]
    lens = box("lens", on(-.022), [.112, .077, .016], GLASS, round=.3)
    lens["rotate"] = [-30, 0, 0]
    return finish("Domed twin turret. A cast dome on a swivel collar with flat trunnion sides, a sloped sensor face with a recessed window, "
                  "and a gun pod on a bolted hub each side.", [neck, dome, bezel]+pods, frame, metal, [lens])


def link(n, x, p, q, tx, w, c=HULL, **k):
    """Bar in the y-z plane from p = (z, y) to q."""
    dz, dy = q[0]-p[0], q[1]-p[1]
    return box(n, [x, (p[1]+q[1])/2, (p[0]+q[0])/2], [tx, w, math.hypot(dz, dy)], c, rotate=[-math.degrees(math.atan2(dy, dz)), 0, 0], **k)


def turret_arm_gun():
    ax, A, B, C, gx = .17, (.03, .29), (-.27, .45), (0, .64), -.12
    def pocket(n, p, q, side):
        at = lambda t: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)
        return link(n, ax+side*.078, at(.12), at(.88), .09, .085, HULL_D, mode="sub", round=.2, blend=.008)
    arm = grp("arm", [link("lower", ax, A, B, .15, .17, round=.1),
                      link("upper", ax, B, C, .15, .17, round=.1, blend=.025),
                      pocket("low_out", A, B, 1), pocket("low_in", A, B, -1), pocket("up_out", B, C, 1), pocket("up_in", B, C, -1),
                      cyl("knee_foot", [ax, A[1], A[0]], .095, .17, HULL, axis="x", round=.1, blend=.018),
                      cyl("elbow", [ax, B[1], B[0]], .095, .175, HULL, axis="x", round=.1, blend=.018),
                      cyl("shoulder", [ax, C[1], C[0]], .13, .17, HULL, axis="x", round=.08, blend=.018),
                      cyl("boss", [ax+.09, C[1], C[0]], .092, .03, HULL_L, axis="x", round=.12, blend=.012),
                      cyl("elbow_boss", [ax+.09, B[1], B[0]], .06, .03, HULL_L, axis="x", round=.15, blend=.01)], blend=.03)
    seat = S("polygon", "shoulder_seat", [.03, .265, 0], [.42, .13, .42], HULL, points=8, round=.08, blend=.028)
    mount = grp("turntable", turntable()+[seat, arm])
    gun = housing("receiver", .24, .50, .78, -.34, .28, .065, .12, .09, .09, .11, x=gx, cross=(-.19, -.08),
                  extra=[box("vent", [0, .78, .07], [.11, .06, .045], DARK, mode="sub", round=.2, blend=.005)])
    drum = grp("shoulder_drum", [cyl("shaft_case", [.04, C[1], 0], .085, .14, HULL_L, axis="x", round=.05),
                                 cyl("ring_in", [.015, C[1], 0], .112, .045, HULL_L, axis="x", round=.1, blend=.012),
                                 cyl("ring_out", [.078, C[1], 0], .10, .028, HULL_L, axis="x", round=.12, blend=.008)])
    back = grp("back_pack", [box("case", [gx, .63, -.385], [.17, .17, .11], HULL_D, round=.1),
                             box("slot_a", [gx, .66, -.45], [.11, .022, .04], DARK, mode="sub", round=.2),
                             box("slot_b", [gx, .61, -.45], [.11, .022, .04], DARK, mode="sub", round=.2)])
    frame = [barrel("barrel_top", gx, .695, .26, 1.14, .042), barrel("barrel_low", gx, .575, .26, 1.14, .042),
             box("clamp", [gx, .635, .57], [.09, .20, .06], FRAME, round=.25)]
    metal = [cyl("pin_c", [ax+.11, C[1], C[0]], .045, .03, STEEL, axis="x", round=.25),
             cyl("pin_b", [ax+.11, B[1], B[0]], .032, .03, STEEL, axis="x", round=.25),
             cyl("pin_b_in", [ax-.09, B[1], B[0]], .045, .02, STEEL, axis="x", round=.25),
             grp("shoulder_nuts", [cyl("nut", [0, 0, 0], .011, .02, STEEL, axis="x", round=.2)], at=[ax+.107, C[1], C[0]], repeat=rad(6, .072, "x")),
             nuts("seat_nuts", [[-.11, .335, .09], [-.11, .335, -.09]], "y")]
    return finish("Arm-mounted gun. A cranked cast arm rises from the turntable and holds a twin-barrelled gun pod out to one side on a heavy "
                  "shoulder drum.", [mount, drum, gun, back], frame, metal)


def turret_multibarrel():
    ty = .53
    cheek, pins = yoke(.235, ty)
    mount = grp("yoke_casting", turntable()+[cheek])
    gun = housing("receiver", .35, .36, .70, -.32, .24, .09, .13, .12, .11, .13, cross=(-.20, -.10), side=True,
                  extra=[box("hatch_grip", [0, .70, .05], [.13, .05, .03], DARK, mode="sub", round=.2, blend=.005)])
    nose = grp("gear_case", [cyl("case", [0, ty, .255], .15, .07, HULL_L, axis="z", round=.08),
                             cyl("step", [0, ty, .30], .13, .04, HULL_L, axis="z", round=.1, blend=.006)])
    feed = grp("ammo_drum", [cyl("drum", [0, .54, -.40], .15, .30, HULL_D, axis="x", round=.1),
                             cyl("rim", [.135, .54, -.40], .162, .03, HULL_D, axis="x", round=.15, mirror="x", blend=.008),
                             cyl("face", [.16, .54, -.40], .085, .05, HULL_D, axis="x", mode="sub", mirror="x", blend=.006),
                             cyl("hub", [.14, .54, -.40], .045, .035, HULL_L, axis="x", round=.2, mirror="x")])
    ring6 = [(.092*math.cos(math.radians(a)), ty+.092*math.sin(math.radians(a))) for a in range(30, 390, 60)]
    tubes = grp("tubes", [cyl(f"tube{i}", [x, y, .72], .032, .84, HULL_D, axis="z", round=.04) for i, (x, y) in enumerate(ring6)]
                + [cyl(f"bore{i}", [x, y, 1.14], .018, .14, DARK, axis="z", mode="sub") for i, (x, y) in enumerate(ring6)])
    disc = lambda n, z, t: grp(n, [cyl("disc", [0, ty, z], .14, t, HULL, axis="z", round=.12)]
                               + [cyl(f"dish{i}", [.135*math.cos(math.radians(a)), ty+.135*math.sin(math.radians(a)), z], .028, t+.04, HULL, axis="z", mode="sub", blend=.006)
                                  for i, a in enumerate(range(0, 360, 60))])
    metal = [pins, cyl("trunnion", [0, ty, 0], .06, .40, STEEL, axis="x"), cyl("spindle", [0, ty, .76], .038, .92, STEEL, axis="z"),
             cyl("spindle_cap", [0, ty, 1.22], .05, .035, STEEL, axis="z", round=.3)]
    return finish("Rotary gun turret. Cast yoke, faceted receiver on two trunnions, ammunition drum behind, six barrels round a spindle held by "
                  "two scalloped clamp discs.", [mount, gun, nose, feed], [tubes, disc("clamp_mid", .64, .06), disc("clamp_front", 1.04, .05)], metal)


if __name__ == "__main__":
    types = [turret_single, turret_twin, turret_dual_dome, turret_arm_gun, turret_multibarrel]
    for f in types:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = ROOT / "scifi_kitbash/parts/weapons" / f.__name__ / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = f()
        (d / f"c{num:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__, f"c{num:02}")
