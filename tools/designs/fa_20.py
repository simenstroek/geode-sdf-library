"""FA20: dragon skull, beast skeleton, skull on a stand, armour stand, heraldic banner, tattered pennant.
Usage: python tools/designs/fa_20.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from fantasy_kit import BONE, EARTH, OAK, OAK_L, OAK_D, IRON, IRON_L, BRASS, PEWTER, CANVAS, VELVET, LEATHER, LEATHER_D, STONE, STONE_D, ROPE

SOCKET, HORN, TOOTH = "#6e6249", "#b9a883", "#e6dcc0"


def R(v): return [round(x, 4) for x in v]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "round": k.pop("round", 0), "blend": k.pop("blend", 0), **k}
def fang(n, at, r, h, c=TOOTH, down=True, **k):
    """Pointed cone tooth, its base centred on `at`, pointing down (or up)."""
    prof = [[0, -h/2], [r*.55, -h*.18], [r, h/2]] if down else [[r, -h/2], [r*.55, h*.18], [0, h/2]]
    return lathe(n, R([at[0], at[1]-h/2 if down else at[1]+h/2, at[2]]), [R(p) for p in prof], c, **k)


# ---------------------------------------------------------------- drake skull (dragon skull and the beast's head)
def drake(s, big=True):
    """A horned drake skull, snout to +z, jaw resting on y = 0, mirrored about x = 0. s = scale (1: 1.9 m long)."""
    P = lambda *p: [v*s for v in p]
    def sp(n, pts, c=BONE, blend=.05, **k): return spl(n, [[v*s for v in p] for p in pts], c, blend*s, **k)
    def hole(n, at, size, **k): return ball(n, P(*at), P(*size), SOCKET, mode="sub", blend=.015*s, mirror="x", **k)
    def horn(n, pts, rings):
        kids = [sp("horn", pts, HORN, 0)]
        for i, t in enumerate(rings):       # a short fat disc across the horn: grooves where its faces cross it
            j = int(t); f = t-j; a, b = pts[j], pts[j+1]
            p = [a[q]+(b[q]-a[q])*f for q in range(4)]; d = [b[q]-a[q] for q in range(3)]; l = math.hypot(*d); d = [x/l for x in d]
            kids.append(rod(f"ring{i}", [(p[q]-d[q]*.022)*s for q in range(3)], [(p[q]+d[q]*.022)*s for q in range(3)], (p[3]+.04)*s, SOCKET, mode="seam", blend=.014*s))
        return grp(n, kids, mirror="x")
    upper = [
        ball("cranium", P(0, .55, -.32), P(.52, .40, .54), BONE),
        sp("snout", [(0, .52, -.26, .17), (0, .45, .15, .135), (0, .40, .52, .105), (0, .385, .78, .085)], blend=.08),
        sp("maxilla", [(.17, .41, -.12, .085), (.145, .37, .22, .075), (.095, .345, .55, .062), (.045, .345, .82, .052)], mirror="x", blend=.05),
        sp("brow", [(.07, .62, .10, .045), (.21, .73, -.10, .072), (.27, .70, -.33, .062), (.22, .64, -.48, .045)], mirror="x", blend=.045),
        ball("nose_boss", P(0, .485, .66), P(.19, .11, .22), BONE, blend=.05*s),
        hole("eye", (.24, .575, -.12), (.25, .19, .23)),
        hole("temple", (.25, .55, -.38), (.20, .14, .14)),
        hole("window", (.165, .455, .17), (.17, .095, .22)),
        hole("pit", (.12, .425, .40), (.11, .065, .12)),
        hole("nostril", (.085, .505, .68), (.10, .085, .15)),
        ball("palate", P(0, .25, .25), P(.19, .10, .95), SOCKET, mode="sub", blend=.02*s),
        # cheek arch: a separate strut with a real opening above it
        sp("cheek", [(.16, .39, .04, .052), (.29, .40, -.17, .040), (.31, .45, -.33, .045), (.21, .52, -.46, .06)], mirror="x", blend=.03),
        sp("quadrate", [(.21, .50, -.45, .07), (.25, .36, -.44, .055), (.25, .29, -.41, .06)], mirror="x", blend=.035),
        sp("crest", [(0, .70, -.18, .04), (0, .80, -.30, .012)], blend=.025),
        sp("crest2", [(0, .71, -.34, .045), (0, .83, -.50, .011)], blend=.025),
        sp("crest3", [(0, .57, .12, .035), (0, .65, .06, .011)], blend=.02),
        sp("cheek_spine", [(.29, .42, -.30, .040), (.37, .34, -.45, .024), (.43, .33, -.58, .01)], mirror="x", blend=.02),
    ]
    jaw = [
        sp("jaw", [(.25, .30, -.41, .055), (.245, .11, -.29, .09), (.19, .085, .12, .068), (.115, .07, .50, .066), (.035, .068, .74, .063)], mirror="x", blend=.04),
        sp("jaw_blade", [(.23, .19, -.30, .055), (.19, .14, .02, .045), (.14, .10, .28, .03)], mirror="x", blend=.05),
        ball("chin", P(0, .07, .74), P(.14, .12, .14), BONE, blend=.05*s),
        hole("jaw_hole", (.23, .135, -.17), (.20, .07, .14)),
        hole("jaw_hole2", (.19, .10, .07), (.14, .045, .08)),
        sp("jaw_spine", [(.25, .11, -.33, .048), (.31, .11, -.47, .022), (.35, .14, -.57, .01)], mirror="x", blend=.02),
    ]
    teeth = []
    for i, (z, x, y, h, r) in enumerate([(.05, .20, .335, .075, .022), (.15, .19, .325, .095, .026), (.26, .172, .320, .075, .022), (.37, .152, .315, .105, .028),
                                         (.48, .128, .305, .085, .025), (.59, .110, .305, .11, .028), (.70, .085, .310, .09, .025), (.80, .062, .315, .13, .030), (.845, .022, .315, .08, .022)]):
        teeth.append(fang(f"up{i}", P(x, y, z), r*s, h*s, mirror="x"))
    for i, (z, x, y, h, r) in enumerate([(.10, .185, .135, .09, .024), (.21, .165, .125, .075, .021), (.32, .147, .12, .10, .026), (.43, .125, .118, .075, .022),
                                         (.535, .105, .115, .095, .025), (.645, .083, .11, .08, .022), (.745, .052, .11, .12, .028)]):
        teeth.append(fang(f"low{i}", P(x, y, z), r*s, h*s, down=False, mirror="x"))
    horns = []
    if big:
        horns = [horn("main_horn", [(.13, .67, -.36, .085), (.23, .87, -.58, .062), (.30, 1.02, -.82, .036), (.32, 1.19, -.96, .01)], [.55, .85, 1.2, 1.55]),
                 horn("low_horn", [(.22, .55, -.47, .062), (.36, .58, -.68, .037), (.46, .68, -.88, .01)], [.5, .85])]
    else:
        horns = [horn("horn", [(.13, .67, -.36, .075), (.22, .80, -.54, .045), (.28, .90, -.74, .016)], [])]
    if not big:                          # the small head: every other tooth, no minor hollows and spines
        teeth = teeth[::2]
        upper = [x for x in upper if x["name"] not in ("temple", "pit", "crest3", "crest2", "palate")]
        jaw = [x for x in jaw if x["name"] not in ("jaw_hole2", "jaw_spine")]
    return upper + jaw + teeth + horns


def dragon_skull():
    return "Mass: cranium, snout and brow blended into one; cheek arch and jaw as separate struts. Cut: eyes, temple, side windows, nostrils, palate. Mirror x. Seam rings on horns.", [
        L("Bone", [grp("skull", drake(1.0))], .75)]


# ---------------------------------------------------------------- beast skeleton
def skeleton_beast():
    rnd = random.Random(7)
    # spine path (z, y): neck from the skull, high over the chest, tail into the earth
    path = [(.86, .38), (.68, .54), (.45, .68), (.20, .80), (-.20, .83), (-.60, .72), (-.95, .52), (-1.25, .30), (-1.55, .15)]
    def yat(z):
        for (z0, y0), (z1, y1) in zip(path, path[1:]):
            if z1 <= z <= z0: return y1+(y0-y1)*(z-z1)/(z0-z1)
        return path[0][1] if z > path[0][0] else path[-1][1]
    bone = [spl("cord", [(0, y, z, .045 if z > -1 else .025) for z, y in path], BONE)]
    z = .82; i = 0
    while z > -1.52:
        k = 1.0 if -.9 < z < .7 else max(.45, 1-(abs(z+.1)-.8)*.65); y = yat(z); slope = (yat(z-.05)-yat(z+.05))/.1
        tilt = -math.degrees(math.atan(slope))  # +x rotation tips +z down
        j = rnd.uniform(.85, 1.15)
        bone.append(grp(f"vert{i}", [
            cyl("body", [0, 0, 0], .066*k, .082*k, BONE, axis="z", round=.35),
            rod("spine", (0, .03*k, 0), (0, .20*k*j, -.055*k), .021*k, BONE, round=1, blend=.02),
            ball("spine_tip", [0, round(.205*k*j, 3), round(-.056*k, 3)], [.040*k, .05*k, .062*k], BONE, blend=.012),
            rod("wing", (.02*k, 0, 0), (.135*k, .025*k*j, -.02), .018*k, BONE, round=1, blend=.015, mirror="x"),
        ], at=[0, round(y, 3), round(z, 3)], rotate=[round(tilt, 1), 0, rnd.choice([-5, -2, 0, 3, 6])]))
        z -= .148*max(k, .66); i += 1
    for i, (z, w, drop) in enumerate([(.56, .34, .0), (.37, .44, .0), (.18, .52, 0), (-.02, .56, 0), (-.22, .55, 0), (-.42, .50, 0), (-.62, .43, 0), (-.80, .33, 0)]):
        y = yat(z); e = rnd.uniform(-.02, .02)
        pts = [(.04, y-.01, z, .032), (w*.80, y*.80, z-.05, .029), (w, y*.42, z-.10+e, .024), (w*.70, .06, z-.14+e, .017)]
        if i == 6: pts = pts[:3]     # one broken short
        bone.append(spl(f"rib{i}", pts, BONE, mirror="x"))
    head = grp("skull", drake(.62, big=False), at=[0, .06, 1.22], rotate=[0, -10, 0])
    bone.append(head)
    for n, a, b in [("femur", (.55, .12, -.55), (.80, .13, -1.02)), ("shin", (-.62, .12, .62), (-.75, .12, .12))]:
        bone += [grp(n, [rod("shaft", a, b, .033, BONE), ball("k1", list(a), [.13, .09, .11], BONE, blend=.04), ball("k2", list(b), [.10, .09, .13], BONE, blend=.04)])]
    ground = [ball("mound", [0, 0, -.25], [1.55, .26, 2.95], EARTH), ball("head_mound", [-.05, 0, 1.18], [1.15, .18, 1.15], EARTH, blend=.12),
              ball("lobe", [.45, 0, -.75], [.95, .22, 1.2], EARTH, blend=.12), ball("lobe2", [-.45, 0, .1], [1.0, .2, 1.3], EARTH, blend=.12),
              ball("tail_lobe", [.05, 0, -1.55], [.8, .16, .7], EARTH, blend=.1),
              box("floor", [0, -.5, 0], [6, 1.0, 6], EARTH, mode="sub")]
    stones = []
    for i, (x, z, d) in enumerate([(.68, .42, .17), (.56, 1.05, .10), (-.66, -.55, .15), (.45, -1.35, .12), (-.50, 1.0, .13), (.74, -.2, .09)]):
        y = .03 + .05*max(0, 1-abs(x))
        stones.append(grp(f"stone{i}", [box("s", [0, 0, 0], [d, d*.6, d*.8], STONE_D, round=.25),
                                        box("cut", [d*.55, d*.35, 0], [d*.6, d*.6, d*2], STONE_D, mode="sub", rotate=[0, 0, 40])], at=[x, y+.02, z], rotate=[rnd.uniform(-12, 12), rnd.uniform(0, 90), 0]))
    return "Mass: low earth mound. Repeats: vertebrae and rib pairs, each a little different. Mirror x for ribs and skull. Added: two leg bones, stones.", [
        L("Bone", bone, .75), L("Ground", ground, .95), L("Stone", stones, .85)]


# ---------------------------------------------------------------- human skull on a footed board
def skull_stand():
    top = .098                                           # board top
    wood = [box("board", [0, .078, 0], [.30, .04, .30], OAK, round=.12),
            box("foot", [.112, .031, .112], [.048, .062, .048], OAK_D, round=.1, mirror="xz"),
            box("grain", [.052, top, 0], [.003, .007, .32], OAK_D, mode="sub", mirror="x"),
            box("moulding", [0, .078, .152], [.33, .007, .012], OAK_D, mode="sub", mirror="z"),
            box("moulding_side", [.152, .078, 0], [.012, .007, .33], OAK_D, mode="sub", mirror="x"),
            box("chip", [.15, top, .15], [.03, .03, .03], OAK_L, mode="sub", rotate=[35, 45, 0])]
    y = top                                              # the teeth and skull base rest here
    def b(n, at, size, blend=.012, c=BONE, **k): return ball(n, [at[0], at[1]+y, at[2]], size, c, blend=blend, **k)
    def sp(n, pts, blend=.008, **k): return spl(n, [(p[0], p[1]+y, p[2], p[3]) for p in pts], BONE, blend, **k)
    def cut(n, at, size, blend=.006, **k): return b(n, at, size, blend, SOCKET, mode="sub", **k)
    bone = [b("cranium", (0, .122, -.025), [.152, .140, .178], 0),
            b("forehead", (0, .128, .022), [.132, .11, .10], .02),
            b("occiput", (0, .10, -.06), [.12, .10, .10], .02),
            b("face", (0, .070, .045), [.098, .10, .078], .018),
            b("maxilla", (0, .040, .052), [.084, .052, .072], .012),
            b("base", (0, .045, -.035), [.075, .09, .08], .02),
            sp("brow", [(.004, .112, .072, .011), (.033, .121, .070, .012), (.062, .110, .048, .010)], mirror="x"),
            sp("cheekbone", [(.043, .068, .064, .015), (.062, .066, .040, .011), (.071, .070, .004, .010), (.065, .074, -.030, .012)], mirror="x"),
            cut("temple", (.106, .100, .012), [.066, .085, .095], .03, mirror="x"),
            cut("under_arch", (.050, .045, -.002), [.034, .050, .056], .008, mirror="x"),
            cut("eye", (.031, .090, .080), [.043, .040, .070], .006, mirror="x"),
            cut("nose", (.0065, .058, .092), [.015, .032, .040], .004, mirror="x", ),
            cut("nose_tip", (0, .066, .090), [.011, .026, .034], .004)]
    for i, (x, z, r, h) in enumerate([(.0055, .0850, .0056, .023), (.0165, .0825, .0054, .023), (.0262, .0760, .0056, .025), (.0340, .0660, .0058, .022), (.0385, .0545, .0060, .020), (.0405, .0420, .0062, .019)]):
        bone.append(lathe(f"tooth{i}", [x, y+h/2, z], R4([[r*.45, -h/2], [r, -h*.1], [r*.9, h/2]]), TOOTH, mirror="x"))
    bone += [b("gum", (0, .030, .052), [.090, .024, .070], .006),
             cyl("suture", [0, y+.16, -.055], .12, .03, SOCKET, axis="z", mode="seam", blend=.0022),
             box("suture_mid", [0, y+.19, -.07], [.0012, .06, .09], SOCKET, mode="seam", blend=.0022)]
    return "Mass: cranium, face and cheek arches blended into one skull. Cut: sockets, nose, temple hollows, suture seams. Repeats: teeth, feet. Mirror x.", [
        L("Bone", [grp("skull", bone, rotate=[0, 14, 0])], .7), L("Wood", wood, .7)]


def R4(p): return [R(q) for q in p]


# ---------------------------------------------------------------- armour stand
def armour_stand():
    STEEL, DARK = "#8d949b", "#2c2f33"
    wood = [box("foot_x", [0, .045, 0], [.72, .09, .12], OAK, round=.1), box("foot_z", [0, .046, 0], [.12, .09, .66], OAK_D, round=.1),
            box("foot_bevel", [.37, .10, 0], [.07, .07, .2], OAK_L, mode="sub", rotate=[0, 0, 45], mirror="x"),
            box("post", [0, .60, -.01], [.10, 1.08, .09], OAK, round=.08),
            box("brace", [.11, .17, -.01], [.055, .26, .07], OAK_D, rotate=[0, 0, 40], mirror="x"),
            box("yoke", [0, 1.42, -.04], [.46, .07, .07], OAK, round=.1),
            rod("shield_arm", (0, .82, -.03), (-.50, .72, .02), .028, OAK_D), rod("shield_prop", (0, .28, -.0), (-.48, .33, .03), .025, OAK_D)]
    def shell(n, y0, h, w, d, c=STEEL, lip=True):
        k = [cyl("o", [0, y0+h/2, 0], .5, h, c, round=0), cyl("i", [0, y0+h/2, 0], .5, h+.1, DARK, mode="sub")]
        k[0]["size"] = [w, h, d]; k[1]["size"] = [w-.05, h+.1, d-.05]
        if lip:
            rim = [cyl("o", [0, y0+.009, 0], .5, .018, IRON_L, round=.4), cyl("i", [0, y0+.009, 0], .5, .2, DARK, mode="sub")]
            rim[0]["size"] = [w+.016, .018, d+.016]; rim[1]["size"] = [w-.05, .2, d-.05]
            k.append(grp("rim", rim))
        return grp(n, k)
    tass = [shell("tasset0", .77, .11, .48, .35), shell("tasset1", .855, .10, .445, .325), shell("tasset2", .93, .10, .41, .30),
            shell("waist", 1.00, .09, .365, .27, lip=False),
            box("split", [0, .76, .2], [.03, .2, .2], DARK, mode="sub")]
    torso = grp("cuirass", [
        ball("chest", [0, 1.30, .005], [.44, .46, .30], STEEL),
        ball("belly", [0, 1.14, .01], [.34, .34, .25], STEEL, blend=.06),
        ball("keel", [0, 1.24, .055], [.05, .38, .21], STEEL, blend=.05),
        box("clip", [0, 1.265, 0], [.6, .41, .5], STEEL, mode="intersect", round=.04),
        cyl("armhole", [.245, 1.40, 0], .095, .16, DARK, axis="x", mode="sub", mirror="x"),
        cyl("neck", [0, 1.49, .02], .085, .12, DARK, mode="sub"),
        box("join", [.19, 1.2, 0], [.006, .5, .5], DARK, mode="seam", blend=.009, mirror="x")])
    belt = grp("belt", [cyl("o", [0, 1.07, 0], .5, .055, LEATHER, round=.2), cyl("i", [0, 1.07, 0], .5, .2, DARK, mode="sub")])
    belt["children"][0]["size"] = [.385, .055, .29]; belt["children"][1]["size"] = [.31, .2, .22]
    buckle = [box("buckle", [0, 1.07, .147], [.07, .065, .016], BRASS, round=.3), box("buckle_hole", [0, 1.07, .155], [.035, .032, .02], LEATHER_D, mode="sub")]
    collar = [cyl("gorget", [0, 1.485, .005], .10, .06, STEEL, round=.3), cyl("gorget_rim", [0, 1.465, .005], .112, .018, IRON_L, round=.5)]
    helm = grp("helm", [
        cyl("skull", [0, 1.625, .005], .115, .20, STEEL, round=.12),
        ball("dome", [0, 1.715, .005], [.23, .19, .23], STEEL, blend=.01),
        ball("face", [0, 1.595, .055], [.19, .17, .17], STEEL, blend=.015),
        box("slit", [.052, 1.665, .13], [.078, .018, .10], DARK, mode="sub", mirror="x"),
        grp("breaths", [box("b", [0, 0, 0], [.012, .055, .09], DARK)], at=[0, 1.575, .14], repeat=lin(nx=4, sx=.03), mode="sub"),
        box("comb", [0, 1.775, -.005], [.018, .075, .17], IRON_L, round=.9, blend=.008),
        cyl("brow_o", [0, 1.695, .005], .123, .022, IRON_L, round=.4),
        box("nasal", [0, 1.62, .128], [.022, .12, .03], IRON_L, round=.4, blend=.004),
        ball("rivet", [.118, 1.66, .03], .022, BRASS, mirror="x")])
    arm = [grp("pauldron", [
        ball("cap", [.255, 1.425, 0], [.21, .19, .24], STEEL), box("cap_cut", [.255, 1.335, 0], [.4, .10, .4], DARK, mode="sub"),
        grp("lame1", [ball("o", [.29, 1.375, 0], [.19, .17, .215], STEEL), box("k", [.29, 1.29, 0], [.4, .10, .4], DARK, mode="sub")]),
        grp("lame2", [ball("o", [.315, 1.33, 0], [.165, .15, .19], STEEL), box("k", [.315, 1.245, 0], [.4, .10, .4], DARK, mode="sub")]),
        cyl("rim", [.255, 1.388, 0], .098, .012, IRON_L, round=.5),
        ball("stud", [.255, 1.42, .118], .026, BRASS)], mirror="x"),
        grp("arm", [rod("upper", (.30, 1.34, 0), (.355, 1.13, 0), .055, STEEL, round=.3),
                    ball("cop", [.358, 1.115, 0], [.135, .12, .135], IRON_L), cyl("cop_boss", [.425, 1.115, 0], .045, .03, STEEL, axis="x", round=.6),
                    rod("vambrace", (.36, 1.11, .005), (.405, .90, .04), .052, STEEL, round=.2),
                    rod("cuff", (.400, .925, .035), (.415, .865, .047), .062, IRON_L, round=.2),
                    box("hand", [.422, .825, .055], [.062, .095, .085], STEEL, round=.5, rotate=[-10, 0, 12]),
                    grp("fingers", [box("gap", [0, 0, 0], [.09, .06, .005], DARK)], at=[.43, .79, .06], repeat=lin(nz=3, sz=.022), mode="sub")], mirror="x")]
    rivets = [ball("waist_rivet", [.11, 1.045, .128], .022, BRASS, mirror="x"), ball("chest_rivet", [.085, 1.40, .140], .024, BRASS, mirror="x"),
              ball("tasset_rivet", [.12, .815, .170], .022, BRASS, mirror="x"), ball("tasset_rivet2", [.11, .90, .156], .022, BRASS, mirror="x")]
    # kite shield beside the stand, tip on the ground
    def kite(n, grow, depth, c, z=0):
        return grp(n, [cyl("a", [-.34, .66, z], .60+grow, depth, c, axis="z"), cyl("b", [.34, .66, z], .60+grow, depth, c, axis="z", mode="intersect"),
                       box("top", [0, .47, z], [1.2, .94+2*grow, depth+.02], c, mode="intersect"),
                       cyl("crown", [0, .26, z], .70+grow, depth+.02, c, axis="z", mode="intersect")])
    sh_wood = [kite("board", 0, .045, OAK_L), box("plank", [.085, .55, .024], [.008, 1.0, .012], OAK_D, mode="sub", mirror="x")]
    sh_iron = [grp("rim", [kite("o", .012, .06, IRON_L), kite("i", -.034, .2, IRON_L) | {"mode": "sub"}]),
               grp("cross", [box("v", [0, .56, .026], [.05, .74, .016], IRON_L), box("h", [0, .66, .026], [.46, .05, .016], IRON_L)]),
               ball("boss", [0, .66, .032], [.14, .14, .09], PEWTER), cyl("boss_ring", [0, .66, .03], .085, .016, IRON, axis="z"),
               grp("nails", [ball("n", [0, 0, 0], .022, BRASS)], at=[0, .66, .036], repeat=rad(4, .17, "z"))]
    place = dict(at=[-.50, -.154, .075], rotate=[0, -8, 0])
    return "Mass: cross foot and post; cuirass and helm blended; tassets and pauldrons as overlapping shells with rims and rivets. Cut: slits, arm and neck holes. Mirror x for arms. Kite shield on two arms of the post.", [
        L("Wood", wood + [grp("shield_wood", sh_wood, **place)], .7),
        L("Metal", [grp("tassets", tass), torso, *collar, helm, *arm, *rivets, *buckle, grp("shield_iron", sh_iron, **place)], .4, .8),
        L("Leather", [belt, cyl("padding", [0, 1.22, -.01], .075, .46, LEATHER_D), rod("sleeve", (.19, 1.40, -.02), (.30, 1.34, 0), .04, LEATHER_D, mirror="x")], .85)]


# ---------------------------------------------------------------- cloth
def wave(x0, x1, y0, y1, A, c, t, col, front=0.0, back=0.0, span=None):
    """A sheet in the xy plane waving in z (vertical folds): tangent arcs of half chord c, sagitta A, thickness t."""
    Rr = (c*c+A*A)/(2*A); n = math.ceil((x1-x0)/(2*c)); out = []
    for i in range(n):
        x = x0+(2*i+1)*c
        if span and (x+c < span[0] or x-c > span[1]): continue      # only the folds the outline reaches
        sg = 1 if i % 2 == 0 else -1; zc = -sg*(Rr-A)
        ro = Rr+t/2+(front if sg > 0 else back); ri = Rr-t/2-(back if sg > 0 else front)
        out.append(grp(f"fold{i}", [cyl("o", [x, (y0+y1)/2, zc], round(ro, 4), y1-y0, col), cyl("i", [x, (y0+y1)/2, zc], round(ri, 4), y1-y0+.1, col, mode="sub"),
                                    box("half", [x, (y0+y1)/2, sg*(.1-t/2-.012)], [2*c+.001, y1-y0+.1, .2], col, mode="intersect")]))
    return out


def poly(n, pts, col, **k):
    """Convex polygon (counter-clockwise, seen from +z) as a prism along z."""
    if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1])) < 0: pts = pts[::-1]
    kids = []
    for i, (p, q) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy); nx, ny = -dy/l, dx/l; S_ = 1.6
        kids.append(box(f"edge{i}", R([(p[0]+q[0])/2+nx*S_/2, (p[1]+q[1])/2+ny*S_/2, 0]), [S_, S_, 1], col, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 2)], **({"mode": "intersect"} if i else {})))
    return grp(n, kids, **k)


def clip_wave(n, w, col, shapes, raise_=0.0, span=None, **k):
    """The wave sheet `w` (dict of wave args), `raise_` proud of the cloth on the front, cut to the union of `shapes`."""
    return grp(n, [grp("sheet", wave(col=col, front=raise_, span=span, **w)), grp("outline", shapes, mode="intersect")], **k)


def banner_heraldic():
    RED, BLUE, GOLD, CREAM = VELVET, "#2f4a6e", "#c9a44a", "#d5c49c"
    w = dict(x0=-.405, x1=.405, y0=.40, y1=2.06, A=.026, c=.135, t=.026)
    def part(n, col, shapes, raise_, span=None): return clip_wave(n, w, col, shapes, raise_, span)
    hem = [poly("body", [(-.37, .78), (.37, .78), (.37, 2.04), (-.37, 2.04)], CREAM),
           poly("tail_l", [(-.37, .80), (-.27, .50), (-.13, .80)], CREAM), poly("tail_ml", [(-.17, .80), (-.07, .64), (.02, .80)], CREAM),
           poly("tail_mr", [(-.01, .80), (.12, .57), (.20, .80)], CREAM), poly("tail_r", [(.17, .80), (.33, .44), (.37, .80)], CREAM)]
    cloth = [part("sheet", CREAM, hem, 0)]
    cloth[0]["children"].append(grp("holes", [poly("h1", [(-.27, .96), (-.22, .90), (-.19, 1.02), (-.24, 1.06)], CREAM), poly("h2", [(.22, .86), (.26, .82), (.28, .93)], CREAM)], mode="sub"))
    # red swags at the top corners, a red hem line
    cloth.append(part("swags", RED, [poly("swag_l", [(-.37, 1.55), (-.33, 1.72), (-.17, 2.04), (-.37, 2.04)], RED), poly("swag_r", [(.37, 1.55), (.37, 2.04), (.17, 2.04), (.33, 1.72)], RED),
                                     poly("top_band", [(-.37, 1.97), (.37, 1.97), (.37, 2.04), (-.37, 2.04)], RED)], .006))
    # quartered shield: brass field edge, four quarters, towers and suns
    def shield(n, hw, top, mid, tip, col): return [poly(n, [(0, tip), (hw*.62, tip+.10), (hw, mid), (hw, top), (-hw, top), (-hw, mid), (-hw*.62, tip+.10)], col)]
    cy, cx = 1.36, 0
    cloth.append(part("shield_rim", GOLD, shield("rim", .265, 1.68, 1.28, .965, GOLD), .007, (-.265, .265)))
    low = [(.008, 1.0), (.147, 1.10), (.237, 1.29), (.237, 1.346), (.008, 1.346)]
    tl, tr = [(-.237, 1.362), (-.008, 1.362), (-.008, 1.652), (-.237, 1.652)], [(.008, 1.362), (.237, 1.362), (.237, 1.652), (.008, 1.652)]
    cloth += [part("blue", BLUE, [poly("q1", tl, BLUE), poly("q4", low, BLUE)], .011, (-.237, .237)),
              part("red", RED, [poly("q2", tr, RED), poly("q3", [(-x, y) for x, y in low[::-1]], RED)], .011, (-.237, .237))]
    def tower(n, x, y):
        p = lambda m, x0, x1, y0, y1: poly(n+m, [(x+x0, y+y0), (x+x1, y+y0), (x+x1, y+y1), (x+x0, y+y1)], GOLD)
        return [p("shaft", -.046, .046, -.11, .06), p("head", -.07, .07, .045, .075), p("m1", -.07, -.038, .07, .11), p("m2", -.016, .016, .07, .11), p("m3", .038, .07, .07, .11)]
    def sun(n, x, y):
        rays = []
        for i in range(6):
            a = math.radians(i*60+30); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0])
            rays.append(poly(f"{n}ray{i}", [(x+u[0]*.045+v[0]*-.03, y+u[1]*.045+v[1]*-.03), (x+u[0]*.108, y+u[1]*.108), (x+u[0]*.045+v[0]*.03, y+u[1]*.045+v[1]*.03)], GOLD))
        return [cyl(n+"disc", [x, y, 0], .058, 1, GOLD, axis="z"), *rays]
    charges = tower("tower1", -.118, 1.515) + sun("sun1", .118, 1.515) + sun("sun2", -.11, 1.225) + tower("tower2", .11, 1.215)
    doors = [box("door1", [-.118, 1.43, 0], [.032, .06, 1.1], GOLD, mode="sub"), box("door2", [.11, 1.13, 0], [.032, .06, 1.1], GOLD, mode="sub")]
    cloth.append(part("charges", GOLD, charges + doors, .017, (-.23, .23)))
    cloth.append(cyl("sleeve", [0, 2.05, -.012], .043, .76, RED, axis="x", round=.25))
    wood = [rod("pole", (0, .02, -.075), (0, 2.42, -.075), .030, OAK, round=.3),
            rod("bar", (-.50, 2.05, -.030), (.50, 2.05, -.030), .023, OAK_D),
            grp("bar_ends", [cyl("collar", [.45, 2.05, -.03], .038, .03, OAK, axis="x", round=.3), lathe("knob", [.515, 2.05, -.03], [[.022, -.035], [.042, -.005], [.02, .022], [0, .045]], OAK, rotate=[0, 0, -90])], mirror="x"),
            lathe("finial", [0, 2.49, -.075], [[.03, -.09], [.05, -.06], [.028, -.035], [.048, -.005], [.02, .025], [.033, .05], [0, .11]], OAK_D),
            lathe("foot", [0, .06, -.075], [[0, -.06], [.028, -.01], [.042, .025], [.030, .06]], OAK_D)]
    iron = [cyl("band", [0, 2.05, -.075], .040, .075, IRON, round=.2), cyl("band2", [0, 2.34, -.075], .038, .03, IRON, round=.3), cyl("shoe", [0, .16, -.075], .037, .035, IRON, round=.3)]
    cords = [rod("cord", (.012, 2.35, -.06), (.43, 2.06, -.03), .011, ROPE, round=1, mirror="x"), cyl("knot", [0, 2.35, -.075], .045, .035, ROPE, round=.8)]
    return "Mass: a waving sheet (tangent arcs, vertical folds) with torn tails. Trim: invented quartered shield (towers and suns) as relief on the same waves. Pole, crossbar, cords.", [
        L("Cloth", cloth + cords, .9), L("Wood", wood, .7), L("Metal", iron, .45, .8)]


def banner_pole():
    STAIN, RED = "#b9a986", "#8c2b25"
    a, b = (-.72, .03), (.55, 1.93)                       # butt and top of the pole (x, y)
    d = (b[0]-a[0], b[1]-a[1]); ln = math.hypot(*d); u = (d[0]/ln, d[1]/ln); ang = -math.degrees(math.atan2(u[0], u[1]))
    P = lambda t, z=0: [a[0]+u[0]*t, a[1]+u[1]*t, z]      # t metres up the pole
    wood = [rod("pole", P(0), P(ln), .028, OAK, round=.6)]
    def along(n, kids, t): return grp(n, kids, at=R(P(t)), rotate=[0, 0, round(ang, 2)])
    iron = [along("butt", [cyl("cap", [0, .05, 0], .040, .10, IRON, round=.35), cyl("r1", [0, .11, 0], .046, .022, IRON_L, round=.5), cyl("r2", [0, .17, 0], .038, .022, IRON_L, round=.5)], 0),
            along("head", [lathe("socket", [0, .05, 0], [[.040, -.07], [.030, .02], [.044, .045], [.018, .07]], IRON),
                           box("quillon", [0, .08, 0], [.19, .032, .034], IRON_L, round=.6),
                           grp("blade", [box("flat", [0, .27, 0], [.105, .36, .024], PEWTER),
                                         box("taper", [.094, .37, 0], [.10, .6, .1], PEWTER, mode="sub", rotate=[0, 0, 14.5], mirror="x"),
                                         box("neck", [.075, .06, 0], [.08, .16, .1], PEWTER, mode="sub", rotate=[0, 0, -28], mirror="x"),
                                         box("ridge", [0, .26, 0], [.022, .30, .036], IRON_L, round=.8)])], ln-.04)]
    # cloth: hangs from the pole, ragged below
    t0, t1 = 1.17, 1.93
    q0, q1 = P(t0)[:2], P(t1)[:2]
    w = dict(x0=-.14, x1=.98, y0=.40, y1=1.75, A=.038, c=.095, t=.024)
    main = poly("main", [q0, (.20, 1.01), (.62, .98), (.71, 1.10), (.57, 1.42), tuple(q1)], STAIN)
    tails = [poly("t1", [(.48, 1.06), (.68, 1.02), (.88, .65), (.92, .70)], STAIN), poly("t1b", [(.55, 1.04), (.72, 1.12), (.87, .90)], STAIN),
             poly("t2", [(.30, 1.06), (.52, 1.02), (.52, .57), (.56, .58)], STAIN), poly("t3", [(.14, 1.09), (.32, 1.03), (.22, .68)], STAIN),
             poly("t4", [(.00, 1.15), (.16, 1.06), (.04, .88)], STAIN)]
    sheet = clip_wave("pennant", w, STAIN, [main, *tails])
    sheet["children"].append(grp("tears", [poly("h1", [(.40, 1.12), (.46, 1.06), (.49, 1.20)], STAIN), poly("h2", [(.55, .98), (.60, .93), (.63, 1.05), (.58, 1.08)], STAIN),
                                           poly("h3", [(.27, .97), (.31, .93), (.33, 1.07)], STAIN)], mode="sub"))
    cloth = [sheet, rod("hem", P(t0-.02), P(t1+.02), .040, "#a9987a", round=.5)]
    ties = [along(f"tie{i}", [cyl("w1", [0, 0, 0], .050, .022, ROPE, round=.8), cyl("w2", [0, .028, 0], .048, .022, ROPE, round=.8)], t) for i, t in enumerate((t0+.02, (t0+t1)/2, t1-.03, 2.07))]
    z = .045
    def rib(n, pts): return spl(n, [(p[0], p[1], z, r) for p, r in pts], RED)
    q = P(2.07)
    ribbon = [rib("ribbon", [(q[:2], .020), ((q[0]+.14, q[1]-.09), .017), ((q[0]+.22, q[1]-.22), .015), ((q[0]+.36, q[1]-.30), .010)]),
              rib("ribbon2", [(q[:2], .018), ((q[0]+.05, q[1]-.13), .016), ((q[0]+.16, q[1]-.24), .013), ((q[0]+.17, q[1]-.38), .010)]),
              rod("ribbon_knot", (q[0], q[1], 0), (q[0], q[1], z), .022, RED, round=1)]
    return "Mass: leaning pole with spear finial. Added: torn waving cloth tied to it (arc folds, ragged outline), rope ties, red ribbon.", [
        L("Wood", wood, .7), L("Metal", iron, .4, .8), L("Cloth", cloth + ties + ribbon, .9)]


TYPES = {"dragon_skull": "nature", "skeleton_beast": "nature", "skull_stand": "decor", "armour_stand": "decor", "banner_heraldic": "decor", "banner_pole": "decor"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/fa20/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "fantasy/props" / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, layers = globals()[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
