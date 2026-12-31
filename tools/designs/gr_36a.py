"""Grow sheet 36, rows 1 and 2: stage piano, bongos, jaw harp and thirteen toys."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_33a import whites, blacks
OUT.clear()

RED, BLUE, YEL, GRN, ORG, WHT = "#d9372c", "#2b73c8", "#f2c21f", "#46a446", "#ee7a20", "#f1efe8"
def S_(n, at, size, c, **k): return S("cylinder", n, at, size, c, **k)   # elliptical cylinder
def tenth(n, shapes):
    """Shapes written 10 times large, brought to real size; fine() then builds them large again, as splines need."""
    return fine(n, up(shapes, .1), 10)
def flat(n, pts, y0, y1, c, soft=0, **k):
    """Plate lying flat: corner points (x, z) seen from above, from y0 to y1."""
    p = [(x, -z) for x, z in pts]
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1])) < 0: p = p[::-1]
    return grp(n, [poly("p", p, y0, y1, c, soft=soft)], rotate=[-90, 0, 0], **k)
def side(n, pts, x0, x1, c, soft=0, **k):
    """Plate seen from the side: corner points (z, y), from x0 to x1."""
    p = [(-z, y) for z, y in pts]
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1])) < 0: p = p[::-1]
    return grp(n, [poly("p", p, x0, x1, c, soft=soft)], rotate=[0, 90, 0], **k)
def front(n, pts, z0, z1, c, soft=0, **k):
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])) < 0: pts = pts[::-1]
    return poly(n, pts, z0, z1, c, soft=soft, **k)


@piece("music_stage_piano")
def music_stage_piano():
    # 61 keys, 1.04 m wide, 34 cm deep, keys at .80 m on a single X stand
    B, B2, IV, K, ST = "#3b3c42", "#5a5c64", "#f2eee2", "#222228", "#34353b"
    y = .745
    body = [bx("pan", -.52, .52, y, y+.05, -.17, .17, B, round=.12),
            bx("back", -.52, .52, y+.03, y+.095, -.17, -.025, B, round=.12),
            bx("cheek", .435, .52, y+.03, y+.092, -.04, .17, B, round=.2, mirror="x")]
    panel = [bx("strip", -.40, .40, y+.092, y+.099, -.14, -.05, B2, round=.2),
             bx("screen", -.07, .09, y+.096, y+.103, -.125, -.068, "#7fa8a4", round=.2),
             cyl("knob", [-.34, y+.108, -.095], .016, .022, "#c9ccd1", round=.25, repeat=lin(3, 1, 1, .055, 0, 0)),
             bx("btn", .14, .165, y+.097, y+.106, -.11, -.085, "#d8d5cc", round=.3, repeat=lin(1, 1, 1, 0, 0, 0))]
    panel[-1] = grp("btns", [bx("btn", -.012, .012, y+.096, y+.107, -.112, -.082, "#d8d5cc", round=.3)], at=[.25, 0, 0], repeat=lin(6, 1, 1, .038, 0, 0))
    keys = [whites(-.432, 36, .024, y+.045, y+.068, -.028, .162, IV), blacks(-.432, 36, .024, y+.066, y+.086, -.028, .085, K)]
    stand = []
    for s, z in ((1, .085), (-1, -.085)):
        stand.append(rod(f"leg{s}", (-.33*s, .028, z), (.29*s, y+.004, z), .016, ST, round_=1))
    for x in (-.33, .33): stand.append(rod(f"foot{x}", (x, .022, -.22), (x, .022, .22), .02, ST, round_=1))
    for x in (-.29, .29): stand.append(rod(f"arm{x}", (x, y-.008, -.15), (x, y-.008, .14), .016, ST, round_=1))
    stand += [rod("bolt", (-.01, .387, -.095), (-.01, .387, .095), .014, "#8d9096"),
              cyl("cap", [.33, .022, .22], .025, .045, K, axis="z", round=.3, mirror="xz")]
    return "Stage piano 1.04 m: 61 keys, control panel with screen and knobs, black X stand with floor bars", [
        layer("Plastic", "plastic", body+panel, hollow=True),
        layer("Plastic_keys", "plastic", keys, rough=.25),
        layer("Steel", "steel", stand, finish="painted", hollow=True)], {"is": "digital_piano", "aka": ["digital piano", "stage piano", "keyboard"]}


@piece("bongos_on_stand")
def bongos_on_stand():
    # heads 23 and 19 cm on a chrome stand, rims at .86 m
    W, SK, CH, BK = "#e0ad6a", "#eadfc4", "#b9bdc3", "#2c2c30"
    drums, skins, metal = [], [], []
    for x, R, i in ((-.138, .125, 0), (.130, .107, 1)):
        top = .70
        drums.append(shell(f"shell{i}", [[R*.74, 0], [R*.90, .06], [R*.99, .13], [R*.96, .185]], .012, W, at=(x, top-.19, 0), floor=-.01))
        skins.append(lathe(f"skin{i}", [x, top-.012, 0], [[R*.97, 0], [R*1.01, .008], [R*.93, .016], [.01, .019]], SK))
        metal += [ring(f"rim{i}", top-.018, top+.004, R+.012, R*.93, CH, at=[x, 0, 0]),
                  ring(f"low{i}", top-.165, top-.148, R*.99+.006, R*.90, CH, at=[x, 0, 0]),
                  grp(f"rods{i}", [cyl("rod", [0, top-.10, 0], .0055, .18, CH), cyl("nut", [0, top-.188, 0], .0095, .016, CH)], at=[x, 0, 0], repeat=rad(5, R+.008))]
    block = [bx("bridge", -.06, .05, .565, .62, -.035, .035, "#a8743c", round=.2)]
    metal += [bx("clamp", -.04, .03, .53, .575, -.028, .028, CH, round=.2), cyl("post", [-.005, .41, 0], .017, .26, CH),
              cyl("tube", [-.005, .25, 0], .025, .20, CH), cyl("collar", [-.005, .35, 0], .033, .04, CH, round=.25),
              cyl("lower", [-.005, .15, 0], .032, .03, CH, round=.25), cyl("wing", [.035, .35, 0], .009, .055, CH, axis="x")]
    feet = []
    for a in (90, 210, 330):
        dx, dz = cs(a), sn(a)
        metal += [rod(f"leg{a}", (-.005, .28, 0), (-.005+.27*dx, .022, .27*dz), .014, CH),
                  rod(f"brace{a}", (-.005, .155, 0), (-.005+.14*dx, .147, .14*dz), .0095, CH)]
        feet.append(rod(f"foot{a}", (-.005+.253*dx, .039, .253*dz), (-.005+.282*dx, .019, .282*dz), .02, BK, round_=1))
    return "Bongos on a stand: two wooden drums with skin heads, chrome rims and tension rods, joined by a block, on a braced tripod", [
        layer("Wood", "wood", drums+block, finish="varnished", hollow=True),
        layer("Leather_heads", "leather", skins),
        layer("Steel", "stainless_steel", metal, hollow=True),
        layer("Rubber", "rubber", feet)], {"is": "bongo_drums", "aka": ["bongos", "bongo"]}


@piece("jaw_harp")
def jaw_harp():
    # 9 cm long steel frame: round bow and two straight arms, the tongue between them with its hooked end
    ST, TG = "#a9adb3", "#d4d7db"
    y, r = .0034, .0032
    pts = [(-.048, y, .0062), (-.008, y, .0085)]
    cx, R = .024, .021
    for a in (148, 110, 70, 35, 0, -35, -70, -110, -148): pts.append((cx+R*cs(a), y, R*sn(a)))
    pts += [(-.008, y, -.0085), (-.048, y, -.0062)]
    frame = [bent("frame", pts, r, ST, f=.008, seg=3)]
    tongue = [bx("tongue", -.047, cx+R+.001, y-.0014, y+.0016, -.0022, .0022, TG),
              bent("hook", [(-.044, y, 0), (-.052, y, 0), (-.053, y+.011, 0), (-.049, y+.013, 0)], .0017, TG, f=.003)]
    return "Jaw harp 10 cm: steel bow and two arms, flat tongue with a curled trigger", [
        layer("Steel", "steel", frame), layer("Stainless_steel", "stainless_steel", tongue)], {"mount": "surface"}


def brick(n, x, y, z, c, turn=0):
    w, h = .0318, .0192
    g = [bx("body", -w/2, w/2, 0, h, -w/2, w/2, c, round=.07),
         bx("hollow", -w/2+.0035, w/2-.0035, -.004, h-.0035, -w/2+.0035, w/2-.0035, c, mode="sub"),
         grp("studs", [cyl("stud", [0, h+.0022, 0], .0049, .0052, c, round=.2)], repeat=lin(2, 1, 2, .016, 0, .016))]
    if y > 0:  # seats on the studs below: a filled foot keeps the stack one piece
        g.append(grp("cores", [cyl("core", [0, .008, 0], .0052, h-.006, c)], repeat=lin(2, 1, 2, .016, 0, .016)))
    return grp(f"brick{n}", g, at=P(x, y, z), rotate=[0, turn, 0])


@piece("toy_building_bricks")
def toy_building_bricks():
    # a handful of 3.2 cm bricks: a tower of five, lower stacks beside it, single bricks in front
    W, H = .0318, .0192
    stacks = [(0, -W, [GRN, BLUE, RED, "#a6c832", RED]), (-W, 0, [GRN, YEL, BLUE]), (W, 0, [BLUE, GRN]), (0, 0, [YEL])]
    out, n = [], 0
    for x, z, cols in stacks:
        for k, c in enumerate(cols):
            if (x, z) == (0, 0): continue
            out.append(brick(n, x, k*H, z, c)); n += 1
    out += [brick(20, 0, 0, 0, BLUE), brick(21, .006, 0, W-.0005, YEL), brick(22, -2*W+.0005, 0, .006, RED)]
    return "Building bricks: studded bricks 3 cm in red, yellow, green and blue, stacked in a small cluster", [
        layer("Plastic", "plastic", out, rough=.25)], {"mount": "surface"}


def relief(kind, c):
    """A simple picture 3 cm wide in the xy plane, standing at z 0..1."""
    z0, z1 = -.0015, .0015
    if kind == "star":
        pts = [(.0155*cs(90+i*36) if i % 2 == 0 else .0068*cs(90+i*36), .0155*sn(90+i*36) if i % 2 == 0 else .0068*sn(90+i*36)) for i in range(10)]
        return [front(f"ray{i}", [(0, 0), pts[(2*i-1) % 10], pts[2*i], pts[(2*i+1) % 10]], z0, z1, c) for i in range(5)]
    if kind == "tree":
        return [front("low", [(-.013, -.007), (.013, -.007), (0, .007)], z0, z1, c), front("top", [(-.010, .001), (.010, .001), (0, .015)], z0, z1, c),
                bx("trunk", -.003, .003, -.015, -.006, z0, z1, "#7a4a25")]
    if kind == "boat":
        return [front("hull", [(-.015, -.005), (-.008, -.012), (.008, -.012), (.015, -.005)], z0, z1, c), bx("mast", -.001, .0012, -.006, .014, z0, z1, "#7a4a25"),
                front("sail", [(.002, -.002), (.012, -.002), (.002, .014)], z0, z1, BLUE), front("jib", [(-.002, -.002), (-.010, -.002), (-.002, .010)], z0, z1, c)]
    if kind == "sun":
        return [cyl("disc", [0, 0, 0], .0075, .003, c, axis="z"), grp("rays", [ball("ray", [0, 0, 0], [.0045, .0045, .0032], c)], repeat=rad(8, .0125, "z"))]
    if kind == "flower":
        return [grp("petals", [cyl("petal", [0, 0, 0], .0058, .0028, c, axis="z")], repeat=rad(5, .0085, "z")), cyl("eye", [0, 0, .0004], .0045, .0034, YEL, axis="z")]
    return [front("roof", [(-.014, .001), (.014, .001), (0, .014)], z0, z1, c), bx("walls", -.010, .010, -.013, .002, z0, z1, BLUE), bx("door", -.003, .003, -.013, -.004, z0, z1+.0003, "#f4e2b6")]


@piece("toy_blocks")
def toy_blocks():
    # wooden blocks 4.5 cm, three, two and one; a framed picture on the sides
    W, IN, E = "#d8ac72", "#ecd09a", .045
    cols = [("tree", "#3f8f45"), ("star", "#e8a31c"), ("boat", RED), ("flower", RED), ("house", RED), ("sun", "#e8871c")]
    wood = []
    def block(i, x, y, z, turn):
        a, b = cols[i % 6], cols[(i+2) % 6]
        cube = grp("cube", [bx("body", -E/2, E/2, 0, E, -E/2, E/2, W, round=.1),
                            bx("panelf", -.017, .017, .0055, E-.0055, E/2-.0018, E/2+.01, IN, mode="sub"),
                            bx("panels", E/2-.0018, E/2+.01, .0055, E-.0055, -.017, .017, IN, mode="sub"),
                            bx("panelt", -.017, .017, E-.0018, E+.01, -.017, .017, IN, mode="sub")])
        kids = [cube, grp("picf", relief(a[0], a[1]), at=[0, E/2, E/2-.0012]),
                grp("pics", relief(b[0], b[1]), at=[E/2-.0012, E/2, 0], rotate=[0, 90, 0]),
                grp("pict", relief(cols[(i+4) % 6][0], cols[(i+4) % 6][1]), at=[0, E-.0012, 0], rotate=[-90, 0, 0])]
        wood.append(grp(f"block{i}", kids, at=P(x, y, z), rotate=[0, turn, 0]))
    for i, (x, y, z, t) in enumerate([(-.047, 0, 0, 7), (0, 0, .004, -6), (.047, 0, -.002, 5), (-.024, E, 0, -8), (.024, E, -.002, 9), (.001, 2*E, 0, -12)]):
        block(i, x, y, z, t)
    return "Wooden toy blocks 4.5 cm: six cubes with framed pictures, stacked three, two, one", [layer("Wood", "lumber", wood, finish="painted")], {"mount": "surface", "is": "toy_block", "aka": ["alphabet blocks", "wooden blocks", "building blocks"]}


@piece("toy_soldier")
def toy_soldier():
    # 8 cm green plastic figure aiming a rifle to +x, on its little base; written 10 times large
    G, G2, G3 = "#63a457", "#528c47", "#70b264"
    def limb(n, pts, c=G, b=.012): return spl(n, pts, c, blend=b)
    base = [S_("base", [-.02, .018, 0], [.50, .036, .30], G2, round=.4), S_("lobe", [.13, .018, .04], [.24, .036, .24], G2, round=.4, blend=.04)]
    legs = [limb("legb", [[-.055, .36, -.02, .052], [-.115, .23, -.04, .04], [-.165, .09, -.05, .03]]),
            limb("legf", [[.035, .36, .02, .052], [.085, .23, .045, .042], [.115, .09, .06, .03]]),
            bx("bootb", -.215, -.115, .03, .10, -.085, .01, G2, round=.45), bx("bootf", .08, .195, .03, .10, .02, .11, G2, round=.45)]
    body = [limb("torso", [[-.015, .34, 0, .07], [-.01, .45, 0, .068], [.012, .54, 0, .085], [.025, .60, 0, .048]], G, .02),
            S_("belt", [-.012, .385, 0], [.155, .032, .14], G2, round=.3),
            bx("pouch", -.075, -.02, .345, .405, .045, .09, G2, round=.3), bx("pouch2", .02, .065, .35, .405, .045, .085, G2, round=.3),
            limb("neck", [[.028, .59, 0, .032], [.04, .65, 0, .03]]),
            ball("face", [.05, .675, .004], [.095, .11, .09], G3, blend=.012),
            ball("nose", [.098, .668, .006], [.028, .028, .026], G3, blend=.01),
            lathe("helmet", [.044, .698, 0], [[.070, 0], [.064, .012], [.060, .045], [.040, .072], [.006, .082]], G2),
            limb("armf", [[.035, .565, .065, .036], [.15, .49, .085, .027], [.27, .572, .035, .022]]),
            limb("armb", [[-.01, .565, -.065, .036], [-.035, .47, -.10, .03], [.11, .55, -.022, .022]]),
            ball("handf", [.272, .583, .022], [.05, .045, .055], G3), ball("handb", [.115, .56, -.01], [.05, .05, .045], G3)]
    rifle = [side("stock", [(-.02, .59), (.02, .59), (.02, .642), (-.02, .642)], .02, .15, G2),
             front("butt", [(.015, .555), (.095, .585), (.095, .640), (.015, .628)], -.018, .022, G2),
             bx("receiver", .09, .27, .588, .642, -.018, .022, G2, round=.2), bx("fore", .25, .36, .598, .632, -.016, .022, G2, round=.3),
             rod("barrel", (.35, .618, .003), (.50, .618, .003), .012, G2), bx("sight", .47, .488, .618, .655, -.007, .013, G2),
             bx("mag", .17, .205, .535, .60, -.012, .016, G2, round=.2), rod("scope", (.13, .668, .002), (.24, .668, .002), .017, G2, round_=1),
             bx("mount", .165, .195, .635, .662, -.008, .012, G2)]
    return "Toy soldier 8 cm: green plastic figure in helmet and webbing, aiming a rifle, on a flat base", [
        layer("Plastic", "plastic", [tenth("figure", base+legs+body+rifle)])], {"mount": "surface", "depicts": "soldier", "aka": ["army man", "army men"], "sockets": {"head": {"takes": "head", "at": [.0044, .070, 0], "size": .0095}}}


def wheel(n, x, y, z, R, w, hub, tyre="#2f2f33", tread=True):
    """Wheel on an axle along x; x is the middle of the tyre. Returns (tyre, hub)."""
    s = 1 if x > 0 else -1
    t = [lathe("tyre", [0, 0, 0], [[R*.80, -w/2], [R*.95, -w*.42], [R, -w*.22], [R, w*.22], [R*.95, w*.42], [R*.80, w/2]], tyre, axis="x"),
         cyl("bore", [0, 0, 0], R*.60, w*3, tyre, axis="x", mode="sub")]
    if tread: t.append(grp("treads", [bx("tread", -w*.6, w*.6, -R*.055, R*.055, -R*.055, R*.055, tyre, mode="sub")], repeat=rad(14, R, "x")))
    h = [cyl("disc", [0, 0, 0], R*.63, w*.55, hub, axis="x", round=.15), cyl("cap", [s*w*.36, 0, 0], R*.24, w*.35, hub, axis="x", round=.4)]
    return grp(f"{n}_t", t, at=P(x, y, z)), grp(f"{n}_h", h, at=P(x, y, z))


@piece("toy_truck")
def toy_truck():
    # tip truck 26 cm long, 17 cm high, cab to +z
    R, Y, GY, DK = RED, YEL, "#a9adb2", "#3b4650"
    r = .037
    cab = [side("body", [(.032, .048), (.118, .048), (.118, .092), (.088, .098), (.074, .152), (.032, .152)], -.053, .053, R, soft=.004),
           bx("roof", -.057, .057, .145, .162, .026, .082, R, round=.35),
           bx("hood", -.043, .043, .06, .102, .08, .122, R, round=.4, blend=.006),
           bx("win", -.038, .038, .108, .138, .055, .14, DK, mode="sub", round=.15),
           bx("sidewin", -.07, .07, .106, .138, .040, .066, DK, mode="sub", round=.2),
           bx("pane", -.047, .047, .106, .14, .036, .070, DK)]
    fenders = [bx("fender", .046, .071, .070, .084, .052, .122, R, round=.45, mirror="x")]
    grey = [bx("chassis", -.033, .033, .038, .062, -.11, .11, GY, round=.2), bx("bumper", -.062, .062, .030, .056, .112, .136, GY, round=.35),
            bx("grille", -.030, .030, .056, .096, .118, .127, GY, round=.15),
            grp("bars", [bx("bar", -.0028, .0028, .062, .090, .124, .130, "#6d7177")], repeat=lin(5, 1, 1, .011, 0, 0)),
            ball("lamp", [.043, .045, .134], [.016, .016, .01], "#f6edc0", mirror="x"),
            bx("pivot", -.025, .025, .058, .074, -.105, -.075, GY, round=.2), bx("rest", -.025, .025, .058, .074, -.01, .02, GY, round=.2)]
    bed = [grp("tub", [side("out", [(-.135, .100), (-.10, .072), (.020, .072), (.022, .150), (-.135, .150)], -.067, .067, Y, soft=.003),
                       side("in", [(-.150, .108), (-.096, .081), (.011, .081), (.013, .19), (-.150, .19)], -.058, .058, Y, mode="sub")]),
           bx("lip", .057, .075, .143, .156, -.140, .028, Y, round=.4, mirror="x"),
           bx("headboard", -.075, .075, .143, .156, .012, .028, Y, round=.4),
           bx("canopy", -.066, .066, .150, .166, .010, .060, Y, round=.35),
           grp("ribs", [bx("rib", .064, .071, .082, .146, -.005, .005, Y, round=.3, mirror="x")], at=[0, 0, -.055], repeat=lin(1, 1, 4, 0, 0, .030))]
    layers, parts = [], {}
    for zi, (z, nm) in enumerate(((.083, "front"), (-.075, "rear"))):
        ws = [wheel(f"w{s}", s*.066, r, z, r, .030, YEL) for s in (1, -1)]
        layers += [layer(f"Rubber_{nm}", "plastic", [ws[0][0], ws[1][0]], rough=.6),
                   layer(f"Plastic_hub_{nm}", "plastic", [ws[0][1], ws[1][1], cyl("axle", [0, r, z], .006, .13, "#8d9196", axis="x")])]
        parts[f"axle_{nm}"] = part([f"Rubber_{nm}", f"Plastic_hub_{nm}"], "spin", [0, r, z], [1, 0, 0])
    parts["bed"] = part(["Plastic_bed"], "hinge", [0, .075, -.095], [1, 0, 0])
    return "Toy tip truck 26 cm: red cab with windows and grey grille, yellow ribbed tipping bed, four fat wheels", [
        layer("Plastic", "plastic", cab+fenders, hollow=True), layer("Plastic_chassis", "plastic", grey),
        layer("Plastic_bed", "plastic", bed, hollow=True), *layers], {"parts": parts, "mount": "surface", "depicts": "truck", "aka": ["dump truck", "toy lorry"]}


@piece("toy_airplane")
def toy_airplane():
    # 23 cm long, 26 cm span, nose to +z
    W, B, LB, GY = WHT, BLUE, "#6db4ea", "#b9bdc4"
    prof = [[.008, -.115], [.020, -.085], [.034, -.04], [.043, .01], [.043, .055], [.036, .085], [.024, .098]]
    Y = .070
    white = [lathe("fus", [0, Y, 0], prof, W, axis="z"),
             side("fin", [(-.116, .07), (-.062, .08), (-.09, .158), (-.104, .164), (-.116, .155)], -.007, .007, W, soft=.004)]
    white += [ball("port", [s*.0405, .080, z], [.012, .022, .02], LB) for s in (1, -1) for z in (.006, -.022)]
    belly = [grp("belly", [lathe("skin", [0, Y, 0], [[r+.0012, h] for r, h in prof], B, axis="z"), bx("keep", -.07, .07, 0, Y-.008, -.13, .12, B, mode="intersect")]),
             lathe("cowl", [0, Y, .084], [[.0375, 0], [.036, .01], [.028, .021], [.018, .025]], B, axis="z")]
    glass = [ball("cockpit", [0, .098, .050], [.058, .036, .060], LB)]
    wing = [flat("wing", [(.02, .048), (.128, .012), (.130, -.014), (.02, -.020)], .050, .063, B, soft=.005, mirror="x"),
            flat("tail", [(.006, -.072), (.064, -.094), (.064, -.112), (.006, -.112)], .068, .079, B, soft=.004, mirror="x"),
            ball("pod", [.066, .046, .016], [.028, .028, .058], B, mirror="x")]
    prop = [lathe("spin", [0, Y, .108], [[.014, 0], [.013, .010], [.008, .020], [.002, .025]], W, axis="z"),
            grp("blades", [ball("blade", [0, .030, 0], [.019, .056, .006], GY)], at=[0, Y, .114], repeat=rad(3, 0, "z"))]
    prop[1] = grp("blades", [grp(f"b{a}", [ball("blade", [0, .030, 0], [.019, .058, .007], GY)], rotate=[0, 0, a]) for a in (20, 140, 260)], at=[0, Y, .113])
    gear = [rod("strut", (.02, .045, .048), (.043, .018, .048), .0065, B, round_=1, mirror="x"),
            rod("tailstrut", (0, .06, -.085), (0, .010, -.092), .006, B, round_=1), ball("skid", [0, .010, -.092], [.014, .020, .020], B)]
    ws = [wheel(f"w{s}", s*.048, .019, .048, .019, .013, GY, tread=False) for s in (1, -1)]
    return "Toy airplane 23 cm: white and blue rounded body, cockpit and ports, wings with engine pods, three-blade propeller, wheels", [
        layer("Plastic", "plastic", white, hollow=True), layer("Plastic_blue", "plastic", belly+wing+gear, hollow=True),
        layer("Plastic_glass", "plastic", glass, rough=.15), layer("Plastic_prop", "plastic", prop),
        layer("Rubber", "plastic", [ws[0][0], ws[1][0]], rough=.6), layer("Plastic_hub", "plastic", [ws[0][1], ws[1][1], cyl("axle", [0, .019, .048], .0045, .096, "#8d9196", axis="x")])], {
        "mount": "surface", "depicts": "airplane", "aka": ["toy plane"],
        "parts": {"propeller": part(["Plastic_prop"], "spin", [0, Y, .113], [0, 0, 1]), "axle": part(["Rubber", "Plastic_hub"], "spin", [0, .019, .048], [1, 0, 0])}}


@piece("toy_helicopter")
def toy_helicopter():
    # 25 cm long, 15 cm high, nose to +z
    Y, R, B, GL = YEL, RED, BLUE, "#4f8fd0"
    cabin = [ball("body", [0, .078, .030], [.082, .084, .128], Y), ball("roof", [0, .108, .014], [.056, .038, .07], Y, blend=.012)]
    nose = [grp("glass", [ball("g", [0, .081, .036], [.0835, .0835, .122], GL), bx("keep", -.06, .06, .074, .114, .052, .12, GL, mode="intersect"), bx("post", -.0035, .0035, .04, .14, .03, .14, GL, mode="sub")])]
    nose += [ball("sidewin", [.0385, .086, z], [.010, .030, .025], GL, mirror="x") for z in (.026, -.006)]
    red = [grp("belly", [ball("skin", [0, .078, .030], [.085, .087, .131], R), bx("keep", -.07, .07, 0, .064, -.08, .12, R, mode="intersect")]),
           lathe("boom", [0, .082, -.125], [[.008, 0], [.012, .035], [.022, .105]], R, axis="z"),
           side("fin", [(-.135, .076), (-.108, .084), (-.128, .140), (-.146, .142), (-.142, .11)], -.006, .006, R, soft=.003),
           cyl("mast", [0, .134, .016], .009, .030, R), ball("tailhub_base", [0, .110, -.132], [.016, .016, .016], R)]
    rotor = [cyl("hub", [0, .151, .016], .016, .012, R, round=.35), ball("knob", [0, .158, .016], [.014, .012, .014], R),
             grp("blades", [grp(f"b{a}", [bx("blade", .008, .128, -.003, .003, -.009, .009, Y, round=.4)], rotate=[0, a, 0]) for a in (20, 110, 200, 290)], at=[0, .150, .016])]
    tail = [cyl("thub", [.010, .112, -.132], .008, .016, B, axis="x", round=.3),
            grp("tblades", [grp(f"t{a}", [bx("blade", -.0028, .0028, 0, .034, -.0065, .0065, Y, round=.45)], rotate=[a, 0, 0]) for a in (15, 105, 195, 285)], at=[.015, .112, -.132])]
    skids = [bent("skid", [(.048, .023, .095), (.048, .0065, .072), (.048, .0065, -.028), (.048, .014, -.042)], .0065, B, f=.012, mirror="x"),
             rod("leg1", (.047, .008, .050), (.022, .048, .046), .0055, B, mirror="x"), rod("leg2", (.047, .008, -.006), (.022, .048, -.002), .0055, B, mirror="x")]
    return "Toy helicopter 25 cm: yellow cabin with blue windows, red belly, tail boom and fin, four-blade rotor, tail rotor, blue skids", [
        layer("Plastic", "plastic", cabin, hollow=True), layer("Plastic_glass", "plastic", nose, rough=.15, hollow=True),
        layer("Plastic_red", "plastic", red, hollow=True), layer("Plastic_skids", "plastic", skids),
        layer("Plastic_rotor", "plastic", rotor), layer("Plastic_tail_rotor", "plastic", tail)], {
        "mount": "surface", "depicts": "helicopter",
        "parts": {"rotor": part(["Plastic_rotor"], "spin", [0, .150, .016], [0, 1, 0]), "tail_rotor": part(["Plastic_tail_rotor"], "spin", [.012, .112, -.132], [1, 0, 0])}}


@piece("toy_boat")
def toy_boat():
    # bath boat 25 cm long, 13 cm high, bow to +z
    R, B, Y, DK = RED, BLUE, YEL, "#7a4a20"
    def oval(n, y0, y1, hx, hz, c, **k): return S_(n, [0, (y0+y1)/2, 0], [2*hx, y1-y0, 2*hz], c, **k)
    hull = [ball("keel", [0, .060, 0], [.112, .130, .258], R), bx("cut", -.08, .08, .006, .048, -.15, .15, R, mode="intersect")]
    rim = [grp("rim", [oval("o", .045, .066, .060, .130, B, round=.35), oval("i", .030, .09, .048, .118, B, mode="sub")]),
           grp("strake", [oval("o", .042, .050, .0605, .1305, B, round=.3), oval("i", .02, .09, .048, .118, B, mode="sub")])]
    deck = [oval("deck", .040, .052, .050, .121, Y)]
    cab = [grp("house", [bx("walls", -.031, .031, .048, .095, -.030, .048, Y, round=.12),
                         bx("winf", -.022, -.006, .064, .083, .040, .07, DK, mode="sub", round=.2), bx("winf2", .006, .022, .064, .083, .040, .07, DK, mode="sub", round=.2),
                         grp("wins", [bx("w", -.05, .05, .064, .083, -.008, .008, DK, mode="sub", round=.2)], at=[0, 0, .009], repeat=lin(1, 1, 2, 0, 0, .025))]),
           bx("dark", -.026, .026, .060, .087, -.025, .043, DK)]
    roof = [bx("roof", -.038, .038, .093, .106, -.038, .056, R, round=.3),
            cyl("funnel", [0, .120, -.008], .014, .036, R, round=.1), ring("cap", .134, .143, .0165, .007, R, at=[0, 0, -.008]),
            cyl("button", [.014, .108, .030], .009, .010, R, round=.3, mirror="x"),
            cyl("bollard", [.022, .058, .082], .0065, .018, R, round=.2, mirror="x"), ball("bollhead", [.022, .068, .082], [.017, .010, .017], R, mirror="x"),
            cyl("winch", [0, .060, -.075], .011, .044, B, axis="x", round=.2)]
    band = [ring("band", .114, .124, .0155, .012, Y, at=[0, 0, -.008])]
    return "Toy boat 25 cm: red hull with blue bulwark, yellow deck and wheelhouse with windows, red roof and funnel", [
        layer("Plastic", "plastic", [grp("hull", hull)], hollow=True), layer("Plastic_rim", "plastic", rim),
        layer("Plastic_deck", "plastic", deck+cab+band, hollow=True), layer("Plastic_red", "plastic", roof)], {"mount": "surface", "depicts": "boat", "aka": ["bath boat", "bath toy"]}


@piece("toy_dinosaur")
def toy_dinosaur():
    # plastic tyrant lizard 24 cm long, 14 cm high, head to +z; written 10 times large. Hip at y .70, snout at z 1.0, tail tip z -1.15
    C, D, BL, TH, MO = "#c4975a", "#6d7d50", "#e8cb93", "#f3ead2", "#a8483c"
    X = dict(mirror="x")
    body = [spl("tail", [[0, .62, -1.14, .016], [0, .57, -.80, .05], [0, .64, -.45, .125], [0, .72, -.10, .20]], C, blend=.05),
            spl("trunk", [[0, .72, -.16, .20], [0, .76, .08, .23], [0, .86, .27, .17]], C, blend=.08),
            spl("neck", [[0, .84, .24, .13], [0, 1.02, .36, .10], [0, 1.12, .48, .11]], C, blend=.07),
            ball("skull", [0, 1.16, .54], [.28, .26, .30], C, blend=.06),
            spl("snout", [[0, 1.18, .56, .12], [0, 1.175, .76, .085], [0, 1.155, .93, .065]], C, blend=.05),
            ball("brow", [.085, 1.255, .61], [.09, .065, .13], C, blend=.03, **X),
            spl("jaw", [[0, 1.04, .50, .075], [0, .955, .70, .055], [0, .93, .86, .038]], C, blend=.025),
            ball("mouth", [0, 1.063, .80], [.20, .085, .40], MO, mode="sub", blend=.012),
            ball("eyehole", [.135, 1.205, .64], [.05, .05, .06], C, mode="sub", blend=.01, **X),
            ball("nostril", [.043, 1.20, .975], [.030, .030, .030], D, mode="sub", **X)]
    legs = []
    for s, f in ((1, .13), (-1, -.10)):
        x = .165*s
        legs += [spl(f"thigh{s}", [[x*.75, .74, -.14, .16], [x, .61, -.10+f*.3, .14], [x*1.1, .44, -.02+f, .08]], C, blend=.045),
                 spl(f"shin{s}", [[x*1.1, .44, -.02+f, .08], [x*1.12, .27, -.12+f*.9, .058], [x*1.15, .16, -.15+f, .050]], C, blend=.02),
                 spl(f"foot{s}", [[x*1.15, .17, -.15+f, .050], [x*1.15, .058, -.075+f, .055]], C, blend=.02)]
        for j, dx in enumerate((-.075, 0, .075)):
            legs.append(spl(f"toe{s}{j}", [[x*1.15, .055, -.075+f, .042], [x*1.15+dx*.7, .04, .02+f, .032], [x*1.15+dx, .026, .085+f-abs(dx)*.3, .022]], C, blend=.012))
    claws = []
    for s, f in ((1, .13), (-1, -.10)):
        x = .165*s*1.15
        claws += [spl(f"claw{s}{j}", [[x+dx, .030, .085+f-abs(dx)*.3, .02], [x+dx*1.08, .012, .14+f-abs(dx)*.3, .007]], "#4a4032") for j, dx in enumerate((-.075, 0, .075))]
    arms = [spl("arm", [[.12, .80, .25, .055], [.175, .66, .30, .034], [.165, .66, .44, .024]], C, blend=.02, **X),
            spl("finger", [[.165, .66, .43, .017], [.15, .62, .49, .008]], D, **X), spl("finger2", [[.165, .66, .43, .017], [.19, .625, .485, .008]], D, **X)]
    patches = [ball("eye", [.118, 1.205, .635], [.052, .046, .052], "#d8941e", **X), ball("pupil", [.142, 1.205, .645], [.012, .030, .018], "#2a2418", **X)]
    stripes = [spl("backstripe", [[0, .60, -.86, .025], [0, .75, -.46, .048], [0, .905, -.10, .06], [0, .975, .12, .055], [0, 1.06, .28, .045], [0, 1.22, .42, .04]], D, blend=.015),
               spl("belly", [[0, .54, -.12, .07], [0, .575, .08, .095], [0, .72, .28, .065], [0, .93, .42, .04]], BL, blend=.02)]
    teeth = []
    for z, w in ((.74, .072), (.80, .064), (.86, .055), (.915, .042)):
        teeth += [spl(f"tu{z}", [[w, 1.112, z, .017], [w*1.02, 1.062, z, .006]], TH, **X),
                  spl(f"tl{z}", [[w*.6, .975-(z-.74)*.18, z-.03, .015], [w*.65, 1.022-(z-.74)*.18, z-.03, .006]], TH, **X)]
    teeth.append(spl("tfront", [[.02, 1.115, .955, .014], [.022, 1.072, .965, .006]], TH, **X))
    return "Toy dinosaur 24 cm: plastic tyrant lizard, jaws open with teeth, short arms, striding on clawed feet", [
        layer("Plastic", "plastic", [tenth("rex", body+legs+arms+stripes)], rough=.55, hollow=True),
        layer("Plastic_detail", "plastic", [tenth("bits", patches+teeth+claws)])], {"mount": "surface", "depicts": "tyrannosaurus", "aka": ["toy t rex", "dinosaur toy"], "sockets": {"head": {"takes": "head", "at": [0, .125, .056], "size": .028}}}


@piece("toy_gun")
def toy_gun():
    # water pistol style toy 23 cm long, 15 cm high; muzzle to +x, broad side to +z
    B, Y, O, G = BLUE, YEL, ORG, "#6cbf3c"
    blue = [bx("rear", -.105, -.012, .088, .140, -.022, .022, B, round=.3),
            front("top", [(-.092, .136), (-.035, .136), (-.045, .152), (-.082, .152)], -.012, .012, B, soft=.002),
            front("grip", [(-.104, .004), (-.064, .004), (-.038, .095), (-.090, .095)], -.018, .018, B, soft=.006),
            bx("foot", -.110, -.060, 0, .014, -.020, .020, B, round=.35),
            bent("guard", [(-.052, .058, 0), (-.012, .050, 0), (.004, .068, 0), (.004, .094, 0)], .0058, B, f=.012),
            bx("under", -.02, .082, .086, .100, -.017, .017, B, round=.3),
            ball("pin", [-.078, .112, .021], [.016, .016, .008], "#dfe3e8", mirror="z")]
    yel = [bx("mid", -.016, .046, .096, .142, -.024, .024, Y, round=.25), bx("band", -.065, -.040, .100, .128, -.0232, .0232, O, round=.2),
           bx("slot", -.002, .034, .112, .124, -.0255, .0255, B, round=.45)]
    org = [bx("muzzle", .044, .096, .094, .146, -.026, .026, O, round=.25), cyl("nozzle", [.103, .120, 0], .019, .022, O, axis="x", round=.2),
           cyl("bore", [.114, .120, 0], .009, .02, "#7a3a12", axis="x", mode="sub"), front("sight", [(.060, .142), (.092, .142), (.092, .158), (.078, .158)], -.008, .008, O),
           front("trigger", [(-.040, .065), (-.028, .068), (-.024, .092), (-.042, .092)], -.008, .008, O, soft=.003)]
    pad = [front("pad", [(-.097, .020), (-.074, .020), (-.056, .078), (-.080, .078)], -.021, .021, O, soft=.004),
           grp("ridges", [bx("r", -.012, .012, -.0022, .0022, -.022, .022, O, mode="sub")], at=[-.0765, .048, 0], rotate=[0, 0, -20], repeat=lin(1, 4, 1, 0, .013, 0))]
    pump = [bx("pump", .012, .080, .060, .090, -.022, .022, G, round=.45),
            grp("grooves", [bx("g", -.0028, .0028, .067, .083, .019, .032, G, mode="sub", mirror="z")], at=[.046, 0, 0], repeat=lin(5, 1, 1, .012, 0, 0))]
    return "Toy gun 23 cm: chunky blue and yellow plastic pistol with orange muzzle and grip pad, green pump", [
        layer("Plastic", "plastic", blue, hollow=True), layer("Plastic_yellow", "plastic", yel, hollow=True),
        layer("Plastic_orange", "plastic", org+[grp("gp", pad)], hollow=True), layer("Plastic_green", "plastic", pump)], {"mount": "held", "aka": ["water gun", "water pistol", "squirt gun"]}


@piece("foam_dart_blaster")
def foam_dart_blaster():
    # 32 cm long blaster with a six-dart drum; muzzle to -x, broad side to +z
    B, Y, O, G, W, DK = "#2a55bd", YEL, ORG, "#6cbf3c", WHT, "#3a3d45"
    blue = [bx("rear", .012, .098, .096, .160, -.024, .024, B, round=.3), bx("topbar", -.098, .03, .148, .174, -.022, .022, B, round=.3),
            front("nose", [(-.118, .112), (-.080, .100), (-.080, .172), (-.100, .174), (-.118, .162)], -.024, .024, B, soft=.003),
            bx("floor", -.10, .03, .086, .102, -.018, .018, B, round=.3),
            grp("rail", [bx("tooth", -.006, .006, .170, .186, -.012, .012, B, round=.2)], at=[-.045, 0, 0], repeat=lin(5, 1, 1, .022, 0, 0))]
    yel = [front("block", [(.030, .156), (.128, .156), (.128, .186), (.052, .192), (.030, .178)], -.025, .025, Y, soft=.004),
           bx("tab", .070, .11, .188, .200, -.012, .012, Y, round=.3)]
    stripe = [front("streak", [(-.085, .150), (-.01, .160), (.082, .130), (.070, .118), (-.02, .148)], -.0255, .0255, W)]
    drum = [cyl("drum", [-.045, .122, 0], .036, .068, O, axis="x", round=.12),
            grp("flutes", [cyl("fl", [0, 0, 0], .0095, .046, O, axis="x", mode="sub")], repeat=rad(6, .040, "x"))]
    drum = [grp("cyl_drum", [drum[0], grp("flutes", [cyl("fl", [0, 0, 0], .0095, .046, O, axis="x", mode="sub")], at=[-.045, .122, 0], repeat=rad(6, .040, "x"))])]
    front_ = [cyl("muzzle", [-.134, .140, 0], .020, .040, O, axis="x", round=.15), cyl("lip", [-.155, .140, 0], .025, .012, O, axis="x", round=.3),
              cyl("bore", [-.17, .140, 0], .012, .06, "#8a3f10", axis="x", mode="sub"), bx("collar", -.122, -.108, .102, .176, -.026, .026, O, round=.25),
              front("trigger", [(.030, .060), (.044, .060), (.050, .098), (.028, .098)], -.008, .008, O, soft=.003)]
    pump = [bx("handle", -.092, -.020, .040, .070, -.020, .020, G, round=.45), rod("post", (-.075, .060, 0), (-.075, .094, 0), .012, G),
            rod("post2", (-.035, .060, 0), (-.030, .094, 0), .010, G)]
    grip = [front("grip", [(.060, .004), (.110, .004), (.094, .104), (.048, .104)], -.019, .019, DK, soft=.007),
            bx("butt", .054, .118, 0, .016, -.021, .021, DK, round=.4),
            bent("guard", [(.064, .052, 0), (.022, .046, 0), (.010, .066, 0), (.012, .096, 0)], .006, DK, f=.012),
            front("inlay", [(.074, .024), (.097, .024), (.088, .078), (.068, .078)], -.0215, .0215, "#c4c8ce", soft=.003)]
    darts = []
    for a in range(0, 360, 60):
        y, z = .122+.021*cs(a+30), .021*sn(a+30)
        darts.append(cyl(f"dart{a}", [-.082, y, z], .0075, .016, O, axis="x", round=.45))
    return "Foam dart blaster 32 cm: blue shell, orange six-dart drum and muzzle, green pump handle, yellow rear block, dark grip", [
        layer("Plastic", "plastic", blue, hollow=True), layer("Plastic_yellow", "plastic", yel, hollow=True),
        layer("Plastic_white", "plastic", stripe), layer("Plastic_drum", "plastic", drum, hollow=True),
        layer("Plastic_orange", "plastic", front_, hollow=True), layer("Plastic_green", "plastic", pump),
        layer("Plastic_grip", "plastic", grip, hollow=True), layer("Foam", "foam", darts)], {"mount": "held", "aka": ["dart gun", "foam blaster"], "parts": {"drum": part(["Plastic_drum", "Foam"], "spin", [-.045, .122, 0], [1, 0, 0])}}


@piece("toy_sword")
def toy_sword():
    # 62 cm plastic toy sword lying flat, hilt to -x
    SV, G, BR = "#c3cad2", "#d9a93c", "#7a4a2c"
    H = .016
    blade = [flat("blade", [(-.135, -.038), (.232, -.033), (.310, 0), (.232, .033), (-.135, .038)], H-.0065, H+.0065, SV, soft=.003),
             bx("fuller", -.12, .19, H+.0035, H+.02, -.007, .007, "#9aa3ad", mode="sub"),
             bx("fuller2", -.12, .19, H-.02, H-.0035, -.007, .007, "#9aa3ad", mode="sub")]
    gold = [bx("guard", -.158, -.130, H-.014, H+.014, -.085, .085, G, round=.35), cyl("end", [-.144, H, .088], .016, .032, G, axis="x", round=.35, mirror="z"),
            flat("boss", [(-.150, -.022), (-.112, 0), (-.150, .022), (-.162, 0)], H-.015, H+.015, G, soft=.003),
            cyl("pommel", [-.285, H, 0], .030, .026, G, round=.35), cyl("jewel", [-.285, H+.012, 0], .013, .010, G, round=.4),
            cyl("neck", [-.254, H, 0], .016, .018, G, axis="x", round=.2)]
    grip = [cyl("grip", [-.205, H, 0], .014, .100, BR, axis="x", round=.1),
            grp("wraps", [cyl("w", [0, 0, 0], .0158, .008, BR, axis="x", round=.45)], at=[-.205, H, 0], repeat=lin(5, 1, 1, .019, 0, 0))]
    return "Toy sword 62 cm: broad silver blade with a groove, gold crossguard and round pommel, ribbed brown grip", [
        layer("Plastic_blade", "plastic", [grp("b", blade)], rough=.2), layer("Plastic", "plastic", gold, rough=.3), layer("Plastic_grip", "plastic", grip, rough=.6)], {"mount": "held"}


@piece("toy_drum")
def toy_drum():
    # toy snare 22 cm across, 14 cm high with two sticks on the head
    R, Y, B, W, SV, WD = RED, YEL, BLUE, "#f4f0e4", "#b9bec5", "#d6a867"
    rr, h = .110, .130
    body = [shell("shell", [[rr, .012], [rr, h-.006]], .006, Y, floor=-.01)]
    tris = []
    for i in range(12):
        a, up_ = i*30+15, i % 2 == 0
        c = R if up_ else B
        hw = .058
        pts = [(-hw, .025), (hw, .025), (0, .105)] if up_ else [(-hw, .107), (0, .027), (hw, .107)]
        pts = [(x*.5, y) for x, y in pts]
        hwid = .0285
        pts = [(-hwid, .025), (hwid, .025), (0, .106)] if up_ else [(-hwid, .106), (0, .025), (hwid, .106)]
        tris.append(grp(f"tri{i}", [ring("skin", .02, .112, rr+.0012, rr-.004, c), front("cut", pts, 0, rr+.02, c, mode="intersect")], rotate=[0, a, 0]))
    hoops = [ring("top", h-.016, h+.008, rr+.009, rr-.006, R, round=.3), ring("bot", 0, .024, rr+.009, rr-.006, R, round=.3)]
    heads = [cyl("head", [0, h-.003, 0], rr-.004, .008, W), cyl("under", [0, .012, 0], rr-.004, .008, W)]
    rods = [grp("rods", [cyl("rod", [0, .067, 0], .0045, .122, SV), cyl("lugt", [0, .128, 0], .0085, .018, SV, round=.35), cyl("lugb", [0, .010, 0], .0085, .018, SV, round=.35)], repeat=rad(6, rr+.009))]
    sticks = []
    for s in (1, -1):
        a, b = (-.072*s, h+.010, .048), (.062*s, h+.026+(.008 if s < 0 else 0), -.052)
        sticks += [rod(f"stick{s}", a, b, .0062, WD, round_=1), ball(f"tip{s}", list(b), .019, WD), ]
    sticks.append(bx("rest", -.012, .012, h-.002, h+.022, -.018, .002, WD, round=.4))
    sticks.pop()
    return "Toy drum 22 cm: yellow shell with red and blue triangles, red hoops, white heads, metal tension rods, two sticks", [
        layer("Plastic", "plastic", body+tris, hollow=True), layer("Plastic_hoops", "plastic", hoops),
        layer("Plastic_head", "plastic", heads, rough=.6), layer("Steel", "steel", rods),
        layer("Wood", "lumber", sticks)], {"mount": "surface", "aka": ["toy snare drum"]}


@piece("toy_phone")
def toy_phone():
    # pull-along phone 19 cm wide, 13 cm high: white base, coloured keys, red handset on a cradle, coiled cord, four wheels
    W, B, R, Y, DK = WHT, BLUE, RED, YEL, "#2c2f36"
    base = [side("body", [(-.072, .030), (.075, .030), (.075, .048), (.045, .082), (-.072, .086)], -.075, .075, W, soft=.010),
            bx("cradle", .030, .058, .080, .112, -.062, -.030, W, round=.35, mirror="x")]
    skirt = [bx("skirt", -.080, .080, .022, .040, -.077, .080, B, round=.4)]
    # the key face slopes from (z .045, y .082) back to (z -.022, y .085)
    keys = []
    for j, z in enumerate((-.012, .012, .036)):
        for i, x in enumerate((-.030, 0, .030)):
            c = (R, Y, B, GRN, ORG)[(i+2*j) % 5]
            keys.append(cyl(f"key{i}{j}", [x, .085 if z < .03 else .083, z], .0095, .014, c, round=.35))
    keys.append(bx("plate", -.048, .048, .078, .0865, -.024, .048, Y, round=.3))
    smile = [ball("eye", [.026, .056, .0715], [.016, .016, .008], DK, mirror="x")]
    hs = [spl("bar", [[-.052, .134, -.046, .0125], [0, .147, -.046, .012], [.052, .134, -.046, .0125]], R),
          lathe("ear", [.058, .106, -.046], [[.022, 0], [.027, .006], [.024, .024], [.012, .032]], R, mirror="x")]
    path, n = [], 96
    ctrl = [(-.070, .112, -.046), (-.118, .092, -.040), (-.122, .030, -.004), (-.090, .016, .030), (-.078, .048, .030)]
    def bez(t):
        p = list(ctrl)
        while len(p) > 1: p = [tuple(a[k]+(b[k]-a[k])*t for k in range(3)) for a, b in zip(p, p[1:])]
        return p[0]
    cord = [bent("cord", [bez(i/14) for i in range(15)], .0038, R, f=.006, seg=2),
            grp("coils", [ball(f"c{i}", P(*bez(.14+i*.066)), .014, R) for i in range(12)])]
    ws, hubs, parts, layers = [], [], {}, []
    for z, nm in ((.045, "front"), (-.047, "rear")):
        w2 = [wheel(f"w{s}", s*.089, .026, z, .026, .018, Y, tyre=B, tread=False) for s in (1, -1)]
        layers += [layer(f"Plastic_wheel_{nm}", "plastic", [w2[0][0], w2[1][0]]), layer(f"Plastic_hub_{nm}", "plastic", [w2[0][1], w2[1][1], cyl("axle", [0, .026, z], .005, .18, "#8d9196", axis="x")])]
        parts[f"axle_{nm}"] = part([f"Plastic_wheel_{nm}", f"Plastic_hub_{nm}"], "spin", [0, .026, z], [1, 0, 0])
    parts["handset"] = part(["Plastic_handset"], "loose")
    return "Toy phone 19 cm: white body on wheels, nine big coloured keys without digits, red handset in its cradle, coiled cord", [
        layer("Plastic", "plastic", base, hollow=True), layer("Plastic_skirt", "plastic", skirt, hollow=True),
        layer("Plastic_keys", "plastic", keys+smile), layer("Plastic_handset", "plastic", hs+cord), *layers], {"mount": "surface", "parts": parts, "depicts": "telephone", "aka": ["play phone", "toy telephone"]}


run(__file__)
