"""HE16 (showpieces): akuaba doll, high cross, beast corbel, horned helmet, carnyx, harp.
Usage: python tools/designs/he16.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
`knot` draws Celtic knots on a lattice with breaks; he03.weave lays them over and under. `fine` builds small work enlarged inside a shrunk group:
a spline is never thinner than 1 cm, but a group's size shrinks it."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import Field, view, round_y, drape, spl, frame, R, rot, curve
from he02 import rod, lens, spiral
from he03 import weave, resample
from he08 import tags


# ---------------------------------------------------------------- helpers
def up(x, f):
    """The same shapes at f times the size (group sizes and fractions stay)."""
    if isinstance(x, list): return [up(q, f) for q in x]
    y = dict(x); m = lambda v: [round(q*f, 5) for q in v]
    for k in ("at", "from", "to"):
        if k in y: y[k] = m(y[k])
    if isinstance(y.get("size"), list): y["size"] = m(y["size"])
    for k in ("radius", "blend"):
        if k in y: y[k] = round(y[k]*f, 5)
    for k in ("points", "profile"):
        if k in y: y[k] = [m(p) for p in y[k]]
    if "repeat" in y:
        r = dict(y["repeat"])
        if "steps" in r: r["steps"] = m(r["steps"])
        if "radius" in r: r["radius"] = round(r["radius"]*f, 5)
        y["repeat"] = r
    if "children" in y: y["children"] = up(y["children"], f)
    return y
def fine(n, shapes, f=4): return grp(n, up(shapes, f), size=1/f)
def knot(p, q, walls=(), edge=.36):
    """Closed strands on a lattice 2p x 2q, centred on 0: points (u, v) in lattice units. walls {(i, j): "v" | "h"} turn the strands at a crossing (i+j odd)."""
    walls = dict(walls); done = set(); out = []
    for i in range(2*p):
        for j in range(2*q):
            for d0 in ((1, 1), (1, -1)):
                a = (i, j+(d0[1] < 0))
                if (a[0]+a[1]) % 2 == 0: continue
                mid = (i+.5, j+.5)
                if mid in done: continue
                m, d, pts = mid, d0, []
                while True:
                    done.add(m); n = (round(m[0]+d[0]/2), round(m[1]+d[1]/2))
                    w = "v" if n[0] in (0, 2*p) else "h" if n[1] in (0, 2*q) else walls.get(n)
                    pts.append(m); e = d
                    if w == "v": e = (-d[0], d[1]); pts.append((n[0]-d[0]*edge, n[1]))
                    elif w == "h": e = (d[0], -d[1]); pts.append((n[0], n[1]-d[1]*edge))
                    m = (n[0]+e[0]/2, n[1]+e[1]/2); d = e
                    if m == mid: break
                k = [(x-(.10 if x < 1 else -.10 if x > 2*p-1 else 0), y-(.10 if y < 1 else -.10 if y > 2*q-1 else 0)) if (x in (.5, 2*p-.5) and y in (.5, 2*q-.5)) else (x, y) for x, y in pts]
                out.append([(x-p, y-q) for x, y in [*k, k[0]]])
    return out
def scroll(r0, turns, hand=1, r1=.12, per=9):
    """S-scroll: two spirals above each other, joined through the middle (0, 0)."""
    a = spiral(0, r0, r0, r0*r1, turns, -90, hand, per); return [*a[::-1], *[(-x, -y) for x, y in a[1:]]]


# ---------------------------------------------------------------- akuaba
def doll_akuaba():
    W, WL, D = "#54321f", "#613c27", "#2c190f"
    yc = .725
    disc = [cyl("disc", [0, yc, 0], .270, .080, W, axis="z", round=.45), ball("face_swell", [0, yc-.02, 0], [.50, .48, .138], W, blend=.02)]
    F = Field(disc); fr = view([0, 0, 0])
    face = [ball("socket", [.098, .668, .082], [.165, .120, .066], W, mode="sub", blend=.022, mirror="x"),
            ball("cheek", [.085, .585, .045], [.13, .11, .055], W, blend=.03, mirror="x"),
            drape(F, "brow", fr, [(.014, .672), (.030, .712), (.068, .738), (.115, .738), (.160, .712), (.188, .672)], [.0125, .0125, .0125, .0120, .0110, .0100], WL, rise=.016, blend=.003),
            spl("nose", [(0, .700, .070, .0125), (0, .650, .082, .0150), (0, .604, .094, .0190)], WL, .006), ball("nose_wing", [.017, .600, .080], [.030, .026, .036], WL, blend=.006, mirror="x"),
            ball("eye", [.100, .655, .058], [.105, .046, .042], WL, mirror="x", blend=.002), box("eye_slit", [.100, .653, .080], [.084, .0085, .030], D, mode="sub", mirror="x", round=.3),
            ball("lips", [0, .537, .058], [.078, .036, .040], WL, blend=.003), box("mouth_line", [0, .538, .080], [.058, .0080, .024], D, mode="sub", round=.3),
            *[box(f"mark{i}", [.186, .622-.019*i, .05], [.034, .0085, .05], D, mode="sub", mirror="x", rotate=[0, 0, 12]) for i in range(3)]]
    ringcut = lambda n, r, w, z: grp(n, [cyl("o", [0, yc, z], r+w, .026, D, axis="z"), cyl("i", [0, yc, z], r, .1, D, axis="z", mode="sub")], mode="sub")
    rim = [grp("rim_line", [cyl("o", [0, yc, .040], .250, .026, D, axis="z"), cyl("i", [0, yc, .040], .240, .1, D, axis="z", mode="sub"), box("upper", [0, yc+.25, .04], [.6, .50, .1], D, mode="intersect")], mode="sub")]
    back = [ringcut("back_ring", .200, .011, -.042), ringcut("back_ring2", .070, .011, -.042),
            grp("back_petals", [grp("petal", [lens("leaf", [0, 0, 0], .056, .022, .026, D, rotate=[0, 0, 90])], repeat=rad(8, .137, "z"))], at=[0, yc, -.043], mode="sub")]
    # neck: a stack of rings; body: one turned post with a wrapped cloth cut from the same wood
    neck = [cyl("neck_core", [0, .42, 0], .046, .16, W), cyl("neck_ring", [0, .423, 0], .061, .026, WL, round=.8, repeat=lin(1, 4, 1, 0, .027, 0))]
    prof = [[.146, 0], [.150, .012], [.148, .030], [.132, .046], [.108, .062], [.092, .085], [.084, .12], [.080, .16], [.078, .20], [.079, .24], [.083, .28], [.088, .315], [.086, .340], [.070, .362], [.045, .378]]
    body = [lathe("torso", [0, 0, 0], prof, W), spl("arm", [(.03, .322, 0, .046), (.12, .324, .004, .043), (.205, .328, .006, .036)], W, .025, mirror="x"),
            box("arm_end", [.30, .33, 0], [.14, .2, .2], W, mode="sub", mirror="x", blend=.012), grp("wrist", [cyl("band", [.190, .327, .005], .0435, .018, WL, axis="x", round=.5)], mirror="x"),
            ball("navel", [0, .262, .080], [.022, .022, .022], WL, blend=.004),
            lathe("wrap", [0, 0, 0], [[.128, .046], [.116, .062], [.101, .088], [.094, .12], [.090, .16], [.089, .200], [.086, .206]], W), cyl("roll", [0, .205, 0], .096, .022, WL, round=.9),
            cyl("hem", [0, .078, 0], .125, .008, D, mode="seam", blend=.0055), 
            cyl("foot_line", [0, .034, 0], .3, .004, D, mode="seam", blend=.006)]
    whole = [grp("Head", disc+face+rim+back), *neck, grp("Body", body), box("ground", [0, -.5, 0], [2, 1, 2], W, mode="sub")]
    about = ("Mass: a big thin round disc for the head, slightly swollen in front, on a turned post for the body. Cut: shallow eye sockets, slits of eyes and mouth, three marks on each cheek, a line inside the rim, a flower of eight petals on the flat back. "
             "Repeats: four neck rings. Added: one fine arched brow and nose ridge, half-closed eyes, small lips low on the disc; short straight arms with a wrist ring; a wrapped cloth carved from the same wood. Mirror x.")
    return about, tags("doll", ["akuaba", "fertility doll", "wooden doll", "wooden figure", "statuette"], "surface", {"Wood": {"material": "wood", "finish": ["carved", "polished"]}}, depicts="woman", setting=["home", "shrine"]), [L("Wood", [grp("Doll", up(whole, 2), size=.2)], .28)]


# ---------------------------------------------------------------- high cross
def cross_high():
    C, CL, G, J = "#8f8d84", "#a5a297", "#66645c", "#5b5c56"
    CY, H = 2.52, .16; sk = .052                              # centre, half depth, sinking of the fields
    y0, y1, w0, w1 = .72, 2.40, .275, .205; hw = lambda y: w0+(w1-w0)*(y-y0)/(y1-y0); ta = math.degrees(math.atan2(w0-w1, y1-y0))
    shaft = grp("Shaft", [box("stock", [0, (y0+CY)/2, 0], [2*w0, CY-y0, 2*H], C, round=.04), box("flank", [hw(1.6)+.5, 1.6, 0], [1, 4, 2], C, rotate=[0, 0, ta], mode="sub", mirror="x")])
    arms = [box("arms", [0, CY, 0], [1.60, .41, 2*H], C, round=.04), box("top_arm", [0, CY+.40, 0], [.41, .82, 2*H], C, round=.04),
            box("arm_end_block", [.735, CY, 0], [.15, .47, 2*H+.02], C, round=.05, mirror="x"),
            grp("armpits", [cyl("notch", [.275, .275, 0], .135, 2, C, axis="z", mirror="x")], at=[0, CY, 0], mode="sub"), grp("armpits_low", [cyl("notch", [.275, -.275, 0], .135, 2, C, axis="z", mirror="x")], at=[0, CY, 0], mode="sub")]
    ringg = grp("Ring", [cyl("o", [0, 0, 0], .625, .20, C, axis="z", round=.06), cyl("i", [0, 0, 0], .480, 1, C, axis="z", mode="sub"),
                         grp("groove", [cyl("o", [0, 0, .10], .588, .06, G, axis="z"), cyl("i", [0, 0, .10], .517, .3, G, axis="z", mode="sub")], mode="sub", mirror="z"),
                         *[cyl(f"roll{i}", [.320, s*.320, 0], .058, .20, CL, axis="z", round=.12, mirror="x") for i, s in enumerate((1, -1))]], at=[0, CY, 0])
    cap = grp("Cap", [box("house", [0, 3.46, 0], [.50, .32, .42], C, round=.03), box("slope", [0, 3.47+.25*math.cos(.9)+.10, .20+.25*math.sin(.9)-.05], [1, .5, 1.2], CL, rotate=[math.degrees(.9), 0, 0], mode="sub", mirror="z"),
                      box("eave", [0, 3.315, 0], [.7, .03, .7], J, mode="seam", blend=.014), box("slates", [0, 3.50, 0], [.7, .022, .7], J, mode="seam", blend=.013),
                      box("slates_up", [.085, 3.45, 0], [.012, .078, .7], J, mode="seam", blend=.011, mirror="x")])
    # sunk fields on both faces
    F = lambda n, a, b, w, h, rz=0, k=0: box(n, [a, b, H], [w, h, 2*sk], G, rotate=[0, 0, rz], round=.02)
    def tapered(n, a, b, m=.052): return grp(n, [box("f", [0, (a+b)/2, H], [1, b-a, 2*sk], G), box("flank", [hw((a+b)/2)-m+.5, (a+b)/2, H], [1, 3, 1], G, rotate=[0, 0, ta], mode="sub", mirror="x")])
    lo, hi, tp, ax = (.90, 1.53), (1.61, 2.225), (CY+.285, CY+.735), (.285, .735)
    fields = grp("Fields", [tapered("f_low", *lo), tapered("f_high", *hi), F("f_top", 0, sum(tp)/2, .306, tp[1]-tp[0]), {**F("f_arm", sum(ax)/2, CY, ax[1]-ax[0], .306), "mirror": "x"}, cyl("f_hub", [0, CY, H], .198, 2*sk, G, axis="z")], mode="sub", mirror="z")
    put = lambda x, y, h: (x, y, H-sk+h)
    r = .0335; K = dict(amp=.42, lift=.15, step=.048)
    def lay(n, p, q, walls, m, r=r): return weave(n, [[(*m(u, v), r) for u, v in s] for s in knot(p, q, walls)], put, CL, **K)
    ym, dy = sum(lo)/2, (lo[1]-lo[0])/2/8.0
    carving = [*lay("knot_low", 2, 4, {(2, 3): "h", (2, 5): "h"}, lambda u, v: (u*(hw(ym+v*dy*2)-.056)/2, ym+v*dy*2)),
               *lay("knot_top", 2, 3, {(2, 3): "v"}, lambda u, v: (u*.0745, sum(tp)/2+v*.0735)),
               *[{**x, "mirror": "x"} for x in lay("knot_arm", 2, 3, {(2, 3): "v"}, lambda u, v: (sum(ax)/2+v*.0735, u*.0745+CY))]]
    ys = sum(hi)/2; sc = scroll(.150, 1.7); carving += [spl("scrolls", [(*put(x, y+ys, .004), .029) for x, y in sc], CL)]
    carving += [ball("bud", [*put(.118, ys, .0)], [.072, .072, .075], CL, mirror="x"), *[ball(f"bud{i}", put(.128, ys+s*.268, 0), [.062, .062, .070], CL, mirror="x") for i, s in enumerate((1, -1))]]
    quat = [((.128+.040*math.cos(4*a))*math.sin(a), CY+(.128+.040*math.cos(4*a))*math.cos(a), .0245) for a in np.linspace(0, 2*math.pi, 33)]
    circ = [(.130*math.sin(a+.2), CY+.130*math.cos(a+.2), .0245) for a in np.linspace(0, 2*math.pi, 25)]
    carving += [*weave("hub", [quat, circ], put, CL, amp=.45, lift=.1, step=.034), ball("boss", put(0, CY, .010), [.135, .135, .14], CL), ]
    # the narrow sides: one long two-strand twist; the ends of the arms: a sunk square with a boss
    sa, sb = .92, 2.02
    side_f = grp("Side_fields", [box("f", [hw((sa+sb)/2), (sa+sb)/2, 0], [2*sk, sb-sa, .215], G, rotate=[0, 0, ta]), box("end", [.81, CY, 0], [2*sk, .33, .215], G), ], mode="sub", mirror="x")
    sput = lambda z, y, h: (hw(y)-sk+h, y, z); sm = (sa+sb)/2; su = (sb-sa)/2/6
    side = [{**x, "mirror": "x"} for x in weave("twist", [[(u*.098, sm+v*su, .034) for u, v in s] for s in knot(1, 6)], sput, CL, **K)]
    side += [ball("end_boss", [.775, CY, 0], [.09, .15, .15], CL, mirror="x")]
    # stepped base
    def step(n, w, d, a, b, c=C): return box(n, [0, (a+b)/2, 0], [w, b-a, d], c, round=.05)
    fret = [(-.145, .560), (-.072, .560), (-.072, .480), (-.218, .480), (-.218, .630), (0, .630)]
    pl = grp("Plinth", [box("stock", [0, .56, 0], [.90, .44, .66], C, round=.05), box("batter", [.40+.5, .60, 0], [1, 2, 3], C, rotate=[0, 0, 11], mode="sub", mirror="x"), box("batter_z", [0, .60, .285+.5], [3, 2, 1], C, rotate=[-11, 0, 0], mode="sub", mirror="z"),
                        box("p_field", [0, .555, .30], [.50, .20, .10], G, rotate=[-11, 0, 0], mode="sub", mirror="z"),
                        spl("fret", [(x, y, .262-(y-.555)*.194, .0215) for x, y in [*fret, *[(-x, 1.11-y) for x, y in fret[::-1]]]], CL, mirror="z")])
    for x in pl["children"]:
        if "points" in x: x["curvature"] = 0
    steps = [step("step_low", 1.42, 1.12, 0, .20), step("step_mid", 1.14, .88, .19, .37, C),
             box("joint_low", [.24, .06, 0], [.018, .26, 3], J, mode="seam", blend=.012), box("joint_mid", [-.20, .30, 0], [.018, .20, 3], J, mode="seam", blend=.012), box("joint_side", [0, .06, .10], [3, .26, .018], J, mode="seam", blend=.012)]
    wear = grp("Wear", [box("c1", [.72, .20, .56], [.16, .13, .13], C, rotate=[30, 40, 20]), box("c2", [-.71, .02, .55], [.12, .2, .12], C, rotate=[10, 45, 15]), box("c3", [-.58, .37, .44], [.13, .09, .10], C, rotate=[35, 30, -20]), box("c4", [.80, CY+.24, .17], [.11, .10, .10], C, rotate=[35, 25, 40]),
                        box("c5", [-.81, CY-.235, .17], [.10, .12, .09], C, rotate=[25, 40, 35]), box("c6", [.70, .20, -.55], [.2, .1, .14], C, rotate=[30, -35, 10])], mode="sub")
    stone = [grp("Base", [*steps, pl]), ringg, grp("Cross", [shaft, *arms, cap, fields, side_f, grp("Carving", carving, mirror="z"), *side]), wear]
    about = ("Mass: a tapering shaft and arms from one centre, a thinner ring that ties them, a stepped base of two courses and a battered plinth, a little house with a slate roof as the cap. Cut: round armpits, open quarters, sunk fields on faces, sides and arm ends, grooves in the ring. "
             "Left standing in the fields: closed knots that pass over and under in turn, a double scroll, a knotted ring round the central boss, a key pattern on the plinth, a twist down each side. Rolls in the quarters of the ring. Both faces alike (mirror z).")
    return about, tags("cross", ["celtic cross", "high cross", "irish cross", "stone cross", "monument"], "ground", {"Stone": {"material": "sandstone", "finish": ["carved"], "condition": ["weathered"]}}, style=["ornate"], setting=["graveyard", "church"]), [L("Stone", stone, .9)]


# ---------------------------------------------------------------- beast corbel
def corbel_beast():
    C, CL, G, E = "#98948a", "#a5a196", "#5d5a51", "#afaa9d"
    top = [box("slab", [0, .838, .285], [.58, .124, .57], CL, round=.10), box("ovolo", [0, .752, .262], [.52, .05, .524], C, round=.5), box("fillet", [0, .705, .240], [.46, .06, .48], C, round=.05),
           box("chip", [.29, .90, .57], [.10, .06, .06], CL, rotate=[25, 35, 40], mode="sub"), box("chip2", [-.29, .78, .42], [.04, .07, .12], CL, rotate=[10, 20, 40], mode="sub")]
    back = [box("post", [0, .36, .075], [.44, .72, .15], C, round=.05), grp("web", [box("web", [0, .45, .20], [.25, .56, .24], C), box("panel", [.125, .535, .245], [.05, .29, .17], G, mode="sub", mirror="x")])]
    rl = [cyl("roll", [0, .115, .245], .100, .37, C, axis="x", round=.08), box("roll_foot", [0, .035, .19], [.32, .07, .20], C, round=.1),
          cyl("roll_band", [.075, .115, .245], .3, .020, G, axis="x", mode="seam", blend=.010, mirror="x"),
          grp("roll_end", [spl("curl", [(.187, .115+y, .245+x, .0125) for x, y in spiral(0, 0, .078, .012, 1.9, 200, 1, 9)], G, .003, mode="sub")], mirror="x")]
    # the beast: crouched on the roll, the block on its shoulders
    mass = [spl("trunk", [(0, .36, .20, .125), (0, .42, .30, .135), (0, .47, .37, .130)], C, .02), ball("haunch", [.110, .315, .245], [.165, .255, .235], C, blend=.022, mirror="x"),
            ball("chest", [0, .345, .385], [.27, .30, .20], C, blend=.04), ball("mane_mass", [0, .505, .360], [.37, .38, .24], C, blend=.035),
            spl("foreleg", [(.120, .42, .375, .058), (.145, .315, .405, .046), (.138, .245, .365, .040), (.132, .222, .335, .040)], C, .014, mirror="x")]
    paw = [ball("paw", [.134, .215, .335], [.095, .075, .125], CL, mirror="x", blend=.006), *[spl(f"toe{i}", [(.134+d, .262, .365, .0100), (.134+d*1.2, .222, .404, .0100), (.134+d*1.2, .180, .396, .0100)], G, .002, mode="sub", mirror="x") for i, d in enumerate((-.016, .016))]]
    F = Field(mass); az = round_y(.27); locks = []
    for i, p in enumerate([[(0, .42), (0, .34), (0, .255)], [(17, .43), (24, .345), (17, .27), (6, .245)], [(33, .45), (43, .365), (35, .29), (22, .275)], [(47, .49), (60, .415), (54, .345), (42, .325)], [(60, .56), (74, .49), (74, .415), (62, .375)], [(70, .64), (86, .575), (92, .495), (82, .440)]]):
        m = "x" if i else None; rr = [.030, .034, .027, .012] if i else [.026, .030, .012]
        locks += [drape(F, f"lock{i}", az, p, rr, CL if i % 2 else C, rise=.024, blend=.003, mirror=m)]
        locks += [drape(Field(mass+locks[-1:]), f"hair{i}", az, p[:-1] if i else p[:2], .0100, G, sink=.009, blend=.002, mirror=m)]
    sv = view([0, 0, 0], 90)                                   # (-z, y) on the +x side
    hc = (.245, .325); hs = [(-(hc[0]+x), hc[1]+y) for x, y in spiral(0, 0, .066, .012, 1.6, 100, 1, 9)]
    hip = drape(F, "hip_spiral", sv, [(-.165, .235), (-.160, .30), *hs], .0110, G, sink=.011, blend=.003)
    # foliage on the web: a stem with two curls
    leaf = lambda n, pts: spl(n, [(.112, y, z, r) for z, y, r in pts], CL, .002, mirror="x")
    fol = [leaf("stem", [(.170, .40, .015), (.175, .48, .016), (.200, .555, .016), *[(.250+a, .610+b, .0145) for a, b in spiral(0, 0, .047, .010, 1.25, 190, -1, 9)]]),
           leaf("shoot", [(.178, .50, .013), (.180, .575, .013), (.185, .64, .014), (.200, .668, .010)]), leaf("leaf", [(.210, .55, .013), (.255, .535, .019), (.300, .50, .010)])]
    # head, in its own frame
    hm = [ball("cranium", [0, .050, .06], [.40, .37, .36], C), ball("cheek", [.115, -.045, .11], [.19, .25, .25], C, blend=.05, mirror="x"), ball("muzzle", [0, -.045, .27], [.230, .165, .27], C, blend=.045), ball("chin", [0, -.125, .235], [.165, .10, .21], C, blend=.02),
          spl("nose_bridge", [(0, .125, .19, .052), (0, .065, .30, .044), (0, .022, .375, .040)], C, .035), ball("whisker_pad", [.055, -.058, .340], [.130, .115, .135], C, blend=.012, mirror="x"),
          spl("cheekbone", [(.10, -.010, .235, .030), (.150, .005, .175, .042), (.185, -.01, .09, .045)], C, .035, mirror="x"), spl("brow", [(.030, .108, .245, .026), (.080, .148, .230, .034), (.140, .138, .182, .033), (.180, .090, .130, .025)], C, .020, mirror="x")]
    H = Field(hm); ve = view([.088, .060, .2], 32, 4); ec, en = H.hit(*ve(0, 0)); fr = frame(en, [0, 1, 0]); cy_ = round_y(.13); front = view([0, 0, 0])
    nose = [ball("nose", [0, .022, .398], [.118, .062, .066], CL, blend=.010), ball("nose_wing", [.038, .012, .392], [.054, .052, .058], CL, blend=.008, mirror="x")]
    H2 = Field(hm+nose); top_ = view([0, .15, .15], 0, 45)
    head = [*hm, *nose, ball("socket", R(ec+en*.006), [.120, .084, .058], G, mode="sub", blend=.010, mirror="x", rotate=fr), ball("eyeball", R(ec-en*.021), [.086, .086, .086], E, mirror="x"),
            ball("pupil", R(ec+en*.020-np.array([0, .006, 0])), [.020, .020, .020], G, mode="sub", mirror="x"),
            drape(H, "lid_upper", ve, [(-.066, -.018), (-.038, .013), (0, .025), (.038, .015), (.070, -.012)], [.0100, .0130, .0150, .0120, .0100], CL, rise=.014, blend=.004),
            drape(H, "lid_lower", ve, [(-.066, -.018), (-.028, -.031), (.010, -.034), (.042, -.027), (.070, -.012)], [.0100, .0105, .0110, .0105, .0100], CL, rise=.010, blend=.004),
            ball("nostril", [.034, .008, .424], [.036, .024, .044], G, mode="sub", blend=.004, mirror="x", rotate=[0, 0, 30]), drape(H2, "philtrum", front, [(0, -.012), (0, -.045), (0, -.090)], .0110, G, sink=.010, taper=False, mirror=None),
            drape(H2, "mouth", cy_, [(0, -.092), (12, -.104), (24, -.106), (36, -.092), (48, -.064), (56, -.040)], [.0130, .0135, .0135, .0130, .0120, .0100], G, sink=.013, blend=.003),
            drape(H2, "furrow", top_, [(0, -.075), (0, -.02), (0, .05), (0, .11)], .0115, G, sink=.010, blend=.003, mirror=None), drape(H2, "furrow_side", top_, [(.030, -.035), (.050, .010), (.095, .035), (.145, .010)], .0105, G, sink=.009, blend=.003),
            *[drape(H2, f"whisker{i}", view([.075, -.05, .3], 50), [(-.040, y-.010), (0, y+.004), (.045, y+.010)], .0100, G, sink=.0075, blend=.002) for i, y in enumerate((.012, -.014))],
            drape(H2, "cheek_fold", sv, [(-.255, .000), (-.200, -.015), (-.160, -.060), (-.150, -.115)], .0110, G, sink=.010, blend=.003),
            grp("ear", [ball("shell", [0, 0, 0], [.140, .150, .080], C), ball("bowl", [0, -.006, .042], [.090, .100, .074], G, mode="sub", blend=.006), spl("inner", [(-.030, -.040, .020, .012), (-.018, 0, .018, .011), (.004, .026, .014, .010)], C, .006)], at=[.172, .185, .085], rotate=[-14, 30, -38], mirror="x", blend=.015)]
    beast = grp("Beast", [*mass, *paw, *locks, hip])
    whole = [*back, grp("Roll", rl), *fol, beast, grp("Head", head, at=[0, .500, .405], rotate=[6, 0, 0], size=.74), *[grp("Top", top)]]
    about = ("Mass: a wall post with a web, a scrolled roll as foot and a moulded block on top; between them a crouching beast of blended masses that carries the block on its shoulders: trunk, haunch, chest, forelegs with paws on the roll, big head. "
             "Cut: eye sockets, nostrils, mouth, forehead and cheek lines draped on the surface, toes, a spiral on the hip and on the ends of the roll, sunk panels on the web. Added: a mane of eleven hanging locks, each with a hair line, a curling stem on the web. Mirror x. Back flat at z 0.")
    return about, tags("corbel", ["bracket", "beast corbel", "lion bracket", "stone support", "gargoyle"], "wall", {"Stone": {"material": "limestone", "finish": ["carved"], "condition": ["chipped"]}}, depicts="lion", style=["romanesque"], setting=["church", "castle"]), [L("Stone", whole, .85)]


# ---------------------------------------------------------------- horned helmet
def helmet_horned():
    I, ID, B, BL, BD, RED = "#6b6a62", "#3d3d39", "#a8813f", "#bd9650", "#5f4720", "#a02f22"
    yb = .190; a, h, b = .118, .165, .138                      # rim level; half axes of the bowl
    def ell(n, g, y, hh, c, **k): return S("cylinder", n, [0, y, 0], [2*(a+g), hh, 2*(b+g)], c, **k)
    def tube(n, g0, g1, y, hh, c, more=(), **k): return grp(n, [ell("o", g1, y, hh, c), ell("i", g0, y, hh+.1, c, mode="sub"), *more], **k)
    def dome(n, g, c, **k): return ball(n, [0, yb, 0], [2*(a+g), 2*(h+g), 2*(b+g)], c, **k)
    keep = lambda y: box("above", [0, y+.5, 0], [2, 1, 2], I, mode="intersect")
    bowl = grp("Bowl", [dome("outer", 0, I), dome("inner", -.011, ID, mode="sub"), keep(yb-.004)])
    ridge = lambda n, w, g, c: box(n, [0, .3, 0], w, c, mode="intersect")
    crest = grp("Crest_bands", [grp("lengthways", [dome("o", .007, B), dome("i", -.004, B, mode="sub"), box("w", [0, .3, 0], [.040, 1, 1], B, mode="intersect"), box("groove", [.0125, .3, 0], [.0045, 1, 1], BD, mode="seam", blend=.0022, mirror="x")]),
                                grp("across", [dome("o", .006, B), dome("i", -.004, B, mode="sub"), box("w", [0, .3, 0], [1, 1, .034], B, mode="intersect")]), keep(yb)])
    def out(g):                                                # outline of a cheek plate in the (z, y) plane, g = inset
        return [box("o", [.10, .10, .048], [.2, .22-2*g, .112-2*g], B), cyl("jaw", [.10, .108, .136], .062+g, 1, B, axis="x", mode="sub"),
                box("back", [.10, .035-g*.7, -.040-g*.7], [1, .30, .12], B, rotate=[-32, 0, 0], mode="sub"), box("low", [.1, -.052+g, .06], [1, .10, .3], B, rotate=[-14, 0, 0], mode="sub")]
    cheek = grp("Cheek", [ell("o", .005, .1, .3, B), ell("i", -.007, .1, .4, BD, mode="sub"), {**grp("outline", out(0)), "mode": "intersect"},
                          grp("field", [ell("o", .02, .1, .3, BD), ell("i", .0015, .1, .4, BD, mode="sub"), {**grp("outline", out(.0095)), "mode": "intersect"}], mode="sub")], mirror="x")
    brow = grp("Brow_plate", [ell("o", .006, .14, .12, B), ell("i", -.006, .14, .2, BD, mode="sub"), box("front", [0, .14, .15], [.24, .12, .19], B, mode="intersect"), cyl("eye", [.057, .128, .1], .042, .3, B, axis="z", mode="sub", mirror="x"), box("under", [.165, .078, .1], [.30, .10, .3], B, mode="sub", mirror="x")])
    nasal = grp("Nasal", [ell("o", .012, .14, .15, BL), ell("i", -.004, .14, .2, BL, mode="sub"), grp("shape", [box("bar", [0, .150, .14], [.028, .15, .1], BL), box("tip", [0, .083, .14], [.036, .036, .1], BL, rotate=[0, 0, 45]), box("root", [0, .206, .14], [.062, .062, .1], BL, rotate=[0, 0, 45])], mode="intersect"),
                          box("spine", [0, .13, .158], [.0065, .080, .03], BD, mode="seam", blend=.0022)])
    band = [tube("Band", -.006, .008, yb+.010, .044, B), tube("Band_edge_low", 0, .013, yb-.010, .009, BL), tube("Band_edge_top", 0, .013, yb+.031, .009, BL)]
    guard = grp("Neck_guard", [tube("skirt", -.007, .005, .160, .070, B), tube("lip", -.007, .020, .128, .011, BL), box("behind", [0, .15, -.115], [.5, .2, .20], B, mode="intersect"), tube("line", .0035, .02, .150, .005, BD, mode="sub")])
    # scrollwork on the bowl: an S of two spirals in front, one behind, and a trumpet between
    D = Field([dome("d", 0, I)]); scr = []
    for n, azm, el, rt in (("front", 44, 26, 20), ("rear", 136, 26, -20)):
        v = view([0, yb+.02, 0], azm, el); c_, s_ = math.cos(math.radians(rt)), math.sin(math.radians(rt)); q = scroll(.0285, 1.35, 1 if n == "front" else -1, .18, 9)
        scr.append(drape(D, "scroll_"+n, v, [(x*c_-y*s_, x*s_+y*c_+.018) for x, y in q], .0050, BL, rise=.0045, taper=False))
        for s in (1, -1):
            p, nn = D.hit(*v(-s_*s*.0285, c_*s*.0285+.018)); scr.append(ball(f"eye_{n}{s}", R(p), [.015, .015, .015], BL, mirror="x"))
    # horns
    hp = [(.092, .268, 0, .0370), (.128, .290, 0, .0350), (.172, .322, 0, .0305), (.202, .368, 0, .0245), (.209, .418, 0, .0175), (.200, .462, 0, .0105)]
    P = [np.array(q[:3]) for q in hp]; d0 = (P[1]-P[0])/np.linalg.norm(P[1]-P[0]); at = lambda t: P[0]+d0*t
    hornz = [spl("horn", hp, B, mirror="x")]
    for i, (t, r, w, c) in enumerate(((.024, .046, .012, BL), (.036, .042, .012, B), (.047, .0405, .010, BL))): hornz.append(rod(f"collar{i}", at(t), at(t+w), r, c, mirror="x", round=.6))
    cp = curve(hp, 14)
    for i, (k, c) in enumerate(((33, BL), (47, BL), (58, BL))):
        p, q = cp[k], cp[k+1]; d = (q-p)[:3]/np.linalg.norm((q-p)[:3]); hornz.append(rod(f"ring{i}", p[:3]-d*.0045, p[:3]+d*.0045, p[3]+.0038, c, mirror="x", round=.7))
    hornz.append(ball("tip_knob", [.1975, .470, 0], [.028, .028, .028], BL, mirror="x"))
    top = lathe("Finial", [0, yb+h-.004, 0], [[.030, 0], [.031, .006], [.022, .013], [.013, .019], [.012, .025], [.019, .031], [.020, .037], [.014, .044], [.010, .058], [.0065, .074], [.0035, .088], [0, .093]], BL)
    rv = []
    for i, t in enumerate((24, 48, 72, 108, 132, 156)):         # studs along the crest and round the band
        t = math.radians(t); rv.append(ball(f"crest_stud{i}", [0, yb+(h+.007)*math.sin(t), (b+.007)*math.cos(t)], [.0125]*3, BL))
    en = [ball("boss", [0, .206, b+.012], [.024, .024, .018], RED)]
    for i, t in enumerate((24, 46, 68, 90, 112, 134, 156)):
        t = math.radians(t); en.append(ball(f"stud{i}", [(a+.008)*math.sin(t), yb+.0105, (b+.008)*math.cos(t)], [.018]*3, RED, mirror="x"))
    cs = []; v = view([0, 0, 0], 90); E_ = Field([ell("o", .0015, .1, .3, B)])
    cs.append(drape(E_, "cheek_scroll", v, [*[(-(.040+x), .135+y) for x, y in spiral(0, 0, .0200, .004, 1.35, 250, 1, 9)][::-1], (-.052, .098), (-.066, .066), (-.080, .040)], [*[.0045]*13, .0045, .0040, .0030], BL, rise=.0045, taper=False))
    bronze = [crest, *band, brow, nasal, cheek, guard, *scr, *cs, *hornz, top, *rv]
    about = ("Mass: an egg-shaped iron bowl, bored hollow, on an oval bronze band. Cut: two eye arches out of the brow plate, so that a nasal is left between them, the inside, a sunk field in each cheek plate. Added: crossed crest bands with studs, spire, nasal, cheek plates cut from the same oval shell, neck guard, "
             "raised S-scrolls on the bowl, red enamel studs, two tapering horns in ringed sockets with knobbed tips. Mirror x.")
    ly = {"Iron": {"material": "iron", "hollow": True}, "Bronze": {"material": "bronze", "hollow": True}, "Enamel": {"material": "glass", "finish": ["enamelled"]}}
    return about, tags("helmet", ["horned helmet", "helm", "ceremonial helmet", "viking helmet", "armour"], "surface", ly, style=["ornate"], setting=["battlefield", "arena"]), \
        [L("Iron", [fine("Helmet", [bowl])], .42, 1), L("Bronze", [fine("Fittings", bronze)], .32, 1), L("Enamel", [fine("Studs", en)], .25)]


# ---------------------------------------------------------------- carnyx
def carnyx():
    B, BL, D, RED = "#a47d3e", "#ba9450", "#4a3719", "#a02f22"
    path = [(.052, -.335, .0230), (.046, -.235, .0230), (.075, -.115, .0250), (.200, -.030, .0275), (.420, .012, .0310), (.680, .022, .0350), (.930, .008, .0410), (1.150, -.012, .0520), (1.330, .002, .0670), (1.475, .062, .0840), (1.560, .165, .0990), (1.585, .260, .1040)]
    c = curve([(0, y, z, r) for y, z, r in path], 20); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    at = lambda d: np.array([np.interp(d, s, c[:, i]) for i in range(4)])
    def tan(d): v = (at(min(s[-1], d+.02))-at(max(0, d-.02)))[:3]; return v/np.linalg.norm(v)
    tube = [spl("tube", [(0, y, z, r) for y, z, r in path], B)]
    def collar(n, d, w=.030, e=.010):
        q, t = at(d), tan(d); p = q[:3]; r = q[3]
        return [rod(n, p-t*w/2, p+t*w/2, r+e*.55, B, round=.2), *[rod(n+x, p+t*(k*w/2-.0065), p+t*(k*w/2+.0065), r+e, BL, round=.6) for x, k in (("_a", -1), ("_b", 1))]]
    dy = lambda y: s[np.argmin(abs(c[:, 1]-y)+(c[:, 2] < -.08)*9)]
    fit = [*collar("collar1", .165, .034, .011), *collar("collar2", dy(.42), .040, .012), *collar("collar3", dy(.80), .044, .013)]
    q, t = at(0), tan(0); fit += [rod("mouthpiece", q[:3]-t*.030, q[:3]+t*.022, .036, BL, round=.5), rod("mouth_cup", q[:3]-t*.08, q[:3]-t*.012, .021, D, mode="sub", round=.4)]
    for i, d in enumerate((s[-1]-.090, s[-1]-.062, s[-1]-.034)):
        q, t = at(d), tan(d); fit.append(rod(f"neck_fold{i}", q[:3]-t*.011, q[:3]+t*.011, q[3]+.010, BL if i == 1 else B, round=.8))
    # crest: a fin along the back of the neck, cut into bristles
    d0, d1 = dy(.86), s[-1]; ds = np.linspace(d0, d1, 9); fin = []
    for i, d in enumerate(ds):
        q, t = at(d), tan(d); o = np.array([0, t[2], -t[1]]); hgt = [.006, .030, .052, .066, .074, .078, .080, .080, .080][i]; fin.append((*(q[:3]+o*(q[3]+hgt-.045)), .045))
    fin += [(0, 1.785, .330, .046), (0, 1.772, .400, .030)]
    f2 = curve([p for p in fin], 20); fs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f2[:, :3], axis=0), axis=1))]; cuts = []; n = 23
    for i in range(1, n):
        d = fs[-1]*i/n; g = lambda x: np.array([np.interp(x, fs, f2[:, k]) for k in range(3)]); v = g(min(d+.01, fs[-1]))-g(d-.01); v /= np.linalg.norm(v); o = np.array([0, v[2], -v[1]]); p = g(d)+o*.028
        cuts.append(box(f"bristle{i}", R(p), [.1, .095, .0095], D, rotate=[math.degrees(math.atan2(o[2], o[1]))+14, 0, 0], mode="sub"))
    crest = grp("Crest", [spl("fin", fin, BL), box("faces", [0, 1.3, 0], [.027, 2, 3], BL, mode="intersect", blend=.004), *cuts])
    HS = .66                                                   # head, in its own frame, enlarged
    mass = [ball("cranium", [0, .035, .08], [.43, .44, .46], B), spl("snout", [(0, .075, .18, .180), (0, .050, .36, .152), (0, .036, .53, .122), (0, .050, .68, .102)], B, .05), ball("cheek", [.115, -.080, .11], [.21, .30, .32], B, blend=.05, mirror="x"),
            spl("jaw", [(0, -.150, .06, .130), (0, -.235, .24, .088), (0, -.285, .40, .070), (0, -.290, .53, .058)], B, .05), spl("brow", [(.045, .165, .270, .030), (.105, .205, .215, .036), (.170, .175, .130, .032), (.200, .110, .050, .026)], B, .022, mirror="x")]
    F = Field(mass); sv = view([0, 0, 0], 90); tv = view([0, 0, 0], 0, 90)
    mouth = grp("mouth", [cyl("corner", [0, -.135, .215], .040, 1, D, axis="x"), box("mid", [0, -.150, .62], [1, .150, .60], D, rotate=[2, 0, 0]), box("low", [0, -.180, .52], [1, .080, .62], D, rotate=[10.5, 0, 0]), box("up", [0, -.112, .52], [1, .080, .62], D, rotate=[-4, 0, 0])], mode="sub", blend=.010)
    throat = [ball("throat", [0, -.140, .20], [.215, .200, .42], "#2a1f10", mode="sub", blend=.01), ball("jaw_trough", [0, -.235, .43], [.080, .080, .30], D, mode="sub", blend=.01)]
    lipu = drape(F, "lip_up", sv, [(-.200, -.100), (-.30, -.088), (-.42, -.070), (-.54, -.050), (-.64, -.028)], [.020, .021, .021, .020, .017], BL, rise=.012, blend=.006)
    lipl = drape(F, "lip_low", sv, [(-.200, -.170), (-.30, -.225), (-.41, -.256), (-.50, -.272), (-.56, -.280)], [.020, .021, .021, .020, .017], BL, rise=.012, blend=.006)
    snout = grp("snout_disc", [cyl("disc", [0, 0, 0], .122, .062, BL, axis="z", round=.35), cyl("dish", [0, 0, .042], .098, .040, B, axis="z", mode="sub", round=.2)], at=[0, .066, .812], rotate=[-14, 0, 0])
    nostril = ball("nostril", [.044, .070, .835], [.050, .074, .16], D, mode="sub", mirror="x")
    ve = view([.13, .10, .2], 58, 14); ec, en = F.hit(*ve(0, 0)); fr = frame(en, [0, 1, 0])
    eye = [grp("eye_socket", [cyl("ring", [0, 0, 0], .074, .050, BL, axis="z", round=.5), cyl("in", [0, 0, .02], .052, .05, D, axis="z", mode="sub")], at=R(ec), rotate=fr, mirror="x"),
           drape(F, "eye_tail", ve, [(-.10, .000), (-.075, .062), (-.01, .096), (.065, .076), (.125, .010)], [.010, .015, .018, .015, .010], BL, rise=.016, blend=.004)]
    cs = [(-(.135+x), -.055+y) for x, y in spiral(0, 0, .084, .014, 1.6, 40, -1, 9)]
    orn = [drape(F, "cheek_spiral", sv, [(-.255, .035), (-.225, .020), *cs], .0135, BL, rise=.012, taper=False), *[drape(F, f"wrinkle{i}", tv, [(0, -z), (.045, -z-.006), (.085, -z+.012)], .0125, D, sink=.0115, blend=.004) for i, z in enumerate((.44, .515, .59))]]
    ear = grp("ear", [grp("leaf", [lens("shell", [0, 0, 0], .150, .078, .044, B), lens("cup", [.006, 0, .040], .112, .054, .040, D, mode="sub")], rotate=[0, 0, 90])], at=[.165, .300, -.010], rotate=[-14, 38, -34], mirror="x")
    fang = lambda n, p: spl(n, p, BL, mirror="x")
    teeth = [fang("tusk", [(.056, -.255, .455, .034), (.104, -.185, .480, .031), (.138, -.095, .475, .023), (.146, -.010, .440, .010)]), fang("tusk_up", [(.074, -.055, .545, .022), (.104, -.090, .565, .018), (.122, -.060, .590, .010)])]
    teeth += [ball(f"tooth_up{i}", [.086+.010*i, -.090-.006*i, z], [.030, .052, .046], BL, mirror="x") for i, z in enumerate((.470, .405, .340))]+[ball(f"tooth_low{i}", [.066+.012*i, -.215+.020*i, z], [.030, .052, .044], BL, mirror="x") for i, z in enumerate((.385, .325, .270))]
    tongue = spl("tongue", [(0, -.170, .12, .034), (0, -.190, .28, .034), (0, -.205, .42, .032), (0, -.170, .54, .026), (0, -.150, .60, .014)], BL)
    def short(x):                                              # a boar's snout is short and deep
        for k in ("at",): 
            if k in x: x[k] = [x[k][0], x[k][1], round(x[k][2]*.84, 4)]
        if "points" in x: x["points"] = [[p[0], p[1], round(p[2]*.84, 4), p[3]] for p in x["points"]]
        return x
    parts = [short(x) for x in (*mass, lipu, lipl, mouth, *throat, snout, nostril, *orn, *eye, ear, *teeth, tongue)]
    head = grp("Head", parts, at=[0, 1.590, .245], rotate=[3, 0, 0], size=HS)
    pup = grp("Eyes", [ball("bead", R(ec+en*.006), [.092, .092, .092], RED, mirror="x")], at=[0, 1.590, .245], rotate=[3, 0, 0], size=HS); short(pup["children"][0])
    turn = lambda n, k: grp(n, [grp("Side_on", k, rotate=[0, 90, 0])], at=[-.09, -.010, 0])
    about = ("Drawn from the side, then turned so that the head looks to +x. Mass: one sheet-bronze tube that swells along an S from the mouthpiece to the neck, and a boar's head of blended masses as the bell. Cut: the gaping mouth as one wedge with its throat, nostrils, snout wrinkles, ears, the cup of the mouthpiece; "
             "the crest is one fin along the back of the neck, sliced into bristles. Added: ringed collars at the joints, folds at the neck, snout disc, tusks and teeth, tongue, spiral on the cheek, red enamel eyes. Head mirrored across the tube.")
    return about, tags("horn", ["carnyx", "war horn", "war trumpet", "boar horn", "trumpet"], "held", {"Bronze": {"material": "bronze", "hollow": True}, "Enamel": {"material": "glass", "finish": ["enamelled"]}}, depicts="boar", style=["ornate"], setting=["battlefield"]), \
        [L("Bronze", [turn("Carnyx", [*tube, *fit, crest, head])], .32, 1), L("Enamel", [turn("Eyes", [pup])], .2)]


# ---------------------------------------------------------------- harp
def harp():
    W, WL, WD, P, BR, BRL = "#6f4226", "#80502f", "#3b2113", "#c19a63", "#b08d3f", "#c7a556"
    A = np.array([-.045, .075]); th = 21.5; Lb = .885; c_, s_ = math.cos(math.radians(th)), math.sin(math.radians(th))
    wp = lambda x, y: (A[0]+x*c_-y*s_, A[1]+x*s_+y*c_)          # box frame -> world
    h0, h1 = .135, .070; hz = lambda y: h0+(h1-h0)*y/Lb; ta = math.degrees(math.atan2(h0-h1, Lb)); t0, t1 = .135, .085; tb = math.degrees(math.atan2(t0-t1, Lb))
    def flanks(m, c): return box("flank", [0, Lb/2, hz(Lb/2)-m+.5], [2, 4, 1], c, rotate=[-ta, 0, 0], mode="sub", mirror="z")
    ks = .010; ka, kb = .075, .475; kx = -.058
    body = [box("stock", [-.07, Lb/2, 0], [.14, Lb, .30], W, round=.03), flanks(0, W), box("back", [-(t0+t1)/2-.5, Lb/2, 0], [1, 4, 2], W, rotate=[0, 0, -tb], mode="sub"),
            box("knot_field", [kx, (ka+kb)/2, hz((ka+kb)/2)], [.088, kb-ka, 2*ks], WD, rotate=[-ta, 0, 0], mode="sub", mirror="z"),
            box("scroll_field", [-.049, .640, hz(.640)], [.080, .162, 2*ks], WD, rotate=[-ta, 0, 0], mode="sub", mirror="z")]
    put = lambda x, y, h: (x, y, hz(y)-ks+h); vy = (kb-ka)/2/9
    knots = weave("knot", [[(kx+u*.0212, (ka+kb)/2+v*vy, .0088) for u, v in s] for s in knot(2, 9, {(2, 5): "h", (2, 9): "v", (2, 13): "h"})], put, WL, amp=.42, lift=.10, step=.0125)
    sc = [spl("scroll", [(*put(-.049+x, .640+y, .001), .0062) for x, y in scroll(.0345, 1.5)], WL, mirror="z")]; knots = [{**x, "mirror": "z"} for x in knots]
    holes = lambda c: [cyl(f"hole{i}", [0, y, z], r, .09, c, axis="x", mode="sub", mirror="z") for i, (y, z, r) in enumerate(((.24, .062, .021), (.52, .048, .018)))]
    board = [box("board", [.004, Lb/2+.01, 0], [.020, Lb-.05, .30], P, round=.05), flanks(.010, P), *holes("#2a1a10")]
    strip = [box("strip", [.012, Lb/2+.01, 0], [.026, Lb-.05, .030], WL, round=.25)]
    box_g = lambda n, kids: grp(n, up(kids, 4), at=[*A, 0], rotate=[0, 0, th], size=.25)
    # neck and pillar: planks cut to a curve
    nk = [(.300, 1.010, .050), (.225, .965, .050), (.115, .885, .049), (-.010, .838, .050), (-.130, .850, .054), (-.240, .905, .058), (-.335, .940, .058), (-.405, .905, .052), (-.420, .845, .044)]
    pl = [(.318, 1.005, .044), (.352, .885, .037), (.362, .730, .035), (.340, .560, .036), (.286, .390, .038), (.200, .235, .042), (.095, .115, .050), (.010, .075, .055)]
    nc = curve([(x, y, 0, r) for x, y, r in nk], 16); ns = np.r_[0, np.cumsum(np.linalg.norm(np.diff(nc[:, :2], axis=0), axis=1))]
    N = lambda d: np.array([np.interp(d, ns, nc[:, i]) for i in (0, 1)])
    plank = lambda n, pts, half, c: grp(n, [spl("sweep", [(x, y, 0, r) for x, y, r in pts], c), box("faces", [0, .5, 0], [3, 3, 2*half], c, mode="intersect", blend=.006)])
    def edge(n, pts, k, r, z, c, **q):                           # a line on the face, k radii off the middle
        o = []
        for i, p in enumerate(pts):
            u, v = np.array(pts[max(0, i-1)][:2]), np.array(pts[min(len(pts)-1, i+1)][:2]); d = (v-u)/np.linalg.norm(v-u); o.append((p[0]-d[1]*p[2]*k, p[1]+d[0]*p[2]*k, z, r))
        return spl(n, o, c, mirror="z", **q)
    frame_ = [plank("Neck", nk, .030, W), plank("Pillar", pl, .027, W),
              edge("pillar_line", pl[1:-1], .42, .0055, .029, WD, mode="sub"), edge("pillar_line2", pl[1:-1], -.42, .0055, .029, WD, mode="sub"), edge("neck_line", nk[1:-1], -.62, .0055, .032, WD, mode="sub"),
              edge("pillar_ridge", pl[1:-1], 0, .0085, .025, WL)]
    # the terminal: a volute where pillar and neck meet; a small one on the shoulder
    def volute(n, x, y, r, half, a0, hand): return [cyl(n, [x, y, 0], r, 2*half, WL, axis="z", round=.12), spl(n+"_line", [(x+a, y+b, half+.001, .0065) for a, b in spiral(0, 0, r*.80, r*.16, 1.75, a0, hand, 9)], WD, mode="sub", mirror="z"), ball(n+"_eye", [x, y, half], [r*.36, r*.36, .012], WL, mirror="z")]
    frame_ += [*volute("volute", .325, 1.028, .072, .036, 200, 1), *volute("shoulder", -.392, .905, .062, .040, -20, -1)]
    base = [box("foot", [-.035, .024, 0], [.380, .048, .310], W, round=.18), box("foot_step", [-.005, .060, 0], [.235, .036, .255], WL, round=.2)]
    # brass: pin band, pins, strings
    ds = np.linspace(.190, .680, 10); ys = np.linspace(.105, .775, 10)
    zf = .030; brass = [grp("pin_band", [spl("sweep", [(*N(d)[:2], .022, .021) for d in np.linspace(.115, .735, 12)], BR, mirror="z"), box("faces", [0, .5, 0], [3, 3, 2*zf+.010], BR, mode="intersect")])]
    for i, (d, y) in enumerate(zip(ds, ys)):
        p = N(d); q = wp(.022, y)
        brass += [cyl(f"pin{i}", [p[0], p[1], .002], .0088, .118, BRL, axis="z", round=.25), rod(f"string{i}", (p[0], p[1]-.004, zf+.016), (*q, 0), .0052, BRL, round=.2), ball(f"bead{i}", [*q, 0], [.019]*3, BR)]
    about = ("Drawn from the side, soundboard to +x. Mass: a tapering soundbox that leans back, a neck and a bowed pillar, each a plank cut to a curve, on a foot. Cut: sunk fields on both flanks of the box, sound holes, lines along pillar and neck. Left standing in the fields: a knot that passes over and under, and a double scroll. "
             "Added: pale soundboard with its string strip, volutes at the two shoulders, brass band with ten pins and ten strings, each tied to its own bead on the strip. Alike on both faces but for the strings.")
    ly = {"Wood": {"material": "oak", "finish": ["carved", "varnished"], "hollow": True}, "Wood_soundboard": {"material": "pine"}, "Brass": {"material": "brass"}}
    return about, tags("harp", ["celtic harp", "irish harp", "lyre", "string instrument", "lap harp"], "ground", ly, style=["ornate"], setting=["palace", "tavern"]), \
        [L("Wood", [box_g("Soundbox", [*body, *knots, *sc, *holes("#2a1a10")]), fine("Frame", [*frame_, *base]), box_g("Strip", strip)], .4), L("Wood_soundboard", [box_g("Board", board)], .45), L("Brass", [fine("Strings", brass)], .3, 1)]


TYPES = {"doll_akuaba": "african/props/statues", "cross_high": "celtic/props/monuments", "corbel_beast": "celtic/architecture/brackets", "helmet_horned": "celtic/props/armour", "carnyx": "celtic/props/instruments", "harp": "celtic/props/instruments"}
if __name__ == "__main__":
    TMP = ROOT / "_scratch/he16"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
