"""HE11 heroes: painted ocean canoe, seal bowl, carved house screen, jade mask, jade seated figure, portrait vessel.
Usage: python tools/designs/he11.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
`visage` is a human face in planes with options (used by mask, figure and vessel)."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he01 import Field, view, round_y, drape, spl
from he02 import on, rod, lens, scaled
from he04 import paint, ovoid, BLACK, RED
from he08 import tags, wedge_nose, clean
TMP = ROOT / "_scratch/he11"
FR = view([0, 0, 0])
def zf(F): return lambda x, y: float(F.hit(*FR(x, y))[0][2])


# ---------------------------------------------------------------- a human face, chin on y = 0, brow at .20, top .30, front z about .085
def visage(C, D, LIP, wide=1, jaw=1, eyes="hole", mouth="open", nose=1, hook=.0, lip=1, fold=False, LID=None, EYE=None, cranium=False, brow=1, hollow=1):
    """Returns (masses, parts, z). eyes: hole | open (carved ball with a drilled iris). mouth: open | shut."""
    LID, EYE = LID or C, EYE or C
    m = [ball("forehead", [0, .192, -.004], [.214*wide, .218, .168], C), ball("jaw", [0, .118, .002], [.184*jaw, .244, .156], C, blend=.045), ball("chin", [0, .026, .046], [.076*jaw, .054, .056], C, blend=.03),
         ball("cheekbone", [.058*wide, .130, .058], [.068, .058, .050], C, blend=.020, mirror="x"), ball("mouth_mass", [0, .076, .062], [.092*lip, .064, .052], C, blend=.022)]
    if cranium: m.insert(1, ball("cranium", [0, .190, -.050], [.206*wide, .218, .235], C, blend=.02))
    m += [ball("socket", [.048*wide, .177, .106], [.088, .058, .062], C, mode="sub", blend=.005, mirror="x"), ball("cheek_hollow", [.076*wide, .082, .076], [.046*hollow, .076, .034*hollow], C, mode="sub", blend=.034, mirror="x")]
    F = Field(m); z = zf(F); p = []
    n, zt = wedge_nose(z, .206, .112, 1.02*nose, .004+hook*.4, .030, C, .005)
    p += [n, ball("nose_tip", [0, .1140, zt-.011], [.029*nose, .026, .027], C, blend=.007), ball("wing", [.0190*nose, .1115, zt-.018], [.027, .023, .032], C, blend=.004, mirror="x"),
          ball("nostril", [.0125*nose, .1000, zt-.011], [.012, .010, .020], D, mode="sub", mirror="x")]
    p.append(ball("glabella", [0, .2000, z(0, .200)-.001], [.040, .034, .020], C, blend=.010))
    if hook: p.append(ball("nose_hump", [0, .158, z(0, .158)+.016], [.017, .044, .020], C, blend=.010))
    arch = [(.012, .188), (.024, .2035), (.046*wide, .2125), (.070*wide, .207), (.090*wide, .187), (.097*wide, .168)]
    p.append(drape(F, "brow_ridge", FR, arch, [.007, .0095, .0105, .0105, .009, .006], C, rise=.0048*brow, blend=.0015))
    ex, ey = .049*wide, .170; E = dict(at=[ex, ey, z(ex, ey)-.002], rotate=[-2, 19, 3], mirror="x")
    if eyes == "hole":
        p.append(grp("lids", [lens("lid", [0, 0, 0], .0400, .0225, .0200, LID)], **E))
    else:
        p.append(grp("eye", [lens("lid", [0, 0, 0], .0400, .0230, .0205, LID), lens("opening", [0, -.0015, .014], .0325, .0125, .020, D, mode="sub"), ball("eyeball", [0, -.001, -.001], [.058, .050, .0330], EYE),
                             ball("iris", [-.001, -.0015, .0165], [.0180, .0180, .012], D, mode="sub")], **E))
    zm = z(0, .070)
    p += [lens("upper_lip_side", [.0145*lip, .0815, zm-.004], .0290*lip, .0135, .0205, LIP, mirror="x"), lens("lower_lip", [0, .0560, zm-.004], .0370*lip, .0160, .0230, LIP),
          ball("under_lip", [0, .0370, zm+.018], [.050, .012, .026], C, mode="sub", blend=.006), ball("philtrum", [0, .0980, zm+.014], [.013, .020, .016], C, mode="sub", blend=.004)]
    if mouth == "shut": p.append(lens("mouth_line", [0, .0695, zm+.013], .0385*lip, .0030, .024, D, mode="sub"))
    if fold: p.append(drape(F, "smile_line", FR, [(.030, .120), (.044, .108), (.054, .091), (.057, .077)], [.007, .0095, .0085, .006], C, sink=.0030, blend=.0014))
    return m, p, z, E, zm


# ---------------------------------------------------------------- places round an oval headdress
def oval(a, b, zc=0):
    """(angle, y, out) -> at, yaw on an oval drum of half axes a (x) and b (z)."""
    def f(t, y, d=0):
        r = math.radians(t); nx, nz = math.sin(r)/a, math.cos(r)/b; m = math.hypot(nx, nz)
        return [a*math.sin(r)+d*nx/m, y, zc+b*math.cos(r)+d*nz/m], math.degrees(math.atan2(nx, nz))
    return f
def drum(n, a, b, zc, y0, y1, c, **k): return S("cylinder", n, [0, (y0+y1)/2, zc], [2*a, y1-y0, 2*b], c, **k)


# ---------------------------------------------------------------- jade mask
def mask_jade():
    C, C2, D, D2 = "#7fa383", "#8fb092", "#20352a", "#45654f"
    m, p, z, E, zm = visage(C, D, C2, wide=1.0, jaw=1.03, eyes="hole", mouth="open", nose=1.12, lip=1.16, LID=C2)
    za, a, b = -.012, .114, .106
    O = oval(a, b, za)
    hat = [drum("core", a, b, za, .232, .372, C), drum("roll", a+.007, b+.007, za, .226, .246, C2, round=.5), drum("tile_band", a+.003, b+.003, za, .248, .280, C2, round=.12)]
    tiles = [grp("tile_joints", [box("joint", [0, .264, 0], [.0045, .040, .040], D2, repeat=None, at_=None)])] if False else []
    for i, t in enumerate((21, 34, 47, 60, 73, 86)):
        q, yaw = O(t, .264, .003); tiles.append(box(f"tile_joint{i}", q, [.0040, .040, .012], D2, rotate=[0, yaw, 0], mode="sub", mirror="x"))
    blocks = []
    for i, (t, w, h) in enumerate([(31, .046, .098), (55, .042, .092), (78, .040, .084)]):
        q, yaw = O(t, .284); k = [box("block", [0, h/2, 0], [w, h, .034], C2, bevel=.22, cone=0), box("sunk", [0, h*.62, .017], [w-.014, h*.44, .010], D2, mode="sub", round=.1)]
        k += [[box("glyph", [0, h*.62, .013], [w-.026, h*.24, .012], C2, round=.3), ball("glyph_dot", [0, h*.62, .019], [.009, .009, .008], D2, mode="sub")], [cyl("disc", [0, h*.62, .012], .0135, .014, C2, axis="z", round=.3), cyl("disc_eye", [0, h*.62, .019], .0055, .010, D2, axis="z", mode="sub")],
              [box("bar", [0, h*.62, .013], [w-.022, .008, .012], C2, round=.3, repeat=lin(1, 2, 1, 0, .016, 0))]][i]
        k += [box("foot_line", [0, h*.26, .017], [w+.02, .0045, .010], D2, mode="sub")]
        blocks.append(grp(f"crown_block{i}", k, at=q, rotate=[-5, yaw, 0], mirror="x"))
    q, _ = O(0, .284)
    centre = grp("centre", [box("panel", [0, .056, .000], [.070, .118, .046], C2, bevel=.12), box("panel_sunk", [0, .080, .024], [.052, .052, .012], D2, mode="sub", round=.1),
                            grp("bud", [almond("leaf", [0, .078, .020], .0145, .030, .018, C2), almond("leaf_cut", [0, .072, .030], .0060, .014, .010, D2, mode="sub")]),
                            grp("leaflets", [lens("leaf", [.017, .064, .020], .012, .006, .010, C2)], mirror="x")], at=q, rotate=[-5, 0, 0])
    boss = grp("medallion", [box("plate", [0, 0, 0], [.074, .056, .040], C, round=.18), box("ring_cut", [0, 0, .021], [.056, .038, .012], D2, mode="sub", round=.15), box("ring", [0, 0, .016], [.042, .026, .014], C2, round=.2), box("eye_cut", [0, 0, .024], [.026, .012, .010], D2, mode="sub", round=.4), ball("bead", [0, 0, .019], [.012, .012, .010], C2)], at=O(0, .266, .008)[0])
    ears = grp("ear_side", [box("ear_flange", [.116, .162, -.012], [.044, .086, .034], C, round=.45, rotate=[0, 18, -6]), ball("ear_bowl", [.121, .168, .006], [.024, .048, .018], D2, mode="sub"), ball("ear_fold", [.116, .160, .000], [.011, .030, .015], C, blend=.002),
                            cyl("spool", [.126, .095, .002], .0320, .030, C2, axis="z", round=.25), cyl("spool_dish", [.126, .095, .018], .0225, .012, D2, axis="z", mode="sub"), cyl("spool_ring", [.126, .095, .010], .0165, .012, C2, axis="z", round=.3), cyl("spool_hole", [.126, .095, .012], .0085, .020, D, axis="z", mode="sub"),
                            box("pendant", [.128, .037, -.002], [.034, .062, .022], C, round=.2), box("pendant_sunk", [.128, .034, .009], [.021, .036, .008], D2, mode="sub", round=.2), box("pendant_bar", [.128, .034, .006], [.010, .024, .010], C2, round=.3)], mirror="x")
    holes = [ball("hollow", [0, .175, -.034], [.176, .300, .150], D, mode="sub"), drum("hollow_hat", .096, .088, za-.012, .20, .352, D, mode="sub"),
             grp("eye_hole", [lens("slit", [0, -.0015, 0], .0325, .0115, .12, D)], mode="sub", **E), lens("mouth_hole", [0, .0690, zm-.01], .0370, .0088, .12, D, mode="sub"), box("back", [0, .2, .470], [2, 2, 1], C, mode="intersect")]
    teeth = [box("teeth", [0, .0745, zm-.010], [.046, .010, .014], C2, round=.2), box("tooth_gap", [0, .0745, zm-.002], [.0025, .02, .010], D, mode="sub", repeat=lin(3, 1, 1, .0125, 0, 0))]
    whole = [*m, *p, *hat, *tiles, *blocks, centre, boss, ears, *holes, *teeth]
    about = ("Carved from jade. Mass: a full face (forehead, narrow jaw, chin, cheekbones, mouth mound blended as one) under an oval drum headdress. Cut: almond eyes and open mouth right through to the hollow back, sockets, nostrils, tile joints, sunk fields. "
             "Added: straight broad nose, lids, full lips, a row of upper teeth, crown blocks set round the oval (three, mirrored), centre panel with a bud, square medallion, ear flanges with ring spools and pendants. Mirror x.")
    return about, tags("mask", ["jade mask", "death mask", "maya mask", "stone mask", "funerary mask", "aztec mask"], "wall", {"Stone": {"material": "jade", "finish": ["carved", "polished"]}}, depicts="face", setting=["ruins"]), [L("Stone", scaled(whole, .92), .3)]


# ---------------------------------------------------------------- jade seated figure
def figure_jade():
    C, C2, D, D2 = "#4f9468", "#62a67a", "#173225", "#2b5a40"
    trunk = [ball("belly", [0, .078, .002], [.112, .104, .096], C), ball("chest", [0, .126, -.004], [.118, .070, .080], C, blend=.02), ball("seat", [0, .036, -.012], [.140, .080, .096], C, blend=.02),
             spl("shoulders", [(0, .142, -.006, .020), (.038, .138, -.006, .022), (.058, .128, -.004, .022)], C, .012, mirror="x"), ball("pectoral", [.026, .124, .026], [.052, .032, .028], C, blend=.006, mirror="x")]
    F = Field(trunk); ry = round_y(0)
    arm = [spl("arm", [(.060, .128, -.004, .0220), (.071, .106, -.002, .0205), (.075, .087, .008, .0195), (.064, .079, .034, .0175), (.043, .083, .050, .0145)], C, .003, mirror="x"),
           rod("armlet", (.0675, .113, -.003), (.0705, .105, -.001), .0235, C2, round=.4, mirror="x"), rod("bracelet", (.0590, .0800, .0390), (.0510, .0815, .0445), .0185, C2, round=.4, mirror="x")]
    hand = [ball("palm", [.032, .087, .052], [.030, .030, .020], C, blend=.004, mirror="x")]
    for i, dy in enumerate((.0105, .0035, -.0035, -.0105)): hand.append(spl(f"finger{i}", [(.034, .087+dy, .0585, .0042/.0042*.0100*.5), (.022, .0885+dy*1.02, .0600, .0050), (.0095, .0885+dy*1.02, .0580, .0045)], C2, mirror="x"))
    leg = [spl("thigh", [(.036, .040, -.012, .030), (.060, .052, .020, .028), (.069, .060, .040, .0245)], C, .008, mirror="x"), spl("shin", [(.069, .060, .040, .0245), (.066, .036, .044, .0215), (.060, .018, .042, .0180)], C, .004, mirror="x"),
           ball("kneecap", [.070, .064, .054], [.032, .030, .022], C, blend=.005, mirror="x"),
           grp("foot", [spl("sole", [(.060, .014, .038, .0160), (.058, .012, .060, .0155), (.056, .010, .072, .0130)], C), *[ball(f"toe{i}", [.0395+.0105*i, .0085, .083-.0012*i*i*.6], [.0118, .0150, .0200], C2, blend=.0010) for i in range(4)]], mirror="x"),
           rod("anklet", (.062, .030, .0425), (.0615, .0235, .0420), .0225, C2, round=.4, mirror="x")]
    cloth = grp("loincloth", [box("flap", [0, .036, .050], [.050, .076, .020], C2, round=.25, rotate=[-7, 0, 0]), box("flap_line", [.0175, .036, .058], [.0026, .064, .014], D2, mode="sub", rotate=[-7, 0, 0], mirror="x"),
                              grp("steps", [box("step", [0, 0, 0], [.0155, .0060, .014], D2, repeat=lin(1, 4, 1, 0, .0145, 0))], at=[0, .032, .0585], rotate=[-7, 0, 0], mode="sub")])
    belt = S("cylinder", "belt", [0, .0680, -.001], [.119, .013, .103], C2, round=.4)
    neck = [cyl("neck", [0, .150, -.004], .028, .03, C), *[drape(F, f"bead{i}", ry, [(0, .1300), (0, .1301)], .0085, C2, rise=.010, taper=False, mirror=None) for i in range(0)]]
    chain = []
    for i, (a, y) in enumerate([(0, .1130), (13, .1140), (25, .1175), (36, .1225), (47, .1290), (58, .1360)]):
        q, nn = F.hit(*ry(a, y)); r = .0100 if i == 0 else .0078; chain.append(ball(f"bead{i}", list(q+nn*.0025), 2*r, C2, **({} if i == 0 else {"mirror": "x"})))
    chain.append(grp("pendant", [cyl("disc", [0, .1020, .0], .0145, .020, C2, axis="z", round=.3), cyl("ring", [0, .1020, .010], .0080, .008, D2, axis="z", mode="sub"), ball("eye", [0, .1020, .006], .0085, C2)], at=[0, 0, float(F.hit(*FR(0, .102))[0][2])-.002]))
    # head
    m, p, z, E, zm = visage(C, D, C2, wide=1.07, jaw=1.14, eyes="open", mouth="shut", nose=1.22, lip=1.18, LID=C2, EYE=C, cranium=True)
    O = oval(.120, .118, -.030)
    cap = [ball("dome", [0, .262, -.036], [.256, .186, .262], C), box("dome_bottom", [0, .465, 0], [1, .5, 1], C, mode="intersect", blend=.004)]
    lobes = grp("cap", [*cap, *[box(f"lobe_cut{i}", [.040+.048*i, .30, 0], [.0085, .5, .6], D2, rotate=[0, 0, -7-13*i], mode="seam", blend=.0078, mirror="x") for i in range(2)]])
    band = [grp("band", [drum("roll", .125, .126, -.032, .206, .234, C2, round=.35), drum("line", .4, .4, 0, .2185, .2215, D2, mode="seam", blend=.0036)])]
    C3 = Field(cap); marks = []
    q, nn = C3.hit(*FR(0, .285)); tilt = -math.degrees(math.asin(nn[1]))
    marks.append(grp("brow_jewel", [box("plate", [0, 0, 0], [.056, .070, .026], C2, round=.25), box("cut", [0, .004, .014], [.040, .046, .010], D2, mode="sub", round=.2), box("bar", [0, -.008, .010], [.026, .010, .012], C2, round=.3), ball("dot", [0, .014, .010], [.018, .018, .014], C2), box("fringe", [0, -.030, .014], [.0035, .014, .010], D2, mode="sub", repeat=lin(4, 1, 1, .012, 0, 0))], at=list(q), rotate=[tilt, 0, 0]))
    for nm, az, y, r in [("side_scroll", 74, .270, .034), ("front_scroll", 32, .272, .021)]:
        q, nn = C3.hit(*round_y(-.036)(az, y)); yaw = math.degrees(math.atan2(nn[0], nn[2])); tl = -math.degrees(math.asin(nn[1]))
        marks.append(grp(nm, [cyl("disc", [0, 0, 0], r, .020, C2, axis="z", round=.35), grp("ring", [cyl("o", [0, 0, .010], r*.70, .010, D2, axis="z"), cyl("i", [0, 0, .010], r*.45, .020, D2, axis="z", mode="sub")], mode="sub"), cyl("eye", [0, 0, .011], r*.16, .010, D2, axis="z", mode="sub")], at=list(q), rotate=[tl, yaw, 0], mirror="x"))
    ears = grp("ear_side", [box("flange", [.122, .150, -.026], [.034, .110, .050], C, round=.5), cyl("spool", [.128, .118, -.004], .0330, .034, C2, axis="z", round=.25), cyl("dish", [.128, .118, .014], .0215, .014, D2, axis="z", mode="sub"), cyl("hole", [.128, .118, .008], .0095, .030, D, axis="z", mode="sub"),
                            ball("ear_bowl", [.126, .176, .000], [.018, .036, .016], D2, mode="sub")], mirror="x")
    hair = grp("hair", [box("fall", [0, .110, -.125], [.196, .270, .118], C2, round=.35), box("combs", [0, .150, -.184], [.0055, .40, .05], D2, mode="seam", blend=.005, repeat=lin(6, 1, 1, .030, 0, 0)), box("hair_tie", [0, .075, -.12], [.4, .007, .4], D2, mode="seam", blend=.0055)])
    head_ = grp("head", scaled([hair, *m, *p, lobes, *band, *marks, ears], .50), at=[0, .142, .012])
    spine = [drape(F, "spine", view([0, 0, 0], 180), [(0, .125), (0, .10), (0, .08), (0, .06)], .008, C, sink=.004, blend=.003, mirror=None)]
    ground = box("ground", [0, .5, 0], [2, 1, 2], C, mode="intersect")
    whole = [*trunk, *spine, *neck, belt, *leg, *arm, *hand, cloth, *chain, head_, ground]
    about = ("Carved from one jade block. Mass: a stocky blended trunk, a head almost half of the height, thick limbs that stay close to the block: knees drawn up and apart, feet flat, hands meeting on the belly. Cut: eye rings, sockets, mouth line, cap lobes, scroll rings, combed hair, loincloth pattern. "
             "Added: broad nose, lids, lips, rolled band, brow jewel, ring ear spools, beads with a disc, armlets, bracelets, anklets, loincloth. Mirror x.")
    return about, tags("statue", ["jade figure", "seated figure", "jade idol", "stone idol", "maya statue", "figurine"], "surface", {"Stone": {"material": "jade", "finish": ["carved", "polished"]}}, depicts="human", setting=["ruins"]), [L("Stone", scaled(whole, 1.08), .28)]


# ---------------------------------------------------------------- portrait vessel
def vessel_portrait():
    R_, R2, CR, CD, D = "#a9532f", "#b9623a", "#dcc39a", "#a87a4e", "#41190f"
    m, p, z, E, zm = visage(R_, D, R2, wide=.98, jaw=1.02, eyes="open", mouth="shut", nose=1.0, hook=.012, lip=1.05, LID=R2, EYE="#e2c9a0", cranium=True, brow=.8, hollow=.8)
    F = Field(m)
    lines = [drape(F, "cheek_crease", FR, [(.028, .148), (.046, .141), (.064, .146)], .0080, R_, sink=.0020, blend=.001)]
    # neck and collar, foot at y -.052
    foot_ = [lathe("neck", [0, -.016, -.022], [[.088, -.036], [.092, -.030], [.090, -.018], [.083, .000], [.079, .020], [.080, .060]], R_), cyl("collar", [0, -.024, -.022], .0955, .026, CR, round=.35),
             grp("collar_marks", [cyl("dot", [0, 0, 0], .0065, .012, CD, axis="z")], at=[0, -.024, -.022], repeat=rad(18, .0960), mode="sub")]
    foot_[2] = grp("collar_marks", [box("mark", [0, -.024, -.022], [.008, .013, .010], CD, repeat=rad(18, .0955))], mode="sub")
    # cloth hanging behind the ears and down the back
    drapes = [grp("back_cloth", [ball("fall", [0, .125, -.082], [.264, .340, .226], CR), box("front_cut", [0, .1, .11], [1, 1, .28], CR, mode="sub", blend=.006), box("bottom", [0, .47, 0], [1, .96, 1], CR, mode="intersect", blend=.004),
                                *[box(f"fold{i}", [.030+.042*i, .05, -.1], [.0065, .5, .4], CD, rotate=[0, 0, 5+5*i], mode="seam", blend=.0065, mirror="x") for i in range(3)], box("hem", [0, .012, 0], [1, .007, 1], CD, mode="seam", blend=.005)]),
              grp("lappet", [box("cloth", [0, 0, 0], [.040, .215, .080], CR, round=.40), box("hem", [0, -.082, 0], [1, .007, 1], CD, mode="seam", blend=.005), box("fold", [0, 0, .004], [1, .4, .006], CD, mode="seam", blend=.005)], at=[.116, .105, -.030], rotate=[0, 8, 9], mirror="x")]
    # headdress: a cap with a rolled band and scroll discs
    zc = -.034; dome = [ball("dome", [0, .232, zc], [.250, .220, .262], CR), box("dome_bottom", [0, .73, 0], [1, 1, 1], CR, mode="intersect", blend=.004)]
    G = Field(dome); O = round_y(zc)
    hat = [grp("cap", [*dome, drum("cap_line", .5, .5, 0, .2945, .2985, CD, mode="seam", blend=.0045)]), grp("band", [drum("roll", .128, .137, zc, .212, .244, CR, round=.45), drum("line", .5, .5, 0, .2265, .2295, CD, mode="seam", blend=.0040)])]
    sc = []
    for i, a in enumerate((0, 36, 108, 144, 180)):
        q, nn = G.hit(*O(a, .271)); yaw = math.degrees(math.atan2(nn[0], nn[2])); tl = -math.degrees(math.asin(nn[1])); r = .0235
        sc.append(grp(f"scroll{i}", [cyl("disc", [0, 0, 0], r, .014, CR, axis="z", round=.3), grp("ring", [cyl("o", [0, 0, .008], r*.74, .009, CD, axis="z"), cyl("i", [0, 0, .008], r*.44, .02, CD, axis="z", mode="sub")], mode="sub"), cyl("eye", [0, 0, .008], r*.18, .009, CD, axis="z", mode="sub")],
                      at=list(q) if a % 180 else [0, float(q[1]), float(q[2])], rotate=[tl, yaw, 0], **({"mirror": "x"} if a % 180 else {})))
    for i, a in enumerate((18, 54, 126, 162)):
        q, nn = G.hit(*O(a, .262)); yaw = math.degrees(math.atan2(nn[0], nn[2])); sc.append(grp(f"wedge{i}", [box("w", [0, 0, 0], [.013, .013, .016], CD, rotate=[0, 0, 45])], at=list(q), rotate=[-20, yaw, 0], mirror="x"))
    # small feline heads on both sides of the cap
    cat = grp("feline", [ball("skull", [0, 0, 0], [.062, .056, .062], CR), ball("muzzle", [0, -.010, .026], [.036, .028, .030], CR, blend=.006), ball("nose", [0, -.002, .041], [.013, .009, .010], D), ball("ear", [.021, .025, -.002], [.023, .026, .014], CR, blend=.003, mirror="x"),
                         ball("ear_bowl", [.0215, .027, .006], [.012, .015, .010], CD, mode="sub", mirror="x"), ball("eye", [.0155, .008, .0255], [.013, .012, .010], D, mirror="x"), box("mouth", [0, -.0155, .038], [.030, .0040, .024], D, mode="sub", round=.4), cyl("neck_ring", [0, 0, -.022], .025, .016, CD, axis="z", round=.4)],
              at=[.122, .292, .004], rotate=[0, 38, -14], mirror="x")
    disc = grp("ear_disc", [cyl("disc", [0, 0, 0], .0330, .026, CR, axis="z", round=.35), grp("ring", [cyl("o", [0, 0, .013], .0245, .010, CD, axis="z"), cyl("i", [0, 0, .013], .0165, .02, CD, axis="z", mode="sub")], mode="sub"), ball("boss", [0, 0, .011], [.018, .018, .014], R2)], at=[.113, .096, .026], rotate=[0, 40, 0], mirror="x")
    # stirrup spout
    st = [(x, y, zc, .0205) for x, y in [(.060, .300), (.0655, .345), (.0600, .385), (.0400, .418), (.0165, .432), (0, .434)]]
    spout = [spl("stirrup", st, R_, .004, mirror="x"), lathe("spout", [0, .485, zc], [[.0215, -.055], [.0225, -.040], [.0220, .010], [.0235, .040], [.0260, .052], [.0250, .057]], R_, ), cyl("bore", [0, .53, zc], .0165, .10, D, mode="sub"), cyl("foot_ring", [.0610, .3290, zc], .0265, .012, CR, round=.5, mirror="x")]
    spout[1]["blend"] = .004
    whole = [*foot_, *drapes, *m, *p, *lines, *hat, *sc, cat, disc, *spout]
    f = .80; whole = scaled([grp("vessel", whole, at=[0, .052, .022])], f)
    about = ("Moulded clay bottle in the shape of a man's head, slip painted red and cream. Mass: a blended portrait head (forehead, cheekbones, jaw, chin) on a short round neck, a domed cap and a cloth falling behind. Cut: sockets, eyelids, mouth line, creases, cloth folds, scroll rings, the spout's bore. "
             "Added: hooked nose, lips, rolled band, scroll discs round the cap, two small feline heads, ear discs, and a stirrup handle: a hollow arch with one spout on top. Mirror x.")
    return about, tags("vessel", ["portrait vessel", "stirrup spout bottle", "head jar", "moche pot", "face pot", "bottle"], "surface", {"Terracotta": {"material": "terracotta", "finish": ["painted", "polished"], "hollow": True}}, depicts="head"), [L("Terracotta", whole, .38)]


# ---------------------------------------------------------------- seal bowl
def bowl_seal():
    W, WI, D, D2, SH = "#8f5a34", "#a86d40", "#1d1512", "#4a2a18", "#e9e0c8"
    hull = [ball("hull", [0, .100, -.035], [.262, .216, .400], W)]
    R_ = .62; cut = lambda n, dy, m, c, **k: cyl(n, [0, .130+dy+R_, -.045], R_, 1, c, axis="x", mode=m, **k)
    hullg = grp("hull", [*hull, box("foot_flat", [0, -.5, 0], [2, 1, 2], W, mode="sub"), cut("sheer", 0, "sub", WI), cut("rim_line", -.030, "seam", D2, blend=.0045)])
    neck = [spl("neck", [(0, .085, .095, .082), (0, .125, .150, .076), (0, .180, .188, .064), (0, .222, .205, .055)], W, .03)]
    hd = [ball("cranium", [0, .232, .206], [.124, .112, .136], W), ball("muzzle", [0, .216, .264], [.080, .062, .070], W, blend=.022), ball("pad", [.0185, .211, .286], [.044, .038, .040], W, blend=.007, mirror="x"),
          ball("chin", [0, .194, .272], [.044, .026, .044], W, blend=.008), ball("socket", [.046, .243, .262], [.040, .040, .040], W, mode="sub", blend=.010, mirror="x")]
    H = Field([*neck, *hd]); za = zf(H)
    q, nn = H.hit(*view([.0425, .243, .240], 32, 10)(0, 0)); yaw = math.degrees(math.atan2(nn[0], nn[2])); tl = -math.degrees(math.asin(nn[1]))
    eye_ = grp("eye", [lens("lid", [0, 0, 0], .0225, .0170, .0105, W), ball("rim", [0, 0, .002], [.031, .028, .018], D2), ball("ball", [0, 0, .003], [.0255, .0235, .0225], D), ball("glint", [-.003, .004, .0125], [.0055, .0055, .0050], SH)], at=list(q), rotate=[tl, yaw, -8], mirror="x")
    face_ = [grp("nose", [ball("pad", [0, .2265, za(0, .2265)-.003], [.030, .020, .020], D), ball("nostril", [.0060, .2255, za(0, .2265)+.006], [.0062, .0085, .010], "#5a2a1c", mode="sub", mirror="x")]),
             spl("mouth", [(0, .2010, za(0, .2010)+.001, .010*.35+.001), (.012, .1985, za(.012, .1985)+.001, .0042), (.026, .2000, za(.026, .2000)+.001, .0042), (.036, .2070, za(.036, .2070)+.001, .0030)], D, mode="sub", mirror="x")]
    face_[1] = drape(H, "mouth", FR, [(0, .2000), (.012, .1965), (.026, .1985), (.038, .2070)], .0100, D, sink=.0032, taper=False)
    face_.append(drape(H, "lip_split", FR, [(0, .2180), (0, .2120), (0, .2030)], .0100, D, sink=.0024, mirror=None))
    for i, (x, y) in enumerate([(.014, .216), (.025, .2145), (.020, .2065), (.031, .2075)]):
        a, _ = H.hit(*FR(x, y)); face_.append(ball(f"whisker_pit{i}", list(a), [.0052, .0052, .006], D, mode="sub", mirror="x"))
    a, _ = H.hit(*view([0, .240, .200], 90)(0, 0)); face_.append(ball("ear_hole", list(a), [.012, .010, .012], D2, mode="sub", mirror="x"))
    0 and face_.append(drape(H, "brow_line", view([0, .24, .206], 35, 25), [(-.030, .022), (-.012, .032), (.010, .033), (.028, .020)], .0085, D2, sink=.0024))
    # fore flippers: forearm, a broad paddle with four toe cuts and claws
    fore = [spl("fore_limb", [(.082, .095, .060, .040), (.112, .060, .082, .034), (.128, .030, .110, .025)], W, .018, mirror="x"),
            grp("fore_flipper", [ball("paddle", [0, 0, 0], [.078, .034, .124], W), *[ball(f"toe{i}", [-.026+.0175*i, -.002, .050-.0035*(i-1.2)**2], [.022, .022, .046], W, blend=.004) for i in range(4)],
                                 *[spl(f"toe_cut{i}", [(-.0165+.0175*i, .010, .066, .0032*1.2), (-.0130+.0135*i, .0165, .036, .0045), (-.009+.009*i, .0190, .006, .0030)], D2, mode="sub") for i in range(3)],
                                 *[ball(f"claw{i}", [-.026+.0175*i, .001, .070-.0035*(i-1.2)**2], [.0085, .0085, .016], D) for i in range(4)]], at=[.140, .0135, .152], rotate=[4, 24, 0], mirror="x")]
    tail = [spl("tail_root", [(0, .100, -.190, .056), (0, .128, -.240, .042), (0, .158, -.280, .032)], W, .03),
            grp("hind_flipper", [ball("palm", [0, 0, .010], [.062, .030, .120], W), *[spl(f"ray{i}", [(-.004+.004*i, .000, .020, .0125), (-.018+.0145*i, .002, -.040, .0125), (-.036+.0265*i, .004, -.088+.006*abs(i-1.5)**1.5, .0110)], W, .010) for i in range(4)],
                                 *[spl(f"web_cut{i}", [(.002*i, .0215, .000, .0100), (-.0110+.0145*i, .0195, -.040, .0100), (-.0225+.0265*i, .0185, -.078, .0100)], D2, mode="sub") for i in range(3)]], at=[.026, .178, -.310], rotate=[24, -24, 0], mirror="x")]
    G = Field(hull); U = view([0, 0, 0], 90)
    def ov(n, zz, y, w, h, t):
        p, k = G.hit(*U(-zz, y)); ang = (-math.degrees(math.asin(k[1])), math.degrees(math.atan2(k[0], k[2])), t); v = lambda nm, f, c, **q: ovoid(nm, p, w*f, h*f, c, .10, ang, **q)
        return grp(n, [paint("pad", hull, [v("ov", 1, W)], W, .0070, edge=.002), v("line", .78, D2, mode="seam", blend=.0042), paint("disc", hull, [v("ov", .46, D)], D, .0095), paint("pupil", hull, [v("ov", .22, WI)], WI, .0125)], mirror="x")
    marks = [ov("haunch", -.135, .078, .128, .088, -10)]
    for i, (a, r) in enumerate([(.060, .0050), (.036, .0044), (.012, .0036)]):
        marks.append(drape(G, f"rib{i}", U, [(-.028+.028*i, .118), (-.040+.028*i, .092), (-.036+.028*i, .064), (-.016+.028*i, .044)], [.0050, .0065, .0065, .0050], "#5c3820", sink=.0034))
    hollow = ball("hollow", [0, .136, -.045], [.222, .210, .346], WI, mode="sub")
    studs = []
    # shell studs set in the rim
    a_, b_ = .1215, .186
    for i, t in enumerate((38, 58, 78, 98, 118, 138, 158)):
        x, zz = a_*math.sin(math.radians(t)), -.040+b_*math.cos(math.radians(t)); y = .130+R_-math.sqrt(R_**2-(zz+.045)**2)
        k = math.sqrt(max(0, 1-((y-.100)/.108)**2)); e = math.sqrt(max(0, 1-((y-.136)/.105)**2)) if y < .24 else 0
        ro = np.array([.131*k*math.sin(math.radians(t)), -.035+.200*k*math.cos(math.radians(t))]); ri = np.array([.111*e*math.sin(math.radians(t)), -.045+.173*e*math.cos(math.radians(t))]); c = (ro+ri)/2
        yy = .130+R_-math.sqrt(R_**2-(c[1]+.045)**2); studs.append(ball(f"stud{i}", [c[0], yy-.0012, c[1]], [.0145, .010, .0145], SH, mirror="x"))
    body = [hullg, *neck, *hd, *tail, *fore, *marks, hollow, *face_, eye_, box("ground", [0, .5, 0], [2, 1, 2], W, mode="intersect")]
    f = .73
    about = ("Feast dish carved from one block. Mass: a full egg-shaped hull, rim cut by a large cylinder so that it rises to both ends, blended into a thick raised neck with a round seal's head, and into a tail root. Cut: the hollow, a line under the rim, mouth, whisker pits, eye hollows, toe lines, ribs and a haunch ovoid. "
             "Added: big dark eyes, nose, fore flippers spread on the ground with claws, a pair of raised fan-shaped hind flippers, shell studs set in the rim. Mirror x.")
    return about, tags("bowl", ["seal bowl", "feast dish", "animal bowl", "carved bowl", "wooden bowl", "seal"], "surface", {"Wood": {"material": "wood", "finish": ["carved", "polished"]}, "Shell": {"material": "shell"}}, depicts="seal"), [L("Wood", scaled(body, f), .42), L("Shell", scaled(studs, f), .25)]


# ---------------------------------------------------------------- painted ocean canoe
def canoe_painted():
    W, WI, WG, K, RD, CR = "#b06f3c", "#c08450", "#8a5230", "#232323", "#a8352a", "#dcb878"
    A, B, YR, FL = 3.1, .80, .50, 13; Y0, SA, SB, XC = .95, 4.0, 1.7, -.10; YB = .85
    q = (A*A+B*B)/(2*B); t = math.radians(FL); zc = B-q/math.cos(t)
    def half(x, y):
        s = zc+(math.sqrt(q*q-x*x)+(y-YR)*math.sin(t))/math.cos(t)
        return min(s, .90*math.sqrt(1-((y-YB)/YB)**2)) if y < YB else s
    sheer = lambda x: Y0+SB*(1-math.sqrt(max(0, 1-((x-XC)/SA)**2)))
    def hull(n, d, c, fin=True, **k):
        kids = [cyl("sides", [0, YR, zc], q+d, 6, c, rotate=[FL, 0, 0], mirror="z"),
                grp("bilge", [S("cylinder", "round", [0, YB, 0], [2*YB+2*d, 11, 1.80+2*d], c, axis="x"), box("upper", [0, YB+1, 0], [11, 2, 3+2*d], c)], mode="intersect", blend=.03)]
        if fin: kids += [box("cutwater", [3.14, 1.2, 0], [1.68+2*d, 2.8, .16+2*d], c), box("stern_fin", [-3.10, 1.1, 0], [1.60+2*d, 2.6, .16+2*d], c)]
        kids += [cyl("rocker", [0, 30, 0], 30+d, 9, c, axis="z", mode="intersect")]
        if fin: kids += [cyl("bow_curve", [4.42, .55, 0], 1.10-d, 3, c, axis="z", mode="sub"), box("stern_rake", [-4.18, .60, 0], [1.4-2*d, 4, 3], c, rotate=[0, 0, 17], mode="sub")]
        return grp(n, kids, **k)
    over = lambda n, dy, c, m="sub": S("cylinder", n, [0+XC, Y0+SB+dy, 0], [2*SA, 4, 2*SB], c, axis="z", mode=m)
    top = lambda c, y=2.35: box("top", [0, y+1, 0], [12, 2, 4], c, mode="sub")
    body = grp("hull", [hull("outside", 0, W), over("sheer", 0, WI), top(WI), hull("inside", -.075, WI, fin=False, mode="sub")])
    rail = grp("gunwale", [hull("rail_out", .042, WG), hull("rail_in", -.115, WG, fin=False, mode="sub"), over("rail_low", -.125, WG, "intersect"), over("rail_top", .035, WG), top(WG, 2.385)])
    pt = lambda x, y, r: (x, y, max(.0, half(x, y)) if half(x, y) > .08 else .08, r)
    st = lambda n, pts, c: spl(n, [pt(p[0]*.89, p[1]*1.17, p[2]*1.08) for p in pts], c, mirror="z")
    clip = lambda d, c: [hull("skin", d, c, mode="intersect"), hull("hollow", -.04, c, fin=False, mode="sub"), over("under_rail", -.10, c)]
    black = [grp("rail_band", [box("all", [0, 1, 0], [9, 3, 3], K), over("band_low", -.30, K, "intersect")]),
             st("beak", [(2.42, .52, .03), (2.52, .78, .065), (2.85, .945, .080), (3.25, .97, .085), (3.60, .90, .085), (3.76, .70, .065), (3.68, .52, .025)], K), st("jaw", [(2.40, .44, .02), (2.68, .30, .055), (3.05, .27, .060), (3.36, .33, .050), (3.56, .42, .02)], K)]
    for i, x in enumerate((2.10, 1.30, .50)): black.append(st(f"feather{i}", [(x+.08, .74-.05*i, .085), (x-.06, .52-.03*i, .090), (x-.32, .37-.01*i, .070), (x-.66, .34, .015)], K))
    black += [st("tail_a", [(-2.55, .86, .05), (-3.0, 1.02, .075), (-3.45, 1.12, .07), (-3.85, 1.20, .02)], K), st("tail_b", [(-2.98, .74, .05), (-3.35, .80, .075), (-3.72, .88, .02)], K), st("tail_c", [(-2.55, .44, .03), (-2.95, .44, .07), (-3.30, .50, .06), (-3.60, .60, .02)], K),
              st("tail_root", [(-2.45, .86, .05), (-2.28, .64, .070), (-2.45, .45, .04)], K), st("wave_a", [(-1.95, .72, .085), (-1.80, .52, .085), (-1.55, .38, .06), (-1.25, .34, .015)], K), st("wave_b", [(-1.15, .70, .08), (-1.00, .50, .08), (-.75, .36, .06), (-.45, .33, .015)], K)]
    red = [st("tongue", [(2.72, .455, .015), (3.0, .465, .040), (3.28, .54, .050), (3.52, .66, .035), (3.58, .74, .015)], RD)]
    for i, x in enumerate((2.10, 1.30, .50)): red.append(st(f"red_feather{i}", [(x-.30, .60-.03*i, .015), (x-.42, .53-.02*i, .050), (x-.68, .47-.01*i, .045), (x-.95, .46, .012)], RD))
    red += [st("red_tail", [(-3.02, .895, .015), (-3.35, .955, .032), (-3.70, 1.02, .015)], RD), st("red_tail2", [(-2.95, .60, .015), (-3.25, .645, .036), (-3.62, .74, .015)], RD), st("red_wave", [(-1.55, .60, .015), (-1.40, .52, .05), (-1.12, .46, .012)], RD)]
    paints = [grp("black_paint", [grp("shapes", black), *clip(.016, K)]), grp("red_paint", [grp("shapes", red), *clip(.013, RD)])]
    def eye_(n, x, y, w, h):
        yaw = math.degrees(math.atan2(x, math.sqrt(q*q-x*x))); p = np.array([x, y, half(x, y)]); ang = (FL+(3 if y < .8 else 0), yaw, 0)
        return grp(n, [ovoid("eye_field", p, w, h, K, .05, ang), ovoid("eye_white", p, w*.76, h*.72, CR, .075, ang), ovoid("eye_iris", p+np.array([0, h*.02, 0]), w*.40, h*.48, K, .10, ang)], mirror="z")
    eyes = [eye_("bow_eye", 2.68, .825, .50, .35), eye_("tail_joint", -2.40, .765, .38, .32)]
    thw = []
    for i, x in enumerate((-1.95, -.70, .60, 1.85)):
        y = sheer(x)-.125; h = half(x, y)-.03; thw.append(grp(f"thwart{i}", [box("bar", [0, 0, 0], [.25, .10, 2*h], WG, round=.25), cyl("waist", [1.005, 0, 0], .93, .4, WG, mode="sub", mirror="x")], at=[x, y, 0]))
    about = ("Dugout ocean canoe of a cedar log. Mass: one hull solid used at several offsets (pointed plan with flaring sides, round bilge, rocker keel), with broad fins under bow and stern. Cut: the hollow, a sheer that sweeps up to a high bow and stern, a concave cutwater, raked stern. "
             "Added: a thick gunwale that follows the sheer, four thwarts. Paint as thin relief clipped by the hull: a black band under the gunwale, a bird's head at the bow, feathers along the side, a tail at the stern. Symmetry: z only, bow at +x.")
    return about, tags("canoe", ["dugout canoe", "war canoe", "ocean canoe", "painted canoe", "boat", "haida canoe"], "water", {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}}, setting=["harbour"]), [L("Wood", [body, rail, *paints, *eyes, *thw], .6)]


# ---------------------------------------------------------------- carved house screen
def screen_house():
    W, WF, WD, K, RD, CR = "#b87842", "#96592f", "#4d2a18", "#232323", "#a8352a", "#dfc08a"
    HW, H, T = 1.10, 3.10, .13; z0 = .045
    post = grp("post", [box("post", [HW-.105, H/2, 0], [.21, H, 2*T], WF, round=.05), box("post_top", [HW-.105, H-.13, 0], [1, .020, 1], WD, mode="seam", blend=.012), box("post_line", [HW-.105, 1.58, 0], [.075, 2.30, 1], WD, mode="seam", blend=.012)], mirror="x")
    beams = [box("top_beam", [0, 2.89, 0], [1.90, .19, .21], WF, round=.06), box("low_beam", [0, .27, 0], [1.90, .19, .21], WF, round=.06), box("mid_post", [0, 1.58, 0], [.15, 2.60, .19], WF, round=.06), cyl("peg", [HW-.105, 2.89, 0], .028, 2*T+.024, WD, axis="z", round=.2, mirror="x"), cyl("peg_low", [HW-.105, .27, 0], .028, 2*T+.024, WD, axis="z", round=.2, mirror="x"),
             cyl("mid_peg", [0, 2.89, 0], .024, .234, WD, axis="z", round=.2), cyl("mid_peg_low", [0, .27, 0], .024, .234, WD, axis="z", round=.2)]
    boards = grp("boards", [box("panel", [0, 1.58, 0], [1.86, 2.60, 2*z0], W), box("board_joint", [0, 1.58, -.075], [.008, 4, .1], WD, mode="sub", repeat=lin(7, 1, 1, .27, 0, 0))])
    battens = [box("batten", [0, 1.58, -.075], [1.86, .12, .075], WF, round=.12, repeat=lin(1, 2, 1, 0, 1.30, 0)), grp("batten_pegs", [cyl("bp", [0, 0, 0], .020, .09, WD, axis="z", round=.2)], at=[0, 1.58, -.080], repeat=lin(6, 2, 1, .27, 1.30, 0))]
    st = lambda n, pts, c: spl(n, [(x, y, z0+.018, r) for x, y, r in pts], c, mirror="x")
    slab = lambda h, c: box("slab", [0, 1.58, z0+h/2-.02], [1.80, 2.46, h+.04], c, mode="intersect")
    ov = lambda n, x, y, w, h, c, d, tl=0: ovoid(n, [x, y, z0], w, h, c, 2*d, (0, 0, tl), mirror="x")
    black = [st("ear", [(.50, 2.44, .040), (.47, 2.60, .048), (.55, 2.725, .050), (.68, 2.735, .050), (.79, 2.62, .050), (.78, 2.44, .040)], K), st("forehead", [(.13, 2.42, .035), (.125, 2.60, .045), (.20, 2.725, .048), (.31, 2.70, .046), (.355, 2.58, .044), (.35, 2.46, .035)], K),
             st("brow", [(.10, 2.20, .040), (.25, 2.315, .068), (.47, 2.355, .080), (.69, 2.295, .072), (.83, 2.13, .052), (.845, 1.96, .025)], K),
             st("lip", [(.05, 1.655, .045), (.33, 1.655, .048), (.60, 1.645, .050), (.785, 1.575, .052), (.805, 1.46, .050), (.70, 1.375, .046), (.45, 1.345, .045), (.05, 1.345, .045)], K),
             st("brow_low", [(.10, 1.13, .030), (.26, 1.215, .048), (.52, 1.235, .058), (.74, 1.165, .052), (.845, 1.02, .032)], K),
             st("shoulder", [(.845, .90, .025), (.80, .775, .050), (.66, .735, .055), (.48, .775, .045), (.33, .84, .020)], K), st("beak", [(.115, .98, .030), (.155, .85, .042), (.135, .71, .045), (.09, .63, .030)], K),
             st("claw0", [(.56, .60, .040), (.42, .635, .042), (.28, .60, .036), (.21, .53, .015)], K), st("claw1", [(.56, .52, .038), (.42, .53, .040), (.29, .485, .034), (.225, .415, .015)], K), st("claw2", [(.58, .45, .034), (.46, .435, .036), (.37, .395, .025)], K)]
    red = [st("ear_red", [(.63, 2.46, .030), (.63, 2.56, .050), (.63, 2.625, .045)], RD), st("forehead_red", [(.235, 2.44, .025), (.235, 2.55, .040), (.235, 2.615, .036)], RD), st("cheek", [(.845, 1.86, .020), (.75, 1.785, .050), (.58, 1.765, .048), (.40, 1.795, .035), (.345, 1.85, .015)], RD),
           st("inner_lip", [(.05, 1.50, .125), (.40, 1.50, .125), (.58, 1.50, .115), (.70, 1.49, .070)], RD), st("cheek_low", [(.84, 1.27, .012), (.62, 1.305, .022), (.40, 1.29, .012)], RD), st("beak_red", [(.24, .885, .014), (.245, .78, .032), (.22, .70, .015)], RD), st("arm_red", [(.80, .66, .018), (.72, .655, .026), (.60, .675, .016)], RD), st("foot_red", [(.10, .54, .030), (.105, .45, .036), (.13, .40, .020)], RD)]
    eyes = []
    def eye_(n, x, y, w, h, tl):
        return [ov(n+"_field", x, y, w, h, K, .036, tl), ov(n+"_wood", x, y, w*.83, h*.76, W, .044, tl), grp(n+"_lid", [almond("white", [0, 0, 0], h*.265, w*.345, .106, CR, rotate=[0, 0, 90])], at=[x, y, z0], rotate=[0, 0, tl], mirror="x"), ov(n+"_iris", x, y+h*.01, w*.29, h*.50, K, .062, tl)]
    eyes += eye_("eye", .455, 2.055, .58, .36, -4)+eye_("low_eye", .435, 1.015, .46, .27, 5)
    eyes += [ov("nostril_field", .205, 1.80, .215, .150, K, .036), ov("nostril", .205, 1.80, .115, .075, RD, .046), ov("palm", .70, .515, .27, .25, K, .036), ov("palm_wood", .70, .515, .185, .165, CR, .044), ov("palm_eye", .70, .52, .085, .080, RD, .054)]
    teeth = grp("teeth", [box("tooth", [.150+.125*i, 1.50, z0+.02], [.100, .150-(.02 if i == 3 else 0), .060], CR, round=.3) for i in range(4)], mirror="x")
    whole = [boards, *battens, grp("black_formline", [grp("lines", black), slab(.036, K)]), grp("red_formline", [grp("lines", red), slab(.026, RD)]), *eyes, teeth, *beams, post]
    about = ("House screen as a wall piece. Mass: a cedar frame of two posts, two beams tenoned into them and pegged, and a middle post; between them a panel of vertical boards held by battens behind. Joints: board joints cut in the back, seams on the posts. "
             "Carving in three levels of flat relief, one half designed and mirrored: black main formlines (brows, ears, mouth, shoulders, claws), red second lines, ovoid eyes stepped in black, wood, cream and black. Mirror x.")
    return about, tags("wall", ["house screen", "carved screen", "totem wall", "carved panel", "wall panel", "partition"], "ground", {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}},
                       sockets={"left": {"joins": "wall", "at": [-HW, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [HW, 0, 0], "dir": [1, 0, 0]}}), [L("Wood", whole, .6)]


TYPES = {"canoe_painted": "first_nations/props/vehicles", "bowl_seal": "first_nations/props/kitchen", "screen_house": "first_nations/architecture/walls",
         "mask_jade": "latin_american/props/masks", "figure_jade": "latin_american/props/statues", "vessel_portrait": "latin_american/props/ceramics"}

if __name__ == "__main__":
    memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        about, tg, layers = globals()[t]()
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        json.dump({"about": about, "tags": tg, "layers": clean(layers)}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t], TYPES[t] + "/" + t)
    json.dump(nums, open(memo, "w"))
