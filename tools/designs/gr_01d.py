"""Grow list sheet 1 rows 7-8: string, needle, marker, brushes, phone, guitar, ball, doll, flag, sword, shield, bow, bomb, laser, coin, money."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

def along_x(n, kids, at=(0, 0, 0)):
    """Shapes built upright along y, laid along +x."""
    return grp(n, kids, at=at, rotate=[0, 0, -90])


@piece("string")
def string():
    # ball of twine 9 cm across, loose tail
    C, D = "#c3a67a", "#b09266"
    R, mid = .043, [0, .046, 0]
    wind = []
    for f, (rot, col, ds) in enumerate((([28, 0, 32], C, (-.033, -.025, -.017, -.009, -.001, .007, .015, .023, .031)), ([-55, 0, -18], D, (-.036, -.028, .027, .035)), ([75, 30, 60], C, (-.035, .036)))):
        wind.append(grp(f"fam{f}", [torus(f"w{f}_{i}", [0, d, 0], math.sqrt(R*R-d*d), .0022, col) for i, d in enumerate(ds)], at=mid, rotate=rot))
    body = grp("ball", [ball("core", mid, .086, D)] + wind + [cyl("hole", [0, .095, 0], .013, .05, "#8a6f4a", mode="sub", round=.3)])
    lip = torus("lip", [0, .086, 0], .015, .0032, C)
    tail = fine("tail", [spl("a", [[.022, .026, .026, .0022], [.05, .006, .035, .0022], [.062, .0025, .018, .0022], [.056, .0025, -.006, .0022]], C),
                         spl("b", [[.056, .0025, -.006, .0022], [.052, .0025, -.022, .0022], [.066, .0025, -.04, .002]], C)], 10)
    return "Ball of twine 9 cm: crossing windings, hole on top, loose tail", [layer("Rope", "rope", [body, lip, tail])], {"mount": "surface"}


@piece("needle")
def needle():
    # darning needle 7 cm lying, with a thread through the eye
    S_ = "#c4c9ce"
    nd = grp("needle", [lathe("shaft", [0, 0, 0], [[.0001, -.035], [.0011, -.014], [.00125, .020], [.0019, .029], [.0019, .032], [.0009, .035]], S_),
                        bx("eye", -.00065, .00065, .022, .031, -.01, .01, S_, mode="sub", round=.0006)])
    needle_ = grp("lay", [nd], at=[0, .0019, 0], rotate=[0, 40, -90])
    u = (math.cos(math.radians(40)), -math.sin(math.radians(40)))
    ex, ez = .0265*u[0], .0265*u[1]
    def pt(x, y, z): return [x, y, z, .0007]
    T = "#c3a67a"
    thread = fine("thread", [spl("a", [pt(ex, .0019, ez), pt(ex-.004, .001, ez-.008), pt(ex-.016, .0008, ez-.007), pt(ex-.034, .0008, ez+.004)], T),
                             spl("b", [pt(ex, .0019, ez), pt(ex+.006, .001, ez+.007), pt(ex+.004, .0008, ez+.018), pt(ex-.006, .0008, ez+.028)], T),
                             spl("c", [pt(ex-.006, .0008, ez+.028), pt(ex-.012, .0008, ez+.038), pt(ex-.004, .0008, ez+.047)], T)], 20)
    return "Sewing needle 7 cm lying flat, thread through its eye", [layer("Steel", "steel", [needle_]), layer("Cotton", "cotton", [thread])], {"mount": "surface"}


@piece("marker")
def marker():
    # felt marker 14 cm, cap posted on the back end
    B, D, N = "#5a6786", "#434d68", "#33363f"
    body = along_x("body", [lathe("barrel", [0, 0, 0], [[.0075, -.062], [.0085, -.06], [.0085, -.047], [.0072, -.046], [.0072, -.044], [.0098, -.0425], [.0098, .030], [.0104, .031], [.0104, .036], [.0095, .037], [.0095, .046]], B),
                            lathe("neck", [0, 0, 0], [[.0035, -.07], [.0048, -.069], [.0058, -.061]], D)], at=[0, .012, 0])
    nib = along_x("nib", [lathe("tip", [0, 0, 0], [[.0007, -.078], [.0025, -.075], [.0032, -.069]], N)], at=[0, .012, 0])
    cap = along_x("cap", [lathe("shell", [0, 0, 0], [[.0112, .034], [.012, .036], [.012, .074], [.0108, .077], [.004, .078]], D),
                          bx("clip", -.0165, -.0135, .037, .071, -.0035, .0035, D, round=.0014), bx("foot", -.0165, -.010, .066, .074, -.0035, .0035, D, round=.001)], at=[0, .012, 0])
    return "Felt marker 14 cm: grip collar, bullet nib, cap with clip posted on the back", [layer("Plastic", "plastic", [body]), layer("Felt", "felt", [nib]), layer("Plastic_cap", "plastic", [cap])], {"mount": "surface", "parts": {"cap": part(["Plastic_cap"], "loose")}}


@piece("paintbrush_set")
def paintbrush_set():
    # four brushes 22-26 cm, lying fanned over each other
    wood, steel, hair = [], [], []
    for i, (x, z, ang, y, col, flat, s) in enumerate((( .0, -.028, 34, .0055, "#a5673a", True, 1.0), (.008, -.008, 27, .0068, "#8a5330", False, .95), (-.006, .016, 40, .0095, "#3a3d44", False, .9), (.01, .026, 22, .0068, "#b97c46", True, 1.05))):
        def put(n, kids): return grp(f"{n}{i}", [along_x("l", kids)], at=[x, y, z], rotate=[0, ang, 0], size=1)
        wood.append(put("h", [lathe("handle", [0, 0, 0], [[.0025, -.125*s], [.0045, -.11*s], [.0052, -.04*s], [.0036, .04*s], [.004, .062*s]], col)]))
        if flat:
            steel.append(put("f", [lathe("neck", [0, 0, 0], [[.0046, .058*s], [.0046, .072*s]], "#c4c9ce"), bx("crimp", -.0042, .0042, .07*s, .093*s, -.0095, .0095, "#c4c9ce", round=.002)]))
            hair.append(put("b", [bx("tuft", -.0038, .0038, .09*s, .122*s, -.010, .010, "#8d5a34", round=.0022), bx("tip", -.003, .003, .114*s, .126*s, -.0095, .0095, "#6b4026", round=.0015)]))
        else:
            steel.append(put("f", [lathe("neck", [0, 0, 0], [[.0046, .058*s], [.0046, .063*s], [.0052, .064*s], [.0052, .09*s]], "#c4c9ce")]))
            hair.append(put("b", [lathe("tuft", [0, 0, 0], [[.0048, .089*s], [.0066, .101*s], [.0045, .113*s], [.001, .126*s]], "#8d5a34")]))
    return "Paintbrush set: four brushes, flat and round, lying fanned", [layer("Wood", "lumber", wood, finish="varnished"), layer("Steel", "steel", steel), layer("Hair", "hair", hair)], {"mount": "surface"}


@piece("phone")
def phone():
    # rotary desk telephone 24 cm wide, 19 cm high
    B, D, W = "#535862", "#3b3f47", "#e6e2d6"
    side = [(-.08, .022), (.085, .022), (.085, .045), (.022, .118), (-.066, .118)]
    body = grp("body", [grp("shape", [grp("turn", [poly("wedge", side, -.085, .085, B)], rotate=[0, -90, 0]), bx("soft", -.085, .085, -.02, .135, -.085, .09, B, round=.028, mode="intersect")]), bx("base", -.098, .098, .006, .03, -.09, .095, B, round=.012),
                        box("foot", [.08, .005, .075], [.022, .01, .022], D, round=.003, mirror="x"), box("foot2", [.08, .005, -.07], [.022, .01, .022], D, round=.003, mirror="x")])
    prongs = grp("cradle", [bx("post", .040, .064, .11, .142, -.04, -.006, B, round=.005), bx("horn", .040, .064, .132, .156, -.048, -.036, B, round=.004), bx("horn2", .040, .064, .132, .156, -.010, .002, B, round=.004)], mirror="x")
    a = 49
    def on_face(n, kids, lift): return grp(n, kids, at=[0, .0815+lift*math.cos(math.radians(a)), .0535+lift*math.sin(math.radians(a))], rotate=[a, 0, 0])
    holes = [cyl(f"h{i}", [.031*cs(60+i*30), 0, .031*sn(60+i*30)], .0074, .03, D, mode="sub") for i in range(10)]
    plate = on_face("plate", [cyl("disc", [0, 0, 0], .045, .006, W)], .002)
    dial = on_face("dial", [cyl("wheel", [0, 0, 0], .046, .007, D, round=.15), *holes, cyl("hub", [0, .004, 0], .0165, .006, D)], .0075)
    card = on_face("card", [cyl("face", [0, 0, 0], .013, .004, W), bx("stop", .029, .05, -.004, .004, .022, .028, W)], .0125)
    Y = .166
    hand = [fine("bar", [spl("a", [[-.096, Y+.004, -.022, .013], [-.05, Y+.024, -.022, .011], [0, Y+.028, -.022, .011]], B), spl("b", [[0, Y+.028, -.022, .011], [.05, Y+.024, -.022, .011], [.096, Y+.004, -.022, .013]], B)], 10),
            grp("cups", [lathe("cup", [0, 0, 0], [[.028, -.022], [.031, -.018], [.029, -.008], [.018, .012], [.012, .022]], B), cyl("lip", [0, -.024, 0], .024, .008, D, round=.2)], at=[.098, Y-.006, -.022], rotate=[0, 0, 14], blend=0),
            grp("cups2", [lathe("cup", [0, 0, 0], [[.028, -.022], [.031, -.018], [.029, -.008], [.018, .012], [.012, .022]], B), cyl("lip", [0, -.024, 0], .024, .008, D, round=.2)], at=[-.098, Y-.006, -.022], rotate=[0, 0, -14])]
    # coiled cord: discs threaded along a path from the left cup to the back of the base
    path = [(-.108, .142, -.022), (-.135, .11, -.01), (-.142, .06, .01), (-.135, .018, .03), (-.112, .011, .02), (-.092, .016, -.01)]
    coil, core, k = [], [], 0
    for p, q in zip(path, path[1:]):
        d = [q[j]-p[j] for j in range(3)]; l = math.hypot(*d); t = [v/l for v in d]
        rot = [round(math.degrees(math.asin(t[2])), 2), 0, round(math.degrees(math.atan2(-t[0], t[1])), 2)]
        core.append(rod(f"core{k}", p, q, .0035, D, round_=1))
        for m in range(int(l/.0075)):
            c = [p[j]+t[j]*(m+.5)*.0075 for j in range(3)]
            coil.append(cyl(f"c{k}_{m}", c, .0075, .0042, B, rotate=rot, round=.6)); k += 1
        k += 1
    return "Black rotary desk telephone: receiver on its cradle, finger dial, coiled cord", [layer("Plastic", "plastic", [body, prongs, dial]+core+coil, rough=.25), layer("Plastic_dial", "plastic", [plate, card]), layer("Plastic_hand", "plastic", hand, rough=.25)], {"mount": "surface", "is": "telephone", "parts": {"receiver": part(["Plastic_hand"], "loose")}}


@piece("guitar")
def guitar():
    # acoustic guitar 1.0 m, standing on its end; built in cm
    TOP, BACK, CREAM, NECK, FB, DK, ST, IV = "#e3ad63", "#6e3a1f", "#efe0bc", "#8e4c28", "#3a2218", "#1c120d", "#c9cdd0", "#eee6d0"
    O = [[0, 0], [10.5, .7], [15.6, 3.4], [18.4, 9], [18.5, 13], [16.6, 18.5], [12.6, 24], [11.4, 28], [12.6, 32], [14.1, 37.5], [13.4, 42.5], [10, 46.5], [5, 48.3], [0, 49]]
    def plate(n, c, shrink, z0, z1):
        pr = [[max(0, r-shrink) if r else 0, y] for r, y in O]; pr[0][1] += shrink; pr[-1][1] -= shrink; pr[1][1] = max(pr[1][1], pr[0][1]+.15); pr[-2][1] = min(pr[-2][1], pr[-1][1]-.15)
        return grp(n, [lathe("outline", [0, 0, 0], pr, c), box("slab", [0, 24.5, (z0+z1)/2], [44, 56, z1-z0], c, mode="intersect")])
    hole = 32
    body = grp("body", [plate("sides", BACK, 0, -5, 4.4), plate("binding", CREAM, 0, 4.0, 4.9), plate("top", TOP, .8, 4.4, 5.25),
                        cyl("soundhole", [0, hole, 5], 4.8, 3.2, DK, axis="z", mode="sub")])
    rosette = [torus("rosette", [0, hole, 5.2], 5.8, .42, FB, axis="z")]
    guard = grp("guard", [ball("leaf", [6.3, 25.5, 5.2], [8.5, 12, .8], "#7c3a22", rotate=[0, 0, 30]), cyl("keep", [0, hole, 5], 6.4, 6, "#7c3a22", axis="z", mode="sub")])
    bridge = [box("bridge", [0, 13.5, 5.6], [15, 3, 1.2], FB, round=.5), box("saddle", [0, 14, 6.4], [8.4, .9, .8], IV, round=.2)]
    pins = grp("pins", [ball("pin", [0, 12.3, 6.2], [.9, .9, .9], IV)], repeat=lin(6, 1, 1, 1.15, 0, 0))
    neck = [box("heel", [0, 47, 1.8], [5.6, 6, 6.4], NECK, round=1.6), box("neck", [0, 62, 4.9], [5.6, 33, 2.4], NECK, round=.5), box("fingerboard", [0, 58.5, 6.2], [5.6, 39.6, .9], FB, round=.1)]
    frets = grp("frets", [box("fret", [0, 0, 6.65], [5.3, .45, .4], ST)], at=[0, 61.5, 0], repeat=lin(1, 13, 1, 0, 2.5, 0))
    HA = [0, 77.5, 4.8]
    def head(n, kids): return grp(n, kids, at=HA, rotate=[-9, 0, 0])
    hw = head("headwood", [box("plate", [0, 9, 0], [9, 19, 2.2], NECK, round=.9), box("face", [0, 9, 1.0], [8.2, 18.2, .6], FB, round=.2)])
    hs = head("posts", [rod(f"post{i}{s}", [s*4.0, 4+i*5, 0], [s*5.8, 4+i*5, 0], .55, ST) for i in range(3) for s in (1, -1)] + [cyl(f"cap{i}{s}", [s*2.7, 4+i*5, 1.4], .75, .8, ST, axis="z") for i in range(3) for s in (1, -1)])
    hb = head("buttons", [ball(f"button{i}{s}", [s*6.4, 4+i*5, 0], [1.7, 2.6, 1.3], IV) for i in range(3) for s in (1, -1)])
    strings = [rod(f"string{i}", [-2.9+i*1.16, 13, 6.85], [-1.9+i*.76, 78.5, 6.9], .2, ST) for i in range(6)]
    cm = lambda n, s: grp(n, up(s, .01))
    return "Acoustic guitar standing: honey spruce top with cream binding, dark sides, sound hole, bridge, fretted neck, six tuners and strings", [
        layer("Wood", "lumber", [cm("body", [body])], hollow=True, finish="varnished"),
        layer("Wood_neck", "lumber", [cm("neck", neck+rosette+bridge[:1]+[hw])]),
        layer("Plastic", "plastic", [cm("trim", [guard, bridge[1], pins, hb])]),
        layer("Steel", "steel", [cm("metal", [frets, hs]+strings)])], {"mount": "held", "setting": ["home"]}


@piece("ball")
def ball_():
    # red rubber playground ball 22 cm
    C = "#d4403b"
    b = grp("ball", [ball("skin", [0, .11, 0], .22, C), grp("s1", [torus("seam", [0, 0, 0], .11, .0016, "#a92f2c")], at=[0, .11, 0], rotate=[20, 0, 58], mode="sub"),
                     grp("s2", [torus("seam2", [0, .055, 0], .0953, .0016, "#a92f2c")], at=[0, .11, 0], rotate=[62, 0, -25], mode="sub")])
    return "Plain red rubber ball 22 cm with moulded seams", [layer("Rubber", "rubber", [b], rough=.55, hollow=True)], {"is": "ball"}


@piece("doll")
def doll():
    # sitting rag doll with a plastic face, 36 cm
    SK, DR, FOLD, WH, HAIR, SH, PINK = "#f0c9a4", "#6f9fc8", "#5b8ab4", "#f4f1ea", "#9c5a32", "#7a4a30", "#e8928a"
    HY = .262
    face = [ball("head", [0, HY, .002], [.148, .14, .134], SK), ball("nose", [0, HY-.018, .070], [.014, .012, .012], SK)]
    legs = [spl("leg", [[.035, .04, .0, .028], [.052, .031, .07, .024], [.066, .028, .135, .019]], SK, mirror="x")]
    arms = [spl("arm", [[.052, .165, 0, .019], [.096, .128, .012, .018], [.122, .09, .034, .015]], SK, mirror="x"),
            ball("hand", [.129, .076, .043], [.032, .042, .026], SK, rotate=[-15, 0, 35], mirror="x")]
    skin = grp("skin", [grp("face", face, blend=.008)] + legs + arms)
    skirt = grp("skirt", [lathe("cone", [0, 0, 0], [[.128, .012], [.132, .022], [.096, .06], [.052, .112], [.042, .125]], DR),
                          grp("folds", [rod("f", [0, .12, .056], [0, .0, .14], .0075, FOLD)], mode="sub", blend=.006, repeat=rad(13, 0))])
    torso = [lathe("bodice", [0, 0, 0], [[.048, .11], [.052, .14], [.050, .175], [.032, .197], [.022, .205]], DR), lathe("waist", [0, 0, 0], [[.052, .108], [.056, .114], [.052, .122]], FOLD),
             ball("puff", [.056, .166, 0], [.056, .05, .052], DR, mirror="x"),  grp("cuffs", [grp("c", [torus("cuff", [0, 0, 0], .019, .005, FOLD)], at=[.071, .150, .004], rotate=[0, 0, 42])], mirror="x")]
    collar = [ball("flap", [.022, .192, .040], [.052, .030, .012], WH, rotate=[-20, 16, -22], mirror="x"), torus("band", [0, .199, .0], .028, .006, WH)]
    socks = [grp("socks", [rod("sock", [.059, .030, .10], [.067, .028, .14], .022, WH, round_=.4)], mirror="x")]
    shoes = [ball("shoe", [.070, .035, .152], [.058, .07, .05], SH, mirror="x"), grp("straps", [grp("s", [torus("strap", [0, 0, 0], .0215, .0045, SH)], at=[.066, .029, .130], rotate=[90, 0, -10])], mirror="x")]
    hair = grp("cap", [ball("shell", [0, HY+.008, -.004], [.168, .158, .158], HAIR),
                       ball("window", [0, HY-.045, .075], [.146, .150, .12], HAIR, mode="sub"),
                       grp("strands", [rod(f"s{i}", [x*.5, HY+.092, .015], [x, HY+.02, .082], .0022, HAIR) for i, x in enumerate((-.05, -.03, -.01, .012, .034, .052))], mode="sub", blend=.003)])
    tails = [spl("tail", [[.072, HY-.005, -.008, .022], [.103, HY-.045, -.006, .032], [.106, HY-.088, .004, .024], [.101, HY-.11, .012, .011]], HAIR, mirror="x")]
    ties = [grp("ties", [grp("t", [torus("tie", [0, 0, 0], .025, .006, "#d4554f")], at=[.089, HY-.024, -.007], rotate=[0, 0, 40])], mirror="x")]
    eyes = [ball("eye", [.028, HY-.004, .0665], [.017, .021, .008], "#3a241a", mirror="x")]
    paint = [ball("cheek", [.043, HY-.028, .0585], [.022, .015, .008], PINK, rotate=[0, 34, 0], mirror="x"),
             bent("mouth", [(-.016, HY-.035, .0635), (-.007, HY-.041, .0645), (.007, HY-.041, .0645), (.016, HY-.035, .0635)], .0026, "#b8504a", f=.006)]
    return "Sitting girl doll: brown yarn hair with fringe and pigtails, blue dress with white collar, brown shoes", [
        layer("Plastic", "plastic", [skin]+paint, rough=.5), layer("Cloth", "cotton", [skirt]+torso, hollow=True), layer("Cloth_white", "cotton", collar+socks),
        layer("Wool", "wool", [hair]+tails), layer("Cloth_tie", "cotton", ties), layer("Leather", "leather", shoes), layer("Obsidian", "obsidian", eyes)], {
        "mount": "surface", "depicts": "girl", "setting": ["home"], "sockets": {"head": {"takes": "head", "at": [0, HY+.015, 0], "size": .16}}}


@piece("flag")
def flag():
    # red flag on a 1 m pole, cloth 62 x 40 cm
    R, W = "#cf3a35", "#b98a55"
    pole = [rod("pole", [0, 0, 0], [0, 1.0, 0], .013, W), ball("knob", [0, 1.015, 0], .042, "#c9a24a"), cyl("collar", [0, .995, 0], .017, .014, "#c9a24a"), cyl("ferrule", [0, .012, 0], .016, .024, "#c9a24a")]
    cloth = [cyl("sleeve", [0, .775, 0], .019, .40, "#b42f2b", round=.1)]
    N, Lx = 11, .62
    def wz(u): return .05*u*math.sin(u*math.pi*2.6)+.012*math.sin(u*math.pi)
    for i in range(N):
        u, v = i/N, (i+1)/N
        x0, x1, z0, z1 = .01+u*Lx, .01+v*Lx, wz(u), wz(v); m = (u+v)/2
        cloth.append(box(f"c{i}", [(x0+x1)/2, .775-.05*m*m+.022*math.sin(m*math.pi*2.2)*m, (z0+z1)/2], [math.hypot(x1-x0, z1-z0)+.002, .40, .012], R, rotate=[0, round(math.degrees(math.atan2(-(z1-z0), x1-x0)), 2), 0], blend=.018))
    gold = pole[1:]
    return "Red flag flying from a short wooden pole with a brass knob", [layer("Wood", "lumber", pole[:1]), layer("Brass", "brass", gold), layer("Cloth", "cloth", cloth)], {"mount": "held"}


@piece("sword")
def sword():
    # longsword 1.1 m, point up, standing on the pommel
    S_, I, G, L_ = "#dde2e7", "#a4a9b0", "#5a3524", "#43261a"
    tip = [(-.038, .25), (.038, .25), (.027, .96), (.0, 1.10), (-.027, .96)]
    blade = grp("blade", [grp("lens", [almond("sect", [0, 0, 0], .039, .0095, .9, S_)], at=[0, .68, 0], rotate=[90, 0, 0]),
                          poly("outline", tip, -.03, .03, S_, mode="intersect"),
                          cyl("fuller", [0, .57, .0138], .0095, .62, "#9aa1a9", mode="sub", round=.5, mirror="z")])
    guard = [bx("cross", -.125, .125, .232, .258, -.014, .014, I, round=.007), bx("end", .112, .134, .230, .272, -.015, .015, I, round=.008, mirror="x"),
             bx("block", -.032, .032, .222, .27, -.017, .017, I, round=.006)]
    grip = [lathe("grip", [0, 0, 0], [[.0135, .055], [.0165, .14], [.015, .228]], G)]
    wraps = [torus(f"wrap{i}", [0, .07+i*.022, 0], .0145+.001*(1 if 1 < i < 6 else 0), .0045, L_) for i in range(7)]
    pommel = [cyl("disc", [0, .034, 0], .034, .026, I, axis="z", round=.25), cyl("boss", [0, .034, 0], .017, .038, I, axis="z", round=.3), ball("peen", [0, .002+.0035, 0], [.016, .011, .016], I)]
    return "Steel longsword 1.1 m: fullered blade, straight cross guard, leather-wrapped grip, disc pommel", [layer("Steel", "steel", [blade]), layer("Iron", "iron", guard+pommel), layer("Leather", "leather", grip+wraps)], {"mount": "held"}


@piece("shield")
def shield():
    # round shield 80 cm, standing on its rim
    W, D, I, I2 = "#8a5a35", "#6e4527", "#74787e", "#9aa0a6"
    Y = .405
    disc = grp("boards", [cyl("disc", [0, Y, 0], .385, .032, W, axis="z"),
                          grp("seams", [bx(f"s{i}", x-.0025, x+.0025, 0, .82, -.03, .03, D) for i, x in enumerate((-.29, -.193, -.097, 0, .097, .193, .29))], mode="seam", blend=.006)])
    rim = grp("rim", [cyl("out", [0, Y, 0], .405, .052, I, axis="z", round=.15), cyl("bore", [0, Y, 0], .355, .08, I, axis="z", mode="sub")])
    def riv(n, r, count, z, size, off=0): return [ball(f"{n}{i}", [r*cs(off+i*360/count), Y+r*sn(off+i*360/count), z], size, I2) for i in range(count)]
    boss = [cyl("flange", [0, Y, .019], .098, .014, I, axis="z", round=.25), ball("dome", [0, Y, .024], [.135, .135, .09], I2)]
    back = [bx("batten", -.26, .26, Y+.15, Y+.20, -.034, -.012, D, round=.005), bx("batten2", -.26, .26, Y-.20, Y-.15, -.034, -.012, D, round=.005),
            bx("pad", -.09, .09, Y-.09, Y+.09, -.022, -.012, D, round=.003)]
    grip = [bx("bar", -.13, .13, Y-.018, Y+.018, -.082, -.056, I, round=.01), bx("leg", .108, .134, Y-.018, Y+.018, -.07, -.012, I, round=.006, mirror="x")]
    return "Round wooden shield 80 cm: planks, riveted iron rim and boss, grip and battens behind", [layer("Wood", "lumber", [disc]+back), layer("Iron", "iron", [rim]+boss+grip+riv("r", .38, 12, .026, .024, 15)+riv("b", .08, 8, .027, .016))], {"mount": "held"}


@piece("bow_and_arrow")
def bow_and_arrow():
    # drawn hunting bow 1.2 m high, arrow nocked
    W, G, ST, F = "#96603a", "#4e2f1f", "#e3d8bd", "#eee8da"
    Y = .62
    limbs = fine("bow", [spl("up", [[-.17, .62, 0, .022], [-.15, .86, 0, .018], [-.04, 1.09, 0, .013], [.07, 1.17, 0, .01]], W),
                         spl("up2", [[.07, 1.17, 0, .01], [.10, 1.19, 0, .008], [.11, 1.23, 0, .009]], W),
                         spl("dn", [[-.17, .62, 0, .022], [-.15, .38, 0, .018], [-.04, .15, 0, .013], [.07, .07, 0, .01]], W),
                         spl("dn2", [[.07, .07, 0, .01], [.10, .05, 0, .008], [.11, .01, 0, .009]], W)], 4)
    grip = [rod("grip", [-.17, .55, 0], [-.17, .69, 0], .027, G, round_=.3)] + [torus(f"band{i}", [-.17, y, 0], .027, .006, W) for i, y in enumerate((.555, .685))]
    nock = (.30, Y, .024)
    string_ = [rod("s1", [.07, 1.17, 0], nock, .0055, ST, round_=1), rod("s2", [.07, .07, 0], nock, .0055, ST, round_=1)]
    z = .033
    shaft = [rod("shaft", [-.40, Y, z], [.32, Y, z], .0095, "#b5814e")]
    head = grp("head", [poly("tip", [(-.475, Y), (-.395, Y-.032), (-.395, Y+.032)], z-.007, z+.007, "#8d9298")])
    vane = [(.16, Y), (.27, Y), (.31, Y+.045), (.20, Y+.045)]
    feathers = [poly("v1", vane, z-.004, z+.004, F), poly("v2", [(.16, Y), (.20, Y-.045), (.31, Y-.045), (.27, Y)], z-.004, z+.004, F),
                bx("v3", .17, .28, Y-.004, Y+.004, z, z+.04, F, round=.002)]
    return "Hunting bow drawn with one arrow nocked", [layer("Wood", "lumber", [limbs]+grip[1:], finish="varnished"), layer("Leather", "leather", grip[:1]), layer("Rope", "rope", string_),
                                                       layer("Wood_arrow", "lumber", shaft), layer("Steel_arrow", "steel", [head]), layer("Feather_arrow", "feather", feathers)], {"mount": "held", "parts": {"arrow": part(["Wood_arrow", "Steel_arrow", "Feather_arrow"], "loose")}}


@piece("bomb")
def bomb():
    # cartoon bomb: iron ball 20 cm, neck and rope fuse
    I, R = "#55585f", "#c6a877"
    sh = ball("shell", [0, .10, 0], .20, I)
    neck = grp("neck", [cyl("collar", [0, .098, 0], .040, .045, "#656b76", round=.15), cyl("lip", [0, .122, 0], .044, .012, "#656b76", round=.3), cyl("hole", [0, .13, 0], .016, .05, I, mode="sub")], at=[0, .10, 0], rotate=[0, 0, -30])
    fuse = fine("fuse", [spl("a", [[.05, .19, 0, .0095], [.082, .248, 0, .0095], [.112, .258, 0, .0095], [.14, .235, 0, .0095]], R),
                         spl("b", [[.14, .235, 0, .0095], [.15, .22, 0, .0085], [.157, .198, 0, .006]], R),
                         rod("f1", [.156, .203, 0], [.171, .180, .004], .0045, R, round_=1), rod("f2", [.156, .203, 0], [.158, .173, -.003], .0045, R, round_=1),
                         rod("f3", [.156, .203, 0], [.144, .178, .002], .0045, R, round_=1), ball("knot", [.156, .204, 0], .018, R)], 5)
    return "Round black bomb with a collared neck and a curling rope fuse", [layer("Cast_iron", "cast_iron", [sh, neck], rough=.4), layer("Rope", "rope", [fuse])], {"is": "bomb", "sockets": {"flame": {"for": "fire", "at": [.157, .198, 0], "size": .03}}}


@piece("laser")
def laser():
    # laser pointer 14 cm lying, lens at -x
    R, A = "#b52a2e", "#c6cbd0"
    body = along_x("body", [lathe("tube", [0, 0, 0], [[.0098, -.044], [.0098, .058]], R), grp("groove", [torus("g", [0, .040, 0], .0102, .0009, R)], mode="sub")], at=[0, .0108, 0])
    ends = along_x("ends", [grp("front", [lathe("nose", [0, 0, 0], [[.0095, -.07], [.0106, -.068], [.0106, -.043]], A), cyl("bore", [0, -.07, 0], .0065, .012, "#888e94", mode="sub")]),
                            torus("band", [0, -.043, 0], .0100, .0009, A), lathe("cap", [0, 0, 0], [[.0103, .057], [.0103, .068], [.0085, .07]], A)], at=[0, .0108, 0])
    button = [cyl("seat", [-.012, .0205, 0], .0058, .003, A, round=.2), ball("button", [-.012, .022, 0], [.009, .006, .009], "#e9ecee")]
    lens = along_x("lens", [ball("glass", [0, -.064, 0], [.0136, .006, .0136], "#ff4a48")], at=[0, .0108, 0])
    return "Red laser pointer 14 cm: metal ends, button, recessed red lens", [layer("Aluminium", "aluminium", [grp("t1", [ends]+button, rotate=[0, 24, 0])]), layer("Aluminium_red", "aluminium", [grp("t2", [body], rotate=[0, 24, 0])], finish="painted"), layer("Crystal", "crystal", [grp("t3", [lens], rotate=[0, 24, 0])])], {"mount": "held", "is": "laser_pointer"}


@piece("coin")
def coin():
    # gold coin 26 mm lying, head in relief (built 100 times larger)
    G, G2 = "#e0b64c", "#eccb6a"
    disc = grp("disc", [cyl("blank", [0, .18, 0], 1.3, .36, G, round=.1), cyl("field", [0, .38, 0], 1.10, .14, "#c99f3c", mode="sub"),
                        cyl("back", [0, -.02, 0], 1.10, .12, "#c99f3c", mode="sub"),
                        grp("reeds", [cyl("r", [1.31, .18, 0], .045, .5, G)], mode="sub", repeat=rad(48, 0))])
    def relief(n, pts, top): return poly(n, pts, .28, top, G2)
    face = [cyl("skull", [.08, .345, -.19], .39, .13, G2), relief("face", [(-.29, -.20), (.14, -.20), (.14, .46), (-.24, .44), (-.33, .22)], .41),
            relief("nose", [(-.32, -.02), (-.32, .24), (-.52, -.01)], .41),
            relief("lip", [(-.30, -.12), (-.30, .0), (-.40, -.09)], .41),
            relief("chin", [(-.29, -.14), (-.31, -.30), (-.20, -.34), (.06, -.19)], .41),
            relief("neck", [(-.10, -.64), (.28, -.64), (.26, -.10), (-.08, -.24)], .41),
            relief("bust", [(-.44, -.80), (.52, -.80), (.28, -.56), (-.14, -.58)], .41)]
    face[0] = cyl("skull", [.08, .20, .345], .38, .13, G2, axis="z")
    lines = [cyl("eye", [-.19, .15, .41], .05, .08, "#a8842c", axis="z", mode="sub"),
             bent("hairline", [(-.27, .38, .41), (-.04, .30, .41), (.02, .08, .41), (.12, -.06, .41), (.34, -.10, .41)], .028, "#a8842c", f=.1, mode="sub"),
             bent("lock", [(-.06, .47, .41), (.20, .38, .41), (.30, .18, .41), (.28, .02, .41)], .022, "#a8842c", f=.1, mode="sub")]
    head = grp("head", face+lines, rotate=[-90, 0, 0])
    dots = [ball(f"d{i}", [.92*cs(a), .32, .92*sn(a)], [.11, .1, .11], G2) for i, a in enumerate(list(range(-50, 71, 15))+list(range(110, 231, 15)))]
    rev = [torus("rring", [0, .05, 0], .55, .07, G2)]
    return "Gold coin: reeded edge, raised rim, head in profile", [layer("Gold", "gold", [grp("coin", up([disc, head, *dots, *rev], .01))])], {"mount": "surface", "depicts": "person", "setting": ["home"]}


@piece("money")
def money():
    # two bundles of banknotes 156 x 66 mm, each 19 mm thick
    P1, P2, INK, BAND = "#e8eed2", "#c9d4b0", "#7d9b76", "#e0b65c"
    paper, ink, band = [], [], []
    for i, (x, z, ry) in enumerate(((0, 0, 0), (-.005, .002, 4))):
        y = i*.0192; at = [x, y, z]; rot = [0, ry, 0]
        stack = grp("sheets", [bx("block", -.078, .078, 0, .0192, -.033, .033, P1, round=.0012),
                               grp("cuts", [bx("cut", -.09, .09, .0034, .0044, .0318, .04, P2), bx("cut2", -.09, .09, .0034, .0044, -.04, -.0318, P2),
                                            bx("cut3", .0768, .09, .0034, .0044, -.04, .04, P2), bx("cut4", -.09, -.0768, .0034, .0044, -.04, .04, P2)], mode="sub", repeat=lin(1, 4, 1, 0, .0038, 0))])
        paper.append(grp(f"p{i}", [stack], at=at, rotate=rot))
        band.append(grp(f"b{i}", [grp("loop", [bx("wrap", .018, .040, -.0002 if i == 0 else 0, .0199, -.0339, .0339, BAND, round=.0008), bx("in", .0, .06, .0006, .019, -.0328, .0328, BAND, mode="sub")]),
                                  bx("stripe", .026, .032, .0194, .0204, -.0342, .0342, "#f0e6c8")], at=at, rotate=rot))
    frame = grp("frame", [bx("out", -.071, .071, .0380, .0392, -.027, .027, INK), bx("in", -.068, .068, .03, .05, -.024, .024, INK, mode="sub")])
    mid = grp("print", [frame, cyl("oval", [-.018, .0386, 0], .016, .0012, INK), cyl("seal", [-.052, .0386, .004], .007, .0012, INK), cyl("seal2", [.056, .0386, -.004], .009, .0012, INK)], at=[-.005, 0, .002], rotate=[0, 4, 0])
    return "Stack of two bundles of plain green banknotes with paper bands", [layer("Paper", "paper", paper+[mid]), layer("Paper_band", "paper", band)], {"mount": "surface"}


run(__file__)
