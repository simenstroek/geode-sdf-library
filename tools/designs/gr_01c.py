"""Grow list, sheet 1 rows 5-6."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

def at_(r, a, y): return (r*sn(a), y, r*cs(a))
def slab(n, x0, x1, y0, y1, z0, z1, c="#000000", **k): return bx(n, x0, x1, y0, y1, z0, z1, c, **k)
def cut(n, shapes, **k): return grp(n, shapes, mode="sub", **k)
def clip(n, shapes, x0, x1, y0, y1, z0, z1, c, **k): return grp(n, [*shapes, slab("keep", x0, x1, y0, y1, z0, z1, c, mode="intersect")], **k)


@piece("iron")
def iron():
    # steam iron 28 cm, standing on its heel, soleplate to +z
    W, B, St, D = "#f4f3ee", "#94b2cc", "#d6dadd", "#4a5056"
    out = [(-.05, 0), (.05, 0), (.062, .03), (.063, .09), (.056, .15), (.042, .21), (.022, .26), (.006, .28), (-.006, .28), (-.022, .26), (-.042, .21), (-.056, .15), (-.063, .09), (-.062, .03)]
    holes = [cyl(f"h{i}", [x, y, .056], .0055, .008, D, axis="z", mode="sub", mirror="x") for i, (x, y) in enumerate(((.040, .045), (.043, .075), (.041, .105), (.036, .135), (.029, .165), (.021, .195), (.011, .225), (.024, .045), (.026, .075)))]
    plate = [grp("plate", [poly("p", out, .038, .056, St), *holes])]
    inner = [(x*.93, .005+y*.95) for x, y in out]
    def body(n, y0, y1, c, w=1):
        g = [poly("p", [(x*w, y) for x, y in inner], -.095, .040, c), box("back", [0, .24, -.13], [.3, .34, .12], c, rotate=[38, 0, 0], mode="sub"),
             box("grip", [0, .118, -.042], [.3, .12, .052], D, round=.9, rotate=[14, 0, 0], mode="sub"), slab("band", -.1, .1, y0, y1, -.2, .1, c, mode="intersect")]
        return grp(n, g)
    foot = [body("foot", -.01, .048, W), clip("rim", [poly("p", [(x*.97, .002+y*.98) for x, y in out], .022, .040, W)], -.1, .1, 0, .3, 0, .1, W),
            box("window", [0, .024, .040], [.05, .014, .004], "#9aa3a8")]
    cord = [rod("relief", [.03, .03, -.06], [.07, .02, -.08], .012, D, round_=1), spl("cord", [[.065, .022, -.078, .008], [.11, .008, -.09, .008], [.15, .008, -.06, .008], [.17, .008, -.02, .008]], D)]
    return "Steam iron 28 cm standing on its heel: pointed steel soleplate with steam holes, shell with handle opening, cord", [layer("Steel", "steel", plate), layer("Plastic", "plastic", foot), layer("Plastic_shell", "plastic", [body("shell", .048, .4, W), body("side", .056, .2, B, 1.06)]), layer("Rubber", "rubber", cord)], {"setting": ["home"]}


@piece("chandelier")
def chandelier():
    # 80 cm wide, 85 cm high with its chain; six arms
    G, Br, Cr, Wx, Fl = "#dfe8ea", "#a08a62", "#eef6fa", "#f0ead8", "#fff0c0"
    glass = [lathe("stem", [0, 0, 0], [[.012, .14], [.04, .17], [.018, .20], [.028, .23], [.075, .26], [.08, .30], [.03, .33], [.02, .38], [.05, .43], [.05, .46], [.018, .50], [.03, .55], [.014, .60], [.075, .625], [.08, .64], [.02, .66]], G),
             ball("pend", [0, .045, 0], [.055, .09, .055], Cr), rod("pendrod", [0, .08, 0], [0, .15, 0], .007, Cr)]
    wax, flame, chain = [], [], []
    for k in range(6):
        a = k*60+30
        p = lambda r, y, t=0: at_(r, a+t, y)
        glass += [spl(f"arm{k}", [[*p(.05, .29), .016], [*p(.17, .21), .014], [*p(.29, .23), .013], [*p(.34, .33), .012]], G),
                  lathe(f"pan{k}", list(p(.34, 0)), [[.015, .322], [.055, .342], [.058, .352]], G), lathe(f"cup{k}", list(p(.34, 0)), [[.022, .35], [.028, .39]], G)]
        wax.append(cyl(f"candle{k}", list(p(.34, .43)), .015, .10, Wx))
        flame.append(spl(f"bulb{k}", [[*p(.34, .478), .012], [*p(.34, .50), .019], [*p(.34, .545), .004]], Fl))
        for j, (r, top, y) in enumerate(((.34, .33, .25), (.19, .215, .135))):
            glass += [rod(f"wire{k}{j}", p(r, top+.005), p(r, y), .005, Cr), ball(f"drop{k}{j}", list(p(r, y-.015)), [.03, .06, .03], Cr)]
        for t in (-1, 1):
            glass += [ball(f"side{k}{t}", [p(.34, 0)[0]+.045*cs(a)*t, .30, p(.34, 0)[2]-.045*sn(a)*t], [.022, .04, .022], Cr), rod(f"sw{k}{t}", [p(.34, 0)[0]+.045*cs(a)*t, .345, p(.34, 0)[2]-.045*sn(a)*t], [p(.34, 0)[0]+.045*cs(a)*t, .30, p(.34, 0)[2]-.045*sn(a)*t], .005, Cr)]
        n = 20
        for i in range(n+1):
            t = i/n; r = .07+(.325-.07)*t; y = .63+(.348-.63)*t-.07*math.sin(math.pi*t)
            glass.append(ball(f"bead{k}_{i}", list(p(r, y)), .022, Cr))
    for i in range(6):
        chain.append(torus(f"link{i}", [0, .672+i*.033, 0], .018, .0055, Br, axis="x" if i % 2 else "z"))
    chain.append(cyl("rose", [0, .872, 0], .055, .022, Br, round=.4))
    chain.append(rod("core", [0, .15, 0], [0, .665, 0], .008, Br))
    return "Crystal chandelier: glass baluster, six curved arms with candle bulbs, bead swags and drops, chain to the ceiling", [layer("Crystal", "crystal", glass), layer("Brass", "brass", chain), layer("Wax", "wax", wax), layer("Lamp", "lamp", flame)], {"mount": "ceiling", "setting": ["home", "castle"]}


@piece("picture")
def picture():
    # 70 x 56 cm framed landscape, back on the wall
    W1, W2, W3 = "#8a5c36", "#a9764a", "#6e4527"
    def fr(n, x, y0, y1, z0, z1, c, ix, iy0, iy1): return grp(n, [slab("o", -x, x, y0, y1, z0, z1, c, round=.08), slab("i", -ix, ix, iy0, iy1, -.1, .2, c, mode="sub")])
    frame = [fr("outer", .35, 0, .56, 0, .042, W1, .322, .028, .532), fr("cove", .328, .022, .538, 0, .030, W3, .302, .048, .512), fr("inner", .308, .042, .518, 0, .037, W2, .29, .06, .50)]
    def el(n, z, c, balls, extra=()): return clip(n, [ball(f"b{i}", [x, y, .012], [w, h, .06], c) for i, (x, y, w, h) in enumerate(balls)]+list(extra), -.295, .295, .055, .505, .004, z, c)
    art = [slab("sky", -.295, .295, .055, .505, 0, .013, "#a7c3d4"),
           el("cloud", .0145, "#ebe5d5", [(-.08, .41, .18, .06), (-.02, .44, .11, .08), (.08, .40, .17, .05), (.17, .43, .09, .05)]),
           el("mountain", .016, "#8094ad", [(-.08, .22, .40, .17), (.12, .21, .36, .13)]),
           el("far", .0175, "#a5a75c", [(-.14, .17, .50, .15), (.18, .17, .48, .17)]),
           el("mid", .019, "#7e8c40", [(-.22, .11, .46, .17), (.24, .12, .44, .17)]),
           el("near", .0205, "#b0913f", [(.0, .03, .80, .16)]),
           clip("path", [spl("p", [[.10, .055, .019, .008], [-.02, .095, .019, .007], [.07, .13, .019, .006], [.02, .17, .018, .005]], "#d9c48e")], -.295, .295, .055, .505, .004, .0215, "#d9c48e"),
           el("trees", .024, "#4f5c2a", [(-.21, .25, .10, .12), (-.17, .22, .09, .09), (-.24, .20, .08, .10), (.20, .23, .11, .13), (.25, .20, .10, .10), (.15, .19, .07, .07)]),
           slab("t1", -.213, -.204, .12, .22, .012, .023, "#4a3320"), slab("t2", .202, .212, .12, .20, .012, .023, "#4a3320")]
    return "Framed landscape painting: stepped wooden frame, sky, hills, trees and path in shallow relief", [layer("Wood", "lumber", frame, finish="varnished"), layer("Canvas", "canvas", art)], {"mount": "wall", "depicts": "landscape", "setting": ["home"]}


@piece("statue")
def statue():
    # white marble bust on a turned socle, 56 cm
    M = "#ebe7de"
    socle = lathe("socle", [0, 0, 0], [[.105, 0], [.11, .012], [.108, .03], [.08, .04], [.058, .075], [.066, .10], [.092, .11], [.095, .128], [.075, .135]], M)
    chest = grp("chest", [ball("c", [0, .235, 0], [.26, .22, .14], M), spl("sh", [[-.125, .235, -.008, .03], [-.07, .285, -.008, .038], [0, .298, -.008, .043], [.07, .285, -.008, .038], [.125, .235, -.008, .03]], M, .04),
                          slab("low", -.3, .3, .13, .5, -.2, .2, M, mode="intersect", blend=.01), cyl("curve", [.17, .12, 0], .09, .5, M, axis="z", mode="sub", blend=.006, mirror="x")], blend=.02)
    neck = spl("neck", [[0, .27, -.005, .045], [0, .35, .0, .038], [0, .40, .005, .042]], M, .03)
    head = grp("head", [ball("skull", [0, .452, -.008], [.142, .16, .16], M), ball("face", [0, .425, .022], [.114, .15, .12], M, blend=.025), ball("chin", [0, .368, .058], [.05, .036, .042], M, blend=.022),
                        spl("nose", [[0, .448, .077, .008], [0, .425, .089, .009], [0, .410, .094, .012]], M, .008), rod("brow", [.010, .452, .074], [.046, .455, .060], .009, M, round_=1, blend=.012, mirror="x"),
                        ball("socket", [.027, .436, .083], [.036, .022, .022], M, mode="sub", blend=.008, mirror="x"), ball("eye", [.026, .435, .068], [.028, .017, .02], M, blend=.003, mirror="x"),
                        ball("lip_u", [0, .392, .074], [.040, .012, .018], M, blend=.006), ball("lip_l", [0, .381, .072], [.032, .012, .018], M, blend=.006),
                        rod("mouth", [-.02, .3865, .084], [.02, .3865, .084], .0028, M, mode="sub"), ball("ear", [.072, .425, -.004], [.02, .042, .03], M, blend=.006, mirror="x")], blend=.02)
    curls = []
    for ring_, (el_, n, a0, a1) in enumerate(((78, 5, 0, 360), (56, 10, 0, 360), (33, 12, 48, 312), (10, 10, 82, 278), (-13, 7, 105, 255))):
        for i in range(n):
            a = a0+(a1-a0)*(i+.5)/n
            q = [.072*cs(el_)*sn(a), .455+.082*sn(el_), -.008+.080*cs(el_)*cs(a)]
            j = math.sin(i*2.4+ring_*1.7)
            q = [q[0]+.005*j, q[1]+.006*math.sin(i*4.1+ring_), q[2]]
            curls.append(ball(f"curl{ring_}_{i}", q, .037+.008*j, M, blend=.012))
    for i, x in enumerate((-.045, -.022, 0, .022, .045)):
        curls.append(ball(f"fr{i}", [x, .502-abs(x)*.25, .058-abs(x)*.35], .030, M, blend=.004))
    return "White marble bust of a young man with curled hair on a turned socle", [layer("Marble", "marble", [socle, chest, neck, head, grp("hair", curls, blend=.006)], rough=.35)], {"is": "statue", "depicts": "man", "setting": ["garden", "home"], "sockets": {"head": {"takes": "head", "at": [0, .46, -.008], "size": .15}}}


@piece("sink")
def sink():
    # inset kitchen sink 62 x 50 cm, bowl 18 cm deep, tap
    S_, D, T = "#b7bcbe", "#8b9194", "#a9aeb0"
    bowl = grp("bowl", [slab("flange", -.31, .31, .168, .182, -.25, .25, S_, round=.3), slab("out", -.27, .27, 0, .178, -.15, .22, S_, round=.3),
                        slab("in", -.255, .255, .014, .30, -.135, .205, "#a2a8ab", round=.3, mode="sub"),
                        torus("lip", [0, .181, .035], 0, 0, S_) if False else slab("deck_groove", -.29, .29, .18, .2, -.168, -.163, D, mode="sub")])
    drain = [cyl("drain", [0, .017, -.02], .045, .01, D, round=.3), cyl("plug", [0, .022, -.02], .022, .01, "#5c6266", round=.3)]
    tap = [cyl("base", [-.06, .196, -.20], .028, .032, T, round=.2), bent("spout", [(-.06, .19, -.20), (-.06, .50, -.20), (-.06, .50, -.02), (-.06, .43, -.02)], .016, T, f=.09, seg=5),
           cyl("tip", [-.06, .425, -.02], .019, .035, T, round=.2), cyl("boss", [-.04, .25, -.20], .014, .05, T, axis="x"), rod("lever", [-.012, .25, -.20], [.0, .31, -.20], .008, T, round_=1)]
    return "Stainless inset kitchen sink: flange, deep rounded bowl with drain, tall curved tap with lever", [layer("Stainless_steel", "stainless_steel", [bowl, *drain, *tap])], {"mount": "surface", "setting": ["kitchen"], "sockets": {"drink": {"for": "water", "at": [0, .10, .035], "size": .34}}}


@piece("oven")
def oven():
    # built-in oven 60 x 60 x 55 cm, door hinged at its foot
    S_, D, K, Gl = "#b9bcbd", "#35383b", "#1d2023", "#2a3035"
    case = grp("case", [slab("b", -.30, .30, 0, .60, -.28, .25, S_, round=.02), slab("cav", -.235, .235, .085, .42, -.22, .4, D, round=.1, mode="sub")])
    panel = [slab("panel", -.30, .30, .485, .60, .24, .272, S_, round=.05), slab("display", -.07, .07, .515, .575, .268, .276, K), cyl("knob", [.16, .545, .282], .022, .024, S_, axis="z", round=.2, mirror="x"),
             slab("tick", .157, .163, .545, .566, .29, .297, D, mirror="x")]
    racks = []
    for i, y in enumerate((.19, .29)):
        racks += [rod(f"side{i}", [.232, y, -.19], [.232, y, .22], .006, S_, mirror="x")]+[rod(f"bar{i}_{z}", [-.235, y, z/100], [.235, y, z/100], .0045, S_) for z in range(-18, 25, 7)]
    door = [grp("door", [slab("f", -.30, .30, .012, .475, .252, .292, S_, round=.05), slab("win", -.228, .228, .06, .385, 0, .4, K, round=.08, mode="sub")]),
            cyl("handle", [0, .435, .325], .012, .52, S_, axis="x", round=.2), cyl("post", [.22, .435, .305], .009, .035, S_, axis="z", mirror="x")]
    glass = [slab("glass", -.232, .232, .056, .389, .262, .274, Gl)]
    return "Built-in oven: control strip with two knobs and display, glass door with bar handle, racks inside", [layer("Stainless_steel", "stainless_steel", [case, *panel, *racks], hollow=True), layer("Stainless_steel_door", "stainless_steel", door), layer("Clear_glass_door", "clear_glass", glass)], {"setting": ["kitchen"], "parts": {"door": part(["Stainless_steel_door", "Clear_glass_door"], "hinge", [0, .012, .262], [1, 0, 0])}}


@piece("freezer")
def freezer():
    # chest freezer 95 x 86 x 65 cm
    W, D, G = "#eeefec", "#3c4044", "#c9cdcc"
    body = grp("body", [slab("b", -.47, .47, .035, .77, -.31, .31, W, round=.05), slab("cav", -.42, .42, .09, .9, -.26, .26, "#dfe3e3", round=.05, mode="sub")])
    feet = [cyl("foot", [.41, .022, .26], .025, .044, D, mirror="xz")]
    ctrl = [slab("ctrl", .27, .42, .17, .24, .30, .317, G, round=.2)]+[cyl(f"k{i}", [x, .205, .317], .015, .012, "#868c90", axis="z") for i, x in enumerate((.30, .345, .39))]
    lid = [grp("lid", [slab("l", -.48, .48, .778, .86, -.315, .325, W, round=.25), slab("in", -.42, .42, .6, .815, -.26, .26, "#dfe3e3", mode="sub")]),
           slab("seal", -.44, .44, .766, .782, -.29, .29, "#9fa5a6"), slab("handle", -.12, .12, .788, .815, .335, .36, G, round=.4), slab("hp", .085, .115, .79, .812, .31, .345, G, mirror="x"),
           ]
    return "Chest freezer: white cabinet on feet, overhanging lid with seal and handle, control panel", [layer("Steel", "steel", [body, *ctrl], hollow=True, finish="painted"), layer("Plastic", "plastic", feet), layer("Steel_lid", "steel", lid, hollow=True, finish="painted")], {"setting": ["kitchen", "shop"], "parts": {"lid": part(["Steel_lid"], "hinge", [0, .775, -.31], [1, 0, 0])}}


@piece("hat")
def hat():
    # brown felt fedora, 34 x 37 cm brim, 14 cm high
    C, Bd, In = "#8a6240", "#4e3322", "#5e422c"
    two = lambda n, prof, c: [lathe(f"{n}{i}", [0, 0, z], prof, c, blend=.02 if i else 0) for i, z in enumerate((-.013, .013))]
    crown = [[.103, .008], [.101, .05], [.092, .10], [.078, .128], [.045, .14]]
    hole = lambda: cut("hole", two("h", [[.091, -.02], [.089, .05], [.078, .10], [.05, .115]], In))
    brim = [shell("brim", [[.158, 0], [.176, .007], [.184, .022]], .009, C, floor=.009)]
    felt = grp("hat", [grp("crown", two("c", crown, C)), ball("crease", [0, .158, -.005], [.05, .062, .15], C, mode="sub", blend=.014), ball("pinch", [.082, .13, .085], [.06, .10, .09], C, mode="sub", blend=.022, mirror="x"),
                       *brim, hole()])
    band = [grp("band", [grp("b", two("b", [[.1065, .012], [.104, .048]], Bd)), hole()]), box("knot", [.104, .03, -.02], [.012, .034, .024], Bd, round=.3), box("tail", [.104, .03, -.043], [.008, .03, .028], Bd, round=.3)]
    return "Brown felt fedora: creased and pinched crown, turned-up brim, ribbon band with a bow", [layer("Felt", "felt", [felt], hollow=True), layer("Silk_band", "silk", band, rough=.6)], {"mount": "surface", "setting": ["home", "shop"], "sockets": {"worn": {"fits": "head", "at": [0, .008, 0], "size": .185}}}


@piece("shoe")
def shoe():
    # one man's lace-up shoe, 29 cm, toe to +z
    C, In, So, Lc = "#a9633a", "#6a3d24", "#4a3224", "#3f281b"
    up_ = grp("upper", [ball("heel", [0, .066, -.085], [.096, .104, .115], C), spl("mid", [[0, .064, -.07, .046], [0, .060, -.025, .043], [0, .046, .025, .040]], C, .02),
                        ball("vamp", [0, .042, .045], [.102, .062, .13], C, blend=.02), ball("toe", [0, .037, .095], [.108, .048, .10], C, blend=.02),
                        slab("floor", -.2, .2, .024, .3, -.3, .3, C, mode="intersect"),
        ball("open", [0, .125, -.078], [.064, .11, .096], In, mode="sub", blend=.004),
                        cut("inside", [ball("i", [0, .062, -.08], [.078, .066, .092], In)]),
                        grp("capline", [slab("l", -.1, .1, 0, .2, .068, .072, Lc)], mode="seam", blend=.004),
                        grp("counter", [slab("l", -.1, .1, 0, .09, -.075, -.072, Lc)], mode="seam", blend=.003)], blend=.015)
    rim = [bent("collar", [(.0, .097, -.028), (.026, .100, -.045), (.033, .103, -.078), (.022, .104, -.112), (0, .104, -.124), (-.022, .104, -.112), (-.033, .103, -.078), (-.026, .100, -.045), (0, .097, -.028)], .0045, In, f=.015, seg=2)]
    tongue = [spl("tongue", [[0, .064, .03, .016], [0, .092, -.012, .014], [0, .106, -.04, .012]], C, .006)]
    flaps = [spl("flap", [[.030, .066, .03, .008], [.025, .092, -.008, .009], [.028, .100, -.04, .009]], C, mirror="x")]
    laces = [bent(f"lace{i}", [(-.026, y-.008, z), (-.012, y, z), (.012, y, z), (.026, y-.008, z)], .0028, Lc, f=.008, seg=2) for i, (y, z) in enumerate(((.089, .018), (.093, .004), (.101, -.010), (.108, -.024)))]
    for i, pts in enumerate(([(0, .108, -.024), (.020, .118, -.022), (.034, .108, -.014), (.004, .108, -.024)], [(0, .108, -.024), (.014, .108, -.004), (.030, .094, .004)])):
        laces += [bent(f"bow{i}{sg}", [(sg*x, y, z) for x, y, z in pts], .0028, Lc, f=.008, seg=2) for sg in (1, -1)]
    def foot(n, y0, y1, g, c): return clip(n, [ball("h", [0, (y0+y1)/2, -.085], [.098+g, .3, .12+g], c), box("m", [0, (y0+y1)/2, 0], [.084+g, .1, .16], c), ball("b", [0, (y0+y1)/2, .072], [.112+g, .3, .15+g], c)], -.1, .1, y0, y1, -.3, .3, c)
    sole = [foot("welt", .017, .029, .006, So), clip("fore", [foot("f", 0, .02, .002, So)], -.1, .1, 0, .02, -.02, .2, So), clip("heelb", [foot("h", 0, .02, .004, So)], -.1, .1, 0, .02, -.2, -.055, So)]
    return "Brown leather lace-up shoe: toe cap, laced flaps and tongue, open collar, welted sole with heel", [layer("Leather", "leather", [up_, *tongue, *flaps, *rim], rough=.45), layer("Leather_sole", "leather", sole+laces)], {"mount": "surface", "setting": ["home", "shop"]}


def upper(n, c, R, a, y0, y1, sh, sleeve, t=0):
    """Invisible body of a shirt or coat, shrunk by t: flat torso, sloping shoulders, two sleeves. t > 0 runs past the hem, neck and cuffs."""
    lo = y0-(.1 if t else 0)
    col = lambda n, x, **k: spl(n, [[x, lo, 0, R-t], [x, y1*.55, 0, R*.93-t], [x*1.06, y1-.05, 0, R*.90-t]], c, .04, **k)
    torso = [col("mid", 0), col("half", a*.5, mirror="x"), col("side", a, mirror="x"),
             spl("shoulder", [[0, sh, 0, R*.72-t], [a*.7, sh-.02, 0, R*.75-t], [a*1.3, y1-.015, 0, R*.7-t]], c, .04, mirror="x")]
    pts = [[x, y, z, r-t] for x, y, z, r in sleeve]
    if t: e, f = pts[-1], pts[-2]; pts = pts[:-1]+[[e[0]+(e[0]-f[0])*.3, e[1]+(e[1]-f[1])*.3, e[2], e[3]]]
    arm = spl("arm", pts, c, .015)
    arms = grp("arms", [arm] if t else [arm, slab("end", -1, 1, sleeve[-1][1], 3, -1, 1, c, mode="intersect")], mirror="x", blend=.012)
    return grp(n, [*torso, arms], blend=.02)

def cuffs(n, c, sleeve, h, t):
    e = sleeve[-1]
    return grp(n, [spl("o", [[x, y, z, r+.004] for x, y, z, r in sleeve], c), slab("k", 0, 1, e[1], e[1]+h, -1, 1, c, mode="intersect"), spl("i", [[x, y-.02, z, r-t] for x, y, z, r in sleeve], c, mode="sub")], mirror="x")


@piece("shirt")
def shirt():
    # white button shirt 76 cm
    C, F, B = "#eef0f2", "#e2e6ea", "#aab4c0"
    R, a, t = .085, .12, .012; y1, sh = .63, .65
    sl = [[.185, .595, 0, .060], [.262, .50, 0, .052], [.305, .31, 0, .042], [.325, .14, .01, .036]]
    body = lambda n, g, c: upper(n, c, R+g, a, 0, y1, sh, sl, 0)
    neck = lambda: cyl("neck", [0, .75, .008], .062, .2, B, mode="sub", round=0)
    hem = [grp("tail", [slab("low", -.25, .25, -.1, .09, -.2, .2, C), cyl("arc", [0, .34, 0], .34, .6, C, axis="z", mode="sub")], mode="sub"), slab("floor", -1, 1, -1, 0, -1, 1, C, mode="sub")]
    hollow = lambda: cut("hollow", [upper("h", "#cdd2d8", R, a, 0, y1, sh, sl, t)])
    cloth = grp("cloth", [body("b", 0, C), grp("yoke", [slab("l", -.19, .19, .565, .568, -.2, 0, B)], mode="seam", blend=.004), grp("armhole", [rod("l", [.155, .60, .08], [.175, .46, .082], .003, B)], mode="seam", blend=.004, mirror="xz"), hollow(), neck(), *hem])
    placket = grp("placket", [body("p", .004, F), slab("k", -.017, .017, .002, .655, 0, .2, F, mode="intersect"), hollow(), neck()])
    stand = grp("stand", [cyl("o", [0, .702, .008], .074, .048, C, round=.1), cyl("i", [0, .72, .008], .062, .2, B, mode="sub", round=0), slab("v", -.02, .02, .66, .8, .04, .2, C, mode="sub")])
    collar = [grp("flaps", [poly("flap_r", [(.004, .015), (.052, -.063), (.098, -.017), (.062, .027)], -.007, .007, C), poly("flap_l", [(-.052, -.063), (-.004, .015), (-.062, .027), (-.098, -.017)], -.007, .007, C)], at=[0, .692, .087], rotate=[-20, 0, 0])]
    pocket = [grp("pk", [body("p", .0035, F), slab("k", .055, .135, .41, .50, 0, .2, F, mode="intersect"), hollow()])]
    btn = [cyl(f"btn{i}", [0, .09+i*.105, R+.006], .0085, .007, B, axis="z") for i in range(6)]
    return "White button shirt on an invisible body: pointed collar, placket with buttons, chest pocket, long sleeves with cuffs, curved hem", [layer("Cotton", "cotton", [cloth, placket, stand, *collar, *pocket, cuffs("cuff", F, sl, .05, t), *btn], hollow=True)], {"setting": ["home", "shop"]}


@piece("coat")
def coat():
    # long wool coat 1.03 m, a friendly green
    C, L, S_, B = "#4f7a6a", "#6d9d89", "#35574a", "#3a2a20"
    R, a, t = .10, .13, .016; y1, sh = .91, .93
    sl = [[.205, .865, 0, .074], [.285, .74, 0, .064], [.320, .52, 0, .054], [.335, .31, .01, .048]]
    body = lambda n, g, c: upper(n, c, R+g, a, 0, y1, sh, sl, 0)
    neck = lambda: cyl("neck", [0, 1.06, .012], .068, .26, S_, mode="sub", round=0)
    vee = lambda: [poly("vee", [(-.004, .66), (.004, .66), (.07, 1.1), (-.07, 1.1)], .03, .3, S_, mode="sub")]
    floor = slab("floor", -1, 1, -1, 0, -1, 1, C, mode="sub")
    hollow = lambda: cut("hollow", [upper("h", "#385a4e", R, a, 0, y1, sh, sl, t)])
    line = lambda n, p, q: grp(n, [rod("l", p, q, .004, S_)], mode="seam", blend=.008)
    cloth = grp("cloth", [body("b", 0, C), line("front", [.0, -.02, R], [.0, .66, R]), line("vent", [0, -.02, -R], [0, .27, -R]), line("back", [0, .33, -R], [0, .93, -R*.92]),
                          grp("armhole", [rod("l", [.175, .94, .1], [.19, .72, .1], .003, S_)], mode="seam", blend=.006, mirror="xz"), hollow(), neck(), floor])
    shirtv = []
    lapel = []
    for s in (1, -1):
        pts = [(.006, .655), (.082, .84), (.052, .862), (.088, .885), (.045, .968), (.038, .945)]
        for n, tri in (("lo", [pts[0], pts[1], pts[2]]), ("up", [pts[0], pts[3], pts[4], pts[5]])):
            tri = [(s*x, y) for x, y in tri]
            if s < 0: tri = tri[::-1]
            lapel.append(poly(f"{n}{s}", tri, R-.004, R+.014, L))
    collar = grp("stand", [cyl("o", [0, .984, .0], .084, .066, L, round=.2), cyl("i", [0, 1.0, .012], .068, .2, S_, mode="sub", round=0), slab("v", -.05, .05, .9, 1.1, .035, .2, L, mode="sub")])
    flaps = [grp(f"flap", [body("p", .009, L), slab("k", .055, .165, .365, .41, 0, .3, L, mode="intersect"), hollow()], mirror="x")]
    btn = [cyl(f"btn{i}", [-.016, y, R+.006], .016, .012, B, axis="z", round=.3) for i, y in enumerate((.61, .49, .37))]+[cyl("sbtn", [.372, .36, .018], .009, .014, B, axis="x", mirror="x")]
    return "Long green wool coat on an invisible body: notched lapels and collar, three buttons, flap pockets, back seam and vent", [layer("Wool", "wool", [cloth, *lapel, collar, *flaps, cuffs("cuff", C, sl, .05, t), *btn], hollow=True)], {"setting": ["home", "shop"]}


@piece("pants")
def pants():
    # trousers 1.0 m
    C, D, L, Br = "#566079", "#353c4f", "#626c86", "#b08a4a"
    t = .012
    def body(n, c, g=0, inner=False):
        r = lambda v: v-t if inner else v+g
        lo = -.05 if inner else -.02
        leg = spl("leg", [[.09, .90, 0, r(.086)], [.108, .72, 0, r(.078)], [.13, .42, 0, r(.064)], [.148, lo, 0, r(.058)]], c, .012, mirror="x")
        hips = slab("hips", -r(.12), r(.12), .835, 1.06, -r(.08), r(.08), c, round=.55, blend=.035)
        return grp(n, [leg, hips, ball("seat", [.06, .84, -.015], [r(.06)*2, r(.08)*2, r(.072)*2], c, blend=.02, mirror="x")], blend=.012)
    ends = [slab("top", -1, 1, 1.0, 2, -1, 1, C, mode="sub"), slab("floor", -1, 1, -1, 0, -1, 1, C, mode="sub")]
    hollow = lambda: cut("hollow", [body("h", D, inner=True)])
    line = lambda n, p, q, **k: grp(n, [rod("l", p, q, .0035, D)], mode="seam", blend=.007, **k)
    cloth = grp("cloth", [body("b", C), line("fly", [0, .80, .078], [0, .96, .078]), line("flyj", [.032, .83, .08], [.032, .96, .08]), line("pocket", [.085, .96, .082], [.155, .87, .05], mirror="x"),
                          line("rise", [0, .76, -.08], [0, .96, -.08]), hollow(), *ends])
    band = grp("band", [body("p", L, .005), slab("k", -1, 1, .955, 1.0, -1, 1, L, mode="intersect"), hollow()])
    loops = [slab(f"loop{i}", x-.008, x+.008, .945, 1.006, z, z+.013, C, round=.2, mirror="x") for i, (x, z) in enumerate(((.06, .078), (.06, -.091)))]
    hems = [grp("hem", [body("p", L, .004), slab("k", -1, 1, 0, .035, -1, 1, L, mode="intersect"), hollow()])]
    back = [grp("bpk", [body("p", L, .0045), slab("k", .04, .13, .78, .88, -.3, 0, L, mode="intersect"), hollow()], mirror="x")]
    btn = [cyl("btn", [0, .978, .088], .013, .01, Br, axis="z", round=.3)]
    return "Charcoal trousers on an invisible body: waistband with loops and brass button, fly, slant and back pockets, hems", [layer("Cotton", "cotton", [cloth, band, *loops, *hems, *back], hollow=True), layer("Brass", "brass", btn)], {"is": "pants", "setting": ["home", "shop"]}


@piece("skirt")
def skirt():
    # knee-length pleated skirt 58 cm
    C, D, L = "#3c4d7c", "#2a3658", "#47598c"
    n = 14
    folds = [spl(f"cr{k}", [[*at_(.150, a, .55), .005], [*at_(.214, a, .36), .009], [*at_(.288, a, -.02), .019]], C, .004, mode="sub") for k, a in ((k, k*360/n) for k in range(n))]
    lips = [spl(f"pl{k}", [[*at_(.138, a, .53), .005], [*at_(.19, a, .34), .009], [*at_(.265, a, -.02), .016]], L, .012) for k, a in ((k, k*360/n+9) for k in range(n))]
    cloth = grp("cloth", [lathe("flare", [0, 0, 0], [[.275, -.02], [.205, .30], [.148, .50], [.138, .58]], C), *lips, *folds,
                          lathe("in", [0, 0, 0], [[.243, -.05], [.243, -.02], [.176, .30], [.126, .50], [.123, .62]], D, mode="sub"),
                          slab("floor", -1, 1, -1, 0, -1, 1, C, mode="sub"), slab("top", -1, 1, .56, 1, -1, 1, C, mode="sub")])
    band = grp("band", [lathe("o", [0, 0, 0], [[.147, .522], [.142, .565]], L), lathe("i", [0, 0, 0], [[.128, .50], [.123, .60]], D, mode="sub")])
    return "Navy pleated skirt, knee length: waistband and fourteen deep pleats, hollow", [layer("Wool", "wool", [cloth, band], hollow=True)], {"setting": ["home", "shop"]}


@piece("belt")
def belt():
    # leather belt coiled, 23 cm across, 4 cm wide strap, brass buckle at +z
    C, D, Br = "#85492a", "#6a371f", "#c6a052"
    R = .112
    holes = [rod(f"hole{i}", at_(R-.01, a, .021), at_(R+.01, a, .021), .0045, "#2b160c", mode="sub") for i, a in enumerate((-30, -40, -50, -60))]
    outer = grp("outer", [ring("r", 0, .042, R+.003, R-.003, C, round=.1), *holes])
    turns = [outer, ring("r2", .003, .045, R-.0028, R-.0088, D, round=.1), ring("r3", 0, .040, R-.0086, R-.0146, C, round=.1)]
    stitch = [grp("st", [torus("s", [0, y, 0], R+.003, .0016, D)], mode="seam", blend=.002) for y in (.007, .035)]
    keeper = [grp("keeper", [ring("k", -.001, .045, R+.008, R-.004, D), slab("k2", .032, .050, -.1, .1, 0, .2, D, mode="intersect")])]
    z = R+.006
    buckle = [grp("frame", [slab("o", -.034, .022, -.0, .052, z-.004, z+.006, Br, round=.3), slab("i", -.024, .012, .009, .043, 0, .3, Br, mode="sub", round=.2)]),
              rod("prong", [-.030, .025, z+.006], [.026, .023, z+.006], .0035, Br, round_=1), rod("bar", [.017, .0, z-.001], [.017, .052, z-.001], .004, Br)]
    return "Brown leather belt rolled into a coil, brass buckle, keeper loop and holes", [layer("Leather", "leather", [*turns, *keeper], rough=.45), layer("Brass", "brass", buckle)], {"mount": "surface", "setting": ["home", "shop"]}


@piece("bag")
def bag():
    # canvas tote 36 x 40 cm, handles to 66 cm
    C, L, S_ = "#e8dcc0", "#ded0b0", "#c4b28c"
    out = [(-.165, 0), (.165, 0), (.185, .035), (.175, .40), (-.175, .40), (-.185, .035)]
    body = grp("body", [poly("p", out, -.035, .035, C), ball("belly", [0, .165, 0], [.34, .30, .13], C, blend=.04),
                        slab("floor", -1, 1, -1, 0, -1, 1, C, mode="sub"),
                        cut("hollow", [slab("s", -.162, .162, .016, .5, -.024, .024, S_), ball("b", [0, .165, 0], [.30, .26, .105], S_, blend=.03)]),
                        grp("gusset", [rod("l", [.17, .02, .035], [.162, .41, .035], .003, S_)], mode="seam", blend=.005, mirror="xz")])
    hem = grp("hem", [slab("o", -.1775, .1775, .362, .403, -.037, .037, L), slab("i", -.166, .166, .2, .6, -.027, .027, S_, mode="sub")])
    handles = []
    for i, z in enumerate((.042, -.042)):
        for dx in (-.0045, .0045):
            handles.append(bent(f"h{i}{dx}", [(-.085-dx, .30, z), (-.08-dx, .42, z), (-.045-dx*.6, .63+dx, z*.5), (.045+dx*.6, .63+dx, z*.5), (.08+dx, .42, z), (.085+dx, .30, z)], .0085, L, f=.07, seg=4))
    stitch = [slab(f"st{i}", x-.018, x+.018, .30, .40, .034 if i == 0 else -.044, .044 if i == 0 else -.034, L, mirror="x") for i, x in enumerate((.085, .085))]
    return "Canvas tote bag: open soft body with a top hem, seams and two long handles", [layer("Canvas", "canvas", [body, hem, *handles, *stitch], hollow=True)], {"setting": ["home", "shop"]}


@piece("rope")
def rope():
    # coil of thick rope 48 cm across, 4.6 cm rope
    C, H = "#b89461", "#d0b07c"
    shapes = []
    def lay(n, pts):
        """Rope along pts [(x, y, z)]: a core and slanted strands over its top and sides."""
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            shapes.append(rod(f"{n}c{i}", p, q, .017, C, round_=1))
            d = [q[j]-p[j] for j in range(3)]; l = math.hypot(d[0], d[2]); s = (d[2]/l, -d[0]/l)
            def on(f, lat, up_): return (p[0]+d[0]*f+s[0]*lat, p[1]+d[1]*f+up_, p[2]+d[2]*f+s[1]*lat)
            a, b, e = on(0, -.016, .0), on(.7, -.003, .0155), on(1.4, .016, .002)
            shapes.extend([rod(f"{n}a{i}", a, b, .0095, H, round_=1), rod(f"{n}b{i}", b, e, .0095, H, round_=1)])
    turns = [(.205, .019, 0, 0), (.185, .052, .012, -.006), (.198, .086, -.008, .008), (.172, .118, .004, .0)]
    coil = []
    for k, (R, y, ox, oz) in enumerate(turns):
        nx = turns[min(k+1, 3)]
        for i in range(36):
            f = i/36; r = R+(nx[0]-R)*f; a = 45+f*360
            coil.append((ox+(nx[2]-ox)*f+r*sn(a), y+(nx[1]-y)*f, oz+(nx[3]-oz)*f+r*cs(a)))
    lay("coil", coil)
    tail = [coil[0], (.105, .019, .195), (.06, .019, .235), (0, .019, .255), (-.055, .019, .25)]
    lay("tail", tail)
    shapes.append(cyl("whip", [-.06, .019, .25], .022, .02, "#8a6a42", axis="x", round=.3))
    for i, dz in enumerate((-.022, -.008, .008, .022)):
        shapes.append(rod(f"fray{i}", (-.065, .018, .25), (-.11, .008, .245+dz), .0065, H, round_=1))
    return "Coil of thick twisted rope with a loose frayed end", [layer("Rope", "rope", shapes)], {"setting": ["workshop", "harbour"]}


run(__file__)
