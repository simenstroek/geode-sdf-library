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
    top = .07                                            # base top: the teeth and the back of the skull rest here
    wood = [lathe("base", [0, top/2, -.005], [[.118, -.035], [.126, -.022], [.098, -.012], [.090, .004], [.114, .018], [.124, .027], [.116, .035]], OAK),
            grp("flutes", [ball("flute", [0, 0, 0], [.018, .05, .018], OAK_D, mode="sub", blend=.003)], at=[0, top*.42, -.005], repeat=rad(18, .096), mode="sub"),
            cyl("top_groove", [0, top, -.005], .108, .006, OAK_D, mode="seam", blend=.003)]
    y = top
    def b(n, at, size, blend=.012, c=BONE, **k): return ball(n, [at[0], round(at[1]+y, 4), at[2]], size, c, blend=blend, **k)
    def sp(n, pts, blend=.006, c=BONE, **k): return spl(n, [(p[0], p[1]+y, p[2], p[3]) for p in pts], c, blend, **k)
    def cut(n, at, size, blend=.006, **k): return b(n, at, size, blend, SOCKET, mode="sub", **k)
    bone = [b("cranium", (0, .122, -.025), [.150, .140, .178], 0),
            b("forehead", (0, .128, .022), [.128, .11, .10], .02),
            b("occiput", (0, .092, -.062), [.115, .11, .095], .022),
            b("face", (0, .072, .045), [.092, .09, .074], .016),
            b("base", (0, .050, -.035), [.066, .082, .07], .02),
            b("rest", (0, .022, -.052), [.052, .044, .046], .018),
            b("temple", (.094, .084, .006), [.060, .086, .104], .028, BONE, mode="sub", mirror="x"),
            cut("eye", (.030, .092, .078), [.042, .038, .072], .005, mirror="x"),
            cut("eye_outer", (.037, .087, .080), [.032, .034, .064], .006, mirror="x"),
            sp("brow", [(.004, .114, .070, .008), (.032, .121, .069, .0095), (.058, .110, .048, .009)], .012, mirror="x"),
            b("cheek", (.045, .064, .056), [.026, .022, .030], .008, mirror="x"),
            sp("arch", [(.050, .066, .054, .0065), (.066, .067, .022, .0047), (.067, .072, -.012, .0045), (.060, .078, -.040, .0065)], .004, mirror="x"),
            sp("mastoid", [(.048, .062, -.034, .010), (.046, .050, -.032, .005)], .009, mirror="x"),
            b("maxilla", (0, .039, .055), [.066, .044, .052], .012),
            cut("nose", (.0062, .060, .094), [.014, .032, .042], .004, mirror="x"),
            cut("nose_tip", (0, .069, .092), [.010, .024, .036], .004),
            cut("cheek_hollow", (.040, .030, .080), [.026, .030, .036], .012, mirror="x"),
            cut("palate", (0, .014, .046), [.052, .034, .064], .006),
            # the dental arch: a horseshoe of bone the teeth are set in
            sp("alveolar", [(.0, .0205, .0835, .0058), (.018, .0205, .0800, .0058), (.029, .021, .0695, .0058), (.034, .022, .0540, .006), (.035, .027, .0360, .007)], .012, mirror="x")]
    # x, z, yaw, width, depth, crown height (from the base top), kind
    for i, (x, z, yaw, w, d, h, kind) in enumerate([(.0052, .0862, 5, .0098, .0062, .0190, "cut"), (.0140, .0838, 20, .0068, .0058, .0170, "cut"),
                                                    (.0219, .0788, 38, .0074, .0070, .0200, "canine"), (.0286, .0717, 52, .0072, .0080, .0170, "cheek"),
                                                    (.0330, .0636, 68, .0074, .0084, .0164, "cheek"), (.0355, .0533, 82, .0112, .0100, .0158, "molar"), (.0362, .0418, 88, .0108, .0100, .0150, "molar")]):
        low = 0 if kind in ("cut", "canine", "molar") else .0015      # the premolars just clear the wood
        g = .0165                                             # gum line
        if kind == "canine":
            bone.append(lathe(f"tooth{i}", [x, round(y+(g+.001)/2, 4), z], R4([[.0006, -(g+.001)/2], [.0029, -.0042], [.0038, .0022], [.0028, (g+.001)/2]]), TOOTH, mirror="x"))
        else:
            tooth = [box("crown", [0, round(y+low+(g-low)/2, 4), 0], [round(w*.9, 4), round(g-low+.002, 4), d], "#eee6cc", round=.85, mirror=None)]
            tooth[0].pop("mirror")
            if kind == "molar": tooth.append(box("fissure", [0, y, 0], [.0016, .006, d*1.2], SOCKET, mode="sub", blend=.001))
            bone.append(grp(f"tooth{i}", [grp("t", tooth, at=[x, 0, z], rotate=[0, yaw, 0])], mirror="x"))
        a = math.radians(yaw)                                  # the root shows as a low swelling above the gum
        o = .0030; rx, rz = x+math.sin(a)*o, z+math.cos(a)*o
        bone.append(rod(f"root{i}", (rx, y+g+.001, rz), (rx-math.sin(a)*.0022, y+g+(.015 if kind == "canine" else .010), rz-math.cos(a)*.0012), .0022 if w < .009 else .0028, BONE, round=1, blend=.0045, mirror="x"))
    return "Mass: cranium, face and dental arch blended into one skull. Cut: sockets, nose, temple hollows behind the cheek arches, palate. Teeth of four kinds set in the arch with root swellings. Turned, fluted base.", [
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
    RED, CREAM, GOLD = VELVET, "#d5c49c", "#c9a44a"
    c, A, t, x0, y0, y1 = .8/12, .024, .026, -.40, .38, 2.06
    def sheet(col, front=0.0):
        """Six vertical folds: a bulging-forward arc and a bulging-back arc, each repeated three times."""
        Rr = (c*c+A*A)/(2*A); out = []
        for n, sg in (("out", 1), ("in", -1)):
            x = x0+(5 if sg > 0 else 7)*c; zc = -sg*(Rr-A); ym = (y0+y1)/2
            ro = Rr+t/2+(front if sg > 0 else 0); ri = Rr-t/2-(0 if sg > 0 else front)
            out.append(grp(n, [cyl("o", [0, ym, zc], round(ro, 4), y1-y0, col), cyl("i", [0, ym, zc], round(ri, 4), y1-y0+.1, col, mode="sub"),
                               box("half", [0, ym, sg*(.1-t/2-.012)], [2*c+.001, y1-y0+.1, .2], col, mode="intersect")], at=[round(x, 4), 0, 0], repeat=lin(nx=3, sx=round(4*c, 4))))
        return out
    hem = [box("body", [0, 1.40, 0], [.78, 1.28, 1], CREAM),
           poly("tail_l", [(-.39, .80), (-.27, .44), (-.13, .80)], CREAM), poly("tail_m", [(-.13, .80), (0, .40), (.13, .80)], CREAM), poly("tail_r", [(.13, .80), (.27, .44), (.39, .80)], CREAM)]
    cloth = [grp("sheet", [grp("waves", sheet(CREAM)), grp("outline", hem, mode="intersect")])]
    def q(n, x, y, w, h): return box(n, [x, y, 0], [w, h, 1], RED)
    charge = [q("plinth", 0, 1.115, .34, .07), q("shaft", 0, 1.29, .23, .30), q("corbel", 0, 1.455, .31, .06),
              q("merlon_mid", 0, 1.525, .07, .09), grp("merlon_sides", [q("m", .12, 1.525, .07, .09)], mirror="x"),
              box("door", [0, 1.17, 0], [.075, .11, 1.1], RED, mode="sub"), cyl("door_arch", [0, 1.225, 0], .0375, 1.1, RED, axis="z", mode="sub"),
              box("window", [0, 1.36, 0], [.034, .085, 1.1], RED, mode="sub", round=0),
              poly("swag_l", [(-.39, 1.62), (-.34, 1.76), (-.18, 2.04), (-.39, 2.04)], RED), poly("swag_r", [(.39, 1.62), (.39, 2.04), (.18, 2.04), (.34, 1.76)], RED),
              q("top_band", 0, 2.005, .78, .07), q("hem_band", 0, .86, .78, .045)]
    cloth.append(grp("charge", [grp("waves", sheet(RED, .007)), grp("outline", charge, mode="intersect")]))
    cloth.append(cyl("sleeve", [0, 2.05, -.012], .043, .82, RED, axis="x", round=.25))
    wood = [rod("pole", (0, .02, -.075), (0, 2.42, -.075), .030, OAK, round=.3),
            rod("bar", (-.53, 2.05, -.030), (.53, 2.05, -.030), .023, OAK_D),
            grp("bar_ends", [cyl("collar", [.47, 2.05, -.03], .038, .03, OAK, axis="x", round=.3), lathe("knob", [.535, 2.05, -.03], [[.022, -.035], [.042, -.005], [.02, .022], [0, .045]], OAK, rotate=[0, 0, -90])], mirror="x"),
            lathe("finial", [0, 2.49, -.075], [[.03, -.09], [.05, -.06], [.028, -.035], [.048, -.005], [.02, .025], [.033, .05], [0, .11]], OAK_D),
            lathe("foot", [0, .06, -.075], [[0, -.06], [.028, -.01], [.042, .025], [.030, .06]], OAK_D)]
    iron = [cyl("band", [0, 2.05, -.075], .040, .075, IRON, round=.2), cyl("band2", [0, 2.34, -.075], .038, .03, IRON, round=.3), cyl("shoe", [0, .16, -.075], .037, .035, IRON, round=.3)]
    cords = [rod("cord", (.012, 2.35, -.06), (.45, 2.06, -.03), .011, ROPE, round=1, mirror="x"), cyl("knot", [0, 2.35, -.075], .045, .035, ROPE, round=.8)]
    return "Mass: one waving sheet (two arc groups repeated, six vertical folds) with three pointed tails. Trim: one large tower, swags and bands as flat relief on the same waves. Pole, crossbar, cords.", [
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
