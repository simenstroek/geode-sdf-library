"""scifi_kitbash sensors, batch 07. All stand on y = 0 (mounting ring or foot), look toward +z. Run: python tools/designs/sk_07.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT, GLASS, LIGHT, WHITE, bolt

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/sensors"

def lens(n, at, r, d, F, M, G, c=FRAME, **k):
    """Hooded lens on a face at z = at[2]: deep barrel with a slanted brow, stepped bore, steel retainer, glass disc at the bottom."""
    x, y, z = at
    F.append(grp(n, [cyl("hood", [0, 0, d/2-.005], 1.32*r, d+.01, c, axis="z", round=.08),
                     cyl("bore", [0, 0, d/2+.04], 1.04*r, d, DARK, axis="z", mode="sub"),
                     box("brow_cut", [0, -1.4*r, d], [3*r, d*.85, d*.85], c, rotate=[45, 0, 0], mode="sub")], at=[x, y, z], **k))
    M.append(grp(n+"_ring", [cyl("ring", [0, 0, .035], 1.08*r, .03, STEEL, axis="z"), cyl("hole", [0, 0, .035], .84*r, .1, DARK, axis="z", mode="sub")], at=[x, y, z], **k))
    G.append(grp(n+"_glass", [cyl("disc", [0, 0, .018], .95*r, .036, GLASS, axis="z"), ball("dome", [0, 0, .012], [1.3*r, 1.3*r, .08], GLASS),
                              ball("glint", [-.3*r, .3*r, .047], [.22*r, .22*r, .02], "#cfe4ee")], at=[x, y, z], **k))

def foot(r, H, F, M, lugs=4, h=.08):
    """Mounting ring on y = 0: bevelled disc, bolted lugs on the diagonals, a swivel race on top."""
    F.append(cyl("disc", [0, h/2, 0], r, h, FRAME, round=.2))
    F.append(grp("lugs", [grp("lug", [box("tab", [r*.98, h*.35, 0], [r*.42, h*.7, r*.42], FRAME, round=.15), cyl("hole", [r*1.04, h*.7, 0], r*.07, .04, DARK, mode="sub")])],
                 repeat=rad(lugs, 0, "y"), rotate=[0, 45, 0]))
    M.append(grp("foot_bolts", [cyl("nut", [0, h+.008, 0], r*.055, .035, STEEL, round=.3)], at=[0, 0, 0], repeat=rad(8, r*.84, "y")))
    H.append(cyl("race", [0, h+.035, 0], r*.66, .07, HULL, round=.15))
    M.append(cyl("race_ring", [0, h+.078, 0], r*.54, .025, STEEL, round=.3))

def pivot(n, at, r, w, F, M, x_mirror=True):
    """Pivot pin head (axis x) on a yoke cheek outer face: washer, cap, hex socket."""
    x, y, z = at
    k = {"mirror": "x"} if x_mirror else {}
    M.append(grp(n, [cyl("washer", [x+w/2, y, z], r*1.7, w, FRAME, axis="x", round=.2), cyl("cap", [x+w, y, z], r*1.1, w, STEEL, axis="x", round=.2),
                     S("polygon", "socket", [x+w*1.5, y, z], [r, w*.6, r], DARK, points=6, axis="x", mode="sub")], **k))

def clip_box(n, at, size, ch, c, top=0, **k):
    """Box with its long (z) edges chamfered by ch, front and back top edges by `top`."""
    w, h, d = size; s = ch*2**.5
    kids = [box("body", [0, 0, 0], size, c, round=.02),
            box("ch_up", [w/2, h/2, 0], [s, s, d+1], c, rotate=[0, 0, 45], mode="sub", mirror="x"),
            grp("ch_dn", [box("cut", [w/2, -h/2, 0], [s, s, d+1], c, rotate=[0, 0, 45])], mode="sub", mirror="x")]
    if top:
        t = top*2**.5
        kids += [box("top_f", [0, h/2, d/2], [w+1, t, t], c, rotate=[45, 0, 0], mode="sub"), box("top_b", [0, h/2, -d/2], [w+1, t, t], c, rotate=[45, 0, 0], mode="sub")]
    return grp(n, kids, at=at, **k)


def sensor_head_wide():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.34, H, F, M)
    Ru.append(cyl("boot", [0, .22, 0], .17, .14, RUBBER, round=.2))
    Ru.append(cyl("boot_rib", [0, .22, 0], .19, .03, RUBBER, round=.4))
    F.append(box("saddle", [0, .31, 0], [.42, .08, .4], FRAME, round=.1))
    y = .57
    nose = clip_box("centre", [0, y, .02], [.58, .46, .84], .1, HULL_L, top=.08)
    nose["children"] += [box("taper", [.36, 0, .42], [.14, 1, .42], HULL_L, rotate=[0, -28, 0], mode="sub", mirror="x"),
                         box("chin", [0, -.25, .42], [1, .14, .14], HULL_L, rotate=[45, 0, 0], mode="sub"),
                         box("lid", [0, .24, -.04], [.3, .2, .5], DARK, mode="seam", blend=.01),
                         box("belt", [0, 0, -.2], [1, 1, .012], DARK, mode="seam", blend=.009),
                         box("flank", [.3, -.02, .06], [.1, .2, .36], HULL_D, mode="seam", blend=.009, mirror="x")]
    H.append(nose)
    H.append(box("hatch", [0, y+.25, -.12], [.24, .07, .28], HULL_L, round=.2))
    F.append(box("hinge", [0, y+.25, -.27], [.18, .05, .05], FRAME, round=.3))
    F.append(box("face_plate", [0, y-.015, .44], [.34, .3, .03], FRAME, round=.1))
    lens("eye", [.082, y-.015, .455], .057, .09, F, M, G, mirror="x")
    # pods: rim around a recessed face carrying two lenses
    px = .62
    pod = clip_box("pod", [px, y, .03], [.52, .44, .5], .09, HULL_L)
    pod["children"] += [box("recess", [0, 0, .25], [.42, .32, .16], HULL_D, mode="sub", round=.15),
                        box("top_line", [0, .22, -.02], [.34, .2, .3], DARK, mode="seam", blend=.01),
                        box("end_line", [.26, 0, -.05], [.2, .22, .26], DARK, mode="seam", blend=.01)]
    H.append(grp("pods", [pod], mirror="x"))
    for i, (x, r) in enumerate(((.5, .048), (.695, .086))):
        lens(f"pod_eye{i}", [x, y, .2], r, .09, F, M, G, mirror="x")
    H.append(grp("fins", [box("fin", [px, y, -.235], [.026, .3, .06], HULL, repeat=lin(nx=5, sx=.07))], mirror="x"))
    F.append(grp("neck", [cyl("hub", [.325, y, -.02], .15, .09, FRAME, axis="x", round=.15), cyl("groove", [.325, y, -.02], .165, .02, DARK, axis="x", mode="sub"),
                          cyl("axle", [.33, y, -.02], .09, .14, FRAME, axis="x")], mirror="x"))
    pivot("pod_pin", [.88, y, -.1], .045, .025, F, M)
    A.append(box("tag", [.875, y+.08, .12], [.03, .05, .1], ACCENT, mirror="x"))
    Li.append(box("lamp", [.245, y+.11, .28], [.03, .05, .08], LIGHT, round=.3, mirror="x"))
    return H, F, M, G, Ru, A, Li


def sensor_winged():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.34, H, F, M)
    F.append(cyl("turn", [0, .2, 0], .16, .09, FRAME, round=.15))
    y = .62
    H.append(box("yoke_base", [0, .27, -.02], [.54, .09, .26], HULL, round=.12))
    H.append(grp("yoke", [box("cheek", [.245, .43, -.02], [.07, .32, .18], HULL, round=.1), cyl("boss", [.245, y, -.02], .11, .07, HULL, axis="x", round=.1)], mirror="x"))
    pivot("tilt_pin", [.28, y, -.02], .048, .025, F, M)
    body = clip_box("camera", [0, y, 0], [.42, .42, .5], .08, HULL_L, top=.05)
    body["children"] += [box("lid", [0, .21, -.02], [.22, .16, .28], DARK, mode="seam", blend=.009),
                         box("back_line", [0, 0, -.13], [1, 1, .012], DARK, mode="seam", blend=.008),
                         box("back_plate", [0, 0, -.27], [.24, .24, .08], HULL_D, mode="sub", round=.1)]
    H.append(body)
    F.append(box("front_plate", [0, y, .26], [.34, .34, .04], HULL_D, round=.08))
    lens("eye", [0, y, .275], .1, .13, F, M, G)
    M.append(grp("face_bolts", [bolt("b", [.13, .13, .28], .022, mirror="xy")], at=[0, y, 0]))
    H.append(clip_box("top_box", [0, y+.23, -.05], [.18, .07, .22], .02, HULL, top=.02))
    # wings on stub shafts above the yoke pins, faces toward +z
    wy, wx, w, h = y+.11, .62, .42, .56
    M.append(grp("shaft", [cyl("rod", [.31, wy, -.06], .032, .24, STEEL, axis="x")], mirror="x"))
    F.append(grp("root", [cyl("gland", [.215, wy, -.06], .065, .05, FRAME, axis="x", round=.2), cyl("clamp", [.39, wy, -.06], .058, .07, FRAME, axis="x", round=.2)], mirror="x"))
    cut = lambda d, c: box("clip", [w/2, h/2, 0], [d, d, 1], c, rotate=[0, 0, 45], mode="sub")
    def corners(d, c):
        return [box(f"clip{i}", [sx*w/2, sy*h/2, 0], [d, d, 1], c, rotate=[0, 0, 45], mode="sub") for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    H.append(grp("wing", [grp("frame", [box("plate", [0, 0, 0], [w, h, .06], HULL, round=.05), *corners(.17, HULL),
                                        box("window", [0, 0, .04], [w-.08, h-.1, .05], HULL_D, mode="sub", round=.1),
                                        box("rib", [.02, 0, -.04], [w-.1, .04, .035], HULL_L, repeat=lin(ny=2, sy=.28)),
                                        box("hinge", [-w/2+.055, 0, -.05], [.11, .17, .06], FRAME, round=.2)])], at=[wx, wy, -.06], mirror="x"))
    G.append(grp("cells", [grp("panel", [box("sheet", [0, 0, .014], [w-.07, h-.09, .016], "#4a6285"), *corners(.21, "#4a6285"),
                                         box("col", [0, 0, .03], [.012, 1, .03], DARK, mode="seam", blend=.006, repeat=lin(nx=3, sx=.092)),
                                         box("row", [0, 0, .03], [1, .012, .03], DARK, mode="seam", blend=.006, repeat=lin(ny=4, sy=.1))])], at=[wx, wy, -.06], mirror="x"))
    Ru.append({"name": "cable", "points": [[.1, y-.05, -.24, .025], [.14, .45, -.32, .025], [.12, .31, -.19, .025], [.1, .27, -.1, .025]], "color": RUBBER, "blend": 0, "curvature": .7})
    F.append(cyl("cable_gland", [.1, y-.05, -.23], .042, .05, FRAME, axis="z", round=.2))
    A.append(box("tag", [.212, y-.08, .08], [.012, .05, .12], ACCENT, mirror="x"))
    return H, F, M, G, Ru, A, Li


def dish_antenna():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.42, H, F, M)
    H.append(clip_box("pedestal", [0, .34, -.14], [.36, .36, .38], .08, HULL))
    y, z, tilt = .92, -.14, -22
    H.append(grp("yoke", [box("cheek", [.2, .68, z], [.09, .46, .22], HULL, round=.15), cyl("boss", [.2, y, z], .13, .09, HULL, axis="x", round=.1)], mirror="x"))
    F.append(box("yoke_tie", [0, .53, z], [.34, .08, .18], FRAME, round=.15))
    pivot("tilt_pin", [.245, y, z], .055, .03, F, M, False)
    # tilt gear on the -x side and its pinion motor
    F.append(grp("gear", [cyl("wheel", [0, 0, 0], .19, .05, FRAME, axis="x"), cyl("dish_", [-.03, 0, 0], .13, .03, DARK, axis="x", mode="sub"),
                          grp("teeth", [box("tooth", [0, 0, 0], [.05, .045, .045], FRAME)], repeat=rad(18, .195, "x")),
                          cyl("hub", [-.01, 0, 0], .075, .08, FRAME, axis="x", round=.2)], at=[-.27, y, z]))
    M.append(cyl("gear_cap", [-.33, y, z], .04, .03, STEEL, axis="x", round=.3))
    H.append(grp("motor", [cyl("can", [-.29, .64, z], .085, .14, HULL, axis="x", round=.15), cyl("pinion", [-.27, .71, z], .045, .06, STEEL, axis="x"),
                           box("bracket", [-.21, .64, z], [.06, .1, .12], HULL)]))
    A.append(cyl("motor_band", [-.33, .64, z], .09, .025, ACCENT, axis="x"))
    # dish in its own tilted frame: pivot at the origin, axis +z
    a, dp, v = .72, .24, .2
    R = (a*a+dp*dp)/(2*dp)
    def T(n, kids): return grp(n, kids, at=[0, y, z], rotate=[tilt, 0, 0])
    H.append(T("dish", [ball("outer", [0, 0, v+R], 2*R, WHITE), ball("inner", [0, 0, v+R+.045], 2*R, WHITE, mode="sub"),
                        box("trim", [0, 0, v+dp-1.5], [3, 3, 3], WHITE, mode="intersect"),
                        grp("petal_lines", [box("v", [0, 0, v], [.01, 2, .8], DARK), box("d1", [0, 0, v], [.01, 2, .8], DARK, rotate=[0, 0, 45]),
                                            box("h", [0, 0, v], [2, .01, .8], DARK), box("d2", [0, 0, v], [.01, 2, .8], DARK, rotate=[0, 0, -45])], mode="seam", blend=.008)]))
    spokes = grp("spokes", [box("spoke", [0, .41, v+.15], [.035, .58, .5], HULL)], repeat=rad(10, 0, "z"))
    hoop = grp("hoop", [cyl("o", [0, 0, v+.15], .5, .5, HULL, axis="z"), cyl("i", [0, 0, v+.15], .455, 1, HULL, axis="z", mode="sub")])
    H.append(T("back_ribs", [ball("o", [0, 0, v+R], 2*R+.056, HULL), ball("i", [0, 0, v+R], 2*R-.02, HULL, mode="sub"),
                             grp("keep", [hoop, spokes], mode="intersect")]))
    F.append(T("rim", [cyl("o", [0, 0, v+dp], a+.012, .05, HULL, axis="z", round=.3), cyl("i", [0, 0, v+dp], a-.04, .2, HULL, axis="z", mode="sub")]))
    F.append(T("back_hub", [box("block", [0, 0, .03], [.31, .2, .2], FRAME, round=.15), cyl("boss", [0, 0, .15], .2, .12, FRAME, axis="z", round=.15),
                            cyl("axle", [0, 0, 0], .07, .46, FRAME, axis="x")]))
    H.append(T("feed_hub", [cyl("base", [0, 0, v+.07], .13, .07, HULL, axis="z", round=.15), cyl("tube", [0, 0, v+.27], .052, .38, HULL_D, axis="z"),
                            cyl("horn", [0, 0, v+.47], .095, .11, HULL, axis="z", round=.2), cyl("mouth", [0, 0, v+.38], .1, .025, DARK, axis="z", mode="sub")]))
    M.append(T("feed_tip", [cyl("cap", [0, 0, v+.54], .055, .05, STEEL, axis="z", round=.4)]))
    struts = []
    for i, ang in enumerate((90, 210, 330)):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        struts.append({"name": f"strut{i}", "brush": "cylinder", "from": [c*(a-.03), s*(a-.03), v+dp], "to": [c*.07, s*.07, v+.47], "radius": .018, "color": STEEL, "blend": 0, "round": 0})
    M.append(T("struts", struts))
    Ru.append({"name": "cable", "points": [[.08, y-.05, z-.1, .028], [.1, .66, z-.3, .028], [.08, .42, z-.24, .028], [.07, .4, z-.17, .028]], "color": RUBBER, "blend": 0, "curvature": .7})
    return H, F, M, G, Ru, A, Li


def radome():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    H.append(cyl("base_plinth", [0, .05, 0], .68, .1, HULL, round=.2))
    H.append(grp("ring", [cyl("drum", [0, .21, 0], .62, .24, HULL, round=.1), cyl("well", [0, .32, 0], .5, .14, DARK, mode="sub"),
                          grp("joints", [box("joint", [0, .2, 0], [.012, .2, .1], DARK, mode="seam", blend=.009)], mode="seam", blend=.012, repeat=rad(12, .62, "y"))]))
    Ru.append(grp("gasket", [cyl("o", [0, .34, 0], .565, .07, RUBBER, round=.4), cyl("i", [0, .34, 0], .46, .3, RUBBER, mode="sub")]))
    # four buttress feet with a panel each, on the diagonals
    feet = [box("foot", [0, .17, .66], [.24, .34, .22], HULL, round=.08), box("slope", [0, .36, .8], [.4, .2, .2], HULL, rotate=[45, 0, 0], mode="sub"),
            box("window", [0, .17, .77], [.14, .17, .05], DARK, mode="sub")]
    H.append(grp("feet", [grp("one", feet)], repeat=rad(4, 0, "y"), rotate=[0, 45, 0]))
    A.append(grp("feet_key", [box("key", [0, .2, .748], [.08, .035, .02], ACCENT)], repeat=rad(4, 0, "y"), rotate=[0, 45, 0]))
    M.append(grp("feet_bolts", [cyl("nut", [0, .345, .63], .032, .03, STEEL, round=.3)], repeat=rad(4, 0, "y"), rotate=[0, 45, 0]))
    cy, r = .98, .72
    def P(n, kids, **k): return grp(n, kids, mode="seam", blend=.022, **k)
    H.append(grp("ball", [ball("shell", [0, cy, 0], 2*r, WHITE),
                          P("cap", [cyl("c", [0, cy+r, 0], .34, .5, HULL_D)]),
                          P("belt", [box("b", [0, cy-.62, 0], [2, .8, 2], HULL_D)]),
                          P("front_patch", [box("p", [-.33, cy+.0, .6], [.42, .44, .8], HULL_D, round=.3)]),
                          P("side_hatch", [cyl("h", [.6, cy+.06, .12], .3, .8, HULL_D, axis="x")]),
                          P("back_patch", [box("p", [.1, cy+.12, -.6], [.6, .42, .8], HULL_D, round=.2)]),
                          P("left_patch", [box("p", [-.6, cy+.2, -.05], [.8, .4, .55], HULL_D, round=.2)]),
                          box("meridian", [0, cy+.75, 0], [.011, 1.1, 2], HULL_D, mode="seam", blend=.018),
                          box("parallel", [0, cy+.62, .5], [2, .011, 1], HULL_D, mode="seam", blend=.018),
                          box("lower", [.45, cy-.35, 0], [.011, .5, 2], HULL_D, mode="seam", blend=.018)]))
    M.append(grp("latch", [box("bar", [0, 0, 0], [.05, .14, .05], STEEL, round=.3), cyl("knob", [0, -.04, .02], .022, .05, FRAME, axis="z", round=.3)],
                 at=[-.19, cy, .693], rotate=[0, -15, 0]))
    A.append(grp("band", [ball("shell", [0, cy, 0], 2*r+.012, "#4a6285"), box("slice", [0, cy-.3, 0], [2, .05, 2], "#4a6285", mode="intersect")]))
    M.append(cyl("cap_boss", [0, cy+r+.005, 0], .07, .05, STEEL, round=.3))
    return H, F, M, G, Ru, A, Li


def sensor_turret_multi():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.38, H, F, M, h=.1)
    Ru.append(cyl("boot", [0, .24, 0], .24, .13, RUBBER, round=.2))
    Ru.append(cyl("boot_rib", [0, .24, 0], .265, .035, RUBBER, round=.4))
    F.append(cyl("turntable", [0, .34, 0], .29, .08, FRAME, round=.15))
    F.append(box("saddle", [0, .41, 0], [.56, .09, .42], FRAME, round=.1))
    y = .71
    body = clip_box("centre", [0, y, 0], [.54, .52, .72], .09, WHITE, top=.07)
    body["children"] += [box("lid", [0, .27, -.02], [.3, .2, .42], DARK, mode="seam", blend=.01),
                         box("back_line", [0, 0, -.24], [1, 1, .012], DARK, mode="seam", blend=.009),
                         box("back_recess", [0, -.02, -.38], [.3, .24, .08], HULL_D, mode="sub", round=.1)]
    H.append(body)
    M.append(grp("back_plugs", [cyl("collar", [.07, y-.02, -.355], .045, .06, STEEL, axis="z", round=.2),
                                cyl("socket", [.07, y-.02, -.38], .025, .06, DARK, axis="z", mode="sub")], mirror="x"))
    H.append(box("top_plate", [0, y+.28, -.08], [.24, .06, .3], HULL_L, round=.2))
    F.append(box("face_plate", [0, y, .37], [.4, .4, .04], FRAME, round=.1))
    lens("main", [0, y, .385], .135, .16, F, M, G, c=HULL_D)
    pod = clip_box("pod", [.415, y-.01, -.02], [.25, .5, .66], .07, WHITE, top=.09)
    pod["children"] += [box("recess", [0, 0, .33], [.19, .42, .06], HULL_D, mode="sub", round=.15),
                        box("side_line", [.13, -.02, -.02], [.1, .28, .4], DARK, mode="seam", blend=.009),
                        box("top_line", [0, .25, -.06], [1, .2, .012], DARK, mode="seam", blend=.009)]
    H.append(grp("pods", [pod], mirror="x"))
    for i, dy in enumerate((.09, -.11)):
        lens(f"pod_eye{i}", [.415, y+dy, .285], .06, .09, F, M, G, mirror="x")
    F.append(grp("gap", [cyl("hub", [.285, y, -.04], .14, .05, FRAME, axis="x", round=.2)], mirror="x"))
    pivot("pod_pin", [.54, y, -.04], .05, .025, F, M)
    A.append(box("tag", [.541, y+.12, .14], [.012, .04, .13], ACCENT, mirror="x"))
    F.append(cyl("beacon_base", [.16, y+.27, .2], .055, .04, FRAME, round=.2))
    Li.append(cyl("beacon", [.16, y+.315, .2], .034, .08, LIGHT, round=.8))
    F.append(box("conn_panel", [0, y-.02, -.345], [.26, .2, .03], FRAME, round=.1))
    M.append(cyl("handle_bar", [0, y+.17, -.41], .018, .24, STEEL, axis="x", round=.4))
    F.append(box("handle_post", [.1, y+.17, -.375], [.035, .045, .08], FRAME, mirror="x"))
    return H, F, M, G, Ru, A, Li


ABOUT = {
    "sensor_head_wide": "Wide sensor head for a mast or hull. Tapered centre block with two forward lenses, two side pods on axle hubs, each with two hooded lenses in a recessed face. Stands on a bolted swivel ring.",
    "sensor_winged": "Camera block with one big hooded lens, tilting on pins in a yoke, two small solar wings on stub shafts, cable from the back. Stands on a bolted swivel foot.",
    "dish_antenna": "Dish with a feed horn on three struts, tilting on pins in a yoke; toothed tilt wheel and pinion motor on one side. Stands on a bolted ring.",
    "radome": "Patched and seamed radome ball seated on a rubber gasket in a jointed drum with four buttress feet. Bolts down by the feet.",
    "sensor_turret_multi": "Optics turret: centre block with one large hooded lens, two side blocks with two lenses each pinned to it, on a booted swivel base.",
}
LAYERS = (("Hull", .55, .6), ("Frame", .6, .7), ("Metal", .3, 1), ("Glass", .1, .2), ("Rubber", .9, 0), ("Accent", .5, 0), ("Light", .4, 0))

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": [L(n, v, r, m) for (n, r, m), v in zip(LAYERS, globals()[i]()) if v]}, open(out, "w"), indent=1)
        print(i, out.name)
