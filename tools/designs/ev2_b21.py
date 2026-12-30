"""ev2 batch b21: twenty new household and office things. Usage: python tools/designs/ev2_b21.py [name ...]"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import box, cyl, ball, grp, lin, rad, lathe, L
from redo10 import rod, poly, plane
from ev2_b04 import under, inflate, euler
from ev2_b11 import T
from beasts import Hide

PR, TO = "everyday/props/household/", "everyday/props/tools/"
OUT = {}
def piece(d):
    def f(fn): OUT[fn.__name__] = (d+fn.__name__, fn); return fn
    return f
def rv(v, n=4): return [round(float(x), n) for x in v]
def spl(n, pts, c, **k): return {"name": n, "points": [rv(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def lay(n, shapes, rough=.6, metal=0, unit=.01): return L(n, [grp(n+"_cm", shapes, size=unit)], rough, metal)
def along_x(n, x, prof, c, y=0, z=0, **k):
    """Lathe whose axis lies along x: profile [radius, x-offset from `x`]."""
    q = {g: k.pop(g) for g in ("mode", "blend") if g in k}
    return grp(n, [lathe("turn", [0, 0, 0], prof, c, **k)], at=[x, y, z], rotate=[0, 0, -90], **q)
def tube(n, at, ro, ri, h, c, axis="y", rnd=0, **k):
    q = {} if axis == "y" else {"axis": axis}
    return grp(n, [cyl("o", [0, 0, 0], ro, h, c, round=rnd, **q), cyl("i", [0, 0, 0], ri, h*3, c, mode="sub", **q)], at=list(at), **k)
def skin(n, body, marks, c, rise, **k):
    """`marks` painted on `body`: the body inflated by `rise`, clipped to the marks."""
    return grp(n, [grp("marks", [{**m, "color": c} if "children" not in m else m for m in marks]), grp("skin", inflate(body, rise, c), mode="intersect")], **k)


# ================================================================ magnifying glass
@piece(PR)
def magnifying_glass():
    CH, CH2, BK, GL, HI = "#c9ced4", "#9ba1a9", "#1f2024", "#9fbcc6", "#e4f0f2"
    cx, y = 6.0, 1.15
    ring = [tube("rim", [cx, y, 0], 5.9, 4.85, 1.25, CH, rnd=.3), tube("lip", [cx, y+.55, 0], 5.45, 4.85, .35, CH2, rnd=.4)]
    neck = [along_x("ferrule", -1.0, [[.55, -1.3], [.95, -1.0], [.95, -.55], [.70, -.35], [.70, .55], [1.0, .9], [1.0, 1.25]], CH, y=y),
            along_x("end_cap", -13.3, [[.45, -.45], [1.05, -.1], [1.12, .45]], CH, y=y)]
    lens = [ball("lens", [cx, y, 0], [9.9, .9, 9.9], GL)]
    lens.append(skin("glint", [ball("l", [cx, y, 0], [9.9, .9, 9.9], GL)], [grp("moon", [cyl("a", [cx, 0, 0], 4.2, 8, HI), cyl("b", [cx-.9, 0, .8], 4.2, 9, HI, mode="sub"),
                     box("half", [cx+2.5, 0, -2.5], [5, 9, 5], HI, mode="intersect")])], HI, .05))
    handle = [along_x("grip", -7.6, [[.92, -5.4], [1.12, -5.0], [1.08, -1.0], [.98, 3.0], [.82, 4.8], [.70, 5.4]], BK, y=y)]
    tg = T("magnifying_glass", ["magnifier", "loupe", "lens"], {"Glass": "clear_glass", "Steel": "stainless_steel", "Plastic": "plastic"}, "surface", ["office", "library"])
    return "Magnifying glass lying flat: chrome rim round a convex lens with a glint, chrome ferrule and a long black handle with a chrome end.", tg, \
        [lay("Glass", lens, .05), lay("Steel", ring+neck, .25, .85), lay("Plastic", handle, .3)]


# ================================================================ nail clippers
@piece(PR)
def nail_clippers():
    CH, CH2, CH3, DK = "#e6eaee", "#c4cad1", "#fbfcfd", "#5c6068"
    plan = lambda n, y0, y1, c, x0=-4.1, x1=4.2, w=1.5: grp(n, [box("b", [(x0+x1)/2, (y0+y1)/2, 0], [x1-x0, y1-y0, w], c, bevel=.85, round=.25)])
    low = [plan("base", .05, .42, CH2)]
    top = [rod("spring", (-3.7, 1.05, 0), (3.2, .50, 0), .16, CH2) | {"name": "spring"}]
    top = [grp("upper", [box("leaf", [-.1, 0, 0], [7.9, .34, 1.46], CH, bevel=.85, round=.3)], at=[.05, .78, 0], rotate=[0, 0, -3.6])]
    heel = [box("heel", [3.55, .45, 0], [1.25, .42, 1.42], CH2, bevel=.85, round=.3)]
    jaws = [box("jaw_lo", [-3.95, .42, 0], [.42, .48, 1.62], CH3, bevel=.6, round=.25), box("jaw_hi", [-3.95, 1.04, 0], [.42, .50, 1.62], CH3, bevel=.6, round=.25),
            box("jaw_back", [-3.55, .72, 0], [.55, .80, 1.3], CH, round=.4),
            cyl("bite", [-4.9, .73, 0], .82, 4, DK, mode="sub") | {"size": [1.7, 3, 2.6]}]
    jaws = [grp("Jaws", jaws[:3]+[box("gap", [-4.2, .73, 0], [.9, .14, 2], DK, mode="sub")])]
    pin = [cyl("post", [-2.45, 1.25, 0], .26, 2.3, CH2, round=.2), tube("loop", [-2.45, 2.25, 0], .55, .27, .34, CH, axis="z", rnd=.4),
           cyl("foot", [-2.45, .12, 0], .42, .20, CH2, round=.3)]
    rivets = [cyl("rivet", [3.4, .72, 0], .34, .28, CH3, round=.5), cyl("eye", [3.4, .88, 0], .13, .1, DK), cyl("rivet2", [2.3, .86, 0], .2, .16, CH3, round=.5)]
    a, b = np.array((-2.75, 2.2, 0.)), np.array((3.1, 5.6, 0.))
    d = b-a; l = float(np.linalg.norm(d)); ang = math.degrees(math.atan2(d[1], d[0])); m = (a+b)/2
    lever = [grp("lever", [box("bar", [0, 0, 0], [l, .42, 1.25], CH, bevel=.8, round=.35), box("pad", [l/2-.9, .02, 0], [1.9, .50, 1.46], CH3, bevel=.85, round=.35),
                           box("grip", [l/2-.9, .30, 0], [.14, .16, 1.6], CH2, mode="sub", repeat=lin(4, 1, 1, .36, 0, 0)),
                           box("slot", [-l/2+1.3, 0, 0], [1.1, 1, .30], DK, mode="sub", round=.5)], at=rv(m), rotate=[0, 0, round(ang, 2)])]
    tg = T("nail_clippers", ["nail clipper", "nail cutter", "clippers"], {"Steel": "stainless_steel"}, "surface", ["bath", "home"])
    return "Steel nail clippers lying: two spring leaves riveted at the heel, meeting jaws, a pivot post with its loop and the raised lever with a ridged thumb pad.", tg, \
        [lay("Steel", low+top+heel+jaws+pin+rivets+lever, .22, .9)]


# ================================================================ padlock
@piece(PR)
def padlock():
    BR, BR2, BR3, CH, CH2, DK = "#c9a14e", "#a98438", "#ddb968", "#c6cbd2", "#9aa0a8", "#33291a"
    body = [box("case", [0, 2.55, 0], [5.8, 5.1, 2.6], BR, bevel=.85, round=.1),
            box("top_plate", [0, 5.12, 0], [5.3, .16, 2.1], BR3, round=.4),
            box("foot_line", [0, .55, 0], [6.2, .07, 3], BR2, mode="seam", blend=.09),
            grp("seats", [cyl("s", [1.75, 5.2, 0], .66, .8, DK, mode="sub")], mirror="x")]
    key = [cyl("plug", [0, .08, 0], .8, .16, CH2, round=.2), box("slot", [0, 0, 0], [.22, .3, .9], DK, mode="sub")]
    shackle = [spl("u", [(-1.75, 3.9, 0, .55), (-1.75, 6.5, 0, .55), (-1.25, 7.9, 0, .55), (0, 8.5, 0, .55), (1.25, 7.9, 0, .55), (1.75, 6.5, 0, .55), (1.75, 3.9, 0, .55)], CH),
               grp("collars", [tube("c", [1.75, 5.28, 0], .72, .5, .18, CH2)], mirror="x")]
    tg = T("padlock", ["lock", "brass lock"], {"Brass": "brass", "Steel": "stainless_steel"}, "surface", ["home", "workshop"])
    return "Closed brass padlock: a rounded brass case with a lighter top plate and keyway underneath, and a thick chrome shackle.", tg, \
        [lay("Brass", body+key, .35, .8), lay("Steel", shackle, .15, .95)]


# ================================================================ pill bottle
@piece(PR)
def pill_bottle():
    AM, AM2, WH, WH2, PILL, PILL2 = "#d9801c", "#b96410", "#f4f2ee", "#dcd9d2", "#f6b130", "#e89a1c"
    jar = [lathe("jar", [0, 3.75, 0], [[2.25, -3.75], [2.62, -3.3], [2.62, 2.9], [2.45, 3.1], [2.30, 3.25], [2.30, 3.75]], AM)]
    R_ = random.Random(5)
    pills = []
    for i, (a, y) in enumerate(((-52, .85), (-28, 1.1), (-6, .75), (16, 1.12), (38, .8), (60, 1.0), (-15, 1.55), (28, 1.55), (150, .9), (178, 1.15), (206, .85))):
        a = math.radians(a)
        pills.append(ball(f"pill{i}", [2.36*math.sin(a), y, 2.36*math.cos(a)], [.92, .70, .72], PILL if i % 3 else PILL2, rotate=[R_.uniform(-25, 25), math.degrees(a), R_.uniform(-30, 30)]))
    ring = [tube("ledge", [0, 6.95, 0], 2.75, 2.2, .28, AM2, rnd=.4), tube("base_ring", [0, .42, 0], 2.66, 2.4, .2, AM2, rnd=.4)]
    label = [tube("wrap", [0, 4.0, 0], 2.70, 2.55, 4.3, WH)]
    cap = [lathe("lid", [0, 8.15, 0], [[2.95, -.85], [3.0, -.7], [3.0, .55], [2.85, .8], [2.2, .9]], WH),
           grp("ribs", [box("rib", [0, 0, 0], [.16, 1.2, .22], WH2)], at=[0, 8.0, 0], repeat=rad(40, 2.97)),
           tube("top_ring", [0, 9.02, 0], 2.3, 2.05, .14, WH2)]
    tg = T("pill_bottle", ["pills", "medicine bottle", "prescription bottle"], {"Plastic": "plastic", "Paper": "paper", "Plastic_cap": "plastic"}, "surface", ["bath", "hospital"])
    tg["layers"]["Plastic"]["hollow"] = True
    tg["parts"] = {"cap": {"layers": ["Plastic_cap"], "joint": "loose"}}
    return "Amber pill bottle with round yellow pills showing low down, a blank white label wrap and a wide ribbed white child-proof cap.", tg, \
        [lay("Plastic", [grp("slim", jar+pills+ring, size=.92)], .2), lay("Paper", [grp("slim", label, size=.92)], .85), lay("Plastic_cap", [grp("slim", cap, size=.92)], .45)]


# ================================================================ plunger
@piece(PR)
def plunger():
    RD, RD2, WD, WD2 = "#c3452f", "#a5331f", "#d2a56c", "#b98c55"
    cup = [lathe("bell", [0, 5.6, 0], [[7.6, -5.6], [7.75, -5.0], [7.2, -4.45], [6.85, -3.6], [6.55, -2.0], [5.5, -.2], [3.9, 1.0], [2.55, 1.6], [2.3, 2.3], [2.25, 4.3], [2.0, 4.6], [1.7, 4.75]], RD),
           lathe("inside", [0, 2.6, 0], [[6.7, -2.8], [6.1, -1.0], [4.8, .6], [2.8, 1.8], [.4, 2.3]], RD2, mode="sub"),
           tube("bead", [0, .55, 0], 7.9, 6.9, .55, RD2, rnd=.9), tube("socket_ring", [0, 9.9, 0], 2.3, 1.2, .35, RD2, rnd=.5)]
    stick = [lathe("shaft", [0, 29.6, 0], [[1.40, -22.6], [1.55, -10], [1.45, 16], [1.62, 19.0], [1.52, 20.0], [1.0, 20.9], [.05, 21.2]], WD),
             tube("grain", [0, 47.6, 0], 1.8, 1.55, .12, WD2)]
    tg = T("plunger", ["toilet plunger", "sink plunger", "drain plunger"], {"Rubber": "rubber", "Wood": "lumber"}, "ground", ["bath", "home"])
    return "Plunger standing on its red rubber bell with a thick bottom lip, hollow underneath, and a long turned wooden handle.", tg, \
        [lay("Rubber", cup, .55), lay("Wood", stick, .5)]


# ================================================================ shampoo bottle
@piece(PR)
def shampoo_bottle():
    CR, CR2, CR3 = "#fff2da", "#f3e3c4", "#fff8ea"
    body = [grp("flat", [lathe("bottle", [0, 0, 0], [[3.6, -7.5], [4.35, -7.0], [4.6, -6.0], [4.65, -3], [4.55, 3.4], [4.35, 4.8], [3.9, 6.0], [3.0, 6.9], [2.1, 7.4], [1.75, 7.6]], CR),
                         cyl("oval", [0, 0, 0], 1, 17, CR, mode="intersect", blend=1.1) | {"size": [9.6, 17, 7.6]}], at=[0, 7.5, 0]),
            cyl("neck", [0, 15.5, 0], 1.75, 1.0, CR, round=.15)]
    pump = [cyl("collar", [0, 16.9, 0], 1.95, 1.9, CR2, round=.18), tube("collar_line", [0, 16.3, 0], 2.05, 1.8, .18, CR3),
            cyl("stem", [0, 18.5, 0], .62, 1.8, CR3), cyl("seat", [0, 19.2, 0], 1.0, .5, CR2, round=.3),
            box("head", [-.55, 20.2, 0], [3.4, 1.35, 1.9], CR2, round=.55, bevel=.8),
            rod("spout", (-1.6, 20.35, 0), (-4.7, 20.05, 0), .50, CR2, .8), rod("lip", (-4.5, 20.1, 0), (-4.85, 19.35, 0), .36, CR2, .9)]
    tg = T("shampoo_bottle", ["shampoo", "soap dispenser", "lotion bottle"], {"Plastic": "plastic", "Plastic_pump": "plastic"}, "surface", ["bath"])
    tg["layers"]["Plastic"]["hollow"] = True
    tg["parts"] = {"pump": {"layers": ["Plastic_pump"], "joint": "loose"}}
    return "Cream shampoo bottle, oval with round shoulders, under a screw collar and a pump head with a long down-turned spout.", tg, \
        [lay("Plastic", body, .25), lay("Plastic_pump", pump, .3)]


# ================================================================ shopping bag
@piece(PR)
def shopping_bag():
    KR, KR2, KR3, RP = "#c39564", "#a97c4e", "#d3a877", "#b4895c"
    H, W, D = 30.0, 23.0, 11.0
    def walls(g=0, c=KR):
        return grp("walls", [box("out", [0, H/2, 0], [W+2*g, H, D+2*g], c, round=.015), plane("tl", (-1, .035, 0), (-W/2-g, 0, 0), c, 80), plane("tr", (1, .035, 0), (W/2+g, 0, 0), c, 80)])
    bag = [walls(), box("inside", [0, H/2+1.0, 0], [W-2.8, H, D-.9], KR2, mode="sub"),
           box("bite", [0, H, 0], [W-2.8, 1.0, D+2], KR, mode="sub", round=.5) | {"size": [0.01, .01, .01]},
           box("cuff", [0, H-2.3, 0], [W+2, .10, D+2], KR2, mode="seam", blend=.16),
           box("fold_line", [0, 6.4, 0], [W+2, .12, D+2], KR3, mode="seam", blend=.2),
           box("side_crease", [0, H/2+3, 0], [W+2, H, .12], KR2, mode="seam", blend=.22),
           grp("gusset", [box("v1", [0, 0, 1.5], [W+2, 7.6, .12], KR2, rotate=[45, 0, 0], mode="seam", blend=.22),
                          box("v2", [0, 0, -1.5], [W+2, 7.6, .12], KR2, rotate=[-45, 0, 0], mode="seam", blend=.22)], at=[0, 3.0, 0], mode="seam", blend=.2)]
    bag[2:3] = []
    handles = []
    for n, z in (("front", D/2-.55), ("back", -D/2+.55)):
        handles.append(spl(n, [(-4.6, H-5.0, z, .36), (-4.5, H+4.6, z, .36), (-3.0, H+9.2, z, .36), (0, H+10.6, z, .36), (3.0, H+9.2, z, .36), (4.5, H+4.6, z, .36), (4.6, H-5.0, z, .36)], RP))
        handles.append(grp(n+"_glue", [box("patch", [4.6, H-3.9, z-(.12 if z > 0 else -.12)], [2.0, 2.8, .45], KR3, round=.1)], mirror="x"))
    tg = T("shopping_bag", ["paper bag", "carrier bag", "gift bag"], {"Paper": "paper", "Paper_handle": "paper"}, "ground", ["shop", "home"])
    return "Brown kraft paper shopping bag, open at the top, with side gusset folds, a turned-in cuff, a bottom fold and two twisted paper handles.", tg, \
        [lay("Paper", bag, .9), lay("Paper_handle", handles, .85)]


# ================================================================ smoke alarm
@piece(PR)
def smoke_alarm():
    WH, WH2, WH3, DK, RD = "#efeeea", "#d9d8d3", "#faf9f5", "#4a4c50", "#d84a3a"
    def turn(n, prof, c, **k):
        return grp(n, [lathe("t", [0, 0, 0], prof, c)], at=[0, 6.6, 0], rotate=[90, 0, 0], **k)
    base = [turn("plate", [[6.4, 0], [6.6, .3], [6.6, .9], [6.2, 1.1]], WH2), turn("gap", [[5.7, 1.0], [5.7, 1.7]], DK),
            turn("case", [[6.1, 1.55], [6.3, 1.9], [6.3, 3.0], [5.9, 3.6], [5.2, 3.95], [4.6, 4.05]], WH)]
    face = [tube("groove", [0, 6.6, 4.05], 4.75, 4.55, .3, WH2, axis="z", mode="sub"),
            grp("vents", [tube("v1", [0, 0, 0], 4.25, 3.9, .7, DK, axis="z"), tube("v2", [0, 0, 0], 3.45, 3.1, .7, DK, axis="z"), tube("v3", [0, 0, 0], 2.65, 2.3, .7, DK, axis="z"),
                          box("lower_left", [-3.4, -2.6, 0], [3.6, 3.6, 2], DK, mode="intersect", rotate=[0, 0, 8])], at=[0, 6.6, 4.1], mode="sub"),
            grp("vents_r", [tube("v1", [0, 0, 0], 4.25, 3.9, .7, DK, axis="z"), tube("v2", [0, 0, 0], 3.45, 3.1, .7, DK, axis="z"), tube("v3", [0, 0, 0], 2.65, 2.3, .7, DK, axis="z"),
                            box("lower_right", [3.4, -2.6, 0], [3.6, 3.6, 2], DK, mode="intersect", rotate=[0, 0, -8])], at=[0, 6.6, 4.1], mode="sub"),
            box("slot_top", [0, 10.1, 4.05], [1.5, .26, .7], DK, mode="sub", round=.5), box("slot_top2", [0, 9.55, 4.05], [1.1, .26, .7], DK, mode="sub", round=.5),
            box("slot_top3", [0, 9.0, 4.05], [.7, .26, .7], DK, mode="sub", round=.5),
            cyl("button", [0, 6.6, 4.1], 1.85, .5, WH3, axis="z", round=.3), tube("button_ring", [0, 6.6, 4.3], 1.2, 1.0, .2, WH2, axis="z"),
            ball("lamp", [3.3, 8.5, 3.95], .55, RD)]
    sides = [grp("side_slots", [box("s", [0, 0, 0], [.35, 1.1, .7], DK, mode="add")], at=[0, 6.6, 2.4], repeat=rad(24, 6.2, "z"))]
    cut = [grp("side_cuts", [box("s", [0, 0, 0], [.42, .9, 1.0], DK)], at=[0, 6.6, 2.45], repeat=rad(24, 6.3, "z"), mode="sub")]
    tg = T("smoke_alarm", ["smoke detector", "fire alarm"], {"Plastic": "plastic"}, "wall", ["home", "office"])
    return "Round white smoke alarm, back flat to wall or ceiling: stepped case with a shadow gap, arc vents, a test button, a red lamp and slots round the rim.", tg, \
        [lay("Plastic", base+face+cut, .45)]


# ================================================================ syringe
@piece(PR)
def syringe():
    CL, CL2, WH, BK, MK = "#f6fdff", "#dcecf4", "#ffffff", "#4a4e57", "#3d4450"
    y = 1.75
    barrel = [along_x("barrel", 0, [[1.05, -4.0], [1.12, -3.8], [1.12, 4.6], [1.22, 4.8]], CL, y=y),
              along_x("nose", -4.0, [[.34, -1.9], [.40, -.95], [.62, -.85], [.62, -.25], [1.05, .05]], CL2, y=y),
              grp("flange", [cyl("disc", [0, 0, 0], 1.85, .4, WH, axis="x", round=.3), box("trim", [0, 0, 0], [1, 2.5, 4], WH, mode="intersect", blend=.4)], at=[4.95, y, 0]),
              tube("bore", [5.1, y, 0], 1.0, .55, .25, CL2, axis="x")]
    marks = [grp("scale", [box("tick", [0, y+1.12, .12], [.09, .12, .75], MK)], repeat=lin(11, 1, 1, .5, 0, 0), at=[1.1, 0, 0]),
             grp("long", [box("tick", [0, y+1.12, -.05], [.11, .12, 1.15], MK)], repeat=lin(3, 1, 1, 2.5, 0, 0), at=[1.1, 0, 0]),
             box("scale_line", [1.1, y+1.12, -.48], [5.1, .12, .09], MK)]
    stopper = [along_x("seal", -1.9, [[1.0, -.6], [1.17, -.45], [1.17, .3], [.9, .55]], BK, y=y)]
    rodp = [box("blade_h", [3.3, y, 0], [9.4, .28, 1.15], WH, round=.2), box("blade_v", [3.3, y, 0], [9.4, 1.15, .28], WH, round=.2),
            cyl("web", [5.5, y, 0], .75, .24, WH, axis="x"), cyl("pad", [8.15, y, 0], 1.45, .48, WH, axis="x", round=.4)]
    tg = T("syringe", ["needle-less syringe", "injection syringe", "medical syringe"], {"Plastic": "plastic", "Rubber": "rubber", "Plastic_plunger": "plastic"}, "surface", ["hospital", "laboratory"])
    tg["layers"]["Plastic"]["hollow"] = True
    tg["parts"] = {"plunger": {"layers": ["Plastic_plunger", "Rubber"], "joint": "slide", "pivot": [0, .0175, 0], "axis": [1, 0, 0]}}
    return "Medical syringe without needle lying on its flange: clear barrel with a printed scale, stepped nozzle, black rubber seal, cross-shaped plunger and thumb pad.", tg, \
        [lay("Plastic", barrel+marks, .1), lay("Rubber", stopper, .6), lay("Plastic_plunger", rodp, .3)]


# ================================================================ toilet paper
@piece(PR)
def toilet_paper():
    WH, WH2, BR, BR2 = "#f4f3ef", "#e2e0da", "#a9845c", "#8c6a45"
    R, y = 5.5, 5.5
    roll = [along_x("roll", 0, [[R-.25, -5.0], [R, -4.7], [R, 4.7], [R-.25, 5.0]], WH, y=y),
            cyl("core_hole", [0, y, 0], 2.25, 14, WH2, axis="x", mode="sub"),
            tube("wind1", [4.98, y, 0], 4.3, 4.18, .12, WH2, axis="x", mode="sub"), tube("wind2", [4.98, y, 0], 3.35, 3.23, .12, WH2, axis="x", mode="sub"),
            tube("wind3", [-4.98, y, 0], 4.0, 3.88, .12, WH2, axis="x", mode="sub")]
    def sheet():
        ctl = np.array([(y+.02, R+.02), (y*.62, R+.08), (y*.3, R+.4), (1.0, R+.95), (.25, R+1.8), (.18, R+3.1)], float)
        pts = []
        for i in range(len(ctl)-1):
            q = [ctl[max(i-1, 0)], ctl[i], ctl[i+1], ctl[min(i+2, len(ctl)-1)]]
            for t in np.linspace(0, 1, 7)[:-1]:
                pts.append(.5*((2*q[1]) + (-q[0]+q[2])*t + (2*q[0]-5*q[1]+4*q[2]-q[3])*t*t + (-q[0]+3*q[1]-3*q[2]+q[3])*t**3))
        pts.append(ctl[-1])
        k = [grp("over", [cyl("o", [0, 0, 0], R+.16, 9.7, WH, axis="x"), cyl("i", [0, 0, 0], R-.14, 12, WH, axis="x", mode="sub"), box("quarter", [0, 4, 4], [12, 8, 8], WH, mode="intersect")], at=[0, y, 0])]
        for i, ((y0, z0), (y1, z1)) in enumerate(zip(pts, pts[1:])):
            dy, dz = y1-y0, z1-z0; l = math.hypot(dy, dz)
            k.append(box(f"seg{i}", [0, (y0+y1)/2, (z0+z1)/2], [9.7, .30, l+.1], WH, rotate=[math.degrees(math.atan2(-dy, dz)), 0, 0]))
        return grp("sheet", k, blend=.1)
    paper = [sheet(), grp("tear", [box("notch", [0, .2, R+3.15], [.85, 2, .85], WH, rotate=[0, 45, 0])], repeat=lin(9, 1, 1, 1.15, 0, 0), mode="sub"),
             box("perforation", [0, .2, R+1.9], [10, 1, .07], WH2, mode="seam", blend=.12)]
    core = [tube("tube", [0, y, 0], 2.27, 1.85, 9.9, BR, axis="x"), tube("edge", [4.9, y, 0], 2.27, 2.05, .14, BR2, axis="x")]
    tg = T("toilet_paper", ["toilet roll", "toilet tissue", "loo roll"], {"Paper": "paper", "Cardboard": "cardboard"}, "surface", ["bath"])
    return "Toilet roll lying with a cardboard core and faint winding rings, its loose sheet running down the front onto the floor to a torn zigzag edge.", tg, \
        [lay("Paper", roll+paper, .95), lay("Cardboard", core, .95)]


# ================================================================ toothpaste
@piece(PR)
def toothpaste():
    WH, WH2, BL, BL2 = "#f3f4f5", "#d9dde1", "#1679c4", "#3a9be0"
    def tube_body(g=0, c=WH):
        side = [(-5.0, -g), (-4.6, -g), (8.6, 1.72-g), (8.6, 2.22+g), (-5.0, 4.5+g)]
        topv = [(-5.0, -2.25-g), (-2.0, -2.35-g), (8.6, -2.95-g), (8.6, 2.95+g), (-2.0, 2.35+g), (-5.0, 2.25+g)]
        return grp("body", [poly("side", side, -4, 4, c), grp("plan", [poly("top", [(x, -z) for x, z in topv], -4, 6, c)], rotate=[-90, 0, 0], mode="intersect"),
                            grp("round", [ball("a", [-1.5, 2.1, 0], [30, 4.6+2*g, 6.6+2*g], c)], mode="intersect", blend=.5)])
    def tube_(g=0, c=WH):
        ang = math.degrees(math.atan2(.35-2.25, 14.0))
        turn = grp("lay", [grp("x", [lathe("skin", [0, 0, 0], [[2.05+g, -.3], [2.3+g, .5], [2.35+g, 4.0], [2.55+g, 8.0], [2.85+g, 12.0], [2.9+g, 14.4]], c)], rotate=[0, 0, -90])],
                   at=[-5.0, 2.25, 0], rotate=[0, 0, round(ang, 3)])
        top = plane("top", (.285, 1, 0), (-4.0, 4.65+g, 0), c, 60, blend=.9)
        low = plane("low", (.10, -1, 0), (2.0, 0.0-g, 0), c, 60, blend=.5)
        return grp("body", [turn, top, low, box("end", [9.2+g-20, 0, 0], [40, 30, 30], c, mode="intersect")])
    body = [tube_(), box("crimp", [9.0, .66, 0], [1.6, .40, 5.8], WH, round=.2, bevel=.15),
            box("teeth", [9.3, .88, 0], [1.1, .12, .14], WH2, mode="sub", repeat=lin(1, 1, 11, 0, 0, .5))]
    band = [skin("band", [tube_()], [box("zone", [-1.6, 2.2, 0], [5.6, 8, 9], BL), ball("swoop", [1.2, 3.2, .6], [3.6, 7, 7.4], BL)], BL, .05),
            skin("stripe", [tube_()], [box("s", [-4.3, 2.2, 0], [.3, 8, 9], BL2)], BL2, .09)]
    cap = [along_x("cap", -7.6, [[1.25, -1.3], [1.55, -1.1], [1.62, 1.2], [1.3, 1.35]], WH, y=2.25),
           grp("ribs", [box("rib", [0, 0, 0], [1.7, .16, .2], WH2)], at=[-7.6, 2.25, 0], repeat=rad(22, 1.6, "x")),
           cyl("top_dip", [-9.0, 2.25, 0], .9, .4, WH2, axis="x", mode="sub"),
           along_x("shoulder", -6.1, [[1.05, -.4], [1.2, 0], [2.15, 1.1]], WH, y=2.25)]
    body += [cap.pop()]
    tg = T("toothpaste", ["toothpaste tube", "tooth paste"], {"Plastic": "plastic", "Plastic_cap": "plastic"}, "surface", ["bath"])
    tg["parts"] = {"cap": {"layers": ["Plastic_cap"], "joint": "loose"}}
    return "Toothpaste tube lying: round at the shoulder and pressed flat to a ridged crimp, a blue printed band, and a ribbed white screw cap.", tg, \
        [lay("Plastic", body+band, .3), lay("Plastic_cap", cap, .4)]


# ================================================================ trash bag
@piece(PR)
def trash_bag():
    BK, BK2, BK3 = "#3b3e47", "#666d7b", "#4c505c"
    prof = [(18.5, 0), (23.5, 1.5), (26.0, 6), (26.2, 12), (24.6, 21), (21.6, 30), (17.0, 37), (11.0, 42.5), (5.6, 47), (3.4, 51), (3.6, 55.5)]
    body = [lathe("sack", [0, 27.75, 0], [[r, h-27.75] for r, h in prof], BK),
            ball("sag_a", [-10, 11, 6], [34, 24, 34], BK, blend=4), ball("sag_b", [11, 10, -5], [34, 22, 34], BK, blend=4)]
    R_ = random.Random(6)
    def on(a, h, out=0.0):
        r = float(np.interp(h, [q[1] for q in prof], [q[0] for q in prof])) + out
        return (r*math.sin(a), h, r*math.cos(a))
    folds = []
    def pleat(n, a, tw, h0, h1, r, c, sub):
        pts = []
        for k, t in enumerate(np.linspace(0, 1, 6)):
            q = r*(.45, .8, 1.0, 1.0, .75, .3)[k]
            pts.append((*on(a+tw*t, h0+(h1-h0)*t, .25*q if sub else -.55*q), q))
        folds.append(spl(n, pts, c, mode="sub" if sub else "add", blend=1.0))
    for i in range(14):
        a = i*math.tau/14 + R_.uniform(-.06, .06); end = R_.uniform(26, 34) if i % 2 else R_.uniform(34, 40); tw = R_.uniform(-.2, .2)
        pleat(f"ridge{i}", a, tw, 50, end, R_.uniform(1.6, 2.4), BK3, False)
        pleat(f"groove{i}", a+math.pi/14, tw, 50, end+R_.uniform(-6, 4), 1.7, BK2 if i % 3 == 0 else BK3, True)
    for i, (a, h, da, dh) in enumerate(((-.95, 26, .35, -15), (-.1, 19, .45, -11), (1.15, 25, -.3, -16), (2.1, 20, .4, -11), (-2.0, 25, -.4, -13), (3.0, 22, .35, -12))):
        pleat(f"fold{i}", a, da, h, h+dh, 1.3, BK3, True)
    skirt = [ball(f"ear{i}", [20*math.sin(a), 1.2, 18*math.cos(a)], [17, 3.0, 9], BK3, rotate=[0, math.degrees(a)-90, 0], blend=5) for i, a in enumerate((.9, 2.3, 4.0, 5.3))]
    knot = [ball("knot", [0, 56, 0], [8.4, 5.2, 8], BK, blend=1)]
    for i, (a, tilt, ln) in enumerate(((0, 40, 10), (36, 62, 9), (72, 30, 11), (108, 55, 10), (144, 36, 11.5), (180, 62, 9), (216, 28, 11), (252, 58, 10), (288, 34, 11.5), (324, 60, 9), (40, 12, 9), (220, 14, 10))):
        t = math.radians(tilt); aa = math.radians(a)
        d = np.array((math.sin(t)*math.sin(aa), math.cos(t), math.sin(t)*math.cos(aa)))
        q = np.array((0, 56.5, 0.))
        y_ = d; z_ = np.array((math.sin(aa+1.3), 0, math.cos(aa+1.3))); z_ = z_-y_*z_.dot(y_); z_ /= np.linalg.norm(z_)
        knot.append(ball(f"tuft{i}", rv(q+d*ln*.5), [4.4, round(ln*1.15, 2), 1.7], BK3 if i % 2 else BK2, rotate=rv(euler(np.column_stack([np.cross(y_, z_), y_, z_]))), blend=.5))
    tg = T("trash_bag", ["garbage bag", "bin bag", "rubbish bag"], {"Plastic": "plastic"}, "ground", ["home", "street"])
    tg["layers"]["Plastic"]["hollow"] = True
    return "Full black plastic trash bag: a sagging lumpy belly with soft creases, folds gathered into a tied neck and a tuft of loose plastic on top.", tg, \
        [lay("Plastic", [grp("bag", body+skirt+folds+[under(0) | {"at": [0, -50, 0], "size": [100, 100, 100]}])]+knot, .22)]


# ================================================================ tweezers
@piece(PR)
def tweezers():
    ST, ST2, ST3 = "#d3d7dd", "#a7adb6", "#e6e9ed"
    y = .55
    def arm(s):
        ctl = np.array([(5.0, .16, .95), (2.6, .42, 1.0), (-1.0, .92, .92), (-3.6, 1.04, .60), (-5.1, .68, .42)], float)
        pts = []
        for i in range(len(ctl)-1):
            q = [ctl[max(i-1, 0)], ctl[i], ctl[i+1], ctl[min(i+2, len(ctl)-1)]]
            for t in (0, .17, .33, .5, .67, .83):
                pts.append(.5*((2*q[1]) + (-q[0]+q[2])*t + (2*q[0]-5*q[1]+4*q[2]-q[3])*t*t + (-q[0]+3*q[1]-3*q[2]+q[3])*t**3))
        pts.append(ctl[-1])
        k = []
        for i, ((x0, z0, w0), (x1, z1, w1)) in enumerate(zip(pts, pts[1:])):
            dx, dz = x1-x0, z1-z0; l = math.hypot(dx, dz)
            k.append(box(f"a{i}", [(x0+x1)/2, y, s*(z0+z1)/2], [l+.14, (w0+w1)/2, .26], ST, rotate=[0, s*math.degrees(math.atan2(-dz, dx)), 0]))
        for j in range(7):
            x = .9-j*.34; z = .42+(.92-.42)*(2.6-x)/3.6
            k.append(box(f"ridge{j}", [x, y, s*(z+.13)], [.15, .86, .12], ST2, rotate=[0, s*-8, 0], round=.4))
        return [grp("arm", k, blend=.08)]
    joint = [box("heel", [5.15, y, 0], [1.1, .98, .66], ST, bevel=.9, round=.35)]
    tg = T("tweezers", ["tweezer", "pincers"], {"Steel": "stainless_steel"}, "surface", ["bath", "laboratory"])
    return "Steel tweezers lying: two sprung arms joined at a rounded heel, bowing apart and closing toward flat angled tips, with ridged finger grips.", tg, \
        [lay("Steel", joint+arm(1)+arm(-1), .25, .9)]


# ================================================================ wall clock
@piece(PR)
def wall_clock():
    AL, AL2, WH, INK, RD = "#c3c7cc", "#9da2a9", "#ffffff", "#3b3e45", "#c8402f"
    R, y = 16.0, 16.0
    def turn(n, prof, c): return grp(n, [lathe("t", [0, 0, 0], prof, c)], at=[0, y, 0], rotate=[90, 0, 0])
    rim = [turn("case", [[15.3, 0], [15.9, .6], [16.0, 3.0], [15.6, 4.2], [14.9, 4.5]], AL), cyl("well", [0, y, 4.4], 14.3, 4.0, AL2, axis="z", mode="sub")]
    face = [cyl("dial", [0, y, 2.2], 14.45, .7, WH, axis="z")]
    marks = [grp("minutes", [box("m", [0, 0, 0], [.20, 1.0, .3], INK)], at=[0, y, 2.55], repeat=rad(60, 13.0, "z")),
             grp("hours", [box("h", [0, 0, 0], [.55, 2.7, .42], INK)], at=[0, y, 2.6], repeat=rad(12, 12.1, "z"))]
    def hand(n, ang, l, w, z, c, back=2.0):
        a = math.radians(ang)
        return box(n, [math.sin(a)*(l-back)/2, y+math.cos(a)*(l-back)/2, z], [w, l+back, .28], c, rotate=[0, 0, -ang], round=.15)
    hands = [hand("hour", -56, 8.0, .85, 3.0, INK), hand("minute", 58, 12.0, .65, 3.35, INK), hand("second", 0, 11.0, .24, 3.7, RD, 3.0),
             cyl("hub", [0, y, 3.3], .75, 1.6, INK, axis="z", round=.3), cyl("pin", [0, y, 4.05], .38, .3, RD, axis="z", round=.3)]
    tg = T("wall_clock", ["clock", "kitchen clock", "office clock"], {"Aluminium": "aluminium", "Plastic": "plastic", "Plastic_hands": "plastic"}, "wall", ["home", "office", "school"])
    return "Plain round wall clock: brushed metal rim, white dial with sixty fine marks and twelve bold ones, dark hour and minute hands and a red second hand.", tg, \
        [lay("Aluminium", rim, .3, .85), lay("Plastic", face+marks, .5), lay("Plastic_hands", hands, .4)]


# ================================================================ axe
@piece(TO)
def axe():
    WD, WD2, IR, IR2, ED = "#e0a866", "#bd8448", "#868c94", "#6a6f77", "#dfe3e8"
    y = 2.0
    handle = [grp("flat", [grp("h", [spl("grip", [(-33, 0, -2.6, 2.3), (-28.5, 0, -.8, 1.75), (-17, 0, 1.9, 1.7), (-3, 0, -.2, 1.85), (10, 0, -1.3, 2.0), (21, 0, -.4, 2.2), (29.0, 0, .2, 2.1)], WD),
                                  cyl("butt", [-33.2, 0, -2.8], 2.3, 1.8, WD, axis="x", round=.5),
                                  spl("grain", [(-27, 1.7, -.4, .22), (-7, 1.95, .4, .22), (15, 2.15, -1.0, .22)], WD2, mode="sub", blend=.3)])], at=[0, y, 0]),
              box("end", [29.4, y, .2], [.7, 3.0, 3.2], WD2, round=.5)]
    # head in plan view (x, z): eye round the handle, blade flaring to +z with a curved edge
    def plan(n, pts, c, hy): return grp(n, [poly("p", [(x, -z) for x, z in pts], -hy, hy, c)], rotate=[-90, 0, 0])
    head_pts = lambda: [plan("eye", [(25.4, -3.9), (31.8, -3.9), (31.8, 2.6), (25.4, 2.6)], IR, 1.7),
                        plan("cheek", [(25.4, 1.6), (31.8, 1.6), (33.2, 7.0), (23.6, 7.0)], IR, 1.7),
                        plan("blade", [(23.6, 6.8), (33.2, 6.8), (37.0, 12.9), (19.0, 12.9)], IR, 1.7)]
    def wedge(n, c): return [plane("up", (0, 1, .11), (0, 1.68, 3.0), c, 80), plane("down", (0, -1, .11), (0, -1.68, 3.0), c, 80),
                             cyl("curve", [28.2, 0, .9], 12.2, 9, c, mode="intersect")]
    head = [grp("head", [grp("outline", head_pts()), *wedge("w", IR), box("poll", [28.6, 0, -3.9], [6.8, 3.2, 1.0], IR2, round=.3)])]
    edge = grp("edge", [grp("band", [cyl("o", [28.2, 0, .9], 16, 9, ED), cyl("i", [28.2, 0, .9], 10.0, 12, ED, mode="sub")]),
                        grp("skin", [grp("outline", inflate(head_pts(), .05, ED)), *wedge("w", ED)], mode="intersect")])
    # the head, half as large again about its eye
    head = [grp("big", [grp("back", head+[edge], at=[-28.6, 0, 0])], at=[24.0, y, 0], size=1.4)]
    tg = T("axe", ["hatchet", "wood axe", "chopping axe"], {"Iron": "steel", "Wood": "lumber"}, "surface", ["forest", "camp", "workshop"])
    tg["layers"] = {"Steel": {"material": "steel"}, "Wood": {"material": "lumber", "finish": ["varnished"]}}
    return "Felling axe lying flat: a curved ash handle with a swelling butt, and a dark steel head whose flaring blade thins to a bright curved edge.", tg, \
        [lay("Steel", head, .35, .85), lay("Wood", handle, .5)]


# ================================================================ binder
@piece(TO)
def binder():
    GR, GR2, WH, PG, ST, DK = "#2b8a62", "#1c664a", "#f2f1ec", "#e8e5da", "#c2c7ce", "#20221f"
    H, W, D = 31.8, 7.6, 28.0
    covers = [grp("side", [box("board", [W/2-.22, H/2, 0], [.44, H, D], GR, round=.3)], mirror="x"),
              box("spine", [0, H/2, D/2-.3], [W, H, .6], GR, round=.3),
              box("hinge", [0, H/2, D/2-1.4], [W+1, H+1, .14], GR2, mode="seam", blend=.22),
              cyl("finger_hole", [0, 4.6, D/2], 1.5, 2.5, DK, axis="z", mode="sub")]
    pages = [box("block", [0, H/2-.45, -.9], [W-1.3, H-1.5, D-3.0], PG, round=.02),
             box("sheets", [0, H-1.2, -.9], [.07, .6, D-3], "#c9c5b8", mode="seam", blend=.12, repeat=lin(5, 1, 1, 1.05, 0, 0)),
             box("label", [0, 18.6, D/2+.04], [4.9, 19.0, .12], WH, round=.1),
             box("label_lines", [0, 18.6, D/2+.14], [4.0, .12, .2], "#b9b8b2", repeat=lin(1, 5, 1, 0, 3.2, 0))]
    metal = [tube("ring", [0, 4.6, D/2+.04], 1.85, 1.35, .35, ST, axis="z", rnd=.3),
             grp("slots", [grp("s", [box("plate", [W/2+.03, 0, 3.0], [.16, 2.0, 4.4], ST, round=.5) | {"bevel": 0},
                                     box("hole", [W/2+.1, 0, 3.0], [1, .7, 2.8], DK, mode="sub", round=.6)])], at=[0, 9.0, 0]),
             grp("slot2", [box("plate", [W/2+.03, 0, 3.0], [.16, 2.0, 4.4], ST, round=.5), box("hole", [W/2+.1, 0, 3.0], [1, .7, 2.8], DK, mode="sub", round=.6)], at=[0, 21.0, 0])]
    tg = T("binder", ["ring binder", "folder", "file folder"], {"Cardboard": "cardboard", "Paper": "paper", "Steel": "stainless_steel"}, "surface", ["office", "school"])
    return "Green lever arch binder standing with its spine forward: two stiff boards, white spine label, metal finger ring, pages inside and two metal slots on the side.", tg, \
        [lay("Cardboard", covers, .7), lay("Paper", pages, .9), lay("Steel", metal, .25, .9)]


# ================================================================ open book
@piece(TO)
def book():
    LE, LE2, PG, PG2, PG3 = "#8a4434", "#6a3226", "#fbf3dd", "#e8dcc0", "#cdbf9c"
    D = 19.0
    cover = [grp("board", [box("b", [6.75, .28, 0], [13.3, .56, D+.9], LE, round=.3)], mirror="x"),
             box("spine", [0, .25, 0], [1.5, .5, D+.9], LE2, round=.4)]
    def half(n, y0, c, inset):
        return grp(n, [box("block", [6.4, 1.9+y0, 0], [12.8-inset, 3.8, D-inset], c),
                       # the top: one soft arch from the gutter to a thin fore edge
                       grp("arch", [cyl("a", [0, 0, 0], 1, D+2, c, axis="z") | {"size": [17.6, D+2, 4.9]}, ball("g", [0, 0, 0], .01, c)], at=[5.3, .55+y0, 0], mode="intersect", blend=.5),
                       box("floor", [0, -4.5+.5, 0], [40, 10, 40], c, mode="sub") | {"at": [0, -4.45, 0]},
                       box("gutter", [0, 3.3, 0], [.5, 2.2, D+2], PG2, rotate=[0, 0, 45], mode="sub") | {"size": [1.1, 1.1, D+2], "at": [0, 3.15+y0, 0]}], mirror="x")
    pages = [half("leaves", 0, PG, 0),
             grp("edges", [box("line", [12.5, 1.0, 0], [1.2, .06, D+1], PG3, mode="seam", blend=.09),
                           box("line2", [12.5, 1.45, 0], [1.6, .06, D+1], PG3, mode="seam", blend=.09)], mirror="x", mode="seam", blend=.09),
             box("edge_front", [0, 1.1, D/2], [26, .06, .5], PG3, mode="seam", blend=.09), box("edge_front2", [0, 1.65, D/2], [26, .06, .5], PG3, mode="seam", blend=.09),
             box("edge_front3", [0, 2.2, D/2], [26, .06, .5], PG3, mode="seam", blend=.09)]
    tg = T("book", ["open book", "novel", "tome"], {"Leather": "leather", "Paper": "paper"}, "surface", ["library", "school", "home"])
    return "Open book lying flat: brown leather boards and spine, two page blocks arching out of the gutter, with leaf lines along the edges.", tg, \
        [lay("Leather", cover, .55), lay("Paper", pages, .92)]


# ================================================================ stack of books
@piece(TO)
def book_stack():
    PG, PG2, GO = "#efe6ce", "#cbbd9a", "#d8b25a"
    books = [("#2f4a78", 25.0, 18.0, 3.7, 0.0, 0.0, -4), ("#b97a2e", 23.0, 17.0, 3.3, .6, .2, 5), ("#2c6b72", 23.6, 16.6, 3.4, -.5, -.3, -3),
             ("#98383a", 22.0, 15.8, 2.9, .5, .3, 6), ("#d8c8a4", 21.0, 15.4, 3.1, -.3, -.2, -5)]
    cov, pag, gold = [], [], []
    y = 0
    for i, (c, w, d, h, dx, dz, ry) in enumerate(books):
        t = .42
        k = [box("low", [0, t/2, 0], [w, t, d], c, round=.3), box("top", [0, h-t/2, 0], [w, t, d], c, round=.3),
             grp("spine", [cyl("s", [0, 0, 0], 1, w, c, axis="x", round=.04) | {"size": [h, w, 2.0]}, box("half", [0, 0, 5], [w+2, h+2, 10], c, mode="intersect")], at=[0, h/2, d/2-.75]),
             box("back", [0, h/2, d/2-.75], [w, h, .4], c)]
        p = [box("leaves", [0, h/2, -.35], [w-.8, h-2*t+.04, d-1.5], PG),
             box("lines", [0, h/2, -.35], [w+1, .06, d+1], PG2, mode="seam", blend=.1, repeat=lin(1, 3, 1, 0, (h-2*t)/4, 0))]
        g = [grp(f"band{j}", [cyl("s", [0, 0, 0], 1, .45, GO, axis="x") | {"size": [h+.06, .45, 2.1]}, box("half", [0, 0, 5], [2, h+2, 10], GO, mode="intersect")],
                 at=[x, h/2, d/2-.75]) for j, x in enumerate((-w/2+2.2, -w/2+3.2, w/2-2.2))]
        for tgt, shapes in ((cov, k), (pag, p), (gold, g)):
            tgt.append(grp(f"book{i}", shapes, at=[dx, round(y, 3), dz], rotate=[0, ry, 0]))
        y += h-.04
    tg = T("book_stack", ["books", "pile of books", "stacked books"], {"Cardboard": "cardboard", "Paper": "paper", "Gold": "gold"}, "surface", ["library", "school", "home"])
    tg["layers"]["Gold"]["finish"] = ["gilded"]
    return "Stack of five hardback books of different sizes, each a little askew: cloth boards with rounded spines, cream page blocks and gilt bands.", tg, \
        [lay("Cardboard", cov, .7), lay("Paper", pag, .92), lay("Gold", gold, .3, .85)]


# ================================================================ calculator
@piece(TO)
def calculator():
    SL, SL2, DK, DK2, GR, KEY, RD, BK = "#c7cad0", "#a3a7ae", "#3a3d44", "#24262b", "#a9bda0", "#50545d", "#c9646a", "#1d1f24"
    W, D = 11.4, 16.0
    y0, y1 = 1.1, 2.9       # top height at the front and at the back
    ang = math.degrees(math.atan2(y1-y0, D))
    top = lambda z: y0 + (y1-y0)*(D/2-z)/D
    def plan(n, c, g=0): return box(n, [0, 1.6, 0], [W+2*g, 3.2, D+2*g], c, bevel=.3, round=.04)
    n_ = (0, D, y1-y0)
    body = [plan("case", SL), plane("slope", n_, (0, top(0), 0), SL, 60, blend=.25), box("waist", [0, .55, 0], [W+2, .08, D+2], SL2, mode="seam", blend=.14)]
    def on(n, x, z, w, l, h, c, lift=0, **k):
        return box(n, [x, top(z)+lift, z], [w, h, l], c, rotate=[ang, 0, 0], **k)
    panel = [on("bezel", 0, -4.5, W-.5, 6.3, .34, DK, .03, bevel=.25, round=.2), on("frame", 0, -3.7, 9.0, 3.5, .3, SL, .2, round=.3, bevel=.2),
             on("glass", 0, -3.7, 8.1, 2.7, .24, GR, .32, round=.1), on("solar", 2.1, -6.6, 3.9, 1.2, .2, "#5a3f42", .2, round=.2),
             on("cell_line", 2.1, -6.6, .1, 1.2, .08, BK, .32, repeat=lin(3, 1, 1, .95, 0, 0))]
    keys = []
    xs = [-4.1, -2.05, 0, 2.05, 4.1]; zs = [-.6, 1.3, 3.2, 5.1, 6.95]
    for r, z in enumerate(zs):
        for c, x in enumerate(xs):
            if r == 4 and c == 4: continue
            col = RD if (c == 0 and r in (2, 3)) else (DK2 if r == 0 else KEY)
            w = 1.55; zc = z; l = 1.3
            if c == 4 and r == 3: zc, l = (zs[3]+zs[4])/2, 3.1
            keys.append(on(f"key{r}{c}", x, zc, w, l, .62 if r else .45, col, .14, bevel=.45, round=.4))
    tg = T("calculator", ["pocket calculator", "desk calculator", "adding machine"], {"Plastic": "plastic", "Plastic_keys": "plastic"}, "surface", ["office", "school"])
    return "Desk calculator with a sloping silver case, dark upper panel with a grey-green display and a solar strip, and rows of blank raised keys.", tg, \
        [lay("Plastic", body+panel, .35), lay("Plastic_keys", keys, .45)]


# ================================================================ desk calendar
@piece(TO)
def calendar():
    BK, BK2, WH, LN, ST, INK = "#2e3036", "#202227", "#f4f3ef", "#9ca1ab", "#bfc4cc", "#5b6472"
    W, H = 24.0, 18.0
    lean = 15.0
    s, c = math.sin(math.radians(lean)), math.cos(math.radians(lean))
    zf, top = 4.6, H*c
    def board(n, sgn, col, th=.45):
        return grp(n, [box("b", [0, H/2, 0], [W, H, th], col, round=.25)], at=[0, 0, sgn*zf], rotate=[-sgn*lean, 0, 0])
    stand = [board("front", 1, BK), board("back", -1, BK), box("base", [0, .25, 0], [W, .45, 2*zf+.3], BK2, round=.3),
             box("ridge", [0, top-.05, 0], [W, .55, 2*(zf-H*s)+.5], BK, round=.6)]
    def face(n, x, y, w, h, col, lift, **k):
        return box(n, [x, y, lift], [w, h, .14], col, **k)
    page = [face("sheet", 0, H/2+.15, W-1.4, H-1.9, WH, .32)]
    ncol, nrow = 7, 5
    cw, ch = 2.85, 2.35
    x0, y0 = -ncol*cw/2, 2.0
    lines = [face(f"v{i}", x0+i*cw, y0+nrow*ch/2, .12, nrow*ch+.12, LN, .41) for i in range(ncol+1)]
    lines += [face(f"h{j}", 0, y0+j*ch, ncol*cw+.12, .12, LN, .41) for j in range(nrow+1)]
    lines += [face("heads", 0, y0+nrow*ch+.75, 1.5, .42, INK, .41, repeat=lin(7, 1, 1, cw, 0, 0), round=.4)]
    lines += [face("day", x0+2*cw+cw/2, y0+2*ch+ch/2, cw-.55, ch-.55, "#d9675a", .42, round=.6)]
    pages = [grp("face", page+lines, at=[0, 0, zf], rotate=[-lean, 0, 0])]
    zt = zf-H*s
    coil = [grp("loops", [grp("l", [tube("t", [0, 0, 0], 1.0, .70, .24, ST, axis="x", rnd=.5)])], at=[0, top-.25, zt+.15], repeat=lin(17, 1, 1, 1.3, 0, 0))]
    tg = T("calendar", ["desk calendar", "planner", "date calendar"], {"Cardboard": "cardboard", "Paper": "paper", "Steel": "steel"}, "surface", ["office", "home"])
    return "Desk calendar standing as a tent: black card stand, a white leaf with a blank month grid and one marked day, hung on a wire spiral along the top.", tg, \
        [lay("Cardboard", stand, .8), lay("Paper", pages, .9), lay("Steel", coil, .3, .9)]


def run(name):
    d, fn = OUT[name]; d = ROOT/d
    about, tags, layers = fn()
    tags["layers"] = {l["name"]: tags["layers"].get(l["name"]) or {"material": l["name"].split("_")[0].lower()} for l in layers}
    (d/"candidates").mkdir(exist_ok=True)
    (d/"candidates/c01.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1, default=float), encoding="utf-8")


if __name__ == "__main__":
    for n in sys.argv[1:] or OUT: run(n)
