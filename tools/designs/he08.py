"""HE08 heroes, African: seated king, caryatid stool, kanaga, Chokwe and Guro masks, Kota reliquary figure.
Usage: python tools/designs/he08.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import he02
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he02 import front, spl, on, smooth, rod, lens, scaled, spiral
from he01 import Field, view, drape
TMP = ROOT / "_scratch/he08"; he02.TMP = TMP


def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def rh(n, a, b, d, c, **k):
    """Rhombus prism along z: half width a, half height b."""
    s = a*b/math.hypot(a, b)*2; t = math.degrees(math.atan2(a, b))
    return grp(n, [grp("p", [box("s1", [0, 0, 0], [s, 4*b+4*a, d], c)], rotate=[0, 0, t]), grp("q", [box("s2", [0, 0, 0], [s, 4*b+4*a, d], c)], rotate=[0, 0, -t], mode="intersect")], **k)
def wedge_nose(z, y0, y1, f, r0, r1, c, blend=.004):
    """Straight nose from y0 (top) to y1: two flat sides meeting in a narrow ridge. f = 1: 32 mm wide. r0, r1: how far the ridge stands out."""
    a, b = z(0, y0)+r0, z(0, y1)+r1; h = y0-y1; t = math.degrees(math.atan2(b-a, h))
    return grp("nose", [box("stock", [0, 0, 0], [.032*f, h/math.cos(math.radians(t))+.004, .052*f], c, round=.02),
                        box("side", [.0262*f, 0, .0235*f], [.04*f, 2*h, .09*f], c, rotate=[0, -28, 0], mode="sub", mirror="x")],
               at=[0, (y0+y1)/2, (a+b)/2-.026*f], rotate=[-t, 0, 0], blend=blend), b
def ear(at, s, c, cd, yaw=0, tilt=-8):
    """Human ear, s = 1: 88 mm high."""
    e = lambda *v: [q*s for q in v]
    return grp("ear", [ball("shell", [0, 0, 0], e(.054, .088, .040), c), ball("bowl", e(-.003, .006, .021), e(.036, .062, .032), cd, mode="sub", blend=.003*s),
                       ball("inner_fold", e(.004, .004, .004), e(.018, .044, .022), c, blend=.004*s), ball("tragus", e(-.016, -.006, .010), e(.016, .026, .020), c, blend=.004*s),
                       ball("lobe", e(-.006, -.038, .007), e(.028, .028, .026), c, blend=.006*s)], at=at, rotate=[0, yaw, tilt], mirror="x")


# ---------------------------------------------------------------- figures: head, hands, feet
SK, SD, SL = "#8a5633", "#2f1a0f", "#9c6740"
def head(c, d, wide=1, eyes="open", lip=1):
    """Head with its chin on y = 0, .22 high, face to +z. Returns shapes and the height function of the face."""
    m = [ball("cranium", [0, .135, -.012], [.164*wide, .180, .186], c),
         ball("jaw", [0, .070, .014], [.128*wide, .142, .146], c, blend=.03),
         ball("chin", [0, .017, .060], [.052, .040, .044], c, blend=.018),
         ball("cheek", [.040*wide, .075, .062], [.054, .046, .044], c, blend=.014, mirror="x"),
         ball("muzzle", [0, .048, .074], [.066, .046, .036], c, blend=.014),
         ball("socket", [.036*wide, .108, .094], [.062, .042, .040], c, mode="sub", blend=.007, mirror="x")]
    F = Field(m); v = view([0, 0, 0]); z = lambda x, y: float(F.hit(*v(x, y))[0][2])
    out = list(m)
    out += [spl("brow", on(z, [(.006, .123), (.022, .1335), (.042, .1365), (.062, .126), (.071, .112)], .0105, -.0055), c, .003, mirror="x")]
    ex, ey = .0365*wide, .1055; ze = z(ex, ey)
    if eyes == "open":
        e = [lens("lids", [0, 0, 0], .0275, .0175, .0145, c), lens("opening", [0, -.0025, .010], .0225, .0082, .012, d, mode="sub"),
             ball("eyeball", [0, -.001, 0], [.036, .036, .023], SL), ball("pupil", [0, -.0015, .0110], [.0135, .0135, .008], d, mode="sub")]
    else:
        e = [lens("lids", [0, 0, 0], .0275, .0170, .0165, c)]
    out += [grp("eye", e, at=[ex, ey, ze+.001], rotate=[-3, 20, 2], mirror="x")]
    if eyes != "open": out += [grp("eye_slit", [lens("slit", [0, -.0045, .012], .0250, .0036, .02, d)], at=[ex, ey, ze+.001], rotate=[-3, 20, 2], mirror="x", mode="sub")]
    n, zt = wedge_nose(z, .124, .067, .72, .002, .017, c, .003)
    out += [n, ball("nose_tip", [0, .069, zt-.008], [.021, .019, .021], c, blend=.005), ball("wing", [.0135, .0675, zt-.013], [.020, .018, .024], c, blend=.003, mirror="x"),
            ball("nostril", [.0092, .0585, zt-.008], [.009, .008, .014], d, mode="sub", mirror="x")]
    zm = z(0, .042)
    out += [lens("upper_lip", [0, .0480, zm-.003], .0265*lip, .0112, .0150, SL), lens("lower_lip", [0, .0335, zm-.003], .0240*lip, .0122, .0160, SL),
            lens("mouth", [0, .0412, zm+.009], .0225*lip, .0034, .02, d, mode="sub"), ball("philtrum", [0, .0585, zm+.010], [.009, .012, .010], c, mode="sub", blend=.003)]
    out += [ear([.080*wide, .098, -.008], .60, c, d, 25, -8)]
    return out, z
def foot(x, y, z, yaw, c, d, L_=.115):
    """Foot standing at y, ankle over (x, z), toes to +z turned `yaw` outward. Mirrored in x."""
    k = [ball("heel", [0, .018, -.012], [.046, .046, .052], c), spl("instep", [(0, .042, .002, .022), (0, .026, .034, .022), (0, .014, .062, .019)], c, .015), ball("ball_of_foot", [0, .012, .064], [.064, .030, .046], c, blend=.010)]
    for i, (tx, tz, r) in enumerate([(-.0225, .094, .0215), (-.0075, .096, .0165), (.0055, .093, .0155), (.0175, .088, .0150), (.0285, .081, .0140)]):
        k.append(ball(f"toe{i}", [tx, .010, tz], [r, r*.95, r*1.9], c, blend=.0015))
    return grp("foot", [*k, box("sole", [0, .1, .03], [.2, .2, .3], c, mode="intersect")], at=[x, y, z], rotate=[0, yaw, 0], mirror="x")


# ---------------------------------------------------------------- seated king
def statue_king():
    CL, CD, CR = "#5b2c1f", "#26120c", "#a5733f"
    zb = -.035
    trunk = [
        ball("chest", [0, .480, zb], [.205, .185, .140], SK),
        ball("belly", [0, .378, zb+.012], [.160, .190, .140], SK, blend=.035),
        ball("pelvis", [0, .300, zb], [.200, .130, .160], SK, blend=.035),
        spl("neck", [(0, .52, zb, .040), (0, .63, zb+.012, .040)], SK, .022),
        spl("shoulder_line", [(0, .556, zb-.006, .030), (.060, .546, zb-.004, .032), (.112, .522, zb, .036)], SK, .022, mirror="x"),
        ball("pectoral", [.050, .503, zb+.046], [.106, .066, .046], SK, blend=.016, mirror="x"),
        ball("shoulder_blade", [.050, .490, zb-.052], [.080, .090, .044], SK, blend=.012, mirror="x"),
    ]
    F = Field(trunk); vf, vb = view([0, 0, 0]), view([0, 0, 0], 180)
    carve = [drape(F, "spine", vb, [(0, .53), (0, .47), (0, .40), (0, .36)], .012, SK, sink=.007, blend=.006, mirror=None),
             drape(F, "midline", vf, [(0, .455), (0, .42), (0, .395)], .011, SK, sink=.004, blend=.004, mirror=None),
             ball("navel", [0, .382, zb+.083], [.018, .018, .014], SD, mode="sub", blend=.003)]
    arm = [spl("arm", [(.116, .528, zb, .036), (.137, .475, zb-.004, .037), (.150, .418, zb+.012, .029), (.136, .386, .040, .032), (.106, .362, .086, .0225)], SK, .010, mirror="x")]
    kx, ky, kz, kr = .080, .298, .104, .046
    leg = [spl("thigh", [(.054, .292, zb, .054), (.070, .300, .035, .052), (kx, ky, kz, kr)], SK, .01, mirror="x"),
           spl("shin", [(kx, ky, kz, kr), (.082, .245, .100, .037), (.081, .185, .088, .037), (.079, .115, .086, .0245)], SK, .006, mirror="x"),
           ball("kneecap", [kx, ky-.012, kz+.036], [.050, .054, .034], SK, blend=.010, mirror="x"),
           foot(.079, .070, .086, 8, SK, SD)]
    def onknee(a, r): return ky+r*math.sin(math.radians(a)), kz+r*math.cos(math.radians(a))
    hand = [ball("palm", [.088, onknee(86, .060)[0], onknee(86, .060)[1]], [.070, .032, .060], SK, blend=.012, mirror="x")]
    for i, (dx, a1) in enumerate([(-.024, 20), (-.008, 12), (.008, 14), (.024, 24)]):
        pts = [(.088+dx*q, *onknee(a, kr+w), r) for a, q, w, r in ((74, .9, .013, .0105), (48, 1.0, .015, .0105), (a1, 1.05, .011, .010))]
        hand.append(spl(f"finger{i}", pts, SK, .0012, mirror="x"))
    hand.append(spl("thumb", [(.066, *onknee(96, .062), .011), (.047, *onknee(76, .058), .0105), (.040, *onknee(52, .054), .010)], SK, .002, mirror="x"))
    # wrapper over hips and thighs, hem cut square before the knee, a woven panel falling between the shins
    wrap = grp("wrapper", [ball("hips", [0, .300, zb], [.228, .150, .190], CL), spl("sleeve", [(.052, .292, zb, .064), (.068, .299, .030, .061), (.078, .299, .10, .056)], CL, .015, mirror="x"),
                           box("lap", [0, .305, .012], [.13, .075, .10], CL, blend=.02, round=.2), box("hem", [0, .3, -.137], [.6, .6, .40], CL, mode="intersect", blend=.004)])
    panel = grp("panel", [S("cylinder", "cloth", [0, .228, .058], [.084, .220, .064], CL, round=.06), box("border", [0, .134, .083], [.3, .010, .3], CD, mode="seam", blend=.004),
                          grp("lozenges", [rh("loz", .0165, .022, .02, CD)], at=[0, .232, .090], repeat=lin(1, 4, 1, 0, .048, 0), mode="sub")])
    belt = [S("cylinder", "belt", [0, .355, zb+.008], [.196, .024, .176], CR, round=.4), S("cylinder", "belt_low", [0, .336, zb+.004], [.212, .018, .188], CR, round=.4)]
    collar = [grp("collar", [S("cylinder", "ring", [0, 0, 0], [.128-.0*i, .017, .122], CR, round=.5) if i == 0 else S("cylinder", "ring_up", [0, .016, .002], [.104, .017, .100], CR, round=.5) for i in range(2)], at=[0, .572, zb+.006], rotate=[10, 0, 0])]
    cuff = [rod(f"bracelet{i}", (.119-.012*i, .373-.007*i, .064+.016*i), (.112-.012*i, .3685-.007*i, .073+.016*i), .032-.0015*i, CR, round=.4, mirror="x") for i in range(2)]
    armlet = [rod("armlet", (.1335, .487, zb-.004), (.1385, .472, zb-.004), .0415, CR, round=.4, mirror="x")]
    hd, z = head(SK, SD, 1.02, "open", 1.08)
    crown = [S("cylinder", "band", [0, .182, -.010], [.176, .036, .190], CR, round=.18), S("cylinder", "band_line", [0, .182, -.010], [.3, .014, .3], SD, mode="seam", blend=.0035),
             lathe("spire", [0, .195, -.010], [[.072, 0], [.0745, .02], [.075, .045], [.071, .07], [.062, .095], [.048, .118], [.032, .137], [.016, .151], [0, .160]], "#7a4a2a")]
    net = grp("net", [grp(f"lean{s}", [grp("bar", [box("rib", [-.02, 0, 0], [.0065, .34, .10], SD, rotate=[0, 0, s*30])], at=[0, .275, -.010], repeat=rad(9, .070))]) for s in (1, -1)]
              + [lathe("core", [0, .195, -.010], [[.067, -.02], [.0695, .02], [.070, .045], [.066, .07], [.057, .095], [.043, .118], [.025, .137], [.009, .150], [0, .153]], SD, mode="sub"), box("over", [0, .302, 0], [.4, .200, .4], SD, mode="intersect")], mode="sub")
    horn = grp("horn", [lens("blade", [0, 0, 0], .085, .030, .036, CR), lens("scoop", [-.004, .002, .028], .056, .0185, .028, SD, mode="sub"), box("root", [.03, 0, 0], [.16, .2, .2], CR, mode="intersect")],
               at=[.074, .222, -.004], rotate=[0, 0, 77], mirror="x")
    top = grp("head", scaled([*hd, *crown, net, horn], 1.24), at=[0, .586, zb+.012])
    stool = [cyl("seat", [0, .238, zb-.014], .098, .036, CR, round=.2), S("cylinder", "stem", [0, .15, zb-.014], [.13, .17, .13], "#6a4026"),
             grp("stool_cuts", [box("cut", [0, 0, 0], [.022, .11, .03], SD, rotate=[0, 0, 45])], at=[0, .148, zb-.014], repeat=rad(10, .066), mode="sub")]
    plinth = [S("cylinder", "plinth", [0, .0375, .016], [.310, .075, .340], "#6a4026", round=.08), S("cylinder", "plinth_line", [0, .0375, .016], [.6, .036, .6], SD, mode="seam", blend=.005),
              grp("plinth_cuts", [box("tri", [0, 0, 0], [.020, .020, .4], SD, rotate=[0, 0, 45], repeat=None) if False else box("tri", [0, 0, .15], [.018, .018, .10], SD, rotate=[0, 0, 45])], at=[0, .0375, .016], repeat=lin(5, 1, 1, .036, 0, 0), mode="sub")]
    whole = [*plinth, *stool, *trunk, *carve, *leg, wrap, panel, *belt, *arm, *hand, *collar, *cuff, *armlet, top]
    about = "Carved from one log. Mass: chest, belly, pelvis and shoulders blended into a trunk; limbs as tapering tubes with muscle; large head with brow, cheek, jaw and muzzle masses. Cut: sockets, eye openings, nostrils, mouth, spine, stool lozenges, crown net. Added: wrapper with a square hem and a patterned panel, belt, collar, armlets, bracelets, three-pointed crown, turned stool, round plinth. Mirror x."
    return about, tags("statue", ["king statue", "seated figure", "royal ancestor figure", "carved figure", "african statue"], "ground", {"Wood": {"material": "lumber", "finish": ["carved"]}}, depicts="king"), \
        [L("Wood", scaled([grp("king", whole, at=[0, 0, -.016])], 1.0), .5)]


# ---------------------------------------------------------------- caryatid stool
def stool_caryatid():
    C, D, W, WD, H, CL = "#81492a", "#2a150c", "#8a5733", "#4a2915", "#3a2115", "#5e3020"
    y0, y1 = .080, .592
    def disc(n, y, h, r, scoop):
        m = 22
        k = [cyl("disc", [0, y+h/2, 0], r, h, W, round=.10),
             grp("band", [cyl("outer", [0, y+h/2, 0], r+.1, h*.56, WD), cyl("core", [0, y+h/2, 0], r-.011, h, WD, mode="sub")], mode="sub"),
             grp("zigzag", [grp("pair", [box("a", [0, 0, 0], [.0095, h*1.0, .02], "#a8743f", rotate=[0, 0, 42]), box("b", [0, 0, 0], [.0095, h*1.0, .02], "#a8743f", rotate=[0, 0, -42])], at=[0, y+h/2, 0], repeat=rad(m, r-.011)),
                            cyl("fit", [0, y+h/2, 0], r-.002, h*.60, "#a8743f", mode="intersect")])]
        if scoop: k += [ball("dish", [0, y+h+.155, 0], [.96, .34, .96], W, mode="sub"), cyl("rim_line", [0, y+h, 0], r-.022, .12, WD, mode="seam", blend=.004)]
        return grp(n, k)
    zt = -.010
    trunk = [
        ball("chest", [0, .372, zt], [.180, .150, .126], C), ball("belly", [0, .285, zt+.020], [.150, .155, .150], C, blend=.03), ball("hips", [0, .215, zt-.012], [.180, .120, .150], C, blend=.03),
        spl("neck", [(0, .39, zt, .034), (0, .46, zt+.010, .034)], C, .02),
        spl("shoulders", [(0, .414, zt-.006, .026), (.058, .410, zt-.004, .030), (.100, .400, zt, .034)], C, .02, mirror="x"),
        ball("pectoral", [.044, .388, zt+.040], [.092, .054, .042], C, blend=.015, mirror="x"),
        ball("shoulder_blade", [.045, .375, zt-.046], [.070, .080, .040], C, blend=.012, mirror="x"),
    ]
    F = Field(trunk); vb = view([0, 0, 0], 180); vf = view([0, 0, 0])
    carve = [drape(F, "spine", vb, [(0, .41), (0, .35), (0, .29), (0, .25)], .012, C, sink=.007, blend=.006, mirror=None), ball("navel", [0, .288, zt+.096], [.020, .020, .016], D, mode="sub", blend=.004)]
    # raised scar beads round the navel
    for i, (x, y) in enumerate([(.030, .318), (.044, .294), (.040, .268), (.0, .328)]):
        p = F.hit(*vf(x, y))[0]; carve.append(ball(f"scar{i}", p, [.014, .014, .012], C, **({"mirror": "x"} if x else {})))
    ex, ey = .172, .392
    arm = [spl("arm", [(.100, .400, zt, .034), (.138, .394, zt+.004, .033), (ex, ey, zt+.012, .027), (.178, .450, zt+.016, .031), (.170, .520, zt+.012, .025), (.164, .566, zt+.010, .0205)], C, .009, mirror="x"),
           ball("elbow", [ex+.012, ey-.012, zt+.006], [.040, .036, .040], C, blend=.012, mirror="x")]
    hand = [ball("palm", [.168, .582, zt+.012], [.062, .032, .066], C, blend=.012)]
    for i, a in enumerate((-42, -14, 12, 38)):
        u = (math.cos(math.radians(a+20)), math.sin(math.radians(a+20)))
        hand.append(spl(f"finger{i}", [(.168+u[0]*d, h, zt+.012+u[1]*d, r) for d, h, r in ((.016, .582, .0110), (.040, .586, .0108), (.060-.004*abs(i-1.5), .584, .010))], C, .0015))
    hand.append(spl("thumb", [(.160, .580, zt+.030, .0115), (.146, .582, zt+.052, .0108), (.134, .585, zt+.062, .010)], C, .003))
    hand = [grp("hand", hand, mirror="x", blend=.008)]
    kx, ky, kz = .122, .236, .086
    leg = [spl("thigh", [(.050, .205, zt-.01, .052), (.088, .220, .036, .050), (kx, ky, kz, .041)], C, .01, mirror="x"),
           spl("shin", [(kx, ky, kz, .041), (.120, .190, .066, .036), (.110, .140, .048, .034), (.098, .108, .044, .0235)], C, .005, mirror="x"),
           ball("kneecap", [kx+.008, ky-.008, kz+.030], [.046, .050, .032], C, blend=.010, mirror="x"), foot(.098, y0-.004, .044, 22, C, D)]
    wrap = grp("wrapper", [ball("hips", [0, .212, zt-.012], [.200, .128, .172], CL), spl("sleeve", [(.050, .205, zt-.01, .060), (.084, .219, .032, .058), (.112, .232, .070, .050)], CL, .012, mirror="x"),
                           box("waist", [0, .110, 0], [.6, .29, .6], CL, mode="intersect", blend=.004), box("hem", [.262, .23, .215], [.4, .5, .34], CL, rotate=[0, 47, 0], mode="sub", mirror="x")])
    drop = [grp("front_panel", [box("cloth", [0, .186, .074], [.112, .142, .026], CL, round=.35), box("fold", [.030, .17, .088], [.003, .3, .1], WD, mode="seam", blend=.004, mirror="x"), box("border", [0, .134, .086], [.3, .010, .2], WD, mode="seam", blend=.004),
                                grp("loz", [rh("d", .017, .017, .02, WD)], at=[0, .198, .088], repeat=lin(1, 2, 1, 0, .042, 0), mode="sub")])]
    belt = [S("cylinder", "belt", [0, .248, zt+.010], [.186, .020, .178], H, round=.4)]
    neckring = [grp("neckring", [S("cylinder", "ring", [0, 0, 0], [.096, .016, .092], H, round=.5)], at=[0, .432, zt+.006], rotate=[8, 0, 0])]
    hd, z = head(C, D, .98, "shut", 1)
    # hair: a cap behind a high hairline, combed in rows, with a four-lobed knot at the back
    cap = grp("hair", [ball("cap", [0, .136, -.014], [.176, .194, .200], H), S("cylinder", "hairline", [0, .100, .1], [.142, .32, .168], H, axis="z", mode="sub"), ball("ear_gap", [.084, .092, .0], [.08, .09, .08], H, mode="sub", mirror="x"),
                       box("nape", [0, .155, 0], [.4, .21, .4], H, mode="intersect")] + [cyl(f"row{i}", [0, .10, -.01], .092+.017*i, .5, C, axis="z", mode="seam", blend=.0035) for i in range(0)]
              + [box("comb", [.0+.024*i, .15, 0], [.004, .4, .5], C, mode="seam", blend=.0035, **({"mirror": "x"} if i else {})) for i in range(4)])
    knot = grp("knot", [ball("lobe", [.026, .026, 0], [.054, .054, .054], H, mirror="x"), ball("lobe_low", [.026, -.022, 0], [.054, .054, .054], H, mirror="x"), ball("pin", [0, .002, -.022], [.024, .024, .02], "#a8743f")], at=[0, .125, -.112])
    top = grp("head", scaled([*hd, cap, knot], .86), at=[0, .400, zt+.020])
    pad = [S("cylinder", "head_pad", [0, .588, zt+.004], [.10, .032, .10], H, round=.3)]
    whole = [disc("base", 0, y0, .200, False), *trunk, *carve, *leg, wrap, *drop, *belt, *arm, *hand, *neckring, top, *pad, disc("seat", y1, .098, .232, True)]
    about = "Carved from one block. Mass: two thick turned discs joined by a crouching figure: trunk of blended chest, belly and hips, limbs as tapering tubes, large head bearing the seat through a head pad. Cut: dished seat, recessed rim band with a crossing zigzag left standing, sockets, eye slits, mouth, spine. Added: wrapper with hem and front panel, belt, hair cap and four-lobed knot, flat hands under the seat. Mirror x; rim pattern is one pair repeated round."
    return about, tags("stool", ["caryatid stool", "luba stool", "figure stool", "royal seat", "african stool"], "ground", {"Wood": {"material": "lumber", "finish": ["carved"]}}, depicts="kneeling_bearer"), [L("Wood", whole, .5)]


# ---------------------------------------------------------------- kanaga
def mask_kanaga():
    W, WL, D, B, C = "#8d5a34", "#a8703f", "#2c1a10", "#3b2a20", "#dccba6"
    zf = .045      # floor of the sunk cheeks
    shell = [S("cylinder", "head", [0, .30, -.03], [.330, .56, .300], W),
             box("front_plane", [0, .3, .265], [.6, .8, .33], W, mode="sub"),
             box("taper", [.262, .10, 0], [.20, .9, .8], W, rotate=[0, 0, -5], mode="sub", mirror="x"),
             box("chin_cut", [.115, -.020, 0], [.30, .11, .8], W, rotate=[0, 0, 20], mode="sub", mirror="x")]
    dome = [S("sphere", "dome", [0, .575, -.030], [.326, .30, .296], B)]
    dome += [box("dome_rib", [.036+.040*i, .70, 0], [.002, .25, .6], D, mode="seam", blend=.007, mirror="x") for i in range(3)]
    cheeks = [box("cheek", [.078, .335, zf+.15], [.100, .300, .30], W, mode="sub", mirror="x", round=.02),
              box("cheek_floor_low", [.078, .19, .145], [.100, .09, .12], W, rotate=[45, 0, 0], mode="sub", mirror="x"),
              ball("temple", [.150, .16, .14], [.10, .22, .12], W, mode="sub", blend=.006, mirror="x")]
    eye = [box("eye_rim", [.078, .405, zf], [.082, .076, .030], WL, mirror="x", round=.1), box("eye_hole", [.078, .405, 0], [.050, .044, .5], D, mode="sub", mirror="x")]
    nose = grp("nose", [box("stock", [0, 0, 0], [.092, .275, .120], WL, round=.02), box("side", [.0545, .02, .030], [.060, .5, .30], WL, rotate=[0, -14, 7], mode="sub", mirror="x"),
                        box("under", [0, -.160, .06], [.3, .06, .2], WL, rotate=[18, 0, 0], mode="sub"), ball("nostril", [.020, -.128, .040], [.018, .022, .030], D, mode="sub", mirror="x")], at=[0, .350, .098], rotate=[-9, 0, 0])
    band = grp("brow", [S("cylinder", "band", [0, .515, -.03], [.362, .092, .336], WL, round=.06), S("cylinder", "inner", [0, .515, -.03], [.30, .2, .27], WL, mode="sub"),
                        box("groove", [0, .515, 0], [.8, .060, .8], D, mode="seam", blend=.005),
                        grp("notches", [box("n", [0, 0, .1], [.026, .026, .5], D, rotate=[0, 0, 45])], at=[0, .515, .15], repeat=lin(5, 1, 1, .054, 0, 0), mode="seam", blend=.006)])
    crest = grp("crest", [S("cylinder", "fin", [0, .565, -.020], [.42, .040, .385], WL, axis="x", round=.06), box("above", [0, .67, .0], [.2, .40, .6], WL, mode="intersect"),
                          box("nose_run", [0, .50, .162], [.040, .10, .050], WL, round=.1), cyl("peg", [0, .515, .190], .011, .02, D, axis="z", round=.3)])
    z = lambda x, y: .100
    mouth = [ball("mouth_mass", [0, .152, .080], [.190, .115, .120], W, blend=.012), lens("upper_lip", [0, .166, .118], .082, .029, .044, WL), lens("lower_lip", [0, .130, .116], .074, .029, .042, WL),
             lens("mouth", [0, .148, .150], .062, .0135, .060, D, mode="sub"), ball("cupid", [0, .193, .165], [.034, .024, .06], W, mode="sub", blend=.004)]
    chin = grp("beard", [rh("wedge", .088, .066, .11, WL), box("ridge_side", [.060, 0, .085], [.16, .3, .08], WL, rotate=[0, 24, 0], mode="sub", mirror="x")], at=[0, .066, .085])
    # ear boards with sunk triangles
    wing = grp("wing", [box("board", [.198, .365, -.050], [.105, .345, .046], W, round=.05), box("edge", [.207, .365, -.05], [.066, .300, .2], D, mode="seam", blend=.005),
                        grp("tri", [rh("t", .029, .038, .06, D)], at=[.207, .365, -.022], repeat=lin(1, 3, 1, 0, .096, 0), mode="sub"),
                        grp("tri_b", [rh("t", .029, .038, .06, D)], at=[.207, .365, -.078], repeat=lin(1, 3, 1, 0, .096, 0), mode="sub"),
                        grp("boss", [rh("b", .016, .024, .052, WL)], at=[.207, .365, -.05], repeat=lin(1, 3, 1, 0, .096, 0))], mirror="x")
    hollow = [S("sphere", "hollow", [0, .38, -.10], [.262, .66, .235], D, mode="sub"), box("back", [0, .7, .335], [2, 2, .90], W, mode="intersect")]
    head_ = [grp("face", scaled([grp("head", [*shell, *dome, *cheeks, *eye, nose, *mouth, chin, band, *hollow]), crest, wing], 1.18))]
    # the cross: post, two bars halved into it, upper arms up, lower arms down
    t, zc = .046, -.050; yl, yu, xa = .990, 1.165, .285
    plank = lambda n, at, s, **k: box(n, at, s, W, round=.06, **k)
    cross = [plank("post", [0, 1.03, zc], [.092, .64, t+.014]), plank("bar_low", [0, yl, zc], [2*xa+.09, .080, t]), plank("bar_high", [0, yu, zc], [2*xa+.09, .080, t]),
             plank("arm_down", [xa, yl-.065, zc], [.088, .220, t+.010], mirror="x"), plank("arm_up", [xa, yu+.065, zc], [.088, .220, t+.010], mirror="x"),
             box("post_line", [0, 1.0, zc], [.060, .80, .4], D, mode="seam", blend=.0)]
    paint = [box("white_low", [.163, yl, zc], [.110, .046, t+.012], C, round=.1, mirror="x"), box("white_high", [.163, yu, zc], [.110, .046, t+.012], C, round=.1, mirror="x"),
             grp("top_tri", [rh("t", .030, .044, t+.026, C)], at=[0, 1.292, zc]), rh("mid", .026, .040, t+.026, C, at=[0, (yl+yu)/2, zc]),
             grp("arm_marks", [rh("m", .024, .036, t+.022, C)], at=[xa, yu+.122, zc], mirror="x"), grp("arm_marks_low", [rh("m", .024, .036, t+.022, C)], at=[xa, yl-.122, zc], mirror="x")]
    paint = paint
    def lash(n, x, y, w, h, d, **k):
        a = math.degrees(math.atan2(w, h)); l = math.hypot(w, h)
        kids = []
        for s in (1, -1):
            kids.append(grp(f"turn{s}", [box("loop", [0, 0, 0], [.022, l, d+.026], "#b0905c", round=.5), box("inside", [0, 0, 0], [.1, l-.03, d-.006], "#b0905c", mode="sub"), box("strands", [0, 0, 0], [.0025, l*2, .3], "#6d5430", mode="seam", blend=.0035)], rotate=[0, 0, s*a]))
        return grp(n, kids, at=[x, y, zc], **k)
    ropes = [lash("lash_low", 0, yl, .108, .100, t+.014), lash("lash_high", 0, yu, .108, .100, t+.014), lash("lash_arm_low", xa, yl, .104, .098, t+.010, mirror="x"), lash("lash_arm_high", xa, yu, .104, .098, t+.010, mirror="x")]
    about = "Mass: an upright half-drum head under a dome, with a flat face plane. Cut: two deep sunk cheeks that leave the nose wall and the frame, square eye holes right through, mouth, chin bevels, hollow back. Added: ringed brow band, sagittal crest, wedge nose, two sharp lips, beard wedge, ear boards with sunk lozenges, and the kanaga cross: a post with two bars halved into it, upper arm boards rising, lower ones hanging, lashed with cord. Painted white marks as thin relief. Mirror x."
    return about, tags("mask", ["kanaga mask", "dogon mask", "dance mask", "tribal mask", "cross mask"], "wall", {"Wood": {"material": "lumber", "finish": ["carved", "painted"]}, "Rope": {"material": "rope"}}, depicts="bird_spirit"), \
        [L("Wood", [*cross, *head_, *paint], .65), L("Rope", ropes, .9)]


# ---------------------------------------------------------------- Chokwe
def mask_chokwe():
    F, FD, H, HL, FL = "#a4602f", "#2a130a", "#3f3029", "#6b574a", "#bb7740"
    mass = [ball("forehead", [0, .285, .010], [.268, .270, .212], F), ball("jaw", [0, .182, .012], [.228, .364, .186], F, blend=.045), ball("chin", [0, .032, .070], [.072, .056, .060], F, blend=.035),
            ball("cheekbone", [.066, .184, .080], [.090, .070, .062], F, blend=.028, mirror="x"),
            ball("mouth_mass", [0, .096, .086], [.118, .078, .054], F, blend=.028),
            ball("socket", [.060, .240, .138], [.112, .086, .072], F, mode="sub", blend=.008, mirror="x"),
            ball("cheek_hollow", [.078, .118, .108], [.060, .076, .034], F, mode="sub", blend=.022, mirror="x")]
    z = front(mass)
    nose, zt = wedge_nose(z, .272, .152, 1.18, .003, .030, F, .005)
    parts = [nose, ball("tip", [0, .155, zt-.013], [.032, .028, .032], F, blend=.007), ball("wing", [.0225, .153, zt-.022], [.034, .030, .040], F, blend=.004, mirror="x"),
             ball("nostril", [.0155, .1385, zt-.012], [.0155, .012, .024], FD, mode="sub", mirror="x"), ball("philtrum", [0, .130, z(0, .128)+.004], [.014, .026, .016], F, mode="sub", blend=.005)]
    ze = z(.060, .236, 1)
    parts += [grp("eye", [lens("lid", [0, 0, 0], .0440, .0265, .0250, FL)], at=[.060, .236, ze-.001], rotate=[2, 17, 3], mirror="x"), grp("eye_slit", [lens("slit", [0, -.0060, .016], .0385, .0056, .035, FD)], at=[.060, .236, ze-.001], rotate=[2, 17, 3], mirror="x", mode="sub")]
    arch = smooth([(.0085, .262), (.030, .288), (.060, .297), (.092, .286), (.116, .254)], 2)
    parts += [spl("brow", on(z, arch, .011, -.0035), F, .002, mirror="x"), spl("brow_line", on(z, [(x*1.0+.001, y+.0150) for x, y in arch][:-1], .010, .0066), "#5f3118", mode="sub", mirror="x")]
    zm = z(0, .096)
    parts += [lens("upper", [0, .1075, zm-.007], .055, .0205, .0300, FL), lens("lower", [0, .0800, zm-.008], .049, .0215, .0315, FL), ball("cupid", [0, .133, zm+.022], [.024, .026, .09], F, mode="sub", blend=.004),
              lens("mouth", [0, .0945, zm+.014], .044, .0085, .040, FD, mode="sub")]
    # scars: cruciform on the brow, rosettes at the temples, coils on the cheeks, arcs on the chin
    skin = lambda c, e: ball("skin", [0, .285, .010], [.268+e, .270+e, .212+e], c, mode="intersect")
    star = grp("star", [grp("lines", [box("v", [0, 0, 0], [.0105, .058, .3], FL), box("h", [0, 0, 0], [.058, .0105, .3], FL), rh("core", .0155, .0155, .3, FL),
                                      grp("ends", [rh("e", .0105, .0105, .3, FL)], repeat=rad(4, .027, "z")), grp("diag", [cyl("d", [0, 0, 0], .0055, .3, FL, axis="z")], rotate=[0, 0, 45], repeat=None) if False else
                                      box("dots", [.0165, .0165, 0], [.0095, .0095, .3], FL, mirror="x"), box("dots_low", [.0165, -.0165, 0], [.0095, .0095, .3], FL, mirror="x"), cyl("eye", [0, 0, 0], .0045, .4, FD, axis="z", mode="sub"),
                                      box("front", [0, 0, .15], [.2, .2, .3], FL, mode="intersect")], at=[0, .3435, 0]), skin(FL, .012)])
    parts += [star]
    xr, yr = .076, .334
    parts += [grp("rosette", [ball("petal", [0, 0, 0], [.0125, .0125, .009], FL, repeat=rad(6, .0105, "z")), ball("mid", [0, 0, 0], [.011, .011, .011], FL)], at=[xr, yr, z(xr, yr)], rotate=[-22, 36, 0], mirror="x")]
    parts += [spl("coil", on(z, spiral(.0675, .158, .0245, .003, 1.35, 60, -1, 9), .0100, -.0052), FL, mirror="x")]
    parts += [cyl(f"chin_arc{i}", [0, .012, .2], .016+.013*i, .4, FD, axis="z", mode="seam", blend=.0035) for i in range(3)]
    # hair cap: concentric lozenges sunk to one depth
    cs = [.294, .330, .238]; cc = [0, .291, -.004]
    def loz(n, az, el, s, **k):
        rings = []
        for i, a in enumerate((s, s*.62, s*.26)):
            rings += [box(f"o{i}", [0, 0, .1], [a, a, .4], H, rotate=[0, 0, 45], mode="add" if i == 0 else "add"), box(f"i{i}", [0, 0, .1], [a-.017, a-.017, .5], H, rotate=[0, 0, 45], mode="sub")] if a > .02 else [box(f"o{i}", [0, 0, .1], [a, a, .4], H, rotate=[0, 0, 45])]
        return grp(n, rings, at=[0, .29, 0], rotate=[-el, az, 0], **k)
    grooves = grp("grooves", [loz("l0", 0, 56, .090), loz("l1", 50, 44, .080, mirror="x"), loz("l2", 95, 32, .084, mirror="x"), loz("l3", 139, 34, .084, mirror="x"), loz("l4", 180, 42, .086), loz("l5", 0, 90, .066),
                              ball("core", cc, [v-.013 for v in cs], HL, mode="sub")], mode="sub")
    hair = grp("hair", [ball("cap", cc, cs, H), grooves, S("cylinder", "hairline", [0, .215, .22], [.250, .44, .334], H, axis="z", mode="sub"), box("low", [0, .355, 0], [.6, .27, .6], H, mode="intersect"),
                        ball("ear_gap", [.150, .215, 0], [.07, .13, .2], H, mode="sub", mirror="x")])
    edge = [(0, .374), (.040, .3775), (.080, .356), (.108, .317), (.1195, .272)]
    ridge = spl("hairline_roll", on(z, edge, .010, -.002), HL, mirror="x")
    whole = [*mass, *parts, hair, ridge, ear([.138, .212, .012], 1.12, F, FD, 18, -6),
             ball("hollow", [0, .225, -.03], [.200, .360, .165], FD, mode="sub"), box("back", [0, .25, .455], [1, 1, 1], F, mode="intersect")]
    about = "Mass: broad domed forehead blended into a jaw that narrows to a small chin, cheekbones and a mouth mass. Cut: wide round sockets, cheek hollows, eye slits, parted mouth, nostrils, hollow back. Added: heavy lids, double arched brows, wedge nose with wings, sharp lips, ears, raised scars (cruciform, rosettes, cheek coils), hair cap with concentric lozenges sunk to one even depth behind a rolled hairline. Mirror x."
    return about, tags("mask", ["chokwe mask", "pwo mask", "scarified mask", "face mask", "tribal mask"], "wall", {"Wood": {"material": "lumber", "finish": ["carved", "polished"]}}, depicts="woman_face"), [L("Wood", whole, .4)]


# ---------------------------------------------------------------- Guro
def mask_guro():
    F, FD, H, HN, RD = "#8a5c3c", "#1d0f0a", "#3a2a22", "#665044", "#a8603c"
    mass = [ball("forehead", [0, .286, .006], [.206, .200, .172], F), ball("jaw", [0, .186, .010], [.176, .372, .154], F, blend=.04), ball("chin", [0, .026, .060], [.044, .050, .046], F, blend=.028),
            box("jaw_plane", [.0985, .055, 0], [.10, .26, .4], F, rotate=[0, 0, -26], mode="sub", blend=.014, mirror="x"),
            ball("cheekbone", [.050, .186, .064], [.062, .056, .046], F, blend=.020, mirror="x"),
            ball("mouth_mass", [0, .092, .072], [.066, .064, .050], F, blend=.018),
            ball("socket", [.045, .232, .110], [.082, .060, .056], F, mode="sub", blend=.006, mirror="x"),
            ball("cheek_hollow", [.056, .120, .088], [.044, .092, .034], F, mode="sub", blend=.016, mirror="x")]
    z = front(mass)
    nose, zt = wedge_nose(z, .262, .142, .84, .003, .026, F, .004)
    parts = [nose, ball("tip", [0, .1445, zt-.010], [.021, .020, .022], F, blend=.005), ball("wing", [.0145, .143, zt-.017], [.022, .020, .030], F, blend=.003, mirror="x"),
             ball("nostril", [.0100, .1335, zt-.009], [.0105, .009, .018], FD, mode="sub", mirror="x")]
    ze = z(.046, .230, 1)
    parts += [grp("eye", [lens("lid", [0, 0, 0], .0355, .0175, .0190, F)], at=[.046, .230, ze-.001], rotate=[0, 20, 9], mirror="x"), grp("eye_slit", [lens("slit", [0, -.0020, .012], .0310, .0052, .03, FD)], at=[.046, .230, ze-.001], rotate=[0, 20, 9], mirror="x", mode="sub")]
    arch = smooth([(.006, .250), (.022, .277), (.048, .288), (.074, .276), (.092, .246)], 2)
    parts += [spl("brow", on(z, arch, .0100, -.0025), F, .001, mirror="x"), spl("brow_two", on(z, [(x+.004, y+.0165) for x, y in arch][:-1], .0100, -.0045), F, mirror="x")]
    zm = z(0, .092)
    parts += [lens("upper", [0, .1030, zm-.004], .0350, .0150, .0230, RD), lens("lower", [0, .0800, zm-.004], .0310, .0160, .0240, RD), lens("mouth", [0, .0920, zm+.010], .0285, .0088, .034, FD, mode="sub"),
              box("teeth", [0, .0945, zm+.004], [.034, .0075, .012], "#d9ccb0"), ball("cupid", [0, .1220, zm+.018], [.016, .018, .07], F, mode="sub", blend=.003)]
    xs, ys = 0, .325
    parts += [grp("flower", [grp("petals", [almond("petal", [0, 0, 0], .0058, .0115, .016, RD)], repeat=rad(8, .0135, "z")), ball("eye", [0, 0, .003], [.013, .013, .013], RD)], at=[0, ys, z(0, ys)+.001], rotate=[-24, 0, 0])]
    # tattoo bars on the cheeks
    for i in range(3):
        a, b = (.050+.011*i, .163-.004*i), (.058+.009*i, .132-.002*i)
        parts.append(rod(f"scar{i}", (*a, z(*a)-.0015), (*b, z(*b)-.0015), .0045, RD, mirror="x"))
    # hair with a toothed edge
    hc, hs = [0, .290, -.004], [.224, .222, .188]
    hair = grp("hair", [ball("cap", hc, hs, H), S("cylinder", "hairline", [0, .205, .2], [.196, .40, .302], H, axis="z", mode="sub"), box("low", [0, .35, 0], [.6, .24, .6], H, mode="intersect")]
               + [cyl(f"comb{i}", [0, .205, .1], .170+.016*i, .6, HN, axis="z", mode="seam", blend=.0038) for i in range(3)])
    edge = smooth([(0, .361), (.034, .353), (.066, .327), (.087, .290), (.094, .255)], 2)
    fringe = [spl("hair_edge", on(z, edge, .010, -.001), H, mirror="x")]
    for i, (x, y) in enumerate(edge[1:-1]):
        a = math.degrees(math.atan2(y-.24, x)); fringe.append(box(f"tooth{i}", [x*.93, .24+(y-.24)*.925, z(x*.93, .24+(y-.24)*.925)], [.0125, .0125, .012], H, rotate=[0, x*400, a+45], mirror="x"))
    hp = [(.046, .372, -.014, .031), (.080, .422, -.018, .031), (.108, .482, -.016, .0265), (.110, .545, -.006, .020), (.088, .600, .008, .0135), (.066, .630, .018, .010)]
    P = smooth(hp, 6); horns = [spl("horn", hp, HN, .004, mirror="x")]
    for i, k in enumerate((3, 7, 11, 15, 19, 22)):
        a, b = P[k], P[k+1]; l = math.dist(a[:3], b[:3]); u = [(q-p)/l for p, q in zip(a[:3], b[:3])]; h = .0062-.0004*i
        horns.append(rod(f"ring{i}", [p-h*v for p, v in zip(a, u)], [p+h*v for p, v in zip(a, u)], a[3]+.0042, H, round=.5, mirror="x"))
    crest = grp("crest", [lens("fin", [0, 0, 0], .072, .0215, .046, HN), lens("line", [0, 0, .02], .050, .0085, .1, FD, mode="seam", blend=.004)], at=[0, .392, .030], rotate=[0, 0, 90])
    beast = grp("beast_ear", [lens("leaf", [0, 0, 0], .046, .0200, .020, F), lens("scoop", [.002, 0, .016], .036, .0125, .020, FD, mode="sub")], at=[.112, .345, -.004], rotate=[0, 18, 62], mirror="x")
    whole = [*mass, *parts, hair, *fringe, crest, *horns, beast, ear([.098, .212, .000], .66, F, FD, 20, -6),
             ball("hollow", [0, .215, -.030], [.136, .330, .140], FD, mode="sub"), box("back", [0, .25, .448], [1, 1.2, 1], F, mode="intersect")]
    about = "Mass: slim oval face, high domed brow blended into a jaw cut by two flat planes to a small chin. Cut: sockets, cheek hollows, slanted eye slits, small open mouth with teeth, nostrils, hollow back. Added: double high-arched brows, thin wedge nose, flower scar and cheek bars, dark hair cap with a toothed edge, leaf-shaped crest, animal ears above human ones, two lyre-curved horns with raised rings. Mirror x."
    return about, tags("mask", ["guro mask", "horned mask", "antelope mask", "zamble mask", "tribal mask"], "wall", {"Wood": {"material": "lumber", "finish": ["carved", "painted"]}}, depicts="horned_spirit"), [L("Wood", whole, .4)]


# ---------------------------------------------------------------- Kota
def reliquary_kota():
    B, BL, BD, CU, W, WD = "#b08d3f", "#c7a451", "#5d4517", "#a85a36", "#5d3a24", "#2f1b10"
    zp, t = -.012, .026
    disc = lambda n, y, r, d, c, **k: cyl(n, [0, y, zp], r, d, c, axis="z", **k)
    def lune(n, y0, R0, y1, R1, d, c, **k): return grp(n, [disc("outer", y0, R0, d, c, round=.08), disc("under", y1, R1, 1, c, mode="sub")], **k)
    yo, Ro, yi, Ri = .535, .220, .25, .355
    crescent = [lune("crescent", yo, Ro, yi, Ri, t, B),
                grp("rim", [lune("frame", yo, Ro, yi, Ri, t+.012, BL), lune("field", yo, Ro-.0125, yi, Ri+.0125, 1, BL, mode="sub")]),
                grp("beads", [ball("bead", [0, yo, zp+t/2], [.0105, .0105, .010], BL, repeat=rad(56, Ro-.0225, "z")), disc("keep", yi, Ri+.020, 1, BL, mode="sub"), box("up", [0, .75, 0], [1, .42, 1], BL, mode="intersect")]),
                grp("ribs", [box("rib_in", [.040, .665, zp], [.0125, .3, t+.010], BL, rotate=[0, 0, -13], mirror="x"), box("rib_out", [.112, .640, zp], [.0125, .3, t+.010], BL, rotate=[0, 0, -34], mirror="x"),
                             disc("in_rim", yo, Ro-.004, 1, BL, mode="intersect"), disc("in_under", yi, Ri+.004, 1, BL, mode="sub")]),
                grp("bosses", [rh("b0", .015, .026, t+.012, BL, at=[0, .685, zp]), rh("b1", .013, .022, t+.012, BL, at=[.084, .660, zp], rotate=[0, 0, -26], mirror="x"), rh("b2", .010, .016, t+.012, BL, at=[.150, .605, zp], rotate=[0, 0, -50], mirror="x")])]
    # side wings: concentric with the crescent's under edge, so the gap is even
    def wing(n, g, d, c, **k): return grp(n, [box("w", [.118, .490, zp], [.180-2*g, .250-2*g, d], c, round=.04), S("cylinder", "outer_curve", [.060, .365, zp], [.296-2*g, 1, .43-2*g], c, axis="z", mode="intersect"),
                                                 disc("arc", yi, .328-g, 1, c, mode="intersect")], **k)
    wings = grp("wings", [wing("plate", 0, t, B), grp("wframe", [wing("wo", 0, t+.012, BL), wing("wi", .0125, 1, BL, mode="sub")]),
                          grp("wbars", [box("wbar", [.13, .450, zp], [.30, .0115, t+.010], BL, rotate=[0, 0, 38]), box("wbar2", [.13, .450, zp], [.30, .0115, t+.010], BL, rotate=[0, 0, -38]), wing("fit", .004, 1, BL, mode="intersect")]),
                          rh("wboss", .020, .020, t+.016, BL, at=[.13, .450, zp]),
                          grp("wing_beads", [ball("bead", [0, 0, 0], [.0115, .0115, .010], BL)], at=[.140, .388, zp+t/2], repeat=lin(5, 1, 1, .0195, 0, 0))], mirror="x")
    drops = grp("drop", [cyl("eye", [0, .008, 0], .0085, .040, BL, round=.3), lathe("bell", [0, -.034, 0], [[0, -.018], [.010, -.0175], [.0175, -.012], [.019, -.004], [.0165, .006], [.0115, .016], [.0085, .024]], B),
                         cyl("collar", [0, -.012, 0], .0125, .007, BL, round=.4), ball("tip", [0, -.055, 0], [.013, .014, .013], BL)], at=[.170, .344, zp], mirror="x")
    mass = [ball("brow_dome", [0, .502, .012], [.188, .204, .146], B), ball("jaw", [0, .428, .016], [.150, .296, .126], B, blend=.03),
            ball("socket", [.043, .464, .096], [.082, .056, .050], B, mode="sub", blend=.003, mirror="x"), ball("cheek_hollow", [.053, .388, .088], [.056, .092, .036], B, mode="sub", blend=.010, mirror="x")]
    z = front(mass)
    nose, zt = wedge_nose(z, .488, .388, .92, .004, .026, BL, .002)
    ze = z(.043, .460, 1); zm = z(0, .344)
    face = [*mass, nose, ball("wing", [.0150, .3905, zt-.017], [.023, .020, .028], BL, blend=.002, mirror="x"),
            spl("brow", on(z, smooth([(.004, .484), (.022, .501), (.045, .506), (.070, .491), (.083, .468)], 1), .0115, -.002), BL, mirror="x"),
            grp("eye", [lens("lid", [0, 0, 0], .0340, .0190, .0195, BL)], at=[.043, .460, ze], rotate=[0, 20, 2], mirror="x"), grp("eye_slit", [lens("slit", [0, -.002, .012], .0305, .0050, .03, BD)], at=[.043, .460, ze], rotate=[0, 20, 2], mirror="x", mode="sub"),
            lens("upper", [0, .3525, zm-.003], .0280, .0115, .0170, BL), lens("lower", [0, .3350, zm-.003], .0250, .0120, .0175, BL), lens("mouth", [0, .3438, zm+.010], .0240, .0040, .024, BD, mode="sub")]
    neck = [cyl("neck", [0, .295, 0], .0260, .12, B), cyl("coil", [0, .294, 0], .0320, .0135, BL, round=.5, repeat=lin(1, 5, 1, 0, .0155, 0))]
    # median and cheek strips of copper, clipped to the face
    big = lambda c: grp("skin", [ball("a", [0, .502, .012], [.194, .210, .152], c), ball("b", [0, .428, .016], [.156, .302, .132], c, blend=.03)], mode="intersect")
    strips = [grp("strips", [grp("lines", [box("median", [0, .560, .1], [.0190, .110, .2], CU), box("tear", [.0400, .398, .1], [.0110, .076, .2], CU, rotate=[0, 0, 10], mirror="x"), box("tear_out", [.0590, .408, .1], [.0110, .070, .2], CU, rotate=[0, 0, 13], mirror="x")]), big(CU)])]
    ylo = .158; a, b = .106, .100
    frame = lambda g, d, c, **k: grp("lozenge", [rh("o", a+g, b+g, d, c), rh("i", .060-g, .056-g, 1, c, mode="sub")], at=[0, ylo, 0], **k)
    sheath = grp("sheath", [frame(.0065, .060, B), box("upper", [0, ylo+.103, 0], [.4, .2, .4], B, mode="intersect"),
                            grp("studs", [ball("stud", [0, 0, .030], [.0135, .0135, .010], BL, mirror=None) if False else ball("stud", [0, 0, .030], [.0135, .0135, .010], BL)], at=[.0425, ylo+.0385, 0], rotate=[0, 0, -43.3], repeat=None) if False else
                            grp("stud_row", [grp("row", [ball("stud", [0, 0, .030], [.0135, .0135, .011], BL)], repeat=lin(5, 1, 1, .0195, 0, 0))], at=[.0435, ylo+.0375, 0], rotate=[0, 0, -43.3], mirror="x")])
    wood = [frame(0, .048, W), frame(-.013, .2, WD, mode="seam", blend=.004),
            grp("foot", [box("block", [0, .0375, 0], [.128, .075, .100], W, round=.06), cyl("waist", [.091, .056, 0], .040, .4, W, axis="z", mode="sub", mirror="x"), box("foot_line", [0, .012, 0], [.3, .020, .3], WD, mode="seam", blend=.004)]),
            cyl("peg", [0, .27, 0], .015, .10, W)]
    about = "Mass: a wooden stand (open lozenge on a waisted foot) under a convex oval head in sheet brass. Cut: the crescent and side wings are plates clipped by arcs that share a centre, so the gap between them is even; sockets, cheek hollows, eye and mouth slits; lozenge opening. Repeats: repousse beads along the arcs, neck coils, studs. Added: raised rims, ribs and bosses, wedge nose, brow ridge, lids, copper strips on brow and cheeks, two hanging bells, sheathing on the upper arms. Mirror x."
    return about, tags("statue", ["reliquary", "kota reliquary", "guardian figure", "brass figure", "ancestor figure"], "ground",
                       {"Wood": {"material": "lumber"}, "Brass": {"material": "brass", "hollow": True}, "Copper": {"material": "copper", "hollow": True}}, depicts="guardian"), \
        [L("Wood", wood, .7), L("Brass", [grp("figure", [*crescent, wings, drops, grp("face", face)], at=[0, .032, 0]), *neck, sheath], .32, .85), L("Copper", [grp("copper", strips, at=[0, .032, 0])], .35, .85)]


TYPES = {"statue_king": "statues", "stool_caryatid": "furniture", "mask_kanaga": "masks", "mask_chokwe": "masks", "mask_guro": "masks", "reliquary_kota": "ceremonial"}
def clean(x):
    if isinstance(x, list): return [clean(q) for q in x]
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return x

if __name__ == "__main__":
    memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "african/props" / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": clean(layers)}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
