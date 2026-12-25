"""Home, school and play. python tools/designs/ev_30.py [id ...] [cNN]. Also writes each type.json."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from ev_24 import *
from ev_20 import lat

WHITE, DK, GREY, CHROME = "#f2f5f7", "#30353c", "#9aa4ad", "#d3dbe2"
RED, BLUE, YEL, GRN, ORG, PINK, PUR = "#e8453c", "#2f7fd6", "#ffd23c", "#3fae5a", "#ff8a1f", "#ff7fb0", "#8a4fd0"
def wedge(n, a0, a1, R, h, c, y=0):
    """Sector about Y between azimuths a0..a1 (+X toward -Z), a cutter for intersect."""
    half = lambda nm, a, **k: grp(nm, [box("h", [2*R, y, 0], [4*R, h, 4*R], c)], rotate=[0, a, 0], **k)
    return grp(n, [half("from", a0+90), half("to", a1-90, mode="intersect")])
def sectors(n, body, angles, R, h, c, y=0):
    """`body` shapes, kept only inside the sectors (angle pairs)."""
    return grp(n, [grp("body", body), grp("keep", [wedge(f"w{i}", a, b, R, h, c, y) for i, (a, b) in enumerate(angles)], mode="intersect")])
def stroke(n, p, q, r, z, c): return rod(n, [p[0], p[1], z], [q[0], q[1], z], r, c, round=.5)

R = {
 "dishwasher": ("kitchen", 1.15, "White dishwasher with its door folded down and a rack of plates pulled out.", ["dish washer"], H),
 "dryer": ("household", 1.14, "White tumble dryer with a big round dark door, coloured laundry inside and a vent grille.", ["tumble dryer", "clothes dryer"], H),
 "blender": ("kitchen", .43, "Blender: red motor base with a knob, glass jug with blades, lid and handle.", ["mixer", "smoothie maker"], H),
 "hair_dryer": ("household", .25, "Pink hair dryer with a nozzle, air vents and a handle.", ["hairdryer", "blow dryer"], H),
 "faucet": ("household", .30, "Chrome tap with a curved spout and a red and a blue handle.", ["tap", "water tap"], H),
 "printer": ("tech", .46, "Desktop printer with paper standing in the back and a printed sheet in the front tray.", ["print", "copier"], T),
 "typewriter": ("tech", .42, "Old mint typewriter with round keys, a roller and a sheet of paper.", ["type writer"], T),
 "wrench": ("tools", .30, "Steel open-ended wrench with a ring at the other end.", ["spanner"], T),
 "paintbrush": ("tools", .28, "Paintbrush with a wooden handle, metal ferrule and bristles dipped in blue.", ["paint brush", "brush"], T),
 "paint_roller": ("tools", .42, "Paint roller with a fluffy roll, bent wire and grip.", ["roller"], T),
 "eraser": ("household", .08, "Pink and blue rubber eraser with slanted ends and a paper sleeve.", ["rubber"], H),
 "stapler": ("household", .17, "Red stapler with a hinged top arm.", ["staples"], H),
 "paperclip": ("household", .166, "Silver wire paper clip, modelled large.", ["paper clip", "clip"], H),
 "glue_bottle": ("household", .18, "White school glue bottle with an orange twist cap.", ["glue"], H),
 "chalkboard": ("furniture", 1.5, "Green chalkboard on a wooden stand with a chalk drawing of a sun and a house, and a ledge with chalk.", ["blackboard", "chalk board"], H),
 "easel": ("furniture", 1.6, "Wooden easel holding a canvas with a painted flower.", ["painting stand", "art stand"], H),
 "puzzle": ("toys", .40, "Four joined jigsaw pieces in bright colours on a board.", ["jigsaw", "jigsaw puzzle"], H),
 "dollhouse": ("toys", .72, "Open-fronted dollhouse with a red roof and four furnished rooms.", ["doll house", "dolls house"], H),
 "puppet": ("toys", .48, "Hand puppet with a smiling head and two arms, on a wooden stand.", ["hand puppet", "glove puppet"], H),
 "magic_wand": ("toys", .40, "Magic wand with a purple and white stick and a golden star tip.", ["wand", "fairy wand"], H),
 "boomerang": ("toys", .40, "Wooden boomerang with coloured stripes.", ["boomarang"], H),
 "frisbee": ("toys", .27, "Orange flying disc with a raised rim.", ["frisbee", "flying disk"], H),
 "dartboard": ("toys", .46, "Dartboard with coloured rings and three darts stuck in it.", ["darts", "dart board"], H),
 "volleyball": ("toys", .25, "Volleyball with yellow and blue bands.", ["volley ball"], H),
 "medal": ("decor", .24, "Gold medal with a star on a red and blue ribbon.", ["gold medal", "award", "prize"], H),
 "flagpole": ("garden", 3.0, "Tall pole with a golden knob and a plain orange flag.", ["flag", "flag pole"], H),
 "playpen": ("furniture", 1.05, "Square playpen with railings and a soft mat.", ["play pen", "baby pen"], H),
 "stroller": ("furniture", 1.05, "Blue baby stroller with a hood, four wheels and a handle.", ["pram", "buggy", "pushchair", "baby carriage"], H),
 "astronaut": ("people", 1.25, "Astronaut figure in a white suit with a helmet, gold visor and backpack.", ["spaceman", "cosmonaut"], H),
 "swimsuit": ("clothing", .80, "One-piece swimsuit on a hanger.", ["swimming costume", "bathing suit"], H),
 "sweater": ("clothing", .80, "Striped knitted sweater on a hanger.", ["jumper", "pullover"], H),
}

def dishwasher():
    w = WHITE
    case = [span("case", -.30, .30, .03, .85, -.28, .26, w, round=.05), span("cavity", -.265, .265, .13, .72, -.23, .4, GREY, mode="sub"),
            span("panel", -.29, .29, .74, .83, .25, .275, "#c5ced6", round=.1), box("display", [-.12, .785, .276], [.12, .04, .012], DK),
            *[cyl(f"b{i}", [.08+i*.07, .785, .275], .018, .02, BLUE, axis="z", round=.2) for i in range(3)], box("foot", [.24, .02, .2], [.06, .04, .06], DK, mirror="x"), box("foot_b", [.24, .02, -.22], [.06, .04, .06], DK, mirror="x")]
    door = [span("leaf", -.29, .29, .075, .12, .25, .83, w, round=.15), span("liner", -.25, .25, .11, .128, .29, .78, "#c3ccd4", round=.2), rod("handle", [-.2, .085, .845], [.2, .085, .845], .018, DK),
            box("stem", [.18, .09, .83], [.03, .03, .05], DK, mirror="x")]
    rack = [*[rod(f"run{i}", [x, .21, -.2], [x, .21, .56], .012, CHROME) for i, x in enumerate((-.24, -.12, 0, .12, .24))],
            *[rod(f"cross{i}", [-.24, .21, z], [.24, .21, z], .012, CHROME) for i, z in enumerate((-.2, .18, .37, .56))],
            rod("rim_f", [-.24, .31, .56], [.24, .31, .56], .012, CHROME), rod("rim_s", [.24, .31, -.2], [.24, .31, .56], .012, CHROME, mirror="x"),
            rod("post", [.24, .21, .56], [.24, .31, .56], .012, CHROME, mirror="x"), rod("post_b", [.24, .21, -.2], [.24, .31, -.2], .012, CHROME, mirror="x"),
            rod("glide", [.24, .21, 0], [.275, .21, 0], .012, CHROME, mirror="x")]
    plates = [grp(f"p{i}", [cyl("d", [0, 0, 0], .14, .025, "#8fd0f0" if i % 2 else "#ffb0a0", axis="z"), cyl("hollow", [0, 0, .016], .095, .012, "#ffffff", axis="z", mode="sub")], at=[0, .35, z]) for i, z in enumerate((.25, .34, .43, .52))]
    return mk(R, "dishwasher", [P("steel", case), P("steel", door, "door"), P("steel", rack, "rack"), P("ceramic", plates, "plates")],
              parts={"door": part(["Steel_door"], "hinge", [0, .1, .26], [1, 0, 0]), "rack": part(["Steel_rack", "Ceramic_plates"], "slide", [0, .21, .1], [0, 0, 1])}, hollow=("Steel",), setting=("kitchen",))

def dryer():
    w = WHITE
    case = [span("case", -.30, .30, .03, .85, -.28, .28, w, round=.06), cyl("drum_hole", [0, .42, .2], .215, .34, "#77828c", axis="z", mode="sub"),
            box("foot", [.24, .025, .22], [.07, .05, .07], DK, mirror="x"), box("foot_b", [.24, .025, -.22], [.07, .05, .07], DK, mirror="x"),
            span("panel", -.29, .29, .70, .83, .27, .29, "#3f4a56", round=.1), cyl("knob", [-.14, .765, .30], .052, .05, CHROME, axis="z", round=.2), span("mark", -.147, -.133, .775, .812, .31, .33, RED),
            *[cyl(f"b{i}", [.07+i*.07, .765, .29], .02, .025, c, axis="z") for i, c in enumerate((GRN, YEL, RED))],
            grp("vent", [box("slot", [0, 0, .28], [.3, .016, .05], "#5b6670", mode="sub")], at=[0, .12, 0], mode="sub", repeat=lin(1, 3, 1, 0, .038, 0))]
    wash = [ball(f"c{i}", [x, y, z], d, c) for i, (x, y, z, d, c) in enumerate(((-.09, .29, .14, .17, RED), (.08, .28, .15, .16, YEL), (-.01, .33, .12, .17, BLUE), (.12, .36, .1, .13, GRN), (-.13, .37, .1, .12, PINK)))]
    swing = lambda n, kids: [grp(n, kids, at=[-.25, .42, .30], rotate=[0, -105, 0])]
    door = swing("leaf", [arc("rim", [.25, 0, 0], .25, .185, .06, "#59636e", round=.3), span("catch", .47, .52, -.04, .04, -.02, .03, CHROME), span("lug", -.015, .03, -.05, .05, -.03, .02, CHROME)])
    glass = swing("pane", [cyl("glass", [.25, 0, .005], .195, .022, "#7fa8c4", axis="z", round=.3)])
    return mk(R, "dryer", [P("steel", case), P("cotton", wash), P("steel", door, "door"), P("clear_glass", glass, "door")],
              parts={"door": part(["Steel_door", "Clear_glass_door"], "hinge", [-.24, .42, .29], [0, 1, 0])}, hollow=("Steel",))

def blender():
    base = [lat("base", [(.105, 0), (.11, .02), (.085, .12), (.08, .135)], RED), cyl("foot", [0, .008, 0], .112, .016, DK), cyl("collar", [0, .14, 0], .072, .03, DK),
            cyl("knob", [0, .065, .095], .032, .045, CHROME, axis="z", round=.2), box("mark", [0, .083, .118], [.008, .022, .008], DK)]
    jug = [lat("jug", [(.065, .145), (.092, .35), (.094, .36)], "#cfeefa"), lat("in", [(.052, .165), (.082, .37)], "#cfeefa", mode="sub"),
           arc("handle", [.092, .26, 0], .072, .046, .026, "#cfeefa", clip=(0, .1, -.1, .1))]
    steel = [cyl("hub", [0, .172, 0], .014, .04, CHROME), *[box(f"blade{i}", [0, .185+i*.012, 0], [.095, .007, .02], CHROME, rotate=[0, 40+i*90, 16]) for i in range(2)]]
    lid = [cyl("lid", [0, .372, 0], .098, .032, DK, round=.2), cyl("cap", [0, .40, 0], .038, .03, RED, round=.2)]
    return mk(R, "blender", [P("plastic", base), P("clear_glass", jug), P("steel", steel), P("plastic", lid, "lid")], parts={"lid": part(["Plastic_lid"], "loose")}, setting=("kitchen",))

def hair_dryer():
    b = [cyl("barrel", [0, .19, 0], .056, .15, PINK, axis="x", round=.3), lathe("nozzle", [0, .19, 0], [[.032, -.135], [.048, -.075]], PINK)]
    b = [b[0], cyl("neck", [.092, .19, 0], .042, .04, DK, axis="x"), box("nozzle", [.128, .19, 0], [.05, .052, .08], DK, round=.3), box("mouth", [.16, .19, 0], [.05, .028, .058], "#111418", mode="sub"),
         cyl("back", [-.078, .19, 0], .048, .025, CHROME, axis="x", round=.3), *[box(f"v{i}", [-.092, .19+y, 0], [.02, .008, .07], DK, mode="sub") for i, y in enumerate((-.02, 0, .02))],
         rod("handle", [-.015, .16, 0], [-.05, .015, 0], .027, PINK, round=.4), cyl("foot", [-.052, .011, 0], .032, .022, DK, round=.3), box("switch", [.006, .11, 0], [.02, .04, .026], YEL, rotate=[0, 0, -13], round=.3)]
    return mk(R, "hair_dryer", [P("plastic", b)], mount="held", setting=("home", "bath"))

def faucet():
    b = [cyl("plate", [0, .012, 0], .065, .024, CHROME, round=.3), cyl("column", [0, .10, 0], .032, .17, CHROME, round=.2), rod("bridge", [-.085, .09, 0], [.085, .09, 0], .022, CHROME),
         grp("bend", [arc("u", [0, 0, 0], .085, .041, .044, CHROME, clip=(-.1, .1, 0, .1))], at=[0, .185, .063], rotate=[0, 90, 0]),
         cyl("spout", [0, .165, .126], .022, .05, CHROME), cyl("tip", [0, .134, .126], .028, .022, CHROME, round=.2), cyl("bore", [0, .12, .126], .016, .03, DK, mode="sub")]
    hand = []
    for n, x, c in (("hot", -.095, RED), ("cold", .095, BLUE)):
        hand += [cyl(n+"_stem", [x, .105, 0], .024, .045, CHROME), cyl(n+"_hub", [x, .143, 0], .02, .032, c, round=.3), rod(n+"_a", [x-.042, .15, 0], [x+.042, .15, 0], .012, c), rod(n+"_b", [x, .15, -.042], [x, .15, .042], .012, c)]
    return mk(R, "faucet", [P("steel", b+hand)], mount="surface", sockets={"spout": {"for": "water", "at": [0, .123, .126], "dir": [0, -1, 0], "size": .03}}, setting=("home", "bath"))

def printer():
    c, lid = "#e6eaee", "#4a5663"
    b = [span("body", -.23, .23, 0, .17, -.15, .15, c, round=.15), span("top", -.232, .232, .14, .19, -.152, .10, lid, round=.2), span("slot", -.17, .17, .045, .085, .06, .3, DK, mode="sub"),
         span("tray", -.16, .16, .03, .048, .08, .23, lid, round=.1), span("screen", .09, .19, .10, .135, .14, .158, BLUE), *[cyl(f"b{i}", [-.18+i*.045, .115, .15], .013, .016, col, axis="z") for i, col in enumerate((GRN, YEL))],
         box("support", [0, .21, -.135], [.34, .12, .018], lid, rotate=[-16, 0, 0], round=.2)]
    paper = [box("back", [0, .265, -.128], [.27, .19, .008], "#ffffff", rotate=[-16, 0, 0]), span("out", -.135, .135, .046, .056, .08, .25, "#ffffff"),
             span("pic_sky", -.09, .09, .052, .059, .16, .23, "#7fc4f0"), span("pic_hill", -.09, .09, .052, .060, .205, .23, GRN), ball("pic_sun", [.05, .056, .178], [.03, .008, .03], YEL)]
    return mk(R, "printer", [P("plastic", b), P("paper", paper)], mount="surface", setting=("office",))

def typewriter():
    c, dk = "#4fbfa8", "#2b3036"
    body = [span("base", -.18, .18, 0, .055, -.14, .15, c, round=.25), span("back", -.17, .17, .03, .13, -.14, .0, c, round=.25),
            span("well", -.12, .12, .10, .2, -.075, .02, "#2f8f7e", mode="sub"), box("deck", [0, .045, .07], [.34, .035, .17], c, rotate=[17, 0, 0], round=.2)]
    keys = []
    for r, (z, y, n) in enumerate(((.035, .082, 8), (.078, .070, 9), (.121, .058, 8))):
        keys.append(grp(f"row{r}", [cyl("stem", [0, -.012, 0], .006, .03, dk), cyl("key", [0, .004, 0], .015, .014, "#f7f2e2", round=.3)], at=[0, y, z], repeat=lin(n, 1, 1, .034, 0, 0)))
    keys.append(span("space", -.09, .09, .045, .064, .142, .163, dk, round=.4))
    roll = [cyl("platen", [0, .15, -.09], .032, .36, dk, axis="x"), cyl("knob", [.195, .15, -.09], .028, .035, CHROME, axis="x", round=.3, mirror="x"),
            box("arm", [.15, .125, -.09], [.02, .05, .03], CHROME, mirror="x"), rod("lever", [-.18, .16, -.09], [-.22, .21, -.04], .008, CHROME)]
    paper = [box("sheet", [0, .235, -.11], [.22, .19, .007], "#fbf9ef", rotate=[-8, 0, 0]), *[box(f"l{i}", [-.01 if i == 2 else 0, .295-i*.028, -.114+i*.004], [.12 if i == 2 else .16, .009, .007], "#8d8f94", rotate=[-8, 0, 0]) for i in range(3)]]
    return mk(R, "typewriter", [P("enamel", body), P("plastic", keys), P("steel", roll), P("paper", paper)], mount="surface", setting=("office",))

def wrench():
    s, d = CHROME, "#8d979f"
    b = [span("shank", -.09, .09, 0, .018, -.02, .02, s, round=.2), span("groove", -.065, .065, .013, .03, -.008, .008, d, mode="sub"),
         grp("jaw", [cyl("o", [0, .01, 0], .05, .02, s, round=.1), box("gap", [.035, .01, 0], [.07, .05, .038], s, mode="sub")], at=[.115, 0, 0], rotate=[0, 18, 0]),
         grp("ring", [cyl("o", [0, .01, 0], .038, .02, s, round=.1), cyl("i", [0, .01, 0], .021, .05, s, mode="sub")], at=[-.115, 0, 0]),
         ]
    return mk(R, "wrench", [P("steel", b)], mount="surface", setting=("workshop",))

def paintbrush():
    w = [rod("handle", [-.14, .016, 0], [.0, .016, 0], .012, "#e59a3c", round=.5), span("broad", -.03, .025, .006, .026, -.022, .022, "#e59a3c", round=.3), cyl("hang", [-.125, .016, 0], .006, .06, "#8a5a2c", mode="sub")]
    m = [span("ferrule", .015, .06, .002, .030, -.033, .033, CHROME, round=.1), *[span(f"crimp{i}", x, x+.005, .026, .04, -.04, .04, "#8d979f", mode="sub") for i, x in enumerate((.026, .046))]]
    br = [span("hair", .055, .105, .004, .028, -.032, .032, "#4a3320", round=.2), span("paint", .095, .14, .003, .029, -.033, .033, BLUE, round=.5),
          grp("lines", [box("g", [0, .03, 0], [.09, .008, .0035], "#2f2013", mode="sub")], mode="sub", at=[.09, 0, 0], repeat=lin(1, 1, 5, 0, 0, .011))]
    return mk(R, "paintbrush", [P("wood", w), P("steel", m), P("hair", br)], mount="held", setting=("workshop", "school"))

def paint_roller():
    fl = [cyl("roll", [0, .34, 0], .055, .23, BLUE, axis="x", round=.25), *[cyl(f"end{i}", [s*.12, .34, 0], .04, .016, WHITE, axis="x") for i, s in enumerate((-1, 1))]]
    wire = [rod("axle", [-.11, .34, 0], [.15, .34, 0], .009, CHROME), rod("down", [.147, .34, 0], [.147, .24, 0], .009, CHROME), rod("in", [.15, .243, 0], [0, .20, 0], .009, CHROME), rod("neck", [0, .205, 0], [0, .14, 0], .009, CHROME)]
    grip = [rod("grip", [0, .15, 0], [0, .016, 0], .024, RED, round=.4), cyl("collar", [0, .148, 0], .03, .022, DK), cyl("butt", [0, .014, 0], .029, .028, DK, round=.3)]
    return mk(R, "paint_roller", [P("felt", fl), P("steel", wire), P("plastic", grip)], mount="held", setting=("workshop", "home"))

def eraser():
    def slant_(x, c): return box("cut", [x, .02, 0], [.03, .08, .08], c, mode="sub", rotate=[0, 0, -35])
    b = [grp("pink", [span("b", -.04, .012, 0, .022, -.017, .017, PINK, round=.15), slant_(-.047, PINK)]),
         grp("blue", [span("b", .012, .04, 0, .022, -.017, .017, BLUE, round=.15), slant_(.047, BLUE)])]
    return mk(R, "eraser", [P("rubber", b), P("paper", [span("sleeve", -.018, .02, -.0, .0232, -.0182, .0182, WHITE, round=.1), span("line", -.008, .01, .02, .024, -.0188, .0188, GRN)])], mount="surface", setting=("school", "office"))

def stapler():
    base = [span("base", -.085, .085, 0, .016, -.022, .022, DK, round=.3), span("anvil", .035, .072, .012, .021, -.012, .012, CHROME), span("pivot", -.08, -.052, .01, .05, -.02, .02, RED, round=.3)]
    arm = [grp("arm", [span("top", -.005, .175, -.002, .028, -.022, .022, RED, round=.5), span("mag", .012, .165, -.014, .004, -.015, .015, CHROME, round=.1), span("nose", .14, .178, -.014, .02, -.02, .02, RED, round=.3)], at=[-.078, .043, 0], rotate=[0, 0, 7])]
    return mk(R, "stapler", [P("plastic", base), P("plastic", arm, "arm"), ], parts={"arm": part(["Plastic_arm"], "hinge", [-.07, .042, 0], [0, 0, 1])}, mount="surface", setting=("office", "school"))

def paperclip():
    # 3.3 cm really, built five times life size; designed larger still (spans about .48) and shrunk as one group
    c, r = CHROME, .018
    bend = lambda n, x, y, ro, right: arc(n, [x, y, 0], ro+r, ro-r, 2*r, c, clip=(0, 1, -1, 1) if right else (-1, 0, -1, 1), round=.4)
    bar = lambda n, x0, x1, y: span(n, x0, x1, y-r, y+r, -r, r, c, round=.5)
    b = [bar("a", -.24, .22, .25), bend("r1", .22, .125, .125, True), bar("b", -.22, .22, 0), bend("l1", -.22, .10, .10, False), bar("c", -.22, .16, .20), bend("r2", .16, .13, .07, True), bar("d", -.14, .16, .06)]
    about, tg, ls = mk(R, "paperclip", [P("steel", [grp("flat", b, at=[0, .018, 0], rotate=[-90, 0, 0])])], mount="surface", setting=("office", "school"))
    tg["scale"] = 5
    return about, tg, [{**l, "shapes": [grp("small", l["shapes"], size=.24)]} for l in ls]

def glue_bottle():
    b = [lat("bottle", [(.038, 0), (.043, .012), (.043, .10), (.02, .132), (.018, .142)], WHITE)]
    lab = [ring("label", .025, .085, .0445, .04, PUR), ball("drop", [0, .05, .044], [.026, .026, .008], WHITE), grp("tip_", [box("t", [0, 0, 0], [.016, .016, .007], WHITE, rotate=[0, 0, 45])], at=[0, .061, .0445])]
    cap = [cyl("ring", [0, .147, 0], .023, .016, PUR), lat("tip", [(.019, .153), (.006, .185)], PUR), cyl("end", [0, .187, 0], .008, .007, YEL)]
    return mk(R, "glue_bottle", [P("plastic", b), P("paper", lab), P("plastic", cap, "cap")], parts={"cap": part(["Plastic_cap"], "loose")}, mount="surface", setting=("school", "home"))

def chalkboard():
    wood, chalk = "#c98a44", "#f4f6ee"
    frame = [span("frame", -.62, .62, .55, 1.45, -.03, .03, wood, round=.08), span("open", -.56, .56, .61, 1.39, .005, .2, wood, mode="sub"),
             grp("leg", [rod("l", [.56, .0, .22], [.56, 1.0, 0], .03, wood), rod("lb", [.56, 0, -.22], [.56, 1.0, 0], .03, wood), rod("tie", [.56, .2, -.176], [.56, .2, .176], .02, wood)], mirror="x"),
             rod("bar", [-.56, .2, 0], [.56, .2, 0], .022, wood), rod("bar_c", [-.56, .2, .176], [-.56, .2, -.176], .02, wood), span("ledge", -.6, .6, .55, .58, .02, .11, wood)]
    board = [span("slate", -.57, .57, .6, 1.40, -.01, .012, "#2f6b4f")]
    z, t = .016, .014
    seg = lambda n, p, q, c=chalk: stroke(n, p, q, t, z, c)
    house = [seg(f"h{i}", p, q) for i, (p, q) in enumerate((((-.42, .70), (-.08, .70)), ((-.42, .70), (-.42, .98)), ((-.08, .70), (-.08, .98)), ((-.46, .97), (-.04, .97)), ((-.46, .97), (-.25, 1.20)), ((-.04, .97), (-.25, 1.20)),
             ((-.29, .70), (-.29, .84)), ((-.19, .70), (-.19, .84)), ((-.29, .84), (-.19, .84)), ((-.5, .70), (.5, .70))))]
    sun = [cyl("sun", [.27, 1.15, .012], .09, .01, YEL, axis="z"), *[stroke(f"r{i}", (.27+.12*math.cos(i*math.tau/8), 1.15+.12*math.sin(i*math.tau/8)), (.27+.19*math.cos(i*math.tau/8), 1.15+.19*math.sin(i*math.tau/8)), t, z, YEL) for i in range(8)]]
    stick = [rod(f"c{i}", [x, .598, .07], [x+.13, .598, .07], .019, c) for i, (x, c) in enumerate(((-.3, chalk), (-.08, PINK), (.14, YEL)))]
    return mk(R, "chalkboard", [P("lumber", frame), P("slate", board), P("plaster", house+sun+stick)], setting=("school",))

def easel():
    wood = "#d39a54"
    w = [rod("fl", [-.45, 0, .22], [-.08, 1.55, 0], .028, wood), rod("fr", [.45, 0, .22], [.08, 1.55, 0], .028, wood), rod("back", [0, 0, -.5], [0, 1.5, -.01], .028, wood),
         span("top", -.14, .14, 1.50, 1.57, -.04, .04, wood, round=.2), span("ledge", -.45, .45, .58, .63, .08, .23, wood, round=.1), rod("cross", [-.33, .5, .149], [.33, .5, .149], .022, wood)]
    def t(n, shapes): return grp(n, shapes, at=[0, .97, .135], rotate=[-8, 0, 0])
    canvas = [t("canvas", [box("c", [0, 0, 0], [.80, .70, .05], "#fbf8ee", round=.05)])]
    paint = [t("art", [box("sky", [0, .07, .028], [.70, .46, .006], "#9fd8f5"), box("grass", [0, -.23, .03], [.70, .16, .008], GRN), box("stem", [0, -.08, .033], [.035, .26, .008], "#2f7a34"),
             ball("leaf", [.06, -.1, .033], [.12, .05, .012], "#2f7a34"), *[cyl(f"p{i}", [.09*math.cos(i*math.tau/6), .09+.09*math.sin(i*math.tau/6), .033], .06, .01, RED, axis="z") for i in range(6)],
             cyl("mid", [0, .09, .038], .058, .012, YEL, axis="z"), cyl("sun", [-.24, .2, .032], .065, .008, YEL, axis="z")])]
    return mk(R, "easel", [P("lumber", w), P("canvas", canvas+paint)], setting=("school", "workshop"))

def puzzle():
    cols = (RED, BLUE, YEL, GRN); s, g, k = .17, .006, .045
    # seams between quadrants: (dx, dz) of each knob centre and which quadrant owns it
    knobs = [((0, -s/2-.0), 0, 1, (1, 0)), ((s/2, 0), 1, 3, (0, 1)), ((0, s/2), 3, 2, (-1, 0)), ((-s/2, 0), 2, 0, (0, -1))]
    quad = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    pieces = []
    for i, (sx, sz) in enumerate(quad):
        sh = [span("sq", sx*s/2-s/2+g/2, sx*s/2+s/2-g/2, .012, .048, sz*s/2-s/2+g/2, sz*s/2+s/2-g/2, cols[i], round=.06)]
        add, sub = [], []
        for (kx, kz), a, b, (dx, dz) in knobs:
            x, z = kx+dx*.032, kz+dz*.032
            if i == a: add.append(cyl(f"k{a}{b}", [x, .03, z], k-g/2, .036, cols[i], round=.06))
            if i == b: sub.append(cyl(f"h{a}{b}", [x, .03, z], k+g/2, .1, cols[i], mode="sub"))
        pieces.append(grp(f"piece{i}", sh+sub+add))
    board = [span("board", -.19, .19, 0, .015, -.19, .19, "#d9b98a", round=.08)]
    return mk(R, "puzzle", [P("cardboard", board), P("plywood", pieces)], mount="surface", setting=("home", "school"))

def dollhouse():
    w, roof, inner = "#ffc9d8", "#d8453a", "#fff1d0"
    shell = [span("case", -.30, .30, 0, .44, -.15, .15, w, round=.02),
             *[span(f"room{i}{j}", x0, x0+.27, y0, y0+.19, -.125, .3, c, mode="sub") for i, (x0, y0, c) in enumerate(((-.28, .02, "#bfe6f5"), (.01, .02, "#fff0a8"), (-.28, .23, "#d7f0c0"), (.01, .23, "#e3d0f5"))) for j in (0,)],
             ]
    tri = grp("gable", [box("b", [0, .545, 0], [.62, .21, .30], w), *[grp(f"c{s}", [box("k", [0, .5, 0], [2, 1, 1], w)], at=[s*.155, .545, 0], rotate=[0, 0, -s*34], mode="sub") for s in (-1, 1)],
                        cyl("win", [0, .52, .15], .05, .04, "#4f8fc0", axis="z", mode="sub")])
    rf = [box(f"roof{s}", [s*.166, .555, 0], [.40, .036, .35], roof, rotate=[0, 0, -s*34]) for s in (-1, 1)] + [span("chimney", .15, .22, .50, .67, -.09, -.02, "#b5523a")]
    def chair(n, x, y, c): return [span(n+"s", x-.035, x+.035, y+.035, y+.055, -.06, .02, c), span(n+"l", x-.03, x+.03, y-.002, y+.04, -.055, .015, c), span(n+"b", x-.035, x+.035, y+.05, y+.11, -.065, -.045, c)]
    furn = [span("bed", -.26, -.10, .018, .07, -.125, .0, BLUE), span("quilt", -.23, -.10, .06, .085, -.12, .005, RED), span("pil", -.26, -.215, .065, .095, -.11, -.01, WHITE), span("head", -.275, -.255, .02, .13, -.125, .0, "#9a5a2c"),
            span("table", .08, .20, .085, .10, -.08, .04, "#b9763c"), rod("tleg", [.14, .018, -.02], [.14, .09, -.02], .016, "#b9763c"), *chair("ch", .235, .02, ORG),
            *chair("sofa", -.19, .23, RED), *chair("sofa2", -.12, .23, RED), rod("lamp", [-.045, .228, -.07], [-.045, .33, -.07], .008, DK), ball("shade", [-.045, .34, -.07], .055, YEL),
            span("tub", .06, .22, .228, .29, -.11, .0, WHITE, round=.3), span("tubin", .075, .205, .25, .32, -.095, -.015, "#8fd0f0", mode="sub")]
    return mk(R, "dollhouse", [P("lumber", shell+[tri]), P("wood", rf, "roof"), P("plastic", furn)], setting=("home",))

def puppet():
    skin, hair, shirt = "#f7c79a", "#e0701f", "#3f8fd6"
    stand = [cyl("foot", [0, .015, 0], .10, .03, "#b9763c", round=.2), cyl("peg", [0, .09, 0], .018, .14, "#b9763c")]
    body = [lat("glove", [(.082, .10), (.07, .18), (.055, .27), (.03, .29)], shirt), lat("in", [(.07, .08), (.035, .14), (0, .16)], "#24598f", mode="sub"),
            ring("hem", .10, .125, .088, .07, YEL), *[ball(f"dot{i}", [0, y, z], .022, YEL) for i, (y, z) in enumerate(((.175, .07), (.215, .063)))],
            rod("arm", [.04, .23, 0], [.135, .27, .01], .027, shirt, mirror="x", round=.3), cyl("collar", [0, .278, 0], .062, .018, WHITE, round=.3)]
    head = [ball("head", [0, .355, 0], [.15, .15, .14], skin), ball("hand", [.14, .272, .012], .048, skin, mirror="x"), ball("nose", [0, .345, .075], .032, "#f29a80")]
    hr = [ball("cap", [0, .395, -.015], [.168, .11, .155], hair), box("fringe", [0, .34, .06], [.2, .09, .09], hair, mode="sub"), ball("tuft", [0, .455, 0], .05, hair), ball("side", [.078, .355, -.01], .055, hair, mirror="x")]
    face = [ball("eye", [.028, .368, .066], .022, DK, mirror="x"), ball("cheek", [.045, .33, .058], [.028, .022, .016], "#f0807a", mirror="x"),
            grp("mouth", [arc("m", [0, 0, 0], .032, .021, .016, "#a8262c", clip=(-.05, .05, -.05, -.008))], at=[0, .338, .064])]
    return mk(R, "puppet", [P("wood", stand), P("cotton", body), P("felt", head+face), P("wool", hr)])

def star_(n, at, ro, ri, d, c):
    """Five-pointed star facing z: a disc core and five points."""
    pts = [cyl("core", [0, 0, 0], ri*1.08, d, c, axis="z")]
    for i in range(5):
        half = math.degrees(math.atan2(ri*math.sin(math.pi/5), ro-ri*math.cos(math.pi/5)))
        L_ = ro
        tip = grp(f"pt{i}", [box("b", [0, L_/2, 0], [2*ri, L_, d], c), *[grp(f"c{s}", [box("k", [s*ro, 0, 0], [2*ro, 4*ro, d+.1], c)], at=[0, ro, 0], rotate=[0, 0, s*half], mode="sub") for s in (-1, 1)]], rotate=[0, 0, i*72])
        pts.append(tip)
    return grp(n, pts, at=list(at))

def magic_wand():
    stick = [rod("stick", [0, .01, 0], [0, .30, 0], .012, PUR), rod("grip", [0, .006, 0], [0, .07, 0], .016, WHITE, round=.4), *[cyl(f"band{i}", [0, y, 0], .0155, .016, WHITE) for i, y in enumerate((.16, .22))], ball("knob", [0, .016, 0], .032, YEL)]
    st = [star_("star", [0, .34, 0], .072, .033, .028, YEL), cyl("boss", [0, .34, 0], .018, .036, "#fff2a0", axis="z", round=.4)]
    return mk(R, "magic_wand", [P("plastic", stick), P("brass", st)], mount="held")

def boomerang():
    w = "#c9853f"
    arm = [grp("arm", [span("a", 0, .235, 0, .022, -.042, .042, w, round=.2), cyl("tip", [.235, .011, 0], .042, .022, w, round=.2)], rotate=[0, a, 0]) for a in (-38, -142)]
    paint = [grp(f"s{i}{j}", [span("p", x, x+.022, 0, .0236, -.0425, .0425, c)], rotate=[0, a, 0]) for i, a in enumerate((-38, -142)) for j, (x, c) in enumerate(((.14, RED), (.172, WHITE), (.204, BLUE)))]
    return mk(R, "boomerang", [P("plywood", [*arm, cyl("elbow", [0, .011, 0], .056, .022, w, round=.3), *paint])], mount="held", setting=("garden",))

def frisbee():
    c = ORG
    b = [lathe("disc", [0, .022, 0], [[.128, -.022], [.135, -.006], [.12, .01], [.09, .018], [0, .022]], c), lathe("under", [0, .008, 0], [[.115, -.012], [.108, .012], [0, .016]], "#d96f10", mode="sub"),
         ring("line", .028, .042, .085, .074, "#d96f10", mode="sub"), cyl("dot", [0, .042, 0], .03, .008, YEL, round=.2)]
    return mk(R, "frisbee", [P("plastic", b)], mount="held", setting=("garden",))

def dartboard():
    Y, ang = .23, [(i*36, i*36+18) for i in range(10)]
    def flat(n, shapes): return grp(n, shapes, at=[0, Y, 0], rotate=[90, 0, 0])
    rings = (("double", .19, .165, .020, RED, GRN), ("outer", .165, .115, .019, "#f4e6c0", "#3a3f46"), ("treble", .115, .09, .020, RED, GRN), ("inner", .09, .038, .019, "#f4e6c0", "#3a3f46"))
    face = [cyl("back", [0, 0, 0], .23, .036, DK, round=.1), *[ring(n, y-.006, y+.006, ro, ri, c) for n, ro, ri, y, c, _ in rings],
            sectors("alternate", [ring(n+"_b", y-.005, y+.0068, ro, ri, c) for n, ro, ri, y, _, c in rings], ang, .23, .2, DK)]
    face += [cyl("bull", [0, .019, 0], .040, .014, GRN), cyl("eye", [0, .022, 0], .017, .014, RED)]
    darts = []
    for i, (x, y, c) in enumerate(((.012, .012, YEL), (-.085, .06, BLUE), (.07, -.075, PINK))):
        a, b = [x, Y+y, .015], [x*1.25, Y+y*1.25+.012, .13]
        m = [a[j]+(b[j]-a[j])*.45 for j in range(3)]
        darts += [rod(f"tip{i}", a, m, .005, CHROME), rod(f"barrel{i}", m, b, .011, c), box(f"fin{i}", b, [.055, .007, .05], c), box(f"fin_v{i}", b, [.007, .055, .05], c)]
    return mk(R, "dartboard", [P("cork", [flat("face", face)]), P("plastic", darts)], mount="wall")

def volleyball():
    # six cube faces projected on the ball, each with a pink middle strip running another way
    r = .105
    half = lambda nm, rot: grp(nm, [box("h", [.2, 0, 0], [.4, .6, .6], PINK)], rotate=rot)
    def face(n, turn):
        wedge_ = [half("a", [0, 0, 45]), half("b", [0, 0, -45]), half("c", [0, 45, 0]), half("d", [0, -45, 0])]
        for w in wedge_[1:]: w["mode"] = "intersect"
        strip = grp("strip", [ball("o", [0, 0, 0], 2*r+.0025, PINK), box("mid", [0, 0, 0], [.4, .062, .4], PINK, mode="intersect")])
        cut = grp("cut", wedge_, mode="intersect")
        return grp(n, [strip, cut], rotate=turn)
    faces = [face("px", [0, 0, 0]), face("nx", [0, 180, 0]), face("py", [90, 0, 90]), face("ny", [-90, 0, -90]), face("pz", [90, -90, 0]), face("nz", [90, 90, 0])]
    return mk(R, "volleyball", [P("leather", [grp("v", [ball("ball", [0, 0, 0], 2*r, WHITE), *faces], at=[0, r+.002, 0], rotate=[14, 20, 8])])], setting=("garden", "school"))

def medal():
    gold = "#f7bd2a"
    m = [cyl("disc", [0, .065, 0], .065, .016, gold, axis="z", round=.2), arc("rim", [0, .065, .0], .065, .05, .026, "#d99512", round=.3), star_("star", [0, .064, .008], .042, .019, .014, "#fff0a0"),
         arc("loop", [0, .132, 0], .018, .008, .014, gold)]
    rib = []
    for s in (1, -1):
        rib += [rod(f"clip{s}", [0, .14, 0], [s*.008, .15, 0], .01, gold), box(f"rib{s}", [s*.038, .193, 0], [.042, .115, .01], RED if s > 0 else BLUE, rotate=[0, 0, -s*32]),
                box(f"line{s}", [s*.038, .193, 0], [.014, .117, .013], WHITE, rotate=[0, 0, -s*32])]
    return mk(R, "medal", [P("gold", m), P("silk", rib)], mount="wall")

def flagpole():
    pole = [cyl("base", [0, .06, 0], .22, .12, GREY, round=.1), cyl("step", [0, .15, 0], .13, .08, GREY, round=.1)]
    mast = [cyl("pole", [0, 1.55, 0], .033, 2.75, CHROME), ball("knob", [0, 2.95, 0], .11, "#f7bd2a"), *[ball(f"tie{i}", [.03, y, 0], .05, DK) for i, y in enumerate((2.82, 2.10))]]
    n, w = 8, .125
    wave = lambda i: .085*math.sin(i*.85)
    flag = [box(f"f{i}", [.03+w*(i+.5), 2.46-.008*i, (wave(i)+wave(i+1))/2], [math.hypot(w, wave(i+1)-wave(i))+.025, .76, .024], ORG, rotate=[0, -math.degrees(math.atan2(wave(i+1)-wave(i), w)), 0]) for i in range(n)]
    return mk(R, "flagpole", [P("concrete", pole), P("steel", mast), P("cloth", flag)], setting=("school", "town"))

def playpen():
    wood, mat = "#f2b33d", "#7fd0c4"
    f = [grp("post", [cyl("p", [.5, .36, .5], .035, .72, BLUE, round=.2), ball("cap", [.5, .73, .5], .09, RED)], mirror="xz"),
         grp("sidez", [rod("top", [-.5, .66, .5], [.5, .66, .5], .028, wood), rod("bot", [-.5, .10, .5], [.5, .10, .5], .028, wood), grp("bars", [cyl("b", [0, .38, .5], .017, .56, wood)], repeat=lin(8, 1, 1, .11, 0, 0))], mirror="z"),
         grp("sidex", [rod("top", [.5, .66, -.5], [.5, .66, .5], .028, wood), rod("bot", [.5, .10, -.5], [.5, .10, .5], .028, wood), grp("bars", [cyl("b", [.5, .38, 0], .017, .56, wood)], repeat=lin(1, 1, 8, 0, 0, .11))], mirror="x")]
    soft = [span("mat", -.49, .49, .045, .11, -.49, .49, mat, round=.3), *[cyl(f"dot{i}", [x, .11, z], .085, .012, c) for i, (x, z, c) in enumerate(((-.2, -.18, YEL), (.22, .05, PINK), (-.08, .25, WHITE)))]]
    return mk(R, "playpen", [P("lumber", f), P("cotton", soft)], setting=("home", "bedroom"))

def stroller():
    c, dk2 = "#3f8fd6", "#24598f"
    seat = [span("tub", -.21, .21, .46, .68, -.30, .30, c, round=.35), span("in", -.17, .17, .53, .9, -.25, .25, dk2, mode="sub"), span("blanket", -.175, .175, .53, .63, -.08, .255, YEL, round=.5),
            span("pillow", -.13, .13, .53, .61, -.24, -.10, WHITE, round=.6),
            grp("hood", [cyl("o", [0, 0, 0], .27, .43, c, axis="x", round=.1), cyl("i", [0, 0, 0], .235, .38, dk2, axis="x", mode="sub"), box("low", [0, -.3, 0], [1, .6, 1], c, mode="sub"),
                         box("front", [0, .2, .36], [1, 1, .7], c, mode="sub", rotate=[-12, 0, 0]), *[box(f"fold{i}", [0, 0, 0], [.5, .6, .012], dk2, mode="seam", blend=.008, rotate=[a, 0, 0]) for i, a in enumerate((-30, -60))]], at=[0, .66, -.08])]
    fr = [grp("side", [rod("a", [.20, .10, .30], [.20, .50, -.15], .018, CHROME), rod("b", [.20, .10, -.28], [.20, .50, .15], .018, CHROME), rod("push", [.20, .55, -.24], [.20, .95, -.46], .018, CHROME)], mirror="x"),
          rod("grip", [-.22, .95, -.46], [.22, .95, -.46], .028, DK), rod("cross", [-.20, .50, .15], [.20, .50, .15], .016, CHROME), rod("cross2", [-.20, .50, -.15], [.20, .50, -.15], .016, CHROME),
          rod("axle_f", [-.25, .10, .30], [.25, .10, .30], .014, CHROME), rod("axle_b", [-.25, .10, -.28], [.25, .10, -.28], .014, CHROME)]
    def wh(z): return [grp("w", [cyl("tyre", [0, 0, 0], .10, .05, DK, axis="x", round=.3), cyl("hub", [.022, 0, 0], .05, .025, CHROME, axis="x")], at=[.25, .10, z], mirror="x")]
    return mk(R, "stroller", [P("cotton", seat), P("steel", fr), P("rubber", wh(.30), "front"), P("rubber", wh(-.28), "back")],
              parts={"front_wheels": part(["Rubber_front"], "spin", [0, .10, .30], [1, 0, 0]), "back_wheels": part(["Rubber_back"], "spin", [0, .10, -.28], [1, 0, 0])}, setting=("home", "town"))

def astronaut():
    w, g, o = "#f4f5f7", "#aab3bd", ORG
    suit = [grp("legs", [rod("leg", [.11, .46, 0], [.135, .12, 0], .085, w, round=.3), span("boot", .06, .23, 0, .14, -.09, .15, g, round=.4), cyl("knee", [.125, .28, 0], .092, .05, g)], mirror="x"),
            span("hips", -.19, .19, .40, .56, -.11, .11, w, round=.5), span("torso", -.21, .21, .48, .86, -.13, .13, w, round=.35), cyl("belt", [0, .52, 0], .17, .055, g),
            grp("arms", [rod("upper", [.19, .79, 0], [.31, .64, 0], .072, w, round=.4), rod("lower", [.31, .65, 0], [.35, .48, .05], .066, w, round=.4), ball("glove", [.358, .44, .06], .13, g),
                         ball("shoulder", [.20, .79, 0], .16, w), cyl("patch", [.265, .73, .045], .03, .05, BLUE, axis="z")], mirror="x"),
            span("chest", -.11, .11, .63, .76, .11, .16, g, round=.2), *[cyl(f"b{i}", [-.06+i*.06, .72, .16], .022, .025, c, axis="z") for i, c in enumerate((RED, BLUE, GRN))], span("slot", -.07, .07, .65, .675, .15, .17, DK),
            span("pack", -.17, .17, .52, .92, -.26, -.10, g, round=.25), cyl("neck", [0, .87, 0], .13, .06, o)]
    helmet = [ball("helmet", [0, 1.05, 0], .38, w), cyl("face_cut", [0, 1.05, .2], .135, .2, g, axis="z", mode="sub"), cyl("ear", [.18, 1.05, 0], .06, .045, o, axis="x", mirror="x")]
    visor = [ball("visor", [0, 1.05, .055], [.285, .285, .27], "#e8a62a"), ball("shine", [-.055, 1.10, .17], [.05, .035, .02], "#ffe7a0")]
    return mk(R, "astronaut", [P("cotton", suit), P("enamel", helmet), P("plastic", visor)], setting=("space_station",))

def hanger(y, drop):
    wood = [rod("arm", [0, y, 0], [.16, y-drop, 0], .015, "#c98a44", mirror="x", round=.5), ball("mid", [0, y, 0], .042, "#c98a44")]
    return wood, [rod("neck", [0, y, 0], [0, y+.07, 0], .008, CHROME), arc("hook", [-.033, y+.07, 0], .041, .025, .016, CHROME, clip=(-.05, .05, 0, .05))]

def swimsuit():
    c = "#19a7b8"
    body = [span("suit", -.15, .15, .0, .48, -.035, .035, c, round=.2),
            *[cyl(f"waist{s}", [s*.245, .26, 0], .125, .2, c, axis="z", mode="sub") for s in (-1, 1)],
            *[cyl(f"leg{s}", [s*.16, -.01, 0], .125, .2, c, axis="z", mode="sub") for s in (-1, 1)],
            cyl("neckline", [0, .52, 0], .10, .2, c, axis="z", mode="sub")]
    body += [rod("strap", [.11, .46, 0], [.085, .62, 0], .017, c, mirror="x")]
    trim = [span("belt", -.125, .125, .235, .28, -.039, .039, PINK, round=.2), cyl("flower", [.0, .258, .035], .045, .016, YEL, axis="z"), cyl("mid", [0, .258, .044], .018, .012, WHITE, axis="z")]
    hw, hm = hanger(.645, .045)
    return mk(R, "swimsuit", [P("cloth", body+trim), P("wood", hw), P("steel", hm)], mount="wall", setting=("home", "bedroom"))

def sweater():
    c, st, rib = "#e8453c", "#fff1d8", "#b92f2a"
    body = [span("torso", -.21, .21, .02, .56, -.045, .045, c, round=.2), span("hem", -.215, .215, .0, .07, -.05, .05, rib, round=.3),
            *[rod(f"arm{s}", [s*.17, .48, 0], [s*.33, .13, 0], .065, c, round=.2) for s in (-1, 1)], *[rod(f"cuff{s}", [s*.318, .156, 0], [s*.35, .086, 0], .06, rib) for s in (-1, 1)],
            arc("collar", [0, .575, 0], .10, .062, .10, rib, clip=(-.2, .2, -.2, .01)), cyl("neck", [0, .575, 0], .064, .2, c, axis="z", mode="sub")]
    stripes = [span("s1", -.212, .212, .28, .33, -.049, .049, st, round=.2), span("s2", -.212, .212, .36, .385, -.049, .049, st, round=.2),
               grp("zig", [box("d", [0, .19, .0], [.06, .06, .096], st, rotate=[0, 0, 45])], repeat=lin(4, 1, 1, .10, 0, 0))]
    hw, hm = hanger(.63, .085)
    return mk(R, "sweater", [P("wool", body+stripes), P("wood", hw), P("steel", hm)], mount="wall", setting=("home", "bedroom"))

TYPES = {t: globals()[t] for t in R}
if __name__ == "__main__": kit(R, TYPES)
