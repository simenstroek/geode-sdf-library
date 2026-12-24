"""Music and clothing. python tools/designs/ev_25.py [id ...] [cNN]. Also writes each type.json."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from ev_24 import *

M, C = "10 Tools, tech and music", "8 Clothing"
R = {
 "violin": ("instruments", .60, "Violin standing upright with its bow.", ["fiddle"], M),
 "electric_guitar": ("instruments", 1.0, "Red electric guitar standing on a small stand.", ["guitar"], M),
 "saxophone": ("instruments", .70, "Golden saxophone with round keys.", ["sax"], M),
 "trumpet": ("instruments", .50, "Golden trumpet with three valves.", ["horn", "bugle"], M),
 "drum_kit": ("instruments", 1.7, "Drum kit: bass drum, toms, snare and cymbals.", ["drums", "drum set", "drum"], M),
 "microphone": ("instruments", 1.5, "Microphone on a floor stand.", ["mic", "mike"], M),
 "headphones": ("tech", .22, "Over-ear headphones with a padded band.", ["headset", "earphones"], M),
 "sunglasses": ("clothing", .15, "Sunglasses with dark lenses.", ["shades", "glasses"], C),
 "scarf": ("clothing", .65, "Striped knitted scarf, looped with two fringed ends.", ["muffler"], C),
 "sock": ("clothing", .30, "Striped sock standing upright.", ["socks"], C),
 "glove": ("clothing", .26, "Knitted glove with five fingers.", ["gloves", "mitten"], C),
 "wool_hat": ("clothing", .26, "Knitted hat with a turned cuff and a pom-pom.", ["beanie", "bobble hat", "winter hat"], C),
 "top_hat": ("clothing", .30, "Tall black top hat with a red band.", ["magician hat", "hat"], C),
 "umbrella": ("clothing", 1.0, "Open umbrella with red and yellow panels, standing in a small base.", ["parasol", "brolly"], C),
 "backpack": ("clothing", .44, "School backpack with front pocket and straps.", ["rucksack", "school bag", "bag"], C),
 "handbag": ("clothing", .34, "Handbag with a curved handle and clasp.", ["purse", "bag"], C),
 "ring": ("clothing", .30, "Gold ring with a red gem, modelled large.", ["gold ring", "jewel ring"], C),
 "roller_skate": ("toys", .30, "Roller skate with four wheels.", ["rollerskate", "skates"], C),
}
BRASS, DARKBRASS = "#f2c14e", "#b98a26"
def disc(n, x, y, r, z0, z1, c, **k): return cyl(n, [x, y, (z0+z1)/2], r, z1-z0, c, axis="z", **k)

def violin():
    wood, dk, ebony, ivory = "#c0642a", "#7a3a16", "#1f1a18", "#efe3c4"
    body = [grp("body", [disc("low", 0, .135, .108, -.028, .028, wood, round=.15), disc("up", 0, .295, .086, -.028, .028, wood, round=.15),
                         span("mid", -.066, .066, .15, .28, -.028, .028, wood),
                         *[disc(f"waist{s}", s*.112, .228, .048, -.1, .1, wood, mode="sub") for s in (-1, 1)]]),
            span("neck", -.018, .018, .36, .50, -.02, .012, dk, round=.2), span("pegbox", -.022, .022, .49, .55, -.022, .012, dk, round=.2),
            cyl("scroll", [0, .565, -.005], .026, .036, dk, axis="x", round=.3), rod("pin", [0, .0, 0], [0, .04, 0], .012, ebony),
            *[rod(f"peg{i}", [-.046, y, -.005], [.046, y, -.005], .0075, ebony) for i, y in enumerate((.505, .535))]]
    top = [span("board", -.017, .017, .235, .50, .024, .042, ebony), span("support", -.012, .012, .34, .40, .008, .03, ebony),
           span("tail", -.022, .022, .05, .135, .025, .038, ebony, round=.3), span("bridge", -.034, .034, .172, .186, .025, .052, ivory, round=.2),
           grp("chin", [ball("c", [0, 0, 0], [.07, .045, .03], ebony)], at=[-.05, .075, .028]),
           *[box(f"f{s}", [s*.056, .185, .028], [.012, .075, .004], ebony, rotate=[0, 0, s*12], round=.4) for s in (-1, 1)]]
    strings = [span(f"str{i}", x-.0035, x+.0035, .12, .50, .040, .054, "#e8ecf0") for i, x in enumerate((-.008, .008))]
    a, b = [.108, .012, .02], [.13, .53, .02]
    bow = [rod("stick", a, b, .0085, "#8a3f14"), rod("hair", [a[0]+.022, a[1]+.01, .02], [b[0]+.022, b[1]-.004, .02], .0065, "#fbf6e6"),
           rod("frog", [a[0]-.004, a[1]+.012, .02], [a[0]+.026, a[1]+.012, .02], .013, ebony), rod("tipb", b, [b[0]+.026, b[1]-.004, .02], .011, ebony)]
    return mk(R, "violin", [P("wood", body), P("ebony", top), P("steel", strings), P("lumber", bow, "bow")], setting=("home",))

def electric_guitar():
    red, white, neck, fret, dk, g = "#e5323b", "#fbfbf5", "#e0a560", "#7a4a26", "#24262b", "#c9d2da"
    body = [grp("body", [disc("low", 0, .235, .17, -.03, .03, red, round=.2), disc("up", 0, .40, .135, -.03, .03, red, round=.2), span("mid", -.10, .10, .25, .40, -.03, .03, red),
                         *[disc(f"waist{s}", s*.185, .34, .065, -.1, .1, red, mode="sub") for s in (-1, 1)], disc("cut", 0, .575, .10, -.1, .1, red, mode="sub")])]
    pg = [grp("guard", [disc("a", -.01, .27, .10, .025, .036, white), span("b", -.085, .07, .28, .43, .025, .036, white, round=.3)])]
    nk = [span("neck", -.028, .028, .40, .875, -.012, .03, neck), span("head", -.05, .04, .86, 1.0, -.015, .022, red, round=.35)]
    fr = [span("board", -.024, .024, .42, .865, .028, .04, fret), *[span(f"fret{i}", -.024, .024, .48+i*.047, .488+i*.047, .038, .044, g) for i in range(8)]]
    hw = [span("pick1", -.055, .055, .325, .365, .03, .048, dk, round=.3), span("pick2", -.055, .055, .245, .285, .03, .048, dk, round=.3), span("bridge", -.05, .05, .155, .185, .025, .05, g),
          *[disc(f"knob{i}", x, y, .019, .025, .055, dk, round=.2) for i, (x, y) in enumerate(((.075, .20), (.11, .155)))],
          *[rod(f"peg{i}", [-.045, y, 0], [-.085, y, 0], .011, g) for i, y in enumerate((.885, .92, .955))],
          *[span(f"str{i}", x-.003, x+.003, .17, .885, .046, .05, g) for i, x in enumerate((-.012, 0, .012))]]
    stand = [rod("legl", [0, .10, -.05], [-.17, .012, .05], .014, dk), rod("legr", [0, .10, -.05], [.17, .012, .05], .014, dk), rod("back", [0, .10, -.05], [0, .012, -.20], .014, dk),
             rod("post", [0, .10, -.05], [0, .38, -.05], .014, dk), rod("yoke", [0, .12, -.05], [0, .075, .03], .014, dk), rod("rest", [-.09, .068, .02], [.09, .068, .02], .014, dk)]
    return mk(R, "electric_guitar", [P("wood", body+nk), P("plastic", pg, "guard"), P("ebony", fr), P("steel", hw), P("rubber", stand, "stand")])

def saxophone():
    c, d, dk, pearl = BRASS, DARKBRASS, "#22242a", "#fdf6e0"
    body = [lathe("tube", [0, .33, 0], [[.052, -.23], [.042, -.02], [.026, .23], [.022, .25]], c),
            arc("bow", [.085, .10, 0], .137, .033, .102, c, clip=(-.2, .2, -.2, 0), round=.45),
            lathe("riser", [.17, .17, 0], [[.052, -.07], [.056, .02], [.07, .08], [.115, .14]], c),
            lathe("bell_in", [.17, .29, 0], [[.04, -.10], [.052, -.02], [.10, .03]], d, mode="sub"),
            ring("lip", .30, .315, .122, .098, d, at=(.17, 0, 0)), rod("brace", [.03, .22, 0], [.14, .22, 0], .011, d),
            rod("neck1", [0, .57, 0], [-.025, .63, 0], .02, c, round=.5), rod("neck2", [-.025, .63, 0], [-.11, .64, 0], .016, c, round=.5), ball("elbow", [-.025, .628, 0], .037, c)]
    mouth = [rod("mouth", [-.10, .64, 0], [-.17, .625, 0], .018, dk, round=.5)]
    keys = [rod("rail", [.02, .18, .046], [.015, .52, .028], .008, d)]
    for i in range(6):
        y = .19+i*.062; z = .052-(y-.10)*.058
        keys += [disc(f"k{i}", -.004, y, .023, z-.012, z+.01, c, round=.3), disc(f"p{i}", -.004, y, .012, z, z+.016, pearl, round=.4)]
    keys += [disc(f"b{i}", .17+x, y, .024, z-.02, z+.008, d, round=.3) for i, (x, y, z) in enumerate(((0, .13, .058), (.005, .20, .065)))]
    return mk(R, "saxophone", [P("brass", body+keys), P("plastic", mouth)], mount="held")

def trumpet():
    c, d, pearl = BRASS, DARKBRASS, "#fdf6e0"
    y0, y1, t = .048, .115, .012
    body = [rod("lead", [-.21, y1, 0], [.04, y1, 0], t, c), rod("low", [-.10, y0, 0], [.10, y0, 0], t, c), rod("top", [.02, y1-.001, 0], [.12, y1-.001, 0], t, c),
            arc("bend_r", [.10, (y0+y1)/2, 0], (y1-y0)/2+t, (y1-y0)/2-t, 2*t, c, clip=(0, .2, -.1, .1), round=.4),
            arc("bend_l", [-.10, (y0+y1)/2, 0], (y1-y0)/2+t, (y1-y0)/2-t, 2*t, c, clip=(-.2, 0, -.1, .1), round=.4)]
    bell = [grp("bell", [lathe("flare", [0, 0, 0], [[.013, -.09], [.016, -.02], [.028, .04], [.064, .09]], c), lathe("in", [0, .06, 0], [[.012, -.04], [.022, -.005], [.056, .033]], d, mode="sub")], at=[.19, y1, 0], rotate=[0, 0, -90])]
    mp = [grp("cup", [lathe("m", [0, 0, 0], [[.019, -.014], [.017, -.004], [.009, .014]], d)], at=[-.222, y1, 0], rotate=[0, 0, -90])]
    valves = []
    for i, x in enumerate((-.055, -.015, .025)):
        valves += [cyl(f"v{i}", [x, .085, .004], .017, .13, c, round=.1), cyl(f"vc{i}", [x, .022, .004], .019, .014, d), cyl(f"vt{i}", [x, .152, .004], .019, .012, d),
                   cyl(f"stem{i}", [x, .172, .004], .006, .04, "#d8dee4"), cyl(f"btn{i}", [x, .194, .004], .015, .012, pearl, round=.3)]
    return mk(R, "trumpet", [P("brass", body+bell+mp+valves)], mount="held")

def drum_kit():
    red, head, ch, dk, gold = "#d8343c", "#f7f4ea", "#c3ccd4", "#3a3f46", "#f2c14e"
    shell, skin, metal, cym = [], [], [], []
    def drum(n, at, r, h, rot=(0, 0, 0)):
        shell.append(grp(n, [cyl("s", [0, 0, 0], r, h, red)], at=at, rotate=list(rot)))
        skin.append(grp(n, [cyl("h", [0, sy*h/2, 0], r*.92, .025, head) for sy in (1, -1)], at=at, rotate=list(rot)))
        metal.append(grp(n, [ring(f"hoop{i}", sy*h/2-.015, sy*h/2+.012, r+.012, r*.9, ch) for i, sy in enumerate((1, -1))], at=at, rotate=list(rot)))
    drum("bass", [0, .31, 0], .29, .36, (90, 0, 0))
    for s in (-1, 1):
        drum(f"tom{s}", [s*.17, .76, .02], .13, .17, (20, 0, -s*8))
        metal.append(rod(f"tomarm{s}", [0, .57, -.05], [s*.17, .74, .0], .016, ch))
        metal.append(rod(f"spur{s}", [s*.24, .18, .12], [s*.40, .012, .24], .018, ch))
    drum("snare", [-.47, .55, .10], .16, .13); drum("floor", [.50, .36, .08], .19, .34)
    def stand(n, x, z, top):
        metal.append(grp(n, [rod("pole", [0, .10, 0], [0, top, 0], .016, ch), *[rod(f"leg{i}", [0, .14, 0], [.15*math.cos(i*math.tau/3+.5), .012, .15*math.sin(i*math.tau/3+.5)], .014, dk) for i in range(3)]], at=[x, 0, z]))
    stand("snare_stand", -.47, .10, .50)
    for i, (x, z) in enumerate(((.35, .12), (.63, .02))): metal.append(rod(f"floorleg{i}", [x, .30, z], [x, .012, z+.04], .016, ch))
    for n, x, y, z, r, tilt in (("crash", -.62, 1.15, -.12, .22, -10), ("ride", .66, 1.02, -.12, .24, 12), ("hat", -.74, .80, .18, .17, 0)):
        stand(n+"_stand", x, z, y)
        cym.append(grp(n, [lathe("disc", [0, 0, 0], [[r, -.012], [r*.97, 0], [r*.25, .016], [r*.1, .045]], gold)], at=[x, y, z], rotate=[0, 0, tilt]))
    cym.append(lathe("hat_low", [-.74, .755, .18], [[.05, -.025], [.165, -.002], [.17, .012]], "#d9a93c"))
    for a, b in (((-.47, .14, .10), (-.14, .25, .05)), ((.50, .25, .08), (.20, .25, .05)), ((-.62, .2, -.12), (-.47, .2, .10)), ((-.74, .3, .18), (-.47, .3, .10)), ((.66, .3, -.12), (.50, .3, .08))):
        metal.append(rod(f"brace{len(metal)}", a, b, .012, dk))
    return mk(R, "drum_kit", [P("lumber", shell), P("plastic", skin, "skin"), P("steel", metal), P("brass", cym)])

def microphone():
    dk, g, mesh = "#2b2f36", "#b9c3cb", "#d3dae0"
    st = [lathe("base", [0, .03, 0], [[.17, -.03], [.165, -.008], [.05, .025], [.03, .03]], dk), cyl("pole", [0, .65, 0], .017, 1.2, g), cyl("collar", [0, .80, 0], .03, .07, dk, round=.2),
          rod("joint", [0, 1.24, 0], [0, 1.30, .03], .03, dk)]
    d = [0, .60, .80]; at = lambda t: [0, 1.30+d[1]*t, .03+d[2]*t]
    grip = [rod("grip", at(-.07), at(.12), .036, dk), rod("switch", [0, at(.03)[1]+.028, at(.03)[2]-.022], [0, at(.07)[1]+.028, at(.07)[2]-.022], .012, "#e8453c"), rod("band", at(.11), at(.14), .046, g)]
    cx = at(.19)
    head = [grp("ball", [ball("m", [0, 0, 0], .15, mesh),
                         *[grp(f"g{i}", [ring("r", y-.004, y+.004, .09, math.sqrt(max(.075**2-y*y, 0))-.006, "#77818b")], mode="sub") for i, y in enumerate((-.045, -.022, .022, .045))],
                         ring("eq", -.008, .008, .079, .06, dk)], at=cx, rotate=[53, 0, 0])]
    return mk(R, "microphone", [P("cast_iron", st), P("plastic", grip), P("steel", head)])

def headphones():
    c, pad, dk = "#2f8fe0", "#2b2f36", "#9aa5ae"
    band = [arc("band", [0, .105, 0], .103, .082, .032, c, clip=(-.2, .2, -.005, .2), round=.3), arc("cushion", [0, .105, 0], .084, .072, .024, pad, clip=(-.055, .055, 0, .2), round=.4),
            box("yoke", [.092, .09, 0], [.016, .055, .018], dk, mirror="x")]
    cups = [grp("cup", [cyl("shell", [.098, .048, 0], .048, .034, c, axis="x", round=.35), cyl("cap", [.117, .048, 0], .027, .01, "#e8eef4", axis="x", round=.3)], mirror="x")]
    pads = [cyl("pad", [.07, .048, 0], .046, .028, pad, axis="x", round=.5, mirror="x")]
    return mk(R, "headphones", [P("plastic", band+cups), P("leather", pads)], mount="surface")

def sunglasses():
    c, glass = "#e8453c", "#22364e"
    frame = [grp("rim", [slab("o", [0, 0, 0], .064, .048, .008, .019, c), slab("i", [0, 0, 0], .051, .035, .03, .014, c, mode="sub")], at=[.037, .024, 0], mirror="x"),
             arc("bridge", [0, .028, 0], .014, .009, .007, c, clip=(-.02, .02, 0, .02)),
             grp("temple", [span("arm", .064, .072, .032, .041, -.125, .002, c, round=.3), rod("ear", [.068, .0365, -.12], [.068, .012, -.148], .0042, c, round=.6)], mirror="x")]
    lens = [grp("lens", [slab("g", [0, 0, 0], .054, .038, .004, .015, glass), box("shine", [-.01, .006, .0022], [.004, .02, .001], "#9fc4ee", rotate=[0, 0, -40])], at=[.037, .024, 0], mirror="x")]
    return mk(R, "sunglasses", [P("plastic", frame), P("clear_glass", lens)], mount="surface")

def scarf():
    c, s, y = "#d8343c", "#f8f4e8", "#3f8fd6"
    q = [grp("loop", [ring("o", -.045, .045, .15, .075, c, round=.35)], at=[0, .53, -.02], rotate=[14, 0, 0]), ball("knot", [0, .50, .105], [.15, .11, .09], c)]
    def tail_(n, x, z, y0, a):
        L_ = .50-y0
        kids = [span("cloth", -.06, .06, 0, L_, -.02, .02, c, round=.2),
                *[span(f"st{i}", -.062, .062, v, v+.028, -.023, .023, col, round=.2) for i, (v, col) in enumerate(((.045, s), (.095, y), (.145, s)))],
                *[span(f"fr{i}", v-.008, v+.008, -.055, .012, -.008, .008, s, round=.5) for i, v in enumerate((-.042, -.014, .014, .042))]]
        return grp(n, kids, at=[x, y0, z], rotate=[0, 0, a])
    q += [tail_("front", -.055, .12, .062, -7), tail_("back", .075, .09, .14, 9)]
    return mk(R, "scarf", [P("wool", q)], mount="surface")

def sock():
    c, s, h = "#3fae5a", "#f8f4e8", "#ffd23c"
    q = [cyl("leg", [0, .19, -.02], .048, .20, c, round=.15), ball("ankle", [0, .09, -.02], [.10, .11, .11], c),
         rod("foot", [0, .05, -.02], [0, .045, .12], .045, c, round=.6), ball("toe", [0, .045, .12], [.094, .09, .10], h), ball("heel", [0, .058, -.045], [.096, .096, .08], h),
         ring("cuff", .26, .31, .051, .034, s), *[ring(f"st{i}", y, y+.022, .0495, .03, s) for i, y in enumerate((.17, .215))],
         cyl("mouth", [0, .31, -.02], .036, .08, "#27703a", mode="sub")]
    q[5]["at"] = q[6]["at"] = q[7]["at"] = [0, 0, -.02]
    return mk(R, "sock", [P("cotton", q)], mount="surface")

def glove():
    c, d, s = "#8a4fd0", "#ffd23c", "#f8f4e8"
    q = [slab("palm", [0, .115, 0], .105, .11, .042, .03, c), span("wrist", -.043, .043, .02, .08, -.022, .022, c, round=.3),
         span("cuff", -.048, .048, 0, .055, -.026, .026, d, round=.25), *[span(f"rib{i}", x-.003, x+.003, -.01, .056, .022, .03, "#c9a11f", mode="sub") for i, x in enumerate((-.024, 0, .024))],
         span("stripe", -.055, .055, .105, .12, -.023, .023, s)]
    for i, (x, h, a) in enumerate(((-.039, .222, -.006), (-.013, .25, -.002), (.013, .242, .002), (.039, .212, .007))):
        q.append(rod(f"finger{i}", [x, .14, 0], [x+a, h, 0], .0128, c, round=.9))
    q.append(rod("thumb", [.035, .085, 0], [.09, .155, .008], .0165, c, round=.9))
    return mk(R, "glove", [P("wool", q)], mount="surface")

def wool_hat():
    c, s, w = "#2f8fe0", "#e8453c", "#fbf8f0"
    dome = [lathe("dome", [0, .10, 0], [[.115, -.07], [.112, -.01], [.095, .045], [.06, .085], [0, .105]], c),
            grp("stripe", [ring("s", .095, .12, .125, .09, s), lathe("keep", [0, .103, 0], [[.1175, -.07], [.1145, -.01], [.0975, .045], [.0625, .085], [.002, .107]], s, mode="intersect")])]
    cuff = [ring("cuff", 0, .062, .128, .10, s, round=.3), grp("ribs", [box("r", [0, .03, .128], [.009, .08, .012], "#a92f2a")], mode="sub", repeat=rad(26, 0))]
    pom = [ball("pom", [0, .232, 0], .09, w), *[ball(f"tuft{i}", [.033*math.cos(i*2.4)*math.sin(.5+i*.3), .232+.035*math.cos(.5+i*.3), .033*math.sin(i*2.4)*math.sin(.5+i*.3)], .036, w) for i in range(9)]]
    return mk(R, "wool_hat", [P("wool", dome+cuff+pom)], mount="surface")

def top_hat():
    c, red = "#2b2d38", "#d8343c"
    h = [lathe("brim", [0, .012, 0], [[.145, -.012], [.152, .004], [.146, .012]], c), lathe("crown", [0, .12, 0], [[.095, -.115], [.088, -.04], [.098, .10], [.094, .11]], c)]
    band = [ring("band", .02, .062, .100, .08, red)]
    return mk(R, "top_hat", [P("felt", h), P("silk", band)], mount="surface")

def umbrella():
    red, yel, w, dk = "#e8363c", "#ffd23c", "#c9d2da", "#3a3f46"
    outer = [[.50, -.13], [.45, -.04], [.33, .05], [.18, .11], [.02, .135]]
    inner = [[.485, -.17], [.435, -.06], [.315, .03], [.17, .088], [.01, .112]]
    def canopy(n, col, g, extra=()):
        return grp(n, [lathe("o", [0, .80, 0], [[r+g, y+g] for r, y in outer], col), lathe("i", [0, .80, 0], inner, col, mode="sub"), *extra])
    wedges = [grp(f"wedge{i}", [canopy("c", red, .006, [grp(f"half{j}", [box("h", [0, .80, .6], [1.4, 1, 1.2], red)], rotate=[0, a, 0], mode="intersect") for j, a in enumerate((-67.5, 67.5))])], rotate=[0, i*90, 0]) for i in range(4)]
    cloth = [canopy("yellow", yel, 0), *wedges]
    # tips of the ribs
    tips = [ball(f"tip{i}", [.49*math.sin(i*math.pi/4+math.pi/8), .672, .49*math.cos(i*math.pi/4+math.pi/8)], .034, w) for i in range(8)]
    pole = [cyl("pole", [0, .50, 0], .016, .86, w), cyl("finial", [0, .955, 0], .022, .06, dk, round=.5),
            *[rod(f"strut{i}", [0, .68, 0], [.30*math.sin(i*math.pi/2), .84, .30*math.cos(i*math.pi/2)], .011, w) for i in range(4)]]
    base = [lathe("base", [0, .045, 0], [[.19, -.045], [.18, -.015], [.06, .02], [.035, .045]], dk), cyl("socket", [0, .11, 0], .03, .08, dk, round=.2)]
    return mk(R, "umbrella", [P("cloth", cloth), P("steel", pole+tips), P("plastic", base)])

def backpack():
    c, d, a, dk = "#2f74d0", "#1f4f96", "#ffb52e", "#2b3038"
    body = [span("body", -.15, .15, 0, .38, -.085, .075, c, round=.45), span("floor", -.14, .14, 0, .1, -.08, .07, c, round=.2),
            span("zip", -.16, .16, .292, .302, .02, .12, dk, mode="sub"),
            span("pocket", -.11, .11, .035, .20, .05, .12, a, round=.35), span("pzip", -.085, .085, .155, .167, .112, .128, dk, round=.5), rod("pull", [.06, .162, .125], [.068, .13, .13], .008, "#d3d9de"),
            *[span(f"side{i}", x-.022, x+.022, .03, .17, -.06, .045, d, round=.4) for i, x in enumerate((-.15, .15))]]
    straps = [arc("loop", [0, .37, -.02], .055, .033, .024, dk, clip=(-.1, .1, -.01, .1)),
              grp("strap", [span("s", .06, .105, .08, .34, -.125, -.095, d, round=.3), span("top", .06, .105, .31, .345, -.11, -.06, d), span("bot", .06, .105, .065, .10, -.11, -.05, d)], mirror="x")]
    return mk(R, "backpack", [P("canvas", body), P("canvas", straps, "straps")], mount="surface")

def handbag():
    c, d, gold = "#e0528c", "#b02f66", "#f4c54a"
    body = [grp("bag", [span("b", -.17, .17, 0, .21, -.07, .07, c, round=.3),
                        *[grp(f"cut{s}", [box("k", [s*.1, 0, 0], [.2, .7, .3], c)], at=[s*.165, .03, 0], rotate=[0, 0, s*12], mode="sub") for s in (-1, 1)]]),
            span("flap", -.128, .128, .125, .215, -.072, .074, d, round=.25)]
    handle = [arc("handle", [0, .205, 0], .095, .068, .024, d, clip=(-.2, .2, 0, .2), round=.3)]
    m = [disc("clasp", 0, .14, .022, .068, .084, gold, round=.3), *[disc(f"eye{s}", s*.082, .213, .019, -.018, .018, gold) for s in (-1, 1)]]
    return mk(R, "handbag", [P("leather", body), P("leather", handle, "handle"), P("brass", m)], mount="surface")

def ring_():
    gold, ruby, lit = "#f7c843", "#e0203e", "#ff6078"
    band = [arc("band", [0, .10, 0], .10, .072, .045, gold, round=.45), cyl("seat", [0, .204, 0], .036, .022, gold),
            *[rod(f"prong{i}", [x*.028, .205, z*.028], [x*.05, .245, z*.05], .009, gold, round=.8) for i, (x, z) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1)))]]
    gem = [lathe("pav", [0, .23, 0], [[.02, -.02], [.055, .016]], ruby), lathe("crown", [0, .258, 0], [[.055, -.012], [.03, .014]], lit)]
    gem = [grp("gem", gem)]
    about, tg, ls = mk(R, "ring", [P("gold", band), P("ruby", gem)], mount="surface")
    tg["scale"] = 15
    return about, tg, ls

def roller_skate():
    c, w, pink, dk, g = "#f6f3ee", "#fbfbf8", "#ff5fa2", "#3a3f46", "#c3ccd4"
    boot = [span("shaft", -.047, .047, .10, .25, -.12, -.015, c, round=.4), span("foot", -.048, .048, .085, .155, -.12, .12, c, round=.55), ball("toe", [0, .115, .095], [.097, .072, .09], c),
            cyl("mouth", [0, .25, -.067], .032, .07, "#8a8580", mode="sub")]
    trim = [grp("collar", [cyl("o", [0, .24, 0], .056, .03, pink, round=.2), cyl("i", [0, .25, 0], .032, .08, pink, mode="sub")]), span("heel", -.051, .051, .09, .15, -.124, -.09, pink, round=.4), ball("cap", [0, .108, .112], [.092, .056, .065], pink),
            span("sole", -.045, .045, .072, .092, -.122, .128, pink, round=.2),
            *[rod(f"lace{i}", [-.026, y, z], [.026, y, z], .0065, dk) for i, (y, z) in enumerate(((.20, -.012), (.172, -.01), (.155, .025), (.151, .06)))],
            rod("stop", [0, .06, .13], [0, .02, .155], .018, pink)]
    trim[0]["at"] = [0, 0, -.067]
    plate = [span("plate", -.025, .025, .055, .075, -.11, .12, g), span("stopmount", -.015, .015, .045, .08, .10, .14, g), *[rod(f"axle{i}", [-.05, .036, z], [.05, .036, z], .007, g) for i, z in enumerate((-.078, .078))],
             *[span(f"truck{i}", -.018, .018, .032, .065, z-.012, z+.012, g) for i, z in enumerate((-.078, .078))]]
    def wheels(z): return [grp("w", [cyl("tyre", [0, 0, 0], .036, .032, "#ffb52e", axis="x", round=.3), cyl("hub", [.014, 0, 0], .015, .012, w, axis="x")], at=[.047, .036, z], mirror="x")]
    return mk(R, "roller_skate", [P("leather", boot), P("rubber", trim), P("steel", plate), P("plastic", wheels(.078), "front"), P("plastic", wheels(-.078), "back")],
              parts={"front_wheels": part(["Plastic_front"], "spin", [0, .036, .078], [1, 0, 0]), "back_wheels": part(["Plastic_back"], "spin", [0, .036, -.078], [1, 0, 0])})

TYPES = {t: globals()["ring_" if t == "ring" else t] for t in R}
if __name__ == "__main__": kit(R, TYPES)
