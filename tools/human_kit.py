"""A human head from real proportions, for busts, mannequins and figures: base form first, features carved into and blended with it.

Metres, chin at y 0, crown at y .23, ear canal at z 0, face to +z. head() returns the shapes of one skin layer, in list order.
The base is the overlap of the front outline, the side outline and the round of the face, joined with the braincase, so the profile and the
front view are right before any feature is added. Landmarks: mouth .051, nose base .075, eyes .114, brow .132 above the chin."""
from grow_kit import *


def side(n, pts, half, c, **k):
    """Convex plate seen from the side: points (z, y) counter-clockwise, from x -half to half."""
    return grp(n, [poly("p", pts, -half, half, c, soft=.010)], rotate=[0, -90, 0], **k)


def ear(c, k=1, dark=None):
    """Left (k 1) or right ear: a tilted dish with a rolled rim, the inner fold and the lobe."""
    d = dark or c
    dish = [ball("dish", [0, .004, 0], [.0115, .056, .033], c), ball("lobe", [-.001, -.0245, .0045], [.0095, .018, .0165], c, blend=.004),
            ball("bowl", [.0065, .000, .003], [.0110, .040, .0205], c, mode="sub", blend=.0025), ball("canal", [.003, -.007, .0065], [.012, .012, .009], d, mode="sub", blend=.002),
            ball("fold", [.0015, .006, -.0060], [.0075, .034, .0075], c, blend=.0025), ball("tragus", [.0025, -.006, .0125], [.0075, .011, .0070], c, blend=.002)]
    return grp("ear", [grp("turned", dish, rotate=[-10, 0, 0])], at=[.0770, .1100, -.0100], rotate=[0, 26, -8], blend=.004, **({} if k > 0 else {}))


def head(c, neck=True, open_eyes=True, lip=None, dark=None):
    X = dict(mirror="x"); lip = lip or c; dark = dark or c
    front = [(-.019, .000), (.019, .000), (.041, .017), (.0545, .046), (.0645, .100), (.0655, .140), (.0500, .182), (-.0500, .182), (-.0655, .140), (-.0645, .100), (-.0545, .046), (-.041, .017)]
    profile = [(.070, .000), (.0915, .003), (.0985, .016), (.1000, .060), (.0985, .132), (.0920, .168), (.070, .195), (-.030, .195), (-.030, .070), (.004, .040)]
    f = [grp("face", [poly("front", front, -.05, .13, c, soft=.014), side("profile", profile, .09, c, mode="intersect", blend=.010),
                      S("cylinder", "round", [0, .1, .012], [.150, .3, .178], c, mode="intersect", blend=.016)]),
         ball("braincase", [0, .1500, -.0080], [.1500, .1600, .1920], c, blend=.035), ball("back", [0, .128, -.038], [.128, .112, .112], c, blend=.025)]
    if neck:
        f += [rod("neck", [0, -.090, -.040], [0, .075, -.010], .0480, c, round_=.6, blend=.026), grp("strap", [rod("m", [.0440, .050, -.026], [.014, -.080, .002], .0100, c, blend=.018)], mirror="x", blend=.016),
              ball("throat", [0, -.022, .0130], [.022, .026, .018], c, blend=.012)]
    # planes: temples in, cheekbone out, hollow under it, sockets under the brow
    f += [ball("temple", [.1010, .140, .052], [.070, .070, .080], c, mode="sub", blend=.016, **X), ball("cheekbone", [.0440, .0965, .0540], [.034, .020, .046], c, blend=.032, rotate=[0, 24, -10], **X),
          ball("hollow", [.0800, .0560, .0620], [.046, .050, .070], c, mode="sub", blend=.022, **X), ball("socket", [.0330, .1145, .1080], [.047, .027, .034], c, mode="sub", blend=.012, **X),
          ball("brow", [.0265, .1315, .0860], [.044, .012, .018], c, blend=.017, rotate=[0, 14, -6], **X)]
    # nose: bridge, tip, wings, nostrils
    f += [spl("bridge", [[0, .1240, .0890, .0105], [0, .1040, .1010, .0105], [0, .0860, .1130, .0108]], c, blend=.011), ball("wing", [.0105, .0800, .1020], [.0115, .0125, .0190], c, blend=.006, **X),
          ball("nostril", [.0062, .0752, .1090], [.0062, .0060, .0100], dark, mode="sub", blend=.002, rotate=[0, 20, 0], **X)]
    # mouth: the round of the teeth, lips, the line between them, the dip under the lip, the chin
    f += [ball("teeth_round", [0, .0540, .0800], [.060, .042, .042], c, blend=.014), ball("upper_lip", [.0095, .0553, .0968], [.0330, .0088, .0150], lip, blend=.0035, rotate=[0, 20, -11], **X), ball("bow", [0, .0543, .1005], [.0110, .0075, .0110], lip, blend=.003),
          ball("lower_lip", [.0070, .0452, .0962], [.0310, .0118, .0155], lip, blend=.0035, rotate=[0, 17, 9], **X), ball("mouth_line", [.0110, .0502, .1005], [.0270, .0019, .0200], dark, mode="sub", blend=.0012, rotate=[0, 20, -5], **X),
          ball("under_lip", [0, .0340, .1070], [.036, .010, .016], c, mode="sub", blend=.008), ball("chin", [0, .0150, .0860], [.040, .027, .032], c, blend=.010), ball("philtrum", [0, .0670, .1085], [.0060, .012, .0060], c, mode="sub", blend=.003)]
    # eyes: the ball under its lids, the opening cut like an almond
    f += [ball("lids", [.0325, .1135, .0800], [.0300, .0250, .0270], c, blend=.004, **X)]
    if open_eyes:
        for k in (1, -1):
            f.append(grp(f"opening{k}", [almond("cut", [0, 0, 0], .0048, .0130, .030, c)], at=[k*.0328, .1128, .1020], rotate=[0, k*10, 90-k*3], mode="sub", blend=.0008))
            f.append(ball(f"eyeball{k}", [k*.0325, .1135, .0796], [.0245, .0245, .0245], c))
    f += [{**ear(c, dark=dark), "mirror": "x"}]
    return f


# ---------------------------------------------------------------- the hand
FINGERS = dict(index=((-.0300, .0880, -.003), (.0450, .0260, .0190), 1.0), middle=((-.0095, .0920, -.004), (.0500, .0300, .0200), 1.03),
               ring=((.0115, .0870, -.003), (.0460, .0290, .0200), .97), little=((.0310, .0770, -.001), (.0355, .0210, .0180), .85))
OPEN = dict(index=(-7, 4, 6, 4), middle=(-1, 2, 5, 4), ring=(6, 5, 7, 5), little=(14, 8, 9, 6))
CURLED = (2, 82, 102, 48)


def hand(c, nail, pose=None, thumb=None, dark=None, wrist=-.038):
    """A hand 19 cm long: wrist at y 0, fingers up, palm to +z, thumb at -x. pose: finger -> (spread, bend at knuckle, middle joint, end joint) in degrees.
    thumb: its knuckle, end joint and tip. Returns (skin shapes, nail shapes)."""
    pose = {**OPEN, **(pose or {})}; dark = dark or c; thumb = thumb or ((-.0460, .0470, .0130), (-.0650, .0760, .0160), (-.0770, .1030, .0170)); nails = []
    out = [(-.0265, -.010), (.0265, -.010), (.0385, .034), (.0410, .066), (.0310, .083), (-.0080, .097), (-.0390, .088), (-.0390, .052)]
    skin = [poly("palm", out, -.0125, .0095, c, soft=.009), S("cylinder", "wrist", [0, -.026, .0005], [.0560, .100, .0360], c, round=.3, blend=.022),
            ball("thumb_ball", [-.0245, .0330, .0090], [.034, .064, .032], c, blend=.012, rotate=[0, 0, 24]), ball("heel", [.0250, .0300, .0075], [.027, .064, .027], c, blend=.012, rotate=[0, 0, -8]),
            ball("pads", [.0010, .0790, .0060], [.074, .022, .020], c, blend=.009, rotate=[0, 0, -8]), ball("hollow", [.0020, .0540, .0235], [.034, .050, .017], c, mode="sub", blend=.010)]
    for n, (at, bones, k) in FINGERS.items():
        spread, *bends = pose[n]; p, a = at, 0; radii = [.0112*k, .0101*k, .0091*k, .0078*k]
        skin.append(ball(f"knuckle_{n}", [at[0], at[1]-.001, at[2]-.0070], [.0170*k, .0220*k, .0120*k], c, blend=.010))
        for j, (l, bend) in enumerate(zip(bones, bends)):
            a += bend; d = (sn(spread)*cs(a), cs(spread)*cs(a), sn(a)); q = tuple(p[i]+d[i]*l for i in range(3))
            skin.append(fine(f"{n}{j}", [spl("bone", [[*p, radii[j]], [*q, radii[j+1]]], c)], 10)); skin[-1]["blend"] = .0025 if j else .0045
            if j < 2: skin.append(ball(f"joint_{n}{j}", P(*q), [2.0*radii[j+1]]*3, c, blend=.004))
            p = q
        back = (0, sn(a), -cs(a)); r = radii[3]; w = [p[i]-d[i]*.0035+back[i]*r*.62 for i in range(3)]
        nails.append(ball(f"nail_{n}", P(*w), [.0112*k, .0150*k, .0058], nail, rotate=[a, 0, -spread]))
    if pose["ring"][2] > 60:   # curled fingers press on the palm: no hollow behind them
        skin.append(ball("closed", [.0100 if pose["index"][2] < 60 else .0010, .0700, .0190], [.044 if pose["index"][2] < 60 else .070, .046, .044], c, blend=.006))
    m, e, t = thumb; base = (-.0215, .0120, .0060)
    for j, (p, q, r0, r1, b) in enumerate(((base, m, .0150, .0128, .012), (m, e, .0124, .0112, .005), (e, t, .0114, .0088, .004))):
        skin.append(fine(f"thumb{j}", [spl("bone", [[*p, r0], [*q, r1]], c)], 10)); skin[-1]["blend"] = b
    skin.append(ball("web", [(m[0]-.030)/2, (m[1]+.080)/2, m[2]*.4], [.024, .034, .013], c, blend=.012, rotate=[0, 0, 30]))
    return skin, nails


def thumb_nail(at, rotate, nail): return ball("nail_thumb", at, [.0135, .0170, .0062], nail, rotate=rotate)


def tooth_arch(n, a, b, y_gum, y_edge, z0, c, widths, up=True):
    """Fourteen teeth along a half ellipse (half width a, depth b), each narrower at the gum. widths: from the middle front to the back, one side."""
    out, t = [], 0.
    for i, w in enumerate(widths):
        step = lambda q: w/2/math.hypot(a*cs(q), b*sn(q))*180/math.pi
        t += step(t); yaw = math.degrees(math.atan2(sn(t)/a, cs(t)/b)); h = abs(y_edge-y_gum)*(1.08 if i in (0, 2) else 1 if i == 1 else .82); s = 1 if y_edge < y_gum else -1; deep = .0062 if i < 3 else .0092
        for k in (1, -1):
            out.append(grp(f"{n}{i}{'r' if k > 0 else 'l'}", [box("crown", [0, 0, 0], [w*.97, h, deep], c, round=.55, cone=.24, rotate=[0, 0, 0 if s > 0 else 180])], at=P(k*a*sn(t), y_gum-s*h/2, z0+b*cs(t)), rotate=[0, round(k*yaw, 2), 0]))
        t += step(t)
    return out
