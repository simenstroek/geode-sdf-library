"""Grow sheet 33, rows 3 and 4: organ, small accordion, brass, woodwind and percussion."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

BR, BR_L, BR_D = "#c9a04a", "#ddba66", "#8a6a2e"
CH, CH_D = "#c3c9cf", "#868e97"
SIL, SIL_D = "#cdd2d7", "#9aa1a9"
BLK = "#26262a"


def R5(v): return round(float(v), 5)
def xl(n, prof, c, x=0, y=0, z=0, **k):
    """Lathe along +x: profile [[radius, distance], ...]."""
    return lathe(n, P(x, y, z), [[R5(r), R5(h)] for r, h in prof], c, rotate=[0, 0, -90], **k)
def xc(n, x0, x1, r, c, y=0, z=0, **k): return cyl(n, P((x0+x1)/2, y, z), R5(r), R5(x1-x0), c, axis="x", round=k.pop("round", .15), **k)
def hole(n, x, r, depth=.03, z=0, **k): return cyl(n, P(x, depth/2, z), R5(r), R5(depth), "#17120f", mode="sub", round=0, **k)
def lying(n, shapes, y, roll=35):
    """A wind instrument laid on a table, its axis at height y, the top turned toward the front."""
    return grp(n, shapes, at=P(0, y, 0), rotate=[roll, 0, 0])
def key(n, x, r, d, c, z=0, t=.0045):
    """A key cup on its post, on top of a tube of radius r."""
    return grp(n, [cyl("post", [0, r+.002, 0], R5(d*.28), .007, c, round=0), cyl("cup", [0, r+.006, 0], R5(d/2), t, c, round=.35)], at=P(x, 0, z))
def keyrod(n, x0, x1, r, c, side=1, rr=.0035):
    y, z = r*.62, r*.84*side
    return grp(n, [rod("bar", (x0, y+.002, z+.002*side), (x1, y+.002, z+.002*side), rr, c, 1),
                   *[rod(f"post{i}", (x, y*.6, z*.7), (x, y+.002, z+.002*side), rr, c, .5) for i, x in enumerate((x0+.004, x1-.004))]])


@piece("oboe")
def oboe():
    # 65 cm: black wood in three joints, flared bell, silver keywork, double reed on a brass staple
    W, C = "#2b2a2e", "#d9b45a"
    x0 = -.325
    body = grp("body", [xl("tube", [[.030, 0], [.029, .008], [.022, .03], [.0155, .065], [.013, .105], [.015, .112], [.0128, .12], [.012, .33], [.0145, .338], [.0118, .346], [.0105, .565], [.0125, .572], [.0095, .59]], W, x=x0),
                        xl("bore", [[.024, -.002], [.012, .045], [.006, .11], [.0045, .62]], "#141316", x=x0, mode="sub")])
    silver = [xc(f"ring{i}", x0+a, x0+a+.008, r, SIL) for i, (a, r) in enumerate(((.002, .0305), (.107, .0162), (.333, .0158), (.567, .0137)))]
    for i, x in enumerate((-.175, -.148, -.121, -.094, -.067, -.030, .012, .039, .066, .093, .120, .147, .180, .207)):
        silver.append(key(f"key{i}", x, .0112, .0135 if x < 0 else .0115, SIL, z=(.004 if i % 3 == 1 else -.001)))
    silver += [keyrod("rod_low", -.215, .0, .012, SIL), keyrod("rod_up", .005, .23, .011, SIL), keyrod("rod_back", -.19, -.02, .012, SIL, -1), keyrod("rod_back_up", .03, .19, .011, SIL, -1)]
    silver += [key(f"side{i}", x, .006, .009, SIL, z=.0095) for i, x in enumerate((-.135, -.05, .08, .16))]
    staple = [xl("staple", [[.0065, 0], [.0058, .03], [.0038, .055]], C, x=x0+.585)]
    reed = [bx("cane", x0+.636, x0+.668, -.0034, .0034, -.0055, .0055, "#c9a268", round=.6)]
    return "Oboe 67 cm, lying: black joints, flared bell, silver key cups on rods, brass staple with a double reed", [
        layer("Wood", "lumber", [lying("b", [body], .0305)], rough=.35, finish="polished"), layer("Silver", "silver", [lying("k", silver, .0305)]),
        layer("Brass", "brass", [lying("s", staple, .0305)]), layer("Bamboo", "bamboo", [lying("r", reed, .0305)])], {"mount": "held"}


@piece("bassoon")
def bassoon():
    # 1.35 m: maple stained dark red; boot joint, wing and bass joints side by side, bell, curved bocal with reed
    W, C = "#7a2b28", "#d8b06a"
    x0 = -.67; Z = .022
    boot = grp("boot", [xc("a", x0+.02, x0+.42, .027, W, z=-Z), xc("b", x0+.02, x0+.42, .027, W, z=Z), bx("web", x0+.02, x0+.42, -.027, .027, -Z, Z, W)], blend=.004)
    wing = grp("wing", [xl("tube", [[.021, 0], [.019, .55]], W, x=x0+.40, z=Z)])
    bass = grp("bass", [xl("tube", [[.025, 0], [.022, .55], [.025, .56], [.021, .58], [.0225, .80], [.028, .91], [.027, .93]], W, x=x0+.40, z=-Z),
                        xc("bore", x0+1.22, x0+1.40, .016, "#1a0f0e", z=-Z, mode="sub")])
    silver = [bx("cap", x0, x0+.04, -.029, .029, -Z-.029, Z+.029, SIL, round=.85),
              xc("boot_band_a", x0+.405, x0+.43, .029, SIL, z=-Z), xc("boot_band_b", x0+.405, x0+.43, .029, SIL, z=Z), xc("wing_top", x0+.93, x0+.955, .0215, SIL, z=Z),
              xc("bass_band", x0+.945, x0+.975, .027, SIL, z=-Z), grp("bell_ring", [xc("o", x0+1.31, x0+1.345, .030, "#e8e4d8", z=-Z), xc("i", x0+1.2, x0+1.4, .016, BLK, z=-Z, mode="sub")])]
    for i, (x, z) in enumerate(((-.59, .03), (-.55, .012), (-.50, .032), (-.45, .012), (-.40, .03), (-.34, .016), (-.29, -.024), (-.18, .022), (-.12, .022), (-.06, .022), (.0, .022), (.07, -.022), (.20, -.022))):
        silver.append(key(f"key{i}", x, .025 if x < -.25 else .019, .030 if x < -.25 else .022, SIL, z=z, t=.008))
    silver += [rod("long_a", (-.62, .030, -.008), (-.26, .030, -.008), .0065, SIL, 1), rod("long_b", (-.36, .022, -.03), (.13, .025, -.036), .0065, SIL, 1),
               rod("long_c", (-.30, .019, .036), (.16, .019, .034), .0065, SIL, 1), rod("long_d", (.0, .024, -.028), (.40, .024, -.030), .0065, SIL, 1)]
    silver += [rod(f"stud{i}", (x, .0, z*.6), (x, y, z), .0065, SIL, .5) for i, (x, y, z) in enumerate(((-.62, .030, -.008), (-.26, .030, -.008), (-.36, .022, -.03), (.13, .025, -.036), (-.30, .019, .036), (.16, .019, .034), (.40, .024, -.030)))]
    bocal = [spl("crook", [[.27, 0, Z, .009], [.33, .015, Z+.004, .0085], [.345, .065, Z+.012, .0075], [.28, .085, Z+.018, .0072], [.19, .085, Z+.022, .0072], [.13, .12, Z+.025, .007]], SIL)]
    reed = [rod("cane", (.14, .114, Z+.0245), (.085, .14, Z+.027), .0072, C, .7)]
    return "Bassoon 1.35 m, lying: boot joint with silver cap, wing and bass joints side by side, bell ring, long keys, curved bocal with reed", [
        layer("Wood", "lumber", [lying("b", [boot, wing, bass], .042, 30)], rough=.3, finish="polished"), layer("Silver", "silver", [lying("k", silver+bocal, .042, 30)]),
        layer("Bamboo", "bamboo", [lying("r", reed, .042, 30)])], {"mount": "held"}


@piece("piccolo")
def piccolo():
    # 32 cm silver: head joint with lip plate and blow hole, barrel rings, keyed body
    x0 = -.16; r = .0085
    tube = grp("tube", [xl("t", [[.0086, 0], [.0086, .185], [.0092, .19], [.0094, .30], [.0094, .316]], SIL, x=x0), xc("bore", x0-.01, x0+.303, .0055, SIL_D, mode="sub"),
                        cyl("plate", P(.108, r*.7, 0), .0095, .009, SIL, round=.5), hole("blow", .108, .0046, .03)])
    s = [tube] + [xc(f"ring{i}", x0+a, x0+a+w, rr, SIL) for i, (a, w, rr) in enumerate(((0, .009, .0105), (.172, .006, .0103), (.19, .012, .0112), (.306, .012, .0108)))]
    for i, x in enumerate((-.137, -.120, -.103, -.084, -.067, -.050, -.031, -.014, .004)):
        s.append(key(f"key{i}", x, r, .0125, SIL, z=(.002 if i % 4 == 2 else 0)))
    s += [keyrod("rod_a", -.15, -.045, r, SIL, 1, .0032), keyrod("rod_b", -.055, .028, r, SIL, 1, .0032), keyrod("rod_back", -.10, -.01, r, SIL, -1, .0032)]
    s += [key("lever", -.04, .003, .0095, SIL, z=.012)]
    return "Piccolo 32 cm, lying: silver head joint with lip plate and blow hole, keyed body", [layer("Silver", "silver", [lying("s", s, .0112)])], {"mount": "held"}


@piece("recorder")
def recorder():
    # 33 cm soprano recorder: honey wood, turned foot bell, beads at the joints, window and beak, finger holes cut
    W, D = "#b96f36", "#8f4f26"
    x0 = -.165
    body = [xl("tube", [[.0185, 0], [.019, .004], [.0135, .016], [.0115, .03], [.016, .040], [.0165, .046], [.012, .054], [.0138, .20], [.0145, .212], [.0185, .218], [.0185, .230], [.0158, .236], [.019, .246], [.018, .256], [.0165, .295], [.0125, .325], [.0105, .33]], W, x=x0),
            xl("bore", [[.012, -.002], [.0062, .04], [.0075, .30]], "#4a2a14", x=x0, mode="sub"),
            bx("window", .100, .116, .009, .03, -.0068, .0068, "#3b2110", mode="sub"), box("lip", P(.092, .019, 0), [.02, .012, .02], D, rotate=[0, 0, -28], mode="sub"),
            box("beak", P(.165, -.022, 0), [.075, .022, .06], W, rotate=[0, 0, 19], mode="sub"), bx("windway", .15, .19, .001, .0055, -.006, .006, "#3b2110", mode="sub")]
    body += [hole(f"hole{i}", x, .0049 if i < 6 else .0042) for i, x in enumerate((-.092, -.072, -.050, -.028, -.006, .018, .041))]
    rings = [xc(f"groove{i}", x0+a, x0+a+.0035, r, D) for i, (a, r) in enumerate(((.034, .0145), (.222, .0192), (.249, .0193)))]
    return "Wooden recorder 33 cm, lying: turned foot, seven finger holes, beaded joint, window and cut beak", [
        layer("Wood", "lumber", [lying("b", [grp("body", body)], .0193, 30)], rough=.35, finish="polished"), layer("Wood_trim", "lumber", [lying("r", [grp("g", [*rings, xc("bore", x0-.01, x0+.30, .012, D, mode="sub")])], .0193, 30)])], {"mount": "held"}


@piece("whistle_tin")
def whistle_tin():
    # 31 cm tin whistle: plain bright tube, wider head sleeve with a window, six holes
    x0 = -.155; r = .0082
    tube = grp("tube", [xc("t", x0, .12, r, SIL), xc("bore", x0-.01, .13, .0058, "#4a4d52", mode="sub"), *[hole(f"hole{i}", x, .0046) for i, x in enumerate((-.112, -.087, -.064, -.036, -.012, .012))]])
    head = grp("head", [xc("sleeve", .095, .155, .0118, SIL), xc("bore", .08, .17, .0068, "#4a4d52", mode="sub"), bx("window", .112, .128, .004, .03, -.0064, .0064, "#2a2c30", mode="sub"),
                        box("slant", P(.165, -.014, 0), [.05, .016, .04], SIL, rotate=[0, 0, 32], mode="sub")])
    band = [grp("foot", [xc("o", x0+.022, x0+.028, .0094, SIL_D), xc("i", x0-.01, x0+.06, .0062, BLK, mode="sub")]), grp("seam", [xc("o", -.002+.04, .046, .0092, SIL_D), xc("i", 0, .08, .0062, BLK, mode="sub")])]
    return "Tin whistle 31 cm, lying: straight bright tube, head sleeve with window and cut mouth, six holes", [layer("Tin", "tin", [lying("s", [tube, head, *band], .012, 30)], rough=.3, metal=.7)], {"is": "tin_whistle", "mount": "held"}


@piece("didgeridoo")
def didgeridoo():
    # 1.3 m: hollow trunk flaring to the foot, painted rings and a winding line, wax mouth rim
    W, D, CR, x0, Y = "#9a5a30", "#4e2c1b", "#e3c995", -.65, .068
    prof = [[.068, 0], [.064, .03], [.052, .14], [.043, .35], [.038, .65], [.033, 1.0], [.031, 1.27]]
    def rr(a):
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            if h0 <= a <= h1: return r0+(r1-r0)*(a-h0)/(h1-h0)
        return prof[-1][0]
    def band(n, a, w, c): return grp(n, [xl("o", [[rr(a)+.0014, 0], [rr(a+w)+.0014, w]], c, x=x0+a, y=Y), xc("i", x0+a-.02, x0+a+w+.02, rr(a+w)-.008, c, y=Y, mode="sub")])
    wood = [grp("log", [xl("t", prof, W, x=x0, y=Y), xl("bore", [[.054, -.004], [.040, .14], [.022, .50], [.018, 1.30]], "#3b2416", x=x0, y=Y, mode="sub")])]
    dark = [band(f"dark{i}", a, w, D) for i, (a, w) in enumerate(((.215, .07), (.93, .06), (1.17, .09)))]
    light = [band(f"line{i}", a, .012, CR) for i, a in enumerate((.20, .29, .318, .915, .995, 1.02, 1.16))]
    pts = []
    for i in range(13):
        a = .38+i*.04; t = math.radians(i*55+40); q = rr(a)-.001
        pts.append([x0+a, Y+q*math.cos(t), q*math.sin(t), .0062])
    light.append(spl("swirl", pts, CR))
    wax = [grp("wax", [xl("o", [[.033, 0], [.036, .012], [.033, .028], [.028, .034]], "#3a2618", x=x0+1.262, y=Y), xc("i", x0+1.2, x0+1.4, .019, "#1d130c", y=Y, mode="sub")])]
    return "Didgeridoo 1.3 m, lying: hollow flaring trunk, painted rings and winding line, wax mouth rim", [
        layer("Wood", "lumber", wood, rough=.45, finish="polished"), layer("Wood_paint", "lumber", dark+light, rough=.5, finish="painted"), layer("Wax", "wax", wax, rough=.6)], {"mount": "held"}


@piece("pan_flute")
def pan_flute():
    # 27 x 30 cm: eleven bamboo pipes falling in length, lashed band near the top, slanting cord
    B = ("#d9a85c", "#cf9b50"); RP = "#8a5a2e"; TOP = .30; N = 11; S_ = .0245
    X = lambda i: (i-(N-1)/2)*S_
    pipes = []
    for i in range(N):
        L = TOP-i*.0188; r = .0125-i*.00012
        pipes.append(grp(f"pipe{i}", [rod("t", (X(i), TOP-L, 0), (X(i), TOP, 0), r, B[i % 2], .1), cyl("bore", P(X(i), TOP, 0), .0085, .09, "#6b4520", mode="sub", round=0),
                                      cyl("node", P(X(i), TOP-L+.022, 0), r+.0012, .0045, B[i % 2], round=.6)]))
    a, b = X(0)-.014, X(N-1)+.014
    rope = [bx("band", a, b, .248, .276, .006, .0155, RP, round=.6), bx("band_back", a, b, .248, .276, -.0155, -.006, RP, round=.6),
            bx("end_l", a-.002, a+.007, .248, .276, -.0155, .0155, RP, round=.7), bx("end_r", b-.007, b+.002, .248, .276, -.0155, .0155, RP, round=.7)]
    L_ = "#b98a50"
    for i in range(N):
        rope += [rod(f"xa{i}", (X(i)-.011, .251, .0158), (X(i)+.011, .273, .0158), .0024, L_, 1), rod(f"xb{i}", (X(i)-.011, .273, .0158), (X(i)+.011, .251, .0158), .0024, L_, 1)]
    rope += [rod(f"edge{i}", (a, y, .0148), (b, y, .0148), .0035, "#73461f", 1) for i, y in enumerate((.249, .275))]
    rope += [rod("cord", (X(0)-.012, .052, .0145), (X(N-1)+.01, .222, .0145), .0048, "#9a6a35", 1), rod("cord_b", (X(0)-.012, .044, .0145), (X(N-1)+.01, .214, .0145), .0032, "#7d5026", 1)]
    return "Pan flute 30 cm: eleven bamboo pipes, open tops, lashed binding and a slanting cord", [layer("Bamboo", "bamboo", pipes, rough=.5), layer("Rope", "rope", rope)], {"mount": "surface"}


@piece("ocarina")
def ocarina():
    # 19 cm sweet potato ocarina: blunt left end, long pointed right tip, spout down, holes in the face
    C = "#a9622c"
    body = fine("body", [spl("hull", [[-.078, .058, 0, .022], [-.055, .064, 0, .036], [-.015, .074, 0, .039], [.030, .090, 0, .029], [.064, .108, 0, .018], [.090, .122, 0, .007]], C, blend=.004),
                         spl("spout", [[-.005, .062, 0, .022], [.008, .030, 0, .017], [.016, .009, 0, .0135]], C, blend=.016)], 10)
    holes = []
    def h(x, y, z, r): holes.append(cyl(f"hole{len(holes)}", P(x, y, z+.012), r, .034, "#2a160a", axis="z", mode="sub", round=0))
    for x, y, z, r in ((-.064, .056, .029, .0062), (-.043, .072, .034, .0072), (-.019, .089, .034, .0062), (-.038, .048, .036, .0032), (.004, .100, .025, .0046),
                       (.006, .066, .037, .0052), (.026, .085, .030, .0046), (.043, .103, .020, .0044), (.022, .108, .014, .0034), (.062, .114, .012, .0032)):
        h(x, y, z, r)
    return "Ocarina 19 cm: glazed clay sweet potato shape, spout below, ten finger holes", [layer("Ceramic", "ceramic", [grp("g", [body, *holes], at=[0, .0046, 0])], rough=.22, finish="glazed")], {"mount": "surface"}


@piece("cornet")
def cornet():
    # 35 cm: compact double wound tube, three piston valves, deep cup mouthpiece, hollow bell
    T = .0056; br = []
    def tube(n, pts, f=.02, r=T, c=BR): br.append(bent(n, pts, r, c, f=f, seg=6))
    tube("lead", [(-.155, .127, .014), (-.040, .127, .014)])
    tube("loop", [(-.040, .127, .010), (.062, .127, .010), (.082, .100, .010), (.082, .060, .010), (.060, .044, .008), (-.136, .044, .008), (-.136, .100, .000), (-.136, .152, -.016), (-.060, .150, -.018)], f=.03)
    tube("inner", [(-.040, .094, .012), (-.100, .094, .012), (-.100, .066, .012), (.040, .066, .012), (.040, .094, .012), (-.010, .094, .012)], f=.014, r=.0051)
    tube("slide3", [(.015, .058, -.008), (.135, .058, -.008), (.135, .030, -.008), (.018, .030, -.008)], f=.014, r=.0052)
    tube("slide1", [(-.022, .100, -.006), (-.082, .100, -.006), (-.082, .080, -.006), (-.022, .080, -.006)], f=.01, r=.0051)
    tube("bell_tube", [(-.070, .150, -.018), (.075, .150, -.018)])
    for i, x in enumerate((-.024, 0, .024)):
        br += [cyl(f"casing{i}", [x, .091, 0], .0098, .140, BR, round=.1), cyl(f"cap_top{i}", [x, .161, 0], .0114, .010, BR_L, round=.3), cyl(f"cap_bot{i}", [x, .019, 0], .0112, .014, BR_L, round=.3),
               cyl(f"foot{i}", [x, .007, 0], .0078, .014, BR, round=.3), cyl(f"collar{i}", [x, .125, 0], .0112, .006, BR_D, round=.3), cyl(f"collar_b{i}", [x, .055, 0], .0112, .006, BR_D, round=.3),
               cyl(f"stem{i}", [x, .176, 0], .0038, .024, SIL, round=0), cyl(f"button{i}", [x, .189, 0], .0092, .008, BR_L, round=.45)]
    br += [xc(f"ferrule{i}", x, x+.009, .0078, BR_L, y=y, z=z) for i, (x, y, z) in enumerate(((-.075, .127, .014), (.102, .058, -.008), (.102, .030, -.008), (-.066, .044, .008), (.045, .150, -.018)))]
    br += [rod("brace_a", (-.085, .127, .014), (-.085, .150, -.018), .0035, BR_D, 1), rod("brace_b", (.060, .150, -.018), (.060, .127, .010), .0035, BR_D, 1), rod("brace_c", (-.110, .044, .008), (-.110, .127, .014), .0035, BR_D, 1)]
    prof = [[.0058, 0], [.0085, .030], [.014, .055], [.025, .074], [.043, .088], [.060, .095]]
    br.append(grp("bell", [xl("flare", prof, BR, x=.074, y=.150, z=-.018), xl("throat", [[r-.0035, h] for r, h in prof[1:]]+[[.062, .100]], BR_D, x=.074, y=.150, z=-.018, mode="sub")]))
    br.append(torus("rim", [.169, .150, -.018], .0593, .0027, BR_L, axis="x"))
    silver = [xl("mouth", [[.0105, 0], [.0115, .006], [.0068, .012], [.0052, .034]], SIL, x=-.183, y=.127, z=.014), xc("cup", -.190, -.176, .0072, SIL_D, y=.127, z=.014, mode="sub")]
    silver[1:] = [silver[1]]
    return "Cornet 36 cm: wound brass tube, three valves, third slide, hollow bell, mouthpiece", [layer("Brass", "brass", br, rough=.25, finish="polished"), layer("Silver", "silver", [grp("mp", silver)])], {"mount": "held"}


@piece("sousaphone")
def sousaphone():
    # 1.55 m: tube wound twice round the player, widening into a big forward bell; three valves inside the ring
    CY = .445
    def at(deg, R, z, r): return [R*cs(deg), CY+R*sn(deg), z, r*1.15 if r < .06 else r*1.05]
    coil = [at(0, .25, .06, .019), at(-60, .29, .05, .022), at(-105, .34, .04, .024), at(-170, .36, .03, .028), at(130, .36, .02, .031), at(70, .36, .02, .034),
            at(10, .37, .0, .038), at(-50, .39, -.02, .043), at(-95, .40, -.035, .048), at(-140, .39, -.04, .053), at(175, .375, -.045, .059), at(140, .36, -.05, .066)]
    br = [spl("coil", coil, BR),
          grp("neck_open", [spl("neck", [at(140, .36, -.05, .066), [-.26, .87, -.09, .072], [-.20, 1.00, -.13, .078], [-.06, 1.12, -.17, .086], [.08, 1.20, -.17, .095], [.14, 1.22, -.19, .09]], BR),
                            lathe("neck_bore", [.14, 1.22, -.10], [[.03, -.09], [.055, -.02], [.082, .04], [.10, .09], [.11, .14]], BR_D, mode="sub", rotate=[82, 16, 0])])]
    prof = [[.10, 0], [.115, .08], [.145, .15], [.20, .21], [.27, .25], [.32, .27]]
    bell = [lathe("flare", [0, 0, 0], prof, BR), lathe("throat", [0, 0, 0], [[.06, .012], [.085, .05]]+[[r-.012, h] for r, h in prof[1:]]+[[.33, .29]], BR_D, mode="sub"),
            torus("rim", [0, .27, 0], .315, .012, BR_L)]
    br.append(grp("bell", bell, at=[.14, 1.22, -.10], rotate=[82, 16, 0]))
    br += [torus(f"ferrule{i}", [p[0], p[1], p[2]], p[3], .008, BR_L, axis=ax) for i, (p, ax) in enumerate(((at(-170, .36, .03, .030), "y"), (at(10, .37, 0, .040), "y"), (at(175, .375, -.045, .060), "y")))]
    for i, x in enumerate((.10, .16, .22)):
        y = .36+i*.028; z = .085
        br += [cyl(f"casing{i}", [x, y, z], .026, .22, BR, round=.1), cyl(f"cap{i}", [x, y+.115, z], .030, .024, BR_L, round=.3), cyl(f"cap_b{i}", [x, y-.115, z], .030, .030, BR_L, round=.3),
               cyl(f"stem{i}", [x, y+.15, z], .008, .06, SIL, round=0), cyl(f"button{i}", [x, y+.183, z], .022, .018, BR_L, round=.4)]
    br += [bent("low_loop", [(.10, .30, .085), (.02, .24, .085), (.02, .17, .085), (.16, .17, .085), (.27, .33, .085), (.22, .40, .085)], .016, BR, f=.05),
           bent("slide", [(.10, .40, .09), (.0, .34, .09), (-.04, .28, .09), (.03, .25, .085)], .015, BR_L, f=.04),
           bent("to_coil", [(.22, .46, .085), (.25, .47, .06)], .019, BR), bent("foot_tube", [(.10, .27, .085), (.14, .14, .06), (.12, .10, .04)], .016, BR),
           rod("brace_a", (.16, .17, .085), (.19, .14, .03), .012, BR_D, 1), rod("brace_b", (-.30, .70, .015), (-.26, .80, -.07), .014, BR_D, 1), rod("brace_c", (.30, .66, .02), (.33, .60, -.03), .016, BR_D, 1)]
    br.append(bent("mouthpipe", [(.10, .46, .11), (-.02, .55, .13), (-.14, .70, .14), (-.14, .80, .16)], .012, BR, f=.08))
    br.append(rod("mouth_brace", (-.14, .70, .14), (-.26, .73, .02), .009, BR_D, 1))
    silver = [lathe("mouth", [-.14, .795, .16], [[.012, 0], [.011, .03], [.022, .055], [.024, .065]], SIL), cyl("cup", [-.14, .865, .16], .016, .024, SIL_D, mode="sub")]
    return "Sousaphone 1.55 m: brass tube wound twice, widening to a forward bell, three valves and slides, mouthpipe", [
        layer("Brass", "brass", br, rough=.25, finish="polished", hollow=True), layer("Silver", "silver", [grp("mp", silver)])], {"mount": "ground"}


@piece("organ")
def organ():
    # chamber pipe organ 1.7 wide, 2.5 high: two manuals, pedal board, bench, pipes in five arched fields
    W, D, L_, IV, EB, PI, PI_D = "#9a5d34", "#74401f", "#b0754a", "#eee6d2", "#2a2422", "#c3c8cc", "#70767c"
    base = [bx("cab", -.70, .70, .0, .80, -.45, -.12, W, round=.008),
            grp("panels", [bx("stock", -.70, .70, 0, .8, -.2, -.12, W), *[bx(f"p{i}", x-.17, x+.17, .14, .62, -.135, -.1, D, mode="sub") for i, x in enumerate((-.45, 0, .45))]]),
            bx("plinth", -.74, .74, 0, .09, -.47, -.09, D, round=.01),
            grp("cheek", [bx("side", .68, .78, 0, .98, -.45, .02, W, round=.02), bx("arm", .68, .78, .66, .92, -.05, .20, W, round=.025), bx("leg", .69, .77, 0, .70, .10, .17, D, round=.015), bx("foot", .68, .78, 0, .07, -.02, .20, D, round=.01)], mirror="x"),
            bx("key_bed", -.69, .69, .68, .76, -.14, .18, W, round=.006), bx("key_slip", -.69, .69, .68, .745, .17, .20, D, round=.006),
            bx("upper_bed", -.69, .69, .76, .84, -.14, .03, W, round=.004), bx("back", -.69, .69, .80, 1.12, -.45, -.14, W),
            bx("shelf", -.76, .76, 1.10, 1.17, -.46, -.08, D, round=.01),
            box("desk", [0, 1.09, -.07], [.58, .27, .028], L_, rotate=[-12, 0, 0], round=.1), box("ledge", [0, .958, -.028], [.62, .025, .05], D, round=.2)]
    base += [cyl(f"stop{i}", [s*x, y, -.125], .016, .06, D, axis="z", round=.4) for i, (s, x, y) in enumerate((s, x, y) for s in (-1, 1) for x in (.45, .52, .59) for y in (.91, 1.00))]
    # pipe case: five fields with arched openings
    case, pipes = [], []
    fields = ((0, .34, 2.34, .09), (-.355, .30, 2.02, .075), (.355, .30, 2.02, .075), (-.63, .22, 2.20, .09), (.63, .22, 2.20, .09))
    for i, (x, w, top, fwd) in enumerate(fields):
        zf = -.24+(fwd-.075)*2
        h = w/2-.028
        case.append(grp(f"field{i}", [bx("block", x-w/2, x+w/2, 1.16, top, -.44, zf, W, round=.004),
                                      bx("open", x-h, x+h, 1.26, top-.07-h, -.34, zf+.1, D, mode="sub"), cyl("arch", P(x, top-.07-h, (-.34+zf+.1)/2), h, zf+.1+.34, D, axis="z", mode="sub", round=0)]))
        case += [bx(f"cornice{i}", x-w/2-.025, x+w/2+.025, top, top+.045, -.46, zf+.035, D, round=.008), bx(f"crown{i}", x-w/2-.005, x+w/2+.005, top+.04, top+.075, -.45, zf+.015, W, round=.008),
                 bx(f"sill{i}", x-w/2-.008, x+w/2+.008, 1.22, 1.265, -.34, zf+.018, D, round=.006)]
        n = 6 if w > .25 else 4; step = 2*h/n; r = step*.43
        for j in range(n):
            px = x-h+step*(j+.5); q = abs(j-(n-1)/2)/((n-1)/2)
            ptop = top-.11-h*(q**2)*.8-.02*q; foot = 1.37+.05*(1-q) if i == 0 else 1.37+.04*q
            pipes.append(grp(f"pipe{i}_{j}", [cyl("body", P(px, (foot+ptop)/2, zf-.045), r, ptop-foot, PI, round=.05), lathe("toe", P(px, 1.262, zf-.045), [[r*.4, 0], [r, foot-1.262+.003]], PI),
                                              bx("mouth", px-r*.7, px+r*.7, foot+.004, foot+.035, zf-.045+r*.45, zf+.03, PI_D, mode="sub")]))
    case.append(grp("gable", [poly("g", [(-.19, 2.41), (.19, 2.41), (.08, 2.49), (-.08, 2.49)], -.43, -.19, W)]))
    ivory, ebony = [], []
    for k, (y, z0, z1) in enumerate(((.76, .02, .16), (.84, -.10, .03))):
        x0, x1 = -.56, .56; n = 36; s = (x1-x0)/n
        ivory.append(grp(f"manual{k}", [bx("slab", x0, x1, y-.004, y+.022, z0, z1, IV, round=.004),
                                        grp("gaps", [bx("g", -.0022, .0022, y+.008, y+.04, z0-.01, z1+.01, D, mode="sub", repeat=lin(n-1, 1, 1, s, 0, 0))], mode="sub")]))
        for j in range(n-1):
            if j % 7 in (0, 1, 3, 4, 5): ebony.append(bx(f"sharp{k}_{j}", x0+s*(j+1)-.008, x0+s*(j+1)+.008, y+.018, y+.038, z0, z0+(z1-z0)*.6, EB))
        base += [bx(f"end{k}_{m}", a, a+.13, y-.01, y+.035, z0-.02, z1+.012, W, round=.01) for m, a in enumerate((-.69, .56))]
    ped = [bx("frame_back", -.54, .54, 0, .10, -.14, -.05, D, round=.008), bx("frame_front", -.54, .54, 0, .06, .30, .38, D, round=.008), bx("frame_side", .50, .56, 0, .09, -.12, .38, D, round=.008, mirror="x"),
           bx("natural", -.017, .017, .025, .06, -.08, .33, L_, round=.3, repeat=lin(13, 1, 1, .074, 0, 0))]
    ped += [bx(f"pedal_sharp{j}", -.408+j*.074-.015, -.408+j*.074+.015, .055, .11, -.08, .12, EB, round=.3) for j in range(12) if j % 7 in (0, 1, 3, 4, 5)]
    ped += [bx("sharp_bed", -.46, .46, .02, .06, -.08, -.02, D)]
    bench = [bx("seat", -.55, .55, .50, .56, .40, .66, W, round=.015), bx("apron", -.48, .48, .42, .51, .44, .47, D), bx("apron_b", -.48, .48, .42, .51, .59, .62, D),
             grp("end", [bx("panel", .45, .50, .06, .51, .43, .63, W, round=.008), bx("shoe", .43, .52, 0, .08, .40, .66, D, round=.012)], mirror="x"),
             bx("stretcher", -.46, .46, .14, .19, .51, .55, D)]
    return "Church chamber organ 2.5 m: wooden case, five arched pipe fields, music desk, two manuals, stop knobs, pedal board and bench", [
        layer("Wood", "oak", base+case+ped+bench, rough=.45, finish="polished", hollow=True), layer("Tin", "tin", pipes, rough=.3, metal=.7, hollow=True),
        layer("Bone", "bone", ivory, rough=.35), layer("Wood_black", "lumber", ebony, rough=.3, finish="painted")], {"setting": ["temple"]}


@piece("accordion_small")
def accordion_small():
    # 40 x 33 x 18 cm: treble end with piano keys and gilt grille, red bellows fanned open at the top, bass end with buttons
    CASE, RED, RED_D, GOLD, IV = "#2b2a30", "#8e2430", "#5c141d", "#c7a35c", "#eee8da"
    PIV = -.42
    def arc(n, a, kids): return grp(n, kids, at=P(0, PIV, 0), rotate=[0, 0, -a])
    red, folds, case, ivory, ebony, gold, btn, silver = [], [], [], [], [], [], [], []
    H = .30; yc = -PIV+H/2
    A0, A1 = -11.0, 11.0
    for i in range(11):
        a = A0+2.4+i*(A1-A0-4.8)/10
        red.append(arc(f"ridge{i}", a, [bx("r", -.0065, .0065, yc-H/2+.008, yc+H/2-.008, -.082, .082, RED, round=.4)]))
        silver.append(arc(f"tip{i}", a, [bx("t", -.0042, .0042, yc+H/2-.011, yc+H/2-.004, -.078, .078, "#d9d3c8", round=.3)]))
    for i in range(12):
        a = A0+1.6+i*(A1-A0-3.2)/11
        folds.append(arc(f"valley{i}", a, [bx("v", -.008, .008, yc-H/2+.022, yc+H/2-.022, -.066, .066, RED_D)]))
    left = [bx("box", -.105, -.004, yc-H/2, yc+H/2+.012, -.085, .075, CASE, round=.12),
            bx("frame", -.012, .002, yc-H/2+.004, yc+H/2+.006, -.09, .09, CASE, round=.3)]
    case.append(arc("treble", A0, left))
    case.append(arc("bass", A1, [bx("box", .004, .082, yc-H/2+.004, yc+H/2, -.085, .08, CASE, round=.18), bx("frame", -.002, .012, yc-H/2+.004, yc+H/2+.004, -.09, .09, CASE, round=.3),
                                 bx("strap_a", .03, .06, yc+H/2-.004, yc+H/2+.014, -.04, .04, "#17161a", round=.5)]))
    n = 14; s = (H-.03)/n; y0 = yc-H/2+.015
    keys = [bx("slab", -.176, -.098, y0, y0+n*s, .040, .084, IV, round=.06),
            grp("gaps", [bx("g", -.2, -.09, y0+n*s/2-.0012, y0+n*s/2+.0012, .074, .1, CASE, mode="sub", repeat=lin(1, n-1, 1, 0, s, 0))], mode="sub")]
    ivory.append(arc("keys", A0, [grp("k", keys)]))
    ebony.append(arc("sharps", A0, [bx(f"s{j}", -.140, -.098, y0+s*(j+1)-.0058, y0+s*(j+1)+.0058, .080, .095, "#141317") for j in range(n-1) if j % 7 in (0, 1, 3, 4, 5)]))
    case.append(arc("key_bed", A0, [bx("bed", -.180, -.10, y0-.012, y0+n*s+.012, .014, .050, CASE, round=.1)]))
    gold.append(arc("grille", A0, [grp("g", [bx("plate", -.092, -.022, yc-H/2+.02, yc+H/2-.02, .07, .082, GOLD, round=.25),
                                             grp("slots", [bx("s", -.066, -.048, yc-.004, yc+.004, .077, .1, "#3a2c14", mode="sub", repeat=lin(2, 14, 1, .026, .0175, 0))], mode="sub")])]))
    btn.append(arc("panel", A1, [bx("p", .020, .068, yc-H/2+.025, yc+H/2-.025, .074, .085, IV, round=.35)]))
    ebony.append(arc("buttons", A1, [cyl("b", [.044, yc, .088], .0048, .010, "#141317", axis="z", round=.4, repeat=lin(3, 12, 1, .015, .02, 0))]))
    silver.append(arc("catch", A0, [bx("c", -.06, -.02, yc+H/2+.008, yc+H/2+.022, -.02, .02, SIL, round=.5)]))
    lift = .038
    def up_(sh): return [grp("all", sh, at=P(.02, lift, 0))]
    return "Small piano accordion 40 cm: keys and gilt grille on the treble end, red bellows fanned open, bass end with buttons", [
        layer("Wood", "lumber", up_(case), rough=.25, finish="painted", hollow=True), layer("Leather", "leather", up_(red+folds), hollow=True),
        layer("Plastic", "plastic", up_(ivory+btn), rough=.3), layer("Plastic_black", "plastic", up_(ebony)), layer("Brass", "brass", up_(gold)), layer("Steel", "steel", up_(silver), finish="plated")], {"mount": "surface"}


def legs(n, hub, low, spread, r, start=90):
    """Folding tripod with braces and rubber feet."""
    out, rub = [], []
    for i in range(3):
        a = math.radians(start+120*i); dx, dz = math.cos(a), math.sin(a)
        foot = (spread*dx, .022, spread*dz); q = (hub-low)/(hub-.022)
        mid = (spread*q*dx, low, spread*q*dz)
        out += [rod(f"{n}leg{i}", (0, hub, 0), foot, r, CH, .5), rod(f"{n}brace{i}", (0, low, 0), mid, r*.75, CH_D, .5), cyl(f"{n}pin{i}", P(mid[0], mid[1], mid[2]), r*1.35, r*2.2, CH_D, round=.3)]
        rub.append(rod(f"{n}foot{i}", (foot[0]-dx*.012, .05, foot[2]-dz*.012), (foot[0]+dx*.004, .017, foot[2]+dz*.004), r*1.8, BLK, .5))
    out += [cyl(f"{n}hub", [0, hub, 0], r*2.3, .045, CH_D, round=.3), cyl(f"{n}hub_low", [0, low, 0], r*2.1, .032, CH_D, round=.3)]
    return out, rub
def mast(n, y0, ym, y1):
    return [rod(f"{n}lower", (0, y0, 0), (0, ym, 0), .016, CH, .1), rod(f"{n}upper", (0, ym-.02, 0), (0, y1, 0), .011, CH, .1), cyl(f"{n}clamp", [0, ym, 0], .024, .04, CH_D, round=.3),
            rod(f"{n}screw", (0, ym, 0), (.05, ym, .01), .006, CH_D, .5), ball(f"{n}wing", [.052, ym, .01], [.016, .034, .02], CH)]


@piece("snare_drum_stand")
def snare_drum_stand():
    # 62 cm: double braced tripod, post with two clamps, three arm basket with rubber grips
    st, rub = legs("t", .26, .10, .29, .011)
    st += mast("m", .08, .33, .45) + [cyl("collar", [0, .40, 0], .02, .03, CH_D, round=.3), cyl("hub_basket", [0, .46, 0], .028, .05, CH_D, round=.3), cyl("slider", [0, .39, 0], .022, .025, CH_D, round=.3),
                                      cyl("tilt", [0, .475, 0], .018, .07, CH_D, axis="x", round=.3)]
    for i, a in enumerate((-90, 30, 150)):
        dx, dz = cs(a), sn(a)
        e = (.19*dx, .555, .19*dz); m = (.09*dx, .50, .09*dz)
        st += [rod(f"arm{i}", (0, .46, 0), e, .010, CH, .8), rod(f"strut{i}", (0, .39, 0), m, .0075, CH_D, .8)]
        rub += [rod(f"grip{i}", (.183*dx, .545, .183*dz), (.180*dx, .605, .180*dz), .016, BLK, .5), rod(f"pad{i}", (.183*dx, .551, .183*dz), (.150*dx, .540, .150*dz), .013, BLK, .5)]
    return "Snare drum stand 60 cm: folding tripod, telescoping post, three arm basket with rubber grips", [layer("Steel", "steel", st, finish="plated", hollow=True), layer("Rubber", "rubber", rub)], {}


@piece("tom_drum")
def tom_drum():
    # 14 inch tom: 38 cm over the lugs, 28 cm high; wooden shell, chromed hoops, eight lugs, two heads
    R, y0, y1 = .175, .012, .268
    shell_ = [grp("shell", [cyl("o", [0, .14, 0], R, y1-y0, "#b0622f", round=0), cyl("i", [0, .14, 0], R-.009, .4, "#8a4a22", mode="sub", round=0)])]
    head = [cyl("batter", [0, .268, 0], R-.001, .008, "#e9e3d0", round=.3), cyl("reso", [0, .014, 0], R-.001, .008, "#e9e3d0", round=.3)]
    def hoop(n, y): return grp(n, [cyl("o", [0, y, 0], R+.012, .020, CH, round=.3), cyl("i", [0, y, 0], R-.006, .06, CH_D, mode="sub", round=0)])
    st = [hoop("hoop_top", .268), hoop("hoop_low", .012)]
    for i in range(8):
        a = 22.5+45*i
        one = [bx("lug_top", -.014, .014, .165, .222, R-.004, R+.020, CH, round=.7), bx("lug_low", -.014, .014, .058, .115, R-.004, R+.020, CH, round=.7),
               rod("rod_top", (0, .20, R+.014), (0, .274, R+.014), .0048, CH, .2), rod("rod_low", (0, .006, R+.014), (0, .08, R+.014), .0048, CH, .2),
               bx("ear_top", -.011, .011, .258, .278, R+.002, R+.022, CH, round=.4), bx("ear_low", -.011, .011, .002, .022, R+.002, R+.022, CH, round=.4)]
        st.append(grp(f"tension{i}", one, rotate=[0, a, 0]))
    badge = [bx("badge", -.038, .038, .122, .158, R-.004, R+.004, BR, round=.3)]
    return "Tom drum 38 cm: wooden shell, chromed hoops, eight lugs with tension rods, cream heads, blank badge", [
        layer("Wood", "lumber", shell_, rough=.3, finish="varnished"), layer("Plastic_head", "plastic", head, rough=.6), layer("Steel", "steel", st, finish="plated", hollow=True), layer("Brass", "brass", badge)], {"mount": "surface"}


def cymbal(n, y, R, under=False):
    """Thin dome with a raised bell and a few lathe grooves."""
    prof = [[R, 0], [R*.62, .020], [R*.30, .032], [R*.22, .040], [R*.16, .055], [R*.07, .062], [.008, .063]]
    inner = [[R*.95, -.012], [R*.62, .009], [R*.30, .021], [R*.19, .030], [R*.14, .044], [.006, .052]]
    kids = [lathe("plate", [0, 0, 0], [[R5(r), R5(h)] for r, h in [[R, -.002], *[[a, b+.006] for a, b in prof]]][0:0] or [[R5(r), R5(h)] for r, h in [[R, -.004], [R, .000], *[[a, b+.004] for a, b in prof[1:]]]], BR),
            lathe("under", [0, 0, 0], [[R5(r), R5(h-.001)] for r, h in inner], BR_D, mode="sub")]
    kids += [torus(f"groove{i}", [0, .004+.020*(1-f)/.38+.0012, 0], R*f, .0016, BR_D, mode="sub") for i, f in enumerate((.90, .80, .70))]
    g = grp(n, kids, at=P(0, y, 0))
    if under: g["rotate"] = [180, 0, 0]
    return g
def top_(y):
    return [cyl("felt", [0, y+.008, 0], .022, .018, BLK, round=.4), cyl("felt_b", [0, y-.135, 0], .024, .02, BLK, round=.4)]


@piece("cymbals")
def cymbals():
    # 1.12 m: a pair of 46 cm cymbals on a double braced stand, wing nut on top
    st, rub = legs("t", .36, .14, .32, .0125)
    st += mast("m", .12, .62, .94) + [rod("rod", (0, .9, 0), (0, 1.12, 0), .007, CH, .3), cyl("clutch", [0, 1.075, 0], .018, .028, CH_D, round=.3), rod("wing", (-.028, 1.076, 0), (.028, 1.076, 0), .006, CH, 1),
                                      cyl("seat", [0, .882, 0], .032, .025, CH_D, round=.3), cyl("sleeve", [0, .965, 0], .014, .13, CH_D, round=.2)]
    br = [cymbal("low", .925, .26, under=True), cymbal("top", .957, .26)]
    felt = [cyl("felt_top", [0, 1.022, 0], .026, .016, BLK, round=.4), cyl("felt_low", [0, .89, 0], .026, .016, BLK, round=.4)]
    return "Cymbals 46 cm: a pair on a braced stand with clutch and wing nut", [layer("Brass", "bronze", br, rough=.28, metal=.85), layer("Steel", "steel", st, finish="plated", hollow=True), layer("Rubber", "rubber", rub+felt)], {}


@piece("hi_hat")
def hi_hat():
    # 1.0 m: two 36 cm cymbals closed on a tripod, pull rod, foot pedal with heel plate and chain
    st, rub = legs("t", .34, .14, .27, .011, start=-30)
    st += mast("m", .12, .56, .80) + [rod("rod", (0, .76, 0), (0, 1.02, 0), .006, CH, .3), cyl("clutch", [0, .95, 0], .017, .03, CH_D, round=.3), rod("wing", (0, .952, 0), (.034, .952, .008), .006, CH, 1),
                                      cyl("seat", [0, .775, 0], .028, .022, CH_D, round=.3), cyl("sleeve", [0, .85, 0], .012, .09, CH_D, round=.2), cyl("cap", [0, 1.022, 0], .009, .014, CH, round=.5)]
    br = [cymbal("low", .822, .18, under=True), cymbal("top", .848, .18)]
    st += [box("board", [0, .055, .215], [.095, .018, .25], CH, round=.4, rotate=[-12, 0, 0]), bx("base", -.03, .03, 0, .016, .03, .36, CH_D, round=.3),
           bx("heel", -.052, .052, 0, .035, .33, .385, CH_D, round=.4), rod("chain", (0, .083, .098), (0, .15, .016), .007, CH_D, .5),
           cyl("axle", [0, .03, .34], .009, .12, CH_D, axis="x", round=.3), rod("frame", (0, .012, .0), (0, .012, .06), .012, CH_D, .5), rod("frame_up", (0, .012, .0), (0, .14, 0), .012, CH_D, .3)]
    rub += [bx(f"grip{i}", -.035, .035, 0, .0, 0, 0, BLK) for i in range(0)]
    felt = [cyl("felt_top", [0, .909, 0], .022, .016, BLK, round=.4), cyl("felt_low", [0, .785, 0], .024, .016, BLK, round=.4)]
    return "Hi-hat 1 m: two closed cymbals, braced tripod, pull rod, foot pedal", [layer("Brass", "bronze", br, rough=.28, metal=.85), layer("Steel", "steel", st, finish="plated", hollow=True), layer("Rubber", "rubber", rub+felt)], {}


run(__file__)
