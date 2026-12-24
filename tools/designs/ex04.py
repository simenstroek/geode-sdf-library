"""EX04: Norse bear hide bench, box bed, feast table, Maori feather cloak (redos); Korean and Native American props.
Usage: python tools/designs/ex04.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import R, spl, euler, frame, rot
from he14 import braid
from he16 import up
from ex03 import shift, M, tags, V, rod, sp, aim, along, prism, bed_box_carved as _oldbed, throne_bear_hide as _oldbench

W, WL, WD, WP = "#7a4a2c", "#a06a3e", "#4a2f20", "#b98d5a"
IRON, IRON_D, BONE, DARK = "#62676d", "#44484d", "#e2d6b8", "#2b2622"
BRASS, GOLD, RED, BLK, CREAM = "#c09a45", "#c39a3c", "#a63a2b", "#2b2b2b", "#e2d6b8"
TYPES = {}
def reg(folder):
    def f(fn): TYPES[fn.__name__] = folder; return fn
    return f
def quad(n, pts, t, c, z=0, **k):
    """convex plate at depth z; points in any winding"""
    g = prism(n, pts, t, c, **k); g["at"] = [0, 0, z]; return g
def arc(cx, cy, r, a0, a1, n=9): return [(cx+r*math.cos(math.radians(a)), cy+r*math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
def ribbon(n, pts, t, c, z=0, **k):
    """plate along a path [(x, y, width)]: convex quads with round joints"""
    out = []
    for i in range(len(pts)-1):
        (x0, y0, w0), (x1, y1, w1) = pts[i], pts[i+1]; d = V(x1-x0, y1-y0); d /= np.linalg.norm(d); nn = V(-d[1], d[0])
        a, b = V(x0, y0)-d*.004, V(x1, y1)+d*.004
        out.append(prism(f"q{i}", [tuple(a+nn*w0/2), tuple(a-nn*w0/2), tuple(b-nn*w1/2), tuple(b+nn*w1/2)], t, c))
    return grp(n, out, at=[0, 0, z], **k)

# ================================================================ NORSE
@reg("norse/props/furniture")
def throne_bear_hide():
    base = _oldbench()
    wood, bone = base[2][0], None
    F, FD, FL, SK, NOSE = "#5c3d28", "#3b2517", "#7a5638", "#c29a6a", "#1d1715"
    hide, edge = [], []
    def flap(n, pts, zc, t=.026, rim=.026, c=F, mirror=False, soft=True):
        """a flat piece of pelt in the xy plane, with a pale leather edge showing around it"""
        cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
        big = [(p[0]+rim*np.sign(p[0]-cx), p[1]+rim*np.sign(p[1]-cy)) for p in pts]
        k = dict(mirror="x") if mirror else {}
        hide.append(quad(n, pts, t, c, zc+.008, **k)); edge.append(quad("e_"+n, big, t*.6, SK, zc-.002, **k))
    # ---- back of the seat: shoulders, forelegs spread wide, narrowing to the waist
    ZB = -.214
    flap("shoulders", [(-.33, .86), (.33, .86), (.25, 1.11), (-.25, 1.11)], ZB)
    flap("trunk", [(-.27, .48), (.27, .48), (.33, .88), (-.33, .88)], ZB+.001)
    flap("foreleg", [(.20, 1.04), (.20, .87), (.52, .79), (.58, .93)], ZB+.002, mirror=True)
    flap("forepaw", [(.50, .77), (.66, .70), (.76, .82), (.56, .94)], ZB+.003, mirror=True)
    spine = [sp("spine", [(0, 1.08, -.20, .02), (0, .80, -.20, .035), (0, .52, -.20, .015)], FD, .02)]
    # ---- across the seat and hind legs out to the front corners, built flat and laid down
    seat_h, seat_e = [], []
    def lay(n, pts, t=.024, rim=.026, mirror=False):
        cx = sum(p[0] for p in pts)/len(pts); cz = sum(p[1] for p in pts)/len(pts)
        big = [(p[0]+rim*np.sign(p[0]-cx), p[1]+rim*np.sign(p[1]-cz)) for p in pts]
        k = dict(mirror="x") if mirror else {}
        for tgt, q, th, c, y in ((hide, pts, t, F, .489), (edge, big, t*.6, SK, .481)):
            tgt.append(grp(n+("" if tgt is hide else "_e"), [grp("flat", [prism("p", [(a, -b) for a, b in q], th, c)], rotate=[-90, 0, 0])], at=[0, y, 0], **k))
    lay("seat", [(-.27, -.21), (.27, -.21), (.34, .305), (-.34, .305)])
    lay("hind", [(.22, -.02), (.57, .16), (.58, .305), (.26, .26)], mirror=True)
    hide.append(cyl("roll_back", [0, .494, -.205], .020, .52, F, axis="x", round=.6))
    # ---- hanging down the front: belly end, hind paws at the corners, tail between
    ZF = .318
    flap("drop", [(-.33, .50), (.33, .50), (.24, .27), (-.24, .27)], ZF)
    flap("hindpaw_leg", [(.36, .50), (.56, .50), (.62, .24), (.47, .21)], ZF+.001, mirror=True)
    flap("tail", [(-.06, .30), (.06, .30), (.035, .15), (-.035, .15)], ZF+.002)
    flap("tip_a", [(.10, .29), (.22, .29), (.17, .19), (.13, .19)], ZF+.002, mirror=True)
    for x in (.28, .0):
        pass
    hide.append(grp("rolls", [cyl("roll", [0, .492, .306], .024, .66, F, axis="x", round=.6), cyl("roll_leg", [.46, .492, .306], .022, .20, F, axis="x", round=.6, mirror="x")]))
    cuts = [box(f"notch{i}", [x, y, ZF], [.032, .070, .2], F, mode="sub", rotate=[0, 0, a]) for i, (x, y, a) in enumerate(((-.19, .27, 20), (-.09, .265, -18), (.09, .265, 18), (.19, .27, -20)))]
    hide += [grp("tufts", [sp(f"t{i}", [(x, y, ZF+.022, .006), (x+.008, y-.07, ZF+.024, .014), (x+.002, y-.11, ZF+.02, .006)], FL) for i, (x, y) in enumerate(((-.17, .46), (.0, .43), (.16, .47), (-.07, .38), (.09, .37)))])]
    hide += [sp(f"b{i}", [(x, y, -.198, .006), (x*1.06, y-.08, -.197, .013), (x*1.1, y-.12, -.199, .006)], FL) for i, (x, y) in enumerate(((-.19, 1.0), (.17, .98), (-.13, .76), (.15, .72), (.0, .66)))]
    claws = []
    for i, (x, y) in enumerate(((.69, .715), (.735, .755), (.765, .805))):
        claws.append(sp(f"fc{i}", [(x-.012, y+.012, ZB+.018, .016), (x+.014, y-.014, ZB+.026, .011), (x+.028, y-.035, ZB+.02, .006)], BONE, mirror="x"))
    for i, x in enumerate((.49, .535, .58)):
        claws.append(sp(f"hc{i}", [(x, .235+i*.012, ZF+.012, .016), (x+.006, .200+i*.012, ZF+.030, .011), (x+.008, .178+i*.012, ZF+.022, .006)], BONE, mirror="x"))
    # ---- the head: flattened, lying on top of the back rail, chin down, muzzle over the front
    k = [ball("skull", [0, 0, 0], [.32, .15, .24], F), ball("cheek", [.11, -.025, .03], [.16, .09, .17], F, mirror="x", blend=.03),
         ball("brow", [.065, .045, .075], [.10, .055, .09], F, mirror="x", blend=.025),
         ball("ear", [.14, .065, -.06], [.11, .10, .040], F, mirror="x", rotate=[-20, 0, -18]),
         ball("ear_in", [.142, .070, -.036], [.062, .056, .030], FD, mode="sub", mirror="x"),
         box("eye", [.070, .022, .118], [.062, .012, .05], NOSE, mode="sub", mirror="x", rotate=[0, 0, 14])]
    muz = [ball("snout", [0, -.025, .155], [.15, .095, .22], SK, blend=.02), ball("lip", [0, -.052, .150], [.165, .045, .20], SK, blend=.01),
           box("mouth", [0, -.050, .23], [.2, .010, .14], NOSE, mode="sub")]
    nose = [ball("nose", [0, -.002, .258], [.085, .058, .048], NOSE), ball("eyelid", [.070, .020, .112], [.045, .018, .024], NOSE, mirror="x", rotate=[0, 0, 14])]
    head = dict(at=[0, 1.145, -.235], rotate=[14, 0, 0])
    hide.append(grp("head", k, **head))
    hide.append(sp("neck", [(0, 1.085, -.205, .06), (0, 1.12, -.235, .065)], F, .03))
    return ("A broad carved oak bench; a whole bear pelt, flat and empty, is spread over back and seat with a pale leather edge all round: forelegs out flat across the backrest, hind legs to the front corners, tail hanging, the flattened head with shut eyes resting on the top rail.",
            tags("bench", ["throne", "bear hide seat", "viking bench", "chieftain seat", "fur chair"], {"Wood": M("oak", finish=["carved"]), "Fur": M("fur"), "Fur_muzzle": M("fur"), "Leather": M("leather"), "Leather_nose": M("leather"), "Bone": M("bone")}, setting=["home", "palace"]),
            [wood, L("Fur", hide+spine+cuts, .95), L("Fur_muzzle", [grp("m", muz, **head)], .9), L("Leather", edge, .7), L("Leather_nose", [grp("n", nose, **head)], .45), L("Bone", claws, .5)])

@reg("norse/props/furniture")
def bed_box_carved():
    old = _oldbed(); Z = .50
    wood = [box("post", [.99, .34, Z], [.14, .68, .14], W, bevel=.12, mirror="xz"),
            box("post_cap", [.99, .70, Z], [.165, .05, .165], WD, bevel=.3, mirror="xz"),
            box("side", [0, .34, Z], [1.90, .26, .07], W, mirror="z"), box("side_rail", [0, .48, Z], [1.90, .05, .10], WL, bevel=.25, mirror="z"),
            box("side_line", [0, .235, Z+.035], [1.80, .014, .03], WD, mode="sub"),
            box("end", [.99, .40, 0], [.06, .42, .94], W, mirror="x"), box("end_cap", [.99, .62, 0], [.09, .05, .94], WL, bevel=.25, mirror="x"),
            box("slats", [0, .26, 0], [1.92, .05, .96], WD)]
    wood += braid("side_knot", lambda u, v, h: (u, .345+v, Z+.035+h), -.86, .86, .060, .022, 8, WP, mirror="z")
    wood += braid("end_knot", lambda u, v, h: (1.02+h, .40+v, u), -.38, .38, .070, .024, 4, WP, mirror="x")
    # two tall boards at each end, crossing, each ending in a beast head that looks outward
    for e, sx in (("head", -1), ("foot", 1)):
        top = 1.42 if sx < 0 else 1.30
        for j, s in enumerate((1, -1)):
            x = sx*(1.055+.030*j)          # the two boards lie face to face
            a, b = V(x, .30, -s*.52), V(x, top, s*.30)
            d = b-a; ln = float(np.linalg.norm(d)); ang = math.degrees(math.atan2(d[2], d[1])); mid = (a+b)/2
            wood.append(grp(f"{e}board{j}", [box("plank", [0, 0, 0], [.055, ln, .15], W if j == 0 else WL, round=.15),
                                             box("groove", [0, 0, .045], [.2, ln-.12, .016], WD, mode="sub"), box("groove_b", [0, 0, -.045], [.2, ln-.12, .016], WD, mode="sub"),
                                             cyl("peg", [sx*.028, 0, 0], .020, .03, WD, axis="x", round=.4, repeat=lin(1, 4, 1, 0, .28, 0))], at=R(mid), rotate=[ang, 0, 0]))
            q = [ball("skull", [0, .0, .02], [.085, .17, .18], WL), ball("muzzle", [0, -.010, .12], [.072, .11, .17], WL, blend=.025),
                 ball("snout_tip", [0, .030, .19], [.076, .085, .085], WL, blend=.015),
                 box("mouth", [0, -.030, .17], [.2, .026, .17], WD, mode="sub", rotate=[10, 0, 0]),
                 sp("mane", [(0, .06, .03, .030), (0, .14, -.04, .028), (0, .15, -.12, .018), (0, .10, -.14, .012)], WL, .01),
                 sp("beard", [(0, -.06, .02, .028), (0, -.15, -.01, .020), (0, -.16, -.08, .012)], WL, .01),
                 ball("eye_hole", [.045, .025, .045], [.04, .055, .055], WD, mode="sub"), ball("eye_hole2", [-.045, .025, .045], [.04, .055, .055], WD, mode="sub"),
                 ball("eye", [.032, .025, .045], [.028]*3, WD), ball("eye2", [-.032, .025, .045], [.028]*3, WD)]
            wood.append(grp(f"{e}beast{j}", up(q, 1.25), at=[x, top+.03, s*.33], **({} if s > 0 else {"rotate": [0, 180, 0]})))
    layers = [L("Wood", wood, .7)] + [l for l in old[2][1:] if l["name"] != "Wool"]
    pillow = [ball("p", [-.70, .61, 0], [.42, .19, .74], "#a3432f"), box("core", [-.70, .605, 0], [.30, .12, .68], "#a3432f", round=.8, blend=.05),
              box("stripe", [-.70, .62, .24], [.6, .4, .05], "#d9b25a", mode="seam", blend=.012, mirror="z")]
    blanket = [box("cloth", [-.20, .575, 0], [.46, .06, .955], "#3f5f72", round=.6), box("fall", [-.20, .48, .515], [.46, .22, .045], "#3f5f72", round=.5, mirror="z", blend=.02),
               box("fold", [-.40, .60, 0], [.10, .06, .95], "#d9b25a", round=.7)]
    layers += [L("Wool", pillow, .85), L("Wool_blanket", blanket, .9)]
    layers = [l for l in layers if l["name"] != "Fur_fleece"]
    return ("A box bed: low posts, plaited carved sides, and at each end two tall carved boards crossing in an X and ending in open-mouthed beast heads; mattress, red pillow, a blue wool blanket and a heavy brown fur.",
            tags("bed", ["viking bed", "ship bed", "carved bed", "box bed", "fur bed"], {"Wood": M("oak", finish=["carved"]), "Linen": M("linen"), "Fur": M("fur"), "Wool": M("wool"), "Wool_blanket": M("wool")}, setting=["bedroom", "home"]), layers)

@reg("norse/props/furniture")
def table_feast_long():
    H = .78
    wood = [box("top", [0, H-.035, 0], [2.60, .07, 1.0], WL, bevel=.08), box("plank", [0, H, 0], [3, .02, .008], WD, mode="seam", blend=.008, repeat=lin(1, 1, 4, 0, 0, .25)),
            box("batten", [1.24, H-.035, 0], [.09, .09, 1.03], W, bevel=.2, mirror="x")]
    wood += [grp("trestle", [box("foot", [0, .05, 0], [.16, .10, .86], W, bevel=.2), grp("turned", [prism("low", [(-.30, .08), (.30, .08), (.17, .42), (-.17, .42)], .10, W), prism("high", [(-.17, .40), (.17, .40), (.27, .715), (-.27, .715)], .10, W)], rotate=[0, 90, 0]),
                             box("head", [0, .70, 0], [.14, .07, .84], W, bevel=.2)], at=[.90, 0, 0], mirror="x"),
             box("stretcher", [0, .30, 0], [2.08, .12, .08], W, bevel=.1), box("wedge", [1.0, .30, 0], [.05, .22, .05], WD, bevel=.2, mirror="x")]
    y = H
    cloth = [box("runner", [0, y+.006, 0], [2.64, .016, .50], "#8e2f28"), box("fall", [1.318, y-.12, 0], [.018, .26, .50], "#8e2f28", mirror="x"),
             box("line", [0, y+.012, .20], [2.66, .018, .035], "#d9b25a", mirror="z"), box("line_f", [1.322, y-.12, .20], [.022, .26, .035], "#d9b25a", mirror="xz")]
    y = H+.014
    def plate(n, x, z, r, c=W, h=.035): return grp(n, [cyl("d", [0, h/2, 0], r, h, c, round=.3), cyl("w", [0, h+.008, 0], r*.80, .03, WD, mode="sub")], at=[x, y, z])
    wood += [grp("platter", [box("b", [0, .025, 0], [.76, .05, .42], W, round=.6), box("w", [0, .06, 0], [.66, .03, .33], WD, mode="sub", round=.6)], at=[0, y, .06])]
    MEAT, CRISP = "#a4512a", "#6b2c16"
    meat = [grp("roast", [ball("body", [-.02, .17, 0], [.44, .27, .30], MEAT), ball("ham", [.12, .18, 0], [.27, .29, .28], MEAT, blend=.04),
                          box("score", [-.06, .31, 0], [.018, .09, .5], CRISP, mode="sub", rotate=[0, 30, 0], repeat=lin(4, 1, 1, .085)),
                          sp("shank", [(-.18, .16, .02, .075), (-.29, .18, .05, .042)], MEAT, .03)], at=[0, y, .06])]
    bone = [sp("shankbone", [(-.29, y+.18, .11, .035), (-.39, y+.23, .15, .032)], BONE), ball("knuckle", [-.40, y+.245, .155], [.09, .085, .085], BONE)]
    BR, BRD = "#d29a50", "#8a5426"
    def loaf(n, x, yy, z, r, tilt=0):
        return grp(n, [ball("loaf", [0, r*.45, 0], [2*r, r*1.2, 2*r], BR), box("flat", [0, -.5, 0], [1, 1, 1], BR, mode="sub"), box("slash", [0, r*1.08, 0], [r*1.5, r*.30, r*.13], BRD, mode="sub", rotate=[0, 35, 0], repeat=lin(1, 1, 3, 0, 0, r*.45))], at=[x, yy, z], rotate=[0, tilt, 0])
    wood += [plate("breadboard", -.95, .17, .26)]
    bread = [loaf("b1", -1.02, y+.02, .13, .155), loaf("b2", -.79, y+.02, .28, .115, 40)]
    CH = "#e8b83e"
    cheese = [grp("wheel", [cyl("c", [0, .065, 0], .165, .13, CH, round=.15), prism_wedge("cut", CH)], at=[-.55, y, -.20]),
              grp("piece", [prism_tri("t", CH)], at=[-.33, y+.001, -.30], rotate=[0, 30, 0])]
    # a big bowl heaped with apples
    wood += [grp("fruitbowl", [lathe("o", [0, 0, 0], [[.09, 0], [.13, .012], [.19, .06], [.215, .13]], W), ball("in", [0, .17, 0], [.38, .22, .38], WD, mode="sub")], at=[.92, y, -.12])]
    AP = [(.86, .12, -.18, "#b8362a"), (.99, .12, -.17, "#8fae3a"), (.93, .12, -.04, "#b8362a"), (.82, .12, -.07, "#d6a233"), (1.04, .12, -.07, "#b8362a"), (.92, .21, -.13, "#c5452c"), (.99, .19, -.09, "#8fae3a")]
    fruit = [ball(f"apple{i}", [x, y+h, z], [.125, .115, .125], c) for i, (x, h, z, c) in enumerate(AP)]+[rod(f"stalk{i}", (x, y+h+.03, z), (x+.012, y+h+.09, z), .012, WD) for i, (x, h, z, c) in enumerate(AP[5:])]
    # fish on a board
    wood += [box("fishboard", [.66, y+.018, .27], [.56, .036, .34], W, bevel=.3)]
    FS, FSD = "#9fb0b8", "#5d7280"
    fish = []
    for i, (z, s) in enumerate(((.19, 1), (.34, -1))):
        k = [ball("body", [0, 0, 0], [.36, .075, .11], FS), ball("back", [0, .012, -.018], [.30, .062, .07], FSD, blend=.01),
             prism_fish("tail", FSD), ball("eye", [.125, .030, .012], [.030]*3, DARK), box("gill", [.085, .03, 0], [.012, .06, .2], FSD, mode="sub")]
        fish.append(grp(f"fish{i}", k, at=[.66, y+.068, z], **({} if s > 0 else {"rotate": [0, 180, 0]})))
    # drinking horns in stands
    HC, HC2 = "#e4d3a4", "#5a4028"
    horns, iron = [], []
    for i, (x, z, a) in enumerate(((-.34, .33, 15), (.36, -.30, 195))):
        k = [sp("tip", [(-.19, .11, 0, .020), (-.14, .065, 0, .030), (-.06, .08, 0, .040)], HC2), sp("horn", [(-.07, .078, 0, .037), (.03, .13, 0, .054), (.09, .23, 0, .066), (.10, .33, 0, .072)], HC),
             cyl("rim", [.102, .345, 0], .078, .045, HC2, rotate=[0, 0, -4]), cyl("mouth", [.103, .39, 0], .055, .12, HC2, mode="sub", rotate=[0, 0, -4])]
        horns.append(grp(f"horn{i}", k, at=[x, y, z], rotate=[0, a, 0]))
        iron.append(grp(f"stand{i}", [grp("ring", [cyl("o", [.05, .17, 0], .082, .05, IRON, round=.3), cyl("i", [.05, .17, 0], .056, .1, IRON, mode="sub")]),
                                      sp("legs", [(.05, .17, .066, .018), (.08, .08, .10, .018), (.095, .012, .115, .022)], IRON, mirror="z"), sp("leg_b", [(-.015, .17, 0, .018), (-.07, .08, 0, .018), (-.09, .012, 0, .022)], IRON)], at=[x, y, z], rotate=[0, a, 0]))
    # two jugs
    clay = []
    for i, (x, z, a) in enumerate(((-.36, .0, 160), (.45, .02, 20))):
        prof = [[.07, 0], [.095, .015], [.125, .08], [.128, .14], [.105, .21], [.065, .26], [.056, .30], [.070, .345], [.076, .36]]
        clay.append(grp(f"jug{i}", [lathe("body", [0, 0, 0], prof, "#a95f3c"), cyl("mouth", [0, .36, 0], .046, .12, "#4a2a1c", mode="sub"),
                                    cyl("band", [0, .20, 0], .15, .016, "#d9b98a", mode="seam", blend=.008),
                                    sp("handle", [(.060, .31, 0, .020), (.145, .29, 0, .024), (.155, .20, 0, .024), (.110, .13, 0, .022)], "#a95f3c")], at=[x, y, z], rotate=[0, a, 0]))
    wax, sockets = [], {}
    for i, x in enumerate((-.66, .66)):
        z = -.14
        iron.append(grp(f"holder{i}", [cyl("base", [0, .018, 0], .115, .036, BRASS, round=.3), cyl("stem", [0, .17, 0], .028, .30, BRASS), ball("knop", [0, .16, 0], [.085, .065, .085], BRASS),
                                       cyl("pan", [0, .325, 0], .09, .025, BRASS, round=.3), cyl("cup", [0, .355, 0], .050, .045, BRASS, round=.2)], at=[x, y, z]))
        wax += [cyl(f"candle{i}", [x, y+.48, z], .040, .23, "#efe4bc", round=.25), ball(f"drip{i}", [x+.033, y+.545, z+.015], [.026, .085, .026], "#efe4bc"), cyl(f"wick{i}", [x, y+.605, z], .013, .05, DARK)]
        sockets[f"flame_{i+1}"] = {"for": "fire", "at": [x, round(y+.625, 3), z], "size": .03}
    return ("A long trestle table laid for a feast: red runner, a big scored roast with its shank bone on a platter, loaves, a cut cheese wheel, a heaped apple bowl, two fish on a board, two drinking horns in stands, two clay jugs and two tall brass candlesticks with flame sockets.",
            tags("table", ["feast table", "banquet table", "trestle table", "viking table", "dining table"], {"Wood": M("oak"), "Linen": M("linen"), "Meat": M("meat"), "Bone": M("bone"), "Bread": M("bread"), "Cheese": M("cheese"), "Fruit": M("fruit"), "Fish": M("fish_flesh"), "Horn": M("horn"), "Iron": M("wrought_iron", hollow=True), "Brass": M("brass", hollow=True), "Terracotta": M("terracotta", hollow=True), "Wax": M("wax")}, setting=["home", "tavern", "palace"], sockets=sockets),
            [L("Wood", wood, .7), L("Linen", cloth, .9), L("Meat", meat, .3), L("Bone", bone, .5), L("Bread", bread, .75), L("Cheese", cheese, .55), L("Fruit", fruit, .3), L("Fish", fish, .35), L("Horn", horns, .25),
             L("Iron", iron[:2], .45, .8), L("Brass", iron[2:], .3, .9), L("Terracotta", clay, .45), L("Wax", wax, .5)])
def prism_wedge(n, c): return box(n, [.11, .08, .11], [.2, .3, .2], c, mode="sub", rotate=[0, 45, 0])
def prism_tri(n, c): return grp(n, [box("b", [0, .06, 0], [.17, .12, .11], c), box("s", [0, .06, .105], [.35, .3, .12], c, mode="sub", rotate=[0, 17, 0]), box("s2", [0, .06, -.105], [.35, .3, .12], c, mode="sub", rotate=[0, -17, 0])])
def prism_fish(n, c): return grp(n, [box("fin", [-.19, 0, 0], [.09, .028, .11], c), box("v", [-.25, 0, 0], [.07, .1, .07], c, mode="sub", rotate=[0, 45, 0])])

# ================================================================ MAORI
@reg("maori/props/clothing")
def cloak_feather():
    FL1, FL2, MW = "#c9a86a", "#8a6a3a", "#7a4a2c"
    YT, YB = 1.36, .22
    def half(y): return .36+.20*((YT-y)/(YT-YB))
    def zf(x, y):                                   # hanging folds, deeper towards the hem; ends wrap back
        t = (YT-y)/(YT-YB); u = x/half(y)
        return .075+(.012+.045*t)*math.cos(u*math.pi*3.2)-.11*u*u
    def nrm(x, y):
        e = .004; return np.array([-(zf(x+e, y)-zf(x-e, y))/(2*e), -(zf(x, y+e)-zf(x, y-e))/(2*e), 1.0])
    back, n = [], 22
    for i in range(n):
        u = -1+2*(i+.5)/n
        pts = [(u*(half(y)-.028), y, zf(u*half(y), y)-.030) for y in (YT, (YT+YB)/2, YB)]
        back.append(sp(f"strip{i}", [(*p, .032) for p in pts], "#8f7348"))
    cols = {"b": ("Feather", "#80522f"), "d": ("Feather_dark", "#59371f"), "w": ("Feather_white", "#ece4d0"), "t": ("Feather_blue", "#2f8f96"), "o": ("Feather_orange", "#d8752a")}
    lay = {k: [] for k in cols}
    rows = 13; dy = (YT-.06-(YB+.20))/(rows-1)
    for j in range(rows):
        y = YB+.205+j*dy
        step = 2*half(y)/int(round(2*half(y)/.070))
        for i in range(12):
            x = i*step if j % 2 else (i+.5)*step
            if x > half(y)-.015: break
            key = "b" if j % 2 else "d"
            # diamonds of colour, three across, staggered in three bands
            for bj, br, offs, ck in ((10, 2, (-.19, .19), "w"), (6, 2, (-.34, 0, .34), "t"), (2, 2, (-.22, .22), "o")):
                for cx in offs:
                    if abs(x-cx*half(y)*2.1/1.0*.62)/.068+abs(j-bj)/1.15 <= 1.55: key = ck
            nn = nrm(x, y); nn /= np.linalg.norm(nn); p = V(x, y, zf(x, y))+nn*(.014+.004*(j % 2))
            lay[key].append(S("sphere", "f", R(p), [.092, .17, .032], cols[key][1], rotate=frame(nn, (0, 1, 0), -7)))
    # taniko borders that follow the folds: a black ground with white and red triangles
    black, white, red = [], [], []
    def on(x, y, d=0): nn = nrm(x, y); nn /= np.linalg.norm(nn); return V(x, y, zf(x, y))+nn*d, nn
    def band(y0, h, d, c, name, out, th=.03):
        pts = [on(x, y0, d)[0] for x in np.linspace(-half(y0), half(y0), 40)]
        for i in range(len(pts)-1):
            a, b = pts[i], pts[i+1]; mid = (a+b)/2; dv = b-a
            out.append(box(f"{name}{i}", R(mid), [float(np.linalg.norm(dv))+.012, h, th], c, rotate=[0, math.degrees(-math.atan2(dv[2], dv[0])), 0]))
    band(YB+.075, .17, .012, BLK, "bot", black); band(YT+.005, .085, .022, BLK, "top", black)
    band(YB+.158, .020, .030, "#e8e0cb", "lw", white); band(YB+.006, .022, .030, RED, "lr", red); band(YT-.025, .022, .045, RED, "cr", red)
    cnt = 11
    for i in range(cnt):
        x = -half(YB+.09)+(i+.5)*2*half(YB+.09)/cnt
        for dx, yy, c, out, s in ((0, YB+.075, "#e8e0cb", white, .068), (2*half(YB+.09)/cnt/2, YB+.105, RED, red, .050)):
            if x+dx > half(yy)-.03: continue
            p, nn = on(x+dx, yy, .026); out.append(box(f"tri{i}", R(p), [s, s, .022], c, rotate=frame(nn, (1, 1, 0))))
        xt = -half(YT)+(i+.5)*2*half(YT)/cnt; p, nn = on(xt, YT+.012, .034); white.append(box(f"ct{i}", R(p), [.030, .030, .02], "#e8e0cb", rotate=frame(nn, (1, 1, 0))))
    for s in (-1, 1):                                                  # side borders
        pts = [on(s*(half(y)-.012), y, .03)[0] for y in np.linspace(YB+.01, YT, 9)]
        black.append(sp(f"side{s}", [(*p, .024) for p in pts], BLK))
    fringe = [sp(f"fr{i}", [(x, YB+.02, zf(x, YB)-.008, .013), (x*1.01, YB-.11, zf(x, YB)-.004, .012)], FL1) for i, x in enumerate(np.linspace(-half(YB)+.01, half(YB)-.01, 36))]
    wood = [rod("pole", (0, 0, -.11), (0, YT+.06, -.11), .035, MW, round=.3), rod("bar", (-.44, YT+.02, -.09), (.44, YT+.02, -.09), .030, MW, round=.4),
            ball("finial", [0, YT+.135, -.11], [.11, .15, .11], WL), ball("end", [.45, YT+.02, -.09], [.09]*3, WL, mirror="x"),
            box("foot", [0, .034, -.09], [.74, .068, .14], MW, bevel=.2), box("foot_z", [0, .034, -.09], [.14, .068, .54], MW, bevel=.2),
            box("cuts", [0, .07, -.09], [.018, .02, .6], WD, mode="sub", repeat=lin(8, 1, 1, .085))]
    ties = [sp("cord", [(-.30, YT, -.02, .018), (-.14, YT+.085, .06, .016), (0, YT-.02, .165, .017)], FL1, mirror="x"),
            sp("cord_end", [(0, YT-.02, .165, .024), (.02, YT-.13, .178, .015), (.035, YT-.21, .172, .018)], FL1)]
    mats = {"Flax": M("flax"), "Flax_black": M("flax", finish=["painted"]), "Flax_white": M("flax", finish=["painted"]), "Flax_red": M("flax", finish=["painted"]), "Flax_fringe": M("flax"), "Wood": M("lumber", finish=["carved"])}
    mats.update({v[0]: M("feather") for v in cols.values()})
    return ("A feather cloak on a carved stand: a folded flax ground wholly covered by overlapping rows of brown feathers with diamonds of white, blue-green and orange, black taniko borders with white and red triangles, a flax fringe and neck ties.",
            tags("cloak", ["kahu huruhuru", "feather cloak", "kiwi cloak", "cape", "chief's cloak"], mats, setting=["home", "palace"]),
            [L("Flax", back, .9)]+[L(cols[k][0], [grp("half", lay[k], mirror="x")], .75) for k in cols]+[L("Flax_black", black, .8), L("Flax_white", white, .8), L("Flax_red", red, .8), L("Flax_fringe", fringe+ties, .85), L("Wood", wood, .65)])

exec((ROOT / "tools/designs/ex04_korea.py").read_text(encoding="utf8")) if (ROOT / "tools/designs/ex04_korea.py").exists() else None

def main(names):
    memo = ROOT / "_scratch/ex04/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in names:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
    print(" ".join(f"{TYPES[t]}/{t}:{nums[t]}" for t in names))


if __name__ == "__main__":
    main(sys.argv[1:] or list(TYPES))
