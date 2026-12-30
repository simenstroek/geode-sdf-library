"""Grow list, sheet 2 rows 3 to 4: small hardware, a sail and body parts."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

SKIN, FLAT, CREASE, NAIL = "#e3ab8c", "#cf8d7c", "#c98a70", "#eec3b3"

def hoop(n, at, R, t, c, **k):
    """Ring of truly round section about y: middle radius R, half thickness t."""
    q = [(t*sn(a), t*cs(a)) for a in (-90, -60, -30, 0, 30, 60, 90)]
    out = [P(R+w, y) for y, w in q]
    inn = [P(R-w, y*1.02) for y, w in q]; inn[0][1] = P(-t*1.5)[0]; inn[-1][1] = P(t*1.5)[0]
    return grp(n, [lathe("out", [0, 0, 0], out, c), lathe("in", [0, 0, 0], inn, c, mode="sub")], at=P(*at), **k)
def ell(n, at, size, c=SKIN, blend=0, rz=0, **k):
    if rz: k["rotate"] = [0, 0, rz]
    return ball(n, P(*at), list(size), c, blend=blend, **k)
def big(n, shapes, f=10, **k):
    g = fine(n, shapes, f); g.update(k); return g


@piece("ribbon")
def ribbon():
    # bow 17 cm wide, 13 cm high, ribbon 3 mm
    R, D = "#cc2a30", "#b31f27"; Y = .092; T = .0042
    def loop(n, s):
        zs = lambda x: .0235*math.sin(math.pi*min(max(x/.083, .06), .94))**.8
        half, deep = .0425, .0235; Rr = (half*half+deep*deep)/(2*deep)
        def lens(nm, r, **k):
            return grp(nm, [cyl("front", [s*(half-.001), 0, deep-Rr], r, .12, R), cyl("back", [s*(half-.001), 0, Rr-deep], r, .12, R, mode="intersect")], **k)
        walls = [lens("outer", Rr), lens("inner", Rr-T, mode="sub")]
        # outline seen from the front: narrow at the knot, round and full at the end
        trim = grp("trim", [poly("neck", [(0, -.008), (s*.052, -.027), (s*.052, .034), (0, .008)][::s], -.05, .05, D),
                            cyl("end", [s*.053, .0035, 0], .0305, .1, D, axis="z", blend=.006)], mode="intersect")
        pleats = [spl(f"pleat{j}", [[s*.008, q*.25, zs(.008)+.001, .0022], [s*.024, q*.75, zs(.024)+.001, .0017], [s*.042, q, zs(.042)+.0002, .0008]], D, blend=.002) for j, q in enumerate((-.009, .010))]
        return grp(n, [*walls, trim, big(f"p{n}", pleats)], at=[0, Y, 0], rotate=[0, 0, s*9])
    def tail(n, s):
        a = [(s*.002, .0), (s*.066, -.070), (s*.036, -.092), (s*.0, -.006)]
        pl = poly("strip", a[::-s], -T/2, T/2, R)
        notch = poly("notch", [(s*.0635, -.0715), (s*.0445, -.0715), (s*.0385, -.0900), (s*.050, -.110), (s*.078, -.092)][::s], -.01, .01, D, mode="sub")
        return grp(n, [pl, notch], at=[0, Y, -.001 + .0016*s])
    knot = [box("knot", [0, Y, .004], [.022, .030, .022], R, round=.8), box("crease", [.004, Y, .018], [.002, .04, .006], D, mode="sub", blend=.002, mirror="x")]
    return "Red satin bow 17 cm: two open loops, a wrapped knot, two notched tails", [layer("Cloth", "silk", [loop("loop_l", -1), loop("loop_r", 1), tail("tail_l", -1), tail("tail_r", 1), grp("knot_g", knot)], rough=.4)], {"mount": "surface"}


@piece("button")
def button():
    # wooden coat button 30 mm, lying flat
    C, B = "#dcc9a2", "#855c39"
    disc = [lathe("disc", [0, 0, 0], [[.0125, 0], [.0142, .0012], [.0142, .0036]], C)]
    disc += [cyl("hole", [.0036, .002, .0036], .0021, .02, "#a8906a", mode="sub", mirror="xz")]
    rim = [grp("rim", [lathe("o", [0, 0, 0], [[.0138, .0008], [.0152, .0024], [.015, .0038], [.0138, .0046], [.0124, .0047]], B), cyl("i", [0, .004, 0], .0116, .02, B, mode="sub", round=0)])]
    return "Coat button 30 mm: dished face, raised darker rim, four holes", [layer("Wood", "lumber", disc+rim, rough=.45)], {"mount": "surface"}


@piece("big_red_button")
def big_red_button():
    # push button box 16 x 14 x 16 cm
    G, Dk, L, R = "#57565a", "#3c3b3f", "#8d8c8e", "#d8261f"
    body = [bx("case", -.08, .08, 0, .066, -.08, .08, G, round=.08), bx("lid", -.084, .084, .066, .084, -.084, .084, "#66656a", round=.1),
            lathe("collar", [0, .083, 0], [[.062, 0], [.062, .012], [.057, .0185], [.052, .019]], L)]
    screws = [grp("screw", [cyl("head", [.064, .086, .064], .0095, .007, L, round=.4), bx("slot", .056, .072, .088, .1, .0625, .0655, Dk, mode="sub")], mirror="xz")]
    dome = [lathe("cap", [0, .09, 0], [[.041, 0], [.042, .016], [.052, .019], [.054, .026], [.050, .036], [.038, .044], [.020, .049], [.002, .0505]], R)]
    return "Big red push button on a steel box with a screwed lid", [layer("Steel", "steel", body+screws, finish="painted"), layer("Plastic", "plastic", dome, rough=.2)], {"mount": "surface"}


@piece("pipe")
def pipe():
    # steel pipe piece 60 cm long, 13 cm across, with a socket collar at each end, lying along z
    C = "#b4b7bb"
    prof = [[.063, -.30], [.068, -.294], [.068, -.232], [.063, -.226], [.056, -.222], [.056, .222], [.063, .226], [.068, .232], [.068, .294], [.063, .30]]
    body = grp("pipe", [lathe("wall", [0, 0, 0], prof, C), cyl("bore", [0, 0, 0], .047, .7, "#6d7074", mode="sub"),
                        hoop("g1", [0, .222, 0], .0575, .003, C, mode="sub"), hoop("g2", [0, -.222, 0], .0575, .003, C, mode="sub")], at=[0, .068, 0], rotate=[90, 0, 0])
    return "Steel pipe 60 cm with a collar at each end, open through", [layer("Steel", "steel", [body], rough=.4)]


@piece("tube")
def tube():
    # cardboard tube 40 cm long, 11 cm across, lying along z
    C = "#d4b083"
    body = grp("tube", [lathe("wall", [0, 0, 0], [[.056, -.20], [.056, .20]], C), cyl("bore", [0, 0, 0], .049, .5, "#b39066", mode="sub"),
                        grp("seams", [box(f"s{i}", [0, y, 0], [.16, .0045, .16], "#a2805a", rotate=[0, 0, 38]) for i, y in enumerate((-.13, -.02, .09))], mode="seam", blend=.002)],
               at=[0, .056, 0], rotate=[90, 0, 0])
    return "Cardboard tube 40 cm, thin wall, spiral seam, open ends", [layer("Cardboard", "cardboard", [body])], {"mount": "surface"}


@piece("hose")
def hose():
    # garden hose 2.6 cm thick coiled 50 cm across
    G, Br = "#2f8a62", "#c59a48"; t = .013
    coil = []
    j = [(0, 0), (.006, -.004), (-.005, .005), (.004, .006), (-.006, -.003)]
    for k in range(4):
        for m, R in enumerate((.195, .222)):
            dx, dz = j[(k+m*2) % 5]
            coil.append(hoop(f"c{k}{m}", [dx, t+k*.0245, dz], R, t, G if (k+m) % 2 else "#2a7f5a"))
    coil.append(hoop("top", [.004, t+4*.0235, -.003], .208, t, G))
    tail = spl("tail", [[-.11, .030, .188, t], [.04, .016, .245, t], [.14, .0145, .265, t], [.215, .0165, .295, t]], G)
    tail2 = spl("tail2", [[.19, .085, -.09, t], [.235, .10, -.02, t], [.262, .085, .06, t], [.262, .045, .12, t]], G)
    def coupling(n, a, b):
        d = [(q-p)/math.dist(a, b) for p, q in zip(a, b)]
        at = lambda s: [a[i]+d[i]*s for i in range(3)]
        return [rod(n+"a", at(-.008), at(.022), .0165, Br, round_=.1), rod(n+"b", at(.026), at(.052), .0185, Br, round_=.15), rod(n+"n", at(.018), at(.03), .0125, Br),
                rod(n+"h", at(.034), at(.07), .011, "#5a4520", mode="sub")]
    brass = [grp("end1", coupling("e", (.215, .0185, .295), (.27, .0185, .322))), grp("end2", coupling("f", (.262, .045, .12), (.262, .018, .165)))]
    return "Coiled green garden hose with brass couplings on both ends", [layer("Rubber", "rubber", coil+[tail, tail2], rough=.45), layer("Brass", "brass", brass)]


@piece("wheel")
def wheel():
    # wooden cart wheel 1.0 m, standing; spins about z
    W, Wd, I = "#ab784c", "#8c5e3a", "#55504c"; Y = .5
    def band(n, ro, ri, d, c, rd=0): return grp(n, [cyl("o", [0, 0, 0], ro, d, c, axis="z", round=rd), cyl("i", [0, 0, 0], ri, d+.2, c, axis="z", mode="sub")], at=[0, Y, 0])
    felloe = band("felloe", .482, .418, .066, W, .12)
    felloe["children"].append(grp("joints", [box("j", [0, .45, 0], [.004, .1, .2], Wd, rotate=[0, 0, 0]), box("j2", [.39, -.225, 0], [.004, .1, .2], Wd, rotate=[0, 0, 60]), box("j3", [-.39, -.225, 0], [.004, .1, .2], Wd, rotate=[0, 0, -60])], mode="seam", blend=.004))
    spokes = [rod(f"sp{i}", [.08*sn(i*30+15), Y+.08*cs(i*30+15), 0], [.43*sn(i*30+15), Y+.43*cs(i*30+15), 0], .019, W) for i in range(12)]
    hub = [cyl("nave", [0, Y, 0], .098, .13, Wd, axis="z", round=.25), cyl("nose", [0, Y, 0], .062, .18, Wd, axis="z", round=.25)]
    iron = [band("tyre", .50, .478, .072, I, .08), band("hubring", .072, .046, .196, I, .1), band("plate", .09, .06, .142, I)]
    nails = [ball(f"n{i}", P(.077*sn(i*60), Y+.077*cs(i*60), .072), .016, I, mirror="z") for i in range(6)]
    bore = cyl("bore", [0, Y, 0], .034, .4, "#3a2a1c", axis="z", mode="sub")
    return "Spoked wooden cart wheel 1 m: iron tyre, twelve spokes, banded hub", [layer("Wood", "oak", [felloe]+spokes+hub+[bore]), layer("Iron", "iron", iron+nails)], {"parts": {"wheel": part(["Wood", "Iron"], "spin", [0, Y, 0], [0, 0, 1])}}


@piece("propeller")
def propeller():
    # three-blade light aircraft propeller, 1.9 m across; spins about z
    A, T, S_ = "#77797c", "#e4e1d8", "#c3c6ca"; Y = .50
    def blade(i):
        a = i*120
        shape = lambda c: [ell("paddle", [0, .60, 0], [.17, .74, .042], c, rotate=[0, 22, 0]), ell("shank", [0, .34, 0], [.085, .50, .05], c, blend=.05, rotate=[0, 30, 0])]
        metal = grp("metal", shape(A)+[bx("cut", -.2, .2, .85, 1.1, -.1, .1, A, mode="sub")])
        tip = grp("tip", [ell("paddle", [0, .60, 0], [.17, .74, .042], T, rotate=[0, 22, 0]), bx("keep", -.2, .2, .85, 1.1, -.1, .1, T, mode="intersect")])
        root = cyl("root", [0, .14, 0], .047, .14, S_, round=.15)
        return (grp(f"blade{i}", [metal], at=[0, Y, 0], rotate=[0, 0, a]), grp(f"tip{i}", [tip], at=[0, Y, 0], rotate=[0, 0, a]), grp(f"root{i}", [root], at=[0, Y, 0], rotate=[0, 0, a]))
    bl = [blade(i) for i in range(3)]
    spinner = lathe("spinner", [0, Y, .03], [[.125, 0], [.118, .05], [.092, .10], [.05, .14], [.012, .158]], S_)
    spinner.update(rotate=[90, 0, 0])
    hub = [grp("back", [cyl("disc", [0, 0, 0], .16, .09, S_, axis="z", round=.15), hoop("groove", [0, 0, 0], .135, .006, "#8a8d92", rotate=[90, 0, 0])], at=[0, Y, -.02]),
           cyl("boss", [0, Y, -.085], .08, .07, "#8a8d92", axis="z", round=.2), spinner]
    hub[0]["children"][1].update(mode="sub", at=[0, 0, .045])
    bolts = [ball(f"b{i}", P(.138*sn(i*45+22), Y+.138*cs(i*45+22), .025), .024, "#8a8d92") for i in range(8)]
    bore = cyl("bore", [0, Y, -.12], .028, .08, "#4a4c50", axis="z", mode="sub")
    return "Three-blade propeller 1.9 m: pale tips, domed spinner, bolted hub", [layer("Aluminium", "aluminium", [b[0] for b in bl]+[b[2] for b in bl]+hub+bolts+[bore]), layer("Aluminium_tips", "aluminium", [b[1] for b in bl], finish="painted")], {"parts": {"propeller": part(["Aluminium", "Aluminium_tips"], "spin", [0, Y, 0], [0, 0, 1])}}


@piece("sail")
def sail():
    # small boat rig without a boat: mast 6 m, boom, bowsprit, mainsail and jib
    W, Wd, C, C2 = "#a2703f", "#86592f", "#f0ebdd", "#d8d1bf"; z = .03
    mast = [rod("mast", [0, 0, 0], [0, 6.0, 0], .06, W), ball("cap", [0, 6.0, 0], .15, Wd), cyl("foot", [0, .06, 0], .17, .12, Wd, round=.2),
            rod("boom", [0, .75, 0], [2.55, .83, 0], .05, W, round_=1), rod("bowsprit", [0, .55, 0], [-2.35, .62, 0], .045, W, round_=1),
            *[cyl(f"band{i}", [0, y, 0], .078, .07, Wd) for i, y in enumerate((.75, 2.4, 4.1, 5.6))]]
    seams = lambda x: grp("seams", [rod(f"s{i}", [-3, y, z], [3, y-.55*x, z], .016, C2) for i, y in enumerate((1.7, 2.7, 3.7, 4.6))], mode="sub")
    main = grp("main", [poly("cloth", [(.04, .84), (2.45, .88), (.04, 5.7)], -.03, .03, C), grp("sm", [bx(f"s{i}", -.2, 2.8, y, y+.022, .02, .06, C2) for i, y in enumerate((1.7, 2.65, 3.6, 4.55))], mode="sub")])
    jib = grp("jib", [poly("cloth", [(-2.22, .68), (-.16, .92), (-.06, 5.45)], -.03, .03, C), grp("sm", [bx(f"s{i}", -2.5, 0, y, y+.022, .02, .06, C2) for i, y in enumerate((1.75, 2.75, 3.75))], mode="sub")])
    stay = [rod("stay", [-2.3, .62, 0], [0, 5.8, 0], .032, "#8b8a86"), rod("sheet", [-.16, .92, 0], [0, .9, 0], .032, "#8b8a86")]
    flag = poly("flag", [(0, 5.82), (.55, 5.92), (0, 6.02)], -.03, .03, "#c0463a")
    return "Mast and sails: wooden mast with boom and bowsprit, seamed mainsail and jib, pennant", [layer("Wood", "lumber", mast), layer("Canvas", "canvas", [main, jib]), layer("Cloth_flag", "cloth", [flag]), layer("Rope", "rope", stay)], {"is": "sail", "aka": ["mast and sail"]}


# ---- body parts, in metres; wrapped 10x so nothing is rounded to a centimetre
def finger(n, base, tip, r0, r1, back=True):
    ax = [b-a for a, b in zip(base, tip)]
    at = lambda t: [base[i]+ax[i]*t for i in range(3)]
    rz = -math.degrees(math.atan2(ax[0], ax[1]))
    kids = [spl("bone", [[*at(0), r0], [*at(.36), r0*.90], [*at(.45), r0*.94], [*at(.70), r1*.99], [*at(.77), r1*1.03], [*at(1), r1]], SKIN)]
    for j, t in enumerate((.40, .73)):
        r = r0*.93 if t < .5 else r1*1.02; p = at(t)
        kids.append(rod(f"crease{j}", [p[0]-r*.8, p[1], p[2]+r+.0002], [p[0]+r*.8, p[1], p[2]+r+.0002], .0008, CREASE, mode="sub", blend=.0016, round_=1))
    nail = ell("nail", [*at(.93)[:2], at(.93)[2]-r1*.72], [r1*1.3, r1*2.1, r1*.75], NAIL, rz=round(rz, 1))
    return grp(n, kids+[nail], blend=.004)

def hand_shapes():
    """Right palm to +z, fingers up, thumb at -x, wrist at y=0."""
    fingers = [((-.027, .093, 0), (-.040, .164, .004), .0102, .0078), ((-.006, .098, 0), (-.008, .180, .004), .0104, .0080),
               ((.0155, .095, 0), (.022, .170, .004), .0100, .0077), ((.035, .086, 0), (.049, .140, .004), .0090, .0071)]
    palm = [spl("wrist", [[0, -.025, 0, .025], [0, .02, 0, .0235]], SKIN), ell("wr", [0, .008, 0], [.064, .05, .038], blend=.012)]
    for i, (b, t, r0, r1) in enumerate(fingers):
        palm.append(spl(f"meta{i}", [[b[0]*.45, .012, 0, .0165], [b[0]*.8, .055, 0, .0135], [b[0], b[1]+.004, 0, r0*1.04]], SKIN, blend=.012))
    palm += [ell("thenar", [-.022, .038, .006], [.034, .062, .027], blend=.01, rz=27), ell("hypo", [.024, .040, .004], [.028, .068, .025], blend=.01, rz=-10),
             ell("pads", [.004, .088, .005], [.070, .022, .018], blend=.008, rz=-6),
             ell("hollow", [.001, .056, .028], [.034, .046, .026], CREASE, blend=.012, mode="sub"),
             spl("life", [[-.031, .082, 0.0129, .0006], [-.009, .068, 0.0114, .0006], [-.001, .044, 0.0134, .0006], [-.004, .018, 0.0174, .0006]], CREASE, blend=.0022, mode="sub"),
             spl("head_line", [[-.030, .080, 0.0139, .0006], [-.004, .066, 0.0119, .0006], [.028, .060, 0.0129, .0006]], CREASE, blend=.0022, mode="sub"),
             spl("heart", [[.042, .072, 0.0124, .0006], [.016, .080, 0.0139, .0006], [-.012, .087, 0.0139, .0006]], CREASE, blend=.0022, mode="sub")]
    fs = [finger(f"f{i}", b, t, r0, r1) for i, (b, t, r0, r1) in enumerate(fingers)]
    thumb = grp("thumb", [spl("bone", [[-.016, .026, .002, .016], [-.037, .051, .008, .0128], [-.050, .068, .012, .0118], [-.062, .096, .013, .0092]], SKIN),
                          rod("crease", [-.056, .064, .0235], [-.042, .074, .0235], .001, CREASE, mode="sub", blend=.0012, round_=1),
                          ell("nail", [-.0647, .092, .0075], [.012, .019, .007], NAIL, rz=27)], blend=.008)
    return [grp("palm", palm), thumb, *fs]

def toes():
    out = []
    for i, (x, z0, z1, r) in enumerate(((.030, .066, .120, .0135), (.0055, .070, .119, .0092), (-.0125, .066, .109, .0089), (-.0290, .060, .098, .0086), (-.0440, .050, .085, .0082))):
        xx = x*.94
        out.append(grp(f"toe{i}", [spl("t", [[xx*.9, .020, z0-.012, r*1.1], [x, r*1.6, z0+(z1-z0)*.45, r*.95], [x*1.02, r*1.02, z1-r*.6, r]], SKIN),
                                   ell("nail", [x*1.02, r*1.78, z1-r*.55], [r*1.35, r*.7, r*1.5], NAIL)], blend=.0035))
    return out

def foot_shapes():
    """Right foot, toes to +z, big toe at +x, sole on y=0, ankle column centred at z=-.065."""
    k = [ell("heel", [-.004, .036, -.092], [.066, .080, .074]),
         spl("ankle", [[-.002, .055, -.075, .031], [0, .105, -.066, .033], [0, .20, -.065, .038]], SKIN, blend=.022)]
    for i, (x, z, r) in enumerate(((.026, .068, .0205), (.006, .070, .0155), (-.012, .064, .0145), (-.027, .055, .0135), (-.038, .044, .0135))):
        k.append(spl(f"meta{i}", [[x*.25, .075 - i*.006, -.050, .026], [x*.7, .040 - i*.004, .006, .020 - i*.001], [x, r*.95, z, r]], SKIN, blend=.014))
    k += [ell("outer", [-.026, .022, -.020], [.044, .044, .13], blend=.014),
          spl("achilles", [[-.003, .045, -.115, .017], [-.001, .095, -.098, .013], [0, .155, -.090, .020]], SKIN, blend=.018),
          ell("malle_in", [.030, .094, -.064], [.020, .030, .030], blend=.01), ell("malle_out", [-.031, .081, -.074], [.020, .030, .028], blend=.009),
          ell("arch", [.043, -.004, -.018], [.050, .046, .100], FLAT, blend=.014, mode="sub")]
    return [grp("body", k), *toes(), bx("sole", -.1, .1, -.06, .0012, -.2, .2, FLAT, mode="sub", blend=.003)]


@piece("hand")
def hand():
    # adult hand 18 cm from the wrist cut
    g = big("hand", hand_shapes() + [bx("cut", -.1, .1, -.08, 0, -.08, .08, FLAT, mode="sub")])
    return "Human hand, open, palm forward: five fingers with nails and joint creases, clean cut at the wrist", [layer("Skin", "skin", [g], rough=.6)], {"mount": "surface", "is": "hand"}


@piece("foot")
def foot():
    # adult foot 24 cm long, cut above the ankle
    g = big("foot", foot_shapes() + [bx("cut", -.1, .1, .17, .3, -.2, .1, FLAT, mode="sub")])
    return "Human foot with ankle, five toes with nails, arch and heel, clean cut above the ankle", [layer("Skin", "skin", [g], rough=.6)], {"mount": "surface"}


@piece("arm")
def arm():
    # adult arm 70 cm, hanging slantwise, palm forward
    hand = grp("hand", [flip(q) for q in hand_shapes()], at=[0, .185, 0], rotate=[0, 0, 180])
    limb = grp("limb", [spl("fore", [[0, .200, 0, .0265], [0, .235, 0, .0260], [.002, .330, -.002, .034], [.006, .385, -.004, .036], [.008, .435, -.008, .030]], SKIN),
                        spl("upper", [[.008, .435, -.008, .030], [.010, .490, -.003, .037], [.014, .575, 0, .042], [.022, .66, 0, .047], [.030, .74, -.004, .050]], SKIN, blend=.012),
                        ell("flexor", [-.008, .365, .004], [.060, .13, .052], blend=.02, rz=4), ell("brach", [.026, .385, -.006], [.040, .13, .045], blend=.02, rz=-6),
                        ell("biceps", [.008, .545, .018], [.066, .14, .060], blend=.016), ell("triceps", [.022, .555, -.022], [.064, .16, .058], blend=.018),
                        ell("delt", [.040, .650, 0], [.088, .14, .092], blend=.018, rz=-12), ell("elbow", [.010, .430, -.028], [.034, .040, .026], blend=.012)], blend=.012)
    cut = bx("cut", -.2, .2, .71, .9, -.2, .2, FLAT, mode="sub")
    g = big("arm", [hand, limb, cut], rotate=[0, 0, -28])
    # lift and centre so the lowest fingertip rests on the ground
    s, c = sn(-28), cs(-28)
    low = min(x*s+y*c for x, y in ((-.008, .005), (.022, .015), (.049, .045), (-.040, .021), (-.064, .089)))
    g["at"] = P(-.13, -low+.0002, 0)
    return "Human arm from shoulder to fingertips: biceps, elbow, forearm, open hand, clean cut at the shoulder", [layer("Skin", "skin", [g], rough=.6)], {"mount": "surface"}


@piece("leg")
def leg():
    # adult leg 88 cm, standing on its foot
    limb = grp("limb", [spl("shin", [[0, .09, -.065, .033], [0, .16, -.067, .033], [0, .30, -.067, .046], [0, .40, -.062, .044], [0, .475, -.058, .045]], SKIN),
                        spl("thigh", [[0, .475, -.058, .045], [0, .55, -.058, .050], [.002, .68, -.062, .067], [.004, .80, -.064, .080], [.005, .93, -.066, .086]], SKIN, blend=.014),
                        ell("calf_o", [-.012, .335, -.090], [.070, .19, .066], blend=.028), ell("calf_i", [.014, .315, -.090], [.064, .17, .062], blend=.026),
                        ell("kneecap", [0, .490, -.016], [.052, .062, .030], blend=.012), ell("knee_in", [.022, .462, -.050], [.050, .07, .060], blend=.018),
                        ell("quad_in", [.022, .555, -.038], [.058, .14, .060], blend=.025), ell("quad", [-.006, .68, -.030], [.10, .28, .080], blend=.03),
                        ell("back_knee", [0, .475, -.122], [.042, .06, .024], CREASE, blend=.018, mode="sub")], blend=.014)
    g = big("leg", foot_shapes() + [limb, bx("cut", -.2, .2, .88, 1.1, -.25, .15, FLAT, mode="sub")])
    return "Human leg from thigh to toes: knee, shin, calf, ankle and foot, clean cut at the top", [layer("Skin", "skin", [g], rough=.6)]


def flip(q):
    """The same shape reflected in x."""
    y = dict(q)
    for k in ("at", "from", "to"):
        if k in y: y[k] = [-y[k][0], *y[k][1:]]
    if "points" in y: y["points"] = [[-v[0], *v[1:]] for v in y["points"]]
    if "rotate" in y: y["rotate"] = [y["rotate"][0], -y["rotate"][1], -y["rotate"][2]]
    if "children" in y: y["children"] = [flip(c) for c in y["children"]]
    return y


def ear_shapes(c=SKIN, dark=CREASE):
    """Right ear seen from outside: face +z, front of the head at -x, lobe at y=0."""
    return [ell("plate", [.001, .037, -.001], [.035, .058, .009], c, rz=-6),
            ell("lobe", [-.003, .010, 0], [.022, .022, .011], c, blend=.008),
            spl("root", [[-.012, .048, -.002, .005], [-.014, .028, -.002, .0065], [-.008, .012, -.001, .006]], c, blend=.006),
            ell("scapha", [.008, .040, .006], [.018, .040, .008], dark, blend=.004, mode="sub"),
            spl("helix", [[-.004, .034, .002, .0022], [-.012, .044, .006, .0034], [-.011, .058, .006, .0042], [.002, .065, .006, .0044], [.015, .056, .006, .0042], [.019, .040, .005, .0038], [.014, .022, .004, .0036], [.005, .011, .002, .0035]], c, blend=.0025),
            spl("anti", [[0, .017, .004, .0036], [.008, .025, .006, .0040], [.0095, .037, .0065, .0038], [.005, .048, .005, .0032], [.001, .056, .003, .0022]], c, blend=.003),
            spl("crus", [[.008, .040, .005, .003], [.001, .044, .004, .0025], [-.007, .046, .004, .0018]], c, blend=.003),
            ell("concha", [-.003, .029, .008], [.018, .025, .015], dark, blend=.003, mode="sub"),
            ell("canal", [-.007, .028, .0035], [.008, .009, .008], "#8a5443", blend=.002, mode="sub"),
            ell("tragus", [-.0125, .027, .0045], [.009, .015, .009], c, blend=.003),
            ell("antitragus", [.000, .0155, .0045], [.012, .009, .009], c, blend=.003)]


@piece("ear")
def ear():
    # adult ear 6.8 cm, flat cut where it left the head
    g = big("ear", ear_shapes() + [bx("cut", -.05, .05, -.02, .1, -.04, -.0045, FLAT, mode="sub")], at=[0, .0015, 0])
    return "Human ear: rolled rim, inner ridge, bowl and canal, small flap and soft lobe, cut flat behind", [layer("Skin", "skin", [g], rough=.55)], {"mount": "surface"}


@piece("head")
def head_():
    # mannequin head 23 cm from chin to crown, on 7.5 cm of neck; proportions and planes in tools/human_kit.py
    from human_kit import head
    C = "#e9dfcb"
    return "Mannequin head from real proportions: one base form, features carved into it", [layer("Plastic", "plastic", [grp("head", [*head(C), bx("cut", -.2, .2, -.3, -.070, -.2, .2, C, mode="sub")], at=[0, .070, 0])], hollow=True)], {"mount": "surface", "setting": ["shop"], "depicts": "head", "sockets": {"head": {"takes": "head", "at": [0, .215, 0], "size": .152}}}

def head():
    # mannequin head with neck, 30 cm high
    C, D = "#e7ddcb", "#c9bca6"
    skull = [spl("neck", [[0, -.02, -.014, .060], [0, .04, -.016, .052], [0, .11, -.010, .052]], C),
             ell("cranium", [0, .205, -.012], [.156, .186, .192], C, blend=.02),
             ell("face", [0, .162, .022], [.128, .160, .128], C, blend=.022),
             spl("jaw", [[-.054, .150, .004, .017], [-.040, .112, .040, .015], [0, .092, .068, .017], [.040, .112, .040, .015], [.054, .150, .004, .017]], C, blend=.018),
             ell("muzzle", [0, .122, .060], [.056, .046, .046], C, blend=.018),
             ell("chin", [0, .094, .072], [.044, .030, .028], C, blend=.012),
             ell("cheek", [.038, .148, .058], [.034, .036, .030], C, blend=.022, mirror="x"),
             spl("brow", [[-.060, .185, .056, .006], [-.032, .196, .079, .007], [0, .190, .080, .008], [.032, .196, .079, .007], [.060, .185, .056, .006]], C, blend=.018),
             ell("socket", [.031, .178, .092], [.038, .024, .024], C, blend=.012, mode="sub", mirror="x"),
             ell("eye", [.031, .1755, .0732], [.031, .019, .022], C, blend=.004, mirror="x"),
             spl("lid", [[.017, .173, .0835, .0012], [.031, .1715, .0852, .0014], [.046, .174, .0817, .0012]], D, blend=.001, mode="sub", mirror="x"),
             spl("nose", [[0, .188, .080, .0068], [0, .165, .093, .0072], [0, .1455, .1035, .0092]], C, blend=.008),
             ell("wing", [.011, .1435, .092], [.017, .014, .018], C, blend=.005, mirror="x"),
             ell("nostril", [.0065, .1365, .099], [.006, .004, .009], D, blend=.001, mode="sub", mirror="x"),
             spl("lip_up", [[-.022, .1185, 0.0787, .0025], [-.006, .1225, 0.0868, .0038], [0, .1212, 0.0868, .0036], [.006, .1225, 0.0868, .0038], [.022, .1185, 0.0787, .0025]], C, blend=.004),
             spl("lip_low", [[-.019, .1155, 0.0787, .0028], [0, .1100, 0.0855, .0048], [.019, .1155, 0.0787, .0028]], C, blend=.004),
             spl("mouth", [[-.025, .117, 0.0822, .0011], [-.010, .1170, 0.0896, .0015], [0, .1158, 0.0896, .0015], [.010, .1170, 0.0896, .0015], [.025, .117, 0.0822, .0011]], D, blend=.001, mode="sub")]
    e = grp("ear", ear_shapes(C, D), at=[.076, .137, -.008], rotate=[0, 72, 0])
    ears = grp("ears", [e], mirror="x", blend=.004)
    g = big("head", skull+[ears, bx("cut", -.2, .2, -.2, 0, -.2, .2, D, mode="sub")])
    return "Mannequin head with neck: brow, closed eyes, nose, lips, chin and ears", [layer("Plastic", "plastic", [g], rough=.55, hollow=True)], {"mount": "surface", "sockets": {"head": {"takes": "head", "at": [0, .2, -.012], "size": .156}}}


@piece("eye")
def eye():
    # eyeball 2.4 cm, iris to the front, muscles and optic nerve behind
    W, I, Ir, M, T = "#f1ece6", "#5f7f9e", "#3f5670", "#c65f58", "#e9b9a8"
    R = .012; Y = .0145
    def on(az, el, r): return [r*cs(el)*sn(az), Y+r*sn(el), r*cs(el)*cs(az)]
    ballg = [ball("sclera", [0, Y, 0], 2*R, W)]
    def cap(n, rr, z, c): return grp(n, [ball("s", [0, Y, 0], 2*rr, c), bx("front", -.02, .02, -.01, .04, z, .03, c, mode="intersect")])
    iris = [cap("limbus", R+.00012, .0100, Ir), cap("iris", R+.00024, .0104, I), cap("ring", R+.00034, .01137, "#b59a5a"), cap("pupil", R+.00046, .01163, "#141418")]
    mus = []
    for n, (dx, dy) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        def p(t, spread, r): return [dx*sn(t)*r - dy*spread, Y+dy*sn(t)*r + dx*spread, cs(t)*r]
        mus.append(spl(f"m{n}", [p(150, 0, R), p(122, 0, R+.0002), p(95, 0, R-.0002), p(72, 0, R-.0006)], M, blend=.001))
        for q, v in enumerate(mus[-1]["points"]): v.append([.0022, .0017, .0013, .0008][q])
        for s_, spread in enumerate((-.0030, -.0015, 0, .0015, .0030)):
            mus.append(spl(f"f{n}{s_}", [[*p(112, spread*.25, R), .0011], [*p(82, spread*.7, R-.0002), .0007], [*p(52, spread, R-.0004), .00055]], "#d5857a" if s_ % 2 else M, blend=.0012))
    nerve = [spl("root", [[0, Y, -.0105, .0052], [0, Y, -.0155, .0034]], M, blend=.001), spl("nerve", [[0, Y, -.013, .0028], [0, Y-.0006, -.019, .0027], [0, Y-.003, -.025, .0026]], "#e8cf72", blend=.001)]
    g = big("eye", ballg+iris+mus+nerve+[bx("cut", -.02, .02, -.01, .04, -.06, -.0245, "#d9b85a", mode="sub")])
    return "Eyeball: blue iris and black pupil, four muscles and the optic nerve behind", [layer("Flesh", "flesh", [g], rough=.25)], {"mount": "surface"}


run(__file__)
