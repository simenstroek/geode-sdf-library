"""Grow sheet 14, rows 1 and 2: jewellery, watches, hair things, glasses."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


def head_(x, y, z, w): return {"fits": "head", "at": [x, y, z], "size": w}


@piece("brooch")
def brooch():
    # 6 cm filigree brooch, back flat on the wall: a diamond of four scrolled arms round a set stone
    S1, S2, G = "#b3a488", "#8a7c63", "#eef4fa"
    cy, z = .0305, .0022
    q, tip = [], []
    for k in range(4):
        a = math.radians(90*k)
        def p(r, s, rr, dz=0): return [r*math.cos(a)-s*math.sin(a), cy+r*math.sin(a)+s*math.cos(a), z+dz, rr]
        for m in (1, -1):
            q.append(spl(f"leaf{k}{m}", [p(.008, m*.002, .0011), p(.016, m*.0085, .0012), p(.0235, m*.0075, .0011), p(.027, m*.001, .001)], S1))
            q.append(spl(f"curl{k}{m}", [p(.016, m*.0085, .001), p(.0165, m*.0145, .001), p(.012, m*.0165, .0009), p(.0105, m*.0125, .0008)], S1))
            q.append(spl(f"side{k}{m}", [p(.012, m*.0158, .0009), p(.0115, m*.0115, .001), p(.0085, m*.0085, .001)], S2))
        q.append(spl(f"stem{k}", [p(.008, 0, .0015), p(.019, 0, .0011), p(.0265, 0, .0009)], S2))
        tip.append((p(.0285, 0, 0), k))
        for m in (1, -1):
            q.append(spl(f"point{k}{m}", [p(.0225, 0, .0009), p(.0255, m*.0042, .0011), p(.030, m*.0008, .0008)], S1))
            q.append(spl(f"outer{k}{m}", [p(.0215, m*.0078, .001), p(.0205, m*.0128, .001), p(.0165, m*.0155, .0009), p(.0145, m*.0122, .0007)], S1))
        def d(r, s_, rr): return [(r*.7071-s_*.7071)*cs(90*k)-(r*.7071+s_*.7071)*sn(90*k), cy+(r*.7071-s_*.7071)*sn(90*k)+(r*.7071+s_*.7071)*cs(90*k), z, rr]
        q.append(spl(f"corner{k}", [d(.009, 0, .0014), d(.016, 0, .0011), d(.0215, 0, .0012)], S2))
    body = [fine("scrolls", q, 30),
            cyl("disc", [0, cy, z], .0105, .0026, S2, axis="z", round=.3),
            torus("bezel", [0, cy, z+.0017], .0064, .0013, S1, axis="z"), torus("outer", [0, cy, z+.0005], .0102, .001, S1, axis="z")]
    body += [ball(f"bead{i}", [.0083*cs(i*30), cy+.0083*sn(i*30), z+.0014], .0017, S1) for i in range(12)]
    body += [ball(f"tipb{k}", [p[0], p[1], z], [.0042, .0042, .0032], S1) for p, k in tip]
    body += [ball(f"knot{i}", [.0135*cs(45+90*i), cy+.0135*sn(45+90*i), z], .0035, S1) for i in range(4)]
    stones = [ball("stone", [0, cy, z+.0022], [.0108, .0108, .006], G)] + [ball(f"chip{k}", [p[0], p[1], z+.0016], .0024, G) for p, k in tip]
    return "Brooch 6 cm: silver filigree diamond of four scrolled arms round a set clear stone", [layer("Silver", "silver", body, rough=.4), layer("Gemstone", "gemstone", stones)], {"mount": "wall"}


@piece("cufflinks")
def cufflinks():
    # a pair, each face 18 x 13 mm, post and toggle bar behind, standing on the lower edge
    A, B = "#eef1f4", "#b9bfc5"
    def one(n, x, z, a):
        face = grp("face", [bx("plate", -.009, .009, 0, .013, 0, .0032, B, round=.6),
                            bx("dome", -.0077, .0077, .0013, .0117, .0008, .0058, A, round=.85, blend=.0004)])
        back = [rod("post", [0, .0065, .001], [0, .0065, -.0105], .0019, B),
                ball("boss", [0, .0065, -.0002], [.007, .006, .003], B),
                rod("bar", [-.0075, .0065, -.0112], [.0075, .0065, -.0112], .0023, A, round_=1),
                torus("band", [.0043, .0065, -.0112], .0019, .0007, B, axis="x"), torus("band2", [-.0043, .0065, -.0112], .0019, .0007, B, axis="x"),
                cyl("pin", [0, .0065, -.0105], .0012, .0062, B)]
        return grp(n, [face, *back], at=[x, 0, z], rotate=[0, a, 0])
    return "Cufflinks, a pair: cushion-shaped silver faces with a domed middle, post and swivel bar", [layer("Silver", "silver", [fine("pair", [one("l", -.00948, .00201, 12), one("r", .00948, -.00201, 12)], 20)], rough=.22)], {"mount": "surface"}


@piece("tie_clip")
def tie_clip():
    # 6 cm bar, 7 mm high, sprung arm behind joined at the right end
    A, B = "#d5d8db", "#a9aeb4"
    bar = bx("bar", -.030, .0285, 0, .007, .0015, .0042, A, round=.3)
    bend = grp("bend", [bx("loop", .024, .031, 0, .007, -.0058, .0042, A, round=.6), bx("eye", .020, .0283, -.01, .02, -.0032, .0015, A, mode="sub", round=.3)])
    arm = [fine("arm", [spl("spring", [[.027, .0035, -.0045, .0011], [.010, .0035, -.0035, .001], [-.010, .0035, -.0012, .001], [-.019, .0035, .0008, .0011], [-.024, .0035, -.002, .001]], B)], 30),
           *[rod(f"tooth{i}", [-.022+i*.0024, .0035, .0016], [-.022+i*.0024, .0035, .0001], .0008, B) for i in range(4)],
           rod("pad", [-.023, .0035, .0006], [-.011, .0035, .0001], .0012, B, round_=1),
           rod("lever", [.0265, .0035, -.005], [.015, .0035, -.0085], .0011, B, round_=1)]
    line = [bx("groove", -.0268, .0245, .0032, .0038, .0039, .006, A, mode="sub")]
    top = grp("front", [bar, *line], at=[0, .0062, 0])
    hinge = grp("fold", [bx("loop", .023, .0315, .0004, .0132, -.0052, .0042, A, round=.7), bx("eye", .019, .0282, .0034, .0098, -.02, .02, A, mode="sub", round=.3)])
    low = grp("under", arm, at=[0, -.0021, .0008])
    return "Tie clip 6 cm: flat bar, folded end, sprung toothed arm under it", [layer("Silver", "silver", [grp("clip", [top, hinge, low], rotate=[0, 32, 0])], rough=.3)], {"mount": "surface"}


def band_loop(n, ry, rz, cy, w, th, c, **k):
    """Elliptical band in the y-z plane, width w along x."""
    return grp(n, [S("cylinder", "o", [0, cy, 0], [2*(ry+th/2), w, 2*(rz+th/2)], c, rotate=[0, 0, 90]),
                   S("cylinder", "i", [0, cy, 0], [2*(ry-th/2), w+.02, 2*(rz-th/2)], c, rotate=[0, 0, 90], mode="sub")], **k)


@piece("digital_watch")
def digital_watch():
    # case 38 x 40 x 11 mm on a closed strap, standing on the strap
    C, D, L_, K = "#6f7b8c", "#3b424d", "#c6d4ba", "#d0d5da"
    cy, ry, rz = .0340, .0322, .026
    def on(t, grow=0): return [(cy+(ry+grow)*math.sin(t)), (rz+grow)*math.cos(t)]   # y, z
    strap = [band_loop("strap", ry, rz, cy, .021, .0036, C)]
    for i, t in enumerate((52, 65, -52, -65, -80)):
        y, z = on(math.radians(t), .0019)
        strap.append(bx(f"rib{i}", -.012, .012, y-.0008, y+.0008, z-.0008, z+.0008, C, mode="sub"))
    for i, t in enumerate((-20, -5, 10, 25)):
        y, z = on(math.radians(180-t))
        strap.append(rod(f"hole{i}", [0, y, z-.008], [0, y, z+.008], .0014, C, mode="sub"))
    keeper = [band_loop("keeper", ry, rz, cy, .0235, .0056, D), bx("cut", -.02, .02, 0, .08, -.018, .05, D, mode="sub")]
    keeper = grp("keep", [*keeper, bx("low", -.02, .02, 0, .037, -.05, 0, D, mode="sub"), bx("high", -.02, .02, .044, .09, -.05, 0, D, mode="sub")])
    z0 = rz-.001
    octa = [(-.012, -.020), (.012, -.020), (.019, -.012), (.019, .012), (.012, .020), (-.012, .020), (-.019, .012), (-.019, -.012)]
    case = grp("case", [poly("body", [(x, y+cy) for x, y in octa], z0, z0+.0095, C, soft=.0015),
                        poly("step", [(x*.86, y*.86+cy) for x, y in octa], z0+.0085, z0+.0115, C, soft=.001),
                        bx("window", -.0135, .0135, cy-.0115, cy+.0125, z0+.0098, z0+.02, D, mode="sub", round=.15)])
    lugs = [bx("lug", -.012, .012, cy+s*.018-.004, cy+s*.018+.004, z0-.001, z0+.006, C, round=.3) for s in (1, -1)]
    face = [bx("mask", -.0137, .0137, cy-.0117, cy+.0127, z0+.0085, z0+.0103, D), bx("lcd", -.0105, .0105, cy-.008, cy+.0065, z0+.0098, z0+.0108, L_, round=.1),
            bx("strip", -.009, .009, cy+.0085, cy+.0104, z0+.01, z0+.0107, K)]
    buttons = [rod("button", [.0175, cy+s*.008, z0+.0048], [.0212, cy+s*.008, z0+.0048], .0022, K, round_=.6, mirror="x") for s in (1, -1)]
    y, z = on(math.radians(183))
    buckle = [grp("buckle", [bx("o", -.0135, .0135, y-.007, y+.007, z-.0036, z+.001, K, round=.4), bx("i", -.0085, .0085, y-.0045, y+.0045, z-.02, z+.02, K, mode="sub")]),
              rod("tongue", [0, y-.006, z-.0026], [0, y+.006, z-.0026], .001, K)]
    return "Digital watch: angular grey case with a pale LCD window and four side buttons on a ribbed, holed strap with buckle", [
        layer("Plastic", "plastic", [*strap, case, *lugs, keeper], rough=.5), layer("Plastic_face", "plastic", face, rough=.2), layer("Steel", "steel", buttons+buckle)], {"mount": "surface"}


@piece("gold_watch")
def gold_watch():
    # case 40 mm, link bracelet closed in a loop, standing on it
    G, G2, DL, INK = "#e3b64e", "#c99a35", "#f1dc9c", "#6b4d14"
    cy, ry, rz = .0340, .0322, .026
    links = []
    n = 34
    for i in range(n):
        t = 2*math.pi*(i+.5)/n
        y, z = cy+ry*math.sin(t), rz*math.cos(t)
        if z > .020 and abs(y-cy) < .019: continue
        ty, tz = ry*math.cos(t), -rz*math.sin(t); l = math.hypot(ty, tz); step = l*2*math.pi/n
        a = -math.degrees(math.atan2(ty, tz))
        links.append(box(f"mid{i}", [0, y, z], [.0082, .0042, step*.96], G, rotate=[a, 0, 0], round=.35))
        off = math.pi/n
        t2 = t+off
        y2, z2 = cy+ry*math.sin(t2), rz*math.cos(t2)
        a2 = -math.degrees(math.atan2(ry*math.cos(t2), -rz*math.sin(t2)))
        links.append(box(f"side{i}", [.0076, y2, z2], [.0068, .0034, step*.93], G2, rotate=[a2, 0, 0], round=.35, mirror="x"))
    core = band_loop("core", ry, rz, cy, .019, .0018, G2)
    z0 = rz-.002
    case = grp("case", [cyl("body", [0, cy, z0+.005], .020, .010, G, axis="z", round=.35),
                        cyl("well", [0, cy, z0+.014], .0163, .009, G, axis="z", mode="sub")])
    bezel = torus("bezel", [0, cy, z0+.0098], .0181, .0019, G, axis="z")
    lugs = [bx("lug", .0065, .0125, cy+s*.0185-.0045, cy+s*.0185+.0045, z0-.001, z0+.0065, G, round=.45, mirror="x") for s in (1, -1)]
    crown = [cyl("crown", [.0212, cy, z0+.005], .0033, .0042, G2, axis="x", round=.3)]
    zf = z0+.0095
    dial = [cyl("dial", [0, cy, z0+.008], .0166, .003, DL, axis="z")]
    marks = [rod(f"mark{i}", [.0118*sn(i*30), cy+.0118*cs(i*30), zf], [.0148*sn(i*30), cy+.0148*cs(i*30), zf], .0007, INK) for i in range(12)]
    hands = [rod("hour", [0, cy, zf+.0004], [-.0068, cy+.0052, zf+.0004], .0008, INK, round_=1), rod("minute", [0, cy, zf+.0008], [.0092, cy+.0072, zf+.0008], .0006, INK, round_=1),
             ball("pin", [0, cy, zf+.0008], .0025, INK)]
    return "Gold watch: round case with bezel and crown, pale dial with bar marks and hands, three-row link bracelet", [
        layer("Gold", "gold", [core, *links, case, bezel, *lugs, *crown], rough=.3), layer("Gold_dial", "gold", dial, rough=.55), layer("Steel", "steel", marks+hands, finish="painted")], {"mount": "surface"}


@piece("nose_ring")
def nose_ring():
    # horseshoe ring 10 mm across, 1.1 mm wire, a ball on one end; open at the bottom
    G = "#e0b65a"
    R, t = .0047, .00058
    cy = R*cs(32)+.00105
    ringg = grp("hoop", [torus("t", [0, cy, 0], R, t, G, axis="z"),
                         poly("gap", [(0, cy), (-R*2*sn(30), cy-R*2*cs(30)), (R*2*sn(30), cy-R*2*cs(30))], -.002, .002, G, mode="sub")])
    ends = [ball("tip", [-R*sn(30), cy-R*cs(30), 0], 2*t, G), ball("bead", [R*sn(32), cy-R*cs(32), 0], .0021, G)]
    return "Nose ring 10 mm: gold horseshoe wire with a ball on one end", [layer("Gold", "gold", [fine("ring", [ringg, *ends], 100)])], {"mount": "held"}


@piece("hair_tie")
def hair_tie():
    # scrunchie 10 cm across, lying flat: gathered satin round an elastic
    C, C2 = "#a98bd2", "#9b7cc6"
    R = .035
    q = [torus("core", [0, .0145, 0], R, .0085, C2)]
    u = random.Random(4)
    n = 19
    for i in range(n):
        a = i*360/n+u.uniform(-4, 4); r = R+u.uniform(-.003, .0045)
        q.append(ball(f"puff{i}", [r*cs(a), .0145+u.uniform(-.0012, .0012), r*sn(a)], [u.uniform(.025, .034), u.uniform(.019, .029), u.uniform(.010, .0135)], C if i % 2 else C2,
                      rotate=[u.uniform(-18, 18), -a+u.uniform(-22, 22), u.uniform(-14, 14)], blend=.0022))
    q.append(cyl("hole", [0, .0145, 0], .0225, .06, C2, mode="sub", round=0, blend=.004))
    return "Scrunchie 10 cm: soft gathered satin ring in lilac", [layer("Silk", "silk", q, rough=.55)], {"mount": "surface"}


@piece("hairnet")
def hairnet():
    # 19 x 21 cm cap of nylon net, elastic rim, front lifted as if on a head
    C, B = "#b89e88", "#5e4a3a"
    rx, rz, h, th = .095, .105, .115, .0024
    def slats(n, axis, count, step):
        out = []
        for i in range(count):
            v = (i-(count-1)/2)*step
            if axis == "x": out.append(bx(f"{n}{i}", v-.0012, v+.0012, -.02, .2, -.2, .2, C))
            elif axis == "z": out.append(bx(f"{n}{i}", -.2, .2, -.02, .2, v-.0012, v+.0012, C))
        return out
    net = grp("net", [ball("o", [0, 0, 0], [2*rx, 2*h, 2*rz], C), ball("i", [0, 0, 0], [2*(rx-th), 2*(h-th), 2*(rz-th)], C, mode="sub"),
                      bx("under", -.2, .2, -.3, 0, -.2, .2, C, mode="sub"),
                      grp("mesh", slats("sx", "x", 11, .0152)+slats("sz", "z", 13, .0145)+[bx(f"sy{i}", -.2, .2, y-.0012, y+.0012, -.2, .2, C) for i, y in enumerate((.018, .035, .052, .068, .083, .096, .106))], mode="intersect")])
    rim = grp("elastic", [S("cylinder", "o", [0, .003, 0], [2*rx+.002, .008, 2*rz+.002], B), S("cylinder", "i", [0, .003, 0], [2*rx-.009, .05, 2*rz-.009], B, mode="sub")])
    lift = rz*sn(14)+.0012
    return "Hairnet: dome of open nylon net gathered on an elastic rim", [
        layer("Plastic", "plastic", [grp("cap", [net], at=[0, lift, 0], rotate=[-14, 0, 0])], rough=.6, hollow=True), layer("Rubber", "rubber", [grp("band", [rim], at=[0, lift, 0], rotate=[-14, 0, 0])])], {"mount": "surface", "sockets": {"worn": head_(0, .025, 0, .18)}}


@piece("hair_bow")
def hair_bow():
    # satin bow 13 cm wide, 10 cm high, standing on its two tails
    C, D = "#d9607a", "#c44f69"
    cy = .064
    def loop(n, s):
        pts = [(.004, cy-.008), (.058, cy-.025), (.064, cy-.018), (.054, cy+.030), (.046, cy+.035), (.004, cy+.010)]
        pts = [(s*x, y) for x, y in pts]
        if s < 0: pts = pts[::-1]
        g = [poly("body", pts, -.009, .009, C, soft=.006),
             ball("dent", [s*.037, cy+.004, .019], [.046, .030, .022], C, rotate=[0, 0, s*18], mode="sub", blend=.006),
             fine("folds", [spl("up", [[s*.006, cy+.004, .0105, .001], [s*.026, cy+.014, .0095, .0022], [s*.046, cy+.022, .009, .0006]], C, mode="sub", blend=.004),
                            spl("dn", [[s*.006, cy-.003, .0105, .001], [s*.027, cy-.009, .0095, .0022], [s*.048, cy-.016, .009, .0006]], C, mode="sub", blend=.004)], 20)]
        return grp(n, g)
    def tail(n, s):
        pts = [(.000, cy+.002), (.010, cy+.006), (.052, .010), (.022, .000), (.002, cy-.012)]
        pts = [(.000, cy-.006), (.026, .000), (.052, .014), (.014, cy+.006), (.000, cy+.004)]
        pts = [(s*x, y) for x, y in pts]
        if s < 0: pts = pts[::-1]
        notch = [(s*.0215, -.004), (s*.043, .0035), (s*.034, .024)]
        a, b, c = notch
        if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) < 0: notch = notch[::-1]
        return grp(n, [poly("cloth", pts, -.0065, -.001, D if s < 0 else C, soft=.0015), poly("v", notch, -.03, .03, D, mode="sub")])
    knot = grp("knot", [bx("wrap", -.0095, .0095, cy-.015, cy+.015, -.012, .014, C, round=.7),
                        rod("crease", [.0035, cy-.02, .0145], [.0028, cy+.02, .0145], .0018, C, mode="sub", blend=.002, mirror="x")])
    return "Hair bow 13 cm: two satin loops, a wrapped knot and two forked tails", [layer("Silk", "silk", [tail("tr", 1), tail("tl", -1), loop("lr", 1), loop("ll", -1), knot], rough=.45)], {"mount": "surface"}


@piece("hair_extensions")
def hair_extensions():
    # three clip-in wefts of wavy hair, 50 cm long, hanging flat on the wall
    C = ["#946544", "#ad7c52", "#835638"]
    q = []
    u = random.Random(11)
    for i in range(9):
        x = -.048+i*.012
        ph = u.uniform(-.22, .22); front = i % 2
        pts = []
        for k, (y, w, r) in enumerate(((.495, 0, .010), (.43, .002, .0145), (.35, .014, .018), (.27, -.012, .020), (.19, .016, .0205), (.11, -.016, .018), (.055, -.004, .012), (.014, -.040, .0035))):
            spread = .95+.42*(1-y/.5)
            pts.append([x*spread+w*math.cos(ph), y+(u.uniform(-.006, .045) if k >= 6 else 0), .020+front*.012+.009*math.sin(y*40+ph+i*.3)*(1 if k else 0), r])
        q.append(spl(f"lock{i}", pts, C[i % 3], blend=.004))
    weft = [bx(f"weft{i}", x-.019, x+.019, .484, .508, .004, .028, "#5a3823", round=.4) for i, x in enumerate((-.042, 0, .042))]
    clips = [grp(f"clip{i}", [bx("bar", x-.0145, x+.0145, .489, .500, .0265, .032, "#cfd3d8", round=.5), bx("slot", x-.01, x+.01, .4928, .4962, .03, .04, "#cfd3d8", mode="sub")]) for i, x in enumerate((-.042, 0, .042))]
    return "Hair extensions 50 cm: three wefts of wavy brown locks with silver clips", [layer("Hair", "hair", q+weft, rough=.55), layer("Steel", "steel", clips)], {"mount": "wall"}


@piece("fake_beard")
def fake_beard():
    # strap-on beard 19 cm wide, 21 cm high, curved round the face, elastic round the back of the head
    C, D, L_ = "#96633c", "#855431", "#a87448"
    q = []
    for m in (1, -1):
        def P_(x, y, z, r): return [m*x, y, z, r]
        q += [spl(f"side{m}", [P_(.086, .200, -.022, .004), P_(.084, .160, -.008, .011), P_(.074, .118, .012, .019), P_(.048, .088, .034, .026), P_(.012, .076, .043, .029)], C, blend=.012),
              spl(f"lock1{m}", [P_(.077, .130, .002, .012), P_(.074, .090, .016, .018), P_(.055, .055, .030, .010), P_(.047, .036, .030, .004)], D, blend=.008),
              spl(f"lock2{m}", [P_(.052, .105, .024, .016), P_(.043, .070, .040, .020), P_(.027, .037, .040, .012), P_(.026, .015, .034, .004)], L_, blend=.008),
              spl(f"lock3{m}", [P_(.020, .095, .036, .018), P_(.018, .060, .048, .022), P_(.007, .030, .043, .013), P_(.003, .005, .038, .004)], C if m > 0 else D, blend=.008),
              spl(f"tache{m}", [P_(.002, .128, .056, .012), P_(.022, .128, .056, .012), P_(.044, .116, .048, .0085), P_(.060, .113, .037, .005), P_(.069, .123, .027, .0025)], L_, blend=.003)]
    q.append(ball("chin", [0, .075, .030], [.085, .056, .050], C, blend=.014))
    q.append(ball("lips", [0, .110, .056], [.040, .019, .030], D, mode="sub", blend=.004))
    part_ = []
    for m in (1, -1):
        part_ += [spl(f"parting{m}{i}", [[m*a, b_, c_, r] for a, b_, c_, r in pts], D, mode="sub", blend=.004) for i, pts in enumerate((
            ((.066, .112, .038, .001), (.047, .078, .067, .0022), (.037, .048, .056, .001)), ((.030, .093, .064, .001), (.020, .066, .0745, .0022), (.012, .036, .06, .001))))]
    q += part_
    band = [fine("band", [spl("elastic", [[x, y, z, .0024] for x, y, z in ((.085, .197, -.022), (.083, .215, -.060), (.058, .228, -.108), (0, .234, -.128), (-.058, .228, -.108), (-.083, .215, -.060), (-.085, .197, -.022))], "#8d8880")], 10)]
    return "Fake beard: bushy brown locks with a curled moustache, sideburns and an elastic band", [layer("Hair", "hair", q, rough=.75), layer("Rubber", "rubber", band)], {"mount": "surface", "sockets": {"worn": head_(0, .16, -.05, .17)}}


def lens_plate(n, pts, cx, cy, z0, z1, c, soft=.003):
    return poly(n, [(x+cx, y+cy) for x, y in pts], z0, z1, c, soft=soft)


def temples(X, y, z, c, r=.0026, drop=.022, length=.135):
    pts = [(X-.004, y, z, r*1.3), (X+.002, y, z-.020, r), (X+.001, y-.001, z-.065, r), (X-.002, y-.002, z-length*.72, r*1.15), (X-.005, y-drop*.55, z-length*.90, r*1.25), (X-.008, y-drop, z-length, r*1.1)]
    out = []
    for m in (1, -1): out.append(spl(f"temple{m}", [[m*a, b, c_, d] for a, b, c_, d in pts], c))
    return fine("temples", out, 10)


@piece("reading_glasses")
def reading_glasses():
    # 14 cm wide, lenses 52 x 40 mm, temples 14 cm; tortoiseshell
    TO, AM = "#6e3716", "#b9752b"
    cx, cy, z = .035, .0235, .066
    o = [(-.024, .006), (-.020, .017), (-.006, .020), (.012, .0205), (.025, .016), (.0265, .003), (.019, -.014), (.005, -.020), (-.011, -.018), (-.021, -.008)]
    rims, lens, spots = [], [], []
    for m in (1, -1):
        loop = [[m*(cx+x), cy+y, z, .0031 if y > 0 else .0026] for x, y in o+o[:2]]
        rims.append(fine(f"rim{m}", [spl("loop", loop, TO)], 10))
        p = [(m*x, y) for x, y in o]
        if m < 0: p = p[::-1]
        lens.append(lens_plate(f"lens{m}", p, m*cx, cy, z-.0012, z+.0006, "#dcecf2", soft=.002))
        for i, (x, y) in enumerate(((-.014, .0188), (.022, .0185), (.022, -.009), (-.016, -.013))):
            spots.append(ball(f"spot{m}{i}", [m*(cx+x), cy+y, z+.0017], [.009, .0042, .003], AM, rotate=[0, 0, m*(20, -30, 55, -40)[i]]))
    bridge = fine("bridge", [spl("arch", [[-.012, cy+.010, z, .0026], [0, cy+.015, z+.001, .0025], [.012, cy+.010, z, .0026]], TO)], 10)
    ends = [bx("end", cx+.022, cx+.034, cy+.007, cy+.017, z-.0045, z+.003, TO, round=.5, mirror="x")]
    rivet = [rod("rivet", [cx+.028, cy+.012, z+.001], [cx+.031, cy+.012, z+.004], .0013, "#d9bd72", round_=1, mirror="x")]
    return "Reading glasses: tortoiseshell rims with clear lenses, arched bridge, temples unfolded", [
        layer("Plastic", "plastic", rims+[bridge]+ends+spots, rough=.2), layer("Plastic_temples", "plastic", [temples(cx+.033, cy+.012, z-.002, TO)], rough=.2),
        layer("Clear_glass", "clear_glass", lens), layer("Brass", "brass", rivet)], {"mount": "surface", "parts": {"temples": part(["Plastic_temples"], "hinge", [cx+.03, cy+.012, z-.004], [0, 1, 0])}}


@piece("monocle")
def monocle():
    # gold rim 45 mm standing on edge, lug with an eye, a cord looped on the table
    G, CD = "#cfa648", "#7a5030"
    R, cy = .0215, .0238
    rim = [torus("rim", [0, cy, 0], R, .0022, G, axis="z"), torus("bezel", [0, cy, .0012], R-.0017, .001, G, axis="z"),
           cyl("lug", [R+.0034, cy, 0], .0024, .004, G, axis="x", round=.3), ball("knob", [R+.0064, cy, 0], .0046, G),
           torus("eye", [R+.0096, cy, 0], .0024, .0008, G, axis="z")]
    glass = [ball("lens", [0, cy, 0], [2*R-.002, 2*R-.002, .0044], "#e3eef2")]
    pts = [(.0318, cy-.001, 0), (.0345, .015, 0), (.033, .004, .002), (.030, .0009, .009), (.012, .0009, .018), (-.012, .0009, .019), (-.024, .0009, .012), (-.015, .0009, .006), (.008, .0009, .0095), (.030, .0009, .017), (.041, .0009, .009), (.038, .0009, .0005)]
    cord = [fine("cord", [spl("c", [[x, y, z, .0009] for x, y, z in pts], CD)], 30)]
    return "Monocle: gold rim with a clear lens, a knob and eye, its silk cord looped on the table", [layer("Gold", "gold", [fine("rim_", rim, 20)]), layer("Clear_glass", "clear_glass", glass), layer("Silk", "silk", cord)], {"mount": "surface"}


@piece("glasses_3d")
def glasses_3d():
    # cardboard 3d glasses 15 cm wide, 4.4 cm high, temples 13 cm
    W, CY, RD = "#eeece6", "#1f9fc0", "#d23a3a"
    y0, y1, z, t = .0, .044, .065, .0024
    plate = [bx("plate", -.074, .074, .002, y1, z-t, z, W, round=.0),
             poly("nose", [(-.017, -.004), (.017, -.004), (.008, .018), (-.008, .018)], z-.02, z+.02, W, mode="sub"),
             poly("cheek", [(.052, -.004), (.08, -.004), (.08, .010)], z-.02, z+.02, W, mode="sub"),
             poly("cheek2", [(-.08, -.004), (-.052, -.004), (-.08, .010)], z-.02, z+.02, W, mode="sub"),
             bx("win", .014, .058, .012, .035, z-.02, z+.02, W, mode="sub", round=.25, mirror="x")]
    film = [bx("cyan", -.060, -.012, .010, .037, z-t-.0008, z-t+.0008, CY)]
    film2 = [bx("red", .012, .060, .010, .037, z-t-.0008, z-t+.0008, RD)]
    side = [(0, .024), (.108, .027), (.128, .030), (.128, .042), (.108, .044), (0, .044)]
    hook = [(.110, .028), (.123, .006), (.135, .004), (.138, .012), (.130, .042), (.118, .043)]
    arms = []
    for m in (1, -1):
        g = grp(f"arm{m}", [poly("a", side, -t/2, t/2, W, rotate=[0, 90, 0]), poly("h", hook, -t/2, t/2, W, soft=.003, rotate=[0, 90, 0])], at=[m*(.074-t/2), 0, z-t/2])
        arms.append(g)
    return "3D glasses: white card front with a blue and a red window, folded-back ear pieces", [
        layer("Cardboard", "cardboard", [grp("front", plate), *arms]), layer("Plastic_cyan", "plastic", film, rough=.15), layer("Plastic_red", "plastic", film2, rough=.15)], {"mount": "surface"}


def heart(n, cx, cy, z0, z1, grow, c, **k):
    """Heart plate: two round lobes and a point; grow moves the outline out (or in when negative)."""
    d, R, tip = .0145, .0185, -.0245
    R2 = R+grow
    # tangent from the point to a lobe
    vx, vy = d, .007-tip; L2 = math.hypot(vx, vy); a = math.atan2(vy, vx)-math.asin(R/L2)
    tx, ty = math.cos(a), math.sin(a)
    px = d+R*ty; py = .007-R*tx
    ox, oy = d+R2*ty, .007-R2*tx
    low = tip-grow*1.45
    q = [cyl("lobeR", [cx+d, cy+.007, (z0+z1)/2], R2, z1-z0, c, axis="z"), cyl("lobeL", [cx-d, cy+.007, (z0+z1)/2], R2, z1-z0, c, axis="z"),
         poly("point", [(cx, cy+low), (cx+ox, cy+oy), (cx+d, cy+.007), (cx, cy+.009), (cx-d, cy+.007), (cx-ox, cy+oy)][:], z0, z1, c)]
    q[2] = grp("point", [poly("r", [(cx-.0006, cy+low+.0006), (cx, cy+low), (cx+ox, cy+oy), (cx+d, cy+.007), (cx-.0006, cy+.007)], z0, z1, c),
                         poly("l", [(cx, cy+low), (cx+.0006, cy+low+.0006), (cx+.0006, cy+.007), (cx-d, cy+.007), (cx-ox, cy+oy)], z0, z1, c)])
    return grp(n, q, **k)


@piece("heart_sunglasses")
def heart_sunglasses():
    # 15 cm wide red plastic frames, heart lenses
    C, GL = "#e0313a", "#5a2a48"
    cx, cy, z = .037, .030, .066
    frames = [grp(f"frame{m}", [heart("o", m*cx, cy, z-.0032, z+.0032, .0028, C), heart("i", m*cx, cy, z-.02, z+.02, -.0034, C, mode="sub")]) for m in (1, -1)]
    lenses = [heart(f"lens{m}", m*cx, cy, z-.0012, z+.0004, -.0026, GL) for m in (1, -1)]
    bridge = fine("bridge", [spl("arch", [[-.009, cy+.012, z, .0033], [0, cy+.016, z, .0032], [.009, cy+.012, z, .0033]], C)], 10)
    ends = [bx("end", cx+.028, cx+.041, cy+.008, cy+.019, z-.006, z+.0032, C, round=.45, mirror="x")]
    return "Heart sunglasses: red heart-shaped frames with dark plum lenses, temples unfolded", [
        layer("Plastic", "plastic", frames+[bridge]+ends, rough=.2), layer("Plastic_temples", "plastic", [temples(cx+.04, cy+.013, z-.003, C, r=.003, drop=.024)], rough=.2),
        layer("Plastic_lens", "plastic", lenses, rough=.08)], {"mount": "surface", "parts": {"temples": part(["Plastic_temples"], "hinge", [cx+.037, cy+.013, z-.005], [0, 1, 0])}}


@piece("fake_mustache_glasses")
def fake_mustache_glasses():
    # disguise 15 cm wide: thick black frames, bushy brows, big nose, moustache
    K, B, SK, GL = "#46464f", "#3b3436", "#e2a189", "#dcecf2"
    cx, cy, z = .037, .070, .064
    frames, lens, hair = [], [], []
    for m in (1, -1):
        frames.append(grp(f"rim{m}", [bx("o", m*cx-.0305, m*cx+.0305, cy-.024, cy+.022, z-.004, z+.004, K, round=.45),
                                      bx("i", m*cx-.0235, m*cx+.0235, cy-.018, cy+.015, z-.02, z+.02, K, mode="sub", round=.5)]))
        lens.append(bx(f"lens{m}", m*cx-.0245, m*cx+.0245, cy-.019, cy+.016, z-.0012, z+.0006, GL, round=.45))
        hair += [spl(f"brow{m}", [[m*.008, cy+.025, z+.003, .0045], [m*.028, cy+.033, z+.004, .0095], [m*.050, cy+.032, z+.003, .0085], [m*.066, cy+.024, z, .0035]], B, blend=.003)]
        hair += [spl(f"tuft{m}{i}", [[m*x, cy+.028, z+.004, .0055], [m*(x+.006), cy+.040+d, z+.004, .0042], [m*(x+.012), cy+.043+d, z+.003, .0014]], B, blend=.003) for i, (x, d) in enumerate(((.016, 0), (.030, .003), (.043, -.001)))]
        hair += [spl(f"tache{m}", [[m*.002, .019, z+.014, .0095], [m*.018, .017, z+.015, .0125], [m*.038, .008, z+.009, .0085], [m*.054, .009, z+.003, .005], [m*.060, .021, z, .0022]], B, blend=.003),
                 spl(f"wisp{m}", [[m*.012, .016, z+.014, .008], [m*.026, .006, z+.013, .006], [m*.040, .0035, z+.008, .0025]], B, blend=.004)]
    bridge = bx("bridge", -.012, .012, cy+.006, cy+.015, z-.003, z+.003, K, round=.5)
    nose = grp("nose", [spl("ridge", [[0, cy+.008, z+.004, .0055], [0, cy-.012, z+.014, .0085], [0, cy-.031, z+.025, .0125]], SK),
                        ball("tip", [0, cy-.032, z+.025], [.029, .027, .028], SK, blend=.007),
                        ball("wing", [.012, cy-.038, z+.018], [.018, .017, .018], SK, blend=.005, mirror="x"),
                        ball("nostril", [.0075, cy-.047, z+.022], [.009, .007, .010], SK, mode="sub", blend=.002, mirror="x")])
    stub = rod("stub", [0, .024, z+.015], [0, cy-.038, z+.019], .007, SK, round_=1)
    return "Disguise glasses: thick black frames with bushy eyebrows, a big nose and a black moustache", [
        layer("Plastic", "plastic", frames+[bridge], rough=.25), layer("Plastic_temples", "plastic", [temples(cx+.031, cy+.010, z-.002, K, r=.0033, drop=.03)], rough=.25),
        layer("Plastic_nose", "plastic", [nose, stub], rough=.55), layer("Hair", "hair", [fine("hairs", hair, 10)], rough=.85), layer("Clear_glass", "clear_glass", lens)], {"mount": "surface", "parts": {"temples": part(["Plastic_temples"], "hinge", [cx+.028, cy+.01, z-.004], [0, 1, 0])}, "sockets": {"worn": head_(0, .07, -.02, .15)}}


run(__file__)
