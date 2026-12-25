"""REDO19: everyday redo. Usage: python tools/designs/redo19.py [type ...]   (writes candidates/c02.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
import redo03
from redo03 import P, r4, rod, span, circ, cx_

def poly(n, pts, plane, c, d=0., x=(-1.3, 1.3), depth=None, B=30, **k):
    """redo03.poly with half-planes wide enough for big shapes: a convex prism, points counter-clockwise."""
    lo0, hi0 = min(p[0] for p in pts)-.5, max(p[0] for p in pts)+.5; lo1, hi1 = min(p[1] for p in pts)-.5, max(p[1] for p in pts)+.5
    kids = [span("stock", x[0], x[1], lo1, hi1, lo0, hi0, c) if plane == "zy" else span("stock", lo0, hi0, lo1, hi1, depth[0], depth[1], c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        du, dv = b[0]-a[0], b[1]-a[1]; l = math.hypot(du, dv); nu, nv = -dv/l, du/l
        u, v = (a[0]+b[0])/2+nu*(B/2-d), (a[1]+b[1])/2+nv*(B/2-d)
        if plane == "zy": kids.append(box(f"edge{i}", P(0, v, u), [B, B, B], c, rotate=[r4(math.degrees(math.atan2(-nv, nu))), 0, 0], mode="intersect"))
        else: kids.append(box(f"edge{i}", P(u, v, 0), [B, B, B], c, rotate=[0, 0, r4(math.degrees(math.atan2(nv, nu)))], mode="intersect"))
    return grp(n, kids, **k)

FUN = {}
def design(path):
    def f(fn): FUN[path.split("/")[-1]] = (path, fn); return fn
    return f
def meta_tags(path): return json.load(open(ROOT/path/"meta.json", encoding="utf-8"))["tags"]
def spl(n, pts, c, **k): return {"name": n, "points": [P(*p) for p in pts], "color": c, "blend": 0, "curvature": 1, **k}
def disc(n, at, r, h, c, axis="y", **k): return cyl(n, P(*at), r4(r), r4(h), c, axis=axis, **k)

# ====================================================================== BLIMP
HULL = [(0, -10.0), (.55, -9.75), (1.05, -8.9), (1.65, -7.6), (2.3, -6.0), (2.85, -4.2), (3.2, -2.3), (3.4, -.2), (3.42, 1.6), (3.3, 3.6), (3.05, 5.4), (2.65, 7.0), (2.1, 8.4), (1.45, 9.5), (.75, 10.2), (0, 10.5)]
def hull_r(z):
    for (r0, z0), (r1, z1) in zip(HULL, HULL[1:]):
        if z0 <= z <= z1: return r0+(r1-r0)*(z-z0)/(z1-z0)
    return 0

@design("vehicles/props/vehicles/blimp")
def blimp():
    SIL, SIL_D, BLUE, YEL, YEL_D, RED, RED_D, GREY, DARK, GLASS = "#cdd3d9", "#8d959f", "#2465b8", "#f2bd1d", "#b98a0c", "#c23b30", "#7e231d", "#9aa1a9", "#30343a", "#7fb0cc"
    Y0 = 5.5
    def hull(d, c, n="hull"):
        return lathe(n, [0, 0, 0], [[r4(max(0, r+d) if r else 0), r4(z+(d if i == len(HULL)-1 else -d if i == 0 else 0))] for i, (r, z) in enumerate(HULL)], c, rotate=[90, 0, 0])
    def zclip(z0, z1, c): return span("clip", -5, 5, -5, 5, z0, z1, c, mode="intersect")
    cloth = [hull(0, SIL, "envelope"),
             grp("gores", [box("gore", [0, 0, 0], [.09, 9, 30], SIL_D)], repeat=rad(8, 0, "z"), mode="seam", blend=.07),
             box("girth", [0, 0, -.9], [9, 9, 9.4], SIL_D, mode="seam", blend=.05),
             grp("band", [hull(.035, BLUE), zclip(-1.7, 1.2, BLUE)]),
             grp("band_line", [hull(.035, BLUE), zclip(1.5, 1.8, BLUE)])]
    # fins: built upward (rudder), turned round the axis; hinge line between fin and rudder
    FIN = [(-8.7, .55), (-4.4, 1.9), (-7.5, 4.15), (-9.35, 4.15)]
    RUD = [(-10.15, .75), (-8.68, .75), (-9.33, 4.15), (-10.75, 4.15)]
    def fin(n, ang):
        return grp(n, [poly("fin", FIN, "zy", YEL, 0, x=(-.13, .13)),
                       rod("lead", (0, 1.9, -4.4), (0, 4.15, -7.5), .15, YEL_D, rd=1),
                       rod("tip", (0, 4.15, -7.45), (0, 4.15, -9.35), .15, YEL_D, rd=1),
                       grp("ribs", [box("rib", [0, 0, 0], [.34, .05, 6], YEL_D)], at=[0, 2.6, -7.2], repeat=lin(1, 3, 1, 0, .7, 0), mode="seam", blend=.04)], rotate=[0, 0, ang])
    def rudder(n, ang):
        return grp(n, [poly("flap", RUD, "zy", YEL, 0, x=(-.10, .10)),
                       rod("edge", (0, .75, -10.14), (0, 4.15, -10.74), .11, YEL_D, rd=1),
                       grp("ribs", [box("rib", [0, 0, 0], [.34, .05, 6], YEL_D)], at=[0, 2.6, -9.6], repeat=lin(1, 3, 1, 0, .7, 0), mode="seam", blend=.04),
                       grp("hinges", [box("strap", [0, 0, 0], [.27, .14, .30], DARK)], at=[0, 2.45, -9.01], repeat=lin(1, 3, 1, 0, 1.1, -.21))], rotate=[0, 0, ang])
    cloth += [fin("fin_top", 0), fin("fin_left", 90), fin("fin_bottom", 180), fin("fin_right", 270),
              grp("tail_cone", [hull(.06, YEL), zclip(-10.4, -9.2, YEL)])]
    # steel: nose cap and battens, gondola, engines
    steel = [grp("nose_cap", [hull(.06, GREY), zclip(9.45, 11, GREY)]),
             grp("battens", [hull(.075, SIL_D), grp("planes", [box("p", [0, 0, 0], [.13, 9, 30], SIL_D)], repeat=rad(8, 0, "z"), mode="intersect"), zclip(7.2, 9.6, SIL_D)]),
             disc("mooring", (0, 0, 10.65), .17, .5, DARK, "z", round=.4), ball("mooring_knob", [0, 0, 10.9], .3, GREY)]
    GB, GT = -4.75, -3.0      # gondola floor and top (the hull cuts the top to fit)
    def shell_(d, c, n):
        return grp(n, [span("b", -.98-d, .98+d, GB-d, GT, .3-d, 5.0+d, c, round=.5)])
    gond = grp("gondola", [shell_(0, RED, "shell"),
                           grp("chin", [span("cut", -2, 2, GB-.6, GB+.02, 4.35, 6.2, RED, rotate=[0, 0, 0])], mode="sub"),
                           hull(-.06, RED_D, "belly_fit") | {"mode": "sub"}])
    win = [box("wside", [.98, -4.02, 1.35], [.22, .52, .55], RED_D, mode="sub", round=.25, repeat=lin(1, 1, 3, 0, 0, .75), mirror="x"),
           box("wfront", [.40, -4.02, 5.0], [.62, .55, .24], RED_D, mode="sub", round=.2, mirror="x"),
           box("wrear", [0, -4.02, .3], [1.0, .45, .24], RED_D, mode="sub", round=.2),
           box("door_win", [.98, -3.98, 4.15], [.22, .55, .48], RED_D, mode="sub", round=.25, mirror="x")]
    steel += [gond, *win,
              grp("door", [box("leaf", [.98, -4.20, 4.15], [.3, 1.0, .74], RED_D, round=.2)], mirror="x", mode="seam", blend=.045),
              box("door_handle", [1.0, -4.35, 3.87], [.06, .06, .18], GREY, round=.4, mirror="x"),
              box("door_step", [1.03, -4.74, 4.15], [.22, .07, .6], DARK, round=.3, mirror="x"),
              box("waist", [0, -4.40, 2.0], [2.02, .10, 3.2], GREY, round=.3),
              box("keel", [0, GB, 2.4], [1.5, .12, 3.6], RED_D, round=.4),
              grp("saddle", [hull(.09, GREY), span("r", -1.25, 1.25, -5, -2.9, .15, 5.25, GREY, mode="intersect"), span("in", -1.02, 1.02, -5, -1, .34, 4.95, GREY, mode="sub")])]
    frames = []
    for i, z in enumerate((1.35, 2.1, 2.85)):
        frames.append(grp(f"frame{i}", [box("o", [.995, -4.02, z], [.05, .64, .67], GREY, round=.25), box("i", [.995, -4.02, z], [.3, .50, .53], GREY, mode="sub", round=.25)], mirror="x"))
    frames.append(grp("frame_front", [box("o", [.40, -4.02, 5.005], [.74, .67, .05], GREY, round=.2), box("i", [.40, -4.02, 5.0], [.58, .51, .3], GREY, mode="sub", round=.2)], mirror="x"))
    steel += frames
    # landing wheel
    steel += [rod("strut", (0, GB+.05, 2.4), (0, -5.15, 2.4), .11, GREY), box("fork", [.17, -5.02, 2.4], [.08, .36, .18], GREY, round=.3, mirror="x"),
              rod("axle", (-.22, -5.15, 2.4), (.22, -5.15, 2.4), .05, DARK),
              grp("tyre", [disc("t", (0, -5.15, 2.4), .35, .24, DARK, "x", round=.6), disc("h", (0, -5.15, 2.4), .15, .26, GREY, "x", round=.3)])]
    # engines
    EX, EY, EZ = 1.95, -4.15, 1.75
    nac = grp("engine", [disc("cowl", (EX, EY, EZ), .36, 1.15, GREY, "z", round=.45), disc("tail", (EX, EY, EZ-.6), .24, .45, SIL_D, "z", round=.8),
                         disc("band", (EX, EY, EZ+.35), .375, .14, BLUE, "z", round=.1), disc("intake", (EX, EY, EZ+.56), .24, .1, DARK, "z", mode="sub"),
                         disc("shaft", (EX, EY, EZ+.62), .07, .34, DARK, "z"),
                         box("strut_lo", [1.35, EY, EZ], [.95, .12, .42], GREY, round=.5),
                         rod("strut_up", (EX-.05, EY+.25, EZ), (1.55, -2.95, EZ), .07, SIL_D),
                         rod("stack", (EX+.1, EY-.3, EZ-.15), (EX+.12, EY-.45, EZ-.55), .06, DARK)], mirror="x")
    steel.append(nac)
    glass = [box("g_side", [.89, -4.02, 1.35], [.07, .54, .57], GLASS, round=.2, repeat=lin(1, 1, 3, 0, 0, .75), mirror="x"),
             box("g_front", [.40, -4.02, 4.91], [.64, .57, .07], GLASS, round=.2, mirror="x"),
             box("g_rear", [0, -4.02, .39], [1.02, .47, .07], GLASS, round=.2),
             box("g_door", [.89, -3.98, 4.15], [.07, .57, .50], GLASS, round=.2, mirror="x")]
    layers = {"Cloth": cloth, "Steel": steel, "Clear_glass": glass}
    tg = meta_tags("vehicles/props/vehicles/blimp"); parts = {}
    for name, ang, joint_axis, pv in (("rudder_top", 0, (0, .98, -.2), (0, 2.45, -9.0)), ("rudder_bottom", 180, (0, -.98, -.2), (0, -2.45, -9.0)),
                                      ("elevator_left", 90, (-.98, 0, -.2), (-2.45, 0, -9.0)), ("elevator_right", 270, (.98, 0, -.2), (2.45, 0, -9.0))):
        layers["Cloth_"+name] = [rudder(name, ang)]
        parts[name] = {"layers": ["Cloth_"+name], "joint": "hinge", "pivot": P(pv[0], pv[1]+Y0, pv[2]), "axis": list(joint_axis)}
    for name, sx in (("propeller_left", 1), ("propeller_right", -1)):
        z = EZ+.76
        layers["Steel_"+name] = [grp("prop", [grp("blade", [box("b", [0, .48, 0], [.19, .78, .055], DARK, round=.8, rotate=[0, 28, 0]), box("tipm", [0, .80, 0], [.20, .1, .07], YEL, round=.6, rotate=[0, 28, 0])], repeat=rad(3, 0, "z")),
                                              disc("hub", (0, 0, 0), .14, .16, GREY, "z", round=.3), ball("spinner", [0, 0, .1], [.22, .22, .3], RED)], at=P(sx*EX, EY, z))]
        parts[name] = {"layers": ["Steel_"+name], "joint": "spin", "pivot": P(sx*EX, EY+Y0, z), "axis": [0, 0, 1]}
    lt = {n: ({"material": "cloth", "hollow": True} if n == "Cloth" else {"material": "cloth"} if n.startswith("Cloth") else {"material": "steel", "finish": ["painted"]} if n.startswith("Steel") else {"material": "clear_glass"}) for n in layers}
    lt["Steel"]["hollow"] = True
    tg["layers"] = lt; tg["parts"] = parts
    rough = {"Cl": (.55, .1), "St": (.4, .2)}
    out = [L(n, [grp("at", s, at=[0, Y0, 0])], *((.08, .1) if n == "Clear_glass" else rough[n[:2]])) for n, s in layers.items()]
    return ("Silver airship about 21 m long. Mass: one lathe envelope. Cut: eight long gore seams and a girth seam. Added: raised blue band, nose cap with battens and mooring knob, four yellow fins with hinged rudders and elevators, "
            "red gondola fitted to the belly with set-in windows, door and saddle frame, two engines on brackets with turning propellers, landing wheel."), tg, out

# ====================================================================== LIMOUSINE
@design("vehicles/props/vehicles/limousine")
def limousine():
    BODY, BODY_D, DARK, BLACK, GLASS = "#23283a", "#10131d", "#2b2e36", "#111317", "#53728a"
    CHR, CHR_D, SEAT, SEAT_L = "#d7dce2", "#98a0aa", "#b5a488", "#cdbfa6"
    ZW = (2.42, -2.28); R = .35; f = R/.322; TX = .80
    def czl(n, pts, d, c, sg=1, **k):
        x, y, r = circ(*pts); return cyl(n, P(sg*x, y, 0), r4(r+d), 10, c, axis="z", **k)
    def plan(n, z, r, d, c, **k): return cyl(n, P(0, .6, z), r4(r+d), 3, c, **k)
    def lower(d, c, n="lower"):
        hood = [(1.55, 1.02), (2.55, .965), (3.42, .80)]; deck = [(-1.9, 1.05), (-2.8, 1.045), (-3.45, .97)]
        nose = [(3.42, .30), (3.52, .56), (3.43, .82)]; tail = [(-3.42, .32), (-3.52, .68), (-3.44, 1.0)]
        flank = [(.93, .28), (.99, .64), (.955, .93)]
        return grp(n, [grp("top", [grp("front", [span("f", -1.1, 1.1, .235-d, 1.3, 1.5, 3.62+d, c), cx_("hood", hood, d, c, mode="intersect")]),
                                   span("mid", -1.1, 1.1, .235-d, 1.03+d, -1.95, 1.62, c),
                                   grp("rear", [span("r", -1.1, 1.1, .235-d, 1.3, -3.62-d, -1.88, c), cx_("deck", deck, d, c, mode="intersect")])]),
                       grp("nose", [cx_("nose_face", nose, d, c), span("behind", -1.3, 1.3, -.2, 1.6, -4, 3.3, c)], mode="intersect", blend=.05),
                       grp("tail", [cx_("tail_face", tail, d, c), span("ahead", -1.3, 1.3, -.2, 1.6, -3.3, 4, c)], mode="intersect", blend=.05),
                       czl("flank_r", flank, d, c, 1, mode="intersect", blend=.02), czl("flank_l", flank, d, c, -1, mode="intersect", blend=.02),
                       box("shoulder_r", P(.93+(d+3)*.89, .99+(d+3)*.45, 0), [6, 6, 12], c, rotate=[0, 0, 26.8], mode="sub", blend=.02),
                       box("shoulder_l", P(-.93-(d+3)*.89, .99+(d+3)*.45, 0), [6, 6, 12], c, rotate=[0, 0, -26.8], mode="sub", blend=.02),
                       cyl("plan_r", P(-(16-1.0), .6, 0), r4(16+d), 4, c, mode="intersect", blend=.02), cyl("plan_l", P(16-1.0, .6, 0), r4(16+d), 4, c, mode="intersect", blend=.02),
                       plan("plan_nose", 1.3, 2.24, d, c) if False else grp("plan_nose", [cyl("n", P(0, .6, 1.12), r4(2.40+d), 3, c), span("b", -1.3, 1.3, -1, 2, -4.5, 2.6, c)], mode="intersect", blend=.11),
                       grp("plan_tail", [cyl("t", P(0, .6, -.62), r4(2.90+d), 3, c), span("a", -1.3, 1.3, -1, 2, -2.6, 4.5, c)], mode="intersect", blend=.11)])
    def green(d, c, n="green"):
        screen = [(1.92, .93), (1.43, 1.27), (.90, 1.60)]; roof = [(1.0, 1.515), (-.55, 1.615), (-2.1, 1.50)]; back = [(-1.80, 1.61), (-2.25, 1.33), (-2.66, .98)]
        flank = [(.915, .97), (.83, 1.30), (.70, 1.56)]
        return grp(n, [grp("ends", [grp("fore", [span("f", -1.05, 1.05, .9, 1.8, -.5, 2.0+d, c), cx_("screen", screen, d, c, mode="intersect", blend=.09)]),
                                    grp("aft", [span("a", -1.05, 1.05, .9, 1.8, -2.75-d, -.4, c), cx_("back", back, d, c, mode="intersect", blend=.09)])]),
                       cx_("roof", roof, d, c, mode="intersect", blend=.12),
                       czl("side_r", flank, d, c, 1, mode="intersect", blend=.08), czl("side_l", flank, d, c, -1, mode="intersect", blend=.08)])
    def body(d, c, n="body"):
        g = green(d, c); g["blend"] = .028
        return grp(n, [lower(d, c), g])
    def skin(n, d, c, region, on="f", inner=-.03, minus=(), **k):
        part = green if on == "g" else lower
        kids = [part(d, c), {**region, "mode": "intersect"}]
        if inner is not None: kids.append({**part(inner, c), "mode": "sub"})
        kids += [{**m, "mode": "sub"} for m in minus]
        return grp(n, kids, **k)
    # windows (z, y)
    WF = [(.42, 1.07), (1.55, 1.05), (1.0, 1.43), (.42, 1.47)]
    W1 = [(-.40, 1.08), (.30, 1.07), (.30, 1.475), (-.40, 1.49)]
    W2 = [(-1.26, 1.085), (-.52, 1.08), (-.52, 1.49), (-1.26, 1.475)]
    W3 = [(-2.28, 1.10), (-1.38, 1.085), (-1.38, 1.465), (-1.92, 1.43)]
    WS = [(-.74, 1.05), (.74, 1.05), (.62, 1.47), (-.62, 1.47)]
    WB = [(-.70, 1.13), (.70, 1.13), (.58, 1.44), (-.58, 1.44)]
    SIDES = (("wf", WF), ("w1", W1), ("w2", W2), ("w3", W3))
    def windows(d, c, n="windows", **k):
        return grp(n, [*[poly(a, q, "zy", c, d) for a, q in SIDES], poly("screen", WS, "xy", c, d, depth=(.7, 2.2)), poly("rear", WB, "xy", c, d, depth=(-3.0, -1.8))], **k)
    st = [body(0, BODY, "shell")]
    st += [cyl(f"arch{i}", P(.98, R, z), .435, .64, BLACK, axis="x", mode="sub", blend=.012, mirror="x") for i, z in enumerate(ZW)]
    st.append(grp("hollows", [body(-.05, DARK), grp("rooms", [span("room", -1, 1, .42, 1.8, -2.45, 1.62, DARK)], mode="intersect"),
                              *[cyl(f"tub{i}", P(.98, R, z), .47, .76, BLACK, axis="x", mode="sub", mirror="x") for i, z in enumerate(ZW)]], mode="sub"))
    st.append(windows(0, BLACK, mode="sub"))
    for i, z in enumerate(ZW):
        st.append(skin(f"lip{i}", .016, BODY, grp("ring", [cyl("o", P(.95, R, z), .485, .66, BODY, axis="x"), cyl("i", P(.95, R, z), .432, 1, BODY, axis="x", mode="sub"), span("up", .6, 1.4, .30, 1.3, z-.7, z+.7, BODY, mode="intersect")]), "f", None, mirror="x", blend=.006))
    seam = lambda n, pts: poly(n, pts, "zy", BODY_D, 0, x=(-1.3, 1.3), mode="seam", blend=.022, chamfer=True)
    st += [seam("door_front", [(.36, .36), (1.72, .36), (1.72, .98), (1.06, 1.49), (.36, 1.52)]),
           seam("door_mid", [(-.46, .36), (.36, .36), (.36, 1.52), (-.46, 1.54)]),
           seam("door_rear", [(-1.32, .36), (-.46, .36), (-.46, 1.54), (-1.32, 1.52)]),
           span("hood_joint", -.70, .70, .5, 1.4, 1.98, 3.3, BODY_D, mode="seam", blend=.012, chamfer=True),
           span("boot_joint", -.72, .72, .80, 1.4, -3.45, -2.78, BODY_D, mode="seam", blend=.012, chamfer=True),
           cyl("fuel_flap", P(.95, .88, -2.85), .085, .4, BODY_D, axis="x", mode="seam", blend=.01, chamfer=True)]
    st += [span("sill", .80, .96, .22, .36, ZW[1]+.47, ZW[0]-.47, BODY_D, round=.35, mirror="x"),
           rod("mirror_stalk", (.86, 1.04, 1.50), (1.04, 1.10, 1.48), .03, BLACK) | {"mirror": "x"},
           box("mirror", [1.08, 1.13, 1.47], [.20, .14, .13], BODY, round=.75, mirror="x"),
           box("mirror_face", [1.08, 1.13, 1.40], [.16, .10, .03], CHR, round=.3, mirror="x")]
    # recesses for grille and lamps
    GR = [(-.36, .52), (.36, .52), (.42, .74), (-.42, .74)]
    st.append(grp("grille_hole", [poly("g", GR, "xy", BLACK, 0, depth=(3.2, 3.8)), {**lower(-.04, BLACK), "mode": "sub"}], mode="sub"))
    st.append(grp("lamp_holes", [grp("h", [span("head", .50, .84, .59, .72, 3.0, 3.8, BLACK, round=.4), span("tail", .66, .90, .68, .96, -3.8, -3.0, BLACK, round=.3), span("intake", .36, .70, .34, .44, 3.2, 3.8, BLACK, round=.5)]),
                                 {**lower(-.04, BLACK), "mode": "sub"}], mode="sub", mirror="x"))
    # interior
    def bench(n, z, w, face, x=0):
        return grp(n, [span("cushion", x-w, x+w, .42, .60, z-.22, z+.22, SEAT, round=.35), box("back", P(x, .85, z-.24*face), P(2*w, .55, .13), SEAT, rotate=[r4(-11*face), 0, 0], round=.45),
                       box("head", P(x, 1.16, z-.29*face), P(min(.3, w), .14, .10), SEAT_L, rotate=[r4(-8*face), 0, 0], round=.6)])
    st += [bench("driver", .72, .27, 1, .40), bench("passenger", .72, .27, 1, -.40), bench("rear_bench", -2.02, .60, 1), bench("facing_bench", -.55, .66, -1),
           span("partition", -.80, .80, .42, 1.10, .08, .18, DARK, round=.2), span("bar", .40, .82, .42, .82, -1.5, -.95, "#6e4a2c", round=.15),
           span("dash", -.82, .82, .78, 1.02, 1.45, 1.75, DARK, round=.35),
           grp("steering", [cyl("o", [0, 0, 0], .17, .04, BLACK, axis="z", round=.7), cyl("i", [0, 0, 0], .13, .2, BLACK, axis="z", mode="sub"), box("spoke", [0, 0, 0], [.30, .03, .025], BLACK)], at=[.40, .98, 1.33], rotate=[18, 0, 0]),
           rod("column", (.40, .98, 1.33), (.40, .90, 1.50), .03, BLACK)]
    st += [skin("plate_front", .03, "#eceee8", span("p", -.26, .26, .36, .46, 3.0, 3.8, "#eceee8", round=.2), inner=-.02),
           skin("plate_rear", .014, "#eceee8", span("p", -.28, .28, .70, .84, -3.8, -3.0, "#eceee8", round=.15)),
           span("tray", -.55, .55, .19, .28, -1.85, 1.95, "#26282d", round=.25), span("tunnel", -.12, .12, .16, .27, -2.0, 2.1, "#1c1e22", round=.4),
           rod("exhaust", (-.40, .22, 1.2), (-.40, .22, -3.1), .033, CHR_D), span("muffler", -.66, -.18, .17, .31, -3.12, -2.72, "#6c737b", round=.7),
           rod("tailpipe", (-.52, .24, -3.05), (-.52, .28, -3.52), .048, CHR, rd=.1), rod("bore", (-.52, .272, -3.4), (-.52, .296, -3.6), .032, BLACK, mode="sub")]
    for z in ZW:
        st += [rod(f"axle{z}", (-TX, R, z), (TX, R, z), .045, DARK), cyl(f"mount{z}", P(.64, R, z), .06, .10, DARK, axis="x", mirror="x")]
    # chrome
    al = []
    frames = [grp(a, [poly("o", q, "zy", CHR, .035, x=(.4, 1.3)), poly("i", q, "zy", CHR, -.002, x=(.3, 1.4), mode="sub")]) for a, q in SIDES]
    al.append(skin("window_frames", .012, CHR, grp("o", frames), "g", inner=-.03, mirror="x"))
    al.append(skin("screen_frames", .010, CHR, grp("o", [grp("a", [poly("o", WS, "xy", CHR, .035, depth=(.7, 2.2)), poly("i", WS, "xy", CHR, -.002, depth=(.6, 2.3), mode="sub")]),
                                                        grp("b", [poly("o", WB, "xy", CHR, .035, depth=(-3.0, -1.8)), poly("i", WB, "xy", CHR, -.002, depth=(-3.1, -1.7), mode="sub")])]), "g", inner=-.03))
    al += [skin("waist_line", .016, CHR, span("o", .84, 1.3, .985, 1.010, -3.0, 2.05, CHR), "f", inner=None, mirror="x"),
           skin("side_strip", .02, CHR, span("o", .84, 1.3, .53, .57, ZW[1]+.50, ZW[0]-.50, CHR), "f", inner=None, mirror="x"),
           skin("bumper_front", .045, CHR, span("o", -1.3, 1.3, .455, .505, 2.95, 3.9, CHR), "f", inner=None),
           skin("bumper_rear", .045, CHR, span("o", -1.3, 1.3, .46, .55, -3.9, -2.95, CHR), "f", inner=None),
           grp("grille_frame", [poly("o", GR, "xy", CHR, .028, depth=(3.42, 3.53)), poly("i", GR, "xy", CHR, -.012, depth=(3.0, 4.0), mode="sub")]),
           grp("grille_bars", [poly("p", GR, "xy", CHR, -.01, depth=(3.43, 3.495)), grp("rows", [span("s", -1, 1, -.012, .012, 3.0, 4.0, CHR)], at=[0, .63, 0], repeat=lin(1, 4, 1, 0, .055, 0), mode="intersect")]),
           span("grille_mid", -.012, .012, .52, .74, 3.43, 3.515, CHR),
           *[box(f"handle{i}", [.975, .93, z], [.05, .045, .17], CHR, round=.6, mirror="x") for i, z in enumerate((.50, -.32, -1.18))],
           span("roof_antenna", -.02, .02, 1.56, 1.66, -1.72, -1.64, CHR, round=.7)]
    al.append(skin("lamp_rims", .006, CHR, grp("o", [grp("f", [span("a", .48, .86, .575, .735, 3.0, 3.9, CHR, round=.4), span("b", .50, .84, .59, .72, 2.9, 4.0, CHR, round=.4, mode="sub")]),
                                                       grp("r", [span("a", .64, .92, .66, .98, -3.9, -3.0, CHR, round=.3), span("b", .66, .90, .68, .96, -4.0, -2.9, CHR, round=.3, mode="sub")])]), "f", mirror="x"))
    lights = [skin("headlamp", -.018, "#eaf3fa", span("o", .50, .84, .59, .72, 3.0, 3.8, "#eaf3fa", round=.4), "f", inner=-.06, mirror="x"),
              skin("projector", -.004, "#fffbe4", grp("o", [cyl("a", [.60, .655, 3.4], .038, .8, "#fffbe4", axis="z"), cyl("b", [.73, .655, 3.4], .038, .8, "#fffbe4", axis="z")]), "f", inner=-.03, mirror="x"),
              skin("blink", -.008, "#ffab2a", span("o", .775, .84, .59, .72, 3.0, 3.8, "#ffab2a"), "f", inner=-.03, mirror="x"),
              skin("tail", -.012, "#c4201f", span("o", .66, .90, .68, .96, -3.8, -3.0, "#c4201f", round=.3), "f", inner=-.06, mirror="x"),
              skin("tail_white", -.002, "#f4efe8", span("o", .66, .90, .76, .80, -3.8, -3.0, "#f4efe8"), "f", inner=-.02, mirror="x"),
              skin("third", .008, "#c4201f", span("o", -.16, .16, 1.455, 1.48, -2.6, -1.5, "#c4201f"), "g", inner=-.02)]
    glass = [grp("panes", [green(-.012, GLASS), {**green(-.032, GLASS), "mode": "sub"}, windows(.012, GLASS, mode="intersect")])]
    layers = {"Steel": st, "Clear_glass": glass}; parts = {}
    i = 0
    for z in ZW:
        for s in (1, -1):
            i += 1; redo03.WR = 0.0
            t, hub = redo03.wheel(s*TX/f, 0.0, i)
            for nm, sh in ((f"Rubber_wheel_{i}", t), (f"Steel_wheel_{i}", hub)): layers[nm] = [grp("wheel", sh, at=P(0, R, z), size=r4(f))]
            parts[f"wheel_{i}"] = {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": P(s*TX, R, z), "axis": [1, 0, 0]}
    layers["Aluminium_trim"] = al; layers["Plastic_lights"] = lights
    tg = meta_tags("vehicles/props/vehicles/limousine"); tg["parts"] = parts
    tg["layers"] = {}
    for n in layers:
        m = {"Clear_glass": "clear_glass", "Plastic_lights": "plastic", "Aluminium_trim": "aluminium"}.get(n, "rubber" if n.startswith("Rubber") else "steel")
        tg["layers"][n] = {"material": m}
        if n == "Steel" or n.startswith("Rubber_wheel"): tg["layers"][n]["hollow"] = True
    tg["layers"]["Steel"]["finish"] = ["painted"]
    rough = {"clear_glass": (.08, .1), "rubber": (.8, 0), "plastic": (.2, 0), "steel": (.3, .3), "aluminium": (.25, .7)}
    out = [L(n, s, *rough[tg["layers"][n]["material"]]) for n, s in layers.items()]
    return ("Long dark four-wheeled limousine, 7 m. Mass: lower body and glasshouse, each the meeting of large curved cylinders. Cut: wheel arches, hollow cabin, four side windows each side, screens, grille and lamp recesses, door and lid seams. "
            "Added: chrome window frames, waist line, bumpers, own slatted grille, handles, mirrors, lamps, blank plates, seats facing each other behind a partition."), tg, out

# ====================================================================== MANSION
CREAM, CREAM_D, WHITE, MARB, MARB_D, ROOF, ROOF_D, LEAD, DOOR, GLASSB = "#e6d8b4", "#b7a67f", "#f3efe4", "#e9e5da", "#bfb9a8", "#4a678c", "#2f4563", "#7d8896", "#5a3420", "#4d6f8c"

def window(w, h, at, yaw, n=1, step=0.0, ped=False):
    """Sash window facing +z at `at` (middle of the opening on the wall face). Returns plaster cut, frame, glass, stone."""
    rp = dict(repeat=lin(n, 1, 1, step, 0, 0)) if n > 1 else {}
    g = lambda nm, kids, **k: grp(nm, [grp("row", kids, **rp)], at=P(*at), rotate=[0, yaw, 0], **k)
    cut = g("wcut", [box("hole", [0, 0, 0], P(w, h, .40), CREAM_D)], mode="sub")
    wood = g("wframe", [grp("frame", [box("o", [0, 0, -.14], P(w+.02, h+.02, .09), WHITE), box("i", [0, 0, -.14], P(w-.14, h-.14, .3), WHITE, mode="sub")]),
                        box("meet", [0, .0, -.14], P(w, .07, .10), WHITE), box("bar", [0, 0, -.15], P(.045, h, .05), WHITE),
                        box("bar_h", [0, h*.24, -.15], P(w, .04, .045), WHITE, repeat=lin(1, 2, 1, 0, h*.48, 0)) if False else box("bar_h", [0, 0, -.15], P(w, .04, .045), WHITE, repeat=lin(1, 2, 1, 0, h*.5, 0))])
    glass = g("wglass", [box("pane", [0, 0, -.185], P(w-.06, h-.06, .05), GLASSB)])
    stone = [box("sill", [0, -h/2-.06, .03], P(w+.26, .12, .18), MARB, round=.15), box("lintel", [0, h/2+.10, .02], P(w+.22, .18, .12), MARB),
             box("key", [0, h/2+.12, .05], P(.16, .26, .12), MARB_D)]
    if ped:
        stone += [poly("ped", [(-w/2-.18, h/2+.22), (w/2+.18, h/2+.22), (0, h/2+.55)], "xy", MARB, 0, depth=(-.02, .09))]
    return cut, wood, glass, g("wstone", stone)

def hip(n, A, B, y0, H, c, ridge_x=True, lift=0.0):
    """Solid hipped roof: half sizes A (x), B (z), rise H from y0; ridge along the longer side."""
    a, b = max(A, B), min(A, B)
    body = grp("hipbody", [poly("end", [(-b, y0), (b, y0), (0, y0+H)], "zy", c, 0, x=(-a, a)),
                           poly("side", [(-a, y0), (a, y0), (a-b, y0+H), (-(a-b), y0+H)] if a-b > .01 else [(-a, y0), (a, y0), (0, y0+H)], "xy", c, 0, depth=(-b, b), mode="intersect")])
    kids = [body, box("courses", [0, y0+H/2, 0], [2*a+2, .17, 2*b+2], ROOF_D, mode="seam", blend=.045, repeat=lin(1, int(H/.34)+2, 1, 0, .34, 0))]
    for sx in (1, -1):
        for sz in (1, -1):
            kids.append(rod(f"hip{sx}{sz}", (sx*a, y0+.02, sz*b), (sx*(a-b), y0+H, 0), .07, LEAD, rd=.6))
    if a-b > .01: kids.append(rod("ridge", (-(a-b)-.05, y0+H, 0), (a-b+.05, y0+H, 0), .10, LEAD, rd=.6))
    else: kids.append(ball("apex", [0, y0+H, 0], .3, LEAD))
    return grp(n, kids, rotate=[0, 0 if A >= B else 90, 0])

@design("everyday/architecture/buildings/mansion")
def mansion():
    plaster, roof, wood, glass, marble = [], [], [], [], []
    CX, CF, CB = 3.5, 2.4, -3.4          # centre block half width, front, back
    WX0, WX1, WF, WB = 3.4, 7.7, 1.5, -2.8  # wings
    Y0, Y1, Y2 = .55, 3.65, 6.55
    plaster += [span("centre", -CX, CX, Y0-.05, Y2, CB, CF, CREAM), span("wing", WX0, WX1, Y0-.05, Y2-.35, WB, WF, CREAM, mirror="x")]
    wins = []
    wx = (WX0+WX1)/2
    for fl, (yc, hh, ped) in enumerate(((2.15, 1.65, True), (4.95, 1.55, False))):
        for s in (1, -1):
            wins.append(window(.85, hh, (s*wx, yc, WF), 0, 3, 1.30, ped))       # wing front
            wins.append(window(.85, hh, (s*wx, yc, WB), 180, 3, 1.30))          # wing back
            wins.append(window(.90, hh, (s*WX1, yc, (WF+WB)/2), s*90, 3, 1.30))  # wing end
            wins.append(window(.90, hh, (s*2.45, yc, CF), 0, ped=ped))          # centre front
        wins.append(window(.95, hh, (0, yc, CB), 180, 4, 1.65))                 # centre back
    wins.append(window(1.2, 1.9, (0, 4.95, CF), 0))                              # balcony window
    for cut, fr, gl, st in wins:
        plaster.append(cut); wood.append(fr); glass.append(gl); marble.append(st)
    # door
    plaster.append(span("door_cut", -.78, .78, Y0, 3.22, CF-.3, CF+.3, CREAM_D, mode="sub"))
    marble += [grp("door_case", [span("o", -.98, .98, Y0, 3.42, CF-.02, CF+.12, MARB), span("i", -.77, .77, Y0-.2, 3.21, CF-.5, CF+.5, MARB, mode="sub")])]
    door = [span("leaf", -.76, .76, Y0+.02, 3.19, CF-.14, CF-.03, DOOR),
            grp("panels", [box("p", [.37, 0, CF-.02], [.50, .72, .07], "#3c2012", mirror="x")], at=[0, 1.62, 0], repeat=lin(1, 3, 1, 0, .84, 0), mode="sub"),
            grp("raised", [box("p", [.37, 0, CF-.06], [.34, .54, .05], DOOR, round=.15, mirror="x")], at=[0, 1.62, 0], repeat=lin(1, 3, 1, 0, .84, 0)),
            span("split", -.012, .012, Y0, 3.3, CF-.07, CF+.1, "#241209", mode="sub"),
            ball("knob", [.14, 1.75, CF], .12, "#d8a93a", mirror="x")]
    # plinth, string course, cornice (rings round each block)
    def band(n, y0, y1, out, x0, x1, z0, z1, c, inset=.35, **k):
        return grp(n, [span("o", x0-out, x1+out, y0, y1, z0-out, z1+out, c), span("i", x0+inset, x1-inset, y0-.5, y1+.5, z0+inset, z1-inset, c, mode="sub")], **k)
    marble += [band("plinth_c", 0, Y0, .14, -CX, CX, CB, CF, MARB_D), band("plinth_w", 0, Y0, .12, WX0, WX1, WB, WF, MARB_D, mirror="x"),
               band("string_c", Y1-.16, Y1+.04, .09, -CX, CX, CB, CF, MARB), band("string_w", Y1-.16, Y1+.04, .09, WX0, WX1, WB, WF, MARB, mirror="x"),
               band("corn_w", Y2-.55, Y2-.35, .16, WX0, WX1, WB, WF, MARB, mirror="x"), band("corn_w2", Y2-.37, Y2-.22, .28, WX0, WX1, WB, WF, MARB, mirror="x"),
               band("corn_c", Y2-.20, Y2+.02, .16, -CX, CX, CB, CF, MARB), band("corn_c2", Y2, Y2+.16, .30, -CX, CX, CB, CF, MARB),
               grp("dentils", [box("d", [0, Y2-.27, CF+.10], [.14, .14, .16], MARB, repeat=lin(21, 1, 1, .32, 0, 0))])]
    # quoins
    for n_, x, z, sx, sz, top in (("qcf", CX, CF, 1, 1, Y2-.3), ("qcb", CX, CB, 1, -1, Y2-.3), ("qwf", WX1, WF, 1, 1, Y2-.65), ("qwb", WX1, WB, 1, -1, Y2-.65)):
        nq = int((top-Y0)/.62)
        marble.append(grp(n_, [box("long", [x-sx*.24, Y0+.16, z-sz*.06], [.56, .27, .18], MARB, round=.08, repeat=lin(1, nq, 1, 0, .62, 0)) | {"at": P(x-sx*.24, Y0+.16+(nq-1)*.31, z-sz*.06)},
                               box("short", [x-sx*.14, Y0+.47+(nq-1)*.31, z-sz*.06], [.36, .27, .18], MARB, round=.08, repeat=lin(1, nq, 1, 0, .62, 0))], mirror="x"))
    # porch: two storeys of columns, balcony, pediment
    PZ = 4.15
    def column(n, x, z, y0, y1, r):
        h = y1-y0
        return grp(n, [box("plinth", [0, y0+.07, 0], [r*2.8, .14, r*2.8], MARB_D), disc("torus", (0, y0+.19, 0), r*1.3, .12, MARB, round=.7),
                       lathe("shaft", [0, y0+h/2, 0], [[r, -h/2+.2], [r*1.02, -h/6], [r*.84, h/2-.2]], MARB),
                       disc("neck", (0, y1-.30, 0), r*1.02, .06, MARB, round=.6), disc("echinus", (0, y1-.16, 0), r*1.18, .13, MARB, round=.5),
                       box("abacus", [0, y1-.05, 0], [r*2.7, .10, r*2.7], MARB)], at=[x, 0, z])
    for i, x in enumerate((.95, 2.45)):
        marble += [column(f"col_lo{i}", x, PZ, .55, 3.40, .20) | {"mirror": "x"}, column(f"col_up{i}", x, PZ, 3.82, 6.30, .17) | {"mirror": "x"}]
    marble += [span("porch_floor", -2.9, 2.9, 0, .55, CF-.1, PZ+.45, MARB_D),
               span("balcony_slab", -2.85, 2.85, 3.40, 3.64, CF-.1, PZ+.35, MARB), span("balcony_lip", -2.95, 2.95, 3.62, 3.82, CF-.1, PZ+.45, MARB),
               box("baluster", [0, 4.17, PZ+.31], [.10, .66, .10], MARB, round=.5, repeat=lin(17, 1, 1, .32, 0, 0)),
               box("baluster_side", [2.78, 4.17, (CF+PZ+.3)/2], [.10, .66, .10], MARB, round=.5, repeat=lin(1, 1, 5, 0, 0, .34), mirror="x"),
               span("rail_front", -2.85, 2.85, 4.48, 4.62, PZ+.24, PZ+.39, MARB, round=.3), span("rail_side", 2.70, 2.85, 4.48, 4.62, CF, PZ+.3, MARB, mirror="x", round=.3),
               span("entab", -2.80, 2.80, 6.28, 6.58, CF-.1, PZ+.27, MARB), span("entab_lip", -2.98, 2.98, 6.56, 6.72, CF-.1, PZ+.42, MARB),
               grp("steps", [span(f"s{i}", -1.7+.0, 1.7, 0, .55-.138*(i+1), PZ+.45+.34*i, PZ+.45+.34*(i+1), MARB) for i in range(3)]),
               span("cheek", 1.68, 2.0, 0, .62, PZ+.4, PZ+1.5, MARB_D, mirror="x")]
    ped = [(-2.95, 6.70), (2.95, 6.70), (0, 8.05)]
    marble += [grp("pediment", [poly("face", ped, "xy", MARB, 0, depth=(CF-.1, PZ+.20)), poly("tymp", ped, "xy", CREAM, -.24, depth=(PZ+.05, PZ+.6), mode="sub")]),
               disc("oculus_ring", (0, 7.18, PZ+.08), .34, .12, MARB_D, "z", round=.2), disc("oculus", (0, 7.18, PZ+.12), .24, .10, CREAM_D, "z")]
    rl = math.hypot(3.1, 1.42); ang = math.degrees(math.atan2(1.42, 3.1))
    roof += [grp("porch_roof", [box("slope", [1.52, 7.45, (CF+PZ+.3)/2], P(rl+.1, .17, PZ+.55-CF), ROOF, rotate=[0, 0, r4(-ang)])], mirror="x"),
             rod("porch_ridge", (0, 8.18, CF), (0, 8.18, PZ+.42), .09, LEAD, rd=.5)]
    roof += [hip("roof_centre", CX+.34, (CF-CB)/2+.34, Y2+.14, 2.35, ROOF), ]
    roof[-1] = grp("roof_c", [roof[-1]], at=[0, 0, (CF+CB)/2])
    wr = hip("roof_wing", (WX1-WX0)/2+.30, (WF-WB)/2+.30, Y2-.24, 1.75, ROOF)
    roof.append(grp("roof_w", [wr], at=P(wx+.02, 0, (WF+WB)/2), mirror="x"))
    # dormers
    for i, (x, y, z) in enumerate(((2.35, 7.35, CF-.35), (wx, 6.95, WF-.45))):
        d = grp("dormer", [span("cheeks", -.45, .45, -.35, .55, -.8, .18, MARB), span("hole", -.28, .28, -.06, .42, .0, .5, CREAM_D, mode="sub")], at=P(x, y, z))
        marble.append(grp(f"dormer{i}", [d], mirror="x"))
        roof.append(grp(f"dormer_roof{i}", [grp("r", [poly("gable", [(-.58, .52), (.58, .52), (0, .98)], "xy", ROOF, 0, depth=(-1.0, .28))], at=P(x, y, z))], mirror="x"))
        glass.append(grp(f"dormer_glass{i}", [box("p", P(x, y+.18, z-.0), [.60, .52, .05], GLASSB)], mirror="x"))
        wood.append(grp(f"dormer_bar{i}", [box("v", P(x, y+.18, z+.03), [.05, .50, .05], WHITE), box("h", P(x, y+.18, z+.03), [.58, .05, .05], WHITE)], mirror="x"))
    # chimneys
    for n_, y0_, c_ in (("stack", 7.0, CREAM),):
        plaster.append(span("chimney", 1.9, 2.65, 7.0, 9.55, -1.55, -.85, CREAM, mirror="x"))
    marble += [span("chim_cap", 1.80, 2.75, 9.45, 9.65, -1.65, -.75, MARB, mirror="x"), grp("pots", [disc("pot", (2.05, 9.82, -1.2), .13, .38, "#a9603f"), disc("pot2", (2.48, 9.82, -1.2), .13, .38, "#a9603f")], mirror="x")]
    plaster.append(span("flue", 2.0, 2.55, 9.4, 10.2, -1.33, -1.07, "#222222", mode="sub", mirror="x")) if False else None
    tg = meta_tags("everyday/architecture/buildings/mansion")
    tg["parts"] = {"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.76, 1.9, CF-.09], "axis": [0, 1, 0]}}
    out = [L("Plaster", plaster, .85), L("Roof_tile", roof, .7), L("Lumber", wood, .6), L("Clear_glass", glass, .08, .1), L("Marble", marble, .55), L("Wood_door", door, .6)]
    return ("Two-storey cream mansion, 16 m. Mass: a centre block and two lower set-back wings. Cut: sash windows set in on all four sides, door. Added: two-storey columned porch with balcony, balustrade and pediment, steps, plinth, string course, "
            "cornices, quoins, window sills and lintels, hipped blue slate roofs with courses, dormers, two chimneys, hinged front door."), tg, out

# ====================================================================== BARN
@design("everyday/architecture/buildings/barn")
def barn():
    RED, RED_D, RED_J, TRIM, ROOFC, ROOF_D, IRON, GL, DK = "#b23a2c", "#8c2b21", "#5f1c16", "#f1ede2", "#7b828c", "#555c66", "#3b3f46", "#4d6f8c", "#2a1a14"
    HW, HD = 4.0, 4.6
    gam = [(-HW, 0.0), (HW, 0.0), (HW, 3.45), (2.75, 5.65), (0, 6.95), (-2.75, 5.65), (-HW, 3.45)]
    red = [poly("walls", gam, "xy", RED, 0, depth=(-HD, HD)),
           grp("boards_f", [box("b", [0, 3.5, 0], [.34, 7.4, 2*HD+.6], RED_J, repeat=lin(13, 1, 1, .68, 0, 0))], mode="seam", blend=.03),
           grp("boards_s", [box("b", [0, 1.8, 0], [2*HW+.6, 3.6, .34], RED_J, repeat=lin(1, 1, 13, 0, 0, .68))], mode="seam", blend=.03),
           span("base", -HW-.05, HW+.05, 0, .32, -HD-.05, HD+.05, "#8d8a84"),
           span("door_cut", -1.55, 1.55, .02, 3.05, HD-.2, HD+.5, DK, mode="sub")]
    trim, roof, glass, steel = [], [], [], []
    # corner boards, door case, track
    trim += [box("corner", [HW, 1.75, HD], [.24, 3.5, .24], TRIM, mirror="xz"),
             grp("case", [span("o", -1.75, 1.75, 0, 3.27, HD-.06, HD+.10, TRIM), span("i", -1.52, 1.52, -.5, 3.04, HD-1, HD+1, TRIM, mode="sub")]),
             box("sill_line", [0, 3.45, HD+.02], [2*HW+.1, .16, .08], TRIM), box("sill_back", [0, 3.45, -HD-.02], [2*HW+.1, .16, .08], TRIM)]
    def brace(n, x, y, w, h, z, t=.14):
        a = math.degrees(math.atan2(h-t, w-t)); l = math.hypot(w-t, h-t)
        return grp(n, [grp("frame", [box("o", [0, 0, 0], [w, h, .08], TRIM), box("i", [0, 0, 0], [w-2*t, h-2*t, .4], TRIM, mode="sub")]),
                       box("d1", [0, 0, -.005], [r4(l-.05), t*.8, .07], TRIM, rotate=[0, 0, r4(a)]), box("d2", [0, 0, -.008], [r4(l-.05), t*.8, .064], TRIM, rotate=[0, 0, r4(-a)])], at=P(x, y, z))
    doors = {}
    for side, sx in (("left", -1), ("right", 1)):
        x = sx*.755
        doors[side] = [span("leaf", *sorted((sx*.012, sx*1.50)), .04, 3.02, HD-.04, HD+.07, RED_D),
                       grp("planks", [box("p", [0, 1.5, HD], [.02, 3.2, .6], RED_J, repeat=lin(3, 1, 1, .37, 0, 0))], at=[x, 0, 0], mode="seam", blend=.02),
                       brace("lower", x, .80, 1.44, 1.48, HD+.09), brace("upper", x, 2.26, 1.44, 1.48, HD+.09),
                       box("hinge", [sx*1.38, .55, HD+.14], [.42, .08, .05], IRON, repeat=lin(1, 2, 1, 0, 0, 0)) if False else box("hinge", [sx*1.36, .55, HD+.135], [.40, .08, .05], IRON),
                       box("hinge2", [sx*1.36, 2.55, HD+.135], [.40, .08, .05], IRON),
                       box("handle", [sx*.14, 1.5, HD+.16], [.07, .34, .09], IRON, round=.5)]
    # hay loft door with hoist beam
    red.append(span("loft_cut", -.80, .80, 3.75, 5.15, HD-.10, HD+.5, DK, mode="sub"))
    trim += [brace("loft_door", 0, 4.45, 1.56, 1.36, HD-.05, .13), grp("loft_case", [span("o", -.95, .95, 3.62, 5.29, HD-.03, HD+.09, TRIM), span("i", -.79, .79, 3.76, 5.14, HD-1, HD+1, TRIM, mode="sub")])]
    red.append(span("loft_boards", -.79, .79, 3.76, 5.14, HD-.12, HD-.075, RED_D))
    trim.append(span("hoist_beam", -.11, .11, 5.75, 5.99, HD-.2, HD+1.05, "#8a6238"))
    steel += [rod("pulley_strap", (0, 5.78, HD+.9), (0, 5.55, HD+.9), .035, IRON), disc("pulley", (0, 5.52, HD+.9), .14, .09, IRON, "x", round=.2),
              rod("hoist_rope", (0, 5.45, HD+1.01), (0, 4.9, HD+1.01), .025, "#b89a64"), rod("hook", (0, 4.92, HD+1.01), (0, 4.82, HD+.95), .03, IRON)]
    # windows: sides, back, front
    def win(n, w, h, at, yaw, rep=None):
        rp = dict(repeat=lin(rep[0], 1, 1, rep[1], 0, 0)) if rep else {}
        g = lambda nm, kids, **k: grp(nm, [grp("row", kids, **rp)], at=P(*at), rotate=[0, yaw, 0], **k)
        red.append(g(n+"_cut", [box("hole", [0, 0, 0], [w, h, .24], DK)], mode="sub"))
        trim.append(g(n+"_case", [grp("f", [box("o", [0, 0, .02], [w+.24, h+.24, .10], TRIM), box("i", [0, 0, 0], [w-.04, h-.04, .5], TRIM, mode="sub")]),
                                  box("v", [0, 0, -.05], [.06, h, .06], TRIM), box("hbar", [0, 0, -.05], [w, .06, .06], TRIM), box("ledge", [0, -h/2-.14, .08], [w+.36, .09, .16], TRIM)]))
        glass.append(g(n+"_glass", [box("pane", [0, 0, -.10], [w-.02, h-.02, .06], GL)]))
    for s in (1, -1):
        win(f"side{s}", .80, .90, (s*HW, 1.95, 0), s*90, (3, 2.6))
        win(f"front{s}", .66, .80, (s*2.8, 1.85, HD), 0)
        win(f"gable{s}", .55, .65, (s*1.75, 4.35, HD), 0)
    win("back_low", .80, .90, (0, 1.95, -HD), 180, (3, 2.3)); win("back_high", .9, .9, (0, 4.55, -HD), 180)
    # roof: courses of shingles down three pitches on each side
    pts = [(0.0, 7.10), (2.85, 5.77), (4.06, 3.68), (4.55, 3.22)]
    def slope(n, q, p, over):
        dx, dy = p[0]-q[0], p[1]-q[1]; l = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx)); m = max(1, round(l/.40)); s = l/m
        return grp(n, [box("deck", [l/2, -.04, 0], [l+.06, .09, 2*over], ROOF_D),
                       grp("courses", [box("c", [0, .045, 0], [r4(s+.09), .075, 2*over+.02], ROOFC, rotate=[0, 0, 4.5])], at=[r4(l/2), 0, 0], repeat=lin(m, 1, 1, r4(s), 0, 0)),
                       grp("lips", [box("lip", [r4(s/2+.02), .095, 0], [.035, .03, 2*over+.04], ROOF_D)], at=[r4(l/2), 0, 0], repeat=lin(m, 1, 1, r4(s), 0, 0)),
                       grp("joints", [box("j", [0, .07, 0], [l+.2, .2, .03], ROOF_D, repeat=lin(1, 1, int(2*over/.55), 0, 0, .55))], at=[r4(l/2), 0, 0], mode="seam", blend=.022)],
                   at=P(q[0], q[1], 0), rotate=[0, 0, r4(a)])
    over = HD+.42
    roof.append(grp("slopes", [slope(f"s{i}", a, b, over) for i, (a, b) in enumerate(zip(pts, pts[1:]))], mirror="x"))
    roof.append(rod("ridge", (0, 7.16, -over), (0, 7.16, over), .13, ROOF_D, rd=.3))
    # barge boards along the gable ends
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); ang = math.degrees(math.atan2(dy, dx))
        trim.append(grp(f"barge{i}", [box("board", P((a[0]+b[0])/2+dy/l*.13, (a[1]+b[1])/2-dx/l*.13, over-.06), [r4(l+.12), .22, .12], TRIM, rotate=[0, 0, r4(ang)])], mirror="xz"))
    # cupola and vane
    red += [span("cupola", -.55, .55, 6.7, 8.05, -.55, .55, RED)]
    red.append(grp("louvres_x", [box("s", [.56, 0, 0], [.14, .09, .62], DK, repeat=lin(1, 4, 1, 0, .17, 0))], at=[0, 7.62, 0], mirror="x", mode="sub"))
    red.append(grp("louvres_z", [box("s", [0, 0, .56], [.62, .09, .14], DK, repeat=lin(1, 4, 1, 0, .17, 0))], at=[0, 7.62, 0], mirror="z", mode="sub"))
    trim += [box("cup_corner", [.55, 7.55, .55], [.14, 1.05, .14], TRIM, mirror="xz"), span("cup_cornice", -.68, .68, 8.02, 8.16, -.68, .68, TRIM), span("cup_base", -.63, .63, 7.10, 7.22, -.63, .63, TRIM)]
    roof.append(grp("cup_roof", [poly("a", [(-.80, 8.14), (.80, 8.14), (0, 8.85)], "xy", ROOF_D, 0, depth=(-.80, .80)), poly("b", [(-.80, 8.14), (.80, 8.14), (0, 8.85)], "zy", ROOF_D, 0, x=(-.8, .8), mode="intersect")]))
    steel += [rod("pole", (0, 8.7, 0), (0, 9.65, 0), .035, IRON), ball("orb", [0, 8.98, 0], .20, "#c9a23c"), rod("arm", (0, 9.42, -.50), (0, 9.42, .48), .028, IRON),
              poly("tail", [(-.72, 9.27), (-.42, 9.36), (-.42, 9.48), (-.72, 9.57)], "zy", IRON, 0, x=(-.025, .025)),
              poly("head", [(.42, 9.30), (.70, 9.42), (.42, 9.54)], "zy", IRON, 0, x=(-.025, .025)),
              ball("tip", [0, 9.68, 0], .10, "#c9a23c")]
    tg = meta_tags("everyday/architecture/buildings/barn")
    tg["layers"] = {"Lumber": {"material": "lumber", "hollow": True, "finish": ["painted"]}, "Roof_tile_roof": {"material": "roof_tile"}, "Lumber_trim": {"material": "lumber", "finish": ["painted"]},
                    "Lumber_door_left": {"material": "lumber"}, "Lumber_door_right": {"material": "lumber"}, "Clear_glass": {"material": "clear_glass"}, "Steel": {"material": "steel"}}
    tg["parts"] = {"door_left": {"layers": ["Lumber_door_left"], "joint": "hinge", "pivot": [-1.50, 0, HD+.07], "axis": [0, 1, 0]},
                   "door_right": {"layers": ["Lumber_door_right"], "joint": "hinge", "pivot": [1.50, 0, HD+.07], "axis": [0, 1, 0]}}
    out = [L("Lumber", red, .8), L("Roof_tile_roof", roof, .75), L("Lumber_trim", trim, .6), L("Lumber_door_left", doors["left"], .75), L("Lumber_door_right", doors["right"], .75), L("Clear_glass", glass, .08, .1), L("Steel", steel, .4, .6)]
    return ("Red barn. Mass: one gambrel prism, 8 x 9.2 m. Cut: board seams on all walls, door and loft openings, windows, cupola louvres. Added: courses of shingles on three pitches a side with a flared eave, barge boards, white trim, cross-braced hinged double doors, "
            "hay loft door with hoist beam, pulley and hook, cupola with a vane."), tg, out

# ====================================================================== STOVE
@design("everyday/props/kitchen/stove")
def stove():
    ST, ST_D, ST_L, BK, IR, IR_D, GL = "#c3c9d0", "#8b929b", "#dde2e7", "#24262b", "#35373d", "#222327", "#5b7486"
    W = .33
    body = [span("carcass", -W, W, .055, .89, -.32, .29, ST, round=.04),
            span("oven", -.27, .27, .27, .71, -.26, .5, BK, mode="sub", round=.04),
            span("drawer_gap", -.31, .31, .085, .225, .27, .4, BK, mode="sub"),
            span("drawer", -.30, .30, .095, .215, .25, .306, ST_L, round=.12),
            rod("drawer_bar", (-.24, .185, .34), (.24, .185, .34), .012, ST_D), box("drawer_post", [.22, .185, .318], [.03, .024, .05], ST_D, mirror="x", round=.2),
            span("control", -W, W, .755, .885, .28, .312, ST_L, round=.2),
            span("top_lip", -W-.008, W+.008, .875, .915, -.325, .318, ST, round=.35),
            span("well", -.30, .30, .898, .96, -.245, .29, BK, mode="sub", round=.1),
            span("back", -W, W, .885, 1.04, -.33, -.262, ST_L, round=.18),
            span("back_cap", -W-.006, W+.006, 1.028, 1.05, -.336, -.255, ST_D, round=.5),
            span("display", -.13, .13, .935, 1.005, -.275, -.24, BK, mode="sub", round=.15),
            span("lcd", -.085, .085, .950, .990, -.28, -.27, "#3f8d8a", round=.15),
            box("button", [.17, .97, -.261], [.032, .032, .018], ST_D, round=.5, repeat=lin(2, 1, 1, .05, 0, 0)),
            box("button_l", [-.195, .97, -.261], [.032, .032, .018], ST_D, round=.5, repeat=lin(2, 1, 1, .05, 0, 0)),
            box("back_vent", [0, .915, -.262], [.40, .008, .02], BK, mode="sub", repeat=lin(1, 2, 1, 0, .018, 0)),
            box("side_seam", [0, .745, 0], [.8, .006, .59], ST_D, mode="seam", blend=.006),
            box("rear_panel", [0, .45, -.32], [.52, .64, .03], ST_D, mode="seam", blend=.007),
            box("rear_vent", [0, .76, -.32], [.34, .012, .03], BK, mode="sub", repeat=lin(1, 3, 1, 0, .026, 0)),
            box("foot", [.27, .038, .24], [.06, .045, .06], BK, mirror="x", round=.3), box("foot_b", [.27, .038, -.27], [.06, .045, .06], BK, mirror="x", round=.3),
            disc("pad", (.27, .009, .24), .027, .018, IR_D) | {"mirror": "x"}, disc("pad_b", (.27, .009, -.27), .027, .018, IR_D) | {"mirror": "x"}]
    # knobs
    body += [grp("knobs", [disc("skirt", (0, 0, .006), .037, .014, ST_D, "z", round=.2), disc("knob", (0, 0, .026), .028, .034, BK, "z", round=.25),
                           box("grip", [0, 0, .046], [.014, .052, .016], BK, round=.4), box("mark", [0, .018, .055], [.006, .016, .006], ST_L)], at=[0, .82, .308], repeat=lin(5, 1, 1, .122, 0, 0))]
    # oven racks and their rails
    for i, y in enumerate((.40, .55)):
        body.append(grp(f"rack{i}", [rod("bar", (0, 0, -.265), (0, 0, .25), .006, ST_D, rd=0) | {"repeat": lin(1, 1, 1)} if False else box("bar", [0, 0, -.005], [.011, .011, .51], ST_L, repeat=lin(9, 1, 1, .062, 0, 0)),
                                     box("front", [0, 0, .235], [.545, .016, .016], ST_L), box("back_rod", [0, 0, -.20], [.545, .016, .016], ST_L), box("rail", [.262, -.012, 0], [.018, .012, .52], ST_D, mirror="x")], at=[0, y, 0]))
    # door
    door = [span("leaf", -.318, .318, .238, .742, .296, .34, ST, round=.12),
            span("window", -.215, .215, .345, .625, .2, .5, BK, mode="sub", round=.12),
            grp("bezel", [span("o", -.245, .245, .315, .655, .338, .348, BK, round=.2), span("i", -.212, .212, .348, .622, .2, .5, BK, mode="sub", round=.12)]),
            rod("bar", (-.275, .700, .383), (.275, .700, .383), .016, ST_L), box("post", [.245, .700, .355], [.032, .03, .055], ST_D, mirror="x", round=.25),
            box("end", [.278, .700, .383], [.022, .038, .038], ST_D, mirror="x", round=.4)]
    glass = [span("pane", -.225, .225, .335, .635, .31, .324, GL)]
    # burners, caps and grates
    B = [("flame_1", -.155, .135, .052), ("flame_2", .155, .135, .040), ("flame_3", -.155, -.115, .040), ("flame_4", .155, -.115, .052)]
    iron, socks = [], {}
    for n, x, z, r in B:
        iron.append(grp(n+"_burner", [disc("plate", (0, .903, 0), r+.035, .012, IR_D, round=.2), disc("head", (0, .915, 0), r, .022, "#6d727a", round=.15),
                                      box("port", [0, .918, 0], [r*2.3, .008, .008], IR_D, mode="sub", rotate=[0, 0, 0]), box("port2", [0, .918, 0], [.008, .008, r*2.3], IR_D, mode="sub"),
                                      disc("cap", (0, .931, 0), r*.82, .014, IR, round=.35)], at=[x, 0, z]))
        socks[n] = {"for": "fire", "at": P(x, .94, z), "size": r4(r*2)}
    def grate(n, x):
        k = [box("front", [0, .957, .268], [.285, .020, .022], IR, round=.3), box("back", [0, .957, -.232], [.285, .020, .022], IR, round=.3),
             box("side", [.132, .957, .018], [.022, .020, .52], IR, round=.3, mirror="x"), box("mid", [0, .957, .012], [.27, .020, .020], IR, round=.3),
             box("leg", [.132, .927, .262], [.026, .055, .030], IR, round=.25, mirror="x"), box("leg_b", [.132, .927, -.226], [.026, .055, .030], IR, round=.25, mirror="x")]
        for j, z in enumerate((.135, -.115)):
            k += [box(f"finger_x{j}", [.088, .965, z], [.095, .022, .018], IR, round=.35, mirror="x"),
                  box(f"finger_zf{j}", [0, .965, z+.084], [.018, .022, .078], IR, round=.35), box(f"finger_zb{j}", [0, .965, z-.084], [.018, .022, .078], IR, round=.35)]
        return grp(n, k, at=[x, 0, 0])
    iron += [grate("grate_l", -.150), grate("grate_r", .150)]
    tg = meta_tags("everyday/props/kitchen/stove")
    tg["parts"] = {"oven_door": {"layers": ["Steel_door", "Clear_glass_oven_window"], "joint": "hinge", "pivot": [0, .24, .318], "axis": [1, 0, 0]}}
    tg["sockets"] = socks
    tg["layers"] = {"Steel": {"material": "steel", "hollow": True}, "Cast_iron_burners": {"material": "cast_iron"}, "Clear_glass_oven_window": {"material": "clear_glass"}, "Steel_door": {"material": "steel", "hollow": True}}
    out = [L("Steel", body, .35, .5), L("Cast_iron_burners", iron, .65, .4), L("Clear_glass_oven_window", glass, .08, .1), L("Steel_door", door, .35, .5)]
    return ("Free standing gas range. Mass: a steel cabinet. Cut: hollow oven, drawer recess, sunk cooktop, display, vents. Added: four burners with slotted heads and caps under two cast iron grates, five knobs, hinged door with set-in glass and bar handle, two racks, drawer, back panel, feet."), tg, out

# ====================================================================== SWING
@design("everyday/props/garden/playground_swing")
def playground_swing():
    RED, RED_D, YEL, YEL_D, STEEL, DARK, SEATC, SEAT_D = "#c93a30", "#8e241d", "#f2bd22", "#c2940f", "#aab2bc", "#4a4f57", "#2f6fc4", "#21497f"
    TOP, FX, BY = 2.55, 1.78, 2.55
    frame = [rod("top_bar", (-2.02, BY, 0), (2.02, BY, 0), .065, YEL, rd=.2), ball("end_cap", [2.02, BY, 0], [.09, .15, .15], YEL_D, mirror="x")]
    for sx in (1, -1):
        for sz in (1, -1):
            top, foot = (sx*FX, TOP+.02, sz*.04), (sx*(FX+.14), .04, sz*.98)
            frame += [rod(f"leg{sx}{sz}", top, foot, .058, RED, rd=.3),
                      disc(f"foot{sx}{sz}", (foot[0], .025, foot[2]), .13, .05, DARK, round=.2),
                      disc(f"boot{sx}{sz}", (foot[0], .09, foot[2]-sz*.02), .075, .08, RED_D, round=.3),
                      ball(f"bolt{sx}{sz}", [foot[0]+.085, .055, foot[2]], .05, STEEL)]
        # brace across each A, bolted
        y = .95; t = (TOP+.02-y)/(TOP-.02); z = .04+(.98-.04)*t; x = sx*(FX+.14*t)
        frame += [rod(f"brace{sx}", (x, y, -z), (x, y, z), .040, RED, rd=.3), ball(f"bb{sx}a", [x+sx*.055, y, z], .06, STEEL), ball(f"bb{sx}b", [x+sx*.055, y, -z], .06, STEEL),
                  disc(f"collar{sx}", (sx*FX, BY, 0), .105, .20, RED, "x", round=.25), disc(f"collar_ring{sx}", (sx*FX, BY, 0), .112, .045, RED_D, "x", round=.4),
                  ball(f"collar_bolt{sx}", [sx*(FX+.02), BY+.11, 0], .055, STEEL)]
    parts_layers, parts = {}, {}
    for side, sx, swing in (("left", -1, 0.0), ("right", 1, -9.0)):
        xc = sx*.80; steel, seat = [], []
        for s in (1, -1):
            x = s*.24
            steel += [grp(f"hanger{s}", [grp("band", [disc("o", (0, 0, 0), .092, .075, DARK, "x", round=.2), disc("i", (0, 0, 0), .062, .2, DARK, "x", mode="sub")]),
                                         box("tab", [0, -.10, 0], [.04, .07, .06], DARK, round=.3)], at=[x, 0, 0])]
            # chain: alternate links, turned a quarter to each other
            def link(n, y, ry):
                return grp(n, [box("o", [0, 0, 0], [.082, .125, .026], STEEL, round=.9), box("i", [0, 0, 0], [.034, .072, .2], STEEL, mode="sub", round=.7)], at=[0, y, 0], rotate=[0, ry, 0])
            n = 11; pitch = .083
            steel += [grp(f"chain{s}a", [link("a", 0, 0)], at=P(x, -.16-(n-1)*pitch, 0), repeat=lin(1, n, 1, 0, 2*pitch, 0)),
                      grp(f"chain{s}b", [link("b", 0, 90)], at=P(x, -.16-pitch-(n-2)*pitch, 0), repeat=lin(1, n-1, 1, 0, 2*pitch, 0))]
            steel += [grp(f"yoke{s}", [rod("a", (x, -1.82, 0), (x, -1.955, .085), .018, DARK), rod("b", (x, -1.82, 0), (x, -1.955, -.085), .018, DARK),
                                       rod("c", (x, -1.955, -.095), (x, -1.955, .095), .022, DARK)])]
        R = .40; yend = -1.965
        cy = yend+math.sqrt(R*R-.24**2)
        seat += [grp("belt", [disc("o", (0, cy, 0), R+.022, .21, SEATC, "z", round=.08), disc("i", (0, cy, 0), R-.022, .5, SEATC, "z", mode="sub"),
                              span("low", -.262, .262, cy-1, yend+.02, -.2, .2, SEATC, mode="intersect")]),
                 grp("grooves", [disc("o", (0, cy, 0), R+.05, .022, SEAT_D, "z"), disc("i", (0, cy, 0), R+.012, .5, SEAT_D, "z", mode="sub"), span("low", -.22, .22, cy-1, yend-.03, -.2, .2, SEAT_D, mode="intersect")], mode="sub") if False else
                 box("tread", [0, cy-R, 0], [.022, .12, .17], SEAT_D, round=.4, repeat=lin(3, 1, 1, .065, 0, 0)) if False else
                 box("end", [.245, yend-.005, 0], [.058, .052, .225], SEAT_D, round=.45, mirror="x")]
        for nm, sh in ((f"Steel_{side}", steel), (f"Plastic_{side}", seat)):
            parts_layers[nm] = [grp("hang", sh, at=P(xc, BY, 0), rotate=[swing, 0, 0])]
        parts["swing_"+side] = {"layers": [f"Steel_{side}", f"Plastic_{side}"], "joint": "hinge", "pivot": P(xc, BY, 0), "axis": [1, 0, 0]}
    tg = meta_tags("everyday/props/garden/playground_swing"); tg["parts"] = parts
    out = [L("Steel", frame, .45, .3), L("Steel_left", parts_layers["Steel_left"], .35, .7), L("Plastic_left", parts_layers["Plastic_left"], .5),
           L("Steel_right", parts_layers["Steel_right"], .35, .7), L("Plastic_right", parts_layers["Plastic_right"], .5)]
    return ("Garden swing set. Mass: two red A frames with braces, boots and bolted feet, a yellow tube on top held in collars. Two swings, each on hanger bands, two chains of real links, yokes and a curved belt seat; the right one swung a little."), tg, out


# ====================================================================== PART 2: small things, drawn large and shrunk
def small(layers, k):
    return [L(n, [grp("small", sh, size=r4(1/k))], *rest) for n, sh, *rest in layers]

@design("everyday/props/toys/skateboard")
def skateboard():
    K = 10.0
    MAPLE, MAPLE_L, TEAL, GRIP, GRIP_D, AL, AL_D, WHL, DK = "#c98a4b", "#efd3a3", "#1f9c9a", "#3a3d42", "#2a2c30", "#b8bfc7", "#767e88", "#f0e2b4", "#33363c"
    W, Y = 1.03, .86          # half width, height of the deck's underside at the middle
    ZK, ZE = 2.60, 4.02       # where the kick starts, the tip
    def cshell(n, t0, t1, inset, c, z0, z1, round_end=False):
        R = 3.6; cy = Y+R
        k = [cyl("o", P(0, cy, (z0+z1)/2), R-t0, z1-z0+.6, c, axis="z"), cyl("i", P(0, cy, (z0+z1)/2), R-t1, z1-z0+1, c, axis="z", mode="sub")]
        if round_end:
            r = W-inset; zc = ZE-ZK-W
            k.append(grp("plan", [span("p", -W+inset, W-inset, -1, 4, -.02, zc, c), disc("end", (0, 1.5, zc), r, 6, c)], mode="intersect"))
        else: k.append(span("plan", -W+inset, W-inset, -1, 4, z0, z1, c, mode="intersect"))
        return grp(n, k)
    def deck(n, t0, t1, inset, c):
        kick = grp("kick", [grp("tilt", [cshell("s", t0, t1, inset, c, -.0, ZE-ZK, True) | {"at": [0, 0, 0]}], at=[0, 0, 0])], at=P(0, 0, 0))
        kick = grp("kick", [cshell("s", t0, t1, inset, c, -.02, ZE-ZK, True) | {"at": P(0, -Y, 0)}], at=P(0, Y, ZK), rotate=[-19, 0, 0])
        return grp(n, [cshell("flat", t0, t1, inset, c, -ZK-.01, ZK+.01), grp("kicks", [kick], mirror="z")])
    wood = [deck("ply_bottom", 0, .062, 0, TEAL), deck("ply_mid", .055, .112, .022, MAPLE_L), deck("ply_top", .105, .165, 0, MAPLE),
            grp("stripe", [deck("s", -.004, .03, .02, "#f2f0e6"), box("band", [0, Y, 0], [.34, 2, 4.6], "#f2f0e6", mode="intersect")])]
    grip = [deck("grip", .160, .192, .045, GRIP)]
    steel, wheels = [], {}
    TZ, AY = 2.15, .28
    bolts = grp("bolts", [disc("b", (.20, Y+.186, TZ+.20), .055, .05, AL, round=.3), disc("b2", (.20, Y+.186, TZ-.20), .055, .05, AL, round=.3),
                          disc("s", (.20, Y+.212, TZ+.20), .022, .02, DK) , disc("s2", (.20, Y+.212, TZ-.20), .022, .02, DK)], mirror="xz")
    truck = grp("truck", [span("base", -.29, .29, Y-.07, Y+.03, TZ-.33, TZ+.33, AL, round=.3),
                          span("riser", -.24, .24, Y-.12, Y-.06, TZ-.26, TZ+.26, DK, round=.2),
                          span("pivot", -.16, .16, Y-.26, Y-.10, TZ-.22, TZ+.16, AL, round=.4),
                          rod("kingpin", (0, Y-.10, TZ+.20), (0, AY+.04, TZ-.02), .065, AL_D),
                          disc("bushing", (0, Y-.27, TZ+.10), .13, .13, "#d8452e", round=.35),
                          span("neck", -.17, .17, AY, Y-.25, TZ-.13, TZ+.13, AL, round=.5),
                          lathe("hanger", P(0, AY, TZ), [[.08, -.82], [.095, -.60], [.13, -.28], [.17, 0], [.13, .28], [.095, .60], [.08, .82]], AL, rotate=[0, 0, 90]),
                          rod("axle", (-1.19, AY, TZ), (1.19, AY, TZ), .05, AL_D, rd=.1),
                          disc("nut", (1.20, AY, TZ), .085, .08, AL, "x", round=.2), disc("nut2", (-1.20, AY, TZ), .085, .08, AL, "x", round=.2),
                          disc("washer", (.80, AY, TZ), .11, .04, AL_D, "x"), disc("washer2", (-.80, AY, TZ), .11, .04, AL_D, "x")], mirror="z")
    steel += [truck, bolts]
    parts, i = {}, 0
    for z in (TZ, -TZ):
        for sx in (1, -1):
            i += 1; x = sx*.99
            prof = [[.17, -.17], [.235, -.168], [.268, -.13], [.28, -.06], [.28, .06], [.268, .13], [.235, .168], [.17, .17]]
            wheels[f"Plastic_wheel_{i}"] = [lathe("tyre", P(x, AY, z), prof, WHL, rotate=[0, 0, 90]),
                                            disc("dish", (x+sx*.18, AY, z), .165, .12, "#cdbd8c", "x", mode="sub"), disc("dish_in", (x-sx*.18, AY, z), .165, .12, "#cdbd8c", "x", mode="sub"),
                                            disc("bearing", (x+sx*.09, AY, z), .13, .07, DK, "x", round=.2), disc("bearing_in", (x-sx*.09, AY, z), .13, .07, DK, "x", round=.2),
                                            disc("race", (x+sx*.13, AY, z), .09, .03, AL, "x"), disc("core", (x, AY, z), .12, .18, "#cdbd8c", "x"),
                                            grp("print", [disc("o", (0, 0, 0), .235, .03, TEAL, "x"), disc("i", (0, 0, 0), .205, .1, TEAL, "x", mode="sub")], at=P(x+sx*.11, AY, z))]
            parts[f"wheel_{i}"] = {"layers": [f"Plastic_wheel_{i}"], "joint": "spin", "pivot": P(x/K, AY/K, z/K), "axis": [1, 0, 0]}
    tg = meta_tags("everyday/props/toys/skateboard"); tg["parts"] = parts
    out = small([("Wood", wood, .55), ("Rubber_grip", grip, .95), ("Steel", steel, .35, .7)] + [(n, sh, .35) for n, sh in wheels.items()], K)
    return ("Skateboard, 80 cm. Mass: a concave deck of three plies with kicked, rounded ends. Cut: the plies show as grooved layers at the edge. Added: grip sheet, eight bolts, two trucks with base plate, riser, kingpin, bushing, tapered hanger and axle nuts, four wheels with bearings."), tg, out

@design("everyday/props/tools/ruler")
def ruler():
    K = 10.0
    Y, Y_D, INK = "#f4c326", "#d9a514", "#43330a"
    LEN, H, T = 3.20, .46, .085
    BV = .21; tilt = -r4(math.degrees(math.atan2(T/2+.005, BV)))
    body = [poly("blade", [(-T/2, 0), (T/2, 0), (T/2, H-BV), (-.005, H), (-T/2, H)], "zy", Y, 0, x=(-LEN/2, LEN/2), B=8)]
    def ticks(n, count, step, length, x0, w):      # lying on the bevel
        zc = -.005+(T/2+.005)*(length/2)/BV
        return grp(n, [box("t", [0, 0, 0], [w, length+.05, .022], INK, repeat=lin(count, 1, 1, step, 0, 0))], at=P(x0+(count-1)*step/2, H-length/2+.01, zc), rotate=[tilt, 0, 0], mode="sub")
    x0 = -1.50
    body += [ticks("cm", 31, .1, .20, x0, .017), ticks("half", 30, .1, .145, x0+.05, .014), ticks("mm", 60, .05, .095, x0+.025, .011),
             box("base_line", [0, .07, T/2], [3.0, .014, .03], INK, mode="sub"),
             disc("hole", (-1.42, .17, 0), .075, .5, Y_D, "z", mode="sub"),
             grp("hole_rim", [disc("o", (-1.42, .17, T/2), .11, .03, Y_D, "z"), disc("i", (-1.42, .17, T/2), .09, .2, Y_D, "z", mode="sub")], mode="sub"),
             box("finger_groove", [.06, .24, -T/2], [2.8, .09, .036], Y_D, mode="sub", round=.8),
             box("back_line", [.06, .09, -T/2], [2.8, .016, .03], Y_D, mode="sub")]
    tg = meta_tags("everyday/props/tools/ruler")
    return ("Yellow ruler 32 cm, standing on its edge. Mass: one flat blade. Cut: bevelled upper front edge, engraved ticks in three lengths, base line, hanging hole with a countersink, finger groove on the back."), tg, small([("Plastic", body, .3)], K)

@design("everyday/props/household/glue_bottle")
def glue_bottle():
    K = 11.0
    WH, WH_D, LAB, BLUE, ORG, ORG_D = "#f2f0e8", "#c9c6ba", "#bfe0f2", "#2a79c4", "#f4791f", "#c25408"
    def shell(d, c, n="body"):
        prof = [[0.001, 0], [.40+d, .001], [.47+d, .07], [.485+d, .18], [.462+d, .48], [.452+d, .68], [.468+d, .93], [.49+d, 1.10], [.47+d, 1.21], [.38+d, 1.32], [.25+d, 1.39], [.165+d, 1.43], [.16+d, 1.52]]
        return grp(n, [lathe("turn", [0, 0, 0], prof, c), span("flat", -.6, .6, -.1, 1.7, -.31-d, .31+d, c, mode="intersect", round=.0),
                       cyl("cheek_f", P(0, .8, -1.25), 1.57+d, 3, c, mode="intersect", blend=.07), cyl("cheek_b", P(0, .8, 1.25), 1.57+d, 3, c, mode="intersect", blend=.07)])
    bottle = [shell(0, WH), disc("foot_dish", (0, 0, 0), .26, .07, WH_D, mode="sub", round=.4),
              box("part_line", [.5, .75, 0], [.6, 1.6, .001], WH_D, mode="seam", blend=.012, mirror="x"),
              disc("neck_ring", (0, 1.50, 0), .20, .05, WH, round=.5), disc("neck", (0, 1.55, 0), .15, .10, WH)]
    label = [grp("sheet", [shell(.014, LAB), span("area", -.31, .31, .28, 1.02, 0, 1, LAB, mode="intersect", round=.16), {**shell(-.012, LAB, "inner"), "mode": "sub"}]),
             grp("drop", [shell(.026, BLUE), grp("shape", [disc("d", (0, .58, .3), .14, .8, BLUE, "z"), box("tipb", [0, .70, .3], [.198, .198, .8], BLUE, rotate=[0, 0, 45])], mode="intersect"), {**shell(.006, BLUE, "inner"), "mode": "sub"}]),
             grp("bar", [shell(.024, ORG), span("shape", -.22, .22, .32, .39, 0, 1, ORG, mode="intersect", round=.5), {**shell(.006, ORG, "inner"), "mode": "sub"}])]
    cap = [grp("collar", [disc("c", (0, 1.63, 0), .215, .22, WH, round=.1), grp("ribs", [box("r", [0, 0, 0], [.028, .20, .028], WH, round=.4)], at=[0, 1.63, 0], repeat=rad(24, .215, "y")),
                          disc("lip", (0, 1.52, 0), .235, .035, WH_D, round=.5)]),
           lathe("tip", [0, 0, 0], [[.001, 1.73], [.165, 1.731], [.17, 1.79], [.135, 1.81], [.10, 2.04], [.075, 2.10], [.001, 2.12]], ORG),
           grp("ridges", [box("r", [0, 0, 0], [.026, .20, .026], ORG, round=.4, rotate=[0, 0, 0])], at=[0, 1.88, 0], repeat=rad(12, .116, "y")),
           disc("twist_ring", (0, 1.775, 0), .185, .055, ORG_D, round=.4),
           box("slit", [0, 2.11, 0], [.16, .10, .024], "#7c3200", mode="sub")]
    tg = meta_tags("everyday/props/household/glue_bottle")
    return ("School glue bottle, 21 cm. Mass: a turned body flattened front and back. Cut: dished foot, mould line, cap slit. Added: raised label with a drop and a bar, neck ring, ribbed collar, orange twist tip with ridges; cap comes off."), tg, small([("Plastic", bottle, .3), ("Paper", label, .7), ("Plastic_cap", cap, .35)], K)

@design("everyday/props/tools/battery")
def battery():
    K = 100.0
    BODY, COP, COP_D, ST, ST_D, WH = "#2e343d", "#c97b2e", "#8f5418", "#c6ccd3", "#868e98", "#e9e6dc"
    R = .725
    sleeve = [lathe("lower", [0, 0, 0], [[.55, .14], [.66, .145], [.71, .19], [R, .28], [R, 3.40]], BODY),
              lathe("upper", [0, 0, 0], [[R, 3.385], [R, 4.62], [.71, 4.72], [.66, 4.775], [.56, 4.79]], COP),
              grp("band_groove", [disc("o", (0, 3.39, 0), R+.1, .045, COP_D), disc("i", (0, 3.39, 0), R-.022, 1, COP_D, mode="sub")], mode="sub"),
              grp("stripe", [disc("o", (0, 3.17, 0), R+.008, .13, WH), disc("i", (0, 3.17, 0), R-.05, 1, WH, mode="sub")]),
              grp("plus", [grp("m", [box("h", [0, 4.0, R-.005], [.34, .085, .06], WH, round=.2), box("v", [0, 4.0, R-.005], [.085, .34, .06], WH, round=.2)])]),
              disc("top_well", (0, 4.80, 0), .50, .16, COP_D, mode="sub"), disc("foot_well", (0, .13, 0), .53, .12, BODY, mode="sub")]
    steel = [disc("can", (0, 2.45, 0), R-.09, 4.55, ST_D),
             lathe("foot", [0, 0, 0], [[.50, .0], [.57, .05], [.57, .22]], ST), disc("foot_dish", (0, 0, 0), .42, .10, ST_D, mode="sub"), disc("foot_boss", (0, .06, 0), .27, .09, ST, round=.2),
             lathe("top", [0, 0, 0], [[.54, 4.62], [.54, 4.73], [.46, 4.79]], ST), disc("top_dish", (0, 4.81, 0), .40, .10, ST_D, mode="sub"), disc("top_boss", (0, 4.75, 0), .30, .06, ST, round=.3),
             lathe("nub", [0, 0, 0], [[.25, 4.72], [.25, 4.97], [.21, 5.03], [.001, 5.05]], ST),
             grp("vent", [disc("o", (0, 4.80, 0), .42, .05, ST_D), disc("i", (0, 4.80, 0), .36, 1, ST_D, mode="sub")], mode="sub")]
    tg = meta_tags("everyday/props/tools/battery")
    return ("One AA cell, true size 14.5 x 50.5 mm. Mass: a turned steel can. Added: wrapped two-colour sleeve with crimped edges, stripe and plus mark, inset top with raised nub, dished foot."), tg, small([("Plastic", sleeve, .35), ("Steel", steel, .28, .85)], K)

@design("everyday/props/tools/wrench")
def wrench():
    K = 10.0
    ST, ST_L, ST_D = "#b9c1ca", "#d3d9df", "#7f8893"
    XO, XR = .95, -1.02        # centres of the open head and the ring
    def mypoly(n, pts, c, y0, y1, **k):
        # plan outline (x, z), extruded upward
        kids = [span("stock", min(p[0] for p in pts)-.3, max(p[0] for p in pts)+.3, y0, y1, min(p[1] for p in pts)-.3, max(p[1] for p in pts)+.3, c)]
        cxm = sum(p[0] for p in pts)/len(pts); czm = sum(p[1] for p in pts)/len(pts)
        for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
            dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); nx, nz = dz/l, -dx/l
            if nx*((a[0]+b[0])/2-cxm)+nz*((a[1]+b[1])/2-czm) < 0: nx, nz = -nx, -nz
            kids.append(box(f"e{i}", P((a[0]+b[0])/2-nx*3, (y0+y1)/2, (a[1]+b[1])/2-nz*3), [6, 6, 6], c, rotate=[0, r4(math.degrees(math.atan2(-nz, nx))), 0], mode="intersect"))
        return grp(n, kids, **k)
    ANG = math.radians(15); u = (math.cos(ANG), math.sin(ANG)); v = (-u[1], u[0])      # the jaws' own direction
    def at_(a, b): return (XO+u[0]*a+v[0]*b, u[1]*a+v[1]*b)
    body = [mypoly("shank", [(XR+.20, -.105), (XO-.18, -.145), (XO-.18, .145), (XR+.20, .105)], ST, .045, .165),
            disc("head", (XO, .11, 0), .36, .17, ST, round=.28, blend=.0),
            disc("ring", (XR, .12, 0), .265, .21, ST, round=.3),
            mypoly("neck_o", [(XO-.55, -.11), (XO-.15, -.26), (XO-.15, .26), (XO-.55, .11)], ST, .045, .165, blend=.04),
            mypoly("neck_r", [(XR+.15, -.17), (XR+.48, -.09), (XR+.48, .09), (XR+.15, .17)], ST, .045, .165, blend=.04),
            # open jaws: parallel flats with a rounded floor
            mypoly("mouth", [at_(-.06, -.155), at_(.6, -.155), at_(.6, .155), at_(-.06, .155)], ST_D, -.2, .5, mode="sub", blend=.012),
            disc("mouth_floor", (at_(-.05, 0)[0], .1, at_(-.05, 0)[1]), .155, .6, ST_D, mode="sub"),
            # ring: twelve points from two hexagons
            S("polygon", "hex_a", P(XR, .12, 0), [.31, .5, .31], ST_D, points=6, mode="sub"),
            S("polygon", "hex_b", P(XR, .12, 0), [.31, .5, .31], ST_D, points=6, mode="sub", rotate=[0, 30, 0]),
            grp("chamfer_r", [disc("o", (XR, .225, 0), .19, .03, ST_L), disc("i", (XR, .225, 0), .172, .2, ST_L, mode="sub")], mode="sub"),
            grp("chamfer_r2", [disc("o", (XR, .015, 0), .19, .03, ST_L), disc("i", (XR, .015, 0), .172, .2, ST_L, mode="sub")], mode="sub"),
            # recessed panels in the shank
            box("panel_top", [-.05, .168, 0], [1.20, .05, .115], ST_D, mode="sub", round=.9),
            box("panel_bot", [-.05, .042, 0], [1.20, .05, .115], ST_D, mode="sub", round=.9),
            box("size_bar", [-.05, .143, 0], [.50, .012, .036], ST_L, round=.9)]
    tg = meta_tags("everyday/props/tools/wrench")
    return ("Combination wrench, 26 cm, lying flat. Mass: a forged shank with a thicker head at each end. Cut: open jaws set at 15 degrees with a round floor, twelve-point ring with chamfers, recessed panels on both faces."), tg, small([("Steel", body, .28, .85)], K)

@design("everyday/props/tech/plug")
def plug():
    K = 10.0
    WH, WH_D, WH_L, BR, BR_D, CORD, INS = "#eeede8", "#c4c3bd", "#f8f7f3", "#d4ac55", "#9a7a30", "#8b9097", "#3c3f45"
    R, Y = .19, .19
    Z0, Z1 = .08, .40       # back and front of the body
    body = [lathe("shell", [0, Y, 0], [[.12, Z0-.015], [.165, Z0], [.182, Z0+.05], [.175, Z0+.22], [.19, Z0+.24], [R, Z1-.012], [.172, Z1]], WH, rotate=[90, 0, 0]),
            grp("grip", [box("g", [0, 0, 0], [.035, .07, .19], WH_D, round=.9)], at=[0, Y, Z0+.13], repeat=rad(10, .188, "z"), mode="sub"),
            grp("face_ring", [disc("o", (0, Y, Z1), .135, .022, WH_D, "z"), disc("i", (0, Y, Z1), .115, .2, WH_D, "z", mode="sub")], mode="sub"),
            box("part", [0, Y, Z0+.245], [.6, .6, .001], WH_D, mode="seam", blend=.008),
            disc("screw_well", (0, Y+.19, Z0+.28), .028, .05, WH_D, mode="sub")]
    # insulated collars on the pins
    body += [disc("collar", (.095, Y, Z1+.037), .033, .085, INS, "z", round=.1) | {"mirror": "x"}]
    # strain relief
    body += [lathe("relief", [0, Y, 0], [[.052, -.14], [.062, -.10], [.085, .0], [.11, .08], [.12, .11]], WH_D, rotate=[90, 0, 0]),
             grp("rings", [disc("o", (0, 0, 0), .2, .018, "#9c9b96", "z"), disc("i", (0, 0, 0), .068, .2, "#9c9b96", "z", mode="sub")], at=[0, Y, -.01], repeat=lin(1, 1, 3, 0, 0, .04), mode="sub")]
    r = .032
    pts = [(0, Y, -.045), (0, Y-.015, -.13), (.02, .09, -.21), (.08, r, -.28), (.21, r, -.31), (.31, r, -.41), (.29, r, -.55), (.16, r, -.63), (-.02, r, -.63), (-.17, r, -.55), (-.22, r, -.42), (-.14, r, -.34), (-.04, r, -.36), (.01, r+.008, -.43)]
    pts = [(0, Y, -.045), (0, Y-.015, -.10), (.02, .09, -.16), (.09, r, -.20), (.23, r, -.19), (.32, r, -.26), (.31, r, -.35), (.20, r, -.40), (0, r, -.41), (-.20, r, -.39), (-.30, r, -.30), (-.28, r, -.20), (-.19, r, -.15)]
    body.append(spl("cord", [(x, y, z, r) for x, y, z in pts], CORD))
    body += [rod("cord_end", (-.19, r, -.15), (-.145, r, -.128), r*1.12, INS, rd=.25), rod("cord_core", (-.15, r, -.13), (-.118, r, -.114), .013, BR, rd=.3)]

    pins = [disc("pin", (.095, Y, Z1+.12), .0245, .20, BR, "z") | {"mirror": "x"}, ball("pin_tip", [.095, Y, Z1+.22], [.049, .049, .06], BR, mirror="x"),
            grp("slot", [box("s", [.095, Y, Z1+.17], [.012, .1, .09], BR_D, mirror="x")], mode="sub")]
    tg = meta_tags("everyday/props/tech/plug")
    return ("White two-pin plug with its grey cord, 9 cm. Mass: a turned body. Cut: finger grooves, face ring, parting line, rings in the strain relief, pin slots. Added: two round brass pins with insulated collars, tapered strain relief, a cord lying in a loop with a clean cut end."), tg, small([("Plastic", body, .35), ("Brass", pins, .3, .85)], K)

# ================================================================ write
def main(names):
    for t in names or list(FUN):
        path, fn = FUN[t]
        about, tg, layers = fn()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(ROOT/path/"candidates/c02.json", "w"), indent=1, default=float)
        print(path, "c02")

if __name__ == "__main__": main(sys.argv[1:])
