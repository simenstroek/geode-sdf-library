"""Repair round: 17 pieces the judge sent back, built anew (knife, shoe, skirt, iron, phone, ribbon, shell, statue, doll, faces, hearts, femur, bubble, fingerprint)."""
import math, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from he01 import curve, euler
from human_kit import head

X = dict(mirror="x")


def unit(v):
    v = np.array(v, float); return v/np.linalg.norm(v)
def basis(a, b):
    """Euler angles of a frame with local x along a, local y as near b as it gets."""
    a = unit(a); b = unit(np.array(b, float)-a*np.dot(a, b)); return euler(np.column_stack([a, b, np.cross(a, b)]))
def plan(n, pts, y0, y1, c, soft=0, **k):
    """Convex plate seen from above: points (x, z), from y0 to y1."""
    return grp(n, [poly("p", pts, -y1, -y0, c, soft=soft)], rotate=[90, 0, 0], **k)


def side(n, pts, half, c, **k):
    """Convex plate seen from the side, crisp: points (z, y), x from -half to half."""
    return grp(n, [poly("p", pts, -half, half, c)], rotate=[0, -90, 0], **k)


@piece("knife")
def knife():
    # chef's knife 34 cm lying flat: tip to -x, edge to +z. Spine 7.6 mm thick, edge 2.4 mm, tip 3 mm (a little thicker than real)
    St, K, Y = "#d3d7da", "#262626", .0105
    outline = plan("plan", [(-.170, -.011), (-.135, -.0195), (-.085, -.022), (.045, -.022), (.045, .029), (.005, .028), (-.045, .024), (-.095, .014), (-.140, .001)], -.1, .1, St)
    section = side("section", [(-.030, Y-.0060), (.004, Y-.0051), (.032, Y-.0029), (.032, Y+.0029), (.004, Y+.0051), (-.030, Y+.0060)], .25, St, mode="intersect")
    taper = poly("taper", [(-.172, Y-.0032), (-.02, Y-.0059), (.05, Y-.0062), (.05, Y+.0062), (-.02, Y+.0059), (-.172, Y+.0032)], -.1, .1, St, mode="intersect")
    for q in (section,): q["blend"] = 0
    blade = fine("blade", [outline, section, taper], 10)
    # bolster: a swelling collar with a finger guard running down to the heel
    bolster = grp("bolster", [spl("b", [[.040, Y, .012, .0085], [.052, Y, .001, .0125], [.064, Y, .000, .0140]], St, blend=.004),
                              box("finger", [.043, Y, .010], [.012, .0095, .038], St, round=.4, blend=.006),
                              bx("flat", .030, .068, Y-.0098, Y+.0098, -.05, .032, St, mode="intersect", blend=.003)])
    path = [(.064, -.0030), (.100, -.0035), (.140, -.0015), (.172, .0040)]
    rads = [.0150, .0128, .0135, .0168]
    def grip(n, c, grow, y0, y1, soft):
        return grp(n, [spl("s", [[x, Y, z, r+grow] for (x, z), r in zip(path, rads)], c), bx("cut", .0, .3, y0, y1, -.1, .1, c, mode="intersect", blend=soft)])
    tang = grip("tang", St, .0014, Y-.0028, Y+.0028, .0005)
    scales = [grip("top", K, 0, Y+.0028, Y+.0102, .0045), grip("under", K, 0, Y-.0102, Y-.0028, .0045)]
    rivets = [cyl(f"r{i}", [x, Y, z], .0048, .0214, St, round=.15) for i, (x, z) in enumerate(((.090, -.0035), (.124, -.0025), (.160, .0018)))]
    return "Chef's knife: tapering blade with curved belly, bolster, full tang between black scales, three rivets", [layer("Steel", "stainless_steel", [blade, bolster, tang]+rivets), layer("Plastic", "plastic", scales, rough=.3)], {"mount": "surface", "setting": ["kitchen"]}


@piece("shoe")
def shoe():
    # one man's lace-up 29 cm, toe to +z: 8 mm welted sole, stacked heel 25 mm, 10 cm high at the collar
    L, D, S_, T = "#ab683c", "#432a1b", "#684229", "#7a4626"
    def outline(n, g, c):
        return grp(n, [cyl("heel", [0, .1, -.103], .5, .4, c), ] if False else [
            S("cylinder", "heel", [0, .1, -.102], [.078+2*g, .4, .086+2*g], c), S("cylinder", "ball", [0, .1, .036], [.104+2*g, .4, .120+2*g], c, blend=.012),
            S("cylinder", "toe", [.000, .1, .089], [.090+2*g, .4, .112+2*g], c, blend=.012), plan("waist", [(-.033-g, -.10), (.033+g, -.10), (.050+g, .03), (-.050-g, .03)], -.1, .3, c, blend=.012)], mode="intersect")
    def under(n, lift, c):
        return side(n, [(-.25, -.06), (-.06+(.092+lift)/.4333, -.06), (-.060, .032+lift), (-.25, .032+lift)], .2, c, mode="sub")
    # upper: a round last, trimmed by the side line (low toe box, rising instep) and the sole outline
    last = grp("last", [ball("toe", [0, .012, .099], [.096, .082, .094], L), spl("vamp", [[0, .012, .085, .046], [0, .022, .030, .060], [0, .045, -.035, .056]], L, blend=.02),
                        ball("counter", [0, .063, -.097], [.080, .094, .096], L, blend=.022)])
    line = grp("line", [side("toe", [(.000, .006), (.160, .006), (.160, .022), (.128, .045), (.085, .054), (.000, .064)], .2, L),
                        side("back", [(-.170, .006), (.050, .006), (.050, .060), (-.038, .100), (-.130, .096), (-.170, .070)], .2, L, blend=.014)], mode="intersect", blend=.008)
    cuts = [under("arch", 0, L), cyl("mouth", [0, .14, -.091], .5, .16, L)]
    cuts[1] = S("cylinder", "mouth", [0, .128, -.089], [.056, .120, .084], L, mode="sub", blend=.004)
    # toe cap seam, lace facings
    seams = [box("cap", [0, .06, .083], [.2, .12, .0022], T, mode="seam", blend=.0018),
             box("cap2", [0, .06, .089], [.2, .12, .0012], T, mode="seam", blend=.001),
             box("facing", [.022, .09, -.012], [.0018, .08, .066], T, mode="seam", blend=.0018, mirror="x"),
             box("facing_end", [0, .09, .022], [.044, .08, .0018], T, mode="seam", blend=.0018),
             box("tongue", [0, .11, -.014], [.010, .06, .064], T, mode="sub", blend=.002),
             box("counter_seam", [0, .06, -.078], [.2, .10, .0016], T, mode="seam", blend=.001, rotate=[-22, 0, 0])]
    upper = grp("upper", [last, line, {**outline("trim", 0, L), "blend": .009}, *cuts, *seams])
    top = lambda z: .100-(z+.038)*.4545
    collar_y = lambda z: .0985 if z > -.06 else .096
    collar = fine("collar", [spl("c", [[.0295*math.sin(a), collar_y(-.089+.043*math.cos(a))-.0045*abs(math.sin(a))-.001, -.089+.043*math.cos(a), .0038] for a in (math.radians(q) for q in range(20, 341, 40))], T)], 6)
    lining = S("cylinder", "insole", [0, .050, -.089], [.064, .014, .092], D)
    laces = []
    for i, z in enumerate((-.031, -.018, -.005, .008)):
        y = top(z)+.0002
        laces.append(spl(f"lace{i}", [[-.019, y-.004, z, .0018], [0, y+.0006, z+.002, .0018], [.019, y-.004, z, .0018]], D))
    by = top(-.034)+.001
    laces += [spl("bow", [[0, by, -.034, .0018], [.018, by+.002, -.043, .0018], [.027, by-.008, -.030, .0018], [.001, by, -.033, .0018]], D, mirror="x"),
              spl("end", [[0, by, -.033, .0018], [.020, by-.005, -.018, .0018], [.031, by-.017, -.006, .0018]], D, mirror="x"), ball("knot", [0, by+.001, -.034], [.009, .007, .008], D)]
    laces = [fine("thin", laces, 6)]
    welt = grp("welt", [grp("top", [under("a", .0015, S_), bx("front", -.2, .2, -.06, .0075, -.2, .2, S_)]),
                        outline("trim", .0032, S_), under("below", -.0065, S_),
                        bx("ground", -.2, .2, 0, .2, -.3, .3, S_, mode="intersect")])
    welt["children"][0]["children"][0].pop("mode")
    welt["children"][0]["children"][0]["name"] = "slope"
    heel = grp("heel", [bx("block", -.06, .06, 0, .0265, -.16, -.062, D), outline("trim", .0030, D), box("lift", [0, .013, -.1], [.2, .0018, .2], D, mode="seam", blend=.0015)])
    return "Brown leather lace-up shoe: low toe box with cap seam, sloping instep, laced facings, padded collar, thin welted sole and stacked heel", [
        layer("Leather", "leather", [upper, collar], rough=.42), layer("Leather_sole", "leather", [welt, heel, lining], rough=.55), layer("Leather_laces", "leather", laces)], {"mount": "surface", "setting": ["home", "shop"]}


@piece("skirt")
def skirt():
    # knee-length skirt 58 cm: oval waist 34 x 23 cm, hem 54 x 40 cm, 18 knife pleats lapping one way
    W, W2, B = "#3b4f85", "#33457a", "#2c3a62"
    N, H = 16, .552
    def at(t, f, out):
        a, b = .166+(.262-.166)*f**.85, .112+(.192-.112)*f**.85
        p = np.array([a*math.sin(t), H*(1-f), b*math.cos(t)]); n = unit([math.sin(t)/a, 0, math.cos(t)/b]); return p+n*out, n
    panels = []
    step = 2*math.pi/N
    for i in range(N):
        t0, t1 = i*step, (i+1.34)*step
        for j, (f0, f1) in enumerate(((0, 1),)):
            (A, _), (C, _) = at(t0, f0, -.008), at(t1, f0, .008+.028*f0)
            (Bt, _), (Dt, _) = at(t0, f1, -.008), at(t1, f1, .008+.028*f1)
            mid = (A+Bt+C+Dt)/4; ux = unit((C-A)+(Dt-Bt)); uy = unit((A+C)-(Bt+Dt)); uy = unit(uy-ux*np.dot(ux, uy)); uz = np.cross(ux, uy)
            q = [(float(np.dot(p-mid, ux)), float(np.dot(p-mid, uy))) for p in (Bt, Dt, C, A)]
            q = [(x, y-(.004 if k < 2 else -.004)) for k, (x, y) in enumerate(q)]
            panels.append(grp(f"p{i}_{j}", [poly("p", q, -.0035, .0035, W if i % 2 else W2)], at=P(*mid), rotate=euler(np.column_stack([ux, uy, uz]))))
    def oval(n, a, b, y0, y1, c, **k): return S("cylinder", n, [0, (y0+y1)/2, 0], [2*a, y1-y0, 2*b], c, **k)
    band = grp("band", [oval("o", .182, .129, .536, .582, B, round=.15), oval("i", .166, .111, .4, .7, B, mode="sub")])
    button = ball("button", [.070, .559, .114], [.018, .018, .012], B)
    return "Navy knife-pleated skirt, knee length: sixteen lapped pleats, waistband with a button, slight flare", [layer("Wool", "wool", panels+[band, button], hollow=True)], {"setting": ["home", "shop"]}


@piece("iron")
def iron():
    # steam iron 29 cm standing on its heel, soleplate to +z: boat plate 13 cm wide, body 11 cm deep at the heel, open handle behind
    W, B, St, D = "#f4f3ee", "#7fa3c4", "#d6dadd", "#4a5056"
    R = .4219
    def boat(c, g, **k):
        return grp("boat", [cyl("l", [R-.065, .06, 0], R+g, .5, c, axis="z"), cyl("r", [.065-R, .06, 0], R+g, .5, c, axis="z", mode="intersect"),
                            bx("heel", -.2, .2, 0, .4, -.3, .3, c, mode="intersect", blend=.008)], **k)
    holes = [cyl(f"h{i}", [x, y, .052], .0048, .010, D, axis="z", mode="sub", mirror="x") for i, (x, y) in enumerate(((.040, .045), (.043, .072), (.041, .099), (.037, .126), (.031, .153), (.024, .180), (.015, .207), (.020, .045), (.023, .072), (.021, .099)))]
    plate = grp("plate", [boat(St, 0), bx("slab", -.2, .2, 0, .4, .038, .052, St, mode="intersect", blend=.003), *holes, ball("steam", [0, .236, .052], [.012, .022, .010], D, mode="sub")])
    body = grp("body", [boat(W, -.004), side("deep", [(-.078, .000), (.040, .000), (.040, .290), (.022, .270), (-.012, .205), (-.038, .140), (-.068, .070)], .2, W, mode="intersect", blend=.022),
                        ball("grip_hollow", [0, .100, -.060], [.20, .130, .062], W, mode="sub", blend=.012)])
    rest = grp("rest", [bx("b", -.047, .047, 0, .042, -.100, .030, W), boat(W, -.006, mode="intersect", blend=.010), ball("soft", [0, .0, -.02], [.110, .17, .19], W, mode="intersect", blend=.008)])
    shell_ = grp("white", [body, rest], blend=.014)
    handle = spl("handle", [[0, .214, -.004, .022], [0, .178, -.066, .021], [0, .100, -.094, .020], [0, .030, -.082, .025]], B)
    cheeks = grp("flank", [boat(B, -.0025), side("band", [(-.070, .058), (-.022, .058), (-.002, .150), (-.002, .222), (-.020, .208), (-.050, .130)], .2, B, mode="intersect", blend=.004),
                           ball("grip_hollow", [0, .100, -.060], [.20, .130, .062], B, mode="sub", blend=.006)])
    dial = grp("dial", [cyl("knob", [0, 0, 0], .021, .018, D, axis="z", round=.3), bx("mark", -.003, .003, .006, .019, -.012, -.006, W)], at=[0, .156, -.032], rotate=[28, 0, 0])
    button = ball("button", [0, .236, -.006], [.022, .030, .018], D)
    cord = [rod("relief", [.020, .030, -.082], [.062, .020, -.096], .011, D, round_=.6), spl("cord", [[.058, .021, -.095, .0065], [.105, .007, -.100, .0065], [.140, .007, -.060, .0065], [.150, .007, .000, .0065]], D)]
    return "Steam iron 29 cm standing on its heel: boat-shaped steel soleplate with steam holes, white body flowing into an open blue handle, dial, cord", [
        layer("Steel", "steel", [plate]), layer("Plastic", "plastic", [shell_], rough=.25), layer("Plastic_shell", "plastic", [handle, cheeks], rough=.3),
        layer("Plastic_dial", "plastic", [dial, button]), layer("Rubber", "rubber", cord)], {"setting": ["home"]}


@piece("phone")
def phone():
    # bakelite desk phone: base 23 x 18 cm, body to 12 cm, handset 28 cm across at 19 cm
    K, K2, C, Wh = "#3b3a3f", "#2f2e33", "#c9ccd0", "#ece7d8"
    upper = grp("upper", [poly("front", [(-.082, .030), (.082, .030), (.060, .120), (-.060, .120)], -.09, .10, K),
                          side("profile", [(-.070, .030), (.092, .030), (.082, .054), (.012, .122), (-.046, .122), (-.066, .095)], .2, K, mode="intersect", blend=.016)])
    base = grp("base", [box("plinth", [0, .030, .006], [.226, .036, .180], K, round=.35), upper], blend=.028)
    feet = [cyl("foot", [.088, .008, .068], .013, .016, K2, round=.3, mirror="x"), cyl("foot_b", [.088, .008, -.055], .013, .016, K2, round=.3, mirror="x")]
    prongs = grp("prongs", [grp("p", [box("post", [.038, .140, -.018], [.020, .060, .038], K, round=.5), box("horn", [.038, .170, .000], [.020, .020, .014], K, round=.6, blend=.008),
                                      box("horn_b", [.038, .170, -.036], [.020, .020, .014], K, round=.6, blend=.008)], mirror="x")])
    a = 44
    dial = []
    holes = [(.0305*math.cos(math.radians(q)), .0305*math.sin(math.radians(q))) for q in range(30, 300+1, 30)]
    disc = grp("disc", [cyl("d", [0, 0, .008], .045, .012, K2, axis="z", round=.25)]+[cyl(f"h{i}", [x, y, .012], .0072, .03, K2, axis="z", mode="sub") for i, (x, y) in enumerate(holes)])
    card = [cyl("card", [0, 0, .002], .040, .008, Wh, axis="z")]
    hub = [cyl("hub", [0, 0, .014], .0155, .008, C, axis="z", round=.4), box("stop", [.031, -.024, .015], [.022, .006, .006], C, round=.5, rotate=[0, 0, -40])]
    face = dict(at=[0, .0875, .0475], rotate=[-a, 0, 0])
    seat = grp("seat", [cyl("s", [0, 0, -.002], .050, .014, K, axis="z", round=.2)], **face)
    cup = [[.012, .0], [.037, .002], [.041, .012], [.036, .022], [.022, .036], [.012, .046]]
    hand = grp("handset", [spl("grip", [[-.104, .158, -.018, .0150], [-.055, .190, -.018, .0130], [.000, .194, -.018, .0125], [.055, .190, -.018, .0130], [.104, .158, -.018, .0150]], K),
                           lathe("cup_l", [-.108, .122, -.018], cup, K, rotate=[0, 0, -14], blend=.014), lathe("cup_r", [.108, .122, -.018], cup, K, rotate=[0, 0, 14], blend=.014)])
    path = curve([(-.136, .130, -.018), (-.158, .085, -.020), (-.160, .030, .005), (-.140, .009, .050), (-.118, .012, .030), (-.104, .030, -.020)], 10)
    pts = [path[0]]
    for q in path:
        if np.linalg.norm(q-pts[-1]) > .0085: pts.append(q)
    coil = [ball(f"c{i}", P(*q), .0150, K2, blend=.001) for i, q in enumerate(pts)]
    return "Black bakelite desk telephone: flared base with soft shoulders, cradle, one handset with round cups, finger dial, coiled cord", [
        layer("Plastic", "plastic", [base, seat, prongs]+feet+coil, rough=.22), layer("Plastic_dial", "plastic", [grp("dialg", [disc], **face), grp("cardg", card, **face)], rough=.3),
        layer("Steel", "stainless_steel", [grp("hubg", hub, **face)]), layer("Plastic_hand", "plastic", [hand], rough=.2)], {"mount": "surface", "is": "telephone", "parts": {"receiver": part(["Plastic_hand"], "loose")}}


def band(n, pts, widths, c, t=.0032):
    """Flat ribbon along points: one thin plate per step, upright, its width the mean of the step's ends."""
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = np.array(a), np.array(b); d = b-a; l = float(np.linalg.norm(d)); up = (0, 1, 0)
        out.append(box(f"{n}{i}", P(*((a+b)/2)), P(l+.0022, (widths[i]+widths[i+1])/2, t), c, rotate=basis(d, up)))
    return grp(n, out)


@piece("ribbon")
def ribbon():
    # satin bow 19 cm wide, 16 cm high, band 3 mm thick: two turned-over loops, wrapped knot, two waving tails with V ends
    R, R2, D = "#d22d33", "#c5262d", "#a81d25"; Y = .100
    def trim(pts, c, mode="intersect"):
        area = sum(u[0]*v[1]-v[0]*u[1] for u, v in zip(pts, pts[1:]+pts[:1]))
        return poly("cut", pts if area > 0 else pts[::-1], -.1, .1, c, mode=mode)
    bows = []
    for s in (-1, 1):
        for tag, t0, lo, hi in (("front", 0, -.034, .030), ("back", .5, -.020, .048)):
            pts = []
            for i in range(17):
                t = t0+i/32; e = abs(math.sin(math.pi*t))**.62
                pts.append((s*(.004+.084*e), Y, .026*math.sin(2*math.pi*t)))
            out = [(0, -.011), (.060, lo), (.075, lo+.002), (.086, lo+.009), (.093, lo+.022), (.094, (lo+hi)/2), (.091, hi-.018), (.084, hi-.007), (.073, hi), (.058, hi), (0, .011)]
            bows.append(grp(f"{tag}{s}", [band(f"{tag}{s}b", pts, [.11]*17, R if tag == "front" else D), trim([(s*x, Y+y) for x, y in out], R if tag == "front" else D)]))
        d = (s*.062, .018-(Y-.004)); l = math.hypot(*d)
        sway = [(l*i/12, 0, .004+.001*s+.010*math.sin(2.4*math.pi*i/12)) for i in range(13)]
        bows.append(grp(f"tail{s}", [band(f"tail{s}b", sway, [.05]*13, R2), trim([(0, -.009), (l-.006, -.020), (l+.004, -.020), (l+.004, .020), (l-.006, .020), (0, .009)], R2),
                                     trim([(l-.022, 0), (l+.012, -.022), (l+.012, .022)], D, "sub")], at=[s*.004, Y-.004, 0], rotate=[0, 0, math.degrees(math.atan2(d[1], d[0]))]))
    knot = grp("knot", [box("k", [0, Y, .004], [.025, .030, .022], R, round=.75), box("fold", [.0058, Y, .017], [.0022, .045, .007], D, mode="sub", blend=.003, mirror="x"),
                        box("pinch_t", [0, Y+.0165, .010], [.04, .004, .02], D, mode="sub", blend=.004)])
    return "Red satin bow 19 cm: flat band loops that turn over, folded knot, two waving tails cut in a V", [layer("Cloth", "silk", bows+[knot], rough=.35)], {"mount": "surface"}


@piece("shell")
def shell_():
    # conch 27 cm on its back: one spiral, each whorl 1.75 times the one before, spire to +x, canal to -x, flared lip and pink mouth to +z
    C, C2, K, Pk, Pd = "#ecdcc0", "#e2bd92", "#f3e6cf", "#efb4a0", "#d98a7c"
    G, TURNS = 1.75, 4.0
    def whorl(q):
        """Tube centre and radius, q turns before the mouth; the mouth end lies front and below."""
        g = G**-q; a = math.radians(125-q*360)   # angle from +y toward +z
        return np.array([.128-.150*g, .022*g*math.cos(a), .022*g*math.sin(a)]), .050*g, a
    tubes = []
    qs = [i/12 for i in range(int(TURNS*12), -1, -1)]
    for k in range(0, len(qs)-1, 3):
        pts = []
        for q in qs[k:k+4]:
            p, r, _ = whorl(q); pts.append([*(10*p), 10*r])
        tubes.append(spl(f"w{k}", [[float(v) for v in x] for x in pts], C if (k//3) % 3 else C2, blend=.012))
    s = [grp("spiral", tubes, size=.1), ball("apex", [.126, 0, 0], [.020, .012, .012], K, blend=.006)]
    i = 0
    q = .08
    while q < 2.6:
        p, r, a = whorl(q); radial = np.array([0, math.cos(a), math.sin(a)])
        d = unit(radial*.78+np.array([.62, 0, 0])); base = p+d*r*.82; tip = p+d*r*1.42
        s.append(fine(f"knob{i}", [spl("s", [P(*base, r*.34), P(*((base+tip)/2), r*.19), P(*tip, max(r*.09, .0019))], K)], 8)); s[-1]["blend"] = .010*G**-q
        q += .125; i += 1
    # the body runs out into the canal; the lip flares from the last whorl
    s.append(spl("canal", [[-.030, -.004, .000, .045], [-.070, -.016, .004, .029], [-.105, -.028, .008, .016], [-.136, -.030, .016, .009]], C, blend=.022))
    s.append(grp("flare", [ball("lip", [-.035, -.030, .030], [.160, .110, .034], K, rotate=[-18, 0, 17]), ball("wing", [.002, -.052, .026], [.088, .070, .026], K, rotate=[-22, 0, 0], blend=.02)], blend=.018))
    for j, (x, y) in enumerate(((-.070, -.068), (-.047, -.080), (-.022, -.087), (.004, -.090), (.028, -.083))):
        s.append(ball(f"scallop{j}", [x, y+.006, .020], [.024, .022, .016], K, blend=.008))
    s.append(ball("mouth", [-.038, -.028, .058], [.130, .058, .072], Pk, rotate=[-12, 0, 20], mode="sub", blend=.008))
    s.append(ball("throat", [-.020, -.014, .040], [.092, .030, .060], Pd, rotate=[-12, 0, 28], mode="sub", blend=.008))
    s.append(grp("ribs", [spl("rib", [[-.11, -.024, .022, .0022], [-.085, -.012, .033, .0022], [-.062, .000, .045, .0022]], C2)], blend=.004))
    return "Conch: one spiral of shrinking whorls with knobs on the shoulder, tapered canal, wide flared lip and pink mouth", [layer("Shell", "shell", [grp("conch", s, at=[0, .088, -.006], rotate=[-12, -6, 27])])], {"mount": "surface", "setting": ["harbour"]}


@piece("statue")
def statue():
    # marble bust 57 cm: socle 13.5, chest cut off in a curve at y .15, shoulders 31 cm, head() at 0.92, chin at .35
    M, M2 = "#ebe7de", "#e2ddd2"
    k, CY, CZ = .92, .348, .002
    socle = lathe("socle", [0, 0, 0], [[.105, 0], [.11, .012], [.108, .03], [.080, .040], [.054, .078], [.062, .102], [.090, .113], [.094, .130], [.060, .138], [.048, .165]], M)
    chest = grp("chest", [ball("ribs", [0, .215, -.006], [.230, .200, .128], M), spl("sh_l", [[0, .292, -.014, .046], [-.070, .272, -.016, .042], [-.128, .228, -.014, .038]], M, .035),
                          spl("sh_r", [[0, .292, -.014, .046], [.070, .272, -.016, .042], [.128, .228, -.014, .038]], M, .035),
                          ball("pec", [.052, .232, .034], [.110, .072, .048], M, blend=.022, rotate=[0, 14, 8], **X),
                          rod("clavicle", [.008, .282, .042], [.100, .278, .010], .0075, M, round_=1, blend=.016, **X),
                          rod("sternum", [0, .272, .066], [0, .17, .072], .0045, M, round_=1, mode="sub", blend=.012),
                          cyl("curve", [0, .345, 0], .200, .5, M, axis="z", mode="intersect", blend=.008),
                          bx("arms", -.150, .150, 0, .5, -.2, .2, M, mode="intersect", blend=.02),
                          ball("back_hollow", [0, .170, -.088], [.17, .16, .070], M, mode="sub", blend=.012)])
    neck = grp("neck", [spl("n", [[0, .265, -.016, .056], [0, .330, -.014, .047], [0, .405, -.008, .048]], M), rod("scm", [.038, .410, -.006], [.008, .292, .036], .0095, M, round_=1, blend=.020, **X),
                        ball("apple", [0, .340, .026], [.018, .026, .016], M, blend=.012)])
    hair = [ball("cap", [0, .158, -.011], [.172, .172, .212], M), ball("face_window", [0, .092, .092], [.138, .190, .120], M, mode="sub", blend=.006),
            box("nape", [0, .020, 0], [.3, .13, .3], M, mode="sub", blend=.02), ball("ear_hole", [.090, .100, .000], [.050, .072, .052], M, mode="sub", blend=.006, **X)]
    j = 0
    for el, n in ((-18, 12), (4, 13), (27, 12), (50, 10), (73, 6)):
        for i in range(n):
            a = 360*(i+.5*(el % 40 > 10))/n
            q = np.array([.083*cs(el)*sn(a), .158+.083*sn(el), -.011+.103*cs(el)*cs(a)])
            if np.sum(((q-[0, .092, .092])/[.074, .100, .066])**2) < 1.05: continue
            if q[1] < .098 or np.sum(((q-[math.copysign(.090, q[0]), .100, 0])/[.030, .040, .030])**2) < 1: continue
            # a comma-shaped lock lying in the cap
            out = unit((q-[0, .158, -.011])/[.0069, .0069, .0106]); u = unit(np.cross((0, 1, .05), out)); v = np.cross(out, u)
            arc = [q+out*.001+.0125*(cs(w)*u+sn(w)*v)*f for w, f in ((j*97, 1.15), (j*97+110, 1.0), (j*97+230, .55))]
            hair.append(spl(f"curl{j}", [[*P(*x), r] for x, r in zip(arc, (.0095, .0085, .0055))], M2, .005))
            j += 1
    for i, (x, y) in enumerate(((-.052, .185), (-.030, .198), (-.006, .200), (.018, .196), (.042, .188))):
        hair.append(spl(f"lock{i}", [[x-.012, y+.012, .060, .011], [x+.002, y+.004, .080, .0095], [x+.014, y-.004, .078, .0055]], M2, .003))
    full = [ball("cheek", [.034, .066, .062], [.052, .062, .052], M, blend=.024, **X), ball("jaw", [.036, .034, .044], [.046, .040, .070], M, blend=.022, **X)]
    face = grp("head", head(M, neck=False)+full, at=[0, CY, CZ], size=k)
    locks = grp("hair", hair, at=[0, CY, CZ], size=k)
    return "White marble bust of a young man with a cap of curls, neck and shoulders cut off in a curve, on a turned socle", [layer("Marble", "marble", [socle, chest, neck, face, locks], rough=.35)], {
        "is": "statue", "depicts": "man", "setting": ["garden", "home"], "sockets": {"head": {"takes": "head", "at": [0, round(CY+.124*k, 3), CZ-.008], "size": round(.15*k, 3)}}}


@piece("doll")
def doll():
    # sitting cloth doll 34 cm: head 13 cm, dress spread over the hips, legs forward
    SK, DR, FOLD, WH, HAIR, HAIR2, SH = "#f0caa6", "#d99a94", "#c4827e", "#f6f2ea", "#9c5f34", "#85502b", "#7a4a30"
    HY = .252
    body = [spl("trunk", [[0, .060, -.010, .046], [0, .120, -.006, .036], [0, .172, -.002, .031]], SK), spl("neck", [[0, .165, -.002, .024], [0, .205, .000, .023]], SK, .012)]
    for s in (-1, 1):
        body += [spl(f"arm{s}", [[s*.030, .166, -.002, .022], [s*.078, .136, .006, .0185], [s*.108, .097, .026, .0165]], SK, .012),
                 ball(f"hand{s}", [s*.117, .084, .034], [.036, .046, .028], SK, rotate=[-18, 0, s*40], blend=.012),
                 ball(f"thumb{s}", [s*.103, .082, .046], [.016, .024, .016], SK, rotate=[-18, 0, -s*10], blend=.006),
                 spl(f"leg{s}", [[s*.030, .044, -.004, .032], [s*.050, .031, .070, .0255], [s*.064, .028, .132, .022]], SK, .012)]
    headsh = [ball("skull", [0, HY, 0], [.132, .128, .122], SK), ball("cheeks", [0, HY-.020, .006], [.128, .082, .112], SK, blend=.018), ball("nose", [0, HY-.016, .060], [.014, .012, .010], SK, blend=.006)]
    skin = grp("skin", body+[grp("headg", headsh)], blend=.008)
    eyes = [ball("eye", [.027, HY-.003, .0585], [.015, .019, .010], "#2e1d14", mirror="x")]
    paint = [ball("cheek", [.042, HY-.025, .0508], [.022, .015, .008], "#e59a8d", rotate=[0, 36, 0], mirror="x"),
             bent("mouth", [(-.016, HY-.031, .0590), (-.007, HY-.037, .0605), (.007, HY-.037, .0605), (.016, HY-.031, .0590)], .0024, "#b8504a", f=.006)]
    skirt_ = grp("skirt", [lathe("cone", [0, 0, -.004], [[.108, .016], [.112, .028], [.086, .060], [.052, .108], [.040, .122]], DR),
                           grp("folds", [rod("f", [0, .118, .050], [0, .010, .124], .007, FOLD)], at=[0, 0, -.004], mode="sub", blend=.008, repeat=rad(11, 0)),
                           spl("lap", [[-.050, .031, .070, .030], [-.030, .040, .000, .032]], DR, .014), spl("lap_r", [[.050, .031, .070, .030], [.030, .040, .000, .032]], DR, .014)])
    torso = [lathe("bodice", [0, 0, -.003], [[.044, .108], [.048, .135], [.046, .165], [.032, .186], [.022, .194]], DR), lathe("waist", [0, 0, -.003], [[.047, .106], [.051, .112], [.047, .120]], FOLD),
             ball("puff", [.048, .162, -.002], [.054, .048, .052], DR, mirror="x", blend=.004), grp("cuffs", [grp("c", [torus("cuff", [0, 0, 0], .0185, .0048, FOLD)], at=[.067, .146, .002], rotate=[0, 0, 52])], mirror="x")]
    collar = [ball("flap", [.021, .186, .036], [.048, .028, .012], WH, rotate=[-26, 16, -20], mirror="x"), torus("band", [0, .192, -.002], .0245, .0055, WH)]
    socks = [grp("socks", [rod("sock", [.058, .029, .100], [.066, .028, .138], .024, WH, round_=.4)], mirror="x")]
    shoes = [ball("shoe", [.068, .034, .150], [.058, .068, .052], SH, mirror="x"), grp("straps", [grp("s", [torus("strap", [0, 0, 0], .023, .0045, SH)], at=[.064, .028, .128], rotate=[90, 0, -10])], mirror="x")]
    # hair: one cap over the scalp, parted into strands, fringe over the forehead, bunches tied at the sides
    cap = [ball("cap", [0, HY+.006, -.004], [.144, .138, .136], HAIR), ball("window", [0, HY-.034, .070], [.130, .124, .100], HAIR, mode="sub", blend=.004),
           box("nape", [0, HY-.085, 0], [.3, .08, .3], HAIR, mode="sub", blend=.02)]
    strands = []
    for i, x in enumerate((-.050, -.033, -.016, .001, .018, .035, .051)):
        strands.append(spl(f"s{i}", [[x*.18, HY+.0765, .000, .0022], [x*.7, HY+.064, .040, .0024], [x, HY+.030, .062, .0026]], HAIR2))
    for i, a in enumerate(range(70, 291, 24)):
        strands.append(spl(f"b{i}", [[0, HY+.0765, -.004, .0022], [.052*sn(a), HY+.056, -.004+.050*cs(a), .0026], [.073*sn(a), HY+.000, -.004+.069*cs(a), .0028]], HAIR2))
    cap.append(grp("grooves", strands, mode="sub", blend=.003))
    tails = []
    for s in (-1, 1):
        tails.append(grp(f"tail{s}", [spl("t", [[s*.060, HY-.004, -.006, .016], [s*.088, HY-.030, -.004, .025], [s*.104, HY-.064, .000, .028]], HAIR),
                                      *[spl(f"cut{i}", [[s*(.078+dx*.3), HY-.014, z, .0026], [s*(.094+dx), HY-.040, z*1.25, .0028], [s*(.104+dx*1.5), HY-.098, z*1.1, .0028]], HAIR2, mode="sub", blend=.002)
                                        for i, (dx, z) in enumerate(((-.010, .025), (.007, .025)))]]))
    ties = [grp("ties", [grp("t", [torus("tie", [0, 0, 0], .0185, .0055, "#c4504c")], at=[.072, HY-.014, -.006], rotate=[0, 0, 48])], mirror="x")]
    return "Sitting cloth doll: soft stuffed body, brown yarn hair with fringe and bunches, rose dress with white collar, brown shoes", [
        layer("Cotton_skin", "cotton", [skin]+paint, rough=.85), layer("Cloth", "cotton", [skirt_]+torso, hollow=True), layer("Cloth_white", "cotton", collar+socks),
        layer("Wool", "wool", [grp("hair", [grp("capg", cap)]+tails, blend=.006)]), layer("Cloth_tie", "cotton", ties), layer("Leather", "leather", shoes), layer("Obsidian", "obsidian", eyes)], {
        "mount": "surface", "depicts": "girl", "setting": ["home"], "sockets": {"head": {"takes": "head", "at": [0, HY+.014, 0], "size": .134}}}


def sign(about, shapes, material="plastic", rough=.3, **tags):
    return about, [layer(material.capitalize(), material, shapes, rough=rough)], tags


FY, FA, FD = .228, .232, .172   # face ball: centre height, half width, half depth
B = "#6b3a1c"
def fz(x, y): return FD*math.sqrt(max(1-(x/FA)**2-((y-FY)/FA)**2, .02))
def eyes(y=.285):
    out = []
    for i, s in enumerate((-1, 1)):
        x = .073*s
        out.append(ball(f"eye{i}", [x, y, fz(x, y)+.001], [.048, .072, .036], B, mode="sub", rotate=[-math.degrees(math.atan((y-FY)/FA*.7)), 19*s, 0], blend=.004))
    return out
def line(n, pts, r=.015): return spl(n, [[x, y, round(fz(x, y)+.002, 4), r] for x, y in pts], B, mode="sub", blend=.004)
def face(colour, about, features):
    orb = ball("orb", [0, FY, 0], [2*FA, 2*FA, 2*FD], colour)
    return sign(about, [grp("face", [orb, bx("sit", -1, 1, 0, 1, -1, 1, colour, mode="intersect"), *features])], depicts="face")


@piece("smiley_face")
def smiley():
    return face("#ffce2e", "Yellow smiley face 46 cm, a near ball with cut eyes and grin", [*eyes(), line("mouth", [(-.125, .175), (-.072, .112), (0, .090), (.072, .112), (.125, .175)], .018)])


@piece("sad_face")
def sad():
    brows = [line(f"brow{s}", [(s*.035, .366), (s*.078, .360), (s*.122, .330)], .012) for s in (-1, 1)]
    return face("#ffce2e", "Yellow sad face 46 cm with worried brows", [*eyes(.268), *brows, line("mouth", [(-.090, .100), (-.052, .140), (0, .154), (.052, .140), (.090, .100)], .018)])


@piece("angry_face")
def angry():
    brows = [line(f"brow{s}", [(s*.030, .308), (s*.075, .338), (s*.135, .362)], .015) for s in (-1, 1)]
    return face("#f0662a", "Orange angry face 46 cm with slanting brows", [*eyes(.254), *brows, line("mouth", [(-.090, .098), (-.050, .136), (0, .148), (.050, .136), (.090, .098)], .018)])


def heart_form(c):
    """Lobes of 23 cm depth running down to a point, one soft form: thickest in the middle."""
    half = lambda s: spl(f"half{s}", [[s*.112, .292, 0, .108], [s*.098, .205, 0, .094], [s*.056, .118, 0, .064], [s*.008, .045, 0, .022]], c, .030)
    return grp("form", [half(-1), half(1), ball("belly", [0, .205, 0], [.31, .25, .228], c, blend=.055),
                        S("sphere", "cleft", [0, .425, 0], [.055, .13, .40], c, mode="sub", blend=.030)])


@piece("heart_red_solid")
def heart():
    C = "#d7282f"
    return sign("Red puffy heart 45 cm", [heart_form(C)], aka=["love"])


@piece("broken_heart")
def broken_heart():
    C, K = "#d7282f", "#8f1a22"
    zig = [(.006, .45), (.010, .355), (-.034, .285), (.030, .215), (-.024, .140), (.016, .095), (0, .040)]
    widths = (.034, .032, .030, .026, .020, .009)
    crack = [box(f"c{i}", P((a[0]+b[0])/2, (a[1]+b[1])/2, 0), P(math.dist(a, b)+w*.35, w, .5), K, mode="sub", rotate=[0, 0, round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), 2)])
             for i, (a, b, w) in enumerate(zip(zig, zig[1:], widths))]
    return sign("Red puffy heart 45 cm split by a jagged gap, the halves meeting only at the point", [grp("broken", [heart_form(C), *crack])])


@piece("femur")
def femur():
    # right thigh bone 46 cm lying on its back: head end +x, head turned in toward +z at 125 degrees, shaft bowed up, condyles down
    C, F = "#e8dcc0", "#cdbd9c"
    bone = [spl("shaft", [[-.180, .040, .000, .024], [-.095, .050, .000, .0155], [.010, .056, -.001, .0142], [.100, .052, -.003, .0152], [.165, .044, -.007, .021]], C, .012),
            # upper end: greater trochanter carries the shaft on, the neck leaves at 125 degrees, lesser trochanter behind
            ball("troch", [.188, .043, -.022], [.064, .040, .042], C, blend=.016, rotate=[0, 12, 0]),
            spl("neck", [[.160, .044, -.006, .022], [.184, .047, .022, .0165], [.203, .049, .044, .0185]], C, .016),
            ball("head", [.212, .050, .054], .050, C, blend=.004),
            ball("lesser", [.146, .030, .010], [.030, .024, .024], C, blend=.010),
            ball("fossa", [.200, .070, -.006], [.024, .030, .018], C, mode="sub", blend=.006),
            # lower end: flare, two condyles running back (down), the notch and the kneecap groove between them
            ball("flare", [-.188, .044, 0], [.062, .044, .070], C, blend=.030),
            ball("med", [-.204, .034, .026], [.060, .066, .032], C, blend=.008), ball("lat", [-.204, .036, -.027], [.056, .062, .032], C, blend=.008),
            # one groove round the end: kneecap track on top, over the tip, deep notch between the condyles underneath
            spl("groove", [[-.175, .078, 0, .007], [-.215, .074, 0, .011], [-.240, .040, 0, .013], [-.222, .006, 0, .015], [-.185, .004, 0, .010]], F, mode="sub", blend=.009)]
    bone = [grp("bone", bone, at=[0, -.002, -.008])]
    return "Femur 46 cm: bowed shaft, ball head on an angled neck, greater trochanter, two condyles with the groove between", [layer("Bone", "bone", bone)], {}


@piece("speech_bubble")
def speech():
    C = "#f6f6f4"
    bubble = grp("bubble", [ball("oval", [.010, .280, 0], [.52, .39, .23], C),
                            spl("tail", [[-.085, .180, 0, .062], [-.150, .100, 0, .036], [-.190, .052, 0, .018], [-.240, .020, 0, .0065]], C, .030)])
    return sign("White puffy speech bubble 52 cm standing on its curved tail", [bubble])


@piece("fingerprint")
def fingerprint():
    C, R = "#ecdcbc", "#a98466"
    cy = .235
    plate = grp("plate", [ball("oval", [0, cy, 0], [.34, .47, 2.0], C), box("slab", [0, cy, 0], [1, 1, .090], C, mode="intersect", blend=.022)])
    ridges = [spl("core", [[-.008, cy-.034, .046, .0054], [-.008, cy+.006, .046, .0054], [.000, cy+.016, .046, .0054], [.008, cy+.006, .046, .0054], [.008, cy-.022, .046, .0054]], R)]
    for k in range(1, 10):
        a, b = .0055+.0164*k, .016+.0218*k; y0 = cy-.004*(9-k)/9; gap = -96+22*math.sin(k*1.9)
        pts = [[a*cs(q), y0+b*sn(q), .046, .0054] for q in (gap+14+i*332/10 for i in range(11))]
        ridges.append(spl(f"ring{k}", [P(*p) for p in pts], R))
    return sign("Big fingerprint: ten concentric loop ridges over an upright oval plate 47 cm", [plate, grp("ridges", ridges)], depicts="fingerprint")


run(__file__)
