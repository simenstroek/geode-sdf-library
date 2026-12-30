"""Sheet 22, rows 7 and 8: fruit; and the fortune cookie made again."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

FOOD = {"mount": "surface", "setting": ["kitchen"]}
STEM, GREEN, LEAF = "#8a6a36", "#8f9a34", "#5f8a2c"


def fruit(shapes, name="Fruit", rough=.45): return layer(name, "fruit", shapes, rough=rough)
def bark(shapes): return layer("Bark", "bark", shapes)
def unit(v):
    l = math.sqrt(sum(q*q for q in v)) or 1
    return [q/l for q in v]
def aim(n):
    """Rotation that turns +y onto direction n."""
    n = unit(n)
    return [round(math.degrees(math.asin(max(-1, min(1, n[2])))), 2), 0, round(math.degrees(math.atan2(-n[0], n[1])), 2)]
def turn(n, kids, at=(0, 0, 0), r=(0, 0, 0), **k): return grp(n, kids, at=P(*at), rotate=list(r), **k)
def sm(n, pts, c, **k):
    """Spline in real metres, built ten times larger."""
    return fine(n, [spl("s", pts, c)], 10) if not k else grp(n, [fine(n+"_f", [spl("s", pts, c)], 10)], **k)
def rows(rx, ry, rz, nr, neq, t0=0, t1=math.pi):
    """Points and normals on an ellipsoid in staggered rings around y."""
    for i in range(nr):
        th = t0+(t1-t0)*(i+.5)/nr; cnt = max(4, round(neq*math.sin(th)))
        for j in range(cnt):
            ph = 2*math.pi*(j+.5*(i % 2))/cnt
            p = (rx*math.sin(th)*math.cos(ph), ry*math.cos(th), rz*math.sin(th)*math.sin(ph))
            yield p, unit((p[0]/rx**2, p[1]/ry**2, p[2]/rz**2))
def dome(n, R, c, H=None, at=(0, 0, 0), **k):
    """Lower half of an ellipsoid of revolution, its flat face at y = 0."""
    H = R if H is None else H
    prof = [P(max(R*math.sin(math.radians(t)), .0008), -H*math.cos(math.radians(t))) for t in (0, 15, 30, 45, 60, 75, 90)]
    return lathe(n, list(at), prof, c, **k)
def half_disc(n, rx, ry, z0, z1, c, top=0, **k):
    """Lower half of an elliptic disc facing +z, its straight edge at y = top."""
    return grp(n, [S("cylinder", "d", P(0, top, (z0+z1)/2), P(2*rx, z1-z0, 2*ry), c, axis="z"), bx("low", -rx-.02, rx+.02, top-ry-.02, top, z0-.02, z1+.02, c, mode="intersect")], **k)
def quarter(n, a, b, d, c, **k):
    """A quarter fruit: rounded below and behind, cut faces on y = 0 and z = 0."""
    return grp(n, [ball("e", [0, 0, 0], P(2*a, 2*b, 2*d), c), bx("cut", -a-.02, a+.02, -b-.02, 0, -d-.02, 0, c, mode="intersect")], **k)


# ------------------------------------------------------------------ bananas
@piece("bunch_of_bananas")
def bunch_of_bananas():
    # three bananas 19 cm, 3.6 cm thick, joined at a brown crown 10 cm up
    Y, Y2 = "#f4cd3a", "#eabd2c"
    crown = (-.074, .092, -.004)
    def banana(i, mid, c):
        pts = [[crown[0], crown[1]-.004, crown[2], .0075], [mid[0][0], mid[0][1], mid[0][2], .0092], [*mid[1], .0178], [*mid[2], .0190], [*mid[3], .0150], [*mid[4], .0072]]
        tip = ball(f"tip{i}", P(*mid[4]), .013, "#4e3a1c", blend=.002)
        return grp(f"banana{i}", [sm(f"b{i}", pts, c), tip])
    a = banana(0, [(-.082, .072, .014), (-.080, .040, .036), (-.040, .021, .060), (.004, .0175, .062), (.034, .020, .052)], Y)
    b = banana(1, [(-.060, .082, .006), (-.044, .050, .010), (-.006, .024, .020), (.040, .019, .022), (.082, .028, .014)], Y2)
    c = banana(2, [(-.064, .086, -.016), (-.038, .066, -.030), (.008, .038, -.040), (.058, .030, -.038), (.098, .042, -.030)], Y)
    necks = [sm(f"neck{i}", [[crown[0]+.002, crown[1]-.002, crown[2], .0085], [p[0], p[1], p[2], .0082]], "#c9c23c") for i, p in enumerate([(-.080, .074, .012), (-.062, .080, .004), (-.066, .083, -.012)])]
    top = sm("crown", [[crown[0]+.003, crown[1]-.008, crown[2], .0115], [crown[0]-.004, crown[1]+.010, crown[2], .0095]], "#8a6530")
    cap = ball("cap", [crown[0]-.0055, crown[1]+.0135, crown[2]], [.021, .010, .019], "#6b4a22", rotate=[0, 0, 22])
    return "Bunch of three curved bananas on a brown crown", [fruit([a, b, c, *necks]), bark([top, cap])], FOOD


# ------------------------------------------------------------------ passion fruit
@piece("passion_fruit")
def passion_fruit():
    # 6.4 cm purple fruit, and a half with white pith and yellow seed pulp
    R = .032; SKIN, SKIN2 = "#6e2740", "#8a3450"
    wr = [ball(f"dent{i}", P(*(q*1.035 for q in p)), [.009, .0035, .009], SKIN2, mode="sub", blend=.004, rotate=aim(n))
          for i, (p, n) in enumerate(rows(R, R*1.05, R, 5, 9, .35, 2.6)) if i % 2 == 0]
    whole = grp("whole", [ball("skin", [0, 0, 0], [2*R, 2.1*R, 2*R], SKIN), *wr], at=[-.026, R*1.05, -.014])
    stem = sm("stem", [[-.053, .030, .002, .0032], [-.062, .028, .008, .0026], [-.068, .030, .010, .0024]], STEM)
    r = .031
    shellh = grp("rind", [dome("skin", r, SKIN), dome("hole", r-.0025, SKIN, mode="sub", at=[0, .0006, 0])])
    pith = grp("pith", [dome("p", r-.0022, "#f3e2d4"), cyl("bore", [0, 0, 0], r-.0072, .012, "#f3e2d4", mode="sub")])
    pulp = [dome("pulp", r-.0068, "#e9b82e", at=[0, -.0035, 0])]
    seeds = []
    k = 0
    for rr, cnt in ((.018, 11), (.0105, 7), (.003, 2)):
        for j in range(cnt):
            a = 2*math.pi*(j+.3*k)/cnt
            seeds.append(ball(f"seed{k}_{j}", P(rr*math.cos(a), -.0035, rr*math.sin(a)), [.0056, .0036, .0042], "#8a6a1c" if (j+k) % 3 else "#4a3512", rotate=[0, round(-math.degrees(a), 1), 0]))
        k += 1
    half = turn("half", [shellh, pith, *pulp, *seeds], [.028, .0265, .022], (56, -8, 0))
    return "Passion fruit: a wrinkled purple one with a stalk and a half showing pith, pulp and seeds", [fruit([whole, half]), bark([stem])], FOOD


# ------------------------------------------------------------------ guava
@piece("guava")
def guava():
    # pear-shaped guava 9 cm high, and a quarter with pink flesh
    G, PINK = "#a5bf45", "#f08a86"
    body = lathe("body", [-.022, 0, -.012], [[.012, 0], [.028, .005], [.037, .020], [.0385, .034], [.034, .048], [.026, .063], [.020, .075], [.013, .084], [.004, .088]], G)
    eye = ball("eye", [-.022, .002, -.012], .007, "#6b5a24")
    stem = sm("stem", [[-.022, .086, -.012, .0026], [-.021, .095, -.012, .0022], [-.018, .101, -.012, .0022]], STEM)
    a, b, d = .040, .029, .030
    skin = quarter("skin", a, b, d, G)
    pale = half_disc("pale", a-.0022, b-.0022, -.004, .0006, "#eee6b0")
    flesh = half_disc("flesh", a-.0055, b-.0055, -.004, .0012, PINK)
    top = bx("topface", -a+.0055, a-.0055, -.002, .0006, -d+.009, .0006, "#f49c94", round=.001)
    core = [half_disc("core", .024, .0125, -.004, .0018, "#f6aaa0", top=-.001)]
    seeds = [ball(f"seed{i}", P(.019*math.cos(t), -.0015-.0095*math.sin(t), .0018), [.0032, .0048, .0022], "#f6dfa8", rotate=[0, 0, round(math.degrees(t)-90, 1)]) for i, t in enumerate(math.radians(q) for q in (14, 38, 62, 90, 118, 142, 166))]
    nub = ball("nub", [a-.001, -.001, -.002], .006, "#5f5220")
    wedge = turn("wedge", [skin, pale, flesh, top, *core, *seeds, nub], [.030, .0285, .027], (-24, -18, 8))
    return "Guava: a whole green pear-shaped fruit and a quarter with pink flesh and seeds", [fruit([body, wedge]), bark([stem, eye])], FOOD


# ------------------------------------------------------------------ lychee
@piece("lychee")
def lychee():
    # four lychees 3.8 cm: bumpy red shells, the front one half peeled
    R = .0182; C1, C2 = "#c4434e", "#d25a5e"
    def bumps(n, t0, t1, c, nr=9, neq=17):
        return [ball(f"{n}{i}", P(*(q*.985 for q in p)), .0058, c, blend=.0006) for i, (p, _) in enumerate(rows(R, R, R, nr, neq, t0, t1))]
    def one(n, at, c, ry, rz=0):
        return turn(n, [ball("core", [0, 0, 0], 2*R, c), *bumps("b", 0, math.pi, c)], at, (0, ry, rz))
    a = one("left", (-.028, .0205, .004), C1, 0, 12)
    b = one("right", (.028, .0205, -.008), "#b83c46", 30, -15)
    c = one("top", (-.001, .046, -.014), C2, 10, 20)
    cup = grp("cup", [ball("core", [0, 0, 0], 2*R, C1), *bumps("b", 1.45, math.pi, C1, 5, 17), ball("hole", [0, 0, 0], 2*R-.004, "#f0c4bc", mode="sub"),
                      ball("tear", [0, .016, .010], [.030, .032, .030], "#f0c4bc", mode="sub")])
    flesh = ball("flesh", [0, .001, .001], [.0325, .035, .0325], "#f4efe4")
    peeled = turn("peeled", [cup, flesh], (.004, .0205, .024), (14, 0, -18))
    twig = [sm("twig", [[-.020, .040, -.006, .0022], [-.024, .054, -.012, .0020], [-.034, .064, -.012, .0018]], STEM),
            sm("twig2", [[-.010, .050, -.012, .0020], [-.024, .054, -.012, .0020]], STEM),
            sm("stalk", [[-.044, .020, .006, .0022], [-.052, .012, .010, .0018]], STEM)]
    return "Lychees: three in their bumpy red shells and one half peeled, a twig", [fruit([a, b, c, peeled]), bark(twig)], FOOD


# ------------------------------------------------------------------ starfruit
def star(n, R, z0, z1, c, w=.30, soft=.0015, **k):
    arm = lambda i: turn(f"arm{i}", [poly("a", [(-w*R, 0), (0, -w*R*.8), (w*R, 0), (.09*R, .97*R), (0, R), (-.09*R, .97*R)], z0, z1, c, soft=soft)], r=(0, 0, 72*i))
    return grp(n, [arm(i) for i in range(5)], **k)


@piece("starfruit")
def starfruit():
    # 12 cm long with five deep ribs, and a star slice 7 cm leaning in front
    Y, EDGE, PALE = "#efc41f", "#b9b52a", "#f7dd62"
    ribs = []
    for i in range(5):
        kids = [ball("flat", [0, .0155, 0], [.116, .040, .0205], Y, blend=.0035),
                sm("edge", [[-.047, .025, 0, .0021], [-.022, .0325, 0, .0024], [.004, .0345, 0, .0024], [.030, .030, 0, .0022], [.049, .022, 0, .0019]], EDGE)]
        ribs.append(turn(f"rib{i}", kids, r=(72*i+4, 0, 0)))
    body = turn("body", [ball("core", [0, 0, 0], [.118, .042, .042], Y), *ribs], (-.018, .0295, -.018), (0, 18, 0))
    nub = ball("nub", [-.074, .030, .000], [.012, .008, .008], "#8a7a22", rotate=[0, 18, 0])
    r = .038
    sl = [star("slice", r, -.006, .006, Y), star("face", r*.86, .002, .0067, PALE, w=.29),
          star("heart", r*.36, .003, .0074, "#fbeeac", w=.34, soft=.0008)]
    for i in range(5):
        sl.append(turn(f"seed{i}", [ball("s", [0, .0125, .0073], [.0026, .0085, .0022], "#b98a2a")], r=(0, 0, 72*i)))
    slab = turn("star", sl, (.034, r*.81+.0012, .016), (-20, -10, 0))
    return "Starfruit: a whole ribbed fruit and a five-pointed slice with its seeds", [fruit([body, slab]), bark([nub])], FOOD


# ------------------------------------------------------------------ persimmon
@piece("persimmon")
def persimmon():
    # squat persimmon 8 cm wide, 6.5 cm high with its four-leaf calyx, and a wedge
    O, F = "#e8701c", "#f6a02e"
    body = grp("body", [ball("b", [-.020, .0325, -.014], [.083, .067, .083], O, round=0), ball("dimple", [-.020, .072, -.014], [.030, .016, .030], O, mode="sub", blend=.006)])
    cal = []
    for i in range(4):
        cal.append(turn(f"sepal{i}", [ball("s", [.015, .0000, 0], [.034, .0050, .027], "#8a9242", rotate=[0, 0, 9]), ball("tip", [.029, .0022, 0], [.014, .0042, .010], "#97904a", rotate=[0, 0, 20])], (-.020, .0632, -.014), (0, 90*i+28, 0)))
    knob = [cyl("disc", [-.020, .0645, -.014], .0095, .006, "#77702c", round=.3), sm("stem", [[-.020, .064, -.014, .0034], [-.019, .074, -.014, .0030]], STEM)]
    a, b, d = .037, .030, .028
    wedge = [quarter("skin", a, b, d, O), half_disc("flesh", a-.002, b-.002, -.004, .0008, F),
             bx("topface", -a+.004, a-.004, -.002, .0006, -d+.006, .0006, F, round=.001),
             ball("heart", [0, -.011, .0006], [.030, .016, .003], "#fbc05a")]
    for i, t in enumerate((25, 60, 120, 155)):
        a = math.radians(t)
        wedge.append(rod(f"ray{i}", (.012*math.cos(a), -.008-.006*math.sin(a), .0009), (.029*math.cos(a), -.004-.021*math.sin(a), .0009), .0008, "#fbc468", round_=1))
    w = turn("wedge", wedge, (.028, .0292, .029), (-28, -16, 14))
    return "Persimmon: a whole orange fruit with its calyx and a wedge", [fruit([body, w]), layer("Leaf", "leaf", cal), bark(knob)], FOOD


# ------------------------------------------------------------------ citrus
def citrus(n, r, t, skin, pith, flesh, seg, rimw):
    """Half-round slice facing +z, standing on its rind, straight edge at y = 0."""
    out = [half_disc("rind", r, r, -t/2, t/2, skin), half_disc("pith", r-rimw, r-rimw, -t/2-.0005, t/2+.0005, pith)]
    ri = r-rimw-.0028
    out.append(half_disc("flesh", ri, ri, -t/2-.001, t/2+.001, flesh, top=-.0012))
    for i in range(1, seg):
        a = math.pi+math.pi*i/seg
        out.append(rod(f"vein{i}", (0, -.0015, t/2+.0008), (ri*math.cos(a), ri*math.sin(a), t/2+.0008), .00075, pith, round_=1, mirror="z") if False else
                   rod(f"vein{i}", (0, -.0015, t/2+.0008), (ri*math.cos(a), ri*math.sin(a), t/2+.0008), .0008, pith, round_=1))
        out.append(rod(f"back{i}", (0, -.0015, -t/2-.0008), (ri*math.cos(a), ri*math.sin(a), -t/2-.0008), .0008, pith, round_=1))
    out.append(half_disc("hub", r*.13, r*.11, -t/2-.0018, t/2+.0018, "#fbf0cf"))
    out.append(bx("edge", -r+rimw, r-rimw, -.0016, .0004, -t/2-.0012, t/2+.0012, flesh))
    return grp(n, out)


@piece("tangerine")
def tangerine():
    # 7 cm tangerine, squat, and a wedge of its segments
    O = "#f27d12"
    whole = ball("body", [-.018, .0295, -.012], [.074, .061, .074], O)
    dim = [ball(f"crease{i}", P(-.018+.008*math.cos(a), .0605, -.012+.008*math.sin(a)), [.008, .004, .0028], O, mode="sub", blend=.002, rotate=[0, round(-math.degrees(a), 1), 0]) for i, a in enumerate(2*math.pi*j/6 for j in range(6))]
    w = grp("whole", [whole, *dim])
    button = [cyl("button", [-.018, .0594, -.012], .0048, .0035, "#8c9136", round=.4), cyl("pin", [-.018, .0615, -.012], .0022, .004, STEM, round=.3)]
    sl = turn("seg", [citrus("c", .030, .017, O, "#fde3b4", "#f89a2a", 7, .0022)], (.027, .0292, .030), (-30, -14, 12))
    return "Tangerine: a whole one with its stalk button and a wedge showing the segments", [fruit([w, sl]), bark(button)], FOOD


@piece("orange_slice")
def orange_slice():
    # half-round slice 8 cm wide, 1.8 cm thick, standing on its rind, leaning back a little
    s = citrus("c", .040, .018, "#f4840c", "#fbe6bc", "#f9a21c", 7, .0042)
    return "Orange slice: rind, white pith, segments round the core", [fruit([turn("slice", [s], (0, .0392, 0), (-14, 0, 0))])], FOOD


# ------------------------------------------------------------------ honeydew
@piece("honeydew")
def honeydew():
    # melon 16 cm, and a crescent slice 18 cm with the seed hollow
    SK, FL, IN = "#d6d79c", "#d3e68a", "#e9eaa0"
    whole = ball("melon", [-.035, .079, -.035], [.160, .158, .160], SK)
    stem = cyl("scar", [-.035, .1575, -.035], .006, .007, "#a89a5a", round=.3)
    a, b, d = .092, .060, .040
    hole = lambda z: S("cylinder", "cavity", [0, .010, z], [.150, .12, .062], FL, axis="z", mode="sub")
    skin = grp("skin", [quarter("q", a, b, d, SK), hole(-.02)])
    pale = grp("pale", [half_disc("p", a-.003, b-.003, -.006, .0006, IN), hole(0)])
    flesh = grp("flesh", [half_disc("f", a-.010, b-.010, -.006, .0012, FL), hole(0)])
    seeds = []
    for i in range(15):
        t = math.radians(34+i*8)
        x, y = -.075*math.cos(t), .010-.031*math.sin(t)
        seeds.append(ball(f"seed{i}", P(x, y+.0012, -.004-.004*(i % 2)), [.0105, .0055, .0055], "#efd98a", rotate=[0, 0, round(-math.degrees(math.atan2(.031*math.cos(t), .075*math.sin(t))), 1) + (i % 3-1)*14]))
    sl = turn("slice", [skin, pale, flesh, *seeds], (.028, .0592, .070), (-22, -10, 6))
    return "Honeydew melon: a whole one and a crescent slice with seeds", [fruit([whole, sl]), bark([stem])], FOOD


# ------------------------------------------------------------------ watermelon
@piece("watermelon_slice")
def watermelon_slice():
    # wedge slice 20 cm wide, 15 cm high, 3.5 cm thick, standing on its rind
    R, h, t = .150, 40, .036
    B = R/math.cos(math.radians(h))*1.12
    def cut(): return poly("sector", [(0, 0), (-B*sn(h), -B*cs(h)), (B*sn(h), -B*cs(h))], -.05, .05, "#e8404a", mode="intersect")
    def band(n, r0, r1, th, c):
        kids = [cyl("o", [0, 0, 0], r1, th, c, axis="z", round=.08)]
        if r0: kids.append(cyl("i", [0, 0, 0], r0, th+.02, c, axis="z", mode="sub"))
        return grp(n, [*kids, cut()])
    parts = [band("red", 0, R-.018, t, "#e93f48"), band("white", R-.0182, R-.0085, t+.0008, "#eef0c4"),
             band("light", R-.0087, R-.0040, t+.0016, "#8fbc45"), band("rind", R-.0042, R, t+.0024, "#35702a")]
    seeds = []
    for i, (x, y) in enumerate([(-.033, -.070), (-.018, -.092), (-.045, -.100), (.022, -.066), (.040, -.090), (.006, -.108), (-.004, -.050), (.058, -.108)]):
        for z in (t/2, -t/2):
            seeds.append(ball(f"seed{i}_{int(z>0)}", P(x, y, z), [.0064, .0105, .0035], "#2a1a16", rotate=[0, 0, round(math.degrees(math.atan2(x, -y)), 1)]))
    return "Watermelon slice: red flesh, black seeds, white and green rind", [fruit([turn("slice", parts+seeds, (0, R, 0), (0, -16, 0))])], FOOD


# ------------------------------------------------------------------ apple core
@piece("apple_core")
def apple_core():
    # 8.5 cm high: red top and bottom left on, the middle eaten to a waist, two seeds in front
    F, F2, RED = "#f3e6ae", "#e6d089", "#bd2732"
    flesh = lathe("flesh", [0, 0, 0], [[.028, .006], [.035, .015], [.029, .024], [.0235, .033], [.022, .043], [.0235, .053], [.029, .062], [.0385, .071]], F)
    topc = lathe("topskin", [0, 0, 0], [[.0385, .070], [.0420, .075], [.038, .083], [.028, .0885], [.015, .0905], [.003, .0910]], RED)
    dimple = ball("dimple", [0, .0935, 0], [.022, .014, .022], RED, mode="sub", blend=.003)
    botc = lathe("botskin", [0, 0, 0], [[.010, 0], [.022, .001], [.031, .0065], [.028, .0070]] if False else [[.010, 0], [.022, .001], [.031, .0062]], RED)
    base = lathe("botside", [0, 0, 0], [[.031, .006], [.0365, .013], [.035, .017]], RED)
    bites = []
    k = 0
    # red edges ragged: overlapping bites round the lower rim of the top and the upper rim of the foot
    for y, rr, d, h, n, off in ((.0190, .0435, .024, .014, 11, 12), (.0680, .0465, .024, .015, 11, 0)):
        for j in range(n):
            a = math.radians(off+360*j/n)
            bites.append(ball(f"bite{k}", P(rr*math.cos(a), y+.0012*(j % 2), rr*math.sin(a)), [d, h, d], F, mode="sub", blend=.0003)); k += 1
    # the eaten middle: flat hollows in front and behind, a zigzag of tooth marks down both sides
    bites += [ball("flat_front", [0, .043, .050], [.120, .062, .066], F, mode="sub", blend=.001), ball("flat_back", [0, .043, -.050], [.120, .062, .068], F2, mode="sub", blend=.001)]
    for i, (x, y, r) in enumerate([(.0300, .0290, .0085), (.0250, .0430, .0075), (.0305, .0570, .0090)]):
        for s in (-1, 1): bites.append(cyl(f"tooth{i}_{s+1}", [s*x, y+.0015*s, 0], r, .12, F2, axis="z", mode="sub", blend=.0004))
    slot = [ball("cell", [0, .043, .0175], [.018, .027, .007], "#d9bd72", mode="sub", blend=.001)]
    core = grp("core", [botc, base, flesh, topc, dimple, *bites, *slot])
    seeds = [ball("seed", [.0038, .043, .0146], [.0046, .0095, .004], "#4a2410", rotate=[0, 0, 14], mirror="x"),
             rod("rib", (0, .031, .0142), (0, .056, .0142), .001, F, round_=1)]
    stem = sm("stem", [[0, .084, 0, .0022], [.001, .095, 0, .0019], [.005, .104, 0, .0020]], "#6b4a22")
    return "Apple core: eaten to a waist, red skin at both ends, seeds and stalk", [fruit([core, *seeds]), bark([stem])], FOOD


# ------------------------------------------------------------------ banana peel
def ribbon(n, pts, c, th, lift=0, blend=.004, scale=1.0):
    """Flat strip along points (x, y, z, width)."""
    kids = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        dx, dy, dz = b[0]-a[0], b[1]-a[1], b[2]-a[2]; l = math.sqrt(dx*dx+dy*dy+dz*dz)
        yaw, pitch = math.degrees(math.atan2(-dz, dx)), math.degrees(math.atan2(dy, math.hypot(dx, dz)))
        kids.append(turn(f"g{i}", [turn("p", [ball("e", [0, lift, 0], P(l*1.75, th, (a[3]+b[3])/2*scale), c)], r=(0, 0, round(pitch, 2)))],
                         ((a[0]+b[0])/2, (a[1]+b[1])/2, (a[2]+b[2])/2), (0, round(yaw, 2), 0), blend=blend))
    return grp(n, kids)


@piece("banana_peel")
def banana_peel():
    # 22 cm across, 9 cm high: stalk standing, four strips flopped out on the table
    Y, IN = "#f3cc38", "#f7e8ac"
    paths = {
        "fl": [(-.004, .060, .006, .026), (-.012, .034, .022, .032), (-.032, .013, .040, .033), (-.060, .009, .055, .029), (-.090, .008, .062, .018)],
        "fr": [(.008, .060, .006, .024), (.014, .034, .022, .032), (.022, .013, .042, .032), (.034, .0095, .064, .030), (.047, .0095, .085, .019)],
        "l": [(-.008, .056, -.002, .022), (-.022, .030, -.004, .028), (-.046, .011, -.002, .028), (-.074, .008, .006, .024), (-.100, .008, .008, .015)],
        "r": [(.010, .058, -.006, .022), (.024, .032, -.016, .028), (.046, .010, -.022, .028), (.072, .007, -.018, .023), (.096, .012, -.030, .013)]}
    strips = []
    for n, p in paths.items():
        strips.append(ribbon(n+"_skin", p, Y, .0100, blend=.006))
        if n != "fl": strips.append(ribbon(n+"_in", p[1:], IN, .0055, lift=.0032, scale=.78))
        else: strips.append(sm(n+"_ridge", [[x, y+.0030, z, .0022] for x, y, z, w in p[1:]], "#e3b92c"))
    neck = sm("neck", [[.002, .052, .002, .0155], [.001, .068, 0, .0105], [-.002, .084, 0, .0068], [-.004, .092, 0, .0064]], Y)
    hub = ball("hub", [.001, .052, .003], [.032, .032, .028], Y, blend=.008)
    green = sm("greentop", [[-.002, .081, 0, .0074], [-.0045, .095, 0, .0068]], "#b9b332")
    ends = [ball("cap", [-.005, .097, 0], [.015, .010, .015], "#6b4a22"), ball("tip", [-.093, .008, .0625], [.014, .011, .014], "#4e3a1c")]
    return "Banana peel: stalk standing up, four limp strips, pale inside", [fruit([*strips, neck, hub, green]), bark(ends)], FOOD


# ------------------------------------------------------------------ jackfruit
@piece("jackfruit")
def jackfruit():
    # 40 cm long, 27 cm thick, rows of blunt points; a half-round slice with arils in front
    G, G2, FL = "#97a02c", "#aaae38", "#f2c52e"
    ax, ry = .185, .128
    pts = []
    for i, (p, n) in enumerate(rows(ry, ax, ry, 17, 26, .16, 2.98)):
        p, n = (p[1], p[0], p[2]), (n[1], n[0], n[2])   # long axis along x
        pts.append(box(f"s{i}", P(*(p[j]+n[j]*.004 for j in range(3))), [.019, .014, .019], G2, rotate=aim(n), cone=.75))
    body = turn("whole", [ball("core", [0, 0, 0], [2*ax, 2*ry, 2*ry], G), *pts], (-.040, .140, -.080), (0, 20, 12))
    stem = sm("stem", [[.130, .185, -.140, .017], [.165, .215, -.155, .015], [.190, .232, -.160, .016]], "#75802a")
    R, t = .130, .060
    sl = [half_disc("rind", R, R*.9, -t/2, t/2, G), half_disc("pith", R-.009, R*.9-.009, -t/2-.001, t/2+.002, "#f1e8b0"),
          half_disc("flesh", R-.022, R*.9-.022, -t/2-.002, t/2+.004, FL, top=-.002),
          half_disc("core", .036, .030, -t/2-.003, t/2+.006, "#f6e7a6"), bx("cutedge", -R+.012, R-.012, -.003, .001, -t/2+.004, t/2+.002, "#f1d560")]
    for i in range(17):
        a = math.pi+math.pi*(i+.5)/17
        for k, z in enumerate((-.017, .017)):
            sl.append(box(f"sp{i}_{k}", P((R+.004)*math.cos(a), (R*.9+.004)*math.sin(a), z), [.019, .015, .019], G2, rotate=aim((math.cos(a)/R, math.sin(a)/(R*.9), 0)), cone=.75))
    for i in range(6):
        a = math.pi+math.pi*(i+.5)/6
        p = (.070*math.cos(a), .064*math.sin(a))
        rz = round(math.degrees(a)-90, 1)
        sl.append(ball(f"aril{i}", P(p[0], p[1], t/2+.003), [.027, .056, .008], "#f8d95a", rotate=[0, 0, rz]))
        sl.append(ball(f"seed{i}", P(p[0]*1.05, p[1]*1.05, t/2+.0068), [.015, .030, .006], "#a87428", rotate=[0, 0, rz]))
        sl.append(ball(f"seedin{i}", P(p[0]*1.05, p[1]*1.05, t/2+.0092), [.010, .023, .004], "#f7edc8", rotate=[0, 0, rz]))
    slab = turn("slice", sl, (.075, .126, .120), (-20, -12, 6))
    return "Jackfruit: a whole knobbly one and a slice with yellow pods and seeds", [fruit([body, slab], rough=.6), bark([stem])], FOOD


# ------------------------------------------------------------------ durian
@piece("durian")
def durian():
    # 22 cm fruit with sharp pyramid thorns, and an opened half with four yellow pods
    G, G2, CREAM, POD = "#8d8a30", "#a39a3c", "#ece0a8", "#efcb4a"
    def thorn(n, p, nv, s=1.0):
        nv = unit(nv)
        return box(n, P(*(p[j]+nv[j]*.010*s for j in range(3))), P(.026*s, .028*s, .026*s), G2, rotate=aim(nv), cone=.95)
    r, h = .092, .108
    th = [thorn(f"t{i}", p, n) for i, (p, n) in enumerate(rows(r, h, r, 10, 18, .2, 2.75))]
    whole = turn("whole", [ball("core", [0, 0, 0], [2*r, 2*h, 2*r], G), *th], (-.075, .124, -.050), (0, 0, 10))
    stem = sm("stem", [[-.094, .222, -.050, .012], [-.090, .250, -.048, .0095], [-.076, .270, -.046, .011]], "#8a6a36")
    a, b, d = .090, .110, .062
    # half shell, opening to +z
    shl = grp("husk", [ball("o", [0, 0, 0], [2*a, 2*b, 2*d], G), bx("cut", -.2, .2, -.2, .2, -.2, 0, G, mode="intersect")])
    rim = grp("rim", [S("cylinder", "r", [0, 0, -.004], [2*a-.006, .012, 2*b-.006], CREAM, axis="z")])
    hollow = S("cylinder", "bowl", [0, 0, .004], [2*a-.040, .022, 2*b-.042], "#f6ecc0", axis="z", mode="sub", round=.2)
    cut = grp("open", [shl, rim, hollow])
    spikes = [thorn(f"h{i}", p, n, .9) for i, (p, n) in enumerate((q for q in rows(a, d, b, 9, 20, .1, 3.04))) for _ in [0] if False]
    k = 0
    for p, n in rows(a, d, b, 8, 19, .1, 1.50):
        p, n = (p[0], p[2], -p[1]), (n[0], n[2], -n[1])   # rings round the z axis, on the back half
        spikes.append(thorn(f"h{k}", p, n, .92)); k += 1
    for i in range(22):
        t = 2*math.pi*i/22
        spikes.append(thorn(f"edge{i}", (a*.985*math.cos(t), b*.985*math.sin(t), -.012), (math.cos(t)/a, math.sin(t)/b, 0), .8))
    pods = [ball(f"pod{i}", P(x, y, .001), P(w, hh, .034), POD, rotate=[0, 0, rz], blend=0) for i, (x, y, w, hh, rz) in enumerate(
        [(-.027, .034, .040, .070, -10), (.027, .030, .040, .066, 12), (-.028, -.035, .039, .066, 12), (.026, -.038, .041, .070, -8)])]
    wall = rod("septum", (0, -.092, -.002), (0, .092, -.002), .0065, CREAM, round_=1)
    half = turn("half", [cut, *spikes, *pods, wall], (.065, .117, .048), (-14, -14, -20))
    st2 = sm("stem2", [[.090, .208, .022, .0095], [.108, .236, .014, .009], [.124, .250, .008, .0105]], "#a8813e")
    return "Durian: a whole thorny one and an opened half with yellow pods", [fruit([whole, half], rough=.6), bark([stem, st2])], FOOD


# ------------------------------------------------------------------ mulberry
@piece("mulberry")
def mulberry():
    # three mulberries 3.4 cm long on a sprig with one leaf
    D1, D2, D3 = "#2c1630", "#3f1a3a", "#6a1f3c"
    def berry(n, top, bot):
        a, b = top, bot
        u = [b[j]-a[j] for j in range(3)]; L = math.sqrt(sum(q*q for q in u)); u = unit(u)
        s = unit((u[1], -u[0], 0)) if abs(u[2]) < .9 else [1, 0, 0]
        v = [u[1]*s[2]-u[2]*s[1], u[2]*s[0]-u[0]*s[2], u[0]*s[1]-u[1]*s[0]]
        out = [rod(f"core", tuple(a[j]+u[j]*.006 for j in range(3)), tuple(b[j]-u[j]*.006 for j in range(3)), .0062, D1, round_=1)]
        for i in range(7):
            f = .07+.86*i/6; rr = .0078*(1 if 0 < i < 6 else .68)
            cnt = 9 if 0 < i < 6 else 6
            for k in range(cnt):
                t = 2*math.pi*(k+.5*(i % 2))/cnt
                p = [a[j]+u[j]*L*f+(s[j]*math.cos(t)+v[j]*math.sin(t))*rr for j in range(3)]
                out.append(ball(f"d{i}_{k}", P(*p), .0064, D3 if (i*5+k*3) % 13 == 0 else (D2 if (i+k) % 3 == 0 else D1)))
        out.append(ball("end", P(*(b[j]-u[j]*.001 for j in range(3))), .0072, D1))
        return grp(n, out)
    a = berry("left", (-.006, .032, -.004), (-.036, .010, .012))
    b = berry("mid", (.004, .030, .006), (-.004, .0105, .040))
    c = berry("right", (.014, .033, -.006), (.036, .011, .010))
    sprig = [sm("main", [[.004, .034, -.004, .0019], [.009, .044, -.008, .0017], [.016, .050, -.010, .0017]], GREEN),
             sm("s1", [[-.007, .031, -.004, .0016], [.006, .040, -.007, .0016]], GREEN), sm("s2", [[.004, .030, .006, .0016], [.006, .040, -.006, .0016]], GREEN),
             sm("s3", [[.014, .033, -.006, .0016], [.008, .042, -.008, .0016]], GREEN)]
    leaf = turn("leaf", [ball("blade", [-.016, 0, 0], [.034, .0032, .024], LEAF), ball("point", [-.031, 0, 0], [.012, .0028, .008], LEAF, blend=.003),
                         rod("rib", (-.030, .0016, 0), (.002, .0012, 0), .0008, "#86ac42", round_=1)], (.004, .043, -.010), (26, -14, -8))
    return "Three mulberries of many small drupelets on a sprig with a leaf", [fruit([a, b, c], rough=.3), layer("Leaf", "leaf", [leaf, *sprig])], FOOD


# ------------------------------------------------------------------ grapes
@piece("white_grapes")
def white_grapes():
    # bunch 15 cm long lying, grapes 2.2 cm, stalk at the right back
    cols = ["#b7cc4e", "#c6d65c", "#a9c044"]
    G = []
    low = [(-.064, .012), (-.059, .033), (-.040, -.006), (-.038, .019), (-.034, .040), (-.016, -.012), (-.014, .010), (-.012, .031), (.008, -.022), (.010, .000), (.011, .021),
           (.031, -.030), (.032, -.009), (.033, .012), (.051, -.022), (.052, -.002)]
    mid = [(-.050, .020), (-.028, .006), (-.025, .028), (-.004, -.008), (-.001, .014), (.019, -.018), (.022, .004), (.042, -.022), (.043, -.002)]
    high = [(-.014, .006), (.008, -.010), (.012, .012), (.033, -.015)]
    k = 0
    for y, lst in ((.0112, low), (.0280, mid), (.0435, high)):
        for i, (x, z) in enumerate(lst):
            yaw = round(math.degrees(math.atan2(z+.012, .06-x)), 1) + (i % 3-1)*9
            G.append(ball(f"g{k}", P(x, y+(i % 3)*.0009 if y > .02 else y, z), [.0250, .0218, .0218], cols[(k*7) % 3], rotate=[0, yaw, (i % 2)*8-4] if y > .02 else [0, yaw, 0])); k += 1
    stalk = [sm("main", [[-.020, .024, .010, .0022], [.012, .034, -.004, .0026], [.040, .033, -.014, .0028], [.060, .042, -.022, .0028], [.074, .056, -.028, .0032]], "#8a8a34"),
             sm("side", [[.040, .033, -.014, .0022], [.046, .022, .002, .0018]], "#8a8a34"), sm("side2", [[.012, .034, -.004, .0022], [.012, .022, -.020, .0018]], "#8a8a34"),
             sm("fork", [[.060, .042, -.022, .0022], [.062, .056, -.010, .0020]], "#8a8a34")]
    return "Bunch of green grapes lying, with its stalk", [fruit(G, rough=.25), bark(stalk)], FOOD


# ------------------------------------------------------------------ fortune cookie
@piece("fortune_cookie")
def fortune_cookie():
    # 7 cm wide, 5 cm high: a wafer disc folded to a half-moon, bent over so its corners meet below; crease in the middle, a slip in one pocket
    C, RIM = "#eab25a", "#d8963e"
    def lobe(s):
        n = "l" if s < 0 else "r"
        pts = [[s*.0100, .0030, .008, .0024], [s*.0165, .0115, .005, .0090], [s*.0180, .0250, .001, .0135], [s*.0130, .0370, -.002, .0125], [s*.0045, .0395, -.003, .0090]]
        flat = [(s*.0110, .0028, .008), (s*.0245, .0090, .005), (s*.0300, .0250, .001), (s*.0225, .0445, -.002), (s*.0090, .0495, -.003), (s*.0010, .0455, -.003)]
        fl = []
        for i, (p, q) in enumerate(zip(flat, flat[1:])):
            dx, dy = q[0]-p[0], q[1]-p[1]
            fl.append(ball(f"f{i}", P(*((p[j]+q[j])/2 for j in range(3))), P(math.hypot(dx, dy)*1.55, .0100, .0048), RIM, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 1)], blend=.0015))
        return [sm("pocket"+n, pts, C), grp("rim"+n, fl, blend=.0055)]
    body = grp("cookie", [*lobe(-1), *lobe(1),
                          rod("crease", (0, .0390, .012), (0, .0600, .006), .0022, RIM, round_=1, mode="sub", blend=.0015),
                          rod("fold", (0, .0420, .0115), (0, .0240, .0155), .0016, RIM, round_=1, mode="sub", blend=.0012)])
    slip = turn("slip", [bx("paper", -.012, .012, -.0009, .0009, -.0050, .0050, "#fbf8ee")], (.0270, .0130, .0095), (62, -14, -28))
    return "Fortune cookie: a folded wafer with two plump pockets, a sharp crease and a paper slip", [layer("Bread", "bread", [body], rough=.6), layer("Paper", "paper", [slip])], FOOD


run(__file__)
