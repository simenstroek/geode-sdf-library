"""ev2 repair batch r3: second round for eight pieces judged too weak. Usage: python tools/designs/ev2_r3.py [name ...]"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import box, cyl, ball, grp, lin, lathe, L
from redo10 import rod, poly, r4
from ev2_b04 import euler, spline, under, strip, patch_, inflate, T as T4, layer
from ev2_b11 import T, save, ring
from he01 import spl, R
from beasts import Hide

OUT = {}
def piece(f): OUT[f.__name__] = f; return f
M = dict(mirror="x")
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)
def turn(y, z):
    """Euler angles for a shape whose local y runs along `y` and local z as near `z` as it can."""
    y = unit(y); z = np.array(z, float); z = unit(z-y*z.dot(y)); x = np.cross(y, z)
    return [r4(v) for v in euler(np.column_stack([x, y, z]))]


# ================================================================ yeti
@piece
def yeti():
    FUR, FUR2, BLUE, BLUE2, BLUE3, DARK, TOOTH = "#e9eaed", "#f7f7f8", "#9fb3d4", "#7f95bb", "#667ca4", "#2a2130", "#fbf6e6"
    core = [ball("chest", [0, 1.60, -.02], [1.10, .90, .76], FUR), ball("belly", [0, 1.22, .0], [.78, .74, .62], FUR, blend=.14),
            ball("hips", [0, .99, -.02], [.74, .48, .56], FUR, blend=.10), ball("hump", [0, 1.86, -.10], [.98, .50, .56], FUR, blend=.16)]
    legs = [grp("leg", [spline("thigh", [(.22, 1.02, -.02, .22), (.295, .62, .02, .175), (.315, .34, -.01, .155), (.325, .14, .01, .160)], FUR)], mirror="x", blend=.08)]
    arms = [grp("arm", [ball("delt", [.50, 1.80, -.04], [.54, .48, .52], FUR),
                        spline("limb", [(.52, 1.78, -.04, .19), (.72, 1.40, -.04, .165), (.79, 1.14, .0, .165), (.82, .92, .05, .150)], FUR, blend=.08)], mirror="x", blend=.11)]
    head = [ball("skull", [0, 2.14, .08], [.66, .64, .58], FUR), ball("crest", [0, 2.36, .04], [.42, .34, .40], FUR, blend=.12), ball("cheeks", [0, 2.00, .12], [.62, .36, .44], FUR, blend=.10)]
    face_cut = ball("face_hole", [0, 2.08, .42], [.49, .47, .26], BLUE, mode="sub", blend=.04)
    mask = [ball("mask", [0, 2.085, .265], [.47, .45, .24], BLUE),
            ball("nose", [0, 2.085, .390], [.105, .075, .08], BLUE2, blend=.018),
            grp("nostril", [ball("n", [.022, 2.064, .424], [.022, .016, .02], BLUE3, mode="sub")], mirror="x"),
            grp("smile", [cyl("disc", [0, 2.040, .39], .125, .14, DARK, axis="z"), cyl("lid", [0, 2.190, .39], .172, .3, DARK, axis="z", mode="sub")], mode="sub", blend=.006)]
    brows = [spline("brow", [(.045, 2.232, .368, .016), (.095, 2.256, .366, .020), (.150, 2.232, .340, .014)], BLUE3, mirror="x")]
    eyes = [grp("eye", [ball("white", [.094, 2.162, .355], [.096, .096, .055], "#fbfcfd"), ball("iris", [.090, 2.160, .378], [.060, .062, .026], "#2f6fb0"),
                        ball("pupil", [.089, 2.160, .389], [.032, .035, .014], "#0d0d12"), ball("glint", [.076, 2.175, .397], .016, "#ffffff")], mirror="x")]
    teeth = [grp("tooth", [box("t", [.026, 2.012, .352], [.047, .036, .030], TOOTH, round=.45), box("fang", [.070, 2.020, .345], [.030, .040, .028], TOOTH, round=.7)], mirror="x")]
    ears = [grp("ear", [ball("e", [.325, 2.12, .08], [.085, .13, .09], BLUE), ball("in", [.362, 2.12, .10], [.04, .075, .05], BLUE2, mode="sub")], mirror="x")]
    def hand():
        k = [ball("palm", [.825, .84, .075], [.22, .25, .18], BLUE)]
        for i, (dx, dz, l) in enumerate(((-.070, .050, .0), (.0, .070, .015), (.070, .050, .0))):
            k.append(spline(f"finger{i}", [(.825+dx, .77, .085+dz*.4, .040), (.825+dx*1.15, .68-l, .085+dz, .035), (.825+dx*1.05, .625-l, .06+dz*.8, .030)], BLUE, blend=.012))
        k.append(spline("thumb", [(.755, .86, .11, .046), (.690, .78, .165, .036), (.690, .72, .175, .030)], BLUE, blend=.02))
        return grp("hand", k)
    def foot():
        k = [ball("sole", [0, .085, .08], [.33, .21, .42], BLUE)]
        for i, (dx, z, d) in enumerate(((-.100, .255, .135), (.015, .285, .12), (.110, .245, .11))):
            k.append(ball(f"toe{i}", [dx, d*.45, z], [d*.95, d*.9, d*1.2], BLUE, blend=.014))
            k.append(ball(f"nail{i}", [dx, d*.62, z+d*.53], [d*.45, d*.3, d*.3], BLUE3))
        return grp("foot", [*k, under()], at=[.335, 0, .02], rotate=[0, 12, 0])
    hands = [grp("hands", [hand()], mirror="x")]; feet = [grp("feet", [foot()], mirror="x")]
    F = Hide(core+legs+arms+[grp("h", head)]); tufts = []
    def tuft(P_, N, flow, l, w, c, lift):
        flow = np.array(flow, float); flow = unit(flow-N*flow.dot(N)); d = unit(flow+N*lift)
        ctr = P_+d*l*.22-N*.018
        tufts.append(ball(f"lock{len(tufts)}", [r4(v) for v in ctr], [r4(w), r4(l), r4(w*.42)], c, rotate=turn(d, N), blend=.028))
    def ring_(centre, angles, l, w, c=FUR2, lift=.22, flow=(0, -1, 0)):
        rays = []
        for a in angles:
            a = math.radians(a); d = np.array([math.sin(a), 0, math.cos(a)]); rays.append((np.array(centre, float)+d*1.5, -d))
        P_, N = F.hits(rays)
        for i in range(len(angles)): tuft(P_[i], N[i], flow, l*(1.0 if i % 2 else 1.14), w, c, lift)
    ring_((0, 1.83, .0), (-40, -13, 13, 40), .30, .18, lift=.12)                       # beard and chest ruff
    ring_((0, 1.72, .0), (-22, 0, 22), .28, .17, lift=.16, c=FUR)
    for sx in (1, -1):
        ring_((sx*.775, 1.20, .0), [sx*a for a in (30, 90, 150)]+[sx*-20], .34, .19, lift=.24)    # forearm cuffs
        ring_((sx*.815, 1.04, .04), [sx*a for a in (0, 70, 125, 185)], .25, .17, lift=.3, c=FUR)
        ring_((sx*.32, .42, .0), (0, 72, 144, 216, 288), .34, .20, lift=.24)                        # shins
        ring_((sx*.60, 1.80, -.04), [sx*a for a in (60, 120)], .32, .22, lift=.14)                  # shoulders
    ring_((0, 1.86, 0), (150, 180, 210), .36, .24, lift=.12); ring_((0, 1.10, 0), (145, 180, 215), .32, .22, lift=.2)   # nape and rump
    # crown: three wide locks swept up and to the side
    for x, z, fx, l in ((0, .12, .2, .34), (.11, .02, .9, .27), (-.11, .02, -.9, .27), (0, -.06, .1, .26)):
        P_, N = F.hits([(np.array([x, 3.4, z]), np.array([0, -1., 0]))])
        tuft(P_[0], N[0], (fx, -.1, .15), l, .19, FUR2, .5)
    body = core+legs+arms+[grp("headm", head, blend=.09)]
    coat = grp("fur", [grp("mass", body), face_cut, grp("locks", tufts), grp("face_clear", [ball("c", [0, 2.085, .50], [.46, .44, .28], BLUE)], mode="sub", blend=.02), under(.02)])
    meat = [*inflate(body, -.045, "#a8443c"), face_cut, under()]
    tg = T4("yeti", ["abominable snowman", "snow monster"], {"Meat": "meat", "Fur": "fur", "Skin": "skin", "Bone": "bone", "Eyes": "obsidian"}, hollow=["Fur"], setting=["mountain"],
            sockets={"head": {"takes": "head", "at": [0, 2.30, .07], "size": .62}})
    about = "A big friendly yeti: broad-shouldered smooth white coat with wide soft locks at crown, chin, shoulders, forearms and shins; a large blue face with big blue eyes, raised brows, round nose and an open smile with small teeth; blue hands and feet."
    return "c02", about, tg, [layer("Meat", [grp("flesh", meat)], .6), layer("Fur", [coat], .9), layer("Skin", [grp("face", mask+brows), *ears, *hands, *feet], .6), layer("Bone", teeth, .4), layer("Eyes", eyes, .12)]


# ================================================================ kimono
@piece
def kimono():
    PEACH, PINK, CORAL, ROSE, OBI, OBI2, CORD, WHITE, GOLD, IN = "#f4d2b4", "#eeaa9c", "#dd7b70", "#d98577", "#ecd29a", "#dcb870", "#a9603c", "#fbf5ea", "#cf9a35", "#a8605c"
    A, B_ = .30, .130
    def zf(x): return B_*math.sqrt(1-(x/A)**2)
    def body(g, c, n="body"):
        lo = [(-.270-g, -g), (.270+g, -g), (.205+g, 1.06), (-.205-g, 1.06)]
        up = [(-.205-g, 1.0), (.205+g, 1.0), (.232+g, 1.27), (.212+g, 1.40+g), (.085+g, 1.465+g), (-.085-g, 1.465+g), (-.212-g, 1.40+g), (-.232-g, 1.27)]
        return grp(n, [grp("front", [poly("lo", lo, -.2, .2, c), poly("up", up, -.2, .2, c)]), cyl("oval", [0, .74, 0], 1, 1.5+2*g, c, mode="intersect") | {"size": [2*(A+g), 1.5+2*g, 2*(B_+g)]}])
    ground = box("ground", [0, -.5, 0], [3, 1, 3], PEACH, mode="sub")
    neck = [poly("vee", [(-.072, 1.50), (.072, 1.50), (.0, 1.33)], .0, .3, IN, mode="sub"), cyl("neck_hole", [0, 1.46, -.005], .070, .16, IN, mode="sub")]
    inner = body(-.018, IN, "hollow") | {"mode": "sub"}
    main = grp("robe", [body(0, PEACH), inner, *neck, box("front_edge", [.075, .46, .13], [.006, .92, .06], ROSE, mode="seam", blend=.007), ground])
    SL = dict(at=[.385, .985, 0], size=[.285, .80, .115], rot=[0, 0, 17])
    def sleeve(g, c, n):
        bag = box("bag", SL["at"], [SL["size"][0]+2*g, SL["size"][1]+2*g, SL["size"][2]+2*g], c, rotate=SL["rot"], round=.55, cone=.22)
        sh = spline("shoulder", [(.12, 1.385, 0, .058+g), (.20, 1.365, 0, .062+g), (.29, 1.30, 0, .056+g)], c, blend=.05)
        return grp(n, [bag, sh])
    mouth = lambda: box("mouth", [.515, .985, 0], [.075, .34, .055], IN, rotate=[0, 0, 17], mode="sub", round=.5)
    sleeves = grp("sleeves", [grp("sleeve", [sleeve(0, PEACH, "s"), mouth()])], mirror="x")
    def dyed(n, c, spots, rise):
        return grp(n, [patch_("p", [body(0, c)], spots, c, rise), inner, box("fe", [.075, .46, .13], [.006, .92, .06], ROSE, mode="seam", blend=.007), ground])
    dye1 = dyed("dye1", PINK, [box("low", [0, .14, 0], [1, .50, 1], PINK), ball("w1", [-.15, .38, .11], [.34, .24, .2], PINK), ball("w2", [.10, .44, .11], [.22, .28, .2], PINK),
                               ball("w3", [.14, .38, -.11], [.34, .26, .2], PINK), ball("w4", [-.12, .42, -.11], [.24, .24, .2], PINK)], .0016)
    dye2 = dyed("dye2", CORAL, [box("low", [0, .02, 0], [1, .30, 1], CORAL), ball("w1", [.13, .17, .11], [.30, .16, .2], CORAL), ball("w3", [-.14, .17, -.11], [.30, .18, .2], CORAL)], .0030)
    def cuffd(n, c, rise, y, d):
        return grp(n, [grp("p", [ball("t", [.48, y, 0], d, c), sleeve(rise, c, "skin") | {"mode": "intersect"}]), mouth()])
    cuffdye = grp("cuffdye", [cuffd("pink", PINK, .0016, .64, [.50, .40, .4]), cuffd("coral", CORAL, .0030, .59, [.46, .18, .4])], mirror="x")
    def flower(n, x, y, r, c, back=False):
        z = zf(x)+.0035; ry = math.degrees(math.atan2(x/A**2, z/B_**2))
        if back: z, ry = -z, 180-ry
        return grp(n, [*[cyl(f"p{i}", [r*.62*math.sin(2*math.pi*i/5), r*.62*math.cos(2*math.pi*i/5), 0], r*.46, .007, c, axis="z", round=.4) for i in range(5)],
                       cyl("eye", [0, 0, .0025 if not back else .0025], r*.40, .008, GOLD, axis="z", round=.4)], at=[r4(x), y, r4(z)], rotate=[0, round(ry, 1), 0])
    fl = [flower(f"f{i}", x, y, r, c) for i, (x, y, r, c) in enumerate(((-.085, .46, .046, WHITE), (-.14, .36, .030, CORAL), (-.035, .345, .034, "#f2b8b0"), (-.11, .24, .040, WHITE), (.14, .62, .026, WHITE), (.165, .54, .020, CORAL)))]
    fl += [flower(f"b{i}", x, y, r, c, True) for i, (x, y, r, c) in enumerate(((.09, .47, .046, WHITE), (.02, .36, .032, CORAL), (.11, .27, .034, WHITE)))]
    fl += [strip(f"stem{i}", [(x, y, zf(x)+.001) for x, y in pts], .010, .006, "#8d9a62") for i, pts in enumerate(([(-.16, .12), (-.12, .25), (-.09, .35), (-.085, .46)], [(-.12, .25), (-.035, .34)]))]
    def band(n, pts, w, t, c): return strip(n, [(x, y, zz) for x, y, zz in pts], w, t, c)
    collar = [band("under_r", [(-.062, 1.462, .100), (-.040, 1.40, .122), (.000, 1.335, .128)], .030, .012, WHITE),
              band("under_l", [(.062, 1.462, .100), (.040, 1.40, .124), (-.000, 1.335, .130)], .030, .012, WHITE),
              band("band_r", [(-.090, 1.462, .090), (-.062, 1.37, .122), (-.020, 1.27, .131), (.035, 1.18, .130), (.085, 1.085, .126)], .050, .012, "#f9e4cb"),
              band("band_l", [(.090, 1.462, .090), (.062, 1.37, .127), (.020, 1.27, .137), (-.035, 1.18, .136), (-.085, 1.085, .132)], .050, .012, "#f9e4cb"),
              grp("nape", [cyl("o", [0, 1.458, -.008], 1, .030, "#f9e4cb") | {"size": [.20, .030, .20]}, cyl("i", [0, 1.46, -.005], .072, .2, IN, mode="sub"), box("front", [0, 1.46, .16], [.5, .1, .22], IN, mode="sub")])]
    def belt(n, y, h, g, c): return grp(n, [cyl("o", [0, y, 0], 1, h, c, round=.12) | {"size": [.432+2*g, h, .262+2*g]}, cyl("i", [0, y, 0], 1, h+.1, c, mode="sub") | {"size": [.38, h+.1, .21]}])
    obi = [belt("obi", .995, .21, .010, OBI), belt("fold", .918, .040, .016, OBI2), belt("cord", 1.005, .020, .020, CORD),
           cyl("clasp", [0, 1.005, .155], .026, .018, GOLD, axis="z", round=.4),
           box("drum", [0, 1.02, -.170], [.29, .19, .080], OBI, round=.55), box("drum_top", [0, 1.11, -.155], [.27, .07, .07], OBI2, round=.7), box("drum_tie", [0, 1.005, -.208], [.30, .025, .025], CORD, round=.5)]
    tg = T4("kimono", ["japanese robe", "yukata"], {"Cloth": "silk", "Cloth_obi": "silk"}, hollow=["Cloth"])
    about = "A silk kimono standing by itself: a softly rounded robe widening to the hem, wide hanging sleeves with rounded corners and open ends, crossed collar over a white under-collar, smooth obi with cord and drum knot; pink rising from hem and sleeve ends, a spray of blossoms."
    return "c02", about, tg, [layer("Cloth", [main, sleeves, dye1, dye2, cuffdye, grp("flowers", fl), grp("collar", collar)], .65), layer("Cloth_obi", obi, .5)]


# ================================================================ ballet shoes
@piece
def ballet_shoes():
    PINK, DEEP, LIN, RIB = "#f3bdb6", "#d98f92", "#d9a58f", "#f8cfc8"
    plan = [(0, .012, -.085, .031), (0, .012, -.045, .029), (0, .012, .000, .030), (0, .012, .048, .038), (0, .012, .085, .030), (0, .012, .106, .0235)]
    side = [[(-.125, -.01), (-.020, -.01), (-.020, .029), (-.070, .045), (-.105, .052), (-.125, .050)],
            [(-.025, -.01), (.040, -.01), (.040, .031), (-.025, .029)], [(.035, -.01), (.120, -.01), (.120, .028), (.075, .037), (.035, .031)]]
    def profile(c): return grp("side", [grp("p", [poly(f"s{i}", [(-z, y) for z, y in pts], -.08, .08, c) for i, pts in enumerate(side)], rotate=[0, 90, 0])], mode="intersect")
    hole = [(0, .040, -.083, .0245), (0, .036, -.045, .0225), (0, .031, .000, .0235), (0, .036, .040, .0260)]
    toe = box("toe_end", [0, .03, -.012], [.12, .12, .245], PINK, mode="intersect", round=.12)
    body = grp("slipper", [spline("body", plan, PINK), profile(PINK), toe, spline("hole", hole, LIN, mode="sub"), under()])
    rim = grp("rim", [spline("lip", [(x, y, z, r+.0022) for x, y, z, r in hole], DEEP), spline("in", [(x, y+.002, z, r-.0006) for x, y, z, r in hole], DEEP, mode="sub"),
                      grp("shell", [spline("s", plan, DEEP), profile(DEEP)], mode="intersect"), under(.006)])
    def ribbon(n, a, mid, b, w=.017, up=(0, 1, 0)):
        a, m, b = np.array(a), np.array(mid), np.array(b)
        pts = [(1-t)**2*a+2*t*(1-t)*m+t*t*b for t in np.linspace(0, 1, 13)]; out = []
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            out.append(box(f"b{i}", [r4(v) for v in (p+q)/2], [w, .0032, r4(np.linalg.norm(q-p)+.0012)], RIB, rotate=turn(np.cross(q-p, np.cross(up, q-p)), q-p)))
        return grp(n, out)
    top = [(.027*math.sin(a), .094+.004*math.cos(a), -.072+.030*math.cos(a)) for a in np.linspace(0, 2*math.pi, 17)]
    band = strip("ankle", top, .003, .016, RIB, up=(0, 1, 0)) if False else grp("ankle", [cyl("o", [0, 0, 0], 1, .017, RIB, round=.3) | {"size": [.058, .017, .064]}, cyl("i", [0, 0, 0], 1, .05, LIN, mode="sub") | {"size": [.049, .05, .055]}], at=[0, .083, -.074], rotate=[-8, 0, 0])
    straps = [ribbon("cross_a", (.029, .029, -.010), (.002, .072, -.022), (-.023, .082, -.058)), ribbon("cross_b", (-.029, .029, -.010), (-.002, .080, -.022), (.023, .082, -.058)),
              ribbon("back", (0, .046, -.111), (0, .064, -.110), (0, .082, -.103), .014, (0, 0, -1))]
    Z, Y = .047, .0365
    def cord(n, pts): return grp(n, [rod(f"c{i}", a, b, .0016, DEEP, 1) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
    bow = [cord(f"loop{s}", [(0, Y, Z), (s*.012, Y+.004, Z-.007), (s*.019, Y+.001, Z+.001), (s*.010, Y, Z+.006), (0, Y, Z)]) for s in (1, -1)]
    bow += [cord(f"tail{s}", [(0, Y, Z), (s*.007, Y, Z+.018), (s*.013, Y-.004, Z+.030)]) for s in (1, -1)] + [ball("knot", [0, Y, Z], .006, DEEP)]
    one = lambda kids: [grp("pair", [grp("shoe", kids, at=[.052, 0, 0], rotate=[0, 4, 0])], mirror="x")]
    trail = strip("trail", [(-.048, .004, -.102), (-.020, .003, -.122), (.020, .003, -.122), (.048, .004, -.102)], .016, .004, RIB, up=(0, 1, 0))
    tg = T4("ballet_shoes", ["ballet slippers", "pointe shoes"], {"Cloth": "silk", "Cloth_ribbon": "silk"}, hollow=[])
    about = "A pair of pink satin slippers: slim with a waist, a tapered flat toe box and low sides, pale lining, bound opening, drawstring bow, ribbons crossing to an ankle band above the heel; a loose ribbon end lies between the heels."
    return "c02", about, tg, [layer("Cloth", one([body, rim]), .35), layer("Cloth_ribbon", one(straps+[band]+bow)+[trail], .35)]


# ================================================================ chimera
@piece
def chimera():
    import animal_kit as K
    import beasts as B
    C, C2, W, HA, HA2, RB = "#e2c494", "#d4b07c", "#f1e2c4", "#8a4a25", "#a8632f", "#c2413d"
    H = .66
    b = K.body(H=H, L=.66, belly=.45, r=.185, t=.060, c=C, paw=dict(w=.115, l=.135, h=.058, claw=.008, horn="#5a4636"), step=.07, blend=.035, wide=.60)
    legs, claws = [], []
    for sg, dz in ((1, .022), (-1, -.022)):
        x = sg*.108
        legs.append(spl(f"fore{sg}", [(x*.85, .52, .21, .092), (x, .32, .235+dz, .064), (x, .075, .25+dz, .060)], C, .05))
        legs.append(spl(f"hind{sg}", [(x*.82, .52, -.22, .110), (x, .30, -.285-dz, .072), (x, .075, -.265-dz, .060)], C, .05))
        for q, z in (("f", .278+dz), ("h", -.237-dz)):
            legs.append(ball(f"paw{q}{sg}", [x, .046, z], [.132, .095, .165], W, blend=.035))
            for i in (-1, 0, 1):
                claws.append(ball(f"claw{q}{sg}{i}", [x+i*.030, .017, z+.078-abs(i)*.006], [.018, .022, .024], "#5a4636"))
    neck = [spl("neck", [(0, .56, .19, .140), (0, .68, .26, .118), (0, .79, .30, .100)], C, .05)]
    h = B.Head(C)
    h.mass(ball("cranium", [0, .10, .24], [.64, .58, .62], C), ball("cheek", [.15, -.06, .32], [.32, .34, .40], C, blend=.07, **M),
           ball("muzzle", [0, -.09, .68], [.40, .32, .48], W, blend=.09), ball("flew", [.10, -.13, .74], [.24, .24, .30], W, blend=.04, **M),
           ball("jaw", [0, -.25, .56], [.30, .15, .44], W, blend=.03))
    for i, (x, y, z, sx, sy, sz, rz) in enumerate([(.19, .205, .475, .18, .060, .09, -28), (.14, -.21, .72, .18, .24, .18, 18)]):
        h.coat.append(ball(f"brow{i}", [x, y, z], [sx, sy, sz], W, blend=.035, rotate=[0, 0, rz], **M))
    h.coat.append(ball("beard", [0, -.33, .62], [.28, .22, .26], W, blend=.07))
    h.coat.append(ball("mouth", [0, -.225, .80], [.24, .12, .34], "#5a2a28", mode="sub", blend=.01))
    ex, eyy, ez = .155, .085, .515
    h.coat.append(ball("socket", [ex, eyy, ez+.035], [.15, .14, .12], C2, mode="sub", blend=.02, **M))
    ey = [grp("eyes", [ball("eyeball", [ex, eyy, ez-.025], .125, "#4a2a16"), ball("pupil", [ex-.004, eyy, ez+.033], [.072, .076, .022], "#140d0a"),
                       ball("glint", [ex+.018, eyy+.022, ez+.043], [.028, .028, .016], "#f4f6f8")], mirror="x")]
    tongue = [ball("tongue", [0, -.265, .85], [.13, .07, .22], "#e07a80", rotate=[28, 0, 0]),
              ball("nose", [0, -.005, .925], [.19, .14, .14], "#231b19"), ball("nostril", [.047, -.01, .99], [.05, .045, .05], "#0c0908", mode="sub", **M)]
    for sg in (1, -1):                       # long soft hanging ears
        h.coat.append(grp(f"ear{sg}", [ball("root", [sg*.32, .24, .17], [.34, .24, .28], C2, rotate=[0, 0, -sg*16]),
                                       ball("flap", [sg*.47, -.04, .18], [.20, .64, .42], C2, blend=.07, rotate=[0, 0, sg*11]),
                                       ball("tuft", [sg*.52, -.27, .20], [.17, .34, .34], C2, blend=.05, rotate=[0, 0, sg*14])], blend=.02))
    h.coat.append(ball("fringe", [0, .37, .36], [.34, .17, .28], C, blend=.10, rotate=[30, 0, 0]))
    at, ro, ln = (0, .838, .325), [6, 0, 0], .325
    hd = h.place(at, ro, ln, .035)
    hd["eyes"] = [grp("Head", ey, at=R(at), rotate=ro, size=ln)]
    face = grp("Face", tongue, at=R(at), rotate=ro, size=ln)
    # one bushy tail: a stem with three wide tufts hanging from it
    def tuft(n, at_, d, c, rx, bl=.012): return ball(n, list(at_), list(d), c, rotate=[rx, 0, 0], blend=bl)
    tl = [spl("tail", [(0, .58, -.31, .062), (0, .67, -.43, .056), (0, .77, -.485, .042), (0, .85, -.47, .022)], C, .045),
          tuft("t1", (0, .590, -.460), (.11, .24, .11), C, 38), tuft("t2", (0, .665, -.540), (.12, .27, .11), W, 58), tuft("t3", (0, .775, -.560), (.11, .24, .10), C, 85)]
    # the coat hangs low: wide pointed locks along the flanks, chest, rump and elbows
    lk = []
    def lock(n, x, y, z, w, l, t, c=C, rz=-10, rx=0, bl=.014):
        lk.append(grp(n, [ball("a", [0, 0, 0], [t, l, w], c), ball("b", [0, -l*.36, -w*.10], [t*.6, l*.55, w*.5], c, blend=.02)], at=[x, y, z], rotate=[rx, 0, rz], blend=bl, mirror="x"))
    for i, (z, y, l) in enumerate(((.17, .385, .17), (.055, .365, .20), (-.07, .365, .19), (-.19, .405, .17))):
        lock(f"flank{i}", .140, y, z, .14, l, .085, C if i % 2 else C2, -13, 14)
    for i, (z, y) in enumerate(((.10, .47), (-.04, .46), (-.17, .49))):
        lock(f"upper{i}", .158, y, z, .12, .17, .07, C, -8, 22)
    lock("rump", .085, .44, -.325, .11, .24, .09, C, -6, 14)
    lock("chest", .048, .43, .322, .09, .22, .085, W, 14, -10)
    lock("elbow", .120, .36, .180, .09, .17, .07, C, -6, 24)
    lock("shank", .110, .24, -.320, .08, .14, .065, C, -5, 20)
    lock("ankle_f", .113, .135, .245, .125, .15, .12, C2, -8, 0, .02)
    lock("ankle_h", .113, .135, -.268, .12, .15, .12, C2, -8, 0, .02)
    bib = K.patches("bib", b.core+neck, [K.patch("breast", (0, .55, .30), (.24, .34, .24))], W, .004, blend=.03)
    coat = [*b.core, *legs, *neck, *hd["coat"], *tl, *lk, bib]
    # two long braids beside the face, hanging free from under the ears down past the chest
    hair, rib = [], []
    for sg in (1, -1):
        pts = [(sg*.098, .885, .395), (sg*.128, .76, .430), (sg*.132, .62, .425), (sg*.128, .50, .405)]
        hair.extend(B.plait(f"braid{sg}", pts, [.026, .030, .028, .022], 9, HA, HA2))
        hair.append(ball(f"root{sg}", [sg*.092, .91, .385], [.05, .10, .06], HA, rotate=[0, 0, sg*28]))
        hair.append(ball(f"end{sg}", [sg*.127, .435, .400], [.048, .090, .048], HA, blend=.004))
        rib.append(cyl(f"tie{sg}", [sg*.128, .482, .404], .0235, .026, RB, round=.4))
    meat = K.inflate(b.core, -.022, "#a8443c")
    Ls = [("Meat", meat, .6), ("Fur", [grp("coat", coat)], .85), ("Skin", [face], .45), ("Horn", claws, .45), ("Eyes", hd["eyes"], .12), ("Hair", hair, .6), ("Ribbon", rib, .7)]
    lay = K.finish([L(n, s, r) for n, s, r in Ls])
    off = lay[0]["shapes"][0]["at"]
    tags = T("chimera", ["dog girl", "alchemy beast", "hybrid"], {"Meat": "meat", "Fur": {"material": "fur", "hollow": True}, "Skin": "skin", "Horn": "horn", "Eyes": "obsidian", "Hair": "hair", "Ribbon": "cloth"}, "ground", ["laboratory"],
             sockets={"head": {"takes": "head", "at": [round(off[0], 4), round(.92+off[1], 4), round(.39+off[2], 4)], "size": .21}})
    return "c03", "Big gentle shaggy dog, standing: soft pale golden coat hanging low along the flanks, straight full legs, round paws, one bushy tail of wide tufts, long hanging ears, warm eyes, open smiling mouth; two long chestnut braids with red ties beside the face.", tags, lay


# ================================================================ barrette (claw clip)
@piece
def barrette():
    A, A2, A3, ST = "#8c4214", "#4a220d", "#b96a22", "#c3cad2"
    U = .2   # splines are at least .01 thick: draw five times as large
    def q(*p): return [(x/U, y/U, z/U, r/U) for x, y, z, r in p]
    jaws = []
    for sg in (1, -1):                       # the teeth of one jaw close between those of the other
        kids = [spl("spine", q((-.040, .027, sg*.0110, .0030), (-.022, .033, sg*.0110, .0034), (.022, .033, sg*.0110, .0034), (.040, .027, sg*.0110, .0030)), A, .003/U)]
        for i in range(6):
            x = -.035+.0140*i+sg*.0033; top = .0325 if abs(x) < .027 else .0290
            kids.append(spl(f"tooth{i}", q((x, top, sg*.0115, .0026), (x, .021, sg*.0245, .0023), (x, .0068, sg*.0170, .0021), (x, .0028, -sg*.0030, .0020)), (A, A3, A, A2, A3, A)[(i+(sg > 0)*3) % 6]))
        for x in (-.017, .017):
            kids.append(spl(f"stem{x}", q((x, .033, sg*.0105, .0032), (x, .043, -sg*.001, .0028), (x*1.05, .0495, -sg*.0090, .0026)), A, .002/U))
        kids.append(ball("plate", [0, .0505/U, -sg*.0110/U], [.046/U, .0050/U, .0165/U], A3 if sg > 0 else A, blend=.003/U, rotate=[sg*32, 0, 0]))
        kids.append(ball("mark", [-sg*.008/U, .0505/U, -sg*.0112/U], [.016/U, .0054/U, .010/U], A2, rotate=[sg*32, 0, 0]))
        jaws.append(grp(f"jaw{sg}", kids))
    coil = [cyl("pin", [0, .040/U, 0], .0022/U, .046/U, ST, axis="x", round=.3)]
    coil += [ring(f"turn{i}", [(i-2)*.0036/U, .040/U, 0], .0056/U, .0028/U, .0026/U, ST, axis="x", rnd=.5) for i in range(5)]
    coil += [rod(f"arm{s}", (s*.0085/U, .040/U, s*.003/U), (s*.010/U, .033/U, s*.011/U), .0012/U, ST) for s in (1, -1)]
    tags = T("barrette", ["hair clip", "hair slide", "hairclip"], {"Plastic": "plastic", "Steel": "steel"}, "surface", ["home", "bedroom"])
    return "c03", "Tortoiseshell claw clip: two smooth curved combs of slim teeth closing into each other, two small finger plates on top, a steel coil spring between them.", tags, [L("Plastic", [grp("clip", jaws, size=U)], .18), L("Steel", [grp("spring", coil, size=U)], .3, .8)]


# ================================================================ clothespin
@piece
def clothespin():
    WD, WD2, WD3, ST = "#e6bd86", "#dcae74", "#b08350", "#b9c1c9"
    H, piv = .0720, .0430
    def leg(n, sg, c):
        up = [(0, .0405), (sg*.0088, .0405), (sg*.0088, .0590), (sg*.0050, H), (0, H)]
        low = [(sg*.0002, .0420), (sg*.0088, .0420), (sg*.0150, .0), (sg*.0090, .0), (sg*.0002, .0340)]
        return grp(n, [poly("jaw", up, -.0055, .0055, c), poly("tail", low, -.0055, .0055, c),
                       cyl("grip", [0, .0615, 0], .0034, .03, WD3, axis="z", mode="sub"),
                       box("mouth", [0, H, 0], [.0036, .0036, .03], WD3, mode="sub", rotate=[0, 0, 45]),
                       cyl("notch", [sg*.0092, .0505, 0], .0019, .03, WD3, axis="z", mode="sub"),
                       box("split", [0, .057, 0], [.0006, .040, .03], WD3, mode="sub")])
    k = [ring(f"face{s}", [0, piv, s*.0063], .0056, .0026, .0022, ST, axis="z", rnd=.5) for s in (1, -1)]
    k += [ring(f"turn{i}", [0, piv, z], .0052, .0024, .0020, ST, axis="z", rnd=.5) for i, z in enumerate((-.0028, 0, .0028))]
    k.append(cyl("axle", [0, piv, 0], .0027, .0135, "#8b939a", axis="z"))
    for s in (1, -1):
        z = s*.0066
        k += [rod(f"arm{s}", (s*.0040, piv+.0028, z), (s*.0086, .0510, z), .0011, ST, 1),
              rod(f"hook{s}", (s*.0086, .0510, z), (s*.0086, .0505, s*.0040), .0011, ST, 1)]
    tags = T("clothespin", ["clothes pin", "clothes peg", "peg"], {"Wood": "wood", "Wood_leg": "wood", "Steel": "steel"}, "surface", ["home"],
             parts={"leg": {"layers": ["Wood_leg"], "joint": "hinge", "pivot": [0.0, piv, 0.0], "axis": [0, 0, 1]}})
    return "c03", "Wooden clothes peg standing on its finger ends, jaws closed at the top: two mirrored legs tapered at the grip with a round bite hole and spring notch, one steel coil spring with its two arms.", tags, [L("Wood", [leg("left", -1, WD)], .6), L("Wood_leg", [leg("right", 1, WD2)], .6), L("Steel", k, .3, .8)]


# ================================================================ feather duster
@piece
def feather_duster():
    W1, W2, BR = "#a4572a", "#8a4420", "#c29a45"
    wood = [lathe("handle", [0, .100, 0], [[.0, -.100], [.015, -.096], [.020, -.078], [.0215, -.050], [.0165, -.010], [.0125, .030], [.0125, .060], [.0165, .074], [.012, .082], [.0125, .100]], W1),
            cyl("bead", [0, .178, 0], .0175, .010, W2, round=.5), cyl("bead2", [0, .033, 0], .0175, .007, W2, round=.5), cyl("hole", [0, .020, 0], .0075, .08, W2, axis="z", mode="sub")]
    brass = [lathe("ferrule", [0, .220, 0], [[.0135, -.022], [.017, -.016], [.0165, .012], [.024, .030]], BR), cyl("rim", [0, .245, 0], .025, .007, BR, round=.3)]
    g = np.random.default_rng(7)
    a_, b_, cy = .052, .090, .355
    heart = [ball("heart", [0, cy, 0], [a_*2.1, b_*2.05, a_*2.1], "#4c392c"), lathe("neck", [0, .262, 0], [[.0, -.030], [.020, -.024], [.040, .010], [.030, .040]], "#4c392c")]
    plumes = []; k = 0
    #        latitude, how many, length, width, colour, tip, flare
    rows = ((-58, 8, .105, .056, "#5c4534", "#8d735c", .75), (-27, 9, .120, .064, "#6c523e", "#a08669", .66), (6, 9, .118, .064, "#7a5f48", "#b39a7c", .58), (38, 8, .108, .058, "#8a6e55", "#c4ad8e", .50), (66, 5, .092, .050, "#957a60", "#d2bd9e", .30))
    for j, (lat, n, ln, w, col, tip, flare) in enumerate(rows):
        for i in range(n):
            a = 2*math.pi*(i+(j % 2)*.5)/n+g.uniform(-.09, .09); el = math.radians(lat+g.uniform(-6, 6))
            rad_ = np.array([math.sin(a), 0, math.cos(a)])
            p = np.array([0, cy, 0])+rad_*a_*math.cos(el)+np.array([0, b_*math.sin(el), 0])
            nv = unit(rad_*math.cos(el)/a_+np.array([0, math.sin(el)/b_, 0]))
            t = unit(-rad_*a_*math.sin(el)+np.array([0, b_*math.cos(el), 0]))
            d = unit(t+nv*flare*g.uniform(.75, 1.25)); l = ln*g.uniform(.9, 1.1); ro = turn(d, nv)
            c = p+d*l*.30
            plumes.append(ball(f"f{k}", [r4(v) for v in c], [r4(w), r4(l), .012], col, rotate=ro, blend=.004))
            plumes.append(ball(f"t{k}", [r4(v) for v in c+d*l*.34], [r4(w*.56), r4(l*.40), .0135], tip, rotate=ro))
            k += 1
    for i, (x, z) in enumerate(((.0, .0), (.020, .008), (-.018, .012), (.002, -.022))):
        d = unit((x*14, 1, z*14)); c = np.array([x*.8, cy+b_+.010, z*.8])
        plumes.append(ball(f"top{i}", [r4(v) for v in c], [.038, .092, .012], "#a58b70", rotate=turn(d, (z, 0, 1) if i % 2 else (1, 0, x)), blend=.004))
        plumes.append(ball(f"toptip{i}", [r4(v) for v in c+d*.030], [.022, .040, .0135], "#d9c6a8", rotate=turn(d, (z, 0, 1) if i % 2 else (1, 0, x))))
    tags = T("feather_duster", ["duster", "dusting brush"], {"Wood": "wood", "Brass": "brass", "Feather": "feather"}, "surface", ["home"])
    return "c03", "Feather duster standing on its turned wooden handle: brass ferrule and a full soft round head of broad overlapping feathers, dark below and inside, pale at the tips.", tags, [L("Wood", wood, .45), L("Brass", brass, .3, .9), L("Feather", [grp("head", heart+plumes)], .9)]


# ================================================================ paperweight
@piece
def paperweight():
    prof = [(.0360, .0000), (.0420, .0040), (.0445, .0140), (.0432, .0280), (.0380, .0420), (.0275, .0520), (.0140, .0575), (0, .0590)]
    inn = [(.0405, .0045), (.0405, .0140), (.0392, .0270), (.0342, .0395), (.0246, .0485), (.0124, .0535), (0, .0550)]
    dome = lathe("dome", [0, .030, 0], [[r, y-.030] for r, y in prof], "#d5e9ee")
    hollow = lathe("hollow", [0, .030, 0], [[r, y-.030] for r, y in inn], "#c2dde4", mode="sub")
    window = box("window", [0, .0545, .060], [.12, .10, .10], "#eaf6f8", mode="sub", rotate=[-20, 0, 0], round=.1)
    base = [cyl("floor", [0, .0030, 0], .0405, .0060, "#e8efee", round=.3)]
    def petal(n, a, r, y, size, c, pitch, swirl):
        t = math.radians(a)
        return ball(n, [r4(r*math.sin(t)), y, r4(r*math.cos(t))], size, c, rotate=[pitch, a+swirl, 0], blend=.0006)
    fl = [petal(f"o{i}", i*45, .0175, .000, [.0135, .0046, .0270], ("#1f78a8", "#e2603f")[i % 2], -6, 24) for i in range(8)]
    fl += [petal(f"s{i}", i*45+22, .0185, -.0018, [.0090, .0040, .0250], "#3f8f66", -2, 30) for i in range(8)]
    fl += [petal(f"m{i}", i*60+10, .0100, .0038, [.0105, .0046, .0180], ("#f3ecd8", "#eea43a")[i % 2], -20, 22) for i in range(6)]
    fl += [ball("heart", [0, .0065, 0], [.0105, .0080, .0105], "#c8324f"), ball("dot", [0, .0105, 0], .0042, "#f7d65a"), cyl("disc", [0, -.001, 0], .0080, .0040, "#2f7a52", round=.4)]
    flower = [grp("bloom", fl, at=[0, .0265, -.0050], rotate=[56, 0, 0]),
              rod("stem", (0, .0050, -.006), (0, .0255, -.0055), .0028, "#2f7a52", 1),
              ball("leaf_r", [.015, .0090, .004], [.028, .006, .013], "#4c9a5c", rotate=[0, -20, 22]), ball("leaf_l", [-.015, .0090, .004], [.028, .006, .013], "#3f8f66", rotate=[0, 20, -22])]
    glass = L("Clear_glass", [grp("g", [dome, hollow, window]), *base], .05, .1); glass["transparency"] = .7
    tags = T("paperweight", ["paper weight", "glass weight"], {"Clear_glass": "clear_glass", "Flower": "flower"}, "surface", ["office"])
    return "c03", "Clear glass dome paperweight with one many-coloured swirling flower inside: eight blue and coral petals over green sepals, six cream and amber petals round a red heart, two leaves; flat front for a clear view.", tags, [glass, L("Flower", flower, .45)]


PATH = {"yeti": "animals", "kimono": "clothing", "ballet_shoes": "clothing", "chimera": "animals", "barrette": "clothing", "clothespin": "household", "feather_duster": "household", "paperweight": "decor"}
if __name__ == "__main__":
    for t in (sys.argv[1:] or list(OUT)):
        cand, about, tags, layers = OUT[t]()
        save(f"everyday/props/{PATH[t]}/{t}/", cand, about, tags, layers)
