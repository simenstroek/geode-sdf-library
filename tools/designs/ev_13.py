"""Toys. python tools/designs/ev_13.py [id ...] [cNN]."""
from ev_11 import *

def toy_blaster():
    g, o, p, y = "#35c04a", "#ff8a1f", "#8b4fd6", "#ffd92b"
    z = lambda n, r, z0, z1, yy, col, **k: cyl(n, [0, yy, (z0+z1)/2], r, z1-z0, col, axis="z", **k)
    b = [span("body", -.027, .027, .10, .155, -.09, .07, g, round=.5), z("barrel", .019, .05, .13, .135, g), z("collar", .024, .11, .128, .135, y), z("nozzle", .014, .125, .15, .135, o, round=.3),
         z("hole", .005, .135, .2, .135, "#5a2a08", mode="sub"), ball("tank", [0, .172, -.025], [.056, .06, .11], p), cyl("cap", [0, .202, -.025], .016, .016, o, round=.2),
         S("cube", "grip", [0, .062, -.063], [.038, .12, .048], o, rotate=[14, 0, 0], round=.35), span("foot", -.022, .022, 0, .02, -.105, -.055, y, round=.5),
         span("sight", -.006, .006, .15, .172, .085, .1, y), span("guard", -.006, .006, .06, .072, -.055, .032, y), span("guard_front", -.006, .006, .06, .105, .022, .034, y),
         cyl("dot", [0, .128, -.04], .014, .058, y, axis="x", round=.3)]
    t = [rod("trigger", [0, .108, -.022], [0, .077, -.012], .0075, y, round=.5)]
    return thing("toy_blaster", ["water pistol", "gun", "pistol", "blaster", "squirt gun"], "Bright green water pistol with orange grip and nozzle, purple water tank on top, yellow trigger.",
                 [("Plastic", "plastic", b), ("Plastic_trigger", "plastic", t)], parts={"trigger": part(["Plastic_trigger"], "hinge", [0, .108, -.022], [1, 0, 0])}, mount="held", setting=("garden",))

def beach_ball():
    R, white = .198, "#f7f7f2"
    def wedge(n, a, c):
        half = lambda nm, z, ang: grp(nm, [box("half", [0, 0, z], [1, 1, .5], c)], rotate=[0, ang, 0], mode="intersect")
        return grp(n, [ball("s", [0, 0, 0], .40, c), half("from", .25, a), half("to", -.25, a+60)])
    tilt = dict(at=[0, .2, 0], rotate=[28, 0, 18])
    base = [grp("ball", [ball("core", [0, 0, 0], 2*R, white),
                         grp("caps", [ball("shell", [0, 0, 0], .403, white), cyl("clip", [0, .2, 0], .055, .1, white, mode="intersect")]),
                         grp("caps2", [ball("shell", [0, 0, 0], .403, white), cyl("clip", [0, -.2, 0], .055, .1, white, mode="intersect")])], **tilt)]
    pan = [grp("panels", [wedge("red", 0, "#e8322c"), wedge("blue", 120, "#2277dd"), wedge("yellow", 240, "#ffc91a")], **tilt)]
    return thing("beach_ball", ["ball", "inflatable ball"], "Beach ball with red, blue, yellow and white segments and white end caps.",
                 [("Plastic", "plastic", base), ("Plastic_panels", "plastic", pan)], mount="ground", setting=("garden",))

def soccer_ball():
    R, f = .11, (1+5**.5)/2
    dirs = [v for a in (-1, 1) for b in (-f, f) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    n = math.sqrt(1+f*f)
    pts = [{"name": f"p{i}", "brush": "polygon", "points": 5, "from": [0, 0, 0], "to": [round(.14*x/n, 5) for x in v], "radius": .037, "color": "#1d1f24", "blend": 0, "round": 0} for i, v in enumerate(dirs)]
    at = [0, R+.001, 0]
    patches_ = [grp("patches", [grp("prisms", pts), ball("shell", [0, 0, 0], 2*R+.003, "#1d1f24", mode="intersect")], at=at)]
    return thing("soccer_ball", ["football", "ball"], "Black and white soccer ball: twelve black pentagons on white.",
                 [("Leather", "leather", [ball("ball", at, 2*R, "#f4f4ef")]), ("Leather_patches", "leather", patches_)], setting=("school", "garden"))

def basketball():
    o, k, R = "#f2781c", "#24201e", .12
    cut = lambda n, shapes: grp(n, [ball("s", [0, 0, 0], 2*R+.003, k), grp("band", shapes, mode="intersect")])
    seams = [grp("seams", [cut("equator", [box("e", [0, 0, 0], [.3, .0055, .3], k)]), cut("meridian", [box("m", [0, 0, 0], [.0055, .3, .3], k)]),
                           cut("sides", [box("s", [.073, 0, 0], [.0055, .3, .3], k, mirror="x")])], at=[0, R+.0015, 0], rotate=[18, 25, 0])]
    return thing("basketball", ["basket ball", "ball"], "Orange basketball with black seams.", [("Rubber", "rubber", [ball("ball", [0, R+.0015, 0], 2*R, o)]), ("Rubber_seams", "rubber", seams)], setting=("school",))

def rag_doll():
    skin, dress, hair, shoe, ink = "#f6c9a4", "#4a86d8", "#e0661f", "#7a3f2a", "#2b2022"
    cl = [ball("head", [0, .31, 0], [.11, .105, .095], skin), rod("neck", [0, .24, 0], [0, .28, 0], .02, skin),
          grp("arm", [rod("a", [.035, .225, 0], [.095, .15, .008], .016, skin), ball("hand", [.099, .144, .009], .038, skin)], mirror="x"),
          grp("leg", [rod("l", [.028, .14, 0], [.033, .03, 0], .018, skin), ball("shoe", [.035, .022, .012], [.044, .044, .068], shoe)], mirror="x"),
          ball("nose", [0, .304, .048], .012, "#e8a080"), rod("mouth", [-.017, .288, .0445], [0, .281, .047], .004, "#c8344a"), rod("mouth2", [0, .281, .047], [.017, .288, .0445], .004, "#c8344a"),
          ball("cheek", [.032, .296, .040], [.022, .016, .012], "#f0928a", mirror="x")]
    dr = [lathe("skirt", [0, .17, 0], [[.078, -.07], [.072, -.05], [.032, .05], [.036, .075], [.022, .095]], dress), ring("hem", .10, .112, .0785, .06, "#f5e6c8"),
          grp("sleeve", [ball("s", [.042, .222, 0], [.048, .046, .048], dress)], mirror="x"), ball("button", [0, .215, .036], .016, "#ffd23f"), ball("button2", [0, .185, .044], .016, "#ffd23f")]
    wh = [grp("cap", [ball("o", [0, .321, -.008], [.124, .112, .11], hair), box("face", [0, .285, .065], [.104, .11, .08], hair, mode="sub", round=.4)])]
    for i, (x, y) in enumerate(((.062, .30), (.072, .272), (.076, .244), (.078, .218))):
        wh.append(ball(f"braid{i}", [x, y, -.004], [.036-.002*i, .036, .036-.002*i], hair, mirror="x"))
    wh += [ball("bow", [.078, .205, -.002], [.042, .018, .028], "#d8344a", mirror="x"), *[ball(f"fringe{i}", [x, .353, .032], [.036, .028, .03], hair) for i, x in enumerate((-.028, 0, .028))],
           ball("eye", [.022, .318, .0445], [.018, .02, .012], ink, mirror="x")]
    return thing("rag_doll", ["doll", "dolly"], "Rag doll: orange yarn braids, button eyes, stitched smile, blue dress and brown shoes.",
                 [("Cloth", "cloth", cl), ("Wool_hair", "wool", wh), ("Cloth_dress", "cloth", dr)], setting=("bedroom", "home"))

def teddy_bear():
    fur, pale, ink = "#a8682f", "#ecc88e", "#201a18"
    cl = [ball("body", [0, .115, -.01], [.155, .17, .13], fur), ball("head", [0, .25, 0], [.135, .12, .115], fur),
          grp("ear", [ball("e", [.056, .305, -.005], [.06, .06, .035], fur), ball("in", [.056, .303, .016], [.036, .036, .016], fur, mode="sub")], mirror="x"),
          grp("arm", [rod("a", [.055, .17, -.005], [.11, .085, .04], .029, fur, round=.9), ball("paw", [.11, .085, .04], .062, fur)], mirror="x"),
          grp("leg", [rod("l", [.045, .06, 0], [.085, .038, .09], .036, fur, round=.6), ball("foot", [.087, .043, .097], [.08, .086, .06], fur)], mirror="x"),
          span("seam", -.002, .002, .02, .2, -.2, .2, "#6e3f18", mode="seam", blend=.003), ball("tail", [0, .06, -.072], .04, fur)]
    felt = [ball("muzzle", [0, .232, .052], [.07, .055, .045], pale), ball("belly", [0, .11, .042], [.09, .11, .04], pale),
            ball("pad", [.087, .043, .124], [.05, .055, .016], pale, mirror="x"), ball("inner_ear", [.056, .303, .009], [.033, .033, .012], pale, mirror="x")]
    eyes = [ball("eye", [.03, .268, .051], [.019, .022, .014], ink, mirror="x"), ball("nose", [0, .245, .074], [.03, .02, .016], ink),
            rod("mouth", [0, .238, .0735], [0, .222, .0735], .0035, ink), rod("lip", [-.012, .218, .071], [0, .222, .0735], .0035, ink), rod("lip2", [0, .222, .0735], [.012, .218, .071], .0035, ink)]
    return thing("teddy_bear", ["teddy", "plush", "stuffed animal", "soft toy"], "Sitting brown teddy bear with pale muzzle, belly and paw pads, black bead eyes.",
                 [("Cloth", "cloth", cl), ("Felt_muzzle", "felt", felt), ("Plastic_eyes", "plastic", eyes)], setting=("bedroom", "home"))

def toy_robot():
    red, blue, silver, dk = "#e23b34", "#2f7fd8", "#c3ccd4", "#3a4047"
    st = [span("body", -.05, .05, .09, .21, -.035, .035, blue, round=.12), span("panel", -.033, .033, .125, .185, .03, .041, silver, round=.1),
          cyl("dial", [-.014, .17, .042], .01, .006, red, axis="z"), cyl("dial2", [.014, .17, .042], .01, .006, "#ffd23f", axis="z"), span("slot", -.022, .022, .135, .148, .04, .043, dk),
          span("hips", -.045, .045, .068, .092, -.03, .03, red), grp("leg", [span("l", .012, .042, .02, .072, -.018, .018, silver), span("foot", .006, .055, 0, .028, -.028, .045, red, round=.3)], mirror="x"),
          cyl("neck", [0, .215, 0], .018, .02, dk), span("head", -.043, .043, .22, .29, -.033, .033, silver, round=.2), span("mouth", -.024, .024, .232, .246, .028, .036, dk),
          grp("teeth", [box("t", [0, 0, 0], [.005, .018, .006], silver)], at=[0, .239, .036], repeat=lin(4, 1, 1, .011, 0, 0)),
          cyl("ear", [.046, .256, 0], .014, .014, red, axis="x", mirror="x"), rod("antenna", [0, .285, 0], [0, .33, 0], .0045, dk), ball("bulb", [0, .336, 0], .024, red)]
    eyes = [grp("eye", [cyl("o", [.019, .265, .034], .015, .008, "#ffd92b", axis="z", round=.3), cyl("p", [.019, .265, .039], .006, .004, "#23262b", axis="z")], mirror="x")]
    arm = lambda s: [cyl("shoulder", [s*.058, .185, 0], .018, .024, dk, axis="x"), rod("upper", [s*.072, .185, 0], [s*.078, .11, .012], .014, silver),
                     grp("claw", [cyl("o", [0, 0, 0], .022, .022, red, axis="z", round=.2), box("gap", [0, -.02, 0], [.018, .034, .05], red, mode="sub")], at=[s*.078, .095, .012])]
    key = [rod("stem", [0, .15, -.033], [0, .15, -.065], .006, silver), grp("wing", [cyl("o", [0, 0, 0], .018, .008, "#e2b340", axis="z"), cyl("i", [0, 0, 0], .007, .03, "#e2b340", axis="z", mode="sub")], at=[.017, .15, -.064], mirror=None),
           grp("wing2", [cyl("o", [0, 0, 0], .018, .008, "#e2b340", axis="z"), cyl("i", [0, 0, 0], .007, .03, "#e2b340", axis="z", mode="sub")], at=[-.017, .15, -.064])]
    return thing("toy_robot", ["robot", "tin robot"], "Boxy tin toy robot: blue body, silver head with yellow eyes, red feet and claws, antenna and wind-up key.",
                 [("Steel", "steel", st), ("Plastic_eyes", "plastic", eyes), ("Steel_arm_l", "steel", arm(1)), ("Steel_arm_r", "steel", arm(-1)), ("Steel_key", "steel", key)],
                 parts={"arm_l": part(["Steel_arm_l"], "hinge", [.055, .185, 0], [1, 0, 0]), "arm_r": part(["Steel_arm_r"], "hinge", [-.055, .185, 0], [1, 0, 0]), "key": part(["Steel_key"], "spin", [0, .15, -.05], [0, 0, 1])},
                 setting=("bedroom", "home"))

def sandbox():
    w, w2, sand = "#c0813f", "#a4672d", "#f2d488"
    lum = []
    for i, ang in enumerate((0, 90, 180, 270)):
        lum.append(grp(f"side{i}", [span("plank", -.70, .70, .0, .28, .64, .71, w), span("joint", -.8, .8, .135, .15, .70, .8, w2, mode="sub"),
                                    span("post", .63, .75, 0, .31, .63, .75, w2, round=.15), *[cyl(f"nail{j}", [x, y, .713], .016, .014, "#5b3a1c", axis="z") for j, (x, y) in enumerate(((-.58, .07), (-.58, .21), (.58, .07), (.58, .21)))]], rotate=[0, ang, 0]))
        lum.append(grp(f"seat{i}", [grp("tri", [span("s", .30, .75, .29, .35, .30, .75, w, round=.1), box("cut", [.30, .32, .30], [.55, .2, .55], w, mode="sub", rotate=[0, 45, 0])])], rotate=[0, ang, 0]))
    sd = [span("bed", -.65, .65, .01, .17, -.65, .65, sand), ball("mound", [-.12, .15, -.08], [.75, .32, .68], sand, blend=.05), ball("heap", [.25, .16, .2], [.45, .22, .42], sand, blend=.05),
          ball("dent", [.2, .2, -.3], [.3, .12, .26], "#e0bc6c", mode="sub", blend=.03)]
    return thing("sandbox", ["sand box", "sand pit", "sandpit"], "Square plank sandbox with corner seats and a heap of sand.", [("Lumber", "lumber", lum), ("Sand", "sand", sd)], setting=("garden", "school"))

def trampoline():
    steel, pad, mat = "#aab4bd", "#2674d9", "#262a31"
    fr = [ring("frame", .80, .88, 1.40, 1.30, steel)]
    for i in range(6):
        a = math.radians(i*60+30); u = lambda r, d=0: [r*math.cos(a+d), r*math.sin(a+d)]
        for j, d in enumerate((-.17, .17)):
            x, z = u(1.35, d); fr.append(rod(f"leg{i}_{j}", [x, .03, z], [x, .84, z], .045, steel))
        (x0, z0), (x1, z1) = u(1.35, -.17), u(1.35, .17); fr.append(rod(f"foot{i}", [x0, .045, z0], [x1, .045, z1], .045, steel))
    mt = [cyl("mat", [0, .875, 0], 1.20, .04, mat), ring("stitch", .875, .903, .98, .93, "#4a505a")]
    pd = [ring("pad", .86, .95, 1.50, 1.13, pad, round=.4),
          grp("gaps", [box("gap", [0, .95, 0], [.45, .03, .03], "#144a94")], mode="sub", repeat=rad(12, 1.32))]
    return thing("trampoline", ["bouncer", "bouncy mat"], "Round trampoline: black mat, thick blue padded rim, steel legs.",
                 [("Steel", "steel", fr), ("Synthetic_mat", "synthetic", mt), ("Plastic_pad", "plastic", pd)], setting=("garden",))

def playground_slide():
    red, yel = "#e23b34", "#ffc61a"
    fr = [grp("side", [rod("ladder", [.27, .03, -1.45], [.27, 1.45, -.78], .045, red), rod("post", [.27, .03, -.30], [.27, 1.45, -.30], .045, red),
                       rod("rail_up", [.29, .03, -1.45], [.29, .55, -1.45], .03, red), rod("rail", [.29, .55, -1.45], [.29, 2.02, -.76], .032, red), rod("rail_top", [.29, 2.02, -.76], [.29, 2.02, -.32], .032, red),
                       rod("rail_end", [.29, 2.02, -.32], [.29, 1.45, -.30], .032, red), rod("guard", [.29, 1.42, -.78], [.29, 2.02, -.76], .032, red), ball("foot", [.27, .05, -1.45], .1, red), ball("foot2", [.27, .05, -.30], .1, red),
                       rod("chute_leg", [.25, .03, 1.22], [.25, .36, 1.22], .045, red)], mirror="x"),
          span("deck", -.30, .30, 1.40, 1.47, -.80, -.28, "#2f7fd8"), rod("chute_bar", [-.25, .33, 1.22], [.25, .33, 1.22], .035, red)]
    for i in range(5):
        t = (i+1)/6; fr.append(span(f"step{i}", -.29, .29, .03+1.42*t-.025, .03+1.42*t+.025, -1.45+.67*t-.08, -1.45+.67*t+.08, "#2f7fd8", round=.3))
    def run(n, z0, y0, z1, y1):
        a = math.degrees(math.atan2(y0-y1, z1-z0)); l = math.hypot(z1-z0, y0-y1)
        return grp(n, [box("floor", [0, 0, 0], [.52, .06, l], yel), box("wall", [.275, .07, 0], [.07, .2, l], yel, round=.5, mirror="x")], at=[0, (y0+y1)/2, (z0+z1)/2], rotate=[a, 0, 0])
    ch = [run("slope", -.32, 1.44, 1.02, .40), run("exit", .98, .41, 1.50, .36)]
    return thing("playground_slide", ["slide"], "Playground slide: red ladder and handrails, blue steps and deck, yellow chute.",
                 [("Steel_frame", "steel", fr), ("Plastic_chute", "plastic", ch)], setting=("garden", "school"))

TYPES = {f.__name__: f for f in (toy_blaster, beach_ball, soccer_ball, basketball, rag_doll, teddy_bear, toy_robot, sandbox, trampoline, playground_slide)}
if __name__ == "__main__": run(TYPES)
