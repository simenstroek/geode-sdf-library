"""Grow 17, rows 1-2: camping and beach things; repairs of army_uniform and roof_tiles_stack."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from people import bigger
from redo18 import over_, ovals


@piece("campfire_logs")
def campfire_logs():
    # real size about 0.6 m across, 0.25 m high: crossed split logs with kindling, unlit
    BK, BK2, W = "#7b5437", "#8d6441", "#d9a86a"
    def log(n, a, b, r, c):
        d = [(q-p) for p, q in zip(a, b)]; l = math.hypot(*d); u = [x/l for x in d]
        kids = [rod(n+"b", a, b, r, c, round_=.12)]
        side = (-u[2], 0, u[0]); s = math.hypot(*side); side = [x/s for x in side]
        for i, ang in enumerate((-50, 5, 62, 130, 235)):
            off = [side[j]*sn(ang)*r + (cs(ang)*r if j == 1 else 0) for j in range(3)]
            kids.append(rod(f"{n}g{i}", [a[j]+off[j]+u[j]*.02*(i % 3) for j in range(3)], [b[j]+off[j]-u[j]*.03*((i+1) % 3) for j in range(3)], r*.13, c, mode="sub", blend=.006))
        ends = [rod(n+"e0", [a[j]-u[j]*.004 for j in range(3)], [a[j]+u[j]*.01 for j in range(3)], r*.8, W),
                rod(n+"e1", [b[j]-u[j]*.01 for j in range(3)], [b[j]+u[j]*.004 for j in range(3)], r*.8, W)]
        return grp(n, kids), grp(n+"ends", ends)
    logs = [log("base1", (-.27, .055, .10), (.16, .055, .17), .055, BK), log("base2", (-.17, .055, -.17), (.27, .055, -.06), .055, BK2),
            log("cross", (-.21, .13, -.12), (.18, .15, .08), .052, BK2), log("lean", (.14, .05, .24), (-.04, .27, -.10), .056, BK)]
    twigs = [rod(f"twig{i}", a, b, .0085, "#9b714a", round_=.6) for i, (a, b) in enumerate((
        ((-.06, .008, .25), (.02, .10, .08)), ((-.14, .008, .23), (.04, .07, .10)), ((.0, .008, .27), (-.07, .12, .08)), ((-.20, .008, .20), (-.02, .05, .13)),
        ((.04, .008, .24), (-.08, .07, .12)), ((-.10, .05, .17), (-.18, .12, .19)), ((-.02, .06, .16), (.07, .12, .22))))]
    return "Unlit campfire: four crossed logs with pale cut ends and a bunch of kindling twigs", [layer("Bark", "bark", [l[0] for l in logs]+twigs, rough=.9), layer("Wood_ends", "lumber", [l[1] for l in logs])], {"setting": ["camp", "forest"], "sockets": {"flame": {"for": "fire", "at": [0, .14, .03], "size": .3}}}


@piece("marshmallow_on_a_stick")
def marshmallow():
    # stick 0.55 m held slanting, jumbo marshmallow 6 cm near the tip
    S_, M, T_ = "#8a5c3a", "#f4ead8", "#c9873f"
    a, b = (-.19, .01, 0), (.19, .39, 0)
    stick = [spl("stick", [(-.19, .012, 0, .012), (-.08, .115, 0, .0105), (.03, .235, 0, .009), (.20, .40, 0, .0065)], S_),
             spl("fork", [(-.055, .143, 0, .008), (-.05, .19, .004, .0065), (-.025, .215, .008, .005)], S_, .006),
             spl("knot", [(-.11, .083, 0, .008), (-.07, .09, 0, .0055)], S_, .006)]
    u = (.7071, .7071)
    def at(t): return [.122+u[0]*t, .323+u[1]*t, 0]
    body = [rod("mallow", at(-.042), at(.042), .040, M, round_=.55)]
    toast = [grp("toast", [rod("skin", at(-.043), at(.043), .0413, T_, round_=.55),
                           ball("where", [.146, .356, .02], [.11, .075, .11], T_, rotate=[0, 0, 45], mode="intersect", blend=.008)])]
    return "Toasted marshmallow on a forked stick", [layer("Wood", "lumber", stick), layer("Sugar", "sugar", body, rough=.8), layer("Sugar_toasted", "sugar", toast, rough=.7)], {"mount": "held", "setting": ["camp"]}


@piece("cooler")
def cooler():
    # hard cooler .46 x .38 x .30, hinged lid, empty; arched carry handle upright
    T_, TD, W, G = "#3f97a6", "#2f7784", "#eeeeea", "#c9ccca"
    body = [box("tub", [0, .13, 0], [.42, .26, .28], T_, round=.16, cone=-.08), box("room", [0, .165, 0], [.37, .27, .23], TD, mode="sub", round=.1),
            box("panel", [0, .10, .148], [.30, .13, .02], T_, mode="sub", round=.3), box("panel_b", [0, .10, -.148], [.30, .13, .02], T_, mode="sub", round=.3),
            box("foot", [.15, .008, .09], [.07, .024, .07], TD, mirror="xz", round=.2)]
    lid = [box("lid", [0, .297, 0], [.445, .078, .30], W, round=.22), box("under", [0, .262, 0], [.37, .05, .23], G, mode="sub"),
           box("top", [0, .343, 0], [.34, .024, .20], W, mode="sub", round=.4), box("lip", [0, .258, 0], [.452, .016, .307], G, mode="sub", round=0, chamfer=0) if False else box("latch", [0, .275, .152], [.09, .055, .018], G, round=.3)]
    handle = [bent("bow", [(-.232, .275, 0), (-.232, .43, 0), (.232, .43, 0), (.232, .275, 0)], .014, W, f=.05),
              cyl("pivot", [.228, .275, 0], .026, .022, W, axis="x", mirror="x", round=.2)]
    grip = [cyl("grip", [0, .43, 0], .019, .19, T_, axis="x", round=.4)]
    return "Picnic cooler: teal tub with recessed panels, white hinged lid with latch, arched carry handle", [layer("Plastic_body", "plastic", body, hollow=True), layer("Plastic_lid", "plastic", lid, hollow=True), layer("Plastic_handle", "plastic", handle), layer("Plastic_grip", "plastic", grip)], {"setting": ["camp", "garden"], "parts": {"lid": part(["Plastic_lid"], "hinge", [0, .26, -.14], [1, 0, 0])}}


@piece("picnic_blanket")
def picnic_blanket():
    # folded gingham blanket .42 x .12 x .30, leather carry strap
    W, P_, R_, L_ = "#efe9df", "#df8078", "#bd3a35", "#8a5330"
    def body(c): return [box("fold", [0, .058, 0], [.42, .112, .29], c, round=.55)]
    cuts = [box(f"gap{i}", [-.21, y, 0], [.05, .008, .4], W, mode="sub", blend=.006) for i, y in enumerate((.04, .076))] + [box(f"gapf{i}", [0, y, .145], [.5, .008, .03], W, mode="sub", blend=.006) for i, y in enumerate((.04, .076))]
    base = body(W) + cuts
    xs = lambda: [box("bx", [0, .06, 0], [.042, .4, .5], P_, repeat=lin(5, 1, 1, .084, 0, 0))]
    zs = lambda: [box("bz", [0, .06, 0], [.6, .4, .04], P_, repeat=lin(1, 1, 4, 0, 0, .08))]
    def skin(rise, c): return {**grp("skin", bigger(body(c), rise, c)+[{**x, "color": c} for x in cuts]), "mode": "intersect", "blend": .002}
    pink = [grp("stripes", [grp("where", xs()+zs()), skin(.0022, P_)])]
    red = [grp("squares", [grp("where", xs()), {**grp("cross", zs()), "mode": "intersect"}, skin(.0038, R_)])]
    strap = [grp("loops", [box("where", [.085, .06, 0], [.028, .4, .5], L_, mirror="x"), {**grp("skin", bigger(body(L_), .009, L_)), "mode": "intersect", "blend": .003}]),
             bent("handle", [(-.085, .112, 0), (-.05, .158, 0), (.05, .158, 0), (.085, .112, 0)], .011, L_, f=.03)]
    return "Folded red gingham picnic blanket with a leather carry strap and handle", [layer("Cotton", "cotton", base, hollow=True), layer("Cotton_pink", "cotton", pink, hollow=True), layer("Cotton_red", "cotton", red, hollow=True), layer("Leather", "leather", strap)], {"setting": ["camp", "garden"]}


@piece("canteen")
def canteen():
    # army canteen in its canvas pouch: .24 across with strap, .27 high
    C, D, K, M = "#a5a474", "#87885a", "#6c7448", "#cfcdbb"
    pouch = [spl("p0", [(0, .075, 0, .046), (0, .115, 0, .048), (0, .165, 0, .030)], C),
             spl("p1", [(.045, .048, 0, .045), (.05, .10, 0, .047), (.042, .165, 0, .040)], C, .03),
             spl("p2", [(-.045, .048, 0, .045), (-.05, .10, 0, .047), (-.042, .165, 0, .040)], C, .03),
             box("fill", [0, .10, 0], [.15, .17, .082], C, round=.6, blend=.025),
             box("seam", [0, .12, .047], [.006, .14, .012], C, mode="sub", blend=.004)]
    flaps = [box("flap", [.042, .178, .040], [.055, .05, .016], D, round=.45, rotate=[-14, 0, -22], mirror="x"),
             box("pocket", [.038, .065, .048], [.062, .07, .022], D, round=.3), box("pflap", [.038, .095, .054], [.068, .026, .022], C, round=.3)]
    cap = [cyl("neck", [0, .205, 0], .026, .04, K), cyl("cap", [0, .243, 0], .033, .042, K, round=.15),
           box("rib", [0, .243, .033], [.006, .03, .006], K, repeat=rad(14, 0), mode="sub") if False else grp("ribs", [box("rib", [0, .243, .033], [.006, .03, .007], K)], repeat=rad(14, 0), mode="sub"),
           torus("lanyard", [.040, .226, 0], .016, .0045, K, axis="z")]
    strap = [bent("strap", [(.082, .14, 0), (.118, .10, 0), (.125, .012, 0), (.07, .008, -.03), (-.07, .008, -.03), (-.125, .012, 0), (-.118, .10, 0), (-.082, .14, 0)], .008, D, f=.025),
             box("lug", [.082, .14, 0], [.022, .035, .03], D, round=.3, mirror="x")]
    snaps = [cyl("snap", [.045, .176, .050], .0085, .012, M, axis="z", round=.4, mirror="x"), cyl("psnap", [.038, .090, .067], .008, .008, M, axis="z", round=.4)]
    return "Army canteen: ribbed screw cap, canvas pouch with snap flaps and a small pocket, shoulder strap", [layer("Canvas", "canvas", pouch, hollow=True), layer("Canvas_shade", "canvas", flaps+strap), layer("Plastic_cap", "plastic", cap, hollow=True), layer("Steel", "steel", snaps)], {"setting": ["camp", "battlefield"]}


@piece("camping_stove")
def camping_stove():
    # gas canister 11 cm wide with a screwed-on burner; 20 cm high
    A, S_, DK, K = "#aeb2b5", "#c6c9cb", "#56595e", "#2d2e31"
    can = [lathe("can", [0, 0, 0], [[.044, 0], [.050, .004], [.055, .012], [.055, .078], [.048, .092], [.03, .101], [.02, .104]], A),
           torus("rim", [0, .012, 0], .0535, .0035, A), torus("rim2", [0, .078, 0], .0535, .0035, A)]
    stem = [cyl("collar", [0, .110, 0], .021, .016, S_, round=.15), cyl("tube", [0, .130, 0], .0105, .035, S_), cyl("hex", [0, .128, 0], .016, .012, S_, round=.2),
            cyl("cup", [0, .149, 0], .022, .012, S_), lathe("tray", [0, .155, 0], [[.022, -.004], [.042, .004], [.046, .009]], S_),
            rod("valve", (.008, .128, 0), (.05, .128, 0), .0045, S_)]
    head = [lathe("head", [0, .170, 0], [[.028, -.008], [.031, .004], [.027, .008]], DK), grp("jets", [box("j", [0, .172, .030], [.004, .007, .008], DK)], repeat=rad(18, 0), mode="sub"),
            cyl("plate", [0, .180, 0], .019, .006, DK, round=.4)]
    arm = [bent("arm", [(.030, .158, 0), (.070, .178, 0), (.096, .192, 0)], .0055, S_, f=.012),
           rod("tooth", (.094, .190, 0), (.086, .208, 0), .0048, S_, round_=.3), rod("tooth2", (.066, .176, 0), (.066, .198, 0), .0048, S_, round_=.3)]
    arms = [grp(f"sup{i}", [*arm], rotate=[0, 45+90*i, 0]) for i in range(4)]
    knob = [cyl("knob", [.057, .128, 0], .0135, .016, K, axis="x", round=.25)]
    return "Camping stove: gas canister, burner head with flame holes, four toothed pot supports, valve knob", [layer("Aluminium", "aluminium", can, hollow=True), layer("Steel", "stainless_steel", stem+arms), layer("Iron", "iron", head), layer("Plastic_knob", "plastic", knob)], {"setting": ["camp"], "sockets": {"flame": {"for": "fire", "at": [0, .184, 0], "size": .05}}}


@piece("headlamp")
def headlamp():
    # elastic head band 19 x 22 cm with the lamp at the front; 13 cm high with the top strap
    BD, ST, H, H2, Y, G = "#6d675a", "#847d6c", "#4c5052", "#33363a", "#e3b62f", "#dfe8ea"
    band = [grp("loop", [cyl("o", [0, .030, 0], .1, .026, BD), cyl("i", [0, .030, 0], .1, .06, BD, mode="sub")]) if False else
            grp("loop", [S("cylinder", "o", [0, .030, 0], [.190, .026, .210], BD), S("cylinder", "i", [0, .030, 0], [.176, .06, .196], BD, mode="sub")]),
            grp("over", [S("cylinder", "o", [0, .030, 0], [.190, .024, .210], BD, axis="x"), S("cylinder", "i", [0, .030, 0], [.176, .06, .196], BD, axis="x", mode="sub"),
                         box("keep", [0, .09, 0], [.1, .12, .3], BD, mode="intersect")])]
    buckles = [box("slide", [0, .093, .073], [.036, .014, .022], H2, rotate=[42, 0, 0], round=.3), box("adj", [.092, .030, -.022], [.014, .036, .028], H2, mirror="x", round=.3),
               box("mount", [0, .030, .103], [.052, .05, .012], H2, round=.3)]
    case = [box("case", [0, .030, .126], [.084, .056, .040], H, round=.4), box("face", [0, .030, .147], [.072, .044, .012], H2, mode="sub", round=.4),
            box("bezel", [-.008, .030, .141], [.056, .040, .006], H2, round=.4), box("button", [0, .060, .126], [.03, .010, .018], H2, round=.4)]
    lens = [cyl("main", [-.018, .030, .1455], .015, .006, G, axis="z", round=.5), cyl("small", [.010, .030, .1455], .009, .006, G, axis="z", round=.5)]
    yellow = [box("key", [.029, .030, .146], [.010, .028, .008], Y, round=.5)]
    return "Headlamp: elastic band with top strap and buckles, hinged lamp case with two lenses", [layer("Cloth_band", "cloth", band), layer("Plastic_case", "plastic", case, hollow=True), layer("Plastic_clips", "plastic", buckles), layer("Glass_lens", "clear_glass", lens), layer("Plastic_key", "plastic", yellow)], {"mount": "surface", "setting": ["camp"]}


@piece("pocket_knife")
def pocket_knife():
    # folding multi tool: 9 cm handle, 17 cm with the blades out; lies flat. Built upright in x y, then laid down
    R_, RD, S_, SD = "#b3282d", "#8c1d24", "#c9ccd0", "#8f949a"
    flat_ = lambda n, k: grp(n, k, rotate=[-90, 0, 0], at=[0, .008, 0])
    def bar(n, pts, z, c, t=.0026, soft=.001): return poly(n, pts, z-t/2, z+t/2, c, soft)
    scales = [grp("scale", [box("s", [0, 0, .0055], [.094, .027, .006], R_, round=.0), cyl("e", [.047, 0, .0055], .0135, .006, R_, axis="z"), cyl("e2", [-.047, 0, .0055], .0135, .006, R_, axis="z")], mirror="z"),
              cyl("badge", [.028, 0, .0085], .0062, .002, "#d9dadc", axis="z")]
    liner = [grp("liner", [box("s", [0, 0, 0], [.094, .022, .0054], SD), cyl("e", [.047, 0, 0], .011, .0054, SD, axis="z"), cyl("e2", [-.047, 0, 0], .011, .0054, SD, axis="z")]),
             cyl("rivet", [.047, 0, .0085], .0035, .002, S_, axis="z", mirror="x"), torus("ring", [-.069, -.006, 0], .0105, .002, S_, axis="z"),
             rod("eye", (-.056, -.002, 0), (-.062, -.004, 0), .0028, S_)]
    # main blade from the right pivot, up and to the right of the far end
    blade = [grp("blade", [bar("steel", [(0, -.006), (.055, -.008), (.078, .006), (.060, .011), (0, .007)], 0, S_),
                           box("nail", [.038, .005, .0014], [.022, .0022, .0014], SD, mode="sub")], at=[-.040, .010, .001], rotate=[0, 0, 148])]
    def tool(n, ang, at, kids): return grp(n, kids, at=at, rotate=[0, 0, ang])
    tools = [tool("small_blade", 98, [-.026, .008, -.001], [bar("s", [(0, -.0045), (.038, -.005), (.052, .003), (.04, .006), (0, .005)], 0, S_)]),
             tool("opener", 52, [.036, .008, 0], [bar("s", [(0, -.0045), (.042, -.0045), (.042, .0045), (0, .0045)], 0, S_), bar("hook", [(.038, -.0045), (.052, -.001), (.05, .010), (.038, .004)], 0, S_), cyl("notch", [.037, .006, 0], .004, .01, S_, axis="z", mode="sub")]),
             tool("awl", -82, [-.006, -.008, 0], [bar("s", [(0, -.0045), (.052, -.0015), (.052, .0015), (0, .0045)], 0, S_)]),
             tool("screw", -52, [.028, -.008, .001], [rod("stem", (0, 0, 0), (.022, 0, 0), .0032, S_), *[rod(f"coil{i}", (.021+i*.0048, .0045*(-1)**i, 0), (.021+(i+1)*.0048, -.0045*(-1)**i, 0), .0022, S_, round_=1) for i in range(6)]]),
             tool("driver", -128, [-.032, -.008, 0], [bar("s", [(0, -.004), (.034, -.004), (.040, -.0028), (.040, .0028), (.034, .004), (0, .004)], 0, S_)])]
    return "Red pocket knife with blades, opener, awl and corkscrew folded out, key ring", [layer("Plastic_scales", "plastic", [flat_("h", scales)], rough=.25), layer("Steel", "stainless_steel", [flat_("t", liner+tools)]), layer("Steel_blade", "stainless_steel", [flat_("b", blade)])], {"mount": "surface", "setting": ["camp", "home"], "parts": {"blade": part(["Steel_blade"], "hinge", [-.040, .009, -.010], [0, 1, 0])}}


@piece("hiking_pole")
def hiking_pole():
    # trekking pole 1.25 m, standing upright on its tip
    AL, K, CK, ST, KD = "#c3c6c8", "#2d2f33", "#b98555", "#4a463f", "#44474c"
    shaft = [cyl("low", [0, .26, 0], .012, .42, AL), cyl("mid", [0, .60, 0], .014, .30, AL), cyl("up", [0, .90, 0], .0165, .34, AL)]
    black = [cyl("lock1", [0, .46, 0], .020, .05, K, round=.2), cyl("lock2", [0, .75, 0], .022, .055, K, round=.2), cyl("foam", [0, 1.02, 0], .022, .14, K, round=.15),
             lathe("basket", [0, .10, 0], [[.015, -.018], [.058, -.005], [.058, .006], [.016, .02]], K), cyl("tipc", [0, .045, 0], .016, .04, K, round=.2),
             ball("knob", [0, 1.246, 0], [.056, .03, .056], K)]
    notch = [grp("slots", [box("n", [0, .10, .054], [.018, .06, .034], K)], repeat=rad(6, 0), mode="sub")]
    black += notch
    cork = [lathe("grip", [0, 0, 0], [[.022, 1.085], [.027, 1.11], [.022, 1.15], [.025, 1.20], [.030, 1.235], [.022, 1.248]], CK)]
    tip = [lathe("spike", [0, 0, 0], [[.001, 0], [.007, .028]], "#8d9196")]
    strap = [bent("loop", [(.006, 1.225, 0), (.07, 1.215, 0), (.095, 1.09, 0), (.080, .97, 0), (.050, .98, 0), (.055, 1.10, 0), (.008, 1.205, 0)], .010, ST, f=.03)]
    return "Trekking pole: cork grip with wrist loop, foam sleeve, twist locks, snow basket, steel tip", [layer("Aluminium", "aluminium", shaft, hollow=True), layer("Plastic", "plastic", black), layer("Cork", "cork", cork), layer("Cloth_strap", "cloth", strap), layer("Steel", "steel", tip)], {"mount": "held", "setting": ["camp", "forest"]}


@piece("backpack_large")
def backpack_large():
    # 65 litre pack 0.72 m high, 0.36 wide, 0.30 deep
    C, D, L_, K, ST = "#94a06c", "#748052", "#a6b07e", "#41453b", "#5c6252"
    bag = [spl("m0", [(0, .15, .005, .12), (0, .33, .01, .135), (0, .57, -.005, .11)], C),
           spl("m1", [(.055, .14, 0, .11), (.065, .34, .0, .115), (.045, .57, -.01, .095)], C, .05),
           spl("m2", [(-.055, .14, 0, .11), (-.065, .34, .0, .115), (-.045, .57, -.01, .095)], C, .05),
           box("flat", [0, .02, 0], [.6, .09, .6], C, mode="sub", blend=.03)]
    lid = [grp("lid", [box("top", [0, .655, -.005], [.27, .13, .22], L_, round=.75), box("brim", [0, .60, -.002], [.285, .036, .235], L_, round=.6, blend=.02),
                       box("zip", [0, .66, .112], [.19, .006, .03], L_, mode="sub", blend=.004)])]
    pockets = [box("front", [0, .185, .135], [.23, .20, .09], D, round=.55), box("fflap", [0, .272, .145], [.235, .06, .095], L_, round=.5),
               box("upper", [0, .44, .106], [.19, .23, .05], C, round=.5),
               box("side", [.16, .19, .0], [.075, .19, .16], D, round=.55, mirror="x"), box("shem", [.163, .285, 0], [.078, .022, .165], K, round=.5, mirror="x")]
    belt = [spl("wing", [(.10, .11, -.08, .045), (.19, .10, -.02, .042), (.20, .09, .09, .030)], ST, mirror="x"),
            spl("shoulder", [(.075, .60, -.10, .024), (.10, .55, -.17, .028), (.11, .36, -.17, .028), (.12, .18, -.12, .018)], ST, mirror="x"),
            box("backpad", [0, .37, -.105], [.20, .38, .05], ST, round=.5)]
    webs = [bent("vert", [(.065, .66, .098), (.065, .60, .128), (.065, .50, .140), (.065, .32, .150), (.065, .27, .197), (.065, .12, .185)], .0095, K, f=.03, mirror="x"),
            bent("comp", [(.10, .46, .125), (.175, .46, .05), (.17, .46, -.05)], .009, K, f=.04, mirror="x"),
            bent("haul", [(-.04, .70, -.06), (-.03, .745, -.07), (.03, .745, -.07), (.04, .70, -.06)], .009, K, f=.02)]
    buckles = [box("b1", [.065, .545, .143], [.034, .040, .022], K, round=.25, mirror="x"), box("b2", [.065, .235, .202], [.034, .040, .022], K, round=.25, mirror="x")]
    return "Large hiking backpack: top lid, front and side pockets, compression straps with buckles, padded shoulder straps and hip belt", [layer("Canvas", "canvas", bag+lid, hollow=True), layer("Canvas_shade", "canvas", pockets, hollow=True), layer("Cloth_padding", "cloth", belt, hollow=True), layer("Cloth_webbing", "cloth", webs), layer("Plastic_buckles", "plastic", buckles)], {"setting": ["camp", "forest"]}


@piece("mosquito_net")
def mosquito_net():
    # canopy 2.3 m high, 1.7 m across at the floor, hung from a loop
    W, H, R_ = "#e8e9e4", "#d6d8d2", "#b7aa90"
    outer = [lathe("cone", [0, 0, 0], [[.77, .0], [.66, .25], [.47, .80], [.33, 1.35], [.24, 1.90], [.23, 1.96]], W),
             grp("folds", [spl("f", [(0, .045, .775, .055), (0, .55, .53, .040), (0, 1.25, .33, .022), (0, 1.90, .232, .012)], W)], repeat=rad(11, 0), blend=.07),
             box("floor", [0, -.2, 0], [3, .4, 3], W, mode="sub"),
             lathe("inside", [0, 0, 0], [[.745, -.05], [.635, .25], [.445, .80], [.305, 1.35], [.215, 1.90], [.205, 2.0]], H, mode="sub"),
             poly("opening", [(-.11, -.1), (.11, -.1), (.004, 1.25), (-.004, 1.25)], .1, 1.2, H, mode="sub")]
    top = [lathe("cap", [0, 0, 0], [[.245, 1.955], [.19, 2.03], [.09, 2.09], [.015, 2.15]], W), torus("band", [0, 1.955, 0], .232, .022, H)]
    loop = [torus("loop", [0, 2.19, 0], .045, .013, R_, axis="z")]
    return "Bed canopy mosquito net: pointed cap on a hoop, cloth falling in broad folds, open slit at the front", [layer("Cloth_net", "linen", [grp("canopy", outer)]+top, hollow=True), layer("Rope", "rope", loop)], {"mount": "ceiling", "setting": ["home", "camp"]}


@piece("tiki_torch")
def tiki_torch():
    # bamboo garden torch 1.55 m, unlit
    B, BD, WK, WD, M, C = "#c99c55", "#a87d3e", "#d6ad66", "#b48a48", "#4d4640", "#e6dcc4"
    pole = [cyl("pole", [0, .57, 0], .019, 1.14, B), *[torus(f"node{i}", [0, y, 0], .019, .0045, BD) for i, y in enumerate((.20, .52, .84))]]
    core = [lathe("basket", [0, 0, 0], [[.022, 1.10], [.040, 1.18], [.068, 1.28], [.088, 1.38], [.078, 1.44]], WD),
            lathe("in", [0, 0, 0], [[.062, 1.30], [.064, 1.46]], WD, mode="sub")]
    ribs = [grp("ribs", [bent("r", [(0, 1.04, .020), (0, 1.18, .044), (0, 1.28, .072), (0, 1.38, .092), (0, 1.445, .082)], .0078, WK, f=.04, seg=3)], repeat=rad(12, 0))]
    bands = [torus(f"b{i}", [0, y, 0], r, t, WK) for i, (y, r, t) in enumerate(((1.12, .030, .010), (1.30, .080, .012), (1.34, .089, .012), (1.38, .095, .012), (1.44, .081, .012)))]
    can = [cyl("can", [0, 1.45, 0], .056, .07, M, round=.15), cyl("lip", [0, 1.49, 0], .042, .016, M), cyl("spout", [0, 1.505, 0], .013, .024, M)]
    wick = [cyl("wick", [0, 1.53, 0], .0105, .04, C, round=.5)]
    return "Unlit tiki torch: bamboo pole, woven head with ribs and bands, fuel can with wick", [layer("Bamboo", "bamboo", pole, hollow=True), layer("Wicker", "wicker", core+ribs+bands, hollow=True), layer("Steel", "steel", can, hollow=True), layer("Cotton", "cotton", wick)], {"setting": ["garden"], "sockets": {"flame": {"for": "fire", "at": [0, 1.555, 0], "size": .05}}}


@piece("beach_umbrella")
def beach_umbrella():
    # canopy 1.8 m, 2.1 m high, stuck upright but tilted towards the front left
    W, BL, P_, K = "#f1f0ea", "#4d8ccc", "#e3e4e4", "#9aa0a6"
    def dome(rise, c): return [lathe("outer", [0, 0, 0], [[.905+rise, 1.56-rise], [.90+rise, 1.70], [.87+rise, 1.755], [.66+rise, 1.90+rise], [.35+rise, 2.01+rise], [.04, 2.07+rise]], c),
                               lathe("inner", [0, 0, 0], [[.875, 1.50], [.872, 1.70], [.84, 1.735], [.64, 1.872], [.34, 1.978], [.02, 2.04]], c, mode="sub"),
                               grp("gaps", [cyl("g", [0, 1.56, .9], .055, .3, c, axis="z")], repeat=rad(16, 0), mode="sub")]
    def wedge(): return grp("wedges", [grp("one", [poly("w", [(0, 0), (1.3, -.2586), (1.3, .2586)], -.6, .6, BL, rotate=[90, 0, 0])])], at=[0, 1.9, 0], repeat=rad(8, 0))
    white = [grp("white", dome(0, W))]
    blue = [grp("blue", [wedge(), {**grp("skin", dome(.006, BL)), "mode": "intersect"}])]
    pole = [cyl("pole", [0, 1.05, 0], .022, 2.1, P_), cyl("spike", [0, .12, 0], .027, .24, P_, round=.2), ball("finial", [0, 2.10, 0], .07, P_),
            grp("spokes", [rod("s", (0, 1.73, .02), (0, 1.73, .855), .011, P_)], repeat=rad(8, 0)), grp("struts", [rod("t", (0, 1.50, .02), (0, 1.735, .42), .010, P_)], repeat=rad(8, 0)),
            rod("hub", (0, 2.04, 0), (0, 1.75, 0), .028, P_)]
    collar = [cyl("runner", [0, 1.50, 0], .038, .07, K, round=.2), cyl("clamp", [0, .82, 0], .032, .09, K, round=.2)]
    T_ = lambda n, k: grp(n, k, at=[.19, .0, -.17], rotate=[12, 0, 11])
    return "Striped beach umbrella with scalloped canopy on a white pole, tilted", [layer("Cloth_white", "canvas", [T_("w", white)], hollow=True), layer("Cloth_blue", "canvas", [T_("b", blue)], hollow=True), layer("Aluminium", "aluminium", [T_("p", pole)], hollow=True, finish="painted"), layer("Plastic", "plastic", [T_("c", collar)])], {"setting": ["garden"]}


@piece("beach_towel")
def beach_towel():
    # rolled striped towel: .52 long, roll 17 cm, loose end lying in front
    T_, Y, TD = "#43b0bd", "#f2cd55", "#2f8a96"
    def body(c):
        return [cyl("roll", [0, .086, -.07], .086, .52, c, axis="x", round=.12),
                box("tail", [0, .022, .045], [.52, .036, .29], c, round=.5, blend=.035)]
    spiral = [(r*math.sin(a), r*math.cos(a)) for a, r in ((math.pi+i*math.pi/2.6, .076-i*.0045) for i in range(15))]
    cuts = [spl(f"spiral{s}", [(s*.262, .086+y, -.07+z, .0065) for z, y in spiral], TD, mode="sub", blend=.004) for s in (-1, 1)]
    cuts += [box("edge", [0, .022, .19], [.6, .004, .10], TD, mode="sub", blend=.003)]
    teal = body(T_)+cuts
    yellow = [grp("stripes", [box("band", [0, .1, 0], [.062, .4, .7], Y, repeat=lin(4, 1, 1, .13, 0, 0)), {**grp("skin", bigger(body(Y), .0028, Y)+cuts), "mode": "intersect", "blend": .001}])]
    return "Rolled beach towel with yellow and turquoise stripes, its end lying flat", [layer("Cotton", "cotton", teal, hollow=True), layer("Cotton_stripes", "cotton", yellow, hollow=True)], {"setting": ["home", "bath"]}


@piece("beach_chair")
def beach_chair():
    # folding deck chair 0.62 wide, 0.98 high, 1.0 deep
    W, WD, T_, C = "#c99763", "#ab7c4c", "#48aebc", "#f0ede4"
    def stick(n, x, a, b, w=.028, t=.045, c=W, **k):
        dz, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dz, dy)
        return box(n, P(x, (a[1]+b[1])/2, (a[0]+b[0])/2), P(w, t, l+t*.6), c, rotate=[round(math.degrees(math.atan2(-dy, dz)), 3), 0, 0], round=.3, mirror="x", **k)
    frame = [stick("long", .285, (.43, .025), (-.43, .955)), stick("leg", .318, (-.50, .025), (.25, .50)), stick("prop", .30, (.02, .025), (-.14, .25), w=.04, c=WD),
             stick("arm", .345, (-.24, .515), (.40, .515), w=.055, t=.028), stick("post", .345, (.20, .06), (.29, .505), w=.026, t=.04, c=WD),
             rod("top", (-.30, .93, -.405), (.30, .93, -.405), .020, WD), rod("front", (-.30, .065, .39), (.30, .065, .39), .020, WD),
             rod("back_foot", (-.32, .05, -.47), (.32, .05, -.47), .018, WD), rod("mid", (-.31, .10, -.04), (.31, .10, -.04), .016, WD),
             rod("armpin", (.25, .13, .22), (.35, .13, .22), .016, WD, mirror="x")]
    path = [(-.41, .95), (-.25, .66), (-.09, .41), (.04, .27), (.17, .215), (.30, .15), (.395, .085)]
    white, teal = [], []
    for i in range(7):
        x = -.225+i*.075
        for j, (a, b) in enumerate(zip(path, path[1:])):
            dz, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dz, dy)
            (teal if i % 2 == 0 else white).append(box(f"s{i}_{j}", P(x, (a[1]+b[1])/2, (a[0]+b[0])/2), P(.0754, .015, l+.012), T_ if i % 2 == 0 else C, rotate=[round(math.degrees(math.atan2(-dy, dz)), 3), 0, 0]))
    return "Wooden deck chair with a sagging striped canvas seat and arm rests", [layer("Wood", "lumber", frame), layer("Canvas_blue", "canvas", teal), layer("Canvas_white", "canvas", white)], {"setting": ["garden"]}


@piece("swim_ring")
def swim_ring():
    # inflatable ring 0.84 across, tube 0.22 thick, lying flat
    W, Y, PK, T_ = "#f2f0ea", "#f4cb45", "#e9789c", "#45b5c0"
    R, t = .30, .11
    def tube(n, rise, c):
        prof = [P(R+(t+rise)*math.cos(a), (t+rise)*math.sin(a)) for a in (math.radians(q) for q in (-86, -62, -31, 0, 31, 62, 86))]
        return grp(n, [lathe("out", [0, t, 0], prof, c), cyl("in", [0, t, 0], R-(t+rise)*.985, 4*t, c, mode="sub")])
    def sector(n, deg, c): return grp(n, [poly("w", [(0, 0), (.6, -.1608), (.6, .1608)], -.3, .3, c, rotate=[90, 0, 0])], rotate=[0, deg, 0])
    def paint(n, degs, c): return grp(n, [grp("where", [sector(f"w{i}", d, c) for i, d in enumerate(degs)]), {**tube("skin", .0035, c), "mode": "intersect"}])
    white = [tube("ring", 0, W), rod("valve", (.0, .20, .345), (0, .222, .362), .016, W, round_=.4)]
    return "Inflatable swim ring with yellow, pink and turquoise bands on white, small valve", [layer("Plastic", "plastic", white, hollow=True, rough=.25), layer("Plastic_yellow", "plastic", [paint("y", (90, 270), Y)], hollow=True, rough=.25), layer("Plastic_pink", "plastic", [paint("p", (30, 210), PK)], hollow=True, rough=.25), layer("Plastic_blue", "plastic", [paint("t", (150, 330), T_)], hollow=True, rough=.25)], {"setting": ["garden", "bath"]}


@piece("army_uniform")
def army_uniform():
    # real size 1.52 m from trouser hem to collar, 0.86 m across the sleeves; hangs empty
    C, D, B, IN, BT = "#a3a274", "#66734a", "#8d7450", "#6d704e", "#454a30"
    def torso(c): return [*ovals("body", [(.87, .215, .118, 0), (1.12, .198, .108, 0), (1.39, .232, .116, 0)], c, .06),
                          spl("shoulder", [(-.19, 1.43, 0, .070), (0, 1.465, 0, .078), (.19, 1.43, 0, .070)], c, .06)]
    SL = [((s*.225, 1.42, 0), (s*.375, .80, .015)) for s in (1, -1)]
    def lerp(a, b, t): return [a[i]+(b[i]-a[i])*t for i in range(3)]
    def sleeves(c): return [rod(f"sleeve{i}", a, b, .063, c, blend=.012) for i, (a, b) in enumerate(SL)] + [ball("cap", [.22, 1.415, 0], .135, c, mirror="x", blend=.03)]
    def hip(c): return [box("hip", [0, .93, 0], [.37, .22, .19], c, round=.55)]
    def legs(c): return [rod("leg", (.092, .94, 0), (.118, .0, 0), .083, c, mirror="x", blend=.015)]
    def patches(n, c, rows): return [grp(f"{n}{i}", [ball("a", [x, y, 0], [w, h, .7], c, rotate=[0, 0, r]), ball("b", [x+w*.35, y-h*.45, 0], [w*.6, h*.9, .7], c, rotate=[0, 0, -r], blend=.02)]) for i, (x, y, w, h, r) in enumerate(rows)]
    def camo(n, base, rows, c, rise, cuts=()): return grp(n, [grp("where", patches(n, c, rows)), {**grp("skin", bigger(base(c), rise, c)), "mode": "intersect", "blend": .002}, *cuts])
    hem = box("hem", [0, .66, 0], [.56, .42, .5], IN, mode="sub")
    ends = [rod(f"bore{i}", lerp(a, b, .9), lerp(a, b, 1.12), .046, IN, mode="sub") for i, (a, b) in enumerate(SL)]
    neck = cyl("neck", [0, 1.57, 0], .064, .16, IN, mode="sub")
    jcuts = [hem, *ends, neck]
    jbase = lambda c: torso(c)+sleeves(c)
    jk = [*torso(C), box("hem", [0, .66, 0], [.56, .42, .5], IN, mode="sub"), *sleeves(C), *[rod(f"cuff{i}", lerp(a, b, .92), b, .069, C) for i, (a, b) in enumerate(SL)], *ends,
          grp("stand", [lathe("o", [0, 1.515, 0], [[.086, -.03], [.074, .04]], D), lathe("i", [0, 1.515, 0], [[.070, -.08], [.062, .08]], IN, mode="sub"),
                        poly("slit", [(-.008, -.03), (.008, -.03), (.022, .06), (-.022, .06)], 0, .2, IN, mode="sub")]), neck]
    pk = (("a", .105, 1.285, .105, .095), ("b", -.105, 1.285, .105, .095), ("c", .11, 1.00, .12, .11), ("d", -.11, 1.00, .12, .11))
    pockets = [grp("pockets", [grp("where", [box(n, [x, y, .15], [w, h, .2], C, round=.0) for n, x, y, w, h in pk]), {**grp("skin", bigger(torso(C), .009, C)), "mode": "intersect", "blend": .003}]),
               grp("placket", [grp("where", [box("p", [0, 1.17, .15], [.042, .60, .2], C)]), {**grp("skin", bigger(torso(C), .007, C)), "mode": "intersect", "blend": .002}])]
    flaps = [grp("flaps", [grp("where", [box(n, [x, y+h/2, .15], [w+.012, .034, .2], BT) for n, x, y, w, h in pk]), {**grp("skin", bigger(torso(BT), .017, BT)), "mode": "intersect", "blend": .003}])]
    jd = [camo("d", jbase, ((-.13, 1.40, .15, .085, 25), (.11, 1.17, .13, .09, -30), (-.09, 1.00, .15, .08, 10), (.31, 1.15, .14, .11, 60), (-.34, .93, .13, .12, -50)), D, .0035, jcuts)]
    jb = [camo("b", jbase, ((.12, 1.42, .13, .08, -20), (-.12, 1.19, .14, .08, 35), (.10, .93, .14, .075, -15), (-.30, 1.24, .12, .12, -55), (.36, .90, .13, .10, 40)), B, .0048, jcuts)]
    lends = [rod("legbore", (.1165, .06, 0), (.119, -.05, 0), .066, IN, mode="sub", mirror="x")]
    tbase = lambda c: hip(c)+legs(c)
    belt = [grp("belt", [grp("where", [box("b", [0, .835, 0], [.6, .04, .5], D)]), {**grp("skin", bigger(hip(D)+legs(D), .007, D)), "mode": "intersect"}])]
    cargo = [box("cargo", [.182, .50, .0], [.045, .17, .115], C, round=.25, rotate=[0, 0, 1.6], mirror="x"), rod("hemband", (.116, .075, 0), (.1185, .025, 0), .089, C, mirror="x")]
    cargo_f = [box("cargoflap", [.184, .585, 0], [.052, .038, .122], D, round=.25, rotate=[0, 0, 1.6], mirror="x")]
    tr = [*hip(C), *legs(C), *cargo, box("floor", [0, -.1, 0], [.8, .2, .6], C, mode="sub"), *lends]
    td = [camo("td", tbase, ((-.13, .68, .11, .17, 15), (.12, .42, .10, .15, -25), (-.11, .17, .12, .12, 30), (.09, .80, .12, .09, 0)), D, .0035, lends)]
    tb = [camo("tb", tbase, ((.11, .66, .12, .13, -35), (-.12, .43, .11, .13, 20), (.12, .18, .11, .14, 10)), B, .0048, lends)]
    buttons = [cyl(f"btn{i}", [0, y, z], .009, .012, BT, axis="z", round=.4) for i, (y, z) in enumerate(((1.38, .123), (1.26, .119), (1.14, .115), (1.02, .121)))]
    return "Camouflage army uniform: stand collar jacket with four flap pockets, placket and full sleeves, cargo trousers", [layer("Cotton_jacket", "cotton", jk+pockets, hollow=True), layer("Cotton_jacket_dark", "cotton", jd, hollow=True), layer("Cotton_flaps", "cotton", flaps, hollow=True), layer("Cotton_jacket_brown", "cotton", jb, hollow=True), layer("Cotton_trousers", "cotton", tr, hollow=True), layer("Cotton_trousers_dark", "cotton", td+belt+cargo_f, hollow=True), layer("Cotton_trousers_brown", "cotton", tb, hollow=True), layer("Plastic_buttons", "plastic", buttons)], {"is": "army_uniform", "setting": ["camp", "battlefield"]}


@piece("roof_tiles_stack")
def roof_tiles_stack():
    # eight S shaped clay pantiles, each 36 x 42 cm, laid straight on top of each other
    A, E = "#cd7f57", "#b96e49"
    a, s, t, step, L = .09, .036, .019, .030, .42
    R = (a*a+s*s)/(2*s); y0 = s+t/2
    def arc(n, x, up_):
        yc = y0-up_*(R-s)
        return grp(n, [cyl("o", [x, yc, 0], R+t/2, L, A, axis="z"), cyl("i", [x, yc, 0], R-t/2, L+.1, A, axis="z", mode="sub"), bx("clip", x-a, x+a, y0-s-t, y0+s+t, -L, L, A, mode="intersect")])
    # the lath nib under the back edge stands on the tile below
    nib = bx("nib", -a-.012, -a+.012, y0+s-step+t/2-.003, y0+s, -L/2, -L/2+.035, E)
    tile = grp("tile", [arc("up", -a, 1), arc("down", a, -1), nib])
    stack = grp("stack", [tile], repeat=lin(1, 8, 1, 0, step, 0))
    return "Stack of eight S shaped clay roof tiles with lath nibs", [layer("Terracotta", "terracotta", [stack])]


run(__file__)
