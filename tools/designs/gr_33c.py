"""Sheet 33, rows 5 to 6: drums, hand percussion, mallet instruments, chimes, music box, sticks, pick and bow."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

STEEL, DARK, BLACK, SKIN = "#b9bec4", "#3b3a3c", "#26252a", "#f6e8c6"


def pol(a, r, y):
    """Point at angle a (degrees, 0 = front) and radius r."""
    return [r*sn(a), y, r*cs(a)]


def yawbar(n, a, b, w, h, c, **k):
    """Rectangular beam from a to b (level): w across, h high."""
    dx, dz = b[0]-a[0], b[2]-a[2]
    return box(n, P((a[0]+b[0])/2, a[1], (a[2]+b[2])/2), P(math.hypot(dx, dz), h, w), c, rotate=[0, round(math.degrees(math.atan2(-dz, dx)), 4), 0], **k)


def tripod(top, hub, spread, r=.012):
    """Percussion stand: centre post, three folding legs with braces and rubber feet."""
    st = [rod("post", [0, .1, 0], [0, top, 0], r*1.25, STEEL), cyl("clutch", [0, hub, 0], r*2, .045, DARK, round=.2),
          cyl("slider", [0, .14, 0], r*1.8, .035, DARK, round=.2)]
    feet = []
    for i, a in enumerate((62, -62, 180)):
        foot, mid = pol(a, spread, .03), pol(a, spread*.55, hub-(hub-.03)*.55)
        st += [rod(f"leg{i}", pol(a, r, hub), foot, r, STEEL, round_=1), rod(f"brace{i}", pol(a, r, .14), mid, r*.75, STEEL, round_=1)]
        feet.append(rod(f"foot{i}", pol(a, spread-.015, .045), pol(a, spread+.012, .012), r*1.6, BLACK, round_=.6))
    return st, feet


def caster(i, x, z, top):
    """Swivel caster under a leg: fork in steel, wheel a part of its own."""
    R = .042
    fork = [cyl(f"swivel{i}", [x, top-.012, z], .02, .03, STEEL, round=.2), bx(f"fork{i}", x-.024, x+.024, top-.032, top-.018, z-.018, z+.018, STEEL, round=.003)]
    fork += [bx(f"cheek{i}{s}", x+s*.017, x+s*.025, R-.008, top-.02, z-.012, z+.012, STEEL) if s > 0 else
             bx(f"cheek{i}b", x-.025, x-.017, R-.008, top-.02, z-.012, z+.012, STEEL) for s in (1, -1)]
    wheel = [cyl("tyre", [x, R, z], R, .03, BLACK, axis="x", round=.35), cyl("hub", [x, R, z], .013, .05, STEEL, axis="x")]
    return fork, layer(f"Rubber_wheel_{i}", "rubber", wheel[:1]), layer(f"Steel_wheel_{i}", "steel", wheel[1:]), part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", [x, R, z], [1, 0, 0])


@piece("timpani")
def timpani():
    # pedal kettledrum, head 74 cm, 85 cm high
    CU, W = "#f29a55", "#80492c"
    kettle = shell("kettle", [[.07, .36], [.17, .385], [.265, .45], [.32, .54], [.345, .65], [.355, .80]], .014, CU, inside="#8a5230")
    head = [cyl("head", [0, .808, 0], .36, .022, SKIN, round=.2)]
    hoop = [torus("counterhoop", [0, .80, 0], .366, .014, STEEL), torus("bowl_band", [0, .765, 0], .356, .008, STEEL)]
    frame = [lathe("base", [0, 0, 0], [[.20, .10], [.215, .115], [.215, .15], [.18, .17]], W), cyl("column", [0, .27, 0], .05, .22, W), cyl("collar", [0, .355, 0], .09, .03, W, round=.3)]
    rods = [cyl("gauge", [0, .2, 0], .075, .035, W, round=.3)]
    for i, a in enumerate((30, 90, 150, 210, 270, 330)):
        frame += [bent(f"strut{i}", [pol(a, .375, .755), pol(a, .362, .62), pol(a, .245, .16), pol(a, .17, .135)], .02, W, f=.07)]
        rods += [rod(f"tension{i}", pol(a, .385, .815), pol(a, .38, .73), .009, STEEL, round_=1), ball(f"tee{i}", pol(a, .383, .82), .034, STEEL), ball(f"lug{i}", pol(a, .37, .745), .04, STEEL)]
    layers, parts = [], {}
    for i, a in enumerate((60, -60, 180), 1):
        x, _, z = pol(a, .30, 0)
        frame += [rod(f"foot{i}", pol(a, .17, .135), [x, .125, z], .03, W, round_=1)]
        f, t, h, p = caster(i, x, z, .125); rods += f; layers += [t, h]; parts[f"wheel_{i}"] = p
    pedal = [grp("pedal", [bx("plate", -.06, .06, -.012, .012, -.11, .11, DARK, round=.01), bx("heel", -.065, .065, .005, .025, .08, .11, DARK, round=.008)], at=[0, .07, .28], rotate=[14, 0, 0]),
             rod("pedal_arm", [0, .12, .16], [0, .065, .24], .016, DARK)]
    return "Pedal timpani 74 cm: copper kettle, stretched head under a steel counterhoop with six tension screws, brown struts to a base on three casters, tuning pedal", \
        [layer("Copper", "copper", [kettle], hollow=True), layer("Leather_head", "leather", head), layer("Steel", "steel", hoop+rods), layer("Wood", "lumber", frame), layer("Iron_pedal", "iron", pedal)]+layers, {"parts": parts, "setting": ["theatre"]}


@piece("steel_drum")
def steel_drum():
    # tenor pan 58 cm across on a yoke stand, rim about 1 m up
    S1, IN, NOTE = "#c6cbd0", "#aeb4bb", "#d9dde0"
    R, top, depth = .386, .10, .11
    cy = top+R-depth
    pan = [cyl("skirt", [0, -.005, 0], .29, .21, S1, round=.04), ball("dish", [0, cy, 0], 2*R, IN, mode="sub"),
           grp("under", [cyl("room", [0, -.04, 0], .272, .22, IN), ball("keep", [0, cy, 0], 2*(R+.026), IN, mode="sub")], mode="sub")]
    for i, (a, th) in enumerate([(a, 31) for a in range(0, 360, 45)]+[(a, 11) for a in (45, 135, 225, 315)]):
        rr, dp = (.058, .012) if th > 20 else (.042, .01)
        d = (sn(th)*sn(a), -cs(th), sn(th)*cs(a))
        pan.append(ball(f"note{i}", [(R-rr+dp)*d[0], cy+(R-rr+dp)*d[1], (R-rr+dp)*d[2]], 2*rr, NOTE, mode="sub"))
    pan += [torus("rim", [0, top-.004, 0], .283, .013, S1), torus("chime", [0, -.105, 0], .286, .009, S1)]
    for i, a in enumerate((35, -35, 145, -145)):
        pan.append(rod(f"lug{i}", pol(a, .292, -.075), pol(a, .292, -.02), .012, "#8d9399", round_=1))
    yoke = [bent("yoke", [[-.335, .84, 0], [-.335, .50, 0], [.335, .50, 0], [.335, .84, 0]], .015, STEEL, f=.04),
            rod("pin", [.27, .78, 0], [.335, .78, 0], .014, STEEL, mirror="x"), ball("knob", [.357, .78, 0], .045, DARK, mirror="x")]
    st, feet = tripod(.50, .36, .30, .015)
    return "Steel pan 58 cm: concave playing face with shallow note fields, deep skirt, tilted in a yoke on a folding tripod", \
        [layer("Steel", "steel", [grp("pan", pan, at=[0, .78, 0], rotate=[34, 0, 0])], hollow=True, finish="polished"), layer("Steel_stand", "steel", yoke+st), layer("Rubber", "rubber", feet)]


@piece("djembe")
def djembe():
    # 60 cm high, head 32 cm
    W, W2, R_ = "#b56a3a", "#8a4c2b", "#35302d"
    body = shell("goblet", [[.108, 0], [.112, .03], [.096, .05], [.075, .18], [.066, .27], [.084, .31], [.122, .36], [.146, .43], [.157, .52], [.16, .575]], .016, W, floor=-1)
    wood = [body, ring("foot_band", 0, .035, .118, .095, W2), torus("carve_lo", [0, .06, 0], .093, .006, W2), torus("carve_hi", [0, .125, 0], .083, .006, W2)]
    head = [lathe("skin", [0, 0, 0], [[.166, .562], [.169, .578], [.163, .596], [.15, .60]], SKIN)]
    rope = [torus("top_ring", [0, .558, 0], .168, .008, R_), torus("waist_ring", [0, .365, 0], .126, .008, R_), torus("lower_ring", [0, .345, 0], .117, .007, R_)]
    n = 14
    for i in range(n):
        a, d = i*360/n, 180/n
        for s, nm in ((1, "l"), (-1, "r")):
            rope.append(bent(f"lace{i}{nm}", [pol(a, .17, .555), pol(a+s*d*.55, .156, .47), pol(a+s*d, .13, .368)], .0048, R_, f=.04, seg=2))
        rope.append(ball(f"knot{i}", pol(a, .17, .566), .018, "#e8dcc0"))
    rope.append(bent("strap", [[.165, .555, 0], [.205, .52, 0], [.21, .42, 0], [.185, .36, 0], [.12, .357, 0]], .008, R_, f=.06))
    return "Djembe 60 cm: hollow goblet shell with carved foot bands, goat skin head laced with rope in zigzags, carry loop", \
        [layer("Wood", "lumber", wood, hollow=True), layer("Leather_head", "leather", head), layer("Rope", "rope", rope)]


@piece("taiko")
def taiko():
    # barrel drum 55 cm long, heads 50 cm, on a crossed stand; 1 m high
    BODY, W, W2, IR, ST = "#a94c28", "#a35a32", "#b86f42", "#2a2628", "#dcbc8a"
    yc = .70
    barrel = lathe("barrel", [0, 0, 0], [[.243, -.27], [.272, -.19], [.29, -.07], [.292, 0], [.29, .07], [.272, .19], [.243, .27]], BODY)
    skins = [grp(f"head{i}", [lathe("skin", [0, 0, 0], p, SKIN)]) for i, p in enumerate((
        [[.251, .235], [.262, .25], [.262, .285], [.248, .30]], [[.248, -.30], [.262, -.285], [.262, -.25], [.251, -.235]]))]
    iron = []
    for e, z in enumerate((.228, -.228)):
        for i in range(22):
            a = i*360/22
            iron.append(ball(f"tack{e}_{i}", [.268*sn(a), yc+.268*cs(a), z], .03, IR))
    for s in (1, -1):
        iron += [box(f"plate{s}", [s*.289, yc, 0], [.016, .072, .072], IR, rotate=[45, 0, 0], round=.004), torus(f"handle{s}", [s*.305, yc-.02, 0], .032, .008, IR, axis="x"), ball(f"boss{s}", [s*.298, yc+.012, 0], .028, IR)]
    stand = []
    for j, z in enumerate((.17, -.17)):
        for s in (1, -1):
            stand.append(rod(f"leg{j}{s}", [-s*.29, .02, z+s*.006], [s*.27, .575, z+s*.006], .027, W, round_=.25))
            stand.append(bx(f"pad{j}{s}", -s*.29-.045, -s*.29+.045, 0, .04, z-.035, z+.035, W2, round=.008))
        stand.append(rod(f"pin{j}", [0, .2975, z-.045], [0, .2975, z+.045], .016, IR))
    for s in (1, -1):
        stand += [rod(f"stretch{s}", [s*.245, .065, -.17], [s*.245, .065, .17], .018, W2)]
    stand.append(rod("spine", [0, .2975, -.17], [0, .2975, .17], .02, W2))
    bachi = [rod("bachi_a", [-.50, .019, .36], [-.265, .019, .19], .019, ST, round_=.7), rod("bachi_b", [-.47, .019, .415], [-.235, .019, .212], .019, ST, round_=.7)]
    return "Taiko on a crossed stand, 1 m: red-brown barrel, two hide heads fixed with rows of iron tacks, iron ring handles, two sticks on the floor in front", \
        [layer("Wood", "lumber", [grp("body", [barrel], at=[0, yc, 0], rotate=[90, 0, 0])], hollow=True, finish="varnished"), layer("Leather_head", "leather", [grp("heads", skins, at=[0, yc, 0], rotate=[90, 0, 0])]),
         layer("Iron", "iron", iron), layer("Wood_stand", "lumber", stand), layer("Wood_sticks", "lumber", bachi)], {"setting": ["temple", "theatre"]}


@piece("congas")
def congas():
    # pair on one stand: heads 30 cm, shells 72 cm, 98 cm high
    W, SEAM = "#f0c57e", "#d09c52"
    woods, heads, black, steel = [], [], [], []
    for d, x in enumerate((-.19, .19)):
        y0 = .25
        sh = shell("shell", [[.108, 0], [.124, .10], [.150, .26], [.162, .42], [.158, .55], [.146, .66], [.143, .70]], .016, W, floor=-1)
        staves = grp("staves", [bx(f"j{i}", -.002, .002, -.01, .71, .08, .19, SEAM, rotate=[0, i*36+18, 0]) for i in range(10)], mode="seam", blend=.0018)
        woods.append(grp(f"drum{d}", [sh, staves], at=[x, y0, 0]))
        heads.append(cyl(f"head{d}", [x, .958, 0], .152, .024, SKIN, round=.3))
        black.append(grp(f"rims{d}", [torus("crown", [0, .94, 0], .158, .013, BLACK), ring("foot_ring", .235, .265, .122, .098, BLACK)], at=[x, 0, 0]))
        for i, a in enumerate((0, 60, 120, 180, 240, 300)):
            p, q, r = pol(a, .167, .94), pol(a, .171, .80), pol(a, .158, .75)
            steel.append(rod(f"hook{d}{i}", [x+p[0], p[1], p[2]], [x+q[0], q[1], q[2]], .008, STEEL, round_=1))
            black.append(rod(f"lug{d}{i}", [x+q[0], .815, q[2]], [x+r[0], .755, r[2]], .019, BLACK, round_=.8))
    st, feet = tripod(.83, .39, .31, .016)
    st += [rod("arm_hi", [-.06, .70, 0], [.06, .70, 0], .02, STEEL), rod("arm_lo", [-.08, .42, 0], [.08, .42, 0], .02, STEEL), cyl("clamp", [0, .70, 0], .035, .07, DARK, round=.2), ball("wing", [0, .70, .045], .035, DARK)]
    return "Pair of congas on a tripod: barrel shells of pale staves, hide heads, black crown rims with six tuning hooks and lugs each", \
        [layer("Wood", "lumber", woods, hollow=True, finish="varnished"), layer("Leather_head", "leather", heads), layer("Iron", "iron", black), layer("Steel", "steel", steel+st), layer("Rubber", "rubber", feet)]


@piece("castanets")
def castanets():
    # two shells 6 cm wide lying on a table, one dome up, one hollow up, tied with a cord
    A, B, IN, C = "#c97a42", "#b86c38", "#9a5630", "#a07a52"
    def ear(h0, h1, c):
        return [grp("ear", [poly("tab", [(-.022, .014), (.022, .014), (.013, .040), (.008, .045), (-.008, .045), (-.013, .040)], h0, h1, c, soft=.003)], rotate=[-90, 0, 0]),
                cyl("hole", [.0062, (h0+h1)/2, -.036], .003, .05, "#3c2415", mode="sub", mirror="x")]
    cup = [lathe("shell", [0, 0, 0], [[.018, 0], [.027, .003], [.0315, .008], [.0318, .013]], B), ball("dish", [0, .050, 0], .086, IN, mode="sub"), *ear(.001, .0125, B),
           torus("lip", [0, .0126, .0], .0285, .0018, A)]
    dome = [lathe("shell", [0, 0, 0], [[.022, 0], [.029, .003], [.0318, .008], [.029, .0145], [.020, .0195], [.008, .022], [.001, .0223]], A), *ear(.004, .0165, A)]
    wood = [grp("cup", cup, at=[.022, 0, .004], rotate=[0, -14, 0]), grp("dome", dome, at=[-.019, .008, .006], rotate=[0, 16, 0])]
    knot = [.0, .022, -.052]
    cord = [bent("strand_a", [[-.0255, .020, -.028], [-.025, .026, -.034], knot], .0017, C, f=.006),
            bent("strand_b", [[.016, .012, -.032], [.012, .022, -.042], knot], .0017, C, f=.006),
            bent("strand_c", [[-.012, .020, -.030], [-.010, .025, -.038], knot], .0017, C, f=.006),
            bent("tail_a", [knot, [.012, .024, -.062], [.028, .020, -.062], [.040, .018, -.069]], .0017, C, f=.008),
            bent("tail_b", [knot, [.008, .022, -.054], [.022, .020, -.050], [.034, .014, -.054]], .0017, C, f=.008),
            ball("knot", knot, .0095, C), ball("knot_b", [.004, .022, -.054], .0075, C)]
    return "Castanets: two hardwood shells 6 cm wide standing overlapped, one showing its domed back and one its hollow, pierced ears tied with a knotted cord", \
        [layer("Wood", "lumber", [grp("shells", wood, at=[0, .038, 0], rotate=[90, 0, 0])], finish="polished"), layer("Rope", "rope", [grp("tie", cord, at=[0, .038, 0], rotate=[90, 0, 0])])], {"mount": "surface"}


@piece("cowbell")
def cowbell():
    # 19 cm bell plus clamp, mouth 13 x 7 cm
    C, C2 = "#9a9da1", "#c2c6ca"
    def tube(n, hw0, hw1, hd0, hd1, y0, y1, c, soft, **k):
        return grp(n, [poly("front", [(-hw0, y0), (hw0, y0), (hw1, y1), (-hw1, y1)], -.05, .05, c, soft=soft),
                       grp("side", [poly("s", [(-hd0, y0), (hd0, y0), (hd1, y1), (-hd1, y1)], -.08, .08, c, soft=soft)], rotate=[0, 90, 0], mode="intersect", blend=soft)], **k)
    bell = [tube("body", .066, .042, .037, .024, 0, .158, C, .006),
            tube("hollow", .060, .0365, .031, .0185, -.012, .151, "#55575b", .003, mode="sub"),
            bx("lip", -.052, .052, -.02, .006, -.05, .05, C, mode="sub", round=.001)]
    top = [bent("bridge", [[-.022, .152, 0], [-.022, .184, 0], [.022, .184, 0], [.022, .152, 0]], .0065, C2, f=.008), cyl("post", [0, .197, 0], .0075, .03, C2),
           cyl("nut", [0, .208, 0], .015, .012, C2, round=.2), bx("wing", -.028, .028, .208, .222, -.005, .005, C2, round=.004),
           ball("wing_end", [.028, .217, 0], .016, C2, mirror="x"), ball("rivet", [-.028, .05, .031], .012, "#6d7074")]
    return "Cowbell 22 cm: tapered flat steel bell open at the mouth, bridge handle with a wing screw for its mount", \
        [layer("Steel", "steel", bell+top, hollow=True)], {"mount": "surface"}


@piece("gong")
def gong():
    # gong 56 cm in a frame 94 cm wide, 1 m high
    W, W2 = "#a9623a", "#8c4e2c"
    R = .993
    arch = grp("arch", [cyl("o", [0, 1.0-R, 0], R, .07, W, axis="z"), cyl("i", [0, 1.0-R, 0], R-.066, .1, W, axis="z", mode="sub"), bx("keep", -.335, .335, .8, 1.1, -.06, .06, W, mode="intersect")])
    frame = [arch, bx("end", .32, .47, .874, .94, -.035, .035, W, round=.008, mirror="x"), bx("cap", .43, .48, .93, .957, -.04, .04, W2, round=.006, mirror="x"),
             bx("post", .325, .385, .03, .905, -.03, .03, W, round=.006, mirror="x"), bx("rail", -.34, .34, .15, .2, -.02, .02, W, round=.005),
             bx("runner", .315, .395, 0, .055, -.19, .19, W2, round=.012, mirror="x"), bx("toe", .318, .392, .04, .085, .13, .185, W2, round=.014, mirror="x"),
             bx("toe_b", .318, .392, .04, .085, -.185, -.13, W2, round=.014, mirror="x"),
             grp("braces", [poly("brace", [(-.12, .045), (0, .045), (0, .18)], -.022, .022, W)], at=[0, 0, 0], rotate=[0, 0, 0]),
             ]
    frame.pop()
    for s in (1, -1):
        frame.append(grp(f"brace{s}", [poly("wedge", [(0, .045), (.125, .045), (.02, .19), (0, .19)], -.022, .022, W2)], at=[.355, 0, s*.02], rotate=[0, -90*s, 0]))
    def disc(n, prof, c): return grp(n, [lathe(n+"l", [0, 0, 0], prof, c)], at=[0, .52, 0], rotate=[90, 0, 0])
    dark = [disc("plate", [[.268, -.006], [.272, .004], [.262, .012]], "#6f5b3e"),
            grp("skirt", [cyl("o", [0, 0, 0], .272, .06, "#6f5b3e", axis="z", round=.02), cyl("i", [0, 0, 0], .252, .1, "#5a4930", axis="z", mode="sub")], at=[0, .52, -.022]),
            disc("boss", [[.062, .008], [.06, .02], [.046, .034], [.02, .042]], "#4a3c2c"), torus("groove", [0, .52, .012], .207, .006, "#5a4930", axis="z")]
    face = [disc("face", [[.19, .006], [.188, .0145]], "#e0bd68")]
    cord = [bent(f"cord{s}", [[s*.105, .94, 0], [s*.115, .945, .042], [s*.15, .735, .02]], .006, "#c8ab80", f=.015) for s in (1, -1)]
    cord += [ball("eye", [.15, .735, .018], .026, "#3a2d1e", mirror="x")]
    return "Gong 56 cm with turned-back rim and raised boss, hung by two cords from an arched hardwood frame on runner feet", \
        [layer("Wood", "lumber", frame, finish="varnished"), layer("Bronze", "bronze", dark), layer("Brass", "brass", face), layer("Rope", "rope", cord)], {"setting": ["temple", "theatre"]}


def mallets(L, naturals, yb, barc, barc2, tubec, frame_c, z_half, lens, tubes, thick):
    """Keyboard percussion: two rows of bars of falling length over resonator tubes, in a black frame on casters.
    L: bar field length, z_half: half depth at the low and high end."""
    pitch = L/naturals
    bars, res, frame = [], [], []
    z0, z1 = z_half
    def lerp(a, b, t): return a+(b-a)*t
    for i in range(naturals):
        x = -L/2+pitch*(i+.5); t = i/(naturals-1)
        ln, tl = lerp(*lens, t), lerp(*tubes, t)
        zf = lerp(z0, z1, t)-ln/2-.012
        bars.append(bx(f"nat{i}", x-pitch*.41, x+pitch*.41, yb, yb+thick, zf-ln/2, zf+ln/2, barc, round=.005))
        res.append(cyl(f"tube{i}", [x, yb-.035-tl/2, zf], pitch*.37, tl, tubec, round=.08))
        if i % 7 in (0, 1, 3, 4, 5) and i < naturals-1:
            x2 = x+pitch/2; t2 = (i+.5)/(naturals-1)
            ln2, tl2 = lerp(*lens, t2)*.92, lerp(*tubes, t2)*.8
            zb = -lerp(z0, z1, t2)+ln2/2+.012
            bars.append(bx(f"acc{i}", x2-pitch*.39, x2+pitch*.39, yb+.035, yb+.035+thick, zb-ln2/2, zb+ln2/2, barc2, round=.005))
            res.append(cyl(f"tube_b{i}", [x2, yb-.035-tl2/2, zb], pitch*.37, tl2, tubec, round=.08))
    xe = L/2+.04
    for s, nm in ((1, "f"), (-1, "b")):
        a, b = [-xe, yb-.03, s*(z0-.005)], [xe, yb-.03, s*(z1-.005)]
        frame.append(yawbar(f"rail{nm}", a, b, .032, .05, frame_c, round=.006))
        t = lambda p, y: [p[0], y, p[2]*.45]
        frame.append(yawbar(f"cord{nm}", [-xe, yb-.012, s*.03 if s > 0 else -.075], [xe, yb-.012, s*.03 if s > 0 else -.05], .022, .022, frame_c))
    # rails under each row that carry the tubes
    frame += [yawbar("tube_rail_f", [-xe, yb-.075, z0-lens[0]/2-.012], [xe, yb-.075, z1-lens[1]/2-.012], .018, .03, frame_c),
              yawbar("tube_rail_b", [-xe, yb-.075, -z0+lens[0]*.46+.012], [xe, yb-.075, -z1+lens[1]*.46+.012], .018, .03, frame_c)]
    wheels, parts, n = [], {}, 0
    for sx, zz in ((-1, z0), (1, z1)):
        x = sx*(xe+.03)
        frame += [bx(f"end{sx}", x-.045, x+.045, yb-.075, yb+.04, -zz-.02, zz+.02, frame_c, round=.012),
                  rod(f"cross{sx}", [x, .2, -zz-.01], [x, .2, zz+.01], .018, frame_c), rod(f"cross_hi{sx}", [x, .52, -zz], [x, .52, zz], .014, frame_c)]
        for sz in (1, -1):
            frame.append(rod(f"leg{sx}{sz}", [x, yb-.05, sz*(zz-.03)], [x, .11, sz*(zz+.02)], .024, frame_c, round_=.3))
            n += 1
            f, tyre, hub, p = caster(n, x, sz*(zz+.02), .125)
            frame += f; wheels += [tyre, hub]; parts[f"wheel_{n}"] = p
    frame += [rod("stretcher", [-xe-.03, .2, 0], [xe+.03, .2, 0], .018, frame_c),
              rod("diag", [-xe-.03, .2, 0], [0, yb-.075, -.0], .009, frame_c), rod("diag2", [xe+.03, .2, 0], [0, yb-.075, 0], .009, frame_c),
              rod("mid_post", [0, .2, 0], [0, yb-.075, 0], .012, frame_c), rod("mid_tie", [0, yb-.075, -z0*.8], [0, yb-.075, z0*.8], .012, frame_c)]
    return bars, res, frame, wheels, parts


@piece("marimba")
def marimba():
    # concert marimba 2.2 m long, bars at 90 cm
    bars, res, frame, wheels, parts = mallets(1.95, 24, .875, "#9c4a2a", "#8a3f24", "#dfbd78", "#4b4749", (.36, .23), (.34, .19), (.62, .16), .028)
    return "Concert marimba 2.2 m: two rows of rosewood bars shortening to the right, long brass-coloured resonator tubes, black frame on four casters", \
        [layer("Wood_bars", "lumber", bars, finish="varnished"), layer("Brass", "brass", res), layer("Iron", "iron", frame)]+wheels, {"parts": parts, "setting": ["theatre"]}


@piece("vibraphone")
def vibraphone():
    # 1.45 m long, bars at 87 cm, damper pedal
    bars, res, frame, wheels, parts = mallets(1.24, 18, .84, "#d7dce1", "#c2c8ce", "#b4bbc2", "#48454a", (.29, .22), (.30, .21), (.48, .22), .022)
    frame += [bx("damper", -.60, .60, .805, .832, -.035, .01, "#8a2f2f", round=.008), rod("pull", [0, .03, .12], [0, .82, -.012], .01, STEEL),
              bx("pedal_base", -.06, .06, 0, .022, .04, .30, "#29272a", round=.008), rod("pedal_link", [0, .012, .06], [0, .2, 0], .014, "#29272a"),
              grp("pedal", [bx("plate", -.075, .075, -.008, .008, -.09, .09, DARK, round=.006)], at=[0, .045, .24], rotate=[12, 0, 0]),
              bx("motor", -.77, -.64, .72, .80, -.10, .06, "#3a383c", round=.012)]
    frame += [rod("fan_shaft", [-.65, .768, .03], [.64, .775, .03], .008, STEEL)]
    return "Vibraphone 1.45 m: two rows of silver metal bars, silver resonator tubes, damper bar worked by a floor pedal, motor box, black frame on casters", \
        [layer("Aluminium", "aluminium", bars+res), layer("Iron", "iron", frame)]+wheels, {"parts": parts, "setting": ["theatre"]}


@piece("wind_chimes_bamboo")
def wind_chimes_bamboo():
    # 76 cm from hanging ring to the sail
    BA, BA2, W, C = "#eab96c", "#c99548", "#c07c3c", "#96704e"
    top = .57
    wood = [lathe("disc", [0, top, 0], [[.086, -.016], [.095, -.006], [.095, .01], [.084, .018]], W)]
    cords = [torus("hook", [0, .752, 0], .016, .0045, C, axis="z")]
    for i, a in enumerate((45, 135, 225, 315)):
        cords.append(rod(f"hang{i}", [0, .737, 0], pol(a, .07, top+.012), .0042, C))
    tubes = []
    for i, ln in enumerate((.29, .34, .26, .37, .31, .24, .35, .28)):
        a = i*45+22
        x, _, z = pol(a, .064, 0)
        y1 = .485; y0 = y1-ln
        tubes.append(grp(f"tube{i}", [cyl("cane", [0, (y0+y1)/2, 0], .0185, ln, BA, round=.04), cyl("bore", [0, y0, 0], .012, .07, BA2, mode="sub"), cyl("bore_t", [0, y1, 0], .012, .05, BA2, mode="sub"),
                                     ring("node", y0+ln*.6, y0+ln*.6+.012, .0215, .015, BA2), ball("sound_hole", [.019*sn(a), y0+.07, .019*cs(a)], [.013, .022, .013], "#4a3018")], at=[x, 0, z]))
        cords += [rod(f"cord{i}", [x, top-.01, z], [x, y1-.035, z], .0042, C), rod(f"peg{i}", [x-.014, y1-.028, z], [x+.014, y1-.028, z], .0045, C)]
    cords.append(rod("centre", [0, top, 0], [0, .06, 0], .0042, C))
    wood += [cyl("striker", [0, .30, 0], .045, .022, W, round=.3), lathe("sail", [0, 0, 0], [[.032, 0], [.034, .008], [.022, .085], [.012, .095]], W)]
    return "Bamboo wind chimes: hanging ring, wooden crown disc, eight canes of different lengths on cords, round striker and a wooden sail below", \
        [layer("Bamboo", "bamboo", tubes, hollow=True), layer("Wood", "lumber", wood), layer("Rope", "rope", cords)], {"mount": "ceiling", "setting": ["garden"]}


@piece("bell_set")
def bell_set():
    # orchestra bells in their case, 64 x 30 cm, lid standing open, two mallets
    W, W2, BR, M, M2 = "#9c5630", "#b06c42", "#caa455", "#cfd4d9", "#b4bbc2"
    body = [bx("case", -.32, .32, 0, .072, -.13, .13, W, round=.008), bx("well", -.303, .303, .03, .1, -.113, .113, "#5e301c", mode="sub"),
            bx("strip", -.30, .30, .028, .043, .075, .09, W2), bx("strip_m", -.30, .30, .028, .043, -.005, .012, W2), bx("strip_b", -.30, .30, .028, .05, -.092, -.078, W2)]
    bars = []
    pitch = .575/16
    for i in range(16):
        x = -.2875+pitch*(i+.5); ln = .125-.055*i/15
        bars += [bx(f"bar{i}", x-pitch*.4, x+pitch*.4, .042, .055, .046-ln/2, .046+ln/2, M, round=.003), ball(f"pin{i}", [x, .055, .046+ln*.32], .009, "#5d6065")]
        if i % 7 in (0, 1, 3, 4, 5) and i < 15:
            x2 = x+pitch/2; l2 = ln*.82
            bars += [bx(f"acc{i}", x2-pitch*.38, x2+pitch*.38, .049, .063, -.062-l2/2, -.062+l2/2, M2, round=.003), ball(f"pin_b{i}", [x2, .063, -.062-l2*.3], .009, "#5d6065")]
    lid = grp("lid", [bx("plate", -.32, .32, 0, .034, 0, .26, W, round=.008), bx("hollow", -.303, .303, -.02, .02, .017, .243, "#9a5833", mode="sub")], at=[0, .074, -.13], rotate=[-103, 0, 0])
    brass = [cyl("hinge", [.21, .073, -.133], .007, .07, BR, axis="x", mirror="x"), bx("latch", .19, .23, .035, .07, .126, .138, BR, round=.003, mirror="x"),
             bent("handle", [[-.055, .045, .128], [-.05, .032, .15], [.05, .032, .15], [.055, .045, .128]], .0075, "#4a2c1c", f=.012),
             bx("boss", .048, .068, .032, .056, .126, .136, BR, round=.003, mirror="x")]
    sticks = [rod("shaft_a", [-.01, .006, .245], [.27, .018, .165], .0055, "#e0bd84", round_=1), rod("shaft_b", [.035, .006, .265], [.31, .018, .165], .0055, "#e0bd84", round_=1),
              ball("head_a", [.27, .018, .147], .036, "#d9a760"), ball("head_b", [.315, .018, .147], .036, "#d9a760")]
    return "Bell set: two rows of steel bars in a wooden case with the lid standing open, brass latches, carrying handle, two mallets resting at the front", \
        [layer("Wood", "lumber", body, finish="varnished"), layer("Wood_lid", "lumber", [lid], finish="varnished"), layer("Steel", "steel", bars, finish="polished"),
         layer("Brass", "brass", brass), layer("Wood_mallets", "lumber", sticks)], {"mount": "surface", "parts": {"lid": part(["Wood_lid"], "hinge", [0, .073, -.133], [1, 0, 0]), "mallets": part(["Wood_mallets"])}}


@piece("music_box_ballerina")
def music_box_ballerina():
    # jewellery music box 18 x 12 x 9 cm, lid open, dancer 7 cm
    W, W2, V, GO, PO, PINK, HAIR = "#96542e", "#7c4228", "#a22a40", "#e0ba60", "#ffe8da", "#f7bfc6", "#8a5c38"
    body = [bx("box", -.09, .09, .012, .082, -.06, .06, W, round=.004), bx("well", -.079, .079, .050, .12, -.049, .049, W2, mode="sub"),
            bx("plinth", -.097, .097, .006, .02, -.067, .067, W2, round=.004), bx("toe", .062, .098, 0, .012, .034, .068, W2, round=.004, mirror="xz")]
    velvet = [bx("floor", -.080, .080, .048, .055, -.050, .050, V), grp("walls", [bx("o", -.081, .081, .052, .078, -.051, .051, V), bx("i", -.072, .072, .04, .1, -.042, .042, V, mode="sub")])]
    def on_lid(n, kids): return grp(n, kids, at=[0, .084, -.06], rotate=[-98, 0, 0])
    lid = on_lid("lid", [bx("plate", -.09, .09, 0, .028, 0, .12, W, round=.004), bx("hollow", -.079, .079, -.02, .016, .011, .109, W2, mode="sub")])
    lining = on_lid("lining", [bx("cloth", -.080, .080, .013, .019, .010, .110, V)])
    mirror = on_lid("mirror", [grp("glass", [cyl("g", [0, .012, .065], .026, .004, "#cfdce4")])])
    rim = on_lid("mirror_rim", [grp("r", [cyl("o", [0, .0125, .065], .0305, .005, GO), cyl("i", [0, .0125, .065], .0255, .03, GO, mode="sub")])])
    gold = [bx("keyplate", -.022, .022, .052, .064, .058, .0625, GO, round=.002), cyl("keyhole", [0, .058, .0625], .0035, .003, "#4a3418", axis="z"),
            cyl("hinge", [.055, .083, -.0615], .0035, .024, GO, axis="x", mirror="x")]
    for s in (1, -1):
        gold += [bent(f"vine{s}", [[s*.072, .03, .0605], [s*.055, .038, .0605], [s*.045, .058, .0605], [s*.05, .068, .0605]], .0016, GO, f=.008),
                 ball(f"leaf_a{s}", [s*.063, .046, .0602], [.014, .007, .003], GO), ball(f"leaf_b{s}", [s*.038, .044, .0602], [.014, .007, .003], GO), rod(f"twig{s}", [s*.05, .044, .0605], [s*.038, .044, .0605], .0013, GO)]
    stand = [lathe("turntable", [0, 0, 0], [[.028, .054], [.029, .058], [.027, .063], [.022, .064]], "#c89a52"), cyl("column", [0, .074, 0], .005, .022, "#c89a52"),
             lathe("dais", [0, 0, 0], [[.008, .082], [.017, .085], [.018, .089], [.015, .090]], "#c89a52")]
    b = .089
    leg = [rod("leg", [.002, b, 0], [.0025, b+.036, 0], .0029, PO, round_=1), ball("slipper", [.002, b+.004, .001], [.007, .012, .008], PINK),
           bent("leg_bent", [[-.003, b+.036, 0], [-.019, b+.024, .004], [-.001, b+.019, .002]], .0028, PO, f=.004),
           lathe("torso", [0, b, 0], [[.0056, .036], [.0044, .043], [.0062, .050], [.0072, .055], [.0035, .058]], PINK),
           rod("neck", [0, b+.056, 0], [0, b+.063, 0], .0026, PO), ball("head", [0, b+.069, 0], [.0125, .0145, .0125], PO)]
    for s in (1, -1):
        leg.append(bent(f"arm{s}", [[s*.006, b+.054, 0], [s*.019, b+.062, .001], [s*.018, b+.077, .001], [s*.005, b+.087, .001]], .0024, PO, f=.008))
    tutu = [lathe("tutu", [0, b, 0], [[.007, .031], [.024, .034], [.0245, .037], [.006, .042]], PINK)]
    hair = [ball("cap", [0, b+.072, -.0016], [.0138, .012, .0128], HAIR), ball("bun", [0, b+.077, -.006], .008, HAIR)]
    return "Music box: walnut box on small feet with gilt scrolls, red velvet lining, open lid with an oval mirror, a porcelain figurine of a dancer on a turning stand", \
        [layer("Wood", "lumber", body, finish="varnished"), layer("Velvet", "velvet", velvet), layer("Wood_lid", "lumber", [lid], finish="varnished"), layer("Velvet_lid", "velvet", [lining]),
         layer("Glass_mirror", "mirror_glass", [mirror]), layer("Brass_lid", "brass", [rim]), layer("Brass", "brass", gold),
         layer("Brass_stand", "brass", stand), layer("Porcelain_dancer", "porcelain", leg+tutu+hair)], \
        {"mount": "surface", "setting": ["home"], "depicts": "dancer", "parts": {"lid": part(["Wood_lid", "Velvet_lid", "Glass_mirror", "Brass_lid"], "hinge", [0, .083, -.0615], [1, 0, 0]),
                                                                             "dancer": part(["Porcelain_dancer", "Brass_stand"], "spin", [0, .06, 0], [0, 1, 0])}}


@piece("drumsticks")
def drumsticks():
    # two 40 cm sticks, 15 mm thick, one lying across the other
    A, B = "#f7d9a4", "#efcb92"
    def stick(n, a, b, c):
        at = lambda t: [a[i]+(b[i]-a[i])*t for i in range(3)]
        pts = [[*at(t), r] for t, r in ((0, .0076), (.62, .0076), (.90, .0042), (.965, .0038))]
        return [fine(n, [spl("s", pts, c)], 10), rod(n+"_butt", a, at(.05), .0076, c, round_=.6), rod(n+"_neck", at(.94), at(.975), .0038, c),
                fine(n+"_tip", [spl("t", [[*at(.965), .0048], [*at(.98), .0064], [*at(1.0), .0045]], c)], 10)]
    one = stick("low", [-.065, .0076, .19], [.045, .0076, -.195], A)
    two = stick("high", [.04, .0076, .20], [.004, .030, -.195], B)
    return "Pair of drumsticks: 40 cm of maple, tapered shoulders and acorn tips, one lying across the other", \
        [layer("Wood", "lumber", one+two, finish="varnished")], {"mount": "surface"}


@piece("guitar_pick")
def guitar_pick():
    # plectrum 26 x 30 mm, 1.2 mm thick, lying flat with its point to the front
    C, O, Y = "#4a1f12", "#b8561c", "#e8a23a"
    # outline (x, -z), counter-clockwise from the point
    half = [(.0016, -.0147), (.0042, -.0128), (.0078, -.0080), (.0110, -.0024), (.0128, .0032), (.0130, .0078), (.0116, .0114), (.0084, .0138), (.0044, .0149), (0, .0152)]
    out = half+[(-x, y) for x, y in half[-2::-1]]
    def flat(n, kids): return grp(n, kids, rotate=[-90, 0, 0])
    body = flat("pick", [poly("blade", out, 0, .0012, C)])
    def patch(n, c, h, parts):
        return grp(n, [S("cylinder", f"d{i}", [x, h/2, -y], [2*rx, h, 2*ry], c, rotate=[0, a, 0], blend=.0009 if i else 0) for i, (x, y, rx, ry, a) in enumerate(parts)])
    orange = [[(-.0085, .0075, .0024, .0013, 30), (-.0062, .0058, .0014, .0026, 55), (-.0042, .0062, .0019, .0008, -10)],
              [(.0042, .0105, .0030, .0012, -25), (.0062, .0085, .0012, .0028, -40), (.0048, .0062, .0017, .0009, 20)],
              [(.0012, -.0012, .0012, .0034, -30), (.0028, -.0038, .0026, .0010, 10), (-.0004, .0014, .0020, .0008, 40)],
              [(-.0072, -.0022, .0012, .0022, 20), (-.0052, -.0038, .0017, .0009, -35)],
              [(.0078, .0006, .0022, .0009, 45), (.0090, .0028, .0009, .0018, 10)],
              [(-.0012, .0118, .0024, .0009, 5), (.0004, .0100, .0009, .0019, -45)]]
    marks = [patch(f"o{i}", O, .00128, q) for i, q in enumerate(orange)]
    marks += [patch("y0", Y, .00136, [(-.0072, .0066, .0012, .0007, 30), (-.0058, .0056, .0006, .0012, 40)]), patch("y1", Y, .00136, [(.0056, .0088, .0006, .0014, -35), (.0044, .0102, .0012, .0006, -20)]),
              patch("y2", Y, .00136, [(.0018, -.0022, .0006, .0016, -30), (.0028, -.0038, .0012, .0005, 10)])]
    return "Guitar pick: rounded three-cornered tortoiseshell plectrum, 30 mm", \
        [layer("Plastic", "plastic", [body]+marks, rough=.2, finish="polished")], {"mount": "surface"}


@piece("violin_bow")
def violin_bow():
    # 75 cm, lying on its side: stick behind, hair in front
    W, EB, SI, HA, LE = "#8f3f22", "#2a2224", "#c9ced3", "#efe7d2", "#3a2a26"
    y = .009
    stick = [bent("stick", [[-.362, y, -.013], [-.20, y, -.006], [.0, y, -.0035], [.20, y, -.007], [.352, y, -.015]], .0054, W, f=.1, seg=4),
             grp("tip", [poly("head", [(.342, .0205), (.356, -.017), (.3655, -.019), (.375, .002), (.368, .012)][::1], .0035, .0145, W)], rotate=[90, 0, 0], at=[0, .018, 0]) ]
    # tip head in the xz plane: from the stick down to the hair
    stick[1] = grp("tip", [poly("head", [(.344, -.019), (.366, -.021), (.374, -.006), (.362, .017), (.349, .017)], .0035, .0145, W)], rotate=[90, 0, 0], at=[0, .018, 0])
    hair = [bx("hair", -.318, .356, y-.0042, y+.0042, .008, .014, HA, round=.0015)]
    frog = [bx("frog", -.345, -.292, .001, .017, -.006, .0165, EB, round=.003), bx("throat", -.352, -.30, .0015, .0165, -.012, .002, EB, round=.002),
            ball("eye", [-.318, .0168, .004], [.011, .004, .011], "#e9e4da")]
    silver = [bx("ferrule", -.296, -.283, .0005, .0178, .0055, .0175, SI, round=.002), cyl("button", [-.368, y, -.013], .0068, .022, SI, axis="x", round=.25),
              cyl("band", [-.357, y, -.013], .0076, .004, EB, axis="x"), rod("winding", [-.278, y, -.0112], [-.222, y, -.0085], .0061, SI)]
    grip = [rod("grip", [-.222, y, -.0085], [-.175, y, -.0067], .0065, LE, round_=.5)]
    turn = lambda v: [grp("bow", v, rotate=[0, 90, 0])]
    return "Violin bow 75 cm: curved pernambuco stick with pointed head, flat hank of horsehair, ebony frog, silver winding, screw button and leather grip", \
        [layer("Wood", "lumber", turn(stick), finish="varnished"), layer("Hair", "hair", turn(hair)), layer("Wood_frog", "lumber", turn(frog), finish="polished"), layer("Silver", "silver", turn(silver)), layer("Leather", "leather", turn(grip))], {"mount": "surface"}


run(__file__)
