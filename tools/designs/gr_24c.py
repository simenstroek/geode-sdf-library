"""Grow sheet 24, rows 5 to 6: bins, bathroom bits, water heater and power tools."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

def lx(n, at, prof, c, **k): return lathe(n, at, prof, c, rotate=[0, 0, -90], **k)     # profile runs towards +x
def lz(n, at, prof, c, **k): return lathe(n, at, prof, c, rotate=[90, 0, 0], **k)      # profile runs towards +z
def cz(n, at, r, h, c, **k): return cyl(n, at, r, h, c, rotate=[90, 0, 0], **k)
def cx(n, at, r, h, c, **k): return cyl(n, at, r, h, c, rotate=[0, 0, 90], **k)
DARK, GREY, LIGHT, METAL, BLACK = "#5c6066", "#a2a7ad", "#c4c8cd", "#d2d6da", "#494c52"


@piece("vacuum_robot")
def vacuum_robot():
    # 35 cm across, 10 cm high
    body = [lathe("body", [0, 0, 0], [[.140, .010], [.164, .018], [.170, .030], [.170, .074], [.162, .084], [.150, .086]], DARK),
            grp("band", [torus("g", [0, .050, 0], .171, .0025, DARK)], mode="sub"),
            grp("split", [bx("s", .128, .18, .02, .09, -.004, .0, DARK)], mode="sub", mirror="x"),
            bx("slot", -.075, .075, .030, .052, .150, .19, BLACK, mode="sub", round=.3)]
    top = [lathe("plate", [0, 0, 0], [[.148, .082], [.148, .090], [.142, .093]], "#aab0b6"),
           grp("groove", [torus("g", [0, .093, 0], .122, .002, DARK)], mode="sub"),
           bx("strip", -.030, .030, .090, .095, -.148, -.062, BLACK, round=.3)]
    lidar = [lathe("puck", [0, 0, 0], [[.060, .090], [.058, .106], [.052, .109]], BLACK), lathe("cap", [0, 0, 0], [[.044, .106], [.044, .114], [.038, .117]], GREY),
             cyl("button", [0, .096, -.105], .012, .006, LIGHT, round=.3)]
    def brush(sg, n):
        hub = [cyl("hub", [sg*.125, .009, .100], .016, .012, BLACK)]
        for a in (10, 130, 250):
            hub.append(rod("arm", [sg*.125, .006, .100], [sg*.125+.068*cs(a), .005, .100+.068*sn(a)], .0042, BLACK, round_=1))
        hub.append(rod("post", [sg*.125, .009, .100], [sg*.118, .030, .095], .006, BLACK))
        return layer(f"Plastic_brush_{n}", "plastic", hub)
    return "Round vacuum robot 35 cm: dark body with bumper band, grey top plate, laser puck, two side brushes", [layer("Plastic", "plastic", body), layer("Plastic_top", "plastic", top, rough=.25, metal=.3), layer("Plastic_lidar", "plastic", lidar), brush(1, 1), brush(-1, 2)], {
        "setting": ["home"], "parts": {f"brush_{n}": part([f"Plastic_brush_{n}"], "spin", [sg*.125, .009, .100], [0, 1, 0]) for n, sg in ((1, 1), (2, -1))}}


@piece("garbage_bag")
def garbage_bag():
    # full bag 58 cm wide, 74 cm high, tied
    C = "#666d77"
    pr = [[.245, 0], [.285, .035], [.275, .13], [.250, .28], [.225, .42], [.170, .52], [.085, .585], [.036, .62]]
    def R(y):
        for (r0, h0), (r1, h1) in zip(pr, pr[1:]):
            if h0 <= y <= h1: return r0+(r1-r0)*(y-h0)/(h1-h0)
        return pr[-1][0]
    def on(a, y, d=0): return [(R(y)+d)*sn(a), y, (R(y)+d)*cs(a)*.88]
    body = [lathe("sack", [0, 0, 0], pr, C)]
    for a, s in ((35, .07), (-48, .06), (130, .065), (-140, .07), (88, .05), (-95, .05)):
        body.append(ball("corner", [.235*sn(a), .045, .215*cs(a)], [.16, .09, .16], C, blend=.07))
    sq = [grp("squash", body)]
    # folds: sharp at one end and dying away at the other, fanning from the knot and from the floor
    def crease(n, pts, r0, r1, depth): 
        p = [on(a, y, d) for a, y, d in pts]
        return spl(n, [[*p[0], r0], [*p[1], (r0+r1)/2], [*p[2], r1]], C, mode="sub", blend=.035)
    for i, a in enumerate(range(0, 360, 30)):
        y1 = (.30, .42, .36)[i % 3]; t = (10, -8, 6, -12)[i % 4]
        sq.append(crease("c", [(a, .605, .0), (a+t*.3, (.60+y1)/2, .012), (a+t, y1, .030)], .022, .006, 0))
    for a, t in ((15, 22), (-40, -18), (75, 14), (-100, 20), (150, -15), (-160, 18)):
        sq.append(crease("f", [(a, .02, .016), (a+t*.5, .11, .018), (a+t, .21, .034)], .022, .006, 0))
    tie = [torus("tie", [0, .622, 0], .030, .016, C, blend=.008), cyl("neck", [0, .63, 0], .030, .05, C)]
    ears = grp("ears", [grp("ear", [ball("petal", [0, .072, 0], [.090+.016*(i % 2), .160, .030], C, blend=.006), box("tip", [.03, .160, 0], [.07, .060, .08], C, rotate=[0, 0, 38], mode="sub")],
                        at=[0, .625, 0], rotate=[0, 51*i, 0] if False else [0, 51*i, -(28+9*(i % 3))], blend=.006) for i in range(7)], blend=0)
    return "Tied full garbage bag 75 cm high: slumped wide foot, creases fanning from the knot, gathered ears", [layer("Plastic", "plastic", sq+tie+[ears], rough=.22, hollow=True)], {"setting": ["home", "street"]}


def taper(n, y0, y1, w0, w1, d0, d1, c, z=0, **k):
    """Box wider at the top: widths w0, depth d0 at y0 and w1, d1 at y1."""
    return box(n, [0, (y0+y1)/2, z], [w1, y1-y0, d1], c, cone=1-(w0/w1+d0/d1)/2, rotate=[180, 0, 0], **k)

@piece("recycling_bin")
def recycling_bin():
    # open bin 36 x 30 cm, 46 cm high
    C, D = "#37a0c9", "#2b84a8"
    body = grp("bin", [taper("outer", 0, .44, .28, .350, .23, .29, C, round=.25),
                       taper("hollow", .012, .50, .264, .349, .214, .289, D, mode="sub", round=.22)])
    rim = grp("rim", [bx("lip", -.190, .190, .430, .462, -.160, .160, C, round=.35), bx("open", -.165, .165, .38, .50, -.135, .135, D, mode="sub", round=.12)])
    ribs = grp("ribs", [bx("rib", .160, .180, .385, .432, .060, .072, C, mirror="z")], mirror="x")
    return "Open recycling bin 46 cm: tapered blue tub with a rolled rim and two ribs on each side", [layer("Plastic", "plastic", [body, rim, ribs], hollow=True)], {"setting": ["home", "office"], "aka": []}


@piece("wheelie_bin")
def wheelie_bin():
    # 240 l bin: 62 cm wide, 107 cm high, 74 cm deep
    C, D, L = "#a6abb0", "#868b90", "#babfc4"
    body = [grp("tub", [taper("outer", 0, .945, .46, .56, .50, .64, C, round=.09),
                        bx("recess", -.135, .135, .05, .68, .235, .40, D, mode="sub", round=.12),
                        grp("feet", [bx("f", .15, .25, -.05, .05, .21, .4, C)], mode="sub", mirror="x"),
                        taper("hollow", .03, 1.0, .42, .545, .46, .625, D, mode="sub", round=.08)]),
            bx("recess_back", -.14, .14, .04, .68, .20, .236, D),
            bx("rim", -.295, .295, .915, .950, -.335, .335, C, round=.3),
            grp("webs", [bx("web", .12, .14, .86, .93, .30, .345, C)], mirror="x"),
            grp("lugs", [bx("lug", .19, .23, .90, 1.01, -.37, -.30, C, round=.2)], mirror="x"),
            rod("handle", [-.25, .985, -.368], [.25, .985, -.368], .018, C)]
    body[-2]["mode"] = "add"
    bar = [rod("bar", [-.145, .60, .29], [.145, .60, .29], .016, METAL), grp("ends", [bx("end", .12, .155, .575, .625, .225, .30, METAL, round=.2)], mirror="x")]
    lid = [bx("slab", -.31, .31, .948, .990, -.335, .355, L, round=.35), bx("panel", -.22, .22, .975, 1.030, -.24, .27, L, round=.25),
           bx("front_lip", -.18, .18, .925, .965, .33, .368, L, round=.3), grp("hinge", [cx("barrel", [.21, .985, -.345], .022, .07, L)], mirror="x")]
    def wheel(sg, n):
        return layer(f"Rubber_wheel_{n}", "rubber", [cx("tyre", [sg*.285, .10, -.285], .10, .065, BLACK, round=.25), cx("dish", [sg*.32, .10, -.285], .062, .03, BLACK, mode="sub"),
                     cx("hub", [sg*.31, .10, -.285], .026, .03, DARK)] + [box("spoke", [sg*.309, .10, -.285], [.014, .13, .018], DARK, rotate=[a, 0, 0]) for a in (0, 60, 120)])
    axle = [rod("axle", [-.29, .10, -.285], [.29, .10, -.285], .013, METAL)]
    return "Wheelie bin 107 cm: tapered grey tub with front grip bar, hinged lid with raised panel, push handle, two wheels", [layer("Plastic", "plastic", body, hollow=True), layer("Plastic_lid", "plastic", lid), layer("Steel", "steel", bar+axle), wheel(1, 1), wheel(-1, 2)], {
        "setting": ["street", "home"], "parts": {"lid": part(["Plastic_lid"], "hinge", [0, .985, -.345], [1, 0, 0]), **{f"wheel_{n}": part([f"Rubber_wheel_{n}"], "spin", [sg*.285, .10, -.285], [1, 0, 0]) for n, sg in ((1, 1), (2, -1))}}}


@piece("rubber_gloves")
def rubber_gloves():
    # one glove 33 cm long, standing on its cuff, fingers up
    C, D = "#ffe03a", "#e6c42a"
    def sleeve(shrink, col): return [spl(f"s{k}", [[x*.031, -.035, 0, .025-shrink], [x*.023, .035, 0, .022-shrink], [x*.016, .088, 0, .020-shrink], [x*.019, .140, 0, .021-shrink]], col, blend=.02) for k, x in enumerate((-1, 0, 1))]
    hand = [grp("cuff", sleeve(0, C), blend=.012)]
    flat = [spl("p0", [[-.018, .12, 0, .022], [-.026, .16, 0, .021], [-.028, .197, 0, .016]], C, blend=.022),
            spl("p1", [[0, .115, 0, .024], [0, .16, 0, .022], [.002, .20, 0, .017]], C, blend=.022),
            spl("p2", [[.018, .12, 0, .022], [.026, .155, 0, .021], [.028, .19, 0, .016]], C, blend=.022)]
    fingers = [spl("little", [[-.033, .185, 0, 0.0138], [-.048, .230, 0, 0.0123], [-.058, .262, 0, 0.0116]], C, blend=.008),
               spl("ring", [[-.014, .192, 0, 0.0146], [-.022, .252, 0, 0.0132], [-.026, .298, 0, 0.0121]], C, blend=.008),
               spl("middle", [[.008, .195, 0, 0.0149], [.008, .260, 0, 0.0134], [.009, .314, 0, 0.0123]], C, blend=.008),
               spl("index", [[.029, .188, 0, 0.0146], [.038, .245, 0, 0.0132], [.043, .293, 0, 0.0121]], C, blend=.008),
               spl("thumb", [[.022, .125, .004, .022], [.055, .165, .006, .0145], [.076, .215, .006, .012]], C, blend=.014)]
    band = [spl(f"r{k}", [[x*.0315, -.015, 0, .0278], [x*.0295, .010, 0, .0265]], C, blend=.02) for k, x in enumerate((-1, 0, 1))]
    hollow = grp("hollow", sleeve(.0040, D), mode="sub")
    floor = bx("floor", -.2, .2, -.2, 0, -.2, .2, C, mode="sub")
    g = grp("glove", hand+flat+fingers+[grp("rim", band), hollow, floor])
    return "Yellow rubber glove standing on its flared cuff: four fingers, thumb out to the side, rolled edge", [layer("Rubber", "rubber", [g], rough=.35, hollow=True)], {"mount": "surface", "setting": ["kitchen", "home"], "aka": []}


@piece("lint_roller")
def lint_roller():
    # 25 cm long, roll 6.4 cm across, lying on a table
    W, H, D = "#efede6", "#9da0a5", "#7b7e83"
    roll = [lx("roll", [0, .032, 0], [[.030, -.130], [.032, -.126], [.032, -.022], [.030, -.018]], W), cx("core", [-.13, .032, 0], .020, .05, W, mode="sub")]
    core = [grp("tube", [cx("t", [-.075, .032, 0], .021, .10, H), cx("bore", [-.128, .032, 0], .0145, .04, D, mode="sub")])]
    handle = [lx("shaft", [0, .032, 0], [[.014, -.028], [.020, -.018], [.010, -.004], [.0095, .025], [.0165, .055], [.0175, .092], [.0145, .112]], H),
              ball("end", [.110, .032, 0], [.034, .029, .033], H, blend=.006), cyl("hole", [.106, .032, 0], .0065, .08, D, mode="sub")]
    T = lambda s: [grp("turn", s, rotate=[0, 32, 0])]
    return "Lint roller: white sticky roll on a hollow core, grey waisted handle with a hanging hole", [layer("Paper", "paper", T(roll)), layer("Plastic_core", "plastic", T(core)), layer("Plastic", "plastic", T(handle))], {
        "mount": "surface", "setting": ["home"], "parts": {"roll": part(["Paper", "Plastic_core"], "spin", [-.064, .032, .040], [.848, 0, -.53])}}


@piece("air_freshener")
def air_freshener():
    # 16.5 cm high, 9 cm across
    W = "#f1f0ea"
    glass = [shell("bulb", [[.030, 0], [.041, .008], [.045, .026], [.041, .050], [.034, .072], [.033, .080]], .0022, "#dfeaea", floor=.005)]
    top = [lathe("cap", [0, 0, 0], [[.0345, .074], [.036, .080], [.0325, .105], [.026, .140], [.027, .155], [.0305, .166]], W),
           grp("slots", [bx("s", -.014, .014, .158, .18, -.0022, .0022, "#b9b8b2", round=.5), bx("s2", -.010, .010, .158, .18, .006, .010, "#b9b8b2", round=.5), bx("s3", -.010, .010, .158, .18, -.010, -.006, "#b9b8b2", round=.5)], mode="sub"),
           grp("lip", [torus("g", [0, .158, 0], .0285, .0014, W)], mode="sub"), torus("join", [0, .0775, 0], .0345, .0028, "#bfc2c0")]
    wick = [cyl("wick", [0, .044, 0], .0065, .080, W), cyl("disc", [0, .030, 0], .018, .006, W, round=.3), cyl("collar", [0, .062, 0], .012, .016, W, round=.2),
            grp("spokes", [rod("sp", [-.043, .028, 0], [.043, .028, 0], .0016, W), rod("sp2", [0, .028, -.043], [0, .028, .043], .0016, W)])]
    return "Air freshener: clear bulb bottle with wick under a white waisted cap with vent slots", [layer("Glass", "clear_glass", glass, hollow=True), layer("Plastic", "plastic", top), layer("Plastic_wick", "plastic", wick)], {"mount": "surface", "setting": ["home", "bath"]}


@piece("shower_cap")
def shower_cap():
    # 29 cm across, 14 cm high
    C = "#e6ecef"
    out = [[.112, .018], [.135, .032], [.148, .060], [.142, .092], [.115, .120], [.070, .136], [.010, .142]]
    cap = [lathe("dome", [0, 0, 0], out, C), lathe("inside", [0, 0, 0], [[.103, .0], [.121, .032], [.133, .060], [.128, .088], [.104, .110], [.062, .124], [.006, .130]], C, mode="sub")]
    def rr(y):
        for (r0, h0), (r1, h1) in zip(out, out[1:]):
            if h0 <= y <= h1: return r0+(r1-r0)*(y-h0)/(h1-h0)
        return out[-1][0]
    for i, a in enumerate(range(0, 360, 20)):
        p = lambda y, t: [(rr(y)+.001)*sn(a+t), y, (rr(y)+.001)*cs(a+t)]
        hi = (.105, .128, .078)[i % 3]
        cap += [rod("w1", p(.022, 0), p(.055, 3), .0065, C, mode="sub", blend=.014, round_=1), rod("w2", p(.055, 3), p(hi, 9 if i % 2 else -7), .0052, C, mode="sub", blend=.016, round_=1)]
    frill = [lathe("frill", [0, 0, 0], [[.128, 0], [.114, .020]], C), lathe("fin", [0, 0, 0], [[.119, -.004], [.104, .024]], C, mode="sub")]
    frill += [ball("pleat", [.123*sn(a), .006, .123*cs(a)], [.012, .016, .012], C, blend=.004) for a in range(0, 360, 10)]
    band = [torus("elastic", [0, .020, 0], .112, .006, C)]
    return "Clear plastic shower cap: puffy creased dome, elastic band and pleated frill", [layer("Plastic", "plastic", [grp("cap", cap), grp("frill", frill), *band], rough=.15, hollow=True)], {
        "mount": "surface", "setting": ["bath"], "sockets": {"worn": {"fits": "head", "at": [0, .02, 0], "size": .22}}}


@piece("razor_blade")
def razor_blade():
    # double edged blade 43 x 22 mm, lying flat, drawn a little thick (.9 mm)
    C = "#ccd0d4"; T = .0009
    def cut(n, x, z, w, d, **k): return box(n, [x, T/2, z], [w, .01, d], C, mode="sub", **k)
    def hole(n, x, z, r): return cyl(n, [x, T/2, z], r, .01, C, mode="sub")
    s = [bx("plate", -.0215, .0215, 0, T, -.011, .011, C),
         cut("corner", .0215, .011, .007, .004), cut("corner2", -.0215, .011, .007, .004), cut("corner3", .0215, -.011, .007, .004), cut("corner4", -.0215, -.011, .007, .004),
         hole("n1", .0215, .0058, .0017), hole("n2", -.0215, .0058, .0017), hole("n3", .0215, -.0058, .0017), hole("n4", -.0215, -.0058, .0017),
         cut("slot", 0, 0, .034, .0018), hole("mid", 0, 0, .0027)]
    for sg in (1, -1):
        s += [cut("bar", sg*.0165, 0, .0018, .0066), cut("dia", sg*.0125, 0, .0041, .0041, rotate=[0, 45, 0]), cut("bar2", sg*.0085, 0, .0016, .0062), hole("e", sg*.0165, .0032, .0009), hole("f", sg*.0165, -.0032, .0009)]
    return "Double edged razor blade with its long shaped slot and notched ends", [layer("Steel", "stainless_steel", s, rough=.25, metal=.7)], {"mount": "surface", "setting": ["bath"]}


@piece("feather_duster_pink")
def feather_duster_pink():
    # 62 cm long, head 15 cm across
    P1, P2, H = "#ff68aa", "#ff86bd", "#efe2e0"
    Y = .082
    head = [lx("core", [0, Y, 0], [[.014, -.075], [.044, -.040], [.054, .060], [.056, .200], [.042, .268], [.008, .292]], P1)]
    prof = [[.010, 0], [.0095, .018], [.0065, .033]]
    for i, x in enumerate((-.048, -.022, .004, .030, .056, .082, .108, .134, .160, .186, .212, .238, .262)):
        n = 9 if i in (0, 12) else 13
        for j in range(n):
            a = 360*j/n+i*17+(j % 3)*5; r = .022 if i in (0, 12) else .041
            head.append(grp("t", [lathe("tuft", [0, r, 0], prof, P1 if (i+j) % 3 else P2, rotate=[(j % 4-1.5)*9, 0, -38-(j*7+i*5) % 22])], at=[x, Y, 0], rotate=[a, 0, 0], blend=.013))
    head += [grp("tip", [lathe("tuft", [0, .022, 0], prof, P2, rotate=[0, 0, -68])], at=[.268, Y, 0], rotate=[a, 0, 0], blend=.013) for a in range(0, 360, 45)]
    hand = [rod("shaft", [-.300, .012, 0], [-.055, Y, 0], .0095, H, round_=1), grp("neck", [rod("n", [-.105, .0645, 0], [-.050, .0793, 0], .0135, H, round_=.5)]),
            torus("eye", [-.311, .009, 0], .012, .0065, H)]
    T = lambda s: [grp("turn", s, rotate=[0, 32, 0])]
    return "Pink duster: long fluffy head of soft tufts on a pale handle with a hanging eye", [layer("Feather", "feather", T(head)), layer("Plastic", "plastic", T(hand))], {"mount": "surface", "setting": ["home"], "aka": ["duster"]}


@piece("water_heater")
def water_heater():
    # 46 cm across, 108 cm with its pipes, on a wall (back at z = 0)
    W, G, CU, BR = "#eef0ee", "#a7acb0", "#b9774c", "#c29a4e"
    Z = .26; R = .225
    tank = [lathe("tank", [0, 0, Z], [[.20, .135], [R, .16], [R, .965], [.20, .99]], W)]
    rims = [lathe("low", [0, 0, Z], [[.19, .125], [.222, .140], [.232, .155], [.232, .185], [.224, .190]], G), lathe("high", [0, 0, Z], [[.224, .935], [.232, .94], [.232, .97], [.214, .99], [.19, .998]], G),
            bx("panel", -.075, .075, .25, .47, Z+R-.03, Z+R+.022, G, round=.25), bx("bracket", -.14, .14, .30, .85, 0, .06, G)]
    knobs = [cz("knob", [0, .31, Z+R+.028], .030, .022, LIGHT, round=.25), cz("boss", [0, .31, Z+R+.042], .013, .012, G), torus("bezel", [0, .76, Z+R+.006], .038, .010, LIGHT, axis="z"), cz("dial", [0, .76, Z+R], .034, .016, W)]
    brass = [cz("needle_hub", [0, .76, Z+R+.012], .012, .012, BR)]
    for x in (-.09, .03, .13):
        brass += [cyl("pipe", [x, .070, Z], .019, .14, CU), cyl("nut", [x, .035, Z], .026, .045, CU, round=.1)]
    for x in (-.09, .09):
        brass += [cyl("top_pipe", [x, 1.035, Z], .019, .09, CU), cyl("top_nut", [x, 1.008, Z], .028, .028, CU)]
    valve = [cx("stub", [R+.02, .745, Z+.03], .020, .07, BR), cyl("body", [R+.055, .745, Z+.03], .024, .07, BR, round=.2), torus("wheel", [R+.055, .795, Z+.03], .022, .007, BR, axis="z"),
             rod("drop", [R+.055, .73, Z+.03], [R+.055, .46, Z+.03], .011, BR), cyl("tip", [R+.055, .55, Z+.03], .017, .05, BR)]
    return "Water heater on a wall: white tank with grey end rims, dial, thermostat box, copper pipes and a relief valve", [layer("Steel", "steel", tank, hollow=True, finish="painted", rough=.3), layer("Plastic", "plastic", rims+knobs), layer("Brass", "brass", brass+valve)], {"mount": "wall", "setting": ["home", "bath"]}


@piece("electric_drill")
def electric_drill():
    # cordless drill 25 cm long, 25 cm high, chuck to the left
    G, L = "#bfc3c8", "#d0d4d8"
    Y = .198
    house = [lx("motor", [0, Y, 0], [[.033, -.030], [.040, -.018], [.040, .060], [.038, .085], [.030, .098]], G),
             spl("neck", [[.020, .185, 0, .028], [.030, .160, 0, .025], [.038, .140, 0, .020]], G, blend=.018),
             bx("spine", -.020, .070, Y+.025, Y+.047, -.018, .018, G, round=.45, blend=.012),
             grp("vents", [bx("v", .060, .067, Y-.022, Y+.022, .030, .06, DARK)], mode="sub", repeat=lin(3, 1, 1, .013, 0, 0)),
             grp("vents_b", [bx("v", .060, .067, Y-.022, Y+.022, -.06, -.030, DARK)], mode="sub", repeat=lin(3, 1, 1, .013, 0, 0)),
             grp("panel", [torus("g", [.012, Y-.004, .040], .022, .0022, DARK, axis="z")], mode="sub")]
    grip = [spl("grip", [[.033, .155, 0, .019], [.046, .110, 0, .0185], [.050, .064, 0, .022]], BLACK),
            bx("foot", .012, .088, .050, .072, -.028, .028, BLACK, round=.4, blend=.012),
            lx("back", [0, Y, 0], [[.031, .092], [.029, .104], [.020, .110]], BLACK),
            lx("ring", [0, Y, 0], [[.033, -.062], [.037, -.056], [.037, -.030], [.034, -.028]], BLACK),
            grp("knurl", [bx("k", -.058, -.034, Y+.034, Y+.05, -.003, .003, BLACK)] , mode="sub"),
            bx("switch", .004, .038, Y+.042, Y+.053, -.011, .011, BLACK, round=.4),
            spl("trigger", [[.022, .158, 0, .0105], [.010, .143, 0, .0105], [.014, .126, 0, .008]], "#a2a7ad"),
            lx("collar", [0, Y, 0], [[.022, -.096], [.026, -.090], [.026, -.062]], BLACK)]
    bit = [lx("jaw", [0, Y, 0], [[.011, -.118], [.014, -.114], [.020, -.100], [.019, -.094]], METAL), lx("bit", [0, Y, 0], [[.003, -.156], [.0058, -.148], [.0058, -.112]], METAL)]
    batt = [bx("pack", -.018, .102, 0, .042, -.040, .040, BLACK, round=.25), bx("top", -.002, .092, .036, .056, -.034, .034, BLACK, round=.3)]
    trim = [bx("clip", -.024, .030, .018, .040, -.042, .042, G, round=.2), bx("band", .040, .095, .010, .028, .034, .042, G, round=.3)]
    T = lambda n, s: [grp(n, s, rotate=[0, 25, 0])]
    house, trim, grip, batt, bit = [T("turn", q) for q in (house, trim, grip, batt, bit)]
    return "Cordless drill: grey motor housing with vents, black grip and trigger, chuck with bit, battery pack as its foot", [layer("Plastic", "plastic", house+trim), layer("Rubber", "rubber", grip), layer("Plastic_battery", "plastic", batt), layer("Steel_bit", "steel", bit, metal=.7)], {
        "mount": "surface", "setting": ["workshop"], "aka": ["drill", "power drill"], "parts": {"bit": part(["Steel_bit"], "spin", [-.091, Y, .042], [.906, 0, -.423]), "battery": part(["Plastic_battery"], "loose")}}


def teeth(cx_, cy_, ro, ri, n, z0, z1, c):
    """Saw teeth round a disc (axis z): one raked tooth turned n times."""
    w = 2*math.pi*ri/n
    return [grp("tooth", [poly("t", [(-w*.62, ri-.004), (w*.42, ri-.004), (-w*.42, ro)], z0, z1, c)], at=[cx_, cy_, 0], rotate=[0, 0, 360*i/n]) for i in range(n)]

@piece("circular_saw")
def circular_saw():
    # 34 cm long, blade 19 cm, 27 cm high
    A, B = "#c3c8cd", "#a9aeb4"
    X, Y = -.01, .097
    blade = [grp("disc", [cz("d", [X, Y, .012], .086, .005, METAL)])] + teeth(X, Y, .097, .085, 22, .0095, .0145, METAL)
    blade += [torus("score", [X, Y, .015], .055, .0016, "#9da2a8", axis="z"), cz("washer", [X, Y, .017], .024, .010, DARK), cz("bolt", [X, Y, .025], .010, .010, DARK)]
    base = [grp("plate", [bx("p", -.165, .165, .052, .062, -.125, .050, A, round=.2), bx("slot", -.13, .115, .03, .09, .002, .024, A, mode="sub")]),
            bx("lip_front", -.165, .165, .056, .070, .040, .050, A, round=.2), bx("lip_back", -.165, .165, .056, .070, -.125, -.115, A, round=.2),
            bx("post_f", .095, .120, .058, .12, -.035, -.008, A), bx("post_r", -.135, -.110, .058, .14, -.035, -.008, A)]
    guard = grp("guard", [cz("o", [X, Y, .006], .110, .040, B, round=.25), cz("i", [X, Y, .024], .097, .046, B, mode="sub"), bx("half", -.2, .2, Y+.008, .4, -.1, .1, B, mode="intersect")])
    house = [guard, cz("back", [X, Y+.012, -.012], .070, .025, B, round=.2),
             lz("motor", [X+.012, Y+.018, 0], [[.040, -.140], [.052, -.128], [.052, -.055], [.060, -.040], [.060, -.015]], B),
             bx("bridge", -.125, .10, Y+.035, Y+.09, -.055, -.018, B, round=.45, blend=.015),
             spl("horn", [[-.07, .17, -.035, .022], [-.035, .228, -.035, .018], [-.005, .235, -.035, .016]], B, blend=.01),
             spl("tail", [[.07, .15, -.035, .030], [.115, .165, -.035, .022], [.125, .13, -.035, .018]], B, blend=.01)]
    grip = [spl("handle", [[-.015, .236, -.035, .017], [.055, .248, -.035, .019], [.118, .20, -.035, .017], [.124, .150, -.035, .016]], BLACK),
            spl("trigger", [[.04, .232, -.035, .010], [.055, .205, -.035, .009], [.075, .205, -.035, .007]], BLACK),
            rod("knob_neck", [-.10, .165, -.03], [-.155, .165, .0], .012, BLACK), rod("knob", [-.13, .165, -.014], [-.180, .165, .013], .021, BLACK, round_=.35),
            cz("motor_cap", [X+.012, Y+.018, -.145], .034, .016, BLACK, round=.3), cz("lock", [.085, .095, .033], .009, .03, BLACK, round=.3),
            rod("lock_arm", [.108, .10, -.02], [.085, .095, .025], .007, BLACK)]
    vents = grp("vents", [bx("v", X-.03, X+.055, Y+.066, Y+.09, -.11, -.103, B)], mode="sub", repeat=lin(1, 1, 3, 0, 0, .016))
    return "Circular saw: toothed blade under its upper guard, flat shoe plate with a slot, motor behind, black D handle and front knob", [layer("Aluminium", "aluminium", base+house+[vents]), layer("Rubber", "rubber", grip), layer("Steel_blade", "steel", blade, metal=.7)], {
        "mount": "surface", "setting": ["workshop"], "parts": {"blade": part(["Steel_blade"], "spin", [X, Y, .012], [0, 0, 1])}}


@piece("jigsaw_tool")
def jigsaw_tool():
    # 27 cm long, 23 cm high with the blade; cord out of the back
    G, L = "#bfc3c8", "#d0d4d8"
    base = [grp("plate", [bx("p", -.125, .085, .072, .081, -.040, .040, METAL, round=.15), bx("notch", -.135, -.075, .05, .1, -.008, .008, METAL, mode="sub")]),
            grp("lips", [bx("lip", -.125, .085, .078, .088, .032, .040, METAL, round=.2)], mirror="z"),
            bx("mount", -.05, .05, .078, .10, -.025, .025, METAL)]
    body = [bx("motor", -.085, .082, .092, .160, -.034, .034, G, round=.42),
            bx("nose", -.098, -.045, .105, .195, -.030, .030, G, round=.38, blend=.014),
            spl("top", [[-.075, .180, 0, .024], [-.045, .212, 0, .021], [.005, .220, 0, .018]], G, blend=.014),
            spl("rear", [[.055, .215, 0, .019], [.082, .195, 0, .022], [.078, .140, 0, .030]], G, blend=.014),
            grp("vents", [bx("v", .022, .029, .103, .148, .028, .06, DARK)], mode="sub", repeat=lin(4, 1, 1, .013, 0, 0)),
            grp("vents_b", [bx("v", .022, .029, .103, .148, -.06, -.028, DARK)], mode="sub", repeat=lin(4, 1, 1, .013, 0, 0)),
            grp("seam", [bx("s", -.1, .1, .1185, .121, -.05, .05, DARK)], mode="seam", blend=.0016)]
    grip = [spl("handle", [[-.050, .210, 0, .019], [.005, .224, 0, .0205], [.062, .212, 0, .020]], BLACK),
            spl("trigger", [[-.012, .206, 0, .009], [.004, .190, 0, .008], [.024, .196, 0, .007]], BLACK),
            lx("boot", [0, .135, 0], [[.017, .078], [.013, .100], [.008, .112]], BLACK),
            spl("cord", [[.108, .135, 0, .0046], [.138, .120, 0, .0046], [.150, .080, 0, .0046], [.153, .045, .006, .0046]], BLACK),
            cz("dial", [-.022, .148, .034], .014, .010, BLACK, round=.3)]
    steel = [cyl("shoe", [-.095, .100, 0], .011, .030, METAL), rod("guide", [-.075, .085, .014], [-.075, .105, .014], .006, DARK), cz("roller", [-.078, .086, 0], .008, .016, DARK)]
    blade = [grp("blade", [bx("b", -.102, -.090, .012, .095, -.0017, .0017, METAL), poly("tip", [(-.096, 0), (-.090, .013), (-.102, .013)], -.0017, .0017, METAL)] +
                 [box("gullet", [-.102, y, 0], [.0055, .0055, .01], METAL, rotate=[0, 0, 45], mode="sub") for y in (.018, .027, .036, .045, .054, .063)])]
    lamp = [bx("window", -.072, -.052, .225, .235, -.008, .008, "#d9b66a", round=.3)]
    return "Jigsaw: grey body with closed top handle and black grip, shoe plate, toothed blade below the nose, vents and cord", [layer("Plastic", "plastic", body), layer("Rubber", "rubber", grip), layer("Aluminium", "aluminium", base+steel), layer("Steel_blade", "steel", blade, metal=.7), layer("Brass", "brass", lamp)], {
        "mount": "surface", "setting": ["workshop"], "is": "jigsaw", "parts": {"blade": part(["Steel_blade"], "slide", [-.096, .05, 0], [0, 1, 0])}}


@piece("table_saw")
def table_saw():
    # bench saw: table 66 x 56 cm, 33 cm high, blade standing 6 cm out of it
    T, F, M = "#bfc3c8", "#8a9096", "#6c7177"
    top = [grp("table", [bx("t", -.33, .33, .285, .325, -.28, .28, T, round=.12),
                         bx("throat", -.008, .008, .24, .4, -.14, .14, M, mode="sub"),
                         grp("miter", [bx("m", .105, .125, .312, .4, -.3, .3, M)], mode="sub", mirror="x"),
                         grp("insert", [bx("a", -.042, -.038, .321, .4, -.19, .19, M), bx("b", .038, .042, .321, .4, -.19, .19, M), bx("c", -.042, .042, .321, .4, -.19, -.186, M), bx("d", -.042, .042, .321, .4, .186, .19, M)], mode="sub")])]
    frame = [grp("legs", [bx("leg", .255, .295, .02, .29, .205, .245, F, round=.15)], mirror="xz"),
             grp("rails_x", [bx("r", -.27, .27, .045, .075, .213, .237, F), bx("r2", -.27, .27, .245, .29, .213, .242, F)], mirror="z"),
             grp("rails_z", [bx("r", .263, .287, .045, .075, -.22, .22, F), bx("r2", .258, .287, .245, .29, -.22, .22, F)], mirror="x"),
             grp("panel", [bx("face", -.14, .27, .10, .26, .200, .222, F), bx("arc_low", .0, .12, .0, .0, .0, .0, F)][:1]),
             grp("slot", [torus("s", [.05, .13, .222], .105, .007, M, axis="z"), bx("keep", .06, .2, .16, .28, .18, .26, M, mode="intersect")], mode="sub"),
             bx("motor_mount", -.06, .06, .15, .29, -.05, .21, F)]
    motor = [cx("motor", [-.10, .16, -.02], .072, .18, M, round=.2), cx("cap", [-.205, .16, -.02], .052, .04, M, round=.3), cz("arbor", [-.02, .17, .02], .035, .10, M)]
    dark = [grp("feet", [bx("foot", .245, .305, 0, .03, .195, .255, BLACK, round=.25)], mirror="xz"),
            torus("wheel", [.05, .13, .262], .050, .011, BLACK, axis="z"), cz("hub", [.05, .13, .255], .018, .07, BLACK),
            rod("s1", [.0, .13, .262], [.10, .13, .262], .006, BLACK), rod("s2", [.05, .08, .262], [.05, .18, .262], .006, BLACK), cz("crank", [.05, .18, .285], .010, .04, BLACK),
            rod("lever", [.125, .20, .22], [.165, .24, .275], .010, BLACK, round_=1)]
    switch = [bx("box", -.215, -.140, .12, .23, .248, .265, F, round=.2)]
    orange = [bx("button", -.195, -.160, .135, .175, .262, .280, "#d8743a", round=.3)]
    fence = [bx("bar", .185, .230, .325, .385, -.285, .285, T, round=.08), bx("face_groove", .183, .192, .351, .359, -.29, .29, M),
             bx("clamp", .175, .240, .28, .392, .275, .315, BLACK, round=.25), rod("handle", [.21, .345, .31], [.235, .30, .355], .011, BLACK, round_=1),
             bx("back_hook", .185, .230, .29, .35, -.30, -.278, BLACK)]
    fence = [fence[0], grp("g", [fence[1]]), *fence[2:]]
    fence[1]["mode"] = "sub"
    fence[1]["children"][0]["at"][0] = .185
    blade = [cx("disc", [0, .248, 0], .137, .007, METAL)]
    for i in range(24):
        w = .033
        blade.append(grp("tooth", [poly("t", [(-w*.6, .132), (w*.4, .132), (-w*.4, .151)], -.0042, .0042, METAL)], at=[0, .248, 0], rotate=[0, 0, 360*i/24]))
    blade = [grp("blade", [grp("turned", [grp("flat", [cz("disc", [0, 0, 0], .137, .007, METAL)] + [grp("tooth", t["children"], rotate=t["rotate"]) for t in blade[1:]])], rotate=[0, 90, 0])], at=[0, .248, 0])]
    knife = [poly("knife", [(-.13, .28), (-.105, .28), (-.10, .385), (-.125, .40)], -.004, .004, METAL)]
    knife = [grp("k", [grp("t", knife, rotate=[0, 90, 0])], at=[0, 0, -.035])]
    return "Bench table saw: aluminium top with slots, toothed blade and riving knife, rip fence, open frame on rubber feet, motor, height wheel and switch", [
        layer("Aluminium", "aluminium", top+[grp("fence", fence)]), layer("Steel", "steel", frame+motor+switch, finish="painted"), layer("Rubber", "rubber", dark), layer("Plastic", "plastic", orange), layer("Steel_blade", "steel", blade, metal=.7)], {
        "setting": ["workshop"], "parts": {"blade": part(["Steel_blade"], "spin", [0, .248, 0], [1, 0, 0])}}


@piece("angle_grinder")
def angle_grinder():
    # 34 cm long, disc 12 cm, side handle towards the front
    A, G = "#cdd1d5", "#a4a9b0"
    X, Y = -.11, .072
    gear = [bx("head", X-.040, X+.045, .038, .108, -.036, .036, A, round=.42), lathe("neck", [X, 0, 0], [[.028, .024], [.033, .040], [.033, .050]], A),
            lx("flange", [0, Y, 0], [[.036, -.075], [.040, -.066], [.040, -.052]], A), cyl("lock", [X, .112, 0], .017, .014, A, round=.3)]
    motor = [lx("motor", [0, Y, 0], [[.041, -.058], [.045, -.040], [.045, .055], [.039, .068]], G),
             grp("vents", [bx("v", -.045, -.037, Y+.004, Y+.05, -.022, .022, DARK)], mode="sub", repeat=lin(1, 1, 1, 0, 0, 0))]
    motor[1] = grp("vents", [bx("v", -.036, -.030, Y-.016, Y+.016, .030, .06, DARK)], mode="sub", repeat=lin(3, 1, 1, .011, 0, 0))
    motor.append(grp("plate", [bx("p", .0, .05, Y-.018, Y+.018, .037, .06, DARK, round=.2)], mode="sub"))
    rear = [lx("grip", [0, Y, 0], [[.039, .064], [.035, .080], [.033, .130], [.039, .165], [.038, .185], [.027, .195]], DARK),
            grp("slots", [bx("s", .140, .147, Y-.018, Y+.018, .022, .06, BLACK)], mode="sub", repeat=lin(3, 1, 1, .012, 0, 0))]
    side = [rod("stem", [X, Y, .03], [X, Y, .06], .012, DARK), cz("collar", [X, Y, .062], .023, .014, DARK, round=.3),
            lz("handle", [X, Y, 0], [[.018, .064], [.023, .085], [.020, .120], [.025, .155], [.024, .165]], DARK), cz("bore", [X, Y, .17], .011, .03, BLACK, mode="sub")]
    cord = [lx("boot", [0, Y, 0], [[.014, .190], [.008, .222]], BLACK), spl("cord", [[.215, Y, 0, .0054], [.232, .060, 0, .0054], [.240, .025, -.006, .0054], [.252, .0055, -.016, .0054]], BLACK)]
    guard = [grp("guard", [cyl("o", [X, .026, 0], .078, .034, BLACK), cyl("i", [X, .014, 0], .073, .034, BLACK, mode="sub"), bx("half", X-.012, X+.2, -.1, .2, -.2, .2, BLACK, mode="intersect")])]
    disc = [cyl("disc", [X, .012, 0], .075, .007, "#a98270", round=.2)]
    nut = [cyl("spindle", [X, .022, 0], .010, .03, METAL), cyl("washer", [X, .0075, 0], .020, .007, METAL, round=.2), cyl("nut", [X, .004, 0], .011, .008, METAL)]
    gear, motor, rear, side, cord, guard, disc, nut = [[grp("turn", q, rotate=[0, 62, 0])] for q in (gear, motor, rear, side, cord, guard, disc, nut)]
    return "Angle grinder: metal gear head with disc and half guard, grey motor barrel, black rear grip with vents, side handle and cord", [
        layer("Aluminium", "aluminium", gear), layer("Plastic", "plastic", motor), layer("Rubber", "rubber", rear+side+cord), layer("Steel", "steel", guard, finish="painted"), layer("Stone_disc", "stone", disc), layer("Steel_spindle", "steel", nut, metal=.7)], {
        "mount": "surface", "setting": ["workshop"], "parts": {"disc": part(["Stone_disc", "Steel_spindle"], "spin", [X*.469, .012, -X*.883], [0, 1, 0])}}


run(__file__)
