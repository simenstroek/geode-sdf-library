"""Repair round 1 of the grow list: porcelain doll, fake beard, hair extensions, halloween mask."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

X = dict(mirror="x")


@piece("porcelain_doll")
def porcelain_doll():
    # sitting doll 37 cm. head: chin .226, mouth .245, nose .259, eyes .273, brow .291, crown .338; face half width .047
    SKIN, LIP, DARK, HAIR, DRESS, TRIM, BOOT, IRIS, BROW = "#f6e0cf", "#d9737a", "#5a3b30", "#b0713c", "#f0e8d5", "#cfae74", "#8a5b3c", "#4b7694", "#9a6236"
    # a child's face: round cranium, short face, full low cheeks, small chin, button nose
    skin = [ball("cranium", [0, .288, -.008], [.098, .100, .100], SKIN), ball("face", [0, .268, .008], [.088, .082, .080], SKIN, blend=.020),
            ball("cheek", [.022, .257, .026], [.042, .036, .038], SKIN, blend=.016, **X), ball("chin", [0, .237, .031], [.030, .022, .026], SKIN, blend=.014),
            ball("socket", [.0198, .274, .0525], [.028, .021, .016], SKIN, mode="sub", blend=.006, **X),
            ball("nose", [0, .2605, .0478], [.0095, .0085, .0100], SKIN, blend=.006), rod("neck", [0, .205, -.004], [0, .240, -.002], .0140, SKIN, round_=.5, blend=.006)]
    smile = [[-.0115, .2492, .0455], [-.006, .2462, .0478], [0, .2453, .0484], [.006, .2462, .0478], [.0115, .2492, .0455]]
    skin += [fine("lips", [spl("l", [[*p, r] for p, r in zip(smile, (.0010, .0021, .0024, .0021, .0010))], LIP)], 10),
             fine("upper", [spl("u", [[-.0095, .2485, .0462, .0009], [-.004, .2492, .0488, .0017], [0, .2482, .0488, .0013], [.004, .2492, .0488, .0017], [.0095, .2485, .0462, .0009]], LIP)], 10)]
    skin[-1]["blend"] = skin[-2]["blend"] = .001
    eyes = [ball("white", [.0196, .274, .0415], [.0225, .0180, .0150], "#fbf9f5", **X), ball("iris", [.0194, .2736, .0484], [.0130, .0138, .0034], IRIS, **X),
            ball("pupil", [.0194, .2736, .0500], [.0064, .0070, .0018], "#1d1a1a", **X), ball("spark", [.0216, .2766, .0508], [.0034, .0034, .0016], "#ffffff", **X),
            fine("lash", [spl("l", [[.0085, .2775, .0485, .0009], [.0145, .2832, .0502, .0012], [.0230, .2835, .0496, .0012], [.0315, .2782, .0458, .0008]], DARK)], 10),
            fine("brow", [spl("b", [[.0090, .2915, .0475, .0008], [.0185, .2962, .0482, .0012], [.0300, .2925, .0435, .0007]], BROW)], 10)]
    eyes[-1]["mirror"] = eyes[-2]["mirror"] = "x"
    # hair: cap, soft swept fringe, two ringlets beside the face and curls behind
    cap = grp("cap", [ball("c", [0, .293, -.012], [.108, .108, .110], HAIR), ball("open", [0, .262, .050], [.090, .100, .094], HAIR, mode="sub", blend=.005),
                      bx("low", -.1, .1, .1, .245, -.1, .1, HAIR, mode="sub", round=.01)])
    fringe = [fine(f"fringe{k}", [spl("f", [[.004*k, .327, .030, .006], [.020*k, .314, .044, .0085], [.036*k, .298, .037, .0065], [.044*k, .284, .028, .002]], HAIR)], 10) for k in (1, -1)]
    fringe.append(fine("fringe_mid", [spl("f", [[-.012, .322, .036, .004], [.000, .312, .047, .0075], [.012, .306, .046, .003]], HAIR)], 10))
    for f in fringe: f["blend"] = .004
    def ringlet(n, x, y0, y1, z, R, t, turns):
        pts = []
        N = int(turns*4)
        for i in range(N+1):
            u = i/N; a = u*turns*2*math.pi
            pts.append([x+.006*math.sin(u*2)+R*math.cos(a), y0+(y1-y0)*u, z+R*math.sin(a), t*(1 if i < N-1 else .6)])
        g = fine(n, [spl("s", pts, HAIR)], 10); g["mirror"] = "x"; g["blend"] = .002; return g
    curls = [ringlet("ringlet", .050, .288, .222, .008, .0068, .0072, 3), ringlet("ringlet_back", .041, .264, .216, -.027, .0078, .0085, 2),
             ball("nape", [0, .248, -.038], [.072, .050, .040], HAIR, blend=.012), ball("nape_curl", [.017, .229, -.040], [.028, .026, .026], HAIR, blend=.004, **X)]
    hair = [cap, *fringe, *curls]
    # mob cap: soft crown set back, a scalloped lace frill round the face
    crown = grp("crown", [ball("c", [0, .312, -.025], [.122, .090, .104], DRESS), ball("in", [0, .292, -.010], [.106, .106, .108], DRESS, mode="sub"),
                          bx("front", -.2, .2, 0, .5, .012, .3, DRESS, mode="sub")])
    fr = [cyl("disc", [0, 0, 0], .074, .0065, DRESS, axis="z", round=.3), cyl("bore", [0, 0, 0], .0525, .05, DRESS, axis="z", mode="sub"),
          cyl("scallop", [0, 0, 0], .0062, .05, DRESS, axis="z", mode="sub", repeat=rad(24, .076, "z")),
          cyl("pleat", [0, 0, .0062], .0036, .03, DRESS, mode="sub", blend=.003, repeat=rad(24, .064, "z")),
          bx("chin_cut", -.1, .1, -.1, -.016, -.05, .05, DRESS, mode="sub", round=.008)]
    frill = grp("frill", fr, at=[0, .286, .010], rotate=[-12, 0, 0])
    band = torus("ribbon", [0, .286, .006], .0545, .0032, TRIM, axis="z")
    band["children"].append(bx("half", -.1, .1, -.1, -.004, -.05, .05, TRIM, mode="sub"))
    band["rotate"] = [-12+90, 0, 0]
    band = grp("rib", [torus("r", [0, 0, 0], .0545, .0030, TRIM, axis="z"), bx("half", -.1, .1, -.1, -.008, -.05, .05, TRIM, mode="sub")], at=[0, .286, .0125], rotate=[-12, 0, 0])
    # dress: wide skirt with soft folds, thin scalloped hem, slim bodice, narrow sleeves with a frill at the wrist
    skirt = [lathe("skirt", [0, 0, 0], [[.150, .002], [.146, .012], [.112, .028], [.076, .054], [.050, .090], [.034, .130], [.030, .140]], DRESS)]
    for k in range(11):
        a = k*360/11+16
        skirt.append(grp(f"fold{k}", [fine("g", [spl("s", [[0, .128, .046, .002], [0, .060, .086, .009], [0, .022, .158, .017]], DRESS)], 10)], rotate=[0, a, 0], mode="sub", blend=.016))
    skirt = grp("skirt_g", skirt)
    hem = grp("hem", [cyl("disc", [0, .0035, 0], .155, .007, DRESS, round=.3), cyl("scallop", [0, .0035, 0], .0150, .007, DRESS, round=.3, repeat=rad(36, .153)),
                      cyl("eyelet", [0, .0035, 0], .0036, .05, DRESS, mode="sub", repeat=rad(36, .155))])
    trim = [torus("hemline", [0, .0215, 0], .127, .0035, TRIM), torus("waist", [0, .133, 0], .0325, .0055, TRIM)]
    bodice = [lathe("bodice", [0, 0, 0], [[.032, .128], [.031, .145], [.037, .175], [.035, .195], [.024, .210], [.015, .220]], DRESS),
              fine("shoulder", [spl("s", [[-.033, .195, -.002, .011], [0, .203, -.002, .016], [.033, .195, -.002, .011]], DRESS)], 10)]
    bodice[-1]["blend"] = .010
    sl = fine("arm", [spl("a", [[.034, .197, -.002, .0118], [.054, .170, .000, .0112], [.064, .140, .010, .0105], [.074, .112, .041, .0088]], DRESS)], 10); sl["mirror"] = "x"; sl["blend"] = .004
    cuff = grp("cuff", [lathe("f", [0, 0, 0], [[.0150, -.0050], [.0138, -.0015], [.0092, .0060]], DRESS), cyl("s", [0, -.005, 0], .0033, .006, DRESS, mode="sub", repeat=rad(10, .0158))],
               at=[.0742, .1100, .0425], rotate=[-48, 0, 18], mirror="x")
    collar = grp("collar", [lathe("c", [0, 0, 0], [[.029, .206], [.027, .2095], [.015, .219]], DRESS), cyl("s", [0, .206, 0], .0055, .01, DRESS, mode="sub", repeat=rad(12, .0305))])
    buttons = [ball(f"btn{i}", [0, y, z], .0075, TRIM) for i, (y, z) in enumerate(((.192, .0350), (.172, .0362), (.152, .0325)))]
    hand = grp("hand", [ball("palm", [.0775, .0975, .0500], [.0135, .0240, .0140], SKIN, rotate=[-45, 0, 8]),
                        rod("f", [.0780, .0930, .0545], [.0800, .0800, .0665], .0055, SKIN, round_=1, blend=.004),
                        rod("gap", [.0790, .0900, .0640], [.0810, .0780, .0750], .0009, SKIN, mode="sub", blend=.001),
                        rod("thumb", [.0740, .0970, .0550], [.0675, .0880, .0620], .0033, SKIN, round_=1, blend=.003),
                        rod("wrist", [.0730, .1150, .0380], [.0775, .1000, .0490], .0062, SKIN, round_=.6, blend=.003)], mirror="x")
    boots = [grp("boot", [fine("leg", [spl("l", [[.030, .032, .10, .0135], [.044, .024, .162, .0125]], BOOT)], 10), ball("heel", [.047, .023, .170], [.032, .040, .036], BOOT, blend=.008),
                          ball("toe", [.053, .044, .172], [.030, .048, .028], BOOT, blend=.014), ball("sole", [.049, .032, .1865], [.034, .060, .009], BOOT, blend=.004, rotate=[0, 0, -12])], mirror="x")]
    stock = [rod("stocking", [.028, .032, .05], [.036, .028, .135], .0135, DRESS, mirror="x")]
    return "Sitting porcelain doll: friendly young face with a small smile, auburn ringlets, lace cap, cream dress with scalloped hem, brown boots", [
        layer("Porcelain", "porcelain", [grp("head", skin), hand], hollow=True, rough=.35), layer("Porcelain_eyes", "porcelain", eyes, rough=.2), layer("Hair", "hair", hair, rough=.6),
        layer("Cotton", "cotton", [skirt, hem, *bodice, sl, cuff, collar, crown, frill, *stock], hollow=True), layer("Silk_trim", "silk", [*trim, *buttons, band], rough=.6),
        layer("Leather", "leather", boots)], {"mount": "surface", "depicts": "girl", "sockets": {"head": {"takes": "head", "at": [0, .285, -.006], "size": .096}}}


@piece("fake_beard")
def fake_beard():
    # strap-on beard 18 cm wide, 21 cm high, one curved mass round the face. tip y 0, mouth .108, moustache .124, side tops .205
    C, D, L_ = "#96643d", "#80522f", "#a9764a"
    ZC, R = -.055, .103
    def z(x): return ZC+math.sqrt(R*R-x*x)
    right = [(.006, -.004), (.034, .014), (.060, .038), (.076, .070), (.084, .110), (.087, .150)]
    front = poly("outline", [*right, *[(-x, y) for x, y in reversed(right)]], -.08, .09, C, soft=.022)
    mass = grp("mass", [front, cyl("outer", [0, .1, ZC], R, .3, C, mode="intersect", blend=.012), cyl("inner", [0, .1, ZC], .084, .34, C, mode="sub"),
                        bx("back_cut", -.2, .2, -.1, .3, -.3, -.024, C, mode="sub", round=.008),
                        ball("face_open", [0, .176, .02], [.140, .096, .220], C, mode="sub", blend=.012),
                        ball("mouth", [0, .1085, .05], [.050, .020, .08], C, mode="sub", blend=.004)])
    q = [mass, ball("chin", [0, .062, .030], [.090, .070, .040], C, blend=.026)]
    for m in (1, -1):
        t = fine(f"side{m}", [spl("s", [[m*.0765, .135, -.008, .0105], [m*.0810, .168, -.020, .0085], [m*.0825, .203, -.028, .0048]], C)], 10); t["blend"] = .010; q.append(t)
    # broad shallow grooves running down to the tip
    for i, (x0, y0, x1, y1, x2, y2) in enumerate(((.066, .118, .050, .075, .030, .035), (.045, .096, .033, .062, .016, .022), (.018, .088, .016, .055, .005, .012))):
        for m in (1, -1):
            pts = []
            for x, y, r in ((x0, y0, .0030), (x1, y1, .0072), (x2, y2, .0036)):
                zz = z(x) if y > .09 or y < .03 else max(z(x), .030+.020*math.sqrt(max(0, 1-(x/.045)**2-((y-.062)/.035)**2)))
                pts.append([m*x, y, zz+.0044, r])
            g = fine(f"groove{i}{m}", [spl("g", pts, D)], 10); g["mode"] = "sub"; g["blend"] = .005; q.append(g)
    g = fine("groove_mid", [spl("g", [[0, .082, .0528, .0030], [.002, .052, .0540, .0070], [0, .010, z(0)+.0042, .0032]], D)], 10); g["mode"] = "sub"; g["blend"] = .005; q.append(g)
    for m in (1, -1):
        t = fine(f"tache{m}", [spl("t", [[m*.001, .1255, .0505, .0095], [m*.021, .1285, .0505, .0112], [m*.042, .1140, .0450, .0080], [m*.060, .1105, .0340, .0045], [m*.070, .1225, .0255, .0024]], L_)], 10)
        t["blend"] = .0025; q.append(t)
        h = fine(f"tache_line{m}", [spl("g", [[m*.008, .130, .0625, .0010], [m*.028, .125, .0610, .0022], [m*.046, .114, .0530, .0008]], D)], 10); h["mode"] = "sub"; h["blend"] = .002; q.append(h)
    band = [fine("band", [spl("elastic", [[x, y, zz, .0024] for x, y, zz in ((.0823, .201, -.028), (.081, .214, -.060), (.058, .226, -.104), (0, .232, -.122), (-.058, .226, -.104), (-.081, .214, -.060), (-.0823, .201, -.028))], "#8d8880")], 10)]
    return "Fake beard: one full soft brown beard with a swept moustache over the mouth opening, side pieces and an elastic band", [layer("Hair", "hair", q, rough=.75), layer("Rubber", "rubber", band)], {
        "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .16, -.05], "size": .17}}}


@piece("hair_extensions")
def hair_extensions():
    # three clip-in wefts hanging as one curtain, 50 cm long, 17 cm wide
    C = ["#94653f", "#a87548", "#8a5c39"]; D = "#6e4527"
    def wave(y): return (.000 if y > .42 else .017*math.sin((y-.42)*2*math.pi/.20))
    ys = (.497, .43, .37, .32, .27, .22, .17, .12, .07)
    q = []
    for i, x0 in enumerate((-.043, 0, .043)):
        def path(dx, rs, ylist, shift=0.):
            return [[x0*(1+.30*(1-y/.5))+wave(y+shift)+dx*r/.027, y, .015, r] for y, r in zip(ylist, rs)]
        tip = (.010, -.006, .004)[i]; end = (.014, .002, .030)[i]
        body = path(0, (.022, .0265, .029, .030, .0305, .0305, .029, .025, .018), ys)
        body.append([x0*1.28+wave(.035)+tip-.010, end, .015, .003])
        inner = [spl("body", body, C[i])]
        side = path(.016 if i != 0 else -.016, (.010, .012, .011, .003), (.17, .12, .08, end+.022))
        kids = [fine("strand", inner, 10), fine("lock", [spl("s", side, C[i])], 10)]
        kids[1]["blend"] = .006
        kids.append(bx("flat", -.2, .2, -.05, .52, .004, .025, C[i], mode="intersect", blend=.008))
        for k, yc in enumerate((.36, .16)):
            kids.append(cyl(f"dip{k}", [0, yc, .025+.072], .074, .5, C[i], axis="x", mode="sub", blend=.02))
            kids.append(cyl(f"dipb{k}", [0, yc-.10, .004-.070], .072, .5, C[i], axis="x", mode="sub", blend=.02))
        for j, dx in enumerate((-.012, .001, .013)):
            pts = path(dx, (.022, .025, .027, .028, .028, .027, .023, .017), ys[1:-1]+(.085, .05), .004*j)
            pts = [[p[0], p[1], .0246 if not (.12 < p[1] < .20 or .32 < p[1] < .40) else .0232, r] for p, r in zip(pts, (.0012, .0036, .0040, .0042, .0042, .0038, .0030, .0014))]
            g = fine(f"groove{j}", [spl("g", pts, D)], 10); g["mode"] = "sub"; g["blend"] = .004; kids.append(g)
        q.append(grp(f"weft{i}", kids))
    weft = [bx(f"band{i}", x-.0215, x+.0215, .478, .508, .005, .026, "#5a3823", round=.35) for i, x in enumerate((-.0445, 0, .0445))]
    clips = [grp(f"clip{i}", [bx("bar", x-.0150, x+.0150, .488, .501, .0245, .031, "#cfd3d8", round=.5), bx("slot", x-.010, x+.010, .4926, .4964, .028, .04, "#cfd3d8", mode="sub")]) for i, x in enumerate((-.0445, 0, .0445))]
    return "Hair extensions 50 cm: three flat wefts of wavy brown hair with silver clips", [layer("Hair", "hair", q+weft, rough=.55), layer("Steel", "steel", clips)], {"mount": "wall"}


@piece("halloween_mask")
def halloween_mask():
    # skull face mask 18 x 24 cm, open at the back (z = 0). chin y 0, teeth .040, nose .080, cheekbone .098, eyes .128, brow .152, crown .240
    B, D, TE = "#ece4cd", "#5d5347", "#f6f1de"
    right = [(.024, .000), (.047, .016), (.061, .052), (.078, .112), (.087, .150), (.082, .190), (.060, .222), (.028, .240)]
    mass = [poly("outline", [*right, *[(-x, y) for x, y in reversed(right)]], -.02, .11, B, soft=.022),
            ball("round", [0, .128, -.022], [.205, .300, .196], B, mode="intersect", blend=.018)]
    # planes: temples in, hollow cheeks under the cheekbones
    mass += [ball("temple", [.102, .150, .056], [.050, .086, .080], B, mode="sub", blend=.018, **X),
             ball("under_cheek", [.070, .058, .072], [.050, .060, .076], B, mode="sub", blend=.016, **X)]
    cheek = fine("zygoma", [spl("z", [[.018, .097, .061, .0060], [.043, .098, .059, .0105], [.063, .102, .046, .0100], [.079, .112, .016, .0085]], B)], 10); cheek["mirror"] = "x"; cheek["blend"] = .012
    brow = fine("brow", [spl("b", [[.004, .140, .074, .0072], [.024, .149, .076, .0095], [.052, .160, .062, .0085], [.074, .149, .038, .0052]], B)], 10); brow["mirror"] = "x"; brow["blend"] = .010
    jaw = fine("jawline", [spl("j", [[-.064, .066, .012, .007], [-.047, .022, .040, .0095], [-.020, .008, .066, .0095], [0, .008, .069, .0105], [.020, .008, .066, .0095], [.047, .022, .040, .0095], [.064, .066, .012, .007]], B)], 10); jaw["blend"] = .010
    mass += [cheek, jaw, cyl("gums", [0, .042, .026], .050, .052, B, round=.35, blend=.012)]
    cuts = [ball("eye", [.0368, .1215, .075], [.064, .052, .100], B, mode="sub", blend=.005, rotate=[0, 0, 23], **X),
            ball("nostril", [.0080, .0850, .082], [.0150, .0310, .060], B, mode="sub", blend=.0025, rotate=[0, 0, -28], **X)]
    mouth = fine("mouth", [spl("m", [[.052*sn(a), .0405-.000, .026+.052*cs(a), .0034] for a in (-44, -22, 0, 22, 44)], D)], 10); mouth["mode"] = "sub"; mouth["blend"] = .002
    inner = [ball("in_dome", [0, .150, -.012], [.152, .166, .150], D, mode="sub"), ball("in_face", [0, .072, -.004], [.092, .096, .106], D, mode="sub", blend=.012),
             bx("open_back", -.2, .2, -.05, .3, -.2, .0, D, mode="sub")]
    teeth = []
    for i, a in enumerate((-36.5, -26, -15.5, -5.2, 5.2, 15.5, 26, 36.5)):
        for n, y, h in (("u", .0502, .0165), ("l", .0312, .0145)):
            teeth.append(box(f"{n}{i}", [.0505*sn(a), y, .026+.0505*cs(a)], [.0084, h*(.86 if abs(a) > 30 else 1), .0085], TE, round=.85, rotate=[0, a, 0], blend=.0005))
    knobs = [cyl("knob", [.0815, .128, .010], .0085, .016, D, axis="x", round=.35, mirror="x")]
    face = [grp("skull", [*mass, *cuts, brow, mouth, *inner]), grp("teeth", teeth), *knobs]
    return "Halloween mask: a skull face with slanted eye holes, sweeping cheekbones, broad jaw and rounded teeth, hollow behind", [layer("Plastic", "plastic", face, rough=.55, hollow=True)], {
        "mount": "wall", "setting": ["home", "shop"], "aka": ["mask"], "depicts": "skull", "sockets": {"worn": {"fits": "head", "at": [0, .12, 0], "size": .16}}}


run(__file__)
