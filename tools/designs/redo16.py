"""REDO16: jeep, garage, refrigerator, bathtub, stroller, soap, towel, pillow, cereal, soup, wheat, snowball.
Usage: python tools/designs/redo16.py name[:cNN] ...   (writes candidates/cNN.json, default c02)"""
import copy, json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FUN, DIRS = {}, {}
def design(path):
    def f(fn):
        t = path.split("/")[-1]; DIRS[t] = path; FUN[t] = fn; return fn
    return f
def tags_of(path, layers, **k):
    """Tags of the present candidate with the layer table replaced."""
    d = json.loads((ROOT / path / "candidates" / "c01.json").read_text(encoding="utf-8")); t = d["tags"]; t["layers"] = layers; t.update(k); return d["about"], t
def r5(p): return [round(float(x), 5) for x in p]
def bx(n, at, size, c, r=0, **k): return box(n, r5(at), r5(size), c, round=r, **k)
def span(n, x0, x1, y0, y1, z0, z1, c, r=0, **k): return bx(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, r, **k)
def cy(n, at, r, h, c, rnd=0, axis=None, **k):
    if axis: k["axis"] = axis
    return cyl(n, r5(at), round(r, 5), round(h, 5), c, round=rnd, **k)
def cx(n, at, r, h, c, rnd=0, **k): return cy(n, at, r, h, c, rnd, "x", **k)
def cz(n, at, r, h, c, rnd=0, **k): return cy(n, at, r, h, c, rnd, "z", **k)
def el(n, at, d, c, **k): return ball(n, r5(at), r5(d), c, **k)
def rod(n, a, b, r, c, rnd=1, **k): return {"name": n, "brush": "cylinder", "from": r5(a), "to": r5(b), "radius": r, "color": c, "round": rnd, "blend": k.pop("blend", 0), **k}
def chain(n, pts, r, c, **k): return grp(n, [rod(f"{n}{i}", a, b, r, c) for i, (a, b) in enumerate(zip(pts, pts[1:]))], **k)
def torus(n, at, major, minor, c, axis="y", **k): return {"name": n, "preset": "torus", "at": r5(at), "major": major, "minor": minor, "axis": axis, "color": c, **k}
def spl(n, pts, c, **k): return {"name": n, "points": [r5(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def sub(x, **k): return {**x, "mode": "sub", **k}
def cut(x, **k): return {**x, "mode": "intersect", **k}
def unit(v):
    l = math.sqrt(sum(a*a for a in v)); return [a/l for a in v]
def half(n, p, nr, c, w=9, **k):
    """Keeps (intersect) what lies behind the plane through p with outward normal nr."""
    nr = unit(nr); x, z = aim(nr)   # local +y -> nr
    at = [p[i]-nr[i]*w/2 for i in range(3)]; k.setdefault("mode", "intersect")
    return grp(n, [box("half", [0, 0, 0], [w, w, w], c)], at=r5(at), rotate=r5([x, 0, z]), **k)
def aim(d):
    """(x, z) angles that turn local +y onto d (rotation order Rz Ry Rx)."""
    d = unit(d); return math.degrees(math.asin(max(-1, min(1, d[2])))), math.degrees(math.atan2(-d[0], d[1]))
def along(n, at, d, size, c, brush="sphere", **k):
    x, z = aim(d); return S(brush, n, r5(at), r5(size), c, rotate=r5([x, 0, z]), **k)

# ====================================================================== off-road car
def wheel(R, W, sx):
    """Tyre and rim in a frame whose axle is x, outer face +x."""
    TY, DK, RM, HB = "#24262a", "#151618", "#55703e", "#b9bdc1"
    lugs = lambda n, x, off: grp(n, [grp("ring", [bx("lug", [x, 0, 0], [W*.42, .062, .058], DK)], repeat=rad(18, R, "x"))], rotate=[off, 0, 0], mode="sub")
    tyre = [cx("casing", [0, 0, 0], R, W, TY, .34), cx("bore", [0, 0, 0], R*.62, 1, TY, mode="sub"), lugs("lugs_out", W*.36, 0), lugs("lugs_in", -W*.36, 10),
            grp("centre", [cx("o", [0, 0, 0], R*1.2, .022, DK), cx("i", [0, 0, 0], R-.022, .2, DK, mode="sub")], mode="sub"),
            grp("wall", [cx("o", [W/2, 0, 0], R*.82, .022, TY), cx("i", [W/2, 0, 0], R*.77, .2, TY, mode="sub")], mode="sub")]
    rim = [cx("barrel", [0, 0, 0], R*.635, W*.90, RM, .08), cx("well", [W*.5, 0, 0], R*.53, W*.55, "#2b3022", mode="sub"), cx("back", [-W*.5, 0, 0], R*.50, W*.5, "#2b3022", mode="sub"),
           cx("lip", [W*.42, 0, 0], R*.645, .03, RM, .5), cx("lip_hole", [W*.45, 0, 0], R*.56, .2, RM, mode="sub"),
           cx("face", [W*.20, 0, 0], R*.55, .05, RM, .2), grp("holes", [cx("hole", [W*.2, 0, 0], R*.11, .2, "#1c1f18")], repeat=rad(6, R*.36, "x"), mode="sub"),
           cx("hub", [W*.28, 0, 0], R*.17, .11, RM, .3), cx("cap", [W*.28+.055, 0, 0], R*.095, .05, HB, .5), grp("nuts", [cx("nut", [W*.25, 0, 0], .016, .045, HB, .3)], repeat=rad(6, R*.23, "x"))]
    return tyre, rim

@design("vehicles/props/vehicles/jeep")
def jeep():
    P, PD, BK, IN, SE, SD, CH = "#587534", "#3f5526", "#25282b", "#2c3324", "#7a4a2a", "#5e371f", "#c3c8cc"
    body = [span("tub", -.74, .74, .55, 1.12, -1.78, .62, P, .05),
            span("cabin", -.675, .675, .66, 2.0, -1.715, .47, IN, .03, mode="sub"),
            cx("wheel_house", [.63, .41, -1.15], .53, .22, IN, mirror="x"), cx("arch", [.82, .41, -1.15], .48, .50, BK, mode="sub", mirror="x"),
            span("under", -.9, .9, -.4, .55, -1.9, .7, BK, mode="sub"),
            span("door_way", .58, .9, .72, 1.6, -.56, .34, P, .28, mode="sub", mirror="x"),
            grp("door_lip", [grp("lip", [bx("o", [.73, 1.16, -.11], [.05, .98, .99], PD, .28), bx("i", [.73, 1.16, -.11], [.4, .88, .89], PD, .28, mode="sub"),
                                          span("below_rim", .6, .9, .5, 1.12, -.7, .5, PD, mode="intersect")])], mirror="x"),
            grp("rim_cap", [span("rail_r", .66, .76, 1.095, 1.135, -1.79, -.57, PD, .35), span("rail_f", .66, .76, 1.095, 1.135, .35, .62, PD, .35)], mirror="x"),
            span("rail_back", -.76, .76, 1.095, 1.135, -1.80, -1.70, PD, .35),
            span("tail_seam", -.60, .60, .70, 1.04, -1.83, -1.75, PD, .1, mode="seam", blend=.009),
            span("tail_handle", -.09, .09, .98, 1.01, -1.80, -1.75, BK, .4),
            grp("tail_hinges", [cx("hinge", [.46, .71, -1.785], .022, .12, PD, .3)], mirror="x"),
            # hood and grille
            grp("hood", [span("block", -.555, .555, .62, 1.2, .55, 1.66, P, .09), half("slope", [0, 1.14, .6], [0, 1, .075], P),
                         span("louver", .50, .62, .90, .93, 1.0, 1.04, IN, mode="sub", repeat=lin(1, 1, 5, 0, 0, .085), mirror="x")]),
            span("hood_line", -.47, .47, .9, 1.4, .66, 1.56, PD, .05, mode="seam", blend=.008),
            span("hood_side_line", -.62, .62, .905, .918, .62, 1.64, PD, mode="seam", blend=.008),
            span("hood_hinge", -.025, .025, 1.06, 1.15, .66, 1.54, PD, .5, mode="paint") if False else cz("hood_hinge", [0, 1.103, 1.1], .013, .9, PD, .4, rotate_=0) if False else span("cowl_hinge", -.45, .45, 1.10, 1.14, .57, .63, PD, .5),
            grp("latches", [bx("latch", [.558, .93, 1.40], [.035, .13, .05], BK, .3), bx("catch", [.562, .99, 1.40], [.042, .03, .075], BK, .4)], mirror="x"),
            span("grille_panel", -.60, .60, .60, 1.08, 1.62, 1.72, P, .16),
            span("grille_hole", -.27, .27, .73, .99, 1.66, 1.8, "#141615", .12, mode="sub"),
            cz("lamp_seats", [.42, .90, 1.72], .112, .05, IN, mode="sub", mirror="x"),
            grp("footwell", [span("tunnel", -.11, .11, .60, .80, -.7, .50, IN, .35)]),
            # flat mudguards
            grp("guard_front", [span("flat", .53, .98, .915, .962, .84, 1.58, P, .18),
                                 bx("nose", [.755, .87, 1.66], [.45, .045, .24], P, .18, rotate=[30, 0, 0]),
                                 bx("heel", [.755, .775, .72], [.45, .045, .40], P, .18, rotate=[-48, 0, 0]),
                                 span("inner", .53, .58, .66, .93, .62, 1.62, PD, .1)], mirror="x"),
            grp("guard_rear", [span("flat", .72, .985, .915, .962, -1.46, -.84, P, .18),
                                bx("front", [.852, .80, -.73], [.265, .045, .34], P, .18, rotate=[50, 0, 0]),
                                bx("back", [.852, .80, -1.57], [.265, .045, .34], P, .18, rotate=[-50, 0, 0])], mirror="x"),
            span("step", .70, .93, .545, .595, -.62, .66, BK, .2, mirror="x"),
            span("step_grip", .76, .90, .59, .615, -.56, .60, "#3b3f43", .2, mirror="x", ) ,
            # jerrycan
            grp("jerrycan", [bx("can", [.47, .86, -1.875], [.25, .36, .15], "#4d6530", .22), bx("cross", [0, 0, 0], [.022, .30, .03], PD) if False else
                             bx("cross_a", [.47, .84, -1.95], [.026, .30, .03], PD, mode="sub", rotate=[0, 0, 35]), bx("cross_b", [.47, .84, -1.95], [.026, .30, .03], PD, mode="sub", rotate=[0, 0, -35]),
                             bx("grip_hole", [.47, 1.045, -1.875], [.19, .08, .10], PD, .3), bx("grip_cut", [.47, 1.04, -1.875], [.14, .035, .3], PD, .3, mode="sub"),
                             cy("cap", [.56, 1.06, -1.875], .03, .06, BK, .3)]),
            span("can_tray", .33, .61, .655, .69, -1.97, -1.76, BK, .2)]
    bars = [# chassis, axles, springs
            span("rail", .30, .40, .46, .60, -1.80, 1.76, BK, .1, mirror="x"),
            *[span(f"cross{i}", -.38, .38, .47, .56, z-.05, z+.05, BK, .1) for i, z in enumerate((-1.6, -.4, .55, 1.62))],
            grp("axles", [grp("a", [cx("beam", [0, .42, 0], .045, 1.42, BK), el("diff", [-.08, .42, 0], [.22, .20, .22], BK), cx("hubs", [.66, .42, 0], .09, .09, "#4a4f54", .2, mirror="x")], at=[0, 0, z]) for z in (1.2, -1.15)]),
            grp("springs", [grp("s", [chain("leaf1", [(.35, .565, -.42), (.35, .485, -.18), (.35, .470, 0), (.35, .485, .18), (.35, .565, .42)], .018, "#3c4044"),
                                      chain("leaf2", [(.35, .475, -.22), (.35, .448, 0), (.35, .475, .22)], .016, "#3c4044"),
                                      bx("clamp", [.35, .45, 0], [.09, .11, .08], BK, .15)], at=[0, 0, z]) for z in (1.2, -1.15)], mirror="x"),
            cz("drive_shaft", [-.08, .43, .02], .032, 2.3, "#43484c"),
            bx("gearbox", [-.04, .52, .12], [.34, .20, .42], "#2e3236", .25),
            cz("exhaust", [.20, .45, -.95], .035, 1.7, "#5b5f63"), cz("muffler", [.20, .45, -.6], .07, .5, "#4a4e52", .4), cz("tip", [.20, .45, -1.84], .042, .12, "#8d9296", .2),
            # bumpers
            span("bumper", -.82, .82, .52, .66, 1.72, 1.86, BK, .25), span("bumper_cap", .70, .84, .51, .67, 1.70, 1.87, "#3b3f43", .3, mirror="x"),
            grp("tow", [torus("eye", [.34, .66, 1.82], .035, .012, "#8d9296", "x")], mirror="x"),
            span("bumper_rear", .28, .80, .54, .66, -1.90, -1.76, BK, .25, mirror="x"), cz("hitch", [0, .53, -1.86], .03, .14, "#8d9296", .3),
            span("hitch_mount", -.34, .34, .50, .57, -1.84, -1.78, BK, .2),
            # grille bars, lamp bezels
            *[span(f"grille_bar{i}", -.29, .29, y-.014, y+.014, 1.655, 1.70, "#9aa0a5", .45) for i, y in enumerate((.772, .832, .892, .952))],
            span("grille_post", -.012, .012, .73, .99, 1.66, 1.69, "#9aa0a5", .3),
            grp("bezels", [cz("bezel", [.42, .90, 1.715], .11, .055, CH, .3), cz("bezel_in", [.42, .90, 1.75], .082, .05, CH, mode="sub"), bx("guard_bar", [.42, .90, 1.765], [.19, .016, .016], BK, .5)], mirror="x"),
            # roll bar
            grp("hoop", [rod("post", (.665, 1.05, -.66), (.66, 1.82, -.68), .036, BK), rod("bend", (.66, 1.82, -.68), (.58, 1.885, -.69), .036, BK), rod("brace", (.64, 1.82, -.72), (.665, 1.11, -1.62), .032, BK),
                         rod("fore", (.64, 1.82, -.66), (.66, 1.725, .46), .026, BK), bx("foot", [.69, 1.13, -.66], [.11, .04, .11], BK, .3), bx("foot2", [.69, 1.13, -1.62], [.10, .04, .11], BK, .3)], mirror="x"),
            rod("top", (-.60, 1.885, -.69), (.60, 1.885, -.69), .036, BK), rod("mid", (-.66, 1.45, -.67), (.66, 1.45, -.67), .024, BK),
            # windscreen fittings, mirrors
            grp("pivots", [cx("pivot", [.71, 1.15, .565], .03, .08, BK, .3), bx("pivot_foot", [.70, 1.125, .565], [.06, .05, .09], BK, .2), cx("knob", [.755, 1.15, .565], .018, .03, CH, .4)], mirror="x"),
            grp("mirrors", [rod("arm", (.70, 1.36, .53), (.86, 1.40, .50), .014, BK), bx("head", [.89, 1.45, .50], [.07, .17, .12], BK, .45), bx("face", [.89, 1.45, .438], [.052, .14, .02], "#9fb6c2", .3)], mirror="x"),
            grp("wipers", [rod("w", (.10, 1.175, .595), (.45, 1.25, .580), .011, BK), cz("boss", [.10, 1.175, .59], .022, .05, BK, .3)], mirror="x"),
            # dash and steering
            span("dash", -.66, .66, .93, 1.085, .40, .50, "#33383c", .25),
            grp("gauges", [cz("g", [.35, 1.03, .40], .045, .02, CH, .3), cz("g_face", [.35, 1.03, .39], .032, .02, "#e8e6da", .2), cz("g2", [.20, 1.02, .40], .032, .02, CH, .3), cz("g3", [-.35, 1.02, .40], .03, .02, CH, .3)]),
            grp("steering", [torus("wheel", [0, 0, 0], .17, .022, BK), cy("hub", [0, -.01, 0], .045, .04, BK, .4), *[rod(f"spoke{a}", (0, -.01, 0), (.17*math.cos(math.radians(a)), 0, .17*math.sin(math.radians(a))), .012, BK) for a in (0, 180, 90)]], at=[.35, 1.12, .17], rotate=[-58, 0, 0]),
            rod("column", (.35, 1.11, .18), (.35, .98, .43), .022, BK),
            rod("lever", (0, .76, .05), (0, 1.02, -.02), .014, "#8d9296"), el("lever_knob", [0, 1.03, -.022], [.06]*3, BK), rod("lever2", (-.07, .76, .1), (-.09, .96, .08), .012, "#8d9296"), el("knob2", [-.09, .97, .079], [.045]*3, "#8c2f22"),
            # spare mount and rim
            cz("mount", [-.20, 1.02, -1.83], .09, .12, BK, .15), cz("spare_dish", [-.20, 1.02, -1.91], .24, .08, "#55703e", .2), cz("spare_well", [-.20, 1.02, -1.96], .19, .05, "#3c4f2b", mode="sub"),
            cz("spare_hub", [-.20, 1.02, -1.94], .085, .07, "#55703e", .3), grp("spare_nuts", [cz("nut", [0, 0, 0], .016, .04, CH, .3)], at=[-.20, 1.02, -1.975], repeat=rad(6, .13, "z"))]
    seats = []
    for sx in (.36, -.36):
        seats.append(grp("seat", [bx("cushion", [0, .87, -.20], [.46, .15, .46], SE, .45), bx("back", [0, 1.18, -.44], [.46, .56, .13], SE, .45, rotate=[-9, 0, 0]),
                                  grp("ribs", [bx("rib", [0, .945, -.19], [.018, .03, .38], SD, repeat=lin(3, 1, 1, .10, 0, 0))], mode="sub"),
                                  grp("back_ribs", [bx("rib", [0, 1.20, -.373], [.018, .40, .03], SD, repeat=lin(3, 1, 1, .10, 0, 0))], mode="sub"),
                                  bx("bolster", [.21, .915, -.19], [.085, .12, .46], SD, .6, mirror="x"), bx("side", [.215, 1.18, -.43], [.075, .50, .15], SD, .6, mirror="x", rotate=[-9, 0, 0]),
                                  bx("base", [0, .73, -.22], [.34, .18, .36], SD, .15)], at=[sx, 0, 0]))
    seats += [bx("rear_cushion", [0, .99, -1.18], [1.02, .14, .44], SE, .45), bx("rear_back", [0, 1.27, -1.45], [1.02, .50, .13], SE, .45, rotate=[-8, 0, 0]),
              bx("rear_base", [0, .79, -1.18], [.98, .30, .36], SD, .12), bx("rear_seam", [0, 1.06, -1.18], [.02, .03, .40], SD, mode="seam", blend=.012)]
    def screen(kids): return grp("screen", kids, at=[0, 1.12, .565], rotate=[-9, 0, 0])
    frame = screen([bx("frame", [0, .34, 0], [1.40, .66, .055], P, .12), bx("open", [0, .355, 0], [1.26, .50, .3], PD, .12, mode="sub"), bx("seal", [0, .355, .028], [1.285, .525, .012], BK, .12, mode="seam", blend=.008)])
    glass = screen([bx("pane", [0, .355, 0], [1.28, .52, .018], "#8fb3c4", .1)])
    lamps = [grp("heads", [cz("lens", [.42, .90, 1.71], .086, .055, "#f4efd6", .5)], mirror="x"),
             grp("blinkers", [bx("blink", [.44, .715, 1.722], [.12, .055, .035], "#e58a1f", .5)], mirror="x"),
             grp("tails", [bx("tail", [.665, .90, -1.79], [.09, .17, .045], "#c22d22", .35), bx("tail_low", [.665, .775, -1.79], [.09, .06, .045], "#e58a1f", .4)], mirror="x")]
    spare = []
    ty, _ = wheel(.38, .23, 1); spare = [grp("spare", ty, at=[-.20, 1.02, -1.915], rotate=[0, 90, 0])]
    Ls = [L("Steel", [grp("Body", body), frame], .4, .35), L("Steel_bars", bars, .5, .5), L("Leather_seats", seats, .7), L("Clear_glass", [glass], .08, .1), L("Plastic_lamps", lamps, .25), L("Rubber_spare", spare, .9)]
    for i, (sx, z) in enumerate(((1, 1.2), (-1, 1.2), (1, -1.15), (-1, -1.15)), 1):
        ty, rm = wheel(.42, .28, sx); at = dict(at=[sx*.84, .42, z], rotate=[0, 0 if sx > 0 else 180, 0])
        Ls += [L(f"Rubber_wheel_{i}", [grp("tyre", ty, **at)], .9), L(f"Steel_wheel_{i}", [grp("rim", rm, **at)], .4, .5)]
    d = json.loads((ROOT / DIRS["jeep"] / "candidates/c01.json").read_text(encoding="utf-8")); t = d["tags"]
    return "Open green off-road car: tub with lipped door openings, flat mudguards, fold-down windscreen, roll bar, seats and wheel, wide barred grille, spare and jerrycan at the back, ladder frame with axles and leaf springs.", t, Ls

# ====================================================================== garage
@design("everyday/architecture/buildings/garage")
def garage():
    from redo01 import slope, both, rakes, under, bricks
    BR, MO, ST, TR, RF, RF2, GAP, DR, DK, ME, CO = "#a7543d", "#c4b39d", "#cfc8b8", "#ece7da", "#57606d", "#4b535f", "#2f343c", "#e4e2dc", "#3b3f44", "#8d9398", "#a9a7a0"
    X, z0, z1 = 2.0, -3.1, 1.9; zc, dp = (z0+z1)/2, z1-z0; pit = 32; T = math.tan(math.radians(pit)); eave = 2.55; ridge = eave+X*T
    holes = lambda c: [span("door_way", -1.35, 1.35, .10, 2.25, z1-.5, z1+.5, c, mode="sub"),
                       span("win_r", X-.5, X+.5, 1.05, 1.95, -.35, .75, c, mode="sub"), span("side_door", X-.5, X+.5, .10, 2.15, -2.45, -1.45, c, mode="sub"),
                       span("win_l", -X-.5, -X+.5, 1.05, 1.95, -1.15, -.05, c, mode="sub"), span("win_back", -.45, .45, 1.15, 1.95, z0-.5, z0+.5, c, mode="sub")]
    wall = under("walls", X, pit, ridge, dp, BR, "z", at=[0, 0, zc], y0=.05, drop=.04)
    core = under("core", X-.022, pit, ridge, dp-.044, MO, "z", at=[0, 0, zc], y0=0, drop=.02)
    inner = under("inside", X-.22, pit, ridge-.22*T-.02, dp-.44, "#b9ac97", "z", at=[0, 0, zc], y0=.0, drop=.14); inner["mode"] = "sub"
    brick = [wall, inner, *holes(MO), bricks([core], (-X, X), (.05, ridge+.1), (z0, z1), MO, h=.15, w=.44, j=.018)]
    gable_vent = lambda z, f: [span("vent_hole", -.19, .19, 2.90, 3.20, z-.04, z+.04, DK, mode="sub")]
    brick += gable_vent(z1, 1) + gable_vent(z0, -1)
    # concrete: floor, drive, quoins, sills, lintels
    conc = [span("floor", -X-.10, X+.10, 0, .11, z0-.10, z1+.06, CO, .02),
            span("drive", -1.55, 1.55, 0, .085, z1, 3.55, CO, .03), span("joint_a", -2, 2, .05, .2, 2.44, 2.46, "#77756f", mode="sub"), span("joint_b", -2, 2, .05, .2, 3.0, 3.02, "#77756f", mode="sub"), span("joint_c", -.008, .008, .05, .2, 1.96, 3.7, "#77756f", mode="sub")]
    q = []
    n = 0; y = .11
    while y < eave-.25:
        a, b = (.36, .24) if n % 2 == 0 else (.24, .36)
        for sx in (1, -1):
            for zz, d in ((z1, -1), (z0, 1)):
                q.append(span(f"quoin{n}_{sx}{d}", sx*(X-a) if sx > 0 else -X-.028, X+.028 if sx > 0 else -X+a, y+.012, y+.278, min(zz-d*.028, zz+d*b), max(zz-d*.028, zz+d*b), ST, .1))
        y += .29; n += 1
    conc += q + [span("lintel", -1.52, 1.52, 2.25, 2.43, z1-.12, z1+.035, ST, .08),
                 *[span(f"sill{i}", x-.11, x+.11, .97, 1.05, a-.08, b+.08, ST, .15) for i, (x, a, b) in enumerate(((X, -.35, .75), (-X, -1.15, -.05)))],
                 span("sill_back", -.53, .53, 1.07, 1.15, z0-.09, z0+.1, ST, .15),
                 span("step", X-.05, X+.42, 0, .09, -2.55, -1.35, CO, .08)]
    # trim: windows, side door, door jambs, fascia, shelves
    def window(w, h, at, yaw):
        k = [bx("frame", [0, 0, -.06], [w+.06, h+.06, .10], TR, .05), bx("light", [0, 0, -.06], [w-.12, h-.12, .4], TR, mode="sub"),
             bx("mullion", [0, 0, -.06], [.045, h-.08, .06], TR), bx("transom", [0, 0, -.06], [w-.08, .045, .06], TR),
             bx("head", [0, h/2+.085, .0], [w+.20, .11, .07], TR, .15)]
        return grp("window", k, at=at, rotate=[0, yaw, 0])
    wins = [((X, 1.50, .20), 90, 1.10, .90), ((-X, 1.50, -.60), -90, 1.10, .90), ((0, 1.55, z0), 180, .90, .80)]
    wood = [window(w, h, list(a), yaw) for a, yaw, w, h in wins]
    glass = [grp("pane", [bx("pane", [0, 0, -.075], [w-.08, h-.08, .025], "#8fb0bf")], at=list(a), rotate=[0, yaw, 0]) for a, yaw, w, h in wins]
    wood.append(grp("side_door", [bx("jamb", [0, 1.11, -.10], [1.08, 2.12, .12], TR, .02), bx("opening", [0, 1.07, -.10], [.92, 2.0, .4], TR, mode="sub"),
                                  bx("leaf", [0, 1.075, -.12], [.93, 2.0, .06], "#5f7d6a", .02), bx("panel_hi", [0, 1.55, -.08], [.66, .72, .05], "#4c6856", mode="sub"),
                                  bx("panel_lo", [0, .62, -.08], [.66, .72, .05], "#4c6856", mode="sub"), bx("field_hi", [0, 1.55, -.105], [.52, .58, .035], "#5f7d6a", .2), bx("field_lo", [0, .62, -.105], [.52, .58, .035], "#5f7d6a", .2),
                                  bx("rose", [.34, 1.07, -.085], [.07, .16, .03], DK, .3), rod("lever", (.34, 1.09, -.05), (.20, 1.09, -.05), .018, DK), rod("stub", (.34, 1.09, -.10), (.34, 1.09, -.05), .016, DK),
                                  bx("head", [0, 2.24, .0], [1.2, .11, .07], TR, .15)], at=[X, 0, -1.95], rotate=[0, 90, 0]))
    wood += [span("jamb", 1.30, 1.44, .08, 2.29, z1-.14, z1+.045, TR, .06, mirror="x"), span("head_trim", -1.44, 1.44, 2.20, 2.30, z1-.02, z1+.05, TR, .08)]
    # gable vents
    for i, (z, d) in enumerate(((z1, 1), (z0, -1))):
        wood.append(grp(f"vent{i}", [bx("frame", [0, 3.05, -.01*d], [.50, .42, .09], TR, .08), bx("open", [0, 3.05, .0], [.36, .28, .3], DK, mode="sub"),
                                     grp("slats", [bx("slat", [0, 3.05, -.02*d], [.40, .045, .07], TR, rotate=[25*d, 0, 0], repeat=lin(1, 1, 1, 0, 0, 0))]),
                                     bx("slat_hi", [0, 3.135, -.02*d], [.40, .045, .07], TR, rotate=[25*d, 0, 0]), bx("slat_lo", [0, 2.965, -.02*d], [.40, .045, .07], TR, rotate=[25*d, 0, 0])], at=[0, 0, z]))
    # shelves inside, along the back and the left wall
    wood += [span(f"shelf_back{i}", -1.78, .9, y, y+.05, z0+.20, z0+.62, "#a07a4e", .05) for i, y in enumerate((.72, 1.32, 1.92))]
    wood += [span(f"post{i}", x, x+.07, .10, 2.05, z0+.56, z0+.63, "#84623d", .05) for i, x in enumerate((-1.79, -.47, .83))]
    for i, (x, y, w, h, c) in enumerate(((-1.45, .77, .42, .32, "#b08a5c"), (-.95, .77, .38, .24, "#9a7248"), (.3, .77, .5, .36, "#b08a5c"), (-1.3, 1.37, .5, .28, "#9a7248"), (-.1, 1.37, .34, .34, "#c09a6a"), (.45, 1.37, .28, .20, "#9a7248"), (-.7, 1.97, .55, .22, "#b08a5c"), (-1.4, .11, .55, .45, "#9a7248"), (.1, .11, .46, .38, "#c09a6a"))):
        wood.append(grp(f"crate{i}", [bx("crate", [0, h/2, 0], [w, h, .34], c, .06), bx("band", [0, h*.55, .17], [w+.02, .02, .03], "#6d5032", mode="sub"), bx("lid_line", [0, h*.86, 0], [w+.01, .012, .36], "#6d5032", mode="seam", blend=.01)], at=[x, y, z0+.42]))
    # roof
    l = (X+.34)/math.cos(math.radians(pit)); W = dp+.60; top = ridge+.10
    roof = [both("roof", slope(W, l, RF, RF2, GAP, row=.26, tile=.34), [0, top, zc], pit, "z"),
            cz("ridge_cap", [0, top+.03, zc], .085, W+.03, "#3c434d", .1), *[cz(f"ridge_joint{i}", [0, top+.03, zc-W/2+.35+i*.45], .096, .035, "#4b535f", .3) for i in range(12)]]
    wood.append(both("rakes", rakes(W+.04, l+.02, TR, .17, .07), [0, top, zc], pit, "z"))
    wood.append(both("soffit", [bx("fascia", [0, -.14, l-.04], [W-.02, .16, .06], TR, .1)], [0, top, zc], pit, "z"))
    ey = top-l*math.sin(math.radians(pit)); ex = X+.34
    steel = [grp("gutter", [cz("trough", [ex+.06, ey-.09, zc], .085, W, ME, .05), cz("hollow", [ex+.06, ey-.065, zc], .062, W-.08, "#5b6167", mode="sub"), span("open", ex-.0, ex+.12, ey-.075, ey+.08, z0-.26, z1+.26, "#5b6167", mode="sub"),
                            rod("pipe_top", (ex+.06, ey-.15, z0-.1), (X+.09, ey-.45, z0+.10), .045, ME), rod("pipe", (X+.09, ey-.45, z0+.10), (X+.09, .25, z0+.10), .045, ME), rod("shoe", (X+.09, .25, z0+.10), (X+.22, .10, z0+.10), .045, ME),
                            span("strap", X-.02, X+.11, .9, .94, z0+.04, z0+.16, ME, .2), span("strap2", X-.02, X+.11, 1.8, 1.84, z0+.04, z0+.16, ME, .2)], mirror="x"),
             # rails of the sectional door
             grp("rails", [span("track_up", 1.39, 1.45, .11, 2.20, z1-.27, z1-.215, "#6d747b"), chain("bend", [(1.42, 2.18, z1-.25), (1.42, 2.33, z1-.34), (1.42, 2.40, z1-.52)], .03, "#6d747b"),
                           span("track_run", 1.39, 1.45, 2.37, 2.43, z1-2.75, z1-.5, "#6d747b"), span("hanger", 1.39, 1.45, 2.40, 2.62, z1-2.73, z1-2.67, "#6d747b"),
                           span("bracket", 1.42, 1.80, 2.58, 2.62, z1-2.73, z1-2.67, "#6d747b"), span("fix_lo", 1.34, 1.42, .5, .54, z1-.29, z1-.10, "#6d747b"), span("fix_hi", 1.34, 1.42, 1.6, 1.64, z1-.29, z1-.10, "#6d747b")], mirror="x"),
             cz("opener_rail", [0, 2.55, z1-1.6], .022, 2.9, "#5b6167"), span("opener", -.20, .20, 2.46, 2.66, z1-3.3, z1-2.95, "#cfd1d3", .25), span("opener_hang", -.02, .02, 2.62, 3.0, z1-3.14, z1-3.10, "#6d747b"),
             cx("spring", [0, 2.36, z1-.24], .05, 2.2, "#4a4f55", .2), grp("coils", [cx("coil", [0, 2.36, z1-.24], .063, .018, "#3b3f44", .3, repeat=lin(1, 1, 1, 0, 0, 0))]),
             cx("shaft", [0, 2.36, z1-.24], .018, 2.86, "#8d9398")]
    # the door, open: one section still in the head of the opening, the rest level under the ceiling
    def section(n, at, tilt, extra=()):
        return grp(n, [bx("panel", [0, 0, 0], [2.74, .56, .05], DR, .12), grp("ribs", [bx("rib", [0, 0, .026], [2.8, .028, .025], "#b9b7b0", repeat=lin(1, 3, 1, 0, .14, 0))], mode="sub"),
                       bx("field", [-.88, 0, .03], [.012, .60, .02], "#b9b7b0", mode="sub", repeat=lin(1, 1, 1, 0, 0, 0)), bx("field2", [.88, 0, .03], [.012, .60, .02], "#b9b7b0", mode="sub"),
                       cx("roller", [1.40, -.22, -.04], .035, .08, "#3b3f44", .3, mirror="x"), bx("hinge", [.9, .27, -.035], [.10, .09, .02], "#8d9398", .2, mirror="x"), *extra], at=at, rotate=[tilt, 0, 0])
    door = [section("low", [0, 2.02, z1-.19], 0, [bx("handle", [0, -.20, .05], [.30, .045, .05], DK, .45), bx("seal", [0, -.29, 0], [2.74, .045, .07], DK, .4)]),
            section("mid", [0, 2.30, z1-.42], -55), section("run1", [0, 2.42, z1-.90], -90), section("run2", [0, 2.42, z1-1.47], -90), section("run3", [0, 2.42, z1-2.04], -90)]
    about, t = tags_of(DIRS["garage"], {"Concrete": {"material": "concrete"}, "Brick": {"material": "brick", "hollow": True}, "Lumber_trim": {"material": "lumber"}, "Clear_glass": {"material": "clear_glass"}, "Roof_tile": {"material": "roof_tile"}, "Steel_door": {"material": "steel"}, "Steel_rails": {"material": "steel"}})
    t["parts"] = {"door": {"layers": ["Steel_door"], "joint": "slide", "pivot": [0, 2.3, round(z1-.4, 3)], "axis": [0, 0, 1]}}
    Ls = [L("Concrete", conc, .9), L("Brick", [grp("Brick", brick)], .85), L("Lumber_trim", wood, .65), L("Clear_glass", glass, .08, .1), L("Roof_tile", roof, .8), L("Steel_door", door, .45, .4), L("Steel_rails", steel, .45, .6)]
    return "Small brick garage with stone quoins, tiled gable roof with gutters, sectional door run up under the ceiling on its rails, windows, side door, slab drive and shelves inside.", t, Ls

# ====================================================================== refrigerator
@design("everyday/props/furniture/refrigerator")
def refrigerator():
    ST, SD, LN, LS, GK, DK, CH, GL = "#c3c7cb", "#9aa0a6", "#e9ecee", "#cfd8dd", "#55595e", "#2c2f33", "#e3e6e9", "#b8cfd8"
    W, H, zf = .72, 1.80, .27
    X = W/2
    cab = [span("shell", -X, X, .10, H, -.35, zf, ST, .06),
           span("room", -X+.045, X-.045, .715, H-.045, -.305, .5, LN, .03, mode="sub"),
           span("freezer_room", -X+.045, X-.045, .145, .665, -.305, .5, LN, .03, mode="sub"),
           span("back_panel", -X+.06, X-.06, .2, H-.1, -.37, -.34, SD, .02, mode="sub"),
           grp("feet", [cy("foot", [X-.07, .035, .20], .028, .07, DK, .15), cy("glide", [X-.07, .006, .20], .036, .012, DK, .3)], mirror="x"),
           grp("feet_b", [cy("foot", [X-.07, .06, -.29], .035, .12, DK, .2), cx("roller", [X-.07, .035, -.29], .035, .05, DK, .4)], mirror="x"),
           span("kick", -X+.015, X-.015, .035, .115, .235, .285, DK, .1),
           grp("grille", [bx("slot", [0, .075, .29], [.038, .048, .03], "#101113", .3, repeat=lin(13, 1, 1, .048, 0, 0))], mode="sub"),
           grp("hinge_top", [bx("plate", [X-.06, H+.006, .29], [.09, .018, .11], SD, .3), cy("pin", [X-.035, H+.018, .325], .016, .03, SD, .3)]),
           grp("hinge_mid", [bx("plate", [X-.045, .69, .29], [.075, .016, .09], SD, .2)]),
           bx("coil_box", [0, .30, -.36], [.5, .28, .03], DK, .1)]
    liner = [grp("lining", [span("o", -X+.038, X-.038, .71, H-.038, -.31, .258, LN, .03), span("i", -X+.065, X-.065, .735, H-.065, -.283, .5, LN, .04, mode="sub")]),
             grp("lining_f", [span("o", -X+.038, X-.038, .138, .672, -.31, .258, LN, .03), span("i", -X+.065, X-.065, .163, .647, -.283, .5, LN, .04, mode="sub")])]
    for i, y in enumerate((1.02, 1.28, 1.52)):
        liner += [span(f"shelf{i}", -X+.055, X-.055, y, y+.016, -.29, .20, GL, .2), span(f"lip{i}", -X+.055, X-.055, y-.004, y+.026, .19, .212, "#f4f6f7", .5)]
    liner += [grp("crisper", [bx("drawer", [.146, .825, -.04], [.285, .17, .46], LS, .15), bx("well", [.146, .87, -.04], [.25, .17, .42], LS, .1, mode="sub"), bx("pull", [.146, .875, .195], [.16, .025, .02], "#f4f6f7", .4)], mirror="x"),
              span("crisper_top", -X+.055, X-.055, .915, .932, -.29, .21, GL, .2),
              grp("freezer_drawers", [bx("drawer", [0, .28, -.03], [.58, .19, .45], LS, .1), bx("well", [0, .33, -.03], [.54, .19, .41], LS, .08, mode="sub"), bx("grip", [0, .365, .20], [.2, .03, .03], "#f4f6f7", .4)]),
              span("freezer_shelf", -X+.055, X-.055, .44, .456, -.29, .21, GL, .2),
              bx("light", [0, H-.072, -.1], [.14, .025, .06], "#f9f3d8", .5), grp("vents", [bx("v", [0, 1.68, -.285], [.22, .012, .02], SD, repeat=lin(1, 4, 1, 0, .025, 0))], mode="sub")]
    def door(y0, y1, dispenser, freezer):
        h = y1-y0; ym = (y0+y1)/2
        leaf = [span("leaf", -X+.004, X-.004, y0, y1, zf+.016, zf+.086, ST, .30)]
        if dispenser:
            leaf += [bx("recess", [-.01, 1.20, zf+.09], [.22, .31, .085], "#4b5056", .22, mode="sub"),
                     bx("surround", [-.01, 1.235, zf+.086], [.255, .42, .02], DK, .2, mode="seam", blend=.009),
                     bx("panel", [-.01, 1.405, zf+.083], [.20, .07, .014], "#23262a", .3),
                     *[bx(f"button{i}", [-.07+i*.06, 1.405, zf+.092], [.03, .022, .01], "#8fd0e6" if i == 1 else SD, .5) for i in range(3)],
                     bx("paddle", [-.01, 1.17, zf+.055], [.075, .12, .018], SD, .4, rotate=[-8, 0, 0]), bx("spout", [-.01, 1.315, zf+.062], [.07, .04, .05], DK, .35),
                     bx("tray", [-.01, 1.055, zf+.086], [.20, .02, .045], SD, .3), bx("tray_slots", [-.01, 1.067, zf+.095], [.012, .012, .03], DK, mode="sub", repeat=lin(6, 1, 1, .028, 0, 0))]
        if freezer:
            y = y1-.10; leaf += [rod("bar", (-.24, y, zf+.135), (.24, y, zf+.135), .018, CH)]
            leaf += [grp("posts", [cz("post", [.215, y, zf+.105], .014, .055, SD, .1), cz("collar", [.215, y, zf+.09], .021, .016, SD, .3)], mirror="x")]
        else:
            x = -X+.065; leaf += [rod("bar", (x, .86, zf+.135), (x, 1.56, zf+.135), .018, CH)]
            leaf += [grp(f"post{i}", [cz("post", [x, y, zf+.105], .014, .055, SD, .1), cz("collar", [x, y, zf+.09], .021, .016, SD, .3)]) for i, y in enumerate((.90, 1.52))]
        leaf += [cy("hinge_pin", [X-.035, y1-.002 if not freezer else y1, zf+.052], .02, .024, SD, .3)]
        rubber = [grp("seal", [span("o", -X+.022, X-.022, y0+.018, y1-.018, zf-.002, zf+.022, GK, .12), span("i", -X+.058, X-.058, y0+.054, y1-.054, zf-.1, zf+.1, GK, .1, mode="sub")])]
        inner = [grp("inner_pan", [span("p", -X+.066, X-.066, y0+.062, y1-.062, zf-.006, zf+.022, LN, .3)])]
        ys = (y0+.11, y0+.33) if freezer else (y0+.13, y0+.40, y0+.82)
        for i, y in enumerate(ys):
            if dispenser and y0+.6 < y: y = 1.52
            inner.append(grp(f"rack{i}", [span("floor", -.25, .25, y, y+.014, zf-.078, zf+.004, LN, .2), span("front", -.25, .25, y+.045, y+.066, zf-.08, zf-.062, LS, .4),
                                          span("end", .236, .252, y, y+.066, zf-.08, zf+.004, LS, .3, mirror="x")]))
        return leaf, rubber, inner
    d, dr, di = door(.715, H-.004, True, False); f, fr, fi = door(.12, .668, False, True)
    about, t = tags_of(DIRS["refrigerator"], {"Steel": {"material": "steel", "hollow": True}, "Plastic_liner": {"material": "plastic"}, "Steel_door": {"material": "steel", "hollow": True}, "Rubber_door": {"material": "rubber"}, "Plastic_door": {"material": "plastic"},
                                          "Steel_door_freezer": {"material": "steel", "hollow": True}, "Rubber_door_freezer": {"material": "rubber"}, "Plastic_door_freezer": {"material": "plastic"}})
    t["parts"] = {"door": {"layers": ["Steel_door", "Rubber_door", "Plastic_door"], "joint": "hinge", "pivot": [round(X-.035, 3), 1.25, .325], "axis": [0, 1, 0]},
                  "freezer_door": {"layers": ["Steel_door_freezer", "Rubber_door_freezer", "Plastic_door_freezer"], "joint": "hinge", "pivot": [round(X-.035, 3), .39, .325], "axis": [0, 1, 0]}}
    Ls = [L("Steel", [grp("Cabinet", cab)], .35, .7), L("Plastic_liner", liner, .5), L("Steel_door", [grp("Door", d)], .3, .75), L("Rubber_door", dr, .85), L("Plastic_door", di, .5),
          L("Steel_door_freezer", [grp("Door", f)], .3, .75), L("Rubber_door_freezer", fr, .85), L("Plastic_door_freezer", fi, .5)]
    return "Two-door refrigerator: fridge door with water dispenser above, freezer door below, long bar handles, seals, hinges, feet and vent grille; hollow with shelves, drawers and door racks.", t, Ls

# ====================================================================== bathtub
@design("everyday/props/furniture/bathtub")
def bathtub():
    EN, IN, CH, CD = "#f2f1ec", "#e8ecec", "#c6ccd2", "#8b939b"
    Yc, zf, yf, ym, zb, yb = .80, .83, .60, .545, -.83, .755
    # circle through the rim line (z, y): the wall is cut above it
    import numpy as np
    P = [(zb, yb), (.08, ym), (zf, yf)]
    A = np.array([[P[1][0]-P[0][0], P[1][1]-P[0][1]], [P[2][0]-P[0][0], P[2][1]-P[0][1]]])*2; b = [P[i][0]**2+P[i][1]**2-P[0][0]**2-P[0][1]**2 for i in (1, 2)]
    z0, y0 = np.linalg.solve(A, b); R = math.hypot(z0-zf, y0-yf)
    rim_y = lambda z: y0-math.sqrt(R*R-(z-z0)**2)
    def bowl(g, c): return [el("belly", [0, Yc, 0], [2*(.40+g), 2*(Yc-.12+g), 2*(.86+g)], c), cut(el("plan", [0, Yc, 0], [2*(.385+g), 40, 2*(.838+g)], c)) if False else cut(cy("plan", [0, .6, 0], .5, 2, c), size=[2*(.385+g), 2, 2*(.838+g)])]
    shell = [*bowl(0, EN), grp("hollow", bowl(-.034, IN), mode="sub"), sub(cx("top", [0, float(y0), float(z0)], float(R), 2, EN))]
    a, bz = .372, .822
    pts = []
    n = 24
    for i in range(n+2):
        t = 2*math.pi*(i % n)/n; x, z = a*math.cos(t), bz*math.sin(t)
        pts.append([x, rim_y(z), z, .033])
    enamel = [grp("tub", shell), spl("rim", pts, EN, blend=.018)]
    enamel += [grp("pads", [el("pad", [.235, .245, z], [.13, .14, .15], EN, blend=.05) for z in (-.52, .52)])] if False else []
    enamel[0:1] = [grp("tub", shell)]
    feet = []
    for i, z in enumerate((.50, -.50)):
        kids = [el("mount", [.225, .235, z], [.11, .12, .13], CH), el("shell_leaf", [.262, .212, z], [.07, .12, .11], CH, blend=.02),
                spl("leg", [[.235, .23, z, .045], [.295, .175, z*1.035, .033], [.285, .11, z*1.06, .022], [.292, .072, z*1.07, .024]], CH, blend=.025),
                el("ball", [.296, .043, z*1.075], [.086, .086, .086], CH)]
        for j, ang in enumerate((-55, 25, 105)):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)*(1 if z > 0 else -1)); cxx, czz = .296, z*1.075
            kids.append(chain(f"claw{j}", [(.292, .09, czz-.002), (cxx+.036*ca, .08, czz+.036*sa), (cxx+.047*ca, .045, czz+.047*sa), (cxx+.04*ca, .018, czz+.04*sa)], .011, CH, blend=.008))
        kids += [sub(bx(f"flute{j}", [.30, .215, z+dz], [.03, .09, .007], CD), blend=.006) for j, dz in enumerate((-.022, .022))]
        feet.append(grp(f"foot{i}", kids, mirror="x"))
    taps = [cz("overflow", [0, .455, .692], .042, .026, CH, .3), cz("overflow_cap", [0, .455, .676], .018, .014, CD, .4),
            cy("waste", [0, .162, .30], .048, .02, CH, .3), cy("waste_cross", [0, .172, .30], .030, .008, CD, .2)]
    zt = .835
    taps += [grp("risers", [cy("pipe", [.085, .34, .895], .017, .68, CH), cy("floor_flange", [.085, .012, .895], .038, .024, CH, .25), cy("collar", [.085, .55, .895], .026, .03, CH, .3),
                            cy("valve", [.085, .70, .895], .031, .07, CH, .3), cy("bonnet", [.085, .75, .895], .018, .04, CD, .2),
                            rod("cross_a", (.043, .775, .895), (.127, .775, .895), .009, CH), rod("cross_b", (.085, .775, .853), (.085, .775, .937), .009, CH),
                            el("tip_a", [.043, .775, .895], [.026]*3, CH), el("tip_b", [.127, .775, .895], [.026]*3, CH), el("tip_c", [.085, .775, .853], [.026]*3, CH), el("tip_d", [.085, .775, .937], [.026]*3, CH),
                            el("cap", [.085, .785, .895], [.032, .022, .032], EN)], mirror="x"),
             rod("bridge", (-.085, .695, .895), (.085, .695, .895), .022, CH), el("mixer", [0, .695, .895], [.08, .07, .07], CH),
             spl("spout", [[0, .70, .885, .022], [0, .745, .83, .019], [0, .735, .75, .017], [0, .695, .72, .017]], CH), cy("nozzle", [0, .68, .72], .022, .035, CH, .2),
             cy("cradle_post", [0, .775, .895], .013, .12, CH), grp("cradle", [bx("fork", [.055, .855, .895], [.018, .05, .03], CH, .3), rod("arm", (0, .828, .895), (.055, .835, .895), .010, CH)], mirror="x"),
             rod("handset", (-.11, .875, .895), (.075, .875, .895), .017, CH), cy("head", [.10, .872, .895], .036, .035, CH, .3, rotate=[0, 0, -15]), cy("face", [.104, .852, .895], .028, .012, CD, .2, rotate=[0, 0, -15]),
             el("handset_end", [-.11, .875, .895], [.05, .04, .04], EN),
             chain("hose", [(-.115, .875, .895), (-.165, .855, .91), (-.185, .78, .92), (-.18, .66, .92), (-.15, .59, .915), (-.11, .60, .905), (-.07, .65, .90), (-.035, .69, .895)], .0095, CD)]
    taps.append(grp("stays", [rod("stay", (.085, .55, .895), (.07, .55, .80), .009, CH), cz("boss", [.07, .55, .805], .022, .016, CH, .3)], mirror="x"))
    about, t = tags_of(DIRS["bathtub"], {"Enamel": {"material": "enamel"}, "Steel_chrome": {"material": "steel"}})
    return "White slipper bathtub with one rolled rim rising at the back, chrome claw feet on balls, standpipe mixer with cross handles and hand shower, waste and overflow.", t, [L("Enamel", enamel, .22), L("Steel_chrome", feet+taps, .25, .85)]

# ====================================================================== stroller
def stroller_wheel(n, x, y, z, R, th, TY, HUB):
    r = th/2
    return grp(n, [torus("tyre", [0, 0, 0], R-r, r, TY, "x"), torus("rim", [0, 0, 0], R-th-.004, .0075, HUB, "x"),
                   *[rod(f"spoke{i}", (0, 0, 0), (0, (R-th)*math.cos(math.radians(a)), (R-th)*math.sin(math.radians(a))), .006, HUB) for i, a in enumerate(range(0, 360, 60))],
                   cx("hub", [0, 0, 0], R*.22, th*1.15, HUB, .3), cx("cap", [th*.62, 0, 0], R*.11, .008, TY, .4)], at=r5([x, y, z]))

@design("everyday/props/furniture/stroller")
def stroller():
    FB, FD, FL, ST, SD, TY, GR = "#2f6fb0", "#244f80", "#6ea3d6", "#b9c0c7", "#4b525a", "#26282c", "#33363b"
    yf, yr, zf, zr, Rf, Rr = .092, .115, .37, -.31, .092, .115
    frame = [grp("side", [rod("main", (.215, yf+.05, zf-.02), (.215, .55, .03), .016, ST), rod("push", (.215, .55, .03), (.215, .90, -.29), .016, ST), rod("push_top", (.215, .90, -.29), (.215, 1.01, -.415), .016, ST),
                          rod("rear", (.215, yr, zr), (.215, .55, .03), .016, ST), rod("seat_rail", (.205, .50, -.10), (.205, .50, .22), .014, SD), rod("strut", (.21, .34, -.155), (.21, .39, .17), .011, SD),
                          rod("recline", (.205, .52, -.08), (.215, .80, -.19), .011, SD),
                          cx("pivot", [.222, .55, .03], .048, .045, SD, .3), cx("screw", [.247, .55, .03], .015, .012, ST, .4),
                          cx("fold_lock", [.215, .73, -.135], .026, .05, SD, .3),
                          cx("arm_pivot", [.222, .72, -.135], .028, .04, SD, .3), chain("bumper_arm", [(.215, .72, -.135), (.215, .735, .02), (.20, .73, .12)], .012, SD),
                          # front forks around twin wheels
                          cy("swivel", [.215, yf+.075, zf-.02], .022, .055, SD, .25), rod("fork", (.215, yf+.055, zf-.02), (.215, yf, zf), .014, SD)], mirror="x"),
             cx("axle_front", [0, yf, zf], .009, .52, ST, .2), cx("axle_rear", [0, yr, zr], .012, .53, ST, .2),
             cx("cross_low", [0, .35, -.15], .011, .42, SD), cx("cross_mid", [0, .55, .03], .012, .44, ST), cx("cross_front", [0, .39, .17], .011, .42, SD),
             grp("brake", [rod("bar", (-.21, yr+.04, zr-.02), (.21, yr+.04, zr-.02), .010, SD), bx("pedal", [0, yr+.045, zr-.05], [.11, .022, .07], "#c04436", .4, rotate=[-12, 0, 0]),
                           bx("hanger", [.215, yr+.02, zr-.01], [.03, .06, .045], SD, .3, mirror="x")])]
    cloth = []
    # padded seat
    cloth += [bx("seat", [0, .535, .055], [.38, .085, .31], FB, .7, rotate=[-4, 0, 0]),
              bx("back", [0, .74, -.14], [.38, .46, .075], FB, .7, rotate=[-20, 0, 0]),
              bx("leg_rest", [0, .455, .245], [.34, .065, .20], FB, .7, rotate=[52, 0, 0]),
              bx("foot_board", [0, .365, .315], [.32, .045, .11], FD, .5, rotate=[12, 0, 0]),
              grp("wings", [bx("side_wing", [.19, .595, .03], [.045, .14, .29], FD, .7, rotate=[-4, 0, 0]), bx("back_wing", [.19, .75, -.12], [.045, .38, .09], FD, .7, rotate=[-20, 0, 0])], mirror="x"),
              grp("pads", [bx("pad", [0, .732, -.103], [.27, .33, .035], FL, .7, rotate=[-20, 0, 0]), bx("seat_pad", [0, .578, .065], [.27, .025, .22], FL, .8, rotate=[-4, 0, 0])]),
              bx("quilt", [0, .735, -.085], [.30, .012, .03], FB, mode="seam", blend=.007, repeat=lin(1, 3, 1, 0, .08, 0)),
              # harness
              grp("straps", [rod("shoulder", (.085, .91, -.165), (.035, .66, -.072), .011, GR), rod("lap", (.175, .60, -.025), (.035, .61, .02), .011, GR)], mirror="x"),
              rod("crotch", (0, .60, .12), (0, .63, .0), .012, GR), bx("buckle", [0, .628, -.022], [.085, .075, .045], "#c04436", .5, rotate=[-20, 0, 0]),
              cx("bumper_bar", [0, .73, .12], .026, .40, GR, .8)]
    # basket
    cloth += [grp("basket", [bx("o", [0, .275, -.02], [.36, .15, .34], FD, .3), bx("i", [0, .33, -.02], [.31, .17, .29], "#1b3a5c", .2, mode="sub"),
                             grp("mesh_side", [bx("m", [.17, .28, -.02], [.1, .045, .035], "#14283f", .3, repeat=lin(1, 1, 5, 0, 0, .058), mirror="x")], mode="sub"),
                             grp("mesh_end", [bx("m", [0, .28, -.02], [.035, .045, .5], "#14283f", .3, repeat=lin(5, 1, 1, .058, 0, 0))], mode="sub"),
                             torus("hem", [0, 0, 0], .01, .001, FB) if False else bx("hem", [0, .343, -.02], [.375, .022, .355], FB, .5), bx("hem_hole", [0, .35, -.02], [.31, .08, .29], FB, .2, mode="sub")]),
              grp("basket_tabs", [rod("tab", (.17, .34, .12), (.21, .39, .17), .010, GR), rod("tab_b", (.17, .34, -.16), (.21, .35, -.152), .010, GR)], mirror="x")]
    # ribbed folding hood: an arched shell about an axle beside the seat back
    hy, hz = .84, -.175
    u = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)))   # angle from up toward +z
    def arc_pts(a, rr, hw):
        sz, sy = u(a); pts = []
        for i in range(9):
            t = math.radians(-90+i*22.5); x = hw*math.sin(t); k = .965+.035*math.cos(t)
            pts.append((x, hy+rr*k*sy, hz+rr*k*sz))
        return pts
    def band(n, a, rr, th, hw, c): return chain(n, arc_pts(a, rr, hw), th, c)
    hood = []
    A = (-62, -38, -14, 10, 34, 58)
    for i, a in enumerate(A):
        hood.append(band(f"rib{i}", a, .278, .017, .215, FD if i < 5 else GR))
    for i, (a, b2) in enumerate(zip(A, A[1:])):
        for j, f in enumerate((.2, .4, .6, .8)):
            hood.append(band(f"skin{i}_{j}", a+(b2-a)*f, .276-.010*(1-abs(f-.5)*2), .0155, .213, FB))
    hood += [grp("ears", [cx("ear", [.212, .84, -.175], .045, .03, FD, .4), cx("stud", [.228, .84, -.175], .014, .012, ST, .4), rod("ear_arm", (.205, .80, -.19), (.215, .73, -.135), .012, SD),
                          grp("flap", [cx("disc", [.212, hy, hz], .268, .022, FD), half("from", (.212, hy, hz), (0, u(-62-90)[1], u(-62-90)[0]), FD, w=2), half("to", (.212, hy, hz), (0, u(58+90)[1], u(58+90)[0]), FD, w=2)])], mirror="x")]
    cloth += hood
    grip = [cx("grip", [0, 1.01, -.415], .024, .44, TY, .5), grp("grip_end", [cx("end", [.228, 1.01, -.415], .030, .03, GR, .4), bx("elbow", [.215, 1.0, -.405], [.045, .05, .05], GR, .5)], mirror="x"),
            grp("grooves", [cx("g", [0, 1.01, -.415], .0265, .008, GR, repeat=lin(1, 1, 1, 0, 0, 0))]) if False else cx("sleeve", [0, 1.01, -.415], .027, .26, GR, .4)]
    front = [stroller_wheel(f"w{i}", x, yf, zf, Rf, .032, TY, "#c9ced4") for i, x in enumerate((-.248, -.182, .182, .248))]
    back = [stroller_wheel(f"w{i}", x, yr, zr, Rr, .038, TY, "#c9ced4") for i, x in enumerate((-.264, -.166 if False else -.262, .262, .264))] if False else [stroller_wheel(f"w{i}", x, yr, zr, Rr, .044, TY, "#c9ced4") for i, x in enumerate((-.262, .262))]
    about, t = tags_of(DIRS["stroller"], {"Cotton": {"material": "cotton"}, "Steel": {"material": "steel"}, "Rubber_grip": {"material": "rubber"}, "Rubber_front": {"material": "rubber"}, "Rubber_back": {"material": "rubber"}})
    t["parts"] = {"front_wheels": {"layers": ["Rubber_front"], "joint": "spin", "pivot": [0, yf, zf], "axis": [1, 0, 0]}, "back_wheels": {"layers": ["Rubber_back"], "joint": "spin", "pivot": [0, yr, zr], "axis": [1, 0, 0]}}
    return "Blue baby stroller: folding tube frame with pivot discs, padded seat with harness, ribbed folding hood, mesh basket, twin front wheels and spoked rear wheels, foot brake and handle grip.", t, [L("Cotton", cloth, .9), L("Steel", frame, .35, .7), L("Rubber_grip", grip, .85), L("Rubber_front", front, .85), L("Rubber_back", back, .85)]

# ====================================================================== soap
@design("everyday/props/household/soap")
def soap():
    DI, DL, PK, PD, FM = "#4b93c6", "#7db8de", "#f19ab3", "#e3809d", "#f2f7fb"
    dish = [bx("body", [0, .012, 0], [.168, .024, .120], DI, .35, bevel=.85),
            bx("well", [0, .025, 0], [.146, .034, .098], DL, .45, bevel=.85, mode="sub"),
            grp("ridges", [bx("ridge", [0, .0115, 0], [.0065, .006, .085], DL, .6, repeat=lin(7, 1, 1, .0165, 0, 0))]),
            torus("foot_groove", [0, 0, 0], .045, .002, "#2f6a94", mode="sub") if False else bx("foot_cut", [0, 0, 0], [.11, .007, .07], DI, .3, bevel=.85, mode="sub"),
            bx("spout", [.082, .025, 0], [.02, .008, .03], DL, .5, mode="sub")]
    bar = grp("bar", [bx("cake", [0, 0, 0], [.102, .042, .064], PK, .75, bevel=.85),
                      cut(el("pillow", [0, 0, 0], [.135, .062, .090], PK), blend=.004),
                      grp("press", [el("o", [0, .021, 0], [.066, .012, .036], PD), el("i", [0, .021, 0], [.054, .03, .026], PD, mode="sub")], mode="sub"),
                      bx("mould_line", [0, 0, 0], [.14, .0012, .1], PD, mode="seam", blend=.0012)], at=[-.004, .0335, 0], rotate=[0, -8, 0])
    def bubbles(n, lst): return grp(n, [el(f"b{i}", [x, y, z], [2*r]*3, FM) for i, (x, y, z, r) in enumerate(lst)])
    foam = [bubbles("big", [(.040, .056, .020, .016), (.058, .050, .014, .0115), (.045, .052, .040, .0095), (.028, .056, .034, .0065), (.053, .066, .022, .0075), (.066, .040, .022, .0075),
                            (.058, .040, .036, .0085), (.036, .071, .016, .0045), (.066, .058, .006, .0050), (.070, .036, .034, .0050), (.048, .044, .050, .0055)]),
            bubbles("small", [(-.052, .050, -.020, .0095), (-.063, .043, -.026, .0075), (-.040, .052, -.026, .0060), (-.055, .058, -.016, .0045), (-.068, .038, -.014, .0050), (-.046, .050, -.010, .0035)])]
    about, t = tags_of(DIRS["soap"], {"Ceramic": {"material": "ceramic"}, "Wax": {"material": "wax"}, "Foam": {"material": "foam"}})
    return "Pink pillowed bar of soap with a pressed oval, in a blue dish with drain ridges, two clusters of bubbles of different sizes.", t, [L("Ceramic", dish, .25), L("Wax", [bar], .4), L("Foam", foam, .15)]

# ====================================================================== towel
@design("everyday/props/household/towel")
def towel():
    def fold(n, at, yaw, w, h, d, base, dark, stripe, sx, sag=False):
        def mass(g, c):
            k = [bx("leaf_low", [0, -h*.235, 0], [w+2*g, h*.53+2*g, d+2*g], c, .9),
                 bx("leaf_top", [-.003, h*.235, -.006], [w-.006+2*g, h*.53+2*g, d-.006+2*g], c, .9),
                 cx("fold", [0, 0, d/2-h/2], h/2+g, w*.93, c, .45, blend=.012),
                 el("puff", [-.03, h*.30, -.01], [w*.72+2*g, h*.46+2*g, d*.80+2*g], c, blend=.012),
                 el("nose", [0, -h*.02, d*.40], [w*.985+2*g, h*.98+2*g, d*.22+2*g], c, blend=.010),
]
            if sag: k.append(el("dent", [.04, h*.5+.022, -.02], [.20+2*g, .040, .15], c, mode="sub", blend=.02))
            return k
        kids = mass(0, base)
        for i, (x, sw) in enumerate(((sx, .030), (sx+.030, .008), (sx-.030, .008))):
            kids.append(grp(f"stripe{i}", [*mass(.0012, stripe), bx("slab", [x, 0, 0], [sw, .3, .5], stripe, mode="intersect")]))
        kids += [bx(f"weave{i}", [x, 0, 0], [.0022, .3, .5], dark, mode="seam", blend=.0028) for i, x in enumerate((sx-.045, sx+.045, -w/2+.016))]
        return grp(n, kids, at=at, rotate=[0, yaw, 0])
    k = [fold("bottom", [0, .040, 0], -2.0, .37, .080, .265, "#3f78b0", "#2c5781", "#eef1f4", -.095),
         fold("middle", [.008, .113, -.004], 3.0, .345, .072, .250, "#efe7d4", "#c9bd9f", "#3f78b0", -.088),
         fold("top", [-.006, .180, .004], -4.0, .325, .068, .235, "#e07a5f", "#b4573f", "#f6efdf", -.080, sag=True)]
    about, t = tags_of(DIRS["towel"], {"Cotton": {"material": "cotton"}})
    return "Stack of three thick folded towels, rounded fold in front and two leaves at the ends, woven border stripes.", t, [L("Cotton", k, .95)]

# ====================================================================== pillow
@design("everyday/props/household/pillow")
def pillow():
    W, D, H = .68, .46, .20; WH, BL, PI, SH = "#f3f2ee", "#4f82c4", "#c9ccd1", "#d5d7da"
    y = H/2
    def mass(g, c):
        sheet = grp("sheet", [bx("s", [0, y, 0], [W, .030+2*g, D], c, 1.0, bevel=.02),
                              cx("z_side", [0, y, 0], .01, .01, c) if False else cy("bite_f", [0, y, D/2+.9-.022], .9, .3, c, mode="sub"),
                              cy("bite_b", [0, y, -D/2-.9+.022], .9, .3, c, mode="sub"),
                              cy("bite_r", [W/2+.45-.022, y, 0], .45, .3, c, mode="sub"), cy("bite_l", [-W/2-.45+.022, y, 0], .45, .3, c, mode="sub")])
        k = [sheet, el("plump", [0, y, 0], [.655+2*g, H+2*g, .445+2*g], c, blend=.055),
             el("dent", [-.02, y+.124, .01], [.28, .058, .20], c, mode="sub", blend=.035)]
        # creases running in from the corners
        for i, (sx, sz, a, l) in enumerate(((1, 1, -32, .085), (-1, 1, 36, .075), (1, -1, 30, .065), (-1, -1, -34, .08))):
            k.append(el(f"crease{i}", [sx*.268, y+.044, sz*.150], [l, .012, .012], c, mode="sub", blend=.034, rotate=[0, a, 0]))
        return k
    ix, iz = .022, .022
    pts = [(.0, D/2-iz), (W*.25, D/2-iz*.8), (W/2-.012, D/2-.012), (W/2-ix*.8, D*.25), (W/2-ix, 0), (W/2-ix*.8, -D*.25), (W/2-.012, -D/2+.012), (W*.25, -D/2+iz*.8),
           (0, -D/2+iz), (-W*.25, -D/2+iz*.8), (-W/2+.012, -D/2+.012), (-W/2+ix*.8, -D*.25), (-W/2+ix, 0), (-W/2+ix*.8, D*.25), (-W/2+.012, D/2-.012), (-W*.25, D/2-iz*.8), (0, D/2-iz), (W*.25, D/2-iz*.8)]
    kids = [*mass(0, WH), spl("piping", [(x, y, z, .0105) for x, z in pts], PI, blend=.006)]
    for i, (x, w) in enumerate(((-.19, .040), (-.135, .016), (.135, .016), (.19, .040))):
        kids.append(grp(f"stripe{i}", [*mass(.0016, BL), bx("slab", [x, y, 0], [w, .5, .8], BL, mode="intersect")]))
    about, t = tags_of(DIRS["pillow"], {"Cotton": {"material": "cotton"}})
    return "Plump white pillow with blue stripes, corners pulled out thin, piped seam, a broad dent and creases.", t, [L("Cotton", [grp("Pillow", kids)], .95)]

# ====================================================================== bowls
def bowl(c, inner, foot):
    return [lathe("outer", [0, 0, 0], [[0, 0], [.044, .0005], [.048, .004], [.045, .011], [.064, .023], [.078, .040], [.085, .057], [.087, .072]], c),
            lathe("hollow", [0, 0, 0], [[0, .017], [.040, .019], [.062, .030], [.075, .046], [.080, .060], [.082, .072], [.084, .090]], inner, mode="sub"),
            cy("foot_hollow", [0, 0, 0], .036, .008, foot, .2, mode="sub"), torus("rim", [0, .072, 0], .0845, .0042, inner)]
def spoon(c, c2, tip, rimpt, end):
    d = [end[i]-tip[i] for i in range(3)]; yaw = math.degrees(math.atan2(-d[2], d[0]))
    return [grp("scoop", [el("cup", [0, 0, 0], [.046, .017, .033], c), el("hollow", [0, .007, 0], [.038, .014, .026], c2, mode="sub")], at=r5(tip), rotate=[0, round(yaw, 2), 8]),
            rod("neck", (tip[0]+d[0]*.12, tip[1]+d[1]*.08, tip[2]+d[2]*.12), rimpt, .0038, c), rod("stem", rimpt, end, .0048, c),
            grp("paddle", [el("p", [0, 0, 0], [.040, .0095, .022], c), el("line", [.002, .0058, 0], [.026, .004, .011], c2, mode="sub")], at=r5(end), rotate=[0, round(yaw, 2), 24])]
def dome(r): return .037+.022*(1-(r/.062)**2)
def scatter(rng, n, rmax, dmin, taken):
    out = []
    for _ in range(4000):
        if len(out) >= n: break
        r = rmax*math.sqrt(rng.random()); a = rng.random()*2*math.pi; p = (r*math.cos(a), r*math.sin(a))
        if all(math.dist(p, q) >= dmin for q in taken): out.append(p); taken.append(p)
    return out

@design("food/props/food/cereal")
def cereal():
    rng = random.Random(7)
    golds = ["#e8b44a", "#d9982f", "#f0c565", "#c98a2b", "#e2a73d"]
    heap = [lathe("bed", [0, 0, 0], [[0, .017], [.040, .020], [.058, .030], [.062, .038], [.048, .047], [.024, .054], [0, .056]], "#d39a3a")]
    def ring_(i, p, y, tilt):
        s = rng.uniform(.82, 1.12)
        return grp(f"ring{i}", [torus("t", [0, 0, 0], round(.0086*s, 4), round(.0038*s, 4), rng.choice(golds))], at=r5([p[0], y, p[1]]),
                   rotate=r5([rng.uniform(-tilt, tilt), rng.uniform(0, 180), rng.uniform(-tilt, tilt)]))
    taken = []
    low = scatter(rng, 52, .055, .0135, taken)
    for i, p in enumerate(low): heap.append(ring_(i, p, dome(math.hypot(*p))+rng.uniform(-.001, .004), 38))
    for i, p in enumerate(scatter(rng, 20, .038, .016, [])): heap.append(ring_(100+i, p, dome(math.hypot(*p))+rng.uniform(.006, .010), 75))
    fruit = []
    for i, (x, z) in enumerate(((-.030, .026), (-.014, .034), (.004, -.040), (-.048, -.012), (.022, .012), (-.010, -.004))):
        y = dome(math.hypot(x, z))+.012+(.003 if i == 5 else 0)
        if i % 2 == 0:      # blueberry with its crown
            fruit.append(grp(f"blue{i}", [el("b", [0, 0, 0], [.018, .0165, .018], "#3f4c93"), cy("crown", [0, .0082, 0], .0042, .005, "#1f2550", .2, mode="sub")], at=r5([x, y, z]), rotate=r5([rng.uniform(-35, 35), 0, rng.uniform(-35, 35)])))
        else:               # raspberry
            kids = [el("core", [0, 0, 0], [.015, .017, .015], "#a81d3c")]
            for j, (yy, rr, m) in enumerate(((-.004, .0072, 6), (.0015, .0076, 7), (.0065, .0052, 5))):
                kids += [el(f"d{j}_{q}", [rr*math.cos(2*math.pi*q/m+j), yy, rr*math.sin(2*math.pi*q/m+j)], [.0072]*3, "#c8284a" if (q+j) % 2 else "#b92242") for q in range(m)]
            fruit.append(grp(f"rasp{i}", kids, at=r5([x, y, z]), rotate=r5([rng.uniform(-30, 30), 0, rng.uniform(-30, 30)])))
    sp = spoon("#c9ced3", "#aab0b6", (.040, .054, .022), (.078, .079, .043), (.128, .103, .070))
    d = json.loads((ROOT / DIRS["cereal"] / "candidates/c01.json").read_text(encoding="utf-8"))
    return "Red bowl with a foot, a loose heap of golden rings with blueberries and raspberries, and a spoon.", d["tags"], [L("Ceramic_bowl", bowl("#c8382f", "#f3ead9", "#9c2a23"), .2), L("Food_cereal", heap, .8), L("Fruit_berries", fruit, .5), L("Steel_spoon", sp, .25, .85)]

@design("food/props/food/soup")
def soup():
    rng = random.Random(11); C, CI = "#2f66a8", "#f1ecdf"
    cer = bowl(C, CI, "#234d80")
    cer += [grp("ears", [torus("ear", [.096, .060, 0], .0165, .0058, C), sub(cy("trim", [.066, .060, 0], .019, .03, CI), blend=0)], mirror="x"), lathe("relieve", [0, 0, 0], [[0, .017], [.040, .019], [.062, .030], [.075, .046], [.080, .060], [.082, .072], [.084, .090]], CI, mode="sub"),
            torus("band", [0, .057, 0], .0852, .0016, CI)]
    food = [lathe("bed", [0, 0, 0], [[0, .017], [.040, .020], [.058, .030], [.061, .035], [.048, .040], [.025, .043], [0, .044]], "#c78f34")]
    taken = [(.040, .022)]
    def y_(p): return .034+.011*(1-(math.hypot(*p)/.07)**2)
    def rot(t): return r5([rng.uniform(-t, t), rng.uniform(0, 180), rng.uniform(-t, t)])
    for i, p in enumerate(scatter(rng, 9, .052, .022, taken)):
        r = rng.uniform(.0105, .013)
        food.append(grp(f"carrot{i}", [cy("disc", [0, 0, 0], r, .0085, "#e8701c", .25), cy("core", [0, .0012, 0], r*.48, .0075, "#f7a041", .25)], at=r5([p[0], y_(p)+.003, p[1]]), rotate=rot(30)))
    for i, p in enumerate(scatter(rng, 8, .052, .018, taken)):
        e = rng.uniform(.013, .018)
        food.append(grp(f"potato{i}", [bx("cube", [0, 0, 0], [e, e*.75, e*.9], "#efdc96", .28)], at=r5([p[0], y_(p)+.003, p[1]]), rotate=rot(32)))
    for i, p in enumerate(scatter(rng, 7, .052, .015, taken)):
        food.append(grp(f"celery{i}", [cy("o", [0, 0, 0], .0115, .008, "#a9c962", .2), cy("i", [0, 0, .002], .0068, .03, "#c3d98a", mode="sub"), bx("open", [0, 0, .011], [.03, .03, .015], "#c3d98a", mode="sub"),
                                       bx("ridge", [0, 0, -.0112], [.0022, .03, .003], "#8aad48", mode="sub")], at=r5([p[0], y_(p)+.003, p[1]]), rotate=rot(30)))
    for i, p in enumerate(scatter(rng, 14, .056, .010, taken)):
        food.append(el(f"pea{i}", [p[0], y_(p)+rng.uniform(.001, .005), p[1]], [rng.uniform(.0105, .0125)]*3, "#5f9e32"))
    for i in range(7):
        p = (-.008+rng.uniform(-.017, .017), -.006+rng.uniform(-.014, .014))
        food.append(el(f"herb{i}", [p[0], y_(p)+.010+rng.uniform(-.001, .002), p[1]], [rng.uniform(.008, .013), .0038, .0058], "#3f7a2a", rotate=rot(28)))
    food.append(el("herb_bed", [-.008, .048, -.006], [.030, .012, .026], "#c78f34"))
    sp = spoon("#c9ced3", "#aab0b6", (.040, .048, .022), (.079, .078, .043), (.128, .102, .070))
    d = json.loads((ROOT / DIRS["soup"] / "candidates/c01.json").read_text(encoding="utf-8"))
    return "Blue two-handled bowl with carrot rounds, potato cubes, celery, peas and herbs, and a spoon; the broth is the game's.", d["tags"], [L("Ceramic", cer, .2), L("Food", food, .6), L("Steel", sp, .25, .85)]

# ====================================================================== wheat
@design("everyday/props/nature/wheat")
def wheat():
    rng = random.Random(5); ST = ["#d3a843", "#c3952f", "#deb857"]; GR = ["#e9c261", "#dbae46", "#f0cf79"]; AW = "#c99c3c"
    stalks, ears = [], []
    def polar(r, a, y): return (r*math.cos(a), y, r*math.sin(a))
    spots = []
    for i in range(28):
        ear = i < 17
        # golden-angle fan with jitter: the middle ears stand highest
        f = math.sqrt((i+.5)/17) if ear else math.sqrt((i-16.5)/11.5)
        a = i*2.39996+rng.uniform(-.3, .3)
        rt = .045+.215*f+rng.uniform(-.015, .02) if ear else .025+.06*f
        top = .84-.17*f**2+rng.uniform(-.03, .025) if ear else rng.uniform(.52, .64)
        rf = .05+.17*f+rng.uniform(-.02, .02); af = a+math.pi*.82+rng.uniform(-.3, .3)    # stalks cross at the tie
        w = polar(.012+.033*f, a, .355)
        pts = [polar(rf, af, .012), polar(rf*.52, af, .17), w, polar(.02+rt*.42, a, .53), polar(rt, a, top)]
        stalks.append(spl(f"stalk{i}", [(p[0], p[1], p[2], .0105 if j < 4 else .0095) for j, p in enumerate(pts)], rng.choice(ST)))
        if not ear: continue
        p0 = pts[-1]; d = unit([p0[0]-pts[-2][0], (p0[1]-pts[-2][1]), p0[2]-pts[-2][2]])
        d = unit([d[0]*.85+rng.uniform(-.12, .12), d[1]+.12, d[2]*.85+rng.uniform(-.12, .12)])
        side = unit([-math.sin(a)+rng.uniform(-.2, .2), 0, math.cos(a)+rng.uniform(-.2, .2)])
        side = unit([side[k]-d[k]*sum(side[m]*d[m] for m in range(3)) for k in range(3)])
        P = lambda t, s=0: [p0[k]+d[k]*t+side[k]*s for k in range(3)]
        col = rng.choice(GR); kids = [rod("spine", P(-.01), P(.14), .011, col)]
        for j in range(8):
            sg = 1 if j % 2 else -1; t = .014+j*.0175; s = 1-max(0, j-4)*.08
            gd = [d[k]+side[k]*sg*.48 for k in range(3)]
            kids.append(along(f"grain{j}", P(t, sg*.015*s), gd, [.030*s, .058*s, .032*s], col))
            if j in (2, 3, 4, 5, 6, 7):
                base = P(t+.02, sg*.022*s); ad = unit([d[k]+side[k]*sg*.30 for k in range(3)])
                kids.append(rod(f"awn{j}", base, [base[k]+ad[k]*(.062+rng.uniform(-.008, .014)) for k in range(3)], .0052, AW))
        kids.append(along("tip", P(.163), d, [.024, .056, .024], col))
        kids.append(rod("awn_tip", P(.17), P(.245), .0052, AW))
        ears.append(grp(f"ear{i}", kids))
    core = [cy("core", [0, .355, 0], .040, .06, "#c3952f", .3)]
    band = []
    for i in range(24):
        a = 2*math.pi*i/24; c = ["#b98a2c", "#a87a22"][i % 2]
        for dy, ph in ((0, 0),):
            band.append(grp(f"twist{i}", [el("lobe", [0, 0, 0], [.022, .058, .024], c, rotate=[38, 0, 0])], at=r5(polar(.060, a, .355)), rotate=[0, round(-math.degrees(a), 2), 0]))
    band += [el("knot", [.004, .358, .072], [.046, .040, .034], "#b98a2c"), chain("tail_a", [(.008, .355, .075), (.045, .32, .092), (.055, .26, .095)], .012, "#a87a22"),
             chain("tail_b", [(.0, .355, .075), (-.038, .335, .095), (-.066, .29, .092)], .011, "#b98a2c")]
    about, t = tags_of(DIRS["wheat"], {"Straw": {"material": "straw"}})
    return "Sheaf of wheat bound with a twisted straw band, stalks flaring below, full ears with two rows of grains and awns fanning above.", t, [L("Straw", [grp("Sheaf", [grp("stalks", stalks), grp("tie", core+band), *ears], at=[0, .016, 0])], .85)]

# ====================================================================== snowball
@design("everyday/props/nature/snowball")
def snowball():
    R = .095; c, cs, cl = "#eef3f9", "#dce7f3", "#f7faff"; y = .088
    k = [el("ball", [0, y, 0], [2*R*1.02, 2*R*.98, 2*R], c)]
    # the flats of the hands
    for i, (nr, h) in enumerate((((.8, .35, .5), .089), ((-.55, .6, .6), .090), ((.1, .95, -.3), .090), ((-.9, -.05, -.4), .089), ((.45, .1, -.9), .090), ((-.15, .25, .95), .0915), ((.75, .55, -.35), .0915))):
        n = unit(nr); k.append(half(f"flat{i}", [n[0]*h, y+n[1]*h, n[2]*h], n, c, w=.5, blend=.022))
    for i, (nr, dia, deep) in enumerate((((.25, .55, .8), .060, .0065), ((-.75, .4, .35), .046, .005), ((.55, .75, .15), .034, .004), ((-.2, .7, -.65), .052, .005), ((.9, -.05, -.25), .042, .0045), ((-.45, -.05, .9), .030, .0035))):
        n = unit(nr); rr = R-.004+dia*.5-deep
        k.append(el(f"press{i}", [n[0]*rr, y+n[1]*rr, n[2]*rr], [dia]*3, cs, mode="sub", blend=.012))
    for i, (nr, dia) in enumerate((((.05, .8, .55), .030), ((-.5, .75, -.1), .022), ((.65, .15, .72), .026), ((-.85, .2, .4), .020), ((.2, .45, -.85), .028), ((.4, .9, -.15), .018))):
        n = unit(nr); rr = R-dia*.5+.0008
        k.append(el(f"crumb{i}", [n[0]*rr, y+n[1]*rr, n[2]*rr], [dia]*3, cl, blend=.010))
    k.append(half("foot", [0, .007, 0], [0, -1, 0], cs, w=.5, blend=.012))
    about, t = tags_of(DIRS["snowball"], {"Snow": {"material": "snow"}})
    return "A hand-packed snowball with soft flats and a few pressed marks, slightly sunk at the foot.", t, [L("Snow", [grp("Ball", k, at=[0, -.007, 0])], .9)]

def main():
    for a in sys.argv[1:]:
        name, _, c = a.partition(":"); c = c or "c02"
        about, tags, layers = FUN[name]()
        p = ROOT / DIRS[name] / "candidates" / f"{c}.json"
        p.write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
        print(p)

if __name__ == "__main__":
    main()
