"""ev2 batch b10: ten figures, a statue of a queen and a sphinx. Usage: python tools/designs/ev2_b10.py [name ...]"""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from figure_kit import *
from people import T, save
from sdfkit import horn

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


def sceptre(f, at, q, lo, hi, gold=GOLD, gem="#b3202c"):
    """A golden sceptre standing through the fist at `at`: from height lo to hi below and above it."""
    A = lambda t: at+V(0, t, 0)
    f.add("Ceramic_gold", rod("shaft", A(lo), A(hi), .022, gold), ell("foot", A(lo), (.070, .070, .070), gold), ell("collar1", A(hi-.02), (.095, .040, .095), gold),
          ell("orb", A(hi+.065), (.125, .130, .125), gold), ell("collar2", A(hi+.135), (.065, .030, .065), gold), ell("tip", A(hi+.175), (.052, .070, .052), gold), ell("collar3", A(.11), (.064, .036, .064), gold))
    f.add("Ceramic_gem", grp("orb_band", [ell("gem", (0, 0, .058), (.040, .046, .022), gem)], at=R(A(hi+.065)), repeat=rad(4, 0)))


def pirate_figure():
    f = Fig(H=1.70, kind="man", heads=4.4, build=1.16); H = f.H; f.turn = (0, -8, -3)
    NAVY, RED, WH, BR, BEARD = "#27314a", "#8e2a2c", "#f0ead8", "#6b4126", "#5a3220"
    f.head(grin=True, brow=BEARD, skin="#e2a67c")
    z = f.zf(-.160, .462)
    f.add("Ceramic_patch", f.hg("Patch", [ell("patch", (-.162, .462, z+.026), (.205, .175, .075), "#17171a", rotate=[0, -14, 0])]))
    f.add("Ceramic_patch", f.hg("Cord", [cap("cord_in", (-.090, .515, f.zf(-.09, .515)), (.12, .665, f.zf(.12, .665)), .016, "#17171a"), cap("cord_up", (.12, .665, f.zf(.12, .665)), (.36, .70, .10), .016, "#17171a"),
                                      cap("cord_side", (-.245, .490, f.zf(-.245, .49)), (-.415, .52, -.04), .016, "#17171a")]))
    f.hair("long", BEARD); f.beard("full", BEARD); f.mustache(BEARD, curl=1.2)
    f.tricorn("#22222a")
    f.add("Ceramic_gold", f.hg("Badge", [grp("badge", [ell("skull", (0, 0, 0), (.13, .13, .06), "#e8d48a"), cap("bone1", (-.09, -.08, -.005), (.09, .02, -.005), .022, "#e8d48a"), cap("bone2", (.09, -.08, -.005), (-.09, .02, -.005), .022, "#e8d48a")], at=[0, .99, .39], rotate=[-24, 0, 0])]))
    feet = {"L": (.200, .05, 26), "R": (-.180, -.03, -24)}
    f.legs(RED, feet=feet, wide=1.12, cuffs=False)
    f.boots(BR, top=.215, cuff="#8a5a32", size=1.12, sole="#2a1a12")
    g = .022*H
    f.shirt(WH, g=.004*H)
    f.jacket(NAVY, hem=.265, g=g, gap=.040, layer="Ceramic_coat", flare=1.30)
    a, b = f.dim["hips"]
    for m in (1, -1):
        pts = [(m*.052*H, y*H, f.front(y*H, g, m*.052*H) if y > .57 else b*1.04+g) for y in (.755, .66, .57, .47, .38, .28)]
        pts[3] = (m*.062*H, .47*H, b*1.13+g); pts[4] = (m*.070*H, .38*H, b*1.20+g); pts[5] = (m*.078*H, .275*H, b*1.30+g)
        f.add("Ceramic_gold", *[cap(f"edge{m}_{i}", pts[i], pts[i+1], .014, GOLD) for i in range(5)])
        for i, y in enumerate((.70, .63)): f.add("Ceramic_gold", ell(f"btn{m}_{i}", (m*.088*H, y*H, f.front(y*H, g, m*.088*H)), (.042, .042, .030), GOLD))
    f.add("Ceramic_shirt_trim", cap("v1", (-.03*H, .755*H, f.front(.755*H, .004*H, -.03*H)+.004), (0, .70*H, f.front(.70*H, .004*H)+.006), .016, "#d8d0bc"), cap("v2", (.03*H, .755*H, f.front(.755*H, .004*H, .03*H)+.004), (0, .70*H, f.front(.70*H, .004*H)+.006), .016, "#d8d0bc"))
    f.belt("#a8262e", y=.562, h=.085, grow=.030, buckle=None); f.belt(LEATHER, y=.545, h=.045, grow=.036, buckle=GOLD)
    f.add("Ceramic_belt", cap("sash_tail", (-.12, .545*H, b+g+.02), (-.15, .41*H, b*1.2+g+.015), .030, "#a8262e"))
    f.strap("baldric", LEATHER, (-.125, .775*H), (.135, .575*H), g=g+.006, w=.022, layer="Ceramic_strap")
    f.strap("baldric_back", LEATHER, (-.125, .775*H), (.135, .575*H), g=g+.004, w=.022, layer="Ceramic_strap", back=True)
    f.add("Ceramic_strap", cap("over", (-.125, .775*H, f.front(.775*H, g+.006, -.125)), (-.125, .775*H, -f.front(.775*H, g+.004, -.125)), .030, LEATHER))
    # cutlass raised in the right hand
    at = f.pt(-.300, .590, .120); axis = unit((-.22, 1, .06)); kn = (.3, -.05, 1); wr = f.wrist_for("R", at, axis, r=.024, knuckle=kn, size=1.15)
    f.arm("R", NAVY, elbow=f.pt(-.240, .600, -.01), wrist=wr, wide=1.28, cuff=GOLD, layer="Ceramic_coat")
    f.grip("R", "#e2a67c", at, axis, r=.024, knuckle=kn, size=1.18)
    A = lambda t: at+axis*t
    f.add("Ceramic_grip", rod("hilt", A(-.085), A(.08), .024, "#4a2a1a"))
    f.add("Ceramic_gold", ell("pommel", A(-.10), (.06, .06, .06), GOLD), grp("guard", [S("cylinder", "o", [0, 0, 0], [.19, .030, .19], GOLD, axis="z"), S("cylinder", "i", [0, 0, 0], [.135, .10, .135], GOLD, axis="z", mode="sub"),
                                                                             box("half", [-.2, 0, 0], [.4, .4, .2], GOLD, mode="sub")], at=R(A(-.005)), rotate=euler(basis(axis, (0, 0, 1)))),
          rod("cross", A(.085)-V(.06, -.012, 0), A(.085)+V(.06, -.012, 0), .018, GOLD, round=1))
    M = basis(axis, (0, 0, 1))
    f.add("Ceramic_blade", grp("cutlass", [horn("blade", [.62, .02, 0], .665, .030, .095, 118, 180, .024, "#d8dde4")], at=R(A(.075)), rotate=euler(M)))
    f.arm("L", NAVY, elbow=f.pt(.270, .625, -.02), wrist=f.pt(.175, .545, .045), wide=1.28, cuff=GOLD, layer="Ceramic_coat")
    f.hand("L", "#e2a67c", pose="fist", point=(-1, -.35, .1), size=1.18)
    f.save(P+"pirate_figure", "c01", "Painted pirate captain figurine: tricorn hat, eye patch, full beard, long navy coat with gold edges, red sash, big boots, cutlass raised.",
           ["pirate", "buccaneer", "pirate captain", "pirate figure", "corsair"], depicts="pirate", base=dict(r=.46, h=.07), setting=("ship",), metal={"Ceramic_blade": .6, "Ceramic_gold": .4})


def prince_figure():
    f = Fig(H=1.66, kind="man", heads=4.4, build=.92); H = f.H; f.turn = (0, 7, 3)
    BLUE, RED, PLUM, WH, HAIR = "#2f5aa8", "#a22a34", "#5a2440", "#f3efe4", "#6a3a1e"
    f.head(brow=HAIR, smile=1); f.hair("side", HAIR)
    f.crown(GOLD, size=.92, y=.93, high=1.15)
    feet = {"L": (.130, .05, 16), "R": (-.100, -.01, -8)}
    f.legs(WH, feet=feet, wide=.80, seat=False, cuffs=False, layer="Ceramic_stockings")
    for q, m in (("L", 1), ("R", -1)):
        hip, kn = f.J["hip"+q], f.J["knee"+q]
        f.add("Ceramic_breeches", limb("breech"+q, [hip, hip+(kn-hip)*.6+V(m*.008, 0, 0), kn+V(0, .02, 0)], [.062*H, .058*H, .040*H], PLUM), rod("garter"+q, kn+V(0, .012, 0), kn+V(0, .048, 0), .043*H, GOLD, round=.4))
    f.add("Ceramic_breeches", ell("seat", (0, f.J["hip_y"]+.02, 0), (.30, .23, .23), PLUM))
    f.shoes("#3a2418", sole="#1e120c", size=1.05)
    for q in "LR":
        x, z, yaw = f.feet_[q]; f.add("Ceramic_gold", grp("buckle"+q, [box("b", [0, .088, .085], [.075, .022, .050], GOLD, round=.4, rotate=[14, 0, 0])], at=[x, 0, z], rotate=[0, yaw, 0]))
    g = .014*H
    f.shirt(BLUE, hem=.455, g=g, layer="Ceramic_tunic")
    a, b = f.dim["hips"]
    f.add("Ceramic_gold", grp("hem", [oval("o", (0, .462*H, 0), a*1.10+g+.008, b*1.10+g+.006, .032, GOLD), oval("i", (0, .462*H, 0), a*.9, b*.9, .2, GOLD, mode="sub")]),
          cap("placket", (0, .47*H, b*1.1+g+.004), (0, .565*H, f.front(.565*H, g)), .018, GOLD))
    f.strap("sash", "#e9d9a0", (.125, .765*H), (-.105, .58*H), g=g+.002, w=.017, layer="Ceramic_sash")
    f.belt("#3a2418", y=.555, grow=.022, buckle=GOLD)
    f.cape(RED, hem=.14, lining="#c0424a", trim=WH, spread=1.08)
    # ermine shoulder collar and a chain
    n = f.J["neck"][1]
    f.add("Ceramic_fur", grp("collar", [ell("roll", (0, n-.040, -.030), (.50, .115, .34), WH), ell("hole", (0, n+.03, 0), (.17, .20, .17), WH, mode="sub", blend=.02), box("open", [0, n-.05, .25], [.16, .3, .3], WH, mode="sub", blend=.02, rotate=[0, 45, 0])]))
    for i, (x, y, z) in enumerate([(.17, -.006, .06), (.215, -.02, -.06), (.10, -.004, -.185)]):
        f.add("Ceramic_spots", ell(f"spot{i}", (x, n+y-.010, z), (.022, .042, .022), "#1e1c1c", mirror="x"))
    f.add("Ceramic_gold", cap("chain1", (-.095, n-.055, .135), (0, n-.135, f.front(n-.135, g)+.004), .012, GOLD), cap("chain2", (.095, n-.055, .135), (0, n-.135, f.front(n-.135, g)+.004), .012, GOLD),
          ell("medal", (0, n-.150, f.front(n-.150, g)+.008), (.065, .065, .032), GOLD))
    at = f.pt(-.300, .575, .090); wr = f.wrist_for("R", at, r=.022, knuckle=(.25, 0, 1), size=1.12)
    f.arm("R", BLUE, elbow=f.pt(-.230, .590, -.01), wrist=wr, wide=1.1, cuff=GOLD, layer="Ceramic_tunic")
    f.grip("R", WH, at, r=.022, knuckle=(.25, 0, 1), size=1.15, layer="Ceramic_gloves")
    sceptre(f, at, "R", -.52, .34)
    f.arm("L", BLUE, elbow=f.pt(.245, .625, -.02), wrist=f.pt(.150, .545, .040), wide=1.1, cuff=GOLD, layer="Ceramic_tunic")
    f.hand("L", SKIN, pose="fist", point=(-1, -.3, .15), size=1.12)
    for q, m in (("L", 1), ("R", -1)):
        s_, e = f.J["shoulder"+q], f.J["elbow"+q]; u = unit(e-s_); c = s_+u*.075
        f.add("Ceramic_puffs", grp("puff"+q, [ell("p", (0, 0, 0), (.155, .185, .165), RED), box("slash", [0, 0, 0], [.014, .14, .2], RED, mode="sub", repeat=rad(4, 0))], at=R(c), rotate=euler(basis(-u, (0, 0, 1)))))
        f.add("Ceramic_gold", rod("puffband"+q, s_+u*.150, s_+u*.182, f.arm_r[1]*1.5, GOLD, round=.4))
    f.save(P+"prince_figure", "c01", "Painted storybook prince figurine: small crown, blue tunic with red puffed shoulders, red cape with white trim, white stockings, golden sceptre.",
           ["prince", "young prince", "royal prince", "prince figure"], depicts="prince", base=dict(r=.45, h=.07), setting=("palace",), metal={"Ceramic_gold": .45})


def queen_figure():
    f = Fig(H=1.66, kind="woman", heads=4.3, build=.96); H = f.H; f.turn = (0, -5, -4)
    WINE, GOLD_C, WH, HAIR = "#7d1f3c", "#dcb560", "#f4f0e6", "#8a5028"
    f.head(brow=HAIR, lip="#b84a52", smile=1); f.hair("bob", HAIR)
    f.add("Ceramic_hair", f.hg("Back", [ell("bun", (0, .34, -.40), (.46, .42, .36), HAIR)]))
    f.crown(GOLD, size=.92, y=.99, points=8, high=1.0, gem="#2f5fc0")
    g = .008*H
    f.shirt(WINE, g=g, layer="Ceramic_gown", neckline=True)
    f.skirt(WINE, 0.0, flare=1.22, folds=12, layer="Ceramic_gown", deep=1.1, depth=.82, clear=45)
    y0, y1 = f.skirt_y; n_ = y1-y0; at_ = f.skirt_at
    prof = R_([[at_(t)+.014, t*n_] for t in (0, .10, .45, .76, .99)])
    f.add("Ceramic_front", grp("panel", [lathe("bell", [0, y0, 0], prof, GOLD_C),
                                      S("prism", "wedge", [0, y0+n_*.66, .6], [.60, n_*1.34, 1.2], GOLD_C, mode="intersect"), box("floor", [0, y0-1, 0], [4, 2.01, 4], GOLD_C, mode="sub"),
                                      box("flat", [0, y0+n_/2, at_(0)*.82+1.014], [4, n_*2, 2], GOLD_C, mode="sub", blend=.05*H)]))
    edge = lambda t, x: (x, y0+t*n_, min(math.sqrt(max((at_(t)+.014)**2-x*x, 0)), at_(0)*.82+.010))
    for m in (1, -1):
        pts = [edge(t, m*.30*max(1-(t*n_-n_*-.01)/(n_*1.34), 0)) for t in (.015, .25, .50, .75, .97)]
        f.add("Ceramic_gold", *[cap(f"seam{m}_{i}", pts[i], pts[i+1], .013, GOLD) for i in range(4)])
    f.add("Ceramic_gold", *[cap(f"hemline{i}", edge(.022, x0), edge(.022, x1), .014, GOLD) for i, (x0, x1) in enumerate([(-.29, -.10), (-.10, .10), (.10, .29)])])
    f.belt(GOLD, y=.570, grow=.014, layer="Ceramic_gold")
    f.add("Ceramic_gold", cap("girdle", (0, .565*H, f.front(.57*H, g)+.012), (0, .45*H, at_((.45*H-y0)/n_)*.98+.012), .016, GOLD), ell("girdle_end", (0, .435*H, at_((.435*H-y0)/n_)+.008), (.06, .08, .04), GOLD),
          cap("bodice", (0, .585*H, f.front(.585*H, g)), (0, .70*H, f.front(.70*H, g)+.004), .018, GOLD))
    f.cape(WINE, hem=.0, lining="#a83450", trim=WH, spread=1.30, folds=7)
    n = f.J["neck"][1]
    f.add("Ceramic_fur", grp("collar", [ell("roll", (0, n-.045, -.020), (.47, .125, .32), WH), ell("hole", (0, n+.02, .01), (.16, .19, .17), WH, mode="sub", blend=.02), box("open", [0, n-.05, .25], [.17, .3, .3], WH, mode="sub", blend=.02, rotate=[0, 45, 0])]))
    for i, (x, y, z) in enumerate([(.155, -.012, .075), (.205, -.030, -.045), (.095, -.006, -.170)]):
        f.add("Ceramic_spots", ell(f"spot{i}", (x, n+y-.008, z), (.022, .040, .022), "#1e1c1c", mirror="x"))
    f.add("Ceramic_gold", ell("brooch", (0, n-.095, f.front(n-.095, g)+.006), (.07, .07, .035), GOLD)); f.add("Ceramic_gem", ell("jewel", (0, n-.095, f.front(n-.095, g)+.022), (.034, .040, .020), "#2f5fc0"))
    y0c, y1c = f.cape_y
    for m in (1, -1):
        for i, u in enumerate((.10, .32, .56)):
            rr = f.cape_at(u)-.008; zc = f.dim["chest"][1]*.30; x = math.sqrt(max(rr*rr-zc*zc, 0))
            f.add("Ceramic_spots", ell(f"ermine{m}_{i}", (m*x, y0c+u*(y1c-y0c), f.z+zc+.026), (.024, .050, .022), "#1e1c1c"))
    at = f.pt(-.235, .590, .115); wr = f.wrist_for("R", at, r=.020, knuckle=(.3, 0, 1), size=1.15)
    f.arm("R", WINE, elbow=f.pt(-.170, .610, .00), wrist=wr, wide=1.05, cuff=GOLD, layer="Ceramic_gown")
    f.grip("R", SKIN, at, r=.020, knuckle=(.3, 0, 1), size=1.15)
    sceptre(f, at, "R", -.22, .27, gem="#2f5fc0")
    f.arm("L", WINE, elbow=f.pt(.165, .615, .00), wrist=f.pt(.075, .565, .095), wide=1.05, cuff=GOLD, layer="Ceramic_gown")
    f.hand("L", SKIN, pose="rest", point=(-1, -.15, 0), palm=(0, 0, -1), size=1.1)
    f.save(P+"queen_figure", "c01", "Painted storybook queen figurine: crown, wine-red gown with a golden front, long cape with ermine edges and collar, golden sceptre.",
           ["queen", "royal queen", "queen figure", "monarch"], depicts="queen", base=dict(r=.52, h=.07), setting=("palace",), metal={"Ceramic_gold": .45})


def shield_bearer():
    f = Fig(H=1.78, kind="man", heads=5.6, build=1.14); H = f.H; f.turn = (0, 10, 0)
    MAIL, IRON, RED, BR, WOOD, SK = "#7f868f", "#9aa2ac", "#8e3326", "#5e3a22", "#9a6a3c", "#c98a62"
    f.head(skin=SK, shade="#a86c4a", smile=.2, brow="#2e2018", lip="#8a4a40")
    f.beard("goatee", "#2e2018"); f.mustache("#2e2018", curl=-.3)
    f.hood(MAIL, layer="Ceramic_mail", drape=False, g=-.035)
    n = f.J["neck"][1]
    f.add("Ceramic_mail", grp("cowl", [lathe("cape", [0, n-.035, 0], [[.215, -.085], [.165, -.015], [.105, .055], [.085, .12]], MAIL), box("front", [0, n, 1.150], [2, 2, 2], MAIL, mode="sub", blend=.04), box("back", [0, n, -1.155], [2, 2, 2], MAIL, mode="sub", blend=.04)]))
    f.helmet(IRON, rim="#b8bfc8")
    feet = {"L": (.200, .11, 24), "R": (-.170, -.06, -26)}
    f.legs("#8a7458", feet=feet, wide=1.0, cuffs=False)
    f.boots(BR, top=.235, cuff="#7a5232", size=1.08)
    for q in "LR":
        k, b = f.J["knee"+q], f.J["ankle"+q]; u = unit(k-b)
        for i, t in enumerate((.10, .19)):
            y = b+u*(t*H*.95); f.add("Ceramic_leather", rod(f"wrap{q}{i}", y-u*.014, y+u*.014, f.leg_r[2]*1.22+(t*.06), "#3a2416", round=.4))
    g = .014*H
    f.shirt(MAIL, hem=.425, g=g, layer="Ceramic_mail", neckline=False)
    a, b = f.dim["hips"]; wy = f.J["waist_y"]
    f.add("Ceramic_tunic", grp("skirt", [lathe("bell", [0, .395*H, 0], [[.235, -.090], [.205, .02], [.170, .13]], RED), lathe("in", [0, .395*H, 0], [[.215, -.12], [.18, .01], [.12, .11]], RED, mode="sub"),
                                       box("slit", [0, .35*H, .3], [.014, .2, .3], RED, mode="sub"), box("front", [0, .4*H, 1+b*1.12+g+.012], [2, 2, 2], RED, mode="sub"), box("back", [0, .4*H, -1-b*1.12-g-.012], [2, 2, 2], RED, mode="sub")]))
    f.add("Ceramic_trim", grp("hemtrim", [oval("o", (0, .352*H, 0), .236, b*1.12+g+.020, .034, "#d9c28a"), oval("i", (0, .352*H, 0), .19, b*.9, .2, "#d9c28a", mode="sub")]))
    f.belt(BR, y=.565, grow=.024, buckle="#c8a040")
    f.strap("strap", BR, (-.155, .775*H), (.150, .59*H), g=g+.006, w=.018, layer="Ceramic_leather")
    f.strap("strap_back", BR, (-.155, .775*H), (.150, .59*H), g=g+.004, w=.018, layer="Ceramic_leather", back=True)
    f.add("Ceramic_leather", box("pouch", [-.17, wy-.07, b*.75+g], [.10, .12, .07], "#6e4428", round=.35, rotate=[0, -28, 0]), box("flap", [-.17, wy-.035, b*.75+g+.006], [.11, .05, .085], "#54321c", round=.4, rotate=[0, -28, 0]))
    # spear planted in the right hand
    at = f.pt(-.315, .585, .100); axis = unit((-.03, 1, .0)); kn = (.3, 0, 1); wr = f.wrist_for("R", at, axis, r=.024, knuckle=kn, size=1.15)
    f.arm("R", MAIL, elbow=f.pt(-.245, .600, -.01), wrist=wr, wide=1.18, cuff=False, layer="Ceramic_mail")
    f.grip("R", SK, at, axis, r=.024, knuckle=kn, size=1.18)
    A = lambda t: at+axis*t; low, top = -at[1]+.02, .80
    f.add("Ceramic_haft", rod("shaft", A(low), A(top), .024, "#7a5030"))
    f.add("Ceramic_iron", rod("socket", A(top-.05), A(top+.07), .032, IRON), grp("point", [box("leaf", [0, 0, 0], [.085, .085, .040], "#c8ced6", rotate=[0, 0, 45]), box("cut", [0, -.5-.018, 0], [1, 1, 1], "#c8ced6", mode="sub")], at=R(A(top+.085))),
          grp("tip", [S("prism", "t", [0, 0, 0], [.120, .17, .036], "#c8ced6")], at=R(A(top+.167))), rod("shoe", A(low-.012), A(low+.09), .030, IRON))
    for q in "RL":
        if q == "L": f.arm("L", MAIL, elbow=f.pt(.235, .615, .00), wrist=f.pt(.220, .590, .135), wide=1.18, cuff=False, layer="Ceramic_mail")
        e, w = f.J["elbow"+q], f.J["wrist"+q]; u = unit(w-e)
        f.add("Ceramic_leather", rod("bracer"+q, e+u*(np.linalg.norm(w-e)*.40), w, f.arm_r[2]*1.45, BR, round=.2))
    f.hand("L", SK, pose="fist", size=1.1)
    for q, m in (("L", 1), ("R", -1)):
        s_, e = f.J["shoulder"+q], f.J["elbow"+q]; u = unit(e-s_)
        f.add("Ceramic_leather", ell("guard"+q, R(s_+u*.04+V(m*.012, .012, 0)), (.185, .115, .185), "#6e4428", rotate=[0, 0, -m*28]), ell("stud"+q, R(s_+u*.04+V(m*.04, .062, .02)), (.045, .045, .045), "#c8ced6"))
    # the big round shield before the left arm
    r = .40; C = V(.33, .99, .285)
    planks = [box(f"groove{i}", [x, 0, .045], [.016, 1, .030], "#6a4222", mode="sub") for i, x in enumerate((-.24, -.08, .08, .24))]
    f.add("Ceramic_shield", grp("shield", [S("cylinder", "board", [0, 0, 0], [2*r-.03, .060, 2*r-.03], WOOD, axis="z"), ell("dome", (0, 0, -.005), (2*r*.90, 2*r*.90, .105), WOOD, blend=0), *planks], at=R(C), rotate=[0, 24, 0]))
    f.add("Ceramic_iron", grp("fittings", [grp("rim", [S("cylinder", "o", [0, 0, .008], [2*r, .080, 2*r], IRON, axis="z", round=.3), S("cylinder", "i", [0, 0, .008], [2*r-.075, .3, 2*r-.075], IRON, axis="z", mode="sub")]),
                                          S("cylinder", "bossplate", [0, 0, .060], [.24, .030, .24], IRON, axis="z", round=.2), ell("boss", (0, 0, .070), (.17, .17, .125), "#c8ced6"),
                                          grp("rivets", [ell("rivet", (0, 0, .045), (.045, .045, .032), "#c8ced6")], repeat=rad(8, r-.020, "z")),
                                          box("handle", [0, 0, -.075], [.30, .045, .05], IRON, round=.3), box("post", [.13, 0, -.045], [.04, .05, .09], IRON, mirror="x")], at=R(C), rotate=[0, 24, 0]))
    f.save(P+"shield_bearer", "c01", "Painted medieval warrior figurine standing behind a big round wooden shield with iron rim and boss: nasal helmet, mail, red tunic, spear.",
           ["shield bearer", "warrior", "spearman", "soldier with shield", "guard"], depicts="warrior", base=dict(r=.52, h=.07), setting=("battlefield",), metal={"Ceramic_iron": .5, "Ceramic_helm": .55, "Ceramic_mail": .35})


def wax_statue():
    f = Fig(H=1.74, kind="man", heads=5.7, build=.98); H = f.H; f.turn = (0, -14, 0)
    COAT, VEST, WH, RED, TROU, HAIR, SK = "#2b2b31", "#5a3a38", "#f1ede4", "#98202a", "#3a3940", "#3a2416", "#eabf98"
    f.head(skin=SK, smile=.4, brow=HAIR, lip="#b06a60", nose=1.1)
    f.hair("under_hat", HAIR); f.mustache(HAIR, curl=.9)
    f.tophat("#232328", band="#4a4a52", high=.70)
    feet = {"L": (.105, .05, 24), "R": (-.080, -.02, -12)}
    f.legs(TROU, feet=feet, wide=.92, cuffs=False)
    f.shoes("#18181b", sole="#0e0e10", size=.95)
    g = .013*H
    f.shirt(WH, g=.003*H)
    # waistcoat: the torso again, with a deep V and two points at the waist
    n, wy = f.J["neck"][1], f.J["waist_y"]
    f.add("Ceramic_waistcoat", grp("vest", [*f.torso(VEST, .008*H, low=wy-.035*H), S("prism", "vneck", [0, n-.07*H, .5], [.13*H, .22*H, 1], VEST, rotate=[0, 0, 180], mode="sub"),
                                           box("point", [0, wy-.035*H, .5], [.030, .030, 1], VEST, mode="sub", rotate=[0, 0, 45])]))
    for i, y in enumerate((.640, .605, .570)): f.add("Ceramic_gold", ell(f"button{i}", (0, y*H, f.front(y*H, .008*H)+.004), (.026, .026, .018), "#d0a850"))
    f.add("Ceramic_gold", cap("watch_chain", (.01, .600*H, f.front(.600*H, .008*H, .01)+.006), (.085, .585*H, f.front(.585*H, .008*H, .085)+.004), .009, "#d0a850"))
    f.add("Ceramic_tie", cap("knot", (0, n-.028, f.front(n-.028, .003*H)+.004), (0, n-.045, f.front(n-.045, .003*H)+.008), .026, RED), cap("blade", (0, n-.05, f.front(n-.05, .003*H)+.004), (0, n-.165, f.front(n-.165, .003*H)+.008), .022, RED))
    f.add("Ceramic_collar_white", grp("wings", [box("wing", [.033, 0, 0], [.050, .030, .016], WH, round=.4, rotate=[-16, 18, -32], mirror="x")], at=[0, n-.006, f.front(n-.02, .003*H)+.010]),
          oval("stand", (0, n+.004, -.004), .062, .062, .060, WH, round=.3))
    f.jacket(COAT, hem=.505, g=g, gap=.047, layer="Ceramic_coat", flare=1.02)
    for m in (1, -1):
        pts = [(m*x*H, y, f.front(y, g, m*x*H)-.002) for x, y in ((.040, n+.004), (.064, n-.075), (.052, wy+.135), (.050, wy+.035))]
        f.add("Ceramic_coat", *[cap(f"lapel{m}_{i}", pts[i], pts[i+1], (.022, .024, .014)[i], "#46464f") for i in range(3)])
    a, b = f.dim["hips"]
    f.add("Ceramic_coat", grp("tails", [lathe("tail", [0, .385*H, 0], R_([[a*1.06+g, -.125*H], [a*1.05+g, .0], [a*.99+g, .14*H]]), COAT), lathe("in", [0, .385*H, 0], R_([[a*1.06-.012, -.14*H], [a*.95, .0], [a*.8, .145*H]]), COAT, mode="sub"),
                                       box("front", [0, .40*H, 1-b*.05], [2, 2, 2], COAT, mode="sub"), box("split", [0, .34*H, -.3], [.022, .16*H, .4], COAT, mode="sub")]))
    f.add("Ceramic_coat", ell("btn_back", (.045, wy+.015, -f.front(wy+.015, g)-.004), (.03, .03, .022), "#4a4a54", mirror="x"))
    # right hand at the waistcoat, left hand on the cane
    at = V(.335, .915, .11); wr = f.wrist_for("L", at+V(0, .01, 0), (0, 0, 1), r=.018, knuckle=(.1, -1, 0), size=1.05)
    f.arm("L", COAT, elbow=f.pt(.175, .645, -.02), wrist=wr, wide=1.12, cuff=False, layer="Ceramic_coat")
    f.grip("L", SK, at+V(0, .01, 0), (0, 0, 1), r=.018, knuckle=(.1, -1, 0), size=1.05)
    f.add("Ceramic_cane", rod("cane", at, V(.41, .01, .15), .019, "#4a2814"), cap("handle", at+V(0, .015, -.075), at+V(0, .015, .070), .022, "#c8a048"),
          rod("ferrule", V(.4085, .03, .149), V(.41, .004, .15), .025, "#c8a048"))
    f.arm("R", COAT, elbow=f.pt(-.180, .625, -.015), wrist=f.pt(-.100, .625, .075), wide=1.12, cuff=False, layer="Ceramic_coat")
    f.hand("R", SK, pose="fist", point=(1, .15, .25), palm=(0, 0, -1), size=1.02)
    for q in "LR":
        e, w = f.J["elbow"+q], f.J["wrist"+q]; u = unit(w-e); f.add("Ceramic_collar_white", rod("cuff"+q, w-u*.030, w+u*.012, f.arm_r[2]*.98, WH, round=.2))
        f.add("Ceramic_coat", rod("coatcuff"+q, w-u*.065, w-u*.016, f.arm_r[2]*1.30, "#3a3a42", round=.2))
    f.save(P+"wax_statue", "c01", "Wax figure of a moustached gentleman in top hat, black tailcoat, waistcoat and red tie, leaning on a cane, on a round dark wooden stand.",
           ["wax statue", "wax figure", "waxwork", "gentleman figure", "mannequin in a suit"], depicts="man", is_="statue", base=dict(r=.47, h=.09, c="#4a2a1a"),
           material="wax", finish=("painted",), prefix="Wax", rough=.45, setting=("theatre", "town"))


def wing(f, m, c, layer="Ceramic_wings"):
    """A raised feathered wing on side m: an arched leading edge and three rows of flat feathers."""
    root = V(m*.07, 1.36, -.15); mid = V(m*.26, 1.81, -.27); tip = V(m*.70, 1.99, -.23)
    def bez(t): return root*(1-t)**2+mid*2*t*(1-t)+tip*t*t
    def feather(n, a, b, w, dz, col):
        u = unit(b-a); l = np.linalg.norm(b-a); zz = V(0, 0, 1); x = unit(np.cross(u, zz)); zz = np.cross(x, u); M = np.column_stack([x, u, zz])
        return box(n, R((a+b)/2+V(0, 0, dz)), R([w, l, .032]), col, round=1.0, rotate=euler(M)) if False else put(n, M, (a+b)/2+V(0, 0, dz), [ell("f", (0, 0, 0), (w, l, .050), col)])
    kids = []
    # long flight feathers
    for i in range(9):
        t = i/8; a = bez(.22+.78*t)+V(0, -.02, 0)
        ang = math.radians(3+62*t**1.5); d = V(m*math.sin(ang), -math.cos(ang), 0); ln = .64-.30*t+.12*math.sin(math.pi*t)
        kids.append(feather(f"prim{i}", a, a+d*ln, .135-.03*t, -.028+.004*(i % 2), c))
    for i in range(4):
        t = i/4; a = bez(.04+.22*t); ang = math.radians(-4+10*t); d = V(m*math.sin(ang), -math.cos(ang), 0)
        kids.append(feather(f"sec{i}", a, a+d*(.36+.18*t), .135, -.022-.004*i, c))
    for i in range(8):
        t = i/7; a = bez(.06+.82*t)+V(0, .0, 0); ang = math.radians(6+58*t**1.4); d = V(m*math.sin(ang), -math.cos(ang), 0)
        kids.append(feather(f"covert{i}", a, a+d*(.31-.10*t), .120-.03*t, .006+.004*(i % 2), c))
    for i in range(7):
        t = i/6; a = bez(.05+.85*t)+V(0, .02, 0); ang = math.radians(16+52*t); d = V(m*math.sin(ang), -math.cos(ang), 0)
        kids.append(feather(f"small{i}", a-d*.02, a+d*(.15-.04*t), .095-.02*t, .026, c))
    kids.append(limb("arm", [root, mid*.5+bez(.5)*.5, tip], [.062, .050, .020], c, curvature=1))
    f.add(layer, *kids)


def angel_figure():
    f = Fig(H=1.72, kind="woman", heads=5.6, build=.92); H = f.H; f.turn = (9, -7, -3)
    IV = "#e6dfcd"
    f.head(smile=.5); f.hair("long", IV); f.hair("bun", IV)
    f.L["Ceramic_hair"] = [x for x in f.L["Ceramic_hair"]][:1]
    g = .004*H
    f.shirt(IV, g=g, layer="Ceramic_robe")
    f.skirt(IV, 0.0, r=.150, folds=13, layer="Ceramic_robe", deep=1.25, depth=.80, seed=4)
    wy = f.J["waist_y"]
    # an overfold hanging from the girdle, and the girdle cords
    f.add("Ceramic_overfold", grp("overfold", [lathe("bell", [0, wy-.16, 0], [[.205, -.11], [.165, -.02], [.125, .09], [.105, .17]], IV), lathe("in", [0, wy-.16, 0], [[.185, -.14], [.14, -.04], [.09, .08]], IV, mode="sub"),
                                             box("slant", [0, wy-.36, 0], [.9, .22, .9], IV, mode="sub", rotate=[0, 0, 17]), box("f", [0, wy, 1+.135], [2, 2, 2], IV, mode="sub", blend=.03), box("b", [0, wy, -1-.13], [2, 2, 2], IV, mode="sub", blend=.03),
                                             *[cap(f"fold{i}", (x*.45, wy-.02, z), (x, wy-.24+x*.28, z*1.05), .020, IV, blend=.012) for i, (x, z) in enumerate([(-.13, .095), (-.055, .122), (.03, .128), (.11, .11)])]]))
    f.belt(IV, y=.578, h=.030, grow=.014)
    f.add("Ceramic_belt", cap("cord", (-.01, .565*H, f.front(.57*H, g)+.014), (-.035, .41*H, .165), .012, IV), cap("cord2", (.01, .565*H, f.front(.57*H, g)+.014), (.03, .44*H, .158), .012, IV))
    f.add("Ceramic_robe", cap("cross_fold", (-.105, .755*H, f.front(.755*H, g, -.105)), (0, .66*H, f.front(.66*H, g)), .018, IV, blend=.01),
          cap("cross_fold2", (.105, .755*H, f.front(.755*H, g, .105)), (0, .66*H, f.front(.66*H, g)), .018, IV))
    # right arm held out low with an open palm, left hand on the heart
    f.arm("R", IV, elbow=f.pt(-.180, .625, .02), wrist=f.pt(-.262, .525, .085), wide=1.1, cuff=False, layer="Ceramic_robe")
    f.hand("R", IV, pose="open", point=(-.55, -.8, .3), palm=(.2, .2, 1), size=1.05)
    f.arm("L", IV, elbow=f.pt(.165, .625, .035), wrist=f.pt(.070, .680, .100), wide=1.1, cuff=False, layer="Ceramic_robe")
    f.hand("L", IV, pose="flat", point=(-1, .55, .0), palm=(0, 0, -1))
    for q in "LR":
        e, w = f.J["elbow"+q], f.J["wrist"+q]; u = unit(w-e); M = basis(u, (0, 0, 1)); mid = e+(w-e)*.45; L_ = np.linalg.norm(w-e)
        f.add("Ceramic_sleeves", put("bell"+q, M, mid, [lathe("bell", [0, 0, 0], R_([[.045, -L_*.42], [.058, 0], [.088 if q == "R" else .062, L_*.42]]), IV), lathe("in", [0, 0, 0], R_([[.025, 0], [.068 if q == "R" else .045, L_*.46]]), IV, mode="sub")]),
              limb("drape"+q, [mid+u*.02+V(0, -.04, -.01), w-u*.05+V(0, -.14, -.02), w-u*.09+V(0, -.30, -.03)], [.050, .032, .012], IV))
    for m in (1, -1): wing(f, m, IV)
    f.save(P+"angel_figure", "c01", "Angel figurine in ivory: long folded robe with girdle and wide sleeves, one hand held out, one on the heart, two large raised feathered wings, square base.",
           ["angel", "angel figurine", "angel statuette", "guardian angel", "christmas angel"], depicts="angel", base=dict(h=.11, square=(.62, .50), c="#d8d0bc"), mono=IV, finish=("glazed",) if False else ("painted",), rough=.45)


def statue_queen():
    f = Fig(H=2.05, kind="woman", heads=5.7, build=.98); H = f.H; f.turn = (4, 0, 0)
    ST = "#9b978a"
    f.head(smile=.2); f.hair("long", ST); f.L["Ceramic_hair"] = []
    f.hood(ST, layer="Ceramic_veil", g=.0)
    f.crown(ST, gem=ST, size=1.04, y=.95, points=8, high=1.05, layer="Ceramic_crown")
    g = .005*H
    f.shirt(ST, g=g, layer="Ceramic_gown")
    f.skirt(ST, 0.0, r=.150, folds=15, layer="Ceramic_gown", deep=1.3, depth=.78, seed=7)
    f.belt(ST, y=.572, h=.050, grow=.012)
    f.add("Ceramic_belt", cap("girdle", (0, .565*H, f.front(.57*H, g)+.016), (0, .37*H, .165*H*.9), .020, ST), ell("tassel", (0, .35*H, .150), (.07, .11, .055), ST),
          cap("neckline", (-.095, .762*H, f.front(.762*H, g, -.095)), (0, .715*H, f.front(.715*H, g)+.004), .016, ST), cap("neckline2", (.095, .762*H, f.front(.762*H, g, .095)), (0, .715*H, f.front(.715*H, g)+.004), .016, ST))
    f.cape(ST, hem=.0, trim=ST, spread=1.18, folds=8, lining="#87847a")
    n = f.J["neck"][1]
    f.add("Ceramic_clasp", ell("clasp", (.115, n-.075, f.front(n-.075, g, .115)+.012), (.055, .055, .035), ST, mirror="x"), cap("chain", (-.115, n-.075, f.front(n-.075, g, -.115)+.012), (0, n-.115, f.front(n-.115, g)+.012), .014, ST),
          cap("chain2", (.115, n-.075, f.front(n-.075, g, .115)+.012), (0, n-.115, f.front(n-.115, g)+.012), .014, ST))
    for q, m in (("R", -1), ("L", 1)):
        at = f.pt(m*.170, .590, .135); axis = unit((m*.10, 1, .0)); kn = (-m*.3, 0, 1)
        wr = f.wrist_for(q, at, axis, r=.022, knuckle=kn, size=1.05)
        f.arm(q, ST, elbow=f.pt(m*.165, .615, .01), wrist=wr, wide=1.15, cuff=False, layer="Ceramic_gown")
        f.grip(q, ST, at, axis, r=.022, knuckle=kn, size=1.08)
        e = f.J["elbow"+q]; u = unit(wr-e)
        f.add("Ceramic_sleeves", put("bell"+q, basis(u, (0, 0, 1)), e+(wr-e)*.55, [lathe("bell", [0, 0, 0], R_([[.055, -.12], [.075, .0], [.108, .12]]), ST), lathe("in", [0, 0, 0], R_([[.035, 0], [.085, .14]]), ST, mode="sub")]),
              limb("drape"+q, [e+V(0, -.02, -.01), e+(wr-e)*.35+V(0, -.20, -.02), e+(wr-e)*.3+V(0, -.42, -.03)], [.060, .042, .014], ST))
        A = lambda t: at+axis*t
        f.add("Ceramic_sceptre", rod("rod"+q, A(-.20), A(.34), .024, ST), ell("foot"+q, A(-.20), (.065, .075, .065), ST), ell("collar"+q, A(.33), (.095, .045, .095), ST),
              ell("head"+q, A(.40), (.115, .125, .115), ST), ell("point"+q, A(.485), (.055, .085, .055), ST))
    bh = .52
    f.save("everyday/props/statues/statue_queen", "c01", "Stone statue of a standing queen: veil and crown, long gown with girdle, cloak to the floor, a sceptre in each hand, on a moulded square plinth.",
           ["queen statue", "statue of a queen", "stone queen", "royal statue", "monument"], depicts="queen", is_="statue", base=dict(h=.001, square=(.1, .1), c=ST), material="stone", finish=(), prefix="Stone", mono=ST, rough=.85,
           setting=("palace", "garden", "town"), spot=f.head_spot(bh), extra_tags=None, )
    plinth_(ROOT/"everyday/props/statues/statue_queen/candidates/c01.json", bh, ST)


def plinth_(path, bh, c):
    """Swap the placeholder base for a tall moulded plinth and lift the figure onto it."""
    import json
    d = json.load(open(path)); w, dp = .98, .82
    for l in d["layers"]:
        if l["name"] == "Stone_base":
            l["shapes"] = [box("foot", [0, .06, 0], [w, .12, dp], c, round=.06), box("step", [0, .15, 0], [w-.07, .07, dp-.07], c, round=.2),
                           grp("die", [box("die", [0, .29, 0], [w-.14, .26, dp-.14], c, round=.03), box("panel_f", [0, .29, (dp-.14)/2], [w-.36, .16, .035], c, mode="sub"), box("panel_b", [0, .29, -(dp-.14)/2], [w-.36, .16, .035], c, mode="sub"),
                                       box("panel_s", [(w-.14)/2, .29, 0], [.035, .16, dp-.36], c, mode="sub", mirror="x"), ell("boss", (0, .29, (dp-.14)/2-.012), (.11, .10, .05), c)]),
                           box("neck", [0, .435, 0], [w-.07, .05, dp-.07], c, round=.3), box("cap", [0, bh-.035, 0], [w, .072, dp], c, round=.08)]
        else:
            l["shapes"] = [grp("on_plinth", l["shapes"], at=[0, bh-.002, 0])]
    json.dump(d, open(path, "w"), indent=1)


def sphinx():
    C, D, B = "#c8a36a", "#b28c56", "#a98a5e"
    body = []
    E = lambda n, at, size, **k: ell(n, at, size, k.pop("c", C), **k)
    body += [grp("trunk", [E("back", (0, 3.7, -2.0), (5.2, 4.6, 11.0)), E("chest", (0, 4.5, 1.2), (4.7, 5.6, 4.6), blend=.8), E("rump", (0, 3.8, -5.6), (5.9, 4.8, 5.2), blend=.9),
                          cap("spine", (0, 5.0, .2), (0, 4.9, -5.2), .9, C, blend=1.0), box("floor", [0, -4, 0], [30, 10.4, 30], C, mode="sub"),
                          cap("loin", (2.1, 4.3, -1.6), (2.45, 2.0, -2.5), .09, D, mode="sub", blend=.15), cap("loin2", (-2.1, 4.3, -1.6), (-2.45, 2.0, -2.5), .09, D, mode="sub", blend=.15)])]
    for m in (1, -1):
        q = "L" if m > 0 else "R"
        body += [grp("haunch"+q, [E("thigh", (m*2.55, 3.25, -4.9), (2.3, 4.2, 4.6), rotate=[-18, 0, 0]), E("knee", (m*2.85, 2.4, -3.4), (1.7, 2.4, 2.6), blend=.5)], blend=.18),
                 grp("hind_foot"+q, [cap("shin", (m*3.05, 1.75, -5.4), (m*3.05, 1.65, -1.7), .66, C), box("paw", [m*3.05, 1.55, -1.45], [1.55, .85, 1.35], C, round=.75),
                                    box("toe_cut", [m*3.05, 1.7, -.85], [.11, 1.2, 1.0], D, mode="sub", repeat=lin(3, 1, 1, .38, 0, 0))]),
                 grp("shoulder"+q, [E("blade", (m*1.85, 4.1, 1.5), (2.1, 4.6, 2.9), rotate=[10, 0, m*6]), cap("upper", (m*2.0, 4.2, 1.5), (m*2.05, 2.0, 1.9), .92, C, blend=.5)], blend=.2),
                 grp("foreleg"+q, [box("arm", [m*2.05, 1.95, 4.8], [1.80, 1.55, 6.6], C, round=.55), E("elbow", (m*2.05, 2.2, 1.9), (2.0, 2.2, 2.3), blend=.4),
                                   box("paw", [m*2.05, 1.85, 8.35], [2.05, 1.35, 2.2], C, round=.6, blend=.25),
                                   box("toe_cut", [m*2.05, 2.2, 9.25], [.14, 1.9, 1.8], D, mode="sub", repeat=lin(3, 1, 1, .50, 0, 0)),
                                   box("sole", [m*2.05, .2, 6], [3, 2.0, 9], C, mode="sub")])]
    body += [grp("tail", [limb("root", [(.6, 2.6, -7.9), (2.9, 1.65, -8.0), (3.55, 1.6, -6.2)], [.55, .45, .40], C, curvature=1),
                          limb("end", [(3.55, 1.6, -6.2), (3.95, 2.6, -5.2), (3.75, 3.5, -4.3)], [.40, .34, .26], C, curvature=1), E("tuft", (3.68, 3.7, -4.1), (.75, .95, .85))])]
    # ---- head
    hy, hz = 8.55, 2.7
    body.append(cap("neck", (0, 5.4, 1.6), (0, hy-.8, hz-.35), 1.25, C, blend=.3))
    nemes = [E("crown", (0, hy+.75, hz-.45), (3.75, 2.55, 3.3)),
             grp("wings", [S("prism", "tri", [0, hy+1.7, hz-.60], [6.0, 7.8, 1.30], C, round=.08), box("clip", [0, hy-.45, hz-.6], [8, 3.5, 3], C, mode="intersect")], blend=.25),
             box("back_fall", [0, hy-1.5, hz-1.45], [2.0, 2.6, 1.1], C, round=.5, blend=.4),
             box("face_room", [0, hy-.60, hz+1.55], [2.55, 2.85, 2.2], C, mode="sub", round=.35),
             box("stripes", [0, hy-.55, hz+.05], [7, .10, .18], D, mode="sub", repeat=lin(1, 9, 1, 0, .34, 0)),
             box("stripes_back", [0, hy-.55, hz-1.25], [7, .10, .18], D, mode="sub", repeat=lin(1, 9, 1, 0, .34, 0))]
    body.append(grp("nemes", nemes))
    for m in (1, -1):
        body.append(grp(f"lappet{m}", [box("fall", [0, 0, 0], [1.08, 3.0, .66], C, round=.22), box("lines", [0, -.1, .34], [1.4, .085, .16], D, mode="sub", repeat=lin(1, 8, 1, 0, .32, 0))],
                        at=[m*1.48, hy-2.55, hz+.55], rotate=[-9, m*9, m*7]))
    face = [E("skull", (0, hy+.12, hz+.05), (2.70, 2.95, 2.55)), E("jaw", (0, hy-.62, hz+.30), (2.30, 2.05, 2.20), blend=.45), E("chin", (0, hy-1.45, hz+.95), (1.05, .66, .80), blend=.35),
            E("cheek", (.66, hy-.34, hz+.86), (1.00, .95, .85), blend=.35, mirror="x"),
            E("socket", (.56, hy+.12, hz+1.42), (.82, .50, .60), mode="sub", blend=.16, mirror="x")]
    body.append(grp("face", face, blend=.05))
    body.append(grp("features", [E("eyeball", (.55, hy+.10, hz+1.015), (.66, .38, .42), mirror="x"),
                                 cap("lid_up", (.22, hy+.17, hz+1.19), (.55, hy+.30, hz+1.25), .075, C, mirror="x"), cap("lid_up2", (.55, hy+.30, hz+1.25), (.90, hy+.14, hz+1.10), .075, C, mirror="x"),
                                 cap("lid_low", (.24, hy+.02, hz+1.19), (.86, hy+.02, hz+1.10), .060, C, mirror="x"),
                                 E("iris", (.55, hy+.11, hz+1.215), (.24, .25, .10), c=D, mirror="x"),
                                 cap("brow", (.14, hy+.48, hz+1.34), (.66, hy+.58, hz+1.27), .075, C, mirror="x", blend=.16), cap("brow2", (.66, hy+.58, hz+1.27), (1.08, hy+.42, hz+.99), .065, C, mirror="x", blend=.16),
                                 cap("nose", (0, hy+.34, hz+1.22), (0, hy-.40, hz+1.62), .17, C, blend=.10), E("tip", (0, hy-.45, hz+1.56), (.50, .34, .42), blend=.10), E("wing", (.19, hy-.50, hz+1.46), (.30, .26, .32), mirror="x", blend=.07),
                                 cap("upper_lip", (0, hy-.83, hz+1.45), (.46, hy-.90, hz+1.28), .095, C, mirror="x", blend=.04), cap("lower_lip", (0, hy-1.07, hz+1.43), (.34, hy-1.02, hz+1.30), .11, C, mirror="x", blend=.04),
                                 cap("mouth_line", (0, hy-.955, hz+1.55), (.52, hy-.935, hz+1.33), .045, D, mirror="x", mode="sub")]))
    body.append(grp("ears", [E("ear", (1.58, hy+.02, hz+.22), (.46, 1.25, .80), rotate=[0, 24, -6]), E("bowl", (1.74, hy+.05, hz+.50), (.24, .80, .42), c=D, mode="sub", rotate=[0, 24, -6])], mirror="x", blend=.02))
    body.append(grp("headband", [S("cylinder", "o", [0, 0, -.45], [3.62, .36, 3.55], D), S("cylinder", "i", [0, 0, -.45], [3.0, 1, 2.9], D, mode="sub"), box("front", [0, 0, -3], [6, 2, 5], D, mode="sub")], at=[0, hy+1.10, hz+.05], rotate=[-6, 0, 0]))
    body.append(grp("uraeus", [cap("hood", (0, hy+1.08, hz+1.33), (0, hy+1.62, hz+1.30), .17, D), E("head", (0, hy+1.74, hz+1.38), (.38, .34, .46), c=D)]))
    # ---- base: a plinth of big blocks, two tongues under the paws
    base = [box("main", [0, .52, -2.6], [8.8, 1.04, 12.8], B, round=.02), box("paw_l", [2.1, .50, 6.6], [3.2, 1.00, 6.0], B, round=.02, mirror="x"),
            box("centre", [0, .45, 4.3], [1.4, .90, 1.6], B),
            box("bed_side", [4.4, .52, -2.6], [.16, .07, 13], D, mode="sub", mirror="x"),
            box("joint_side", [4.4, .52, -2.6], [.16, 1.2, .08], D, mode="sub", mirror="x", repeat=lin(1, 1, 4, 0, 0, 3.2)),
            box("joint_top", [0, 1.04, -2.6], [9, .12, .08], D, mode="sub", repeat=lin(1, 1, 4, 0, 0, 3.2)),
            box("joint_paw", [2.1, 1.00, 7.0], [3.4, .12, .08], D, mode="sub", mirror="x"), box("joint_paw_side", [3.7, .5, 7.0], [.16, 1.2, .08], D, mode="sub", mirror="x"),
            box("bed_paw", [3.7, .52, 6.6], [.16, .07, 6], D, mode="sub", mirror="x")]
    layers = [L("Sandstone", body, .9), L("Sandstone_base", base, .9)]
    tags = T("statue", ["sphinx", "great sphinx", "egyptian sphinx", "sphinx statue", "monument"], {"Sandstone": "sandstone", "Sandstone_base": "sandstone"},
             depicts="sphinx", setting=["desert", "temple", "tomb"], sockets={"head": {"takes": "head", "at": [0, 9.25, 2.55], "size": 3.6}})
    save("everyday/props/statues/sphinx", "c01", "Great sphinx of sandstone lying on a block plinth: stretched paws, folded haunches, curled tail, a calm human face in a striped royal headcloth.", tags, layers)


if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
