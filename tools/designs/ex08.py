"""EX08: Maori statues, buildings, garden things, plants; First Nations kayak, lamp, cedar, bannock.
Usage: python tools/designs/ex08.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he01 import view, spl, R, curve, frame as fr
from he02 import W, WD, WM, smooth, offset, spiral, scaled
from he05 import WL, meander, Skin
from he07 import groove, relief
from he15 import double
from he18 import small_face, thatch, lashes
from na05 import twist as _twist
def twist(*a, **k):
    r = _twist(*a, **k); return r if isinstance(r, list) else [r]
from ex03 import chunk, kumara, rod, aim, kete, tags, M, V, prism

STONE, STONE_D, STONE_L, BASALT = "#8f8d84", "#66655f", "#a7a497", "#5f635f"
SOIL, SOIL_D, SOIL_L = "#6d4a31", "#4a3220", "#86603e"
ROPEC, ROPED = "#b0905c", "#8a6c40"
LEAF, LEAF_D, LEAF_L = "#4f7d35", "#35602e", "#6f9a44"
PAUA, PAUA_D = "#3fa7a0", "#16262c"
CARVE = {"material": "lumber", "finish": ["carved"]}
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)

def eye(n, x, y, z, r, mirror="z", d=.035):
    """Paua eye: shell disc with a dark pupil, its front face at z."""
    k = dict(mirror=mirror) if mirror else {}
    return [cyl(n, [x, y, z-d/2], r, d, PAUA, axis="z", round=.35, **k), cyl(n+"_p", [x, y, z-.004], r*.45, .02, PAUA_D, axis="z", round=.4, **k)]
def eye_ring(n, x, y, z, r, c=WL, d=.05, mirror="z"):
    k = dict(mirror=mirror) if mirror else {}
    return grp(n, [cyl("o", [0, 0, 0], r*1.55, d, c, axis="z", round=.5), cyl("i", [0, 0, 0], r*1.02, d*3, WD, axis="z", mode="sub")], at=[x, y, z-d/2], **k)


# ================================================================ 1 whale rider
def statue_whale_rider():
    body = [spl("body", [(-.66, .66, 0, .048), (-.52, .50, 0, .085), (-.30, .43, 0, .165), (.02, .44, 0, .235), (.34, .46, 0, .250), (.56, .47, 0, .225)], W, 0),
            ball("head", [.55, .46, 0], [.56, .47, .46], W, blend=.06), ball("jaw", [.50, .355, 0], [.50, .25, .36], W, blend=.04)]
    s = Skin(list(body), view([0, 0, 0]))
    g = lambda n, pts, w=.024, **k: groove(s, n, pts, w, WD, mirror="z", r=.016, **k)
    mouth = smooth([(.775, .405), (.68, .375), (.56, .365), (.46, .385), (.40, .425)], 3)[:-1]+spiral(.385, .465, .045, .008, 1.3, -70, 1, per=10)
    carve = [g("mouth", mouth, .030), relief(s, "lip", offset(mouth[:9], -.036), r=.022, h=.016, mirror="z", c=WL), g("throat0", smooth([(.70, .300), (.55, .268), (.38, .262), (.24, .280)], 3), .018),
             g("throat1", smooth([(.60, .245), (.46, .228), (.33, .232)], 3), .018)]
    flank = double(.04, .455, .130, 1.25, 150, -1, .0, a=[(-.30, .46, 0), (-.20, .555, 0)], b=[(.27, .43, 0), (.31, .53, 0), (.26, .60, 0)])
    flank = [(x, y) for x, y, _ in flank]
    carve += [g("flank", flank, .030, taper=2), g("tail_koru", smooth([(-.56, .52), (-.46, .47), (-.36, .47)], 3)[:-1]+spiral(-.30, .435, .070, .012, 1.4, 130, -1, per=10), .022),
              g("back_line", [(-.45, .55), (-.30, .585), (-.18, .59)], .02)]
    for i, x in enumerate((-.19, -.15, -.11)): carve.append(g(f"notch{i}", [(x-.02, .275+i*.004), (x, .31), (x+.03, .34)], .020, taper=False))
    p, n = s.at(.565, .505, 0); ez = float(p[2])
    eyes = eye_ring("ring", .565, .505, ez+.022, .036, d=.06)
    brow = relief(s, "brow", smooth([(.47, .545), (.55, .59), (.64, .565), (.69, .515)], 3), r=.024, h=.018, mirror="z", c=WL)
    fins = [grp("flipper", [almond("fin", [0, 0, 0], .065, .19, .05, WL, rotate=[0, 0, 58], round=.3), rod("rib", (.13, .085, .028), (-.12, -.07, .028), .012, WD, mode="sub")], at=[.14, .28, .255], mirror="z")]
    fluke = grp("flukes", [grp("fluke", [prism("blade", [(.03, 0), (-.05, .02), (-.17, .24), (-.05, .26), (.05, .12)], .045, W)], rotate=[90, 0, 0], mirror="z"),
                           rod("vein", (.02, .024, 0), (-.11, .024, .22), .011, WD, mode="sub", mirror="z"), rod("vein2", (.02, .024, 0), (-.05, .024, .24), .011, WD, mode="sub", mirror="z")],
                 at=[-.655, .665, 0], rotate=[0, 0, -28])
    rw = WL
    ride = [spl("torso", [(.02, .69, 0, .095), (.015, .80, 0, .085), (.035, .91, 0, .112)], rw, 0), ball("shoulders", [.035, .915, 0], [.15, .12, .30], rw, blend=.04), ball("hips", [.01, .69, 0], [.21, .15, .25], rw, blend=.03),
            spl("leg", [(.02, .69, .09, .068), (.17, .66, .20, .054), (.195, .57, .245, .048), (.11, .44, .255, .036)], rw, .02, mirror="z"), ball("foot", [.13, .425, .262], [.13, .06, .07], rw, mirror="z", blend=.02),
            spl("arm", [(.03, .925, .14, .056), (.075, .81, .195, .045), (.18, .765, .135, .036), (.255, .725, .060, .033)], rw, .012, mirror="z"),
            *[spl(f"finger{i}", [(.25, .725, .055+i*.024, .017), (.29, .70, .05+i*.026, .015), (.29, .665, .045+i*.026, .013)], rw, 0, mirror="z") for i in (-1, 0, 1)],
            spl("neck", [(.04, .94, 0, .062), (.06, 1.02, 0, .062)], rw, .02), ball("skull", [.055, 1.11, 0], [.235, .265, .235], rw, blend=.015)]
    fw, fe = small_face("face", .235, [0, 0, 0])
    face = grp("Face", [fw], at=[.115, .975, 0], rotate=[0, 90, 0]); face_e = grp("Face_eyes", [fe], at=[.115, .975, 0], rotate=[0, 90, 0])
    trim = [spl("knot_stem", [(.03, 1.22, 0, .040), (.01, 1.27, 0, .030)], rw), ball("topknot", [.005, 1.295, 0], [.105, .085, .095], rw),
            cyl("hair_tie", [.012, 1.262, 0], .045, .020, WD, round=.4),
            grp("shoulder_spiral", [spl("sp", [(x, y, 0, .011) for x, y in spiral(.035, .905, .048, .008, 1.6, 90, 1)], WD, mode="sub")], at=[0, 0, .150], mirror="z"),
            spl("hair", [(.02, 1.20, .112, .012), (-.04, 1.13, .11, .012), (-.045, 1.02, .085, .012)], WD, mode="sub", mirror="z"),
            spl("hair2", [(-.01, 1.235, .060, .012), (-.075, 1.14, .065, .012), (-.075, 1.04, .05, .012)], WD, mode="sub", mirror="z"),
            cyl("waist", [.015, .725, 0], .118, .045, WD, round=.4)]
    saddle = [box("saddle", [.02, .225, 0], [.60, .16, .28], WM, round=.12), box("saddle_cut", [.02, .225, 0], [.36, .08, .5], WD, mode="sub", round=.3)]
    ground = [box("plinth", [-.02, .075, 0], [1.44, .15, .46], WM, round=.08), box("cap", [-.02, .148, 0], [1.50, .035, .50], W, round=.3)]
    waves = [spl(f"wave{i}", [(px, py, .232, .016) for px, py in [(x-.12, .035), (x-.075, .09)]+spiral(x+.01, .072, .048, .007, 1.45, 150, -1, per=10)], WL, mirror="z") for i, x in enumerate((-.57, -.29, -.01, .27, .55))]
    about = "Mass: a sperm whale carved from one log, head and body blended, tail stock curled up into flukes, on a saddle over a plinth. Cut: mouth line that rolls into a spiral, throat grooves, double spiral on the flank, koru on the tail, veins in the flukes. Added: brow, lip and flipper relief, paua eyes, a rider astride with a carved face, topknot and hands gripping the back; koru waves along the plinth. Mirror z."
    tg = tags("statue", ["whale rider", "paikea", "carved whale", "whale carving", "gable figure", "tekoteko"], {"Wood": CARVE, "Shell": M("shell")}, depicts="whale_rider", setting=["town", "shrine"])
    wood = [*ground, *waves, *saddle, grp("Whale", body+[brow, eyes, *carve]), *fins, fluke, grp("Rider", ride+trim+[face])]
    return about, tg, [L("Wood", wood, .55), L("Shell", eye("eye", .565, .505, ez+.014, .037)+[face_e], .25)]


# ================================================================ 2 manaia panel
def carving_manaia_door():
    D = .115
    def st(n, pts, c=W, blend=.015): return spl(n, [(x, y, 0, r) for x, y, r in pts], c, blend)
    fig = [ball("head", [-.085, 1.075, 0], [.25, .25, .30], W),
           st("upper", [(-.09, 1.17, .075), (.07, 1.215, .058), (.19, 1.17, .046), (.245, 1.08, .034), (.215, 1.025, .022)]),
           st("lower", [(-.08, .995, .058), (.06, .955, .042), (.18, .935, .032), (.255, .985, .026), (.315, 1.015, .022)]),
           st("tongue", [(-.04, 1.075, .030), (.09, 1.085, .026), (.16, 1.045, .024), (.14, .99, .022), (.11, .965, .02)], WL),
           st("crest", [(-.13, 1.16, .06), (-.205, 1.24, .045), (-.16, 1.305, .038), (-.07, 1.285, .030), (-.075, 1.245, .022)]),
           st("tip", [(.205, 1.17, .04), (.30, 1.20, .03), (.34, 1.19, .028)]),
           st("neck", [(-.11, 1.02, .080), (-.16, .92, .075), (-.175, .80, .085), (-.155, .66, .090), (-.055, .545, .095), (.025, .455, .095)]),
           st("back_fin", [(-.19, .89, .05), (-.27, .935, .032), (-.33, .90, .024)]), st("back_fin2", [(-.20, .71, .05), (-.27, .69, .035), (-.33, .725, .028)]),
           st("arm", [(-.15, .84, .060), (-.02, .715, .050), (.11, .735, .045), (.175, .83, .036)]),
           st("f1", [(.17, .82, .030), (.155, .90, .022), (.11, .945, .020)]), st("f2", [(.18, .82, .028), (.215, .895, .020), (.205, .945, .018)]), st("f3", [(.18, .81, .028), (.255, .845, .020), (.31, .835, .020)]),
           st("thigh", [(.02, .46, .090), (.165, .545, .062), (.225, .525, .050)]), st("shin", [(.225, .525, .048), (.20, .39, .043), (.14, .27, .037), (.16, .19, .035)]),
           st("toe1", [(.155, .20, .030), (.24, .18, .023), (.315, .215, .022)]), st("toe2", [(.155, .19, .030), (.20, .135, .024), (.215, .105, .022)]), st("toe3", [(.14, .20, .028), (.07, .135, .022), (.05, .105, .02)]),
           st("tail", [(-.02, .45, .075), (-.15, .42, .060), (-.255, .345, .048), (-.25, .22, .042), (-.155, .165, .036), (-.085, .22, .030), (-.105, .29, .026), (-.155, .285, .022)]),
           st("tail_foot", [(-.20, .17, .035), (-.24, .11, .028)]), st("tail_side", [(-.25, .345, .035), (-.33, .385, .028)]), st("knee_side", [(.22, .53, .035), (.33, .58, .028)]),
           st("hip_strut", [(.03, .43, .040), (.00, .33, .030), (.04, .28, .024), (.14, .30, .024)])]
    flat = box("faces", [0, .71, 0], [.68, 1.20, D], W, mode="intersect", round=.06)
    z = D/2
    def cut(n, pts, r=.012, taper=True):
        m = len(pts); return spl(n, [(x, y, z+(.004 if taper and i in (0, m-1) else -.002), r) for i, (x, y) in enumerate(pts)], WD, mode="sub", mirror="z")
    def line(path): return [(x, y) for x, y, _ in path]
    C = [cut("hip", line(double(-.035, .525, .070, 1.15, 40, 1, 0, a=[(-.13, .66, 0)], b=[(.075, .50, 0), (.17, .53, 0)])), .011),
         cut("shoulder", line(double(-.145, .83, .058, 1.1, 100, -1, 0, a=[(-.165, .93, 0)], b=[(-.155, .72, 0), (-.13, .64, 0)])), .011),
         cut("upper_l", [(-.04, 1.185), (.07, 1.215), (.17, 1.18), (.232, 1.095)]), cut("lower_l", [(-.04, .985), (.07, .952), (.17, .935), (.235, .97)]),
         cut("arm_l", [(-.09, .78), (-.01, .72), (.09, .73), (.14, .775)]), cut("shin_l", [(.205, .50), (.19, .40), (.14, .29)]),
         cut("tail_l", [(-.10, .425), (-.20, .39), (-.25, .31), (-.235, .22), (-.165, .172), (-.11, .21)], .011),
         cut("crest_l", [(-.15, 1.175), (-.20, 1.24), (-.16, 1.295), (-.09, 1.28)], .011)]
    for i, (x, y, dx, dy) in enumerate(((.02, 1.208, .02, .04), (.075, 1.212, .02, .04), (.13, 1.197, .03, .035), (.19, 1.16, .04, .022), (-.165, .77, .05, .01), (-.155, .71, .05, .015), (-.11, .615, .045, .03), (.02, .955, .012, -.035), (.075, .94, .012, -.035))):
        C.append(cut(f"nt{i}", [(x-dx, y-dy), (x+dx*.6, y+dy*.6)], .0105, False))
    ring = eye_ring("eye_ring", -.075, 1.11, z+.018, .042, d=.05)
    brow = spl("brow", [(x, y, z+.0, .024) for x, y in smooth([(-.19, 1.08), (-.155, 1.165), (-.07, 1.20), (.005, 1.155), (.04, 1.105)], 3)], WL, mirror="z")
    nose = [cyl("nostril", [.165, 1.145, 0], .016, .4, WD, axis="z", mode="sub")]
    def bar(n, c, size): return box(n, c, size, W, round=.12)
    frame = [bar("left", [-.355, .72, 0], [.095, 1.35, .14]), bar("right", [.355, .72, 0], [.095, 1.35, .14]), bar("top", [0, 1.365, 0], [.80, .11, .14]), bar("sill", [0, .085, 0], [.80, .13, .14]),
             box("foot", [0, .02, 0], [.86, .045, .22], WM, round=.25)]
    for n, pts in (("fl", [(-.355, .16), (-.355, 1.30)]), ("fr", [(.355, .16), (.355, 1.30)]), ("ft", [(-.36, 1.368), (.36, 1.368)]), ("fs", [(-.36, .09), (.36, .09)])):
        P = smooth([pts[0], ((pts[0][0]+pts[1][0])/2, (pts[0][1]+pts[1][1])/2), pts[1]], 8)
        frame.append({**spl(n+"_n", [(x, y, .072, .0115) for x, y in meander(P, .027, .075, .7)], WD, mode="sub", mirror="z"), "curvature": 0})
    frame += [cyl("corner", [.355, 1.365, 0], .040, .18, WL, axis="z", round=.3, mirror="x"), cyl("corner_low", [.355, .085, 0], .040, .18, WL, axis="z", round=.3, mirror="x")]
    about = "Mass: a pierced panel, one bird-headed figure in profile cut from a single slab inside a frame: hooked beak with a tongue, crest, three-fingered hand to the mouth, bent leg, curled tail, touching the frame wherever it can. Cut: double spirals at hip and shoulder, grooves down every limb, notches on beak and back, rauponga notches round the frame. Added: brow, raised eye ring, paua eye. Both faces alike (mirror z)."
    tg = tags("carving", ["manaia", "carved panel", "door panel", "wood carving", "bird headed figure", "lintel art"], {"Wood": CARVE, "Shell": M("shell")}, depicts="manaia", setting=["town", "shrine"], style=["ornate"])
    wood = [grp("Figure", [*fig, flat, brow, ring, *C, *nose]), grp("Frame", frame)]
    return about, tg, [L("Wood", wood, .55), L("Shell", eye("eye", -.075, 1.11, z+.014, .043), .25)]


def storage_pit_kumara():
    A = 38.0; tn = math.tan(math.radians(A)); cs = math.cos(math.radians(A)); hw = 1.45; run = hw/cs; yr = .18+hw*tn; z0, z1 = -1.40, .95; th = .22
    rn = random.Random(5)
    roof, top = thatch("Thatch", yr, A, run, z0, z1, th, 4, .15)
    poles, ties = lashes("Roof_poles", top, A, run, z0, z1, th, [run*.22, run*.50], .15, 6)
    cross = [grp("cross", [rod("a", (-.20, -.14, 0), (.17, .24, 0), .032, "#6e4a2c", round=.3), rod("b", (.20, -.14, 0), (-.17, .24, 0), .032, "#6e4a2c", round=.3)], at=[0, top+.12, z]) for z in (z1-.08, z0+.08)]
    soil = []
    for s in (1, -1):
        soil.append(spl(f"bank{s}", [(s*1.46, .05, -1.40, .32), (s*1.56, .16, -.6, .46), (s*1.54, .18, .35, .48), (s*1.38, .10, .98, .36), (s*1.10, .0, 1.34, .18)], SOIL, 0))
        for i in range(9):
            z = -1.35+i*.30+rn.uniform(-.08, .08); d = rn.uniform(.28, .46)
            soil.append(ball(f"clod{s}{i}", [round(s*(1.62+rn.uniform(-.10, .14)), 3), round(rn.uniform(.10, .30), 3), round(z, 3)], [d, d*.7, d*1.1], [SOIL, SOIL_L, SOIL_D][i % 3], blend=.08))
    soil.append(box("path", [0, .015, 1.28], [1.05, .05, .72], SOIL_D, round=.6))
    soil.append(box("ground", [0, -1, 0], [8, 2, 8], SOIL_D, mode="sub"))
    grass = []
    for s in (1, -1):
        for i in range(14):
            z = -1.30+i*.19+rn.uniform(-.05, .05); x = s*(1.68+rn.uniform(-.14, .18)); y = .60-abs(x*s-1.60)*.6-(.14 if z > .8 or z < -1.2 else 0)
            grass.append(grp(f"tuft{s}{i}", [spl("blade", [(0, -.14, 0, .040), (.05, .07, 0, .028), (.14, .15, 0, .010)], [LEAF, LEAF_L, "#8a9a45"][i % 3], repeat=rad(6, .015))], at=[round(x, 3), round(y, 3), round(z, 3)], rotate=[0, rn.randrange(70), 0]))
    zf = z1-.20
    under = lambda s: grp(f"under{s}", [box("u", [0, -1.5, 0], [6, 3, 3], W, rotate=[0, 0, s*A])], at=[0, yr+.02, zf], mode="intersect")
    def gable(n, z, door):
        k = [box("planks", [0, yr/2, z], [2*hw-.5, yr+.1, .10], "#8a5a36"), box("seam", [0, yr/2, z+.05], [.014, yr*2, .05], WD, mode="sub", repeat=lin(11, 1, 1, .2)), under(1), under(-1)]
        if door: k.append(box("doorway", [0, .36, z], [.50, .70, .4], WD, mode="sub"))
        return grp(n, k)
    wood = [gable("Front", zf, True), gable("Back", z0+.14, False), box("dark", [0, .36, zf-.09], [.60, .74, .05], "#241610"),
            box("jamb", [.31, .37, zf+.05], [.12, .76, .13], W, round=.1, mirror="x"), box("lintel", [0, .78, zf+.06], [.92, .13, .16], W, round=.1), box("sill", [0, .045, zf+.09], [.84, .10, .22], W, round=.2),
            box("collar", [0, 1.02, zf+.04], [1.0, .09, .10], W, round=.2), cyl("king", [0, 1.14, zf+.05], .05, .34, W), poles, *cross]
    for s in (1, -1):
        wood.append(grp(f"barge{s}", [box("board", [run/2, th*.35, 0], [run, .13, .09], "#7a4a2c", round=.15)], at=[0, yr, z1-.12], rotate=[0, 0, -A] if s == 1 else [0, 180, A]))
    door = [box("leaf", [.20, .38, zf+.085], [.40, .66, .05], "#a06a3e", round=.08), box("rail", [.20, .38, zf+.115], [.34, .065, .035], WL, round=.3, repeat=lin(1, 2, 1, 0, .38)),
            box("pull", [.07, .38, zf+.12], [.045, .14, .05], WD, round=.4)]
    stones = [chunk(f"stone{i}", [x, .07, z], [.22, .16, .20], [STONE_D, BASALT, STONE][i % 3], rn, 5, .4, rot=rn.randrange(180)) for i, (x, z) in enumerate(((-.66, 1.10), (.68, 1.12), (-.62, 1.40), (.64, 1.43), (-1.50, 1.05), (1.52, 1.02)))]
    about = "Mass: a low steep thatched gable over a sunk store, its eaves buried in two banks of earth. Cut: plank joints, a tiny doorway, combed and ragged thatch. Added: roof poles lashed at the ridge with crossed stick ends, bargeboards, jambs, lintel and collar beam, a sliding door half open, clods and grass tufts on the banks, a trodden path edged with stones."
    tg = tags("storehouse", ["rua kumara", "kumara pit", "root cellar", "storage pit", "food store", "pit house"], {"Thatch": M("thatch"), "Rope": M("rope"), "Soil": M("soil"), "Grass": M("grass"), "Wood": M("lumber"), "Stone": M("stone"), "Wood_door": M("lumber")}, setting=["village", "farm"],
              parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": [.20, .06, round(zf+.085, 3)], "axis": [1, 0, 0]}})
    tg["layers"]["Soil"]["hollow"] = True
    return about, tg, [L("Thatch", roof, .95), L("Rope", [ties], .9), L("Soil", soil, 1.0), L("Grass", grass, .85), L("Wood", wood, .7), L("Stone", stones, .9), L("Wood_door", door, .65)]


# ================================================================ 4 cooking house
def cooking_house():
    A = 33.0; tn = math.tan(math.radians(A)); cs = math.cos(math.radians(A)); wx, wy = 1.40, 1.55; yr = wy+wx*tn; zb, zf = -1.55, 1.55; th = .24; run = (wx+.36)/cs
    rn = random.Random(12)
    roof, top = thatch("Thatch", yr, A, run, zb, zf, th, 4, .17)
    poles, ties = lashes("Roof_poles", top, A, run, zb, zf, th, [run*.36, run*.74], .17, 5)
    wood = [poles]
    for i, z in enumerate((1.28, -1.28, 0)):
        wood.append(cyl(f"post{i}", [wx, wy/2, z], .095, wy, W, round=.1, mirror="x"))
    wood += [cyl("plate", [wx, wy, 0], .085, 3.0, W, axis="z", round=.2, mirror="x"), cyl("tie_f", [0, wy+.02, 1.28], .075, 2*wx+.2, W, axis="x", round=.2), cyl("tie_b", [0, wy+.02, -1.28], .075, 2*wx+.2, W, axis="x", round=.2),
             cyl("ridge_beam", [0, yr-.06, 0], .09, 3.0, W, axis="z", round=.2), cyl("king", [0, (wy+yr)/2, 1.28], .065, yr-wy, W), cyl("king_b", [0, (wy+yr)/2, -1.28], .065, yr-wy, W),
             rod("knee_f", (wx, wy-.45, 1.28), (wx-.45, wy, 1.28), .05, W, mirror="x"),
             grp("Rafters", [grp("turned", [cyl("rafter", [run*.47, -.05, 0], .055, run*.94, WM, axis="x", repeat=lin(1, 1, 3, 0, 0, 1.28))], rotate=[0, 0, -A])], at=[0, yr, 0], mirror="x")]
    cols = ["#7a4a2c", "#8a5a36", "#6b3f25"]
    for i in range(6):
        y = .085+i*.158
        wood.append(cyl(f"back{i}", [rn.uniform(-.03, .03), y, -1.30], .086, 2*wx+.34+(.1 if i % 2 else 0), cols[i % 3], axis="x", round=.2))
        for s in (1, -1):
            wood.append(cyl(f"side{s}{i}", [s*wx, y+.079, -.62+rn.uniform(-.02, .02)], .086, 1.62+(.1 if i % 2 else 0), cols[(i+1) % 3], axis="z", round=.2))
    hx, hz = .10, .30
    stones = [chunk(f"hearth{i}", [hx+.42*math.cos(a), .09, hz+.42*math.sin(a)], [.22, .17, .19], [STONE_D, BASALT, STONE][i % 3], rn, 5, .45, rot=-math.degrees(a)+90) for i, a in enumerate(np.linspace(0, 2*math.pi, 11)[:-1])]
    coals = [cyl("ash", [hx, .055, hz], .36, .05, "#4a4440", round=.6)]+[rod(f"char{i}", (hx+.28*math.cos(a), .10, hz+.28*math.sin(a)), (hx-.05*math.cos(a), .15, hz-.05*math.sin(a)), .045, "#2e2621", round=.4) for i, a in enumerate((.4, 1.9, 3.5, 5.0))]
    floor = [box("floor", [0, .02, 0], [2*wx+.3, .05, 2.85], SOIL, round=.3)]
    about = "Mass: an open-fronted shelter, two thick thatch slopes on posts and a ridge beam. Repeats: stacked wall logs round the back half with their ends crossing at the corners, rafters, thatch courses, rope ties. Added: a ring of hearth stones round ash and charred sticks (smoke socket above). Unlit."
    tg = tags("kitchen", ["cooking house", "kauta", "cooking shelter", "cookhouse", "outdoor kitchen", "hut"], {"Thatch": M("thatch"), "Wood": M("lumber"), "Rope": M("rope"), "Stone": M("stone"), "Charcoal": M("charcoal"), "Soil": M("soil")}, setting=["village", "camp", "kitchen"],
              sockets={"smoke": {"for": "smoke", "at": [hx, .24, hz], "size": .35}})
    return about, tg, [L("Thatch", roof, .95), L("Wood", wood, .75), L("Rope", [ties], .9), L("Stone", stones, .9), L("Charcoal", coals, .9), L("Soil", floor, 1.0)]


# ================================================================ 5 mauri stone
def stone_mauri_garden():
    rn = random.Random(4); C, CD, CL = "#6d6f69", "#3f413c", "#83857d"
    base = [ball("low", [0, .17, -.01], [.44, .50, .34], C), ball("head", [0, .42, -.005], [.36, .38, .30], C, blend=.07), ball("crown", [-.02, .53, -.02], [.24, .20, .22], C, blend=.05)]
    cuts = []
    for i, d in enumerate(((1, .25, .15), (-1, .1, .25), (.55, .75, -.3), (-.45, .8, -.2), (.2, .1, -1), (-.7, .0, -.7), (.8, -.1, -.6), (0, 1, .1), (.85, .3, .5), (-.8, .35, .55))):
        d = unit(d); cen = V(0, .33, -.01); ext = math.sqrt((d[0]*.20)**2+(d[1]*.30)**2+(d[2]*.16)**2)*(.90+rn.uniform(0, .05))
        cuts.append(box(f"plane{i}", R(cen+d*(ext+.2)), [.8, .8, .4], C, mode="sub", rotate=fr(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)), blend=.012))
    stone = base+cuts
    s = Skin(stone, view([0, 0, 0]))
    brow = smooth([(0, .445), (.04, .478), (.09, .485), (.125, .455)], 3)
    M_ = [s.blob("socket", .062, .418, .012, [.105, .082, .07], CD, mode="sub", blend=.012),
          s.lay("brow", brow, .028, .004, C, .014),
          s.lay("nose", [(0, .455), (0, .40), (0, .345)], [.020, .024, .034], [.004, .014, .014], C, .016, mirror=None),
          s.lay("lip", [(0, .300), (.045, .305), (.085, .285), (.080, .250), (.035, .232), (0, .232)], .021, .004, C, .010),
          s.lay("mouth", [(0, .268), (.040, .270), (.068, .262)], .019, .008, CD, mode="sub")]
    p, _ = s.at(.060, .418, -.012)
    lids = [ball("eyeball", R(p), [.062, .040, .044], CL, mirror="x"), rod("slit", (p[0]-.03, p[1], p[2]+.024), (p[0]+.03, p[1]+.004, p[2]+.022), .0095, CD, mode="sub", mirror="x")]
    k = Skin(base+cuts+M_, view([0, 0, 0]))
    carve = [groove(k, "cheek", smooth([(.050, .355), (.095, .345), (.135, .31)], 3), .016, CD), groove(k, "chin", spiral(.038, .170, .033, .006, 1.4, 90, -1), .015, CD), groove(k, "fore", smooth([(.004, .520), (.045, .548), (.095, .535)], 3), .015, CD)]
    pits = []
    for i in range(34):
        a = rn.uniform(-3.1, 3.1); y = rn.uniform(.10, .58)
        if abs(a) < 1.0 and .2 < y < .54: continue
        d = V(math.sin(a), 0, math.cos(a))
        try: q, nn = s.F.hit(V(0, y, -.01)+d*1.5, -d)
        except ValueError: continue
        pits.append(ball(f"pit{i}", R(q+nn*.004), [rn.uniform(.022, .040)]*3, CD, mode="sub"))
    ground = box("under", [0, -1, 0], [4, 2, 4], C, mode="sub")
    soil = [lathe("mound", [0, .06, 0], [[.36, -.06], [.34, -.02], [.24, .03], [.14, .055], [0, .06]], SOIL)]
    for i in range(16):
        a = i*2.4+rn.uniform(-.3, .3); q = rn.uniform(.22, .32)
        soil.append(ball(f"crumb{i}", [round(q*math.cos(a), 3), round(.055-(q-.22)*.3, 3), round(q*math.sin(a), 3)], [.07, .045, .06], SOIL_L if i % 2 else SOIL_D, rotate=[0, rn.randrange(180), 0]))
    soil.append(box("floor", [0, -.5, 0], [2, 1, 2], SOIL_D, mode="sub"))
    pebbles = [chunk(f"peb{i}", [round(.29*math.cos(a), 3), .045, round(.29*math.sin(a), 3)], [s_, s_*.65, s_*.85], [STONE, STONE_D, STONE_L][i % 3], rn, 4, .5, rot=i*40) for i, (a, s_) in enumerate(((.7, .11), (1.25, .075), (2.6, .09), (3.9, .085), (5.3, .10)))]
    leaves = [grp(f"sprig{j}", [ball("leaf", [0, 0, .045], [.055, .018, .095], LEAF if j else LEAF_L, rotate=[-18, 0, 0], repeat=rad(6, .045))], at=[x, .065, z]) for j, (x, z) in enumerate(((-.23, .17), (.25, -.13)))]
    about = "Mass: one lump of volcanic stone, hewn by tilted planes on all sides, its foot in a mound of soil. Cut: eye sockets, slit lids, mouth, a few pecked lines on brow, cheek and chin, gas pits over the rough back. Added: brow ridge, nose, lips, pebbles and two weeds."
    tg = tags("statue", ["mauri stone", "garden stone", "stone idol", "carved rock", "stone face", "talisman stone"], {"Stone": M("basalt"), "Soil": M("soil"), "Leaf": M("leaf"), "Stone_pebbles": M("stone")}, depicts="human_face", setting=["garden", "farm"])
    return about, tg, [L("Stone", [grp("Figure", stone+M_+lids+carve+pits+[ground])], .95), L("Soil", soil, 1.0), L("Leaf", leaves, .8), L("Stone_pebbles", pebbles, .9)]


# ================================================================ 6 kumara mounds
def heart_leaf(n, at, s, c, yaw, tip):
    return grp(n, [ball("a", [.19*s, 0, .12*s], [.66*s, .17*s, .84*s], c, rotate=[0, 28, 0]), ball("b", [-.19*s, 0, .12*s], [.66*s, .17*s, .84*s], c, rotate=[0, -28, 0])], at=R(at), rotate=[tip, yaw, 0])
def garden_kumara_mounds():
    rn = random.Random(21)
    soil = [box("bed", [0, .045, .02], [2.32, .09, 2.06], SOIL_D, round=.35)]
    leaves, vines, tubers = [], [], []
    for r, z in enumerate((-.58, .06, .70)):
        for i in range(3):
            x = -.70+i*.70+(.05 if r % 2 else -.04)
            soil.append(lathe(f"mound{r}{i}", [x, .16, z], [[.31, -.12], [.28, -.07], [.21, .02], [.11, .08], [0, .10]], SOIL if (i+r) % 2 else SOIL_L))
            a0 = rn.uniform(0, 6.28)
            for j in range(5):
                a = a0+j*1.57+rn.uniform(-.2, .2); q = .16 if j < 4 else 0; y = .285 if q else .35
                leaves.append(heart_leaf(f"leaf{r}{i}{j}", (x+q*math.sin(a), y, z+q*math.cos(a)), rn.uniform(.19, .23) if q else .19, [LEAF, LEAF_D, LEAF_L][(i+j) % 3], math.degrees(a), rn.uniform(8, 24) if q else 0))
            vines.append(spl(f"vine{r}{i}", [(x, .25, z, .022), (x+.15*math.sin(a0), .265, z+.15*math.cos(a0), .018), (x+.30*math.sin(a0+.5), .12, z+.30*math.cos(a0+.5), .016)], "#6a7a34"))
            vines.append(cyl(f"stalk{r}{i}", [x, .29, z], .022, .14, "#6a7a34"))
    for i, (x, z, yaw) in enumerate(((.55, 1.0, 20), (.72, .97, -50), (.36, .39, 80))):
        tubers.append(kumara(f"tuber{i}", (x, .125, z), .20, .052, yaw, 5, "#8b3f5c" if i % 2 else "#a04a3c", i))
    wood, ties, brush = [], [], []
    for n, axis, c0 in (("back", 0, -.98), ("side", 2, -1.12)):
        half = 1.12 if axis == 0 else .98
        P = lambda u, y: [u, y, c0] if axis == 0 else [c0, y, u]
        wood.append(cyl(f"{n}_post", P(0, .32), .040, .62, "#7a4a2c", round=.4, repeat=lin(5, 1, 1, half/2, 0, 0) if axis == 0 else lin(1, 1, 5, 0, 0, half/2)))
        m = 4; st = half/2/(m+1)
        for i in range(4):
            u = -half+half/4+i*half/2
            for j, (h, col) in enumerate(((.50, "#a8864e"), (.44, "#8f7040"))):
                brush.append(cyl(f"{n}_twig{i}{j}", P(u-st*.5+j*st, h/2+.01), .028, h, col, round=.4, repeat=lin(2, 1, 1, st*2, 0, 0) if axis == 0 else lin(1, 1, 2, 0, 0, st*2)))
        for y in (.18, .40):
            size = [2*half+.06, .045, .085] if axis == 0 else [.085, .045, 2*half+.06]
            wood.append(box(f"{n}_rail{int(y*100)}", P(0, y), size, WM, round=.3))
            ties.append(box(f"{n}_tie{int(y*100)}", P(0, y), [.11, .07, .11], ROPEC, round=.5, repeat=lin(5, 1, 1, half/2, 0, 0) if axis == 0 else lin(1, 1, 5, 0, 0, half/2)))
    about = "Mass: a tilled bed of dark earth with three rows of three round mounds (puke). Added on each mound: heart-shaped kumara leaves with midribs and a trailing vine; a few lifted tubers; a low brush wind fence of stakes and rails on two sides, lashed at the posts."
    tg = tags("garden", ["kumara garden", "vegetable patch", "crop field", "sweet potato mounds", "farm plot", "mara"], {"Soil": M("soil"), "Leaf": M("leaf"), "Leaf_vine": M("vine"), "Vegetable": M("vegetable"), "Wood": M("lumber"), "Reed": M("reed"), "Rope": M("rope")}, setting=["farm", "garden", "village"])
    return about, tg, [L("Soil", soil, 1.0), L("Leaf", leaves, .65), L("Leaf_vine", vines, .8), L("Vegetable", tubers, .65), L("Wood", wood, .75), L("Reed", brush, .85), L("Rope", ties, .9)]


# ================================================================ 7 war gong
def gong_war_pahu():
    X = 1.08; H = 1.62
    wood = []
    for s in (1, -1):
        wood += [cyl("post", [s*X, H/2, 0], .085, H, W, round=.15), cyl("collar", [s*X, H-.20, 0], .100, .05, WL, round=.4), cyl("collar2", [s*X, .34, 0], .100, .05, WL, round=.4),
                 box("foot", [s*X, .055, 0], [.20, .11, .66], WM, round=.25),
                 rod("brace_f", (s*X, .06, .27), (s*X, .50, .03), .042, WM, round=.3), rod("brace_b", (s*X, .06, -.27), (s*X, .50, -.03), .042, WM, round=.3)]
        wood += [spl(f"knot{s}{i}", [(s*X+px, py, .086, .011) for px, py in spiral(0, y, .055, .008, 1.6, 90, h)], WD, mode="sub") for i, (y, h) in enumerate(((1.20, 1), (.95, -1), (.70, 1)))]
        fw, fe = small_face(f"head{s}", .27, [s*X, H-.06, .045]); wood += [ball(f"skull{s}", [s*X, H+.085, 0], [.22, .31, .17], W), fw]
    shells = [small_face("e", .27, [s*X, H-.06, .045])[1] for s in (1, -1)]
    wood.append(box("beam", [0, 1.40, 0], [2*X+.34, .11, .11], W, round=.25))
    wood.append(box("beam_n", [0, 1.40, .055], [.05, .15, .03], WD, mode="sub", rotate=[0, 0, 35], repeat=lin(15, 1, 1, .12)))
    y0 = .76; A, B = .90, .185
    R_ = (A*A+B*B)/(2*B); GW = "#8a4a2b"
    lens = grp("slab", [cyl("a", [0, -(R_-B), 0], R_, .24, GW, axis="z"), cyl("b", [0, R_-B, 0], R_, .24, GW, axis="z", mode="intersect")])
    body = [lens, ball("belly", [0, 0, 0], [2.05, .60, .27], GW, mode="intersect", blend=.02),
            box("slot", [0, .015, .12], [.78, .085, .30], "#2a170c", mode="sub", round=.9),
            cyl("slot_end", [.40, .015, .12], .065, .30, "#2a170c", axis="z", mode="sub", mirror="x"),
            box("lip_top", [0, .082, .128], [.90, .030, .04], WL, round=.6, mirror="z"), box("lip_low", [0, -.052, .128], [.90, .030, .04], WL, round=.6, mirror="z")]
    def gr(n, pts, w=.012, c=WD): return spl(n, [(x, y, .123, w) for x, y in pts], c, mode="sub", mirror="z")
    for s in (1, -1):
        body += [gr(f"sp{s}", [(s*x, y) for x, y in spiral(.585, 0, .085, .012, 1.8, 180, 1)], .014), gr(f"v0{s}", [(s*.70, .085), (s*.76, 0), (s*.70, -.085)]), gr(f"v1{s}", [(s*.755, .065), (s*.81, 0), (s*.755, -.065)]),
                 gr(f"u{s}", [(s*.20, .135), (s*.35, .125), (s*.50, .10)], .011), gr(f"l{s}", [(s*.20, -.125), (s*.35, -.115), (s*.50, -.095)], .011)]
    body += [{**gr("topn", meander([(-.34, .122), (0, .127), (.34, .122)], .018, .07, .7), .0105), "curvature": 0}, {**gr("botn", meander([(-.32, -.115), (0, -.12), (.32, -.115)], .018, .07, .7), .0105), "curvature": 0}]
    gong = grp("Gong", body, at=[0, y0, 0])
    rope = []
    for s in (1, -1):
        x = s*.56
        rope += twist(f"hang{s}", [(x, y0+.12, .10), (x, y0+.30, .03), (x, 1.34, .075), (x, 1.47, .05), (x, 1.47, -.05), (x, 1.34, -.075), (x, y0+.30, -.03), (x, y0+.12, -.10), (x, y0-.13, -.06), (x, y0-.15, .04), (x, y0, .135), (x, y0+.12, .10)], .028, ROPEC, ROPED)
    about = "Mass: a long slab of hardwood, a pointed lens in front and round in plan, slung by two twisted flax ropes from a beam between two posts on sled feet. Cut: the sounding slot with round ends, spirals and chevrons at both ends, rauponga notches above and below, spirals down the posts. Added: proud lips at the slot, carved heads on the posts. Both faces carved."
    tg = tags("gong", ["pahu", "war gong", "slit drum", "alarm drum", "signal gong", "wooden drum"], {"Wood": CARVE, "Wood_gong": {"material": "lumber", "finish": ["carved"], "hollow": True}, "Rope": M("rope"), "Shell": M("shell")}, setting=["village", "castle"])
    return about, tg, [L("Wood", wood, .65), L("Wood_gong", [gong], .5), L("Rope", rope, .9), L("Shell", shells, .25)]


# ================================================================ 8 anchor
def drum_canoe_anchor():
    rn = random.Random(31); C = "#66695f"; CD = "#4a4c45"
    cx, cz = -.17, 0; cy = .235; a, b, c = .21, .245, .175
    rock = [ball("core", [cx, cy, cz], [2*a, 2*b, 2*c], C), box("sit", [cx, .08, cz], [.30, .16, .25], C, round=.7, blend=.05)]
    dirs = [(1, .35, .3), (-.9, .55, .2), (.3, 1, -.2), (-.35, .9, .5), (.45, .25, 1), (-.55, -.05, 1), (.2, .4, -1), (-.8, -.2, -.6), (.85, -.25, -.55), (.7, .8, .35), (-.2, .15, -1), (.9, -.3, .4)]
    for i, d in enumerate(dirs):
        d = unit(d); ext = math.sqrt((d[0]*a)**2+(d[1]*b)**2+(d[2]*c)**2)*rn.uniform(.82, .93)
        rock.append(box(f"plane{i}", R(V(cx, cy, cz)+d*(ext+.2)), [.9, .9, .4], C, mode="sub", rotate=fr(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)), blend=.015))
    rock.append(grp("waist", [cyl("o", [cx, .22, cz], .5, .038, CD), cyl("i", [cx, .22, cz], .178, .2, CD, mode="sub")], mode="sub", blend=.012))
    s = Skin(rock, view([0, 0, 0]))
    def surf(d, off=.012):
        d = unit(d); o = V(cx, cy, cz); q, nn = s.F.hit(o+d*1.5, -d); return q+nn*off
    ring = [surf((math.sin(t), -.04, math.cos(t)), .030) for t in np.linspace(0, 2*math.pi, 25)]
    rope = twist("waist", ring, .021, ROPEC, ROPED)
    for j, az in enumerate((.55, -.95)):
        h = V(math.sin(az), 0, math.cos(az))
        arc_ = [surf(h*math.cos(t)+V(0, math.sin(t), 0), .018) for t in np.linspace(-.05, math.pi+.05, 17)]
        rope += twist(f"over{j}", arc_, .019, ROPEC, ROPED)
        low = [surf(h*math.cos(t)+V(0, math.sin(t), 0), .012) for t in np.linspace(-.05, -.75, 4)]
        rope += twist(f"under{j}", low, .019, ROPEC, ROPED)
    top = surf((0, 1, 0), .03)
    rope += [ball("knot", R(top+V(0, .015, 0)), [.075, .060, .072], ROPEC), cyl("whip", R(top+V(0, .06, 0)), .034, .04, ROPED, round=.4)]
    rope += twist("eye", [top+V(-.01, .05, 0), top+V(-.045, .12, 0), top+V(0, .155, 0), top+V(.045, .12, 0), top+V(.01, .05, 0)], .017, ROPEC, ROPED)
    kx, kz = .24, .04
    for k, (r0, y, ph) in enumerate(((.155, .033, 0), (.150, .083, 1.9), (.100, .036, 2.5), (.140, .130, 3.6))):
        pts = [V(kx+r0*math.cos(t+ph)*(1+.04*math.sin(2*t)), y, kz+r0*math.sin(t+ph)) for t in np.linspace(0, 2*math.pi, 23)]
        rope += twist(f"coil{k}", pts, .024, ROPEC, ROPED)
    lead = [top+V(.04, .03, 0), top+V(.13, .0, .03), V(.03, .28, .09), V(.10, .15, .13), V(.19, .125, .15), V(.30, .13, .09)]
    rope += twist("lead", lead, .021, ROPEC, ROPED)
    tail = [V(kx+.14, .04, kz+.06), V(.41, .03, .19), V(.33, .028, .25), V(.24, .028, .25)]
    rope += twist("tail", tail, .021, ROPEC, ROPED)+[cyl("tail_whip", [.265, .028, .25], .036, .04, ROPED, axis="x", round=.4)]
    stone = [grp("Rock", rock+[box("floor", [0, -1, 0], [4, 2, 4], C, mode="sub")])]
    about = "Mass: one dense boulder hewn by tilted planes on every side. Cut: a pecked groove round its waist. Added: twisted flax cord seated in the groove, two strands crossed over the crown to a knot and lifting eye, a lead running down to a flat coil of rope beside it, the free end whipped."
    tg = tags("anchor", ["stone anchor", "punga", "canoe anchor", "boat anchor", "stone weight", "rope and rock"], {"Stone": M("basalt"), "Rope": M("rope")}, setting=["harbour", "ship"])
    return about, tg, [L("Stone", stone, .95), L("Rope", rope, .9)]


# ================================================================ 9 rewena bread
def bread_rewena():
    CR, CR2, CRUMB, HOLE = "#b06f2f", "#c98a40", "#f1ddb0", "#d9bd84"
    lx, lz = -.065, -.030; top = 0.0; G = 72.0
    ux, uz = math.cos(math.radians(G)), math.sin(math.radians(G))
    holes = [ball(f"hole{i}", [lx+ux*.195-ux*.170-uz*u, top+y, lz+uz*.195+ux*u-uz*.170], [r, r, r], HOLE, mode="sub") for i, (u, y, r) in enumerate(((-.05, .045, .016), (.0, .075, .012), (.03, .032, .011), (-.02, .022, .009), (-.085, .030, .010), (.01, .050, .008)))]
    loaf = [grp("loaf", [ball("dome", [lx, top+.030, lz], [.230, .175, .225], CR), ball("crown", [lx-.01, top+.085, lz], [.14, .07, .13], CR2, blend=.025),
                         box("floor", [lx, top-.2, lz], [.6, .4, .6], CR, mode="sub", blend=.008),
                         rod("score_a", (lx-.08, top+.118, lz-.035), (lx+.05, top+.118, lz+.03), .011, CRUMB, mode="sub", blend=.006), rod("score_b", (lx-.05, top+.116, lz+.05), (lx+.03, top+.117, lz-.055), .011, CRUMB, mode="sub", blend=.006),
                         box("cut", [lx+ux*.215, top+.1, lz+uz*.215], [.34, .4, .5], CRUMB, mode="sub", rotate=[0, -G, 0]), *holes])]
    def slab(n, at, yaw, tip):
        k = [cyl("face", [0, 0, 0], .070, .030, CR, round=.25), cyl("crumb", [0, .012, 0], .061, .012, CRUMB), box("flat", [0, 0, .11], [.2, .1, .13], CR, mode="sub"),
             ball("h1", [-.02, .022, -.01], [.016, .012, .016], HOLE, mode="sub"), ball("h2", [.025, .022, .012], [.012, .012, .012], HOLE, mode="sub"), ball("h3", [.008, .022, -.034], [.010, .012, .010], HOLE, mode="sub")]
        return grp(n, k, at=at, rotate=[tip, yaw, 0])
    slices = [slab("slice_a", [.040, .015, .070], -20, 0), slab("slice_b", [.085, .038, .068], 25, 4)]
    about = "Mass: a round domed potato loaf, one side sliced away to show the pale crumb. Cut: cross score on the crust, holes in the crumb. Added: two cut slices leaning on each other against it."
    tg = tags("bread", ["rewena", "potato bread", "maori bread", "loaf", "round loaf", "sourdough"], {"Bread": M("bread")}, "surface", setting=["kitchen", "home"])
    return about, tg, [L("Bread", loaf+slices, .7)]


TYPES = {"statue_whale_rider": "maori/props/statues", "carving_manaia_door": "maori/props/statues", "storage_pit_kumara": "maori/architecture/buildings", "cooking_house": "maori/architecture/buildings",
         "stone_mauri_garden": "maori/props/garden", "garden_kumara_mounds": "maori/props/farming", "gong_war_pahu": "maori/props/instruments", "drum_canoe_anchor": "maori/props/fishing", "bread_rewena": "maori/props/food"}


def main(names):
    memo = ROOT / "_scratch/ex08/numbers.json"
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
    print(json.dumps({t: f"{TYPES[t]}/{t}:{nums[t]}" for t in names}))


if __name__ == "__main__":
    main(sys.argv[1:] or list(TYPES))
