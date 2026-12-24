"""SH28: Chinese props: arms, transport, vehicles, containers, decor, toys, garden, games, hardware, religious.
Usage: python tools/designs/sh28.py [type ...]   (writes candidates/cNN.json, reusing the number it made)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, almond, L, hip_roof
from sh26 import M, tags, part, rod, sp, torus, B, sn, cs, P, r4, curl, nspline, up

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "chinese/props/"+p; FUN[t] = fn; return fn
    return f

RED, RED_D, RED_L = "#a93326", "#6d1c15", "#c4442f"
BR, BR_L, BR_D = "#b08d3f", "#cfa954", "#6e5420"
ST, ST_D, ST_L = "#a7adb3", "#6b7076", "#d3d8dc"
BAM, BAM_D, BAM_L = "#b39a55", "#77602e", "#cdb570"
RAT, RAT_D, RAT_L = "#b08347", "#6b4a26", "#c99d5e"
WD, WD_D, WD_L = "#8f5a35", "#5c3822", "#b07a4c"

def flat(n, pts, c, t, z=0):
    """A flat shape of outline width: a spline in the plane z, clipped to thickness t."""
    ys = [p[1] for p in pts]; xs = [p[0] for p in pts]
    return grp(n, [sp(n+"_s", [(p[0], p[1], z, p[2]) for p in pts], c),
                   box("slab", P((min(xs)+max(xs))/2, (min(ys)+max(ys))/2, z), P(max(xs)-min(xs)+.4, max(ys)-min(ys)+.4, t), c, mode="intersect")])
def hoop(n, y, ro, ri, h, c, rd=.4, slots=0, sw=.008, turn=0, slotc=None):
    """A woven strip round the y axis, notched where it dips behind the staves."""
    kids = [cyl("o", [0, 0, 0], ro, h, c, round=rd), cyl("i", [0, 0, 0], ri, h+.1, c, mode="sub")]
    if slots: kids.append(box("dip", [0, 0, 0], [sw, h*1.3, (ro-ri)*.9], slotc or c, mode="sub", repeat=rad(slots, ro)))
    return grp(n, kids, at=P(0, y, 0), rotate=[0, turn, 0])

# ------------------------------------------------------------------ spear
@design("arms/spear_tassel")
def spear_tassel():
    wood = [rod("pole", (0, .03, 0), (0, 1.86, 0), .031, "#c2a35c", .1),
            grp("nodes", [cyl("n", [0, y, 0], .039, .022, BAM_D, round=.4) for y in (.3, .62, .94, 1.26, 1.57)]),
            grp("grooves", [ring("g", y+.017, y+.027, .046, .028, BAM_D) for y in (.3, .62, .94, 1.26, 1.57)], mode="sub")]
    iron = [cyl("butt", [0, .045, 0], .04, .09, ST_D, round=.3), cyl("butt_ring", [0, .1, 0], .044, .02, ST, round=.3),
            lathe("socket", [0, 0, 0], [[.035, 1.80], [.038, 1.84], [.031, 1.96], [.03, 2.0]], ST_D),
            cyl("collar", [0, 1.995, 0], .044, .034, ST, round=.3),
            grp("wing", [sp("w", [(.02, 1.985, 0, .022), (.075, 1.972, 0, .019), (.115, 1.99, 0, .016), (.125, 2.03, 0, .013), (.11, 2.065, 0, .01)], ST, blend=.006)], mirror="x"),
            flat("blade", [(0, 2.0, .018), (0, 2.06, .068), (0, 2.13, .09), (0, 2.22, .066), (0, 2.31, .033), (0, 2.385, .01)], ST_L, .016),
            flat("rib", [(0, 1.99, .024), (0, 2.1, .019), (0, 2.25, .015), (0, 2.35, .01)], ST, .04),
            ]
    prof = [[.125, 1.54], [.135, 1.61], [.118, 1.70], [.082, 1.78], [.052, 1.835], [.036, 1.86]]
    red = [grp("tassel", [lathe("t", [0, 0, 0], prof, RED), cyl("under", [0, 1.50, 0], .095, .2, RED_D, mode="sub"),
                          box("strands", [0, 1.63, 0], [.018, .22, .07], RED_D, mode="sub", repeat=rad(16, .142)),
                          box("strands_hi", [0, 1.55, 0], [.022, .1, .09], RED_D, mode="sub", rotate=[0, 0, 0], repeat=rad(9, .122))]),
           cyl("tie", [0, 1.855, 0], .044, .036, RED_L, round=.4), ring("tie2", 1.882, 1.9, .037, .02, RED_D, round=.3)]
    about = "Mass: a long bamboo pole with ringed nodes. Added: iron butt cap, socket with two hooked wings, a leaf blade with a raised midrib, and a thick red horsehair tassel cut into strands under the head."
    return about, tags("spear", ["qiang", "chinese spear", "tasselled spear", "polearm", "lance"], "held",
                       {"Bamboo": M("bamboo"), "Iron": M("iron"), "Horsehair": M("horsehair")}, setting=["battlefield", "palace"]), [L("Bamboo", wood, .55), L("Iron", iron, .35, 1), L("Horsehair", red, .8)]

# ------------------------------------------------------------------ rattan shield
@design("arms/shield_rattan")
def shield_rattan():
    R, D, cy = .40, .075, .41
    z = lambda r: D*(1-(r/R)**2)
    body = [lathe("back", [0, 0, 0], [[R-.01, -.02], [R-.02, .006], [.30, z(.30)-.012], [.20, z(.2)-.012], [.10, z(.1)-.012], [0, D-.012]], RAT_D, rotate=[90, 0, 0])]
    wov = []
    r = .085; i = 0
    while r < R-.035:
        n = max(10, round(2*math.pi*r/.062))
        wov.append(grp(f"ring{i}", [cyl("o", [0, 0, 0], r+.0145, .03, RAT if i % 2 else RAT_L, axis="z", round=.6), cyl("i", [0, 0, 0], r-.0145, .1, RAT, axis="z", mode="sub"),
                                    box("dip", [0, 0, .02], [.015, .05, .026], RAT_D, mode="sub", repeat=rad(n, r, "z"))], at=P(0, 0, z(r)-.004), rotate=[0, 0, (i % 2)*180/n]))
        r += .031; i += 1
    ribs = [grp("rib", [sp("r", [(0, q, z(q)+.008, .013) for q in (.07, .16, .25, .33, .385)], RAT_L)], rotate=[0, 0, a]) for a in range(0, 360, 45)]
    rim = [grp("rim", [cyl("o", [0, 0, 0], R+.012, .055, RAT, axis="z", round=.8), cyl("i", [0, 0, 0], R-.033, .2, RAT, axis="z", mode="sub"),
                       box("lash_gap", [0, 0, 0], [.012, .03, .2], RAT_D, mode="sub", repeat=rad(48, R+.014, "z"))]),
           box("lashing", [0, 0, .004], [.022, .058, .062], RAT_D, round=.4, repeat=rad(16, R-.012, "z"))]
    grip = [sp("grip", [(-.15, 0, -.01, .02), (-.08, 0, -.055, .02), (.08, 0, -.055, .02), (.15, 0, -.01, .02)], WD)]
    iron = [cyl("flange", [0, 0, D], .115, .026, ST_D, axis="z", round=.3), grp("dome", [ball("d", [0, 0, D], [.16, .16, .12], ST), box("half", [0, 0, D+.08], [.3, .3, .16], ST, mode="intersect")]),
            ring("collar", -.008, .008, .085, .065, ST_L) if False else torus("collar", (0, 0, D+.017), (1, 0, 0), (0, 1, 0), .08, .011, BR, k=20),
            box("rivet", [0, 0, D+.012], [.018, .018, .018], BR_L, round=.9, repeat=rad(10, .099, "z")), ball("tip", [0, 0, D+.062], [.035, .035, .03], BR_L)]
    mv = lambda s, n: [grp(n, s, at=[0, cy+.012, 0])]
    about = "Mass: a shallow round dome standing on its rim. Added: concentric rattan strips notched alternately so they weave behind eight radial ribs, a thick lashed rim, iron centre boss with brass rivets, a cane hand grip behind."
    return about, tags("shield", ["rattan shield", "wicker shield", "chinese shield", "teng pai"], "held",
                       {"Rattan": M("wicker"), "Iron": M("iron"), "Wood": M("lumber")}, setting=["battlefield"]), [L("Rattan", mv(body+wov+ribs+rim, "shield"), .7), L("Iron", mv(iron, "boss"), .35, 1), L("Wood", mv(grip, "grip"), .6)]

# ------------------------------------------------------------------ dagger
@design("arms/dagger_bronze_chinese")
def dagger_bronze_chinese():
    BZ, BZL, BZD = "#8a7a48", "#b4a066", "#55492a"
    g = .155
    blade = [flat("edge", [(0, g+.01, .030), (0, g+.05, .027), (0, g+.11, .034), (0, g+.17, .030), (0, g+.215, .016), (0, g+.245, .006)], "#cdd2cc", .009),
             flat("mid", [(0, g+.01, .016), (0, g+.10, .016), (0, g+.18, .012), (0, g+.225, .006)], "#a4a89c", .016),
             grp("fuller", [B("f", -.0028, .0028, g+.02, g+.17, .005, .02, BZD)], mode="sub", mirror="z")]
    guard = [B("core", -.03, .03, g-.022, g+.02, -.014, .014, BZL, .3), grp("lobe", [ball("l", [.038, g-.004, 0], [.038, .032, .026], BZL), ball("l2", [.055, g-.02, 0], [.026, .026, .022], BZL),
             curl("c", .043, g+.004, 0, .017, -60, 1, .0075, BZL, 1.0)], mirror="x"), ball("crest", [0, g+.022, 0], [.03, .024, .026], BZL),
             grp("eye", [ball("e", [0, g-.002, .015], [.02, .024, .012], BZ)], mirror="z"),
             grp("swirl", [ball("s", [.038, g-.004, .012], [.016, .016, .008], BZ)], mirror="xz"),
             ball("pommel", [0, .026, 0], [.062, .052, .036], BZL), cyl("boss", [0, .026, .016], .016, .012, BZ, axis="z", round=.3),
             grp("petals", [box("p", [0, 0, 0], [.009, .014, .05], BZD, mode="sub")], at=[0, .026, 0]) if False else
             box("notch", [0, .026, 0], [.006, .014, .06], BZD, mode="sub", repeat=rad(8, .03, "z")),
             cyl("neck", [0, .054, 0], .019, .016, BZ, round=.3), cyl("ferrule", [0, g-.028, 0], .022, .016, BZ, round=.3)]
    grip = [cyl("core", [0, (.055+g-.03)/2, 0], .0165, g-.08, "#5d2e1f"), grp("wrap", [cyl("w", [0, 0, 0], .0195, .0095, "#7a4527", round=.6)], at=[0, .092, 0], repeat=lin(1, 5, 1, 0, .014, 0))]
    about = "Mass: a short leaf-shaped double-edged blade with a raised grooved midrib, standing point up. Added: a cloud-scroll bronze guard with curled lobes, leather-bound grip, a flower-cut disc pommel."
    return about, tags("dagger", ["chinese dagger", "bronze dagger", "short sword", "knife"], "held",
                       {"Steel": M("steel"), "Bronze": M("bronze"), "Leather": M("leather")}, setting=["battlefield", "palace"]), [L("Steel", blade, .25, 1), L("Bronze", guard, .4, 1), L("Leather", grip, .7)]

# ------------------------------------------------------------------ bow and quiver
@design("arms/bow_quiver_chinese")
def bow_quiver_chinese():
    bx = -.14
    half = [(0, .60, .022), (-.05, .70, .019), (-.12, .84, .022), (-.125, .97, .019), (-.075, 1.09, .016), (.02, 1.16, .015), (.065, 1.205, .013)]
    mirr = [(x, 1.2-y, r) for x, y, r in reversed(half[1:])]
    bow = [sp("limbs", [(bx+x, y+.015, 0, r) for x, y, r in mirr+half], "#8a4a2a")]
    grip = [cyl("grip", [bx, .615, 0], .029, .14, "#4a2417", round=.3), grp("wraps", [cyl("w", [0, 0, 0], .033, .02, BAM_L, round=.5)], at=[bx, .615, 0], repeat=lin(1, 2, 1, 0, .15, 0)),
            grp("ears", [cyl("e", [bx+.032, y, 0], .021, .03, BAM_L, round=.4) for y in (.063, 1.167)])]
    string = [rod("string", (bx+.05, .045, 0), (bx+.05, 1.185, 0), .009, "#e2d6b8")]
    A, Z = (.10, .022), (.27, .62)
    d = (Z[0]-A[0], Z[1]-A[1]); ln = math.hypot(*d); u = (d[0]/ln, d[1]/ln); ang = -math.degrees(math.atan2(d[0], d[1]))
    q = lambda s, off=0, z=.02: (A[0]+u[0]*s+u[1]*off, A[1]+u[1]*s-u[0]*off, z)
    tube = grp("tube", [lathe("t", [0, 0, 0], [[.062, 0], [.068, .02], [.075, .3], [.086, .6], [.09, ln]], "#6b3822"), cyl("mouth", [0, ln, 0], .068, .24, "#2c150c", mode="sub"),
                        grp("seams", [box("s", [0, ln/2, .08], [.012, ln*.8, .02], "#2c150c")], mode="sub")], at=P(*q(0)), rotate=[0, 0, ang])
    straps = grp("bands", [ring("b0", .03, .07, .08, .05, "#4a2417"), ring("b1", ln*.55, ln*.55+.035, .091, .06, "#4a2417"), ring("b2", ln-.04, ln+.008, .1, .075, "#4a2417"),
                           box("trim", [0, ln*.3, .078], [.05, .11, .022], "#9a6a35", round=.3)], at=P(*q(0)), rotate=[0, 0, ang])
    loop = sp("sling", [(*q(.12, -.06), .015), (-.0, .10, .02, .015), (bx+.055, .24, .012, .015), (bx+.06, .45, .012, .015), (.02, .63, .02, .015), (*q(ln*.9, -.085), .015)], "#4a2417")
    shafts, vanes = [], []
    for i, (off, tip, zz) in enumerate(((-.04, .34, .03), (0, .40, -.005), (.042, .33, .035), (.012, .27, .055), (-.022, .26, -.03))):
        end = q(ln+tip, off*2.2, .02+zz); start = q(ln-.12, off*.6, .02+zz*.5)
        shafts += [rod(f"a{i}", start, end, .012, "#8a5a34"), ball(f"nock{i}", P(*end), [.032, .032, .032], "#4a2417")]
        va = -math.degrees(math.atan2(end[0]-start[0], end[1]-start[1]))
        at = [end[j]-(end[j]-start[j])*.19 for j in range(3)]
        vanes.append(grp(f"fl{i}", [almond("v", [0, 0, 0], .034, .085, .012, "#e8e2d2"), box("n1", [.03, -.02, 0], [.04, .012, .1], "#8c8478", mode="sub", rotate=[0, 0, 35]),
                                    box("n2", [-.03, -.02, 0], [.04, .012, .1], "#8c8478", mode="sub", rotate=[0, 0, -35])], at=P(*at), rotate=[0, 0, va]))
    about = "Mass: a tall recurve bow with ears and a taut string, and a leather quiver leaning beside it. Added: bound grip, quiver bands and mouth, a sling looped over the string, five fletched arrows."
    return about, tags("bow", ["recurve bow", "bow and arrows", "quiver", "archery", "arrows"], "held",
                       {"Wood": M("lumber", "lacquered"), "Horn": M("horn"), "Silk": M("silk"), "Leather_quiver": M("leather"), "Leather_strap": M("leather"), "Wood_arrows": M("lumber"), "Feather": M("feather")},
                       parts={"quiver": part(["Leather_quiver", "Leather_strap", "Wood_arrows", "Feather"])}, setting=["battlefield"]), \
        [L("Wood", bow, .4), L("Horn", grip, .5), L("Silk", string, .6), L("Leather_quiver", [tube], .7), L("Leather_strap", [straps, loop], .75), L("Wood_arrows", shafts, .6), L("Feather", vanes, .85)]

# ------------------------------------------------------------------ repeating crossbow
@design("arms/crossbow_repeating")
def crossbow_repeating():
    stock = [B("stock", -.028, .028, .02, .86, -.04, .03, WD, .2), B("butt", -.034, .034, 0, .14, -.075, .034, WD_D, .25), B("nose", -.036, .036, .76, .87, -.045, .04, WD_D, .2),
             grp("bow", [sp("limb", [(.015, .815, 0, .026), (.12, .80, 0, .022), (.23, .76, 0, .018), (.31, .70, 0, .015), (.355, .66, 0, .012), (.385, .655, 0, .012)], "#8a4a2a")], mirror="x")]
    string = [grp("string", [rod("s", (.365, .657, 0), (0, .60, .048), .009, "#e2d6b8")], mirror="x")]
    mag = [B("box", -.048, .048, .40, .745, .04, .15, "#b47a4a", .06), B("lid", -.056, .056, .745, .775, .034, .158, WD_D, .2), B("floor", -.052, .052, .40, .425, .036, .155, WD_D, .2),
           B("slot", -.008, .008, .6, .8, .065, .125, "#24120a", mode="sub"), grp("panel", [B("p", .046, .06, .46, .71, .065, .125, WD_D)], mode="sub", mirror="x"),
           B("face_panel", -.03, .03, .455, .71, .146, .17, WD_D, 0, mode="sub"), grp("rail", [B("r", .02, .04, .41, .60, .02, .045, WD_D)], mirror="x")]
    iron = [grp("band", [B("b", -.053, .053, y, y+.022, .035, .156, ST_D, .1) for y in (.438, .70)]), cyl("pivot", [0, .30, -.005], .019, .15, ST, axis="x", round=.3), cyl("pin2", [0, .50, .095], .018, .15, ST, axis="x", round=.3),
            B("trigger", -.009, .009, .50, .57, -.085, -.035, ST_D, .3), cyl("nose_pin", [0, .815, 0], .02, .1, ST, axis="x", round=.3)]
    lever = [grp("arm", [rod("a", (.065, .30, -.005), (.065, .50, .095), .017, WD_L), rod("b", (.065, .30, -.005), (.065, .12, .15), .017, WD_L)], mirror="x"),
             rod("handle", (-.09, .12, .15), (.09, .12, .15), .022, WD_L), cyl("hand", [0, .12, .15], .029, .09, "#4a2417", axis="x", round=.4)]
    about = "Mass: a straight wooden stock standing muzzle up, broad horn bow across the nose. Added: tall bolt magazine box with lid on top of the stock, the pumping lever straddling both on two pins, string, trigger and iron bands."
    return about, tags("crossbow", ["repeating crossbow", "zhuge nu", "chu ko nu", "automatic crossbow"], "held",
                       {"Wood": M("lumber", "lacquered"), "Silk": M("silk"), "Wood_magazine": M("lumber"), "Iron": M("iron"), "Wood_lever": M("lumber")},
                       parts={"lever": part(["Wood_lever"], "hinge", [0, .30, -.005], [1, 0, 0])}, setting=["battlefield"]), \
        [L("Wood", stock, .45), L("Silk", string, .6), L("Wood_magazine", mag, .55), L("Iron", iron, .45, 1), L("Wood_lever", lever, .55)]

# ------------------------------------------------------------------ wheelbarrow
@design("transport/wheelbarrow_chinese")
def wheelbarrow_chinese():
    R = .50; C, CD, CL = "#946440", "#6a442a", "#b58354"
    wheel = [grp("felloe", [cyl("o", [0, 0, 0], R-.02, .075, C, axis="x", round=.15), cyl("i", [0, 0, 0], R-.09, .3, C, axis="x", mode="sub"),
                            box("joints", [0, 0, 0], [.2, .008, .09], CD, mode="sub", rotate=[0, 0, 0], repeat=rad(6, R-.05, "x"))], at=[0, R, 0]),
             grp("spokes", [box("s", [0, 0, 0], [.042, .34, .042], CL, round=.3)], at=[0, R, 0]) if False else
             grp("spokes", [grp(f"s{i}", [box("s", [0, .24, 0], [.045, .36, .05], CL, round=.3)], rotate=[i*30, 0, 0]) for i in range(12)], at=[0, R, 0]),
             cyl("hub", [0, R, 0], .085, .12, CD, axis="x", round=.3), cyl("axle", [0, R, 0], .032, .26, CD, axis="x", round=.2)]
    tyre = [grp("tyre", [cyl("o", [0, 0, 0], R, .085, ST_D, axis="x", round=.15), cyl("i", [0, 0, 0], R-.028, .3, ST_D, axis="x", mode="sub")], at=[0, R, 0]),
            grp("caps", [cyl("c", [.135, R, 0], .038, .02, ST_D, axis="x", round=.4)], mirror="x")]
    frame = [grp("side", [
        B("inner", .065, .115, .47, .53, -.55, .57, C, .15), B("outer", .36, .415, .47, .53, -.55, .57, C, .15),
        grp("slats", [B("s", .10, .38, .488, .518, -.052, .052, CL, .15)], repeat=lin(1, 1, 8, 0, 0, .127), at=[0, 0, .01]),
        B("end_f", .065, .415, .465, .535, .53, .59, CD, .15), B("end_b", .065, .415, .465, .535, -.57, -.51, CD, .15),
        grp("posts", [B("p", .365, .41, .50, .64, z-.022, z+.022, C, .2) for z in (-.52, .54)]),
        B("rail", .355, .42, .62, .665, -.57, .60, CL, .3), 
        grp("fender_posts", [B("p", .06, .11, .50, 1.04, z-.025, z+.025, C, .2) for z in (-.44, 0, .44)]),
        B("fender_top", .055, .115, 1.02, 1.07, -.48, .48, CL, .3),
        grp("fender_rails", [B("p", .065, .105, y, y+.035, -.45, .45, CD, .2) for y in (.86,)]),
        B("bearing", .075, .135, .40, .49, -.07, .07, CD, .2),
        sp("handle", [(.385, .50, -.50, .032), (.375, .52, -.75, .03), (.35, .62, -.95, .027), (.33, .67, -1.13, .024)], C),
        rod("leg", (.37, .49, -.46), (.39, .02, -.56), .03, C), rod("brace", (.375, .2, -.53), (.385, .48, -.28), .022, CD),
        ], mirror="x"),
        B("tie_f", -.41, .41, .44, .48, .50, .54, CD, .2), B("tie_b", -.41, .41, .44, .48, -.54, -.50, CD, .2), B("leg_tie", -.39, .39, .18, .215, -.545, -.51, CD, .2),
        grp("tops", [B("p", -.11, .11, 1.02, 1.06, z-.022, z+.022, C, .2) for z in (-.44, .44)])]
    about = "Mass: one big spoked wheel in the middle, rising through a railed housing. Repeats and mirror: a slatted load deck with posts and rail each side, two curved push handles and two splayed legs at the back, axle in bearing blocks."
    return about, tags("wheelbarrow", ["chinese wheelbarrow", "barrow", "handcart", "push cart"], "ground",
                       {"Wood": M("lumber", "weathered") if False else M("lumber"), "Wood_wheel": M("lumber"), "Iron_wheel": M("iron")},
                       parts={"wheel": part(["Wood_wheel", "Iron_wheel"], "spin", [0, R, 0], [1, 0, 0])}, setting=["village", "farm"] if False else ["town"]), [L("Wood", frame, .75), L("Wood_wheel", wheel, .7), L("Iron_wheel", tyre, .5, 1)]

# ------------------------------------------------------------------ sedan chair
@design("transport/sedan_chair")
def sedan_chair():
    C, CD, CL = "#b02a20", "#7c1a14", "#c73c2b"; G, GD = "#d3a93f", "#9a7526"
    W = .46; y0, y1 = .22, 1.70
    wood = [B("floor", -.5, .5, y0, y0+.09, -.5, .5, CD, .15), grp("foot", [B("f", .38, .48, 0, y0+.02, .38, .48, CD, .2), B("f2", .38, .48, 0, y0+.02, -.48, -.38, CD, .2)], mirror="x"),
            grp("post", [cyl("p", [W, (y0+y1)/2, W], .04, y1-y0, CD, round=.1), cyl("p2", [W, (y0+y1)/2, -W], .04, y1-y0, CD, round=.1)], mirror="x"),
            grp("side", [B("low", W-.03, W+.01, y0+.08, .80, -W, W, C, .04), B("low_panel", W, W+.025, .40, .70, -.34, .34, CD, .06), B("sill", W-.04, W+.035, .80, .85, -W, W, CL, .2),
                         B("up", W-.03, W+.01, .84, 1.48, -W, W, C), B("window", W-.1, W+.1, .93, 1.38, -.26, .26, CD, .08, mode="sub"),
                         grp("lattice", [grp("v", [B("v", -.012, .012, .91, 1.40, -.012, .012, CL)], repeat=lin(1, 1, 3, 0, 0, .13)), grp("h", [B("h", -.012, .012, -.012, .012, -.27, .27, CL)], at=[0, 1.155, 0], repeat=lin(1, 3, 1, 0, .15, 0))], at=[W-.01, 0, 0]),
                         B("head", W-.035, W+.02, 1.47, y1, -W, W, CD, .03)], mirror="x"),
            B("back", -W, W, y0+.08, y1, -W-.01, -W+.03, C, .02), B("back_panel", -.3, .3, .45, 1.35, -W-.035, -W, CD, .06),
            grp("front", [B("jamb", .32, W, y0+.08, y1-.2, W-.03, W+.01, C, .04), B("jamb_panel", .355, .425, .42, 1.36, W, W+.025, CD, .1)], mirror="x"),
            B("lintel", -W, W, 1.48, y1, W-.03, W+.015, CD, .03)]
    frame = lambda n, x, y, z, w, h: grp(n, [B("o", -w, w, -h, h, -.012, .012, G, .1), B("i", -w+.028, w-.028, -h+.028, h-.028, -.1, .1, G, 0, mode="sub")], at=[x, y, z])
    gold = [grp("frieze", [B("band", -.505, .505, y, y+.035, -.505, .505, G, .2)], at=[0, 0, 0]) for y in ()]
    gold = [ring("x", 0, 0, 0, 0, G)] if False else []
    for n, y in (("base", y0+.085), ("waist", .80), ("eaves", y1-.03)):
        gold += [grp(n, [B("fb", -.5, .5, y, y+.035, .47, .505, G, .2), B("bb", -.5, .5, y, y+.035, -.505, -.47, G, .2), B("sl", .47, .505, y, y+.035, -.5, .5, G, .2), B("sr", -.505, -.47, y, y+.035, -.5, .5, G, .2)])]
    gold += [grp("medal", [cyl("m", [W+.025, .55, 0], .11, .025, G, axis="x", round=.2), cyl("mi", [W+.04, .55, 0], .07, .03, CD, axis="x", mode="sub"), cyl("mb", [W+.03, .55, 0], .035, .025, G, axis="x", round=.5),
                           frame_side if False else grp("wf", [B("t", -.012, .012, .215, .245, -.30, .30, G), B("b", -.012, .012, -.245, -.215, -.30, .30, G), B("l", -.012, .012, -.245, .245, -.30, -.27, G), B("r", -.012, .012, -.245, .245, .27, .30, G)], at=[W+.015, 1.155, 0])], mirror="x"),
             grp("back_medal", [cyl("m", [0, .95, -W-.04], .17, .025, G, axis="z", round=.2), cyl("mi", [0, .95, -W-.055], .12, .03, CD, axis="z", mode="sub"), cyl("mb", [0, .95, -W-.04], .06, .025, G, axis="z", round=.5)]),
             grp("door_frame", [B("l", .30, .335, y0+.1, 1.5, W+.005, W+.04, G, .2)], mirror="x"),
             grp("lintel_boss", [cyl("c", [x, 1.585, W+.02], .055, .02, G, axis="z", round=.3) for x in (-.24, 0, .24)])]
    cloth = [B("curtain", -.315, .315, .34, 1.50, W-.02, W+.012, CL, .02), grp("folds", [cyl("f", [0, .9, W+.03], .028, 1.2, CD)], repeat=lin(4, 1, 1, .15, 0, 0), mode="sub"),
             grp("valance", [B("v", -.33, .33, 1.33, 1.50, W+.005, W+.035, C, .1), cyl("s", [0, 1.33, W+.02], .055, .03, C, axis="z", repeat=lin(6, 1, 1, .11, 0, 0))])]
    cgold = [B("hem", -.318, .318, .35, .40, W-.005, W+.02, G, .2), B("vband", -.33, .33, 1.44, 1.47, W+.02, W+.045, G, .2), cyl("charm", [0, .92, W+.015], .1, .02, G, axis="z", round=.3), cyl("charm_i", [0, .92, W+.03], .055, .02, RED_D, axis="z", mode="sub")]
    roof = [grp("roofclip", [hip_roof("roof", .66, .66, .34, "#c03a28", "#8d2218", at=(0, y1, 0), hip=.04, pitch=.12, roll=.028, course=.16, discs=True), B("below", -1, 1, y1-.2, y1+.46, -1, 1, "#8d2218", mode="intersect")]),
            B("soffit", -.56, .56, y1-.03, y1+.03, -.56, .56, CD, .1), grp("tips", [sp("t", [(.55, y1+.03, .55, .032), (.66, y1+.04, .66, .028), (.72, y1+.11, .72, .018)], "#8d2218")], mirror="xz")]
    fin = [cyl("base", [0, y1+.35, 0], .11, .07, G, round=.2), lathe("gourd", [0, y1+.38, 0], [[.05, 0], [.085, .045], [.08, .08], [.035, .12], [.055, .155], [.048, .185], [.018, .215], [.0, .24]], G)]
    tass = [grp("t", [rod("c", (.70, y1+.085, .70), (.70, y1-.08, .70), .011, GD), ball("k", [.70, y1-.09, .70], [.06, .055, .06], G), lathe("f", [.70, y1-.26, .70], [[.04, 0], [.036, .07], [.022, .15], [.012, .17]], RED_L)], mirror="xz")]
    pole = lambda s: [rod("pole", (s*.56, .86, -1.5), (s*.56, .86, 1.5), .038, CD, .2), grp("ends", [cyl("e", [s*.56, .86, z], .047, .09, G, axis="z", round=.35) for z in (-1.47, 1.47)])]
    lugs = [grp("lug", [B("l", .46, .605, .77, .83, z-.05, z+.05, CD, .2) for z in (-.3, .3)], mirror="x")]
    about = "Mass: a square red cabin on four stub feet under a curved tiled pyramid roof with upturned corners and a gilt gourd. Added: latticed side windows, front curtain with valance and roundel, gilt bands and medallions, corner tassels, two long carrying poles on lugs."
    pl = {"Wood_pole_l": M("lumber", "lacquered"), "Brass_pole_l": M("brass", "gilded") if False else M("brass"), "Wood_pole_r": M("lumber", "lacquered"), "Brass_pole_r": M("brass")}
    lp, rp = pole(1), pole(-1)
    return about, tags("sedan_chair", ["bridal sedan", "litter", "palanquin", "wedding chair", "carriage"], "ground",
                       {"Wood": M("lumber", "lacquered", "carved"), "Gilt": M("lumber", "gilded"), "Cloth": M("silk"), "Gilt_curtain": M("silk"), "Tile": M("lumber", "lacquered"), "Brass": M("brass"), "Silk_tassels": M("silk"), **pl},
                       parts={"curtain": part(["Cloth", "Gilt_curtain"]), "pole_left": part(["Wood_pole_l", "Brass_pole_l"]), "pole_right": part(["Wood_pole_r", "Brass_pole_r"])}, setting=["town", "palace"]), \
        [L("Wood", wood+lugs, .35), L("Gilt", gold, .35, 1), L("Cloth", cloth, .75), L("Gilt_curtain", cgold, .45, .6), L("Tile", roof, .35), L("Brass", fin, .3, 1), L("Silk_tassels", tass, .7),
         L("Wood_pole_l", lp[:1], .4), L("Brass_pole_l", lp[1:], .35, 1), L("Wood_pole_r", rp[:1], .4), L("Brass_pole_r", rp[1:], .35, 1)]

# ------------------------------------------------------------------ sampan
@design("vehicles/sampan")
def sampan():
    C, CD, CL = "#7a4f30", "#4a2e1c", "#98693f"
    def hull(n, grow, c, ybot):
        a, b = .72+grow, 3.0+grow; R = (a*a+b*b)/(2*a)
        return [grp(n+"plan", [cyl("p", [a-R, .5, 0], R, 2.2, c, mirror="x")]) if False else cyl(n+"_p", [a-R, .5, 0], R, 2.0, c),
                cyl(n+"_p2", [R-a, .5, 0], R, 2.0, c, mode="intersect"),
                cyl(n+"_rocker", [0, ybot+5.6, 0], 5.6, 4, c, axis="x", mode="intersect"),
                cyl(n+"_sheer", [0, ybot+.50+4.2, 0], 4.2, 4, c, axis="x", mode="sub"),
                box(n+"_len", [0, .8, 0], [3, 3, 5.0+2*grow], c, mode="intersect")]
    body = grp("shell", hull("o", 0, C, 0) + [grp("well", hull("i", -.08, CD, .09)[:3]+[box("il", [0, .8, 0], [3, 3, 4.6], CD, mode="intersect")], mode="sub")])
    rail = grp("gunwale", hull("g", .035, CD, -.2)[:2]+[cyl("lo", [0, .50+4.2, 0], 4.2+.01, 4, CD, axis="x", mode="intersect") if False else cyl("top", [0, .555+4.2, 0], 4.2, 4, CD, axis="x", mode="sub"),
                        box("len", [0, .8, 0], [3, 3, 5.04], CD, mode="intersect"), box("band", [0, 1.2, 0], [3, 2, 6], CD, mode="intersect") if False else
                        cyl("under", [0, .46+4.2, 0], 4.2, 4, CD, axis="x", mode="intersect"), grp("in", hull("j", -.07, CD, -.3)[:2], mode="sub")])
    strakes = [grp("strake", [cyl("o", [0, .30+4.2, 0], 4.2+.018, 3, CD, axis="x"), cyl("i", [0, .30+4.2, 0], 4.2, 4, CD, axis="x", mode="sub")], mode="sub")]
    body["children"] += strakes
    def deck(n, z0, z1, y):
        return grp(n, [B("planks", -.8, .8, y-.05, y, z0, z1, CL), grp("gaps", [B("g", -.006, .006, y-.02, y+.02, z0-.1, z1+.1, CD)], repeat=lin(7, 1, 1, .19, 0, 0), mode="sub"),
                       grp("clip", hull("d", -.05, CL, -.3)[:2], mode="intersect")])
    decks = [deck("bow", 1.05, 2.3, .40), deck("stern", -2.3, -1.05, .40), deck("mid", -1.05, 1.05, .16),
             grp("thwarts", [B("t", -.7, .7, .40, .47, z-.07, z+.07, CD, .2) for z in (1.08, -1.08)]),
             grp("ends", [B("e", -.33, .33, .60, .68, z-.06, z+.06, CD, .3) for z in (2.38, -2.38)])]
    Rr, yc = .70, .46
    def arch(n, ro, ri, z0, z1, c, extra=()):
        return grp(n, [cyl("o", [0, yc, (z0+z1)/2], ro, z1-z0, c, axis="z"), cyl("i", [0, yc, (z0+z1)/2], ri, z1-z0+.2, c, axis="z", mode="sub"), B("half", -2, 2, yc, 3, -3, 3, c, mode="intersect"), *extra])
    mat = [arch("mat", Rr+.02, Rr-.035, -1.0, .95, "#c0a05a", [box("warp", [0, yc, 0], [.022, .05, 3], "#8c7036", mode="sub", repeat=rad(34, Rr+.02, "z")),
                grp("weft", [grp("w", [cyl("o", [0, 0, 0], Rr+.04, .02, "#8c7036", axis="z"), cyl("i", [0, 0, 0], Rr+.004, .2, "#8c7036", axis="z", mode="sub")])], at=[0, yc, -.025], repeat=lin(1, 1, 8, 0, 0, .23), mode="sub")])]
    hoops = [arch(f"hoop{i}", Rr+.06, Rr-.05, z-.035, z+.035, BAM_D) for i, z in enumerate((-.98, -.36, .31, .93))]
    hoops += [grp("batten", [rod("b", (x, yc+y, -1.02), (x, yc+y, .97), .028, BAM_D) for x, y in ((0, Rr+.035), (.5, .515), (-.5, .515), (.69, .18), (-.69, .18))])]
    a, b = (-.12, .90, -1.75), (.62, .08, -3.05)
    at = lambda t: tuple(p+(q-p)*t for p, q in zip(a, b))
    oar = [rod("shaft", a, at(.74), .038, CL), rod("grip", at(-.06), at(.12), .048, WD), 
           sp("blade", [(*at(.70), .04), (*at(.80), .07), (*at(.90), .10), (*at(.98), .085), (*at(1.02), .03)], CL, blend=.02)]
    pin = [rod("thole", (.20, .38, -2.14), (.20, .66, -2.14), .045, CD), rod("tie", (.20, .62, -2.14), at(.33), .03, CD)]
    about = "Mass: a flat-bottomed hull with upturned ends, hollowed, strake groove and heavy gunwales. Added: plank decks at both ends and a low floor, a barrel mat roof woven by crossing grooves on bamboo hoops, and a sculling oar resting on a pin at the stern."
    return about, tags("boat", ["sampan", "river boat", "chinese boat", "fishing boat", "skiff"], "water",
                       {"Wood": M("lumber"), "Reed": M("reed"), "Bamboo": M("bamboo"), "Wood_oar": M("lumber")},
                       parts={"oar": part(["Wood_oar"])}, setting=["river", "harbor"] if False else ["town"]), [L("Wood", [body, rail, *decks, *pin], .7), L("Reed", mat, .85), L("Bamboo", hoops, .6), L("Wood_oar", oar, .6)]

# ------------------------------------------------------------------ basket
@design("containers/basket_arched")
def basket_arched():
    f = nspline([(0, .112), (.05, .151), (.11, .17), (.17, .172), (.205, .168)])
    core = [lathe("core", [0, 0, 0], [[r4(f(y)-.012), r4(y)] for y in [i*.205/12 for i in range(13)]], "#6b4a26"), cyl("hollow", [0, .235, 0], .146, .39, "#5a3d20", mode="sub")]
    weave = []
    for i in range(10):
        y = .012+i*.0198
        weave.append(hoop(f"w{i}", y, f(y), f(y)-.017, .019, "#c29555" if i % 2 else "#b4874a", .7, 22, .012, (i % 2)*180/22))
    rim = [hoop("foot", .012, f(.012)+.006, f(.012)-.014, .022, "#8c6433"),
           grp("lip", [torus("t", (0, .212, 0), (1, 0, 0), (0, 0, 1), .166, .016, "#c99d5e", k=20), torus("t2", (0, .199, 0), (1, 0, 0), (0, 0, 1), .173, .009, "#8c6433", k=20),
                       box("twist", [0, .214, 0], [.006, .05, .07], "#8c6433", mode="sub", repeat=rad(30, .172))])]
    hnd = [grp("arch", [sp("h", [(.168, .13, .035, .011), (.162, .25, .036, .011), (.12, .34, .02, .011), (.05, .388, .011, .011), (0, .396, .01, .011)], "#c29555")], mirror="xz"),
           grp("bind", [cyl("b", [0, .395, 0], .019, .05, "#8c6433", axis="x", round=.4)]),
           grp("ties", [B("t", .148, .185, .208, .232, .012, .06, "#8c6433", .4)], mirror="xz")]
    about = "Mass: a round belly-shaped basket, hollow. Repeat: ten woven strips notched alternately over a dark core; twisted rim and foot band. Added: two bent cane arches meeting in a high bound handle."
    return about, tags("basket", ["wicker basket", "market basket", "rattan basket", "handled basket"], "ground",
                       {"Wicker": M("wicker", hollow=True), "Rattan": M("wicker")}, setting=["home", "town"]), [L("Wicker", core+weave+rim, .75), L("Rattan", hnd, .6)]

# ------------------------------------------------------------------ parasol
@design("decor/parasol_paper")
def parasol_paper():
    R = .40; prof = [(0.0, .0), (.10, -.028), (.20, -.062), (.30, -.10), (R, -.14)]
    cone = lambda n, dy, c: lathe(n, [0, 0, 0], [[R, -.14+dy], [.30, -.10+dy], [.20, -.062+dy], [.10, -.028+dy], [.012, .0+dy]], c)
    paper = [grp("canopy", [cone("o", 0, "#d8ab62"), cone("i", -.016, "#c79650") | {"mode": "sub"}, cyl("under", [0, -.19, 0], R-.001, .09, "#c79650", mode="sub") if False else
                            ring("band", -.2, .02, .335, .29, "#b5472f", mode="paint") if False else box("nothing", [0, 1, 0], [.01, .01, .01], "#d8ab62", mode="sub")])]
    stripe = [grp("edge", [cone("o", .006, "#a93326"), cone("i", -.004, "#a93326") | {"mode": "sub"}, cyl("mid", [0, -.07, 0], .34, .3, "#a93326", mode="sub")])]
    W = "#8a5a2c"
    ribs = [grp("rib", [rod(f"r{j}", (prof[j][0], prof[j][1]+.008, 0), (prof[j+1][0]+(.022 if j == 3 else 0), prof[j+1][1]+.008-(.009 if j == 3 else 0), 0), .008, W) for j in (0, 1, 2, 3)], rotate=[0, a, 0]) for a in range(0, 360, 18)]
    under = [grp("stretch", [rod("s", (.022, -.23, 0), (.205, -.082, 0), .008, W), rod("u", (.02, -.02, 0), (.20, -.078, 0), .008, W)], rotate=[0, a+9 if False else a, 0]) for a in range(0, 360, 36)]
    hub = [cyl("cap", [0, .008, 0], .032, .04, "#4a2a18", round=.3), cyl("knob", [0, .044, 0], .018, .036, "#4a2a18", round=.4), cyl("runner", [0, -.232, 0], .03, .055, "#4a2a18", round=.3)]
    shaft = [rod("shaft", (0, -.60, 0), (0, -.005, 0), .014, "#b8914e"), cyl("grip", [0, -.56, 0], .019, .11, "#8a5a2c", round=.3), grp("nodes", [cyl("n", [0, y, 0], .019, .012, BAM_D, round=.4) for y in (-.615, -.50)])]
    th = 50.5; c, s = cs(th), sn(th)
    tip = (0, -.622); rim = (R+.018, -.145)
    th = math.degrees(math.atan2(rim[1]-tip[1], rim[0]-tip[0])); c, s = cs(th), sn(th)
    ymin = min(-tip[0]*s+tip[1]*c, -rim[0]*s+rim[1]*c)
    mv = lambda n, k: [grp(n, k, at=P(0, -ymin+.006, 0), rotate=[0, 0, -r4(th)])]
    about = "Mass: a shallow oiled-paper cone lying tipped on its rim and handle end. Repeats: twenty bamboo ribs with tips past the edge, ten stretchers to a sliding runner; bamboo shaft with a grip, turned cap."
    return about, tags("parasol", ["paper umbrella", "umbrella", "oil paper umbrella", "sunshade"], "ground",
                       {"Paper": M("paper", "lacquered"), "Paper_band": M("paper", "painted"), "Bamboo": M("bamboo"), "Wood": M("lumber")}, setting=["home", "town"]), \
        [L("Paper", mv("canopy", paper), .5), L("Paper_band", mv("band", stripe), .5), L("Bamboo", mv("ribs", ribs+under+shaft), .55), L("Wood", mv("hub", hub), .45)]

for f in ("sh28b.py",):
    if (pathlib.Path(__file__).parent/f).exists(): exec((pathlib.Path(__file__).parent/f).read_text(encoding="utf-8"))

if __name__ == "__main__":
    mine = ROOT/"_scratch/sh28/nums.json"
    nums = json.loads(mine.read_text()) if mine.exists() else {}
    for t in sys.argv[1:] or list(FUN):
        d = ROOT/TYPES[t]; (d/"candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/"candidates"/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        (d/"candidates"/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
        print(TYPES[t]+":"+nums[t], end=" ")
    mine.write_text(json.dumps(nums))
