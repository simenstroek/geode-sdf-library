"""Grow sheet 37, rows 5-6: chairs, tables, desks, stools and other furniture; repair of the lotus."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_35b import pad, stem, put, head, whorl
OUT.clear()

WOOD, WOOD2, WOOD3 = "#b57f4c", "#a36f40", "#8d5c34"
PINE, PINE2 = "#c8955c", "#b07f48"
BLACK, CHROME, GREY = "#33343a", "#c4c8cc", "#9a9ea3"


def bm(n, a, b, w, t, c, round_=.005, **k):
    """Board from a to b lying in a yz plane (w across x) or an xy plane (t across z)."""
    d = [q-p for p, q in zip(a, b)]; l = math.dist(a, b); mid = [(p+q)/2 for p, q in zip(a, b)]
    if abs(d[0]) < 1e-9:
        return box(n, P(*mid), P(w, l, t), c, rotate=[round(math.degrees(math.atan2(d[2], d[1])), 3), 0, 0], round=round_, **k)
    return box(n, P(*mid), P(w, l, t), c, rotate=[0, 0, round(math.degrees(math.atan2(-d[0], d[1])), 3)], round=round_, **k)


@piece("adirondack_chair")
def adirondack():
    # 82 cm wide, 92 cm deep, 98 cm high
    k = []
    for i in range(-2, 3):
        k.append(box(f"slat{i+2}", P(i*.092, .43, 0), P(.086, .94, .022), WOOD if i % 2 == 0 else "#ba8552", rotate=[0, 0, -i*3.2], round=.006))
    fan = grp("fan", k + [grp("crown", [cyl("arc", [0, .50, 0], .40, .2, WOOD, axis="z"), bx("base", -.45, .45, -.08, .56, -.1, .1, WOOD)], mode="intersect")])
    back = grp("back", [fan, bx("low", -.27, .27, .05, .12, -.032, -.008, WOOD2, round=.004)], at=[0, .20, -.15], rotate=[-22, 0, 0])
    seat = []
    for i in range(4):
        z = .27-.108*i; y = .355-.035*i
        seat.append(box(f"seat{i}", P(0, y, z), P(.56, .022, .10), WOOD if i % 2 else "#ba8552", rotate=[-18, 0, 0], round=.008))
    seat.append(box("lip", [0, .325, .335], [.56, .085, .024], WOOD, rotate=[14, 0, 0], round=.01))
    side = [bm("stringer", (.29, .31, .34), (.29, .035, -.46), .028, .095, WOOD2),
            bx("front_leg", .29, .335, 0, .565, .23, .31, WOOD, round=.006, mirror=None),
            bm("bracket", (.335, .42, .29), (.385, .56, .29), .02, .06, WOOD2),
            bx("arm", .275, .415, .56, .59, -.29, .40, "#ba8552", round=.012),
            bx("rear_post", .29, .318, .08, .565, -.285, -.235, WOOD2, round=.004)]
    side = grp("side", side, mirror="x")
    rear = bx("arm_rail", -.385, .385, .515, .563, -.33, -.292, WOOD2, round=.006)
    front = bx("apron", -.30, .30, .225, .30, .245, .27, WOOD2, round=.004)
    return "Adirondack chair: fanned slat back with a round top, sloping slat seat, broad flat arms", [layer("Wood", "lumber", [back, *seat, side, rear, front])], {"setting": ["garden", "home"]}


@piece("porch_swing")
def porch_swing():
    # frame 2.3 m wide, 1.95 m high; slatted bench 1.45 m on chains
    fr = []
    end = [bm("legf", (1.05, 0, .60), (1.05, 1.92, .03), .09, .08, WOOD, .012), bm("legb", (1.05, 0, -.60), (1.05, 1.92, -.03), .09, .08, WOOD, .012),
           bx("tie", 1.025, 1.075, .46, .55, -.46, .46, WOOD2, round=.008), bx("cap", .99, 1.11, 1.80, 1.93, -.09, .09, WOOD2, round=.012),
           bm("knee", (1.01, 1.55, 0), (.72, 1.86, 0), .08, .06, WOOD2, .008), bx("knee_post", .98, 1.04, 1.45, 1.85, -.04, .04, WOOD2, round=.008)]
    fr.append(grp("end", end, mirror="x"))
    fr.append(bx("beam", -1.15, 1.15, 1.84, 1.93, -.045, .045, WOOD, round=.012))
    s = [bx("front_rail", -.72, .72, .47, .53, .21, .26, WOOD, round=.012), bx("back_rail", -.72, .72, .47, .53, -.23, -.18, WOOD, round=.01)]
    s += [bx(f"seat{i}", -.71, .71, .525, .548, -.19+.102*i, -.10+.102*i, "#ba8552", round=.008) for i in range(4)]
    back = [bx("top", -.72, .72, .42, .49, -.025, .02, WOOD, round=.015), bx("bottom", -.70, .70, .03, .08, -.02, .015, WOOD2, round=.008)]
    back += [bx(f"bar{i}", -.667+.103*i, -.607+.103*i, .06, .44, -.012, .008, "#ba8552", round=.006) for i in range(13)]
    back += [bx("stile", .68, .73, 0, .46, -.03, .02, WOOD, round=.01, mirror="x")]
    s.append(grp("back", back, at=[0, .525, -.205], rotate=[-12, 0, 0]))
    s.append(grp("arm", [bx("rest", .69, .80, .73, .762, -.22, .28, "#ba8552", round=.012), bx("post", .70, .745, .50, .735, .19, .235, WOOD2, round=.008),
                        bx("under", .70, .73, .49, .54, -.20, .24, WOOD2, round=.008)], mirror="x"))
    ch = []
    def chain(n, a, b):
        m = max(2, int(math.dist(a, b)/.055)); st = [(q-p)/m for p, q in zip(a, b)]
        return [rod(n, a, b, .009, GREY, round_=1), ball(n+"_links", P(*((p+q)/2 for p, q in zip(a, b))), .032, GREY, repeat={"linear": [1, m+1, 1], "steps": P(0, st[1], 0)}) if abs(st[2]) < 1e-9 else
                grp(n+"_links", [ball(f"{n}k{i}", P(*(p+st[j]*i for j, p in enumerate(a))), .028, GREY) for i in range(1, m)])]
    for sx, tag in ((.75, "r"), (-.75, "l")):
        ch += chain(tag+"up", (sx, 1.86, 0), (sx, 1.20, 0))
        ch += chain(tag+"f", (sx, 1.20, 0), (sx, .755, .215))
        ch += chain(tag+"b", (sx, 1.20, 0), (sx, .755, -.19))
        ch.append(bx(tag+"hold", sx-.03, sx+.03, .72, .765, -.21, -.17, GREY, round=.008))
    return "Porch swing: slatted bench with arms hanging by chains from a wooden A-frame", [layer("Wood", "lumber", fr), layer("Wood_seat", "lumber", s), layer("Steel", "steel", ch)], \
        {"setting": ["garden"], "parts": {"swing": part(["Wood_seat", "Steel"], "hinge", [0, 1.86, 0], [1, 0, 0])}}


@piece("patio_table_with_umbrella")
def patio():
    # table 1.1 m across, 72 cm; eight-sided umbrella 2.4 m across, top at 2.45 m
    FR, TOP, CL = "#6d5240", "#96704f", "#ece0c4"
    top = [cyl("top", [0, .72, 0], .58, .045, TOP, round=.3), cyl("hole", [0, .72, 0], .035, .1, TOP, mode="sub"),
           grp("lines", [bx("g", -.64, .64, .7415, .76, -.0035, .0035, TOP, repeat=lin(1, 1, 5, 0, 0, .18))], mode="seam", blend=.003)]
    fr = [torus("apron", [0, .69, 0], .50, .018, FR)]
    for i in range(4):
        q = 45+90*i
        fr.append(grp(f"leg{i}", [spl("l", [[.30, .70, 0, .022], [.27, .46, 0, .022], [.33, .22, 0, .022], [.47, .02, 0, .024]], FR),
                                   rod("arm", [.29, .70, 0], [.50, .695, 0], .016, FR), rod("spoke", [0, .33, 0], [.28, .33, 0], .014, FR)], rotate=[0, q, 0]))
    fr += [torus("shelf", [0, .33, 0], .17, .018, FR), cyl("base", [0, .035, 0], .19, .07, "#77736c", round=.5), cyl("socket", [0, .09, 0], .045, .09, FR, round=.2),
           rod("stay", [0, .07, 0], [0, .34, 0], .03, FR)]
    Ya, a, ap = 2.34, 15.5, 1.07
    T = math.tan(math.radians(a))
    def pyramid(n, drop, c, **k):
        kids = [cyl("stock", [0, Ya-.2-drop, 0], 1.19, .5, c)]
        for i in range(8):
            n_ = (sn(a), cs(a), 0); B = 4
            kids.append(grp(f"f{i}", [box("h", P(-n_[0]*B/2, Ya-drop-n_[1]*B/2, 0), [B, B, B], c, rotate=[0, 0, -a])], rotate=[0, 45*i, 0], mode="intersect"))
        return grp(n, kids, **k)
    canopy = [grp("canopy", [pyramid("out", 0, CL), pyramid("in", .032, "#d9cbaa", mode="sub"),
                             cyl("rim", [0, Ya-ap*T-.425, 0], 1.6, .8, CL, mode="sub")])]
    canopy += [lathe("vent", [0, 2.29, 0], [[.20, 0], [.12, .045], [.02, .075]], "#e2d4b4")]
    pole = [rod("pole", [0, .08, 0], [0, 2.38, 0], .024, FR), lathe("finial", [0, 2.36, 0], [[.022, 0], [.042, .04], [.02, .075], [.028, .095], [.004, .115]], FR),
            cyl("runner", [0, 1.78, 0], .045, .09, FR, round=.2), cyl("crank", [0, 1.10, 0], .038, .12, FR, round=.3)]
    rc = ap/cs(22.5)
    for i in range(8):
        q = 45*i+22.5; e = (rc*cs(q), Ya-ap*T-.02, rc*sn(q))
        pole.append(rod(f"rib{i}", [0, Ya-.035, 0], P(*e), .013, FR, round_=1))
        pole.append(rod(f"strut{i}", [0, 1.80, 0], P(e[0]*.5, (Ya-.035+e[1])/2, e[2]*.5), .012, FR, round_=1))
    return "Patio table with an open umbrella: round top, four curved legs, eight-sided cream canopy on ribs", [
        layer("Wood", "lumber", top), layer("Iron", "iron", fr, finish="painted"), layer("Iron_umbrella", "iron", pole, finish="painted"), layer("Canvas", "canvas", canopy)], \
        {"setting": ["garden"], "parts": {"umbrella": part(["Iron_umbrella", "Canvas"], "loose")}}


@piece("massage_table")
def massage():
    # 1.85 m long plus face cradle, 70 cm wide, 72 cm high
    PAD, W, M = "#f0e0bc", "#c99a64", "#8f9296"
    top = [grp("half", [bx("pad", .004, .92, .61, .735, -.35, .35, PAD, round=.45),
                       grp("piping", [bx("g", -.1, 1.0, .655, .662, -.4, .4, PAD)], mode="seam", blend=.006)], mirror="x")]
    cradle = [grp("horseshoe", [torus("ring", [-1.075, .665, 0], .095, .045, PAD),
                               bx("gap", -1.30, -1.14, .55, .78, -.045, .045, PAD, mode="sub", blend=.03)])]
    deck = [bx("deck", -.89, .89, .575, .625, -.325, .325, W, round=.01)]
    legs = []
    for sgn, tag in ((1, "r"), (-1, "l")):
        x = sgn*.74
        end = [bx("leg", -.035, .035, 0, .60, .245, .315, W, round=.008, mirror="z"), bx("board", -.02, .02, .42, .60, -.28, .28, W),
               cyl("arch", [0, .385, 0], .22, .1, W, axis="x", mode="sub"),
               cyl("pin", [0, .12, .305], .022, .07, BLACK, axis="x", mirror="z")]
        legs.append(grp("end"+tag, end, at=[x, 0, 0]))
        legs.append(grp("brace"+tag, [rod("b", [x, .30, .28], [sgn*.36, .59, .28], .02, W, mirror="z")]))
    wires = [rod("w1", [.73, .28, .283], [-.05, .59, .283], .012, M, mirror="xz")]
    knobs = [cyl("knob", [.5, .60, .327], .022, .02, BLACK, axis="z", mirror="xz")]
    arms = [rod("support", [-.86, .60, .07], [-1.10, .635, .11], .014, M, round_=1, mirror="z")]
    return "Massage table: two cream padded halves, horseshoe face cradle, folding wooden end legs with wire braces", [
        layer("Leather", "leather", top+cradle), layer("Wood", "lumber", deck), layer("Wood_legs", "lumber", legs), layer("Steel", "steel", wires+arms+knobs)], {"setting": ["home"]}


@piece("barber_chair")
def barber():
    # 70 cm wide, 1.30 m high: chrome pedestal, leather seat, reclined ribbed back, headrest, footrest
    L, L2 = "#7a3b2a", "#8a4632"
    metal = [lathe("base", [0, 0, -.02], [[.31, 0], [.31, .025], [.25, .055], [.12, .085], [.085, .11]], CHROME),
             cyl("column", [0, .23, -.02], .075, .28, CHROME, round=.05), cyl("sleeve", [0, .15, -.02], .095, .08, CHROME, round=.3),
             bx("yoke", -.19, .19, .35, .43, -.22, .18, CHROME, round=.02), bent("pedal", [(.05, .16, -.02), (.30, .14, -.02), (.30, .14, .08)], .014, CHROME)]
    side = [bent("frame", [(.27, .43, .16), (.315, .46, .20), (.315, .76, .16), (.315, .755, -.20), (.27, .70, -.27)], .026, CHROME, f=.09),
            bent("lower", [(.315, .46, .20), (.315, .43, -.18), (.25, .52, -.24)], .03, CHROME, f=.08),
            bx("cap", .275, .355, .775, .815, .14, .20, CHROME, round=.015),
            bent("footarm", [(.22, .40, .20), (.22, .20, .42), (.22, .12, .52)], .022, CHROME),
            rod("toe", [.17, .012, .57], [.17, .11, .55], .012, CHROME)]
    metal.append(grp("side", side, mirror="x"))
    metal.append(grp("step", [bx("plate", -.24, .24, .095, .125, .43, .63, CHROME, round=.012),
                              bx("slot", -.19, .19, .10, .2, .455, .47, CHROME, mode="sub", repeat=lin(1, 1, 4, 0, 0, .042))]))
    metal += [rod("head_post", [.08, 1.13, -.30], [.08, 1.24, -.33], .013, CHROME, mirror="x")]
    seat = [bx("seat", -.27, .27, .42, .56, -.24, .27, L, round=.4),
            grp("ribs", [bx("g", -.004, .004, .545, .6, -.2, .3, L, repeat=lin(7, 1, 1, .065, 0, 0))], mode="seam", blend=.008)]
    back = grp("back", [bx("panel", -.26, .26, 0, .64, -.06, .06, L, round=.45),
                        grp("ribs", [bx("g", -.004, .004, .07, .575, .045, .09, L, repeat=lin(7, 1, 1, .065, 0, 0))], mode="seam", blend=.01)],
               at=[0, .53, -.19], rotate=[-13, 0, 0])
    headr = [cyl("roll", [0, 1.265, -.335], .062, .28, L2, axis="x", round=.6)]
    arms = [bx("pad", .265, .37, .805, .85, -.23, .17, L2, round=.02, mirror="x"), bx("pad_post", .30, .335, .76, .81, -.14, -.08, L, mirror="x")]
    calf = [grp("calf", [box("p", [0, 0, 0], [.38, .28, .07], L, round=.025), box("edge", [0, -.155, 0], [.40, .035, .085], CHROME, round=.01)], at=[0, .29, .345], rotate=[-32, 0, 0])]
    return "Barber chair: chrome hydraulic pedestal, ribbed leather seat and back, headrest roll, padded arms and footrest", [
        layer("Leather", "leather", [*seat, back, *headr, *arms, calf[0]["children"][0] and grp("calfp", [calf[0]["children"][0]], at=[0, .29, .345], rotate=[-32, 0, 0])], rough=.45),
        layer("Stainless", "stainless_steel", metal + [grp("calfe", [calf[0]["children"][1]], at=[0, .29, .345], rotate=[-32, 0, 0])])], {"setting": ["shop"]}


@piece("school_desk")
def school_desk():
    # desk 74 cm high with an open book box, joined to its chair by floor rails; the pupil faces +x
    W, M, T = "#c99a62", "#b9bdc1", "#8d9498"
    top = [bx("top", .06, .55, .715, .745, -.32, .32, W, round=.012)]
    tray = [grp("tray", [bx("out", .08, .53, .575, .72, -.30, .30, T, round=.012), bx("in", .0, .505, .595, .70, -.275, .275, "#6f767a", mode="sub")])]
    tube = [grp("dlegs", [rod("back", [.50, 0, .29], [.485, .59, .28], .019, M), rod("fr", [.12, 0, .29], [.13, .59, .28], .019, M),
                         cyl("glide", [.50, .012, .29], .027, .024, BLACK), cyl("glide2", [.12, .012, .29], .027, .024, BLACK)], mirror="z"),
            grp("runner", [rod("r", [-.45, .05, .29], [.50, .05, .29], .017, M)], mirror="z"),
            grp("chair_legs", [bent("fl", [(-.14, 0, .25), (-.17, .42, .19), (-.30, .42, .19)], .017, M),
                              bent("bl", [(-.50, 0, .25), (-.44, .42, .19), (-.485, .75, .17)], .017, M),
                              rod("under", [-.45, .42, .19], [-.18, .42, .19], .015, M),
                              cyl("g", [-.50, .012, .25], .025, .024, BLACK), cyl("g2", [-.14, .012, .25], .025, .024, BLACK),
                              rod("join", [-.14, .03, .25], [-.14, .05, .29], .016, M), rod("join2", [-.45, .05, .28], [-.49, .03, .25], .016, M)], mirror="z")]
    rack = [rod("w", [-.47, .17, -.215], [-.47, .17, .215], .008, M), rod("w2", [-.16, .17, -.215], [-.16, .17, .215], .008, M),
            rod("wz", [-.47, .17, -.14], [-.16, .17, -.14], .008, M, repeat=None), rod("wz1", [-.47, .17, -.045], [-.16, .17, -.045], .008, M),
            rod("wz2", [-.47, .17, .045], [-.16, .17, .045], .008, M), rod("wz3", [-.47, .17, .14], [-.16, .17, .14], .008, M),
            rod("hold", [-.47, .17, .215], [-.465, .17, .235], .01, M, mirror="z"), rod("hold2", [-.16, .17, .215], [-.155, .17, .23], .01, M, mirror="z")]
    chair = [bx("seat", -.50, -.14, .43, .458, -.21, .21, W, round=.012),
             grp("backboard", [bx("b", -.014, .012, -.085, .085, -.21, .21, W, round=.011)], at=[-.462, .73, 0], rotate=[0, 0, 8])]
    return "School desk: wooden lid-top over an open book box on tube legs, joined by floor rails to its chair with a wire book rack", [
        layer("Wood", "plywood", top+chair), layer("Steel_box", "steel", tray, finish="painted"), layer("Steel", "steel", tube+rack)], {"setting": ["school"]}


@piece("standing_desk")
def standing_desk():
    # 1.40 x .70 m top at 1.05 m on two lifting legs
    W, M, M2 = "#c4945c", "#a6aaae", "#8b8f94"
    top = [bx("top", -.70, .70, 1.04, 1.075, -.35, .35, W, round=.01),
           cyl("grommet", [.50, 1.08, -.24], .038, .03, "#5a3f28", mode="sub")]
    up = [grp("leg", [bx("inner", .49, .55, .55, 1.015, -.075, -.015, M, round=.008), bx("plate", .47, .57, .995, 1.043, -.28, .22, M, round=.008)], mirror="x"),
          bx("frame", -.52, .52, .985, 1.043, -.075, -.015, M2, round=.008),
          bx("control", .36, .56, .995, 1.043, .27, .345, BLACK, round=.01), bx("button", .40, .43, 1.008, 1.028, .343, .352, GREY, repeat=lin(3, 1, 1, .045, 0, 0))]
    low = grp("lower", [bx("outer", .475, .565, .04, .66, -.09, 0, M, round=.01),
                        bx("socket", .485, .555, .60, .70, -.08, -.01, M, mode="sub"),
                        bx("collar", .47, .57, .645, .665, -.095, .005, M2, round=.004),
                        bx("foot", .47, .57, .012, .055, -.34, .34, M2, round=.015),
                        bx("pad", .48, .56, 0, .016, .27, .32, BLACK), bx("pad2", .48, .56, 0, .016, -.32, -.27, BLACK)], mirror="x")
    return "Standing desk: wide wooden top with a cable hole on two grey telescopic legs with flat feet and a control box", [
        layer("Wood", "plywood", top), layer("Steel_lift", "steel", up, finish="painted"), layer("Steel", "steel", [low], finish="painted")], \
        {"setting": ["home"], "parts": {"top": part(["Wood", "Steel_lift"], "slide", [0, .66, 0], [0, 1, 0])}}


@piece("drafting_table")
def drafting():
    # 1.15 m wide board tilted 28 degrees, about 1.2 m at its back edge, on a wooden trestle
    W, W2, B = "#d2a46c", "#a9743f", "#bd8a52"
    fr = [grp("side", [bx("foot", .43, .51, 0, .075, -.38, .38, W2, round=.018), bx("post", .445, .495, .06, .90, -.055, .025, B, round=.008),
                       bm("kf", (.47, .06, .25), (.47, .30, .01), .04, .05, W2), bm("kb", (.47, .06, -.27), (.47, .30, -.04), .04, .05, W2),
                       bx("bearer", .445, .495, .86, .93, -.13, .09, W2, round=.01)], mirror="x"),
          bx("stretcher", -.47, .47, .25, .31, -.04, .01, B, round=.008), bx("rail", -.47, .47, .68, .75, -.045, .0, B, round=.008)]
    board = grp("board", [bx("plank", -.575, .575, 0, .035, -.41, .41, W, round=.008),
                          bx("ledge", -.53, .53, .03, .062, .375, .41, "#6e4a2c", round=.008)], at=[0, .965, -.015], rotate=[28, 0, 0])
    tool = grp("tool", [bx("rule", -.55, .50, .032, .049, .06, .11, CHROME, round=.004), bx("guide", -.45, -.405, .032, .055, -.41, .395, CHROME, round=.006),
                        cyl("knob", [-.427, .065, .085], .03, .035, BLACK, round=.3)], at=[0, .965, -.015], rotate=[28, 0, 0])
    hard = [cyl("tilt", [.515, .895, -.02], .045, .05, BLACK, axis="x", round=.3, mirror="x"), rod("axle", [-.52, .895, -.02], [.52, .895, -.02], .018, GREY),
            cyl("pin", [-.515, .55, -.015], .03, .05, BLACK, axis="x", round=.3)]
    return "Drafting table: tilted wooden board with a ledge and sliding parallel rule on a trestle frame", [
        layer("Wood", "lumber", fr), layer("Wood_board", "lumber", [board]), layer("Steel_rule", "steel", [tool]), layer("Iron", "iron", hard, finish="painted")], \
        {"setting": ["home"], "parts": {"board": part(["Wood_board", "Steel_rule"], "hinge", [0, .895, -.02], [1, 0, 0])}}


@piece("workbench")
def workbench():
    # 1.65 m long, 65 cm deep, 88 cm high: thick top with tool well and dog holes, face vise, empty tray below
    W, W2, W3, I = "#c6965c", "#b08049", "#976b3c", "#4a4d52"
    top = [bx("top", -.80, .80, .78, .875, -.33, .30, W, round=.01),
           bx("well", -.72, .72, .845, .9, -.27, -.14, W3, mode="sub"),
           cyl("dog", [-.55, .87, .21], .017, .06, W3, mode="sub", repeat=lin(8, 1, 1, .17, 0, 0)),
           bx("seam", -.82, .82, .871, .9, .04, .048, W3, mode="sub")]
    fr = [grp("end", [bx("legf", .56, .66, .05, .80, .14, .24, W2, round=.008), bx("legb", .56, .66, .05, .80, -.27, -.17, W2, round=.008),
                      bx("foot", .555, .665, 0, .09, -.32, .29, W3, round=.014), bx("bearer", .565, .655, .71, .79, -.27, .24, W2),
                      bx("tie", .58, .64, .20, .28, -.22, .19, W2)], mirror="x"),
          bx("shelf", -.58, .58, .20, .23, -.24, .21, W), bx("lipf", -.58, .58, .22, .31, .18, .215, W2, round=.006), bx("lipb", -.58, .58, .22, .31, -.245, -.21, W2, round=.006)]
    vise = [bx("jaw", -.54, -.24, .70, .875, .325, .395, W2, round=.012)]
    iron = [cyl("screw", [-.39, .775, .35], .026, .16, I, axis="z"), cyl("boss", [-.39, .775, .405], .048, .035, I, axis="z", round=.3),
            rod("handle", [-.39, .87, .43], [-.39, .63, .43], .014, "#6a6e74", round_=1), ball("k1", [-.39, .87, .43], .042, I), ball("k2", [-.39, .63, .43], .042, I),
            rod("neck", [-.39, .775, .40], [-.39, .775, .43], .02, I),
            cyl("guide", [-.49, .745, .32], .015, .08, I, axis="z"), cyl("guide2", [-.29, .745, .32], .015, .08, I, axis="z"),
            cyl("endscrew", [.83, .825, .12], .022, .08, I, axis="x"), rod("endhandle", [.865, .75, .12], [.865, .90, .12], .013, "#6a6e74", round_=1)]
    return "Workbench: thick plank top with tool well and dog holes, wooden face vise with iron screw, end screw and a low empty tray", [
        layer("Wood", "lumber", top+fr), layer("Wood_jaw", "lumber", vise), layer("Iron", "iron", iron)], \
        {"setting": ["workshop"], "parts": {"vise": part(["Wood_jaw"], "slide", [-.39, .775, .36], [0, 0, 1])}}


@piece("piano_bench")
def piano_bench():
    # 76 x 38 cm, 52 cm high: buttoned cushion on a wooden frame with four tapered square legs and height knobs
    W, C = "#b59670", "#d8cdb6"
    wood = [grp("leg", [box("l", [.33, .19, .14], [.05, .38, .05], W, cone=-.28, round=.006)], mirror="xz"),
            grp("apron", [bx("o", -.36, .36, .35, .43, -.17, .17, W, round=.008), bx("i", -.335, .335, .3, .5, -.145, .145, W, mode="sub")]),
            bx("deck", -.35, .35, .41, .435, -.16, .16, W)]
    knob = [cyl("knob", [.375, .39, 0], .038, .035, W, axis="x", round=.35, mirror="x"), cyl("hubk", [.398, .39, 0], .018, .02, "#8d704d", axis="x", mirror="x")]
    cush = [bx("cushion", -.38, .38, .43, .52, -.19, .19, C, round=.45)]
    cush += [ball(f"dent{i}", P(x, .545, z), [.055, .075, .055], C, mode="sub", blend=.025) for i, (x, z) in enumerate([(x, z) for z in (-.06, .065) for x in (-.21, -.07, .07, .21)])]
    cush += [ball(f"btn{i}", P(x, .512, z), [.03, .02, .03], "#b3a286") for i, (x, z) in enumerate([(x, z) for z in (-.06, .065) for x in (-.21, -.07, .07, .21)])]
    return "Piano bench: long buttoned cushion on a wooden frame with four tapered legs and a height knob on each side", [
        layer("Wood", "oak", wood+knob), layer("Linen", "linen", cush)], {"setting": ["home"]}


@piece("headboard")
def headboard():
    # 1.62 m wide, 1.30 m high: buttoned upholstered panel with a humped top on two wooden legs
    C, W = "#d9ceba", "#bfa67f"
    k = [bx("slab", -.80, .80, .56, 1.15, -.055, .045, C, round=.3),
         S("cylinder", "hump", [0, 1.13, -.005], [1.16, .10, .32], C, axis="z", round=.15, blend=.06)]
    pts = [(x*.19, .68+.135*j) for j in range(4) for x in ([-3, -1, 1, 3] if j % 2 else [-2, 0, 2])]
    pts = [(x, y) for x, y in pts]
    for i, (x, y) in enumerate(pts):
        k.append(ball(f"dent{i}", P(x, y, .072), [.10, .10, .085], C, mode="sub", blend=.04))
    for i, (x, y) in enumerate(pts):
        for j, (dx, dy) in enumerate(((.19, .135), (-.19, .135))):
            if y+dy < 1.12 and abs(x+dx) < .6:
                k.append(rod(f"fold{i}_{j}", [x, y, .05], P(x+dx, y+dy, .05), .007, C, round_=1, mode="sub", blend=.02))
    k += [grp("welt", [bx("g", -.9, .9, .2, 1.5, -.02, -.012, C)], mode="seam", blend=.008)]
    btn = [ball(f"btn{i}", P(x, y, .03), [.04, .04, .025], "#c3b69c") for i, (x, y) in enumerate(pts)]
    legs = [bx("leg", .69, .76, 0, .68, -.045, .02, W, round=.008, mirror="x"),
            cyl("bolt", [.725, .20, .022], .014, .012, GREY, axis="z", repeat=lin(1, 3, 1, 0, .11, 0), mirror="x")]
    return "Headboard: wide buttoned upholstered panel with a humped top on two bolted wooden legs", [
        layer("Linen", "linen", k+btn), layer("Wood", "lumber", legs)], {"setting": ["home"]}


@piece("piano_stool")
def piano_stool():
    # round seat 36 cm across at 52 cm, on a threaded screw above a hub with four splayed turned legs
    W, W2, W3 = "#8f5c34", "#7c4d2b", "#6b4126"
    seat = [lathe("seat", [0, .47, 0], [[.10, 0], [.175, .012], [.18, .035], [.172, .052], [.11, .056], [.004, .058]], W),
            torus("bead", [0, .494, 0], .176, .007, W3), cyl("under", [0, .45, 0], .11, .045, W2, round=.15)]
    screw = [cyl("core", [0, .40, 0], .022, .09, "#4a4d52"), *[torus(f"thread{i}", [0, .375+.018*i, 0], .023, .007, "#4a4d52") for i in range(4)]]
    base = [lathe("hub", [0, .33, 0], [[.06, 0], [.105, .008], [.105, .035], [.08, .048]], W2),
            lathe("spindle", [0, .10, 0], [[.012, 0], [.026, .018], [.018, .045], [.028, .065], [.028, .085], [.02, .10], [.034, .14], [.026, .17], [.042, .21], [.045, .235]], W)]
    for i in range(4):
        base.append(grp(f"leg{i}", [spl("l", [[.07, .345, 0, .027], [.092, .24, 0, .02], [.12, .12, 0, .023], [.185, .018, 0, .019]], W),
                                     ball("swell", [.082, .29, 0], [.062, .075, .062], W, blend=.012),
                                     rod("stretch", [0, .15, 0], [.115, .15, 0], .012, W2)], rotate=[0, 45+90*i, 0]))
    return "Piano stool: round wooden seat on an iron screw over a turned hub with four splayed legs", [
        layer("Wood_seat", "oak", seat, rough=.45), layer("Iron", "iron", screw), layer("Wood", "oak", base, rough=.45)], \
        {"setting": ["home"], "parts": {"seat": part(["Wood_seat"], "spin", [0, .47, 0], [0, 1, 0])}}


@piece("toilet_seat")
def toilet_seat():
    # 37 x 45 cm seat ring lying flat, its lid standing open on two hinges
    W, W2 = "#f2f2ee", "#e4e4df"
    def oval(n, at, w, d, h, c, **k): return S("cylinder", n, at, [w, h, d], c, **k)
    ring_ = [grp("ring", [oval("o", [0, .026, 0], .37, .44, .036, W, round=.7), oval("i", [0, .026, .018], .225, .295, .2, W, mode="sub")]),
             *[ball(f"bump{i}", P(x, .008, z), [.035, .02, .05], W2) for i, (x, z) in enumerate(((.145, .06), (-.145, .06), (.10, -.14), (-.10, -.14)))]]
    ring_.append(bx("tongue", -.11, .11, .010, .042, -.235, -.17, W, round=.012))
    lid = grp("lid", [oval("plate", [0, 0, .232], .365, .435, .026, W, round=.8), oval("panel", [0, .016, .235], .27, .34, .012, W, mode="sub"),
                      oval("dome", [0, -.016, .232], .29, .36, .016, W2, round=.8),
                      bx("root", -.10, .10, -.012, .012, 0, .06, W, round=.008)], at=[0, .055, -.222], rotate=[-99, 0, 0])
    hinge = [cyl("knuckle", [.075, .052, -.222], .017, .05, CHROME, axis="x", round=.25, mirror="x"),
             cyl("stud", [.075, .030, -.218], .019, .055, W2, mirror="x")]
    return "Toilet seat: white oval ring with its lid standing open on two hinges", [
        layer("Plastic", "plastic", ring_, rough=.3), layer("Plastic_lid", "plastic", [lid], rough=.3), layer("Stainless", "stainless_steel", hinge)], \
        {"mount": "surface", "setting": ["home"], "parts": {"lid": part(["Plastic_lid"], "hinge", [0, .055, -.222], [1, 0, 0])}}


@piece("ballot_box")
def ballot_box():
    # 36 x 36 cm, 43 cm high: plank box, lid with a slot, brass hasp
    W, W2, IN, BR = "#a86b3a", "#94592f", "#6d4224", "#c9a35a"
    body = [bx("body", -.175, .175, 0, .33, -.175, .175, W, round=.008), bx("in", -.155, .155, .02, .4, -.155, .155, IN, mode="sub"),
            grp("planks", [bx("g", -.2, .2, .164, .167, -.2, .2, W2, repeat=lin(1, 3, 1, 0, .082, 0))], mode="seam", blend=.003)]
    lid = [grp("lid", [bx("top", -.188, .188, .332, .42, -.188, .188, W, round=.008), bx("under", -.168, .168, .3, .395, -.168, .168, IN, mode="sub"),
                       bx("slot", -.095, .095, .37, .45, -.016, .016, "#2e1c10", mode="sub", round=.004),
                       grp("line", [bx("g", -.22, .22, .3, .45, .06, .062, W2, mirror="z")], mode="seam", blend=.002)])]
    brass = [bx("hasp", -.02, .02, .295, .375, .186, .196, BR, round=.003), bx("staple", -.026, .026, .245, .30, .173, .185, BR, round=.003),
             torus("loop", [0, .272, .192], .016, .006, BR, axis="x")]
    return "Ballot box: plank wooden box with a slotted lid and a brass hasp", [
        layer("Wood", "lumber", body), layer("Wood_lid", "lumber", lid), layer("Brass", "brass", brass)], \
        {"mount": "surface", "setting": ["office"], "parts": {"lid": part(["Wood_lid"], "hinge", [0, .332, -.188], [1, 0, 0])}}


@piece("wooden_chest_of_toys")
def toy_chest():
    # pine chest 90 x 45 cm, 50 cm high, lid open; toys heaped on top
    W, W2, IN = PINE, PINE2, "#a5743f"
    body = [grp("box", [bx("o", -.43, .43, .04, .46, -.21, .21, W), bx("i", -.40, .40, .09, .6, -.18, .18, IN, mode="sub"),
                        grp("planks", [bx("g", -.5, .5, .178, .182, -.3, .3, W2, repeat=lin(1, 2, 1, 0, .13, 0))], mode="seam", blend=.005),
                        bx("grip", -.5, .5, .355, .395, -.065, .065, IN, mode="sub", round=.02),
                        cyl("dip", [0, .53, .2], .13, .1, W, axis="z", mode="sub")]),
            bx("post", .40, .455, 0, .475, .18, .235, W2, round=.008, mirror="xz"),
            bx("foot_rail", -.41, .41, .045, .095, .20, .222, W2, round=.004, mirror="z"),
            bx("shelf", -.41, .41, .27, .30, -.19, .19, IN)]
    lid = [grp("lid", [bx("plate", -.455, .455, -.015, .022, 0, .46, W, round=.008), bx("frame", -.40, .40, -.03, -.01, .05, .41, IN, mode="sub"),
                       bx("batten", -.455, -.405, -.03, -.01, .01, .45, W2, mirror="x")], at=[0, .485, -.23], rotate=[-108, 0, 0])]
    hard = [cyl("hinge", [.27, .478, -.232], .012, .08, "#6b6e72", axis="x", mirror="x"),
            grp("latch", [bx("p", -.025, .025, -.035, -.02, .39, .46, "#6b6e72", round=.004)], at=[0, .485, -.23], rotate=[-108, 0, 0])]
    R_, B, Y, G, O = "#d8483c", "#3f7fc4", "#f2c037", "#5fa852", "#ee8a2e"
    toys = [ball("redball", [-.20, .39, .03], .20, R_), ball("blue", [-.04, .37, .09], .14, B),
            bx("block", -.37, -.27, .27, .43, .0, .11, Y, round=.015), grp("block2", [bx("b", -.05, .05, -.05, .05, -.05, .05, G, round=.012)], at=[-.32, .48, .03], rotate=[10, 30, 14]),
            grp("stack", [torus(f"r{i}", [0, .035*i, 0], .058-.009*i, .022, c) for i, c in enumerate((B, G, Y, R_))] + [cyl("stick", [0, .03, 0], .016, .2, O), ball("cap", [0, .145, 0], .045, O)], at=[.04, .45, -.07]),
            rod("stickfoot", [.04, .26, -.07], [.04, .43, -.07], .03, O),
            grp("duck", [ball("body", [0, 0, 0], [.14, .10, .11], Y), ball("headd", [.035, .075, 0], .075, Y, blend=.012), ball("beak", [.078, .068, 0], [.045, .022, .04], O),
                         ball("eye", [.062, .09, .027], .014, BLACK)], at=[-.10, .47, -.01], rotate=[0, -40, 0]),
            ball("gball", [.11, .36, .09], .13, G), ball("oball", [.33, .35, -.06], .12, O), ball("yball", [-.33, .35, -.07], .12, Y), ball("pball", [.13, .35, -.09], .12, "#8a63b8"),
            rod("duckfoot", [-.10, .26, -.01], [-.10, .43, -.01], .035, Y)]
    BR, BL = "#b9814c", "#e3bd8b"
    bear = [ball("belly", [0, 0, 0], [.17, .19, .13], BR), ball("headb", [0, .15, .01], [.15, .135, .12], BR, blend=.012),
            ball("ear", [.058, .21, .005], [.065, .065, .035], BR, blend=.008, mirror="x"), ball("earin", [.058, .212, .022], [.032, .032, .016], BL, mirror="x"),
            ball("muzzle", [0, .128, .065], [.07, .052, .045], BL), ball("nose", [0, .142, .089], [.028, .019, .016], "#4a2e1c"),
            ball("eye", [.03, .17, .064], .018, "#2a1a10", mirror="x"), ball("arm", [.082, .02, .045], [.062, .11, .07], BR, blend=.01, mirror="x")]
    teddy = [grp("bear", bear, at=[.23, .39, .03], rotate=[0, -8, -6])]
    return "Wooden toy chest: open plank lid, hand holds in the ends, filled with a ball, blocks, a ring stacker, a duck and a teddy bear", [
        layer("Wood", "pine", body), layer("Wood_lid", "pine", lid), layer("Iron", "iron", hard), layer("Plastic", "plastic", toys), layer("Fur", "fur", teddy)], \
        {"setting": ["home"], "parts": {"lid": part(["Wood_lid"], "hinge", [0, .478, -.232], [1, 0, 0])}, "aka": ["hope chest"]}


@piece("childs_chair")
def childs_chair():
    # 32 cm wide, 56 cm high, seat at 29 cm: plain square legs, a broad arched top rail, one lower rail
    W, W2 = "#cf9d66", "#b9854f"
    k = [bx("seat", -.165, .165, .27, .30, -.15, .17, W, round=.01),
         bx("fleg", .11, .148, 0, .275, .115, .153, W2, round=.008, mirror="x"),
         bx("bleg", .11, .148, 0, .29, -.14, -.102, W2, round=.008, mirror="x"),
         bm("post", (.129, .28, -.121), (.129, .555, -.16), .038, .036, W2, .012, mirror="x"),
         ball("knob", [.129, .553, -.16], [.04, .03, .038], W2, mirror="x"),
         grp("toprail", [S("cylinder", "arch", [0, -.01, 0], [.34, .022, .17], W, axis="z"), bx("keep", -.12, .12, -.035, .09, -.02, .02, W, mode="intersect")], at=[0, .47, -.149], rotate=[-8, 0, 0]),
         box("midrail", [0, .39, -.137], [.23, .035, .018], W, rotate=[-8, 0, 0], round=.006),
         bx("apf", -.12, .12, .235, .275, .123, .145, W2), bx("apb", -.12, .12, .235, .275, -.132, -.11, W2),
         bx("aps", .118, .14, .235, .275, -.11, .125, W2, mirror="x"),
         bx("strs", .118, .14, .08, .105, -.11, .125, W2, mirror="x"), bx("strm", -.13, .13, .082, .103, -.005, .02, W2)]
    return "Child's chair: small plain wooden chair with an arched top rail and low stretchers", [layer("Wood", "lumber", k)], {"setting": ["home", "school"]}


@piece("lotus")
def lotus():
    # 55 cm high: open flower of three rings of spoon petals round a seed head, a closed bud, a raised wavy leaf, a floating leaf, root
    PINK, PALE = "#fbb4cd", "#fed9e6"
    def spoon(L, W, D, c, t=.012):
        a, b = L/2, W/2; R = (a*a+b*b)/(2*b); Rs = (a*a+D*D)/(2*D)   # a piece of a ball shell, cut to a pointed outline
        k = [ball("out", P(a, Rs-D, 0), 2*Rs, c), ball("in", P(a, Rs-D, 0), 2*(Rs-t), c, mode="sub"),
             bx("low", -L, 2*L, -2*D, D*.4, -W, W, c, mode="intersect"),
             grp("point", [cyl("a", P(a, 0, R-b), R, 6*D, c), cyl("b", P(a, 0, b-R), R, 6*D, c, mode="intersect"), bx("end", -L, L*.955, -4*D, 4*D, -W, W, c, mode="intersect")], mode="intersect"),
             ball("tip", P(L*.945, Rs-D-math.sqrt((Rs-t/2)**2-(L*.445)**2), 0), [.016, t, .011], c, blend=.012)]
        return [grp("spoon", k)]
    cx, cy, cz = .08, .42, 0.0
    k = [lathe("receptacle", [0, -.012, 0], [[.012, 0], [.020, .012], [.037, .058], [.035, .066]], "#e9c63a")]
    k += [ball(f"seed{i}", P(.02*cs(q)*(i > 0), .054, .02*sn(q)*(i > 0)), [.012, .008, .012], "#a88c18") for i, q in enumerate([0]+[51.4*j for j in range(7)])]
    for i in range(16):
        q = 22.5*i; k += [rod(f"fil{i}", P(.02*cs(q), .008, .02*sn(q)), P(.05*cs(q), .052, .05*sn(q)), .006, "#f7d94a", round_=1), ball(f"anther{i}", P(.05*cs(q), .054, .05*sn(q)), .015, "#f0b315")]
    k += whorl("in", 6, 68, .040, .000, lambda i: spoon(.104, .061, .024, PALE), a0=13)
    k += whorl("mid", 7, 42, .034, -.006, lambda i: spoon(.138, .068, .028, PINK), a0=32)
    k += whorl("out", 8, 12, .022, -.012, lambda i: spoon(.160, .070, .028, PINK), a0=12)
    k += [ball("cushion", [0, -.008, 0], [.075, .032, .075], PINK)]
    fl = [head("bloom", k, (cx, cy, cz), 20, 0)]
    st = [stem("fstem", [(.05, .012, -.01), (.085, .22, -.015), (cx, cy-.012, cz)], .010)]
    bx_, by = -.16, .41
    bud = [lathe("core", [0, 0, 0], [[.012, 0], [.031, .022], [.036, .048], [.026, .083], [.004, .128]], PINK)]
    bud += whorl("b", 4, 79, .025, .024, lambda i: spoon(.098, .056, .019, PINK), a0=45)
    fl.append(head("bud", bud, (bx_, by, -.02), 3, 0))
    st.append(stem("bstem", [(-.03, .012, -.02), (-.11, .25, -.035), (bx_, by+.012, -.02)], .009))
    st.append(lathe("bcup", [bx_, by-.004, -.02], [[.009, 0], [.024, .015], [.028, .030]], "#86a84a"))
    G, V = "#57a046", "#a4cc62"
    dish_ = [shell("dish", [[.035, 0], [.095, .012], [.130, .028], [.148, .046]], .011, G, floor=.011)]
    dish_ += [ball(f"wave{i}", P(.158*cs(q), .046, .158*sn(q)), [.034, .08, .034], G, mode="sub", blend=.012) for i, q in enumerate(range(20, 380, 40))]
    dish_ += [bent(f"vein{i}", [(0, .011, 0), (.05*cs(q), .011, .05*sn(q)), (.088*cs(q), .020, .088*sn(q)), (.122*cs(q), .033, .122*sn(q))], .0042, V, f=.012, seg=3) for i, q in enumerate(range(0, 360, 40))]
    dish_.append(ball("eye", [0, .011, 0], [.028, .008, .028], V))
    lv = [grp("raised", dish_, at=[-.095, .185, .085], rotate=[24, 0, 8]),
          pad("floating", .11, (.175, 0, .14), -60, c="#6ca23a")]
    st.append(stem("lstem", [(-.01, .012, .02), (-.07, .10, .05), (-.095, .192, .085)], .009))
    st += [ball("knot", [-.005, .012, 0], [.11, .03, .075], "#7d6c3c", blend=.01), stem("root", [(-.03, .012, -.02), (-.01, .012, .02), (.05, .012, -.01)], .017, "#7d6c3c"),
           stem("root2", [(.05, .012, -.01), (.09, .011, .07), (.12, .008, .12)], .009, "#7d6c3c")]
    return "Lotus: three rings of cupped pink petals round a yellow seed head, a closed bud, a raised wavy leaf, a floating leaf and root", [
        layer("Flower", "flower", fl, rough=.5), layer("Herb", "herb", st), layer("Leaf", "leaf", lv, rough=.5)], \
        {"mount": "water", "setting": ["garden"], "sockets": {"water": {"for": "water", "at": [0, .008, 0], "size": .5}}}


run(__file__)
