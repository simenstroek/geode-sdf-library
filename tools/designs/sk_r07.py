"""Form-rule rework of batch 07 (sk_07.py): cast/moulded one-piece housings, yokes and pedestals with fillets, rolled dish rim,
real covers only, no colour marks. Writes the next candidate. Run: python tools/designs/sk_r07.py [id ...]"""
from sk_07 import *          # sk_07 sets sys.path
from sdfkit import lathe

CELL = "#4a6285"


def shell(n, at, size, ch, c, top=0, soft=.02, extra=(), **k):
    """Moulded shell: box with chamfered long edges (and front/back top edges by `top`), facets turning into each other by `soft`."""
    w, h, d = size; s = ch*2**.5
    kids = [box("body", [0, 0, 0], size, c, round=.08),
            box("ch_up", [w/2, h/2, 0], [s, s, d+1], c, rotate=[0, 0, 45], mode="sub", mirror="x", blend=soft),
            grp("ch_dn", [box("cut", [w/2, -h/2, 0], [s, s, d+1], c, rotate=[0, 0, 45])], mode="sub", mirror="x", blend=soft)]
    if top:
        t = top*2**.5
        kids += [box("top_f", [0, h/2, d/2], [w+1, t, t], c, rotate=[45, 0, 0], mode="sub", blend=soft),
                 box("top_b", [0, h/2, -d/2], [w+1, t, t], c, rotate=[45, 0, 0], mode="sub", blend=soft)]
    return grp(n, kids + list(extra), at=at, **k)

def pad(n, w, h, z0, z1, r, c, at=(0, 0), **k):
    """Rounded-rectangle boss/pocket w x h, corner radius r, z0..z1."""
    z, d = (z0+z1)/2, z1-z0
    return grp(n, [box("wide", [0, 0, z], [w, h-2*r, d], c), box("tall", [0, 0, z], [w-2*r, h, d], c),
                   cyl("corner", [w/2-r, h/2-r, z], r, d, c, axis="z", mirror="xy")], at=[at[0], at[1], 0], **k)

def lens(n, at, r, d, M, G, c, fil=.012, **k):
    """Hooded lens at z = at[2]. Returns (hood, bore): hood and bore belong to the housing casting; ring and glass are separate."""
    x, y, z = at
    hood = grp(n, [cyl("hood", [0, 0, d/2-.01], 1.32*r, d+.02, c, axis="z", round=.1),
                   box("brow_cut", [0, -1.4*r, d], [3*r, d*.85, d*.85], c, rotate=[45, 0, 0], mode="sub")], at=[x, y, z], blend=fil, **k)
    bore = cyl(n+"_bore", [x, y, z+d/2+.04], 1.04*r, d, DARK, axis="z", mode="sub", blend=.004, **k)
    M.append(grp(n+"_ring", [cyl("ring", [0, 0, .035], 1.08*r, .03, STEEL, axis="z"), cyl("hole", [0, 0, .035], .84*r, .1, DARK, axis="z", mode="sub")], at=[x, y, z], **k))
    G.append(grp(n+"_glass", [cyl("disc", [0, 0, .018], .95*r, .036, GLASS, axis="z"), ball("dome", [0, 0, .012], [1.3*r, 1.3*r, .08], GLASS),
                              ball("glint", [-.3*r, .3*r, .047], [.22*r, .22*r, .02], "#cfe4ee")], at=[x, y, z], **k))
    return hood, bore

def foot(r, F, M, lugs=4, h=.08):
    """Mounting casting on y = 0 (disc, lugs, tapered bearing boss) with a steel race and bolts. Race top at y = h+.09."""
    F.append(grp("foot", [cyl("disc", [0, h/2, 0], r, h, FRAME, round=.12),
                          grp("lugs", [grp("lug", [box("tab", [r*.98, h*.4, 0], [r*.42, h*.65, r*.42], FRAME, round=.3), cyl("hole", [r*1.04, h*.7, 0], r*.07, .06, DARK, mode="sub")])],
                              repeat=rad(lugs, 0, "y"), rotate=[0, 45, 0], blend=.014),
                          lathe("boss", [0, h+.028, 0], [[r*.74, -.04], [r*.66, -.018], [r*.62, .01], [r*.61, .045]], FRAME) | {"blend": .016}]))
    M.append(cyl("race_ring", [0, h+.078, 0], r*.55, .025, STEEL, round=.2))
    M.append(grp("foot_bolts", [cyl("nut", [0, h+.008, 0], r*.055, .035, STEEL, round=.3)], repeat=rad(8, r*.86, "y")))


def sensor_head_wide():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.34, F, M)
    Ru.append(cyl("boot", [0, .22, 0], .17, .14, RUBBER, round=.2))
    Ru.append(cyl("boot_rib", [0, .22, 0], .19, .03, RUBBER, round=.4))
    y = .57
    eye, bore = lens("eye", [.082, y-.015, .452], .057, .09, M, G, HULL_L, mirror="x")
    nose = shell("centre", [0, y, .02], [.58, .46, .84], .1, HULL_L, top=.09, soft=.024, extra=[
        box("taper", [.36, 0, .42], [.14, 1, .42], HULL_L, rotate=[0, -28, 0], mode="sub", mirror="x", blend=.024),
        box("chin", [0, -.25, .42], [1, .14, .14], HULL_L, rotate=[45, 0, 0], mode="sub", blend=.024)])
    H.append(grp("centre_casting", [
        nose,
        lathe("neck", [0, .34, -.02], [[.17, -.07], [.172, -.02], [.2, .02], [.23, .06]], HULL_L) | {"blend": .025},
        pad("face_boss", .34, .25, .38, .452, .06, HULL_L, at=(0, y-.015), blend=.012),
        cyl("hub_boss", [.29, y, -.02], .155, .05, HULL_L, axis="x", round=.15, mirror="x", blend=.014),
        eye, bore,
        grp("rear_cover", [box("plate", [0, y-.01, -.4], [.3, .22, .1], DARK, round=.2),
                           box("tab", [0, y+.11, -.4], [.13, .06, .1], DARK, round=.25, blend=.02)], mode="seam", blend=.008)]))
    M.append(grp("rear_bolts", [cyl("nut", [.11, y-.01, -.402], .017, .02, STEEL, axis="z", round=.3)], mirror="x"))
    M.append(cyl("rear_bolt_top", [0, y+.11, -.402], .017, .02, STEEL, axis="z", round=.3))
    H.append(box("hatch", [0, y+.232, -.1], [.24, .035, .26], HULL, round=.4))
    F.append(cyl("hinge", [0, y+.245, -.235], .022, .19, FRAME, axis="x", round=.2))
    A.append(box("latch", [0, y+.256, .005], [.09, .022, .03], ACCENT, round=.5))
    # pods: rolled lip round a recessed face, two barrels growing out of it, cooling fins cast on the back
    px = .62
    l1, b1 = lens("pod_in", [-.12, 0, .17], .048, .09, M, G, HULL_L, fil=.01)
    l2, b2 = lens("pod_out", [.075, 0, .17], .086, .09, M, G, HULL_L, fil=.016)
    for lst in (M, G):
        lst[-2:] = [grp("pod_"+lst[-1]["name"], lst[-2:], at=[px, y, .03], mirror="x")]
    pod = shell("pod", [0, 0, 0], [.52, .44, .5], .09, HULL_L, soft=.022, top=.05)
    pin = cyl("pin_boss", [.262, 0, -.13], .085, .03, HULL_L, axis="x", round=.2, blend=.012)
    H.append(grp("pods", [grp("pod_casting", [
        pod,
        pad("recess", .42, .32, .17, .4, .07, HULL_D, mode="sub", blend=.014),
        cyl("hub_boss", [-.262, 0, -.05], .155, .05, HULL_L, axis="x", round=.15, blend=.014),
        pin,
        box("fin", [0, 0, -.262], [.026, .3, .07], HULL_L, round=.4, repeat=lin(nx=5, sx=.068), blend=.01),
        l1, l2, b1, b2,
        grp("top_cover", [box("plate", [.01, .22, -.02], [.32, .12, .24], DARK, round=.25),
                          box("tab", [-.09, .22, .11], [.12, .12, .08], DARK, round=.25, blend=.022)], mode="seam", blend=.008)],
        at=[px, y, .03])], mirror="x"))
    M.append(grp("cover_bolts", [cyl("nut", [px+.12, y+.222, .01], .016, .022, STEEL, round=.3)], mirror="x"))
    F.append(grp("neck_joint", [cyl("bearing", [.325, y, -.02], .13, .03, FRAME, axis="x", round=.1), cyl("axle", [.33, y, -.02], .09, .1, STEEL, axis="x")], mirror="x"))
    pivot("pod_pin", [.89, y, -.1], .045, .025, F, M)
    Li.append(box("lamp", [.14, y+.232, .27], [.07, .03, .05], LIGHT, round=.6, mirror="x"))
    return H, F, M, G, Ru, A, Li


def sensor_winged():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.34, F, M)
    y = .62
    def cheek():
        return grp("cheek", [box("leg", [0, 0, 0], [.07, .36, .24], HULL, round=.3),
                             box("taper_f", [0, 0, .16], [.2, .6, .1], HULL, rotate=[-8, 0, 0], mode="sub", blend=.01),
                             box("taper_b", [0, 0, -.16], [.2, .6, .1], HULL, rotate=[8, 0, 0], mode="sub", blend=.01)],
                   at=[.247, .44, -.02], blend=.022, mirror="x")
    H.append(grp("yoke_casting", [
        lathe("pedestal", [0, .215, -.01], [[.17, -.058], [.14, -.03], [.12, .005], [.15, .055]], HULL),
        box("base", [0, .27, -.02], [.56, .09, .26], HULL, round=.35, blend=.03),
        cheek(),
        cyl("boss", [.247, y, -.02], .11, .075, HULL, axis="x", round=.15, mirror="x", blend=.014)]))
    pivot("tilt_pin", [.285, y, -.02], .048, .025, F, M)
    eye, bore = lens("eye", [0, y, .278], .1, .13, M, G, HULL_L, fil=.016)
    H.append(grp("camera_casting", [
        shell("camera", [0, y, 0], [.42, .42, .5], .08, HULL_L, top=.06, soft=.022),
        pad("hump", .19, .09, -.17, .07, .03, HULL_L, at=(0, y+.22), blend=.022),
        pad("face_boss", .33, .33, .2, .278, .06, HULL_L, at=(0, y), blend=.012),
        cyl("shaft_boss", [.205, y+.135, -.06], .066, .04, HULL_L, axis="x", round=.2, mirror="x", blend=.012),
        pad("back_recess", .25, .25, -.4, -.228, .05, HULL_D, at=(0, y), mode="sub", blend=.012),
        eye, bore]))
    M.append(grp("face_bolts", [bolt("b", [.122, .122, .278], .02, mirror="xy")], at=[0, y, 0]))
    wy, wx, w, h = y+.145, .62, .42, .56
    M.append(grp("shaft", [cyl("rod", [.32, wy, -.06], .032, .24, STEEL, axis="x")], mirror="x"))
    F.append(grp("gland", [cyl("nut", [.232, wy, -.06], .042, .035, FRAME, axis="x", round=.15)], mirror="x"))
    def corners(d, c):
        return [box(f"clip{i}", [sx*w/2, sy*h/2, 0], [d, d, 1], c, rotate=[0, 0, 45], mode="sub", blend=.012) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    H.append(grp("wing", [grp("frame", [box("plate", [0, 0, 0], [w, h, .06], HULL, round=.3), *corners(.17, HULL),
                                        pad("window", w-.07, h-.085, .012, .1, .03, HULL_D, mode="sub", blend=.006),
                                        box("rib", [.02, 0, -.032], [w-.09, .045, .035], HULL, round=.4, repeat=lin(ny=2, sy=.28), blend=.01),
                                        cyl("knuckle", [-w/2+.02, 0, 0], .062, .11, HULL, axis="x", round=.15, blend=.014)])], at=[wx, wy, -.06], mirror="x"))
    cells = grp("panel", [box("cell", [0, 0, .014], [.1, .104, .016], CELL, round=.1, repeat=lin(3, 4, 1, .11, .114)), *corners(.21, CELL)])
    for s in cells["children"][1:]:
        s["blend"] = 0
    G.append(grp("cells", [cells], at=[wx, wy, -.06], mirror="x"))
    Ru.append({"name": "cable", "points": [[.1, y-.06, -.25, .025], [.14, .45, -.32, .025], [.12, .31, -.22, .025], [.1, .27, -.15, .025]], "color": RUBBER, "blend": 0, "curvature": .7})
    F.append(grp("cable_glands", [cyl("top", [.1, y-.06, -.238], .042, .045, FRAME, axis="z", round=.15), cyl("base", [.1, .27, -.16], .042, .04, FRAME, axis="z", round=.15)]))
    return H, F, M, G, Ru, A, Li


def dish_antenna():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.42, F, M)
    y, z, tilt = .92, -.14, -22
    cheek = grp("cheek", [box("leg", [0, 0, 0], [.09, .52, .32], HULL, round=.3),
                          box("taper_f", [0, 0, .185], [.2, .8, .1], HULL, rotate=[-6, 0, 0], mode="sub", blend=.012),
                          box("taper_b", [0, 0, -.185], [.2, .8, .1], HULL, rotate=[6, 0, 0], mode="sub", blend=.012)],
                at=[.205, .68, z], mirror="x", blend=.03)
    H.append(grp("yoke_casting", [
        lathe("column", [0, .28, z+.06], [[.27, -.12], [.2, -.085], [.155, 0], [.17, .1]], HULL),
        shell("saddle", [0, .42, z], [.5, .2, .36], .06, HULL, soft=.014, blend=.04),
        cheek,
        cyl("boss", [.205, y, z], .13, .095, HULL, axis="x", round=.15, mirror="x", blend=.016),
        cyl("motor_seat", [-.25, .64, z], .1, .06, HULL, axis="x", round=.2, blend=.016)]))
    pivot("tilt_pin", [.25, y, z], .055, .03, F, M, False)
    F.append(grp("gear", [cyl("wheel", [0, 0, 0], .19, .05, FRAME, axis="x"), cyl("dish_", [-.03, 0, 0], .13, .03, DARK, axis="x", mode="sub"),
                          grp("teeth", [box("tooth", [0, 0, 0], [.05, .045, .045], FRAME)], repeat=rad(18, .195, "x")),
                          cyl("hub", [-.01, 0, 0], .075, .08, FRAME, axis="x", round=.2)], at=[-.28, y, z]))
    M.append(cyl("gear_cap", [-.34, y, z], .04, .03, STEEL, axis="x", round=.3))
    H.append(grp("motor", [cyl("can", [-.325, .64, z], .08, .11, HULL_D, axis="x", round=.25), cyl("pinion", [-.29, .715, z], .045, .06, STEEL, axis="x")]))
    a, dp, v = .72, .24, .2
    R = (a*a+dp*dp)/(2*dp)
    def T(n, kids, **k): return grp(n, kids, at=[0, y, z], rotate=[tilt, 0, 0], **k)
    bowl = grp("bowl", [ball("outer", [0, 0, v+R], 2*R, WHITE), ball("inner", [0, 0, v+R+.045], 2*R, WHITE, mode="sub"),
                        box("trim", [0, 0, v+dp-1.5], [3, 3, 3], WHITE, mode="intersect")])
    ribs = grp("ribs", [ball("o", [0, 0, v+R], 2*R+.06, WHITE), ball("i", [0, 0, v+R], 2*R-.02, WHITE, mode="sub"),
                        grp("keep", [grp("spokes", [box("spoke", [0, .39, v+.14], [.04, .66, .5], WHITE)], repeat=rad(8, 0, "z"))], mode="intersect")], blend=.012)
    rim = grp("rim", [cyl("o", [0, 0, v+dp], a+.028, .064, WHITE, axis="z", round=1), cyl("i", [0, 0, v+dp], a-.04, .3, WHITE, axis="z", mode="sub", blend=.022)], blend=.012)
    H.append(T("dish", [bowl, ribs, rim,
                        cyl("back_boss", [0, 0, v-.01], .15, .07, WHITE, axis="z", round=.3, blend=.03),
                        cyl("feed_boss", [0, 0, v+.06], .12, .05, WHITE, axis="z", round=.2, blend=.016)]))
    F.append(T("back_hub", [box("block", [0, 0, .02], [.31, .2, .19], FRAME, round=.35),
                            lathe("neck", [0, 0, .135], [[.11, -.06], [.085, -.01], [.09, .03], [.115, .06]], FRAME) | {"rotate": [90, 0, 0], "blend": .025}]))
    M.append(T("trunnion", [cyl("axle", [0, 0, 0], .06, .47, STEEL, axis="x")]))
    H.append(T("feed", [cyl("tube", [0, 0, v+.26], .045, .38, HULL_D, axis="z"),
                        cyl("horn", [0, 0, v+.47], .095, .11, HULL_D, axis="z", round=.25, blend=.012),
                        cyl("mouth", [0, 0, v+.39], .075, .06, DARK, axis="z", mode="sub")]))
    M.append(T("feed_tip", [cyl("collar", [0, 0, v+.1], .062, .025, STEEL, axis="z", round=.2), cyl("cap", [0, 0, v+.535], .055, .035, STEEL, axis="z", round=.4)]))
    struts = []
    for i, ang in enumerate((90, 210, 330)):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        struts.append({"name": f"strut{i}", "brush": "cylinder", "from": [c*(a-.02), s*(a-.02), v+dp+.015], "to": [c*.07, s*.07, v+.47], "radius": .018, "color": STEEL, "blend": 0, "round": 0})
        M.append(T(f"strut_foot{i}", [cyl("pin", [c*(a-.012), s*(a-.012), v+dp+.022], .022, .03, STEEL, axis="z", round=.3)]))
    M.append(T("struts", struts))
    # cable: gland on the dish hub to gland on the saddle back
    F.append(T("hub_gland", [cyl("nut", [.08, -.03, -.085], .04, .045, FRAME, axis="z", round=.15)]))
    F.append(cyl("base_gland", [.08, .41, z-.19], .042, .04, FRAME, axis="z", round=.15))
    Ru.append({"name": "cable", "points": [[.08, .851, -.232, .028], [.1, .68, z-.3, .028], [.09, .45, z-.27, .028], [.08, .41, z-.2, .028]], "color": RUBBER, "blend": 0, "curvature": .7})
    return H, F, M, G, Ru, A, Li


def radome():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    feet = [box("foot", [0, .176, .655], [.24, .33, .23], HULL, round=.2), box("slope", [0, .36, .8], [.4, .2, .2], HULL, rotate=[45, 0, 0], mode="sub", blend=.012),
            pad("pocket", .13, .15, .745, .9, .035, DARK, at=(0, .15), mode="sub", blend=.008)]
    H.append(grp("base_casting", [
        cyl("plinth", [0, .05, 0], .68, .1, HULL, round=.2),
        cyl("drum", [0, .21, 0], .615, .25, HULL, round=.1, blend=.018),
        grp("feet", [grp("one", feet)], repeat=rad(4, 0, "y"), rotate=[0, 45, 0], blend=.025),
        cyl("well", [0, .34, 0], .5, .18, DARK, mode="sub"),
        grp("covers", [grp("cover", [box("plate", [0, .2, .62], [.34, .12, .12], DARK, round=.4),
                                     box("tab", [0, .265, .62], [.12, .06, .12], DARK, round=.3, blend=.02)])], mode="seam", blend=.009, repeat=rad(4, 0, "y"))]))
    M.append(grp("cover_bolts", [grp("pair", [cyl("nut", [.125, .2, .616], .018, .022, STEEL, axis="z", round=.3)], mirror="x")], repeat=rad(4, 0, "y")))
    Ru.append(grp("gasket", [cyl("o", [0, .345, 0], .565, .07, RUBBER, round=.4), cyl("i", [0, .345, 0], .46, .3, RUBBER, mode="sub")]))
    M.append(grp("feet_bolts", [cyl("nut", [0, .345, .63], .035, .03, STEEL, round=.3), cyl("anchor", [0, .14, .75], .032, .03, STEEL, axis="z", round=.3)],
                 repeat=rad(4, 0, "y"), rotate=[0, 45, 0]))
    cy, r = .98, .72
    def raised(n, tool, t, **k):
        return grp(n, [ball("skin", [0, cy, 0], 2*(r+t), WHITE), {**tool, "mode": "intersect"}], blend=.01, **k)
    H.append(grp("ball", [
        ball("shell", [0, cy, 0], 2*r, WHITE),
        raised("top_cover", cyl("c", [0, cy+r, 0], .2, .5, WHITE), .014),
        raised("side_cover", cyl("h", [.65, cy+.06, .1], .18, .5, WHITE, axis="x"), .014),
        raised("front_frame", pad("p", .5, .52, .3, 1.0, .11, WHITE, at=(-.24, cy)), .012),
        grp("hatch_line", [pad("p", .38, .4, .3, 1.0, .08, HULL_D, at=(-.26, cy)),
                           pad("notch", .1, .16, .3, 1.0, .03, HULL_D, at=(-.08, cy), blend=.025)], mode="seam", blend=.016),
        grp("joint", [box("lower", [0, cy-1.4, 0], [2, 2, 2], HULL_D)], mode="seam", blend=.016)]))
    M.append(grp("top_bolts", [cyl("nut", [0, cy+.722, 0], .02, .03, STEEL, round=.3)], repeat=rad(6, .145, "y")))
    M.append(grp("side_bolts", [cyl("n1", [.717, cy+.185, .1], .019, .03, STEEL, axis="x", round=.3), cyl("n2", [.728, cy-.065, .1], .019, .03, STEEL, axis="x", round=.3),
                                cyl("n3", [.698, cy+.06, .225], .019, .03, STEEL, axis="x", round=.3), cyl("n4", [.732, cy+.06, -.025], .019, .03, STEEL, axis="x", round=.3)]))
    M.append(cyl("cap_boss", [0, cy+r+.02, 0], .06, .04, STEEL, round=.3))
    M.append(grp("hinges", [cyl("knuckle", [0, 0, 0], .022, .08, STEEL, round=.2), box("leaf", [-.02, 0, -.012], [.05, .06, .016], STEEL, round=.3)],
                 at=[-.458, cy+.1, .558], rotate=[0, -39, 0]))
    M.append(grp("hinge_low", [cyl("knuckle", [0, 0, 0], .022, .08, STEEL, round=.2), box("leaf", [-.02, 0, -.012], [.05, .06, .016], STEEL, round=.3)],
                 at=[-.458, cy-.1, .558], rotate=[0, -39, 0]))
    A.append(grp("latch", [box("lever", [0, 0, .012], [.045, .13, .03], ACCENT, round=.6)], at=[-.075, cy, .722], rotate=[0, -6, 0]))
    F.append(grp("latch_pivot", [cyl("pin", [0, .045, .005], .034, .035, FRAME, axis="z", round=.3)], at=[-.075, cy, .722], rotate=[0, -6, 0]))
    return H, F, M, G, Ru, A, Li


def sensor_turret_multi():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.38, F, M, h=.1)
    Ru.append(cyl("boot", [0, .24, 0], .24, .13, RUBBER, round=.2))
    Ru.append(cyl("boot_rib", [0, .24, 0], .265, .035, RUBBER, round=.4))
    F.append(cyl("turntable", [0, .33, 0], .29, .06, FRAME, round=.15))
    y = .71
    eye, bore = lens("main", [0, y, .39], .135, .16, M, G, WHITE, fil=.02)
    H.append(grp("centre_casting", [
        shell("centre", [0, y, 0], [.54, .52, .72], .09, WHITE, top=.08, soft=.028),
        lathe("saddle", [0, .41, 0], [[.25, -.06], [.21, -.025], [.215, .01], [.27, .055]], WHITE) | {"blend": .03},
        pad("face_boss", .39, .39, .3, .39, .08, WHITE, at=(0, y), blend=.014),
        cyl("hub_boss", [.27, y, -.04], .15, .045, WHITE, axis="x", round=.15, mirror="x", blend=.014),
        cyl("beacon_seat", [.16, y+.25, .2], .065, .04, WHITE, round=.2, blend=.014),
        cyl("post", [.1, y+.17, -.375], .028, .1, WHITE, axis="z", round=.15, mirror="x", blend=.01),
        pad("back_recess", .32, .26, -.5, -.34, .05, HULL_D, at=(0, y-.02), mode="sub", blend=.012),
        eye, bore]))
    F.append(box("conn_panel", [0, y-.02, -.342], [.27, .21, .024], FRAME, round=.3))
    M.append(grp("back_plugs", [cyl("collar", [.06, y-.02, -.36], .042, .035, STEEL, axis="z", round=.2),
                                cyl("socket", [.06, y-.02, -.38], .023, .04, DARK, axis="z", mode="sub")], mirror="x"))
    M.append(grp("panel_bolts", [cyl("nut", [.11, .075, -.356], .014, .016, STEEL, axis="z", round=.3, mirror="xy")], at=[0, y-.02, 0]))
    A.append(cyl("handle_bar", [0, y+.17, -.418], .022, .25, ACCENT, axis="x", round=.4))
    H.append(box("hatch", [0, y+.262, -.07], [.26, .035, .28], HULL_L, round=.4))
    F.append(cyl("hinge", [0, y+.275, -.215], .022, .2, FRAME, axis="x", round=.2))
    A.append(box("latch", [0, y+.286, .045], [.09, .022, .03], ACCENT, round=.5))
    l1, b1 = lens("pod_eye0", [0, .09, .285], .06, .09, M, G, WHITE, fil=.012)
    l2, b2 = lens("pod_eye1", [0, -.11, .285], .06, .09, M, G, WHITE, fil=.012)
    for lst in (M, G):
        lst[-2:] = [grp("pod_"+lst[-1]["name"], lst[-2:], at=[.415, y-.01, 0], mirror="x")]
    H.append(grp("pods", [grp("pod_casting", [
        shell("pod", [0, 0, -.02], [.25, .5, .66], .07, WHITE, top=.1, soft=.024),
        pad("recess", .19, .42, .285, .5, .05, HULL_D, mode="sub", blend=.012),
        cyl("hub_boss", [-.125, .01, -.02], .15, .045, WHITE, axis="x", round=.15, blend=.014),
        cyl("pin_boss", [.122, .01, -.02], .095, .03, WHITE, axis="x", round=.2, blend=.012),
        l1, l2, b1, b2,
        grp("side_cover", [box("plate", [.125, -.01, -.03], [.1, .27, .34], DARK, round=.3),
                           box("tab", [.125, -.15, -.09], [.1, .07, .14], DARK, round=.3, blend=.022)], mode="seam", blend=.008)],
        at=[.415, y-.01, 0])], mirror="x"))
    M.append(grp("side_bolts", [cyl("nut", [.542, y+.085, .1], .016, .02, STEEL, axis="x", round=.3), cyl("nut2", [.542, y+.085, -.16], .016, .02, STEEL, axis="x", round=.3),
                                cyl("nut3", [.542, y-.125, .1], .016, .02, STEEL, axis="x", round=.3)], mirror="x"))
    F.append(grp("gap", [cyl("bearing", [.292, y, -.04], .125, .03, FRAME, axis="x", round=.1)], mirror="x"))
    pivot("pod_pin", [.548, y, -.04], .05, .025, F, M)
    Li.append(cyl("beacon", [.16, y+.3, .2], .036, .08, LIGHT, round=.8))
    F.append(cyl("beacon_collar", [.16, y+.273, .2], .047, .025, FRAME, round=.2))
    return H, F, M, G, Ru, A, Li


if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        about = ABOUT[i].replace("Patched and seamed radome ball", "Moulded radome ball with bolted covers and a latched hatch,")
        json.dump({"about": about, "layers": [L(n, v, r, m) for (n, r, m), v in zip(LAYERS, globals()[i]()) if v]}, open(out, "w"), indent=1)
        print(i, out.name)
