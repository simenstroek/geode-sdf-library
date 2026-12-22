"""Japanese set, batch Q (bracket cluster, temple column, frog-leg strut, ranma).  python tools/designs/jp_Q.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, SHADE = "#5b3b28", "#8a6242", "#b58a5c", "#3f281b"
ST, ST3, DKST, IRON, BRONZE, GOLD = "#9a9c94", "#7d8079", "#5f635f", "#3b3f45", "#6f7f5f", "#c39a3c"


def seam(n, at, size, c=SHADE, b=.012, **k): return box(n, at, size, c, mode="seam", blend=b, chamfer=True, **k)


VERM, VERM_D, WHITE, LIGHT = "#b8432f", "#6e2a1e", "#e6dfcd", "#c9a06c"


def masu(n, w, h, c, **k):
    """Bearing block standing on y 0: square upper half, lower half scooped to a concave taper on all four sides."""
    at = k.pop("at", (0, 0, 0)); R = (.0196*w*w+.2025*h*h)/(.28*w); x = .36*w+R
    return grp(n, [box("block", [0, h/2, 0], [w, h, w], c, round=.03),
                   cyl("scoop_x", [x, 0, 0], R, w+.2, AGW, axis="z", mode="sub", mirror="x"),
                   cyl("scoop_z", [0, 0, x], R, w+.2, AGW, axis="x", mode="sub", mirror="z"),
                   box("lip", [0, h*.52, 0], [w+.2, .012, w+.2], SHADE, mode="seam", blend=.012)], at=at, **k)


def arm(n, half, y, h, d, c, axis="x", at=(0, 0, 0), ends="both"):
    """Hijiki: lower end corners swept up (the cut face painted darker), white end grain, a peg near each end."""
    R = h*.68
    kids = [box("bar", [0, y+h/2, 0], [2*half, h, d], c),
            grp("sweep", [box("corner", [half, y, 0], [2*R, 2*R, d+.1], VERM_D), cyl("round", [half-R, y+R, 0], R, d+.2, VERM_D, axis="z", mode="sub")], mode="sub", mirror="x"),
            box("end_grain", [half-.003, y+(h+R)/2, 0], [.014, h-R-.02, d-.03], WHITE, mirror="x"),
            cyl("peg", [half*.7, y+h*.5, 0], .026, d+.04, SHADE, axis="z", mirror="x")]
    return grp(n, [grp("turn", kids, rotate=[0, 90, 0])] if axis == "z" else kids, at=list(at))


def bracket_cluster():
    column = grp("Column", [cyl("shaft", [0, .29, 0], .25, .58, DKW, round=.02),
                            ring("neck_band", .40, .46, .265, .23, SHADE),
                            box("checks", [0, .2, 0], [.008, .36, .6], SHADE, mode="seam", blend=.012, chamfer=True, repeat=rad(3, 0))])
    daito = masu("Daito", .58, .42, PALE, at=[0, .55, 0])
    t1 = [arm("arm1_x", .60, .91, .22, .19, VERM), arm("arm1_z", .54, .91, .22, .19, VERM, "z"),
          grp("blocks1_x", [masu("b", .23, .24, PALE)], at=[0, 1.09, 0], repeat=lin(3, 1, 1, .46)),
          grp("blocks1_z", [masu("b", .23, .24, PALE)], at=[0, 1.09, 0], repeat=lin(1, 1, 2, 0, 0, .80))]
    t2 = [arm("arm2_x", .90, 1.32, .22, .19, VERM), arm("arm2_z", .68, 1.32, .22, .19, VERM, "z", at=(0, 0, .08)),
          grp("blocks2_x", [masu("b", .23, .24, PALE)], at=[0, 1.50, 0], repeat=lin(3, 1, 1, .74)),
          grp("blocks2_z", [masu("b", .23, .24, PALE)], at=[0, 1.50, 0], repeat=lin(1, 1, 2, 0, 0, 1.28), mirror=None) if False else
          grp("blocks2_z", [masu("front", .23, .24, PALE, at=[0, 0, .64]), masu("back", .23, .24, PALE, at=[0, 0, -.48])], at=[0, 1.50, 0])]
    beam = grp("Eave_beam", [box("beam", [0, 1.85, 0], [2.02, .24, .22], AGW, round=.02),
                             box("top_moulding", [0, 1.91, 0], [2.2, .014, .4], SHADE, mode="seam", blend=.012),
                             box("end_grain", [1.008, 1.85, 0], [.014, .19, .17], WHITE, mirror="x")])
    # third step: the top arm reaches out to the front and ends in a curled trunk nose
    nose = grp("Nose", [horn("trunk", [0, 0, 0], .17, .025, .12, -100, 75, .15, VERM),
                        cyl("curl", [-.02, -.125, 0], .052, .16, VERM, axis="z"),
                        cyl("curl_eye", [-.02, -.125, 0], .024, .19, WHITE, axis="z"),
                        cyl("flow", [-.02, -.01, 0], .125, 1, SHADE, axis="z", mode="seam", blend=.012)], at=[0, 1.80, .88], rotate=[0, -90, 0])
    top = grp("Third_step", [box("arm", [0, 1.83, .14], [.17, .21, 1.50], VERM, round=.01),
                             box("end_grain", [0, 1.83, -.608], [.13, .16, .014], WHITE),
                             box("line", [0, 1.775, .14], [.3, .012, 1.7], SHADE, mode="seam", blend=.012)])
    about = ("Kumimono bracket set. Mass: column stub, daito, two tiers of crossed hijiki, concave masu, eave beam; a third arm steps out to the front with a trunk-curl nose. "
             "Vermilion arms with white end grain, pale blocks; rows of blocks by repeat.")
    return about, [L("Wood", [column, daito, *t1, *t2, beam, top, nose], .8)]


def column_temple():
    petals = lambda n, y, r, a, b, lean, turn: grp(n, [grp("ring", [grp("petal", [almond("leaf", [0, 0, 0], a, b, .07, ST),
                                                 box("midrib", [0, -.01, 0], [.012, b*1.4, .3], DKST, mode="seam", blend=.014)], rotate=[lean, 0, 0])], repeat=rad(10, r))], at=[0, y, 0], rotate=[0, turn, 0])
    stone = [grp("Plinth", [box("slab", [0, .09, 0], [1.02, .18, 1.02], ST3, round=.04),
                            box("joint", [0, .09, 0], [.008, .3, 1.3], DKST, mode="seam", blend=.014, chamfer=True)]),
             grp("Carved_base", [lathe("cushion", [0, .34, 0], [[.41, -.17], [.40, -.08], [.33, .02], [.27, .09], [.27, .17]], ST3)]),
             petals("Lotus_low", .265, .405, .095, .15, -28, 0), petals("Lotus_high", .385, .305, .072, .125, -38, 18),
             ring("Collar", .44, .50, .285, .18, ST)]
    wood = [lathe("shaft", [0, 2.02, 0], [[.212, -1.55], [.238, -.8], [.242, -.3], [.224, .5], [.193, 1.45]], VERM),
            grp("Worn_foot", [cyl("sleeve", [0, .87, 0], .236, .34, DKW), ball("flame", [0, 1.04, 0], [.15, .26, .15], DKW, mode="sub", repeat=rad(7, .235))]),
            grp("Patch", [cyl("skin", [0, 1.78, 0], .244, .34, AGW), box("shape", [.02, 1.78, .22], [.12, .34, .14], AGW, mode="intersect")]),
            box("crack_long", [-.07, 2.15, .23], [.01, 1.0, .1], SHADE, mode="seam", blend=.022, chamfer=True, rotate=[0, 0, 2]),]
    def nuki(n, y, h, half):
        x, cy, r = half-.075, y-h*.12, h*.40
        return grp(n, [box("beam", [0, y, 0], [2*half, h, .15], VERM, round=.02),
                       grp("curl", [cyl("disc", [x, cy, 0], r, .19, VERM, axis="z", round=.08),
                                    cyl("swirl", [x-r*.18, cy, 0], r*.68, 1, SHADE, axis="z", mode="seam", blend=.012),
                                    cyl("boss", [x, cy, 0], r*.18, .215, GOLD, axis="z", round=.3)], mirror="x"),
                       box("wedge", [.29, y+h/2+.025, 0], [.16, .07, .09], DKW, rotate=[0, 0, -9], mirror="x")])
    wood += [nuki("Lower_nuki", 1.15, .24, .62), nuki("Head_nuki", 3.30, .26, .58),
             grp("Capital", [cyl("neck", [0, 3.56, 0], .19, .12, DKW), masu("daito", .60, .42, PALE, at=[0, 3.60, 0])]),
             arm("Capital_arm_x", .62, 3.91, .22, .19, VERM), arm("Capital_arm_z", .54, 3.91, .22, .19, VERM, "z")]
    metal = [grp("Foot_band", [ring("sleeve", .49, .76, .245, .19, BRONZE),
                               cyl("scallops", [0, .76, 0], .085, .7, BRONZE, axis="z", mode="sub", repeat=rad(4, 0)),
                               ring("rim", .49, .55, .262, .19, BRONZE),
                               ball("stud", [0, .63, 0], [.05, .05, .05], GOLD, repeat=rad(8, .246))]),
             grp("Head_band", [ring("sleeve", 2.84, 3.12, .228, .17, BRONZE), ring("rim_low", 2.84, 2.88, .242, .17, GOLD), ring("rim_high", 3.08, 3.12, .236, .17, GOLD),
                               box("diamonds", [0, 2.98, 0], [.085, .085, .6], SHADE, mode="sub", rotate=[0, 0, 45]),
                               box("diamonds_z", [0, 2.98, 0], [.6, .085, .085], SHADE, mode="sub", rotate=[45, 0, 0])])]
    about = ("Temple column, 4 m. Mass: stone plinth, two staggered rows of lotus petals, swelling vermilion shaft with dark worn foot, patches and drying cracks. "
             "Two nuki pass through on +-x with carved curl noses and wedges; pierced bronze band; dished daito with crossed arms.")
    return about, [L("Stone", stone, .9), L("Wood", wood, .8), L("Metal", metal, .4, 1)]


def ring_z(n, xy, ro, ri, d, c, **k):
    """Ring groove sunk into both faces of a +z disc of thickness d."""
    return grp(n, [grp("face", [cyl("o", [0, 0, 0], ro, .045, c, axis="z"), cyl("i", [0, 0, 0], ri, .2, c, axis="z", mode="sub")], at=[0, 0, d/2], mirror="z")], at=[xy[0], xy[1], 0], mode="sub", **k)


def frog_leg_strut():
    D = .21; cx, cy, R = .76, .86, .56
    hollow = lambda n, w, h, c, **k: S("cylinder", n, [0, .20, 0], [w, 1, h], c, rotate=[90, 0, 0], **k)
    beam = grp("Beam", [box("beam", [0, .11, 0], [1.66, .22, .32], DKW, round=.03),
                        box("edge_line", [0, .165, 0], [2, .012, .5], SHADE, mode="seam", blend=.012),
                        box("low_line", [0, .055, 0], [2, .012, .5], SHADE, mode="seam", blend=.012),
                        grp("end_socket", [box("sink", [.83, .11, 0], [.05, .11, .16], SHADE)], mode="sub", mirror="x")])
    gilt = [grp("Gilt_outer", [cyl("o", [cx, cy, 0], R+.028, D+.012, GOLD, axis="z"), cyl("i", [cx, cy, 0], R-.004, D+.1, GOLD, axis="z", mode="sub"),
                              box("within", [.36, .43, 0], [.71, .415, D+.1], GOLD, mode="intersect")], mirror="x"),
            grp("Gilt_inner", [hollow("o", .896, .676, GOLD), hollow("i", .834, .614, GOLD, mode="sub"), box("above", [0, .46, 0], [1, .47, D+.1], GOLD, mode="intersect")])]
    gilt[1]["children"][0]["size"][1] = D+.012; gilt[1]["children"][1]["size"][1] = D+.1
    legs = grp("Legs", [box("body", [.36, .43, 0], [.72, .46, D], AGW),
                        cyl("outer_sweep", [cx, cy, 0], R, 1, AGW, axis="z", mode="sub"),
                        hollow("hollow", .84, .62, AGW, mode="sub"),
                        grp("toe", [cyl("curl", [.66, .31, 0], .095, D+.02, AGW, axis="z", round=.08),
                                    ring_z("groove", [.66, .31], .066, .044, D+.02, SHADE),
                                    cyl("peg", [.66, .31, 0], .024, D+.09, PALE, axis="z", round=.2)])], mirror="x")
    leaf = grp("leaf", [almond("blade", [0, 0, 0], .06, .15, .15, LIGHT),
                        box("midrib", [0, 0, 0], [.012, .24, .4], SHADE, mode="seam", blend=.012),
                        box("veins", [.03, 0, 0], [.07, .009, .4], SHADE, mode="seam", blend=.009, rotate=[0, 0, 40], mirror="x", repeat=lin(1, 3, 1, 0, .06, 0))],
               at=[.18, .285, 0], rotate=[0, 0, -62])
    carve = grp("Carving", [box("stem", [0, .26, 0], [.09, .12, .11], PALE),
                            grp("flower", [grp("outer", [cyl("disc", [0, 0, 0], .105, .15, PALE, axis="z"), cyl("notch", [0, 0, 0], .026, .4, PALE, axis="z", mode="sub", repeat=rad(8, .112, "z"))]),
                                           grp("mid", [cyl("disc", [0, 0, 0], .066, .21, LIGHT, axis="z"), cyl("notch", [0, 0, 0], .018, .4, LIGHT, axis="z", mode="sub", repeat=rad(6, .072, "z"))], rotate=[0, 0, 22]),
                                           cyl("heart", [0, 0, 0], .028, .26, GOLD, axis="z", round=.4)], at=[0, .35, 0]),
                            box("bud_link", [0, .47, 0], [.06, .09, .10], PALE),
                            leaf,
                            grp("scroll", [horn("frond", [.33, .285, 0], .088, .05, .024, -100, 70, .13, LIGHT),
                                           cyl("frond_curl", [.335, .335, 0], .034, .13, LIGHT, axis="z"),
                                           cyl("frond_eye", [.335, .335, 0], .013, .4, SHADE, axis="z", mode="sub")])], mirror="x")
    top = grp("Bearing", [box("pad", [0, .665, 0], [.46, .05, .24], DKW), masu("block", .34, .24, PALE, at=[0, .68, 0]),
                          box("slot", [0, .92, 0], [.5, .14, .14], SHADE, mode="sub")])
    about = ("Kaerumata. Mass: beam, one mirrored leg slab, bearing block. Cut: big cylinder gives the concave outer sweep, ellipse the hollow; gilt edge and bead follow both curves; "
             "pegged curled toes. Pierced centre in three depths: layered flower, veined leaves, leaf scrolls.")
    return about, [L("Wood", [beam, legs, carve, top], .8), L("Metal", gilt, .35, 1)]


def ranma_panel():
    W, H, T, F = 1.82, .50, .11, .07; DK = "#3a241a"
    frame = grp("Frame", [box("outer", [0, H/2, 0], [W-.008, H-.006, T], DK, round=.015),
                          box("opening", [0, H/2, 0], [W-2*F, H-2*F, 1], DK, mode="sub"),
                          box("step", [0, H/2, T/2], [W-.07, H-.07, .024], SHADE, mode="sub", mirror="z"),
                          box("mitre", [W/2-F/2, H-F/2, 0], [.008, .14, .3], SHADE, mode="seam", blend=.01, rotate=[0, 0, -45], mirror="x"),
                          box("mitre_low", [W/2-F/2, F/2, 0], [.008, .14, .3], SHADE, mode="seam", blend=.01, rotate=[0, 0, 45], mirror="x")])
    bead = grp("Bead", [box("outer", [0, H/2, 0], [W-2*F+.036, H-2*F+.036, T+.006], AGW, round=.02),
                        box("inner", [0, H/2, 0], [W-2*F-.004, H-2*F-.004, 1], AGW, mode="sub")])
    groove = lambda n, x, y, r: cyl(n, [x, y, 0], r, 1, SHADE, axis="z", mode="seam", blend=.013)
    clip = lambda c: box("inside", [0, H/2, 0], [W-2*F+.01, H-2*F+.01, 1], c, mode="intersect")
    # the great wave: front depth
    bx, by, hx, hy, R = -.63, .02, -.50, .24, .168
    def claw(a, k):
        u = lambda d: (math.cos(math.radians(d)), math.sin(math.radians(d)))
        x, y = hx+(R+.012)*u(a)[0], hy+(R+.012)*u(a)[1]
        return grp(f"claw{k}", [cyl("o", [x, y, 0], .040, .09, WHITE, axis="z"), cyl("i", [x+.022*u(a-105)[0], y+.022*u(a-105)[1], 0], .034, .3, WHITE, axis="z", mode="sub")])
    wave = grp("Great_wave", [cyl("mound", [bx, by, 0], .265, .10, LIGHT, axis="z", round=.05), cyl("rise", [-.66, .235, 0], .125, .09, LIGHT, axis="z", round=.05), box("root", [-.78, .17, 0], [.16, .24, .09], LIGHT),
                              groove("g1", bx, by, .215), groove("g2", bx, by, .155), groove("g3", bx, by, .095),
                              horn("crest", [hx, hy, 0], R, .04, .11, -30, 140, .105, LIGHT),
                              *[claw(a, k) for k, a in enumerate((48, 22, -4, -30))], clip(LIGHT)])
    sw = []
    for i, (x, r, d, c) in enumerate([(-.25, .14, .072, PALE), (-.03, .105, .09, LIGHT), (.20, .135, .068, PALE), (.45, .10, .09, LIGHT), (.70, .14, .07, PALE)]):
        sw += [cyl(f"mound{i}", [x, .06, 0], r, d, c, axis="z", round=.07), groove(f"g{i}a", x, .06, r*.72), groove(f"g{i}b", x, .06, r*.40)]
    swells = grp("Swells", sw+[clip(PALE)])
    def puffs(n, pts, d, c): return [cyl(f"{n}{i}", [x, y, 0], r, d, c, axis="z", round=.1) for i, (x, y, r) in enumerate(pts)]
    low = grp("Cloud_low", [box("base", [-.06, .262, 0], [.30, .075, .056], PALE, round=.8), *puffs("p", [(-.15, .29, .048), (-.07, .312, .062), (.02, .292, .048), (.17, .212, .044)], .056, PALE),
                            box("tail", [.11, .25, 0], [.18, .052, .05], PALE, round=.8, rotate=[0, 0, -18]), box("tail_left", [-.29, .262, 0], [.22, .05, .05], PALE, round=.8),
                            groove("c1", -.07, .312, .036), groove("c2", -.07, .312, .013), groove("c3", -.15, .29, .024)])
    high = grp("Cloud_high", [box("base", [.43, .305, 0], [.30, .072, .064], PALE, round=.8), *puffs("p", [(.37, .33, .052), (.455, .355, .06), (.535, .32, .042), (.45, .24, .05)], .064, PALE),
                              box("tail", [.70, .29, 0], [.32, .05, .056], PALE, round=.8), box("tail_left", [.27, .285, 0], [.16, .05, .056], PALE, round=.8, rotate=[0, 0, 20]),
                              groove("c1", .455, .355, .034), groove("c2", .455, .355, .012), groove("c3", .37, .33, .028), clip(PALE)])
    moon = grp("Moon", [cyl("disc", [.675, .342, 0], .09, .044, WHITE, axis="z"), groove("rim", .675, .342, .068)])
    hang = box("moon_tie", [.675, .425, 0], [.07, .03, .044], WHITE)
    fit = grp("Corner_fittings", [box("lo_h", [W/2-.085, .022, 0], [.17, .044, T+.02], GOLD, round=.1), box("lo_v", [W/2-.022, .086, 0], [.044, .17, T+.02], GOLD, round=.1),
                                  box("hi_h", [W/2-.085, H-.022, 0], [.17, .044, T+.02], GOLD, round=.1), box("hi_v", [W/2-.022, H-.085, 0], [.044, .17, T+.02], GOLD, round=.1),
                                  cyl("nail_lo", [W/2-.024, .024, 0], .014, T+.032, BRONZE, axis="z", round=.3), cyl("nail_hi", [W/2-.024, H-.024, 0], .014, T+.032, BRONZE, axis="z", round=.3)], mirror="x")
    about = ("Ranma transom, 1.82 m. Mass: mitred stepped frame with inner bead, gilt corner plates. One openwork scene in three depths: a great wave with five foam claws rising from the left, "
             "smaller swells running right, two cloud bands behind, a moon upper right; everything tied into the frame.")
    return about, [L("Wood", [frame, bead, wave, swells, low, high, moon, hang], .75), L("Metal", [fit], .35, 1)]


ALL = {"bracket_cluster": ("columns", bracket_cluster), "column_temple": ("columns", column_temple),
       "frog_leg_strut": ("columns", frog_leg_strut), "ranma_panel": ("interior", ranma_panel)}
if __name__ == "__main__":
    for i in sys.argv[1:] or ALL:
        cat, f = ALL[i]; d = ROOT/"japanese/architecture"/cat/i
        about, layers = f()
        n = max(int(p.stem[1:]) for p in (d/"candidates").glob("c*.json"))+1
        (d/"candidates"/f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02d}")
