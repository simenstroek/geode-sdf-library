"""Batch ev2 b05: everyday furniture and garden pieces (29 Dec 2026). Usage: python tools/designs/ev2_b05.py [name ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, ring, L

def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": [round(float(v), 4) for v in a], "to": [round(float(v), 4) for v in b], "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [[round(float(v), 4) for v in p] for p in pts], "color": c, "blend": blend, "curvature": k.pop("curvature", 1), **k}
def tube(n, pts, r, c, **k): return [rod(f"{n}{i}", a, b, r, c, round=.4, **k) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
def add(a, b, t=1): return [a[i]+(b[i]-a[i])*t for i in range(3)]

def write(folder, about, layers, is_, aka, setting, mats, **tags):
    d = ROOT/"everyday/props"/folder; (d/"candidates").mkdir(exist_ok=True)
    t = {"schema": 1, "is": is_, "aka": aka, "mount": tags.pop("mount", "ground"), "setting": setting, "layers": mats, **tags}
    (d/"candidates/c01.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}), encoding="utf-8")
def M(material, **k): return {"material": material, **k}
A = {}
def asset(f): A[f.__name__] = f; return f

# ------------------------------------------------------------------ furniture
@asset
def operating_table():
    st, st2, pad, pad2, rub = "#aeb4ba", "#8d949b", "#6f8f92", "#59767a", "#2f3236"
    steel = [box("base", [0, .15, 0], [.56, .09, 1.02], st, round=.25), box("base_step", [0, .205, 0], [.40, .05, .62], st2, round=.2),
             grp("foot_bars", [box("bar", [0, .14, .52], [.66, .075, .12], st, round=.3)], mirror="z"),
             box("column_low", [0, .40, -.05], [.34, .36, .40], st, round=.08), box("column_seam", [0, .47, -.05], [.36, .016, .42], st2, mode="seam", blend=.008),
             box("column_mid", [0, .64, -.05], [.24, .14, .28], rub, round=.1), box("column_top", [0, .72, -.05], [.30, .08, .42], st2, round=.15),
             box("panel", [0, .37, .152], [.18, .14, .012], st2, round=.2), cyl("knob", [-.045, .39, .165], .022, .02, rub, axis="z", round=.2), cyl("knob2", [.045, .39, .165], .022, .02, rub, axis="z", round=.2),
             box("lamp_red", [0, .33, .162], [.07, .022, .008], "#4fa36b"),
             grp("caster_fork", [box("fork", [.27, .11, .50], [.07, .09, .08], st2, round=.3)], mirror="xz")]
    bed = lambda nm, z0, z1, y, rx: grp(nm, [box("tray", [0, -.04, 0], [.56, .05, z1-z0-.02], st, round=.12),
                                          grp("rail", [box("bar", [.31, -.04, 0], [.022, .035, z1-z0-.06], st2, round=.3), box("stud", [.29, -.04, 0], [.04, .022, .03], st2)], mirror="x")], at=[0, y, (z0+z1)/2], rotate=[rx, 0, 0])
    cush = lambda nm, z0, z1, y, rx: grp(nm, [box("pad", [0, .02, 0], [.54, .075, z1-z0-.018], pad, round=.35), box("piping", [0, .02, 0], [.57, .012, z1-z0+.02], pad2, mode="seam", blend=.008)], at=[0, y, (z0+z1)/2], rotate=[rx, 0, 0])
    a = 14
    dy = lambda L_: math.sin(math.radians(a))*L_/2
    parts = [("seat", -.30, .18, .86, 0), ("thigh", .18, .54, .86, 0), ("legs", .54, 1.02, .86, 0), ("back", -.68, -.30, .86+dy(.38), a), ("head", -.98, -.68, .86+2*dy(.38)+.006, 4)]
    steel += [bed("bed_"+n, z0, z1, y, rx) for n, z0, z1, y, rx in parts]
    steel += [box("spine", [0, .775, .05], [.26, .07, .66], st2, round=.15), rod("back_strut", [0, .73, -.22], [0, .87, -.52], .022, st2),
              rod("leg_strut", [0, .76, .3], [0, .81, .75], .022, st2)]
    write("furniture/operating_table", "Operating table on a wheeled pedestal: five padded sections on steel trays with side rails, back raised, control panel on the column.",
          [L("Steel", steel, .35, .8), L("Cushion", [cush("pad_"+n, z0, z1, y, rx) for n, z0, z1, y, rx in parts], .6),
           L("Rubber", [grp("caster", [cyl("tyre", [.27, .06, .50], .06, .055, rub, axis="x", round=.35), cyl("hub", [.30, .06, .50], .022, .012, st, axis="x")], mirror="xz")], .8)],
          "operating_table", ["surgery table", "operating bed", "surgical table"], ["hospital", "laboratory"],
          {"Steel": M("stainless_steel", hollow=True), "Cushion": M("foam"), "Rubber": M("rubber")})

@asset
def rocking_chair():
    w, w2, w3 = "#8a5534", "#a0663f", "#6e4128"
    R = 1.25
    rocker = lambda: grp("rocker", [cyl("o", [.265, R, -.02], R, .045, w3, axis="x"), cyl("i", [.265, R, -.02], R-.06, .2, w3, axis="x", mode="sub"),
                                    box("clip", [.265, .23, -.02], [.2, .46, .94], w3, mode="intersect", round=.03)], mirror="x")
    seat = grp("seat", [box("slab", [0, .475, .02], [.60, .045, .50], w2, round=.25), box("front_roll", [0, .47, .24], [.58, .045, .07], w2, round=.8),
                        ball("hollow", [0, .545, .03], [.50, .11, .38], w2, mode="sub")])
    def turned(n, a, b, r):
        return grp(n, [rod("leg", a, b, r, w), rod("bead", add(a, b, .28), add(a, b, .38), r*1.45, w3, round=.9), rod("swell", add(a, b, .52), add(a, b, .80), r*1.35, w, round=.8),
                       rod("ring", add(a, b, .84), add(a, b, .89), r*1.4, w3, round=.5)], mirror="x")
    front, back = [(.265, .04, .24), (.235, .46, .19)], [(.265, .048, -.26), (.22, .46, -.17)]
    wood = [rocker(), seat, turned("front_leg", *front, .022), turned("back_leg", *back, .022),
            rod("str_front", add(*front, .33), [-v if i == 0 else v for i, v in enumerate(add(*front, .33))], .015, w), rod("str_back", add(*back, .42), [-v if i == 0 else v for i, v in enumerate(add(*back, .42))], .015, w),
            grp("str_side", [rod("s", add(*front, .42), add(*back, .42), .015, w)], mirror="x")]
    # back: two turned posts leaning back, spindles, crest
    top = lambda x, y: (x, .47+(y-.47)*.90, -.205-(y-.47)*.90*.26)
    wood += [grp("post", [rod("p", (.245, .47, -.20), top(.265, 1.16), .024, w), rod("bead", top(.253, .70), top(.255, .75), .034, w3, round=.9), rod("bead2", top(.262, 1.02), top(.263, 1.06), .033, w3, round=.9)], mirror="x"),
             grp("spindles", [rod("s", (x, .48, -.20), top(x*1.1, 1.14), .013, w) for x in (.035, .11, .18)], mirror="x"),
             grp("crest", [box("board", [0, 0, 0], [.55, .10, .032], w2, round=.1), cyl("arch", [0, -.01, 0], .14, .032, w2, axis="z"),
                           grp("ears", [cyl("ear", [.27, .015, 0], .055, .036, w2, axis="z", round=.2), cyl("eye", [.27, .015, .018], .018, .008, w3, axis="z")], mirror="x"),
                           grp("scoop", [ball("cut", [.15, .14, 0], [.22, .13, .2], w2)], mirror="x", mode="sub"),
                           box("flat", [0, .03, 0], [.8, .18, .1], w2, mode="intersect")], at=list(top(0, 1.134)), rotate=[-14.5, 0, 0]),
             grp("arm", [box("board", [.305, .70, .015], [.075, .032, .47], w2, round=.4), cyl("knob", [.308, .70, .255], .048, .034, w2, round=.3),
                         cyl("scroll", [.308, .678, .268], .027, .08, w3, axis="x", round=.3),
                         rod("front_post", (.262, .48, .17), (.30, .69, .19), .022, w), rod("bead", (.274, .545, .175), (.281, .585, .179), .033, w3, round=.9),
                         rod("mid", (.255, .48, -.03), (.30, .69, -.02), .014, w), rod("tie", (.255, .70, -.27), (.305, .70, -.19), .018, w2)], mirror="x")]
    write("furniture/rocking_chair", "Windsor rocking chair: curved rockers, turned legs with stretchers, dished seat, spindle back with a shaped crest, scrolled arms.",
          [L("Wood", wood, .55)], "rocking_chair", ["rocker", "nursing chair", "wooden chair"], ["home"], {"Wood": M("oak", finish=["varnished"])})

@asset
def scratching_post():
    cp, cp2, rp, rp2 = "#b9a68a", "#a8947a", "#d8c49b", "#b59d72"
    def wraps(n, y0, k, pitch, r):
        prof = []
        for i in range(k): prof += [[r-.007, i*pitch], [r, i*pitch+pitch*.3], [r, i*pitch+pitch*.7]]
        prof += [[r-.007, k*pitch]]
        return lathe(n, [0, y0+k*pitch/2, 0], [[p[0], round(p[1]-k*pitch/2, 4)] for p in prof], rp)
    carpet = [box("base", [0, .032, 0], [.50, .064, .50], cp, round=.3), box("base_edge", [0, .03, 0], [.52, .01, .52], cp2, mode="seam", blend=.006),
              box("top", [0, .735, 0], [.44, .06, .38], cp, round=.4), box("top_edge", [0, .735, 0], [.46, .01, .40], cp2, mode="seam", blend=.006),
              cyl("collar", [0, .068, 0], .082, .02, cp2, round=.4), cyl("collar_top", [0, .70, 0], .082, .02, cp2, round=.4)]
    rope = [cyl("core", [0, .39, 0], .055, .64, rp2)] + [wraps(f"wrap{i}", .076+i*.2048, 6, .0341, .069) for i in range(3)]
    rope += [rod("end", (.066, .10, .02), (.10, .066, .09), .009, rp, round=.5)]
    cord = [rod("cord", (.165, .715, .10), (.165, .50, .10), .006, rp2)]
    toy = [ball("pom", [.165, .462, .10], .095, "#c9774e"), ring("seam", .459, .467, .0495, .042, "#a95f3c", at=[.165, 0, .10]) if False else box("seam", [.165, .462, .10], [.12, .008, .12], "#a95f3c", mode="seam", blend=.006),
           box("seam2", [.165, .462, .10], [.008, .12, .12], "#a95f3c", mode="seam", blend=.006)]
    write("furniture/scratching_post", "Cat scratching post: carpeted base and top shelf, sisal rope wound round the post, a ball on a cord.",
          [L("Carpet", carpet, .95), L("Rope", rope+cord, .9), L("Toy", toy, .95)], "scratching_post", ["cat post", "cat tree", "cat scratcher"], ["home"],
          {"Carpet": M("felt"), "Rope": M("rope"), "Toy": M("wool")})

@asset
def waterbed():
    w, w2, m, m2 = "#8b5230", "#6c3d22", "#eee6d2", "#b7a67e"
    W, Ln = 1.66, 2.14
    wood = [grp("post_head", [box("post", [.83, .56, -1.07], [.09, 1.0, .09], w, round=.15), ball("knob", [.83, 1.11, -1.07], .11, w2), cyl("neck", [.83, 1.06, -1.07], .032, .05, w2),
                              lathe("foot", [.83, .05, -1.07], [[.025, -.05], [.045, -.02], [.028, .02], [.04, .06]], w2)], mirror="x"),
            grp("post_foot", [box("post", [.83, .34, 1.07], [.095, .48, .095], w, round=.15), ball("knob", [.83, .625, 1.07], .085, w2),
                              lathe("foot", [.83, .06, 1.07], [[.025, -.06], [.048, -.02], [.028, .02], [.046, .05]], w2)], mirror="x"),
            grp("headboard", [box("panel", [0, .60, -1.07], [W, .70, .045], w, round=.05), grp("crown", [cyl("o", [0, .03, -1.07], 1.19, .045, w, axis="z"), box("c", [0, 1.10, -1.07], [1.16, .30, .1], w, mode="intersect")]),
                              grp("inset", [cyl("o", [0, .0, -1.045], 1.11, .014, w, axis="z"), box("c", [0, 1.02, -1.045], [1.04, .34, .1], w, mode="intersect")]), box("inset_line", [0, .855, -1.04], [1.04, .02, .016], w2), box("rail", [0, .60, -1.04], [1.58, .06, .02], w2, round=.3)]),
            box("foot_board", [0, .36, 1.07], [W, .30, .045], w, round=.1), box("foot_line", [0, .36, 1.095], [1.45, .16, .012], w2, mode="sub"),
            grp("side", [box("rail", [.815, .34, 0], [.055, .24, Ln], w, round=.1), box("groove", [.845, .34, 0], [.014, .05, 1.9], w2, mode="sub")], mirror="x"),
            box("deck", [0, .30, 0], [1.6, .14, Ln-.02], w2),
            box("cap_side", [.79, .475, 0], [.13, .05, Ln-.08], w, mirror="x", round=.3), box("cap_end", [0, .475, 1.01], [1.5, .05, .11], w, round=.3)]
    zig = grp("zig", [box("a", [-.075, .655, 0], [.175, .05, .03], m2, rotate=[0, 25, 0]), box("b", [.075, .655, 0], [.175, .05, .03], m2, rotate=[0, -25, 0])], repeat=lin(4, 1, 1, .30, 0, 0))
    zig["mode"] = "seam"; zig["blend"] = .016
    mat = [box("bag", [0, .52, .0], [1.46, .27, 1.93], m, round=.55)]
    for i in range(7):
        mat.append({**zig, "name": f"wave{i}", "at": [0, 0, -.72+i*.24]})
    mat += [box("welt_top", [0, .60, 0], [1.6, .014, 2.1], m2, mode="seam", blend=.01), box("welt_low", [0, .46, 0], [1.6, .014, 2.1], m2, mode="seam", blend=.01),
            cyl("valve", [.45, .655, .78], .04, .018, "#8d8f92", round=.3)]
    pil = [grp("pillow", [box("p", [.36, .70, -.73], [.56, .13, .34], "#f7f5ee", round=.9, rotate=[8, 0, 0])], mirror="x")]
    write("furniture/waterbed", "Waterbed: a plump water mattress with wavy quilting and a filler cap in a padded wooden frame with arched headboard and turned feet.",
          [L("Wood", wood, .5), L("Vinyl", mat, .35), L("Cloth", pil, .9)], "waterbed", ["water bed", "bed", "double bed"], ["bedroom", "home"],
          {"Wood": M("oak", finish=["varnished"]), "Vinyl": M("plastic", hollow=True), "Cloth": M("cotton")}, contents=["water"])

# ------------------------------------------------------------------ garden
@asset
def barbecue():
    en, en2, st, st2, ch = "#22252a", "#3a3f46", "#b9bec4", "#80868d", "#2a2421"
    cy, R = .78, .30
    bowl = grp("bowl", [lathe("o", [0, cy-.13, 0], [[0, -.12], [.12, -.11], [.22, -.06], [.28, .01], [.30, .08], [.305, .13]], en),
                        lathe("i", [0, cy-.105, 0], [[0, -.12], [.10, -.11], [.20, -.065], [.26, .005], [.28, .08], [.285, .14]], en, mode="sub")])
    enamel = [bowl, ring("rim", cy-.02, cy+.004, .315, .28, en2), grp("handle", [box("grip", [.0, cy-.045, .36], [.20, .032, .045], en2, round=.6), box("stem", [.075, cy-.04, .315], [.022, .026, .08], st2), box("stem2", [-.075, cy-.04, .315], [.022, .026, .08], st2)])]
    lid = [grp("dome", [lathe("o", [0, cy+.11, 0], [[.314, -.10], [.305, -.03], [.27, .03], [.20, .08], [.11, .11], [0, .12]], en), lathe("i", [0, cy+.085, 0], [[.296, -.10], [.287, -.03], [.252, .03], [.185, .08], [.10, .11], [0, .118]], en, mode="sub")]),
           ring("lid_rim", cy+.008, cy+.03, .322, .29, en2), cyl("vent", [0, cy+.228, -.12], .055, .022, st, rotate=None) if False else cyl("vent", [.0, cy+.214, -.11], .055, .022, st, rotate=[-18, 0, 0], round=.3),
           grp("holes", [cyl("hole", [0, cy+.222, -.11], .011, .03, en, rotate=[-18, 0, 0])], mode="add")]
    lid += [grp("lid_handle", [box("grip", [0, cy+.285, 0], [.17, .034, .05], en2, round=.6), grp("leg", [box("l", [.062, cy+.245, 0], [.022, .07, .036], st, round=.2)], mirror="x")])]
    legs = []
    for n, a in (("front", 0), ("rear", None)):
        pass
    legs += [rod("leg_f", (0, .60, .20), (0, .02, .40), .016, st), cyl("foot_f", [0, .022, .40], .026, .044, en2, round=.3),
             grp("leg_b", [rod("l", (.20, .60, -.12), (.33, .09, -.26), .016, st)], mirror="x"),
             rod("axle", (-.37, .09, -.262), (.37, .09, -.262), .012, st2),
             grp("shelf_bar", [rod("a", (.0, .26, .32), (.285, .26, -.22), .008, st2), ], mirror="x"), rod("shelf_back", (-.285, .26, -.22), (.285, .26, -.22), .008, st2),
             grp("shelf_wire", [rod("w", (-.20, .26, -.06), (.20, .26, -.06), .006, st2), rod("w2", (-.13, .26, .08), (.13, .26, .08), .006, st2)]),
             cyl("ash", [0, .47, 0], .15, .045, st, round=.3), rod("ash_pipe", (0, .49, 0), (0, .55, 0), .035, st2),
             grp("ash_strut", [rod("s", (0, .465, .14), (0, .45, .26), .007, st2)]), grp("ash_struts", [rod("s", (.12, .465, -.08), (.25, .43, -.16), .007, st2)], mirror="x"),
             cyl("collar", [0, .55, 0], .06, .03, st2)]
    table = [grp("table", [box("top", [.50, .72, 0], [.26, .03, .36], "#a8713f", round=.15), box("slot", [.455, .735, 0], [.008, .02, .37], "#7d5029", mode="sub"), box("slot2", [.545, .735, 0], [.008, .02, .37], "#7d5029", mode="sub")])]
    legs += [grp("bracket", [rod("b", (.28, .69, .10), (.60, .70, .10), .012, st2), rod("d", (.255, .58, .10), (.46, .70, .10), .010, st2)], mirror="z"), rod("towel_bar", (.645, .72, -.16), (.645, .72, .16), .010, st),
             box("bar_end", [.632, .72, .15], [.035, .02, .02], st2, mirror="z")]
    grate = [ring("grate_ring", cy-.052, cy-.036, .282, .262, st), grp("bars", [box("bar", [0, cy-.044, 0], [.010, .010, .54], st)], repeat=lin(9, 1, 1, .052, 0, 0)), box("cross", [0, cy-.05, .0], [.54, .010, .012], st)]
    grate[1] = grp("bars", [grp("b", [box("bar", [0, cy-.044, 0], [.010, .010, .56], st)], repeat=lin(9, 1, 1, .058, 0, 0)), cyl("round", [0, cy-.044, 0], .275, .05, st, mode="intersect")])
    coals = [lathe("bed", [0, cy-.165, 0], [[0, -.04], [.10, -.035], [.18, .005], [.20, .025], [0, .035]], ch)]
    rng = random.Random(4)
    for i in range(14):
        a, r = i*2.4, .045*math.sqrt(i)
        coals.append(box(f"coal{i}", [math.sin(a)*r, cy-.135+rng.uniform(0, .012), math.cos(a)*r], [.06, .045, .05], ch if i % 3 else "#4a4440", rotate=[rng.randint(-25, 25), rng.randint(0, 90), rng.randint(-25, 25)], round=.3))
    wheels = [grp("wheel", [cyl("tyre", [.39, .09, -.262], .09, .045, "#26272a", axis="x", round=.35), cyl("rim", [.39, .09, -.262], .058, .052, st, axis="x", round=.15), cyl("hub", [.39, .09, -.262], .018, .064, st2, axis="x", round=.3)], mirror="x")]
    write("garden/barbecue", "Kettle grill: enamelled bowl and loose lid with vent and handle, grate and coals inside, three tube legs, wire shelf, ash catcher, two wheels and a slatted side table.",
          [L("Enamel", enamel, .25, .3), L("Enamel_lid", lid, .25, .3), L("Steel", legs, .35, .9), L("Steel_grate", grate, .4, .8), L("Charcoal", coals, .95), L("Wood", table, .6), L("Rubber_wheels", wheels, .8)],
          "barbecue", ["barbecue grill", "bbq", "grill", "kettle grill"], ["garden", "camp"],
          {"Enamel": M("steel", finish=["enamelled"]), "Enamel_lid": M("steel", finish=["enamelled"]), "Steel": M("steel"), "Steel_grate": M("steel"), "Charcoal": M("charcoal"), "Wood": M("lumber"), "Rubber_wheels": M("rubber")},
          sockets={"flame": {"for": "fire", "at": [0, cy-.11, 0], "size": .32}},
          parts={"lid": {"layers": ["Enamel_lid"], "joint": "loose"}, "wheels": {"layers": ["Rubber_wheels"], "joint": "spin", "pivot": [0, .09, -.262], "axis": [1, 0, 0]}})


# ------------------------------------------------------------------ garden, part 2
import numpy as np
from people import basis, put
def petals(n, k, r, size, c, y=0, tip=0, turn=0):
    return [ball(f"{n}{i}", [math.sin(a)*r, y, math.cos(a)*r], size, c, rotate=[-tip, round(math.degrees(a), 2), 0]) for i in range(k) for a in [math.tau*i/k+turn]]

@asset
def bouncy_castle():
    bl, bl2, rd, rd2, ye, pu, gr, da = "#2f63c9", "#244e9f", "#e0424a", "#b9323c", "#f4c526", "#7d4bb0", "#3da55a", "#3a3f55"
    X, Z = 1.85, 1.6
    v = [box("floor", [0, .29, 0], [4.3, .58, 3.8], bl, round=.45), box("floor_seam", [0, .29, 0], [4.4, .018, 3.9], bl2, mode="seam", blend=.02),
         grp("ribs", [box("rib", [0, .29, 0], [.018, .7, 3.9], bl2)], repeat=lin(5, 1, 1, .72, 0, 0), mode="seam", blend=.03),
         box("mat", [0, .575, 0], [3.5, .05, 3.0], "#3a78dd", round=.3)]
    towers = [(-X, -Z, pu), (X, -Z, rd), (-X, Z, ye), (X, Z, bl)]
    for i, (x, z, cap) in enumerate(towers):
        v += [grp(f"tower{i}", [cyl("shaft", [0, 1.55, 0], .27, 2.1, rd, round=.12), cyl("band_low", [0, .66, 0], .30, .14, ye, round=.7), cyl("band", [0, 2.55, 0], .315, .24, ye, round=.6),
                                lathe("cone", [0, 3.14, 0], [[.27, -.48], [.29, -.44], [.20, -.14], [.09, .22], [.05, .42], [0, .48]], cap), ball("tip", [0, 3.60, 0], .13, cap)], at=[x, 0, z])]
    # walls: padded yellow panels with a window each
    def panel(n, at, span, rot, win=1.0):
        return grp(n, [box("pad", [0, 0, 0], [span, 1.55, .32], ye, round=.55), box("hole", [0, .02, 0], [span*win, .86, .6], "#d9a91c", mode="sub", round=.25),
                       box("stitch", [0, -.56, 0], [span+.1, .016, .4], "#d9a91c", mode="seam", blend=.02)], at=at, rotate=[0, rot, 0])
    for side, x in (("left", -X), ("right", X)):
        v += [panel("wall_"+side, [x, 1.33, 0], 2.75, 90, .66)]
        v += [cyl("roll_"+side, [x, 2.26, 0], .20, 2.9, pu if x < 0 else rd, axis="z", round=.5)]
    v += [panel("wall_back", [0, 1.33, -Z], 3.25, 0, .66), box("back_mid", [0, 1.35, -Z], [.26, 1.2, .28], rd, round=.7)]
    v += [cyl("roll_back", [0, 2.28, -Z], .19, 3.4, rd, axis="x", round=.5), cyl("roll_front", [0, 2.28, Z], .19, 3.4, pu, axis="x", round=.5),
          grp("front_post", [cyl("p", [.82, 1.36, Z], .17, 1.7, rd, round=.4)], mirror="x"), grp("front_side", [box("s", [1.29, .76, Z], [.95, .42, .32], ye, round=.6), box("h", [1.29, 1.92, Z], [.95, .38, .30], ye, round=.6), box("j", [.98, 1.34, Z], [.26, 1.3, .30], ye, round=.6), box("k", [1.62, 1.34, Z], [.22, 1.3, .30], ye, round=.6)], mirror="x"),
          grp("lintel", [box("l", [0, 1.98, Z], [1.7, .34, .30], ye, round=.7)])]
    # entrance ramp and step
    v += [box("ramp", [.10, .25, 2.32], [1.45, .30, 1.05], bl, round=.5, rotate=[20, 0, 0]), box("ramp_foot", [.10, .10, 2.66], [1.5, .20, .34], bl, round=.6),
          grp("ramp_ribs", [box("r", [0, .42, 2.32], [.016, .2, 1.0], bl2, rotate=[20, 0, 0])], at=[.10, 0, 0], repeat=lin(4, 1, 1, .28, 0, 0), mode="seam", blend=.03),
          grp("rails", [rod("r", (.72, .92, 1.82), (.72, .34, 2.76), .14, ye, round=.8), ball("end", [.72, .34, 2.76], .28, ye)], at=[.10, 0, 0]),
          rod("rail_l", (-.62, .92, 1.82), (-.62, .34, 2.76), .14, ye, round=.8), ball("end_l", [-.62, .34, 2.76], .28, ye),
          box("step_low", [-1.45, .13, 2.22], [.85, .26, .62], gr, round=.5), box("step_up", [-1.45, .33, 2.08], [.85, .22, .40], rd, round=.6)]
    write("garden/bouncy_castle", "Bouncy castle: inflatable floor, four towers with pointed caps, walls with windows, padded top rolls, entrance ramp with rails and a step.",
          [L("Vinyl", v, .35)], "bouncy_castle", ["bouncy house", "jumping castle", "inflatable castle", "bounce house"], ["garden", "festival"],
          {"Vinyl": M("plastic", hollow=True)})

@asset
def bouquet():
    rng = random.Random(7)
    paper = grp("cone", [lathe("o", [0, .19, 0], [[.035, -.06], [.040, -.04], [.085, .02], [.135, .07], [.17, .105]], "#d9bd92"),
                         lathe("i", [0, .197, 0], [[0, -.055], [.030, -.04], [.074, .02], [.123, .07], [.162, .112]], "#efe3c8", mode="sub"),
                         box("vee", [0, .33, .17], [.11, .11, .16], "#efe3c8", mode="sub", rotate=[0, 0, 45]), box("fold", [.06, .22, .11], [.004, .2, .14], "#b99c70", mode="seam", blend=.004, rotate=[0, 0, -28])])
    pink = "#ee8fae"; pk2 = "#d9627f"
    ribbon = [ring("band", .128, .152, .052, .034, pink, round=.3),
              ball("knot", [0, .14, .057], [.036, .032, .026], pk2),
              grp("loops", [grp("loop", [ball("o", [0, 0, 0], [.075, .042, .018], pink), ball("i", [.004, 0, 0], [.040, .016, .05], pink, mode="sub")], at=[.046, .148, .058], rotate=[0, 0, 18]),
                            box("tail", [.033, .097, .058], [.026, .085, .008], pink, rotate=[0, 0, 24]), box("notch", [.052, .056, .058], [.02, .02, .03], pink, mode="sub", rotate=[0, 0, -21])], mirror="x")]
    stems = []
    for i in range(13):
        a = math.tau*i/13; r = .012+.013*(i % 2)
        stems.append(rod(f"stem{i}", (math.sin(a)*r*2.1, .006+.012*(i % 3), math.cos(a)*r*2.1), (math.sin(a)*r*.8, .17, math.cos(a)*r*.8), .0055, "#5d8c3a" if i % 3 else "#46722c"))
    stems.append(cyl("core", [0, .18, 0], .028, .11, "#46722c"))
    centre = np.array([0, .29, 0.0]); flowers, leaves = [], []
    heads = [(0, 90, "daisy", "#f5c928", "#c57a1b"), (15, 52, "rose", "#e8672c", "#c94a1c"), (80, 55, "daisy", "#ee78a8", "#f3c13a"), (-45, 40, "daisy", "#fbf7ee", "#f3c13a"),
             (20, 22, "rose", "#e65a88", "#c23a68"), (60, 25, "daisy", "#f6c9d2", "#c9821f"), (-85, 55, "rose", "#d9435c", "#ad2a42"), (-15, 66, "rose", "#f2a2bf", "#dd7299"),
             (110, 38, "rose", "#d9435c", "#ad2a42"), (-120, 33, "daisy", "#ee78a8", "#f3c13a"), (150, 55, "daisy", "#fbf7ee", "#f3c13a"), (195, 42, "rose", "#e8672c", "#c94a1c"),
             (235, 55, "rose", "#f2a2bf", "#dd7299"), (170, 18, "daisy", "#ee78a8", "#f3c13a")]
    for i, (az, el, kind, c, c2) in enumerate(heads):
        a, e = math.radians(az), math.radians(el)
        d = np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)])
        at = centre+d*np.array([.155, .135, .155])
        if kind == "daisy":
            kids = petals("p", 11, .033, [.022, .011, .055], c, tip=12)+[ball("eye", [0, .008, 0], [.033, .022, .033], c2)]
        else:
            kids = petals("p", 7, .027, [.050, .018, .042], c, tip=30)+petals("q", 5, .014, [.034, .016, .030], c2, y=.011, tip=55, turn=.5)+[ball("heart", [0, .014, 0], [.026, .03, .026], c), ball("base", [0, -.006, 0], [.055, .022, .055], c)]
        flowers.append(put(f"flower{i}", basis(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)), at, kids))
        stems.append(rod(f"neck{i}", (d[0]*.012, .20, d[2]*.012), at-d*.006, .0055, "#5d8c3a"))
    for i in range(16):
        a = math.tau*i/16+.2; e = math.radians(-4 if i % 2 else 22)
        d = np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)]); at = np.array([0, .272, 0])+d*.150
        side = np.cross(d, (0, 1, 0)); side /= np.linalg.norm(side); nrm = np.cross(side, d)
        leaves.append(put(f"leaf{i}", basis(nrm, d), at, [ball("blade", [0, 0, .012], [.050, .012, .115], "#4f8a35" if i % 3 else "#3c7030"), box("rib", [0, .006, .012], [.004, .006, .09], "#7cab55")]))
        stems.append(rod(f"twig{i}", (0, .21, 0), at, .0055, "#46722c"))
    for i, az in enumerate((-30, 45, 165, 260)):
        a = math.radians(az); base = np.array([math.sin(a)*.10, .35, math.cos(a)*.10]); tipv = base+np.array([math.sin(a)*.07, .10, math.cos(a)*.07])
        stems.append(rod(f"spray{i}", (0, .24, 0), tipv, .0055, "#7a9a7c"))
        flowers += [ball(f"bud{i}_{k}", base+(tipv-base)*(k/4)+np.array([((k % 2)*2-1)*.012, 0, 0]), .026-.002*k, "#9fb8c9" if i % 2 else "#e9d9e6") for k in range(1, 5)]
    for f in flowers:
        if isinstance(f.get("at"), np.ndarray): f["at"] = [round(float(x), 4) for x in f["at"]]
    write("garden/bouquet", "Bouquet: daisies, roses and leaves gathered into a paper cone tied with a pink bow, the stems showing below.",
          [L("Paper", [paper], .8), L("Ribbon", ribbon, .4), L("Stem", stems, .7), L("Leaf", leaves, .7), L("Flower", flowers, .7)],
          "bouquet", ["flowers", "bunch of flowers", "wedding bouquet", "posy"], ["home", "shop"],
          {"Paper": M("paper"), "Ribbon": M("silk"), "Stem": M("plant"), "Leaf": M("leaf"), "Flower": M("flower")}, mount="held")

@asset
def buoy():
    rd, rd2, rust, st = "#d63b2e", "#b32d24", "#8a4a35", "#c9ccd0"
    hull = grp("float", [lathe("drum", [0, .63, 0], [[.10, -.37], [.45, -.33], [.68, -.20], [.74, -.14], [.74, .27], [.71, .32], [.30, .36], [0, .37]], rd)])
    s = [hull, ring("fender", .66, .76, .775, .70, rd2, round=.4), ring("rust_line", .47, .52, .745, .70, rust), ring("deck_ring", .965, 1.0, .60, .50, rd2),
         cyl("tail", [0, .22, 0], .10, .10, rust), grp("eye", [cyl("o", [0, .11, 0], .11, .055, rust, axis="z", round=.3), cyl("i", [0, .11, 0], .06, .2, rust, axis="z", mode="sub")]),
         grp("lugs", [grp("lug", [cyl("o", [0, 1.05, .62], .085, .05, rd, axis="z", round=.3), cyl("i", [0, 1.07, .62], .042, .2, rd, axis="z", mode="sub")], rotate=[0, 45, 0])])]
    s[-1] = grp("lugs", [grp(f"lug{i}", [cyl("o", [0, 1.05, .60], .085, .05, rd, axis="z", round=.3), cyl("i", [0, 1.07, .60], .042, .2, rd, axis="z", mode="sub")], rotate=[0, 90*i, 0]) for i in range(4)])
    foot, neck = .36, .19; y0, y1 = .98, 2.18
    def at(y): return foot+(neck-foot)*(y-y0)/(y1-y0)
    corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    for i, (x, z) in enumerate(corners):
        nx, nz = corners[(i+1) % 4]
        s += [rod(f"leg{i}", (x*foot, y0-.03, z*foot), (x*neck, y1, z*neck), .034, rd), cyl(f"foot{i}", [x*foot, y0+.02, z*foot], .07, .07, rd2, round=.2)]
        for j, y in enumerate((1.12, 1.52, 1.88)):
            a = at(y); s.append(rod(f"ring{i}_{j}", (x*a, y, z*a), (nx*a, y, nz*a), .022, rd))
        for j, (ya, yb) in enumerate(((1.12, 1.52), (1.52, 1.88))):
            s += [rod(f"x{i}_{j}", (x*at(ya), ya, z*at(ya)), (nx*at(yb), yb, nz*at(yb)), .018, rd2), rod(f"y{i}_{j}", (nx*at(ya), ya, nz*at(ya)), (x*at(yb), yb, z*at(yb)), .018, rd2)]
        s += [rod(f"flare{i}", (x*neck, y1, z*neck), (x*.29, 2.36, z*.29), .028, rd), rod(f"top{i}", (x*.29, 2.36, z*.29), (nx*.29, 2.36, nz*.29), .028, rd)]
    s += [box("platform", [0, 2.19, 0], [.46, .05, .46], rd2, round=.15), cyl("lamp_base", [0, 2.27, 0], .15, .12, rd, round=.15)]
    cage = [ring("cage_low", 2.33, 2.36, .165, .13, st), grp("bars", [rod("b", (.15, 2.34, 0), (.15, 2.60, 0), .012, st), rod("c", (.15, 2.60, 0), (0, 2.73, 0), .012, st)])]
    cage[-1] = grp("bars", [grp(f"bar{i}", [rod("b", (.15, 2.34, 0), (.15, 2.60, 0), .012, st), rod("c", (.15, 2.60, 0), (0, 2.73, 0), .012, st)], rotate=[0, 90*i+45, 0]) for i in range(4)])
    cage += [ball("finial", [0, 2.74, 0], .06, st)]
    lamp = [cyl("lens", [0, 2.45, 0], .10, .24, "#ff6a55", round=.15), ball("dome", [0, 2.57, 0], [.20, .12, .20], "#ff6a55"), ring("ridge", 2.41, 2.43, .112, .09, "#e04434"), ring("ridge2", 2.50, 2.52, .112, .09, "#e04434")]
    write("garden/buoy", "Red navigation buoy: round float with fender and mooring eyes, a braced steel tower and a caged lantern on top.",
          [L("Steel", s, .5, .4), L("Steel_cage", cage, .35, .9), L("Lamp", lamp, .2)], "buoy", ["sea buoy", "red buoy", "channel marker", "float"], ["harbour", "ship"],
          {"Steel": M("steel", finish=["painted"], hollow=True, condition=["weathered"]), "Steel_cage": M("stainless_steel"), "Lamp": M("lamp")}, mount="water")

@asset
def corn_maze():
    rng = random.Random(3)
    def plant(n, x, z, v):
        g, g2, tas = ("#8db83f", "#a4c94c", "#e3c566") if v else ("#79a834", "#93bd44", "#d8b955")
        yaw = rng.randint(0, 359)
        kids = [cyl("stalk", [0, .80, 0], .085, 1.45, g2)]
        for k, (h, a, t) in enumerate(((.55, 0, 34), (.95, 180, 46), (1.22, 85, 55), (1.28, 265, 58))):
            a += yaw; r = .19; t_ = math.radians(t)
            kids.append(box(f"leaf{k}", [math.sin(math.radians(a))*r*math.cos(t_), h+r*math.sin(t_), math.cos(math.radians(a))*r*math.cos(t_)], [.16, .13, .50], g if k % 2 else g2, rotate=[-t, a, 0], round=.9))
        kids += [ball("tassel", [0, 1.68, 0], [.17, .42, .17], tas)]
        return grp(n, kids, at=[round(x, 3), rng.uniform(-.02, .08), round(z, 3)])
    # walls on a grid of .74 m paths: concentric squares with staggered openings and a few cross walls
    u = .66
    walls = []
    def seg(x0, z0, x1, z1): walls.append((x0*u, z0*u, x1*u, z1*u))
    # outer ring r=5 with a way in at the front
    seg(-5, 5, -1, 5); seg(1, 5, 5, 5); seg(-5, -5, 5, -5); seg(-5, -5, -5, 5); seg(5, -5, 5, 5)
    seg(-3.6, 3.6, 3.6, 3.6); seg(-3.6, -3.6, -1, -3.6); seg(.8, -3.6, 3.6, -3.6); seg(-3.6, -3.6, -3.6, 3.6); seg(3.6, -3.6, 3.6, -.8); seg(3.6, .9, 3.6, 3.6)
    seg(-2.2, 2.2, -.9, 2.2); seg(.6, 2.2, 2.2, 2.2); seg(-2.2, -2.2, 2.2, -2.2); seg(-2.2, -2.2, -2.2, -.7); seg(-2.2, .7, -2.2, 2.2); seg(2.2, -2.2, 2.2, 2.2)
    seg(-.9, .9, .9, .9); seg(-.9, -.9, .9, -.9); seg(-.9, -.9, -.9, .9)
    seg(2.2, 3.6, 2.2, 4.0) ; seg(-5, -1.2, -3.6, -1.2); seg(1.4, -5, 1.4, -3.6); seg(3.6, 1.8, 5, 1.8)
    pts = []
    for x0, z0, x1, z1 in walls:
        n = max(1, round(math.hypot(x1-x0, z1-z0)/.55))
        for i in range(n+1):
            p = (x0+(x1-x0)*i/n, z0+(z1-z0)*i/n)
            if all(math.hypot(p[0]-q[0], p[1]-q[1]) > .40 for q in pts): pts.append(p)
    plants = [plant(f"corn{i}", x+rng.uniform(-.03, .03), z+rng.uniform(-.03, .03), i % 2) for i, (x, z) in enumerate(pts)]
    W = 7.2
    soil = [box("ground", [0, .06, 0], [W, .12, W], "#8a6038", round=.05)]
    for i, (x0, z0, x1, z1) in enumerate(walls):
        soil.append(box(f"mound{i}", [(x0+x1)/2, .12, (z0+z1)/2], [abs(x1-x0)+.34, .09, abs(z1-z0)+.34], "#74502e", round=.8))
    wood = [grp("edge_x", [box("plank", [0, .09, W/2+.05], [W+.22, .18, .12], "#6f4a2b", round=.1)], mirror="z"), grp("edge_z", [box("plank", [W/2+.05, .09, 0], [.12, .18, W], "#7a5331", round=.1)], mirror="x")]
    for i, (x0, z0, x1, z1) in enumerate(walls):
        plants.insert(i, box(f"wall{i}", [(x0+x1)/2, .55, (z0+z1)/2], [abs(x1-x0)+.26, .90, abs(z1-z0)+.26], "#5d8a2c", round=.6))
    write("garden/corn_maze", "Corn maze: a square field of tall corn planted in walls with paths between, one way in at the front, edged with boards.",
          [L("Soil", soil, .95), L("Corn", plants, .8), L("Wood", wood, .8)], "corn_maze", ["maize maze", "corn field", "labyrinth", "maze"], ["farm", "festival"],
          {"Soil": M("soil"), "Corn": M("leaf"), "Wood": M("lumber")})

@asset
def flower_bed():
    rng = random.Random(11)
    W, D = 1.62, 1.14
    wood = []
    for k, y in enumerate((.072, .212)):
        wood += [grp(f"long{k}", [box("t", [0, y, D/2-.04], [W-.12, .136, .08], "#8a5f3b" if k else "#7b5232", round=.12)], mirror="z"),
                 grp(f"short{k}", [box("t", [W/2-.04, y, 0], [.08, .136, D-.12], "#7b5232" if k else "#8a5f3b", round=.12)], mirror="x")]
    wood += [grp("post", [box("p", [W/2-.045, .17, D/2-.045], [.11, .34, .11], "#8d8a84", round=.15), box("cap", [W/2-.045, .345, D/2-.045], [.125, .03, .125], "#a5a29b", round=.3)], mirror="xz")]
    soil = [box("earth", [0, .11, 0], [W-.12, .22, D-.12], "#5a3d28"), ball("heap", [0, .20, 0], [W-.3, .14, D-.3], "#5a3d28")]
    greens, blooms = [], []
    cols = ["#e8609a", "#f28c28", "#f6c62e", "#a574d6", "#f4f0e6", "#e24a3b"]
    def clump(i, x, z, h, c, spike=False):
        g = ("#4a8433", "#5b9a3c", "#3d7130")[i % 3]
        greens.append(ball(f"bush{i}", [x, .23+h*.22, z], [.19, h*.75, .19], g))
        for k in range(5):
            a = math.tau*k/5+i; greens.append(ball(f"up{i}_{k}", [x+math.sin(a+.6)*.085, .25+h*.55, z+math.cos(a+.6)*.085], [.045, .022, .10], ("#69a842", "#4a8433")[(k+i) % 2], rotate=[-45, round(math.degrees(a+.6)), 0])); greens.append(ball(f"leaf{i}_{k}", [x+math.sin(a)*.115, .255+(k % 2)*.04, z+math.cos(a)*.115], [.065, .028, .13], ("#5b9a3c", "#4a8433")[k % 2], rotate=[-25, round(math.degrees(a)), 0]))
        for k in range(5):
            a = math.tau*k/5+i*.7; r = .0 if k == 0 else .09
            bx, bz = x+math.sin(a)*r, z+math.cos(a)*r; by = .25+h*(.85 if k == 0 else .66)+rng.uniform(-.02, .04)
            greens.append(rod(f"s{i}_{k}", (x, .24, z), (bx, by, bz), .018, g))
            if spike:
                blooms.append(ball(f"spike{i}_{k}", [bx, by+.045, bz], [.058, .14, .058], c))
            else:
                blooms.append(ball(f"b{i}_{k}", [bx, by+.008, bz], [.085, .056, .085], c))
                blooms.append(ball(f"e{i}_{k}", [bx, by+.028, bz+.004], [.034, .024, .034], "#f6c62e" if c != "#f6c62e" else "#b96a1a"))
    i = 0
    for r, z in enumerate((-.34, -.115, .115, .34)):
        for k in range(6):
            x = -.575+k*.230+(.05 if r % 2 else -.03)
            h = (.36, .30, .23, .17)[r]+rng.uniform(-.03, .03)
            clump(i, x+rng.uniform(-.02, .02), z+rng.uniform(-.02, .02), h, cols[(k*5+r*3) % 6] if r else ("#f4f0e6", "#f6c62e", "#a574d6")[k//2], spike=r == 0); i += 1
    write("garden/flower_bed", "Raised flower bed: a border of two courses of timbers with stone corner posts, dark soil and four rows of flowers, the tallest at the back.",
          [L("Wood", wood[:-1], .8), L("Stone", wood[-1:], .85), L("Soil", soil, .95), L("Leaf", greens, .8), L("Flower", blooms, .7)],
          "flower_bed", ["flowerbed", "raised bed", "flowers", "garden bed"], ["garden"],
          {"Wood": M("lumber"), "Stone": M("granite"), "Soil": M("soil"), "Leaf": M("leaf"), "Flower": M("flower")})


# ------------------------------------------------------------------ garden, part 3
def curve_pts(*p): return [list(x) for x in p]

@asset
def four_leaf_clover():
    g, g2, pale, st = "#4c9436", "#3f8230", "#93c86a", "#6fa83f"
    centre = np.array([0, .084, 0.0]); n = np.array([0, .62, .78]); n /= np.linalg.norm(n)
    up = np.array([0, .78, -.62]); side = np.cross(up, n)
    leaves, marks = [], []
    for i in range(4):
        a = math.pi/4+math.pi/2*i
        d = up*math.cos(a)+side*math.sin(a)
        kids = [ball("root", [0, 0, .014], [.017, .006, .034], g), ball("mid", [0, 0, .030], [.038, .0070, .038], g, blend=.012),
                grp("lobes", [ball("lobe", [.0135, .001, .044], [.029, .0075, .034], g, blend=.003)], mirror="x"),
                box("fold", [0, .0062, .034], [.0022, .004, .062], g2, mode="sub"),
                grp("vein", [box("v", [.011, .0050, .034], [.0014, .0032, .028], g2, rotate=[0, 36, 0], mode="sub"), box("chev", [.009, .0044, .026], [.0045, .0022, .022], pale, rotate=[0, -52, 0], mode="sub")], mirror="x", mode="add")]
        kids = kids[:-1]+[box("v1", [.012, .0046, .040], [.0014, .003, .026], g2, rotate=[0, 36, 0], mode="seam", blend=.0012), box("v2", [-.012, .0046, .040], [.0014, .003, .026], g2, rotate=[0, -36, 0], mode="seam", blend=.0012),
                          grp("chevron", [ball("c", [.0075, .0034, .025], [.0075, .0038, .026], pale, rotate=[0, -55, 0]), ball("c2", [-.0075, .0034, .025], [.0075, .0038, .026], pale, rotate=[0, 55, 0])])]
        leaves.append(put(f"leaflet{i}", basis(n, d), centre+d*.0055+n*(.0006*(i % 2)), kids))
    sp = [(.022, .004, .010), (.011, .022, -.002), (.001, .043, -.009), (-.003, .064, -.009), (0, .084, -.003)]
    stem = [*[rod(f"stem{i}", a_, b_, .0034, st) for i, (a_, b_) in enumerate(zip(sp, sp[1:]))], *[ball(f"joint{i}", list(a_), .0070, st) for i, a_ in enumerate(sp)],
            ball("heart", centre.tolist(), .010, "#7db84a")]
    leaves += [put(f"slit{i}", basis(n, up*math.cos(math.pi/2*i)+side*math.sin(math.pi/2*i)), centre, [box("slit", [0, 0, .043], [.0030, .05, .058], g2)], mode="sub") for i in range(4)]
    write("garden/four_leaf_clover", "Four-leaf clover: four heart-shaped leaflets with a midrib and pale marks on a bent stem.",
          [L("Stem", stem, .7), L("Leaf", leaves, .6)], "four_leaf_clover", ["clover", "shamrock", "lucky clover", "lucky charm"], ["garden"],
          {"Stem": M("plant"), "Leaf": M("leaf")})

@asset
def lemonade_stand():
    w, w2, w3, ye, wh, st = "#b07c46", "#94653a", "#7c522e", "#f7cf3c", "#f8f4e8", "#5d5f63"
    seams = lambda nm, at, size, n, step, **k: grp(nm, [box("s", [0, 0, 0], size, w3)], at=at, repeat=lin(n, 1, 1, step, 0, 0), mode="seam", blend=.012)
    wood = [grp("front", [box("panel", [0, .50, .30], [1.50, .78, .06], w, round=.04), seams("boards", [0, .50, .30], [.008, .9, .12], 9, .155)]),
            grp("back", [box("panel", [0, .50, -.30], [1.50, .78, .06], w2, round=.04), seams("boards_b", [0, .50, -.30], [.008, .9, .12], 9, .155)]),
            grp("ends", [box("panel", [.72, .50, 0], [.06, .78, .56], w2, round=.04), box("s", [.72, .50, 0], [.12, .9, .008], w3, mode="seam", blend=.012)], mirror="x"),
            grp("legs", [box("leg", [.73, .47, .30], [.10, .94, .10], w3, round=.08)], mirror="xz"),
            box("rail_front", [0, .83, .335], [1.54, .09, .04], w2, round=.1), box("rail_low", [0, .17, .335], [1.54, .09, .04], w2, round=.1),
            box("counter", [0, .93, .03], [1.72, .07, .82], "#c28d53", round=.2), box("counter_seam", [0, .965, .03], [1.8, .03, .008], w3, mode="seam", blend=.01),
            grp("posts", [box("post", [.73, 1.55, -.28], [.085, 1.24, .085], w3, round=.08), box("front_post", [.73, 1.45, .30], [.07, 1.0, .07], w3, round=.08),
                          rod("brace", (.73, 1.72, -.26), (.73, 2.00, .16), .030, w2), rod("rafter", (.73, 2.20, -.33), (.73, 1.93, .50), .035, w3)], mirror="x"),
            box("beam_back", [0, 2.14, -.28], [1.60, .08, .07], w2, round=.1), box("beam_front", [0, 1.93, .30], [1.56, .07, .06], w2, round=.1),
            grp("crate", [box("c", [-.955, .17, .05], [.36, .34, .46], w, round=.05), box("hole", [-.955, .36, .05], [.30, .10, .40], w3, mode="sub"),
                          box("gap", [-.955, .17, .05], [.50, .022, .56], w3, mode="sub"), box("gap2", [-.955, .17, .05], [.50, .022, .40], w3, mode="sub"),
                          box("corner", [-.955, .17, .05], [.015, .36, .48], w3, mode="seam", blend=.01)])]
    ang = 18.0; t = math.tan(math.radians(ang))
    cloth = []
    for i in range(10):
        x = -.855+i*.19; c = ye if i % 2 == 0 else wh
        cloth.append(grp(f"stripe{i}", [box("sheet", [0, 0, 0], [.192, .035, .98], c, rotate=[ang, 0, 0]),
                                        cyl("scallop", [0, -.49*math.sin(math.radians(ang))-.05, .49*math.cos(math.radians(ang))], .095, .022, c, axis="z"),
                                        box("flap", [0, -.49*math.sin(math.radians(ang))-.025, .49*math.cos(math.radians(ang))], [.192, .06, .022], c)], at=[x, 2.10, .07]))
    bunting = [rod("string", (-.70, .82, .354), (-.02, .78, .354), .008, wh), rod("string2", (-.02, .78, .354), (.70, .82, .354), .008, wh)]
    for i in range(7):
        x = -.63+i*.18; y = .78+.04*abs(x)/.70-.004
        bunting.append(grp(f"flag{i}", [box("f", [0, 0, 0], [.105, .105, .012], ye if i % 2 == 0 else wh, rotate=[0, 0, 45]), box("cut", [0, .06, 0], [.2, .12, .05], wh, mode="sub")], at=[x, y-.004, .354]))
    sign = [cyl("rind", [0, .45, .338], .185, .03, ye, axis="z", round=.2), cyl("pith", [0, .45, .350], .155, .022, wh, axis="z"), cyl("flesh", [0, .45, .356], .135, .022, "#f9e27a", axis="z"),
            grp("segments", [box("rib", [0, 0, 0], [.012, .27, .022], wh, rotate=[0, 0, 0]), box("rib2", [0, 0, 0], [.012, .27, .022], wh, rotate=[0, 0, 60]), box("rib3", [0, 0, 0], [.012, .27, .022], wh, rotate=[0, 0, 120])], at=[0, .45, .358]),
            cyl("pip", [0, .45, .362], .022, .018, wh, axis="z")]
    wheel = [grp("wheel", [ring("tyre", -.03, .03, .30, .235, w2), cyl("hub", [0, 0, 0], .065, .09, w3, round=.2), grp("spokes", [box("s", [0, 0, 0], [.04, .035, .48], w, rotate=[0, 45*i, 0]) for i in range(4)]),
                           ring("iron", -.022, .022, .315, .29, st)], at=[.74, .315, .41], rotate=[90, 0, 0])]
    wood += [rod("axle", (.74, .315, .28), (.74, .315, .40), .030, st)]
    write("garden/lemonade_stand", "Lemonade stand: a plank counter with a striped scalloped awning on posts, yellow bunting, a painted lemon slice, a cart wheel and a crate. Bare: jugs and lemons are their own assets.",
          [L("Wood", wood, .75), L("Cloth", cloth, .85), L("Cloth_bunting", bunting, .85), L("Wood_sign", sign, .6), L("Wood_wheel", wheel, .75)],
          "lemonade_stand", ["lemonade stall", "lemonade", "drink stand", "stall"], ["garden", "street", "market"],
          {"Wood": M("lumber"), "Cloth": M("canvas"), "Cloth_bunting": M("cotton"), "Wood_sign": M("lumber", finish=["painted"]), "Wood_wheel": M("lumber")},
          parts={"wheel": {"layers": ["Wood_wheel"], "joint": "spin", "pivot": [.74, .315, .41], "axis": [0, 0, 1]}})

@asset
def outhouse():
    w, w2, w3, rf, rf2, ir = "#8d7355", "#7a6147", "#584433", "#6a5a4c", "#7c6b5a", "#34353a"
    W, D = 1.20, 1.20
    seam = lambda nm, at, size, rep_: grp(nm, [box("s", [0, 0, 0], size, w3)], at=at, repeat=rep_, mode="seam", blend=.014)
    body = grp("walls", [box("block", [0, 1.15, 0], [W, 2.30, D], w, round=.02),
                         grp("gable", [box("g", [0, 2.22, 0], [W, .80, D], w, mode="add"), grp("cut", [box("c", [.459, 2.687, 0], [1.6, .60, 1.4], w, rotate=[0, 0, -32])], mirror="x", mode="sub")]),
                         box("room", [0, 1.12, -.01], [W-.14, 2.10, D-.16], w3, mode="sub"),
                         box("doorway", [0, 1.02, D/2-.03], [.74, 1.92, .2], w3, mode="sub"),
                         seam("boards_front", [0, 1.45, D/2], [.008, 3.0, .06], lin(8, 1, 1, .15, 0, 0)), seam("boards_back", [0, 1.45, -D/2], [.008, 3.0, .06], lin(8, 1, 1, .15, 0, 0)),
                         grp("boards_side", [box("s", [W/2, 1.2, 0], [.06, 2.6, .008], w3)], repeat=lin(1, 1, 8, 0, 0, .15), mode="seam", blend=.014),
                         grp("boards_side_l", [box("s", [-W/2, 1.2, 0], [.06, 2.6, .008], w3)], repeat=lin(1, 1, 8, 0, 0, .15), mode="seam", blend=.014),
                         grp("vent", [cyl("v", [W/2, 1.85, 0], .075, .3, w3, axis="x")], mode="sub")])
    wood = [body, grp("corners", [box("trim", [W/2-.01, 1.15, D/2-.01], [.09, 2.30, .09], w2, round=.06)], mirror="xz"),
            grp("frame", [box("jamb", [.40, 1.02, D/2+.008], [.07, 1.98, .035], w2, round=.1)], mirror="x"), box("lintel", [0, 2.04, D/2+.008], [.87, .08, .035], w2, round=.1),
            box("step", [0, .035, D/2+.12], [.90, .07, .26], w3, round=.15),
            box("bench", [0, .28, -.28], [W-.12, .44, .50], w2, round=.03), cyl("seat_hole", [0, .50, -.26], .14, .16, w3, mode="sub")]
    ang = 32.0; c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)); ridge = 2.66
    def slope_(k, sx):
        lz = 0
        kids = [box("deck", [0, 0, 0], [.90, .045, D+.34], rf2)]
        for i in range(4):
            kids.append(box(f"course{i}", [-.34+i*.215, .035+.001*i, 0], [.245, .032, D+.36], rf if i % 2 else rf2, rotate=[0, 0, -4.5]))
        kids.append(grp("joints", [box("j", [0, .05, 0], [.95, .07, .008], w3)], repeat=lin(1, 1, 6, 0, 0, .25), mode="seam", blend=.012))
        half = grp("slope", kids, at=[.41*c, ridge-.41*s_, 0], rotate=[0, 0, -ang])
        return half
    roof = [grp("slopes", [slope_(0, 1)], mirror="x"), box("ridge", [0, ridge+.055, 0], [.13, .06, D+.38], rf, round=.4)]
    door = grp("leaf", [box("door", [0, 1.02, D/2-.01], [.725, 1.90, .05], "#96795a", round=.04),
                        grp("boards", [box("s", [0, 1.02, D/2+.015], [.008, 2.0, .06], w3)], repeat=lin(4, 1, 1, .145, 0, 0), mode="seam", blend=.014),
                        grp("moon", [cyl("o", [0, 1.62, D/2], .115, .2, w3, axis="z"), cyl("i", [.075, 1.655, D/2], .095, .3, w3, axis="z", mode="sub")], mode="sub"),
                        ])
    metal = [grp("hinge", [box("strap", [-.20, 0, 0], [.30, .05, .016], ir, round=.2), cyl("barrel", [-.355, 0, .006], .020, .12, ir, round=.2),
                           grp("nails", [cyl("n", [0, 0, .008], .011, .012, "#55565c", axis="z")], at=[-.20, 0, 0], repeat=lin(3, 1, 1, .10, 0, 0))], at=[0, y, D/2+.022]) for y in (.42, 1.45)]
    metal = [grp(f"hinge{i}", m["children"], at=m["at"]) for i, m in enumerate(metal)]
    metal += [box("latch_plate", [.27, 1.08, D/2+.022], [.06, .16, .012], ir, round=.2), ring("handle", -.012, .012, .055, .032, ir, at=[.27, 1.03, D/2+.045], rotate=[90, 0, 0]),
              cyl("knob", [.27, 1.08, D/2+.038], .016, .03, ir, axis="z")]
    write("garden/outhouse", "Wooden outhouse: board walls with corner trim, a plank door with a crescent hole, strap hinges and ring latch, shingled gable roof, a bench with a hole inside.",
          [L("Wood", wood, .85), L("Wood_roof", roof, .9), L("Wood_door", [door], .85), L("Metal_door", metal, .5, .9)],
          "outhouse", ["privy", "toilet shed", "latrine", "outdoor toilet"], ["farm", "camp", "village"],
          {"Wood": M("lumber", condition=["weathered"]), "Wood_roof": M("lumber", condition=["weathered"]), "Wood_door": M("lumber", condition=["weathered"]), "Metal_door": M("iron")},
          parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": [-.3625, 1.02, D/2+.01], "axis": [0, 1, 0]}})

@asset
def parking_lot():
    asp, con, con2, white, st = "#55585d", "#b9b6ae", "#a29f97", "#eceae2", "#70757c"
    W, D = 13.6, 12.4
    ground = [box("slab", [0, .06, 0], [W, .12, D], asp, round=.02)]
    paint = [grp("row_lines", [box("l", [0, .118, 0], [.11, .02, 4.3], white)], at=[0, 0, -3.4], repeat=lin(6, 1, 1, 2.5, 0, 0)),
             grp("row_lines_f", [box("l", [0, .118, 0], [.11, .02, 4.3], white)], at=[0, 0, 3.4], repeat=lin(6, 1, 1, 2.5, 0, 0)),
             box("end_line", [0, .118, -5.55], [12.6, .02, .11], white), box("end_line_f", [0, .118, 5.55], [12.6, .02, .11], white),
             grp("arrow", [box("shaft", [-.4, .118, 0], [1.5, .02, .16], white), box("h1", [.40, .118, .16], [.60, .02, .15], white, rotate=[0, 38, 0]), box("h2", [.40, .118, -.16], [.60, .02, .15], white, rotate=[0, -38, 0])])]
    kerb = [box("kerb_back", [0, .15, -D/2+.12], [W+.04, .30, .26], con, round=.1),
            grp("kerb_side", [box("k", [W/2-.11, .15, 0], [.26, .30, D], con, round=.1)], mirror="x"),
            grp("kerb_joints", [box("j", [0, .15, 0], [.018, .5, D+.4], con2)], repeat=lin(11, 1, 1, 1.24, 0, 0), mode="seam", blend=.02),
            grp("stops_back", [box("s", [0, .17, 0], [1.6, .12, .20], "#d8b23c", round=.4)], at=[0, 0, -4.9], repeat=lin(5, 1, 1, 2.5, 0, 0)),
            grp("stops_front", [box("s", [0, .17, 0], [1.6, .12, .20], "#d8b23c", round=.4)], at=[0, 0, 4.9], repeat=lin(5, 1, 1, 2.5, 0, 0))]
    planter, soil, leaf = [], [], []
    for i, x in enumerate((-5.75, 5.75)):
        planter.append(grp(f"planter{i}", [box("tub", [0, .34, 0], [1.3, .46, 1.3], con2, round=.08), box("rim", [0, .56, 0], [1.40, .10, 1.40], con, round=.2), box("hole", [0, .60, 0], [1.14, .24, 1.14], con2, mode="sub")], at=[x, 0, -4.6]))
        soil.append(box(f"soil{i}", [x, .50, -4.6], [1.16, .08, 1.16], "#5a3d28"))
        for k, (dx, y, dz, s_) in enumerate(((0, .92, 0, .95), (.30, .72, .22, .62), (-.30, .74, -.18, .66), (-.22, .70, .30, .55), (.24, .76, -.28, .60), (.04, 1.24, .02, .58))):
            leaf.append(ball(f"bush{i}_{k}", [x+dx, y, -4.6+dz], [s_, s_*.85, s_], ("#4f8a35", "#5f9c40", "#427a2e")[k % 3]))
    pole = [cyl("foot", [0, .20, 0], .24, .18, st, round=.2), cyl("pole", [0, 2.55, 0], .085, 4.8, st), cyl("collar", [0, .42, 0], .12, .26, st, round=.2),
            rod("arm", (0, 4.86, 0), (0, 5.05, .72), .06, st, round=.3), box("head", [0, 5.07, .93], [.36, .17, .60], st, round=.5)]
    lamp = [box("lens", [0, 4.985, .95], [.27, .07, .44], "#fff1b8", round=.4)]
    move = lambda shapes: [grp("lamp_post", shapes, at=[0, 0, -5.55])]
    write("garden/parking_lot", "Small parking lot: asphalt with two rows of painted bays and an arrow, wheel stops, kerbs, a street lamp at the back and two planters with shrubs.",
          [L("Asphalt", ground, .95), L("Asphalt_paint", paint, .7), L("Concrete", kerb+planter, .85), L("Soil", soil, .95), L("Leaf", leaf, .8), L("Steel", move(pole), .4, .8), L("Lamp", move(lamp), .3)],
          "parking_lot", ["car park", "parking", "parking space", "parking area"], ["street", "town", "road"],
          {"Asphalt": M("asphalt"), "Asphalt_paint": M("asphalt", finish=["painted"]), "Concrete": M("concrete"), "Soil": M("soil"), "Leaf": M("leaf"), "Steel": M("steel", finish=["painted"]), "Lamp": M("lamp")})

@asset
def parking_meter():
    st, st2, st3, dk = "#9aa0a6", "#7e848b", "#b6bbc0", "#34373c"
    body = [lathe("foot", [0, .03, 0], [[.13, -.03], [.13, -.005], [.09, .01], [.05, .03]], st2), cyl("post", [0, .50, 0], .032, .94, st),
            cyl("collar", [0, .945, 0], .048, .05, st2, round=.3),
            grp("neck", [lathe("vault", [0, 1.04, 0], [[.045, -.07], [.078, -.045], [.108, 0], [.122, .06], [.10, .11]], st)]),
            grp("head", [cyl("top", [0, 1.29, 0], .155, .13, st, axis="z", round=.25), box("mid", [0, 1.205, 0], [.29, .18, .13], st, round=.15),
                         box("low", [0, 1.125, 0], [.20, .08, .125], st, round=.4),
                         cyl("window_cut", [0, 1.30, .08], .118, .07, st2, axis="z", mode="sub"), box("window_flat", [0, 1.19, .07], [.3, .12, .09], st2, mode="intersect") if False else box("sill", [0, 1.225, .055], [.25, .06, .03], st),
                         cyl("back_cut", [0, 1.30, -.085], .108, .05, st2, axis="z", mode="sub")]),
            ring("bezel", -.012, .012, .132, .112, st3, at=[0, 1.30, .064], rotate=[90, 0, 0]),
            cyl("boss", [0, 1.04, .075], .066, .06, st2, axis="z", round=.2), cyl("boss_face", [0, 1.04, .108], .046, .014, st3, axis="z"), box("key", [0, 1.04, .116], [.012, .04, .008], dk),
            box("coin_plate", [.05, 1.15, .065], [.05, .085, .016], st3, round=.3), box("coin_slot", [.05, 1.15, .076], [.009, .05, .01], dk),
            box("knob_plate", [-.06, 1.15, .065], [.06, .06, .016], st3, round=.3), cyl("knob", [-.06, 1.15, .082], .017, .026, dk, axis="z", round=.2),
            box("seam_h", [0, 1.11, 0], [.4, .008, .3], st2, mode="seam", blend=.006)]
    dial = [cyl("face", [0, 1.30, .048], .112, .012, "#f2efe4", axis="z"),
            grp("ticks", [box(f"t{i}", [.085*math.sin(math.radians(a)), .085*math.cos(math.radians(a)), 0], [.008, .026, .006], dk, rotate=[0, 0, -a]) for i, a in enumerate(range(-75, 76, 25))], at=[0, 1.295, .055]),
            box("needle", [.028, 1.325, .056], [.009, .085, .006], "#d23b30", rotate=[0, 0, -42]), cyl("pivot", [0, 1.295, .058], .014, .01, dk, axis="z"),
            box("flag", [-.02, 1.262, .055], [.085, .032, .006], "#d23b30", round=.2)]
    glass = [cyl("pane", [0, 1.30, .067], .114, .006, "#cfe4ec", axis="z")]
    write("garden/parking_meter", "Parking meter: a round foot and post carrying a domed head with a glazed dial and red flag, coin slot, turning knob and coin vault.",
          [L("Steel", body, .35, .85), L("Paper", dial, .7)], "parking_meter", ["meter", "parking machine", "coin meter"], ["street", "town", "road"],
          {"Steel": M("steel", finish=["painted"], hollow=True), "Paper": M("paper")})


# ------------------------------------------------------------------ garden, part 4
@asset
def saloon_door():
    w, w2, w3, br = "#8b5a32", "#a46d3e", "#6d4426", "#4a4a4e"
    frame = [grp("post", [box("post", [.70, 1.09, 0], [.16, 2.18, .16], w, round=.06), box("chamfer_line", [.70, 1.09, 0], [.05, 2.0, .18], w3, mode="seam", blend=.006), box("foot", [.70, .06, 0], [.19, .12, .19], w3, round=.15)], mirror="x"),
             box("lintel", [0, 2.24, 0], [1.76, .15, .19], w2, round=.06), box("lintel_seam", [0, 2.19, 0], [1.9, .01, .22], w3, mode="seam", blend=.008)]
    def leaf(n, sx):
        cx = sx*.315; X = .295
        kids = [grp("stiles", [box("outer", [sx*(.29*sx*sx), 1.08, 0], [.07, .96, .05], w2, round=.12)], at=[cx, 0, 0])]
        kids = [box("stile_out", [cx+sx*(X-.035), 1.08, 0], [.07, .98, .05], w2, round=.12), box("stile_in", [cx-sx*(X-.035), 1.06, 0], [.07, .94, .05], w2, round=.12),
                box("rail_low", [cx, .67, 0], [2*X-.06, .09, .045], w, round=.1), box("rail_top", [cx, 1.49, 0], [2*X-.06, .09, .045], w, round=.1),
                grp("crest", [cyl("arc", [0, -.20, 0], .33, .044, w, axis="z"), box("clip", [0, .09, 0], [.45, .12, .1], w, mode="intersect")], at=[cx-sx*.02, 1.49, 0]),
                grp("skirt", [cyl("arc", [0, .20, 0], .30, .044, w, axis="z"), box("clip", [0, -.09, 0], [.40, .12, .1], w, mode="intersect")], at=[cx+sx*.01, .67, 0]),
                grp("slats", [box("slat", [0, 0, 0], [2*X-.10, .066, .016], "#97612f", rotate=[38, 0, 0])], at=[cx, 1.08, 0], repeat=lin(1, 14, 1, 0, .056, 0))]
        return kids
    metal = lambda sx: [grp(f"hinge{i}", [cyl("pin", [sx*.612, y, 0], .016, .13, br, round=.2), box("strap", [sx*.565, y, 0], [.09, .045, .062], br, round=.2)]) for i, y in enumerate((.80, 1.36))]
    write("garden/saloon_door", "Saloon swing doors: two louvred leaves with shaped top and bottom on sprung hinges in a timber frame.",
          [L("Wood", frame, .7), L("Wood_left", leaf("l", -1), .6), L("Wood_right", leaf("r", 1), .6), L("Metal_left", metal(-1), .4, .9), L("Metal_right", metal(1), .4, .9)],
          "saloon_door", ["saloon doors", "swing doors", "western door", "batwing doors"], ["tavern", "town"],
          {"Wood": M("lumber"), "Wood_left": M("lumber", finish=["varnished"]), "Wood_right": M("lumber", finish=["varnished"]), "Metal_left": M("iron"), "Metal_right": M("iron")}, mount="opening",
          cut={"shape": "rect", "at": [0, 0, 0], "size": [1.40, 2.24]},
          parts={"door_left": {"layers": ["Wood_left", "Metal_left"], "joint": "hinge", "pivot": [-.612, 1.08, 0], "axis": [0, 1, 0]},
                 "door_right": {"layers": ["Wood_right", "Metal_right"], "joint": "hinge", "pivot": [.612, 1.08, 0], "axis": [0, 1, 0]}})

@asset
def sheep_fold():
    rng = random.Random(5)
    cols = ["#8f8c83", "#a09d93", "#7d7a72", "#98928a"]
    R, gap = 2.75, .66   # gap: half width of the gate opening, metres
    g = math.asin(gap/R)
    stones = []
    hs = [.25, .23, .21, .20]; y = 0.0
    for c, h in enumerate(hs):
        span = math.tau-2*g; n = round(span*R/.46)
        widths = [rng.uniform(.75, 1.3) for _ in range(n)]; total = sum(widths); a = g
        for i, wd in enumerate(widths):
            da = span*wd/total; m = a+da/2; a += da
            L_ = da*R+.035; t = .46-.04*c
            stones.append(box(f"s{c}_{i}", [math.sin(m)*R, y+h/2-.012, math.cos(m)*R], [L_+rng.uniform(.0, .03), h+rng.uniform(.02, .055), t+rng.uniform(-.04, .06)], cols[rng.randrange(4)], round=.8,
                              rotate=[0, round(math.degrees(m), 2), rng.uniform(-3, 3)]))
        y += h-.006
    n = round((math.tau-2*g)*R/.24)
    for i in range(n):
        m = g+(math.tau-2*g)*(i+.5)/n
        stones.append(box(f"cap{i}", [math.sin(m)*R, y+.085, math.cos(m)*R], [.215, .27+rng.uniform(-.03, .04), .34], cols[rng.randrange(4)], round=.65, rotate=[0, round(math.degrees(m), 2), rng.uniform(-10, 10)]))
    wd, wd2 = "#8a6440", "#6f4e31"
    z = R*math.cos(g)
    posts = [grp("post", [box("p", [gap+.01, .62, z], [.16, 1.28, .16], wd2, round=.15), box("top", [gap+.01, 1.28, z], [.19, .07, .19], wd2, round=.4)], mirror="x")]
    gx = gap-.10; ang = math.degrees(math.atan2(.62, 2*gx-.12))
    gate = [grp("stile", [box("s", [gx-.035, .58, z], [.09, .92, .08], wd, round=.15)], mirror="x")]
    gate += [box(f"bar{i}", [0, yy, z], [2*gx, .10, .05], wd, round=.2) for i, yy in enumerate((.26, .60, .96))]
    dl = math.hypot(2*gx-.14, .70)
    gate += [box("brace_a", [0, .61, z+.022], [dl, .085, .03], wd2, rotate=[0, 0, ang+1]), box("brace_b", [0, .61, z-.022], [dl, .085, .03], wd2, rotate=[0, 0, -ang-1])]
    gate += [box("pin", [sx, yy, z], [.14, .06, .03], "#55585c", round=.2) for i, (sx, yy) in enumerate(((-gx-.0, .26), (-gx-.0, .96)))]
    gate = gate[:-2]+[box("hinge_low", [-gx-.01, .26, z], [.13, .06, .07], wd2), box("hinge_high", [-gx-.01, .96, z], [.13, .06, .07], wd2)]
    grass = []
    for i in range(30):
        m = math.tau*i/30+rng.uniform(-.05, .05)
        if abs(math.atan2(math.sin(m), math.cos(m))) < g+.08: continue
        r = R+(.26 if i % 3 else -.26)
        grass.append(ball(f"tuft{i}", [math.sin(m)*r, .02, math.cos(m)*r], [rng.uniform(.35, .6), rng.uniform(.10, .18), .20], "#6f9440" if i % 2 else "#5f8636", rotate=[0, round(math.degrees(m), 1), 0]))
    write("garden/sheep_fold", "Round sheep fold: a dry stone wall of four tapering courses with upright cap stones, grass at its foot, and a braced timber gate at the front.",
          [L("Stone", stones, .95), L("Wood", posts, .85), L("Wood_gate", gate, .85), L("Grass", grass, .9)],
          "sheep_fold", ["sheepfold", "sheep pen", "stone pen", "enclosure"], ["farm", "mountain", "village"],
          {"Stone": M("granite"), "Wood": M("lumber", condition=["weathered"]), "Wood_gate": M("lumber", condition=["weathered"]), "Grass": M("grass")},
          parts={"gate": {"layers": ["Wood_gate"], "joint": "hinge", "pivot": [-gap+.07, .6, round(z, 3)], "axis": [0, 1, 0]}})

@asset
def treehouse():
    from trees01 import Tree
    t = Tree(21, "#6b5039", "#765a41", "#4d3a2a")
    t.trunk([(0, -.05, -.35, .62), (0, .5, -.35, .42), (.04, 1.5, -.38, .36), (0, 2.6, -.42, .36), (-.03, 3.7, -.45, .30), (0, 4.4, -.45, .24)], 5, .19, 1.15)
    for h, a, o, u in ((2.1, 1.75, 1.55, .72), (2.1, -1.75, 1.55, .72), (3.9, 2.5, 1.9, 1.3), (3.9, -2.4, 1.9, 1.35), (4.0, 1.2, 2.1, 1.25), (4.0, -1.15, 2.1, 1.2), (4.2, 3.14, 1.4, 1.7), (4.3, .1, .9, 2.0)):
        t.limb(h, a, o, u, .2, 0, .08)
    M_ = (0, 4.9, -.45)
    places = [(-2.3, 4.6, .1), (2.3, 4.6, 0), (-2.0, 5.5, -.9), (2.0, 5.5, -.9), (-1.2, 6.3, -.2), (1.2, 6.3, -.3), (0, 6.8, -.6), (-.6, 5.6, -2.1), (.8, 5.4, -2.2), (-1.8, 4.8, -1.9), (1.8, 4.7, -1.9),
              (0, 6.2, .7), (-1.5, 5.6, .7), (1.5, 5.6, .7), (0, 6.3, -1.6), (-2.6, 5.0, -.8), (2.6, 5.0, -.8)]
    for p in places: t.spread("oaktwig", "forest", t.branch(p, .09), 1.15, M_)
    w, w2, w3, rf, rf2 = "#b08252", "#94693f", "#6f4d2e", "#8b5a3a", "#7a4c31"
    dy = 2.45
    deck = [box("deck", [0, dy, .05], [3.0, .14, 2.3], w2, round=.05), grp("planks", [box("g", [0, dy+.07, .05], [.012, .06, 2.4], w3)], repeat=lin(13, 1, 1, .23, 0, 0), mode="seam", blend=.012),
            grp("joist", [box("j", [1.2, dy-.14, .05], [.14, .16, 2.2], w3, round=.08)], mirror="x"),
            grp("struts", [rod("s", (1.2, dy-.18, .85), (.20, 1.35, -.15), .07, w3), rod("s2", (1.2, dy-.18, -.8), (.20, 1.4, -.45), .07, w3)], mirror="x")]
    rail = [grp("side", [box("top", [1.44, dy+.75, .05], [.08, .07, 2.28], w, round=.2), grp("bal", [box("b", [1.44, dy+.40, 0], [.055, .70, .055], w2)], at=[0, 0, .05], repeat=lin(1, 1, 8, 0, 0, .315))], mirror="x"),
            grp("front", [box("top", [.98, dy+.75, 1.14], [.98, .07, .08], w, round=.2), grp("bal", [box("b", [0, dy+.40, 1.14], [.055, .70, .055], w2)], at=[1.0, 0, 0], repeat=lin(4, 1, 1, .29, 0, 0))], mirror="x"),
            grp("corner", [box("c", [1.44, dy+.45, 1.14], [.10, .80, .10], w3, round=.15), box("g", [.50, dy+.45, 1.14], [.09, .80, .09], w3, round=.15)], mirror="x")]
    hz, hy = .02, dy+.06
    W_, H_, D_ = 1.9, 1.30, 1.45
    hut = grp("hut", [box("walls", [0, hy+H_/2, hz], [W_, H_, D_], w), grp("gable", [box("g", [0, hy+H_+.3, hz], [W_, .66, D_], w),
                       grp("cut", [box("c", [.7965, hy+H_+.704, hz], [2.2, .60, D_+.2], w, rotate=[0, 0, -32])], mirror="x", mode="sub")]),
                      box("room", [0, hy+H_/2+.04, hz], [W_-.14, H_-.06, D_-.14], w3, mode="sub"),
                      box("door", [-.40, hy+.52, hz+D_/2], [.52, 1.0, .24], w3, mode="sub"),
                      box("window", [.45, hy+.74, hz+D_/2], [.48, .44, .24], w3, mode="sub"),
                      grp("side_win", [box("w", [W_/2, hy+.74, hz], [.24, .42, .46], w3)], mode="sub"), grp("side_win_l", [box("w", [-W_/2, hy+.74, hz], [.24, .42, .46], w3)], mode="sub"),
                      grp("boards", [box("s", [0, hy+1.0, hz+D_/2], [.012, 2.2, .06], w3)], repeat=lin(9, 1, 1, .21, 0, 0), mode="seam", blend=.014),
                      grp("boards_b", [box("s", [0, hy+1.0, hz-D_/2], [.012, 2.2, .06], w3)], repeat=lin(9, 1, 1, .21, 0, 0), mode="seam", blend=.014),
                      grp("boards_s", [box("s", [W_/2, hy+.65, hz], [.06, 1.5, .012], w3)], repeat=lin(1, 1, 6, 0, 0, .22), mode="seam", blend=.014),
                      grp("boards_sl", [box("s", [-W_/2, hy+.65, hz], [.06, 1.5, .012], w3)], repeat=lin(1, 1, 6, 0, 0, .22), mode="seam", blend=.014)])
    trim = [grp("win_frame", [box("top", [.45, hy+.99, hz+D_/2+.01], [.62, .08, .06], w3), box("sill", [.45, hy+.49, hz+D_/2+.03], [.66, .08, .10], w3), box("mull", [.45, hy+.74, hz+D_/2-.02], [.045, .46, .035], w3), box("bar", [.45, hy+.74, hz+D_/2-.02], [.50, .045, .035], w3),
                               box("jamb_a", [.17, hy+.74, hz+D_/2+.01], [.07, .50, .05], w3), box("jamb_b", [.73, hy+.74, hz+D_/2+.01], [.07, .50, .05], w3)]),
            box("door_head", [-.40, hy+1.07, hz+D_/2+.01], [.66, .09, .06], w3), grp("corners", [box("t", [W_/2, hy+H_/2, D_/2], [.11, H_, .11], w2, round=.1)], at=[0, 0, hz], mirror="x")]
    ang = 32.0; c_, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)); ridge = hy+H_+.66
    roof = [grp("slopes", [grp("slope", [box("deck", [0, 0, 0], [1.34, .07, D_+.42], rf2)]+[box(f"course{i}", [-.50+i*.25, .05, 0], [.29, .045, D_+.46], rf if i % 2 else rf2, rotate=[0, 0, -4.5]) for i in range(5)]
                              + [grp("joints", [box("j", [0, .07, 0], [1.4, .09, .012], w3)], repeat=lin(1, 1, 7, 0, 0, .26), mode="seam", blend=.016)],
                              at=[.62*c_, ridge-.62*s_+.03, hz], rotate=[0, 0, -ang])], mirror="x"),
            box("ridge", [0, ridge+.09, hz], [.18, .09, D_+.50], rf2, round=.4)]
    lad = []
    a_, b_ = (.95, 0.0, 2.05), (.75, dy+.55, 1.14)
    for sx in (-.24, .24):
        lad.append(rod(f"rail{sx}", (a_[0]+sx, a_[1], a_[2]), (b_[0]+sx, b_[1], b_[2]), .045, w3))
    for i in range(8):
        k = (i+1)/9.6; p = [a_[j]+(b_[j]-a_[j])*k for j in range(3)]
        lad.append(rod(f"rung{i}", (p[0]-.24, p[1], p[2]), (p[0]+.24, p[1], p[2]), .035, w2))
    ground = box("ground", [0, -2, 0], [14, 4, 14], "#4d3a2a", mode="sub")
    sockets = {"leaves": {"leafy": "oaktwig", "land": "forest", "places": t.leaves[("oaktwig", "forest")]}}
    write("garden/treehouse", "Wooden hut on a railed deck in an old tree, with braces to the trunk, a shingled gable roof, open door and windows and a ladder.",
          [L("Wood", t.wood+[ground], .9), L("Wood_house", deck+rail+[hut]+trim+lad+[ground], .8), L("Wood_roof", roof, .85)],
          "treehouse", ["tree house", "tree fort", "den"], ["garden", "forest"],
          {"Wood": M("oak"), "Wood_house": M("lumber"), "Wood_roof": M("lumber", condition=["weathered"])}, sockets=sockets)

@asset
def venus_flytrap():
    pot, pot2, soil, lf, lf2, red, tooth = "#b5623c", "#a15232", "#4a3424", "#7cb23c", "#629a30", "#b92d3a", "#d5e47a"
    pots = [grp("pot", [lathe("o", [0, .052, 0], [[.040, -.052], [.046, -.048], [.062, .032], [.064, .034], [.070, .036], [.070, .052]], pot),
                       lathe("i", [0, .066, 0], [[.0, -.050], [.034, -.047], [.052, .030], [.053, .050]], pot2, mode="sub")])]
    earth = [lathe("soil", [0, .068, 0], [[0, -.052], [.033, -.050], [.0525, .012], [.04, .022], [0, .024]], soil)]
    leaves, traps = [], []
    specs = [(0, .085, .160), (62, .100, .118), (-68, .098, .125), (140, .080, .190), (-135, .078, .200), (200, .050, .240), (25, .045, .215)]
    for i, (az, r, y) in enumerate(specs):
        a = math.radians(az); d = np.array([math.sin(a), 0, math.cos(a)])
        p0 = np.array([0, .085, 0])+d*.012; p2 = np.array([d[0]*r, y, d[2]*r]); p1 = p0+(p2-p0)*.55+np.array([0, .028 if y < .17 else 0, 0])-d*.008
        for k, (u, v, wd) in enumerate(((p0, p1, .017), (p1, p2, .026))):
            e = v-u; ln = float(np.linalg.norm(e)); e = e/ln
            side = np.cross(e, (0, 1, 0)); side /= np.linalg.norm(side); nrm = np.cross(side, e)
            leaves.append(put(f"stalk{i}_{k}", basis(nrm, e), (u+v)/2, [ball("blade", [0, 0, 0], [wd, .008, ln*1.22], lf if (i+k) % 2 else lf2)]))
        up = d*.45+np.array([0, .9, 0]); up /= np.linalg.norm(up)
        side = np.array([d[2], 0, -d[0]]); face = np.cross(side, up)
        # a trap: two half bowls hinged on the line `up`, open towards the outside
        M3 = basis(up, face)
        lobes = []
        for sx in (1, -1):
            kids = [ball("shell", [0, 0, 0], [.030, .062, .046], lf), box("half", [-sx*.02, 0, 0], [.04, .08, .06], lf, mode="intersect") if False else box("half", [sx*.02, 0, 0], [.04, .09, .07], lf, mode="intersect"),
                    ball("hollow", [-sx*.001, .001, 0], [.020, .053, .038], red, mode="sub")]
            teeth = []
            for k in range(7):
                t = math.radians(-66+k*22)
                q = np.array([sx*.0012, math.sin(t)*.029, math.cos(t)*.0215])
                out = np.array([-sx*.55, math.sin(t)*.5, math.cos(t)*.85]); out /= np.linalg.norm(out)
                teeth.append(rod(f"t{k}", q-out*.004, q+out*.014, .0021, tooth))
            lobes.append(grp(f"lobe{sx}", [grp("bowl", kids), *teeth], rotate=[0, -sx*34, 0]))
        traps.append(put(f"trap{i}", M3, p2+up*.027+face*.0, lobes))
    for i in range(6):
        a = math.tau*i/6+.5
        leaves.append(ball(f"low{i}", [math.sin(a)*.040, .098, math.cos(a)*.040], [.022, .010, .075], lf2, rotate=[-12, round(math.degrees(a), 1), 0]))
    leaves.append(ball("crown", [0, .092, 0], [.05, .022, .05], lf2))
    write("garden/venus_flytrap", "Venus flytrap in a terracotta pot: broad leaf stalks carrying open two-lobed traps with red insides and a fringe of teeth.",
          [L("Terracotta", pots, .85), L("Soil", earth, .95), L("Leaf", leaves+traps, .55)], "venus_flytrap", ["fly trap", "carnivorous plant", "flytrap", "plant"], ["home", "garden"],
          {"Terracotta": M("terracotta"), "Soil": M("soil"), "Leaf": M("plant")}, mount="surface")

@asset
def water_slide():
    red, ye, bl, gr, st, st2, pool_c, con = "#e0453c", "#f6c22c", "#2f86d6", "#4fb060", "#aab2ba", "#7f8993", "#4ab4e6", "#d8cdb4"
    TX, TZ, H = .55, -1.3, 3.4
    def T(x, y, z): return (TX+x, y, TZ+z)
    mir = lambda n, kids, m: grp(n, [grp(n+"_m", kids, mirror=m)], at=[TX, 0, TZ])
    steel = [mir("legs", [rod("l", (.72, .1, .72), (.62, H+1.15, .62), .065, st)], "xz"),
             box("deck", [TX, H, TZ], [1.55, .12, 1.55], st2, round=.1)]
    for y0, y1 in ((.35, 1.85), (1.85, 3.3)):
        a0, a1 = .71, .65
        steel += [mir("brace_fb", [rod("a", (-a0, y0, a0), (a1, y1, a1), .03, st2), rod("b", (a0, y0, a0), (-a1, y1, a1), .03, st2)], "z"),
                  mir("brace_side", [rod("a", (a0, y0, -a0), (a1, y1, a1), .03, st2), rod("b", (a0, y0, a0), (a1, y1, -a1), .03, st2)], "x"),
                  mir("ring_fb", [rod("r", (-a1, y1, a1), (a1, y1, a1), .04, st)], "z"), mir("ring_s", [rod("r", (a1, y1, -a1), (a1, y1, a1), .04, st)], "x")]
    steel += [grp("rail_back", [rod("r", (-.66, H+.65, -.66), (.66, H+.65, -.66), .035, st), rod("p", (0, H, -.68), (0, H+.65, -.66), .03, st)], at=[TX, 0, TZ])]
    # stairs on the +x side of the tower, climbing from the front
    x0 = TX+1.05
    stair = []
    n = 14
    for i in range(n):
        y = (i+1)*H/n; z = TZ+1.95-(i+.5)*2.3/n
        stair.append(box(f"step{i}", [x0, y-.03, z], [.62, .06, .20], st2))
    for sx in (-.32, .32):
        stair += [rod(f"string{sx}", (x0+sx, .02, TZ+1.98), (x0+sx, H, TZ-.34), .045, st), rod(f"hand{sx}", (x0+sx, .85, TZ+1.95), (x0+sx, H+.85, TZ-.34), .035, st),
                  rod(f"post{sx}a", (x0+sx, .05, TZ+1.95), (x0+sx, .87, TZ+1.95), .035, st), rod(f"post{sx}b", (x0+sx, H/2, TZ+.80), (x0+sx, H/2+.87, TZ+.80), .03, st), rod(f"post{sx}c", (x0+sx, H, TZ-.34), (x0+sx, H+.87, TZ-.34), .035, st)]
    stair += [box("landing", [TX+.95, H-.02, TZ-.45], [.90, .10, .62], st2, round=.1)]
    roof = [box("cap", [TX, H+1.45, TZ], [1.56, .62, 1.56], red, cone=.95),
            box("eave", [TX, H+1.13, TZ], [1.62, .08, 1.62], ye, round=.3), ball("finial", [TX, H+1.80, TZ], .16, ye)]
    slides, supports = [], []
    def slide(n, pts, cols, r=.34):
        from he01 import curve
        line = curve([list(p) for p in pts], 9); step = 8
        for k in range(len(pts)-1):
            i = k*step
            slides.append(spl(f"{n}{k}", [(*line[i+j], r) for j in (0, 3, 5, 8)], cols[k % len(cols)]))
        d = np.array(pts[0])-np.array(pts[1]); d /= np.linalg.norm(d)
        e = np.array(pts[-1])-np.array(pts[-2]); e /= np.linalg.norm(e)
        for nm, p, u in (("in", np.array(pts[0]), d), ("out", np.array(pts[-1]), e)):
            slides.append(grp(f"{n}_{nm}", [rod("lip", p-u*.06, p+u*.16, r+.04, cols[0 if nm == "in" else (len(pts)-2) % len(cols)], round=.15), rod("mouth", p-u*.45, p+u*.45, r-.08, "#25506e", mode="sub")]))
    A = [T(-.65, H+.28, .15), T(-1.55, H-.15, .25), T(-2.55, H-.85, .75), T(-2.55, H-1.45, 1.9), T(-1.55, H-1.95, 2.45), T(-.85, H-2.55, 2.4), T(-.75, .62, 3.15)]
    B = [T(.0, H+.28, .75), T(.0, H-.20, 1.45), T(.45, H-.85, 2.15), T(1.25, H-1.35, 2.45), T(1.50, H-1.90, 3.05), T(.75, H-2.55, 3.45), T(.25, .55, 3.75)]
    slide("a", A, [red, ye])
    slide("b", B, [bl, ye, bl, gr])
    for i, p in enumerate((A[2], A[3], A[4], B[2], B[3], B[4])):
        supports.append(rod(f"sup{i}", (p[0], .05, p[2]), (p[0], p[1]-.28, p[2]), .06, st2))
        supports.append(cyl(f"sfoot{i}", [p[0], .10, p[2]], .14, .06, st2, round=.2))
    PX, PZ = -.45, 2.35
    pool = [box("rim", [PX, .25, PZ], [3.3, .50, 2.2], pool_c, round=.25), box("bowl", [PX, .42, PZ], [2.95, .52, 1.85], "#bfe9f7", mode="sub", round=.25),
            box("lip", [PX, .50, PZ], [3.4, .09, 2.3], bl, round=.8) if False else grp("lip", [box("o", [0, 0, 0], [3.4, .10, 2.3], bl, round=.5), box("i", [0, 0, 0], [2.95, .4, 1.85], bl, mode="sub", round=.25)], at=[PX, .50, PZ])]
    base = [box("pad", [TX+.25, .035, TZ+.45], [2.9, .07, 3.3], con, round=.1)]
    write("garden/water_slide", "Water park slide: a braced steel tower with stairs, deck and pointed roof, two winding open chutes in banded colours on posts, and a shallow pool.",
          [L("Steel", steel+stair+supports, .45, .6), L("Plastic_roof", roof, .4), L("Plastic", slides, .3), L("Plastic_pool", pool, .4), L("Concrete", base, .85)],
          "water_slide", ["waterslide", "water park", "pool slide", "slide"], ["garden", "festival", "bath"],
          {"Steel": M("steel", finish=["painted"], hollow=True), "Plastic_roof": M("plastic", hollow=True), "Plastic": M("plastic", hollow=True), "Plastic_pool": M("plastic", hollow=True), "Concrete": M("concrete")},
          sockets={"pool": {"for": "water", "at": [PX, .40, PZ], "size": 1.8}, "top": {"for": "water", "at": [TX-.7, H+.45, TZ+.15], "dir": [-1, 0, 0], "size": .2}})

if __name__ == "__main__":
    for n in sys.argv[1:] or A: A[n](); print("wrote", n)
