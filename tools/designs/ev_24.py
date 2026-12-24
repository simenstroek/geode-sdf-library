"""Home and tools. python tools/designs/ev_24.py [id ...] [cNN]. Also writes each type.json. kit() and arc() serve ev_25."""
import json, math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from ev_11 import *

def P(mat, shapes, suf=""): return (mat.capitalize() + ("_" + suf if suf else ""), mat, shapes)
def arc(n, at, ro, ri, d, c, clip=None, **k):
    """Flat ring facing z; clip=(x0,x1,y0,y1) keeps that window."""
    s = [cyl("o", [0, 0, 0], ro, d, c, axis="z", round=k.pop("round", .1)), cyl("i", [0, 0, 0], ri, d+.2, c, axis="z", mode="sub")]
    if clip: s.append(span("clip", *clip, -d, d, c, mode="intersect"))
    return grp(n, s, at=at, **k)
def kit(rows, types):
    """rows: {id: (category, real size, brief, aka, batch)}: write the type folders, then the candidates."""
    for t, (cat, s, brief, aka, batch) in rows.items():
        d = ROOT/"everyday/props"/cat/t; (d/"candidates").mkdir(parents=True, exist_ok=True)
        json.dump({"id": t, "category": "props/"+cat, "culture": "everyday", "name": t.replace("_", " ").capitalize(), "brief": brief,
                   "max_dim_m": [round(.8*s, 4), round(1.25*s, 4)], "batch": batch, "aka": aka}, open(d/"type.json", "w"), indent=1)
    run(types)
def mk(rows, t, layers, **k):
    return thing(t, rows[t][3], rows[t][2], layers, **k)

H, T, M = "9 Home", "10 Tools, tech and music", "10 Tools, tech and music"
R = {
 "microwave": ("kitchen", .52, "White microwave oven with a windowed door, handle and two knobs.", ["microwave oven"], H),
 "toaster": ("kitchen", .30, "Red toaster with two slices of bread sticking out.", ["bread toaster"], H),
 "vacuum_cleaner": ("household", 1.1, "Upright vacuum cleaner with floor head, dust cup and handle.", ["vacuum", "hoover"], H),
 "washing_machine": ("household", .85, "White washing machine with a round glass door.", ["washer", "laundry machine"], H),
 "soap": ("household", .16, "Pink bar of soap with bubbles on a blue dish.", ["bar of soap", "bubbles"], H),
 "towel": ("household", .40, "Stack of folded striped towels.", ["bath towel", "towels"], H),
 "toothbrush": ("household", .19, "Toothbrush with a stripe of paste on the bristles.", ["tooth brush", "toothpaste"], H),
 "sponge": ("household", .13, "Yellow sponge with holes and a green scrubbing side.", ["scrubber", "bath sponge"], H),
 "mop": ("household", 1.3, "String mop standing in a blue bucket.", ["mop and bucket", "floor mop"], H),
 "wallet": ("clothing", .12, "Brown leather wallet with notes and a card peeping out.", ["purse", "billfold"], H),
 "remote_control": ("tech", .19, "Remote control with coloured buttons.", ["remote", "tv remote", "clicker"], T),
 "loudspeaker": ("tech", .42, "Wooden loudspeaker box with two round cones.", ["speaker", "stereo"], T),
 "newspaper": ("household", .40, "Folded newspaper with grey lines for print.", ["paper", "news"], H),
 "ruler": ("tools", .31, "Yellow ruler with tick marks, standing on its edge.", ["straightedge", "measure"], T),
 "suitcase": ("containers", .70, "Blue wheeled suitcase with a carry handle.", ["luggage", "travel bag", "case"], H),
 "briefcase": ("containers", .45, "Brown leather briefcase with brass clasps.", ["attache case", "work bag"], H),
 "lunch_box": ("containers", .28, "Bright lunch box with a lid, handle and latch.", ["lunchbox", "lunch tin"], H),
 "battery": ("tools", .05, "Upright round battery with a top nub.", ["batteries", "cell", "power cell"], T),
 "chainsaw": ("tools", .80, "Toy-clean orange chainsaw.", ["chain saw", "saw"], T),
 "lawn_mower": ("garden", 1.3, "Red push lawn mower with four wheels and a handle.", ["lawnmower", "mower", "grass cutter"], T),
 "crayon": ("household", .10, "Fat red wax crayon in a paper wrapper.", ["wax crayon", "color"], H),
 "birdhouse": ("garden", .42, "Small wooden birdhouse with a red roof, round hole and perch.", ["bird house", "nest box"], H),
 "pillow": ("household", .60, "Plump white pillow with blue stripes.", ["cushion"], H),
 "alarm_clock": ("household", .20, "Round red alarm clock with two bells and hands.", ["clock", "alarm"], H),
}

def microwave():
    w, dk, g = "#eef1f4", "#2c333b", "#9aa5ae"
    case = [span("case", -.26, .26, .02, .31, -.19, .16, w, round=.08), span("cavity", -.23, .10, .055, .275, -.15, .3, "#c8d0d6", mode="sub"),
            span("feet", .19, .23, 0, .03, .08, .13, dk, mirror="x"), span("feet_b", .19, .23, 0, .03, -.16, -.11, dk, mirror="x"),
            span("panel", .13, .245, .045, .285, .155, .17, "#c5ced6", round=.1), span("display", .145, .23, .235, .265, .165, .176, dk),
            *[cyl(f"knob{i}", [.188, y, .172], .028, .03, dk, axis="z", round=.2) for i, y in enumerate((.18, .10))]]
    door = [span("leaf", -.255, .12, .03, .30, .158, .19, w, round=.1), span("hole", -.22, .06, .07, .26, .1, .3, w, mode="sub"),
            rod("handle", [.092, .08, .208], [.092, .25, .208], .012, g), *[span(f"st{i}", .082, .102, y, y+.018, .18, .208, g) for i, y in enumerate((.08, .232))]]
    glass = [span("glass", -.23, .07, .06, .27, .166, .18, "#3b5670"), box("shine", [-.16, .19, .181], [.022, .11, .003], "#7d9cb8", rotate=[0, 0, -40])]
    return mk(R, "microwave", [P("steel", case), P("steel", door, "door"), P("clear_glass", glass, "door")],
              parts={"door": part(["Steel_door", "Clear_glass_door"], "hinge", [-.255, .16, .17], [0, 1, 0])}, hollow=("Steel",), setting=("kitchen",))

def toaster():
    c, dk, crust, crumb = "#e3433c", "#33383f", "#b9702c", "#f6d794"
    body = [span("body", -.14, .14, .015, .17, -.085, .085, c, round=.35), span("base", -.135, .135, 0, .035, -.08, .08, dk, round=.2),
            span("slot", -.095, .095, .09, .3, .018, .05, dk, mode="sub", mirror="z"),
            span("lever", .13, .17, .10, .125, -.025, .025, dk, round=.3), cyl("knob", [.145, .055, 0], .018, .02, "#e8ecef", axis="x")]
    def slice_(n, z, x):
        def s(nm, g, d, col):
            return grp(nm, [span("sq", -.075+g, .075-g, .09, .215, -d, d, col), *[cyl(f"top{i}", [sx*.033, .215, 0], .048-g, 2*d, col, axis="z") for i, sx in enumerate((-1, 1))]])
        return grp(n, [s("crust", 0, .012, crust), s("crumb", .012, .0145, crumb)], at=[x, 0, z])
    return mk(R, "toaster", [P("enamel", body), P("bread", [slice_("front", .034, .004), slice_("back", -.034, -.004)])], setting=("kitchen",))

def vacuum_cleaner():
    c, dk, g = "#8a4fd0", "#2e3238", "#aab4bc"
    body = [span("head", -.17, .17, .02, .10, -.02, .22, c, round=.4), span("bumper", -.175, .175, .015, .045, .17, .228, dk, round=.3),
            cyl("wheel", [.15, .045, -.01], .045, .05, dk, axis="x", mirror="x", round=.2),
            rod("neck", [0, .07, .03], [0, .24, -.02], .035, dk),
            span("motor", -.11, .11, .20, .40, -.10, .07, c, round=.35), span("spine", -.05, .05, .36, .80, -.10, -.04, c, round=.3),
            cyl("cup_lid", [0, .715, .005], .095, .05, c, round=.3),
            rod("pole", [0, .75, -.07], [0, 1.0, -.07], .022, g),
            arc("grip", [0, 1.02, -.07], .085, .048, .045, dk)]
    cup = [cyl("cup", [0, .545, .005], .085, .31, "#bfe6f5", round=.15)]
    fl = [cyl("dust", [0, .43, .005], .089, .05, "#8d8f96")]
    return mk(R, "vacuum_cleaner", [P("plastic", body+fl), P("clear_glass", cup)])

def washing_machine():
    w, dk, ch = "#f2f5f7", "#3a4047", "#b4bec6"
    case = [span("case", -.30, .30, .03, .85, -.28, .28, w, round=.06), cyl("drum_hole", [0, .38, .2], .19, .36, "#8b959e", axis="z", mode="sub"),
            box("foot", [.24, .025, .22], [.07, .05, .07], dk, mirror="x"), box("foot_b", [.24, .025, -.22], [.07, .05, .07], dk, mirror="x"),
            span("panel", -.29, .29, .70, .83, .27, .29, "#cfd8de", round=.1), span("drawer", -.26, -.07, .73, .80, .28, .30, w, round=.2),
            cyl("knob", [.07, .765, .30], .042, .045, "#3f8fd6", axis="z", round=.2), box("led", [.19, .765, .292], [.10, .045, .012], dk),
            grp("drum", [cyl(f"p{i}", [.1*math.cos(i*2.1), .38+.1*math.sin(i*2.1), .025], .03, .03, "#6d7882", axis="z") for i in range(3)])]
    door = [arc("rim", [0, .38, .295], .235, .155, .05, ch, round=.3), span("catch", .21, .255, .35, .41, .28, .325, dk)]
    glass = [cyl("glass", [0, .38, .295], .165, .03, "#4f8fc0", axis="z", round=.3), box("shine", [-.06, .43, .312], [.028, .11, .004], "#c6e6fa", rotate=[0, 0, -45])]
    return mk(R, "washing_machine", [P("steel", case), P("steel", door, "door"), P("clear_glass", glass, "door")],
              parts={"door": part(["Steel_door", "Clear_glass_door"], "hinge", [-.22, .38, .29], [0, 1, 0])}, hollow=("Steel",))

def soap():
    d, p, f = "#4fa8d8", "#ff8fb3", "#f4fbff"
    dish = [lathe("dish", [0, .014, 0], [[.052, -.014], [.072, .006], [.076, .014]], d), cyl("well", [0, .026, 0], .066, .02, "#8fcdec", mode="sub")]
    bar = [span("bar", -.052, .042, .014, .05, -.032, .032, p, round=.6), span("stamp", -.03, .018, .048, .056, -.014, .014, "#ffabc6", round=.8)]
    bub = [ball(f"b{i}", [x, y, z], s, f) for i, (x, y, z, s) in enumerate(((.045, .042, .012, .042), (.05, .07, -.004, .026), (.022, .058, -.018, .024), (.04, .036, .028, .024), (.046, .05, -.016, .024), (.046, .086, -.002, .018)))]
    return mk(R, "soap", [P("ceramic", dish), P("wax", bar), P("foam", bub)], setting=("home", "bath"))

def towel():
    cols = ("#2fb5ac", "#f6f1e6", "#ff8a5c")
    s = []
    for i, c in enumerate(cols):
        y, w = i*.068, .20-i*.012; st = "#ffffff" if i != 1 else "#3f8fd6"
        s += [grp(f"fold{i}", [span("cloth", -w, w, y, y+.072, -.13, .13, c, round=.55),
                               span("crease", -w-.01, w+.01, y+.033, y+.040, .10, .2, c, mode="sub")]),
              *[grp(f"stripe{i}_{j}", [span("s", x, x+.022, y-.002, y+.074, -.132, .132, st, round=.55)]) for j, x in enumerate((-w+.045, -w+.085))]]
    return mk(R, "towel", [P("cotton", s)], setting=("home", "bath"))

def toothbrush():
    c, w = "#2f8fe0", "#f8fbff"
    h = [span("handle", -.095, .03, 0, .012, -.011, .011, c, round=.7), span("grip", -.085, -.025, .006, .016, -.007, .007, "#ffd23c", round=.8),
         span("neck", .025, .055, .002, .011, -.006, .006, c, round=.5), span("head", .05, .098, 0, .012, -.011, .011, c, round=.5)]
    br = [grp("tufts", [box("tuft", [0, 0, 0], [.0075, .018, .007], w, round=.3)], at=[.074, .020, 0], repeat=lin(5, 1, 2, .009, 0, .009))]
    paste = [rod("paste", [.056, .033, 0], [.092, .033, 0], .0065, "#e8454a", round=.9), rod("swirl", [.062, .040, 0], [.086, .040, 0], .0042, "#f4fbff", round=.9)]
    return mk(R, "toothbrush", [P("plastic", h), P("rubber", br, "bristles"), P("foam", paste)], mount="held", setting=("home", "bath"))

def sponge():
    y, g = "#ffd83a", "#3f9e54"
    holes = [ball(f"h{i}", [x, yy, z], s, "#d9a91c", mode="sub") for i, (x, yy, z, s) in enumerate(((-.035, .056, .008, .018), (.02, .057, -.018, .014), (.04, .054, .016, .012), (-.008, .055, .02, .01),
             (-.03, .028, .04, .016), (.015, .04, .041, .011), (.045, .022, .04, .014), (-.052, .042, .04, .01), (.064, .035, .01, .017), (.064, .045, -.022, .011)))]
    return mk(R, "sponge", [P("foam", [span("body", -.065, .065, .014, .058, -.04, .04, y, round=.3), *holes]), P("felt", [span("scour", -.065, .065, 0, .018, -.04, .04, g, round=.3)])], setting=("home", "kitchen"))

def mop():
    blue, wood, cl = "#2f7fd6", "#d99a4e", "#eceadf"
    bucket = [lathe("pail", [0, .15, 0], [[.14, -.15], [.19, .15]], blue), lathe("in", [0, .18, 0], [[.128, -.15], [.176, .15]], "#1f5c9e", mode="sub"), ring("rim", .28, .305, .20, .175, "#5aa2ee")]
    strands = [ball("wad", [.02, .22, 0], [.27, .16, .27], cl)]
    for i in range(11):
        a = i*math.tau/11; x, z = math.cos(a), math.sin(a)
        strands += [rod(f"s{i}", [.02, .27, 0], [.02+.19*x, .325, .19*z], .022, cl, round=.9), rod(f"d{i}", [.02+.19*x, .325, .19*z], [.02+.215*x, .20, .215*z], .022, cl, round=.9)]
    stick = [rod("pole", [.02, .24, 0], [-.22, 1.27, 0], .022, wood), rod("cap", [-.208, 1.22, 0], [-.228, 1.30, 0], .029, "#e8453c"), rod("socket", [.028, .21, 0], [-.012, .38, 0], .042, "#e8453c")]
    return mk(R, "mop", [P("plastic", bucket, "bucket"), P("cotton", strands), P("wood", stick)])

def wallet():
    c, st = "#8a4f28", "#e8c48a"
    body = [span("back", -.06, .06, 0, .082, -.014, .014, c, round=.2), span("fold", -.062, .062, -.0, .084, -.002, .002, "#5e3117"),
            span("flap", .022, .066, .028, .056, -.017, .02, "#6e3b1c", round=.25)]
    body += [span("pocket", -.055, .055, .006, .05, .008, .018, "#9c5f34", round=.1),
             *[span(f"stitch{i}", x, x+.008, .068, .0715, .012, .0155, st) for i, x in enumerate((-.051, -.037, -.023, -.009, .005, .019, .033, .045))]]
    notes = [span("note", -.05, .02, .05, .10, -.008, -.003, "#5fbf74"), span("note_mark", -.028, .0, .086, .096, -.009, -.002, "#d8f2d8"), span("card", .015, .048, .06, .094, .001, .006, "#3f8fd6", round=.15)]
    return mk(R, "wallet", [P("leather", body), P("paper", notes), P("brass", [cyl("snap", [.053, .042, .021], .0065, .005, "#f0c33c", axis="z", round=.3)])], mount="surface")

def remote_control():
    c = "#2f343c"
    b = [slab("body", [0, .095, 0], .058, .19, .022, .02, c)]
    k = [cyl("power", [-.014, .17, .012], .0075, .007, "#e8453c", axis="z"), cyl("src", [.014, .17, .012], .0075, .007, "#4cc264", axis="z"),
         cyl("dpad", [0, .137, .012], .020, .006, "#c6ced6", axis="z"), cyl("ok", [0, .137, .014], .008, .007, "#4a525c", axis="z"),
         *[cyl(f"k{i}", [(-1+i % 3)*.016, .097-(i//3)*.018, .012], .0062, .006, "#e6ebf0", axis="z") for i in range(9)],
         *[span(f"col{i}", x-.006, x+.006, .028, .040, .008, .0145, col) for i, (x, col) in enumerate(zip((-.018, -.006, .006, .018), ("#e8453c", "#4cc264", "#ffd23c", "#3f8fd6")))]]
    return mk(R, "remote_control", [P("plastic", b), P("rubber", k, "buttons")], mount="held")

def loudspeaker():
    wood, dk = "#b9763c", "#23262b"
    box_ = [span("case", -.13, .13, .015, .42, -.11, .10, wood, round=.08), span("foot", .08, .11, 0, .03, -.08, .07, dk, mirror="x"), span("face", -.115, .115, .03, .405, .09, .112, "#3b4048", round=.08)]
    cone = []
    for n, y, r in (("woofer", .145, .09), ("tweeter", .32, .052)):
        cone += [arc(n+"_rim", [0, y, .115], r, r*.74, .018, "#c3ccd4", round=.3), cyl(n+"_cone", [0, y, .11], r*.76, .012, "#5a626d", axis="z"), ball(n+"_cap", [0, y, .112], [r*.66, r*.66, r*.4], dk)]
    return mk(R, "loudspeaker", [P("lumber", box_), P("plastic", cone)])

def newspaper():
    paper, ink, head = "#f2efe4", "#8d8f94", "#4b4e55"
    s = [span("sheets", -.19, .19, 0, .022, -.14, .14, paper, round=.15), span("leaf", -.19, .19, .009, .012, -.2, .2, "#bdbab0", mode="sub"),
         span("top", -.188, .19, .019, .032, -.142, .138, "#fbf9f0", round=.2)]
    ms = [span("title", -.16, .16, .028, .035, -.122, -.084, head), span("rule", -.17, .17, .028, .034, -.074, -.066, ink), span("photo", -.16, -.025, .028, .035, -.048, .04, "#7f8f9e")]
    ms += [span(f"l{i}", .0, .165, .028, .034, -.048+i*.024, -.038+i*.024, ink) for i in range(8)]
    ms += [span(f"m{i}", -.16, -.025, .028, .034, .056+i*.024, .066+i*.024, ink) for i in range(3)]
    return mk(R, "newspaper", [P("paper", s+ms)], mount="surface")

def ruler():
    y, ink = "#ffd23c", "#33363c"
    s = [span("strip", -.155, .155, 0, .05, -.005, .005, y, round=.1)]
    s += [span(f"t{i}", -.14+i*.01-.0018, -.14+i*.01+.0018, .05-(.022 if i % 5 == 0 else .012), .0505, -.0065, .0065, ink) for i in range(29)]
    s += [cyl("hole", [.13, .014, 0], .007, .05, "#b8901c", axis="z", mode="sub")]
    return mk(R, "ruler", [P("plastic", s)], mount="surface")

def suitcase():
    c, dk, g = "#2f74d0", "#2b3038", "#b9c3cb"
    case = [span("case", -.23, .23, .07, .62, -.12, .12, c, round=.18), span("seam", -.3, .3, .07, .7, -.006, .006, "#1d4f94", mode="sub"), span("core", -.222, .222, .078, .612, -.01, .01, "#1d4f94"),
            *[span(f"rib{i}", x-.022, x+.022, .12, .57, -.132, .132, "#4a91e8", round=.5) for i, x in enumerate((-.12, 0, .12))]]
    trim = [grp("wheel", [cyl("w", [0, .032, 0], .032, .035, dk, axis="x", round=.2), span("fork", -.012, .012, .03, .085, -.012, .012, dk)], at=[.17, 0, .075], mirror="xz"),
            span("pole", .055, .075, .60, .70, -.02, .0, g, mirror="x"), span("grip", -.095, .095, .68, .715, -.032, .012, dk, round=.6)]
    return mk(R, "suitcase", [P("plastic", case), P("rubber", trim)])

def briefcase():
    c, dk, br = "#9a5a2c", "#5e3117", "#f0c33c"
    case = [span("case", -.225, .225, 0, .30, -.055, .055, c, round=.18), span("flap", -.228, .228, .17, .302, -.059, .062, "#84481f", round=.15),
            arc("handle", [0, .295, 0], .09, .056, .035, dk, clip=(-.2, .2, 0, .2)), box("lug", [.073, .30, 0], [.045, .025, .045], dk, mirror="x")]
    m = [grp("clasp", [span("plate", -.026, .026, .14, .20, .055, .07, br, round=.2), span("tongue", -.012, .012, .185, .215, .058, .072, br)], at=[.11, 0, 0], mirror="x"),
         box("corner", [.205, .018, .048], [.045, .045, .022], br, mirror="x", round=.3)]
    return mk(R, "briefcase", [P("leather", case), P("brass", m)])

def lunch_box():
    c, lid, y, dk = "#3f8fd6", "#e8453c", "#ffd23c", "#2f343c"
    body = [span("tub", -.135, .135, 0, .125, -.075, .075, c, round=.2), span("in", -.12, .12, .015, .3, -.06, .06, "#2a6aa6", mode="sub"), span("band", -.137, .137, .04, .062, -.077, .077, y, round=.2)]
    top = [grp("lid", [cyl("dome", [0, .122, 0], .076, .272, lid, axis="x", round=.15), span("cut", -.2, .2, 0, .122, -.1, .1, lid, mode="sub")]),
           arc("handle", [0, .19, 0], .062, .036, .022, dk, clip=(-.1, .1, 0, .1)), box("lug", [.048, .197, 0], [.03, .022, .032], dk, mirror="x")]
    latch = [span("latch", -.022, .022, .095, .155, .068, .088, "#c9d2da", round=.2)]
    return mk(R, "lunch_box", [P("enamel", body), P("enamel", top, "lid"), P("steel", latch, "lid")], parts={"lid": part(["Enamel_lid", "Steel_lid"], "hinge", [0, .122, -.072], [1, 0, 0])}, hollow=("Enamel",))

def battery():
    s = [cyl("body", [0, .022, 0], .0095, .044, "#3fae5a", round=.1), cyl("band", [0, .032, 0], .0099, .018, "#f4f6f8"), cyl("stripe", [0, .021, 0], .0099, .003, "#ffd23c")]
    m = [cyl("base", [0, .0008, 0], .008, .0022, "#cfd6dc"), cyl("cap", [0, .0448, 0], .0085, .0025, "#cfd6dc"), cyl("nub", [0, .0475, 0], .0033, .0045, "#cfd6dc", round=.2)]
    return mk(R, "battery", [P("plastic", s), P("steel", m)], mount="surface")

def chainsaw():
    o, dk, s = "#ff8a1f", "#2e3238", "#c3ccd4"
    body = [span("motor", -.30, .02, .05, .25, -.085, .085, o, round=.3), span("base", -.29, .0, .02, .09, -.075, .075, dk, round=.3), span("cover", -.24, -.06, .22, .285, -.06, .06, o, round=.5),
            cyl("clutch", [-.06, .14, .085], .065, .025, "#e8ecef", axis="z", round=.2), cyl("cap", [-.20, .19, .088], .025, .02, dk, axis="z")]
    hand = [grp("rear", [span("a", -.43, -.28, .19, .225, -.025, .025, dk, round=.4), span("b", -.43, -.395, .04, .22, -.025, .025, dk, round=.3), span("c", -.43, -.27, .03, .065, -.035, .035, dk, round=.3)]),
            arc("front", [-.05, .24, 0], .13, .095, .04, dk, clip=(-.2, .2, -.01, .2))]
    bar = [span("bar", .0, .34, .095, .185, -.014, .014, s), cyl("tip", [.34, .14, 0], .045, .028, s, axis="z"), span("groove", .04, .33, .132, .148, .008, .05, "#8d969e", mode="sub")]
    teeth = [grp("top", [box("t", [0, 0, 0], [.022, .022, .03], "#59616a", rotate=[0, 0, 45])], at=[.19, .187, 0], repeat=lin(8, 1, 1, .042, 0, 0)),
             grp("bot", [box("t", [0, 0, 0], [.022, .022, .03], "#59616a", rotate=[0, 0, 45])], at=[.19, .093, 0], repeat=lin(8, 1, 1, .042, 0, 0)),
             *[box(f"nose{i}", [.34+.047*math.cos(a), .14+.047*math.sin(a), 0], [.022, .022, .03], "#59616a", rotate=[0, 0, math.degrees(a)+45]) for i, a in enumerate((-.8, 0, .8))]]
    return mk(R, "chainsaw", [P("plastic", body), P("rubber", hand, "handles"), P("steel", bar+teeth)], setting=("garden",))

def lawn_mower():
    c, dk, g = "#e8453c", "#2b2f35", "#b4bec6"
    deck = [span("deck", -.26, .26, .10, .23, -.28, .34, c, round=.35), span("skirt", -.27, .27, .09, .13, -.29, .35, "#a92f2a", round=.3),
            cyl("engine", [0, .27, .04], .14, .12, dk, round=.25), cyl("top", [0, .355, .04], .10, .06, c, round=.4), cyl("capf", [.06, .385, .02], .03, .035, "#ffd23c")]
    def wheels(z, r):
        return [grp("w", [cyl("tyre", [0, 0, 0], r, .065, dk, axis="x", round=.25), cyl("hub", [.028, 0, 0], r*.45, .022, "#ffd23c", axis="x")], at=[.29, r, z], mirror="x"),
                rod("axle", [-.29, r, z], [.29, r, z], .018, "#59616a")]
    bar = [rod("arm", [.19, .17, -.25], [.19, .92, -.72], .022, g, mirror="x"), rod("cross", [-.19, .55, -.49], [.19, .55, -.49], .018, g), rod("grip", [-.22, .92, -.72], [.22, .92, -.72], .032, dk)]
    return mk(R, "lawn_mower", [P("steel", deck), P("steel", bar, "handle"), P("rubber", wheels(.24, .10), "front"), P("rubber", wheels(-.22, .12), "back")],
              parts={"front_wheels": part(["Rubber_front"], "spin", [0, .10, .24], [1, 0, 0]), "back_wheels": part(["Rubber_back"], "spin", [0, .12, -.22], [1, 0, 0])}, setting=("garden",))

def crayon():
    c, dk, lab = "#e8333c", "#a81f28", "#ffd23c"
    w = [cyl("stick", [0, .039, 0], .011, .078, c, round=.08), lathe("tip", [0, .0875, 0], [[.0095, -.0105], [.0035, .0085], [.001, .0105]], c)]
    p = [ring("wrap", .010, .064, .0122, .0095, lab), ring("band", .018, .023, .0127, .010, dk), ring("band2", .051, .056, .0127, .010, dk), grp("oval", [ball("o", [0, 0, 0], [.012, .022, .004], dk)], at=[0, .037, .0113])]
    return mk(R, "crayon", [P("wax", w), P("paper", p)], mount="surface")

def birdhouse():
    w, roof, dk = "#e5b267", "#d8453a", "#3b2616"
    def gable(n, y, h, half, z0, z1, c):
        a = math.degrees(math.atan2(h, half))
        return grp(n, [span("b", -half, half, y, y+h, z0, z1, c),
                       *[grp(f"cut{s}", [box("k", [0, .5, 0], [2, 1, 1], c)], at=[s*half/2, y+h/2, 0], rotate=[0, 0, -s*a], mode="sub") for s in (-1, 1)]])
    wood = [span("walls", -.11, .11, 0, .21, -.09, .09, w), gable("gable", .21, .11, .11, -.09, .09, w),
            cyl("hole", [0, .15, .09], .045, .08, dk, axis="z", mode="sub"), span("floor", -.125, .125, 0, .03, -.105, .105, "#b98445"),
            rod("perch", [0, .07, .07], [0, .07, .16], .013, "#8a5a2c"), arc("frame", [0, .15, .092], .058, .044, .012, "#fbf3df")]
    a = math.degrees(math.atan2(.11, .11))
    r = [box(f"roof{s}", [s*.069, .274, 0], [.20, .032, .24], roof, rotate=[0, 0, -s*a]) for s in (-1, 1)] + [rod("ridge", [0, .342, -.12], [0, .342, .12], .018, "#a92f2a")]
    return mk(R, "birdhouse", [P("lumber", wood), P("wood", r, "roof")], setting=("garden",))

def pillow():
    w, b = "#f8fbff", "#5aa7e6"
    s = [ball("puff", [0, .09, 0], [.56, .20, .36], w), span("body", -.27, .27, .045, .135, -.18, .18, w, round=.8, blend=.04),
         *[rod(f"ear{i}", [sx*.22, .09, sz*.13], [sx*.30, .09, sz*.20], .026, w, round=.8, blend=.04) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]]
    pipe = [grp(f"stripe{i}", [ball("over", [0, .09, 0], [.568, .208, .368], b), span("band", x-.016, x+.016, -.05, .25, -.25, .25, b, mode="intersect")]) for i, x in enumerate((-.13, -.075, .075, .13))]
    return mk(R, "pillow", [P("cotton", s+pipe)], mount="surface", setting=("home", "bedroom"))

def alarm_clock():
    c, g, w, ink, y = "#e8453c", "#cfd6dc", "#fdfdf8", "#22262c", .095
    case = [cyl("drum", [0, y, 0], .072, .06, c, axis="z", round=.25), cyl("recess", [0, y, .035], .059, .02, c, axis="z", mode="sub")]
    face = [cyl("dial", [0, y, .027], .06, .008, w, axis="z")]
    for i in range(12):
        a = i*math.pi/6; r0 = .040 if i % 3 == 0 else .046
        face.append(rod(f"m{i}", [r0*math.sin(a), y+r0*math.cos(a), .0315], [.053*math.sin(a), y+.053*math.cos(a), .0315], .0028, ink, round=0))
    face += [rod("hour", [0, y, .034], [-.026, y+.016, .034], .0045, ink), rod("minute", [0, y, .036], [.030, y+.028, .036], .0035, ink), cyl("pin", [0, y, .036], .007, .008, c, axis="z")]
    m = [*[grp(f"bell{sx}", [grp("cup", [ball("d", [0, 0, 0], [.066, .066, .066], g), box("half", [0, -.05, 0], [.1, .1, .1], g, mode="sub")], at=[0, .004, 0]), ball("tip", [0, .04, 0], .014, g)], at=[sx*.05, .166, 0], rotate=[0, 0, -sx*28]) for sx in (1, -1)],
         rod("post", [.028, .14, 0], [.052, .174, 0], .006, g, mirror="x"), rod("hammer", [0, .15, 0], [0, .19, 0], .005, g), ball("knocker", [0, .196, 0], .022, g),
         rod("leg", [.038, .045, 0], [.062, .004, 0], .008, g, mirror="x")]
    return mk(R, "alarm_clock", [P("enamel", case), P("paper", face), P("steel", m)], mount="surface", setting=("home", "bedroom"))

TYPES = {t: globals()[t] for t in R}
if __name__ == "__main__": kit(R, TYPES)
