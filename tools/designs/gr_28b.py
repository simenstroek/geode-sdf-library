"""Grow sheet 28, rows 3-4: meats, a snow globe, a rocket skateboard, twelve hats; and the caiman again. python tools/designs/gr_28b.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from he04 import inflate

HEAD = .092   # radius of the opening for a head of 57 cm


def T(n, pts, c, blend=0, f=10, **k):
    """Spline that may be thinner than 1 cm."""
    return fine(n, [spl(n, pts, c, blend)], f) if not k else grp(n, [fine(n+"f", [spl(n, pts, c, blend)], f)], **k)
def hollow_head(n, top, c="#2a2a2e", r=HEAD):
    """The room for the head: cut."""
    return lathe(n, [0, 0, 0], [[r, -.03], [r, top*.45], [r*.86, top*.74], [r*.55, top*.93], [.004, top]], c, mode="sub")
def brim(n, R, ri, t, Rc, c):
    """Flat brim bent up at the sides (x): a slice of a wide tube."""
    return grp(n, [cyl("o", [0, Rc, 0], Rc, 2*R+.02, c, axis="z"), cyl("i", [0, Rc, 0], Rc-t, 2*R+.06, c, axis="z", mode="sub"),
                   cyl("plan", [0, .03, 0], R, .1, c, mode="intersect"), cyl("bore", [0, .03, 0], ri, .2, c, mode="sub")])
def edge(n, R, y, r, c, m=16):
    pts = []
    for i in range(m+1):
        a = 2*math.pi*i/m; x, z = R*math.cos(a), R*math.sin(a); pts.append((x, y(x, z, a), z, r))
    return T(n, pts, c)
def worn(y=.03, size=HEAD*2): return {"sockets": {"worn": {"fits": "head", "at": [0, y, 0], "size": round(size, 4)}}}


@piece("bowler_hat")
def bowler_hat():
    # 29 cm wide, 13.5 cm high
    C, B, Rc, R = "#3b3b41", "#2a2a30", .50, .143
    crown = [lathe("dome", [0, 0, 0], [[.101, .002], [.102, .035], [.099, .068], [.090, .096], [.072, .118], [.046, .131], [.018, .137], [.004, .138]], C), hollow_head("head", .128)]
    band = [ring("band", .007, .038, .1042, .096, B, round=.1),
            grp("bow", [box("loop", [0, 0, 0], [.009, .027, .040], B, round=.6), box("knot", [.003, 0, 0], [.009, .033, .012], B, round=.4)], at=[.103, .023, .028], rotate=[0, -15, 0])]
    br = [brim("brim", R, .097, .007, Rc, C), edge("roll", R-.001, lambda x, z, a: Rc-math.sqrt(Rc*Rc-x*x)+.0055, .0055, C)]
    return "Bowler hat: round hard crown, ribbon band with a bow, curled brim", [layer("Felt", "felt", [grp("crown", crown), *br], hollow=True), layer("Silk_band", "silk", band, rough=.6, hollow=True)], {"setting": ["home"], **worn()}


@piece("bucket_hat")
def bucket_hat():
    # 31 cm wide, 14 cm high
    C, D = "#c8bb9f", "#b3a588"
    crown = [lathe("crown", [0, 0, 0], [[.104, .040], [.101, .060], [.092, .118], [.087, .132], [.078, .138], [.004, .140]], C), hollow_head("head", .130, D)]
    cone = [lathe("brim", [0, 0, 0], [[.155, 0], [.155, .005], [.104, .052]], C), lathe("under", [0, 0, 0], [[.148, -.006], [.096, .047], [.096, .070]], D, mode="sub")]
    y = lambda r: .005+(.155-r)*.047/.051
    stitch = [torus(f"stitch{i}", [0, y(r)-.0004, 0], r, .0017, D) for i, r in enumerate((.119, .131, .143))]
    seams = [torus("base_seam", [0, .053, 0], .1027, .0024, D), torus("top_seam", [0, .1315, 0], .0875, .0022, D),
             torus("eyelet", [.0945, .100, .018], .007, .0022, D, axis="x")]
    return "Bucket hat: flat-topped crown, sloping brim with rows of stitching", [layer("Cotton", "cotton", [grp("crown", crown), grp("brim", cone), *stitch, *seams], hollow=True)], {"setting": ["home"], **worn(.05)}


@piece("straw_hat")
def straw_hat():
    # 37 cm wide, 13 cm high: brim drooping a little, round crown
    C, D, E = "#dbb978", "#c49d5b", "#b98f4e"
    crown = [lathe("crown", [0, 0, 0], [[.104, .016], [.103, .060], [.098, .090], [.084, .111], [.058, .125], [.028, .131], [.004, .132]], C), hollow_head("head", .123, D)]
    br = [lathe("brim", [0, 0, 0], [[.185, 0], [.186, .004], [.182, .007], [.102, .024]], C), lathe("under", [0, 0, 0], [[.178, -.004], [.097, .0165], [.097, .05]], D, mode="sub")]
    ytop = lambda r: .007+(.182-r)*.017/.080
    rings = [torus(f"row{i}", [0, ytop(r)-.0006, 0], r, .0026, D if i % 2 else C) for i, r in enumerate((.117, .132, .147, .162, .176))]
    rings += [torus(f"ring{i}", [0, y, 0], r, .0024, D) for i, (y, r) in enumerate(((.056, .1032), (.076, .1008), (.096, .0946), (.114, .0805), (.127, .0520), (.1315, .0250)))]
    band = [ring("braid", .025, .040, .1055, .098, E, round=.3)]
    return "Straw sun hat: round crown, wide brim, raised rows of braid", [layer("Straw", "straw", [grp("crown", crown), grp("brim", br), *rings, *band], rough=.75, hollow=True)], {"setting": ["garden"], **worn(.035)}


@piece("beret")
def beret():
    # 28 cm across, 9 cm high, slouching to one side
    C, D = "#53545f", "#3a3b44"
    soft = [ball("puff", [.020, .058, 0], [.272, .092, .258], C, rotate=[0, 0, -8]), ball("slouch", [.068, .052, .008], [.150, .074, .180], C, blend=.035),
            lathe("neck", [0, 0, 0], [[.096, .010], [.103, .030], [.100, .062]], C, blend=.02),
            box("floor", [0, -.096, 0], [.5, .2, .5], C, mode="sub"),
            ball("fold", [-.10, .020, .115], [.11, .022, .07], C, mode="sub", blend=.022, rotate=[0, 40, 0]),
            ball("inner", [.016, .046, 0], [.222, .066, .208], D, mode="sub", rotate=[0, 0, -8]), cyl("mouth", [0, .01, 0], HEAD, .07, D, mode="sub")]
    band = [ring("band", 0, .022, .103, .0915, "#2f3037", round=.3)]
    nib = T("nib", [(.008, .093, 0, .0064), (.009, .112, 0, .0052), (.018, .123, 0, .0048)], C)
    return "Beret: soft round disc slouched to one side, narrow band, little stalk on top", [layer("Wool", "wool", [grp("body", soft), *band, nib], hollow=True)], {"setting": ["home"], **worn(.012)}


def cap_peak(n, c, z, rz, w, y, Rc=.15, t=.008, clear=.0985):
    """Curved peak toward +z: a bent sheet cut to an oval, its sides dropping."""
    return grp(n, [cyl("o", [0, y-Rc, 0], Rc, .5, c, axis="z"), cyl("i", [0, y-Rc, 0], Rc-t, .6, c, axis="z", mode="sub"),
                   ball("plan", [0, y, z], [w, .5, rz*2], c, mode="intersect"), box("top_half", [0, y, z], [w, .09, rz*2], c, mode="intersect"),
                   cyl("head", [0, y, 0], clear, .2, c, mode="sub")])


@piece("cap_backwards")
def cap_backwards():
    # cap worn backwards: the snap strap in front (+z), the curved peak behind
    C, D, S_, BR = "#46474e", "#35363c", "#2b2c31", "#b59250"
    crown = [lathe("dome", [0, 0, 0], [[.100, .001], [.102, .028], [.099, .058], [.087, .086], [.064, .108], [.034, .121], [.004, .125]], C),
             grp("seams", [box(f"s{i}", [0, .09, 0], [.0022, .13, .3], C, rotate=[0, a, 0]) for i, a in enumerate((0, 60, 120))], mode="seam", blend=.0028),
             hollow_head("head", .122, D), cyl("arch", [0, .010, .1], .048, .09, D, axis="z", mode="sub")]
    top = [ball("button", [0, .125, 0], [.022, .012, .022], D)]
    peak = [grp("peak", [cap_peak("p", C, .098, .082, .156, .022)], rotate=[0, 180, 0])]
    stitch = [grp("pk_line", [T("line", [(-.058, .012, -.122, .0022), (-.034, .022, -.153, .0022), (0, .025, -.165, .0022), (.034, .022, -.153, .0022), (.058, .012, -.122, .0022)], D)])]
    strap = [grp("strap", [ring("band", .006, .022, .1035, .097, S_), box("keep", [0, .014, .09], [.108, .05, .07], S_, mode="intersect")]),
             grp("holes", [ball(f"h{i}", [x, .014, math.sqrt(.1035**2-x*x)], [.007, .007, .005], "#17181b") for i, x in enumerate((-.030, -.016, -.002))])]
    buckle = [grp("buckle", [box("frame", [0, 0, 0], [.026, .022, .007], BR, round=.2), box("slot", [0, 0, 0], [.014, .011, .02], BR, mode="sub")], at=[.024, .014, .1015], rotate=[0, 13, 0])]
    return "Cap worn backwards: six-panel crown, snap strap over the arch in front, curved peak behind", \
        [layer("Cotton", "cotton", [grp("crown", crown), *top, *peak, *stitch, *strap], hollow=True), layer("Brass", "brass", buckle)], {"is": "cap_backwards", "setting": ["home"], **worn(.02)}


@piece("visor")
def visor():
    # sun visor: open-topped band, long curved peak
    C, D = "#e5dbc4", "#cdc1a6"
    band = [ring("band", .002, .066, .100, .093, C, round=.15), box("low_back", [0, .090, -.105], [.3, .09, .15], C, mode="sub", blend=.025, rotate=[-8, 0, 0])]
    trim = [torus("hem", [0, .0085, 0], .1002, .0024, D), torus("top_seam", [0, .014, 0], .1000, .002, D), grp("tab", [box("strap", [0, .024, -.099], [.052, .028, .008], D, round=.3)])]
    peak = [cap_peak("peak", C, .105, .100, .186, .018, Rc=.21, t=.008)]
    stitch = [T("line", [(-.070, .0062, .135, .0022), (-.043, .0137, .178, .0022), (0, .0180, .196, .0022), (.043, .0137, .178, .0022), (.070, .0062, .135, .0022)], D)]
    return "Sun visor: headband open on top, long curved peak", [layer("Cotton", "cotton", [grp("band", band), *trim, *peak, *stitch], hollow=True)], {"setting": ["home"], **worn(.03)}


@piece("fedora_white")
def fedora_white():
    # 30 cm wide, 14 cm high: pinched crown with a centre dent, black ribbon, bow on one side
    C, B, Rc, R = "#ede6d6", "#35343a", .55, .150
    crown = [lathe("cr", [0, 0, 0], [[.102, .002], [.101, .040], [.094, .080], [.084, .118], [.072, .136], [.050, .143], [.004, .144]], C),
             ball("pinch", [.084, .130, .056], [.070, .100, .095], C, mode="sub", blend=.022, mirror="x", rotate=[0, 0, 0]),
             ball("dent", [0, .158, -.004], [.064, .052, .175], C, mode="sub", blend=.018),
             hollow_head("head", .115)]
    br = [brim("brim", R, .097, .007, Rc, C), edge("welt", R-.001, lambda x, z, a: Rc-math.sqrt(Rc*Rc-x*x)+.0035, .0042, C)]
    band = [ring("band", .007, .042, .1046, .096, B, round=.08),
            grp("bow", [box("loop", [0, 0, 0], [.008, .033, .036], B, round=.4), box("knot", [.003, 0, 0], [.008, .038, .011], B, round=.3)], at=[.104, .025, .022], rotate=[0, -12, 0])]
    return "White fedora: pinched crown with a centre dent, black ribbon, brim", [layer("Felt", "felt", [grp("crown", crown), *br], hollow=True), layer("Silk_band", "silk", band, rough=.6, hollow=True)], {"setting": ["home"], **worn()}


@piece("sailor_hat")
def sailor_hat():
    # white sailor cap: turned-up brim 24 cm, soft six-part crown, two blue stripes
    C, D, BL = "#f2f1ec", "#d9d8d2", "#2f437f"
    wall = [lathe("wall", [0, 0, 0], [[.099, 0], [.105, .005], [.120, .068], [.121, .074], [.117, .077]], C),
            lathe("in", [0, 0, 0], [[.092, -.01], [.093, .006], [.113, .095]], D, mode="sub")]
    crown = [lathe("soft", [0, 0, 0], [[.099, .026], [.111, .066], [.106, .098], [.084, .118], [.046, .129], [.004, .131]], C),
             grp("seams", [box(f"s{i}", [0, .09, 0], [.0022, .08, .3], C, rotate=[0, a+30, 0]) for i, a in enumerate((0, 60, 120))], mode="seam", blend=.0028),
             hollow_head("head", .105, D)]
    r = lambda y: .105+(y-.005)*.015/.063
    stripes = [grp(f"band{i}", [lathe("s", [0, 0, 0], [[r(a)+.0032, a], [r(b)+.0032, b]], BL), cyl("bore", [0, .035, 0], .103, .09, BL, mode="sub")]) for i, (a, b) in enumerate(((.020, .030), (.042, .052)))]
    return "Sailor cap: turned-up white brim with two blue stripes, soft crown in six parts", [layer("Canvas", "canvas", [grp("wall", wall), grp("crown", crown)], rough=.85, hollow=True), layer("Cotton_stripe", "cotton", stripes, hollow=True)], {"setting": ["harbour"], **worn(.02)}


@piece("captain_hat")
def captain_hat():
    # peaked cap: black band, wide white top, glossy peak, gold cord and an anchor
    W, K, P_, G = "#f0eee8", "#2c2d33", "#1f2025", "#d5ac47"
    band = [ring("band", .012, .056, .101, .093, K, round=.1)]
    top = [grp("tipped", [grp("back", [lathe("top", [0, 0, 0], [[.1005, .052], [.116, .068], [.136, .086], [.137, .094], [.127, .104], [.095, .112], [.004, .116]], W),
           hollow_head("head", .098, "#c9c7c0"), torus("welt", [0, .090, 0], .1352, .0028, W)], at=[0, -.055, 0])], at=[0, .055, 0], rotate=[-5, 0, 0])]
    tilt = lambda n, kids: grp(n, kids, at=[0, .037, .004], rotate=[10, 0, 0])
    peak = [tilt("tilt", [cap_peak("p", P_, .100, .084, .196, 0, Rc=.22, t=.008, clear=.0975)])]
    arc = lambda r, y, a0, a1, m: [(r*math.sin(math.radians(a)), y, r*math.cos(math.radians(a)), .0042) for a in [a0+(a1-a0)*i/m for i in range(m+1)]]
    cord = [T("cord", arc(.1035, .027, -82, 82, 8), G), ball("button", [.1025, .027, .0145], .014, G, mirror="x")]
    leaves = []
    for sx in (-1, 1):
        for i, (x, z, a) in enumerate(((.013, .165, 80), (.033, .160, 68), (.052, .149, 55))):
            leaves.append(ball(f"leaf{sx}{i}", [sx*x, -(.22-math.sqrt(.22**2-x*x))+.0012, z], [.009, .007, .025], G, rotate=[0, sx*a, 0]))
    leaves = [tilt("leaves", leaves)]
    badge = [grp("plate", [cyl("disc", [0, 0, 0], .027, .008, K, axis="z")], at=[0, .066, .1165], rotate=[34, 0, 0])]
    anchor = [grp("anchor", [rod("shank", [0, -.015, 0], [0, .014, 0], .0027, G), rod("stock", [-.010, .008, 0], [.010, .008, 0], .0025, G), torus("eye", [0, .0185, 0], .0046, .0022, G, axis="z"),
                             T("arms", [(-.016, -.004, 0, .0024), (-.010, -.014, 0, .003), (0, -.017, 0, .0032), (.010, -.014, 0, .003), (.016, -.004, 0, .0024)], G)], at=[0, .066+.003, .1165+.0046], rotate=[34, 0, 0])]
    return "Captain's cap: white top, black band, glossy peak with gold leaves, gold cord and anchor", \
        [layer("Canvas", "canvas", [grp("top", top)], rough=.8, hollow=True), layer("Cloth_band", "cloth", band+badge, hollow=True), layer("Leather_peak", "leather", peak, rough=.2, finish="polished"), layer("Brass", "brass", cord+leaves+anchor)], \
        {"setting": ["harbour"], **worn(.035)}


@piece("pirate_hat")
def pirate_hat():
    # leather tricorn: point to the front, three sides turned up
    C, D, TR = "#76553a", "#5c412c", "#bd9a62"
    crown = [lathe("dome", [0, 0, 0], [[.101, .001], [.101, .045], [.093, .088], [.074, .114], [.044, .128], [.004, .133]], C), hollow_head("head", .120, D)]
    floor = [grp("floor", [grp("flat", [poly("tri", [(0, .205), (-.178, -.103), (.178, -.103)], -.009, 0, C)], rotate=[90, 0, 0]), cyl("bore", [0, 0, 0], HEAD, .1, C, mode="sub")])]
    sides = []
    for k, a in enumerate((60, 180, 300)):
        # outline of one turned-up side: the corner at the front of the hat stays low, the back corners stand up
        lo, hi = .022, .062; yl, yr = (lo, hi) if k == 0 else (hi, lo) if k == 2 else (hi, hi)
        out = [(-.185, -.004), (.185, -.004), (.215, yr), (.105, .088), (0, .106), (-.105, .088), (-.215, yl)]
        wall = [poly("plate", out, -.0045, .0045, C, soft=.004)]
        pts = [(x, y, .002, .0054) for x, y in ((-.212, yl), (-.160, (yl+.090)/2+.004), (-.100, .089), (-.050, .101), (0, .106), (.050, .101), (.100, .089), (.160, (yr+.090)/2+.004), (.212, yr))]
        strap = [box("tab", [.035, .060, .006], [.020, .066, .006], D, round=.4), ball("stud", [.035, .040, .0095], [.012, .012, .007], TR)] if k != 1 else []
        sides.append(grp(f"side{k}", [grp("lean", [grp("wall", wall), T("trim", pts, TR), *strap], at=[0, 0, .105], rotate=[20, 0, 0])], rotate=[0, a, 0]))
    band = [ring("band", .008, .026, .104, .097, D, round=.2)]
    return "Pirate's tricorn of worn leather: round crown, three sides turned up and edged, point to the front", [layer("Leather", "leather", [grp("crown", crown), *floor, *sides, *band], rough=.65, hollow=True, condition="worn")], {"setting": ["harbour"], **worn(.035)}


@piece("witch_hat")
def witch_hat():
    # 40 cm wide, 30 cm high: wavy brim, cone bent over at the tip
    C, D, B = "#5b5a66", "#45444f", "#82708a"
    br = [lathe("brim", [0, 0, 0], [[.192, .002], [.193, .007], [.187, .012], [.100, .027]], C), lathe("under", [0, 0, 0], [[.183, -.004], [.096, .019], [.096, .06]], D, mode="sub")]
    waves = [(1.00, .006), (1.035, .004), (.985, .011)]
    pts = []
    for i in range(19):
        f, y = waves[(i % 18) % 3]; a = 2*math.pi*(i % 18)/18; pts.append((.188*f*math.cos(a), y, .188*f*math.sin(a), .0058))
    cone = [lathe("cone", [0, 0, 0], [[.107, .020], [.093, .055], [.074, .120], [.052, .190]], C),
            spl("tip", [(0, .165, 0, .060), (-.002, .235, -.004, .040), (.012, .282, -.008, .027)], C, .012),
            spl("bend", [(.012, .282, -.008, .027), (.062, .286, -.010, .019), (.100, .236, -.008, .010)], C, .010),
            grp("folds", [box("f1", [0, .118, 0], [.3, .0035, .3], C, rotate=[0, 0, 7]), box("f2", [0, .160, 0], [.3, .0035, .3], C, rotate=[5, 0, -9])], mode="seam", blend=.0045),
            lathe("head", [0, 0, 0], [[HEAD, -.03], [.078, .070], [.052, .125], [.004, .175]], D, mode="sub")]
    band = [grp("band", [lathe("o", [0, 0, 0], [[.1075, .028], [.0955, .062]], B), lathe("i", [0, 0, 0], [[.095, .02], [.082, .07]], B, mode="sub")])]
    return "Witch's hat: wide wavy brim, tall cone bent over at the tip, ribbon band", [layer("Felt", "felt", [grp("cone", cone), grp("brim", br), T("edge", pts, C)], hollow=True), layer("Silk_band", "silk", band, rough=.6, hollow=True)], {"setting": ["home"], **worn(.035)}


@piece("meat_skewers")
def meat_skewers():
    # two skewers 30 cm long, cubes of 3.4 cm with slices of onion between
    meats, fat, W = ("#a8363c", "#973039", "#b4434a"), "#e3c184", "#d9ae6c"
    meat, veg, wood = [], [], []
    for k, (x, dz) in enumerate(((-.0183, -.016), (.0183, .016))):
        wood += [rod(f"stick{k}", [x, .017, dz-.145], [x, .017, dz+.130], .0028, W),
                 lathe(f"tip{k}", [x, .017, dz+.140], [[.0028, -.012], [.0006, .012]], W, axis="z")]
        z = dz-.096
        for i, what in enumerate("MVMMVMVM"):
            if what == "M":
                meat.append(box(f"cube{k}{i}", [x, .0175, z+.0155], [.0355, .033, .031], meats[(i+k) % 3], round=.28, rotate=[0, (-6, 4, 7, -3)[(i+k) % 4], (5, -7, 3)[(i+2*k) % 3]])); z += .030
            else:
                veg.append(box(f"slice{k}{i}", [x, .0175, z+.0055], [.039, .034, .011], fat, round=.45, rotate=[0, (5, -5)[k], 0])); z += .0105
    return "Two meat skewers: cubes of raw meat with onion slices on wooden sticks", [layer("Beef", "beef", meat, rough=.55), layer("Vegetable", "vegetable", veg), layer("Wood", "lumber", wood)], {"is": "meat_skewers", "mount": "surface", "setting": ["kitchen"]}


@piece("raw_sausage")
def raw_sausage():
    # coil of fresh sausage 23 cm across, 3.6 cm thick, three links
    C, C2, K = "#d8898c", "#d07d83", "#ebc6b0"
    r0 = .0170
    def at(t):   # t in turns
        r = .0365+.0345*t; a = 2*math.pi*t; return r*math.cos(a), r*math.sin(a)
    def link(n, t0, t1, c, m):
        pts = []
        for i in range(m+1):
            x, z = at(t0+(t1-t0)*i/m); pts.append((x, r0, z, r0*(.55 if i in (0, m) else 1)))
        for j, q in ((1, t0+(t1-t0)*.28/m), (m+1, t1-(t1-t0)*.28/m)):
            x, z = at(q); pts.insert(j, (x, r0, z, r0*.96))
        return spl(n, pts, c)
    links = [spl("core", [(-.017, r0, -.004, .010), (-.011, r0, -.002, .0162), (.008, r0, .001, .0166), (.022, r0, .000, .0140), (.033, r0, -.002, .0085)], C2),
             link("middle", .02, .98, C, 8), link("outer", 1.005, 1.93, C2, 9)]
    knots = [rod("neck0", [.028, r0, -.001], [.039, r0, .002], .0045, K, round_=1)]
    for i, t in enumerate((.985, 1.935)):
        a0, a1 = at(t), at(t+.022); knots.append(rod(f"tie{i}", [a0[0], r0, a0[1]], [a1[0], r0, a1[1]], .0050, K, round_=1))
    return "Coil of raw sausage in three links with tied ends", [layer("Pork", "pork", links+knots, rough=.45)], {"mount": "surface", "setting": ["kitchen"]}


@piece("ground_beef")
def ground_beef():
    # butcher's tray 25 x 17 cm with a mound of minced meat
    P_, P2 = "#c6a47c", "#dcc29c"
    tray = [bx("floor", -.105, .105, 0, .006, -.072, .072, P_, round=.3),
            box("side", [.110, .020, 0], [.006, .044, .156], P_, rotate=[0, 0, -24], mirror="x", round=.6),
            box("end", [0, .020, .077], [.228, .044, .006], P_, rotate=[24, 0, 0], mirror="z", round=.6)]
    paper = [box("sheet", [0, .007, 0], [.200, .004, .136], P2),
             box("lip", [.122, .040, 0], [.022, .0032, .150], P2, rotate=[0, 0, 14], mirror="x", round=.2),
             box("fold", [0, .040, .086], [.215, .0032, .016], P2, rotate=[-14, 0, 0], mirror="z", round=.2)]
    def h(x, z): return .010+.052*max(0, 1-abs(x/.102)**3)**.6*max(0, 1-abs(z/.072)**3)**.6
    mound = [ball("heap", [0, .007, 0], [.184, .098, .122], "#b23f44"), box("floor_cut", [0, -.05, 0], [.4, .1, .4], "#b23f44", mode="sub")]
    reds = ("#d95c5c", "#ca4a4e", "#e06f68", "#d05052")
    strands = []
    for j in range(15):
        z = -.058+j*.0083
        for k in range(3):
            x0 = -.084+k*.058+(j % 3-1)*.010; dz = (.0095, -.0080, .0060, -.0050)[(j+2*k) % 4]
            pts = []
            for i, (fx, fz) in enumerate(((0, 0), (.028, 1), (.052, -.3))):
                xx = max(-.090, min(.090, x0+fx)); zz = max(-.060, min(.060, z+dz*fz))
                pts.append((xx, h(xx, zz)-(.003 if i != 1 else -.001), zz, .0043))
            strands.append(T(f"s{j}_{k}", pts, reds[(j+2*k) % 4], 0))
    return "Tray of minced beef: a mound of thick strands on butcher's paper", [layer("Cardboard", "cardboard", tray, hollow=True), layer("Paper", "paper", paper), layer("Beef", "beef", [grp("heap", mound), *strands], rough=.5)], {"mount": "surface", "setting": ["kitchen"]}


@piece("snow_globe_car")
def snow_globe_car():
    # snow globe 11 cm: wooden foot, a little cream car with a fir on its roof
    WD, WD2, SN = "#6e3f26", "#4f2c1a", "#eef3fa"
    CAR, TY, GLS, CH = "#cfc9b4", "#2e2d31", "#46586a", "#b9bcc0"
    R, cy = .057, .092
    foot = [lathe("foot", [0, 0, 0], [[.050, 0], [.056, .004], [.055, .012], [.047, .016], [.050, .026], [.046, .035], [.043, .044]], WD),
            torus("ring", [0, .0135, 0], .0505, .0022, WD2), torus("lip", [0, .0435, 0], .0415, .0032, WD2)]
    snow = [lathe("mound", [0, 0, 0], [[.043, .042], [.047, .049], [.038, .055], [.020, .058], [.004, .059]], SN)]
    car = [bx("body", -.0165, .0165, .007, .0205, -.033, .033, CAR, round=.45),
           grp("cab", [bx("cabin", -.0145, .0145, .017, .0355, -.022, .012, CAR, round=.35),
                       bx("side_win", -.02, .02, .0235, .0315, -.018, -.0065, GLS, mode="sub"), bx("side_win2", -.02, .02, .0235, .0315, -.0035, .008, GLS, mode="sub")]),
           bx("glass", -.0135, .0135, .022, .0325, -.019, .009, GLS, round=.2),
           bx("windscreen", -.012, .012, .0232, .0318, .0112, .0125, GLS), bx("rear_window", -.011, .011, .0232, .0318, -.0225, -.0212, GLS),
           ball("lamp", [.0095, .0155, .0325], [.0065, .0065, .004], "#f7f0cf", mirror="x"),
           bx("grille", -.0055, .0055, .0105, .0145, .032, .0338, CH), rod("bumper", [-.0155, .0095, .033], [.0155, .0095, .033], .0018, CH), rod("bumper2", [-.0155, .0095, -.033], [.0155, .0095, -.033], .0018, CH)]
    wheels = [cyl("tyre", [.0158, .0078, .020], .0078, .0075, TY, axis="x", round=.35, mirror="x"), cyl("tyre2", [.0158, .0078, -.021], .0078, .0075, TY, axis="x", round=.35, mirror="x")]
    hubs = [cyl("hub", [.0197, .0078, .020], .0034, .002, CH, axis="x", mirror="x"), cyl("hub2", [.0197, .0078, -.021], .0034, .002, CH, axis="x", mirror="x")]
    tree = [grp("fir", [lathe("t1", [0, 0, 0], [[.0095, -.020], [.002, -.002]], "#2f6e46"), lathe("t2", [0, 0, 0], [[.0078, -.010], [.0014, .008]], "#38804f"),
                        lathe("t3", [0, 0, 0], [[.0058, .001], [.0005, .017]], "#2f6e46"), cyl("trunk", [0, -.022, 0], .0022, .007, WD2)], at=[0, .0435, -.004], rotate=[90, 0, 0])]
    tie = [box("tie", [0, .0395, -.003], [.031, .0095, .0026], "#b4453c", round=.2), box("rack", [0, .0352, -.005], [.024, .003, .030], CH)]
    pose = lambda n, s: grp(n, [grp("s", s, at=[0, .0478, 0])], rotate=[0, -8, 0], size=1.12)
    GL = "#d7eaf4"
    # the glass does not show what is inside in a flat render: it is open toward the front, like the library's first snow globe
    orb = [ball("orb", [0, cy, 0], 2*R, GL), ball("inner", [0, cy, 0], 2*R-.0066, GL, mode="sub"), box("seat", [0, .043-.1, 0], [.3, .2, .3], GL, mode="sub"),
           rod("view", [0, cy, 0], [.09*sn(33)*cs(24), cy+.09*sn(24), .09*cs(33)*cs(24)], .047, GL, mode="sub", blend=.004)]
    flakes = [ball(f"flake{i}", [x, y, z], .0036, SN) for i, (x, y, z) in enumerate(((-.036, .118, -.012), (.010, .126, -.030), (-.020, .100, -.040), (-.042, .088, .010), (-.004, .139, -.006), (-.018, .132, .020)))]
    for f in flakes:   # flakes sit on the inside of the glass, so none float free
        x, y, z = f["at"]; q = math.dist((x, y, z), (0, cy, 0)); f["at"] = P(x*(R-.0032)/q, cy+(y-cy)*(R-.0032)/q, z*(R-.0032)/q)
    return "Snow globe: a little old car with a fir tree on its roof, in snow under a glass ball on a turned wooden foot", \
        [layer("Wood", "lumber", foot, rough=.35, finish="polished"), {**layer("Clear_glass", "clear_glass", orb+flakes, rough=.05, hollow=True), "transparency": .88},
         layer("Plastic_snow", "plastic", snow, rough=.9), layer("Steel_car", "steel", [pose("car", car), pose("hubs", hubs)], finish="painted"), layer("Rubber", "rubber", [pose("tyres", wheels)]), layer("Plastic_tree", "plastic", [pose("tree", tree), pose("tie", tie)])], \
        {"mount": "surface", "setting": ["home"], "sockets": {"water": {"for": "water", "at": [0, .125, 0], "size": .09}}}


@piece("rocket_skateboard")
def rocket_skateboard():
    # skateboard 82 cm with a small unlit rocket on each side at the back, nose forward (+z)
    WD, GR, ST, WH = "#c99a5f", "#46474d", "#9aa0a6", "#e9e2cc"
    W, RD, AL, NZ = .105, "#c8463a", "#c9ced4", "#4b4e55"
    def end(n, y0, y1, w, c, L):
        return [bx(n+"_b", -w, w, y0, y1, 0, L, c), cyl(n+"_r", [0, (y0+y1)/2, L], w, y1-y0, c, round=.15)]
    def deck(n, y0, y1, w, c, L):
        flat = bx("flat", -w, w, y0, y1, -.262, .262, c)
        nose = grp("nose", end("n", y0-.0825, y1-.0825, w, c, L), at=[0, .0825, .26], rotate=[-15, 0, 0])
        tail = grp("tail", [grp("turn", end("t", y0-.0825, y1-.0825, w, c, L-.01), rotate=[0, 180, 0])], at=[0, .0825, -.26], rotate=[15, 0, 0])
        return grp(n, [flat, nose, tail])
    wood = [deck("ply", .075, .090, W, WD, .060)]
    grip = [deck("grip", .0885, .0932, W-.007, GR, .056)]
    bolts = [cyl(f"bolt{i}", [x, .0934, z], .0058, .002, ST) for i, (x, z) in enumerate((x, z) for x in (-.024, .024) for z in (-.215, -.175, .175, .215))]
    truck, wl = [], {}
    for i, z in enumerate((.195, -.195)):
        truck += [bx(f"base{i}", -.03, .03, .066, .077, z-.035, z+.035, ST, round=.2), lathe(f"hanger{i}", [0, .048, z], [[.014, -.018], [.02, .02]], ST),
                  cyl(f"axle{i}", [0, .033, z], .0085, .19, ST, axis="x"), bx(f"neck{i}", -.035, .035, .030, .052, z-.011, z+.011, ST, round=.5)]
    k = 1
    for z in (.195, -.195):
        for x in (-.098, .098):
            wl[k] = (x, .033, z)
            k += 1
    wheels = [layer(f"Plastic_wheel_{k}", "plastic", [cyl("tyre", [x, y, z], .033, .040, WH, axis="x", round=.35), cyl("core", [x+math.copysign(.0195, x), y, z], .013, .004, NZ, axis="x")]) for k, (x, y, z) in wl.items()]
    body, red, dark = [], [], []
    for sx in (-1, 1):
        x, y, z = sx*.160, .080, -.215
        body.append(lathe(f"tube{sx}", [x, y, z], [[.028, -.105], [.039, -.085], [.040, .060], [.037, .075]], AL, axis="z"))
        body += [torus(f"band{sx}{i}", [x, y, z+d], .0395, .0032, ST, axis="z") for i, d in enumerate((-.060, .035))]
        red.append(lathe(f"nose{sx}", [x, y, z], [[.038, .073], [.031, .110], [.018, .140], [.004, .158]], RD, axis="z"))
        for i, a in enumerate((90, 0 if sx > 0 else 180, -90)):
            red.append(grp(f"fin{sx}{i}", [grp("flat", [poly("blade", [(.030, -.100), (.072, -.150), (.072, -.112), (.030, -.030)], -.0045, .0045, RD)], rotate=[90, 0, 0])], at=[x, y, z], rotate=[0, 0, a]))
        dark.append(grp(f"nozzle{sx}", [lathe("bell", [0, 0, 0], [[.030, -.140], [.027, -.130], [.019, -.103]], NZ), lathe("bore", [0, 0, 0], [[.022, -.150], [.010, -.115]], "#232428", mode="sub")], at=[x, y, z], rotate=[90, 0, 0]))
        body += [bx(f"arm{sx}{i}", min(sx*.075, sx*.133), max(sx*.075, sx*.133), .068, .080, q-.012, q+.012, ST, round=.2) for i, q in enumerate((-.250, -.175))]
    # the lathes along z are built as y lathes turned, so that the nose points forward
    for s in body+red:
        if "profile" in s:
            s.pop("axis", None); s["rotate"] = [90, 0, 0]
    parts = {f"wheel_{k}": part([f"Plastic_wheel_{k}"], "spin", list(v), [1, 0, 0]) for k, v in wl.items()}
    fl = {f"flame{'' if i == 0 else '_2'}": {"for": "fire", "at": [sx*.160, .080, -.358], "size": .044} for i, sx in enumerate((-1, 1))}
    return "Rocket skateboard: a deck with grip tape on two trucks, an unlit rocket strapped to each side", \
        [layer("Wood", "plywood", wood), layer("Paper_grip", "paper", grip, rough=.95), layer("Steel", "steel", truck+bolts), *wheels,
         layer("Aluminium", "aluminium", body), layer("Steel_red", "steel", red, finish="painted", rough=.35), layer("Iron", "iron", dark)], {"setting": ["street"], "parts": parts, "sockets": fl}


@piece("caiman")
def caiman():
    # spectacled caiman 1.8 m: slim, head and chest held high on long thin legs, narrow upturned snout, bony bar between raised eyes, two keel rows that run into one tail crest
    C, DK, BE, BAND, TOOTH, CLAW = "#a8936a", "#6c5839", "#e8d9a8", "#66503a", "#efe7c8", "#d6c9a2"
    trunk_ = [ball("hips", [0, .150, -.035], [.200, .150, .290], C), ball("belly", [0, .148, .145], [.262, .170, .350], C, blend=.07), ball("chest", [0, .176, .325], [.214, .176, .270], C, blend=.07),
              spl("neck", [(0, .192, .385, .082), (0, .238, .470, .064), (0, .268, .552, .054)], C, .05)]
    tp = [(0, .152, -.12, .082), (0, .118, -.31, .058), (.030, .080, -.50, .042), (.115, .056, -.665, .029), (.245, .046, -.775, .019), (.385, .050, -.800, .011)]
    tail = [spl("tail", tp, C, .05)]
    head = [ball("skull", [0, .228, .598], [.138, .098, .150], C), ball("jowl", [.040, .206, .592], [.074, .070, .130], C, blend=.025, mirror="x"),
            spl("snout", [(.025, .210, .635, .036), (.018, .208, .735, .029), (.012, .210, .826, .023)], C, .022, mirror="x"),
            ball("tip", [0, .216, .836], [.066, .040, .052], C, blend=.014), ball("bump", [0, .234, .842], [.036, .024, .030], C, blend=.008),
            ball("orbit", [.042, .262, .632], [.064, .064, .074], C, blend=.014, mirror="x")]
    lower = [spl("jaw", [(.027, .180, .575, .025), (.019, .177, .705, .019), (.011, .182, .820, .013)], C, .012, mirror="x"), ball("chin", [0, .180, .818], [.044, .023, .040], C, blend=.012)]
    F = Hide(head)
    mouth = lay("mouth", F, side(), [(.836, .201), (.790, .196), (.745, .193), (.700, .197), (.655, .192), (.610, .196), (.575, .212)], .0026, -.0006, "#2c1f14", mirror="x")
    teeth = []
    for i, z in enumerate((.815, .788, .760, .728, .695, .662, .632)):
        Pn, N = F.hits([side(1)(z, .1975)]); x = Pn[0][0]+.0015
        teeth.append(rod(f"tooth{i}", [x, .202, z], [x+.001, .186 if i % 3 else .180, z], .0036, TOOTH, round_=1, mirror="x"))
    # the spectacles: a bony bar across the face in front of the eyes, and ridges over them
    bar = [T("bar", [(-.048, .266, .670, .0075), (-.024, .262, .692, .0065), (0, .256, .690, .0065), (.024, .262, .692, .0065), (.048, .266, .670, .0075)], DK, .004),
           T("lid", [(.036, .276, .669, .007), (.059, .292, .640, .0095), (.052, .288, .598, .006)], DK, .004, mirror="x"),
           T("ridge", [(.030, .262, .580, .008), (.040, .262, .545, .006)], DK, .004, mirror="x"),
           ball("nostril", [.009, .244, .850], [.008, .006, .010], "#1c140c", mirror="x")]
    eyes = [ball("eye", [.058, .262, .646], .034, "#c9952e", mirror="x"), ball("pupil", [.0735, .263, .651], [.008, .023, .008], "#0d0905", mirror="x"), ball("glint", [.0745, .270, .655], .005, "#f4f1e4", mirror="x")]
    legs, toes = [], []
    for sx in (1, -1):
        for nm, a, b, c_, rr, head_, dz in (("f", (.075, .180, .345), (.200, .134, .300), (.215, .030, .385), .040, 18, .045), ("h", (.070, .145, -.030), (.205, .132, .075), (.222, .030, -.030), .047, 34, -.035)):
            d = sx*dz; m = lambda p, z=0: (sx*p[0], p[1], p[2]+z)
            a_, b_, c2 = m(a), m(b, d*.5), m(c_, d); mid = lambda p, q: tuple((p[i]+q[i])/2 for i in range(3))
            legs += [spl(f"{nm}{sx}_up", [(*a_, rr*1.15), (*mid(a_, b_), rr*.82), (*b_, rr*.58)], C, .022), spl(f"{nm}{sx}_lo", [(*b_, rr*.60), (*mid(b_, c2), rr*.46), (*c2, rr*.36)], C, .012)]
            palm = (c2[0]+sx*.008, .016, c2[2]+.012)
            legs.append(ball(f"{nm}{sx}_palm", list(palm), [.044, .030, .048], C, blend=.016))
            angs = (-52, -18, 16, 50, 84) if nm == "f" else (-38, -4, 30, 64)
            for i, q in enumerate(angs):
                h = math.radians(sx*(head_*.4+q)); L = .058 if 0 < i < len(angs)-1 else .046
                mm = (palm[0]+math.sin(h)*L*.6, .017, palm[2]+math.cos(h)*L*.6); e = (palm[0]+math.sin(h)*L, .008, palm[2]+math.cos(h)*L)
                toes.append(T(f"{nm}{sx}_toe{i}", [(*palm, .0095), (*mm, .0082), (*e, .0058)], C, .002))
                toes.append(rod(f"{nm}{sx}_claw{i}", list(e), [e[0]+math.sin(h)*.011, .0055, e[2]+math.cos(h)*.011], .0040, CLAW, round_=1))
    F2 = Hide(trunk_+tail)
    keels = []
    for i, z in enumerate((.455, .385, .315, .245, .175, .105, .035, -.035, -.105, -.175, -.245)):
        x = .030 if z > .42 or z < -.2 else .038
        Pn, N = F2.hits([over(x, z)]); y = float(Pn[0][1])
        keels.append(box(f"keel{i}", [x, y+.006, z], [.017, .030, .046], DK, round=.2, cone=.65, rotate=[-14, 0, -12], mirror="x"))
        if -.15 < z < .37:
            Pn, N = F2.hits([over(.082, z-.02)]); keels.append(ball(f"flank{i}", [.082, float(Pn[0][1])-.002, z-.02], [.022, .016, .034], DK, mirror="x"))
    pts = curve(tp, 40); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts[:, :3], axis=0), axis=1))]
    at = lambda s: np.array([np.interp(s, ln, pts[:, k]) for k in range(4)])
    crest = []
    for i, s in enumerate(np.linspace(.175, ln[-1]-.04, 15)):
        p = at(s); q = at(s+.02)[:3]-at(s-.02)[:3]; q /= np.linalg.norm(q); yaw = math.degrees(math.atan2(-q[0], -q[2])); sd = np.array([-q[2], 0, q[0]])
        h = .032+.024*min(1, p[3]/.04); r = float(p[3])
        for sg in ((1, -1) if s < .40 else (0,)):
            c3 = p[:3]+sd*sg*r*.55+np.array([0, r*(.80 if sg else .93)+h*.26, 0])
            crest.append(box(f"crest{i}_{sg}", P(*c3), [.015, h*(.8 if sg else 1), .040], DK, round=.15, cone=.75, rotate=[-18, round(yaw, 2), 0]))
    def paint(n, body, cutters, c, rise):
        return grp(n, [grp("cut", [{**x, "color": c} for x in cutters]), grp("skin", inflate(body, rise, c), mode="intersect")])
    bands = []
    for i, (z, w) in enumerate(((.385, .036), (.245, .042), (.095, .042), (-.055, .040))):
        bands.append(box(f"cross{i}", [0, .23, z], [.34, .13, w], BAND, round=.4, rotate=[10, 0, 0]))
    for i, s in enumerate(np.linspace(.20, ln[-1]-.09, 6)):
        p = at(s); q = at(s+.02)[:3]-at(s-.02)[:3]; yaw = math.degrees(math.atan2(q[0], q[2]))
        bands.append(box(f"tband{i}", P(*p[:3]), [.20, .20, .052-.003*i], BAND, rotate=[0, round(yaw, 2), 0]))
    belly = paint("belly", trunk_+tail, [box("under", [0, .030, -.05], [1.1, .185, 1.30], BE, round=.2)], BE, .0022)
    jawpale = [{**x, "color": BE} for x in lower]
    body = [*trunk_, *tail, *legs]
    skin = [*body, *head, *jawpale, belly, paint("bands", trunk_+tail, bands, BAND, .0038), *keels, *crest, mouth, *teeth, *toes, *bar]
    DY = .052
    def lift(x):
        if isinstance(x, list): return [lift(q) for q in x]
        y = dict(x)
        for key in ("at", "from", "to"):
            if key in y and "children" not in y: y[key] = P(y[key][0], y[key][1]+DY, y[key][2])
        if "points" in y: y["points"] = [[p[0], p[1]+DY, *p[2:]] for p in y["points"]]
        if "children" in y:
            if "size" in y: y["at"] = P(y["at"][0], y["at"][1]+DY, y["at"][2])
            else: y["children"] = lift(y["children"])
        return y
    head, jawpale, teeth, bar, eyes, mouth = lift(head), lift(jawpale), lift(teeth), lift(bar), lift(eyes), lift(mouth)
    off = (-.09, 0, -.04)
    out = [layer("Skin", "skin", [grp("all", skin, at=list(off))], rough=.55), layer("Eyes", "obsidian", [grp("all", eyes, at=list(off))])]
    return "Spectacled caiman standing with head raised: slim body, narrow upturned snout, bony bar between big raised eyes, dark cross bands, two keel rows joining into one tail crest", out, \
        {"setting": ["forest"], "sockets": {"head": {"takes": "head", "at": [off[0], .305, .61+off[2]], "size": .14}}}


import numpy as np
from beasts import Hide, lay, side, over, curve

run(__file__)
