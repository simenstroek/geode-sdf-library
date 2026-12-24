"""NA05 part 2 (run through na05.py): Native American pendants, bag and axe, Korean brush pot, Norse knife, tablet, rope, sickle, billhook, scoop."""
import math
import numpy as np
from na05 import S, box, cyl, ball, lathe, grp, lin, rad, L, spl, R, smooth, tube, path, twist, clipped, bar, tags


# ---------------------------------------------------------------- beaded rosette pendants
def earrings_beaded():
    LE, LE2, TQ, TQ2, BR, CRM, RED, NAVY = "#86502e", "#6b3d22", "#4db0bd", "#7fd0d6", "#8a4a2a", "#e6dcc0", "#b4472f", "#2e5a92"
    CY, RR = .160, .064
    leather, cords, beads = [], [], []
    for k, (sx, dz) in enumerate(((-1, 0), (1, .006))):
        x = sx*.0625
        leather.append(cyl(f"back{k}", [x, CY, dz], RR, .020, LE, axis="z", round=.25))
        def ring_(n, m, rr, d, c, z=.010, a=0):
            return grp(n, [ball("bead", [0, 0, 0], d, c)], at=[x, CY, dz+z], repeat=rad(m, rr, "z"), rotate=[0, 0, a]) if not a else grp(n, [grp("r", [ball("bead", [0, 0, 0], d, c)], repeat=rad(m, rr, "z"))], at=[x, CY, dz+z], rotate=[0, 0, a])
        beads += [ring_(f"rim{k}", 26, .0575, .0150, TQ), ring_(f"brown{k}", 28, .0445, .0105, BR),
                  cyl(f"field{k}", [x, CY, dz+.009], .040, .008, CRM, axis="z", round=.2),
                  grp(f"petals{k}", [box("petal", [0, 0, 0], [.012, .021, .008], TQ, cone=.6, round=.2)], at=[x, CY, dz+.013], repeat=rad(10, .029, "z")),
                  grp(f"points{k}", [grp("p", [ball("bead", [0, 0, 0], .0095, RED)], repeat=rad(10, .034, "z"))], at=[x, CY, dz+.014], rotate=[0, 0, 18]),
                  cyl(f"eye_ring{k}", [x, CY, dz+.012], .019, .012, BR, axis="z", round=.2), ball(f"eye{k}", [x, CY, dz+.016], [.025, .025, .022], TQ2)]
        loop = [(x-.012*sx, CY+RR-.008, dz), (x-.038*sx, .262, dz), (x-.020*sx, .305, dz), (x+.022*sx, .310, dz), (x+.040*sx, .272, dz), (x+.012*sx, CY+RR-.008, dz)]
        cords.append(tube(f"loop{k}", path(loop, .02), .0100, LE))
        cords.append(ball(f"knot{k}", [x, CY+RR+.002, dz], [.034, .022, .024], LE2))
        for j, s in enumerate((-1, 1)):
            p = [(x+.012*s, CY-RR+.010, dz), (x+.022*s, .068, dz+.002), (x+.030*s, .034, dz)]
            cords.append(tube(f"tail{k}{j}", path(p, .015), .0100, LE))
            for f, (ex, ey) in enumerate(((-.012, .008), (.012, .008))):
                cords.append(tube(f"tip{k}{j}{f}", [(x+.030*s, .034, dz), (x+.034*s+ex, ey+.002, dz)], .0100, LE2))
            for i, (t, c) in enumerate(((.20, NAVY), (.42, CRM), (.64, RED), (.86, TQ))):
                y = .088-t*.050; px = x+(.0195+.0105*(.072-y)/.036)*s
                beads.append(cyl(f"bd{k}{j}{i}", [round(px, 4), round(y, 4), dz+.001], .0138, .0105, c, round=.4))
    about = ("Mass: two round leather-backed beadwork rosettes side by side, touching. Repeat: rings of seed beads round a cream field with ten turquoise petals and a domed centre. "
             "Added: a cord loop over each, two beaded tails below each. Near mirror.")
    return about, tags("earrings", ["beaded pendants", "rosette", "medallions", "beadwork jewellery"], {"Leather": {"material": "leather"}, "Glass": {"material": "glass"}}, mount="wall", scale=2), [
        L("Leather", leather+cords, .8), L("Glass", beads, .3)]


# ---------------------------------------------------------------- leather bag with bone drops
def bag_bone_trim():
    LE, LE2, LE3, ST, BONE, BD, BRASS, CORD = "#a26432", "#8d5229", "#5b3018", "#d0a86c", "#eadcb8", "#b59a6c", "#b08d3f", "#80492a"
    def body(g, c):
        return [box("upper", [0, .170, 0], [.212+g, .150+g, .064+g], c, round=.4),
                grp("lower", [cyl("o", [0, .133, 0], .118, .060+g, c, axis="z", round=.5)], blend=.03),
                ball("belly", [0, .128, 0], [.19+g, .17+g, .092+g], c, blend=.04)]
    def flap(g, c):
        return grp("shape", [box("top", [0, .228, 0], [.222+g, .060+g, .3], c), grp("round", [cyl("o", [0, 0, 0], 1, .3, c, axis="z") | {"size": [.222+g, .3, .120+g], "rotate": [90, 0, 0]}], at=[0, .202, 0], blend=.01)], mode="intersect")
    def flap_(n, g, c, extra=()): return grp(n, body(g, c)+[flap(0, c), box("front", [0, .2, .1], [.4, .3, .2], c, mode="intersect"), *extra])
    fl = flap_("flap", .016, LE2)
    stitches = clipped("stitch", [box("t", [x, y, .05], [.0065, .016, .12], ST, rotate=[0, 0, a]) for x, y, a in
                                   [(.097*math.sin(t), .135-.083*math.cos(t), math.degrees(t)) for t in np.linspace(-1.55, 1.55, 17)]+[(s*.097, y, 90) for s in (-1, 1) for y in (.155, .18)]], body(.004, ST), ST)
    fstitch = clipped("flap_stitch", [box("t", [x, y, .06], [.0065, .015, .12], ST, rotate=[0, 0, a]) for x, y, a in
                                      [(.096*math.sin(t), .203-.047*math.cos(t), math.degrees(math.atan2(.047*math.sin(t), .096*math.cos(t)))) for t in np.linspace(-1.45, 1.45, 17)]], body(.021, ST), ST)
    button = [cyl("button", [0, .176, .052], .019, .014, BRASS, axis="z", round=.35), cyl("btn_ring", [0, .176, .06], .0115, .02, LE3, axis="z", mode="seam", blend=.0045)]
    drops = []
    for i in range(9):
        t = (i-4)/4; x = .080*t; y0 = .158+.010*t*t; ln = .086-.018*t*t
        x1 = x*1.14
        drops.append(tube(f"drop{i}", [(x, y0, .050), (x*1.04, y0-ln*.28, .057), (x*1.09, y0-ln*.65, .057), (x1, y0-ln, .052)], [.0100, .0105, .0105, .0100], BONE))
        drops.append(lathe(f"tip{i}", [round(x1, 4), round(y0-ln, 4), .052], [[.0005, -.022], [.0065, -.012], [.0103, 0], [.0090, .006]], BONE))
        drops.append(cyl(f"wrap{i}", [round(x*1.02, 4), round(y0-ln*.16, 4), .055], .0122, .008, BD, round=.3))
    strap = [(-.103, .218, 0), (-.128, .190, .006), (-.136, .12, .012), (-.140, .060, .018), (-.122, .022, .026), (-.06, .011, .038), (.0, .010, .040), (.06, .011, .038), (.122, .022, .026), (.140, .060, .018), (.136, .12, .012), (.128, .190, .006), (.103, .218, 0)]
    cord = [tube("strap", path(strap, .025), .0100, CORD), ball("knot", [.0, .012, .040], [.040, .028, .028], CORD), tube("end", [(0, .012, .042), (.026, .004, .062), (.045, .006, .066)], .0100, CORD),
            grp("loops", [cyl("o", [0, 0, 0], .019, .018, LE3, axis="x", round=.3)], at=[.103, .218, 0]), grp("loops2", [cyl("o", [0, 0, 0], .019, .018, LE3, axis="x", round=.3)], at=[-.103, .218, 0])]
    about = ("Mass: a soft pouch, flat-sided with a round bottom and a bulging belly; a flap lying over the top with a curved lower edge. Cut: a button ring. "
             "Added: stitched edges, a brass button, nine pointed bone drops hanging from the flap, a shoulder cord looped under the bag with a knot. Symmetry x.")
    return about, tags("bag", ["leather bag", "satchel", "pouch", "shoulder bag"], {"Leather": {"material": "leather", "hollow": True}, "Bone": {"material": "bone"}, "Metal": {"material": "brass"}, "Leather_cord": {"material": "leather"}}), [
        L("Leather", [*body(0, LE), fl, stitches, fstitch], .75), L("Bone", drops, .4), L("Metal", button, .35, .9), L("Leather_cord", cord, .8)]


# ---------------------------------------------------------------- trade axe
def axe_trade():
    WD, WD2, IR, IRD, ST = "#8f5a33", "#5e3a20", "#63686e", "#3f4247", "#b9bfc5"
    haft = [tube("haft", path([(-.020, .026, 0), (-.012, .09, 0), (.006, .20, 0), (.008, .32, 0), (0, .42, 0), (0, .485, 0)], .03), .0225, WD),
            tube("swell", [(-.021, .028, 0), (-.012, .09, 0)], [.028, .0225], WD, blend=.012), box("butt_cut", [0, -.01, 0], [.2, .04, .2], WD2, mode="sub"),
            cyl("top", [0, .497, 0], .021, .03, WD, round=.2)]
    Y = .430
    def blade(n, g, d, c):
        return grp(n, [box("plate", [.095, Y, 0], [.150, .24, d], c),
                       cyl("top_curve", [.075, Y+.180, 0], .150, .2, c, axis="z", mode="sub"), cyl("low_curve", [.070, Y-.205, 0], .170, .2, c, axis="z", mode="sub"),
                       cyl("edge_curve", [.000, Y-.012, 0], .158+g, .2, c, axis="z", mode="intersect"),
                       box("cheek", [.06, Y, .072], [.3, .3, .12], c, mode="sub", rotate=[0, 6, 0], mirror="z")])
    edge = grp("edge", [blade("b", .001, .040, ST), cyl("inner", [-.010, Y-.012, 0], .143, .3, ST, axis="z", mode="sub")])
    head = [blade("blade", 0, .036, IR), cyl("eye", [0, Y, 0], .034, .082, IR, round=.18), box("poll", [-.040, Y, 0], [.032, .054, .042], IR, round=.12),
            cyl("band_hi", [0, Y+.036, 0], .0375, .010, IRD, round=.4), cyl("band_lo", [0, Y-.036, 0], .0375, .010, IRD, round=.4),
            cyl("socket", [0, Y+.05, 0], .0200, .08, IRD, mode="sub")]
    about = ("Mass: a hatchet standing head up: a curved wooden haft swelling at the butt, a round iron eye, a blade flaring from it to a curved bright edge, a small square poll. "
             "Cut: the blade's hollow upper and lower lines and thinning cheeks. The haft end stands proud of the eye.")
    return about, tags("axe", ["trade axe", "tomahawk", "hatchet", "war axe"], {"Wood": {"material": "wood"}, "Metal": {"material": "wrought_iron"}}, mount="held"), [
        L("Wood", haft, .55), L("Metal", head+[edge], .42, .85)]


# ---------------------------------------------------------------- brush pot
def brush_pot():
    WD, WD2, IN, SH, SH2, BK, BONE, HAIR, TIP = "#7d3f22", "#5c2c17", "#3e1d0f", "#96592f", "#6d3f22", "#24201d", "#d9cfae", "#cbbd9a", "#54382a"
    H, RO, RI = .165, .067, .054
    pot = [lathe("pot", [0, 0, 0], [[.062, 0], [.0665, .004], [.0665, .03], [.065, .085], [.0665, .14], [.0675, H-.003], [.064, H]], WD),
           cyl("bore", [0, .115, 0], RI, .20, IN, mode="sub"), grp("foot_line", [cyl("o", [0, .018, 0], .09, .006, WD2), cyl("i", [0, .018, 0], RO-.0035, .05, WD2, mode="sub")], mode="sub")]
    shafts, tips = [], []
    # floor point on the far side of the lean, rim point under it: every brush leaves by the mouth and rests on the rim
    for i, (rim_a, floor_a, floor_r, ln, c, sc) in enumerate(((-92, 60, .030, .292, SH, BK), (-152, 25, .026, .305, SH2, BONE), (146, -30, .030, .298, SH, BONE), (86, -75, .028, .272, BK, BK))):
        a, b = math.radians(rim_a), math.radians(floor_a)
        p0 = np.array([floor_r*math.sin(b), .020, floor_r*math.cos(b)]); rim = np.array([(RI-.0085)*math.sin(a), H, (RI-.0085)*math.cos(a)])
        d = rim-p0; d /= np.linalg.norm(d)
        rot = [round(math.degrees(math.asin(d[2])), 2), 0, round(math.degrees(math.atan2(-d[0], d[1])), 2)]
        at = lambda n, kids: grp(n, kids, at=R(p0), rotate=rot)
        shafts.append(at(f"brush{i}", [cyl("shaft", [0, ln*.36, 0], .0075, ln*.72, c, round=.2), cyl("neck", [0, ln*.73, 0], .0098, .036, sc, round=.15), cyl("ferrule", [0, ln*.805, 0], .0112, .030, BONE, round=.15)]))
        tips.append(at(f"hair{i}", [lathe("tuft", [0, ln*.815, 0], [[.0090, 0], [.0132, .016], [.0122, .030], [.0075, .046]], HAIR), lathe("point", [0, ln*.815, 0], [[.0085, .040], [.0068, .052], [.0006, .072]], TIP)]))
    about = ("Mass: a plain turned hardwood cylinder, bored deep, with one turned line above the foot. Added: four brushes standing inside on the floor, crossing and leaning out over the rim, "
             "each a shaft, a neck, a bone ferrule and a pointed tuft.")
    return about, tags("brush_pot", ["brushes", "calligraphy brushes", "brush holder", "pilstong"], {"Wood": {"material": "lumber", "finish": ["lacquered"], "hollow": True}, "Bamboo_brushes": {"material": "bamboo"}, "Fur_brushes": {"material": "horsehair"}},
                       mount="surface", parts={"brushes": {"layers": ["Bamboo_brushes", "Fur_brushes"], "joint": "loose"}}), [L("Wood", pot, .3), L("Bamboo_brushes", shafts, .4), L("Fur_brushes", tips, .8)]


# ---------------------------------------------------------------- antler knife
def knife_antler():
    AN, AD, TIPC, BD, ST, STL, STD = "#8a5a30", "#4f2f18", "#e2d0a2", "#a8906a", "#878f97", "#c6ccd2", "#5f656c"
    W = .029
    grip = [tube("grip", path([(.014, .040, 0), (.002, .085, 0), (-.006, .135, 0), (-.003, .185, 0), (0, .222, 0)], .02), .0285, AN),
            ball("burr", [.016, .034, 0], [.082, .052, .070], AN, blend=.024),
            grp("furrows", [tube(f"g{i}", path(p, .02), .0105, AD) for i, p in enumerate(([(.000, .045, .036), (-.010, .10, .034), (-.016, .16, .032), (-.010, .20, .033)], [(.026, .05, .035), (.016, .09, .036), (.012, .14, .034)],
                                                                                          [(.022, .08, -.036), (.006, .14, -.035), (.010, .19, -.035)], [(-.030, .09, .014), (-.038, .14, .010), (-.034, .18, .014)]))], mode="seam", blend=.008)]
    ends = [grp("butt", [cyl("cap", [0, 0, 0], .040, .018, TIPC, round=.4), cyl("pith", [0, -.008, 0], .020, .012, BD, mode="sub")], at=[.019, .016, 0], rotate=[0, 0, 12]),
            S("cylinder", "collar", [0, .228, 0], [.064, .030, .052], TIPC, round=.2), ball("pin", [0, .199, .028], [.016, .016, .012], TIPC)]
    # straight back on -x, one belly curve on +x, both ending in the point
    TOP, Y0, YB = .475, .236, .340
    cx = (W*W-W*W-(TOP-YB)**2)/(4*W); r = W-cx
    def blade(n, d, c): return grp(n, [box("bar", [0, (Y0+TOP)/2, 0], [2*W, TOP-Y0, d], c), grp("belly", [cyl("o", [cx, YB, 0], r, .2, c, axis="z"), box("low", [0, YB-.3, 0], [.3, .6, .3], c)], mode="intersect")])
    bevel = grp("bevel", [blade("b", .0185, STL), cyl("in", [cx-.019, YB-.006, 0], r, .3, STL, axis="z", mode="sub")])
    fuller = box("fuller", [-.012, .335, .0095], [.010, .16, .007], STD, mode="sub", mirror="z", round=.3)
    about = ("Mass: a curved antler grip with a knobbed burr at the butt and a short blade as wide as the grip, standing blade up: straight back, one smooth belly curve to the point. "
             "Cut: furrows in the antler, a fuller along the back, the hollow of the sawn butt. Added: pale sawn ends, a pin, a bright ground bevel.")
    return about, tags("knife", ["hunting knife", "seax", "dagger", "antler knife"], {"Antler": {"material": "antler"}, "Metal": {"material": "steel"}}, mount="held", scale=2, setting=["camp", "home"]), [
        L("Antler", grip+ends, .55), L("Metal", [blade("blade", .015, ST), bevel, fuller], .32, .85)]


# ---------------------------------------------------------------- weaving tablet and needle
def tablet_needle():
    BONE, CUT, NB = "#e0ce9f", "#80622f", "#e9dbb6"
    H, W, T = .345, .162, .030
    g = lambda n, a, b, w=.0090: bar(n, a, b, w, CUT, z=T/2, depth=.012, ext=.004)
    cy = H/2
    lines = [g("d1", (-.048, cy-.085), (.048, cy+.085)), g("d2", (-.048, cy+.085), (.048, cy-.085))]
    for i, k in enumerate((.040, .065)):
        for s in (1, -1):      # nested chevrons above and below the cross, and at both sides
            lines += [g(f"v{i}{s}a", (-.048+.012*i, cy+s*(k+.040)), (0, cy+s*(k-.022+.018))), g(f"v{i}{s}b", (0, cy+s*(k-.022+.018)), (.048-.012*i, cy+s*(k+.040)))]
    for s in (1, -1):
        lines += [g(f"h{s}a", (s*.052, cy-.048), (s*.020, cy)), g(f"h{s}b", (s*.020, cy), (s*.052, cy+.048))]
    tablet = [box("plate", [0, H/2, 0], [W, H, T], BONE, round=.3), box("core", [0, H/2, 0], [W-.008, H-.008, T], BONE, round=.15),
              grp("frame", [box("o", [0, cy, T/2], [.122, .232, .012], CUT), box("i", [0, cy, T/2], [.106, .216, .1], CUT, mode="sub")], mode="sub"),
              grp("pattern", lines, mode="sub"),
              grp("holes", [cyl(f"h{i}", [x, y, 0], .0130, .2, CUT, axis="z") for i, (x, y) in enumerate(((-.048, .030), (.048, .030), (-.048, H-.030), (.048, H-.030)))], mode="sub")]
    p0, p1 = np.array([.134, .004, .004]), np.array([.076, .338, .004]); d = p1-p0
    at = lambda t: tuple(p0+d*t)
    ang = math.degrees(math.atan2(-d[0], d[1]))
    needle = [tube("needle", [at(t) for t in (0, .16, .45, .80, .95)], [.0102, .0125, .0180, .0225, .0225], NB),
              lathe("tip", list(R(at(0))), [[.0004, -.001], [.0102, .002]], NB),
              grp("eye", [cyl("a", [0, -.022, 0], .0078, .2, CUT, axis="z"), box("m", [0, 0, 0], [.0156, .044, .2], CUT), cyl("b", [0, .022, 0], .0078, .2, CUT, axis="z")], at=R(at(.84)), rotate=[0, 0, round(ang, 2)], mode="sub")]
    tie = tube("rest", [(.074, .292, .002), (.090, .292, .002)], .0105, NB)     # where the needle leans on the tablet's edge
    about = ("Mass: a thick rounded bone plate and a long bone needle, pointed at the foot, leaning against its side. Cut: a cord hole at each corner, a framed pattern of a saltire and nested chevrons, the long needle eye.")
    return about, tags("weaving_tablet", ["tablet weaving card", "needle", "bone needle", "loom tool"], {"Bone": {"material": "bone"}}, mount="surface", scale=3, setting=["home", "workshop"]), [
        L("Bone", [grp("tablet", tablet, at=[-.035, 0, 0]), grp("needle", needle), tie], .45)]


# ---------------------------------------------------------------- hank of rope
def rope_hank():
    R1, R2, RD = "#cdac70", "#b99a62", "#8a7040"
    r = .0185
    def loop(n, L_, w, z0, y, skew=0):
        pts = [(-L_, y+.014, z0), (-L_*.88, y+.008, z0+w*.92), (-L_*.55, y, z0+w), (-L_*.12, y+.008, z0*.3+.016), (L_*.12, y+.008, z0*.3+.016), (L_*.55, y, z0+w+skew), (L_*.88, y+.008, z0+w*.92+skew), (L_, y+.014, z0+skew),
               (L_*.88, y+.008, z0-w*.92+skew), (L_*.55, y, z0-w+skew), (L_*.12, y+.008, z0*.3-.016), (-L_*.12, y+.008, z0*.3-.016), (-L_*.55, y, z0-w), (-L_*.88, y+.008, z0-w*.92), (-L_, y+.014, z0)]
        return twist(n, pts, r, R1, R2, pitch=.085)
    loops = [loop("a", .295, .118, -.012, .020), loop("b", .27, .078, .014, .030, .008), loop("c", .26, .115, .016, .056, -.008), loop("d", .285, .082, -.010, .070), loop("e", .235, .055, .002, .090, .006)]
    def turn(i, x):
        pts = [(x+.024*(k/8-.5), .060+.064*math.sin(k*math.pi/4), .060*math.cos(k*math.pi/4)) for k in range(9)]
        return tube(f"turn{i}", path(pts, .012), .0170, R1 if i % 2 else R2)
    wrap = [turn(i, -.062+i*.0248) for i in range(6)]
    tail = twist("tail", [(.060, .10, .040), (.095, .070, .095), (.15, .022, .150), (.23, .020, .165), (.285, .020, .190)], r, R1, R2, pitch=.085)
    fray = grp("fray", [tube(f"f{i}", [(.280, .020, .188), (.330+.008*(i == 1), .015, .196+dz)], .0102, R2) for i, dz in enumerate((-.022, .004, .028))])
    about = ("Mass: five long loops of two-strand laid rope, pinched at the middle and open at both ends. Added: six turns binding the waist, a loose tail with a frayed end.")
    return about, tags("rope", ["coil of rope", "rope coil", "line", "hank"], {"Rope": {"material": "rope"}}, mount="surface", setting=["harbour", "camp", "workshop"]), [
        L("Rope", [grp("hank", loops+wrap+[tail, fray], rotate=[0, 62, 0])], .9)]


def grip_(WD, DK):
    return [lathe("grip", [0, .08, 0], [[.022, -.08], [.0310, -.072], [.029, -.052], [.0235, -.008], [.025, .040], [.0265, .066], [.022, .078]], WD),
            cyl("butt_line", [0, .016, 0], .05, .0001, DK, mode="seam", blend=.004), ball("peg", [0, .040, .024], [.015, .015, .010], DK)]
def ferrule_(c, d):
    return [cyl("ferrule", [0, .166, 0], .027, .036, c, round=.15), grp("lines", [cyl("l", [0, 0, 0], .030, .007, d, round=.4)], at=[0, .166, 0], repeat=lin(1, 2, 1, 0, .024, 0))]


# ---------------------------------------------------------------- sickle
def sickle():
    ST, STL, IRD, WD, DK = "#848a92", "#c6ccd2", "#4c5056", "#8f5a33", "#54331c"
    cx, cy, Ro = -.095, .335, .150
    def crescent(n, d, m, depth, c):
        half = lambda nm, a: grp(nm, [box("half", [0, .5, 0], [2, 1, 1], c)], rotate=[0, 0, a])
        wedge = grp("gap", [half("from", 172), {**half("to", 134), "mode": "intersect"}], mode="sub")
        return grp(n, [cyl("outer", [0, 0, 0], Ro, depth, c, axis="z"), cyl("inner", [-m, 0, 0], Ro-d, .1, c, axis="z", mode="sub"), wedge], at=[cx, cy, 0])
    d, m = .036, .027
    blade = crescent("blade", d, m, .018, ST)
    edge = grp("edge", [cyl("o", [cx-m, cy, 0], Ro-d+.014, .021, STL, axis="z"), cyl("i", [cx-m, cy, 0], Ro-d, .1, STL, axis="z", mode="sub"), {**crescent("within", d, m, .1, STL), "mode": "intersect"}])
    a = math.radians(-42); start = (cx+(Ro-.026)*math.cos(a), cy+(Ro-.026)*math.sin(a))
    tang = tube("tang", [(0, .175, 0), (-.004, .200, 0), (round(start[0], 4), round(start[1], 4), 0)], [.0150, .0135, .0135], ST)
    about = ("Mass: a broad iron crescent sweeping up and over to a fine point, on a short tang, over a straight turned grip. Cut: the crescent from two offset discs. Added: a bright ground inner edge, a ringed ferrule, a peg.")
    return about, tags("sickle", ["reaping hook", "harvest tool", "scythe", "farm tool"], {"Metal": {"material": "wrought_iron"}, "Wood": {"material": "lumber"}}, mount="held", setting=["home", "workshop"]), [
        L("Metal", [blade, edge, tang, *ferrule_(IRD, IRD)], .38, .85), L("Wood", grip_(WD, DK), .6)]


# ---------------------------------------------------------------- billhook
def billhook():
    ST, STL, IRD, WD, DK = "#7c828a", "#c6ccd2", "#4c5056", "#86522e", "#4d2e19"
    cx, cy, Ro, W = -.042, .335, .082, .040
    t0, t1, A = .082, .012, 186
    # horn: outer disc minus an off-centre disc (thickness t0 at 0 degrees, t1 at A)
    u = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
    dv = [q-p for p, q in zip(u(0), u(178))]; k = (t0-t1)/(dv[0]**2+dv[1]**2); o = [k*x for x in dv]; r = Ro-(t0+o[0])
    def hook(n, depth, c, g=0):
        return grp(n, [cyl("outer", [0, 0, 0], Ro, depth, c, axis="z"), cyl("inner", [o[0], o[1], 0], r+g, depth+.2, c, axis="z", mode="sub"), box("upper", [0, .2, 0], [.5, .4, .3], c, mode="intersect")], at=[cx, cy, 0])
    xo = cx+Ro; xi = xo-t0
    def stem(n, depth, c, dx=0):
        h = cy-.190
        return grp(n, [box("bar", [(xo+xi)/2, .190+h/2+.001, 0], [xo-xi, h+.002, depth], c), cyl("waist", [xi-.086, .150, 0], .102, .3, c, axis="z", mode="sub")])
    blade = [hook("hook", .018, ST), stem("stem", .018, ST)]
    edge = [grp("edge_hook", [cyl("o", [o[0], o[1], 0], r+.014, .021, STL, axis="z"), cyl("i", [o[0], o[1], 0], r, .1, STL, axis="z", mode="sub"), {**hook("within", .1, STL), "at": [0, 0, 0], "mode": "intersect"}], at=[cx, cy, 0]),
            grp("edge_stem", [box("bar", [xi+.006, (cy+.245)/2, 0], [.014, cy-.245, .021], STL)])]
    tang = [tube("tang", [(0, .170, 0), (.008, .205, 0)], .0150, ST), box("shoulder", [.010, .200, 0], [.040, .026, .018], ST, round=.3)]
    about = ("Mass: a heavy broad blade rising straight from a waisted neck and turning over into a down-pointed beak; a turned grip with a ringed ferrule. Cut: the hook from two offset discs, the hollow of the neck. "
             "Added: a bright ground edge down the inside of the hook.")
    return about, tags("billhook", ["bill hook", "brush hook", "pruning knife", "hedging tool"], {"Metal": {"material": "wrought_iron"}, "Wood": {"material": "lumber"}}, mount="held", setting=["home", "workshop"]), [
        L("Metal", blade+edge+tang+ferrule_(IRD, IRD), .38, .85), L("Wood", grip_(WD, DK), .6)]


# ---------------------------------------------------------------- wooden scoop
def scoop():
    WD, IN, LIP, DK = "#9a6236", "#b47b48", "#c8935c", "#5e3a20"
    ro, ri = .072, .056
    def shell(n, r, y0, y1, c, **k):
        return grp(n, [cyl("tube", [0, (y0+y1)/2, 0], r, y1-y0, c), ball("end", [0, y0, 0], [2*r, 1.3*r, 2*r], c, blend=.012)], **k)
    def clip(c):
        z0, z1 = .040, -.008; y0, y1 = .135, .315
        a = math.atan((z0-z1)/(y1-y0)); n = np.array([0, math.sin(a), math.cos(a)]); p = np.array([0, (y0+y1)/2, (z0+z1)/2])
        return box("front", R(p-n*.3), [.5, .8, .6], c, rotate=[round(-math.degrees(a), 2), 0, 0], mode="intersect", blend=.006)
    body = grp("bowl", [shell("outer", ro, .150, .315, WD), shell("inner", ri, .150, .40, IN, mode="sub"), clip(LIP)])
    handle = [tube("handle", path([(0, .122, -.020), (0, .085, -.036), (0, .040, -.038)], .02), [.024]+[.0195]*len(path([(0, .122, -.020), (0, .085, -.036), (0, .040, -.038)], .02)[1:]), WD, blend=.018),
              cyl("eye_end", [0, .033, -.038], .033, .032, WD, axis="z", round=.6, blend=.015), cyl("hole", [0, .030, -.038], .012, .2, DK, axis="z", mode="sub", blend=.003)]
    about = ("Mass: a deep half-round trough with a domed heel, standing on end with its hollow to the front, on a short neck and round-ended handle. Cut: the hollow, the side walls sloping down to the mouth, a hanging hole.")
    return about, tags("scoop", ["wooden scoop", "flour scoop", "grain scoop", "ladle"], {"Wood": {"material": "lumber"}}, mount="held", setting=["home", "kitchen"]), [
        L("Wood", [body]+handle, .5)]


TYPES = {"earrings_beaded": "native_american/props/jewellery", "bag_bone_trim": "native_american/props/clothing", "axe_trade": "native_american/props/tools",
         "brush_pot": "korean/props/writing", "knife_antler": "norse/props/tools", "tablet_needle": "norse/props/workshop", "rope_hank": "norse/props/travel",
         "sickle": "norse/props/tools", "billhook": "norse/props/tools", "scoop": "norse/props/kitchen"}
FNS = {t: globals()[t] for t in TYPES}
