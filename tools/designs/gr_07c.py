"""Sheet 7 rows 6-8: glue, tape, screws and hardware, paint; and the rail tunnel redone (old one in gr_03c.py)."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_07b import flat, cylx, disc, pl
from gr_03c import crag, facets, track, arch_cut, ROCKS
OUT.clear()   # the imports registered their own pieces; only the ones below are built here

CH, ST, DK = "#c6cbd1", "#a4a9af", "#5f6368"
RED, BLUE, CREAM, YEL, WHITE, BLK = "#c4463a", "#3d62a0", "#efe3bd", "#e6bb45", "#eeeeea", "#38393c"
CARD, BRS = "#c29c6c", "#b39a66"


def ell(n, at, w, h, d, c, **k):
    """Upright cylinder of oval section: w wide, d deep."""
    return S("cylinder", n, at, [w, h, d], c, **k)


# ------------------------------------------------------------ glue
@piece("staple_gun")
def staple_gun():
    # 18 cm long, 15 cm high, chromed steel: nose block, staple rail, rear bow with the grip window, lever from the front pivot, tension knob
    body = [pl("nose", [(-.090, 0), (-.058, 0), (-.052, .100), (-.066, .108), (-.090, .100)], .034, CH, soft=.003),
            pl("rail", [(-.062, 0), (.088, 0), (.088, .018), (-.062, .022)], .032, CH, soft=.002),
            grp("shell", [pl("s", [(-.062, .012), (.090, .012), (.092, .052), (.072, .072), (-.062, .074)], .026, CH, soft=.009),
                          pl("horn", [(-.062, .060), (-.024, .068), (-.042, .098), (-.062, .098)], .026, CH, soft=.006, blend=.004),
                          grp("window", [bx("w", -.030, .068, .031, .056, -.05, .05, CH, round=.9)], mode="sub")])]
    trim = [bx("front_slot", -.0915, -.087, .006, .082, -.008, .008, DK), disc("rivet", -.050, .080, .0065, .038, DK, round=.3),
            disc("rivet2", .070, .030, .005, .035, DK, round=.3), disc("rivet3", -.072, .022, .005, .037, DK, round=.3),
            bx("seam", -.05, .086, .0095, .0125, -.0168, .0168, DK)]
    knob = [cyl("stem", [-.072, .112, 0], .0055, .016, ST), cyl("knob", [-.072, .122, 0], .013, .010, ST, round=.3)]
    lever = [fine("lever", [spl("l", [[-.050, .090, 0, .0080], [-.018, .116, 0, .0075], [.022, .134, 0, .0070], [.066, .156, 0, .0080]], CH)], 10),
             pl("root", [(-.060, .076), (-.040, .080), (-.028, .118), (-.046, .118)], .018, CH, soft=.004, blend=.004)]
    lever = [grp("flat_lever", lever)]
    return "Staple gun 18 cm: chromed nose and rail, bowed back with grip window, lever on a front pivot, tension knob", [
        layer("Steel", "steel", body + knob, rough=.3, metal=.7), layer("Steel_dark", "steel", trim), layer("Steel_lever", "steel", lever, rough=.3, metal=.7)], {
        "mount": "surface", "parts": {"lever": part(["Steel_lever"], "hinge", [-.050, .085, 0], [0, 0, 1])}}


@piece("glue_gun")
def glue_gun():
    # 19 cm long, 15 cm high: blue barrel and pistol grip, metal nozzle, trigger, wire stand, stick out of the back, stub of cord
    Y = .112
    barrel = [lathe("b", [0, Y, 0], [[.011, -.066], [.017, -.056], [.022, -.036], [.024, -.020], [.024, .040], [.022, .048]], BLUE, rotate=[0, 0, -90]),
              pl("spine", [(-.035, Y-.004), (.048, Y-.004), (.048, Y+.028), (-.012, Y+.028)], .022, BLUE, soft=.006, blend=.004),
              pl("grip", [(.006, Y-.010), (.046, Y-.006), (.078, .006), (.074, 0), (.042, 0)], .028, BLUE, soft=.008, blend=.006),
              cylx("collar", .046, .058, .026, BLUE, v=Y, round=.2),
              grp("vents", [bx("v", -.012, -.008, Y-.012, Y+.012, .019, .03, BLUE)], repeat=lin(4, 1, 1, .010, 0, 0), mirror="z", mode="sub")]
    metal = [lathe("noz", [-.066, Y, 0], [[.0045, -.022], [.009, -.012], [.010, .002]], ST, rotate=[0, 0, -90]),
             bent("stand", [(-.040, Y-.018, .013), (-.058, .004, .028), (-.058, .004, -.028), (-.040, Y-.018, -.013)], .0022, ST, f=.008),
             cylx("bar", -.046, -.034, .004, ST, v=Y-.017, t=0), bx("pivot", -.044, -.036, Y-.022, Y-.014, -.015, .015, ST)]
    trig = [fine("t", [spl("s", [[.020, .090, 0, .0062], [.006, .066, 0, .0055], [.012, .040, 0, .0055]], "#b8bcc0")], 10),
            bx("root", .010, .036, .082, .094, -.006, .006, "#b8bcc0", round=.3)]
    stick = [cylx("stick", .055, .100, .0058, "#e8e4da", v=Y, round=.15)]
    cord = [fine("c", [spl("w", [[.068, .010, 0, .006], [.090, .005, 0, .005], [.112, .005, 0, .005]], BLK)], 10)]
    return "Hot glue gun 19 cm: blue barrel and grip, nozzle, trigger, wire stand, glue stick in the back", [
        layer("Plastic", "plastic", barrel), layer("Steel", "steel", metal), layer("Plastic_trigger", "plastic", trig),
        layer("Wax_stick", "plastic", stick, rough=.6), layer("Rubber", "rubber", cord)], {
        "mount": "surface", "parts": {"trigger": part(["Plastic_trigger"], "hinge", [.022, .090, 0], [0, 0, 1])}}


@piece("glue_stick")
def glue_stick():
    # 11 cm high, 2.8 cm across: ribbed blue twist base, white tube, cap with its seam
    base = [cyl("b", [0, .011, 0], .0142, .022, BLUE, round=.12), grp("ribs", [box("r", [0, .0095, 0], [.0022, .017, .0032], BLUE)], repeat=rad(18, .0142))]
    tube = [cyl("tube", [0, .050, 0], .0132, .058, WHITE), cyl("lip", [0, .0235, 0], .0142, .003, WHITE, round=.3)]
    cap = [cyl("cap", [0, .0925, 0], .0142, .029, WHITE, round=.14)]
    return "Glue stick 11 cm: ribbed blue twist base, white tube, snap cap", [
        layer("Plastic_blue", "plastic", base), layer("Plastic", "plastic", tube), layer("Plastic_cap", "plastic", cap)], {
        "mount": "surface", "parts": {"cap": part(["Plastic_cap"], "loose"), "base": part(["Plastic_blue"], "spin", [0, .01, 0], [0, 1, 0])}}


@piece("super_glue")
def super_glue():
    # 11 cm tube lying down: round at the shoulder, pressed flat and wider at the crimp, long white nozzle cap
    Y = .012
    def body(n, c, x0, x1, g):
        return grp(n, [lathe("l", [0, Y, 0], [[.012+g, -.008], [.0128+g, .012], [.0158+g, .036], [.018+g, .052]], c, rotate=[0, 0, -90]),
                       poly("side", [(-.008, Y-.012-g), (.053, Y-.0017-g), (.053, Y+.0017+g), (-.008, Y+.012+g)], -.03, .03, c, mode="intersect", soft=.004),
                       bx("ends", x0, x1, -.02, .05, -.03, .03, c, mode="intersect")])
    white = [body("tube", WHITE, -.008, .053, 0)]; red = [body("band", RED, -.002, .028, .0006)]
    crimp = [bx("crimp", .050, .063, Y-.0017, Y+.0017, -.018, .018, WHITE),
             grp("teeth", [bx("g", .0525, .054, Y+.0009, Y+.004, -.019, .019, WHITE)], repeat=lin(3, 1, 1, .0035, 0, 0), mode="sub")]
    noz = [lathe("shoulder", [-.010, Y, 0], [[.0055, -.006], [.012, .002], [.012, .006]], WHITE, rotate=[0, 0, -90]),
           cylx("collar", -.024, -.014, .0085, WHITE, v=Y, round=.15),
           lathe("tip", [-.035, Y, 0], [[.0028, -.020], [.0062, .012]], WHITE, rotate=[0, 0, -90]),
           grp("ribs", [bx("r", -.024, -.014, .0078, .009, -.0011, .0011, WHITE)], at=[0, Y, 0], repeat=rad(12, .0004, "x"))]
    noz = noz[:3]
    return "Super glue tube 11 cm: white metal tube with red band, flat crimped end, long nozzle cap", [
        layer("Aluminium", "aluminium", white + [grp("crimp_end", crimp)], rough=.45, metal=.15, finish="painted"), layer("Aluminium_band", "aluminium", red, rough=.45, metal=.15, finish="painted"),
        layer("Plastic", "plastic", noz)], {"mount": "surface", "parts": {"cap": part(["Plastic"], "loose")}}


@piece("wood_glue")
def wood_glue():
    # 17 cm squeeze bottle of oval section 7 x 4.4 cm, rounded shoulders, neck, ribbed yellow twist cap with a pointed tip, blank label
    W, D = .068, .044
    body = [ell("body", [0, .057, 0], W, .114, D, CREAM, round=.16), ball("shoulder", [0, .108, 0], [W, .040, D], CREAM, blend=.006),
            cyl("neck", [0, .130, 0], .0135, .014, CREAM, blend=.004)]
    label = [grp("lab", [ell("o", [0, .060, 0], W+.0014, .072, D+.0014, YEL), bx("keep", -.026, .026, .02, .10, 0, .04, YEL, mode="intersect", round=.2)])]
    cap = [cyl("collar", [0, .142, 0], .0165, .013, YEL, round=.12), grp("ribs", [box("r", [0, .142, 0], [.0022, .011, .0026], YEL)], repeat=rad(20, .0166)),
           lathe("tip", [0, .148, 0], [[.011, 0], [.009, .007], [.0045, .024], [.0026, .029]], YEL)]
    return "Wood glue 18 cm: cream oval squeeze bottle, yellow label, pointed twist cap", [
        layer("Plastic", "plastic", body), layer("Paper", "paper", label), layer("Plastic_cap", "plastic", cap)], {
        "mount": "surface", "parts": {"cap": part(["Plastic_cap"], "spin", [0, .14, 0], [0, 1, 0])}}


# ------------------------------------------------------------ tape
def tape(R, r_in, w, c, material, core=CARD):
    """Roll standing on its edge (axis z), cardboard core, a loose end lying off to -x and curling up."""
    t = max(.0018, R*.03); Y = R + t*.6; tail = R*1.8
    roll = grp("roll", [cylx("x", 0, 0, 0, c)][:0] + [cyl("o", [0, Y, 0], R, w, c, axis="z", round=.04), cyl("i", [0, Y, 0], r_in+.0035, w*2, c, axis="z", mode="sub"),
                        grp("wind", [cyl("o", [0, Y, 0], R*.93, .0012, c, axis="z"), cyl("i", [0, Y, 0], R*.93-.0016, .01, c, axis="z", mode="sub")], at=[0, 0, w/2], mode="sub")])
    a = -tail*.72
    end = [bx("flat", a, .004, 0, t*1.3, -w/2, w/2, c),
           box("curl", [a-tail*.14, t*.65+tail*.14*math.tan(math.radians(14))-.0002, 0], [tail*.30, t, w], c, rotate=[0, 0, -14])]
    core_ = [grp("core", [cyl("o", [0, Y, 0], r_in+.0042, w*1.02, core, axis="z"), cyl("i", [0, Y, 0], r_in, w*2, core, axis="z", mode="sub")])]
    inner = [grp("liner", [cyl("o", [0, Y, 0], r_in+.0008, w*.9, WHITE, axis="z"), cyl("i", [0, Y, 0], r_in-.001, w*2, WHITE, axis="z", mode="sub")])]
    return [layer(material.capitalize() + "_tape", material, [roll] + end), layer("Cardboard", "cardboard", core_), layer("Paper", "paper", inner)]


@piece("duct_tape")
def duct_tape():
    # 12 cm roll, 7.6 cm core, 4.8 cm wide, silver
    ls = tape(.060, .038, .048, "#a9adb3", "plastic"); ls[0]["roughness"] = .3; ls[0]["metallic"] = .35
    return "Duct tape: fat silver roll on a cardboard core, loose end on the table", ls, {"mount": "surface"}


@piece("masking_tape")
def masking_tape():
    # 11 cm roll, 7.6 cm core, 3.6 cm wide, cream crepe paper
    return "Masking tape: cream paper roll on a cardboard core, loose end on the table", tape(.055, .037, .036, "#e6d5a4", "paper"), {"mount": "surface"}


@piece("electrical_tape")
def electrical_tape():
    # 6.8 cm roll, 3.4 cm core, 1.9 cm wide, black vinyl
    ls = tape(.034, .0165, .019, "#45474c", "plastic"); ls[0]["roughness"] = .25
    return "Electrical tape: small black vinyl roll on a cardboard core, loose end", ls, {"mount": "surface"}


# ------------------------------------------------------------ screws and hardware
def screw(n, at, yaw, pitch, c):
    """4.4 cm countersunk wood screw along x, head at -x."""
    return grp(n, [lathe("head", [-.0205, 0, 0], [[.0048, -.0018], [.0046, -.0008], [.0019, .0026]], c, rotate=[0, 0, -90]),
                   cylx("shank", -.019, .016, .0017, c), lathe("tip", [.019, 0, 0], [[.0021, -.0035], [.0004, .0035]], c, rotate=[0, 0, -90]),
                   grp("th", [cylx("r", 0, .0012, .0027, c)], at=[-.008, 0, 0], repeat=lin(6, 1, 1, .0040, 0, 0)),
                   bx("slot", -.026, -.0213, -.0007, .0007, -.0036, .0036, c, mode="sub")], at=P(*at), rotate=[0, round(yaw, 1), round(pitch, 1)])


@piece("screw_box")
def screw_box():
    # 10 x 7 x 4 cm carton of thin card, lid standing open at the back with its tuck flap, a heap of wood screws inside
    T = .0022
    box_ = [grp("tray", [bx("o", -.050, .050, 0, .038, -.035, .035, "#e9e6df"), bx("i", -.050+T, .050-T, T, .06, -.035+T, .035-T, "#e9e6df", mode="sub")])]
    liner = [bx("floor", -.0482, .0482, T-.0004, T+.0006, -.0332, .0332, CARD)]
    lid = [grp("lid", [bx("plate", -.050, .050, 0, .0025, 0, .070, "#e9e6df"),
                       bx("tuck", -.041, .041, -.016, .0012, .0675, .070, "#e9e6df"),
                       bx("ear", .0475, .050, -.016, .0012, .006, .070, "#e9e6df", mirror="x")], at=[0, .0375, -.0342], rotate=[-104, 0, 0])]
    lin_ = [grp("lidin", [bx("p", -.047, .047, -.0006, .0004, .004, .066, CARD)], at=[0, .0375, -.0342], rotate=[-104, 0, 0])]
    rnd = random.Random(5); screws = []
    for k, (n, y) in enumerate(((4, .0072), (5, .0120), (3, .0166))):
        for i in range(n):
            screws.append(screw("sc", (-.017 + .034*((i*5) % n)/(n-1) + rnd.uniform(-.004, .004), y, -.019 + .038*i/(n-1) + rnd.uniform(-.003, .003)),
                                rnd.uniform(-28, 28) + (180 if rnd.random() < .5 else 0), rnd.uniform(-5, 5), ("#a08a58", "#8d7a50", "#b29c68")[i % 3]))
    return "Box of screws 10 cm: open carton with its lid standing, a heap of brass wood screws", [
        layer("Cardboard", "cardboard", box_), layer("Cardboard_shade", "cardboard", liner + lin_), layer("Cardboard_lid", "cardboard", lid), layer("Brass", "brass", screws)], {
        "mount": "surface", "parts": {"lid": part(["Cardboard_lid"], "hinge", [0, .0375, -.0342], [1, 0, 0])}}


def hexagon(n, x, h, flats, c, **k):
    """Six-sided slab along x from x-h/2 to x+h/2, flats top and bottom, corners chamfered on both faces."""
    R = flats/math.sqrt(3); s = flats/2
    six = S("polygon", "six", [x, 0, 0], [2*R, h, 2*R], c, points=6, rotate=[0, 0, -90])
    cham = lathe("ch", [x, 0, 0], [[s*.93, -h/2], [R*1.02, -h*.18], [R*1.02, h*.18], [s*.93, h/2]], c, rotate=[0, 0, -90], mode="intersect")
    return grp(n, [six, cham], **k)


def bolt(n, at, yaw):
    """M10 hex bolt 7.2 cm: head at +x resting on a flat, threaded half to -x. Origin under the middle."""
    r, F, L_, hh = .0052, .0170, .056, .0085
    tilt = math.degrees(math.atan2(F/2-r, L_+hh/2))
    body = [cylx("shank", -L_/2, L_/2+.001, r, CH), cylx("washer", L_/2-.0012, L_/2+.0006, F/2*.92, CH), hexagon("head", L_/2+hh/2, hh, F, CH)]
    body += [grp("th", [grp("g", [cylx("o", -.0007, .0007, r+.002, CH), cylx("i", -.002, .002, r-.0011, CH, mode="sub")])], at=[-.0128, 0, 0], repeat=lin(9, 1, 1, .0029, 0, 0), mode="sub")]
    return grp(n, [grp("t", body, at=[0, (r+F/2)/2, 0], rotate=[0, 0, round(tilt, 2)])], at=P(*at), rotate=[0, yaw, 0])


def nut(n, at, yaw):
    """M10 nut lying flat: 1.7 cm across flats, 8 mm, threaded hole."""
    h = .0085
    return grp(n, [grp("up", [hexagon("hex", 0, h, .0170, CH)], at=[0, h/2, 0], rotate=[0, 0, 90]),
                   cyl("bore", [0, h/2, 0], .0048, .03, DK, mode="sub"),
                   lathe("sink", [0, h, 0], [[.0045, -.002], [.0068, .001]], DK, mode="sub")], at=P(*at), rotate=[0, yaw, 0])


@piece("nuts_and_bolts")
def nuts_and_bolts():
    # two M10 bolts 7 cm lying side by side and three nuts in front
    nx, nz = sn(38)*.0097, cs(38)*.0097
    shapes = [bolt("b1", (-nx, 0, -.010-nz), 38), bolt("b2", (nx, 0, -.010+nz), 38), nut("n1", (-.0005, 0, .0204), 38), nut("n2", (.0138, 0, .0092), 38), nut("n3", (.0275, 0, -.0016), 38)]
    return "Nuts and bolts: two hex bolts with threads and three nuts, zinc steel", [layer("Steel", "steel", shapes, rough=.35, metal=.6)], {"mount": "surface"}


@piece("washer")
def washer():
    # five flat washers 3 cm across, 2.5 mm thick: three flat, one lying on the others
    T = .0028; D = .030
    def w(n, x, z, y=T/2, rz=0, rx=0):
        return grp(n, [cyl("o", [0, 0, 0], D/2, T, CH, round=.25), cyl("i", [0, 0, 0], .0078, .02, CH, mode="sub")], at=P(x, y, z), rotate=[rx, 0, rz])
    shapes = [w("w1", -.024, .002), w("w2", .000, .0195), w("w3", .025, .002), w("w4", .000, -.0155), w("w5", .000, .003, T*1.45)]
    return "Metal washers: five flat steel rings, one lying on the others", [layer("Steel", "steel", shapes, rough=.35, metal=.6)], {"mount": "surface"}


@piece("hinge")
def hinge():
    # butt hinge 10 x 7.6 cm lying open: two leaves, five knuckles turn about on one pin, three countersunk holes a side
    T, K, L_ = .0030, .0062, .100; C = "#b7a478"
    seg = L_/5
    def leaf(s):
        x0, x1 = sorted((s*.004, s*.039))
        g = [bx("plate", x0, x1, 0, T, -L_/2, L_/2, C, round=.05)]
        for z in (-.032, 0, .032):
            x = s*(.027 if z else .017)
            g += [cyl("hole", [x, T/2, z], .0032, .02, C, mode="sub"), lathe("sink", [x, T, z], [[.0030, -.0018], [.0062, .0012]], C, mode="sub")]
        for i in range(5):
            z0 = -L_/2 + i*seg
            if (i % 2 == 0) == (s < 0):
                g += [cyl("knuckle", [0, K, z0+seg/2], K, seg-.0012, C, axis="z", round=.06), bx("web", *sorted((0, s*.0065)), 0, T, z0+.0006, z0+seg-.0006, C)]
            else:
                g.append(bx("gap", *sorted((-s*.001, s*.0072)), -.01, .03, z0, z0+seg, C, mode="sub"))
        return grp("leaf", g)
    pin = [cyl("pin", [0, K, 0], K*.55, L_+.004, DK, axis="z"), cyl("cap", [0, K, L_/2+.0028], K*.85, .004, C, axis="z", round=.4), cyl("cap2", [0, K, -L_/2-.0028], K*.85, .004, C, axis="z", round=.4)]
    return "Hinge 10 cm: two brass leaves with countersunk holes, five interlocking knuckles on a pin", [
        layer("Brass", "brass", [leaf(-1)], rough=.45), layer("Brass_leaf", "brass", [leaf(1)], rough=.45), layer("Brass_pin", "brass", pin, rough=.45)], {
        "mount": "surface", "parts": {"leaf": part(["Brass_leaf"], "hinge", [0, K, 0], [0, 0, 1])}}


@piece("hook")
def hook():
    # wall coat hook 11 cm: flat tongue plate with a round top and two screws, J arm curving out and up to a ball
    C = "#8d9095"
    plate = [pl("plate", [(-.0066, .046), (.0066, .046), (.0122, .104), (-.0122, .104)], .0055, C, t=.00275), cyl("top", [0, .102, .00275], .0125, .0055, C, axis="z"),
             fine("arm", [spl("a", [[0, .052, .004, .0068], [0, .024, .006, .0060], [0, .0065, .022, .0056], [0, .012, .043, .0052], [0, .040, .050, .0050]], C)], 10),
             ball("end", [0, .046, .0505], .017, C, blend=.002)]
    screws = [grp("screw", [cyl("h", [0, y, .0058], .0055, .0030, "#4e5054", axis="z", round=.45),
                            box("s", [0, y, .0075], [.0075, .0016, .002], "#4e5054", rotate=[0, 0, a], mode="sub")]) for y, a in ((.101, 35), (.072, -20))]
    return "Metal wall hook 11 cm: screwed tongue plate, curved arm with a ball end", [layer("Iron", "iron", plate, rough=.4, metal=.6), layer("Steel", "steel", screws)], {"mount": "wall"}


@piece("spring")
def spring():
    # compression spring 11 cm high, 5 cm across, 6 mm wire: nine turns, the end ones closed and ground flat
    R, r = .022, .0028; N = 16; pts = []; y = r*.5
    for i in range(int(7.5*N)+1):
        t = i/N; a = math.tau*t
        pts.append((R*math.cos(a), y, R*math.sin(a)))
        k = min(1, max(0, min(t, 7.5-t)-.75)*2)
        y += (.0056 + (.0165-.0056)*k)/N
    H = pts[-1][1] + r*.5
    coil = grp("coil", [rod(f"c", a, b, r, CH, round_=1) for a, b in zip(pts, pts[1:])] + [bx("ground", -.04, .04, 0, H, -.04, .04, CH, mode="intersect")])
    return "Coil spring 11 cm: one steel wire in open coils with closed, ground ends", [layer("Steel", "steel", [coil], rough=.3, metal=.75)], {"mount": "surface"}


@piece("pulley")
def pulley():
    # block pulley 15 cm: grooved sheave 7.6 cm between two strap cheeks, axle bolt, swivel eye and hook on top
    C, C2 = "#a0a3a7", "#7b7e83"; Y = .038
    sheave = grp("sheave", [lathe("w", [0, 0, 0], [[.032, -.0105], [.038, -.0085], [.038, -.0062], [.030, -.001], [.030, .001], [.038, .0062], [.038, .0085], [.032, .0105]], C),
                            grp("dish", [cyl("o", [0, 0, 0], .027, .008, C), cyl("i", [0, 0, 0], .010, .02, C, mode="sub")], at=[0, .011, 0], mirror=None, mode="sub"),
                            grp("dish2", [cyl("o", [0, 0, 0], .027, .008, C), cyl("i", [0, 0, 0], .010, .02, C, mode="sub")], at=[0, -.011, 0], mode="sub")], at=[0, Y, 0], rotate=[90, 0, 0])
    sheave["children"][1].pop("mirror")
    strap = [grp("cheek", [pl("c", [(-.012, Y-.008), (.012, Y-.008), (.015, .094), (-.015, .094)], .0045, C2, t=.0135, soft=.002),
                           disc("end", 0, Y-.004, .0125, .0045, C2, t=.0135)], mirror="z"),
             bx("bridge", -.015, .015, .084, .098, -.0158, .0158, C2, round=.2),
             disc("axle", 0, Y, .0055, .038, ST), disc("head", 0, Y, .0085, .006, ST, t=.018, round=.3), disc("nut", 0, Y, .0085, .006, ST, t=-.018, round=.3),
             disc("rivet", 0, .082, .006, .038, ST, round=.3)]
    hook_ = [cyl("neck", [0, .104, 0], .0055, .016, C2), torus("collar", [0, .100, 0], .0062, .0028, C2),
             fine("hk", [spl("h", [[0, .108, 0, .0055], [.014, .121, 0, .0058], [.015, .137, 0, .0056], [0, .148, 0, .0054], [-.016, .139, 0, .0048], [-.016, .122, 0, .0034]], C2)], 10)]
    return "Pulley 15 cm: grooved iron wheel in a strap block with an axle bolt and a hook on top", [
        layer("Iron", "iron", [sheave], rough=.45, metal=.6), layer("Iron_block", "iron", strap + hook_, rough=.45, metal=.6)], {
        "mount": "ceiling", "parts": {"wheel": part(["Iron"], "spin", [0, Y, 0], [0, 0, 1])}}


@piece("chain_link")
def chain_link():
    # five welded links of 8 mm wire, 4.4 x 2.8 cm each, hooked through each other in turn a quarter turn apart
    r, a, s, step = .0040, .0100, .0080, .0276
    pts = [(s + a*math.cos(math.radians(q)), a*math.sin(math.radians(q))) for q in range(-90, 91, 30)] + [(-s + a*math.cos(math.radians(q)), a*math.sin(math.radians(q))) for q in range(90, 271, 30)]
    pts.append(pts[0])
    Y = a*math.sin(math.pi/4) + r
    links = [grp("link", [rod("w", (p[0], 0, p[1]), (q[0], 0, q[1]), r, CH, round_=1) for p, q in zip(pts, pts[1:])], at=P((i-2)*step, Y, 0), rotate=[45 if i % 2 else -45, 0, 0]) for i in range(5)]
    return "Chain: five oval steel links passing through each other", [layer("Steel", "steel", [grp("chain", links, rotate=[0, 30, 0])], rough=.35, metal=.7)], {"mount": "surface"}


# ------------------------------------------------------------ cutters
@piece("bolt_cutter")
def bolt_cutter():
    # 46 cm lying flat: short thick jaws, two jaw bolts, red compound links, long tube handles with grips
    T = .016; H = .013
    def half(s):
        m = lambda pts: [(x, s*v) for x, v in pts]
        jaw = [pl("jaw", m([(-.215, .0006), (-.190, .0006), (-.140, .006), (-.135, .031), (-.170, .036), (-.213, .013)]), T, "#6d7076", soft=.002),
               pl("tang", m([(-.145, .006), (-.100, .010), (-.092, .026), (-.135, .027)]), T*.9, "#6d7076", soft=.003)]
        red = [pl("link", m([(-.122, .004), (-.062, .003), (-.050, .022), (-.080, .033), (-.115, .028)]), T*1.15, RED, soft=.004),
               bar("tube", (-.066, s*.018), (.185, s*.062), .016, .014, RED)]
        grip = [bar("grip", (.135, s*.0533), (.232, s*.0702), .025, .025, "#a9352c", round=.7, ext=0),
                bar("flange", (.135, s*.0533), (.141, s*.0543), .031, .027, "#a9352c", round=.3, ext=0)]
        return jaw, red, grip
    def bar(n, a, b, w, th, c, ext=None, **k):
        du, dv = b[0]-a[0], b[1]-a[1]
        return box(n, P((a[0]+b[0])/2, (a[1]+b[1])/2, 0), P(math.hypot(du, dv)+(w*.5 if ext is None else ext), w, th), c, rotate=[0, 0, round(math.degrees(math.atan2(dv, du)), 3)], **k)
    a, b = half(1), half(-1)
    bolts = [disc("pin", x, v, r, T*1.45, CH, round=.3) for x, v, r in ((-.156, .014, .0062), (-.156, -.014, .0062), (-.105, .017, .0055), (-.105, -.017, .0055), (-.068, .014, .005), (-.068, -.014, .005))]
    cheek = [pl("cheek", [(-.168, -.026), (-.142, -.026), (-.142, .026), (-.168, .026)], T*1.25, "#80848a", soft=.006)]
    return "Bolt cutter 46 cm: short steel jaws, compound joint, long red handles with grips", [
        layer("Steel", "steel", [flat("u", a[0]+a[1]+a[2], H)], finish="painted"), layer("Steel_arm", "steel", [flat("l", b[0]+b[1]+b[2], H)], finish="painted"),
        layer("Steel_pin", "steel", [flat("p", bolts+cheek, H)])], {"mount": "surface", "parts": {"arm": part(["Steel_arm"], "hinge", [-.068, H, .014], [0, 1, 0])}}


@piece("wire_cutters")
def wire_cutters():
    # 17 cm diagonal cutting pliers lying flat: oval pointed head, cutting slit, joint rivet, blue dipped handles that swell and curve
    H = .0065
    def half(s):
        m = lambda pts: [(x, s*v) for x, v in pts]
        head = [pl("jaw", m([(-.090, .0006), (-.038, .0006), (-.028, .016), (-.048, .020), (-.072, .013)]), .011, "#8e9298", soft=.003),
                pl("bevel", m([(-.084, -.001), (-.044, -.001), (-.044, .0035), (-.076, .0028)]), .02, "#8e9298", t=.0095, mode="sub", soft=.001),
                pl("neck", [(-.040, s*.002), (-.028, s*.017), (-.008, -s*.002), (-.002, -s*.016), (-.022, -s*.008)], .011 if s > 0 else .0095, "#8e9298", soft=.003),
                bent("tang", [(-.012, -s*.009, 0), (.012, -s*.017, 0), (.028, -s*.021, 0)], .0052, "#8e9298", f=.01)]
        grip = [fine("g", [spl("s", [[.018, -s*.0185, 0, .0064], [.050, -s*.028, 0, .0068], [.082, -s*.024, 0, .0064], [.108, -s*.013, 0, .0058]], BLUE)], 10),
                torus("guard", [.022, -s*.0195, 0], .0055, .0028, BLUE, axis="x")]
        return head, grip
    a, b = half(1), half(-1)
    rivet = [disc("rivet", -.026, 0, .0095, .0145, CH, round=.2), disc("dot", -.026, 0, .004, .0165, DK, round=.3)]
    return "Wire cutters 17 cm: pointed cutting jaws, riveted joint, blue dipped handles", [
        layer("Steel", "steel", [flat("u", a[0], H)]), layer("Plastic", "plastic", [flat("ug", a[1], H)]),
        layer("Steel_half", "steel", [flat("l", b[0], H)]), layer("Plastic_half", "plastic", [flat("lg", b[1], H)]), layer("Steel_rivet", "steel", [flat("r", rivet, H)])], {
        "mount": "surface", "parts": {"half": part(["Steel_half", "Plastic_half"], "hinge", [-.026, H, 0], [0, 1, 0])}}


@piece("wire_spool")
def wire_spool():
    # 8 cm spool of copper wire standing up: black flanges with a centre hole, wound copper, one loose end
    C = "#c27a48"
    spool = [grp("spool", [cyl("low", [0, .005, 0], .038, .010, BLK, round=.15), cyl("high", [0, .075, 0], .038, .010, BLK, round=.15),
                           cyl("core", [0, .04, 0], .016, .07, BLK), cyl("bore", [0, .04, 0], .0105, .2, BLK, mode="sub"),
                           grp("face", [cyl("o", [0, 0, 0], .031, .004, BLK), cyl("i", [0, 0, 0], .018, .02, BLK, mode="sub")], at=[0, .080, 0], mode="sub")])]
    wind = [grp("wind", [cyl("w", [0, .04, 0], .031, .0605, C), cyl("in", [0, .04, 0], .0155, .2, C, mode="sub"),
                         grp("g", [torus("t", [0, 0, 0], .0312, .0009, C)], at=[0, .040, 0], repeat=lin(1, 12, 1, 0, .0047, 0), mode="sub")]),
            fine("end", [spl("e", [[.030, .036, .008, .0012], [.040, .028, .017, .0012], [.040, .010, .030, .0012], [.048, .0012, .044, .0012]], C)], 12)]
    return "Wire spool 8 cm: copper winding between two black flanges, a loose end", [layer("Plastic", "plastic", spool), layer("Copper", "copper", wind, rough=.3)], {"mount": "surface"}


# ------------------------------------------------------------ paint
@piece("bucket_of_paint")
def bucket_of_paint():
    # 2.5 litre tin 17 cm across, 19 cm high: rolled rims, two ribs, ears, wire bail hanging to the front, lid pressed into the top
    R = .082
    can = [shell("can", [[R, 0], [R, .180]], .0035, "#c9cdd1", floor=.008),
           torus("foot", [0, .005, 0], R, .0042, "#b4b9be"), torus("rim", [0, .180, 0], R-.0005, .0046, "#b4b9be"),
           torus("rib", [0, .030, 0], R, .0025, "#c9cdd1"), torus("rib2", [0, .150, 0], R, .0025, "#c9cdd1"),
           grp("ear", [cylx("e", R-.002, R+.008, .012, "#b4b9be", v=.140, round=.3)], mirror="x")]
    lid = [grp("lid", [cyl("plate", [0, .178, 0], R-.003, .006, "#d5d8db", round=.2), torus("ridge", [0, .181, 0], R-.016, .0035, "#d5d8db"),
                       cyl("mid", [0, .181, 0], .046, .003, "#d5d8db", round=.2)])]
    bail = [bent("bail", [(R+.006, .140, 0), (R+.012, .118, .014), (.064, .082, .074), (.030, .064, .090), (-.030, .064, .090), (-.064, .082, .074), (-R-.012, .118, .014), (-R-.006, .140, 0)], .0024, ST, f=.03, seg=3),
            cylx("grip", -.028, .028, .0058, ST, v=.064, t=.090, round=.3)]
    return "Tin of paint 19 cm: rolled rims and ribs, pressed-in lid, wire handle", [
        layer("Steel", "steel", can, rough=.3, metal=.7, hollow=True), layer("Steel_lid", "steel", lid, rough=.3, metal=.7), layer("Steel_bail", "steel", bail)], {
        "mount": "surface", "parts": {"lid": part(["Steel_lid"], "loose"), "handle": part(["Steel_bail"], "hinge", [0, .140, 0], [1, 0, 0])}}


@piece("paint_tray")
def paint_tray():
    # 36 x 28 cm plastic roller tray, 7 cm deep: deep well at the front, ribbed ramp rising to the back, two feet under the shallow end
    C, T, W = "#b9bdc1", .0045, .140
    side = lambda n, pts, hw, c, **k: grp(n, [poly("p", pts, -hw, hw, c)], rotate=[0, -90, 0], **k)   # pts are (z, y)
    tray = [grp("tray", [side("out", [(-.180, .040), (.035, 0), (.180, 0), (.180, .066), (-.180, .066)], W, C),
                         side("in", [(-.180+T, .040+T), (.035, T), (.180-T, T), (.180-T, .09), (-.180+T, .09)], W-T, C, mode="sub")]),
            bx("lip", -W-.006, W+.006, .060, .066, -.186, .186, C, round=.2), bx("lipcut", -W+T, W-T, .04, .09, -.180+T, .180-T, C, mode="sub")]
    tray = [grp("all", tray)]
    a = math.degrees(math.atan2(.040, .215))
    ribs = [grp("ribs", [box("r", [.030, 0, 0], [.074, .0042, .0062], C, rotate=[0, 28, 0]), box("r2", [-.030, 0, 0], [.074, .0042, .0062], C, rotate=[0, -28, 0]),
                         box("r3", [.084, 0, 0], [.050, .0042, .0062], C, rotate=[0, -28, 0]), box("r4", [-.084, 0, 0], [.050, .0042, .0062], C, rotate=[0, 28, 0])],
                at=[0, .0266, -.065], rotate=[round(a, 2), 0, 0], repeat=None)]
    ribs[0].pop("repeat")
    rows = []
    for k in range(-3, 4):
        d = k*.027
        g = dict(ribs[0]); g["at"] = P(0, .0221+T*.9 - d*math.sin(math.radians(a)), -.0725+d*math.cos(math.radians(a))); rows.append(g)
    feet = [grp("foot", [pl("f", [(-.01, 0), (.01, 0), (.014, .044), (-.014, .044)], .016, C, soft=.003)], at=[.110, 0, -.162], mirror="x")]
    return "Paint tray 36 cm: deep well, ribbed ramp, rim and two feet", [layer("Plastic", "plastic", tray + rows + feet, hollow=True)], {"mount": "surface"}


@piece("spray_paint")
def spray_paint():
    # aerosol can 6.6 cm across, 23 cm high: crimped foot and shoulder rims, domed top, valve cup, red actuator
    R = .033
    can = [cyl("body", [0, .098, 0], R, .184, CH), torus("foot", [0, .006, 0], R-.001, .0032, ST), torus("seam", [0, .188, 0], R-.001, .0032, ST),
           cyl("base", [0, .006, 0], R-.003, .012, ST),
           lathe("dome", [0, .189, 0], [[R-.002, 0], [R-.006, .008], [.020, .016], [.0145, .019]], CH),
           torus("cup", [0, .208, 0], .0125, .0032, ST), cyl("boss", [0, .208, 0], .010, .006, ST)]
    noz = [cyl("stem", [0, .214, 0], .0045, .012, RED), lathe("head", [0, .217, 0], [[.0125, 0], [.0125, .004], [.0105, .020], [.009, .023]], RED),
           cylx("face", -.001, .001, .0001, RED),
           disc("jet", 0, .231, .0022, .006, "#7d2720", t=.0105)]
    noz.pop(2)
    return "Spray paint can 24 cm: bare metal can with domed top and red spray button", [
        layer("Aluminium", "aluminium", can, rough=.3, metal=.75, hollow=True), layer("Plastic", "plastic", noz)], {
        "mount": "surface", "parts": {"button": part(["Plastic"], "slide", [0, .22, 0], [0, -1, 0])}}


@piece("oil_can")
def oil_can():
    # pump oiler 19 cm: round brass tank with rolled bands, domed top, pump head, long bent spout to the left, thumb lever and loop handle to the right
    C, C2 = "#ab9461", "#8d7a50"
    tank = [lathe("tank", [0, 0, 0], [[.036, 0], [.038, .004], [.038, .066], [.034, .076], [.020, .084], [.014, .086]], C),
            torus("b1", [0, .008, 0], .038, .0028, C2), torus("b2", [0, .065, 0], .038, .0028, C2),
            cyl("neck", [0, .092, 0], .0155, .016, C2, round=.2), grp("knurl", [box("k", [0, .092, 0], [.003, .012, .003], C2)], repeat=rad(18, .0156)),
            cyl("head", [0, .108, 0], .0095, .020, C, round=.15)]
    spout = [bent("sp", [(-.004, .110, 0), (-.034, .124, 0), (-.062, .150, 0), (-.082, .166, 0), (-.115, .172, 0)], .0036, "#b89a55", f=.022),
             cylx("root", -.022, -.002, .0062, C2, v=.113), lathe("tip", [-.119, .172, 0], [[.0028, -.008], [.0048, .006]], C2, rotate=[0, 0, -90])]
    lever = [pl("lev", [(-.002, .116), (.052, .128), (.050, .136), (-.002, .125)], .014, C2, soft=.002),
             pl("thumb", [(.046, .127), (.070, .138), (.066, .146), (.044, .137)], .016, C2, soft=.003, blend=.003)]
    handle = [bent("h", [(.006, .104, 0), (.046, .106, 0), (.062, .086, 0), (.064, .040, 0), (.048, .028, 0), (.035, .040, 0)], .0042, C2, f=.018)]
    return "Oil can 19 cm: brass pump oiler with a bent spout, thumb lever and loop handle", [
        layer("Brass", "brass", tank, rough=.4, hollow=True), layer("Brass_spout", "brass", spout + handle, rough=.4), layer("Brass_lever", "brass", lever, rough=.4)], {
        "mount": "surface", "parts": {"lever": part(["Brass_lever"], "hinge", [0, .120, 0], [0, 0, 1])}}


@piece("toolbelt")
def toolbelt():
    # leather belt round a waist 38 x 28 cm, 6 cm broad, buckle plate in front, two pouches with a small pocket in front on each side; all empty
    L1, L2, L3 = "#b4743f", "#9a5f32", "#c58a54"
    A, B = .190, .140
    def oval(n, a, b, y0, y1, t, c): return grp(n, [ell("o", [0, (y0+y1)/2, 0], 2*a, y1-y0, 2*b, c, round=.02), ell("i", [0, (y0+y1)/2, 0], 2*(a-t), .3, 2*(b-t), c, mode="sub")])
    belt = [oval("belt", A, B, .150, .215, .008, L2), oval("edge", A+.0018, B+.0018, .156, .160, .006, L3), oval("edge2", A+.0018, B+.0018, .205, .209, .006, L3)]
    def pouch(n, w, h, d, y, c, wall=.0055, scoop=False):
        def sack(nm, t, top, col):   # narrower at the foot than at the mouth
            return grp(nm, [poly("p", [(-w/2*.86+t, y+t), (w/2*.86-t, y+t), (w/2-t, top), (-w/2+t, top)], -d/2+t, d/2-t, col, soft=.012)])
        hollow = sack("i", wall, y+h+.04, c); hollow["mode"] = "sub"
        g = [grp("sack", [sack("o", 0, y+h, c), hollow] + ([cyl("scoop", [0, y+h+w*.55, d/2], w*.66, d*.8, c, axis="z", mode="sub")] if scoop else []))]
        if not scoop: g += [bx("hem", -w/2*.985, w/2*.985, y+h-.010, y+h-.001, d/2-.003, d/2+.002, L3, round=.4)]
        return grp(n, g + [grp("rivet", [disc("r", w*.36, y+h*.62, .0050, .006, DK, t=d/2, round=.4)], mirror="x")])
    def on(n, deg, kids):
        a = math.radians(deg); x, z = A*math.sin(a), B*math.cos(a)
        yaw = math.degrees(math.atan2(math.sin(a)/A, math.cos(a)/B))
        return grp(n, kids, at=P(x, 0, z), rotate=[0, round(yaw, 2), 0])
    def set_(s):
        return [on("big", s*45, [grp("g", [pouch("p", .122, .150, .056, .024, L1), grp("f", [pouch("q", .100, .100, .034, .010, L3, scoop=True)], at=[0, 0, .040])], at=[0, 0, .022]),
                                 bx("strap", -.032, .032, .130, .212, -.006, .014, L2, round=.3)]),
                on("small", s*80, [grp("g", [pouch("p", .086, .120, .044, .048, L2), grp("f", [pouch("q", .070, .074, .026, .038, L1, scoop=True)], at=[0, 0, .031])], at=[0, 0, .018]),
                                   bx("strap", -.024, .024, .130, .212, -.006, .012, L1, round=.3)])]
    pouches = set_(1) + set_(-1)
    buckle = [on("front", 0, [bx("plate", -.036, .036, .160, .206, -.002, .007, BRS, round=.3), bx("slot", -.022, .022, .175, .191, .0, .02, BRS, mode="sub", round=.3),
                              bx("pin", -.026, .006, .180, .186, .004, .009, BRS, round=.4)])]
    return "Tool belt: broad leather belt with a buckle and empty pouches with small front pockets on both sides", [
        layer("Leather", "leather", belt + pouches, hollow=True), layer("Brass", "brass", buckle)], {"mount": "surface"}


# ------------------------------------------------------------ the tunnel
@piece("tunnel")
def tunnel():
    # single track rail tunnel 15 m long: hill 14 m wide, 9 m high; bore 4.6 m wide and 5.3 m high; portals at z +-6.3 with splayed wing walls
    A, SP = 2.3, 3.0
    W, V1, V2, CAP, IN = "#b3a998", "#c6bcaa", "#ab9f8c", "#cfc6b4", "#4a443e"
    GR, GR2 = "#7b8d4a", "#8b9a55"
    def notch(c):   # what is taken out of the hill in front of each portal, splayed
        return [grp(f"notch{s}", [poly("p", [(-10.5, -8.8), (10.5, -8.8), (3.25, -5.95), (-3.25, -5.95)] if s > 0 else [(-3.25, 5.95), (3.25, 5.95), (10.5, 8.8), (-10.5, 8.8)], 0, 14, c)],
                    rotate=[-90, 0, 0], mode="sub") for s in (-1, 1)]
    cut = lambda c: [arch_cut("way", A+.15, SP, -12, 12, IN, mode="sub"), *notch(c), bx("under", -14, 14, -12, 0, -14, 14, c, mode="sub")]
    green = [ball("mass", [0, -.4, 0], [14.2, 18.4, 14.6], GR), ball("endf", [0, 3.6, 3.9], [12.2, 11.0, 7.2], GR, blend=.7), ball("endb", [0, 3.6, -3.9], [12.2, 11.0, 7.2], GR, blend=.7),
             ball("knoll", [-2.6, 6.6, -1.0], [6.4, 5.0, 7.0], GR2, blend=.9), ball("knoll2", [3.2, 5.6, 1.4], [5.6, 4.6, 5.6], GR2, blend=.9)]
    hill = grp("hill", [grp("core", green[:1] + facets(41, (0, -.4, 0), (7.2, 9.4, 7.4), 34, (GR, GR2), lo=.08, depth=(.91, 1.0)), blend=.5)] + [grp(f"m{i}", [b] + facets(60+i, tuple(b["at"]), tuple(q/2 for q in b["size"]), 16, (GR, GR2), lo=-.1, depth=(.9, 1.0)), blend=b["blend"]) for i, b in enumerate(green[1:])] + cut(GR))
    rocks = [crag("top", 9, (.6, 8.0, -.8), (2.8, 2.1, 3.0), 14, depth=(.76, .90)), crag("top2", 21, (-2.2, 7.3, 2.2), (2.0, 1.6, 2.2), 11, depth=(.76, .90)), crag("top3", 23, (2.7, 6.9, -3.0), (2.0, 1.6, 2.1), 11, depth=(.76, .90))]
    k = 0
    for x in (-1, 1):
        for z in (-1, 1):
            rocks += [crag(f"a{k}", 30+k, (x*4.25, 5.2-.3*(k % 2), z*5.15), (1.35, 1.8, 1.25), 11, depth=(.76, .90)), crag(f"b{k}", 40+k, (x*5.6, 2.2, z*4.2), (1.5, 2.3, 1.7), 11, depth=(.76, .90))]; k += 1
        rocks.append(crag(f"side{x}", 50+x, (x*6.2, 1.3, x*.6), (1.6, 3.0, 2.7), 11))
    for g in rocks: g["blend"] = .1
    rocky = grp("rocks", rocks + cut(ROCKS[0]))
    stone = []
    for s in (-1, 1):
        face_ = [bx("wall", -3.35, 3.35, 0, 6.05, *sorted((s*5.7, s*6.35)), W),
                 *[bx("joint", -4, 4, y-.03, y+.03, *sorted((s*6.29, s*6.5)), W, mode="sub") for y in (.9, 1.8, 2.7, 3.6, 4.5)],
                 arch_cut("hole", A+.3, SP, -9, 9, IN, mode="sub")]
        stone.append(grp("face", face_))
        za, zb = sorted((s*6.1, s*6.55))
        for i in range(11):
            t = math.radians(-90+180*(i+.5)/11); key = i == 5
            stone.append(box("voussoir", P((A+.3)*math.sin(t), SP+(A+.3)*math.cos(t), (za+zb)/2), [.70 if key else .64, .80 if key else .64, zb-za], V1 if i % 2 else V2, rotate=[0, 0, round(-math.degrees(t), 3)], round=.05))
        for x in (-1, 1):
            stone += [bx("jamb", *sorted((x*(A-.02), x*(A+.62))), j*.75+.02, (j+1)*.75-.02, za, zb, V1 if j % 2 else V2, round=.05) for j in range(4)]
            # wing wall: from the portal corner outwards, its top falling with the hill
            dx, dz = 3.2, 1.25; L_ = math.hypot(dx, dz); yaw = math.degrees(math.atan2(-s*dz, x*dx))
            stone.append(grp("wing", [grp("w", [poly("body", [(0, 0), (L_, 0), (L_, 1.0), (0, 5.9)], -.36, .36, W)]),
                                      rod("coping", (0, 5.92, 0), (L_+.05, 1.02, 0), .34, CAP, round_=.15),
                                      bx("pier", L_-.3, L_+.35, 0, 1.35, -.45, .45, V2, round=.05)], at=P(x*3.3, 0, s*5.95), rotate=[0, round(yaw, 2), 0]))
            stone.append(bx("pilaster", *sorted((x*2.95, x*3.75)), 0, 6.85, *sorted((s*5.8, s*6.55)), V2, round=.04))
            stone.append(bx("pcap", *sorted((x*2.85, x*3.85)), 6.8, 7.1, *sorted((s*5.7, s*6.65)), CAP, round=.08))
        stone += [bx("cornice", -3.0, 3.0, 5.55, 5.8, *sorted((s*5.7, s*6.55)), CAP, round=.08), bx("parapet", -3.0, 3.0, 5.95, 6.55, *sorted((s*5.7, s*6.35)), V2, round=.05),
                  bx("coping", -3.05, 3.05, 6.5, 6.8, *sorted((s*5.65, s*6.55)), CAP, round=.08)]
    lining = [grp("lining", [arch_cut("out", A+.35, SP, -5.9, 5.9, IN, bottom=0), arch_cut("in", A, SP, -9, 9, IN, mode="sub")])]
    sl, rails = track(-7.5, 7.5, .06, 0, 1.5, ax="z", sleeper=.7)
    gravel = [bx("bed", -2.25, 2.25, 0, .1, -7.5, 7.5, "#8d877d")]
    return "Rail tunnel 15 m through a green rocky hill: stone portals with voussoir arches and sloping wing walls, lined bore, track", [
        layer("Grass", "grass", [hill]), layer("Stone", "stone", [rocky]), layer("Stone_portal", "stone", stone + lining), layer("Gravel", "gravel", gravel),
        layer("Oak_sleepers", "oak", sl), layer("Iron", "iron", rails)]


run(__file__)
