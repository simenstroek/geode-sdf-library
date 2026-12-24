"""Home things. python tools/designs/ev_11.py [id ...] [cNN]. Facing +Z, on y = 0. thing()/run() serve ev_12..14 too."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from animal_kit import *
from sdfkit import S, ring, rad, cyl, box, ball, grp, lin, lathe, L

ROUGH = {"steel": (.35, .5), "aluminium": (.35, .6), "brass": (.3, .8), "gold": (.25, .9), "cast_iron": (.6, .3), "clear_glass": (.08, .1), "plastic": (.35, 0),
         "porcelain": (.15, 0), "enamel": (.2, 0), "ceramic": (.25, 0), "rubber": (.8, 0), "leather": (.65, 0), "lumber": (.7, 0), "wood": (.6, 0), "ruby": (.1, .1), "sapphire": (.1, .1)}

def thing(is_, aka, about, layers, parts=None, hollow=(), sockets=None, mount="ground", setting=("home",)):
    """layers: (name, material, shapes)."""
    lt = {n: {"material": m} for n, m, _ in layers}
    for n in hollow: lt[n]["hollow"] = True
    k = {"setting": list(setting)}
    if parts: k["parts"] = parts
    if sockets: k["sockets"] = sockets
    return about, tags(is_, list(aka), mount, lt, **k), [L(n, s, *ROUGH.get(m, (.8, 0))) for n, m, s in layers]

def run(types):
    names = [n for n in sys.argv[1:] if not (n[0] == "c" and n[1:].isdigit())] or list(types)
    for t in names:
        write(types, [t], pack=next((ROOT/"everyday/props").glob(f"*/{t}")).parent.relative_to(ROOT).as_posix())

def part(layers, joint, pivot=None, axis=None):
    return {"layers": layers, "joint": joint, **({"pivot": pivot, "axis": axis} if pivot else {})}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": [round(v, 5) for v in a], "to": [round(v, 5) for v in b], "radius": r, "color": c, "blend": 0, "round": k.pop("round", .2), **k}
def span(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, **k)
def slab(n, at, w, h, d, r, c, **k):
    """Plate facing z with rounded corners of radius r."""
    return grp(n, [box("wide", [0, 0, 0], [w, h-2*r, d], c), box("tall", [0, 0, 0], [w-2*r, h, d], c),
                   *[cyl(f"c{i}", [sx*(w/2-r), sy*(h/2-r), 0], r, d, c, axis="z") for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]], at=at, **k)

def trash_can():
    c, lid, grey = "#2fa66a", "#1f6f49", "#454b52"
    body = [lathe("drum", [0, .30, 0], [[.180, -.30], [.190, -.27], [.215, .29], [.215, .30]], c),
            ring("foot", 0, .045, .198, .15, lid), ring("lip", .565, .60, .228, .19, lid),
            grp("grooves", [box("groove", [0, .31, .215], [.022, .40, .03], c, mode="sub")], mode="sub", repeat=rad(10, 0)),
            span("pedal_arm", -.035, .035, .02, .05, .15, .25, grey), span("pedal", -.08, .08, .025, .06, .215, .285, grey, round=.3)]
    top = [lathe("dome", [0, .635, 0], [[.228, -.04], [.228, -.012], [.19, .025], [.10, .052], [0, .062]], lid), span("tab", -.05, .05, .595, .62, .19, .248, grey, round=.3),
           span("hinge", -.07, .07, .575, .625, -.248, -.205, grey, round=.3)]
    return thing("trash_can", ["bin", "rubbish bin", "garbage can", "dustbin"], "Green pedal bin with ribbed sides and a domed hinged lid.",
                 [("Plastic", "plastic", body), ("Plastic_lid", "plastic", top)], parts={"lid": part(["Plastic_lid"], "hinge", [0, .6, -.22], [1, 0, 0])}, hollow=("Plastic",))

def refrigerator():
    c, trim, liner, dark = "#e9eef2", "#8c98a2", "#f7fbff", "#c4d2dc"
    body = [span("case", -.35, .35, .05, 1.8, -.35, .27, c, round=.04), span("cavity", -.31, .31, .11, 1.74, -.31, .5, c, mode="sub"),
            span("divider", -.32, .32, 1.19, 1.23, -.31, .27, c), box("leg", [.29, .03, .21], [.07, .07, .07], "#3a4047", mirror="x"), box("leg_back", [.29, .03, -.29], [.07, .07, .07], "#3a4047", mirror="x")]
    ins = [grp("lining", [span("o", -.315, .315, .105, 1.195, -.315, .24, liner), span("i", -.275, .275, .145, 1.155, -.275, .4, liner, mode="sub")]),
           grp("lining_top", [span("o", -.315, .315, 1.225, 1.745, -.315, .24, liner), span("i", -.275, .275, 1.265, 1.705, -.275, .4, liner, mode="sub")]),
           *[span(f"shelf{i}", -.29, .29, y, y+.036, -.29, .22, dark) for i, y in enumerate((.40, .66, .92, 1.45))]]
    def door(y0, y1, hy0, hy1):
        return [span("leaf", -.35, .35, y0, y1, .272, .35, c, round=.12), rod("handle", [-.27, hy0, .39], [-.27, hy1, .39], .022, trim, round=.6),
                *[span(f"stand{i}", -.29, -.25, y-.02, y+.02, .34, .39, trim) for i, y in enumerate((hy0+.04, hy1-.04))]]
    return thing("refrigerator", ["fridge", "icebox", "freezer"], "Tall white two-door fridge with long grey handles; hollow inside with liner and shelves.",
                 [("Steel", "steel", body), ("Plastic_liner", "plastic", ins), ("Steel_door", "steel", door(.08, 1.205, .66, 1.14)), ("Steel_door_freezer", "steel", door(1.218, 1.80, 1.28, 1.66))],
                 parts={"door": part(["Steel_door"], "hinge", [.35, .64, .28], [0, 1, 0]), "freezer_door": part(["Steel_door_freezer"], "hinge", [.35, 1.51, .28], [0, 1, 0])}, setting=("kitchen",))

def toilet():
    w, seat, chrome = "#f4f7f8", "#8fd0e8", "#b9c3cb"
    oval = lambda n, y0, y1, a, b, z, c, **k: S("cylinder", n, [0, (y0+y1)/2, z], [a, y1-y0, b], c, **k)
    pot = [oval("foot", 0, .09, .26, .38, .02, w, round=.2), oval("stem", .06, .27, .20, .28, .03, w),
           grp("bowl", [ball("cup", [0, .40, .09], [.40, .38, .50], w), span("under", -.3, .3, .2, .41, -.3, .4, w, mode="intersect")]),
           span("neck", -.12, .12, .22, .41, -.24, -.08, w, round=.2), ball("water_hole", [0, .42, .10], [.27, .24, .35], "#d8eef4", mode="sub")]
    tank = [span("tank", -.19, .19, .39, .73, -.33, -.17, w, round=.18), span("tank_lid", -.20, .20, .73, .775, -.34, -.16, w, round=.3)]
    def disc(n, y0, y1, a, b, z, c, hole=True):
        return grp(n, [oval("o", y0, y1, a, b, z, c, round=.2)] + ([oval("i", y0-.1, y1+.1, a-.12, b-.14, z+.01, c, mode="sub")] if hole else []))
    lid = [S("cylinder", "cover", [0, .625, -.135], [.36, .03, .44], seat, rotate=[88, 0, 0], round=.3)]
    return thing("toilet", ["loo", "wc", "potty", "lavatory"], "White toilet: bowl on a foot, tank behind, blue seat down and the lid raised.",
                 [("Porcelain", "porcelain", pot+tank), ("Plastic_seat", "plastic", [disc("seat", .405, .44, .40, .49, .09, seat)]), ("Plastic_lid", "plastic", lid),
                  ("Steel_chrome", "steel", [cyl("button", [0, .785, -.25], .035, .03, chrome, round=.3)])],
                 parts={"seat": part(["Plastic_seat"], "hinge", [0, .43, -.14], [1, 0, 0]), "lid": part(["Plastic_lid"], "hinge", [0, .43, -.14], [1, 0, 0])},
                 sockets={"bowl": {"for": "water", "at": [0, .34, .10], "size": .2}}, setting=("home", "bedroom"))

def bathtub():
    w, chrome = "#f6f8fa", "#aeb9c2"
    tub = [span("body", -.38, .38, .14, .58, -.82, .82, w, round=.55), span("flat_top", -1, 1, .56, 1, -1, 1, w, mode="sub"),
           span("rim", -.41, .41, .52, .58, -.85, .85, w, round=.45), span("hollow", -.31, .31, .24, .9, -.74, .74, w, round=.55, mode="sub")]
    feet = [grp("claw", [ball("paw", [0, .05, 0], [.13, .10, .14], chrome), rod("shin", [0, .06, 0], [-.05, .22, -.05], .038, chrome),
                        *[ball(f"toe{i}", [x, .025, z], .05, chrome) for i, (x, z) in enumerate(((.05, .02), (.035, .05), (.0, .065)))]], at=[sx*.29, 0, sz*.62], rotate=[0, a, 0])
            for sx, sz, a in ((1, 1, 0), (-1, 1, -90), (1, -1, 90), (-1, -1, 180))]
    taps = [rod("riser", [0, .52, -.80], [0, .70, -.80], .025, chrome), rod("spout", [0, .69, -.81], [0, .69, -.66], .025, chrome), rod("mouth", [0, .70, -.67], [0, .63, -.67], .025, chrome),
            grp("tap", [rod("post", [0, .55, 0], [0, .66, 0], .02, chrome), rod("cross", [-.045, .66, 0], [.045, .66, 0], .018, chrome)], at=[.14, 0, -.79], mirror="x")]
    return thing("bathtub", ["bath", "tub"], "White claw-foot bathtub with a rolled rim, chrome feet and taps.", [("Enamel", "enamel", tub), ("Steel_chrome", "steel", feet+taps)],
                 sockets={"bath": {"for": "water", "at": [0, .46, 0], "size": .6}}, setting=("home", "bath"))

def shower():
    tray, chrome, glass = "#eef2f4", "#aab6c0", "#9fd4ea"
    t = [span("tray", -.45, .45, 0, .11, -.45, .45, tray, round=.15), span("basin", -.39, .39, .06, .2, -.39, .39, "#d5dde2", mode="sub", round=.2), cyl("drain", [0, .06, 0], .05, .012, "#7d8890")]
    s = [rod("riser", [0, .05, -.41], [0, 2.02, -.41], .028, chrome), rod("arm", [0, 2.0, -.42], [0, 2.0, -.14], .028, chrome), rod("neck", [0, 2.01, -.15], [0, 1.95, -.15], .03, chrome),
         lathe("head", [0, 1.93, -.15], [[.13, -.03], [.13, -.005], [.05, .035], [.02, .045]], chrome), cyl("mixer", [0, 1.1, -.40], .085, .05, chrome, axis="z", round=.2),
         rod("lever", [0, 1.1, -.37], [.13, 1.06, -.37], .022, "#d9413a"), rod("hinge_post", [-.415, .05, -.36], [-.415, 1.9, -.36], .025, chrome), rod("brace", [-.42, 1.3, -.36], [0, 1.3, -.41], .02, chrome)]
    g = [span("pane", -.43, -.40, .14, 1.86, -.35, .40, glass)]
    frame = [span("top", -.44, -.39, 1.84, 1.89, -.36, .42, chrome), span("bottom", -.44, -.39, .11, .16, -.36, .42, chrome), span("edge", -.44, -.39, .11, 1.89, .37, .42, chrome),
             rod("handle", [-.37, .95, .32], [-.37, 1.25, .32], .018, chrome), span("stub", -.41, -.37, 1.0, 1.03, .30, .34, chrome), span("stub2", -.41, -.37, 1.17, 1.2, .30, .34, chrome)]
    return thing("shower", ["douche", "shower cubicle"], "Shower: white tray, chrome riser with a round head, red lever and a glass side door.",
                 [("Ceramic_tray", "ceramic", t), ("Steel_chrome", "steel", s), ("Clear_glass_door", "clear_glass", g), ("Steel_door", "steel", frame)],
                 parts={"door": part(["Clear_glass_door", "Steel_door"], "hinge", [-.415, 1.0, -.35], [0, 1, 0])},
                 sockets={"head": {"for": "water", "at": [0, 1.9, -.15], "dir": [0, -1, 0], "size": .22}}, setting=("home", "bath"))

def television():
    c, glass = "#2b2f36", "#1b2a3c"
    p = [slab("set", [0, .44, 0], 1.2, .68, .07, .03, c), span("recess", -.57, .57, .14, .75, .005, .1, c, mode="sub"), span("hump", -.35, .35, .2, .55, -.09, -.02, c, round=.3),
         grp("foot", [rod("leg", [0, .12, 0], [.05, .02, .11], .022, "#8d959d"), rod("leg_back", [0, .12, 0], [.05, .02, -.11], .022, "#8d959d")], at=[.40, 0, 0], mirror="x"),
         box("led", [0, .12, .035], [.05, .012, .012], "#e8453c")]
    g = [span("screen", -.575, .575, .135, .755, -.01, .02, glass), box("shine", [-.30, .55, .019], [.04, .30, .006], "#5a7896", rotate=[0, 0, -40]), box("shine2", [-.21, .53, .019], [.015, .20, .006], "#5a7896", rotate=[0, 0, -40])]
    return thing("television", ["tv", "telly", "screen"], "Flat-screen television: thin dark frame, dark glass screen, two splayed feet.", [("Plastic", "plastic", p), ("Clear_glass_screen", "clear_glass", g)])

def table_lamp():
    base, shade = "#2f9aa8", "#ffd56b"
    b = [lathe("body", [0, .12, 0], [[.075, -.12], [.085, -.10], [.06, -.075], [.105, -.03], [.11, .01], [.08, .06], [.032, .095], [.028, .13], [.035, .14]], base),
         rod("stem", [0, .24, 0], [0, .47, 0], .012, "#d8c9a0")]
    sh = [grp("shade", [lathe("cone", [0, .38, 0], [[.165, -.11], [.09, .11]], shade), lathe("inside", [0, .366, 0], [[.152, -.115], [.078, .11]], "#fff0c0", mode="sub")]),
          ring("hem", .27, .29, .171, .148, "#e0862f"), ring("hem_top", .475, .495, .097, .075, "#e0862f"), box("spider", [0, .462, 0], [.175, .012, .012], "#e0862f"), box("spider2", [0, .462, 0], [.012, .012, .175], "#e0862f")]
    return thing("table_lamp", ["lamp", "bedside lamp", "light"], "Table lamp: round teal ceramic base, warm yellow cone shade, bulb inside.",
                 [("Ceramic_base", "ceramic", b), ("Cloth_shade", "cloth", sh), ("Lamp_bulb", "lamp", [ball("bulb", [0, .325, 0], [.08, .10, .08], "#fff7d8")])], setting=("home", "bedroom"))

def flashlight():
    c, dk, y = "#d8403a", "#8f2a27", .034
    z = lambda n, r, z0, z1, col, **k: cyl(n, [0, y, (z0+z1)/2], r, z1-z0, col, axis="z", **k)
    b = [z("tube", .023, -.075, .045, c), z("cap", .026, -.092, -.07, dk, round=.25), z("neck", .028, .035, .06, c), z("head", .034, .055, .092, c, round=.12),
         z("bezel", .027, .082, .12, c, mode="sub"),
         grp("grip", [z("o", .03, -.003, .003, dk), z("i", .0205, -.02, .02, dk, mode="sub")], at=[0, 0, -.03], mode="sub", repeat=lin(1, 1, 5, 0, 0, .013))]
    return thing("flashlight", ["torch", "lamp"], "Red hand torch with a flared head, glass lens, ribbed grip and black switch.",
                 [("Aluminium", "aluminium", b), ("Clear_glass_lens", "clear_glass", [z("lens", .029, .076, .088, "#fff4a8", round=.3)]),
                  ("Rubber_switch", "rubber", [span("switch", -.01, .01, y+.018, y+.033, .005, .035, "#25282d", round=.4)])],
                 mount="held", setting=("camp",))

def smartphone():
    c, glass = "#2c3038", "#182436"
    p = [slab("body", [0, .075, 0], .075, .15, .009, .012, "#4a7fd4"), slab("bump", [.016, .124, -.005], .028, .028, .006, .007, c),
         *[cyl(f"lens{i}", [.016, y, -.0085], .0055, .003, "#0c0e12", axis="z") for i, y in enumerate((.130, .118))],
         span("button", .036, .0395, .09, .115, -.002, .002, c), span("volume", -.0395, -.036, .085, .11, -.002, .002, c)]
    g = [slab("screen", [0, .075, .0045], .068, .142, .003, .010, glass), box("speaker", [0, .139, .0058], [.018, .0035, .002], "#05070a"),
         box("shine", [-.010, .098, .0058], [.004, .05, .001], "#4d6c94", rotate=[0, 0, -35])]
    return thing("smartphone", ["phone", "mobile", "cell phone", "mobile phone"], "Smartphone standing upright: blue back, dark screen, camera bump.",
                 [("Plastic", "plastic", p), ("Clear_glass_screen", "clear_glass", g)], mount="held")

def wrist_watch():
    s, leather, ink, y = "#d3d9de", "#8a4a26", "#22262c", .12
    z = lambda n, r, z0, z1, col, **k: cyl(n, [0, y, (z0+z1)/2], r, z1-z0, col, axis="z", **k)
    st = [z("case", .030, -.006, .006, s, round=.2), z("dial", .026, .003, .0072, "#fdfdf8"), rod("crown", [.028, y, 0], [.037, y, 0], .0055, s)]
    for i in range(12):
        a = math.radians(i*30); r0 = .017 if i % 3 == 0 else .019
        st.append(rod(f"mark{i}", [r0*math.sin(a), y+r0*math.cos(a), .0072], [.023*math.sin(a), y+.023*math.cos(a), .0072], .0017, ink, round=0))
    st += [rod("hour", [0, y, .008], [-.011, y+.007, .008], .0022, ink), rod("minute", [0, y, .0085], [.013, y+.012, .0085], .0017, ink), z("pin", .003, .006, .0095, "#d8403a")]
    gl = [grp("crystal", [z("o", .0295, .004, .009, "#bfe6f5", round=.3), z("i", .0252, -.01, .03, "#bfe6f5", mode="sub")])]
    lt = [span("upper", -.017, .017, y+.024, .236, -.004, .002, leather, round=.3), span("lower", -.017, .017, .004, y-.024, -.004, .002, leather, round=.3),
          span("loop", -.020, .020, .050, .062, -.006, .005, "#5e2f16"), span("buckle", -.022, .022, .224, .240, -.005, .004, "#c79a3a", round=.2),
          *[cyl(f"hole{i}", [0, .012+i*.011, 0], .0028, .03, "#4a2410", axis="z", mode="sub") for i in range(3)]]
    return thing("wrist_watch", ["watch", "wristwatch"], "Wrist watch: round steel case, white dial with bar marks, brown leather strap.",
                 [("Steel", "steel", st), ("Clear_glass", "clear_glass", gl), ("Leather_strap", "leather", lt)], mount="held")

def stove():
    c, dark, iron, chrome = "#e8edf0", "#3a4047", "#2a2d31", "#9aa5ae"
    body = [span("case", -.30, .30, .06, .88, -.30, .26, c, round=.04), span("oven", -.24, .24, .18, .62, -.24, .5, "#4a4f55", mode="sub"),
            span("plinth", -.27, .27, 0, .08, -.27, .22, dark), span("top", -.305, .305, .86, .90, -.305, .29, dark, round=.2),
            span("back", -.30, .30, .89, 1.0, -.30, -.25, c, round=.3), span("panel", -.30, .30, .70, .86, .25, .285, c),
            *[cyl(f"knob{i}", [x, .78, .30], .033, .05, "#d8403a", axis="z", round=.3) for i, x in enumerate((-.21, -.07, .07, .21))]]
    burn, sock = [], {}
    for i, (x, z, r) in enumerate(((-.15, .13, .095), (.15, .13, .075), (-.15, -.13, .075), (.15, -.13, .095)), 1):
        burn.append(grp(f"burner{i}", [ring("grate", .895, .935, r, r-.025, iron), cyl("cap", [0, .91, 0], r*.38, .03, iron, round=.3),
                                       box("bar", [0, .926, 0], [2*r, .018, .022], iron), box("bar2", [0, .926, 0], [.022, .018, 2*r], iron)], at=[x, 0, z]))
        sock[f"flame_{i}"] = {"for": "fire", "at": [x, .93, z], "size": r}
    door = [span("leaf", -.28, .28, .11, .68, .262, .31, c, round=.1), span("window_hole", -.19, .19, .23, .52, .2, .4, dark, mode="sub"),
            rod("handle", [-.20, .615, .345], [.20, .615, .345], .018, chrome, round=.6), span("post", .15, .19, .60, .63, .30, .345, chrome, mirror="x")]
    win = [span("glass", -.20, .20, .22, .53, .27, .298, "#24384a")]
    return thing("stove", ["cooker", "oven", "kitchen stove"], "White cooker: four black burner grates, red knobs, oven door with a window.",
                 [("Steel", "steel", body), ("Cast_iron_burners", "cast_iron", burn), ("Clear_glass_oven_window", "clear_glass", win), ("Steel_door", "steel", door)],
                 parts={"oven_door": part(["Steel_door", "Clear_glass_oven_window"], "hinge", [0, .11, .28], [1, 0, 0])}, sockets=sock, setting=("kitchen",))

def chair():
    c, dk = "#c07d3e", "#9c5f2a"
    s = [span("front_leg", .165, .22, 0, .45, .165, .22, c, mirror="x", round=.15),
         grp("post", [span("p", .165, .22, 0, .92, -.22, -.165, c, round=.15)], mirror="x"),
         span("seat", -.235, .235, .43, .48, -.225, .24, c, round=.15), *[span(f"board{i}", x-.004, x+.004, .472, .49, -.3, .3, dk, mode="sub") for i, x in enumerate((-.078, .078))],
         span("apron_side", .175, .205, .37, .44, -.19, .19, dk, mirror="x"), span("apron_front", -.19, .19, .37, .44, .178, .208, dk), span("apron_back", -.19, .19, .37, .44, -.208, -.178, dk),
         span("stretcher", .178, .202, .14, .18, -.19, .19, dk, mirror="x"),
         span("top_rail", -.23, .23, .81, .93, -.22, -.17, c, round=.35), span("low_rail", -.17, .17, .55, .60, -.21, -.175, c),
         grp("slats", [span("slat", -.022, .022, .59, .82, -.205, -.178, c)], repeat=lin(3, 1, 1, .095, 0, 0))]
    return thing("chair", ["seat", "dining chair", "wooden chair"], "Plain wooden dining chair: four legs, plank seat, back with three slats.", [("Lumber", "lumber", s)], setting=("home", "kitchen"))

TYPES = {f.__name__: f for f in (trash_can, refrigerator, toilet, bathtub, shower, television, table_lamp, flashlight, smartphone, wrist_watch, stove, chair)}
if __name__ == "__main__": run(TYPES)
