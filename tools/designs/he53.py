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
from he40 import eye2, tan, roof, barge, man_face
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
    t["layers"] = {"Stone": Mt("slate", finish=["carved", "polished"])}; t["sockets"] = {"head": {"takes": "head", "at": R([.003, .378, .018]), "size": .152}}
    return ("Bear with a small person, cut from one block of black argillite and polished, 40 cm. Mass: a heavy sitting bear, one blended body: haunches, knees drawn up, hump behind the neck; the broad paws close round the waist of a small person who stands in its lap. Cut: open mouth with teeth, lidded eyes with drilled pupils, ear bowls, ovoid joints with U lines on shoulder and hip, ribs off a beaded spine down the back, claws. Rounded plinth with a band of ovoids on all sides. The head is turned a little. A carving of our own.",
            t, [L("Stone", st, .34)])


# ================================================================ 3. small grave house with a standing raven
def d_grave():
    """Right half of the front, metres, y from the foot of the wall; wall top 1.50-.52x: a round sun face with rays."""
    d = Des(); k = "black"; cy = .735
    ci = lambda r, w, c, a0=-90, a1=90, n=11, **q: d.st(c, [(r*cos(a0+(a1-a0)*i/(n-1)), cy+r*sin(a0+(a1-a0)*i/(n-1)), w) for i in range(n)], **q)
    ci(.405, .030, k)
    eye2(d, .165, cy+.105, .285, .190, -5, t=.12)
    d.st(k, [(.040, cy+.215, .010), (.11, cy+.262, .022), (.20, cy+.262, .026), (.285, cy+.205, .010)]); d.st("red", [(0, cy+.20, .026), (0, cy+.30, .020)])
    d.st(k, [(.030, cy+.13, .008), (.022, cy+.05, .013), (.055, cy-.015, .020), (.050, cy-.058, .018), (0, cy-.066, .015)], m=2)
    d.st("red", [(0, cy-.135, .018), (.09, cy-.132, .021), (.17, cy-.150, .018), (.215, cy-.180, .010)]); d.st("red", [(0, cy-.245, .021), (.09, cy-.240, .021), (.17, cy-.212, .017), (.215, cy-.185, .010)]); d.st(k, [(0, cy-.190, .016), (.09, cy-.188, .016), (.165, cy-.182, .010)])
    d.st("red", [(.27, cy-.02, .010), (.310, cy-.10, .026), (.275, cy-.20, .010)])
    for i, (a, l, w) in enumerate(((90, .20, .17), (58, .225, .185), (28, .30, .20), (0, .415, .215), (-30, .41, .215), (-61, .235, .19), (-90, .150, .16))):
        d.u(.458*cos(a), cy+.458*sin(a), l, w, a, t=.15, fill=("red", "blue")[i % 2], split=l > .19)
    return d
def raven(k=1.0):
    """Standing carved raven, feet on y 0, 1 high, face to +z: {layer key: shapes}."""
    from beasts import side, front, muscle, mark, spot, lay as onto, groove, back
    from he27 import Skin2
    m = dict(mirror="x"); C = BLK; o = {q: [] for q in "wkrbc"}
    b = [spl("trunk", [(0, .31, -.215, .085), (0, .43, -.075, .160), (0, .58, .035, .172), (0, .73, .070, .125), (0, .83, .075, .115)], C), ball("head", [0, .880, .095], [.235, .220, .285], C, blend=.05),
         muscle("thigh", (.085, .40, .01), (.100, .20, .045), .125, .165, C, .04, **m)]
    F = Skin2(b); o["k"] += b
    # wing: one folded blade from the shoulder to beside the tail, three long feathers stepped under it
    wing = [muscle("blade", (.168, .650, .035), (.150, .375, -.120), .085, .235, C, 0, long=1.15)]
    for i, (z, y, l) in enumerate(((-.290, .165, 1.06), (-.225, .160, 1.05), (-.150, .190, 1.04))): wing.append(muscle(f"feather{i}", (.172-.006*i, .52-.03*i, -.050+.035*i), (.128+.010*i, y, z), .044, .082, C, .006, long=l))
    o["k"] += [grp("wing", wing, **m), box("tail", [0, .215, -.335], [.185, .36, .050], C, rotate=[38, 0, 0], round=.3, blend=.02), grp("tail_cuts", [grp("t", [box("c", [0, -.05, -.026], [.010, .30, .022], "#0e0d0c", repeat=lin(3, 1, 1, .048, 0, 0))], at=[0, .215, -.335], rotate=[38, 0, 0])], mode="sub")]
    G = Skin2(b+[grp("wing", wing, **m)]); sd = side(1)
    # paint on the wing: ovoid eye in the shoulder, red splits down the feathers
    o["b"] += [mark("shoulder", G, sd, [(.055, .585), (.020, .625), (-.030, .605), (-.040, .555), (-.005, .520), (.040, .540), (.055, .585)], .0145, TEAL, .010, **m)]; o["r"] += [mark("shoulder_heart", G, sd, [(-.008, .575), (.020, .572)], [.018, .018], RED, .010, **m)]
    for i, q in enumerate((((-.105, .455), (-.170, .335), (-.250, .235)), ((-.060, .425), (-.110, .320), (-.185, .225)), ((-.010, .425), (-.055, .325), (-.118, .240)))): o["r"].append(mark(f"split{i}", G, sd, q, [.006, .0165, .005], RED, .010, **m))
    # bare breast with red chevrons
    o["w"].append(onto("breast", F, front, [(0, .72), (0, .62), (0, .51), (0, .42)], [.045, .088, .086, .035], [-.036, -.074, -.072, -.028], WL))
    B = Skin2(b+o["w"]); o["r"] += [mark(f"chevron{i}", B, front, [(0, y), (.034, y+.022), (.058, y+.056)], [.013, .012, .005], RED, .009, **m) for i, y in enumerate((.60, .53, .46))]
    # head: straight long beak just dipping at the tip, red gape, eye in a blue-green socket
    o["k"].append(grp("beak", [spl("upper", [(0, .885, .175, .072), (0, .885, .300, .058), (0, .872, .420, .042), (0, .845, .500, .026), (0, .800, .535, .011)], C), box("cheeks", [0, .8, .3], [.098, 1, 1], C, mode="intersect", blend=.01), ball("nostril", [.050, .895, .290], [.030, .024, .055], RED, mode="sub", **m)]))
    o["r"] += [spl("lower", [(0, .822, .170, .040), (0, .815, .300, .032), (0, .812, .400, .022), (0, .812, .455, .010)], RED), mark("gape", F, sd, [(.190, .835), (.145, .822), (.085, .805), (.040, .780)], [.020, .024, .018, .008], RED, .012, **m)]
    az = lambda x, y: (np.array([.6, y, .165+x+.35]), np.array([-.86, 0, -.51]))
    from beasts import look
    lk = look([.0, .905, .090], 62, 0)
    o["b"].append(spot("socket", F, lk, (.0, .0), (.140, .090), TEAL, .006, 6, **m)); E = Skin2(b+o["b"]); o["c"].append(spot("white", E, lk, (.0, .0), (.094, .050), CRM, .007, 4, **m)); E = Skin2(b+o["b"]+o["c"]); o["k"].append(spot("iris", E, lk, (.004, .0), (.040, .044), C, .007, **m))
    o["k"].append(onto("brow", F, lk, [(-.085, .020), (-.040, .058), (.020, .064), (.075, .030)], [.012, .021, .022, .010], .004, C, 0, **m))
    # feet
    o["w"].append(grp("foot", [spl("shank", [(.100, .235, .040, .040), (.100, .120, .035, .029), (.100, .040, .040, .031)], WL)]+[spl(f"toe{i}", [(.100, .040, .040, .027), (.100+.070*sin(a), .038, .040+.075*cos(a), .025), (.100+.120*sin(a), .020, .040+.125*cos(a), .020)], WL, .006) for i, a in enumerate((-28, 4, 36, 180))], **m))
    o["k"].append(grp("claws", [spl(f"claw{i}", [(.100+.115*sin(a), .028, .040+.120*cos(a), .017), (.100+.150*sin(a), .010, .040+.158*cos(a), .010)], C) for i, a in enumerate((-28, 4, 36, 180))], **m))
    return o
def low_ridge(g, y, x, w, t):
    """Ridge boards of he40.roof brought down to a small roof."""
    for q in g["children"]:
        if q["name"].startswith("ridge_board"): q["at"] = R([math.copysign(x, q["at"][0]), y, q["at"][2]]); q["size"] = R([w, t, q["size"][2]])
    return g
def canoe_grave_house():
    X, Z, E, PK = 1.00, .84, .98, 1.50; zf = Z; FR = "#8a5d38"; FL = "#9c7147"; y0 = .10
    A = math.degrees(math.atan2(PK-E, X)); cl = lambda up, c: [box("slope", R([-s*10*sin(A), PK+up-10*cos(A), 0]), [30, 20, 40], c, rotate=R([0, 0, -s*A]), mode="intersect") for s in (1, -1)]
    w = [grp("walls", [bx("mass", -X, X, .04, PK, -Z, Z, W), *cl(0, W), box("boards", [0, 1, 0], [.012, 9, 9], GR, mode="seam", repeat=lin(7, 1, 1, .287, 0, 0)) | {"blend": .010}, box("side_boards", [0, .55, 0], [9, .012, .01], GR, mode="seam") | {"blend": .010}]),
         grp("lap_boards", [box("lap", [X, .28+i*.27, 0], [.05+.02*(i % 2), .262, 2*Z-.1], ("#94623a", "#8a5a35")[i % 2], round=.08, rotate=[0, 0, -2]) for i in range(3)], mirror="x"),
         bx("sill_f", -X-.10, X+.10, 0, .13, Z-.08, Z+.09, FL, .15, mirror="z"), bx("sill_s", X-.08, X+.09, 0, .12, -Z, Z, FL, .15, mirror="x"),
         grp("corner_posts", [cyl("post", [X-.02, .46, Z-.02], .095, .90, FR, round=.08), cyl("band", [X-.02, .30, Z-.02], .105, .06, WL, round=.3), cyl("band2", [X-.02, .78, Z-.02], .105, .06, WL, round=.3)], mirror="xz"),
         cyl("plate", [X-.02, E-.02, 0], .070, 2*Z+.62, FL, axis="z", round=.15, mirror="x"), cyl("ridge", [0, PK-.05, 0], .085, 2*Z+.62, FL, axis="z", round=.15),
         barge(X, E, PK, Z+.235, .24, .15, .055, FR, dy=.015), barge(X, E, PK, -Z-.235, .24, .15, .055, FR, dy=.015),
         low_ridge(roof(X, E, PK, -Z-.27, Z+.27, .24, 3, 5, w=.25, t=.042, pal=("#8b6f55", "#7c624a", "#977a5e", "#846850")), PK+.062, .13, .30, .045)]
    for s in (1, -1):                                               # weight poles over the boards, tied over the ridge
        (u, v), a = he40.on_slope(X, E, PK, .62, .082); w.append(cyl(f"weight{s}", R([s*u, v, 0]), .040, 2*Z+.74, FR, axis="z", round=.2))
    # the raven stands on a block astride the ridge at the front
    yb = PK+.30; zb = .50; w += [grp("saddle", [box("block", [0, PK+.17, zb-.02], [.42, .26, .52], FL, round=.12), *[box("seat", R([s*10*sin(A), PK+.06-10*cos(A), 0]), [30, 20, 40], FL, rotate=R([0, 0, -s*A])) for s in ()]])]
    lay = {"Wood": w}; put(lay, raven(), at=R([0, yb-.006, zb]), size=.90)
    for n, g in flat_layers(d_grave(), 0, {"black": .022, "red": .016, "blue": .013, "cream": .013}).items(): lay.setdefault(n, []).append(grp("both", [grp("on_wall", g, at=[0, 0, zf])], mirror="x"))
    t = tg("grave_house", ["grave house", "memorial house", "spirit house", "small plank house", "shrine", "raven carving"], "ground", lay, depicts="raven")
    t["layers"]["Wood"] = {**CEDAR, "hollow": True}
    return ("Small grave house, 2.4 m high with its raven. Mass: a low closed cedar house cut by two roof planes; upright boards in front as seams, lapped boards on the long sides, no door. Added: sill logs, round corner posts with two bands, wall plates and ridge pole that run out under the bargeboards, three courses of roof boards held by weight poles. The front carries a round sun face of our own with a ring of red and blue-green rays, half and mirrored, thin raised paint. On a block astride the ridge stands a carved raven: folded wings with an ovoid in the shoulder and split feathers, bare breast with chevrons, long straight beak. Mirror x.",
            t, LL(lay))


# ================================================================ 4. log cache on four carved legs
STAIN, STD = "#a2553a", "#6e3524"
def frog_tier(P, y):
    """Crouching frog: broad head with a mouth from side to side, bulging eyes, hands on the ground. 1.0 high."""
    P.R = .30; P.body(y+.02, .46)
    P.bands("w", "thigh", [[(96, y+.10, .070), (88, y+.32, .085), (66, y+.36, .080), (52, y+.20, .062), (56, y+.06, .050)]], .050, STAIN); P.bands("w", "arm", [[(40, y+.42, .055), (30, y+.27, .058), (24, y+.12, .050)]], .058, STAIN)
    P.bands("w", "fingers", [[(12+i*12, y+.10, .024), (10+i*13, y+.028, .024)] for i in range(3)], .080, "#b96c4c")
    P.bands("w", "belly", [[(0, y+.38, .08), (0, y+.16, .08)]], .010, STAIN)
    h = y+.46; r = P.R = .330; w = P.l["w"]; w.append(cyl("head", [0, h+.24, 0], r, .52, STAIN, round=.34))
    w.append(grp("jaw", [S("cylinder", "muzzle", [0, h+.165, .02], [.74, .30, .78], STAIN, round=.55), box("slit", [0, h+.165, .5], [2, .050, 1.1], STD, mode="sub"), ball("nostril", [.055, h+.265, .385], [.036, .030, .06], STD, mode="sub", mirror="x")]))
    P.bands("w", "gape", [[(0, h+.165, .05), (40, h+.165, .05), (80, h+.165, .05)]], .012, STD)
    P.R = r; P.socket(42, h+.40, (.22, .18, .18)); P.l["b"].clear(); P.eyes.append((42, h+.400, .080, .058, 6, r+.030))
    P.bands("k", "brow", [[(14, h+.455, .018), (28, h+.505, .032), (46, h+.520, .036), (66, h+.480, .026), (80, h+.41, .010)]], .046, BLK)
def carved_leg():
    P = Post(.30); f = .50; w = P.l["w"]; H = f+2.06
    w += [cyl("log", [0, H/2, 0], .30, H, STAIN), cyl("butt", [0, f/2, 0], .335, f-.02, "#b07a52", round=.06), cyl("collar", [0, f-.03, 0], .345, .05, STD, round=.2)]
    frog_tier(P, f); y = f+1.0
    # a person above, arms round the drawn-up knees
    P.R = .30; P.body(y+.0, .46)
    P.bands("w", "arm", [[(94, y+.40, .062), (88, y+.22, .068), (66, y+.15, .062), (38, y+.20, .054)]], .054, STAIN); P.bands("w", "leg", [[(66, y+.05, .058), (50, y+.30, .068), (30, y+.34, .064), (22, y+.14, .052), (22, y+.05, .046)]], .034, "#ad5f43")
    P.bands("w", "fingers", [[(38-i*8, y+.235-.0*i, .022), (30-i*8, y+.150, .021)] for i in range(4)], .074, "#b96c4c")
    man_face(P, y+.46); o = P.done(); o.pop("b")
    return {k: recol(v, {W: STAIN, WL: "#b96c4c", WD: STD, TEAL: STD}) for k, v in o.items()}
def cache_carved_legs():
    X, Z = 1.34, 1.36; LX, LZ, k = 1.10, 1.12, .60; FL = "#9c7550"; LG = ("#a87a4c", "#9a6d43"); yb = 1.52; yf = 1.93; E, PK = yf+1.36, yf+2.30; r = .098; pt = .176
    A = math.degrees(math.atan2(PK-E, X)); dw, dh = .80, 1.42; y0 = yf+.02
    under = lambda c, up=0: [box("slope", R([-s*10*sin(A), PK+up-10*cos(A), 0]), [30, 20, 40], c, rotate=R([0, 0, -s*A]), mode="intersect") for s in (1, -1)]
    n1 = 7; n2 = 13
    w = [  # legs carry two bearers, these two joists, then the floor
        cyl("bearer", [0, yb+.115, LZ], .125, 2*X+.62, FL, axis="x", round=.10, mirror="z"),cyl("joist", [LX, yb+.28, 0], .110, 2*Z+.60, "#8c6642", axis="z", round=.10, mirror="x"),
        bx("floor", -X-.20, X+.20, yf-.075, yf, -Z-.22, Z+.22, "#a98058", .04), box("floor_joints", [0, yf, 0], [9, .035, .014], GR, mode="sub", repeat=lin(1, 1, 11, 0, 0, .262))]
    # gable walls: logs along x up into the gable; long walls half a log higher, their ends cross at the corners
    front = [grp("logs_x", [cyl("log", [0, 0, 0], r, 2*X+.40, LG[0], axis="x", round=.12)], at=[0, yf+.09+pt*(n2-1)/2, 0], repeat=lin(1, n2, 1, 0, pt, 0)), bx("chink", -X+.02, X-.02, yf, PK, -.055, .055, "#6d4a2e")]
    w += [grp("gables", [grp("wall", front, at=[0, 0, Z-.12]), *under(LG[0], -.05)], mirror="z")]
    w += [grp("doorway", [bx("hole", -dw/2, dw/2, y0, y0+dh, Z-.5, Z+.5, WD)], mode="sub"),
          grp("long_walls", [grp("logs_z", [cyl("log", [0, 0, 0], r, 2*Z+.40, LG[1], axis="z", round=.12)], at=[X-.12, yf+.09+pt/2+pt*(n1-1)/2, 0], repeat=lin(1, n1, 1, 0, pt, 0)), bx("chink", X-.17, X-.065, yf, E-.04, -Z+.1, Z-.1, "#6d4a2e")], mirror="x")]
    w += [bx("jamb", dw/2-.01, dw/2+.115, y0, y0+dh+.02, Z-.24, Z+.045, "#b08a60", .06, mirror="x"), bx("lintel", -dw/2-.16, dw/2+.16, y0+dh, y0+dh+.12, Z-.24, Z+.06, "#b08a60", .06), bx("threshold", -dw/2-.115, dw/2+.115, yf-.01, y0+.03, Z-.24, Z+.10, "#b08a60", .06)]
    # purlins and ridge log show their ends under the roof
    for i, x in enumerate((0, .62)):
        w.append(cyl(f"purlin{i}", R([x, PK-x*(PK-E)/X-.125, 0]), .085, 2*Z+.74, FL, axis="z", round=.10, **({"mirror": "x"} if x else {})))
    w += [barge(X, E, PK, Z+.40, .42, .13, .05, "#8a6340", dy=.0), barge(X, E, PK, -Z-.40, .42, .13, .05, "#8a6340", dy=.0),
          low_ridge(roof(X, E, PK, -Z-.44, Z+.44, .42, 4, 8, w=.27, t=.05, pal=("#8b7053", "#7c6348", "#977b5c", "#84694c")), PK+.072, .14, .34, .05)]
    rider = lambda s: {"name": f"rider{s}", "brush": "cylinder", "from": R([-s*.13, PK+.215, s*.045]), "to": R([s*.52, PK+.215-.65*tan(A), s*.045]), "radius": .036, "color": FL, "blend": 0, "round": .2}
    w.append(grp("riders", [rider(1), rider(-1)], repeat=lin(1, 1, 7, 0, 0, .46)))
    lay = {"Wood": w}
    for q, g in put({}, carved_leg(), size=k).items(): lay.setdefault(q, []).append(grp("legs", [grp("leg", g, at=[LX, 0, LZ])], mirror="xz"))
    t = tg("storehouse", ["cache", "food cache", "raised cabin", "log cache", "granary", "hut on stilts"], "ground", lay, parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([-dw/2, 0, Z]), "axis": [0, 1, 0]}})
    t["layers"]["Wood_door"] = CEDAR
    from sh19 import door
    return ("Log cache on four carved legs, 4.3 m high. Mass: a small cabin of whole logs whose ends cross at the corners, long walls half a log higher than the gables; hollow and bare inside. It stands on two round bearers and two joists over four round cedar legs, stained red-brown: each is carved into a crouching frog below and a sitting person above, bodies sunk, limbs left standing, faces outward, on a plain butt. Cut: the doorway. Added: door frame, purlin ends under the gables, four courses of roof boards, ridge boards held by crossed riders. Moving: plank door. No ladder: that is a piece of its own. Mirror x and z.",
            t, LL(lay)+[L("Wood_door", door(0, Z-.02, dw-.02, dh-.045, y0+.035), .82)])


# ================================================================ Maori parts
import he35
from he35 import face, whorl, band, rings, RL, RM, RD, SHELL, CARVED as MCARVED
MR = he35.RED
from he35 import put as mput, tags as mtags
ROPEC, OLD, OLD2, OLD3 = "#b0905c", "#94775a", "#84684c", "#a3856a"
def tie(n, at, r, h=.09, ax="y", **k): return cyl(n, at, r, h, ROPEC, axis=ax, round=.45, **k)


# ================================================================ 5. footbridge with four carved posts
def bridge_post():
    """Square post of .27, 2.12 high, face towards +z, scrolls on +z and +x. (wood, shell)"""
    a = .135; H = 1.70; w = [bx("post", -a, a, 0, H, -a, a, MR, .06), bx("collar", -a-.022, a+.022, .90, .965, -a-.022, a+.022, RL, .25), bx("collar_top", -a-.022, a+.022, H-.055, H+.005, -a-.022, a+.022, RL, .25)]
    zg = a-.024
    def panel():
        k = [bx("field", -a+.028, a-.028, 1.0, 1.615, zg, .4, RM, mode="sub", rd=.05), *whorl("up", .018, 1.510, .086, zg-.004, 1.15, 200, 1, RL, .034, .0112), *whorl("low", -.018, 1.100, .086, zg-.004, 1.15, 20, 1, RL, .034, .0112),
             *band("stem", [(-.078, 1.500, .014), (-.066, 1.400, .024), (-.010, 1.318, .030), (.012, 1.292, .030), (.066, 1.210, .024), (.078, 1.110, .014)], zg+.002, notch=(1, 5)), *band("leaf", [(.082, 1.385, .012), (.060, 1.345, .021), (.066, 1.300, .012)], zg, line=False), *band("leaf2", [(-.082, 1.225, .012), (-.060, 1.265, .021), (-.066, 1.310, .012)], zg, line=False)]
        return k
    side = panel(); w += [side[0], grp("side_field", [grp("t", [dict({x: y for x, y in side[0].items() if x != "mode"})], rotate=[0, -90, 0])], mode="sub"), grp("Front", side[1:]), grp("Side", panel()[1:], rotate=[0, -90, 0])]
    head, eyes = face([bx("block", -.5, .5, 0, 1.22, -.95, 0, MR, .12)], h=1.22, tongue=(.32, .46, 0), cheek=1, crown=2, notch=True)
    at = dict(at=[0, H-.03, a+.028], f=.345)
    w += [mput("Head", head, **at), bx("crown", -a-.012, a+.012, H+.365, H+.425, -a-.012, a+.012, RL, .5),
          grp("Head_sides", [grp("t", whorl("temple", .0, H+.195, .128, a+.022, 1.4, 90, 1, RL, .022, .0125), rotate=[0, s*90, 0]) for s in (1, -1)]), grp("Head_back", whorl("nape", 0, H+.195, .128, .148, 1.4, 90, 1, RL, .022, .0125), rotate=[0, 180, 0]),
          grp("foot_cuts", [grp("ring", [bx("o", -1, 1, y-.011, y+.011, -1, 1, RD), bx("i", -a+.016, a-.016, 0, 2, -a+.016, a-.016, RD, mode="sub")]) for y in (.62, .70, .78)], mode="sub")]
    return w, [mput("Eyes", eyes, **at)]
def bridge_carved():
    X, D, zp = 2.5, .95, .86; pa = 2.36; rn = random.Random(5)
    timber = [cyl("beam", [0, D-.215, .52], .135, 2*X-.10, OLD2, axis="x", round=.12, mirror="z"),
              grp("bearers", [cyl("bearer", [0, 0, 0], .085, 2*zp+.52, OLD3, axis="z", round=.12)], at=[0, D-.405, 0], repeat=lin(5, 1, 1, 1.18, 0, 0))]
    n = 21; st = 2*X/n; cols = (OLD, "#9b7e61", "#8b6f53")
    for j in range(3):                                                  # planks: three runs with their own length, thickness and tone
        m = n//3; timber.append(box(f"planks{j}", R([(j-1)*st, D-.045+(0, .006, -.004)[j], (.02, -.03, .01)[j]]), R([st-.018, .075, 1.62+(0, .07, -.05)[j]]), cols[j], round=.16, repeat=lin(m, 1, 1, 3*st, 0, 0)))
    timber += [grp("posts", [cyl("post", [0, .96, zp], .078, 1.92, "#8a6a4a", round=.12), cyl("top_cut", [0, 1.60, zp], .3, .02, "#5f4732", mode="seam") | {"blend": .010}], repeat=lin(3, 1, 1, 1.18, 0, 0)) | {"children": [cyl("post", [0, .96, s*zp], .078, 1.92-.05*(s < 0), "#8a6a4a", round=.12) for s in (1, -1)]},
               *[{"name": f"rail{s}", "brush": "cylinder", "from": R([-X+.02, 1.735+.02*s, s*(zp-.115)]), "to": R([X-.02, 1.745-.015*s, s*(zp-.115)]), "radius": .055, "color": OLD3, "round": .2, "blend": 0} for s in (1, -1)]]
    rope = [grp("rail_ties", [grp("tie", [box("a", [0, 0, 0], [.040, .205, .315], ROPEC, round=.45, rotate=[0, 0, 32]), box("b", [0, 0, 0], [.040, .205, .315], ROPEC, round=.45, rotate=[0, 0, -32])], at=[0, 1.74, s*(zp-.045)]) for s in (1, -1)], repeat=lin(3, 1, 1, 1.18, 0, 0)),
            grp("foot_ties", [tie("wrap", [0, D-.405, s*zp], .100, .16) for s in (1, -1)], repeat=lin(3, 1, 1, 1.18, 0, 0)),
            cyl("beam_tie", [1.18, D-.29, .52], .165, .10, ROPEC, axis="x", round=.4, mirror="xz")]
    w, e = bridge_post(); at = [grp("turn", w, rotate=[0, 90, 0])]; ae = [grp("turn", e, rotate=[0, 90, 0])]
    place = lambda k: grp("Posts", [grp("post", k, at=[pa+.0, 0, zp])], mirror="xz")
    return ("Footbridge, 5 m, deck .95 over its feet. Mass: two whole log beams on five round bearers. Repeats: 21 planks in three runs of slightly different length and thickness, three pairs of round posts that carry the handrails, crossed lashings. At the four ends square posts, painted red ochre and carved: a head with slanted notched brows, shell eyes and a flat tongue looks towards whoever comes, under it on two sides a sunk field with two double spirals joined by a notched stem. Flat square ends at x +-2.5: it repeats at a pitch of 5 m or meets a path. Mirror x and z.",
            mtags("bridge", ["footbridge", "wooden bridge", "carved bridge", "river crossing", "plank bridge", "walkway"], "ground", {"Wood": Mt("log", condition=["weathered"]), "Wood_carved": MCARVED, "Rope": Mt("rope"), "Shell": SHELL}, setting=["town"], depicts="ancestor"),
            [L("Wood", timber, .85), L("Wood_carved", [place(at)], .62), L("Rope", rope, .9), L("Shell", [place(ae)], .25)])


# ================================================================ 6. house with a long veranda
import he18
from he18 import small_face, post_v, beam_h, thatch, lashes, reeds, under
RC = {he18.W: MR, he18.WD: RD, he18.WM: RM, he18.WL: RL}
def red(x): return recol(x, RC)
def no_notch(x):
    """Without the fine notches down a strand: they cost much and cannot be seen on hidden or small parts."""
    return {**x, "children": [no_notch(q) for q in x["children"] if not q["name"].endswith("_notches")]} if "children" in x else x
def fringe(roof_, run, lz, th):
    """he18.thatch with a fine cut fringe instead of its few big bites."""
    k = roof_[0]["children"][0]["children"][0]["children"]; k[:] = [q for q in k if not q["name"].startswith("ragged")]
    k += [grp("fringe", [box("bite", [run+.105, th*.4, 0], [.13, 1, .050], "#a5854a", rotate=[0, a, 0])], at=[0, 0, o], repeat=lin(1, 1, int((lz-.1)/p), 0, 0, p), mode="sub") for a, o, p in ((14, .05, .29), (-20, -.06, .37))]
    return roof_
def turned(n, k): return grp(n, k, rotate=[0, 90, 0])                    # a roof whose ridge runs along z, laid along x
def carved_corner(x, z, y0, y1, w, face_h, tiers=2):
    """Square post carved on the front and on its outer side, a small face on both; for x > 0, mirror it. (wood, shell)"""
    fw, fe = small_face("post_face", face_h, [0, y1-face_h*1.12, w/2-.01]); one = lambda: [post_v("carving", 0, y0, y1, w, .10, w/2-.05, tiers, top=face_h*1.05, bold=.105, line=False), fw]
    at = R([x, 0, z]); return grp("Corner", [bx("core", -w/2, w/2, y0, y1, -w/2, w/2-.02, MR), *red(one()), grp("out", red(one()), rotate=[0, 90, 0])], at=at), grp("Corner_eyes", [fe, grp("out", [fe], rotate=[0, 90, 0])], at=at)
def railing(n, l, y0, y1, d=.075):
    """Rail between two posts, centred, along x: top and bottom rail, flat pickets with a cut waist and a knob."""
    m = round(l/.17); st = l/m; h = y1-y0; ym = (y0+y1)/2
    return [box(n+"_top", [0, y1-.045, 0], [l+.04, .09, d+.045], MR, round=.2), box(n+"_low", [0, y0+.045, 0], [l+.04, .09, d+.02], MR, round=.1), box(n+"_line", [0, y1-.045, (d+.045)/2], [l, .018, .02], RD, mode="sub"),
            box(n+"_picket", [0, ym, 0], R([.100, h-.12, d*.62]), RL, repeat=lin(m, 1, 1, st, 0, 0)), grp(n+"_waist", [grp("w", [cyl("c", [st/2, y, 0], st*.36, 1, RD, axis="z", round=0)], repeat=lin(m+1, 1, 1, st, 0, 0)) for y in (ym+h*.17, ym-h*.17)], mode="sub"),
            ball(n+"_knob", [0, ym, d*.30], R([.062, .062, .05]), RL, repeat=lin(m, 1, 1, st, 0, 0))]
def house_long_veranda():
    A = 32.0; tn = tan(A); cs = cos(A); hx, hz, zi = 3.25, 2.0, .62; fl = .44; pt = 2.76; ap = pt+hz*tn; run = (hz+.36)/cs; th = .27; xe = 3.62
    wood, shell, floor, reed = [], [], [], []
    # plinth of squared stone, deck, steps
    stone = [bx("plinth", -hx-.28, hx+.28, 0, .34, -hz-.28, hz+.28, "#8f8d84", .06), box("bed", [0, .175, 0], [20, .016, 20], "#5e5c55", mode="seam") | {"blend": .020}]
    stone += [grp(f"heads{i}", [box("h", [0, 0, 0], [.016, .165, 20], "#5e5c55")], at=[o, y, 0], repeat=lin(m, 1, 1, p, 0, 0), mode="seam", blend=.020) for i, (y, m, p, o) in enumerate(((.26, 9, .80, 0), (.088, 8, .86, .1)))]
    stone += [grp(f"side_heads{i}", [box("h", [0, 0, 0], [20, .165, .016], "#5e5c55")], at=[0, y, o], repeat=lin(1, 1, m, 0, 0, p), mode="seam", blend=.020) for i, (y, m, p, o) in enumerate(((.26, 6, .78, 0), (.088, 5, .84, .12)))]
    floor += [bx("deck", -hx-.17, hx+.17, .33, fl, -hz-.17, hz+.19, "#9a7a58", .08), box("deck_lines", [0, fl, 0], [20, .03, .014], "#5b4430", mode="sub", repeat=lin(1, 1, 16, 0, 0, .27)),
              bx("step1", -1.02, 1.02, 0, .15, hz+.1, hz+.92, "#a3845f", .1), bx("step2", -.96, .96, .1, .30, hz+.1, hz+.58, "#94744f", .1)]
    # posts: carved corners, two plainer ones at the steps with a carved waist, engaged posts at the front wall and the back
    cw, ce = carved_corner(hx, hz, fl-.02, pt-.10, .36, .40); wood.append(grp("Corners", [cw], mirror="x")); shell.append(grp("Corner_eyes", [ce], mirror="x"))
    mx = .98; wst = [bx("post", mx-.12, mx+.12, fl-.02, pt-.05, hz-.12, hz+.12, MR, .06), bx("cap", mx-.17, mx+.17, pt-.54, pt-.42, hz-.16, hz+.16, RL, .15), bx("boss", mx-.145, mx+.145, 1.36, 1.86, hz-.145, hz+.145, MR, .25),
                      *whorl("up", mx, 1.72, .098, hz+.138, 1.15, 200, 1, RL, .026, .0120, notch=False), *whorl("low", mx, 1.50, .098, hz+.138, 1.15, 20, -1, RL, .026, .0120, notch=False), bx("foot", mx-.155, mx+.155, fl-.01, fl+.13, hz-.155, hz+.155, RL, .12)]
    wood.append(grp("Step_posts", wst, mirror="x"))
    wood += [bx("wall_post", hx-.15, hx+.15, fl-.02, pt+.05, zi-.13, zi+.13, MR, .05, mirror="x"), bx("back_post", hx-.15, hx+.15, fl-.02, pt+.0, -hz-.13, -hz+.13, MR, .05, mirror="x"),
             grp("back_mid", [bx("post", 1.03, 1.23, fl, pt, -hz-.11, -hz+.09, MR, .05)], mirror="x"), bx("wall_mid", -.10, .10, fl, pt+.55, zi-.05, zi+.13, MR, .05)]
    # wall plates, a carved beam along the front, ridge pole, tie beams, painted rafters
    wood += [bx("plate_back", -hx-.22, hx+.22, pt-.14, pt+.03, -hz-.12, -hz+.12, MR, .1), bx("plate_front", -hx-.22, hx+.22, pt-.18, pt+.02, hz-.10, hz+.10, MR, .1), red(beam_h("Front_beam", pt-.295, hx+.26, .27, .24, hz+.02, [(.40, .86), (1.34, 1.80), (2.28, 2.74)], mid=.10, line=False)),
             cyl("ridge_pole", [0, ap-.13, 0], .11, 2*xe-.10, MR, axis="x", round=.1), bx("wall_beam", -hx, hx, pt-.16, pt-.02, zi-.09, zi+.13, MR, .1),
             bx("tie_beam", hx-.10, hx+.10, pt-.20, pt-.02, -hz, hz, MR, .08, mirror="x"),
             turned("Rafters", [grp("half", [grp("turned", [box("rafter", [run*.485, -.06, 0], [run*.97, .12, .11], "#9c3526", repeat=lin(1, 1, 9, 0, 0, .84))], at=[0, ap, 0], rotate=[0, 0, -A])], mirror="x")])]
    # bargeboards with double spirals at both gables, a face where they meet
    w = .34; Ln = (hz+.42)/cs; b = [box("plank", [Ln/2-.15, -w/2, 0], [Ln+.3, w, .11], MR, round=.05), box("field", [Ln/2+.12, -w/2, .055], [Ln-.52, w-.08, .06], RM, mode="sub", round=.05)]
    for i, x in enumerate((.62, 1.15, 1.68, 2.21)): b += whorl(f"w{i}", x, -w/2+.0, .108, .022, 1.2, (200, 20)[i % 2], (1, -1)[i % 2], RL, .034, .0118, notch=False)
    for i, x in enumerate((.885, 1.415, 1.945)): b += [box("loz", [x, -w/2, .030], [.075, .075, .045], RL, rotate=[0, 0, 45])]
    barge_ = grp("Barge", [grp("board", b, rotate=[0, 0, -A]), box("half", [5, 0, 0], [10, 20, 4], MR, mode="intersect")], at=[0, ap+th*.72, xe+.045], mirror="x")
    gf, ge = small_face("gable_face", .50, [0, ap-.30, xe+.09]); wood.append(grp("Gables", [turned("g", [barge_, red(gf)])], mirror="x")); shell.append(grp("Gable_eyes", [turned("g", [ge])], mirror="x"))
    # walls of reed bundles
    g = reeds("gable_wall", -zi, hz, fl, ap, [0, 0, hx-.02], "x", extra=[under(A, ap-.03, he18.REED), under(-A, ap-.03, he18.REED)])
    dx, dw, dh, wx, ww, wh, ws = -2.02, .92, 1.66, 2.02, 1.10, .80, 1.22; y0 = fl
    front = reeds("front_wall", -hx, hx, fl, pt+.10, [0, 0, zi], "x"); front = grp("Front_wall", [front, bx("door_hole", dx-dw/2-.05, dx+dw/2+.05, 0, y0+dh+.06, zi-.5, zi+.5, he18.REEDD, mode="sub"), bx("window_hole", wx-ww/2-.05, wx+ww/2+.05, ws-.05, ws+wh+.05, zi-.5, zi+.5, he18.REEDD, mode="sub")])
    reed += [grp("Gable_walls", [turned("g", [g])], mirror="x"), front, reeds("back_wall", -hx, hx, fl, pt, [0, 0, -hz], "x")]
    batt = lambda y: [bx("batten_f", .2, hx-.1, y-.04, y+.04, zi+.06, zi+.115, RL, .2, mirror="x")]
    wood += [bx(f"batten_b{i}", -hx, hx, y-.045, y+.045, -hz-.12, -hz-.06, RL, .2) for i, y in enumerate((.95, 1.75))]+[bx(f"batten_s{i}", hx+.04, hx+.10, y-.045, y+.045, -hz, zi, RL, .2, mirror="x") for i, y in enumerate((.95, 1.75))]
    wood += [bx("wainscot", -1.12, 1.12, .98, 1.07, zi+.05, zi+.13, MR, .2), bx("wainscot_low", -1.12, 1.12, fl-.01, fl+.10, zi+.05, zi+.13, MR, .1), box("wainscot_post", [0, (fl+1)/2, zi+.09], [.09, .60, .07], MR, repeat=lin(5, 1, 1, .48, 0, 0)), box("wainscot_boards", [0, (fl+1)/2, zi+.05], [2.2, .60, .06], "#7c4a2c")]
    # door and window with carved surrounds
    z0 = zi+.10; dr, de = he18.frame("Door_frame", dw, dh, .24, .34, .17, [dx, y0, z0], over=.10); wn, we = he18.frame("Window_frame", ww, wh, .20, .30, .17, [wx, ws, z0], over=.10); wood += red([no_notch(dr), wn]); shell += [de, we]
    wood += [bx("window_sill", wx-ww/2-.30, wx+ww/2+.30, ws-.11, ws+.01, z0-.10, z0+.14, MR, .12), bx("door_sill", dx-dw/2-.24, dx+dw/2+.24, fl-.02, fl+.05, z0-.18, z0+.10, MR, .12)]
    leaf = [bx("leaf", dx-dw/2-.04, dx+dw/2+.04, fl+.045, fl+dh+.03, z0-.11, z0-.045, "#7a4527", .03), box("planks", [dx, 1, z0], [.012, 9, 1], "#4a2a17", mode="seam", repeat=lin(2, 1, 1, .32, 0, 0)) | {"blend": .012}, box("batten", [dx, fl+dh/2, z0-.035], [dw-.06, .10, .045], "#8f5a36", round=.15, repeat=lin(1, 2, 1, 0, .95, 0)), box("pull", [dx+.33, fl+.86, z0-.02], [.06, .22, .07], "#8f5a36", round=.4)]
    shut = [bx("shutter", wx-ww/2-.04, wx+ww/2+.04, ws-.0, ws+wh+.03, z0-.11, z0-.045, "#7a4527", .03), box("planks", [wx, 1, z0], [.012, 9, 1], "#4a2a17", mode="seam", repeat=lin(3, 1, 1, .30, 0, 0)) | {"blend": .012}, box("pull", [wx+.38, ws+.40, z0-.02], [.055, .20, .07], "#8f5a36", round=.4)]
    # railings: two front bays, both ends
    fb0, fb1 = mx+.12, hx-.18; wood.append(grp("Front_rails", [grp("bay", railing("rail", fb1-fb0, fl+.10, fl+.92), at=R([(fb0+fb1)/2, 0, hz]))], mirror="x"))
    s0, s1 = zi+.13, hz-.18; wood.append(grp("End_rails", [grp("bay", railing("rail", s1-s0, fl+.10, fl+.92), at=R([hx, 0, (s0+s1)/2]), rotate=[0, 90, 0])], mirror="x"))
    roof_, top = thatch("Thatch", ap, A, run, -xe, xe, th, 5, ridge=.15); fringe(roof_, run, 2*xe, th); poles, ties = lashes("Poles", top, A, run, -xe, xe, th, [run*.30, run*.62, run*.92], ridge=.15, count=9)
    wood += [turned("Roof_poles", [poles]), bx("ridge_board", -xe-.10, xe+.10, top+.135, top+.20, -.11, .11, MR, .2)]
    t = mtags("house", ["veranda house", "house with a porch", "maori house", "whare", "carved house", "thatched house"], "ground",
              {"Wood": MCARVED, "Wood_floor": Mt("lumber"), "Stone": Mt("stone"), "Thatch": Mt("thatch"), "Reed": Mt("reed"), "Rope": Mt("rope"), "Shell": SHELL, "Wood_door": Mt("lumber"), "Wood_shutter": Mt("lumber")}, setting=["town"],
              parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": R([dx, fl, z0-.08]), "axis": [1, 0, 0]}, "shutter": {"layers": ["Wood_shutter"], "joint": "slide", "pivot": R([wx, ws, z0-.08]), "axis": [1, 0, 0]}})
    return ("House with a long veranda, 7 m along x. Mass: a plinth of squared stone, a boarded deck, a room of reed bundles behind, one thatched roof of 32 degrees over room and veranda; bare and hollow inside. Cut: doorway and window through the reeds, sunk carving fields, waisted pickets, stone joints. Repeats: reed bundles, rafters, pickets, thatch courses, ridge ties. Added: red ochre timber: corner posts with double spirals and faces on two sides, two posts with a carved waist at the steps, carved front beam, bargeboards with spirals and a face at both gables, railings. Moving: sliding door and shutter. Mirror x but for door and window.",
            t, [L("Wood", wood, .62), L("Wood_floor", floor, .8), L("Stone", stone, .9), L("Thatch", [turned("Roof", roof_)], .95), L("Reed", reed, .9), L("Rope", [turned("Ties", [ties])], .9), L("Shell", shell, .25), L("Wood_door", leaf, .65), L("Wood_shutter", shut, .65)])


# ================================================================ 7. high carved storehouse
def spiral_leg(h, r=.145):
    """Round leg carved with two strands that wind up it, a wide rounded cap; stands on y 0, faces +z. (wood, shell)"""
    y0, y1 = .16, h-.42; k = []
    def strand(a0, dr, rr, n=9, turns=1.05): return [((r+dr)*math.sin(math.radians(a0+360*turns*i/(n-1))), y0+(y1-y0)*i/(n-1), (r+dr)*math.cos(math.radians(a0+360*turns*i/(n-1))), rr*(.6 if i in (0, n-1) else 1)) for i in range(n)]
    k += [cyl("shaft", [0, h/2, 0], r, h, MR, round=.05)]
    for j, a in enumerate((0, 180)):
        k += [spl(f"strand{j}", strand(a, .002, .036), RL), spl(f"line{j}", strand(a, .036, .0125), RD, mode="sub"), spl(f"valley{j}", strand(a+90, .012, .030), RD, mode="sub")]
    k += [cyl("foot", [0, .07, 0], r+.030, .14, MR, round=.2), cyl("neck", [0, y1+.035, 0], r+.024, .07, RL, round=.4), lathe("cap", [0, h, 0], [[.10, -.36], [r+.01, -.33], [r+.030, -.20], [r+.060, -.10], [r+.085, -.04], [r+.085, .01]], MR)]
    fw, fe = small_face("leg_face", .34, [0, h-.36, r-.012]); return k+[red(fw)], [fe]
def storehouse_carved_high():
    A = 38.0; tn = tan(A); cs = cos(A); hx, hz, zi = 1.38, 1.50, 1.02; H = 1.42; fl = H+.36; wy = fl+1.16; ap = wy+hx*tn+.03; run = (hx+.34)/cs; th = .25; ze = 1.78; PL, PL2 = "#83392b", "#75301f"
    wood, shell = [], []
    lw, le = spiral_leg(H)
    for to, k, n in ((wood, lw, "legs"), (shell, le, "leg_eyes")):      # three before and three behind, faces outward; one in the middle of each side
        to += [grp("Row_"+n, [grp("row", k, at=R([0, 0, hz-.14]), repeat=lin(3, 1, 1, hx-.12, 0, 0))], mirror="z"), grp("Side_"+n, [grp("leg", k, at=R([hx-.12, 0, 0]), rotate=[0, 90, 0])], mirror="x")]
    # floor: bearers, boards; a carved board all round it
    wood += [bx("bearer", hx-.24, hx-.02, H-.03, H+.12, -hz+.02, hz-.02, RM, .1, mirror="x"), bx("bearer_mid", -.11, .11, H-.03, H+.12, -hz+.02, hz-.02, RM, .1), bx("floor", -hx-.02, hx+.02, H+.11, fl, -hz-.02, hz+.02, RM, 0)]
    sb = lambda half, xs: red(beam_h("sill", 0, half, .40, .11, 0, xs, mid=.05, line=False))
    wood += [grp("Sill_front", [grp("s", [sb(hx+.26, [(.24, .62), (.98, 1.38)])], at=[0, H+.19, hz+.075])], mirror="z"), grp("Sill_side", [grp("s", [grp("t", [sb(hz+.12, [(.24, .62), (.98, 1.36)])], rotate=[0, 90, 0])], at=[hx+.075, H+.19, 0])], mirror="x")]
    wood += [bx("sill_top", -hx-.26, hx+.26, fl+.015, fl+.065, hz-.02, hz+.16, RL, .2, mirror="z"), bx("sill_top_s", hx-.02, hx+.155, fl+.013, fl+.060, -hz, hz, RL, .2, mirror="x")]
    # side walls: lapped boards between carved uprights
    for i in range(5): wood.append(box(f"side_board{i}", [hx-.045, fl+.125+.225*i, 0], [.075, .245, 2*hz-.10], (PL, PL2)[i % 2], rotate=[0, 0, -5], round=.08, mirror="x"))
    up = lambda n, w, y1, d=.10, tiers=1: red(post_v(n, 0, fl+.02, y1, w, d, 0, tiers, line=False, bold=.105))
    wood += [grp("Side_uprights", [grp("s", [grp("t", [up("upright", .34, wy)], rotate=[0, 90, 0])], at=[hx+.035, 0, 0], repeat=lin(1, 1, 3, 0, 0, hz-.17))], mirror="x"), bx("plate", hx-.10, hx+.10, wy-.06, wy+.08, -ze+.12, ze-.12, MR, .1, mirror="x")]
    # gable walls: upright boards, joints as seams; the front one stands back and has the doorway
    dw, dh = .60, .98; d0 = fl+.08
    def gable(n, z, holes=()): return grp(n, [bx("wall", -hx+.02, hx-.02, fl, ap, z-.045, z+.045, PL), under(A, ap-.03, PL), under(-A, ap-.03, PL), box("joints", [0, fl+1, z], [.014, 9, 1], RD, mode="seam", repeat=lin(11, 1, 1, .245, 0, 0)) | {"blend": .016}, *holes])
    wood += [gable("Front_wall", zi, [bx("doorway", -dw/2-.02, dw/2+.02, d0-.02, d0+dh+.02, zi-.5, zi+.5, RD, mode="sub")]), gable("Back_wall", -hz+.10)]
    fr, fe = he18.frame("Door_frame", dw, dh, .20, .29, .13, [0, d0, zi+.075], over=.12); wood.append(red(fr)); shell.append(fe); wood.append(bx("door_sill", -dw/2-.24, dw/2+.24, fl, d0+.01, zi-.05, zi+.17, MR, .1))
    wood += [grp("Back_uprights", [grp("t", [grp("a", [up("upright", .34, wy+.12)], at=[-hx+.19, 0, hz-.02])], rotate=[0, 180, 0])], mirror="x"), grp("Back_mid", [grp("a", [no_notch(up("upright", .34, wy+.62))], at=[0, 0, hz-.02])], rotate=[0, 180, 0]),
             bx("back_rail", -hx+.1, hx-.1, wy-.02, wy+.09, -hz-.02, -hz+.08, RL, .1)]
    # wide carved uprights at the corners of the front, with faces
    ah = wy+.02; aw, ae = small_face("Amo_face", .36, [0, ah-.42, .055]); at = [hx-.10, 0, hz+.0]
    wood.append(grp("Amo", [grp("a", [red(post_v("amo", 0, fl+.02, ah, .40, .13, 0, 1, top=.40, bold=.105, line=False)), red(aw)], at=at)], mirror="x")); shell.append(grp("Amo_eyes", [grp("a", [ae], at=at)], mirror="x"))
    # roof
    roof_, top = thatch("Thatch", ap, A, run, -ze, ze, th, 4, ridge=.12); fringe(roof_, run, 2*ze, th); poles, ties = lashes("Poles", top, A, run, -ze, ze, th, [run*.34, run*.80], ridge=.12, count=5); wood.append(poles)
    wood += [cyl("ridge_pole", [0, ap-.12, 0], .085, 2*ze-.1, MR, axis="z", round=.1), grp("Rafters", [grp("t", [box("rafter", [run*.48, -.045, 0], [run*.95, .09, .10], "#9c3526", repeat=lin(1, 1, 5, 0, 0, .80))], at=[0, ap, 0], rotate=[0, 0, -A])], mirror="x")]
    apex = ap+th/cs+.05; Ln = (hx+.62)/cs
    wood.append(red(he18.maihi("Maihi", apex, ze+.045, A, Ln, .40, .11, [(.46, .84), (1.12, 1.50)], .44)))
    wood.append(grp("Back_barge", [grp("t", [box("board", [Ln/2-.1, -.15, 0], [Ln+.1, .28, .09], MR, round=.05), box("line", [Ln/2, -.15, -.045], [Ln, .022, .02], RD, mode="sub"), box("half", [5, 0, 0], [30, 20, 4], MR, mode="intersect")], rotate=[0, 0, -A]), box("half", [5, 0, 0], [10, 20, 4], MR, mode="intersect")], at=[0, apex-.04, -ze-.03], mirror="x"))
    # apex block: chevrons cut deep, a face under them; a lower plain one behind
    chev = [box(f"chev{i}{s}", R([s*.075, apex+.28-.155*i, ze+.155]), [.21, .036, .055], RD, rotate=[0, 0, s*38]) for i in range(3) for s in (1, -1)]
    wood += [grp("Apex", [bx("block", -.145, .145, apex-.58, apex+.42, ze-.05, ze+.155, MR, .08), grp("cuts", chev, mode="sub"), bx("cap", -.17, .17, apex+.36, apex+.44, ze-.07, ze+.175, RL, .3)]), bx("back_block", -.12, .12, apex-.40, apex+.20, -ze-.10, -ze+.06, MR, .15), box("back_cut", [0, apex+.10, -ze-.10], [.3, .03, .04], RD, mode="sub")]
    kf, ke = small_face("Koruru", .46, [0, apex-.70, ze+.13]); wood.append(red(kf)); shell.append(ke)
    leaf = [bx("leaf", -dw/2-.03, dw/2+.03, d0+.015, d0+dh+.03, zi-.025, zi+.045, "#7a4527", .04), box("joint", [0, d0+.5, zi], [.012, 9, .3], "#4a2a17", mode="seam", repeat=lin(2, 1, 1, .22, 0, 0)) | {"blend": .012}, box("batten", [0, d0+dh/2, zi+.055], [dw-.05, .085, .05], "#8f5a36", round=.15, repeat=lin(1, 2, 1, 0, .56, 0)), box("pull", [.20, d0+dh/2, zi+.065], [.055, .19, .08], "#8f5a36", round=.4)]
    t = mtags("storehouse", ["pataka", "raised storehouse", "carved storehouse", "food store", "granary", "house on stilts"], "ground",
              {"Wood": MCARVED, "Thatch": Mt("thatch"), "Rope": Mt("rope"), "Shell": SHELL, "Wood_door": Mt("lumber")}, setting=["town"], parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": R([0, d0, zi]), "axis": [1, 0, 0]}})
    return ("High carved storehouse, 4.9 m. Mass: a gabled house of boards, bare and hollow inside, on eight round legs with wide caps. Cut: the low doorway, sunk fields, deep winding valleys round the legs, chevrons in the apex block, board joints. Repeats: legs in a mirrored row and a mirrored pair, side boards, thatch courses. Added: a carved board with double spirals round the whole floor, carved uprights on all four sides, faces on the legs, front uprights, lintel and gable, fingered bargeboards. All timber red ochre, eyes of shell. Moving: sliding door. No ladder: a piece of its own. Mirror x.",
            t, [L("Wood", wood, .62), L("Thatch", roof_, .95), L("Rope", [ties], .9), L("Shell", shell, .25), L("Wood_door", leaf, .65)])


# ================================================================ 8. horned, feathered serpent on an upright stone
def totem_serpent_mound():
    from beasts import boulder
    from he02 import smooth
    from he05 import meander
    C, C2, CG, CD, S_, SL = "#b88e64", "#a97f57", "#9b7350", "#59402c", "#b4694a", "#c98662"; H, zf = 2.22, .215
    # the slab: a thick block split and broken on all sides, top slanting, face dressed flat
    k = [bx("mass", -.66, .66, 0, H, -.29, .27, C)]
    pl = lambda n, p, r, c=C2, soft=.02: grp(n, [box("p", [0, 2, 0], [6, 4, 6], c)], at=R(p), rotate=list(r), mode="sub", blend=soft)
    k += [pl("top_l", [-.25, H-.03, 0], [0, 0, 13]), pl("top_r", [.30, H-.02, 0], [0, 0, -21]), pl("shoulder_l", [-.57, 1.90, 0], [0, 6, 47]), pl("shoulder_r", [.57, 1.80, 0], [0, -8, -52]), pl("top_back", [0, H-.10, -.20], [-48, 5, 4]), pl("top_front", [.1, H-.02, .22], [38, -6, 0], C),
          pl("side_l", [-.625, 1.0, 0], [0, 12, 87.5]), pl("side_r", [.63, 1.1, 0], [0, -9, -86.5]), pl("edge_lb", [-.56, 1.0, -.20], [-38, 0, 74], C), pl("edge_rb", [.56, .9, -.20], [-42, 0, -78], C), pl("edge_rf", [.60, 1.5, .23], [30, 0, -80], C), pl("edge_lf", [-.60, .7, .23], [34, 0, 80], C),
          pl("back_top", [0, 1.55, -.250], [-84, 0, 0]), pl("back_low", [0, .55, -.285], [-93, 0, 0]),
          *[box(f"chip{i}", R(p), R(s), C2, rotate=list(r), mode="sub", blend=.012) for i, (p, s, r) in enumerate((([.67, .66, .25], [.20, .30, .16], [20, 35, -14]), ([-.66, 1.36, .25], [.16, .26, .14], [-12, -38, 10]), ([.62, 1.32, -.27], [.22, .34, .20], [10, 40, 8]), ([-.64, .55, -.28], [.24, .28, .20], [-14, 42, -8]), ([-.30, 2.17, .22], [.26, .14, .20], [30, 10, 20])))]]
    foot = bx("foot", -.70, .70, 0, .11, -.33, .33, C2, .35)
    # face: a sunk field that follows the stone's outline, a border left standing
    field = grp("field", [bx("a", -.50, .525, .30, 1.965, zf, .6, CG), pl("cl", [-.50, 1.80, 0], [0, 0, 44], CG, 0), pl("cr", [.525, 1.66, 0], [0, 0, -50], CG, 0), pl("cs", [-.50, 1.0, 0], [0, 0, 84], CG, 0)], mode="sub", blend=.012)
    # serpent: coil from the tail in the middle outwards, up the right side, neck over to the left
    cx, cy = -.02, .86; pts = []
    n = 30; a1 = 2*360+0
    for i in range(n):
        t = i/(n-1); a = 40+(a1-40)*t; r = .055+.350*t**.95; pts.append((cx+r*cos(a), cy+r*sin(a)*1.02, .030+.044*min(1, t*1.6)))
    pts += [(.392, 1.06, .076), (.375, 1.24, .076), (.280, 1.385, .074), (.130, 1.435, .070), (.010, 1.455, .066)]
    z = lambda r: zf+r*.30
    body = [spl("coil", [(x, y, z(r), r) for x, y, r in pts], S_, .006)]
    mid = [(x, y) for x, y, _ in pts[5:-1]]; rs = [r for *_, r in pts[5:-1]]
    zig = spl("back_pattern", [(x, y, z(.074)+.071, .0125) for x, y in meander(smooth([(x, y) for x, y in mid[8:]], 2), .030, .062, .5)], CD, mode="sub"); zig["curvature"] = 0
    zig2 = spl("back_pattern_in", [(x, y, z(.058)+.056, .0115) for x, y in meander(smooth([(x, y) for x, y in mid[:9]], 2), .020, .052, .5)], CD, mode="sub"); zig2["curvature"] = 0
    # plumes stand off the outside of the neck, largest behind the head
    fe = []
    for i, (x, y, a, l) in enumerate(((.105, 1.500, 62, .27), (.215, 1.470, 42, .27), (.310, 1.410, 32, .20), (.385, 1.310, 24, .13))):
        q = lambda u, v=0: (x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)); w = .042
        fe += [spl(f"plume{i}", [(*q(-.03), zf+.006, w*.55), (*q(l*.35, .008), zf+.012, w), (*q(l*.72, .004), zf+.010, w*.92), (*q(l, -.012), zf+.002, w*.35)], SL), spl(f"quill{i}", [(*q(.0), zf+.050, .0105), (*q(l*.40, .008), zf+.056, .0125), (*q(l*.85), zf+.048, .0105)], CD, mode="sub"),
               *[box(f"barb{i}{j}", R([*q(l*(.42+.24*j), s*.030), zf+.050]), [.055, .011, .045], CD, rotate=[0, 0, a+s*38], mode="sub") for j in (0, 1) for s in (1, -1)]]
    # rattle at the heart of the coil
    tail = [ball(f"rattle{i}", R([pts[0][0]-.018-.030*i*1.0, pts[0][1]-.012*i-.005, zf+.012]), [.050-.006*i, .066-.010*i, .070], SL, blend=.003) for i in range(3)]
    # head in its own frame, looking left (-x), 1 = one head length
    hd = [ball("skull", [.18, .05, 0], [.62, .50, .46], S_), box("snout", [-.22, .015, .0], [.60, .30, .36], S_, round=.65, blend=.07), box("jaw", [-.10, -.150, .0], [.66, .15, .32], S_, round=.6, blend=.02),
          spl("mouth", [(-.60, -.075, .13, .030), (-.30, -.085, .17, .030), (0, -.075, .19, .028), (.20, -.030, .20, .018)], CD, mode="sub"), box("fang", [-.36, -.095, .135], [.045, .10, .06], "#d9c3a0", cone=.5, rotate=[180, 0, 0]),
          ball("nostril", [-.42, .075, .150], [.060, .042, .08], CD, mode="sub"), spl("brow", [(-.12, .165, .15, .030), (.06, .235, .17, .048), (.24, .225, .16, .040), (.37, .13, .12, .020)], SL, .012),
          cyl("eye_bed", [.07, .085, .20], .092, .10, CD, axis="z", mode="sub"), cyl("lid", [.07, .085, .165], .080, .10, SL, axis="z", round=.3), cyl("lid_in", [.07, .085, .215], .052, .06, CD, axis="z", mode="sub"),
          spl("horn", [(.12, .24, .02, .085), (.10, .46, .03, .074), (.20, .68, .03, .056), (.40, .82, .02, .036), (.60, .82, .0, .016)], SL, .012), *[box(f"horn_ring{i}", R([.105+.012*i, .37+.085*i, .10]), [.20, .020, .05], CD, rotate=[0, 0, (4, -10, -22)[i]], mode="sub") for i in range(3)],
          spl("tongue", [(-.50, -.08, .05, .032), (-.70, -.10, .04, .030), (-.80, -.09, .03, .028)], SL), spl("fork_up", [(-.79, -.09, .03, .028), (-.90, -.02, .03, .026), (-.96, .07, .02, .018)], SL), spl("fork_low", [(-.79, -.09, .03, .028), (-.92, -.13, .03, .026), (-1.02, -.20, .02, .018)], SL)]
    hp = dict(at=[-.085, 1.455, zf+.030], rotate=[0, 0, 6], size=.33)
    eye_ = [grp("Eye", [cyl("bead", [.07, .085, .175], .050, .10, "#3fa7a0", axis="z", round=.4)], **hp)]
    # rain and cloud: a stepped cloud over it, falling lines; a stepped band at the foot, all cut in
    cloud = grp("cloud", [bx("a", -.215, .135, 1.805, 1.835, zf-.03, .4, CD), *[bx(f"s{i}", x0, x1, y0, y1, zf-.03, .4, CD) for i, (x0, x1, y0, y1) in enumerate(((-.215, -.187, 1.805, 1.880), (.107, .135, 1.805, 1.880), (-.215, -.115, 1.855, 1.882), (.035, .135, 1.855, 1.882), (-.142, -.115, 1.855, 1.935), (.035, .062, 1.855, 1.935), (-.142, .062, 1.910, 1.937)))]], at=[.02, .02, 0], mode="sub")
    fret = grp("fret", [grp("one", [bx("a", -.085, .085, .030, .055, -.03, .3, CD), bx("b", .060, .085, .030, .150, -.03, .3, CD), bx("c", -.02, .085, .125, .150, -.03, .3, CD), bx("d", -.02, .005, .085, .150, -.03, .3, CD), bx("e", -.085, -.060, .03, .150, -.03, .3, CD)])], at=[0, .105, .268], repeat=lin(5, 1, 1, .205, 0, 0), mode="sub")
    # back: a pecked spiral and a zigzag line
    sp = [(-.02+(.03+.23*i/26)*cos(28*i), 1.32+(.03+.23*i/26)*sin(28*i), -.268+.105*(.03+.23*i/26)*sin(28*i), .020) for i in range(27)]
    back = [spl("back_spiral", sp, CD, mode="sub"), {**spl("back_zigzag", [(-.40+.10*i, .72+(.09 if i % 2 else 0), -.288, .022) for i in range(9)], CD, mode="sub"), "curvature": 0}]
    cracks = [spl("crack", [(.34, 2.05, .285, .010), (.38, 1.90, .272, .013), (.55, 1.74, .272, .013), (.60, 1.60, .27, .010)], CD, mode="sub")]
    stones = [boulder(f"packing{i}", (x, 0, zz), s, c, 9, seed=i+3, soft=.015) for i, (x, zz, s, c) in enumerate(((-.60, .30, [.40, .24, .32], C2), (.20, .43, [.42, .125, .26], "#a3805e"), (.70, .20, [.34, .28, .40], "#b08a63"), (-.40, -.36, [.46, .22, .30], "#a3805e"), (.42, -.38, [.44, .26, .32], C2)))]
    stone = [grp("Slab", [*k, foot, field, cloud, fret, *back, *cracks]), grp("Serpent", [grp("body", [*body, *fe, *tail, zig, zig2]), grp("Head", hd, **hp)]), *stones]
    t = tg("stele", ["serpent stone", "carved standing stone", "feathered serpent", "horned serpent", "stone monument", "snake carving"], "ground", {"Stone": 1}, depicts="snake")
    t["layers"] = {"Stone": Mt("sandstone", finish=["carved"]), "Turquoise": Mt("turquoise", finish=["polished"])}; t["setting"] = ["shrine", "ruins"]
    return ("Feathered serpent stone, 2.2 m. Mass: a thick slab of tan sandstone, split and broken on all sides by tilted planes, its foot held by five packing stones. Cut: a sunk field inside a rough border on the dressed face, a stepped cloud above, a band of stepped hooks at the foot; on the back a pecked spiral and a zigzag. Left standing in the field: a serpent that winds out of its rattle in two turns, up the side and over, with one ringed horn, a forked tongue, four plumes behind the neck and a zigzag down its back; eye of turquoise. Not symmetric. A design of our own.",
            t, [L("Stone", stone, .92), L("Turquoise", eye_, .35)])


# ================================================================ main
def flat():
    from PIL import Image
    ims = [d_chest().raster(2.36, 1.36, 400)]+([globals()[n]().raster(*a) for n, a in (("d_grave", (2.0, 3.0, 400)),) if n in globals()])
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
        (d/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tag, "layers": layers}, separators=(",", ":"), default=float))
        print(f"{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__": main(sys.argv[1:])
