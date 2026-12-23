"""Batch 10: housing_faceted, cockpit_interceptor, nose_section_drone, cab_truck, cockpit_bubble (scifi_kitbash/parts/hull).
Bodies are sk_01's plane-cut convex solids; windows, plates and frames are convex polygons given by 3D points lying on a facet."""
import json, math, sys
from sk_01 import *

def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def px(pl, y, z): p, n, _ = pl; return (dot(n, p)-n[1]*y-n[2]*z)/n[0]      # x of a plane at (y, z)
def py(pl, x, z): p, n, _ = pl; return (dot(n, p)-n[0]*x-n[2]*z)/n[1]
def onx(pl, yz): return [(px(pl, y, z), y, z) for y, z in yz]             # points on a side facet
def ony(pl, xz): return [(x, py(pl, x, z), z) for x, z in xz]             # points on a top / bottom facet

def facet(pts, out=(0, 0, 1.2)):
    """Centre, outward unit normal, rotate and 2D outline (counter-clockwise, local x horizontal) of a planar convex polygon."""
    c = [sum(p[i] for p in pts)/len(pts) for i in range(3)]
    n = unit(cross([pts[1][i]-pts[0][i] for i in range(3)], [pts[2][i]-pts[0][i] for i in range(3)]))
    if dot(n, [c[i]-out[i] for i in range(3)]) < 0: n = [-v for v in n]
    u = unit(cross([0, 1, 0], n)) if abs(n[1]) < .999 else [1, 0, 0]
    v = cross(n, u)
    q = [(dot([p[i]-c[i] for i in range(3)], u), dot([p[i]-c[i] for i in range(3)], v)) for p in pts]
    q.sort(key=lambda a: math.atan2(a[1], a[0]))
    for p in pts: assert abs(dot(n, [p[i]-c[i] for i in range(3)])) < .006, ("not planar", pts)
    rot = [round(-math.degrees(math.asin(max(-1, min(1, n[1])))), 3), round(math.degrees(math.atan2(n[0], n[2])), 3) if abs(n[1]) < .999 else 0, 0]
    return c, n, rot, q

def grow(q, d):
    """Convex counter-clockwise polygon with every edge moved out by d."""
    lines = []
    for i in range(len(q)):
        a, b = q[i], q[(i+1) % len(q)]; l = math.hypot(b[0]-a[0], b[1]-a[1]); nx, ny = (b[1]-a[1])/l, -(b[0]-a[0])/l
        lines.append((nx, ny, nx*a[0]+ny*a[1]+d))
    out = []
    for i in range(len(q)):
        (a, b, c), (e, f, g) = lines[i-1], lines[i]; det = a*f-b*e
        out.append(((c*f-b*g)/det, (a*g-c*e)/det))
    return out

def prism(n, q, t, c, **k):
    """Prism of thickness t (local z, centred) with outline q: a box cut once per slanted or short edge."""
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    kids = [box("core", [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, 0], [max(xs)-min(xs), max(ys)-min(ys), t], c)]
    for i in range(len(q)):
        a, b = q[i], q[(i+1) % len(q)]; l = math.hypot(b[0]-a[0], b[1]-a[1]); nx, ny = (b[1]-a[1])/l, -(b[0]-a[0])/l
        if max(abs(nx), abs(ny)) > .999: continue
        kids.append(box(f"e{i}", [(a[0]+b[0])/2+nx*2, (a[1]+b[1])/2+ny*2, 0], [4, 4, t+.2], c, mode="sub", rotate=[0, 0, round(math.degrees(math.atan2(ny, nx)), 3)]))
    return grp(n, kids, **k)

def wrap(n, g, mirror, **k):
    if mirror: return grp(n, [g], mirror="x", **k)
    g.update(k); return g

def plate(n, pts, c, up=.012, mirror=False, margin=0, sink=.02, **k):
    """Plate lying on a facet, standing `up` proud of it."""
    p, nv, rot, q = facet(pts)
    return wrap(n, prism(n+"_p", grow(q, margin), up+sink, c, at=[p[i]+nv[i]*(up-sink)/2 for i in range(3)], rotate=rot), mirror, **k)
def hole(n, pts, c=FRAME, depth=.36, mirror=False):
    p, nv, rot, q = facet(pts)
    return wrap(n, prism(n+"_p", q, depth, c, at=p, rotate=rot), mirror, mode="sub")
def rim(n, pts, c=FRAME, w=.04, up=.022, mirror=False):
    """Window frame: a raised ring round the opening."""
    p, nv, rot, q = facet(pts)
    ring = [prism("outer", grow(q, w), up+.03, c), prism("inner", q, up+.2, c, mode="sub")]
    return wrap(n, grp(n+"_r", ring, at=[p[i]+nv[i]*(up-.03)/2 for i in range(3)], rotate=rot), mirror)

def shell(lo, hi, planes, c, wall, back=.16):
    return [conv("Body", lo, hi, planes, c), conv("inside", lo, hi, planes, DARK, d=wall, clip=([-9, -9, back], [9, 9, 9]), mode="sub")]

def seat(x, floor, z, c=HULL_L):
    return [span("base", x-.19, x+.19, floor, floor+.2, z, z+.48, c, round=.12),
            box("back", [x, floor+.55, z-.02], [.38, .72, .11], c, rotate=[-12, 0, 0], round=.2),
            box("headrest", [x, floor+.96, z-.1], [.24, .16, .13], c, rotate=[-12, 0, 0], round=.3),
            box("back_pad", [x, floor+.53, z+.055], [.26, .52, .06], BRONZE, rotate=[-12, 0, 0], round=.4),
            span("pad", x-.14, x+.14, floor+.17, floor+.24, z+.08, z+.46, BRONZE, round=.4)]

def write(ident, about, layers):
    d = ROOT / "scifi_kitbash/parts/hull" / ident / "candidates"
    nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else max(nums, default=0)+1
    (d / f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(ident, f"c{n:02d}")


def housing_faceted():
    lo, hi = [-.3, 0, -.65], [.3, .9, .65]
    front_t, rear_t = top(.3, .9, .65, .58), top(-.65, .58, -.3, .9)
    front_b, side = bot(.45, 0, .65, .2), lean(.3, .78, .2, .9)
    body = [X(.3), front_t, rear_t, front_b, bot(-.65, .2, -.45, 0), side, top(0, .9, 1, .9), bot(0, 0, 1, 0), rear(-.65), front(.65)]
    xr = lambda y0, y1, z0, z1: [(.3, y0, z0), (.3, y0, z1), (.3, y1, z1), (.3, y1, z0)]
    Hull = [conv("Body", lo, hi, body, HULL),
            plate("Roof_skin", ony(top(0, .9, 1, .9), [(-.197, -.295), (.197, -.295), (.197, .295), (-.197, .295)]), HULL_L, .006),
            plate("Front_skin", ony(front_t, [(-.197, .31), (.197, .31), (.197, .645), (-.197, .645)]), HULL_L, .006),
            plate("Rear_skin", ony(rear_t, [(-.197, -.31), (.197, -.31), (.197, -.645), (-.197, -.645)]), HULL_L, .006),
            plate("Lid", ony(top(0, .9, 1, .9), [(-.16, -.26), (.16, -.26), (.16, .26), (-.16, .26)]), HULL_L, .028),
            plate("Lid_front", ony(front_t, [(-.19, .35), (.19, .35), (.19, .57), (.13, .61), (-.13, .61), (-.19, .57)]), HULL_L, .02),
            plate("Lid_rear", ony(rear_t, [(-.19, -.35), (.19, -.35), (.19, -.57), (-.19, -.57)]), HULL_L, .02),
            plate("Nose_door", [(-.21, .26, .65), (.21, .26, .65), (.21, .52, .65), (-.21, .52, .65)], HULL_L, .018),
            seam("waist", [0, .2, 0], [2, .5, 2], .01),
            seam("belt", [0, .45, 0], [2, 2, .6], .008),
            grp("side_vent", [box("slot", [-.3, .5, 0], [.1, .26, .46], DARK, mode="sub")])]
    Frame = [grp("Cover", [clip_plate("cover", .7, .44, .1, .06, HULL_L, bevel=.025),
                           box("vent_cut", [0, 0, .1], [.44, .25, .1], DARK, mode="sub"),
                           louvres("vent", .45, .25, 4, d=.05, c=HULL, at=[0, 0, .07])], at=[.29, .46, -.03], rotate=[0, 90, 0]),
             grp("skid", [span("rail", .2, .33, -.03, .08, -.44, .44, FRAME, round=.15), span("foot", .18, .33, -.05, .03, .26, .4, FRAME, round=.1),
                          span("foot_r", .18, .33, -.05, .03, -.4, -.26, FRAME, round=.1)], mirror="x"),
             grp("vent_blades", [louvres("blades", .42, .24, 4, c=FRAME)], at=[-.28, .5, 0], rotate=[0, -90, 0]),
             grp("strap", [span("s", .12, .17, .12, .56, .645, .68, FRAME, round=.2), span("claw", .11, .18, .54, .62, .6, .69, FRAME, round=.2),
                           span("shoe", .11, .18, .08, .15, .6, .69, FRAME, round=.2)], mirror="x"),
             grp("buckle", [box("frame", [.145, .31, .69], [.084, .1, .022], STEEL, round=.2), box("eye", [.145, .31, .7], [.05, .058, .04], DARK, mode="sub"),
                            box("tongue", [.145, .325, .695], [.016, .075, .016], STEEL, round=.3)], mirror="x"),
             span("socket", .29, .315, .1, .18, -.34, -.1, FRAME, round=.1)]
    Metal = [grp("hinge", [grp("knuckles", [cyl("k", [0, 0, 0], .022, .034, STEEL, axis="x", round=.15)], at=[.09, .934, .272], repeat=lin(nx=3, sx=.041)),
                            cyl("pin", [.09, .934, .272], .01, .145, DARK, axis="x"),
                            span("leaf", .03, .15, .918, .932, .272, .325, STEEL), span("leaf_lid", .07, .11, .918, .936, .23, .272, STEEL)], mirror="xz"),
             cyl("grab", [0, .42, .695], .018, .2, STEEL, axis="x", round=.3),
             grp("grab_posts", [span("p", .08, .11, .4, .44, .65, .7, STEEL, round=.2)], mirror="x"),
             grp("cover_bolts", [cyl("h", [.39, .46, -.03], .02, .03, STEEL, axis="x", round=.3, repeat=lin(ny=2, nz=2, sy=.34, sz=.58))]),
             grp("side_bolts", [cyl("h", [.3, .15, 0], .018, .025, STEEL, axis="x", round=.3, repeat=lin(nz=4, sz=.22))], mirror="x")]
    Accent = [span("tag", .383, .397, .27, .31, .06, .18, ACCENT)]
    Light = [span("indicator", -.05, .05, .31, .35, .66, .675, LIGHT)]
    write("housing_faceted", "Faceted equipment housing, 1.3 m long, stands on its two skids (base y=0, centred). One body with chamfered ends seen from the side, hinged lids on the "
          "roof and both slopes, a latched nose door with a grab bar, a bolted side cover with a louvred vent on +x, buckled front straps, pinned hinges, a louvred vent on -x and a waist joint.",
          [L("Hull", Hull, .6, .4), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Accent", Accent), L("Light", Light, .4)])


def cockpit_interceptor():
    lo, hi = [-.8, -.7, 0], [.8, .7, 3.25]
    roof, deck, screen = top(0, .7, .9, .7), top(.9, .7, 1.7, .56), top(1.7, .56, 3.05, -.12)
    side, nose_side = X(.8), plan(.8, 1.15, .3, 3.25)
    shoulder, chine = lean(.8, .12, .46, .7), ((.8, -.34, 0), (1, -1, 0), True)
    body = [side, roof, deck, screen, top(3.05, -.12, 3.25, -.24), bot(0, -.7, 1.9, -.7), bot(1.9, -.7, 3.25, -.5), nose_side, shoulder, chine, rear(0), front(3.25)]
    w_screen = ony(screen, [(.035, 1.8), (.38, 1.8), (.24, 2.8), (.035, 2.8)])
    w_deck = ony(deck, [(-.27, 1.02), (.27, 1.02), (.27, 1.6), (-.27, 1.6)])
    w_side = onx(nose_side, [(.02, 1.32), (0, 2.38), (.37, 1.86), (.39, 1.4)])
    Hull = shell(lo, hi, body, WHITE, .065) + [
            hole("screen", w_screen, mirror=True), hole("deck", w_deck), hole("side", w_side, mirror=True),
            mating(),
            grp("rear_door", [box("o", [0, -.02, .12], [.8, .86, .3], DARK, mode="sub", round=.06)]),
            plate("Rear_plate", onx(side, [(-.3, .14), (.08, .14), (.08, .82), (-.14, 1.0), (-.3, 1.0)]), HULL_L, .025, mirror=True),
            conv("Spine", [-.24, .68, 0], [.24, .89, 1.0], [lean(.24, .76, .15, .89), top(0, .81, .2, .89), rear(0), front(1.0)], WHITE),
            span("intake_mouth", -.15, .15, .73, .835, .84, 1.2, DARK, mode="sub"),
            plate("cap_top", ony(screen, [(-.36, 2.86), (.36, 2.86), (.31, 3.045), (-.31, 3.045)]), BLUE, .012),
            plate("cap_tip", ony(top(3.05, -.12, 3.25, -.24), [(-.31, 3.052), (.31, 3.052), (.27, 3.245), (-.27, 3.245)]), BLUE, .012),
            plate("cap_side", onx(nose_side, [(-.46, 2.86), (-.46, 3.22), (-.25, 3.22), (-.08, 2.86)]), BLUE, .012, mirror=True),
            grp("aft_step", [span("a", .4, 1.2, -.5, .02, .34, .86, DARK), span("b", .4, 1.2, -.5, -.22, .86, 1.24, DARK)], mode="seam", blend=.011, mirror="x"),
            seam("low_line", [0, -.6, 1.75], [3, .7, 1.6], .009)]
    Frame = [rim("screen_f", w_screen, mirror=True), rim("deck_f", w_deck), rim("side_f", w_side, mirror=True),
             grp("cheek", [grp("yawed", [box("pod", [0, 0, 0], [.17, .25, .8], FRAME, round=.06),
                                         box("rear_slope", [.085, 0, -.4], [.14, .4, .3], FRAME, mode="sub", rotate=[0, 45, 0]),
                                         box("mouth", [.012, 0, .4], [.11, .18, .2], DARK, mode="sub")], at=[.668, -.21, 1.72], rotate=[0, -13.4, 0])], mirror="x"),
             span("floor", -.55, .55, -.52, -.45, .2, 2.5, FRAME), *seat(0, -.46, 1.15),
             grp("dash", [span("block", -.36, .36, -.46, -.08, 2.3, 2.55, FRAME, round=.06), box("top", [0, -.06, 2.34], [.62, .05, .26], FRAME, rotate=[-24, 0, 0], round=.1)]),
             grp("console", [span("c", .3, .48, -.46, -.18, 1.0, 2.0, FRAME, round=.08)], mirror="x"),
             grp("pods", [span("p", .76, .86, .02, .2, .2, .44, FRAME, round=.1), span("p2", .76, .86, .02, .2, .54, .78, FRAME, round=.1)], mirror="x")]
    Rubber = [cyl("stick", [0, -.2, 1.95], .028, .4, RUBBER), cyl("grip", [0, .02, 1.95], .042, .11, RUBBER, round=.5)]
    Metal = [cyl("pod_lens", [.855, .11, .32], .055, .03, STEEL, axis="x", round=.2, mirror="x"),
             grp("tip_bolts", [cyl("h", [.19, -.36, 3.25], .022, .03, STEEL, axis="z", round=.3)], mirror="x"),
             cyl("sensor_ring", [0, -.38, 3.26], .08, .05, STEEL, axis="z", round=.2),
             cyl("sensor", [0, -.38, 3.285], .048, .03, DARK, axis="z", round=.4)]
    Accent = [plate("mark", onx(side, [(-.24, .24), (-.17, .24), (-.17, .62), (-.24, .62)]), ACCENT, .033, mirror=True)]
    Light = [grp("screens", [box("s", [.15, -.028, 2.33], [.2, .012, .13], LIGHT, rotate=[-24, 0, 0])], mirror="x")]
    write("cockpit_interceptor", "Interceptor cockpit: 3.25 m steep faceted nose on the standard 1.6 x 1.4 octagon (z=0), its rear face open as a crew hatch. Split two-pane windscreen, "
          "side windows and a deck window in raised frames (glass left out) over a single seat, stick, side consoles and dash; a dorsal spine with a forward intake, two cheek intakes, a blue nose cap, stepped seams and rear armour plates.",
          [L("Hull", Hull, .5, .3), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Rubber", Rubber, .9), L("Accent", Accent), L("Light", Light, .4)])


def nose_section_drone():
    lo, hi = [-.8, -.7, 0], [.8, .7, 3.5]
    roof, slope_ = top(0, .7, 1.25, .7), top(1.25, .7, 3.5, .06)
    side, nose_side = X(.8), plan(.8, 1.35, .36, 3.5)
    shoulder, chine = lean(.8, .28, .5, .7), ((.8, -.36, 0), (1, -1, 0), True)
    body = [side, roof, slope_, bot(0, -.7, 2.2, -.7), bot(2.2, -.7, 3.5, -.46), nose_side, shoulder, chine, rear(0), front(3.5)]
    w_side = onx(nose_side, [(-.07, 1.62), (-.07, 2.34), (.15, 2.34), (.15, 1.62)])
    w_aft = onx(side, [(-.02, .42), (-.02, .86), (.22, .86), (.22, .42)])
    w_top = ony(slope_, [(-.3, 1.4), (.3, 1.4), (.27, 2.1), (-.27, 2.1)])
    Hull = shell(lo, hi, body, WHITE, .07) + [
            plate("sensor_array", w_side, DARK, .014, mirror=True),
            hole("aft_w", w_aft, mirror=True), hole("top_w", w_top),
            mating(),
            plate("Nose_plate", ony(slope_, [(-.2, 2.2), (.2, 2.2), (.15, 3.3), (-.15, 3.3)]), HULL_L, .02),
            plate("Cheek", onx(nose_side, [(-.3, 2.55), (-.3, 3.2), (.02, 3.2), (.06, 2.85), (.06, 2.55)]), HULL_L, .02, mirror=True),
            seam("aft_line", [0, 0, .7], [3, 2, .8], .008),
            seam("mid_line", [0, 0, 2.52], [3, 2, .6], .008),
            seam("low_line", [0, -.72, 1.7], [3, .8, 1.8], .009),
            grp("keel", [span("s", -.25, .25, -.8, -.64, .5, 1.7, DARK)], mode="sub")]
    Frame = [rim("aft_f", w_aft, mirror=True), rim("top_f", w_top),
             plate("Hatch_seat", ony(roof, [(-.34, .22), (.34, .22), (.34, 1.02), (.24, 1.12), (-.24, 1.12), (-.34, 1.02)]), FRAME, .035),
             span("hatch", -.26, .26, .7, .775, .3, .98, HULL_L, round=.12),
             span("hatch_grip", -.1, .1, .76, .8, .84, .9, FRAME, round=.3),
             grp("Head", [clip_plate("block", .56, .46, .2, .09, FRAME, bevel=.03)], at=[0, -.21, 3.44]),
             grp("head_recess", [clip_plate("f", .38, .3, .02, .06, DARK)], at=[0, -.21, 3.625]),
             span("floor", -.55, .55, -.52, -.45, .3, 2.6, FRAME),
             span("cage", -.25, .25, -.46, .27, 1.44, 1.94, FRAME),
             grp("cards", [span("card", -.23, .23, .2, .455, -.022, .022, STEEL, repeat=lin(nz=5, sz=.12))], at=[0, 0, 1.7]),
             grp("turret_neck", [cyl("neck", [0, -.6, 2.78], .1, .1, FRAME, round=.2)]),
             ball("turret", [0, -.69, 2.78], .3, HULL_D),
             grp("blade", [prism("fin", [(-.13, -.02), (.11, -.02), (.19, .27), (.08, .27)], .028, FRAME)], at=[.42, .7, .36], rotate=[0, 90, 0], mirror="x"),
             grp("racks", [span("rack", .2, .52, -.46, .02, .5, 1.3, FRAME, round=.05), span("core", .1, .4, -.46, -.14, 1.6, 2.4, HULL_D, round=.08),
                           span("fin", .2, .52, .02, .08, .58, .66, HULL_D, repeat=lin(nz=4, sz=.18))], mirror="x"),
             cyl("optic_drum", [0, -.12, 2.0], .15, .46, HULL_D, axis="z", round=.1),
             span("optic_mount", -.08, .08, -.46, -.2, 1.85, 2.15, FRAME, round=.05),
             span("keel_pod", -.2, .2, -.72, -.62, .62, 1.58, FRAME, round=.3)]
    Metal = rear_fit() + [grp("hinges", [cyl("h", [.16, .775, .29], .03, .11, STEEL, axis="x", round=.2)], mirror="x"),
             cyl("lens_ring", [0, -.21, 3.65], .12, .05, STEEL, axis="z", round=.2),
             cyl("lens", [0, -.21, 3.675], .078, .03, DARK, axis="z", round=.4),
             grp("head_bolts", [cyl("h", [.215, -.21, 3.645], .02, .025, STEEL, axis="z", round=.3, repeat=lin(ny=2, sy=.26))], mirror="x"),
             cyl("optic_lens", [0, -.12, 2.235], .09, .03, STEEL, axis="z", round=.2),
             cyl("turret_lens_ring", [0, -.71, 2.915], .068, .05, STEEL, axis="z", round=.2),
             cyl("turret_lens", [0, -.71, 2.938], .045, .02, DARK, axis="z", round=.4)]
    Accent = [plate("warn_side", onx(side, [(-.34, 1.12), (-.34, 1.28), (.27, 1.28), (.27, 1.12)]), ACCENT, .008, mirror=True),
              plate("warn_roof", ony(roof, [(-.49, 1.14), (.49, 1.14), (.49, 1.24), (-.49, 1.24)]), ACCENT, .008)]
    Light = [grp("rack_lamps", [span("l", .19, .21, -.12, -.07, .7, .78, LIGHT, repeat=lin(nz=3, sz=.2))], mirror="x"),
             grp("bay_lamps", [span("l", .24, .27, .24, .42, 1.55, 1.6, LIGHT, repeat=lin(nz=2, sz=.3))], mirror="x")]
    write("nose_section_drone", "Unmanned drone nose section, 3.6 m: a long blunt faceted nose on the standard 1.6 x 1.4 octagon (z=0) ending in a square optic head. Flush sensor arrays "
          "on the sides, an open avionics bay with a card cage on top, rear inspection ports, hinged roof hatch, two antenna blades, chin turret ball, warning band, keel pod.",
          [L("Hull", Hull, .5, .3), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Accent", Accent), L("Light", Light, .4)])


CAB_BLUE = "#6480a8"    # manager: one step lighter than BLUE on this part

def cab_truck():
    lo, hi = [-.92, -.72, 0], [.92, .86, 2.45]
    roof, screen, nose = top(0, .86, 1.55, .86), top(1.55, .86, 2.2, .06), top(2.2, .06, 2.45, -.3)
    side, corner = X(.92), plan(.92, 1.75, .66, 2.45)
    shoulder = lean(.92, .4, .7, .86)
    body = [side, roof, screen, nose, shoulder, corner, ((.92, -.44, 0), (1, -1, 0), True), bot(0, -.72, 2.2, -.72), bot(2.2, -.72, 2.45, -.6), rear(0), front(2.45)]
    collar = octa() + [rear(0), front(.14)]
    w_screen = ony(screen, [(-.56, 1.66), (.56, 1.66), (.56, 2.12), (-.56, 2.12)])
    w_door = onx(side, [(.02, 1.02), (.02, 1.68), (.36, 1.46), (.36, 1.02)])
    w_aft = onx(side, [(.08, .4), (.08, .78), (.34, .78), (.34, .4)])
    w_corner = onx(corner, [(-.02, 1.92), (-.04, 2.22), (.3, 1.9)])
    Hull = shell(lo, hi, body, CAB_BLUE, .08) + [
            hole("screen", w_screen), hole("door_w", w_door, mirror=True), hole("aft_w", w_aft, mirror=True), hole("corner_w", w_corner, mirror=True),
            mating(),
            grp("door_line", [span("leaf", .8, 1.2, -.5, .46, .96, 1.74, DARK, round=.08)], mode="seam", blend=.006, mirror="x"),
            seam("rear_line", [0, 0, .1], [3, 2.5, .4], .01),
            plate("waist", onx(side, [(-.17, .14), (-.17, 1.73), (-.07, 1.73), (-.07, .14)]), WHITE, .008, mirror=True),
            grp("grille", [span("g", -.3, .3, -.42, -.22, 2.36, 2.6, DARK, round=.03)], mode="sub")]
    Frame = [conv("Collar", [-.8, -.7, -.0], [.8, .7, .14], collar, FRAME), mating("collar_socket"),
             rim("screen_f", w_screen, HULL_L, .055, .03), rim("door_f", w_door, FRAME, .045, mirror=True), rim("aft_f", w_aft, FRAME, .045, mirror=True),
             rim("corner_f", w_corner, FRAME, .035, mirror=True),
             plate("mullion_bar", ony(screen, [(-.025, 1.64), (.025, 1.64), (.025, 2.14), (-.025, 2.14)]), HULL_L, .02),
             grp("grille_bars", [span("b", -.31, .31, -.385, -.36, 2.38, 2.44, FRAME, repeat=lin(ny=3, sy=.065))], at=[0, .055, 0]),
             grp("bull_bar", [cyl("low", [0, -.62, 2.7], .038, 1.3, FRAME, axis="x", round=.3), cyl("high", [0, -.33, 2.7], .032, .72, FRAME, axis="x", round=.3),
                              cyl("upright", [.3, -.475, 2.7], .03, .33, FRAME, mirror="x"), cyl("strut", [.3, -.56, 2.55], .032, .3, STEEL, axis="z", mirror="x")]),
             grp("wing_mirror", [span("arm", .86, 1.07, .06, .09, 1.82, 1.85, FRAME), span("head", 1.02, 1.11, .03, .27, 1.8, 1.87, FRAME, round=.25)], mirror="x"),
             plate("vent_frame", onx(shoulder, [(.46, .2), (.46, .86), (.76, .86), (.76, .2)]), FRAME, .022, mirror=True),
             *[plate(f"slat{i}", onx(shoulder, [(y, .25), (y, .81), (y+.045, .81), (y+.045, .25)]), STEEL, .036, mirror=True) for i, y in enumerate((.53, .65))],
             grp("Roof_kit", [span("plinth", -.34, .34, .84, .93, .3, 1.2, FRAME, round=.06), span("lid", -.25, .25, .92, .97, .66, 1.12, HULL_L, round=.15),
                              span("box", -.25, .25, .92, 1.01, .36, .58, HULL_D, round=.12)]),
             grp("roof_rail", [span("r", .44, .5, .91, .95, .2, 1.4, FRAME, round=.3), span("post", .43, .51, .85, .93, .24, .32, FRAME),
                               span("post2", .43, .51, .85, .93, 1.28, 1.36, FRAME)], mirror="x"),
             grp("step", [span("s", .84, 1.0, -.68, -.6, 1.04, 1.66, FRAME, round=.2)], mirror="x"),
             grp("aft_box", [span("b", .9, .97, -.48, -.21, .22, .74, HULL_D, round=.08)], mirror="x"),
             span("floor", -.82, .82, -.64, -.56, .2, 2.2, FRAME),
             grp("seats", seat(.4, -.57, .95), mirror="x"),
             span("dash", -.78, .78, -.58, -.02, 2.04, 2.26, FRAME, round=.05)]
    Rubber = [grp("yoke", [cyl("column", [.4, -.06, 1.88], .024, .36, RUBBER, axis="z"), cyl("wheel", [.4, -.06, 1.7], .03, .26, RUBBER, axis="x", round=.4)], mirror="x")]
    Metal = rear_fit() + [grp("lamp", [cyl("barrel", [.6, -.47, 2.45], .13, .24, FRAME, axis="z", round=.1), cyl("ring", [.6, -.47, 2.575], .11, .05, STEEL, axis="z", round=.2),
                                       cyl("bore", [.6, -.47, 2.62], .075, .08, DARK, axis="z", mode="sub")], mirror="x"),
             grp("handle", [span("h", .91, .955, -.1, -.05, 1.08, 1.24, STEEL, round=.3)], mirror="x"),
             grp("hinges", [cyl("h", [.925, -.26, 1.73], .025, .12, STEEL, round=.2, repeat=lin(ny=2, sy=.38))], mirror="x")]
    Accent = [grp("mark", [span("m", .965, .982, -.375, -.315, .34, .62, ACCENT)], mirror="x")]
    Light = [cyl("lamp_glass", [.6, -.47, 2.585], .07, .02, LIGHT, axis="z", mirror="x"),
             grp("screens", [span("s", .24, .56, -.02, -.005, 2.07, 2.2, LIGHT)], mirror="x")]
    write("cab_truck", "Blocky utility cab, 2.6 m, on the standard 1.6 x 1.4 octagon collar (z=0), flanks at 1.84. Wrap-round open windows (split windscreen, corner, door and rear quarter) "
          "over two seats, yokes and dash; side doors with hinges, handle and step; two barrel headlamps, grille and bull bar, wing mirrors, pale waist stripe, rear shoulder vents; roof locker, hatch and rails.",
          [L("Hull", Hull, .55, .35), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Rubber", Rubber, .9), L("Accent", Accent), L("Light", Light, .4)])


def cockpit_bubble():
    lo, hi = [-.8, -.7, 0], [.8, .82, 3.0]
    side, nose_side = X(.8), plan(.8, 1.3, .46, 3.0)
    shoulder, chine = lean(.8, .2, .48, .82), ((.8, -.34, 0), (1, -1, 0), True)
    keel = [bot(0, -.7, 2.1, -.7), bot(2.1, -.7, 3.0, -.5)]
    tub = [side, nose_side, chine, *keel, top(2.4, .12, 3.0, -.2), rear(0), front(3.0)]
    aft = [side, shoulder, chine, keel[0], top(0, .82, 1, .82), top(.38, .82, .58, .74), rear(0), front(.56)]
    C, R = (0, .05, 1.5), (.76, .77, 1.4)
    def egg(n, d, c, **k): return ball(n, C, [2*(r-d) for r in R], c, **k)
    a = math.radians(40)
    ribs = [span("sill", -1, 1, -.1, .14, 0, 3.0, WHITE), *[span(f"ring{i}", -1, 1, -.2, 1, z-.035, z+.035, WHITE) for i, z in enumerate((.6, 1.3, 2.05, 2.55))],
            box("rib", [math.sin(a), C[1]+math.cos(a), C[2]], [.065, 2, 3.2], WHITE, rotate=[0, 0, -40], mirror="x")]
    Hull = [conv("Lower", lo, [.8, .12, 3.0], tub, WHITE),
            conv("inside", lo, [.8, .12, 3.0], tub, DARK, d=.06, clip=([-9, -9, .5], [9, 9, 9]), mode="sub"),
            egg("opening", .055, DARK, mode="sub"),
            conv("Housing", lo, [.8, .82, .56], aft, WHITE),
            grp("Dome", [egg("shell", 0, WHITE), egg("hollow", .055, FRAME, mode="sub"),
                         span("above", -1, 1, -.05, 1, 0, 3.1, WHITE, mode="intersect"), grp("cage", ribs, mode="intersect")]),
            mating(),
            plate("Rear_plate", onx(side, [(-.3, .1), (.06, .1), (.06, .4), (-.3, .46)]), HULL_L, .025, mirror=True),
            plate("Flank", onx(side, [(-.3, .62), (-.3, 1.22), (.0, 1.22), (.0, .62)]), HULL_L, .012, mirror=True),
            plate("Low_plate", onx(nose_side, [(-.32, 1.55), (-.32, 2.3), (-.25, 2.3), (-.25, 1.55)]), HULL_D, .012, mirror=True),
            seam("rear_line", [0, 0, .25], [3, 2.5, .5], .008),
            seam("belly_line", [0, -.7, 1.55], [3, .66, 1.9], .009),
            seam("nose_line", [0, -.5, 2.95], [3, .56, .5], .008)]
    Frame = [grp("sill_band", [egg("o", -.02, FRAME), egg("i", .03, FRAME, mode="sub"), span("band", -1, 1, .09, .15, 0, 3.0, FRAME, mode="intersect")]),
             span("floor", -.55, .55, -.5, -.43, .2, 2.5, FRAME), *seat(0, -.44, 1.0),
             grp("dash", [span("block", -.34, .34, -.46, -.14, 2.25, 2.5, FRAME, round=.06), box("top", [0, -.12, 2.3], [.6, .05, .26], FRAME, rotate=[-24, 0, 0], round=.1)]),
             grp("console", [span("c", .3, .5, -.46, -.18, .85, 1.9, FRAME, round=.08)], mirror="x"),
             span("bulkhead", -.52, .52, -.44, .42, .52, .62, FRAME, round=.05),
             grp("nose_clamp", [span("bar", -.3, .3, -.5, -.3, 2.97, 3.06, FRAME, round=.1), span("jaw", .12, .22, -.55, -.26, 2.96, 3.09, HULL_D, round=.1),
                                span("jaw2", -.22, -.12, -.55, -.26, 2.96, 3.09, HULL_D, round=.1)])]
    Rubber = [cyl("stick", [0, -.2, 1.85], .028, .46, RUBBER), cyl("grip", [0, .05, 1.85], .042, .11, RUBBER, round=.5)]
    Metal = rear_fit() + [grp("latches", [span("l", .79, .82, -.29, -.22, .9, 1.04, STEEL, round=.3)], mirror="x"),
             grp("clamp_bolts", [cyl("h", [.26, -.4, 3.065], .022, .025, STEEL, axis="z", round=.3)], mirror="x")]
    Accent = [plate("mark", onx(side, [(-.24, .22), (-.17, .22), (-.17, .34), (-.24, .34)]), ACCENT, .033, mirror=True)]
    Light = [grp("screens", [box("s", [.14, -.088, 2.29], [.19, .012, .13], LIGHT, rotate=[-24, 0, 0])], mirror="x")]
    write("cockpit_bubble", "Glazed cockpit, 3.1 m, on the standard 1.6 x 1.4 octagon (z=0): a round bubble canopy (a domed cage of rings and ribs, panes left open) on a white faceted tub and rear housing. Seat, stick, consoles, dash and bulkhead inside; a clamp bumper on the nose.",
          [L("Hull", Hull, .5, .3), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Rubber", Rubber, .9), L("Accent", Accent), L("Light", Light, .4)])


if __name__ == "__main__":
    for f in (housing_faceted, cockpit_interceptor, nose_section_drone, cab_truck, cockpit_bubble):
        if len(sys.argv) < 2 or sys.argv[1] in ("all", f.__name__):
            f()
