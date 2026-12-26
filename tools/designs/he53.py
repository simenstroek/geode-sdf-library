"""HE53 First Nations: memorial pole with a chest front, argillite bear group, small grave house with a raven, cache on carved legs.
Maori: carved footbridge, house with a long veranda, high carved storehouse. Native American: horned serpent stone.
Usage: python tools/designs/he53.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
       python tools/designs/he53.py flat         (draws the flat designs in 2D to _scratch/he53/flat.png, no Geode)"""
import json, math, random, sys, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import he38, he40
from he38 import (Des, Post, S, box, cyl, ball, grp, lin, L, spl, R, bx, sin, cos, count, Mt, W, WL, WD, GR, BLK, RED, TEAL, CRM, YEL, CEDAR, PAINTED, put, tg, LL, flat_layers)
from he38 import eagle_head, raven_head, small_man
from he40 import eye2, tan
from sdfkit import lathe, rad
FN, MA = "first_nations/", "maori/architecture/"
TYPES = {"pole_mortuary": FN+"props/monuments", "statue_bear_mother": FN+"props/statues", "canoe_grave_house": FN+"props/monuments", "cache_carved_legs": FN+"architecture/buildings",
         "bridge_carved": MA+"bridges", "house_long_veranda": MA+"buildings", "storehouse_carved_high": MA+"buildings", "totem_serpent_mound": "native_american/props/monuments"}


# ================================================================ 1. memorial pole
def d_chest():
    """Right half of the chest front, metres; board 2.36 x 1.36, middle at 0: a broad calm face, its hands held up at both sides."""
    d = Des(); k = "black"
    eye2(d, .47, .245, .66, .47, -4, t=.11)
    # brow, and a band along the top
    d.st(k, [(.10, .545, .012), (.24, .585, .034), (.48, .605, .044), (.72, .565, .036), (.86, .47, .012)])
    d.st("red", [(0, .44, .050), (0, .56, .036)]); d.st(k, [(.065, .40, .012), (.045, .29, .022), (.060, .14, .030)])
    # nose: broad wings round a red heart
    d.st(k, [(0, .135, .022), (.06, .125, .028), (.125, .06, .036), (.115, -.015, .036), (.05, -.040, .024), (0, -.035, .020)], m=2); d.ov("red", .058, .040, .070, .055, -20)
    # mouth: one great ovoid of red lips, teeth in it
    d.ov(k, 0, -.330, 1.30, .500, bow=.22); d.ov(k, 0, -.330, 1.215, .420, cut=True, bow=.22); d.ov("red", 0, -.330, 1.175, .385, bow=.22); d.ov("red", 0, -.330, .960, .190, cut=True, bow=.2)
    for x in (.056, .168, .280, .386): d.ov("cream", x, -.334+.0*x, .098, .150, 0)
    # cheek and ear
    d.st("red", [(.72, -.12, .010), (.80, .00, .032), (.86, .14, .036), (.90, .27, .012)])
    # hand: palm ovoid with an eye in it, four fingers up, thumb in
    d.ov(k, .935, -.345, .36, .33, 0, rd=.62); d.ov(k, .935, -.350, .285, .250, 0, cut=True, rd=.62); d.ov("blue", .935, -.350, .255, .220, rd=.62); d.ov("blue", .935, -.350, .165, .125, cut=True, rd=.62); d.ov(k, .935, -.350, .120, .085, late=True)
    for i, (x, l) in enumerate(((.805, .16), (.893, .22), (.981, .23), (1.066, .17))): d.st(k, [(x, -.19, .036), (x+.006, -.19+l*.6, .040), (x+.010, -.19+l, .030)]); d.st("red", [(x+.004, -.13, .010), (x+.006, -.18+l*.7, .018), (x+.009, -.19+l*.95, .008)]); d.st(k, [(x+.004, -.13, .020), (x+.006, -.18+l*.7, .027), (x+.009, -.19+l*.95, .015)], cut=True)
    # shoulder line outside the eye
    d.st(k, [(.93, .60, .012), (1.04, .52, .036), (1.085, .36, .042), (1.07, .20, .034), (1.02, .11, .012)]); d.st("blue", [(.945, .46, .010), (.985, .37, .032), (.98, .27, .010)])
    return d
def whale_tier(P, y):
    """A whale that dives down the log: great toothed head below, back fin standing out in front, flukes at the top. 1.34 high."""
    P.R = .30; P.body(y+.60, .72)
    r = P.R = .330; h = y; w = P.l["w"]; w.append(cyl("head", [0, h+.31, 0], r, .62, W, round=.26))
    P.face(h, (38, .415, .094, .050, 8), ((4, .475, .030), (16, .520, .046), (38, .545, .052), (60, .510, .040), (82, .41, .014)), (.29, .195, .20), .046)
    # a long broad jaw, an oval drum wider than the log: mouth slit right round it, blunt nose without bridge
    e = lambda a, q=0: ((.335+q)*sin(a), r-.14+(.385+q)*cos(a)); go = lambda ys, q, rr: [(e(a, q)[0], h+v, e(a, q)[1], t) for a, v, t in zip((0, 24, 48, 70, 88, 100), ys, rr)]
    w.append(grp("muzzle", [S("cylinder", "jaw", [0, h+.185, r-.14], [.67, .35, .77], W, round=.42), box("nose", [0, h+.340, r-.05], [.36, .17, .30], W, round=.8, blend=.06),
        spl("mouth", go((.165, .167, .172, .185, .215, .25), .02, (.064, .064, .062, .056, .040, .018)), RED, 0, mode="sub", mirror="x")]))
    P.l["r"].append(grp("lips", [spl("upper", go((.247, .248, .252, .258, .272, .292), -.004, (.022, .023, .024, .023, .021, .014)), RED, .004), spl("lower", go((.083, .085, .092, .110, .150, .205), -.004, (.022, .023, .024, .023, .021, .014)), RED, .004)], mirror="x"))
    P.l["c"].append(grp("teeth", [spl(f"t{i}{j}", [(e(a, -.030)[0], h+.168+i*.003+s*.078, e(a, -.030)[1], .029), (e(a, -.026)[0], h+.168+i*.003+s*.008, e(a, -.026)[1], .012)], CRM) for i, a in enumerate((7, 21, 36, 53, 71)) for j, s in enumerate((1, -1))], mirror="x"))
    P.l["k"].append(grp("blowhole", [ball("lip", [0, h+.590, .285], [.13, .10, .09], BLK), ball("hole", [0, h+.595, .335], [.06, .045, .06], RED, mode="sub")]))
    P.R = .30
    # breast fins sweep back up the sides; back fin stands free; flukes spread under the bird
    P.bands("k", "fin", [[(58, y+.62, .070), (66, y+.76, .092), (80, y+.92, .080), (98, y+1.05, .040), (106, y+1.10, .012)]], .060, BLK); P.bands("b", "fin_joint", [[(62, y+.690, .042), (70, y+.785, .050)]], .070, TEAL); P.bands("k", "fin_heart", [[(65, y+.725, .020), (68, y+.755, .022)]], .078, BLK); P.bands("r", "fin_red", [[(79, y+.885, .040), (90, y+.985, .024), (98, y+1.04, .010)]], .070, RED)
    P.bands("w", "back", [[(0, y+.60, .13), (0, y+.90, .115), (0, y+1.14, .08)]], .018, W)
    P.l["k"].append(grp("back_fin", [spl("blade", [(0, y+.70, .24, .105), (0, y+.78, .40, .088), (0, y+.90, .52, .062), (0, y+1.03, .585, .030), (0, y+1.09, .60, .012)], BLK, .02), box("thin", [0, y+.9, .4], [.105, 1, 1], BLK, mode="intersect", blend=.02)]))
    P.l["r"].append(grp("fin_mark", [spl("stripe", [(0, y+.80, .375, .030), (0, y+.89, .475, .032), (0, y+.99, .545, .014)], RED), box("flat", [0, y+.9, .4], [.122, 1, 1], RED, mode="intersect")]))
    P.bands("r", "gill", [[(30, y+.66+.0*i, .012), (32+i*0, y+.78, .022), (30, y+.92, .010)] for i in range(1)], .024, RED)
    P.bands("k", "fluke", [[(0, y+1.13, .050), (18, y+1.17, .070), (42, y+1.235, .080), (66, y+1.245, .056), (82, y+1.19, .014)]], .070, BLK); P.bands("r", "fluke_red", [[(22, y+1.175, .022), (42, y+1.235, .038), (60, y+1.245, .020)]], .080, RED)
def eagle_tier(P, y):
    """Sitting eagle, wings folded forward to the breast. 1.33 high with its head."""
    P.R = .30; P.body(y+.02, .74)
    for i, a in enumerate((36, 57, 78, 99)): P.bands("kbkb"[i], "feather", [[(a+4, y+.54, .046), (a, y+.32, .052), (a-2, y+.13-.015*i, .044), (a-3, y+.03-.015*i, .014)]], .044-.005*i, (BLK, TEAL)[i % 2])
    P.bands("r", "quill", [[(a+1, y+.40, .010), (a-1, y+.25, .020), (a-2, y+.13, .008)] for a in (36, 78)], .054, RED)
    P.bands("k", "shoulder", [[(34, y+.60, .046), (58, y+.635, .072), (86, y+.62, .066), (104, y+.58, .03)]], .062, BLK); P.bands("w", "shoulder_gap", [[(48, y+.622, .030), (62, y+.635, .044), (80, y+.62, .030)]], .069, WL); P.bands("r", "shoulder_red", [[(56, y+.63, .024), (68, y+.632, .026)]], .078, RED)
    P.bands("w", "breast", [[(0, y+.60, .12), (0, y+.40, .11), (0, y+.22, .07)]], .016, WL); P.bands("r", "chevrons", [[(0, y+v, .024), (9, y+v+.035, .020), (17, y+v+.09, .010)] for v in (.50, .39, .28)], .028, RED)
    P.bands("y", "talons", [[(11+i*11, y+.130, .028), (10+i*11, y+.060, .028), (10+i*11, y-.015, .012)] for i in range(3)], .080, YEL)
    eagle_head(P, y+.77, .330, False)
def pole_mortuary():
    P = Post(.30); f, H, k = .30, 3.02, 1.5; w = P.l["w"]
    w += [cyl("log", [0, H/2, 0], .30, H, W), cyl("top", [0, H-.06, 0], .335, .14, WL, round=.15), grp("foot", [cyl("butt", [0, f/2, 0], .385, f, "#94603a", round=.10), box("splits", [0, f/2, 0], [.020, 1, .05], "#5f3a22", mode="sub", repeat=rad(7, .385))]),
          grp("back_hewn", [ball("scoop", [(-.05, .06)[i % 2], .52+i*.46, -.335], [.36, .52, .13], "#92603a") for i in range(5)], mode="sub")]
    whale_tier(P, f); eagle_tier(P, f+1.34); P.R = .30
    lay = put({}, P.done(), size=k); y = H*k; w = lay["Wood"]; X, h, D = 1.18, 1.36, 1.04; y0 = y+.14; zf = .54; FR = "#94683f"; BX = "#a5743f"
    w += [bx("bearer", -1.05, 1.05, y-.06, y+.16, .16, .40, FR, .08, mirror="z"),                                      # two squared bearers let into the head of the pole
          grp("chest", [bx("body", -.98, .98, y0, y0+1.22, zf-D, zf+.03, BX, .015), box("kerf", [.98, y0+.55, zf-D], [.05, 2, .05], GR, mode="sub", rotate=[0, 45, 0], mirror="x"),
                        *[ball("adze", R([x, y0+v, zf-D]), [.36, .48, .035], "#96683a", mode="sub") for x, v in ((-.6, .30), (-.1, .72), (.45, .36), (.66, .80), (-.55, .84))]]),
          grp("rim", [bx("b", -1.01, 1.01, y0+1.08, y0+1.20, zf-D-.03, zf, FR, .1)]), bx("foot_rim", -1.01, 1.01, y0+.0, y0+.11, zf-D-.03, zf, FR, .1),
          grp("lid", [bx("plank", -1.30, 1.30, y0+1.20, y0+1.34, zf-D-.16, zf+.28, "#9d7650", .12), bx("top_batten", .62, .80, y0+1.32, y0+1.42, zf-D-.10, zf+.20, FR, .15, mirror="x"), box("joint", [0, y0+1.34, zf-D/2+.06], [9, .03, .016], GR, mode="sub")]),
          grp("board", [bx("front", -X, X, y0-.13, y0-.13+h, zf, zf+.13, W, .06), box("seam", [0, y0+.55, zf], [9, .012, 1], GR, mode="seam") | {"blend": .010}]),
          bx("clamp", .56, .72, y0-.09, y0+.05, zf-.12, zf+.02, FR, .1, mirror="x")]
    # side of the chest: one red and black line on each
    lay["Wood_red"].append(grp("side", [bx("frame", .9, 1.0, y0+.20, y0+.98, zf-D+.14, zf-.14, RED, .1), bx("hole", .8, 1.2, y0+.28, y0+.90, zf-D+.22, zf-.22, RED, 0, mode="sub")], mirror="x"))
    for n, g in flat_layers(d_chest(), 0, {"black": .034, "red": .025, "blue": .020, "cream": .020}).items(): lay.setdefault(n, []).append(grp("both", [grp("on_board", g, at=R([0, y0-.13+h/2, zf+.13]))], mirror="x"))
    t = tg("memorial_pole", ["memorial pole", "mortuary pole", "totem pole", "crest pole", "carved pole", "chest pole"], "ground", lay)
    t["layers"]["Wood"] = {**CEDAR, "hollow": False}; t["layers"]["Wood"].pop("hollow")
    return ("Memorial pole with a chest at its top, 6 m. Mass: one thick cedar log on its uncut butt, adze scoops down the plain back. Two beings of our own keep the log's cylinder, bodies sunk, fins and wings left standing as bold bands: a whale that dives down the pole, great toothed head below, back fin standing free, flukes at the top; on the flukes an eagle with folded wings. Two squared bearers let into the head carry a closed bentwood chest with kerfed corners under a heavy lid plank; before it a broad board with one frontal face in crest style, teeth, hands held up at both sides, thin raised paint. Mirror x.",
            t, LL(lay))


# ================================================================ 2. argillite bear with a small person
AR, AL, AD = "#4d565d", "#68727a", "#262b30"
def recol(x, m):
    if isinstance(x, list): return [recol(q, m) for q in x]
    return {k: recol(v, m) if k == "children" else m.get(v, v) if k == "color" else v for k, v in x.items()}
def statue_bear_mother():
    """Unit: 1 = .42 m."""
    from beasts import Hide, side, front, back, look, groove, lay as onto, muscle, euler, rot
    from he27 import Skin2
    C = AR; m = dict(mirror="x")
    # ---- body: heavy haunches, sloping shoulders with the hump behind the neck
    P0 = .115
    body = [ball("belly", [0, P0+.225, -.045], [.50, .47, .46], C), ball("chest", [0, P0+.42, -.045], [.44, .44, .38], C, blend=.08), ball("hump", [0, P0+.525, -.105], [.36, .24, .27], C, blend=.07),
            ball("haunch", [.205, P0+.165, -.020], [.235, .35, .37], C, blend=.035, rotate=[-18, 0, -8], **m),
            grp("leg", [spl("thigh", [(.20, P0+.20, .02, .105), (.262, P0+.270, .150, .092), (.272, P0+.285, .215, .076)], C), spl("shin", [(.272, P0+.285, .215, .072), (.262, P0+.17, .235, .062), (.250, P0+.07, .215, .062)], C, .03), ball("foot", [.250, P0+.040, .255], [.135, .100, .235], C, blend=.03)], blend=.03, **m),
            grp("arm", [ball("shoulder", [.205, P0+.475, -.02], [.20, .28, .24], C, blend=.05, rotate=[12, 0, 10]), spl("upper", [(.225, P0+.46, .00, .085), (.262, P0+.355, .045, .078), (.255, P0+.300, .125, .068)], C, .04), spl("fore", [(.255, P0+.335, .10, .066), (.215, P0+.325, .205, .060), (.150, P0+.270, .270, .054)], C, .03)], blend=.03, **m),
            spl("neck", [(0, P0+.52, -.05, .17), (.004, P0+.62, .02, .150), (.012, P0+.70, .06, .13)], C, .06)]
    F = Skin2(body); out = list(body)
    # joints: an ovoid carved on shoulder and hip, U lines running from it
    def ovoid(n, v, x, y, a, b, turn=0):
        T = lambda u, w: (x+u*cos(turn)-w*sin(turn), y+u*sin(turn)+w*cos(turn)); lp = [T(a*math.copysign(abs(cos(t))**.75, cos(t)), b*math.copysign(abs(sin(t))**.8, sin(t))) for t in range(-90, 331, 30)]
        lp2 = [T(.45*a*cos(t), .42*b*sin(t)+.1*b) for t in range(-90, 331, 42)]
        return [groove(n, F, v, lp, .0125, AD, .013, **m), groove(n+"_in", F, v, lp2, .0115, AD, .012, **m)]
    sd = side(1)
    out += ovoid("hip", sd, -.055, P0+.165, .085, .072, 20)+ovoid("shoulder", sd, -.030, P0+.475, .070, .058, -15)
    out += [groove("u1", F, sd, [(-.165, P0+.10), (-.185, P0+.19), (-.135, P0+.275), (-.04, P0+.285), (.04, P0+.25)], .0125, AD, .013, **m), groove("u2", F, sd, [(-.10, P0+.56), (-.13, P0+.47), (-.115, P0+.39), (-.06, P0+.345)], .0125, AD, .013, **m),
            groove("shin_line", F, sd, [(.200, P0+.235), (.215, P0+.17), (.200, P0+.095)], .012, AD, .012, **m)]
    # back: spine as a row of ovoid beads, ribs curved off it
    for i, y in enumerate((.10, .185, .27, .355, .44)): out.append(onto(f"bead{i}", F, back, [(-.018, P0+y), (.018, P0+y)], .024, -.010, AL, .003))
    for i, (y, l) in enumerate(((.17, .11), (.255, .14), (.34, .155), (.425, .14))): out.append(groove(f"rib{i}", F, back, [(.050, P0+y+.01), (.050+l*.45, P0+y+.022), (.050+l, P0+y-.030)], [.009, .014, .009], AD, .013, **m))
    out.append(ball("tail", [0, P0+.045, -.262], [.075, .085, .07], C, blend=.015))
    # toes and claws
    for i in range(4):
        x = .250+(i-1.5)*.033; out += [spl(f"toe{i}", [(x, P0+.052, .315, .0215), (x+(i-1.5)*.004, P0+.032, .372, .0195)], C, .006, **m), spl(f"claw{i}", [(x+(i-1.5)*.004, P0+.036, .380, .0125), (x+(i-1.5)*.006, P0+.022, .412, .010)], AL, 0, **m)]
    # ---- the small person stands in its lap; both paws close round the waist
    child = recol(small_man(P0-.004, .245, .84), {WL: AL, W: AL, WD: AR, GR: AD})
    out.append(child)
    for i in range(4):
        y = P0+.262-i*.032; out += [spl(f"finger{i}", [(.136, y+.006, .315, .0205), (.100, y+.002, .356, .0190), (.066, y-.002, .363, .0165)], C, .004, **m), spl(f"nail{i}", [(.064, y-.002, .367, .0115), (.042, y-.006, .365, .010)], AL, 0, **m)]
    out.append(ball("paw", [.152, P0+.222, .292], [.090, .145, .105], C, blend=.02, **m))
    # ---- head in its own frame, middle at 0, face to +z; turned a little to its right and down
    H = [ball("skull", [0, .02, -.01], [.360, .315, .33], C), ball("cheek", [.092, -.055, .045], [.20, .20, .24], C, blend=.05, **m), box("snout", [0, -.070, .160], [.222, .200, .270], C, round=.62, blend=.05), box("bridge", [0, .005, .155], [.130, .11, .24], C, round=.6, blend=.03, rotate=[12, 0, 0]),
         spl("brow", [(.020, .058, .172, .020), (.075, .098, .158, .030), (.135, .088, .100, .024), (.168, .045, .045, .012)], C, .012, **m)]
    G = Skin2(H); hd = list(H); lk = lambda x, y: (np.array([x, y, 2.]), np.array([0, 0, -1.]))
    sg = lambda z, y: (np.array([2., y, z]), np.array([-1., 0, 0]))
    from he27 import eye as almond_eye, loop
    hd += [almond_eye("eye", G, look([.078, .040, .10], 24, 6), (0, 0), .054, AL, AL, AD, 8, slim=1.35, sink=-.02)]
    ears = [grp("ear", [ball("shell", [0, .035, 0], [.130, .165, .075], C, rotate=[0, 0, 0]), ball("cup", [0, .040, .040], [.080, .110, .055], AD, mode="sub"), ball("heart", [0, .022, .016], [.040, .060, .030], AL, blend=.004)], at=[.140, .125, -.025], rotate=[-6, 18, -22], blend=.018, **m)]
    # open mouth: slit round the snout, lips, teeth standing in it
    pt = [(0, -.104, .297), (.062, -.102, .280), (.106, -.097, .210), (.126, -.082, .125), (.140, -.055, .080)]
    hd += [spl("mouth", [(x, y, z, r) for (x, y, z), r in zip(pt, (.026, .026, .025, .021, .012))], AD, 0, mode="sub", **m),
           spl("lip_up", [(x*1.02, y+.030, z, .0125) for x, y, z in pt[:4]]+[(.150, -.045, .075, .010)], C, .004, **m), spl("lip_low", [(x*1.0, y-.029, z-.004, .0125) for x, y, z in pt[:4]]+[(.150, -.070, .070, .010)], C, .004, **m)]
    for i, (x, z) in enumerate(((.018, .281), (.053, .275))):
        hd.append(spl(f"tooth{i}", [(x, -.070, z, .0155), (x, -.096, z+.002, .0125)], AL, 0, **m)); hd.append(spl(f"toothl{i}", [(x, -.126, z-.004, .0145), (x, -.106, z, .0115)], AL, 0, **m))
    hd += [spl("fang", [(.086, -.070, .248, .0185), (.088, -.124, .250, .010)], AL, 0, **m), spl("fang_low", [(.101, -.130, .200, .0165), (.101, -.082, .202, .010)], AL, 0, **m), spl("molar", [(.114, -.068, .150, .015), (.114, -.108, .147, .012)], AL, 0, **m)]
    hd += [box("nose", [0, -.012, .284], [.120, .070, .060], C, round=.65, blend=.008), ball("nostril", [.033, -.016, .310], [.034, .028, .045], AD, mode="sub", rotate=[0, 0, 22], **m), spl("cheek_u", [(*q, .0115) for q in ((.165, -.095, .030), (.182, -.035, .012), (.180, .02, -.005))], AD, 0, mode="sub", **m),
           groove("crown", G, lk, [(0, .125), (.0, .085), (.0, .050)], [.008, .014, .009], AD, .012)]
    out.append(grp("head", hd+ears, at=[.012, P0+.715, .085], rotate=[7, -9, 2], blend=.03))
    # ---- plinth: the block it is cut from, rounded corners, a band of ovoids
    base = [box("block", [0, .058, .035], [.80, .116, .82], C, round=.30), box("ledge", [0, .350, .035], [1.2, .50, 1.2], AD, mode="seam", round=.3) | {"blend": .006}]
    ov = lambda n, x, w, h, d, **k: box(n, [x, .048, 0], [w, d, h], AD, bevel=.85, rotate=[90, 0, 0], **k)
    one = lambda n, x: grp(n, [ov("o", x, .158, .066, .024), ov("i", x, .122, .036, .05, mode="sub"), ov("h", x, .064, .016, .024)])
    row = lambda: [one(f"ov{i}", x) for i, x in enumerate((-.27, -.09, .09, .27))]
    base += [grp("band_front", row(), at=[0, 0, .445], mode="sub"), grp("band_back", row(), at=[0, 0, -.375], mode="sub"), grp("band_side", [grp("t", row(), at=[.40, 0, .035], rotate=[0, 90, 0])], mode="sub", **m)]
    st = [grp("carving", [grp("bear", out), grp("base", base)], size=.42)]
    lay = {"Stone": st}
    t = tg("statue", ["argillite carving", "bear statue", "slate carving", "bear mother", "stone bear", "northwest coast carving"], "surface", lay, depicts="bear")
    t["layers"] = {"Stone": Mt("slate", finish=["carved", "polished"])}; t["sockets"] = {"head": {"takes": "head", "at": R([.004, .372, .030]), "size": .150}}
    return ("Bear with a small person, cut from one block of black argillite and polished, 40 cm. Mass: a heavy sitting bear, one blended body: haunches, knees drawn up, hump behind the neck; the broad paws close round the waist of a small person who stands in its lap. Cut: open mouth with teeth, lidded eyes with drilled pupils, ear bowls, ovoid joints with U lines on shoulder and hip, ribs off a beaded spine down the back, claws. Rounded plinth with a band of ovoids on all sides. The head is turned a little. A carving of our own.",
            t, [L("Stone", st, .34)])


# ================================================================ main
def flat():
    from PIL import Image
    ims = [d_chest().raster(2.36, 1.36, 400)]+([globals()[n]().raster(*a) for n, a in (("d_grave", (2.0, 1.5, 400)),) if n in globals()])
    o = Image.new("RGB", (max(i.shape[1] for i in ims), sum(i.shape[0]+10 for i in ims))); y = 0
    for i in ims: o.paste(Image.fromarray(i), (0, y)); y += i.shape[0]+10
    o.save(ROOT/"_scratch/he53/flat.png")
def main(args):
    if args == ["flat"]: return flat()
    nf = ROOT/"_scratch/he53/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or [t for t in TYPES if t in globals()]:
        about, tag, layers = globals()[t](); d = ROOT/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tag, "layers": layers}, default=float))
        print(f"{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__": main(sys.argv[1:])
