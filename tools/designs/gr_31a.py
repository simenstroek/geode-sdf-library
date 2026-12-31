"""Grow sheet 31, rows 1-2: footwear (one of a pair), laces, a shoe box, bags, two hats. python tools/designs/gr_31a.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from gr_28b import T, hollow_head, cap_peak, HEAD
from gr_28d import side, last, sole, mouth, insole, ring_, solid, outline
OUT.clear()


def soft(n, front, sidep, c, s=.02, plan=None, **k):
    """Soft bag body: front outline [(x, y)] and side outline [(z, y)], both convex and counter-clockwise; plan: (width, depth) of an oval that softens the corners."""
    W = max(abs(x) for x, _ in front)+.02; Dp = max(abs(z) for z, _ in sidep)+.02; H = max(y for _, y in front)
    kids = [poly("front", front, -Dp, Dp, c, soft=s), grp("sidecut", [side("side", sidep, W, c)], mode="intersect", blend=s)]
    if plan: kids.append(S("cylinder", "plan", [0, H/2, 0], [plan[0], H*2, plan[1]], c, mode="intersect", blend=s))
    return grp(n, kids, **k)
def arch(n, xa, y0, yc, w, t, c, **k):
    """Flat strap bent as an upside-down U in the x-y plane: legs at x = +-xa from y0 up to yc, half ring above; w band width, t thickness."""
    ro, ri = xa+w/2, xa-w/2
    half = grp("half", [cyl("o", [0, yc, 0], ro, t, c, axis="z"), cyl("i", [0, yc, 0], ri, t*3, c, axis="z", mode="sub"), bx("up", -ro-.01, ro+.01, yc, yc+ro+.01, -t, t, c, mode="intersect")])
    return grp(n, [half, bx("leg", ri, ro, y0, yc+.001, -t/2, t/2, c, mirror="x")], **k)
def band_path(n, pts, w, t, c, **k):
    """Flat webbing along points (x, y, z); its width stands upright."""
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = [b[j]-a[j] for j in range(3)]; flat = math.hypot(d[0], d[2]); l = math.dist(a, b)
        out.append(box(f"{n}{i}", P(*[(a[j]+b[j])/2 for j in range(3)]), P(l+t, w, t), c, rotate=[0, round(math.degrees(math.atan2(-d[2], d[0])), 2), round(math.degrees(math.atan2(d[1], flat)), 2)], round=.3))
    return grp(n, out, **k)


@piece("baby_shoes")
def baby_shoes():
    # one baby shoe 11.5 cm long, 7.5 cm high: built 27.5 cm, shrunk to 0.42
    C, D, W, G, I = "#8fc0dd", "#6b9fc2", "#f6f3ec", "#d8d2c6", "#f2e3d0"
    o = dict(L=.275, wh=.056, wb=.069, tw=.058, tl=.070)
    foot = [(-.16, .034), (.06, .030), (.16, .040)]
    top = [(-.16, .150), (-.13, .166), (-.07, .158), (-.035, .164), (.02, .132), (.06, .105), (.10, .092), (.14, .072)]
    mz, mx, ml, fl = -.064, .040, .058, .048
    y = lambda z: at_(top, z)
    from gr_28d import at_, tilt
    y = lambda z: at_(top, z)
    cuts = mouth(mz, mx, ml, fl, C, (.04, .07, .11))
    cuts += [box("counter", [0, .08, -.075], [.3, .2, .003], D, mode="seam", blend=.003, rotate=[-18, 0, 0]),
             box("quarter", [0, .05, .048], [.3, .2, .003], D, mode="seam", blend=.003, rotate=[30, 0, 0])]
    up_ = last("upper", o, top, foot, C, cuts=cuts, puff=1.0, soft=.016)
    big = dict(o, L=.283, wb=.073, tw=.062, tl=.074, wh=.059)
    bigtop = [(z, v+.005) for z, v in top]
    cap = last("cap", big, bigtop, foot, W, cuts=[bx("keep", -.2, .2, -.1, .3, .075, .3, W, mode="intersect", blend=.004)], soft=.016)
    def strap(n, z):
        return last(n, dict(o, wb=o["wb"]+.006, wh=o["wh"]+.006, tw=o["tw"]+.006), [(q, v+.007) for q, v in top], foot, D,
                    cuts=[box("keep", [0, y(z)-.03, z], [.4, .19, .030], D, rotate=[16, 0, 0], mode="intersect", blend=.004),
                          bx("low", -.2, .2, -.1, .062, -.3, .3, D, mode="sub"), *mouth(mz, mx, ml, fl, D)], soft=.016)
    straps = [strap("strap1", -.002), strap("strap2", .042)]
    tabs = [box(f"tab{i}", [.0665, .088, z], [.008, .030, .030], W, rotate=[16, 0, 0], round=.4) for i, z in enumerate((-.006, .038))]
    rim = ring_("collar", mz, mx+.006, ml+.005, lambda z: y(z)-.006, .011, I)
    pull = [box("pull", [0, y(-.13)-.002, -.1385], [.026, .040, .009], D, rotate=[-8, 0, 0], round=.45)]
    base = sole("sole", o, foot, [(-.16, 0), (.06, 0), (.16, .016)], W, g=.008, soft=.010, kids=[box("line", [0, .018, 0], [.4, .0035, .4], G, mode="seam", blend=.003)])
    s = lambda n, k: [grp(n, k, size=.42)]
    return "Baby's soft blue sneaker: padded collar, white toe cap, two hook-and-loop straps, thick white sole", [
        layer("Canvas", "canvas", s("upper", [up_, *straps, *tabs, *pull])), layer("Cotton", "cotton", s("lining", [rim, insole(mz, mx, ml, fl, I)])),
        layer("Rubber", "rubber", s("rubber", [base, cap]), rough=.55)], {"setting": ["home", "shop"], "mount": "surface"}


@piece("bunny_slippers")
def bunny_slippers():
    # one pink bunny slipper 27 cm long, 17 cm high with the ears
    C, L_, IN, K, N, R = "#f4a9bd", "#f9c8d5", "#fbdbe3", "#2b2225", "#e0647f", "#c7cbd1"
    o = dict(L=.27, wh=.054, wb=.068, tw=.064, tl=.072)
    head = grp("head", [ball("vamp", [0, .032, .038], [.134, .112, .15], C), ball("muzzle", [0, .040, .082], [.13, .10, .112], C, blend=.025),
                        ball("cheek", [.032, .035, .105], [.062, .048, .05], C, blend=.016, mirror="x"),
                        bx("floor", -.2, .2, -.1, .018, -.3, .3, C, mode="sub", blend=.006),
                        ball("room", [0, .034, -.012], [.096, .084, .13], C, mode="sub", blend=.006)])
    bed = grp("bed", [S("cylinder", "heel", [0, .024, -.072], [.116, .030, .126], C, round=.45), bx("mid", -.056, .056, .009, .039, -.075, .03, C, round=.4, blend=.02),
                      S("cylinder", "hollow", [0, .052, -.066], [.088, .032, .11], C, mode="sub", blend=.006)])
    cuff = fine("cuff", [spl("c", [[-.050, .036, -.040, .011], [-.047, .066, -.008, .015], [-.028, .083, .010, .016], [0, .088, .015, .017],
                                    [.028, .083, .010, .016], [.047, .066, -.008, .015], [.050, .036, -.040, .011]], L_)], 8)
    ears, inner = [], []
    for s in (1, -1):
        a = -s*(12 if s > 0 else 17)
        ears.append(grp(f"ear{s}", [ball("e", [0, .050, 0], [.044, .108, .028], C), ball("dish", [0, .055, .018], [.026, .078, .016], C, mode="sub", blend=.003)], at=[s*.030, .072, .040], rotate=[-8, 0, a]))
        inner.append(grp(f"in{s}", [ball("i", [0, .055, .007], [.025, .076, .012], IN)], at=[s*.030, .072, .040], rotate=[-8, 0, a]))
    eyes = [ball("eye", [.029, .067, .126], .015, K, mirror="x")]
    nose = [ball("nose", [0, .054, .1375], [.020, .014, .012], N), rod("lip", [0, .051, .1385], [0, .040, .138], .0022, N),
            T("smile", [(-.015, .042, .135, .0022), (-.008, .035, .1365, .0022), (0, .040, .138, .0022), (.008, .035, .1365, .0022), (.015, .042, .135, .0022)], N)]
    under = [S("cylinder", "heel", [0, .006, -.072], [.118, .012, .128], R, round=.3), bx("mid", -.055, .055, 0, .012, -.075, .05, R, round=.2),
             S("cylinder", "toe", [0, .011, .055], [.11, .022, .13], R, round=.3)]
    return "Fluffy pink bunny slipper: a bunny face with two upright ears, rolled cuff, open heel with a soft footbed", [
        layer("Wool", "wool", [head, bed, *ears]), layer("Wool_light", "wool", [cuff, *inner, insole(-.066, .042, .052, .036, IN)]), layer("Wool_nose", "wool", nose),
        layer("Obsidian", "obsidian", eyes), layer("Rubber", "rubber", under)], {"setting": ["home"], "mount": "surface"}


@piece("glass_slipper")
def glass_slipper():
    # one glass high heel 24 cm long, 15 cm high: thin walls, stiletto heel, a little glass bow
    C, C2 = "#d9edf6", "#eef8fc"
    o = dict(L=.232, wh=.032, wb=.043, tw=.024, tl=.052, form="point")
    foot = [(-.13, .094), (-.085, .090), (-.035, .060), (.02, .018), (.05, .011), (.13, .012)]
    top = [(-.13, .142), (-.105, .143), (-.075, .120), (-.035, .086), (.005, .056), (.035, .047), (.065, .045), (.095, .037), (.13, .025)]
    def body(n, oo, t, soft_, **k): return grp(n, [solid("line", t, foot, C), outline("trim", oo, 0, C, mode="intersect", blend=soft_)], **k)
    oin = dict(o, L=o["L"]-.008, wh=.028, wb=.039, tw=.020, tl=.048)
    inner = body("inner", oin, [(z, v-.0042) for z, v in top], .010, mode="sub")
    opening = grp("opening", [S("cylinder", "m", [0, .2, -.040], [.056, .4, .150], C),
                              bx("above", -.1, .1, .02, .3, -.2, .2, C, mode="intersect")], mode="sub", blend=.003)
    up_ = grp("upper", [body("outer", o, top, .014), inner, opening])
    gr = [(-.13, .085), (-.085, .081), (-.035, .050), (.02, .006), (.045, .0), (.09, .0), (.13, .006)]
    base = sole("sole", o, foot, gr, C2, g=.0015, soft=.002)
    heel = [lathe("heel", [0, 0, -.092], [[.0085, 0], [.0085, .006], [.0062, .012], [.0075, .045], [.012, .070], [.019, .086]], C2),
            lathe("seat", [0, 0, -.088], [[.012, .072], [.022, .088], [.022, .092]], C2, blend=.006)]
    bow_ = [ball("p", [s*.012, .049, .066], [.026, .008, .016], C2, rotate=[14, s*24, s*10]) for s in (-1, 1)]
    bow_ += [ball("q", [s*.009, .049, .078], [.020, .007, .011], C2, rotate=[14, -s*35, s*8]) for s in (-1, 1)]
    bow_ += [ball("knot", [0, .051, .068], .012, C2)]
    return "Glass slipper: pointed pump of clear glass with a thin shell, slim tapered heel and a glass bow on the toe", [
        layer("Clear_glass", "clear_glass", [up_, base, *heel, *bow_])], {"setting": ["home"], "mount": "surface"}


@piece("shoelaces")
def shoelaces():
    # a tied bundle of laces 25 cm long, lying flat; lace 7 mm thick
    C, D, M = "#d0574c", "#b4453d", "#d3d6da"
    r = .0036
    loops = []
    for i, (xl, xr, w, y, dz) in enumerate(((.118, .108, .034, r, 0), (.104, .120, .023, r+.0045, .004), (.112, .096, .012, r+.009, -.004))):
        pts = [(0, y, -.004, r), (-.030, y, w*.55+dz, r), (-xl*.72, y, w+dz, r), (-xl, y, w*.45+dz, r), (-xl, y, -w*.55+dz, r), (-xl*.70, y, -w+dz, r), (-.030, y, -w*.5+dz, r),
               (0, y, .002, r), (.030, y, w*.55-dz, r), (xr*.70, y, w-dz, r), (xr, y, w*.55-dz, r), (xr, y, -w*.45-dz, r), (xr*.72, y, -w-dz, r), (.030, y, -w*.55-dz, r), (0, y, -.004, r)]
        loops.append(T(f"loop{i}", pts, C))
    knot_ = [torus(f"wrap{i}", [x, .0105, 0], .0098, .0042, D, axis="x", rotate_=0) if False else torus(f"wrap{i}", [x, .0125, 0], .0095, .0042, D, axis="x") for i, x in enumerate((-.0085, 0, .0085))]
    knot_.append(box("core", [0, .0105, 0], [.022, .016, .018], D, round=.6))
    tails = [T("tail_a", [(0, .020, 0, r), (.012, .012, .024, r), (-.004, r, .052, r), (-.044, r, .066, r), (-.078, r, .078, r)], C),
             T("tail_b", [(0, .020, 0, r), (-.008, .012, -.026, r), (.012, r, -.050, r), (.050, r, -.058, r), (.084, r, -.072, r)], C)]
    tips = [rod("tip_a", [-.076, .0042, .0773], [-.100, .0042, .086], .0042, M, .3), rod("tip_b", [.082, .0042, -.0712], [.104, .0042, -.0815], .0042, M, .3)]
    turn = lambda n, k: [grp(n, k, rotate=[0, 28, 0])]
    return "A pair of red shoelaces wound into a bundle and knotted in the middle, two metal-tipped ends", [
        layer("Cotton", "cotton", turn("laces", loops+knot_+tails)), layer("Steel", "steel", turn("tips", tips))], {"setting": ["home", "shop"], "mount": "surface"}


@piece("shoe_box")
def shoe_box():
    # cardboard shoe box 33 x 20 x 13 cm with a lid that lifts off; empty
    C, L_, D = "#c89a68", "#d6aa78", "#a97e50"
    body = [bx("body", -.158, .158, 0, .116, -.093, .093, C, round=.012), bx("inside", -.152, .152, .006, .2, -.087, .087, D, mode="sub"),
            grp("corner", [bx("v", .1435, .1465, -.02, .09, .08, .11, D)], mode="seam", blend=.0022, mirror="xz")]
    lid = [bx("lid", -.166, .166, .082, .130, -.101, .101, L_, round=.015), bx("under", -.1595, .1595, .0, .124, -.0945, .0945, D, mode="sub"),
           cyl("thumb", [.166, .082, 0], .019, .04, D, axis="x", mode="sub")]
    return "Plain cardboard shoe box: empty tray and a lid with an overhang and a thumb notch", [
        layer("Cardboard", "cardboard", body), layer("Cardboard_lid", "cardboard", lid)], {"setting": ["home", "shop"], "mount": "surface", "parts": {"lid": part(["Cardboard_lid"], "loose", [0, .13, 0])}}


@piece("duffel_bag")
def duffel_bag():
    # sports duffel 52 cm long, 27 cm across, 40 cm with the handles up
    C, D, K, M = "#69a9b8", "#487886", "#2c3a41", "#d5d9dc"
    Y = .128
    def barrel(n, g, c):
        prof = [[.07+g, -.250-g], [.118+g, -.243-g*.5], [.134+g, -.215], [.128+g, -.11], [.133+g, 0], [.128+g, .11], [.134+g, .215], [.118+g, .243+g*.5], [.07+g, .250+g]]
        return grp(n, [lathe("l", [0, 0, 0], prof, c)], at=[0, Y, 0], rotate=[0, 0, -90])
    def flat(c): return bx("ground", -.4, .4, -.2, .006, -.3, .3, c, mode="sub", blend=.02)
    def sag(c): return cyl("sag", [0, Y+.40, 0], .28, .6, c, axis="z", mode="sub", blend=.03)
    body = grp("body", [barrel("b", 0, C), sag(C), flat(C),
                        grp("ends", [bx("a", .2115, .2155, -.1, .4, -.3, .3, D)], mode="seam", blend=.004, mirror="x"),
                        bx("zip_slot", -.19, .19, .2, .4, -.004, .004, K, mode="seam", blend=.004)])
    def wrap(n, x):
        return grp(n, [barrel("b", .0045, D), sag(D), flat(D), bx("keep", x-.017, x+.017, -.1, .4, -.3, .3, D, mode="intersect", blend=.002)])
    straps = [wrap("strap_l", -.085), wrap("strap_r", .085)]
    handles = []
    for s in (1, -1):
        handles.append(grp(f"handle{s}", [arch("a", .085, -.01, .065, .030, .010, D), cyl("grip", [0, .160, 0], .012, .075, K, axis="x", round=.5)], at=[0, .232, s*.064], rotate=[-s*12, 0, 0]))
    pocket = [bx("pocket_edge", -.07, .07, .148, .160, .116, .136, D, round=.4)]
    pulls = [box("pull", [.176, .258, .002], [.030, .008, .012], M, round=.4), torus("ring", [.254, .17, 0], .020, .0055, M, axis="z")]
    lug = [bx("lug", .236, .256, .172, .205, -.014, .014, D, round=.3, mirror="x")]
    return "Canvas sports duffel: soft barrel body with seamed ends, two webbing straps that rise into handles, zip on top", [
        layer("Canvas", "canvas", [body], hollow=True), layer("Canvas_strap", "canvas", straps+handles+pocket+lug, rough=.8), layer("Steel", "steel", pulls)], {"setting": ["home"], "mount": "surface"}


@piece("shoulder_bag")
def shoulder_bag():
    # messenger bag 36 x 26 x 11 cm, its long strap looping onto the ground in front
    C, F, D, M = "#7d8a58", "#8b9963", "#55603d", "#a79a72"
    body = soft("body", [(-.170, 0), (.170, 0), (.183, .13), (.172, .262), (-.172, .262), (-.183, .13)],
                [(-.045, 0), (.047, 0), (.060, .09), (.042, .262), (-.042, .262), (-.052, .09)], C, s=.022)
    flap = soft("flap", [(-.172, .098), (.172, .098), (.182, .15), (.176, .274), (-.176, .274), (-.182, .15)],
                [(-.052, .215), (.062, .09), (.075, .10), (.058, .24), (.040, .276), (-.040, .276), (-.055, .25)], F, s=.012)
    st = []
    for x in (-.095, .095):
        st += [band_path("s", [(x, .160, .0665), (x, .10, .0725), (x, .035, .064)], .001, .001, D) if False else grp("strap", [
            box("up", [x, .128, .0692], [.028, .086, .009], D, rotate=[-8, 0, 0], round=.3), box("low", [x, .066, .0655], [.028, .066, .009], D, rotate=[6, 0, 0], round=.3)])]
    buckle = [grp("buckle", [box("o", [0, 0, 0], [.042, .030, .010], M, round=.3), box("i", [0, 0, 0], [.026, .015, .05], M, mode="sub")], at=[x, .092, .0742]) for x in (-.095, .095)]
    tab = [bx("tab", s*.168 if s > 0 else -.196, .196 if s > 0 else -.168, .200, .250, -.020, .020, D, round=.3) for s in (1, -1)]
    loop = fine("loop", [spl("l", [[-.188, .235, 0, .008], [-.215, .14, .02, .008], [-.222, .030, .06, .008], [-.17, .010, .13, .008], [-.02, .010, .158, .008],
                                    [.14, .010, .14, .008], [.222, .030, .07, .008], [.215, .14, .02, .008], [.188, .235, 0, .008]], D)], 4)
    wide = []
    for dy in (.010,):
        wide.append(fine("loop2", [spl("l", [[-.188, .235-.012, 0, .008], [-.210, .14, .018, .008], [-.214, .030+dy, .055, .008], [-.165, .010, .118, .008], [-.02, .010, .143, .008],
                                             [.14, .010, .126, .008], [.213, .030+dy, .062, .008], [.210, .14, .018, .008], [.188, .235-.012, 0, .008]], D)], 4))
    slide = [box("slide", [.06, .012, .146], [.030, .022, .046], M, rotate=[0, 8, 0], round=.3)]
    return "Canvas messenger bag: soft body, front flap held by two buckled straps, long shoulder strap lying in a loop", [
        layer("Canvas", "canvas", [body, flap], hollow=True), layer("Canvas_strap", "canvas", st+tab+[loop]+wide, rough=.8), layer("Brass", "brass", buckle+slide, rough=.45)], {"setting": ["home", "shop"], "mount": "surface"}


@piece("plastic_bag")
def plastic_bag():
    # thin carrier bag 36 cm wide, 50 cm high, open and empty; walls 6 mm
    C, D = "#f7fbfd", "#e6eff4"
    outer = soft("outer", [(-.140, 0), (.146, 0), (.180, .13), (.168, .34), (.146, .50), (-.146, .50), (-.170, .34), (-.176, .13)],
                 [(-.066, 0), (.068, 0), (.086, .09), (.062, .30), (.013, .50), (-.013, .50), (-.058, .30), (-.082, .10)], C, s=.022)
    inner = soft("inner", [(-.134, .008), (.140, .008), (.173, .13), (.161, .34), (.138, .42), (-.138, .42), (-.163, .34), (-.169, .13)],
                 [(-.059, .008), (.061, .008), (.078, .09), (.055, .30), (.012, .42), (-.012, .42), (-.051, .30), (-.074, .10)], C, s=.018)
    inner["mode"] = "sub"
    u = grp("dip", [S("cylinder", "c", [0, .50, 0], [.196, .4, .34], C, axis="z") if False else ball("c", [0, .50, 0], [.20, .34, .5], C)], mode="sub", blend=.008)
    folds_ = [box(f"crease{i}", [x, y, z], [.008, l, .020], D, rotate=[rx, 0, a], mode="sub", blend=.024, round=.6) for i, (x, y, z, a, l, rx) in enumerate(
        ((-.11, .20, .086, 14, .18, -3), (-.045, .11, .093, -28, .12, -2), (.085, .24, .078, -12, .16, -12), (.13, .10, .092, 34, .09, -2)))]
    back = [box("bcrease", [x, .18, -.090], [.008, .18, .020], D, rotate=[4, 0, a], mode="sub", blend=.024, round=.6) for x, a in ((-.07, -12), (.08, 18))]
    gusset = [grp("gusset", [bx("line", .12, .2, -.1, .42, -.002, .002, D)], mode="seam", blend=.010, mirror="x")]
    bag = grp("bag", [outer, inner, u, *folds_, *back, *gusset])
    return "Thin white plastic carrier bag: open and empty, gathered sides, two loop handles", [layer("Plastic", "plastic", [bag], rough=.22)], {"setting": ["shop", "home"], "mount": "surface"}


@piece("paper_bag")
def paper_bag():
    # kraft shopping bag 26 x 32 x 13 cm (43 cm with handles), open and empty
    C, D, H = "#e2b477", "#c89a60", "#d6a86c"
    bag = grp("bag", [soft("outer", [(-.130, 0), (.130, 0), (.134, .322), (-.134, .322)], [(-.066, 0), (.066, 0), (.062, .322), (-.062, .322)], C, s=.004),
                      bx("inside", -.1255, .1255, .006, .5, -.0575, .0575, D, mode="sub"),
                      grp("v", [poly("tri", [(-.045, .34), (0, .285), (.045, .34)], .10, .16, C)], rotate=[0, 90, 0], mode="sub"),
                      grp("v2", [poly("tri", [(-.045, .34), (0, .285), (.045, .34)], .10, .16, C)], rotate=[0, -90, 0], mode="sub"),
                      grp("crease", [box("c", [.133, .19, 0], [.03, .27, .003], D, mode="paint") if False else box("c", [.133, .19, 0], [.03, .28, .0035], D)], mode="seam", blend=.004, mirror="x"),
                      grp("diag", [box("d", [.133, .030, s*.030], [.03, .082, .0035], D, rotate=[s*48, 0, 0]) for s in (1, -1)], mode="seam", blend=.004, mirror="x"),
                      bx("fold", -.2, .2, .0535, .0565, -.2, .2, D, mode="seam", blend=.0025)])
    def handle(n, z, lean):
        return grp(n, [bent("h", [(-.052, -.03, 0), (-.052, .06, 0), (-.030, .108, 0), (.030, .108, 0), (.052, .06, 0), (.052, -.03, 0)], .0052, H, f=.04),
                       bx("patch", -.075, -.030, -.062, -.022, -.0055, .0, D, mirror="x")], at=[0, .312, z], rotate=[lean, 0, 0])
    return "Brown kraft paper bag: open and empty, folded side gussets, two twisted paper handles", [
        layer("Paper", "paper", [bag, handle("front", .0585, 3), handle("back", -.0535, -3)])], {"setting": ["shop", "home"], "mount": "surface"}


@piece("tote_bag")
def tote_bag():
    # canvas tote 38 x 39 x 11 cm, 64 cm with the handles; open and empty
    C, H, D = "#fff5dc", "#f6e9c8", "#e2d3ae"
    bag = grp("bag", [soft("outer", [(-.176, 0), (.180, 0), (.193, .388), (-.191, .388)], [(-.047, 0), (.048, 0), (.058, .08), (.034, .388), (-.034, .388), (-.056, .09)], C, s=.016),
                      grp("inner", [soft("in", [(-.168, .010), (.172, .010), (.185, .45), (-.183, .45)], [(-.040, .010), (.041, .010), (.050, .08), (.027, .39), (.027, .45), (-.027, .45), (-.027, .39), (-.048, .09)][:4] + [(.027, .45), (-.027, .45), (-.048, .09)], C, s=.01)], mode="sub"),
                      bx("hem", -.3, .3, .355, .3585, -.2, .2, D, mode="seam", blend=.003),
                      ])
    def handle(n, z, lean):
        return grp(n, [arch("a", .078, -.075, .162, .028, .008, H),
                       bx("stitch", -.094, -.062, -.070, -.064, -.001, .0062 if lean > 0 else .001, D, mirror="x") if lean > 0 else bx("stitch", -.094, -.062, -.070, -.064, -.0062, .001, D, mirror="x")],
                   at=[0, .375, z], rotate=[lean, 0, 0])
    return "Cream canvas tote: open soft bag with a hemmed top and two long flat handles", [
        layer("Canvas", "canvas", [bag], hollow=True), layer("Canvas_strap", "canvas", [handle("front", .0385, 2), handle("back", -.0385, -2)], rough=.82)], {"setting": ["shop", "home"], "mount": "surface"}


@piece("fanny_pack")
def fanny_pack():
    # waist pack 32 x 15 x 10 cm, its belt standing in a loop behind
    C, P2, D, K, M = "#e0735a", "#e98a70", "#a84e3c", "#3b3e46", "#c9ccd0"
    body = grp("body", [soft("b", [(-.105, 0), (.105, 0), (.165, .085), (.150, .135), (.07, .155), (-.07, .155), (-.150, .135), (-.165, .085)],
                             [(-.035, 0), (.030, 0), (.055, .05), (.045, .125), (.015, .155), (-.035, .155), (-.045, .08)], C, s=.022, plan=(.40, .15)),
                        bx("zip", -.14, .14, .128, .1315, -.01, .2, D, mode="seam", blend=.004)])
    pocket = grp("pocket", [soft("p", [(-.080, .012), (.080, .012), (.108, .075), (.098, .096), (-.098, .096), (-.108, .075)],
                                 [(.0, .012), (.052, .012), (.068, .05), (.060, .096), (.0, .096)], P2, s=.012),
                            bx("zip", -.082, .082, .078, .0815, .03, .2, D, mode="seam", blend=.004)])
    def pull(n, x, y, z): return grp(n, [box("t", [0, -.012, .004], [.010, .026, .006], K, round=.4), box("e", [0, .002, .002], [.016, .010, .010], M, round=.3)], at=[x, y, z])
    pulls = [pull("pull1", -.11, .130, .050), pull("pull2", -.060, .080, .067)]
    pts = [(-.150, .092, -.005), (-.196, .096, -.040), (-.205, .100, -.095), (-.165, .103, -.150), (-.085, .105, -.180), (0, .105, -.188), (.085, .105, -.180), (.165, .103, -.150), (.205, .100, -.095), (.196, .096, -.040), (.150, .092, -.005)]
    belt = [band_path("belt", pts, .038, .009, K)]
    ears = [bx("ear", .128, .166, .065, .122, -.022, .016, D, round=.35, mirror="x")]
    clips = [grp("clip", [box("m", [0, 0, 0], [.064, .046, .020], K, round=.3), box("g", [.006, 0, .012], [.004, .06, .012], C, mode="sub"), box("s", [-.014, 0, .012], [.022, .014, .012], K, mode="sub")], at=[-.04, .105, -.187]),
             box("adj", [.198, .0985, -.070], [.018, .050, .030], K, rotate=[0, 8, 0], round=.3)]
    return "Coral waist pack: curved pouch with a zipped front pocket, dark webbing belt with a clip buckle", [
        layer("Cloth", "cloth", [body, pocket, *ears], rough=.75, hollow=True), layer("Cloth_belt", "cloth", belt), layer("Plastic", "plastic", clips, rough=.4), layer("Steel", "steel", pulls)], {"setting": ["home", "shop"], "mount": "surface"}


@piece("coin_purse")
def coin_purse():
    # kiss-lock purse 12 x 10.5 x 5 cm
    C, B, D = "#a9552d", "#c3a362", "#8a421f"
    body = grp("body", [soft("b", [(-.052, 0), (.052, 0), (.066, .020), (.046, .080), (-.046, .080), (-.066, .020)],
                             [(-.018, 0), (.018, 0), (.029, .024), (.008, .083), (-.008, .083), (-.029, .024)], C, s=.010, plan=(.155, .072)),
                        ])
    def frame(n, z, lean):
        return grp(n, [bent("f", [(-.047, -.026, 0), (-.047, .012, 0), (-.038, .020, 0), (.038, .020, 0), (.047, .012, 0), (.047, -.026, 0)], .0042, B, f=.012)], at=[0, .070, z], rotate=[lean, 0, 0])
    fill = bx("mouth", -.045, .045, .072, .090, -.006, .006, D, round=.4)
    clasp = [rod("stem_a", [-.004, .088, .003], [.0065, .101, .003], .0022, B), rod("stem_b", [.004, .088, -.003], [-.0065, .101, -.003], .0022, B),
             ball("knob_a", [.0068, .1035, .003], .012, B), ball("knob_b", [-.0068, .1035, -.003], .012, B)]
    return "Brown leather coin purse: soft gathered pouch on a brass frame with a two-ball snap clasp", [
        layer("Leather", "leather", [body, fill], rough=.4, hollow=True), layer("Brass", "brass", [frame("front", .0075, 6), frame("back", -.0075, -6), *clasp])], {"setting": ["home", "shop"], "mount": "surface"}


@piece("school_bag")
def school_bag():
    # backpack 31 x 43 x 19 cm
    C, P2, D, K, M = "#4d7fbe", "#5b8ecb", "#35598a", "#2f3a4c", "#c9ccd0"
    def dome(n, c, hw, y0, yc, zside, s, plan):
        front = [(-hw+.012, y0), (hw-.012, y0), (hw, y0+.04), (hw*.97, yc)]+[(hw*.97*math.cos(a), yc+(.425-yc)*math.sin(a)) for a in (math.radians(q) for q in (30, 55, 75))]
        front += [(-x, y) for x, y in reversed(front[3:])]+[(-hw, y0+.04)]
        return soft(n, front, zside, c, s=s, plan=plan)
    body = grp("body", [dome("b", C, .155, 0, .30, [(-.062, 0), (.058, 0), (.076, .06), (.068, .26), (.045, .36), (.012, .425), (-.035, .425), (-.068, .32)], .032, (.40, .21)),
                        grp("zip", [arch("a", .118, .09, .285, .005, .3, D)], mode="seam", blend=.005)])
    pocket = grp("pocket", [soft("p", [(-.112, .018), (.112, .018), (.122, .05), (.118, .165), (.095, .185), (-.095, .185), (-.118, .165), (-.122, .05)],
                                 [(.02, .018), (.095, .018), (.112, .06), (.104, .15), (.080, .185), (.02, .185)], P2, s=.018),
                            bx("zip", -.10, .10, .150, .1545, .05, .2, D, mode="seam", blend=.005)])
    loop = [fine("loop", [spl("l", [[-.050, .405, -.020, .010], [-.035, .455, -.022, .010], [0, .468, -.022, .010], [.035, .455, -.022, .010], [.050, .405, -.020, .010]], D)], 4)]
    straps = []
    for s in (1, -1):
        pts = [(.052, .395, -.048, .0), (.072, .405, -.095, 0), (.092, .340, -.124, 0), (.106, .220, -.128, 0), (.115, .110, -.112, 0), (.118, .040, -.050, 0)]
        for k, dx in enumerate((-.014, 0, .014)):
            straps.append(fine(f"strap{s}{k}", [spl("s", [[s*(x+dx), y, z, .010] for x, y, z, _ in pts], D)], 4))
    pulls = []
    for i, (x, y, z) in enumerate(((-.014, .405, .026), (.014, .405, .026), (-.070, .150, .112))):
        pulls.append(grp(f"pull{i}", [box("t", [0, -.015, .004], [.011, .032, .007], K, round=.4), box("e", [0, .002, 0], [.012, .012, .016], M, round=.3)], at=[x, y, z]))
    return "Blue school backpack: rounded top, zipped front pocket, grab loop and two padded shoulder straps", [
        layer("Cloth", "cloth", [body, pocket], rough=.75, hollow=True), layer("Cloth_strap", "cloth", loop+straps), layer("Steel", "steel", pulls)], {"setting": ["school", "home"], "mount": "surface"}


@piece("laundry_bag")
def laundry_bag():
    # drawstring sack 40 x 56 x 30 cm, open and empty
    C, D, K, W = "#e2f4ee", "#c5e0d7", "#4f7196", "#d8b98a"
    def sack(n, g, fl):
        prof = [[.10-g, fl], [.142-g, fl+.012], [.156-g, .07], [.150-g, .16], [.128-g, .28], [.100-g, .38], [.066-g, .445], [.038-g*.6, .478], [.050-g, .505], [.072-g, .545]]
        return grp(n, [lathe("l", [-.042, 0, 0], prof, C), lathe("r", [.042, 0, 0], prof, C, blend=.03)])
    inner = sack("inner", .007, .009); inner["mode"] = "sub"
    top_cut = bx("open", -.11, .11, .50, .7, -.022, .022, D, mode="sub", blend=.006)
    folds_ = grp("folds", [box(f"f{i}", [x, .425, z*1.07], [.008, .11, .010], D, rotate=[tx, 0, a], round=.6) for i, (x, z, tx, a) in enumerate(
        ((-.07, .060, -22, -26), (-.022, .060, -26, -8), (.030, .061, -26, 10), (.078, .056, -22, 28), (-.05, -.060, 24, -18), (.05, -.060, 24, 18)))], mode="sub", blend=.026)
    frill = grp("frill", [cyl("n", [.0, .545, 0], .019, .05, D, axis="z", repeat=lin(5, 1, 1, .048, 0, 0))] if False else [box("n", [x, .548, 0], [.022, .030, .3], D, rotate=[0, 0, 45]) for x in (-.084, -.042, 0, .042, .084)], mode="sub", blend=.008)
    body = grp("body", [sack("outer", 0, 0), inner, top_cut, folds_, frill, bx("seam", -.3, .3, .035, .0385, -.3, .3, D, mode="seam", blend=.004)])
    cord = [fine("tie", [spl("t", [[-.090, .480, 0, .0065], [-.060, .478, .040, .0065], [0, .478, .046, .0065], [.060, .478, .040, .0065], [.090, .480, 0, .0065],
                                   [.060, .478, -.040, .0065], [0, .478, -.046, .0065], [-.060, .478, -.040, .0065], [-.090, .480, 0, .0065]], K)], 4),
            fine("hang", [spl("a", [[.055, .478, .040, .0062], [.105, .43, .085, .0062], [.122, .34, .12, .0062], [.128, .27, .128, .0062]], K),
                          spl("b", [[.055, .478, .040, .0062], [.085, .42, .092, .0062], [.088, .34, .128, .0062], [.098, .27, .140, .0062]], K)], 4)]
    toggle = [cyl("toggle", [.113, .275, .134], .020, .030, W, rotate=[0, 40, 90], round=.4), ball("end_a", [.129, .252, .128], .022, W), ball("end_b", [.099, .250, .140], .022, W)]
    ends = [rod("e1", [.128, .272, .128], [.129, .250, .128], .0065, K), rod("e2", [.098, .272, .140], [.099, .25, .140], .0065, K)]
    return "Mint drawstring laundry bag: soft open sack, empty, gathered at the neck by a blue cord with a wooden stopper", [
        layer("Cotton", "cotton", [body], hollow=True), layer("Cotton_cord", "cotton", cord+ends), layer("Wood", "lumber", toggle)], {"setting": ["home"], "mount": "surface"}


@piece("fur_hat")
def fur_hat():
    # ushanka 27 cm wide, 26 cm high with the ear flaps hanging
    F, F2, C, K = "#8d6a4b", "#a98765", "#6d5140", "#3a2c23"
    crown = grp("crown", [lathe("dome", [0, 0, 0], [[.110, .128], [.114, .165], [.107, .208], [.085, .240], [.048, .257], [.004, .261]], C),
                          grp("head", [hollow_head("h", .118, K, r=.096)], at=[0, .118, 0], mode="sub"),
                          bx("s1", -.0018, .0018, .15, .3, -.2, .2, K, mode="seam", blend=.003), bx("s2", -.2, .2, .15, .3, -.0018, .0018, K, mode="seam", blend=.003)])
    def band(n, y0, y1, ro, ri, c, cut, **k):
        return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=.3), cyl("i", [0, (y0+y1)/2, 0], ri, .5, c, mode="sub"), *cut], **k)
    front = band("brow", .140, .222, .134, .108, F2, [side("front", [(.052, .10), (.20, .10), (.20, .30), (.075, .30), (.052, .20)], .112, F2, mode="intersect", blend=.022)])
    def flap(s):
        keep = side("shape", [(-.066, .045), (-.040, .012), (.004, .012), (.036, .050), (.062, .170), (.045, .192), (-.075, .192), (-.088, .150)], .2, F, mode="intersect", blend=.02)
        half = bx("half", .045 if s > 0 else -.2, .2 if s > 0 else -.045, -.1, .3, -.2, .2, F, mode="intersect", blend=.012)
        return band(f"ear{s}", 0, .192, .130, .104, F, [keep, half])
    rollup = [band(f"roll{s}", .142, .200, .146, .120, F2, [side("shape", [(-.050, .10), (.040, .10), (.040, .30), (-.050, .30)], .2, F2, mode="intersect", blend=.025),
                   bx("half", .07 if s > 0 else -.2, .2 if s > 0 else -.07, -.1, .3, -.2, .2, F2, mode="intersect", blend=.014)]) for s in (1, -1)]
    back = band("nape", .100, .175, .130, .105, F, [bx("back", -.105, .105, -.1, .3, -.2, -.055, F, mode="intersect", blend=.025)])
    ties = [rod("tie", [.114, .032, -.012], [.120, .004, -.006], .0045, K, mirror="x"), ball("bead", [.120, .0065, -.006], .013, K, mirror="x")]
    return "Brown fur hat with ear flaps: round stitched crown, thick turned-up brow piece, side flaps with ties", [
        layer("Leather", "leather", [crown], rough=.75, hollow=True), layer("Fur", "fur", [flap(1), flap(-1), back], rough=.95, hollow=True), layer("Fur_trim", "fur", [front, *rollup], rough=.95, hollow=True),
        layer("Leather_tie", "leather", ties)], {"setting": ["home"], "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .13, 0], "size": .19}}}


@piece("police_hat")
def police_hat():
    # peaked police cap 28 cm wide, 13 cm high: eight-cornered navy top, plain shield badge
    N, N2, K, M = "#42548a", "#35436e", "#43454f", "#dde2e8"
    band = [ring("band", .012, .060, .101, .093, N2, round=.08)]
    crown = grp("crown", [lathe("top", [0, 0, 0], [[.1005, .056], [.116, .068], [.142, .090], [.146, .097], [.132, .106], [.095, .113], [.004, .117]], N),
                          box("oct_a", [0, .08, 0], [.270, .2, .270], N, mode="intersect", blend=.006),
                          box("oct_b", [0, .08, 0], [.270, .2, .270], N, rotate=[0, 45, 0], mode="intersect", blend=.006),
                          grp("head", [hollow_head("h", .100, K)], mode="sub"),
                          grp("seams", [box("s", [0, .13, 0], [.0022, .09, .30], N2, rotate=[0, a, 0]) for a in (22.5, 67.5, 112.5, 157.5)], mode="seam", blend=.0025),
                          bx("welt", -.2, .2, .0885, .0915, -.2, .2, N2, mode="seam", blend=.0025)])
    tip = [grp("tipped", [grp("back", [crown], at=[0, -.06, 0])], at=[0, .064, 0], rotate=[-6, 0, 0])]
    peak = [grp("tilt", [cap_peak("p", K, .100, .086, .196, 0, Rc=.20, t=.008, clear=.0975)], at=[0, .030, .004], rotate=[12, 0, 0])]
    arc = lambda r, y, a0, a1, m: [(r*sn(a), y, r*cs(a), .0052) for a in [a0+(a1-a0)*i/m for i in range(m+1)]]
    cord = [T("strap", arc(.1035, .031, -78, 78, 8), K)]
    buttons = [ball("button", [.103*sn(80), .031, .103*cs(80)], .018, M, mirror="x")]
    pts = [(0, -.030), (.022, -.012), (.024, .022), (0, .030), (-.024, .022), (-.022, -.012)]
    badge = [grp("badge", [poly("shield", pts, -.004, .004, M, soft=.002), ball("boss", [0, .003, .004], [.022, .022, .008], M)], at=[0, .083, .132], rotate=[16, 0, 0]),
             rod("pin", [0, .074, .104], [0, .081, .130], .006, M)]
    return "Police officer's peaked cap: navy eight-cornered top, band with strap and two buttons, glossy black peak, plain silver shield", [
        layer("Wool", "wool", tip+band, rough=.85, hollow=True), layer("Leather_peak", "leather", peak+cord, rough=.22, finish="polished"), layer("Steel", "steel", buttons+badge)], {
        "setting": ["street"], "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .03, 0], "size": round(HEAD*2, 4)}}}


run(__file__)
