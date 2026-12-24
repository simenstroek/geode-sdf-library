"""Tools, tech, music. python tools/designs/ev_12.py [id ...] [cNN]."""
from ev_11 import *

def saw():
    c, wood, dk = "#c3ccd3", "#d0883c", "#8a4f1f"
    blade = [span("plate", -.225, .12, .005, .13, -.0045, .0045, c),
             box("taper", [-.06, .186, 0], [.5, .1, .1], c, mode="sub", rotate=[0, 0, 8.5]),
             grp("teeth", [box("tooth", [0, 0, 0], [.0175, .0175, .05], "#9aa4ac", rotate=[0, 0, 45])], at=[-.05, .005, 0], mode="sub", repeat=lin(13, 1, 1, .027, 0, 0))]
    h = [slab("grip", [.165, .075, 0], .12, .14, .03, .035, wood), slab("hand_hole", [.175, .072, 0], .05, .078, .08, .02, dk, mode="sub"),
         *[cyl(f"screw{i}", [.122, y, 0], .0095, .036, "#d9b14a", axis="z", round=.2) for i, y in enumerate((.05, .10))]]
    return thing("saw", ["handsaw", "hand saw"], "Handsaw with a tapered steel blade, big blunt teeth and a wooden D handle.", [("Steel", "steel", blade), ("Wood_handle", "wood", h)], mount="held", setting=("workshop",))

def screwdriver():
    c, dk = "#e8a11c", "#2c3038"
    g = [lathe("handle", [0, .05, 0], [[.011, -.05], [.017, -.043], [.0185, .02], [.0165, .032], [.010, .042], [.013, .05]], c),
         grp("flutes", [cyl("flute", [0, .038, 0], .0045, .07, dk, round=.6)], mode="sub", repeat=rad(6, .0195)), cyl("band", [0, .086, 0], .0145, .01, dk)]
    s = [rod("shaft", [0, .085, 0], [0, .215, 0], .0062, "#c8d0d6"),
         grp("tip", [box("flat", [0, .212, 0], [.013, .022, .0046], "#aab3ba"), box("point", [0, .222, 0], [.016, .008, .02], "#aab3ba", mode="sub")])]
    return thing("screwdriver", ["flat screwdriver", "tool"], "Flat screwdriver standing on a fat fluted orange handle.", [("Steel", "steel", s), ("Plastic_grip", "plastic", g)], mount="held", setting=("workshop",))

def broom():
    wood, straw, tie = "#b9783a", "#e8c04a", "#c8392f"
    w = [rod("stick", [0, .28, 0], [0, 1.38, 0], .02, wood), ball("knob", [0, 1.38, 0], .052, "#8f5526")]
    s = [grp("head", [span("fan", -.175, .175, 0, .30, -.04, .04, straw, round=.3),
                      box("cut_l", [.179, .17, 0], [.12, .6, .2], straw, mode="sub", rotate=[0, 0, 19], mirror="x"),
                      grp("strands", [box("gap", [0, .07, .04], [.008, .20, .022], "#b58a22", mirror="z")], mode="sub", repeat=lin(9, 1, 1, .034, 0, 0))]),
         span("neck", -.04, .04, .27, .36, -.035, .035, straw, round=.4), span("tie1", -.108, .108, .21, .245, -.045, .045, tie, round=.3), span("tie2", -.082, .082, .285, .31, -.043, .043, tie, round=.3)]
    return thing("broom", ["sweeping brush", "brush"], "Household broom: wooden stick and a flat straw head bound with red ties.", [("Wood", "wood", w), ("Straw_bristles", "straw", s)], mount="ground")

def paint_can():
    c, red, inner = "#c9d0d6", "#e23b34", "#8d969e"
    can = [ring("wall", 0, .18, .082, .074, c), cyl("floor", [0, .006, 0], .078, .012, inner), ring("bead", .166, .182, .089, .074, "#9ea8b0"), ring("foot", 0, .014, .087, .074, "#9ea8b0"),
           ring("label", .04, .13, .0845, .078, red),
           rod("drip", [.015, .178, .081], [.015, .115, .0845], .009, red), ball("drop", [.015, .115, .0845], [.022, .028, .014], red), rod("drip2", [-.022, .178, .081], [-.022, .148, .084], .008, red),
           grp("bail", [cyl("o", [0, .132, 0], .096, .007, "#5d666e", axis="z"), cyl("i", [0, .132, 0], .089, .05, "#5d666e", axis="z", mode="sub"), span("half", -.2, .2, .132, .3, -.05, .05, "#5d666e", mode="intersect")]),
           *[cyl(f"lug{i}", [sx*.089, .132, 0], .012, .016, "#7d868e", axis="x") for i, sx in enumerate((1, -1))],
           span("grip", -.03, .03, .22, .233, -.008, .008, "#8a5a2c", round=.6)]
    lid = [grp("lid", [cyl("disc", [0, 0, 0], .085, .012, c, axis="x"), ring_x("lip", .066, .052, .02, "#9ea8b0"), cyl("paint", [.006, 0, 0], .045, .006, red, axis="x")], at=[.098, .083, 0], rotate=[0, 0, 8])]
    return thing("paint_can", ["paint", "paint tin", "tin of paint"], "Open paint tin with a red label and drips, wire bail, lid leaning against its side.",
                 [("Steel", "steel", can), ("Steel_lid", "steel", lid)], parts={"lid": part(["Steel_lid"], "loose")},
                 setting=("workshop",))
def ring_x(n, ro, ri, w, c): return grp(n, [cyl("o", [0, 0, 0], ro, w, c, axis="x"), cyl("i", [0, 0, 0], ri, w+.05, c, axis="x", mode="sub")])

def tape_roll():
    tape = "#f0b43c"
    core = [ring("core", 0, .048, .037, .028, "#a9713c")]
    p = [ring("roll", .001, .049, .057, .0365, tape), ring("layer", .046, .052, .048, .046, "#c98c22", mode="sub"),
         span("tab", .0, .062, .002, .048, .052, .056, "#ffd574"), span("tab_end", .058, .066, .002, .048, .052, .0565, "#e8453c")]
    return thing("tape_roll", ["tape", "sticky tape", "sellotape", "packing tape"], "Roll of tan sticky tape on a card core with a pulled-out tab.",
                 [("Cardboard_core", "cardboard", core), ("Plastic", "plastic", p)], mount="surface", setting=("office", "workshop"))

def pencil():
    y, pale = "#ffc61a", "#f0cfa0"
    hexa = lambda n, y0, y1, r, c, **k: S("polygon", n, [0, (y0+y1)/2, 0], [2*r, y1-y0, 2*r], c, points=6, **k)
    w = [hexa("shaft", .028, .15, .0095, y), lathe("sharpened", [0, .164, 0], [[.0083, -.016], [.0032, .014]], pale)]
    lead = [lathe("lead", [0, .184, 0], [[.0042, -.008], [0, .007]], "#33363b")]
    ferrule = [cyl("band", [0, .022, 0], .0095, .018, "#d9b14a"), *[cyl(f"ridge{i}", [0, h, 0], .0103, .003, "#a8842e") for i, h in enumerate((.0165, .028))]]
    rubber = [cyl("eraser", [0, .0075, 0], .009, .015, "#ff8fa8", round=.25)]
    return thing("pencil", ["crayon", "lead pencil"], "Yellow hexagonal pencil standing on its pink eraser, sharpened tip up.",
                 [("Wood", "wood", w), ("Coal_lead", "coal", lead), ("Brass_ferrule", "brass", ferrule), ("Rubber_eraser", "rubber", rubber)], mount="held", setting=("school", "office"))

def laptop():
    case, key, glass = "#aeb8c2", "#2c3038", "#1b2a3c"
    base = [slab_y("base", 0, .022, .34, .24, .014, "#4a515c"), span("well", -.15, .15, .017, .05, -.10, .025, key, mode="sub"),
            grp("keys", [box("key", [0, 0, 0], [.022, .009, .020], "#eef1f4")], at=[0, .019, -.066], repeat=lin(11, 1, 1, .0268, 0, 0)),
            grp("keys2", [box("key", [0, 0, 0], [.022, .009, .020], "#eef1f4")], at=[0, .019, -.038], repeat=lin(11, 1, 1, .0268, 0, 0)),
            grp("keys3", [box("key", [0, 0, 0], [.022, .009, .020], "#eef1f4")], at=[0, .019, -.010], repeat=lin(11, 1, 1, .0268, 0, 0)),
            span("space", -.07, .07, .015, .0235, .003, .020, "#eef1f4"), span("pad", -.05, .05, .019, .0235, .040, .105, "#cfd6dc")]
    tilt = dict(at=[0, .022, -.115], rotate=[-14, 0, 0])
    lid = [grp("lid", [slab("shell", [0, .115, 0], .34, .23, .012, .014, case), span("inset", -.157, .157, .016, .214, .002, .02, case, mode="sub")], **tilt)]
    scr = [grp("screen", [span("glass", -.158, .158, .015, .215, -.001, .005, glass), box("shine", [-.085, .15, .0048], [.012, .09, .002], "#5a7896", rotate=[0, 0, -40])], **tilt)]
    return thing("laptop", ["computer", "notebook computer", "pc"], "Open laptop with keys and trackpad in relief and a dark screen.",
                 [("Plastic", "plastic", base), ("Aluminium_screen_lid", "aluminium", lid), ("Clear_glass_screen", "clear_glass", scr)],
                 parts={"screen": part(["Aluminium_screen_lid", "Clear_glass_screen"], "hinge", [0, .022, -.115], [1, 0, 0])}, setting=("office", "home"))
def slab_y(n, y0, y1, w, d, r, c):
    """Flat slab with rounded corners, lying."""
    return grp(n, [span("wide", -w/2, w/2, y0, y1, -d/2+r, d/2-r, c), span("deep", -w/2+r, w/2-r, y0, y1, -d/2, d/2, c),
                   *[cyl(f"c{i}", [sx*(w/2-r), (y0+y1)/2, sz*(d/2-r)], r, y1-y0, c) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]])

def camera():
    c, silver, strap = "#2e3238", "#c6ced5", "#d8452f"
    z = lambda n, r, z0, z1, col, x=-.008, **k: cyl(n, [x, .042, (z0+z1)/2], r, z1-z0, col, axis="z", **k)
    p = [span("body", -.065, .065, 0, .075, -.025, .018, c, round=.2), span("top", -.065, .065, .068, .085, -.025, .018, silver, round=.3), span("finder", -.028, .012, .08, .102, -.022, .012, silver, round=.25),
         span("grip", .040, .066, 0, .068, .008, .030, "#17191d", round=.4), z("mount", .036, .012, .028, silver), z("barrel", .031, .025, .058, "#17191d"), z("ring", .034, .044, .054, "#4a515c"),
         z("bore", .023, .045, .08, "#0c0e12", mode="sub"), cyl("shutter", [.044, .089, -.004], .012, .012, "#e8453c", round=.3), cyl("dial", [-.045, .088, -.004], .014, .008, "#8d959d"),
         box("flash", [.042, .058, .018], [.022, .014, .006], "#fff8d8"), span("lug", .060, .068, .055, .067, -.008, .002, silver, mirror="x")]
    lens = [z("glass", .0238, .044, .052, "#4a8fd0", round=.4), box("shine", [-.016, .05, .0525], [.006, .016, .002], "#d5ecff", rotate=[0, 0, -40])]
    s = [rod("side", [.064, .061, -.004], [.068, .004, -.02], .004, strap), rod("back", [.068, .004, -.02], [.05, .004, -.065], .004, strap), rod("end", [.05, .004, -.065], [-.05, .004, -.065], .004, strap),
         rod("back2", [-.05, .004, -.065], [-.068, .004, -.02], .004, strap), rod("side2", [-.068, .004, -.02], [-.064, .061, -.004], .004, strap), span("pad", -.035, .035, 0, .009, -.074, -.056, strap, round=.3)]
    return thing("camera", ["photo camera"], "Compact camera: silver top, fat lens barrel, red shutter button and a red strap lying behind.",
                 [("Plastic", "plastic", p), ("Clear_glass_lens", "clear_glass", lens), ("Leather_strap", "leather", s)], mount="held")

def piano():
    wood, dk, white, black = "#8a4424", "#6b321a", "#fbf8ee", "#17181c"
    body = [span("case", -.73, .73, 0, 1.17, -.30, .0, wood, round=.03), span("string_room", -.66, .66, .93, 1.3, -.25, -.05, "#3a1c0e", mode="sub"),
            span("front_panel", -.62, .62, .82, 1.08, -.012, .02, dk, mode="sub"), span("low_panel", -.62, .62, .12, .55, -.012, .02, dk, mode="sub"),
            span("keybed", -.73, .73, .62, .70, -.02, .30, wood, round=.1), grp("cheek", [span("c", .685, .75, .62, .775, -.02, .31, wood, round=.3),
                 span("leg", .68, .745, 0, .65, .21, .275, dk), span("toe", .665, .76, 0, .05, -.02, .31, dk, round=.3)], mirror="x"),
            span("base", -.70, .70, 0, .09, -.02, .025, dk)]
    W = 1.36; n = 29; kw = W/n
    wk = [span("keys", -W/2, W/2, .69, .735, .02, .285, white),
          grp("gaps", [box("gap", [0, .735, .17], [.006, .03, .25], "#8d897e")], mode="sub", repeat=lin(n-1, 1, 1, kw, 0, 0))]
    bk = []
    for i in range(n-1):
        if i % 7 in (0, 1, 3, 4, 5): bk.append(box(f"black{i}", [-W/2+kw*(i+1), .742, .10], [.027, .035, .155], black))
    pedals = [rod(f"pedal{i}", [x, .07, .0], [x, .05, .12], .018, "#e2b340") for i, x in enumerate((-.09, 0, .09))]
    keylid = [span("fallboard", -.678, .678, .73, .895, .001, .03, "#a0522d", round=.2), span("lip", -.678, .678, .86, .895, .02, .06, "#a0522d", round=.3)]
    top = [span("lid", -.755, .755, 1.165, 1.215, -.325, .035, "#a0522d", round=.3)]
    return thing("piano", ["upright piano", "keyboard"], "Upright piano in warm wood: white and black keys, open key lid, liftable top lid, three brass pedals.",
                 [("Lumber", "lumber", body), ("Plastic_keys_white", "plastic", wk), ("Ebony_keys_black", "ebony", bk), ("Lumber_lid", "lumber", top), ("Lumber_key_lid", "lumber", keylid), ("Brass_pedals", "brass", pedals)],
                 parts={"key_lid": part(["Lumber_key_lid"], "hinge", [0, .735, .02], [1, 0, 0]), "top_lid": part(["Lumber_lid"], "hinge", [0, 1.17, -.30], [1, 0, 0])}, setting=("home", "school", "theatre"))

TYPES = {f.__name__: f for f in (saw, screwdriver, broom, paint_can, tape_roll, pencil, laptop, camera, piano)}
if __name__ == "__main__": run(TYPES)
