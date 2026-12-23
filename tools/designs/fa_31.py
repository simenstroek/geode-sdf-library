"""Fantasy batch FA31: tableware, chalice, amphora, crock.  python tools/designs/fa_31.py [id ...]"""
import json, math, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *

PEW, PEW_D = "#8d9195", "#7a7e83"
GOLD, GOLD_D = "#c49a3e", "#a37e30"
CLAY_R, CLAY_A, CLAY_AD = "#9a5a3a", "#b57a55", "#9c6544"
GLAZE, BUFF, CREAM = "#7c3c1c", "#c3a074", "#d9ccaa"
WOOD_P, WOOD_PD = "#8a5c36", "#6b4527"


def arc(n, cx, cy, R, t, a0, a1, d, c, z=0, **k):
    """Strap bent to a circle arc in x-y (angles a0..a1, span <= 180), t thick, d wide."""
    out = R+t/2
    half = lambda m, a: grp(m, [box("half", [0, out+.001, 0], [2*out+.004, 2*out+.002, d*3], c)], rotate=[0, 0, a], mode="intersect")
    return grp(n, [cyl("o", [0, 0, 0], out, d, c, axis="z", round=.3), cyl("i", [0, 0, 0], R-t/2, d*2, c, axis="z", mode="sub"),
                   half("from", a0), half("to", a1-180)], at=[cx, cy, z], **k)

def torus(n, at, R, r, c, axis="y", **k):
    return grp(n, [cyl("o", [0, 0, 0], R+r, 2*r, c, axis=axis, round=1), cyl("i", [0, 0, 0], R-r, 6*r, c, axis=axis, mode="sub")], at=at, **k)

def turned(n, prof, c, **k):
    """Lathe body from (radius, absolute height) points."""
    y0, y1 = prof[0][1], prof[-1][1]; m = (y0+y1)/2
    return lathe(n, [0, m, 0], [[r, round(y-m, 5)] for r, y in prof], c, **k)

def radius(prof, y):
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
    return prof[-1][0]

def glaze(prof, y, runs, c=GLAZE, run_r=.011):
    """A 3 mm glaze coat above y with uneven runs (angle from +z, length): a fatter copy of the lathe, clipped.
    shortcut: geometry, not mode paint (it does nothing in Geode's preview); use paint once that works."""
    clip = [box("above", [0, y+.5, 0], [1.5, 1, 1.5], c)]
    for i, (a, l) in enumerate(runs):
        s, cs = math.sin(math.radians(a)), math.cos(math.radians(a))
        p = lambda h: [round(radius(prof, h)*s, 4), round(h, 4), round(radius(prof, h)*cs, 4)]
        clip.append({"name": f"run{i}", "brush": "cylinder", "from": p(y+.012), "to": p(y-l), "radius": run_r*(1.3 if i % 2 else 1), "color": c, "round": 1, "blend": 0})
    return grp("glaze", [turned("coat", [[r+.003, h] for r, h in prof], c), grp("edge", clip, mode="intersect")])

def doc(about, is_, aka, mount, layers, mats, sockets=None, parts=None, setting=("tavern", "home")):
    t = {"schema": 1, "is": is_, "aka": aka, "setting": list(setting), "mount": mount, "layers": mats}
    if sockets: t["sockets"] = sockets
    if parts: t["parts"] = parts
    return {"about": about, "tags": t, "layers": layers}

def sock(for_, y, size): return {for_: {"for": for_, "at": [0, y, 0], "size": size}}


def tankard():
    body = [[.064, 0], [.064, .012], [.055, .03], [.052, .07], [.047, .13], [.0455, .165], [.049, .18]]
    T, W = .0135, .0205      # handle strap: thickness, width
    s = [turned("body", body, PEW),
         torus("foot_bead", [0, .014, 0], .062, .006, PEW), torus("foot_bead2", [0, .033, 0], .054, .004, PEW),
         torus("band", [0, .132, 0], .047, .0045, PEW),
         torus("lip", [0, .1785, 0], .047, .0048, PEW),
         grp("engraved", [cyl("o", [0, .1, 0], .058, .009, PEW_D), cyl("i", [0, .1, 0], .0488, .03, PEW_D, mode="sub")], mode="sub"),
         # S handle: a convex arc over, a counter arc back to the wall (tangent at -65 degrees), then a curl
         grp("handle", [arc("over", .064, .124, .029, T, -68, 98, W, PEW),
                        arc("back", .089, .0705, .030, T, 112, 182, W, PEW),
                        {"name": "top_swell", "brush": "cylinder", "from": [.044, .144, 0], "to": [.063, .1525, 0], "radius": .0078, "color": PEW, "round": 1, "blend": .01},
                        ball("low_swell", [.054, .072, 0], [.013, .022, .023], PEW, blend=.012)], blend=.012),
         grp("curl", [arc("under", .071, .0705, .012, .0085, 178, 358, W, PEW), arc("turn_in", .071, .0705, .012, .0085, -4, 62, W, PEW),
                      ball("eye", [.0758, .0795, 0], [.010, .010, W], PEW)], blend=.002),
         ball("thumb", [.068, .1615, 0], [.023, .012, .025], PEW, blend=.004),
         turned("cavity", [[0, .02], [.043, .024], [.046, .07], [.042, .13], [.041, .165], [.044, .195]], PEW_D, mode="sub")]
    return doc("Mass: one turned tapered mug, hollow to a thick floor, with foot beads, a band and a slight lip. Cut: one shallow engraved band. Added: one S-scroll strap handle of tangent ring sectors, swelling into the wall, thumb rest on top, curled scroll below.",
               "tankard", ["mug", "beer mug", "pewter mug"], "surface", [L("Metal", s, .4, 1)], {"Metal": {"material": "pewter", "condition": ["worn"]}}, sock("ale", .15, .082))


def plate_carved():
    disc = turned("disc", [[.108, 0], [.112, .008], [.15, .018], [.16, .026], [.158, .034]], WOOD_P)
    dish = turned("dish", [[0, .014], [.095, .0145], [.112, .019], [.122, .034], [.128, .045]], WOOD_P, mode="sub")
    s = [disc, dish,
         torus("turn1", [0, .034, 0], .132, .0028, WOOD_PD, mode="sub"), torus("turn2", [0, .014, 0], .082, .0025, WOOD_PD, mode="sub"),
         grp("beads", [grp("bead", [ball("b", [0, 0, 0], [.013, .012, .013], WOOD_P)], repeat=rad(64, .149))], at=[0, .033, 0]),
         torus("boss_ring", [0, .014, 0], .062, .0035, WOOD_P),
         grp("leaves", [grp("leaf", [ball("blade", [0, 0, 0], [.026, .012, .048], WOOD_P),
                                     box("vein", [0, .007, 0], [.0028, .006, .038], WOOD_PD, mode="sub")], repeat=rad(8, .032))], at=[0, .015, 0]),
         grp("buds", [grp("bud", [ball("b", [0, 0, 0], [.009, .009, .022], WOOD_P)], repeat=rad(8, .048))], at=[0, .0145, 0], rotate=[0, 22.5, 0]),
         ball("heart", [0, .015, 0], [.022, .012, .022], WOOD_P),
         box("knife_nick", [.162, .036, .02], [.016, .012, .005], WOOD_PD, rotate=[0, 25, 35], mode="sub")]
    return doc("Mass: one turned wooden plate with a shallow dish. Cut: turned rings. Added: beaded rim (one radial repeat), an eight-leaf rosette with veins and buds standing low in the middle.",
               "plate", ["wooden plate", "platter", "dish", "trencher"], "surface", [L("Wood", s, .7)], {"Wood": {"material": "oak", "finish": ["carved"]}})


def jug_glazed():
    body = [[.062, 0], [.068, .012], [.096, .06], [.102, .11], [.088, .17], [.056, .215], [.052, .24], [.064, .285], [.068, .295]]
    s = [turned("body", body, BUFF),
         glaze(body, .175, [(5, .045), (78, .022), (-62, .03), (165, .038)]),
         torus("foot", [0, .012, 0], .065, .007, BUFF),
         torus("lip", [0, .293, 0], .064, .0075, GLAZE),
         # pinched spout toward -x: a drawn-out beak blended into the neck
         grp("spout", [ball("beak", [-.066, .28, 0], [.066, .036, .042], GLAZE, rotate=[0, 0, -20])], blend=.018),
         grp("handle", [arc("strap", .074, .217, .056, .016, -90, 90, .034, GLAZE),
                        box("top_land", [.062, .273, 0], [.028, .016, .034], GLAZE, round=.3, blend=.008),
                        box("low_land", [.066, .161, 0], [.032, .016, .034], GLAZE, round=.3, blend=.008),
                        ball("thumb", [.088, .282, 0], [.028, .016, .030], GLAZE, blend=.012)], blend=.012),
         turned("cavity", [[0, .016], [.055, .02], [.086, .065], [.092, .11], [.078, .17], [.045, .215], [.042, .24], [.054, .285], [.06, .315]], GLAZE, mode="sub"),
         ball("pour", [-.072, .297, 0], [.058, .032, .022], GLAZE, mode="sub", blend=.008)]
    return doc("Mass: one turned round-bellied jug, hollow. Added: pinched spout drawn out of the neck, one broad strap handle with thumb rest, foot and lip beads. Two-tone: brown glaze painted over the buff pot with four uneven runs.",
               "jug", ["pitcher", "ewer", "clay jug", "water jug"], "surface", [L("Stoneware", s, .35)], {"Stoneware": {"material": "stoneware", "finish": ["glazed"]}}, sock("water", .235, .085), setting=("tavern", "kitchen", "home"))


def heart(y):
    """Six upright hearts round the axis at height y (square on its corner plus two discs), to be clipped to the cup."""
    q = [box("point", [0, 0, 0], [.021, .021, .022], PEW, rotate=[0, 0, 45]),
         cyl("lobe_r", [.0074, .0074, 0], .0105, .022, PEW, axis="z"), cyl("lobe_l", [-.0074, .0074, 0], .0105, .022, PEW, axis="z")]
    return grp("hearts", [grp("heart", q, repeat=rad(6, .051))], at=[0, y-.0016, 0])

def goblet_pewter():
    cup = [[.014, .062], [.033, .07], [.046, .086], [.0505, .11], [.0505, .14], [.0515, .165], [.0555, .19]]
    ring_ = lambda n, y: cyl(n, [0, y, 0], radius(cup, y)+.0045, .0055, PEW, round=.3)
    s = [cyl("foot_plate", [0, .0045, 0], .056, .009, PEW, round=.25), cyl("foot_step", [0, .011, 0], .045, .008, PEW, round=.25),
         turned("foot", [[.04, .013], [.027, .019], [.017, .029], [.0145, .04]], PEW),
         turned("stem", [[.0145, .03], [.013, .05], [.015, .068]], PEW),
         ball("knop", [0, .047, 0], [.043, .026, .043], PEW, blend=.003),
         turned("cup", cup, PEW),
         grp("ground", [cyl("band", [0, .1505, 0], .08, .046, "#55595d"), turned("keep", [[r-.0022, h] for r, h in cup], "#55595d", mode="sub")], mode="sub"),
         ring_("ring_lo", .126), ring_("ring_hi", .175),
         grp("relief", [heart(.1505), turned("skin", [[r+.0058, h] for r, h in cup], PEW, mode="intersect")]),
         grp("studs", [grp("stud", [ball("b", [0, 0, 0], .01, PEW)], repeat=rad(6, radius(cup, .1505)))], at=[0, .1505, 0], rotate=[0, 30, 0]),
         turned("cavity", [[0, .08], [.028, .083], [.04, .095], [.046, .113], [.046, .14], [.047, .165], [.0512, .19], [.054, .21]], PEW_D, mode="sub"),
         torus("lip", [0, .189, 0], .0535, .0032, PEW)]
    return doc("Mass: one turned pewter goblet: broad plain foot with one step, short thick stem with a round knop, deep straight tulip cup. Added: a relief band of six upright hearts following the cup, a stud between each pair, between two rings; lip bead.",
               "goblet", ["cup", "wine cup", "pewter cup"], "surface", [L("Metal", s, .4, 1)], {"Metal": {"material": "pewter", "condition": ["worn"]}}, sock("wine", .17, .09), setting=("tavern", "castle"))


def chalice_jewelled():
    cup = [[.016, .128], [.046, .14], [.064, .165], [.069, .2], [.07, .235], [.075, .26]]
    step = lambda n, y0, y1, r: cyl(n, [0, (y0+y1)/2, 0], r, y1-y0, GOLD, round=.12)
    s = [step("step1", 0, .009, .074), step("step2", .008, .018, .064),
         turned("foot", [[.058, .016], [.04, .026], [.02, .04], [.013, .06], [.012, .075]], GOLD),
         grp("foot_beads", [grp("bead", [ball("b", [0, 0, 0], .009, GOLD)], repeat=rad(32, .068))], at=[0, .0095, 0]),
         turned("stem", [[.012, .055], [.011, .1], [.015, .135]], GOLD),
         ball("knop", [0, .088, 0], [.05, .032, .05], GOLD, blend=.003), torus("knop_band", [0, .088, 0], .024, .0035, GOLD),
         torus("ring_lo", [0, .066, 0], .015, .004, GOLD), torus("ring_hi", [0, .112, 0], .015, .004, GOLD),
         turned("cup", cup, GOLD),
         torus("band_lo", [0, .183, 0], .0668, .004, GOLD), torus("band_hi", [0, .231, 0], .07, .004, GOLD),
         grp("collars", [grp("collar", [cyl("c", [0, 0, 0], .016, .012, GOLD, axis="z", round=.3)], repeat=rad(6, .0668))], at=[0, .207, 0]),
         grp("sockets", [grp("seat", [cyl("s", [0, 0, .006], .0112, .008, GOLD_D, axis="z")], repeat=rad(6, .0668))], at=[0, .207, 0], mode="sub"),
         turned("cavity", [[0, .156], [.046, .167], [.062, .2], [.063, .235], [.069, .275]], GOLD_D, mode="sub"),
         torus("lip", [0, .2585, 0], .0712, .0042, GOLD)]
    gem = lambda n, c, turn: grp(n, [grp("g", [ball("stone", [0, 0, .004], [.022, .026, .014], c)], repeat=rad(3, .0668))], at=[0, .207, 0], rotate=[0, turn, 0])
    gems = [gem("red", "#a81c28", 0), gem("blue", "#24459c", 60)]
    return doc("Mass: gold cup with a wide bowl on a knopped stem and a two-step beaded foot. Added: two beads around a jewel band, six gem collars with seats, six cabochon gems (own layer), lip bead.",
               "chalice", ["grail", "gold cup", "jewelled goblet", "treasure cup"], "surface",
               [L("Metal", s, .25, 1), L("Gem", gems, .1)], {"Metal": {"material": "gold", "finish": ["polished"]}, "Gem": {"material": "gemstone", "finish": ["polished"]}},
               sock("wine", .24, .124), setting=("castle", "church", "dungeon"))


def bowl_spoon():
    body = [[.07, 0], [.078, .012], [.115, .04], [.135, .075], [.14, .11]]
    bowl = [turned("body", body, CLAY_R), torus("foot", [0, .009, 0], .073, .007, CLAY_R),
            turned("cavity", [[0, .022], [.07, .028], [.108, .05], [.124, .078], [.129, .125]], CLAY_R, mode="sub"),
            torus("lip", [0, .109, 0], .1345, .0065, CLAY_R),
            torus("throw1", [0, .06, 0], .128, .0025, CLAY_AD, mode="sub"),
            box("chip", [.02, .118, .138], [.02, .012, .012], CLAY_AD, rotate=[20, 30, 35], mode="sub")]
    # spoon: head lies on the floor left of centre, handle leans on the lip at +x
    a, b = [-.022, .036, 0], [.21, .156, 0]
    spoon = [ball("head", [-.045, .037, 0], [.082, .028, .056], WOOD_P, rotate=[0, 0, 12]),
             {"name": "handle", "brush": "cylinder", "from": a, "to": b, "radius": .0085, "color": WOOD_P, "round": 1, "blend": .014},
             ball("grip", [.205, .1535, 0], [.042, .02, .028], WOOD_P, rotate=[0, 0, 27.4], blend=.012),
             ball("scoop", [-.05, .052, 0], [.064, .028, .042], WOOD_PD, rotate=[0, 0, 12], mode="sub")]
    return doc("Mass: wide hollow clay bowl on a foot ring with a rolled lip and one chip. Added: a wooden spoon carved in one piece (hollowed head, tapered neck, swelling grip), head on the floor, handle resting on the lip.",
               "bowl", ["bowl and spoon", "soup bowl", "porridge bowl", "clay bowl"], "surface",
               [L("Clay", bowl, .75), L("Wood_spoon", [grp("spoon", spoon, rotate=[0, -140, 0])], .7)], {"Clay": {"material": "terracotta", "condition": ["chipped"]}, "Wood_spoon": {"material": "lumber"}},
               sock("stew", .075, .24), {"spoon": {"layers": ["Wood_spoon"], "joint": "loose"}}, setting=("tavern", "kitchen", "home"))


def amphora():
    body = [[.1, 0], [.11, .03], [.17, .14], [.215, .28], [.228, .39], [.21, .47], [.16, .535], [.09, .575], [.078, .63], [.082, .68], [.105, .72]]
    s = [turned("body", body, CLAY_A), torus("foot", [0, .025, 0], .105, .018, CLAY_A),
         torus("ridge", [0, .525, 0], .166, .01, CLAY_A, blend=.008),
         torus("neck_ring", [0, .665, 0], .082, .007, CLAY_A, blend=.005),
         torus("lip", [0, .718, 0], .098, .017, CLAY_A, blend=.006),
         grp("handle", [arc("loop", .128, .598, .068, .024, -30, 100, .052, CLAY_A),
                        box("top_land", [.096, .663, 0], [.05, .026, .052], CLAY_A, round=.4, blend=.012),
                        {"name": "low_land", "brush": "cylinder", "from": [.187, .564, 0], "to": [.168, .515, 0], "radius": .016, "color": CLAY_A, "round": 1, "blend": .02}],
             blend=.022, mirror="x"),
         turned("cavity", [[0, .035], [.085, .045], [.15, .15], [.192, .28], [.203, .39], [.186, .465], [.138, .52], [.066, .575], [.056, .63], [.06, .68], [.084, .76]], CLAY_AD, mode="sub"),
         box("chip", [.04, .736, .11], [.055, .045, .04], CLAY_AD, rotate=[30, 25, 40], mode="sub"),
         torus("throw1", [0, .2, 0], .195, .0035, CLAY_AD, mode="sub"), torus("throw2", [0, .44, 0], .222, .0035, CLAY_AD, mode="sub")]
    return doc("Mass: one turned swelling clay body on a small foot, hollow, with a flaring lip. Added: ridge at the shoulder, neck ring, two strap handles (one, mirrored) from neck to shoulder. Cut: throwing lines, a chip at the lip.",
               "amphora", ["two handled jar", "vase", "urn", "clay jar", "pot"], "ground", [L("Clay", s, .8)], {"Clay": {"material": "terracotta", "condition": ["chipped"]}},
               sock("oil", .52, .27), setting=("harbour", "market", "ruins", "kitchen"))


def crock_lidded():
    body = [[.135, 0], [.15, .015], [.172, .09], [.18, .18], [.172, .27], [.145, .325], [.135, .345], [.145, .372]]
    pot = [turned("body", body, CREAM), glaze(body, .235, [(-12, .05), (48, .025), (-78, .032), (172, .045)], run_r=.017),
           torus("shoulder", [0, .322, 0], .147, .007, GLAZE, blend=.006),
           torus("lip", [0, .368, 0], .14, .0125, GLAZE, blend=.004),
           grp("lug", [arc("loop", .172, .275, .033, .018, -90, 90, .042, GLAZE),
                       box("top_land", [.158, .308, 0], [.035, .018, .042], GLAZE, round=.4, blend=.01),
                       box("low_land", [.17, .242, 0], [.028, .018, .042], GLAZE, round=.4, blend=.01)], blend=.014, mirror="x"),
           turned("cavity", [[0, .025], [.125, .033], [.152, .09], [.16, .18], [.151, .27], [.125, .325], [.116, .345], [.126, .4]], GLAZE, mode="sub")]
    lid = [turned("dome", [[.148, .374], [.15, .388], [.128, .398], [.095, .42], [.045, .434], [.028, .438]], GLAZE),
           cyl("flange", [0, .362, 0], .114, .03, GLAZE),
           torus("rim", [0, .384, 0], .141, .01, GLAZE),
           turned("knob", [[.024, .43], [.018, .446], [.034, .462], [.03, .478], [0, .486]], GLAZE, blend=.008),
           torus("ring", [0, .412, 0], .108, .0035, "#5e2c14", mode="sub"),
           turned("hollow", [[0, .34], [.096, .345], [.1, .37], [.09, .398], [0, .418]], GLAZE, mode="sub")]
    return doc("Mass: fat turned stoneware pot, hollow, cream below and brown glaze above with four uneven runs, two small strap lugs (one, mirrored). Lid (own layer, loose): domed with a rim, inner flange and turned knob.",
               "crock", ["pot", "jar", "stoneware pot", "pickle jar", "lidded pot"], "ground",
               [L("Stoneware", pot, .35), L("Stoneware_lid", lid, .3)], {"Stoneware": {"material": "stoneware", "finish": ["glazed"]}, "Stoneware_lid": {"material": "stoneware", "finish": ["glazed"]}},
               parts={"lid": {"layers": ["Stoneware_lid"], "joint": "loose"}}, setting=("kitchen", "tavern", "home", "market"))


ALL = [(tankard, "props/tableware"), (plate_carved, "props/tableware"), (jug_glazed, "props/tableware"), (goblet_pewter, "props/tableware"),
       (bowl_spoon, "props/tableware"), (chalice_jewelled, "props/treasure"), (amphora, "props/containers"), (crock_lidded, "props/containers")]

if __name__ == "__main__":
    for f, cat in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        p = ROOT/"fantasy"/cat/f.__name__/"candidates"/({"tankard": "c02.json", "goblet_pewter": "c03.json"}.get(f.__name__, "c01.json"))
        p.write_text(json.dumps(f(), indent=1))
        print(f.__name__)
