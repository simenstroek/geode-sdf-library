"""HE09 heroes: Korean tiled house gate, great temple bell, wedding duck; Native American cradleboard, red stone pipe, birchbark canoe.
Usage: python tools/designs/he09.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, slope, almond
from he01 import Field, view, drape, frame, R, spl
from he04 import paint, inflate
from na02 import feather, wrap, poly
from na03 import interp, lat
from kr03 import cr


def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def band(n, P, y0, y1, d, c, **k):
    """The turned profile P between two heights, d larger."""
    ys = [y0]+[y for _, y in P if y0+.004 < y < y1-.004]+[y1]
    return lat(n, [(interp(P, y)+d, y) for y in ys], c, **k)
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}


# ---------------------------------------------------------------- birchbark canoe
def canoe_birchbark():
    BARK, BARK_D, CEDAR, RIB, ROOT_C, PITCH = "#d8bf8c", "#b99a64", "#c08a52", "#8a5730", "#6b4426", "#3a2a20"
    A, B, Y0, SB = 2.44, .57, .50, .86          # half length, half beam, sheer height amidships, its rise
    def plan(x, d=0): q = ((A*A+B*B)/(2*B)); return math.sqrt(max(0, (q+d)**2-x*x))-(q-B)
    def sheer(x): return Y0+SB*(1-math.sqrt(1-(x/2.62)**2))
    def hull(n, d, c, **k):
        """The canoe's outside, d larger all round: pointed plan, rounded section, curved stems."""
        q = (A*A+B*B)/(2*B)
        return grp(n, [cyl("sides", [0, .6, B-q], q+d, 1.6, c, mirror="z"),
                       S("cylinder", "bilge", [0, .56, 0], [2*(.56+d), 6, 2*(.66+d)], c, axis="x", mode="intersect", blend=.05),
                       grp("stems", [box("mid", [0, .7, 0], [3.5, 1.4+2*d, 3], c), S("cylinder", "stem", [1.77, .65, 0], [1.16+2*d, 3, 1.30+2*d], c, axis="z", mirror="x")], mode="intersect", blend=.03)], **k)
    over = lambda c, d=0: S("cylinder", "sheer", [0, Y0+SB, 0], [5.24, 3, 2*(SB+d)], c, axis="z", mode="sub")
    top = lambda c: box("above", [0, 1.68, 0], [6, .9, 3], c, mode="sub")
    bark = [hull("shell", 0, BARK), hull("inside", -.045, BARK_D, mode="sub"), over(BARK), top(BARK)]
    lining = [hull("sheathing", -.035, CEDAR), hull("open", -.07, CEDAR, mode="sub"),
              box("strakes", [0, .30, 0], [6, .20, 3], CEDAR, mode="seam", blend=.012), box("keelson_lines", [0, .2, 0], [6, 1, .22], CEDAR, mode="seam", blend=.012), over(CEDAR), top(CEDAR)]
    ribs = [hull("rib_out", -.05, RIB), hull("rib_in", -.118, RIB, mode="sub"), box("rib", [0, .5, 0], [.085, 2, 3], RIB, repeat=lin(17, 1, 1, .245, 0, 0), mode="intersect"), over(RIB), top(RIB)]
    # one quarter of each rail, following plan and sheer
    xs = [0, .35, .7, 1.05, 1.4, 1.7, 1.95, 2.12, 2.25]
    rail = lambda n, dz, dy, r, c: spl(n, [(x, sheer(x)+dy, max(.012, plan(x)+dz), r) for x in xs], c, mirror="xz")
    rails = [rail("outwale", .022, -.01, .042, CEDAR), rail("inwale", -.05, -.01, .04, CEDAR), rail("cap", -.012, .034, .034, RIB)]
    ends = [(1.77+.58*math.cos(math.radians(a)), .65+.645*math.sin(math.radians(a))) for a in (38, 20, 0, -22, -45, -66, -86)]
    stem = [spl("stem_piece", [(x, y, 0, r) for (x, y), r in zip(ends, (.052, .046, .042, .042, .040, .034, .020))], RIB, mirror="x")]
    thw = []
    for x in (0, .86, 1.58):
        h = plan(x)-.02; y = sheer(x)-.055
        thw.append(grp(f"thwart{x}", [box("bar", [0, 0, 0], [.13, .055, 2*h], CEDAR, round=.4), cyl("waist", [.56, 0, 0], .515, .4, CEDAR, mode="sub", mirror="x")], at=R([x, y, 0]), **({"mirror": "x"} if x else {})))
    lash = []
    for i, x in enumerate((.18, .50, .86, 1.22, 1.58, 1.88, 2.10)):
        e = .02; t = np.array([2*e, sheer(x+e)-sheer(x-e), plan(x+e)-plan(x-e)]); t /= np.linalg.norm(t); p = np.array([x, sheer(x)+.004, plan(x)-.012]); w = .055
        lash.append(rod(f"lash{i}", p-t*w, p+t*w, .083, ROOT_C, round=.5, mirror="xz"))
    for i, a in enumerate((14, -14, -40)):
        a = math.radians(a); v = np.array([.58*math.cos(a), .65*math.sin(a), 0]); u = v/np.linalg.norm(v); q = np.array([1.77, .65, 0])+v
        lash.append(rod(f"stem_lash{i}", q-u*.12, q+u*.035, .052, ROOT_C, round=.5, mirror="x"))
    strip = lambda n, w, h, c: [box(f"{n}_side", [.62, .5, 0], [w, 2, 3], c, mirror="x"), box(f"{n}_far", [1.52, .5, 0], [w, 2, 3], c, mirror="x"),
                                box(f"{n}_gore", [1.07, .33, 0], [.9, h, 3], c, mirror="x"), box(f"{n}_gore_mid", [0, .27, 0], [1.24, h, 3], c)]
    clip = lambda d, c: [hull("skin", d, c, mode="intersect"), hull("hollow", -.03, c, mode="sub"), over(c), top(c)]
    pitch = [grp("gummed_seams", strip("seam", .062, .05, PITCH)+clip(.010, PITCH))]
    stitch = [grp("stitches", [box("side", [.62, .30, 0], [.17, .034, 3], ROOT_C, mirror="x", repeat=lin(1, 5, 1, 0, .115, 0)), box("far", [1.52, .32, 0], [.17, .034, 3], ROOT_C, mirror="x", repeat=lin(1, 5, 1, 0, .115, 0)),
                               grp("gore", [box("g", [0, .33, 0], [.034, .15, 3], ROOT_C, repeat=lin(5, 1, 1, .15, 0, 0))], at=[1.07, 0, 0], mirror="x"), box("gore_mid", [0, .27, 0], [.034, .15, 3], ROOT_C, repeat=lin(7, 1, 1, .16, 0, 0))]+clip(.020, ROOT_C))]
    return ("Mass: one hull solid (pointed plan, rounded bilge, round stems) used at several offsets: bark skin, cedar sheathing, ribs. Cut: the hollow and the curved sheer. "
            "Repeats: ribs as one slab repeated and clipped between two hulls, root stitches. Added: rails lashed with root, thwarts, stem pieces, gummed seams. Symmetry: x and z.",
            tags("canoe", ["birchbark canoe", "boat", "bark canoe", "paddle boat"], "water", {"Bark": {"material": "birchbark"}, "Wood": {"material": "cedar"}, "Root": {"material": "spruce_root"}, "Pitch": {"material": "wax"}}, setting=["forest"]),
            [L("Bark", bark, .8), L("Wood", [grp("lining", lining), grp("ribs", ribs)]+rails+stem+thw, .75), L("Root", lash+stitch, .85), L("Pitch", pitch, .5)])


# ---------------------------------------------------------------- red stone pipe
def pipe_stone():
    ST, ST_D, W, W_D, LEA = "#93392c", "#5f2219", "#c39a62", "#7c5128", "#6e4123"
    RED, BLUE, CREAM = "#a63a2b", "#2f6f96", "#eee4cc"
    by = .640                                                        # bowl axis height
    shank = lat("shank", cr([(.030, .462), (.033, .50), (.034, .56), (.036, .62), (.036, .67), (.030, .73), (.021, .785), (.013, .815)], 16), ST)
    bowl = grp("bowl_out", [lathe("bowl", [0, 0, 0], cr([(.030, .0), (.031, .035), (.036, .07), (.045, .115), (.053, .155), (.055, .170), (.052, .178)], 14), ST)], at=[0, by, 0], rotate=[0, 0, -78], blend=.028)
    a = math.radians(12); ax = np.array([math.cos(a), math.sin(a), 0]); P = lambda t: R(np.array([0, by, 0])+ax*t)
    stone = [shank, bowl, rod("hollow", P(.075), P(.25), .036, ST_D, mode="sub", blend=.006), rod("draft", P(.02), P(.12), .012, ST_D, mode="sub"),
             grp("rim_line", [rod("r", P(.140), P(.150), .2, ST_D)], mode="seam", blend=.005), box("shank_line", [0, .497, 0], [.1, .012, .1], ST_D, mode="seam", blend=.005),
             cyl("collar", [0, .472, 0], .042, .030, ST, round=.35)]
    # carved steps on the prow
    stone += [grp("prow_rings", [cyl("ring", [0, y, 0], r, .014, ST, round=.5) for y, r in ((.735, .034), (.760, .030))])]
    stem = [lat("stem", [(.0135, 0), (.016, .008), (.0165, .045), (.022, .060), (.027, .075), (.028, .20), (.028, .40), (.027, .455), (.022, .47)], W)]
    # a double spiral cut in the upper stem, a chain of lozenges below
    hel = lambda n, ph: spl(n, [(.029*math.cos(t+ph), .118+.110*t/(2*math.pi*1.5), .029*math.sin(t+ph), .0100) for t in np.linspace(0, 2*math.pi*1.5, 19)], W_D, .003, mode="sub")
    stem += [hel("twist_a", 0), hel("twist_b", math.pi)]
    stem += [cyl(f"bead{i}", [0, y, 0], .032, .014, W_D, round=.5) for i, y in enumerate((.090, .246))]
    quill = []
    for i, (y, h, c) in enumerate(((.266, .022, RED), (.288, .022, CREAM), (.310, .022, BLUE), (.332, .022, CREAM), (.354, .022, RED))):
        quill.append(cyl(f"wrap{i}", [0, y, 0], .0335 if i % 2 else .035, h, c, round=.35))
    lea = [wrap("binding", .368, .458, .031, .016, LEA), spl("tie_a", [(.03, .40, .012, .009), (.062, .375, .022, .009), (.078, .325, .028, .009), (.082, .30, .028, .009)], LEA),
           spl("tie_b", [(.012, .39, .032, .009), (.024, .365, .056, .009), (.030, .33, .066, .009), (.032, .30, .068, .009)], LEA), spl("tie_c", [(-.03, .40, .010, .009), (-.058, .372, .020, .009), (-.070, .33, .026, .009), (-.074, .31, .028, .009)], LEA)]
    fe = []
    for i, (x, y, z, l, tilt, turn) in enumerate(((.082, .305, .028, .215, 176, 25), (.032, .305, .068, .235, 180, 0), (-.074, .315, .028, .20, 184, -25))):
        fe.append(feather(f"feather{i}", [x, y, z], l, .052, .012, tilt=tilt, turn=turn))
    beads = [ball(f"bead{i}", [x, y, z], [.030, .026, .030], c) for i, (x, y, z, c) in enumerate(((.082, .305, .028, BLUE), (.032, .305, .068, RED), (-.074, .315, .028, BLUE)))]
    return ("Mass: a turned prow and shank with a flaring bowl blended into it (one stone), on a turned wooden stem. Cut: bowl hollow, rim line, a double spiral groove in the stem. "
            "Repeats: binding turns. Added: collar, quilled bands, thongs with beads and three hanging feathers. Not symmetric.",
            tags("pipe", ["peace pipe", "ceremonial pipe", "tobacco pipe", "calumet", "smoking pipe"], "held", {"Stone": {"material": "stone", "finish": ["carved", "polished"]}, "Wood": {"material": "wood", "finish": ["carved"]}, "Quill": {"material": "quill"},
                 "Leather": {"material": "leather"}, "Feather": {"material": "feather"}, "Glass": {"material": "clear_glass"}},
                 sockets={"smoke": {"for": "smoke", "at": P(.172), "dir": R(ax), "size": .07}}),
            [L("Stone", stone, .4), L("Wood", stem, .7), L("Quill", quill, .6), L("Leather", lea, .85), L("Feather", fe, .8), L("Glass", beads, .3)])


# ---------------------------------------------------------------- wedding duck
def duck_wedding():
    C, G, D = "#8a5230", "#4a2817", "#2a1a12"
    body = [ball("breast", [0, .112, .075], [.215, .225, .215], C), ball("belly", [0, .100, -.045], [.225, .200, .30], C, blend=.05), ball("rump", [0, .140, -.135], [.150, .115, .20], C, blend=.04),
            spl("tail", [(0, .165, -.17, .042), (0, .195, -.225, .032), (0, .222, -.268, .020)], C, .03), box("tail_flat", [0, .212, -.235], [.088, .026, .105], C, rotate=[28, 0, 0], round=.7, blend=.025)]
    base = box("foot", [0, .25, 0], [1, .492, 1], C, mode="intersect", blend=.012)
    neck = [spl("neck", [(0, .15, .108, .070), (0, .215, .108, .052), (0, .275, .098, .045), (0, .335, .094, .047)], C, .03),
            ball("head", [0, .352, .100], [.108, .112, .130], C, blend=.022), ball("cheek", [.022, .338, .118], [.075, .075, .085], C, blend=.02, mirror="x")]
    bill = [spl("bill", [(0, .345, .150, .030), (0, .330, .185, .021), (0, .318, .225, .017), (0, .318, .258, .012)], C, .014), ball("spoon", [0, .315, .222], [.074, .030, .105], C, blend=.014), ball("bill_root", [0, .332, .168], [.066, .050, .07], C, blend=.014)]
    F = Field(body+neck+bill); side = view([0, 0, 0], 90); ve = view([0, .352, .1], 68)
    mouth = drape(F, "mouth", lambda a, y: side(-a, y), [(.272, .3115), (.235, .3095), (.195, .315), (.165, .327)], .010, G, sink=.0045, taper=False, blend=.002)
    p, n = F.hit(*side(-.128, .368))
    eye = [ball("eye_socket", R(p), [.042, .042, .014], G, rotate=frame(n, [0, 1, 0]), mode="sub", mirror="x", blend=.004)]
    ring = [ball("eyeball", R(p-n*.001), [.032, .032, .026], D, rotate=frame(n, [0, 1, 0]), mirror="x")]
    lids = [drape(F, "lid", side, [(-.100, .366), (-.112, .388), (-.130, .393), (-.150, .382), (-.156, .366)], .010, C, rise=.006, blend=.003),
            drape(F, "bill_edge", side, [(-.150, .372), (-.158, .352), (-.152, .332), (-.146, .318)], .010, G, sink=.0045, blend=.002),
            drape(F, "nostril", view([0, .3, .2], 50, 25), [(-.012, .028), (.008, .030)], .010, G, sink=.0045, taper=False)]
    collar = [grp("neck_ring", [box("cut", [0, .1875, .11], [.4, .014, .4], C, rotate=[-8, 0, 0])], mode="seam", blend=.008), ]
    # the wing: fanned feathers, a covert row and a lotus boss, each clipped a little prouder of the body than the last
    FW = Field(body); skin = body[:3]
    def leaf(n, z, y, l, w, ang): return S("cylinder", n, [.1, y, z], [w, .24, l], C, rotate=[0, 0, 90]) if not ang else grp(n, [grp("t", [S("cylinder", "blade", [0, 0, 0], [w, .24, l], C, rotate=[0, 0, 90])], rotate=[ang, 0, 0])], at=[.1, y, z])
    wing = []
    for i, (z, y, l, w, ang, rise) in enumerate(((-.085, .066, .25, .050, 14, .005), (-.095, .100, .27, .052, 20, .011), (-.10, .136, .28, .052, 26, .017), (-.09, .172, .25, .048, 30, .023))):
        wing.append(paint(f"primary{i}", skin, [leaf("f", z, y, l, w, ang)], C, rise, mirror="x", blend=.002))
    lotus = paint("boss", skin, [cyl("disc", [.1, .122, .030], .068, .24, C, axis="x")], C, .019, mirror="x", blend=.004)
    c0, n0 = FW.hit(*side(-.030, .122)); fr = frame(n0, [0, 1, 0])
    petals = grp("lotus", [ball("petal", [0, 0, 0], [.024, .040, .022], C, repeat=rad(8, .034, "z")), ball("seed", [0, 0, 0], [.034, .034, .030], C)], at=R(c0+n0*.017), rotate=fr, mirror="x")
    rim = grp("rim", [cyl("line", [0, 0, 0], .058, .08, G, axis="z")], at=R(c0+n0*.017), rotate=fr, mode="seam", blend=.006, mirror="x")
    W2 = Field(inflate(skin, .013, C))
    quills = [drape(W2, f"quill{i}", side, pts, .010, G, sink=.0045, blend=.002) for i, pts in enumerate(([(.050, .058), (.12, .073), (.175, .092)], [(.055, .092), (.13, .116), (.19, .140)], [(.05, .124), (.125, .154), (.185, .183)]))]
    tb = view([0, .2, -.2], 180, 50)
    tail = [drape(F, "tail_line", tb, [(.018, .03), (.024, -.02), (.026, -.06)], .010, G, sink=.0045, blend=.002), drape(F, "tail_mid", tb, [(0, .045), (0, 0), (0, -.06)], .010, G, sink=.0045, blend=.002, mirror=None)]
    duck = grp("duck", [grp("mass", body+[base])]+neck+bill+collar+wing+[lotus, rim, petals]+quills+tail+eye+lids+[mouth])
    return ("Mass: breast, belly and rump blended as one carved block, turned neck, round head, flat spoon bill. Cut: bill parting, eye sockets, neck joint, quill and tail grooves draped on the surface. "
            "Trim: overlapping wing feathers and a lotus boss clipped by swollen copies of the body, each prouder than the last. Mirror x.",
            tags("carving", ["wedding duck", "duck", "wooden duck", "decoy", "ornament"], "surface", {"Wood": {"material": "wood", "finish": ["carved", "polished"]}, "Wood_eye": {"material": "ebony", "finish": ["polished"]}}, depicts="duck", setting=["home"], scale=2),
            [L("Wood", [duck], .45), L("Wood_eye", ring, .2)])


# ---------------------------------------------------------------- cradleboard
def cradleboard():
    W, W_D, H, H_D, IN, TH = "#8a5230", "#5f3720", "#d0ac74", "#9d7c4c", "#7a5a36", "#6b3f22"
    WHITE, BLUE, RED = "#efe6d0", "#2f6fa3", "#b03a2c"
    # board: two long slats with round ends and a wide middle board with an arched head
    a0, a1 = np.array([.098, .034]), np.array([.182, .800]); d = a1-a0; ln = float(np.hypot(*d)); ang = -math.degrees(math.atan2(d[0], d[1]))
    slat = grp("slat", [box("bar", [0, 0, 0], [.076, ln, .034], W), cyl("head", [0, ln/2, 0], .044, .034, W, axis="z"), cyl("foot", [0, -ln/2, 0], .038, .034, W, axis="z"),
                        cyl("hole", [0, ln/2, 0], .017, .2, W_D, axis="z", mode="sub")], at=R([*(a0+a1)/2, -.017]), rotate=[0, 0, ang], mirror="x")
    mid = grp("middle", [poly("panel", [(-.10, .06), (.10, .06), (.17, .69), (-.17, .69)], .026, W), S("cylinder", "arch", [0, .69, 0], [.33, .026, .20], W, rotate=[90, 0, 0])], at=[0, 0, -.018])
    mass = [ball("feet", [0, .165, .062], [.215, .25, .165], H), ball("trunk", [0, .37, .072], [.275, .50, .20], H, blend=.06), ball("hood", [0, .615, .080], [.335, .36, .25], H, blend=.06)]
    F = Field(mass); fr = view([0, 0, 0])
    hole = grp("face_opening", [ball("face", [0, .635, .22], [.232, .250, .31], IN), box("collar", [0, .52, .22], [.125, .125, .22], IN, rotate=[0, 0, 45], round=.2, blend=.02)], mode="sub", blend=.014)
    path = [(0, .432), (.045, .480), (.090, .535), (.122, .600), (.119, .675), (.078, .742), (0, .769)]
    rim = drape(F, "rolled_rim", fr, path, .016, H, rise=.014, taper=False, blend=.006)
    lapel = drape(F, "lapel", fr, [(.010, .418), (.060, .458), (.112, .515), (.142, .580)], [.012, .016, .015, .010], H, rise=.012, blend=.01)
    slit = drape(F, "slit", fr, [(0, .450), (0, .36), (0, .25), (0, .15), (0, .095)], .013, H_D, sink=.014, blend=.006, mirror=None)
    folds = [drape(F, f"fold{i}", fr, pts, .010, H_D, sink=.007, blend=.010) for i, pts in enumerate(([(.02, .115), (.05, .09), (.075, .085)], [(.025, .135), (.065, .125), (.095, .135)], [(.07, .46), (.105, .43), (.128, .41)]))]
    cover = grp("cover", mass+[box("back", [0, .4, .50], [2, 2, 1.01], H, mode="intersect"), hole, rim, lapel, slit]+folds)
    fur = drape(F, "fur", fr, [(x*.87, .61+(y-.61)*.88) for x, y in path[1:]], .0165, "#cdbb95", rise=-.004, taper=False)
    lace = []; h = .052; y0 = .112
    for i in range(6):
        y = y0+i*h
        lace += [drape(F, f"lace_a{i}", fr, [(.042, y), (.020, y+h*.26), (0, y+h/2)], .0095, TH, rise=.013, taper=False), drape(F, f"lace_b{i}", fr, [(0, y+h/2), (.020, y+h*.74), (.042, y+h)], .0095, TH, rise=.013, taper=False)]
    for s, e in ((1, .038), (-1, .05)):
        lace.append(drape(F, f"end{s}", fr, [(0, y0+6*h-.026), (s*.035, y0+6*h+.004), (s*.050, y0+6*h-.03), (s*.056, y0+6*h-.075)], .0095, TH, rise=.013, taper=False, mirror=None))
    # carrying strap knotted through the slat holes
    x, y = a1
    lace += [spl("strap", [(x, y, .02, .014), (x, y, -.035, .015), (.12, .800, -.052, .015), (.05, .768, -.050, .015), (0, .757, -.045, .015)], TH, mirror="x"), ball("knot", [x, y, .012], [.046, .046, .036], TH, mirror="x"),
             spl("tail_a", [(x, y, .018, .010), (x+.012, y-.035, .024, .010), (x+.010, y-.080, .014, .010)], TH, mirror="x"), spl("tail_b", [(x, y, .018, .010), (x-.016, y-.03, .026, .010), (x-.020, y-.062, .016, .010)], TH, mirror="x")]
    # beadwork: bold patches clipped by swollen copies of the cover
    rows = (.385, .235)
    bar = lambda n, dy, h, c: [box(f"{n}{i}", [.095, y+dy, .15], [.088, h, .3], c, mirror="x") for i, y in enumerate(rows)]
    dia = lambda n, s, c: [box(f"{n}{i}", [.088, y, .15], [s, s, .3], c, mirror="x", rotate=[0, 0, 45]) for i, y in enumerate(rows)]
    hc = [0, .622, .10]; arch = lambda n, ro, ri, c, dd: paint(n, mass, [grp("arch", [cyl("o", hc, ro, .3, c, axis="z"), cyl("i", hc, ri, .4, c, axis="z", mode="sub"), box("up", [0, .80, .6], [1, .40, .97], c, mode="intersect")])], c, dd)
    tri = lambda n, k, c, r, s, off: grp(n, [grp("t", [box("d", [0, 0, 0], [s, s, .3], c, rotate=[0, 0, 45])], repeat=rad(k, r, "z"))], at=hc, rotate=[0, 0, off])
    beads = [paint("bands", mass, bar("w", 0, .056, WHITE), WHITE, .006), paint("stripes", mass, bar("b", .020, .013, BLUE)+bar("b2", -.020, .013, BLUE)+dia("d", .030, BLUE), BLUE, .010), paint("hearts", mass, dia("r", .017, RED), RED, .014),
             arch("hood_band", .166, .134, WHITE, .006),
             paint("hood_blue", mass, [grp("k", [tri("t", 20, BLUE, .157, .027, 0), box("up", [0, .80, .6], [1, .39, .96], BLUE, mode="intersect")])], BLUE, .011),
             paint("hood_red", mass, [grp("k", [tri("t", 20, RED, .142, .019, 9), box("up", [0, .80, .6], [1, .39, .96], RED, mode="intersect")])], RED, .011)]
    # bent wooden head bow round the hood
    bow = [spl("head_bow", [(.158, .47, .012, .013), (.176, .56, .040, .014), (.172, .66, .058, .014), (.128, .755, .062, .014), (.060, .800, .062, .014), (0, .812, .062, .014)], W_D, mirror="x")]
    drops = []
    for i, (px, py, c) in enumerate(((.182, .46, BLUE), (.182, .435, WHITE), (.182, .41, RED))): drops.append(ball(f"drop{i}", [px-.012*0, py, .022], [.032, .030, .032], c, mirror="x"))
    return ("Mass: a board of two long slats and an arched middle panel; a pillowy hide cover of three blended ovals. Cut: the face opening with its collar, the front slit, folds, slat holes. "
            "Repeats: bead triangles round the hood. Trim: beaded bands clipped by swollen copies of the cover. Added: rolled rim, fur lining, lacing, bent head bow, carrying strap. Mirror x.",
            tags("cradleboard", ["baby carrier", "papoose board", "cradle", "baby board"], "held", {"Wood": {"material": "wood"}, "Leather": {"material": "leather", "hollow": True}, "Leather_cord": {"material": "leather"}, "Fur": {"material": "fur"}, "Glass": {"material": "clear_glass"}}, setting=["camp"]),
            [L("Wood", [slat, mid]+bow, .7), L("Leather", [cover], .85), L("Leather_cord", lace, .8), L("Fur", [fur], .95), L("Glass", beads+drops, .35)])


# ---------------------------------------------------------------- great temple bell
def bell_temple():
    C, G, E = "#836c45", "#463a26", "#9c8153"
    P = [tuple(p) for p in cr([(.548, 0), (.560, .10), (.566, .28), (.558, .60), (.530, .95), (.480, 1.24), (.425, 1.405), (.365, 1.465), (.20, 1.492), (0, 1.50)], 22)]
    def on(az, y, off=0): r = interp(P, y)+off; a = math.radians(az); return np.array([r*math.sin(a), y, r*math.cos(a)])
    def nrm(az, y): r = (interp(P, y-.03)-interp(P, y+.03))/.06; a = math.radians(az); v = np.array([math.sin(a), r, math.cos(a)]); return v/np.linalg.norm(v)
    shell = [lat("bell", P, C), lat("inside", [(max(0, r-.075), y-.07) for r, y in P if y < 1.45], G, mode="sub"), lat("mouth", [(.480, -.2), (.485, .05)], G, mode="sub")]
    def frieze(n, y0, y1, k):
        """Relief band: two rails and a running vine with a curl in every bay, one quarter mirrored round."""
        yc, A = (y0+y1)/2, (y1-y0)*.23; out = [band(n+"_rail_low", P, y0-.016, y0+.012, .024, C), band(n+"_rail_top", P, y1-.012, y1+.016, .024, C)]
        w = lambda t: yc+A*math.cos(math.pi*2*k*t)
        out.append(spl(n+"_vine", [(*on(90*t, w(t), .004), .016) for t in np.linspace(0, 1, 8*k+1)], C, mirror="xz"))
        for j in range(2*k):
            t0 = (j+.5)/(2*k)            # the bay between crest j and j+1 lies on alternating sides
        for j in range(2*k+1):
            s = 1 if j % 2 else -1; az = 90*j/(2*k); 
            if j in (0, 2*k): out.append(ball(f"{n}_bud{j}", R(on(az, yc+s*A*.55, .004)), [.062, .062, .062], C, mirror="xz") if False else ball(f"{n}_bud{j}", R(on(az, yc+s*A*.75, .002)), [.066, .060, .066], C)); 
            if j in (0, 2*k): out.append({**out[-1], "name": f"{n}_budb{j}", "at": R(np.array(out[-1]["at"])*[-1, 1, -1])}); continue
            pts = []
            for i in range(9):
                q = i/8; rr = (y1-y0)*(.26-.19*q); th = math.radians(200+s*0+400*q); pts.append((*on(az+math.degrees(rr*math.cos(th)/.5), yc+s*A*.62+s*rr*math.sin(th)*.8, .003), .0135-.002*q))
            out.append(spl(f"{n}_curl{j}", pts, C, mirror="xz"))
        return out
    bands = frieze("upper", 1.235, 1.36, 3)+frieze("lower", .055, .20, 3)
    crown = [band("shoulder_ring", P, 1.395, 1.42, .020, C), grp("lotus_shoulder", [ball("petal", [0, 0, 0], [.088, .040, .115], C, rotate=[20, 0, 0])], at=[0, 1.452, 0], repeat=rad(24, .372))]
    # framed panel with nine lotus bosses, one in each quarter
    clip = lambda d, c=C: lat("skin", [(r+d, y) for r, y in P], c, mode="intersect")
    fw, y0, y1 = .50, .845, 1.185; ym = (y0+y1)/2
    trap = lambda n, g, c, **k: box(n, [0, ym, .6], [fw-2*g, y1-y0-2*g, .7], c, cone=.10, **k) if False else box(n, [0, ym, .6], [fw-2*g, y1-y0-2*g, .7], c, **k)
    panel = [grp("frame", [trap("outer", 0, C), trap("inner", .042, C, mode="sub"), clip(.036)]), grp("fillet", [trap("o2", .055, C), trap("i2", .070, C, mode="sub"), clip(.018)]),
             grp("frame_beads", [box("stud", [0, y, .6], [.024, .024, .7], C, rotate=[0, 0, 45], repeat=None) for y in ()]+[grp("row", [grp("b", [box("stud", [0, 0, .6], [.024, .024, .7], C, rotate=[0, 0, 45])], at=[0, ym, 0], repeat=lin(10, 2, 1, .0505, y1-y0-.042, 0))]), clip(.048)])]
    for i, az in enumerate((-15.5, 0, 15.5)):
        for j, y in enumerate((ym+.093, ym, ym-.093)):
            p, n = on(az, y), nrm(az, y)
            panel += [ball(f"flower{i}{j}", R(p), [.088, .088, .030], C, rotate=frame(n, [0, 1, 0])), ball(f"boss{i}{j}", R(p+n*.012), [.050, .050, .085], E, rotate=frame(n, [0, 1, 0]))]
    panels = grp("panels", [grp("panel", panel, rotate=[0, 45, 0])], mirror="xz")
    # striking lotus front and back, flame-edged cartouche left and right
    yl = .50
    lotus = grp("lotus", [grp("base", [grp("petals", [ball("p", [0, 0, 0], [.105, .125, .8], C)], at=[0, yl, .6], repeat=rad(8, .118, "z")), clip(.022)]),
                          grp("inner", [grp("petals2", [ball("p", [0, 0, 0], [.070, .100, .8], C)], at=[0, yl, .6], repeat=rad(8, .072, "z")), clip(.040)]),
                          grp("heart", [cyl("disc", [0, yl, .6], .050, .8, E, axis="z"), clip(.056, E)]), grp("ring", [cyl("o", [0, yl, .6], .205, .8, C, axis="z"), cyl("i", [0, yl, .6], .186, .9, C, axis="z", mode="sub"), clip(.032)])], mirror="z")
    seeds = [grp("seed_cut", [ball("s", [0, 0, 0], [.018, .018, .03], G)], at=R(on(0, yl, .056)), repeat=rad(6, .028, "z"), mode="sub")]
    curl = [spl(f"cloud{i}", [(*on(math.degrees(x/.56), yl+y, .003), r) for x, y, r in pts], C, mirror="xz") for i, pts in enumerate((
        [(0, .232, .016), (.055, .262, .016), (.115, .250, .016), (.125, .212, .015), (.095, .205, .013)], [(.215, .06, .013), (.262, .085, .016), (.285, .040, .016), (.262, -.005, .015), (.235, .018, .013)],
        [(0, -.232, .016), (.055, -.262, .016), (.115, -.250, .016), (.125, -.212, .015), (.095, -.205, .013)]))]
    cart = grp("cartouche", [grp("turn", [grp("plate", [grp("lobes", [cyl("lobe", [0, 0, 0], .112, .8, C, axis="z")], at=[0, yl, .6], repeat=rad(4, .100, "z")), clip(.020)]),
                                          grp("edge", [grp("lobes", [cyl("lobe", [0, 0, 0], .092, 1.2, G, axis="z")], at=[0, yl, .6], repeat=rad(4, .100, "z"))], mode="seam", blend=.012),
                                          grp("bloom", [grp("pet", [ball("p", [0, 0, 0], [.076, .125, .8], C)], at=[0, yl, .6], repeat=rad(6, .080, "z")), clip(.040)]),
                                          grp("eye", [cyl("e", [0, yl, .6], .040, .8, E, axis="z"), clip(.056, E)])], rotate=[0, 90, 0])], mirror="x")
    # the dragon: its arched body is the hanging loop, head and claws press on the crown; the flute tube stands behind its neck
    arch = [(-.115, 1.47, .070), (-.150, 1.60, .070), (-.135, 1.76, .068), (-.050, 1.885, .066), (.075, 1.90, .066), (.170, 1.80, .068), (.195, 1.68, .074), (.225, 1.60, .080)]
    bodyd = [spl("dragon_body", [(x, y, 0, r) for x, y, r in arch], C)]
    head = [ball("skull", [.265, 1.615, 0], [.175, .140, .150], C, blend=.03), ball("snout", [.360, 1.600, 0], [.17, .080, .110], C, blend=.022), ball("nose", [.432, 1.612, 0], [.052, .058, .096], C, blend=.012),
            ball("jaw", [.335, 1.505, 0], [.20, .056, .096], C, blend=.014), ball("pearl", [.365, 1.548, 0], [.066, .066, .066], E),
            spl("brow", [(.340, 1.655, .030, .016), (.300, 1.685, .056, .021), (.245, 1.675, .072, .016)], C, .006, mirror="z"), ball("eye", [.312, 1.645, .058], [.044, .044, .034], E, mirror="z"),
            spl("horn", [(.262, 1.67, .040, .024), (.262, 1.745, .066, .021), (.290, 1.815, .082, .015), (.335, 1.850, .088, .010)], C, .008, mirror="z"),
            spl("fang", [(.405, 1.580, .036, .014), (.408, 1.548, .038, .012), (.404, 1.525, .038, .010)], E, 0, mirror="z"),
            spl("whisker", [(.420, 1.605, .040, .012), (.440, 1.640, .075, .012), (.415, 1.665, .098, .011), (.385, 1.650, .100, .010)], C, 0, mirror="z")]
    for i, (x, y, z, ex, ey, ez) in enumerate(((.225, 1.640, .060, .165, 1.690, .125), (.225, 1.595, .068, .150, 1.615, .140), (.235, 1.550, .064, .165, 1.535, .135))):
        head.append(spl(f"mane{i}", [(x, y, z, .026), ((x+ex)/2-.004, (y+ey)/2+.004, (z+ez)/2+.012, .023), (ex, ey, ez, .012)], C, .008, mirror="z"))
    legs = [spl("fore_leg", [(.200, 1.690, .040, .036), (.170, 1.630, .115, .034), (.215, 1.545, .165, .028), (.225, 1.490, .185, .024)], C, .012, mirror="z"), spl("hind_leg", [(-.125, 1.62, .040, .038), (-.075, 1.590, .120, .035), (-.105, 1.520, .165, .028), (-.080, 1.490, .190, .024)], C, .012, mirror="z")]
    for nm, x, z in (("fore", .225, .185), ("hind", -.080, .190)):
        for j, (dx, dz) in enumerate(((.052, .008), (.034, .044), (-.012, .054))): legs.append(spl(f"{nm}_claw{j}", [(x, 1.492, z, .021), (x+dx*.7, 1.496, z+dz*.7, .017), (x+dx*1.25, 1.470, z+dz*1.25, .010)], C, .004, mirror="z"))
    from he01 import curve
    cv = curve([(x, y, 0, r) for x, y, r in arch], 12); fins, scales = [], []; cen = np.array([.02, 1.70])
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :2], axis=0), axis=1))]
    at = lambda s: [np.interp(s, seg, cv[:, i]) for i in (0, 1, 3)]
    for i in range(9):
        s = seg[-1]*(.12+.76*i/8); x, y, r = at(s); xa, ya, _ = at(s+.01); t = np.array([xa-x, ya-y]); t /= np.linalg.norm(t); nn = np.array([-t[1], t[0]]); nn = nn if nn@(np.array([x, y])-cen) > 0 else -nn
        a = math.degrees(math.atan2(t[1], t[0])); q = np.array([x, y])+nn*(r+.004)
        fins.append(box(f"fin{i}", [q[0], q[1], 0], [.055, .055, .032], C, rotate=[0, 0, round(a+45, 1)]))
        if i < 8:
            x, y, r = at(s+seg[-1]*.0475); scales.append(box(f"scale{i}", R([x, y, 0]), [.028, .18, .18], G, rotate=[0, 0, round(a-6, 1)], mode="seam", blend=.009))
    tube = [cyl("flute", [-.262, 1.70, 0], .068, .50, C, round=.1), *[cyl(f"node{i}", [-.262, y, 0], .080, .030, C, round=.5) for i, y in enumerate((1.60, 1.76, 1.925))], cyl("node_foot", [-.262, 1.49, 0], .098, .06, C, round=.3), cyl("bore", [-.262, 1.86, 0], .040, .3, G, mode="sub")]
    dragon = grp("dragon", [grp("loop", bodyd+scales)]+fins+head+legs)
    return ("Mass: a turned bell profile, a dragon spline arched as the loop, a flute tube. Cut: the hollow, tube bore, scale rings. Repeats: lotus petals round the shoulder, frame studs, medallion petals. "
            "Trim: friezes, four framed panels, lotus and cartouche reliefs clipped by swollen copies of the profile at two or three heights. Added: nine bosses per panel, dragon head, horns, claws. Bell quarters mirrored in x and z.",
            tags("bell", ["temple bell", "bronze bell", "great bell", "dragon bell", "gong"], "ceiling", {"Metal": {"material": "bronze", "finish": ["polished"]}}, setting=["shrine"], style=["sacred_buddhist", "ornate"]),
            [L("Metal", [grp("shell", shell)]+bands+crown+[panels, lotus]+seeds+curl+[cart, grp("tube", tube), dragon], .42, 1)])


# ---------------------------------------------------------------- tiled gate
def gate_tiled():
    ST, ST_D, W, W_D, W_L, T, T_D, T_L, IR, PL = "#a09d95", "#75726b", "#84502f", "#5b341e", "#9a6440", "#565b60", "#3f4347", "#70767b", "#33363a", "#ddd3bc"
    PX, PW = 1.06, .25; wi = PX-PW/2                       # post centre and width, half opening
    stone = [grp("base", [box("pad", [PX, .11, 0], [.42, .22, .46], ST, round=.06), box("chamfer", [PX, .245, 0], [.33, .07, .36], ST, round=.25), box("chip", [PX+.21, .22, .23], [.12, .09, .12], ST_D, mode="sub", rotate=[30, 40, 0])], mirror="x"),
             grp("step", [box("slab", [0, .065, .06], [1.72, .13, .50], ST, round=.06), box("joint", [.28, .065, .06], [.02, .4, 1], ST_D, mode="seam", blend=.012)])]
    frame_ = [grp("post", [box("shaft", [PX, 1.29, 0], [PW, 2.12, PW], W, round=.05), box("arris", [PX, 1.29, 0], [PW*.52, 1.85, PW+.2], W_D, mode="seam", blend=.010)], mirror="x"),
              box("sill", [0, .205, 0], [2*PX, .16, .20], W, round=.05), box("lintel", [0, 2.06, 0], [2*PX, .17, .20], W, round=.05), box("head_rail", [0, 2.36, 0], [2.62, .15, .19], W, round=.05),
              grp("slats", [box("slat", [0, 2.215, 0], [.05, .20, .07], W_D, repeat=lin(9, 1, 1, .205, 0, 0))]),
              box("stop", [wi-.02, 1.13, -.075], [.07, 1.72, .06], W_D, mirror="x")]
    # brackets on each post: a curved arm fore and aft carrying the eave beams
    arm = grp("arm", [box("beam", [PX, 2.36, 0], [.17, .20, 1.36], W, round=.04), cyl("under", [PX, 2.215, .66], .15, .4, W_D, axis="x", mode="sub", mirror="z"),
                      box("knee", [PX, 2.21, 0], [.15, .16, .56], W, round=.05), cyl("knee_cut", [PX, 2.10, .30], .14, .4, W_D, axis="x", mode="sub", mirror="z")], mirror="x")
    D, HR, ye = .98, .74, 2.42
    sag = .06*math.hypot(D, HR)
    from sdfkit import _arc
    zc, yc, RS = _arc(D, HR, sag); under = lambda z: ye+.02+yc-math.sqrt((RS+.07)**2-(z-zc)**2)      # underside of the tiles at depth z
    carp = [arm, cyl("eave_beam", [0, under(.52)-.165, .52], .072, 2.92, W, axis="x", mirror="z"), box("king_post", [PX, 2.64, 0], [.16, .56, .20], W, mirror="x"), cyl("ridge_beam", [0, under(0)-.14, 0], .08, 2.92, W, axis="x")]
    # rafters: one tilted pole repeated along the eave, mirrored to the back
    m = np.array([under(.52)-.055, .52]); g = (under(.56)-under(.48))/.08*1.0
    r0, r1 = m+np.array([-g*.50, -.50]), m+np.array([g*.40, .40]); dv = r0-r1; ln = float(np.hypot(*dv)); ta = math.degrees(math.atan2(dv[0], -dv[1]))
    raf = grp("rafters", [grp("one", [cyl("pole", [0, 0, 0], .048, ln, W_L, axis="z", round=.1)], rotate=[round(ta, 2), 0, 0])], at=R([0, (r0[0]+r1[0])/2, (r0[1]+r1[1])/2]), repeat=lin(13, 1, 1, .242, 0, 0))
    carp += [grp("rafter_rows", [raf], mirror="z"), box("eave_board", [0, under(.915)-.012, .915], [3.18, .055, .05], W_D, mirror="z", rotate=[28, 0, 0])]
    gable = [grp("gable", [poly("tri", [(-.72, 0), (.72, 0), (0, .50)], .07, PL)], at=[PX, 2.455, 0], rotate=[0, 90, 0], mirror="x")]
    WR = 3.24; p = WR/12
    roof = [slope("Slopes", WR, D, HR, T_D, T, t=.07, pitch=p, roll=.062, course=.27, at=[0, ye+.02, 0], discs=False),
            grp("eave_ends", [cyl("disc", [0, ye+.045, D+.005], .074, .09, T_L, axis="z", round=.12, repeat=lin(12, 1, 1, p, 0, 0)), cyl("disc_boss", [0, ye+.045, D+.055], .036, .04, T, axis="z", round=.5, repeat=lin(12, 1, 1, p, 0, 0)),
                              grp("drips", [cyl("lip", [0, ye+.085, D-.01], .150, .055, T, axis="z"), cyl("lip_cut", [0, ye+.135, D-.01], .135, .2, T, axis="z", mode="sub"), box("lip_clip", [0, ye-.02, D], [p-.12, .16, .4], T, mode="intersect")], repeat=lin(11, 1, 1, p, 0, 0))], mirror="z")]
    # curved main ridge: stacked courses between two arcs, ends lifted
    RR, yb, hr = 7.2, ye+HR-.03, .27
    rcyl = lambda n, r, w, c, **k: cyl(n, [0, yb+RR, 0], r, w, c, axis="z", **k)
    ridge = grp("ridge", [rcyl("wall", RR+.09, .17, T_L), rcyl("top", RR-hr, 1, T, mode="sub"), box("ends", [0, yb+.3, 0], [3.02, 1.6, 1], T, mode="intersect"),
                          rcyl("course1", RR-.05, 1, T_D, mode="seam", blend=.014), rcyl("course2", RR-.12, 1, T_D, mode="seam", blend=.014), rcyl("course3", RR-.19, 1, T_D, mode="seam", blend=.014)])
    cap = grp("ridge_cap", [rcyl("co", RR-hr+.045, .25, T), rcyl("ci", RR-hr-.05, 1, T, mode="sub"), box("cend", [0, yb+.3, 0], [3.16, 1.6, 1], T, mode="intersect"), box("cap_joints", [0, yb+.4, 0], [.016, 1, 1], T_D, mode="seam", blend=.010, repeat=lin(12, 1, 1, .27, 0, 0))])
    yend = yb+RR-math.sqrt((RR-hr)**2-1.5**2)
    finial = grp("ridge_end", [box("plate", [1.545, yend-.10, 0], [.09, .42, .30], T, round=.12), cyl("boss", [1.60, yend-.09, 0], .10, .05, T_L, axis="x", round=.3), box("horn", [1.55, yend+.11, 0], [.10, .15, .17], T, rotate=[0, 0, -18], round=.15)], mirror="x")
    # descending ridges near both gables, following the slope
    z_c, y_c = zc, yc+ye+.02; yd = under(.835)+.21
    sring = lambda n, ro, ri, w, c, zmax: grp(n, [cyl("o", [1.36, y_c, z_c], ro, w, c, axis="x"), cyl("i", [1.36, y_c, z_c], ri, w+1, c, axis="x", mode="sub"), box("ext", [1.36, ye+.6, zmax/2], [2, 2.4, zmax], c, mode="intersect")])
    desc = grp("descending", [sring("low", RS+.02, RS-.155, .15, T_L, .80), sring("cap", RS-.14, RS-.215, .20, T, .84), cyl("end", [1.36, yd, .835], .105, .08, T, axis="z", round=.12), cyl("end_boss", [1.36, yd, .885], .055, .05, T_L, axis="z", round=.4)], mirror="xz")
    roof += [ridge, cap, finial, desc]
    # leaves
    def leaf(s):
        w = wi-.004; x0, y0, y1 = s*w/2, .275, 1.985; h = y1-y0; ym = (y0+y1)/2; zf = .036
        wood = [grp("leaf", [box("boards", [x0, ym, 0], [w-.008, h, .07], W_L), box("board_joints", [x0, ym, 0], [w/4, 4, 1], W_D, mode="seam", blend=.013), box("board_joints2", [x0, ym, 0], [.004, 4, 1], W_D, mode="seam", blend=.013),
                             *[box(f"batten{i}", [x0, y, -.055], [w-.10, .11, .05], W, round=.1) for i, y in enumerate((.52, 1.13, 1.74))]])]
        iron = []
        for i, y in enumerate((.50, 1.13, 1.76)):
            q = s*(w-.02); l = .44 if i != 1 else .30
            iron += [grp(f"strap{i}", [box("bar", [q-s*l/2, y, zf], [l, .062, .032], IR), S("cylinder", "leafend", [q-s*(l+.02), y, zf], [.13, .032, .115], IR, rotate=[90, 0, 0]), box("tip", [q-s*(l+.085), y, zf], [.07, .07, .032], IR, rotate=[0, 0, 45]),
                                       box("notch", [q-s*(l-.075), y+.052, zf], [.055, .055, .2], IR, rotate=[0, 0, 45], mode="sub"), box("notch2", [q-s*(l-.075), y-.052, zf], [.055, .055, .2], IR, rotate=[0, 0, 45], mode="sub")])]
            iron.append(ball(f"studs{i}", [x0-s*.02, y, zf+.018], [.040, .040, .030], IR, repeat=lin(4, 1, 1, w/4.4, 0, 0)))
        xr = s*.125; yr = 1.13
        iron += [grp("ring_plate", [grp("lobes", [cyl("lobe", [0, 0, 0], .062, .035, IR, axis="z")], at=[xr, yr, zf], repeat=rad(4, .058, "z")), cyl("centre", [xr, yr, zf], .065, .037, IR, axis="z"), box("spire", [xr, yr+.12, zf], [.07, .07, .035], IR, rotate=[0, 0, 45]), box("spire2", [xr, yr-.12, zf], [.07, .07, .035], IR, rotate=[0, 0, 45])]),
                 ball("staple", [xr, yr+.012, zf+.03], [.050, .045, .07], IR),
                 grp("pull", [cyl("ro", [xr, yr-.062, zf+.040], .080, .028, "#4b4f54", axis="z", round=.4), cyl("ri", [xr, yr-.062, zf+.040], .052, .2, IR, axis="z", mode="sub")])]
        return wood, iron
    (wl, il), (wr, ir) = leaf(-1), leaf(1)
    return ("Mass: two square posts on stone pads, sill, lintel and head rail, a tiled two-slope roof. Cut: curved arm undersides, slot of slats over the lintel, notched strap ends. Repeats: rafters, tile rolls, eave discs, studs. "
            "Joints: boards, ridge courses and tile courses are seams. Symmetry: one side built, mirrored in x (roof also in z). Added: straps, ring pulls, ridge ends. The leaves are separate and swing on the posts.",
            tags("gate", ["house gate", "korean gate", "tiled gate", "double door", "entrance"], "ground", {"Stone": {"material": "granite"}, "Wood": {"material": "pine"}, "Plaster": {"material": "plaster"}, "Tile": {"material": "roof_tile"},
                 "Wood_left": {"material": "pine"}, "Metal_left": {"material": "iron", "hollow": True}, "Wood_right": {"material": "pine"}, "Metal_right": {"material": "iron", "hollow": True}}, setting=["home", "street"],
                 parts={"left_leaf": {"layers": ["Wood_left", "Metal_left"], "joint": "hinge", "pivot": [-wi, 0, 0], "axis": [0, 1, 0]}, "right_leaf": {"layers": ["Wood_right", "Metal_right"], "joint": "hinge", "pivot": [wi, 0, 0], "axis": [0, 1, 0]}},
                 sockets={"left": {"joins": "wall", "at": [-(PX+PW/2), 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [PX+PW/2, 0, 0], "dir": [1, 0, 0]}}),
            [L("Stone", stone, .9), L("Wood", frame_+carp, .75), L("Plaster", gable, .9), L("Tile", roof, .7), L("Wood_left", wl, .75), L("Metal_left", il, .5, 1), L("Wood_right", wr, .75), L("Metal_right", ir, .5, 1)])


TYPES = {"gate_tiled": "korean/architecture/gates", "bell_temple": "korean/props/religious", "duck_wedding": "korean/props/decor",
         "cradleboard": "native_american/props/household", "pipe_stone": "native_american/props/ceremonial", "canoe_birchbark": "native_american/props/vehicles"}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x

if __name__ == "__main__":
    memo = ROOT / "_scratch/he09/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
