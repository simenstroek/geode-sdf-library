"""HE42 Chinese showpieces with dragons and roof beasts: ridge end (chiwen), ridge with a file of beasts, upturned roof corner, beam head, dragon column, relief of two dragons.
Usage: python tools/designs/he42.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)

Built on the dragon kit of he41. New here:
wrap(shapes, r0, rm) bends a flat relief (x along, y up, z out) round an upright column; beast(kind) small glazed roof figures looking along +z, 1 unit high, seated on y 0:
bird, dragon, lion, horse (winged), fish (dragon fish), bull."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame, curve, rot, euler
from sh23 import M, tags, bx, rod, count, floor, eave_disc, drip_tile, sin, cos, OCH, OCH_D, OCH_L, MARBLE, MARBLE_D, TIMB
from he41 import DR, MB, dhead, dbody, dleg, cloud, scroll, pearl, lock, clean
from he29 import band

GL = lambda: M("roof_tile", finish=["glazed"])
JT = "#7d5015"                       # joints in the ochre glaze
def drop(k, *names): return [q for q in k if not any(q["name"].startswith(n) for n in names)]
def lift(k, dz): return [{**q, "points": [[a, b, c+dz, r] for a, b, c, r in q["points"]]} if "points" in q else {**q, "at": [q["at"][0], q["at"][1], q["at"][2]+dz]} for q in k]
def whisk(k, f=1.25, m=.019):
    """Thicker whiskers: their ends came loose at small sizes."""
    return [{**q, "points": [[a, b, c, max(r*f, m)] for a, b, c, r in q["points"]]} if q["name"] == "whisker" else q for q in k]
def disc(n, at, r):
    """Round eave tile end facing +z without a radial repeat (quick to build inside repeated groups): rim, sunk field, four petals, boss."""
    return grp(n, [cyl("disc", [0, 0, 0], r, .05, OCH, axis="z", round=.08), cyl("field", [0, 0, .028], r*.76, .024, OCH_D, axis="z", mode="sub"), ball("petals", [0, 0, .010], [r*1.36, r*.40, .030], OCH_L), ball("petals2", [0, 0, .010], [r*.40, r*1.36, .030], OCH_L), cyl("boss", [0, 0, .016], r*.24, .028, OCH, axis="z", round=.4)], at=R(at))
def flipx(k):
    """The mirror image in x of a list of shapes (all brushes used here are symmetric themselves)."""
    out = []
    for q in k:
        q = dict(q)
        for a in ("at", "from", "to"):
            if a in q: q[a] = [-q[a][0], *q[a][1:]]
        if "points" in q: q["points"] = [[-a, *b] for a, *b in q["points"]]
        if "rotate" in q: a, b, c = q["rotate"]; q["rotate"] = [a, -b, -c]
        if "children" in q: q["children"] = flipx(q["children"])
        out.append(q)
    return out
def wrap(k, r0, rm):
    """Bend a flat relief round the y axis: x is measured at radius rm, z = 0 lies on radius r0."""
    out = []; deg = math.degrees; P = lambda x, y, z: ((r0+z)*math.sin(x/rm), y, (r0+z)*math.cos(x/rm))
    for q in k:
        q = dict(q)
        if "points" in q:
            p = np.array(q["points"], float); span = np.abs(np.diff(p[:, 0])).sum()
            if span > .5*rm: c = curve(p); m = max(len(p), math.ceil(span/(rm*.42))+1); p = c[np.linspace(0, len(c)-1, m).round().astype(int)]
            q["points"] = [R((*P(*a[:3]), a[3])) for a in p]
        else:
            th = deg(q["at"][0]/rm); at = R(P(*q["at"]))
            if "axis" in q: g = {x: q.pop(x) for x in ("mode", "blend") if x in q}; q = grp(q["name"], [{**q, "at": [0, 0, 0], "blend": 0}], at=at, rotate=R([0, th, 0]), **g)
            else: q["at"] = at; q["rotate"] = euler(rot([0, th, 0]) @ rot(q.get("rotate", [0, 0, 0])))
        out.append(q)
    return out

# ================================================================ beam head
WD = dict(C="#744a32", G="#3c2417", D="#855638", E="#b58d63", F="#5b3825")
def beam_dragon():
    P = WD; s = .84; y0 = .47; z0 = .235; h, w = .40, .28          # head: skull at (0, y0, z0)
    X = dict(mirror="x"); k = drop(dhead(P), "horn", "tine", "mane", "whisker", "crest", "beard")
    H = lambda n, pts, c=P["D"], b=.004, **q: spl(n, pts, c, b, **q)
    k += [H("horn", [(.085, .200, .05, .050), (.120, .300, -.06, .046), (.130, .315, -.22, .040), (.135, .330, -.38, .031), (.140, .400, -.50, .012)], P["E"], .01, **X), H("tine", [(.125, .305, -.16, .034), (.165, .390, -.24, .025), (.175, .450, -.25, .011)], P["E"], .008, **X)]
    k += [H(f"crest{i}", [(0, y, z, .050), (0, y+.075, z-.09, .040), (0, y+.085, z-.21, .012)], b=.008) for i, (y, z) in enumerate(((.225, .06), (.195, -.08)))]
    # flame locks run back along the beam's sides, in two waves each
    for i, (y, l, dy) in enumerate(((.165, .62, .055), (.075, .80, .02), (-.02, .66, -.025), (-.115, .78, -.03), (-.205, .56, -.055))):
        k += lock(f"mane{i}", [(.175, y, -.02), (.215, y+.035+dy*.4, -.16), (.212, y-.030+dy*.8, -.02-l*.50), (.200, y+.028+dy, -.02-l*.78), (.180, y-.012+dy*1.1, -.02-l)], .046, P, side=(.8, .25, 0), **X)
    k += [q for i, l in enumerate((((.13, -.29, .10), (.150, -.37, .03), (.145, -.44, -.08)), ((.115, -.32, .23), (.130, -.41, .17), (.120, -.48, .06)), ((.080, -.32, .36), (.085, -.42, .31), (.075, -.50, .21)), ((.028, -.30, .48), (.030, -.40, .45), (.022, -.49, .36)))) for q in lock(f"beard{i}", l, .038, P, line=False, **X)]
    k += [H("whisker", [(.120, .055, .60, .032), (.200, .090, .57, .030), (.255, .050, .48, .027), (.262, -.045, .38, .025), (.262, -.060, .24, .023), (.262, .0, .14, .014)], P["D"], .004, **X)]
    yb = y0-.215; out = [bx("beam", -w/2, w/2, yb, yb+h, -.80, z0+.02, P["C"], .04), box("scarf", [0, yb+h/2, -.47], [1, 1, .010], P["G"], mode="seam", blend=.007),
                         bx("band", -w/2-.014, w/2+.014, yb-.014, yb+h+.014, -.60, -.545, P["D"], .1), grp("Head", k, at=[0, y0, z0], size=s)]
    about = (f"Mass: a squared beam .28 x .40 (the section of beam_painted_chinese), its back end flat and square at z -.80 so that a beam goes on; underside at y {yb-.032:.3f}, top at {yb-.032+h:.3f}. The front end is carved: a dragon head in the round, a little larger than the timber, jaws apart round a dark throat, fangs, tongue, "
             "eyes under a lumpy brow, horns laid back on the beam's top, five long flame locks in waves along each side, beard and whiskers. A raised band and a joint behind the carving. One side built and mirrored.")
    return about, tags("beam", ["dragon beam", "dragon head", "beam end", "carved beam", "rafter end", "temple beam"], "surface", {"Wood": M("lumber", finish=["carved"])}, setting=["temple", "palace"], depicts="dragon"), [L("Wood", [grp("All", out, at=[0, -.032, 0])], .65)]

# ================================================================ relief
def relief_dragons():
    P = MB; W, H = 1.20, .825; sc = .5; zf = .075
    slab = [bx("slab", -W, W, 0, 2*H, -.10, .10, P["C"], .04)]
    for i, (e, z, c) in enumerate(((.115, .072, P["C"]), (.150, .045, P["C"]), (.185, .012, "#a9a59a"))): slab.append(bx(f"step{i}", -W+e, W-e, e, 2*H-e, z, .5, c, mode="sub"))
    slab.append(grp("bead", [bx("o", -W+.196, W-.196, .196, 2*H-.196, -.02, .040, P["D"], .2), bx("i", -W+.222, W-.222, .222, 2*H-.222, -.5, .5, P["D"], mode="sub")]))
    zf = .012; k = []
    # the left dragon climbs: head high, body in an S, tail along the foot of the panel
    a = [(-.84, .40, .120), (-1.10, .62, .130), (-1.46, .60, .142), (-1.66, .28, .148), (-1.48, -.06, .148), (-1.12, -.20, .146), (-.84, -.44, .140), (-.60, -.74, .126), (-.22, -.90, .100), (.14, -.92, .070), (.40, -.86, .036)]
    k += [grp("Body_l", dbody(a, P, -1, .015, step=1.38, t0=.22, fin=2.1, belly=1.5, fl=-.03)), *dleg("l_fore", [(-1.30, .60), (-1.42, .88), (-1.18, .98), (-1.04, .96)], -10, P, r=.092, cl=.13), *dleg("l_fore2", [(-1.36, -.10), (-1.02, .10), (-.80, .0), (-.64, -.06)], -15, P, r=.092, cl=.14, elbow=110),
          *dleg("l_hind", [(-.78, -.60), (-1.12, -.80), (-1.36, -.70), (-1.48, -.62)], 150, P, r=.092, cl=.13), *dleg("l_hind2", [(-.40, -.86), (-.32, -.56), (-.12, -.46), (-.01, -.45)], 0, P, r=.080, cl=.12)]
    k += [grp("Head_l", [grp("h", [*drop(dhead(P), "incisor", "bridge2", "molar", "tine_front", "beard3", "whisker"), spl("whisker", [(.120, .055, .60, .034), (.150, .100, .72, .030), (.100, .060, .84, .026), (.060, .100, .96, .018)], P["E"], .004, mirror="x")], rotate=[0, 90, 0])], at=[-.62, .42, .0], rotate=[0, 0, -8], size=.64)]
    # the right dragon dives: head low and tilted up, tail along the top
    b = [(.94, -.14, .120), (1.14, -.44, .130), (1.46, -.52, .142), (1.68, -.24, .148), (1.56, .10, .148), (1.30, .28, .146), (1.26, .58, .140), (1.06, .84, .126), (.70, .92, .100), (.36, .84, .070), (.10, .90, .034)]
    k += [grp("Body_r", dbody(b, P, 1, .015, step=1.38, t0=.22, fin=2.1, belly=1.5, fl=-.03)), *dleg("r_fore", [(1.20, -.50), (.98, -.74), (.80, -.64), (.70, -.56)], 135, P, r=.092, cl=.13), *dleg("r_fore2", [(1.56, -.42), (1.44, -.78), (1.22, -.92), (1.08, -.95)], 185, P, r=.088, cl=.12, elbow=-20),
          *dleg("r_hind", [(1.28, .46), (1.60, .52), (1.74, .34), (1.80, .22)], -70, P, r=.090, cl=.11), *dleg("r_hind2", [(.80, .90), (.70, .60), (.50, .52), (.38, .52)], 190, P, r=.082, cl=.12, elbow=20)]
    k += [grp("Head_r", [grp("h", [*drop(dhead(P), "incisor", "bridge2", "molar", "tine_front", "beard3", "whisker"), spl("whisker", [(.120, .055, .60, .034), (.150, .100, .72, .030), (.100, .060, .84, .026), (.060, .100, .96, .018)], P["E"], .004, mirror="x")], rotate=[0, -90, 0])], at=[.74, -.02, .0], rotate=[0, 0, -16], size=.64)]
    k += [*pearl("pearl", .02, .16, .135, P, (95, 150, 215, 30)), cloud("cloud1", -.44, .98, .85, P, 8), cloud("cloud2", .30, -.44, .72, P, 175)]
    cr = [cloud("c0", 0, .0, 1.15, P, 180, tail=False), *[q for sx, h, a0 in ((1, -1, 60), (-1, 1, 120)) for q in scroll(f"arm{sx}", sx*.285, -.185, .095, h, a0, None, P)+scroll(f"tip{sx}", sx*.430, -.330, .070, h, a0, None, P)]]
    cx, cy = (W-.222)/sc-.21, (H-.222)/sc-.21
    top = grp("ct", [grp("c", cr, at=[cx, cy, 0], rotate=[0, 0, -45])], mirror="x")
    k += [top, grp("bottom", [top], rotate=[0, 0, 180])]
    rel = grp("Relief", k+[box("behind", [0, 0, -2.04], [9, 9, 4], P["G"], mode="sub")], at=[0, H, zf], size=sc)
    about = ("Mass: a marble slab 2.40 x 1.65, .20 thick, standing upright, faces +z; back flat, ends square. Cut: a frame in two steps, a sunk field, a bead round it. Relief, half round: two five-clawed dragons on either side of a flaming pearl. The left one climbs, head high, tail along the foot; the right one dives, head low and tilted up, tail along the top; "
             "bodies of even thickness with rows of scales, belly plates, back fin and tufted tail. Clouds between them and a group of curls in each corner (one, mirrored and turned).")
    return about, tags("relief", ["dragon relief", "two dragons and a pearl", "carved panel", "dragon wall", "marble panel", "chinese carving"], "wall", {"Marble": M("marble", finish=["carved"])}, setting=["palace", "temple"], depicts="dragon"), [L("Marble", slab+[rel], .6)]

# ================================================================ column
def column_dragon():
    P = MB; H = 3.4; sc = .86; Rs = .225; r0 = Rs/sc; rm = r0+.13
    C, D = P["C"], P["D"]
    col = [bx("plinth", -.36, .36, 0, .11, -.36, .36, C, .06), cyl("bead", [0, .125, 0], .325, .045, D, round=.5),
           lathe("drum", [0, .27, 0], [[.285, -.14], [.325, -.105], [.345, -.05], [.345, .0], [.325, .055], [.285, .10], [.262, .14]], C), grp("lotus", [ball("petal", [0, 0, 0], [.150, .20, .07], D, rotate=[-12, 0, 0])], at=[0, .265, 0], repeat=rad(12, .325)),
           cyl("ring", [0, .42, 0], .262, .045, D, round=.5), lathe("shaft", [0, 1.80, 0], [[Rs+.02, -1.40], [Rs+.002, -1.34], [Rs, -.6], [Rs-.004, .4], [Rs-.012, 1.34], [Rs+.008, 1.40]], C),
           cyl("neck", [0, 3.15, 0], .245, .045, D, round=.5), lathe("bowl", [0, 3.23, 0], [[.222, -.07], [.235, -.03], [.27, .02], [.30, .07]], C), bx("abacus", -.31, .31, 3.29, H, -.31, .31, C, .06)]
    # path in flat units: x round the column, y up, from the neck down to the tail
    yh = 3.27; path = [(.0, yh-.05, .108), (.10, yh-.24, .118), (.34, yh-.40, .126)]; x, y = .34, yh-.40; turns = 1.85; n = 16; L_ = turns*2*math.pi*rm; y1 = .80
    for i in range(1, n+1):
        q = i/n; path.append((x+L_*q, y+(y1-y)*q, float(np.interp(q, (0, .15, .65, .85, 1), (.126, .134, .130, .095, .036)))))
    slope = (y1-y)/L_; Y = lambda xx: y+(xx-x)*slope; c = 2*math.pi*rm
    b = dbody(path, P, 1, .070, step=1.34, t0=.20, fin=2.1, belly=1.55, fl=.0)
    b[0]["points"][0][2] += .16; b[0]["points"][1][2] += .06
    def leg(n, x0, pts, aim, **q): return dleg(n, [(x0+a, Y(x0)+d) for a, d in pts], aim, P, z=.03, **q)
    k = [*b, *leg("fore", .62, [(0, -.02), (.10, -.36), (.36, -.44), (.50, -.38)], 40, r=.088, cl=.13), *leg("fore2", 2.35, [(0, .05), (.22, .34), (.50, .30), (.62, .20)], -40, r=.088, cl=.13, elbow=140),
         *leg("hind", 3.35, [(0, -.04), (-.16, -.34), (.06, -.52), (.20, -.52)], 5, r=.088, cl=.13), *leg("hind2", 4.05, [(0, .05), (.24, .32), (.50, .28), (.62, .18)], -40, r=.080, cl=.12, elbow=130)]
    for i, (xx, dy, s, t) in enumerate(((1.45, .62, .62, 10), (1.95, -.62, .58, -15), (3.0, .60, .60, 12), (4.75, .62, .60, 5), (5.25, -.42, .62, 0))): k.append(cloud(f"cloud{i}", xx, Y(xx)+dy, s, P, t, tail=i % 2 == 0))
    for i, (xx, yy, s, t) in enumerate(((x+L_-1.35, .78, .70, 0), (x+L_+.95, .80, .66, 0), (2.1, yh-.12, .66, 0))): k.append(cloud(f"low{i}", xx, yy, s, P, t))
    k.append(grp("Pearl", pearl("pearl", 0, 0, .10, P, (70, 130, 10)), at=[-.45, yh-.75, .02]))
    k = wrap(k, r0, rm)
    k.append(grp("Head", whisk(dhead(P)), at=R([.05, yh, r0+.30]), rotate=[10, 24, 0], size=.60))
    drg = grp("Dragon", k, size=sc)
    about = ("Mass: a white marble column 3.4 m high on the axis (bays of 3 m), square plinth and abacus, a turned drum with twelve lotus petals (one, repeated), shaft .225 radius. High relief: one dragon winds round it in an even coil, two turns, tail at the foot, head in the round at the top turned out to the front. "
             "Its body keeps its thickness and tapers only at the tail; rows of tilted scales, belly plates on the lower edge, fin on the upper, four legs with five claws that grip the shaft, clouds and a flaming pearl between the coils. The relief is drawn flat and bent round the shaft.")
    return about, tags("column", ["dragon column", "dragon pillar", "marble column", "carved pillar", "coiled dragon", "temple column"], "ground", {"Marble": M("marble", finish=["carved"])}, setting=["temple", "palace"], depicts="dragon"), [L("Marble", col+[drg], .6)]

# ================================================================ roof beasts (glazed clay, 1 unit high, looking along +z)
def beast(kind, P=DR):
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; X = dict(mirror="x"); s_ = lambda n, pts, c=C, b=.02, **k: spl(n, pts, c, b, **k)
    def eyes(x, y, z, d=.075): return [ball("eye", [x, y, z], [d]*3, E, **X), ball("pupil", [x+d*.30, y, z+d*.30], [d*.5]*3, G, **X)]
    def sit(ch=1., hoof=False):
        return [s_("trunk", [(0, .20, -.22, .185*ch), (0, .36, -.10, .180*ch), (0, .54, .03, .165*ch), (0, .68, .07, .125*ch)]), ball("haunch", [.150, .175, -.15], [.21, .34, .40], C, blend=.02, **X), ball("hind_foot", [.185, .050, .07], [.13, .10, .24], C, blend=.01, **X),
                s_("foreleg", [(.100*ch, .50, .10, .080), (.112*ch, .27, .175, .058), (.108*ch, .07, .19, .056)], **X),
                *([cyl("hoof", [.108*ch, .045, .20], .075, .09, G, round=.15, **X)] if hoof else [ball("paw", [.108*ch, .050, .235], [.135, .10, .18], C, blend=.01, **X), box("toes", [.108*ch, .05, .32], [.055, .07, .09], G, mode="seam", blend=.012, **X)])]
    def flame(pts, r=.06): return lock("tail", pts, r, P, side=(1, 0, 0))
    if kind == "lion":
        return sit(1.08)+[ball("skull", [0, .80, .13], [.33, .32, .32], C), grp("curls", [ball("curl", [0, 0, 0], [.145, .145, .17], D)], at=[0, .80, .085], repeat=rad(9, .185, "z")), grp("curls2", [ball("curl", [0, 0, 0], [.15, .15, .15], D)], at=[0, .78, -.02], repeat=rad(7, .13, "z")),
                          box("muzzle", [0, .735, .275], [.24, .17, .17], C, round=.6, blend=.02), box("mouth", [0, .700, .34], [.30, .034, .16], G, mode="sub"), ball("nose", [0, .805, .345], [.12, .075, .07], D), s_("brow", [(.02, .875, .275, .030), (.10, .895, .245, .036), (.15, .86, .18, .02)], D, .005, **X), *eyes(.085, .835, .265),
                          ball("ear", [.165, .945, .06], [.10, .12, .06], C, **X), ball("bell", [0, .545, .215], [.11, .11, .09], E), *flame([(0, .16, -.38), (0, .40, -.50), (0, .60, -.40), (0, .74, -.47)], .085)]
    if kind == "bull":
        return sit(1.12, True)+[ball("hump", [0, .69, -.04], [.30, .26, .28], C, blend=.03), s_("head", [(0, .82, .10, .135), (0, .755, .25, .110), (0, .680, .37, .088)]), box("mouth", [0, .640, .44], [.3, .026, .12], G, mode="sub"), ball("nostril", [.045, .705, .450], [.045, .045, .04], G, mode="sub", **X),
                                s_("horn", [(.09, .90, .08, .050), (.215, .925, .08, .046), (.290, 1.02, .10, .034), (.265, 1.13, .13, .012)], E, .004, **X), ball("ear", [.195, .815, .06], [.17, .085, .06], C, rotate=[0, 0, -18], **X), ball("poll", [0, .93, .10], [.17, .11, .15], D), *eyes(.110, .820, .215, .07),
                                s_("dewlap", [(0, .62, .22, .045), (0, .50, .225, .050), (0, .38, .18, .03)], D, .01), *flame([(0, .14, -.38), (0, .34, -.46), (0, .54, -.36), (0, .64, -.42)], .055)]
    if kind == "horse":
        w = [ball(f"feather{i}", [.170, y, z], [.060, .13, l], D if i % 2 else E, rotate=[a, 0, 0], **X) for i, (y, z, l, a) in enumerate(((.46, -.12, .40, 12), (.555, -.17, .46, 28), (.655, -.20, .48, 44)))]
        return sit(.95, True)+[s_("neck", [(0, .62, .05, .13), (0, .80, .07, .105), (0, .93, .13, .095)]), s_("head", [(0, .935, .12, .098), (0, .86, .27, .080), (0, .775, .39, .066)]), box("mouth", [0, .735, .43], [.3, .024, .12], G, mode="sub"), ball("nostril", [.035, .800, .445], [.04, .04, .04], G, mode="sub", **X), *eyes(.075, .925, .195, .062),
                                s_("ear", [(.050, 1.0, .09, .040), (.065, 1.08, .085, .034), (.070, 1.14, .10, .010)], C, .004, **X), *[ball(f"mane{i}", [0, y, z], [.075, .16, .15], D) for i, (y, z) in enumerate(((1.0, .03), (.885, -.03), (.765, -.065), (.645, -.10)))], *w, *flame([(0, .16, -.38), (0, .36, -.48), (0, .54, -.42), (0, .66, -.52)], .070)]
    if kind == "dragon":
        k = sit(.92)+[s_("neck", [(0, .62, .06, .125), (0, .80, .01, .105), (0, .93, .06, .095)]), s_("head", [(0, .955, .07, .110), (0, .925, .20, .078), (0, .905, .36, .066)]), s_("jaw", [(0, .865, .10, .070), (0, .795, .22, .050), (0, .780, .33, .038)], C, .01), ball("nose", [0, .950, .400], [.14, .085, .10], D), *eyes(.075, .985, .160, .07),
                      s_("brow", [(.025, 1.02, .22, .024), (.085, 1.045, .16, .032), (.115, 1.02, .06, .015)], D, .004, **X), s_("horn", [(.050, 1.03, .06, .036), (.085, 1.14, -.02, .032), (.095, 1.20, -.14, .012)], E, .004, **X), s_("fang", [(.045, .88, .38, .022), (.045, .80, .385, .010)], E, 0, **X),
                      *[q for i, (y, l) in enumerate(((.95, .27), (.85, .25))) for q in lock(f"mane{i}", [(.085, y, .04), (.140, y+.01, -.07), (.150, y+.06, -l)], .045, P, line=False, **X)], *[ball(f"belly{i}", [0, .44+.095*i, .200-.018*i-.02*(i == 3)], [.20, .11, .06], E, rotate=[-12, 0, 0]) for i in range(4)],
                      *[box(f"fin{i}", [0, y, z], [.045, .12, .12], D, rotate=[a, 0, 0]) for i, (y, z, a) in enumerate(((.78, -.10, 45), (.62, -.12, 40), (.45, -.23, 32), (.28, -.37, 25)))]]
        return k+flame([(0, .10, -.38), (0, .24, -.52), (0, .42, -.50), (0, .56, -.60)], .055)
    if kind == "fish":
        p = [(0, .34, .26, .150), (0, .28, .08, .195), (0, .24, -.12, .190), (0, .36, -.32, .135), (0, .62, -.36, .085), (0, .78, -.28, .055)]; k = [s_("body", p, C), ball("snout", [0, .39, .34], [.24, .20, .24], C, blend=.03), box("mouth", [0, .355, .46], [.34, .045, .18], G, mode="sub", rotate=[-8, 0, 0]), ball("lip", [0, .43, .44], [.17, .06, .07], D), *eyes(.110, .465, .325, .085)]
        for i, (y, z, r) in enumerate(((.32, .10, .19), (.27, -.03, .195), (.27, -.16, .185), (.33, -.27, .155), (.47, -.345, .11))):
            for a in ((62, 105) if i % 2 else (40, 84)): d = np.array([sin(a), cos(a), 0.]); k.append(ball(f"scale{i}{a}", R(np.array([0, y, z])+d*r*.90), R([r*.95, r*.95, r*.30]), D if i % 2 else E, rotate=frame(d, (0, .5*(i > 2), 1) if i < 4 else (0, -1, .2), 16), **X))
        k += [ball("fin", [.215, .185, .15], [.06, .15, .26], D, rotate=[-20, -25, -25], **X), *[ball(f"dorsal{i}", [0, y, z], [.05, .18, .17], D, rotate=[a, 0, 0]) for i, (y, z, a) in enumerate(((.52, .04, -30), (.49, -.12, -25), (.53, -.28, -10)))],
              s_("tail_lobe", [(0, .74, -.30, .060), (0, .92, -.13, .070), (0, 1.08, .06, .014)], E, .01), s_("tail_lobe2", [(0, .74, -.30, .060), (0, .95, -.36, .070), (0, 1.13, -.34, .014)], E, .01), s_("tail_mid", [(0, .74, -.30, .05), (0, .92, -.25, .055), (0, 1.02, -.17, .02)], D, .01), box("seat", [0, .05, -.03], [.24, .14, .46], C, round=.3)]
        return k
    # the lead bird: a cock-like phoenix, wings folded, plumes standing up behind
    k = [s_("body", [(0, .60, .16, .115), (0, .42, .11, .180), (0, .36, -.08, .180), (0, .42, -.24, .110)]), s_("neck", [(0, .58, .15, .120), (0, .76, .15, .090), (0, .87, .18, .088)]), s_("beak", [(0, .875, .25, .058), (0, .855, .34, .040), (0, .81, .39, .012)], E, .006), *eyes(.070, .895, .215, .06),
         *[ball(f"comb{i}", [0, y, z], [.055, .14, .10], D, rotate=[a, 0, 0]) for i, (y, z, a) in enumerate(((.965, .23, 25), (.985, .15, 0), (.955, .075, -30)))], ball("wattle", [0, .775, .275], [.055, .12, .07], D),
         *[ball(f"wing{i}", [.165, y, z], [.075, .15, l], D if i % 2 else E, rotate=[a, 0, 0], **X) for i, (y, z, l, a) in enumerate(((.50, -.02, .34, 0), (.42, -.08, .40, 4), (.335, -.13, .40, 8)))], *[ball(f"ruff{i}", [0, .60-.075*i, .245+.022*i], [.20, .11, .07], D, rotate=[-10, 0, 0]) for i in range(3)],
         s_("leg", [(.085, .26, .03, .070), (.085, .10, .05, .050)], C, .01, **X), ball("foot", [.090, .040, .11], [.12, .08, .23], E, **X), box("toes", [.090, .04, .20], [.05, .06, .10], G, mode="seam", blend=.010, **X)]
    for i, (x, dy, dz) in enumerate(((0, 1.12, -.40), (.075, 1.0, -.52), (.14, .82, -.60))): k += lock(f"plume{i}", [(x*.5, .42, -.22), (x*.9, .42+(dy-.42)*.35, dz*.95), (x, .42+(dy-.42)*.75, dz*1.02), (x*1.15, dy, dz*.72)], .062, P, side=(1, 0, 0), **(X if x else {}))
    return k

def ridge_profile(x0, x1):
    """The ridge of roof_glazed_yellow along x: foot at y 0 (y 1.14 of the roof section), middle at z 0, top of the roll at .425."""
    return [bx("ridge_base", x0, x1, 0, .22, -.105, .105, OCH), bx("ridge_band", x0, x1, .215, .26, -.12, .12, OCH_L, .1), cyl("ridge_roll", [(x0+x1)/2, .325, 0], .10, x1-x0, OCH, axis="x")]
def ridge_beasts():
    X0 = .75; th = 39.; y0 = .16; z0 = .06            # a strip of tiled slope on both sides, slope as at the top of the roof section
    row = grp("row", [cyl("roll", [0, .012, .19], .072, .46, OCH, axis="z", round=.02), cyl("collar", [0, .012, .24], .082, .035, OCH_L, axis="z", round=.15), disc("disc", [0, .012, .425], .092)], repeat=None)
    row.pop("repeat")
    strip = grp("slope", [bx("pan", -X0, X0, -.075, 0, -.05, .39, OCH_D), bx("course", -X0, X0, -.03, .014, -.05, .20, OCH), grp("rows", [row], repeat=lin(5, 1, 1, .30)), grp("drips", [drip_tile("drip", [0, -.015, .385], .20, .19, OCH, OCH_D, OCH_L)], repeat=lin(6, 1, 1, .30))], at=[0, y0, z0], rotate=[th, 0, 0])
    tiles = grp("Tiles", [grp("Slopes", [strip], mirror="z"), *ridge_profile(-X0, X0), box("under", [0, -.62, 0], [4, 1.0, .20], OCH_D, mode="sub"), box("joint", [0, .33, 0], [.008, .5, .5], JT, mode="seam", blend=.010, repeat=lin(3, 1, 1, .50)), bx("ends", -X0, X0, -2, 2, -2, 2, OCH, mode="intersect")])
    out = [tiles]
    for i, (kd, s) in enumerate((("bird", .31), ("dragon", .315), ("lion", .325), ("horse", .315), ("fish", .315), ("bull", .32))): out.append(grp(kd.capitalize(), beast(kd), at=[.605-.248*i, .413, 0], rotate=[0, 90, 0], size=s))
    ymin = y0-(.39*sin(th))-.19*cos(th)
    about = (f"Glazed clay. Mass: 1.5 m of roof ridge, ends flat at x +-.75 so that copies and the roof run on: the same ridge as on roof_glazed_yellow (base .21 wide, band, roll of radius .10; its foot is at y 1.14 there and at y {-ymin:.3f} here), with a strip of the slope on both sides, 39 degrees, five round tiles at the .30 pitch, petal end discs and pointed drips (one strip mirrored, tiles repeated). "
             "On the roll a file of six fired figures looks along +x: a crested bird leads, then a horned dragon, a curly lion, a winged horse, a dragon fish with its tail up and a bull; each modelled once, eyes, manes and scales in the same glaze.")
    return about, tags("roof_ridge", ["ridge beasts", "roof figures", "roof guardians", "glazed ridge", "roof charms", "chinese roof"], "roof", {"Tile": GL()}, setting=["temple", "palace"], depicts="animal"), [L("Tile", [grp("All", out, at=[0, round(-ymin, 3), 0])], .3)]

# ================================================================ ridge end
def ridge_end_dragon():
    P = DR; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; T = .19; Z = dict(mirror="z")
    flat = lambda n, pts, w, c=C: band(n, [(x, y, 0) for x, y, r in pts], w, .1, c, ax=2)
    def fl(n, pts, w, c=C):       # a tapering sweep with two flat faces, w thick
        p = np.array(pts); lo, hi = p[:, :2].min(0)-.4, p[:, :2].max(0)+.4; m = (lo+hi)/2; return grp(n, [spl("sweep", [(x, y, 0, r) for x, y, r in pts], c), box("faces", [*m, 0], [*(hi-lo), w], c, mode="intersect", round=.06)])
    def rim(n, pts, z, r, c, side):   # a raised rim along one edge of a sweep whose faces lie at +-z
        cv = curve([(x, y, 0, q) for x, y, q in pts]); out = []; I = np.linspace(2, len(cv)-3, 9).round().astype(int)
        for i in I: d = cv[i+2, :2]-cv[i-2, :2]; d /= np.linalg.norm(d); o = np.array([-d[1], d[0]])*side; out.append((*(cv[i, :2]+o*(math.sqrt(max(0, cv[i, 3]**2-z*z))-r*.75)), z, r))
        return spl(n, out, c, **Z)
    body = [bx("foot", -.52, .50, 0, .085, -T-.045, T+.045, C, .05), bx("foot_step", -.495, .475, .08, .125, -T-.022, T+.022, D, .1), bx("block", -.46, .16, .10, .74, -T, T, C, .05), cyl("shoulder", [-.20, .70, 0], .26, 2*T, C, axis="z", round=.04), bx("back_edge", -.500, -.44, .125, .60, -T*.62, T*.62, D, .1)]
    tail = [(-.20, .62, .26), (-.36, .84, .175), (-.445, 1.03, .130), (-.41, 1.20, .118), (-.28, 1.265, .112)]
    body += [fl("Tail", tail, .20), rim("rim_out", tail, .10, .017, D, 1), rim("rim_in", tail, .10, .017, D, -1), grp("curl_end", [cyl("boss", [0, 0, 0], .118, .27, C, axis="z", round=.08), spl("spiral", [(.112*(1-.075*i)*cos(20-50*i), .112*(1-.075*i)*sin(20-50*i), .138, .015) for i in range(11)], G, 0, mode="sub", **Z)], at=[-.265, 1.245, 0])]
    for i, (x, y) in enumerate(((-.41, .79), (-.29, .79), (-.45, .89), (-.35, .89), (-.445, .985), (-.445, 1.08), (-.42, 1.165))): body.append(ball(f"bead{i}", [x, y, .10], [.072, .072, .05], E, **Z))
    horn = [(.06, .78, .120), (.115, .93, .100), (.115, 1.07, .075), (.06, 1.18, .042), (.00, 1.235, .013)]
    body += [fl("Fin", horn, .12, C), rim("fin_rim", horn[:3]+[(.085, 1.13, .062)], .06, .015, D, -1), rim("fin_rim2", horn[:3]+[(.085, 1.13, .062)], .06, .015, D, 1)]
    # the upper head from the kit, in the round, looks along +x over the ridge; lower jaw apart, one flank on each side of the ridge
    s = .80; yh = .655; xh = .06; up_ = drop(dhead(P), "jaw", "lip", "fang", "molar", "tongue", "beard", "throat", "whisker", "horn", "tine", "cheek", "crest", "mane3", "mane4")
    B_ = lambda n, pts, c=C, b=.004, **k: spl(n, pts, c, b, **k); X = dict(mirror="x")
    up_ += [ball("cheek", [.165, -.10, .02], [.24, .30, .30], C, blend=.04, **X), B_("lip", [(0, -.030, .640, .030), (.085, -.030, .610, .030), (.150, -.060, .50, .030), (.175, -.090, .36, .030), (.200, -.130, .24, .032), (.225, -.230, .15, .034), (.235, -.36, .13, .030)], D, .006, **X),
            B_("fang", [(.150, -.055, .555, .038), (.178, -.150, .570, .030), (.182, -.235, .550, .010)], E, **X), *[B_(f"tooth{i}", [(.180+.008*i, -.10-.018*i, .42-.10*i, .034), (.192+.006*i, -.185-.018*i, .42-.10*i, .012)], E, **X) for i in range(3)],
            B_("horn", [(.105, .200, .02, .044), (.200, .300, -.10, .040), (.240, .330, -.26, .032), (.245, .420, -.36, .012)], E, .008, **X)]
    head = grp("Head", up_, at=[xh, yh, 0], rotate=[0, 90, 0], size=s)
    jaw = [bx("jaw_block", .10, .47, .08, .215, -T-.01, T+.01, C, .06), cyl("jaw_tip", [.47, .165, 0], .075, 2*T+.02, C, axis="z", round=.08), cyl("jaw_curl", [.485, .235, 0], .048, 2*T+.03, D, axis="z", round=.12), cyl("jaw_curl_eye", [.485, .235, T+.02], .020, .03, G, axis="z", mode="sub", **Z),
           spl("jaw_lip", [(.155, .345, .205, .030), (.175, .250, .206, .032), (.27, .222, .204, .028), (.42, .215, .204, .024)], D, .004, **Z), *[spl(f"low{i}", [(x, .20, .165, .034), (x+.008, .20+h, .165, .011)], E, **Z) for i, (x, h) in enumerate(((.405, .17), (.325, .11), (.25, .10)))]]
    for i, (a, b, c) in enumerate((((.34, .175, .185), (.24, .105, .205), (.12, .150, .205)),)): jaw += lock(f"beard{i}", [a, b, c], .040, P, line=False, side=(0, 0, 1), **Z)
    # scrolls over both faces
    sp = lambda *a, **k: scroll(*a, P, z=T-.02, th=.09, **k)
    curls = [*sp("s0", -.215, .42, .130, 1, 200, None), *sp("s1", -.375, .275, .085, -1, 60, None), *sp("s2", -.215, .215, .075, 1, 120, None), *sp("s3", -.385, .585, .080, 1, 20, None), *sp("s4", -.03, .205, .062, -1, 90, None)]
    for i, l in enumerate((((-.12, .17), (-.075, .30), (-.05, .40), (-.09, .52)), ((.04, .17), (.03, .30), (.06, .40), (.05, .50)), ((-.44, .17), (-.36, .16), (-.29, .165), (-.27, .30)), ((-.35, .36), (-.375, .43), (-.40, .47), (-.345, .52)))): curls += lock(f"wisp{i}", [(*q, T) for q in l], .030, P, line=i < 2, side=(0, 0, 1))
    relief = grp("Curls", curls, mirror="z")
    slot = bx("ridge_slot", -.02, 1, -.1, .445, -.130, .130, G, mode="sub")
    nub = [fl("Back_curl", [(-.42, .40, .10), (-.49, .49, .085), (-.525, .60, .060), (-.505, .70, .028)], .16, D), cyl("back_boss", [-.505, .345, 0], .060, .20, D, axis="z", round=.1)]
    about = ("Glazed clay, a flat body .38 thick standing on a stepped foot, 1.05 wide and 1.35 high; both faces alike (built once, mirrored in z). It bites the ridge: the mouth opens to +x and is cut out .26 wide and .445 high, .30 deep, so that the ridge of roof_glazed_yellow (.24 wide, .425 high from its foot at y 1.14) runs in between the two flanks of the lower jaw, "
             "under the upper jaw with its fangs. Head in the round with brow, eyes, horns and flame locks; behind it the back rises into a tail that curls forward, with raised rims, bosses and a spiral end; a pointed fin stands over the brow; spiral clouds on both faces. Turn it half round for the other end.")
    return about, tags("ridge_end", ["chiwen", "dragon ridge end", "roof dragon", "ridge ornament", "roof finial", "owl tail"], "roof", {"Tile": GL()}, setting=["temple", "palace"], depicts="dragon"), [L("Tile", [grp("All", [*body, *nub, relief, head, *jaw, slot, floor(OCH_D)])], .3)]

# ================================================================ roof corner
def roof_corner_upturned():
    """Built with the hip along local +z: one slope, folded by the mirror in x; the whole then turned so that the corner looks to -x +z."""
    P = DR; A0 = -.95; ZE, YR, YE = .98, 1.22, .30; LIFT, OUT = .46, .30; W = ZE+OUT-A0
    B = ZE-A0; hh = YR-YE; ch = math.hypot(B, hh); sg = .150; RS = ch*ch/(8*sg)+sg/2
    zc, yc = (A0+ZE)/2+hh/ch*(RS-sg), (YR+YE)/2+B/ch*(RS-sg)              # centre of the slope's arc
    be = ZE+OUT-zc; e0 = math.sqrt(RS**2-(ZE-zc)**2); e1 = e0-LIFT; ax = W/math.sqrt(1-(e1*e1+be*be)/RS**2)
    def ys(x, z, g=0): return yc-math.sqrt(max(0, (RS+g)**2*(1-((x-A0)/(ax+g))**2)-(z-zc)**2))
    ell = lambda n, g, c, **k: ball(n, R([A0, yc, zc]), R([2*(ax+g), 2*(RS+g), 2*(RS+g)]), c, **k)
    Rp = W*W/(2*OUT); ze = lambda x: ZE+(x-A0)**2/(2*Rp)
    ext = lambda c, o=0: grp("extent", [bx("b", A0, 2, -1, 3, A0, 2, c), cyl("swing", [A0, 1, ZE-o+Rp], Rp, 8, c, mode="sub")], mode="intersect")
    deck = [grp("deck", [ell("low", .07, OCH_D), ell("top", 0, OCH_D, mode="sub"), ext(OCH_D)])]
    rows, ends = [], []; xs = [A0+.15+.30*i for i in range(7)]
    for i, x in enumerate(xs):
        z1 = ze(x); z0 = max(A0, x-.25); zs = np.linspace(z0, z1, 5 if z1-z0 > 1.2 else 4 if z1-z0 > .6 else 3); rows.append(spl(f"row{i}", [(x, ys(x, z)+.012, z, .072) for z in zs], OCH))
        yaw = math.degrees(math.atan((x-A0)/Rp)); ends.append(grp(f"end{i}", [disc("disc", [0, 0, 0], .092)], at=R([x, ys(x, z1)+.012, z1+.015]), rotate=R([0, -yaw*.0, 0])))
    drips = []
    for i in range(1, 7): x = A0+.30*i; z1 = ze(x); drips.append(grp(f"drip{i}", [box("plate", [0, -.045, 0], [.20, .10, .045], OCH), box("point", [0, -.09, 0], [.141, .141, .045], OCH, rotate=[0, 0, 45]), ball("bud", [0, -.085, .022], [.085, .085, .035], OCH_L)], at=R([x, ys(x, z1)-.01, z1-.005]), rotate=R([0, 0, math.degrees(math.atan2(ys(x+.1, z1)-ys(x-.1, z1), .2))])))
    drips.append({**drips[0], "name": "drip0", "at": R([A0, ys(A0, ZE)-.01, ZE-.005])})
    tile = [*deck, grp("rolls", rows+[box("courses", [0, 1, A0+.275], [9, 8, .006], JT, mode="seam", blend=.013, repeat=lin(1, 1, 9, 0, 0, .276))]), *ends, *drips]
    TL = "#8a5a3c"
    wood = [grp("boards", [ell("low", .105, TL), ell("top", .06, TL, mode="sub"), ext(TL, .07)])]
    # rafters: straight ones at the .5 pitch of the roof section, then a fan towards the corner
    for i, (xa, za, xb) in enumerate(((-.70, -.6, -.70), (-.42, -.35, -.40), (-.20, -.1, -.10), (-.02, .1, .20), (.14, .25, .48), (.28, .38, .74), (.40, .48, .97))):
        zb = ze(xb)-.09; g = .15; wood.append(rod(f"rafter{i}", (xa, ys(xa, za, g), za), (xb, ys(xb, zb, g), zb), .046, TIMB, .06))
    wood += [bx("plate", A0, .90, .10, .26, .60, .74, TIMB, .06), spl("fascia", [(x, ys(x, ze(x)-.05, .10), ze(x)-.05, .034) for x in np.linspace(A0-.2, ze(1.27), 6)], TL)]
    fold = lambda n, k, c: grp(n, [grp("half", [grp("turned", flipx(k+[bx("end", A0, 3, -1, 4, A0, 3, c, mode="intersect")]), rotate=[0, 45, 0])], mirror="x")])
    # hip ridge in the plane x' = 0; d runs along it
    q2 = math.sqrt(2); yh = lambda d: ys(d/q2, d/q2); d0 = A0*q2; dc = (ZE+OUT)*q2
    ds = np.linspace(d0-.15, dc-.02, 8); base = [(0, yh(max(d, d0)), d) for d in ds]
    def sweep(n, off, w, r, c, tip): p = [(x, y+off, z) for x, y, z in base]+tip; return band(n, p, w, r, c)
    yt = yh(dc-.02); hip = [sweep("hip_wall", .02, .20, .15, OCH, [(0, yt+.10, dc+.12), (0, yt+.22, dc+.22)]), sweep("hip_band", .165, .25, .030, OCH_L, [(0, yt+.27, dc+.13), (0, yt+.42, dc+.25)])]
    top = [(x, y+.245, z) for x, y, z in base]; end = [(0, yt+.36, dc+.16), (0, yt+.56, dc+.32), (0, yt+.80, dc+.40), (0, yt+.98, dc+.38)]
    hip += [spl("hip_roll", [(*p, .085) for p in top]+[(*p, r) for p, r in zip(end, (.082, .070, .052, .030))], OCH), ball("tip", [0, yt+1.0, dc+.36], [.085, .085, .11], OCH_L)]
    for i, d in enumerate((-.95, -.50, -.05, .40, .85, 1.30)): sl = math.degrees(math.atan2(yh(d+.05)-yh(d-.05), .1)); hip.append(cyl(f"collar{i}", R([0, yh(d)+.245, d]), .097, .045, OCH_L, round=.2, rotate=R([90-sl, 0, 0])))
    zd = dc+.225; hip += [cyl("corner_disc", R([0, yt+.10, zd]), .115, .06, OCH, axis="z", round=.08), cyl("corner_ring", R([0, yt+.10, zd]), .085, .068, OCH_D, axis="z"), cyl("corner_ring2", R([0, yt+.10, zd]), .070, .076, OCH_L, axis="z", round=.1), ball("corner_boss", R([0, yt+.10, zd+.03]), [.07, .07, .05], OCH_D)]
    figs = []
    for kd, d, s in (("bird", 1.52, .30), ("lion", 1.20, .30), ("horse", .88, .30)): sl = math.degrees(math.atan2(yh(d-.1)-yh(d+.1), .2)); figs.append(grp(kd.capitalize(), beast(kd), at=R([0, yh(d)+.312, d]), rotate=R([sl*.8, 0, 0]), size=s))
    dg = .42; yb = yh(dg)+.30; hd = drop([{**q, "points": [[a, b, c, max(t, .024)] for a, b, c, t in q["points"]]} if "points" in q and q.get("mode") != "sub" else q for q in whisk(dhead(P))], "incisor", "molar", "beard0", "beard2", "tine_front")
    figs += [grp("Guardian", [bx("block", -.115, .115, -.16, .06, -.16, .15, OCH, .05), bx("block_band", -.135, .135, .05, .085, -.18, .17, OCH_L, .2), spl("neck", [(0, .05, -.02, .125), (0, .19, -.05, .110), (0, .33, -.02, .10)], OCH), *[ball(f"plate{i}", [0, .12+.075*i, .095-.008*i], [.15, .095, .045], P["E"], rotate=[-10, 0, 0]) for i in range(3)], grp("Head", hd, at=[0, .40, .03], rotate=[2, 0, 0], size=.42)], at=R([0, yb, dg]))]
    beam_ = [rod("hip_beam", (0, yh(-.9)-.22, -.9), (0, yh(1.0)-.24, 1.0), .085, TIMB, .06), grp("hip_nose", [box("bar", [0, 0, 0], [.15, .17, .95], TIMB, round=.05), box("slant", [0, -.14, .47], [.5, .16, .5], "#a97c54", mode="sub", rotate=[-28, 0, 0])], at=R([0, yh(1.32)-.23, 1.28]), rotate=R([-math.degrees(math.atan2(yh(1.6)-yh(1.0), .6)), 0, 0]))]
    cut = lambda c: grp("ends", [bx("e", A0, 4, -2, 5, A0, 4, c)], rotate=[0, -45, 0], mode="intersect")
    T_ = grp("All", [fold("Slopes", tile, OCH), grp("Hip", hip+[cut(OCH)]), *figs], rotate=[0, -45, 0]); W_ = grp("All", [fold("Eaves", wood, TIMB), grp("HipBeam", beam_+[cut(TIMB)])], rotate=[0, -45, 0])
    about = ("Corner of a hip roof, the corner to -x +z; same frame as roof_glazed_yellow (ridge line at y 1.22, eave at y .30, z .98, tiles at the .30 pitch, plate at .10 to .26). Cut flat at x .95 and z -.95: a roof section goes on at each side (its end at x .95, or turned 90 degrees at z -.95), or four corners make a pavilion roof. "
             "Mass: each slope is the shell between two big ellipsoids, hollow in section and lifted .46 at the corner, its eave swinging out .30; one slope built and folded over the diagonal. On it round tiles with petal discs and drips; a hip ridge in three courses that sweeps up into a horn; on it a dragon guardian and three glazed figures: horse, lion, lead bird. Below: boards, rafters that fan to the corner, plates that cross, a hip beam.")
    return about, tags("roof_corner", ["upturned eaves", "flying eaves", "roof corner", "pagoda roof corner", "hip roof corner", "chinese roof"], "roof", {"Tile": GL(), "Wood": M("lumber")}, setting=["temple", "palace"]), [L("Tile", [T_], .3), L("Wood", [W_], .75)]

# ================================================================ writing
CH = "chinese/architecture/"
TYPES = {"ridge_end_dragon": "roofs", "ridge_beasts": "roofs", "roof_corner_upturned": "roofs", "beam_dragon": "beams", "column_dragon": "orders", "relief_dragons": "reliefs"}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/CH/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"c01.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
