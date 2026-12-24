"""Painted figurines in the way of ev_15. python tools/designs/ev_23.py [id ...] [cNN]. Facing +Z, on y = 0."""
from ev_15 import *

def noarms(*lists): return [[x for x in l if x["name"] not in ("sleeve", "hand")] for l in lists]
def arm(n, sh, wr, r, c, skin, hr):
    """One posed arm: (sleeve shapes, hand)."""
    return [rod(n, sh, wr, r, c, round=.6), ball(n+"_joint", sh, r*2.3, c)], ball(n+"_hand", wr, hr*2.2, skin)
def star(n, at, s, c): return [box(n, at, [s, s, .02], c), box(n+"_b", at, [s, s, .026], c, rotate=[0, 0, 45])]

def alien_figure():
    g, suit, dk = "#7ed957", "#8e6fd8", "#141820"; hy, hr = .88, .30
    sk = [ball("head", [0, hy, 0], [.66, .52, .54], g), ball("chin", [0, hy-.15, .05], [.34, .28, .34], g, blend=.06), rod("neck", (0, .52, 0), (0, .7, 0), .055, g),
          rod("feeler", (.13, hy+.2, 0), (.25, hy+.46, 0), .024, g, mirror="x"), ball("knob", [.255, hy+.475, 0], .10, "#ffd23f", mirror="x"),
          rod("wave", (.19, .50, 0), (.40, .66, .06), .045, g), ball("palm", [.42, .70, .07], [.12, .15, .07], g),
          *[rod(f"finger{i}", (.42, .72, .07), (.42+dx, .81-abs(dx)*.4, .07), .024, g, round=1) for i, dx in enumerate((-.07, 0, .07))],
          rod("arm", (-.19, .50, 0), (-.30, .30, .04), .045, g), ball("fist", [-.31, .27, .045], .11, g),
          ball("eye", [.145, hy-.01, .225], [.19, .24, .11], dk, rotate=[0, 25, -24], mirror="x"), ball("glint", [.11, hy+.04, .285], .045, WHITE, mirror="x"),
          ball("nostril", [.022, hy-.13, .262], .022, "#2f7a24", mirror="x")]
    pts = [(x, hy-.20+1.4*x*x, .24) for x in (-.09, -.045, 0, .045, .09)]
    sk += [rod(f"smile{i}", a, b, .013, "#2f6a24", round=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    su = [lathe("torso", [0, .41, 0], [[.17, -.15], [.19, -.05], [.16, .10], [.07, .17]], suit), grp("leg", [rod("l", (.09, .08, 0), (.085, .30, 0), .065, suit), ball("boot", [.095, .06, .03], [.17, .12, .24], "#e8ecf2")], mirror="x"),
          ball("shoulder", [.16, .50, 0], .13, suit, mirror="x"), ring("belt", .31, .37, .20, .13, "#e8ecf2"), ball("badge", [0, .46, .165], [.09, .09, .05], "#ffd23f")]
    return fig(None, ["alien", "martian", "extraterrestrial"], "Painted little green alien: big head, big dark eyes, two antennae, purple suit, waving.",
               [("Ceramic", sk), ("Ceramic_suit", su)], depicts="alien")

def wizard_figure():
    skin, robe, deep, gold, be = "#f0c39a", "#2f55c8", "#213c94", "#ffc62b", "#ecebe4"
    m, sk, tp, _, shoes = person(1.6, .42, skin, robe, None, "#5a3424", hw=.20)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp)
    z = .69*w
    sk += [shoes]
    a1, h1 = arm("arm_r", (.17, sy-.04, 0), (.40, .80, .12), .065, robe, skin, .055)
    a2, h2 = arm("arm_l", (-.17, sy-.04, 0), (-.30, .66, .08), .065, robe, skin, .055)
    tp += a1+a2+[lathe("gown", [0, .40, 0], [[.34, -.37], [.33, -.32], [.23, .15], [.19, .32]], robe), ring("hem", .02, .10, .355, .25, gold), ring("belt", hip+.03, hip+.11, .24, .14, gold),
                 *[grp(f"star{i}", star("s", [0, 0, 0], .06, gold), at=p) for i, p in enumerate(((.12, .42, .26), (-.14, .25, .29), (.05, .17, .31)))]]
    sk += [h1, h2, ball("beard", [0, hy-.85*r, .62*r], [1.45*r, 1.2*r, .75*r], be), lathe("beard_tip", [0, hy-1.75*r, .72*r], [[0, -.17], [.05, -.08], [.11, .06], [.10, .13]], be),
           ball("moustache", [.22*r, hy-.3*r, .99*r], [.52*r, .22*r, .24*r], be, rotate=[0, 0, -18], mirror="x"), ball("hair", [0, hy-.3*r, -.45*r], [2.2*r, 1.7*r, 1.4*r], be),
           box("brow", [.34*r, hy+.22*r, .93*r], [.34*r, .09*r, .12*r], be, rotate=[0, 0, 10], mirror="x", round=.4)]
    cy = hy+.86*r
    hat = [cyl("brim", [0, cy, 0], .34, .045, robe, round=.4), lathe("cone", [0, cy+.26, 0], [[.21, -.26], [.14, -.02], [.075, .17], [0, .34]], robe),
           ring("band", cy+.02, cy+.08, .215, .17, gold), *[grp(f"hstar{i}", star("s", [0, 0, 0], .05, gold), at=p) for i, p in enumerate(((.04, cy+.18, .165), (-.05, cy+.33, .105)))]]
    staff = [rod("staff", (.43, .02, .14), (.40, 1.62, .11), .028, "#8a5a2c"), ball("orb", [.40, 1.70, .11], .16, "#5fe0f0"),
             *[rod(f"claw{i}", (.40, 1.58, .11), (.40+dx, 1.70, .11+dz), .024, "#8a5a2c") for i, (dx, dz) in enumerate(((.08, 0), (-.08, 0), (0, -.08)))]]
    return fig(None, ["wizard", "magician", "sorcerer"], "Painted wizard: blue robe with gold stars, tall pointed hat, long white beard, staff with a blue orb.",
               [("Ceramic", sk), ("Ceramic_robe", tp), ("Ceramic_hat", hat), ("Ceramic_staff", staff)], depicts="wizard")

def witch_figure():
    skin, dress, hat_, hc, wood = "#a8d878", "#6e3aa8", "#2a2433", "#ee7a1c", "#8a5a2c"
    m, sk, tp, _, _ = person(1.52, .42, skin, dress, None, hat_, hw=.17)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp)
    a1, h1 = arm("arm_r", (.14, sy-.03, 0), (.36, .72, .10), .052, dress, skin, .048)
    a2, h2 = arm("arm_l", (-.14, sy-.03, 0), (-.30, .60, .12), .052, dress, skin, .048)
    tp += a1+a2+[lathe("skirt", [0, .40, 0], [[.33, -.28], [.31, -.22], [.20, .12], [.14, .24]], dress), ring("belt", hip+.04, hip+.11, .185, .1, "#f0a428"),
                 box("buckle", [0, hip+.075, .18], [.09, .08, .035], "#ffd23f")]
    sk += [h1, h2, ball("nose_long", [0, hy-.2*r, 1.1*r], [.2*r, .2*r, .42*r], skin),
           grp("leg", [rod("l", (.09, .04, 0), (.09, .20, 0), .045, "#f2f0ea"), ball("shoe", [.095, .06, .05], [.15, .12, .26], hat_), rod("toe", (.095, .06, .14), (.10, .13, .22), .025, hat_, round=1)], mirror="x"),
           *[grp(f"stripe{i}", [cyl("s", [.09, 0, 0], .049, .03, hat_, mirror="x")], at=[0, y, 0]) for i, y in enumerate((.11, .17))]]
    hr = [x for x in hair(hy, r, hc) if x["name"] != "x"]+[ball("back", [0, hy-.6*r, -.6*r], [2.2*r, 2.0*r, 1.1*r], hc), spl("lock", [(.9*r, hy, -.04, .055), (1.15*r, hy-.8*r, 0, .06), (1.0*r, hy-1.4*r, .04, .025)], hc, .01, mirror="x")]
    cy = hy+.90*r
    hat = [cyl("brim", [0, cy, 0], .36, .045, hat_, round=.4), lathe("cone", [0, cy+.19, 0], [[.20, -.19], [.12, .02], [.055, .18], [.035, .24]], hat_),
           spl("tip", [(0, cy+.41, 0, .042), (.05, cy+.50, -.02, .034), (.14, cy+.50, -.03, .022)], hat_, .01), ring("band", cy+.02, cy+.09, .205, .15, "#f0a428")]
    broom = [rod("stick", (.36, .30, .10), (.37, 1.38, .09), .028, wood), lathe("straw", [.36, .165, .10], [[.13, -.165], [.11, -.04], [.045, .12], [.03, .17]], "#e8b84a"),
             grp("cuts", [box("c", [0, 0, .12], [.012, .2, .08], "#b98a2a")], at=[.36, .06, .10], mode="sub", repeat=rad(10, 0)), cyl("tie", [.36, .28, .10], .055, .05, "#d8341f")]
    return fig(None, ["witch"], "Painted friendly witch: green face, orange hair, purple dress, tall black hat, striped stockings, broom.",
               [("Ceramic", sk), ("Ceramic_hair", hr), ("Ceramic_dress", tp), ("Ceramic_hat", hat), ("Ceramic_broom", broom)], depicts="witch")

def mermaid_figure():
    skin, tail, fin, hc, shell, rock = "#a86a42", "#7a4fc4", "#ff9ec4", "#2a2030", "#ffb52e", "#8d8a82"
    hy, r = 1.10, .19; ty = .66
    rk = [ball("rock", [0, .19, -.05], [.80, .50, .66], rock), ball("rock2", [.24, .11, .14], [.46, .30, .42], "#7a776f"), span("cut", -1, 1, -1, 0, -1, 1, rock, mode="sub")]
    tl = [spl("tail", [(0, ty, -.04, .15), (0, .55, .14, .135), (.02, .46, .34, .11), (.14, .28, .43, .082), (.34, .13, .42, .055), (.50, .12, .36, .042)], tail, .03),
          *[ball(f"fluke{i}", [.62+dx, .13+dy, .32+dz], [.30, .06, .14], fin, rotate=[0, a, b]) for i, (dx, dy, dz, a, b) in enumerate(((-.0, .06, -.07, 30, 30), (.0, .0, .08, -35, 8)))],
          ball("hip", [0, ty, -.04], [.32, .24, .27], tail)]
    sk = [lathe("torso", [0, .80, -.04], [[.135, -.14], [.105, -.02], [.135, .09], [.06, .17]], skin), rod("neck", (0, .92, -.03), (0, 1.0, -.01), .045, skin), ball("head", [0, hy, 0], 2*r, skin),
          *face(hy, r, skin),
          rod("arm", (.13, .91, -.04), (.25, .70, -.02), .040, skin, mirror="x"), rod("fore", (.25, .70, -.02), (.17, .60, .10), .036, skin, mirror="x"), ball("hand", [.165, .59, .11], .085, skin, mirror="x")]
    hr = hair(hy, r, hc)+[ball("back", [0, hy-.5*r, -.65*r], [2.3*r, 2.2*r, 1.1*r], hc), spl("fall", [(0, hy-.6*r, -.14, .15), (0, .75, -.21, .13), (.05, .55, -.25, .06)], hc, .03),
                         spl("lock", [(.9*r, hy, -.04, .055), (1.1*r, hy-.9*r, -.02, .06), (.85*r, hy-1.6*r, .01, .025)], hc, .01, mirror="x"), *star("flower", [.16, hy+.11, .10], .07, "#ffd23f")]
    top = [ball("band", [0, .845, -.04], [.30, .19, .30], shell), ball("pearl", [0, .87, .11], .035, "#fff4e0")]
    return fig(None, ["mermaid"], "Painted mermaid sitting on a rock: long black hair with a yellow flower, golden top, violet tail with pink fins.",
               [("Stone", "stone", rk), ("Ceramic", sk), ("Ceramic_tail", tl), ("Ceramic_hair", hr), ("Ceramic_top", top)], depicts="mermaid")

def zombie_figure():
    skin, shirt, pants, hc = "#9cc47c", "#d8a03a", "#5a6478", "#3c4a2c"
    m, sk, tp, lg, shoes = person(1.65, .46, skin, shirt, pants, "#6a4a32", hw=.17)
    H, hip, w, sy, hy, r, lx = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r", "lx"))
    sk, tp = noarms(sk, tp)
    sk = [x for x in sk if x["name"] not in ("eye", "glint", "cheek") and not x["name"].startswith("smile")]
    on = lambda x, y, o=0: [x*r, hy+y*r, r*math.sqrt(1-x*x-y*y)+o*r]
    for i, (x, y, d, p) in enumerate(((.36, .10, .46, .17), (-.33, .02, .32, .12))):
        sk += [ball(f"white{i}", on(x, y, -.08), [d*r, d*r, .3*r], WHITE), ball(f"pupil{i}", on(x*.9, y-.03, .07), p*r, INK)]
    pts = [on(x, -.44+y, 0) for x, y in ((-.36, 0), (-.18, -.07), (0, .02), (.18, -.07), (.36, .01))]
    sk += [rod(f"mouth{i}", a, b, .05*r, "#4a2a30", round=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    sk += [box("tooth", on(.08, -.49, .03), [.11*r, .15*r, .08*r], WHITE), rod("scar", on(-.5, .42, 0), on(-.14, .52, 0), .025*r, "#4a6a38"),
           *[rod(f"stitch{i}", on(x-.02, y+.09, .01), on(x+.02, y-.09, .01), .022*r, "#4a6a38") for i, (x, y) in enumerate(((-.42, .445), (-.24, .49)))],
           shoes]
    for i, (sx, y) in enumerate(((1, -.05), (-1, -.11))):
        a, h = arm(f"arm{i}", (sx*.15, sy-.04, 0), (sx*.17, sy+y, .50), .05, shirt, skin, .055)
        tp += a; sk += [h]+[rod(f"finger{i}{j}", (sx*.17+dx, sy+y, .52), (sx*.17+dx*1.3, sy+y-.07, .60), .022, skin, round=1) for j, dx in enumerate((-.04, 0, .04))]
    tp += [box("patch", [.07, hip+.22, .69*w], [.11, .11, .04], "#8a5ab0", rotate=[0, 0, 15]), waist(m, pants),
           grp("rags", [box("r", [0, 0, .14], [.08, .08, .1], "#a8782a", rotate=[0, 0, 45], mode="sub")], mode="sub", at=[0, hip-.01*H, 0], repeat=rad(10, .03))]
    hr = [ball(f"tuft{i}", [x*r, hy+y*r, z*r], [.55*r, .5*r, .55*r], hc, rotate=[0, 0, a]) for i, (x, y, z, a) in enumerate(((0, .93, .15, 0), (.45, .82, 0, -30), (-.4, .85, -.2, 30), (0, .75, -.6, 0), (.6, .55, -.4, -50), (-.65, .5, -.35, 50)))]
    hr += [spl("sprig", [(0, hy+r, .05, .025), (.07, hy+1.35*r, .06, .022)], hc, .01)]
    return fig(None, ["zombie"], "Funny painted zombie: green skin, odd eyes, crooked grin with one tooth, patched shirt, arms held out.",
               [("Ceramic", sk), ("Ceramic_hair", hr), ("Ceramic_shirt", tp), ("Ceramic_trousers", lg)], depicts="zombie")

def skeleton_figure():
    b, dk = "#f3eedc", "#2b2630"; hy, r = 1.42, .24
    s = [ball("skull", [0, hy, 0], [.50, .46, .46], b), span("jaw", -.13, .13, hy-.31, hy-.15, -.02, .19, b, round=.5),
         ball("socket", [.095, hy+.0, .205], [.14, .16, .12], dk, mode="sub", mirror="x"), ball("pupil", [.095, hy-.005, .17], .058, "#ffffff", mirror="x"),
         ball("nose", [0, hy-.10, .225], [.05, .06, .06], dk, mode="sub"),
         box("grin", [0, hy-.215, .19], [.20, .022, .05], dk), grp("teeth", [box("t", [0, hy-.215, .19], [.014, .075, .055], dk)], repeat=lin(5, 1, 1, .042, 0, 0)),
         rod("spine", (0, .70, -.02), (0, hy-.24, -.02), .036, b), grp("vert", [cyl("v", [0, 0, -.02], .052, .034, b, round=.3)], at=[0, .83, 0], repeat=lin(1, 4, 1, 0, .065, 0)),
         rod("collar", (-.21, 1.10, -.01), (.21, 1.10, -.01), .034, b), rod("sternum", (0, .93, .11), (0, 1.10, .05), .030, b)]
    for i, (y, a) in enumerate(((1.04, .17), (.96, .175), (.88, .14))):
        s.append(grp(f"rib{i}", [cyl("o", [0, 0, 0], a, .045, b), cyl("i", [0, 0, 0], a-.042, .2, b, mode="sub"), cyl("spine_in", [0, 0, -a+.04], .045, .045, b)], at=[0, y, -.02+a-.04-.02]))
    s += [ball("pelvis", [.075, .68, -.01], [.17, .14, .12], b, mirror="x"), ball("pelvis_mid", [0, .66, -.01], [.12, .09, .09], b)]
    bone = lambda n, a, c, rr=.033: [rod(n, a, c, rr, b), ball(n+"_a", a, rr*2.6, b), ball(n+"_b", c, rr*2.6, b)]
    for sx in (1, -1):
        s += bone(f"thigh{sx}", (sx*.09, .66, 0), (sx*.13, .37, .0), .036)+bone(f"shin{sx}", (sx*.13, .37, 0), (sx*.14, .08, 0))
        s += [ball(f"foot{sx}", [sx*.15, .045, .06], [.13, .09, .23], b)]
    s += bone("upper_r", (.21, 1.10, -.01), (.38, .96, 0))+bone("fore_r", (.38, .96, 0), (.45, 1.22, .05), .028)
    s += bone("upper_l", (-.21, 1.10, -.01), (-.30, .88, 0))+bone("fore_l", (-.30, .88, 0), (-.34, .66, .05), .028)
    for n, (x, y, z), dy in (("hand_r", (.46, 1.27, .05), 1), ("hand_l", (-.345, .62, .055), -1)):
        s += [ball(n, [x, y, z], [.09, .10, .055], b)]+[rod(f"{n}{j}", (x, y, z), (x+dx, y+dy*.10, z), .022, b, round=1) for j, dx in enumerate((-.045, 0, .045))]
    base = [cyl("base", [0, -.02, .02], .34, .07, "#6e8a5a", round=.2)]
    for x in s: pass
    a, t, l = fig(None, ["skeleton"], "Friendly painted skeleton waving: round skull with a grin, ribs and bones, on a small round stand.",
                  [("Ceramic", s), ("Ceramic_base", base)], depicts="skeleton")
    for la in l: la["shapes"] = [grp(la["name"]+"_up", la["shapes"], at=[0, .055, 0])]
    return a, t, l

def unicorn():
    w, hoof, gold, pink = "#f8f6f2", "#c9a0e0", "#ffc62b", "#f7a8c4"
    rb = ["#f0506a", "#ff9d2e", "#ffd83f", "#53c86a", "#3fa9f0", "#9a6ae0"]
    body = [ball("chest", [0, .86, .30], [.54, .58, .56], w), ball("belly", [0, .84, 0], [.52, .52, .80], w, blend=.1), ball("rump", [0, .88, -.33], [.56, .56, .56], w, blend=.1),
            spl("neck", [(0, .94, .40, .19), (0, 1.22, .55, .13), (0, 1.40, .62, .12)], w, .08),
            ball("head", [0, 1.45, .66], [.32, .32, .34], w, blend=.05), spl("muzzle", [(0, 1.43, .72, .12), (0, 1.32, .93, .095)], w, .05),
            spl("fleg", [(.16, .80, .34, .12), (.17, .42, .38, .075), (.17, .12, .38, .065)], w, .04, mirror="x"),
            spl("hleg", [(.17, .86, -.34, .15), (.18, .52, -.44, .085), (.18, .12, -.38, .065)], w, .04, mirror="x"),
            spl("ear", [(.10, 1.56, .60, .055), (.15, 1.70, .58, .022)], w, .015, mirror="x")]
    face_ = [ball("eye", [.135, 1.49, .77], [.075, .10, .07], INK, mirror="x"), ball("glint", [.150, 1.52, .80], .028, WHITE, mirror="x"),
             ball("nostril", [.045, 1.32, 1.02], .032, "#d06a88", mirror="x"), ball("cheek", [.12, 1.38, .83], [.05, .06, .10], pink, mirror="x")]
    hooves = [cyl("fhoof", [.17, .06, .39], .085, .12, hoof, mirror="x", round=.25), cyl("hhoof", [.18, .06, -.37], .085, .12, hoof, mirror="x", round=.25)]
    horn = [lathe("horn", [0, 1.79, .72], [[.055, -.21], [.038, -.04], [.020, .10], [.008, .21]], gold)]
    horn = [grp("hornt", [lathe("h", [0, .19, 0], [[.058, -.19], [.038, -.02], [.020, .12], [.010, .21]], gold),
                          *[grp(f"g{i}", [cyl("o", [0, 0, 0], .09, .016, "#c98a10"), cyl("i", [0, 0, 0], .050-i*.009, .1, "#c98a10", mode="sub")], at=[0, .07+i*.075, 0], mode="sub") for i in range(4)]], at=[0, 1.56, .71], rotate=[22, 0, 0])]
    mane = []
    for i, (y, z) in enumerate(((1.60, .62), (1.52, .50), (1.39, .42), (1.26, .37), (1.14, .31), (1.04, .22))):
        mane.append(spl(f"mane{i}", [(0, y, z+.04, .085), (.08 if i % 2 else -.08, y-.06, z-.09, .075), (.15 if i % 2 else -.15, y-.18, z-.10, .028)], rb[i], .01))
    mane.append(spl("fore", [(0, 1.62, .66, .06), (.09, 1.62, .77, .045), (.14, 1.54, .80, .022)], rb[0], .01))
    for i, (x, c) in enumerate(((-.09, rb[0]), (-.03, rb[2]), (.03, rb[4]), (.09, rb[5]))):
        mane.append(spl(f"tail{i}", [(x*.4, 1.0, -.55, .065), (x*1.6, .95, -.80, .085), (x*2.2, .62, -.90, .075), (x*1.6, .32, -.80, .025)], c, .01))
    return fig(None, ["unicorn", "unicorn statue"], "Painted white unicorn: golden twisted horn, rainbow mane and tail, lilac hooves.",
               [("Ceramic", body+face_), ("Ceramic_hooves", hooves), ("Gold_horn", "gold", horn), ("Ceramic_mane", mane)], depicts="unicorn")

TYPES = {f.__name__: f for f in (unicorn, alien_figure, wizard_figure, witch_figure, mermaid_figure, zombie_figure, skeleton_figure)}
if __name__ == "__main__":
    for t in [a for a in sys.argv[1:] if a in TYPES] or list(TYPES):
        write(TYPES, [t], pack="everyday/props/decor")
