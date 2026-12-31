"""Grow sheet 36, rows 3 and 4: toys."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from human_kit import head

X = dict(mirror="x")


def limb(n, pts, c, blend=0, **k):
    """Tapered limb of small size: points [x, y, z, radius]."""
    return fine(n, [spl("s", pts, c)], 10) | {"blend": blend, **k}


def scaled(n, shapes, k, at, **kw):
    return grp(n, shapes, at=P(*at), size=k, **kw)


def toyhead(k, chin, skin, lip, extra=()):
    """human_kit head at scale k, chin at `chin`: skin group and painted eyes."""
    sk = scaled("head", head(skin, neck=False, lip=lip) + list(extra), k, chin)
    eyes = [ball("iris", [.0322, .1132, .0909], [.0125, .0125, .0050], "#4a6f9a", **X), ball("pupil", [.0321, .1132, .0926], [.0062, .0062, .0034], "#22201f", **X)]
    brows = [ball("brow", [.0300, .1315, .0955], [.030, .0055, .009], "#6a4a30", rotate=[0, 16, -6], **X)]
    return sk, scaled("eyes", eyes, k, chin), scaled("brows", brows, k, chin)


def dollhead(k, chin, skin, lip):
    """The toy version of the head: round, full cheeks, button nose, big painted eyes, a small smile. Same frame as human_kit (chin 0, crown .22)."""
    f = [ball("cranium", [0, .132, -.006], [.176, .174, .188], skin), ball("face", [0, .092, .016], [.152, .150, .140], skin, blend=.03),
         ball("cheek", [.040, .066, .052], [.066, .058, .062], skin, blend=.022, **X), ball("chin", [0, .030, .050], [.072, .052, .056], skin, blend=.024),
         ball("nose", [0, .080, .090], [.028, .022, .024], skin, blend=.010), ball("ear", [.087, .098, -.004], [.022, .044, .032], skin, blend=.005, **X),
         ball("ear_dish", [.099, .098, -.001], [.012, .024, .018], skin, mode="sub", blend=.004, **X),
         ball("mouth", [0, .050, .090], [.040, .017, .018], lip, blend=.004),
         grp("line", [torus("m", [0, .078, .090], .029, .0022, lip) | {"rotate": [90, 0, 0]}, bx("keep", -.05, .05, .02, .060, .06, .12, lip, mode="intersect")], mode="seam", blend=.004)]
    eyes = [ball("white", [.033, .108, .074], [.033, .032, .032], "#f4efe8", **X), ball("iris", [.033, .108, .0885], [.019, .021, .008], "#4a6f9a", **X),
            ball("pupil", [.033, .108, .092], [.010, .011, .004], "#22201f", **X), ball("glint", [.030, .112, .0938], [.0046, .0046, .003], "#ffffff", **X)]
    return scaled("head", f, k, chin), scaled("eyes", eyes, k, chin)


def haircap(c, fringe=.172, nape=.085, extra=()):
    """Moulded hair over the head, in head units."""
    return [ball("dome", [0, .157, -.012], [.166, .162, .212], c),
            ball("face_cut", [0, .095, .105], [.150, (fringe-.095)*2, .130], c, mode="sub", blend=.006),
            box("below", [0, nape-.10, 0], [.3, .2, .3], c, mode="sub"),
            box("sideburn", [0, .06, .080], [.3, .125, .140], c, mode="sub", blend=.008), *extra]


def star(n, at, r, t, c, **k):
    """Five pointed star, flat in xy."""
    return grp(n, [box(f"ray{i}", P(sn(72*i)*r*.45, cs(72*i)*r*.45, 0), P(r*.52, r*1.1, t), c, cone=.92, rotate=[0, 0, -72*i]) for i in range(5)] + [cyl("mid", [0, 0, 0], r*.42, t, c, axis="z")], at=P(*at), **k)


@piece("toy_kitchen")
def toy_kitchen():
    # play kitchen 62 cm wide, 90 cm high, 30 deep
    W, Wd, M, R, D, St, Wh = "#dcc198", "#c4a477", "#9fd6d2", "#d4544a", "#4d5055", "#b9bec3", "#efece4"
    case = [bx("side_low", .292, .31, 0, .50, -.15, .15, W, round=.15, mirror="x"),
            bx("floor", -.295, .295, .07, .09, -.14, .13, W), bx("back_low", -.295, .295, .08, .50, -.15, -.135, Wd),
            bx("divider", -.008, .008, .08, .42, -.14, .128, W), bx("panel", -.295, .295, .42, .50, -.14, .128, Wh),
            bx("counter", -.31, .31, .50, .524, -.155, .158, W, round=.1),
            bx("side_high", .292, .31, .52, .90, -.15, 0, W, round=.15, mirror="x"),
            bx("top", -.31, .31, .88, .902, -.152, .004, W, round=.15), bx("shelf", -.295, .07, .735, .751, -.15, -.02, W),
            bx("post", .056, .072, .70, .89, -.15, -.02, W), bx("micro_floor", .065, .295, .70, .715, -.15, .0, W)]
    case.append(grp("basin", [bx("cut", .085, .255, .47, .56, -.085, .085, W, mode="sub", round=.25)], mode="sub"))
    back = [bx("splash", -.295, .295, .524, .735, -.15, -.134, Wh), bx("back_top", -.295, .295, .735, .885, -.15, -.138, Wd)]
    micro = [bx("box", .072, .292, .715, .88, -.14, -.01, M, round=.1), bx("window", .115, .225, .752, .845, -.02, .02, M, mode="sub", round=.2)]
    dark = [bx("glass", .112, .228, .749, .848, -.026, -.018, D)]
    dark += [cyl(f"burner{i}", [x, .527, z], .052, .008, D, round=.3) for i, (x, z) in enumerate(((-.205, .05), (-.085, -.045)))]
    dark += [torus(f"grate{i}", [x, .533, z], .03, .006, D) for i, (x, z) in enumerate(((-.205, .05), (-.085, -.045)))]
    steel = [shell("sink", [[.04, 0], [.095, .012], [.1, .052]], .008, St, at=(.17, .475, 0)),
             bent("tap", [(.17, .52, -.11), (.17, .62, -.11), (.17, .62, -.04), (.17, .59, -.04)], .011, St, f=.03),
             cyl("tap_knob", [.125, .535, -.11], .016, .026, St, round=.3, mirror=None),
             rod("rail", [-.27, .68, -.125], [.04, .68, -.125], .007, St), rod("rail_foot", [-.265, .68, -.14], [-.265, .68, -.122], .007, St), rod("rail_foot2", [.035, .68, -.14], [.035, .68, -.122], .007, St),
             grp("hooks", [bent("hook", [(-.215, .684, -.122), (-.215, .646, -.114), (-.215, .655, -.102)], .0062, St, f=.012)], at=[.105, 0, 0], repeat=lin(4, 1, 1, .07, 0, 0))]
    steel += [grp("rack", [rod("wire", [-.15, .24, -.11], [-.15, .24, .10], .006, St)], repeat=lin(6, 1, 1, .048, 0, 0)), rod("rack_f", [-.295, .24, .05], [-.005, .24, .05], .006, St)]
    knobs = [cyl(f"knob{i}", [-.25+.062*i, .462, .136], .022, .022, R, axis="z", round=.35) for i in range(4)]
    knobs += [bx("marks", -.160, -.154, .462, .482, .144, .152, Wh, repeat=lin(4, 1, 1, .062, 0, 0))]
    mhandle = [bx("handle", .087, .102, .74, .855, -.008, .012, R, round=.6), bx("foot", .089, .100, .75, .765, -.02, 0, R, mirror=None), bx("foot2", .089, .100, .83, .845, -.02, 0, R)]
    oven = [bx("door", -.29, -.012, .095, .415, .128, .148, M, round=.15), bx("win", -.245, -.055, .15, .32, .11, .17, M, mode="sub", round=.15),
            bent("handle", [(-.25, .375, .145), (-.25, .375, .17), (-.052, .375, .17), (-.052, .375, .145)], .011, R, f=.02)]
    glass = [bx("pane", -.252, -.048, .143, .327, .134, .14, "#cfe4ea")]
    door = [bx("door", .012, .29, .095, .415, .128, .148, M, round=.15), bent("handle", [(.048, .34, .145), (.048, .34, .17), (.048, .21, .17), (.048, .21, .145)], .011, R, f=.02)]
    return "Play kitchen 90 cm high: oven with window, cupboard, knobs, hob, sink with tap, microwave, empty shelf and hooks", [
        layer("Wood", "plywood", case+back, finish="painted"), layer("Wood_micro", "plywood", micro, finish="painted"), layer("Plastic_dark", "plastic", dark), layer("Steel", "steel", steel),
        layer("Plastic_red", "plastic", knobs+mhandle), layer("Wood_oven_door", "plywood", oven, finish="painted"), layer("Plastic_window", "clear_glass", glass), layer("Wood_door", "plywood", door, finish="painted")], {
        "setting": ["home"], "parts": {"oven_door": part(["Wood_oven_door", "Plastic_window"], "hinge", [-.15, .097, .14], [1, 0, 0]), "door": part(["Wood_door"], "hinge", [.29, .25, .14], [0, 1, 0])}}


@piece("toy_tea_set")
def toy_tea_set():
    # tray 32 cm across, pot 13 cm high
    T, Pk, Bl, Ye, St, Sp = "#e8d3a8", "#e8849a", "#62c2c4", "#f0c545", "#b9c0c6", "#d97f9a"
    tray = [lathe("tray", [0, 0, 0], [[.152, 0], [.162, .006], [.160, .019]], T), cyl("well", [0, .0245, 0], .148, .020, T, mode="sub", round=.1)]
    pz = -.055
    pot = [shell("belly", [[.034, 0], [.038, .006], [.056, .028], [.060, .048], [.050, .074], [.031, .088], [.033, .092]], .006, Pk, at=(0, .014, pz)),
           fine("spout", [spl("s", [[-.048, .048, pz, .014], [-.076, .060, pz, .010], [-.090, .092, pz, .0075]], Pk)], 10) | {"blend": .006},
           torus("ear", [.062, .058, pz], .025, .0075, Pk, axis="z")]
    pot.append(grp("in", [cyl("mouth", [0, .085, pz], .0265, .06, Pk, mode="sub", round=0)], mode="sub"))
    lid = [lathe("lid", [0, .103, pz], [[.035, 0], [.033, .006], [.022, .016], [.006, .02]], Bl)]
    knob = [ball("knob", [0, .128, pz], .019, Ye)]
    deco = [star("star", [-.006, .061, pz+.059], .020, .006, Ye), ball("dot", [.028, .048, pz+.051], .011, Ye), ball("dot2", [-.032, .047, pz+.049], .010, Bl)]
    def cup(n, x, z, c, s):
        return [shell(n, [[.020, 0], [.025, .005], [.036, .022], [.040, .050]], .0045, c, at=(x, .023, z), floor=.006),
                grp(n+"_ear", [torus("r", [x+s*.043, .05, z], .0145, .0052, c, axis="z"), bx("keep", min(x+s*.036, x+s*.07), max(x+s*.036, x+s*.07), .02, .08, z-.02, z+.02, c, mode="intersect")])]
    def saucer(n, x, z, c): return grp(n, [lathe("plate", [x, .0135, z], [[.038, 0], [.052, .008], [.054, .013]], c), cyl("dish", [x, .0305, z], .048, .014, c, mode="sub", round=.1)])
    yellow = cup("cup_y", -.085, .035, Ye, -1) + [saucer("saucer_p", .085, .035, Pk)]
    blue = cup("cup_b", .085, .035, Bl, 1) + [saucer("saucer_b", -.085, .035, Bl)]
    def spoon(n, x, a, c):
        g = grp(n, [ball("bowl", [0, .019, .024], [.024, .012, .036], St), ball("hollow", [0, .026, .024], [.017, .010, .027], St, mode="sub"), rod("neck", [0, .0175, .012], [0, .0175, -.01], .0036, St)], at=[x, 0, .085], rotate=[0, a, 0])
        h = grp(n+"_h", [rod("grip", [0, .0185, -.005], [0, .0185, -.052], .0052, c, round_=1)], at=[x, 0, .085], rotate=[0, a, 0])
        return g, h
    (s1, h1), (s2, h2) = spoon("spoon1", -.022, 38, Bl), spoon("spoon2", .026, 38, Sp)
    return "Toy tea set on a tray: round pot with lid and star, two empty cups on saucers, two spoons", [
        layer("Plastic_tray", "plastic", tray), layer("Plastic_pink", "plastic", pot), layer("Plastic_lid", "plastic", lid+knob), layer("Plastic_deco", "plastic", deco),
        layer("Plastic_yellow", "plastic", yellow), layer("Plastic_blue", "plastic", blue), layer("Plastic_spoon", "plastic", [s1, s2]), layer("Plastic_grip", "plastic", [h1, h2])], {
        "mount": "surface", "setting": ["home"], "parts": {"lid": part(["Plastic_lid"], "loose")}}


@piece("toy_hammer")
def toy_hammer():
    # 27 cm toy hammer standing on its grip
    B, Y, R = "#2f6fc4", "#f2c230", "#d9382f"
    grip = [lathe("grip", [0, 0, 0], [[.019, 0], [.026, .006], [.027, .018], [.021, .028], [.022, .075], [.0225, .10], [.027, .112], [.026, .122], [.018, .128]], B),
            grp("bands", [torus("band", [0, .066, 0], .0228, .0030, B)], mode="seam", blend=.003, repeat=lin(1, 5, 1, 0, .013, 0))]
    shaft = [lathe("shaft", [0, 0, 0], [[.0165, .118], [.0148, .165], [.0165, .222]], Y), torus("collar", [0, .128, 0], .016, .0045, Y)]
    h = [bx("body", -.030, .040, .208, .258, -.024, .024, R, round=.45),
         cyl("neck", [.045, .233, 0], .0175, .03, R, axis="x", round=.2), cyl("face", [.068, .233, 0], .029, .030, R, axis="x", round=.45),
         lathe("socket", [0, 0, 0], [[.021, .196], [.023, .214]], R),
         grp("claw", [fine("c", [spl("s", [[-.018, .237, 0, .021], [-.056, .236, 0, .017], [-.083, .220, 0, .011], [-.097, .196, 0, .0065]], R)], 10),
                      poly("slot", [(-.115, .18), (-.090, .168), (-.064, .222), (-.088, .236), (-.115, .215)], -.0048, .0048, R, mode="sub")], blend=.006)]
    return "Toy hammer: ribbed blue grip, yellow shaft, red plastic head with claw", [
        layer("Plastic_blue", "plastic", grip, hollow=True), layer("Plastic_yellow", "plastic", shaft, hollow=True), layer("Plastic_red", "plastic", h, hollow=True)], {"mount": "surface"}


@piece("action_figure")
def action_figure():
    # 18 cm poseable hero of nobody: teal suit, orange gloves and boots, grey cape, star badge
    S_, Sd, O, Sk, H, C = "#2f8a86", "#245f62", "#e08a35", "#d9a27e", "#4a3425", "#585c68"
    k = .128; chin = [0, .148, .001]
    skin, eyes, brows = toyhead(k, chin, Sk, "#bd7a66")
    hair = scaled("hair", haircap(H, fringe=.182, extra=[ball("quiff", [.012, .207, .055], [.11, .045, .085], H, blend=.02, rotate=[-12, 0, -8]), ball("part", [.04, .24, .01], [.008, .03, .16], H, mode="sub", blend=.006)]), k, chin)
    skin_l = [skin, rod("neck", [0, .137, -.003], [0, .158, -.002], .0078, Sk)]
    suit = [ball("chest", [0, .125, -.001], [.050, .036, .029], S_), ball("pec", [.0105, .129, .008], [.022, .018, .014], S_, blend=.003, **X),
            ball("abdomen", [0, .108, 0], [.028, .032, .021], S_, blend=.010), ball("shoulders", [0, .137, -.003], [.052, .016, .022], S_, blend=.008),
            ball("pelvis", [0, .092, 0], [.035, .024, .024], S_, blend=.005)]
    joints = [ball("sh", [.029, .134, -.002], .0155, Sd, **X), ball("el", [.0385, .1095, -.002], .0105, Sd, **X), ball("hip", [.012, .086, 0], .0165, Sd, **X), ball("knee", [.0165, .049, .001], .0128, Sd, **X)]
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        suit += [limb("delt"+t, [[s*.031, .1335, -.002, .0093], [s*.0375, .113, -.002, .0062]], S_),
                 limb("thigh"+t, [[s*.0125, .082, 0, .0100], [s*.0145, .068, .001, .0096], [s*.0162, .053, .001, .0068]], S_),
                 limb("shin"+t, [[s*.0167, .045, .001, .0072], [s*.0175, .036, -.001, .0080], [s*.0185, .020, 0, .0055]], S_)]
    trim = [lathe("belt", [0, .098, 0], [[.0158, 0], [.0166, .002], [.0166, .006], [.0158, .008]], O), ball("buckle", [0, .102, .0155], [.010, .008, .005], O),
            star("badge", [0, .1255, .0152], .0095, .004, O)]
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        trim += [limb("glove"+t, [[s*.0392, .105, -.001, .0062], [s*.0415, .095, 0, .0072], [s*.0435, .0825, .001, .0048]], O),
                 ball("fist"+t, [s*.0445, .0755, .002], [.0110, .0140, .0125], O, blend=.001), ball("thumb"+t, [s*.0395, .077, .0065], [.0050, .0095, .0050], O, blend=.002),
                 limb("boot"+t, [[s*.0180, .029, -.0005, .0078], [s*.019, .010, -.001, .0060]], O),
                 bx("foot"+t, s*.019-.0085, s*.019+.0085, 0, .0115, -.009, .019, O, round=.55)]
    cape = [grp("cape", [poly("sheet", [(-.043, -.122), (.043, -.122), (.026, 0), (-.026, 0)], -.0016, .0016, C),
                         grp("folds", [ball("f", [-.022, -.10, -.004], [.011, .14, .006], C, mode="sub", blend=.003)], mode="sub", repeat=lin(3, 1, 1, .022, 0, 0))], at=[0, .141, -.015], rotate=[11, 0, 0]),
            rod("yoke", [-.027, .140, -.012], [.027, .140, -.012], .0045, C, round_=1)]
    return "Poseable action figure 18 cm: teal suit with star badge, orange gloves and boots, grey cape, ball joints", [
        layer("Plastic_suit", "plastic", suit), layer("Plastic_joints", "plastic", joints), layer("Plastic_trim", "plastic", trim), layer("Plastic_skin", "plastic", skin_l),
        layer("Plastic_hair", "plastic", [hair, brows]), layer("Plastic_eyes", "plastic", [eyes]), layer("Plastic_cape", "plastic", cape)], {
        "is": "action_figure", "mount": "surface", "depicts": "person", "sockets": {"head": {"takes": "head", "at": [0, .165, 0], "size": .019}}}


@piece("fashion_doll")
def fashion_doll():
    # 29 cm doll: long blond hair, pastel flared dress, pink shoes
    Sk, H, L, Bl, Pk, Sh = "#e6b193", "#dfb566", "#b7a3dc", "#8fc4e0", "#eb93bd", "#d9559a"
    k = .155; chin = [0, .246, .002]
    skin, eyes, brows = toyhead(k, chin, Sk, "#cc6673")
    hair = scaled("hair", haircap(H, fringe=.190, nape=.02, extra=[ball("part", [.018, .245, .05], [.008, .05, .12], H, mode="sub", blend=.008)]), k, chin)
    locks = [hair, limb("fall", [[0, .272, -.012, .0145], [0, .243, -.017, .0165], [0, .212, -.018, .0150], [0, .188, -.016, .0080]], H, blend=.006),
             limb("lock_l", [[-.011, .268, -.002, .0070], [-.018, .245, .000, .0080], [-.022, .224, .006, .0078], [-.019, .203, .010, .0040]], H, blend=.004),
             limb("lock_r", [[.011, .268, -.002, .0070], [.018, .246, -.002, .0080], [.021, .228, -.002, .0075], [.024, .206, .002, .0040]], H, blend=.004), brows]
    sk = [skin, limb("neck", [[0, .232, -.002, .0065], [0, .256, 0, .0058]], Sk),
          ball("hips", [0, .150, -.001], [.030, .032, .022], Sk), ball("shoulders", [0, .2225, -.002], [.041, .015, .018], Sk)]
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        sk += [limb("upper"+t, [[s*.0215, .221, -.002, .0058], [s*.0325, .191, -.002, .0045]], Sk),
               limb("fore"+t, [[s*.034, .1865, -.002, .0047], [s*.040, .171, 0, .0046], [s*.047, .152, .002, .0030]], Sk),
               ball("hand"+t, [s*.0495, .1425, .0025], [.0070, .019, .0095], Sk, rotate=[0, 0, s*18], blend=.0015), ball("elbow"+t, [s*.0333, .189, -.002], .0078, Sk),
               limb("thigh"+t, [[s*.0095, .140, 0, .0092], [s*.0100, .105, 0, .0072], [s*.0102, .077, .001, .0050]], Sk),
               ball("knee"+t, [s*.0102, .0735, .001], .0092, Sk),
               limb("shin"+t, [[s*.0103, .070, .001, .0050], [s*.0108, .052, -.001, .0056], [s*.0115, .014, 0, .0032]], Sk)]
    bodice = [lathe("waist", [0, 0, 0], [[.0150, .162], [.0128, .172], [.0135, .180], [.0180, .200], [.0185, .210], [.0165, .219]], L),
              ball("bust", [.0072, .2035, .0105], [.015, .015, .014], L, blend=.006, **X)]
    skirt = [shell("skirt", [[.058, .108], [.050, .128], [.034, .150], [.016, .174]], .004, L, floor=-1),
             grp("pleats", [ball("p", [0, .100, .066], [.011, .11, .022], L, mode="sub", blend=.006, rotate=[-24, 0, 0])], mode="sub", blend=.004, repeat=rad(9, 0))]
    def patches(c, a0, y, d):
        return grp(f"patch{a0}", [lathe("coat", [0, 0, 0], [[.0586, .108], [.0506, .128], [.0346, .150], [.0170, .1735]], c), lathe("core", [0, 0, 0], [[.0560, .107], [.048, .128], [.032, .150], [.0140, .175]], c, mode="sub"),
                   grp("spots", [ball(f"spot{i}", P(.045*sn(a0+90*i), y+(.012 if i % 2 else 0), .045*cs(a0+90*i)), [d, d*.85, d], c) for i in range(4)], mode="intersect")])
    belt = [torus("belt", [0, .172, 0], .0135, .0036, Sh)]
    shoes = []
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        shoes += [limb("shoe"+t, [[s*.0115, .0115, -.004, .0052], [s*.012, .0055, .006, .0056], [s*.0122, .0038, .016, .0040]], Sh), rod("heel"+t, [s*.0115, 0, -.006], [s*.0115, .012, -.006], .0030, Sh)]
    return "Fashion doll 29 cm: long moulded hair, flared pastel dress, pink shoes, jointed elbows and knees", [
        layer("Plastic_skin", "plastic", sk), layer("Plastic_hair", "plastic", locks), layer("Plastic_eyes", "plastic", [eyes]),
        layer("Cloth_dress", "cotton", bodice+skirt), layer("Cloth_blue", "cotton", [patches(Bl, 20, .118, .036)]), layer("Cloth_pink", "cotton", [patches(Pk, 65, .138, .028), *belt]),
        layer("Plastic_shoes", "plastic", shoes)], {"mount": "surface", "depicts": "person", "sockets": {"head": {"takes": "head", "at": [0, .268, 0], "size": .023}}}


@piece("baby_doll")
def baby_doll():
    # sitting baby doll 32 cm: pink sleepsuit with collar and buttons
    Sk, Pk, Pd, W, H = "#eebb9c", "#f0b9c4", "#e59cac", "#fbf6f0", "#c69a70"
    k = .56; chin = [0, .165, .006]
    skin, eyes = dollhead(k, chin, Sk, "#cf7d77")
    brows = scaled("brows", [ball("brow", [.034, .134, .087], [.028, .004, .010], H, rotate=[0, 18, -6], **X)], k, chin)
    tuft = [scaled("tuft", [spl("t", [[-.008, .214, .020, .012], [.004, .226, .046, .010], [.022, .215, .068, .005]], H)], k, chin)]
    sk = [skin, rod("neck", [0, .145, -.004], [0, .185, -.002], .023, Sk)]
    suit = [ball("belly", [0, .072, .002], [.128, .105, .100], Pk), ball("chest", [0, .122, -.005], [.104, .096, .080], Pk, blend=.03), ball("seat", [0, .042, -.008], [.130, .082, .100], Pk, blend=.02)]
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        suit += [limb("leg"+t, [[s*.038, .046, .005, .040], [s*.075, .037, .060, .034], [s*.085, .026, .112, .024]], Pk, blend=.006),
                 limb("arm"+t, [[s*.042, .140, -.004, .027], [s*.078, .112, .004, .024], [s*.089, .080, .036, .017]], Pk, blend=.006)]
        sk += [ball("palm"+t, [s*.091, .066, .048], [.028, .035, .022], Sk, rotate=[-28, 0, s*8]), ball("thumb"+t, [s*.078, .068, .056], [.011, .022, .011], Sk, blend=.006, rotate=[-20, 0, -s*24]),
               ball("foot"+t, [s*.087, .035, .134], [.036, .054, .032], Sk, rotate=[-8, s*14, 0]),
               ball("toes"+t, [s*.089, .060, .137], [.034, .016, .021], Sk, blend=.008)]
        sk += [ball(f"toe{t}{i}", P(s*(.077+.0085*i), .061-.001*i, .139), [.0095, .012, .012], Sk, blend=.0025) for i in range(4)]
    cuffs = [torus("cuff_a"+s_, [x, .0795, .0355], .0165, .0050, Pd) | {"rotate": [-35, 0, z]} for s_, x, z in (("l", -.0885, -18), ("r", .0885, 18))]
    cuffs += [torus("cuff_l"+s_, [x, .0265, .110], .0232, .0050, Pd) | {"rotate": [80, y, 0]} for s_, x, y in (("l", -.0845, -12), ("r", .0845, 12))]
    collar = [ball("flap", [.022, .156, .032], [.044, .012, .030], W, rotate=[25, 20, -14], **X), torus("band", [0, .161, -.002], .027, .0055, W)]
    front = [limb("placket", [[0, .150, .036, .0050], [0, .122, .040, .0050], [0, .088, .054, .0050], [0, .050, .047, .0045]], Pd)]
    buttons = [ball(f"button{i}", [0, y, z], [.011, .011, .007], W) for i, (y, z) in enumerate(((.136, .044), (.108, .049), (.080, .059)))]
    return "Sitting baby doll 32 cm: moulded head with painted eyes, pink sleepsuit with collar and buttons, bare hands and feet", [
        layer("Plastic_skin", "plastic", sk, hollow=True), layer("Plastic_hair", "plastic", tuft+[brows]), layer("Plastic_eyes", "plastic", [eyes]),
        layer("Cloth_suit", "cotton", suit, hollow=True), layer("Cloth_trim", "cotton", cuffs+front), layer("Cloth_collar", "cotton", collar+buttons)], {
        "mount": "surface", "depicts": "baby", "sockets": {"head": {"takes": "head", "at": [0, .245, 0], "size": .09}}}


@piece("stuffed_elephant")
def stuffed_elephant():
    # sitting plush elephant 36 cm
    G, Gd, Gl, K = "#a9a9ad", "#8f8e95", "#c6bfc0", "#1d1b1c"
    body = [ball("belly", [0, .105, -.012], [.170, .185, .150], G), ball("chest", [0, .158, .002], [.130, .110, .110], G, blend=.035),
            grp("seam_body", [bx("s", -.0012, .0012, .03, .19, .02, .12, G)], mode="seam", blend=.004)]
    hd = [ball("skull", [0, .262, .005], [.160, .148, .138], G), ball("brow", [0, .292, .012], [.115, .085, .100], G, blend=.035), ball("cheek", [.034, .232, .036], [.072, .066, .072], G, blend=.03, **X),
          spl("trunk", [[0, .248, .060, .036], [0, .205, .098, .027], [0, .165, .106, .022], [0, .148, .134, .021]], G, blend=.026),
          ball("tip", [0, .1475, .156], [.022, .022, .014], G, mode="sub", blend=.006),
          grp("wrinkles", [torus("w", [0, .178, .104], .025, .0028, G)], mode="seam", blend=.0022),
          grp("seam_head", [bx("s", -.0012, .0012, .26, .36, -.01, .10, G)], mode="seam", blend=.004)]
    ears, inner = [], []
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        ears.append(grp("ear"+t, [ball("flap", [0, 0, 0], [.128, .150, .034], G), ball("low", [-s*.016, -.040, 0], [.078, .086, .030], G, blend=.02), ball("dish", [s*.006, -.004, .026], [.090, .112, .034], G, mode="sub", blend=.008)], at=[s*.116, .272, -.012], rotate=[0, s*16, -s*14]))
        inner.append(grp("inner"+t, [ball("pad", [s*.006, -.004, .0075], [.078, .100, .008], Gl)], at=[s*.116, .272, -.012], rotate=[0, s*16, -s*14]))
    legs, pads = [], []
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        legs += [spl("front"+t, [[s*.050, .170, .020, .036], [s*.047, .095, .065, .030], [s*.042, .034, .088, .033]], G, blend=.008),
                 spl("hind"+t, [[s*.065, .060, -.015, .052], [s*.105, .045, .045, .045], [s*.125, .042, .092, .040]], G, blend=.008)]
        pads.append(ball("sole"+t, [s*.130, .043, .126], [.062, .066, .020], Gl, rotate=[0, s*20, 0]))
    tail = [spl("tail", [[0, .06, -.075, .015], [0, .045, -.105, .009], [0, .018, -.115, .012]], G, blend=.004)]
    eyes = [ball("eye", [.040, .266, .067], [.019, .021, .014], K, rotate=[0, 24, 0], **X)]
    return "Plush elephant 36 cm sitting: big ears with pale lining, curved trunk, sewn seams, round foot pads", [
        layer("Cloth_grey", "cotton", body+hd+ears+legs+tail, hollow=True), layer("Cloth_pale", "felt", inner+pads), layer("Plastic_eyes", "plastic", eyes)], {
        "mount": "surface", "depicts": "elephant", "sockets": {"head": {"takes": "head", "at": [0, .29, .005], "size": .16}}}


@piece("stuffed_unicorn")
def stuffed_unicorn():
    # sitting plush unicorn 33 cm
    W, Pk, Li, Bl, G, K = "#f2eee9", "#efb3cb", "#c4b1e3", "#a9d5e8", "#e3c678", "#1d1b1c"
    body = [ball("rump", [0, .072, -.050], [.142, .128, .140], W), ball("chest", [0, .125, .000], [.108, .130, .100], W, blend=.04),
            limb("neck", [[0, .140, -.004, .048], [0, .198, .012, .040]], W, blend=.028),
            grp("seam_body", [bx("s", -.0012, .0012, .03, .19, .0, .12, W)], mode="seam", blend=.004)]
    hd = [ball("skull", [0, .222, .012], [.116, .110, .106], W), ball("muzzle", [0, .196, .072], [.072, .062, .086], W, blend=.028),
          ball("nostril", [.015, .202, .114], [.009, .012, .010], W, mode="sub", blend=.003, **X),
          grp("mouth", [torus("m", [0, .199, .098], .022, .0022, W), bx("keep", -.05, .05, .15, .187, .08, .14, W, mode="intersect")], mode="seam", blend=.002)]
    ears, inner = [], []
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        ears.append(grp("ear"+t, [lathe("cone", [0, 0, 0], [[.019, 0], [.023, .018], [.015, .042], [.004, .058]], W), ball("dish", [0, .026, .022], [.022, .044, .022], W, mode="sub", blend=.004)], at=[s*.040, .256, .002], rotate=[0, s*12, -s*26], blend=.006))
        inner.append(grp("lining"+t, [ball("pad", [0, .027, .0105], [.019, .040, .008], Pk)], at=[s*.040, .256, .002], rotate=[0, s*12, -s*26]))
    legs, hooves = [], []
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        legs += [limb("front"+t, [[s*.036, .140, .020, .030], [s*.038, .078, .052, .025], [s*.040, .040, .072, .027]], W, blend=.008),
                 limb("hind"+t, [[s*.050, .050, -.040, .040], [s*.082, .036, .010, .034], [s*.094, .033, .052, .030]], W, blend=.008)]
        hooves.append((ball("hoof_f"+t, [s*.040, .027, .078], [.062, .054, .066], Li, rotate=[0, s*6, 0]), ball("hoof_h"+t, [s*.098, .031, .068], [.064, .062, .060], Pk, rotate=[0, s*24, 0])))
    horn_ = [lathe("horn", [0, 0, 0], [[.019, 0], [.015, .026], [.010, .052], [.0045, .074]], G),
             grp("twist", [torus("t", [0, .012, 0], .0185, .0030, G) | {"rotate": [0, 0, 14]}, torus("t2", [0, .030, 0], .0148, .0028, G) | {"rotate": [0, 0, 14]}, torus("t3", [0, .048, 0], .0112, .0025, G) | {"rotate": [0, 0, 14]}], mode="seam", blend=.0028)]
    horn_ = [grp("horn", horn_, at=[0, .268, .038], rotate=[22, 0, 0])]
    def curl(n, y, z, c): return limb(n, [[0, y, z, .017], [0, y-.012, z-.030, .016], [0, y-.044, z-.034, .005]], c, blend=.004)
    pink = [limb("forelock", [[.004, .280, .012, .017], [-.020, .278, .040, .013], [-.040, .256, .054, .006]], Pk), curl("m3", .212, -.030, Pk),
            limb("tail_p", [[0, .060, -.108, .024], [.040, .050, -.142, .024], [.085, .040, -.146, .007]], Pk)]
    lilac = [curl("m1", .272, -.020, Li), curl("m4", .178, -.040, Li), limb("tail_l", [[0, .080, -.108, .020], [.042, .086, -.146, .022], [.095, .082, -.150, .006]], Li)]
    blue = [curl("m2", .242, -.030, Bl), limb("tail_b", [[0, .040, -.110, .020], [.035, .019, -.140, .019], [.075, .010, -.138, .006]], Bl)]
    eyes = [ball("eye", [.043, .230, .055], [.018, .020, .016], K, rotate=[0, 34, 0], **X)]
    return "Plush unicorn 33 cm sitting: white body, twisted gold horn, pastel mane, tail and hooves", [
        layer("Cloth_white", "cotton", body+hd+ears+legs, hollow=True), layer("Cloth_pink", "cotton", pink+inner+[h[1] for h in hooves], hollow=True),
        layer("Cloth_lilac", "cotton", lilac+[h[0] for h in hooves], hollow=True), layer("Cloth_blue", "cotton", blue, hollow=True),
        layer("Cloth_horn", "velvet", horn_), layer("Plastic_eyes", "plastic", eyes)], {
        "mount": "surface", "depicts": "unicorn", "sockets": {"head": {"takes": "head", "at": [0, .25, .012], "size": .115}}}


@piece("toy_monkey_with_cymbals")
def monkey():
    # clockwork monkey 30 cm sitting, brass cymbals, red vest, key in the back
    B, T, R, Br, K, St, Y = "#70462a", "#dcae7f", "#c23b34", "#d3a84a", "#221a15", "#aeb4ba", "#e8c34f"
    fur = [ball("hips", [0, .058, -.015], [.125, .100, .110], B), ball("torso", [0, .112, -.012], [.112, .130, .094], B, blend=.035),
           ball("skull", [0, .222, -.008], [.130, .122, .112], B), rod("neck", [0, .160, -.012], [0, .185, -.010], .032, B, round_=.5, blend=.02)]
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        fur += [limb("arm"+t, [[s*.050, .152, -.012, .026], [s*.092, .108, .008, .023], [s*.058, .095, .060, .019]], B, blend=.008),
                limb("leg"+t, [[s*.040, .048, -.008, .038], [s*.082, .042, .040, .030], [s*.082, .026, .082, .022]], B, blend=.008)]
    face = [ball("mask", [0, .211, .033], [.092, .086, .050], T), ball("brow", [.022, .236, .040], [.046, .042, .030], T, blend=.012, **X), ball("muzzle", [0, .190, .048], [.082, .054, .052], T, blend=.012),
            ball("socket", [.022, .230, .060], [.028, .030, .010], T, mode="sub", blend=.006, **X), ball("nostril", [.008, .204, .074], [.007, .006, .008], T, mode="sub", **X),
            grp("smile", [torus("m", [0, .212, .071], .034, .0028, T) | {"rotate": [90, 0, 0]}, bx("keep", -.05, .05, .16, .192, .02, .1, T, mode="intersect")], mode="seam", blend=.003)]
    ears = [grp("ear", [cyl("disc", [0, 0, 0], .030, .018, T, axis="z", round=.8), ball("dish", [.003, 0, .012], [.038, .040, .018], T, mode="sub", blend=.004)], at=[.070, .226, -.008], mirror="x")]
    hands = [ball("palm", [.050, .096, .068], [.026, .040, .032], T, **X), ball("finger", [.040, .108, .078], [.022, .013, .022], T, blend=.004, **X), ball("thumb", [.042, .083, .078], [.022, .013, .018], T, blend=.004, **X),
             ball("foot", [.084, .030, .100], [.046, .058, .036], T, rotate=[-10, 0, 0], **X)]
    hands += [ball(f"toe{i}", [.068+.0105*i, .058-.0015*i, .103], [.0125, .016, .016], T, blend=.003, **X) for i in range(4)]
    eye_w = [ball("white", [.022, .229, .050], [.023, .025, .015], "#f4efe6", **X)]
    pupils = [ball("iris", [.021, .228, .0565], [.014, .015, .007], K, **X)]
    vest = [grp("vest", [ball("o", [0, .114, -.012], [.122, .132, .104], R), ball("in", [0, .112, -.012], [.108, .126, .090], R, mode="sub"),
                         poly("open", [(-.014, .05), (.014, .05), (.036, .19), (-.036, .19)], 0, .08, R, mode="sub"),
                         box("hem", [0, .03, 0], [.3, .10, .3], R, mode="sub"), box("top", [0, .216, 0], [.3, .09, .3], R, mode="sub")])]
    buttons = [ball(f"b{i}", [s*.022, .098+.022*i, .0385-.002*i], .011, Y) for i, s in ((0, -1), (1, -1), (0, 1), (1, 1))]
    cym = []
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        cym.append(grp("cymbal"+t, [lathe("plate", [0, 0, 0], [[.052, -.003], [.051, .001], [.024, .005], [.018, .012], [.006, .014]], Br), lathe("back", [0, -.006, 0], [[.050, -.001], [.022, .004], [.012, .010]], Br, mode="sub"),
                                    torus("ridge", [0, .004, 0], .037, .0022, Br)], at=[s*.030, .097, .083], rotate=[90, -s*38, 0]))
    key = [rod("stem", [0, .105, -.060], [0, .105, -.100], .007, St), torus("loop_l", [-.019, .105, -.110], .016, .0055, St), torus("loop_r", [.019, .105, -.110], .016, .0055, St)]
    return "Clockwork monkey 30 cm: sitting plush with red vest, two brass cymbals in its hands, wind-up key in its back", [
        layer("Cloth_brown", "cotton", fur, hollow=True), layer("Plastic_face", "plastic", face+ears+hands, hollow=True), layer("Plastic_white", "plastic", eye_w), layer("Plastic_eyes", "plastic", pupils),
        layer("Cloth_vest", "felt", vest), layer("Brass_buttons", "brass", buttons), layer("Brass_cymbals", "brass", cym, finish="polished"), layer("Steel_key", "steel", key)], {
        "mount": "surface", "depicts": "monkey", "sockets": {"head": {"takes": "head", "at": [0, .245, -.005], "size": .128}},
        "parts": {"key": part(["Steel_key"], "spin", [0, .105, -.10], [0, 0, 1])}}


@piece("bobblehead")
def bobblehead():
    # 18 cm figure on a round base: brown suit, big smiling head on a spring
    Ba, Su, Sd, W, Ti, Sk, H, K = "#9a7855", "#8d6d50", "#73573f", "#f1eee8", "#8a3440", "#d99f7b", "#5a3d27", "#2b2523"
    base = [lathe("disc", [0, 0, 0], [[.043, 0], [.046, .003], [.046, .014], [.043, .017], [.030, .018]], Ba), torus("groove", [0, .006, 0], .046, .0012, Ba) | {"mode": "sub"}]
    shoes = [ball("shoe", [.0125, .020, .006], [.017, .012, .029], K, **X)]
    suit = [bx("hips", -.019, .019, .056, .072, -.010, .010, Su, round=.6), ball("chest", [0, .091, 0], [.046, .040, .025], Su), lathe("jacket", [0, 0, 0], [[.019, .062], [.0165, .076], [.020, .094], [.015, .104]], Su, blend=.006),
            ball("shoulders", [0, .099, 0], [.052, .018, .022], Su, blend=.008)]
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        suit += [limb("leg"+t, [[s*.0105, .064, 0, .0100], [s*.012, .022, 0, .0075]], Su),
                 limb("arm"+t, [[s*.022, .099, 0, .0085], [s*.030, .083, -.001, .0068], [s*.032, .064, .001, .0058]], Su, blend=.002)]
    suit += [bx("split", -.0008, .0008, .02, .060, -.02, .02, Su, mode="sub"),
             grp("front", [poly("v", [(0, .075), (.0125, .106), (-.0125, .106)], .004, .03, Su, mode="sub")], mode="sub")]
    shirt = [ball("shirt", [0, .092, .0035], [.028, .036, .016], W), torus("collar", [0, .1045, 0], .0095, .0035, W)]
    tie = [bx("knot", -.0035, .0035, .0975, .1035, .0095, .0135, Ti, round=.4), poly("blade", [(-.0025, .079), (0, .0755), (.0025, .079), (.0038, .098), (-.0038, .098)], .0090, .0122, Ti)]
    lapels = [limb("lapel_l", [[-.0125, .105, .0085, .0030], [-.0075, .090, .0125, .0030], [-.001, .075, .0112, .0022]], Sd), limb("lapel_r", [[.0125, .105, .0085, .0030], [.0075, .090, .0125, .0030], [.001, .075, .0112, .0022]], Sd),
              ball("button", [0, .070, .0165], [.0055, .0055, .004], Sd)]
    hands = [ball("hand", [.0325, .0565, .002], [.010, .015, .0115], Sk, **X)]
    k = .34; chin = [0, .112, .002]
    skin, eyes = dollhead(k, chin, Sk, "#b96f66")
    brows = scaled("brows", [ball("brow", [.034, .133, .087], [.032, .007, .012], H, rotate=[0, 18, -6], **X)], k, chin)
    teeth = scaled("teeth", [ball("grin", [0, .0525, .0955], [.034, .0085, .012], W)], k, chin)
    hair = scaled("hair", haircap(H, fringe=.188, extra=[ball("sweep", [-.012, .212, .050], [.13, .050, .095], H, blend=.02, rotate=[-10, 0, 8]), ball("part", [.042, .245, .01], [.008, .035, .17], H, mode="sub", blend=.006)]), k, chin)
    neck = [rod("spring", [0, .102, -.002], [0, .130, -.002], .0085, Sk), ]
    return "Bobblehead 18 cm: round base, small suited body, big smiling head that nods", [
        layer("Plastic_base", "plastic", base, hollow=True), layer("Plastic_shoes", "plastic", shoes), layer("Plastic_suit", "plastic", suit), layer("Plastic_lapel", "plastic", lapels),
        layer("Plastic_shirt", "plastic", shirt), layer("Plastic_tie", "plastic", tie), layer("Plastic_hands", "plastic", hands),
        layer("Plastic_head", "plastic", [skin, *neck], hollow=True), layer("Plastic_teeth", "plastic", [teeth]), layer("Plastic_hair", "plastic", [hair, brows], hollow=True), layer("Plastic_eyes", "plastic", [eyes])], {
        "mount": "surface", "depicts": "man", "sockets": {"head": {"takes": "head", "at": [0, .157, 0], "size": .051}},
        "parts": {"head": part(["Plastic_head", "Plastic_teeth", "Plastic_hair", "Plastic_eyes"], "ball", [0, .108, -.002])}}


@piece("piggy_toy")
def piggy_toy():
    # sitting squeaky vinyl pig 15 cm
    Pk, Pd, Ro, K = "#f09fb0", "#dd7f94", "#e5718a", "#2a2023"
    body = [ball("rump", [0, .046, -.022], [.094, .088, .090], Pk), ball("belly", [0, .062, .002], [.076, .090, .070], Pk, blend=.022),
            ball("haunch", [.038, .032, -.004], [.042, .060, .060], Pk, blend=.008, **X), ball("hind_foot", [.047, .013, .030], [.031, .026, .046], Pk, blend=.006, **X),
            limb("front", [[.022, .068, .024, .017], [.024, .013, .040, .014]], Pk, blend=.008, mirror="x"),
            ball("head", [0, .110, .012], [.090, .080, .078], Pk, blend=.006), ball("cheek", [.020, .096, .030], [.044, .040, .040], Pk, blend=.014, **X),
            lathe("snout", [0, .101, .040], [[.022, 0], [.021, .016], [.022, .022], [.019, .026]], Pk, blend=.005) | {"rotate": [90, 0, 0]},
            ball("nostril", [.0085, .102, .067], [.007, .011, .010], Pd, mode="sub", blend=.0015, **X),
            grp("smile", [torus("m", [0, .098, .046], .022, .0017, Pd) | {"rotate": [90, 0, 0]}, bx("keep", -.03, .03, .06, .083, .02, .08, Pd, mode="intersect")], mode="seam", blend=.0022),
            ]
    for s in (-1, 1):
        t = "l" if s < 0 else "r"
        body.append(grp("ear"+t, [lathe("flap", [0, 0, 0], [[.016, -.004], [.018, .008], [.012, .022], [.004, .030]], Pk), ball("dish", [0, .011, .016], [.022, .030, .016], Pd, mode="sub", blend=.003)], at=[s*.028, .139, .012], rotate=[32, 0, -s*32], blend=.005))
    body.append(torus("tail", [0, .040, -.072], .011, .0042, Pk) | {"rotate": [0, 0, 90]})
    blush = [ball("blush", [.033, .098, .0425], [.016, .012, .007], Ro, rotate=[0, 36, 0], **X)]
    eyes = [ball("eye", [.0205, .122, .0475], [.0095, .012, .007], K, rotate=[0, 24, 0], **X), ball("glint", [.0195, .125, .0508], .0034, "#f8f4f4", **X)]
    return "Squeaky toy pig 15 cm, sitting on its haunches: round snout, pointed ears, smile, curly tail", [
        layer("Plastic_pink", "rubber", body, rough=.4, hollow=True), layer("Plastic_blush", "rubber", blush, rough=.4), layer("Plastic_eyes", "plastic", eyes)], {
        "mount": "surface", "depicts": "pig", "sockets": {"head": {"takes": "head", "at": [0, .13, .012], "size": .09}}}


@piece("wind_up_toy")
def wind_up_toy():
    # tin clockwork robot 16 cm
    Y, B, R, W, K, St = "#e9bd38", "#3884b8", "#cc3b30", "#eee8da", "#282a30", "#bfc3c8"
    feet = [bx("foot", .008, .038, 0, .017, -.018, .034, R, round=.35, **X), bx("sole", .007, .039, 0, .0045, -.020, .036, Y, mirror="x")]
    red = [*feet[:1], bx("cap", -.031, .031, .122, .142, -.024, .024, R, round=.55), bx("panel", -.020, .020, .044, .074, .022, .029, R, round=.15),
           rod("claw_a", [.050, .048, .004], [.052, .032, .012], .0046, R, round_=1, **X), rod("claw_b", [.050, .048, .004], [.040, .034, .012], .0046, R, round_=1, mirror="x"), ball("wrist", [.049, .051, .002], .012, R, **X)]
    yellow = [feet[1], bx("body", -.034, .034, .034, .086, -.025, .025, Y, round=.18), cyl("ear", [.033, .108, 0], .011, .014, Y, axis="x", round=.3, mirror="x"),
              bx("seam_waist", -.035, .035, .0795, .0815, -.026, .026, Y, mode="sub")]
    blue = [bx("hips", -.028, .028, .027, .037, -.020, .020, B, round=.2), bx("head", -.029, .029, .091, .126, -.022, .022, B, round=.3),
            bx("side", .0325, .0375, .040, .070, -.018, .018, B, round=.2, **X), limb("arm", [[.036, .078, 0, .0065], [.049, .068, 0, .0062], [.049, .052, .002, .0058]], B, mirror="x")]
    steel = [rod("leg", [.017, .012, 0], [.017, .032, 0], .0075, St, **X), rod("neck", [0, .082, 0], [0, .094, 0], .012, St), ball("shoulder", [.0355, .078, 0], .015, St, **X),
             torus("dial_ring", [-.008, .063, .029], .0075, .0018, St, axis="z"), torus("dial_ring2", [.010, .063, .029], .0050, .0016, St, axis="z"), cyl("lamp", [0, .050, .029], .0026, .006, St, axis="z", round=.3, repeat=lin(3, 1, 1, .009, 0, 0))]
    face = [bx("plate", -.022, .022, .093, .122, .019, .0245, W, round=.3), ball("nose", [0, .1065, .0252], [.008, .009, .006], W), cyl("dial", [-.008, .063, .0292], .0068, .0016, W, axis="z"), cyl("dial2", [.010, .063, .0292], .0046, .0016, W, axis="z")]
    dark = [ball("pupil", [.009, .113, .0262], [.0052, .0062, .003], K, **X), bx("needle", -.0088, -.0072, .062, .069, .029, .0312, K)]
    lips = [torus("eye_ring", [.009, .113, .0248], .0054, .0015, R, axis="z", mirror="x"), grp("grin", [torus("g", [0, .110, .0248], .0115, .0020, R, axis="z"), bx("keep", -.02, .02, .09, .1035, .01, .04, R, mode="intersect")])]
    prop = [rod("shaft", [0, .140, 0], [0, .158, 0], .0036, St), cyl("hub", [0, .158, 0], .0058, .008, St, round=.3), bx("blade", -.030, .030, .1555, .160, -.0055, .0055, St, round=.7)]
    key = [rod("stem", [.035, .058, -.004], [.056, .058, -.004], .0048, St), grp("bow", [torus("up", [0, .0115, 0], .0095, .0036, St, axis="x"), torus("down", [0, -.0115, 0], .0095, .0036, St, axis="x"), cyl("mid", [0, 0, 0], .006, .0072, St, axis="x")], at=[.060, .058, -.004])]
    return "Tin wind-up robot 16 cm: red cap, painted face, dials on the chest, claw arms, propeller and a key in its side", [
        layer("Tin_red", "tin", red+lips, finish="painted"), layer("Tin_yellow", "tin", yellow, finish="painted", hollow=True), layer("Tin_blue", "tin", blue, finish="painted", hollow=True),
        layer("Tin_face", "tin", face, finish="painted"), layer("Tin_dark", "tin", dark, finish="painted"), layer("Steel", "steel", steel),
        layer("Steel_propeller", "steel", prop), layer("Steel_key", "steel", key)], {"is": "wind_up_toy", "mount": "surface", "depicts": "robot",
        "parts": {"propeller": part(["Steel_propeller"], "spin", [0, .158, 0], [0, 1, 0]), "key": part(["Steel_key"], "spin", [.058, .058, -.004], [1, 0, 0])}}


@piece("jacks")
def jacks():
    # four metal jacks of 3.6 cm and a 3 cm rubber ball, touching
    St, R = "#aab0b8", "#d8352f"
    L, rb = .0165, .0038
    def turn(p, a, b, c):
        x, y, z = p
        y, z = y*cs(a)-z*sn(a), y*sn(a)+z*cs(a)
        x, z = x*cs(b)+z*sn(b), -x*sn(b)+z*cs(b)
        return (x*cs(c)-y*sn(c), x*sn(c)+y*cs(c), z)
    A, C = -45, 35.26439; h = L/math.sqrt(3)+rb
    def tips(cx, cz, yaw):
        out = []
        for ax in range(3):
            for s in (-1, 1):
                v = [0, 0, 0]; v[ax] = s*L; x, y, z = turn(v, A, 0, C); x, z = x*cs(yaw)+z*sn(yaw), -x*sn(yaw)+z*cs(yaw); out.append((cx+x, h+y, cz+z))
        return out
    def jack(n, cx, cz, yaw):
        kids = []
        for ax, e in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
            kids += [rod(f"arm{ax}", [-q*L for q in e], [q*L for q in e], .0022, St), ball(f"a{ax}", [q*L for q in e], rb*2, St), ball(f"b{ax}", [-q*L for q in e], rb*2, St)]
        kids.append(ball("hub", [0, 0, 0], .0085, St, blend=.002))
        return grp(n, [grp("t", kids, rotate=[A, 0, C])], at=P(cx, h, cz), rotate=[0, yaw, 0])
    def meet(cx, cz, yaw, a, b):
        """Put a jack so that its tip b touches point a."""
        t = tips(0, 0, yaw)[b]; return (a[0]-t[0], a[2]-t[2], yaw)
    def pick(tp, dx, dz, low):
        rows = [(i, p) for i, p in enumerate(tp) if (p[1] < h) == low]
        return max(rows, key=lambda q: q[1][0]*dx+q[1][2]*dz)
    pos = [(-.030, .000, 10)]
    for src, d, yaw in ((0, (.1, -1), 47), (0, (1, .1), -22), (0, (-.55, .85), 80)):
        t = tips(*pos[src]); i, p = pick(t, *d, True)
        back = min((q for q in enumerate(tips(0, 0, yaw)) if q[1][1] < h), key=lambda q: q[1][0]*d[0]+q[1][2]*d[1])
        pos.append((p[0]+d[0]/math.hypot(*d)*rb*1.6-back[1][0], p[2]+d[1]/math.hypot(*d)*rb*1.6-back[1][2], yaw))
    shapes = [jack(f"jack{i}", *p) for i, p in enumerate(pos)]
    # the ball rests on the ground against the right hand jack
    t = tips(*pos[3]); br = .0152; q = max(t, key=lambda p: p[2]-p[0])
    gap = math.sqrt(max((br+rb-.0006)**2-(br-q[1])**2, 0))
    rubber = [ball("ball", [q[0]-gap*.6, br, q[2]+gap*.8], br*2, R)]
    return "Jacks: four six-armed metal jacks with knobbed ends and a red rubber ball", [layer("Steel", "steel", shapes, rough=.3, metal=.6), layer("Rubber", "rubber", rubber, rough=.25)], {"is": "jacks", "mount": "surface"}


@piece("spring_toy")
def spring_toy():
    # rainbow spring 18 cm wide, rings of 7 cm, bent into an arch with both ends standing
    Ra, rr, tk, stack = .054, .035, .00225, .0044
    cols = ["#d9439a", "#e8453c", "#f08a2e", "#f2c830", "#7cc242", "#2fa7b4", "#4a78d0", "#8b5cc4"]
    y0 = tk + 3*stack
    rings = [(P(Ra, tk+stack*i, 0), 0) for i in range(3)]
    n = 30
    rings += [(P(Ra*cs(180*i/n), y0+Ra*sn(180*i/n), 0), 180*i/n) for i in range(n+1)]
    rings += [(P(-Ra, tk+stack*i, 0), 180) for i in (2, 1, 0)]
    shapes = []
    for i, (at, a) in enumerate(rings):
        c = cols[min(int(i/len(rings)*len(cols)), len(cols)-1)]
        g = torus(f"coil{i}", [0, 0, 0], rr, tk, c); g["at"] = at; g["rotate"] = [0, 0, round(a, 3)]
        shapes.append(g)
    return "Spring toy: rainbow coil arched over with both ends on the table", [layer("Plastic", "plastic", shapes, rough=.3)], {"mount": "surface"}


@piece("colour_puzzle_cube")
def colour_puzzle_cube():
    # 5.7 cm cube of 27 small cubes with rounded stickers; the top slice turns
    s = .019; h = 1.5*s; K = "#222327"
    W, Ye, R, O, B, G = "#f2f1ec", "#f3cb24", "#d8372f", "#f0851f", "#2a68c0", "#2c9f4e"
    low = [bx("cubie", -s*.51, s*.51, s*.49, s*1.51, -s*.51, s*.51, K, round=.14, repeat=lin(3, 2, 3, s*.995, s*.99, s*.995)), bx("core", -s, s, s*.5, 2*s, -s, s, K)]
    top = [bx("cubie", -s*.51, s*.51, 2*s-.0001, 3*s, -s*.51, s*.51, K, round=.14, repeat=lin(3, 1, 3, s*.995, 0, s*.995)), bx("core", -s, s, 2*s-.0001, 2.5*s, -s, s, K)]
    faces = {"front": [O, B, Ye, W, O, G, B, R, G], "right": [R, Ye, O, G, W, B, Ye, O, R], "top": [W, R, Ye, B, W, O, G, Ye, R],
             "back": [G, W, R, Ye, G, B, O, B, W], "left": [B, G, W, R, Ye, O, W, G, B], "bottom": [Ye, O, B, G, Ye, W, R, W, O]}
    lo, hi = [], []
    w, t = s*.42, .0009
    for f, cl in faces.items():
        for i, c in enumerate(cl):
            u, v = (i % 3-1)*s, (i//3-1)*s
            at, size, upper = {"front": ((u, h-v, h), (2*w, 2*w, 2*t), i < 3), "back": ((u, h-v, -h), (2*w, 2*w, 2*t), i < 3),
                               "right": ((h, h-v, -u), (2*t, 2*w, 2*w), i < 3), "left": ((-h, h-v, u), (2*t, 2*w, 2*w), i < 3),
                               "top": ((u, 3*s, v), (2*w, 2*t, 2*w), True), "bottom": ((u, .0004, v), (2*w, 2*t, 2*w), False)}[f]
            (hi if upper else lo).append(box(f"{f}{i}", P(*at), P(*size), c, round=.12))
    return "Colour puzzle cube 5.7 cm, scrambled: dark small cubes with rounded colour tiles, top layer turns", [
        layer("Plastic_body", "plastic", low, hollow=True), layer("Plastic_tiles", "plastic", lo, rough=.25), layer("Plastic_top", "plastic", top, hollow=True), layer("Plastic_top_tiles", "plastic", hi, rough=.25)], {
        "mount": "surface", "parts": {"top": part(["Plastic_top", "Plastic_top_tiles"], "spin", [0, 2.5*s, 0], [0, 1, 0])}}


@piece("fidget_spinner")
def fidget_spinner():
    # 7.5 cm three-lobed spinner lying flat, one lobe to the back
    Wh, St, K = "#eeece8", "#b8bec5", "#2e3036"
    d = .0245
    pts = [(d*sn(a), -d*cs(a)) for a in (0, 120, 240)]
    body = [cyl("hub", [0, .005, 0], .0145, .010, Wh, round=.35)]
    body += [cyl(f"lobe{i}", [x, .005, z], .0140, .010, Wh, round=.35, blend=.008) for i, (x, z) in enumerate(pts)]
    body += [rod(f"web{i}", [0, .005, 0], [x*.7, .005, z*.7], .0050, Wh, blend=.008) for i, (x, z) in enumerate(pts)]
    body += [cyl(f"seat{i}", [x, .005, z], .0100, .03, Wh, mode="sub", round=0) for i, (x, z) in enumerate(pts)]
    body.append(cyl("centre_hole", [0, .005, 0], .0086, .03, Wh, mode="sub", round=0))
    steel, seals = [], []
    for i, (x, z) in enumerate(pts):
        steel += [torus(f"outer{i}", [x, .005, z], .0090, .0017, St), torus(f"inner{i}", [x, .005, z], .0042, .0015, St)]
        steel.append(grp(f"balls{i}", [ball("b", [0, 0, 0], .0030, St, repeat=rad(8, .0066))], at=P(x, .0046, z)))
        seals.append(torus(f"seal{i}", [x, .004, z], .0066, .0022, K))
    bearing = [torus("centre_race", [0, .005, 0], .0075, .0016, St)]
    cap = [cyl("axle", [0, .005, 0], .0065, .0108, Wh, round=.2), lathe("cap_top", [0, .0095, 0], [[.0096, 0], [.0100, .0015], [.0085, .0028], [.003, .0032]], Wh), lathe("cap_low", [0, 0, 0], [[.0085, 0], [.0100, .0014], [.0096, .0022]], Wh)]
    return "Fidget spinner 7.5 cm: three white lobes each with a bearing, caps in the middle", [
        layer("Plastic_body", "plastic", body), layer("Steel_bearings", "steel", steel+bearing, rough=.25, metal=.7), layer("Plastic_seals", "plastic", seals), layer("Plastic_cap", "plastic", cap)], {
        "mount": "surface", "parts": {"body": part(["Plastic_body", "Steel_bearings", "Plastic_seals"], "spin", [0, .005, 0], [0, 1, 0])}}


run(__file__)
