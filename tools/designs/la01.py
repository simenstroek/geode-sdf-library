"""LA01 Latin American: metate, Puuc frieze, macuahuitl, jaguar tripod pot, aryballos, censer, double-spout bottle, bird ocarina.
Usage: python tools/designs/la01.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import Field, view, drape, frame, spl, R

CLAY, CLAY_D, CLAY_IN = "#a95f3c", "#7d4329", "#6e3a26"
CREAM, TAN, RED, ORANGE, INK = "#e2cfa2", "#c49459", "#93382a", "#c96f2c", "#35251f"


def tags(is_, aka, layers, mount="ground", **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}


# ---- surfaces of revolution and paint on them
def curve(ctrl, n=20):
    """Smooth (r, y) profile through control points, y increasing."""
    p = np.array(ctrl, float); y = p[:, 1]; r = p[:, 0]
    m = np.zeros(len(p))
    for i in range(len(p)):
        a, b = max(i-1, 0), min(i+1, len(p)-1); m[i] = (r[b]-r[a])/(y[b]-y[a])
    def f(t):
        i = min(max(int(np.searchsorted(y, t))-1, 0), len(p)-2); h = y[i+1]-y[i]; s = min(max((t-y[i])/h, 0), 1)
        return float((2*s**3-3*s*s+1)*r[i]+(s**3-2*s*s+s)*h*m[i]+(-2*s**3+3*s*s)*r[i+1]+(s**3-s*s)*h*m[i+1])
    return f
def prof(f, y0, y1, e=0, n=20):
    # cosine spacing: more points at both ends, where bellies turn fastest
    return [[round(f(y)+e, 4), round(float(y), 4)] for y in [y0+(y1-y0)*(.5*(1-math.cos(math.pi*i/(n-1)))*.5+.5*i/(n-1)) for i in range(n)]]
def band(n, f, y0, y1, c, e=.002):
    return lathe(n, [0, 0, 0], prof(f, y0, y1, e, max(3, min(14, int((y1-y0)/.012)+2))), c)
def painted(n, f, y0, y1, c, patches, e=.0035):
    """One colour: all patches in one group, clipped once to the inflated body."""
    clip = band("clip", f, y0, y1, c, e); clip["mode"] = "intersect"
    return grp(n, patches+[clip])
def around(n, count, y, kids, start=0):
    """Copies of `kids` (placed at [x, dy, radius]) at `count` azimuths."""
    return grp(n, [grp("face", kids, rotate=[0, start, 0])] if start else kids, at=[0, y, 0], repeat=rad(count, 0))
def bar(n, p, q, w, z, c, d=.08, **k):
    """A flat stroke from p to q in the x-y plane, rounded ends, extruded d through z."""
    dx, dy = q[0]-p[0], q[1]-p[1]; a = math.degrees(math.atan2(dy, dx))
    return box(n, R([(p[0]+q[0])/2, (p[1]+q[1])/2, z]), R([math.hypot(dx, dy)+w, w, d]), c, rotate=[0, 0, round(a, 2)], **k)
def strokes(n, pts, w, z, c, d=.08): return [bar(f"{n}{i}", a, b, w, z, c, d) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
def loop(n, at, ro, ri, t, c, **k):
    """Loop handle: a round-sectioned ring in the x-y plane, as a spline."""
    rm, r = (ro+ri)/2, (ro-ri)/2
    pts = [(at[0]+rm*math.cos(a), at[1]+rm*math.sin(a), at[2], r) for a in [math.radians(v) for v in range(-150, 151, 30)]]
    return spl(n, pts, c, 0, **k)


# ---------------------------------------------------------------- metate
def metate():
    C, D, M = "#77746d", "#57554f", "#8d897f"
    Rc, t = .70, .090
    top = lambda x: .245-math.sqrt(Rc*Rc-x*x)+Rc       # upper face, ends raised
    yc = .245+Rc
    slab = grp("slab", [cyl("under", [0, yc, 0], Rc+t, .6, C, axis="z"), cyl("over", [0, yc, 0], Rc, .8, M, axis="z", mode="sub"),
                        box("outline", [0, .3, 0], [.54, .5, .34], C, round=.12, mode="intersect")], blend=0)
    legs = []
    for n, x, z in (("leg_front", .165, .095), ("leg_back", -.165, .0)):
        pts = [[.033, -.03], [.038, .02], [.049, .08], [.058, .13], [.062, top(x)-t+.045]]
        if n == "leg_front":
            legs.append(lathe("leg_pair", [x, 0, 0], pts, C, mirror="z"))
            legs[-1]["at"] = [x, 0, z]
        else: legs.append(lathe(n, [x, 0, z], pts, C))
    flat = box("floor", [0, -.1, 0], [1, .2, 1], D, mode="sub")
    body = grp("body", [slab]+legs+[flat], blend=0)
    body["children"] = [slab]+[dict(l, blend=.018) for l in legs]+[flat]
    # the mano lies slantwise across the middle, a thick tapered roller
    mp = [(-.050, -.175, .034), (-.030, -.10, .048), (0, 0, .055), (.028, .10, .048), (.048, .175, .034)]
    mano = spl("mano", [(x-.02, top(x-.02)+r*.93, z, r) for x, z, r in mp], "#86827a", 0)
    return ("Mass: a saddle-curved slab (shell between two cylinders, rounded plan) on three tapered legs, two at one end and one at the other, blended into the slab as one carved basalt block. "
            "Added: the mano, a thick tapered roller lying slantwise across the hollow, its own loose layer. Legs cut flat on the floor.",
            tags("metate", ["grinding stone", "quern", "millstone", "mano and metate", "corn grinder"],
                 {"Stone": {"material": "basalt", "finish": ["carved"]}, "Stone_mano": {"material": "basalt"}}, setting=["kitchen", "home"],
                 parts={"mano": {"layers": ["Stone_mano"], "joint": "loose"}}),
            [L("Stone", [body], .92), L("Stone_mano", [mano], .85)])


# ---------------------------------------------------------------- Puuc stepped-fret cornice
def frieze_puuc():
    C, D, H = "#a9a290", "#716b5d", "#bbb4a0"
    W = 1.44
    core = [box("back", [0, .43, -.1], [W-.04, .86, .2], C),
            box("frieze_field", [0, .585, .02], [W-.06, .27, .2], "#958e7d"),
            box("shadow", [0, .195, .006], [W-.08, .30, .02], "#5f5a4e", mode="sub")]
    # four stepped corbels: three slabs each, reaching further out as they rise
    tooth = [box("tooth_low", [-.02, .045, .035], [.20, .075, .11], C, round=.05),
             box("tooth_mid", [-.02, .165, .065], [.22, .08, .17], H, round=.05),
             box("tooth_top", [-.02, .300, .09], [.24, .09, .22], H, round=.05),
             box("tooth_web", [.062, .175, .03], [.076, .35, .12], C, round=.05)]
    teeth = grp("teeth", tooth, at=[.01, 0, 0], repeat=lin(4, sx=.355))
    ledge = [box("ledge", [0, .39, .06], [W, .09, .32], H, round=.04),
             box("fillet_low", [0, .452, .11], [W-.04, .04, .1], C),
             box("fillet_top", [0, .715, .11], [W-.04, .04, .1], C),
             box("cap", [0, .80, .055], [W+.02, .14, .34], H, round=.04)]
    # stepped frets: square spirals, mirrored two by two
    w = .030
    def fret(n, x, flip):
        P = [(-.115, -.095), (-.115, .095), (.115, .095), (.115, -.095), (-.045, -.095), (-.045, .030), (.040, .030), (.040, -.035)]
        return grp(n, [box(f"s{i}", [(a[0]+b[0])/2*flip, (a[1]+b[1])/2, 0], [abs(b[0]-a[0])+w, abs(b[1]-a[1])+w, .06], H) for i, (a, b) in enumerate(zip(P, P[1:]))], at=[x, .584, .135])
    frets = [fret(f"fret{i}", -.516+.344*i, 1 if i % 2 == 0 else -1) for i in range(4)]
    posts = box("divider", [0, .584, .125], [.03, .23, .05], C, repeat=lin(5, sx=.344))
    seams = [box("cap_joint", [0, .80, .055], [.008, .2, .42], D, mode="seam", blend=.009, repeat=lin(4, sx=.33)),
             box("ledge_joint", [.09, .39, .06], [.008, .11, .40], D, mode="seam", blend=.008, repeat=lin(4, sx=.36)),
             box("back_course", [0, .24, -.2], [1.7, .008, .06], D, mode="seam", blend=.008, repeat=lin(1, 3, 1, 0, .22, 0))]
    chips = [box("chip_cap", [.735, .87, .23], [.09, .09, .09], D, mode="sub", rotate=[45, 35, 20]),
             box("chip_ledge", [-.72, .345, .22], [.07, .07, .07], D, mode="sub", rotate=[30, 45, 15]),
             box("chip_top", [-.45, .875, .23], [.06, .06, .06], D, mode="sub", rotate=[45, 20, 45])]
    return ("Mass: a wall block, flat back. Added: four corbel teeth of three stepped slabs (one repeated group), a projecting ledge, two fillets and a deep cap; a frieze of four square-spiral frets in raised relief, turned two and two, with dividers. "
            "Seam: block joints on cap, ledge and back courses. Cut: a few chipped corners. Tiles side to side.",
            tags("cornice", ["frieze", "stepped fret", "maya wall", "temple block", "puuc frieze", "molding"],
                 {"Stone": {"material": "limestone", "finish": ["carved"], "condition": ["weathered"]}}, mount="wall", setting=["ruins", "palace"]),
            [L("Stone", [grp("block", core+[teeth]+ledge+frets+[posts]+seams+chips)], .88)])


# ---------------------------------------------------------------- macuahuitl
def macuahuitl():
    W, WD, CD, O, OH = "#8a5332", "#3f2619", "#b08a58", "#4a5466", "#6d788a"
    y0, y1 = .31, 1.02
    paddle = grp("paddle", [box("board", [0, (y0+y1)/2, 0], [.170, y1-y0, .056], W, round=.12),
                            box("panel", [0, .675, .036], [.096, .60, .044], WD, mode="sub", mirror="z"),
                            box("tip_split", [0, 1.02, 0], [.010, .05, .1], WD, mode="sub")])
    carve = grp("carving", [box("diamond", [0, 0, .019], [.048, .048, .010], "#b98a5a", rotate=[0, 0, 45], mirror="z"),
                            box("eye", [0, 0, .022], [.014, .014, .012], WD, rotate=[0, 0, 45], mirror="z", mode="sub")], at=[0, .675, 0], repeat=lin(1, 6, 1, 0, .098, 0))
    ties = box("zig", [0, .675, .018], [.100, .010, .008], W, mirror="z", repeat=lin(1, 7, 1, 0, .098, 0))
    neck = [lathe("shoulder", [0, 0, 0], [[.035, .25], [.038, .29], [.060, .325], [.064, .345]], W),
            cyl("grip", [0, .19, 0], .033, .20, W),
            grp("pommel", [cyl("disc", [0, .060, 0], .065, .046, W, axis="z", round=.45), cyl("hole", [0, .060, 0], .030, .2, WD, axis="z", mode="sub", blend=.008)]),
            cyl("pommel_collar", [0, .12, 0], .037, .025, W, round=.3)]
    wrap = [cyl("turn", [0, .20, 0], .041, .0165, CD, round=.9, repeat=lin(1, 8, 1, 0, .0178, 0))]
    blade = box("blade", [0, 0, 0], [.080, .082, .024], O, rotate=[0, 0, -90], cone=.55, round=.08)
    blades = grp("blades", [grp("edge", [blade, box("ridge", [-.005, 0, .009], [.044, .050, .010], OH, rotate=[0, 0, 0], mirror="z", round=.2)], at=[.114, 0, 0], repeat=lin(1, 7, 1, 0, .096, 0))], at=[0, .672, 0], mirror="x")
    return ("Mass: a flat hardwood paddle on a round grip with a ring pommel. Cut: long sunk panel on both faces, tip notch, pommel eye. Added: a row of carved diamonds in the panel, cord wrap (one repeated ring), seven tapered obsidian blades set in each edge (one repeated, mirrored in x). Stands upright.",
            tags("macuahuitl", ["obsidian sword", "aztec sword", "obsidian club", "war club", "aztec weapon"],
                 {"Wood": {"material": "wood", "finish": ["carved"]}, "Rope": {"material": "rope"}, "Stone": {"material": "stone", "finish": ["polished"]}}, mount="held", setting=["battlefield"]),
            [L("Wood", [paddle, carve, ties]+neck, .65), L("Rope", wrap, .9), L("Stone", [blades], .2)])


# ---------------------------------------------------------------- painted tripod pot with jaguar
def pot_jaguar_tripod():
    f = curve([(.060, .062), (.112, .082), (.138, .120), (.146, .160), (.136, .205), (.114, .240), (.108, .262), (.116, .300), (.134, .335)])
    body = lathe("body", [0, 0, 0], prof(f, .062, .335, 0, 22), CLAY)
    lip = grp("lip", [cyl("o", [0, .335, 0], .138, .018, CLAY, round=.9), cyl("i", [0, .335, 0], .116, .1, CLAY_IN, mode="sub")])
    inner = lathe("inside", [0, 0, 0], [[.04, .10], [.10, .12], [.124, .16], [.100, .235], [.094, .265], [.108, .31], [.118, .345], [.122, .37]], CLAY_IN, mode="sub")
    ground = [band("cream", f, .098, .236, CREAM, .0015), band("neck", f, .256, .310, CREAM, .0015)]
    lines = [band(f"line{i}", f, y, y+.007, c, .0028) for i, (y, c) in enumerate([(.095, RED), (.108, INK), (.229, INK), (.239, RED), (.252, INK), (.310, RED), (.319, INK)])]
    # neck: red pyramids between cream squares with an ink core
    tri = painted("neck_triangles", f, .259, .308, RED, [around("t", 8, 0, [box("tri", [0, .286, .13], [.070, .052, .1], RED, cone=.96, rotate=[0, 0, 180])])])
    sq = painted("neck_squares", f, .262, .306, INK, [around("s", 8, 0, [box("o", [0, .284, .13], [.034, .030, .1], INK), box("i", [0, .284, .13], [.020, .016, .3], CREAM, mode="sub")], start=22.5)], e=.004)
    # the jaguar: flat shapes in x-y, projected onto the belly front and back
    Z = .12
    def disc(n, x, y, r, c=ORANGE): return cyl(n, [x, y, Z], r, .12, c, axis="z")
    cat = [bar("trunk", (-.035, .167), (.040, .166), .046, Z, ORANGE, .12, round=.95), disc("hip", .045, .170, .027), disc("shoulder", -.035, .170, .026),
           bar("neck", (-.040, .175), (-.062, .192), .030, Z, ORANGE, .12, round=.9),
           disc("head", -.069, .196, .025), bar("muzzle", (-.078, .190), (-.094, .188), .022, Z, ORANGE, .12, round=.9),
           bar("ear", (-.066, .214), (-.060, .226), .015, Z, ORANGE, .12, round=.8), bar("ear2", (-.084, .212), (-.086, .223), .012, Z, ORANGE, .12, round=.8)]
    for n, pts in (("fl", [(-.040, .160), (-.063, .132), (-.076, .120)]), ("fl2", [(-.022, .156), (-.026, .122), (-.040, .119)]),
                   ("bl", [(.038, .158), (.022, .132), (.026, .119), (.014, .118)]), ("bl2", [(.052, .160), (.068, .138), (.062, .119), (.050, .119)]),
                   ("tail", [(.060, .178), (.080, .190), (.084, .208), (.074, .220), (.062, .215), (.064, .204)])):
        cat += strokes(n, pts, .0145, Z, ORANGE, .12)
    spots = [disc(f"spot{i}", x, y, r, INK) for i, (x, y, r) in enumerate([(-.026, .174, .007), (-.004, .158, .0065), (.012, .177, .0075), (.034, .160, .006), (.048, .177, .0065), (.027, .174, .004), (-.038, .160, .004), (-.074, .200, .0055), (.000, .172, .004)])]
    knot = [bar("k1", (-.010, .215), (.012, .206), .009, Z, INK, .12, round=.9), bar("k2", (-.010, .204), (.012, .217), .009, Z, INK, .12, round=.9)]
    front = lambda n, c, kids, e: grp(n, [painted("front", f, .112, .232, c, kids, e)], mirror="z")
    side = painted("side_marks", f, .112, .228, RED, [grp("pair", [box("dot", [0, 0, .14], [.022, .022, .1], RED, rotate=[0, 0, 45]), box("dot_core", [0, 0, .14], [.008, .008, .3], CREAM, mode="sub")], at=[0, .17, 0], repeat=lin(1, 3, 1, 0, .036, 0), rotate=[0, 58, 0]),
                                                      grp("pair2", [box("dot", [0, 0, .14], [.022, .022, .1], RED, rotate=[0, 0, 45]), box("dot_core", [0, 0, .14], [.008, .008, .3], CREAM, mode="sub")], at=[0, .17, 0], repeat=lin(1, 3, 1, 0, .036, 0), rotate=[0, -58, 0])])
    sides = grp("sides", [side], mirror="z")
    paint = ground+lines+[tri, sq, front("jaguar", ORANGE, cat, .0036), front("jaguar_spots", INK, spots+knot, .0046), sides]
    # feet: three paw legs, turned outward
    def foot(a):
        return grp(f"foot{a}", [spl("leg", [(0, .115, .072, .040), (0, .070, .096, .032), (0, .030, .106, .025)], CLAY, 0),
                                ball("paw", [0, .022, .117], [.062, .046, .072], CLAY, blend=.012),
                                box("toe_cut", [0, .022, .155], [.005, .06, .045], CLAY_D, mode="sub", repeat=lin(3, sx=.016)),
                                box("ankle_line", [0, .050, .10], [.2, .006, .2], CLAY_D, mode="seam", blend=.006),
                                box("sole", [0, -.05, .10], [.2, .1, .2], CLAY_D, mode="sub")], rotate=[0, a, 0])
    handles = [spl("handle", [(.118, .232, 0, .017), (.158, .240, 0, .016), (.180, .212, 0, .015), (.170, .178, 0, .015), (.134, .165, 0, .017)], CLAY, 0, mirror="x")]
    shapes = [body]+paint+[inner, lip]+handles+[foot(a) for a in (50, -50, 180)]
    return ("Mass: a bellied, flaring pot as one smooth lathe, hollowed. Added: rolled lip, two loop handles, three paw feet with cut toes. Paint as thin raised colour: cream bands, red and black rules, a neck frieze of triangles and squares (repeated), "
            "a spotted jaguar with curled tail on front and back, diamond columns by the handles.",
            tags("pot", ["painted pot", "tripod vessel", "jaguar pot", "maya pottery", "cauldron", "clay pot"],
                 {"Terracotta": {"material": "terracotta", "finish": ["painted", "glazed"]}}, mount="surface", setting=["home", "palace"]),
            [L("Terracotta", shapes, .38)])


# ---------------------------------------------------------------- aryballos
def jar_aryballos():
    BR, TN = "#7a3826", "#b47a48"
    f = curve([(.058, 0), (.100, .022), (.145, .075), (.170, .150), (.166, .210), (.143, .265), (.100, .312), (.066, .345), (.057, .385), (.059, .430), (.072, .465), (.102, .500)])
    body = lathe("body", [0, 0, 0], prof(f, 0, .500, 0, 22), TN)
    lip = grp("lip", [cyl("o", [0, .500, 0], .106, .017, BR, round=.9), cyl("i", [0, .500, 0], .086, .1, CLAY_IN, mode="sub")])
    inner = lathe("inside", [0, 0, 0], [[.030, .36], [.044, .40], [.046, .43], [.062, .465], [.086, .50], [.094, .53]], CLAY_IN, mode="sub")
    bands = [band("shoulder", f, .266, .345, BR, .0018), band("throat", f, .430, .500, BR, .0018), band("neck_field", f, .352, .430, CREAM, .0018), band("belly_field", f, .100, .264, CREAM, .0015)]
    lines = [band(f"line{i}", f, y, y+h, c, .003) for i, (y, h, c) in enumerate([(.070, .007, BR), (.086, .010, INK), (.101, .007, RED), (.248, .007, RED), (.263, .010, INK), (.290, .006, CREAM), (.305, .006, CREAM),
                                                                                  (.352, .006, INK), (.368, .005, RED), (.405, .005, RED), (.421, .006, INK)])]
    nsq = painted("neck_marks", f, .377, .401, INK, [around("m", 10, 0, [box("d", [0, .389, .06], [.018, .018, .08], INK, rotate=[0, 0, 45])])], e=.004)
    # front and back: nested chevrons meeting in a great X
    ym = .175
    def vee(n, off, w, c):
        k = []
        for i, (a, b) in enumerate([((-.075, ym+.085), (0, ym+.005)), ((0, ym+.005), (.075, ym+.085)), ((-.075, ym-.085), (0, ym-.005)), ((0, ym-.005), (.075, ym-.085))]):
            s = 1 if i < 2 else -1
            k.append(bar(f"{n}{i}", (a[0], a[1]+s*off), (b[0], b[1]+s*off), w, .14, c, .12))
        return k
    def panel(n, c, kids, e):
        clip = box("panel_clip", [0, ym, .14], [.130, .146, .2], c, mode="intersect")
        return grp(n, [painted("front", f, .108, .248, c, [grp("p", kids+[clip])], e)], mirror="z")
    red = panel("x_red", RED, vee("a", 0, .022, RED)+vee("b", .058, .018, RED)+[bar("side", (.072, .09), (.072, .26), .014, .14, RED, .12), bar("side2", (-.072, .09), (-.072, .26), .014, .14, RED, .12)], .0038)
    ink = panel("x_ink", INK, vee("c", .029, .009, INK)+vee("d", -.026, .008, INK), .0048)
    # side columns: stacked diamonds between upright rules
    col = lambda c, kids, e, n: painted(n, f, .110, .246, c, [around("c", 2, 0, kids, start=a) for a in (58, -58)], e)
    dia = col(BR, [box("d", [0, .175, .15], [.032, .032, .1], BR, rotate=[0, 0, 45], repeat=lin(1, 3, 1, 0, .050, 0))], .0042, "diamonds")
    dia = painted("diamonds", f, .110, .246, BR, [grp(f"col{a}", [grp("d", [box("d", [0, 0, .15], [.034, .034, .1], BR, rotate=[0, 0, 45]), box("core", [0, 0, .15], [.013, .013, .3], CREAM, rotate=[0, 0, 45], mode="sub")], repeat=lin(1, 3, 1, 0, .049, 0))],
                                                         at=[0, .175, 0], rotate=[0, a, 0]) for a in (52, -52, 128, -128)], e=.0042)
    rules = painted("rules", f, .103, .248, INK, [grp(f"col{a}", [box("r", [0, .175, .15], [.008, .16, .1], INK, mirror="x")], rotate=[0, a, 0]) for a in (0,)]
                    +[grp(f"rule{a}", [box("r", [0, .175, .15], [.009, .16, .1], INK)], rotate=[0, a, 0]) for a in (33, -33, 71, -71, 109, -109, 147, -147)], e=.0035)
    handles = [spl("handle", [(.155, .190, 0, .016), (.200, .188, 0, .015), (.216, .158, 0, .015), (.200, .128, 0, .015), (.150, .122, 0, .016)], BR, 0, mirror="x")]
    lug = [ball("lug", [0, .292, f(.292)+.002], [.044, .034, .034], BR, blend=.006), ball("lug_eye", [.010, .298, f(.292)+.018], [.010, .010, .008], INK, mirror="x")]
    shapes = [body]+bands+lines+[nsq, red, ink, dia, rules, inner, lip]+handles+lug
    return ("Mass: the Inca jar as one smooth lathe: small foot, full belly, long waisted neck with flaring mouth, hollow. Added: two low loop handles, the knob on the shoulder, a rolled lip. Paint as thin raised colour: banded shoulder and neck, "
            "nested chevrons forming a great X front and back, columns of diamonds.",
            tags("jar", ["aryballos", "inca pottery", "water jar", "chicha jar", "amphora", "painted vase"],
                 {"Terracotta": {"material": "terracotta", "finish": ["painted", "polished"]}}, mount="ground", setting=["home", "palace"]),
            [L("Terracotta", shapes, .34)])


# ---------------------------------------------------------------- censer
def censer():
    C, D, H = "#b4694a", "#6a3727", "#c67c58"
    cup = curve([(.075, .165), (.125, .185), (.155, .225), (.162, .270), (.155, .320), (.158, .370), (.172, .425)])
    foot = [[.135, 0], [.137, .022], [.114, .040], [.098, .085], [.091, .130], [.095, .170], [.105, .188]]
    shell = [lathe("foot", [0, 0, 0], foot, C), lathe("cup", [0, 0, 0], prof(cup, .165, .425, 0, 20), C),
             cyl("rim", [0, .428, 0], .183, .030, H, round=.8),
             cyl("ridge_up", [0, .378, 0], .167, .014, H, round=.8), cyl("ridge_low", [0, .236, 0], .166, .016, H, round=.8), cyl("knee", [0, .175, 0], .117, .016, H, round=.7)]
    beads = around("beads", 22, 0, [ball("bead", [0, .400, .166], [.024, .018, .022], H)])
    scallop = around("scallops", 16, 0, [box("tab", [0, .217, .152], [.030, .022, .020], H, round=.6)])
    cuts = [lathe("bowl", [0, 0, 0], [[.055, .275], [.115, .295], [.134, .34], [.140, .40], [.152, .45]], D, mode="sub"),
            lathe("cavity", [0, 0, 0], [[.100, -.02], [.076, .05], [.066, .12], [.060, .155]], D, mode="sub"),
            grp("vent", [box("sill", [0, .055, .12], [.092, .05, .14], D), cyl("arch", [0, .078, .12], .046, .14, D, axis="z"), cyl("peak", [0, .115, .12], .019, .14, D, axis="z")], mode="sub", blend=.004)]
    # the face on the front of the cup
    z = .160
    face = [ball("face_field", [0, .300, z-.012], [.150, .130, .052], C, blend=.012),
            grp("eye", [cyl("ring", [0, 0, 0], .034, .034, H, axis="z", round=.4), cyl("hollow", [0, 0, .02], .022, .03, D, axis="z", mode="sub"), ball("ball", [0, 0, .006], [.030, .030, .026], H)], at=[.040, .318, z+.012], mirror="x"),
            spl("brow", [(.006, .338, z+.026, .010), (.034, .362, z+.026, .012), (.068, .352, z+.014, .011), (.082, .322, z+.004, .008), (.072, .308, z+.006, .006)], H, .004, mirror="x"),
            spl("nose", [(0, .340, z+.018, .010), (0, .312, z+.032, .014), (0, .292, z+.042, .020)], H, .006),
            ball("nostril", [.018, .287, z+.036], [.026, .024, .028], H, blend=.004, mirror="x"),
            ball("mouth_mound", [0, .248, z+.006], [.096, .062, .050], H, blend=.008),
            box("mouth", [0, .252, z+.036], [.064, .020, .04], D, round=.7, mode="sub"),
            box("teeth", [0, .258, z+.016], [.012, .012, .014], "#d9b38c", repeat=lin(3, sx=.017)),
            spl("tongue", [(0, .246, z+.022, .012), (0, .228, z+.034, .015), (0, .210, z+.026, .010)], H, .004),
            spl("plume_mid", [(0, .352, z+.020, .011), (0, .390, z+.030, .016), (0, .438, z+.030, .008)], H, .003),
            spl("plume_side", [(.010, .354, z+.020, .010), (.032, .385, z+.028, .012), (.052, .410, z+.028, .007)], H, .003, mirror="x"),
            spl("plume_low", [(.024, .358, z+.016, .008), (.052, .372, z+.022, .009), (.078, .378, z+.018, .006)], H, .003, mirror="x"),
            grp("earspool", [cyl("o", [0, 0, 0], .022, .030, H, axis="z", round=.3), cyl("i", [0, 0, .02], .010, .03, D, axis="z", mode="sub")], at=[.090, .280, .146], rotate=[0, 30, 0], mirror="x")]
    # hooked scrolls on the flanks of the front
    hook = [(.0, .262), (.004, .318), (-.004, .340), (-.026, .342), (-.034, .324), (-.022, .310)]
    scroll = lambda a: grp(f"scroll{a}", [spl("hook", [(x, y, .164, .011-.0006*i) for i, (x, y) in enumerate(hook)], H, 0),
                                          spl("foot_curl", [(.0, .262, .164, .011), (.018, .252, .162, .009), (.032, .264, .160, .007)], H, 0)], rotate=[0, a, 0])
    scroll_r = scroll(48); pair = grp("scrolls", [scroll_r], mirror="x")
    back = [around("back_marks", 3, 0, [cyl("disc", [0, .305, .156], .030, .020, H, axis="z", round=.3), cyl("dimple", [0, .305, .172], .012, .03, D, axis="z", mode="sub")], start=180)]
    back = [grp(f"back_disc{a}", [cyl("disc", [0, .305, .157], .030, .022, H, axis="z", round=.3), cyl("dimple", [0, .305, .174], .013, .03, D, axis="z", mode="sub")], rotate=[0, a, 0]) for a in (135, 180, 225)]
    # side handles: an S of clay with curled ends
    handle = [spl("loop", [(.150, .385, 0, .020), (.200, .392, 0, .019), (.222, .345, 0, .019), (.214, .292, 0, .018), (.185, .258, 0, .017), (.148, .255, 0, .019)], C, .004, mirror="x"),
              spl("curl_top", [(.200, .390, 0, .018), (.204, .430, 0, .015), (.228, .440, 0, .013), (.240, .420, 0, .010)], H, .004, mirror="x"),
              spl("curl_low", [(.206, .280, 0, .016), (.232, .262, 0, .013), (.232, .235, 0, .011), (.212, .230, 0, .009)], H, .004, mirror="x"),
              ball("knob", [.234, .345, 0], [.030, .040, .036], H, mirror="x")]
    base = box("floor", [0, -.05, 0], [1, .1, 1], D, mode="sub")
    shapes = shell+[beads, scallop]+cuts+face+[pair]+back+handle+[base]
    return ("Mass: a deep cup on a flaring pedestal, turned as one clay piece. Cut: bowl, hollow foot, arched draught hole. Added: rolled rim, ridges, a row of beads and tabs (repeated), a god mask with goggle eyes, curled brows, fanged mouth and feather crest, "
            "hooked scrolls, discs behind, two curled handles. Unlit, smoke socket at the mouth.",
            tags("censer", ["incense burner", "brazier", "offering burner", "maya incensario", "aztec burner"],
                 {"Terracotta": {"material": "terracotta"}}, setting=["shrine", "ruins"], sockets={"smoke": {"for": "smoke", "at": [0, .43, 0], "size": .26}}),
            [L("Terracotta", shapes, .72)])


# ---------------------------------------------------------------- double-spout bridge bottle
def vessel_double_spout():
    f = curve([(.050, 0), (.090, .014), (.116, .045), (.126, .082), (.120, .118), (.098, .150), (.064, .170), (.026, .180)])
    body = lathe("body", [0, 0, 0], prof(f, 0, .180, 0, 22), CLAY)
    base_field = band("shoulder", f, .128, .162, CREAM, .0015)
    bands = [band("frieze", f, .060, .120, CREAM, .0015), base_field]
    lines = [band(f"line{i}", f, y, y+.0055, c, .003) for i, (y, c) in enumerate([(.047, CREAM), (.060, RED), (.1145, RED), (.128, RED)])]
    n = 9
    sq = painted("squares", f, .069, .111, RED, [around("q", n, 0, [box("sq", [0, .090, .12], [.050, .040, .08], RED), box("o", [.003, .090, .12], [.030, .024, .3], CREAM, mode="sub"),
                                                                     box("core", [.001, .087, .12], [.016, .012, .08], RED), box("tail", [-.009, .096, .12], [.014, .008, .08], RED)])], e=.0035)
    ticks = painted("ticks", f, .068, .112, INK, [around("t", n, 0, [box("bar", [0, .090, .12], [.007, .044, .08], INK)], start=180/n)], e=.0035)
    marks = painted("shoulder_marks", f, .135, .157, RED, [around("m", 12, 0, [cyl("ring", [0, .146, .095], .0125, .08, RED, axis="z"), cyl("eye", [0, .146, .095], .0065, .3, CREAM, axis="z", mode="sub"), cyl("dot", [0, .146, .095], .0028, .08, RED, axis="z")])], e=.0035)
    # two spouts leaning apart, joined by an arched strap
    a = 11
    def lean(n_, kids): return grp(n_, kids, at=[.052, .155, 0], rotate=[0, 0, -a], mirror="x")
    spouts = lean("spouts", [lathe("tube", [0, 0, 0], [[.040, -.01], [.031, .02], [.025, .055], [.023, .10], [.025, .138], [.029, .150]], CLAY, blend=0)])
    bore = lean("bores", [cyl("bore", [0, .13, 0], .0165, .09, CLAY_IN)]); bore["mode"] = "sub"
    bridge = spl("bridge", [(-.062, .222, 0, .0145), (-.047, .250, 0, .0145), (-.022, .267, 0, .0145), (0, .272, 0, .0145), (.022, .267, 0, .0145), (.047, .250, 0, .0145), (.062, .222, 0, .0145)], CLAY, 0)
    shapes = [body]+bands+lines+[sq, ticks, marks, spouts, bridge, bore]
    return ("Mass: a squat round bottle as one smooth lathe. Added: two tapered spouts leaning apart and an arched bridge handle between them. Cut: the spout bores. Paint as thin raised colour: cream bands, red rules, a belly frieze of nine stepped square spirals with black dividers, small signs on the shoulder.",
            tags("bottle", ["stirrup vessel", "double spout jar", "whistling vessel", "nazca pottery", "water bottle", "clay jug"],
                 {"Terracotta": {"material": "terracotta", "finish": ["painted", "polished"], "hollow": True}}, mount="surface", setting=["home", "shrine"]),
            [L("Terracotta", shapes, .3)])


# ---------------------------------------------------------------- bird ocarina (2x)
def ocarina_bird():
    C, D, K = "#bd7048", "#5a2d1e", "#231815"
    mass = [ball("belly", [.0, .072, 0], [.200, .156, .150], C),
            ball("breast", [.045, .082, 0], [.135, .150, .130], C, blend=.03),
            spl("neck", [(.045, .095, 0, .057), (.072, .140, 0, .046), (.080, .172, 0, .042)], C, .025),
            ball("head", [.084, .185, 0], [.102, .094, .090], C, blend=.012),
            spl("tail", [(-.050, .074, 0, .056), (-.105, .083, 0, .037), (-.150, .098, 0, .024), (-.172, .104, 0, .024)], C, .022)]
    F = Field(mass)
    mouthpiece = [cyl("lip", [-.168, .103, 0], .0265, .018, C, rotate=[0, 0, 70], round=.5)]
    beak = [spl("beak_top", [(.120, .188, 0, .027), (.153, .180, 0, .017), (.180, .169, 0, .010)], "#c98352", .003),
            spl("beak_low", [(.118, .167, 0, .018), (.155, .164, 0, .010)], "#c98352", .003),
            box("beak_split", [.162, .170, 0], [.085, .0055, .08], D, rotate=[0, 0, -12], mode="sub")]
    foot = box("floor", [0, -.05, 0], [1, .1, 1], C, mode="sub")
    cuts = [box("windway", [-.180, .108, 0], [.036, .008, .022], K, rotate=[0, 0, -20], mode="sub")]
    front = view([0, 0, 0])
    holes = []
    for i, (x, y, r) in enumerate([(.022, .072, .0165), (-.022, .100, .0090), (-.052, .098, .0085), (-.080, .100, .0080), (-.025, .058, .0105), (-.062, .064, .0095), (-.094, .080, .0075)]):
        p, nn = F.hit(*front(x, y))
        for s in (1, -1):
            q = p*np.array([1, 1, s]); m = nn*np.array([1, 1, s])
            holes.append(grp(f"hole{i}_{s}", [cyl("bore", [0, 0, -.008], r, .044, K, axis="z")], at=R(q), rotate=frame(m, [0, 1, 0]), mode="sub", blend=.0025))
    eyes = []
    p, nn = F.hit(*view([0, 0, 0], 10)(.100, .197))
    for s in (1, -1):
        q = p*np.array([1, 1, s]); m = nn*np.array([1, 1, s]); ang = frame(m, [0, 1, 0])
        eyes.append(grp(f"eye{s}", [cyl("ring", [0, 0, 0], .0155, .010, C, axis="z", round=.6), cyl("socket", [0, 0, .006], .0105, .010, D, axis="z", mode="sub"), ball("pupil", [0, 0, .000], [.017, .017, .014], K)], at=R(q), rotate=ang))
    # the bib edge: one incised line round the neck and breast (a tilted plane), stitched with short cuts
    m, nb = np.array([.052, .092, 0]), np.array([.853, .522, 0])
    wing = [box("bib_line", R(m+nb*.15), [.30, .34, .34], D, rotate=[0, 0, round(math.degrees(math.atan2(nb[1], nb[0])), 2)], mode="seam", blend=.004)]
    ticks = []
    for s in (1, -1):
        for i, k in enumerate((-.040, -.022, -.004, .014, .032, .048)):
            q = m+k*np.array([-nb[1], nb[0], 0])
            p, nn = F.hit(np.array([q[0], q[1], 2.*s]), np.array([0, 0, -float(s)]))
            ticks.append(box(f"tick{i}_{s}", R(p), [.016, .0042, .012], D, rotate=frame(nn, [-nb[1], nb[0], 0], 0), mode="sub", round=.4))
    shapes = mass+mouthpiece+beak+wing+ticks+holes+eyes+cuts+[foot]
    return ("Mass: a fat bird blended from belly, breast, neck, head and tail as one piece of clay, flat underneath. Added: pointed beak, eyes in raised rings, mouthpiece collar on the tail. Cut: finger holes through both flanks, beak line, windway in the mouthpiece, "
            "an incised wing edge with stitch marks. Twice life size.",
            tags("ocarina", ["bird whistle", "clay flute", "whistle", "bird flute", "clay bird"],
                 {"Terracotta": {"material": "terracotta", "finish": ["polished"], "hollow": True}}, mount="surface", scale=2, depicts="bird", setting=["home"]),
            [L("Terracotta", [grp("bird", shapes)], .32)])


TYPES = {"metate": "props/kitchen", "frieze_puuc": "architecture/walls", "macuahuitl": "props/weapons", "pot_jaguar_tripod": "props/ceramics",
         "jar_aryballos": "props/ceramics", "censer": "props/religious", "vessel_double_spout": "props/ceramics", "ocarina_bird": "props/instruments"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/la01/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "latin_american" / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
