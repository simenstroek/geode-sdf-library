"""Grow list sheet 13 rows 7-8: mirror, lamp, clock, pillow, curtains, blinds, runner, table things, music stand, figurines, bowls."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from human_kit import head


def yaw(n, a, kids, **k):
    """Group turned about the y axis: kids are placed as if facing +z."""
    return grp(n, kids, rotate=[0, a, 0], **k)


@piece("hand_mirror")
def hand_mirror():
    # hand mirror 32 cm: oval glass 15 x 19 cm, turned silver handle; stands on its handle tip, glass to +z
    S1, S2 = "#d9d5cc", "#bab4aa"
    cy = .262
    def oval(n, w, h, d, c, z=0, **k):
        return S("cylinder", n, [0, cy, z], [w, d, h], c, axis="z", **k) if False else grp(n, [cyl("c", [0, 0, 0], .5, 1, c, axis="z", round=0)], at=[0, cy, z], size=1, **k)
    def disc(n, w, h, d, c, z=0, **k):
        # elliptic disc, thickness along z
        return S("cylinder", n, [0, cy, z], [w, d, h], c, rotate=[90, 0, 0], **k)
    frame = grp("frame", [disc("plate", .160, .200, .022, S1, round=.3), disc("seat", .136, .176, .016, S1, z=.012, mode="sub"),
                          disc("back_ring", .120, .160, .008, S1, z=-.012, mode="sub", blend=.002), disc("back_boss", .070, .095, .010, S2, z=-.008, round=.4, blend=.004)])
    bead = []
    for k in range(36):
        a = math.radians(k*10)
        bead.append(ball(f"b{k}", [.0738*math.cos(a), cy+.0938*math.sin(a), .0095], .0085, S2))
    crest = [ball(f"crest{i}", [x, y, 0], [d, d, .014], S1, blend=.003) for i, (x, y, d) in enumerate([(0, cy+.102, .024), (.018, cy+.099, .016), (-.018, cy+.099, .016), (0, cy-.101, .030), (.022, cy-.097, .018), (-.022, cy-.097, .018)])]
    scroll = [ball(f"scroll{i}", [x, y, 0], [d, d, .015], S1, blend=.004, mirror="x") for i, (x, y, d) in enumerate([(.018, .155, .018), (.028, .166, .014), (.012, .040, .012)])]
    handle = grp("handle", [lathe("grip", [0, 0, 0], [[.005, 0], [.013, .007], [.008, .017], [.018, .034], [.021, .058], [.0115, .112], [.010, .136], [.019, .150], [.010, .164]], S1)], blend=.004)
    glass = [disc("glass", .137, .177, .006, "#dfe7ea", z=.0065)]
    return "Silver hand mirror 32 cm: oval glass in a beaded frame, turned handle", [layer("Silver", "silver", [handle, frame, *scroll, *crest, *bead], rough=.3), layer("Glass", "mirror_glass", glass)], {"mount": "held"}


@piece("stained_glass_lamp")
def stained_glass_lamp():
    # table lamp 49 cm, shade 33 cm across
    BR, BR2, CREAM, PINK, GREEN, LEAD = "#7d6236", "#5e4a2a", "#ffeab4", "#d9695a", "#6f9a58", "#4a3d2b"
    Y = .285
    base = [lathe("foot", [0, 0, 0], [[.092, 0], [.094, .010], [.080, .018], [.074, .024], [.045, .040], [.022, .055], [.016, .080], [.024, .130], [.028, .165], [.014, .225], [.012, .250], [.022, .262], [.012, .275], [.010, .38]], BR),
            *[yaw(f"rib{k}", k*30, [rod("r", [0, .019, .083], [0, .058, .022], .006, BR, round_=1)], blend=.004) for k in range(12)],
            rod("spider", [-.098, Y+.110, 0], [.098, Y+.110, 0], .0055, BR2), rod("spider2", [0, Y+.110, -.098], [0, Y+.110, .098], .0055, BR2),
            rod("neck", [0, .375, 0], [0, .45, 0], .0065, BR2),
            lathe("cap", [0, Y, 0], [[.040, .160], [.036, .170], [.018, .180], [.008, .184], [.012, .192], [.004, .205]], BR)]
    prof = [[.165, 0], [.162, .040], [.145, .085], [.115, .125], [.075, .152], [.030, .168]]
    def cuts(): return [yaw(f"sc{k}", k*30+15, [cyl("c", [0, -.020, .165], .035, .08, CREAM, axis="z")], mode="sub") for k in range(12)]
    shade = grp("shade", [shell("dome", prof, .008, CREAM, floor=-1), *cuts()], at=[0, Y, 0])
    def rr(h):
        for a, b in zip(prof, prof[1:]):
            if a[1] <= h <= b[1]: return a[0]+(b[0]-a[0])*(h-a[1])/(b[1]-a[1])
        return prof[-1][0]
    big = [[r+.0022, h] for r, h in prof]
    lead = grp("lead", [shell("skin", big, .007, LEAD, floor=-1), grp("plates", [yaw(f"p{k}", k*30+15, [bx("p", -.0028, .0028, .068, .2, 0, .19, LEAD)]) for k in range(12)], mode="intersect")], at=[0, Y, 0])
    rings = [torus(f"ring{i}", [0, Y+h, 0], rr(h)+.0005, .0033, LEAD) for i, h in enumerate((.070, .122, .162))]
    pink, green, centre = [], [], []
    for k in range(6):
        a = k*60; h = .040; r = rr(h)
        petals = [ball(f"pt{j}", [.0145*math.sin(math.radians(j*72)), .0145*math.cos(math.radians(j*72)), 0], [.022, .022, .010], PINK) for j in range(5)]
        pink.append(yaw(f"fl{k}", a, [grp("f", petals, at=[0, Y+h, r], rotate=[-10, 0, 0])]))
        centre.append(yaw(f"ce{k}", a, [ball("c", [0, Y+h, r+.0045], [.013, .013, .008], LEAD)]))
        for s in (-1, 1):
            green.append(yaw(f"lf{k}{s}", a+30+s*9, [grp("l", [ball("leaf", [0, 0, 0], [.020, .048, .010], GREEN)], at=[0, Y+.034, rr(.034)-.0005], rotate=[-8, 0, -s*35])]))
    bulb = [ball("bulb", [0, .385, 0], .05, "#fff3cf")]
    return "Stained glass table lamp 49 cm: bronze baluster foot, leaded dome shade with a flower band and scalloped rim", [
        layer("Bronze", "bronze", base), layer("Lead", "lead", [lead, *rings, *centre], rough=.5), layer("Glass_cream", "stained_glass", [shade], rough=.25),
        layer("Glass_pink", "stained_glass", pink, rough=.2), layer("Glass_green", "stained_glass", green, rough=.2), layer("Lamp", "lamp", bulb)], {"mount": "surface"}


@piece("pendulum_clock")
def pendulum_clock():
    # mantel pendulum clock 36 cm wide, 59 cm high, 14 cm deep
    W, W2, W3, BRASS, FACE, INK = "#8f4d2a", "#71391f", "#a55d33", "#c9a24a", "#efe5c9", "#2e2620"
    base = [bx("plinth", -.180, .180, 0, .058, -.075, .075, W, round=.004), bx("notch", -.110, .110, -.01, .022, -.1, .1, W, mode="sub", round=.01),
            bx("step", -.168, .168, .058, .076, -.068, .068, W3, round=.006)]
    case = grp("case", [bx("body", -.140, .140, .07, .41, -.055, .050, W), cyl("arch", [0, .41, -.0025], .140, .105, W, axis="z"),
                        bx("window", -.090, .090, .105, .335, -.028, .1, W2, mode="sub", round=.004), cyl("seat", [0, .430, .060], .114, .030, W2, axis="z", mode="sub")])
    hood = grp("hood", [cyl("o", [0, .41, 0], .163, .130, W3, axis="z", round=.05), cyl("i", [0, .41, 0], .132, .3, W3, axis="z", mode="sub"), bx("cut", -.2, .2, .2, .41, -.2, .2, W3, mode="sub")])
    ledges = [bx("ledge", .118, .180, .398, .418, -.066, .072, W3, round=.004, mirror="x"),
              lathe("col", [.116, 0, .056], [[.019, .076], [.019, .095], [.012, .105], [.014, .24], [.011, .375], [.019, .385], [.019, .400]], W3, mirror="x")]
    door = [bx("door_top", -.098, .098, .312, .335, .048, .058, W3), bx("door_bot", -.098, .098, .092, .112, .048, .058, W3), bx("door_side", .082, .100, .092, .335, .048, .058, W3, mirror="x")]
    face = [cyl("dial", [0, .430, .048], .112, .014, FACE, axis="z")]
    bez = [torus("bezel", [0, .430, .056], .112, .008, BRASS, axis="z")]
    marks = [grp(f"m{k}", [bx("b", -.0035, .0035, .074, .096 if k % 3 == 0 else .090, .052, .058, INK)], at=[0, .430, 0], rotate=[0, 0, k*30]) for k in range(12)]
    hands = [rod("hour", [0, .430, .060], [-.042, .462, .060], .0045, INK, round_=1), rod("minute", [0, .430, .062], [.066, .468, .062], .0035, INK, round_=1), cyl("pin", [0, .430, .060], .009, .014, INK, axis="z")]
    pend = [rod("stem", [0, .322, .012], [0, .175, .012], .0050, BRASS), cyl("bob", [0, .165, .012], .042, .014, BRASS, axis="z", round=.6), cyl("bobc", [0, .165, .019], .018, .006, BRASS, axis="z", round=.5),
            rod("drop", [0, .13, .012], [0, .116, .012], .007, BRASS, round_=1), rod("pivot", [0, .322, -.03], [0, .322, .016], .006, BRASS)]
    return "Mantel clock with arched hood, two turned columns, dial and a brass pendulum behind the open window", [
        layer("Wood", "lumber", [*base, case, hood, *ledges, *door], finish="varnished"), layer("Paper_face", "paper", face), layer("Brass", "brass", bez),
        layer("Iron", "iron", marks+hands), layer("Brass_pendulum", "brass", pend)], {"mount": "surface", "parts": {"pendulum": part(["Brass_pendulum"], "hinge", [0, .322, .012], [0, 0, 1])}}


@piece("throw_pillow")
def throw_pillow():
    # 46 x 46 cm cushion, 15 cm thick in the middle, standing on its lower edge
    TEAL, MID, BEIGE, DARK = "#6fa7ac", "#e3dccd", "#c4b49c", "#55888e"
    H, CY = .232, .232
    def body(c, g=0):
        T = .078; R = (.248**2+T*T)/(2*T)
        out = [cyl("za", [0, CY, -(R-T)], R+g, .6, c, rotate=[0, 0, 90]) ]
        a = cyl("zf", [0, CY, -(R-T)], R+g, .7, c, axis="x"); b = cyl("zb", [0, CY, R-T], R+g, .7, c, axis="x", mode="intersect", blend=.02)
        e = cyl("xf", [0, CY, -(R-T)], R+g, .7, c, mode="intersect", blend=.02); f = cyl("xb", [0, CY, R-T], R+g, .7, c, mode="intersect", blend=.02)
        out = [a, b, e, f, bx("square", -H-g, H+g, CY-H-g, CY+H+g, -.1, .1, c, mode="intersect", blend=.015)]
        # pinched corners: the sides bow in
        S0 = 1.2
        for n, at in (("l", [-(H+S0-.014), CY, 0]), ("r", [H+S0-.014, CY, 0])): out.append(cyl(n, at, S0-g, .4, c, axis="z", mode="sub", blend=.012))
        for n, at in (("t", [0, CY+H+S0-.014, 0]), ("u", [0, CY-H-S0+.014, 0])): out.append(cyl(n, at, S0-g, .4, c, axis="z", mode="sub", blend=.012))
        return grp("pillow", out)
    def band(n, x0, x1, c): return grp(n, [body(c), bx("slab", x0, x1, -.1, .6, -.2, .2, c, mode="intersect")])
    def patch(n, c, shapes): return grp(n, [body(c, .0022), grp("mask", shapes, mode="intersect")])
    mid = [patch("diamonds", DARK, [grp(f"d{i}{s}", [bx("o", -.040, .040, -.040, .040, -.2, .2, DARK), bx("i", -.022, .022, -.022, .022, -.3, .3, DARK, mode="sub")], at=[0, y, s*.1], rotate=[0, 0, 45], size=1)
                                    for i, y in enumerate((.085, .232, .379)) for s in (1,)])]
    dots = [patch("dots", DARK, [bx(f"q{i}", -.014, .014, y-.014, y+.014, -.2, .2, DARK) for i, y in enumerate((.1585, .3055))])]
    left = [patch("lstripes", MID, [bx(f"s{i}", -.3, -.082, y-.006, y+.006, -.2, .2, MID) for i, y in enumerate((.075, .13, .232, .334, .39))])]
    right = [patch("rstripes", MID, [bx(f"s{i}", .082, .3, y-.010, y+.010, -.2, .2, MID) for i, y in enumerate((.095, .175, .29, .37))])]
    return "Throw cushion 46 cm: soft, pinched corners, three woven bands with diamonds and stripes", [
        layer("Cotton_teal", "cotton", [band("l", -.3, -.0755, TEAL)], hollow=True), layer("Cotton", "cotton", [band("m", -.0755, .0755, MID), *left], hollow=True),
        layer("Cotton_beige", "cotton", [band("r", .0755, .3, BEIGE)], hollow=True), layer("Cotton_pattern", "cotton", mid+dots+right, hollow=True)], {"mount": "surface"}


@piece("curtains_striped")
def curtains_striped():
    # one curtain 1.25 x 1.65 m on a 1.55 m wooden pole, hung on a wall
    NAVY, WHITE, WOOD = "#7084bd", "#f2eee3", "#a6754a"
    W, A, Z, top = 1.26, .042, .095, 1.66
    def zz(x, amp): return Z+amp*math.cos(2*math.pi*(x+W/2)/(W/7)+math.pi)
    navy, white = [], []
    N = 70
    for i in range(N):
        x0, x1 = -W/2+W*i/N, -W/2+W*(i+1)/N
        stripe = int((i+2.5)//5) % 2   # white on the front crests
        col, out = (WHITE, white) if stripe else (NAVY, navy)
        a, b = (x0, zz(x0, A)), (x1, zz(x1, A))
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        out.append(box(f"s{i}", P((a[0]+b[0])/2, (.02+top)/2, (a[1]+b[1])/2), P(math.dist(a, b)+.007, top-.02, .026), col, rotate=[0, round(-ang, 3), 0], round=.004))
    ry = 1.585
    pole = [rod("pole", [-.74, ry, Z], [.74, ry, Z], .019, WOOD), ball("end", [.757, ry, Z], .066, WOOD, mirror="x"), cyl("collar", [.722, ry, Z], .027, .02, WOOD, axis="x", mirror="x"),
            rod("arm", [.69, ry, 0], [.69, ry, Z], .014, WOOD, mirror="x"), cyl("plate", [.69, ry, .006], .032, .012, WOOD, axis="z", mirror="x")]
    return "Striped curtain in broad soft folds, navy and white, threaded on a wooden pole with knobs", [
        layer("Cotton_navy", "cotton", navy, hollow=True), layer("Cotton_white", "cotton", white, hollow=True), layer("Wood", "lumber", pole)], {"mount": "wall"}


@piece("window_blinds")
def window_blinds():
    # white aluminium blind 1.0 x 1.15 m
    AL, AL2, CORD = "#e8e8e6", "#cfd0d0", "#f4f3ee"
    head_ = [bx("rail", -.515, .515, 1.085, 1.15, 0, .065, AL, round=.006), bx("groove", -.49, .49, 1.110, 1.116, .062, .08, AL, mode="sub"), bx("cap", .505, .522, 1.082, 1.152, 0, .068, AL2, mirror="x", round=.004)]
    slats = [grp(f"sl{i}", [bx("s", -.50, .50, -.0065, .0065, -.026, .026, AL, round=.004)], at=[0, .075+i*.050, .034], rotate=[24, 0, 0]) for i in range(20)]
    bottom = [bx("bottom", -.502, .502, 0, .036, .012, .056, AL2, round=.008)]
    cords = [rod("ladder", [.30, .02, .060], [.30, 1.09, .060], .0065, CORD, mirror="x"), rod("ladder_b", [.30, .02, .010], [.30, 1.09, .010], .0065, CORD, mirror="x"),
             rod("wand", [-.385, .34, .072], [-.385, 1.10, .072], .0075, CORD), cyl("knob", [-.385, .33, .072], .012, .045, CORD, round=.4)]
    return "White aluminium window blind: head rail, twenty tilted slats, bottom rail, ladder cords and a wand", [
        layer("Aluminium", "aluminium", head_+slats+bottom, rough=.45, metal=.25, finish="painted"), layer("Plastic", "plastic", cords)], {"mount": "wall"}


@piece("venetian_blind")
def venetian_blind():
    # wooden venetian blind 1.05 x 1.12 m, broad slats, valance
    W1, W2, W3, TAPE = "#b97d46", "#c78d55", "#9c6434", "#8d5a30"
    val = [bx("valance", -.535, .535, 1.035, 1.12, .062, .085, W2, round=.004), bx("return", .512, .535, 1.035, 1.12, 0, .07, W2, mirror="x"),
           bx("top_lip", -.545, .545, 1.105, 1.125, 0, .095, W3, round=.004), bx("rail", -.50, .50, 1.045, 1.09, 0, .065, W3)]
    slats = [grp(f"sl{i}", [bx("s", -.50, .50, -.0065, .0065, -.033, .033, W1, round=.004)], at=[0, .085+i*.062, .042], rotate=[38, 0, 0]) for i in range(16)]
    bottom = [bx("bottom", -.502, .502, 0, .046, .016, .068, W3, round=.006)]
    cords = [rod("tape", [.31, .02, .072], [.31, 1.05, .072], .0065, TAPE, mirror="x"), rod("tape_b", [.31, .02, .012], [.31, 1.05, .012], .0065, TAPE, mirror="x"),
             rod("wand", [-.27, .38, .096], [-.27, 1.04, .096], .0085, TAPE), cyl("knob", [-.27, .365, .096], .013, .05, TAPE, round=.4), rod("hook", [-.27, 1.04, .096], [-.27, 1.05, .070], .007, TAPE)]
    return "Wooden venetian blind: valance, sixteen broad tilted slats, ladder strings and a wand", [
        layer("Wood", "lumber", val+slats+bottom, finish="varnished"), layer("Cotton", "cotton", cords)], {"mount": "wall"}


@piece("table_runner")
def table_runner():
    # linen runner 1.6 m x 36 cm lying on a table with a few soft folds, fringe at both ends
    CREAM, BROWN, TAUPE = "#f6eeda", "#b28d6c", "#d3c0a4"
    def yy(x): return .008+.009*math.exp(-((x+.36)/.085)**2)+.014*math.exp(-((x-.18)/.07)**2)+.011*math.exp(-((x-.55)/.075)**2)
    bands = [(-.180, -.135, CREAM), (-.135, -.105, BROWN), (-.105, -.075, CREAM), (-.075, -.058, TAUPE), (-.058, .058, TAUPE), (.058, .075, CREAM), (.075, .105, BROWN), (.105, .135, CREAM), (.135, .180, CREAM)]
    bands = [(-.180, -.130, CREAM), (-.130, -.095, BROWN), (-.095, -.070, CREAM), (-.070, .070, TAUPE), (.070, .095, CREAM), (.095, .130, BROWN), (.130, .180, CREAM)]
    by = {CREAM: [], BROWN: [], TAUPE: []}
    N = 30; L0 = .74
    for i, (z0, z1, c) in enumerate(bands):
        pts = [(-L0+2*L0*k/N, yy(-L0+2*L0*k/N)) for k in range(N+1)]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
            by[c].append(box(f"r{i}_{k}", P((a[0]+b[0])/2, (a[1]+b[1])/2, (z0+z1)/2), P(math.dist(a, b)+.004, .016, z1-z0), c, rotate=[0, 0, round(ang, 3)]))
    fr = []
    for s in (-1, 1):
        for k in range(12):
            z = -.165+k*.030
            fr.append(rod(f"t{s}{k}", [s*(L0-.005), .008, z], [s*(L0+.070), .0075, z+.004*(-1)**k], .0075, CREAM, round_=.5))
        fr.append(rod(f"knot{s}", [s*(L0+.008), .009, -.174], [s*(L0+.008), .009, .174], .009, CREAM, round_=1))
    return "Linen table runner 1.6 m with lengthwise stripes, soft folds and knotted fringe", [
        layer("Linen", "linen", by[CREAM]+fr, hollow=True), layer("Linen_brown", "linen", by[BROWN], hollow=True), layer("Linen_taupe", "linen", by[TAUPE], hollow=True)], {"mount": "surface", "setting": ["kitchen"]}


@piece("placemat")
def placemat():
    # round jute placemat 38 cm: one coiled rope shown as rings
    A, B = "#e8c690", "#d3ab74"
    ra, rb = [cyl("heart", [0, .008, 0], .016, .016, A, round=.5)], []
    for i in range(1, 11):
        (ra if i % 2 == 0 else rb).append(torus(f"coil{i}", [0, .0095, 0], .008+i*.0178, .0095, A if i % 2 == 0 else B))
    under = [cyl("under", [0, .005, 0], .185, .007, B)]
    return "Round woven placemat 38 cm of coiled jute rope", [layer("Straw", "straw", ra+under, rough=.9), layer("Straw_shade", "straw", rb, rough=.9)], {"mount": "surface", "setting": ["kitchen"]}


@piece("napkin_ring")
def napkin_ring():
    # rolled napkin 27 cm long, 6 cm thick, in a steel ring 4 cm wide; lies along x
    N1, N2, SV = "#fbf9f4", "#ebe7de", "#c4bdb1"
    y = .037
    roll = grp("roll", [lathe("body", [0, 0, 0], [[.028, -.135], [.033, -.125], [.033, -.075], [.028, -.020], [.028, .020], [.033, .075], [.034, .125], [.029, .135]], N1, rotate=[0, 0, -90]),
                        torus("swirl_a", [.136, 0, 0], .019, .0028, N1, axis="x", mode="sub"), torus("swirl_b", [-.136, 0, 0], .019, .0028, N1, axis="x", mode="sub"),
                        cyl("core_a", [.137, .003, .002], .007, .02, N1, axis="x", mode="sub"), cyl("core_b", [-.137, .003, .002], .007, .02, N1, axis="x", mode="sub")], at=[0, y, 0])
    flap = [bx("flap", .030, .128, y+.012, y+.020, -.001, .033, N2, rotate=[0, 0, 0], round=.004), bx("flap_b", -.128, -.030, y+.012, y+.020, -.001, .033, N2, round=.004)]
    flap = [grp(f"fl{i}", [lathe("o", [0, 0, 0], [[.0345, a], [.0345, b]], N2, rotate=[0, 0, -90]), bx("sector", -.2, .2, 0, .06, .006, .06, N2, mode="intersect")], at=[0, y, 0], rotate=[-18, 0, 0]) for i, (a, b) in enumerate(((.045, .126), (-.126, -.045)))]
    def spiral(n, x): return fine(n, [spl("s", [[x, (rr*math.sin(t))+y, rr*math.cos(t), .0018] for t, rr in ((i*math.pi/3, .006+.0017*i) for i in range(13))], "#c9c4ba")], 10)
    ends = [spiral("sp_a", .1355), spiral("sp_b", -.1355)]
    tip = [grp("corner", [poly("c", [(.085, 0), (.150, 0), (.150, .030)], .012, .019, N2, soft=.003)], at=[0, y+.006, .012], rotate=[-20, 0, 0])]
    band = grp("band", [cyl("o", [0, 0, 0], .0372, .042, SV, axis="x", round=.1), cyl("i", [0, 0, 0], .0295, .08, SV, axis="x", mode="sub")], at=[0, y, 0])
    rims = [torus(f"rim{s}", [s*.019, y, 0], .0362, .0032, SV, axis="x") for s in (-1, 1)]
    return "Rolled white napkin in a brushed steel napkin ring", [layer("Linen", "linen", [roll, *flap, *ends, *tip], hollow=True), layer("Steel", "stainless_steel", [band, *rims])], {"mount": "surface", "setting": ["kitchen"], "is": "napkin_ring"}


@piece("coaster")
def coaster():
    # coasters 10 cm: slate, two cork in a stack, a second slate leaning on them
    CORK, CORK2, SL = "#dcab7a", "#c89465", "#6a6f75"
    def disc(n, at, c, **k): return cyl(n, at, .050, .0095, c, round=.15, **k)
    slate = [disc("base", [-.018, .0048, 0], SL), grp("lean", [disc("d", [0, 0, 0], SL)], at=[.052, .0200, .014], rotate=[0, 0, -17])]
    cork = [disc("c1", [-.018, .0143, 0], CORK), disc("c2", [-.020, .0238, -.002], CORK2)]
    return "Round coasters: two of cork and one of slate stacked, a slate one leaning against them", [layer("Stone", "stone", slate), layer("Cork", "cork", cork)], {"mount": "surface", "setting": ["home"]}


@piece("centerpiece")
def centerpiece():
    # wooden bowl 36 cm across with pine cones and wooden balls
    OAK, OAK2, C1, C2, C3 = "#b67c4b", "#96633a", "#8e6342", "#ab5040", "#e3c9a0"
    bowl = shell("bowl", [[.095, 0], [.105, .008], [.150, .032], [.176, .070], [.182, .105]], .016, OAK, floor=.022, inside=OAK2)
    lip = torus("lip", [0, .105, 0], .174, .0085, OAK)
    def cone_(n, at, r, h, c, tilt=(0, 0, 0)):
        kids = [lathe("core", [0, 0, 0], [[r*.35, 0], [r*.72, h*.22], [r*.6, h*.55], [r*.2, h*.90], [r*.05, h]], c)]
        rows = [(.10, .66), (.26, .80), (.43, .74), (.59, .60), (.74, .42), (.87, .24)]
        for i, (fy, fr) in enumerate(rows):
            for j in range(7):
                kids.append(yaw(f"s{i}_{j}", j*360/7+i*26, [grp("t", [ball("sc", [0, 0, 0], [r*.56, r*.24, r*.50], c)], at=[0, h*fy, r*fr], rotate=[-32, 0, 0])]))
        return grp(n, kids, at=P(at[0], at[1]+.022, at[2]), rotate=list(tilt))
    brown = [cone_("big", [-.040, .040, -.050], .060, .150, C1, (-8, 0, 8)), cone_("mid", [.020, .045, .005], .044, .100, C1, (10, 20, -10)), cone_("back", [-.105, .045, .000], .040, .080, C1, (0, 0, 30))]
    red = [cone_("red1", [-.010, .042, .085], .040, .066, C2, (20, 0, 50)), cone_("red2", [.108, .060, -.010], .042, .080, C2, (0, 0, -20)), cone_("red3", [-.108, .058, .052], .034, .062, C2, (15, 0, 25))]
    pale = [cone_("pale1", [.075, .048, -.078], .050, .100, C3, (-15, 0, -12)), cone_("pale2", [.070, .048, .072], .046, .078, C3, (30, 0, -15))]
    balls = [ball("b1", [-.075, .097, .080], .056, "#b28354"), ball("b2", [.010, .086, -.100], .065, "#b28354"), ball("b3", [-.030, .106, .035], .048, "#6f5a46")]
    fill = [lathe("fill", [0, 0, 0], [[.085, .020], [.140, .055], [.120, .080], [.040, .088]], OAK2)]
    return "Turned wooden bowl filled with pine cones and wooden balls", [layer("Wood", "oak", [bowl, lip, *fill]), layer("Wood_cones", "lumber", brown, rough=.85), layer("Wood_red", "lumber", red, rough=.85),
        layer("Wood_pale", "lumber", pale, rough=.85), layer("Wood_balls", "lumber", balls, rough=.5)], {"mount": "surface", "setting": ["home"]}


@piece("music_stand")
def music_stand():
    # folding music stand 1.28 m, desk 50 x 33 cm, empty
    K, K2 = "#55585f", "#7b7f87"
    legs = []
    for k in range(3):
        legs.append(yaw(f"leg{k}", k*120+60, [rod("l", [0, .275, .012], [0, .012, .300], .0095, K), ball("foot", [0, .013, .302], .026, K2), rod("stay", [0, .130, .010], [0, .145, .165], .0075, K)]))
    post = [rod("low", [0, .10, 0], [0, .74, 0], .0135, K), rod("up", [0, .72, 0], [0, 1.09, 0], .0095, K), cyl("hub", [0, .272, 0], .025, .045, K2, round=.2), cyl("slide", [0, .132, 0], .022, .035, K2, round=.2),
            cyl("clamp", [0, .735, 0], .022, .050, K2, round=.2), rod("screw", [0, .735, 0], [.045, .735, 0], .008, K2), ball("wing", [.050, .735, 0], [.014, .034, .022], K2),
            cyl("joint", [0, 1.09, -.004], .019, .046, K2, axis="x", round=.2)]
    R_ = .0085
    frame = [rod("top", [-.248, .150, 0], [.248, .150, 0], R_, K, round_=1), rod("side", [.248, -.155, 0], [.248, .150, 0], R_, K, round_=1, mirror="x"), rod("bottom", [-.248, -.150, 0], [.248, -.150, 0], R_, K),
             rod("diag", [.248, .150, 0], [.0, -.150, 0], .0075, K, mirror="x"), bx("spine", -.022, .022, -.150, .175, -.007, .007, K, round=.004), bx("clip", -.012, .012, .165, .190, -.010, .010, K2),
             bx("ledge", -.252, .252, -.168, -.154, -.004, .052, K, round=.003), bx("lip", -.252, .252, -.158, -.136, .040, .053, K, round=.003), rod("back", [0, -.07, -.004], [0, -.07, -.03], .012, K2)]
    desk = grp("desk", frame, at=[0, 1.135, .035], rotate=[-18, 0, 0])
    neck = rod("neck", [0, 1.085, 0], [0, 1.072, .004], .010, K2)
    link = rod("link", [0, 1.09, -.004], [0, 1.115, .010], .010, K2)
    return "Black folding music stand: tripod, telescope pole, empty tilted wire desk with a ledge", [layer("Steel", "steel", legs+post+[desk, neck, link], rough=.5, finish="painted")], {"setting": ["home"]}


@piece("bird_figurine")
def bird_figurine():
    # porcelain songbird 16 cm from beak to tail, 13 cm high; head to +z
    # side view (z, y): head centre (.040, .092) r .030; body centre (.012, .052) half .052 x .044; tail tip (-.082, .104); beak tip (.084, .088)
    BLUE, PALE, WHITE, ORANGE, DARK = "#a6cae6", "#628fbb", "#f0ece2", "#e19a5c", "#1c1c20"
    def form(c, g=0):
        return grp("form", [ball("body", [0, .052, .012], [.084+2*g, .086+2*g, .104+2*g], c), ball("head", [0, .091, .040], [.058+2*g, .058+2*g, .060+2*g], c, blend=.022),
                            ball("rump", [0, .060, -.022], [.050+2*g, .046+2*g, .060+2*g], c, blend=.025),
                            spl("tail", [[0, .060, -.030, .018+g], [0, .080, -.058, .012+g], [0, .098, -.078, .009+g]], c, blend=.014)])
    def split(c, keep):
        # the line between white breast and blue back, falling towards the tail under the face
        cut = bx("above", -.2, .2, 0, .3, -.3, .3, c)
        cut = box("above", [0, .066+.15, .03], [.4, .3, .6], c, rotate=[-12, 0, 0], mode="intersect" if keep else "sub")
        return grp("part", [form(c), cut])
    tailfl = grp("fan", [spl("t", [[0, .075, -.050, .011], [0, .100, -.084, .0085]], BLUE), spl("tl", [[.006, .072, -.048, .009], [.017, .093, -.080, .0075]], BLUE, mirror="x")])
    blue = [split(BLUE, True), tailfl]
    white = [split(WHITE, False)]
    wing = grp("wing", [form(PALE, .0036), grp("mask", [ball("w1", [0, .058, .014], [.2, .040, .048], PALE), ball("wt", [0, .068, -.028], [.2, .022, .066], PALE, rotate=[22, 0, 0], blend=.008)], mode="intersect"),
                         *[rod(f"f{i}", [-.1, a, .000-i*.004], [.1, b, -.058], .0020, PALE, mode="sub", blend=.0008) for i, (a, b) in enumerate(((.070, .077), (.058, .070), (.045, .061)))]])
    beak = [lathe("beak", [0, .090, .066], [[.0115, 0], [.0065, .010], [.0018, .020]], ORANGE, rotate=[94, 0, 0])]
    eyes = [ball("eye", [.0238, .100, .056], [.010, .012, .012], DARK, mirror="x")]
    toes = [grp("foot", [ball("pad", [0, .006, 0], [.014, .012, .016], ORANGE), rod("t0", [0, .005, 0], [0, .005, .018], .0048, ORANGE, round_=1), rod("t1", [0, .005, 0], [.010, .005, .014], .0045, ORANGE, round_=1),
                         rod("t2", [0, .005, 0], [-.010, .005, .014], .0045, ORANGE, round_=1), rod("leg", [0, .006, 0], [0, .022, -.004], .0055, ORANGE)], at=[.018, 0, .030], mirror="x")]
    return "Glazed porcelain songbird: blue back and wings, white breast, raised tail", [
        layer("Porcelain_blue", "porcelain", blue, finish="glazed", hollow=True), layer("Porcelain_white", "porcelain", white, finish="glazed", hollow=True), layer("Porcelain_wing", "porcelain", [wing], finish="glazed", hollow=True),
        layer("Porcelain_beak", "porcelain", beak+toes, finish="glazed"), layer("Obsidian", "obsidian", eyes)], {"mount": "surface", "depicts": "bird"}


@piece("porcelain_doll")
def porcelain_doll():
    # sitting doll 37 cm: porcelain head (the human head at .48), bell dress spread out, lace bonnet, boots forward
    SKIN, LIP, DARK, HAIR, DRESS, TRIM, BOOT, IRIS, BROW = "#f4ddcb", "#d98880", "#8a5a4a", "#a5683a", "#efe7d3", "#cfb785", "#8a5b3c", "#4f7089", "#8a5a38"
    K = .57; HY = .222
    def loc(n, kids): return grp(n, kids, at=[0, HY, .0], size=K)
    # a child's face from the human head: no adult hollows or neck muscles, full cheeks, small nose, big eyes
    drop = ("hollow", "temple", "strap", "throat", "cheekbone", "bridge", "wing", "lids", "chin", "upper_lip", "bow", "lower_lip", "mouth_line", "under_lip")
    skin = [q for q in head(SKIN, lip=LIP, dark=DARK, open_eyes=False) if q["name"] not in drop]
    X = dict(mirror="x")
    at_ = [q["name"] for q in skin].index("back")+1   # the long adult jaw is cut short before the neck joins
    skin[at_:at_] = [bx("short", -.1, .1, -.1, .026, -.005, .2, SKIN, mode="sub", round=.018, blend=.014)]
    skin += [ball("upper_lip", [.0062, .0555, .0975], [.020, .0085, .013], LIP, blend=.003, rotate=[0, 18, -12], **X), ball("lower_lip", [0, .0475, .0968], [.024, .0105, .013], LIP, blend=.003),
             ball("mouth_line", [0, .0515, .1040], [.024, .0022, .012], DARK, mode="sub", blend=.001)]
    skin += [ball("chin", [0, .034, .080], [.040, .024, .032], SKIN, blend=.014), ball("jaw", [.031, .050, .054], [.056, .048, .056], SKIN, blend=.022, **X),
             ball("cheek", [.034, .072, .068], [.056, .054, .050], SKIN, blend=.028, **X), spl("bridge", [[0, .120, .090, .008], [0, .100, .097, .0078], [0, .087, .103, .0085]], SKIN, blend=.012),
             ball("lids", [.0325, .1120, .0795], [.038, .034, .030], SKIN, blend=.006, **X)]
    skin += [grp(f"open{k}", [almond("cut", [0, 0, 0], .0092, .0158, .034, SKIN)], at=[k*.0325, .1115, .100], rotate=[0, k*8, 90], mode="sub", blend=.001) for k in (1, -1)]
    face = loc("head", skin)
    eyes = loc("eyes", [ball("white", [.0322, .1115, .0795], [.031, .029, .027], "#f8f6f1", **X), ball("iris", [.0318, .1115, .0925], [.0158, .0158, .0050], IRIS, **X), ball("pupil", [.0318, .1115, .0947], [.0072, .0072, .0024], "#1d1a1a", **X),
                        ball("spark", [.0345, .1145, .0955], [.0034, .0034, .002], "#ffffff", **X), rod("brow", [.0150, .1365, .0975], [.0470, .1370, .0860], .0022, BROW, round_=1, **X)])
    # hair: cap over the skull, fringe, ringlets to the shoulders
    cap = grp("cap", [ball("c", [0, .148, -.014], [.172, .178, .204], HAIR), ball("face_open", [0, .085, .108], [.140, .172, .140], HAIR, mode="sub", blend=.006), bx("low", -.2, .2, -.1, .055, -.2, .2, HAIR, mode="sub", round=.02)])
    fringe = [ball(f"lock{i}", [x, y, z], [.048, .040, .024], HAIR, blend=.014) for i, (x, y, z) in enumerate([(0, .166, .092), (.028, .163, .086), (-.028, .163, .086), (.052, .148, .068), (-.052, .148, .068)])]
    curls = []
    for i, (x, y, z, d) in enumerate([(.076, .100, .020, .040), (.082, .064, .018, .044), (.090, .028, .012, .046), (.080, -.002, .020, .040), (.066, .045, -.045, .056), (.060, .008, -.050, .052), (.022, .030, -.072, .060), (.022, -.004, -.066, .050)]):
        curls.append(ball(f"curl{i}", [x, y, z], [d, d*.9, d], HAIR, blend=.004, mirror="x"))
    hair = loc("hair", [cap, *fringe, *curls])
    # bonnet: crown set back on the head and a frill round the face
    crown = grp("crown", [ball("c", [0, .178, -.030], [.196, .160, .178], DRESS), ball("in", [0, .158, -.004], [.170, .168, .190], DRESS, mode="sub"), bx("front", -.2, .2, -.1, .4, .045, .3, DRESS, mode="sub")])
    frill = []
    for i in range(17):
        a = math.radians(-20+i*13.75)
        frill.append(ball(f"fr{i}", [.098*math.cos(a), .122+.098*math.sin(a), .046-.006*math.sin(a)], [.042, .042, .026], DRESS, blend=.004))
    bonnet = loc("bonnet", [crown, *frill])
    # dress
    skirt = [lathe("skirt", [0, 0, 0], [[.140, 0], [.146, .010], [.112, .028], [.076, .062], [.052, .105], [.038, .130]], DRESS)]
    skirt = grp("skirt", skirt+[yaw(f"fold{k}", k*30+15, [rod("g", [0, .110, .068], [0, .016, .160], .012, DRESS, round_=1)], mode="sub", blend=.014) for k in range(12)])
    hem = [ball(f"h{k}", [.140*math.sin(math.radians(k*15)), .011, .140*math.cos(math.radians(k*15))], [.038, .022, .038], DRESS, blend=.003) for k in range(24)]
    trim = [torus("hemline", [0, .026, 0], .1155, .0040, TRIM), torus("waist", [0, .122, 0], .041, .0062, TRIM)]
    bodice = [lathe("bodice", [0, 0, 0], [[.038, .118], [.043, .150], [.050, .182], [.045, .202], [.030, .216], [.022, .230]], DRESS),
              spl("arm", [[.040, .192, 0, .022], [.068, .162, .006, .030], [.075, .130, .022, .019], [.076, .108, .044, .010]], DRESS, blend=.006, mirror="x"),
              ball("puff", [.050, .185, 0], [.046, .050, .046], DRESS, blend=.008, mirror="x"), torus("cuff", [.0765, .108, .046], .010, .0048, DRESS, mirror="x")]
    collar = [ball(f"col{i}", [.028*math.sin(math.radians(a)), .226-.012*max(0, math.cos(math.radians(a))), .028*math.cos(math.radians(a))], [.024, .012, .024], DRESS, blend=.003) for i, a in enumerate(range(0, 360, 36))]
    buttons = [ball(f"btn{i}", [0, y, z], .009, TRIM) for i, (y, z) in enumerate([(.190, .048), (.168, .048), (.146, .043)])]
    hands = [grp("hand", [ball("palm", [.077, .093, .054], [.018, .028, .016], SKIN), *[rod(f"f{j}", [.072+j*.005, .088, .056], [.071+j*.0055, .068, .066], .0033, SKIN, round_=1, blend=.002) for j in range(3)],
                          rod("thumb", [.070, .095, .058], [.062, .082, .068], .0038, SKIN, round_=1, blend=.002)], mirror="x")]
    boots = [grp("boot", [spl("leg", [[.030, .030, .09, .016], [.046, .024, .150, .015]], BOOT), ball("heel", [.049, .024, .163], [.038, .044, .038], BOOT, blend=.008),
                          ball("toe", [.054, .040, .168], [.034, .050, .032], BOOT, blend=.012), ball("sole", [.052, .033, .181], [.040, .064, .012], BOOT, blend=.004)], mirror="x")]
    stock = [rod("stocking", [.028, .03, .04], [.040, .027, .125], .015, DRESS, mirror="x")]
    return "Sitting porcelain doll: calm face, auburn ringlets, frilled bonnet, cream dress with trim, brown boots", [
        layer("Porcelain", "porcelain", [face, *hands], hollow=True, rough=.35), layer("Porcelain_eyes", "porcelain", [eyes], rough=.2), layer("Hair", "hair", [hair], rough=.6),
        layer("Cotton", "cotton", [skirt, *hem, *bodice, *collar, bonnet, *stock], hollow=True), layer("Silk_trim", "silk", [*trim, *buttons], rough=.6), layer("Leather", "leather", boots)], {
        "mount": "surface", "depicts": "girl", "sockets": {"head": {"takes": "head", "at": [0, round(HY+.135*K, 3), -.006], "size": .074}}}


@piece("nesting_bowls")
def nesting_bowls():
    # four stoneware mixing bowls stacked: 30, 25, 21, 17 cm
    CLAY, CLAY2, BAND, CREAM = "#bd9a74", "#a98a66", "#cbc5b0", "#ece5d3"
    layers, parts, y = [], {}, 0
    for i, (R_, H, lift, c) in enumerate(((.150, .120, 0, CLAY), (.124, .098, .058, CLAY2), (.107, .085, .099, CLAY), (.091, .072, .136, CREAM))):
        w = .0095
        prof = [[R_*.50, 0], [R_*.57, .007], [R_*.70, H*.14], [R_*.81, H*.27], [R_*.89, H*.42], [R_*.945, H*.60], [R_*.965, H*.80], [R_*.97, H]]
        body = shell("bowl", prof, w, c, at=[0, lift, 0], floor=.012, inside=CREAM)
        h0 = .66 if i == 0 else .80
        band = shell("band", [[R_*.962, H*h0], [R_*.99, H*(h0+.04)], [R_, H]], .012, CREAM if i == 3 else BAND, at=[0, lift, 0], floor=-1)
        lip = torus("lip", [0, lift+H, 0], R_*.97-.001, .0065, CREAM if i >= 2 else BAND)
        under = [cyl("foot", [0, (y+.010+lift+.006)/2, 0], R_*.45, lift+.006-y-.010, CLAY2)] if i else []
        y = lift
        n = f"Ceramic_{i+1}"
        layers.append(layer(n, "ceramic", [body, band, lip, *under], finish="glazed", rough=.3))
        if i: parts[f"bowl_{i+1}"] = part([n], "loose")
    return "Four stoneware bowls nested: cream glaze inside, a pale band under each rim", layers, {"mount": "surface", "setting": ["kitchen"], "parts": parts}


run(__file__)
