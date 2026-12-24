"""SH31: Indian props. Usage: python tools/designs/sh31.py [type ...]  (writes candidates/cNN.json, reusing the number it made)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, almond, L
from kr01 import spl, nspline, turned
from sh30 import M, tags, sock, P, r4, sn, cs, turn, hoop, cavity, at_, rod, BR, BR_L, BR_D, BR_IN, TC, TC_L, TC_D, WICK, wedge

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "indian/props/"+p; FUN[t] = fn; return fn
    return f
TK, TKL, TKD = "#7a4a2c", "#94603a", "#4f2f1d"
def path(n, pts, c, **k): return spl(n, [P(*p) for p in pts], c, **k)
def lerp(a, b, t): return tuple(p+(q-p)*t for p, q in zip(a, b))

# ================================================================= part 1
@design("lighting/diya_five")
def diya_five():
    R, H = .14, .12
    A = [36+72*i for i in range(5)]
    tip = R*1.30
    s = [turn("bowl", [(R*.50, 0), (R*.54, H*.10), (R*.50, H*.14), (R*.72, H*.28), (R*.90, H*.50), (R*.99, H*.74), (R, H*.90), (R, H)], TC),
         hoop("rim_roll", H*.95, R*.955, .024, TC_L)]
    for i, a in enumerate(A):
        s.append(wedge(f"spout{i}", a, tip, 29, [(R*.6, H*.42), (R*.95, H*.66), (tip*1.02, H*.97)], TC, z0=R*.75, blend=.004))
        s += [rod(f"lip_l{i}", at_(a-9.5, R*.97, H*.95), at_(a, tip-.01, H*.95), .011, TC_L, 1, blend=.003), rod(f"lip_r{i}", at_(a+9.5, R*.97, H*.95), at_(a, tip-.01, H*.95), .011, TC_L, 1, blend=.003)]
    s += [turn("hollow", [(0, H*.30), (R*.45, H*.33), (R*.68, H*.50), (R*.80, H*.72), (R*.86, H*1.0), (R*.87, H*1.4)], TC_D, mode="sub")]
    for i, a in enumerate(A):
        s.append(wedge(f"channel{i}", a, tip-.034, 27, [(R*.45, H*.45), (R*.75, H*.66), (tip, H*.80), (tip*1.1, H*1.3)], TC_D, z0=R*.6, mode="sub", blend=.006))
    s += [hoop("line", H*.60, R*.945, .006, TC_D), ball("stamp", [0, H*.74, 0], [.015, .015, .015], TC_D, mode="sub", repeat=rad(36, r4(R*1.0)))]
    w, so = [], {}
    for i, a in enumerate(A):
        w += [rod(f"wick{i}", at_(a, R*.66, H*.68), at_(a, tip-.05, H*.92), .0075, WICK), ball(f"char{i}", at_(a, tip-.05, H*.93), .016, "#3a3026")]
        so[f"flame_{i+1}"] = sock("fire", at_(a, tip-.05, H*1.0), .03)
    so["oil"] = sock("oil", [0, H*.66, 0], R*1.4)
    about = "Mass: a round thrown terracotta bowl on a foot, its rolled rim pinched into five small spouts. Cut: the oil well, a groove through each spout, stamped dots. Added: five cotton wicks lying into the spouts."
    return about, tags("oil_lamp", ["five wick lamp", "panch diya", "clay lamp", "diwali lamp", "aarti lamp"], "surface", {"Terracotta": M("terracotta"), "Cotton": M("cotton")}, scale=2,
                       sockets=so, setting=["home", "temple", "festival"]), [L("Terracotta", s, .85), L("Cotton", w, .9)]

@design("instruments/veena")
def veena():
    W, WL, WD, IV = "#9a5a2e", "#b06d38", "#5a3018", "#e6d8b8"
    kx, H = -.42, .25
    def tear(n, r, d, y0, y1, c):
        th = math.degrees(math.asin(r/d)); xt = r*r/d; zt = r*math.sqrt(1-(r/d)**2)
        return grp(n, [box("fill", [(xt+d)/2, (y0+y1)/2, 0], [d-xt, y1-y0, 2*zt], c),
                       grp("cut_a", [box("half", [0, (y0+y1)/2, -.4], [2, 1, .8], c)], at=[d, 0, .024], rotate=[0, th-4, 0], mode="intersect"),
                       grp("cut_b", [box("half", [0, (y0+y1)/2, .4], [2, 1, .8], c)], at=[d, 0, -.024], rotate=[0, -th+4, 0], mode="intersect")], at=[kx, 0, 0])
    wood = [lathe("kudam", [kx, 0, 0], [[.07, 0], [.15, .02], [.205, .065], [.232, .125], [.232, .18], [.222, .228], [.21, H]], W), tear("shoulders", .21, .37, .14, H, W),
            ring("kudam_band", .118, .132, .245, .228, WD, at=[kx, 0, 0]),
            box("neck", [.10, .222, 0], [.86, .066, .088], W, round=.3), cyl("heel", [kx+.16, .215, 0], .062, .08, W, round=.3, blend=.02),
            box("pegbox", [.60, .232, 0], [.17, .085, .094], W, round=.25), box("peg_slot", [.60, .275, 0], [.12, .05, .045], WD, mode="sub"),
            cyl("gourd_neck", [.40, .175, 0], .026, .06, WD), ball("gourd", [.40, .095, 0], [.25, .20, .25], WL),
            hoop("gourd_rim", .012, .045, .024, WD, at=[0, 0, 0]) if False else cyl("gourd_foot", [.40, .012, 0], .045, .024, WD, round=.2),
            ring("gourd_band", .088, .102, .15, .122, WD, at=[.40, 0, 0]), cyl("gourd_cap", [.40, .183, 0], .048, .022, WD, round=.3),
            # yali head
            path("throat", [(.66, .235, 0, .042), (.71, .235, 0, .037), (.745, .265, 0, .04)], W, blend=.012),
            ball("skull", [.755, .29, 0], [.09, .082, .078], W, blend=.015),
            box("upper_jaw", [.805, .285, 0], [.075, .032, .056], W, round=.5, rotate=[0, 0, 8], blend=.012),
            box("lower_jaw", [.79, .238, 0], [.072, .022, .044], W, round=.5, rotate=[0, 0, -22], blend=.008),
            ball("nose_curl", [.836, .308, 0], [.036, .036, .04], WL),
            ball("eye", [.772, .308, .036], [.026, .026, .022], IV, mirror="z"), ball("pupil", [.776, .309, .047], [.012, .012, .01], "#2b1a10", mirror="z"),
            path("horn", [(.755, .32, .022, .013), (.72, .355, .03, .011), (.69, .345, .034, .01)], WL, mirror="z"),
            path("crest", [(.73, .325, 0, .016), (.70, .345, 0, .012), (.68, .315, 0, .012), (.70, .30, 0, .01)], WL),
            path("tongue", [(.77, .258, 0, .01), (.825, .252, 0, .01), (.838, .268, 0, .01)], "#a63a2b")]
    top = [cyl("rim", [kx, H+.006, 0], .216, .018, IV, round=.15), tear("rim_neck", .216, .385, H-.003, H+.015, IV), cyl("board", [kx, H+.01, 0], .196, .018, WL, round=.15), tear("board_neck", .196, .35, H+.001, H+.019, WL)]
    ivory = [grp("rosette", [cyl("o", [0, 0, 0], .030, .012, IV, round=.2), ball("hole", [0, .008, 0], .016, WD, mode="sub"), ball("dot", [0, .004, 0], .010, IV)], at=[kx+.03, H+.017, z]) for z in (.115, -.115)]
    brass = [box("bridge_foot", [kx-.02, H+.024, 0], [.05, .02, .085], BR, round=.2), box("bridge", [kx-.02, H+.040, 0], [.022, .022, .075], BR_L, round=.2),
             box("tail", [kx-.14, H+.022, 0], [.055, .022, .06], BR, round=.3), box("fret", [.115, .2625, 0], [.012, .022, .08], BR_L, round=.3, repeat=lin(24, 1, 1, .029, 0, 0)),
             box("nut", [.505, .272, 0], [.02, .036, .082], IV, round=.2)]
    strings = []
    for i, z in enumerate((-.027, -.009, .009, .027)):
        strings += [rod(f"string{i}", (kx-.02, H+.052, z), (.505, .292, z*.85), .0048, "#cfd2d4"), rod(f"tailstr{i}", (kx-.14, H+.03, z*.8), (kx-.02, H+.052, z), .0048, "#cfd2d4")]
        strings += [rod(f"headstr{i}", (.505, .292, z*.85), (.555+.028*i, .262, z*.5), .0048, "#cfd2d4")]
    def peg(n, x, y, z0, z1): return [rod(n, (x, y, z0), (x, y, z1), .012, WD, .2), ball(n+"_knob", [x, y, z1], [.055, .055, .032], WD), ball(n+"_tip", [x, y, z1+(.016 if z1 > z0 else -.016)], .018, IV)]
    pegs = []
    for i, x in enumerate((.548, .586, .624, .66)): pegs += peg(f"peg{i}", x, .232, 0, .12 if i % 2 == 0 else -.12)
    for i, x in enumerate((.07, .20, .33)): pegs += peg(f"drone{i}", x, .21, .03, .088)
    about = "Mass: a turned round main body with a flat soundboard, a long neck with peg box and a curled yali (dragon) head, a second gourd under the neck so it lies on its two gourds. Added: 24 brass frets, four strings over bridge and nut, four pegs, three drone pegs, two ivory rosettes."
    return about, tags("veena", ["vina", "sitar", "lute", "string instrument", "saraswati veena"], "surface", {"Wood": M("lumber", "polished", hollow=True), "Wood_top": M("lumber", "polished"), "Ivory": M("bone"), "Brass": M("brass", "polished"), "Steel": M("steel")},
                       setting=["temple", "palace", "home"]), [L("Wood", wood+pegs, .45), L("Wood_top", top, .4), L("Ivory", ivory, .5), L("Brass", brass, .3, 1), L("Steel", strings, .3, 1)]

@design("instruments/dholak")
def dholak():
    f = nspline([(-.27, .152), (-.16, .19), (-.02, .212), (.12, .196), (.27, .156)])
    cy = .228
    xs = [-.265+.53*i/18 for i in range(19)]
    bar = [lathe("barrel", [0, 0, 0], [[r4(f(x)), r4(x)] for x in xs], TK)]
    bar += [hoop(f"band{i}", x, f(x)+.001, .012, TKD) for i, x in enumerate((-.19, -.075, .075, .19))]
    wood = [grp("shell", bar, at=[0, cy, 0], rotate=[0, 0, -90])]
    hide = []
    for n, x, r, spot in (("a", .277, .166, True), ("b", -.277, .162, False)):
        h = [cyl("skin", [0, 0, 0], r-.012, .024, "#ddc9a0", round=.1), ring("hoop", -.022, .022, r+.008, r-.022, "#c9a876", round=.5)]
        if spot: h.append(cyl("spot", [0, .011, 0], .062, .008, "#3b3430", round=.1))
        else: h.append(ring("mark", .008, .016, .07, .055, "#b89a68"))
        hide.append(grp("head_"+n, h, at=[x, cy, 0], rotate=[0, 0, -90 if x > 0 else 90]))
    ROPE = "#e3d6ae"
    pt = lambda x, r, a: (x, cy+r*cs(a), r*sn(a))
    ropes, rings = [], []
    n = 7
    st = 360/n; h = st/2
    for i in range(n):
        a = st*i+8
        for j, (x0, a0) in enumerate(((.285, a), (-.285, a+h))):
            pts = [pt(x0, .168, a0), pt(x0*.5, .204, a0+h*.25), pt(0, .221, a0+h*.5), pt(-x0*.5, .204, a0+h*.75), pt(-x0, .168, a0+h)]
            ropes += [rod(f"r{i}_{j}_{k}", u, v, .0075, ROPE, 1) for k, (u, v) in enumerate(zip(pts, pts[1:]))]
        q = pt(.142, .205, a+h*.25)
        rings.append(grp(f"ring{i}", [cyl("o", [0, 0, 0], .018, .024, BR), cyl("b", [0, 0, 0], .007, .08, BR, mode="sub")], at=P(*q), rotate=[0, 0, 90]))
    about = "Mass: a turned barrel drum lying on its side with four wood bands. Added: a rolled hide head at each end, one with the black tuning paste, zigzag lacing from hoop to hoop with eight tension rings."
    return about, tags("drum", ["dholak", "dhol", "barrel drum", "hand drum", "tabla"], "surface", {"Wood": M("lumber", "polished", hollow=True), "Leather": M("rawhide"), "Rope": M("rope"), "Brass": M("brass")},
                       setting=["festival", "home", "temple"]), [L("Wood", wood, .45), L("Leather", hide, .75), L("Rope", ropes, .9), L("Brass", rings, .35, 1)]

@design("instruments/harmonium")
def harmonium():
    W, WL, WD = "#a0622f", "#b5773c", "#6a3d1e"
    wood = [box("plinth", [0, .022, 0], [.66, .044, .34], WD, round=.04), box("body", [0, .12, 0], [.62, .17, .30], W, round=.02),
            box("panel", [0, .115, .152], [.54, .09, .018], WD, mode="sub"), box("panel_in", [0, .115, .142], [.52, .072, .012], WL),
            box("sill", [0, .208, .03], [.64, .018, .25], WL, round=.1), box("cheek", [.288, .235, .08], [.056, .056, .15], W, round=.12, mirror="x"),
            box("deck", [0, .25, -.075], [.62, .085, .145], W, round=.03), box("deck_lip", [0, .298, -.075], [.64, .018, .165], WL, round=.15),
            grp("sound", [box("slot", [0, .308, -.055], [.036, .03, .018], "#2a1a10", repeat=lin(7, 1, 1, .066, 0, 0)), box("slot2", [.0, .308, -.105], [.036, .03, .018], "#2a1a10", repeat=lin(6, 1, 1, .066, 0, 0))], mode="sub")]
    white = [box("white", [0, .226, .098], [.0212, .022, .095], "#ece5d3", round=.12, repeat=lin(22, 1, 1, .0235, 0, 0))]
    black = []
    for i in range(21):
        if i % 7 in (0, 1, 3, 4, 5):
            black.append(box(f"black{i}", [r4(-.0235*10.5+.0235*(i+.5)), .241, .074], [.0135, .02, .056], "#221e1c", round=.12))
    steel = [grp("stops", [cyl("stem", [0, 0, .006], .009, .03, "#b4b8bc", axis="z"), ball("knob", [0, 0, .025], [.032, .032, .026], "#d5d7d4")], at=[r4(-.21+.07*i), .115, .148]) for i in range(7)]
    steel += [grp("handle", [box("bar", [.026, 0, 0], [.016, .016, .12], "#b4b8bc", round=.6), box("end", [.012, 0, .05], [.04, .018, .018], "#b4b8bc", round=.4, mirror="z"), box("plate", [0, 0, .05], [.01, .04, .035], "#9a9fa5", mirror="z")], at=[.312, .15, -.02])]
    steel += [grp("handle_l", [box("bar", [-.026, 0, 0], [.016, .016, .12], "#b4b8bc", round=.6), box("end", [-.012, 0, .05], [.04, .018, .018], "#b4b8bc", round=.4), box("end2", [-.012, 0, -.05], [.04, .018, .018], "#b4b8bc", round=.4)], at=[-.312, .15, -.02])]
    steel += [box("corner", [.308, .075, .15], [.014, .06, .014], "#9a9fa5", round=.2, mirror="x")]
    CL = "#4d4488"
    cloth = [box("fold_core", [0, .175, -.175], [.55, .23, .07], "#39326a")]
    cloth += [box(f"pleat{i}", [0, .175, r4(-.158-.024*i)], [.60, .27, .013], CL, round=.3) for i in range(3)]
    flap = [box("board", [0, .175, -.225], [.62, .29, .022], W, round=.05), box("inlay", [0, .175, -.238], [.54, .21, .012], WD), box("catch", [0, .305, -.222], [.07, .03, .034], WL, round=.2)]
    about = "Mass: a wooden box organ on a plinth, keyboard shelf in front, raised sound board behind with cut slots. Added: 22 white and 15 black keys, seven stop knobs, carrying handles, a pleated cloth bellows and its hinged back board."
    return about, tags("harmonium", ["organ", "pump organ", "keyboard instrument", "reed organ", "melodeon"], "surface", {"Wood": M("teak", "polished", hollow=True), "Ivory": M("plastic"), "Ebony": M("ebony"), "Steel": M("steel", "polished"), "Cloth_bellows": M("cloth", hollow=True), "Wood_bellows": M("teak", "polished")},
                       parts={"bellows": {"layers": ["Cloth_bellows", "Wood_bellows"], "joint": "hinge", "pivot": [0, .04, -.17], "axis": [1, 0, 0]}}, setting=["home", "temple"]), [L("Wood", wood, .45), L("Ivory", white, .35), L("Ebony", black, .3), L("Steel", steel, .3, 1), L("Cloth_bellows", cloth, .9), L("Wood_bellows", flap, .45)]

@design("instruments/bansuri")
def bansuri():
    B, BL, BD = "#c9a45c", "#d9bb75", "#8d6c34"
    R, H = .025, .64
    s = [cyl("tube", [0, H/2, 0], R, H, B, round=.06)]
    s += [hoop(f"node{i}", y, R, .009, BL) for i, y in enumerate((.052, .565))]
    s += [cyl("bore_top", [0, H, 0], .0175, .14, BD, mode="sub"), cyl("bore_bot", [0, 0, 0], .0175, .10, BD, mode="sub")]
    for i, y in enumerate((.145, .19, .235, .285, .33, .375)):
        s.append(cyl(f"hole{i}", [0, y, R], .0105, .03, "#2c1d0e", axis="z", mode="sub"))
    s.append(cyl("blow", [0, .49, R], .013, .032, "#2c1d0e", axis="z", mode="sub"))
    red = []
    for k, y0 in enumerate((.075, .435, .585)):
        red += [hoop(f"bind{k}_{j}", y0+j*.0105, R+.001, .0115, "#a63a2b" if j != 1 else "#c24a34", round=1) for j in range(3 if k != 1 else 2)]
    about = "Mass: a bamboo tube with two swelling nodes, open bore. Cut: six finger holes and the larger blow hole in the front. Added: bands of red thread wound round it."
    return about, tags("flute", ["bansuri", "bamboo flute", "pipe", "recorder", "krishna flute"], "held", {"Bamboo": M("bamboo", "polished", hollow=True), "Cotton": M("cotton")}, setting=["temple", "village"]), [L("Bamboo", s, .4), L("Cotton", red, .85)]

@design("instruments/manjira")
def manjira():
    s = [lathe("plate", [0, 0, 0], [[.162, 0], [.176, .008], [.170, .022], [.10, .030], [.078, .040], [.066, .062], [.045, .080], [.022, .088], [0, .090]], BR)]
    s += [turn("under", [(.055, -.01), (.05, .03), (.03, .055), (0, .062)], BR_D, mode="sub"), hoop("edge", .016, .168, .014, BR_L),
          ring("line1", .024, .05, .132, .122, BR_D, mode="sub"), ring("line2", .03, .06, .094, .086, BR_D, mode="sub"), hoop("collar", .086, .028, .012, BR_L)]
    C = "#b0905c"
    cord = [ball("knot", [0, .100, 0], [.05, .036, .05], C), rod("stem", (0, .06, 0), (0, .10, 0), .012, C),
            path("loop", [(0, .10, 0, .013), (-.012, .15, 0, .012), (.035, .185, 0, .012), (.08, .215, 0, .012), (.066, .252, 0, .012), (.016, .248, 0, .012), (.0, .218, 0, .012), (.04, .188, .016, .012), (.09, .165, .02, .012), (.135, .09, .02, .012), (.19, .03, .025, .012), (.225, .014, .05, .012)], C),
            ball("end", [.228, .017, .052], [.034, .034, .034], C)]
    about = "Mass: one small hand cymbal turned in thick brass, a flat brim and a tall central boss, hollow under. Cut: two chased rings. Added: its knotted cord with a finger loop through the boss. One of the pair."
    return about, tags("cymbal", ["manjira", "cymbals", "taal", "finger cymbals", "hand cymbals"], "surface", {"Brass": M("brass", "polished"), "Cotton": M("cotton")}, scale=3, setting=["temple", "festival"]), [L("Brass", s, .3, 1), L("Cotton", cord, .9)]

@design("instruments/horn_curved")
def horn_curved():
    way = [(-.36, .29, .017), (-.29, .205, .019), (-.18, .128, .024), (-.03, .098, .030), (.11, .128, .037), (.215, .23, .044), (.272, .375, .050), (.29, .52, .056), (.278, .645, .062), (.255, .74, .068)]
    body = path("tube", [(x, y, 0, r) for x, y, r in way], BR)
    def band(n, i, extra, w, c):
        x, y, r = way[i]; a, b = way[i-1], way[min(i+1, len(way)-1)]
        dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy); dx, dy = dx/d, dy/d
        return rod(n, (x-dx*w/2, y-dy*w/2, 0), (x+dx*w/2, y+dy*w/2, 0), r+extra, c, .25)
    s = [body]
    for i in (2, 4, 6, 8):
        s += [band(f"band{i}", i, .011, .032, BR_L), band(f"groove{i}", i, .016, .009, BR)]
    bell = grp("bell", [lathe("flare", [0, 0, 0], [[.069, -.012], [.070, .03], [.082, .075], [.105, .115], [.140, .145], [.152, .160], [.148, .170]], BR),
                        hoop("lip", .166, .146, .018, BR_L), hoop("collar", .006, .074, .022, BR_L), hoop("collar2", .045, .074, .012, BR_D),
                        turn("throat", [(.03, -.02), (.055, .05), (.075, .09), (.105, .125), (.135, .16), (.15, .20)], BR_IN, mode="sub")], at=[.255, .74, 0], rotate=[0, 0, 13])
    mouth = grp("mouth", [lathe("cup", [0, 0, 0], [[.019, -.015], [.022, .02], [.015, .035], [.016, .05], [.040, .078], [.044, .090]], BR),
                          hoop("lip", .088, .037, .015, BR_L), ball("hole", [0, .095, 0], [.055, .04, .055], BR_IN, mode="sub")], at=[-.352, .281, 0], rotate=[0, 0, 45])
    foot = [turn("foot", [(.092, 0), (.098, .012), (.088, .024), (.05, .038), (.03, .055), (.028, .085)], BR), hoop("foot_bead", .013, .094, .016, BR_L)]
    foot = [grp("stand", foot, at=[-.03, 0, 0])]
    C = "#a0603c"
    cord = [path("cord", [(-.18, .15, 0, .011), (-.11, .20, 0, .01), (.0, .25, 0, .01), (.10, .36, 0, .01), (.155, .50, 0, .01), (.185, .62, 0, .01), (.215, .655, 0, .01), (.245, .66, 0, .01)], C)]
    about = "Mass: a tapering brass tube in a great J curve ending in a flaring open bell, a cupped mouthpiece at the other end. Added: four collar bands, a small turned foot under the curve, a hanging cord from end to bell."
    return about, tags("horn", ["curved horn", "war horn", "narsingha", "trumpet", "ramsinga"], "ground", {"Brass": M("brass", "polished", hollow=True), "Cotton": M("cotton")}, setting=["temple", "palace", "festival"]), [L("Brass", s+[bell, mouth]+foot, .32, 1), L("Cotton", cord, .9)]

@design("religious/bell_temple_indian")
def bell_temple_indian():
    f = nspline([(.07, .168), (.09, .148), (.12, .128), (.17, .116), (.23, .108), (.275, .098), (.305, .076), (.325, .04)])
    s = [turned("body", f, .07, .325, BR, k=20), hoop("lip", .078, .166, .024, BR_L), hoop("lip2", .108, f(.108), .012, BR_L), hoop("band", .148, f(.148), .009, BR_L),
         hoop("shoulder", .255, f(.255), .016, BR_L), ball("bead", [0, .128, 0], .016, BR_L, repeat=rad(30, r4(f(.128)-.001))),
         turn("cavity", [(.155, .04), (.14, .085), (.11, .125), (.096, .20), (.086, .26), (.05, .29), (0, .30)], BR_D, mode="sub"),
         turn("crown", [(.05, .318), (.052, .335), (.038, .345), (.026, .36), (.032, .37), (.02, .382)], BR_L)]
    def link(n, y, turn_, w=.068, h=.082, c=BR):
        return grp(n, [box("o", [0, 0, 0], [w, h, .018], c, round=.9), box("i", [0, 0, 0], [w-.03, h-.032, .06], c, mode="sub", round=.9)], at=[0, y, 0], rotate=[0, turn_, 0])
    s += [link("yoke", .405, 15, .088, .072, BR_L), ball("curl", [.046, .392, 0], .032, BR_L, mirror="x")]
    s += [link(f"link{i}", r4(.462+.052*i), 105 if i % 2 == 0 else 15) for i in range(2)]
    s += [link("hook", .57, 15, .05, .07, BR_L), box("plate", [0, .61, 0], [.036, .026, .036], BR_L, round=.4)]
    clap = [rod("shank", (0, .29, 0), (0, .06, 0), .012, BR_D, .5), ball("knob", [0, .05, 0], [.064, .06, .064], BR), turn("point", [(0, 0), (.012, .012), (.016, .026), (.01, .035)], BR), hoop("eye", .292, .014, .012, BR_D)]
    about = "Mass: a turned brass bell with flaring lip, hollow. Added: lip and shoulder rolls, a ring of beads, a crown with a curled yoke, a short chain of links to a ceiling hook, a loose clapper hanging below the mouth."
    return about, tags("bell", ["temple bell", "ghanta", "hanging bell", "brass bell", "prayer bell"], "ceiling", {"Brass": M("brass", "polished", hollow=True), "Brass_clapper": M("brass")},
                       parts={"clapper": {"layers": ["Brass_clapper"], "joint": "ball", "pivot": [0, .29, 0]}}, setting=["temple", "shrine"]), [L("Brass", s, .32, 1), L("Brass_clapper", clap, .4, 1)]

@design("religious/incense_pierced")
def incense_pierced():
    s = [turn("foot", [(.128, 0), (.134, .016), (.122, .030), (.096, .040), (.092, .052), (.058, .072), (.036, .105), (.032, .135), (.040, .158), (.062, .172)], BR),
         hoop("foot_bead", .016, .13, .02, BR_L), hoop("foot_step", .045, .092, .014, BR_L), hoop("knop", .145, .034, .022, BR_L),
         turn("bowl", [(.055, .165), (.11, .182), (.148, .208), (.166, .245), (.176, .288), (.184, .297)], BR), hoop("lip", .298, .176, .022, BR_L), hoop("chase", .245, .166, .008, BR_D),
         turn("hollow", [(0, .20), (.08, .208), (.108, .232), (.113, .25), (.15, .268), (.165, .35)], BR_IN, mode="sub")]
    out = nspline([(.232, .114), (.27, .122), (.32, .113), (.37, .085), (.42, .048), (.455, .024)])
    lid = [turned("dome", out, .232, .455, BR, k=18), hoop("skirt", .296, out(.296), .018, BR_L),
           turn("inner", [(.098, .20), (.107, .27), (.097, .32), (.068, .37), (.03, .42), (0, .435)], BR_D, mode="sub")]
    for k, (y, n, d, off) in enumerate(((.335, 11, .036, 0), (.374, 9, .030, 20), (.408, 7, .022, 0))):
        lid.append(grp(f"holes{k}", [ball("hole", [0, y, 0], d, "#3a2c16", mode="add", repeat=rad(n, r4(out(y)-.006)))], rotate=[0, off, 0], mode="sub"))
    lid += [hoop("cap", .455, .024, .014, BR_L), turn("finial", [(.012, .458), (.008, .47), (.022, .485), (.016, .498), (.004, .505), (.007, .512), (0, .526)], BR_L)]
    about = "Mass: a turned brass incense cup on a tall spreading foot, hollow. Added: a loose domed lid, a hollow shell pierced by three rings of holes, with a pointed finial."
    return about, tags("incense_burner", ["incense holder", "censer", "incense cup", "dhoop dani", "loban burner"], "surface", {"Brass": M("brass", "polished", hollow=True), "Brass_lid": M("brass", "polished", hollow=True)}, scale=2,
                       parts={"lid": {"layers": ["Brass_lid"], "joint": "loose"}}, sockets={"smoke": sock("smoke", [0, .41, 0], .08)}, setting=["temple", "home", "shrine"]), [L("Brass", s, .3, 1), L("Brass_lid", lid, .3, 1)]

@design("religious/dhoop_burner")
def dhoop_burner():
    f = nspline([(.175, .07), (.195, .13), (.23, .172), (.28, .190), (.33, .180), (.365, .166), (.39, .170), (.425, .212)])
    s = [turn("foot", [(.132, 0), (.138, .018), (.124, .034), (.10, .044), (.096, .058), (.064, .078), (.046, .11), (.046, .14), (.058, .165), (.085, .185)], BR),
         hoop("foot_bead", .018, .134, .022, BR_L), hoop("foot_step", .05, .096, .015, BR_L), hoop("knop", .15, .048, .024, BR_L),
         turned("bowl", f, .175, .425, BR, k=20), hoop("rim", .425, .208, .026, BR_L), hoop("neck", .365, f(.365), .016, BR_L), hoop("belly", .325, f(.325), .009, BR_L), hoop("belly2", .238, f(.238), .009, BR_L),
         cavity(f, .215, .425, .020, "#54452c", floor=.21, up=.05),
         ball("hole", [0, .282, 0], .03, "#2e2414", mode="sub", repeat=rad(20, r4(f(.282)-.01))),
         ball("dot", [0, .347, 0], .014, BR_D, mode="sub", repeat=rad(34, r4(f(.347))))]
    rnd = random.Random(7)
    coal = [cyl("bed", [0, .312, 0], .150, .05, "#2c2825", round=.3)]
    for i, (rr, n) in enumerate(((.115, 9), (.065, 6), (.012, 2))):
        for k in range(n):
            a = 360*k/n+rnd.uniform(-12, 12)
            coal.append(box(f"c{i}_{k}", at_(a, rr, .338+rnd.uniform(-.004, .01)+i*.008), [rnd.uniform(.04, .062), .034, rnd.uniform(.034, .05)], "#3a3330" if k % 2 else "#59504a", round=.35, rotate=[rnd.uniform(-20, 20), a, rnd.uniform(-20, 20)]))
    about = "Mass: a turned brass burner: spreading foot, round bowl with a waisted neck and wide flaring rim, hollow. Cut: a row of pierced holes round the belly and a chased dot band. Added: a bed of charcoal lumps inside."
    return about, tags("incense_burner", ["dhoop burner", "censer", "loban burner", "resin burner", "brazier"], "surface", {"Brass": M("brass", "polished", hollow=True), "Embers": M("embers")}, scale=2,
                       sockets={"smoke": sock("smoke", [0, .37, 0], .22)}, setting=["temple", "home", "shrine"]), [L("Brass", s, .35, 1), L("Embers", coal, .9)]

exec((pathlib.Path(__file__).parent/"sh31b.py").read_text()) if (pathlib.Path(__file__).parent/"sh31b.py").exists() else None

if __name__ == "__main__":
    mine = ROOT/"_scratch/sh31/nums.json"; mine.parent.mkdir(parents=True, exist_ok=True)
    nums = json.loads(mine.read_text()) if mine.exists() else {}
    for t in sys.argv[1:] or list(FUN):
        d = ROOT/TYPES[t]; (d/"candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/"candidates"/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        (d/"candidates"/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
        print(TYPES[t]+":"+nums[t], end=" ")
    mine.write_text(json.dumps(nums))
