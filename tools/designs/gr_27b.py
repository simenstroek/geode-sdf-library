"""Grow sheet 27, rows 3 and 4: a snake, three turtles and twelve insects. All face +z, true life size.
Insects are authored with the body about 1 unit long and shrunk by a group size. No chitin in the vocabulary: horn."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

EYE = "#16130f"


def head_tag(at, size): return {"sockets": {"head": {"takes": "head", "at": P(*at), "size": round(size, 5)}}}


# ------------------------------------------------------------------ insects
def leg(n, coxa, knee, ankle, tip, r, c, c2=None, fat=1.45, spurs=0):
    """One jointed leg: swelling femur, knee, shin, foot with two claws."""
    c2 = c2 or c; mid = [(a+b)/2 for a, b in zip(coxa, knee)]
    d = [b-a for a, b in zip(ankle, tip)]; l = math.hypot(d[0], d[2]) or 1; fx, fz = d[0]/l, d[2]/l
    out = [spl(n+"_femur", [[*coxa, r], [*mid, r*fat], [*knee, r*.85]], c), ball(n+"_knee", knee, r*2.05, c2),
           rod(n+"_shin", knee, ankle, r*.82, c2, round_=1), rod(n+"_foot", ankle, tip, r*.66, c, round_=1),
           ball(n+"_joint", ankle, r*1.75, c)]
    for i, s in enumerate((-1, 1)):
        end = (tip[0]+fx*r*1.7-fz*s*r*1.2, max(tip[1]-r*.2, r*.5), tip[2]+fz*r*1.7+fx*s*r*1.2)
        out.append(rod(f"{n}_claw{i}", tip, end, r*.48, c, round_=1))
    for i in range(spurs):
        t = (i+1)/(spurs+1); p = [a+(b-a)*t for a, b in zip(knee, ankle)]
        out.append(rod(f"{n}_spur{i}", p, (p[0]+r*1.3, p[1]+r*.3, p[2]-r*1.3), r*.45, c2, round_=1))
    return out

def legs(sets, r, c, c2=None, **k):
    """Three legs a side, mirrored: sets = [(coxa, knee, ankle, tip), ...]."""
    kids = []
    for i, s in enumerate(sets): kids += leg(f"leg{i}", *s, r, c, c2, **k)
    return grp("legs", kids, mirror="x")

def wing(n, root, L, W, t, c, vein, yaw=0, pitch=0, roll=0, veins=4):
    """Flat oval wing running back from its root, a few raised veins on it."""
    kids = [S("cylinder", n+"_blade", [W*.06, 0, -L/2], [W, t, L], c, round=.02)]
    for i in range(veins):
        u = (i/(veins-1)-.5) if veins > 1 else 0
        kids.append(rod(f"{n}_vein{i}", (0, t*.25, -L*.02), (u*W*.72+W*.06, t*.25, -L*(.9-abs(u)*.3)), t*.55 if i else t*.75, vein, round_=1))
    return grp(n, kids, at=root, rotate=[pitch, yaw, roll])

def mm(name, shapes, s, zc):
    """The authored shapes of one layer at s metres a unit, shifted so the whole stands centred."""
    return [grp(name, shapes, at=(0, 0, round(-zc*s, 6)), size=round(s, 7))]

def insect(s, zc, shell_shapes, eyes=None, wings=None, more=None, rough=.3, head=None, about=""):
    layers = [layer("Horn", "horn", mm("body", shell_shapes, s, zc), rough=rough)]
    if eyes: layers.append(layer("Obsidian", "obsidian", mm("eyes", eyes, s, zc)))
    if wings: layers.append(layer("Horn_wings", "horn", mm("wings", wings, s, zc), rough=.25))
    layers += more or []
    at, w = head
    return about, layers, head_tag((0, at[1]*s, (at[2]-zc)*s), w*s)

def eyes2(at, d, c=EYE): return [ball("eye", at, d, c, mirror="x")]


# ------------------------------------------------------------------ beetles
def elytra(n, z, y0, W, H, L, c, gap=.016):
    """Wing cases: a dome flat below, split down the middle."""
    return grp(n, [ball(n+"_dome", (0, y0+H*.12, z), [W, H*1.76, L], c), bx(n+"_under", -W, W, y0-H, y0, z-L, z+L, c, mode="sub"),
                   grp(n+"_split", [bx("cut", -gap/2, gap/2, y0, y0+H*2, z-L, z+L*.62, c)], mode="seam", blend=.022),
                   ball(n+"_scut", (0, y0+H*.93, z+L*.43), [.085, .06, .12], c)])

def shield(n, z, y, W, H, L, c, rim=None):
    """Pronotum: domed plate with a raised rim round its lower edge."""
    return grp(n, [ball(n+"_dome", (0, y, z), [W, H*1.8, L], c), bx(n+"_under", -W, W, y-H, y-H*.22, z-L, z+L, c, mode="sub"),
                   grp(n+"_rim", [ball("lip", (0, y, z), [W*1.07, H*1.8, L*1.05], rim or c), bx("band", -W, W, y-H*.27, y-H*.1, z-L, z+L, c, mode="intersect")])])

def belly(c, z=-.14, y=.19, W=.44, L=.62): return ball("belly", (0, y, z), [W, .2, L], c)

def beetle_legs(c, c2=None, r=.028, y=.19, spurs=2):
    return legs([((.13, y, .13), (.34, .28, .24), (.43, .09, .37), (.52, .022, .48)),
                 ((.15, y, -.05), (.42, .29, -.08), (.53, .09, -.11), (.65, .022, -.11)),
                 ((.15, y, -.24), (.38, .3, -.39), (.45, .09, -.56), (.54, .022, -.70))], r, c, c2, spurs=spurs)

def antennae(c, root, mid, end, r=.015, club=.05):
    k = [rod("feeler_a", root, mid, r, c, round_=1), rod("feeler_b", mid, end, r*.9, c, round_=1)]
    if club: k.append(ball("club", end, [club, club*.8, club*1.3], c))
    return grp("antennae", k, mirror="x")

@piece("beetle")
def beetle():
    # black ground beetle, 25 mm body
    C, C2, D = "#48505e", "#5a6372", "#30353e"
    sh = [elytra("cases", -.24, .22, .52, .24, .64, C), shield("pronotum", .17, .29, .38, .13, .3, C2, C),
          belly(D), ball("head", (0, .25, .39), [.24, .15, .2], C), ball("snout", (0, .22, .48), [.14, .09, .12], D),
          grp("jaws", [spl("jaw", [[.04, .2, .50, .024], [.085, .19, .57, .018], [.03, .18, .62, .012]], D)], mirror="x"),
          beetle_legs(D, C), antennae(D, (.08, .27, .45), (.22, .36, .56), (.36, .25, .69), .014, .035)]
    return insect(.025, .0, sh, eyes2((.105, .275, .42), .075), rough=.22, head=((0, .31, .4), .24),
                  about="Black ground beetle 25 mm: split domed wing cases, rimmed neck shield, six jointed legs, feelers")

@piece("stag_beetle")
def stag_beetle():
    # stag beetle 70 mm with the jaws
    W_, N, D, J = "#8a3a2a", "#5d5450", "#44302a", "#93332a"
    jaws = grp("antlers", [spl("jaw", [[.09, .25, .55, .05], [.24, .28, .72, .044], [.22, .27, .92, .032], [.06, .25, 1.02, .016]], J, blend=.01),
                           spl("tooth_in", [[.22, .28, .80, .026], [.11, .27, .80, .012]], J),
                           spl("tooth_mid", [[.22, .28, .70, .024], [.13, .27, .67, .012]], J),
                           spl("fork", [[.17, .27, .96, .022], [.11, .26, .91, .011]], J)], mirror="x")
    sh = [elytra("cases", -.27, .22, .50, .22, .66, W_), shield("pronotum", .14, .29, .42, .12, .27, N, D),
          belly(D, -.17), grp("head", [bx("block", -.17, .17, .21, .33, .29, .52, N, round=.5),
                                       ball("brow", (.11, .31, .45), [.13, .08, .15], N, blend=.04, mirror="x"),
                                       bx("dip", -.05, .05, .31, .4, .42, .6, D, mode="sub", round=.8, blend=.04)]),
          jaws, beetle_legs(D, W_, .027), antennae(D, (.15, .29, .47), (.34, .39, .51), (.46, .34, .62), .014, .05)]
    return insect(.047, .1, sh, eyes2((.175, .28, .45), .07), rough=.22, head=((0, .34, .42), .34),
                  about="Stag beetle 70 mm: two toothed antler jaws, broad square head, neck shield, long red-brown wing cases")

@piece("rhinoceros_beetle")
def rhinoceros_beetle():
    # rhinoceros beetle 55 mm with the horn
    W_, N, D = "#96402a", "#66332a", "#46291f"
    horn_ = spl("nose_horn", [[0, .26, .46, .085], [0, .40, .64, .055], [0, .60, .66, .034], [0, .73, .54, .014]], D, blend=.02)
    thorax = grp("thorax", [shield("pronotum", .13, .33, .48, .18, .36, N, D),
                            spl("thorax_horn", [[0, .45, .10, .07], [0, .54, .18, .034], [0, .57, .25, .016]], N, blend=.05),
                            grp("corners", [spl("corner", [[.11, .43, .13, .045], [.15, .52, .15, .016]], N, blend=.05)], mirror="x")])
    sh = [elytra("cases", -.29, .23, .58, .27, .68, W_), thorax, belly(D, -.18, .2, .48, .66),
          ball("head", (0, .24, .42), [.24, .16, .22], D), horn_,
          grp("jaws", [ball("palp", (.07, .17, .51), [.06, .05, .1], W_)], mirror="x"),
          beetle_legs(D, W_, .033), antennae(W_, (.1, .24, .47), (.23, .26, .57), (.29, .2, .63), .015, .055)]
    return insect(.043, .02, sh, eyes2((.115, .255, .45), .07), rough=.18, head=((0, .31, .42), .24),
                  about="Rhinoceros beetle 55 mm: long curved nose horn, horned neck shield, glossy chestnut wing cases")

@piece("scarab_beetle")
def scarab_beetle():
    # jewel scarab 30 mm
    G, G2, GOLD, D = "#33a058", "#5cba45", "#d2b23a", "#1f5a3a"
    sh = [elytra("cases", -.22, .22, .60, .30, .66, G),
          shield("pronotum", .18, .30, .47, .17, .32, G2, G),
          grp("sheen", [ball("skin", (0, .30, .18), [.478, .312, .328], GOLD), ball("where", (0, .46, .17), [.28, .2, .24], GOLD, mode="intersect")]),
          grp("shoulder", [grp("glint", [ball("skin", (0, .2564, -.22), [.607, .535, .667], "#9dbb34"), ball("where", (.16, .50, -.14), [.19, .24, .40], "#9dbb34", mode="intersect")])], mirror="x"),
          belly(D, -.14, .2, .5, .64), ball("head", (0, .25, .41), [.23, .14, .18], G2),
          bx("clypeus", -.085, .085, .19, .235, .45, .54, GOLD, round=.6),
          beetle_legs("#1f6b3a", "#2f9c45", .029), antennae(D, (.09, .25, .46), (.2, .31, .53), (.28, .29, .56), .015, .07)]
    return insect(.03, -.02, sh, eyes2((.105, .26, .44), .07), rough=.14, head=((0, .31, .42), .23),
                  about="Scarab beetle 30 mm: broad metallic green dome with golden sheen, shovel face, clubbed feelers")

@piece("dung_beetle")
def dung_beetle():
    # dung beetle 28 mm, pushing its ball (36 mm) with the hind legs; head down, tail up
    C, C2, D = "#606368", "#74777c", "#404245"
    body = grp("tipped", [elytra("cases", -.2, .0, .56, .28, .56, C), shield("pronotum", .2, .08, .52, .18, .34, C2, C),
                          ball("under", (0, -.01, -.06), [.46, .2, .64], D),
                          grp("head", [ball("skull", (0, .03, .43), [.26, .15, .2], C2),
                                       ball("shovel", (0, .0, .50), [.30, .065, .17], D),
                                       grp("teeth", [rod("tooth", (x, 0, .56), (x*1.35, -.01, .63), .022, D, round_=1) for x in (.035, .1)], mirror="x")])],
               at=(0, .41, .04), rotate=[22, 0, 0])
    lg = legs([((.14, .27, .30), (.38, .30, .46), (.43, .09, .56), (.50, .024, .66)),
               ((.18, .28, .08), (.45, .34, .06), (.50, .10, .02), (.60, .024, .03)),
               ((.17, .34, -.12), (.46, .58, -.28), (.50, .50, -.50), (.40, .45, -.66))], .033, D, C, spurs=3)
    feel = antennae(D, (.11, .27, .53), (.23, .30, .62), (.29, .25, .66), .015, .06)
    ballz = lathe("ball", (0, 0, -.70), [[.10, 0], [.27, .07], [.36, .22], [.38, .37], [.33, .57], [.20, .70], [.04, .755]], "#86693f")
    s = .032; zc = -.20
    dung = layer("Soil", "soil", mm("dung", [grp("lumps", [ball("core", (0, .37, -.70), .74, "#86693f"),
                  ball("lump_a", (.2, .55, -.78), .28, "#86693f", blend=.06), ball("lump_b", (-.24, .34, -.83), .3, "#86693f", blend=.06),
                  ball("lump_c", (.1, .2, -.95), .26, "#86693f", blend=.06), bx("flat", -1, 1, -1, 0, -2, 1, "#86693f", mode="sub")])], s, zc), rough=.95)
    eyes = [grp("eyes_t", [ball("eye", (.12, .045, .42), .07, EYE, mirror="x")], at=(0, .41, .04), rotate=[22, 0, 0])]
    return insect(s, zc, [body, lg, feel], eyes, more=[dung], rough=.34, head=((0, .34, .44), .27),
                  about="Dung beetle 28 mm: head down, toothed shovel face, hind legs rolling its round ball of dung")


# ------------------------------------------------------------------ hornet, termite, ant
def banded(n, at, size, rot, cuts, cols, proud=.012):
    """Abdomen along its own z (front to back), in bands: cuts = edges as fractions of the length from the front."""
    W, H, L = size; kids = []
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        g = proud*(i % 2)
        kids.append(grp(f"band{i}", [ball("skin", (0, 0, 0), [W+g, H+g, L+g], cols[i % len(cols)]),
                                     bx("slab", -W, W, -H, H, L*(.5-b), L*(.5-a), cols[i % len(cols)], mode="intersect")]))
    return grp(n, kids, at=at, rotate=list(rot))

@piece("hornet")
def hornet():
    # European hornet, 32 mm
    BR, Y, K, OR = "#5a2a1a", "#e8b41f", "#2a1a12", "#b4631f"
    abdo = banded("abdomen", (0, .30, -.36), (.34, .31, .52), (-12, 0, 0), [0, .17, .27, .40, .50, .63, .72, .84, 1], [BR, Y, K, Y, K, Y, K, Y])
    face = grp("head", [ball("skull", (0, .34, .35), [.29, .27, .18], BR),
                        ball("face", (0, .30, .405), [.19, .2, .11], Y),
                        ball("forehead", (0, .405, .385), [.09, .09, .1], K),
                        rod("nose_line", (0, .25, .463), (0, .33, .463), .017, K, round_=1),
                        grp("jaws", [spl("jaw", [[.07, .25, .40, .035], [.075, .18, .44, .026], [.02, .16, .45, .015]], OR)], mirror="x")])
    sh = [face, ball("thorax", (0, .34, .13), [.27, .26, .32], BR),
          grp("collar", [ball("stripe", (.09, .435, .19), [.09, .07, .15], OR), ball("tail_plate", (.05, .40, -.01), [.09, .07, .09], Y)], mirror="x"),
          rod("waist", (0, .31, .0), (0, .29, -.13), .03, K, round_=1), abdo,
          rod("sting", (0, .24, -.60), (0, .22, -.67), .013, K, round_=1),
          legs([((.08, .25, .22), (.22, .27, .34), (.27, .08, .42), (.33, .02, .52)),
                ((.09, .25, .13), (.30, .30, .12), (.38, .08, .10), (.50, .02, .09)),
                ((.09, .25, .04), (.28, .32, -.14), (.35, .08, -.30), (.43, .02, -.45))], .025, OR, BR),
          antennae(OR, (.06, .41, .43), (.19, .52, .52), (.33, .42, .70), .019, 0)]
    wings = [grp("pair", [wing("fore", (.08, .46, .10), .68, .19, .014, "#c4a47a", "#6e4526", yaw=-30, pitch=17, roll=8, veins=4),
                          wing("hind", (.11, .44, .06), .45, .13, .014, "#c4a47a", "#6e4526", yaw=-52, pitch=8, roll=5, veins=3)], mirror="x")]
    return insect(.027, -.02, sh, [ball("eye", (.108, .355, .385), [.085, .15, .1], "#2b170e", mirror="x")], wings, rough=.35, head=((0, .41, .36), .29),
                  about="Hornet 32 mm: yellow face, big eyes, pinched waist, striped abdomen with sting, two pairs of veined wings raised")

@piece("termite")
def termite():
    # worker termite 6 mm: pale, soft, big round head, no waist, straight beaded feelers
    C, C2, HD, J = "#e8d3a4", "#dcc08a", "#d9ac66", "#9b6b32"
    ab = [ball(f"ring{i}", (0, .235+.012*math.sin(i*.9), z), [w, w*.82, .17], C if i % 2 else "#eeddb4", blend=.012)
          for i, (z, w) in enumerate([(-.10, .25), (-.19, .29), (-.28, .31), (-.37, .31), (-.46, .28), (-.54, .21)])]
    sh = [grp("abdomen", ab), ball("tail", (0, .235, -.605), [.12, .10, .1], C2),
          ball("thorax_c", (0, .22, .11), [.21, .16, .14], C), ball("thorax_b", (0, .22, .01), [.20, .16, .13], C2),
          grp("head", [ball("skull", (0, .265, .30), [.33, .26, .32], HD), ball("snout", (0, .23, .43), [.22, .16, .18], HD, blend=.06),
                       bx("suture", -.008, .008, .34, .45, .15, .45, J, mode="sub")]),
          grp("jaws", [spl("jaw", [[.075, .19, .46, .036], [.085, .17, .54, .025], [.015, .165, .57, .014]], J)], mirror="x"),
          legs([((.07, .19, .14), (.24, .22, .24), (.30, .07, .33), (.38, .022, .41)),
                ((.08, .19, .06), (.29, .23, .05), (.36, .07, .03), (.47, .022, .02)),
                ((.08, .19, -.02), (.27, .24, -.17), (.32, .07, -.30), (.41, .022, -.42))], .027, C2, C),
          grp("antennae", [ball(f"bead{i}", (.12+.042*i, .30+.012*i-.004*i*i*.5, .42+.043*i), .05-.001*i, C2) for i in range(8)] + [rod("thread", (.12, .30, .42), (.414, .325, .72), .013, C2, round_=1)], mirror="x")]
    return insect(.006, .0, sh, eyes2((.15, .27, .37), .05, "#4a3520"), rough=.45, head=((0, .31, .32), .33),
                  about="Termite 6 mm: pale soft ringed abdomen without a waist, big round head, short jaws, beaded feelers")

@piece("fire_ant")
def fire_ant():
    # fire ant 5 mm: big head, humped middle, two waist knots, pointed gaster
    R_, R2, G, D = "#c04a22", "#ab4020", "#6b3420", "#7a2c16"
    head = grp("head", [ball("skull", (0, .34, .34), [.31, .27, .27], R_), ball("face", (0, .28, .43), [.19, .16, .17], R_, blend=.07),
                        bx("notch", -.012, .012, .44, .55, .2, .4, D, mode="sub")])
    sh = [head, grp("jaws", [spl("jaw", [[.075, .24, .48, .04], [.1, .2, .57, .029], [.015, .19, .60, .015]], D)], mirror="x"),
          grp("thorax", [ball("front", (0, .31, .13), [.17, .18, .2], R2), ball("back", (0, .29, -.01), [.13, .15, .2], R2, blend=.05)]),
          rod("waist", (0, .27, -.08), (0, .27, -.28), .028, R2, round_=1),
          ball("node_a", (0, .30, -.14), [.09, .13, .075], R2), ball("node_b", (0, .29, -.22), [.11, .115, .075], R2),
          banded("gaster", (0, .31, -.43), (.31, .28, .38), (-10, 0, 0), [0, .36, .60, .82, 1], [G, "#54261a"], .008),
          legs([((.06, .25, .16), (.25, .39, .26), (.34, .10, .38), (.44, .02, .50)),
                ((.06, .25, .07), (.34, .42, .06), (.44, .10, .04), (.60, .02, .02)),
                ((.06, .25, -.01), (.30, .48, -.22), (.40, .11, -.40), (.52, .02, -.62))], .022, R2, D, fat=1.5),
          antennae(R2, (.065, .39, .45), (.27, .54, .48), (.38, .33, .73), .019, .048)]
    return insect(.0048, -.02, sh, eyes2((.14, .36, .39), .075), rough=.3, head=((0, .42, .34), .31),
                  about="Fire ant 5 mm: big red head with jaws and elbowed feelers, two waist knots, dark pointed rear")


# ------------------------------------------------------------------ stick insect, cricket, cicada, fly
@piece("stick_insect")
def stick_insect():
    # stick insect 11 cm: a twig on six thin legs
    C, C2, D = "#b99560", "#a58050", "#7d5c34"
    pts = [(0, .150, .34), (0, .158, .17), (0, .165, .02), (0, .185, -.16), (0, .235, -.36), (0, .30, -.55)]
    body = [rod(f"seg{i}", a, b, r, C if i % 2 == 0 else C2, round_=1) for i, (a, b, r) in enumerate(zip(pts, pts[1:], (.017, .02, .026, .024, .018)))]
    nodes = [ball(f"node{i}", p, [d, d, d*.8], D) for i, (p, d) in enumerate(zip(pts[1:-1], (.052, .058, .062, .052)))]
    sh = [grp("twig", body), *nodes, ball("head", (0, .152, .375), [.062, .052, .095], C),
          grp("tip", [rod("prong", (.006, .30, -.55), (.022, .335, -.61), .011, C2, round_=1)], mirror="x"),
          legs([((.008, .155, .26), (.15, .21, .40), (.25, .07, .50), (.33, .011, .57)),
                ((.012, .16, .09), (.20, .24, .10), (.27, .08, .06), (.40, .011, .05)),
                ((.012, .165, -.05), (.17, .25, -.20), (.24, .08, -.34), (.34, .011, -.45))], .011, C2, C, fat=1.15),
          grp("antennae", [spl("feeler", [[.015, .17, .40, .0105], [.08, .25, .52, .01], [.17, .26, .66, .01], [.27, .22, .74, .01]], D)], mirror="x")]
    return insect(.092, .02, sh, eyes2((.028, .165, .395), .03), rough=.6, head=((0, .18, .375), .062),
                  about="Stick insect 11 cm: long jointed twig of a body, six long thin legs spread wide, long feelers")

@piece("cricket")
def cricket():
    # field cricket 25 mm: round black head, saddle, folded brown wings, great hind legs, long feelers, two tail spikes
    C, C2, W_, V, D = "#5e4532", "#76553a", "#8c6b45", "#c09c6a", "#3f2e22"
    sh = [ball("head", (0, .31, .34), [.29, .30, .24], D),
          ball("mouth", (0, .185, .41), [.13, .12, .11], C2),
          grp("palps", [bent("palp", [(.06, .17, .44), (.11, .12, .52), (.09, .05, .54)], .016, C2, f=.04, seg=3)], mirror="x"),
          grp("saddle", [ball("plate", (0, .31, .17), [.32, .28, .24], C), bx("front", -.3, .3, 0, .6, .26, .5, C, mode="sub"),
                         bx("back", -.3, .3, 0, .6, -.1, .08, C, mode="sub")]),
          grp("abdomen", [ball("soft", (0, .245, -.14), [.27, .24, .52], C2)] + [bx(f"ring{i}", -.3, .3, 0, .6, z, z+.012, C2, mode="seam", blend=.012) for i, z in enumerate((-.34, -.25, -.16))]),
          grp("cerci", [spl("spike", [[.05, .25, -.37, .022], [.12, .29, -.52, .015], [.20, .36, -.66, .009]], C2)], mirror="x"),
          legs([((.08, .23, .22), (.26, .25, .32), (.31, .08, .39), (.37, .025, .48)),
                ((.10, .23, .09), (.31, .27, .07), (.37, .08, .03), (.47, .025, .01))], .028, C2, C),
          grp("hind", leg("jump", (.12, .24, -.06), (.31, .53, -.35), (.36, .11, -.55), (.43, .025, -.69), .03, C2, D, fat=2.5, spurs=3), mirror="x"),
          grp("antennae", [spl("feeler", [[.07, .42, .41, .014], [.22, .66, .50, .011], [.44, .70, .30, .01], [.62, .56, .02, .01]], C2)], mirror="x")]
    wings = [grp("pair", [wing("case", (.045, .405, .09), .50, .19, .022, W_, V, yaw=-4, pitch=-2, roll=-20, veins=4)], mirror="x")]
    return insect(.025, -.05, sh, eyes2((.115, .355, .39), .09), wings, rough=.32, head=((0, .4, .35), .29),
                  about="Cricket 25 mm: round black head, saddle shield, folded wings, raised jumping legs, long feelers, tail spikes")

@piece("cicada")
def cicada():
    # cicada 40 mm body, wings past the tail; broad blunt head with eyes far apart, wings held like a roof
    K, G, Y, B = "#47452f", "#8a9a4a", "#d0bb50", "#9a7234"
    abdo = banded("abdomen", (0, .24, -.23), (.33, .25, .50), (-5, 0, 0), [0, .18, .32, .46, .60, .74, 1], [K, "#72743e"], .012)
    sh = [grp("head", [bx("bar", -.19, .19, .22, .35, .27, .38, K, round=.8), ball("nose", (0, .26, .36), [.19, .16, .14], G, blend=.04),
                       ball("brow", (0, .33, .34), [.17, .07, .12], Y)]),
          ball("thorax", (0, .29, .15), [.42, .27, .30], K),
          grp("marks", [spl("mark", [[.03, .425, .20, .022], [.09, .42, .12, .026], [.05, .415, .04, .02]], Y), ball("collar", (.14, .385, .22), [.09, .07, .09], G)], mirror="x"),
          ball("shield_tail", (0, .36, .02), [.22, .14, .14], G), abdo,
          rod("beak", (0, .24, .38), (0, .11, .30), .028, B, round_=1),
          legs([((.10, .22, .25), (.27, .22, .37), (.31, .07, .44), (.38, .025, .53)),
                ((.12, .21, .14), (.31, .23, .14), (.36, .07, .11), (.46, .025, .11)),
                ((.11, .21, .04), (.29, .23, -.09), (.33, .07, -.22), (.41, .025, -.33))], .029, B, K),
          antennae(K, (.07, .33, .39), (.13, .37, .45), (.18, .36, .50), .012, 0)]
    wings = [grp("pair", [wing("fore", (.09, .45, .17), .90, .29, .016, "#aeb6a4", "#4d5a2c", yaw=-13, pitch=3, roll=-30, veins=5),
                          wing("hind", (.13, .37, .08), .55, .20, .014, "#a4ac9a", "#6a6a3a", yaw=-22, pitch=-4, roll=-34, veins=3)], mirror="x")]
    return insect(.043, -.1, sh, eyes2((.205, .305, .325), .115, "#3a2a18"), wings, rough=.3, head=((0, .37, .32), .48),
                  about="Cicada 45 mm: very broad blunt head with eyes far apart, wide thorax, tapering banded body, long veined wings held roof-like")

@piece("fly")
def fly():
    # housefly 7 mm: two huge red eyes, grey striped thorax, one pair of wings
    K, G, G2, D, RED = "#55534f", "#928e86", "#74716a", "#3a3836", "#a8321f"
    sh = [ball("head", (0, .34, .34), [.27, .28, .19], G2), ball("face", (0, .31, .415), [.09, .19, .06], "#c9c2b0"),
          rod("proboscis", (0, .23, .40), (0, .12, .44), .03, D, round_=1), ball("sucker", (0, .11, .45), [.09, .05, .08], D),
          grp("feelers", [ball("stub", (.035, .38, .455), [.045, .09, .045], B_) for B_ in ["#8a5a30"]], mirror="x"),
          ball("thorax", (0, .36, .12), [.33, .30, .34], G),
          grp("stripes", [spl("stripe", [[.05, .48, .25, .022], [.06, .515, .12, .024], [.05, .48, -.0, .022]], D)], mirror="x"),
          ball("scutel", (0, .42, -.04), [.19, .13, .13], G2),
          banded("abdomen", (0, .30, -.25), (.34, .29, .42), (-8, 0, 0), [0, .25, .42, .60, .76, 1], [K, G], .01),
          legs([((.08, .26, .21), (.23, .30, .35), (.28, .09, .41), (.35, .022, .52)),
                ((.10, .26, .11), (.33, .34, .12), (.41, .09, .09), (.54, .022, .09)),
                ((.10, .26, .01), (.29, .34, -.14), (.36, .09, -.29), (.46, .022, -.44))], .024, D, K)]
    wings = [grp("pair", [wing("blade", (.08, .49, .09), .68, .26, .014, "#b9bcbc", "#57534c", yaw=-30, pitch=13, roll=4, veins=4),
                          ball("haltere", (.122, .37, .0), .06, "#c9bc8e")], mirror="x")]
    return insect(.0075, -.03, sh, [ball("eye", (.103, .375, .365), [.15, .20, .15], RED, mirror="x")], wings, rough=.4, head=((0, .45, .35), .31),
                  about="Housefly 7 mm: two large red eyes, striped grey thorax, banded abdomen, one pair of clear veined wings, sucking mouth")


# ------------------------------------------------------------------ turtles
def on_dome(C, A, x, z):
    """Point on the ellipsoid (centre C, half axes A) above (x, z), and the turn that stands a part along its normal."""
    y = A[1]*math.sqrt(max(1-(x/A[0])**2-(z/A[2])**2, .02))
    n = [x/A[0]**2, y/A[1]**2, z/A[2]**2]; l = math.hypot(*n); n = [q/l for q in n]
    rx = math.degrees(math.asin(n[2])); rz = math.degrees(math.atan2(-n[0], n[1]))
    return (C[0]+x, C[1]+y, C[2]+z), [round(rx, 2), 0, round(rz, 2)]

def plate(n, C, A, x, z, w, d, t, c, sides=6, turn=0):
    """One scute: the dome let out by t, cut to a prism standing on it."""
    at, rot = on_dome(C, A, x, z)
    cutter = S("polygon", "prism", [0, 0, 0], [w, A[1]*.55, d], c, points=sides, rotate=[0, turn, 0]) if sides else box("stroke", [0, 0, 0], [w, A[1]*.55, d], c, rotate=[0, turn, 0], round=.6)
    prism = grp("cut", [cutter], at=at, mode="intersect")
    prism["rotate"] = rot
    return grp(n, [ball("skin", C, [2*(A[0]+t), 2*(A[1]+t), 2*(A[2]+t)], c), prism])

def carapace(C, A, base, groove, scute, ring_=None, inner=None, y0=None, rim=None, marg=None):
    """Domed shell: groove-coloured dome, five plates along the back, four each side, a lip of edge plates."""
    a, b, c = A; y0 = y0 if y0 is not None else C[1]; t = b*.035
    kids = [ball("dome", C, [2*a, 2*b, 2*c], groove)]
    spots = [(0, c*q, a*.66, c*.37) for q in (.70, .36, 0, -.36, -.70)]
    spots += [(s*a*.66, c*q, a*.55, c*.40) for s in (-1, 1) for q in (.52, .17, -.19, -.54)]
    for i, (x, z, w, d) in enumerate(spots):
        kids.append(plate(f"scute{i}", C, A, x, z, w*1.17, d*1.05, t, scute, turn=30))
        if inner: kids.append(plate(f"ring{i}", C, A, x, z, w*.55, d*.55, t*1.6, inner, turn=30))
        if ring_: kids.append(plate(f"core{i}", C, A, x, z, w*.25, d*.25, t*2.2, ring_, turn=30))
    kids.append(bx("under", -a*2, a*2, C[1]-b*2, y0, C[2]-c*2, C[2]+c*2, groove, mode="sub"))
    edge = [ball("lip", (C[0], y0+b*.13, C[2]), [2*a*1.07, b*.95, 2*c*1.05], rim or scute),
            bx("band", -a*2, a*2, y0-b*.02, y0+b*.2, C[2]-c*2, C[2]+c*2, rim or scute, mode="intersect")]
    for i in range(22):
        q = math.radians(i*360/22+8); px, pz = a*math.cos(q), c*math.sin(q)
        yaw = math.degrees(math.atan2(math.cos(q)/a, math.sin(q)/c))
        edge.append(box(f"notch{i}", P(px, y0+b*.09, C[2]+pz), P(a*.028, b*.34, a*.3), groove, rotate=[0, round(yaw, 2), 0], mode="seam", blend=b*.04))
    return grp("carapace", [grp("top", kids), grp("edge", edge)])

def claws(n, foot, r, c, k=4, spread=1.0):
    fx, fz = foot; out = []
    for i in range(k):
        q = math.radians((i-(k-1)/2)*30*spread+(14 if fx > 0 else -14))
        x, z = fx+math.sin(q)*r*.95, fz+math.cos(q)*r*.95
        out.append(spl(f"{n}{i}", [[x, r*.28, z, r*.2], [x+math.sin(q)*r*.55, r*.09, z+math.cos(q)*r*.55, r*.07]], c))
    return grp(n, out)

def turtle_leg(n, hip, knee, foot, r, c, claw, k=4):
    """A stout scaly leg from the body through an elbow held out, to a planted foot with claws."""
    fx, fz = foot
    return grp(n, [spl(n+"_limb", [[*hip, r*1.15], [*knee, r], [fx, r*.62, fz, r*.82]], c, blend=r*.3),
                   ball(n+"_pad", (fx, r*.55, fz), [r*2.1, r*1.1, r*2.1], c, blend=r*.4),
                   claws(n+"_claw", (fx, fz), r, claw, k)])

def turtle_head(at, s, c, c2, jaw, mouth="#3c2f22", hook=.0, rot=(0, 0, 0)):
    """Head s long, nose to +z: flat crown, blunt beak, jaw, mouth line, eye bumps."""
    k = lambda *v: tuple(q*s for q in v)
    kids = [ball("skull", k(0, .02, -.05), k(.70, .54, .82), c),
            ball("snout", k(0, -.01, .26), k(.45, .36, .50), c, blend=s*.14),
            ball("jaw", k(0, -.16, .06), k(.56, .30, .72), jaw, blend=s*.07),
            grp("brows", [ball("brow", k(.24, .14, .11), k(.25, .17, .30), c2)], mirror="x", blend=s*.05),
            grp("mouthline", [spl("line", [[*k(.0, -.09-hook, .515), s*.022], [*k(.2, -.09, .37), s*.024], [*k(.33, -.11, .0), s*.02]], mouth)], mirror="x"),
            grp("nostril", [ball("hole", k(.06, .055, .495), s*.05, mouth)], mirror="x")]
    if hook: kids.append(spl("beak", [[*k(0, .04, .42), s*.11], [*k(0, -.03, .52), s*.075], [*k(0, -.13, .53), s*.028]], c2, blend=s*.04))
    eyes = [ball("eye", k(.305, .09, .15), s*.135, EYE, mirror="x")]
    return grp("head", kids, at=at, rotate=list(rot)), grp("eyes", eyes, at=at, rotate=list(rot))

@piece("galapagos_tortoise")
def galapagos_tortoise():
    # giant tortoise: shell 1.0 m long, 0.75 m high, head held out and up
    SK, SK2, J, CL = "#a29278", "#93836a", "#b5a488", "#5a4e3e"
    C, A = (0, .36, -.10), (.41, .39, .50)
    shell_ = carapace(C, A, "#453e33", "#3a342a", "#7a6e59", ring_="#8c7f68", inner="#665b4a", y0=.31, rim="#76694f")
    head, eyes = turtle_head((0, .60, .66), .27, SK, SK2, J, rot=(4, 0, 0))
    skin = [grp("torso", [ball("body", (0, .31, -.10), [.66, .30, .80], SK2), ball("plastron", (0, .30, -.10), [.76, .20, .94], "#82745c")]),
            spl("neck", [[0, .33, .24, .125], [0, .39, .45, .09], [0, .55, .57, .068], [0, .595, .63, .07]], SK, blend=.04), head,
            grp("front", [turtle_leg("fore", (.23, .35, .22), (.34, .24, .32), (.34, .40), .11, SK, CL)], mirror="x"),
            grp("rear", [turtle_leg("hind", (.23, .33, -.38), (.34, .22, -.43), (.35, -.43), .11, SK, CL)], mirror="x"),
            spl("tail", [[0, .30, -.48, .06], [0, .23, -.62, .022]], SK2)]
    layers = [layer("Shell", "shell", [shell_], rough=.55), layer("Skin", "skin", [grp("flesh", skin, at=(0, 0, -.06))], rough=.85),
              layer("Obsidian", "obsidian", [grp("e", [eyes], at=(0, 0, -.06))])]
    layers[0]["shapes"] = [grp("s", [shell_], at=(0, 0, -.06))]
    return "Galapagos tortoise 1.3 m: high domed shell of ringed plates, long neck, column legs with claws", layers, head_tag((0, .64, .60), .17)

@piece("box_turtle")
def box_turtle():
    # box turtle: shell 15 cm, dark brown with orange blotches, yellow underside
    DK, Y, SK, SK2, J, CL = "#5a3e22", "#eaa932", "#a67c38", "#8a6230", "#e8bc50", "#54402a"
    C, A = (0, .052, -.012), (.062, .060, .076)
    shell_ = carapace(C, A, DK, "#2a1e12", "#664626", y0=.041, rim="#9a6e30")
    a, b, c = A; blot = []
    spots = [(0, c*.70), (0, c*.36), (0, 0), (0, -c*.36), (0, -c*.70)] + [(s*a*.66, c*q) for s in (-1, 1) for q in (.52, .17, -.19, -.54)]
    for i, (x, z) in enumerate(spots):
        for j, (dx, dz, w, d, turn) in enumerate([(0, .0, .11, .26, 8), (-.15, -.01, .09, .20, 38), (.15, -.02, .085, .18, -42)]):
            f = 1 if (i+j) % 2 else -1
            blot.append(plate(f"blot{i}_{j}", C, A, x+a*dx*f, z+c*dz, a*w, c*d, b*.052, Y, sides=0, turn=turn*f))
    plast = [ball("plastron", (0, .037, -.01), [.112, .03, .142], "#c99c48"), bx("seam_mid", -.0012, .0012, 0, .08, -.1, .1, "#8a6a30", mode="seam", blend=.0015)]
    head, eyes = turtle_head((0, .067, .102), .043, SK, SK2, J, hook=.02, rot=(3, 0, 0))
    spot = [ball("cheek", (.0125, .062, .100), [.007, .008, .012], Y), ball("crown", (.006, .078, .098), [.006, .004, .011], Y)]
    skin = [ball("body", (0, .045, -.008), [.095, .045, .12], SK2),
            spl("neck", [[0, .046, .040, .018], [0, .054, .072, .0135], [0, .065, .095, .0125]], SK, blend=.004), head,
            grp("marks", spot, mirror="x"),
            grp("front", [turtle_leg("fore", (.035, .046, .042), (.056, .034, .058), (.058, .074), .0148, SK, CL),
                          ball("scale_a", (.064, .034, .068), [.014, .016, .014], Y)], mirror="x"),
            grp("rear", [turtle_leg("hind", (.036, .045, -.050), (.056, .032, -.062), (.058, -.064), .0148, SK, CL)], mirror="x"),
            spl("tail", [[0, .042, -.072, .009], [0, .030, -.095, .0035]], SK2)]
    layers = [layer("Shell", "shell", [shell_, grp("blotches", blot), grp("under", plast)], rough=.4),
              layer("Skin", "skin", [fine("flesh", skin, 10)], rough=.75), layer("Obsidian", "obsidian", [eyes])]
    return "Box turtle 18 cm: high round shell with orange blotches, yellow underside, hooked beak, scaly legs", layers, head_tag((0, .074, .105), .030)

@piece("snapping_turtle")
def snapping_turtle():
    # common snapping turtle: shell 34 cm, 62 cm with the tail; low rough shell with three keels, big hooked head, saw tail
    SH, G, SK, SK2, J, CL = "#8c7650", "#3e301f", "#a2906e", "#8c795a", "#baa582", "#4a3c2c"
    C, A = (0, .095, -.03), (.135, .085, .165)
    a, b, c = A
    shell_ = carapace(C, A, G, G, SH, inner="#77633f", y0=.085, rim="#97804f")
    keel = []
    for x, zs, h in [(0, (.60, .24, -.14, -.52), .017), (a*.52, (.40, .02, -.38), .014), (-a*.52, (.40, .02, -.38), .014)]:
        for i, q in enumerate(zs):
            (px, py, pz), _ = on_dome(C, A, x, c*q)
            keel.append(spl(f"keel{len(keel)}", [[px, py-.006, pz+.018, .019], [px*1.02, py+h*.6, pz-.006, .013], [px*1.03, py+h, pz-.024, .005]], "#a58c5c", blend=.004))
    saw = []
    for i in (0, 2, 3, 4, 6):
        q = math.radians(198+i*24); x, z = a*1.03*math.cos(q), c*1.02*math.sin(q)
        saw.append(spl(f"saw{i}", [[x*.93, .092, C[2]+z*.93, .014], [x*1.16, .09, C[2]+z*1.17, .003]], "#77633f"))
    head, eyes = turtle_head((0, .105, .218), .115, SK, SK2, J, hook=.045, rot=(2, 0, 0))
    skin = [ball("body", (0, .083, -.02), [.21, .085, .27], SK2),
            spl("neck", [[0, .083, .09, .055], [0, .092, .15, .040], [0, .104, .20, .038]], SK, blend=.012), head,
            grp("front", [turtle_leg("fore", (.075, .085, .09), (.142, .062, .112), (.148, .166), .030, SK, "#c3b28c", 5)], mirror="x"),
            grp("rear", [turtle_leg("hind", (.080, .080, -.13), (.148, .062, -.16), (.155, -.135), .032, SK, "#c3b28c", 5)], mirror="x"),
            spl("tail", [[0, .082, -.17, .036], [0, .060, -.26, .024], [.016, .035, -.34, .015], [.045, .016, -.40, .007]], SK2, blend=.006)]
    for i, (x, y, z, r) in enumerate([(0, .102, -.215, .018), (.004, .078, -.265, .016), (.016, .058, -.31, .013), (.029, .040, -.35, .010)]):
        skin.append(spl(f"spike{i}", [[x, y-.006, z, r*.7], [x*1.05, y+r*.75, z-r*.7, .002]], "#806b45"))
    at = (0, 0, .06)
    layers = [layer("Shell", "shell", [grp("s", [shell_, fine("keels", keel, 10), fine("saws", saw, 10)], at=at)], rough=.7),
              layer("Skin", "skin", [grp("k", [fine("flesh", skin, 10)], at=at)], rough=.85), layer("Obsidian", "obsidian", [grp("e", [eyes], at=at)])]
    return "Snapping turtle 62 cm: flat rough shell with three keeled ridges, saw rear edge, big hooked head, long spiked tail", layers, head_tag((0, .12, .282), .075)


# ------------------------------------------------------------------ snake
@piece("coral_snake")
def coral_snake():
    # coral snake about 1 m, coiled 26 cm across, 2 cm thick: black, yellow, red, yellow
    RED, YEL, BLK = "#b32c1f", "#e8b62c", "#211d1c"
    R0 = .0105
    path = []
    n = 520
    for i in range(n+1):   # from the tail inside, outward, ending at the front right
        u = i/n; th = math.radians(80 + 835*(1-u))
        r = .048+.072*u   # turning clockwise, so the outer end runs to the front
        x, z = r*1.12*math.sin(th), r*.90*math.cos(th)-.008*(1-u)
        path.append((x, z))
    x0, z0 = path[-1]
    th = math.radians(80); r = .12
    dx, dz = -1.12*math.cos(th)*r, .90*math.sin(th)*r; l = math.hypot(dx, dz); dx, dz = dx/l, dz/l
    q0 = (x0, z0); q1 = (x0+dx*.06, z0+dz*.06); q2 = (.135, .140); q3 = (.060, .150)
    for i in range(1, 61):
        t = i/60
        path.append(tuple((1-t)**3*q0[j]+3*(1-t)**2*t*q1[j]+3*(1-t)*t*t*q2[j]+t**3*q3[j] for j in range(2)))
    L = [0]
    for a, b in zip(path, path[1:]): L.append(L[-1]+math.dist(a, b))
    total = L[-1]
    def at(s):
        for i in range(len(L)-1):
            if L[i+1] >= s:
                t = (s-L[i])/((L[i+1]-L[i]) or 1)
                return tuple(path[i][j]*(1-t)+path[i+1][j]*t for j in range(2))
        return path[-1]
    def rad_(s): return R0*min(1, .32+.68*s/(total*.22))*(1 if s < total-.04 else .9)
    bands = []; s = total-.012
    seq = [(YEL, .018), (BLK, .040), (YEL, .012), (RED, .040), (YEL, .012)]
    k = 1; bands.append((BLK, total-.03, total)); s = total-.03
    k = 0
    while s > 0:
        c, w = seq[k % 5]; w *= .8+.2*min(1, s/(total*.4)); a = max(s-w, 0); bands.append((c, a, s)); s = a; k += 1
    kids = []
    for i, (c, a, b) in enumerate(bands):
        m = max(2, int((b-a)/.022)+2); pts = []
        for j in range(m):
            q = a+(b-a)*j/(m-1); x, z = at(q); rr = rad_(q)*(1.012 if c == YEL else 1)
            pts.append([x, rr, z, rr])
        kids.append(spl(f"band{i}", pts, c))
    hx, hz = path[-1]; px, pz = path[-6]; yaw = math.degrees(math.atan2(hx-px, hz-pz))
    head = [ball("skull", (0, .001, .008), [.025, .018, .036], BLK), ball("snout", (0, -.001, .022), [.017, .013, .018], BLK, blend=.006),
            grp("mouth", [spl("lip", [[0, -.003, .0305, .0009], [.0075, -.003, .022, .001], [.0115, -.003, .004, .0009]], "#5a4a44")], mirror="x")]
    tongue = [rod("stem", (0, -.008, .028), (0, -.0095, .043), .0016, "#a5352c", round_=1),
              rod("fork", (0, -.0095, .043), (.007, -.0095, .053), .0014, "#a5352c", round_=1, mirror="x")]
    hat = (round(hx, 4), .0112, round(hz, 4)); rot = [0, round(yaw, 2), 0]
    layers = [layer("Skin", "skin", [fine("coils", kids, 10), grp("h", [fine("hf", head, 10)], at=hat, rotate=rot)], rough=.3),
              layer("Flesh", "flesh", [grp("t", tongue, at=hat, rotate=rot)]),
              layer("Obsidian", "obsidian", [grp("e", [ball("eye", (.0092, .0055, .016), .0068, "#0c0a09", mirror="x")], at=hat, rotate=rot)])]
    yr = math.radians(yaw)
    return "Coral snake 1 m, lying coiled: red, yellow and black rings, small black head, forked tongue", layers, head_tag((hx+.012*math.sin(yr), .02, hz+.012*math.cos(yr)), .025)


run(__file__)
