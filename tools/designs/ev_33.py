"""Home, clothes, toys, tools, music and food. python tools/designs/ev_33.py [id ...] [cNN]. Also writes each type.json.
Every model is designed in any convenient unit; ev_32.emit grounds, centres and scales it."""
import math, random
from ev_32 import *
from ev_20 import lat, pol
from ev_24 import arc
from ev_11 import slab
from ev_30 import star_, hanger

STEEL, BRASS, DKBR, BLK, SKIN = "#c9d2da", "#e8b93c", "#b8861c", "#23262c", "#f4c39a"
HOME, BED, KIT = ("home",), ("home", "bedroom"), ("kitchen",)
def A_(aka, about, layers, **o): return (aka, about, layers, o)
def tube(n, pts, r, c, **k): return [rod(f"{n}{i}", a, b, r, c, round=1, **k) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
def tor(n, at, R_, r, c, axis="y", a0=0, a1=360, m=24):
    """Ring (or arc) of round rod."""
    out = []
    for i in range(m+1):
        a = math.radians(a0+(a1-a0)*i/m); u, v = R_*math.cos(a), R_*math.sin(a)
        out.append({"y": [u, 0, v], "z": [u, v, 0], "x": [0, v, u]}[axis])
    return grp(n, tube("s", out, r, c), at=list(at))
def heap(n, m, R_, y0, h, make_):
    """m pieces scattered on a low mound; make_(i, at, rnd) -> shape."""
    rnd = random.Random(7); out = []
    for i in range(m):
        a, q = i*137.5, math.sqrt((i+.4)/m); out.append(make_(i, pol(R_*q, a, y0+h*(1-q*q)), rnd))
    return out
def on_hanger(y, drop, layers):
    hw, hm = hanger(y, drop)
    return layers+[("Wood", "wood", hw), ("Steel", "steel", hm)]
def garment(c, w=.21, top=.56, sleeve=.34, arm=True, z=.045):
    out = [span("torso", -w, w, 0, top, -z, z, c, round=.2)]
    if arm: out += [rod(f"arm{s}", [s*(w-.04), top-.08, 0], [s*(w+.13), top-.08-sleeve, 0], .065, c, round=.2) for s in (-1, 1)]
    return out

# ---------------------------------------------------------------- home
def diaper(t, d):
    w, b, k = "#f8f8fb", "#7fc4f0", "#c9d6e4"
    body = [span("pad", -.30, .30, 0, .50, -.06, .06, w, round=.25), *[cyl(f"leg{s}", [s*.34, .03, 0], .24, .5, k, axis="z", mode="sub") for s in (-1, 1)],
            cyl("dip", [0, .73, 0], .26, .5, k, axis="z", mode="sub")]
    band = [span("waist", -.305, .305, .34, .43, .035, .075, b, round=.2), span("back", -.305, .305, .40, .50, -.075, -.035, b, round=.2),
            grp("tab", [span("t", .17, .31, .27, .37, .04, .085, "#2f86d0", round=.2)], mirror="x"), cyl("dot", [0, .22, .065], .06, .03, YEL, axis="z"),
            grp("frill", [ball("f", [.10, .10, .055], [.03, .17, .04], b, rotate=[0, 0, -35])], mirror="x")]
    return A_(["nappy", "nappies"], "Clean white baby diaper with a blue waistband, two sticky tabs, round leg openings and a yellow dot.", [("Cotton", "cotton", body), ("Plastic", "plastic", band)], setting=BED, mount="surface")
def razor(t, d):
    h = [rod("grip", [0, .05, .45], [0, .06, -.2], .05, BLUE, round=.5), rod("neck", [0, .06, -.2], [0, .15, -.40], .035, STEEL), *[box(f"g{i}", [0, .10, .34-i*.09], [.14, .03, .035], "#1d5f9c", mode="sub") for i in range(5)]]
    head = [box("head", [0, .17, -.45], [.46, .09, .16], STEEL, rotate=[25, 0, 0], round=.2), *[box(f"bl{i}", [0, .21-i*.018, -.47+i*.045], [.40, .014, .022], "#55606c", rotate=[25, 0, 0]) for i in range(3)], box("strip", [0, .15, -.385], [.40, .04, .03], GRN, rotate=[25, 0, 0])]
    return A_(["shaver", "safety razor"], "Safety razor with a ridged blue handle and a wide silver head.", [("Plastic", "plastic", h), ("Steel", "steel", head)], setting=("home", "bath"), mount="surface")
def lipstick(t, d):
    case = [cyl("base", [0, .22, 0], .17, .44, BLK, round=.08), cyl("band", [0, .46, 0], .178, .06, BRASS), cyl("tube", [0, .60, 0], .14, .30, BRASS)]
    stick = [cyl("stick", [0, .90, 0], .115, .34, "#e01e4a"), box("slant", [0, 1.20, 0], [.6, .3, .6], "#f0486c", mode="sub", rotate=[0, 0, 28])]
    cap = [ring("cap", 0, .52, .18, .145, BLK, at=(.46, 0, 0)), cyl("top", [.46, .50, 0], .178, .05, BLK), ring("capband", .02, .08, .186, .17, BRASS, at=(.46, 0, 0))]
    base = [span("foot", -.05, .46, 0, .03, -.05, .05, BLK)]
    return A_(["lip stick", "lip color"], "Open red lipstick in a black and gold tube, its cap standing beside it.", [("Plastic", "plastic", case+base), ("Wax", "wax", stick), ("Plastic_cap", "plastic", cap)],
              setting=BED, mount="surface", parts={"cap": part(["Plastic_cap"], "loose")})
def wig(t, d):
    hair = "#e8902a"
    stand = [cyl("foot", [0, .03, 0], .24, .06, "#8a5a32", round=.2), cyl("pole", [0, .25, 0], .035, .44, "#8a5a32")]
    head = [ball("head", [0, .66, 0], [.34, .44, .36], "#e9dccb"), cyl("neck", [0, .45, 0], .07, .14, "#e9dccb")]
    cap = [ball("cap", [0, .73, -.03], [.46, .42, .46], hair), box("face", [0, .58, .24], [.32, .40, .24], hair, mode="sub", round=.4),
           *[ball(f"curl{i}{s}", [s*(.20+.012*(i % 2)), .70-.10*i, .02-.02*i], .17, hair) for i in range(4) for s in (-1, 1)],
           *[ball(f"back{i}{j}", [x, .66-.11*i, -.19+.02*abs(x)], .18, hair) for i in range(4) for j, x in enumerate((-.11, .02, .13))],
           *[ball(f"fr{i}", [-.14+.07*i, .875-.004*i*i, .165], [.11, .08, .1], "#f4a640") for i in range(5)]]
    return A_(["hair piece", "fake hair"], "Curly ginger wig on a wooden head stand.", [("Wood", "wood", stand), ("Plaster", "plaster", head), ("Hair", "hair", cap)], setting=("theatre", "home"), mount="surface")
def tuxedo(t, d):
    k, w = "#2a2d36", "#fbfbfb"
    body = garment(k)+[box("vee", [0, .52, .06], [.19, .19, .07], k, rotate=[0, 0, 45], mode="sub"), span("vee2", -.0, .0, .5, .5, 0, 0, k)][:1]
    shirt = [tri("shirt", .26, .24, .05, w, at=(0, .57, .030), rotate=[0, 0, 180]), *[cyl(f"stud{i}", [0, .46-i*.05, .058], .012, .014, BLK, axis="z") for i in range(3)]]
    lapel = [rod("lap", [.125, .56, .05], [.012, .30, .05], .030, "#4a4f5e", mirror="x"), ball("flower", [.15, .42, .055], .055, RED), *[cyl(f"btn{i}", [0, .22-i*.09, .048], .022, .02, STEEL, axis="z") for i in range(2)]]
    tie = [tri("bow", .055, .095, .03, BLK, at=(.0, .515, .072), rotate=[0, 0, 90]), tri("bow2", .055, .095, .03, BLK, at=(0, .515, .072), rotate=[0, 0, -90]), ball("knot", [0, .515, .072], .035, RED)]
    tie = [tri("bl", .08, .085, .03, RED, at=(-.085, .525, .072), rotate=[0, 0, -90]), tri("br", .08, .085, .03, RED, at=(.085, .525, .072), rotate=[0, 0, 90]), ball("knot", [0, .525, .072], .04, RED)]
    return A_(["tux", "dinner suit"], "Black tuxedo jacket on a hanger with a white shirt front, satin lapels, a red bow tie and a red flower.",
              on_hanger(.63, .075, [("Wool", "wool", body), ("Cotton", "cotton", shirt), ("Silk", "silk", lapel+tie)]), mount="wall", setting=BED)
def apron(t, d):
    c = "#e8453c"
    body = [span("bib", -.13, .13, .42, .72, -.02, .02, c, round=.2), span("skirt", -.27, .27, 0, .44, -.02, .02, c, round=.2), *[cyl(f"cv{s}", [s*.29, .52, 0], .13, .2, c, axis="z", mode="sub") for s in (-1, 1)]]
    body += [tor("neck", (0, .72, 0), .115, .014, c, axis="z", a0=0, a1=180, m=12), rod("tie", [.15, .43, 0], [.38, .36, 0], .015, c, mirror="x")]
    trim = [span("pocket", -.14, .14, .13, .28, .0, .032, "#fff3da", round=.2), span("pline", -.006, .006, .13, .28, .02, .037, c), span("belt", -.20, .20, .41, .46, -.027, .027, "#fff3da"),
            *[cyl(f"dot{i}", [x, y, .02], .022, .012, "#ffffff", axis="z") for i, (x, y) in enumerate(((-.07, .62), (.05, .55), (.07, .66), (-.04, .50), (-.2, .07), (.0, .06), (.19, .09), (.21, .33), (-.21, .34)))]]
    return A_(["pinafore", "cooking apron"], "Red kitchen apron with white dots, a neck loop, waist ties and a big front pocket.", [("Cotton", "cotton", body+trim)], mount="wall", setting=KIT)
def vest(t, d):
    c = "#2f8a5a"
    body = [span("torso", -.21, .21, 0, .56, -.05, .05, c, round=.2), box("vee", [0, .60, 0], [.21, .21, .3], "#1f5f3e", rotate=[0, 0, 45], mode="sub"),
            *[cyl(f"arm{s}", [s*.235, .50, 0], .11, .3, "#1f5f3e", axis="z", mode="sub") for s in (-1, 1)], box("point", [0, -.012, 0], [.09, .09, .3], c, rotate=[0, 0, 45], mode="sub"), span("gap", -.006, .006, .0, .46, .02, .2, "#14402a", mode="sub")]
    trim = [*[cyl(f"btn{i}", [.035, .38-i*.09, .05], .024, .024, BRASS, axis="z", round=.3) for i in range(4)], grp("pk", [span("p", .07, .165, .16, .185, .03, .058, "#1f5f3e")], mirror="x")]
    return A_(["waistcoat", "gilet"], "Green buttoned waistcoat on a hanger, with a V neck and two little pockets.", on_hanger(.60, .06, [("Wool", "wool", body), ("Brass", "brass", trim)]), mount="wall", setting=BED)
def pajamas(t, d):
    c, s = "#6fb4e8", "#f6fbff"
    top = garment(c, w=.19, top=.50, sleeve=.30)+[box("vee", [0, .52, .05], [.10, .10, .09], c, rotate=[0, 0, 45], mode="sub")]
    pants = [span("seat", -.17, .17, -.14, .01, -.04, .04, c, round=.2), grp("legs", [span("leg", .015, .17, -.55, -.10, -.04, .04, c, round=.15)], mirror="x")]
    trim = [rod("lapel", [.09, .50, .045], [.008, .39, .045], .02, s, mirror="x"), *[cyl(f"b{i}", [0, .32-i*.11, .046], .022, .022, YEL, axis="z") for i in range(3)],
            grp("st", [box("p", [0, 0, 0], [.024, .46, .094], s)], at=[0, .25, 0], repeat=lin(4, 1, 1, .11, 0, 0)), grp("lst", [box("p", [0, 0, 0], [.022, .37, .085], s)], at=[0, -.33, 0], repeat=lin(4, 1, 1, .09, 0, 0)),
            grp("cuff", [span("c", .014, .172, -.57, -.51, -.045, .045, "#2f6fb0")], mirror="x")]
    trim[-4:-3] = trim[-4:-3]
    return A_(["pyjamas", "pjs", "nightclothes"], "Blue striped pajamas on a hanger: buttoned top and matching trousers.", on_hanger(.57, .07, [("Cotton", "cotton", top+pants+trim)]), mount="wall", setting=BED)
def raincoat(t, d):
    y, dk = "#ffd21c", "#d8a400"
    body = [lathe("coat", [0, .30, 0], [[.24, -.30], [.18, .28]], y), box("flat", [0, .3, .20], [.6, .8, .2], y, mode="sub"), box("flatb", [0, .3, -.20], [.6, .8, .2], y, mode="sub"),
            *[rod(f"arm{s}", [s*.14, .52, 0], [s*.33, .18, 0], .068, y, round=.2) for s in (-1, 1)], ball("hood", [0, .63, -.04], [.27, .24, .13], y), ball("hoodin", [0, .63, .03], [.18, .16, .11], dk, mode="sub")]
    trim = [span("placket", -.022, .022, 0, .52, .08, .112, dk), *[cyl(f"t{i}", [0, .40-i*.12, .115], .03, .022, "#2a4a8a", axis="z") for i in range(3)], grp("pk", [box("flap", [.12, .17, .105], [.11, .035, .03], dk)], mirror="x"),
            *[rod(f"cuff{s}", [s*.31, .215, 0], [s*.345, .153, 0], .072, dk) for s in (-1, 1)]]
    return A_(["rain coat", "mackintosh", "waterproof"], "Bright yellow raincoat on a hanger with a hood, toggle buttons and pocket flaps.", on_hanger(.73, .10, [("Plastic", "plastic", body+trim)]), mount="wall", setting=HOME)
def overalls(t, d):
    c, s = "#3a6fb8", "#f0a830"
    body = [span("seat", -.19, .19, .42, .62, -.05, .05, c, round=.2), grp("legs", [span("leg", .02, .19, 0, .46, -.048, .048, c, round=.12)], mirror="x"), span("bib", -.12, .12, .60, .82, -.035, .035, c, round=.2),
            grp("strap", [rod("s", [.09, .80, 0], [.14, 1.0, 0], .026, c)], mirror="x"), rod("yoke", [-.14, .99, 0], [.14, .99, 0], .016, c)]
    trim = [span("pocket", -.07, .07, .64, .75, .02, .05, "#2a5590", round=.2), grp("btn", [cyl("b", [.09, .80, .04], .028, .025, BRASS, axis="z")], mirror="x"), span("belt", -.195, .195, .57, .615, -.056, .056, "#2a5590"),
            grp("cuff", [span("c", .016, .194, .02, .08, -.053, .053, "#7fa8dc")], mirror="x"), span("stitch", -.005, .005, .42, .57, .03, .056, s), grp("hp", [rod("h", [.07, .55, .05], [.18, .49, .05], .008, s)], mirror="x")]
    return A_(["dungarees", "overall"], "Blue denim overalls with shoulder straps, brass buttons, a chest pocket and turned-up legs.", [("Cotton", "cotton", body+trim[:1]+trim[2:]), ("Brass", "brass", trim[1:2])], mount="wall", setting=("farm", "workshop"))
def bib(t, d):
    c = "#ffffff"
    body = [cyl("body", [0, .32, 0], .30, .05, c, axis="z"), cyl("neck", [0, .60, 0], .11, .3, c, axis="z", mode="sub"), tor("loop", (0, .60, 0), .118, .018, c, axis="z", a0=0, a1=360, m=28)]
    trim = [tor("edge", (0, .32, 0), .29, .030, BLUE, axis="z", a0=130, a1=410, m=28), cyl("duck", [0, .24, .025], .10, .03, YEL, axis="z"), cyl("head", [.07, .35, .025], .06, .036, YEL, axis="z"), box("beak", [.145, .34, .03], [.06, .03, .03], ORG), cyl("eye", [.085, .365, .045], .013, .012, BLK, axis="z")]
    return A_(["baby bib"], "White baby bib with a blue edge, a neck loop and a yellow duckling on the front.", [("Cotton", "cotton", body+trim)], mount="surface", setting=KIT)
def pacifier(t, d):
    shield = [ball("shield", [0, .30, 0], [.70, .46, .10], "#4fb8e8"), *[cyl(f"h{s}", [s*.22, .30, 0], .065, .3, "#2f8ac0", axis="z", mode="sub") for s in (-1, 1)], cyl("boss", [0, .30, .07], .13, .07, YEL, axis="z", round=.3), tor("ring", (0, .24, .14), .16, .038, YEL, axis="z")]
    teat = [rod("stem", [0, .30, -.03], [0, .30, -.22], .065, "#f4b860"), ball("tip", [0, .30, -.28], [.20, .18, .22], "#f4b860")]
    base = []
    return A_(["dummy", "soother"], "Blue baby pacifier with a yellow ring handle and a soft amber teat.", [("Plastic", "plastic", shield), ("Rubber", "rubber", teat)], mount="surface", setting=BED)
def tissue_box(t, d):
    c = "#62c0b4"
    box_ = [span("box", -.30, .30, 0, .26, -.18, .18, c, round=.15), cyl("slot", [0, .26, 0], .11, .09, "#2f6f68", mode="sub"), *[ball(f"d{i}", [x, y, .178], [.075, .075, .02], "#fff6d8") for i, (x, y) in enumerate(((-.2, .08), (0, .15), (.2, .09), (-.1, .2), (.12, .2), (-.06, .06), (.22, .19), (-.22, .18)))],
            *[ball(f"e{i}", [.298, y, z], [.02, .075, .075], "#fff6d8") for i, (y, z) in enumerate(((.09, -.08), (.17, .07)))]]
    tissue = [rod("root", [0, .18, 0], [0, .30, 0], .06, "#ffffff"), ball("a", [-.045, .34, 0], [.11, .19, .05], "#ffffff", rotate=[0, 0, 28]), ball("b", [.04, .36, .01], [.10, .22, .05], "#fbfdff", rotate=[0, 0, -22]), ball("c", [0, .33, -.03], [.14, .15, .045], "#f4f8fb", rotate=[-20, 0, 0])]
    return A_(["tissues", "box of tissues"], "Teal box of tissues with pale dots and one white tissue pulled up.", [("Cardboard", "cardboard", box_), ("Paper", "paper", tissue)], mount="surface", setting=HOME)
def fish_(n, at, c, s=1, face=1):
    return grp(n, [ball("b", [0, 0, 0], [.16*s, .10*s, .06*s], c), tri("t", .10*s, .09*s, .03, c, at=(-face*.145*s, 0, 0), rotate=[0, 0, -90*face]), ball("e", [face*.045*s, .015*s, .028*s], .022*s, BLK)], at=list(at))
def aquarium(t, d):
    base = [span("base", -.52, .52, 0, .09, -.28, .28, BLK, round=.15), grp("post", [span("p", .475, .52, .08, .68, .235, .28, BLK)], mirror="x"), grp("postb", [span("p", .475, .52, .08, .68, -.28, -.235, BLK)], mirror="x"),
            span("rim", -.52, .52, .66, .71, -.28, .28, BLK), span("rimin", -.47, .47, .6, .8, -.23, .23, BLK, mode="sub")]
    water = [span("water", -.49, .49, .08, .62, -.25, .25, "#8fd4f4")]
    life = [span("gravel", -.495, .495, .085, .15, -.256, .256, "#d8b878")]
    weed = [*[rod(f"w{i}", [x, .12, .258], [x+dx, .12+h, .258], .022, GRN) for i, (x, dx, h) in enumerate(((-.36, -.04, .30), (-.33, .05, .36), (.34, .04, .24), (.38, -.03, .33)))]]
    fishes = [fish_("f1", (-.10, .42, .262), ORG, 1.5), fish_("f2", (.20, .29, .262), YEL, 1.2, -1), fish_("f3", (.18, .50, .262), RED, 1.0)]
    rock = [ball("rock", [.05, .13, .24], [.2, .09, .06], "#8d8a84")]
    return A_(["fish tank", "fishtank"], "Glass aquarium on a black stand frame with water, gravel, green weed and three bright fish.",
              [("Plastic", "plastic", base), ("Clear_glass", "clear_glass", water), ("Gravel", "gravel", life), ("Seaweed", "seaweed", weed), ("Fish", "fish", fishes), ("Stone", "stone", rock)], mount="surface", setting=HOME)
def birdcage(t, d):
    g = "#e0b43c"
    cage = [cyl("tray", [0, .05, 0], .34, .10, "#c8932a", round=.15), tor("r1", (0, .40, 0), .31, .020, g, m=16), tor("r2", (0, .72, 0), .31, .024, g, m=16)]
    for i in range(16):
        a = i*22.5; p = pol(.31, a, .08); q = pol(.31, a, .72); cage.append(rod(f"bar{i}", p, q, .016, g))
    for i in range(8):
        cage.append(grp(f"dome{i}", [tor("a", (0, 0, 0), .31, .016, g, axis="z", a0=0, a1=90, m=6)], at=[0, .72, 0], rotate=[0, i*45, 0]))
    cage += [cyl("knob", [0, 1.04, 0], .05, .06, g), tor("hang", (0, 1.11, 0), .055, .016, g, axis="z", m=10)]
    perch = [rod("perch", [-.31, .40, 0], [.31, .40, 0], .022, "#9a6a3a")]
    bird_ = [ball("body", [0, .49, 0], [.16, .17, .24], YEL), ball("head", [0, .60, .08], .13, YEL), ball("tail", [0, .46, -.17], [.07, .04, .18], "#f0b000"), tri("beak", .05, .07, .05, ORG, at=(0, .59, .13), rotate=[90, 0, 0]), ball("eye", [.052, .62, .115], .028, BLK, mirror="x")]
    return A_(["bird cage", "cage"], "Round golden birdcage with a domed top and hanging ring, and a little yellow canary on its perch.",
              [("Brass", "brass", cage), ("Wood", "wood", perch), ("Feather", "feather", bird_)], mount="surface", setting=HOME)
def saltshaker(t, d):
    glass = [lat("jar", [(.19, 0), (.21, .04), (.16, .44), (.17, .50)], "#dff2fa")]
    salt = [lat("salt", [(.216, .04), (.201, .16), (.184, .30)], "#ffffff")]
    cap = [cyl("collar", [0, .53, 0], .18, .09, STEEL, round=.1), ball("dome", [0, .57, 0], [.34, .18, .34], STEEL), *[cyl(f"h{i}", [*pol(.07 if i else 0, i*60, .66)], .022, .08, BLK, mode="sub") for i in range(7)]]
    return A_(["salt shaker", "salt"], "Glass salt shaker full of white salt with a silver holed cap.", [("Clear_glass", "clear_glass", glass), ("Food", "food", salt), ("Steel", "steel", cap)], mount="surface", setting=KIT, parts={"cap": part(["Steel"], "loose")})
def magazine(t, d):
    pages = [span("pages", -.30, .30, 0, .05, -.40, .40, "#f7f4ea"), *[span(f"pl{i}", -.31, .31, y, y+.006, -.41, .41, "#c9c4b6", mode="sub") for i, y in enumerate((.018, .032))]]
    cover = [span("cover", -.31, .31, .045, .065, -.41, .41, "#e8453c"), span("back", -.31, .31, -.004, .006, -.41, .41, "#e8453c"), span("spine", -.32, -.29, -.004, .065, -.41, .41, "#b82f2a")]
    pic = [span("title", -.25, .25, .06, .074, -.37, -.26, "#ffd23c"), span("sky", -.25, .25, .06, .072, -.21, .34, "#7fc4f0"), cyl("sun", [.12, .072, -.09], .07, .012, YEL), ball("hill", [-.07, .068, .24], [.36, .016, .20], GRN), ball("hill2", [.12, .069, .27], [.26, .018, .15], "#2f8f3f"),
           grp("house", [span("h", -.14, -.02, .066, .082, .06, .17, "#fff6e0"), tri("r", .16, .08, .014, "#b83a2a", at=(-.08, .076, .06), rotate=[-90, 0, 0])])]
    return A_(["magazines", "mag"], "Glossy magazine lying flat, with a red cover, a yellow title bar and a picture of a house, hills and sun.", [("Paper", "paper", pages+cover+pic)], mount="surface", setting=HOME)
def postage_stamp(t, d):
    sheet = [span("sheet", -.40, .40, 0, .045, -.50, .50, "#fbf8ee"), grp("px", [cyl("h", [0, 0, .50], .038, .2, "#fbf8ee", mode="sub")], at=[0, .02, 0], mode="sub", repeat=lin(7, 1, 1, .112, 0, 0)),
             grp("pxb", [cyl("h", [0, 0, -.50], .038, .2, "#fbf8ee", mode="sub")], at=[0, .02, 0], mode="sub", repeat=lin(7, 1, 1, .112, 0, 0)),
             grp("pz", [cyl("h", [.40, 0, 0], .038, .2, "#fbf8ee", mode="sub")], at=[0, .02, 0], mode="sub", repeat=lin(1, 1, 8, 0, 0, .122)), grp("pzl", [cyl("h", [-.40, 0, 0], .038, .2, "#fbf8ee", mode="sub")], at=[0, .02, 0], mode="sub", repeat=lin(1, 1, 8, 0, 0, .122))]
    pic = [span("sky", -.30, .30, .035, .055, -.39, .39, "#3f9fe0"), ball("hill", [-.08, .052, .30], [.42, .02, .22], GRN), cyl("sun", [.15, .055, -.24], .085, .014, YEL),
           grp("balloon", [cyl("b", [0, 0, -.04], .13, .018, RED, axis="y"), cyl("stripe", [0, .004, -.04], .045, .02, YEL), span("basket", -.04, .04, -.008, .008, .16, .23, "#8a5a30"), rod("r1", [-.07, 0, .06], [-.03, 0, .17], .009, "#8a5a30"), rod("r2", [.07, 0, .06], [.03, 0, .17], .009, "#8a5a30")], at=[-.04, .058, 0])]
    return A_(["stamp", "letter stamp"], "Postage stamp with toothed edges and a picture of a red balloon over green hills; modelled large.", [("Paper", "paper", sheet+pic)], mount="surface", setting=("office", "home"), scale=5)
def leash(t, d):
    r = "#e02f3a"
    strap = [tor("coil", (0, .05, -.04), .34, .034, r), tor("coil2", (.04, .09, -.02), .28, .032, r), tube_grp("tail", [(.34, .05, -.04), (.36, .05, .18), (.22, .05, .34), (-.02, .05, .40), (-.2, .05, .48)], .034, r), rod("tie", [.30, .08, -.02], [.36, .05, -.02], .03, r),
             tor("loop", (.0, .05, -.47), .10, .032, r), rod("lj", [0, .05, -.37], [0, .07, -.30], .032, r)]
    metal = [tor("clip", (-.27, .05, .50), .065, .022, STEEL), rod("swivel", [-.19, .05, .475], [-.24, .05, .49], .035, STEEL)]
    return A_(["lead", "dog leash", "dog lead"], "Coiled red dog leash with a hand loop and a silver clip.", [("Leather", "leather", strap), ("Steel", "steel", metal)], mount="surface", setting=HOME)
def tube_grp(n, pts, r, c): return grp(n, tube("s", pts, r, c))
def flyswatter(t, d):
    c = "#35b86a"
    head = [slab("pad", (0, .80, 0), .34, .38, .035, .06, c), *[box(f"h{i}{j}", [-.108+.054*i, .66+.056*j, 0], [.032, .032, .2], c, mode="sub") for i in range(5) for j in range(6)]]
    handle = [rod("h", [0, 0, 0], [0, .46, 0], .028, "#2f7fd6"), rod("w", [0, .42, 0], [0, .64, 0], .014, STEEL), tri("fan", .14, .09, .03, c, at=(0, .63, 0), rotate=[0, 0, 0])]
    handle[2] = rod("neck", [0, .60, 0], [0, .66, 0], .03, c)
    return A_(["fly swatter", "swatter"], "Green fly swatter with a holed square paddle on a long thin blue handle.", [("Plastic", "plastic", head+handle[:1]+handle[2:]), ("Steel", "steel", handle[1:2])], mount="held", setting=HOME)
def high_chair(t, d):
    w, c = "#d8a05a", "#e8453c"
    legs_ = [rod(f"l{i}", [x, 0, z], [x*.55, .68, z*.55], .032, w) for i, (x, z) in enumerate(((.32, .30), (-.32, .30), (.32, -.30), (-.32, -.30)))]
    legs_ += [rod("foot", [-.26, .26, .235], [.26, .26, .235], .028, w), rod("sb", [-.26, .26, -.235], [.26, .26, -.235], .022, w), rod("s1", [.26, .26, .235], [.26, .26, -.235], .022, w, mirror="x")]
    seat = [span("seat", -.21, .21, .66, .72, -.19, .19, c, round=.3), span("back", -.19, .19, .70, 1.18, -.21, -.15, c, round=.3), grp("arm", [span("a", .17, .21, .70, .90, -.18, -.12, w), span("top", .16, .22, .86, .91, -.18, .18, w)], mirror="x")]
    tray = [span("tray", -.27, .27, .89, .93, .02, .30, "#f4f6f8", round=.2), span("in", -.23, .23, .915, .99, .055, .265, "#f4f6f8", mode="sub"), rod("crotch", [0, .70, .14], [0, .90, .14], .025, "#f4f6f8")]
    return A_(["baby chair", "highchair", "feeding chair"], "Wooden baby high chair with a red padded seat and a white tray.", [("Wood", "wood", legs_+seat[2:]), ("Plastic", "plastic", seat[:2]), ("Plastic_tray", "plastic", tray)], setting=KIT, parts={"tray": part(["Plastic_tray"], "loose")})
def spatula(t, d):
    blade_ = [box("blade", [0, .03, -.30], [.30, .028, .36], STEEL, round=.1), *[box(f"s{i}", [-.075+.075*i, .03, -.31], [.028, .2, .23], STEEL, mode="sub", round=.4) for i in range(3)], rod("neck", [0, .03, -.13], [0, .08, .05], .022, STEEL)]
    handle = [rod("handle", [0, .08, .04], [0, .08, .48], .042, RED, round=.6), cyl("hole", [0, .08, .43], .018, .2, RED, mode="sub")]
    return A_(["turner", "fish slice", "pancake flipper"], "Kitchen turner with a slotted steel blade and a red handle.", [("Steel", "steel", blade_), ("Plastic", "plastic", handle)], mount="held", setting=KIT)
def crowbar(t, d):
    c = "#3a62a8"
    bar = [rod("bar", [0, .05, -.36], [0, .05, .42], .032, c), tor("hook", (0, .16, -.36), .11, .032, c, axis="x", a0=270, a1=125, m=14), rod("tip", [0, .05, .42], [0, .10, .53], .026, c), box("chisel", [0, .115, .55], [.075, .022, .08], STEEL, rotate=[-28, 0, 0])]
    return A_(["crow bar", "pry bar", "jimmy"], "Blue steel crowbar with a curved claw at one end and a flat chisel at the other.", [("Steel", "steel", bar)], mount="surface", setting=("workshop",))
def pitchfork(t, d):
    wood = [rod("shaft", [0, 0, 0], [0, 1.0, 0], .032, "#b9854a"), rod("grip", [-.09, .03, 0], [.09, .03, 0], .032, "#b9854a")]
    iron = [cyl("ferrule", [0, .99, 0], .045, .14, "#6c747c"), rod("cross", [-.18, 1.09, 0], [.18, 1.09, 0], .030, "#8a929a"), rod("neck", [0, 1.02, 0], [0, 1.09, 0], .032, "#8a929a"),
            *[rod(f"tine{i}", [x, 1.09, 0], [x, 1.48, .05], .024, "#aab2ba") for i, x in enumerate((-.17, 0, .17))]]
    return A_(["pitch fork", "hay fork"], "Farm pitchfork with a long wooden shaft and three iron prongs.", [("Wood", "wood", wood), ("Iron", "iron", iron)], mount="held", setting=("farm",))
def corkscrew(t, d):
    handle = [rod("h", [-.26, .80, 0], [.26, .80, 0], .065, "#a8602c", round=.5)]
    steel = [rod("shaft", [0, .80, 0], [0, .52, 0], .035, STEEL), cyl("collar", [0, .66, 0], .05, .05, STEEL)]
    pts = [(.085*math.cos(i*math.tau/12)*min(1, i/4), .54-i*.0125, .085*math.sin(i*math.tau/12)*min(1, i/4)) for i in range(41)]
    steel += [tube_grp("worm", pts, .027, STEEL)]
    return A_(["cork screw", "wine opener", "corkscrews"], "Corkscrew with a wooden crossbar handle and a silver spiral.", [("Wood", "wood", handle), ("Steel", "steel", steel)], mount="held", setting=KIT)
def clipboard(t, d):
    board = [span("board", -.32, .32, 0, .04, -.44, .44, "#b0743c", round=.1)]
    paper = [span("sheet", -.27, .27, .035, .052, -.33, .39, "#fbfaf4"), *[span(f"l{i}", -.12, .21, .048, .058, -.20+i*.12, -.17+i*.12, "#8a93a0") for i in range(5)], *[span(f"box{i}", -.22, -.16, .048, .06, -.215+i*.12, -.155+i*.12, GRN) for i in range(5)]]
    clip = [span("clip", -.15, .15, .035, .085, -.42, -.29, STEEL, round=.2), tor("loop", (0, .07, -.43), .06, .016, STEEL)]
    return A_(["clip board"], "Wooden clipboard with a silver clip holding a sheet with ticked lines.", [("Wood", "wood", board), ("Paper", "paper", paper), ("Steel", "steel", clip)], mount="surface", setting=("office", "school"))
def thumbtack(t, d):
    head = [cyl("top", [0, .66, 0], .24, .10, RED, round=.3), lathe("waist", [0, .50, 0], [[.19, -.12], [.11, 0], [.16, .12]], RED), cyl("base", [0, .37, 0], .26, .07, RED, round=.3)]
    pin = [lathe("pin", [0, .17, 0], [[.012, -.17], [.04, .02], [.04, .18]], STEEL)]
    return A_(["pushpin", "drawing pin", "tack"], "Red pushpin with a sharp steel point; modelled large.", [("Plastic", "plastic", head), ("Steel", "steel", pin)], mount="surface", setting=("office", "school"), scale=5)
def light_switch(t, d):
    plate = [slab("plate", (0, .40, 0), .60, .80, .08, .07, "#f4f1e8"), slab("well", (0, .40, .05), .26, .42, .05, .03, "#c9c4b8", mode="sub"), *[cyl(f"sc{i}", [0, y, .04], .035, .02, STEEL, axis="z") for i, y in enumerate((.09, .71))], *[box(f"sl{i}", [0, y, .055], [.05, .01, .03], BLK) for i, y in enumerate((.09, .71))]]
    rocker = [box("rocker", [0, .40, .03], [.22, .37, .09], "#ffffff", rotate=[-9, 0, 0], round=.2), box("mark", [0, .50, .09], [.04, .07, .03], GRN, rotate=[-9, 0, 0])]
    return A_(["switch", "lamp switch"], "White wall light switch with a tilted rocker and two screws.", [("Plastic", "plastic", plate), ("Plastic_rocker", "plastic", rocker)], mount="wall", setting=HOME, parts={"rocker": part(["Plastic_rocker"], "hinge", [0, .40, .03], [1, 0, 0])})
def plug(t, d):
    body = [box("body", [0, .30, 0], [.46, .42, .34], "#f4f1e8", round=.35), cyl("grip", [0, .30, -.19], .13, .10, "#d8d4c8", axis="z"), tube_grp("cord", [(0, .30, -.2), (0, .28, -.40), (.14, .12, -.52), (.36, .06, -.48), (.46, .06, -.26)], .055, "#3a3f48")]
    pins = [rod("pin", [.11, .30, .15], [.11, .30, .42], .045, STEEL, mirror="x")]
    return A_(["electric plug", "power plug"], "White electric plug with two round metal pins and a grey cord.", [("Plastic", "plastic", body), ("Brass", "brass", pins)], mount="surface", setting=("home", "office"))
def crutch(t, d):
    al = [*[rod(f"up{s}", [s*.035, .50, 0], [s*.12, 1.22, 0], .024, STEEL) for s in (-1, 1)], rod("low", [0, .06, 0], [0, .52, 0], .030, STEEL), cyl("join", [0, .52, 0], .055, .10, STEEL), *[cyl(f"pin{i}", [0, .18+i*.08, .028], .012, .02, BLK, axis="z") for i in range(3)]]
    pads = [rod("arm", [-.16, 1.24, 0], [.16, 1.24, 0], .045, BLUE, round=.7), rod("hand", [-.09, .92, 0], [.09, .92, 0], .034, BLUE), cyl("tip", [0, .04, 0], .048, .08, BLK, round=.3)]
    return A_(["crutches", "walking crutch"], "Silver underarm crutch with blue padded arm rest and hand grip and a rubber foot.", [("Aluminium", "aluminium", al), ("Rubber", "rubber", pads)], mount="held", setting=("hospital",))

# ---------------------------------------------------------------- toys and music
def dominoes(t, d):
    ivory = "#fbf6e8"; out = []
    pips = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
    def tile(n, a, b):
        k = [box("t", [0, .25, 0], [.26, .50, .08], ivory, round=.12), box("mid", [0, .25, .045], [.20, .018, .02], BLK)]
        for half, m, y in (("a", a, .375), ("b", b, .125)):
            k += [cyl(f"{half}{j}", [x*.062, y+q*.062, .04], .026, .022, BLK, axis="z") for j, (x, q) in enumerate(pips[m])]
        return grp(n, k)
    base = [span("base", -.62, .62, 0, .04, -.30, .42, "#2f8a5a", round=.2)]
    for i, (a, b) in enumerate(((6, 4), (3, 5), (2, 6), (1, 3))): out.append(grp(f"d{i}", [tile("x", a, b)], at=[-.42+.28*i, .035, .10-.11*i], rotate=[0, 22, 0]))
    out.append(grp("flat", [tile("x", 5, 2)], at=[.08, .08, .36], rotate=[-90, 0, 68]))
    return A_(["domino"], "Four dominoes standing in a row and one lying flat on a green mat.", [("Plastic", "plastic", out), ("Felt", "felt", base)], mount="surface", setting=HOME)
def checkers(t, d):
    wood = [span("board", -.46, .46, 0, .07, -.46, .46, "#8a5a30", round=.1)]
    sq = [*[span(f"s{i}{j}", -.40+i*.1, -.30+i*.1, .06, .078, -.40+j*.1, -.30+j*.1, "#3a2c24") for i in range(8) for j in range(8) if (i+j) % 2], span("light", -.40, .40, .06, .074, -.40, .40, "#f2dfb4")]
    men = []
    for i in range(8):
        for j in (0, 1, 2, 5, 6, 7):
            if (i+j) % 2 and not (j in (2, 5) and i in (1, 6)):
                c = "#e0342c" if j > 3 else "#f8f6f0"; x, z = -.35+i*.1, -.35+j*.1
                men.append(grp(f"m{i}{j}", [cyl("d", [0, 0, 0], .040, .032, c, round=.2), ring("r", .012, .022, .030, .018, c)], at=[x, .090, z]))
    return A_(["draughts", "checkerboard", "draughts board"], "Checkers board with red and white round pieces set out to play.", [("Wood", "wood", wood), ("Plywood", "plywood", sq), ("Plastic", "plastic", men)], mount="surface", setting=HOME)
def tuba(t, d):
    c, k = BRASS, DKBR
    body = [lathe("bell", [.14, 1.02, 0], [[.085, -.22], [.11, 0], [.19, .16], [.32, .26]], c), lathe("in", [.14, 1.14, 0], [[.06, -.20], [.14, .02], [.29, .15]], k, mode="sub"),
            tor("big", (-.04, .46, 0), .28, .085, c, axis="z"), tor("mid", (-.04, .44, .06), .16, .050, c, axis="z"), rod("up", [.19, .46, 0], [.14, .84, 0], .09, c), rod("br", [-.32, .46, .02], [.19, .46, .05], .028, k),
            *[cyl(f"v{i}", [-.14+i*.09, .50, .13], .034, .28, c) for i in range(3)], *[cyl(f"key{i}", [-.14+i*.09, .68, .13], .033, .03, "#fdf6e0", round=.3) for i in range(3)], *[rod(f"kr{i}", [-.14+i*.09, .60, .13], [-.14+i*.09, .68, .13], .016, k) for i in range(3)],
            tube_grp("lead", [(-.14, .60, .13), (-.30, .72, .10), (-.34, .88, .08)], .032, c), lathe("mp", [-.35, .93, .08], [[.028, -.05], [.06, .04]], "#d9dee2")]
    return A_(["big horn", "brass tuba"], "Golden brass tuba with a huge upward bell, fat coiled tubing and three valves.", [("Brass", "brass", body)], mount="ground", setting=("theatre", "school"))
def trombone(t, d):
    c = BRASS
    slide = [tube_grp("top", [(-.55, .30, 0), (.50, .30, 0)], .022, c), tube_grp("bot", [(-.35, .12, 0), (.50, .12, 0)], .022, c), tor("u", (.50, .21, 0), .09, .022, c, axis="z", a0=-90, a1=90, m=12),
             rod("br", [-.05, .12, 0], [-.05, .30, 0], .022, DKBR), rod("br2", [.25, .12, 0], [.25, .30, 0], .022, DKBR),
             lathe("mp", [-.57, .30, 0], [[.028, -.03], [.05, .03]], "#d9dee2", rotate=[0, 0, 90])]
    bell = [tube_grp("back", [(-.35, .12, 0), (-.50, .13, -.06)], .022, c), tor("bend", (-.50, .22, -.08), .09, .024, c, axis="z", a0=90, a1=270, m=12), rod("join", [-.50, .13, -.06], [-.50, .13, -.08], .025, c),
            tube_grp("run", [(-.50, .31, -.08), (.05, .31, -.09)], .028, c), lathe("flare", [.23, .31, -.09], [[.17, -.18], [.08, -.09], [.045, .02], [.028, .18]], c, rotate=[0, 0, 90]),
            lathe("flare_in", [.27, .31, -.09], [[.15, -.19], [.06, -.08], [.02, .10]], DKBR, rotate=[0, 0, 90], mode="sub"), rod("stay", [-.30, .30, 0], [-.30, .31, -.08], .022, DKBR), rod("stay2", [-.10, .30, 0], [-.10, .31, -.09], .022, DKBR)]
    return A_(["slide trombone"], "Golden brass trombone with its long U-shaped slide and wide bell.", [("Brass", "brass", slide+bell)], mount="held", setting=("theatre", "school"))
def tambourine(t, d):
    wood = [ring("hoop", 0, .17, .46, .40, "#c8782f"), *[box(f"win{i}", [*pol(.43, i*60+30, .085)], [.18, .085, .17], "#8a4a1a", mode="sub", rotate=[0, i*60+120, 0]) for i in range(6)]]
    skin = [cyl("skin", [0, .165, 0], .435, .03, "#f6e8c8")]
    jing = [grp(f"j{i}", [cyl("a", [0, .018, 0], .07, .022, STEEL, round=.2), cyl("b", [0, -.018, 0], .07, .022, STEEL, round=.2), cyl("pin", [0, 0, 0], .012, .13, STEEL)], at=pol(.445, i*60+30, .085)) for i in range(6)]
    return A_(["tamborine", "timbrel"], "Wooden tambourine with a cream skin and six pairs of silver jingles in its rim.", [("Wood", "wood", wood), ("Rawhide", "rawhide", skin), ("Steel", "steel", jing)], mount="held", setting=("school", "festival"))
def xylophone(t, d):
    frame = [rod("rail", [-.48, .09, z], [.48, .09, z2], .035, "#b9783c") for z, z2 in ((.15, .08), (-.15, -.08))]
    frame += [span("end", -.53, -.46, 0, .11, -.20, .20, "#b9783c", round=.2), span("end2", .46, .53, 0, .11, -.13, .13, "#b9783c", round=.2)]
    bars = []
    for i, c in enumerate(("#e8332c", "#ff8a1f", "#ffd21c", "#3fae5a", "#20a8c8", "#2f62c8", "#7a48c0", "#e8589a")):
        x = -.385+i*.11; h = .52-i*.035
        bars += [span(f"b{i}", x-.045, x+.045, .115, .16, -h/2, h/2, c, round=.15), cyl(f"n{i}a", [x, .165, h/2-.06], .016, .014, STEEL), cyl(f"n{i}b", [x, .165, -h/2+.06], .016, .014, STEEL)]
    mall = [rod("stick", [-.28, .175, .30], [.22, .185, .05], .013, "#e8c88a"), ball("head", [.24, .20, .04], .085, RED), rod("stick2", [-.05, .03, .34], [.40, .175, .06], .013, "#e8c88a"), ball("head2", [.42, .19, .045], .085, BLUE), rod("rest", [-.05, .03, .34], [-.48, .06, .17], .013, "#e8c88a")]
    return A_(["glockenspiel", "toy xylophone"], "Toy xylophone with eight rainbow bars on a wooden frame and two mallets.", [("Lumber", "lumber", frame), ("Steel", "steel", bars), ("Wood_mallets", "wood", mall)], mount="surface", setting=("school", "home"))
def bongo(t, d):
    shell, skin, rim = [], [], []
    for n, x, r, h in (("a", -.24, .23, .46), ("b", .28, .29, .46)):
        shell.append(lathe(n, [x, h/2, 0], [[r*.72, -h/2], [r*.9, 0], [r, h/2]], "#b4521e"))
        skin.append(cyl(n+"s", [x, h+.01, 0], r*.95, .035, "#f4e2bc", round=.2)); rim += [ring(n+"r", h-.035, h+.02, r*1.08, r*.94, STEEL, at=(x, 0, 0)), ring(n+"r2", .02, .07, r*.79, r*.6, STEEL, at=(x, 0, 0))]
        rim += [rod(f"{n}l{i}", pol(r*1.04, i*60, h-.01), pol(r*.90, i*60, h*.55), .014, STEEL) for i in range(6)]
        rim[-6:] = [grp(n+"lugs", rim[-6:], at=[x, 0, 0])]
    shell.append(span("block", -.06, .04, .18, .34, -.06, .06, "#8a3a14"))
    return A_(["bongos", "bongo drums", "hand drums"], "Pair of joined wooden bongo drums, one bigger, with cream skins and metal rims.", [("Wood", "wood", shell), ("Rawhide", "rawhide", skin), ("Steel", "steel", rim)], mount="surface", setting=("festival", "school"))
def banjo(t, d):
    pot = [ring("pot", -.06, .06, .28, .23, "#a85a28")]
    pot = [grp("pot", [cyl("o", [0, 0, 0], .28, .12, "#a85a28", axis="z"), cyl("i", [0, 0, 0], .235, .3, "#a85a28", axis="z", mode="sub")], at=[0, .29, 0])]
    head = [cyl("skin", [0, .29, .01], .245, .07, "#f8f2e2", axis="z")]
    neck = [span("neck", -.04, .04, .52, 1.08, -.015, .045, "#8a4a20"), span("board", -.034, .034, .48, 1.06, .04, .058, "#3a2418"), span("peg", -.07, .07, 1.06, 1.24, -.012, .04, "#8a4a20", round=.3),
            *[span(f"fret{i}", -.036, .036, .60+i*.075, .612+i*.075, .05, .066, STEEL) for i in range(6)], grp("keys", [cyl("k", [.095, 1.11, .012], .025, .06, STEEL, axis="x"), cyl("k2", [.095, 1.19, .012], .025, .06, STEEL, axis="x")], mirror="x")]
    steel = [*[rod(f"str{i}", [x, .17, .075], [x, 1.08, .068], .006, "#dfe6ee") for i, x in enumerate((-.022, 0, .022))], span("bridge", -.055, .055, .19, .215, .03, .083, "#c89048"), span("tail", -.045, .045, .03, .17, .03, .08, STEEL),
             *[cyl(f"lug{i}", [.27*math.cos(i*math.tau/12), .29+.27*math.sin(i*math.tau/12), .06], .018, .04, STEEL, axis="z") for i in range(12)], tor("tension", (0, .29, .055), .255, .014, STEEL, axis="z", m=30)]
    return A_(["banjos", "banjo guitar"], "Banjo with a round cream drum body, a ring of silver lugs, a long neck with frets and three strings.", [("Wood", "wood", pot+neck), ("Rawhide", "rawhide", head), ("Steel", "steel", steel)], mount="held", setting=("home", "festival"))
def harmonica(t, d):
    comb = [span("comb", -.48, .48, .05, .17, -.11, .11, "#b8322a"), *[span(f"h{i}", -.435+i*.09, -.385+i*.09, .075, .145, .03, .2, "#3a1410", mode="sub") for i in range(10)]]
    plates = [span("top", -.50, .50, .165, .23, -.13, .085, STEEL, round=.25), span("bot", -.50, .50, -.01, .055, -.13, .085, STEEL, round=.25), grp("end", [span("e", .47, .53, .0, .22, -.12, .08, STEEL, round=.3)], mirror="x"),
              span("ridge", -.40, .40, .22, .245, -.08, .02, "#e8eef4", round=.3), *[cyl(f"sc{i}", [x, .235, -.05], .02, .02, "#6c747c") for i, x in enumerate((-.44, .44))]]
    return A_(["mouth organ", "harmonicas"], "Silver harmonica with a red comb and a row of square blow holes.", [("Plastic", "plastic", comb), ("Steel", "steel", plates)], mount="held", setting=("home",))

# ---------------------------------------------------------------- food
def plate_(c="#f4f6f8", rim="#4f9fd6", r=.50): return [cyl("plate", [0, .025, 0], r, .05, c, round=.3), ring("edge", .045, .065, r*.96, r*.86, rim)]
def bowl_(c, rim): return [lat("bowl", [(.20, 0), (.24, .03), (.39, .18), (.44, .30)], c), lat("in", [(.20, .07), (.35, .19), (.40, .32)], c, mode="sub"), ring("rim", .28, .32, .45, .39, rim)]
def F(aka, about, layers, **o): o.setdefault("setting", KIT); o.setdefault("mount", "surface"); return (aka, about, layers, o)

def juice(t, d):
    glass = [ring("wall", .0, .80, .25, .215, "#dff4fc"), cyl("floor", [0, .03, 0], .23, .06, "#dff4fc")]
    drink = [cyl("juice", [0, .35, 0], .235, .60, "#ff9d14"), cyl("top", [0, .66, 0], .225, .03, "#ffc040")]
    deco = [cyl("slice", [.25, .80, 0], .17, .06, "#ff8a10", axis="z"), cyl("flesh", [.25, .80, 0], .135, .075, "#ffc34a", axis="z"), *[box(f"seg{i}", [.25, .80, 0], [.27, .014, .09], "#fff2cc", rotate=[0, 0, i*45]) for i in range(4)], box("slit", [.19, .73, 0], [.07, .16, .09], "#ffc34a", mode="sub", rotate=[0, 0, 0])][:-1]
    straw = [rod("straw", [-.02, .08, 0], [-.20, 1.08, 0], .030, RED), *[rod(f"band{i}", [-.02-.18*u, .08+u, 0], [-.02-.18*(u+.05), .13+u, 0], .034, "#ffffff") for i, u in enumerate((.70, .82, .94))]]
    return F(["orange juice", "glass of juice", "oj"], "Glass of orange juice with a striped straw and an orange slice on the rim.", [("Clear_glass", "clear_glass", glass), ("Food", "food", drink), ("Fruit", "fruit", deco), ("Plastic", "plastic", straw)])
def lasagna(t, d):
    pasta, sauce, cheese = "#f6cc5a", "#c8301c", "#ffd23c"
    p = [span(f"p{i}", -.30, .30, .05+i*.10, .09+i*.10, -.24, .24, pasta) for i in range(3)]
    s = [span(f"s{i}", -.285, .285, .085+i*.10, .155+i*.10, -.225, .225, sauce) for i in range(3)]
    top = [span("top", -.305, .305, .33, .38, -.245, .245, cheese, round=.4), *[ball(f"br{i}", [x, .375, z], [.13, .035, .11], "#e0901c") for i, (x, z) in enumerate(((-.16, -.08), (.10, .09), (.17, -.12), (-.07, .13)))],
           *[ball(f"drip{i}", [x, y, z], [.055, .15, .045], cheese) for i, (x, y, z) in enumerate(((-.18, .29, .235), (.12, .31, .235), (.295, .30, .06)))]]
    leaf_ = [ball("l1", [-.04, .395, .0], [.13, .025, .07], GRN, rotate=[0, 30, 8]), ball("l2", [.05, .395, -.02], [.12, .025, .065], "#2f8f3f", rotate=[0, -40, -8])]
    return F(["lasagne", "pasta bake"], "Square slice of lasagne with layers of pasta and red sauce, browned cheese on top, on a plate.", [("Ceramic", "ceramic", plate_()), ("Food", "food", p+s), ("Cheese", "cheese", top), ("Leaf", "leaf", leaf_)])
def raisins(t, d):
    c = ("#5a2a3a", "#43202c", "#6e3440")
    def one(i, at, r): return grp(f"r{i}", [ball("b", [0, 0, 0], [.20, .12, .13], c[i % 3]), ball("w", [.03, .045, .0], [.05, .06, .12], "#7e4450"), ball("w2", [-.05, .03, .03], [.045, .06, .08], "#7e4450")], at=at, rotate=[r.uniform(-20, 20), r.uniform(0, 180), r.uniform(-20, 20)])
    return F(["raisin", "dried grapes"], "Little heap of wrinkled dark raisins.", [("Fruit", "fruit", [ball("core", [0, .06, 0], [.56, .16, .52], "#43202c")]+heap("h", 26, .34, .065, .17, one))])
def cinnamon(t, d):
    c, dk = "#b0602a", "#6e3414"
    def stick_(n, at, yaw): return grp(n, [cyl("o", [0, 0, 0], .085, .95, c, axis="x"), cyl("i", [0, 0, 0], .052, 1.2, dk, axis="x", mode="sub"), box("slit", [0, .085, .025], [1.2, .09, .028], dk, mode="sub"), cyl("curl", [0, .012, .012], .030, .95, "#c8783a", axis="x"), cyl("curlin", [0, .012, .012], .012, 1.2, dk, axis="x", mode="sub"), box("web", [0, .045, .045], [.95, .06, .022], "#c8783a")], at=at, rotate=[0, yaw, 0])
    s = [stick_("a", [0, .085, .09], 4), stick_("b", [0, .085, -.09], -5), stick_("c", [0, .235, 0], 2)]
    tie = [grp("tie", [cyl("o", [0, 0, 0], .185, .10, "#e8453c", axis="x"), cyl("i", [0, 0, 0], .150, .4, "#e8453c", axis="x", mode="sub")], at=[0, .15, 0])]
    return F(["cinnamon sticks", "spice"], "Three rolled cinnamon sticks tied with a red ribbon.", [("Spice", "spice", s), ("Cloth", "cloth", tie)])
def olives(t, d):
    pos = [(-.18, .12, .06), (.04, .12, .16), (.20, .12, -.02), (-.02, .12, -.14), (.01, .28, .01)]
    o = [grp(f"o{i}", [ball("b", [0, 0, 0], [.19, .19, .26], "#8ea32a" if i % 2 else "#4a3550"), cyl("hole", [0, 0, .13], .040, .09, "#3a2a14", axis="z", mode="sub"), ball("pim", [0, 0, .09], .07, RED)], at=list(p), rotate=[-25 if i == 4 else 0, i*67, 0]) for i, p in enumerate(pos)]
    lv = [rod("twig", [-.30, .03, -.12], [-.06, .06, -.06], .020, "#7a5a30"), ball("l1", [-.34, .02, -.02], [.26, .03, .09], "#6a8a4a", rotate=[0, 50, 0]), ball("l2", [-.30, .03, -.22], [.26, .03, .09], "#7a9a5a", rotate=[0, -20, 0])]
    return F(["olive"], "Five green and black olives with red centres and a small leafy twig.", [("Vegetable", "vegetable", o), ("Leaf", "leaf", lv)])
def yogurt(t, d):
    pot = [lat("pot", [(.22, 0), (.31, .46)], "#f8f8fb"), lat("in", [(.20, .06), (.29, .50)], "#f8f8fb", mode="sub"), ring("lip", .44, .48, .335, .28, "#f8f8fb"), ring("band", .14, .30, .285, .24, "#e8589a")]
    pot += [ball("berry", [0, .22, .275], [.11, .12, .05], "#d81e3a"), ball("leaf", [0, .29, .28], [.09, .03, .04], GRN)]
    yo = [cyl("yog", [0, .36, 0], .275, .12, "#fff0f4"), ball("swirl", [0, .43, 0], [.34, .14, .34], "#fff0f4"), ball("s2", [.03, .50, 0], [.17, .10, .17], "#ffe0ea"), ball("s3", [.05, .55, .01], .065, "#ffe0ea")]
    spoon = [rod("handle", [.10, .40, .02], [.44, .74, .02], .026, STEEL), ball("scoop", [.09, .40, .02], [.14, .08, .11], STEEL, rotate=[0, 0, 45])]
    return F(["yoghurt", "yoghourt"], "Pot of creamy pink yogurt with a strawberry label and a spoon.", [("Plastic", "plastic", pot), ("Food", "food", yo), ("Steel", "steel", spoon)])
def cheesecake(t, d):
    def wedge_(y0, y1, c, n, grow=0):
        return tri(n, .50+grow, .74+grow, y1-y0, c, at=(0, (y0+y1)/2, -.37-grow/2), rotate=[90, 0, 0])
    crust = [wedge_(.045, .12, "#b0702c", "crust", .02), span("edge", -.26, .26, .045, .34, -.40, -.33, "#b0702c", round=.3)]
    fill = [wedge_(.115, .33, "#fff0b8", "fill")]
    top = [wedge_(.325, .37, "#d81e46", "jam", .012), *[ball(f"be{i}", [x, .40, z], .11, "#c01030") for i, (x, z) in enumerate(((-.11, -.23), (.02, -.21), (.12, -.25), (-.03, -.07), (.03, .08)))],
           *[ball(f"drip{i}", [x, .31, z], [.045, .12, .06], "#d81e46") for i, (x, z) in enumerate(((-.16, -.16), (.10, .02), (.045, .18)))]]
    return F(["cheese cake", "slice of cake"], "Slice of creamy cheesecake with a biscuit base and red berry topping on a plate.", [("Ceramic", "ceramic", plate_(rim="#7a48c0")), ("Bread", "bread", crust), ("Food", "food", fill), ("Fruit", "fruit", top)])
def nachos(t, d):
    def chip(i, at, r):
        return grp(f"c{i}", [tri("t", .34, .29, .035, "#f4b83a", at=(0, -.11, 0))], at=at, rotate=[-90+r.uniform(-32, 32), r.uniform(0, 360), r.uniform(-25, 25)])
    chips = [cyl("base", [0, .09, 0], .28, .09, "#e0a028", round=.5)]+heap("h", 20, .34, .12, .17, chip)
    ch = [ball("pool", [0, .29, 0], [.40, .10, .36], "#ffd21c"), *[ball(f"d{i}", [x, y, z], [.09, .11, .09], "#ffd21c") for i, (x, y, z) in enumerate(((.18, .24, .08), (-.16, .24, .10), (.02, .24, -.18), (-.12, .25, -.12), (.10, .23, .18)))]]
    bits = [ball(f"b{i}", [x, y, z], s, c) for i, (x, y, z, s, c) in enumerate(((.06, .345, .04, .07, RED), (-.08, .34, -.03, .065, RED), (.0, .345, -.10, .07, GRN), (-.02, .34, .10, .06, GRN), (.14, .31, -.06, .065, "#5a2a3a"), (-.15, .31, .03, .06, "#5a2a3a")))]
    return F(["nacho", "tortilla chips"], "Plate of golden tortilla chips piled high with melted cheese, tomato and peppers.", [("Ceramic", "ceramic", plate_("#3a3f48", "#e8453c", .55)), ("Food", "food", chips), ("Cheese", "cheese", ch), ("Vegetable", "vegetable", bits)])
def ravioli(t, d):
    p = []
    for i, (x, y, z, a) in enumerate(((-.22, .09, -.14, 12), (.20, .09, -.17, -20), (-.18, .09, .20, -14), (.23, .09, .16, 25), (.0, .17, .0, 40))):
        p.append(grp(f"r{i}", [box("edge", [0, 0, 0], [.34, .05, .34], "#f4c850", round=.1), ball("puff", [0, .02, 0], [.25, .14, .25], "#fbd868"),
                               *[grp(f"z{q}", [box("t", [0, 0, .17], [.04, .1, .04], "#f4c850", mode="sub", rotate=[0, 45, 0], repeat=lin(5, 1, 1, .068, 0, 0))], rotate=[0, q*90, 0], mode="sub") for q in range(4)]], at=[x, y, z], rotate=[0, a, 0]))
    s = [ball(f"s{i}", [x, y, z], [w, .05, w*.8], "#d02c18") for i, (x, y, z, w) in enumerate(((0, .265, 0, .22), (-.22, .175, -.13, .15), (.21, .175, .15, .16), (-.17, .175, .2, .13), (.2, .175, -.17, .13), (0, .06, 0, .5)))]
    lv = [ball("l1", [-.02, .295, .01], [.10, .025, .055], GRN, rotate=[0, 30, 0]), ball("l2", [.05, .295, -.02], [.09, .025, .05], "#2f8f3f", rotate=[0, -45, 0])]
    return F(["pasta parcels"], "Plate of square ravioli with crimped edges, red tomato sauce and basil leaves.", [("Ceramic", "ceramic", plate_(r=.55)), ("Food", "food", p+s), ("Leaf", "leaf", lv)])
def spinach(t, d):
    g = ("#1f7a2a", "#2f9438", "#3a8a20")
    lv = []
    for i, (yaw, pitch, L_) in enumerate(((0, -48, .55), (65, -55, .50), (130, -44, .55), (195, -60, .52), (260, -46, .53), (320, -58, .50), (30, -74, .50), (210, -76, .46))):
        lv.append(grp(f"l{i}", [ball("blade", [0, 0, L_*.72], [L_*.55, .045, L_*.66], g[i % 3]), rod("stem", [0, 0, 0], [0, .0, L_*.55], .020, "#9ad070"), rod("vein", [0, .02, L_*.5], [0, .02, L_*.98], .012, "#9ad070")], at=[0, .07, 0], rotate=[pitch, yaw, 0]))
    base = [cyl("root", [0, .06, 0], .08, .12, "#c86a7a", round=.4)]
    return F(["spinach leaves", "greens"], "Bunch of broad dark green spinach leaves on pale stems.", [("Vegetable", "vegetable", base), ("Leaf", "leaf", lv)])
def zucchini(t, d):
    g = "#2f7a2a"
    body = [rod("body", [-.38, .11, 0], [.30, .11, 0], .11, g, round=1), ball("end", [-.34, .11, 0], [.24, .23, .23], g), *[rod(f"st{i}", [-.36, .11+.105*math.cos(a), .105*math.sin(a)], [.30, .11+.105*math.cos(a), .105*math.sin(a)], .014, "#7ab83c") for i, a in enumerate((-1.2, -.4, .4, 1.2))]]
    stem = [rod("neck", [.28, .11, 0], [.38, .12, 0], .06, "#8aa83c"), rod("stem", [.37, .12, 0], [.48, .15, 0], .034, "#a8b860")]
    return F(["courgette", "zucchinis"], "Long dark green zucchini with pale stripes and a stubby stalk.", [("Vegetable", "vegetable", body+stem)])
def citrus(peel, pith, pulp, n="cit"):
    whole = [ball("w", [-.20, .24, -.06], .48, peel), cyl("nub", [-.20, .48, -.06], .035, .035, "#7a8a20")]
    half = grp("half", [ball("s", [0, 0, 0], .46, peel), box("cut", [0, 0, .25], [.6, .6, .5], peel, mode="sub"), cyl("pith", [0, 0, -.004], .205, .024, pith, axis="z"), cyl("pulp", [0, 0, .004], .180, .022, pulp, axis="z"),
                        *[box(f"seg{i}", [0, 0, .014], [.36, .012, .012], pith, rotate=[0, 0, i*36]) for i in range(5)], cyl("core", [0, 0, .014], .025, .012, pith, axis="z")], at=[.20, .22, .10], rotate=[-22, 24, 0])
    return whole, [half]
def grapefruit(t, d):
    w, h = citrus("#ffb038", "#fff0cc", "#f4606a")
    lv = [ball("leaf", [-.10, .50, -.06], [.24, .03, .12], GRN, rotate=[0, 25, 8])]
    return F(["grapefruits", "grape fruit"], "Yellow-orange grapefruit, one whole and one halved to show its pink segments.", [("Fruit", "fruit", w+h), ("Leaf", "leaf", lv)])
def lime(t, d):
    w, h = citrus("#4ea81c", "#f0f8c8", "#a8d840")
    w[0] = ball("w", [-.20, .22, -.06], [.50, .42, .42], "#4ea81c"); w[1] = ball("nub", [-.45, .22, -.06], .07, "#3f8a14")
    return F(["limes"], "Green lime, one whole and one halved to show its pale segments.", [("Fruit", "fruit", w+h)])
def fig(t, d):
    p = "#6a2a68"
    whole = [ball("b", [-.20, .22, -.04], [.44, .44, .44], p), lathe("neck", [-.20, .46, -.04], [[.16, -.08], [.055, .06], [.045, .11]], p), rod("stem", [-.20, .55, -.04], [-.17, .62, -.04], .030, "#6a8a30"),
             *[rod(f"st{i}", [-.20+.218*math.cos(a), .20, -.04+.218*math.sin(a)], [-.20+.15*math.cos(a), .39, -.04+.15*math.sin(a)], .010, "#8a4a80") for i, a in enumerate((.4, 1.3, 2.2, 3.5, 5.2))]]
    half = [grp("half", [ball("s", [0, 0, 0], [.40, .46, .36], p), box("cut", [0, 0, .25], [.6, .6, .5], p, mode="sub"), ball("white", [0, -.005, -.004], [.34, .40, .05], "#f8ecd0"), ball("red", [0, -.02, .012], [.26, .31, .04], "#e0486a"),
                        *[ball(f"sd{i}", pt, .028, "#f8d070") for i, pt in enumerate([[.075*math.cos(i*1.05), -.02+.095*math.sin(i*1.05), .03] for i in range(6)]+[[0, .02, .033], [0, -.07, .032]])]], at=[.17, .235, .08], rotate=[-20, 18, 0])]
    return F(["figs"], "Purple fig, one whole and one halved to show the seedy pink inside.", [("Fruit", "fruit", whole+half)])
def salami(t, d):
    red, fat, skin = "#b0342c", "#f8e0d4", "#8a2a22"
    def spots(x, pre): return [ball(f"{pre}{i}", [x, .19+.11*math.sin(a)*q, .11*math.cos(a)*q], [.03, .045, .045], fat) for i, (a, q) in enumerate(((.3, 1), (1.9, .8), (3.4, 1.1), (4.8, .9), (1.0, .3), (5.6, 1.2), (2.7, .45)))]
    body = [rod("log", [-.50, .19, 0], [.14, .19, 0], .17, skin, round=.5), cyl("face", [.14, .19, 0], .15, .03, red, axis="x"), *spots(.15, "f"), rod("tie", [-.50, .19, 0], [-.60, .24, 0], .022, "#e8d4a0"), ball("knot", [-.60, .24, 0], .06, "#e8d4a0")]
    sl = []
    for i, (x, y, z, lean) in enumerate(((.34, .165, .03, 24), (.46, .145, .09, 42))):
        sl.append(grp(f"slice{i}", [cyl("s", [0, 0, 0], .165, .045, skin, axis="x"), cyl("m", [.004, 0, 0], .148, .05, red, axis="x"), *[ball(f"d{j}", [.028, .10*math.sin(j*2.4)*(.4+.1*j), .10*math.cos(j*2.4)*(.4+.1*j)], [.02, .045, .045], fat) for j in range(7)]], at=[x, y, z], rotate=[0, 0, lean]))
    board = [span("board", -.56, .62, -.02, .03, -.26, .30, "#c8904c", round=.2)]
    return F(["salame", "salami sausage"], "Salami log with speckled slices cut off, on a wooden board.", [("Meat", "meat", body+sl), ("Wood", "wood", board)])
def meatballs(t, d):
    pos = [(-.20, .17, -.08), (.11, .17, -.19), (.23, .17, .09), (-.06, .17, .20), (.02, .34, .0)]
    m = [grp(f"m{i}", [ball("b", [0, 0, 0], .27, "#8a4420"), *[ball(f"k{j}", [*pol(.11, j*73+i*30, .045*((j % 3)-1))], .09, "#9c5228") for j in range(6)]], at=list(p)) for i, p in enumerate(pos)]
    s = [ball("pool", [0, .06, 0], [.82, .07, .76], "#d02c18"), ball("cap", [.02, .455, 0], [.20, .08, .19], "#d02c18"), *[ball(f"dr{i}", [x, y, z], [.07, .12, .07], "#d02c18") for i, (x, y, z) in enumerate(((.09, .42, .04), (-.07, .43, -.05), (-.20, .29, .02), (.23, .29, .14)))]]
    lv = [ball("l1", [.0, .50, .01], [.11, .025, .06], GRN, rotate=[0, 30, 0]), ball("l2", [.07, .495, -.02], [.09, .025, .05], GRN, rotate=[0, -40, 0])]
    return F(["meatball"], "Plate of round brown meatballs heaped in tomato sauce.", [("Ceramic", "ceramic", plate_()), ("Meat", "meat", m), ("Food", "food", s), ("Leaf", "leaf", lv)])
def jar_(fill, lid, bits):
    glass = [ring("wall", .03, .66, .31, .27, "#dff4fc"), cyl("floor", [0, .035, 0], .30, .07, "#dff4fc"), ring("neck", .64, .72, .25, .21, "#dff4fc"), ring("sh", .63, .67, .31, .21, "#dff4fc")]
    cap = [cyl("lid", [0, .755, 0], .27, .10, lid, round=.15), *[box(f"g{i}", [*pol(.27, i*30, .755)], [.02, .07, .02], "#8a6a20", rotate=[0, i*30, 0]) for i in range(12)]]
    return glass, cap
def jam(t, d):
    glass, cap = jar_("#c4143c", "#e8453c", None)
    jm = [cyl("jam", [0, .32, 0], .316, .54, "#c4143c", round=.1)]
    label = [ring("label", .20, .44, .328, .29, "#fff3da"), ball("berry", [0, .31, .322], [.15, .17, .05], "#d81e3a"), *[ball(f"lf{i}", [s*.045, .40, .324], [.09, .04, .03], GRN, rotate=[0, 0, s*25]) for i, s in enumerate((-1, 1))]]
    cloth = [cyl("cloth", [0, .80, 0], .31, .035, "#f4f0e4"), ring("frill", .745, .81, .32, .28, "#f4f0e4"), *[span(f"chk{i}", -.3, .3, .81, .823, -.19+i*.16, -.13+i*.16, RED) for i in range(3)]]
    return F(["jam jar", "jelly jar", "jelly"], "Jar of red jam with a strawberry label and a checked cloth over the lid.", [("Clear_glass", "clear_glass", glass), ("Food", "food", jm), ("Paper", "paper", label), ("Steel", "steel", cap), ("Cloth", "cloth", cloth)], parts={"lid": part(["Steel", "Cloth"], "loose")})
def pickle(t, d):
    g, dk = "#7a9a24", "#56741a"
    def one(n, at, yaw, m):
        pts = [(-.36, 0, 0), (-.15, .015, .055), (.12, .015, .055), (.34, 0, 0)]
        kids = [spl("b", [(*p, r) for p, r in zip(pts, (.07, .12, .115, .06))], g, 0)]
        rnd = random.Random(m)
        for i in range(22):
            u = rnd.uniform(-.28, .26); a = rnd.uniform(-1.4, 1.4); kids.append(ball(f"w{i}", [u, .11*math.cos(a), .04*(1-(u/.35)**2)+.108*math.sin(a)], .045, dk if i % 3 else "#9ab83c"))
        kids.append(ball("tip", [.385, 0, -.005], .05, "#c8b860"))
        return grp(n, kids, at=at, rotate=[0, yaw, 0])
    return F(["gherkin", "pickles", "pickled cucumber"], "Two bumpy green pickles lying side by side.", [("Vegetable", "vegetable", [one("a", [0, .13, -.11], 6, 1), one("b", [.05, .13, .12], -12, 2)])])
def plum(t, d):
    p = "#5a2a78"
    def one(n, at, yaw): return grp(n, [ball("b", [0, 0, 0], [.44, .48, .44], p), box("cr", [0, .05, .225], [.018, .42, .03], "#3a1650", mode="sub"), ball("dimple", [0, .25, 0], [.08, .07, .08], "#3a1650", mode="sub")], at=at, rotate=[0, yaw, 0])
    s = [one("a", [-.17, .24, -.02], 20), one("b", [.22, .24, .08], -30)]
    stem = [rod("st", [-.17, .44, -.02], [-.13, .58, -.02], .022, "#7a5a2a"), ball("leaf", [-.01, .55, -.02], [.28, .03, .14], GRN, rotate=[0, 0, 14])]
    return F(["plums"], "Two glossy purple plums, one with a stalk and leaf.", [("Fruit", "fruit", s), ("Leaf", "leaf", stem)])
def walnut(t, d):
    c, dk = "#c08a4a", "#8a5a28"
    def shell(n, at, rot):
        k = [ball("b", [0, 0, 0], [.42, .46, .40], c), box("seam", [0, 0, 0], [.02, .6, .6], dk, mode="sub"), ball("tip", [0, .23, 0], [.09, .08, .09], c)]
        rnd = random.Random(4)
        for i in range(34):
            y = 1-2*(i+.5)/34; r = math.sqrt(1-y*y); a = i*2.4
            k.append(ball(f"w{i}", [.215*r*math.cos(a), .235*y, .205*r*math.sin(a)], [.035, .10, .035], dk, mode="sub", rotate=[rnd.uniform(-60, 60), 0, rnd.uniform(-60, 60)]))
        return grp(n, k, at=at, rotate=rot)
    half = [grp("half", [ball("s", [0, 0, 0], [.42, .30, .46], c), box("cut", [0, .2, 0], [.6, .4, .6], c, mode="sub"), ball("cav", [0, .02, 0], [.33, .2, .37], "#e8c890", mode="sub"),
                        *[ball(f"k{i}", [x, -.045, z], [.13, .12, .16], "#e0a85a") for i, (x, z) in enumerate(((-.07, -.08), (.07, -.08), (-.07, .08), (.07, .08)))]], at=[.22, .15, .10], rotate=[20, 0, -10])]
    return F(["walnuts", "nut"], "Wrinkled walnut in its shell beside a half shell showing the kernel.", [("Food", "food", [shell("w", [-.17, .23, -.05], [0, 30, 12])]+half)])

def grid(kind, dims): return {n: (kind, v, globals()[n]) for n, v in dims.items()}
TABLE = {**grid("household", dict(diaper=.32, razor=.15, lipstick=.085, tissue_box=.25, magazine=.30, postage_stamp=.15, leash=.45, flyswatter=.45, clipboard=.33, thumbtack=.12, light_switch=.12, crutch=1.35, pacifier=.08)),
         **grid("clothing", dict(wig=.50, tuxedo=.90, apron=.95, vest=.72, pajamas=1.25, raincoat=1.1, overalls=1.05, bib=.32)),
         **grid("toys", dict(dominoes=.20, checkers=.42)), **grid("decor", dict(aquarium=.65, birdcage=.55)), **grid("kitchen", dict(saltshaker=.10, spatula=.33, corkscrew=.14)),
         **grid("furniture", dict(high_chair=1.0)), **grid("tools", dict(crowbar=.75, pitchfork=1.6)), **grid("tech", dict(plug=.09)),
         **grid("instruments", dict(tuba=1.0, trombone=1.15, tambourine=.27, xylophone=.45, bongo=.48, banjo=.95, harmonica=.14)),
         **grid("food", dict(juice=.16, lasagna=.24, raisins=.10, cinnamon=.11, olives=.08, yogurt=.11, cheesecake=.24, nachos=.28, ravioli=.28, spinach=.24, zucchini=.25, grapefruit=.20, fig=.11, salami=.36,
                             meatballs=.24, jam=.13, pickle=.12, plum=.10, lime=.10, walnut=.07))}

if __name__ == "__main__": emit(TABLE)
