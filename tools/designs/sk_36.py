"""Batch 36, scifi_kitbash containers. Usage: python tools/designs/sk_36.py [type ...]  (writes the next candidate of each).
Standing things: base on y = 0; the saddle pack mounts with its flat back on z = 0. Raised / sunk panels are cut with
grown / shrunk copies of the body (FORM RULE 17)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, lathe, ball, grp, lin, rad, L
from scifi_kit import *
from panel_lines import follow

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/containers"
K = 2-2**.5   # how much a 45 degree chamfer widens per unit of offset


def cut(n, at, size, c=HULL, **k): return box(n, at, size, c, mode="sub", **k)
def rb(n, at, size, r, c, **k): return box(n, at, size, c, round=min(1, r/(min(size)/2)), **k)
def lines(n, *kids, d=.012, v=True): return {"name": n, "at": [0, 0, 0], "mode": "seam", "chamfer": v, "blend": d, "color": DARK, "children": list(kids)}
def raised(n, shell, panel, **k): return grp(n, [grp("shell", shell), grp("panel", panel, mode="intersect", blend=.005)], **k)
def sunk(n, shrunk, panel): return grp(n, [grp("panel", panel), grp("floor", shrunk, mode="sub")], mode="sub", blend=.005)
def cable(n, pts, r, c=RUBBER): return {"name": n, "points": [[*p, r] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0}
def face(n, pts, inside, **k):
    k.setdefault("c", DARK); return follow(n, pts, inside=inside, **k)
def turns(n, count, kids, **k): return grp(n, [grp("one", kids, repeat=rad(count, 0, "y"))], **k)


def chbox(n, at, size, c, v=0, tx=0, tz=0, bot=False, h=0, soft=.012, **k):
    """Box with 45 degree chamfers: v on the upright edges, tx / tz on the top edges at +-x / +-z (bot: the bottom ones too). h offsets every face."""
    a, b, d = [s/2+h for s in size]
    kids = [box("block", [0, 0, 0], [2*a, 2*b, 2*d], c)]
    m = .5/2**.5
    if v:
        e = (v+h*K)/2; kids.append(cut("v", [a-e+m, 0, d-e+m], [1, 2*b+1, 1], c, rotate=[0, 45, 0], mirror="xz", blend=soft))
    if tx:
        e = (tx+h*K)/2; kids.append(cut("tx", [a-e+m, b-e+m, 0], [1, 1, 2*d+1], c, rotate=[0, 0, 45], mirror="xy" if bot else "x", blend=soft))
    if tz:
        e = (tz+h*K)/2; kids.append(cut("tz", [0, b-e+m, d-e+m], [2*a+1, 1, 1], c, rotate=[45, 0, 0], mirror="yz" if bot else "z", blend=soft))
    return grp(n, kids, at=at, **k)


def buckle(n, at, w=.075, h=.055, **k):
    return grp(n, [box("frame", [0, 0, 0], [w, h, .022], STEEL, round=.35), cut("slot", [0, .006, .012], [w*.6, h*.3, .016], DARK),
                   box("tongue", [0, -h*.32, .008], [w*.3, h*.45, .018], FRAME, round=.3)], at=at, **k)


# ---- soft bags: a rounded core, swollen lobes blended on, straps pressed into channels cut back to the core ----
def bag_kit():
    def core(h=0): return rb("core", [0, .17, 0], [.68+2*h, .30+2*h, .29+2*h], .085+h, HULL_D)
    def slab(n, w, c, **k): return box(n, [.175, .2, 0], [w, .6, .6], c, mirror="x", **k)
    flat = box("floor", [0, .4, 0], [2, .8, 2], HULL_D, mode="intersect")
    body = grp("fabric", [core(),
                          ball("belly", [0, .185, 0], [.40, .32, .37], HULL_D, blend=.05),
                          ball("end", [.285, .165, 0], [.17, .27, .32], HULL_D, mirror="x", blend=.045),
                          grp("channel", [slab("w", .062, HULL_D), grp("keep", [core(.002)], mode="sub")], mode="sub", blend=.012),
                          lines("zip", box("lid", [0, .42, 0], [1.2, .34, 1], DARK, round=0), d=.009),
                          flat])
    straps = grp("straps", [core(.012), slab("s", .046, RUBBER, mode="intersect", blend=.004), flat])
    for s in straps["children"][0:1]: s["color"] = RUBBER
    front = grp("pocket", [rb("bag", [0, .12, .165], [.25, .17, .085], .032, HULL), ball("swell", [0, .105, .175], [.22, .14, .09], HULL, blend=.03),
                           rb("flap", [0, .180, .170], [.27, .075, .095], .024, HULL_L, blend=.004),
                           box("tab", [0, .137, .217], [.045, .07, .016], RUBBER, round=.4)])
    ends = grp("end_pockets", [rb("bag", [.358, .13, 0], [.075, .17, .21], .03, HULL), rb("flap", [.362, .19, 0], [.085, .065, .225], .022, HULL_L, blend=.004)], mirror="x")
    handle = [cable("grip", [[-.175, .315, 0], [-.12, .385, 0], [0, .40, 0], [.12, .385, 0], [.175, .315, 0]], .022),
              rb("sleeve", [0, .398, 0], [.15, .052, .062], .024, RUBBER)]
    metal = [buckle("buckle", [.175, .20, .165], mirror="x"), buckle("tab_clip", [0, .125, .226], .05, .035)]
    return ("Kit bag, base on y=0. Swollen canvas body with a lid zip line, two straps pressed into it that carry the handle, buckles, "
            "a front pocket and a pocket on each end.",
            [L("Hull", [body, front, ends], .9), L("Rubber", [straps, *handle], .8), L("Metal", metal, .4, .8)])


def bag_saddle():
    def core(h=0, c=HULL_D): return rb("core", [0, 0, .09], [.43+2*h, .54+2*h, .22+2*h], .07+h, c)
    back = box("back_face", [0, 0, 1], [2, 2, 2], HULL_D, mode="intersect")
    def channel(h): return grp("channel", [box("w", [.115, 0, .3], [.064, .8, .5], HULL_D, mirror="x"), grp("keep", [core(h)], mode="sub")], mode="sub", blend=.01)
    flap_cut = [rb("low", [0, .24, .1], [.52, .34, .7], .06, HULL)]
    body = grp("fabric", [core(), ball("belly", [0, -.10, .165], [.41, .32, .17], HULL_D, blend=.05), channel(.002), back])
    flap = grp("flap", [grp("skin", [core(.016, HULL), ball("swell", [0, .15, .175], [.34, .24, .12], HULL, blend=.04)]),
                        grp("cut", flap_cut, mode="intersect", blend=.006), channel(.02), back], blend=.004)
    def strap(h): return grp("straps", [core(h, RUBBER), box("s", [.115, 0, .3], [.046, .8, .9], RUBBER, mirror="x", mode="intersect", blend=.004),
                                        grp("front", [box("f", [0, 0, .6], [1, 1, 1], RUBBER)], mode="intersect")])
    straps = [strap(.014), grp("over_flap", [core(.027, RUBBER), box("s", [.115, .26, .3], [.046, .36, .9], RUBBER, mirror="x", mode="intersect", blend=.004),
                                              box("f", [0, 0, .6], [1, 1, 1], RUBBER, mode="intersect")])]
    pockets = grp("side_pockets", [rb("bag", [.235, -.10, .10], [.09, .24, .17], .035, HULL), ball("swell", [.245, -.12, .10], [.09, .2, .16], HULL, blend=.03),
                                   rb("flap", [.242, -.005, .10], [.10, .085, .185], .028, HULL_L, blend=.004),
                                   box("tab", [.294, -.055, .10], [.014, .08, .045], RUBBER, round=.4)], mirror="x")
    handle = [cable("loop", [[-.075, .265, .07], [-.05, .325, .07], [.05, .325, .07], [.075, .265, .07]], .017)]
    mount = [box("rail", [0, .17, .008], [.34, .045, .016], FRAME, round=.2), box("rail_low", [0, -.19, .008], [.34, .045, .016], FRAME, round=.2)]
    metal = [buckle("buckle", [.115, .02, .238], .068, .06, mirror="x"), buckle("low_clip", [.115, -.15, .236], .06, .03, mirror="x")]
    return ("Saddle pack, flat back on z=0. Tall canvas pack with a front flap, two straps pressed into it and buckled, a pocket on each side "
            "and a grab loop on top.",
            [L("Hull", [body, flap, pockets], .9), L("Frame", mount, .7), L("Rubber", straps+handle, .8), L("Metal", metal, .4, .8)])


# ---- cabinet ----
def octa(n, at, size, c, ch, **k):
    """Plate facing x, its corners and the edges of its outer face cut at 45 degrees like the cabinet shell's."""
    a, b, d = [v/2 for v in size]; e = ch*2**.5
    return grp(n, [box("plate", [0, 0, 0], size, c), cut("corners", [0, b, d], [.3, e, e], c, rotate=[45, 0, 0], mirror="yz"),
                   cut("edge_y", [a, b, 0], [.012, .012, 1], c, rotate=[0, 0, 45], mirror="y"),
                   cut("edge_z", [a, 0, d], [.012, 1, .012], c, rotate=[0, 45, 0], mirror="z")], at=at, **k)


def cabinet_two_door():
    def body(h=0, c=HULL): return chbox("shell", [0, .58, 0], [.84, 1.04, .62], c, v=.05, tx=.09, tz=.05, h=h)
    # one cover over the right shoulder: its outline is where this clipped prism's skin crosses the shell
    cover = grp("cover", [box("prism", [.14, 1.105, 0], [.72, .30, .36], DARK),
                          cut("top_corner", [-.195-.0707, 1.105, .155+.0707], [.3, .6, .2], DARK, rotate=[0, -45, 0], mirror="z"),
                          cut("side_corner", [.3, .98-.0707, .155+.0707], [1.0, .2, .3], DARK, rotate=[135, 0, 0], mirror="z")])
    main = grp("body", [body(), lines("cover_line", cover, d=.018, v=False),
                        *[octa(f"pad{i}", [.42, y, z], [.028, .15, .15], FRAME, .035, mode="sub") for i, (y, z) in enumerate(((.18, -.16), (.50, .16)))],
                        cut("opening", [0, .555, .32], [.73, .87, .05], FRAME, blend=.004),
                        cut("vent_pocket", [.43, .80, 0], [.05, .22, .36], FRAME, blend=.008),
                        lines("back_line", face("back", [(-.37, .06, -.31), (.37, .06, -.31), (.37, 1.05, -.31), (-.37, 1.05, -.31)], (0, .5, 0),
                                                margin=[.07, .07, .09, .07], corner=.06, cut=[2], tabs=[(3, .55, .18, .03)], t=.06), d=.012),
                        lines("left_line", face("side", [(-.42, .06, -.26), (-.42, .06, .26), (-.42, 1.01, .26), (-.42, 1.01, -.26)], (0, .5, 0),
                                                margin=.065, corner=.05, open=[0], t=.06), d=.012)])
    doors = grp("doors", [rb("leaf", [.183, .555, .30], [.354, .85, .04], .008, HULL_L),
                          cut("pull_pocket", [.07, .57, .32], [.07, .19, .045], DARK, blend=.004),
                          lines("leaf_line", face("leaf", [(.006, .13, .32), (.36, .13, .32), (.36, .98, .32), (.006, .98, .32)], (.18, .5, 0),
                                                  margin=[.05, .045, .05, .13], corner=.025, cut=[1], t=.03), d=.007)], mirror="x")
    brace = grp("brace", [grp("bar", [box("flat", [0, 0, 0], [.03, .065, .45], FRAME), cut("edges", [.015, .0325, 0], [.012, .012, .8], FRAME, rotate=[0, 0, 45], mirror="y")],
                              at=[.423, .34, 0], rotate=[-45, 0, 0]),
                          octa("foot", [.421, .18, -.16], [.042, .11, .11], FRAME, .028),
                          octa("head", [.421, .50, .16], [.042, .11, .11], FRAME, .028)])
    feet = [box("skid", [.31, .035, 0], [.13, .07, .56], FRAME, round=.2, mirror="x")]
    vent = louvres("vent", .34, .20, 5, d=.035, c=HULL_D, at=(0, 0, 0))
    vent = grp("vent_side", [vent], at=[.405, .80, 0], rotate=[0, 90, 0])
    metal = [grp("hinges", [cyl("knuckle", [.372, .31, .332], .022, .11, STEEL, round=.25), box("strap", [.335, .31, .322], [.07, .075, .014], STEEL, round=.2)],
                 repeat=lin(1, 2, 1, 0, .49, 0))]
    metal = [grp("hinge_pair", metal, mirror="x"),
             grp("pulls", [cyl("grip", [.07, .57, .315], .013, .16, ACCENT, round=.4)], mirror="x"),
             grp("door_bolts", [cyl("nut", [.30, .16, .322], .014, .014, STEEL, axis="z", round=.3)], mirror="x")]
    return ("Two-door equipment cabinet, base on y=0. Cast shell with chamfered shoulders and a sunk top panel that runs over the right shoulder; "
            "two hinged leaves in a recessed opening with pulls in pockets, a louvred vent and a 45 degree brace on the right side, skids.",
            [L("Hull", [main, doors], .55, .3), L("Frame", [brace, *feet, vent], .7, .3), L("Metal", metal, .4, .8)])


# ---- glass canister ----
def canister_glass():
    def cap(n, y0, y1, flip):
        h = y1-y0; mid = (y0+y1)/2
        o = [[.155, -h/2], [.172, -h/2+.018], [.172, h/2-.03], [.150, h/2]]
        if flip: o = [[r, -y] for r, y in o][::-1]
        return grp(n, [lathe("drum", [0, mid, 0], o, HULL), turns("lobes", 6, [rb("lobe", [0, mid, .166], [.085, h+.006, .036], .008, HULL_L, blend=.008)]),
                       turns("pockets", 6, [box("pocket", [0, mid, .185], [.07, h*.36, .03], DARK)], rotate=[0, 30, 0], mode="sub", blend=.004),
                       lines("ring_line", cyl("ring", [0, mid+flip*.0+(h*.62 if not flip else -h*.62), 0], .4, h*.6, DARK), d=.006)])
    bottom = cap("bottom_cap", 0, .13, False)
    top = cap("top_cap", .49, .60, True)
    lid = grp("lid", [cyl("disc", [0, .612, 0], .125, .028, HULL_L, round=.2), cyl("dish", [0, .635, 0], .09, .03, HULL_L, mode="sub", blend=.004),
                      cyl("boss", [0, .622, 0], .055, .022, HULL, round=.3)])
    seats = grp("seats", [ring_("low", .125, .15, .142, .118), ring_("high", .47, .495, .142, .118)])
    glass = grp("glass", [cyl("out", [0, .31, 0], .133, .34, GLASS), cyl("in", [0, .31, 0], .122, .5, GLASS, mode="sub"),
                          box("open", [.245, .31, .245], [.6, 1, .6], GLASS, rotate=[0, 45, 0], mode="sub")])
    holder = grp("holder", [cyl("foot", [0, .145, 0], .085, .04, FRAME, round=.2), cyl("stem", [0, .20, 0], .022, .10, STEEL),
                            cyl("cup", [0, .255, 0], .05, .035, STEEL, round=.25), cyl("cup_bore", [0, .28, 0], .034, .04, DARK, mode="sub"),
                            cyl("hood", [0, .465, 0], .075, .07, FRAME, round=.2), cyl("nozzle", [0, .40, 0], .028, .06, STEEL, round=.2),
                            ball("specimen", [0, .29, 0], [.06, .075, .06], BRONZE)])
    rods = [grp("tie_rods", [cyl("rod", [.156, .31, 0], .011, .38, STEEL), cyl("nut", [.156, .14, 0], .018, .02, STEEL, round=.2)], rotate=[0, -15, 0]),
            grp("tie_rod_b", [cyl("rod", [0, .31, .156], .011, .38, STEEL), cyl("nut", [0, .14, .156], .018, .02, STEEL, round=.2)], rotate=[0, -15, 0]),
            grp("tie_rod_c", [cyl("rod", [-.11, .31, -.11], .011, .38, STEEL)])]
    return ("Specimen canister, base on y=0. Two heavy six-lobed caps joined by three tie rods, a glass tube between them drawn open toward the front "
            "so the specimen holder inside reads; dished lid.",
            [L("Hull", [bottom, top, lid], .5, .4), L("Frame", [seats], .6, .4), L("Metal", [holder, *rods], .35, .8), L("Glass", [glass], .1, .1)])


def ring_(n, y0, y1, ro, ri): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, FRAME, round=.1), cyl("i", [0, (y0+y1)/2, 0], ri, .2, FRAME, mode="sub")])


# ---- cases ----
def case_tool():
    def body(h=0, c=HULL): return chbox("shell", [0, .18, 0], [.62, .32, .34], c, v=.045, tx=.055, tz=.055, h=h)
    lid_panel = [face("top", [(-.26, .34, -.115), (.26, .34, -.115), (.26, .34, .115), (-.26, .34, .115)], (0, .2, 0), margin=.028, corner=.02, cut=[0, 2], t=.08, c=HULL)]
    main = grp("body", [body(), sunk("lid_recess", [body(-.010)], lid_panel),
                        lines("parting", box("lid_low", [0, .06, 0], [1.2, .40, .8], DARK), d=.009),
                        lines("end_line", face("end", [(.31, .02, -.125), (.31, .02, .125), (.31, .235, .125), (.31, .235, -.125)], (0, .15, 0),
                                               margin=.03, corner=.025, open=[0], t=.04), d=.007)])
    main["children"][3]["children"].append(dict(main["children"][3]["children"][0], name="side_l", at=[-.31, main["children"][3]["children"][0]["at"][1], 0], rotate=[0, -90, 0]))
    ribs = grp("ribs", [body(.012, HULL_L), box("s", [.20, .2, 0], [.05, .6, .6], HULL_L, mirror="x", mode="intersect", blend=.004)])
    guards = grp("corner_guards", [body(.014, FRAME), grp("keep", [box("k", [.31, .02, .17], [.11, .13, .11], FRAME, round=.1, mirror="xz")], mode="intersect", blend=.005)])
    feet = [box("foot", [.23, .012, .11], [.09, .024, .07], RUBBER, round=.3, mirror="xz")]
    handle = [box("plate", [0, .345, 0], [.28, .016, .07], FRAME, round=.3), box("post", [.10, .385, 0], [.04, .085, .04], FRAME, round=.25, mirror="x"),
              cyl("grip", [0, .425, 0], .027, .24, ACCENT, axis="x", round=.4)]
    latches = grp("latches", [box("keeper", [.20, .275, .188], [.065, .045, .022], STEEL, round=.2), box("lever", [.20, .215, .192], [.055, .10, .022], STEEL, round=.3),
                              cyl("pin", [.20, .172, .19], .012, .078, FRAME, axis="x")], mirror="x")
    front = [box("bracket", [.075, .12, .178], [.028, .045, .03], STEEL, round=.2, mirror="x"), cable("front_pull", [[-.075, .12, .19], [-.06, .085, .215], [.06, .085, .215], [.075, .12, .19]], .011, STEEL)]
    hinges = [cyl("hinge", [.17, .26, -.18], .018, .09, STEEL, axis="x", round=.2, mirror="x")]
    return ("Tool case, base on y=0. Chamfered one-piece shell with a parting groove, sunk lid panel, two ribs running over the lid that carry the latches, "
            "corner guards, top handle, folding front pull, rear hinges.",
            [L("Hull", [main, ribs], .55, .3), L("Frame", [guards, *handle[:2]], .65, .3), L("Rubber", feet, .9), L("Metal", [latches, *front, *hinges], .4, .8), L("Accent", handle[2:], .6)])


def case_transit():
    def body(h=0, c=HULL): return chbox("shell", [0, .27, 0], [.78, .50, .56], c, v=.07, tx=.03, tz=.03, h=h)
    def lid(h=0, c=HULL): return chbox("lid", [0, .575, 0], [.80, .13, .58], c, v=.075, tx=.05, tz=.05, h=h)
    front = [face("front", [(-.21, .07, .28), (.21, .07, .28), (.21, .47, .28), (-.21, .47, .28)], (0, .2, 0), margin=[.025, .04, .06, .04], corner=.03, cut=[0], t=.07, c=HULL_L),
             box("over", [.20, .16, .27], [.22, .10, .12], HULL_L)]
    main = grp("body", [body(), lines("end_line", face("end", [(.39, .02, -.21), (.39, .02, .21), (.39, .52, .21), (.39, .52, -.21)], (0, .2, 0),
                                                       margin=[.075, .045, 0, .045], corner=.035, cut=[0], open=[2], t=.05), d=.018, v=False)])
    main["children"][1]["children"].append(dict(main["children"][1]["children"][0], name="end_l", at=[-.39, main["children"][1]["children"][0]["at"][1], 0], rotate=[0, -90, 0]))
    top = grp("lid_shell", [lid(), grp("ribs", [lid(.016), box("s", [0, .6, .11], [1, .3, .065], HULL, mirror="z", mode="intersect")], blend=.008)])
    pad = raised("front_pad", [body(.012, HULL_L)], front)
    straps = grp("straps", [grp("low", [body(.022, FRAME), box("s", [.265, .3, 0], [.065, .8, .8], FRAME, mirror="x", mode="intersect", blend=.004)]),
                            grp("top", [lid(.03, FRAME), box("s", [.265, .6, 0], [.065, .3, .8], FRAME, mirror="x", mode="intersect", blend=.004)])])
    feet = [box("skid", [.27, .02, 0], [.12, .045, .50], RUBBER, round=.2, mirror="x")]
    latches = grp("latches", [box("keeper", [.265, .545, .32], [.075, .045, .03], STEEL, round=.2), box("lever", [.265, .48, .322], [.062, .11, .024], STEEL, round=.3),
                              cyl("pin", [.265, .432, .315], .013, .09, DARK, axis="x")], mirror="x")
    handles = grp("side_handles", [box("plate", [.397, .33, 0], [.02, .16, .25], FRAME, round=.3), box("ear", [.425, .33, .095], [.05, .06, .035], FRAME, round=.25, mirror="z")], mirror="x")
    grips = [cyl("grip", [.45, .33, 0], .022, .22, ACCENT, axis="z", round=.4, mirror="x")]
    hinges = [cyl("hinge", [.14, .505, -.295], .022, .11, STEEL, axis="x", round=.2, mirror="x")]
    return ("Transit case, base on y=0. Deep shell and a ribbed lid, two straps hooped over lid and body with latches on them, side handles, "
            "a raised front pad that runs off to one side, skids.",
            [L("Hull", [main, top, pad], .55, .3), L("Frame", [straps, handles], .65, .3), L("Rubber", feet, .9), L("Metal", [latches, *hinges], .4, .8), L("Accent", grips, .6)])


# ---- radiation cask: octagon, four buttress posts, clamped lid ----
def cask_radiation():
    a = .31; v = a*K; flat = a-v
    def body(h=0, c=HULL): return chbox("shell", [0, .48, 0], [2*a, .76, 2*a], c, v=v, tx=.06, tz=.06, bot=True, h=h)
    def pts(n):   # the upright face toward n (+x, -x, -z)
        y0, y1 = .16, .80
        return {"x": [(a, y0, -flat), (a, y0, flat), (a, y1, flat), (a, y1, -flat)], "-x": [(-a, y0, -flat), (-a, y0, flat), (-a, y1, flat), (-a, y1, -flat)],
                "z": [(-flat, y0, -a), (flat, y0, -a), (flat, y1, -a), (-flat, y1, -a)]}[n]
    panels = [face(f"panel{n}", pts(n), (0, .4, 0), margin=[.07, .032, .07, .032], cut=[0, 2], corner=.03, t=.028, c=HULL_D, mode="sub") for n in ("x", "-x")]
    main = grp("body", [body(), *panels])
    hatch = grp("hatch", [chbox("plate", [0, .47, a], [.20, .38, .05], HULL_L, soft=.004),
                          cut("c", [.10, .66, a], [.085, .085, .2], HULL_L, rotate=[0, 0, 45], mirror="x")])
    hatch["children"] = [face("plate", [(-.10, .28, a+.008), (.10, .28, a+.008), (.10, .68, a+.008), (-.10, .68, a+.008)], (0, .4, 0), margin=0, corner=.02, cut=[2], t=.035, c=HULL_L)]
    d = (2*a-v)/2
    posts = turns("posts", 4, [grp("post", [box("rib", [0, .48, .005], [.11, .80, .08], FRAME, round=.15), box("foot", [0, .06, .025], [.15, .12, .12], FRAME, round=.1, blend=.015),
                                            box("shoulder", [0, .86, .015], [.14, .09, .09], FRAME, round=.12, blend=.012),
                                            cut("slot", [0, .48, .06], [.045, .46, .05], DARK, blend=.005)], at=[d, 0, d], rotate=[0, 45, 0])])
    base = chbox("base", [0, .07, 0], [2*a-.04, .10, 2*a-.04], FRAME, v=v)
    neck = chbox("neck", [0, .885, 0], [.50, .05, .50], DARK, v=.25*K)
    def lid(h=0, c=HULL_L): return chbox("lid", [0, .955, 0], [.60, .11, .60], c, v=.30*K, tx=.035, tz=.035, h=h)
    top = grp("lid_cast", [lid(), cyl("boss", [0, 1.025, 0], .19, .05, HULL_L, round=.15, blend=.012), cyl("dish", [0, 1.06, 0], .145, .05, HULL_L, mode="sub", blend=.005),
                           cyl("plug", [0, 1.035, 0], .085, .045, HULL, round=.25)])
    clamps = turns("clamps", 4, [grp("clamp", [box("jaw", [0, .965, .305], [.11, .14, .05], FRAME, round=.2), box("lip", [0, 1.02, .275], [.11, .03, .08], FRAME, round=.3, blend=.008),
                                               cyl("screw", [0, .93, .335], .025, .03, STEEL, axis="z", round=.25)])])
    lug = [grp("lugs", [cyl("eye", [.13, 1.065, 0], .045, .03, STEEL, axis="x", round=.2), cyl("hole", [.13, 1.075, 0], .02, .1, DARK, axis="x", mode="sub")], mirror="x")]
    nuts = [turns("lid_nuts", 8, [cyl("nut", [0, 1.015, .235], .018, .022, STEEL, round=.25)], rotate=[0, 22.5, 0]),
            grp("hatch_bolts", [cyl("nut", [.065, .34, a+.03], .018, .022, STEEL, axis="z", round=.3)], mirror="x")]
    return ("Radiation cask, base on y=0. Octagonal cast shield body between four slotted buttress posts with feet, a heavy stepped lid held by four "
            "screw clamps, lifting eyes, a bolted inspection hatch on the front.",
            [L("Hull", [main, hatch, top], .5, .5), L("Frame", [posts, base, neck, clamps], .6, .5), L("Metal", lug+nuts, .4, .8)])


# ---- cube crate ----
def crate_cube():
    H = .50   # half size; frame members reach it, the panels sit back
    def side(n, **k):
        """One face's X brace, toward +z, centred on the cube centre."""
        return grp(n, [box("diag", [0, 0, H-.045], [.095, 1.10, .04], HULL, rotate=[0, 0, 45], round=.15),
                       box("diag_b", [0, 0, H-.045], [.095, 1.10, .04], HULL, rotate=[0, 0, -45], round=.15),
                       box("hub", [0, 0, H-.038], [.23, .23, .045], HULL, round=.1, blend=.02),
                       box("clip", [0, 0, H-.1], [.86, .86, .3], HULL, mode="intersect"),
                       cut("boss_well", [0, 0, H], [.09, .09, .05], DARK, rotate=[0, 0, 45], blend=.004)], **k)
    core = grp("panels", [box("core", [0, 0, 0], [2*H-.12]*3, HULL_D, round=.03)])
    frame = grp("frame", [box("post", [H-.055, 0, H-.055], [.11, 2*H-.08, .11], HULL, round=.2, mirror="xz"),
                          box("rail_x", [0, H-.055, H-.055], [2*H-.08, .11, .11], HULL, round=.2, mirror="yz", blend=.012),
                          box("rail_z", [H-.055, H-.055, 0], [.11, .11, 2*H-.08], HULL, round=.2, mirror="xy", blend=.012),
                          box("chamf", [H, H, 0], [.055, .055, 2], HULL, rotate=[0, 0, 45], mode="sub", mirror="xy", blend=.006),
                          box("chamf_v", [H, 0, H], [.055, 2, .055], HULL, rotate=[0, 45, 0], mode="sub", mirror="xz", blend=.006)])
    cast = grp("castings", [grp("c", [box("block", [H-.07, H-.07, H-.07], [.17, .17, .17], HULL_L, round=.3),
                                      cut("eye_x", [H+.02, H-.07, H-.07], [.07, .055, .055], DARK, round=.3),
                                      cut("eye_z", [H-.07, H-.07, H+.02], [.055, .055, .07], DARK, round=.3),
                                      cut("eye_y", [H-.07, H+.02, H-.07], [.055, .07, .055], DARK, round=.3)], mirror="xyz")])
    sides = turns("x_braces", 4, [side("side")])
    lids = grp("top_brace", [side("up", rotate=[-90, 0, 0])])
    bolts = turns("hub_bolts", 4, [grp("b", [cyl("nut", [.065, .065, H-.012], .016, .02, STEEL, axis="z", round=.3)], mirror="xy")])
    boss = turns("bosses", 4, [cyl("pin", [0, 0, H-.035], .026, .03, STEEL, axis="z", round=.3)])
    skid = [box("skid", [.33, -H-.02, 0], [.14, .05, .78], RUBBER, round=.2, mirror="x")]
    lift = [grp("g", [core, frame, cast, sides, lids, bolts, boss, *skid], at=[0, H+.045, 0])]
    return ("Reinforced cube crate, base on y=0. Edge beams and posts around recessed panels, eight corner castings with lashing eyes, a 45 degree "
            "X brace with a gusset hub on the sides and top, two skids.",
            [L("Hull", [grp("g", [core, frame, cast], at=[0, H+.045, 0])], .55, .4), L("Frame", [grp("g", [sides, lids], at=[0, H+.045, 0])], .65, .4),
             L("Metal", [grp("g", [bolts, boss], at=[0, H+.045, 0])], .4, .8), L("Rubber", [grp("g", skid, at=[0, H+.045, 0])], .9)])


# ---- drum ----
def drum_hazard():
    def barrel(h=0, c=HULL): return cyl("barrel", [0, .45, 0], .235+h, .66, c)
    def turned(n, prof, c, **k): mid = (prof[0][1]+prof[-1][1])/2; return lathe(n, [0, mid, 0], [[r, y-mid] for r, y in prof], c, **k)
    cover = [box("win", [0, .45, .25], [.21, .25, .2], HULL_L), cut("c", [.105, .575, .25], [.075, .075, .4], HULL_L, rotate=[0, 0, 45], mirror="x")]
    body = grp("body", [barrel(), turned("hoop_lo", [[.232, .295], [.256, .315], [.256, .335], [.232, .355]], HULL, blend=.008),
                        turned("hoop_hi", [[.232, .605], [.256, .625], [.256, .645], [.232, .665]], HULL, blend=.008),
                        lines("skin_joint", box("strip", [-.3, .48, .0], [.3, .25, .24], DARK, round=.3), d=.008)])
    pad = raised("cover", [barrel(.014, HULL_L)], cover)
    def end(n, y0, y1):
        mid = (y0+y1)/2
        return grp(n, [cyl("disc", [0, mid, 0], .262, y1-y0, FRAME, round=.12), turns("lugs", 6, [rb("lug", [0, mid, .258], [.13, y1-y0+.012, .055], .014, FRAME, blend=.012)]),
                       turns("gaps", 6, [box("gap", [0, mid, .272], [.09, (y1-y0)*.34, .04], DARK)], rotate=[0, 30, 0], mode="sub", blend=.004)])
    ends = [end("bottom_cap", 0, .12), end("top_cap", .78, .90)]
    ends[1]["children"].append(cyl("well", [0, .91, 0], .19, .08, DARK, mode="sub", blend=.006))
    lid = grp("lid", [cyl("plate", [0, .875, 0], .165, .035, HULL_L, round=.2), cyl("bung", [.07, .897, -.04], .042, .03, STEEL, round=.3),
                      cyl("bung_socket", [.07, .915, -.04], .02, .02, DARK, mode="sub")])
    lever = [cyl("pivot", [-.05, .90, .05], .03, .025, STEEL, round=.3), box("arm", [.02, .912, .05], [.15, .018, .035], ACCENT, round=.4)]
    necks = [cyl("neck_lo", [0, .13, 0], .242, .03, DARK), cyl("neck_hi", [0, .77, 0], .242, .03, DARK)]
    rods = turns("tie_bars", 2, [box("bar", [0, .45, .262], [.045, .70, .026], FRAME, round=.3), box("shoe", [0, .14, .255], [.07, .05, .05], FRAME, round=.25, blend=.008),
                                 box("shoe_hi", [0, .76, .255], [.07, .05, .05], FRAME, round=.25, blend=.008)], rotate=[0, 90, 0])
    bolts = [grp("cover_bolts", [cyl("nut", [.07, .365, .247], .015, .016, STEEL, axis="z", round=.3)], mirror="x")]
    return ("Hazard drum, base on y=0. Pressed barrel with two rolling hoops, heavy six-lobed end caps, a recessed lid with bung and lock lever, "
            "two tie bars and a bolted curved inspection cover on the front; no painted warnings.",
            [L("Hull", [body, pad, lid], .55, .4), L("Frame", [*ends, *necks, rods], .65, .4), L("Metal", bolts+[lever[0]], .4, .8), L("Accent", lever[1:], .6)])


if __name__ == "__main__":
    fs = (bag_kit, bag_saddle, cabinet_two_door, canister_glass, case_tool, case_transit, cask_radiation, crate_cube, drum_hazard)
    types = {f.__name__: f for f in fs}
    for t in sys.argv[1:] or types:
        d = PARTS / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, lay = types[t]()
        json.dump({"about": about, "layers": lay}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
