"""Grow sheet 26, rows 3-4: wild and farm animals, all life size. python tools/designs/gr_26b.py [id ...]
Built on beasts.py body and Head (metres; small ones built large and scaled with k), layers by gr_16c.done."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from gr_16c import done, recolour, names, TRUNK
from animal_kit import A, R, ball as ab, body, patch, patches, Head, unit, frame, curve, muscle
OUT.clear()
MX = dict(mirror="x")
LEG_J = names("thigh", "gaskin", "cannon", "pastern", "joint", "forearm")


def uhead(c, mz=None, w=1.0, mw=1.0, deep=1.0, ear=(.34, .16), inner="#8a6450", earc=None, earrot=(-4, 14, -16), earat=(.085, .18, .10),
          eye=(.058, .044), iris="#1c100a", nose="#2a1c18", nostril=True, mouth="#3a2620", kind="leaf", eyey=.085, tip=1.0):
    """hoofed head, one head length from the back of the skull to the nose"""
    h = Head(c); d = deep
    h.mass(spl("topline", [(0, .08, .10, .145*w), (0, .06, .34, .133*w), (0, -.01, .64, .095*w*mw), (0, -.045, .87, .090*mw*tip)], c),
           ab("jowl", [.055*w, -.11*d, .24], [.15*w, .36*d, .40], c, blend=.07, **MX), spl("under", [(0, -.13*d, .28, .105*w), (0, -.12*d, .55, .075*mw), (0, -.11, .84, .072*mw*tip)], c, .07),
           ab("brow", [.095*w, .10, .32], [.09, .10, .17], c, blend=.04, **MX), ab("muzzle", [0, -.065, .90], [.23*mw, .21*mw, .22], mz or c, blend=.055))
    if nostril: h.nostril((.062*mw, -.035, .98), 34, (.050*mw, .060*mw), 24, c=nose, rim=1 if not mz else mz)
    h.line("mouth", [(.99, -.130*mw), (.91, -.142*mw), (.79, -.133)], .012, mouth, deep=.011)
    h.eye((.11*w, eyey, .34), 66, eye[0], eye[1], -12, sink=.10, iris=iris, el=4, brow=.6)
    if ear: h.ear((earat[0]*w, earat[1], earat[2]), earrot, ear[0], ear[1], c=earc, inner=inner)
    return h


from he01 import rot as rot_
def put(h, at, pitch, ln): return h.place(at, (pitch, 0, 0), ln), (lambda x, y, z: A(at)+rot_([pitch, 0, 0]) @ (A([x, y, z])*ln))
from he01 import rot as rot_

def rel(p, pts): return [(p[0]+x, p[1]+y, p[2]+z, r) for x, y, z, r in pts]
def tine(n, pts, c="#b49a78"): return spl(n, pts, c, .015, **MX)
def rings(n, pts, us, c, fat=1.22, width=.018):
    """raised ridges round a horn spline at the shares us of its length"""
    pt = curve(pts, 30); out = []
    for i, u in enumerate(us):
        j = min(int(u*(len(pt)-1)), len(pt)-2); d = unit(pt[j+1][:3]-pt[j][:3]); r = pt[j][3]
        out.append(ab(f"{n}{i}", R(pt[j][:3]), [2*r*fat, 2*r*fat, width], c, rotate=R(frame(d, (0, 0, 1) if abs(d[1]) > .8 else (0, 1, 0))), **MX))
    return out
def beard(n, p, l, r, c): return spl(n, [(0, p[1], p[2], r), (0, p[1]-l*.55, p[2]-.01, r*.8), (0, p[1]-l, p[2]-.03, r*.15)], c, .02)
def split(n, b, r, h, c):
    return [ab(f"{n}_{k}", [j["foot"][0], h, j["foot"][2]], [r*2.4, r*2.0, r*2.4], c, blend=.02) for k, j in b.J.items()]


# ====================================================================== dingo
@piece("dingo")
def dingo():
    # 57 cm at the withers, 1.2 m nose to tail (built three times as large)
    C, W, D = "#d89a52", "#f2e4c8", "#3a241a"
    b = body(H=1.72, L=1.85, belly=.55, r=.29, t=.108, c=C, paw=dict(w=.21, l=.26, h=.12, toes=4, claw=.035), step=.22, chest=1.08, rump=.94, wide=.60, blend=.08)
    neck = [spl("neck", [(0, 1.42, .62, .28), (0, 1.73, .90, .20), (0, 1.95, 1.04, .165)], C, .12), spl("chestfur", [(0, 1.45, .72, .20), (0, 1.28, .78, .20)], C, .12)]
    h = Head(C)
    h.mass(spl("topline", [(0, .07, .12, .21), (0, .08, .34, .205), (0, -.04, .60, .115), (0, -.08, .90, .070)], C),
           ab("cheek", [.11, -.08, .28], [.25, .30, .36], C, blend=.08, **MX), spl("jaw", [(0, -.15, .30, .13), (0, -.17, .60, .075), (0, -.15, .84, .050)], C, .05))
    h.mass(patches("cream", h.coat[:4], [patch("m", (0, -.17, .72), (.42, .22, .56)), patch("chk", (.16, -.14, .34), (.30, .24, .40), mirror="x")], W, .009, blend=.04))
    h.coat.append(ab("nose", [0, -.055, .965], [.125, .095, .095], "#201614", blend=.01))
    h.line("mouth", [(.93, -.16), (.76, -.17), (.55, -.15)], .012, D, deep=.012)
    h.eye((.11, .07, .42), 38, .068, .048, 14, sink=.10, iris="#6a3c12", el=6, brow=.5)
    h.ear((.135, .20, .15), (-8, 12, -15), .46, .29, c=C, inner="#e8c8a4")
    hd, _ = put(h, (0, 2.02, .92), 14, .70)
    tail = [spl("tail", [(0, 1.55, -.88, .10), (0, 1.30, -1.14, .16), (0, .95, -1.28, .17), (0, .70, -1.38, .12)], C, .05), spl("tailtip", [(0, .82, -1.33, .135), (0, .64, -1.42, .11), (0, .50, -1.50, .025)], W, .02)]
    recolour(b.coat, ("_cannon", "_pastern"), "#ecd2a4")
    paws = [x for x in b.coat if x["name"].endswith("_paw")]
    for p in paws:
        for q in p["children"]: q["color"] = W
    white = patches("white", [*b.coat[:8], *neck], [patch("bib", (0, 1.25, 1.02), (.60, .95, .50), rotate=[-25, 0, 0]), patch("throat", (0, 1.73, 1.08), (.34, .55, .26), rotate=[35, 0, 0]), patch("belly", (0, .93, .0), (.55, .22, 1.4))],
                    W, .010, blend=.06, only=(*TRUNK, "neck", "chestfur", "fl_point", "fr_point"))
    return done("Dingo standing: lean ginger wild dog with tall pointed ears, cream muzzle, throat, chest and paws, long legs and a bushy tail with a pale tip.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], *tail, white], (0, 2.22, 1.12), .36, k=1/3, eyes=hd["eyes"], horn=b.horn, thick=.10, g=.85, setting=("desert",))


# ====================================================================== hyrax
@piece("hyrax")
def hyrax():
    # rock hyrax crouching, 50 cm long, 27 cm high (built five times as large)
    C, D, LT, F = "#97795a", "#77604a", "#c8ac82", "#4a3a30"
    core = [spl("barrel", [(0, .74, .42, .40), (0, .76, -.05, .56), (0, .76, -.50, .60), (0, .62, -.82, .42)], C, 0), ab("hip", [.20, .62, -.50], [.68, .84, .90], C, blend=.16, **MX), ab("chest", [0, .66, .40], [.76, .72, .70], C, blend=.14)]
    neck = [spl("neck", [(0, .80, .45, .36), (0, .98, .78, .29)], C, .14)]
    limbs = [spl("leg_f", [(.25, .60, .48, .19), (.30, .28, .70, .13), (.30, .12, .80, .10)], C, .08, **MX), spl("leg_h", [(.42, .50, -.42, .22), (.50, .15, -.40, .14), (.50, .09, -.12, .09)], C, .10, **MX)]
    toes = []
    for n, x, z in (("f", .30, .84), ("h", .50, -.06)):
        toes.append(ab(f"pad{n}", [x, .085, z], [.24, .17, .26], F, blend=.02, **MX))
        for i, dx in enumerate((-.08, 0, .08)): toes.append(spl(f"toe{n}{i}", [(x+dx*.6, .10, z+.03, .055), (x+dx*1.15, .055, z+.16-abs(dx)*.3, .045)], F, .012, **MX))
    h = Head(C)
    h.mass(spl("topline", [(0, .06, .16, .30), (0, .08, .42, .28), (0, -.03, .66, .19), (0, -.08, .84, .135)], C), ab("cheek", [.13, -.10, .38], [.34, .38, .46], C, blend=.09, **MX),
           spl("jaw", [(0, -.18, .32, .18), (0, -.19, .66, .11)], C, .08))
    h.mass(patches("pale", h.coat[:4], [patch("chin", (0, -.24, .60), (.50, .24, .60)), patch("brow", (.20, .22, .52), (.12, .09, .18), mirror="x")], LT, .008, blend=.03))
    h.coat.append(ab("nose", [0, -.035, .955], [.15, .10, .09], "#2a1c18", blend=.015))
    h.line("split", [(0, -.07), (0, -.15), (0, -.20)], .010, F, view=lambda x, y: (A([x, y, 3.]), A([0, 0, -1.])), deep=.012, mirror=None)
    h.line("mouth", [(.93, -.18), (.78, -.19), (.64, -.16)], .014, F, deep=.012)
    h.eye((.14, .06, .50), 48, .085, .072, 4, sink=.08, iris="#1a0c06", el=5)
    h.ear((.24, .24, .16), (-5, 25, -35), .20, .24, c=D, inner="#4a362a", kind="round")
    for i, (y, z) in enumerate(((-.07, .88), (-.11, .86))):
        h.coat.append(spl(f"whisk{i}", [(.07, y, z, .012), (.24, y-.01-.02*i, z-.02, .011), (.38, y-.05-.03*i, z-.09, .010)], "#3a2e28", .005, **MX))
    hd, _ = put(h, (0, 1.06, .66), 10, .70)
    back = patches("back", core+neck, [patch("b", (0, 1.36, -.4), (.95, .50, 1.6))], D, .008, blend=.1)
    under = patches("under", core+neck+limbs, [patch("u", (0, .24, .1), (1.0, .55, 1.6)), patch("bib", (0, .60, .82), (.56, .60, .40))], LT, .011, blend=.1)
    return done("Rock hyrax crouching: round compact brown furry animal with a blunt face, small round ears, big dark eyes, whiskers, pale belly and short legs with dark toes.",
                core[:1], [*core, *neck, *limbs, *toes, *hd["coat"], back, under], (0, 1.30, .98), .50, k=.215, eyes=hd["eyes"], thick=.10, g=.85, setting=("desert",))


# ====================================================================== wild boar
@piece("wild_boar")
def wild_boar():
    # 90 cm at the shoulder, 1.6 m long: high shoulders, sloping rump, huge wedge head, tusks, bristle crest
    C, D, K, SN = "#7a644c", "#4a3b30", "#2a211c", "#a87c6c"
    b = body(H=.86, L=1.10, belly=.40, r=.25, t=.078, c=C, hoof=dict(r=.050, h=.065, horn="#2e2622", cloven=True), step=.14, chest=1.08, rump=.88)
    neck = [spl("neck", [(0, .68, .36, .26), (0, .70, .60, .215)], C, .09), ab("hump", [0, .78, .28], [.36, .34, .54], C, blend=.10)]
    crest = [spl("crest", [(0, .90, .62, .045), (0, 1.00, .42, .070), (0, .94, .08, .055), (0, .84, -.24, .020)], D, .045)]
    h = Head(C)
    h.mass(spl("topline", [(0, .08, .08, .24), (0, .04, .34, .205), (0, -.05, .66, .115), (0, -.10, .93, .095)], C), ab("jowl", [.08, -.11, .28], [.24, .36, .46], C, blend=.08, **MX),
           spl("jaw", [(0, -.18, .30, .13), (0, -.20, .62, .080), (0, -.18, .87, .058)], C, .06))
    h.mass(patches("dark", h.coat[:4], [patch("snout", (0, -.06, .90), (.34, .30, .34))], D, .008, blend=.04))
    h.coat.append(spl("disc_rim", [(0, -.102, .93, .105), (0, -.108, 1.005, .102)], SN, .012))
    h.coat.append(ab("disc_hollow", [0, -.108, 1.125], [.15, .15, .06], "#8a5a50", mode="sub", blend=.008))
    h.coat.append(ab("nostril", [.038, -.108, 1.09], [.040, .058, .08], "#2a1612", mode="sub", blend=.004, **MX))
    h.line("mouth", [(.92, -.19), (.78, -.205), (.56, -.17)], .016, "#2a1a14", deep=.016)
    h.eye((.14, .05, .40), 56, .048, .034, -8, sink=.10, iris="#1c100a", el=6, brow=.8)
    h.ear((.15, .19, .08), (-14, 25, -28), .34, .22, c=D, inner="#1e1612")
    h.horn.append(spl("tusk", [(.085, -.18, .80, .030), (.140, -.14, .84, .024), (.150, -.05, .82, .009)], "#efe6cc", .006, **MX))
    hd, _ = put(h, (0, .78, .60), 30, .54)
    tail = [spl("tail", [(0, .72, -.50, .030), (0, .56, -.58, .022), (0, .40, -.58, .020)], C, .02), spl("tuft", [(0, .44, -.58, .028), (0, .32, -.585, .040), (0, .22, -.58, .010)], K, .01)]
    recolour(b.coat, ("_cannon", "_pastern", "_joint"), K)
    recolour(b.coat, ("_gaskin", "_forearm"), D)
    return done("Wild boar standing: dark grizzled brown hog with high shoulders, a bristly crest, a long wedge head ending in a flat snout disc, curved tusks, upright dark-lined ears and short legs.",
                b.core[:1], [*b.coat, *neck, *crest, *hd["coat"], *tail], (0, .98, .76), .30, eyes=hd["eyes"], horn=[*b.horn, *hd["horn"]], thick=.05, g=.85, setting=("forest",))


# ====================================================================== water buffalo
@piece("water_buffalo")
def water_buffalo():
    # 1.55 m at the shoulder, 2.6 m long, horns 1.3 m from tip to tip, swept out, back and up
    C, D, MZ, H = "#57504d", "#453e3c", "#6e6460", "#77695a"
    b = body(H=1.52, L=1.85, belly=.45, r=.43, t=.135, c=C, hoof=dict(r=.105, h=.11, horn="#2c2624", cloven=True), step=.18, chest=1.02)
    neck = [spl("neck", [(0, 1.20, .66, .34), (0, 1.33, .98, .235), (0, 1.38, 1.16, .18)], C, .10), spl("dewlap", [(0, .90, .80, .16), (0, 1.02, 1.04, .11), (0, 1.22, 1.20, .09)], C, .09),
            ab("withers", [0, 1.40, .40], [.42, .36, .70], C, blend=.12)]
    h = uhead(C, MZ, w=1.30, mw=1.30, deep=1.05, ear=(.38, .22), earrot=(8, 20, -98), earat=(.14, .08, .08), eye=(.055, .038), nose="#1c1614", inner="#a07a70", tip=1.05)
    hd, P = put(h, (0, 1.46, 1.08), 42, .66)
    o = P(0, .17, .12)
    hp = rel(o, [(.05, 0, 0, .092), (.28, .03, -.04, .082), (.52, .10, -.13, .064), (.62, .27, -.20, .046), (.52, .42, -.24, .016)])
    boss = [spl("boss", rel(o, [(-.14, .01, 0, .058), (0, .045, .01, .070), (.14, .01, 0, .058)]), H, .02), spl("horn", hp, H, .025, **MX), *rings("ridge", hp, (.12, .20, .28, .36, .44), "#665a4c", 1.10, .022)]
    tail = [spl("tail", [(0, 1.38, -.90, .06), (0, 1.15, -1.03, .042), (0, .70, -1.02, .034)], C, .03), spl("switch", [(0, .76, -1.02, .044), (0, .58, -1.02, .085), (0, .34, -1.00, .018)], "#2a2422", .015)]
    return done("Water buffalo standing: massive slate-black bovine with wide ridged horns sweeping out, back and up in a crescent, broad muzzle, drooping side ears and a tufted tail.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], *tail], P(0, .17, .30), .36, meat="beef", eyes=hd["eyes"], horn=[*b.horn, *boss], thick=.09, g=.9, setting=("farm",))


# ====================================================================== deer
@piece("elk")
def elk():
    # 1.45 m at the shoulder, antlers to 2.8 m
    C, D, M, W = "#c4a176", "#5c3a24", "#4a2e1e", "#f0e6d0"
    b = body(H=1.45, L=1.60, belly=.55, r=.29, t=.088, c=C, hoof=dict(r=.062, h=.085, horn="#2e2420", cloven=True), step=.15, chest=1.04)
    neck = [spl("neck", [(0, 1.20, .56, .25), (0, 1.55, .84, .15), (0, 1.82, .97, .105)], D, .09), spl("ruff", [(0, 1.14, .74, .14), (0, 1.36, .88, .135), (0, 1.66, 1.00, .075)], M, .07)]
    h = uhead(D, "#6e4c36", w=1.10, mw=1.0, ear=(.46, .21), earrot=(-6, 10, -55), earat=(.12, .10, .08), inner="#c4a48a", nose="#181210")
    hd, P = put(h, (0, 1.91, .95), 32, .48)
    o = P(.0, .17, .17); c = "#b29470"
    beam = rel(o, [(.065, -.02, 0, .040), (.20, .20, -.08, .034), (.38, .42, -.22, .030), (.48, .64, -.34, .025), (.56, .86, -.33, .012)])
    ant = [spl("beam", beam, "#8a6c4c", .02, **MX), tine("brow_t", rel(o, [(.08, .02, .02, .026), (.14, .09, .24, .019), (.17, .24, .34, .009)]), c),
           tine("bez", rel(o, [(.17, .16, -.06, .025), (.27, .24, .17, .018), (.30, .40, .25, .009)]), c), tine("trez", rel(o, [(.35, .39, -.20, .024), (.46, .53, -.02, .017), (.46, .69, .06, .009)]), c),
           tine("royal", rel(o, [(.47, .62, -.33, .022), (.66, .73, -.38, .015), (.74, .86, -.40, .008)]), c)]
    recolour(b.coat, ("_forearm", "_gaskin"), "#7a5236"); recolour(b.coat, ("_joint", "_cannon", "_pastern"), D)
    rump = patches("rump", b.coat[:8], [patch("r", (0, 1.24, -.82), (.46, .52, .30))], W, .010, blend=0, only=(*TRUNK, "hl_ham", "hr_ham"))
    tail = [spl("tail", [(0, 1.34, -.76, .065), (0, 1.18, -.84, .045)], W, .02)]
    return done("Elk standing: large tan deer with a dark brown head, shaggy neck and legs, a pale rump and tall branching antlers sweeping back.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], rump, *tail], P(0, .17, .28), .24, meat="meat", eyes=hd["eyes"], horn=b.horn, extra=[("Bone", "bone", ant, .5)], thick=.06, g=.85, setting=("forest",))


@piece("reindeer")
def reindeer():
    # 1.10 m at the shoulder, antlers to 2.1 m: grey-brown with a white neck mane and a forward brow shovel
    C, D, W, FC = "#97826c", "#5e4c40", "#f0ebe0", "#7a6454"
    b = body(H=1.10, L=1.30, belly=.52, r=.245, t=.076, c=C, hoof=dict(r=.066, h=.07, horn="#2e2620", cloven=True), step=.12)
    neck = [spl("neck", [(0, .92, .44, .22), (0, 1.15, .68, .14), (0, 1.33, .80, .105)], W, .08), spl("mane", [(0, .90, .60, .14), (0, .82, .66, .13), (0, .70, .66, .035)], W, .07),
            spl("throat", [(0, 1.02, .70, .12), (0, 1.22, .86, .065)], W, .06)]
    h = uhead(FC, "#d8cfc0", w=1.16, mw=1.25, ear=(.33, .21), earrot=(-6, 15, -55), earat=(.13, .12, .08), inner="#d8c8b4", nose="#2a1e1a", tip=1.05)
    hd, P = put(h, (0, 1.40, .80), 34, .42)
    o = P(0, .17, .17); c = "#b8a07e"
    beam = rel(o, [(.055, -.02, 0, .030), (.16, .18, -.17, .026), (.27, .40, -.22, .024), (.30, .60, -.10, .022), (.27, .72, .08, .011)])
    ant = [spl("beam", beam, "#8e7254", .015, **MX), tine("brow_t", rel(o, [(.05, .0, .01, .022), (.07, .10, .18, .018), (.06, .13, .30, .014)]), c),
           tine("shovel1", rel(o, [(.065, .10, .20, .018), (.07, .22, .28, .009)]), c), tine("shovel2", rel(o, [(.068, .115, .26, .016), (.075, .17, .39, .008)]), c),
           tine("bez", rel(o, [(.14, .14, -.14, .020), (.24, .22, .07, .015), (.25, .34, .16, .009)]), c), tine("back_t", rel(o, [(.27, .39, -.22, .019), (.34, .48, -.36, .009)]), c),
           tine("top1", rel(o, [(.30, .59, -.11, .018), (.37, .74, -.13, .009)]), c), tine("top2", rel(o, [(.29, .66, .0, .017), (.33, .79, .04, .008)]), c)]
    recolour(b.coat, ("_forearm", "_gaskin", "_joint", "_cannon"), D); recolour(b.coat, ("_pastern",), W)
    pale = patches("white", b.coat[:10], [patch("flank", (.26, .68, -.05), (.20, .12, .80), mirror="x"), patch("rump", (0, .99, -.66), (.34, .36, .24)), patch("belly", (0, .56, -.05), (.40, .10, .75))],
                   W, .008, blend=0, only=(*TRUNK, "hl_ham", "hr_ham"))
    tail = [spl("tail", [(0, 1.02, -.62, .050), (0, .90, -.70, .032)], W, .02)]
    return done("Reindeer standing: grey-brown deer with a thick white neck and chest mane, pale rump and ankles, broad hooves and curved antlers with a shovel over the face.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], pale, *tail], P(0, .17, .28), .22, eyes=hd["eyes"], horn=b.horn, extra=[("Bone", "bone", ant, .5)], thick=.05, g=.85, setting=("forest",))


# ====================================================================== wildebeest
@piece("wildebeest")
def wildebeest():
    # 1.35 m at the shoulder: high heavy forequarters, low rump, thin legs, long black face, beard, mane, striped flanks
    C, D, K, LG = "#7e6e60", "#54463c", "#241e1c", "#8a6444"
    b = body(H=1.28, L=1.45, belly=.52, r=.255, t=.078, c=C, hoof=dict(r=.058, h=.075, horn="#2a221e", cloven=True), step=.14, chest=1.14, rump=.86)
    neck = [ab("hump", [0, 1.23, .34], [.34, .40, .66], C, blend=.12), spl("neck", [(0, 1.08, .50, .25), (0, 1.22, .76, .165), (0, 1.30, .94, .12)], C, .09)]
    h = uhead(K, "#2c2422", w=1.08, mw=1.22, ear=(.34, .15), earc="#6a5444", earrot=(5, 15, -95), earat=(.13, .08, .06), inner="#3a2a22", nose="#100c0c", eye=(.052, .038), iris="#4a2c10")
    hd, P = put(h, (0, 1.38, .92), 60, .56)
    o = P(0, .17, .14); hc = "#8e8478"
    hp = rel(o, [(.04, .0, 0, .055), (.19, -.03, -.01, .046), (.32, .02, -.02, .036), (.32, .16, -.03, .027), (.23, .27, -.03, .010)])
    horns = [spl("boss", rel(o, [(-.08, -.005, 0, .038), (0, .02, 0, .045), (.08, -.005, 0, .038)]), "#5a5048", .02), spl("horn", hp, hc, .02, **MX)]
    beard_ = [spl(f"beard{i}", [(0, y, z, r), (0, y-.19, z-.03, r*.75), (0, y-.33, z-.07, .010)], c, .025) for i, (y, z, r, c) in enumerate(((1.04, 1.12, .042, K), (1.01, .97, .052, "#b09468"), (.98, .80, .050, "#8a7050")))]
    mane = [spl("mane", [(0, 1.55, 1.00, .030), (0, 1.50, .72, .058), (0, 1.45, .42, .050), (0, 1.33, .12, .014)], K, .025),
            *[spl(f"manel{i}", [(0, y, z, .048), (.14, y-.13, z-.05, .036), (.17, y-.30, z-.12, .008)], K, .02, **MX) for i, (y, z) in enumerate(((1.47, .78), (1.42, .58)))]]
    under = [*b.coat, *neck]
    stripes = patches("stripes", under, [box(f"s{i}", [0, 1.12, z], [1.0, .56-.03*i, .032+.004*(i % 2)], K, rotate=[14, 0, 0], round=1, mode="add") for i, z in enumerate((.56, .44, .31, .17, .03, -.11))],
                      D, .009, blend=0, only=(*TRUNK, "neck", "hump", "fl_blade", "fr_blade", "fl_triceps", "fr_triceps"))
    recolour(b.coat, ("_forearm", "_gaskin", "_joint", "_cannon", "_pastern"), LG)
    tail = [spl("tail", [(0, 1.06, -.68, .045), (0, .94, -.82, .050), (0, .70, -.84, .042)], D, .02), spl("switch", [(0, .84, -.83, .06), (0, .54, -.86, .095), (0, .24, -.82, .014)], K, .02)]
    return done("Wildebeest standing: grey-brown antelope with high shoulders and low rump, black long face, curved cow-like horns, black mane, pale beard, dark flank stripes and a black tail.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], stripes, *mane, *beard_, *tail], P(0, .17, .28), .24, eyes=hd["eyes"], horn=[*b.horn, *horns], thick=.055, g=.85, setting=("desert",))


# ====================================================================== goats and sheep
@piece("ibex")
def ibex():
    # Alpine ibex, 92 cm at the shoulder, horns 80 cm along the curve
    C, D, W, H = "#b4916c", "#6e5140", "#ece2cc", "#8a7460"
    b = body(H=.90, L=1.02, belly=.48, r=.205, t=.068, c=C, hoof=dict(r=.042, h=.055, horn="#2e2620", cloven=True), step=.11, chest=1.08)
    neck = [spl("neck", [(0, .76, .36, .18), (0, .98, .54, .11), (0, 1.11, .62, .082)], C, .07)]
    h = uhead(C, "#e2d4bc", w=1.12, mw=1.05, ear=(.40, .19), earrot=(0, 15, -75), earat=(.13, .08, .06), inner="#e0cab0", iris="#8a5a14", eye=(.060, .045))
    hd, P = put(h, (0, 1.17, .61), 38, .33)
    o = P(0, .19, .20)
    hp = rel(o, [(.040, -.02, 0, .040), (.085, .24, -.05, .036), (.15, .36, -.24, .030), (.21, .30, -.45, .022), (.24, .16, -.52, .009)])
    horns = [spl("horn", hp, H, .015, **MX), *rings("knob", hp, (.10, .18, .26, .34, .42, .50, .58, .66, .74), "#9e8a72", 1.24, .022)]
    chin = P(0, -.17, .72)
    bd = [beard("beard", chin+A([0, .02, 0]), .17, .030, D)]
    recolour(b.coat, ("_forearm", "_gaskin", "_joint", "_cannon", "_pastern"), D)
    belly = patches("pale", b.coat[:10], [patch("flank", (.20, .47, -.06), (.20, .11, .56), mirror="x"), patch("rump", (0, .80, -.52), (.26, .30, .20))], W, .007, blend=0, only=(*TRUNK, "hl_ham", "hr_ham"))
    knees = [ab(f"knee_{n}", [j["wri"][0], j["wri"][1], j["wri"][2]+.028], [.062, .085, .050], W, blend=.008) for n, j in b.J.items() if n[0] == "f"]
    tail = [spl("tail", [(0, .84, -.47, .050), (0, .76, -.56, .025)], D, .02)]
    return done("Alpine ibex standing: stocky tan wild goat with huge ridged horns curving back, a short beard, dark legs with pale knees and a pale belly line.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], *bd, belly, *knees, *tail], P(0, .17, .30), .17, eyes=hd["eyes"], horn=[*b.horn, *horns], thick=.045, g=.85, setting=("forest",))


@piece("mountain_goat")
def mountain_goat():
    # 95 cm at the shoulder: white shaggy coat, shoulder hump, beard, thick pantaloons, short black horns
    C, S, K = "#f4f0e4", "#e8e2d2", "#2e2826"
    b = body(H=.90, L=1.00, belly=.46, r=.235, t=.082, c=C, hoof=dict(r=.050, h=.060, horn=K, cloven=True), step=.11, chest=1.08)
    neck = [spl("neck", [(0, .80, .34, .21), (0, .99, .52, .125), (0, 1.11, .60, .090)], C, .08), ab("hump", [0, .92, .24], [.34, .30, .48], C, blend=.09), ab("rumpfur", [0, .80, -.34], [.42, .34, .40], C, blend=.08)]
    shag = [spl("skirt", [(.17, .58, .30, .07), (.18, .50, .05, .085), (.17, .56, -.28, .07)], C, .08, **MX), spl("bib", [(0, .82, .52, .12), (0, .58, .52, .09), (0, .45, .50, .025)], C, .07)]
    for n, j in b.J.items():
        x, z = j["foot"][0], j["foot"][2]
        p = j["wri"] if n[0] == "f" else j["hock"]
        shag.append(spl(f"{n}_pant", [(x, .52, p[2], .082), (x, .34, p[2], .070), (x, .22, p[2]+.005, .040)], C, .04))
    h = uhead(C, "#e4ded2", w=1.05, mw=.95, ear=(.36, .17), earrot=(0, 15, -72), earat=(.12, .08, .06), inner="#d8b8a8", nose=K, mouth=K, iris="#3a2408")
    hd, P = put(h, (0, 1.17, .60), 42, .34)
    o = P(0, .18, .20)
    horns = [spl("horn", rel(o, [(.035, -.02, 0, .027), (.060, .12, -.015, .019), (.085, .21, -.07, .013), (.095, .25, -.13, .006)]), K, .008, **MX),
             ab("nose_tip", R(P(0, -.035, .985)), [.052, .032, .032], K, blend=.008)]
    bd = [beard("beard", P(0, -.16, .60), .22, .045, C)]
    tail = [spl("tail", [(0, .84, -.46, .060), (0, .74, -.55, .035)], C, .03)]
    return done("Mountain goat standing: white shaggy goat with a shoulder hump, long beard, woolly trousers on the legs, black nose and hooves and short black horns curving back.",
                b.core[:1], [*b.coat, *neck, *shag, *hd["coat"], *bd, *tail], P(0, .17, .28), .18, eyes=hd["eyes"], horn=[*b.horn, *horns], thick=.05, g=1.0, setting=("forest",))


@piece("bighorn_sheep")
def bighorn_sheep():
    # ram, 95 cm at the shoulder, massive horns curled a full turn beside the head
    C, D, W, H = "#93745a", "#66503e", "#efe7d6", "#b89870"
    b = body(H=.95, L=1.12, belly=.49, r=.225, t=.072, c=C, hoof=dict(r=.050, h=.062, horn="#3a2e26", cloven=True), step=.12, chest=1.10)
    neck = [spl("neck", [(0, .82, .40, .21), (0, 1.00, .58, .14), (0, 1.14, .67, .11)], C, .08)]
    h = uhead(C, W, w=1.20, mw=1.05, ear=(.30, .16), earrot=(10, 10, -92), earat=(.14, .02, .12), inner="#b08c74", iris="#9a6a18", eye=(.058, .042))
    hd, P = put(h, (0, 1.22, .66), 30, .34)
    o = P(0, .17, .20)
    hp = rel(o, [(.055, -.01, 0, .066), (.150, .045, -.10, .066), (.215, -.035, -.20, .058), (.240, -.19, -.15, .048), (.245, -.24, .00, .037), (.265, -.17, .12, .026), (.34, -.08, .15, .008)])
    horns = [spl("horn", hp, H, .012, **MX), *rings("ridge", hp, (.08, .15, .22, .29, .36, .43, .50, .57), "#9c7e5a", 1.10, .016)]
    recolour(b.coat, ("_forearm", "_gaskin", "_joint", "_cannon", "_pastern"), D)
    pale = patches("pale", b.coat[:10], [patch("rump", (0, .86, -.58), (.40, .40, .24)), patch("belly", (0, .50, -.04), (.34, .10, .62))], W, .007, blend=0, only=(*TRUNK, "hl_ham", "hr_ham"))
    tail = [spl("tail", [(0, .86, -.53, .032), (0, .76, -.60, .022)], D, .015)]
    return done("Bighorn sheep ram standing: muscular brown sheep with thick ridged horns curled in a full spiral beside the face, white muzzle and rump.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], pale, *tail], P(0, .17, .28), .18, eyes=hd["eyes"], horn=[*b.horn, *horns], thick=.045, g=.85, setting=("forest",))


# ====================================================================== alpaca
@piece("alpaca")
def alpaca():
    # 90 cm at the withers, 1.55 m to the ear tips: fleece in soft lobes, long upright neck, small head with a topknot
    C, S, F, K = "#e6d6b4", "#dccaa4", "#f0e6d0", "#5a4838"
    b = body(H=.90, L=.90, belly=.47, r=.235, t=.082, c=C, hoof=dict(r=.042, h=.045, horn=K, cloven=True), step=.10, chest=1.04)
    fleece = [spl("neck", [(0, .78, .34, .19), (0, 1.02, .43, .125), (0, 1.33, .46, .100)], C, .06)]
    for i, (x, y, z, d) in enumerate(((.10, .80, .24, .32), (.10, .80, -.12, .34), (.09, .79, -.34, .32), (0, .84, .05, .34), (.11, .64, -.28, .26), (.10, .62, .22, .26))):
        fleece.append(ab(f"lobe{i}", [x, y, z], [d, d*.92, d*1.05], C, blend=.035, **(MX if x else {})))
    for n, j in b.J.items():
        x, z = j["foot"][0], j["foot"][2]
        p = j["wri"] if n[0] == "f" else j["hock"]
        fleece.append(spl(f"{n}_fleece", [(x, .48, p[2], .078), (x, .30, p[2], .064), (x, .13, z-.04, .056), (x, .085, z-.02, .046)], C, .03))
    h = Head(F)
    h.mass(spl("topline", [(0, .08, .14, .215), (0, .06, .40, .19), (0, -.04, .70, .125), (0, -.07, .86, .100)], F), ab("cheek", [.09, -.08, .30], [.22, .32, .40], F, blend=.08, **MX),
           spl("jaw", [(0, -.16, .30, .12), (0, -.17, .76, .070)], F, .07), ab("topknot", [0, .27, .20], [.40, .30, .36], C, blend=.04), ab("fringe", [.09, .27, .34], [.21, .18, .22], C, blend=.025, **MX),
           ab("nape", [0, .02, .08], [.40, .44, .30], C, blend=.08))
    h.coat.append(ab("nose", [0, -.035, .955], [.11, .07, .07], "#4a342c", blend=.012))
    h.line("split", [(0, -.06), (0, -.12), (0, -.17)], .009, K, view=lambda x, y: (A([x, y, 3.]), A([0, 0, -1.])), deep=.01, mirror=None)
    h.line("mouth", [(.93, -.155), (.82, -.17), (.70, -.14)], .012, K, deep=.011)
    h.eye((.12, .05, .44), 56, .065, .050, -4, sink=.08, iris="#1c100a", el=4)
    h.ear((.14, .28, .10), (-6, 12, -16), .46, .18, c=F, inner="#d8b4a0")
    hd, P = put(h, (0, 1.38, .41), 16, .31)
    tail = [spl("tail", [(0, .86, -.43, .070), (0, .70, -.52, .045)], C, .03)]
    return done("Alpaca standing: cream woolly camelid with a long upright fleecy neck, small face with a woolly topknot, short spear-shaped ears and fluffy legs.",
                b.core[:1], [*b.coat, *fleece, *hd["coat"], *tail], P(0, .2, .35), .15, eyes=hd["eyes"], horn=b.horn, mat="wool", name="Wool", thick=.05, g=.95, setting=("farm",))


# ====================================================================== mule and pony
@piece("mule")
def mule():
    # 1.45 m at the withers: horse body on lean donkey legs, long straight head, very long ears, short upright mane
    C, D, W, K = "#7a604e", "#4a3a32", "#e8ddc8", "#261e1c"
    b = body(H=1.42, L=1.55, belly=.52, r=.275, t=.084, c=C, hoof=dict(r=.062, h=.085, horn="#3a302a", cloven=False), step=.14)
    neck = [spl("neck", [(0, 1.18, .54, .23), (0, 1.48, .80, .14), (0, 1.70, .93, .095)], C, .08), spl("crest", [(0, 1.42, .38, .09), (0, 1.68, .66, .08), (0, 1.80, .90, .065)], C, .06)]
    h = uhead(C, W, w=1.08, mw=1.0, deep=1.08, ear=(.66, .19), earrot=(-6, 12, -18), inner="#c8ac94", nose="#2a1c1a", mouth="#6a4a40", eye=(.060, .044))
    h.mass(patches("pale", h.coat[:5], [patch("ring", (.12, .09, .35), (.14, .14, .18), mirror="x")], W, .008, blend=0))
    h.coat.append(spl("eartip", [(.135, .60, .04, .040), (.175, .80, .03, .012)], K, .012, **MX))
    hd, P = put(h, (0, 1.79, .91), 46, .62)
    mane = [spl("mane", [(0, 1.93, 1.00, .025), (0, 1.90, .84, .050), (0, 1.78, .64, .052), (0, 1.62, .46, .048), (0, 1.47, .28, .012)], K, .02)]
    tail = [spl("tail", [(0, 1.30, -.76, .055), (0, 1.12, -.87, .045), (0, .80, -.88, .038)], D, .02), spl("switch", [(0, .92, -.88, .06), (0, .62, -.89, .095), (0, .30, -.86, .018)], K, .02)]
    recolour(b.coat, ("_cannon", "_pastern", "_joint"), D)
    pale = patches("belly", b.coat[:6], [patch("u", (0, .74, -.05), (.60, .22, 1.20))], "#cdb99c", .008, blend=.05, only=TRUNK)
    return done("Mule standing: brown-grey with very long upright ears, a long head with white muzzle and eye rings, short upright black mane, lean dark legs and a tail ending in a black switch.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], pale, *mane, *tail], P(0, .17, .28), .26, eyes=hd["eyes"], horn=b.horn, thick=.06, g=.85, setting=("farm",))


@piece("pony")
def pony():
    # 1.10 m at the withers: stocky chestnut with a long flaxen mane, forelock and tail, short head, small ears
    C, D, F = "#b4622e", "#8a4a26", "#ecd49c"
    b = body(H=1.08, L=1.30, belly=.43, r=.30, t=.094, c=C, hoof=dict(r=.075, h=.080, horn="#5e4c3c", cloven=False), step=.12, sag=.035, chest=1.05, rump=1.10)
    neck = [spl("neck", [(0, .90, .42, .25), (0, 1.14, .62, .175), (0, 1.28, .73, .115)], C, .08), spl("crest", [(0, 1.08, .26, .12), (0, 1.30, .50, .105), (0, 1.39, .73, .075)], C, .06),
            ab("buttock", [.13, .85, -.50], [.30, .40, .33], C, blend=.08, **MX)]
    h = uhead(C, "#c89470", w=1.18, mw=1.05, deep=1.1, ear=(.25, .15), earrot=(-4, 14, -16), inner="#6a4030", nose="#3a201a", eye=(.066, .050))
    hd, P = put(h, (0, 1.34, .75), 48, .50)
    mane = [spl("ridge", [(0, 1.49, .80, .050), (0, 1.43, .58, .085), (0, 1.26, .34, .075), (0, 1.11, .15, .025)], F, .03)]
    for i, (y, z) in enumerate(((1.47, .75), (1.43, .62), (1.34, .50), (1.25, .39))):
        mane.append(spl(f"mane{i}", [(0, y, z, .070), (.17, y-.10, z-.03, .080), (.22, y-.34-.02*i, z-.07, .018)], F, .035, **MX))
    fore = [spl(f"forelock{i}", [(x*.3, 1.53, .78, .065), (x, 1.49, .93, .056), (x*1.5, y, z, .014)], F, .025) for i, (x, y, z) in enumerate(((0, 1.32, 1.03), (.060, 1.29, .98), (-.060, 1.25, 1.00)))]
    tail = [spl("tail", [(0, 1.00, -.62, .075), (0, .94, -.78, .12), (0, .56, -.82, .13), (0, .14, -.78, .022)], F, .03), spl("tail2", [(.03, .88, -.74, .07), (.09, .55, -.76, .07), (.07, .24, -.72, .014)], F, .03, **MX)]
    recolour(b.coat, ("_pastern",), D)
    return done("Pony standing: small stocky chestnut with short legs, round belly, small ears, a thick flaxen mane and forelock and a long flaxen tail.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], *mane, *fore, *tail], P(0, .17, .28), .26, eyes=hd["eyes"], horn=b.horn, thick=.06, g=.8, setting=("farm",))


# ====================================================================== tapir
@piece("tapir")
def tapir():
    # 95 cm at the shoulder, 2 m long: round barrel and rump, short legs, drooping trunk snout, round white-edged ears
    C, D, LT, W = "#6e6360", "#564c4a", "#a89c92", "#ece6da"
    b = body(H=.96, L=1.45, belly=.40, r=.31, t=.098, c=C, hoof=dict(r=.072, h=.065, horn="#3a322e", cloven=True), step=.13, chest=.98, rump=1.12, blend=.08)
    neck = [spl("neck", [(0, .72, .50, .27), (0, .76, .76, .19), (0, .78, .90, .14)], C, .10), ab("rumpm", [0, .72, -.45], [.62, .60, .66], C, blend=.12)]
    h = Head(C)
    h.mass(spl("topline", [(0, .09, .10, .23), (0, .09, .34, .205), (0, -.02, .60, .12), (0, -.12, .82, .085)], C), ab("jowl", [.08, -.10, .26], [.24, .36, .44], C, blend=.08, **MX),
           spl("trunk", [(0, -.05, .66, .10), (0, -.14, .86, .080), (0, -.30, .99, .065), (0, -.46, 1.02, .058)], C, .06), spl("jaw", [(0, -.18, .30, .12), (0, -.24, .60, .062)], C, .05))
    h.mass(patches("pale", [h.coat[0], h.coat[1], h.coat[3]], [patch("chk", (.14, -.17, .30), (.30, .28, .56), mirror="x"), patch("lip", (0, -.27, .60), (.26, .14, .34))], LT, .008, blend=.05))
    h.coat.append(ab("nostril", [.028, -.49, 1.05], [.030, .048, .060], "#241c1c", mode="sub", blend=.004, **MX))
    h.line("mouth", [(.70, -.26), (.56, -.25), (.42, -.20)], .013, "#2e2422", deep=.014)
    h.eye((.14, .04, .40), 60, .048, .036, -6, sink=.10, iris="#1c100a", el=5, brow=.8)
    h.ear((.16, .25, .10), (-6, 20, -32), .24, .20, c=D, inner="#2e2624", kind="round")
    h.coat.append(spl("earrim", [(.21, .40, .10, .020), (.27, .46, .10, .022), (.32, .40, .10, .018)], W, .006, **MX))
    hd, P = put(h, (0, .86, .80), 14, .52)
    tail = [spl("tail", [(0, .80, -.74, .045), (0, .70, -.80, .025)], C, .02)]
    recolour(b.coat, ("_cannon", "_pastern", "_joint", "_forearm", "_gaskin"), D)
    return done("Tapir standing: grey-brown barrel-bodied animal with short legs, a rounded rump, a short drooping trunk, pale cheeks and round ears with white edges.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], *tail], P(0, .2, .30), .25, eyes=hd["eyes"], horn=b.horn, mat="skin", name="Skin", thick=.06, g=.9, setting=("forest",))


# ====================================================================== okapi
@piece("okapi")
def okapi():
    # 1.55 m at the shoulder, 2 m to the ears: sloping back, big ears, chestnut body, zebra-striped haunches, white stockings
    C, D, W, K, FC = "#7c3822", "#4e241a", "#f2ece0", "#241816", "#d8ccbc"
    b = body(H=1.50, L=1.45, belly=.55, r=.28, t=.086, c=C, hoof=dict(r=.062, h=.080, horn="#241c1a", cloven=True), step=.16, chest=1.10, rump=.90)
    neck = [spl("neck", [(0, 1.28, .48, .25), (0, 1.62, .76, .135), (0, 1.86, .91, .095)], C, .09), ab("withers", [0, 1.38, .28], [.34, .36, .56], C, blend=.10)]
    h = uhead(FC, "#3a2a28", w=1.10, mw=1.0, ear=(.62, .32), earc="#6a3020", earrot=(-4, 18, -42), earat=(.12, .12, .08), inner="#3a1c16", nose="#141010", eye=(.062, .046))
    h.mass(patches("forehead", h.coat[:6], [patch("top", (0, .22, .26), (.24, .22, .56)), patch("back", (0, .08, .02), (.46, .44, .30))], "#6e2e1c", .009, blend=.04))
    h.mass(patches("bridge", h.coat[:6], [patch("br", (0, .09, .62), (.09, .14, .52))], "#3a241e", .012, blend=.02))
    hd, P = put(h, (0, 1.94, .89), 40, .52)
    h_cones = [spl("ossicone", [(P(.07, .18, .24)[0], P(.07, .18, .24)[1], P(.07, .18, .24)[2], .026), (.055, P(.07, .34, .20)[1], P(.07, .34, .20)[2], .014)], "#5a3a2e", .01, **MX)]
    recolour(b.coat, ("_forearm", "_gaskin", "_joint", "_cannon", "_pastern"), W)
    bands = []
    for n, j in b.J.items():
        x, z = j["foot"][0], j["foot"][2]
        p = j["wri"] if n[0] == "f" else j["hock"]
        bands.append(ab(f"{n}_band", [x, p[1]+.01, p[2]], [.115, .10, .125], K, blend=.01))
        bands.append(ab(f"{n}_sock", [x, .14, z-.035], [.105, .10, .11], K, blend=.008))
    haunch = patches("zebra", b.coat, [box(f"s{i}", [0, y, -.62], [1.0, .040, .52-.02*i], W, rotate=[-10+3*i, 0, 0], round=1) for i, y in enumerate((1.14, 1.02, .91, .80))],
                     W, .008, blend=0, only=("hl_thigh", "hr_thigh", "hl_ham", "hr_ham", *TRUNK))
    haunch2 = patches("zebraleg", b.coat, [box(f"g{i}", [0, y, -.5], [1.0, .045, 1.0], K, round=1) for i, y in enumerate((.74, .62))], K, .007, blend=0, only=("hl_gaskin", "hr_gaskin"))
    front_ = patches("zebrafront", b.coat, [box(f"f{i}", [0, y, .55], [1.0, .045, .6], K, round=1) for i, y in enumerate((.82, .70))], K, .007, blend=0, only=("fl_forearm", "fr_forearm"))
    mane = [spl("mane", [(0, 1.99, .90, .035), (0, 1.76, .74, .045), (0, 1.55, .50, .030)], D, .03)]
    tail = [spl("tail", [(0, 1.26, -.68, .042), (0, 1.08, -.78, .028), (0, .86, -.79, .024)], C, .02), spl("switch", [(0, .92, -.79, .035), (0, .74, -.80, .055), (0, .58, -.78, .010)], K, .012)]
    return done("Okapi standing: chestnut forest giraffe with a sloping back, long neck, huge ears, pale face with a dark muzzle, short horn stubs, zebra stripes on the haunches and white stockings with black bands.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], *h_cones, haunch, haunch2, front_, *bands, *mane, *tail], P(0, .17, .28), .24, eyes=hd["eyes"], horn=b.horn, thick=.055, g=.9, setting=("forest",))


# ====================================================================== sea lion
@piece("sea_lion")
def sea_lion():
    # 1.9 m long, head 1.15 m up: chest raised on long front flippers, hind body along the ground
    C, D, LT, K = "#8a735e", "#5a4a42", "#b29a7a", "#3a302c"
    core = [spl("barrel", [(0, .56, .30, .29), (0, .38, -.02, .30), (0, .27, -.40, .235), (0, .17, -.72, .15), (0, .11, -.94, .085)], C, 0), ab("chest", [0, .54, .28], [.56, .68, .54], C, blend=.14)]
    neck = [spl("neck", [(0, .60, .28, .27), (0, .84, .42, .17), (0, 1.04, .49, .115)], C, .12)]
    fl = [spl("arm", [(.17, .50, .28, .15), (.31, .29, .38, .085), (.40, .09, .44, .058)], C, .07, **MX),
          muscle("flip", (.37, .065, .38), (.86, .030, .60), .085, .23, D, .04, out=(0, 1, 0), long=1.25, mirror="x"),
          muscle("wrist", (.33, .18, .39), (.48, .05, .45), .11, .19, D, .06, out=(1, 0, .3), long=1.4, mirror="x"),
          muscle("hind", (.05, .09, -.90), (.30, .035, -1.20), .065, .19, D, .035, out=(0, 1, 0), long=1.3, mirror="x")]
    for i, dx in enumerate((-.055, 0, .055)):
        fl.append(spl(f"toe{i}", [(.20+dx*.4, .050, -1.09, .026), (.30+dx*1.5, .026, -1.25-(.02 if i == 1 else 0), .022)], D, .014, **MX))
    h = Head(C)
    h.mass(spl("topline", [(0, .05, .14, .24), (0, .07, .40, .235), (0, -.04, .66, .15), (0, -.07, .83, .12)], C), ab("cheek", [.10, -.10, .32], [.24, .32, .44], C, blend=.08, **MX),
           spl("jaw", [(0, -.18, .30, .15), (0, -.20, .68, .08)], C, .07), ab("pad", [.085, -.11, .84], [.20, .17, .22], LT, blend=.03, **MX))
    h.coat.append(ab("nose", [0, -.035, .945], [.16, .10, .09], K, blend=.015))
    h.nostril((.035, -.035, .99), 25, (.030, .045), 25, c="#100c0c")
    h.line("mouth", [(.88, -.21), (.74, -.22), (.58, -.19)], .013, K, deep=.012)
    h.eye((.15, .07, .48), 46, .075, .062, 4, sink=.08, iris="#1a0c06", el=6)
    h.ear((.22, .03, .14), (-60, 20, -55), .17, .08, c=D, inner="#3a2c26")
    for i, (y, z, dy) in enumerate(((-.08, .90, -.04), (-.12, .89, -.10), (-.15, .85, -.16))):
        h.coat.append(spl(f"whisk{i}", [(.11, y, z, .012), (.27, y+dy*.3, z+.01, .010), (.38, y+dy, z-.07, .009)], "#e8dcc4", .004, **MX))
    hd, P = put(h, (0, 1.10, .43), -6, .34)
    pale = patches("pale", core+neck, [patch("front", (0, .60, .62), (.42, .76, .36), rotate=[20, 0, 0])], "#a88c68", .008, blend=.1)
    back = patches("hindpart", core, [patch("b", (0, .20, -.85), (.60, .44, .76))], D, .010, blend=.1)
    return done("Sea lion propped up on its long front flippers with the chest and head raised: sleek brown-grey body, small ear flaps, whiskers, dark flippers and hind flippers spread behind.",
                core[:1], [*core, *neck, *fl, *hd["coat"], pale, back], P(0, .2, .35), .17, eyes=hd["eyes"], mat="skin", name="Skin", thick=.06, g=.85, setting=("harbour",))


run(__file__)
