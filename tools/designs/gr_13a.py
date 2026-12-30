"""Grow sheet 13, rows 1 to 2: school bell, drawing things, papers, cards, wastebasket, shredder, gavel."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

SURF = {"mount": "surface", "setting": ["office"]}


def flat(n, shapes, **k):
    """Drawn in the picture plane (x right, y up, z = thickness from 0), laid on the table with its top to -z."""
    return grp(n, shapes, rotate=[-90, 0, 0], **k)
def plate(n, x, y, w, h, z0, z1, c, r=0, **k):
    """Flat rectangle of the picture plane, its corners rounded by r."""
    g = [bx("sheet", x-w/2, x+w/2, y-h/2, y+h/2, z0, z1, c)]
    if r:
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
            g.append(grp(f"corner{i}", [bx("off", x+sx*(w/2-r), x+sx*(w/2+r), y+sy*(h/2-r), y+sy*(h/2+r), z0-r, z1+r, c),
                                        cyl("keep", [x+sx*(w/2-r), y+sy*(h/2-r), (z0+z1)/2], r, 1, c, axis="z", mode="sub")], mode="sub"))
    return grp(n, g, **k)
def line(n, x0, x1, y, z, c, w=.0022, t=.0012):
    return bx(n, x0, x1, y-w/2, y+w/2, z-t/2, z+t/2, c)


@piece("school_bell")
def school_bell():
    # hand bell 26 cm high, mouth 13 cm
    B, W, D = "#d6b25c", "#a3562a", "#7c3f1d"
    bell = shell("bell", [[.065, 0], [.064, .008], [.054, .017], [.046, .035], [.041, .065], [.037, .085], [.028, .098], [.012, .104]], .0045, B, floor=.01)
    trim = [torus("lip", [0, .0036, 0], .062, .0036, B), torus("band", [0, .021, 0], .0525, .0022, B),
            lathe("neck", [0, 0, 0], [[.018, .100], [.019, .106], [.012, .111], [.012, .116], [.017, .121], [.017, .128]], B)]
    clap = [rod("stem", [0, .1, 0], [0, .024, 0], .003, "#8d7335"), ball("clapper", [0, .022, 0], .022, "#8d7335")]
    grip = [lathe("handle", [0, 0, 0], [[.013, .126], [.012, .134], [.0145, .150], [.0175, .175], [.0165, .200], [.0125, .215], [.0135, .221], [.0125, .226], [.017, .236], [.016, .247], [.009, .252]], W),
            torus("groove1", [0, .215, 0], .0135, .0017, D), torus("groove2", [0, .229, 0], .0138, .0017, D)]
    knob = [ball("knob", [0, .255, 0], [.012, .012, .012], B)]
    return "Brass school hand bell 26 cm with a turned wooden handle and clapper", [layer("Brass", "brass", [bell]+trim+clap+knob), layer("Wood", "lumber", grip, finish="varnished")], {"mount": "surface", "setting": ["school"]}


@piece("protractor")
def protractor():
    # 15 cm half circle, 3 mm thick, lying flat
    C, K = "#cfa862", "#4a3820"
    arc = grp("arc", [cyl("disc", [0, 0, .0015], .075, .003, C, axis="z"), cyl("bore", [0, 0, 0], .046, .03, C, axis="z", mode="sub"),
                      bx("below", -.1, .1, -.1, 0, -.01, .01, C, mode="sub")])
    base = bx("base", -.078, .078, -.020, .001, 0, .003, C)
    hub = grp("hub", [cyl("bump", [0, 0, .0015], .011, .003, C, axis="z"), bx("below", -.02, .02, -.02, -.002, -.01, .01, C, mode="sub"),
                      cyl("hole", [0, .003, 0], .0035, .03, C, axis="z", mode="sub")])
    ticks = []
    for i in range(0, 19):
        a = i*10; r0 = .064 if a % 30 else .060
        x, y = cs(a), sn(a); yy = .0012 if a in (0, 180) else 0
        ticks.append(rod(f"t{i}", [x*r0, y*r0+yy, .003], [x*.0725, y*.0725+yy, .003], .0008, K))
    inner = [rod(f"a{i}", [.055*cs(i*10+4), .055*sn(i*10+4), .003], [.055*cs(i*10+14), .055*sn(i*10+14), .003], .0007, K) for i in range(0, 17)]
    scale = [bx("m", -.0007, .0007, -.020, -.013, .0022, .0036, K, repeat=lin(29, 1, 1, .005)), line("zero", -.072, .072, -.007, .003, K, .0012)]
    return "Protractor 15 cm: half ring with degree marks on a straight ruled base", [layer("Plastic", "plastic", [flat("body", [arc, base, hub])]), layer("Plastic_marks", "plastic", [flat("marks", ticks+inner+scale)])], {"mount": "surface", "setting": ["school"]}


@piece("compass_drawing")
def compass_drawing():
    # drawing compass 17 cm standing on its two points
    S1, S2, K = "#b9bec4", "#8d939b", "#4e5258"
    legs = []
    for s in (1, -1):
        legs += [rod(f"leg{s}", [s*.007, .136, 0], [s*.029, .040, 0], .0042, S1, round_=.3),
                 rod(f"shin{s}", [s*.029, .042, 0], [s*.034, .020, 0], .0033, S1),
                 rod(f"knee{s}", [s*.029, .040, -.006], [s*.029, .040, .006], .0052, S2),
                 lathe(f"point{s}", [s*.035, 0, 0], [[.0004, 0], [.0014, .012], [.0022, .022]], K)]
    head = [cyl("joint", [0, .137, 0], .0105, .012, S1, axis="z", round=.15), cyl("pin", [0, .137, 0], .004, .016, K, axis="z"),
            torus("loop", [0, .150, 0], .010, .0022, S1, axis="z"), cyl("stem", [0, .162, 0], .0045, .012, S2), cyl("grip", [0, .175, 0], .0055, .018, S1, round=.15),
            grp("knurl", [torus("r", [0, y, 0], .0056, .0007, K) for y in (.172, .176, .180)], mode="sub")]
    bar = [rod("bar", [-.036, .090, 0], [.036, .090, 0], .0018, S2), cyl("wheel", [0, .090, 0], .0075, .005, S1, axis="x", round=.2),
           cyl("end", [.036, .090, 0], .0035, .006, S1, axis="x", mirror="x"), cyl("boss", [.0185, .090, 0], .005, .011, S2, axis="z", mirror="x")]
    return "Drawing compass 18 cm: two steel legs with needle points, adjusting screw and grip", [layer("Steel", "steel", head+legs+bar)], {"mount": "surface", "setting": ["school"]}


@piece("triangle_ruler")
def triangle_ruler():
    # 45 degree set square, legs 22 cm, 3 mm thick, lying flat
    C, K = "#b7c2c9", "#4d565c"
    body = grp("plate", [poly("outer", [(-.11, -.11), (.11, -.11), (-.11, .11)], 0, .003, C),
                         poly("inner", [(-.075, -.075), (.028, -.075), (-.075, .028)], -.01, .01, C, mode="sub")])
    lip = [rod(f"lip{i}", [*a, .003], [*b, .003], .0012, C, round_=1) for i, (a, b) in enumerate((((-.075, -.075), (.028, -.075)), ((.028, -.075), (-.075, .028)), ((-.075, .028), (-.075, -.075))))]
    ticks = [bx("bot", -.0006, .0006, -.110, -.103, .0022, .0036, K, repeat=lin(37, 1, 1, .005)),
             bx("botlong", -.0008, .0008, -.110, -.098, .0022, .0036, K, repeat=lin(5, 1, 1, .045)),
             bx("left", -.110, -.103, -.0006, .0006, .0022, .0036, K, repeat=lin(1, 37, 1, 0, .005)),
             bx("leftlong", -.110, -.098, -.0008, .0008, .0022, .0036, K, repeat=lin(1, 5, 1, 0, .045))]
    return "Set square 22 cm: clear 45 degree triangle with a triangular window and ruled edges", [layer("Plastic", "plastic", [flat("body", [body]+lip)], rough=.12), layer("Plastic_marks", "plastic", [flat("marks", ticks)])], {"mount": "surface", "setting": ["school"]}


@piece("microscope_slide")
def microscope_slide():
    # 76 x 26 x 1.5 mm slide with a round cover glass
    G = "#cfe6e4"
    slide = bx("slide", -.038, .038, 0, .0015, -.013, .013, G, round=.1)
    cover = [cyl("cover", [0, .0018, 0], .009, .0012, "#e4f4f2", round=.2), torus("rim", [0, .0021, 0], .0088, .0005, "#a8d0cc")]
    edge = [rod("e1", [-.0376, .0012, .0126], [.0376, .0012, .0126], .0006, "#9fcac4", mirror="z"), rod("e2", [.0376, .0012, -.0126], [.0376, .0012, .0126], .0006, "#9fcac4", mirror="x")]
    return "Glass microscope slide with a round cover glass", [layer("Clear_glass", "clear_glass", [slide]+cover+edge)], {"mount": "surface", "setting": ["school", "laboratory"]}


@piece("report_card")
def report_card():
    # folded card 15 x 21 cm standing open, leaves 2.5 mm
    P1, P2, K = "#f2e8cf", "#e6d9ba", "#76716a"
    def leaf(n, turn, z0, z1, c): return grp(n, [bx("sheet", 0, .15, 0, .21, z0, z1, c)], at=[-.075, 0, 0], rotate=[0, turn, 0])
    leaves = [leaf("front", -22, -.0004, .0022, P1), leaf("back", 3, -.0022, .0004, P2)]
    z = .0024
    ink = [line("title", .085, .132, .186, z, K), line("name", .022, .132, .162, z, K, .0016)]
    ink += [line(f"row{i}", .022, .132, .138-i*.0125, z, K, .0014) for i in range(9)]
    ink += [bx(f"col{i}", x-.0007, x+.0007, .038, .1385, z-.0006, z+.0006, K) for i, x in enumerate((.0225, .108, .1315))]
    ink += [line("sign", .08, .132, .018, z, K, .0016)]
    return "Folded school report card standing open, with a ruled grade table", [layer("Cardboard", "cardboard", leaves), layer("Paper_print", "paper", [grp("print", ink, at=[-.075, 0, 0], rotate=[0, -22, 0])]), layer("Paper_back", "paper", [grp("back", [line("b0", .04, .11, .17, -.0023, K, .0022), line("b1", .05, .10, .158, -.0023, K, .0016), line("b2", .03, .12, .03, -.0023, K, .0016)], at=[-.075, 0, 0], rotate=[0, 3, 0])])], {"mount": "surface", "setting": ["school"]}


@piece("certificate")
def certificate():
    # 28 x 22 cm, 3 mm thick, lying flat
    PA, G, GD, K = "#f4ecd4", "#c4a455", "#a88a3c", "#8a857a"
    sheet = plate("sheet", 0, 0, .28, .215, 0, .003, PA)
    def frame(n, w, h, t, c, z1): return grp(n, [bx("o", -w/2, w/2, -h/2, h/2, .002, z1, c), bx("i", -w/2+t, w/2-t, -h/2+t, h/2-t, -.01, .02, c, mode="sub")])
    border = [frame("outer", .264, .199, .0035, G, .0044), frame("inner", .234, .169, .003, G, .0044), frame("bed", .258, .193, .013, "#dcc78c", .0034)]
    beads = [ball("h", [0, .0901, .0032], [.0095, .0095, .0026], GD, repeat=lin(21, 1, 1, .0118), mirror="y"),
             ball("v", [.1226, 0, .0032], [.0095, .0095, .0026], GD, repeat=lin(1, 15, 1, 0, .0118), mirror="x")]
    seal = [cyl("seal", [0, -.052, .0038], .0175, .0028, G, axis="z"), grp("scallops", [cyl("s", [0, 0, 0], .0033, .0026, G, axis="z")], at=[0, -.052, .0037], repeat={"radial": 20, "radius": .0175, "axis": "z"}),
            torus("ring", [0, -.052, .0052], .0115, .0012, GD, axis="z"), cyl("boss", [0, -.052, .0052], .005, .0016, GD, axis="z", round=.3)]
    ink = [line("sl", -.088, -.038, -.058, .003, K, .0018), line("sr", .038, .088, -.058, .003, K, .0018),
           line("title", -.055, .055, .048, .003, "#6f5a2c", .0055), line("t1", -.078, .078, .022, .003, K, .0022), line("t2", -.062, .062, .002, .003, K, .0022)]
    return "Certificate with an ornate gold border, a gold seal and signature lines", [layer("Paper", "paper", [flat("s", [sheet])]), layer("Paper_gold", "paper", [flat("g", border+beads+seal)], finish="gilded", rough=.4, metal=.5), layer("Paper_print", "paper", [flat("p", ink)])], {"mount": "surface", "setting": ["office", "school"]}


@piece("contract")
def contract():
    # three A4 sheets, a little fanned, stapled top left
    K = "#6f6f74"
    def sheet(n, z, turn, dx, c): return grp(n, [bx("s", -.105, .105, -.1485, .1485, 0, .003, c)], at=[dx, 0, z], rotate=[0, 0, turn])
    sheets = [sheet("s0", 0, -3.5, .004, "#dcdcda"), sheet("s1", .0028, 2.2, -.001, "#e8e8e5"), sheet("s2", .0056, 0, 0, "#f6f5f0")]
    z = .0087
    ink = [line("addr", .03, .08, .12, z, K, .0026)]
    ink += [line(f"a{i}", -.08, -.02-.006*(i % 2), .112-i*.008, z, K, .0026) for i in range(3)]
    y = .074
    for p, (n, last) in enumerate(((3, .02), (4, -.01), (3, .05), (3, -.03))):
        for i in range(n):
            ink.append(line(f"p{p}_{i}", -.08, last if i == n-1 else .08-.004*((i+p) % 2), y, z, K, .0026)); y -= .0095
        y -= .009
    ink += [line("sig", -.08, -.025, -.105, z, K, .0018), line("sig2", -.08, -.04, -.117, z, K, .0026)]
    staple = [rod("staple", [-.092, .128, .0094], [-.076, .141, .0094], .0014, "#9aa0a6", round_=1)]
    return "Stapled contract of several pages with plain text lines", [layer("Paper", "paper", [flat("s", sheets)]), layer("Paper_print", "paper", [flat("p", ink)]), layer("Steel", "steel", [flat("st", staple)])], SURF


@piece("blueprint")
def blueprint():
    # drawing sheet 60 x 42 cm, both sides rolled up (rolls run front to back)
    B, BD, W = "#3f6fa8", "#355f92", "#dfeaf4"
    sheet = bx("sheet", -.27, .27, 0, .006, -.21, .21, B)
    rolls = []
    for s, R in ((-1, .034), (1, .028)):
        x = s*.275
        rolls += [grp(f"roll{s}", [cyl("o", [x, R, 0], R, .428, B, axis="z"), cyl("bore", [x, R, 0], R-.007, .6, BD, axis="z", mode="sub")]),
                  cyl(f"core{s}", [x+s*.003, R-.002, 0], R*.42, .426, BD, axis="z"),
                  bx(f"tie{s}", min(x-s*R*.9, x+s*.004), max(x-s*R*.9, x+s*.004), R-.012, R-.005, -.212, .212, BD)]
    y = .0062
    def h(n, x0, x1, z, w=.004): return bx(n, x0, x1, y-.0012, y+.0012, z-w/2, z+w/2, W)
    def v(n, x, z0, z1, w=.004): return bx(n, x-w/2, x+w/2, y-.0012, y+.0011, z0, z1, W)
    ink = [h(f"gh{i}", -.215, .215, -.18+i*.072, .0016) for i in range(6)] + [v(f"gv{i}", -.215+i*.086, -.18, .18, .0016) for i in range(6)]
    ink += [h("w1", -.15, .15, -.12, .008), h("w2", -.15, .15, .11, .008), v("w3", -.15, -.12, .11, .008), v("w4", .15, -.12, .11, .008),
            v("w5", -.02, -.12, .02, .007), h("w6", -.15, -.055, .02, .007), h("w7", -.02, .15, .02, .007), v("w8", .06, .055, .11, .007),
            h("t1", .09, .2, .15, .005), h("t2", .09, .2, .175, .005), v("t3", .09, .15, .175, .005), v("t4", .2, .15, .175, .005),
            torus("door", [-.11, y, .065], .028, .002, W)]
    return "Blueprint with a floor plan, rolled up at both sides", [layer("Paper", "paper", [sheet]+rolls), layer("Paper_print", "paper", ink)], SURF


@piece("passport")
def passport():
    # 88 x 125 x 7 mm, lying closed, spine left
    N, G, PA = "#22305c", "#c9a857", "#e9e4d4"
    covers = [plate("bottom", 0, 0, .088, .125, 0, .0018, N, r=.006), plate("top", 0, 0, .088, .125, .0052, .007, N, r=.006),
              bx("spine", -.044, -.037, -.0625, .0625, 0, .007, N, round=.6)]
    pages = [bx("block", -.039, .0422, -.0607, .0607, .0016, .0054, PA), grp("leaves", [bx("gap", .0418, .05, -.07, .07, .0030, .0036, PA)], mode="seam", blend=.0005)]
    z = .0071
    emb = [torus("ring", [.003, .010, z], .019, .0011, G, axis="z")]
    for i in range(5):
        a = 90+i*72
        emb.append(poly(f"point{i}", [(.003+.0055*cs(a-72), .01+.0055*sn(a-72))if False else (.003+.0058*cs(a-55), .01+.0058*sn(a-55)), (.003+.014*cs(a), .01+.014*sn(a)), (.003+.0058*cs(a+55), .01+.0058*sn(a+55))][::1], .0064, .0076, G))
    emb.append(cyl("heart", [.003, .010, .007], .0065, .0012, G, axis="z"))
    for i in range(9):
        for s in (1, -1):
            a = 270+s*(14+i*14)
            emb.append(ball(f"leaf{i}_{s}", [.003+.025*cs(a), .010+.025*sn(a), .007], [.0042, .0042, .0016], G))
    emb += [line("l1", -.019, .025, -.029, .007, G, .0028), line("l2", -.011, .017, -.038, .007, G, .002), line("h", -.014, .020, .045, .007, G, .0032)]
    return "Passport: navy cover with a gold seal, pages at the edge", [layer("Leather", "leather", [flat("c", covers)]), layer("Paper", "paper", [flat("p", pages)]), layer("Paper_gold", "paper", [flat("g", emb)], finish="gilded", rough=.35, metal=.6)], {"mount": "surface"}


@piece("id_card")
def id_card():
    # 86 x 54 mm, 1.5 mm thick
    W, BL, PB, SIL, K = "#eef0f3", "#2c5d9c", "#c3d6e8", "#6f8fb4", "#2c2f36"
    card = plate("card", 0, 0, .0856, .054, 0, .0014, W, r=.004)
    stripe = bx("stripe", -.0428, .0428, .013, .022, .001, .0017, BL)
    photo = [bx("panel", -.0375, -.0135, -.019, .0095, .001, .0017, PB, round=.0)]
    man = [cyl("head", [-.0255, .0005, .0016], .0052, .0007, SIL, axis="z"),
           grp("body", [cyl("sh", [-.0255, -.019, .0016], .0095, .0007, SIL, axis="z"), bx("cut", -.05, 0, -.04, -.019, -.01, .01, SIL, mode="sub")])]
    holo = [plate("holo", .0285, -.0015, .019, .022, .001, .0016, "#cfe0ee", r=.002)]
    bars = [bx(f"b{i}", x, x+w, -.023, -.0155, .001, .0017, K) for i, (x, w) in enumerate(((-.008, .0014), (-.0054, .0007), (-.0036, .0022), (-.0002, .0007), (.0017, .0007), (.0036, .0018), (.0065, .0007), (.0084, .0022), (.0118, .0009), (.014, .0016), (.0175, .0007), (.0196, .0022), (.023, .0007), (.0249, .0016), (.028, .0007), (.030, .002), (.0334, .0012), (.036, .0016)))]
    ink = [line("n1", -.0065, .016, .006, .0014, "#8b93a0", .0018, .0006), line("n2", -.0065, .011, .0000, .0014, "#8b93a0", .0018, .0006), line("n3", -.0065, .014, -.006, .0014, "#8b93a0", .0018, .0006)]
    return "Identity card: blue stripe, silhouette photo, barcode", [layer("Plastic", "plastic", [flat("c", [card, *holo, *photo])]), layer("Plastic_blue", "plastic", [flat("s", [stripe, *man])]), layer("Plastic_print", "plastic", [flat("p", bars+ink)])], {"mount": "surface"}


@piece("credit_card")
def credit_card():
    # 86 x 54 mm, 1.5 mm thick, chip left
    G, C, K = "#c9a85a", "#e2d9bd", "#6e6446"
    card = plate("card", 0, 0, .0856, .054, 0, .0015, G, r=.004)
    chip = grp("chip", [plate("pad", -.026, .003, .013, .0105, .001, .0020, C, r=.0022),
                        grp("cuts", [bx("v", -.0288, -.0282, -.01, .02, .0016, .003, K), bx("v2", -.0238, -.0232, -.01, .02, .0016, .003, K),
                                     bx("h", -.04, -.028, .0027, .0033, .0016, .003, K), bx("h2", -.024, -.012, .0027, .0033, .0016, .003, K)], mode="sub")])
    under = bx("under", -.031, -.021, -.001, .007, .001, .0016, K)
    return "Gold payment card with a chip", [layer("Plastic", "plastic", [flat("c", [card])], rough=.3, metal=.55), layer("Gold_chip", "gold", [flat("k", [under, chip])])], {"mount": "surface"}


@piece("receipt")
def receipt():
    # till roll 8 cm wide, 6 cm across, the printed tail runs forward and curls up
    W, W2, K = "#f4f3ee", "#dddbd3", "#55555a"
    R, zc = .031, -.055
    roll = [grp("roll", [cyl("o", [0, R, zc], R, .080, W, axis="x", round=.06), cyl("bore", [0, R, zc], .012, .2, W2, axis="x", mode="sub")]),
            grp("core", [cyl("o", [0, R, zc], .0135, .082, W2, axis="x"), cyl("i", [0, R, zc], .0095, .2, W2, axis="x", mode="sub")]),
            grp("wrap", [torus("g", [s*.040, R, zc], .022, .0009, W2, axis="x") for s in (1, -1)], mode="sub")]
    path = [(zc, 2*R-.0012), (-.033, .0605), (-.017, .052), (-.006, .039), (.003, .023), (.014, .010), (.028, .003), (.050, .0014), (.078, .0014), (.096, .0016), (.109, .006), (.116, .015), (.114, .025), (.106, .029)]
    tail, ink = [], []
    for i, ((z0, y0), (z1, y1)) in enumerate(zip(path, path[1:])):
        L = math.dist((z0, y0), (z1, y1)); a = math.degrees(math.atan2(-(y1-y0), z1-z0))
        tail.append(box(f"s{i}", [0, (y0+y1)/2, (z0+z1)/2], [.078, .0026, L+.0016], W, rotate=[a, 0, 0], round=.3))
        if 1 <= i <= 8:
            ny, nz = (z1-z0)/L, -(y1-y0)/L
            for j, f in enumerate((.3, .8)) if L > .02 else ((0, .5),):
                y, z = y0+(y1-y0)*f+ny*.0013, z0+(z1-z0)*f+nz*.0013
                for k, (x, w) in enumerate(((-.014, .034-.006*((i+j) % 3)), (.025, .012))):
                    ink.append(box(f"t{i}_{j}_{k}", [x, y, z], [w, .001, .0024], K, rotate=[a, 0, 0]))
    return "Till receipt curling off its paper roll", [layer("Paper", "paper", roll+tail), layer("Paper_print", "paper", ink)], {"mount": "surface", "setting": ["shop"]}


@piece("wastebasket")
def wastebasket():
    # wire mesh bin 30 cm high, 26 cm across the top, 20 cm at the foot
    M, D, R = "#8b9096", "#767b81", "#b4b9bf"
    r = lambda y: .100+(y/.30)*.030
    wall = [lathe("o", [0, 0, 0], [[r(.0), 0], [r(.3), .30]], M), lathe("i", [0, 0, 0], [[r(.008)-.004, .008], [r(.31)-.004, .31]], M, mode="sub")]
    N, turn, ys = 30, 16, (.032, .092, .152, .212, .272)
    holes = []
    for i in range(N):
        for s in (1, -1):
            pts = []
            for k, y in enumerate(ys):
                a = i*360/N + s*turn*(k-2); rr = r(y)-.002
                pts.append([rr*cs(a), y, rr*sn(a)])
            holes.append(bent(f"h{i}_{s}", pts, .0049, D, f=.001, seg=1))
    mesh = grp("mesh", wall+[grp("holes", holes, mode="sub")])
    bands = [torus("rim", [0, .299, 0], r(.30)-.001, .0065, R), lathe("foot", [0, 0, 0], [[r(0)+.001, 0], [r(.028)+.0015, .028]], R),
             ]
    foot = [grp("base", [bands[1], lathe("in", [0, 0, 0], [[r(0)-.006, .008], [r(.04)-.006, .04]], D, mode="sub")])]
    return "Wire mesh wastebasket with a rolled rim and solid foot", [layer("Steel", "steel", [mesh, bands[0], *foot], finish="painted")], {"setting": ["office", "home"]}


@piece("paper_shredder")
def paper_shredder():
    # desk side shredder 38 cm high, 30 x 20 cm, empty bin
    K, K2, G, S_ = "#393d44", "#656a73", "#8e969c", "#c3c8ce"
    bin_ = grp("bin", [bx("o", -.138, .138, 0, .29, -.088, .088, G, round=.12), bx("i", -.133, .133, .006, .35, -.083, .083, G, mode="sub", round=.1),
                       bx("view", -.095, .095, .045, .262, .06, .12, G, mode="sub", round=.12)])
    frame = grp("frame", [bx("o", -.104, .104, .036, .271, .084, .091, K2, round=.12), bx("i", -.095, .095, .045, .262, 0, .2, K2, mode="sub", round=.12)])
    head = grp("head", [bx("body", -.152, .152, .285, .380, -.102, .102, K, round=.18),
                        bx("slot", -.115, .115, .355, .40, -.020, -.008, K, mode="sub"),
                        bx("parting", -.2, .2, .318, .322, .096, .12, K, mode="sub", mirror="z"),
                        bx("grip", .148, .2, .332, .352, -.04, .04, K, mode="sub", mirror="x", round=.3)])
    trim = [grp("lips", [bx("plate", -.124, .124, .377, .3815, -.030, .002, K2, round=.3), bx("gap", -.114, .114, .3, .4, -.019, -.009, K2, mode="sub")]),
            bx("switch", .075, .112, .377, .385, .045, .068, K2, round=.3), bx("lamp1", -.06, -.05, .378, .3815, .05, .06, S_), bx("lamp2", -.035, -.025, .378, .3815, .05, .06, S_),
            bx("window", -.07, .07, .340, .358, .1005, .1035, K2, round=.25)]
    comb = [cyl("drum", [0, .274, -.012], .011, .268, S_, axis="x"), cyl("drum2", [0, .274, .012], .011, .268, S_, axis="x"),
            bx("hanger", -.012, .012, .274, .3, -.014, .014, S_),
            grp("teeth", [cyl("d", [0, 0, 0], .019, .005, S_, axis="x")], at=[0, .268, .012], repeat=lin(17, 1, 1, .013)),
            grp("teeth2", [cyl("d", [0, 0, 0], .019, .005, S_, axis="x")], at=[.0065, .268, -.012], repeat=lin(17, 1, 1, .013))]
    return "Paper shredder: black cutting head with a feed slot on a see-through bin", [layer("Plastic", "plastic", [head]+trim), layer("Plastic_frame", "plastic", [frame]), layer("Clear_glass_bin", "clear_glass", [bin_], rough=.2), layer("Steel", "steel", comb)], {"setting": ["office"], "parts": {"head": part(["Plastic", "Steel"], "loose")}}


@piece("gavel")
def gavel():
    # sound block 12 cm, mallet head 11 cm, handle 22 cm
    W, W2, B = "#a3542b", "#944a25", "#d8b25a"
    bx0 = -.05
    block = [lathe("block", [bx0, 0, 0], [[.058, 0], [.062, .004], [.062, .014], [.057, .019], [.054, .022], [.054, .031], [.049, .035]], W)]
    half = [[.022, -.056], [.027, -.052], [.027, -.043], [.021, -.038], [.021, -.033], [.029, -.028], [.029, -.018], [.026, -.014], [.026, .014], [.029, .018], [.029, .028], [.021, .033], [.021, .038], [.027, .043], [.027, .052], [.022, .056]]
    head = lathe("head", [0, 0, 0], half, W)
    handle = grp("handle", [lathe("h", [0, 0, 0], [[.011, .018], [.012, .032], [.0085, .05], [.0075, .08], [.0095, .15], [.011, .185], [.0075, .192], [.0115, .202], [.0105, .212], [.005, .216]], W2)], rotate=[0, 0, -90])
    tilt = -13; c = [bx0+.002, .035+.056*cs(13)+.022*sn(13)-.001, 0]
    wood = [grp("mallet", [head, handle], at=c, rotate=[0, 0, tilt])]
    band = [grp("band", [grp("ring", [cyl("o", [0, 0, 0], .0285, .026, B, round=.08), cyl("i", [0, 0, 0], .024, .1, B, mode="sub")])], at=c, rotate=[0, 0, tilt])]
    return "Judge's gavel resting its head on a round sound block", [layer("Wood", "lumber", block, finish="varnished"), layer("Wood_gavel", "lumber", wood, finish="varnished"), layer("Brass_gavel", "brass", band)], {"mount": "surface", "setting": ["office"], "parts": {"gavel": part(["Wood_gavel", "Brass_gavel"], "loose")}}


run(__file__)
