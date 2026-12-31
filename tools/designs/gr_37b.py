"""Grow sheet 37, rows 3-4: nursery things, racks, cabinets, chairs, a cat tree; repairs of wheat_field_patch and schnitzel."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_35a import plate, leaf
OUT.clear()

def E(n, at, size, c, **k): return ball(n, P(*at), P(*size), c, **k)
def EC(n, at, size, c, **k): return S("cylinder", n, P(*at), P(*size), c, **k)   # elliptic cylinder
def bar(n, x, a, b, w, t, c, r=.004, **k):
    """Flat board in a plane of constant x, from (y, z) a to (y, z) b: w wide along x, t thick."""
    dy, dz = b[0]-a[0], b[1]-a[1]
    return box(n, P(x, (a[0]+b[0])/2, (a[1]+b[1])/2), P(w, t, math.hypot(dy, dz)), c, rotate=[round(-math.degrees(math.atan2(dy, dz)), 3), 0, 0], round=r, **k)
def door(n, x0, x1, y0, y1, z, c, t=.022, f=.055):
    """Panelled door, its front face at z: stiles, rails, a recessed panel with a raised field."""
    return grp(n, [bx("slab", x0, x1, y0, y1, z-t, z, c, round=.004), bx("sink", x0+f, x1-f, y0+f, y1-f, z-t*.45, z+.05, c, mode="sub"),
                   bx("field", x0+f+.022, x1-f-.022, y0+f+.022, y1-f-.022, z-t*.6, z-t*.15, c, round=.004)])
def knob(n, x, y, z, c, r=.016): return grp(n, [cyl("neck", [0, 0, .008], r*.5, .018, c, axis="z"), ball("head", [0, 0, .022], r*2, c)], at=[x, y, z])
def pull(n, x, y, z, w, c): return grp(n, [bent("bow", [(-w/2, 0, 0), (-w/2, 0, .024), (w/2, 0, .024), (w/2, 0, 0)], .007, c, f=.015)], at=[x, y, z])


@piece("cradle")
def cradle():
    # 1.02 m long, .62 deep, .82 high: rails and slats between arched end boards, on two rockers
    W, D, M = "#b57a48", "#9a6238", "#efe9dc"
    wood = []
    wood.append(grp("rocker", [cyl("o", [0, .62, 0], .62, .045, W, axis="x", round=.008), cyl("i", [0, .62, 0], .565, .1, W, axis="x", mode="sub"),
                               bx("keep", -.05, .05, -.05, .14, -.37, .37, W, mode="intersect", round=.015)], at=[.45, 0, 0], mirror="x"))
    wood.append(bx("post", .428, .472, .03, .70, .225, .275, W, round=.01, mirror="xz"))
    wood.append(ball("cap", [.45, .705, .25], .05, D, mirror="xz"))
    end = [bx("rail_low", .435, .465, .27, .33, -.23, .23, W, round=.006), bx("rail_top", .435, .465, .60, .66, -.23, .23, W, round=.006),
           grp("crest", [cyl("disc", [.45, .49, 0], .31, .03, W, axis="x", round=.004), bx("keep", .4, .5, .655, .9, -.19, .19, W, mode="intersect")]),
           bx("slat", .442, .458, .31, .62, -.016, .016, D, repeat=lin(1, 1, 7, 0, 0, .062))]
    wood.append(grp("end", end, mirror="x"))
    side = [bx("top", -.44, .44, .60, .645, .232, .268, W, round=.012), bx("low", -.44, .44, .30, .36, .235, .265, W, round=.008),
            grp("slats", [rod("slat", [0, .34, .25], [0, .61, .25], .011, D)], repeat=lin(11, 1, 1, .074, 0, 0))]
    wood.append(grp("side", side, mirror="z"))
    wood.append(bx("floor", -.44, .44, .31, .34, -.24, .24, D))
    cloth = [bx("mattress", -.428, .428, .335, .445, -.228, .228, M, round=.035), bx("piping", -.431, .431, .417, .425, -.231, .231, "#d9d0bd", round=.003)]
    return "Cradle: slatted sides, arched end boards, a mattress, on two curved rockers", [layer("Wood", "lumber", wood), layer("Cloth", "cotton", cloth)], {"setting": ["home"]}


@piece("bassinet")
def bassinet():
    # .9 x .5 m oval wicker basket with a hood, on a bentwood stand with rockers, 1.05 m high
    K, K2, C, C2, W = "#cfae7c", "#b8935f", "#f0e9da", "#ddd2bc", "#c49a68"
    basket = [E("outer", [0, .66, 0], [.86, .58, .52], K), bx("band", -.5, .5, .45, .66, -.3, .3, K, mode="intersect", round=.03),
              E("inner", [0, .67, 0], [.80, .52, .46], K2, mode="sub"),
              grp("weave", [bx("l", -.5, .5, -.004, .004, -.3, .3, K2)], at=[0, .555, 0], mode="seam", blend=.009, repeat=lin(1, 4, 1, 0, .045, 0)),
              grp("stakes", [bx("l", -.004, .004, .3, .7, -.4, .4, K2)], mode="seam", blend=.007, repeat=rad(9, 0, "y"))]
    pad = [grp("rim", [EC("o", [0, .66, 0], [.89, .075, .55], C, round=.03), EC("i", [0, .66, 0], [.775, .2, .435], C, mode="sub")]),
           EC("mattress", [0, .50, 0], [.62, .05, .34], C2, round=.02)]
    hood = [grp("shell", [E("o", [0, 0, 0], [.50, .66, .55], C), E("i", [0, 0, 0], [.455, .615, .505], C2, mode="sub"),
                          bx("cut", -.02, .4, -.4, .4, -.4, .4, C, mode="sub"), bx("low", -.4, .4, -.4, -.005, -.4, .4, C, mode="sub"),
                          grp("folds", [bx("l", -.3, .0, -.003, .003, -.3, .3, C2)], mode="seam", blend=.009, repeat=rad(8, 0, "z"))], at=[-.185, .66, 0]),
            grp("hem", [E("o", [0, 0, 0], [.53, .69, .58], C2), E("i", [0, 0, 0], [.45, .61, .50], C2, mode="sub"),
                        bx("keep", -.03, .025, -.005, .5, -.4, .4, C2, mode="intersect", round=.02)], at=[-.185, .66, 0])]
    stand = [grp("rocker", [cyl("o", [0, .80, 0], .80, .04, W, axis="z", round=.01), cyl("i", [0, .80, 0], .758, .1, W, axis="z", mode="sub"),
                            bx("keep", -.45, .45, -.05, .2, -.05, .05, W, mode="intersect", round=.012)], at=[0, 0, .19], mirror="z"),
             grp("legs", [rod("a", [.30, .08, .19], [.20, .47, .17], .018, W, round_=1), rod("b", [.21, .40, .17], [.21, .40, -.17], .014, W),
                          rod("arm", [.20, .46, .17], [.34, .63, .22], .014, W, round_=1)], mirror="xz"),
             rod("stretch", [-.245, .27, .18], [.245, .27, .18], .013, W, mirror="z"), rod("cross", [.245, .27, -.18], [.245, .27, .18], .013, W, mirror="x"),
             bx("cradle_board", -.23, .23, .44, .47, -.19, .19, W, round=.012)]
    handles = [bent("handle", [(-.09, .64, .262), (-.085, .76, .275), (0, .80, .278), (.085, .76, .275), (.09, .64, .262)], .014, K2, f=.06, mirror="z")]
    return "Bassinet: oval wicker basket with padded rim and folding hood on a bentwood rocking stand", \
        [layer("Wicker", "wicker", basket+handles, hollow=True), layer("Cloth", "cotton", pad), layer("Cloth_hood", "cotton", hood, hollow=True), layer("Wood", "lumber", stand)], {"setting": ["home"]}


@piece("crib_mobile")
def mobile():
    # .62 m high: clamp, curved arm, winding box, a ring with cross bars, six cloth shapes on cords
    W, G = "#eeebe3", "#c9c4b8"
    arm = [bent("arm", [(-.20, .06, 0), (-.20, .46, 0), (-.175, .54, 0), (-.11, .595, 0), (-.02, .61, 0), (.065, .60, 0)], .013, W, f=.04),
           E("clamp", [-.20, .06, 0], [.075, .12, .05], W), E("neck", [-.20, .12, 0], [.045, .06, .038], W),
           cyl("screw", [-.20, .045, .027], .017, .012, G, axis="z", round=.3), bx("jaw", -.19, -.14, .015, .04, -.022, .022, W, round=.008),
           cyl("sleeve", [-.20, .30, 0], .017, .02, G, round=.2),
           rod("eye", [.055, .605, 0], [.055, .555, 0], .006, G),
           cyl("box", [.055, .515, 0], .047, .04, W, axis="z", round=.35), cyl("dial", [.055, .515, .021], .018, .008, G, axis="z", round=.3),
           rod("drop", [.055, .48, 0], [.055, .40, 0], .0055, G)]
    hub = [.055, .40, 0]
    arm.append(torus("ring", [.055, .375, 0], .125, .0085, W))
    arm += [rod("spoke_x", [-.07, .375, 0], [.18, .375, 0], .007, W), rod("spoke_z", [.055, .375, -.125], [.055, .375, .125], .007, W),
            cyl("hub", [.055, .388, 0], .014, .035, W, round=.3)]
    cols = [("Cotton_peach", "#e0a878"), ("Cotton_blue", "#a9c6d4"), ("Cotton_yellow", "#e8cf8a"), ("Cotton_pink", "#cfa6bd")]
    kids = {n: [] for n, _ in cols}; cords = []
    hang = [(0, .22, 0, "gem"), (60, .12, 1, "ball"), (120, .26, 2, "gem"), (180, .17, 3, "gem"), (240, .28, 1, "gem"), (300, .11, 2, "heart")]
    for i, (a, drop, k, kind) in enumerate(hang):
        x, z = .055+.125*cs(a), .125*sn(a); y = .375-drop; n, c = cols[k]
        cords.append(rod(f"cord{i}", [x, .375, z], [x, y, z], .0048, G))
        if kind == "gem": kids[n].append(lathe(f"gem{i}", [x, y-.044, z], [[.004, 0], [.040, .044], [.004, .088]], c))
        elif kind == "ball": kids[n].append(ball(f"ball{i}", [x, y-.02, z], .064, c))
        else: kids[n].append(grp(f"heart{i}", [ball("l", [-.017, 0, 0], [.047, .047, .036], c), ball("r", [.017, 0, 0], [.047, .047, .036], c),
                                              E("t", [0, -.02, 0], [.05, .048, .032], c, blend=.014)], at=[x, y-.018, z], blend=0))
    return "Crib mobile: a clamp and curved arm with a winding box, cloth shapes hanging from a ring by cords", \
        [layer("Plastic", "plastic", arm), layer("Cotton_cord", "cotton", cords)]+[layer(n, "cotton", kids[n]) for n, _ in cols], {"mount": "surface", "setting": ["home"]}


@piece("bookend")
def bookend():
    # one bookend 19 cm high: stepped wooden foot and upright, an iron scroll that braces it
    W, D, I, B = "#9a623f", "#7a472c", "#75685a", "#b09058"
    wood = [bx("foot", -.072, .072, 0, .016, -.062, .062, D, round=.004), bx("step", -.064, .064, .014, .030, -.055, .055, W, round=.004),
            bx("up", -.064, -.028, .028, .190, -.052, .052, W, round=.004),
            grp("panel", [bx("g", -.07, -.02, .046, .172, -.002, .002, D)], mode="seam", blend=.002, repeat=lin(1, 1, 2, 0, 0, .064))]
    brass = [bx("strip", -.030, -.024, .032, .178, .030, .048, B, round=.002)]
    def arc(cx, cy, r0, r1, a0, a1, n, t0, t1):   # ten times size, for fine()
        return [[10*(cx+(r0+(r1-r0)*i/n)*cs(a0+(a1-a0)*i/n)), 10*(cy+(r0+(r1-r0)*i/n)*sn(a0+(a1-a0)*i/n)), 0, 10*(t0+(t1-t0)*i/n)] for i in range(n+1)]
    low = arc(.018, .062, .030, .007, 0, -450, 10, .0062, .0042)
    high = arc(-.011, .150, .018, .006, 0, 360, 8, .0050, .0036)
    stem = [high[0], [.19, 1.22, 0, .056], [.42, .94, 0, .062], low[0]]
    scroll = [fine("scroll", [spl("lower", low, I), spl("stem", stem, I), spl("upper", high, I)], 10),
              ball("eye", [.018, .056, 0], .014, I), rod("tie", [-.03, .062, 0], [-.008, .062, 0], .006, I)]
    return "Bookend: a wooden upright on a stepped foot, braced by an iron scroll", \
        [layer("Wood", "lumber", wood, finish="varnished"), layer("Iron", "cast_iron", scroll), layer("Brass", "brass", brass)], {"mount": "surface", "setting": ["home"]}


@piece("magazine_rack")
def magazine_rack():
    # .52 wide, .50 high, .34 deep: two slatted wooden sides in a V, held by black tube frames, a grip on top
    W, I, D = "#b4743f", "#4a4a4c", "#96592c"
    frame = [bent("loop", [(.25, .46, 0), (.25, .46, .06), (.27, .012, .17), (.27, .012, -.17), (.25, .46, -.06), (.25, .46, 0)], .011, I, f=.04, mirror="x"),
             bent("hoop", [(.25, .44, 0), (.25, .495, 0), (-.25, .495, 0), (-.25, .44, 0)], .011, I, f=.035),
             rod("tie", [-.262, .11, 0], [.262, .11, 0], .009, I)]
    wood = [cyl("grip", [0, .495, 0], .019, .26, W, axis="x", round=.3)]
    side = [rod("top", [-.255, .37, .165], [.255, .37, .165], .014, W, round_=1), rod("low", [-.255, .10, .035], [.255, .10, .035], .014, W, round_=1),
            grp("slats", [rod("slat", [0, .10, .035], [0, .37, .165], .0075, D)], repeat=lin(12, 1, 1, .040, 0, 0)),
            rod("end", [.244, .10, .035], [.244, .37, .165], .012, W, mirror="x")]
    wood.append(grp("side", side, mirror="z"))
    frame.append(rod("pin", [.24, .37, .165], [.262, .28, .114], .007, I, mirror="xz"))
    return "Magazine rack: two slatted wooden sides in a V between black tube frames, a wooden grip on top, empty", \
        [layer("Wood", "lumber", wood), layer("Steel", "steel", frame, hollow=True, finish="painted")], {"setting": ["home"]}


@piece("wine_rack")
def wine_rack():
    # .62 wide, .66 high, .32 deep: four posts, three tiers of rails with half round beds for the bottles
    W, D = "#b0723f", "#9a5f32"
    wood = [bx("post", .265, .31, 0, .66, .115, .16, W, round=.008, mirror="xz")]
    for i, y in enumerate((.12, .34, .56)):
        for j, z in enumerate((.137, -.137)):
            r = .046 if j == 0 else .030
            wood.append(grp(f"rail{i}{j}", [bx("r", -.27, .27, y-.035, y+.025, z-.015, z+.015, W, round=.006),
                                            cyl("bed", [0, y+.025+(.014 if j == 0 else .006), z], r, .08, D, axis="z", mode="sub", repeat=lin(4, 1, 1, .128, 0, 0))]))
        wood.append(bx(f"side{i}", .272, .302, y-.035, y+.01, -.12, .12, D, round=.005, mirror="x"))
    return "Wine rack: four posts and three tiers of rails scalloped to cradle bottles, empty", [layer("Wood", "lumber", wood)], {"setting": ["home", "kitchen"]}


@piece("tv_stand")
def tv_stand():
    # 1.40 wide, .57 high, .45 deep: a door at each end, two open shelves in the middle
    W, D, L_, I = "#a98360", "#8c6a4a", "#b89370", "#3f3a36"
    body = [bx("top", -.70, .70, .53, .57, -.225, .235, L_, round=.006),
            bx("leg", .625, .675, 0, .535, .155, .205, W, round=.006, mirror="xz"),
            bx("floor", -.66, .66, .09, .13, -.195, .185, W), bx("back", -.64, .64, .1, .535, -.205, -.19, D),
            bx("end", .632, .66, .12, .535, -.17, .17, D, mirror="x"), bx("wall", .222, .252, .12, .535, -.19, .185, W, mirror="x"),
            bx("shelf", -.23, .23, .315, .342, -.19, .18, W), bx("apron", -.63, .63, .495, .535, .165, .19, W),
            bx("low", -.63, .63, .088, .13, .165, .19, W),
            grp("side_frame", [bx("s", .655, .675, .10, .15, -.16, .16, W), bx("m", .655, .675, .46, .53, -.16, .16, W)], mirror="x")]
    L = [door("l", -.625, -.254, .133, .492, .20, W)]; R = [door("r", .254, .625, .133, .492, .20, W)]
    hl = [pull("h", 0, 0, 0, .09, I)]
    lay = [layer("Wood", "oak", body), layer("Wood_door_l", "oak", L), layer("Wood_door_r", "oak", R),
           layer("Iron_door_l", "iron", [grp("h", hl, at=[-.282, .33, .199], rotate=[0, 0, 90])]), layer("Iron_door_r", "iron", [grp("h", hl, at=[.282, .33, .199], rotate=[0, 0, 90])])]
    return "TV stand: a low wooden unit with a panelled door at each end and two open shelves between", lay, \
        {"setting": ["home"], "parts": {"door_l": part(["Wood_door_l", "Iron_door_l"], "hinge", [-.625, .31, .19], [0, 1, 0]), "door_r": part(["Wood_door_r", "Iron_door_r"], "hinge", [.625, .31, .19], [0, 1, 0])}}


@piece("entertainment_center")
def center():
    # wall unit 2.5 wide, 1.85 high, .48 deep: a low bench with drawers, two shelf towers with low doors, a bridge above the screen's place
    W, D, L_, I = "#a98360", "#8c6a4a", "#b89370", "#3f3a36"
    body = [bx("plinth", -1.23, 1.23, 0, .08, -.21, .19, D),
            bx("base_floor", -1.23, 1.23, .07, .10, -.22, .22, W), bx("base_top", -.74, .74, .52, .56, -.22, .25, L_, round=.005),
            bx("base_back", -.73, .73, .09, .53, -.22, -.205, D), bx("base_wall", .24, .27, .09, .53, -.21, .22, W, mirror="x"),
            bx("base_shelf", .26, .73, .30, .325, -.21, .21, W, mirror="x"), bx("mid_shelf", -.25, .25, .34, .37, -.21, .21, W),
            bx("back", -.74, .74, .55, 1.80, -.22, -.205, D),
            bx("bridge", -.74, .74, 1.45, 1.48, -.21, .12, W), bx("bridge_top", -.74, .74, 1.77, 1.80, -.21, .14, W),
            bx("divider", .235, .26, 1.47, 1.78, -.21, .11, W, mirror="x")]
    tower = [bx("outer", 1.20, 1.235, .08, 1.82, -.22, .22, W), bx("inner", .73, .765, .08, 1.82, -.22, .22, W),
             bx("tback", .75, 1.21, .09, 1.81, -.22, -.205, D), bx("cap", .71, 1.255, 1.81, 1.86, -.23, .25, L_, round=.006),
             bx("shelf", .75, 1.21, .70, .73, -.21, .21, W, repeat=lin(1, 1, 1, 0, 0, 0)), bx("shelf2", .75, 1.21, 1.06, 1.09, -.21, .21, W), bx("shelf3", .75, 1.21, 1.43, 1.46, -.21, .21, W)]
    body.append(grp("tower", tower, mirror="x"))
    lay = [layer("Wood", "oak", body)]; parts = {}
    for n, s in (("l", -1), ("r", 1)):
        x0, x1 = sorted((s*.768, s*1.197))
        lay += [layer(f"Wood_door_{n}", "oak", [door("d", x0, x1, .103, .695, .225, W)]),
                layer(f"Iron_door_{n}", "iron", [grp("h", [pull("p", 0, 0, 0, .10, I)], at=[s*.80, .48, .224], rotate=[0, 0, 90])])]
        parts[f"door_{n}"] = part([f"Wood_door_{n}", f"Iron_door_{n}"], "hinge", [s*1.197, .4, .215], [0, 1, 0])
    drawer = [bx("front", -.237, .237, .103, .337, .20, .225, L_, round=.005), bx("box", -.225, .225, .115, .30, -.18, .205, D), bx("hollow", -.21, .21, .13, .4, -.165, .19, D, mode="sub")]
    lay += [layer("Wood_drawer", "oak", drawer, hollow=True), layer("Iron_drawer", "iron", [pull("p", 0, .23, .224, .14, I)])]
    parts["drawer"] = part(["Wood_drawer", "Iron_drawer"], "slide", [0, .22, .22], [0, 0, 1])
    return "Entertainment center: a wide wooden wall unit with a low bench, shelf towers with doors and a bridge over the screen's place, empty", lay, {"setting": ["home"], "parts": parts}


@piece("locker")
def locker():
    # two door steel locker .76 wide, 1.80 high, .45 deep on short legs
    G, D, H = "#a4a89d", "#868b81", "#c6c9c2"
    body = [bx("shell", -.38, .38, .12, 1.80, -.22, .20, G, round=.008), bx("in_l", -.355, -.012, .145, 1.775, -.205, .3, D, mode="sub"),
            bx("in_r", .012, .355, .145, 1.775, -.205, .3, D, mode="sub"),
            bx("leg", .335, .38, 0, .13, .155, .20, G, round=.004, mirror="x"), bx("leg_b", .335, .38, 0, .13, -.22, -.175, G, round=.004, mirror="x"),
            bx("shelf", -.36, .36, 1.45, 1.465, -.21, .17, D)]
    lay = [layer("Steel", "steel", body, hollow=True, finish="painted")]; parts = {}
    for n, s in (("l", -1), ("r", 1)):
        cx = s*.184
        d = [bx("slab", cx-.168, cx+.168, .148, 1.772, .188, .212, G, round=.005),
             grp("vents", [bx("slot", cx-.085, cx+.085, -.013, .013, .200, .25, D, round=.005)], at=[0, 1.55, 0], mode="sub", repeat=lin(1, 5, 1, 0, .05, 0)),
             grp("vents_low", [bx("slot", cx-.085, cx+.085, -.013, .013, .200, .25, D, round=.005)], at=[0, .34, 0], mode="sub", repeat=lin(1, 5, 1, 0, .05, 0)),
             grp("louvres", [bx("lip", cx-.085, cx+.085, 0, .012, .196, .214, H, round=.004)], at=[0, 1.553, 0], repeat=lin(1, 5, 1, 0, .05, 0)),
             grp("louvres_low", [bx("lip", cx-.085, cx+.085, 0, .012, .196, .214, H, round=.004)], at=[0, .343, 0], repeat=lin(1, 5, 1, 0, .05, 0))]
        hx = s*.06
        h = [bx("plate", hx-.022, hx+.022, .93, 1.08, .208, .222, H, round=.006), bx("cup", hx-.012, hx+.012, .96, 1.05, .214, .25, H, mode="sub", round=.004),
             bx("latch", hx-.006, hx+.006, .975, 1.035, .210, .232, H, round=.004), bx("tag", cx-.045, cx+.045, 1.69, 1.73, .208, .218, H, round=.003)]
        lay += [layer(f"Steel_door_{n}", "steel", d, finish="painted"), layer(f"Stainless_{n}", "stainless_steel", h)]
        parts[f"door_{n}"] = part([f"Steel_door_{n}", f"Stainless_{n}"], "hinge", [s*.355, .96, .20], [0, 1, 0])
    return "Locker: two tall steel doors with vent slots, handles and label plates, on short legs", lay, {"setting": ["school"], "parts": parts}


@piece("vanity_table")
def vanity():
    # 1.0 wide, .45 deep, table top at .76, arched mirror to 1.45
    W, D, B = "#c4b8a8", "#ab9d8c", "#a8854f"
    body = [bx("top", -.52, .52, .735, .765, -.23, .24, W, round=.01),
            bx("case", -.47, .47, .60, .74, -.20, .19, W, round=.006),
            bx("hole_m", -.165, .165, .625, .718, -.17, .3, D, mode="sub"), bx("hole_s", .195, .435, .625, .718, -.17, .3, D, mode="sub", mirror="x")]
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx*.445, sz*.175
            body.append(spl(f"leg{sx}{sz}", [[x, .65, z, .034], [x+sx*.022, .50, z+sz*.012, .027], [x-sx*.008, .20, z-sz*.004, .014], [x+sx*.022, .018, z+sz*.012, .018]], W))
    body.append(bx("corner", .43, .47, .60, .74, .15, .19, W, round=.008, mirror="xz"))
    little = [bx("case", .245, .46, .76, .87, -.20, -.03, W, round=.004), bx("hole", .262, .443, .777, .853, -.17, .0, D, mode="sub"), bx("lid", .235, .47, .865, .882, -.21, -.015, W, round=.006)]
    body.append(grp("little", little, mirror="x"))
    body.append(grp("posts", [bx("p", .212, .245, .76, 1.12, -.165, -.130, W, round=.008), ball("cap", [.228, 1.135, -.147], .044, W),
                              spl("brace", [[.228, 1.05, -.147, .012], [.255, .95, -.147, .017], [.30, .875, -.147, .022]], W),
                              rod("pin", [.19, 1.10, -.147], [.228, 1.10, -.147], .009, B)], mirror="x"))
    body.append(bx("rail", -.23, .23, .76, .83, -.165, -.135, W, round=.006))
    def arch(n, g, z0, z1, c, **k):
        return grp(n, [bx("low", -.195+g, .195-g, .84+g, 1.34, z0, z1, c, round=.004), EC("top", [0, 1.34, (z0+z1)/2], [.27-g*2, z1-z0, .22-g*2], c, rotate=[0, 0, 0]) if False else
                       cyl("top", [0, 1.245, (z0+z1)/2], .195-g, z1-z0, c, axis="z")], **k)
    frame = [arch("frame", 0, -.165, -.130, W), arch("sink", .034, -.14, -.05, D, mode="sub")]
    body.append(grp("mirror_frame", frame))
    body.append(bx("foot_bar", -.19, .19, .822, .850, -.165, -.128, W, round=.006))
    glass = [arch("glass", .032, -.146, -.137, "#dfe8ee")]
    lay = [layer("Wood", "lumber", body, finish="painted"), layer("Mirror", "mirror_glass", glass)]; parts = {}
    for n, x0, x1, y0, y1, z in (("m", -.163, .163, .627, .716, .205), ("l", -.433, -.197, .627, .716, .205), ("r", .197, .433, .627, .716, .205),
                                 ("top_l", -.441, -.264, .779, .851, -.012), ("top_r", .264, .441, .779, .851, -.012)):
        cx = (x0+x1)/2; deep = .10 if "top" in n else .31
        d = [bx("front", x0, x1, y0, y1, z-.022, z, W, round=.005), bx("tray", x0+.008, x1-.008, y0+.005, y1-.01, z-deep, z-.015, D),
             bx("hollow", x0+.02, x1-.02, y0+.017, y1+.1, z-deep+.012, z-.03, D, mode="sub")]
        lay += [layer(f"Wood_drawer_{n}", "lumber", d, finish="painted", hollow=True), layer(f"Brass_{n}", "brass", [knob("k", cx, (y0+y1)/2, z-.004, B, .013)])]
        parts[f"drawer_{n}"] = part([f"Wood_drawer_{n}", f"Brass_{n}"], "slide", [cx, (y0+y1)/2, z], [0, 0, 1])
    return "Vanity table: curved legs, three drawers, two little drawer boxes and an arched mirror between posts", lay, {"setting": ["home"], "parts": parts}


@piece("kitchen_island")
def island():
    # 1.25 wide, .92 high, .75 deep: butcher block top, two drawers, a cupboard between slatted shelves
    W, D, T, T2, B = "#c2bdae", "#a7a294", "#c48b50", "#b27a42", "#9c7a4a"
    top = [bx("slab", -.66, .66, .865, .925, -.39, .39, T, round=.008),
           grp("staves", [bx("l", -.7, .7, .84, .95, -.0015, .0015, T2)], mode="seam", blend=.003, repeat=lin(1, 1, 7, 0, 0, .10))]
    body = [bx("leg", .545, .615, 0, .87, .275, .345, W, round=.008, mirror="xz"),
            bx("apron_side", .56, .595, .70, .87, -.29, .29, W, mirror="x"), bx("apron_back", -.56, .56, .70, .87, -.33, -.30, W),
            bx("under", -.56, .56, .70, .72, -.30, .31, D), bx("rail_f", -.56, .56, .70, .727, .295, .33, W), bx("rail_top", -.56, .56, .84, .87, .295, .33, W),
            bx("mid", -.015, .015, .72, .86, .295, .33, W),
            grp("cup", [bx("case", -.24, .14, .16, .70, -.31, .30, W, round=.004), bx("hole", -.215, .115, .19, .675, -.285, .4, D, mode="sub"), bx("shelf", -.22, .12, .42, .44, -.29, .25, D)])]
    low = [bx("rail", -.57, .57, .14, .19, .29, .33, W, round=.004, mirror="z"), bx("end", .55, .59, .14, .19, -.30, .30, W, mirror="x"),
           bx("slat", -.57, .57, .165, .185, -.022, .022, D, round=.004, repeat=lin(1, 1, 8, 0, 0, .077))]
    body.append(grp("low", low))
    mid = [bx("rail", .13, .57, .44, .475, .28, .32, W, round=.004), bx("back", .13, .57, .44, .475, -.32, -.28, W), bx("slat", .13, .565, .455, .473, -.022, .022, D, round=.004, repeat=lin(1, 1, 7, 0, 0, .085))]
    body.append(grp("mid_r", mid))
    body.append(grp("mid_l", [bx("board", -.565, -.23, .44, .47, -.31, .31, D, round=.005)]))
    lay = [layer("Wood_top", "lumber", top, finish="varnished"), layer("Wood", "lumber", body, finish="painted")]; parts = {}
    lay += [layer("Wood_door", "lumber", [door("d", -.212, .112, .193, .672, .318, W, f=.045)], finish="painted"), layer("Brass_door", "brass", [knob("k", .08, .45, .316, B)])]
    parts["door"] = part(["Wood_door", "Brass_door"], "hinge", [-.212, .43, .31], [0, 1, 0])
    for n, s in (("l", -1), ("r", 1)):
        x0, x1 = sorted((s*.018, s*.542)); cx = (x0+x1)/2
        d = [bx("front", x0, x1, .73, .837, .315, .34, W, round=.005), bx("tray", x0+.01, x1-.01, .735, .825, -.22, .32, D), bx("hollow", x0+.025, x1-.025, .75, .9, -.205, .305, D, mode="sub")]
        lay += [layer(f"Wood_drawer_{n}", "lumber", d, finish="painted", hollow=True), layer(f"Brass_{n}", "brass", [pull("p", cx, .785, .338, .11, B)])]
        parts[f"drawer_{n}"] = part([f"Wood_drawer_{n}", f"Brass_{n}"], "slide", [cx, .785, .33], [0, 0, 1])
    return "Kitchen island: a butcher block top on painted legs, two drawers, a cupboard and slatted shelves", lay, {"setting": ["kitchen"], "parts": parts}


@piece("pantry_shelf")
def pantry():
    # chrome wire shelving .92 wide, 1.80 high, .40 deep: four posts, four wire shelves
    S_, D = "#b9bdc0", "#94999d"
    wire = [rod("post", [.44, .02, .18], [.44, 1.80, .18], .016, S_, mirror="xz"), cyl("foot", [.44, .012, .18], .022, .024, "#4c4e50", mirror="xz", round=.2),
            ball("cap", [.44, 1.80, .18], .038, S_, mirror="xz"),
            grp("notches", [cyl("n", [0, 0, 0], .019, .012, D, round=.2)], at=[.44, .92, .18], mirror="xz", repeat=lin(1, 17, 1, 0, .10, 0))]
    for i, y in enumerate((.17, .68, 1.19, 1.71)):
        shelf = [rod("front", [-.44, y, .185], [.44, y, .185], .010, S_, mirror="z"), rod("front_low", [-.44, y-.05, .185], [.44, y-.05, .185], .009, S_, mirror="z"),
                 rod("end", [.44, y, -.185], [.44, y, .185], .010, S_, mirror="x"), rod("end_low", [.44, y-.05, -.185], [.44, y-.05, .185], .009, S_, mirror="x"),
                 grp("wires", [rod("wire", [0, y+.002, -.185], [0, y+.002, .185], .009, D)], repeat=lin(19, 1, 1, .044, 0, 0)),
                 rod("mid", [-.44, y-.012, 0], [.44, y-.012, 0], .009, D),
                 grp("zig", [rod("a", [-.043, -.05, 0], [0, 0, 0], .009, S_), rod("b", [0, 0, 0], [.043, -.05, 0], .009, S_)], at=[0, y, .185], mirror="z", repeat=lin(10, 1, 1, .086, 0, 0)),
                 cyl("sleeve", [.44, y-.025, .18], .025, .075, D, mirror="xz", round=.15)]
        wire.append(grp(f"shelf{i}", shelf))
    return "Pantry shelf: chrome wire shelving, four posts and four shelves, empty", [layer("Steel", "steel", wire, hollow=True, finish="plated")], {"setting": ["kitchen", "home"]}


@piece("china_cabinet")
def china():
    # hutch 1.05 wide, 2.02 high, .48 deep: drawers and doors below, two glass doors over three shelves above
    W, D, L_, B = "#a4663a", "#87502c", "#c08a58", "#5a4332"
    base = [bx("case", -.50, .50, .10, .85, -.23, .20, W, round=.004), bx("hole", -.47, .47, .13, .62, -.205, .4, D, mode="sub"),
            bx("drawer_hole", .02, .47, .655, .815, -.19, .4, D, mode="sub", mirror="x"), bx("shelf", -.48, .48, .37, .39, -.21, .15, D),
            bx("counter", -.54, .54, .845, .885, -.24, .245, W, round=.012),
            grp("feet", [bx("apron", -.52, .52, 0, .115, -.23, .22, W, round=.008), cyl("arch", [0, -.055, 0], .12, .6, D, axis="z", mode="sub"),
                         bx("mid", -.33, .33, -.02, .045, -.3, .3, D, mode="sub"), cyl("end", [.33, -.03, 0], .075, .6, D, axis="z", mode="sub", mirror="x"),
                         bx("side", -.6, .6, -.02, .06, -.15, .14, D, mode="sub")])]
    upper = [bx("case", -.47, .47, .88, 1.93, -.23, .11, W, round=.004), bx("hole", -.435, .435, .91, 1.89, -.205, .3, L_, mode="sub"),
             bx("shelf", -.445, .445, 1.21, 1.235, -.21, .07, W), bx("shelf2", -.445, .445, 1.54, 1.565, -.21, .07, W),
             bx("crown1", -.50, .50, 1.92, 1.955, -.235, .14, D, round=.008), bx("crown2", -.53, .53, 1.95, 1.99, -.24, .165, W, round=.016), bx("crown3", -.555, .555, 1.985, 2.02, -.245, .19, W, round=.008)]
    lay = [layer("Wood", "lumber", base+upper, finish="varnished")]; parts = {}
    for n, s in (("l", -1), ("r", 1)):
        x0, x1 = sorted((s*.004, s*.468)); cx = (x0+x1)/2
        lay += [layer(f"Wood_door_low_{n}", "lumber", [door("d", x0, x1, .133, .617, .222, W)], finish="varnished"),
                layer(f"Iron_low_{n}", "iron", [knob("k", s*.035, .42, .220, B)])]
        parts[f"door_low_{n}"] = part([f"Wood_door_low_{n}", f"Iron_low_{n}"], "hinge", [s*.468, .375, .21], [0, 1, 0])
        d = [bx("front", x0+.02, x1-.006, .658, .812, .20, .222, W, round=.005), bx("tray", x0+.03, x1-.016, .665, .80, -.17, .205, D), bx("hollow", x0+.045, x1-.03, .68, .9, -.155, .19, D, mode="sub")]
        lay += [layer(f"Wood_drawer_{n}", "lumber", d, hollow=True), layer(f"Iron_drawer_{n}", "iron", [knob("k", cx, .735, .220, B)])]
        parts[f"drawer_{n}"] = part([f"Wood_drawer_{n}", f"Iron_drawer_{n}"], "slide", [cx, .735, .21], [0, 0, 1])
        u0, u1 = sorted((s*.003, s*.437))
        fr = [bx("slab", u0, u1, .913, 1.887, .108, .134, W, round=.004), bx("open", u0+.052, u1-.052, .97, 1.83, 0, .3, D, mode="sub"),
              bx("bar", u0+.04, u1-.04, 1.212, 1.232, .110, .130, W), bx("bar2", u0+.04, u1-.04, 1.542, 1.562, .110, .130, W)]
        lay += [layer(f"Wood_door_{n}", "lumber", fr, finish="varnished"), layer(f"Glass_{n}", "clear_glass", [bx("pane", u0+.045, u1-.045, .963, 1.837, .112, .122, "#cfe0e6")]),
                layer(f"Iron_{n}", "iron", [knob("k", s*.028, 1.36, .132, B)])]
        parts[f"door_{n}"] = part([f"Wood_door_{n}", f"Glass_{n}", f"Iron_{n}"], "hinge", [s*.437, 1.4, .12], [0, 1, 0])
    return "China cabinet: drawers and panelled doors below, glass doors over empty shelves and a moulded crown above", lay, {"setting": ["home"], "parts": parts}


@piece("cat_tree")
def cat_tree():
    # 1.42 m high on a .64 x .54 base: rope wound posts, a den with a round door, two high perches
    C, C2, R_, R2 = "#e2d2bb", "#c4b097", "#efdfb8", "#d8c597"
    def post(n, x, z, y0, y1, r=.045):
        k = int((y1-y0)/.022)
        return grp(n, [rod("core", [0, y0, 0], [0, y1, 0], r-.006, R2), cyl("turn", [0, 0, 0], r, .019, R_, round=.5, repeat=lin(1, k, 1, 0, .022, 0))] if False else
                   [rod("core", [0, y0, 0], [0, y1, 0], r-.006, R2), grp("turns", [cyl("turn", [0, 0, 0], r, .019, R_, round=.5)], at=[0, (y0+y1)/2, 0], repeat=lin(1, k, 1, 0, .022, 0))], at=[x, 0, z])
    plush = [bx("base", -.32, .32, 0, .055, -.27, .27, C, round=.022), bx("deck", -.29, .29, .39, .445, -.22, .22, C, round=.022)]
    rope = [post("p1", -.22, .15, .05, .40), post("p2", .22, .15, .05, .40), post("p3", -.22, -.15, .05, .40), post("p4", .0, -.15, .05, .40),
            post("p5", -.20, -.06, .44, .93), post("p6", .08, -.08, .74, 1.31)]
    den = [bx("box", -.05, .29, .44, .76, -.19, .15, C, round=.03), bx("hollow", -.022, .262, .468, .732, -.162, .122, C2, mode="sub"),
           grp("door", [cyl("top", [.075, .61, .15], .052, .12, C2, axis="z"), bx("low", .023, .127, .50, .61, .09, .21, C2)], at=[.12, 0, 0], mirror="x", mode="sub")]
    hem = [grp(f"hem{i}", [cyl("o", [0, .61, .148], .066, .018, C2, axis="z", round=.4), bx("low", -.066, .066, .485, .61, .139, .157, C2, round=.006),
                           cyl("i", [0, .61, .148], .052, .1, C2, axis="z", mode="sub"), bx("il", -.052, .052, .50, .61, .1, .2, C2, mode="sub")], at=[x, 0, 0]) for i, x in enumerate((.045, .195))]
    perch = [cyl("disc", [-.21, .945, -.06], .16, .045, C, round=.4),
             grp("tray", [cyl("o", [.08, 1.355, -.08], .17, .10, C, round=.45), cyl("i", [.08, 1.40, -.08], .13, .09, C2, mode="sub", round=.3),
                          bx("lip", -.05, .21, 1.375, 1.45, 0, .12, C, mode="sub", round=.02)]),
             cyl("pad", [.08, 1.362, -.08], .135, .02, C2, round=.4)]
    toy = [rod("string", [.215, 1.32, -.0], [.215, 1.17, -.0], .008, R2), ball("toy", [.215, 1.15, 0], .055, "#b56a5a")]
    return "Cat tree: rope wound posts, a plush den with an arched door, two high perches and a hanging ball", \
        [layer("Felt", "felt", plush+den+hem+perch, hollow=True), layer("Rope", "rope", rope+toy[:1]), layer("Wool_toy", "wool", toy[1:])], {"setting": ["home"]}


@piece("deck_chair")
def deck_chair():
    # folding wooden deck chair .66 wide, .98 high, 1.0 deep: two crossed frames and a prop, slats for seat and back
    W, D, B = "#b4743f", "#c89060", "#6b5a45"
    a0, a1, b0, b1 = (.02, .30), (.98, -.45), (.34, .48), (.02, -.36)
    wood = [bar("back_rail", .29, a0, a1, .035, .048, W, mirror="x"), bar("seat_rail", .255, b1, b0, .035, .048, W, mirror="x"),
            bar("prop", .325, (.60, -.155), (.02, -.55), .035, .042, W, mirror="x")]
    def at(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
    for i in range(10):   # back slats on the front face of the back rails
        y, z = at(a0, a1, .27+i*.075)
        wood.append(box(f"back{i}", P(0, y+.017, z+.022), [.55, .058, .018], D, rotate=[-38, 0, 0], round=.005))
    wood.append(box("headrail", P(0, a1[0]-.005, a1[1]), [.61, .05, .04], W, rotate=[-38, 0, 0], round=.014))
    for i in range(6):
        y, z = at(b1, b0, .63+i*.074)
        wood.append(box(f"seat{i}", P(0, y+.028, z-.008), [.545, .018, .052], D, rotate=[-21, 0, 0], round=.005))
    wood += [rod("front", [-.27, b0[0], b0[1]], [.27, b0[0], b0[1]], .022, W), rod("foot_a", [-.305, a0[0]+.004, a0[1]], [.305, a0[0]+.004, a0[1]], .019, W),
             rod("foot_b", [-.27, .022, -.34], [.27, .022, -.34], .019, W), rod("foot_c", [-.34, .022, -.546], [.34, .022, -.546], .019, W)]
    pins = [rod("pin", [.23, .204, .144], [.325, .204, .144], .012, B, mirror="x"), rod("pin2", [.27, .60, -.155], [.35, .60, -.155], .012, B, mirror="x")]
    return "Deck chair: crossed wooden frames with a prop, a slatted seat and reclining slatted back", [layer("Wood", "lumber", wood, finish="varnished"), layer("Iron", "iron", pins)], {"setting": ["garden"]}


@piece("lawn_chair")
def lawn_chair():
    # folding lawn chair .62 wide, .92 high: aluminium tube loops, woven webbing, white arm rests
    A, W, T, C = "#b7bcbf", "#ece9df", "#b9a280", "#e2d9c3"
    r = .013
    tube = [bent("front", [(.29, .635, .17), (.29, .015, .31), (-.29, .015, .31), (-.29, .635, .17)], r, A, f=.07),
            bent("rear", [(.265, .42, .21), (.265, .015, -.29), (-.265, .015, -.29), (-.265, .42, .21)], r, A, f=.07),
            bent("seat", [(.245, .42, -.19), (.245, .42, .23), (-.245, .42, .23), (-.245, .42, -.19), (.245, .42, -.19)], r, A, f=.04),
            bent("back", [(.245, .39, -.17), (.245, .91, -.34), (-.245, .91, -.34), (-.245, .39, -.17)], r, A, f=.07),
            rod("pivot", [.24, .42, -.19], [.295, .42, -.19], .009, A, mirror="x"), rod("link", [.29, .42, .21], [.262, .42, .21], .009, A, mirror="x"),
            rod("stay", [.292, .42, -.19], [.29, .62, -.245], .011, A, mirror="x"), rod("stay2", [.265, .42, .21], [.29, .43, .217], .012, A, mirror="x")]
    arms = [box("arm", [.29, .645, -.03], [.055, .03, .50], W, round=.012, mirror="x")]
    tube.append(rod("armjoin", [.243, .63, -.25], [.29, .64, -.25], .011, A, mirror="x"))
    seat_t = [bx("v", -.026, .026, .428, .437, -.19, .23, T, repeat=lin(4, 1, 1, .122, 0, 0))]
    seat_c = [bx("h", -.245, .245, .431, .441, -.022, .022, C, repeat=lin(1, 1, 5, 0, 0, .082))]
    for s in seat_c: seat_c = [grp("sh", [s], at=[0, 0, .02])]
    lean = math.degrees(math.atan2(.17, .52))
    def onback(n, q): return grp(n, [q], at=[0, .39, -.17], rotate=[round(-lean, 3), 0, 0])
    back_t = onback("bv", bx("v", -.026, .026, .09, .545, -.004, .005, T, repeat=lin(4, 1, 1, .122, 0, 0)))
    back_c = [onback("bh", grp("hh", [bx("h", -.245, .245, -.024, .024, -.001, .009, C, repeat=lin(1, 5, 1, 0, .085, 0))], at=[0, .325, 0]))]
    over = [onback("weave", grp("chk", [bx("k", -.026, .026, -.024, .024, .003, .012, T, repeat=lin(2, 3, 1, .244, .17, 0))], at=[-.061, .325, 0])),
            grp("chk_s", [bx("k", -.026, .026, .434, .444, -.022, .022, T, repeat=lin(2, 1, 3, .244, 0, .164))], at=[-.061, 0, .02])]
    return "Lawn chair: folding aluminium tube frame, woven webbing seat and back, white arm rests", \
        [layer("Aluminium", "aluminium", tube, hollow=True), layer("Plastic", "plastic", arms), layer("Cloth_tan", "canvas", seat_t+[back_t]+over), layer("Cloth_cream", "canvas", seat_c+back_c)], {"setting": ["garden"]}


@piece("wheat_field_patch")
def wheat():
    # 1.5 m square of soil, wheat 90 cm high: two leaning clumps set in two grids half a step apart
    G, G2, S1 = "#e9bc55", "#f6d478", "#d9ab50"
    ear = [[.006, 0], [.023, .012], [.013, .027], [.026, .042], [.014, .058], [.025, .073], [.013, .089], [.021, .103], [.010, .116], [.015, .127], [.004, .145]]
    def clump(n, stalks):
        kids = []
        for i, (bx_, bz, tx, tz, h) in enumerate(stalks):
            mid = [bx_+(tx-bx_)*.3, .09+h*.55, bz+(tz-bz)*.3]; top = [tx, .09+h, tz]
            lx, lz = (tx-mid[0])/(top[1]-mid[1]), (tz-mid[2])/(top[1]-mid[1])
            turn = [round(math.degrees(math.atan(lz))*1.3, 2), 0, round(-math.degrees(math.atan(lx))*1.3, 2)]
            kids += [rod(f"a{i}", [bx_, .08, bz], top, .0085, S1, round_=1),
                     grp(f"ear{i}", [lathe("e", [0, 0, 0], ear, G2 if i % 2 else G), rod("awn1", [.008, .09, 0], [.040, .220, .008], .0078, G2, round_=1),
                                     rod("awn2", [-.006, .11, 0], [-.026, .228, -.012], .0078, G2, round_=1)], at=P(*top), rotate=turn)]
        return kids
    A = clump("a", [(-.02, -.02, -.085, -.04, .66), (.02, -.01, .08, -.065, .60), (0, .02, -.02, .085, .70), (.01, 0, .06, .05, .54)])
    B = clump("b", [(-.01, .01, -.075, .055, .57), (.02, .01, .085, .02, .68), (0, -.02, .0, -.08, .63), (-.01, 0, -.04, -.02, .73)])
    straw = [grp("grid_a", A, repeat=lin(5, 1, 5, .29, 0, .29)), grp("grid_b", [grp("b", B)], repeat=lin(4, 1, 4, .29, 0, .29)),
             bx("mat", -.69, .69, .07, .10, -.69, .69, "#c59a4c", round=.015),
             grp("tufts", [E("t", [-.04, .10, -.02], [.14, .05, .05], "#d2a752", rotate=[0, 35, 0]), E("u", [.05, .098, .045], [.12, .045, .045], "#b88e43", rotate=[0, -50, 0])], repeat=lin(5, 1, 5, .28, 0, .28))]
    soil = [bx("bed", -.75, .75, 0, .075, -.75, .75, "#7a5232", round=.018),
            grp("furrows", [bx("g", -.008, .008, .035, .2, -.8, .8, "#5f3e25")], mode="sub", repeat=lin(13, 1, 1, .11, 0, 0)),
            grp("clods", [E("c", [0, .03, .745], [.09, .045, .04], "#6b4529"), E("d", [.07, .045, .742], [.06, .035, .035], "#8a603c")], repeat=lin(8, 1, 1, .185, 0, 0), mirror="z")]
    return "A square patch of ripe wheat: a dense stand of bearded ears on a bed of soil", \
        [layer("Soil", "soil", soil), layer("Straw", "straw", straw, hollow=True)], {"setting": ["farm", "field"]}


@piece("schnitzel")
def schnitzel():
    # plate 27 cm, a crumbed cutlet 19 x 13 cm, 17 mm thick, ragged wavy edge, lemon wedge and parsley
    C, L_, D = "#d48a26", "#eaaa42", "#b96f1c"
    r = random.Random(8)
    cx, cz = -.008, .016
    lobes = [(cx, cz, .150, .098, 0, 0)]
    for i in range(17):
        q = i*360/17+r.uniform(-6, 6); k = r.uniform(.80, 1.12)
        lobes.append((cx+.068*k*cs(q), cz+.043*k*sn(q), r.uniform(.036, .056), r.uniform(.030, .044), -q+r.uniform(-25, 25), .003 if i in (3, 4, 11) else 0))
    def shape(n, grow, y0, y1, c, rnd, **k):
        return grp(n, [EC(f"o{i}", [x, (y0+y1)/2+up_, z], [w+grow, y1-y0, d+grow], c, rotate=[0, a, 0], round=rnd, blend=.004 if i else 0) for i, (x, z, w, d, a, up_) in enumerate(lobes)], **k)
    meat = [shape("body", 0, .0072, .0222, C, .006)]
    crumbs = []
    for j, (ang, step, w, h, d, c, y) in enumerate(((17, .0165, .0078, .0042, .0062, L_, .0218), (41, .0185, .0052, .0040, .0050, L_, .0226), (64, .0175, .0095, .0048, .0070, C, .0210),
                                                    (103, .0205, .0060, .0040, .0078, C, .0222), (131, .0215, .0068, .0042, .0055, D, .0218), (158, .0235, .0050, .0038, .0046, D, .0224))):
        n = int(.21/step) | 1
        lump = {"name": "lump", "brush": "cube", "at": P(cx+r.uniform(-.004, .004), y, cz+r.uniform(-.004, .004)), "size": [w, h, d], "color": c, "round": .0012, "blend": 0,
                "rotate": [0, ang, 0], "repeat": lin(n, 1, n, step, 0, step*.87)}
        crumbs.append(grp(f"crumbs{j}", [lump, shape("keep", .005, .012, .0285, c, .002, mode="intersect")]))
    def lemon():
        o = [grp("rind", [E("skin", [0, 0, 0], [.074, .054, .054], "#f2c92a"), bx("half", -.1, .1, 0, .1, -.1, .1, "#f2c92a", mode="sub", blend=.002)])]
        o += [grp("pith", [E("a", [0, .0006, 0], [.065, .045, .045], "#f8efbc"), bx("h", -.1, .1, .0016, .1, -.1, .1, "#f8efbc", mode="sub"), bx("l", -.1, .1, -.1, -.003, -.1, .1, "#f8efbc", mode="sub")]),
              grp("flesh", [E("a", [0, .0016, 0], [.057, .039, .039], "#f7d94e"), bx("h", -.1, .1, .0028, .1, -.1, .1, "#f7d94e", mode="sub"), bx("l", -.1, .1, -.1, -.002, -.1, .1, "#f7d94e", mode="sub")])]
        return o+[box(f"rib{i}", [0, .0025, 0], [.0028, .0028, .036], "#fbf1b4", rotate=[0, q, 0]) for i, q in enumerate((-55, 0, 55))]
    lem = [grp("wedge", [grp("turn", lemon(), rotate=[48, 0, 0])], at=[.064, .031, -.060], rotate=[0, -28, 0]), E("seat", [.064, .013, -.064], [.03, .016, .018], "#f2c92a")]
    pars = []
    for i, (x, z, a, s) in enumerate(((-.040, -.058, 100, 1.2), (-.010, -.068, 68, 1.1), (-.070, -.042, 140, 1.0), (-.028, -.074, 95, .95))):
        pars.append(leaf(f"par{i}", [x*.6, .0165+i*.0012, z*.55], a, 7, .060*s, [(.5, 0, 1.0, .55, 0)] + [(px, sg*.24, .42, .30, -sg*40) for px in (.42, .66) for sg in (1, -1)], ["#4f8f2e", "#62a337"][i % 2], .0036, R=1.0))
    for i, (a, s) in enumerate(((20, 1.0), (170, .85), (-80, .7))):
        pars.append(leaf(f"top{i}", [.000, .0262+i*.0006, .020], a, 6, .028*s, [(.5, 0, 1.0, .66, 0)], ["#5ea83a", "#4f9a30"][i % 2], .003, R=1.0, up=True))
    return "Schnitzel: a golden crumbed cutlet with a ragged wavy edge, a lemon wedge and parsley on a plate", \
        [layer("Ceramic", "ceramic", plate(.135), finish="glazed"), layer("Pork", "pork", [grp("meat", meat+crumbs)], rough=.7), layer("Fruit", "fruit", lem, rough=.35), layer("Herb", "herb", pars)], \
        {"mount": "surface", "setting": ["kitchen", "dining"]}


run(__file__)
