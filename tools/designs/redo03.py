"""REDO03: everyday redo, the car. Usage: python tools/designs/redo03.py   (writes candidates/c11.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def tags(is_, aka, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": "ground", "layers": layers, **k}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def span(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)

# ====================================================================== CAR
BLUE, BLUE_D, DARK, BLACK, GLASS = "#3478c9", "#163a63", "#33383f", "#1b1d21", "#4e6d86"
SILVER, SILVER_D, TYRE, SEAT, SEAT_L = "#cfd5da", "#8b929a", "#282a2e", "#4a505a", "#6a717c"
ZW = (1.335, -1.31); WR = .322; TX = .765

def circ(p, q, s):
    (ax, ay), (bx, by), (cx, cy) = p, q, s
    d = 2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux = ((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
    uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    return ux, uy, math.hypot(ax-ux, ay-uy)
def cx_(n, pts, d, c, **k):     # side view (z, y): cylinder along x
    z, y, r = circ(*pts); return cyl(n, P(0, y, z), r4(r+d), 3, c, axis="x", **k)
def cz_(n, pts, d, c, sg=1, **k):   # front view (x, y): cylinder along z
    x, y, r = circ(*pts); return cyl(n, P(sg*x, y, 0), r4(r+d), 6, c, axis="z", **k)

def poly(n, pts, plane, c, d=0., x=(-1.3, 1.3), depth=None, **k):
    """Prism over a convex polygon, counter-clockwise. plane "zy": extruded along x (range x); "xy": extruded along z (range depth). d grows it."""
    B = 8
    if plane == "zy": base = span("stock", x[0], x[1], min(p[1] for p in pts)-.5, max(p[1] for p in pts)+.5, min(p[0] for p in pts)-.5, max(p[0] for p in pts)+.5, c)
    else: base = span("stock", min(p[0] for p in pts)-.5, max(p[0] for p in pts)+.5, min(p[1] for p in pts)-.5, max(p[1] for p in pts)+.5, depth[0], depth[1], c)
    kids = [base]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        du, dv = b[0]-a[0], b[1]-a[1]; l = math.hypot(du, dv); nu, nv = -dv/l, du/l
        u, v = (a[0]+b[0])/2+nu*(B/2-d), (a[1]+b[1])/2+nv*(B/2-d)
        if plane == "zy": kids.append(box(f"edge{i}", P(0, v, u), [B, B, B], c, rotate=[r4(math.degrees(math.atan2(-nv, nu))), 0, 0], mode="intersect"))
        else: kids.append(box(f"edge{i}", P(u, v, 0), [B, B, B], c, rotate=[0, 0, r4(math.degrees(math.atan2(nv, nu)))], mode="intersect"))
    return grp(n, kids, **k)

def lower(d, c, end=None):
    hood = [(-.30, 1.035), (1.45, .945), (2.20, .755)]; deck = [(-.30, 1.035), (-1.55, 1.065), (-2.22, 1.0)]
    nose = [(2.13, .27), (2.232, .53), (2.14, .80)]; tail = [(-2.13, .30), (-2.232, .68), (-2.16, 1.04)]
    flank = [(.845, .27), (.908, .60), (.888, .86)]
    top = grp("profile", [grp("front", [span("f", -1, 1, .235-d, 1.3, -.32, 2.36+d, c), cx_("hood", hood, d, c, mode="intersect")]),
                          grp("rear", [span("r", -1, 1, .235-d, 1.3, -2.36-d, -.28, c), cx_("deck", deck, d, c, mode="intersect")])])
    k = [top,
         grp("nose", [cx_("nose_face", nose, d, c), span("behind", -1.2, 1.2, -.2, 1.6, -3, 2.0, c)], mode="intersect", blend=.05),
         grp("tail", [cx_("tail_face", tail, d, c), span("ahead", -1.2, 1.2, -.2, 1.6, -2.02, 3, c)], mode="intersect", blend=.05),
         cz_("flank_r", flank, d, c, 1, mode="intersect", blend=.012), cz_("flank_l", flank, d, c, -1, mode="intersect", blend=.012)]
    n = (.916, .40)
    for sg in (1, -1):      # the shoulder: a plane leaning in above the crease
        px, py = .888+n[0]*(d+3), .86+n[1]*(d+3)
        k.append(box(f"shoulder{sg}", P(sg*px, py, 0), [6, 6, 10], c, rotate=[0, 0, r4(math.degrees(math.atan2(n[1], sg*n[0])))], mode="sub", blend=.012))
    for sg in (1, -1): k.append(cyl(f"plan_side{sg}", P(-sg*(12-.908), .6, 0), r4(12+d), 4, c, mode="intersect", blend=.012))
    if end == "m": top["children"] = top["children"]; k = [top, *k[3:]]
    if end == "m": return grp("lower", k)
    if end == "f": top["children"] = top["children"][:1]; k = [top, k[1], *k[3:]]
    if end == "r": top["children"] = top["children"][1:]; k = [top, *k[2:]]
    k += [grp("plan_nose", [cyl("n", P(0, .6, .035), r4(2.20+d), 3, c), span("b", -1.2, 1.2, -1, 2, -3, 1.2, c)], mode="intersect", blend=.11),
          grp("plan_tail", [cyl("t", P(0, .6, .365), r4(2.60+d), 3, c), span("a", -1.2, 1.2, -1, 2, -1.2, 3, c)], mode="intersect", blend=.11)]
    if end == "f": k.pop()
    if end == "r": k.pop(-2)
    return grp("lower", k)

def green(d, c):
    screen = [(1.04, 0.93), (.64, 1.265), (.16, 1.491)]; roof = [(.40, 1.459), (-.40, 1.531), (-1.10, 1.437)]; back = [(-.78, 1.508), (-1.31, 1.275), (-1.76, 0.99)]
    flank = [(.838, 0.95), (.745, 1.292), (.62, 1.529)]
    return grp("green", [span("house", -1, 1, .86, 1.75, -2.0-d, 1.3+d, c),
                         cx_("screen", screen, d, c, mode="intersect", blend=.09), cx_("roof", roof, d, c, mode="intersect", blend=.11), cx_("back", back, d, c, mode="intersect", blend=.09),
                         cz_("side_r", flank, d, c, 1, mode="intersect", blend=.07), cz_("side_l", flank, d, c, -1, mode="intersect", blend=.07)])

def body(d, c, n="body", end=None, **k):
    g = green(d, c); g["blend"] = .028
    return grp(n, [lower(d, c, end), g], **k)
def skin(n, d, c, region, on="f", inner=None, minus=(), **k):
    """The body's own surface, d proud, where `region` passes through it. on: the part of the body under it: f, r, m(iddle), g(lasshouse)."""
    part = (lambda q: green(q, c)) if on == "g" else (lambda q: lower(q, c, on))
    kids = [part(d), {**region, "mode": "intersect"}]
    if inner is not None: kids.append({**part(inner), "mode": "sub"})
    kids += [{**m, "mode": "sub"} for m in minus]
    return grp(n, kids, **k)

# window outlines (z, y), counter-clockwise with z to the right
W_F = [(-.235, 1.016), (.80, 1.0), (.26, 1.405), (-.235, 1.423)]
W_R = [(-1.27, 1.065), (-.345, 1.027), (-.345, 1.423), (-.86, 1.389)]
W_S = [(-.70, 1.0), (.70, 1.0), (.57, 1.421), (-.57, 1.421)]
W_B = [(-.66, 1.092), (.66, 1.092), (.53, 1.405), (-.53, 1.405)]
def windows(d, c, n="windows", **k):
    return grp(n, [poly("front_side", W_F, "zy", c, d), poly("rear_side", W_R, "zy", c, d),
                   poly("windscreen", W_S, "xy", c, d, depth=(.12, 1.4)), poly("rear_screen", W_B, "xy", c, d, depth=(-2.0, -.9))], **k)

DOOR = [(-.255, 0.355), (.905, 0.355), (.945, 0.99), (.29, 1.461), (-.255, 1.467)]
def door_poly(d, c, sx, hinge=0.):
    pts = [(z+(hinge if z > .5 else 0), y) for z, y in DOOR]
    return poly("outline", pts, "zy", c, d, x=(.55, 1.3) if sx > 0 else (-1.3, -.55))

HEAD = [(.385, .595), (.73, .60), (.90, .715), (.66, .73), (.43, .695)]
GRILLE = [(-.27, .575), (.27, .575), (.345, .70), (-.345, .70)]
INTAKE = [(-.46, .335), (.46, .335), (.53, .47), (-.53, .47)]
FOG = [(.585, .37), (.78, .385), (.80, .47), (.62, .465)]
TAIL = [(.615, .765), (.93, .775), (.93, .935), (.66, .925)]
def mx(pts): return [(-x, y) for x, y in pts][::-1]
FRONT, REAR = (1.6, 2.5), (-2.5, -1.75)

def wheel(x, z, i):
    sx = 1 if x > 0 else -1
    prof = [[.208, -.112], [.262, -.111], [.298, -.102], [.318, -.078], [.322, -.04], [.322, .04], [.318, .078], [.298, .102], [.262, .111], [.208, .112]]
    tyre = [lathe("tyre", [x, WR, z], prof, TYRE, rotate=[0, 0, 90]), cyl("bore", [x, WR, z], .214, .4, BLACK, axis="x", mode="sub")]
    tyre += [grp(f"tread{j}", [cyl("o", [0, 0, 0], .36, .011, BLACK, axis="x"), cyl("i", [0, 0, 0], .312, .1, BLACK, axis="x", mode="sub")], at=P(x+dx, WR, z), mode="sub") for j, dx in enumerate((-.042, 0, .042))]
    tyre.append(grp("wall_ring", [cyl("o", [0, 0, 0], .262, .02, BLACK, axis="x"), cyl("i", [0, 0, 0], .252, .1, BLACK, axis="x", mode="sub")], at=P(x+sx*.112, WR, z), mode="sub"))
    face = x+sx*.078
    s = [cyl("barrel", P(x, WR, z), .218, .19, SILVER, axis="x", round=.04),
         cyl("dish", P(x+sx*.125, WR, z), .192, .17, "#3a3f46", axis="x", mode="sub"),
         cyl("dish_in", P(x-sx*.12, WR, z), .17, .14, "#2c3036", axis="x", mode="sub"),
         cyl("brake_disc", P(x+sx*.042, WR, z), .14, .022, SILVER_D, axis="x")]
    spokes = []
    for k in range(5):
        a = 72*k+18
        for off in (-9.5, 9.5):
            b = math.radians(a+off*.95)
            spokes.append(rod(f"spoke{k}{'ab'[off > 0]}", (x+sx*.072, WR+.045*math.cos(math.radians(a+off*.2)), z+.045*math.sin(math.radians(a+off*.2))), (face-sx*.004, WR+.20*math.cos(b), z+.20*math.sin(b)), .0165, SILVER, rd=.5, blend=.006))
    s += spokes
    s += [grp("lip", [cyl("o", [0, 0, 0], .222, .03, SILVER, axis="x", round=.3), cyl("i", [0, 0, 0], .192, .1, SILVER, axis="x", mode="sub")], at=P(x+sx*.085, WR, z)),
          cyl("hub", P(x+sx*.066, WR, z), .068, .048, SILVER, axis="x", round=.25)]
    s += [cyl(f"nut{k}", P(x+sx*.09, WR+.043*math.cos(math.radians(72*k+54)), z+.043*math.sin(math.radians(72*k+54))), .0095, .014, DARK, axis="x", round=.3) for k in range(5)]
    s.append(cyl("cap", P(x+sx*.092, WR, z), .022, .018, SILVER_D, axis="x", round=.6))
    return tyre, s

def car():
    Y = dict(mirror="x")
    st = [body(0, BLUE, "shell")]
    st += [cyl(f"arch{i}", P(.93, WR, z), .388, .70, BLACK, axis="x", mode="sub", blend=.01, mirror="x") for i, z in enumerate(ZW)]
    st.append(grp("hollows", [body(-.048, DARK), grp("rooms", [span("room", -1, 1, .42, 1.7, -1.22, .98, DARK), span("boot", -.70, .70, .60, 1.2, -2.12, -1.60, DARK)], mode="intersect")], mode="sub"))
    st.append(windows(0, BLACK, mode="sub"))
    st.append(grp("leaf_holes", [grp("leaves", [door_poly(.006, DARK, 1), span("boot_cut", 0, .606, .80, 1.4, -2.5, -1.62, DARK)]), body(-.047, DARK, "keep", mode="sub")], mode="sub", mirror="x"))
    # lamp and grille recesses: one side, mirrored, one inner copy per end
    half_ = lambda pts: [(max(0, x), y) for x, y in pts]
    st.append(grp("front_recesses", [grp("holes", [poly("head", HEAD, "xy", BLACK, depth=FRONT), poly("grille", GRILLE, "xy", BLACK, depth=FRONT), poly("intake", INTAKE, "xy", BLACK, depth=FRONT), poly("fog", FOG, "xy", BLACK, depth=FRONT)]),
                                      {**lower(-.036, BLACK, "f"), "mode": "sub"}], mode="sub", mirror="x"))
    st.append(grp("tail_recess", [poly("tail", TAIL, "xy", BLACK, depth=REAR), {**lower(-.028, BLACK, "r"), "mode": "sub"}], mode="sub", mirror="x"))
    # panel joints
    rear_door = [(-.90, .355), (-.262, .355), (-.262, 1.455), (-.90, 1.43), (-1.30, 1.06), (-1.19, .80)]
    st.append(grp("rear_door_joint", [poly("upper", [(-1.25, 0.79), (-.262, 0.79), (-.262, 1.459), (-.95, 1.432), (-1.36, 1.022)], "zy", BLUE_D),
                                      poly("middle", [(-1.25, 0.8), (-.95, 0.63), (-.262, 0.63), (-.262, 0.8)], "zy", BLUE_D),
                                      poly("low", [(-.87, 0.355), (-.262, 0.355), (-.262, 0.64), (-.96, 0.64)], "zy", BLUE_D)], mode="seam", blend=.019, chamfer=True))
    st.append(span("hood_joint", -.68, .68, .5, 1.3, 1.03, 2.13, BLUE_D, mode="seam", blend=.011, chamfer=True))
    st.append(span("front_bumper_joint", -1.2, 1.2, .0, .525, 1.80, 3, BLUE_D, mode="seam", blend=.011, chamfer=True))
    st.append(span("rear_bumper_joint", -1.2, 1.2, .0, .60, -3, -1.80, BLUE_D, mode="seam", blend=.011, chamfer=True))
    st.append(cyl("fuel_flap", P(.9, .86, -1.52), .072, .3, BLUE_D, axis="x", mode="seam", blend=.009, chamfer=True))
    # arch lips and sill
    for i, z in enumerate(ZW):
        ring_ = grp("ring", [cyl("o", P(.9, WR, z), .432, .62, BLUE, axis="x"), cyl("i", P(.9, WR, z), .386, 1, BLUE, axis="x", mode="sub"), span("up", .6, 1.3, .30, 1.2, z-.6, z+.6, BLUE, mode="intersect")])
        st.append(skin(f"lip{i}", .013, BLUE, ring_, "m", mirror="x", blend=.006))
    st.append(span("sill", .74, .898, .235, .34, ZW[1]+.40, ZW[0]-.40, BLUE_D, round=.35, **Y))
    # grille surround, chrome
    st.append(skin("grille_frame", .009, SILVER, poly("o", GRILLE, "xy", SILVER, .022, depth=FRONT), inner=-.03, minus=[poly("i", GRILLE, "xy", SILVER, -.002, depth=FRONT)]))
    # interior
    seat = lambda n, x, z, w: grp(n, [span("cushion", x-w, x+w, .41, .56, z-.20, z+.25, SEAT, round=.35), box("backrest", P(x, .78, z-.24), P(2*w, .54, .13), SEAT, rotate=[-13, 0, 0], round=.45),
                                      box("insert", P(x, .80, z-.175), P(1.2*w, .40, .03), SEAT_L, rotate=[-13, 0, 0], round=.4), rod("neck", (x, 1.0, z-.295), (x, 1.11, z-.32), .022, SILVER_D), box("headrest", P(x, 1.15, z-.325), [.22, .15, .10], SEAT, rotate=[-8, 0, 0], round=.6)])
    st += [seat("seat_l", .37, -.04, .24), seat("seat_r", -.37, -.04, .24),
           grp("bench", [span("cushion", -.70, .70, .41, .60, -1.03, -.66, SEAT, round=.35), box("back", P(0, .80, -1.09), [1.42, .50, .16], SEAT, rotate=[-17, 0, 0], round=.4),
                         box("head", P(.40, 1.08, -1.17), [.24, .13, .09], SEAT, round=.6, mirror="x"), box("shelf", P(0, 1.0, -1.34), [1.45, .05, .34], DARK, round=.2)]),
           span("dashboard", -.78, .78, .76, .985, .70, 1.0, DARK, round=.35), span("binnacle", .22, .52, .93, 1.045, .70, .86, BLACK, round=.6), span("screen", -.13, .13, .91, 1.07, .70, .74, BLACK, round=.25),
           span("console", -.11, .11, .41, .66, -.30, .80, DARK, round=.3), rod("gear", (0, .62, .25), (0, .76, .22), .018, SILVER_D), ball("knob", [0, .77, .22], .055, BLACK),
           grp("steering", [cyl("o", [0, 0, 0], .175, .04, BLACK, axis="z", round=.7), cyl("i", [0, 0, 0], .138, .2, BLACK, axis="z", mode="sub", blend=.012),
                            box("spoke", [0, 0, 0], [.30, .032, .025], BLACK), box("spoke_low", [0, -.075, 0], [.035, .15, .025], BLACK), cyl("boss", [0, 0, 0], .055, .045, DARK, axis="z", round=.4)], at=[.37, .945, .58], rotate=[18, 0, 0]),
           rod("column", (.37, .945, .58), (.37, .86, .76), .03, BLACK), span("mirror_inner", -.10, .10, 1.346, 1.416, .26, .30, BLACK, round=.5), rod("mirror_stalk", (0, 1.4, .28), (0, 1.464, .25), .012, BLACK)]
    # plates, underside
    st += [skin("plate_front", .016, "#eef0ea", span("p", -.235, .235, .478, .558, 1.8, 2.5, "#eef0ea", round=.2)),
           skin("plate_rear", .012, "#eef0ea", span("p", -.26, .26, .66, .78, -2.5, -1.9, "#eef0ea", round=.15), "r"),
           span("tray", -.50, .50, .19, .27, -.72, .86, "#2b2e33", round=.25), span("tunnel", -.12, .12, .165, .27, -.9, .9, "#202226", round=.4),
           span("engine_tray", -.55, .55, .18, .28, 1.62, 2.02, "#2b2e33", round=.3), span("tank", -.62, .62, .17, .28, -1.0, -.74, "#33373d", round=.35),
           span("rail", .52, .60, .185, .27, -.95, 1.0, BLACK, round=.3, **Y),
           rod("exhaust_pipe", (-.34, .20, .9), (-.34, .20, -1.62), .03, SILVER_D), span("muffler", -.58, -.14, .165, .30, -2.02, -1.58, "#6c737b", round=.7),
           rod("tailpipe", (-.44, .23, -1.9), (-.44, .285, -2.235), .042, SILVER, rd=.1), rod("pipe_bore", (-.44, .272, -2.16), (-.44, .296, -2.30), .028, BLACK, mode="sub")]
    for z in ZW:
        st += [rod(f"axle{z}", (-TX, WR, z), (TX, WR, z), .042, DARK), span(f"subframe{z}", -.45, .45, .20, .30, z-.09, z+.09, BLACK, round=.3)]
    st += [cyl("mount", P(.62, WR, z), .055, .09, DARK, axis="x", mirror="x") for z in ZW]
    # rear door handle and recess, antenna
    st += [span("handle_cup", .84, .95, .885, .955, -1.03, -.85, BLUE_D, round=.8, mode="sub", **Y), span("handle_rear", .842, .878, .906, .936, -1.02, -.87, SILVER, round=.8, **Y),
           ball("fin", [0, 1.445, -1.03], [.042, .085, .24], BLUE, rotate=[-24, 0, 0], blend=.03)]
    layers = {"Steel": st}
    for name, sx in (("Steel_door_l", 1), ("Steel_door_r", -1)):
        panel = grp("panel", [body(0, BLUE, end="m"), {**door_poly(0, BLUE, sx, .014), "mode": "intersect"}, body(-.048, DARK, "inner", end="m", mode="sub"),
                              windows(0, BLACK, mode="sub"), span("cup", *sorted((sx*.84, sx*.95)), .885, .955, -.19, -.01, BLUE_D, round=.8, mode="sub")])
        side_frame = skin("frame", .006, BLACK, poly("o", W_F, "zy", BLACK, .028, x=(.4, 1.2) if sx > 0 else (-1.2, -.4)), "g", inner=-.03, minus=[poly("i", W_F, "zy", BLACK, -.001)])
        layers[name] = [panel, side_frame,
                        span("handle", *sorted((sx*.842, sx*.880)), .906, .936, -.18, -.03, SILVER, round=.8),
                        rod("mirror_stalk", (sx*.80, 1.015, .755), (sx*.955, 1.055, .74), .026, BLACK),
                        grp("mirror", [box("housing", [0, 0, 0], [.20, .125, .13], BLUE, round=.75), box("face_cut", [0, 0, -.085], [.17, .095, .07], BLACK, mode="sub", round=.4),
                                       box("face", [0, 0, -.045], [.16, .086, .018], "#9fb6c8", round=.3), box("lamp", [0, -.008, .062], [.13, .016, .016], "#ff9d1f", round=.8)], at=[sx*1.015, 1.078, .74], rotate=[0, sx*-8, 0])]
    layers["Clear_glass"] = [grp("panes", [green(-.012, GLASS), {**green(-.030, GLASS), "mode": "sub"}, windows(.012, GLASS, mode="intersect")])]
    parts = {}
    for i, (x, z) in enumerate([(s*TX, z) for z in ZW for s in (1, -1)], 1):
        t, s = wheel(x, z, i); layers[f"Rubber_wheel_{i}"], layers[f"Steel_wheel_{i}"] = t, s
        parts[f"wheel_{i}"] = {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": P(x, WR, z), "axis": [1, 0, 0]}
    parts["door_l"] = {"layers": ["Steel_door_l"], "joint": "hinge", "pivot": [.89, .65, .91], "axis": [0, 1, 0]}
    parts["door_r"] = {"layers": ["Steel_door_r"], "joint": "hinge", "pivot": [-.89, .65, .91], "axis": [0, -1, 0]}
    # rubber: grille slats, intake, pillar trim, rear window frame, wipers, cowl
    ring2 = lambda n, pts, plane, g, **k: grp(n, [poly("o", pts, plane, BLACK, g, **k), poly("i", pts, plane, BLACK, -.001, **{**k, **({"depth": (k["depth"][0]-.1, k["depth"][1]+.1)} if "depth" in k else {})}, mode="sub")])
    bars = lambda n, pts, ys, t: grp(n, [poly("p", pts, "xy", BLACK, .004, depth=FRONT), grp("rows", [span(f"s{j}", -1, 1, y-t/2, y+t/2, 1.5, 2.6, BLACK) for j, y in enumerate(ys)], mode="intersect")])
    rb = [skin("bars", -.015, "#33373d", grp("o", [bars("grille", GRILLE, (.603, .638, .673), .016), bars("intake", INTAKE, (.375, .43), .02)]), inner=-.045, mirror="x"),
          skin("window_trim", .006, BLACK, grp("o", [ring2("rear", W_R, "zy", .028), ring2("screen", W_S, "xy", .032, depth=(.12, 1.4)), ring2("back", W_B, "xy", .032, depth=(-2.0, -.9)),
                                                    span("b_pillar", .5, 1.2, 1.005, 1.427, -.349, -.262, BLACK)]), "g", inner=-.03, mirror="x"),
          skin("cowl", .006, BLACK, span("o", 0, .70, .9, 1.2, .93, 1.035, BLACK, round=.3), "f", inner=-.03, mirror="x"),
          skin("lower_lip", .008, DARK, span("o", 0, .7, .1, .295, 1.8, 2.5, DARK), mirror="x"),
          skin("rear_valance", .008, DARK, span("o", 0, .72, .1, .42, -2.5, -1.8, DARK), "r", inner=-.04, mirror="x"),
          span("pipe_cup", -.51, -.37, .23, .34, -2.245, -2.18, BLACK, round=.8)]
    def wiper(n, a, b):
        zc, yc, rr = circ((1.04, .93), (.64, 1.265), (.16, 1.491))
        on = lambda x, y: (x, y, zc+math.sqrt(rr*rr-(y-yc)**2)+.004)
        return [rod(n+"_blade", on(*a), on(*b), .011, BLACK), rod(n+"_arm", on(a[0]+.02, a[1]-.05), on((a[0]+b[0])/2, (a[1]+b[1])/2), .008, BLACK)]
    rb += wiper("wiper_l", (.55, 1.025), (.06, 1.06))+wiper("wiper_r", (-.02, 1.025), (-.55, 1.06))
    layers["Rubber_bumper"] = rb
    lid = grp("lid", [body(0, BLUE, end="r"), span("clip", -.60, .60, .807, 1.4, -2.5, -1.608, BLUE, mode="intersect"), body(-.04, DARK, "inner", end="r", mode="sub")])
    layers["Steel_trunk"] = [lid, skin("boot_strip", .008, SILVER, span("o", -.33, .33, .815, .84, -2.5, -1.9, SILVER, round=.6), "r"), span("lip", -.55, .55, .975, 1.012, -2.19, -2.11, BLUE, round=.9)]
    parts["trunk"] = {"layers": ["Steel_trunk"], "joint": "hinge", "pivot": [0, 1.03, -1.62], "axis": [1, 0, 0]}
    disc = lambda n, x, y, r, c, **k: cyl(n, [x, y, 2.0], r, 1.0, c, axis="z", **k)
    spots = ((.57, .652, .042),)
    lens, red, white = "#e8f2fa", "#c4201f", "#f4efe8"
    lights = [skin("lens", -.012, lens, grp("o", [poly("head", HEAD, "xy", lens, -.008, depth=FRONT), disc("fog", .69, .425, .032, lens)]), mirror="x"),
              skin("rings", -.004, DARK, grp("o", [disc(f"o{j}", x, y, r+.008, DARK) for j, (x, y, r) in enumerate(spots)]+[disc(f"h{j}", x, y, r-.004, DARK, mode="sub") for j, (x, y, r) in enumerate(spots)]), mirror="x"),
              skin("projectors", 0, "#fffbe4", grp("o", [disc(f"p{j}", x, y, r-.006, "#fffbe4") for j, (x, y, r) in enumerate(spots)]), mirror="x"),
              skin("blink", -.004, "#ffab2a", grp("o", [poly("p", HEAD, "xy", "#ffab2a", -.012, depth=FRONT), span("e", .775, 1.0, .4, 1, 1.5, 2.6, "#ffab2a", mode="intersect")]), mirror="x"),
              skin("tail", -.004, red, poly("o", TAIL, "xy", red, -.008, depth=REAR), "r", mirror="x"),
              skin("tail_band", .002, white, grp("o", [poly("p", TAIL, "xy", white, -.02, depth=REAR), span("band", 0, 1.2, .815, .847, -2.6, -1.6, white, mode="intersect")]), "r", mirror="x"),
              skin("third_brake", .006, red, span("o", 0, .16, 1.416, 1.437, -1.7, -1.0, red), "g", inner=-.02, mirror="x")]
    layers["Plastic_lights"] = lights
    mats = {"Clear_glass": "clear_glass", "Plastic_lights": "plastic"}
    lt = {}
    for n in layers:
        m = mats.get(n, "rubber" if n.startswith("Rubber") else "steel"); lt[n] = {"material": m}
        if n in ("Steel",) or n.startswith("Steel_door") or n.startswith("Rubber_wheel"): lt[n]["hollow"] = True
        if n in ("Steel", "Steel_door_l", "Steel_door_r", "Steel_trunk"): lt[n]["finish"] = ["painted"]
    rough = {"clear_glass": (.08, .1), "rubber": (.8, 0), "plastic": (.2, 0), "steel": (.32, .25)}
    out = [L(n, s, *rough[lt[n]["material"]]) for n, s in layers.items()]
    about = ("Blue four-door family saloon. Mass: two bodies, lower and glasshouse, each the meeting of large curved cylinders (hood, deck, roof, screens, flanks, plan) with a flat leaning shoulder above the crease. "
             "Cut: round wheel arches with lips, hollow cabin and boot, glazed openings, lamp, grille and intake recesses, panel joints. Added: swept headlamps with projectors, chrome grille frame, mirrors, handles, wipers, "
             "five twin-spoke wheels with tread and brake discs, seats, dashboard, steering wheel, underside with exhaust. No badge, blank plates.")
    tg = tags("car", ["automobile", "auto", "sedan", "saloon"], lt, setting=["street"], parts=parts)
    return "vehicles/props/vehicles/car", about, tg, out

def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x
if __name__ == "__main__":
    for n in ("car",):
        path, about, tg, layers = car()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(ROOT/path/"candidates/c11.json", "w"), indent=1, default=float)
        print(path)
