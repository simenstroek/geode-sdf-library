"""Fantasy batch FA06: veiled statue, kneeling monk, praying angel, gargoyle statue, effigy tomb, gargoyle corbel and spout.
    python tools/designs/fa_06.py [id ...]   -> candidates/cNN.json
Figures and beasts are a few big masses blended as one carved stone, then crisp cuts."""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from sdfkit import box, cyl, ball, lathe, grp, lin, L, almond
from fantasy_kit import STONE, STONE_L, STONE_D, JOINT, stone_wall

C, CL, CD, DARK = STONE_L, "#bbb39d", STONE, "#6d6857"


def sp(n, pts, c=C, blend=0.0, **k):
    """Tapered smooth tube through [x, y, z, r] points."""
    return {"name": n, "points": [[round(v, 4) for v in p] for p in pts], "color": c, "blend": blend, "curvature": 1, **k}


def V(a, b, t): return [p+(q-p)*t for p, q in zip(a, b)]


# ---------------------------------------------------------------- people
def hand(n, at, rot, c=C, **k):
    """Mitten hand: wrist at `at`, fingers along local +y, palm facing +z, thumb toward -x."""
    return grp(n, [box("palm", [0, .045, 0], [.085, .1, .036], c, round=.6),
                   box("fingers", [.004, .12, 0], [.076, .09, .028], c, round=.55, blend=.012),
                   sp("thumb", [[-.028, .02, .008, .019], [-.055, .065, .012, .015], [-.06, .105, .012, .009]], c, .012),
                   box("finger_cuts", [.004, .14, 0], [.006, .07, .08], DARK, mode="sub", repeat=lin(3, sx=.019))], at=at, rotate=list(rot), **k)


def joined_hands(n, at, pitch=18, c=C):
    """Two hands pressed together, fingers up; `at` between the wrists."""
    half = grp("half", [box("palm", [.02, .05, 0], [.04, .11, .085], c, round=.6),
                        box("fingers", [.014, .135, .004], [.028, .1, .07], c, round=.6, blend=.014),
                        box("finger_cuts", [.035, .15, 0], [.03, .08, .006], DARK, mode="sub", repeat=lin(nz=3, sz=.019)),
                        sp("thumb", [[.035, .035, .04, .017], [.014, .085, .06, .012]], c, .012)], mirror="x")
    return grp(n, [half, box("parting", [0, .12, 0], [.007, .2, .14], DARK, mode="sub")], at=at, rotate=[pitch, 0, 0])


def head(n, at, rot=(0, 0, 0), c=C, bald=False):
    """A calm carved face about .25 high, facing +z; `at` is the middle of the skull."""
    k = [ball("skull", [0, .012, -.012], [.178, .222, .205], c),
         box("jaw", [0, -.062, .028], [.112, .09, .122], c, round=.75, blend=.035),
         ball("chin", [0, -.104, .076], [.056, .04, .04], c, blend=.022),
         sp("brow", [[-.064, .022, .064, .013], [0, .03, .088, .018], [.064, .022, .064, .013]], c, .022),
         ball("cheek", [.046, -.026, .062], [.052, .046, .046], c, blend=.028, mirror="x"),
         sp("nose", [[0, .022, .088, .012], [0, -.022, .11, .015], [0, -.038, .115, .019]], c, .012),
         ball("socket", [.036, -.002, .097], [.046, .025, .034], c, mode="sub", blend=.012, mirror="x"),
         ball("lid", [.035, -.004, .077], [.032, .015, .017], c, mirror="x"),
         box("mouth", [0, -.066, .097], [.046, .007, .04], DARK, mode="sub", round=.3),
         ball("lip", [0, -.076, .083], [.038, .014, .018], c, blend=.008)]
    if bald:
        k += [ball("ear", [.09, -.012, -.006], [.026, .056, .04], c, mirror="x"),
              ball("ear_hollow", [.101, -.012, .002], [.016, .032, .022], CD, mode="sub", mirror="x")]
    return grp(n, k, at=at, rotate=list(rot))


def hood(n, at, c=CL, veil=0.0, rot=(0, 0, 0), hem=True):
    """Hood shell round a head at `at`: a deep face opening; `veil` > 0 lets it fall that far behind the shoulders."""
    k = [ball("cowl", [0, .022, -.028], [.268, .31, .29], c),
         sp("cowl_peak", [[0, .165, .03, .022], [0, .14, -.075, .06], [0, .02, -.11, .07]], c, .05),
         ball("side", [.085, -.1, -.03], [.14, .2, .17], c, blend=.06, mirror="x")]
    if veil:
        k += [sp("fall", [[0, -.02, -.1, .1], [0, -.24, -.135, .105], [0, -veil, -.14, .075]], c, .06),
              sp("fall_side", [[.09, -.05, -.05, .055], [.15, -.26, -.085, .06], [.14, -veil*.92, -.11, .03]], c, .045, mirror="x")]
    k += [ball("opening", [0, -.022, .085], [.19, .272, .235], DARK, mode="sub", blend=.006),
          sp("hem", [[.03, -.19, .07, .007], [.096, -.085, .08, .009], [.097, .05, .083, .009], [.062, .118, .086, .009], [0, .146, .09, .009]], c, .014, mirror="x")]
    if not hem: k.pop()
    return grp(n, k, at=at, rotate=list(rot))


def inside(shapes, p):
    """Rough point-in-solid for the lathe, ball and spline shapes of a garment (groups: the skirt)."""
    for k in shapes:
        if k.get("mode") == "sub": continue
        x, y, z = p
        if k.get("mirror"): x = abs(x)
        if "children" in k:
            gown, oval = k["children"]; yy = y-gown["at"][1]; pr = [(r, h) for r, h in gown["profile"]]
            if pr[0][1] <= yy <= pr[-1][1] and math.hypot(x, z) < robe_r(pr, yy) and math.hypot(2*x/oval["size"][0], 2*z/oval["size"][2]) < 1: return True
        elif "points" in k:
            for u, v in zip(k["points"], k["points"][1:]):
                d = [v[i]-u[i] for i in range(3)]; q = (x-u[0], y-u[1], z-u[2])
                t = max(0, min(1, sum(i*j for i, j in zip(q, d))/(sum(i*i for i in d) or 1)))
                if math.dist(q, [t*i for i in d]) < u[3]+(v[3]-u[3])*t: return True
        elif math.hypot(*(2*(c-o)/s for c, o, s in zip((x, y, z), k["at"], k["size"]))) < 1: return True
    return False


def surface(shapes, th, y):
    """Distance from the y axis to the outside of `shapes` at angle th, height y."""
    q = math.radians(th); R = .7
    while R > 0 and not inside(shapes, (R*math.sin(q), y, R*math.cos(q))): R -= .004
    return R


def drape(n, shapes, path, rad, depth, **k):
    """Groove through (angle, height) points on the surface of `shapes`, thin at the top, `depth` deep at the foot."""
    keys = [V((*a, 0), (*b, 0), t/3) for a, b in zip(path, path[1:]) for t in range(3)]+[[*path[-1], 0]]
    pts = []
    for i, (th, y, _) in enumerate(keys):
        t = i/(len(keys)-1); rr = rad*(.35+.65*min(1, t*1.6)); d = depth*(.2+.8*min(1, t*1.6)); q = math.radians(th); R = surface(shapes, th, y)+rr-d+.008          # .008: the blends stand a little proud
        pts.append([R*math.sin(q), y, R*math.cos(q), rr])
    return sp(n, pts, DARK, .012, mode="sub", **k)


def robe_r(prof, y):
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y <= y1: return r0+(r1-r0)*max(0, y-y0)/(y1-y0)
    return prof[-1][0]


def surf(prof, th, y, a, b):
    t = math.radians(th)
    return min(robe_r(prof, y), 1/math.hypot(math.sin(t)/a, math.cos(t)/b))


def fold(n, prof, a, b, th0, th1, y0, y1, rad, depth, c=DARK, ridge=False, zoff=0.0, mirror=None):
    """A long fold down a robe from y1 to y0: a groove `depth` deep (or a raised ridge), widening downward."""
    pts = []
    for i in range(5):
        t = i/4; y = y1+(y0-y1)*t; th = th0+(th1-th0)*t; rr = rad*(.3+.7*t); d = depth*(.25+.75*t)
        R = surf(prof, th, y, a, b)+(d-rr if ridge else rr-d); q = math.radians(th)
        pts.append([R*math.sin(q), y, R*math.cos(q)+zoff, rr])
    k = {"blend": .018} if ridge else {"mode": "sub", "blend": .007}
    if mirror: k["mirror"] = mirror
    return sp(n, pts, C if ridge else c, **k)


def skirt(n, prof, a, b, c=C):
    """Lathed gown flattened to an oval section."""
    top = prof[-1][1]; mid = top/2
    return grp(n, [lathe("gown", [0, mid, 0], [[r, y-mid] for r, y in prof], c),
                   ball("oval", [0, mid, 0], [2*a, 9, 2*b], c, mode="intersect")])


def trunk(hz=0.0, broad=1.0, c=C):
    """Chest, shoulders and neck of a standing adult, feet at y 0."""
    return [ball("chest", [0, 1.3, hz-.005], [.35*broad, .42, .235], c, blend=.07),
            sp("shoulders", [[-.175*broad, 1.392, hz-.02, .066], [-.08, 1.458, hz-.02, .072], [.08, 1.458, hz-.02, .072], [.175*broad, 1.392, hz-.02, .066]], c, .055),
            ball("belly", [0, 1.11, hz], [.27, .26, .2], c, blend=.08),
            sp("neck", [[0, 1.45, hz-.015, .062], [0, 1.6, hz, .052]], c, .03)]


GOWN = [[.33, 0], [.285, .09], [.228, .34], [.19, .62], [.19, .92], [.14, 1.1], [.12, 1.2]]


def gown_folds(a, b, lift=0.0):
    f = []
    for i, (th, th1, rr, d, top) in enumerate(((-6, -14, .03, .032, 1.02), (16, 22, .022, .018, .86), (-34, -38, .034, .036, .98),
                                               (44, 50, .036, .038, 1.0), (-66, -70, .028, .024, .78), (74, 80, .03, .028, .9),
                                               (108, 112, .034, .032, .95), (-102, -106, .036, .032, 1.0), (158, 162, .04, .036, 1.0), (-150, -155, .032, .024, .9))):
        f.append(fold(f"fold{i}", GOWN, a, b, th, th1, .0, top, rr, d))
    for i, (th, th1, top) in enumerate(((5, 4, .7), (-50, -54, .8), (60, 66, .72), (178, 180, 1.0))):
        f.append(fold(f"ridge{i}", GOWN, a, b, th, th1, .02, top, .03, .022, ridge=True))
    return f


def toes(y=0.0, z=.245):
    return grp("toes", [sp("foot", [[.06, .02+y, z-.1, .05], [.078, .018+y, z+.01, .022]], C, 0)], mirror="x")


def round_base(y1, r):
    return [cyl("base", [0, y1*.32, 0], r, y1*.64, STONE, round=.1),
            cyl("base_top", [0, y1*.77, 0], r*.91, y1*.46, C, round=.12),
            box("base_chip", [r*.72, 0, r*.72], [.09, .12, .09], STONE_D, mode="sub", rotate=[20, 45, 20])]


def statue_veiled():
    y = .16; a, b = .34, .25
    body = [skirt("Gown", GOWN, a, b)] + trunk() + gown_folds(a, b)
    body += [sp("arm", [[.19, 1.4, -.02, .062], [.262, 1.19, -.005, .058], [.36, 1.035, .15, .046]], C, .03, mirror="x"),
             # the wide sleeve hangs from the forearm in one heavy fall
             grp("Sleeves", [sp("fall", [[.265, 1.21, -.01, .062], [.29, .98, .005, .085], [.3, .74, -.01, .07], [.292, .5, -.02, .022]], C),
                             sp("cuff_fall", [[.355, 1.04, .14, .046], [.33, .86, .09, .06], [.315, .66, .04, .024]], C, .05),
                             sp("web", [[.29, 1.1, .02, .06], [.335, .99, .1, .04]], C, .05),
                             sp("crease", [[.305, 1.1, .1, .01], [.36, .86, .09, .026], [.34, .56, .045, .02]], DARK, .006, mode="sub"),
                             sp("crease2", [[.34, 1.08, -.03, .008], [.385, .8, -.02, .024], [.345, .54, -.03, .016]], DARK, .006, mode="sub")], mirror="x"),
             sp("veil_cape", [[0, 1.46, -.09, .08], [0, 1.2, -.135, .09], [0, .86, -.16, .06]], CL, .05),
             sp("cape_edge", [[.11, 1.55, .02, .022], [.19, 1.36, .07, .022], [.225, 1.12, .045, .02], [.215, .8, -.04, .012]], CL, .016, mirror="x"),
             sp("neckline", [[.085, 1.45, .085, .009], [0, 1.33, .12, .01]], DARK, .006, mode="sub", mirror="x"),
             lathe("belt", [0, 1.1, 0], [[.147, -.03], [.158, -.012], [.158, .012], [.147, .03]], CD),
             sp("tie", [[.02, 1.09, .158, .016], [.045, .9, .19, .013], [.05, .68, .205, .017]], CD, .004),
             sp("tie2", [[-.01, 1.09, .158, .014], [-.035, .93, .188, .012], [-.05, .8, .198, .016]], CD, .004)]
    body += [hand("hand_r", [.362, 1.035, .158], (112, 25, 0), mirror="x")]
    body += [hood("Veil", [0, 1.685, 0], veil=.42), head("Head", [0, 1.675, .012], (6, 0, 0)), toes()]
    return "Mass: lathed oval gown, chest, shoulders, falling sleeves. Cut: long folds of differing depth, face opening, fingers. Mirrored sleeves and hands.", \
        [L("Stone", round_base(y, .42) + [grp("Figure", body, at=[0, y, 0])], .88)]


def angel_wing():
    """One folded feather wing on the +x side, built in its own x-y plane: three overlapping rows of long pointed feathers."""
    def feather(n, root, tip, w, z, c):
        dx, dy = tip[0]-root[0], tip[1]-root[1]; ln = math.hypot(dx, dy)
        return grp(n, [ball("vane", [0, 0, 0], [2*w, ln*1.04, .042], c),
                       box("quill", [0, 0, .019], [.011, ln*.86, .014], CD, mode="sub")],
                   at=[(root[0]+tip[0])/2, (root[1]+tip[1])/2, z], rotate=[0, 0, math.degrees(math.atan2(dx, -dy))])
    bone = [(.15, 1.4), (.25, 1.76), (.37, 1.98), (.49, 1.9), (.57, 1.64)]
    k = []
    prim = [((.50, 1.84), (.575, .80)), ((.52, 1.70), (.50, .52)), ((.47, 1.62), (.415, .36)), ((.41, 1.54), (.33, .42)), ((.34, 1.48), (.255, .56)), ((.55, 1.74), (.625, 1.06)), ((.27, 1.44), (.18, .74))]
    for i, (r, t) in enumerate(prim): k.append(feather(f"primary{i}", r, t, .052, -.035+.006*(i % 3), C if i % 2 else CL))
    sec = [((.56, 1.78), (.605, 1.25)), ((.48, 1.87), (.53, 1.14)), ((.40, 1.84), (.44, 1.04)), ((.32, 1.73), (.35, .98)), ((.25, 1.62), (.25, 1.02))]
    for i, (r, t) in enumerate(sec): k.append(feather(f"secondary{i}", r, t, .058, 0+.007*(i % 2), CL if i % 2 else C))
    cov = [((.52, 1.92), (.585, 1.55)), ((.44, 2.0), (.50, 1.55)), ((.37, 2.0), (.415, 1.54)), ((.30, 1.88), (.33, 1.48)), ((.23, 1.73), (.245, 1.38))]
    for i, (r, t) in enumerate(cov): k.append(feather(f"covert{i}", r, t, .056, .032+.006*(i % 2), C if i % 2 else CL))
    k.append(sp("leading_edge", [[x, y, .045, r] for (x, y), r in zip(bone, (.045, .04, .038, .028, .01))], CL, .012))
    return grp("Wing", k, at=[0, 0, -.19])


def statue_angel():
    y = .16; a, b = .32, .24
    body = [skirt("Gown", GOWN, a, b)] + trunk() + gown_folds(a, b)
    body += [sp("arm", [[.185, 1.4, -.02, .068], [.232, 1.14, .025, .064], [.06, 1.245, .19, .042]], C, .022, mirror="x"),
             grp("Sleeves", [sp("fall", [[.225, 1.17, .03, .062], [.205, .98, .06, .07], [.18, .76, .07, .024]], C),
                             sp("cuff", [[.08, 1.235, .175, .05], [.155, 1.02, .13, .062], [.165, .84, .1, .02]], C, .04),
                             sp("crease", [[.14, 1.14, .15, .008], [.215, .98, .125, .022], [.19, .8, .105, .015]], DARK, .005, mode="sub")], mirror="x"),
             lathe("belt", [0, 1.07, 0], [[.152, -.032], [.164, -.012], [.164, .012], [.152, .032]], CD),
             sp("stole", [[.02, 1.06, .162, .018], [.035, .75, .2, .016], [.045, .42, .22, .022]], CD, .004, mirror="x"),
             joined_hands("Prayer", [0, 1.225, .2], 16),
             hood("Hood", [0, 1.69, 0], veil=.3, rot=(8, 0, 0)), head("Head", [0, 1.665, .012], (12, 0, 0)), toes()]
    base = [box("base", [0, .05, 0], [.82, .1, .72], STONE, round=.04), box("base_top", [0, .13, 0], [.72, .07, .62], C, round=.04),
            box("base_corner", [.41, .08, .36], [.17, .3, .17], STONE, mode="sub", rotate=[0, 45, 0], mirror="xz")]
    return "Mass: hooded robed figure as the veiled statue, hands joined. Three rows of pointed feathers with a leading edge, one wing mirrored. Cut: folds, quills.", \
        [L("Stone", base + [grp("Figure", body, at=[0, y, 0]), grp("Wings", [angel_wing()], at=[0, y, 0], mirror="x")], .88)]


MONK = [[.385, 0], [.34, .045], [.245, .13], [.185, .27], [.16, .42], [.14, .66]]


def rope(n, shapes, pts, r, **k):
    """Rope laid on the surface of `shapes` through (angle, height) points."""
    out = []
    for th, y in pts:
        q = math.radians(th); R = surface(shapes, th, y)+r*.75
        out.append([R*math.sin(q), y, R*math.cos(q), r])
    return sp(n, out, CD, .004, **k)


def statue_monk():
    y = .17
    # one mass of cloth: flattened thighs sloping to the knees, the hem spread on the floor and drawn back over the feet
    low = [skirt("Habit", MONK, .33, .42),
           sp("thigh", [[.085, .46, -.06, .11], [.1, .29, .09, .09], [.115, .11, .25, .098]], C, .11, mirror="x"),
           sp("lap", [[0, .46, -.04, .11], [0, .24, .09, .085], [0, .07, .2, .07]], C, .11),
           sp("shin", [[.12, .08, .23, .08], [.12, .075, -.08, .085], [.11, .07, -.3, .07]], C, .09, mirror="x"),
           sp("seat", [[0, .48, -.08, .13], [0, .26, -.17, .13], [0, .09, -.27, .09]], C, .1),
           sp("hem", [[0, .022, .36, .03], [.2, .025, .33, .04], [.3, .02, .14, .034], [.31, .025, -.12, .042], [.22, .02, -.33, .034], [0, .022, -.41, .032]], C, .05, mirror="x")]
    low += [drape("fold_front", low, [(0, .52), (0, .28), (0, .02)], .046, .036),
            drape("fold_knee", low, [(14, .5), (28, .27), (34, .03)], .045, .034, mirror="x"),
            drape("fold_side", low, [(56, .52), (70, .26), (66, .03)], .042, .032, mirror="x"),
            drape("fold_back", low, [(112, .52), (120, .25), (138, .03)], .046, .036, mirror="x"),
            drape("fold_heel", low, [(156, .54), (162, .28), (168, .03)], .042, .034, mirror="x")]
    up = [ball("chest", [0, .8, -.015], [.38, .46, .26], C, blend=.06),
          sp("shoulders", [[-.19, .875, -.04, .08], [-.08, .955, -.045, .086], [.08, .955, -.045, .086], [.19, .875, -.04, .08]], C, .06),
          sp("waist", [[0, .44, -.07, .145], [0, .68, -.035, .13]], C, .08),
          sp("neck", [[0, .95, -.02, .068], [0, 1.08, .06, .055]], C, .03),
          sp("chest_fold", [[.085, .9, .1, .008], [.055, .76, .135, .022], [.03, .62, .13, .016]], DARK, .007, mode="sub", mirror="x"),
          sp("back_fold", [[.09, .84, -.15, .008], [.06, .7, -.17, .022], [.05, .58, -.19, .016]], DARK, .008, mode="sub", mirror="x")]
    mass = low + up
    arms = [sp("arm", [[.21, .89, -.04, .08], [.262, .63, .03, .072], [.1, .73, .17, .05]], C, .022, mirror="x"),
            # sleeves open wide at the wrist, the slack hanging below
            grp("Sleeves", [sp("bell", [[.25, .65, .04, .066], [.175, .675, .12, .064], [.105, .728, .172, .072]], C),
                            sp("slack", [[.23, .63, .06, .06], [.19, .5, .11, .065], [.15, .36, .15, .022]], C, .05),
                            sp("web", [[.13, .68, .16, .05], [.165, .48, .135, .035]], C, .04),
                            sp("crease", [[.19, .68, .19, .006], [.215, .54, .19, .02], [.175, .4, .18, .01]], DARK, .005, mode="sub"),
                            sp("mouth", [[.125, .712, .155, .012], [.092, .737, .184, .052], [.05, .77, .22, .07]], DARK, .006, mode="sub")], mirror="x"),
            sp("wrist", [[.12, .715, .155, .036], [.034, .75, .207, .028]], C, .008, mirror="x"),
            joined_hands("Prayer", [0, .735, .212], 20)]
    belt = [rope("belt", mass, [(0, .575), (35, .58), (70, .59), (110, .6), (145, .605), (180, .605)], .02, mirror="x"),
            ball("knot", [0, .573, surface(mass, 0, .575)+.022], [.07, .055, .05], CD),
            rope("end_long", mass, [(3, .56), (7, .43), (8, .3), (10, .19)], .017),
            rope("end_short", mass, [(-4, .56), (-11, .47), (-13, .37)], .017),
            ]
    for n, th, yy in (("knot_long", 10, .18), ("knot_short", -13, .36)):
        q = math.radians(th); R = surface(mass, th, yy)+.014
        belt.append(ball(n, [R*math.sin(q), yy, R*math.cos(q)], [.048, .065, .048], CD))
    cowl = [# the hood thrown back: a thick folded collar and a flat pointed fall on the back
            sp("collar", [[0, .925, .122, .022], [.075, .975, .09, .036], [.112, 1.025, -.01, .046], [.08, 1.055, -.095, .048], [0, 1.062, -.118, .048]], CL, .02, mirror="x"),
            sp("point_edge", [[.15, .995, -.085, .024], [.085, .875, -.165, .028], [0, .73, -.178, .008]], CL, .02, mirror="x"),
            sp("point", [[0, 1.0, -.11, .055], [0, .88, -.135, .05], [0, .76, -.165, .012]], CL, .05),
            sp("collar_fold", [[0, .955, .135, .007], [.082, 1.0, .09, .012], [.135, 1.05, -.02, .012], [.095, 1.09, -.11, .012], [0, 1.095, -.145, .012]], DARK, .006, mode="sub", mirror="x")]
    base = [box("base", [0, .06, 0], [.92, .12, .96], STONE, round=.04), box("base_top", [0, .145, 0], [.84, .055, .9], C, round=.04),
            box("base_joint", [0, .06, 0], [.02, .14, 1.0], JOINT, mode="seam", blend=.016),
            box("base_chip", [.46, .13, .48], [.14, .14, .14], STONE_D, mode="sub", rotate=[30, 45, 20])]
    body = mass + arms + belt + cowl + [head("Head", [0, 1.122, .092], (34, 0, 0), bald=True)]
    return "Mass: one habit, flattened thighs and spread hem drawn back over the feet, torso, bowed bare head. Cut: broad folds, wide sleeve mouths, face. Rope belt, folded hood collar with a pointed back.", \
        [L("Stone", base + [grp("Figure", body, at=[0, y-.005, 0])], .88)]


# ---------------------------------------------------------------- beasts
def gargoyle_head(n, at, s=1.0, rot=(0, 0, 0), gape=1.0):
    """Horned beast head facing +z, skull centre at `at`, about .34*s wide: heavy brow, short snout, open fanged jaw, leaf ears, horns."""
    P = lambda pts: [[v*s for v in p] for p in pts]
    B = lambda nm, a, z, c=C, **k: ball(nm, [v*s for v in a], [v*s for v in z], c, **{x: (w*s if x == "blend" else w) for x, w in k.items()})
    S_ = lambda nm, pts, c=C, blend=0, **k: sp(nm, P(pts), c, blend*s, **k)
    drop = .045*gape
    skull = [B("cranium", (0, .025, -.03), (.29, .25, .27)),
             B("cheek", (.1, -.03, .035), (.13, .13, .15), blend=.05, mirror="x"),
             S_("muzzle", [[0, -.01, .08, .088], [0, -.025, .17, .068], [0, -.02, .215, .056]], blend=.035),
             S_("lip", [[.108, -.085, .06, .022], [.082, -.065, .17, .027], [.045, -.045, .235, .03], [0, -.04, .252, .03]], blend=.022, mirror="x"),
             B("nose", (0, .012, .235), (.105, .07, .075), blend=.022),
             S_("brow", [[0, .062, .135, .022], [.065, .088, .112, .032], [.14, .115, .045, .018]], CL, .045, mirror="x"),
             S_("bridge", [[0, .07, .11, .026], [0, .03, .2, .028]], blend=.02),
             B("socket", (.072, .045, .13), (.082, .056, .08), DARK, mode="sub", blend=.01, mirror="x"),
             B("eye", (.069, .043, .106), (.054, .048, .048), CL, mirror="x"),
             B("pupil", (.074, .042, .132), (.017, .017, .016), DARK, mode="sub", mirror="x"),
             B("nostril", (.028, .018, .272), (.03, .03, .045), DARK, mode="sub", mirror="x"),
             S_("wrinkle", [[.012, .085, .16, .007], [.05, .045, .2, .009], [.085, -.01, .185, .006]], DARK, .004, mode="sub", mirror="x"),
             B("mouth_roof", (0, -.1, .13), (.15, .07, .25), DARK, mode="sub", blend=.008)]
    jaw = [S_("jawbone", [[.105, -.06, -.01, .048], [.082, -.11-drop, .085, .033], [.045, -.125-drop, .17, .03], [0, -.128-drop, .192, .032]], blend=.02, mirror="x"),
           S_("mouth_floor", [[0, -.1, -.02, .06], [0, -.128-drop, .1, .03], [0, -.132-drop, .16, .018]], CD, .025),
           S_("tongue", [[0, -.11-drop*.5, .04, .028], [0, -.107-drop, .14, .025], [0, -.087-drop, .215, .013]], CD, .008),
           B("chin", (0, -.15-drop, .165), (.075, .05, .06), blend=.025)]
    fangs = [S_("fang_up", [[.066, -.062, .196, .019], [.07, -.105, .208, .011], [.068, -.138, .205, .0015]], CL, mirror="x"),
             S_("fang_low", [[.05, -.12-drop, .178, .016], [.053, -.075-drop, .2, .008], [.052, -.052-drop, .2, .0015]], CL, mirror="x")]
    for i, (x, z, y) in enumerate(((.022, .238, -.07), (.092, .14, -.08))):
        fangs.append(S_(f"tooth{i}", [[x, y, z, .013], [x, y-.042, z+.002, .002]], CL, mirror="x"))
    fangs.append(S_("tooth_low", [[.022, -.122-drop, .192, .011], [.022, -.088-drop, .2, .002]], CL, mirror="x"))
    crown = [grp("ears", [S_("leaf", [[.115, .045, -.03, .048], [.2, .11, -.055, .045], [.29, .215, -.085, .002]]),
                          S_("hollow", [[.15, .09, .012, .012], [.205, .132, -.012, .022], [.268, .2, -.052, .002]], DARK, .004, mode="sub")], mirror="x"),
             S_("horn", [[.07, .125, -.015, .043], [.11, .235, -.05, .031], [.115, .3, -.125, .019], [.092, .32, -.215, .002]], CD, .006, mirror="x"),
             S_("chin_tuft", [[0, -.16-drop, .15, .022], [0, -.215-drop, .14, .002]], blend=.012)]
    return grp(n, skull+jaw+fangs+crown, at=at, rotate=list(rot))


def paw(n, at, s=1.0, rot=(0, 0, 0), wrap=0.04, **k):
    """Clawed hand gripping forward and down over an edge: wrist at `at` (the edge is about .1 ahead), four knuckled toes, hooked claws."""
    kids = [ball("pad", [0, 0, .025*s], [.14*s, .085*s, .13*s], C)]
    for i, x in enumerate((-.054, -.018, .018, .054)):
        f = [[x*.7*s, .012*s, .03*s, .03*s], [x*s, .022*s, .095*s, .025*s], [x*1.2*s, -.022*s, .125*s, .019*s], [x*1.25*s, -.065*s-wrap*.3, .122*s, .016*s]]
        kids += [sp(f"toe{i}", f, C, .006*s),
                 sp(f"claw{i}", [[x*1.25*s, -.06*s-wrap*.3, .122*s, .015*s], [x*1.3*s, -.1*s-wrap*.6, .108*s, .009*s], [x*1.3*s, -.125*s-wrap, .08*s, .001]], CD)]
    return grp(n, kids, at=at, rotate=list(rot), **k)


def bat_wing(n, pts, t=.026, **k):
    """Bat wing in the x-y plane: pts = shoulder S, elbow E, wrist W and finger tips (outer to inner). A thin membrane between
    the fingers, its lower edge scalloped, with arm and finger bones standing proud of it."""
    S0, E, W, tips = pts[0], pts[1], pts[2], pts[3:]
    outline = [S0, E, W] + tips
    cx = sum(p[0] for p in outline)/len(outline); cy = sum(p[1] for p in outline)/len(outline)
    def fan(m, a, b, c):
        """Triangular slab a-b-c: a box clipped by three half planes."""
        xs, ys = [p[0] for p in (a, b, c)], [p[1] for p in (a, b, c)]
        g = [box("sheet", [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, 0], [max(xs)-min(xs)+.012, max(ys)-min(ys)+.012, t], CD)]
        for i, (p, q, o) in enumerate(((a, b, c), (b, c, a), (c, a, b))):
            dx, dy = q[0]-p[0], q[1]-p[1]; ln = math.hypot(dx, dy); nx, ny = -dy/ln, dx/ln
            if (o[0]-p[0])*nx+(o[1]-p[1])*ny < 0: nx, ny = -nx, -ny
            off = .5-.006                          # the half plane's box, its face just outside the edge so neighbours overlap
            g.append(box(f"edge{i}", [(p[0]+q[0])/2+nx*off, (p[1]+q[1])/2+ny*off, 0], [4, 1, .2], CD, mode="intersect", rotate=[0, 0, math.degrees(math.atan2(dy, dx))]))
        return grp(m, g)
    ring_ = [E, S0] + tips[::-1]
    web = [fan(f"web{i}", W, a, b) for i, (a, b) in enumerate(zip(ring_, ring_[1:]))]
    edge = tips[::-1]; edge = [S0] + edge
    for i, (p, q) in enumerate(zip(edge, edge[1:])):
        mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2; half = math.dist(p, q)/2; sag = half*.42
        dx, dy = (q[0]-p[0])/(2*half), (q[1]-p[1])/(2*half); nx, ny = -dy, dx
        if (W[0]-mx)*nx+(W[1]-my)*ny > 0: nx, ny = -nx, -ny          # n points out, away from the wrist
        R = (half*half+sag*sag)/(2*sag)
        web.append(cyl(f"scallop{i}", [mx+nx*(R-sag), my+ny*(R-sag), 0], R, .3, CD, axis="z", mode="sub"))
    z = t*.5
    bones = [sp("arm", [[*S0, 0, .06], [*E, z, .04], [*W, z, .036]], C, .012)]
    for i, tip in enumerate(tips):
        m = V(W, tip, .5); ox, oy = m[0]-cx, m[1]-cy
        bones.append(sp(f"finger{i}", [[*W, z, .026], [m[0]+ox*.07, m[1]+oy*.07, z, .019], [*tip, 0, .006]], C, .006))
    bones.append(sp("thumb_claw", [[*W, z, .03], [W[0]+.02, W[1]+.09, z, .018], [W[0]+.08, W[1]+.11, z, .001]], CL, .006))
    return grp(n, web+bones, **k)


def statue_gargoyle():
    y = .24
    base = [box("base", [0, .09, 0], [.82, .18, .86], STONE, round=.04), box("base_cap", [0, .21, 0], [.76, .065, .8], C, round=.03),
            box("base_joint", [0, .09, .1], [.9, .2, .018], JOINT, mode="seam", blend=.016),
            box("base_chip", [-.42, .24, .44], [.15, .15, .15], STONE_D, mode="sub", rotate=[30, 45, 20])]
    # sits on its haunches: pelvis low behind, chest high in front
    body = [ball("chest", [0, .53, .04], [.4, .4, .34], C),
            sp("back", [[0, .27, -.24, .12], [0, .45, -.18, .125], [0, .62, -.06, .15]], C, .09),
            sp("belly", [[0, .26, -.2, .09], [0, .42, -.02, .1]], C, .07),
            ball("pec", [.085, .55, .165], [.17, .15, .1], C, blend=.025, mirror="x"),
            sp("sternum", [[0, .66, .22, .006], [0, .54, .235, .016], [0, .44, .2, .01]], DARK, .006, mode="sub"),
            sp("spine_ridge", [[0, .72, -.14, .022], [0, .56, -.29, .026], [0, .38, -.34, .016]], CL, .03),
            sp("neck", [[0, .63, .02, .14], [0, .8, .12, .105], [0, .88, .18, .09]], C, .06),
            # hind legs: thigh forward and up to the knee, shin back to the heel, long foot
            sp("thigh", [[.12, .3, -.21, .12], [.23, .33, -.06, .1], [.28, .47, .08, .06]], C, .03, mirror="x"),
            sp("shin", [[.28, .46, .09, .062], [.285, .26, -.04, .048], [.27, .1, -.09, .042]], C, .022, mirror="x"),
            sp("foot", [[.27, .08, -.09, .045], [.29, .045, .08, .048]], C, .025, mirror="x"),
            paw("hind_paw", [.29, .06, .1], .9, wrap=0, mirror="x"),
            # front arms straight down to the edge
            sp("arm", [[.175, .66, .05, .1], [.23, .5, .07, .062], [.2, .32, .16, .05]], C, .035, mirror="x"),
            sp("forearm", [[.205, .34, .15, .054], [.18, .2, .25, .058], [.17, .08, .29, .04]], C, .02, mirror="x"),
            ball("shoulder", [.18, .65, .04], [.19, .22, .2], C, blend=.03, mirror="x"),
            paw("front_paw", [.165, .065, .3], 1.05, wrap=.05, mirror="x"),
            sp("tail", [[0, .28, -.3, .06], [.16, .13, -.4, .048], [.4, .1, -.24, .036], [.43, .07, .08, .024], [.4, .05, .24, .012]], C, .012),
            box("tail_barb", [.39, .055, .29], [.085, .04, .1], CD, rotate=[0, 25, 0], cone=0, round=0),
            gargoyle_head("Head", [0, .96, .24], 1.08, (10, 0, 0))]
    wing = bat_wing("Wing", [(.13, .66), (.34, 1.02), (.5, 1.36), (.82, 1.14), (.85, .76), (.66, .52), (.4, .42)], at=[0, 0, -.16], rotate=[0, 12, 0])
    return "Mass: crouching beast, chest, haunches, folded legs, neck, head. Cut: eyes, mouth, sternum. Bat wing: fan membrane, scalloped by cylinder cuts, finger bones over it. One side mirrored.", \
        [L("Stone", base + [grp("Beast", body, at=[0, y, 0]), grp("Wings", [wing], at=[0, y, 0], mirror="x")], .9)]


def wall_blocks(n, W, H, t, rows, c=STONE):
    """Ashlar wall plate, back on z = 0, bottom on y = 0."""
    k = [box("slab", [0, H/2, t/2], [W, H, t], c, round=.02)]
    for i in range(1, rows):
        k.append(box(f"bed{i}", [0, H*i/rows, t], [W+.1, .016, .04], JOINT, mode="sub"))
    for i in range(rows):
        k.append(box(f"head{i}", [(.16 if i % 2 else -.16)*W, H*(i+.5)/rows, t], [.016, H/rows, .04], JOINT, mode="sub"))
    k.append(box("chip", [-W/2, 0, t], [.09, .09, .09], STONE_D, mode="sub", rotate=[30, 45, 20]))
    return grp(n, k)


def corbel_gargoyle():
    t = .12
    wall = wall_blocks("Plate", .56, 1.02, t, 4)
    top = [box("slab_top", [0, 1.035, .38], [.68, .11, .76], C, round=.05),
           box("slab_under", [0, .955, .34], [.6, .065, .68], STONE, round=.04),
           box("slab_joint", [0, 1.035, .38], [.016, .14, .9], JOINT, mode="seam", blend=.012),
           box("slab_chip", [.34, 1.09, .76], [.09, .09, .09], STONE_D, mode="sub", rotate=[30, 45, 20])]
    rib = grp("Rib", [cyl("o", [0, .42, t], .5, .055, STONE, axis="x"), cyl("i", [0, .42, t], .43, .3, STONE, axis="x", mode="sub"),
                      box("keep", [0, .67, t+.3], [.2, .52, .6], STONE, mode="intersect")], at=[.262, 0, 0], mirror="x")
    scroll = [cyl("scroll", [0, .2, .2], .1, .44, C, axis="x", round=.08),
              box("scroll_back", [0, .2, .15], [.38, .18, .1], STONE),
              grp("scroll_eye", [cyl("o", [.225, .2, .2], .068, .03, CD, axis="x"), cyl("i", [.225, .2, .2], .045, .1, CD, axis="x", mode="sub")], mirror="x"),
              ball("scroll_boss", [.225, .2, .2], [.04, .05, .05], C, mirror="x"),
              box("scroll_groove", [.09, .2, .2], [.018, .26, .26], JOINT, mode="seam", blend=.014, mirror="x")]
    beast = [sp("back", [[0, .72, .2, .15], [0, .73, .24, .17], [0, .7, .4, .14]], C),
             sp("neck", [[0, .7, .38, .13], [0, .68, .52, .1], [0, .68, .6, .09]], C, .06),
             ball("chest", [0, .6, .3], [.3, .32, .34], C, blend=.07),
             sp("keel", [[0, .68, .1, .08], [0, .9, .24, .07]], C, .05),
             ball("shoulder", [.16, .7, .3], [.2, .24, .22], C, blend=.035, mirror="x"),
             sp("arm", [[.18, .68, .3, .085], [.255, .5, .2, .056], [.19, .39, .29, .05]], C, .025, mirror="x"),
             sp("forearm", [[.19, .39, .29, .058], [.15, .34, .25, .05], [.13, .31, .24, .04]], C, .02, mirror="x"),
             paw("paw", [.13, .32, .24], 1.05, wrap=.03, mirror="x"),
             gargoyle_head("Head", [0, .69, .68], 1.12, (14, 0, 0), gape=.8)]
    return "Mass: ashlar plate, thick two-step slab, scroll drum. The beast crouches under the slab: back, neck, shoulders, arms, gripping paws, horned head. Cut: joints, eyes, mouth.", \
        [L("Stone", [wall] + top + [rib] + scroll + [grp("Beast", beast, at=[0, -.015, 0])], .9)]


def spout_gargoyle():
    t = .16
    wall = wall_blocks("Block", .62, .8, t, 3)
    beast = [sp("root", [[0, .42, .18, .17], [0, .42, .27, .15]], C),
             sp("neck", [[0, .42, .22, .15], [0, .46, .42, .105], [0, .5, .57, .095], [0, .5, .66, .09]], C, .06),
             sp("throat", [[0, .33, .18, .07], [0, .37, .44, .045], [0, .43, .6, .04]], C, .045),
             ball("shoulder", [.15, .39, .2], [.18, .22, .2], C, blend=.04, mirror="x"),
             sp("arm", [[.17, .38, .2, .075], [.27, .22, .27, .048], [.22, .16, .2, .045]], C, .022, mirror="x"),
             paw("paw", [.215, .17, .19], 1.0, rot=(8, 8, 0), wrap=0, mirror="x"),
             gargoyle_head("Head", [0, .515, .75], 1.1, (8, 0, 0), gape=1.3)]
    wing = bat_wing("Wing", [(.12, .5), (.21, .7), (.27, .86), (.46, .8), (.47, .62), (.33, .5)], t=.022, at=[0, 0, .185], rotate=[0, -8, 0])
    return "Mass: ashlar wall block, dragon neck and shoulders leaning out, paws braced on the wall, small bat wings, horned head with its mouth wide open. Cut: joints, eyes, mouth.", \
        [L("Stone", [wall] + beast + [grp("Wings", [wing], mirror="x")], .9)]


# ---------------------------------------------------------------- tomb
def tomb_effigy():
    W, D = 2.06, .86
    w = [box("plinth", [0, .06, 0], [2.3, .12, 1.08], STONE_D, round=.03),
         box("plinth_step", [0, .155, 0], [2.18, .075, .96], STONE, round=.1),
         box("chest", [0, .495, 0], [W-.08, .63, D-.08], STONE, round=0)]
    # three arched panels a long side, one an end; each a sunk pointed arch with a rosette standing in it
    def panel(n, hw):
        arch = [box("lower", [0, .385, 0], [2*hw, .31, .11], DARK),
                almond("point", [0, .54, 0], hw, .17, .11, DARK)]
        return grp(n, arch, mode="sub")
    def rosette(n):
        return grp(n, [cyl("disc", [0, .48, 0], .118, .05, C, axis="z"),
                       cyl("dish", [0, .48, .03], .094, .034, CD, axis="z", mode="sub"),
                       grp("petals", [ball("petal", [0, .058, 0], [.06, .098, .048], CL)], at=[0, .48, .012], repeat={"radial": 6, "radius": 0, "axis": "z"}),
                       ball("boss", [0, .48, .03], [.052, .052, .05], C)])
    zf = D/2-.04
    w += [grp("long_panels", [panel("p", .22)], at=[0, 0, zf], repeat=lin(3, sx=.62), mode="sub"),
          grp("long_panels_back", [panel("p", .22)], at=[0, 0, -zf], repeat=lin(3, sx=.62), mode="sub"),
          grp("end_panels", [panel("p", .24)], at=[(W-.08)/2, 0, 0], rotate=[0, 90, 0], mode="sub"),
          grp("end_panels2", [panel("p", .24)], at=[-(W-.08)/2, 0, 0], rotate=[0, 90, 0], mode="sub"),
          grp("rosettes", [rosette("r")], at=[0, 0, zf-.04], repeat=lin(3, sx=.62)),
          grp("rosettes_back", [grp("turn", [rosette("r")], rotate=[0, 180, 0])], at=[0, 0, -zf+.04], repeat=lin(3, sx=.62)),
          grp("rosette_end", [rosette("r")], at=[(W-.08)/2-.04, 0, 0], rotate=[0, 90, 0]),
          grp("rosette_end2", [rosette("r")], at=[-(W-.08)/2+.04, 0, 0], rotate=[0, -90, 0])]
    col = [box("base", [0, .215, 0], [.12, .06, .12], C, round=.15), cyl("shaft", [0, .48, 0], .042, .5, CL),
           lathe("cap", [0, .745, 0], [[.042, -.045], [.047, -.02], [.068, .02], [.07, .045]], C)]
    w += [grp("columns", col, at=[.31, 0, D/2-.035], mirror="xz"),
          grp("corner_columns", col, at=[W/2-.04, 0, D/2-.035], mirror="xz"),
          box("frieze", [0, .8, 0], [W+.02, .075, D+.02], C),
          box("lid_cove", [0, .855, 0], [W+.1, .045, D+.1], STONE, round=.4),
          box("lid", [0, .915, 0], [W+.2, .085, D+.2], CL, round=.12),
          box("lid_bed", [0, .975, 0], [W-.04, .045, D-.08], C, round=.3),
          box("lid_joint", [.33, .91, 0], [.016, .2, 1.3], JOINT, mode="seam", blend=.012),
          box("lid_chip", [-1.14, .955, .52], [.1, .1, .1], STONE_D, mode="sub", rotate=[30, 45, 20])]
    # the sleeper: the standing figure laid on its back, head toward -x, built feet at 0 and turned
    a, b = .3, .15
    gown = [[.255, 0], [.2, .12], [.14, .4], [.16, .68], [.185, .9], [.14, 1.1], [.12, 1.2]]
    body = [skirt("Gown", gown, a, b)] + trunk()
    # broad V valleys of varied length that fan out toward the feet, low ridges between them
    for i, (th, th1, rr, d, top) in enumerate(((0, 0, .05, .036, .74), (15, 30, .045, .032, 1.02), (-18, -38, .048, .034, .9), (36, 66, .042, .03, .6),
                                               (-44, -72, .04, .03, .5), (56, 84, .036, .026, .96), (-62, -86, .036, .026, 1.04))):
        body.append(fold(f"fold{i}", gown, a, b, th, th1, -.02, top, rr, d))
    for i, (th, th1, top) in enumerate(((7, 14, .66), (-9, -19, .78), (27, 49, .5), (-31, -55, .42))):
        body.append(fold(f"ridge{i}", gown, a, b, th, th1, .07, top, .026, .014, ridge=True))
    body += [sp("arm", [[.19, 1.4, -.02, .065], [.232, 1.12, .0, .056], [.045, 1.17, .135, .034]], C, .02, mirror="x"),
             sp("sleeve", [[.05, 1.168, .135, .048], [.15, 1.13, .07, .066], [.215, 1.02, .0, .05], [.2, .88, -.03, .014]], C, .03, mirror="x"),
             lathe("belt", [0, 1.04, 0], [[.15, -.03], [.164, 0], [.15, .03]], CD),
             sp("belt_end", [[.03, 1.03, .15, .016], [.04, .8, .152, .014], [.05, .56, .14, .02]], CD, .004),
             joined_hands("Prayer", [0, 1.17, .145], -4),
             sleeper_head("Head", [0, 1.675, .03]),
             sp("hem", [[0, .025, .14, .028], [.13, .025, .132, .03], [.225, .025, .085, .03], [.258, .025, 0, .026]], C, .025, mirror="x"),
             # pointed shoes, toes up
             sp("foot", [[.062, .04, .01, .055], [.064, -.04, .06, .048], [.068, -.045, .17, .016]], C, .008, mirror="x")]
    lay = grp("Effigy", [grp("turned", body, rotate=[-90, 90, 0])], at=[.84, 1.15, 0])
    cushion = [box("cushion", [-.875, 1.035, 0], [.36, .085, .54], CL, round=.7),
               box("cushion_seam", [-.875, 1.035, 0], [.4, .014, .58], JOINT, mode="seam", blend=.01),
               grp("tassel", [ball("knot", [-1.045, 1.035, .265], [.05, .048, .05], C),
                              sp("strands", [[-1.05, 1.025, .27, .014], [-1.075, 1.0, .305, .032], [-1.09, .99, .33, .012]], CD)], mirror="z"),
               grp("tassel_in", [ball("knot", [-.71, 1.035, .265], [.05, .048, .05], C),
                                 sp("strands", [[-.705, 1.025, .27, .014], [-.68, 1.0, .305, .032], [-.665, .99, .33, .012]], CD)], mirror="z")]
    return "Mass: stepped plinth, chest, moulded lid. Cut: eight pointed panels with raised rosettes. Repeats: colonnettes, rosettes. Effigy: the standing robed figure laid on its back, fanning folds, hands pressed together, hair on a tasselled cushion, a dog at the feet.", \
        [L("Stone", w + cushion + [lay, lap_dog()], .88)]


def sleeper_head(n, at):
    """A calm face in strong relief (it is seen from above): brow, straight nose, closed lids, lips; waved hair and a fillet."""
    k = [ball("skull", [0, .012, -.015], [.178, .225, .2], C),
         box("jaw", [0, -.058, .022], [.116, .095, .122], C, round=.75, blend=.035),
         ball("chin", [0, -.105, .078], [.055, .042, .044], C, blend=.02),
         sp("brow", [[-.066, .018, .068, .013], [-.03, .034, .09, .016], [0, .028, .09, .014], [.03, .034, .09, .016], [.066, .018, .068, .013]], C, .016),
         ball("socket", [.036, .004, .1], [.052, .034, .036], C, mode="sub", blend=.012, mirror="x"),
         ball("lid", [.035, -.001, .079], [.042, .025, .027], CL, blend=.005, mirror="x"),
         sp("lashes", [[.015, -.006, .093, .0035], [.035, -.011, .096, .0035], [.055, -.005, .088, .0035]], DARK, .002, mode="sub", mirror="x"),
         sp("nose", [[0, .026, .09, .01], [0, -.022, .109, .013], [0, -.035, .11, .016]], C, .014),
         ball("nostrils", [.014, -.038, .105], [.022, .018, .022], C, blend=.008, mirror="x"),
         ball("upper_lip", [0, -.058, .092], [.05, .018, .028], CL, blend=.006),
         ball("lower_lip", [0, -.075, .087], [.042, .019, .026], CL, blend=.006),
         box("mouth", [0, -.066, .11], [.048, .005, .04], DARK, mode="sub", round=.3),
         sp("hair", [[0, .1, .062, .028], [.07, .068, .05, .032], [.098, .0, .032, .034], [.092, -.075, .025, .036], [.13, -.14, .005, .042], [.13, -.23, .0, .016]], C, .012, mirror="x"),
         sp("locks", [[.012, .128, .03, .007], [.082, .082, .068, .009], [.116, .0, .058, .009], [.112, -.08, .056, .009], [.158, -.15, .03, .009]], DARK, .004, mode="sub", mirror="x"),
         sp("fillet", [[0, .085, .086, .009], [.055, .072, .072, .009], [.095, .048, .04, .009]], CD, .003, mirror="x")]
    return grp(n, k, at=at)


def lap_dog():
    """A small dog lying across the feet, its head up toward the front."""
    x = .985
    k = [sp("body", [[x, 1.06, -.16, .058], [x, 1.058, -.04, .05], [x, 1.065, .07, .058]], C),
         ball("haunch", [x-.005, 1.055, -.14], [.135, .12, .13], C, blend=.02),
         sp("neck", [[x, 1.07, .075, .045], [x-.01, 1.13, .12, .032]], C, .02),
         ball("head", [x-.012, 1.152, .135], [.108, .1, .105], C, blend=.012),
         sp("muzzle", [[x-.014, 1.14, .16, .028], [x-.016, 1.132, .215, .018]], C, .012),
         ball("eye", [x-.045, 1.162, .172], [.017, .014, .017], DARK, mode="sub"),
         ball("eye2", [x+.018, 1.162, .172], [.017, .014, .017], DARK, mode="sub"),
         sp("ear", [[x-.045, 1.185, .125, .022], [x-.07, 1.13, .12, .009]], CD, .004),
         sp("ear2", [[x+.022, 1.185, .125, .022], [x+.047, 1.13, .12, .009]], CD, .004),
         sp("fore", [[x-.045, 1.015, .06, .026], [x-.05, 1.01, .17, .021]], C, .008),
         sp("tail", [[x, 1.04, -.19, .024], [x-.055, 1.015, -.17, .017], [x-.075, 1.012, -.08, .009]], CD, .006)]
    return grp("Dog", k)


WHERE = {"statue_veiled": "props/statues", "statue_monk": "props/statues", "statue_angel": "props/statues", "statue_gargoyle": "props/statues",
         "tomb_effigy": "props/graveyard", "corbel_gargoyle": "architecture/columns", "spout_gargoyle": "architecture/columns"}


if __name__ == "__main__":
    args = sys.argv[1:]
    for i in args or WHERE:
        about, layers = globals()[i]()
        d = here.parents[2]/"fantasy"/WHERE[i]/i/"candidates"; d.mkdir(exist_ok=True)
        mine = [p for p in sorted(d.glob("c*.json")) if "[fa06]" in p.read_text()]
        n = 1
        while (d/f"c{n:02}.json").exists(): n += 1
        out = d/"c02.json" if i in ("statue_monk", "tomb_effigy") else mine[-1] if mine else d/f"c{n:02}.json"
        out.write_text(json.dumps({"about": "[fa06] "+about, "layers": layers}, indent=1))
        print(i, out.stem)
