"""HE01 heroes: Korean haetae statue, Hahoe laughing mask, stone jaguar head.
Usage: python tools/designs/he01.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Carving is draped: a small CPU copy of the field (class Field) finds the surface, so grooves, lids and scales follow it."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, grp, lin, L


def R(v): return [round(float(x), 4) for x in v]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}


# ---------------------------------------------------------------- the field on the CPU
def rot(a):
    x, y, z = np.radians(a); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def euler(M): return R([math.degrees(math.atan2(M[2, 1], M[2, 2])), math.degrees(-math.asin(max(-1, min(1, M[2, 0])))), math.degrees(math.atan2(M[1, 0], M[0, 0]))])
def curve(pts, m=14):
    p = np.array(pts, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); t = np.linspace(0, 1, m)[:, None]; out = []
    for i in range(1, len(q)-2):
        a, b, c, d = q[i-1:i+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(out)
class Field:
    """Distance to a list of balls, splines, boxes and groups, as Geode combines them."""
    def __init__(s, shapes): s.sh = shapes; s.c = {}
    def __call__(s, p): return s.many(s.sh, np.asarray(p, float))
    def many(s, sh, p):
        d = None
        for x in sh:
            if x.get("mode") in ("seam", "paint"): continue
            e = s.one(x, p); k = x.get("blend", 0) or 1e-9; m = x.get("mode", "add")
            if d is None: d = e
            elif m == "add": h = min(1, max(0, .5+.5*(d-e)/k)); d = d*(1-h)+e*h-k*h*(1-h)
            else:
                e = -e if m == "sub" else e; h = min(1, max(0, .5-.5*(d-e)/k)); d = d*(1-h)+e*h+k*h*(1-h)
        return d
    def one(s, x, p):
        if x.get("mirror"): p = np.array([abs(p[0]), p[1], p[2]])
        if "points" in x:
            c = s.c.setdefault(id(x), curve(x["points"])); return float((np.linalg.norm(c[:, :3]-p, axis=1)-np.maximum(c[:, 3], .01)).min())
        q = p-np.array(x["at"])
        if "rotate" in x: q = rot(x["rotate"]).T @ q
        if "children" in x: return s.many(x["children"], q)
        h = np.array(x["size"], float)/2
        if x["brush"] == "sphere": return float((np.linalg.norm(q/h)-1)*h.min())
        if x["brush"] == "cylinder":
            q = q[[1, 0, 2]] if x.get("axis") == "x" else q[[0, 2, 1]] if x.get("axis") == "z" else q
            return max(math.hypot(q[0], q[2])-h[0], abs(q[1])-h[1])
        r = x.get("round", 0)*h.min(); w = np.abs(q)-h+r
        return float(np.linalg.norm(np.maximum(w, 0))+min(w.max(), 0)-r)
    def hit(s, o, d):
        t = 0
        for _ in range(400):
            e = s(o+d*t)
            if e < .0004: break
            t += max(e*.6, .0004)
            if t > 6: raise ValueError(f"ray misses: {o} {d}")
        p = o+d*t; g = np.array([s(p+v)-s(p-v) for v in np.eye(3)*.004]); return p, g/np.linalg.norm(g)
def view(centre, az=0, el=0):
    """Look at `centre` from azimuth az (0 front, 90 the +x side) and elevation el: (a right, b up) -> ray."""
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)])
    u = np.array([math.cos(a), 0, -math.sin(a)]); v = np.cross(d, u); c = np.array(centre, float)
    return lambda x, y: (c+u*x+v*y+d*2, -d)
def round_y(zc, x0=0):
    """Rays towards the upright axis through (x0, zc): (azimuth, y) -> ray."""
    def f(az, y):
        a = math.radians(az); d = np.array([math.sin(a), 0, math.cos(a)]); return np.array([x0, y, zc])+d*2, -d
    return f
def drape(F, n, v, pts, r, c, sink=None, rise=None, taper=True, mirror="x", **k):
    """A spline laid on the surface: sink = a groove that deep, rise = a ridge that high. r may be a list. Tapered ends leave the surface."""
    out = []; m = len(pts)
    for i, p in enumerate(pts):
        q, nn = F.hit(*v(*p)); ri = r[i] if isinstance(r, (list, tuple)) else r; end = taper and i in (0, m-1) and not (mirror and abs(q[0]) < .003)
        o = (ri-(0 if end else sink)) if sink is not None else (.15*rise if end else rise)-ri
        out.append([*(q+nn*o), ri])
    if mirror:
        for q in out:
            if q[0] < 0 or abs(q[0]) < .002: q[0] = 0
    return spl(n, out, c, k.pop("blend", 0), **({"mode": "sub"} if sink is not None else {}), **({"mirror": mirror} if mirror else {}), **k)
def frame(nn, up, tilt=0):
    """Rotation with local z along the normal, local y as near `up` as it goes; tilt lifts the lower (-y) end."""
    z = nn/np.linalg.norm(nn); y = np.array(up, float); y = y-z*(y@z); y /= np.linalg.norm(y); M = np.column_stack([np.cross(y, z), y, z])
    return euler(M @ rot([tilt, 0, 0]))
def curl(n, at, ang, r, d, c, g, turns=1.6, w=.012, start=0, hand=1, **k):
    """Volute: a round boss (axis = local z) with one deep spiral groove round a raised eye."""
    pts = []; m = 11
    for i in range(m):
        t = i/(m-1); a = math.radians(start)+hand*2*math.pi*turns*t; q = r*(1.02-.70*t); pts.append((q*math.cos(a), q*math.sin(a), d/2+w*.15, w*(1-.25*t)))
    return grp(n, [cyl("boss", [0, 0, 0], r, d, c, axis="z", round=.35), spl("spiral", pts, g, w*.4, mode="sub")], at=R(at), rotate=ang, **k)


# ---------------------------------------------------------------- stone jaguar head
def jaguar_head():
    C, G, E = "#a39c8b", "#6f695c", "#b5ae9c"
    mass = [
        ball("cranium", [0, .66, -.04], [.66, .46, .62], C),
        box("neck_block", [0, .42, -.36], [.62, .84, .24], C, round=.25, blend=.07),
        ball("jaw_muscle", [0, .38, -.14], [.70, .62, .42], C, blend=.08),
        ball("muzzle", [0, .53, .30], [.44, .28, .46], C, blend=.07),
        spl("nose_bridge", [(0, .80, .10, .10), (0, .72, .28, .085), (0, .64, .44, .065)], C, .07),
        box("maw", [0, .32, .16], [.47, .42, .56], C, round=.7, blend=.06),
        ball("whisker_pad", [.105, .50, .43], [.25, .22, .26], C, mirror="x", blend=.035),
        spl("cheekbone", [(.17, .54, .24, .06), (.28, .55, .10, .085), (.32, .50, -.08, .09)], C, .06, mirror="x"),
        spl("brow", [(.055, .76, .30, .04), (.14, .825, .24, .06), (.25, .80, .13, .058), (.32, .72, .02, .04)], C, .035, mirror="x"),
        spl("jawbone", [(.25, .20, -.16, .13), (.20, .11, .10, .11), (.12, .10, .36, .095), (0, .10, .46, .09)], C, .05, mirror="x"),
        ball("jaw_floor", [0, .08, .14], [.36, .14, .66], C, blend=.04),
    ]
    F = Field(mass); cy = round_y(.12)
    nose = [ball("nose", [0, .645, .535], [.22, .085, .12], C, blend=.02), ball("nose_wing", [.065, .625, .53], [.10, .10, .11], C, blend=.02, mirror="x")]
    back = view([0, 0, 0], 90); both = lambda p, q, side=0: back(p, q) if side else cy(p, q)      # front points by azimuth, the mouth corner from the side
    lipline = [(0, .435), (25, .44), (50, .45), (-.20, .447, 1), (-.10, .437, 1), (-.01, .415, 1), (.052, .36, 1), (.072, .285, 1), (.052, .212, 1), (-.01, .160, 1), (-.10, .145, 1), (-.20, .143, 1), (50, .142), (25, .14), (0, .14)]
    lip = drape(F, "lip", both, lipline, .034, C, rise=.030, taper=False, blend=.006)
    # the open mouth: one wedge through the whole muzzle, round at its corner
    mouth = grp("mouth", [cyl("corner", [0, .285, .055], .095, 1.2, G, axis="x"), box("upper", [0, .285, .42], [1.2, .15, .76], G, rotate=[-5, 0, 0]),
                          box("lower", [0, .285, .42], [1.2, .15, .76], G, rotate=[4, 0, 0])], mode="sub", blend=.012)
    mouth["children"][1]["at"][1] = .33; mouth["children"][2]["at"][1] = .245
    ve = view([.205, .685, .2], 38, 4)
    ec, en = F.hit(*ve(0, 0))
    eye = [ball("socket", ec+en*.012, [.225, .165, .11], G, mode="sub", blend=.02, mirror="x", rotate=frame(en, [0, 1, 0])),
           ball("eyeball", ec-en*.040, [.172, .172, .172], E, mirror="x"),
           drape(F, "lid_upper", ve, [(-.125, -.035), (-.075, .055), (0, .088), (.08, .055), (.135, -.02)], [.014, .022, .025, .022, .014], C, rise=.026, blend=.008),
           drape(F, "lid_lower", ve, [(-.125, -.035), (-.06, -.078), (.02, -.085), (.09, -.055), (.135, -.02)], [.014, .017, .018, .017, .014], C, rise=.018, blend=.008)]
    for x in eye[:2]: x["at"] = R(x["at"])
    vf = view([0, 0, 0]); vs = view([0, 0, 0], 90); vm = view([.12, .5, .4], 48)
    cuts = [ball("nostril", [.072, .612, .578], [.078, .038, .09], G, mode="sub", blend=.008, mirror="x", rotate=[0, 0, 38]),
            drape(Field(mass+nose), "philtrum", vf, [(0, .585), (0, .53), (0, .47)], .016, G, sink=.016, blend=.008, taper=False, mirror=None)]
    pads = Field(mass+nose)
    for i, (y0, a) in enumerate([(.055, .025), (.021, .012), (-.012, .0)]):
        cuts.append(drape(pads, f"whisker{i}", vm, [(-.075, y0-.02), (-.01, y0+.012), (.06, y0+.018), (.13, y0+a)], .013, G, sink=.012, blend=.006))
    # brow furrows and the rosettes: plate lines sunk in the forehead
    top = view([0, .72, .05], 0, 52); tp = Field(mass)
    cuts += [drape(tp, "furrow1", top, [(.045, -.16), (.075, -.03), (.13, .02), (.24, -.02)], .014, G, sink=.013, blend=.006),
             drape(tp, "crown_line", top, [(0, -.04), (0, .05), (0, .16), (0, .27)], .014, G, sink=.013, blend=.006, mirror=None)]
    for i, (a, b, r) in enumerate([(.075, .095, .055), (.185, .105, .052), (.125, .21, .055)]):
        p, nn = tp.hit(*top(a, b)); ang = frame(nn, [0, 0, -1])
        cuts += [grp(f"rosette{i}", [cyl("ring", [0, 0, 0], r, .07, G, axis="z")], at=R(p), rotate=ang, mode="seam", blend=.013, mirror="x"),
                 ball(f"rosette_eye{i}", R(p), [.045, .045, .03], G, mode="sub", blend=.008, mirror="x", rotate=ang)]
    cuts += [drape(F, "cheek_fold", vs, [(-.27, .495), (-.14, .515), (-.01, .51), (.10, .475)], .015, G, sink=.014, blend=.006), drape(F, "cheek_fold2", vs, [(-.16, .555), (-.05, .572), (.05, .56), (.125, .525)], .015, G, sink=.014, blend=.006),
             drape(F, "chin_scroll", view([0, 0, 0], 40), [(-.13, .035), (-.075, .088), (-.005, .078), (-.005, .032), (-.047, .030), (-.050, .056)], .011, G, sink=.011, blend=.005),
             drape(F, "jaw_line", vs, [(-.36, .06), (-.2, .055), (-.04, .07), (.10, .10)], .014, G, sink=.012, blend=.006)]
    ear = grp("ear", [ball("shell", [0, 0, 0], [.235, .285, .14], C), ball("hollow", [0, -.012, .08], [.145, .19, .14], G, mode="sub", blend=.015),
                      spl("inner_fold", [(-.045, -.08, .03, .020), (-.028, -.01, .025, .016), (-.004, .04, .02, .010)], C, .01)], at=[.275, .865, -.13], rotate=[-10, 30, -32], mirror="x", blend=.03)
    # stacked volutes carved on the side of the neck block
    side = []
    for i, y in enumerate((.70, .44, .18)):
        side.append(curl(f"volute_rear{i}", [.325, y, -.385], [0, 90, 0], .115, .10, C, G, turns=1.35, w=.017, start=180, mirror="x", blend=.008))
    for i, (y, z, r) in enumerate([(.54, -.215, .085), (.32, -.20, .085), (.10, -.21, .085)]):
        side.append(curl(f"volute_front{i}", [.335, y, z], [0, 90, 0], r, .12, C, G, turns=1.25, w=.015, start=0, hand=-1, mirror="x", blend=.008))
    # teeth: pegs set in the jaws, four great fangs in front
    fang = lambda n, p, c=E: spl(n, p, c, 0, mirror="x")
    teeth = [fang("fang_up", [(.135, .47, .445, .044), (.142, .35, .485, .037), (.140, .235, .475, .012)]),
             fang("fang_low", [(.092, .15, .455, .040), (.095, .24, .490, .033), (.092, .335, .49, .011)]),
             ball("incisor_up1", [.030, .405, .515], [.052, .09, .05], E, mirror="x"), ball("incisor_up2", [.082, .405, .50], [.048, .085, .05], E, mirror="x"),
             ball("incisor_low", [.028, .195, .485], [.048, .08, .05], E, mirror="x")]
    upj, loj = [], []
    for i, z in enumerate((.385, .315, .245, .175, .11)):
        x = [.158, .175, .19, .205, .215][i]
        upj.append(ball(f"molar_up{i}", [x, .395-.012*i, z], [.055, .10, .062], E, mirror="x"))
        loj.append(ball(f"molar_low{i}", [x-.012, .187+.004*i, z], [.052, .09, .062], E, mirror="x"))
    tongue = [ball("tongue", [0, .20, .20], [.20, .10, .52], C, blend=.01), box("tongue_groove", [0, .25, .24], [.016, .05, .40], G, mode="sub", blend=.006)]
    flat = [box("flat_back", [0, .5, -.98], [2, 2, 1], C, mode="sub"), box("flat_base", [0, -.49, 0], [2, 1, 3], C, mode="sub")]
    top_lines = box("block_lines", [0, .84, -.36], [.75, .03, .022], G, mode="sub", blend=.006, repeat=lin(1, 1, 2, 0, 0, .10))
    shapes = mass+nose+[lip, mouth, *eye, *cuts, top_lines, ear]+side+teeth+upj+loj+tongue+flat
    return ("Mass: cranium, muzzle, jaw and neck block blended as one carved stone. Cut: open mouth as one wedge through the muzzle, eye sockets, nostrils, ear bowls; whisker, brow and cheek lines draped on the surface; "
            "volutes with one spiral groove. Seam: rosette rings. Added: fangs, molars, eyeballs, lids. Mirror x. Flat back and base to build into a wall.",
            {"schema": 1, "is": "carving", "depicts": "jaguar", "aka": ["jaguar head", "stone jaguar", "big cat head", "temple carving", "stone head"], "setting": ["ruins"], "mount": "ground",
             "layers": {"Stone": {"material": "stone", "finish": ["carved"]}}},
            [L("Stone", [grp("head", shapes)], .85)])


# ---------------------------------------------------------------- hahoe mask
def mask_hahoe():
    W, G, K, CORD = "#a5622f", "#74401f", "#26211f", "#553620"
    mass = [ball("brow_mass", [0, .39, 0], [.43, .46, .34], W), ball("chin_mass", [0, .19, .015], [.31, .38, .30], W, blend=.12)]
    F0 = Field(mass); fr = view([0, 0, 0])
    z = lambda x, y: float(F0.hit(*fr(x, y))[0][2])
    face = mass+[
        ball("lid_bulge", [.092, .392, z(.092, .392)-.012], [.135, .10, .07], W, blend=.025, mirror="x"),
        ball("cheek", [.118, .300, z(.118, .30)-.008], [.16, .13, .12], W, blend=.03, mirror="x"),
        spl("nose_ridge", [(0, .435, z(0, .435)-.004, .022), (0, .36, z(0, .36)+.018, .026), (0, .285, z(0, .285)+.042, .036)], W, .022),
        ball("nose_tip", [0, .268, z(0, .268)+.040], [.082, .070, .085], W, blend=.015),
        ball("nose_wing", [.043, .268, z(.043, .268)+.018], [.060, .062, .075], W, blend=.012, mirror="x"),
        ball("lip_mound", [0, .19, z(0, .19)-.02], [.25, .11, .08], W, blend=.04)]
    F = Field(face)
    hollow = grp("hollow", [ball("in_top", [0, .39, -.02], [.375, .405, .29], G), ball("in_low", [0, .19, -.005], [.255, .325, .25], G, blend=.12)], mode="sub")
    clip = box("rim_plane", [0, .3, -.5], [2, 2, 1], G, mode="sub")
    band = grp("hair_band", [ball("o", [0, .39, 0], [.446, .478, .30], K), ball("i", [0, .345, .10], [.418, .468, .60], K, mode="sub", blend=.004),
                             ball("in_top", [0, .39, -.02], [.375, .405, .29], G, mode="sub"), clip])
    def up(n, pts, r, h, c=W, **k): return drape(F, n, fr, pts, r, c, rise=h, **k)
    def cut(n, pts, r, s, **k): return drape(F, n, fr, pts, r, k.pop("c", G), sink=s, blend=k.pop("blend", .004), **k)
    brow = up("brow", [(0, .405), (.035, .432), (.075, .472), (.118, .476), (.158, .440), (.192, .395)], [.016, .020, .022, .021, .017, .011], .013, K, taper=False)
    lids = [up("lid_fold", [(.028, .372), (.05, .408), (.090, .427), (.132, .408), (.165, .362)], [.010, .012, .013, .012, .010], .010, blend=.006)]
    # laughing eye: a crescent hole, the space between two leaning circles
    eye = grp("eye", [grp("crescent", [cyl("outer", [0, -.024, 0], .062, .5, G, axis="z"), cyl("inner", [0, -.054, 0], .068, .6, G, axis="z", mode="sub")], at=[.091, .357, .1], rotate=[0, 0, -4])], mode="sub", mirror="x", blend=.004)
    lines = [cut("wrinkle1", [(0, .463), (.04, .492), (.09, .522), (.14, .508), (.178, .462)], .011, .008),
             cut("wrinkle2", [(0, .505), (.045, .533), (.09, .553), (.13, .545), (.162, .510)], .011, .007),
             cut("under_eye", [(.046, .333), (.085, .349), (.135, .337), (.182, .298)], .011, .009),
             cut("laugh1", [(.054, .310), (.09, .325), (.135, .311), (.180, .270)], .011, .009),
             drape(F, "flap_line", view([0, 0, 0], 45), [(.080, .245), (.100, .212), (.104, .175), (.092, .145)], .011, G, sink=.009, blend=.004),
             drape(F, "crow", view([0, 0, 0], 62), [(-.03, .372), (.02, .362), (.07, .335)], .011, G, sink=.009, blend=.004), drape(F, "crow2", view([0, 0, 0], 62), [(-.025, .340), (.02, .325), (.06, .295)], .011, G, sink=.009, blend=.004),
             drape(F0, "nasolabial", fr, [(.075, .262), (.100, .250), (.128, .230), (.146, .200), (.152, .168), (.146, .135)], [.018, .021, .021, .018, .014, .011], G, sink=.014, blend=.006, taper=False),
             ball("nostril", [.027, .240, z(.027, .24)+.035], [.028, .022, .05], G, mode="sub", blend=.004, mirror="x")]
    # the jaw opening: flaps of the cheeks run down both sides of it; its top is the smiling upper lip
    opening = grp("jaw_opening", [S("cylinder", "oval", [0, .09, .1], [.284, 1, .40], G, axis="z"), cyl("lip_arc", [0, .49, .1], .287, 1.2, G, axis="z", mode="sub"), box("below", [0, -.088, .1], [1, .4, 1], G)], mode="sub", blend=.006)
    lip_u = up("lip_upper", [(0, .214), (.045, .218), (.085, .232), (.122, .256)], [.013, .012, .011, .010], .011, blend=.004, taper=False)
    upper = face+[hollow, clip, *lids, lip_u, brow, band, eye, *lines, opening]
    jawpiece = [mass[0], mass[1], ball("chin", [0, .072, z(0, .10)-.045], [.17, .12, .10], W, blend=.04)]
    J = Field(jawpiece)
    lower = jawpiece+[hollow, clip,
        drape(J, "lip_lower", fr, [(0, .128), (.04, .135), (.078, .157), (.108, .196)], [.016, .015, .012, .010], W, rise=.013, taper=False, blend=.005),
        drape(J, "chin_line", fr, [(0, .098), (.04, .101), (.075, .116), (.098, .142)], .012, G, sink=.010, blend=.006),
        grp("fit", [S("cylinder", "tongue", [0, .09, .1], [.270, 1, .386], G, axis="z"), box("chin_part", [0, -.095, .1], [1, .4, 1], G)], mode="intersect", blend=.006),
        cyl("smile", [0, .272, .1], .124, 1.2, G, axis="z", mode="sub", blend=.004)]
    cord = []
    a, na = F.hit(*fr(.147, .158)); b, nb = J.hit(*fr(.113, .150)); mid = (a+b)/2+(na+nb)/2*.008
    cord.append(spl("jaw_tie", [(*(a-na*.02), .010), (*(a+na*.006), .011), (*mid, .011), (*(b+nb*.006), .011), (*(b-nb*.02), .010)], CORD, 0, mirror="x"))
    zc = .035
    cord += [spl("side_cord", [(.196, .375, zc, .011), (.222, .372, zc+.012, .010), (.232, .33, zc+.01, .010), (.232, .22, zc+.004, .010), (.236, .125, zc, .010)], CORD, 0, mirror="x"),
             ball("knot_top", [.216, .378, zc+.010], [.034, .034, .034], CORD, mirror="x"), ball("knot", [.236, .122, zc], [.038, .042, .038], CORD, mirror="x"),
             spl("tail_out", [(.236, .12, zc, .011), (.248, .075, zc+.004, .011), (.252, .03, zc, .010)], CORD, 0, mirror="x"), spl("tail_in", [(.236, .12, zc, .011), (.226, .075, zc+.006, .011), (.222, .045, zc+.004, .010)], CORD, 0, mirror="x")]
    return ("Mass: an egg of two blended balls, hollowed from behind and cut flat at the rim. Added: cheeks, lids, nose blended in; black brows and hair band raised. Cut: crescent eyes through the shell, laugh lines draped on the face. "
            "The jaw is a separate piece: the same egg clipped to a tongue shape that hangs in the jaw opening on two cords. Mirror x.",
            {"schema": 1, "is": "mask", "depicts": "face", "aka": ["laughing man", "laughing mask", "wooden mask", "dance mask", "theatre mask"], "setting": ["theatre"], "mount": "wall", "scale": 2,
             "layers": {"Wood": {"material": "wood", "finish": ["carved", "painted"]}, "Wood_jaw": {"material": "wood", "finish": ["carved"]}, "Rope": {"material": "rope"}},
             "parts": {"jaw": {"layers": ["Wood_jaw"], "joint": "hinge", "pivot": R([0, .128, (a[2]+b[2])/2]), "axis": [1, 0, 0]}}},
            [L("Wood", [grp("face", upper)], .5), L("Wood_jaw", [grp("jaw", lower)], .5), L("Rope", cord, .85)])


# ---------------------------------------------------------------- haetae
def statue_haetae():
    C, G, E = "#7f7a6e", "#4b473f", "#98917f"
    body = [
        ball("rump", [0, .37, -.25], [.46, .50, .46], C),
        spl("torso", [(0, .40, -.22, .20), (0, .52, -.03, .195), (0, .66, .12, .18), (0, .84, .14, .15)], C, .06),
        ball("chest", [0, .56, .17], [.40, .42, .30], C, blend=.06),
        ball("mane_mass", [0, .80, .0], [.34, .50, .32], C, blend=.05),
        ball("shoulder", [.145, .55, .12], [.20, .34, .27], C, blend=.04, mirror="x"),
        ball("haunch", [.185, .335, -.15], [.23, .40, .42], C, blend=.025, mirror="x"),
        ball("shin", [.215, .20, .02], [.17, .17, .36], C, blend=.03, mirror="x"),
        spl("foreleg", [(.155, .54, .16, .105), (.175, .36, .245, .085), (.18, .20, .28, .080)], C, .04, mirror="x"),
        ball("forepaw", [.18, .165, .325], [.205, .15, .23], C, blend=.02, mirror="x"),
        ball("hindpaw", [.225, .16, .14], [.19, .14, .22], C, blend=.02, mirror="x")]
    toes = []
    for nm, x0, z0 in (("fore", .18, .40), ("hind", .225, .205)):
        for i, (dx, dz) in enumerate([(-.075, -.03), (-.026, .008), (.026, .008), (.075, -.03)]):
            toes += [spl(f"{nm}_toe{i}", [(x0+dx*.8, .205, z0+dz-.07, .024), (x0+dx, .185, z0+dz, .030), (x0+dx*1.03, .142, z0+dz+.03, .026)], C, .004, mirror="x"),
                     ball(f"{nm}_claw{i}", R([x0+dx*1.03, .130, z0+dz+.052]), [.026, .036, .040], E, mirror="x")]
    head = [
        ball("skull", [0, .955, .12], [.43, .36, .42], C, blend=.03),
        ball("muzzle", [0, .895, .32], [.35, .16, .25], C, blend=.04),
        ball("cheek", [.155, .905, .22], [.15, .17, .20], C, blend=.03, mirror="x"),
        spl("jawbone", [(.165, .85, .08, .075), (.150, .750, .20, .066), (.10, .720, .36, .060), (0, .718, .405, .058)], C, .03, mirror="x"),
        ball("jaw_floor", [0, .725, .24], [.28, .11, .32], C, blend=.03)]
    base = body+head; F = Field(base); B = Field(body); H = Field(head)
    nose = [ball("nose", [0, .955, .425], [.13, .10, .12], C, blend=.02), ball("nose_wing", [.062, .935, .43], [.095, .08, .09], C, blend=.012, mirror="x"),
            spl("bridge", [(0, 1.05, .27, .045), (0, 1.0, .37, .04)], C, .03)]
    mouth = grp("mouth", [cyl("corner", [0, .822, .20], .030, 1, G, axis="x"), box("roof", [0, .826, .40], [1, .050, .40], G, rotate=[-8, 0, 0]), box("floor", [0, .797, .40], [1, .050, .40], G, rotate=[9, 0, 0])], mode="sub", blend=.008)
    cy = round_y(.16)
    lips = [drape(H, "lip", cy, [(0, .868), (25, .868), (50, .872), (68, .866), (82, .832), (74, .775), (50, .748), (25, .742), (0, .742)], .020, C, rise=.016, taper=False, blend=.008),
            drape(H, "smile_fold", cy, [(38, .925), (60, .918), (82, .885), (97, .830), (90, .765)], .013, G, sink=.012, blend=.006)]
    teeth = [ball(f"tooth_up{i}", R(p), [.038, .055, .036], E, mirror="x") for i, p in enumerate([(.020, .85, .425), (.058, .85, .415), (.135, .85, .335), (.150, .848, .29)])]
    teeth += [ball(f"tooth_low{i}", R(p), [.036, .046, .036], E, mirror="x") for i, p in enumerate([(.020, 0.766, .428), (.056, 0.766, .418), (.125, 0.769, .335), (.145, 0.774, .29)])]
    teeth += [spl("fang", [(.098, .865, .392, .024), (.102, .825, .402, .020), (.102, .778, .40, .010)], E, 0, mirror="x"), ball("tongue", [0, .78, .30], [.15, .05, .24], C)]
    ve = view([.105, 1.0, .28], 24, 6); ec, en = F.hit(*ve(0, 0)); ang = frame(en, [0, 1, 0])
    eyes = [grp("lid", [cyl("o", [0, 0, 0], .072, .07, C, axis="z", round=.5), cyl("i", [0, 0, .03], .050, .2, G, axis="z", mode="sub", blend=.008)], at=R(ec+en*.006), rotate=ang, mirror="x", blend=.006),
            ball("eyeball2", R(ec+en*.008), [.098, .098, .098], E, mirror="x"),
            ball("pupil", R(ec+en*.008+np.array([.09, .05, .99])*.049), [.036, .036, .030], G, mode="sub", blend=.004, mirror="x"),
            spl("brow", [(.030, 1.045, .345, .026), (.075, 1.088, .315, .034), (.150, 1.082, .255, .034), (.205, 1.02, .19, .028), (.215, .965, .165, .020)], C, .012, mirror="x")]
    ear = grp("ear", [cyl("disc", [0, 0, 0], .082, .06, C, axis="z", round=.6), cyl("bowl", [0, 0, .035], .053, .05, G, axis="z", mode="sub", blend=.010), ball("knob", [0, 0, .008], [.052, .052, .05], C)], at=[.222, .985, .055], rotate=[0, 68, 0], mirror="x", blend=.012)
    horn = [spl("horn", [(0, 1.10, .16, .048), (0, 1.165, .115, .032), (0, 1.20, .055, .013)], C, .02)]
    # mane: snail curls behind the jaw and down the nape
    mane = []
    vs = view([0, 0, 0], 90)
    for i, (zz, y, r, t) in enumerate([(.055, .845, .058, 0), (-.015, .925, .056, 0), (.015, .735, .056, 0), (-.075, .82, .054, 0)]):
        p, nn = F.hit(*vs(-zz, y)); mane.append(curl(f"mane{i}", p-nn*.004, frame(nn, [0, 1, 0]), r, .055, C, G, turns=1.3, w=.0125, start=90*i, mirror="x", blend=.005))
    for i, (y, zz) in enumerate([(1.00, -.09), (.89, -.075), (.78, -.10)]):
        p, nn = F.hit(np.array([.045, y, -2.]), np.array([0, 0, 1.])); mane.append(curl(f"nape{i}", p-nn*.004, frame(nn, [0, 1, 0]), .050, .055, C, G, turns=1.3, w=.0125, start=90*i, mirror="x", blend=.005))
    beard = [spl("beard_mid", [(0, .72, .36, .040), (0, .655, .375, .032), (0, .60, .40, .012)], C, .01), spl("beard_side", [(.07, .72, .335, .036), (.075, .66, .35, .028), (.055, .612, .375, .011)], C, .008, mirror="x")]
    # scales: tilted plates in staggered rows, each lying on the surface with its lower edge free
    scales = []
    def plate(n, v, a, b, s, up): 
        p, nn = B.hit(*v(a, b)); scales.append(ball(n, R(p+nn*.004), [s, s*1.12, .030], C, mirror="x", rotate=frame(nn, up, 13)))
    k = 0; ax0, ax1 = np.array([0, .62, -.06]), np.array([0, .36, -.32]); w = (ax1-ax0)/np.linalg.norm(ax1-ax0); vv = np.array([0, -w[2], w[1]])
    for row in range(6):                 # sections across the back: rays out from the spine line, staggered
        o = ax0+(ax1-ax0)*row/5
        for th in ((17, 49, 81), (33, 65, 97))[row % 2]:
            d = math.sin(math.radians(th))*np.array([1, 0, 0])+math.cos(math.radians(th))*vv
            plate(f"scale{k}", lambda *_: (o+d*2, -d), 0, 0, .112, -w); k += 1
    vsh = view([0, 0, 0], 82)
    for j, (a, b) in enumerate([(-.17, .545), (-.095, .55), (-.02, .555), (-.135, .475), (-.06, .48), (-.17, .405), (-.10, .41)]): plate(f"shoulder_scale{j}", vsh, a, b, .088, [0, 1, 0])
    vh = view([.2, .34, -.15], 90, 10)
    hp, hn = B.hit(*vh(.02, .03)); scales.append(curl("haunch_whorl", hp-hn*.004, frame(hn, [0, 1, 0]), .098, .06, C, G, turns=1.6, w=.014, start=200, mirror="x", blend=.006))
    tail = [spl("tail_mid", [(0, .27, -.44, .06), (0, .44, -.485, .085), (0, .60, -.475, .062), (0, .74, -.41, .012)], C, .02),
            spl("tail_side", [(.05, .27, -.43, .05), (.105, .40, -.465, .062), (.125, .52, -.46, .044), (.105, .63, -.41, .011)], C, .006, mirror="x"),
            spl("tail_low", [(.09, .24, -.40, .045), (.165, .32, -.42, .046), (.195, .41, -.41, .030), (.185, .48, -.37, .010)], C, .006, mirror="x")]
    T = Field(tail); vbk = view([0, 0, 0], 180)
    tcut = [drape(T, "plume_line", vbk, [(0, .32), (0, .45), (0, .58), (0, .69)], .013, G, sink=.012, blend=.005, mirror=None)]
    collar = [drape(Field(base+beard), "collar", round_y(.08), [(a, y) for a, y in ((0, .575), (30, .585), (60, .605), (90, .625), (120, .64), (150, .645), (180, .645))], .020, E, rise=.022, taper=False)]
    cp, cn = Field(base).hit(*view([0, 0, 0])(0, .555))
    bell = [ball("bell", R(cp+cn*.028), [.105, .105, .105], E), box("bell_slit", R(cp+cn*.05+np.array([0, -.03, 0])), [.075, .014, .10], G, mode="sub")]
    slab = [box("slab", [0, .055, -.02], [.62, .11, 1.02], C, round=.06), box("slab_line", [0, .055, -.02], [.7, .012, 1.1], G, mode="seam", blend=.008)]
    slab = [grp("slab", slab)]
    beast = grp("beast", body+head+toes+nose+[lips[0], mouth]+teeth+eyes+[lips[1], ear]+horn+mane+scales+tail+tcut+beard+collar+[grp("bell", bell)]
                +[ball("nostril", [.050, .932, .475], [.038, .036, .05], G, mode="sub", blend=.006, mirror="x")])
    return ("Mass: rump, torso, chest, legs and head blended as one carved stone on a slab. Cut: grinning mouth as one wedge, nostrils, pupils, brow and smile lines draped on the surface. Added: tilted scale plates on back and flank, snail curls for the mane, whorls on haunch and shoulder, "
            "plumed tail, single horn, collar with bell. Mirror x.",
            {"schema": 1, "is": "statue", "depicts": "haetae", "aka": ["guardian beast", "lion dog", "haechi", "stone lion", "fire eating dog"], "setting": ["palace"], "mount": "ground",
             "layers": {"Stone": {"material": "granite", "finish": ["carved"]}}},
            [L("Stone", slab+[beast], .85)])


TYPES = {"statue_haetae": "korean/props/statues", "mask_hahoe": "korean/props/masks", "jaguar_head": "latin_american/architecture/carvings"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/he01/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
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
