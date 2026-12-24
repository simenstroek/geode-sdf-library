"""Odds and ends. python tools/designs/ev_14.py [id ...] [cNN]."""
from ev_11 import *

def cardboard_box():
    c, in_, tp = "#c8955a", "#a77a45", "#e3c28c"
    W, D, H = .37, .30, .27
    b = [span("case", -W/2, W/2, 0, H, -D/2, D/2, c, round=.02), span("inside", -W/2+.012, W/2-.012, .012, H+.1, -D/2+.012, D/2-.012, in_, mode="sub"),
         grp("tape", [span("o", -.03, .03, -.002, .09, -D/2-.002, D/2+.002, tp), span("i", -.1, .1, .012, .2, -D/2+.012, D/2-.012, tp, mode="sub")])]
    fl = [grp("front", [box("f", [0, .055, 0], [W-.004, .12, .01], c)], at=[0, H-.004, D/2-.005], rotate=[48, 0, 0]),
          grp("back", [box("f", [0, .055, 0], [W-.004, .12, .01], c)], at=[0, H-.004, -D/2+.005], rotate=[-30, 0, 0]),
          grp("left", [box("f", [0, .042, 0], [.01, .092, D-.004], c)], at=[W/2-.005, H-.004, 0], rotate=[0, 0, -52]),
          grp("right", [box("f", [0, .042, 0], [.01, .092, D-.004], c)], at=[-W/2+.005, H-.004, 0], rotate=[0, 0, 52])]
    return thing("cardboard_box", ["box", "carton", "moving box", "package"], "Open cardboard moving box with four flaps folded out and brown tape.",
                 [("Cardboard", "cardboard", b), ("Cardboard_flaps", "cardboard", fl)], parts={"flaps": part(["Cardboard_flaps"], "hinge", [0, H, D/2], [1, 0, 0])}, setting=("home", "shop"))

def gift_box():
    red, gold = "#e0303c", "#ffd23a"
    b = [span("case", -.12, .12, 0, .20, -.12, .12, red, round=.04)]
    lid = [span("lid", -.132, .132, .185, .245, -.132, .132, "#f04b50", round=.08)]
    rib = [span("band_x", -.026, .026, .001, .186, -.124, .124, gold), span("band_z", -.124, .124, .001, .186, -.026, .026, gold)]
    loop = lambda s: grp(f"loop{s}", [S("cylinder", "o", [0, 0, 0], [.10, .036, .07], gold, axis="z", round=.2), S("cylinder", "i", [0, 0, 0], [.062, .08, .036], gold, axis="z", mode="sub")], at=[s*.042, .278, 0], rotate=[0, 0, s*22])
    bow = [span("top_x", -.026, .026, .19, .249, -.136, .136, gold), span("top_z", -.136, .136, .19, .249, -.026, .026, gold), loop(1), loop(-1), ball("knot", [0, .258, 0], [.044, .036, .044], gold),
           rod("tail", [0, .253, 0], [.05, .25, .08], .012, gold), rod("tail2", [0, .253, 0], [-.05, .25, .08], .012, gold)]
    return thing("gift_box", ["present", "gift", "birthday present"], "Red gift box with a gold ribbon and bow on a lift-off lid.",
                 [("Cardboard", "cardboard", b), ("Silk_ribbon", "silk", rib), ("Cardboard_lid", "cardboard", lid), ("Silk_bow", "silk", bow)],
                 parts={"lid": part(["Cardboard_lid", "Silk_bow"], "loose")})

def bone():
    c = "#f3ead2"
    s = [rod("shaft", [-.11, .036, 0], [.11, .036, 0], .02, c, round=0),
         grp("end", [ball("knob_a", [.114, .036, .024], [.062, .062, .062], c, blend=.01), ball("knob_b", [.114, .036, -.024], [.062, .062, .062], c, blend=.01)], mirror="x"),
         span("floor", -.3, .3, -.1, .008, -.2, .2, c, mode="sub")]
    return thing("bone", ["dog bone", "chew bone"], "Classic cartoon bone with two knobs at each end.", [("Bone", "bone", s)], setting=("home", "garden"))

def potted_flower():
    pot, soil, green, petal = "#c8643a", "#4a3020", "#3ea84a", "#ff4f8b"
    p = [lathe("pot", [0, .075, 0], [[.065, -.075], [.095, .075]], pot), cyl("rim", [0, .155, 0], .108, .035, "#d9774a", round=.15), cyl("hole", [0, .18, 0], .09, .05, "#8a4325", mode="sub")]
    so = [cyl("soil", [0, .148, 0], .092, .02, soil), ball("hump", [0, .155, 0], [.13, .03, .13], soil)]
    lf = [rod("stem", [0, .15, 0], [0, .34, .005], .009, green)]
    for s in (1, -1):
        lf.append(grp(f"leaf{s}", [ball("blade", [.055, 0, 0], [.11, .014, .055], green), box("rib", [.05, .007, 0], [.085, .004, .006], "#8fd66a")], at=[0, .225 if s > 0 else .20, 0], rotate=[0, 0 if s > 0 else 180, 28]))
    fl = [grp(f"petal{i}", [ball("p", [0, .057, 0], [.066, .09, .022], petal if i % 2 == 0 else "#ff6fa3")], at=[0, .345, .012], rotate=[0, 0, i*45]) for i in range(8)]
    fl += [ball("heart", [0, .345, .022], [.066, .066, .04], "#ffd21f"), ball("sepals", [0, .345, .0], [.06, .06, .028], petal)]
    return thing("potted_flower", ["flower", "rose", "flower pot", "plant"], "One big pink flower with a yellow centre on a stem with two leaves in a clay pot.",
                 [("Terracotta", "terracotta", p), ("Soil", "soil", so), ("Leaf", "leaf", lf), ("Flower_petals", "flower", fl)], setting=("garden", "home"))

def camping_tent():
    c, dk, flap, pole = "#ef7b24", "#8a4212", "#ffb02e", "#c9d0d6"
    E = lambda n, d, col, **k: ball(n, [0, 0, 0], [2.2+2*d, 2.76+2*d, 2.4+2*d], col, **k)
    door = lambda col, x0=-.55, x1=.55, **k: grp("door", [cyl("arch", [0, .28, .9], .55, 1.4, col, axis="z"), span("low", -.55, .55, -.1, .28, .2, 1.6, col), span("side", x0, x1, -.2, 1.0, .0, 1.8, col, mode="intersect")], **k)
    body = [E("dome", 0, c), E("inner", -.05, dk, mode="sub"), span("under", -2, 2, -2, 0, -2, 2, c, mode="sub"), door(dk, mode="sub"),
            S("cylinder", "floor", [0, .025, 0], [2.14, .05, 2.34], "#3d5a73"),
            grp("window", [cyl("w", [0, .72, 0], .28, 2.6, "#35566f", axis="x")], mode="sub")]
    fl = [grp("leaf", [E("o", .012, flap), E("i", -.05, flap, mode="sub")]), grp("clip", [door(flap, x0=.0)], mode="intersect"),
          span("under", -2, 2, -2, 0, -2, 2, flap, mode="sub")]
    def arc(n, ang):
        return grp(n, [E("o", .03, pole), E("i", -.03, pole, mode="sub"), box("slab", [0, 0, 0], [.06, 4, 4], pole, mode="intersect", rotate=[0, ang, 0]), span("under", -2, 2, -2, 0, -2, 2, pole, mode="sub")])
    return thing("camping_tent", ["tent", "dome tent"], "Orange dome tent with crossed poles, side windows and a half-open door flap.",
                 [("Synthetic", "synthetic", body), ("Aluminium_poles", "aluminium", [arc("a", 48), arc("b", -48)]), ("Synthetic_flap", "synthetic", fl)],
                 parts={"flap": part(["Synthetic_flap"], "hinge", [.5, .4, 1.0], [0, 1, 0])}, setting=("camp", "forest"))

def star():
    c, c2 = "#ffc61f", "#ffdc55"
    def arms(n, R_, d, col, yc):
        ri = R_*.46; b = ri*math.sin(math.radians(36)); y0 = ri*math.cos(math.radians(36)); h = R_-y0
        def cut(nm, p0, p1, nx, ny):
            l = math.hypot(nx, ny); nx, ny = nx/l, ny/l; mx, my = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2
            return box(nm, [mx+nx*.2, my+ny*.2, 0], [.4, .8, d+.1], col, mode="sub", rotate=[0, 0, math.degrees(math.atan2(ny, nx))])
        arm = lambda i: grp(f"arm{i}", [grp("point", [span("s", -.2, .2, -.02, R_, -d/2, d/2, col), cut("tip_r", (b, y0), (0, R_), h, b), cut("tip_l", (-b, y0), (0, R_), -h, b),
                                                     cut("wedge_r", (0, 0), (b, y0), y0, -b), cut("wedge_l", (0, 0), (-b, y0), -y0, -b)])], at=[0, yc, 0], rotate=[0, 0, i*72])
        return grp(n, [arm(i) for i in range(5)] + [cyl("core", [0, yc, 0], R_*.2, d, col, axis="z")])
    yc = .21*math.cos(math.radians(36))
    s = [arms("back", .21, .07, c, yc), arms("face", .15, .11, c2, yc)]
    return thing("star", ["gold star", "star shape"], "Fat golden five-point star with a raised inner star.", [("Gold", "gold", s)])

def heart():
    c = "#e8243c"; a = .16; k = a/(2*2**.5); cy = a/2**.5
    def layer(n, o, d):
        q = a-o
        return grp(n, [grp("lobes", [cyl("l", [k, cy+k+.002, 0], a/2-o, d, c, axis="z", round=.2)], mirror="x"),
                       box("v", [0, cy+.707*o+.002, 0], [q, q, d], c, rotate=[0, 0, 45], round=.08)], blend=.01)
    s = [layer("edge", 0, .065), layer("swell", .014, .095), layer("crown", .032, .12),
         ball("shine", [-.078, .195, .058], [.026, .046, .016], "#ff9aa6", rotate=[0, 0, -35])]
    return thing("heart", ["love heart", "valentine"], "Puffy glossy red heart standing on its point.", [("Enamel", "enamel", s)])

def crown():
    g, ruby, saph, vel = "#ffc62b", "#d81b45", "#2456d8", "#8e1f4a"
    gold = [ring("band", 0, .05, .095, .083, g), ring("lower", 0, .012, .101, .085, "#e0a91c"), ring("upper", .042, .054, .100, .085, "#e0a91c")]
    jr, js = [], []
    for i in range(8):
        a = i*45
        gold.append(grp(f"point{i}", [grp("spike", [box("s", [0, .082, .089], [.05, .07, .01], g), box("cut", [.042, .09, .089], [.04, .14, .05], g, mode="sub", rotate=[0, 0, 18], mirror="x")]),
                                      ball("tip", [0, .118, .089], .022, g)], rotate=[0, a, 0]))
        (jr if i % 2 == 0 else js).append(grp(f"jewel{i}", [ball("j", [0, .027, .096], [.026, .03, .016], ruby if i % 2 == 0 else saph)], rotate=[0, a, 0]))
    cap = [grp("cap", [ball("dome", [0, .035, 0], [.172, .13, .172], vel), span("under", -.2, .2, -.1, .02, -.2, .2, vel, mode="sub")])]
    return thing("crown", ["tiara", "king crown", "queen crown"], "Gold crown with eight points, rubies and sapphires round the band, and a velvet cap.",
                 [("Gold", "gold", gold), ("Ruby", "ruby", jr), ("Sapphire", "sapphire", js), ("Velvet_cap", "velvet", cap)], setting=("palace", "castle"))

def baseball_cap():
    blue, red, dk = "#2767d8", "#e23b34", "#1c4a9e"
    cp = [grp("crown", [ball("dome", [0, .012, -.02], [.19, .23, .20], blue), ball("hollow", [0, .012, -.02], [.172, .21, .182], dk, mode="sub"), span("under", -.2, .2, -.2, .012, -.2, .2, blue, mode="sub"),
                        span("seam_x", -.2, .2, .03, .2, -.022, -.018, dk, mode="seam", blend=.004), span("seam_z", -.002, .002, .03, .2, -.2, .2, dk, mode="seam", blend=.004)]),
          grp("brim", [S("cylinder", "disc", [0, .022, .055], [.17, .012, .20], red, round=.3), S("cylinder", "back_cut", [0, .022, -.02], [.172, .1, .182], red, mode="sub")]),
          ring_("band", -.02, .012, .028, .097, .085, "#1c4a9e")]
    return thing("baseball_cap", ["hat", "cap"], "Blue baseball cap with a red curved brim and top button.",
                 [("Cotton", "cotton", cp), ("Plastic_button", "plastic", [ball("button", [0, .127, -.02], [.032, .018, .032], red)])], mount="surface")
def ring_(n, z, y0, y1, a, b, c):
    """Elliptic band round the cap's mouth: half widths a (x) and a+.005 (z)."""
    return grp(n, [S("cylinder", "o", [0, (y0+y1)/2, z], [2*a, y1-y0, 2*a+.01], c), S("cylinder", "i", [0, (y0+y1)/2, z], [2*b, .1, 2*b+.01], c, mode="sub")])

def boot():
    lea, dk, sole = "#a5622e", "#7c4620", "#35302c"
    up = [S("cylinder", "shaft", [0, .20, -.06], [.115, .21, .13], lea, round=.15), ball("heel", [0, .09, -.07], [.125, .13, .13], lea, blend=.012), ball("toe", [0, .07, .085], [.13, .11, .13], lea, blend=.012),
          span("instep", -.06, .06, .05, .12, -.07, .08, lea, round=.5, blend=.012), span("level", -.2, .2, -.1, .045, -.3, .3, lea, mode="sub"), cyl("mouth", [0, .31, -.06], .043, .12, "#3a2012", mode="sub"),
          ring_("cuff", -.06, .278, .312, .064, .044, dk),
          *[rod(f"lace{i}", [-.032, y, z], [.032, y, z], .007, "#f2d27a") for i, (y, z) in enumerate(((.225, .006), (.19, .007), (.155, .009), (.127, .045)))]]
    so = [grp("sole", [S("cylinder", "toe", [0, 0.025, 0.076], [0.144, 0.05, 0.164], sole, round=.2), S("cylinder", "heel", [0, 0.025, -0.073], [0.132, 0.05, 0.142], sole, round=.2), span("mid", -0.066, 0.066, 0, 0.05, -0.068, 0.086, sole)]), span("waist", -.1, .1, -.05, .012, -.04, .01, sole, mode="sub"),
          grp("treads", [box("t", [0, 0, 0], [.18, .012, .009], sole)], at=[0, 0, .085], mode="sub", repeat=lin(1, 1, 4, 0, 0, .025))]
    return thing("boot", ["boots", "wellington", "work boot", "shoe"], "Brown ankle boot with yellow laces and a chunky dark sole.", [("Leather", "leather", up), ("Rubber_sole", "rubber", so)])

def sneaker():
    red, white, dk = "#e23b34", "#f6f6f2", "#9c241f"
    up = [ball("toe", [0, .05, .08], [.105, .07, .13], red), span("mid", -.051, .051, .03, .085, -.09, .08, red, round=.5, blend=.015), ball("heel", [0, .068, -.085], [.104, .10, .11], red, blend=.015),
          span("level", -.2, .2, -.1, .034, -.3, .3, red, mode="sub"), S("cylinder", "mouth", [0, .12, -.078], [.066, .08, .09], "#5a1210", mode="sub"),
          ring_("collar", -.078, .098, .114, .043, .032, white),
          box("stripe", [.052, .06, -.03], [.008, .016, .10], white, rotate=[14, 0, 0], mirror="x"), box("tongue", [0, .1, -.012], [.05, .016, .06], red, rotate=[20, 0, 0], round=.4)]
    so = [grp("sole", [S("cylinder", "toe", [0, 0.019, 0.085], [0.114, 0.038, 0.134], white, round=.2), S("cylinder", "heel", [0, 0.019, -0.093], [0.102, 0.038, 0.112], white, round=.2), span("mid", -0.051, 0.051, 0, 0.038, -0.088, 0.095, white)]), span("line", -.1, .1, .016, .022, -.2, .2, "#8d959d", mode="seam", blend=.004),
          ball("cap", [0, .038, .115], [.095, .045, .07], white)]
    la = []
    for i, (y, z) in enumerate(((.113, -.012), (.101, .018), (.090, .048), (.084, .075))):
        la += [rod(f"x{i}", [-.03, y-.004, z-.008], [.03, y, z+.01], .0055, white), rod(f"y{i}", [.03, y-.004, z-.008], [-.03, y, z+.01], .0055, white)]
    la += [rod("bow", [0, .114, -.012], [s*.04, .122, -.028], .0055, white) for s in (1, -1)]
    return thing("sneaker", ["shoe", "trainer", "running shoe"], "Red lace-up sneaker with a thick white sole, toe cap and side stripes.",
                 [("Canvas", "canvas", up), ("Rubber_sole", "rubber", so), ("Cotton_laces", "cotton", la)])

TYPES = {f.__name__: f for f in (cardboard_box, gift_box, bone, potted_flower, camping_tent, star, heart, crown, baseball_cap, boot, sneaker)}
if __name__ == "__main__": run(TYPES)
