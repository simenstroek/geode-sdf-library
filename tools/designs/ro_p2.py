"""Roman props, batch ro_p2: furniture, market, transport, farm, tools, harbour, town.
  python tools/designs/ro_p2.py [id ...]   writes each to its next free candidate (or its latest one of this batch)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L, horn
from fantasy_kit import chain
ROOT = pathlib.Path(__file__).resolve().parents[2]

WOOD, WOOD_L, WOOD_D, RED = "#7a4a2c", "#8f5d38", "#4a2f20", "#6e3424"
BRONZE, BRONZE_L, IRON, IRON_L, BRASS = "#8a6d3a", "#a8884c", "#565a5f", "#74797f", "#b08d3f"
MARBLE, MARBLE_D, LEATHER, ROPE, WICKER, WICKER_D = "#e6e0d2", "#cfc7b6", "#c9a876", "#b0905c", "#b08347", "#8a6434"
LAVA, LAVA_D, STONE, STONE_D, CRIM, CREAM = "#5f635f", "#484b48", "#a9a292", "#8f8d84", "#a63a2b", "#e2d6b8"
OUT = {}


def asset(path, about, is_, layers, mats, mount="ground", **tags):
    """mats: layer name -> material, or (material, extra dict)."""
    ml = {}
    for k, v in mats.items():
        m, x = v if isinstance(v, tuple) else (v, {})
        ml[k] = {"material": m, **x}
    OUT[path.split("/")[-1]] = (path, {"about": about, "tags": {"schema": 1, "is": is_, "mount": mount, **tags, "layers": ml},
                                       "layers": [L(n, s, *r) for n, s, *r in layers]})


def arc(n, p0, p1, sag, w, d, c, z=0, **k):
    """Flat curved bar (axis z) from p0 to p1 in x-y, bulging `sag` to the left of p0->p1 (negative: right)."""
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]; h = math.hypot(dx, dy); s = 1 if sag > 0 else -1; a = abs(sag)
    nx, ny = -dy/h*s, dx/h*s; mx, my = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2; R = (h*h/4+a*a)/(2*a)
    cx, cy = mx-nx*(R-a), my-ny*(R-a); wn = a+2*w
    return grp(n, [cyl("o", [cx, cy, z], R+w/2, d, c, axis="z"), cyl("i", [cx, cy, z], R-w/2, d+.2, c, axis="z", mode="sub"),
                   box("clip", [mx+nx*(wn/2-w), my+ny*(wn/2-w), z], [h+w*.2, wn, d+.2], c, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], mode="intersect")], **k)


def hoop(n, at, R, t, h, c, axis="y", **k):
    return grp(n, [cyl("o", [0, 0, 0], R+t/2, h, c, axis=axis, round=k.pop("round", .2)), cyl("i", [0, 0, 0], R-t/2, h+.2, c, axis=axis, mode="sub")], at=at, **k)


def wheel(at, R, w, n, spoke=.085, hub=.2, rim=.17, turn=True, hubc=None):
    """Spoked wheel, axle along x (turn) or z: (wood, iron, hub fitting) shape groups."""
    t = {"rotate": [0, 90, 0]} if turn else {}
    hubc = hubc or BRONZE
    ro, ri = R*.955, R*(.955-rim); s = R*spoke
    wood = grp("Wheel", [
        grp("rim", [cyl("o", [0, 0, 0], ro, w, WOOD_L, axis="z", round=.08), cyl("i", [0, 0, 0], ri, w*2, WOOD_L, axis="z", mode="sub"),
                    grp("felloes", [box("j", [0, 0, 0], [.009, R*rim*1.6, w*2], WOOD_D)], repeat=rad(n//2, (ro+ri)/2, "z"), mode="seam", blend=.008)]),
        grp("spokes", [lathe("s", [0, 0, 0], [[s*.75, -(ri-R*hub)/2-.03], [s*.95, -(ri-R*hub)*.3], [s*.6, 0], [s*.55, (ri-R*hub)*.3], [s*.45, (ri-R*hub)/2+.03]], WOOD)],
            repeat=rad(n, (ri+R*hub)/2, "z")),
        lathe("nave", [0, 0, 0], [[R*hub*.6, -w*1.5], [R*hub*.75, -w*1.2], [R*hub*1.05, -w*.5], [R*hub*1.1, 0], [R*hub*1.05, w*.5], [R*hub*.75, w*1.2], [R*hub*.6, w*1.5]], WOOD, axis="z"),
        cyl("bore", [0, 0, 0], R*hub*.28, w*5, WOOD_D, axis="z", mode="sub")], at=at, **t)
    iron = grp("Tyre", [cyl("o", [0, 0, 0], R, w*.92, IRON, axis="z", round=.06), cyl("i", [0, 0, 0], ro-.004, w*3, IRON, axis="z", mode="sub"),
                        grp("nails", [ball("nail", [0, 0, 0], [R*.05, R*.05, w*.3], IRON_L)], repeat=rad(n, ro-R*.035, "z"), at=[0, 0, w/2])], at=at, **t)
    fit = grp("Hub", [grp("bands", [hoop("band", [0, 0, w*1.18], R*hub*.77, R*.04, w*.28, hubc, "z"), hoop("cap", [0, 0, w*1.55], R*hub*.43, R*hub*.3, w*.35, hubc, "z")], mirror="z")], at=at, **t)
    return wood, iron, fit


def spin(layers, at, axis):
    return {"layers": layers, "joint": "spin", "pivot": [round(v, 3) for v in at], "axis": axis}


# ------------------------------------------------------------------ furniture
def sella_curulis():
    br, le = [], []
    pv = .265
    for sx in (-1, 1):
        t, m, f = [sx*.265, .50], [0, pv], [-sx*.265, .06]
        br += [arc(f"up{sx}", t, m, sx*.05, .05, .044, BRONZE), arc(f"low{sx}", m, f, -sx*.05, .05, .044, BRONZE),
               arc(f"upline{sx}", t, m, sx*.05, .012, .058, BRONZE_L), arc(f"lowline{sx}", m, f, -sx*.05, .012, .058, BRONZE_L),
               # foot scroll turned outward, head scroll that carries the seat rail
               grp(f"foot{sx}", [cyl("curl", [0, 0, 0], .042, .056, BRONZE, axis="z", round=.15), hoop("groove", [0, 0, .03], .022, .009, .016, BRONZE, "z", mode="sub"),
                                 ball("eye", [0, 0, .024], [.024, .024, .016], BRONZE_L)], at=[-sx*.285, .042, 0]),
               grp(f"head{sx}", [cyl("curl", [0, 0, 0], .037, .06, BRONZE, axis="z", round=.15), hoop("groove", [0, 0, .032], .02, .008, .016, BRONZE, "z", mode="sub"),
                                 ball("eye", [0, 0, .028], [.022, .022, .016], BRONZE_L)], at=[sx*.27, .505, 0])]
    frames = grp("Frames", [grp("frame", br, at=[0, 0, .19])], mirror="z")
    bars = [cyl("rail", [sx*.27, .505, 0], .022, .40, BRONZE, axis="z") for sx in (-1, 1)]
    bars += [cyl("pivot_bar", [0, pv, 0], .016, .42, BRONZE, axis="z"), grp("rosette", [cyl("disc", [0, pv, .22], .036, .024, BRONZE_L, axis="z", round=.2), ball("boss", [0, pv, .235], .028, BRONZE)], mirror="z"),
             # low stretcher between front and back frames, turned
             cyl("stretch_l", [-.2, .165, 0], .015, .40, BRONZE, axis="z"), cyl("stretch_r", [.2, .165, 0], .015, .40, BRONZE, axis="z"),
             grp("knops", [ball("knop", [.2, .165, .06], [.042, .042, .05], BRONZE_L)], mirror="xz")]
    le = [arc("seat", [-.268, .532], [.268, .532], -.062, .022, .37, LEATHER),
          grp("wraps", [cyl("wrap", [.27, .508, 0], .030, .34, LEATHER, axis="z", round=.1)], mirror="x"),
          grp("hems", [arc("hem", [-.265, .537], [.265, .537], -.062, .016, .022, "#a88656", z=.182)], mirror="z")]
    asset("roman/props/furniture/sella_curulis",
          "Curule seat. Mass: two X frames of S legs (each two machined arcs) joined by turned bars. Cut: ring grooves in the foot and head scrolls. Mirror: front/back in z. "
          "Added: slung leather seat wrapped round the two seat rails, pivot rosettes, low stretchers.",
          "stool", [("Bronze", [frames, *bars], .35, 1), ("Leather", le, .8)], {"Bronze": "bronze", "Leather": "leather"},
          aka=["curule chair", "folding stool", "magistrate seat", "x chair"], style=["classical"], setting=["palace"])


def bench_marble():
    top = [box("slab", [0, .50, 0], [1.46, .075, .48], MARBLE, round=.12), box("ovolo", [0, .455, 0], [1.40, .035, .43], MARBLE, round=.5),
           box("fillet", [0, .432, 0], [1.37, .022, .40], MARBLE_D),
           box("line", [0, .515, 0], [1.6, .010, .7], MARBLE_D, mode="seam", blend=.008)]
    T = .17
    sup = [box("body", [0, .235, 0], [T, .39, .28], MARBLE),
           grp("waist", [cyl("scoop", [0, .215, .215], .12, T+.1, MARBLE_D, axis="x")], mode="sub", mirror="z"),
           grp("volutes", [cyl("top_roll", [0, .345, .13], .082, T+.006, MARBLE, axis="x", round=.08), cyl("low_roll", [0, .11, .13], .064, T+.006, MARBLE, axis="x", round=.08)], mirror="z"),
           grp("spirals", [hoop("s1", [T/2, .345, .13], .048, .014, .03, MARBLE_D, "x"), ball("e1", [T/2, .345, .13], [.02, .036, .036], MARBLE_D),
                           hoop("s2", [T/2, .11, .13], .036, .012, .03, MARBLE_D, "x")], mode="sub", mirror="z"),
           grp("spirals_in", [hoop("s1", [-T/2, .345, .13], .048, .014, .03, MARBLE_D, "x"), hoop("s2", [-T/2, .11, .13], .036, .012, .03, MARBLE_D, "x")], mode="sub", mirror="z"),
           grp("palm", [box("leaf", [T/2, .22, 0], [.022, .24, .020], MARBLE_D), box("leaf_r", [T/2, .22, .045], [.022, .18, .018], MARBLE_D, rotate=[14, 0, 0], mirror="z")], mode="sub"),
           grp("flutes", [box("flute", [.036, .23, .15], [.022, .34, .09], MARBLE_D)], mode="sub", mirror="xz"),
           # lion paw on a sole block
           grp("paws", [ball("paw", [0, .072, .175], [T*.95, .085, .13], MARBLE, blend=.012),
                        box("toe_cuts", [.028, .065, .235], [.012, .07, .06], MARBLE_D, mode="sub"), box("toe_cut_mid", [-.028, .065, .235], [.012, .07, .06], MARBLE_D, mode="sub")], mirror="z"),
           box("sole", [0, .028, 0], [T+.04, .056, .50], MARBLE, round=.08),
           box("cap", [0, .412, 0], [T+.025, .028, .39], MARBLE, round=.2)]
    asset("roman/props/furniture/bench_marble",
          "Marble bench. Mass: moulded slab on two end supports. Cut: scooped waist, spiral volutes, leaf and flutes, toe grooves. Mirror: supports in x, each in z. "
          "Joints: supports capped under the slab, each on its own sole.",
          "bench", [("Marble", [*top, grp("Supports", [grp("support", sup, at=[.54, 0, 0])], mirror="x")], .35)], {"Marble": ("marble", {"finish": ["carved", "polished"]})},
          aka=["stone seat", "garden bench", "marble seat"], style=["classical"], setting=["garden", "bath", "palace"])


def bench_wood():
    lean = 9
    leg = [box("board", [0, .235, 0], [.075, .455, .33], WOOD),
           grp("waist", [cyl("scoop", [0, .235, .285], .165, .3, WOOD_D, axis="x")], mode="sub", mirror="z"),
           cyl("notch", [0, -.015, 0], .095, .3, WOOD_D, axis="x", mode="sub"),
           box("mortise", [0, .19, 0], [.2, .085, .058], WOOD_D, mode="sub"),
           box("shoulder", [0, .435, 0], [.095, .05, .30], WOOD_L, round=.15)]
    wood = [box("top", [0, .48, 0], [1.42, .072, .38], WOOD_L, round=.1),
            box("grain_joint", [0, .52, .025], [1.6, .02, .009], WOOD_D, mode="seam", blend=.007),
            grp("Legs", [grp("leg", leg, at=[.545, 0, 0], rotate=[0, 0, lean])], mirror="x"),
            box("stretcher", [0, .19, 0], [1.29, .08, .052], WOOD),
            # the tenon comes through each leg and a tapered wedge locks it
            grp("wedges", [box("wedge", [.615, .205, 0], [.028, .15, .030], WOOD_D, rotate=[0, 0, 5], round=.1)], mirror="x"),
            grp("pegs", [cyl("peg", [.505, .515, .09], .019, .016, WOOD_D, round=.2)], mirror="xz")]
    asset("roman/props/furniture/bench_wood",
          "Plank bench. Mass: thick seat board and two splayed board legs. Cut: waisted sides, arched foot notch, stretcher mortise. Mirror: x. "
          "Joints: stretcher tenoned through the legs and wedged, seat pegged down into the leg tops.",
          "bench", [("Wood", wood, .75)], {"Wood": "oak"}, aka=["seat", "wooden seat", "form"], style=["rustic"], setting=["home", "tavern", "workshop"])


def table_mensa():
    top = [lathe("top", [0, .735, 0], [[0, -.035], [.45, -.034], [.485, -.022], [.50, 0], [.497, .02], [.48, .032], [0, .033]], MARBLE),
           hoop("edge_line", [0, .735, 0], .502, .022, .009, MARBLE_D, mode="sub"), hoop("top_line", [0, .767, 0], .43, .012, .012, MARBLE_D, mode="sub")]
    post = [lathe("post", [0, .45, 0], [[.062, -.25], [.052, -.20], [.038, -.15], [.075, -.08], [.082, -.03], [.062, .04], [.036, .12], [.04, .18], [.052, .215]], RED),
            cyl("collar_low", [0, .212, 0], .074, .03, RED, round=.3), cyl("knuckle", [0, .165, 0], .066, .10, RED, round=.2),
            cyl("neck_ring", [0, .60, 0], .058, .022, RED, round=.5), cyl("collar_top", [0, .665, 0], .075, .028, RED, round=.2),
            cyl("plate", [0, .692, 0], .16, .03, RED, round=.1), lathe("drop", [0, .095, 0], [[0, -.03], [.028, -.012], [.04, .02], [.035, .045]], RED)]
    feet = []
    for i in range(3):
        leg = [arc("knee", [.03, .19], [.22, .125], .045, .06, .058, RED), arc("shin", [.21, .133], [.37, .045], -.028, .048, .05, RED),
               ball("paw", [.385, .038, 0], [.11, .076, .085], RED), box("toe", [.44, .03, .017], [.05, .06, .008], WOOD_D, mode="sub"),
               box("toe2", [.44, .03, -.017], [.05, .06, .008], WOOD_D, mode="sub"), box("floor", [.3, -.1, 0], [.5, .2, .3], RED, mode="sub")]
        feet.append(grp(f"foot{i}", leg, rotate=[0, 120*i-90, 0]))
    asset("roman/props/furniture/table_mensa",
          "Round table on one leg. Mass: moulded marble disc, lathe-turned baluster, three curved feet 120 degrees apart. Cut: moulding lines, toe grooves, flat soles. "
          "Joints: the post ends in a round bearing plate under the top and a knuckle block the feet are housed in.",
          "table", [("Marble", top, .25), ("Wood", post+feet, .45)], {"Marble": ("marble", {"finish": ["polished"]}), "Wood": ("wood", {"finish": ["polished"]})},
          aka=["round table", "side table", "pedestal table", "mensa"], style=["classical"], setting=["home", "palace"])


def table_trestle():
    X, Z = .66, .30
    wood = [box("top", [0, .76, 0], [1.56, .08, .82], WOOD_L, round=.06),
            grp("boards", [box("j", [0, .80, 0], [1.7, .03, .009], WOOD_D)], repeat=lin(1, 1, 2, 0, 0, .27), mode="seam", blend=.008),
            grp("legs", [box("leg", [X, .37, Z], [.10, .74, .10], WOOD, round=.08), box("chamfer_line", [X, .60, Z], [.13, .012, .13], WOOD_D, mode="seam", blend=.006)], mirror="xz"),
            grp("apron_long", [box("rail", [0, .675, Z], [2*X, .09, .045], WOOD)], mirror="z"),
            grp("apron_end", [box("rail", [X, .675, 0], [.045, .09, 2*Z], WOOD)], mirror="x"),
            # H stretcher: an end rail into each pair of legs, one long rail tenoned through both
            grp("h_end", [box("rail", [X, .15, 0], [.06, .075, 2*Z], WOOD)], mirror="x"),
            box("h_mid", [0, .15, 0], [2*X+.13, .065, .065], WOOD),
            grp("tusk", [box("key", [X+.052, .155, 0], [.022, .14, .024], WOOD_D, rotate=[0, 0, 4])], mirror="x"),
            grp("pegs", [cyl("peg_front", [X, .675, Z+.052], .016, .016, WOOD_D, axis="z", round=.2), cyl("peg_side", [X+.052, .675, Z], .016, .016, WOOD_D, axis="x", round=.2),
                         cyl("peg_low", [X+.052, .15, Z], .016, .016, WOOD_D, axis="x", round=.2), cyl("peg_top", [X, .802, Z], .018, .012, WOOD_D, round=.2)], mirror="xz")]
    asset("roman/props/furniture/table_trestle",
          "Oak work table. Mass: plank top, four square legs. Cut: board joints. Mirror: xz. Joints: aprons and end stretchers tenoned into the legs and pegged, "
          "the long stretcher through the end rails and keyed.",
          "table", [("Wood", wood, .75)], {"Wood": "oak"}, aka=["work table", "workbench", "kitchen table", "dining table"], style=["rustic"], setting=["workshop", "kitchen", "home"])


def chest_arca():
    W, D = .92, .50
    wood = [box("body", [0, .30, 0], [W, .42, D], WOOD, round=.03),
            grp("boards", [box("j", [0, .30, 0], [1.2, .009, .8], WOOD_D)], repeat=lin(1, 2, 1, 0, .14, 0), mode="seam", blend=.008),
            grp("feet", [box("foot", [W/2-.06, .06, D/2-.06], [.13, .12, .13], WOOD_D, round=.25)], mirror="xz")]
    bronze = [grp("straps", [box("strap", [.31, .30, 0], [.062, .425, D+.026], BRONZE), box("corner", [W/2-.022, .30, D/2-.022], [.07, .43, .07], BRONZE, mirror="z")], mirror="x"),
              box("base_band", [0, .12, 0], [W+.03, .055, D+.03], BRONZE, round=.1), box("top_band", [0, .48, 0], [W+.03, .055, D+.03], BRONZE, round=.1),
              grp("studs_front", [ball("stud", [0, 0, 0], [.038, .038, .028], BRONZE_L)], at=[0, .12, D/2+.016], repeat=lin(9, 1, 1, .108)),
              grp("studs_front_top", [ball("stud", [0, 0, 0], [.038, .038, .028], BRONZE_L)], at=[0, .48, D/2+.016], repeat=lin(9, 1, 1, .108)),
              grp("studs_strap", [ball("stud", [0, 0, 0], [.032, .032, .024], BRONZE_L)], at=[.31, .30, D/2+.014], repeat=lin(1, 3, 1, 0, .095, 0), mirror="x"),
              box("lock_plate", [0, .36, D/2+.008], [.19, .19, .02], BRONZE_L, round=.08),
              cyl("lock_boss", [0, .34, D/2+.02], .045, .016, BRONZE, axis="z", round=.2),
              box("keyhole", [0, .325, D/2+.035], [.014, .045, .03], "#2b2b2b", mode="sub"), cyl("keyhole_top", [0, .348, D/2+.035], .014, .03, "#2b2b2b", axis="z", mode="sub"),
              grp("plate_nails", [ball("n", [.07, .36, D/2+.018], [.026, .07*.37, .018], BRONZE), ball("n2", [.07, .43, D/2+.018], .024, BRONZE), ball("n3", [.07, .29, D/2+.018], .024, BRONZE)], mirror="x"),
              grp("handles", [cyl("boss", [W/2+.012, .38, 0], .042, .03, BRONZE_L, axis="x", round=.2), hoop("ring", [W/2+.03, .315, 0], .062, .02, .02, BRONZE, "x")], mirror="x"),
              grp("knuckles", [cyl("k", [.31, .505, -D/2-.018], .02, .09, BRONZE, axis="x")], mirror="x")]
    lw = [box("lid", [0, .545, 0], [W+.04, .08, D+.04], WOOD_L, round=.12), box("raised", [0, .59, 0], [W-.08, .045, D-.08], WOOD_L, round=.3),
          box("grain", [0, .61, 0], [1.2, .03, .009], WOOD_D, mode="seam", blend=.007)]
    lb = [grp("straps", [box("over", [.31, .558, 0], [.062, .09, D+.062], BRONZE), box("top", [.31, .598, 0], [.062, .045, D-.06], BRONZE),
                         box("corner", [W/2-.005, .545, D/2-.005], [.08, .092, .08], BRONZE, mirror="z")], mirror="x"),
          box("hasp", [0, .515, D/2+.032], [.055, .12, .018], BRONZE, round=.2), box("hasp_knuckle", [0, .572, D/2+.022], [.085, .03, .03], BRONZE, round=.4),
          ball("hasp_stud", [0, .465, D/2+.043], .032, BRONZE_L),
          grp("studs_top", [ball("s", [.31, .622, 0], [.036, .026, .036], BRONZE_L)], repeat=lin(1, 1, 3, 0, 0, .15), mirror="x")]
    asset("roman/props/furniture/chest_arca",
          "Roman strongbox. Mass: plank box on block feet with a stepped lid. Cut: board joints, keyhole. Mirror: straps and corners in x. "
          "Joints: bronze straps, corner plates and studded bands; lid hinged on the back edge with its hasp over the lock plate.",
          "chest", [("Wood", wood, .7), ("Bronze", bronze, .4, 1), ("Wood_lid", lw, .7), ("Bronze_lid", lb, .4, 1)],
          {"Wood": ("oak", {"hollow": True}), "Bronze": ("bronze", {"hollow": True}), "Wood_lid": "oak", "Bronze_lid": ("bronze", {"hollow": True})},
          aka=["strongbox", "arca", "treasure chest", "money chest"], style=["classical"], setting=["home", "palace", "dungeon"],
          parts={"lid": {"layers": ["Wood_lid", "Bronze_lid"], "joint": "hinge", "pivot": [0, .505, -.27], "axis": [1, 0, 0]}})


# ------------------------------------------------------------------ market
def stall_market():
    X, Z = .98, .36
    wood = [box("counter", [0, .86, .02], [2.26, .075, .92], WOOD_L, round=.06),
            grp("boards", [box("j", [0, .90, 0], [2.5, .03, .01], WOOD_D)], repeat=lin(1, 1, 3, 0, 0, .23), mode="seam", blend=.009),
            grp("apron", [box("rail", [0, .785, Z], [2*X, .08, .05], WOOD)], mirror="z"),
            grp("apron_end", [box("rail", [X, .785, 0], [.05, .08, 2*Z], WOOD)], mirror="x"),
            grp("back_posts", [box("post", [X, 1.16, -Z], [.095, 2.32, .095], WOOD, round=.12)], mirror="x"),
            grp("front_posts", [box("post", [X, 1.01, Z], [.095, 2.02, .095], WOOD, round=.12)], mirror="x"),
            grp("low", [box("end", [X, .20, 0], [.055, .065, 2*Z], WOOD), box("brace", [X, .50, 0], [.045, .055, .92], WOOD_D, rotate=[38, 0, 0])], mirror="x"),
            box("low_long", [0, .20, -Z], [2*X, .065, .055], WOOD),
            grp("knee", [box("knee", [X-.17, .62, Z], [.055, .46, .045], WOOD_D, rotate=[0, 0, 45]), box("knee_b", [X-.17, .62, -Z], [.055, .46, .045], WOOD_D, rotate=[0, 0, 45])], mirror="x"),
            cyl("pole_back", [0, 2.24, -Z-.055], .036, 2.34, WOOD_L, axis="x"), cyl("pole_front", [0, 1.95, Z+.055], .036, 2.34, WOOD_L, axis="x"),
            grp("side_poles", [{"name": "side", "brush": "cylinder", "from": [X, 2.235, -Z-.08], "to": [X, 1.945, Z+.08], "radius": .032, "color": WOOD_L, "blend": 0}], mirror="x"),
            grp("pegs", [cyl("peg", [X, .785, Z+.052], .018, .02, WOOD_D, axis="z"), cyl("peg2", [X+.052, .20, Z], .018, .02, WOOD_D, axis="x")], mirror="x")]
    rope = [grp("lash_b", [hoop("l", [0, 0, 0], .05, .022, .07, ROPE, "x")], at=[X, 2.24, -Z-.055], mirror="x"),
            grp("lash_f", [hoop("l", [0, 0, 0], .05, .022, .07, ROPE, "x")], at=[X, 1.95, Z+.055], mirror="x")]
    # awning: one slope from the back pole over the front pole, striped, with a hanging scalloped edge
    a = math.degrees(math.atan2(.29, .83)); ln = math.hypot(.29, .83)+.14
    zm, ym = .01, 2.14
    w = 2.28/9
    stripes = []
    for i in range(9):
        x = -1.14+w*(i+.5); c = CRIM if i % 2 == 0 else CREAM
        sag = .012 if i % 2 else 0
        stripes += [box(f"s{i}", [x, ym-sag, zm], [w+.004, .03, ln], c, rotate=[a, 0, 0]),
                    grp(f"flap{i}", [box("f", [0, -.05, 0], [w-.008, .11, .022], c), cyl("tip", [0, -.10, 0], w/2-.004, .022, c, axis="z")], at=[x, 1.972-sag, Z+.165])]
    asset("roman/props/market/stall_market",
          "Market stall. Mass: plank counter and four posts. Cut: board joints. Mirror: posts, braces and rails in x. Joints: aprons and rails pegged into the posts, "
          "poles lashed to the post heads. Added: striped awning with scalloped front edge.",
          "stall", [("Wood", wood, .75), ("Rope", rope, .9), ("Cloth", stripes, .9)], {"Wood": "lumber", "Rope": "rope", "Cloth": "linen"},
          aka=["market stall", "vendor stand", "booth", "shop counter"], style=["rustic"], setting=["market", "street", "town"])


def balance_scales():
    stand = [lathe("base", [0, .025, -.09], [[.115, -.025], [.115, 0], [.085, .008], [.05, .012], [.028, .025]], WOOD_D),
             box("post", [0, .25, -.11], [.03, .45, .03], WOOD, round=.15), box("arm", [0, .46, -.055], [.03, .03, .14], WOOD, round=.15),
             box("knee", [0, .42, -.075], [.022, .09, .022], WOOD_D, rotate=[45, 0, 0]), ball("knob", [0, .485, -.11], .04, WOOD_D)]
    br = [hoop("ring", [0, .428, 0], .024, .009, .012, BRASS, "z"), hoop("eye", [0, .45, 0], .020, .008, .012, BRASS, "x"),
          grp("cheeks", [box("cheek", [.012, .375, 0], [.008, .085, .018], BRASS)], mirror="x"), box("yoke", [0, .408, 0], [.034, .016, .02], BRASS),
          box("pointer", [0, .378, 0], [.008, .07, .009], IRON), box("beam", [0, .342, 0], [.32, .018, .016], BRASS, round=.2),
          box("beam_mid", [0, .342, 0], [.09, .028, .02], BRASS, round=.4), cyl("fulcrum", [0, .344, 0], .012, .04, BRASS, axis="z"),
          grp("end_rings", [hoop("r", [.17, .338, 0], .017, .008, .012, BRASS, "z")], mirror="x")]
    drop_y = .326
    half = []
    for sx in (-1, 1):
        x = sx*.17; spread = .062; drop = .19; th = math.degrees(math.atan2(spread, drop)); ln = math.hypot(spread, drop)
        chs = []
        for j, rot in enumerate(([0, 0, th], [0, 0, -th], [th, 0, 0])):
            ch, real = chain(f"c{sx}{j}", [0, 0, 0], ln, link=.036, c=BRASS)
            chs.append(grp(f"chain{sx}{j}", [ch], at=[x, drop_y, 0], rotate=rot))
        y = drop_y-real*math.cos(math.radians(th))  # rim height
        r = real*math.sin(math.radians(th))+.006
        if sx < 0:
            iron = [grp("weight", [lathe("w", [0, 0, 0], [[.02, 0], [.022, .022], [.012, .03], [.008, .038], [.012, .046]], IRON)], at=[x, y-.028, 0])]
        half += chs + [grp(f"pan{sx}", [ball("out", [0, 0, 0], [2*r, .075, 2*r], BRASS), ball("in", [0, .004, 0], [2*r-.016, .058, 2*r-.016], BRONZE, mode="sub"),
                                        box("lop", [0, .1, 0], [.3, .2, .3], BRASS, mode="sub")], at=[x, y+.004, 0]),
                      hoop(f"lip{sx}", [x, y+.002, 0], r-.003, .01, .01, BRASS)]
    asset("roman/props/market/balance_scales",
          "Equal-arm balance on a small stand. Mass: turned base, post and arm; brass beam. Cut: hollow pans. Repeats: chain links. Mirror: pans and end rings in x. "
          "Joints: ring over the stand arm, cheeks and pin carry the beam, three chains to each pan.",
          "scales", [("Wood", stand, .6), ("Brass", br+half, .3, 1), ("Iron", iron, .5, 1)], {"Wood": "lumber", "Brass": "brass", "Iron": "iron"}, mount="surface",
          aka=["balance", "weighing scale", "merchant scales"], style=["classical"], setting=["market", "shop"])


# ------------------------------------------------------------------ transport
def cart_two_wheel():
    R, ax, X = .56, .56, .66
    lw, li, lh = wheel([-X, ax, 0], R, .085, 10, hubc=IRON)
    rw, ri, rh = wheel([X, ax, 0], R, .085, 10, hubc=IRON)
    a = 16.9
    z0, z1 = -.78, .66
    zc, ln = (z0+z1)/2, z1-z0
    side = [box("side", [.47, .31, zc], [.05, .42, ln], WOOD), grp("lines", [box("j", [.47, .31, zc], [.2, .009, 2], WOOD_D)], repeat=lin(1, 2, 1, 0, .14, 0), mode="seam", blend=.008),
            box("stake_f", [.51, .36, z1-.06], [.065, .60, .075], WOOD_D, round=.15), box("stake_m", [.51, .36, zc], [.065, .60, .075], WOOD_D, round=.15),
            box("stake_b", [.51, .36, z0+.06], [.065, .60, .075], WOOD_D, round=.15), box("top_rail", [.47, .53, zc], [.075, .05, ln+.02], WOOD_L, round=.2)]
    body = [box("floor", [0, .10, zc], [.98, .07, ln], WOOD), grp("floor_lines", [box("j", [0, .135, zc], [.009, .03, 2], WOOD_D)], repeat=lin(5, 1, 1, .165), mode="seam", blend=.008),
            grp("sides", side, mirror="x"),
            box("front", [0, .31, z1-.025], [.94, .42, .05], WOOD), box("back", [0, .31, z0+.025], [.94, .42, .05], WOOD),
            grp("end_lines", [box("j", [0, .31, z0], [2, .009, .1], WOOD_D), box("j2", [0, .31, z1], [2, .009, .1], WOOD_D)], repeat=lin(1, 2, 1, 0, .14, 0), mode="seam", blend=.008),
            box("axle_bed", [0, .045, 0], [.90, .09, .14], WOOD_D),
            grp("shafts", [box("shaft", [.34, .07, .80], [.075, .07, 2.40], WOOD_L, round=.15), box("tip_peg", [.34, .11, 1.88], [.03, .09, .03], WOOD_D)], mirror="x"),
            box("bar", [0, .07, 1.05], [.70, .055, .055], WOOD_D)]
    iron = [grp("straps", [box("s", [.548, .31, zc], [.016, .40, .055], IRON), box("s2", [.548, .31, z0+.06], [.016, .40, .055], IRON), box("s3", [.548, .31, z1-.06], [.016, .40, .055], IRON),
                           ball("n", [.556, .42, zc], .034, IRON_L), ball("n2", [.556, .42, z0+.06], .034, IRON_L), ball("n3", [.556, .42, z1-.06], .034, IRON_L),
                           hoop("tipband", [.34, .07, 1.95], .045, .018, .05, IRON, "z")], mirror="x")]
    tilt = lambda n, s: grp(n, [grp("tipped", s, at=[0, ax, 0], rotate=[a, 0, 0])])
    axle = [tilt("Body", body), cyl("axle", [0, ax, 0], .05, 1.52, WOOD_D, axis="x")]
    iron = [tilt("Fittings", iron), grp("linch", [box("pin", [X+.17, ax, 0], [.025, .13, .025], IRON)], mirror="x")]
    asset("roman/props/transport/cart_two_wheel",
          "Two-wheeled cart resting tipped on its shafts. Mass: plank box on an axle bed, two long shafts. Cut: board joints. Mirror: sides, shafts and fittings in x. "
          "Joints: stakes outside the planks with iron straps and nails, wheels on the axle held by linch pins.",
          "cart", [("Wood", axle, .75), ("Iron", iron, .5, 1), ("Wood_wheel_left", [lw], .75), ("Iron_wheel_left", [li, lh], .5, 1),
                   ("Wood_wheel_right", [rw], .75), ("Iron_wheel_right", [ri, rh], .5, 1)],
          {"Wood": "oak", "Iron": "iron", "Wood_wheel_left": "oak", "Iron_wheel_left": "iron", "Wood_wheel_right": "oak", "Iron_wheel_right": "iron"},
          aka=["ox cart", "wagon", "farm cart", "plaustrum"], style=["rustic"], setting=["road", "farm", "market"],
          parts={"wheel_left": spin(["Wood_wheel_left", "Iron_wheel_left"], [-X, ax, 0], [1, 0, 0]), "wheel_right": spin(["Wood_wheel_right", "Iron_wheel_right"], [X, ax, 0], [1, 0, 0])})


def handcart():
    R, ax, X, wz = .34, .34, .47, -.12
    lw, li, lh = wheel([-X, ax, wz], R, .065, 8, spoke=.095, hubc=IRON)
    rw, ri, rh = wheel([X, ax, wz], R, .065, 8, spoke=.095, hubc=IRON)
    z0, z1 = -.50, .42; zc, ln = (z0+z1)/2, z1-z0
    side = [box("side", [.30, .61, zc], [.04, .26, ln], WOOD, rotate=[0, 0, -7]), grp("lines", [box("j", [.3, .61, zc], [.2, .009, 2], WOOD_D)], mode="seam", blend=.008),
            box("stake_f", [.33, .62, z1-.06], [.045, .34, .06], WOOD_D, rotate=[0, 0, -7], round=.15), box("stake_b", [.33, .62, z0+.06], [.045, .34, .06], WOOD_D, rotate=[0, 0, -7], round=.15)]
    wood = [box("floor", [0, .47, zc], [.60, .055, ln], WOOD), grp("floor_lines", [box("j", [0, .50, zc], [.008, .03, 2], WOOD_D)], repeat=lin(3, 1, 1, .15), mode="seam", blend=.007),
            grp("sides", side, mirror="x"),
            box("front", [0, .60, z1-.02], [.60, .24, .04], WOOD), box("back", [0, .60, z0+.02], [.60, .24, .04], WOOD),
            grp("end_lines", [box("j", [0, .60, z0], [2, .009, .09], WOOD_D), box("j2", [0, .60, z1], [2, .009, .09], WOOD_D)], mode="seam", blend=.008),
            cyl("axle", [0, ax, wz], .032, 1.10, WOOD_D, axis="x"),
            grp("axle_blocks", [box("blk", [.24, .40, wz], [.07, .12, .11], WOOD_D)], mirror="x"),
            grp("frame", [box("beam", [.24, .455, .09], [.055, .065, 1.34], WOOD_L, round=.2)], mirror="x"),
            grp("grips", [grp("g", [arc("grip", [0, .455], [.34, .545], -.04, .052, .046, WOOD_L), ball("end", [.34, .545, 0], [.075, .07, .065], WOOD_L)], at=[.24, 0, .72], rotate=[0, -90, 0])], mirror="x"),
            grp("legs", [box("leg", [.25, .235, .34], [.065, .47, .07], WOOD, round=.15), box("brace", [.25, .28, .25], [.04, .30, .045], WOOD_D, rotate=[40, 0, 0])], mirror="x"),
            box("leg_bar", [0, .14, .34], [.50, .045, .045], WOOD_D),
            grp("pegs", [cyl("peg", [.28, .455, .34], .016, .03, WOOD_D, axis="x")], mirror="x")]
    iron = [grp("straps", [box("s", [.355, .61, z1-.06], [.014, .26, .04], IRON, rotate=[0, 0, -7]), box("s2", [.355, .61, z0+.06], [.014, .26, .04], IRON, rotate=[0, 0, -7]),
                           ball("n", [.375, .68, z1-.06], .03, IRON_L), ball("n2", [.375, .68, z0+.06], .03, IRON_L), box("linch", [X+.11, ax, wz], [.022, .10, .022], IRON)], mirror="x")]
    asset("roman/props/transport/handcart",
          "Handcart. Mass: small flared plank box on two bearers that run out as handles. Cut: board joints. Mirror: x. "
          "Joints: axle in blocks under the bearers, two pegged and braced legs, curved hand grips scarfed on the bearers.",
          "handcart", [("Wood", wood, .75), ("Iron", iron, .5, 1), ("Wood_wheel_left", [lw], .75), ("Iron_wheel_left", [li, lh], .5, 1),
                       ("Wood_wheel_right", [rw], .75), ("Iron_wheel_right", [ri, rh], .5, 1)],
          {"Wood": "oak", "Iron": "iron", "Wood_wheel_left": "oak", "Iron_wheel_left": "iron", "Wood_wheel_right": "oak", "Iron_wheel_right": "iron"},
          aka=["pushcart", "barrow", "vendor cart", "hand cart"], style=["rustic"], setting=["market", "street", "farm"],
          parts={"wheel_left": spin(["Wood_wheel_left", "Iron_wheel_left"], [-X, ax, wz], [1, 0, 0]), "wheel_right": spin(["Wood_wheel_right", "Iron_wheel_right"], [X, ax, wz], [1, 0, 0])})


def cart_wheel():
    R = .56
    w, i, h = wheel([0, R, 0], R, .095, 10, spoke=.082, turn=False)
    asset("roman/props/transport/cart_wheel",
          "Cart wheel. Mass: rim ring and barrel nave. Repeats: ten turned spokes, felloe joints, tyre nails. Cut: axle bore. Mirror: hub bands front and back. "
          "Joints: five felloes, spokes tenoned into nave and rim, iron tyre nailed on.",
          "wheel", [("Wood", [w], .75), ("Iron", [i], .5, 1), ("Bronze", [h], .35, 1)], {"Wood": "oak", "Iron": "iron", "Bronze": "bronze"},
          aka=["cart wheel", "wagon wheel", "spoked wheel"], setting=["road", "farm", "workshop"],
          parts={"wheel": spin(["Wood", "Iron", "Bronze"], [0, R, 0], [0, 0, 1])})


def chariot_wheel():
    R = .41
    w, i, h = wheel([0, R, 0], R, .05, 6, spoke=.07, hub=.19, rim=.10, turn=False)
    cap = grp("Cap", [hoop("collar", [0, 0, .09], .05, .03, .03, BRONZE, "z"), lathe("cap", [0, 0, .12], [[.058, -.022], [.052, 0], [.034, .018], [.014, .03], [.018, .042], [0, .052]], BRONZE_L, axis="z"),
                      box("pin", [0, 0, .108], [.15, .02, .018], BRONZE),
                      grp("ferrules", [hoop("f", [0, 0, 0], .034, .016, .03, BRONZE, "y")], repeat=rad(6, .095, "z"))], at=[0, R, 0])
    asset("roman/props/transport/chariot_wheel",
          "Light chariot wheel. Mass: thin bent rim and slender nave. Repeats: six slim spokes with bronze ferrules. Cut: axle bore. "
          "Joints: felloe joints, thin iron tyre, decorated bronze hub cap with its linch pin.",
          "wheel", [("Wood", [w], .6), ("Iron", [i], .45, 1), ("Bronze", [h, cap], .3, 1)], {"Wood": "wood", "Iron": "iron", "Bronze": "bronze"},
          aka=["chariot wheel", "spoked wheel", "racing wheel"], style=["classical"], setting=["arena", "road"],
          parts={"wheel": spin(["Wood", "Iron", "Bronze"], [0, R, 0], [0, 0, 1])})


# ------------------------------------------------------------------ farm, tools
def yoke_ox():
    Y = .50
    beam = [box("middle", [0, Y+.075, 0], [.34, .13, .12], WOOD, round=.2),
            grp("half", [arc("neck", [.13, Y+.06], [.56, Y+.06], -.085, .11, .11, WOOD), box("end", [.615, Y+.055, 0], [.15, .105, .11], WOOD, round=.25),
                         box("end_notch", [.645, Y+.125, 0], [.04, .06, .2], WOOD_D, mode="sub"),
                         grp("pegs", [cyl("peg", [.23, Y+.19, 0], .027, .11, WOOD_D, round=.2), cyl("peg2", [.52, Y+.165, 0], .027, .11, WOOD_D, round=.2)])], mirror="x")]
    c, r = .375, .145
    rope = [grp("bow", [grp("legs", [cyl("l", [c-r, (Y+.165)/2+.04, 0], .026, Y+.14-.17, ROPE), cyl("l2", [c+r, (Y+.165)/2+.04, 0], .026, Y+.14-.17, ROPE)]),
                        grp("bend", [cyl("o", [c, .171, 0], r+.026, .052, ROPE, axis="z", round=.6), cyl("i", [c, .171, 0], r-.026, .2, ROPE, axis="z", mode="sub"),
                                     box("cut", [c, .371, 0], [.6, .4, .2], ROPE, mode="sub")]),
                        grp("whip", [hoop("h", [c-r, .30, 0], .028, .014, .05, "#8a6c40"), hoop("h2", [c+r, .30, 0], .028, .014, .05, "#8a6c40")]),
                        grp("lash", [hoop("a", [c-r+.005, Y+.10, 0], .078, .022, .024, ROPE, "x"), hoop("b", [c-r+.033, Y+.10, 0], .078, .022, .024, ROPE, "x"),
                                     hoop("d", [c+r-.02, Y+.085, 0], .072, .022, .024, ROPE, "x")])], mirror="x")]
    iron = [box("band", [0, Y+.075, 0], [.15, .15, .14], IRON, round=.12), grp("nails", [ball("n", [.045, Y+.11, .07], .026, IRON_L), ball("n2", [.045, Y+.04, .07], .026, IRON_L)], mirror="xz"),
            box("staple", [0, Y-.01, 0], [.035, .05, .05], IRON), hoop("ring", [0, Y-.085, 0], .068, .024, .024, IRON, "z")]
    asset("roman/props/farm/yoke_ox",
          "Ox yoke standing on its bows. Mass: carved beam with two neck hollows. Cut: end notches. Mirror: x. "
          "Joints: rope bows pass up through the beam and are held by pegs and lashings, iron band and draught ring at the middle.",
          "yoke", [("Wood", beam, .75), ("Rope", rope, .95), ("Iron", iron, .5, 1)], {"Wood": "oak", "Rope": "rope", "Iron": "iron"},
          aka=["ox yoke", "cattle yoke", "harness beam"], style=["rustic"], setting=["farm", "road"])


def sickle():
    wood = [lathe("grip", [0, .085, 0], [[.02, -.085], [.031, -.07], [.022, -.052], [.019, -.01], [.023, .04], [.025, .07], [.022, .085]], WOOD),
            hoop("g1", [0, .05, 0], .027, .008, .006, WOOD_D, mode="sub")]
    c = [-.105, .315]
    iron = [cyl("ferrule", [0, .178, 0], .026, .035, IRON_L, round=.2), cyl("ferrule_ring", [0, .162, 0], .029, .01, IRON),
            {"name": "tang", "brush": "cylinder", "from": [0, .18, 0], "to": [-.007, .228, 0], "radius": .012, "color": IRON, "blend": 0},
            horn("blade_low", [c[0], c[1], 0], .146, .036, .052, -48, 62, .014, IRON),
            horn("blade_high", [c[0], c[1], 0], .146, .052, .006, 58, 208, .014, IRON)]
    asset("roman/props/tools/sickle",
          "Reaping sickle. Mass: turned grip and a flat crescent blade (two tapering arcs). Joints: tang into the grip through a ferrule. Not mirrored: a sickle is one-handed.",
          "sickle", [("Wood", wood, .6), ("Iron", iron, .45, 1)], {"Wood": "wood", "Iron": "iron"}, mount="held",
          aka=["reaping hook", "scythe", "harvest blade"], setting=["farm"])


def dolabra():
    wood = [lathe("haft", [0, .38, 0], [[.028, -.38], [.033, -.35], [.022, -.30], [.021, .08], [.024, .26], [.027, .39]], WOOD),
            grp("grip_lines", [hoop("r", [0, 0, 0], .027, .007, .007, WOOD_D)], at=[0, .14, 0], repeat=lin(1, 3, 1, 0, .045, 0), mode="seam", blend=.005),
            cyl("wedge_top", [0, .782, 0], .024, .03, WOOD_L, round=.2)]
    Y = .72
    iron = [box("eye", [0, Y, 0], [.082, .10, .064], IRON, round=.25), hoop("collar", [0, Y-.075, 0], .032, .018, .05, IRON),
            grp("axe", [box("plate", [.135, Y, 0], [.20, .19, .022], IRON),
                        cyl("top_scoop", [.075, Y+.205, 0], .175, .1, IRON, axis="z", mode="sub"), cyl("low_scoop", [.075, Y-.205, 0], .175, .1, IRON, axis="z", mode="sub"),
                        cyl("edge_arc", [.02, Y, 0], .205, .1, IRON_L, axis="z", mode="intersect")]),
            horn("pick", [-.01, Y-.27, 0], .295, .065, .006, 90, 142, .034, IRON),
            grp("rivets", [ball("r", [0, Y, .032], .026, IRON_L)], mirror="z")]
    asset("roman/props/tools/dolabra",
          "Legionary pick axe. Mass: turned haft through an iron eye; flared axe blade one side, curved tapering pick the other. Cut: blade scoops, grip bands. "
          "Joints: eye collar and a wedge in the haft top.",
          "pickaxe", [("Wood", wood, .65), ("Iron", iron, .45, 1)], {"Wood": "wood", "Iron": "iron"}, mount="held",
          aka=["dolabra", "pick axe", "mattock", "axe"], style=["military"], setting=["camp", "workshop"])


def spade_iron():
    point = lambda n, r, c: grp(n, [cyl("a", [-.09, .98, 0], r, .2, c, axis="z"), cyl("b", [.09, .98, 0], r, .2, c, axis="z", mode="intersect")], mode="intersect")
    wood = [cyl("grip", [0, .024, 0], .024, .15, WOOD, axis="x", round=.5), lathe("neck", [0, .075, 0], [[.028, -.045], [.022, 0], [.021, .045]], WOOD),
            lathe("shaft", [0, .46, 0], [[.021, -.37], [.022, 0], [.026, .34], [.028, .40]], WOOD),
            grp("blade", [box("plate", [0, 1.02, 0], [.26, .40, .036], WOOD_L), point("outline", .21, WOOD_L),
                          grp("shoulders", [cyl("c", [.14, .81, 0], .10, .1, WOOD_D, axis="z")], mode="sub", mirror="x")]),
            box("rib", [0, .90, 0], [.06, .18, .05], WOOD_L, round=.6)]
    iron = [grp("shoe", [box("o", [0, 1.075, 0], [.27, .29, .048], IRON), point("outline", .213, IRON),
                         grp("window", [box("w", [0, 1.0, 0], [.3, .36, .2], IRON), point("inner", .168, IRON)], mode="sub")]),
            grp("nails", [ball("n", [.098, .965, .022], .024, IRON_L), ball("n2", [.092, 1.05, .022], .024, IRON_L)], mirror="xz")]
    asset("roman/props/tools/spade_iron",
          "Roman spade (pala): wooden blade shod with a U-shaped iron edge. Mass: T grip, shaft and blade of one piece of wood. Cut: rounded shoulders, shoe window. "
          "Mirror: x. Joints: iron shoe wraps the blade edge and is nailed on.",
          "spade", [("Wood", wood, .65), ("Iron", iron, .45, 1)], {"Wood": "wood", "Iron": "iron"}, mount="held",
          aka=["shovel", "digging tool", "pala"], setting=["farm", "camp", "workshop"])


# ------------------------------------------------------------------ harbour, town
def fish_trap():
    pts = [(-.46, .055), (-.38, .12), (-.24, .19), (-.06, .228), (.12, .215), (.28, .172), (.42, .135)]
    def r(y):
        for (a, ra), (b, rb) in zip(pts, pts[1:]):
            if a <= y <= b: return ra+(rb-ra)*(y-a)/(b-a)
        return pts[-1][1]
    prof = lambda d: [[max(.012, q-d), y] for y, q in pts]
    slot = lambda i, y, h, wd: box(f"slot{i}", [0, y, 0], [wd, h, .7], WICKER_D, rotate=[0, i*180/11, 0])
    cage = grp("cage", [lathe("shell", [0, 0, 0], prof(0), WICKER), lathe("core", [0, 0, 0], [[max(.01, q-.022), y] for y, q in pts], WICKER_D, mode="sub"),
                        cyl("open", [0, .43, 0], .11, .2, WICKER_D, mode="sub"),
                        grp("slots", [slot(i, .02, .70, .030) for i in range(11)], mode="sub")])
    hoops = [hoop(f"hoop{i}", [0, y, 0], r(y)+.002, .022, .022, WICKER_D, round=.5) for i, y in enumerate((-.32, -.19, -.06, .08, .21, .33))]
    ends = [hoop("mouth_rim", [0, .425, 0], .136, .036, .04, WICKER, round=.6), hoop("mouth_rim2", [0, .38, 0], .148, .022, .022, WICKER_D, round=.5),
            lathe("tail", [0, -.455, 0], [[.02, -.045], [.045, -.025], [.066, .005], [.06, .02]], WICKER_D)]
    funnel = grp("funnel", [lathe("o", [0, .31, 0], [[.062, -.12], [.076, -.04], [.102, .04], [.134, .115]], WICKER),
                            lathe("i", [0, .31, 0], [[.045, -.14], [.058, -.04], [.084, .04], [.118, .14]], WICKER_D, mode="sub"),
                            grp("fslots", [slot(i, .27, .14, .016) for i in range(11)], mode="sub")])
    fr = hoop("throat", [0, .192, 0], .06, .022, .02, WICKER_D, round=.5)
    trap = grp("Trap", [cage, funnel, fr, *hoops, *ends], at=[0, .236, 0], rotate=[0, 0, -90])
    asset("roman/props/harbour/fish_trap",
          "Wicker fish trap lying on its side. Mass: bulging barrel shell. Cut: long slots that leave 22 withies, open mouth. Repeats: hoops. "
          "Added: inward funnel mouth, bound rim, knotted tail.",
          "fish_trap", [("Wicker", [trap], .85)], {"Wicker": "wicker"}, aka=["lobster pot", "creel", "eel trap", "fish basket"], setting=["harbour"])


def puteal():
    Ro = .40
    drum = [lathe("drum", [0, .45, 0], [[Ro, -.37], [Ro-.012, 0], [Ro, .37]], MARBLE),
            cyl("plinth", [0, .045, 0], .50, .09, MARBLE, round=.06), cyl("torus", [0, .112, 0], .462, .055, MARBLE, round=.9),
            cyl("fillet", [0, .15, 0], .425, .04, MARBLE_D), cyl("neck", [0, .775, 0], .425, .03, MARBLE_D),
            cyl("ovolo", [0, .825, 0], .46, .075, MARBLE, round=.6), cyl("rim", [0, .885, 0], .49, .065, MARBLE, round=.08),
            grp("dentils", [box("d", [0, 0, 0], [.036, .032, .05], MARBLE)], at=[0, .805, 0], repeat=rad(28, .425, "y")),
            cyl("bore", [0, .65, 0], .29, 1.0, MARBLE_D, mode="sub"),
            # grooves worn by the bucket ropes
            grp("rope_grooves", [grp(f"g{i}", [cyl("g", [0, .91, .29], .024, .17, "#b3ab9a", round=.5), box("over", [0, .925, .35], [.036, .03, .15], "#b3ab9a", round=.5)],
                                   rotate=[0, a, 0]) for i, a in enumerate((8, 27, 96, 170, 193, 280))], mode="sub")]
    garl = []
    for q in range(4):
        base = 45+90*q
        for k in range(1, 10):
            t = k/10; ang = base+90*t; dip = 4*t*(1-t)
            y = .665-.17*dip; s = .052+.052*dip
            garl.append(grp(f"leaf{q}_{k}", [ball("l", [0, y, Ro-.008], [s*1.35, s, s*.62], MARBLE, rotate=[0, 0, (35 if k % 2 else -35)*(1 if t < .5 else -1)])], rotate=[0, ang, 0]))
        garl.append(grp(f"knot{q}", [cyl("ros", [0, .675, Ro], .05, .045, MARBLE, axis="z", round=.3), ball("eye", [0, .675, Ro+.025], .036, MARBLE_D),
                                     box("ribbon", [.028, .545, Ro-.004], [.028, .22, .024], MARBLE, rotate=[0, 0, 7], mirror="x")], rotate=[0, base, 0]))
    asset("roman/props/town/puteal",
          "Carved marble well head. Mass: hollow drum between a moulded base and a heavy rim. Cut: open shaft, six rope grooves. Repeats: dentils, four swags of a garland. "
          "Added: rosettes with ribbons where the swags are tied.",
          "well_head", [("Marble", drum+garl, .4)], {"Marble": ("marble", {"finish": ["carved"], "condition": ["weathered"]})},
          aka=["well", "puteal", "wellhead", "water well"], style=["classical"], setting=["town", "garden", "street"],
          sockets={"water": {"for": "water", "at": [0, .2, 0], "size": .56}})


def millstone_mola():
    base = [cyl("table", [0, .21, 0], .72, .42, STONE, round=.04), cyl("kerb", [0, .46, 0], .80, .11, STONE_D, round=.15),
            cyl("trough", [0, .54, 0], .69, .10, STONE_D, mode="sub"), cyl("footing", [0, .045, 0], .78, .09, STONE_D, round=.08),
            grp("courses", [box("bed", [0, .25, 0], [2, .016, 2], "#6f695c")], mode="seam", blend=.014),
            grp("heads", [box("j", [0, .17, 0], [.016, .16, .12], "#6f695c")], repeat=rad(10, .72, "y"), mode="seam", blend=.012),
            grp("heads2", [box("j", [0, .34, 0], [.016, .17, .12], "#6f695c")], repeat=rad(9, .72, "y"), mode="seam", blend=.012)]
    meta = [cyl("meta_foot", [0, .55, 0], .47, .15, LAVA, round=.12),
            lathe("meta", [0, .89, 0], [[.43, -.29], [.40, -.12], [.32, .08], [.19, .23], [.05, .31], [0, .32]], LAVA)]
    cat = [lathe("hourglass", [0, 1.28, 0], [[.50, -.46], [.48, -.40], [.37, -.22], [.285, -.07], [.27, 0], [.285, .07], [.37, .22], [.48, .40], [.50, .46]], LAVA),
           hoop("rim_low", [0, .86, 0], .485, .06, .09, LAVA, round=.3), hoop("rim_high", [0, 1.71, 0], .48, .07, .09, LAVA, round=.3),
           # the funnel on top takes the grain, the one below rides on the meta
           lathe("funnel_top", [0, 1.60, 0], [[.02, -.22], [.14, -.10], [.29, .04], [.43, .18]], LAVA_D, mode="sub"),
           lathe("funnel_low", [0, .97, 0], [[.465, -.19], [.41, -.06], [.31, .10], [.18, .23], [.02, .31]], LAVA_D, mode="sub"),
           hoop("waist_band", [0, 1.28, 0], .278, .05, .15, LAVA, round=.25),
           grp("lugs", [box("lug", [.31, 1.28, 0], [.14, .21, .23], LAVA, round=.12), box("socket", [.36, 1.28, 0], [.2, .115, .115], LAVA_D, mode="sub")], mirror="x")]
    wood = [grp("bar", [box("handle", [.61, 1.28, 0], [.64, .105, .105], WOOD_L, round=.15), cyl("grip", [.93, 1.28, 0], .044, .12, WOOD_L, axis="x", round=.3),
                        box("upright", [.62, 1.55, 0], [.09, .70, .085], WOOD, round=.12),
                        box("strut", [.50, 1.77, 0], [.055, .36, .06], WOOD_D, rotate=[0, 0, 45]),
                        cyl("peg", [.62, 1.28, .06], .024, .04, WOOD_D, axis="z"), cyl("peg2", [.62, 1.86, .06], .024, .04, WOOD_D, axis="z")], mirror="x"),
            box("crossbeam", [0, 1.87, 0], [1.44, .10, .11], WOOD, round=.15),
            box("spindle_bar", [0, 1.60, 0], [.86, .07, .09], WOOD_D, round=.15)]
    iron = [cyl("spindle", [0, 1.65, 0], .03, .56, IRON), cyl("cap", [0, 1.935, 0], .055, .04, IRON_L, round=.4), box("plate", [0, 1.87, 0], [.17, .115, .125], IRON, round=.15),
            grp("straps", [box("s", [.62, 1.28, 0], [.05, .125, .125], IRON, round=.15)], mirror="x")]
    asset("roman/props/town/millstone_mola",
          "Pompeian donkey mill. Mass: round masonry table with a flour ledge, lava cone, hollow hourglass stone. Cut: both funnels, beam sockets, flour trough. "
          "Mirror: the wooden frame in x. Joints: handle beams socketed in the waist lugs, uprights and struts to a crossbeam that hangs on an iron spindle.",
          "millstone", [("Stone", base, .9), ("Basalt", meta, .95), ("Basalt_mill", cat, .95), ("Wood_mill", wood, .75), ("Iron_mill", iron, .5, 1)],
          {"Stone": "stone", "Basalt": "basalt", "Basalt_mill": "basalt", "Wood_mill": "oak", "Iron_mill": "iron"},
          aka=["donkey mill", "flour mill", "mola", "quern", "grain mill"], style=["classical"], setting=["town", "shop", "kitchen"],
          parts={"mill": spin(["Basalt_mill", "Wood_mill", "Iron_mill"], [0, 1.28, 0], [0, 1, 0])})


ALL = [sella_curulis, bench_marble, bench_wood, table_mensa, table_trestle, chest_arca, stall_market, balance_scales, cart_two_wheel, cart_wheel,
       handcart, chariot_wheel, yoke_ox, sickle, dolabra, spade_iron, fish_trap, puteal, millstone_mola]

if __name__ == "__main__":
    mine = ROOT / "_scratch/ro_p2/numbers.json"
    nums = json.loads(mine.read_text()) if mine.exists() else {}
    for f in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]:
            continue
        f()
        path, spec = OUT[f.__name__]
        cd = ROOT / path / "candidates"; cd.mkdir(exist_ok=True)
        if f.__name__ not in nums:
            nums[f.__name__] = f"c{max([int(p.stem[1:]) for p in cd.glob('c[0-9]*.json')], default=0)+1:02d}"
        (cd / f"{nums[f.__name__]}.json").write_text(json.dumps(spec, indent=1))
        print(f"{path}:{nums[f.__name__]}")
    mine.write_text(json.dumps(nums))
