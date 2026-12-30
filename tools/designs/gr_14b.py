"""Grow sheet 14, rows 3 and 4: eye patch, make-up, masks, cape and costumes."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from people import cloak, bigger

BK, BK2, SIL = "#484851", "#606069", "#e3eaee"
SURF = {"mount": "surface", "setting": ["home", "bedroom"]}
def tg(**k): return {**SURF, **k}


@piece("eye_patch")
def eye_patch():
    # patch 8 x 6.4 cm on a head band 18 x 19 cm
    pts = [(-.012, 0), (.012, 0), (.030, .016), (.040, .042), (.036, .058), (.015, .064), (-.015, .064), (-.036, .058), (-.040, .042), (-.030, .016)]
    pad = [(x*.82, .032+(y-.032)*.80) for x, y in pts]
    patch = [poly("shield", pts, .091, .097, BK, soft=.006), grp("pad", [poly("dome", pad, .093, .1015, BK2, soft=.009)], blend=.003)]
    n = 28; loop = [[.088*math.sin(2*math.pi*i/n), .050, .094*math.cos(2*math.pi*i/n)] for i in range(n+1)]
    band = [rod(f"b{i}", loop[i], [loop[i+1][0], .050, loop[i+1][2]], .0024, BK) for i in range(n)]
    band += [rod(f"c{i}", [loop[i][0], .0555, loop[i][2]], [loop[i+1][0], .0555, loop[i+1][2]], .0024, BK) for i in range(n)]
    band += [rod(f"d{i}", [loop[i][0], .0528, loop[i][2]], [loop[i+1][0], .0528, loop[i+1][2]], .0022, BK) for i in range(n)]
    loops = [bx("tab", .034, .042, .0455, .060, .0855, .097, BK2, round=.3, mirror="x")]
    return "Eye patch: domed shield pad with stitched border step, side tabs and an elastic head band, as worn", [layer("Leather", "leather", patch), layer("Cloth_band", "cloth", band+loops)], {"mount": "surface", "setting": ["home", "shop"]}


def palette(w, d, hb, cols, rows, colours, brush_h):
    """Open hinged palette: tray with pans and an applicator trough, lid with a mirror standing back."""
    hw, hd = w/2, d/2
    tray = [bx("tray", -hw, hw, 0, hb, -hd, hd, BK, round=.12)]
    x0, x1, z0, z1 = -hw+.008, hw-.008, -hd+.008, hd-.028
    pw, pd = (x1-x0)/cols, (z1-z0)/rows
    pans = {}
    for r in range(rows):
        for c in range(cols):
            a, b = x0+c*pw, z0+r*pd
            tray.append(bx(f"well{r}{c}", a+.0012, a+pw-.0012, hb-.004, hb+.02, b+.0012, b+pd-.0012, BK2, mode="sub"))
            col = colours[(r*cols+c) % len(colours)]
            pans.setdefault(col, []).append(bx(f"pan{r}{c}", a+.0015, a+pw-.0015, hb-.0045, hb-.0006, b+.0015, b+pd-.0015, col, round=.08))
    tray.append(bx("trough", -hw+.010, hw-.010, hb-.0055, hb+.02, hd-.024, hd-.007, BK2, mode="sub", round=.3))
    zb = hd-.0155; yb = hb-.0025
    tray.append(bx("catch", -.012, .012, hb*.25, hb*.75, hd-.002, hd+.0015, BK2, round=.2))
    stick = [rod("stick", [-hw*.66, yb, zb], [hw*.66, yb, zb], .0025, BK2, round_=.5)]
    tips = [ball("tip", [hw*.70, yb+.0004, zb], [.017, .0075, .010], "#efc7ae", mirror="x")]
    L_ = d*.98
    plate = [bx("plate", -hw, hw, 0, .008, 0, L_, BK, round=.2), bx("recess", -hw+.007, hw-.007, -.01, .003, .007, L_-.007, BK2, mode="sub")]
    lid = grp("lid", plate, at=[0, hb+.001, -hd], rotate=[-103, 0, 0])
    glass = grp("mirror", [bx("glass", -hw+.0072, hw-.0072, .0015, .0035, .0072, L_-.0072, SIL)], at=[0, hb+.001, -hd], rotate=[-103, 0, 0])
    hinge = cyl("hinge", [hw*.55, hb, -hd], .0035, hw*.5, BK2, axis="x", mirror="x")
    ls = [layer("Plastic", "plastic", tray+[hinge]), layer("Plastic_lid", "plastic", [lid]), layer("Mirror_glass_lid", "mirror_glass", [glass]),
          layer("Plastic_stick", "plastic", stick), layer("Foam", "foam", tips)]
    for i, (col, sh) in enumerate(pans.items()): ls.append(layer(f"Clay_{i+1}", "clay", sh, rough=.75))
    return ls, {"parts": {"lid": part(["Plastic_lid", "Mirror_glass_lid"], "hinge", [0, hb, -hd], [1, 0, 0])}}


@piece("makeup_kit")
def makeup_kit():
    # compact 13 x 8.5 cm, lid open
    ls, t = palette(.130, .085, .016, 4, 1, ["#f2c3a4", "#e8ad8e", "#8d5e4c", "#bd7a63"], 0)
    return "Make-up kit: open compact with four pressed powder pans, a two-ended sponge applicator and a mirror lid", ls, tg(**t)


@piece("eyeshadow")
def eyeshadow():
    # palette 18 x 11.5 cm with fifteen shades
    cols = ["#d9a08c", "#f0c2ab", "#c9857c", "#b96f5e", "#e09a7c",
            "#a5626b", "#c9857c", "#8a5068", "#d9a08c", "#b96f5e",
            "#7a4a58", "#8a5068", "#a5626b", "#7a4a58", "#c9857c"]
    ls, t = palette(.180, .115, .014, 5, 3, cols, 0)
    return "Eyeshadow palette: fifteen pressed shades in rose, plum and peach, applicator, mirror lid standing open", ls, tg(**t)


@piece("mascara")
def mascara():
    # tube 10.5 cm, cap with wand 17 cm
    X, Y = -.0112, .0112
    tube = [lathe("tube", [X, 0, 0], [[.0095, 0], [.0115, .002], [.0115, .100], [.0100, .104]], BK), cyl("neck", [X, .109, 0], .0075, .012, BK2),
            torus("thread1", [X, .107, 0], .0075, .0011, BK2), torus("thread2", [X, .112, 0], .0075, .0011, BK2), cyl("mouth", [X, .113, 0], .0042, .016, "#111114", mode="sub")]
    cap = [lathe("cap", [Y, 0, 0], [[.0095, 0], [.0112, .002], [.0112, .052], [.0100, .055]], BK), torus("lip", [Y, .054, 0], .0092, .0011, SIL),
           cyl("collar", [Y, .057, 0], .0058, .008, BK2), rod("stem", [Y, .055, 0], [Y, .133, 0], .0021, BK2)]
    brush = [lathe("core", [Y, 0, 0], [[.0022, .128], [.0048, .136], [.0052, .160], [.0030, .170], [.0012, .173]], "#232327")]
    brush += [grp("tuft", [torus("r", [0, 0, 0], .0054, .0015, "#2b2b30")], at=[Y, .135, 0], repeat=lin(1, 9, 1, 0, .0039, 0))]
    return "Mascara: open tube with threaded neck, and the cap standing beside it with its wand and ridged brush", [layer("Plastic", "plastic", tube, rough=.2), layer("Plastic_cap", "plastic", cap, rough=.2), layer("Hair_brush", "hair", brush)], tg(parts={"cap": part(["Plastic_cap", "Hair_brush"], "loose")})


@piece("blush")
def blush():
    # round compact 7 cm, mirror lid open
    R, h = .035, .016
    base = [lathe("case", [0, 0, 0], [[R-.004, 0], [R, .003], [R, h-.002], [R-.0015, h]], BK), cyl("well", [0, h, 0], R-.0055, .010, BK2, mode="sub"),
            bx("catch", -.009, .009, .004, .010, R-.002, R+.0015, BK2, round=.3), cyl("hinge", [0, h-.002, -R], .0035, .024, BK2, axis="x")]
    powder = [lathe("cake", [0, 0, 0], [[R-.0062, h-.0055], [R-.0062, h-.0024], [R-.012, h-.0012], [.006, h-.0006]], "#e8858a")]
    place = dict(at=[0, h, -R], rotate=[-108, 0, 0])
    lid = grp("lid", [lathe("disc", [0, 0, R], [[R-.001, 0], [R, .002], [R, .006], [R-.004, .0085]], BK), cyl("recess", [0, 0, R], R-.0055, .006, BK2, mode="sub")], **place)
    glass = grp("mirror", [cyl("glass", [0, .0022, R], R-.0053, .0022, SIL)], **place)
    return "Blush compact: round case with a pressed pink cake, hinged mirror lid standing open", [layer("Plastic", "plastic", base, rough=.25), layer("Clay_powder", "clay", powder), layer("Plastic_lid", "plastic", [lid], rough=.25), layer("Mirror_glass_lid", "mirror_glass", [glass])], tg(parts={"lid": part(["Plastic_lid", "Mirror_glass_lid"], "hinge", [0, h, -R], [1, 0, 0])})


@piece("nail_polish")
def nail_polish():
    # bottle 3.6 cm wide, 8.6 cm with cap
    P_, G = "#e8878f", "#e8f1f3"
    foot = [box("foot", [0, .0045, 0], [.036, .009, .030], G, round=.35)]
    paint = [box("body", [0, .0235, 0], [.035, .033, .029], P_, round=.38), ball("shoulder", [0, .038, 0], [.030, .012, .025], P_, blend=.004), cyl("neck", [0, .044, 0], .0085, .008, P_, blend=.003)]
    cap = [lathe("cap", [0, 0, 0], [[.0098, .046], [.0108, .048], [.0100, .084], [.0090, .086]], BK), torus("seat", [0, .0475, 0], .0100, .0012, BK2)]
    return "Nail polish: squat glass bottle with a thick clear foot, full of rose polish, tall black brush cap", [layer("Clear_glass", "clear_glass", foot), layer("Enamel", "enamel", paint, rough=.12), layer("Plastic_cap", "plastic", cap, rough=.2)], tg(parts={"cap": part(["Plastic_cap"], "loose")})


@piece("lip_balm")
def lip_balm():
    # tube 7 cm, cap standing beside it; 1.9 cm across
    W, W2, P_ = "#fffdf8", "#efece2", "#e68494"; X = .0098
    stick = [lathe("grip", [X, 0, 0], [[.0088, 0], [.0100, .0015], [.0100, .017], [.0092, .019]], W), cyl("ring", [X, .021, 0], .0090, .005, W2),
             cyl("sleeve", [X, .0405, 0], .0086, .035, W), cyl("bore", [X, .060, 0], .0070, .008, W2, mode="sub")]
    balm = [grp("stick", [cyl("wax", [X, .066, 0], .0069, .022, P_, round=.12), box("slant", [X-.004, .0815, 0], [.03, .012, .03], P_, rotate=[0, 0, 32], mode="sub", blend=.0015)])]
    cap = [shell("cap", [[.0092, 0], [.0100, .0015], [.0100, .044], [.0092, .046]], .0014, W, at=(-.0099, 0, 0))]
    return "Lip balm: white twist tube with the rose balm wound up and slant cut, its cap standing beside it", [layer("Plastic", "plastic", stick), layer("Wax", "wax", balm, rough=.3), layer("Plastic_cap", "plastic", cap)], tg(aka=["chapstick"], parts={"cap": part(["Plastic_cap"], "loose")})


@piece("lip_gloss")
def lip_gloss():
    # tube 11 cm, wand cap beside it
    G, P_, W = "#eef5f6", "#f7a3ae", "#fffdf8"; X, Y = -.0097, .0098
    foot = [lathe("foot", [X, 0, 0], [[.0080, 0], [.0098, .002], [.0098, .007]], G), torus("rim", [X, .073, 0], .0088, .0011, G)]
    gloss = [cyl("tube", [X, .040, 0], .0096, .067, P_, round=.08), cyl("neck", [X, .080, 0], .0070, .014, "#f8c1c6"),
             torus("t1", [X, .078, 0], .0070, .0010, "#f8c1c6"), torus("t2", [X, .083, 0], .0070, .0010, "#f8c1c6"), cyl("mouth", [X, .088, 0], .0042, .010, P_, mode="sub")]
    cap = [lathe("cap", [Y, 0, 0], [[.0090, 0], [.0100, .0015], [.0100, .042], [.0090, .044]], BK), torus("band", [Y, .043, 0], .0086, .0010, SIL)]
    wand = [rod("stem", [Y, .042, 0], [Y, .100, 0], .0024, W)]
    tip = [ball("tip", [Y, .107, 0], [.0075, .018, .0055], "#ee8496"), ball("point", [Y+.0012, .114, 0], [.0058, .008, .0045], "#ee8496", blend=.003)]
    return "Lip gloss: slim tube of rose gloss with a threaded neck, black cap standing beside it with wand and soft applicator", [layer("Clear_glass", "clear_glass", foot), layer("Wax_gloss", "wax", gloss, rough=.1), layer("Plastic_cap", "plastic", cap, rough=.2), layer("Plastic_wand", "plastic", wand), layer("Foam", "foam", tip)], tg(parts={"cap": part(["Plastic_cap", "Plastic_wand", "Foam"], "loose")})


@piece("powder_puff")
def powder_puff():
    # 8.5 cm across, 2 cm thick, lying with the ribbon up
    C, R_ = "#fbe0cc", "#f5bcae"
    pad = [lathe("pad", [0, 0, 0], [[.030, 0], [.040, .003], [.043, .009], [.040, .015], [.031, .0175], [.010, .0180]], C), torus("seam", [0, .0095, 0], .0432, .0016, "#f2cdb8", blend=.001)]
    band = [grp("strap", [lathe("skin", [0, 0, 0], [[.033, .001], [.043, .004], [.046, .0095], [.043, .0165], [.032, .0195], [.010, .0200]], R_),
                          bx("strip", -.06, .06, .0100, .03, -.009, .009, R_, mode="intersect", blend=.001)])]
    return "Powder puff: round velour pad with a welted edge and a satin finger ribbon across the top", [layer("Velvet", "velvet", pad, rough=.95), layer("Silk_ribbon", "silk", band, rough=.3)], tg()


@piece("makeup_brush")
def makeup_brush():
    # 18 cm, standing on the handle end
    W, CU, CR, BR = "#b57448", "#eab290", "#f6e2c4", "#95684f"
    handle = [lathe("handle", [0, 0, 0], [[.0050, 0], [.0085, .004], [.0092, .018], [.0075, .050], [.0064, .080], [.0068, .086]], W)]
    fer = [lathe("neck", [0, 0, 0], [[.0072, .083], [.0078, .090], [.0072, .108]], CU), grp("flare", [lathe("cup", [0, 0, 0], [[.0072, .104], [.0110, .124], [.0122, .134]], CU)]),
           torus("crimp1", [0, .087, 0], .0076, .0012, CU), torus("crimp2", [0, .093, 0], .0076, .0012, CU)]
    low = [lathe("root", [0, 0, 0], [[.0105, .132], [.0175, .143], [.0232, .155], [.0236, .158]], CR)]
    top = [lathe("crown", [0, 0, 0], [[.0238, .1575], [.0245, .164], [.0215, .174], [.0140, .1815], [.0040, .185]], BR)]
    return "Make-up brush: turned wooden handle, rose copper ferrule with crimps, full domed head of two-tone bristles", [layer("Lumber", "lumber", handle, finish="varnished", rough=.3), layer("Copper", "copper", fer), layer("Hair", "hair", low, rough=.85), layer("Hair_tips", "hair", top, rough=.85)], tg()


@piece("face_paint")
def face_paint():
    # round palette 13 cm across with a brush lying over it
    R = .065
    tray = [lathe("case", [0, 0, 0], [[R-.006, 0], [R, .004], [R, .016], [R-.002, .018]], BK), cyl("well", [0, .018, 0], R-.005, .012, BK2, mode="sub"), torus("foot", [0, .007, 0], R, .0016, BK2),
            torus("hub", [0, .0145, 0], .0200, .0022, BK)]
    ls = [layer("Plastic", "plastic", tray, rough=.25)]
    cols = ["#e8564e", "#f08a35", "#55ad57", "#8a63b8", "#4585d6", "#f2cf45", "#f0efea", "#e668a4"]
    for i, c in enumerate(cols):
        a = math.radians(67.5-45*i); h = math.radians(21.2)
        u = lambda t, r: (r*math.cos(t), r*math.sin(t))
        pts = [u(a-h, .012), u(a-h, .09), u(a+h, .09), u(a+h, .012)]
        # corners (x, z) drawn as (x, y) and laid flat: +y becomes -z
        sec = grp("s", [poly("wedge", pts, -.0045, .0045, c)], at=[0, .0118, 0], rotate=[-90, 0, 0])
        ring_ = [cyl("outer", [0, .0118, 0], R-.0065, .02, c, mode="intersect"), cyl("inner", [0, .012, 0], .0222, .04, c, mode="sub")]
        ls.append(layer(f"Wax_{i+1}", "wax", [grp("sector", [sec, *ring_])], rough=.35))
    ls.append(layer("Wax_white", "wax", [cyl("middle", [0, .0122, 0], .0182, .0085, "#e3e6e4")], rough=.35))
    a, b = (-.010, .0205, .034), (.078, .0250, -.055)
    lp = lambda t: [a[i]+(b[i]-a[i])*t for i in range(3)]
    ls.append(layer("Lumber_brush", "lumber", [rod("handle", lp(.36), lp(1), .0037, BK, round_=.6)], finish="painted", rough=.2))
    ls.append(layer("Steel", "steel", [rod("ferrule", lp(.15), lp(.38), .0042, SIL)]))
    ls.append(layer("Hair", "hair", [rod("tuft", lp(.04), lp(.17), .0034, "#8f5c38", round_=.8), ball("point", lp(.04), .0055, "#8f5c38", blend=.003)]))
    return "Face paint: round palette of eight dry colour cakes round a white one, a flat brush lying across", ls, tg(parts={"brush": part(["Lumber_brush", "Steel", "Hair"], "loose")})


@piece("halloween_mask")
def halloween_mask():
    # skull face mask 18 x 24 cm, open at the back (z = 0).  chin y 0, teeth .045, nose foot .072, eyes .125, brow .150, crown .240
    B, D, TE = "#ece4cd", "#6d6355", "#f4eeda"
    X = dict(mirror="x")
    mass = [ball("dome", [0, .160, 0], [.176, .160, .170], B),
            ball("brow", [.036, .150, .064], [.080, .030, .040], B, blend=.010, rotate=[0, 12, 18], **X),
            ball("cheek", [.056, .090, .050], [.048, .036, .050], B, blend=.012, **X),
            ball("muzzle", [0, .064, .046], [.092, .072, .066], B, blend=.016),
            box("jaw", [0, .026, .042], [.092, .048, .062], B, round=.65, blend=.012),
            rod("ramus", [.062, .090, .018], [.042, .028, .044], .012, B, round_=1, blend=.012, **X),
            ball("chin", [0, .015, .064], [.056, .030, .040], B, blend=.010)]
    cuts = [ball("eye", [.036, .122, .072], [.056, .046, .100], B, mode="sub", blend=.005, rotate=[0, 0, 18], **X),
            ball("temple", [.104, .128, .048], [.040, .075, .070], B, mode="sub", blend=.015, **X),
            ball("under_cheek", [.068, .048, .060], [.040, .046, .080], B, mode="sub", blend=.010, **X),
            ball("nostril", [.0095, .084, .080], [.020, .040, .070], B, mode="sub", blend=.003, rotate=[0, 0, -26], **X),
            S("cylinder", "mouth", [0, .043, .098], [.086, .060, .034], D, axis="z", mode="sub", blend=.003)]
    inner = [ball("in_dome", [0, .158, -.004], [.162, .146, .154], D, mode="sub"), ball("in_face", [0, .075, 0], [.090, .100, .076], D, mode="sub", blend=.01),
             bx("open_back", -.2, .2, -.05, .3, -.2, .012, D, mode="sub")]
    teeth = []
    for i in range(10):
        x = -.0378+.0084*i; z = .074-9*x*x
        for n, y, h in (("u", .0505, .016), ("l", .0335, .015)):
            teeth.append(box(f"{n}{i}", [x, y, z], [.0080, h, .014], TE, round=.45, rotate=[0, round(math.degrees(math.atan(18*x)), 2), 0], blend=.0006))
    face = grp("skull", [*mass, *cuts, *inner, grp("teeth", teeth)], at=[0, .0, -.012])
    return "Halloween mask: a skull face, deep eye and nose openings, cheekbones, two rows of teeth, hollow behind", [layer("Plastic", "plastic", [face], rough=.55, hollow=True)], {"mount": "wall", "setting": ["home", "shop"], "aka": ["mask"], "depicts": "skull", "sockets": {"worn": {"fits": "head", "at": [0, .12, 0], "size": .16}}}


@piece("superhero_mask")
def superhero_mask():
    # domino mask 18 x 7.5 cm, curved round the face
    C, C2 = "#484853", "#666673"
    R = .095; z0 = -.045
    shell_ = [cyl("o", [0, .040, z0], R+.0022, .12, C), cyl("i", [0, .040, z0], R-.0022, .2, C, mode="sub"), bx("front", -.15, .15, -.05, .15, 0, .12, C, mode="intersect")]
    def oval(n, x, y, a, b, rot, c, **k): return S("cylinder", n, [x, y, .05], [2*a, .14, 2*b], c, rotate=[90, 0, 0] if not rot else [90, 0, rot], **k)
    cut = grp("outline", [oval("wing", .048, .044, .044, .028, 16, C, mirror="x"), oval("low", .040, .030, .036, .025, 0, C, mirror="x", blend=.006),
                          oval("bridge", 0, .047, .030, .019, 0, C, blend=.012), oval("nose", 0, .022, .011, .018, 0, C, mode="sub", blend=.008),
                          oval("dip", 0, .082, .017, .015, 0, C, mode="sub", blend=.010)], mode="intersect", blend=.0015)
    eyes = grp("eyes", [oval("eye", .038, .041, .024, .0125, 9, C, mirror="x")], mode="sub", blend=.0015)
    mask = grp("mask", [*shell_, cut, eyes])
    rims = grp("rims", [cyl("o", [0, .040, z0], R+.0040, .12, C2), cyl("i", [0, .040, z0], R+.0005, .2, C2, mode="sub"), bx("front", -.15, .15, -.05, .15, 0, .12, C2, mode="intersect"),
                        grp("rim", [oval("o", .038, .041, .0288, .0172, 9, C2, mirror="x"), oval("i", .038, .041, .0244, .0130, 9, C2, mirror="x", mode="sub")], mode="intersect")])
    ties = [ball("stud", [.0815, .048, z0+.0535], [.008, .008, .006], SIL, mirror="x")]
    return "Superhero mask: black domino eye mask curved round the face, raised rims round both eye holes", [layer("Leather", "leather", [mask, rims], rough=.35), layer("Steel", "steel", ties)], {"mount": "surface", "setting": ["home", "shop"], "sockets": {"worn": {"fits": "head", "at": [0, .042, -.03], "size": .15}}}


def cape_path(wt, wb, H, zb, wrap, flow=-.06):
    def path(s, t):
        u = 2*s-1; w = wt+(wb-wt)*t**.9
        wave = .5*math.cos(u*math.pi*4.5)
        return (u*w/2, H*(1-t)-.035*(1-t)*(1-u*u)*(t < .01), zb-flow*t+wrap*(1-t*.55)*u*u+(.008+.045*t)*wave)
    return path


@piece("superhero_cape")
def superhero_cape():
    # adult cape 1.35 m, narrow at the shoulders, wide hem
    C, CD = "#e5473c", "#c5322b"
    # outer side to +z: the side edges wrap back round the shoulders, the hem swings out to the front of the view
    sheet = cloak("sheet", C, cape_path(.36, .94, 1.33, 0, -.22, .16), folds=21, r=(.017, .030), blend=.030, hem_y=.012)
    drape = [spl(f"drape{i}", [(-x, y, z, .010), (-x*.55, y-d*.8, z+.075, r), (0, y-d, z+.085, r*1.15), (x*.55, y-d*.8, z+.075, r), (x, y, z, .010)], C, .022) for i, (x, y, z, d, r) in enumerate(((.15, 1.31, -.115, .10, .022), (.17, 1.27, -.135, .20, .024)))]
    top = [(-.18, 1.325, -.215), (-.13, 1.345, -.10), (-.06, 1.335, -.01), (0, 1.315, .015), (.06, 1.335, -.01), (.13, 1.345, -.10), (.18, 1.325, -.215)]
    collar = [spl("collar", [(*p, .022) for p in top], CD)]
    clasps = [ball("clasp", [.18, 1.322, -.222], [.055, .055, .040], "#f0c24e", mirror="x")]
    return "Superhero cape: long red cape hanging in deep folds, soft cowl drapes under a rolled neck band, two gold clasps", [layer("Cloth", "cloth", [sheet, *drape, *collar], hollow=True, rough=.55), layer("Brass", "brass", clasps)], {"mount": "wall", "setting": ["home", "shop"]}


def tube_(n, pts, c, b=.03, **k): return spl(n, [list(p) for p in pts], c, b, **k)


@piece("superhero_costume")
def superhero_costume():
    # adult suit 1.55 m from sole to open neck: shoulders .50 wide at y 1.38, waist .30 at 1.00, hips .34 at .90, knees .48
    S_, SD, O, OD, G = "#30a8ad", "#1f7d83", "#f58a35", "#cf6a22", "#ffd95c"
    m = dict(mirror="x")
    torso = [ball("chest", [0, 1.31, -.005], [.38, .30, .22], S_), ball("pec", [.078, 1.345, .058], [.17, .12, .10], S_, blend=.025, **m),
             ball("lat", [.115, 1.26, -.02], [.14, .24, .15], S_, blend=.04, **m),
             tube_("waist", [(0, 1.30, -.005, .125), (0, 1.14, 0, .112), (0, 1.02, 0, .122), (0, .92, -.005, .150)], S_, .05),
             tube_("trap", [(0, 1.47, -.02, .065), (.10, 1.44, -.02, .062), (.20, 1.40, -.015, .068)], S_, .04, **m),
             ball("delt", [.225, 1.375, -.01], [.14, .15, .14], S_, blend=.03, **m),
             ball("hip", [.070, .93, -.01], [.20, .19, .20], S_, blend=.04, **m), ball("glute", [.065, .90, -.06], [.14, .15, .12], S_, blend=.03, **m),
             ball("abs", [.033, 1.14, .090], [.062, .17, .045], S_, blend=.022, **m)]
    arms = [tube_("arm", [(.235, 1.37, -.01, .064), (.285, 1.21, -.015, .056), (.305, 1.08, -.01, .038), (.338, .97, .005, .046), (.362, .80, .03, .029)], S_, .022, **m)]
    legs = [tube_("leg", [(.082, .90, 0, .094), (.100, .70, .008, .074), (.112, .49, .004, .046), (.122, .36, -.012, .062), (.134, .12, -.004, .034)], S_, .030, **m)]
    holes = [ball("neck_hole", [0, 1.545, -.015], [.125, .15, .125], SD, mode="sub", blend=.008),
             rod("wrist_hole", [.356, .84, .025], [.372, .72, .045], .022, SD, mode="sub", **m)]
    grooves = [spl("underpec", [(0, 1.292, .122, .010), (.07, 1.272, .122, .010), (.155, 1.310, .085, .010)], SD, .014, mode="sub", **m),
               spl("midline", [(0, 1.37, .112, .010), (0, 1.22, .122, .010), (0, 1.06, .128, .010)], SD, .012, mode="sub")]
    suit = grp("suit", [*torso, *grooves, *arms, *legs, *holes])
    body = [*torso, *legs]
    def skin(n, g, c, region, edge=.006): return grp(n, [grp("where", region), {**grp("skin", bigger(body, g, c)), "mode": "intersect", "blend": edge}])
    trunks = skin("trunks", .007, O, [bx("band", -.3, .3, .80, .975, -.3, .3, O), rod("cut", [.30, .93, -.3], [.30, .93, .3], .001, O)])
    trunks["children"][0]["children"] = [bx("band", -.3, .3, .775, .985, -.3, .3, O), box("legline", [.215, .775, 0], [.34, .22, .7], O, rotate=[0, 0, 48], mode="sub", mirror="x")]
    belt = skin("belt", .014, G, [bx("b", -.3, .3, .975, 1.025, -.3, .3, G)])
    buckle = [ball("buckle", [0, 1.000, .134], [.090, .068, .030], G), ball("boss", [0, 1.000, .148], [.044, .038, .020], OD, blend=.004)]
    boots = [tube_("boot", [(.119, .40, -.008, .068), (.126, .25, -.006, .052), (.134, .09, -.002, .044)], O, .012, **m),
             box("foot", [.137, .040, .045], [.096, .080, .220], O, round=.75, blend=.025, **m), ball("instep", [.135, .075, .020], [.085, .085, .13], O, blend=.03, **m),
             grp("boot_top", [box("v", [.10, .45, .06], [.13, .13, .2], O, rotate=[0, 0, 45])], mode="sub", blend=.006, mirror="x"),
             box("floor", [0, -.5, 0], [2, 1, 2], O, mode="sub")]
    cuffs = [torus("cuff", [.3615, .805, .029], .026, .0075, SD, mirror="x")]
    collar = [torus("collar", [0, 1.492, -.017], .062, .009, SD)]
    cape = cloak("cape", O, cape_path(.34, .76, 1.45, -.175, .045), folds=19, r=(.012, .026), blend=.025, hem_y=.22)
    yoke = [tube_("yoke", [(.075, 1.475, -.02, .016), (.15, 1.448, -.06, .018), (.165, 1.42, -.15, .016)], O, .01, **m)]
    return "Superhero costume: teal muscle suit on an invisible body, orange trunks, boots and cape, broad gold belt with a round buckle", [
        layer("Cloth", "cloth", [suit, *collar, *cuffs], hollow=True, rough=.6), layer("Cloth_trunks", "cloth", [trunks], hollow=True), layer("Cloth_cape", "cloth", [cape, *yoke], hollow=True, rough=.55),
        layer("Leather_belt", "leather", [belt, *buckle], hollow=True), layer("Leather_boots", "leather", boots, hollow=True, rough=.4)], {"mount": "ground", "setting": ["home", "shop"]}


@piece("animal_costume")
def animal_costume():
    # child's lion onesie 1.25 m to the hood's ears
    T, TD, CR, MN, MD, N = "#ecb061", "#cc9144", "#ffe9bd", "#bb7033", "#9d5828", "#634231"
    m = dict(mirror="x")
    torso = [tube_("trunk", [(0, .76, 0, .130), (0, .62, .005, .150), (0, .48, 0, .155), (0, .40, 0, .135)], T, 0), ball("shoulders", [0, .745, -.005], [.34, .17, .22], T, blend=.05)]
    arms = [tube_("arm", [(.13, .74, 0, .074), (.215, .62, 0, .060), (.245, .50, .012, .055), (.262, .405, .028, .052)], T, .025, **m)]
    legs = [tube_("leg", [(.075, .43, 0, .100), (.098, .30, .004, .075), (.105, .17, .006, .068), (.108, .085, .008, .062)], T, .035, **m)]
    creases = [torus("ankle", [.108, .098, .008], .066, .006, TD, mode="sub", blend=.012, **m), torus("wrist", [.260, .420, .025], .056, .006, TD, mode="sub", blend=.012, **m),
               rod("zip", [0, .40, .158], [0, .50, .165], .004, TD, mode="sub")]
    suit = grp("suit", [*torso, *arms, *legs, *creases])
    belly = grp("belly", [grp("where", [S("cylinder", "oval", [0, .575, .15], [.195, .3, .305], CR, axis="z")]), {**grp("skin", bigger(torso, .006, CR)), "mode": "intersect", "blend": .006}])
    paws = [ball("hand", [.268, .365, .036], [.098, .105, .090], CR, **m), ball("thumb", [.228, .375, .058], [.038, .056, .040], CR, blend=.014, **m),
            box("foot", [.112, .048, .045], [.135, .096, .200], CR, round=.8, **m),
            grp("toes", [rod("g", [-.022, .02, .150], [-.022, .10, .125], .006, TD)], mode="sub", blend=.006, at=[.112, 0, 0], repeat=lin(2, 1, 1, .044, 0, 0)),
            grp("toes2", [rod("g", [-.022, .02, .150], [-.022, .10, .125], .006, TD)], mode="sub", blend=.006, at=[-.112, 0, 0], repeat=lin(2, 1, 1, .044, 0, 0))]
    # hood: a hollow ball with an open face, mane round the opening, ears, the lion's muzzle over the brow
    cy = .955
    face = lambda c: S("cylinder", "face", [0, cy-.025, .18], [.205, .36, .235], c, axis="z", mode="sub", blend=.012)
    hood = grp("hood", [ball("shell", [0, cy, 0], [.34, .35, .31], T), ball("neck", [0, .83, -.01], [.24, .15, .20], T, blend=.04),
                        ball("hollow", [0, cy-.01, .012], [.27, .29, .245], N, mode="sub"), face(N)])
    mane = []
    for i in range(19):
        a = math.radians(90+360*i/19)
        x, y = .148*math.cos(a), cy-.022+.160*math.sin(a)
        mane.append(spl(f"lock{i}", [[x*.82, cy-.022+(y-cy+.022)*.82, .105, .040], [x*1.06, cy-.022+(y-cy+.022)*1.06, .095, .036], [x*1.34, cy-.022+(y-cy+.022)*1.30-.012, .065, .016]], MN, .016))
    mane_g = grp("mane", [*mane, face(MD)])
    ears = [ball("ear", [.125, 1.135, .055], [.105, .105, .052], T, **m), ball("ear_in", [.125, 1.135, .080], [.060, .060, .030], N, mode="sub", blend=.006, **m)]
    muzzle = [ball("pad", [.027, 1.094, .150], [.068, .056, .062], CR, **m), ball("bridge", [0, 1.125, .128], [.082, .070, .070], T, blend=.012)]
    nose = [ball("nose", [0, 1.113, .178], [.042, .028, .026], N), ball("eye", [.050, 1.150, .137], [.022, .024, .018], N, **m)]
    tail = [tube_("tail", [(0, .46, -.135, .030), (.10, .33, -.21, .024), (.23, .24, -.17, .022), (.30, .22, -.08, .022)], T, 0)]
    tuft = [tube_("tuft", [(.285, .222, -.095, .025), (.315, .225, -.045, .048), (.335, .25, .005, .010)], MN, .015)]
    return "Animal costume: child's lion onesie on an invisible body, hood with mane, ears and muzzle round the open face, cream belly, paws and a tufted tail", [
        layer("Fur", "fur", [suit, hood, *ears[:1], ears[1], muzzle[1], *tail], hollow=True), layer("Fur_cream", "fur", [belly, *paws, muzzle[0]], hollow=True), layer("Fur_mane", "fur", [mane_g, *tuft], hollow=True),
        layer("Felt_nose", "felt", nose)], {"mount": "ground", "setting": ["home", "shop"], "aka": ["furry costume"]}


run(__file__)
