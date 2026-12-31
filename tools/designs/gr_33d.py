"""Grow sheet 33, rows 7 to 8: music things, plus the folded slice of cheese (repair)."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_05c import along, smooth
OUT.clear()

MUSIC = {"mount": "surface", "setting": ["theatre"]}
BLK, BLK2, DARK = "#2e2e33", "#45454b", "#1d1d21"
STEEL, CHROME, GOLD, BRASS = "#b9bec4", "#cfd3d8", "#c9a258", "#c99f4e"


def flat(n, pts, y0, y1, c, soft=0, **k):
    """Convex plate lying flat: corners (x, z), from y0 to y1."""
    q = [(x, -z) for x, z in pts]
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
    return poly(n, q, y0, y1, c, soft, rotate=[-90, 0, 0], **k)
def disc(n, x, y0, y1, z, r, c, round_=.1, **k): return cyl(n, P(x, (y0+y1)/2, z), r, round(y1-y0, 5), c, round=round_, **k)
def knobs(n, places, y0, r, h, c, mark=None):
    out = []
    for i, (x, z) in enumerate(places):
        out.append(disc(f"{n}{i}", x, y0, y0+h, z, r, c, .25))
        if mark: out.append(bx(f"{n}_m{i}", x-r*.18, x+r*.18, y0+h*.8, y0+h+.0025, z-r*.95, z, mark))
    return out


# ------------------------------------------------------------------ guitar case
def case_outline(n, y0, y1, g, c, **k):
    s = [disc("lower", -.33, y0, y1, 0, .20+g, c), disc("upper", -.02, y0, y1, 0, .152+g, c),
         bx("middle", -.28, -.04, y0, y1, -.145-g, .145+g, c),
         disc("waist_f", -.16, y0-.05, y1+.05, .205, .09-g, c, 0, mode="sub", blend=.03),
         disc("waist_b", -.16, y0-.05, y1+.05, -.205, .09-g, c, 0, mode="sub", blend=.03),
         bx("neck", .06, .50, y0, y1, -.072-g, .072+g, c, blend=.06),
         disc("tip", .50, y0, y1, 0, .072+g, c, blend=.01)]
    return grp(n, s, **k)

@piece("guitar_case")
def guitar_case():
    # hard case 1.10 m long, 40 cm wide, 12 cm high, shut, lying flat
    C, G, H = "#404047", "#bd9e5c", "#2c2c31"
    low = [case_outline("tray", 0, .062, 0, C), case_outline("piping", .050, .061, .006, G)]
    lid = [case_outline("lid_shell", .064, .118, 0, C), case_outline("lid_top", .110, .128, -.016, C, blend=.01), case_outline("lid_piping", .067, .078, .006, G)]
    handle = [bent("grip", [(-.20, .062, .150), (-.19, .062, .192), (-.07, .062, .192), (-.06, .062, .150)], .014, H, f=.025),
              bx("foot", -.215, -.185, .045, .08, .135, .162, G, round=.3), bx("foot2", -.075, -.045, .045, .08, .135, .162, G, round=.3)]
    def latch(n, x, z): return bx(n, x-.022, x+.022, .040, .092, z-.014, z+.008, G, round=.3)
    latches = [latch("latch_a", -.40, .191), latch("latch_b", .18, .074), latch("latch_c", .40, .074),
               bx("endlatch", .565, .584, .04, .09, -.02, .02, G, round=.3)]
    hinge = [cyl(f"hinge{i}", [x, .062, z], .009, .055, G, axis="x") for i, (x, z) in enumerate([(-.36, -.198), (-.06, -.155), (.30, -.078)])]
    return "Guitar case 1.1 m, shut: shaped hard shell, brass piping, handle, latches and hinges", [
        layer("Leather", "leather", low), layer("Leather_lid", "leather", lid), layer("Brass", "brass", latches+hinge), layer("Leather_handle", "leather", handle)
    ], {"mount": "surface", "setting": ["theatre"], "parts": {"lid": part(["Leather_lid"], "hinge", [0, .062, -.20], [1, 0, 0])}}


# ------------------------------------------------------------------ guitar strap
@piece("guitar_strap")
def guitar_strap():
    # strap laid in a U: 68 cm long, 32 cm wide; ribbon 5 cm, 6 mm thick
    C, O, L, B = "#553427", "#d99a4e", "#8a5638", "#bfa362"
    W, T, R = .062, .007, .105
    def ribbon(n, w, y0, y1, c):
        return grp(n, [bx("arm_a", -.20, .262, y0, y1, -R-w/2, -R+w/2, c), bx("arm_b", -.20, .20, y0, y1, R-w/2, R+w/2, c),
                       grp("bend", [disc("out", -.20, y0, y1, 0, R+w/2, c, 0), disc("in", -.20, y0-.02, y1+.02, 0, R-w/2, c, 0, mode="sub"),
                                    bx("half", -.45, -.20, y0-.03, y1+.03, -.25, .25, c, mode="intersect")])])
    band = [ribbon("webbing", W, 0, T, C)]
    stripe = [ribbon("stripe", W*.6, T-.002, T+.0016, O)]
    gems = []
    for z, x1 in ((-R, .24), (R, .18)):
        x = -.18
        while x < x1:
            gems.append(box(f"d{len(gems)}", P(x, T+.0018, z), [.022, .0028, .022], C, rotate=[0, 45, 0])); gems.append(box(f"e{len(gems)}", P(x+.022, T+.0018, z), [.009, .0028, .009], "#8c3326", rotate=[0, 45, 0])); x += .044
    def tab(n, x, z):
        return grp(n, [flat("tongue", [(x, z-.031), (x+.09, z-.034), (x+.09, z+.034), (x, z+.031)], 0, .011, L),
                       disc("end", x+.09, 0, .011, z, .034, L, .1), disc("hole", x+.095, -.02, .03, z, .007, L, 0, mode="sub"),
                       bx("slit", x+.072, x+.095, -.02, .03, z-.0015, z+.0015, L, mode="sub")])
    tabs = [tab("tab_a", .25, -R), tab("tab_b", .19, R)]
    slide = [grp("frame", [bx("plate", .02, .075, 0, .016, -R-.038, -R+.038, B, round=.3), bx("win", .033, .062, -.02, .03, -R-.027, -R+.027, B, mode="sub")]),
             bx("bar", .044, .052, .004, .016, -R-.03, -R+.03, B),
             bx("ring_a", .245, .258, 0, .015, -R-.034, -R+.034, B, round=.3), bx("ring_b", .185, .198, 0, .015, R-.034, R+.034, B, round=.3)]
    return "Guitar strap laid in a U: woven band with a patterned stripe, slide, leather ends with button holes", [
        layer("Cloth", "cloth", band), layer("Cloth_stripe", "cloth", stripe), layer("Cloth_dots", "cloth", gems), layer("Leather", "leather", tabs), layer("Brass", "brass", slide)
    ], MUSIC


# ------------------------------------------------------------------ gold microphone
@piece("microphone_gold")
def microphone_gold():
    # old stage microphone 30 cm: ribbed capsule head in a yoke on a stem and round foot
    G, G2, K = "#deb965", "#c49c4a", "#2b2620"
    def capsule(n, d, c, **k):
        return grp(n, [box("block", [0, .235, 0], [.105-2*d, .135-2*d, .08-2*d], c, round=.75)], **k)
    slots = []
    for i in range(8):
        y = .186+i*.014
        for j, (x0, x1) in enumerate(((-.047, -.008), (.008, .047))):
            slots.append(bx(f"slot{i}_{j}", x0, x1, y, y+.0065, -.07, .07, G, mode="sub"))
    cage = grp("cage", [capsule("skin", 0, G), capsule("hollow", .007, G, mode="sub"), *slots])
    core = [capsule("core", .0085, K)]
    spine = [bx("spine_f", -.006, .006, .172, .299, .037, .044, G, round=.5), bx("spine_b", -.006, .006, .172, .299, -.044, -.037, G, round=.5)]
    yoke = [bent("yoke", [(-.062, .235, 0), (-.062, .175, 0), (-.03, .148, 0), (.03, .148, 0), (.062, .175, 0), (.062, .235, 0)], .007, G2, f=.025),
            cyl("pin", [.056, .235, 0], .012, .022, G2, axis="x", round=.3, mirror="x"), cyl("neck", [0, .158, 0], .014, .03, G2, round=.2)]
    stand = [lathe("foot", [0, 0, 0], [[.072, 0], [.075, .008], [.072, .02], [.04, .026], [.014, .034]], G), cyl("stem", [0, .09, 0], .009, .13, G, round=0),
             cyl("collar", [0, .142, 0], .013, .012, G2, round=.3)]
    sleeve = [cyl("grommet", [0, .045, 0], .013, .03, K, round=.3)]
    return "Gold microphone 30 cm: ribbed round-cornered head in a swivel yoke, stem, heavy round foot", [
        layer("Brass", "brass", [cage, *spine, *yoke, *stand], hollow=True, finish="polished"), layer("Plastic", "plastic", core+sleeve)
    ], {**MUSIC, "aka": ["old microphone"]}


# ------------------------------------------------------------------ electric violin
@piece("electric_violin")
def electric_violin():
    # 60 cm, standing on its lower end: slim red core, open black frame shaped like a violin
    R, E, S_, W = "#9a432a", "#3b3a42", "#d3d6da", "#e0c08a"
    frame = [spl("rim", [[.014, .355, 0, .010], [.075, .345, 0, .010], [.092, .295, 0, .010], [.058, .245, 0, .010], [.062, .2, 0, .010], [.108, .15, 0, .011], [.11, .072, 0, .011], [.065, .022, 0, .012], [0, .014, 0, .012]], E, mirror="x")]
    core = [bx("core", -.032, .032, .03, .355, -.016, .016, R, round=.35), bx("waist_bar", -.06, .06, .205, .222, -.008, .008, R),
            ball("belly", [0, .11, 0], [.09, .18, .036], R, blend=.02),
            bx("neck", -.016, .016, .34, .50, -.014, .012, R, blend=.01),
            bx("box_", -.017, .017, .485, .555, -.018, .01, R, round=.3, blend=.008),
            cyl("scroll", [0, .567, -.004], .025, .03, R, axis="x", round=.3, blend=.006),
            cyl("eye", [.016, .567, -.004], .009, .01, R, axis="x", round=.4, mirror="x")]
    board = [bx("fingerboard", -.016, .016, .2, .49, .019, .03, E, round=.2),
             bx("nut", -.015, .015, .488, .497, .008, .032, E)]
    pegs = []
    for i, (y, s) in enumerate(((.50, -1), (.515, 1), (.53, -1), (.545, 1))):
        pegs += [rod(f"peg{i}", (0, y, -.004), (s*.038, y, -.004), .0045, E), ball(f"knob{i}", [s*.042, y, -.004], [.012, .022, .015], E)]
    fit = [ball("chinrest", [-.05, .055, .02], [.085, .055, .024], E), bx("rest_post", -.035, -.015, .04, .06, .0, .022, E)]
    fit += [grp("tail", [poly("piece", [(-.008, .045), (.008, .045), (.02, .13), (-.02, .13)], .017, .031, E)]), bx("button", -.008, .008, .02, .05, .008, .022, E)]
    bridge = [poly("bridge", [(-.026, .15), (.026, .15), (.018, .163), (-.018, .163)], .012, .04, W)]
    strings = [rod(f"string{i}", ((i-1.5)*.0085, .128, .033), ((i-1.5)*.006, .157, .042), .0028, S_) for i in range(4)]
    strings += [rod(f"string_b{i}", ((i-1.5)*.006, .157, .042), ((i-1.5)*.006, .493, .033), .0028, S_) for i in range(4)]
    return "Electric violin 60 cm: slim red body, open black frame, chin rest, scroll, four strings", [
        layer("Wood", "lumber", core, rough=.35, finish="varnished"), layer("Plastic", "plastic", frame+board+pegs+fit), layer("Wood_bridge", "lumber", bridge), layer("Steel", "steel", strings)
    ], MUSIC


# ------------------------------------------------------------------ keytar
@piece("keytar")
def keytar():
    # 1.1 m, lying flat: slanted keyboard body, neck with grip controls to the right
    B, B2, W, K, G = "#34343b", "#55565e", "#f1efe8", "#1c1c20", "#a9adb4"
    body = [flat("deck", [(-.47, -.095), (.17, -.095), (.17, .095), (-.53, .095)], 0, .062, B, .008),
            flat("neck", [(.15, -.095), (.55, -.085), (.56, -.04), (.15, -.005)], 0, .05, B, .008),
            flat("horn", [(.15, .0), (.25, .055), (.265, .09), (.15, .095)], 0, .055, B, .008),
            bx("keybed", -.475, .128, .048, .09, -.028, .082, B, mode="sub")]
    lips = [bx("back_ridge", -.45, .16, .055, .074, -.093, -.045, B2, round=.3)]
    white = [bx(f"white{i}", -.470+i*.027, -.470+i*.027+.0245, .045, .068, -.026, .090, W, round=.15) for i in range(22)]
    black = [bx(f"black{i}", -.470+(i+1)*.027-.008, -.470+(i+1)*.027+.007, .062, .080, -.026, .040, K, round=.2) for i in range(21) if i % 7 in (0, 1, 3, 4, 5)]
    ctl = knobs("knob", [(-.40+i*.033, -.069) for i in range(8)], .072, .0095, .016, G)
    ctl += [bx(f"btn{i}", -.11+i*.03, -.09+i*.03, .072, .078, -.082, -.056, G, round=.3) for i in range(5)]
    screen = [bx("screen", .05, .14, .072, .077, -.082, -.056, "#6d8fa3")]
    grip = knobs("neck_knob", [(.44, -.058), (.485, -.058)], .046, .013, .02, G)
    grip += [bx("bend_slot", .26, .38, .044, .052, -.065, -.04, G, round=.3), bx("bend", .30, .325, .048, .068, -.066, -.039, G, round=.4)]
    pins = [cyl("pin_a", [.562, .025, -.062], .009, .022, G, axis="x"), cyl("pin_b", [-.52, .03, .075], .009, .03, G, axis="x")]
    return "Keytar 1.1 m: black keyboard body with 37 keys, knobs, neck with grip controls and strap pins", [
        layer("Plastic", "plastic", body+lips), layer("Plastic_keys", "plastic", white), layer("Plastic_black", "plastic", black, rough=.3), layer("Steel_controls", "aluminium", ctl+grip+pins), layer("Plastic_screen", "plastic", screen, rough=.15)
    ], MUSIC


# ------------------------------------------------------------------ theremin
@piece("theremin")
def theremin():
    # cabinet 42 cm on a tripod at 80 cm; upright rod right, loop left; 1.32 m high
    Wd, K, S_, W = "#b0703f", "#6c6b74", "#cdd1d6", "#e8e4da"
    cab = [bx("cabinet", -.21, .21, .80, .915, -.085, .085, Wd, round=.08), bx("lid_line", -.214, .214, .895, .901, -.089, .089, "#8b5230"),
           bx("recess", -.135, .135, .825, .88, .079, .1, Wd, mode="sub")]
    panel = [bx("panel", -.132, .132, .828, .877, .07, .084, K)]
    dials = [cyl(f"dial{i}", [-.096+i*.048, .8525, .088], .012, .016, W, axis="z", round=.3) for i in range(5)]
    ant = [rod("antenna", (.175, .90, 0), (.175, 1.315, 0), .0075, S_), ball("tip", [.175, 1.315, 0], .019, S_), cyl("socket", [.175, .925, 0], .016, .025, S_, round=.2),
           bent("loop", [(-.20, .865, -.045), (-.36, .865, -.055), (-.41, .865, 0), (-.36, .865, .055), (-.20, .865, .045)], .0085, S_, f=.06),
           cyl("socket_a", [-.214, .865, -.045], .015, .02, S_, axis="x"), cyl("socket_b", [-.214, .865, .045], .015, .02, S_, axis="x")]
    stand = [rod("pole", (0, .09, 0), (0, .80, 0), .012, K), bx("plate", -.06, .06, .787, .802, -.04, .04, K), cyl("clamp", [0, .45, 0], .019, .05, K, round=.2),
             rod("screw", (0, .45, 0), (0, .45, .038), .007, K), ball("screw_knob", [0, .45, .042], .022, K), cyl("hub", [0, .17, 0], .022, .05, K, round=.2)]
    for i, a in enumerate((35, 145, 270)):
        foot = (.24*cs(a), .013, .24*sn(a))
        stand += [rod(f"leg{i}", (0, .17, 0), foot, .0095, K), ball(f"toe{i}", list(P(*foot)), .026, K), rod(f"brace{i}", (0, .09, 0), (foot[0]*.5, .092, foot[2]*.5), .0065, K)]
    return "Theremin on a tripod: wooden cabinet, five knobs, upright pitch rod and volume loop", [
        layer("Wood", "lumber", cab, rough=.45, finish="varnished", hollow=True), layer("Plastic", "plastic", panel), layer("Plastic_knobs", "plastic", dials), layer("Steel", "stainless_steel", ant), layer("Steel_stand", "steel", stand, finish="painted")
    ], {"mount": "ground", "setting": ["theatre"]}


# ------------------------------------------------------------------ dj mixer
@piece("dj_mixer")
def dj_mixer():
    # 34 cm wide, 40 cm deep, 11 cm high with knobs
    B, B2, G, K, L = "#393a41", "#27282d", "#c3c7cd", "#17171a", "#d8d4c8"
    case = [bx("case", -.17, .17, .006, .078, -.19, .19, B, round=.05),
            bx("line_a", -.0765, -.0735, .075, .09, -.165, .032, K, mode="sub"), bx("line_b", -.0045, -.0015, .075, .09, -.165, .032, K, mode="sub"),
            bx("line_c", .0665, .0695, .075, .09, -.165, .032, K, mode="sub")]
    feet = [disc(f"foot", .145, 0, .012, .165, .018, B2, mirror="xz")]
    cols = (-.112, -.040, .032, .104)
    small = knobs("knob", [(x, z) for x in cols for z in (-.145, -.103, -.061, -.019)], .076, .012, .022, K, L)
    small += knobs("side", [(-.153, z) for z in (-.145, -.09, -.035)]+[(.15, z) for z in (-.02, .025, .07)], .076, .009, .018, K)
    buttons = [disc(f"cue{i}", x, .076, .083, .022, .0085, G, .3) for i, x in enumerate(cols)]
    buttons += [bx(f"fx{i}", .134, .158, .076, .083, z, z+.018, G, round=.3) for i, z in enumerate((.10, .135))]
    buttons += [disc("phones", -.148, .076, .082, .06, .009, G, .3), cyl("jack", [-.13, .04, .19], .014, .012, G, axis="z", round=.2)]
    slots = [bx(f"slot{i}", x-.004, x+.004, .075, .0795, .045, .125, K) for i, x in enumerate(cols)] + [bx("cross_slot", -.065, .065, .075, .0795, .154, .162, K)]
    faders = [bx(f"fader{i}", x-.016, x+.016, .078, .098, z-.007, z+.007, G, round=.3) for i, (x, z) in enumerate(zip(cols, (.07, .10, .062, .09)))]
    faders += [bx("cross", -.012, .006, .078, .098, .144, .172, G, round=.3)]
    buttons += [bx(f"led{i}_{j}", x+.018, x+.026, .076, .081, -.135+j*.022, -.123+j*.022, "#c3c7cd") for i, x in enumerate((-.04,)) for j in range(6)]
    screen = [bx("bezel", .128, .162, .076, .081, -.17, -.06, K), bx("screen", .132, .158, .078, .083, -.155, -.095, "#4f8fc0")]
    return "DJ mixer: four channel strips of knobs and faders, crossfader, small blank screen", [
        layer("Plastic", "plastic", case+feet), layer("Plastic_knobs", "plastic", small+slots), layer("Steel_faders", "aluminium", faders), layer("Steel_buttons", "aluminium", buttons), layer("Plastic_screen", "plastic", screen, rough=.15)
    ], MUSIC


# ------------------------------------------------------------------ drum machine
@piece("drum_machine")
def drum_machine():
    # 42 x 28 cm, 6 cm high with knobs about 8; twelve pads
    B, B2, K, G = "#3b3c43", "#26272c", "#18181b", "#c3c7cd"
    case = [bx("case", -.21, .21, .006, .056, -.14, .14, B, round=.08),
            grp("pad_tray", [bx("tray", -.012, .198, .050, .07, -.022, .128, B)], mode="sub")]
    tray = [bx("tray_floor", -.010, .196, .046, .0525, -.020, .126, K)]
    feet = [disc("foot", .18, 0, .012, .11, .016, B2, mirror="xz")]
    cols = ("#b9d4ee", "#d8c2ea", "#f0bdd0")
    pads = {c: [] for c in cols}
    for i in range(4):
        for j in range(3):
            x, z = -.006+i*.0505, -.016+j*.0475
            pads[cols[(i+j) % 3]].append(bx(f"pad{i}{j}", x, x+.044, .051, .065, z, z+.042, cols[(i+j) % 3], round=.25))
    keys = {c: [] for c in ("#c8674a", "#5f9a7a", "#a9adb4")}
    for i in range(4):
        for j in range(4):
            c = list(keys)[(0, 1, 2, 2)[j] if i < 3 else 2]
            x, z = -.192+i*.042, -.055+j*.047
            keys[c].append(bx(f"key{i}{j}", x, x+.028, .054, .064, z, z+.024, c, round=.3))
    screen = [bx("bezel", -.045, .065, .054, .060, -.125, -.045, K), bx("glass", -.037, .057, .058, .062, -.118, -.053, "#4a7fae")]
    kn = knobs("knob", [(.092+i*.033, z) for i in range(4) for z in (-.105, -.062)], .054, .0105, .022, K, "#d8d4c8")
    kn += knobs("big", [(-.178, -.105), (-.125, -.105)], .054, .017, .026, K, "#d8d4c8")
    kn += knobs("tiny", [(-.085, -.11), (-.085, -.075)], .054, .0085, .016, G)
    return "Drum machine: twelve pastel pads, step buttons, knobs, blank screen", [
        layer("Plastic", "plastic", case+feet), layer("Plastic_dark", "plastic", tray+screen[:1]), layer("Plastic_screen", "plastic", screen[1:], rough=.15), layer("Plastic_knobs", "plastic", kn),
        layer("Rubber_blue", "rubber", pads[cols[0]], rough=.5), layer("Rubber_violet", "rubber", pads[cols[1]], rough=.5), layer("Rubber_pink", "rubber", pads[cols[2]], rough=.5),
        layer("Plastic_red", "plastic", keys["#c8674a"]), layer("Plastic_green", "plastic", keys["#5f9a7a"]), layer("Plastic_grey", "plastic", keys["#a9adb4"])
    ], MUSIC


# ------------------------------------------------------------------ gramophone
@piece("gramophone")
def gramophone():
    # wooden case 34 cm, big petalled brass horn, about 66 cm high
    Wd, Wd2, G, G2, K = "#7a3b26", "#5e2c1d", "#d0a957", "#b38e42", "#232125"
    case = [bx("plinth", -.185, .185, .018, .05, -.185, .185, Wd2, round=.15), bx("body", -.165, .165, .045, .17, -.165, .165, Wd),
            bx("top_mould", -.182, .182, .165, .195, -.182, .182, Wd2, round=.3),
            bx("panel", -.11, .11, .072, .148, .158, .2, Wd, mode="sub"), bx("panel_in", -.095, .095, .083, .137, .15, .1665, Wd),
            lathe("column", [.163, .045, .163], [[.018, 0], [.012, .015], [.017, .06], [.012, .105], [.018, .122]], Wd2, mirror="xz"),
            disc("foot", .155, 0, .022, .155, .024, Wd2, .4, mirror="xz")]
    plate_ = [bx("pull", -.032, .032, .097, .123, .163, .173, G, round=.4), disc("platter", -.025, .192, .207, .025, .135, G2),
              disc("spindle", -.025, .21, .234, .025, .006, G2)]
    record = [disc("record", -.025, .206, .216, .025, .142, K), grp("groove", [torus("g", [-.025, .217, .025], .10, .004, K)], mode="sub")]
    label = [disc("label", -.025, .214, .2185, .025, .04, "#b8893f")]
    apex, d = (.095, .385, -.095), (-.50, .40, .77)
    l = math.sqrt(sum(q*q for q in d)); d = [q/l for q in d]
    prof = [[.020, 0], [.028, .07], [.044, .14], [.074, .21], [.125, .265], [.190, .30]]
    def inner(t=.012):
        out = []
        for i, (r, h) in enumerate(prof):
            a, b = prof[max(i-1, 0)], prof[min(i+1, len(prof)-1)]; dr, dh = b[0]-a[0], b[1]-a[1]; n = math.hypot(dr, dh)
            out.append([r-t*dh/n, h+t*dr/n])
        (r0, h0), (r1, h1) = out[-2], out[-1]
        return [[out[0][0], -.02], *out[1:], [r1+(r1-r0)*.8, h1+(h1-h0)*.8]]
    bell = [grp("bell", [lathe("outer", [0, 0, 0], prof, G), lathe("hollow", [0, 0, 0], inner(), "#a5823a", mode="sub")])]
    for i in range(10):
        a = math.radians(i*36)
        bell += [rod(f"rib{i}_{j}", ((r0-.002)*math.cos(a), h0, (r0-.002)*math.sin(a)), ((r1-.002)*math.cos(a), h1, (r1-.002)*math.sin(a)), .0055, G, round_=1)
                 for j, ((r0, h0), (r1, h1)) in enumerate(zip(prof[1:], prof[2:]))]
    bell += [ball(f"scallop{i}", list(P(.205*math.cos(math.radians(i*36+18)), .308, .205*math.sin(math.radians(i*36+18)))), .075, G, mode="sub") for i in range(10)]
    horn_ = [along("horn_bell", apex, [apex[i]+d[i] for i in range(3)], bell)]
    elbow = [spl("elbow", [[apex[0]+d[0]*.02, apex[1]+d[1]*.02, apex[2]+d[2]*.02, .022], [.135, .345, -.13, .020], [.135, .28, -.125, .017], [.125, .20, -.11, .015]], G2),
             disc("elbow_foot", .125, .19, .215, -.11, .032, G2, .3), cyl("joint", [apex[0], apex[1], apex[2]], .027, .02, G2, rotate=[-54, 33, 0], round=.3),
             bent("arm", [(.125, .245, -.11), (.13, .252, -.02), (.075, .245, .065)], .0085, G2, f=.04),
             cyl("soundbox", [.072, .243, .067], .024, .018, G2, axis="x", round=.3), rod("needle", (.068, .235, .068), (.062, .214, .07), .004, STEEL)]
    crank = [rod("shaft", (.16, .11, .02), (.215, .11, .02), .008, G2), rod("web", (.212, .11, .02), (.212, .075, .06), .008, G2),
             rod("pin", (.208, .075, .06), (.24, .075, .06), .006, G2), cyl("grip", [.248, .075, .06], .012, .036, Wd2, axis="x", round=.3)]
    return "Gramophone: moulded wooden case with columns, record, tone arm, side crank, petalled brass horn", [
        layer("Wood", "lumber", case, rough=.4, finish="varnished", hollow=True), layer("Brass", "brass", plate_+elbow), layer("Brass_horn", "brass", horn_, hollow=True),
        layer("Plastic_record", "plastic", record, rough=.25), layer("Paper_label", "paper", label), layer("Brass_crank", "brass", crank)
    ], {**MUSIC, "aka": ["phonograph"], "parts": {"record": part(["Plastic_record", "Paper_label"], "spin", [-.025, .21, .025], [0, 1, 0]),
                                                "crank": part(["Brass_crank"], "spin", [.165, .11, .02], [1, 0, 0])}}


# ------------------------------------------------------------------ tuning fork
@piece("tuning_fork")
def tuning_fork():
    # fork 12 cm standing on its sounding box 17 x 5 x 9 cm, open at one end
    Wd, Wd2, S_, B = "#d3a468", "#b98a52", "#c9ced4", "#c4a468"
    box_ = [bx("box", -.085, .085, 0, .052, -.045, .045, Wd, round=.06), bx("inside", -.074, .12, .010, .042, -.035, .035, Wd2, mode="sub"),
            bx("joint_f", -.09, .09, .0425, .044, .0442, .06, Wd2, mode="sub"), bx("joint_b", -.09, .09, .0425, .044, -.06, -.0442, Wd2, mode="sub")]
    foot = [lathe("ferrule", [.012, .05, 0], [[.0095, 0], [.0085, .005], [.0045, .014], [.0036, .018]], B)]
    fork = [cyl("stem", [.012, .075, 0], .0036, .03, S_, round=0), ball("root", [.012, .089, 0], [.012, .012, .0075], S_, blend=.004),
            grp("yoke", [cyl("out", [.012, .104, 0], .0155, .0065, S_, axis="z", round=0), cyl("in", [.012, .104, 0], .0075, .02, S_, axis="z", mode="sub", round=0),
                         bx("low", -.02, .05, .08, .104, -.01, .01, S_, mode="intersect")], blend=.002),
            bx("tine_l", .012-.0155, .012-.0075, .103, .176, -.00325, .00325, S_, round=.15), bx("tine_r", .012+.0075, .012+.0155, .103, .176, -.00325, .00325, S_, round=.15)]
    return "Tuning fork 12 cm on a hollow wooden sounding box", [layer("Wood", "pine", box_, hollow=True), layer("Brass", "brass", foot), layer("Steel", "stainless_steel", fork, finish="polished")], MUSIC


# ------------------------------------------------------------------ slide whistle
@piece("slide_whistle")
def slide_whistle():
    # 31 cm, lying: tube, mouthpiece with its window on the right, plunger rod out of the left end
    S_, S2, K = "#c6cad0", "#a7abb2", "#33343a"
    y = .022
    def X(n, x0, x1, r, c, **k): return cyl(n, [round((x0+x1)/2, 5), y, 0], r, round(x1-x0, 5), c, axis="x", round=k.pop("round_", .12), **k)
    tube = [X("tube", -.11, .085, .0155, S_), X("collar_a", .07, .083, .0205, S2), X("collar_b", -.104, -.09, .0205, S2),
            X("bore", -.14, .03, .011, K, mode="sub", round_=0),
            X("head", .085, .145, .0185, S_), ball("beak", [.147, y, 0], [.02, .037, .037], S_, blend=.004),
            bx("beak_cut", .122, .19, y-.05, y-.007, -.03, .03, S_, mode="sub", blend=.002),
            box("window", P(.103, y+.018, .006), [.022, .018, .02], K, rotate=[25, 0, 0], mode="sub"),
            box("ramp", P(.118, y+.022, .008), [.018, .012, .018], K, rotate=[25, 0, 18], mode="sub"),
            bx("mouth_slit", .135, .175, y+.002, y+.007, -.009, .009, K, mode="sub")]
    lug = [rod("lug_a", (-.097, y, .016), (-.097, y, .036), .0045, S2), rod("lug_b", (-.02, y, .012), (-.02, y, .036), .0045, S2),
           rod("side_bar", (-.125, y, .036), (-.012, y, .036), .004, S2, round_=1), ball("bar_knob", [-.013, y, .036], .014, S2), ball("bar_knob_b", [-.125, y, .036], .014, S2)]
    plunger = [X("rod", -.165, .0, .0045, S2), X("piston", -.012, .012, .0108, S2), X("knob", -.175, -.16, .0135, S_, round_=.4)]
    return "Slide whistle 31 cm: metal tube, beaked mouthpiece with window, side bar and plunger", [
        layer("Steel", "stainless_steel", tube+lug, hollow=True, finish="polished"), layer("Steel_slide", "steel", plunger)
    ], {**MUSIC, "parts": {"slide": part(["Steel_slide"], "slide", [-.16, y, 0], [1, 0, 0])}}


# ------------------------------------------------------------------ dog whistle
@piece("dog_whistle")
def dog_whistle():
    # brass whistle 5.5 cm with split ring and a leather loop, lying
    B, B2, L = "#d3ad58", "#b8923f", "#6d3f2a"
    y = .0078
    def X(n, x0, x1, r, c, **k): return cyl(n, [round((x0+x1)/2, 5), y, 0], r, round(x1-x0, 5), c, axis="x", round=k.pop("round_", .15), **k)
    body = [X("barrel", -.016, .018, .0062, B), X("band_a", -.019, -.015, .0076, B2), X("band_b", .012, .016, .0074, B2), X("neck", .018, .026, .0042, B),
            X("head", .024, .029, .0058, B2), X("mouth", -.028, -.018, .0058, B), X("lip", -.030, -.026, .0074, B2),
            X("bore", -.05, -.008, .0038, "#5b4522", mode="sub", round_=0),
            ball("window", [-.006, y+.0062, .0022], [.0095, .007, .0085], "#5b4522", mode="sub")]
    ring_ = [torus("ring", [.0372, y, 0], .0082, .0015, B2)]
    cord = [bent("loop", [(.043, y, .005), (.046, .0026, .016), (.036, .0016, .030), (.012, .0016, .040), (-.006, .0016, .034), (.004, .0016, .024), (.028, .0022, .019), (.043, y, .005)], .0014, L, f=.01),
            torus("knot", [.0435, y, .0055], .0028, .0017, L, axis="x")]
    return "Brass dog whistle 6 cm with sound window, ring and leather loop", [layer("Brass", "brass", body+ring_, hollow=True, finish="polished"), layer("Leather", "leather", cord)], {**MUSIC, "setting": ["farm"]}


# ------------------------------------------------------------------ air horn
@piece("air_horn")
def air_horn():
    # can 6.6 cm across, red plastic trumpet, 27 cm high
    R, R2, S_, S2 = "#d5332b", "#a92620", "#c3c7cd", "#9ea3aa"
    can = [lathe("can", [0, 0, 0], [[.030, 0], [.0345, .004], [.0345, .155], [.029, .170], [.016, .180], [.014, .183]], S_),
           torus("seam_low", [0, .008, 0], .0336, .0022, S2), torus("seam_top", [0, .153, 0], .0335, .0022, S2)]
    valve = [cyl("cup", [0, .186, 0], .019, .012, R, round=.3), cyl("stem", [0, .199, 0], .011, .022, R2), cyl("block", [0, .222, 0], .016, .032, R, round=.3),
             cyl("button", [-.002, .25, 0], .008, .038, R2, round=.3)]
    y = .228
    prof = [[.012, 0], [.0135, .04], [.019, .08], [.031, .108], [.052, .128], [.058, .132]]
    trumpet = [grp("bell", [shell("cone", prof, .0035, R, floor=-1, inside=R2), torus("lip", [0, .131, 0], .0563, .0035, R)], at=[.004, y, 0], rotate=[0, 0, 90])]
    driver = [cyl("driver", [.022, y, 0], .030, .022, R, axis="x", round=.35), cyl("driver_cap", [.038, y, 0], .040, .018, R, axis="x", round=.45),
              cyl("driver_boss", [.049, y, 0], .016, .01, R2, axis="x", round=.4), cyl("throat", [.004, y, 0], .016, .025, R, axis="x", round=.2)]
    return "Air horn: metal gas can, valve with press button, red trumpet and round driver", [
        layer("Aluminium", "aluminium", can, hollow=True), layer("Plastic", "plastic", valve+trumpet+driver)
    ], {**MUSIC, "setting": ["party"], "aka": ["blow horn"]}


# ------------------------------------------------------------------ kick drum pedal
@piece("kick_drum_pedal")
def kick_drum_pedal():
    # footboard 26 cm, posts 19 cm, beater to 33 cm
    S_, S2, K, B = "#cdd2d8", "#a3a8b0", "#575760", "#404046"
    def turn(n, kids): return grp(n, kids, rotate=[0, -35, 0])
    frame = [bx("base", -.07, .07, 0, .012, -.11, -.045, S2, round=.2), bx("rod_base", -.016, .016, 0, .009, -.06, .13, S2),
             bx("heel", -.047, .047, 0, .024, .12, .175, S_, round=.2), cyl("heel_pin", [0, .024, .123], .008, .09, S2, axis="x"),
             bx("post", .047, .065, .005, .19, -.095, -.075, K, mirror="x", round=.2), bx("foot_bolt", .045, .072, .0, .022, -.105, -.062, S_, mirror="x", round=.3),
             cyl("axle", [0, .18, -.085], .0065, .175, S_, axis="x"), cyl("bearing", [.056, .18, -.085], .017, .022, S2, axis="x", mirror="x", round=.25),
             cyl("end_cap", [.086, .18, -.085], .012, .014, K, axis="x", mirror="x", round=.3)]
    spring = [rod("spring_core", (.078, .045, -.085), (.078, .17, -.085), .0045, S2)] + [torus(f"coil{i}", [.078, .055+i*.012, -.085], .0075, .0032, S_) for i in range(9)]
    spring += [bx("spring_seat", .06, .09, .032, .048, -.097, -.073, K)]
    cam = [cyl("cam", [0, .18, -.085], .030, .024, S_, axis="x", round=.2), cyl("cam_hub", [0, .18, -.085], .015, .042, K, axis="x", round=.2),
           rod("chain", (0, .18, -.056), (0, .065, -.052), .007, K)]
    tilt = math.degrees(math.atan2(.066-.028, .123+.055))
    board = [grp("board", [flat("plate", [(-.028, -.089), (.028, -.089), (.043, .089), (-.043, .089)], -.006, .006, S_, .003),
                           flat("cut", [(-.015, -.05), (.015, -.05), (.026, .06), (-.026, .06)], -.02, .02, S_, mode="sub")], at=[0, .047, .034], rotate=[tilt, 0, 0])]
    grips = [grp("grips", [flat("tread", [(-.018, -.052), (.018, -.052), (.029, .062), (-.029, .062)], -.004, .004, K)]+
                 [bx(f"bar{i}", -.015-i*.002, .015+i*.002, .002, .008, -.033+i*.022, -.025+i*.022, S_, round=.3) for i in range(4)], at=[0, .047, .034], rotate=[tilt, 0, 0])]
    beater = [rod("shaft", (-.0, .18, -.085), (0, .30, -.035), .0055, S_), cyl("clamp", [0, .196, -.078], .011, .026, S2, rotate=[22, 0, 0]),
              ball("head", [0, .312, -.030], [.056, .056, .05], K)]
    return "Kick drum pedal: footboard, heel plate, two posts with axle and spring, chain cam and beater", [
        layer("Steel", "steel", [turn("frame", frame)]), layer("Steel_spring", "steel", [turn("spring", spring)]), layer("Steel_board", "aluminium", [turn("foot_board", board)]),
        layer("Rubber", "rubber", [turn("grip", grips)]), layer("Steel_beater", "steel", [turn("cam", cam+beater[:2])]), layer("Felt", "felt", [turn("beat", beater[2:])])
    ], {"mount": "ground", "setting": ["theatre"]}


# ------------------------------------------------------------------ banjo ukulele
@piece("banjo_ukulele")
def banjo_ukulele():
    # 56 cm, standing on its round body, head to the front; four strings
    Wd, Wd2, Sk, Ch, St, E = "#9a5530", "#5f3221", "#f7efdc", "#cfd3d8", "#dfe2e6", "#e8e3d6"
    cy, R = .116, .108
    def Z(n, r, z0, z1, c, **k): return cyl(n, [0, cy, round((z0+z1)/2, 5)], r, round(z1-z0, 5), c, axis="z", round=k.pop("round_", .08), **k)
    pot = [Z("rim", R, -.035, .022, Wd), Z("well", R-.016, -.012, .1, Wd2, mode="sub", round_=0),
           torus("back_bead", [0, cy, -.033], R-.006, .006, Wd2, axis="z")]
    skin = [Z("head", R-.012, -.012, .024, Sk)]
    hoop = [torus("hoop", [0, cy, .023], R-.008, .0065, Ch, axis="z"), torus("band", [0, cy, -.018], R+.001, .004, Ch, axis="z")]
    for i in range(14):
        a = math.radians(90+180/14+i*360/14); u, v = math.cos(a), math.sin(a)
        hoop += [rod(f"hook{i}", ((R+.004)*u, cy+(R+.004)*v, -.02), ((R+.001)*u, cy+(R+.001)*v, .027), .0035, Ch, round_=1),
                 ball(f"nut{i}", list(P((R+.003)*u, cy+(R+.003)*v, -.019)), .012, Ch)]
    neck = [poly("neck", [(-.022, .215), (.022, .215), (.0175, .455), (-.0175, .455)], -.006, .030, Wd), bx("heel", -.018, .018, .205, .25, -.034, .002, Wd, round=.4, blend=.012),
            poly("headstock", [(-.019, .45), (.019, .45), (.031, .535), (-.031, .535)], -.004, .022, Wd, blend=.004), cyl("crown", [0, .528, .009], .031, .026, Wd, axis="z", round=.15)]
    board = [poly("fingerboard", [(-.0205, .2), (.0205, .2), (.017, .452), (-.017, .452)], .027, .037, Wd2)]
    frets = [bx(f"fret{i}", -.0185, .0185, y, y+.0035, .034, .0395, Ch) for i, y in enumerate((.232, .252, .274, .298, .324, .352, .382, .414))]
    frets += [bx("nut", -.018, .018, .448, .456, .022, .042, E)]
    pegs = []
    for i, (s, y) in enumerate((s, y) for s in (-1, 1) for y in (.482, .515)):
        pegs += [rod(f"post{i}", (s*.015, y, .009), (s*.042, y, .009), .0045, Ch), ball(f"button{i}", [s*.047, y, .009], [.013, .017, .024], E),
                 cyl(f"capstan{i}", [s*.014, y, .024], .0055, .012, Ch, axis="z")]
    bridge = [bx("bridge", -.03, .03, .086, .095, .020, .042, Wd2)]
    tail = [poly("tailpiece", [(-.012, .012), (.012, .012), (.022, .048), (-.022, .048)], .022, .034, Ch)]
    strings = []
    for i in range(4):
        u = i-1.5
        strings += [rod(f"lo{i}", (u*.0095, .044, .033), (u*.0095, .093, .044), .0028, St), rod(f"hi{i}", (u*.0095, .093, .044), (u*.0075, .452, .041), .0028, St),
                    rod(f"top{i}", (u*.0075, .452, .041), ((-.014 if u < 0 else .014), .482 if abs(u) > 1 else .515, .028), .0024, St)]
    return "Banjo ukulele 56 cm: skin head in a wooden pot with tension hooks, fretted neck, pegs, four strings", [
        layer("Wood", "lumber", pot+neck, rough=.4, finish="varnished", hollow=True), layer("Wood_dark", "lumber", board+bridge), layer("Skin_head", "skin", skin, rough=.7, hollow=True),
        layer("Steel", "stainless_steel", hoop+frets+pegs+tail), layer("Steel_strings", "steel", strings)
    ], {**MUSIC, "aka": ["banjolele"]}


# ------------------------------------------------------------------ lyre harp
@piece("harp_small_lyre")
def harp_small_lyre():
    # 50 cm, 30 cm wide: flat wooden frame with curled arms, ten strings
    Wd, Wd2, St, B = "#bd7445", "#8a4d2b", "#e3e6e9", "#c9a258"
    def Z(n, x, y, r, c, t=.036, **k): return cyl(n, [x, y, 0], r, t, c, axis="z", round=k.pop("round_", .12), **k)
    def half(n, pts, z, **k): return poly(n, pts, -z, z, Wd, **k)
    frame = grp("frame", [Z("belly", 0, .158, .142, Wd),
                          half("low", [(-.142, .165), (.142, .165), (.106, .33), (-.106, .33)], .018, blend=.012), half("high", [(-.106, .33), (.106, .33), (.126, .45), (-.126, .45)], .018, blend=.012),
                          Z("hole_low", 0, .21, .074, Wd, .1, mode="sub", round_=0),
                          half("hole", [(-.074, .21), (.074, .21), (.084, .36), (-.084, .36)], .05, mode="sub"),
                          half("hole_top", [(-.084, .359), (.084, .359), (.093, .52), (-.093, .52)], .05, mode="sub")])
    curls = [spl("curl", [[.108, .425, 0, .019], [.11, .478, 0, .018], [.14, .502, 0, .016], [.169, .48, 0, .014], [.163, .452, 0, .012], [.142, .455, 0, .010]], Wd, mirror="x", blend=.006)]
    bar = [bx("crossbar", -.102, .102, .408, .438, -.014, .021, Wd2, round=.3)]
    foot = [bx("foot", -.055, .055, 0, .030, -.024, .024, Wd2, round=.25)]
    bridge = [rod("bridge", (-.082, .082, .026), (.074, .112, .026), .0085, Wd2, round_=1), ball("bridge_knob", [.08, .113, .026], .024, DARK)]
    pins = [cyl(f"pin{i}", [-.0585+i*.013, .423, .025], .0048, .014, B, axis="z") for i in range(10)]
    strings = [rod(f"string{i}", (-.0585+i*.013, .423, .028), (-.0585+i*.013, .052+abs(i-4.5)*.0035, .024), .0027, St) for i in range(10)]
    low = [bx("tail", -.08, .08, .040, .066, .012, .025, Wd2, round=.3)]
    return "Lyre harp 50 cm: wooden frame with curled arms, pin bar, slanted bridge and ten strings", [
        layer("Wood", "lumber", [frame, *curls], rough=.45, finish="varnished"), layer("Wood_dark", "lumber", bar+foot+bridge+low), layer("Brass", "brass", pins), layer("Steel", "steel", strings)
    ], {**MUSIC, "aka": ["lyre harp"]}


# ------------------------------------------------------------------ slice of cheese (repair)
@piece("slice_of_cheese")
def slice_of_cheese():
    # processed slice about 9 x 9 cm, 3 mm thick, folded over once: the lower half flat, the upper sagging onto it, turned a little
    C = "#f8c23c"
    t, W = .0032, .086
    path = [(-.040, .0017), (-.020, .0017), (.000, .0017), (.018, .0018), (.028, .0030), (.0345, .0068), (.0372, .0125), (.0355, .0180), (.0305, .0214),
            (.0230, .0222), (.0140, .0200), (.0040, .0158), (-.0060, .0112), (-.0160, .0075), (-.0260, .0052), (-.0310, .0049)]
    path = [(float(q[0]), float(q[1])) for q in smooth([(x, y, 0) for x, y in path], 3)]
    lower, upper = [], []
    for i, (a, b) in enumerate(zip(path, path[1:])):
        l = math.dist(a, b)
        (lower if i < 18 else upper).append(box(f"s{i}", P((a[0]+b[0])/2, (a[1]+b[1])/2, 0), [round(l+.0016, 5), t, W], C, rotate=[0, 0, round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), 3)]))
    # the upper half is turned a little: its free edge runs askew across the lower one
    free = box("askew", P(.031, .02, 0), [.12, .2, .2], C, rotate=[0, 12, 0], mode="intersect")
    plan = box("plan", [-.0008, .012, 0], [.0795, .09, W], C, round=.22, mode="intersect", blend=.003)
    sheet = grp("sheet", [grp("strips", [grp("lower", lower, blend=.0016), grp("upper", [grp("run", upper, blend=.0016), free], blend=.0016)], blend=.0012), plan], rotate=[0, 28, 0])
    return "Slice of cheese folded over in a soft round loop", [layer("Cheese", "cheese", [sheet], rough=.4)], {"mount": "surface", "setting": ["kitchen"]}


run(__file__)
