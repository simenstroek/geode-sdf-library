"""AR02: redos of the First Nations fish platform, grease dish and fringed bag, and the Norse house kit.
Usage: python tools/designs/ar02.py type [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, almond, L
import fn03
from fn01 import paint, spl, tags
from fn03 import seg, M, cvx, rring, hoop, lash, disc, leaf


# ================================================================ PART 1
def salmon(n, i):
    """A split salmon lying open, flat in local x-y facing +z, head at -y."""
    SKIN, HEAD, FL, FAT = "#2f3d42", "#62767d", "#e4815a", "#f6b896"
    body = [(0, -.335), (.048, -.285), (.092, -.19), (.112, -.07), (.104, .06), (.070, .17), (.028, .245), (-.028, .245), (-.070, .17), (-.104, .06), (-.112, -.07), (-.092, -.19), (-.048, -.285)]
    flesh = [(.070, -.195), (.088, -.07), (.081, .055), (.052, .155), (.014, .232), (-.014, .232), (-.052, .155), (-.081, .055), (-.088, -.07), (-.070, -.195)]
    kids = [cvx("skin", body, .034, SKIN),
            cvx("head", [(0, -.327), (.043, -.280), (.074, -.215), (-.074, -.215), (-.043, -.280)], .042, HEAD),
            cvx("flesh", flesh, .046, FL),
            cvx("tail", [(-.026, .230), (.026, .230), (.108, .355), (-.108, .355)], .030, SKIN),
            cvx("fork", [(0, .285), (.075, .390), (-.075, .390)], .2, SKIN, mode="sub"),
            box("spine", [0, .02, .024], [.012, .40, .016], FAT, mode="sub"),
            grp("ribs", [box("r", [.040, 0, .024], [.058, .011, .014], FAT, mode="sub", rotate=[0, 0, 34]), box("l", [-.040, 0, .024], [.058, .011, .014], FAT, mode="sub", rotate=[0, 0, -34])],
                at=[0, .005, 0], mode="sub", repeat=lin(1, 5, 1, 0, .064, 0)),
            ball("eye", [.030, -.262, .020], [.026, .026, .018], "#e9e2c8", mirror="x"),
            ball("pupil", [.030, -.262, .029], [.013, .013, .010], "#141a1c", mirror="x")]
    return grp(n, kids)

def rack_fish_grill():
    about, tg, layers = fn03.rack_fish_grill()
    H = .50
    fish = [grp(f"fish{i}", [grp("flat", [salmon("s", i)], rotate=[-90, 0, 0])], at=[x, H+.097, (.015, -.025, .02, -.02)[i]], rotate=[0, (4, -5, 2, -4)[i], 0]) for i, x in enumerate((-.44, -.147, .147, .44))]
    about = ("Mass: a low platform of four posts, two long rails and two end poles lashed to them, eight grill sticks laid across. Added: four split salmon lying open and flat, "
             "pink flesh up with spine and rib cuts, a dark skin edge, head with eyes and a forked tail.")
    return about, tg, layers[:2] + [L("Fish", fish, .45)]


def dish_grease():
    W, WI, WD = "#a4673a", "#bd7f4a", "#6a3d1e"
    def plate(n, pts, y, t, c, **k): return grp(n, [cvx("p", pts, t, c)], at=[0, y, 0], rotate=[-90, 0, 0], **k)
    handle = grp("handle", [plate("root", [(.10, -.070), (.150, -.058), (.197, -.034), (.197, .034), (.150, .058), (.10, .070)], .088, .036, W),
                            plate("end", [(.188, -.034), (.232, -.054), (.236, -.046), (.236, .046), (.232, .054), (.188, .034)], .090, .032, W, blend=.014),
                            spl("web", [(.135, .058, 0, .042), (.170, .075, 0, .022), (.205, .085, 0, .010)], W, blend=.025)], blend=.028, mirror="x")
    mass = grp("block", [ball("hull", [0, .090, 0], [.345, .208, .222], W), handle])
    cuts = [box("top_cut", [0, .205, 0], [.7, .2, .4], WI, mode="sub"),
            box("foot_cut", [0, -.09, 0], [.7, .2, .4], W, mode="sub"),
            ball("hollow", [0, .122, 0], [.280, .172, .168], WI, mode="sub"),
            spl("lip_line", [(.156*math.cos(a), .105, .097*math.sin(a), .0062) for a in np.linspace(0, 2*math.pi, 41)], WD, mode="sub")]
    about = ("Mass: one block carved to a deep oval bowl whose two ends flow out, without a joint, into flat waisted handles level with the rim. Flat foot, hollowed, "
             "a fine line cut round the lip. Empty, with a socket for grease.")
    return about, tags("dish", ["grease dish", "wooden bowl", "two handled dish", "feast dish", "serving bowl"], "surface", {"Wood": M("cedar")},
                       sockets={"grease": {"for": "oil", "at": [0, .08, 0], "size": .22}}), [L("Wood", [mass]+cuts, .3)]


def bag_beaded_fringed():
    HIDE, HD, TH = "#c99546", "#93662a", "#b98a40"
    CY = .195
    outline = grp("u", [box("upper", [0, .262, 0], [.236, .134, .2], HIDE), cyl("lower", [0, CY, 0], .121, .2, HIDE, axis="z"),
                        box("neck", [0, .352, 0], [.222, .060, .2], HIDE)])
    pillow = ball("pillow", [0, .200, 0], [.40, .47, .086], HIDE, mode="intersect")
    skin = [outline, pillow]
    hem = [grp("hem", [box("h", [0, .356, 0], [.230, .058, .030], HIDE, round=.25),
                       *[cyl(f"dip{i}", [x, .385+.050, 0], .057, .2, HIDE, axis="z", mode="sub") for i, x in enumerate((-.0575, 0, .0575))],
                       *[seg(f"fold{i}", (x, .335, s*.020), (x*1.05, .395, s*.020), .0075, HD, mode="sub") for i, x in enumerate((-.0575, 0, .0575)) for s in (1,)]])]
    casing = [seg("cord_f", (-.117, .330, .027), (0, .323, .040), .0062, HD), seg("cord_f2", (.117, .330, .027), (0, .323, .040), .0062, HD),
              seg("cord_b", (-.117, .330, -.027), (.117, .330, -.027), .0062, HD), ball("bow", [0, .323, .041], [.022, .018, .014], HD)]
    pts = [(.108, .330, .022), (.140, .322, .010), (.158, .296, .006), (.163, .262, .006), (.160, .232, .006)]
    string = grp("drawstring", [*[seg(f"c{i}", a, b, .0055, HD, round=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))],
                                ball("knot", [.160, .231, .006], [.022, .024, .022], TH),
                                *[seg(f"t{i}", (.160, .230, .006), (x, y, .006), .0046, TH) for i, (x, y) in enumerate(((.146, .178), (.160, .172), (.176, .180)))]], mirror="x")
    fr = []
    starts = [((.116, y), (.55, -1)) for y in (.245, .228, .211)]
    for i in range(16):
        a = math.radians(-88+88*(15-i)/15*1.0) if False else math.radians(-2-86*i/15)
        p = (.114*math.cos(a), CY+.114*math.sin(a)); d = (math.cos(a)*.55, math.sin(a)*.55-1)
        starts.append((p, d))
    for i, ((x, y), d) in enumerate(starts):
        u = np.array(d, float); u /= np.linalg.norm(u)
        ln = .066 + .006*(i % 2)
        x1, y1 = x+u[0]*ln, y+u[1]*ln
        fr.append(seg(f"f{i}", (x, y, 0), (x1, max(.006, y1), 0), .0052, TH if i % 2 else HIDE, round=.3, mirror="x"))
    fr.append(seg("f_mid", (0, .08, 0), (0, .007, 0), .0052, HIDE))
    welt = [spl("welt", [(.116*math.cos(t), CY+.116*math.sin(t), 0, .0105) for t in np.linspace(math.pi, 2*math.pi, 25)], HD)]
    RD, BL, GR, WH, YE = "#a92f2a", "#8fa8d8", "#2f7a50", "#ece6d4", "#d9a62e"
    def layer(n, shapes, c, rise): return paint(n, skin, shapes, c, rise)
    def petals(n, x, y, k, r, w, ln, c, a0=90):
        return grp(n, [almond(f"p{i}", [x+r*math.cos(math.radians(a0+360*i/k)), y+r*math.sin(math.radians(a0+360*i/k)), 0], w, ln, .4, c, rotate=[0, 0, a0+360*i/k-90]) for i in range(k)])
    def stem(n, pts): return grp(n, [seg(f"s{i}", (*a, .05), (*b, .05), .0045, GR, round=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
    green = [grp("g", [stem("st", [(.020, .165), (.050, .160), (.068, .180), (.072, .210), (.072, .250)]),
                       leaf("a", .048, .208, .052, .022, -55, GR), leaf("b", .091, .228, .050, .022, 40, GR), leaf("c", .050, .137, .048, .022, 65, GR), leaf("d", .082, .162, .042, .019, 125, GR)], mirror="x")]
    beads = [layer("green", green, GR, .0035),
             layer("red", [petals("red", 0, .165, 5, .025, .0165, .025, RD), disc("redc", 0, .165, .012, RD)], RD, .006),
             layer("blue", [grp("b", [petals("blue", .072, .272, 7, .020, .0075, .018, BL)], mirror="x")], BL, .006),
             layer("white", [disc("w", 0, .165, .012, WH), grp("c", [disc("d", .072, .272, .009, YE)], mirror="x")], WH, .0095)]
    about = ("Mass: one flat soft hide pouch, U-shaped with bulging faces and pinched edges, a welt round the bottom and a thin wavy top hem. Added: a thin drawstring tied in front, "
             "its ends hanging in tassels, a fine cut fringe. Beadwork: one red flower, two blue daisies, green stems and leaves.")
    return about, tags("bag", ["beaded bag", "fringed bag", "pouch", "medicine bag", "purse"], "surface", {"Leather": M("leather", hollow=True), "Beads": M("glass")}), \
        [L("Leather", skin+hem+casing+[string]+fr+welt, .85), L("Beads", beads, .35)]


TYPES = {"rack_fish_grill": "first_nations/props/camp", "dish_grease": "first_nations/props/kitchen", "bag_beaded_fringed": "first_nations/props/clothing"}


def main(names):
    memo = ROOT / "_scratch/ar02/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in names:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
    print(" ".join(f"{TYPES[t]}/{t}:{nums[t]}" for t in names))


if __name__ == "__main__":
    main(sys.argv[1:] or list(TYPES))
