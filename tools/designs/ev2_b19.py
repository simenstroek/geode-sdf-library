"""EV2 b19: kitchen things, real size, in metres. Containers are built empty.
Usage: python tools/designs/ev2_b19.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

KIT = ROOT / "everyday/props/kitchen"
r4 = lambda v: [round(float(q), 4) for q in v]


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r4(a), "to": r4(b), "radius": round(r, 5), "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, **k):
    return {"name": n, "points": [r4(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def rbox(n, at, size, c, r=.008, **k):
    return box(n, r4(at), r4(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def rrect(n, at, w, h, d, rc, c, **k):
    """Upright extrusion of a rounded rectangle (w x d, corner radius rc), height h."""
    rc = min(rc, w / 2 - .0005, d / 2 - .0005)
    return grp(n, [box("x", [0, 0, 0], r4([w, h, d - 2 * rc]), c), box("z", [0, 0, 0], r4([w - 2 * rc, h, d]), c),
                   cyl("corner", r4([w / 2 - rc, 0, d / 2 - rc]), rc, h, c, mirror="xz")], at=r4(at), **k)


def torus(n, at, R, r, c, **k):
    """Flat ring (axis y) of radius R with a round section of radius r."""
    a, b = R + r * .7, R + r
    return grp(n, [lathe("ring", [0, 0, 0], [r4([a * .98, -r]), r4([b, -r * .5]), r4([b, r * .5]), r4([a * .98, r])], c),
                   cyl("bore", [0, 0, 0], R - r, 4 * r, c, mode="sub")], at=r4(at), **k)


def lat(n, prof, c, at=(0, 0, 0), **k):
    """Lathe from [radius, height above the ground] pairs."""
    y0, y1 = prof[0][1], prof[-1][1]; m = (y0 + y1) / 2
    return lathe(n, r4([at[0], at[1] + m, at[2]]), [r4([r, y - m]) for r, y in prof], c, **k)


def tags(is_, aka, mats, mount="surface", hollow=(), parts=None, sockets=None):
    lay = {n: {"material": m} for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": ["kitchen"], "layers": lay}
    if not aka: del t["aka"]
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    return t


def write(name, about, tg, layers, cand="c01"):
    d = KIT / name
    p = d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(name, cand, "written")


def hinge(layers, pivot, axis, joint="hinge"):
    return {"layers": layers, "joint": joint, "pivot": r4(pivot), "axis": axis}


def loose(layers):
    return {"layers": layers, "joint": "loose"}


STEEL, STEEL2, STEEL3 = "#c4c8cc", "#d6d9dc", "#8f959b"
GLASS, GLASS2 = "#dbe8ea", "#edf6f7"
BLACK, DARK = "#232427", "#3a3c40"


# ------------------------------------------------------------------ cutting board
def cutting_board():
    W, D, H = .40, .27, .024
    tones = ["#e8c18a", "#d9a86c", "#eeca96", "#ddaf72", "#e9c28c", "#d29f62", "#e6bd85", "#d8a86b", "#f0cd9a", "#dcae71"]
    widths = [.034, .022, .030, .024, .032, .020, .030, .026, .028, .024]
    z, strips = -sum(widths) / 2, []
    for i, (w, c) in enumerate(zip(widths, tones)):
        strips.append(box(f"strip{i}", r4([0, H / 2, z + w / 2]), r4([W + .02, H, w + .0002]), c)); z += w
    board = [grp("boards", strips),
             grp("outline", [rrect("o", [0, H / 2, 0], W, H + .02, D, .028, "#c99458")], mode="intersect"),
             grp("juice_groove", [rrect("out", [0, 0, 0], .300, .012, .232, .022, "#a8743f"),
                                  rrect("in", [0, 0, 0], .284, .03, .216, .015, "#a8743f", mode="sub")], at=[.032, H, 0], mode="sub"),
             grp("grip_slot", [rrect("s", [0, 0, 0], .030, .1, .108, .0148, "#8d5d30")], at=[-.156, H / 2, 0], mode="sub"),
             grp("grip_edge", [rrect("s", [0, 0, 0], .038, .007, .116, .0185, "#b98249")], at=[-.156, H, 0], mode="sub")]
    write("cutting_board", "A board glued from strips of beech, round corners, a juice groove and a hand slot at one end.",
          tags("cutting_board", ["chopping board"], {"Wood": "lumber"}), [L("Wood", board, .55)])


# ------------------------------------------------------------------ drinking glass
def drinking_glass():
    glass = [lat("wall", [[.0295, 0], [.0318, .004], [.0326, .02], [.0372, .07], [.0418, .1215]], GLASS),
             lat("bore", [[.0001, .0155], [.022, .016], [.0282, .0195], [.0300, .028], [.0345, .07], [.0392, .1215], [.0398, .13]], GLASS2, mode="sub"),
             torus("rim", [0, .1215, 0], .0405, .0017, GLASS2),
             torus("base_line", [0, .0105, 0], .0322, .0011, GLASS2),
             cyl("punt", [0, 0, 0], .023, .006, "#b4c8cc", mode="sub", round=.3)]
    write("drinking_glass", "A plain tumbler: thick heavy base, thin wall widening to a rounded rim.",
          tags("drinking_glass", ["glass", "tumbler"], {"Glass": "clear_glass"}), [L("Glass", glass, .05)])


# ------------------------------------------------------------------ egg carton
def egg_carton():
    P1, P2, P3 = "#ddceb0", "#d2c1a0", "#e8dcc2"
    W, zr = .278, .0262
    tray = [grp("cup", [lat("o", [[.0155, 0], [.0185, .006], [.0265, .040]], P1)], at=[0, 0, zr], repeat=lin(5, 1, 1, .052), mirror="z"),
            rrect("deck", [0, .033, 0], W, .012, .116, .012, P1),
            rbox("spine", [0, .022, 0], [W - .02, .03, .02], P1, .006),
            grp("seats", [ball("seat", [0, 0, 0], [.046, .064, .046], P2)], at=[0, .042, zr], repeat=lin(5, 1, 1, .052), mode="sub", mirror="z"),
            grp("posts", [lat("post", [[.0135, .03], [.0095, .046], [.0068, .062], [.0001, .066]], P3)], repeat=lin(4, 1, 1, .052)),
            grp("corner_knobs", [ball("knob", [0, 0, 0], [.012, .014, .012], P3)], at=[0, .039, .054], repeat=lin(4, 1, 1, .052), mirror="z"),
            rbox("lip", [0, .034, .061], [W - .02, .006, .012], P3, .0025)]
    # the lid, built lying shut (opening down) about the hinge line, then swung back
    D, H = .116, .040
    lid_in = [rbox("shell", [0, 0, D / 2], [W, 2 * H, D], P1, .016),
              box("flat", [0, -H, D / 2], [W + .1, 2 * H, D + .1], P2, mode="sub"),
              rbox("hollow", [0, 0, D / 2], [W - .012, 2 * H - .012, D - .012], P2, .012, mode="sub"),
              grp("rim", [rbox("o", [0, .003, D / 2], [W + .007, .007, D + .007], P3, .003),
                          rbox("i", [0, .003, D / 2], [W - .014, .03, D - .014], P3, .006, mode="sub")]),
              rbox("window", [.072, H - .004, D * .74], [.022, .03, .011], P2, .004, mode="sub", mirror="x"),
              ball("tab", [W / 2 + .001, .007, D * .55], [.010, .012, .030], P3, mirror="x")]
    lid = [grp("swing", lid_in, at=[0, .037, -.060], rotate=[-104, 0, 0]),
           rod("hinge_fold", [-W / 2 + .018, .036, -.059], [W / 2 - .018, .036, -.059], .0045, P2)]
    write("egg_carton", "A pressed pulp carton for ten, empty: tapered cups, cones between them, the lid swung open.",
          tags("egg_carton", ["egg box", "egg tray"], {"Cardboard": "cardboard", "Cardboard_lid": "cardboard"},
               parts={"lid": hinge(["Cardboard_lid"], [0, .037, -.060], [1, 0, 0])}),
          [L("Cardboard", tray, .95), L("Cardboard_lid", lid, .95)])


# ------------------------------------------------------------------ food processor
def food_processor():
    SIL, SIL2 = "#d6d3ca", "#e8e6df"
    body = [rrect("foot_skirt", [0, .027, 0], .212, .030, .205, .045, BLACK),
            grp("feet", [cyl("foot", [0, 0, 0], .018, .016, BLACK, round=.4)], at=[.075, .008, .07], mirror="xz")]
    shell = [rrect("body", [0, .096, 0], .208, .112, .200, .048, SIL),
             rrect("shoulder", [0, .155, 0], .196, .010, .188, .044, SIL2),
             cyl("collar", [0, .165, -.004], .087, .014, SIL2, round=.3)]
    knob = [cyl("base", [0, .092, .101], .034, .008, SIL2, axis="z", round=.3),
            cyl("knob", [0, .092, .112], .026, .022, SIL, axis="z", round=.25),
            cyl("face", [0, .092, .124], .019, .004, SIL2, axis="z", round=.4),
            box("mark", [0, .110, .123], [.004, .014, .006], DARK)]
    B = "#c3d2d8"
    bowl = [lat("wall", [[.076, .170], [.085, .176], [.088, .20], [.096, .325]], B),
            lat("bore", [[.070, .180], [.080, .186], [.091, .325], [.092, .34]], B, mode="sub"),
            torus("base_ring", [0, .180, 0], .083, .006, "#9fb0b8"),
            torus("low_line", [0, .212, 0], .0885, .0022, GLASS2),
            grp("marks", [box("m", [0, 0, 0], [.022, .003, .004], "#eef4f5")], at=[-.042, .262, .083], rotate=[0, -27, 0], repeat=lin(1, 4, 1, 0, .018, 0))]
    lid = [lat("lid", [[.098, .322], [.101, .327], [.101, .336], [.095, .342], [.060, .349], [.0001, .351]], GLASS2),
           torus("lid_band", [0, .327, 0], .0995, .0035, "#aebfc6"),
           cyl("chute_foot", [.030, .356, -.022], .042, .022, B, round=.2),
           cyl("chute", [.030, .405, -.022], .034, .09, B),
           torus("chute_lip", [.030, .450, -.022], .034, .0035, GLASS2),
           cyl("chute_bore", [.030, .43, -.022], .029, .09, "#9fb0b8", mode="sub"),
           cyl("pusher", [.030, .395, -.022], .027, .03, "#e0ecee", round=.2),
           rbox("tabs", [-.050, .350, .035], [.022, .008, .014], "#aebfc6", .003)]
    handle = [grp("handle", [rrect("o", [0, 0, 0], .086, .030, .150, .032, BLACK),
                             rrect("i", [-.006, 0, 0], .056, .08, .110, .022, BLACK, mode="sub"),
                             box("half", [-.05, 0, 0], [.04, .1, .2], BLACK, mode="sub")], at=[.112, .258, 0], rotate=[90, 0, 0]),
              rbox("top_lug", [.093, .321, 0], [.026, .022, .034], BLACK, .007),
              rbox("low_lug", [.088, .196, 0], [.028, .024, .034], BLACK, .007)]
    spindle = [cyl("shaft", [0, .176, 0], .026, .022, DARK, round=.2)]
    write("food_processor", "A food processor: brushed motor base with a turning knob, clear bowl with black handle, lid with feed chute and pusher.",
          tags("food_processor", ["mixer", "chopper"], {"Plastic": "plastic", "Steel": "stainless_steel", "Plastic_bowl": "plastic", "Plastic_lid": "plastic", "Plastic_knob": "plastic"},
               hollow=["Steel"],
               parts={"bowl": loose(["Plastic_bowl"]), "lid": {"layers": ["Plastic_lid"], "joint": "loose", "on": "bowl"},
                      "knob": hinge(["Plastic_knob"], [0, .092, .101], [0, 0, 1], "spin")}),
          [L("Plastic", body + spindle, .4), L("Steel", shell, .32, .75), L("Plastic_bowl", bowl + handle, .1), L("Plastic_lid", lid, .1), L("Plastic_knob", knob, .3, .5)])


# ------------------------------------------------------------------ cutlery
U = 10  # cutlery is designed ten times as large


def flat(n, t, pts, c, y=0, **kw):
    """A flat piece of thickness 2t: the plan outline is a spline (pts = [z, half width]), clipped by a slab. Design units."""
    z0, z1 = pts[0][0] - pts[0][1], pts[-1][0] + pts[-1][1]
    return grp(n, [spl("plan", [[0, y, z, r] for z, r in pts], c),
                                   box("slab", r4([0, y, (z0 + z1) / 2]), r4([.4, 2 * t, z1 - z0 + .1]), c, mode="intersect")], **kw)


def handle(c, c2):
    """Handle and neck of a fork or spoon, along +Z, in design units (10 x): flat rounded end rising to a waisted neck."""
    pts = [[0, .098], [.17, .086], [.45, .052], [.76, .032], [.90, .030]]
    body = [flat("stem", .030, pts, c), flat("bead", .012, [[0, .056], [.18, .046], [.40, .018]], c2, y=.030)]
    return [grp("tilted", body, at=[0, .030, -.90], rotate=[-5.5, 0, 0]),
            spl("neck", [[0, .109, -.02, .030], [0, .122, .10, .030], [0, .095, .20, .031], [0, .075, .29, .034]], c)]


def fork():
    head = handle(STEEL, STEEL2)
    tines = [spl("tine", [[x * .85, .074, .48, .0225], [x, .056, .63, .025], [x, .064, .81, .022], [x, .105, .99, .009]], STEEL2, mirror="x") for x in (.034, .102)]
    head += [flat("web", .024, [[.29, .034], [.40, .090], [.465, .128]], STEEL, y=.075), *tines]
    write("fork", "A table fork in polished steel: four curved tines, waisted neck, broad flat handle with a raised middle.",
          tags("fork", ["table fork", "dinner fork", "cutlery"], {"Steel": "stainless_steel"}, mount="held"),
          [L("Steel", [grp("real_size", head, size=1 / U)], .22, .85)])


def spoon():
    bowl = [ball("out", [0, .12, .62], [.40, .22, .72], STEEL),
            spl("join", [[0, .080, .27, .034], [0, .082, .31, .042], [0, .080, .34, .034]], STEEL),
            ball("in", [0, .136, .623], [.35, .19, .66], STEEL3, mode="sub"),
            box("top", [0, .32, .62], [.6, .4, .9], STEEL2, mode="sub")]
    body = handle(STEEL, STEEL2) + [grp("bowl", bowl)]
    write("spoon", "A spoon in polished steel: oval hollow bowl, waisted neck, broad flat handle with a raised middle.",
          tags("spoon", ["table spoon", "teaspoon", "cutlery"], {"Steel": "stainless_steel"}, mount="held"),
          [L("Steel", [grp("real_size", body, size=1 / U)], .22, .85)])


# ------------------------------------------------------------------ fruit bowl
def fruit_bowl():
    G = "#c9d8dc"
    bowl = [lat("wall", [[.066, .006], [.080, .011], [.114, .033], [.133, .060], [.144, .100]], G),
            lat("bore", [[.0001, .016], [.066, .018], [.104, .036], [.127, .064], [.138, .100], [.142, .118]], GLASS2, mode="sub"),
            torus("rim", [0, .100, 0], .141, .0042, GLASS2),
            torus("foot", [0, .0055, 0], .066, .0055, "#b4c8cc"),
            lat("floor", [[.064, .004], [.068, .010]], G),
            cyl("floor_well", [0, .019, 0], .050, .007, "#b4c8cc", mode="sub", round=.4)]
    write("fruit_bowl", "A wide round glass fruit bowl, empty: rounded sides, thick rim and a foot ring.",
          tags("fruit_bowl", ["glass bowl", "serving bowl"], {"Glass": "clear_glass"}), [L("Glass", bowl, .05)])


# ------------------------------------------------------------------ frying pan
def frying_pan():
    P, P2 = "#45464b", "#5a5b61"
    cx = -.075
    pan = [lat("wall", [[.108, 0], [.116, .003], [.129, .018], [.139, .056]], P, at=(cx, 0, 0)),
           lat("bore", [[.0001, .0075], [.104, .008], [.115, .016], [.134, .056], [.137, .07]], P2, at=(cx, 0, 0), mode="sub"),
           torus("rim", [cx, .056, 0], .1366, .0028, "#57585d"),
           torus("base_ring", [cx, .003, 0], .108, .003, "#1b1c1e")]
    hand = [spl("grip", [[.118, .056, 0, .011], [.150, .068, 0, .0105], [.200, .080, 0, .0165], [.262, .092, 0, .0150]], "#2a2b2e"),
            ball("end", [.262, .092, 0], [.040, .028, .032], "#2a2b2e"),
            rod("hole", [.256, .05, 0], [.256, .15, 0], .0065, "#111113", mode="sub")]
    hx = cx + .137
    steel = [spl("neck", [[hx - .004, .045, 0, .0105], [.085, .050, 0, .010], [.135, .062, 0, .009]], STEEL),
             rbox("plate", [hx - .002, .042, 0], [.010, .022, .060], STEEL, .004, rotate=[0, 0, -12]),
             ball("rivet", [hx - .012, .041, .020], [.010, .014, .014], STEEL2, mirror="z"),
             ball("outer_rivet", [hx + .001, .041, .020], [.010, .014, .014], STEEL2, mirror="z")]
    lx = cx - .136
    steel += [spl("helper", [[lx + .006, .040, .042, .0062], [lx - .040, .052, .030, .0062], [lx - .048, .053, 0, .0062]], STEEL, mirror="z"),
              ball("h_rivet", [lx - .001, .040, .042], [.012, .016, .016], STEEL2, mirror="z")]
    write("frying_pan", "A non-stick frying pan with sloped sides, a riveted steel neck, black grip with a hanging hole and a small steel helper loop.",
          tags("frying_pan", ["pan", "skillet"], {"Steel": "steel", "Steel_fittings": "stainless_steel", "Plastic": "plastic"}, mount="held"),
          [L("Steel", pan, .5, .45), L("Steel_fittings", steel, .25, .85), L("Plastic", hand, .55)])


# ------------------------------------------------------------------ glass jar
def glass_jar():
    jar = [lat("wall", [[.042, 0], [.050, .004], [.053, .016], [.053, .108], [.050, .120], [.043, .130], [.042, .150]], GLASS),
           lat("bore", [[.0001, .009], [.040, .010], [.049, .018], [.049, .108], [.046, .119], [.038, .130], [.038, .16]], GLASS2, mode="sub"),
           torus("thread", [0, .137, 0], .043, .0030, GLASS2),
           torus("lip", [0, .149, 0], .0415, .0032, GLASS2),
           torus("foot", [0, .006, 0], .0475, .0022, "#b9cbce")]
    seal = [torus("seal", [0, .1535, 0], .042, .0030, "#e8e2d2")]
    lid = [lat("lid", [[.0455, .1555], [.047, .159], [.047, .166], [.042, .170], [.035, .171]], GLASS),
           lat("boss", [[.036, .170], [.034, .176], [.030, .177]], GLASS2),
           torus("step", [0, .171, 0], .036, .0018, "#b9cbce")]
    W = "#8e9398"
    wire = [torus("neck_wire", [0, .130, 0], .0455, .0019, W),
            torus("neck_wire2", [0, .1435, 0], .044, .0018, W),
            rod("link", [.047, .129, .020], [.055, .157, .014], .0020, W, mirror="z"),
            rod("over", [.055, .157, .014], [.040, .177, .012], .0020, W, mirror="z"),
            rod("across", [.040, .177, -.012], [.040, .177, .012], .0020, W),
            rod("lever", [.052, .150, .011], [.070, .108, .011], .0022, W, mirror="z"),
            rod("lever_end", [.070, .108, -.011], [.070, .108, .011], .0022, W),
            rod("cross", [.054, .150, -.016], [.054, .150, .016], .0020, W),
            ball("pivot", [.0455, .130, .021], .008, W, mirror="z"),
            rod("back_hinge", [-.046, .130, .012], [-.049, .160, .012], .0022, W, mirror="z"),
            rod("back_over", [-.049, .160, .012], [-.038, .172, .012], .0022, W, mirror="z"),
            rod("back_across", [-.049, .160, -.012], [-.049, .160, .012], .0020, W)]
    write("glass_jar", "A clip-top preserving jar, empty: thick glass with a threaded neck, rubber seal, domed glass lid and a wire bail clamp.",
          tags("glass_jar", ["jar", "preserving jar", "mason jar"], {"Glass": "clear_glass", "Rubber": "rubber", "Glass_lid": "clear_glass", "Steel": "steel"},
               parts={"lid": hinge(["Glass_lid"], [-.046, .160, 0], [0, 0, 1])}),
          [L("Glass", jar, .05), L("Rubber", seal, .7), L("Glass_lid", lid, .05), L("Steel", wire, .3, .85)])


# ------------------------------------------------------------------ grater
def grater():
    S1, S2, H = "#c6cacd", "#dcdfe1", "#34373b"
    bw, bd, tw, td = .128, .098, .098, .070
    y0, y1 = .006, .192
    h = y1 - y0
    ax = math.degrees(math.atan((bd - td) / 2 / h)); az = math.degrees(math.atan((bw - tw) / 2 / h))

    def shell(n, inset, c, ylo, yhi, **k):
        """Truncated pyramid from four planes."""
        kids = [box("block", [0, (ylo + yhi) / 2, 0], [bw + .02, yhi - ylo, bd + .02], c)]
        for nm, at, rot, sz, off in (("fb", [0, y0, bd / 2 - inset], [-ax, 0, 0], [.4, .6, .2], [0, 0, -.1]), ("bk", [0, y0, -bd / 2 + inset], [ax, 0, 0], [.4, .6, .2], [0, 0, .1]),
                                     ("rt", [bw / 2 - inset, y0, 0], [0, 0, az], [.2, .6, .4], [-.1, 0, 0]), ("lf", [-bw / 2 + inset, y0, 0], [0, 0, -az], [.2, .6, .4], [.1, 0, 0])):
            kids.append(grp(nm, [box("s", off, sz, c)], at=at, rotate=r4(rot), mode="intersect"))
        return grp(n, kids, **k)

    body = [shell("body", 0, S1, y0, y1), shell("inside", .0035, H, -.05, .3, mode="sub")]

    def face(n, sgn, rows, cols, dx, dy, rx, ry, y_first, nib):
        holes, nibs = [], []
        for r in range(rows):
            m = cols - r % 2
            y = y_first + r * dy
            holes.append(grp(f"row{r}", [S("cylinder", "h", [0, 0, 0], [2 * rx, .016, 2 * ry], H, rotate=[90, 0, 0])], at=r4([0, y, 0]), repeat=lin(m, 1, 1, dx)))
            if nib:
                nibs.append(grp(f"nib{r}", [ball("b", [0, 0, 0], r4([rx * 3.0, ry * 2.0, .0085]), S2)], at=r4([0, y - ry * .75, 0]), repeat=lin(m, 1, 1, dx)))
        place = lambda nm, kids, **k: grp(nm, kids, at=[0, y0, sgn * bd / 2], rotate=r4([-sgn * ax, 0, 0]), **k)
        return ([place(n + "_nibs", nibs)] if nib else []) + [place(n, holes, mode="sub")]

    body += face("front", 1, 7, 5, .019, .0225, .0052, .0076, .025, True)
    body += face("back", -1, 9, 5, .018, .018, .0055, .0028, .024, False)

    def side(n, sgn):
        holes = [grp(f"row{r}", [cyl("h", [0, 0, 0], .0028, .016, H, axis="x")], at=r4([0, .022 + r * .0128, 0]), repeat=lin(1, 1, 5 - r % 2, 0, 0, .0105)) for r in range(12)]
        return grp(n, holes, at=[sgn * bw / 2, y0, 0], rotate=r4([0, 0, sgn * az]), mode="sub")

    body += [side("right", 1), side("left", -1)]
    lips = [grp("foot_lip", [rbox("o", [0, .005, 0], [bw + .008, .010, bd + .008], S2, .003), rbox("i", [0, .005, 0], [bw - .009, .05, bd - .009], H, .001, mode="sub")]),
            grp("top_lip", [rbox("o", [0, y1, 0], [tw + .005, .008, td + .005], S2, .003), rbox("i", [0, y1, 0], [tw - .008, .05, td - .008], H, .001, mode="sub")])]
    grip = [grp("loop", [rrect("o", [0, 0, 0], .090, .030, .130, .020, S2),
                         rrect("i", [0, 0, 0], .066, .08, .106, .010, S1, mode="sub"),
                         box("half", [0, 0, .05], [.2, .1, .1], S1, mode="sub")], at=[0, y1 - .002, 0], rotate=[90, 0, 0]),
            rbox("grip_pad", [0, y1 + .061, 0], [.066, .014, .036], S2, .006)]
    write("grater", "A four-sided box grater: tapered steel sides with coarse punched teeth, slicing slots and fine holes, a loop handle on top.",
          tags("grater", ["cheese grater", "box grater"], {"Steel": "stainless_steel"}),
          [L("Steel", body + lips + grip, .3, .8)])


# ------------------------------------------------------------------ kettle
def kettle():
    SS = "#dcddd9"
    base = [lat("disc", [[.092, 0], [.098, .006], [.097, .022], [.088, .027]], BLACK),
            rbox("lamp_red", [0, .042, .093], [.026, .008, .006], "#b8302a", .002)]
    collar = [lat("collar", [[.086, .027], [.092, .032], [.090, .056], [.087, .060]], DARK)]
    body = [lat("body", [[.0865, .058], [.0875, .085], [.082, .14], [.069, .195], [.063, .212]], SS),
            torus("top_seam", [0, .211, 0], .061, .0030, "#e0e1de")]
    spout = [grp("spout", [box("beak", [-.074, .190, 0], [.064, .048, .044], SS),
                           box("under", [-.085, .147, 0], [.12, .07, .1], SS, mode="sub", rotate=[0, 0, -42]),
                           box("side", [-.075, .19, .033], [.12, .09, .032], SS, mode="sub", rotate=[0, -20, 0], mirror="z"),
                           box("gutter", [-.086, .218, 0], [.05, .012, .018], "#77787a", mode="sub")])]
    lid = [lat("lid", [[.064, .212], [.062, .222], [.048, .232], [.024, .237], [.0001, .238]], "#45474a"),
           rbox("catch", [-.020, .238, 0], [.038, .014, .034], BLACK, .007)]
    hand = [spl("grip", [[.040, .222, 0, .014], [.098, .232, 0, .015], [.128, .200, 0, .0145], [.130, .125, 0, .014]], BLACK),
            spl("foot", [[.130, .128, 0, .014], [.110, .078, 0, .016], [.078, .060, 0, .018]], BLACK),
            rbox("top_bridge", [.052, .212, 0], [.040, .026, .040], BLACK, .009),
            rbox("switch", [.122, .066, 0], [.036, .012, .022], "#c9cbcd", .004, rotate=[0, 0, 18])]
    gauge = [grp("frame", [ball("o", [0, 0, 0], [.040, .112, .030], "#d8dad8"),
                           ball("i", [0, 0, .012], [.026, .096, .030], "#565d66", mode="sub")], at=[0, .128, .073], rotate=[-6, 0, 0]),
             grp("window", [ball("w", [0, 0, 0], [.028, .098, .016], "#6c747e"),
                            box("tick", [0, .022, .008], [.011, .0028, .004], "#d9dcdf"),
                            box("tick2", [0, -.022, .008], [.011, .0028, .004], "#d9dcdf")], at=[0, .128, .077], rotate=[-6, 0, 0])]
    write("kettle", "An electric kettle: brushed steel jug with a pointed spout, water window, black lid and looping grip, on its round power base.",
          tags("kettle", ["electric kettle", "water boiler"], {"Plastic_base": "plastic", "Plastic": "plastic", "Steel": "stainless_steel", "Plastic_lid": "plastic", "Plastic_window": "plastic"},
               hollow=["Steel"], parts={"lid": hinge(["Plastic_lid"], [.052, .222, 0], [0, 0, 1])},
               sockets={"steam": {"for": "steam", "at": [-.102, .212, 0], "dir": [-.6, .8, 0], "size": .02}}),
          [L("Plastic_base", base, .5), L("Plastic", collar + hand, .45), L("Steel", body + spout, .3, .8), L("Plastic_lid", lid, .4), L("Plastic_window", gauge, .15)])


# ------------------------------------------------------------------ ladle
def ladle():
    bz = .10
    bowl = [ball("out", [0, .054, bz], [.114, .108, .114], STEEL),
            ball("in", [0, .054, bz], [.104, .098, .104], STEEL3, mode="sub"),
            box("top", [0, .104, bz], [.2, .1, .2], STEEL2, mode="sub"),
            torus("rim", [0, .053, bz], .0535, .0030, STEEL2)]
    st = [spl("ear", [[0, .052, bz - .054, .0095], [0, .063, bz - .062, .0070], [0, .080, bz - .072, .0050]], STEEL),
          spl("stem", [[0, .076, .030, .0054], [0, .121, -.036, .0052], [0, .156, -.085, .0060]], STEEL)]
    grip = [grp("flat", [spl("g", [[0, .153, -.081, .0080], [0, .176, -.113, .0125], [0, .214, -.166, .0105]], STEEL2),
                         spl("hook", [[0, .214, -.166, .0100], [0, .222, -.186, .0080], [0, .208, -.198, .0062], [0, .195, -.192, .0055]], STEEL2)])]
    write("ladle", "A one-piece steel ladle: deep round bowl with a rolled rim, long stem, swelling grip and a hanging hook.",
          tags("ladle", ["soup ladle", "scoop"], {"Steel": "stainless_steel"}, mount="held"),
          [L("Steel", bowl + st + grip, .2, .85)])


# ------------------------------------------------------------------ measuring cup
def measuring_cup():
    G = "#cddcdf"
    H = .135
    ro = lambda y: .0455 + (.061 - .0455) * y / H
    glass = [lat("wall", [[.043, 0], [.047, .004], [ro(.02), .02], [ro(.075), .075], [ro(H), H]], G),
             grp("lip", [spl("beak", [[-.038, .108, 0, .026], [-.055, .125, 0, .018], [-.072, .1345, 0, .0045]], G)]),
             box("trim_top", [0, H + .05, 0], [.3, .1, .3], GLASS2, mode="sub"),
             lat("bore", [[.0001, .011], [.038, .012], [.0425, .018], [ro(.075) - .004, .075], [ro(H) - .0035, H], [ro(H) - .0033, .15]], GLASS2, mode="sub"),
             grp("lip_bore", [spl("gutter", [[-.040, .113, 0, .022], [-.055, .130, 0, .0145], [-.0705, .137, 0, .0024]], GLASS2)], mode="sub"),
             torus("rim", [.0012, H - .001, 0], ro(H) - .0015, .0024, GLASS2)]
    hand = [spl("loop", [[.054, .125, 0, .0085], [.090, .128, 0, .0080], [.101, .105, 0, .0078], [.098, .068, 0, .0078], [.093, .046, 0, .0090]], G)]
    M = "#f4f8f8"
    marks = []
    for i in range(7):
        y = .034 + i * .013
        w = .026 if i % 2 == 0 else .015
        marks.append(box(f"mark{i}", r4([-.010 + w / 2 - .006, y, ro(y) - .0006]), [w, .0026, .0028], M, rotate=[6.5, 0, 0]))
    marks.append(box("spine", r4([-.016, .073, ro(.073) - .0006]), [.0026, .086, .0028], M, rotate=[6.5, 0, 0]))
    write("measuring_cup", "A heatproof glass measuring jug with a pouring lip, a looped handle and raised measure lines.",
          tags("measuring_cup", ["measuring jug", "jug"], {"Glass": "clear_glass"}), [L("Glass", glass + hand + marks, .05)])


# ------------------------------------------------------------------ mixing bowl
def mixing_bowl():
    bowl = [lat("wall", [[.048, 0], [.070, .007], [.099, .030], [.118, .060], [.128, .093], [.131, .128]], STEEL),
            lat("bore", [[.0001, .0062], [.064, .011], [.095, .033], [.114, .062], [.124, .094], [.127, .128], [.128, .14]], "#aab0b5", mode="sub"),
            torus("rim", [0, .1285, 0], .1300, .0058, STEEL2)]
    write("mixing_bowl", "A deep stainless steel mixing bowl with a rolled rim and a flat foot.",
          tags("mixing_bowl", ["bowl", "steel bowl"], {"Steel": "stainless_steel"}), [L("Steel", bowl, .26, .85)])


# ------------------------------------------------------------------ oven mitt
def oven_mitt():
    C, C2, C3 = "#e2d8c4", "#cdc0a8", "#ebe3d2"
    yk = .022
    puff = grp("puff", [ball("palm", [.008, yk, .030], [.150, .044, .190], C, blend=.02),
                        ball("fingers", [.014, yk, -.060], [.138, .040, .150], C, blend=.02),
                        ball("wrist", [0, yk, .090], [.138, .040, .140], C, blend=.02),
                        ball("thumb_tip", [-.092, yk, -.036], [.050, .032, .100], C, rotate=[0, 20, 0], blend=.006),
                        ball("thumb_root", [-.064, yk, .022], [.064, .036, .110], C, rotate=[0, 36, 0], blend=.010)])
    body = [puff, box("cuff_cut", [0, yk, .203], [.4, .2, .14], C2, mode="sub")]
    for n, a in (("quilt_a", 45), ("quilt_b", -45)):
        body.append(grp(n, [box("q", [0, 0, 0], [.032 - .0022, .2, .7], C2)], at=r4([0, yk, 0]), rotate=[0, a, 0], repeat=lin(7, 1, 1, .064, 0, 0), mode="seam", blend=.0022, chamfer=True))
    edge = [grp("binding", [spl("band", [[-.066, yk, .129, .0085], [-.022, yk + .011, .131, .0085], [.030, yk + .012, .131, .0085], [.078, yk, .129, .0085]], C3),
                            spl("band_low", [[-.066, yk, .129, .0085], [-.022, yk - .011, .131, .0085], [.030, yk - .012, .131, .0085], [.078, yk, .129, .0085]], C3)]),
            grp("loop", [rrect("o", [0, 0, 0], .022, .007, .052, .010, C3), rrect("i", [0, 0, 0], .008, .03, .036, .0035, C3, mode="sub")], at=r4([.062, yk, .150]), rotate=[0, 22, 0])]
    write("oven_mitt", "A quilted cotton oven glove lying flat: soft padded hand and thumb, diamond stitching, a bound cuff and hanging loop.",
          tags("oven_mitt", ["oven glove", "pot holder"], {"Cloth": "cotton"}, mount="held"), [L("Cloth", body + edge, .95)])


# ------------------------------------------------------------------ paper cup
def paper_cup():
    W, W2, K = "#eeebe4", "#f7f5f0", "#d4ac7c"
    r = lambda y: .0305 + (.0445 - .0305) * y / .113
    cup = [lat("cup", [[r(0) - .002, 0], [r(.004), .004], [r(.06), .06], [r(.114), .114]], W),
           cyl("base_in", [0, 0, 0], .025, .008, "#dcd8d0", mode="sub", round=.2)]
    sleeve = [lat("sleeve", [[r(.022) + .0014, .022], [r(.06) + .0018, .06], [r(.096) + .0014, .096]], K),
              torus("low_edge", [0, .023, 0], r(.023) + .0006, .0012, "#ad8658"),
              torus("high_edge", [0, .095, 0], r(.095) + .0006, .0012, "#ad8658")]
    lid = [lat("skirt", [[.0478, .108], [.0492, .112], [.0470, .120], [.0455, .123]], W2),
           torus("bead", [0, .111, 0], .0475, .0028, W2),
           lat("top", [[.0448, .121], [.0425, .132], [.0400, .1355]], W2),
           cyl("well", [0, .1372, -.003], .0335, .008, W, mode="sub", round=.5),
           ball("spout", [0, .1345, .029], [.030, .010, .017], W2),
           ball("sip", [0, .1395, .029], [.012, .006, .006], "#55524d", mode="sub")]
    write("paper_cup", "A takeaway coffee cup: white paper cup, brown card sleeve and a snap-on lid with a sip hole.",
          tags("paper_cup", ["coffee cup", "takeaway cup", "coffee to go"], {"Paper": "paper", "Cardboard": "cardboard", "Plastic_lid": "plastic"},
               hollow=["Paper", "Cardboard"], parts={"lid": loose(["Plastic_lid"])}),
          [L("Paper", cup, .7), L("Cardboard", sleeve, .95), L("Plastic_lid", lid, .35)])


# ------------------------------------------------------------------ pepper mill
def pepper_mill():
    Wd, Wd2, Wd3 = "#b8763f", "#c58249", "#8f5630"
    body = [lat("foot", [[.031, 0], [.0335, .004], [.0335, .030], [.0315, .033]], Wd),
            lat("bead1", [[.028, .032], [.0325, .037], [.0325, .041], [.028, .046]], Wd2),
            lat("bead2", [[.028, .045], [.0325, .050], [.0322, .054], [.0275, .058]], Wd),
            lat("waist", [[.028, .056], [.0325, .074], [.031, .092], [.0225, .115], [.0205, .132], [.0245, .148]], Wd2),
            lat("collar", [[.024, .146], [.0285, .150], [.0285, .154], [.0245, .158]], Wd),
            cyl("neck", [0, .160, 0], .0235, .008, Wd3)]
    top = [lat("ring", [[.025, .163], [.029, .166], [.029, .169], [.026, .172]], Wd2),
           lat("cap", [[.026, .171], [.0325, .180], [.0335, .190], [.030, .202], [.020, .210], [.008, .213]], Wd)]
    knob = [cyl("washer", [0, .214, 0], .011, .005, STEEL, round=.4),
            cyl("pin", [0, .220, 0], .0048, .012, STEEL),
            lat("nut", [[.006, .224], [.0105, .228], [.0105, .232], [.007, .236], [.0001, .237]], STEEL2)]
    write("pepper_mill", "A turned walnut pepper mill: beaded foot, waisted body, a round turning head and a steel nut.",
          tags("pepper_mill", ["pepper grinder", "spice mill"], {"Wood": "lumber", "Wood_top": "lumber", "Steel_top": "stainless_steel"},
               parts={"head": hinge(["Wood_top", "Steel_top"], [0, .163, 0], [0, 1, 0], "spin")}),
          [L("Wood", body, .4), L("Wood_top", top, .4), L("Steel_top", knob, .2, .85)])


# ------------------------------------------------------------------ picnic basket
def picnic_basket():
    W1, W2, W3 = "#b98650", "#a5733f", "#c9985f"
    D1 = "#8a5c31"
    Wt, Dt, Wb, Db, H = .400, .270, .350, .225, .205
    az = math.degrees(math.atan((Wt - Wb) / 2 / H)); ax = math.degrees(math.atan((Dt - Db) / 2 / H))

    def taper(n, c, **k):
        kids = [rrect("block", [0, H / 2, 0], Wt, H, Dt, .045, c)]
        for nm, at, rot, sz, off in (("f", [0, 0, Db / 2], [ax, 0, 0], [.6, .6, .6], [0, 0, -.3]), ("b", [0, 0, -Db / 2], [-ax, 0, 0], [.6, .6, .6], [0, 0, .3]),
                                     ("r", [Wb / 2, 0, 0], [0, 0, -az], [.6, .6, .6], [-.3, 0, 0]), ("l", [-Wb / 2, 0, 0], [0, 0, az], [.6, .6, .6], [.3, 0, 0])):
            kids.append(grp(nm, [box("s", off, sz, c)], at=at, rotate=r4(rot), mode="intersect"))
        return grp(n, kids, **k)

    body = [taper("shell", W1)]
    body.append(grp("rows", [box("row", [0, 0, 0], [.6, .0095, .6], W2)], at=[0, .105, 0], repeat=lin(1, 8, 1, 0, .0215, 0), mode="seam", blend=.0045))
    for nm, z in (("front", 1), ("back", -1)):
        body.append(grp(nm + "_stakes", [rod("st", [0, -H / 2 + .012, 0], [0, H / 2 - .012, 0], .0055, W3)], at=r4([0, H / 2, z * (Db + Dt) / 4 - z * .0015]), rotate=r4([z * ax, 0, 0]), repeat=lin(9, 1, 1, .034, 0, 0)))
    for nm, x in (("right", 1), ("left", -1)):
        body.append(grp(nm + "_stakes", [rod("st", [0, -H / 2 + .012, 0], [0, H / 2 - .012, 0], .0055, W3)], at=r4([x * (Wb + Wt) / 4 - x * .0015, H / 2, 0]), rotate=r4([0, 0, -x * az]), repeat=lin(1, 1, 5, 0, 0, .036)))

    def braid(n, w, d, y, r, c, c2):
        hx, hz = w / 2 - r, d / 2 - r
        rc = .045
        g = grp(n, [rrect("o", [0, 0, 0], w, 2 * r, d, rc + r, c), rrect("i", [0, 0, 0], w - 4 * r, .05, d - 4 * r, rc - r, c, mode="sub")], at=r4([0, y, 0]))
        t = [grp(n + "_fb", [ball("k", [0, 0, 0], r4([.012, 2.1 * r, 2.3 * r]), c2, rotate=[0, 0, 40])], at=r4([0, y, hz]), repeat=lin(int((w - 2 * rc) / .017), 1, 1, .017), mirror="z"),
             grp(n + "_lr", [ball("k", [0, 0, 0], r4([2.3 * r, 2.1 * r, .012]), c2, rotate=[40, 0, 0])], at=r4([hx, y, 0]), repeat=lin(1, 1, int((d - 2 * rc) / .017), 0, 0, .017), mirror="x")]
        return [g, *t]

    body += braid("foot", Wb + .012, Db + .012, .012, .010, W2, W3)
    body += braid("rim", Wt + .010, Dt + .010, H - .004, .011, W1, W3)

    lid = []
    for sgn in (1, -1):
        w = Wt / 2 + .002
        lid.append([rrect("flap", [sgn * (w / 2 + .001), H + .016, 0], w - .002, .024, Dt - .004, .03, W1),
                    grp("rows", [box("row", [0, 0, 0], [.6, .1, .0095], W2)], at=r4([0, H + .016, 0]), repeat=lin(1, 1, 13, 0, 0, .019), mode="seam", blend=.0038),
                    rod("edge_f", [sgn * .012, H + .025, Dt / 2 - .012], [sgn * (w - .028), H + .025, Dt / 2 - .012], .0095, W3),
                    rod("edge_b", [sgn * .012, H + .025, -Dt / 2 + .012], [sgn * (w - .028), H + .025, -Dt / 2 + .012], .0095, W3),
                    rod("edge_o", [sgn * (w - .010), H + .025, Dt / 2 - .030], [sgn * (w - .010), H + .025, -Dt / 2 + .030], .0095, W3),
                    rod("edge_i", [sgn * .012, H + .025, Dt / 2 - .014], [sgn * .012, H + .025, -Dt / 2 + .014], .0080, D1)])
    mid = [rrect("bar", [0, H + .012, 0], .026, .022, Dt - .02, .008, D1)]

    hand = []
    for n, x in (("h1", .060), ("h2", -.060)):
        sx = 1 if x > 0 else -1
        for z in (1, -1):
            zz = z * (Dt / 2 + .007)
            hand.append(spl(f"{n}_{z}", [[x, H - .075, zz, .0095], [x, H + .040, zz * 1.02, .0105], [x + sx * .014, H + .122, zz * .74, .0105], [x + sx * .020, H + .142, 0, .0105]], W3))
            hand.append(torus(f"{n}_wrap{z}", [x, H - .030, zz], .0105, .0045, D1))
    write("picnic_basket", "A willow picnic hamper, empty: tapering woven body, braided rims, two lid flaps and two arched handles.",
          tags("picnic_basket", ["basket", "hamper", "wicker basket"], {"Wicker": "wicker", "Wicker_lid": "wicker", "Wicker_lid_left": "wicker", "Wicker_handle": "wicker"},
               mount="ground", hollow=["Wicker"],
               parts={"lid": hinge(["Wicker_lid"], [0, H + .016, 0], [0, 0, 1]), "lid_left": hinge(["Wicker_lid_left"], [0, H + .016, 0], [0, 0, 1])}),
          [L("Wicker", body + mid, .85), L("Wicker_lid", lid[0], .85), L("Wicker_lid_left", lid[1], .85), L("Wicker_handle", hand, .8)])


# ------------------------------------------------------------------ plate
def plate():
    P, P2 = "#ebe9e3", "#f3f1ec"
    pl = [lat("body", [[.078, 0], [.086, .002], [.094, .0095], [.120, .0165], [.1365, .022], [.1355, .0245]], P),
          lat("well", [[.0001, .0095], [.070, .0097], [.083, .0115], [.093, .0185], [.100, .0215], [.120, .0245], [.137, .030]], P2, mode="sub"),
          torus("rim_bead", [0, .0226, 0], .1345, .0022, P2),
          cyl("foot_hollow", [0, 0, 0], .070, .007, "#dedbd3", mode="sub", round=.3)]
    write("plate", "A white porcelain dinner plate: flat well, a soft step up to a wide sloping rim, a foot ring under it.",
          tags("plate", ["dinner plate", "dish"], {"Porcelain": "porcelain"}), [L("Porcelain", pl, .18)])


# ------------------------------------------------------------------ rolling pin
def rolling_pin():
    Wd, Wd2, Wd3 = "#dcb587", "#d3a976", "#c59a68"
    y = .033

    def turned(n, prof, c, sgn):
        """Lathe lying along X outward from the middle; prof = [radius, distance]."""
        a, b = prof[0][1], prof[-1][1]; m = (a + b) / 2
        return grp(n, [lathe("l", [0, 0, 0], [r4([r, d - m]) for r, d in prof], c)], at=r4([sgn * m, y, 0]), rotate=[0, 0, -90 * sgn])

    barrel = [cyl("barrel", [0, y, 0], .033, .260, Wd, axis="x", round=.12),
              cyl("sink", [.130, y, 0], .019, .012, Wd3, axis="x", mode="sub", mirror="x")]
    hand = [turned(f"handle{s}", [[.0140, .118], [.0130, .140], [.0122, .150], [.0165, .168], [.0200, .187], [.0185, .204], [.0110, .213], [.0001, .215]], Wd2, s) for s in (1, -1)]
    write("rolling_pin", "A beech rolling pin: a smooth barrel turning on two waisted handles.",
          tags("rolling_pin", ["dough roller", "pin"], {"Wood": "lumber", "Wood_barrel": "lumber"}, mount="held",
               parts={"barrel": hinge(["Wood_barrel"], [0, y, 0], [1, 0, 0], "spin")}),
          [L("Wood", hand, .55), L("Wood_barrel", barrel, .55)])


ALL = [cutting_board, drinking_glass, egg_carton, food_processor, fork, fruit_bowl, frying_pan, glass_jar, grater, kettle, ladle,
       measuring_cup, mixing_bowl, oven_mitt, paper_cup, pepper_mill, picnic_basket, plate, rolling_pin, spoon]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
