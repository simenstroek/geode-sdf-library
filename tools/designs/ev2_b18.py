"""EV2 b18: furniture, household and kitchen things, real size, in metres.
Usage: python tools/designs/ev2_b18.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

PR = ROOT / "everyday/props"
FUR, HH, KIT = PR / "furniture", PR / "household", PR / "kitchen"
r4 = lambda v: [round(float(q), 4) for q in v]


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r4(a), "to": r4(b), "radius": round(r, 4), "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, radius, **k):
    return {"name": n, "points": [r4([*p[:3], p[3] if len(p) > 3 else radius]) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def rbox(n, at, size, c, r=.008, **k):
    """Box with an edge radius r in metres."""
    return box(n, r4(at), r4(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def rrect(n, at, w, h, d, rc, c, **k):
    """Upright extrusion of a rounded rectangle (w x d, corner radius rc), height h."""
    rc = min(rc, w / 2 - .001, d / 2 - .001)
    return grp(n, [box("x", [0, 0, 0], r4([w, h, d - 2 * rc]), c), box("z", [0, 0, 0], r4([w - 2 * rc, h, d]), c),
                   cyl("corner", r4([w / 2 - rc, 0, d / 2 - rc]), rc, h, c, mirror="xz")], at=r4(at), **k)


def torus(n, at, R, r, c, **k):
    """Flat ring (axis y) of radius R with a rounded section of radius r."""
    a, b = R + r * .55, R + r
    return grp(n, [lathe("ring", [0, 0, 0], [[0, -r], [a, -r * .999], [b, -r * .45], [b, r * .45], [a, r * .999], [0, r]], c),
                   cyl("bore", [0, 0, 0], R - r, 4 * r, c, mode="sub", round=0)], at=r4(at), **k)


def tags(is_, aka, mats, mount="ground", setting=("home",), hollow=(), parts=None, sockets=None):
    lay = {n: {"material": m} for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if not aka: del t["aka"]
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    return t


def write(d, about, tg, layers, cand="c01"):
    p = d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(d.name, cand, "written")


def hinge(layers, pivot, axis):
    return {"layers": layers, "joint": "hinge", "pivot": r4(pivot), "axis": axis}


def beam(n, a, b, w, d, c, r=.005):
    """Square-section leg from a to b (nearly upright)."""
    v = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(x * x for x in v))
    return rbox(n, [(p + q) / 2 for p, q in zip(a, b)], [w, l, d], c, r, rotate=r4([math.degrees(math.atan2(v[2], v[1])), 0, -math.degrees(math.atan2(v[0], v[1]))]))


STEEL, CHROME, CHROME2 = "#b9bec3", "#cfd3d7", "#9ea4aa"


# ------------------------------------------------------------------ safe
def safe():
    GR, GR2, GR3, BK, SIL, DK = "#a6abb1", "#b4b9be", "#70757b", "#1d1f22", "#c7cbcf", "#3a3d41"
    W, D, H, y0 = .48, .44, .66, .035
    zf = D / 2
    body = [rbox("case", [0, y0 + H / 2, 0], [W, H, D], GR, .012),
            box("recess", [0, y0 + H / 2, zf], [W - .07, H - .07, .024], GR3, mode="sub")]
    door_z = zf - .006
    door = [rbox("door", [0, y0 + H / 2, door_z], [W - .078, H - .078, .03], GR2, .006),
            grp("hinges", [cyl("knuckle", [0, 0, 0], .018, .085, SIL, round=.25),
                           box("gap", [0, 0, 0], [.05, .006, .05], DK, mode="sub"),
                           rbox("leaf", [-.022, 0, -.008], [.05, .06, .014], SIL, .004)], at=[W / 2 - .032, y0 + H / 2, zf + .016], repeat=lin(1, 2, 1, 0, .36, 0))]
    dz, dy, dx = door_z + .015, y0 + H * .5, -.01
    dial = [cyl("base", [dx, dy, dz + .004], .088, .014, SIL, axis="z", round=.3),
            cyl("face", [dx, dy, dz + .02], .072, .024, BK, axis="z", round=.2),
            grp("ticks", [box("tick", [0, .06, 0], [.004, .016, .004], "#e8e8e8")], at=[dx, dy, dz + .0325], repeat=rad(24, 0, "z")),
            cyl("knob", [dx, dy, dz + .044], .042, .028, SIL, axis="z", round=.3),
            cyl("cap", [dx, dy, dz + .062], .022, .012, "#dfe2e5", axis="z", round=.5),
            box("grip", [dx, dy, dz + .064], [.008, .046, .012], CHROME2)]
    lock = [cyl("lock_ring", [dx, dy + .17, dz + .002], .026, .012, SIL, axis="z", round=.4),
            cyl("lock_face", [dx, dy + .17, dz + .01], .016, .008, CHROME2, axis="z", round=.2),
            box("slot", [dx, dy + .17, dz + .015], [.005, .02, .008], BK, mode="sub")]
    feet = [grp("feet", [cyl("foot", [W / 2 - .05, .02, D / 2 - .05], .025, .04, BK, round=.2)], mirror="xz")]
    mats = {"Steel": "steel", "Feet": "plastic", "Steel_door": "steel", "Steel_dial": "steel"}
    parts = {"door": hinge(["Steel_door"], [W / 2 - .032, y0 + H / 2, zf + .016], [0, 1, 0]),
             "dial": {"layers": ["Steel_dial"], "joint": "spin", "pivot": r4([dx, dy, dz + .03]), "axis": [0, 0, 1], "on": "door"}}
    t = tags("safe", ["strongbox", "vault", "money safe", "lockbox"], mats, hollow=["Steel", "Steel_door"], parts=parts)
    write(FUR / "safe", "Grey steel safe: framed door with two barrel hinges, a black combination dial with tick ring and silver knob, a key lock above, four stub feet. The door swings and the dial turns.",
          t, [L("Steel", body, .42, .6), L("Feet", feet, .7), L("Steel_door", door + lock, .4, .6), L("Steel_dial", dial, .3, .75)])


# ------------------------------------------------------------------ shoe rack
def shoe_rack():
    OAK, OAK2 = "#b07b4f", "#9a6840"
    W, H, D = .9, .62, .3
    wood = [grp("frame", [rbox("post_f", [W / 2 - .018, H / 2 - .012, D / 2 - .022], [.036, H - .024, .044], OAK, .006),
                          rbox("post_b", [W / 2 - .018, H / 2, -D / 2 + .022], [.036, H, .044], OAK, .006),
                          rod("top", [W / 2 - .018, H - .03, -D / 2 + .022], [W / 2 - .018, H - .05, D / 2 - .022], .019, OAK2, round=.2)]
                          + [rbox(f"side{i}", [W / 2 - .018, y, 0], [.026, .042, D - .04], OAK2, .005) for i, y in enumerate((.11, .31, .51))], mirror="x")]
    metal = []
    for i, y in enumerate((.11, .31, .51)):
        for j, z in enumerate((-.115, -.038, .038, .115)):
            metal.append(rod(f"bar{i}{j}", [-W / 2 + .025, y + .014, z], [W / 2 - .025, y + .014, z], .0095, CHROME, round=.2))
        metal.append(grp(f"ties{i}", [box("tie", [0, y + .008, 0], [.012, .007, D - .05], CHROME2)], repeat=lin(3, 1, 1, .21, 0, 0)))
    t = tags("shoe_rack", ["shoe shelf", "shoe stand", "shoe storage"], {"Wood": "lumber", "Steel": "steel"}, hollow=["Steel"])
    write(FUR / "shoe_rack", "Bare three-tier shoe rack: two oak side frames with posts and rails, three shelves of four chrome tubes each. Shoes are assets of their own.",
          t, [L("Wood", wood, .55), L("Steel", metal, .28, .85)])


# ------------------------------------------------------------------ sofa
def sofa():
    FAB, FAB2, FAB3, PIL, LEG = "#aba297", "#90877c", "#a39a8f", "#bab1a4", "#3f2a1e"
    W, D = 2.1, .92
    aw = .17
    inner = W - 2 * aw
    cloth = [rbox("base", [0, .245, 0], [W - .05, .23, D - .02], FAB, .03),
             grp("arm", [rbox("a", [W / 2 - aw / 2, .405, .005], [aw, .55, D - .01], FAB, .045),
                         grp("welt", [box("w", [W / 2 - aw / 2, .64, 0], [aw + .02, .006, D + .02], FAB2)], mode="seam", blend=.006)], mirror="x"),
             rbox("back", [0, .47, -D / 2 + .1], [W - .06, .66, .2], FAB, .06),
             grp("seat", [rbox("c", [inner / 4, .43, .1], [inner / 2 - .004, .17, .69], FAB3, .06),
                          ball("crown", [inner / 4, .475, .12], [inner / 2 - .08, .1, .58], FAB3, blend=.07)], mirror="x"),
             grp("backs", [grp("c", [rbox("core", [0, 0, 0], [inner / 2 - .008, .43, .17], FAB3, .08),
                                     ball("puff", [0, -.005, .025], [inner / 2 - .08, .37, .17], FAB3, blend=.08),
                                     ball("sag", [.05, -.23, .15], [.3, .1, .09], FAB3, mode="sub", blend=.06)],
                                at=[inner / 4, .7, -.21], rotate=[-10, 0, 0])], mirror="x")]
    def pillow(n, x, rot, roll):
        w, h = .44, .4
        return grp(n, [rbox("core", [0, 0, 0], [w * .93, h * .93, .07], PIL, .034), ball("puff", [0, 0, 0], [w * .98, h * .98, .17], PIL, blend=.05),
                       ], at=[x, .7, -.075], rotate=[-16, rot, roll])
    throw = [pillow("left", -.6, 14, 7), pillow("right", .63, -12, -5)]
    wood = [grp("legf", [rod("l", [W / 2 - .09, .14, D / 2 - .09], [W / 2 - .075, .014, D / 2 - .075], .034, LEG, cone=.4, round=.2)], mirror="x"),
            grp("legb", [rod("l", [W / 2 - .09, .14, -D / 2 + .09], [W / 2 - .075, .014, -D / 2 + .075], .034, LEG, cone=.4, round=.2)], mirror="x")]
    t = tags("sofa", ["couch", "settee", "loveseat"], {"Cloth": "cloth", "Cloth_cushion": "cloth", "Wood": "lumber"}, hollow=["Cloth"],
             parts={"cushion": {"layers": ["Cloth_cushion"], "joint": "loose"}})
    write(FUR / "sofa", "Two-seat sofa in grey-brown weave: track arms with a welt seam, two plump seat cushions, two soft back cushions, two loose scatter cushions, short tapered dark legs.",
          t, [L("Cloth", cloth, .96), L("Cloth_cushion", throw, .96), L("Wood", wood, .5)])


# ------------------------------------------------------------------ standing mirror
def standing_mirror():
    OAK, OAK2 = "#bb8a58", "#a57647"
    W, straight, y0 = .5, 1.22, .3
    ymid, R = y0 + straight, W / 2
    def outline(n, grow, depth, c, z=0, **k):
        rr = R + grow
        aw = rr - .022
        return grp(n, [box("low", [0, (y0 - grow + ymid + grow * .3) / 2, z], r4([2 * rr, ymid - y0 + grow * 1.3, depth]), c),
                       grp("arch", [cyl("o", [0, ymid - .07, z], math.hypot(aw, .07), depth, c, axis="z"),
                                    box("keep", [0, ymid + .44, z], r4([2 * aw + .01, 1, depth + .02]), c, mode="intersect")])], **k)
    frame = [outline("outer", 0, .045, OAK), outline("bead", -.028, .012, OAK2, z=.024),
             outline("opening", -.055, .2, OAK2, mode="sub"),
             box("sill", [0, y0 - .002, .022], [W + .03, .03, .022], OAK2, round=.3)]
    back = [outline("backing", -.045, .02, OAK2, z=-.012)]
    glass = [outline("glass", -.05, .016, "#e6eef2", z=.004)]
    px = W / 2 + .05
    py = .9
    stand = [grp("side", [
        lathe("post", [px, 0, 0], [[.0, .13], [.028, .132], [.028, .36], [.018, .385], [.028, .41], [.024, .7], [.02, .84], [.03, .87], [.03, .93], [.018, .95], [.014, .968], [.026, .99], [.02, 1.012], [0, 1.022]], OAK),
        grp("foot", [spl("f", [[0, .16, .0], [0, .1, .09], [0, .04, .19], [0, .026, .29]], OAK, .026)], at=[px, 0, 0], size=1),
        grp("foot_b", [spl("f", [[0, .16, -.0], [0, .1, -.09], [0, .04, -.19], [0, .026, -.29]], OAK, .026)], at=[px, 0, 0]),
        rbox("block", [px, .17, 0], [.062, .11, .065], OAK, .012),
        rod("knob", [px + .02, py, 0], [px + .05, py, 0], .018, OAK2, round=.6),
        rod("pin", [px - .06, py, 0], [px, py, 0], .012, OAK2)], mirror="x"),
        rod("rail", [-px, .17, 0], [px, .17, 0], .022, OAK),
        rbox("apron", [0, .2, 0], [W, .04, .02], OAK2, .006)]
    t = tags("standing_mirror", ["mirror", "cheval mirror", "floor mirror", "full length mirror"],
             {"Wood": "oak", "Wood_frame": "oak", "Glass_frame": "mirror_glass"},
             parts={"mirror": hinge(["Wood_frame", "Glass_frame"], [0, py, 0], [1, 0, 0])})
    write(FUR / "standing_mirror", "Cheval mirror: arched oak frame with an inner bead round the glass, tilting on pins between two turned posts with finials, curved splayed feet and a stretcher.",
          t, [L("Wood", stand, .5), L("Wood_frame", frame + back, .5), L("Glass_frame", glass, .05, .9)])


# ------------------------------------------------------------------ step stool
def step_stool():
    C, C2, DK = "#d5ac7a", "#c99d69", "#7d5c3c"
    W, H = .43, .5
    top_d, th = .2, .032
    # sides: rear leg upright-ish, front leg carries the lower step
    def side(n):
        return grp(n, [beam("back", [.195, -.01, -.17], [.17, H - th + .004, -.115], .036, .042, C),
                       beam("front", [.195, -.01, .165], [.17, H - th + .004, .02], .036, .042, C),
                       box("floor", [.19, -.1, 0], [.2, .2, .6], C, mode="sub"),
                       rbox("top_rail", [.172, H - th - .03, -.047], [.028, .05, .17], C2, .005),
                       rbox("step_rail", [.185, .2, -.005], [.028, .05, .29], C2, .005)], mirror="x")
    wood = [side("sides"),
            rbox("top", [0, H - th / 2, -.05], [W, th, top_d], C, .008),
            grp("slot", [box("s", [0, H - th / 2, -.05], [.075, .1, .03], DK), cyl("e", [.038, H - th / 2, -.05], .015, .1, DK, mirror="x")], mode="sub"),
            rbox("step", [0, .24, .128], [W + .015, th, .155], C, .008),
            rbox("stretch_b", [0, .2, -.147], [.37, .045, .022], C2, .005),
            rbox("stretch_f", [0, .2, .128], [.37, .04, .022], C2, .005),
            rbox("apron_top", [0, H - th - .025, -.115], [.32, .045, .022], C2, .005),
            grp("pegs", [cyl("peg", [.205, .2, .11], .006, .012, DK, axis="x")], mirror="x")]
    t = tags("step_stool", ["stool", "step", "footstool", "kitchen steps"], {"Wood": "lumber"})
    write(FUR / "step_stool", "Two-step wooden stool: splayed round-edged legs, a top board with a hand slot, a wider lower step, side rails and stretchers with peg marks.",
          t, [L("Wood", wood, .55)])


# ------------------------------------------------------------------ wardrobe
def wardrobe():
    OAK, OAK2, OAK3, DK = "#b58055", "#a3714a", "#bd8a5e", "#6b472c"
    W, H, D = 1.04, 1.95, .56
    zf = D / 2 - .02
    case = [rbox("body", [0, (.11 + H - .045) / 2, -.012], [W - .03, H - .155, D - .044], OAK2, .006),
            box("hollow", [0, (.56 + H - .09) / 2, .02], [W - .12, H - .09 - .56, D - .1], DK, mode="sub"),
            rbox("top", [0, H - .022, 0], [W + .03, .045, D + .02], OAK, .01),
            rbox("cornice", [0, H - .055, .004], [W - .005, .025, D - .018], OAK2, .008),
            rbox("plinth_rail", [0, .14, .004], [W - .03, .07, D - .012], OAK, .006),
            grp("legs", [rbox("leg", [W / 2 - .04, .065, D / 2 - .045], [.055, .13, .06], OAK, .006),
                         rbox("leg_b", [W / 2 - .04, .065, -D / 2 + .05], [.055, .13, .06], OAK2, .006)], mirror="x"),
            grp("stiles", [rbox("stile", [W / 2 - .037, (.11 + H - .045) / 2, zf], [.044, H - .155, .034], OAK, .004)], mirror="x"),
            rbox("mid_rail", [0, .555, zf], [W - .07, .03, .034], OAK, .004),
            rbox("drawer_rail", [0, .365, zf - .012], [W - .07, .022, .04], OAK, .003)]
    rail = [rod("rail", [-W / 2 + .05, H - .2, -.02], [W / 2 - .05, H - .2, -.02], .013, CHROME)]
    dw, y0, y1 = (W - .118) / 2, .573, H - .07
    layers, parts = [], {}
    for n, sx in (("left", -1), ("right", 1)):
        cx, cy, h = sx * (dw / 2 + .002), (y0 + y1) / 2, y1 - y0
        wood = [rbox("leaf", [cx, cy, zf + .002], [dw, h, .03], OAK, .004),
                box("panel", [cx, cy, zf + .019], [dw - .13, h - .15, .02], OAK2, mode="sub"),
                rbox("field", [cx, cy, zf + .002], [dw - .15, h - .17, .024], OAK3, .004)]
        for i, (x, hh, yy) in enumerate(((-.06, .5, .25), (.05, .7, -.15))):
            wood.append(rbox(f"grain{i}", [cx + sx * x, cy + yy, zf + .0135], [.012, hh, .004], "#b27d52", .002))
        hx = sx * .045
        metal = handle("h", hx, cy - .12, zf + .016, .16, "#6b6660", vert=True, r=.009)
        layers += [L(f"Wood_door_{n}", wood, .55), L(f"Metal_door_{n}", metal, .35, .8)]
        parts[f"door_{n}"] = hinge([f"Wood_door_{n}", f"Metal_door_{n}"], [sx * (dw + .004), cy, zf + .016], [0, 1, 0])
    for i, yb in enumerate((.175, .377), 1):
        hh = .178 if i == 1 else .165
        cy = yb + hh / 2
        wood = [rbox("front", [0, cy, zf + .004], [W - .122, hh - .004, .03], OAK3, .006),
                box("streak", [.06, cy + .035, zf + .019], [.55, .007, .002], OAK2)]
        metal = []
        for k, x in enumerate((-.25, .25)):
            metal += handle(f"h{k}", x, cy, zf + .019, .11, "#6b6660", r=.009)
        layers += [L(f"Wood_drawer{i}", wood, .55), L(f"Metal_drawer{i}", metal, .35, .8)]
        parts[f"drawer{i}"] = {"layers": [f"Wood_drawer{i}", f"Metal_drawer{i}"], "joint": "slide", "pivot": r4([0, cy, zf]), "axis": [0, 0, 1]}
    mats = {"Wood": "oak", "Steel": "steel"}
    for l in layers: mats[l["name"]] = "oak" if l["name"].startswith("Wood") else "steel"
    t = tags("wardrobe", ["closet", "armoire", "clothes cupboard"], mats, hollow=["Wood"], parts=parts)
    write(FUR / "wardrobe", "Oak wardrobe: overhanging top with cornice, two framed doors with raised fields and upright bow handles over two drawers, short square legs, a hanging rail inside.",
          t, [L("Wood", case, .55), L("Steel", rail, .3, .85)] + layers)


def handle(n, x, y, z, w, c, vert=False, r=.01):
    """Bow handle whose feet sit on the face at z."""
    ax = (lambda u, dz: [x, y + u, z + dz]) if vert else (lambda u, dz: [x + u, y, z + dz])
    return [rod(n + "a", ax(-w / 2, -.004), ax(-w / 2, .026), r, c), rod(n + "b", ax(w / 2, -.004), ax(w / 2, .026), r, c),
            rod(n + "bar", ax(-w / 2 - .012, .028), ax(w / 2 + .012, .028), r * 1.1, c, round=1)]


# ------------------------------------------------------------------ bathroom sink
def bathroom_sink():
    W_, W2, HOLE = "#fbfcfc", "#eef1f2", "#4b4f52"
    top, D, W = .783, .5, .66
    def plan(n, y0, y1, w, d, rc, c, z=0, **k):
        return rrect(n, [0, (y0 + y1) / 2, z], w, y1 - y0, d, rc, c, **k)
    china = [plan("foot_base", 0, .045, .27, .23, .05, W_, z=-.04), plan("foot_step", .04, .1, .235, .2, .055, W_, z=-.04),
             lathe("column", [0, 0, -.04], [[.098, .09], [.08, .16], [.072, .4], [.078, .57], [.1, .65], [.125, .7]], W_),
             grp("belly", [plan("under", .66, .715, .3, .24, .1, W_, z=-.04), plan("under2", .71, .755, .52, .39, .14, W_, z=-.015, blend=.045), plan("under3", .73, .775, .6, .45, .11, W_, z=-.005, blend=.03)]),
             plan("rim_low", .725, .745, W - .035, D - .028, .1, W2, z=-.002),
             plan("rim", .743, top, W, D, .09, W_),
             grp("back_ledge", [rbox("l", [0, top + .012, -D / 2 + .065], [W - .012, .05, .12], W_, .022)]),
             ball("bowl", [0, top + .022, .05], [.5, .19, .3], W2, mode="sub"),
             cyl("overflow", [0, top - .045, -.096], .016, .08, HOLE, axis="z", mode="sub")]
    chrome = [cyl("drain", [0, .712, .05], .03, .012, CHROME, round=.3), cyl("drain_hole", [0, .718, .05], .012, .006, HOLE)]
    y = top + .035
    chrome += [cyl("spout_base", [0, y + .012, -.19], .027, .03, CHROME, round=.3),
               spl("spout", [[0, y, -.19], [0, y + .12, -.19], [0, y + .15, -.135], [0, y + .12, -.075], [0, y + .085, -.07]], CHROME, .0135),
               cyl("nozzle", [0, y + .078, -.07], .017, .028, CHROME2, round=.2),
               grp("tap", [cyl("base", [.11, y + .008, -.19], .027, .022, CHROME, round=.35), cyl("stem", [.11, y + .042, -.19], .016, .06, CHROME, round=.2),
                           ball("hub", [.11, y + .075, -.19], .04, CHROME), rod("lever", [.11, y + .077, -.19], [.165, y + .09, -.17], .009, CHROME, round=.8, cone=-.25)], mirror="x"),
               rod("valve", [-.07, .56, -.04], [-.155, .56, -.04], .016, CHROME2), cyl("valve_wheel", [-.158, .56, -.04], .034, .016, CHROME, axis="x", round=.4)]
    t = tags("bathroom_sink", ["washbasin", "basin", "pedestal sink", "sink", "wash basin"], {"Porcelain": "porcelain", "Steel": "stainless_steel"}, setting=["home"],
             sockets={"water": {"for": "water", "at": [0, r4([y + .08])[0], -.07], "dir": [0, -1, 0], "size": .02},
                      "basin": {"for": "water", "at": [0, .765, .05], "size": .34}})
    write(HH / "bathroom_sink", "White pedestal washbasin: rounded rectangular basin with a stepped underside, oval bowl with overflow and drain, raised tap ledge, chrome gooseneck spout and two lever taps, waisted pedestal on a squared foot.",
          t, [L("Porcelain", china, .12), L("Steel", chrome, .15, .9)])


# ------------------------------------------------------------------ ceiling fan
def ceiling_fan():
    NI, NI2, BL, BL2, SHADE = "#cfc9be", "#a9a297", "#c4b6a4", "#b4a592", "#fff6dc"
    H = .56
    body = [lathe("canopy", [0, H, 0], [[0, -.085], [.05, -.084], [.078, -.06], [.088, -.02], [.082, -.001], [0, 0]], NI),
            cyl("canopy_ring", [0, H - .014, 0], .092, .018, NI2, round=.4),
            cyl("rod", [0, H - .13, 0], .018, .13, NI, round=0),
            lathe("motor", [0, 0, 0], [[0, .222], [.09, .223], [.105, .245], [.158, .27], [.17, .29], [.17, .318], [.15, .335], [.075, .36], [.045, .385], [.03, .39], [0, .391]], NI),
            cyl("belt", [0, .303, 0], .175, .014, NI2, round=.3),
            lathe("neck", [0, 0, 0], [[0, .175], [.085, .176], [.075, .195], [.075, .215], [.095, .23], [0, .231]], NI2),
            cyl("collar", [0, .172, 0], .15, .018, NI, round=.4),
            cyl("finial", [0, .056, 0], .02, .028, NI, round=.6)]
    blades = []
    iron = []
    for i in range(5):
        a = 72 * i + 36
        def turned(n, kids): return grp(n, kids, rotate=[0, a, 0])
        blades.append(turned(f"b{i}", [grp("pitch", [grp("flat", [box("plank", [.45, 0, 0], [.4, .016, .13], BL, cone=0),
                                                                    cyl("end", [.648, 0, 0], .0665, .016, BL),
                                                                    box("root", [.258, 0, 0], [.03, .016, .1], BL2)])], at=[0, .275, 0], rotate=[10, 0, 0])]))
        iron.append(turned(f"i{i}", [grp("p", [rbox("arm", [.19, -.012, 0], [.11, .014, .036], NI, .005),
                                              rbox("plate", [.265, -.012, 0], [.07, .012, .095], NI, .005),
                                              grp("screws", [cyl("s", [.275, -.02, .03], .009, .008, NI2, mirror="z")])], at=[0, .278, 0], rotate=[10, 0, 0])]))
    light = [lathe("bowl", [0, 0, 0], [[0, .063], [.06, .067], [.11, .085], [.128, .11], [.128, .14], [.15, .155], [.14, .172], [0, .1721]], SHADE)]
    chain = [rod("chain", [.085, .185, .085], [.085, .012, .085], .0045, NI2),
             grp("beads", [ball("bead", [.085, .1, .085], .012, NI)], repeat=lin(1, 7, 1, 0, .022, 0)),
             lathe("pull", [.085, 0, .085], [[0, 0], [.012, .002], [.014, .014], [.006, .034], [0, .036]], NI)]
    t = tags("ceiling_fan", ["fan", "ceiling light fan"], {"Steel": "stainless_steel", "Wood_blades": "plywood", "Steel_blades": "stainless_steel", "Lamp": "lamp"},
             mount="ceiling", hollow=["Steel", "Steel_blades"],
             parts={"blades": {"layers": ["Wood_blades", "Steel_blades"], "joint": "spin", "pivot": [0, .28, 0], "axis": [0, 1, 0]}})
    write(HH / "ceiling_fan", "Ceiling fan: canopy and downrod, brushed-nickel motor housing, five pale wooden blades on screwed blade irons, a frosted bowl light with finial and a beaded pull chain. The blades spin.",
          t, [L("Steel", body + chain, .3, .8), L("Wood_blades", blades, .5), L("Steel_blades", iron, .3, .8), L("Lamp", light, .3)])


# ------------------------------------------------------------------ clothes iron
def lens():
    """Keeps a lens in plan: rounded sides that narrow toward the back."""
    return [cyl(f"side{i}", [x, .15, 0], .204, .6, "#98a1a9", mode="intersect") for i, x in enumerate((-.137, .137))]


def clothes_iron():
    WH, GR, PLATE, HOLE, CORD = "#fafaf8", "#98a1a9", "#d3d7da", "#4a4e53", "#e8e8e4"
    def outline(n, a, heel, ys, tip, z, depth, c, **k):
        """Soleplate outline facing +z: half width a, heel at y=heel, straight to ys, pointed at y=tip."""
        h = tip - ys; R = (h * h + a * a) / (2 * a)
        return grp(n, [box("low", [0, (heel + ys) / 2, z], r4([2 * a, ys - heel + .002, depth]), c),
                       grp("point", [cyl("l", [R - a, ys, z], R, depth, c, axis="z"),
                                     cyl("r", [a - R, ys, z], R, depth, c, axis="z", mode="intersect"),
                                     box("up", [0, ys + .25, z], [.5, .5, depth + .02], c, mode="intersect")])], **k)
    plate = [outline("sole", .07, .064, .115, .31, .038, .012, PLATE),
             box("low_mid", [0, .05, .038], [.09, .032, .012], PLATE), cyl("corner", [.045, .059, .038], .025, .012, PLATE, axis="z", mirror="x")]
    for i, (x, y) in enumerate([(.048, .058), (.051, .075), (.052, .095), (.05, .12), (.046, .145), (.04, .17), (.033, .195), (.025, .218), (.016, .24), (.006, .258),
                                (.032, .065), (.035, .09), (.033, .12), (.028, .15), (.019, .18)]):
        plate.append(cyl(f"h{i}", [x, y, .044], .0047, .008, HOLE, axis="z", mode="sub", mirror="x"))
    plate += [cyl("h_tip", [0, .278, .044], .0047, .008, HOLE, axis="z", mode="sub"),
              box("groove", [0, .1, .045], [.004, .09, .006], HOLE, mode="sub")]
    body = [outline("skirt", .067, .004, .112, .303, .017, .032, WH),
            grp("shell", [outline("s", .062, .004, .105, .292, -.04, .1, WH),
                          cyl("curve", [0, .07, .2045], .3145, .3, WH, axis="x", mode="intersect"),
                          *[dict(x, color=WH) for x in lens()]]),
            rbox("heel", [0, .031, -.035], [.142, .058, .158], WH, .022),
            rbox("label", [0, .026, .044], [.07, .018, .006], GR, .003),
            grp("window", [box("w", [0, .12, -.052], [.3, .09, .05], GR), cyl("top", [0, .165, -.052], .025, .3, GR, axis="x"), cyl("bot", [0, .075, -.052], .025, .3, GR, axis="x")], mode="sub")]
    grip = [grp("cheek", [box("c", [0, .128, -.045], [.135, .14, .075], GR, round=.6), box("w", [0, .12, -.052], [.3, .1, .052], GR, mode="sub", round=.9),
                          outline("clip", .0645, .004, .105, .298, -.042, .1, GR, mode="intersect"),
                          cyl("curve", [0, .07, .2045], .318, .3, GR, axis="x", mode="intersect"),
                          grp("lens", [cyl(f"s{i}", [x, .15, 0], .207, .6, GR, mode="intersect") for i, x in enumerate((-.137, .137))], mode="intersect")]),
            rbox("button", [0, .2, -.066], [.03, .045, .024], GR, .01),
            rbox("button2", [0, .14, -.092], [.024, .026, .022], "#5f87a8", .008),
            rbox("badge", [0, .03, -.108], [.075, .02, .008], GR, .003)]
    def big(pts): return [[2 * q for q in p] for p in pts]
    cord = [grp("cord", [spl("c", big([[.045, .035, -.07], [.085, .022, -.065], [.125, .012, -.035], [.15, .012, .0]]), CORD, .016)], size=.5),
            rod("boot", [.045, .036, -.07], [.082, .023, -.066], .012, GR),
            rod("plug", [.148, .012, -.004], [.162, .012, .022], .013, CORD)]
    for l in (body, grip, plate, cord):
        l[:] = [grp("fit", list(l), size=.955)]
    t = tags("iron", ["clothes iron", "steam iron", "flat iron"], {"Plastic": "plastic", "Grey": "plastic", "Steel": "stainless_steel", "Cord": "rubber"}, mount="surface", hollow=["Plastic"])
    write(HH / "clothes_iron", "Steam iron standing on its heel: pointed steel soleplate with rows of steam holes, white body with an open handle and grey grip panels, temperature buttons and a short flex with a boot.",
          t, [L("Plastic", body, .25), L("Grey", grip, .3), L("Steel", plate, .2, .85), L("Cord", cord, .6)])


# ------------------------------------------------------------------ fireplace
def fireplace():
    MORT, BR = "#d3c7b3", ("#bf9a79", "#caa888", "#ad8768", "#d0b395")
    WOOD, WOOD2, IRON = "#7c4f30", "#69422a", "#2a2a2c"
    CH, BED, y0 = .076, .011, .095
    brick, core, extra = [], [], []
    def course(i, y, w, zb, zf, seg=.2):
        cy = y + (CH - BED) / 2
        brick.append(box(f"c{i}", [0, cy, (zb + zf) / 2], r4([w, CH - BED, zf - zb]), BR[0]))
        core.append(box(f"m{i}", [0, y + CH / 2, (zb + zf) / 2], r4([w - .016, CH + .004, zf - zb - .016]), MORT))
        n = int((w - .05) / seg)
        off = (i % 2) * seg / 2
        def joints(nm, at, size, rep): extra.append(box(f"{nm}{i}", r4(at), r4(size), MORT, mode="sub", repeat=rep))
        for nm, z in (("hf", zf), ("hb", zb)):
            joints(nm, [off - seg / 4, cy, z], [.011, CH - BED + .002, .016], lin(n, 1, 1, seg, 0, 0))
        m = max(1, int((zf - zb - .04) / .17))
        for nm, x in (("sl", -w / 2), ("sr", w / 2)):
            joints(nm, [x, cy, (zb + zf) / 2 + (i % 2 - .5) * .085], [.016, CH - BED + .002, .011], lin(1, 1, m, 0, 0, .17))
        import random
        rnd = random.Random(31 + i)
        for k in range(3):
            j = rnd.randrange(n)
            x = off - seg / 4 + (j - (n - 1) / 2) * seg + seg / 2
            if abs(x) + seg / 2 < w / 2 and not (y < .86 and abs(x) < .5):
                extra.append(box(f"v{i}_{k}", r4([x, cy, zf - .004]), r4([seg - .013, CH - BED - .002, .012]), BR[1 + k % 3]))
    i = 0
    while y0 + i * CH < 1.04:
        course(i, y0 + i * CH, 1.34, -.19, .17); i += 1
    ym = y0 + i * CH
    j = 0
    while ym + j * CH < 1.65:
        y = ym + j * CH
        w = max(.86, 1.26 - max(0, y - ym - .06) * 1.02)
        course(i + j, y, w, -.19, .1 if w > .86 else .08); j += 1
    top = ym + j * CH
    fw, fh = .72, .68
    hole = lambda n, c: box(n, [0, y0 + fh / 2, .09], [fw, fh, .46], c, mode="sub")
    arch = []
    R, cyA = .95, y0 + fh - .895
    for k in range(-5, 6):
        a = k * 4.6
        x, y = (R) * math.sin(math.radians(a)), cyA + R * math.cos(math.radians(a))
        arch.append(box(f"a{k}", r4([x, y + .045, .166]), [.066, .17, .022], BR[1 + k % 3], rotate=[0, 0, -a]))
    arch.insert(0, box("arch_mortar", [0, y0 + fh + .08, .158], [.9, .2, .024], MORT))
    body = [grp("mortar", core + [hole("hm", "#2f2420")]), grp("bricks", brick + extra + [hole("hb", "#4a352b")] )]
    body += [grp("arch", arch + [cyl("under", [0, cyA, .17], R - .04, .06, "#4a352b", axis="z", mode="sub")]),
             grp("lining", [box("back", [0, y0 + fh / 2, -.13], [fw + .02, fh + .02, .03], "#43302a"),
                            box("bj", [0, y0 + fh / 2, -.115], [fw, .008, .012], "#221916", mode="sub", repeat=lin(1, 8, 1, 0, .078, 0))]),
             rbox("cap", [0, top + .012, -.055], [.92, .035, .29], BR[2], .006)]
    hearth = [rbox("slab", [0, y0 / 2, .075], [1.62, y0, .56], "#a89179", .012),
              box("j_top", [0, y0, .265], [.012, .014, .2], MORT, mode="sub", repeat=lin(6, 1, 1, .265, 0, 0)),
              box("j_front", [0, y0 / 2, .355], [.012, y0 + .02, .014], MORT, mode="sub", repeat=lin(6, 1, 1, .265, 0, 0)),
              box("j_side", [0, y0 / 2, .2], [1.64, y0 + .02, .012], MORT, mode="sub", rotate=[0, 0, 0]) if False else box("j_long", [0, y0, .17], [1.64, .014, .012], MORT, mode="sub")]
    wood = [rbox("shelf", [0, ym + .03, .03], [1.58, .09, .46], WOOD, .012),
            rbox("under", [0, ym - .03, .02], [1.46, .035, .38], WOOD2, .008),
            grp("corbel", [box("c", [.5, ym - .12, .205], [.1, .16, .09], WOOD2, round=.08),
                           cyl("scoop", [.5, ym - .205, .265], .08, .14, WOOD2, axis="x", mode="sub")], mirror="x")]
    zi = .0
    iron = [grp("frame", [rbox("f", [0, y0 + fh / 2 - .01, .168], [fw + .02, fh - .01, .022], IRON, .006),
                          box("open", [0, y0 + fh / 2 - .04, .168], [fw - .06, fh - .01, .1], IRON, mode="sub"),
                          cyl("arc", [0, cyA, .17], R - .05, .08, IRON, axis="z", mode="intersect")]),
            grp("grate", [rod("bar", [.0, y0 + .065, -.07], [.0, y0 + .065, .15], .012, IRON)], repeat=lin(5, 1, 1, .11, 0, 0)),
            rod("g_front", [-.25, y0 + .065, .13], [.25, y0 + .065, .13], .015, IRON), rod("g_back", [-.25, y0 + .065, -.06], [.25, y0 + .065, -.06], .015, IRON),
            grp("g_feet", [rod("l", [.23, y0 - .004, .13], [.23, y0 + .065, .13], .015, IRON), rod("l2", [.23, y0 - .004, -.06], [.23, y0 + .065, -.06], .015, IRON),
                           rod("up", [.245, y0 + .065, .13], [.245, y0 + .16, .13], .012, IRON), ball("knob", [.245, y0 + .17, .13], .038, IRON)], mirror="x")]
    def log(n, a, b, r):
        d = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(v * v for v in d)); u = [v / l for v in d]
        ends = lambda p, s, nm: rod(nm, [p[k] - u[k] * .006 * s for k in range(3)], [p[k] + u[k] * .004 * s for k in range(3)], r * .8, "#c29a6b", round=.1)
        return [rod(n, a, b, r, "#54392a", round=.15), ends(a, -1, n + "a"), ends(b, 1, n + "b")]
    logs = log("l1", [-.24, y0 + .13, .075], [.23, y0 + .13, .055], .055) + log("l2", [-.21, y0 + .125, -.035], [.24, y0 + .125, -.025], .05) + log("l3", [-.17, y0 + .2, -.04], [.16, y0 + .235, .09], .048)
    t = tags("fireplace", ["hearth", "chimney", "brick fireplace", "mantelpiece"], {"Brick": "brick", "Stone": "stone", "Wood": "oak", "Iron": "cast_iron", "Wood_logs": "log"},
             sockets={"flame": {"for": "fire", "at": r4([0, y0 + .2, .03]), "size": .3}},
             parts={"logs": {"layers": ["Wood_logs"], "joint": "loose"}})
    write(HH / "fireplace", "Brick fireplace: tiled hearth slab, coursed brick surround with a segmental soldier arch, black iron frame and log grate with three split logs, oak mantel on two corbels, stepped chimney breast. Unlit, fire socket on the logs.",
          t, [L("Brick", body, .9), L("Stone", hearth, .8), L("Wood", wood, .6), L("Iron", iron, .5, .6), L("Wood_logs", logs, .9)])


ALL = {f.__name__: f for f in (safe, shoe_rack, sofa, standing_mirror, step_stool)}
ALL.update({f.__name__: f for f in (wardrobe, bathroom_sink, ceiling_fan, clothes_iron, fireplace)})
# MORE
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
