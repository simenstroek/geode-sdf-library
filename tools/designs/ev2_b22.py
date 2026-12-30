"""EV2 b22: tools and desk things, real size, in metres.
Usage: python tools/designs/ev2_b22.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, horn

TOOLS = ROOT / "everyday/props/tools"
r4 = lambda v: [round(float(q), 5) for q in v]
STEEL, STEEL2, CHROME, DARK = "#b9bec3", "#8f959c", "#d4d8dc", "#3a3d41"
BLACK, BLACK2 = "#222427", "#303337"
GOLD, BRASS = "#d9ac48", "#c29a4b"


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r4(a), "to": r4(b), "radius": round(r, 5), "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, radius=None, **k):
    return {"name": n, "points": [r4([*p[:3], p[3] if len(p) > 3 else radius]) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def taper(n, a, b, r1, r2, c, **k):
    """Cone from a (radius r1) to b (radius r2): a turned two-point profile (a cylinder has no cone)."""
    v = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(q * q for q in v)); v = [q / l for q in v]
    rx, rz = math.degrees(math.asin(max(-1, min(1, v[2])))), math.degrees(math.atan2(-v[0], v[1]))
    return grp(n, [lathe("cone", [0, 0, 0], [r4([r1, -l / 2]), r4([r2, l / 2])], c)], at=r4([(p + q) / 2 for p, q in zip(a, b)]), rotate=r4([rx, 0, rz]), **k)


def rbox(n, at, size, c, r, **k):
    return box(n, r4(at), r4(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def torus(n, at, R, r, c, **k):
    """Flat ring with a round section: a bulging turned disc minus a turned waisted core."""
    hs = [-.999, -.87, -.5, 0, .5, .87, .999]
    out = [r4([R + r * math.sqrt(1 - h * h), h * r]) for h in hs]
    inn = [r4([R - r * math.sqrt(1 - h * h), h * r]) for h in hs]
    return grp(n, [lathe("ring", [0, 0, 0], [r4([R, -r])] + out + [r4([R, r])], c),
                   lathe("bore", [0, 0, 0], [r4([R, -r * 1.3])] + inn + [r4([R, r * 1.3])], c, mode="sub")], at=r4(at), **k)


def poly(n, pts, y0, y1, c, **k):
    """Convex outline [(x, z)] extruded from y0 to y1: a block with one cut per edge."""
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    cx, cz = sum(xs) / len(pts), sum(zs) / len(pts)
    W = 2 * max(max(xs) - min(xs), max(zs) - min(zs))
    kids = [box("block", r4([(max(xs) + min(xs)) / 2, (y0 + y1) / 2, (max(zs) + min(zs)) / 2]), r4([max(xs) - min(xs), y1 - y0, max(zs) - min(zs)]), c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
        dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz); nx, nz = dz / l, -dx / l
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if (mx - cx) * nx + (mz - cz) * nz < 0: nx, nz = -nx, -nz
        kids.append(box(f"edge{i}", r4([mx + nx * W / 2, (y0 + y1) / 2, mz + nz * W / 2]), r4([2 * W, (y1 - y0) * 3, W]), c, mode="sub", rotate=r4([0, math.degrees(math.atan2(-dz, dx)), 0])))
    return grp(n, kids, **k)


def scaled(sh, f):
    """Copy of a shape with every length times f."""
    o = dict(sh)
    for key in ("at", "from", "to", "size"):
        if key in o: o[key] = r4([q * f for q in o[key]]) if isinstance(o[key], list) else o[key] * f
    for key in ("radius", "blend"):
        if key in o: o[key] = round(o[key] * f, 5)
    if "points" in o: o["points"] = [r4([q * f for q in p]) for p in o["points"]] if isinstance(o["points"], list) else o["points"]
    if "profile" in o: o["profile"] = [r4([q * f for q in p]) for p in o["profile"]]
    if "repeat" in o:
        rp = dict(o["repeat"])
        if "steps" in rp: rp["steps"] = r4([q * f for q in rp["steps"]])
        if "radius" in rp: rp["radius"] = round(rp["radius"] * f, 5)
        o["repeat"] = rp
    if "children" in o: o["children"] = [scaled(c, f) for c in o["children"]]
    return o


def fine(n, kids, f=10, **k):
    """Small splines: built f times larger in a group scaled back, so none is held at the 1 cm minimum."""
    return grp(n, [scaled(c, f) for c in kids], size=round(1 / f, 5), **k)


def tags(is_, aka, mats, mount="surface", setting=("home",), hollow=(), parts=None, sockets=None):
    lay = {n: {"material": m} for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if not aka: del t["aka"]
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    return t


def write(name, about, tg, layers, cand="c01"):
    d = TOOLS / name; p = d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(name, cand, "written")


def hinge(layers, pivot, axis):
    return {"layers": layers, "joint": "hinge", "pivot": r4(pivot), "axis": axis}


def loose(layers):
    return {"layers": layers, "joint": "loose"}


# ------------------------------------------------------------------ corkboard
def corkboard():
    OAK, OAK2, CORK, CORK2 = "#ecc188", "#d6a56d", "#d5a06c", "#c08a58"
    W, H, fw, d = .9, .65, .042, .028
    frame = [rbox("rail", [0, H / 2, 0], [W, H, d], OAK, .006),
             box("window", [0, H / 2, .01], [W - 2 * fw, H - 2 * fw, .04], OAK2, mode="sub"),
             box("lip", [0, H / 2, .014], [W - 2 * fw + .016, H - 2 * fw + .016, .008], OAK2, mode="sub")]
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        frame.append(box(f"mitre{i}", [sx * (W / 2 - fw / 2), H / 2 + sy * (H / 2 - fw / 2), .014], [fw * 1.45, .0018, .006], "#8d6238", mode="sub", rotate=[0, 0, 45 * sx * sy]))
    cork = [box("panel", [0, H / 2, -.0005], [W - 2 * fw + .012, H - 2 * fw + .012, .017], CORK)]
    zf = .008
    for i, (x, y, s) in enumerate(((-.31, .08, .03), (-.12, -.14, .016), (.2, -.17, .022), (.05, .17, .014), (-.2, .15, .012), (.33, -.19, .014), (-.02, -.02, .02))):
        cork.append(ball(f"fleck{i}", r4([x, H / 2 + y, zf - .0016]), [s, s * .6, .004], CORK2))
    pins, needles = [], []
    for i, (x, y, c, c2, tilt) in enumerate((( -.3, .16, "#2660c4", "#3c78dc", -18), (.09, .17, "#cf2f2a", "#e4453c", 20), (.28, .18, "#edc01c", "#f8d440", -14),
                                             (.18, .04, "#239445", "#36ad5a", 24), (.29, -.07, "#e87f18", "#f79a30", -22))):
        at = [x, H / 2 + y, zf]
        pins.append(grp(f"pin{i}", [lathe("head", [0, 0, .026], [[0, -.014], [.0145, -.0139], [.0145, -.0095], [.0085, -.005], [.0075, .002], [.0115, .0085], [.0115, .0125], [0, .014]], c),
                                    cyl("top", [0, .0, .0395], .0075, .003, c2, axis="z", round=.4)] if False else
                        [grp("h", [lathe("head", [0, 0, 0], [[0, -.014], [.0145, -.0139], [.0145, -.0095], [.0085, -.005], [.0075, .002], [.0115, .0085], [.0115, .0125], [0, .014]], c)], at=[0, 0, .022], rotate=[90, 0, 0])],
                        at=r4(at), rotate=[tilt * .5, tilt, 0], size=1.3))
        needles.append(grp(f"needle{i}", [rod("n", [0, 0, -.004], [0, 0, .012], .0028, CHROME, round=.2)], at=r4(at), rotate=[tilt * .5, tilt, 0]))
    t = tags("corkboard", ["bulletin board", "pin board", "notice board", "cork board"], {"Wood": "oak", "Cork": "cork", "Plastic_pins": "plastic", "Steel_pins": "steel"}, "wall",
             ("home", "office"), parts={"pins": loose(["Plastic_pins", "Steel_pins"])})
    write("corkboard", "Corkboard in a mitred oak frame with five coloured push pins stuck in it.", t,
          [L("Wood", frame, .55), L("Cork", cork, .95), L("Plastic_pins", pins, .35), L("Steel_pins", needles, .3, .9)])


# ------------------------------------------------------------------ diploma
def diploma():
    PAP, PAP2, PAP3, RED, RED2 = "#efe4c6", "#e3d3ab", "#d9c79c", "#b81d22", "#981419"
    ln, R = .31, .027
    y = R
    tube = lambda n, ro, ri, l, c: grp(n, [cyl("o", [0, y, 0], ro, l, c, axis="x", round=.04), cyl("i", [0, y, 0], ri, l + .02, PAP3, axis="x", mode="sub")])
    paper = [tube("outer", R, R - .0045, ln, PAP), tube("turn2", R - .0075, R - .0115, ln - .006, PAP2), tube("turn3", R - .0145, R - .0185, ln - .012, PAP),
             box("join1", [0, y - R + .006, 0], [ln - .006, .0055, .006], PAP2), box("join2", [0, y, R - .013], [ln - .012, .006, .0055], PAP2),
             box("edge", r4([0, y + (R - .0006) * math.cos(1.05), (R - .0006) * math.sin(1.05)]), [ln, .0024, .012], PAP2, rotate=[60, 0, 0])]
    silk = [grp("band", [cyl("o", [0, y, 0], R + .0022, .022, RED, axis="x", round=.15), cyl("i", [0, y, 0], R - .001, .04, RED2, axis="x", mode="sub")])]
    top = y + R + .002
    knot = [rbox("knot", [0, top + .002, .006], [.018, .012, .018], RED2, .006)]
    for s in (1, -1):
        knot.append(grp(f"loop{s}", [cyl("o", [0, 0, 0], .5, 1, RED), cyl("i", [0, 0, 0], .5, 2, RED2, mode="sub")] and
                        [grp("ring", [S("cylinder", "o", [0, 0, 0], [.05, .017, .032], RED, round=.25), S("cylinder", "i", [.002, 0, 0], [.034, .04, .014], RED2, mode="sub")], rotate=[90, 0, 0])],
                        at=r4([s * .027, top + .009, .0]), rotate=[14, -20 * s, 22 * s]))
    tails = []
    for i, (s, x1, x2) in enumerate(((-1, -.02, -.052), (1, .022, .046))):
        p = [(s * .004, top + .002, .008), (x1, y + .022, .026), ((x1 + x2) / 2, y - .002, .034), (x2, .0035, .062)]
        for j, (a, b) in enumerate(zip(p, p[1:])):
            v = [q - w for w, q in zip(a, b)]; l = math.sqrt(sum(q * q for q in v))
            pitch = math.degrees(math.atan2(-v[1], math.hypot(v[0], v[2]))); yaw = math.degrees(math.atan2(v[0], v[2]))
            kids = [box("s", [0, 0, 0], r4([.018, .0036, l + .006]), RED if j != 1 else RED2)]
            if j == 2: kids.append(box("notch", r4([0, 0, l / 2 + .007]), [.013, .02, .013], RED2, mode="sub", rotate=[0, 45, 0]))
            tails.append(grp(f"tail{i}{j}", [grp("p", kids, rotate=r4([pitch, 0, 0]))], at=r4([(q + w) / 2 for q, w in zip(a, b)]), rotate=r4([0, yaw, 0])))
    t = tags("diploma", ["scroll", "certificate", "degree", "rolled paper"], {"Paper": "paper", "Cloth": "silk"}, "surface", ("school",), parts={"ribbon": loose(["Cloth"])})
    write("diploma", "Rolled diploma: a cream paper roll with its turns showing at both ends, tied with a red silk ribbon in a bow with two notched tails.", t,
          [L("Paper", paper, .85), L("Cloth", silk + knot + tails, .45)])


# ------------------------------------------------------------------ drill
def drill():
    Y, Y2 = "#ffc71c", "#e8ac10"
    yb = .198
    body = [rod("motor", [-.022, yb, 0], [.088, yb, 0], .038, Y, round=.45),
            rbox("spine", [.004, yb - .02, 0], [.07, .04, .05], Y, .014),
            rod("nose", [-.04, yb, 0], [-.018, yb, 0], .036, Y, round=.15),
            rbox("chin", [-.006, .163, 0], [.052, .034, .034], Y, .01),
            box("vent", [.064, yb, 0], [.005, .044, .1], BLACK, mode="sub", repeat=lin(3, 1, 1, .011, 0, 0)),
            box("panel", [.02, yb + .004, 0], [.075, .0025, .1], Y2, mode="sub"),
            grp("fill", [rod("core", [-.02, yb, 0], [.082, yb, 0], .031, BLACK, round=.3)])]
    stripe = [rbox("badge", [.012, yb - .012, .0], [.04, .008, .078], BLACK2, .003),
              rbox("top", [.022, yb + .037, 0], [.045, .007, .018], BLACK, .003),
              rbox("rear", [.092, yb, 0], [.008, .036, .036], BLACK, .004)]
    grip = [spl("grip", [(.04, .058, 0, .02), (.028, .098, 0, .0165), (.016, .14, 0, .018), (.008, .178, 0, .021)], BLACK2),
            rbox("foot", [.038, .058, 0], [.074, .034, .052], BLACK2, .012),
            rbox("trigger_guard", [.006, .166, 0], [.038, .02, .03], BLACK2, .008)]
    collar = [rod("gear", [-.07, yb, 0], [-.038, yb, 0], .033, BLACK, round=.12),
              grp("ribs", [box("rib", [0, .033, 0], [.022, .004, .006], BLACK2)], at=[-.054, yb, 0], repeat=rad(14, 0, "x")),
              rod("ring", [-.041, yb, 0], [-.036, yb, 0], .0355, DARK, round=.3)]
    chuck = [rod("sleeve", [-.103, yb, 0], [-.068, yb, 0], .025, BLACK, round=.2),
             grp("knurl", [box("k", [0, .025, 0], [.02, .003, .004], BLACK2)], at=[-.086, yb, 0], repeat=rad(16, 0, "x"))]
    metal = [rod("collet", [-.115, yb, 0], [-.1, yb, 0], .0195, STEEL, round=.2),
             rod("jaws", [-.129, yb, 0], [-.113, yb, 0], .007, STEEL2, round=.2),
             rod("bit", [-.17, yb, 0], [-.126, yb, 0], .0045, CHROME, round=.2),
             taper("point", [-.169, yb, 0], [-.182, yb, 0], .0045, .0004, STEEL2)]
    trig = [rbox("trigger", [-.012, .148, 0], [.018, .03, .018], BLACK, .007, rotate=[0, 0, -12])]
    pack = [rbox("pack", [.035, .024, 0], [.115, .046, .076], BLACK, .01),
            rbox("top_plate", [.046, .047, 0], [.07, .012, .066], BLACK2, .005)]
    packy = [rbox("front", [-.014, .03, 0], [.026, .04, .08], Y, .009),
             rbox("stripe", [.045, .02, 0], [.074, .012, .079], Y, .003),
             rbox("catch", [.06, .046, .030], [.022, .012, .014], Y, .004)]
    t = tags("drill", ["power drill", "cordless drill", "electric drill", "screwdriver"],
             {"Plastic": "plastic", "Rubber": "rubber", "Plastic_chuck": "plastic", "Steel_chuck": "steel", "Plastic_trigger": "plastic", "Plastic_battery": "plastic"}, "surface", ("workshop",),
             parts={"chuck": {"layers": ["Plastic_chuck", "Steel_chuck"], "joint": "spin", "pivot": [-.1, yb, 0], "axis": [1, 0, 0]},
                    "trigger": {"layers": ["Plastic_trigger"], "joint": "slide", "pivot": [-.012, .148, 0], "axis": [1, 0, 0]}, "battery": loose(["Plastic_battery"])})
    write("drill", "Cordless power drill standing on its battery: yellow motor housing with vents, black ribbed gear collar and chuck with a steel bit, rubber grip and trigger.", t,
          [L("Plastic", body + stripe + collar, .4), L("Rubber", grip, .85), L("Plastic_chuck", chuck, .45), L("Steel_chuck", metal, .28, .9), L("Plastic_trigger", trig, .4), L("Plastic_battery", pack + packy, .45)])


# ------------------------------------------------------------------ envelope
def envelope():
    P, P2, P3, W1, W2 = "#f4ecd6", "#ece2c8", "#bfae88", "#8e1c1e", "#73151a"
    w, d = .22, .156
    a, b = w / 2, d / 2
    paper = [rbox("body", [0, .0025, 0], [w, .005, d], P, .002),
             poly("bottom_flap_shadow", [(-a + .003, b - .002), (a - .003, b - .002), (0, -.014)], .004, .0056, P3),
             poly("bottom_flap", [(-a + .006, b - .002), (a - .006, b - .002), (0, -.011)], .004, .0062, P2),
             poly("flap_shadow", [(-a, -b), (a, -b), (.008, .018), (-.008, .018)], .004, .007, P3),
             poly("flap", [(-a + .0035, -b), (a - .0035, -b), (.007, .0158), (-.007, .0158)], .004, .0078, P)]
    z = .016
    wax = [cyl("seal", [0, .0092, z], .023, .0054, W1, round=.5),
           grp("drips", [ball("drip", [0, 0, 0], [.014, .0054, .012], W1, blend=.003)], at=[-.015, .0088, z + .012]),
           ball("drip2", [.019, .0088, z - .008], [.014, .0052, .014], W1, blend=.003),
           ball("drip3", [.01, .0088, z + .019], [.016, .0052, .012], W1, blend=.003),
           cyl("press", [0, .012, z], .0165, .003, W2, mode="sub", round=.2),
           cyl("boss", [0, .0108, z], .011, .0028, W1, round=.5),
           grp("petals", [ball("petal", [0, 0, .0062], [.0045, .0024, .0075], W2)], at=[0, .0124, z], repeat=rad(6, 0)),
           ball("eye", [0, .0124, z], [.0046, .0028, .0046], W1)]
    t = tags("envelope", ["letter", "mail", "sealed letter", "invitation"], {"Paper": "paper", "Wax": "wax"}, "surface", ("home", "office"))
    write("envelope", "Cream envelope lying face down, its pointed flap closed with a round red wax seal.", t, [L("Paper", paper, .85), L("Wax", wax, .35)])


# ------------------------------------------------------------------ fountain pen
def fountain_pen():
    M, M2, BK = "#6b1f26", "#631f25", "#1b1b1e"
    y = .0078
    plastic = [rod("section", [-.048, y, 0], [-.022, y, 0], .0051, BK, round=.3),
               rod("lip", [-.049, y, 0], [-.0455, y, 0], .0056, BK, round=.3),
               rod("barrel", [-.022, y, 0], [.012, y, 0], .0068, M, round=.1),
               rod("cap", [.012, y, 0], [.067, y, 0], .0076, M, round=.1),
               rod("finial", [.064, y, 0], [.076, y, 0], .0071, BK, round=.7)]
    gold = [rod("ring", [-.0235, y, 0], [-.0205, y, 0], .0071, GOLD),
            rod("band1", [.0115, y, 0], [.0165, y, 0], .0082, GOLD),
            rod("band2", [.0185, y, 0], [.0205, y, 0], .0081, GOLD),
            rod("crown", [.0635, y, 0], [.0655, y, 0], .0079, GOLD),
            rbox("clip_root", [.0605, y + .0078, 0], [.008, .0032, .005], GOLD, .001),
            rbox("clip", [.043, y + .0093, 0], [.04, .0022, .0038], GOLD, .001),
            ball("clip_tip", [.023, y + .0089, 0], [.0065, .0034, .0048], GOLD),
            grp("nib", [rod("feed_shell", [-.046, y, 0], [-.0505, y, 0], .0049, GOLD, round=.2),
                        poly("blade", [(-.049, -.0052), (-.059, -.0068), (-.076, -.0006), (-.076, .0006), (-.059, .0068), (-.049, .0052)], y - .0004, y + .0032, GOLD),
                        box("slit", [-.068, y + .002, 0], [.015, .006, .0006], "#6d5320", mode="sub"),
                        cyl("breather", [-.0605, y + .002, 0], .0011, .008, "#6d5320", mode="sub")]),
            taper("feed", [-.049, y - .0022, 0], [-.067, y - .001, 0], .0027, .0008, BK)]
    feed = gold.pop()
    plastic.append(feed)
    t = tags("fountain_pen", ["ink pen", "nib pen", "writing pen", "pen"], {"Plastic": "plastic", "Gold": "gold"}, "surface", ("office",))
    write("fountain_pen", "Fountain pen lying uncapped with the cap posted on its end: maroon barrel, black grip section, gold rings, clip and pointed nib.", t,
          [L("Plastic", plastic, .15), L("Gold", gold, .22, 1)])


# ------------------------------------------------------------------ garden hose
def garden_hose():
    G, G2, G3 = "#279467", "#36a878", "#1b7250"
    r = .0128
    hose = []
    for i, (x, y, z, R, c) in enumerate(((0, 0, 0, .215, G), (.003, 0, -.002, .187, G3), (-.002, 0, .002, .161, G2),
                                         (-.006, 1, .004, .207, G2), (.006, 1, -.003, .178, G), (.003, 2, -.004, .216, G3), (-.004, 2, .002, .188, G2),
                                         (.008, 3, .003, .202, G), (-.008, 3, -.004, .174, G3), (.001, 4, -.002, .192, G2))):
        hose.append(torus(f"coil{i}", [x, r + .0008 + y * .0228, z], R, r, c, rotate=[[0, .2, -.25, .3, -.2][y], 0, [.1, -.2, .2, -.25, .25][y]]))
    hose.append(spl("lead", [(-.19, .0135, .10), (-.075, .0135, .212), (.04, .0135, .25), (.128, .0145, .262)], G2, r))
    hose.append(spl("top_end", [(.13, .102, -.14), (.172, .098, -.085), (.19, .092, -.02)], G, r))
    d = (.97, 0, .12)
    at = lambda s: (.128 + d[0] * s, .019, .262 + d[2] * s)
    brass = [rod("crimp", at(-.004), at(.022), .0155, BRASS, round=.2),
             rod("nut", at(.022), at(.046), .019, "#d4ad5c", round=.15),
             rod("neck", at(.044), at(.056), .0135, BRASS, round=.1),
             rod("mouth", at(.054), at(.074), .019, "#d4ad5c", round=.15),
             rod("bore", at(.062), at(.09), .0115, "#4a3a18", mode="sub", round=0),
             rod("ferrule", (.174, .098, -.082), (.185, .095, -.048), .0147, BRASS, round=.2)]
    t = tags("garden_hose", ["hose", "water hose", "hosepipe", "coiled hose"], {"Rubber": "rubber", "Brass": "brass"}, "ground", ("garden",),
             sockets={"spout": {"for": "water", "at": r4(at(.074)), "dir": r4(d), "size": .022}})
    write("garden_hose", "Green garden hose coiled in a stack on the ground, one end led out to a brass coupling.", t, [L("Rubber", hose, .4), L("Brass", brass, .3, .9)])


# ------------------------------------------------------------------ crossed halves (shears, scissors, pliers)
def half(n, kids, s, ang):
    return grp(n, kids, rotate=[0, -s * ang, 0])


def garden_shears():
    WOOD, WOOD2 = "#c99257", "#b47f48"
    ang = 10
    lay = {}
    for s, key, y in ((1, "a", .016), (-1, "b", .0215)):
        blade = poly("blade", [(-.02, -s * .016), (-.012, s * .023), (.06, s * .033), (.27, s * .005), (.268, -s * .0005), (.0, -s * .015)], y - .0035, y + .0035, STEEL)
        bevel = poly("bevel", [(.028, -s * .0155), (.262, -s * .001), (.248, s * .006), (.05, -s * .001)], y - .001, y + .0042, CHROME)
        tang = [rod("tang", (-.005, y, s * .002), (-.085, y, -s * .034), .008, STEEL2, round=.4),
                rod("shank", (-.08, y, -s * .032), (-.13, .019, -s * .05), .0085, STEEL2, round=.4),
                cyl("boss", [0, y, 0], .019, .0075, STEEL2, round=.25)]
        steel = [blade, bevel] + tang
        a, b = (-.135, .0195, -s * .052), (-.30, .019, -s * .098)
        u = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(q * q for q in u)); u = [q / l for q in u]
        P = lambda t: [p + q * t for p, q in zip(a, u)]
        steel.append(rod("ferrule", P(-.014), P(.016), .0172, CHROME, round=.15))
        steel.append(rod("ferrule_ring", P(.011), P(.016), .0185, STEEL2, round=.3))
        wood = [spl("grip", [(*P(.014), .018), (*P(.06), .0174), (*P(.115), .0205), (*P(.162), .0222)], WOOD),
                ball("butt", r4(P(.165)), .045, WOOD2)]
        if s == -1:
            steel += [cyl("washer", [0, .027, 0], .0125, .004, CHROME, round=.3), cyl("screw", [0, .0295, 0], .0072, .005, DARK, round=.4)]
        lay[key] = (half("steel", steel, s, ang), half("wood", wood, s, ang))
    t = tags("garden_shears", ["hedge shears", "shears", "hedge clippers", "pruning shears"], {"Steel": "steel", "Wood": "lumber", "Steel_blade": "steel", "Wood_blade": "lumber"}, "surface",
             ("garden",), parts={"blade": hinge(["Steel_blade", "Wood_blade"], [0, .019, 0], [0, 1, 0])})
    write("garden_shears", "Hedge shears lying open: two long pointed steel blades on a pivot screw, chrome ferrules and two rounded wooden handles.", t,
          [L("Steel", [lay["a"][0]], .32, .85), L("Wood", [lay["a"][1]], .5), L("Steel_blade", [lay["b"][0]], .32, .85), L("Wood_blade", [lay["b"][1]], .5)])


def scissors():
    BK = "#2b2d32"
    ang = 9
    lay = {}
    for s, key, y in ((1, "a", .0056), (-1, "b", .0082)):
        blade = poly("blade", [(-.014, -s * .006), (-.008, s * .0085), (.018, s * .0105), (.108, s * .0006), (.107, -s * .0008), (.0, -s * .0062)], y - .0019, y + .0019, STEEL)
        edge = poly("bevel", [(.012, -s * .0062), (.104, -s * .0008), (.096, s * .0016), (.016, -s * .0008)], y - .0005, y + .0023, CHROME)
        steel = [blade, edge, cyl("boss", [0, y, 0], .0095, .0038, STEEL, round=.3),
                 poly("tang", [(.002, s * .007), (-.036, -s * .006), (-.036, -s * .019), (.002, -s * .006)], y - .0019, y + .0019, STEEL)]
        if s == -1: steel += [cyl("screw", [0, .0108, 0], .0052, .0028, CHROME, round=.4), box("slot", [0, .0126, 0], [.0075, .0016, .0016], DARK, mode="sub")]
        z = -s
        loop = [spl("neck", [(-.028, .0068, z * .012, .006), (-.046, .0068, z * .02, .005), (-.058, .0068, z * .026, .0052)], BK),
                spl("loop", [(-.058, .0068, z * .026, .0052), (-.076, .0068, z * .012, .0052), (-.104, .0068, z * .018, .0056), (-.114, .0068, z * .042, .006),
                             (-.098, .0068, z * .063, .0062), (-.07, .0068, z * .054, .0058), (-.057, .0068, z * .028, .0052)], BK),
                rod("socket", (-.028, .0068, z * .012), (-.045, .0068, z * .02), .0064, BK, round=.5)]
        lay[key] = (half("steel", steel, s, ang), half("plastic", [fine("handle", loop)], s, ang))
    t = tags("scissors", ["shears", "pair of scissors", "craft scissors"], {"Steel": "steel", "Plastic": "plastic", "Steel_blade": "steel", "Plastic_blade": "plastic"}, "surface",
             ("home", "office"), parts={"blade": hinge(["Steel_blade", "Plastic_blade"], [0, .007, 0], [0, 1, 0])})
    write("scissors", "Pair of scissors lying slightly open: pointed steel blades on a screw, two black plastic finger loops.", t,
          [L("Steel", [lay["a"][0]], .25, .9), L("Plastic", [lay["a"][1]], .35), L("Steel_blade", [lay["b"][0]], .25, .9), L("Plastic_blade", [lay["b"][1]], .35)])


def pliers():
    BL, BL2 = "#1f4694", "#2a55a8"
    ang = 7
    y = .0085
    lay = {}
    for s, key, dy in ((1, "a", -.0007), (-1, "b", .0007)):
        yy = y + dy
        jaw = [poly("jaw", [(-.012, s * .002), (.004, s * .0165), (.03, s * .015), (.058, s * .0075), (.062, s * .0045), (.06, s * .0009), (.004, -s * .008), (-.012, -s * .007)], yy - .005, yy + .005, STEEL),
               cyl("mouth", [.021, yy, 0], .0062, .03, DARK, mode="sub"),
               box("teeth", [.0465, yy, 0], [.0016, .02, .0036], DARK, mode="sub", repeat=lin(6, 1, 1, .0042, 0, 0)),
               cyl("boss", [0, yy, 0], .0165, .01, STEEL, round=.2),
               rod("neck", (-.006, yy, -s * .003), (-.036, y, -s * .018), .0062, STEEL2, round=.3),
               rod("tail", (-.03, y, -s * .015), (-.055, y, -s * .025), .005, STEEL2, round=.3)]
        if s == -1:
            jaw += [cyl("rivet_ring", [0, yy + .0052, 0], .0085, .0022, CHROME, round=.4), cyl("rivet", [0, yy + .0066, 0], .0052, .003, STEEL2, round=.5)]
        z = -s
        grip = [spl("grip", [(-.034, y, z * .0175, .0068), (-.066, y, z * .03, .0082), (-.102, y, z * .03, .0075), (-.14, y, z * .019, .0078)], BL),
                spl("thumb", [(-.035, y, z * .02, .0068), (-.046, y, z * .027, .0072)], BL2)]
        lay[key] = (half("steel", jaw, s, ang), half("rubber", [fine("g", grip)], s, ang))
    t = tags("pliers", ["combination pliers", "pincers", "gripping tool"], {"Steel": "steel", "Rubber": "rubber", "Steel_jaw": "steel", "Rubber_jaw": "rubber"}, "surface",
             ("workshop",), parts={"jaw": hinge(["Steel_jaw", "Rubber_jaw"], [0, y, 0], [0, 1, 0])})
    write("pliers", "Combination pliers lying slightly open: toothed steel jaws with a round gripping mouth, a riveted pivot and two curved blue grips.", t,
          [L("Steel", [lay["a"][0]], .35, .85), L("Rubber", [lay["a"][1]], .6), L("Steel_jaw", [lay["b"][0]], .35, .85), L("Rubber_jaw", [lay["b"][1]], .6)])


# ------------------------------------------------------------------ hammer
def hammer():
    WOOD, WOOD2 = "#c8904f", "#a8743c"
    y = .019
    hx = .13
    wood = [spl("handle", [(-.172, .019, 0, .0188), (-.11, .019, .003, .0148), (.0, .019, -.001, .0128), (hx - .022, .019, 0, .0142)], WOOD),
            box("flat_end", [-.2, y, 0], [.04, .08, .08], WOOD2, mode="sub"),
            rod("into_head", (hx - .03, y, 0), (hx + .005, y, 0), .0125, WOOD, round=.2),
            box("wedge", [hx + .012, .037, 0], [.022, .006, .01], WOOD2)]
    head = [rbox("eye", [hx, y, 0], [.034, .036, .044], STEEL, .007),
            rbox("cheek", [hx - .016, y, 0], [.02, .033, .03], STEEL, .007),
            rod("neck", (hx, y, .015), (hx, y, .048), .0125, STEEL, round=.15),
            rod("poll", (hx, y, .044), (hx, y, .054), .0145, STEEL, round=.3),
            rod("face_ring", (hx, y, .054), (hx, y, .059), .0125, STEEL2, round=.1),
            rod("face", (hx, y, .058), (hx, y, .076), .0175, CHROME, round=.22),
            box("top_hole", [hx + .0005, .0385, 0], [.02, .006, .012], STEEL2, mode="sub")]
    R = .07
    claws = [grp(f"claw{i}", [horn("prong", [0, 0, 0], R, .0055, .027, -68, 6, .0125, STEEL)], at=r4([hx + .016 - R, yy, -.016]), rotate=[90, 0, 0]) for i, yy in enumerate((.0095, .0285))]
    t = tags("hammer", ["claw hammer", "mallet", "tool"], {"Wood": "lumber", "Steel": "steel"}, "surface", ("workshop",))
    write("hammer", "Claw hammer lying on its side: forged steel head with a round striking face and a curved split claw, on a shaped wooden handle.", t,
          [L("Wood", wood, .5), L("Steel", [grp("head", head + claws, at=r4([hx * -.42, y * -.42, 0]), size=1.42)], .36, .85)])


# ------------------------------------------------------------------ ladder
def beam(n, a, b, w, d, c, r=.006):
    v = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(x * x for x in v))
    return rbox(n, [(p + q) / 2 for p, q in zip(a, b)], [w, l, d], c, r, rotate=r4([math.degrees(math.atan2(v[2], v[1])), 0, -math.degrees(math.atan2(v[0], v[1]))]))


def ladder():
    A, A2, A3, RB = "#d8dce0", "#bfc4c9", "#e6e9ec", "#4a4d52"
    Ht = 2.18
    xf = lambda y: .42 - .19 * y / Ht
    zf = lambda y: .47 - .42 * y / Ht
    zb = lambda y: -.56 + .48 * y / Ht
    front, back, feet, feetb = [], [], [], []
    for i, s in enumerate((1, -1)):
        front.append(beam(f"rail{i}", (s * xf(.03), .03, zf(.03)), (s * xf(Ht), Ht, zf(Ht)), .045, .1, A))
        back.append(beam(f"rear{i}", (s * xf(.03), .03, zb(.03)), (s * xf(Ht), Ht - .01, zb(Ht)), .04, .06, A2))
        feet.append(rbox(f"foot{i}", [s * xf(.03), .026, zf(.03)], [.052, .052, .115], RB, .012))
        feetb.append(rbox(f"footb{i}", [s * xf(.03), .026, zb(.03)], [.05, .052, .08], RB, .012))
    for i in range(5):
        y = .36 + .36 * i
        front.append(rbox(f"step{i}", [0, y, zf(y)], [2 * xf(y) + .01, .046, .125], A3, .006))
        front.append(box(f"groove{i}", [0, y + .023, zf(y)], [2 * xf(y) - .06, .006, .014], A2, mode="sub", repeat=lin(1, 1, 3, 0, 0, .028)))
        front.append(cyl(f"rivet{i}", [xf(y) + .016, y, zf(y)], .011, .008, DARK, axis="x", round=.4, mirror="x"))
    for i, y in enumerate((.55, 1.2, 1.8)):
        back.append(rbox(f"brace{i}", [0, y, zb(y)], [2 * xf(y) + .01, .055, .022], A2, .005))
    for i, y in enumerate((.3,)):
        back.append(rod(f"diag{i}", (-xf(y), y - .2, zb(y - .2)), (-xf(y) + .2, y + .23, zb(y + .23)), .011, A2))
        back.append(rod(f"diag2{i}", (xf(y), y - .2, zb(y - .2)), (xf(y) - .2, y + .23, zb(y + .23)), .011, A2))
    for i, s in enumerate((1, -1)):
        y = 1.0
        x = s * (xf(y) + .006)
        front.append(rod(f"spread{i}a", (x, y, zf(y)), (x, y - .035, (zf(y) + zb(y)) / 2), .011, A2))
        front.append(rod(f"spread{i}b", (x, y - .035, (zf(y) + zb(y)) / 2), (x, y, zb(y)), .011, A2))
        front.append(cyl(f"pin{i}", [x, y - .035, (zf(y) + zb(y)) / 2], .017, .03, DARK, axis="x", round=.3))
    front += [rbox("cap", [0, Ht + .03, -.012], [.54, .08, .2], A3, .016),
              box("tray", [0, Ht + .072, -.012], [.4, .018, .12], A2, mode="sub"),
              grp("hinges", [rbox("h", [.245, Ht - .012, -.035], [.04, .075, .14], A2, .01), cyl("p", [.268, Ht - .012, -.05], .016, .012, DARK, axis="x", round=.4)], mirror="x")]
    t = tags("ladder", ["step ladder", "stepladder", "folding ladder"], {"Aluminium": "aluminium", "Rubber": "rubber", "Aluminium_back": "aluminium", "Rubber_back": "rubber"}, "ground",
             ("home", "workshop"), parts={"back": hinge(["Aluminium_back", "Rubber_back"], [0, Ht - .02, -.06], [1, 0, 0])})
    write("ladder", "Aluminium step ladder standing open: five ribbed treads between two rails, a braced rear frame hinged under the top cap, side spreaders and rubber feet.", t,
          [L("Aluminium", front, .42, .75), L("Rubber", feet, .85), L("Aluminium_back", back, .42, .75), L("Rubber_back", feetb, .85)])


# ------------------------------------------------------------------ nail
def nail():
    A, B = (-.046, .0022, 0), (.042, .0098, 0)
    v = [q - p for p, q in zip(A, B)]; l = math.sqrt(sum(q * q for q in v)); u = [q / l for q in v]
    P = lambda t: [p + q * t for p, q in zip(A, u)]
    tilt = math.degrees(math.atan2(v[1], v[0]))
    r = .0034
    sh = [taper("point", P(.016), P(-.003), r, .0002, "#b6bcc2"),
          rod("shank", P(.0155), P(l), r, "#b6bcc2", round=0),
          grp("rings", [rod("ring", P(l - .022 + .0034 * i), P(l - .022 + .0034 * i + .0017), r + .0007, "#d3d7db", round=.6) for i in range(6)]),
          grp("head", [cyl("disc", [0, 0, 0], .0105, .0036, "#c3c8cd", axis="x", round=.45), cyl("crown", [.0016, 0, 0], .0068, .0024, "#d3d7db", axis="x", round=.6)], at=r4(P(l + .001)), rotate=r4([0, 0, tilt]))]
    t = tags("nail", ["iron nail", "metal nail", "spike"], {"Steel": "steel"}, "surface", ("workshop",))
    write("nail", "Single steel nail lying down: flat round head, grip rings under it, a smooth shank and a sharp point.", t, [L("Steel", sh, .35, .9)])


# ------------------------------------------------------------------ notebook
def notebook():
    NAVY, NAVY2, PAP, PAP2 = "#233a62", "#1c3050", "#eeeae0", "#cfcabd"
    w, d, x0 = .15, .21, -.066
    def cover(n, y):
        kids = [box("flat", [x0 / 2 + .0, y, 0], [.078 - .0, .0032, d], NAVY) if False else box("left", [x0 + .033, y, 0], [.066, .0032, d], NAVY),
                box("mid", [(0 + w / 2 - .012) / 2 - .001, y, 0], [w / 2 - .009, .0032, d], NAVY),
                box("right", [w / 2 - .007, y, 0], [.014, .0032, d - .022], NAVY),
                cyl("corner1", [w / 2 - .011, y, d / 2 - .011], .011, .0032, NAVY), cyl("corner2", [w / 2 - .011, y, -d / 2 + .011], .011, .0032, NAVY)]
        kids.append(box("holes", [x0 + .006, y, 0], [.0055, .02, .0045], NAVY2, mode="sub", repeat=lin(1, 1, 16, 0, 0, .0124)))
        return grp(n, kids)
    top = .0165
    card = [cover("bottom", .0034), cover("top", top)]
    paper = [box("block", [.003, (top + .0034) / 2, 0], [w - .014, top - .0034 - .0028, d - .007], PAP),
             box("pages", [.02, .0074, 0], [w, .0007, d + .01], PAP2, mode="sub"),
             box("pages2", [.02, .0107, 0], [w, .0007, d + .01], PAP2, mode="sub"),
             box("pages3", [.02, .014, 0], [w, .0007, d + .01], PAP2, mode="sub")]
    wire = []
    for i, dz in enumerate((-.0017, .0017)):
        wire.append(grp(f"loops{i}", [cyl("o", [0, 0, 0], .0102, .0017, CHROME, axis="z", round=.6), cyl("i", [0, 0, 0], .0078, .01, STEEL2, axis="z", mode="sub")],
                        at=r4([x0 - .0015, .0102, dz]), repeat=lin(1, 1, 16, 0, 0, .0124)))
    wire.append(rod("spine", (x0 - .0105, .0102, -.096), (x0 - .0105, .0102, .096), .0009, STEEL2, round=.6))
    t = tags("notebook", ["notepad", "journal", "spiral notebook", "exercise book"], {"Cardboard": "cardboard", "Paper": "paper", "Steel": "steel"}, "surface", ("office", "school"))
    write("notebook", "Spiral notebook lying closed: navy card covers with rounded outer corners, the page block between them and a double wire spiral down the spine.", t,
          [L("Cardboard", card, .7), L("Paper", paper, .9), L("Steel", wire, .3, .9)])


# ------------------------------------------------------------------ paint palette
def paint_palette():
    W1, W2 = "#eec38a", "#dcae74"
    T = .009
    wood = [S("cylinder", "plate", [0, T / 2, 0], [.36, T, .27], W1, round=.3),
            S("cylinder", "notch", [.098, T / 2, -.128], [.085, .05, .12], W2, mode="sub"),
            S("cylinder", "hole", [.092, T / 2, -.026], [.052, .05, .042], W2, mode="sub", rotate=[0, 25, 0])]
    for i, (x, z, ln, a) in enumerate(((-.03, .055, .12, 28), (.07, .06, .09, 35), (-.09, -.015, .07, 30), (.12, .03, .05, 40))):
        wood.append(box(f"grain{i}", [x, T, z], [ln, .0012, .0035], W2, mode="sub", rotate=[0, a, 0]))
    paint = []
    cols = [("#f4f2ea", .052, -.096), ("#f5c915", .0, -.098), ("#ee7a14", -.054, -.082), ("#d2262a", -.102, -.05), ("#3b2f2c", -.13, -.004),
            ("#20914a", -.118, .048), ("#1e79cc", -.072, .086), ("#45348c", -.008, .098), ("#80502f", .058, .086)]
    for i, (c, x, z) in enumerate(cols):
        kids = [ball("blob", [0, 0, 0], [.033, .0095, .031], c), ball("peak", [.003, .002, -.002], [.018, .011, .016], c, blend=.003)]
        for j in range(5):
            a = i * 1.9 + j * 1.2566 + .35 * math.sin(i + j * 3)
            kids.append(ball(f"lobe{j}", r4([.0145 * math.cos(a), -.001, .0145 * math.sin(a)]), [.0095, .005, .0095], c, blend=.004))
        paint.append(grp(f"paint{i}", kids, at=[x, T + .001, z], rotate=[0, i * 37, 0]))
    t = tags("paint_palette", ["palette", "painter palette", "artist palette", "paints"], {"Wood": "plywood", "Plastic": "paint"}, "surface", ("school",))
    write("paint_palette", "Artist's wooden palette with a thumb hole and a bay in its edge, nine daubs of paint in an arc. The brush is the asset paintbrush.", t,
          [L("Wood", wood, .5), L("Plastic", paint, .25)])


# ------------------------------------------------------------------ ballpoint pen
def pen():
    B, B2 = "#1f48ad", "#1a3b8e"
    y = .0062
    plastic = [rod("barrel", [-.014, y, 0], [.058, y, 0], .0058, B, round=.15),
               rod("cap_top", [.046, y, 0], [.062, y, 0], .0061, B, round=.2)]
    rubber = [rod("grip", [-.053, y, 0], [-.015, y, 0], .0062, B2, round=.35),
              grp("rings", [cyl("g", [0, 0, 0], .0075, .0009, B2, axis="x", mode="add")], at=[0, -10, 0]) if False else rod("grip_lip", [-.054, y, 0], [-.051, y, 0], .0058, B2, round=.5)]
    steel = [taper("cone", [-.052, y, 0], [-.07, y, 0], .0058, .0016, CHROME),
             taper("ball_tip", [-.069, y, 0], [-.076, y, 0], .0017, .0006, STEEL2),
             rod("waist", [-.0165, y, 0], [-.013, y, 0], .0064, CHROME, round=.3),
             rod("end", [.061, y, 0], [.066, y, 0], .0056, CHROME, round=.25),
             rod("button", [.065, y, 0], [.076, y, 0], .0036, STEEL, round=.4),
             rbox("clip_root", [.053, y + .0072, 0], [.008, .0042, .0046], CHROME, .001),
             rbox("clip", [.031, y + .0086, 0], [.044, .0018, .0034], CHROME, .0008),
             ball("clip_tip", [.01, y + .0079, 0], [.007, .0036, .0044], CHROME)]
    t = tags("pen", ["ballpoint pen", "ballpoint", "biro", "writing pen"], {"Plastic": "plastic", "Rubber": "rubber", "Steel": "steel"}, "surface", ("office", "school"),
             parts={"button": {"layers": ["Steel_button"], "joint": "slide", "pivot": r4([.07, y, 0]), "axis": [1, 0, 0]}})
    button = [s for s in steel if s["name"] == "button"]
    steel = [s for s in steel if s["name"] != "button"]
    t["layers"]["Steel_button"] = {"material": "steel"}
    write("pen", "Blue ballpoint pen lying down: chrome tip cone, soft grip, smooth barrel with a chrome clip and a push button.", t,
          [L("Plastic", plastic, .18), L("Rubber", rubber, .7), L("Steel", steel, .22, .95), L("Steel_button", button, .22, .95)])


# ------------------------------------------------------------------ pencil sharpener
def pencil_sharpener():
    AL, AL2, AL3, IN = "#c6c9cc", "#a5a9ad", "#d9dbde", "#62666b"
    W, H, D = .034, .019, .034
    zf = D / 2
    body = [rbox("block", [0, H / 2, 0], [W, H, D], AL, .0014)]
    for i, (x, r) in enumerate(((-.0075, .0072), (.0093, .0055))):
        body.append(cyl(f"mouth{i}", [x, .0094, zf], r, .004, AL2, axis="z", mode="sub"))
        body.append(rod(f"cone{i}", (x, .0094, zf - .001), (x, .0094, -zf + .006), r - .0011, IN, cone=.75, round=0, mode="sub"))
        body.append(box(f"channel{i}", [x, H, -.001], [.0112, .0062, D + .01], AL2, mode="sub"))
    body.append(box("ridge", [W / 2, H / 2, -.0035], [.0016, H + .01, .0011], AL2, mode="sub", repeat=lin(1, 1, 7, 0, 0, .0027), mirror="x"))
    body.append(box("notch", [0, H, -.0105], [W + .01, .0022, .0032], AL2, mode="sub"))
    steel = []
    for i, x in enumerate((-.0075, .0093)):
        steel.append(grp(f"blade{i}", [rbox("plate", [0, 0, 0], [.0098, .0024, .0285], AL3, .0006),
                                       cyl("screw", [.0, .0016, -.004], .0029, .002, STEEL, round=.6),
                                       box("slot", [0, .0028, -.004], [.0046, .0011, .0008], DARK, mode="sub"),
                                       box("bevel", [-.0052, .0012, .002], [.002, .0022, .021], IN, mode="sub")], at=[x, H - .0022, -.001]))
    t = tags("pencil_sharpener", ["sharpener", "pencil sharpening tool"], {"Aluminium": "aluminium", "Steel": "steel"}, "surface", ("school", "office"))
    write("pencil_sharpener", "Two-hole metal pencil sharpener: a small ribbed aluminium block with a wide and a narrow hole and a screwed blade over each.", t,
          [L("Aluminium", body, .4, .8), L("Steel", steel, .22, .95)])


# ------------------------------------------------------------------ rake
def rake():
    WOOD, WOOD2, ST, ST2 = "#dcab6e", "#c2935a", "#858c93", "#9da3a9"
    hx = -.64
    yb = .082
    a, b = (-.43, .074, 0), (.89, .0175, 0)
    u = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(q * q for q in u)); u = [q / l for q in u]
    P = lambda t: [p + q * t for p, q in zip(a, u)]
    wood = [rod("handle", P(0), P(l), .0158, WOOD, round=.4), rod("end", P(l - .05), P(l + .004), .0172, WOOD2, round=.8)]
    steel = [rod("socket", P(-.055), P(.085), .0195, "#54595f", round=.15), rod("collar", P(.066), P(.085), .0215, ST2, round=.3),
             cyl("screw", r4(P(.04)), .006, .044, ST2, axis="z", round=.4),
             rod("tang", (-.53, yb, 0), P(-.04), .012, ST, round=.4),
             rbox("bar", [hx, yb, 0], [.03, .022, .42], ST, .008)]
    for i, s in enumerate((1, -1)):
        steel.append(spl(f"bow{i}", [(-.50, .08, s * .004), (-.545, .082, s * .085), (-.60, .082, s * .17), (hx, .082, s * .19)], ST2, .013))
    steel.append(grp("tines", [rod("t", (.0, yb, 0), (-.012, .036, 0), .0108, ST, round=.5), taper("tip", (-.012, .039, 0), (.012, .006, 0), .0095, .0038, ST)],
                     at=[hx, 0, 0], repeat=lin(1, 1, 12, 0, 0, .0365)))
    t = tags("rake", ["garden rake", "soil rake"], {"Wood": "lumber", "Steel": "steel"}, "ground", ("garden", "farm"))
    write("rake", "Garden bow rake lying with its twelve curved tines down: steel head bar on two bowed arms, a socket and a long wooden handle.", t,
          [L("Wood", wood, .55), L("Steel", steel, .45, .8)])


# ------------------------------------------------------------------ rubber stamp
def rubber_stamp():
    W1, W2, W3, RB, RB2 = "#e2ac70", "#c8925a", "#e9b272", "#8a3030", "#6e2426"
    pad = [rbox("pad", [0, .0045, 0], [.078, .009, .042], RB, .0012),
           box("sheet_line", [0, .0062, 0], [.09, .0012, .05], RB2, mode="sub") and rbox("die", [0, .0012, 0], [.074, .0024, .038], RB2, .0006)]
    block = [rbox("block", [0, .0225, 0], [.084, .029, .047], W1, .003),
             box("bevel_z", [0, .037, .0235], [.1, .009, .009], W2, mode="sub", rotate=[45, 0, 0], mirror="z"),
             box("bevel_x", [.042, .037, 0], [.009, .009, .06], W2, mode="sub", rotate=[0, 0, 45], mirror="x")]
    for i, (x, y, ln) in enumerate(((-.012, .017, .05), (.014, .024, .04), (-.004, .03, .058))):
        block.append(box(f"grain{i}", [x, y, .0238], [ln, .0009, .0012], W2, mode="sub"))
        block.append(box(f"grain_b{i}", [-x, y, -.0238], [ln, .0009, .0012], W2, mode="sub"))
    knob = [lathe("knob", [0, .075, 0], [[.0142, -.039], [.0142, -.033], [.0105, -.028], [.0088, -.015], [.0112, -.001], [.0172, .013], [.0196, .024], [.0172, .034], [.01, .040], [0, .0418]], W3),
            cyl("collar", [0, .0395, 0], .0158, .0065, W1, round=.5)]
    t = tags("rubber_stamp", ["stamp", "ink stamp", "office stamp"], {"Rubber": "rubber", "Wood": "lumber"}, "surface", ("office",))
    write("rubber_stamp", "Wooden office stamp standing on its pad: turned knob handle on a bevelled wood block with a red rubber die under it.", t,
          [L("Rubber", pad, .8), L("Wood", block + knob, .4)])


# ------------------------------------------------------------------ sandpaper
def sandpaper():
    GR, TAN, TAN2 = "#94604f", "#ddb675", "#bd9255"
    w, d = .2, .28
    cz, h, R = (.064, .104), .0509, .011
    cut = lambda c: grp("corner_off", [box("cut", [.06, 0, 0], [.12, .08, .3], c)], at=[cz[0], 0, cz[1]], rotate=[0, -45, 0], mode="sub")
    paper = [box("back", [0, .0022, 0], [w, .0044, d], TAN), cut(TAN2)]
    grit = [box("face", [0, .0062, 0], [w, .0038, d], GR), cut(GR)]
    def bend(n, ro, ri, c):
        return grp(n, [cyl("o", [0, R, 0], ro, 2 * h - .002, c, axis="z"), cyl("i", [0, R, 0], ri, 3 * h, c, axis="z", mode="sub"),
                       box("keep", [.02, R, 0], [.04, .08, .2], c, mode="intersect")])
    flapshape = lambda n, y0, y1, c: poly(n, [(.0012, -h + .004), (.0012, h - .004), (-h * .9, 0)], y0, y1, c)
    fold = lambda n, kids: grp(n, kids, at=[cz[0], 0, cz[1]], rotate=[0, -45, 0])
    paper.append(fold("flap_back", [bend("bend", R, R - .0044, TAN), grp("flap", [flapshape("tri", -.0044, 0, TAN)], at=[0, 2 * R, 0], rotate=[0, 0, -24])]))
    grit.append(fold("flap_face", [bend("bend", R - .0043, R - .008, GR), grp("flap", [poly("tri", [(.0012, -h + .012), (.0012, h - .012), (-h * .66, 0)], -.009, -.0043, GR)], at=[0, 2 * R, 0], rotate=[0, 0, -24])]))
    t = tags("sandpaper", ["sand paper", "abrasive paper", "emery paper"], {"Paper": "paper", "Sand": "sand"}, "surface", ("workshop",))
    write("sandpaper", "Sheet of sandpaper lying flat with one corner folded up, showing the tan paper back against the brown grit face.", t,
          [L("Paper", paper, .85), L("Sand", grit, 1)])


# ------------------------------------------------------------------ tape measure
def tape_measure():
    Y, Y2, RB, RB2, TP = "#ffd018", "#e8b408", "#35383d", "#474b51", "#ffdc3a"
    c = .040
    outline = lambda n, grow, depth, col: grp(n, [cyl("round", [0, c, 0], .037 + grow, depth, col, axis="z", round=.12),
                                                  rbox("low", [.0185 + grow / 2, c / 2 + .0015 - grow / 2, 0], [.037 + grow, c - .003 + grow, depth], col, .005),
                                                  rbox("foot", [-.006, .0135, 0], [.04, .027 + grow, depth], col, .006)])
    rubber = [outline("shell", 0, .034, RB)]
    rubber += [box("seam", [0, c, 0], [.2, .2, .0012], RB2, mode="sub") if False else grp("grips", [box("g", [0, .0372, 0], [.005, .003, .04], RB2, mode="sub")], at=[0, c, 0], rotate=[0, 0, 20]),
               grp("grips2", [box("g", [0, .0372, 0], [.005, .003, .04], RB2, mode="sub")], at=[0, c, 0], rotate=[0, 0, 42]),
               box("mouth", [.04, .0095, 0], [.012, .0052, .024], "#111214", mode="sub")]
    plate = [grp("face", [cyl("disc", [-.001, c, .0172], .031, .004, Y, axis="z", round=.35),
                          cyl("ring", [-.001, c, .0195], .0255, .002, Y2, axis="z", mode="sub"),
                          cyl("boss", [-.001, c, .0178], .0232, .0026, Y, axis="z", round=.3),
                          rbox("side", [.024, .036, .0172], [.025, .056, .004], Y, .002)], mirror="z"),
             rbox("band", [.0335, .045, 0], [.0085, .046, .0365], Y, .003)]
    lock = [rbox("button", [.0395, .048, 0], [.008, .022, .022], RB, .0025),
            box("ribs", [.044, .048, 0], [.0024, .0028, .03], RB2, mode="sub", repeat=lin(1, 3, 1, 0, .0062, 0))]
    clip = [rbox("clip", [-.006, .044, -.0215], [.016, .044, .0028], STEEL, .001), rbox("clip_root", [-.006, .062, -.0188], [.016, .008, .006], STEEL, .001),
            cyl("screw", [-.006, .062, -.0232], .0038, .0022, DARK, axis="z", round=.4)]
    tape = [box("strip", [.066, .0085, 0], [.07, .0026, .02], TP)]
    for i in range(14):
        ln = .009 if i % 5 == 2 else .0052
        tape.append(box(f"tick{i}", [.047 + .0034 * i, .0099, .01 - ln / 2], [.001, .0008, ln], BLACK))
    hook = [box("plate", [.0985, .0102, 0], [.012, .0022, .021], CHROME), box("lip", [.1045, .0063, 0], [.0028, .0126, .021], CHROME),
            cyl("rivet", [.096, .0112, 0], .0022, .0016, STEEL2, round=.4)]
    t = tags("tape_measure", ["measuring tape", "tape rule", "ruler"], {"Rubber": "rubber", "Plastic": "plastic", "Plastic_button": "plastic", "Steel": "steel", "Steel_tape": "steel"}, "surface",
             ("workshop",), parts={"tape": {"layers": ["Steel_tape"], "joint": "slide", "pivot": [.04, .0085, 0], "axis": [1, 0, 0]},
                                   "button": {"layers": ["Plastic_button"], "joint": "slide", "pivot": [.0395, .048, 0], "axis": [0, 1, 0]}})
    write("tape_measure", "Retractable tape measure standing on edge: black rubber shell with yellow side plates, ribbed lock button, belt clip and a short length of marked tape with its end hook.", t,
          [L("Rubber", rubber, .75), L("Plastic", plate, .35), L("Plastic_button", lock, .5), L("Steel", clip, .3, .85), L("Steel_tape", tape + hook, .35, .4)])


ALL = [corkboard, diploma, drill, envelope, fountain_pen, garden_hose, garden_shears, hammer, ladder, nail, notebook, paint_palette, pen, pencil_sharpener, pliers, rake,
       rubber_stamp, sandpaper, scissors, tape_measure]

if __name__ == "__main__":
    for f in ALL:
        if not sys.argv[1:] or f.__name__ in sys.argv[1:]: f()
