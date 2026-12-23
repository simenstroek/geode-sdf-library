"""HE06 heroes, First Nations: bear mask, sun mask, totem pole with two birds, totem pole with a crouching human figure.
Generic forms, not copies of one real work. Usage: python tools/designs/he06.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
The formline helpers come from he04 (`paint`, `stroke`, `eye`, `brow`, `lips`), the surface finder from he01 (`Field`, `drape`)."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import box, cyl, ball, grp, lin, rad, almond, L
from he01 import Field, view, drape, spl, round_y
from he04 import paint, stroke, eye, brow, lips, inflate, BLACK, RED, GREEN, CREAM

CEDAR = {"material": "cedar", "finish": ["carved", "painted"]}
def aim(nn, to, k):
    """Turn a normal towards `to`: k = share of the surface normal that stays."""
    v = np.array(nn)*k+np.array(to, float)*(1-k); return v/np.linalg.norm(v)
def recolor(x, m):
    if "color" in x: x["color"] = m.get(x["color"], x["color"])
    for c in x.get("children", []): recolor(c, m)
    return x


# ---------------------------------------------------------------- bear mask
def mask_bear():
    W, D, TOOTH, AMBER = "#7b4c31", "#38221a", "#e2cd9c", "#c2803f"
    fr = view([0, 0, 0]); sd = view([0, 0, 0], 50)
    skin = [ball("face", [0, .220, 0], [.42, .40, .32], W), ball("jaw", [0, .115, .05], [.34, .21, .27], W, blend=.06), ball("chin", [0, .062, .125], [.22, .115, .16], W, blend=.05),
            spl("brow_ridge", [(0, .296, .128, .030), (.07, .322, .138, .036), (.145, .314, .100, .034), (.190, .270, .050, .022)], W, .03, mirror="x"),
            ball("socket", [.118, .248, .205], [.185, .135, .165], W, mode="sub", blend=.018, mirror="x"),
            spl("bridge", [(0, .30, .13, .036), (0, .255, .175, .042), (0, .215, .215, .050)], W, .035),
            ball("muzzle", [.048, .150, .155], [.19, .15, .20], W, blend=.04, mirror="x"),
            ball("cheek", [.138, .178, .085], [.11, .10, .12], W, blend=.04, mirror="x")]
    F = Field(skin); z = lambda x, y: float(F.hit(*fr(x, y))[0][2])
    black = paint("brows", skin, [brow(F, fr, [(-.01, .284, .020), (.03, .297, .024), (.085, .325, .029), (.145, .318, .026), (.188, .268, .013)], .013)], BLACK, .0045)
    crest = [drape(F, "crest_mid", fr, [(0, .335), (0, .365), (0, .398)], [.007, .011, .006], BLACK, sink=.007, mirror=None),
             drape(F, "crest_leaf", fr, [(.012, .330), (.026, .362), (.052, .388), (.082, .394)], [.006, .010, .011, .006], BLACK, sink=.007),
             drape(F, "crest_leaf2", fr, [(.046, .352), (.074, .368), (.108, .366), (.134, .350)], [.005, .009, .009, .005], BLACK, sink=.007)]
    p, nn = F.hit(*fr(.112, .246))
    e = eye(p, aim(nn, [.24, .02, .95], .35), .052, .035, 5, W, iris=1.0, sink=-.006, lid=False, cream=AMBER)
    cav = [(0, .100, .041), (.050, .102, .041), (.092, .119, .031), (.124, .144, .013)]
    mouth = spl("mouth", [(x, y, z(x, y)-.004, r) for x, y, r in cav], "#2e0f0d", 0, mode="sub", mirror="x")
    lp = lips(F, fr, [(0, .151), (.035, .146), (.072, .156), (.108, .174), (.138, .176), (.149, .152), (.132, .108), (.096, .068), (.050, .049), (0, .045)],
              [.014, .014, .0145, .015, .015, .015, .016, .017, .017, .017], .012)
    def tooth(n, x, y0, y1, r0, r1, out=0):
        zz = z(x, .10)-.014+out; return spl(n, [(x, y0, zz, r0), (x, (y0+y1)/2, zz+.004, r0*.95), (x, y1, zz+.002, r1)], TOOTH, 0, mirror="x")
    teeth = [tooth("fang_up", .056, .152, .078, .0170, .010, .009), tooth("fang_low", .083, .070, .124, .0150, .010, .004),
             box("incisor_up", [.0165, .124, z(.0165, .11)-.012], [.030, .034, .024], TOOTH, round=.4, mirror="x"),
             box("incisor_low", [.0145, .068, z(.0145, .08)-.012], [.026, .030, .024], TOOTH, round=.4, mirror="x"),
             box("incisor_low2", [.043, .069, z(.043, .08)-.013], [.026, .030, .024], TOOTH, round=.4, mirror="x", rotate=[0, 14, 0]),
             ball("molar_up", [.097, .151, z(.097, .14)-.012], [.026, .042, .028], TOOTH, mirror="x"), ball("molar_up2", [.118, .160, z(.118, .152)-.012], [.021, .028, .026], TOOTH, mirror="x"),
             ball("molar_low", [.108, .108, z(.108, .115)-.013], [.024, .038, .028], TOOTH, mirror="x")]
    zn = z(0, .214)
    nose = grp("nose", [ball("pad", [0, .226, zn-.010], [.118, .070, .080], BLACK), ball("wing", [.038, .206, zn-.008], [.062, .066, .072], BLACK, blend=.014, mirror="x"),
                        spl("septum", [(0, .200, zn+.010, .013), (0, .180, z(0, .18)+.001, .012), (0, .158, z(0, .158)+.002, .011)], BLACK, .008),
                        ball("nostril_red", [.034, .205, zn+.026], [.042, .040, .036], RED, mode="sub", mirror="x", blend=.003), ball("nostril", [.035, .204, zn+.012], [.027, .026, .046], "#140d0a", mode="sub", mirror="x")])
    lines = [drape(F, "eye_ring", fr, [(.060, .196), (.095, .180), (.140, .184), (.174, .208), (.190, .245)], .0085, D, sink=.005),
             drape(F, "snarl", fr, [(.066, .216), (.092, .202), (.112, .194), (.140, .198), (.164, .180), (.170, .145), (.152, .100)], .0095, D, sink=.006),
             drape(F, "temple", sd, [(.105, .270), (.120, .220), (.112, .160), (.085, .105)], .009, D, sink=.0055)]
    ear = grp("ear", [ball("shell", [0, 0, 0], [.138, .140, .070], W), ball("rim", [0, .002, .052], [.128, .130, .062], BLACK, mode="sub"), ball("bowl", [0, -.006, .046], [.088, .092, .090], RED, mode="sub"),
                      spl("tongue", [(0, -.06, .016, .022), (0, -.028, .014, .015), (0, -.002, .008, .010)], W)], at=[.156, .388, .010], rotate=[-4, 16, -24], mirror="x")
    hollow = [ball("hollow", [0, .22, -.04], [.35, .33, .28], D, mode="sub"), box("rim_plane", [0, .3, -.535], [2, 2, 1], D, mode="sub")]
    return ("Mass: one broad dome with jaw, short wide muzzle, bridge and brow ridge blended. Cut: eye sockets, a grinning mouth cavity that follows the muzzle, nostrils, ear bowls in two steps, crest leaves, socket and cheek lines, hollow back. "
            "Added: lip ring, fangs, incisors and molars set in the jaws, black nose, terraced round eyes, round ears. Black brows: formline strokes clipped by a slightly larger copy of the face. Mirror x.",
            {"schema": 1, "is": "mask", "depicts": "bear", "aka": ["bear mask", "animal mask", "carved mask", "dance mask", "grizzly mask"], "mount": "wall", "layers": {"Wood": dict(CEDAR)}},
            [L("Wood", [grp("mask", skin+[*crest, *lines, mouth, lp, black, e]+hollow), nose, *teeth, ear], .5)])


# ---------------------------------------------------------------- sun mask
def mask_sun():
    """1.04 m across, face centre at y = .52. Eight planks as rays behind a round human face."""
    W, D, C = "#c08a45", "#6d4622", .52
    fr = view([0, C, 0]); sd = view([0, C, 0], 42)      # y below is relative to the face centre
    up = lambda pts: [(x, y+C, *q) for x, y, *q in pts]
    skin = [ball("face", [0, C, 0], [.53, .54, .36], W), ball("jaw", [0, C-.135, .055], [.33, .25, .26], W, blend=.05), ball("mouth_mound", [0, C-.128, .130], [.21, .13, .13], W, blend=.04),
            spl("brow_ridge", up([(0, .062, .165, .026), (.075, .088, .165, .032), (.150, .074, .128, .030), (.205, .020, .080, .018)]), W, .025, mirror="x"),
            ball("socket", [.108, C+.012, .250], [.205, .125, .18], W, mode="sub", blend=.016, mirror="x"),
            ball("cheek", [.118, C-.072, .120], [.14, .10, .10], W, blend=.035, mirror="x"),
            spl("nose_bridge", up([(0, .072, .160, .022), (0, .010, .200, .027), (0, -.045, .238, .036)]), W, .016),
            ball("nose_wing", [.034, C-.056, .205], [.056, .056, .076], W, blend=.014, mirror="x")]
    F = Field(skin); z = lambda x, y: float(F.hit(*fr(x, y))[0][2])
    base = skin[:-2]; B = Field(base)       # painted fields lie on the face without its nose
    green = paint("eye_field", base, [stroke(B, "field_top", fr, [(.044, .022, .022), (.090, .026, .034), (.140, .022, .040), (.196, .006, .034)]),
                                      stroke(B, "field_low", fr, [(.056, -.008, .020), (.095, -.026, .030), (.145, -.034, .036), (.200, -.026, .032)])], GREEN, .003)
    black = paint("black_forms", base, [
        brow(B, fr, [(-.01, .052, .018), (.03, .066, .022), (.085, .092, .025), (.150, .084, .023), (.206, .030, .012)], .015),
        stroke(B, "crown_u", fr, [(.060, .138, .007), (.066, .176, .015), (.096, .188, .017), (.128, .168, .016), (.150, .132, .007)]),
        stroke(B, "cheek_u", fr, [(.092, -.082, .007), (.125, -.088, .014), (.165, -.078, .016), (.200, -.092, .014), (.212, -.066, .006)]),
        stroke(B, "cheek_u2", fr, [(.122, -.128, .006), (.150, -.124, .012), (.176, -.140, .013), (.160, -.172, .007)])], BLACK, .005)
    red = paint("red_forms", base, [stroke(B, "crown_red", fr, [(0, .130, .012), (0, .160, .026), (0, .190, .018)], mirror=None), stroke(B, "crown_heart", fr, [(.090, .146, .006), (.104, .154, .011), (.120, .138, .006)])], RED, .006)
    frame_u = drape(B, "crown_line", fr, [(.040, .122), (.044, .165), (.030, .205), (0, .222)], .0095, D, sink=.006)
    p, nn = B.hit(*fr(.106, .012))
    e = eye(p, aim(nn, [.20, .0, .97], .35), .054, .033, -3, W, iris=.92, sink=-.008, lid=False)
    nostril = ball("nostril", [.022, C-.082, .238], [.026, .030, .036], "#3a2410", mode="sub", blend=.004, mirror="x")
    folds = drape(F, "smile", fr, [(.058, -.050), (.088, -.076), (.112, -.112), (.112, -.150)], .010, D, sink=.0055)
    lp = lips(F, fr, [(0, -.102), (.022, -.096), (.060, -.106), (.094, -.128), (.086, -.150), (.050, -.168), (0, -.174)], [.017, .018, .018, .015, .016, .019, .020], .018)
    mouth = box("mouth", [0, C-.134, .19], [.146, .034, .16], "#2a100d", round=.9, mode="sub")
    zt = z(0, -.134)-.020
    teeth = grp("teeth", [box("row", [0, C-.130, zt], [.112, .034, .034], CREAM, round=.4), box("gap", [0, C-.130, zt+.02], [.007, .05, .02], "#5a3a20", mode="sub", repeat=lin(3, 1, 1, .029, 0, 0))])
    # one ray along +y: a plank that widens towards the face, round-cornered; formline sunk and raised on its front
    def leaf(n, c, d, y0, y1, z0, z1, **k):
        return grp(n, [spl("taper", [(0, .14, 0, .088-d), (0, .30, 0, .070-d), (0, .56, 0, .046-d)], c), box("ends", [0, (y0+y1)/2, (z0+z1)/2], [.3, y1-y0, z1-z0], c, mode="intersect", blend=.012 if d == 0 else .006)], **k)
    arc = lambda n, y, w: grp(n, [cyl("o", [0, y-.09, .03], .09+w, .03, W, axis="z"), cyl("i", [0, y-.09, .03], .09, .05, W, axis="z", mode="sub")], mode="sub")
    ray = grp("ray", [leaf("plank", W, 0, .15, .52, -.030, .022), leaf("black_field", BLACK, .014, .16, .492, .0, .029), arc("arc1", .385, .013), arc("arc2", .440, .013),
                      grp("tongue_bed", [spl("bed", [(0, .22, .04, .058), (0, .28, .04, .050), (0, .345, .04, .016)], W), box("flat", [0, .3, .074], [.3, .4, .1], W, mode="intersect")], mode="sub"),
                      grp("tongue", [spl("tongue", [(0, .22, .02, .044), (0, .275, .02, .037), (0, .328, .02, .010)], RED), box("flat", [0, .3, .0], [.3, .4, .064], RED, mode="intersect")]),
                      spl("quill", [(0, .24, .034, .011), (0, .29, .034, .010)], W)])
    rays = grp("rays", [grp(f"turn{i}", [ray], rotate=[0, 0, 45*i]) for i in range(8)], at=[0, C, 0])
    rays = grp("rays", [grp("up", [ray]), grp("diag", [ray], rotate=[0, 0, -45]), grp("side", [ray], rotate=[0, 0, -90])], at=[0, C, 0]) if False else rays
    hollow = [ball("hollow", [0, C, -.05], [.43, .44, .36], D, mode="sub"), box("rim_plane", [0, C, -.530], [2, 2, 1], D, mode="sub")]
    return ("Mass: a shallow round dome of a face, jaw, cheeks, brow ridge and nose blended. Repeat: one plank ray turned eight times. Cut: eye sockets, mouth, nostrils, smile folds, arcs and tongue bed in the rays, hollow back. "
            "Added: lip ring, teeth, terraced eyes. Painted fields: formline strokes clipped by a slightly larger copy of the face.",
            {"schema": 1, "is": "mask", "depicts": "sun", "aka": ["sun mask", "sun face", "carved mask", "sunburst", "dance mask"], "mount": "wall", "layers": {"Wood": dict(CEDAR)}},
            [L("Wood", [grp("mask", [grp("face", skin+[nostril, folds, frame_u, mouth]), rays, green, black, red, lp, e]+hollow), teeth], .5)])


# ---------------------------------------------------------------- totem pole, two birds
def totem_ravens():
    """4.5 m high, one cedar log: two ravens, one above the other, their beaks laid down the chest; the upper has folded wings."""
    W, D, BEAK = "#a26c3c", "#4f3019", "#2b2b2c"
    ry = round_y(0)
    def bird(n, o, s, jaw_y, drum):
        """Head with eye level at y = o; s scales widths of the beak. Views are (azimuth, height above o)."""
        v = lambda a, b: ry(a, o+b)
        up = lambda pts: [(x, y+o, *q) for x, y, *q in pts]
        body = [cyl("drum", [0, o+drum[0], 0], .73, drum[1], W, round=.12), ball("jaw", [0, o-.42, .30], [1.02, 1.10, 1.02], W, blend=.12),
                spl("brow_ridge", up([(0, .24, .68, .13), (.28, .34, .64, .15), (.54, .27, .46, .14), (.72, .05, .18, .09)]), W, .10, mirror="x"),
                ball("socket", [.42, o+.01, .78], [.76, .50, .62], W, mode="sub", blend=.05, mirror="x")]
        H = Field(body); st = lambda nm, pts, c=BLACK, **k: stroke(H, nm, v, pts, c, **k)
        green = paint("eye_field", body, [st("field_top", [(14, .02, .08), (26, .07, .12), (42, .08, .14), (58, .03, .12), (68, -.03, .07)]), st("field_low", [(17, -.10, .08), (30, -.15, .11), (46, -.17, .12), (62, -.12, .09)])], GREEN, .012)
        black = paint("black_forms", body, [grp("brow", [st("line", [(-1, .20, .07), (9, .27, .10), (24, .36, .115), (42, .35, .11), (60, .21, .085), (74, -.02, .045)]), box("square_end", [5.05, o, 0], [10, 20, 20], BLACK, mode="intersect")], mirror="x"),
                                            st("lip_line", [(20, -.27, .045), (36, -.31, .065), (54, -.33, .065), (72, -.35, .055), (84, -.44, .05), (80, -.58, .03)]),
                                            st("jaw_line", [(70, -.78, .03), (54, -.76, .065), (38, -.90, .075), (24, -1.08, .065), (12, -1.24, .035)])], BLACK, .024)
        mouth = drape(H, "mouth", v, [(72, -.555), (54, -.555), (37, -.70), (23, -.91), (10, -1.14)], [.035, .045, .05, .05, .04], "#1a100c", sink=.07)
        lipu = drape(H, "lip_upper", v, [(74, -.475), (54, -.462), (36, -.59), (22, -.80), (10, -1.02)], [.045, .055, .06, .055, .045], RED, rise=.045, taper=False)
        lipl = drape(H, "lip_lower", v, [(74, -.60), (54, -.65), (38, -.80), (24, -1.00), (11, -1.20)], [.045, .055, .06, .055, .04], RED, rise=.045, taper=False)
        p, nn = H.hit(*v(37, -.015)); e = eye(p, aim(nn, [.46, .02, .88], .3), .205, .145, -6, W, iris=1.0, sink=-.03, lid=False)
        x = -.035
        beak = grp("beak", [spl("half", up([(x, .10, .60, .11*s), (x, -.08, .78, .19*s), (x, -.38, .92, .225*s), (x, -.72, .97, .185*s), (x, -1.02, .92, .12*s), (x, -1.27, .80, .055)]), BEAK, 0, mirror="x"),
                            ball("cere", [.17*s, o-.27, .74], [.24, .36, .40], BEAK, blend=.05, mirror="x"), ball("nostril", [.225*s, o-.29, .91], [.09, .16, .18], RED, mode="sub", blend=.015, mirror="x", rotate=[0, 0, -24])])
        return body, [mouth], [green, black, lipu, lipl, e, beak], H
    A = bird("upper", 3.74, 1.0, 0, (-.02, 1.52)); Bd = bird("lower", 1.44, 1.12, 0, (-.36, 2.10))
    trunk = [cyl("trunk", [0, 2.25, 0], .655, 4.5, W, round=.05)]
    wingskin = inflate([cyl("trunk", [0, 2.25, 0], .655, 4.5, W)], .055, W); V = Field(wingskin)
    wing = grp("wing", [spl("outline", [(.62, 2.98, -.05, .32), (.62, 2.70, -.05, .36), (.62, 2.45, -.05, .26)], W), {**grp("skin", wingskin), "mode": "intersect", "blend": .04}], mirror="x")
    wb = paint("wing_black", wingskin, [stroke(V, "lead", ry, [(63, 3.02, .04), (58, 2.80, .065), (62, 2.55, .07), (76, 2.40, .06), (96, 2.38, .03)]),
                                        stroke(V, "feather", ry, [(102, 2.95, .03), (104, 2.75, .06), (100, 2.55, .03)]), stroke(V, "feather2", ry, [(120, 2.90, .03), (120, 2.72, .05), (116, 2.58, .025)])], BLACK, .022)
    wr = paint("wing_red", wingskin, [stroke(V, "heart", ry, [(80, 2.95, .055), (80, 2.75, .10), (80, 2.62, .05)])], RED, .022)
    foot = [cyl("base_ring", [0, .10, 0], .73, .20, W, round=.05)]
    checks = [box("check", [0, 0, .70], [.022, .34, .16], D, mode="sub"), ]
    back = [box("back_hollow", [0, 2.2, -.80], [.62, 3.9, .62], D, mode="sub", round=.45)]
    shapes = [grp("log", [grp("wood", trunk+[wing, grp("upper_head", A[0]+A[1]), grp("lower_head", Bd[0]+Bd[1])]), *back, wb, wr]), grp("upper_bird", A[2]), grp("lower_bird", Bd[2])]
    return ("Mass: one cedar log, two head drums a little wider than it, brow ridges and jaws blended. Cut: eye sockets, mouth lines that sweep down along the beaks, nostrils, the hollowed back as on real poles. "
            "Added: long closed beaks with a crest line, lip ridges draped on the jaws, terraced eyes, folded wings as a thick skin over the log. Painted fields: formline strokes clipped by a slightly larger copy of the log. Mirror x.",
            {"schema": 1, "is": "totem_pole", "depicts": "raven", "aka": ["totem", "raven pole", "carved pole", "bird totem", "crest pole"], "mount": "ground", "layers": {"Wood": dict(CEDAR)}},
            [L("Wood", shapes, .6)])


# ---------------------------------------------------------------- totem pole, human figure
def totem_human():
    """3.6 m high, one unpainted cedar log: crouching figure, hands on the chest, knees drawn up, under a tall crown."""
    W, D, D2 = "#ab7a4c", "#5c3a20", "#8a5c36"
    fr = view([0, 0, 0]); ry = round_y(0)
    head = [cyl("head_log", [0, 2.42, 0], .60, 1.22, W, round=.22), ball("face_mass", [0, 2.32, .20], [1.02, 1.12, .92], W, blend=.10),
            spl("brow_ridge", [(0, 2.66, .60, .10), (.22, 2.77, .60, .115), (.42, 2.70, .46, .11), (.55, 2.52, .24, .07)], W, .07, mirror="x"),
            ball("socket", [.285, 2.52, .72], [.54, .40, .46], W, mode="sub", blend=.03, mirror="x"),
            ball("cheek", [.30, 2.26, .42], [.38, .32, .36], W, blend=.09, mirror="x"),
            spl("nose_bridge", [(0, 2.68, .58, .070), (0, 2.50, .68, .090), (0, 2.32, .78, .120)], W, .05), ball("nose_wing", [.115, 2.275, .68], [.20, .20, .26], W, blend=.045, mirror="x"),
            ball("mouth_mound", [0, 2.06, .47], [.74, .34, .40], W, blend=.10)]
    H = Field(head)
    p, nn = H.hit(*fr(.265, 2.50))
    e = recolor(eye(p, aim(nn, [.26, -.05, .96], .3), .170, .092, -7, W, iris=.88, sink=-.02, lid=True, cream="#c99c68"), {BLACK: D})
    lp = lips(H, fr, [(0, 2.155), (.09, 2.175), (.24, 2.14), (.36, 2.09), (.33, 2.01), (.19, 1.955), (0, 1.94)], [.055, .058, .055, .045, .05, .06, .062], .045, c=W, blend=.015)
    cuts = [grp("mouth", [box("slot", [0, 2.055, .62], [.62, .085, .55], "#2a180d", round=.9)], mode="sub", blend=.01),
            ball("nostril", [.075, 2.20, .80], [.09, .11, .13], D, mode="sub", blend=.015, mirror="x"),
            drape(H, "smile", fr, [(.20, 2.33), (.31, 2.24), (.40, 2.12), (.42, 1.98)], .038, D2, sink=.024, blend=.01),
            drape(H, "brow_cut", fr, [(.04, 2.80), (.20, 2.90), (.38, 2.87), (.53, 2.70)], .032, D2, sink=.018, blend=.008)]
    ears = [grp("ear", [ball("shell", [.60, 2.42, .02], [.18, .44, .30], W), ball("bowl", [.70, 2.44, .04], [.14, .30, .18], D, mode="sub", blend=.01)], mirror="x")]
    # crown: a drum split by deep cuts, flared over a groove
    crown = grp("crown", [cyl("drum", [0, 3.32, 0], .61, .56, W, round=.10), box("split", [0, 3.32, 0], [.055, .8, .22], D, mode="sub", repeat=rad(10, .60)),
                          cyl("band", [0, 3.10, 0], .9, .035, D, mode="seam", blend=.02), cyl("top_dish", [0, 3.62, 0], .44, .14, D2, mode="sub", blend=.03)])
    neck = cyl("neck", [0, 3.02, 0], .52, .16, D)
    # body: slim core; limbs are thick tubes cut off flush by the round of the log
    core = [cyl("core", [0, .95, 0], .47, 1.9, W)]
    lim = lambda n, pts, b=0, **k: spl(n, [(R_*math.sin(math.radians(a)), y, R_*math.cos(math.radians(a)), r) for a, y, r, R_ in pts], W, b, mirror="x", **k)
    arms = [lim("arm", [(98, 1.66, .17, .46), (78, 1.62, .18, .48), (74, 1.36, .165, .50), (70, 1.14, .155, .50), (52, 1.10, .14, .52), (34, 1.26, .125, .54), (20, 1.42, .11, .55)], .04),
            lim("hand", [(24, 1.40, .115, .56), (15, 1.52, .115, .57), (12, 1.62, .09, .55)], .03)]
    legs = [lim("thigh", [(112, .42, .19, .44), (88, .44, .20, .46), (66, .62, .19, .50), (47, .83, .165, .52)], .04), lim("shin", [(47, .83, .165, .52), (34, .62, .14, .55), (31, .40, .125, .55), (30, .22, .13, .55)], .04)]
    log_r = {**cyl("log_round", [0, 1.8, 0], .64, 4, W), "mode": "intersect", "blend": .05}
    fingers = grp("fingers", [box("gap", [0, 0, 0], [.20, .022, .10], D, repeat=lin(1, 3, 1, 0, .062, 0))], at=[.125, 1.545, .645], rotate=[0, 12, 18], mode="sub", mirror="x")
    apron = grp("apron", [box("cloth", [0, .60, .46], [.34, .92, .14], W, round=.15), box("hem", [0, .36, .53], [.5, .035, .05], D, mode="sub"), box("fringe", [0, .22, .53], [.030, .26, .06], D, mode="sub", repeat=lin(4, 1, 1, .078, 0, 0)),
                          box("belt", [0, 1.02, .50], [.44, .10, .14], D2, round=.2)])
    joint = [grp("shoulder_mark", [ball("o", [.56, 1.60, .24], [.20, .20, .20], D, mode="add")], mode="sub", mirror="x")]
    feet = grp("feet", [box("foot", [.29, .13, .36], [.44, .26, .62], W, round=.35), box("toe_gap", [.29, .12, .66], [.022, .22, .20], D, mode="sub", repeat=lin(4, 1, 1, .085, 0, 0))], mirror="x")
    base = cyl("base", [0, .07, 0], .62, .14, W, round=.15)
    back = box("back_hollow", [0, 1.62, -.70], [.50, 2.7, .52], D, mode="sub", round=.45)
    shapes = [grp("figure", [grp("body", core+arms+legs+[log_r, *joint, fingers]), grp("head", head+cuts), neck, crown, back]), e, lp, *ears, apron, feet, base]
    return ("Mass: one cedar log; head drum with brow, cheeks, nose and mouth blended into it, a slim core below. Cut: eye sockets, mouth, nostrils, smile and brow lines, the ten splits of the crown, fingers, toes, hollowed back as on real poles. "
            "Added: arms and drawn-up legs as thick tubes trimmed flush by the round of the log, lidded eyes, lips, ears, a fringed apron. Mirror x.",
            {"schema": 1, "is": "totem_pole", "depicts": "human", "aka": ["totem", "carved figure", "carved pole", "house post", "wooden statue"], "mount": "ground", "layers": {"Wood": {"material": "cedar", "finish": ["carved"]}}},
            [L("Wood", shapes, .75)])


TYPES = {"mask_bear": "first_nations/props/masks", "mask_sun": "first_nations/props/masks", "totem_ravens": "first_nations/props/monuments", "totem_human": "first_nations/props/monuments"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/he06/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
