"""ev2 batch b10: ten figures, a statue of a queen and a sphinx. Usage: python tools/designs/ev2_b10.py [name ...]"""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from figure_kit import *

P = "everyday/props/people/"
GOLD, STEEL, LEATHER = "#d8a93a", "#b9c0c8", "#6b4126"


def half(f, c, m, g=0.0, layer="Ceramic_shirt", hem=None, extra=(), neck=True):
    """One side (m = 1 left, -1 right) of a torso, so that two colours meet in a crisp seam."""
    H, J = f.H, f.J; kids = f.torso(c, g)
    kids.append(box("half", [f.x+m*1.0, 1.0, 0], [2.0, 4, 4], c, mode="intersect"))
    if neck: kids.append(ell("neck_hole", (f.x, J["neck"][1]+.004*H, f.z+.012*H), (.075*H, .045*H, .085*H), c, mode="sub", blend=.008))
    f.add(layer, grp("torso", [*kids, *extra]))


def clown():
    f = Fig(H=1.66, kind="man", heads=3.9, build=1.18); H = f.H; f.turn = (0, -6, 4)
    RED, BLUE, YEL, ORG, WH = "#d9432f", "#2f7fc4", "#f2c230", "#ee7a22", "#f7f3ec"
    f.head(skin=WH, shade="#e2dcd2", smile=1, grin=True, lip="#c8322c", brow="#2f5fa8", nose=.4)
    z = f.zf(0, .345); f.add("Ceramic", f.hg("Nose", [ell("red_nose", (0, .345, z+.070), (.21, .20, .19), "#e0342c")]))
    f.add("Ceramic", f.hg("Paint", [cap("grin_red", (0, .148, f.zf(0, .148)-.004), (.11, .175, f.zf(.11, .175)-.006), .024, "#c8322c", mirror="x"),
                                    cap("grin_up", (.11, .175, f.zf(.11, .175)-.006), (.185, .272, f.zf(.185, .272)-.010), .026, "#c8322c", mirror="x")]))
    f.hair("fringe", ORG, layer="Ceramic_hair")
    f.add("Ceramic_hair", f.hg("Curls", [ell("curl", p, (s, s, s), ORG, mirror="x", blend=.012) for p, s in
            [((.45, .66, -.02), .24), ((.47, .49, -.12), .25), ((.41, .34, -.19), .22), ((.38, .72, -.22), .25), ((.30, .50, -.38), .25), ((.12, .64, -.45), .26)]]))
    f.cone_hat("#1f9e90", tip=YEL, high=.50, lean=-12)
    f.add("Ceramic_hat", f.hg("HatStripe", [grp("s", [cyl("band", [0, .20, 0], .268, .10, RED)], at=[0, .91, -.05], rotate=[-8, 0, -12])]))
    feet = {"L": (.19, .04, 24), "R": (-.19, .02, -22)}
    for q, m, c, lay in (("L", 1, BLUE, "Ceramic_suit_blue"), ("R", -1, RED, "Ceramic_suit_red")):
        f.feet_[q] = (feet[q][0], feet[q][1], feet[q][2]); hip = f.J["hip"+q]; ank = V(feet[q][0], .085*H, feet[q][1]); kn = (hip+ank)/2+V(m*.01, 0, .01)
        f.J["knee"+q], f.J["ankle"+q] = kn, ank
        f.add(lay, limb("leg", [hip, kn, ank], [.078*H, .076*H, .054*H], c), rod("hem", ank+V(0, -.012*H, 0), ank+V(0, .018*H, 0), .068*H, c, round=.6))
        f.add(lay, ell("seat", (m*.045*H, f.J["hip_y"]+.02*H, 0), (.150*H, .185*H, .165*H), c))
        half(f, c, m, g=.012*H, layer=lay, neck=False)
    f.shoes("#d33a2a", sole="#2f7fc4", size=1.40)
    for q in "LR":
        x, z_, yaw = f.feet_[q]; f.add("Ceramic_shoes", grp("bow"+q, [ell("patch", (0, .062*H, .068*H), (.050*H, .022*H, .050*H), YEL, rotate=[12, 0, 0])], at=[x, 0, z_], rotate=[0, yaw, 0]))
    # arms: right waves, left holds a balloon dog
    f.arm("R", YEL, elbow=f.pt(-.235, .66, .00), wrist=f.pt(-.325, .745, .07), wide=1.25, cuff=ORG, layer="Ceramic_shirt")
    f.hand("R", WH, pose="wave", point=(-.45, 1, .1), palm=(0, 0, 1), layer="Ceramic_gloves", size=1.25)
    at = f.pt(.300, .700, .090); wr = f.wrist_for("L", at, r=.035, knuckle=(.4, .1, 1), size=1.25)
    f.arm("L", YEL, elbow=f.pt(.240, .625, -.01), wrist=wr, wide=1.25, cuff=ORG)
    f.grip("L", WH, at, r=.035, knuckle=(.4, .1, 1), layer="Ceramic_gloves", size=1.25)
    PINK = "#ef77a8"; D = lambda x, y, z=0: R(at+V(x, y, z))
    seg = lambda n, a, b, r=.055: cap(n, D(*a), D(*b), r, PINK)
    f.add("Ceramic_balloon", seg("stem", (0, -.11, 0), (0, .06, 0), .030),                                        # the string end in the fist
          seg("leg_f", (-.035, .08, .055), (-.055, .24, .055), .043), seg("leg_f2", (-.035, .08, -.055), (-.055, .24, -.055), .043),
          seg("body", (-.040, .27, 0), (.165, .27, 0), .058), seg("leg_h", (.185, .24, .055), (.205, .08, .055), .043), seg("leg_h2", (.185, .24, -.055), (.205, .08, -.055), .043),
          seg("tail", (.195, .29, 0), (.245, .43, 0), .033), seg("neck", (-.065, .29, 0), (-.095, .42, 0), .048), seg("head", (-.105, .455, 0), (-.215, .45, .01), .052),
          seg("ear", (-.075, .50, .030), (-.010, .60, .055), .040), seg("ear2", (-.075, .50, -.030), (-.020, .61, -.055), .040), ell("knot", D(-.285, .448, .012), (.040, .040, .040), PINK))
    # ruff, pompoms, spots
    n = f.J["neck"][1]
    f.add("Ceramic_ruff", grp("ruff", [ell("frill", (0, 0, .150), (.115, .052, .165), ORG, rotate=[16, 0, 0])], at=[0, n-.01, -.005], repeat=rad(14, 0)),
          oval("inner", (0, n+.016, 0), .11, .11, .05, "#f79438", round=.6))
    for i, (y, c) in enumerate([(.680, YEL), (.615, YEL), (.550, YEL)]):
        f.add("Ceramic_pompom", ell(f"pom{i}", (0, y*H, f.front(y*H, .012*H)+.012), (.085, .085, .065), c))
    for i, (x, y) in enumerate([(.10, .665), (-.11, .58), (.115, .555)]):
        f.add("Ceramic_spot", ell(f"spot{i}", (x, y*H, f.front(y*H, .012*H, x)-.006), (.095, .095, .035), YEL if i else "#e8503c" if x < 0 else YEL))
    for i, (x, y, z_) in enumerate([(-.155, .34, .0), (.145, .27, .0), (-.175, .17, .0), (.165, .39, .0), (-.11, .43, .0), (.19, .14, .0)]):
        q = "L" if x > 0 else "R"; a, k, b = f.J["hip"+q], f.J["knee"+q], f.J["ankle"+q]
        yy = y*H; t = k+(a-k)*((yy-k[1])/(a[1]-k[1])) if yy > k[1] else b+(k-b)*((yy-b[1])/(k[1]-b[1]))
        rr = np.interp(yy, [b[1], k[1], a[1]], [.054*H, .076*H, .078*H]); th = math.radians(25 if x > 0 else -30)
        for j, sg in enumerate((1, -1) if i < 2 else (1,)):
            d = V(math.sin(th)*sg, 0, math.cos(th)*sg)
            f.add("Ceramic_spot", ell(f"dot{i}_{j}", R(t+d*(rr-.008)), (.085, .085, .032), YEL, rotate=[0, round(math.degrees(math.atan2(d[0], d[2])), 1), 0]))
    f.save(P+"clown", "c01", "Painted clown figurine: red and blue suit, yellow sleeves, orange ruff and curls, little cone hat, white gloves, pink balloon dog.",
           ["clown", "circus clown", "joker clown", "party clown"], depicts="clown", base=dict(r=.45, h=.07), setting=("home",))


def jester():
    f = Fig(H=1.62, kind="man", heads=4.2, build=.88); H = f.H; f.turn = (0, 8, -7)
    PUR, RED, YEL = "#6a3aa8", "#c93a34", "#eeb32c"
    f.head(grin=True, brow="#5a3a22")
    # cap with three belled horns
    f.hair("under_hat", "#5a3a22")
    def horn_(n, pts, rr, c, lay):
        f.add(lay, f.hg(n, [limb("horn", pts, rr, c, curvature=1)])); f.add("Ceramic_gold", f.hg(n+"bell", [ell("bell", pts[2], (.17, .17, .17), GOLD), box("slit", [pts[2][0], pts[2][1]-.06, pts[2][2]], [.19, .075, .028], "#7a5a14", mode="sub")]))
    horn_("HornL", [(.16, .90, -.05), (.56, 1.20, -.06), (.74, .80, .02)], [.23, .14, .05], PUR, "Ceramic_cap_purple")
    horn_("HornR", [(-.16, .90, -.05), (-.56, 1.20, -.06), (-.74, .80, .02)], [.23, .14, .05], RED, "Ceramic_cap_red")
    horn_("HornM", [(0, .94, -.08), (.06, 1.42, -.05), (.30, 1.34, .08)], [.21, .12, .05], YEL, "Ceramic_cap_yellow")
    for q, m, c, lay in (("L", 1, PUR, "Ceramic_cap_purple"), ("R", -1, RED, "Ceramic_cap_red")):
        f.add(lay, f.hg("Cap"+q, [grp("cap", [ell("dome", (0, .68, -.055), (.90, .76, .92), c), box("low", [0, .25, 0], [2, 1, 2], c, mode="sub"), box("half", [m*1.0, 1, 0], [2, 3, 3], c, mode="intersect")])]))
    f.add("Ceramic_cap_yellow", f.hg("CapBand", [grp("band", [cyl("o", [0, .75, -.055], .458, .10, YEL), cyl("i", [0, .75, -.055], .405, .3, YEL, mode="sub")])]))
    # legs: dancing, one foot stepped out
    feet = {"L": (.17, .09, 22), "R": (-.12, -.03, -30)}
    for q, m, c, c2, lay in (("L", 1, PUR, YEL, "Ceramic_hose_purple"), ("R", -1, RED, YEL, "Ceramic_hose_red")):
        f.feet_[q] = feet[q]; hip = f.J["hip"+q]; ank = V(feet[q][0], .07*H, feet[q][1]); kn = (hip+ank)/2+V(m*.055, 0, .06)
        f.J["knee"+q], f.J["ankle"+q] = kn, ank
        f.add(lay, limb("leg", [hip, kn, ank], [.052*H, .038*H, .030*H], c, curvature=.3))
        for j, t in enumerate((.25, .62)):
            a = hip+(kn-hip)*t; u = unit(kn-hip); f.add("Ceramic_hose_yellow", rod(f"stripe{q}{j}", a-u*.03, a+u*.03, np.interp(t, [0, 1], [.052*H, .040*H])+.004, YEL))
            a = kn+(ank-kn)*(t+.05); u = unit(ank-kn); f.add("Ceramic_hose_yellow", rod(f"stripe_low{q}{j}", a-u*.028, a+u*.028, np.interp(t, [0, 1], [.038*H, .031*H])+.005, YEL))
    for q, c, m, lay in (("L", PUR, 1, "Ceramic_shoe_purple"), ("R", RED, -1, "Ceramic_shoe_red")):
        keep = dict(f.feet_); f.feet_ = {q: keep[q], ("R" if q == "L" else "L"): (m*-9, 0, 0)}
        n0 = len(f.L.get(lay, []))
        f.shoes(c, sole=c, layer=lay, size=1.05, tip=1.0)
        f.L[lay] = [s for s in f.L[lay] if not s["name"].endswith("R" if q == "L" else "L")]; f.feet_ = keep
        x, z, yaw = keep[q]; f.add("Ceramic_gold", grp("toebell"+q, [ell("bell", (0, .150, .225), (.07, .07, .07), GOLD)], at=[x, 0, z], rotate=[0, yaw, 0]))
    # tunic: two halves with a zigzag hem
    for m, c, lay in ((1, RED, "Ceramic_tunic_red"), (-1, PUR, "Ceramic_tunic_purple")):
        half(f, c, m, g=.010*H, layer=lay, neck=False)
        wy = f.J["waist_y"]
        f.add(lay, grp("skirt", [lathe("flare", [0, wy-.07, 0], R_([[.205, -.055], [.150, .03], [.125, .09]]), c), box("half", [m*1.0, wy, 0], [2, 1, 2], c, mode="intersect")]))
    for i in range(10):
        a = 360*(i+.5)/10; th = math.radians(a); c, lay = (RED, "Ceramic_tunic_red") if math.sin(th) > 0 else (PUR, "Ceramic_tunic_purple")
        f.add(lay, grp(f"tooth{i}", [S("prism", "t", [0, -.05, 0], [.125, .12, .030], c, rotate=[180, 0, 0])], at=R([.188*math.sin(th), f.J["waist_y"]-.12, .188*math.cos(th)]), rotate=[0, round(a, 1), 0]))
    f.belt("#7a4a22", buckle=GOLD)
    n = f.J["neck"][1]
    f.add("Ceramic_collar", oval("ring", (0, n-.012, 0), .145, .125, .040, YEL, round=.6))
    for i in range(8):
        a = 360*i/8; th = math.radians(a)
        f.add("Ceramic_collar", grp(f"point{i}", [S("prism", "leaf", [0, -.030, .160], [.135, .16, .034], YEL, rotate=[112, 0, 0])], at=[0, n+.006, -.005], rotate=[0, a, 0]))
        if i % 2 == 0 or i in (1, 7): f.add("Ceramic_gold", ell(f"cbell{i}", R([.225*math.sin(th), n-.072, .225*math.cos(th)-.005]), (.045, .045, .045), GOLD))
    f.buttons(GOLD, [.665, .605], g=.010*H, layer="Ceramic_gold")
    # right hand holds a marotte, left hand flourishes
    at = f.pt(-.285, .600, .115); axis = unit((-.12, 1, .05)); wr = f.wrist_for("R", at, axis, r=.022, knuckle=(.2, 0, 1), size=1.1)
    f.arm("R", PUR, elbow=f.pt(-.215, .590, -.01), wrist=wr, wide=1.1, cuff=YEL, layer="Ceramic_tunic_purple", puff=None)
    f.grip("R", "#f7f3ec", at, axis, r=.022, knuckle=(.2, 0, 1), layer="Ceramic_gloves", size=1.1)
    A = lambda t: at+axis*t
    f.add("Ceramic_stick", rod("staff", A(-.20), A(.33), .020, "#8a5a2c"))
    f.add("Ceramic_gold", ell("knob", A(-.21), (.06, .06, .06), GOLD), ell("ferrule", A(.31), (.09, .06, .09), GOLD))
    f.add("Ceramic", ell("doll_head", A(.39), (.135, .140, .130), SKIN), ell("doll_eye", A(.405)+V(.025, 0, .060), (.022, .026, .016), DARK), ell("doll_eye2", A(.405)+V(-.025, 0, .060), (.022, .026, .016), DARK),
          cap("doll_smile", A(.362)+V(-.025, 0, .060), A(.362)+V(.025, 0, .060), .008, "#b8403a"))
    for n_, m, c, lay in (("a", 1, RED, "Ceramic_cap_red"), ("b", -1, PUR, "Ceramic_cap_purple")):
        p0, p1, p2 = A(.43)+V(m*.02, 0, 0), A(.52)+V(m*.11, 0, 0), A(.43)+V(m*.15, 0, .0)
        f.add(lay, limb("doll_horn"+n_, [p0, p1, p2], [.048, .030, .012], c, curvature=1)); f.add("Ceramic_gold", ell("doll_bell"+n_, p2, (.04, .04, .04), GOLD))
    f.arm("L", RED, elbow=f.pt(.245, .665, .00), wrist=f.pt(.335, .760, .075), wide=1.1, cuff=YEL, layer="Ceramic_tunic_red")
    f.hand("L", SKIN, pose="open", point=(.8, .6, .1), palm=(-.2, .5, 1), size=1.15)
    f.save(P+"jester", "c01", "Painted court jester figurine in purple, red and yellow motley: three belled horns, pointed collar and hem, curled shoes, a little jester head on a stick.",
           ["jester", "court jester", "fool", "joker", "harlequin"], depicts="jester", base=dict(r=.45, h=.07))


def firefighter_figure():
    f = Fig(H=1.72, kind="man", heads=4.3, build=1.14); H = f.H; f.turn = (0, 6, 0)
    TAN, TAN_D, BLK, HI, SIL, REDH = "#b98a3c", "#96702f", "#26262a", "#e6e23c", "#d8dcd4", "#c32d24"
    f.head(brow="#4a3222"); f.hair("under_hat", "#4a2e1a")
    f.hardhat(REDH, badge=GOLD, comb="#9c241c")
    f.add("Ceramic_hat", f.hg("Flap", [grp("neck_flap", [ell("back", (0, .50, -.30), (.80, .62, .36), "#3a3a40"), box("front", [0, .5, .30], [2, 2, .9], "#3a3a40", mode="sub")])]))
    feet = {"L": (.150, .02, 14), "R": (-.150, -.01, -14)}
    f.legs(TAN, feet=feet, wide=1.22, cuffs=False)
    f.boots(BLK, top=.15, sole="#141416", size=1.12)
    for q in "LR":
        a, k, b = f.J["hip"+q], f.J["knee"+q], f.J["ankle"+q]; r = f.leg_r
        f.add("Ceramic_pads", ell("knee_pad"+q, R(k+V(0, 0, r[1]*1.2)), (.125, .15, .06), "#4a4a46"))
        y = b+(k-b)*.52; u = unit(k-b); rr = (r[2]+(r[1]-r[2])*.52)*1.22+.006
        f.add("Ceramic_silver", rod("leg_band"+q, y-u*.038, y+u*.038, rr, SIL)); f.add("Ceramic_stripe", rod("leg_hi"+q, y-u*.013, y+u*.013, rr+.005, HI))
    f.jacket(TAN, hem=.425, g=.024*H, gap=0, layer="Ceramic_coat", flare=1.12)
    a, b = f.dim["hips"]; g = .024*H
    for n, y, aa, bb in (("low", .452*H, a*1.11+g, b*1.11+g*.7), ("chest", .675*H, f.dim["chest"][0]+g, f.dim["chest"][1]+g)):
        f.add("Ceramic_silver", grp(n+"_s", [oval("o", (0, y, 0), aa+.012, bb+.012, .062, SIL, round=.2), oval("i", (0, y, 0), aa-.02, bb-.02, .2, SIL, mode="sub")]))
        f.add("Ceramic_stripe", grp(n+"_h", [oval("o", (0, y, 0), aa+.018, bb+.018, .022, HI), oval("i", (0, y, 0), aa-.02, bb-.02, .2, HI, mode="sub")]))
    f.add("Ceramic_trim", cap("placket", (0, .47*H, b+g+.004), (0, .60*H, f.front(.60*H, g)-.002), .020, TAN_D), cap("placket2", (0, .60*H, f.front(.60*H, g)-.002), (0, .755*H, f.front(.755*H, g)-.008), .020, TAN_D),
          oval("collar", (0, f.J["neck"][1]+.012, -.005), .105, .105, .07, TAN_D, round=.5),
          box("pocket", [.10, .540*H, b+g+.010], [.11, .10, .03], TAN_D, round=.25, mirror="x"))
    for i, y in enumerate((.72, .625, .575)): f.add("Ceramic_dark", box(f"clasp{i}", [0, y*H, f.front(y*H, g)+.016], [.055, .024, .022], BLK, round=.4))
    # air pack: straps in front, a tank on the back
    for m in (1, -1):
        f.strap(f"harness{'L' if m > 0 else 'R'}", BLK, (m*.150, .775*H), (m*.115, .60*H), g=g+.008, w=.016, layer="Ceramic_dark")
        f.add("Ceramic_dark", cap(f"over{m}", (m*.15, .775*H, f.front(.775*H, g, m*.15)), (m*.14, .80*H, -.09), .026, BLK))
    f.add("Ceramic_tank", cyl("bottle", [0, .645*H, -f.dim["chest"][1]-g-.065], .085, .38, "#8c9298", round=.55), cyl("valve", [0, .645*H-.215, -f.dim["chest"][1]-g-.065], .032, .07, BLK))
    f.add("Ceramic_dark", box("frame", [0, .645*H, -f.dim["chest"][1]-g-.012], [.22, .36, .05], BLK, round=.4), oval("tankband", (0, .68*H, -f.dim["chest"][1]-g-.065), .093, .093, .035, BLK))
    f.belt(BLK, y=.545, grow=.022, buckle=None)
    # the axe across the body: haft from low on the left to the head by the right shoulder
    A, B = V(.30, .80, .22), V(-.34, 1.36, .30); u = unit(B-A)
    f.add("Ceramic_haft", rod("haft", A, B+u*.08, .027, "#b33a22"), ell("butt", A, (.075, .075, .075), "#b33a22"))
    hz = unit(np.cross(u, V(0, 0, 1)));  hz = hz if hz[1] > 0 else -hz                   # the blade points up and out
    M = np.column_stack([hz, u, np.cross(hz, u)])
    f.add("Ceramic_steel", grp("head", [grp("blade", [box("web", [.095, 0, 0], [.15, .10, .040], STEEL, round=.15), oval("edge", (.135, 0, 0), .075, .085, .030, STEEL, rotate=[90, 0, 0]),
                                                     box("trim", [.02, 0, 0], [.22, .30, .3], STEEL, mode="intersect")])], at=R(B), rotate=euler(M)))
    f.add("Ceramic_haft", grp("eye_", [box("socket", [0, 0, 0], [.075, .11, .060], "#c32d24", round=.25), S("cylinder", "spike", [-.09, 0, 0], [.055, .12, .055], "#c32d24", axis="x", round=.5),
                                       box("red", [.075, 0, 0], [.09, .095, .048], "#c32d24", round=.1)], at=R(B), rotate=euler(M)))
    for q, t, kn, el in (("R", .72, (.1, -.2, 1), (-.240, .590, .045)), ("L", .17, (-.6, .2, 1), (.248, .575, .02))):
        at = A+(B-A)*t; ax = u if q == "R" else u
        wr = f.wrist_for(q, at, ax, r=.027, knuckle=kn, size=1.12)
        f.arm(q, TAN, elbow=f.pt(*el), wrist=wr, wide=1.28, cuff=TAN_D, layer="Ceramic_coat")
        f.grip(q, "#35353a", at, ax, r=.027, knuckle=kn, layer="Ceramic_gloves", size=1.18)
        e, w = f.J["elbow"+q], wr; y = e+(w-e)*.55; d = unit(w-e); rr = (f.arm_r[1]+f.arm_r[2])/2*1.28+.004
        f.add("Ceramic_silver", rod("arm_band"+q, y-d*.035, y+d*.035, rr, SIL)); f.add("Ceramic_stripe", rod("arm_hi"+q, y-d*.012, y+d*.012, rr+.005, HI))
    f.save(P+"firefighter_figure", "c01", "Painted firefighter figurine in tan turnout gear with reflective bands, red helmet, air tank on the back, holding an axe across the chest.",
           ["firefighter", "fireman", "fire fighter", "firefighter figure"], depicts="firefighter", base=dict(r=.47, h=.07), metal={"Ceramic_steel": .5})


def knight_figure():
    f = Fig(H=1.72, kind="man", heads=4.5, build=1.18); H = f.H; f.turn = (0, -10, 0)
    AR, AR_D, RED = "#c3c9d0", "#8d949e", "#b3262a"
    feet = {"L": (.165, .06, 20), "R": (-.150, -.02, -16)}
    f.legs(AR, feet=feet, wide=1.0, layer="Ceramic_armour", seat=False, cuffs=False)
    f.shoes(AR, sole=AR_D, layer="Ceramic_armour", size=1.05, tip=.0)
    for q in "LR":
        k, b = f.J["knee"+q], f.J["ankle"+q]; x, z, yaw = f.feet_[q]
        f.add("Ceramic_plate", ell("poleyn"+q, R(k+V(0, 0, .045)), (.135, .135, .11), AR), rod("ankle_ring"+q, b+V(0, -.005, 0), b+V(0, .035, 0), f.leg_r[2]*1.25, AR_D, round=.4),
              rod("thigh_edge"+q, k+V(0, .065, 0), k+V(0, .10, 0), f.leg_r[1]*1.18, AR_D, round=.4),
              grp("lames"+q, [box("cut", [0, .08, z0], [.14, .03, .02], AR_D, round=.5) for z0 in (.11,)], at=[x, 0, z], rotate=[0, yaw, 0]))
    # mail and tabard skirt
    wy = f.J["waist_y"]
    f.add("Ceramic_mail", ell("hips", (0, f.J["hip_y"]+.02, 0), (.33, .24, .26), "#77808a"))
    f.add("Ceramic_cloth", grp("skirt", [lathe("bell", [0, wy-.145, 0], R_([[.215, -.095], [.180, .01], [.150, .11]]), RED), lathe("in", [0, wy-.145, 0], R_([[.19, -.12], [.15, .0], [.1, .09]]), RED, mode="sub"),
                                          box("v", [0, wy-.25, .2], [.012, .2, .2], RED, mode="sub"), box("pleat", [0, wy-.24, 0], [.6, .16, .012], RED, mode="sub", rotate=[0, 30, 0]), box("pleat2", [0, wy-.24, 0], [.6, .16, .012], RED, mode="sub", rotate=[0, -30, 0])]))
    for i, (y, r) in enumerate([(wy-.015, .165), (wy-.070, .185)]):
        f.add("Ceramic_plate", grp(f"fauld{i}", [lathe("plate", [0, y, 0], R_([[r+.006, -.038], [r-.016, .036]]), AR), lathe("bore", [0, y, 0], R_([[r-.03, -.06], [r-.05, .06]]), AR_D, mode="sub"),
                                                  box("flat_f", [0, y, .14+i*.01+1], [2, 1, 2], AR, mode="sub"), box("flat_b", [0, y, -.14-i*.01-1], [2, 1, 2], AR, mode="sub")]))
    g = .020*H
    f.shirt(AR, layer="Ceramic_armour", g=g, neckline=False)
    f.add("Ceramic_plate", cap("keel", (0, .60*H, f.front(.60*H, g)-.006), (0, .70*H, f.front(.70*H, g)+.000), .022, AR), cap("keel_t", (0, .70*H, f.front(.70*H, g)+.000), (0, .76*H, f.front(.76*H, g)-.016), .022, AR))
    f.belt("#5a3a22", y=.565, grow=.028, buckle=GOLD)
    f.add("Ceramic_plate", oval("gorget", (0, f.J["neck"][1]+.012, 0), .13, .125, .10, AR, round=.7), oval("gorget_edge", (0, f.J["neck"][1]-.02, 0), .148, .142, .028, AR_D, round=.6))
    # arms: sword in the right hand, left hangs as a fist
    at = f.pt(-.295, .575, .115); axis = unit((-.16, 1, .05)); wr = f.wrist_for("R", at, axis, r=.022, knuckle=(.3, -.1, 1), size=1.15)
    f.arm("R", AR, elbow=f.pt(-.230, .595, -.02), wrist=wr, wide=1.18, cuff=False, layer="Ceramic_armour")
    f.grip("R", AR_D, at, axis, r=.022, knuckle=(.3, -.1, 1), layer="Ceramic_gauntlets", size=1.2)
    f.arm("L", AR, elbow=f.pt(.232, .605, -.015), wrist=f.pt(.262, .485, .035), wide=1.18, cuff=False, layer="Ceramic_armour")
    f.hand("L", AR_D, pose="fist", layer="Ceramic_gauntlets", size=1.2)
    for q, m in (("L", 1), ("R", -1)):
        s, e, w = f.J["shoulder"+q], f.J["elbow"+q], f.J["wrist"+q]; u = unit(w-e)
        f.add("Ceramic_plate", ell("pauldron"+q, R(s+V(m*.012, .002, 0)), (.215, .180, .220), AR, rotate=[0, 0, -m*28]), ell("pauldron_low"+q, R(s+unit(e-s)*.085), (.150, .085, .160), AR_D, rotate=[0, 0, m*30]),
              ell("couter"+q, R(e), (.125, .115, .135), AR), rod("vambrace_cuff"+q, w-u*.075, w+u*.004, f.arm_r[2]*1.45, AR, round=.15))
    A = lambda t: at+axis*t
    f.add("Ceramic_plate", ell("pommel", A(-.115), (.075, .070, .075), GOLD), box("guard", R(A(.085)), [.22, .040, .055], GOLD, round=.6, rotate=euler(basis(axis, (0, 0, 1)))))
    f.add("Ceramic_grip", rod("hilt", A(-.10), A(.08), .022, "#5a3020"))
    M = basis(axis, (0, 0, 1))
    f.add("Ceramic_blade", grp("blade", [box("flat", [0, .27, 0], [.085, .52, .024], "#dde2e8", round=.2), grp("tip", [box("t", [0, 0, 0], [.060, .060, .0235], "#dde2e8", rotate=[0, 0, 45])], at=[0, .53, 0]),
                                         box("fuller", [0, .28, .016], [.016, .44, .012], AR_D, mode="sub", mirror="z")], at=R(A(.085)), rotate=euler(M)))
    # scabbard at the left hip
    f.add("Ceramic_grip", cap("scabbard", (.20, wy-.02, -.06), (.31, .30, -.17), .028, "#8a2a24"), ell("chape", (.313, .29, -.173), (.07, .08, .07), GOLD))
    # helmet: a rounded great helm with a barred visor and a red plume
    f.add("Ceramic_helm", f.hg("Helm", [grp("helm", [ell("dome", (0, .66, -.02), (.90, .92, .96), AR), lathe("lower", [0, .37, -.02], R_([[.36, -.30], [.40, -.10], [.445, .08], [.45, .30]]), AR),
                                                     box("eye_slit", [0, .545, .45], [.62, .075, .34], "#23262c", mode="sub")])]))
    f.add("Ceramic_plate", f.hg("Visor", [grp("visor", [ell("bowl", (0, .34, .16), (.72, .46, .72), AR_D), box("back", [0, .34, -.30], [1.2, 1, 1.1], AR_D, mode="sub"),
                                             box("bars", [0, .34, .50], [.052, .34, .24], "#23262c", mode="sub", repeat=lin(5, 1, 1, .12, 0, 0))])]))
    f.add("Ceramic_plate", f.hg("HelmTrim", [grp("brow", [cyl("o", [0, .625, -.02], .462, .055, GOLD), cyl("i", [0, .625, -.02], .42, .2, GOLD, mode="sub")]),
                                            cap("crest_bar", (0, .60, .465), (0, .92, .33), .030, AR_D), cap("crest_top", (0, .92, .33), (0, 1.115, .00), .030, AR_D),
                                            ell("rivet", (.445, .56, .06), (.07, .10, .10), GOLD, mirror="x"), cyl("socket", [0, 1.12, -.04], .07, .10, GOLD, round=.3)]))
    f.add("Ceramic_plume", f.hg("Plume", [limb("feather", [(0, 1.13, -.04), (0, 1.55, -.16), (0, 1.08, -.66)], [.10, .21, .055], RED, curvature=1), limb("feather2", [(0, 1.15, -.02), (.06, 1.40, .05), (0, 1.33, -.30)], [.07, .11, .04], "#c8343a", blend=.03, curvature=1)]))
    f.save(P+"knight_figure", "c01", "Painted knight figurine in full plate: great helm with red plume, sword raised in the right hand, red skirt under the faulds, scabbard at the hip.",
           ["knight", "knight in armour", "knight in armor", "knight figure", "paladin"], depicts="knight", base=dict(r=.46, h=.07), rough=.3,
           metal={"Ceramic_armour": .55, "Ceramic_plate": .55, "Ceramic_helm": .55, "Ceramic_blade": .6, "Ceramic_gauntlets": .5}, setting=("castle",))


if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
