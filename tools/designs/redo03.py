"""REDO03: everyday redo, car and labrador. Usage: python tools/designs/redo03.py [car] [dog]   (writes candidates/c11.json)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, rot, euler, frame
from beasts import Hide, lay, groove, front, side, over, look, muscle, foreleg, hindleg, Head, finish

def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def tags(is_, aka, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": "ground", "layers": layers, **k}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def span(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)

# ====================================================================== CAR
BLUE, BLUE_D, DARK, BLACK, GLASS = "#2f6fbe", "#24578f", "#33383f", "#1b1d21", "#4e6d86"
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
    if end == "f": top["children"] = top["children"][:1]; k = [top, k[1], *k[3:]]
    if end == "r": top["children"] = top["children"][1:]; k = [top, *k[2:]]
    if end == "m": return grp("lower", k)
    k += [grp("plan_nose", [cyl("n", P(0, .6, .035), r4(2.20+d), 3, c), span("b", -1.2, 1.2, -1, 2, -3, 1.2, c)], mode="intersect", blend=.11),
          grp("plan_tail", [cyl("t", P(0, .6, .365), r4(2.60+d), 3, c), span("a", -1.2, 1.2, -1, 2, -1.2, 3, c)], mode="intersect", blend=.11)]
    if end == "f": k.pop()
    if end == "r": k.pop(-2)
    return grp("lower", k)

def green(d, c):
    screen = [(1.04, .93), (.64, 1.245), (.16, 1.455)]; roof = [(.40, 1.425), (-.40, 1.492), (-1.10, 1.405)]; back = [(-.78, 1.47), (-1.31, 1.255), (-1.76, .99)]
    flank = [(.838, .95), (.745, 1.27), (.62, 1.49)]
    return grp("green", [span("house", -1, 1, .86, 1.7, -2.0-d, 1.3+d, c),
                         cx_("screen", screen, d, c, mode="intersect", blend=.09), cx_("roof", roof, d, c, mode="intersect", blend=.11), cx_("back", back, d, c, mode="intersect", blend=.09),
                         cz_("side_r", flank, d, c, 1, mode="intersect", blend=.07), cz_("side_l", flank, d, c, -1, mode="intersect", blend=.07)])

def body(d, c, n="body", **k):
    g = green(d, c); g["blend"] = .028
    return grp(n, [lower(d, c), g], **k)
def skin(n, d, c, region, on="f", inner=None, minus=(), **k):
    """The body's own surface, d proud, where `region` passes through it. on: the part of the body under it: f, r, m(iddle), g(lasshouse)."""
    part = (lambda q: green(q, c)) if on == "g" else (lambda q: lower(q, c, on))
    kids = [part(d), {**region, "mode": "intersect"}]
    if inner is not None: kids.append({**part(inner), "mode": "sub"})
    kids += [{**m, "mode": "sub"} for m in minus]
    return grp(n, kids, **k)

# window outlines (z, y), counter-clockwise with z to the right
W_F = [(-.235, 1.015), (.80, 1.0), (.26, 1.375), (-.235, 1.392)]
W_R = [(-1.27, 1.06), (-.345, 1.025), (-.345, 1.392), (-.86, 1.36)]
W_S = [(-.70, 1.0), (.70, 1.0), (.57, 1.39), (-.57, 1.39)]
W_B = [(-.66, 1.085), (.66, 1.085), (.53, 1.375), (-.53, 1.375)]
def windows(d, c, n="windows", **k):
    return grp(n, [poly("front_side", W_F, "zy", c, d), poly("rear_side", W_R, "zy", c, d),
                   poly("windscreen", W_S, "xy", c, d, depth=(.12, 1.4)), poly("rear_screen", W_B, "xy", c, d, depth=(-2.0, -.9))], **k)

DOOR = [(-.255, .355), (.905, .355), (.945, .99), (.29, 1.445), (-.255, 1.455)]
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
    st.append(grp("cabin_hollow", [body(-.048, DARK), span("room", -1, 1, .42, 1.7, -1.22, .98, DARK, mode="intersect")], mode="sub"))
    st.append(grp("boot_hollow", [body(-.045, DARK), span("boot", -.70, .70, .60, 1.2, -2.12, -1.60, DARK, mode="intersect")], mode="sub"))
    st.append(windows(0, BLACK, mode="sub"))
    for sx in (1, -1):
        st.append(grp(f"door_hole{sx}", [door_poly(.006, DARK, sx), body(-.05, DARK, "keep", mode="sub")], mode="sub"))
    st.append(grp("boot_hole", [span("cut", -.606, .606, .80, 1.4, -2.5, -1.62, DARK), body(-.04, DARK, "keep", mode="sub")], mode="sub"))
    # lamp and grille recesses
    recess = lambda n, pts, depth, rng: grp(n, [poly("o", pts, "xy", BLACK, depth=rng), {**lower(-depth, BLACK, "f" if rng is FRONT else "r"), "mode": "sub"}], mode="sub")
    st += [recess("head_r", HEAD, .035, FRONT), recess("head_l", mx(HEAD), .035, FRONT), recess("grille", GRILLE, .04, FRONT), recess("intake", INTAKE, .045, FRONT),
           recess("fog_r", FOG, .03, FRONT), recess("fog_l", mx(FOG), .03, FRONT), recess("tail_r", TAIL, .028, REAR), recess("tail_l", mx(TAIL), .028, REAR)]
    # panel joints
    rear_door = [(-.90, .355), (-.262, .355), (-.262, 1.455), (-.90, 1.43), (-1.30, 1.06), (-1.19, .80)]
    st.append(poly("rear_door_joint", [(-.93, .355), (-.262, .355), (-.262, 1.45), (-.95, 1.42), (-1.33, 1.04), (-1.18, .66)], "zy", BLUE_D, mode="seam", blend=.011, chamfer=True))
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
           rod("column", (.37, .945, .58), (.37, .86, .76), .03, BLACK), span("mirror_inner", -.10, .10, 1.32, 1.385, .26, .30, BLACK, round=.5), rod("mirror_stalk", (0, 1.37, .28), (0, 1.43, .25), .012, BLACK)]
    # plates, underside
    st += [skin("plate_front", .016, "#eef0ea", span("p", -.235, .235, .478, .558, 1.8, 2.5, "#eef0ea", round=.2)),
           skin("plate_rear", .012, "#eef0ea", span("p", -.26, .26, .66, .78, -2.5, -1.9, "#eef0ea", round=.15), "r"),
           span("tray", -.50, .50, .19, .27, -.72, .86, "#2b2e33", round=.25), span("tunnel", -.12, .12, .165, .27, -.9, .9, "#202226", round=.4),
           span("engine_tray", -.55, .55, .18, .28, 1.62, 2.02, "#2b2e33", round=.3), span("tank", -.62, .62, .17, .28, -1.0, -.74, "#33373d", round=.35),
           span("rail", .52, .60, .185, .27, -.95, 1.0, BLACK, round=.3, **Y),
           rod("exhaust_pipe", (-.34, .20, .9), (-.34, .20, -1.62), .03, SILVER_D), span("muffler", -.58, -.14, .165, .30, -2.02, -1.58, "#6c737b", round=.7),
           rod("tailpipe", (-.44, .23, -1.9), (-.44, .29, -2.27), .042, SILVER, rd=.1), rod("pipe_bore", (-.44, .278, -2.17), (-.44, .30, -2.33), .028, BLACK, mode="sub")]
    for z in ZW:
        st += [rod(f"axle{z}", (-TX, WR, z), (TX, WR, z), .042, DARK), span(f"subframe{z}", -.45, .45, .20, .30, z-.09, z+.09, BLACK, round=.3)]
    st += [cyl("mount", P(.62, WR, z), .055, .09, DARK, axis="x", mirror="x") for z in ZW]
    # rear door handle and recess, antenna
    st += [span("handle_cup", .84, .95, .885, .955, -1.03, -.85, BLUE_D, round=.8, mode="sub", **Y), span("handle_rear", .842, .878, .906, .936, -1.02, -.87, SILVER, round=.8, **Y),
           grp("fin", [span("f", -.022, .022, 1.455, 1.56, -1.14, -.92, BLUE, round=.5), box("slope", [0, 1.60, -.92], [.2, .12, .34], BLUE, rotate=[28, 0, 0], mode="sub")])]
    layers = {"Steel": st}
    for name, sx in (("Steel_door_l", 1), ("Steel_door_r", -1)):
        panel = grp("panel", [body(0, BLUE), {**door_poly(0, BLUE, sx, .014), "mode": "intersect"}, body(-.048, DARK, "inner", mode="sub"),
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
    slats = lambda n, pts, ys, d, c, t=.016: skin(n, d, c, grp("o", [poly("p", pts, "xy", c, .004, depth=FRONT), grp("bars", [span(f"s{j}", -1, 1, y-t/2, y+t/2, 1.5, 2.6, c) for j, y in enumerate(ys)], mode="intersect")]), inner=-.045)
    rb = [slats("grille_bars", GRILLE, (.603, .638, .673), -.014, "#3b4047"), slats("intake_bars", INTAKE, (.375, .43), -.016, "#2a2d32", .02),
          skin("b_pillar", .005, BLACK, span("o", .5, 1.2, 1.005, 1.395, -.349, -.262, BLACK), "g", inner=-.03, mirror="x"),
          skin("rear_frame", .006, BLACK, poly("o", W_R, "zy", BLACK, .028), "g", inner=-.03, minus=[poly("i", W_R, "zy", BLACK, -.001)]),
          skin("screen_frame", .006, BLACK, poly("o", W_S, "xy", BLACK, .032, depth=(.12, 1.4)), "g", inner=-.03, minus=[poly("i", W_S, "xy", BLACK, -.001, depth=(.1, 1.5))]),
          skin("back_frame", .006, BLACK, poly("o", W_B, "xy", BLACK, .032, depth=(-2.0, -.9)), "g", inner=-.03, minus=[poly("i", W_B, "xy", BLACK, -.001, depth=(-2.1, -.8))]),
          skin("cowl", .006, BLACK, span("o", -.70, .70, .9, 1.2, .93, 1.035, BLACK, round=.3), "f", inner=-.03),
          skin("lower_lip", .008, DARK, span("o", -.7, .7, .1, .295, 1.8, 2.5, DARK)),
          skin("rear_valance", .008, DARK, span("o", -.72, .72, .1, .42, -2.5, -1.8, DARK), "r", minus=[span("pipe_gap", -.51, -.37, .2, .36, -2.5, -1.9, BLACK, round=.6)])]
    F = Hide([])
    def wiper(n, a, b):
        zc, yc, rr = circ((1.04, .93), (.64, 1.245), (.16, 1.455))
        on = lambda x, y: (x, y, zc+math.sqrt(rr*rr-(y-yc)**2)+.004)
        return [rod(n+"_blade", on(*a), on(*b), .011, BLACK), rod(n+"_arm", on(a[0]+.02, a[1]-.05), on((a[0]+b[0])/2, (a[1]+b[1])/2), .008, BLACK)]
    rb += wiper("wiper_l", (.55, 1.025), (.06, 1.06))+wiper("wiper_r", (-.02, 1.025), (-.55, 1.06))
    layers["Rubber_bumper"] = rb
    lid = grp("lid", [body(0, BLUE), span("clip", -.60, .60, .807, 1.4, -2.5, -1.608, BLUE, mode="intersect"), body(-.04, DARK, "inner", mode="sub")])
    layers["Steel_trunk"] = [lid, skin("boot_strip", .008, SILVER, span("o", -.33, .33, .815, .84, -2.5, -1.9, SILVER, round=.6), "r"), span("lip", -.56, .56, 1.0, 1.035, -2.19, -2.12, BLUE_D, round=.7)]
    parts["trunk"] = {"layers": ["Steel_trunk"], "joint": "hinge", "pivot": [0, 1.03, -1.62], "axis": [1, 0, 0]}
    lights = []
    for sg in (1, -1):
        hp, tp, fp = (HEAD, TAIL, FOG) if sg > 0 else (mx(HEAD), mx(TAIL), mx(FOG))
        lights.append(skin(f"head{sg}", -.012, "#d3e2ee", poly("o", hp, "xy", "#d3e2ee", -.008, depth=FRONT)))
        for j, (x, y, r) in enumerate(((.565, .652, .034), (.695, .665, .038))):
            lights.append(skin(f"ring{sg}{j}", -.004, DARK, cyl("o", [sg*x, y, 2.0], r+.008, 1.0, DARK, axis="z"), minus=[cyl("h", [sg*x, y, 2.0], r-.004, 1.2, DARK, axis="z")]))
            lights.append(skin(f"projector{sg}{j}", 0, "#fffbe4", cyl("o", [sg*x, y, 2.0], r-.006, 1.0, "#fffbe4", axis="z")))
        lights.append(skin(f"blink{sg}", -.004, "#ffab2a", grp("o", [poly("p", hp, "xy", "#ffab2a", -.012, depth=FRONT), span("e", *sorted((sg*.775, sg*1.0)), .4, 1, 1.5, 2.6, "#ffab2a", mode="intersect")])))
        lights.append(skin(f"fog{sg}", -.012, "#c9d6df", cyl("o", [sg*.69, .425, 2.0], .032, 1.0, "#c9d6df", axis="z")))
        lights.append(skin(f"tail{sg}", -.004, "#c4201f", poly("o", tp, "xy", "#c4201f", -.008, depth=REAR), "r"))
        lights.append(skin(f"tail_band{sg}", .002, "#f4efe8", grp("o", [poly("p", tp, "xy", "#f4efe8", -.02, depth=REAR), span("band", -1.2, 1.2, .815, .847, -2.6, -1.6, "#f4efe8", mode="intersect")]), "r"))
    lights.append(skin("third_brake", .006, "#c4201f", span("o", -.16, .16, 1.385, 1.405, -1.7, -1.0, "#c4201f"), "g", inner=-.02))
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

# ====================================================================== LABRADOR
GOLD, CREAM, EAR, NOSE, PINK, LIP, CLAW = "#dfbd87", "#eed9b0", "#c99a5f", "#5a3c34", "#d9737f", "#4a2e28", "#7a6150"

def dog():
    C = GOLD
    core = [spl("barrel", [(0, .425, .185, .112), (0, .410, .085, .147), (0, .425, -.045, .132), (0, .462, -.165, .104), (0, .468, -.255, .108)], C),
            spl("topline", [(0, .505, .16, .066), (0, .515, .04, .062), (0, .505, -.11, .062), (0, .515, -.23, .068), (0, .490, -.305, .060)], C, .05),
            ball("brisket", [0, .375, .165], [.205, .22, .23], C, blend=.05), ball("forechest", [0, .435, .245], [.19, .19, .14], C, blend=.05),
            ball("croup", [0, .485, -.27], [.21, .17, .19], C, blend=.05)]
    neck = [spl("neck", [(0, .455, .17, .112), (0, .555, .245, .088), (0, .645, .285, .072), (0, .695, .300, .066)], C, .055),
            spl("throat", [(0, .44, .265, .062), (0, .545, .300, .055), (0, .625, .345, .040)], C, .045),
            spl("nape", [(0, .545, .13, .05), (0, .640, .215, .046), (0, .715, .265, .045)], C, .04)]
    coat, claws, legs = [], [], {}
    paw = dict(w=.088, l=.108, h=.052, toes=4, claw=.003, turn=5, horn=CLAW)
    for n, sg, dz in (("fl", 1, .02), ("fr", -1, -.02)):
        J = dict(top=(sg*.062, .535, .125), sho=(sg*.100, .425, .230), elb=(sg*.102, .295, .135+dz*.3), wri=(sg*.095, .115, .165+dz), foot=(sg*.098, 0, .188+dz))
        a, b = foreleg(n, J, .050, C, C, paw=dict(paw), blend=.035); coat += a; claws += b
    for n, sg, dz in (("hl", 1, -.035), ("hr", -1, .045)):
        J = dict(hip=(sg*.070, .505, -.225), but=(sg*.058, .455, -.315), sti=(sg*.116, .295, -.175+dz*.3), hock=(sg*.100, .165, -.335+dz*.8), foot=(sg*.103, 0, -.300+dz))
        a, b = hindleg(n, J, .049, C, C, paw=dict(paw, w=.082, l=.10), blend=.038); coat += a; claws += b
    tail = [spl("tail", [(0, .490, -.30, .062), (0, .505, -.385, .055), (0, .535, -.465, .044), (0, .585, -.525, .033), (0, .640, -.560, .023), (0, .678, -.570, .013)], C, .032)]
    # ---------------- head
    h = Head(C); at, ro, ln = (0, .700, .250), (7, 16, -4), .272
    h.mass(ball("skull", [0, .045, .25], [.60, .54, .56], C), ball("occiput", [0, .02, .12], [.44, .46, .34], C, blend=.07),
           ball("cheek", [.150, -.085, .30], [.29, .34, .38], C, blend=.07, mirror="x"),
           box("muzzle", [0, -.075, .72], [.355, .295, .45], C, round=.68, blend=.11),
           spl("bridge", [(0, .085, .45, .075), (0, .030, .62, .080), (0, .012, .82, .070)], C, .07),
           ball("brow", [.125, .165, .46], [.19, .13, .17], C, blend=.055, mirror="x"),
           ball("flews", [.092, -.150, .755], [.180, .175, .330], CREAM, blend=.04, mirror="x"),
           spl("chin", [(0, -.210, .28, .115), (0, -.300, .50, .080), (0, -.322, .66, .062), (0, -.322, .745, .048)], CREAM, .05))
    h.coat.append(grp("gape", [spl("gape", [(0, -.215, .40, .050), (0, -.238, .62, .072), (0, -.242, .84, .085)], LIP),
                               box("slot", [0, -.245, .74], [.46, .082, .44], LIP, round=.6, rotate=[4, 0, 0], blend=.02)], mode="sub", blend=.014))
    h.F = Hide(h.coat)
    h.line("stop", [(0, .215), (0, .275), (0, .33)], .016, "#cfa970", view=lambda x, y: front(x, y), deep=.012, mirror=None)
    h.eye((.140, .072, .50), 27, .064, .042, 6, iris="#4a2a14", lid="#d3ab74", rim="#3a2418", el=4, brow=.45, pupil=(.55, .55), iris_r=1.15, bulge=.40)
    # drop ears: a flat rounded triangle hanging beside the cheek
    h.coat.append(grp("ear", [ball("root", [.0, -.02, .0], [.105, .17, .27], EAR), ball("flap", [.025, -.135, .025], [.072, .30, .265], EAR, blend=.07),
                              ball("tip", [.030, -.270, .075], [.058, .15, .130], EAR, blend=.07),
                              ball("hollow", [-.040, -.15, .03], [.06, .28, .17], "#b7894f", mode="sub", blend=.02)], at=[.292, .150, .235], rotate=[-12, -14, 13], mirror="x", blend=.022))
    hd = h.place(at, ro, ln, .03)
    T = dict(at=R(at), rotate=list(ro), size=ln)
    nose = grp("Nose", [ball("nose", [0, -.022, .945], [.190, .135, .125], NOSE), ball("nose_top", [0, .005, .925], [.165, .085, .12], NOSE, blend=.03),
                        ball("nostril", [.056, -.022, 1.000], [.050, .040, .060], "#1d1210", mode="sub", blend=.008, mirror="x", rotate=[0, 25, 25]),
                        box("philtrum", [0, -.085, 1.01], [.012, .085, .05], "#1d1210", mode="sub", blend=.006)], **T)
    tongue = grp("Tongue", [spl("tongue", [(0, -.262, .44, .040), (0, -.272, .64, .048), (0, -.285, .76, .050), (0, -.335, .835, .036)], PINK),
                            spl("middle", [(0, -.224, .60, .008), (0, -.236, .76, .008), (0, -.295, .86, .008)], "#b4505e", .004, mode="sub")], **T)
    lips = grp("Lips", [spl("lip", [(.035, -.200, .925, .016), (.110, -.212, .860, .015), (.155, -.215, .720, .014), (.150, -.200, .580, .014), (.135, -.180, .470, .011)], LIP, 0, mirror="x")], **T)
    body_shapes = [*core, *neck, *coat, *tail]
    F = Hide(body_shapes)
    cuts = [groove("chest_line", F, front, [(0, .325), (0, .39), (0, .455)], .010, "#d6b47e", .004)]
    for sg in (1, -1):
        v = side(sg)
        cuts += [groove(f"shoulder{sg}", F, v, [(.215, .50), (.135, .415), (.095, .33)], .012, "#d6b47e", .0035),
                 groove(f"thigh{sg}", F, v, [(-.125, .475), (-.135, .395), (-.185, .325)], .012, "#d6b47e", .0035),
                 groove(f"ham{sg}", F, v, [(-.315, .39), (-.29, .315), (-.315, .245)], .010, "#d6b47e", .003)]
    meat = [dict(x) for x in core]+[spl("neck", [(0, .455, .17, .085), (0, .555, .245, .062), (0, .66, .29, .045)], C, .05)]
    for sg in (1, -1):
        meat += [spl(f"fore{sg}", [(sg*.080, .40, .17, .034), (sg*.098, .29, .14, .018), (sg*.096, .22, .15, .010)], C, .02),
                 spl(f"thigh{sg}", [(sg*.070, .46, -.24, .048), (sg*.095, .34, -.20, .024), (sg*.092, .30, -.22, .012)], C, .02)]
    from he04 import inflate
    flesh = inflate(core, -.022, "#a8443c")+inflate(meat[len(core):], 0, "#a8443c")
    fur = [grp("coat", [*body_shapes, *cuts, *hd["coat"]])]
    skin_ = [nose, tongue, lips, *claws]
    out = [L("Meat", flesh, .6), L("Fur_golden", fur, .85), L("Skin_nose", skin_, .45), L("Obsidian_eyes", hd["eyes"], .1)]
    lt = {"Meat": {"material": "meat"}, "Fur_golden": {"material": "fur", "hollow": True}, "Skin_nose": {"material": "skin"}, "Obsidian_eyes": {"material": "obsidian"}}
    about = ("Standing Labrador, friendly, looking a little to one side. Mass: deep chest, tucked belly and round croup, blended muscles over real joints (elbows, stifles, hocks), thick neck, broad skull with a clear stop and square muzzle. "
             "Cut: open mouth, eye sockets, a few muscle lines, ear hollows. Added: flat drop ears, dark nose with nostrils, tongue, lips, paws with four toes and claws, thick otter tail curving up.")
    tg = tags("dog", ["puppy", "labrador", "retriever", "golden retriever", "doggy", "hound", "pup"], lt, setting=["home", "garden"])
    return "everyday/props/animals/dog_labrador", about, tg, finish(out)

def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x
if __name__ == "__main__":
    for n in sys.argv[1:] or ("car", "dog"):
        path, about, tg, layers = {"car": car, "dog": dog}[n]()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(ROOT/path/"candidates/c11.json", "w"), indent=1, default=float)
        print(path)
