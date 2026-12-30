"""EV2 b17: hang glider, jetpack, train track and fourteen pieces of furniture, in metres.
Usage: python tools/designs/ev2_b17.py [type ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FUR = ROOT / "everyday/props/furniture"
VEH = ROOT / "vehicles/props/vehicles"
r4 = lambda v: [round(float(q), 4) for q in v]


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r4(a), "to": r4(b), "radius": r, "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, radius, **k):
    return {"name": n, "points": [r4([*p, radius]) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def rbox(n, at, size, c, r=.008, **k):
    """Box with an edge radius r in metres."""
    return box(n, r4(at), r4(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def tags(is_, aka, mats, mount="ground", setting=("home",), hollow=(), parts=None):
    lay = {n: {"material": m} for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if not aka: del t["aka"]
    if parts: t["parts"] = parts
    return t


def write(d, cand, about, tg, layers):
    p = d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(d.name, cand, "written")


# ------------------------------------------------------------------ hang glider
def hang_glider():
    ORANGE, YELLOW, CREAM, GREY = "#e4602a", "#f2b32c", "#f1e6cb", "#9aa1a8"
    AL, BLK = "#bcc4cc", "#25282c"
    Y, DI = 1.85, 6.0
    NOSE, TIP, ROOT_T, TIP_T = (0, 1.6), (5.05, -.82), (0, -1.05), (5.05, -1.42)

    def half(n, a, b, inside, off, c):
        """Keeps what lies on the `inside` side of the plan line a-b, moved `off` metres inward."""
        dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz)
        nx, nz = -dz / l, dx / l
        if (inside[0] - a[0]) * nx + (inside[1] - a[1]) * nz < 0: nx, nz = -nx, -nz
        D = 12
        at = [(a[0] + b[0]) / 2 + nx * (off + D / 2), 0, (a[1] + b[1]) / 2 + nz * (off + D / 2)]
        return box(n, r4(at), [30, 2, D], c, mode="intersect", rotate=[0, round(math.degrees(math.atan2(-dz, dx)), 3), 0])

    inside = (1.5, 0)
    def sail(n, t, c, extra=()):
        return grp(n, [box("slab", [2.55, 0, .1], [5.1, t, 3.2], c),
                       half("lead", NOSE, TIP, inside, 0, c), half("trail", ROOT_T, TIP_T, inside, 0, c), *extra])
    cloth = [sail("cream", .055, CREAM),
             sail("yellow", .063, YELLOW, [half("back", NOSE, TIP, (9, 9), .0, YELLOW) if False else half("inner", (NOSE[0], NOSE[1] - 1.45), (TIP[0], TIP[1] - .42), (1, 9), 0, YELLOW)]),
             sail("orange", .071, ORANGE, [half("inner", (NOSE[0], NOSE[1] - .85), (TIP[0], TIP[1] - .26), (1, 9), 0, ORANGE)]),
             sail("pocket", .095, GREY, [half("inner", (NOSE[0], NOSE[1] - .24), (TIP[0], TIP[1] - .1), (1, 9), 0, GREY)])]
    for i, x in enumerate([.75, 1.5, 2.25, 3.0, 3.75, 4.5]):
        cloth.append(sail(f"batten{i}", .08, "#c9bda0", [box("strip", [x, 0, 0], [.028, 1, 6], "#c9bda0", mode="intersect"),
                                                          half("aft", (NOSE[0], NOSE[1] - .24), (TIP[0], TIP[1] - .1), (1, -9), 0, "#c9bda0")]))
    sail_l = [grp("sail", [grp("tilt", cloth, rotate=[0, 0, DI])], at=[0, Y, 0], mirror="x")]

    def on(x, z, dy=0): return [x * math.cos(math.radians(DI)), Y + x * math.sin(math.radians(DI)) + dy, z]
    lead_z = lambda x: NOSE[1] + (TIP[1] - NOSE[1]) * x / TIP[0]
    keel_y = Y - .05
    nose, tail = [0, keel_y, 1.68], [0, keel_y, -1.5]
    cross = on(2.45, lead_z(2.45) - .04, -.06)
    apex = [0, keel_y, .22]
    bar = [.82, .15, .62]
    king = [0, Y + 1.15, .1]
    alu = [rod("keel", nose, tail, .06, AL),
           grp("edges", [rod("leading", on(0, NOSE[1]), on(*TIP), .07, AL, round=1),
                         rod("cross", [0, keel_y - .03, -.12], cross, .05, AL),
                         rod("down", [.03, keel_y, .22], bar, .048, AL),
                         rod("w_nose", bar, nose, .03, GREY), rod("w_tail", bar, tail, .03, GREY), rod("w_side", bar, cross, .03, GREY),
                         rod("t_side", king, on(2.45, lead_z(2.45) - .04, .04), .03, GREY)], mirror="x"),
           rod("base", [-.84, bar[1], bar[2]], [.84, bar[1], bar[2]], .048, AL),
           rod("kingpost", [0, keel_y, .1], king, .044, AL),
           rod("t_nose", king, [0, keel_y, 1.62], .03, GREY), rod("t_tail", king, [0, keel_y, -1.45], .03, GREY),
           ball("king_cap", king, .09, AL), rbox("apex_plate", apex, [.14, .12, .2], AL, .03)]
    black = [grp("ends", [cyl("tyre", [.9, .11, .62], .15, .09, BLK, axis="x", round=.35), cyl("hub", [.952, .11, .62], .055, .03, AL, axis="x", round=.3),
                          cyl("grip", [.34, .15, .62], .052, .3, BLK, axis="x", round=.4),
                          rod("tip_rod", on(TIP[0] - .02, TIP[1]), on(TIP[0] - .06, TIP_T[1] - .06), .04, BLK, round=1)], mirror="x"),
             rbox("nose_cone", [0, Y - .01, 1.62], [.26, .14, .24], BLK, .06)]
    RED, RD = "#c23a2c", "#8e261e"
    harness = [grp("pod", [ball("body", [0, .78, -.05], [.46, .36, 1.25], RED), ball("shoulders", [0, .81, .3], [.54, .34, .55], RED, blend=.1),
                           box("zip", [0, .96, -.1], [.02, .1, .9], RD, mode="sub"),
                           cyl("opening", [0, .8, .62], .12, .2, "#2a2c30", axis="z", mode="sub")]),
               grp("straps", [rod("s", [.14, .9, .2], [0, keel_y, .12], .03, BLK)], mirror="x"),
               rod("s_back", [0, .9, -.35], [0, keel_y, .08], .03, BLK)]
    t = tags("hang_glider", ["glider", "delta wing", "hangglider", "paraglider"], {"Sail": "cloth", "Aluminium": "aluminium", "Black": "plastic", "Harness": "cloth"},
             setting=["street"], hollow=["Sail", "Aluminium", "Black"])
    write(VEH / "hang_glider", "c02", "Hang glider on its control bar: swept double sail with grey leading-edge pocket, orange and yellow bands, battens; keel, crossbar, kingpost, A-frame, rigging wires, wheels and a prone harness pod.",
          t, [L("Sail", sail_l, .8), L("Aluminium", alu, .35, .7), L("Black", black, .6), L("Harness", harness, .75)])


# ------------------------------------------------------------------ jetpack
def jetpack():
    SIL, SIL2, RED, DARK, BLK, STR, BRASS = "#b9c0c7", "#8d949c", "#c4352b", "#4a4f57", "#24262a", "#5d5647", "#c79a45"
    X = .17
    def both(n, kids, **k): return grp(n, kids, mirror="x", **k)
    alu = [both("tank", [lathe("shell", [X, 0, 0], [[0, .2], [.075, .2001], [.098, .222], [.1, .25], [.1, .59], [.092, .62], [0, .621]], SIL),
                         cyl("band_lo", [X, .29, 0], .106, .034, SIL2, round=.3), cyl("band_hi", [X, .54, 0], .106, .034, SIL2, round=.3),
                         cyl("seam", [X, .42, 0], .1015, .008, SIL2)]),
           both("lugs", [rbox("lug", [X, .29, .108], [.05, .04, .02], SIL2, .006), rbox("lug2", [X, .54, .108], [.05, .04, .02], SIL2, .006)]),
           rbox("yoke_lo", [0, .29, -.01], [.2, .045, .05], SIL2, .012), rbox("yoke_hi", [0, .54, -.01], [.2, .045, .05], SIL2, .012)]
    red = [both("nose", [lathe("cap", [X, 0, 0], [[0, .605], [.101, .6051], [.102, .635], [.09, .685], [.066, .735], [.035, .78], [.012, .8], [0, .803]], RED),
                         ball("rivet", [X, .638, .1], .014, "#8f231c"), lathe("foot", [X, 0, 0], [[0, .14], [.042, .1401], [.07, .165], [.086, .2], [.088, .222], [0, .2221]], RED)])]
    bell = [[0, 0], [.09, .0001], [.09, .012], [.078, .018], [.08, .032], [.069, .038], [.072, .052], [.061, .058], [.064, .072], [.052, .08], [.044, .105], [.042, .115], [.056, .125], [.056, .15], [0, .1501]]
    dark = [both("jet", [grp("bell", [lathe("o", [0, 0, 0], bell, DARK), lathe("i", [0, 0, 0], [[0, -.004], [.072, -.003], [.048, .045], [.02, .08], [0, .081]], BLK, mode="sub")], at=[X, 0, 0])])]
    panel = [rbox("plate", [0, .41, -.02], [.17, .36, .07], SIL2, .02),
             rbox("hatch", [0, .43, -.058], [.11, .2, .016], "#777e87", .006),
             cyl("dial", [0, .48, -.068], .032, .014, BRASS, axis="z", round=.2), cyl("face", [0, .48, -.076], .024, .004, "#f2ede0", axis="z"),
             rbox("needle", [.006, .486, -.079], [.022, .004, .003], "#c4352b", 0, rotate=[0, 0, 35]),
             grp("bolts", [ball("bolt", [.042, .36, -.066], .016, SIL), ball("bolt2", [.042, .5, -.066], .016, SIL)], mirror="x")]
    brass = [both("pipe", [spl("feed", [[.06, .25, -.03], [.08, .19, -.05], [.13, .175, -.03], [X, .17, -.03]], BRASS, radius=.014),
                           cyl("elbow", [.06, .255, -.03], .022, .03, BRASS, round=.3)])]
    pad = [rbox("pad", [0, .41, .05], [.25, .38, .085], BLK, .04),
           grp("folds", [box("fold", [0, .41, .103], [.21, .014, .022], "#1b1d20", round=1, mode="sub")], at=[0, -.015, 0], repeat=lin(1, 4, 1, 0, .072, 0)),
           box("spine", [0, .41, .1], [.016, .34, .03], "#1b1d20", round=1, mode="sub"),
           both("hose", [spl("hose", [[X, .72, -.02], [.14, .755, -.09], [.075, .7, -.1], [.04, .57, -.045]], BLK, radius=.019),
                         cyl("collar", [.04, .575, -.045], .027, .035, DARK, round=.3)]),
           both("grip", [rod("g", [.245, .3, .24], [.26, .43, .265], .024, BLK, round=.6)])]
    shoulder = [(.59, .075), (.64, .13), (.6, .17), (.47, .182), (.34, .157), (.26, .12), (.235, .08)]
    leather = [grp("shoulder", [spl("s", [[0, y, z] for y, z in shoulder], STR, radius=.019)], at=[.085, 0, 0], mirror="x"),
               rbox("chest", [0, .49, .186], [.17, .03, .016], "#4a4438", .006), rbox("belt", [0, .25, .112], [.3, .048, .022], "#4a4438", .008)]
    brass += [rbox("buckle_chest", [0, .49, .197], [.05, .045, .016], "#9aa0a6", .006), rbox("buckle_belt", [0, .25, .126], [.066, .06, .018], "#9aa0a6", .008),
              both("adj", [rbox("adj", [.085, .42, .188], [.054, .024, .016], "#9aa0a6", .005)])]
    arms = [both("arm", [rod("back", [X + .05, .31, .0], [.265, .31, .02], .022, SIL2),
                         rbox("bar", [.255, .3, .13], [.034, .042, .25], SIL2, .008), rbox("knuckle", [.252, .3, .24], [.052, .052, .052], DARK, .012),
                         ball("button", [.262, .444, .268], .032, RED), cyl("ring", [.246, .365, .252], .029, .016, SIL, round=.3, rotate=[11, 0, -6])])]
    alu += [rod("side_feed", [-X - .09, .34, -.02], [-X - .128, .36, -.02], .012, SIL2), rod("side_feed2", [-X - .09, .53, -.02], [-X - .128, .51, -.02], .012, SIL2)]
    pad += [cyl("coil", [-X - .128, .435, -.02], .019, .16, BLK, round=.4), grp("ribs", [cyl("rib", [-X - .128, .435, -.02], .025, .012, BLK, round=.5)], repeat=lin(1, 6, 1, 0, .025, 0))]
    mats = {"Aluminium": "aluminium", "Red_paint": "aluminium", "Dark_steel": "steel", "Panel": "aluminium", "Brass": "brass", "Rubber": "rubber", "Leather": "leather", "Arms": "aluminium"}
    t = tags("jetpack", ["jet pack", "rocket pack", "rocket backpack"], mats, setting=["street"], hollow=["Aluminium", "Red_paint", "Dark_steel", "Panel", "Brass", "Arms"])
    layers = [L("Aluminium", alu, .3, .75), L("Red_paint", red, .4, .3), L("Dark_steel", dark, .4, .7), L("Panel", panel, .4, .6), L("Brass", brass, .35, .8), L("Rubber", pad, .85), L("Leather", leather, .7), L("Arms", arms, .35, .7)]
    for l in layers: l["shapes"] = [grp(l["name"] + "_fit", l["shapes"], size=.965)]
    write(VEH / "jetpack", "c02", "Jetpack standing on its two ribbed nozzles: silver tanks with red pointed noses and caps, bands, black quilted back pad, webbing straps with buckles, hoses into the frame, two hand controls on arms.",
          t, layers)


# ------------------------------------------------------------------ train track
def train_track():
    rnd = random.Random(7)
    GR, LEN, X = "#8f8a82", 6.0, .78
    stones = [box("bed", [0, .08, 0], [3.0, .16, LEN], GR),
              box("slope_l", [-1.5, .17, 0], [.34, .34, LEN + 1], GR, mode="sub", rotate=[0, 0, 45]),
              box("slope_r", [1.5, .17, 0], [.34, .34, LEN + 1], GR, mode="sub", rotate=[0, 0, 45])]
    for i in range(130):
        edge = i < 90
        if edge:
            s = rnd.choice((-1, 1)); x = s * rnd.uniform(1.3, 1.52); y = .15 - max(0, abs(x) - 1.32) * .72
        else:
            x = rnd.uniform(-1.2, 1.2); y = .158
        z = rnd.uniform(-LEN / 2 + .09, LEN / 2 - .09)
        d = rnd.uniform(.08, .15) if edge else rnd.uniform(.07, .11)
        y = max(y, d * .55)
        c = rnd.choice(("#a39e95", "#7e7971", "#918a80", "#b0aaa0"))
        stones.append(box(f"st{i}", r4([x, y, z]), r4([d, d * .65, d * 1.15]), c, round=.45, rotate=[rnd.randint(-25, 25), rnd.randint(0, 90), rnd.randint(-25, 25)]))
    wood, plates = [], []
    n = 10; p = LEN / n
    for i in range(n):
        z = -LEN / 2 + p * (i + .5)
        c = ("#6e4a2e", "#7a5434", "#64422a")[i % 3]
        wood.append(grp(f"tie{i}", [rbox("t", [0, .21, 0], [2.5, .13, .27], c, .02),
                                    box("grain", [rnd.uniform(-.2, .2), .275, rnd.uniform(-.05, .05)], [rnd.uniform(1.4, 1.9), .016, .012], "#4c301d", mode="sub"),
                                    box("check", [1.2, .275, .02], [.3, .03, .014], "#4c301d", mode="sub")], at=[0, 0, round(z, 4)], rotate=[0, 180 * (i % 2), 0]))
    RUST, DK, TOP = "#7b5443", "#54413a", "#c3c8cd"
    plates.append(grp("fixings", [rbox("plate", [X, .282, 0], [.36, .026, .18], DK, .006),
                                  grp("spikes", [cyl("spike", [.125, .3, .045], .022, .04, "#3d302b", round=.5), cyl("spike2", [-.125, .3, -.045], .022, .04, "#3d302b", round=.5)], at=[X, 0, 0])],
                      mirror="x", repeat=lin(1, 1, n, 0, 0, p)))
    rail = grp("rail", [box("foot", [X, .31, 0], [.17, .032, LEN], RUST), box("fillet", [X, .33, 0], [.07, .03, LEN], RUST),
                        box("web", [X, .375, 0], [.042, .11, LEN], RUST), rbox("head", [X, .445, 0], [.095, .056, LEN], RUST, .016),
                        rbox("shine", [X, .468, 0], [.07, .018, LEN], TOP, .006)], mirror="x")
    t = tags("train_track", ["railroad", "track", "railway", "rails"], {"Gravel": "gravel", "Lumber": "lumber", "Steel": "steel"}, setting=["road"])
    write(VEH / "train_track", "c02", "Six metres of straight track: bevelled ballast bed with loose stones on its shoulders, ten weathered sleepers, baseplates and spikes, two rails with foot, web and a bright worn head.",
          t, [L("Gravel", stones, .95), L("Lumber", wood, .85), L("Steel", plates + [rail], .4, .6)])


# ------------------------------------------------------------------ armchair
def armchair():
    TEAL, TEAL2, WOOD = "#6e969a", "#5d8286", "#8a5530"
    cloth = [rbox("base", [0, .285, .02], [.66, .17, .66], TEAL, .045),
             rbox("seat", [0, .41, .07], [.6, .12, .6], TEAL, .035),
             grp("seat_piping", [box("p", [0, .372, .07], [1, .008, .9], TEAL2)], mode="seam", blend=.008),
             grp("arm", [grp("a", [grp("body", [rbox("slab", [0, .43, .01], [.105, .46, .72], TEAL, .045),
                                                 box("slope", [0, .114, -.058], [.4, 1.0, 1.4], TEAL, mode="intersect", rotate=[7.4, 0, 0])]),
                                   rod("top", [0, .556, .315], [0, .638, -.315], .05, TEAL, round=1, blend=.025)], at=[.342, 0, 0], rotate=[0, 0, -5])], mirror="x"),
             grp("back", [rbox("slab", [0, .25, 0], [.62, .55, .15], TEAL, .068),
                          ball("swell", [0, .27, .045], [.56, .46, .1], TEAL, blend=.05),
                          ball("dimple0", [0, .36, .108], [.05, .05, .03], TEAL2, mode="sub", blend=.02),
                          grp("dimple", [ball("d", [.17, .36, .092], [.05, .05, .03], TEAL2, mode="sub", blend=.02)], mirror="x"),
                          ball("button0", [0, .36, .094], [.022, .022, .014], TEAL2),
                          grp("button", [ball("b", [.17, .36, .078], [.022, .022, .014], TEAL2)], mirror="x")],
                 at=[0, .33, -.27], rotate=[-11, 0, 0])]
    wood = [grp("legf", [rod("l", [.27, .21, .27], [.315, .012, .325], .03, WOOD, cone=.45, round=.2)], mirror="x"),
            grp("legb", [rod("l", [.27, .21, -.25], [.315, .012, -.35], .03, WOOD, cone=.45, round=.2)], mirror="x")]
    t = tags("armchair", [], {"Cloth": "cloth", "Wood": "lumber"}, setting=["home"], hollow=["Cloth"])
    write(FUR / "armchair", "c01", "Mid-century armchair: teal upholstery, thick loose seat cushion with a piping seam, reclined back with a row of three buttons, flaring rolled arms, four splayed tapered wooden legs.",
          t, [L("Cloth", cloth, .95), L("Wood", wood, .55)])


# ------------------------------------------------------------------ bar stool
def bar_stool():
    SEAT, SEAT2, ST, STD, BLK = "#8d8278", "#776d64", "#b4bac0", "#8b9197", "#2a2b2e"
    seat = [lathe("cushion", [0, 0, 0], [[0, .69], [.165, .6901], [.185, .698], [.19, .712], [.19, .75], [.182, .775], [.155, .79], [.09, .799], [0, .802]], SEAT),
            grp("piping", [cyl("o", [0, .757, 0], .2, .008, SEAT2), cyl("i", [0, .757, 0], .184, .1, SEAT2, mode="sub")], mode="sub")]
    T, B = (.115, .66), (.2, .02)
    def at(y): return T[0] + (B[0] - T[0]) * (T[1] - y) / (T[1] - B[1])
    legs = []
    for i, (sx, sz) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        k = math.sqrt(.5)
        legs.append(rod(f"leg{i}", [sx * T[0] * k, T[1], sz * T[0] * k], [sx * B[0] * k, B[1], sz * B[0] * k], .017, ST))
    def hoop(n, y, R, r, c):
        return grp(n, [lathe("ring", [0, y, 0], [[R - r, -r * .4], [R - r * .4, -r], [R + r * .4, -r * .999], [R + r, -r * .4], [R + r, r * .4], [R + r * .4, r * .999], [R - r * .4, r], [R - r, r * .4]][0:0] or [[0, -r], [R + r * .5, -r * .999], [R + r, -r * .4], [R + r, r * .4], [R + r * .5, r], [0, r * 1.001]], c),
                       cyl("bore", [0, y, 0], R - r, 4 * r, c, mode="sub")])
    metal = legs + [hoop("foot_ring", .27, at(.27), .017, ST), hoop("top_ring", .625, at(.625), .013, STD),
                    cyl("plate", [0, .675, 0], .15, .04, STD, round=.3), cyl("column", [0, .63, 0], .03, .1, STD),
                    grp("braces", [rod("br", [-at(.625) * .71, .625, -at(.625) * .71], [at(.625) * .71, .625, at(.625) * .71], .011, STD),
                                   rod("br2", [at(.625) * .71, .625, -at(.625) * .71], [-at(.625) * .71, .625, at(.625) * .71], .011, STD)])]
    k = math.sqrt(.5)
    feet = [grp("feet", [cyl("foot", [B[0] * k, .02, B[0] * k], .023, .04, BLK, round=.3)], mirror="xz")]
    t = tags("bar_stool", ["stool"], {"Leather": "leather", "Steel": "steel", "Black": "plastic"}, setting=["home"], hollow=["Steel"])
    write(FUR / "bar_stool", "c01", "Bar stool: domed padded seat with a piping line on a steel plate, four splayed tube legs, a foot ring, cross braces under the seat, black foot caps.",
          t, [L("Leather", seat, .55), L("Steel", metal, .3, .8), L("Black", feet, .7)])


# ------------------------------------------------------------------ shared furniture helpers
OAK, OAK2, OAK3, STEEL = "#9e6c41", "#8a5c37", "#6d472a", "#b7bcc1"


def handle(n, x, y, z, w, c=STEEL, vert=False, r=.01):
    """Bow handle whose feet sit on the face at z."""
    ax = (lambda u, dz: [x, y + u, z + dz]) if vert else (lambda u, dz: [x + u, y, z + dz])
    return [rod(n + "a", ax(-w / 2, -.004), ax(-w / 2, .026), r, c), rod(n + "b", ax(w / 2, -.004), ax(w / 2, .026), r, c),
            rod(n + "bar", ax(-w / 2 - .012, .028), ax(w / 2 + .012, .028), r * 1.1, c, round=1)]


def drawer(i, cx, y0, w, h, zf, depth, c=OAK, hw=.12, hx=(0,), knob=False, box_c=OAK2):
    """Drawer in an opening w x h whose floor is y0 and whose carcass front is at zf. Returns layers, part."""
    fw, fh = w - .008, h - .008
    wood = [rbox("front", [cx, y0 + h / 2, zf - .002], [fw, fh, .024], c, .004),
            box("floor", [cx, y0 + .006, zf - depth / 2], [w - .02, .016, depth], box_c),
            grp("sides", [box("side", [w / 2 - .02, y0 + h * .34, zf - depth / 2], [.014, h * .66, depth], box_c, mirror="x")], at=[cx, 0, 0]),
            box("back", [cx, y0 + h * .34, zf - depth + .008], [w - .03, h * .66, .014], box_c)]
    metal = []
    for k, dx in enumerate(hx):
        if knob:
            metal += [rod(f"stem{k}", [cx + dx, y0 + h / 2, zf + .006], [cx + dx, y0 + h / 2, zf + .03], .009, STEEL),
                      ball(f"knob{k}", [cx + dx, y0 + h / 2, zf + .036], [.036, .036, .024], STEEL)]
        else:
            metal += handle(f"h{k}", cx + dx, y0 + h / 2, zf + .01, hw)
    part = {"layers": [f"Wood_drawer{i}", f"Metal_drawer{i}"], "joint": "slide", "pivot": [round(cx, 3), round(y0 + h / 2, 3), round(zf, 3)], "axis": [0, 0, 1]}
    return [L(f"Wood_drawer{i}", wood, .55), L(f"Metal_drawer{i}", metal, .3, .85)], part


def drawer_tags(mats, parts_list, wood="lumber", metal="steel"):
    parts = {}
    for i, p in enumerate(parts_list, 1):
        parts[f"drawer{i}"] = p
        mats[f"Wood_drawer{i}"] = wood; mats[f"Metal_drawer{i}"] = metal
    return mats, parts


def pillow(n, at, w, d, h, c, rot=0):
    return grp(n, [rbox("core", [0, 0, 0], [w * .94, h * .55, d * .92], c, h * .27), ball("puff", [0, 0, 0], [w, h, d], c, blend=.05),
                   grp("ear", [ball("e", [w * .41, -h * .05, d * .4], [w * .2, h * .36, d * .24], c, blend=.04)], mirror="xz")], at=r4(at), rotate=[0, rot, 0])


# ------------------------------------------------------------------ bookshelf
def bookshelf():
    W, H, D = 1.1, 1.9, .34
    wood = [rbox("side", [W / 2 - .025, H / 2, 0], [.05, H, D], OAK, .006, mirror="x"),
            rbox("top", [0, H - .025, .004], [W + .012, .055, D + .012], OAK, .006),
            box("plinth", [0, .045, -.008], [W - .08, .09, D - .03], OAK2),
            box("back", [0, H / 2, -D / 2 + .012], [W - .06, H - .04, .02], OAK3)]
    floors = [.09 + i * .354 for i in range(5)]
    wood += [rbox(f"shelf{i}", [0, y + .018, .004], [W - .09, .036, D - .016], OAK, .005) for i, y in enumerate(floors)]
    rnd = random.Random(5)
    COL = ["#8e2f2a", "#2f5672", "#3f6b4a", "#c49a45", "#5a3a62", "#b8633a", "#2e3b52", "#d8cba8", "#6f8f93", "#7a2e3e"]
    books = []
    def upright(x0, x1, y):
        x = x0
        while True:
            t = rnd.uniform(.03, .05); h = rnd.uniform(.215, .29)
            if x + t > x1: return x
            c = rnd.choice(COL); dd = rnd.uniform(.2, .24)
            books.append(rbox(f"b{len(books)}", [x + t / 2, y + h / 2 - .002, .14 - dd / 2 - rnd.uniform(0, .012)], [t + .001, h, dd], c, .007))
            if rnd.random() < .45:
                books.append(box(f"band{len(books)}", [x + t / 2, y + h * .78, .137 - .006], [t * .8, .016, .012], "#d9bd6a" if c != "#d8cba8" else "#8e2f2a"))
                books[-1]["at"][2] = round(books[-2]["at"][2] + dd / 2 - .002, 4)
            x += t + .001
    def stack(x, y, n):
        for k in range(n):
            w = rnd.uniform(.2, .24) - k * .008
            books.append(rbox(f"b{len(books)}", [x + rnd.uniform(-.008, .008), y + .022 + k * .043, .01], [w, .045, .2], rnd.choice(COL), .007))
    def lean(x, y, a, h, t):
        a_ = math.radians(a)
        books.append(rbox(f"b{len(books)}", [x, y + h / 2 * math.cos(a_) + t / 2 * abs(math.sin(a_)) - .006, .02], [t, h, .2], rnd.choice(COL), .007, rotate=[0, 0, a]))
    L0, R0 = -W / 2 + .048, W / 2 - .048
    y = [f + .036 for f in floors]
    upright(L0, -.19, y[4]); stack(.02, y[4], 3); upright(.24, R0, y[4])
    upright(L0, -.02, y[3]); stack(.14, y[3], 2); lean(.35, y[3], 17, .26, .045); upright(.385, R0, y[3])
    upright(L0, R0, y[2])
    e = upright(L0, .06, y[1]); lean(e + .06, y[1], 19, .25, .05); upright(.27, R0, y[1])
    upright(L0, -.2, y[0]); lean(.03, y[0], -24, .24, .05); upright(.17, R0, y[0])
    t = tags("bookshelf", ["bookcase"], {"Wood": "lumber"}, setting=["home", "library"])
    write(FUR / "bookshelf", "c01", "Open bookshelf with a back, plinth and five empty shelves; books are assets of their own.",
          t, [L("Wood", wood, .55)])


# ------------------------------------------------------------------ bunk bed
def bunk_bed():
    A, B = 1.0, .47      # half length (x), half width (z) to the post centres
    wood = [grp("posts", [rbox("post", [A, .81, B], [.085, 1.62, .085], OAK, .018), ball("cap", [A, 1.62, B], [.1, .06, .1], OAK2)], mirror="xz")]
    for i, y in enumerate((.32, 1.14)):
        wood += [rbox(f"rail{i}", [0, y, B], [2 * A, .13, .045], OAK, .01, mirror="z"),
                 grp(f"end{i}", [rbox("low", [A, y, 0], [.045, .12, 2 * B], OAK, .01),
                                 grp("arch", [cyl("o", [A, y - .14, 0], .62, .046, OAK, axis="x"), cyl("in", [A, y - .14, 0], .545, .2, OAK, axis="x", mode="sub"),
                                              box("clip", [A, y + .44, 0], [.2, .2, 2 * B - .04], OAK, mode="intersect")]),
                                 box("spindle", [A, y + .23, 0], [.026, .39, .036], OAK2, round=.5, repeat=lin(1, 1, 7, 0, 0, .112))], mirror="x"),
                 box(f"slats{i}", [0, y + .02, 0], [.11, .025, 2 * B - .03], OAK3, repeat=lin(10, 1, 1, .2, 0, 0))]
    wood += [grp("guard", [rbox("bar", [-.27, 1.42, B], [1.46, .075, .035], OAK, .012),
                           rbox("g_post", [.43, 1.28, B], [.06, .34, .04], OAK, .01), rbox("g_post2", [-.45, 1.3, B], [.05, .24, .036], OAK, .01)]),
             rbox("guard_back", [0, 1.42, -B], [2 * A, .075, .035], OAK, .012),
             grp("guard_backposts", [box("p", [.4, 1.3, -B], [.05, .24, .032], OAK, mirror="x")]),
             grp("ladder", [rod("stile", [.14, .025, .6], [.14, 1.46, .5], .027, OAK2, round=.5)], at=[.56, 0, 0]),
             grp("ladder2", [rod("stile", [-.14, .025, .6], [-.14, 1.46, .5], .027, OAK2, round=.5)], at=[.56, 0, 0]),
             grp("rungs", [rod(f"r{k}", [.42, y, .6 - (y - .025) * .1 / 1.435], [.7, y, .6 - (y - .025) * .1 / 1.435], .022, OAK) for k, y in enumerate((.25, .5, .75, 1.0))]),
             grp("hooks", [rod("h", [.56 - .14, 1.42, .5], [.56 - .14, 1.42, .46], .02, OAK2), rod("h2", [.7, 1.42, .5], [.7, 1.42, .46], .02, OAK2)])]
    WHITE, LINEN, FOLD = "#efece4", "#dfe4ea", "#f7f4ee"
    cloth = []
    for i, y in enumerate((.32, 1.14)):
        top = y + .19
        cloth += [rbox(f"mattress{i}", [0, y + .11, 0], [1.93, .16, 2 * B - .06], WHITE, .05),
                  grp(f"duvet{i}", [rbox("top", [-.29, top, 0], [1.32, .075, 2 * B - .03], LINEN, .036),
                                    rbox("drop", [-.29, top - .06, B - .035], [1.3, .15, .04], LINEN, .018, blend=.03),
                                    ball("fold1", [-.55, top + .012, .08], [.5, .08, .7], LINEN, blend=.07),
                                    ball("fold2", [0, top + .01, -.1], [.3, .07, .6], LINEN, blend=.07),
                                    rbox("turn", [.33, top + .018, 0], [.15, .075, 2 * B - .02], FOLD, .035)]),
                  pillow(f"pillow{i}", [.7, top + .06, .03], .42, .66, .2, FOLD, 7)]
    t = tags("bunk_bed", [], {"Wood": "lumber", "Cloth": "cotton"}, setting=["home", "bedroom"])
    write(FUR / "bunk_bed", "c01", "Wooden bunk bed: four posts, arched spindle ends, side rails and slats, a guard rail round the top bunk, a leaning ladder, two made beds with duvet, turned edge and pillow.",
          t, [L("Wood", wood, .55), L("Cloth", cloth, .95)])


# ------------------------------------------------------------------ chest of drawers
def chest_of_drawers():
    W, D, H = .9, .46, 1.08
    zf = D / 2
    wood = [grp("posts", [rbox("post", [W / 2 - .035, (H - .03) / 2, D / 2 - .035], [.07, H - .03, .07], OAK, .008)], mirror="xz"),
            rbox("top", [0, H - .022, .008], [W + .06, .044, D + .05], OAK, .01),
            grp("case", [rbox("body", [0, .6, -.008], [W - .07, .9, D - .03], OAK, .004)] +
                        [box(f"cav{i}", [x, y + h / 2, .06], [w, h, D - .05], OAK3, mode="sub") for i, (x, y, w, h) in enumerate(
                            [(-.19, .84, .37, .17), (.19, .84, .37, .17), (0, .62, .76, .2), (0, .4, .76, .2), (0, .18, .76, .2)])]),
            box("side_panel", [W / 2 - .03, .6, 0], [.03, .9, D - .1], OAK, mirror="x"),
            grp("apron", [box("a", [0, .15, zf - .045], [W - .1, .06, .03], OAK2)])]
    layers, parts = [], []
    for i, (x, y, w, h) in enumerate([(-.19, .84, .37, .17), (.19, .84, .37, .17), (0, .62, .76, .2), (0, .4, .76, .2), (0, .18, .76, .2)], 1):
        ls, p = drawer(i, x, y, w, h, zf - .012, .38, hw=.09, hx=(0,) if w < .5 else (-.22, .22))
        layers += ls; parts.append(p)
    mats, parts = drawer_tags({"Wood": "lumber"}, parts)
    t = tags("chest_of_drawers", ["dresser"], mats, setting=["home", "bedroom"], parts=parts)
    write(FUR / "chest_of_drawers", "c01", "Chest of drawers on four post legs with an overhanging top: two small drawers over three wide ones, each a real sliding box with bow handles.",
          t, [L("Wood", wood, .55)] + layers)


# ------------------------------------------------------------------ coat rack
def coat_rack():
    W1, W2, DARK = "#8e5a34", "#7a4b2b", "#2c2723"
    wood = [rod("post", [0, .1, 0], [0, 1.74, 0], .03, W1, round=.1),
            lathe("finial", [0, 0, 0], [[0, 1.72], [.032, 1.7201], [.04, 1.74], [.022, 1.758], [.036, 1.785], [.03, 1.81], [0, 1.822]], W2),
            lathe("collar", [0, 0, 0], [[0, .27], [.031, .2701], [.048, .3], [.048, .34], [.031, .37], [0, .3701]], W2)]
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        wood.append(spl(f"foot{a}", [[.025 * c, .32, .025 * s], [.14 * c, .2, .14 * s], [.3 * c, .03, .3 * s]], W1, .028))
    wood.append(grp("braces", [rod("bx", [-.13, .2, -.13], [.13, .2, .13], .014, W2), rod("bz", [-.13, .2, .13], [.13, .2, -.13], .014, W2)]))
    caps = []
    for tier, (y, turn, r) in enumerate([(1.62, 0, .17), (1.38, 90, .16), (1.14, 0, .15), (.78, 90, .14)]):
        for k, a in enumerate((turn, turn + 180) if tier else (0, 90, 180, 270)):
            c, s = math.cos(math.radians(a + 20)), math.sin(math.radians(a + 20))
            end = [r * c, y + .1, r * s]
            wood.append(spl(f"hook{tier}_{k}", [[.02 * c, y - .03, .02 * s], [r * .65 * c, y + .01, r * .65 * s], end], W1, .018))
            caps.append(ball(f"cap{tier}_{k}", end, .048, DARK))
    t = tags("coat_rack", [], {"Wood": "lumber", "Black": "plastic"}, setting=["home", "office"])
    write(FUR / "coat_rack", "c01", "Free-standing wooden coat stand: round post with a turned finial, four tiers of upswept hooks with dark knobs, four curved legs with cross braces.",
          t, [L("Wood", wood, .5), L("Black", caps, .5)])


# ------------------------------------------------------------------ coffee table
def coffee_table():
    W, D = 1.2, .64
    BK, BK2 = "#33363b", "#24262a"
    wood = [rbox("top", [0, .44, 0], [W, .045, D], OAK, .008), rbox("shelf", [0, .15, 0], [W - .07, .03, D - .07], OAK2, .006)]
    for i, (z, x) in enumerate([(-.17, .1), (.02, -.15), (.2, .2)]):
        wood.append(box(f"grain{i}", [x, .4635, z], [W * .6, .008, .008], "#85582f", mode="sub"))
    frame = [grp("end", [rbox("leg", [W / 2 - .035, .212, D / 2 - .025], [.036, .414, .036], BK, .006, mirror="z"),
                         rbox("foot", [W / 2 - .035, .018, 0], [.036, .036, D - .016], BK, .006),
                         rbox("head", [W / 2 - .035, .404, 0], [.036, .036, D - .016], BK, .006),
                         rbox("cross", [W / 2 - .035, .125, 0], [.028, .028, D - .06], BK2, .004)], mirror="x"),
             rbox("long", [0, .404, D / 2 - .025], [W - .08, .032, .028], BK, .005, mirror="z"),
             rbox("under", [0, .125, D / 2 - .05], [W - .08, .028, .028], BK2, .004, mirror="z")]
    t = tags("coffee_table", [], {"Wood": "lumber", "Metal": "steel"}, setting=["home"], hollow=["Metal"])
    write(FUR / "coffee_table", "c01", "Low coffee table: wooden top and lower shelf in a black square-tube frame with a closed loop at each end.",
          t, [L("Wood", wood, .5), L("Metal", frame, .45, .6)])


# ------------------------------------------------------------------ desk
def desk():
    W, D, H = 1.42, .68, .76
    zf = D / 2 - .03
    PX, PW = .45, .42
    wood = [rbox("top", [0, H - .022, 0], [W, .044, D], OAK, .008),
            box("grain", [-.25, H - .0005, .08], [.7, .008, .008], "#85582f", mode="sub"), box("grain2", [.2, H - .0005, -.14], [.6, .008, .008], "#85582f", mode="sub"),
            grp("pedestal", [rbox("body", [PX, .39, 0], [PW, .66, 2 * zf], OAK, .004)] +
                            [box(f"cav{i}", [PX, y + h / 2, .08], [PW - .06, h, 2 * zf - .08], OAK3, mode="sub") for i, (y, h) in enumerate([(.52, .17), (.33, .17), (.1, .21)])]),
            grp("ped_feet", [rbox("f", [.18, .032, zf - .03], [.06, .068, .06], OAK2, .006, mirror="z")], at=[PX, 0, 0], mirror=None) if False else
            grp("ped_feet", [rbox("f", [.18, .033, zf - .035], [.06, .07, .06], OAK2, .006, mirror="xz")], at=[PX, 0, 0]),
            rbox("left", [-W / 2 + .06, .37, 0], [.05, .74, 2 * zf], OAK, .006),
            box("modesty", [-.205, .5, -zf + .03], [.92, .42, .022], OAK2),
            box("apron", [-.205, .675, zf - .025], [.9, .09, .024], OAK)]
    layers, parts = [], []
    for i, (y, h) in enumerate([(.52, .17), (.33, .17), (.1, .21)], 1):
        ls, p = drawer(i, PX, y, PW - .06, h, zf - .01, .5, hw=.1)
        layers += ls; parts.append(p)
    mats, parts = drawer_tags({"Wood": "lumber"}, parts)
    t = tags("desk", [], mats, setting=["office", "home"], parts=parts)
    write(FUR / "desk", "c01", "Desk: overhanging top, a pedestal with three real sliding drawers on the right, a panel leg on the left, an apron and a modesty panel behind.",
          t, [L("Wood", wood, .55)] + layers)


# ------------------------------------------------------------------ dining table
def dining_table():
    W, D, H = 1.65, .95, .76
    x, z = W / 2 - .09, D / 2 - .09
    wood = [rbox("top", [0, H - .022, 0], [W, .045, D], OAK, .01)]
    wood += [box(f"plank{i}", [0, H + .0005, zz], [W + .2, .01, .01], "#80542e", mode="sub") for i, zz in enumerate((-.237, 0, .237))]
    wood += [grp("legs", [box("l", [x, (H - .13) / 2, z], [.082, H - .13, .082], OAK, cone=.36, rotate=[180, 0, 0]),
                          rbox("block", [x, H - .09, z], [.09, .11, .09], OAK, .008)], mirror="xz"),
             box("apron_long", [0, H - .09, z + .012], [2 * x, .09, .028], OAK2, mirror="z"),
             box("apron_short", [x + .012, H - .09, 0], [.028, .09, 2 * z], OAK2, mirror="x")]
    t = tags("dining_table", ["table"], {"Wood": "lumber"}, setting=["home"])
    write(FUR / "dining_table", "c01", "Plain dining table: plank top with fine joints, apron, four tapered legs with square blocks at the joints.",
          t, [L("Wood", wood, .5)])


# ------------------------------------------------------------------ double bed
def double_bed():
    W, LN = 1.6, 2.12
    x, z0, z1 = W / 2 - .035, -LN / 2 + .035, LN / 2 - .035
    wood = [grp("headposts", [rbox("p", [x, .52, 0], [.07, 1.04, .07], OAK, .01)], at=[0, 0, z0], mirror="x"),
            rbox("headboard", [0, .77, z0], [W - .09, .46, .04], OAK, .008),
            rbox("headcap", [0, 1.035, z0], [W + .02, .045, .09], OAK2, .012),
            box("headgroove", [0, .9, z0 + .022], [W - .12, .008, .012], OAK3, mode="sub"),
            rbox("headlow", [0, .34, z0], [W - .09, .14, .035], OAK2, .006),
            grp("footposts", [rbox("p", [x, .2, 0], [.075, .4, .075], OAK, .012)], at=[0, 0, z1], mirror="x"),
            rbox("footrail", [0, .27, z1], [W - .08, .16, .045], OAK, .01),
            rbox("side", [x, .27, 0], [.04, .15, LN - .1], OAK, .008, mirror="x"),
            box("slats", [0, .3, 0], [W - .1, .03, .12], OAK3, repeat=lin(1, 1, 8, 0, 0, .25))]
    WHITE, DUV, FOLD = "#e9e6de", "#f4f1ea", "#dcd8cf"
    cloth = [rbox("mattress", [0, .42, .005], [1.49, .22, 1.97], WHITE, .06),
             grp("duvet", [rbox("top", [0, .55, .29], [1.58, .1, 1.46], DUV, .048),
                           grp("flank", [rbox("f", [.765, .45, .3], [.07, .26, 1.4], DUV, .033, blend=.04)], mirror="x"),
                           rbox("end", [0, .46, 1.0], [1.5, .24, .08], DUV, .037, blend=.04),
                           ball("fold1", [-.28, .575, .6], [1.05, .085, .2], DUV, rotate=[0, -32, 0], blend=.08),
                           ball("fold2", [.38, .575, .42], [.72, .075, .17], DUV, rotate=[0, 48, 0], blend=.08),
                           ball("fold3", [-.3, .575, .08], [.66, .065, .15], DUV, rotate=[0, 12, 0], blend=.07),
                           ball("corner_l", [-.7, .45, .93], [.24, .34, .26], DUV, blend=.09), ball("corner_r", [.7, .45, .93], [.24, .34, .26], DUV, blend=.09),
                           rbox("turn", [0, .578, -.4], [1.585, .09, .2], FOLD, .044)]),
             pillow("pillow_l", [-.37, .605, -.73], .66, .42, .19, DUV, 4), pillow("pillow_r", [.37, .605, -.73], .66, .42, .19, DUV, -4)]
    t = tags("double_bed", ["bed"], {"Wood": "lumber", "Cloth": "cotton"}, setting=["bedroom", "home"])
    write(FUR / "double_bed", "c01", "Double bed: panelled headboard with a cap rail, low foot rail, side rails, slats, mattress, a draped duvet with a few broad folds and turned-down edge, two plump pillows.",
          t, [L("Wood", wood, .55), L("Cloth", cloth, .95)])


# ------------------------------------------------------------------ filing cabinet
def filing_cabinet():
    W, D, H = .47, .62, 1.32
    zf = D / 2
    GR, GR2, GR3 = "#cdd0d0", "#b9bdbe", "#7d8285"
    ys = [.07, .475, .88]; h = .39
    body = [grp("case", [rbox("body", [0, (H - .02) / 2 + .01, -.006], [W, H - .02, D - .012], GR, .012)] +
                        [box(f"cav{i}", [0, y + h / 2, .06], [W - .05, h, D - .08], GR3, mode="sub") for i, y in enumerate(ys)]),
            rbox("cap", [0, H - .012, 0], [W + .008, .024, D + .004], GR, .006),
            cyl("lock", [W / 2 - .05, H - .03, zf - .012], .012, .016, GR3, axis="z", round=.2),
            box("plinth", [0, .01, -.02], [W - .04, .025, D - .08], GR3)]
    layers, parts, mats = [], {}, {"Metal": "steel"}
    for i, y in enumerate(ys, 1):
        cy = y + h / 2
        front = [rbox("front", [0, cy, zf - .006], [W - .03, h - .012, .024], GR, .005),
                 box("floor", [0, y + .006, .02], [W - .07, .016, D - .1], GR2),
                 box("side", [(W - .08) / 2, y + .12, .02], [.012, .23, D - .1], GR2, mirror="x"),
                 box("back", [0, y + .12, -D / 2 + .08], [W - .08, .23, .012], GR2)]
        hw = [rbox("label", [0, cy + .085, zf + .008], [.13, .062, .012], GR3, .004),
              box("card", [0, cy + .085, zf + .016], [.102, .038, .01], "#f1efe8")]
        hw += handle("h", 0, cy - .02, zf + .005, .11, "#8f969c")
        layers += [L(f"Metal_drawer{i}", front, .45, .4), L(f"Metal_grip{i}", hw, .3, .85)]
        mats[f"Metal_drawer{i}"] = "steel"; mats[f"Metal_grip{i}"] = "steel"
        parts[f"drawer{i}"] = {"layers": [f"Metal_drawer{i}", f"Metal_grip{i}"], "joint": "slide", "pivot": [0, round(cy, 3), round(zf, 3)], "axis": [0, 0, 1]}
    t = tags("filing_cabinet", [], mats, setting=["office"], hollow=["Metal"] + [k for k in mats if k.startswith("Metal_drawer")], parts=parts)
    write(FUR / "filing_cabinet", "c01", "Three-drawer steel filing cabinet: each drawer a sliding tray with a blank card holder and a bow handle, a lock at the top, recessed plinth.",
          t, [L("Metal", body, .45, .4)] + layers)


# ------------------------------------------------------------------ kitchen cabinet
def kitchen_cabinet():
    W, H, D = 1.6, .76, .36
    zf = D / 2 - .02
    PALE, PALE2, IN = "#d8cab0", "#c9b99c", "#a8967a"
    wood = [grp("case", [rbox("body", [0, H / 2, -.015], [W, H, D - .03], PALE2, .006),
                         box("cav_l", [-.394, H / 2, .03], [.752, H - .07, D - .06], IN, mode="sub"),
                         box("cav_r", [.394, H / 2, .03], [.752, H - .07, D - .06], IN, mode="sub")]),
            box("shelf", [0, H * .5, -.015], [W - .05, .024, D - .07], PALE2)]
    layers, parts, mats = [], {}, {"Wood": "lumber"}
    dw, dh = .394, H - .012
    for i in range(4):
        cx = -W / 2 + .006 + dw / 2 + i * (dw + .004)
        side = 1 if i % 2 == 0 else -1          # where the handle is
        door = [rbox("leaf", [cx, H / 2, zf + .014], [dw, dh, .03], PALE, .005),
                grp("groove", [box("o", [cx, H / 2, zf + .03], [dw - .11, dh - .12, .022], IN), box("i", [cx, H / 2, zf + .03], [dw - .14, dh - .15, .1], IN, mode="sub")], mode="sub"),
                rbox("panel", [cx, H / 2, zf + .027], [dw - .17, dh - .18, .016], PALE, .007)]
        hx = cx + side * (dw / 2 - .032)
        grip = handle("h", hx, .2, zf + .024, .13, "#8d9398", vert=True, r=.009)
        layers += [L(f"Wood_door{i + 1}", door, .55), L(f"Metal_door{i + 1}", grip, .3, .85)]
        mats[f"Wood_door{i + 1}"] = "lumber"; mats[f"Metal_door{i + 1}"] = "steel"
        parts[f"door{i + 1}"] = {"layers": [f"Wood_door{i + 1}", f"Metal_door{i + 1}"], "joint": "hinge", "pivot": [round(cx - side * dw / 2, 3), H / 2, round(zf + .014, 3)], "axis": [0, 1, 0]}
    t = tags("kitchen_cabinet", ["cabinet", "cupboard"], mats, mount="wall", setting=["kitchen", "home"], parts=parts)
    write(FUR / "kitchen_cabinet", "c01", "Kitchen wall cabinet in pale washed wood: two pairs of raised-panel doors with upright bow handles, hinged, two compartments with a shelf.",
          t, [L("Wood", wood, .6)] + layers)


# ------------------------------------------------------------------ nightstand
def nightstand():
    W, D, H = .5, .43, .62
    zf = D / 2
    wood = [grp("posts", [rbox("post", [W / 2 - .025, (H - .03) / 2, D / 2 - .025], [.05, H - .03, .05], OAK, .006)], mirror="xz"),
            rbox("top", [0, H - .018, .004], [W + .05, .036, D + .045], OAK, .008),
            grp("case", [rbox("box", [0, .495, -.004], [W - .06, .18, D - .02], OAK, .003), box("cav", [0, .495, .05], [W - .11, .14, D - .05], OAK3, mode="sub")]),
            rbox("shelf", [0, .15, 0], [W - .06, .03, D - .03], OAK, .004),
            box("side", [W / 2 - .03, .29, 0], [.022, .27, D - .08], OAK2, mirror="x"),
            box("back", [0, .29, -D / 2 + .025], [W - .08, .27, .016], OAK3),
            box("lip", [0, .112, zf - .028], [W - .08, .05, .022], OAK2)]
    layers, p = drawer(1, 0, .425, W - .11, .14, zf - .012, .34, knob=True)
    mats, parts = drawer_tags({"Wood": "lumber"}, [p])
    t = tags("nightstand", ["bedside table"], mats, setting=["bedroom", "home"], parts=parts)
    write(FUR / "nightstand", "c01", "Bedside table on four post legs: overhanging top, one sliding drawer with a round knob, an open niche with sides, back and shelf below.",
          t, [L("Wood", wood, .55)] + layers)


# ------------------------------------------------------------------ office chair
def office_chair():
    BK, FAB, FAB2, MESH, MET = "#4a4e54", "#3a3d43", "#2d3035", "#72777f", "#b4babf"
    base = [lathe("hub", [0, 0, 0], [[0, .085], [.06, .0851], [.062, .14], [.04, .165], [0, .1651]], BK)]
    casters = []
    for i in range(5):
        a = math.radians(90 + 72 * i + 36); c, s = math.cos(a), math.sin(a)
        R = .33
        base += [rod(f"spoke{i}", [.03 * c, .14, .03 * s], [R * c, .092, R * s], .03, BK, round=.6, cone=.15),
                 rod(f"pin{i}", [R * c, .05, R * s], [R * c, .098, R * s], .016, BK)]
        yaw = round(-math.degrees(a), 2)
        casters.append(grp(f"caster{i}", [cyl("wheel", [0, .033, .023], .033, .02, "#1e1f22", axis="z", round=.35, mirror="z"),
                                          cyl("cap", [0, .033, .036], .012, .008, MET, axis="z", mirror="z"),
                                          rbox("hood", [0, .06, 0], [.05, .022, .044], BK, .01)], at=[round(R * c, 4), 0, round(R * s, 4)], rotate=[0, yaw, 0]))
    base += casters
    base += [cyl("column_low", [0, .24, 0], .034, .18, BK, round=.1), cyl("piston", [0, .37, 0], .022, .1, MET)]
    seat = [rbox("mech", [0, .425, -.02], [.22, .05, .24], BK, .012),
            rod("lever", [.08, .42, 0], [.25, .405, .03], .011, BK), rbox("lever_tab", [.265, .405, .033], [.06, .022, .032], BK, .009)]
    cushion = [rbox("pan", [0, .462, .02], [.47, .035, .45], FAB2, .016),
               rbox("cushion", [0, .5, .025], [.5, .075, .48], FAB, .037),
               ball("swell", [0, .515, .05], [.42, .07, .38], FAB, blend=.04)]
    # arm supports and pads
    seat += [grp("arm", [rod("low", [.19, .43, -.03], [.295, .44, -.04], .022, BK), rod("up", [.295, .43, -.04], [.3, .66, -.03], .024, BK),
                         rbox("pad", [.3, .675, .01], [.075, .035, .26], "#2a2b2f", .016)], mirror="x")]
    # curved back: a shallow cylinder shell, outline cut by rounded boxes
    R, zc = .75, .75 - .27
    def shell(n, t, c, dz=0): return grp(n, [cyl("o", [0, .84, zc + dz], R + t / 2, .8, c), cyl("i", [0, .84, zc + dz], R - t / 2, 1, c, mode="sub")])
    def outline(n, w, h, c, **k): return rbox(n, [0, .83, -.25], [w, h, .3], c, min(.11, w / 2), **k)
    def outer(n, c): return cyl(n, [0, 0, 0], .001, .001, c)
    frame = grp("frame", [shell("s", .036, BK), outline("out", .46, .56, BK, mode="intersect"), outline("in", .39, .49, BK, mode="sub")])
    mesh = [grp("mesh", [shell("s", .02, MESH), outline("out", .41, .51, MESH, mode="intersect")])]
    lumbar = grp("lumbar", [shell("s", .022, BK, -.016), rbox("band", [0, .72, -.27], [.43, .075, .3], BK, .025, mode="intersect")])
    support = grp("support", [shell("s", .018, BK, .012),
                              grp("shape", [rbox("belt", [0, .7, -.25], [.42, .055, .3], BK, .026),
                                            rbox("wing", [.075, .72, -.25], [.17, .05, .3], BK, .024, mirror="x", rotate=[0, 0, 22]),
                                            rbox("stem", [0, .62, -.25], [.055, .17, .3], BK, .025)], mode="intersect")])
    seat += [frame, lumbar, support,
             spl("spine", [[0, .425, -.11], [0, .44, -.25], [0, .53, -.308], [0, .72, -.297]], BK, .026),
             grp("yoke", [rod("y", [0, .52, -.3], [.14, .62, -.292], .018, BK)], mirror="x")]
    parts = {"seat": {"layers": ["Plastic_seat", "Cloth_seat", "Cloth_back"], "joint": "spin", "pivot": [0, .42, 0], "axis": [0, 1, 0]}}
    t = tags("office_chair", ["desk chair"], {"Plastic": "plastic", "Plastic_seat": "plastic", "Cloth_seat": "cloth", "Cloth_back": "cloth"}, setting=["office"], parts=parts, hollow=["Plastic"])
    write(FUR / "office_chair", "c01", "Task chair: five-spoke base with twin-wheel casters, gas column, lever, padded seat, two armrests, a curved open frame with a mesh panel, lumbar band and spine.",
          t, [L("Plastic", base, .55), L("Plastic_seat", seat, .55), L("Cloth_seat", cushion, .95), L("Cloth_back", mesh, .85)])


ALL = {f.__name__: f for f in (hang_glider, jetpack, train_track, armchair, bar_stool, bookshelf, bunk_bed, chest_of_drawers, coat_rack, coffee_table, desk, dining_table, double_bed, filing_cabinet, kitchen_cabinet, nightstand, office_chair)}
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
