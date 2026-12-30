"""Grow sheet 17, rows 3 and 4: pool floats, boards, boats and fishing gear."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


def plan(n, half, y0, y1, c, soft=.01, **k):
    """Flat board with a convex outline: half = [(x, z), ...] right side from the back end to the front end, mirrored."""
    pts = [(x, z) for x, z in half]
    pts += [(-x, z) for x, z in reversed(half) if x > 1e-6]
    return grp(n, [poly("o", pts, -y1, -y0, c, soft=soft, rotate=[90, 0, 0])], **k)


@piece("pool_float_flamingo")
def pool_float_flamingo():
    # real size: ring 1.12 m across, 1.15 m to the top of the head; faces +z
    PK, PK2, W, K = "#f286ab", "#e66f98", "#f4efe8", "#23222a"
    ring_ = spl("float", [[.385 * sn(a), .165, -.02 + .385 * cs(a), .165] for a in range(0, 361, 45)], PK)
    neck = spl("neck", [[0, .22, .38, .13], [0, .46, .46, .085], [0, .66, .31, .072], [0, .88, .27, .068], [0, 1.03, .39, .074], [0, 1.02, .50, .08]], PK, blend=.07)
    head = ball("head", [0, 1.015, .50], [.17, .175, .21], PK, blend=.04)
    tail = spl("tail", [[0, .22, -.48, .13], [0, .36, -.60, .085], [0, .52, -.66, .018]], PK, blend=.07)
    wing = grp("wing", [ball("wing", [.50, .25, -.14], [.17, .30, .56], PK, rotate=[-12, 0, 0]),
                        spl("g1", [[.60, .30, .05, .012], [.60, .27, -.16, .012], [.55, .34, -.38, .012]], PK2, mode="sub", blend=.012),
                        spl("g2", [[.59, .22, .03, .012], [.595, .18, -.16, .012], [.56, .22, -.34, .012]], PK2, mode="sub", blend=.012)], mirror="x", blend=.02)
    seam = torus("seam", [0, .165, -.02], .55, .006, PK2, mode="sub")
    beak = [spl("bill", [[0, 1.01, .575, .058], [0, .975, .665, .046], [0, .93, .695, .038]], W),
            spl("tip", [[0, .945, .69, .042], [0, .875, .70, .030], [0, .815, .675, .012]], K)]
    eyes = grp("eyes", [ball("white", [.07, 1.045, .545], .060, W), ball("pupil", [.091, 1.048, .561], .036, K)], mirror="x")
    valve = cyl("valve", [-.30, .315, -.30], .022, .03, W, round=.3)
    return "Inflatable flamingo swim ring: ring, S neck, hooked black-tipped bill, side wings, upturned tail", [
        layer("Plastic", "plastic", [ring_, seam, neck, head, tail, wing, valve], hollow=True, rough=.25),
        layer("Plastic_bill", "plastic", beak + [eyes], hollow=True, rough=.25)], {"mount": "water", "depicts": "flamingo"}


@piece("air_raft")
def air_raft():
    # real size 1.85 x .76 m, 17 cm high at the pillow; pillow at the back (-z)
    Y, D = "#f5c42c", "#dba81c"
    tubes = [spl(f"tube{i}", [[x, .065, -.80, .062], [x, .065, 0, .065], [x, .065, .86, .062]], Y, blend=.012) for i, x in enumerate((-.30, -.18, -.06, .06, .18, .30))]
    web = bx("web", -.30, .30, .04, .085, -.82, .86, Y, round=.3, blend=.012)
    ends = [spl("foot", [[-.31, .055, .87, .05], [0, .055, .885, .05], [.31, .055, .87, .05]], Y, blend=.02),
            spl("head_end", [[-.31, .06, -.82, .06], [0, .06, -.83, .06], [.31, .06, -.82, .06]], Y, blend=.02)]
    pillow = [spl("pillow", [[-.29, .125, -.77, .075], [-.1, .13, -.77, .092], [.1, .13, -.77, .092], [.29, .125, -.77, .075]], Y, blend=.015),
              bx("weld", -.33, .33, .075, .25, -.662, -.648, D, mode="sub", blend=.015)]
    valve = [cyl("v", [.385, .075, -.55], .024, .03, "#eae3cf", axis="x", round=.3, mirror="x")]
    return "Inflatable lilo: six air tubes, welded ends, fat pillow, side valves", [layer("Plastic", "plastic", tubes + [web] + ends + pillow + valve, hollow=True, rough=.25)], {"mount": "water"}


@piece("life_ring")
def life_ring():
    # real size: ring 73 cm, 88 cm with the grab line; upright, face to +z
    R, W, L, cy = "#d9362b", "#f2eee6", "#e4dcc6", .438
    R_, t = .295, .068
    ring_ = torus("ring", [0, cy, 0], R_, t, R, axis="z")
    bands = grp("bands", [torus("b", [0, cy, 0], R_, t + .004, W, axis="z"),
                          grp("where", [box("d1", [0, cy, 0], [1.2, .085, .3], W, rotate=[0, 0, 45]), box("d2", [0, cy, 0], [1.2, .085, .3], W, rotate=[0, 0, -45])], mode="intersect")])
    def at(a, r, z=0): return [r * cs(a), cy + r * sn(a), z]
    rope_ = [spl(f"line{i}", [at(a, .360) + [.010], at(a + 22, .395) + [.010], at(a + 45, .428) + [.010], at(a + 68, .395) + [.010], at(a + 90, .360) + [.010]], L) for i, a in enumerate((45, 135, 225, 315))]
    ties = [rod(f"tie{i}", at(a, .345, -.0), at(a, .370), .015, L) for i, a in enumerate((45, 135, 225, 315))]
    return "Life ring: red ring, four white bands, grab line looped from band to band", [layer("Plastic", "plastic", [ring_, bands], hollow=True), layer("Rope", "rope", rope_ + ties)], {"mount": "wall"}


@piece("scuba_tank")
def scuba_tank():
    # real size: bottle 19 cm across, 70 cm with the valve
    Y, K, C, K2 = "#ecd01f", "#2a2b2e", "#c3c8cc", "#44464b"
    bottle = [lathe("bottle", [0, 0, 0], [[.09, .03], [.095, .06], [.095, .50], [.088, .55], [.06, .59], [.03, .605], [.026, .625]], Y)]
    boot = [lathe("boot", [0, 0, 0], [[.098, 0], [.104, .012], [.104, .125], [.099, .135]], K),
            cyl("foot_groove", [0, .112, 0], .2, .007, K, mode="sub"), cyl("core", [0, .112, 0], .097, .02, K),
            lathe("band", [0, 0, 0], [[.101, .385], [.101, .43]], K),
            bx("buckle", .085, .122, .37, .445, -.028, .028, K2, round=.15)]
    valve = [cyl("neck", [0, .635, 0], .022, .035, C), cyl("block", [0, .668, 0], .025, .05, C, round=.25), cyl("cross", [0, .668, 0], .017, .10, C, axis="x"),
             cyl("cap", [0, .70, 0], .012, .022, C, round=.3)]
    knobs = [cyl("knob", [.063, .668, 0], .029, .035, K, axis="x", round=.25), cyl("port", [-.058, .668, 0], .022, .03, K, axis="x", round=.2)]
    hose = [spl("hose", [[-.06, .668, 0, .011], [-.135, .66, .01, .011], [-.168, .52, .03, .011], [-.168, .30, .04, .011], [-.150, .19, .05, .011]], K)]
    reg = [cyl("reg", [-.150, .165, .055], .050, .042, K, axis="z", round=.3), cyl("face", [-.150, .165, .082], .030, .016, C, axis="z", round=.3),
           bx("mouth", -.118, -.085, .145, .185, .038, .072, K2, round=.4), rod("elbow", [-.150, .20, .052], [-.150, .165, .055], .018, K2)]
    return "Scuba cylinder: yellow bottle, black boot and strap, chrome valve, hose to a second stage", [
        layer("Steel", "steel", bottle, finish="painted", hollow=True), layer("Brass_valve", "stainless_steel", valve), layer("Rubber", "rubber", boot + knobs + hose + reg)]


@piece("diving_board")
def diving_board():
    # real size: board 3.0 x .48 m, deck .50 m up, rails to 1.35 m; tip toward +z
    B, B2, W, S_ = "#8fd4e6", "#72bfd6", "#e8e9e6", "#c6ccd1"
    board = [bx("board", -.24, .24, .44, .51, -1.2, 1.8, B, round=.12),
             grp("grip", [bx("g", -.20, .20, .502, .53, 1.20, 1.235, B2, mode="add")], repeat=lin(1, 1, 6, 0, 0, .09))]
    stand = [bx("base", -.27, .27, 0, .045, -.50, .10, W, round=.15),
             box("pedestal", [0, .20, -.20], [.36, .32, .34], W, cone=.3, round=.06),
             bx("saddle", -.21, .21, .33, .40, -.28, -.12, W, round=.2),
             cyl("roller", [0, .405, -.20], .040, .54, S_, axis="x", round=.2),
             cyl("knob", [.28, .405, -.20], .065, .03, "#8d9398", axis="x", round=.25, mirror="x"),
             bx("anchor_base", -.29, .29, 0, .035, -1.28, -1.06, W, round=.15),
             bx("anchor_post", .10, .18, 0, .45, -1.20, -1.12, W, mirror="x"),
             cyl("anchor_pin", [0, .44, -1.16], .03, .50, S_, axis="x")]
    rails = [bent("rail", [(.29, .47, -.62), (.29, 1.20, -.58), (.29, 1.33, -.40), (.29, 1.33, -1.05), (.29, 1.12, -1.20), (.29, .02, -1.36)], .024, S_, f=.14, mirror="x"),
             rod("mid", [.29, .85, -1.245], [.29, .85, -.60], .018, S_, mirror="x"),
             rod("fix_front", [.21, .475, -.62], [.29, .475, -.62], .024, S_, round_=1, mirror="x"),
             rod("fix_back", [.14, .40, -1.16], [.29, .40, -1.25], .022, S_, mirror="x"),
             cyl("foot", [.29, .012, -1.36], .05, .024, S_, mirror="x")]
    return "Diving board: long sprung plank with tread strips, roller fulcrum on a pedestal, back anchor, two hand rails", [
        layer("Plastic", "plastic", board, rough=.6), layer("Steel", "steel", stand, finish="painted", hollow=True), layer("Stainless", "stainless_steel", rails)], {"setting": ["garden"]}


@piece("body_board")
def body_board():
    # real size 1.05 x .57 m, 6 cm thick; nose toward +z, lies flat
    Y, Y2, B, K = "#f6d63c", "#e3bd25", "#2f93c9", "#27282c"
    half = [(.19, -.52), (.235, -.38), (.275, -.05), (.285, .15), (.262, .32), (.215, .43), (.13, .505), (0, .525)]
    def notch(): return ball("notch", [0, .03, -.66], [.40, .9, .34], B, mode="sub", blend=.015)
    bottom = grp("bottom", [plan("b", half, 0, .030, B, soft=.014), notch()])
    top = grp("top", [plan("t", [(x * .985, z * .99) for x, z in half], .024, .064, Y, soft=.018), notch(),
                      spl("channel", [[.19, .068, -.42, .012], [.215, .068, -.1, .012], [.20, .068, .18, .012], [.13, .068, .36, .012]], Y2, mode="sub", blend=.008),
                      spl("channel2", [[-.19, .068, -.42, .012], [-.215, .068, -.1, .012], [-.20, .068, .18, .012], [-.13, .068, .36, .012]], Y2, mode="sub", blend=.008)])
    leash = [cyl("plug", [.02, .068, .34], .030, .014, K, round=.4),
             spl("cord", [[.02, .072, .34, .008], [.075, .072, .24, .008], [.04, .072, .12, .008], [.08, .074, .03, .008]], K),
             box("cuff", [.088, .078, -.025], [.085, .038, .12], K, rotate=[0, -14, 0], round=.35),
             box("strap", [.088, .098, -.025], [.092, .012, .035], "#4a4c52", rotate=[0, -14, 0], round=.3)]
    return "Body board: yellow foam deck with two channels, blue slick bottom, crescent tail, wrist leash", [
        layer("Foam", "foam", [bottom, top]), layer("Rubber", "rubber", leash)], {"mount": "water"}


@piece("paddleboard")
def paddleboard():
    # real size 3.2 x .82 m, 13 cm thick; inflatable; nose toward +z, paddle lies on the deck
    W, B, T, K, O, G = "#eff0ec", "#2b9cc4", "#2f9fb4", "#33363b", "#eda52c", "#7d848b"
    half = [(.20, -1.59), (.29, -1.42), (.37, -.90), (.41, -.10), (.40, .45), (.35, .95), (.25, 1.32), (.13, 1.52), (0, 1.60)]
    hull = plan("hull", half, 0, .13, W, soft=.05)
    rail = plan("rail", [(x + .008, z * 1.005) for x, z in half], .022, .082, B, soft=.02)
    pad = plan("pad", [(.29, -1.30), (.31, -.60), (.31, .10), (.26, .40), (.13, .56), (0, .58)], .11, .137, T, soft=.006)
    kick = plan("kick", [(.25, -1.34), (.30, -.90), (.305, -.70), (0, -.55)], .11, .142, K, soft=.006)
    line = grp("stripe", [bent("v", [(.30, .140, -.72), (0, .142, -.53), (-.30, .140, -.72)], .016, O, f=.04)])
    handle = [bx("h", -.045, .045, .13, .165, -.09, .09, K, round=.4), cyl("valve", [0, .135, -1.45], .045, .02, G, round=.3),
              bx("nose_grip", -.07, .07, .12, .155, 1.42, 1.47, B, round=.4)]
    bungee = [rod("x1", [-.24, .137, .72], [.24, .137, 1.15], .013, K), rod("x2", [.24, .137, .72], [-.24, .137, 1.15], .013, K),
              rod("x3", [-.24, .137, .72], [.24, .137, .72], .013, K), rod("x4", [-.24, .137, 1.15], [.24, .137, 1.15], .013, K),
              cyl("eye1", [.24, .132, .72], .03, .02, K, mirror="x"), cyl("eye2", [.24, .132, 1.15], .03, .02, K, mirror="x")]
    fin = [poly("fin", [(-1.45, -.0), (-1.36, .0), (-1.36, .02), (-1.45, .02)], -.008, .008, K)]
    paddle = [rod("shaft", [.20, .172, -.62], [-.20, .172, .80], .019, K),
              rod("grip", [-.26, .172, .783], [-.14, .172, .817], .025, K, round_=1),
              plan("blade", [(.05, -.23), (.095, -.17), (.085, .06), (.022, .22), (0, .23)], -.012, .012, G, soft=.008, at=[.262, .160, -.84], rotate=[0, -15.7, 0])]
    return "Inflatable stand-up paddleboard: blue rails, deck pad with kick pad, bungee lacing, carry handle, loose paddle", [
        layer("Plastic", "plastic", [hull, rail, line] + handle + bungee, hollow=True), layer("Foam", "foam", [pad, kick]),
        layer("Aluminium_paddle", "aluminium", paddle, finish="painted")], {"mount": "water", "parts": {"paddle": part(["Aluminium_paddle"], "loose")}}


@piece("wakeboard")
def wakeboard():
    # real size 1.40 x .43 m; two boot bindings; lies flat, long side along z
    W, T, Y, PK, K, K2, S_ = "#efece2", "#25a3ad", "#f0c22e", "#e2457c", "#2c2d31", "#4a4c52", "#c9ccce"
    half = [(.14, -.70), (.19, -.63), (.215, -.35), (.215, .35), (.19, .63), (.14, .70), (0, .705)]
    half = [(0, -.705)] + half
    deck = plan("deck", half, .004, .040, W, soft=.012)
    def patch(n, c, pts, h=.044): return grp(n, [plan("o", [(x * .965, z * .985) for x, z in half], .02, h, c, soft=.004), poly("cut", pts, -.2, .2, c, mode="intersect", rotate=[90, 0, 0])])
    patches = [patch("tail", K, [(-.3, -.75), (.3, -.75), (.3, -.55), (-.3, -.45)]),
               patch("pink", PK, [(-.3, -.45), (.3, -.55), (.3, -.20), (-.3, -.02)]),
               patch("teal", T, [(-.3, -.02), (.3, -.20), (.3, .12), (-.3, .28)]),
               patch("yellow", Y, [(-.3, .28), (.3, .12), (.3, .30), (-.3, .48)])]
    fins = [bx("fin", -.008, .008, 0, .012, -.62, -.52, K, mirror="x"), bx("fin2", -.008, .008, 0, .012, .52, .62, K)]
    def boot(n, z, turn):
        return grp(n, [bx("plate", -.135, .135, .035, .07, -.15, .15, K2, round=.3),
                       ball("toe", [.05, .105, 0], [.23, .13, .19], K, blend=.025),
                       spl("ankle", [[-.035, .10, 0, .085], [-.055, .19, 0, .077], [-.062, .29, 0, .082]], K, blend=.05),
                       bx("sole", -.14, .17, .0, .068, -.2, .2, K, mode="sub"),
                       cyl("open", [-.062, .32, 0], .056, .18, K, mode="sub", round=.1),
                       torus("collar", [-.062, .305, 0], .072, .018, K2),
                       box("strap", [.04, .145, 0], [.065, .07, .21], S_, rotate=[0, 0, -22], round=.4),
                       box("strap2", [-.055, .235, 0], [.19, .045, .185], K2, round=.5),
                       bx("base", -.135, .135, .035, .07, -.10, .10, K2, round=.3)], at=[0, 0, z], rotate=[0, turn, 0])
    grips = [bx("g", .06, .15, .03, .055, -.09, -.04, K, round=.4, mirror="x"), bx("g2", .06, .15, .03, .055, .04, .09, K, round=.4, mirror="x")]
    return "Wakeboard: rounded ends, colour blocks, centre grips, two boot bindings, small fins", [
        layer("Plastic", "plastic", [deck] + patches + fins, hollow=True), layer("Rubber", "rubber", [boot("boot1", .32, -14), boot("boot2", -.32, 14)] + grips, hollow=True)], {"mount": "water"}


@piece("water_skis")
def water_skis():
    # real size: two skis 1.70 x .17 m, tips turned up toward +z, lying side by side
    W, B, B2, Y, K, K2 = "#eeeee9", "#2a6fc0", "#55b6dc", "#f1c02c", "#2c2e33", "#54575e"
    def one(n, x, z):
        flat = [plan("body", [(.070, -.83), (.080, -.70), (.084, 0), (.080, .56), (0, .565)], 0, .028, W, soft=.009),
                grp("tip", [plan("t", [(.080, -.03), (.075, .12), (.052, .23), (0, .275)], 0, .026, W, soft=.009)], at=[0, .001, .56], rotate=[-17, 0, 0])]
        def stripe(n_, c, z0, w, a, h=.033): return box(n_, [0, h - .006, z0], [.155, .012, w], c, rotate=[0, a, 0])
        def inside(n_, kids): return grp(n_, kids + [plan("in", [(.072, -.82), (.074, .55), (0, .555)], 0, .05, B, soft=.004, mode="intersect")])
        art = [inside("tailart", [stripe("s1", B, -.70, .085, 38), stripe("s2", B2, -.57, .04, 38), stripe("s3", Y, -.50, .025, 38)]),
               inside("tipart", [stripe("s4", B2, .34, .075, -38), stripe("s5", Y, .43, .032, -38), stripe("s6", B, .49, .022, -38)])]
        return grp(n, flat + art, at=[x, 0, z])
    def bind(n, x, z):
        return grp(n, [bx("plate", -.068, .068, .022, .05, -.20, .19, K2, round=.35),
                       grp("toe", [ball("dome", [0, .045, .055], [.14, .23, .22], K), ball("hole", [0, .045, .03], [.10, .17, .24], K, mode="sub"),
                                   bx("top", -.1, .1, .045, .3, -.02, .12, K, mode="intersect", blend=.012)]),
                       grp("heel", [cyl("cup", [0, .11, -.11], .065, .14, K, round=.2), cyl("in", [0, .125, -.11], .044, .15, K, mode="sub", round=.1),
                                    bx("open", -.1, .1, .03, .3, -.11, .02, K, mode="sub", blend=.02)]),
                       bx("strap", -.058, .058, .146, .166, .035, .085, "#9aa0a6", round=.4)], at=[x, 0, z])
    def splay(side, g):   # tails touch, tips spread
        return grp(g["name"] + "_", [grp("o", [g], at=[0, 0, .83])], at=[side * .072, 0, -.83], rotate=[0, side * 3.5, 0])
    return "Pair of water skis: rounded tails, turned-up tips, painted stripes, open rubber boot bindings", [
        layer("Plastic", "plastic", [splay(-1, one("ski1", 0, 0)), splay(1, one("ski2", 0, 0))], hollow=True), layer("Rubber", "rubber", [splay(-1, bind("b1", 0, -.06)), splay(1, bind("b2", 0, -.06))])], {"mount": "water"}


@piece("canoe_paddle")
def canoe_paddle():
    # real size 1.45 m, blade 19 cm wide; stands on the blade tip, blade face to +z
    A, D, L = "#d2a262", "#a8743c", "#e3bd82"
    pts = [(-.062, 0), (.062, 0), (.090, .03), (.095, .10), (.082, .34), (.050, .46), (.018, .55), (-.018, .55), (-.050, .46), (-.082, .34), (-.095, .10), (-.090, .03)]
    blade = poly("blade", pts, -.013, .013, A, soft=.012)
    ribs = [poly("rib", [(-.022, .004), (.022, .004), (.022, .40), (.008, .56), (-.008, .56), (-.022, .40)], -.0165, .0165, L, soft=.005),
            rod("stripe", [.040, .006, 0], [.040, .42, 0], .0155, D, mirror="x")]
    shaft = [rod("shaft", [0, .45, 0], [0, 1.39, 0], .0175, A),
             lathe("throat", [0, 0, 0], [[.022, .44], [.026, .50], [.0185, .62]], D)]
    grip = [lathe("flare", [0, 0, 0], [[.0175, 1.33], [.022, 1.38], [.034, 1.42]], A, blend=.01),
            spl("palm", [[-.052, 1.425, 0, .019], [-.02, 1.433, 0, .025], [.02, 1.433, 0, .025], [.052, 1.425, 0, .019]], A, blend=.018)]
    return "Canoe paddle: broad laminated blade, round shaft, palm grip", [layer("Wood", "lumber", [blade] + ribs + shaft + grip, finish="varnished")], {"mount": "held"}


@piece("kayak_plastic")
def kayak_plastic():
    # real size 2.75 x .68 m, deck .30 m up; bow toward +z
    O, O2, K, K2 = "#ee7a22", "#c95f12", "#2b2c30", "#55585e"
    def side(n, x): return spl(n, [[0, .235, -1.34, .035], [x * .75, .20, -1.0, .13], [x, .165, -.35, .19], [x, .165, .30, .19], [x * .72, .20, .95, .125], [0, .27, 1.36, .032]], O, blend=.09)
    hull = grp("hull", [side("r", .15), side("l", -.15),
                        spl("keel", [[0, .24, -1.34, .035], [0, .17, -.6, .17], [0, .17, .4, .17], [0, .27, 1.36, .032]], O, blend=.09),
                        bx("trim", -.5, .5, 0, .31, -1.5, 1.5, O, mode="intersect", blend=.045),
                        ball("cockpit", [0, .33, -.12], [.45, .52, 1.02], O2, mode="sub", blend=.015),
                        cyl("hatch_seat", [0, .32, -.86], .15, .05, O2, mode="sub", round=.1)])
    loop = [[.232 * sn(a), .310, -.12 + .525 * cs(a), .022] for a in range(0, 361, 30)]
    rim = [spl("coaming", loop, K)]
    seat = [ball("cushion", [0, .105, -.34], [.30, .09, .36], K2),
            box("back", [0, .23, -.52], [.30, .25, .07], K2, rotate=[-18, 0, 0], round=.6),
            rod("peg", [.13, .12, .22], [.19, .14, .22], .025, K, mirror="x")]
    hatch = [cyl("lid", [0, .300, -.86], .147, .032, K, round=.3), torus("lid_rim", [0, .315, -.86], .11, .012, K2)]
    lace = [rod("x1", [-.19, .312, .55], [.13, .312, .95], .014, K), rod("x2", [.19, .312, .55], [-.13, .312, .95], .014, K),
            rod("x3", [-.19, .312, .55], [.19, .312, .55], .014, K), rod("x4", [-.13, .312, .95], [.13, .312, .95], .014, K),
            cyl("e1", [.19, .305, .55], .028, .022, K, mirror="x"), cyl("e2", [.13, .305, .95], .028, .022, K, mirror="x")]
    toggles = [rod("bow_handle", [-.05, .305, 1.17], [.05, .305, 1.17], .020, K, round_=1), rod("stern_handle", [-.05, .30, -1.15], [.05, .30, -1.15], .020, K, round_=1)]
    return "Plastic sit-in kayak: pointed bow and stern, open cockpit with rim and seat, round stern hatch, bow bungees", [
        layer("Plastic", "plastic", [hull], hollow=True), layer("Rubber", "rubber", rim + seat + hatch + lace + toggles)], {"mount": "water"}


@piece("rubber_dinghy")
def rubber_dinghy():
    # real size 2.75 x 1.52 m, tubes 42 cm thick; bow toward +z; two oars stowed on the tubes
    G, G2, D, F, A, K = "#a9aeb4", "#8d9298", "#45484e", "#777c83", "#c9ccd0", "#33353a"
    u = [(-.54, .24, -1.28), (-.55, .24, -.3), (-.545, .25, .45), (-.43, .28, .98), (-.22, .31, 1.24), (0, .32, 1.31)]
    pts = u + [(-x, y, z) for x, y, z in reversed(u[:-1])]
    tube = [spl("tube", [[x, y, z, .212] for x, y, z in pts], G),
            lathe("cone", [0, 0, 0], [[.19, 0], [.13, .10], [.03, .15]], G2, blend=0)]
    tube[1] = grp("cones", [lathe("c", [0, 0, 0], [[.18, 0], [.12, .09], [.05, .12]], G2)], at=[.54, .24, -1.38], rotate=[-90, 0, 0], mirror="x")
    out = [(-.752, .235, -1.28), (-.762, .235, -.3), (-.755, .245, .45), (-.61, .275, 1.06), (-.32, .305, 1.43), (0, .315, 1.525)]
    strake = [spl("strake", [[x, y, z, .022] for x, y, z in out + [(-x, y, z) for x, y, z in reversed(out[:-1])]], D)]
    floor = [plan("floor", [(.46, -1.10), (.46, .45), (.30, .95), (0, 1.18)], .045, .12, F, soft=.015),
             spl("keel", [[0, .075, -.9, .07], [0, .08, .4, .075], [0, .18, 1.15, .06]], F)]
    transom = [bx("transom", -.42, .42, .07, .46, -1.17, -1.10, D, round=.12), bx("motor_pad", -.17, .17, .30, .485, -1.19, -1.09, K, round=.2)]
    seats = [bx("seat1", -.43, .43, .34, .385, -.52, -.32, G2, round=.3), bx("seat2", -.43, .43, .34, .385, .28, .48, G2, round=.3),
             bx("holder", .34, .42, .31, .40, -.49, -.35, D, round=.25, mirror="x"), bx("holder2", .34, .42, .31, .40, .31, .45, D, round=.25, mirror="x")]
    fit = [cyl("oarlock", [.55, .465, -.05], .036, .075, D, round=.25, mirror="x"), cyl("dee", [.55, .455, -.85], .05, .03, D, round=.3, mirror="x"),
           cyl("clip", [.55, .46, .50], .034, .05, D, round=.25, mirror="x"), torus("bow_eye", [0, .53, 1.31], .045, .016, D, axis="x")]
    def oar(x):
        return [rod("shaft", [x, .50, -.55], [x, .50, .78], .022, A), rod("grip", [x, .50, -.75], [x, .50, -.55], .030, K, round_=1),
                box("blade", [x, .505, .92], [.14, .03, .36], K, round=.45)]
    return "Inflatable boat: U of fat tubes with stern cones, floor, transom, two bench seats, rub strake and two oars", [
        layer("Rubber", "rubber", tube + strake, hollow=True, rough=.55), layer("Plastic", "plastic", floor + transom + seats + fit, hollow=True),
        layer("Aluminium_oar_1", "aluminium", oar(.55)), layer("Aluminium_oar_2", "aluminium", oar(-.55))], {"mount": "water", "parts": {"oar_1": part(["Aluminium_oar_1"], "loose"), "oar_2": part(["Aluminium_oar_2"], "loose")}}


@piece("pedal_boat")
def pedal_boat():
    # real size 2.45 x 1.60 m, 85 cm to the seat backs; bow toward +z, seats face forward
    B, W, W2, K, G = "#2a93c4", "#f0eee7", "#dcdad2", "#35373c", "#8a9097"
    pont = grp("pontoons", [spl("p", [[.55, .19, -1.02, .20], [.55, .19, -.3, .23], [.54, .19, .55, .225], [.47, .24, 1.05, .14]], B),
                            bx("flat", .2, .9, 0, .40, -1.3, 1.3, B, mode="intersect", blend=.06)], mirror="x")
    half = [(.66, -1.17), (.78, -1.02), (.80, -.3), (.78, .55), (.67, .92), (.46, 1.15), (.22, 1.23), (0, 1.25)]
    deck = grp("deck", [plan("slab", half, .31, .48, W, soft=.035),
                        bx("well", -.66, .66, .36, .7, -.52, .50, W, mode="sub", blend=.06),
                        bx("wheel_room", -.20, .20, 0, .44, -.84, -.24, W2, mode="sub")])
    console = [bx("housing", -.20, .20, .36, .55, -1.0, -.12, W, round=.3),
               bx("spine", -.11, .11, .34, .56, -.2, .48, W, round=.35, blend=.03),
               ball("dash", [0, .50, .50], [.36, .22, .30], W, blend=.05),
               bx("hollow", -.18, .18, 0, .46, -.82, -.26, W2, mode="sub"),
               bx("bow", -.34, .34, .44, .535, .66, .98, W, round=.4, blend=.05),
               bx("sternbox", .36, .66, .44, .53, -1.10, -.92, W, round=.4, mirror="x")]
    seats = [bx("base", .18, .62, .34, .49, -.56, -.16, W, round=.3, mirror="x"),
             grp("back", [box("b", [0, 0, 0], [.42, .42, .15], W, cone=.22, round=.6), ball("dish", [0, .02, .15], [.30, .34, .19], W2, mode="sub", blend=.025),
                          bx("side", -.23, -.17, -.21, .06, -.02, .12, W, round=.6, blend=.04), bx("side2", .17, .23, -.21, .06, -.02, .12, W, round=.6, blend=.04)], at=[.40, .66, -.60], rotate=[-13, 0, 0], mirror="x")]
    lip = [bent("lip", [(x, .48, z) for x, z in half[::-1]] + [(-x, .48, z) for x, z in half], .028, W, f=.12)]
    pedals = [rod("axle", [.20, .45, .34], [.56, .45, .34], .022, G, mirror="x"), bx("boss", .34, .42, .36, .48, .31, .37, W2, round=.3, mirror="x"),
              box("pedal_a", [.27, .50, .34], [.13, .09, .05], K, rotate=[30, 0, 0], round=.3, mirror="x"),
              box("pedal_b", [.50, .40, .34], [.13, .09, .05], K, rotate=[-30, 0, 0], round=.3, mirror="x"),
              rod("tiller", [0, .54, -.12], [0, .66, -.02], .022, G), ball("tknob", [0, .66, -.02], .075, K)]
    cups = [torus("cup", [.11, .545, .73], .045, .016, B, mirror="x"), torus("cup2", [.70, .485, -.05], .05, .018, B, mirror="x")]
    wheel = [cyl("hub", [0, .24, -.54], .07, .30, K, axis="x"), rod("shaft", [-.40, .24, -.54], [.40, .24, -.54], .025, G),
             grp("paddles", [bx("blade", -.16, .16, .03, .21, -.012, .012, K)], at=[0, .24, -.54], repeat=rad(8, 0, "x"))]
    return "Pedal boat: two blue floats, moulded white deck with two seats, pedals, tiller and a paddle wheel between the floats", [
        layer("Plastic_hull", "plastic", [pont], hollow=True), layer("Plastic", "plastic", [deck] + lip + console + seats + cups, hollow=True),
        layer("Steel", "steel", pedals, finish="painted"), layer("Plastic_wheel", "plastic", wheel)], {"mount": "water", "parts": {"wheel": part(["Plastic_wheel"], "spin", [0, .24, -.54], [1, 0, 0])}}


@piece("fishing_net")
def fishing_net():
    # real size 95 cm long, hoop 42 x 50 cm, bag 36 cm deep; hoop toward +z, handle to the back
    W, D, C, N, S_ = "#c6904e", "#8d5f30", "#d3ab72", "#8f969c", "#aeb4b9"
    top = .37
    def hoop(a):   # teardrop: narrow toward the handle (-z)
        return .215 * sn(a) * (1 - .22 * max(0, -cs(a))), .05 + .255 * cs(a)
    def at(a, s, r=.005):
        x, z = hoop(a); f = max(0, cs(90 * s)) ** .6
        return [x * f, top - .36 * sn(90 * s), .06 + (z - .06) * f, r]
    frame = [spl("hoop", [[hoop(a)[0], top, hoop(a)[1], .013] for a in range(0, 361, 24)], W)]
    wraps = [ball(f"wrap{a}", [hoop(a)[0], top, hoop(a)[1]], .031, D) for a in range(15, 360, 30)]
    mesh = [spl(f"m{j}_{i}", [at(i * 360 / 14 + d * 30 * k, k * .25 if k < 4 else .985) for k in range(5)], N) for j, d in enumerate((1, -1)) for i in range(14)]
    mesh += [spl(f"hem{int(s*10)}", [at(a, s, .005) for a in range(0, 361, 30)], N) for s in (.45, .8)]
    mesh += [ball("knot", [0, .012, .06], .024, N)]
    neck = [spl("yoke_r", [[.07, top, -.175, .010], [.015, top + .005, -.235, .010], [0, top + .012, -.29, .012]], S_),
            spl("yoke_l", [[-.07, top, -.175, .010], [-.015, top + .005, -.235, .010], [0, top + .012, -.29, .012]], S_),
            rod("ferrule", [0, top + .011, -.28], [0, top + .025, -.37], .019, S_)]
    grip = [rod("grip", [0, top + .025, -.37], [0, top + .075, -.62], .027, C, round_=.4), rod("cap", [0, top + .072, -.605], [0, top + .079, -.64], .030, D, round_=.3)]
    return "Landing net: wooden teardrop hoop with bindings, diamond mesh bag, steel yoke, cork handle", [
        layer("Wood", "lumber", frame + wraps, finish="varnished"), layer("Rope", "rope", mesh), layer("Steel", "stainless_steel", neck), layer("Cork", "cork", grip)], {"mount": "held"}


def treble(n, c, r=.00115):
    """A three-pointed hook: shank from y = .016 down, the bends reach y = 0, 3.3 cm across."""
    arm = [spl("bend", [[0, .019, 0, r], [0, .007, .0018, r], [0, .0017, .008, r], [0, .0042, .0145, r], [0, .0115, .0163, r * .9], [0, .020, .0160, .0003]], c),
           spl("barb", [[0, .0135, .0162, r * .8], [0, .0105, .0132, .00055], [0, .0088, .0118, .00035]], c)]
    return [grp(f"{n}{i}", arm, rotate=[0, 30 + 120 * i, 0]) for i in range(3)]


@piece("fishing_hook")
def fishing_hook():
    # real size: treble hook 5.5 cm high, stands on its three bends
    S_, S2 = "#b9bfc5", "#989fa6"
    shapes = treble("hook", S_) + [rod("shank", [0, .012, 0], [0, .046, 0], .0017, S_, round_=1),
                                   rod("sleeve", [0, .021, 0], [0, .033, 0], .0026, S2, round_=.3),
                                   torus("eye", [0, .0505, 0], .0046, .0013, S_, axis="z")]
    return "Treble fishing hook: three barbed bends, crimped shank, eye", [layer("Steel", "stainless_steel", [fine("hook", shapes, 20)])], {"mount": "surface"}


@piece("fishing_lure")
def fishing_lure():
    # real size: spinner lure 12 cm long; eye up right, tail hook with a feather tuft low left
    S_, B, Y, G, R, F, F2 = "#b9bfc5", "#dcd9cc", "#d9c53a", "#54702c", "#cf3d28", "#c6a878", "#8d6a42"
    a0, a1 = (-.022, .030), (.030, .052)
    ang = math.degrees(math.atan2(a1[1] - a0[1], a1[0] - a0[0]))
    mid = [(a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2, 0]
    prof = [[.0028, -.027], [.0062, -.019], [.0098, -.006], [.0102, .006], [.0078, .018], [.0035, .027]]
    body = grp("body", [lathe("belly", [0, 0, 0], prof, Y),
                        grp("stripes", [lathe("s", [0, 0, 0], [[r + .0005, h] for r, h in prof], G),
                                        grp("cut", [bx("c", .0005, .03, -.017, -.012, -.02, .02, G), bx("c2", .0005, .03, -.004, .001, -.02, .02, G), bx("c3", .0005, .03, .009, .014, -.02, .02, G)], mode="intersect")])],
               at=mid, rotate=[0, 0, ang - 90])
    # the stripes lie on the upper (-x before turning) side
    body["children"][1]["children"][1] = grp("cut", [bx(f"c{i}", -.03, .001, y, y + .005, -.02, .02, G) for i, y in enumerate((-.015, -.003, .009))], mode="intersect")
    wire = [rod("axle", [-.040, .0225, 0], [.052, .0613, 0], .0012, S_, round_=1),
            torus("eye", [.0555, .063, 0], .0042, .0012, S_, axis="z"), torus("swivel", [.047, .059, 0], .0028, .0012, S_, axis="y"),
            rod("drop", [.008, .040, 0], [.030, .020, 0], .0010, S_, round_=1), ball("bead2", [.047, .059, 0], .006, S_)]
    bead = [ball("bead", [-.026, .0283, 0], [.012, .012, .012], R), ball("bead_s", [-.033, .0253, 0], .0075, S_)]
    blade = [grp("blade", [ball("leaf", [0, -.020, 0], [.022, .046, .006], B)], at=[.042, .056, .004], rotate=[0, 0, 8])]
    hook1 = grp("tail_hook", treble("h", S_, .001), at=[-.050, 0, 0])
    stem = rod("tail_stem", [-.050, .017, 0], [-.040, .0225, 0], .0013, S_, round_=1)
    hook2 = grp("drop_hook", treble("g", S_, .001), at=[.030, .002, 0])
    stem2 = rod("stem2", [.030, .018, 0], [.030, .022, 0], .0014, S_, round_=1)
    tuft = [spl(f"f{i}", [[-.036, .024, 0, .0022], [-.050 - dx * .5, .019 + dy * .6, dz * .6, .0026], [-.062 - dx, .013 + dy, dz, .0004]], c)
            for i, (dx, dy, dz, c) in enumerate(((0, .008, .002, F), (.004, .001, .006, F2), (.005, -.003, -.002, F), (0, -.008, .005, F), (-.002, -.007, -.006, F2), (.002, .004, -.007, F)))]
    collar = [rod("collar", [-.040, .0225, 0], [-.035, .0246, 0], .0035, R, round_=.5)]
    T = lambda s: fine("t", s, 20)
    return "Spinner lure: striped minnow body, red bead, silver spoon blade, two treble hooks, feather tail", [
        layer("Steel", "stainless_steel", [T(wire + [stem, stem2, hook1, hook2])]), layer("Silver", "steel", [T(blade)], rough=.25, metal=.8, finish="plated"),
        layer("Plastic", "plastic", [T([body] + bead + collar)], finish="painted"), layer("Feather", "feather", [T(tuft)])], {"mount": "held"}


run(__file__)
