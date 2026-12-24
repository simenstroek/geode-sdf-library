"""Painted clay figurines and the dragon statue. python tools/designs/ev_15.py [id ...] [cNN]. Facing +Z, on y = 0."""
from ev_11 import *

INK, WHITE = "#1f1a1c", "#f6f4ee"

def fig(is_, aka, about, layers, mats=None, depicts=None):
    """layers: (name, shapes) or (name, material, shapes); everything is painted."""
    ls = [l if len(l) == 3 else (l[0], "ceramic", l[1]) for l in layers]
    a, t, out = thing("figurine" if is_ is None else is_, aka, about, ls, setting=("home",))
    for v in t["layers"].values():
        if v["material"] != "gold": v["finish"] = ["painted"]
    t["depicts"] = depicts
    return a, t, out

def face(hy, r, skin, z0=0, ink=INK, nose=True):
    """Dot eyes, rosy cheeks and a smile on a head ball of radius r centred at (0, hy, z0)."""
    def on(x, y, out=0): return [x*r, hy+y*r, z0+r*math.sqrt(max(0, 1-x*x-y*y))+out*r]
    s = [ball("eye", on(.33, .02), [.17*r, .23*r, .13*r], ink, mirror="x"), ball("glint", on(.30, .07, .06), .06*r, WHITE, mirror="x"),
         ball("cheek", on(.55, -.24, -.03), [.24*r, .15*r, .1*r], "#e88078", mirror="x")]
    if nose: s.append(ball("nose", on(0, -.15), [.19*r, .16*r, .18*r], skin))
    pts = [on(x, -.42+.55*x*x, .0) for x in (-.27, -.14, 0, .14, .27)]
    return s+[rod(f"smile{i}", a, b, .042*r, "#8e2430", round=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]

def hair(hy, r, c, back=None, fringe=True):
    """A cap over the head with the face cut out of it."""
    cap = grp("cap", [ball("o", [0, hy+.07*r, -.05*r], [2.2*r, 2.16*r, 2.18*r], c),
                      box("face", [0, hy-.5*r, .85*r], [1.75*r, 1.9*r, 1.3*r], c, mode="sub", round=.55)])
    s = [cap]
    if fringe: s += [ball(f"fringe{i}", [x*r, hy+y*r, z*r], [.62*r, .34*r, .4*r], c, rotate=[0, 0, a]) for i, (x, y, z, a) in enumerate(((-.42, .64, .72, 25), (0, .73, .74, 8), (.42, .66, .70, -22)))]
    return s

def person(H, hd, skin, top, legs, shoe, sleeve=None, leg_top=None, hw=None, bare_arm=False):
    """Returns (measures, skin shapes, top shapes, leg shapes). H total height, hd head diameter."""
    r = hd/2; hy = H-r; sy = H-hd-.02*H; hip = .40*H if hd < .3*H else .33*H; w = hw or .115*H
    ar = .033*H; hx = w+.075*H; hand = hip+.01*H
    sk = [ball("head", [0, hy, 0], hd, skin), rod("neck", [0, sy-.04*H, 0], [0, hy-.7*r, 0], .045*H, skin),
          ball("ear", [r*.97, hy-.05*r, 0], [.2*r, .34*r, .24*r], skin, mirror="x"),
          grp("hand", [ball("mitt", [hx, hand, .01], [ar*2.2, ar*2.6, ar*2.1], skin), ball("thumb", [hx-ar*.8, hand+ar*.25, .01+ar*.8], ar, skin)], mirror="x"), *face(hy, r, skin)]
    shoulder = (w*.78, sy-.035*H, 0); wrist = (hx, hand+ar*.9, .008)
    tp = [S("cylinder", "torso", [0, (hip+sy)/2, 0], [2*w, sy-hip+.03*H, 1.35*w], top, round=.35), ball("shoulders", [0, sy-.025*H, 0], [2.05*w, .075*H, 1.3*w], top)]
    if bare_arm:
        mid = [a+(b-a)*.42 for a, b in zip(shoulder, wrist)]
        tp.append(grp("sleeve", [rod("s", shoulder, mid, ar*1.35, top, round=.5)], mirror="x"))
        sk.append(grp("arm", [rod("a", shoulder, wrist, ar*.95, skin)], mirror="x"))
    else:
        tp.append(grp("sleeve", [rod("s", shoulder, wrist, ar*1.15, sleeve or top, round=.6), ball("joint", shoulder, ar*2.6, sleeve or top)], mirror="x"))
    lx = w*.47; lr = .052*H
    lg = [grp("leg", [rod("l", [lx, .03*H, 0], [lx, hip+.02*H, 0], lr, leg_top or legs)], mirror="x")] if legs else []
    shoes = grp("shoes", [grp("shoe", [ball("s", [lx*1.05, .032*H, .022*H], [.115*H, .075*H, .165*H], shoe)], mirror="x"), box("under", [0, -.5*H, 0], [H, H, H], shoe, mode="sub")])
    m = dict(H=H, r=r, hy=hy, sy=sy, hip=hip, w=w, lx=lx, lr=lr, hx=hx, hand=hand, ar=ar)
    return m, sk, tp, lg, shoes

def belt(m, y, c):
    """An oval band just proud of the torso."""
    return S("cylinder", "belt", [0, y, 0], [2*m["w"]+.014, .06, 1.36*m["w"]+.014], c, round=.3)

def waist(m, c, h=.11):
    H, w, hip = m["H"], m["w"], m["hip"]
    return S("cylinder", "waist", [0, hip+.01*H, 0], [1.98*w, h*H, 1.36*w], c, round=.3)

def man_figure():
    hc = "#5a3820"; m, sk, tp, lg, shoes = person(1.75, .45, "#e9b48a", "#2f7fd0", "#8a6038", "#3a2a22")
    H = m["H"]; z = .68*m["w"]
    tp += [ball(f"button{i}", [0, m["sy"]-(.07+.075*i)*H, z], .03, WHITE) for i in range(3)]
    tp += [box("collar", [.05, m["sy"]+.005, z*.72], [.085, .04, .07], "#1f5f9f", rotate=[20, 0, -28], mirror="x")]
    lg += [waist(m, "#8a6038"), belt(m, m["hip"]+.065*H, "#3a2a22"), shoes]
    return fig(None, ["man", "guy", "person", "dad"], "Painted clay man: short brown hair, blue shirt, brown trousers.",
               [("Ceramic", sk), ("Ceramic_hair", hair(m["hy"], m["r"], hc)), ("Ceramic_shirt", tp), ("Ceramic_trousers", lg)], depicts="man")

def woman_figure():
    hc, top, sk_c = "#20161a", "#f2b134", "#2d9a8c"
    m, sk, tp, _, shoes = person(1.65, .43, "#8d5636", top, None, "#b8343c", hw=.175, bare_arm=True)
    H, hip, w, hy, r = (m[k] for k in ("H", "hip", "w", "hy", "r"))
    sk += [grp("leg", [rod("l", [m["lx"], .04, 0], [m["lx"], hip, 0], .062, "#8d5636")], mirror="x"), shoes]
    skirt = [lathe("skirt", [0, hip-.10, 0], [[.30, -.22], [.285, -.17], [.19, .12], [.17, .20]], sk_c),
             grp("folds", [cyl("f", [0, hip-.28, 0], .03, .3, sk_c, mode="sub")], mode="sub", repeat=rad(9, .315))]
    hr = hair(hy, r, hc)+[ball("back", [0, hy-.55*r, -.55*r], [2.15*r, 2.0*r, 1.15*r], hc), ball("lock", [.86*r, hy-.75*r, -.05*r], [.55*r, 1.3*r, .7*r], hc, mirror="x")]
    tp += [ball("necklace", [0, m["sy"]-.05, .68*w], .045, WHITE)]
    return fig(None, ["woman", "lady", "mom", "mum"], "Painted clay woman: long black hair, yellow top, teal skirt, red shoes.",
               [("Ceramic", sk), ("Ceramic_hair", hr), ("Ceramic_top", tp), ("Ceramic_skirt", skirt)], depicts="woman")

def boy_figure():
    m, sk, tp, _, shoes = person(1.2, .41, "#f6c6a0", "#e0433a", None, "#2f5fb8", bare_arm=True)
    H, hip, w, hy, r, lx = (m[k] for k in ("H", "hip", "w", "hy", "r", "lx"))
    sk += [grp("leg", [rod("l", [lx, .03, 0], [lx, hip, 0], .052, "#f6c6a0")], mirror="x"), grp("sock", [rod("s", [lx, .05, 0], [lx, .14, 0], .058, WHITE)], mirror="x"), shoes]
    tp += [belt(m, hip+.165, "#ffd23f")]
    sh = [waist(m, "#2b5f4a", .12), grp("short", [rod("s", [lx, hip-.13, 0], [lx, hip+.02, 0], .072, "#2b5f4a")], mirror="x")]
    hr = hair(hy, r, "#a5561c")+[ball("tuft", [.02, hy+1.08*r, .25*r], [.5*r, .36*r, .55*r], "#a5561c", rotate=[0, 0, -20])]
    return fig(None, ["boy", "son", "brother", "kid"], "Painted clay boy: ginger hair, red shirt with a yellow stripe, green shorts.",
               [("Ceramic", sk), ("Ceramic_hair", hr), ("Ceramic_shirt", tp), ("Ceramic_shorts", sh)], depicts="boy")

def girl_figure():
    skin, dc, hc = "#b9774e", "#e2559a", "#35201a"
    m, sk, tp, _, shoes = person(1.2, .41, skin, dc, None, "#7a2f8f", bare_arm=True)
    H, hip, w, hy, r, lx = (m[k] for k in ("H", "hip", "w", "hy", "r", "lx"))
    sk += [grp("leg", [rod("l", [lx, .03, 0], [lx, hip, 0], .048, skin)], mirror="x"), grp("sock", [rod("s", [lx, .05, 0], [lx, .13, 0], .055, WHITE)], mirror="x"), shoes]
    tp += [lathe("skirt", [0, hip-.02, 0], [[.235, -.13], [.22, -.09], [.14, .09], [.13, .13]], dc), ring("hem", hip-.13, hip-.095, .241, .18, WHITE),
           ball("collar", [.05, m["sy"]-.015, w*.66], [.09, .06, .04], WHITE, mirror="x")]
    hr = hair(hy, r, hc)+[spl("tail", [(0, hy+.55*r, -.9*r, .06), (0, hy+.2*r, -1.35*r, .085), (0, hy-.55*r, -1.35*r, .06), (0, hy-.95*r, -1.15*r, .025)], hc, .01),
                          ball("tie", [0, hy+.55*r, -.98*r], [.16, .12, .12], "#ffd23f")]
    return fig(None, ["girl", "daughter", "sister"], "Painted clay girl: dark ponytail with a yellow tie, pink dress.",
               [("Ceramic", sk), ("Ceramic_hair", hr), ("Ceramic_dress", tp)], depicts="girl")

def baby_figure():
    skin, nap = "#f3bd98", "#f4f8ff"; r = .105; hy = .33
    sk = [ball("head", [0, hy, .01], 2*r, skin), ball("belly", [0, .15, 0], [.19, .21, .165], skin), ball("ear", [r*.97, hy, .01], [.022, .036, .026], skin, mirror="x"),
          grp("arm", [rod("a", [.072, .21, 0], [.15, .11, .075], .032, skin, round=1), ball("hand", [.153, .108, .08], .072, skin)], mirror="x"),
          grp("leg", [rod("l", [.055, .07, .02], [.125, .045, .17], .044, skin, round=1), ball("foot", [.128, .05, .185], [.085, .10, .07], skin)], mirror="x"),
          *face(hy, r, skin, z0=.01),
          ball("curl", [0, hy+r+.004, .03], [.05, .036, .05], "#c88a34"), ball("curl2", [.022, hy+r+.022, .032], .028, "#c88a34"),
          ball("button", [0, .15, .083], .012, "#c9826a")]
    di = [ball("nappy", [0, .07, 0], [.205, .14, .185], nap), box("under", [0, -.5, 0], [1, 1, 1], nap, mode="sub"),
          ring("band", .098, .122, .098, .06, "#8fd0f0"), ball("pin", [0, .11, .097], [.03, .022, .014], "#f2b134")]
    return fig(None, ["baby", "infant"], "Painted clay baby sitting in a nappy, with one curl.", [("Ceramic", sk), ("Ceramic_diaper", di)], depicts="baby")

def doctor_figure():
    skin, coat, hc = "#a96b45", "#fbfcff", "#2a1d18"
    m, sk, tp, lg, shoes = person(1.72, .44, skin, coat, "#3d5a80", "#2a2a30")
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r")); z = .69*w
    tp += [lathe("tail", [0, hip-.12, 0], [[.215, -.22], [.21, -.15], [.19, .20]], coat), box("vee", [0, sy-.08, z], [.15, .2, .07], "#3aa6a0", round=.1),
           box("lapel", [.095, sy-.12, z+.01], [.06, .25, .04], "#e4e9f2", rotate=[0, 0, -20], mirror="x"), box("split", [0, hip-.27, .2], [.02, .46, .09], "#9aa6b8", mode="sub"),
           *[ball(f"button{i}", [.035, sy-.28-.14*i, z+.02 if i < 2 else .2], .035, "#8d9bb0") for i in range(3)],
           box("pocket", [.11, hip+.02, .165], [.09, .09, .03], "#e4e9f2", mirror="x")]
    dk = "#2b323c"; f = z+.045
    st = [grp("tube", [rod("a", [.085, sy+.02, .08], [.085, sy-.17, f], .017, dk), rod("b", [.085, sy-.17, f], [0, sy-.27, f+.005], .017, dk)], mirror="x"),
          rod("drop", [0, sy-.27, f+.005], [0, sy-.37, f+.015], .017, dk), cyl("disc", [0, sy-.39, f+.015], .05, .03, "#c6ced5", axis="z", round=.3),
          rod("neckpiece", [-.085, sy+.02, .08], [-.07, sy+.04, -.05], .017, dk), rod("neck2", [-.07, sy+.04, -.05], [.07, sy+.04, -.05], .017, dk), rod("neck3", [.07, sy+.04, -.05], [.085, sy+.02, .08], .017, dk)]
    lg += [waist(m, "#3d5a80"), shoes]
    hr = hair(hy, r, hc)+[ball("bun", [0, hy+.55*r, -.95*r], .9*r, hc)]
    return fig(None, ["doctor", "nurse"], "Painted clay doctor: white coat, teal top, stethoscope, hair in a bun.",
               [("Ceramic", sk+lg+hr), ("Ceramic_coat", tp), ("Ceramic_stethoscope", st)], depicts="doctor")

def police_officer_figure():
    navy, dk, gold = "#26407a", "#16223f", "#ffc93c"
    m, sk, tp, lg, shoes = person(1.73, .44, "#efbd94", navy, navy, "#14161c")
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r")); z = .68*w
    tp += [ball("badge", [.09, sy-.14, z], [.075, .085, .035], gold), box("tie", [0, sy-.12, z], [.055, .22, .035], dk),
           box("collar", [.05, sy+.005, z*.72], [.085, .04, .07], "#8fc0f0", rotate=[20, 0, -28], mirror="x"),
           box("shoulder", [w*.82, sy+.022, 0], [.11, .03, .09], dk, rotate=[0, 0, -20], mirror="x"), box("pocket", [.09, sy-.26, z], [.085, .07, .03], dk, mirror="x")]
    lg += [waist(m, navy), belt(m, hip+.07, "#14161c"), box("buckle", [0, hip+.07, z+.012], [.075, .06, .03], gold), shoes]
    cap = [lathe("crown", [0, hy+.93*r, -.02], [[.19, -.055], [.195, -.02], [.265, .065], [.25, .095], [0, .115]], navy),
           ring("band", hy+.93*r-.065, hy+.93*r-.015, .207, .15, dk, at=[0, 0, -.02]), cyl("peak", [0, hy+.66*r, .175], .135, .028, "#14161c", rotate=[12, 0, 0], round=.3),
           ball("cap_badge", [0, hy+1.08*r, .195], [.065, .075, .035], gold)]
    hr = [grp("hair", [ball("o", [0, hy+.02, -.03], [2.12*r, 2.0*r, 2.1*r], "#6a4226"), box("face", [0, hy-.3*r, .75*r], [2.4*r, 2.4*r, 1.5*r], "#6a4226", mode="sub", round=.3)])]
    return fig(None, ["cop", "police officer", "policeman", "policewoman"], "Painted clay police officer: navy uniform, peaked cap, plain badge.",
               [("Ceramic", sk+lg+hr), ("Ceramic_uniform", tp), ("Ceramic_cap", cap)], depicts="police_officer")

def king_figure():
    skin, red, robe, gold, trim = "#d99c70", "#c32b38", "#3154b4", "#ffc62b", "#f4f1e8"
    m, sk, tp, _, shoes = person(1.68, .44, skin, robe, None, "#5a3424", hw=.21)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r")); z = .69*w
    tp += [lathe("tunic", [0, .42, 0], [[.27, -.34], [.265, -.30], [.20, .30]], robe), ring("hem", .08, .15, .285, .2, gold), S("cylinder", "belt", [0, hip+.06, 0], [.45, .08, .33], gold, round=.3), shoes]
    be = "#e9e6dd"
    tp += hair(hy, r, be, fringe=False)+[ball("beard", [0, hy-.82*r, .62*r], [1.35*r, 1.15*r, .75*r], be), ball("tip", [0, hy-1.3*r, .68*r], [.7*r, .7*r, .55*r], be),
          ball("moustache", [.2*r, hy-.3*r, .97*r], [.48*r, .2*r, .22*r], be, rotate=[0, 0, -18], mirror="x")]
    cl = [grp("cloak", [lathe("o", [0, (sy+.02)/2+.02, -.03], [[.39, -(sy)/2], [.37, -(sy)/2+.08], [.24, sy/2-.06], [.20, sy/2-.01]], red),
                        box("open", [0, .5, .42], [1.2, 2, .76], red, mode="sub")]),
          ring("collar", sy-.04, sy+.045, .235, .08, trim, at=[0, 0, -.02], round=.4), grp("edge", [rod("e", [.21, sy-.03, .03], [.33, .04, .03], .032, trim)], mirror="x")]
    cy = hy+.82*r
    cr = [ring("band", cy, cy+.09, .175, .14, gold)]+[grp("points", [box("p", [0, cy+.13, .157], [.07, .09, .035], gold), ball("tip", [0, cy+.19, .157], .055, gold)], repeat=rad(6, 0)),
          ball("jewel", [0, cy+.045, .175], [.055, .06, .03], "#d81b45")]
    return fig(None, ["king"], "Painted stone king: gold crown, white beard, red cloak over a blue robe.",
               [("Stone", "stone", sk+tp), ("Gold_crown", "gold", cr), ("Stone_cloak", "stone", cl)], depicts="king")

def princess_figure():
    skin, pink, deep, hc, gold = "#f8cfae", "#f58ac0", "#d8479a", "#f2c544", "#ffc62b"
    m, sk, tp, _, _ = person(1.34, .42, skin, pink, None, "#d8479a", bare_arm=True, hw=.13)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    dr = tp+[lathe("gown", [0, .28, 0], [[.43, -.28], [.42, -.22], [.33, .02], [.19, .21], [.12, .30]], pink),
             grp("folds", [ball("f", [0, .12, 0], [.07, .5, .07], deep, mode="sub")], mode="sub", repeat=rad(10, .40)),
             ring("sash", hip+.03, hip+.085, .145, .09, deep), ball("puff", [w*.92, sy-.04, 0], .12, deep, mirror="x"), ball("gem", [0, sy-.09, w*.68], .045, "#5fd0f0")]
    hr = hair(hy, r, hc)+[ball("back", [0, hy-.6*r, -.6*r], [2.1*r, 2.1*r, 1.1*r], hc), spl("lock", [(.9*r, hy, -.1, .05), (1.1*r, hy-.8*r, -.02, .055), (.9*r, hy-1.35*r, .03, .025)], hc, .01, mirror="x")]
    cy = hy+.98*r
    ti = [ring("band", cy-.012, cy+.022, .095, .07, gold), box("p", [0, cy+.05, .082], [.045, .07, .03], gold), box("s", [.045, cy+.035, .07], [.033, .05, .03], gold, mirror="x"),
          ball("tip", [0, cy+.095, .082], .042, "#f06aa0"), ball("tips", [.045, cy+.068, .07], .032, gold, mirror="x")]
    return fig(None, ["princess", "queen"], "Painted clay princess: golden hair, tiara, pink ball gown.",
               [("Ceramic", sk), ("Ceramic_hair", hr), ("Ceramic_dress", dr), ("Gold_tiara", "gold", ti)], depicts="princess")

def ghost_figure():
    w = "#f2f5ff"
    s = [lathe("sheet", [0, .34, 0], [[.25, -.34], [.235, -.26], [.19, -.02], [.21, .22]], w), ball("dome", [0, .60, 0], [.42, .55, .40], w, blend=.05),
         grp("hem", [ball("bite", [0, .0, 0], [.13, .19, .13], "#c5cde6", mode="sub")], mode="sub", repeat=rad(8, .255)),
         grp("arm", [spl("a", [(.14, .50, 0, .075), (.25, .47, .06, .055), (.30, .53, .11, .04)], w, .03)], mirror="x")]
    ink = "#14151c"
    e = [ball("eye", [.075, .66, .175], [.065, .095, .05], ink, mirror="x"), ball("glint", [.064, .68, .2], .022, WHITE, mirror="x"),
         ball("cheek", [.13, .58, .148], [.05, .03, .04], "#f5a0b0", mirror="x")]
    pts = [(-.07, .565, .175), (-.035, .535, .188), (0, .525, .192), (.035, .535, .188), (.07, .565, .175)]
    e += [rod(f"smile{i}", a, b, .012, ink, round=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    a, t, l = thing("figurine", ["ghost", "spook"], "Cute smiling sheet ghost in white porcelain with raised arms.", [("Porcelain", "porcelain", s), ("Obsidian_eyes", "obsidian", e)])
    t["depicts"] = "ghost"
    return a, t, l

def monster_figure():
    fur, pale, horn = "#8a4fd0", "#b98aec", "#ffd66b"
    b = [ball("body", [0, .47, 0], [.66, .70, .56], fur), ball("belly", [0, .33, .15], [.42, .36, .28], pale),
         grp("foot", [ball("f", [.17, .08, .08], [.23, .17, .28], fur), ball("toe", [.11, .045, .21], .08, pale), ball("toe2", [.17, .048, .22], .085, pale), ball("toe3", [.23, .045, .21], .08, pale)], mirror="x"),
         grp("arm", [spl("a", [(.28, .48, 0, .09), (.40, .42, .04, .075), (.43, .30, .08, .085)], fur, .02)], mirror="x"),
         grp("mouth", [ball("m", [0, .42, .27], [.36, .20, .16], "#4a1030"), box("top", [0, .545, .27], [.5, .2, .4], "#4a1030", mode="sub")]),
         box("tooth", [.085, .425, .335], [.065, .065, .045], WHITE, mirror="x", round=.3), ball("tongue", [0, .355, .315], [.15, .07, .06], "#f0607a")]
    for i, (x, y, z, a) in enumerate(((.33, .58, 0, -55), (.33, .40, -.08, -100), (.27, .70, -.02, -35), (.08, .81, .06, -10), (.0, .83, -.06, 0), (.25, .24, -.1, -125))):
        b.append(spl(f"tuft{i}", [(x, y, z, .075), (x+.07*math.cos(math.radians(a+90)) if x == 0 else x+.075, y+.035, z, .045), (x+.11 if x else .03, y+.09 if y > .7 else y+.02, z, .014)], fur, .03, **({"mirror": "x"} if x else {})))
    ho = [spl("horn", [(.15, .76, 0, .065), (.22, .88, 0, .048), (.22, .98, 0, .016)], horn, .01, mirror="x")]
    ey = [ball("white", [.11, .63, .235], [.17, .19, .10], WHITE, mirror="x"), ball("pupil", [.095, .625, .282], [.075, .09, .045], INK, mirror="x"), ball("glint", [.08, .65, .303], .026, WHITE, mirror="x")]
    return fig(None, ["monster", "creature"], "Round furry purple monster with a big grin, two teeth and yellow horns.",
               [("Ceramic", b), ("Ceramic_horns", ho), ("Ceramic_eyes", ey)], depicts="monster")

def dragon_statue():
    g, belly, wing, gold = "#2f9e58", "#f0d678", "#e8622c", "#ffd23f"
    b = [ball("chest", [0, .92, .12], [.80, 1.0, .74], g), ball("rump", [0, .55, -.22], [.95, .85, .90], g, blend=.15),
         spl("neck", [(0, 1.15, .18, .28), (0, 1.55, .28, .20), (0, 1.80, .38, .19)], g, .1),
         ball("head", [0, 1.90, .42], [.62, .54, .58], g, blend=.05), ball("snout", [0, 1.80, .76], [.40, .28, .48], g, blend=.08),
         ball("nostril", [.09, 1.90, .93], [.09, .08, .09], g, mirror="x"), ball("hole", [.09, 1.915, .975], .035, "#14331f", mirror="x"),
         box("mouth", [0, 1.73, .95], [.6, .024, .55], "#14331f", mode="seam", blend=.014),
         grp("haunch", [ball("h", [.40, .46, -.14], [.40, .66, .62], g), ball("foot", [.45, .10, .20], [.32, .22, .52], g),
                        *[ball(f"claw{i}", [.45+x, .06, .45], [.075, .09, .11], "#f4efd8") for i, x in enumerate((-.09, 0, .09))]], mirror="x"),
         grp("foreleg", [spl("l", [(.26, 1.05, .32, .14), (.28, .62, .50, .10), (.27, .14, .55, .09)], g, .04), ball("paw", [.27, .09, .62], [.27, .19, .34], g),
                         *[ball(f"claw{i}", [.27+x, .05, .77], [.065, .08, .10], "#f4efd8") for i, x in enumerate((-.08, 0, .08))]], mirror="x"),
         spl("tail", [(0, .45, -.50, .28), (.08, .22, -.90, .19), (.45, .15, -1.02, .14), (.82, .12, -.70, .11), (.86, .11, -.20, .08), (.78, .11, .12, .055)], g, .05),
         ball("tip", [.78, .11, .15], [.22, .13, .26], wing)]
    for i, (y, z, r) in enumerate(((.93, .57, .30), (.73, .55, .28), (1.13, .53, .28), (1.34, .46, .22), (.55, .42, .25))):
        b.append(ball(f"plate{i}", [0, y, z], [r*1.5, .19, .18], belly))
    for i, (y, z, s) in enumerate(((2.19, .34, .17), (2.07, .11, .17), (1.79, .07, .19), (1.54, .02, .20), (1.30, -.19, .21), (1.02, -.50, .22), (.72, -.66, .22), (.45, -.87, .19))):
        b.append(box(f"spine{i}", [0, y, z], [.075, s, s], gold, rotate=[45, 0, 0], round=.15))
    b += [spl("horn", [(.17, 2.08, .32, .08), (.24, 2.24, .18, .055), (.27, 2.33, .02, .022)], gold, .01, mirror="x"),
          spl("ear", [(.26, 1.93, .33, .08), (.42, 2.00, .24, .05), (.50, 2.06, .18, .02)], g, .02, mirror="x")]
    bone = [(0, 0), (.30, .62), (.82, .80)]
    wg = [grp("wing", [grp("membrane", [box("sheet", [.42, .24, 0], [.84, 1.0, .055], wing, rotate=[0, 0, 0]),
                                        box("above", [.42, 1.25, 0], [2.0, 1.0, .3], wing, mode="sub", rotate=[0, 0, 0]),
                                        box("slant", [-.12, .78, 0], [.9, .5, .3], wing, mode="sub", rotate=[0, 0, 60]),
                                        *[cyl(f"scallop{i}", [x, y, 0], .17, .4, wing, axis="z", mode="sub") for i, (x, y) in enumerate(((.17, -.28), (.50, -.25), (.82, -.19)))]]),
                       spl("arm", [(0, .05, 0, .085), (.30, .66, 0, .065), (.84, .75, 0, .035)], g, .01),
                       rod("rib", [.30, .66, 0], [.34, -.10, 0], .032, g), rod("rib2", [.30, .66, 0], [.66, -.06, 0], .032, g)],
              at=[.15, 1.08, -.13], rotate=[0, 28, 0], mirror="x")]
    ey = [ball("white", [.155, 2.00, .655], [.16, .19, .10], WHITE, mirror="x"), ball("pupil", [.15, 1.995, .70], [.08, .105, .05], INK, mirror="x"), ball("glint", [.135, 2.025, .722], .028, WHITE, mirror="x")]
    a, t, l = fig("dragon", ["dragon statue"], "Friendly sitting green dragon statue: orange wings, golden spines and horns, curled tail.",
                  [("Stone", "stone", b), ("Stone_wings", "stone", wg), ("Stone_eyes", "stone", ey)], depicts="dragon")
    return a, t, l

TYPES = {f.__name__: f for f in (man_figure, woman_figure, boy_figure, girl_figure, baby_figure, doctor_figure, police_officer_figure, king_figure, princess_figure, ghost_figure, monster_figure, dragon_statue)}
if __name__ == "__main__": run(TYPES)
