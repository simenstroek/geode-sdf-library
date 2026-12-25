"""Home, tools, toys, sport, music. python tools/designs/ev_37.py [id ...] [cNN]. Also writes each type.json."""
from ev_36 import *
from ev_30 import star_

STEEL, CHR, BRS, BLK, WOODc, WD2 = "#aeb8c2", "#d3dbe2", "#e8b93c", "#23262c", "#b9783c", "#8a5228"
HOME, BED, KIT, WORK, PLAY, SCH, MUSIC = ("home",), ("home", "bedroom"), ("kitchen",), ("workshop",), ("home", "school"), ("school", "office"), ("school", "theatre")

def H(aka, about, layers, mount="surface", setting=HOME, **o): return D(aka, about, layers, mount=mount, setting=setting, **o)
def oring(n, at, a, b, w, t, c, axis="y", **k):
    """Oval ring: outer half sizes a, b, band w, thickness t."""
    s = lambda a_, b_, h: [2*a_, h, 2*b_] if axis == "y" else [2*a_, 2*b_, h] if axis == "z" else [h, 2*b_, 2*a_]
    ax = {} if axis == "y" else {"axis": axis}
    def cy(nm, a_, b_, h, **q): return {"name": nm, "brush": "cylinder", "at": [0, 0, 0], "size": s(a_, b_, h) if axis == "y" else [2*a_, h, 2*b_], "color": c, "blend": 0, "round": 0, **ax, **q}
    return grp(n, [cy("o", a, b, t), cy("i", a-w, b-w, t*3, mode="sub")], at=at, **k)
def heart(n, at, s, d, c):
    return grp(n, [cyl("l", [-.24*s, .14*s, 0], .28*s, d, c, axis="z"), cyl("r", [.24*s, .14*s, 0], .28*s, d, c, axis="z"), tri("p", .96*s, .56*s, d, c, at=(0, .04*s, 0), rotate=[0, 0, 180])], at=at)
def flower(n, at, s, d, c, mid=YEL):
    return grp(n, [*[cyl(f"p{i}", [.3*s*math.cos(i*math.tau/5+math.pi/2), .3*s*math.sin(i*math.tau/5+math.pi/2), 0], .22*s, d, c, axis="z") for i in range(5)], cyl("m", [0, 0, d*.25], .2*s, d, mid, axis="z")], at=at)
def flat(n, shape, at):
    """Turn a z-facing flat shape to lie face up."""
    return grp(n, [shape], at=at, rotate=[-90, 0, 0])

# ---------------------------------------------------------------- tools and tech
def wire(t, d):
    c = "#e8452c"
    loops = [oring(f"l{i}", [dx, .06+i*.085, dz], 1.0, 1.0, .11, .11, c) for i, (dx, dz) in enumerate(((0, 0), (.04, -.03), (-.03, .03), (.02, .02)))]
    for l in loops:
        for x in l["children"]: x["round"] = .3 if x.get("mode", "add") == "add" else 0
    ends = [rod("e1", [.95, .06, 0], [1.45, .06, .5], .055, c), rod("e2", [-.95, .31, 0], [-1.3, .06, -.6], .055, c)]
    tips = [rod("t1", [1.45, .06, .5], [1.62, .06, .67], .04, "#d8843c"), rod("t2", [-1.3, .06, -.6], [-1.4, .06, -.82], .04, "#d8843c")]
    ties = [grp(f"tie{i}", [box("o", [0, 0, 0], [.22, .42, .12], BLK, round=.3)], at=[x, .2, z]) for i, (x, z) in enumerate(((0, .95), (0, -.95)))]
    return H(["cable", "electric wire", "coil of wire"], "Coil of red electric wire with bare copper ends, held by two black ties.", {"Plastic": loops+ends+ties, "Copper": tips}, setting=WORK)

def funnel(t, d):
    c = "#f08a1f"
    body = [lathe("cone", [0, .66, 0], [[.1, -.26], [.55, .24], [.58, .3]], c), lathe("in", [0, .72, 0], [[.04, -.34], [.5, .2], [.54, .3]], c, mode="sub"), ring("rim", .9, .97, .6, .52, c),
            lathe("stem", [0, .2, 0], [[.07, -.2], [.12, .2], [.14, .24]], c), cyl("bore", [0, .3, 0], .045, .9, c, mode="sub"), span("tab", .54, .75, .9, .96, -.12, .12, c, round=.3), cyl("eye", [.68, .93, 0], .045, .2, c, mode="sub")]
    return H(["pouring funnel", "filler"], "Orange plastic kitchen funnel with a wide rim and a hanging tab.", {"Plastic": body}, setting=KIT)

def jackhammer(t, d):
    c = "#ffb91c"
    body = [span("motor", -.16, .16, .72, 1.28, -.13, .13, c, round=.3), span("neck", -.11, .11, .55, .75, -.1, .1, c, round=.2), *[span(f"fin{i}", -.175, .175, .82+i*.09, .85+i*.09, -.145, .145, "#d8900c") for i in range(4)]]
    steel = [cyl("chuck", [0, .48, 0], .085, .18, "#5a626c"), cyl("bit", [0, .28, 0], .045, .34, "#8d949c"), lathe("point", [0, .06, 0], [[.001, -.06], [.05, .06]], "#8d949c"),
             cyl("top", [0, 1.32, 0], .09, .12, "#5a626c"), rod("bar", [-.34, 1.36, 0], [.34, 1.36, 0], .035, "#5a626c"), rod("hose", [.14, .9, -.05], [.34, .72, -.1], .04, BLK)]
    grips = [rod("g", [.22, 1.36, 0], [.42, 1.36, 0], .06, BLK, mirror="x")]
    return H(["pneumatic drill", "road drill"], "Yellow road jackhammer with two black handles and a long steel chisel.", {"Steel": body+steel, "Rubber": grips}, mount="held", setting=("street", "workshop"))

def ratchet(t, d):
    steel = [cyl("head", [-.75, .12, 0], .3, .22, CHR, round=.2), span("shank", -.55, .2, .07, .17, -.09, .09, CHR, round=.3), cyl("knob", [-.75, .26, 0], .14, .08, "#8d949c"), box("lever", [-.75, .31, 0], [.3, .07, .09], "#5a626c", round=.3),
             box("drive", [-.75, -.0, 0], [.17, .2, .17], "#8d949c"), ball("pin", [-.66, -.04, 0], .07, "#8d949c")]
    grip = [rod("grip", [.1, .12, 0], [1.05, .12, 0], .13, RED, round=.6), *[ring(f"g{i}", -.02, .02, .14, .1, BLK) for i in range(0)]]
    grip += [xcyl(f"band{i}", [x, .12, 0], .137, .05, BLK) for i, x in enumerate((.3, .45, .6, .75))]
    return H(["socket wrench", "ratchet wrench", "spanner"], "Chrome ratchet wrench with a round head, a square drive and a red grip.", {"Steel": steel, "Plastic": grip}, mount="held", setting=WORK)

def screw(t, d):
    c = "#b4bec8"
    s = [cyl("head", [0, 1.55, 0], .42, .2, c, round=.25), box("slot1", [0, 1.67, 0], [.5, .16, .11], "#5a626c", mode="sub"), box("slot2", [0, 1.67, 0], [.11, .16, .5], "#5a626c", mode="sub"),
         lathe("under", [0, 1.36, 0], [[.17, -.1], [.38, .1]], c), cyl("core", [0, .85, 0], .15, 1.0, c), lathe("tip", [0, .2, 0], [[.001, -.2], [.15, .16]], c),
         *[lathe(f"th{i}", [0, .28+i*.17, 0], [[.12, -.07], [.26 if i else .2, 0], [.12, .05]], c, rotate=[0, 0, 6]) for i in range(6)]]
    return H(["wood screw", "screws"], "Steel wood screw with a cross-slot head and a sharp threaded tip; modelled large.", {"Steel": s}, setting=WORK, scale=5)

def microscope(t, d):
    c, dk = "#2f62c8", "#2b2f36"
    body = [span("foot", -.36, .36, 0, .14, -.34, .46, c, round=.3), span("pillar", -.1, .1, .1, .9, -.3, -.12, c, round=.3), rod("arm", [0, .85, -.2], [0, 1.15, .02], .09, c)]
    stage = [span("stage", -.3, .3, .5, .58, -.2, .34, dk), span("slide", -.2, .2, .57, .61, .06, .22, "#bfe6f2"), *[span(f"clip{s}", s*.2-.03, s*.2+.03, .59, .65, .0, .26, CHR) for s in (-1, 1)],
             xcyl("focus", [0, .42, -.22], .11, .44, dk), cyl("lamp", [0, .17, .14], .12, .09, CHR)]
    tube_ = [rod("barrel", [0, .86, .17], [0, 1.4, -.02], .11, CHR), rod("eye", [0, 1.38, -.01], [0, 1.6, -.09], .08, dk), rod("obj", [0, .7, .15], [0, .92, .15], .07, CHR), rod("tip", [0, .64, .15], [0, .72, .15], .045, dk), rod("join", [0, 1.1, .0], [0, 1.1, .08], .08, c)]
    return H(["science microscope", "magnifier scope"], "Blue microscope with a silver tube, an eyepiece, a stage with a glass slide and focus knobs.", {"Steel": body+stage+tube_}, setting=("laboratory", "school"))

def telescope(t, d):
    c, br = "#2f4f9a", BRS
    a, b = np.array((0, 1.35, -.55)), np.array((0, 2.0, .75))
    p = lambda u: list(a+(b-a)*u)
    tube_ = [rod("barrel", p(0), p(1), .17, c, round=.05), rod("front", p(.93), p(1.08), .2, br), rod("band", p(.45), p(.53), .185, br), rod("back", p(-.06), p(.04), .185, br), rod("eye", p(-.22), p(-.04), .075, BLK),
             rod("finder", [0, p(.2)[1]+.26, p(.2)[2]-.1], [0, p(.6)[1]+.26, p(.6)[2]-.1], .055, BLK), rod("fm", p(.4), [0, p(.4)[1]+.26, p(.4)[2]-.1], .04, br)]
    lens = [rod("lens", p(1.04), p(1.1), .16, "#8fd0f4")]
    head = list(p(.45)); yb = head[1]-.3
    legs_ = [rod("neck", [0, yb, head[2]], [0, head[1], head[2]], .08, br)]+[rod(f"leg{i}", [0, yb, head[2]], [.72*math.cos(q), .04, head[2]+.72*math.sin(q)], .055, WD2) for i, q in enumerate((math.pi/2, math.pi*7/6, -math.pi/6))]
    return H(["spyglass", "star telescope"], "Blue telescope with brass rings on a wooden tripod, pointing up at the sky.", {"Steel": tube_, "Clear_glass": lens, "Wood": legs_}, mount="ground")

def thermometer(t, d):
    plate = [slab("board", (0, 1.0, 0), .62, 2.0, .12, .2, "#f6f2e4"), cyl("hole", [0, 1.83, 0], .06, .4, "#c9c2b4", axis="z", mode="sub"),
             *[span(f"t{i}", .07, .23 if i % 2 else .18, .62+i*.13, .665+i*.13, .04, .1, BLK) for i in range(8)],
             *[span(f"u{i}", -.23, -.1, .62+i*.26, .665+i*.26, .04, .1, BLK) for i in range(4)]]
    glass = [rod("tube", [-.02, .5, .1], [-.02, 1.65, .1], .06, "#e8f4fa"), ]
    red = [ball("bulb", [-.02, .4, .1], .28, RED), rod("col", [-.02, .45, .135], [-.02, 1.2, .135], .045, RED)]
    return H(["temperature gauge", "heat meter"], "Wall thermometer on a cream board with a red bulb, a red column and tick marks.", {"Wood": plate, "Clear_glass": glass, "Plastic": red}, mount="wall")

def stethoscope(t, d):
    tu, c = "#2f62c8", CHR
    pts = [(0, .08, .55), (.05, .08, .25), (.35, .08, .0), (.55, .08, -.35), (.3, .08, -.65), (-.15, .08, -.6), (-.35, .08, -.35), (-.3, .08, -.05), (-.55, .08, .2)]
    hose = tube("h", pts, .055, tu)+tube("yl", [(-.55, .08, .2), (-.95, .08, .35), (-1.05, .08, .75)], .05, tu)+tube("yr", [(-.55, .08, .2), (-.55, .08, .65), (-.7, .08, .95)], .05, tu)
    metal = [*tube("el", [(-1.05, .08, .75), (-1.0, .08, 1.05), (-.9, .08, 1.2)], .035, c), *tube("er", [(-.7, .08, .95), (-.72, .08, 1.12), (-.82, .08, 1.22)], .035, c),
             cyl("chest", [0, .08, .72], .22, .13, c, round=.2), cyl("diaphragm", [0, .15, .72], .16, .05, "#8fd0f4"), rod("st", [0, .08, .5], [0, .08, .62], .06, c)]
    tips = [ball("tl", [-.9, .08, 1.2], .13, BLK), ball("tr", [-.82, .08, 1.22], .13, BLK)]
    return H(["doctor's stethoscope", "heart listener"], "Blue doctor's stethoscope lying curled, with a round silver chest piece and two ear tips.", {"Rubber": hose+tips, "Steel": metal}, setting=("hospital",))

def projector(t, d):
    c = "#e8ecf0"
    body = [span("case", -.6, .6, .1, .55, -.4, .4, c, round=.2), grp("vent", [box("v", [.6, .33, 0], [.1, .26, .05], "#5a626c", mode="sub")], mode="sub", repeat=lin(1, 1, 5, 0, 0, .11), mirror="x"),
            zcyl("barrel", [-.22, .33, .43], .2, .2, "#3a4048"), zcyl("ring", [-.22, .33, .52], .17, .06, CHR), *[cyl(f"b{i}", [.1+i*.16, .56, -.1], .05, .05, c_) for i, c_ in enumerate((RED, GREY, GREY))], span("slot", .18, .46, .22, .42, .37, .45, "#8a949c")]
    lens = [zcyl("lens", [-.22, .33, .56], .13, .05, "#6ab8f0", round=.4)]
    feet = [grp("f", [cyl("a", [.45, .06, .28], .07, .12, BLK), cyl("b", [.45, .06, -.28], .07, .12, BLK)], mirror="x")]
    return H(["movie projector", "beamer"], "White projector with a big round lens in front, buttons on top and air vents on the sides.", {"Plastic": body, "Clear_glass": lens, "Rubber": feet}, setting=("school", "office"))

def monitor(t, d):
    body = [slab("frame", (0, .85, 0), 1.7, 1.05, .12, .06, "#2b2f36"), span("well", -.79, .79, .42, 1.3, .03, .2, "#2b2f36", mode="sub"), span("back", -.5, .5, .55, 1.1, -.16, -.03, "#3a4048", round=.3),
            rod("neck", [0, .1, -.12], [0, .6, -.12], .08, CHR), cyl("base", [0, .04, -.05], .4, .08, CHR, round=.3), ball("led", [.7, .37, .06], .045, "#4fe06a")]
    screen = [span("screen", -.79, .79, .42, 1.3, -.02, .035, "#3f9fe8"), tri("hill", .9, .34, .02, "#4fb04a", at=(-.3, .42, .038)), tri("hill2", .8, .26, .02, "#6cc85a", at=(.35, .42, .04)), cyl("sun", [.45, 1.08, .035], .11, .02, YEL, axis="z")]
    return H(["computer screen", "computer monitor", "screen", "display"], "Flat computer monitor on a silver stand with a bright picture of hills and a sun.", {"Plastic": body, "Clear_glass": screen}, setting=("office", "home"))

def cassette(t, d):
    c = "#f08a2a"
    shell = [slab("case", (0, .33, 0), 1.0, .64, .12, .05, BLK), span("mouth", -.32, .32, 0, .16, .05, .1, BLK)]
    label = [span("label", -.43, .43, .2, .58, .05, .075, c), span("stripe", -.431, .431, .47, .53, .06, .082, WHITE), span("stripe2", -.431, .431, .235, .275, .06, .082, YEL), span("window", -.28, .28, .29, .44, .06, .09, "#4a3a30")]
    reels = [grp(f"r{s}", [zcyl("o", [0, 0, 0], .085, .06, WHITE), *[box(f"h{i}", [0, 0, .02], [.04, .11, .05], "#4a3a30", mode="sub", rotate=[0, 0, i*60]) for i in range(3)]], at=[s*.17, .365, .085]) for s in (-1, 1)]
    screws = [zcyl(f"s{i}", [x, y, .065], .028, .02, CHR) for i, (x, y) in enumerate(((-.43, .06), (.43, .06), (-.43, .6), (.43, .6)))]
    return H(["cassette tape", "tape", "mixtape"], "Black cassette tape with an orange label and two white toothed reels.", {"Plastic": shell+reels, "Paper": label, "Steel": screws})

# ---------------------------------------------------------------- kitchen
def napkin(t, d):
    c = "#e8453c"
    body = [span("base", -.5, .5, 0, .08, -.5, .5, c, round=.15), span("fold", -.49, .49, .07, .14, -.49, .05, "#f0685c", round=.3), span("fold2", -.485, .485, .12, .19, -.48, -.22, c, round=.3),
            *[span(f"st{i}", -.42, .42, .06, .095, z, z+.035, WHITE) for i, z in enumerate((.2, .34))], ]
    ringn = [oring("holder", [.0, .13, .0], .19, .17, .045, .16, BRS, axis="x")]
    ringn = [grp("holder", [span("o", -.1, .1, 0, .26, -.56, .56, BRS), span("i", -.3, .3, .005, .21, -.515, .515, BRS, mode="sub"), span("cut", -.3, .3, -.1, .012, -.6, .6, BRS, mode="sub")])]
    ringn = [span("band", -.1, .1, .135, .215, -.505, .07, BRS), grp("sides", [span("s", -.1, .1, 0, .215, .06, .1, BRS)])]
    return H(["serviette", "cloth napkin"], "Folded red cloth napkin with white stripes and a golden band.", {"Cloth": body, "Brass": ringn}, setting=KIT)

def coffeemaker(t, d):
    c, dk = "#c8372e", "#2b2f36"
    body = [span("base", -.45, .45, 0, .16, -.3, .42, c, round=.2), span("tower", -.45, .45, .1, 1.3, -.34, -.05, c, round=.12), span("head", -.45, .45, .98, 1.34, -.3, .38, c, round=.2), span("lid", -.42, .42, 1.32, 1.4, -.28, .34, dk, round=.4),
            cyl("drip", [0, .96, .14], .2, .08, dk), cyl("plate", [0, .17, .14], .27, .04, "#8d949c"), *[ball(f"btn{i}", [x, 1.17, .38], .09, c_) for i, (x, c_) in enumerate(((-.22, "#4fe06a"), (.0, WHITE)))], span("gauge", -.4, -.3, .35, .85, -.06, -.02, "#9fd4f0")]
    pot = [lathe("jug", [0, .45, .14], [[.23, -.26], [.29, -.1], [.22, .15], [.2, .26]], "#d8f0fa")]
    handle = [ring("band", .66, .74, .215, .18, BLK, at=(0, 0, .14)), cyl("cap", [0, .75, .14], .19, .07, BLK), *tube("h", [(.2, .7, .14), (.42, .66, .14), (.42, .4, .14), (.27, .32, .14)], .035, BLK)]
    return H(["coffee machine", "coffee pot"], "Red drip coffee maker with a glass jug on its plate and two buttons.", {"Plastic": body, "Clear_glass": pot, "Plastic_jug": handle}, setting=KIT,
             hollow=("Clear_glass",), parts={"jug": part(["Clear_glass", "Plastic_jug"], "loose")}, sockets={"coffee": {"for": "water", "at": [0, .5, .14], "size": .4}})

def thermos(t, d):
    c = "#2f8f5a"
    body = [cyl("body", [0, .56, 0], .27, 1.1, c, round=.1), ring("b1", .06, .14, .285, .2, CHR), ring("b2", .9, .98, .285, .2, CHR), cyl("shoulder", [0, 1.14, 0], .22, .1, CHR, round=.3)]
    handle = tube("h", [(.26, .9, 0), (.43, .84, 0), (.43, .4, 0), (.26, .32, 0)], .045, BLK)
    cup = [lathe("cup", [0, 1.34, 0], [[.21, -.17], [.19, .14], [.15, .18]], CHR)]
    return H(["vacuum flask", "flask", "hot drink bottle"], "Green thermos flask with silver bands, a handle and a silver cup lid.", {"Steel": body, "Plastic": handle, "Aluminium_cup": cup}, setting=("camp", "kitchen"), hollow=("Steel",),
             parts={"cup": part(["Aluminium_cup"], "loose")})

def toothpicks(t, d):
    hold = [lathe("pot", [0, .3, 0], [[.26, -.3], [.3, -.1], [.24, .3]], "#2f7fd6"), cyl("in", [0, .45, 0], .2, .5, "#1f5a9a", mode="sub"), ring("lip", .57, .63, .26, .2, WHITE), ring("band", .18, .28, .305, .25, WHITE)]
    picks = [cyl("plug", [0, .25, 0], .21, .1, "#e8c88a")]
    for i in range(11):
        a, q = i*2.4, math.sqrt((i+.3)/11); x, z = .13*q*math.cos(a), .13*q*math.sin(a)
        picks += [rod(f"p{i}", [x*.5, .25, z*.5], [x*2.1, 1.02+.05*(i % 3), z*2.1], .024, "#e8c88a"), lathe(f"tip{i}", [0, 0, 0], [[.001, -.001], [.001, .001]], "#e8c88a", mode="sub")][:1]
    return H(["toothpick", "cocktail sticks"], "Little blue holder full of wooden toothpicks.", {"Ceramic": hold, "Lumber": picks}, setting=KIT)

def nutcracker(t, d):
    a = [rod("arm_a", [0, .08, -.55], [.3, .08, .75], .07, CHR), rod("grip_a", [.19, .08, .28], [.3, .08, .78], .1, RED), *[ball(f"ja{i}", [.05, .08, -.3+i*.09], .1, CHR) for i in range(3)], box("cup_a", [.09, .08, -.21], [.11, .13, .3], CHR, rotate=[0, 13, 0])]
    b = [rod("arm_b", [0, .08, -.55], [-.3, .08, .75], .07, CHR), rod("grip_b", [-.19, .08, .28], [-.3, .08, .78], .1, RED), box("cup_b", [-.09, .08, -.21], [.11, .13, .3], CHR, rotate=[0, -13, 0])]
    pin = [cyl("pin", [0, .09, -.54], .12, .18, "#8d949c", round=.3), cyl("dot", [0, .19, -.54], .05, .04, BRS)]
    return H(["nut cracker", "walnut cracker"], "Silver hinged nutcracker with two red handles.", {"Steel": a+pin, "Steel_arm": b}, setting=KIT, parts={"arm": part(["Steel_arm"], "hinge", [0, .08, -.55], [0, 1, 0])})

def cleaver(t, d):
    blade = [span("blade", -.95, .18, .0, .62, -.035, .035, CHR, round=.03), box("edge", [-.4, -.02, .09], [1.6, .2, .1], "#eef4fa", mode="sub", rotate=[30, 0, 0]), cyl("hole", [-.8, .46, 0], .07, .3, CHR, axis="z", mode="sub"),
             span("tang", .1, .34, .36, .56, -.04, .04, "#8d949c")]
    handle = [span("grip", .25, .95, .34, .58, -.085, .085, WD2, round=.4), span("butt", .88, 1.0, .32, .6, -.095, .095, WD2, round=.3)]
    rivets = [zcyl(f"r{i}", [x, .46, 0], .04, .19, BRS) for i, x in enumerate((.45, .75))]
    return H(["meat cleaver", "chopper", "butcher's knife"], "Kitchen cleaver with a broad steel blade and a riveted wooden handle.", {"Steel": blade, "Wood": handle, "Brass": rivets}, mount="held", setting=KIT)

# ---------------------------------------------------------------- household, furniture, decor
def stickers(t, d):
    sheet = [slab("sheet", (0, .03, 0), 1.0, .06, 1.4, .01, WHITE), span("peel", .3, .5, .02, .045, .5, .7, "#c9d6e4")]
    st = [flat("a", star_("s", (0, 0, 0), .34, .15, .05, YEL), [-.1, .07, -.36]), flat("b", heart("h", [0, 0, 0], .5, .05, RED), [.18, .07, .08]), flat("c", flower("f", [0, 0, 0], .5, .05, "#8a4fd0"), [-.13, .07, .43]),
          flat("d", cyl("dot", [0, 0, 0], .08, .05, BLUE, axis="z"), [.3, .07, -.5]), flat("e", cyl("dot2", [0, 0, 0], .07, .05, GRN, axis="z"), [-.34, .07, .06]), flat("f", heart("h2", [0, 0, 0], .2, .05, PINK), [.3, .07, .52])]
    return H(["sticker", "sticker sheet"], "Sheet of stickers with a yellow star, a red heart and a purple flower.", {"Paper": sheet, "Plastic": st}, setting=PLAY)

def wallpaper_roll(t, d):
    c, p = "#7fc4d8", "#fff3da"
    roll = [xcyl("roll", [0, .25, -.2], .25, 1.3, c, round=.05), xcyl("core", [0, .25, -.2], .11, 1.45, "#c9a06a"), xcyl("bore", [0, .25, -.2], .07, 1.8, "#7a5a3a", mode="sub")]
    sheet = [span("sheet", -.65, .65, 0, .035, -.2, .85, c)]
    motifs = [flat(f"m{i}", flower("f", [0, 0, 0], .2, .03, p, "#e8603c"), [x, .04, z]) for i, (x, z) in enumerate(((-.4, .2), (0, .2), (.4, .2), (-.2, .45), (.2, .45), (-.4, .68), (0, .68), (.4, .68)))]
    on = [grp("on", [box(f"s{i}", [x, .25, -.2], [.12, .52, .09], p) for i, x in enumerate((-.4, 0, .4))]), ]
    on = [ring(f"band{i}", -.04, .04, .257, .2, p, at=(0, 0, 0)) for i in range(0)]+[xcyl(f"band{i}", [x, .25, -.2], .255, .09, p) for i, x in enumerate((-.4, 0, .4))]
    return H(["wallpaper", "roll of wallpaper"], "Roll of blue wallpaper partly unrolled, showing a cream flower pattern.", {"Paper": roll+on+sheet+motifs}, setting=HOME)

def lampshade(t, d):
    c = "#ffb04a"
    body = [lathe("shade", [0, .4, 0], [[.6, -.4], [.33, .4]], c), lathe("in", [0, .4, 0], [[.555, -.44], [.29, .44]], c, mode="sub"), *[lathe(f"t{i}", [0, y, 0], [[r, -.035], [r2, .035]], RED) for i, (y, r, r2) in enumerate(())]]
    trim = [ring("low", 0, .07, .62, .54, RED), ring("high", .76, .82, .35, .27, RED)]
    frame = [rod(f"s{i}", [0, .73, 0], [.31*math.cos(i*math.tau/3), .77, .31*math.sin(i*math.tau/3)], .022, BRS) for i in range(3)]+[ring("fit", .7, .76, .075, .035, BRS)]
    return H(["lamp shade", "shade"], "Orange cone lampshade with red trim top and bottom and a brass fitting inside.", {"Cloth": body+trim, "Brass": frame})

def tablecloth(t, d):
    c, k = "#e8453c", WHITE
    cloth = [cyl("top", [0, .73, 0], .56, .06, c, round=.2), lathe("skirt", [0, .54, 0], [[.68, -.2], [.63, -.05], [.555, .2]], c), lathe("in", [0, .5, 0], [[.63, -.22], [.52, .2]], c, mode="sub"),
             grp("folds", [box("f", [0, .38, 0], [.09, .22, .2], c, mode="sub", round=.5)], mode="sub", repeat=rad(10, .7))]
    checks = [box(f"k{i}{j}", [(i-2)*.19, .762, (j-2)*.19], [.19, .012, .19], k) for i in range(5) for j in range(5) if (i+j) % 2 == 0 and math.hypot(i-2, j-2) < 2.5]
    checks = [grp("checks", checks), cyl("rim", [0, .76, 0], .53, .05, k, mode="intersect")]
    checks = [grp("top_checks", checks)]
    table = [cyl("leg", [0, .39, 0], .07, .68, WD2), cyl("foot", [0, .035, 0], .34, .07, WD2, round=.3), cyl("board", [0, .69, 0], .5, .05, WD2)]
    return H(["table cloth", "picnic cloth"], "Red and white checked tablecloth draped over a small round table.", {"Cotton": cloth+checks, "Wood": table}, mount="ground")

def quilt(t, d):
    cols = [RED, YEL, BLUE, GRN, PINK, "#8a4fd0", ORG, "#3fc0c8"]
    layers_ = [span("fold_low", -.7, .7, 0, .17, -.55, .55, "#f6ecd4", round=.5), span("fold_mid", -.68, .68, .15, .31, -.53, .53, "#f6ecd4", round=.5), span("back", -.7, .7, .06, .2, -.57, -.3, "#f6ecd4", round=.5)]
    patch_ = [span(f"p{i}{j}", -.66+i*.33, -.34+i*.33, .29, .37, -.5+j*.33, -.18+j*.33, cols[(i*3+j*5) % 8], round=.15) for i in range(4) for j in range(3)]
    patch_ += [span(f"f{i}", -.66+i*.33, -.34+i*.33, .18, .29, .47, .555, cols[(i*5+1) % 8], round=.2) for i in range(4)]+[span(f"g{i}", -.66+i*.33, -.34+i*.33, .03, .14, .49, .575, cols[(i*3+2) % 8], round=.2) for i in range(4)]
    return H(["blanket", "patchwork quilt", "comforter"], "Folded patchwork quilt with squares of many colours.", {"Cotton": layers_+patch_}, setting=BED)

def recliner(t, d):
    c, dk = "#3f7fc8", "#2f62a0"
    body = [span("base", -.42, .42, .12, .45, -.42, .35, c, round=.25), span("seat", -.3, .3, .4, .58, -.28, .38, "#5a98dc", round=.45), grp("arm", [span("a", .28, .52, .14, .72, -.42, .36, c, round=.4), span("pad", .27, .53, .68, .78, -.4, .38, dk, round=.5)], mirror="x"),
            grp("back", [box("b", [0, .34, 0], [.62, .72, .2], c, round=.4), box("head", [0, .66, .06], [.52, .22, .18], "#5a98dc", round=.5), box("lumbar", [0, .28, .07], [.5, .28, .14], "#5a98dc", round=.5)], at=[0, .72, -.42], rotate=[-20, 0, 0])]
    foot = [box("rest", [0, .34, .68], [.6, .13, .42], "#5a98dc", rotate=[18, 0, 0], round=.35), grp("links", [rod("l", [.22, .28, .32], [.22, .3, .62], .03, "#8d949c")], mirror="x")]
    wood = [grp("feet", [cyl("f", [.4, .07, .28], .055, .14, WD2), cyl("g", [.4, .07, -.34], .055, .14, WD2)], mirror="x"), rod("lever", [.52, .45, .0], [.6, .72, .12], .03, WD2), ball("knob", [.6, .72, .12], .11, WD2)]
    return H(["armchair", "lazy chair", "reclining chair"], "Puffy blue recliner chair tipped back with its footrest up and a side lever.", {"Cloth": body+foot, "Wood": wood}, mount="ground")

def photo_album(t, d):
    c = "#8a2f4a"
    cover = [slab("back", (0, .06, 0), 1.0, .08, .76, .01, c), slab("front", (0, .27, 0), 1.0, .08, .76, .01, c), span("spine", -.56, -.46, .02, .31, -.38, .38, c, round=.4)]
    pages = [span("pages", -.48, .46, .09, .24, -.35, .35, "#fff3da"), *[span(f"l{i}", -.5, .48, .12+i*.04, .13+i*.04, -.36, .36, "#c9b890", mode="sub") for i in range(3)]]
    photo = [span("frame", -.26, .28, .3, .325, -.24, .24, WHITE), span("sky", -.22, .24, .31, .334, -.2, .2, "#7fccf4"), span("grass", -.22, .24, .312, .338, .04, .2, GRN), cyl("sun", [.12, .33, -.08], .06, .02, YEL)]
    corners = [box(f"c{i}", [x, .315, z], [.11, .025, .11], BRS) for i, (x, z) in enumerate(((-.42, -.3), (.43, -.3), (-.42, .3), (.43, .3)))]
    return H(["album", "scrapbook", "picture book of photos"], "Thick red photo album with a snapshot on the cover and golden corners.", {"Leather": cover, "Paper": pages+photo, "Brass": corners})

def paperweight(t, d):
    base = [ball("dome", [0, .32, 0], 1.0, "#9fd8f4"), box("cut", [0, -.35, 0], [2, .84, 2], "#9fd8f4", mode="sub")]
    skin = lambda n, spots, r, c: grp(n, [grp("spots", spots), ball("skin", [0, .32, 0], 2*r, c, mode="intersect")])  # painted on the dome, barely proud
    inner = [skin("petals", [cyl(f"p{i}", [.17*math.cos(i*math.tau/5), .8, .17*math.sin(i*math.tau/5)], .13, .5, "#e8589a") for i in range(5)], .507, "#e8589a"),
             skin("middle", [cyl("m", [0, .8, 0], .11, .5, YEL)], .515, YEL), *[ball(f"b{i}", [.42*math.cos(a), .42+.14*(i % 2), .42*math.sin(a)], .12, c) for i, (a, c) in enumerate(((.3, YEL), (1.4, WHITE), (2.6, YEL), (3.7, WHITE), (5.0, YEL), (5.9, WHITE)))]]
    foot = [cyl("felt", [0, .045, 0], .46, .09, "#2f5f4a")]
    return H(["paper weight", "glass weight"], "Round glass paperweight dome with a pink flower inside.", {"Clear_glass": base, "Flower": inner, "Felt": foot}, setting=("office",))

def hairbrush(t, d):
    c = "#e8589a"
    body = [S("cylinder", "head", [0, .2, -.42], [.62, .18, .86], c, round=.4), rod("neck", [0, .2, -.05], [0, .2, .2], .08, c), span("handle", -.11, .11, .12, .28, .1, .85, c, round=.7), cyl("hang", [0, .2, .74], .04, .3, c, mode="sub")]
    pad = [S("cylinder", "pad", [0, .3, -.42], [.48, .06, .7], "#2b2f36", round=.3)]
    br = [grp(f"r{i}", [rod("b", [x, .3, z], [x, .5, z], .024, WHITE), ball("t", [x, .5, z], .065, WHITE)]) for i, (x, z) in enumerate((x, -.42+z) for x in (-.15, -.05, .05, .15) for z in (-.24, -.12, 0, .12, .24) if (x/.21)**2+(z/.32)**2 < 1)]
    return H(["hair brush", "brush"], "Pink hairbrush with rows of white-tipped bristles.", {"Plastic": body, "Rubber": pad, "Plastic_bristles": br}, mount="surface", setting=("home", "bath"))

def bandage(t, d):
    w, p, k = "#f8f4ea", "#e8b080", "#f4d4b0"
    roll = [zcyl("roll", [-.45, .28, -.2], .28, .34, w, round=.06), zcyl("bore", [-.45, .28, -.2], .07, .8, "#d8d0c0", mode="sub"), *[zcyl(f"ln{i}", [-.45, .28, -.035], r, .03, "#d8d0c0") for i, r in enumerate(())],
            span("tail", -.45, .15, 0, .045, -.37, -.03, w, round=.2), box("fray", [.17, .02, -.2], [.1, .06, .08], w, mode="sub", rotate=[0, 45, 0])]
    roll += [ring("spiral", 0, .03, .19, .16, "#d8d0c0")]
    roll[-1] = grp("spiral", [ring("r", -.015, .015, .19, .165, "#d8d0c0")], at=[-.45, .28, -.035], rotate=[90, 0, 0])
    plaster = [grp("plaster", [slab("s", (0, 0, 0), .9, .05, .28, .02, p), S("cylinder", "l", [-.42, 0, 0], [.28, .05, .28], p), S("cylinder", "r", [.42, 0, 0], [.28, .05, .28], p),
                               box("pad", [0, .025, 0], [.3, .04, .22], k, round=.2), grp("dots", [cyl("d", [.3, .02, 0], .022, .03, "#a8704a"), cyl("e", [.42, .02, .055], .022, .03, "#a8704a"), cyl("f", [.42, .02, -.055], .022, .03, "#a8704a")], mirror="x")], at=[.16, .03, .08], rotate=[0, 18, 0])]
    return H(["plaster", "band aid", "sticking plaster", "gauze"], "Rolled white bandage with its end unwound, beside a tan sticking plaster.", {"Cotton": roll, "Plastic": plaster}, setting=("hospital", "home"))

def folder(t, d):
    c = "#f0b83c"
    body = [span("back", -.5, .5, 0, .72, -.07, -.02, c), span("tab", -.45, -.08, .7, .83, -.07, -.02, c, round=.25), box("front", [0, .32, .09], [1.0, .66, .05], "#f8cc5a", rotate=[13, 0, 0]), span("spine", -.5, .5, 0, .06, -.07, .05, c)]
    paper = [span("p1", -.45, .43, .04, .77, -.025, .0, WHITE), box("p2", [.03, .42, .02], [.86, .7, .025], "#e8f0fa", rotate=[3, 0, -3]), *[span(f"ln{i}", -.35, .3, .7-i*.07, .715-i*.07, -.0, .012, GREY) for i in range(2)]]
    label = [box("label", [0, .36, .13], [.4, .18, .03], WHITE, rotate=[13, 0, 0])]
    return H(["file", "file folder", "document folder"], "Yellow file folder standing a little open with white papers inside.", {"Cardboard": body, "Paper": paper+label}, setting=SCH)

def clothespin(t, d):
    def leg(n, s): return grp(n, [box("l", [s*.11, .5, 0], [.14, 1.0, .2], "#e0a860", round=.2), box("tipcut", [s*.2, 1.02, 0], [.2, .34, .4], "#e0a860", mode="sub", rotate=[0, 0, s*35]), cyl("notch", [s*.04, .78, 0], .07, .4, "#b9783c", axis="z", mode="sub"),
                                  cyl("seat", [s*.11, .55, 0], .075, .4, "#b9783c", axis="z", mode="sub")], at=[0, 0, 0], rotate=[0, 0, -s*5])
    spring = [ring("coil", -.11, .11, .1, .05, STEEL)]
    spring = [grp("coil", [ring("r", -.115, .115, .11, .055, "#8d949c")], at=[0, .55, 0], rotate=[90, 0, 0]), rod("w1", [-.09, .55, .1], [-.2, .72, .1], .024, "#8d949c"), rod("w2", [.09, .55, .1], [.2, .72, .1], .024, "#8d949c")]
    return H(["clothes pin", "clothes peg", "peg"], "Wooden clothes peg with two legs and a wire spring; modelled large.", {"Wood": [leg("a", -1)], "Wood_leg": [leg("b", 1)], "Steel": spring}, setting=HOME,
             parts={"leg": part(["Wood_leg"], "hinge", [0, .55, 0], [0, 0, 1])}, scale=5)

def postcard(t, d):
    card = [slab("card", (0, .35, 0), 1.0, .7, .05, .03, WHITE)]
    pic = [span("sky", -.45, .45, .2, .65, .01, .033, "#7fccf4"), span("sea", -.45, .45, .05, .24, .012, .037, "#2f8fd6"), cyl("sun", [.25, .5, .02], .09, .03, YEL, axis="z"), tri("isle", .5, .2, .03, GRN, at=(-.18, .22, .028)),
           tri("sail", .14, .22, .03, RED, at=(.2, .14, .035)), span("boat", .11, .31, .1, .15, .02, .052, WD2)]
    back = [span("line", -.01, .01, .1, .6, -.035, -.015, GREY), span("stamp", .25, .4, .45, .62, -.035, -.015, RED), *[span(f"ad{i}", .08, .4, .15+i*.09, .17+i*.09, -.035, -.015, GREY) for i in range(3)]]
    return H(["post card", "greeting card"], "Postcard with a picture of a sunny sea, an island and a sail; stamp and address lines on the back.", {"Cardboard": card, "Paper": pic+back})

def shopping_cart(t, d):
    c = "#b4bec8"
    def bar(n, a, b, r=.022): return rod(n, a, b, r, c)
    basket = []
    top = [(-.34, 1.0, -.45), (.34, 1.0, -.45), (.34, 1.0, .55), (-.34, 1.0, .55)]; bot = [(-.28, .52, -.36), (.28, .52, -.36), (.28, .62, .46), (-.28, .62, .46)]
    for i in range(4):
        basket += [bar(f"t{i}", top[i], top[(i+1) % 4], .03), bar(f"b{i}", bot[i], bot[(i+1) % 4]), bar(f"c{i}", bot[i], top[i])]
    lp = lambda a, b, u: [p+(q-p)*u for p, q in zip(a, b)]
    for j, (i, k, m) in enumerate(((0, 1, 4), (1, 2, 5), (2, 3, 4), (3, 0, 5))):
        basket += [bar(f"v{j}_{n}", lp(bot[i], bot[k], n/m), lp(top[i], top[k], n/m), .017) for n in range(1, m)]
        basket += [bar(f"mid{j}", lp(bot[i], top[i], .5), lp(bot[k], top[k], .5), .017)]
    basket += [bar(f"fl{n}", lp(bot[0], bot[1], n/5), lp(bot[3], bot[2], n/5), .017) for n in range(1, 5)]
    frame = [grp("side", [bar("up", (.28, .17, -.38), (.3, 1.12, -.6), .032), bar("low", (.28, .17, -.38), (.26, .17, .45), .032), bar("fr", (.26, .17, .45), (.28, .62, .46), .032), bar("sup", (.29, .52, -.36), (.29, .55, -.4), .03), bar("hb", (.3, 1.12, -.6), (.34, 1.0, -.45))], mirror="x"), bar("shelf", (-.27, .17, .1), (.27, .17, .1))]
    grip = [rod("handle", [-.34, 1.12, -.6], [.34, 1.12, -.6], .045, RED)]
    wh = [grp(f"w{i}", [xcyl("t", [0, .08, 0], .08, .07, BLK, round=.3), box("fork", [0, .14, 0], [.09, .1, .07], "#70757d")], at=[x, 0, z]) for i, (x, z) in enumerate(((-.27, -.38), (.27, -.38), (-.26, .45), (.26, .45)))]
    return H(["trolley basket", "shopping trolley", "supermarket cart"], "Silver wire shopping cart with a red handle and four little wheels.", {"Steel": basket+frame, "Plastic": grip, "Rubber": wh}, mount="ground", setting=("shop", "market"))

def desk_globe(t, d):
    sea = [ball("globe", [0, .85, 0], 1.0, "#2f8fe0")]
    blobs = [((-.3, .2, .42), (.42, .5, .3)), ((-.18, -.2, .44), (.26, .42, .24)), ((.3, .12, .4), (.34, .34, .3)), ((.34, -.16, .34), (.24, .36, .24)), ((.42, .28, .1), (.4, .3, .5)), ((-.44, .1, -.2), (.3, .44, .4)), ((.1, .28, -.42), (.5, .34, .3)), ((.2, -.26, -.4), (.3, .26, .24))]
    land = [grp("land", [grp("spots", [ball(f"s{i}", [x, .85+y, z], list(s), "#4fb04a") for i, ((x, y, z), s) in enumerate(blobs)]+[ball("pole", [0, 1.32, 0], [.5, .22, .5], WHITE)]), ball("skin", [0, .85, 0], 1.03, "#4fb04a", mode="intersect")])]
    stand = [cyl("base", [0, .05, 0], .36, .1, BRS, round=.3), rod("post", [0, .08, 0], [0, .3, 0], .055, BRS), arc("meridian", [0, .85, 0], .6, .545, .06, BRS, clip=(0, .7, -.7, .7), rotate=[0, 0, -23]),
             rod("pin_s", [-.21, .36, 0], [-.19, .4, 0], .04, BRS), rod("pin_n", [.19, 1.3, 0], [.22, 1.37, 0], .04, BRS), rod("tie", [0, .28, 0], [-.22, .34, 0], .05, BRS)]
    return H(["globe", "world globe", "earth"], "Desk globe with blue seas and green lands, tilted in a brass arc on a round base.", {"Plastic": sea+land, "Brass": stand}, setting=("school", "library"))

def fishbowl(t, d):
    a = math.radians(38); n = (0, math.cos(a), math.sin(a)); at = lambda u: [0, .5+n[1]*u, n[2]*u]
    glass = [ball("bowl", [0, .5, 0], 1.0, "#cdeefa"), ball("in", [0, .5, 0], .9, "#cdeefa", mode="sub"), box("top", at(1.14), [2, 2, 2], "#cdeefa", mode="sub", rotate=[38, 0, 0]), box("bottom", [0, -.3, 0], [2, .7, 2], "#cdeefa", mode="sub"),
             grp("lip", [ring("r", -.035, .035, .49, .415, "#eefaff")], at=at(.14), rotate=[38, 0, 0]), cyl("floor", [0, .08, 0], .34, .07, "#cdeefa")]
    gravel = [ball("g", [0, .12, 0], [.68, .2, .68], "#e8c070"), *[ball(f"p{i}", [x, .2, z], .11, c) for i, (x, z, c) in enumerate(((-.2, .12, "#d8604a"), (.15, .2, "#f4f0e4"), (.22, -.1, "#8a949c"), (-.05, -.18, "#d8604a")))]]
    fish = [ball("body", [.02, .53, .1], [.4, .29, .18], "#ff8a1f"), tri("tail", .24, .18, .05, "#ffa83c", at=(-.3, .53, .1), rotate=[0, 0, -90]), tri("fin", .14, .1, .05, "#ffa83c", at=(0, .62, .1)), ball("eye", [.12, .57, .17], .065, WHITE), ball("pupil", [.135, .57, .2], .035, BLK)]
    weed = [*tube("w", [(-.2, .15, -.1), (-.26, .35, -.1), (-.18, .5, -.1), (-.24, .66, -.1)], .03, GRN), *tube("w2", [(-.12, .15, -.15), (-.08, .3, -.15), (-.13, .44, -.15)], .028, "#2f8f3f"), ball("lf", [-.14, .25, .02], .001, GRN, mode="sub")]
    fish += [rod("hold", [-.2, .5, -.1], [-.14, .53, .08], .012, "#2f8f3f")]
    return H(["fish bowl", "goldfish bowl", "goldfish"], "Round glass fishbowl with an orange goldfish, pebbles and green weed.", {"Clear_glass": glass, "Sand": gravel, "Fish": fish, "Leaf": weed}, hollow=("Clear_glass",),
             sockets={"water": {"for": "water", "at": [0, .72, 0], "size": .7}})

def toolbox(t, d):
    c, dk = "#d8362c", "#a82820"
    body = [span("tub", -.65, .65, 0, .42, -.3, .3, c, round=.06), span("rim", -.67, .67, .36, .43, -.32, .32, dk), span("rib", -.66, .66, .13, .17, -.315, .315, dk)]
    lid = [span("lid", -.66, .66, .43, .56, -.31, .31, c, round=.25), *tube("h", [(-.3, .54, 0), (-.25, .76, 0), (.25, .76, 0), (.3, .54, 0)], .04, BLK)]
    latch = [grp("latch", [span("l", .28, .42, .3, .48, .3, .36, CHR, round=.2), ball("s", [.35, .34, .36], .05, "#8d949c")], mirror="x")]
    return H(["tool box", "tool chest"], "Red steel toolbox with a lid, a black carry handle and two silver latches.", {"Steel": body+latch, "Steel_lid": lid}, mount="ground", setting=WORK, hollow=("Steel",),
             parts={"lid": part(["Steel_lid"], "hinge", [0, .43, -.31], [1, 0, 0])})

def sledgehammer(t, d):
    head = [xcyl("head", [0, .17, 0], .17, .62, "#5a626c", round=.12), xcyl("faceL", [-.33, .17, 0], .15, .07, "#8d949c", round=.2), xcyl("faceR", [.33, .17, 0], .15, .07, "#8d949c", round=.2), box("wedge", [0, .17, -.17], [.1, .08, .06], BRS)]
    handle = [rod("h", [0, .17, .1], [0, .17, 1.55], .065, "#d8a860"), rod("end", [0, .17, 1.45], [0, .17, 1.6], .085, "#d8a860")]
    grip = [rod("grip", [0, .17, 1.05], [0, .17, 1.45], .08, BLK)]
    return H(["sledge hammer", "big hammer", "maul"], "Heavy sledgehammer with a thick dark steel head and a long wooden handle.", {"Steel": head, "Wood": handle, "Rubber": grip}, mount="held", setting=WORK)

def handcuffs(t, d):
    c = CHR
    cuffs = [grp(f"cuff{s}", [oring("o", [0, 0, 0], .34, .28, .09, .1, c), box("seam", [0, 0, -.28*s*0+0], [.02, .3, .02], "#5a626c", mode="sub"), span("lock", -.36 if s > 0 else .2, -.2 if s > 0 else .36, -.07, .07, -.12, .12, "#8d949c", round=.2), cyl("key", [-s*.28, .07, 0], .03, .05, BLK)], at=[s*.6, .07, 0]) for s in (-1, 1)]
    links = [oring(f"l{i}", [x, .07, 0], .1, .07, .032, .045, c, axis="y" if i % 2 == 0 else "z") for i, x in enumerate((-.22, -.07, .08, .22))]
    return H(["toy handcuffs", "cuffs", "police toy"], "Pair of silver toy handcuffs joined by a short chain.", {"Plastic": cuffs+links}, setting=PLAY)

def picture_frame(t, d):
    wood = [slab("frame", (0, .55, 0), 1.4, 1.1, .12, .04, "#e0a830"), span("open", -.56, .56, .15, .95, .0, .2, "#b9841c", mode="sub"), *[ball(f"k{i}", [x, y, .06], .11, "#b9841c") for i, (x, y) in enumerate(((-.62, .08), (.62, .08), (-.62, 1.02), (.62, 1.02)))]]
    pic = [span("sky", -.58, .58, .13, .97, -.04, .01, "#8fd0f4"), tri("m", .8, .45, .03, "#7a8ab0", at=(-.18, .35, .012)), tri("snow", .25, .14, .034, WHITE, at=(-.18, .662, .014)), span("field", -.57, .57, .14, .4, .0, .04, "#6cc85a"), cyl("sun", [.34, .77, .01], .1, .03, YEL, axis="z"),
           cyl("trunk", [.32, .42, .045], .025, .18, WD2), ball("tree", [.32, .57, .045], [.24, .24, .07], "#2f8f3f")]
    return H(["painting", "photo frame", "picture"], "Golden picture frame holding a landscape of a mountain, a field, a tree and the sun.", {"Wood": wood, "Canvas": pic}, mount="wall")

def curtain(t, d):
    c, d2 = "#c8354a", "#a82840"
    def drape(s): return [rod(f"f{i}", [s*(.82-i*.17), 1.86, .04*(i % 2)], [s*(.82-i*.17+(.06*i if i else 0)), .85, .04*(i % 2)], .105, c if i % 2 else d2) for i in range(4)]+[rod(f"g{i}", [s*(.82-i*.17+.06*i), .88, .04*(i % 2)], [s*(.86-i*.11), .06, .04*(i % 2)], .095, c if i % 2 else d2) for i in range(4)]
    cloth = drape(-1)+drape(1)+[span("valance", -.95, .95, 1.74, 1.94, -.09, .12, c, round=.4)]
    ties = [grp("tie", [span("t", .38, .93, .8, .92, -.11, .16, YEL, round=.4)], mirror="x")]
    rail = [rod("rod", [-1.05, 1.96, 0], [1.05, 1.96, 0], .04, BRS), grp("end", [ball("e", [1.07, 1.96, 0], .14, BRS)], mirror="x")]
    return H(["curtains", "drapes"], "Pair of red curtains tied back with yellow bands on a brass rod.", {"Cloth": cloth+ties, "Brass": rail}, mount="wall")

def hanger_(t, d):
    wood = [*tube("s", [(0, .42, 0), (.45, .24, 0), (.62, .12, 0)], .048, "#c98a44"), *tube("sl", [(0, .42, 0), (-.45, .24, 0), (-.62, .12, 0)], .048, "#c98a44"), rod("bar", [-.6, .11, 0], [.6, .11, 0], .035, "#c98a44")]
    metal = [rod("neck", [0, .42, 0], [0, .6, 0], .027, CHR), arc("hook", [-.1, .66, 0], .13, .08, .05, CHR, clip=(-.14, .15, -.015, .15)), rod("j", [0, .58, 0], [.008, .67, 0], .027, CHR)]
    return H(["coat hanger", "clothes hanger"], "Wooden clothes hanger with a metal hook and a trouser bar.", {"Wood": wood, "Steel": metal}, mount="wall")

def chain(t, d):
    links = [oring(f"l{i}", [-.9+i*.3, .14 if i % 2 else .045, 0], .22, .14, .07, .09, "#8d949c", axis="y") if i % 2 == 0 else oring(f"l{i}", [-.9+i*.3, .14, 0], .22, .14, .07, .09, "#aab4bc", axis="z") for i in range(7)]
    for i in range(0, 7, 2): links[i]["at"][1] = .14
    return H(["chains", "steel chain"], "Short length of chunky steel chain with seven links.", {"Iron": links}, mount="ground", setting=WORK)

def perfume_bottle(t, d):
    glass = [ball("body", [0, .38, 0], [.82, .72, .42], "#f4a0c8"), box("flat", [0, -.3, 0], [2, .68, 2], "#f4a0c8", mode="sub"), cyl("foot", [0, .07, 0], .24, .14, "#f4a0c8"), cyl("neck", [0, .77, 0], .09, .14, "#f4a0c8")]
    cap = [cyl("collar", [0, .85, 0], .13, .08, BRS), ball("stopper", [0, 1.02, 0], [.3, .3, .2], "#d8589a"), cyl("s", [0, .9, 0], .07, .1, BRS)]
    bulb = [*tube("h", [(.1, .84, 0), (.34, .86, 0), (.46, .62, 0), (.6, .3, 0)], .032, BRS), ball("bulb", [.64, .18, 0], [.34, .36, .34], "#8a4fd0"), cyl("tas", [.64, .0, 0], .05, .08, BRS)]
    return H(["perfume", "scent bottle"], "Pink glass perfume bottle with a gold collar and a squeeze bulb.", {"Clear_glass": glass, "Brass": cap, "Rubber": bulb}, setting=BED, hollow=("Clear_glass",))

def crib(t, d):
    c = "#f6f2e8"
    posts = [grp("post", [span("p", .6, .7, 0, 1.05, .32, .42, c, round=.2), ball("k", [.65, 1.08, .37], .13, "#8fd0e8")], mirror="xz")]
    rails = [grp("long", [span("top", -.65, .65, .9, .98, .34, .4, c), span("low", -.65, .65, .34, .42, .34, .4, c), *[rod(f"b{i}", [-.5+i*.125, .4, .37], [-.5+i*.125, .92, .37], .024, c) for i in range(9)]], mirror="z"),
             grp("end", [span("panel", .62, .68, .34, .9, -.36, .36, c), span("top", .61, .69, .9, .98, -.36, .36, c), cyl("moon", [.69, .65, 0], .13, .03, "#8fd0e8", axis="x")], mirror="x")]
    bed = [span("base", -.62, .62, .34, .42, -.35, .35, c), span("mattress", -.62, .62, .4, .54, -.34, .34, WHITE, round=.3), span("blanket", -.15, .62, .5, .6, -.345, .345, "#8fd0e8", round=.3), ball("pillow", [-.42, .56, 0], [.3, .13, .46], "#ffc8da")]
    return H(["cot", "baby bed", "cradle"], "White baby crib with barred sides, a mattress, a pillow and a blue blanket.", {"Lumber": posts+rails, "Cotton": bed}, mount="ground", setting=BED)

# ---------------------------------------------------------------- toys, sport, music
def kaleidoscope(t, d):
    tube_ = [xcyl("tube", [0, .24, 0], .22, 1.3, "#2f62c8", round=.05)]+[xcyl(f"b{i}", [x, .24, 0], .228, .1, c) for i, (x, c) in enumerate(((-.3, RED), (-.05, YEL), (.2, GRN)))]
    cap = [xcyl("front", [.68, .24, 0], .245, .14, BRS, round=.15), xcyl("eye", [-.68, .24, 0], .2, .1, BRS), xcyl("peep", [-.74, .24, 0], .07, .06, BLK)]
    lens = [xcyl("glass", [.745, .24, 0], .19, .04, "#cdeefa")]+[box(f"j{i}", [.765, .24+.09*math.sin(a), .09*math.cos(a)], [.03, .08, .08], c, rotate=[i*25, 0, 0]) for i, (a, c) in enumerate(((0, RED), (1.26, YEL), (2.5, GRN), (3.77, BLUE), (5.0, PINK)))]
    return H(["kaleidoscope toy", "pattern tube"], "Toy kaleidoscope: a striped blue tube with a peephole and coloured beads in the end.", {"Cardboard": tube_, "Brass": cap, "Clear_glass": lens}, mount="held", setting=PLAY)

def pinwheel(t, d):
    blades = []
    for i, c in enumerate((RED, YEL, GRN, BLUE)):
        blades.append(grp(f"v{i}", [grp("t", [tri("a", .46, .46, .04, c, at=(0, 0, 0))], at=[.23, .0, 0]), box("cut", [.47, .25, 0], [.01, .01, .01], c, mode="sub")], at=[0, 0, .004*i], rotate=[0, 0, i*90+10]))
    stick = [rod("stick", [0, -1.15, -.08], [0, 0, -.08], .04, "#e8c88a"), rod("pin", [0, 0, -.08], [0, 0, .08], .03, "#8d949c")]
    hub = [ball("hub", [0, 0, .07], .12, WHITE)]
    return H(["windmill toy", "wind spinner", "whirligig"], "Toy pinwheel with four coloured paper sails on a stick.", {"Paper": [grp("wheel", blades)], "Lumber": stick[:1], "Plastic": hub+stick[1:]}, mount="held", setting=("festival", "garden"),
             parts={"wheel": part(["Paper", "Plastic"], "spin", [0, 0, 0], [0, 0, 1])})

def sparkler(t, d):
    wire_ = [rod("wire", [0, 0, 0], [0, .75, 0], .022, "#aab4bc")]
    coat = [rod("coat", [0, .62, 0], [0, 1.4, 0], .036, "#8a8078", round=1), *[ball(f"g{i}", [.032*math.cos(i*2.4), .66+i*.078, .032*math.sin(i*2.4)], .032, "#b8aca0") for i in range(10)]]
    grip = [rod("grip", [0, 0, 0], [0, .22, 0], .038, RED)]
    return H(["sparkler stick", "firework stick"], "Unlit sparkler: a thin wire with a grey coated top.", {"Steel": wire_, "Gunpowder": coat, "Paper": grip}, mount="held", setting=("festival",),
             sockets={"flame": {"for": "fire", "at": [0, 1.4, 0], "size": .12}})

def pinball_machine(t, d):
    c, t_ = "#8a3fc8", math.radians(7)
    cab = [grp("table", [box("body", [0, 0, 0], [.72, .24, 1.35], c, round=.08), box("well", [0, .12, 0], [.62, .14, 1.25], "#ffd23c", mode="sub")], at=[0, .92, .05], rotate=[7, 0, 0]),
           span("back", -.4, .4, 1.0, 1.75, -.78, -.56, c, round=.08), grp("legs", [rod("f", [.3, 0, .62], [.3, .82, .6], .04, CHR), rod("b", [.3, 0, -.55], [.3, .92, -.55], .04, CHR)], mirror="x")]
    field = [grp("field", [box("floor", [0, .06, 0], [.64, .03, 1.27], "#3fc0c8"), *[cyl(f"bump{i}", [x, .11, z], .065, .09, c_) for i, (x, z, c_) in enumerate(((-.14, -.3, RED), (.14, -.3, BLUE), (0, -.08, RED)))],
                           box("fl", [-.11, .1, .42], [.18, .06, .05], RED, rotate=[0, -28, 0]), box("fr", [.11, .1, .42], [.18, .06, .05], RED, rotate=[0, 28, 0]), ball("ball", [.22, .11, .2], .07, CHR), box("lane", [.24, .09, .1], [.025, .05, .7], CHR),
                           *[cyl(f"dot{i}", [-.2+i*.1, .08, -.5], .03, .03, YEL) for i in range(5)]], at=[0, .92, .05], rotate=[7, 0, 0])]
    glassy = [span("art", -.34, .34, 1.08, 1.68, -.58, -.54, "#2b2f6a"), star_("st", (0, 1.4, -.53), .2, .09, .03, YEL), *[ball(f"l{i}", [x, y, -.54], .08, c_) for i, (x, y, c_) in enumerate(((-.24, 1.58, RED), (.24, 1.58, GRN), (-.24, 1.19, BLUE), (.24, 1.19, PINK)))]]
    knobs = [grp("btn", [xcyl("b", [.37, .97, .5], .04, .07, RED)], mirror="x"), rod("plunger", [.25, .82, .68], [.25, .8, .82], .025, CHR), ball("pk", [.25, .8, .83], .08, RED)]
    return H(["pinball", "arcade game", "flipper machine"], "Purple pinball machine with a sloping playfield, bumpers, flippers and a lit back board.", {"Lumber": cab, "Plastic": field+knobs, "Lamp": glassy}, mount="ground", setting=("arena", "festival"))

def confetti(t, d):
    cols = [RED, YEL, BLUE, GRN, PINK, PUR, ORG]
    base = [lathe("mound", [0, .07, 0], [[.55, -.07], [.4, .0], [.12, .09]], "#f4e8c8")]
    rnd = random.Random(5); bits = []
    for i in range(90):
        a, q = i*137.5, math.sqrt((i+.4)/90); r = .62*q
        bits.append(box(f"c{i}", [r*math.cos(math.radians(a)), .035+.14*max(0, 1-q*1.15)+rnd.uniform(0, .025), r*math.sin(math.radians(a))], [.13, .04, .09], cols[i % 7], rotate=[rnd.uniform(-25, 25), rnd.uniform(0, 180), rnd.uniform(-25, 25)]))
    return H(["party confetti", "paper bits"], "Small pile of bright paper confetti.", {"Paper": base+bits}, mount="ground", setting=("festival",))

def kazoo(t, d):
    c = "#e8362c"
    body = [lathe("barrel", [0, .18, 0], [[.07, -.6], [.11, -.4], [.17, .2], [.19, .6]], c, rotate=[0, 0, 90]), xcyl("mouth", [-.63, .18, 0], .045, .2, "#3a1410", mode="sub"), xcyl("open", [.63, .18, 0], .14, .2, "#8a1a14", mode="sub")]
    top = [cyl("turret", [.05, .34, 0], .12, .13, BRS), ring("cap", .39, .43, .13, .07, BRS, at=(.05, 0, 0)), cyl("skin", [.05, .4, 0], .08, .025, WHITE)]
    return H(["kazoo flute", "buzzer whistle"], "Red kazoo with a gold round buzzer on top.", {"Plastic": body, "Brass": top}, mount="held", setting=PLAY)

def accordion(t, d):
    c = "#c8261e"
    ends = [span("left", -.6, -.34, 0, .9, -.22, .22, c, round=.15), span("right", .34, .6, 0, .9, -.22, .22, c, round=.15), *tube("strap", [(-.56, .2, .2), (-.68, .45, .2), (-.56, .7, .2)], .03, BLK)]
    bellows = [span("core", -.36, .36, .06, .84, -.16, .16, "#2b2f36"), grp("folds", [box("f", [0, .45, 0], [.055, .84, .41], "#f4ecd8", round=.2)], repeat=lin(6, 1, 1, .122, 0, 0))]
    keys = [span("board", .38, .57, .08, .82, .2, .25, BLK), *[span(f"k{i}", .39, .56, .1+i*.089, .175+i*.089, .22, .29, WHITE) for i in range(8)]]
    btns = [ball(f"b{i}{j}", [-.54+i*.085, .28+j*.12, .23], .06, WHITE) for i in range(3) for j in range(4)]
    return H(["squeezebox", "concertina"], "Red accordion with a pleated bellows, piano keys on one side and round buttons on the other.", {"Lumber": ends, "Cardboard": bellows, "Plastic": keys+btns}, mount="held", setting=("festival", "school"))

def amplifier(t, d):
    case = [span("box", -.55, .55, 0, .85, -.25, .25, BLK, round=.08), span("front", -.49, .49, .08, .62, .2, .35, BLK, mode="sub"), *tube("h", [(-.2, .84, 0), (-.17, .93, 0), (.17, .93, 0), (.2, .84, 0)], .03, "#4a4f58")]
    cloth = [span("grille", -.49, .49, .08, .62, .14, .21, "#8a8070"), zcyl("speaker", [0, .35, .21], .23, .03, "#5a5248"), zcyl("cone", [0, .35, .225], .09, .03, BLK), *[span(f"ln{i}", -.49, .49, .14+i*.11, .155+i*.11, .2, .222, "#6a6258") for i in range(5)]]
    panel = [span("panel", -.49, .49, .66, .8, .23, .27, CHR), *[zcyl(f"k{i}", [-.34+i*.14, .73, .29], .042, .07, BLK) for i in range(4)], ball("led", [.36, .73, .27], .055, RED)]
    corners = [grp("c", [box("a", [.53, .83, .23], [.09, .09, .09], CHR, round=.3), box("b", [.53, .04, .23], [.09, .09, .09], CHR, round=.3)], mirror="x")]
    return H(["amp", "guitar amp", "speaker box"], "Black guitar amplifier with a cloth speaker front, a row of knobs and a carry handle.", {"Plywood": case, "Cloth": cloth, "Steel": panel+corners}, mount="ground", setting=MUSIC)

def clarinet(t, d):
    k = "#23262c"
    body = [rod("tube", [-.75, .12, 0], [.55, .12, 0], .07, k, round=.05), lathe("bell", [.7, .12, 0], [[.14, -.17], [.09, -.02], [.072, .17]], k, rotate=[0, 0, 90]), xcyl("open", [.88, .12, 0], .1, .14, "#101216", mode="sub"),
            lathe("mouth", [-.88, .12, 0], [[.062, -.13], [.028, .13]], k, rotate=[0, 0, 90])]
    metal = [*[xcyl(f"r{i}", [x, .12, 0], .082, .045, CHR) for i, x in enumerate((-.72, -.3, .25, .55))], *[cyl(f"key{i}", [x, .195, 0], .038, .035, CHR) for i, x in enumerate((-.6, -.48, -.18, -.04, .1, .38))],
             rod("lever", [-.55, .2, .045], [-.25, .2, .045], .014, CHR), rod("lever2", [-.02, .2, -.045], [.34, .2, -.045], .014, CHR)]
    reed = [box("reed", [-.93, .085, 0], [.14, .025, .055], "#d8a860")]
    return H(["woodwind", "clarinet pipe"], "Black clarinet with silver keys and rings and a flared bell.", {"Ebony": body, "Steel": metal, "Cane": reed}, mount="held", setting=MUSIC)

def cello(t, d):
    c, dk = "#b8571e", "#3a2418"
    body = [zcyl("low", [0, .55, 0], .36, .22, c, round=.1), zcyl("up", [0, 1.08, 0], .27, .22, c, round=.1), span("waist", -.24, .24, .65, 1.02, -.11, .11, c), grp("bouts", [cyl("c", [.34, .85, 0], .13, .5, c, axis="z", mode="sub")], mode="sub", mirror="x")]
    holes = [grp("f", [rod("s", [.15, .62, .12], [.11, .92, .12], .018, dk)], mirror="x")]
    neck = [span("neck", -.045, .045, 1.3, 1.82, -.03, .06, c), span("board", -.05, .05, .85, 1.8, .1, .15, dk), span("nk", -.04, .04, 1.3, 1.8, .05, .11, dk), span("pegbox", -.06, .06, 1.8, 1.98, -.03, .07, c), xcyl("scroll", [0, 2.02, .02], .075, .11, c),
            grp("pegs", [xcyl("a", [.1, 1.85, .02], .025, .12, dk), xcyl("b", [.1, 1.93, .02], .025, .12, dk)], mirror="x")]
    steel = [*[rod(f"str{i}", [x, .5, .19], [x, 1.82, .16], .008, CHR) for i, x in enumerate((-.03, -.01, .01, .03))], span("bridge", -.09, .09, .56, .6, .1, .2, "#e0b060"), tri("tail", .14, .3, .05, dk, at=(0, .52, .135), rotate=[0, 0, 180]), rod("tp", [0, .22, .11], [0, .52, .13], .02, dk), rod("spike", [0, 0, 0], [0, .22, 0], .025, CHR)]
    return H(["violoncello", "big violin"], "Warm brown cello with f-shaped slots, a long neck with a scroll, four strings and a floor spike.", {"Wood": body+holes+neck, "Steel": steel}, mount="ground", setting=MUSIC)

def slingshot(t, d):
    c = "#a86a32"
    wood = [rod("stem", [0, .07, 0], [0, .65, 0], .085, c), *tube("fk", [(0, .6, 0), (.22, .78, 0), (.3, 1.15, 0)], .065, c), *tube("fkl", [(0, .6, 0), (-.22, .78, 0), (-.3, 1.15, 0)], .065, c)]
    wrap = [*[ring(f"w{i}", .12+i*.09, .17+i*.09, .098, .05, "#e8453c") for i in range(4)], grp("tip", [ring("r", 1.06, 1.12, .08, .04, "#e8453c", at=(.29, 0, 0))], mirror="x")]
    band = [*tube("b", [(.3, 1.1, .02), (.2, .95, .3), (.07, .9, .45)], .028, "#e8c020"), *tube("bl", [(-.3, 1.1, .02), (-.2, .95, .3), (-.07, .9, .45)], .028, "#e8c020")]
    pouch = [span("pouch", -.1, .1, .84, .96, .42, .48, "#6a4228", round=.3)]
    return H(["sling shot", "catapult"], "Wooden forked slingshot with a yellow rubber band and a leather pouch.", {"Wood": wood, "Cloth": wrap, "Rubber": band, "Leather": pouch}, mount="held", setting=PLAY)

def beanbag(t, d):
    c = "#3fae5a"
    body = [ball("base", [0, .3, 0], [1.2, .7, 1.15], c), ball("back", [0, .55, -.25], [.9, .75, .65], c, blend=.12), ball("dent", [0, .8, .2], [.82, .5, .72], "#267a40", mode="sub", blend=.06), box("floor", [0, -.5, 0], [2, 1, 2], c, mode="sub")]
    seam = [rod("tab", [0, .9, -.3], [0, .98, -.32], .045, YEL), ball("loop", [0, .99, -.32], [.15, .08, .08], YEL), ring("piping", .12, .16, .0, .0, c)][:2]
    return H(["bean bag", "bean bag chair"], "Squashy green beanbag chair with a dent to sit in.", {"Cloth": body+seam}, mount="ground", setting=BED)

def golf_set(t, d):
    shaft = [rod("shaft", [-.3, .1, 0], [.25, 1.5, -.15], .028, CHR)]
    head = [box("head", [-.42, .09, 0], [.3, .16, .14], "#8d949c", round=.35, rotate=[0, 0, -8]), rod("hosel", [-.33, .1, 0], [-.27, .2, -.008], .045, "#8d949c"), *[span(f"g{i}", -.52, -.34, .055+i*.04, .068+i*.04, .06, .09, "#5a626c", mode="sub") for i in range(3)]]
    grip = [rod("grip", [.13, 1.2, -.11], [.27, 1.55, -.155], .048, BLK)]
    tee = [lathe("tee", [.2, .11, .2], [[.02, -.11], [.035, .03], [.085, .11]], RED)]
    ball_ = [ball("ball", [.2, .32, .2], .24, WHITE), *[ball(f"dp{i}", [.2+.12*math.cos(a)*math.cos(e), .32+.12*math.sin(e), .2+.12*math.sin(a)*math.cos(e)], .035, "#e8ecf0", mode="sub") for i, (a, e) in enumerate((a*.8+(e > 0)*.4, e) for e in (-.4, .15, .7) for a in range(8))]]
    mat = [cyl("turf", [0, -.02, .05], .62, .05, "#4fb04a")]
    return H(["golf", "golf club", "golf ball"], "Golf club with a red tee and a dimpled white ball on a round patch of turf.", {"Steel": shaft+head, "Rubber": grip, "Wood": tee, "Plastic": ball_, "Grass": mat}, mount="ground", setting=("garden",))

def soccer_goal(t, d):
    f = [grp("side", [rod("post", [1.5, 0, .45], [1.5, 1.7, .45], .075, WHITE), rod("top", [1.5, 1.7, .45], [1.5, 1.7, -.15], .05, WHITE), rod("back", [1.5, 1.7, -.15], [1.5, .05, -.75], .05, WHITE), rod("low", [1.5, .05, .45], [1.5, .05, -.75], .05, WHITE)], mirror="x"),
         rod("bar", [-1.5, 1.7, .45], [1.5, 1.7, .45], .075, WHITE), rod("bb", [-1.5, .05, -.75], [1.5, .05, -.75], .05, WHITE), rod("bt", [-1.5, 1.7, -.15], [1.5, 1.7, -.15], .05, WHITE)]
    n = "#d8dee4"; r = .032
    net = [rod(f"v{i}", [-1.25+i*.25, 1.7, -.15], [-1.25+i*.25, .05, -.75], r, n) for i in range(11)]+[rod(f"tp{i}", [-1.25+i*.25, 1.7, -.15], [-1.25+i*.25, 1.7, .45], r, n) for i in range(11)]
    net += [rod(f"h{j}", [-1.5, 1.7-u*1.65, -.15-u*.6], [1.5, 1.7-u*1.65, -.15-u*.6], r, n) for j, u in enumerate((.17, .34, .5, .67, .84))]+[rod("th", [-1.5, 1.7, .15], [1.5, 1.7, .15], r, n)]
    net += [grp("sn", [rod(f"s{j}", [1.5, 1.7-u*1.65, .45], [1.5, 1.7-u*1.65, -.15-u*.6], r, n) for j, u in enumerate((.25, .5, .75))]+[rod("sv", [1.5, 1.7, .15], [1.5, .05, .15], r, n), rod("sv2", [1.5, 1.45, -.18], [1.5, .05, -.2], r, n)], mirror="x")]
    return H(["soccer goal", "football goal", "goalposts", "net"], "White soccer goal with a square mesh net.", {"Steel": f, "Rope": net}, mount="ground", setting=("arena", "school"))

def goggles(t, d):
    frame = [grp("cup", [oring("rim", [.32, .25, 0], .31, .23, .08, .2, BLUE, axis="z")], mirror="x"), rod("bridge", [-.06, .28, .04], [.06, .28, .04], .05, BLUE)]
    lens = [grp("lens", [S("cylinder", "l", [.32, .25, .02], [.49, .08, .33], "#8fe0f4", axis="z")], mirror="x")]
    for x in lens[0]["children"]: x["size"] = [.49, .08, .33]
    strap = [grp("s", tube("st", [(.6, .26, -.04), (.66, .26, -.3), (.45, .26, -.62)], .05, "#2b2f36"), mirror="x"), rod("bk", [-.45, .26, -.62], [.45, .26, -.62], .05, "#2b2f36")]
    return H(["swim goggles", "swimming goggles", "safety goggles"], "Blue swimming goggles with two round lenses and a black strap.", {"Plastic": frame, "Clear_glass": lens, "Rubber": strap}, mount="surface", setting=("bath",))

def pogo_stick(t, d):
    steel = [rod("lower", [0, .12, 0], [0, .72, 0], .045, CHR), rod("tube", [0, .66, 0], [0, 1.45, 0], .075, RED), rod("top", [0, 1.4, 0], [0, 1.55, 0], .05, RED), rod("bar", [-.33, 1.55, 0], [.33, 1.55, 0], .04, CHR),
             rod("peg", [-.28, .72, 0], [.28, .72, 0], .05, CHR)]
    spring = [ring(f"c{i}", .24+i*.085, .285+i*.085, .11, .035, "#5a626c") for i in range(5)]
    rubber = [rod("g", [.2, 1.55, 0], [.4, 1.55, 0], .065, BLK, mirror="x"), span("step", .09, .32, .7, .8, -.09, .09, BLK, mirror="x"), lathe("foot", [0, .09, 0], [[.12, -.09], [.1, .0], [.06, .09]], BLK)]
    return H(["pogo", "jumping stick", "hopper"], "Red pogo stick with a spring, two foot pegs and black handle grips.", {"Steel": steel+spring, "Rubber": rubber}, mount="ground", setting=PLAY)

def board_(n, L_, w, y, th, c, nose=.0):
    return [span("mid", -w/2, w/2, y, y+th, -L_/2+w/2, L_/2-w/2, c), S("cylinder", "front", [0, y+th/2, L_/2-w/2], [w, th, w], c), S("cylinder", "back", [0, y+th/2, -L_/2+w/2], [w, th, w], c)]

def snowboard(t, d):
    c = "#2f8fd6"
    deck = [S("cylinder", "deck", [0, .08, 0], [.34, .06, 1.62], c, round=.2), span("mid", -.15, .15, .05, .11, -.55, .55, c),
            span("s1", -.155, .155, .055, .118, .42, .5, WHITE), span("s2", -.14, .14, .055, .118, .55, .6, YEL), span("s3", -.155, .155, .055, .118, -.5, -.42, WHITE), tri("mt", .24, .2, .02, WHITE, at=(0, .115, .1), rotate=[-90, 0, 0])]
    bind = [grp(f"b{i}", [box("plate", [0, 0, 0], [.3, .04, .18], BLK, round=.2), box("heel", [-.13, .08, 0], [.05, .15, .17], BLK, round=.3), box("strap", [.02, .09, 0], [.24, .035, .06], "#e8453c"), box("sp", [.13, .05, 0], [.04, .09, .06], "#e8453c")], at=[0, .13, z], rotate=[0, a, 0]) for i, (z, a) in enumerate(((.27, 12), (-.27, -8)))]
    return H(["snow board"], "Blue snowboard with white stripes and two black foot bindings.", {"Plywood": deck, "Plastic": bind}, mount="ground", setting=("mountain",))

def surfboard(t, d):
    c = "#ffd23c"
    deck = [S("cylinder", "deck", [0, 1.05, 0], [.62, 2.1, .12], c, axis="y", round=.4), span("stripe", -.04, .04, .12, 2.0, .045, .068, RED), span("stripeb", -.04, .04, .12, 2.0, -.068, -.045, RED),
            span("band", -.3, .3, .55, .68, .035, .066, "#2fa9c8"), span("band2", -.3, .3, .72, .78, .035, .066, "#2fa9c8")]
    deck = [ball("deck", [0, 1.05, 0], [.62, 2.15, .16], c), ball("s", [0, 1.05, .004], [.12, 2.17, .165], RED), grp("band", [box("a", [0, .6, 0], [.7, .14, .3], "#2fa9c8"), ball("k", [0, 1.05, 0], [.625, 2.16, .167], "#2fa9c8", mode="intersect")])]
    fin = [box("fin", [0, .32, -.12], [.05, .3, .14], "#e8453c", rotate=[25, 0, 0])]
    stand = [cyl("sand", [0, .02, 0], .3, .08, "#e8d08a", round=.4)]
    return H(["surf board"], "Yellow surfboard with a red centre stripe and a fin, stood upright in a little sand.", {"Foam": deck, "Plastic": fin, "Sand": stand}, mount="ground", setting=("harbour",))

def yo_yo(t, d):
    c = "#e8362c"
    body = [grp("half", [zcyl("disc", [0, .5, .15], .5, .2, c, round=.35), zcyl("face", [0, .5, .255], .3, .03, YEL), star_("st", (0, .5, .272), .2, .09, .025, BLUE)]), zcyl("axle", [0, .5, 0], .12, .14, WHITE),
            grp("half2", [zcyl("disc", [0, .5, -.15], .5, .2, c, round=.35), zcyl("face", [0, .5, -.255], .3, .03, YEL)])]
    string = [rod("up", [0, .5, .0], [.13, 1.25, 0], .025, WHITE), *tube("loop", [(.13, 1.25, 0), (.06, 1.4, 0), (.17, 1.47, 0), (.24, 1.35, 0), (.13, 1.25, 0)], .025, WHITE)]
    return H(["yoyo"], "Red yo-yo with a yellow face, a blue star and its looped white string.", {"Plastic": body, "Cotton": string}, mount="held", setting=PLAY)

def finger_puppet(t, d):
    c = "#3f7fd6"
    body = [lathe("tube", [0, .4, 0], [[.3, -.4], [.27, .1], [.2, .4]], c), cyl("hole", [0, .15, 0], .21, .6, "#2a5aa0", mode="sub"), ring("hem", 0, .1, .32, .24, YEL), grp("arm", [rod("a", [.22, .42, .05], [.45, .55, .1], .08, c), ball("h", [.46, .56, .1], .15, "#f4c39a")], mirror="x")]
    head = [ball("head", [0, 1.02, 0], .56, "#f4c39a"), grp("eye", [ball("e", [.1, 1.08, .25], .085, BLK)], mirror="x"), ball("nose", [0, .98, .28], .11, RED), *tube("sm", [(-.11, .9, .25), (0, .85, .27), (.11, .9, .25)], .022, "#a8302a")]
    hat = [tri("hat", .5, .45, .3, RED, at=(0, 1.23, 0)), ball("pom", [0, 1.68, 0], .14, YEL), ring("brim", 1.2, 1.29, .27, .1, YEL)]
    return H(["hand puppet", "puppet"], "Little clown-hat finger puppet with a blue body, tiny arms and a smiling face.", {"Felt": body+head+hat}, setting=PLAY)

def fishing_rod(t, d):
    pole = [rod("butt", [-1.0, .15, 0], [0, .55, 0], .035, "#2f8f5a"), rod("mid", [0, .55, 0], [.9, 1.0, 0], .028, "#2f8f5a"), rod("tip", [.9, 1.0, 0], [1.35, 1.28, 0], .022, "#2f8f5a")]
    grip = [rod("grip", [-1.05, .13, 0], [-.6, .31, 0], .06, "#c9965a")]
    reel = [zcyl("reel", [-.45, .25, .0], .14, .14, CHR, round=.2), zcyl("spool", [-.45, .25, .08], .08, .06, BLK), rod("seat", [-.45, .25, 0], [-.45, .37, 0], .03, CHR), rod("crank", [-.45, .25, .1], [-.54, .17, .13], .022, BLK), ball("knob", [-.54, .17, .13], .06, RED),
            *[oring(f"g{i}", [x, y-.055, 0], .05, .05, .018, .025, CHR, axis="x") for i, (x, y) in enumerate(((0, .55), (.6, .85), (1.1, 1.125)))]]
    line = [rod("line", [1.35, 1.28, 0], [1.35, .28, 0], .022, "#e8ecf0"), rod("run", [-.45, .14, 0], [1.33, 1.2, 0], .022, "#e8ecf0")][:1]
    bob = [ball("top", [1.35, .55, 0], .14, RED), ball("bot", [1.35, .47, 0], .12, WHITE)]
    hook = [*tube("hk", [(1.35, .3, 0), (1.35, .1, 0), (1.29, .05, 0), (1.22, .08, 0), (1.22, .16, 0)], .022, "#8d949c")]
    return H(["fishing pole", "fishing", "angling rod"], "Fishing rod with a cork grip, a silver reel, a line with a red and white float and a hook.", {"Carbon_fibre": pole, "Cork": grip, "Steel": reel+hook, "Rope": line, "Plastic": bob}, mount="held", setting=("harbour",))

def jack_in_the_box(t, d):
    c = "#2f62c8"
    cube = [span("box", -.4, .4, 0, .75, -.4, .4, c, round=.05), span("in", -.34, .34, .1, 1, -.34, .34, "#1a3a7a", mode="sub"), star_("s", (0, .37, .41), .22, .1, .05, YEL), grp("sides", [cyl("dot", [.41, .37, 0], .17, .05, RED, axis="x")], mirror="x")]
    lid = [box("lid", [0, 1.08, -.55], [.82, .07, .8], RED, rotate=[70, 0, 0])]
    crank = [rod("ax", [.4, .5, .18], [.56, .5, .18], .04, CHR), rod("arm", [.54, .5, .18], [.54, .35, .28], .035, CHR), ball("k", [.56, .35, .29], .12, RED)]
    spring = [ring(f"c{i}", .55+i*.1, .61+i*.1, .17, .07, "#aab4bc") for i in range(5)]+[cyl("core", [0, .55, 0], .08, .95, "#aab4bc")]
    clown = [ball("head", [0, 1.35, 0], .5, "#f4c39a"), grp("eye", [ball("e", [.09, 1.42, .22], .075, BLK), ball("cheek", [.15, 1.31, .2], .09, PINK)], mirror="x"), ball("nose", [0, 1.33, .25], .11, RED), *tube("sm", [(-.11, 1.23, .22), (0, 1.18, .235), (.11, 1.23, .22)], .022, "#a8302a"),
             grp("hair", [ball("h", [.25, 1.42, -.02], .22, ORG)], mirror="x")]
    ruff = [ball(f"r{i}", [.2*math.cos(i*math.tau/10), 1.1, .2*math.sin(i*math.tau/10)], [.2, .11, .2], GRN if i % 2 else YEL) for i in range(10)]
    hat = [tri("hat", .34, .38, .24, PUR, at=(0, 1.55, 0)), ball("pom", [0, 1.94, 0], .12, YEL)]
    return H(["jack in a box", "surprise box", "pop up toy"], "Jack-in-the-box: a blue box with its red lid open, a crank and a smiling clown popping up on a spring.",
             {"Steel": cube+crank+spring, "Steel_lid": lid, "Plastic": clown, "Cloth": ruff+hat}, mount="ground", setting=PLAY, hollow=("Steel",), parts={"lid": part(["Steel_lid"], "hinge", [0, .75, -.42], [1, 0, 0])})

def train_set(t, d):
    bed = [oring("board", [0, .03, 0], 1.5, 1.05, .46, .06, "#6cc85a")]
    ties = [box(f"t{i}", [1.27*math.cos(a), .07, .82*math.sin(a)], [.4, .05, .09], WD2, rotate=[0, -math.degrees(math.atan2(1.27*math.sin(a), .82*math.cos(a))), 0]) for i, a in enumerate(i*math.tau/26 for i in range(26))]
    rails = [oring("outer", [0, .11, 0], 1.40, .95, .05, .045, CHR), oring("inner", [0, .11, 0], 1.19, .74, .05, .045, CHR)]
    def wh(n, x): return grp(n, [zcyl("a", [x, 0, .11], .08, .05, BLK), zcyl("b", [x, 0, -.11], .08, .05, BLK), rod("ax", [x, 0, -.11], [x, 0, .11], .025, BLK)], at=[0, 0, 0])
    loco = [grp("loco", [span("frame", -.33, .33, .05, .13, -.11, .11, BLK), xcyl("boiler", [.08, .25, 0], .13, .46, RED), span("cab", -.33, -.1, .1, .46, -.12, .12, BLUE), span("roof", -.36, -.07, .45, .5, -.14, .14, YEL), cyl("stack", [.22, .43, 0], .05, .16, BLK), ball("dome", [.04, .37, 0], .11, YEL), wh("w1", -.2), wh("w2", .18)], at=[.18, .17, .845])]
    car = [grp("wagon", [span("frame", -.26, .26, .05, .13, -.11, .11, BLK), span("body", -.26, .26, .11, .3, -.12, .12, GRN), span("in", -.21, .21, .18, .5, -.08, .08, "#2a6a3a", mode="sub"), ball("load", [0, .27, 0], [.3, .14, .14], YEL), wh("w1", -.16), wh("w2", .16)], at=[-.47, .17, .80], rotate=[0, -15, 0]),
           rod("hitch", [-.24, .27, .845], [-.1, .27, .845], .03, BLK)]
    tree = [cyl("trunk", [.1, .16, -.05], .06, .24, WD2), lathe("pine", [.1, .48, -.05], [[.3, -.22], [.001, .28]], "#2f8f3f"), span("isle", -.9, .9, 0, .05, -.6, .6, "#6cc85a")]
    return H(["toy train", "train set", "model railway"], "Toy train with an engine and a wagon on an oval track around a little tree.", {"Lumber": bed+ties+tree, "Steel": rails, "Plastic": loco+car}, mount="ground", setting=PLAY)

def jack_o_lantern(t, d):
    c, dk = "#ff8a1a", "#e06a08"
    body = [ball("core", [0, .45, 0], [.9, .84, .9], c), *[ball(f"rib{i}", [.19*math.sin(i*math.tau/8), .45, .19*math.cos(i*math.tau/8)], [.6, .86, .6], c) for i in range(8)],
            ball("hollow", [0, .45, 0], [.82, .7, .82], "#ffd23c", mode="sub")]
    face = [tri("eyeL", .2, .17, .6, "#ffd23c", at=(-.18, .53, .42), mode="sub"), tri("eyeR", .2, .17, .6, "#ffd23c", at=(.18, .53, .42), mode="sub"), tri("nose", .1, .09, .6, "#ffd23c", at=(0, .43, .45), mode="sub"),
            grp("mouth", [cyl("o", [0, .42, .45], .25, .6, "#ffd23c", axis="z"), box("top", [0, .57, .45], [.7, .4, .8], "#ffd23c", mode="sub"), box("tooth", [-.09, .34, .45], [.08, .08, .8], "#ffd23c", mode="sub"), box("tooth2", [.09, .2, .45], [.08, .08, .8], "#ffd23c", mode="sub")], mode="sub")]
    stem = [rod("stem", [0, .84, 0], [.07, 1.04, 0], .075, "#4a7a2a"), ball("leaf", [-.13, .9, .05], [.3, .06, .18], GRN, rotate=[0, 20, 20])]
    return H(["halloween pumpkin", "pumpkin lantern", "carved pumpkin"], "Carved orange pumpkin with triangle eyes and a friendly grin, empty inside.", {"Vegetable": body+face, "Leaf": stem}, mount="ground", setting=("festival",),
             sockets={"flame": {"for": "fire", "at": [0, .15, 0], "size": .15}})

def parachute(t, d):
    cols = [RED, WHITE]
    can = [ball("dome", [0, 2.0, 0], [2.2, 1.6, 2.2], RED), ball("in", [0, 1.95, 0], [2.08, 1.48, 2.08], RED, mode="sub"), box("low", [0, 1.1, 0], [3, 1.8, 3], RED, mode="sub")]
    for i in range(8):
        if i % 2: continue
        a = i*45
        can.append(grp(f"gore{i}", [ball("s", [0, 2.0, 0], [2.23, 1.63, 2.23], WHITE), ball("in", [0, 1.95, 0], [2.07, 1.47, 2.07], WHITE, mode="sub"), box("low", [0, 1.1, 0], [3, 1.8, 3], WHITE, mode="sub"),
                                     box("a", [0, 2.6, .9], [.62, 1.4, 1.8], WHITE, mode="intersect")], rotate=[0, a, 0]))
    lines = [rod(f"l{i}", [1.06*math.sin(i*math.pi/4), 2.03, 1.06*math.cos(i*math.pi/4)], [0, .55, 0], .024, "#e8ecf0") for i in range(8)]
    box_ = [span("crate", -.28, .28, 0, .48, -.28, .28, "#c98a4a", round=.08), span("s1", -.29, .29, .2, .28, -.29, .29, "#8a5228"), span("s2", -.04, .04, 0, .49, -.29, .29, "#8a5228"), rod("knot", [0, .45, 0], [0, .6, 0], .07, "#8a5228")]
    return H(["chute", "parachute crate"], "Open red and white parachute with cords holding a small supply crate.", {"Cloth": can, "Rope": lines, "Lumber": box_}, mount="ground", setting=("battlefield",))

def baton(t, d):
    shaft = [rod("shaft", [-.75, .14, 0], [.75, .14, 0], .045, CHR), *[rod(f"tw{i}", [-.6+i*.2, .14, 0], [-.55+i*.2, .14, 0], .055, RED) for i in range(7)]]
    ends = [ball("big", [.82, .14, 0], .28, WHITE), ball("small", [-.8, .14, 0], .18, WHITE)]
    tassel = [grp("t", [rod(f"s{i}", [.93, .14, 0], [1.14, .05+i*.045, .1*(i-2)*.6], .022, YEL) for i in range(5)])]
    return H(["twirling baton", "majorette stick", "marching baton"], "Silver twirling baton with red bands, white rubber ends and a yellow tassel.", {"Steel": shaft, "Rubber": ends, "Cotton": tassel}, mount="held", setting=("festival", "school"))

hanger = hanger_
def grid_(kind, dims): return {n: (kind, v, globals()[n]) for n, v in dims.items()}
TABLE = {**grid_("tools", dict(wire=.3, jackhammer=1.2, ratchet=.25, screw=.25, sledgehammer=.9)), **grid_("tech", dict(microscope=.45, telescope=1.4, thermometer=.3, stethoscope=.6, projector=.35, monitor=.6, cassette=.1)),
         **grid_("kitchen", dict(funnel=.18, napkin=.3, coffeemaker=.38, thermos=.32, toothpicks=.08, nutcracker=.18, cleaver=.32)),
         **grid_("household", dict(stickers=.15, photo_album=.32, hairbrush=.23, bandage=.15, folder=.32, clothespin=.35, postcard=.15, shopping_cart=1.1, hanger=.42, chain=.6, perfume_bottle=.12, quilt=.7, toolbox=.45)),
         **grid_("furniture", dict(tablecloth=1.3, recliner=1.15, crib=1.35)), **grid_("decor", dict(wallpaper_roll=.55, lampshade=.4, paperweight=.09, desk_globe=.42, fishbowl=.35, picture_frame=.6, curtain=2.2, jack_o_lantern=.35)),
         **grid_("toys", dict(handcuffs=.28, kaleidoscope=.25, pinwheel=.45, sparkler=.3, pinball_machine=1.8, confetti=.2, kazoo=.12, slingshot=.2, beanbag=1.0, golf_set=1.0, soccer_goal=3.0, pogo_stick=1.15, snowboard=1.55,
                              surfboard=2.1, yo_yo=.3, finger_puppet=.09, fishing_rod=1.8, jack_in_the_box=.4, train_set=.9, parachute=2.5, baton=.7)),
         **grid_("clothing", dict(goggles=.18)), **grid_("instruments", dict(accordion=.5, amplifier=.6, clarinet=.66, cello=1.25))}

if __name__ == "__main__":
    run(TABLE, {"desk_globe": "globe", "soccer_goal": "goal"})
