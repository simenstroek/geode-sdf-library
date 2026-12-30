"""Grow list: the plate harness pieces (knight_helmet, gauntlet, suit_of_armor) built new, and sheet 7 rows 1-2."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from human_kit import hand, side, FINGERS

ST, ST2, DK, BR = "#b9bdc2", "#9aa0a7", "#1f2124", "#c9a24e"
LE = "#6b442c"
X = dict(mirror="x")


def ell(n, at, size, c, **k): return S("cylinder", n, at, size, c, **k)
def plan(n, pts, y0, y1, c, soft=0, **k):
    """Convex outline seen from above, points (x, z) counter-clockwise, from y0 to y1."""
    return grp(n, [poly("p", pts, -y1, -y0, c, soft=soft)], rotate=[90, 0, 0], **k)
def plane(n, g, d, c, size=1.0, at=(0, 0, 0), **k):
    """Cut: keep only what lies below the plane with normal g at distance d from `at`."""
    l = math.hypot(*g); g = [v/l for v in g]
    return box(n, P(*[at[j]+g[j]*(d-size) for j in range(3)]), [2*size]*3, c, mode=k.pop("mode", "intersect"),
               rotate=[round(math.degrees(math.acos(max(-1, min(1, g[1])))), 2), round(math.degrees(math.atan2(g[0], g[2])), 2), 0], **k)


# ---------------------------------------------------------------- close helmet
# local frame: y 0 = foot of the collar, 0.32 to the comb. side view: chin (y .075, z .11), visor keel furthest at nose/mouth (y .13, z .15),
# eye slit y .19, brow y .22, pivot at the temple (y .17), crown y .30, comb .318. front: .22 wide at the pivots, .19 at the jaw.
def helm(slit=.010, breath=.0075):
    dome = ball("dome", [0, .175, -.008], [.212, .254, .252], ST)
    lower = grp("low", [side("prof", [(-.092, .035), (.096, .035), (.114, .085), (.118, .180), (-.124, .180), (-.108, .10)], .12, ST),
                        poly("front", [(-.078, .035), (.078, .035), (.098, .09), (.104, .182), (-.104, .182), (-.098, .09)], -.2, .2, ST, soft=.01, mode="intersect", blend=.012),
                        ell("round", [0, .11, -.004], [.208, .20, .252], ST, mode="intersect", blend=.012)], blend=.022)
    upper = grp("up", [dome, box("cut", [0, .075, 0], [.4, .2, .4], ST, mode="sub")])
    skull = grp("skull", [upper, lower,
                          ell("comb", [0, .178, -.010], [.280, .013, .270], ST, axis="x", blend=.006),
                          box("combfoot", [0, .06, 0], [.02, .30, .4], ST, mode="sub"),
                          ])
    # the comb must not reach below the dome: clip it in its own group
    skull["children"] = [upper, lower, grp("comb", [ell("disc", [0, .176, -.006], [.276, .014, .262], ST, axis="x"), box("foot", [0, .065, 0], [.05, .24, .4], ST, mode="sub")], blend=.006),
                       box("face", [0, .161, .13], [.15, .114, .12], DK, mode="sub", round=.2),
                       ball("cavity", [0, .165, -.006], [.186, .226, .220], DK, mode="sub"),
                       cyl("neck", [0, .06, -.004], .072, .16, DK, mode="sub")]
    collar = [grp("collar", [lathe("flare", [0, 0, .006], [[.128, 0], [.122, .012], [.100, .034], [.092, .058], [.090, .070]], ST),
                             cyl("bore", [0, .03, .002], .074, .2, DK, mode="sub"),
                             ball("cavity", [0, .165, -.006], [.186, .226, .220], DK, mode="sub")]),
              torus("rim", [0, .006, .006], .1255, .006, ST2),
              *[ball(f"rivet{i}", P(.104*sn(a), .036, .006+.104*cs(a)), .011, ST2) for i, a in enumerate((30, 75, 130, 230, 285, 330))],
              *[cyl(f"boss{i}", [k*.108, .170, 0], .013, .016, ST2, axis="x", round=.3) for i, k in enumerate((-1, 1))]]
    # visor: side profile (z, y) and plan (a blunt keel), less the head inside it
    visor = [grp("visor", [side("prof", [(-.016, .118), (.090, .082), (.156, .128), (.136, .178), (.120, .220), (.060, .222), (-.016, .195)], .14, ST),
                           plan("keel", [(-.115, -.03), (.115, -.03), (.110, .055), (.074, .114), (.005, .160), (-.005, .160), (-.074, .114), (-.110, .055)], .0, .4, ST, soft=.012, mode="intersect", blend=.008),
                           ball("round", [0, .165, -.01], [.244, .28, .356], ST, mode="intersect", blend=.008),
                           ball("cavity", [0, .165, -.004], [.200, .236, .244], DK, mode="sub"),
                           box("sight", [0, .192, .11], [.160, slit, .18], DK, mode="sub"),
                           *[box(f"breath{i}", [x, .138, .14], [breath, .046-.12*abs(x-.02), .09], DK, mode="sub", round=.3, mirror="x") for i, x in enumerate((.016, .033, .050, .067))]]),
             grp("brow", [side("prof", [(-.016, .118), (.094, .082), (.161, .130), (.142, .178), (.125, .221), (.060, .222), (-.016, .199)], .14, ST2),
                          plan("keel", [(-.119, -.03), (.119, -.03), (.115, .058), (.078, .118), (.006, .164), (-.006, .164), (-.078, .118), (-.115, .058)], .0, .4, ST2, soft=.012, mode="intersect", blend=.008),
                          ball("round", [0, .165, -.01], [.252, .288, .362], ST2, mode="intersect"),
                          bx("band", -.2, .2, .207, .221, -.02, .25, ST2, mode="intersect"),
                          ball("cavity", [0, .165, -.004], [.200, .236, .244], DK, mode="sub")]),
             bent("ridge", [(0, .092, .100), (0, .128, .1555), (0, .176, .1385), (0, .182, .136)], .0042, ST2, f=.008),
             *[cyl(f"pivot{i}", [k*.116, .170, 0], .0085, .012, BR, axis="x", round=.4) for i, k in enumerate((-1, 1))]]
    return [skull, *collar], visor


@piece("knight_helmet")
def knight_helmet():
    a, v = helm()
    return ("Close helmet 32 cm: skull with raised comb, keeled visor with eye slit and upright breaths on temple pivots, bevor, flared collar plate",
            [layer("Steel", "steel", a, hollow=True), layer("Steel_visor", "steel", v, hollow=True)],
            {"mount": "surface", "parts": {"visor": part(["Steel_visor"], "hinge", [0, .170, 0], [1, 0, 0])},
             "sockets": {"worn": {"fits": "head", "at": [0, .03, 0], "size": .18}}})


# ---------------------------------------------------------------- gauntlet
# hand frame as human_kit.hand(): wrist at y 0, fingers +y, back of the hand -z, thumb -x
POSE = dict(index=(-6, 8, 20, 12), middle=(0, 12, 26, 14), ring=(6, 16, 30, 16), little=(13, 20, 34, 18))


def along(a, b):
    """Rotation [x, 0, z] that turns +y onto the way from a to b."""
    d = [b[i]-a[i] for i in range(3)]; l = math.hypot(*d); d = [v/l for v in d]
    return [round(math.degrees(math.asin(max(-1, min(1, d[2])))), 2), 0, round(math.degrees(math.atan2(-d[0], d[1])), 2)]


def lamella(n, p, q, r0, r1, c, extra=.0035, keep=.7, lip=.004, flare=.0022):
    """Plate over a finger bone: covers the back, its far edge raised; the palm side is cut away."""
    l = math.dist(p, q)
    return grp(n, [lathe("l", [0, 0, 0], [[r0+extra-.0012, -.002], [r1+extra, l*.55], [r1+extra+flare, l+lip]], c),
                   box("palm", [0, l/2, r0*keep+.02], [.06, l+.05, .04], c, mode="sub")], at=P(*p), rotate=along(p, q))


def gauntlet_shapes():
    skin, _ = hand(LE, LE, POSE)
    steel = []
    for name, (at, bones, k) in FINGERS.items():
        spread, *bends = POSE[name]; p, a = list(at), 0; rad = [.0112*k, .0101*k, .0091*k, .0078*k]; pts = [p]
        for l, bend in zip(bones, bends):
            a += bend; d = (sn(spread)*cs(a), cs(spread)*cs(a), sn(a)); p = [p[i]+d[i]*l for i in range(3)]; pts.append(p)
        mid = [(pts[0][i]+pts[1][i])/2 for i in range(3)]; chain = [(pts[0], mid, rad[0]+.0006, rad[0]), (mid, pts[1], rad[0], rad[1]), (pts[1], pts[2], rad[1], rad[2]), (pts[2], pts[3], rad[2], rad[3])]
        for j, (s, e, r0, r1) in enumerate(chain):
            steel.append(lamella(f"{name}{j}", s, e, r0, r1, ST if j % 2 == 0 else "#aeb3b9", extra=.0044+(0 if j != 3 else -.0006), lip=.0035 if j < 3 else .001, flare=.0022 if j < 3 else -.001))
        steel.append(ball(f"tip_{name}", P(*[pts[3][i]-(pts[3][i]-pts[2][i])*.1 for i in range(3)]), [2*rad[3]+.006]*3, ST))
        steel.append(ball(f"gad_{name}", [at[0], at[1]-.004, at[2]-.0175], [.019, .024, .016], ST, blend=0))
        steel.append(ball(f"gadstud_{name}", [at[0], at[1]-.004, at[2]-.0255], .0055, BR))
    # thumb: three plates
    t = [(-.0215, .0120, .0060), (-.0460, .0470, .0130), (-.0650, .0760, .0160), (-.0770, .1030, .0170)]
    for j, (r0, r1) in enumerate(((.0150, .0128), (.0124, .0112), (.0114, .0088))):
        steel.append(grp(f"th{j}", [lathe("l", [0, 0, 0], [[r0+.0022, 0], [r1+.0028, math.dist(t[j], t[j+1])*.6], [r1+.0052, math.dist(t[j], t[j+1])+.002]], ST),
                                    box("palm", [.022, .02, .022], [.03, .09, .03], ST, mode="sub", rotate=[0, -45, 0])], at=P(*t[j]), rotate=along(t[j], t[j+1])))
    steel.append(ball("tip_thumb", t[3], .0235, ST))
    # back of the hand: three lames and the knuckle bar, the palm left bare
    def over(n, y0, y1, x0, hw, top, c):
        half = lambda nm, w, z, a, b: ell(nm, [x0, (a+b)/2, -.002], [2*w+.008, b-a, 2*z+.008], c)
        return grp(n, [half("o", hw, top, y0, y1), half("edge", hw+.002, top+.0022, y1-.006, y1),
                       box("palm", [x0, (y0+y1)/2, .0235], [.14, y1-y0+.03, .045], c, mode="sub")])
    steel += [over("w1", -.034, -.006, 0, .033, .022, "#aeb3b9"), over("m0", -.012, .020, 0, .039, .020, ST), over("m1", .014, .046, .001, .043, .019, "#aeb3b9"), over("m2", .040, .074, .0015, .046, .018, ST),
              grp("knuckles", [bent("bar", [(-.038, .076, -.011), (-.012, .086, -.0175), (.010, .083, -.017), (.036, .071, -.011)], .0075, ST2, f=.01)]),
              *[ball(f"mr{i}{k}", [s*w, y, -.008], .0065, BR) for i, (y, w) in enumerate(((.016, .039), (.042, .043), (.068, .0465))) for k, s in enumerate((-1, 1))]]
    # flared cuff with turned edge and rivets
    cuff = [grp("cuff", [lathe("o", [0, 0, 0], [[.054, -.135], [.046, -.100], [.0395, -.060], [.036, -.040], [.0375, -.026]], ST),
                         lathe("i", [0, 0, 0], [[.0505, -.143], [.043, -.100], [.036, -.060], [.032, -.040], [.032, -.018]], DK, mode="sub")]),
            torus("turn", [0, -.135, 0], .054, .0055, ST2), torus("band", [0, -.110, 0], .0492, .0028, ST2), torus("wrist", [0, -.032, 0], .037, .0032, ST2),
            bent("crease", [(0, -.132, -.053), (0, -.100, -.0458), (0, -.060, -.0392), (0, -.038, -.0365)], .003, ST2, f=.01),
            *[ball(f"cr{i}", P(.0505*sn(a), -.122, .0505*cs(a)), .008, BR) for i, a in enumerate(range(20, 360, 40))]]
    return skin, steel+cuff


@piece("gauntlet")
def gauntlet():
    # right gauntlet 35 cm, lying palm down on its cuff rim and fingers: fingers to +x, thumb to +z
    skin, steel = gauntlet_shapes()
    skin.append(cyl("sleeve", [0, -.016, 0], .0245, .04, LE, round=.3))
    lay = lambda n, s: grp(n, s, at=[-.025, .0595, 0], rotate=[90, 90, 0])
    return ("Plate gauntlet 35 cm: flared cuff with turned edge and rivets, wrist and hand lames, studded knuckle plate, four plates to a finger, leather glove",
            [layer("Steel", "steel", [lay("steel", steel)]), layer("Leather", "leather", [lay("glove", skin)])], {"mount": "surface"})


# ---------------------------------------------------------------- suit of armour
def lame_dome(n, at, d, ycut, c, edge=ST2, tilt=0):
    """Upper part of an ellipsoid as a plate with a proud lower edge."""
    rx, ry, rz = d[0]/2, d[1]/2, d[2]/2; q = math.sqrt(max(0, 1-(ycut/ry)**2))
    return grp(n, [grp("d", [ball("b", [0, 0, 0], d, c), box("cut", [0, ycut-.3, 0], [.6, .6, .6], c, mode="sub")]),
                   ell("lip", [0, ycut+.006, 0], [2*rx*q+.02, .016, 2*rz*q+.02], edge)], at=at, rotate=[0, 0, tilt])


def hoop(n, y0, y1, w0, d0, c, z=0, **k):
    """Elliptic band, its lower edge 1 cm proud."""
    return grp(n, [ell("b", [0, (y0+y1)/2, z], [w0, y1-y0, d0], c), ell("lip", [0, y0+.011, z], [w0+.022, .022, d0+.022], ST2)], **k)


@piece("suit_of_armor")
def suit_of_armor():
    # 1.86 m with its base. soles y .06, ankle .15, knee .57, hip .98, waist 1.12, breast 1.38, neck 1.53, comb 1.85. 0.62 m across the pauldrons
    L = .125   # leg centre
    steel, lea = [], []
    # sabaton: heel, three lames, pointed toe
    sab = [ball("heel", [0, .100, -.015], [.115, .10, .12], ST), ball("instep", [0, .105, .035], [.118, .092, .12], ST), ball("l1", [0, .092, .085], [.122, .078, .085], ST2, blend=.004),
           ball("l2", [0, .086, .120], [.108, .068, .080], ST), ball("l3", [0, .081, .150], [.092, .058, .075], ST2),
           spl("point", [[0, .084, .150, .040], [0, .076, .200, .022], [0, .072, .238, .009]], ST, blend=.008),
           box("sole", [0, .02, .08], [.4, .08, .6], ST, mode="sub")]
    greave = [lathe("shin", [0, 0, 0], [[.044, .125], [.042, .19], [.051, .27], [.066, .38], [.067, .43], [.053, .51], [.054, .535]], ST),
              ball("calf", [0, .385, -.022], [.118, .21, .112], ST, blend=.035),
              bent("ridge", [(0, .14, .040), (0, .20, .042), (0, .30, .055), (0, .39, .064), (0, .50, .052)], .006, ST, f=.05, blend=.006),
              torus("ankle", [0, .140, 0], .047, .009, ST2), torus("top", [0, .525, 0], .054, .007, ST2)]
    knee = [ball("cop", [0, .575, .022], [.128, .125, .125], ST), ball("point", [0, .575, .062], [.07, .075, .06], ST, blend=.02),
            ell("wing", [.066, .575, -.006], [.118, .016, .100], ST, axis="x", round=.3), ell("wingrim", [.072, .575, -.006], [.078, .010, .064], ST2, axis="x"),
            torus("lame_up", [0, .632, 0], .060, .012, ST2), torus("lame_dn", [0, .522, 0], .057, .011, ST2), ball("rivet", [0, .575, .090], .018, BR)]
    thigh = [lathe("cuisse", [0, 0, 0], [[.058, .625], [.064, .70], [.082, .86], [.085, .92]], ST), bent("ridge", [(0, .64, .055), (0, .76, .071), (0, .90, .083)], .006, ST, f=.05, blend=.006),
             torus("top", [0, .715, 0], .068, .006, ST2)]
    steel.append(grp("legs", sab+greave+knee+thigh, at=[L, 0, 0], mirror="x"))
    lea.append(grp("hose", [rod("shin", [0, .12, 0], [0, .57, 0], .038, LE), rod("thigh", [0, .57, 0], [-.025, 1.0, 0], .052, LE)], at=[L, 0, 0], mirror="x"))
    lea.append(ball("seat", [0, .99, -.005], [.30, .16, .19], LE))
    # fauld of three hoops and two tassets over the thighs
    steel += [hoop("fauld0", .965, 1.020, .365, .262, ST), hoop("fauld1", 1.010, 1.062, .338, .244, ST), hoop("fauld2", 1.052, 1.100, .310, .226, ST),
              ell("belt", [0, 1.112, 0], [.305, .032, .226], ST2)]
    def panel(n, y0, y1, w, d, c):
        # one lame of a tasset: front of an elliptic ring, split at the middle, outer corner rounded off
        return grp(n, [ell("o", [0, (y0+y1)/2, 0], [w, y1-y0, d], c), ell("i", [0, (y0+y1)/2, 0], [w-.03, y1-y0+.05, d-.03], c, mode="sub"),
                       bx("front", .022, .185, y0-.1, y1+.1, .03, .3, c, round=.0, mode="intersect")])
    tasset = [grp("tassets", [panel("t0", .915, .985, .392, .284, ST), panel("t1", .862, .928, .404, .298, "#aeb3b9"), panel("t2", .800, .875, .416, .312, ST),
                              panel("hem", .800, .818, .430, .326, ST2), ball("strap", [.095, .965, .133], .022, BR)], mirror="x")]
    steel += tasset
    # breastplate and backplate: waist, full chest, central ridge
    front_o = [(-.138, 1.11), (.138, 1.11), (.185, 1.27), (.190, 1.38), (.150, 1.49), (-.150, 1.49), (-.190, 1.38), (-.185, 1.27)]
    side_o = [(-.100, 1.11), (.096, 1.11), (.142, 1.26), (.142, 1.33), (.092, 1.49), (-.092, 1.49), (-.128, 1.36)]
    cuir = grp("cuirass", [poly("front", front_o, -.2, .2, ST, soft=.02), side("side", side_o, .25, ST, mode="intersect", blend=.03),
                           plan("ridge", [(-.215, -.02), (-.17, -.13), (.17, -.13), (.215, -.02), (.16, .085), (0, .152), (-.16, .085)], 1.0, 1.6, ST, soft=.012, mode="intersect", blend=.014),
                           ball("arm_l", [.225, 1.42, 0], [.11, .17, .17], ST, mode="sub", mirror="x"),
                           box("flank_line", [0, 1.135, 0], [.6, .008, .5], DK, mode="seam", blend=.006)])
    steel += [cuir, bent("neckroll", [(-.11, 1.468, .075), (-.05, 1.455, .102), (0, 1.450, .110), (.05, 1.455, .102), (.11, 1.468, .075)], .010, ST2, f=.03),
              bent("keel", [(0, 1.12, .097), (0, 1.27, .144), (0, 1.34, .141), (0, 1.445, .110)], .008, ST, f=.05, blend=.008),
              lathe("gorget", [0, 0, 0], [[.130, 1.475], [.108, 1.505], [.088, 1.53], [.084, 1.55]], ST), torus("gorget_edge", [0, 1.482, 0], .128, .008, ST2)]
    # pauldrons in lames
    steel.append(grp("pauldron", [lame_dome("p0", [.236, 1.435, 0], [.175, .165, .215], -.012, ST, tilt=-22), lame_dome("p1", [.252, 1.398, 0], [.160, .140, .195], -.012, "#aeb3b9", tilt=-28),
                                  lame_dome("p2", [.263, 1.362, 0], [.142, .120, .170], -.016, ST, tilt=-30), ball("riv", [.232, 1.445, .103], .022, BR)], mirror="x"))
    sh, el, wr = (.262, 1.38, -.004), (.300, 1.150, -.016), (.322, .925, .012)
    def limb(n, a, b, r0, rm, r1, c):
        l = math.dist(a, b); d = [(b[i]-a[i])/l for i in range(3)]
        return grp(n, [lathe("t", [0, 0, 0], [[r0, 0], [rm, l*.3], [r1, l]], c)], at=P(*a), rotate=along(a, b))
    elbow = [ball("cop", [el[0], el[1], el[2]-.008], [.108, .112, .112], ST), ball("point", [el[0]+.004, el[1], el[2]-.048], [.06, .065, .062], ST, blend=.018),
             ell("wing", [el[0]+.054, el[1], el[2]+.006], [.106, .016, .098], ST, axis="x", round=.3), ell("wingrim", [el[0]+.060, el[1], el[2]+.006], [.066, .010, .060], ST2, axis="x"),
             ball("rivet", [el[0]+.064, el[1], el[2]+.006], .018, BR)]
    steel.append(grp("arm", [limb("rere", [.264, 1.34, -.006], [.296, 1.19, -.014], .050, .052, .046, ST), *elbow,
                             limb("vam", [.303, 1.115, -.012], [.320, .945, .010], .048, .054, .036, ST),
                             limb("lame_u", [.292, 1.212, -.015], [.297, 1.185, -.016], .054, .054, .056, ST2), limb("lame_d", [.301, 1.125, -.015], [.304, 1.096, -.012], .056, .054, .052, ST2),
                             limb("wristband", [.318, .962, .007], [.320, .940, .010], .042, .042, .042, ST2)], mirror="x"))
    lea.append(grp("sleeve", [rod("u", list(sh), list(el), .038, LE), rod("f", list(el), list(wr), .030, LE)], mirror="x"))
    skin, plates = gauntlet_shapes()
    hang = lambda n, s: grp(n, [grp("g", s, rotate=[180, 0, 0])], at=[.322, .915, .012], rotate=[0, 90, 0])
    steel.append(grp("hands", [hang("p", plates)], mirror="x"))
    lea.append(grp("gloves", [hang("s", skin)], mirror="x"))
    a, v = helm(slit=.017, breath=.011)
    steel.append(grp("helm_skull", a, at=[0, 1.533, .004]))
    wood = [bx("plinth", -.29, .29, 0, .036, -.19, .30, "#7a4f2e", round=.1), bx("top", -.265, .265, .03, .062, -.165, .275, "#8d5d37", round=.15)]
    return ("Standing suit of plate armour 1.86 m on a low wooden base: close helmet, gorget, ridged breastplate, fauld, tassets, lamed pauldrons, elbow and knee cops with wings, gauntlets, greaves and pointed sabatons",
            [layer("Steel", "steel", steel, hollow=True), layer("Steel_visor", "steel", [grp("helm_visor", v, at=[0, 1.533, .004])], hollow=True),
             layer("Leather", "leather", lea, hollow=True), layer("Wood", "oak", wood, finish="varnished")])


# ---------------------------------------------------------------- magic things
@piece("genie_bottle")
def genie_bottle():
    # stoppered bottle 32 cm: ringed foot, fat belly, long neck, flared lip, onion stopper
    G, G2, J = "#b8913f", "#8a6a2c", "#8a2f86"
    body = shell("bottle", [[.058, 0], [.060, .012], [.034, .026], [.032, .034], [.062, .052], [.086, .082], [.090, .104], [.078, .132], [.048, .160], [.026, .178], [.020, .198], [.021, .240], [.036, .262]], .006, G, floor=.012)
    bands = [torus("b0", [0, .012, 0], .059, .0055, G2), torus("b1", [0, .030, 0], .033, .0045, G2), torus("b2", [0, .070, 0], .078, .0045, G2), torus("b3", [0, .138, 0], .072, .0045, G2),
             torus("b4", [0, .180, 0], .0255, .0045, G2), torus("b5", [0, .236, 0], .022, .004, G2), torus("lip", [0, .261, 0], .0345, .0042, G2)]
    flutes = [grp(f"flute{i}", [spl("f", [[0, .048, .058, .0045], [0, .068, .0755, .0048]], G2)], rotate=[0, a, 0]) for i, a in enumerate(range(0, 360, 30))]
    flutes += [grp(f"petal{i}", [spl("f", [[0, .142, .070, .0055], [0, .160, .048, .0045], [0, .174, .031, .0035]], G2)], rotate=[0, a, 0]) for i, a in enumerate(range(0, 360, 30))]
    gems = [grp(f"set{i}", [ball("bezel", [0, .104, .089], [.034, .044, .012], G2), ball("gem", [0, .104, .095], [.024, .033, .014], J)], rotate=[0, a, 0]) for i, a in enumerate((0, 90, 180, 270))]
    stopper = [lathe("plug", [0, 0, 0], [[.015, .236], [.017, .262], [.027, .266], [.027, .272], [.012, .277], [.022, .290], [.024, .298], [.016, .310], [.006, .318], [.004, .326]], G),
               ball("knob", [0, .329, 0], .015, J)]
    return ("Genie bottle 34 cm: brass, ringed foot, fluted belly with four set stones, long neck, onion-shaped stopper",
            [layer("Brass", "brass", [body, *bands, *flutes, *[g["children"][0] and grp(g["name"]+"b", [g["children"][0]], rotate=g["rotate"]) for g in gems]]),
             layer("Gem", "gemstone", [grp(g["name"], [g["children"][1]], rotate=g["rotate"]) for g in gems]), layer("Brass_stopper", "brass", stopper)],
            {"mount": "surface", "parts": {"stopper": part(["Brass_stopper"], "loose")}})


@piece("portal")
def portal():
    # stone gate ring 3.2 m on three half-round steps; a pane of swirling glass stands in it
    S0, S1, S2 = "#8f8b7e", "#7d796d", "#a09b8c"
    C, R0, R1 = 1.85, 1.15, 1.55
    stones = []
    for i in range(12):
        a = i*30
        stones.append(grp(f"v{i}", [grp("w", [cyl("o", [0, 0, 0], R1+(.02 if i % 3 == 0 else 0), .46+(.06 if i % 2 == 0 else 0), (S0, S1, S2)[i % 3], axis="z"), cyl("i", [0, 0, 0], R0, 1, S1, axis="z", mode="sub"),
                                             plane("a", (math.cos(math.radians(14.6)), -math.sin(math.radians(14.6)), 0), 0, S1, size=2),
                                             plane("b", (-math.cos(math.radians(14.6)), -math.sin(math.radians(14.6)), 0), 0, S1, size=2)])], at=[0, C, 0], rotate=[0, 0, a]))
        stones.append(grp(f"boss{i}", [box("tablet", [0, 1.35, .235], [.20, .24, .09], S2, round=.08), box("sunk", [0, 1.35, .29], [.09, .12, .05], S1, mode="sub", rotate=[0, 0, 45])], at=[0, C, 0], rotate=[0, 0, a]))
    stones.append(cyl("backing", [0, C, 0], R0+.14, .30, S1, axis="z"))
    stones[-1] = grp("inner", [cyl("o", [0, C, 0], R0+.10, .30, S1, axis="z"), cyl("i", [0, C, 0], R0-.02, 1, S1, axis="z", mode="sub")])
    steps = [grp("steps", [cyl("s0", [0, .09, 0], 1.55, .18, S1, round=.04), cyl("s1", [0, .26, 0], 1.25, .18, S2, round=.04), cyl("s2", [0, .43, 0], .95, .18, S0, round=.04),
                           box("cut", [0, .3, -1.6], [4, 1, 2.6], S0, mode="sub"), box("joint", [0, .3, 0], [.03, 1, 4], S0, mode="seam", blend=.02, repeat=lin(5, 1, 1, .62, 0, 0))]),
             bx("foot", .98, 1.62, 0, .62, -.30, .30, S1, round=.08, mirror="x"), bx("foot2", 1.06, 1.52, .55, .98, -.26, .26, S0, round=.1, mirror="x")]
    pane = [cyl("pane", [0, C, 0], R0+.02, .10, "#4a3c9a", axis="z")]
    arms = []
    cols = ("#8f6fd8", "#5fb4e8", "#c9a8ee")
    for k in range(6):
        pts = []
        for j in range(4):
            r, th = 1.10-j*.33, math.radians(k*60+j*62)
            pts.append([r*math.cos(th), C+r*math.sin(th), .05, .085-j*.018])
        for z, side_ in ((.05, "f"), (-.05, "b")):
            arms.append(grp(f"inlay{k}{side_}", [spl("arm", [[p[0], p[1], z*.7, p[3]] for p in pts], cols[k % 3]), bx("flat", -2, 2, 0, 4, -.063, .063, cols[k % 3], mode="intersect")]))
    eye = [ball("eye", [0, C, 0], [.22, .22, .15], "#2b2260")]
    return ("Magic portal 3.4 m: ring of twelve carved stones on half-round steps, a pane of swirling violet and blue glass",
            [layer("Stone", "stone", stones+steps), layer("Stained_glass", "stained_glass", pane+arms+eye)], {"setting": ["garden", "palace"]})


@piece("voodoo_doll")
def voodoo_doll():
    # 24 cm sacking doll sitting, legs forward; big round head, stitched seams, button eyes, five pins
    C, C2, TH, HAIR = "#b9986a", "#a98759", "#4a3424", "#8a6a3c"
    body = [ball("belly", [0, .066, -.004], [.092, .104, .074], C), ball("chest", [0, .100, -.008], [.078, .070, .062], C, blend=.025),
            ball("head", [0, .178, 0], [.102, .098, .088], C, blend=.010), rod("neck", [0, .12, -.008], [0, .15, -.004], .022, C, blend=.012),
            spl("arm", [[.030, .112, -.006, .022], [.066, .094, 0, .020], [.094, .068, .012, .021]], C, blend=.012, mirror="x"),
            spl("leg", [[.028, .040, 0, .028], [.052, .027, .044, .025], [.064, .028, .092, .027]], C, blend=.014, mirror="x"),
            box("floor", [0, -.05, 0], [.5, .1, .5], C, mode="sub")]
    def stitch(n, at, l, w, rz, yaw=0, pitch=0):
        return grp(n, [rod("run", [0, -l/2, 0], [0, l/2, 0], .0016, TH), *[rod(f"x{i}", [-w, y-.003, 0], [w, y+.003, 0], .0016, TH) for i, y in enumerate((-l*.3, 0, l*.3))]], at=at, rotate=[pitch, yaw, rz])
    thread = [stitch("seam", [-.003, .078, .0335], .058, .008, 8, pitch=-8), stitch("armL", [.064, .095, .0195], .022, .008, 62), stitch("armR", [-.064, .095, .0195], .022, .008, -62),
              stitch("legL", [.053, .052, .048], .024, .010, 75, pitch=-60), stitch("legR", [-.053, .052, .048], .024, .010, -75, pitch=-60),
              rod("mouth", [-.022, .1575, .0425], [0, .1565, .0462], .0019, TH, mirror="x"), *[rod(f"m{i}", [x, .151, .0405], [x, .164, .0410], .0016, TH) for i, x in enumerate((-.015, -.005, .005, .015))]]
    for x in (-.021, .021):
        thread += [cyl(f"button{x}", [x, .187, .0410], .0125, .006, "#5a3c28", axis="z", round=.3), torus(f"brim{x}", [x, .187, .044], .0095, .0022, TH, axis="z"),
                   box(f"cross{x}", [x, .187, .0448], [.010, .0025, .002], C2, rotate=[0, 0, 45]), box(f"cross2{x}", [x, .187, .0448], [.010, .0025, .002], C2, rotate=[0, 0, -45])]
    rnd = random.Random(4)
    hair = [rod(f"h{i}", [x*.6, .220, z], [x*1.35+rnd.uniform(-.006, .006), .248+rnd.uniform(-.008, .008), z*1.6], .0024, HAIR, round_=.8) for i, (x, z) in enumerate((x, z) for x in (-.024, -.012, 0, .012, .024) for z in (-.010, .008))]
    thread.append(stitch("back", [0, .085, -.0425], .060, .008, -6, pitch=4))
    heart = [ball("patch", [.012, .098, .0255], [.022, .022, .012], "#9c3b32")]
    pins, heads = [], []
    for i, (a, b, col) in enumerate((((.040, .110, .012), (.085, .150, .040), "#c43b30"), ((-.035, .108, .012), (-.084, .146, .036), "#e8e4da"), ((.022, .050, .028), (.084, .068, .108), "#e8e4da"),
                                     ((.012, .097, .028), (.018, .112, .078), "#c43b30"))):
        pins.append(rod(f"pin{i}", a, b, .0016, "#c8ccd2")); heads.append(ball(f"pinhead{i}", b, .010, col))
    return ("Voodoo doll 25 cm: stitched sacking doll sitting with legs forward, button eyes, sewn mouth, straw tuft, red heart patch and coloured pins",
            [layer("Cloth", "canvas", body, hollow=False), layer("Cloth_patch", "cotton", heart), layer("Cotton_thread", "cotton", thread), layer("Straw", "straw", hair),
             layer("Steel", "steel", pins), layer("Plastic", "plastic", heads)],
            {"mount": "surface", "sockets": {"head": {"takes": "head", "at": [0, .20, 0], "size": .10}}})


# ---------------------------------------------------------------- gems and treasure
def point_crystal(n, base, rx, rz, r, h, cols, turn=0):
    """Six-sided quartz point from `base`, leaning rx/rz degrees, its tip cut by six faces."""
    pl = []
    for i in range(6):
        a = math.radians(i*60+30); t = math.radians(52)
        pl.append(plane(f"p{i}", (math.sin(a)*math.sin(t), math.cos(t), math.cos(a)*math.sin(t)), math.cos(t)*h, cols[i % len(cols)], size=2*h))
    return grp(n, [grp("yaw", [S("polygon", "shaft", [0, h/2-.01, 0], [2*r, h+.02, 2*r], cols[0], points=6), *pl], rotate=[0, turn, 0])], at=P(*base), rotate=[rx, 0, rz])


@piece("amethyst")
def amethyst():
    # cluster 17 cm: grey rock foot, pale quartz bed, a dozen violet points fanning out
    V = ("#a873d6", "#c293ea", "#9560c4"); P2 = ("#cfaaee", "#e2c8f6", "#bd96e0")
    rock = [grp("rock", [ball("m", [0, .006, 0], [.160, .062, .122], "#6e655e"), box("floor", [0, -.05, 0], [.4, .1, .4], "#6e655e", mode="sub"),
                         *[plane(f"f{i}", (math.sin(i*1.3), .25+.5*(i % 2), math.cos(i*1.3)), .056+.008*(i % 3), "#7b716a", at=(0, 0, 0)) for i in range(8)]]),
            ball("bed", [0, .030, 0], [.130, .040, .098], "#d9d2e2")]
    big = [point_crystal("c0", (-.004, .030, -.012), -4, 2, .025, .122, V), point_crystal("c1", (-.040, .030, .002), 6, 30, .019, .080, V, 17), point_crystal("c2", (.036, .028, -.004), 2, -34, .020, .086, V, 8),
           point_crystal("c3", (.014, .030, .020), 26, -8, .015, .052, P2, 25), point_crystal("c4", (-.020, .030, .024), 30, 14, .013, .046, V, 40), point_crystal("c5", (.048, .022, .018), 24, -46, .012, .044, P2, 5),
           point_crystal("c6", (-.052, .022, .020), 26, 50, .012, .040, P2, 33), point_crystal("c7", (.004, .028, -.038), -34, -6, .016, .058, P2, 11), point_crystal("c8", (-.036, .024, -.028), -30, 36, .013, .046, V, 3),
           point_crystal("c9", (.040, .024, -.030), -28, -38, .013, .048, V, 20)]
    small = [point_crystal(f"s{i}", (.060*math.sin(i*.55), .018, .042*math.cos(i*.55)), 38*math.cos(i*.55), -38*math.sin(i*.55), .0085, .030+.006*(i % 2), (V, P2)[i % 2], i*13) for i in range(11)]
    return "Amethyst cluster 17 cm: violet six-sided points fanning out of a quartz bed on a lump of grey rock", [layer("Crystal", "crystal", [grp("cluster", big+small+[box("floor", [0, -.05, 0], [.4, .1, .4], "#8a58b8", mode="sub")])]), layer("Stone", "stone", rock)], {"mount": "surface"}


def brilliant(n, R, cols, at=(0, 0, 0), rotate=None, fine_=True, table=.33, fold=8):
    """Round brilliant of radius R: table, crown facets, a thin girdle, pavilion to the culet. y 0 is the girdle."""
    pl = [plane("table", (0, 1, 0), table*R, cols[1], size=2*R)]
    def ring_(tag, k, off, tilt, rho, y0, up, shade):
        for i in range(k):
            a = math.radians(360/k*i+off); t = math.radians(tilt); g = (math.sin(t)*math.sin(a), up*math.cos(t), math.sin(t)*math.cos(a))
            pl.append(plane(f"{tag}{i}", g, R*(math.sin(t)*rho+math.cos(t)*y0), cols[(i+shade) % len(cols)], size=2*R))
    ring_("c", fold, 0, 36, 1.0, .03, 1, 0); ring_("p", fold, 0, 41, 1.0, .03, -1, 2)
    if fine_: ring_("s", 8, 22.5, 24, .84, .19, 1, 1); ring_("g", 16, 11.25, 42, 1.0, .02, 1, 2); ring_("q", 16, 11.25, 44, .99, .03, -1, 0)
    g = grp(n, [S("polygon", "stock", [0, -.2*R, 0], [2*R, 1.5*R, 2*R], cols[0], points=16), *pl], at=P(*at))
    if rotate: g["rotate"] = rotate
    return g


@piece("sapphire")
def sapphire():
    # round cut stone 16 mm, resting on a pavilion facet so its table faces up and to the front
    R = .008
    g = brilliant("stone", R, ("#1c3fa8", "#2f62d4", "#10266e", "#4a86e8"))
    t = math.radians(41); low = R*(math.sin(t)+.03*math.cos(t))
    g = grp("set", [g], at=[0, round(low, 6), 0], rotate=[41, 0, 0])
    return "Sapphire 16 mm: deep blue round brilliant with table, crown and pavilion facets, tipped on one pavilion facet", [layer("Gemstone", "gemstone", [g])], {"mount": "surface"}


@piece("opal")
def opal():
    # oval cabochon 20 x 14 x 8 mm with a flat back, patches of fire in the surface
    W = "#bfe0e0"
    body = grp("stone", [ball("dome", [0, .0018, 0], [.020, .0124, .0142], W), box("back", [0, -.01, 0], [.04, .02, .03], W, mode="sub")])
    patches = []
    # patches: (degrees round the stone, degrees up from the girdle, length, width in tenths of mm)
    for k, (col, spots) in enumerate((("#efb98a", ((20, 62, 34, 18), (150, 28, 30, 16), (265, 45, 36, 14))), ("#a9dfa6", ((75, 30, 34, 15), (200, 60, 30, 17), (325, 22, 28, 14))),
                                      ("#86c2e6", ((55, 75, 30, 20), (110, 50, 26, 14), (300, 55, 34, 16), (230, 20, 30, 13))), ("#eee1a2", ((350, 48, 28, 14), (175, 72, 24, 13), (100, 16, 30, 12))))):
        marks = []
        for i, (az, el, lx, wz) in enumerate(spots):
            y = .0018+.0062*sn(el); x, z = .010*cs(el)*cs(az), .0071*cs(el)*sn(az)
            marks += [ball(f"s{i}", P(x, y, z), [lx/10000, .0034, wz/11000], col, rotate=[0, az*1.7 % 180, 0]), ball(f"t{i}", P(x+.0014*cs(az+70), y-.0002, z+.0012*sn(az+70)), [wz/11000, .003, wz/15000], col)]
        patches.append(grp(f"fire{k}", marks+[ball("skin", [0, .0018, 0], [.02008, .01248, .01428], col, mode="intersect")]))
    return "Opal 20 mm: pale blue oval cabochon with patches of orange, green, blue and yellow fire", [layer("Gemstone", "gemstone", [body, *patches])], {"mount": "surface"}


@piece("pearl")
def pearl():
    return "A single white pearl 11 mm", [layer("Gemstone", "shell", [ball("pearl", [0, .0055, 0], .011, "#f3ece2")], rough=.18, metal=.25)], {"mount": "surface", "depicts": "pearl"}


@piece("pile_of_gems")
def pile_of_gems():
    # heap 16 cm: some twenty cut stones of 2 to 4 cm
    HUE = dict(red=("#c0203c", "#e0506a", "#8c1026"), green=("#139a55", "#48cc86", "#0a6c3a"), blue=("#2556c8", "#5a8ae8", "#173a90"), violet=("#8a78cc", "#b0a2e4", "#6a58a8"),
               yellow=("#e6bc2a", "#f6da68", "#b89014"), white=("#c4d4e4", "#eef4fa", "#98acc4"), orange=("#d8702c", "#eea060", "#a84e16"))
    spots = [(0, .040, -.012, "red", .023), (-.028, .028, -.006, "violet", .020), (.022, .028, -.022, "white", .019), (.004, .030, .016, "red", .017),
             (-.048, .012, -.024, "green", .018), (-.022, .011, -.040, "blue", .016), (.026, .011, -.043, "yellow", .014), (.050, .012, -.018, "white", .018), (.066, .009, -.038, "blue", .012),
             (-.064, .010, .006, "green", .017), (-.032, .013, .022, "yellow", .019), (.028, .015, .022, "green", .021), (.058, .011, .016, "blue", .016), (.076, .009, -.004, "orange", .013),
             (-.074, .008, .032, "red", .013), (-.046, .010, .042, "green", .015), (-.008, .010, .046, "violet", .015), (.018, .009, .050, "red", .013), (.044, .009, .044, "yellow", .014), (-.020, .008, .062, "white", .012)]
    rnd = random.Random(2); stones = []
    for i, (x, y, z, h, r) in enumerate(spots):
        stones.append(brilliant(f"gem{i}", r, HUE[h], at=(x*.86, max(y, r*.62), z*.86), rotate=[rnd.randint(-24, 34), rnd.randint(0, 90), rnd.randint(-28, 28)], fine_=False, table=.38, fold=6))
    return "Pile of gems 17 cm: twenty cut stones, red, green, blue, violet, yellow and clear, heaped", [layer("Gemstone", "gemstone", [grp("heap", stones+[box("floor", [0, -.05, 0], [.6, .1, .6], "#c0203c", mode="sub")])])], {"mount": "surface"}


@piece("gold_pile")
def gold_pile():
    # heap 34 cm: rough nuggets at the back, coins of 4 cm spilled in front
    G, G2, G3 = "#dfae3a", "#c7962a", "#ecc456"
    rnd = random.Random(9); nuggets = []
    for i, (x, y, z, r) in enumerate(((0, .082, -.04, .040), (-.052, .052, -.035, .046), (.040, .050, -.050, .048), (-.010, .045, .005, .040), (-.092, .030, -.020, .040), (.088, .030, -.025, .038),
                                      (-.050, .026, .030, .033), (.045, .030, .012, .036), (-.005, .030, -.085, .040), (-.105, .022, .030, .028), (.010, .085, -.005, .028))):
        d = [2*r*rnd.uniform(.95, 1.2), 1.55*r, 2*r*rnd.uniform(.8, 1.0)]
        nuggets.append(grp(f"n{i}", [ball("m", [0, 0, 0], d, G), ball("lump", P(r*rnd.uniform(-.6, .6), r*.35, r*rnd.uniform(-.4, .6)), [r*1.1]*3, G, blend=.008),
                                     *[plane(f"f{j}", (rnd.uniform(-1, 1), rnd.uniform(-.4, 1), rnd.uniform(-1, 1)), r*rnd.uniform(.72, .88), (G, G2, G3)[j % 3], size=.2) for j in range(7)]], at=P(x, y, z), rotate=[rnd.randint(-20, 20), rnd.randint(0, 180), rnd.randint(-20, 20)]))
    coins = []
    def coin(i, x, y, z, rx=0, rz=0):
        coins.append(grp(f"coin{i}", [cyl("disc", [0, 0, 0], .0215, .0075, G3 if i % 3 else G, round=.15), cyl("field", [0, .0045, 0], .0172, .0035, G2, mode="sub"),
                                      cyl("boss", [0, .0022, 0], .0085, .0028, G3)], at=P(x, y, z), rotate=[rx, i*37, rz]))
    for i, (x, y, z, rx, rz) in enumerate(((.085, .004, .060, 0, 0), (.090, .011, .058, 3, -4), (.045, .004, .075, 0, 0), (.052, .011, .070, -8, 6), (.000, .004, .080, 0, 0), (-.055, .004, .072, 0, 0),
                                           (-.100, .004, .062, 0, 0), (.108, .004, .012, 0, 0), (.120, .004, -.040, 0, 0), (.115, .012, -.035, 4, 8), (.030, .010, .056, 24, 10), (-.030, .010, .052, 28, -14),
                                           (.070, .020, .032, 18, -26), (-.078, .010, .045, 20, 22), (.012, .017, .046, 34, 0), (-.125, .004, -.005, 0, 0), (.065, .004, .100, 0, 0), (-.012, .004, .110, 0, 0))):
        coin(i, x, y, z, rx, rz)
    floor = box("floor", [0, -.05, 0], [.6, .1, .6], G2, mode="sub")
    return "Gold pile 30 cm: rough nuggets heaped with rimmed gold coins spilling in front", [layer("Gold", "gold", [grp("heap", nuggets+coins+[floor])])], {"mount": "surface"}


@piece("silver_bar")
def silver_bar():
    # cast bar 24 x 10 x 6 cm: sloping sides and ends, flat top with a shallow stamped panel
    C, C2 = "#d4d7db", "#c2c6cc"
    bar = grp("bar", [poly("ends", [(-.120, 0), (.120, 0), (.098, .062), (-.098, .062)], -.06, .06, C, soft=.004),
                      side("sides", [(-.052, 0), (.052, 0), (.036, .062), (-.036, .062)], .14, C, mode="intersect", blend=.004),
                      bx("panel", -.070, .070, .0595, .08, -.020, .020, C2, round=.1, mode="sub")], rotate=[0, -25, 0])
    return "Silver bar 24 cm: cast ingot with sloped sides and ends and a shallow stamp panel", [layer("Silver", "silver", [bar])], {"mount": "surface"}


@piece("mine_cart")
def mine_cart():
    # ore tub 1.25 long (z), .84 wide, rim at 1.05; chamfered belly, strapped plates, on a timber frame with four flanged iron wheels
    R_, R2, IR, WD = "#7b5540", "#65493a", "#4c4642", "#6e4c32"
    def outline(g): return [(-.24-g, .40-g), (.24+g, .40-g), (.40+g, .60), (.42+g, 1.02), (-.42-g, 1.02), (-.40-g, .60)]
    def tub_(n, g, gz, c, cav=True):
        kids = [poly("sect", outline(g), -.62-gz, .62+gz, c)]
        if cav: kids.append(poly("in", [(-.21, .435), (.21, .435), (.365, .615), (.385, 1.1), (-.385, 1.1), (-.365, .615)], -.58, .58, R2, mode="sub"))
        return grp(n, kids)
    tub = [tub_("shell", 0, 0, R_)]
    def band(n, z0, z1, c, g=.014): return grp(n, [poly("o", outline(g), z0, z1, c), poly("i", outline(-.02)[:3]+[(.40, 1.2), (-.40, 1.2), outline(-.02)[5]], -1, 1, c, mode="sub")])
    iron = [band(f"strap{i}", z-.028, z+.028, IR) for i, z in enumerate((-.595, -.2, .2, .595))]
    iron += [grp("rim", [bx("o", -.445, .445, .985, 1.055, -.645, .645, IR, round=.05), bx("i", -.385, .385, .9, 1.2, -.58, .58, IR, mode="sub")])]
    for i, z in enumerate((-.595, -.2, .2, .595)):
        iron += [ball(f"riv{i}a", [.435, .92, z], .032, IR, mirror="x"), ball(f"riv{i}b", [.425, .72, z], .032, IR, mirror="x")]
    iron += [ball(f"rimriv{i}", [.444, 1.02, z], .03, IR, mirror="x") for i, z in enumerate((-.52, -.36, -.04, .1, .36, .52))]
    iron += [ball(f"endriv{i}", [x, 1.02, .645], .03, IR, mirror="z") for i, x in enumerate((-.3, -.1, .1, .3))]
    iron.append(grp("handle", [bent("h", [(-.13, .82, .615), (-.13, .82, .68), (.13, .82, .68), (.13, .82, .615)], .016, IR, f=.04), bx("p", -.16, -.10, .79, .85, .61, .632, IR, mirror="x")], mirror="z"))
    wood = [bx("sill", .20, .31, .27, .37, -.70, .70, WD, round=.08, mirror="x"), bx("cross", -.31, .31, .29, .40, -.50, -.38, WD, round=.08), bx("cross2", -.31, .31, .29, .40, .38, .50, WD, round=.08),
            bx("buffer", -.36, .36, .27, .38, .66, .76, WD, round=.1, mirror="z")]
    iron += [cyl("buff", [.18, .325, .772], .045, .03, IR, axis="z", mirror="xz", round=.3), rod("axle", [-.46, .20, .40], [.46, .20, .40], .028, IR, mirror="z"),
             bx("bearing", .21, .30, .18, .29, .35, .45, IR, mirror="xz", round=.15)]
    layers = [layer("Iron_tub", "iron", tub+iron[:5], hollow=True), layer("Iron", "iron", iron[5:]), layer("Wood", "lumber", wood)]
    parts = {}
    for i, (x, z) in enumerate(((.385, .40), (-.385, .40), (.385, -.40), (-.385, -.40))):
        s = 1 if x > 0 else -1
        w = [grp("wheel", [cyl("tread", [x, .20, z], .170, .07, IR, axis="x", round=.1), cyl("flange", [x-s*.040, .20, z], .200, .022, IR, axis="x", round=.2),
                           cyl("dish", [x+s*.05, .20, z], .130, .06, IR, axis="x", mode="sub")]),
             cyl("hub", [x+s*.02, .20, z], .055, .09, "#5d5450", axis="x", round=.2), cyl("cap", [x+s*.07, .20, z], .026, .03, IR, axis="x", round=.4)]
        for a in range(0, 180, 45):
            w.append(box(f"spoke{a}", [x, .20, z], [.035, .27, .035], IR, rotate=[a, 0, 0]))
        layers.append(layer(f"Iron_wheel_{i+1}", "iron", w)); parts[f"wheel_{i+1}"] = part([f"Iron_wheel_{i+1}"], "spin", [x, .20, z], [1, 0, 0])
    return "Mine cart 1.55 m long: hollow riveted ore tub with chamfered belly and end handles on a timber frame, four flanged wheels", layers, {"parts": parts}


@piece("hook_hand")
def hook_hand():
    # pirate's hook 30 cm: brass cup that takes the wrist, rolled mouth, collar, steel hook curving over
    B, B2, H = "#9a7a3c", "#7a5e2e", "#b9bec4"
    cup = shell("cup", [[.062, 0], [.060, .030], [.055, .075], [.042, .105], [.022, .122], [.016, .128]], .007, B, floor=-1)
    cup["children"].append(cyl("close", [0, .2, 0], .004, .02, B, mode="sub"))
    brass = [cup, lathe("cap", [0, 0, 0], [[.040, .102], [.030, .118], [.018, .128], [.017, .136]], B), torus("mouth", [0, .006, 0], .0615, .0058, B2), torus("band", [0, .030, 0], .060, .0042, B2),
             torus("shoulder", [0, .100, 0], .045, .0046, B2), cyl("socket", [0, .140, 0], .020, .018, B2, round=.2)]
    # straight shank, a swan neck into the curve, then the bend over to the point
    way = [(0, .140, .0125), (0, .175, .012)]
    for i in range(1, 7):
        u = i/6; way.append((.060*u*u*(3-2*u), .175+.075*u, .012))
    way += [(.006+.056*cs(a), .250+.058*sn(a), .012-.0095*max(0, a-60)/150) for a in range(15, 211, 15)]
    hook = [fine("hook", [spl("h", [[x, y, 0, r] for x, y, r in way], H)], 10)]
    hook.append(ball("foot", [0, .150, 0], [.032, .018, .032], H))
    return "Hook hand 31 cm: hollow brass wrist cup with rolled mouth and a polished steel hook", [layer("Brass", "brass", brass, hollow=True), layer("Steel", "steel", hook, rough=.25)], {"mount": "surface"}


# ---------------------------------------------------------------- ships
def lens(n, hb, zs, zb, y0, y1, c, **k):
    """Deck outline of a hull from two large circles: half beam hb, bow point at zb, cut square at the transom zs."""
    R = (zb*zb+hb*hb)/(2*hb)
    cur = lambda nm, x, **m: cyl(nm, [x, (y0+y1)/2, 0], R, y1-y0, c, **m)
    return grp(n, [cur("a", R-hb), cur("b", hb-R, mode="intersect"), bx("transom", -hb-.5, hb+.5, y0-1, y1+1, zs, zb+1, c, mode="intersect")], **k)


def strakes(cols, hb, zs, zb, height, n, sheer_at, sheer_r, keel_r, t=.0):
    """Planked hull: n strakes, each wider and longer than the one below and standing a little proud at its lower edge;
    the gunwale dips amidships and rises to both ends, the keel curves up to stem and stern."""
    h = height/n; kids = []
    for i in range(n):
        u = (i+1)/n; wide = math.sqrt(1-(1-u*.92)**2)*.96+.04*u; long_ = .80+.20*math.sqrt(u)
        kids.append(lens(f"s{i}", hb*wide, zs*long_, zb*long_, i*h, (i+1)*h+.02, cols[i % len(cols)]))
        kids.append(lens(f"l{i}", hb*wide+.09, zs*long_-.05, zb*long_+.09, (i+1)*h-.13, (i+1)*h, cols[i % len(cols)]))
    kids.append(cyl("keel_curve", [0, keel_r, 0], keel_r, 20, cols[0], axis="x", mode="intersect"))
    kids.append(cyl("sheer", [0, sheer_at+sheer_r, 0], sheer_r, 20, cols[1], axis="x", mode="sub"))
    return grp(n and "hull", kids)


@piece("noahs_ark")
def noahs_ark():
    # ark 25 m: deep curved planked hull, raised posts at both ends, a gabled deck house, door with a ramp down the right side
    W0, W1, W2, DKW, RF = "#9c6b40", "#8a5a35", "#aa7849", "#3f2a1c", "#7d4f2c"
    HB, ZS, ZB, H = 5.0, -12.0, 12.2, 6.9
    hull = strakes((W0, W1), HB, ZS, ZB, H, 9, 5.05, 40, 26)
    deck = 4.5
    hull["children"] += [grp("hold", [lens("in", HB-.35, ZS+.6, ZB-.9, deck, 9, W2)], mode="sub"),
                       bx("door", 2.9, 7, 3.25, 4.9, -1.0, .6, DKW, mode="sub"),
                       *[bx(f"port{i}", 3.3, 6, 3.75, 4.35, z-.3, z+.3, DKW, mode="sub", mirror="x") for i, z in enumerate((-6.0, -4.2, 3.2, 5.0))]]
    posts = [spl("stem", [[0, 2.1, 9.8, .34], [0, 3.6, 11.7, .34], [0, 6.1, 12.35, .33], [0, 7.5, 12.1, .36]], W1),
             spl("stern", [[0, 2.1, -9.6, .34], [0, 3.6, -11.5, .34], [0, 6.1, -12.15, .33], [0, 7.5, -11.9, .36]], W1),
             ball("knob_f", [0, 7.65, 12.08], [.9, .7, .9], W2), ball("knob_a", [0, 7.65, -11.88], [.9, .7, .9], W2), spl("keel", [[0, 1.75, -9.4, .24], [0, .34, -4.2, .24], [0, .34, 4.2, .24], [0, 1.75, 9.4, .24]], W1)]
    hw, z0, z1, y0, y1, ridge = 3.2, -6.4, 4.6, deck-.1, 7.1, 9.1
    house = [grp("walls", [bx("o", -hw, hw, y0, y1, z0, z1, W2), poly("gable", [(-hw, y1-.01), (hw, y1-.01), (0, ridge-.1)], z0, z1, W2),
                           *[bx(f"board{i}", -hw-.1, -hw+.04, y0, y1, z0+.55+i*.66, z0+.61+i*.66, W1, mode="sub", mirror="x") for i in range(16)],
                           *[bx(f"gboard{i}", -2.25+i*.75, -2.19+i*.75, y0, ridge, z1-.04, z1+.1, W1, mode="sub") for i in range(10)],
                           *[bx(f"win{i}", hw-.3, hw+.3, 5.95, 6.65, z-.35, z+.35, DKW, mode="sub", mirror="x") for i, z in enumerate((-4.8, -2.9, 1.1, 2.9))],
                           bx("frontwin", -.45, .45, 7.1, 7.9, z1-.3, z1+.3, DKW, mode="sub"), bx("frontdoor", -.6, .6, y0, 6.4, z1-.25, z1+.3, DKW, mode="sub"),
                           bx("sidedoor", hw-.35, hw+.3, y0, 6.4, -1.5, -.3, DKW, mode="sub")]),
             *[grp(f"frame{i}", [bx("o", hw-.02, hw+.09, 5.83, 6.77, z-.47, z+.47, W0), bx("i", hw-.1, hw+.2, 5.95, 6.65, z-.35, z+.35, W0, mode="sub")], mirror="x") for i, z in enumerate((-4.8, -2.9, 1.1, 2.9))],
             *[bx(f"corner{i}", hw-.12, hw+.1, y0, y1, z-.14, z+.14, W0, mirror="x") for i, z in enumerate((z0, z1))]]
    slope = math.degrees(math.atan2(ridge-y1, hw)); rl = math.hypot(hw+.55, (hw+.55)*math.tan(math.radians(slope)))
    roof = []
    for k in (1, -1):
        rows = [box(f"row{i}", [0, .05+.0*i, -rl/2+.3+i*rl/6], [.001, .001, .001], RF) for i in range(0)]
        slab = [box("slab", [0, 0, 0], [rl, .2, z1-z0+.9], RF)]
        slab += [box(f"course{i}", [-k*(rl/2-.28-i*(rl/5.4))*1.0, .11, 0], [rl/5.4*.62, .09, z1-z0+.92], (RF, "#6e4426")[i % 2]) for i in range(5)]
        roof.append(grp(f"roof{k}", slab, at=P(k*(hw+.55)/2, ridge-(hw+.55)/2*math.tan(math.radians(slope))+.05, (z0+z1)/2), rotate=[0, 0, round(-k*slope, 2)]))
    roof.append(rod("ridge", [0, ridge+.14, z0-.5], [0, ridge+.14, z1+.5], .17, "#6e4426"))
    ang = math.degrees(math.atan2(3.2, 6.6)); Lr = math.hypot(3.2, 6.6)
    ramp = [grp("ramp", [box("plank", [0, 0, 0], [Lr, .16, 1.5], W0), *[box(f"cleat{i}", [-Lr/2+.4+i*.7, .09, 0], [.16, .1, 1.45], W1) for i in range(10)]],
                at=[3.6+3.3, 1.68, -.2], rotate=[0, 0, round(-ang, 2)])]
    rail = [bx("deckline", -.0, .0, 0, 0, 0, 0, W0)][:0]
    return ("Noah's ark 25 m: deep planked hull curving up to carved stem and stern posts, gabled deck house with shingle courses and windows, side door with a cleated ramp",
            [layer("Wood", "lumber", [hull, *posts], hollow=True), layer("Wood_house", "plywood", house, hollow=True), layer("Wood_roof", "oak", roof), layer("Wood_ramp", "pine", ramp)],
            {"setting": ["harbour"], "mount": "water"})


def sail(n, w, h, z, y, c, belly=.9, holes=()):
    """Square sail bellied forward (+z), 26 cm thick, its foot cut into tatters."""
    R = (w*w/4+belly*belly)/(2*belly)
    kids = [cyl("o", [0, y, z+belly-R], R, h, c, round=0), cyl("i", [0, y, z+belly-R], R-.26, h+1, c, mode="sub"), bx("trim", -w/2, w/2, y-h, y+h, z-.3, z+belly+1, c, mode="intersect")]
    for i, (hx, hy, r) in enumerate(holes):
        kids.append(cyl(f"hole{i}", [hx, y+hy, z+belly], r, 4, c, axis="z", mode="sub"))
    rnd = random.Random(int(w*10+h*7))
    for i in range(int(w/1.1)):
        x = -w/2+.6+i*1.15+rnd.uniform(-.2, .2)
        kids.append(box(f"tatter{i}", [x, y-h/2, z+belly], [rnd.uniform(.5, .8), rnd.uniform(.6, 1.7), 4], c, mode="sub", rotate=[0, 0, 45+rnd.randint(-15, 15)]))
    return grp(n, kids)


@piece("ghost_ship")
def ghost_ship():
    # wreck-grey galleon 25 m hull, 22 m to the truck: tumbled planks, raised stern castle, gun ports, bowsprit, three masts, torn square sails
    H0, H1, TR, DKW, KEEL, CL, CL2 = "#8b948b", "#737c74", "#a9a790", "#232825", "#6f9a93", "#cfc9b4", "#bdb7a2"
    HB, ZS, ZB, H = 3.7, -11.6, 12.0, 6.6
    hull = strakes((H0, H1), HB, ZS, ZB, H, 9, 3.7, 24, 24)
    hull["children"] += [grp("waist", [lens("in", HB-.5, ZS+.5, ZB-1.2, 3.1, 12, H1)], mode="sub")]
    for i, z in enumerate((-7.6, -5.8, -4.0, -2.2, -.4, 1.4, 3.2, 5.0)):
        hull["children"].append(bx(f"port{i}", 2.4, 6, 2.1, 2.8, z-.36, z+.36, DKW, mode="sub", mirror="x"))
    keel = [lens("wash", HB*.0+.01, -9, 9, 0, .01, KEEL)][:0]
    # stern castle and forecastle: walls rising from the hull, windows aft
    castle = [grp("aft", [poly("sect", [(-3.2, 3.0), (3.2, 3.0), (2.75, 6.6), (-2.75, 6.6)], -11.4, -6.6, H0), bx("deck_in", -2.4, 2.4, 6.05, 8, -11.0, -6.9, H1, mode="sub"),
                          *[bx(f"win{i}", x-.3, x+.3, 4.7, 5.6, -11.8, -11.15, DKW, mode="sub") for i, x in enumerate((-1.8, -.6, .6, 1.8))],
                          *[bx(f"swin{i}", 2.3, 4, 4.6, 5.4, z-.3, z+.3, DKW, mode="sub", mirror="x") for i, z in enumerate((-10.2, -9.0, -7.8))]]),
              bx("aftrim", -3.05, 3.05, 4.15, 4.4, -11.55, -6.5, TR), bx("aftrim2", -2.85, 2.85, 6.45, 6.7, -11.5, -6.55, TR),
              grp("aftrim_in", [bx("o", -2.8, 2.8, 6.6, 7.2, -11.4, -6.6, H1), bx("i", -2.55, 2.55, 6.4, 8, -11.15, -6.85, H1, mode="sub")]),
              *[ball(f"lantern{i}", [x, 7.55, -11.25], [.55, .7, .55], TR) for i, x in enumerate((-2.2, 2.2))], *[rod(f"lpost{i}", [x, 6.9, -11.25], [x, 7.4, -11.25], .13, TR) for i, x in enumerate((-2.2, 2.2))]]
    trim = [bent("wale", [(k*x, y, z) for x, y, z in ((1.9, 4.6, -10.6), (3.55, 3.9, -6), (3.78, 3.45, 0), (3.2, 3.85, 6), (.3, 4.75, 11.3))], .16, TR, f=1.2) for k in (1, -1)]
    bow = [rod("bowsprit", [0, 4.0, 9.6], [0, 7.0, 16.0], .22, DKW), spl("stem", [[0, 1.6, 8.8, .25], [0, 2.9, 11.0, .25], [0, 4.9, 12.0, .28]], H1), bx("rudder", -.16, .16, 1.1, 3.4, -11.3, -10.2, H1),
           ball("figure", [0, 4.6, 12.0], [.7, 1.1, .9], TR)]
    masts, sails = [], []
    for name, z, top, sl in (("main", -.8, 21.0, ((8.6, 4.6, 8.6), (6.8, 3.8, 13.9), (4.6, 2.4, 17.9))), ("fore", 6.2, 17.8, ((7.4, 4.0, 8.0), (5.6, 3.4, 12.7), (3.8, 2.0, 16.0))), ("mizzen", -7.6, 16.0, ((5.6, 3.6, 10.0), (4.0, 2.6, 13.8)))):
        masts.append(lathe(f"mast_{name}", [0, 0, z], [[.30, 2.8], [.24, top*.6], [.14, top]], DKW))
        for i, (w, h, y) in enumerate(sl):
            masts.append(grp(f"brace_{name}{i}", [rod("yard", [-w/2-.4, y+h/2, .3], [w/2+.4, y+h/2, .3], .14, DKW)], at=[0, 0, z], rotate=[0, 28, 0]))
            holes = ((-w*.22, .3, .45), (w*.26, -.5, .3)) if (i+len(name)) % 2 == 0 else ((w*.1, -.2, .35),)
            sails.append(grp(f"set_{name}{i}", [grp("at", [sail("s", w, h, .05, 0, CL if i % 2 == 0 else CL2, belly=.75+w*.04, holes=holes)], at=P(0, y, .3))], at=[0, 0, z], rotate=[0, 28, 0]))
    stays = [rod("stay_f", [0, 17.6, 6.2], [0, 7.0, 15.9], .13, DKW), rod("stay_m", [0, 20.6, -.8], [0, 14.0, 6.2], .13, DKW), rod("stay_a", [0, 15.8, -7.6], [0, 7.0, -11.2], .13, DKW),
             rod("shroud_m", [0, 16.0, -.8], [3.6, 3.7, -1.6], .13, DKW, mirror="x"), rod("shroud_f", [0, 13.0, 6.2], [3.0, 3.9, 5.6], .13, DKW, mirror="x")]
    flag = [grp("flag", [poly("f", [(0, 0), (2.4, .2), (1.6, .55), (2.6, .95), (0, 1.1)][:2]+[(2.6, .95), (0, 1.1)], -.13, .13, "#4a4f4c"), box("notch", [2.6, .55, 0], [.8, .8, 1], "#4a4f4c", mode="sub", rotate=[0, 0, 45])], at=[0, 20.0, -.8], rotate=[0, 90, 0])]
    return ("Ghost ship about 28 m: grey planked galleon hull with stern castle and gun ports, bowsprit, three masts, tattered bellied sails and a ragged flag",
            [layer("Wood", "lumber", [hull, *castle, *bow], hollow=True), layer("Wood_trim", "oak", trim), layer("Wood_mast", "pine", masts+stays), layer("Canvas", "canvas", sails), layer("Cloth_flag", "cloth", flag)],
            {"setting": ["harbour"], "mount": "water"})


# ---------------------------------------------------------------- tools
@piece("allen_key")
def allen_key():
    # hex key 15 cm, 10 mm across the corners, lying flat: long arm and short bent end
    C = "#c5c9ce"; r = .0052; y = .0045
    def hexbar(n, a, b):
        l = math.dist(a, b); yaw = math.degrees(math.atan2(b[0]-a[0], b[2]-a[2]))
        return grp(n, [S("polygon", "h", [0, 0, 0], [2*r, l+(.0006 if n.startswith("bend") else 0), 2*r], C, points=6, rotate=[90, 0, 0])], at=P((a[0]+b[0])/2, y, (a[2]+b[2])/2), rotate=[0, round(yaw, 2), 0])
    pts = [(-.062, y, .050), (.022, y, -.034)]
    d, e = (.707, -.707), (.707, .707); R = .012
    p0 = pts[1]; c = (p0[0]+e[0]*R, p0[2]+e[1]*R)
    arc = [(c[0]+R*math.sin(math.radians(a)), y, c[1]+R*math.cos(math.radians(a))) for a in (225, 202.5, 180, 157.5, 135)]
    end = arc[-1]; tip = (end[0]+.707*.030, y, end[2]+.707*.030)
    shapes = [hexbar("long", pts[0], arc[0]), *[hexbar(f"bend{i}", a, b) for i, (a, b) in enumerate(zip(arc, arc[1:]))], *[ball(f"joint{i}", p, r*1.66, C) for i, p in enumerate(arc)], hexbar("short", end, tip)]
    return "Hex key 14 cm: six-sided steel bar bent to a short end, lying flat", [layer("Steel", "steel", shapes, rough=.3)], {"mount": "surface"}


@piece("socket_wrench")
def socket_wrench():
    # ratchet 26 cm lying along x, head to +x with its socket below the drive
    C, C2, K = "#c9ced3", "#a9afb6", "#2c2f33"
    y = .040
    handle = [lathe("grip", [-.130, y, 0], [[.0095, 0], [.0150, .004], [.0150, .012], [.0120, .018], [.0138, .030], [.0138, .075], [.0100, .088], [.0085, .095]], C, axis="x")]
    grip = [lathe("g", [0, 0, 0], [[.009, -.130], [.0150, -.126], [.0150, -.118], [.0118, -.112], [.0140, -.098], [.0140, -.056], [.0118, -.048], [.0100, -.040]], C)]
    steel = [grp("handle", grip, at=[0, y, 0], rotate=[0, 0, -90]), *[grp(f"band{i}", [torus("t", [0, x, 0], .0138, .0018, C2)], at=[0, y, 0], rotate=[0, 0, -90]) for i, x in enumerate((-.096, -.086, -.076, -.066))],
             rod("shank", [-.045, y, 0], [.062, y, 0], .0085, C, round_=.2), spl("neck", [[.040, y, 0, .0085], [.075, y, 0, .0135]], C),
             grp("head", [cyl("disc", [.092, y, 0], .030, .022, C, round=.25), ball("swell", [.072, y, 0], [.042, .022, .038], C, blend=.012),
                          cyl("face", [.092, y+.012, 0], .022, .004, C2, mode="sub")]),
             cyl("drive_cap", [.096, y+.012, 0], .012, .006, C, round=.3), S("polygon", "drive_hole", [.096, y+.016, 0], [.013, .004, .013], K, points=6),
             cyl("switch", [.072, y+.012, 0], .008, .008, C2, round=.3), box("lever", [.068, y+.017, .004], [.018, .005, .006], C2, rotate=[0, 30, 0], round=.4),
             cyl("screw1", [.092, y+.010, .019], .0036, .006, C2, round=.3), cyl("screw2", [.092, y+.010, -.019], .0036, .006, C2, round=.3)]
    socket = [grp("socket", [cyl("body", [.096, .0150, 0], .018, .030, C, round=.1), ring("groove", .012, .016, .020, .0168, C2, at=[.096, 0, 0], mode="sub"),
                             S("polygon", "bore", [.096, 0, 0], [.024, .022, .024], K, points=6, mode="sub")])]
    return "Ratchet socket wrench 26 cm: knurled steel grip, round ratchet head with reversing lever, a socket on the drive", [layer("Steel", "steel", steel, rough=.28), layer("Steel_socket", "steel", socket, rough=.3)], {"mount": "surface", "parts": {"socket": part(["Steel_socket"], "loose")}}


run(__file__)
