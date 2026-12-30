"""EV2 b24: tech, sport and play things, real size, in metres.
Usage: python tools/designs/ev2_b24.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

TECH = ROOT / "everyday/props/tech"
TOYS = ROOT / "everyday/props/toys"
r5 = lambda v: [round(float(q), 5) for q in v]


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r5(a), "to": r5(b), "radius": r, "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, **k):
    return {"name": n, "points": [r5(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def up(x, f):
    if isinstance(x, list): return [up(q, f) for q in x]
    y = dict(x); m = lambda v: r5([q * f for q in v])
    for k in ("at", "from", "to"):
        if k in y: y[k] = m(y[k])
    if isinstance(y.get("size"), list): y["size"] = m(y["size"])
    for k in ("radius", "blend", "major", "minor"):
        if k in y: y[k] = round(y[k] * f, 5)
    for k in ("points", "profile"):
        if k in y: y[k] = [m(p) for p in y[k]]
    if "repeat" in y:
        r = dict(y["repeat"])
        if "steps" in r: r["steps"] = m(r["steps"])
        if "radius" in r: r["radius"] = round(r["radius"] * f, 5)
        y["repeat"] = r
    if "children" in y: y["children"] = up(y["children"], f)
    return y


def fine(n, shapes, f=5, **k):
    return grp(n, up(shapes, f), size=round(1 / f, 6), **k)


def torus(n, at, major, minor, c, axis="y", **k):
    return {"preset": "torus", "name": n, "at": r5(at), "major": major, "minor": minor, "axis": axis, "color": c, **k}


def rbox(n, at, size, c, r=.004, **k):
    return box(n, r5(at), r5(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def rrect(n, at, w, h, t, R, c, plane="xz", e=0, **k):
    """Rounded rectangle prism: w along x, h along the plane's other axis, thickness t; corner radius R, edge radius e."""
    R = min(R, w / 2, h / 2)
    if plane == "xy": k["rotate"] = [90, 0, 0]
    return box(n, r5(at), r5([w, t, h]), c, bevel=round(min(1, 2 * R / min(w, h)), 3), round=round(min(1, 2 * e / min(w, h, t)), 3) if e else 0, **k)


def tags(is_, aka, mats, mount="surface", setting=("home",), hollow=(), parts=None, sockets=None, contents=None):
    lay = {n: ({"material": m} if isinstance(m, str) else dict(m)) for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    if contents: t["contents"] = contents
    return t


def write(d, about, tg, layers, cand="c01"):
    p = d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(d.name, cand, "written")


def loose(*layers): return {"layers": list(layers), "joint": "loose"}
def hinge(pivot, axis, *layers): return {"layers": list(layers), "joint": "hinge", "pivot": pivot, "axis": axis}
def spin(pivot, axis, *layers): return {"layers": list(layers), "joint": "spin", "pivot": pivot, "axis": axis}
def slab(n, x0, x1, y0, y1, z0, z1, c, **k):
    return box(n, r5([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), r5([x1-x0, y1-y0, z1-z0]), c, **k)
def half(n, p, nrm_deg, c, B=1.0, **k):
    """Keeps what is behind the plane through p whose normal is +Z tipped up by nrm_deg (intersect)."""
    a = math.radians(nrm_deg); n_ = (0, math.sin(a), math.cos(a))
    return box(n, r5([p[i] - n_[i]*B/2 for i in range(3)]), [B, B, B], c, rotate=[-nrm_deg, 0, 0], mode="intersect", **k)


# ------------------------------------------------------------------ magnet
def magnet():
    R, r, H, c = .05, .022, .024, -.02
    mid = (R + r) / 2; w = R - r
    def arm(sx, col):
        clip = slab("half", 0 if sx > 0 else -.07, .07 if sx > 0 else 0, -.01, .05, c - .07, c, col, mode="intersect")
        bend = grp("bend", [cyl("o", [0, H/2, c], R, H, col, round=.18), cyl("i", [0, H/2, c], r, H + .02, col, mode="sub"), clip])
        leg = rbox("leg", [sx*mid, H/2, c + .031], [w, H, .064], col, .0028)
        return [bend, leg]
    tips = [rbox("tip", [mid, H/2, c + .076], [w + .0006, H + .0006, .028], "#cfd2d4", .003, mirror="x")]
    layers = [L("Iron_north", arm(-1, "#c4312c"), .35, .1), L("Iron_south", arm(1, "#2d63a8"), .35, .1), L("Steel", tips, .3, .8)]
    tg = tags("magnet", ["horseshoe magnet", "fridge magnet", "bar magnet"], {"Iron_north": {"material": "iron", "finish": ["painted"]}, "Iron_south": {"material": "iron", "finish": ["painted"]}, "Steel": "steel"}, setting=("home", "school"))
    return TECH/"magnet", "Horseshoe magnet lying flat: a square U bar, one half red, one blue, bare steel pole tips, open end to the front.", tg, layers


# ------------------------------------------------------------------ radio
def radio():
    W, H, D, y0 = .30, .185, .086, .011
    cy = y0 + H/2; top = y0 + H; f = D/2
    WOOD, CREAM, DARK, ST = "#8a4f2e", "#e3d3ac", "#1d1b1a", "#c6c4bd"
    case = [rrect("case", [0, cy, 0], W, H, D, .026, WOOD, plane="xy", e=.007),
            rrect("front_recess", [0, cy, f], W - .026, H - .026, .014, .016, "#6d3d22", plane="xy", mode="sub"),
            slab("back_door", -.105, .105, y0 + .03, y0 + .09, -f - .004, -f + .003, "#5e3520", mode="seam", blend=.0018),
            box("back_vent", [0, cy + .045, -f], [.17, .006, .008], "#3a2014", mode="sub", repeat=lin(1, 4, 1, 0, .014, 0))]
    feet = [rbox("foot", [.11, y0/2 + .001, .02], [.03, y0 + .002, .022], DARK, .003, mirror="x"), rbox("foot_back", [.11, y0/2 + .001, -.022], [.03, y0 + .002, .022], DARK, .003, mirror="x")]
    pf = f - .0025
    face = [rrect("panel", [0, cy, pf - .005], W - .032, H - .032, .01, .012, CREAM, plane="xy"),
            box("slot", [-.058, y0 + .068, pf], [.125, .0048, .008], "#6b5a41", mode="sub", repeat=lin(1, 9, 1, 0, .0105, 0))]
    dy = top - .047
    dial = [rrect("window", [0, dy, pf], .252, .046, .004, .004, DARK, plane="xy"),
            box("scale", [-.008, dy + .006, pf + .002], [.0022, .008, .0012], "#d8c692", repeat=lin(17, 1, 1, .0085, 0, 0)),
            box("scale2", [-.008, dy - .009, pf + .002], [.004, .004, .0012], "#d8c692", repeat=lin(11, 1, 1, .013, 0, 0)),
            box("band", [-.008, dy - .002, pf + .0022], [.145, .0022, .0012], "#c8772c"),
            box("needle", [.022, dy, pf + .0028], [.0028, .036, .0014], "#d8382a"),
            rbox("magic_eye", [-.106, dy, pf + .002], [.02, .022, .002], "#cfc5a8", .002),
            rbox("meter", [.102, dy, pf + .002], [.026, .016, .002], "#e8e2c8", .002)]
    knobs = []
    for i, (y, rr) in enumerate([(y0 + .088, .025), (y0 + .040, .018)]):
        knobs += [cyl(f"collar{i}", [.084, y, pf + .002], rr + .004, .006, "#8d7a55", axis="z"),
                  cyl(f"knob{i}", [.084, y, pf + .012], rr, .018, ST, axis="z", round=.25),
                  box(f"mark{i}", [.084, y + rr*.55, pf + .021], [.0028, rr*.6, .002], DARK)]
    hy = top + .043
    handle = [cyl("pivot", [W/2, cy + .048, 0], .012, .012, ST, axis="x", mirror="x", round=.2),
              rod("arm", [W/2 + .006, cy + .048, 0], [W/2 - .006, hy, 0], .0045, ST, mirror="x"),
              rod("bar", [-W/2 + .006, hy, 0], [W/2 - .006, hy, 0], .0042, ST)]
    grip = [cyl("grip", [0, hy, 0], .009, W - .05, DARK, axis="x", round=.35),
            rbox("keys", [-.085, top + .003, .008], [.022, .009, .026], DARK, .002, repeat=lin(3, 1, 1, .028, 0, 0))]
    a, b = (.105, top + .006, -.028), (-.098, top + .128, -.028)
    antenna = [rbox("socket", [.105, top + .004, -.028], [.024, .012, .016], ST, .003),
               rod("low", a, (0, top + .0687, -.028), .0042, ST), rod("high", (0, top + .0687, -.028), b, .003, ST), ball("tip", b, .011, ST)]
    layers = [L("Wood", case, .45), L("Plastic_face", face, .4), L("Glass", dial, .15), L("Steel", knobs + handle + antenna, .3, .8), L("Plastic", feet + grip, .45)]
    tg = tags("radio", ["transistor radio", "wireless", "portable radio"], {"Wood": {"material": "lumber", "finish": ["lacquered"]}, "Plastic_face": "plastic", "Glass": "clear_glass", "Steel": "steel", "Plastic": "plastic"}, hollow=("Wood",))
    return TECH/"radio", "Old portable radio: rounded wooden case, cream front with tuning window and slatted speaker, two stacked knobs, carry handle, telescopic aerial.", tg, layers


# ------------------------------------------------------------------ robot vacuum
def robot_vacuum():
    BK, SV, RUB = "#3b3d42", "#b9bdc1", "#1b1b1d"
    body = [lathe("shell", [0, .05, 0], [[0, -.038], [.155, -.0375], [.17, -.024], [.17, .022], [.164, .032], [.154, .0365], [0, .037]], BK),
            torus("side_groove", [0, .05, 0], .1705, .0022, "#101012", mode="sub"),
            box("bumper_gap", [.14, .045, .1], [.004, .06, .07], "#101012", rotate=[0, 54, 0], mode="seam", blend=.0022, mirror="x"),
            slab("bin_line", -.085, .085, .025, .066, -.19, -.135, "#101012", mode="seam", blend=.0022),
            box("roller_bay", [0, .012, .0], [.17, .022, .05], "#0d0d0f", mode="sub")]
    silver = [grp("ring", [cyl("o", [0, .087, 0], .134, .006, SV, round=.3), cyl("i", [0, .087, 0], .096, .03, SV, mode="sub"),
                           box("tab_gap", [0, .087, -.115], [.052, .02, .05], SV, mode="sub")]),
              cyl("button", [0, .0925, .012], .024, .006, SV, round=.4),
              torus("button_ring", [0, .0915, .012], .031, .0022, "#8a9096")]
    lid = [cyl("disc", [0, .087, 0], .0945, .007, "#17181a", round=.35),
           rbox("catch", [0, .0875, -.113], [.042, .01, .034], "#17181a", .003),
           rbox("catch_lip", [0, .093, -.103], [.028, .004, .008], "#63676b", .0015),
           cyl("sensor", [0, .088, .075], .007, .006, "#3c4045", round=.3)]
    wheels = [cyl("wheel", [.105, .022, -.012], .022, .02, RUB, axis="x", round=.25, mirror="x"),
              cyl("hub", [.116, .022, -.012], .009, .004, "#55585c", axis="x", mirror="x"),
              cyl("caster", [0, .012, .12], .012, .012, RUB, axis="x", round=.35)]
    roller = [cyl("roller", [0, .015, 0], .014, .164, "#3a3c40", axis="x", round=.2), box("fin", [0, .006, 0], [.03, .004, .004], RUB, rotate=[0, 35, 0], repeat=lin(5, 1, 1, .03, 0, 0))]
    bx, bz = -.118, .118
    brush = [cyl("hub", [bx, .0085, bz], .018, .009, RUB, round=.3), cyl("stem", [bx, .016, bz], .007, .012, RUB)]
    for i, a in enumerate((100, 220, 340)):
        e = (bx + .085*math.cos(math.radians(a + 85)), .004, bz + .085*math.sin(math.radians(a + 85)))
        brush += [rod(f"arm{i}", (bx, .007, bz), e, .0036, "#8b8f93"), ball(f"tuft{i}", e, [.012, .008, .012], "#8b8f93")]
    layers = [L("Plastic", body + lid, .35), L("Plastic_silver", silver, .3, .4), L("Rubber_wheels", wheels, .7), L("Plastic_roller", roller, .6), L("Rubber_brush", brush, .7)]
    tg = tags("robot_vacuum", ["roomba", "vacuum robot", "robot cleaner", "vacuum cleaner"], {"Plastic": "plastic", "Plastic_silver": "plastic", "Rubber_wheels": "rubber", "Plastic_roller": "plastic", "Rubber_brush": "rubber"}, mount="ground", hollow=("Plastic",),
              parts={"wheels": spin([0, .022, -.012], [1, 0, 0], "Rubber_wheels"), "roller": spin([0, .015, 0], [1, 0, 0], "Plastic_roller"), "side_brush": spin([bx, .012, bz], [0, 1, 0], "Rubber_brush")})
    return TECH/"robot_vacuum", "Round robot vacuum: black shell with a silver ring on top, dark lid with one button, bumper and bin seams, side brush, wheels, caster and roller underneath.", tg, layers


# ------------------------------------------------------------------ satellite dish
def satellite_dish():
    W, H, R, T = .76, .88, 1.1, .016
    tilt, cy, cz = -20, .69, .0
    a = math.radians(-tilt)
    def wp(x, y, z):  # dish local -> world
        return (x, cy + y*math.cos(a) + z*math.sin(a), cz - y*math.sin(a) + z*math.cos(a))
    WH, GR, DK = "#d9dbdc", "#a6abb0", "#5c6166"
    ell = lambda n, k, z0, z1, c, **q: S("cylinder", n, [0, 0, (z0+z1)/2], [W+k, z1-z0, H+k], c, rotate=[90, 0, 0], **q)
    def shell(n, out, inn, grow, c, **q):
        return grp(n, [ball("o", [0, 0, R], 2*(R+out), c), ball("i", [0, 0, R], 2*(R-inn), c, mode="sub"), ell("clip", grow, -.1, .2, c, mode="intersect")], **q)
    dish = grp("dish", [shell("bowl", T, 0, 0, WH),
                        grp("rim", [ball("o", [0, 0, R], 2*(R+T+.002), "#c4c7c9"), ball("i", [0, 0, R], 2*(R-.006), "#c4c7c9", mode="sub"),
                                    ell("out", .012, -.1, .2, "#c4c7c9", mode="intersect"), ell("in", -.022, -.2, .3, "#c4c7c9", mode="sub")]),
                        cyl("screw", [.075, .065, .006], .009, .012, DK, axis="z", mirror="x", round=.3),
                        cyl("screw_low", [.075, -.085, .0075], .009, .012, DK, axis="z", mirror="x", round=.3)], at=[0, cy, cz], rotate=[tilt, 0, 0])
    back = grp("bracket", [rrect("plate", [0, -.03, -.03], .22, .26, .03, .03, GR, plane="xy", e=.004),
                           rbox("yoke", [.055, -.03, -.065], [.022, .09, .08], GR, .005, mirror="x"),
                           cyl("bolt", [.085, -.03, -.075], .016, .2 - .14, DK, axis="x", mirror="x")], at=[0, cy, cz], rotate=[tilt, 0, 0])
    piv = wp(0, -.03, -.085)
    wz = -.30
    mount = [rbox("wall_plate", [0, .11, wz], [.17, .22, .022], GR, .006),
             cyl("screw", [.055, .175, wz+.013], .012, .012, DK, axis="z", mirror="x", round=.3), cyl("screw_b", [.055, .045, wz+.013], .012, .012, DK, axis="z", mirror="x", round=.3),
             cyl("boss", [0, .11, wz+.03], .045, .05, GR, axis="z", round=.2),
             spl("pole", [(0, .11, wz+.04, .03), (0, .17, wz+.16, .03), (0, .34, -.135, .03), (0, piv[1]+.01, piv[2]-.005, .03)], GR),
             cyl("pivot", [0, piv[1], piv[2]], .036, .13, GR, axis="x", round=.2)]
    base = wp(0, -.40, .05); foot = wp(0, -.50, .06); tip = wp(0, -.34, .50)
    arm = [rod("drop", wp(0, -.04, -.09), foot, .02, GR), rod("arm", foot, tip, .019, GR), ball("elbow", foot, .044, GR),
           rbox("clip", wp(0, -.43, .015), [.07, .08, .05], GR, .01)]
    aim = wp(0, -.05, .0); d = [aim[i]-tip[i] for i in range(3)]; n = math.sqrt(sum(q*q for q in d)); d = [q/n for q in d]
    al = lambda t, dy=0: (tip[0], tip[1]+d[1]*t+dy, tip[2]+d[2]*t)
    lnb = [rod("stem", tip, (tip[0], tip[1]+.05, tip[2]), .017, GR),
           rod("body", al(-.055, .065), al(.045, .065), .034, "#c6c9cc", round=.25),
           rod("horn", al(.03, .065), al(.085, .065), .046, "#d9dbdc", round=.3),
           ball("cap", al(.08, .065), .06, "#8d9297"),
           rod("plug", al(-.085, .065), al(-.05, .065), .012, DK)]
    cable = [spl("cable", [(*al(-.08, .065), .01), (0, tip[1]-.035, tip[2]+.05, .01), (0, (tip[1]+foot[1])/2-.04, (tip[2]+foot[2])/2, .01), (0, foot[1]-.008, foot[2]+.01, .01)], "#3b3e42")]
    layers = [L("Steel_dish", [dish], .45, .3), L("Steel", [back] + mount + arm, .45, .6), L("Plastic", lnb, .4), L("Rubber", cable, .7)]
    tg = tags("satellite_dish", ["dish antenna", "tv dish", "parabolic antenna"], {"Steel_dish": {"material": "steel", "finish": ["painted"]}, "Steel": "steel", "Plastic": "plastic", "Rubber": "rubber"}, mount="wall", setting=("home", "street"))
    return TECH/"satellite_dish", "Home satellite dish on a wall bracket: shallow oval bowl with a rolled rim, bent mast, feed arm with the receiver horn and its cable.", tg, layers


# ------------------------------------------------------------------ solar panel
def solar_panel():
    W, D, T, tilt, cy = 1.98, 1.18, .05, 34, .72
    AL, BLUE, LINE, ST = "#c9cdd1", "#243f78", "#8fa6cc", "#8d9399"
    a = math.radians(tilt); mx, mz = .48, .565
    frame = [box("frame", [0, 0, 0], [W, T, D], AL, round=.12),
             box("pocket", [0, T/2, 0], [mx-.028, .03, mz-.028], "#aeb3b8", mode="sub", repeat=lin(4, 1, 2, mx, 0, mz)),
             box("back_hollow", [0, -T/2, 0], [W-.09, .03, D-.09], "#9aa0a6", mode="sub"),
             box("junction", [0, -T/2+.006, -.3], [.2, .032, .12], "#33363a", round=.15)]
    glass = [box("cells", [0, T/2-.014, 0], [mx-.02, .014, mz-.02], BLUE, repeat=lin(4, 1, 2, mx, 0, mz)),
             grp("vlines", [box("v", [0, T/2-.0068, 0], [.0055, .003, mz-.03], LINE, repeat=lin(3, 1, 1, .113, 0, 0))], repeat=lin(4, 1, 2, mx, 0, mz)),
             grp("hlines", [box("h", [0, T/2-.0064, 0], [mx-.03, .003, .0055], LINE, repeat=lin(1, 1, 4, 0, 0, .107))], repeat=lin(4, 1, 2, mx, 0, mz))]
    tg_ = lambda n, k: grp(n, k, at=[0, cy, 0], rotate=[tilt, 0, 0])
    under = lambda z: cy - z*math.tan(a) - (T/2 + .045)/math.cos(a)
    stand = []
    for nm, z in (("front", .30), ("back", -.34)):
        y = under(z)
        stand += [box(f"{nm}_leg", [.68, y/2+.01, z], [.055, y, .055], ST, round=.15, mirror="x"),
                  rbox(f"{nm}_foot", [.68, .012, z], [.17, .024, .17], "#a9a59c", .005, mirror="x"),
                  cyl(f"{nm}_bolt", [.735, .028, z+.055], .012, .012, "#4a4d50", mirror="x"),
                  rbox(f"{nm}_head", [.68, y, z], [.075, .06, .075], ST, .006, mirror="x")]
    stand += [rod("brace", (.68, .12, .30), (.68, under(-.34)-.08, -.34), .018, ST, mirror="x"),
              rod("tie", (-.68, .3, -.34), (.68, .3, -.34), .018, ST)]
    rails = [rbox("rail", [0, -T/2-.02, z*math.cos(a)], [W-.2, .055, .05], ST, .006) for z in ()]
    rails = [rbox("rail_f", [0, -T/2-.015, .30/math.cos(a)], [1.6, .055, .06], ST, .006), rbox("rail_b", [0, -T/2-.015, -.34/math.cos(a)], [1.6, .055, .06], ST, .006)]
    layers = [L("Aluminium", [tg_("panel", frame)], .35, .8), L("Glass", [tg_("glazing", glass)], .12, .1), L("Steel", stand + [tg_("rails", rails)], .45, .7)]
    tg = tags("solar_panel", ["solar cell", "photovoltaic panel", "solar array"], {"Aluminium": "aluminium", "Glass": "clear_glass", "Steel": "steel"}, mount="ground", setting=("street", "farm"))
    return TECH/"solar_panel", "Ground solar array: eight blue cell modules in an aluminium frame, tilted, on a steel stand with four footed legs and braces.", tg, layers


# ------------------------------------------------------------------ tablet
def tablet():
    W, H, T = .262, .19, .0095
    F = T/2
    shell = rrect("shell", [0, H/2, -.0006], W, H, T - .0012, .017, "#6a6e75", plane="xy", e=.0035)
    buttons = [rbox("power", [W/2 - .045, H, 0], [.028, .004, .004], "#55595f", .0015), rbox("volume", [W/2, H - .045, 0], [.004, .036, .004], "#55595f", .0015),
               cyl("lens", [-W/2 + .026, H - .026, -F - .0002], .0085, .003, "#55595f", axis="z", round=.3)]
    sw, sh, sy = .214, .168, H/2
    def scr(n, z, kids): return grp(n, kids + [slab("clip", -sw/2, sw/2, sy - sh/2, sy + sh/2, F - .004, F + .01, "#000000", mode="intersect")])
    front = [rrect("glass", [0, H/2, F - .0014], W - .006, H - .006, .0028, .015, "#1c1d21", plane="xy"),
             box("sky", [0, sy, F], [sw, sh, .0012], "#e9f1e4"),
             *[box(f"sky{i}", [0, sy + sh/2 - sh*(.05 + .04*i), F + .0007 - .00009*i], [sw, sh*(.1 + .08*i), .0012], c) for i, c in reversed(list(enumerate(["#a6cdec", "#b4d5ee", "#c2deec", "#d0e6ea", "#dcece8", "#e3efe6"])))],
             scr("far", 0, [cyl("h1", [-.06, sy - .197, F + .0012], .184, .0012, "#b4d3a8", axis="z"), cyl("h2", [.08, sy - .219, F + .0012], .205, .0012, "#b4d3a8", axis="z")]),
             scr("mid", 0, [cyl("h3", [.03, sy - .33, F + .0015], .31, .0012, "#94c170", axis="z"), cyl("h4", [-.11, sy - .22, F + .0015], .196, .0012, "#94c170", axis="z")]),
             scr("near", 0, [cyl("h5", [-.08, sy - .46, F + .0018], .418, .0012, "#76a64c", axis="z"), cyl("h6", [.13, sy - .3, F + .0018], .252, .0012, "#76a64c", axis="z")]),
             torus("home", [W/2 - .012, H/2, F - .0003], .0055, .001, "#6a6e74", axis="z"),
             cyl("camera", [-W/2 + .012, H/2, F - .0004], .0028, .0015, "#2b3b55", axis="z")]
    lean = math.radians(12)
    body = grp("lean", [shell] + buttons, at=[0, .0012, .02], rotate=[-12, 0, 0])
    glass = grp("lean", front, at=[0, .0012, .02], rotate=[-12, 0, 0])
    y1, z1 = .112*math.cos(lean), .02 - .112*math.sin(lean) - .0045
    z0 = -.05
    ang = math.degrees(math.atan2(z1 - z0, y1)); ln = math.hypot(y1, z1 - z0)
    stand = [grp("flap", [rrect("leaf", [0, 0, 0], .11, ln, .0045, .01, "#70747b", plane="xy", e=.0018)], at=[0, y1/2 + .0015, (z0 + z1)/2], rotate=[ang, 0, 0])]
    layers = [L("Aluminium", [body], .35, .8), L("Glass", [glass], .12), L("Aluminium_stand", stand, .35, .8)]
    tg = tags("tablet", ["tablet computer", "ipad", "touchscreen", "screen"], {"Aluminium": "aluminium", "Glass": "clear_glass", "Aluminium_stand": "aluminium"}, setting=("home", "office"),
              parts={"stand": hinge([0, r5([y1])[0], r5([z1])[0]], [1, 0, 0], "Aluminium_stand")})
    return TECH/"tablet", "Tablet computer leaning on its fold-out stand: dark shell with rounded corners, black bezel, a calm hill landscape on the screen, side buttons and back camera.", tg, layers


# ------------------------------------------------------------------ telephone
def telephone():
    BK, BK2, SV = "#4c4f56", "#5a5e66", "#d5d8dc"
    th = 43
    P = (0, .048, .083)
    taper = lambda nm: grp(nm, [box("s", [.092 - .25*math.cos(math.radians(11)) , .048 - .25*math.sin(math.radians(11)), 0], [.5, .5, .5], BK, rotate=[0, 0, 11])])
    upper = grp("upper", [slab("block", -.094, .094, .04, .128, -.085, .085, BK),
                          half("face", P, th, BK),
                          box("back", [0, .048 - .25*math.sin(math.radians(17)), -.085 + .25*math.cos(math.radians(17))], [.5, .5, .5], BK, rotate=[17, 0, 0], mode="intersect"),
                          box("side_r", [.094 - .25*math.cos(math.radians(12)), .048 - .25*math.sin(math.radians(12)), 0], [.5, .5, .5], BK, rotate=[0, 0, 12], mode="intersect"),
                          box("side_l", [-.094 + .25*math.cos(math.radians(12)), .048 - .25*math.sin(math.radians(12)), 0], [.5, .5, .5], BK, rotate=[0, 0, -12], mode="intersect")])
    base = [rrect("plinth", [0, .03, 0], .204, .18, .046, .022, BK, e=.009), upper,
            rbox("cradle_post", [.052, .137, -.025], [.02, .032, .034], BK, .006, mirror="x"),
            rbox("cradle_fork", [.052, .155, -.001], [.02, .022, .01], BK, .004, mirror="x"),
            rbox("cradle_fork_b", [.052, .155, -.049], [.02, .022, .01], BK, .004, mirror="x")]
    feet = [cyl("foot", [.08, .006, .065], .012, .012, "#101012", mirror="x"), cyl("foot_b", [.08, .006, -.065], .012, .012, "#101012", mirror="x")]
    a = math.radians(th)
    n_ = (0, math.sin(a), math.cos(a)); C = (0, .048 + .042*math.cos(a), .083 - .042*math.sin(a))
    at = lambda d: r5([C[i] + n_[i]*d for i in range(3)])
    holes = [-60 + 30*i for i in range(10)]  # degrees, gap at the lower right
    pos = [(.031*math.cos(math.radians(q)), .031*math.sin(math.radians(q))) for q in holes]
    back_plate = grp("number_plate", [cyl("disc", [0, 0, .001], .046, .006, "#d8d6cc", axis="z")] +
                     [cyl(f"num{i}", [x, y, .0042], .0035, .0016, "#3b3c3e", axis="z") for i, (x, y) in enumerate(pos)], at=at(0), rotate=[-th, 0, 0])
    wheel = grp("finger_wheel", [cyl("disc", [0, 0, .008], .043, .006, "#565a61", axis="z", round=.35)] +
                [cyl(f"hole{i}", [x, y, .008], .0082, .03, "#202226", axis="z", mode="sub") for i, (x, y) in enumerate(pos)] +
                [torus(f"rim{i}", [x, y, .011], .0084, .0011, "#aeb2b6", axis="z") for i, (x, y) in enumerate(pos)], at=at(0), rotate=[-th, 0, 0])
    trim = [grp("dial_trim", [torus("ring", [0, 0, .003], .0485, .0032, SV, axis="z"), cyl("centre", [0, 0, .012], .0185, .006, SV, axis="z", round=.35),
                              torus("centre_ring", [0, 0, .0148], .012, .0009, "#8d9196", axis="z"),
                              rod("stop", (.052, -.031, .007), (.026, -.019, .014), .0032, SV)], at=at(0), rotate=[-th, 0, 0])]
    hy, hz = .172, -.025
    handset = [spl("handle", [(-.1, .163, hz, .017), (-.055, .178, hz, .0145), (.055, .178, hz, .0145), (.1, .163, hz, .017)], BK)]
    for s, x in ((-1, -.108), (1, .108)):
        handset += [lathe(f"cup{s}", [x, .147, hz], [[0, -.022], [.026, -.0215], [.035, -.016], [.036, -.006], [.029, .001], [.027, .01], [.026, .02], [.019, .029], [0, .032]], BK),
                    torus(f"cup_ring{s}", [x, .1405, hz], .0345, .0022, "#34363b")]
    path = [(-.108, .128, hz), (-.14, .09, -.012), (-.158, .045, .015), (-.15, .0115, .05), (-.122, .0115, .068), (-.104, .016, .045), (-.094, .028, .01)]
    def cr(t):
        i = min(int(t), len(path) - 2); u = t - i
        p0, p1, p2, p3 = path[max(i-1, 0)], path[i], path[i+1], path[min(i+2, len(path)-1)]
        return [.5*((2*p1[k]) + (-p0[k]+p2[k])*u + (2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*u*u + (-p0[k]+3*p1[k]-3*p2[k]+p3[k])*u**3) for k in range(3)]
    dense = [cr(i*(len(path)-1)/300) for i in range(301)]
    cord = []; acc = 0; last = dense[0]; j = 0
    for p in dense[1:]:
        acc += math.dist(last, p); 
        if acc >= .0078:
            d = [p[k]-last[k] for k in range(3)]; m = math.sqrt(sum(q*q for q in d)) or 1; d = [q/m*.0024 for q in d]
            cord.append(rod(f"coil{j}", [p[k]-d[k] for k in range(3)], [p[k]+d[k] for k in range(3)], .0092, "#45484e", round=.9)); j += 1; acc = 0
        last = p
    core = [rod(f"core{i}", dense[i*15], dense[(i+1)*15], .005, "#34363b") for i in range(20)]
    layers = [L("Bakelite", base + feet, .25), L("Plastic_plate", [back_plate], .4), L("Bakelite_dial", [wheel], .3), L("Steel", trim, .28, .85), L("Bakelite_handset", handset, .25), L("Plastic_cord", core + cord, .45)]
    tg = tags("telephone", ["phone", "rotary phone", "old phone", "landline"], {"Bakelite": "bakelite", "Plastic_plate": "plastic", "Bakelite_dial": "bakelite", "Steel": "steel", "Bakelite_handset": "bakelite", "Plastic_cord": "plastic"}, setting=("home", "office"), hollow=("Bakelite",),
              parts={"handset": loose("Bakelite_handset"), "dial": spin(at(.008), r5(n_), "Bakelite_dial")})
    return TECH/"telephone", "Black rotary telephone: sloped bakelite body, dial with ten finger holes, silver rim and finger stop, handset resting across the cradle, coiled cord.", tg, layers


# ------------------------------------------------------------------ video camera
def video_camera():
    BK, GY, RB = "#6c7178", "#a6abb1", "#35363b"
    body = [rrect("body", [-.002, .056, -.015], .084, .11, .165, .024, BK, plane="xz", e=0, rotate=[90, 0, 0])]
    body = [box("body", [0, .057, -.018], [.086, .11, .166], BK, round=.42),
            rbox("side_plate", [-.04, .056, -.02], [.016, .085, .12], "#43464c", .008),
            slab("plate_line", -.06, .06, .028, .092, -.075, .035, "#1f2023", mode="seam", blend=.0022),
            rbox("top_hump", [0, .112, -.015], [.046, .016, .09], BK, .007),
            rbox("shoe", [0, .123, .012], [.03, .01, .034], GY, .002),
            slab("shoe_slot", -.009, .009, .122, .132, -.01, .04, RB, mode="sub"),
            cyl("zoom", [-.02, .113, -.052], .012, .012, GY, round=.35),
            cyl("record", [.012, .06, -.103], .012, .012, "#b8322c", axis="z", round=.35),
            rbox("battery", [-.014, .048, -.104], [.036, .06, .022], "#383a3f", .006)]
    lens = [cyl("mount", [0, .058, .072], .05, .03, "#43464c", axis="z", round=.2),
            cyl("barrel", [0, .058, .1], .046, .034, BK, axis="z", round=.12),
            torus("groove", [0, .058, .092], .0465, .0016, "#111214", axis="z", mode="sub"),
            grp("hood", [cyl("o", [0, .058, .134], .055, .042, "#3a3c41", axis="z", round=.2), cyl("i", [0, .058, .15], .044, .06, "#101114", axis="z", mode="sub")])]
    rings = [torus("ring", [0, .058, .114], .052, .0038, "#9ea3a9", axis="z"), torus("ring_in", [0, .058, .15], .0435, .0024, "#50545a", axis="z"),
             torus("ring_glass", [0, .058, .125], .028, .0042, "#3a3d42", axis="z")]
    glass = [ball("dome", [0, .058, .116], [.056, .056, .03], "#1d3a55"), ball("coat", [-.006, .064, .1295], [.016, .014, .006], "#4f86a8")]
    view = [cyl("tube", [-.008, .11, -.095], .022, .07, BK, axis="z", round=.2), rbox("tube_foot", [-.008, .1, -.075], [.028, .02, .04], BK, .005)]
    cup = [grp("eyecup", [cyl("o", [-.008, .11, -.14], .028, .028, RB, axis="z", round=.35), cyl("i", [-.008, .11, -.155], .018, .02, RB, axis="z", mode="sub")]),
           box("zoom_grip", [0, .058, .091], [.007, .007, .014], RB, repeat=rad(24, .0455, "z"))]
    hx, hz = .046, .012
    screen = [cyl("barrel", [hx, .062, hz], .0085, .07, GY, round=.3), rbox("arm", [.052, .062, hz], [.016, .04, .012], BK, .004),
              rbox("case", [.108, .062, hz], [.104, .078, .016], "#45484e", .007),
              rrect("back_panel", [.11, .062, hz + .0085], .08, .058, .003, .008, "#5c6066", plane="xy")]
    lcd = [rbox("lcd", [.109, .062, hz - .0083], [.088, .062, .0025], "#1c2735", .001), box("glint", [.095, .072, hz - .0096], [.014, .03, .0008], "#3d5066", rotate=[0, 0, -35])]
    strap = [spl("band", [(-.04, .098, .03, .01), (-.062, .08, .01, .012), (-.064, .045, -.035, .012), (-.042, .02, -.06, .01)], "#1d1e21"),
             rbox("lug_a", [-.043, .097, .032], [.014, .014, .022], GY, .003), rbox("lug_b", [-.043, .022, -.062], [.014, .014, .022], GY, .003)]
    layers = [L("Plastic", body + lens + view, .4), L("Aluminium", rings, .3, .85), L("Glass", glass, .05, .2), L("Rubber", cup, .8), L("Leather", strap, .6),
              L("Plastic_screen", screen, .4), L("Glass_screen", lcd, .1)]
    tg = tags("video_camera", ["camcorder", "video recorder", "handycam", "camera"], {"Plastic": "plastic", "Aluminium": "aluminium", "Glass": "clear_glass", "Rubber": "rubber", "Leather": "leather", "Plastic_screen": "plastic", "Glass_screen": "clear_glass"}, setting=("home",), hollow=("Plastic",),
              parts={"screen": hinge([hx, .062, hz], [0, 1, 0], "Plastic_screen", "Glass_screen")})
    return TECH/"video_camera", "Camcorder: rounded dark body, big stepped lens with hood and silver ring, flip-out screen, viewfinder with rubber eyecup, accessory shoe and hand strap.", tg, layers


# ------------------------------------------------------------------ walkie talkie
def walkie_talkie():
    BK, BK2, RB = "#686d75", "#555960", "#43464b"
    W, H, D = .072, .15, .038
    f = D/2
    body = [rrect("body", [0, H/2, 0], W, H, D, .012, BK, plane="xy", e=.006),
            rbox("grip", [W/2, .085, 0], [.01, .075, .026], BK2, .004, mirror="x"),
            rrect("bezel", [0, .12, f], .058, .04, .006, .005, BK2, plane="xy", e=.002),
            rrect("speaker_bay", [0, .036, f], .058, .05, .006, .008, BK2, plane="xy", mode="sub"),
            box("slot", [0, .036, f - .002], [.046, .0036, .008], "#101113", mode="sub", repeat=lin(1, 6, 1, 0, .0076, 0)),
            box("grip_rib", [W/2 + .004, .085, 0], [.006, .004, .03], "#18191b", mode="sub", repeat=lin(1, 8, 1, 0, .009, 0)),
            rbox("battery", [0, .045, -f], [.062, .08, .008], BK2, .003)]
    glass = [rrect("lcd", [0, .12, f + .0028], .048, .029, .0024, .002, "#8fae6a", plane="xy"),
             box("readout", [-.006, .122, f + .0042], [.022, .007, .0006], "#41542f"), box("bars", [.015, .127, f + .0042], [.003, .005, .0006], "#41542f", repeat=lin(3, 1, 1, .0045, 0, 0))]
    keys = [rbox("fn", [0, .0945, f + .0006], [.01, .0055, .004], "#8c9096", .0018, repeat=lin(4, 1, 1, .0135, 0, 0))]
    cols = [["#c58a2c", "#4d777e", "#8c9096", "#8c9096"], ["#c4622c", "#8c9096", "#8c9096", "#4d777e"]]
    for j, y in enumerate((.0828, .071)):
        for i, x in enumerate((-.0225, -.0075, .0075, .0225)):
            keys.append(cyl(f"key{j}{i}", [x, y, f + .0006], .0046, .004, cols[j][i], axis="z", round=.35))
    rubber = [cyl("ant_base", [-.02, H + .009, 0], .0105, .02, RB, round=.2),
              lathe("antenna", [-.02, H + .062, 0], [[0, -.047], [.0082, -.046], [.0068, .04], [.0078, .042], [.0074, .05], [0, .052]], RB),
              rbox("ptt", [-W/2 - .003, .108, 0], [.008, .034, .022], "#b5562a", .003)]
    knobs = [cyl("channel", [.004, H + .012, 0], .0095, .024, BK2, round=.15), cyl("channel_grip", [.004, H + .018, 0], .0108, .01, BK2, round=.2),
             cyl("volume", [.024, H + .007, 0], .0088, .015, BK2, round=.3)]
    clip = [rbox("spring", [0, .122, -f - .004], [.032, .018, .012], BK2, .003), rbox("tongue", [0, .09, -f - .0105], [.028, .08, .005], BK2, .002),
            rbox("tooth", [0, .052, -f - .0085], [.028, .006, .006], BK2, .0015)]
    layers = [L("Plastic", body + clip + knobs, .5), L("Glass", glass, .15), L("Plastic_keys", keys, .45), L("Rubber", rubber, .75)]
    tg = tags("walkie_talkie", ["two way radio", "handheld radio", "transceiver", "radio"], {"Plastic": "plastic", "Glass": "clear_glass", "Plastic_keys": "plastic", "Rubber": "rubber"}, setting=("home",), hollow=("Plastic",))
    return TECH/"walkie_talkie", "Handheld two-way radio standing upright: ribbed grips, stub aerial and two knobs on top, green display, keypad, speaker slots, talk key and belt clip.", tg, layers


# ------------------------------------------------------------------ balloons
PROF = [[0, 0], [.022, .006], [.062, .036], [.115, .1], [.155, .175], [.175, .255], [.17, .32], [.142, .385], [.092, .428], [.045, .446], [0, .452]]


def bal(n, col, k=1.0, **kw):
    """Balloon body whose lowest point is at the group origin."""
    return [lathe(f"{n}_body", [0, .226*k, 0], [[round(r*k, 4), round((h - .226)*k, 4)] for r, h in PROF], col),
            lathe(f"{n}_knot", [0, -.008*k, 0], [[0, -.02*k], [.024*k, -.016*k], [.01*k, -.004*k], [.016*k, .014*k], [0, .018*k]], col)]


def balloon():
    y = .56
    body = [grp("balloon", bal("red", "#e23a3b", 1.02), at=[0, y, 0])]
    pts = [(0, y - .012, 0), (.03, .47, .012), (-.022, .40, -.01), (.038, .32, .012), (-.02, .24, -.012), (.028, .16, .01), (-.014, .08, 0), (.008, .011, 0)]
    ribbon = [spl("ribbon", [(*p, .01) for p in pts], "#ece6dc")]
    layers = [L("Rubber", body, .18), L("Plastic_ribbon", ribbon, .35)]
    tg = tags("balloon", ["red balloon", "party balloon", "helium balloon"], {"Rubber": "rubber", "Plastic_ribbon": "plastic"}, mount="ground", setting=("home",), hollow=("Rubber",), contents=["helium"])
    return TOYS/"balloon", "One red party balloon with its tied neck and a curling white ribbon hanging to the ground.", tg, layers


def balloon_bunch():
    K = (0, .27, 0)
    B = [("top", "#f2b822", (.0, 1.24, -.06), 0, -4), ("blue", "#2468c4", (-.25, 1.14, -.03), 17, -3), ("pink", "#d8559a", (.25, 1.12, -.04), -17, -3),
         ("sky", "#3aa6dc", (-.13, .9, .13), 9, 8), ("green", "#35a548", (.17, .93, .12), -11, 8), ("yellow", "#f4cc2e", (-.27, .7, .03), 27, 2),
         ("purple", "#7b46ab", (.28, .7, .02), -27, 2), ("red", "#d32f2f", (.0, .63, .15), 0, 14), ("orange", "#e8722a", (.02, .9, -.17), -2, -16)]
    bodies, strings = [], []
    for i, (n, col, p, rz, rx) in enumerate(B):
        bodies.append(grp(n, bal(n, col, .99), at=r5(p), rotate=[rx, 0, rz]))
        strings.append(rod(f"s{i}", (p[0], p[1] - .008, p[2]), (K[0] + p[0]*.04, K[1], K[2] + p[2]*.04), .0085, col, round=.8))
        a = i*2*math.pi/len(B)
        end = (-p[0]*.35, .012 + .02*(i % 3), -p[2]*.25 + .015*math.sin(a))
        strings.append(rod(f"t{i}", (K[0] + p[0]*.04, K[1], K[2] + p[2]*.04), end, .0085, col, round=.8))
    PK = "#e978ad"
    bow = [ball("knot", [0, K[1], .02], [.055, .045, .055], PK),
           grp("loop", [torus("o", [0, 0, 0], .042, .012, PK, axis="z")], at=[.058, K[1] + .008, .028], rotate=[0, 0, 12]),
           grp("loop_l", [torus("o", [0, 0, 0], .042, .012, PK, axis="z")], at=[-.058, K[1] + .008, .028], rotate=[0, 0, -12]),
           rod("tail_r", (0, K[1], .028), (.075, K[1] - .1, .035), .011, PK), rod("tail_l", (0, K[1], .028), (-.075, K[1] - .1, .035), .011, PK)]
    layers = [L("Rubber", bodies, .18), L("Plastic_ribbon", strings + bow, .4)]
    tg = tags("balloon_bunch", ["balloons", "party balloons", "bunch of balloons"], {"Rubber": "rubber", "Plastic_ribbon": "plastic"}, mount="ground", setting=("home",), hollow=("Rubber",), contents=["helium"])
    return TOYS/"balloon_bunch", "Nine balloons of different colours on their strings, gathered in a pink bow, the string ends touching the ground.", tg, layers


# ------------------------------------------------------------------ barbell
def barbell():
    ST, PL, PL2 = "#c4c8cc", "#404247", "#53565c"
    y = .225
    def plate(n, x, R, t):
        k = [cyl("disc", [0, 0, 0], R, t, PL, axis="x", round=.35),
             grp("dish", [cyl("o", [0, 0, 0], R - .028, .022, PL2, axis="x"), cyl("i", [0, 0, 0], .07, .03, PL2, axis="x", mode="sub")], at=[t/2, 0, 0], mode="sub"),
             grp("dish_b", [cyl("o", [0, 0, 0], R - .028, .022, PL2, axis="x"), cyl("i", [0, 0, 0], .07, .03, PL2, axis="x", mode="sub")], at=[-t/2, 0, 0], mode="sub"),
             torus("ridge", [t/2 - .008, 0, 0], R*.6, .006, PL, axis="x"), torus("ridge_b", [-t/2 + .008, 0, 0], R*.6, .006, PL, axis="x"),
             cyl("bore", [0, 0, 0], .027, t + .05, "#111214", axis="x", mode="sub")]
        return grp(n, k, at=[x, y, 0])
    plates = [grp("pair", [plate("big", .565, .225, .085), plate("small", .645, .165, .07)], mirror="x")]
    bar = [cyl("shaft", [0, y, 0], .02, 1.06, ST, axis="x"),
           cyl("knurl", [.22, y, 0], .0204, .24, "#8e9399", axis="x", mirror="x"), cyl("knurl_mid", [0, y, 0], .0204, .11, "#8e9399", axis="x"),
           grp("end", [cyl("shoulder", [.505, y, 0], .042, .03, ST, axis="x", round=.25), cyl("sleeve", [.71, y, 0], .029, .39, ST, axis="x", round=.1),
                       cyl("collar", [.707, y, 0], .046, .052, "#a9aeb3", axis="x", round=.3), cyl("collar_grip", [.707, y + .052, 0], .008, .03, "#8e9399", round=.4),
                       cyl("tip", [.905, y, 0], .034, .022, ST, axis="x", round=.3), cyl("tip_hole", [.916, y, 0], .011, .012, "#6e7378", axis="x", mode="sub")], mirror="x")]
    layers = [L("Steel", bar, .3, .85), L("Iron_plates", plates, .55, .4)]
    tg = tags("barbell", ["weights", "weightlifting bar", "dumbbell bar"], {"Steel": "steel", "Iron_plates": {"material": "cast_iron", "finish": ["painted"]}}, mount="ground", setting=("home", "street"),
              parts={"plates": spin([0, y, 0], [1, 0, 0], "Iron_plates")})
    return TOYS/"barbell", "Olympic barbell resting on its plates: steel bar with knurled grips, two black cast iron plates and a collar on each sleeve.", tg, layers


# ------------------------------------------------------------------ baseball glove
def baseball_glove():
    TAN, DK, LACE, IN = "#cc7c34", "#8a4c1c", "#c98a4a", "#b86a28"
    def limb(n, pts, c=TAN, b=.006): return spl(n, pts, c, blend=b)
    fingers = [[(-.018, .13, -.004, .03), (-.032, .215, -.008, .024), (-.036, .283, .012, .0205)],
               [(.02, .13, -.004, .03), (.025, .22, -.01, .025), (.023, .298, .012, .021)],
               [(.055, .12, -.004, .03), (.075, .2, -.008, .024), (.078, .274, .014, .0205)],
               [(.075, .085, -.002, .032), (.113, .16, -.004, .026), (.128, .23, .016, .02)]]
    thumb = [(-.02, .055, .004, .036), (-.092, .1, .008, .032), (-.125, .175, .012, .025), (-.122, .238, .026, .019)]
    body = [ball("palm", [.012, .105, -.006], [.19, .165, .075], TAN), ball("heel", [.0, .062, .0], [.165, .12, .088], TAN, blend=.015)]
    body += [limb(f"finger{i}", p) for i, p in enumerate(fingers)] + [limb("thumb", thumb, TAN, .012)]
    body += [ball("pocket", [-.012, .125, .08], [.13, .15, .11], IN, mode="sub", blend=.012)]
    for i, (a, b) in enumerate(zip(fingers, fingers[1:])):
        m = [[(a[k][j] + b[k][j])/2 for j in range(3)] for k in range(3)]
        for side, dz in (("front", .026), ("back", -.026)):
            body.append(rod(f"gap{i}{side}", (m[1][0] - (.004 if i == 2 else 0), m[1][1] - .045, m[1][2] + dz), (m[2][0], m[2][1] + .02, m[2][2] + dz*.6), .0052, DK, mode="sub", blend=.003))
    body += [rbox("wrist_open", [.004, .006, -.012], [.085, .045, .03], "#4a2810", .01, mode="sub")]
    body += [box("crease", [.012, .06, .045], [.12, .004, .02], DK, rotate=[0, 0, -18], mode="seam", blend=.003)]
    web = []
    for i, (a, b) in enumerate([((-.116, .2, .014), (-.038, .21, .002)), ((-.12, .228, .022), (-.04, .244, .006))]):
        web.append(rod(f"strap{i}", a, b, .0085, TAN, round=.6))
    web += [rod("strap_v", (-.082, .165, .01), (-.084, .262, .016), .0095, TAN, round=.6),
            spl("web_top", [(-.122, .242, .026, .0115), (-.082, .266, .016, .0115), (-.04, .278, .012, .0115)], TAN)]
    lace = [spl("web_lace", [(-.122, .252, .033, .01), (-.082, .278, .023, .01), (-.042, .294, .018, .01)], LACE)]
    WELT = "#e0a25c"
    for i, p in enumerate(fingers + [thumb]):
        side = -.5 if i == 4 else .5
        e = [(q[0] + q[3]*side, q[1], q[2] + q[3]*.8) for q in p[1:]]
        lace += [rod(f"welt{i}_{j}", e[j], e[j+1], .0028, WELT, round=.9) for j in range(len(e) - 1)]
    for i in range(6):
        t = i/5
        x, y, z = -.122 + .08*t, .252 + .042*t + .012*math.sin(math.pi*t), .034 - .016*t
        lace.append(rod(f"wrap{i}", (x - .004, y + .011, z), (x + .006, y - .013, z + .004), .0042, DK))
    for i, p in enumerate(fingers[:3]):
        nxt = fingers[i + 1]
        a, b = p[2], nxt[2]
        lace.append(rod(f"tip_lace{i}", (a[0] + .004, a[1] - .012, a[2] + .019), (b[0] - .004, b[1] - .006, b[2] + .019), .0036, LACE))
        for d in (-1, 1):
            m = [(a[j] + b[j])/2 for j in range(3)]
            lace.append(rod(f"cross{i}{d}", (m[0] - .009, m[1] - .016 - .008*d, m[2] + .019), (m[0] + .009, m[1] - .016 + .008*d, m[2] + .02), .003, LACE))
    for i, (x, y, z) in enumerate([(-.075, .083, .042), (-.052, .06, .045), (-.027, .048, .046), (.0, .044, .046), (.028, .046, .045), (.054, .055, .042), (.077, .072, .034)]):
        lace.append(rod(f"stitch{i}", (x - .008, y + .004, z - .001), (x + .008, y - .002, z - .001), .0033, LACE))
    for i in range(6):
        t = i/5; x, y = -.092 + .012*t + .02*t*t, .098 - .075*t
        lace.append(rod(f"heel{i}", (x - .016, y - .004, .012), (x + .006, y + .01, .034), .0046, LACE))
    lace.append(rod("thumb_seam", (-.092, .11, .04), (-.12, .2, .036), .0032, LACE))
    back = [spl("wrist_strap", [(-.055, .045, -.038, .013), (.0, .052, -.052, .013), (.06, .048, -.038, .013)], DK),
            rbox("patch", [.0, .052, -.062], [.034, .022, .008], LACE, .003)]
    f = 4
    layers = [L("Leather", [fine("glove", body + web + back, f, at=[0, .003, 0])], .55), L("Leather_lace", [fine("laces", lace, f, at=[0, .003, 0])], .6)]
    tg = tags("glove", ["baseball glove", "baseball mitt", "catcher's mitt"], {"Leather": "leather", "Leather_lace": "leather"}, setting=("home",))
    return TOYS/"baseball_glove", "Baseball glove standing on its heel, palm forward: four padded fingers, thumb, laced open web, lacing at tips and heel, wrist strap behind.", tg, layers


# ------------------------------------------------------------------ basketball hoop
def basketball_hoop():
    BK, DK, ST = "#46494f", "#5a5f66", "#80868d"
    base = [grp("tank", [slab("block", -.42, .42, .04, .26, -.95, .12, BK, round=.3),
                         box("slope", [0, .26 + .25*math.cos(math.radians(8)) - .03, -.3], [1.2, .5, 2.0], BK, rotate=[8, 0, 0], mode="sub"),
                         box("rib", [0, .24, .0], [.6, .04, .05], "#2c2e31", mode="sub", repeat=lin(1, 1, 3, 0, 0, .12)),
                         slab("lip", -.45, .45, .13, .15, -1.0, .2, "#17181a", mode="seam", blend=.009)]),
            rbox("front_foot", [.33, .025, .06], [.12, .05, .1], "#1d1e20", .012, mirror="x"),
            cyl("filler", [.25, .265, -.78], .05, .05, "#17181a", round=.2)]
    wheels = [cyl("wheel", [.33, .075, -.95], .075, .07, "#17181a", axis="x", round=.3, mirror="x"), cyl("hub", [.37, .075, -.95], .028, .015, "#777c82", axis="x", mirror="x")]
    pz = -.22
    pole = [cyl("pole", [0, 1.3, pz], .068, 2.3, DK), cyl("pole_top", [0, 2.45, pz], .056, .5, DK),
            cyl("joint", [0, 2.22, pz], .08, .09, ST, round=.2), rbox("foot", [0, .25, pz], [.2, .09, .2], ST, .02),
            ball("elbow", [0, 2.7, pz], .11, DK),
            rod("neck", (0, 2.7, pz), (0, 3.02, -.03), .048, DK),
            rod("brace", (0, .22, -.82), (0, 1.05, pz), .032, DK), rod("axle", (-.33, .075, -.95), (.33, .075, -.95), .018, ST),
            rod("handle_bar", (0, 2.45, pz), (0, 2.92, -.02), .026, ST),
            rbox("back_plate", [0, 3.05, -.02], [.34, .3, .04], DK, .008),
            rod("spar", (.13, 2.95, -.02), (.5, 3.42, -.01), .018, DK, mirror="x")]
    W, H, by = 1.22, .82, 3.14
    bz = .025
    pane = [rrect("pane", [0, by, bz], W - .04, H - .04, .022, .02, "#8e9aa4", plane="xy"),
            box("shine", [.24, by + .1, bz + .0112], [.07, .48, .002], "#b4c0c9", rotate=[0, 0, -40])]
    frame = [grp("frame", [rrect("o", [0, by, bz], W, H, .045, .03, "#c9cdd1", plane="xy", e=.006), rrect("i", [0, by, bz], W - .09, H - .09, .2, .012, "#c9cdd1", plane="xy", mode="sub")])]
    paint = [grp("target", [slab("o", -.27, .27, 2.93, 3.30, bz + .006, bz + .017, "#eef0f0"), slab("i", -.22, .22, 2.98, 3.25, bz - .1, bz + .1, "#eef0f0", mode="sub")])]
    pad = [rbox("pad", [0, by - H/2 + .012, bz], [W + .02, .05, .066], BK, .015), rbox("pad_side", [W/2 - .012, by - H/2 + .11, bz], [.05, .2, .066], BK, .015, mirror="x")]
    ry, rz, RR = 2.95, .335, .228
    OR = "#dd5a20"
    rim = [torus("ring", [0, ry, rz], RR, .014, OR), rbox("mount", [0, ry - .02, .06], [.2, .1, .05], OR, .008),
           rbox("tongue", [0, ry - .004, .1], [.13, .022, .06], OR, .006), rod("strut", (.06, ry - .07, .06), (.15, ry - .01, .17), .011, OR, mirror="x")]
    rows = [(ry - .008, RR, 0), (ry - .16, .18, .5), (ry - .3, .142, 0), (ry - .44, .15, .5)]
    P = lambda i, j: (rows[j][1]*math.sin((i + rows[j][2])*math.pi/6), rows[j][0], rz + rows[j][1]*math.cos((i + rows[j][2])*math.pi/6))
    net = []
    for j in range(3):
        for i in range(12):
            for d in (0, -1) if rows[j][2] == 0 else (0, 1):
                net.append(rod(f"c{j}_{i}_{d}", P(i, j), P((i + d) % 12, j + 1), .0085, "#eceae4", round=.8))
    layers = [L("Plastic_base", base, .55), L("Rubber_wheels", wheels, .7), L("Steel", pole, .4, .7), L("Glass", pane, .1), L("Aluminium", frame, .35, .7),
              L("Plastic_paint", paint, .4), L("Foam", pad, .8), L("Steel_rim", rim, .35, .5), L("Rope", net, .9)]
    tg = tags("basketball_hoop", ["basketball", "hoop", "basketball net", "backboard"], {"Plastic_base": "plastic", "Rubber_wheels": "rubber", "Steel": {"material": "steel", "finish": ["painted"]}, "Glass": "clear_glass",
              "Aluminium": "aluminium", "Plastic_paint": "plastic", "Foam": "foam", "Steel_rim": {"material": "steel", "finish": ["painted"]}, "Rope": "rope"}, mount="ground", setting=("home", "street"), hollow=("Plastic_base",),
              parts={"wheels": spin([0, .075, -.95], [1, 0, 0], "Rubber_wheels")})
    return TOYS/"basketball_hoop", "Portable basketball stand: weighted wheeled base, pole with brace and neck, framed backboard with target square and padding, orange rim and diamond net.", tg, layers


# ------------------------------------------------------------------ bicycle helmet
def bicycle_helmet():
    BL, BLD, BK = "#2680da", "#1c62a8", "#2e3034"
    y0 = .118
    dome = lambda n, c, w, h, l, **k: ball(n, [0, y0 + .012, -.006], [w, h*1.08, l*1.03], c, **k)
    under = lambda c: box("under", [0, y0 + .022 - .2, 0], [.6, .4, .6], c, rotate=[-7, 0, 0], mode="sub")
    vents = []
    def slot(n, x, z, w, l, yaw=0):
        return rbox(n, [x, y0 + .12, z], [w, .14, l], "#123a66", w/2, mode="sub", rotate=[0, yaw, 0])
    vents += [slot("c_front", 0, .058, .02, .085), slot("c_back", 0, -.056, .02, .1)]
    for s in (-1, 1):
        vents += [slot(f"m_front{s}", s*.038, .048, .022, .095, s*10), slot(f"m_back{s}", s*.041, -.06, .021, .095, -s*10),
                  slot(f"o_front{s}", s*.073, .026, .019, .08, s*16), slot(f"o_back{s}", s*.072, -.062, .019, .075, -s*16)]
    side = []
    for i, (z, yy, ln) in enumerate([(.062, .058, .05), (-.01, .062, .058), (-.082, .056, .042)]):
        side.append(rbox(f"side{i}", [.11, y0 + yy, z], [.09, .022, ln], "#123a66", .011, mode="sub", rotate=[-8 + i*9, 0, 0], mirror="x"))
    shell = [dome("outer", BL, .222, .212, .282), dome("inner", BLD, .2, .19, .258, mode="sub"), under(BLD)] + vents + side
    shell += [slab("rear_vent", -.02, .02, y0 + .03, y0 + .06, -.19, -.09, "#123a66", mode="sub", round=.6)]
    foam = [dome("outer", BK, .204, .194, .262), dome("inner", "#35373b", .178, .166, .236, mode="sub"), under(BK),
            box("channel", [0, y0 + .12, .062], [.016, .14, .05], "#101113", mode="sub"), box("channel_b", [0, y0 + .12, -.045], [.016, .14, .07], "#101113", mode="sub")]
    rim = [grp("rim", [dome("o", BK, .226, .216, .286), dome("i", BK, .196, .186, .254, mode="sub"),
                       box("band", [0, y0 + .03, 0], [.6, .018, .6], BK, rotate=[-7, 0, 0], mode="intersect")])]
    visor = [grp("visor", [S("cylinder", "plate", [0, y0 + .037, .108], [.19, .012, .12], "#646973", rotate=[15, 0, 0], round=.3),
                           box("notch", [.075, y0 + .03, .175], [.06, .08, .05], "#646973", rotate=[0, 40, 0], mode="sub", mirror="x"),
                           ball("fit", [0, y0 + .012, -.006], [.216, .222, .282], "#646973", mode="sub")])]
    def strap(n, a, b, w=.011):
        return rod(n, a, b, w/2 + .0004, "#3c3e43", round=.5)
    bx, by, bz = 0, .012, .035
    straps = [strap("front", (.096, y0 + .026, .04), (.052, .046, .046)), strap("rear", (.094, y0 + .016, -.052), (.052, .046, .046)),
              strap("low", (.052, .046, .046), (.012, by, bz))]
    straps = [grp("straps", straps, mirror="x"), rbox("adjuster", [.052, .046, .046], [.014, .02, .02], "#2a2b2e", .004, mirror="x")]
    buckle = [rbox("buckle", [0, by, bz], [.042, .022, .02], "#2a2b2e", .006), rbox("clip", [.0, by, bz + .009], [.016, .016, .008], "#d0452c", .003)]
    dial = [spl("harness", [(.084, y0 + .026, -.06, .01), (.05, y0 + .012, -.108, .01), (.0, y0 + .016, -.12, .01)], BK, mirror="x"),
            cyl("wheel", [0, y0 + .018, -.127], .017, .012, "#2a2b2e", axis="z", round=.3)]
    layers = [L("Plastic", shell, .25), L("Foam", foam, .85), L("Plastic_trim", rim + visor + buckle + dial, .45), L("Cloth", straps, .9)]
    tg = tags("helmet", ["bicycle helmet", "bike helmet", "cycling helmet", "crash helmet"], {"Plastic": "plastic", "Foam": "foam", "Plastic_trim": "plastic", "Cloth": "cloth"}, setting=("home", "street"),
              sockets={"worn": {"fits": "head", "at": [0, round(y0 + .038, 3), -.004], "size": .175}})
    return TOYS/"bicycle_helmet", "Vented blue cycling helmet with dark foam liner, rim band, peak, side straps and chin buckle, rear size dial.", tg, layers


# ------------------------------------------------------------------ bowling pin
def bowling_pin():
    prof = [[0, 0], [.024, .0005], [.029, .006], [.0465, .045], [.0575, .08], [.0606, .115], [.056, .15], [.0425, .187], [.029, .22], [.0232, .247], [.0232, .266], [.027, .29], [.0318, .316], [.0325, .335], [.0295, .357], [.0232, .37], [.0132, .378], [0, .381]]
    def rat(h):
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            if h0 <= h <= h1: return r0 + (r1 - r0)*(h - h0)/(h1 - h0)
    lt = lambda pts, at, c, n: lathe(n, [0, at, 0], [[r, round(h - at, 5)] for r, h in pts], c)
    pin = [lt(prof, .19, "#eeebe2", "pin")]
    for i, (a, b) in enumerate([(.232, .248), (.262, .279)]):
        hs = [a, (a*2 + b)/3, (a + b*2)/3, b]
        pin.append(lt([[0, a - .0006]] + [[rat(h) + .0007, h] for h in hs] + [[0, b + .0006]], (a + b)/2, "#c22d2a", f"stripe{i}"))
    pin += [cyl("base_ring", [0, .004, 0], .0285, .008, "#b9b4a8", round=.3)]
    tg = tags("bowling_pin", ["skittle", "pin", "ninepin"], {"Wood": {"material": "lumber", "finish": ["painted"]}}, setting=("street",))
    return TOYS/"bowling_pin", "Regulation ten-pin: turned white pin with full belly, slim neck with two red stripes and a rounded head.", tg, [L("Wood", pin, .22)]


# ------------------------------------------------------------------ boxing gloves
def boxing_gloves():
    RED, RD, BK = "#cc2529", "#97161b", "#1c1a1b"
    def cuff(n):
        return [lathe(f"{n}_cuff", [0, .062, 0], [[0, -.061], [.05, -.0605], [.059, -.05], [.053, -.012], [.0515, .022], [.055, .056], [0, .058]], RED),
                torus(f"{n}_hem", [0, .009, 0], .055, .0046, BK), torus(f"{n}_seam", [0, .115, 0], .053, .0032, BK),
                grp(f"{n}_strap", [lathe("band", [0, 0, 0], [[0, -.026], [.0565, -.0255], [.059, -.017], [.0585, .017], [.0565, .025], [0, .026]], RED),
                                   rbox("flap", [.012, 0, .056], [.075, .044, .012], "#b71e23", .006),
                                   box("stitch", [.012, 0, .062], [.062, .03, .004], RD, mode="seam", blend=.0024)], at=[0, .056, 0])]
    # palm side to +z, thumb towards -x
    palm = [ball("upper", [.008, .238, -.008], [.17, .15, .128], RED), ball("mid", [.004, .185, -.008], [.14, .14, .104], RED, blend=.035),
            ball("wrist", [0, .125, 0], [.108, .09, .09], RED, blend=.03),
            ball("roll", [.012, .236, .036], [.142, .088, .082], RED, blend=.006),
            box("fold", [.012, .196, .065], [.14, .004, .09], RD, rotate=[0, 0, -4], mode="seam", blend=.0045),
            ball("lace_slot", [.012, .128, .052], [.03, .088, .032], BK, mode="sub", blend=.003),
            spl("thumb", [(-.03, .108, .022, .03), (-.076, .155, .042, .037), (-.07, .214, .058, .033), (-.035, .228, .066, .027)], RED, blend=.004),
            rod("lace", (.012, .09, .042), (.012, .158, .046), .0042, "#6a6b70"),
            box("lace_cross", [.012, .115, .044], [.024, .0046, .005], "#6a6b70", repeat=lin(1, 3, 1, 0, .019, 0))]
    backg = [ball("upper", [.006, .24, .006], [.172, .172, .138], RED), ball("mid", [.002, .178, .0], [.138, .145, .11], RED, blend=.035),
             ball("wrist", [0, .125, 0], [.108, .09, .092], RED, blend=.03),
             box("fold", [0, .165, .0], [.22, .0045, .22], RD, rotate=[0, 0, 9], mode="seam", blend=.0045),
             spl("thumb", [(-.035, .11, .012, .03), (-.08, .16, .035, .036), (-.076, .222, .052, .031), (-.052, .244, .058, .025)], RED, blend=.003),
             torus("thumb_tie", [-.058, .236, .05], .012, .0035, BK, axis="z")]
    a = grp("left", cuff("l") + [grp("fist", palm)], at=[-.078, .0, .014], rotate=[0, 8, 0])
    b = grp("right", cuff("r") + [grp("fist", backg[:-1])], at=[.082, .0, -.004], rotate=[0, -28, 0])
    layers = [L("Leather", [a, b], .3)]
    tg = tags("glove", ["boxing gloves", "boxing glove", "mitts"], {"Leather": "leather"}, setting=("street",))
    return TOYS/"boxing_gloves", "A pair of red boxing gloves standing on their cuffs: one shows the palm with thumb and laced slot, the other the padded back.", tg, layers


# ------------------------------------------------------------------ bubble wand
def bubble_wand():
    TE, TE2 = "#31a7bd", "#2590a6"
    bx = -.028
    bottle = [lathe("body", [bx, .08, 0], [[0, -.08], [.029, -.0795], [.0345, -.072], [.0345, -.062], [.0315, -.058], [.0315, .032], [.0345, .037], [.0345, .046], [.031, .056], [.0245, .063], [.0235, .086], [0, .0862]], TE),
              torus("thread", [bx, .150, 0], .0238, .0022, TE), torus("thread_b", [bx, .159, 0], .0238, .0022, TE), torus("lip", [bx, .1645, 0], .022, .0022, TE),
              cyl("collar", [bx, .141, 0], .027, .006, TE2, round=.3),
              cyl("bore", [bx, .15, 0], .0195, .05, "#14606f", mode="sub")]
    def shell(n, c, ro, kids):
        return grp(n, [grp("u", kids), grp("shell", [cyl("o", [bx, .07, 0], ro, .2, c), cyl("i", [bx, .07, 0], .031, .3, c, mode="sub")], mode="intersect")])
    band = lambda n, y0, y1, ro, c: grp(n, [cyl("o", [bx, (y0+y1)/2, 0], ro, y1-y0, c), cyl("i", [bx, (y0+y1)/2, 0], .031, .2, c, mode="sub")])
    label = [band("paper", .029, .106, .0322, "#a8d4ee"), band("top", .1, .106, .0326, "#e9f2d8"), band("title", .089, .098, .0326, "#7ab648"),
             shell("cloud", "#f4f8fa", .0326, [ball("c1", [bx - .008, .064, .034], .022, "#f4f8fa"), ball("c2", [bx + .006, .07, .034], .028, "#f4f8fa"), ball("c3", [bx + .019, .062, .031], .02, "#f4f8fa"),
                                               ball("c4", [bx - .004, .069, -.034], .026, "#f4f8fa"), ball("c5", [bx + .012, .063, -.033], .022, "#f4f8fa")]),
             shell("grass", "#6fae42", .033, [ball(f"g{i}", [bx + .0325*math.sin(i*.7), .028 + .004*(i % 2), .0325*math.cos(i*.7)], [.024, .022 + .006*(i % 3), .024], "#6fae42") for i in range(9)])]
    cx, cz, WH = .036, .008, "#e9e9e4"
    cap = [grp("cap", [cyl("o", [cx, .016, cz], .029, .032, WH, round=.15), cyl("i", [cx, .025, cz], .023, .032, "#cfcfc8", mode="sub")]),
           box("rib", [cx, .015, cz], [.0028, .028, .0034], WH, repeat=rad(30, .0288))]
    BL = "#9cc9ee"
    top = (cx + .026, .178, cz - .004)
    d = (top[0] - cx + .004, top[1] - .008)
    at = lambda t: (cx - .004 + d[0]*t, .008 + d[1]*t, cz - .004*t)
    n_ = math.hypot(*d); ux, uy = d[0]/n_, d[1]/n_
    ring_c = (top[0] + ux*.025, top[1] + uy*.025, top[2])
    wand = [rod("stick", at(0), at(1), .0036, BL), torus("eye", (*at(.8)[:2], at(.8)[2]), .0075, .0028, BL, axis="z"),
            torus("loop", ring_c, .0235, .0042, BL, axis="z"), cyl("foot", [cx - .004, .011, cz], .006, .008, BL, round=.3)]
    layers = [L("Plastic", bottle, .2), L("Paper", label, .6), L("Plastic_cap", cap, .35), L("Plastic_wand", wand, .2)]
    tg = tags("bubble_wand", ["bubbles", "soap bubbles", "bubble blower", "bubble bottle"], {"Plastic": "plastic", "Paper": "paper", "Plastic_cap": "plastic", "Plastic_wand": "plastic"}, setting=("home",), hollow=("Plastic",),
              parts={"cap": loose("Plastic_cap"), "wand": loose("Plastic_wand")}, sockets={"soap": {"for": "water", "at": [bx, .14, 0], "size": .039}})
    return TOYS/"bubble_wand", "Open bottle of bubble mix with a sky label, its ribbed cap beside it and the ring wand standing in the cap.", tg, layers


# ------------------------------------------------------------------ building blocks
def building_blocks():
    RE, BL, YE, GR, NA = "#c93a2e", "#2e65ae", "#eeb521", "#3c8c43", "#d3a96e"
    s = .045
    def cube(n, x, y, z, c, yaw=0): return box(n, [x, y, z], [s, s, s], c, round=.09, rotate=[0, yaw, 0])
    def arch(n, y0, w, r, c, dk):
        return grp(n, [box("b", [0, y0 + .025, 0], [w, .05, .043], c, round=.08), cyl("hole", [0, y0, 0], r, .1, dk, axis="z", mode="sub")])
    wood = [cube("red_low", -.0525, .0225, 0, RE), cube("yellow_up", -.053, .0672, 0, YE, 3),
            cube("yellow_low", .0525, .0225, 0, YE, -2), cube("green_up", .0525, .0672, 0, GR),
            arch("natural_arch", .089, .156, .036, NA, "#b98f58"),
            arch("blue_arch", .1385, .11, .027, BL, "#245089"),
            S("prism", "roof", [0, .214, 0], [.114, .055, .043], RE, round=.06),
            cube("blue_front", -.0975, .0225, .03, BL, 8), cube("natural_front", -.022, .0225, .0445, NA, -4),
            cube("red_front", .052, .0225, .0445, RE, 14), cube("green_side", .0985, .0225, -.008, GR, -18)]
    tg = tags("building_blocks", ["toy blocks", "wooden blocks", "blocks", "toy bricks"], {"Wood": {"material": "lumber", "finish": ["painted"]}}, setting=("home",))
    return TOYS/"building_blocks", "Painted wooden building blocks: a little gate of cubes, two arch blocks and a red gable, with loose cubes around its foot.", tg, [L("Wood", wood, .55)]


# ------------------------------------------------------------------ dice
def dice():
    RED, WH = "#b9141c", "#f2eee8"
    s = .022; h = s/2
    a = .0058
    P = {1: [(0, 0)], 2: [(-a, a), (a, -a)], 3: [(-a, a), (0, 0), (a, -a)], 4: [(-a, a), (a, a), (-a, -a), (a, -a)],
         5: [(-a, a), (a, a), (0, 0), (-a, -a), (a, -a)], 6: [(-a, a), (a, a), (-a, 0), (a, 0), (-a, -a), (a, -a)]}
    def die(n, at, yaw, top, front, right):
        faces = {"top": (top, lambda u, v: (u, h, -v)), "bottom": (7 - top, lambda u, v: (u, -h, v)), "front": (front, lambda u, v: (u, v, h)),
                 "back": (7 - front, lambda u, v: (-u, v, -h)), "right": (right, lambda u, v: (h, v, -u)), "left": (7 - right, lambda u, v: (-h, v, u))}
        kids = [box("cube", [0, 0, 0], [s, s, s], RED, round=.3)]
        for fn, (num, f) in faces.items():
            for i, (u, v) in enumerate(P[num]):
                p = f(u, v)
                kids.append(ball(f"{fn}{i}", [q + (math.copysign(.0011, q) if abs(abs(q) - h) < 1e-6 else 0) for q in p], .0046, WH, mode="sub"))
        return grp(n, kids, at=at, rotate=[0, yaw, 0])
    d = [die("die_a", [-.0122, h, -.0045], 24, 5, 3, 6), die("die_b", [.0122, h, .0045], -12, 4, 5, 6)]
    tg = tags("dice", ["die", "pair of dice", "game dice"], {"Plastic": "plastic"}, setting=("home", "tavern"), parts=None)
    return TOYS/"dice", "A pair of red dice with rounded edges and white pips sunk as shallow pits, opposite faces adding to seven, touching at one edge.", tg, [L("Plastic", d, .15)]


ALL = [magnet, radio, robot_vacuum, satellite_dish, solar_panel, tablet, telephone, video_camera, walkie_talkie, balloon, balloon_bunch, barbell,
       baseball_glove, basketball_hoop, bicycle_helmet, bowling_pin, boxing_gloves, bubble_wand, building_blocks, dice]

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if not want or fn.__name__ in want:
            write(*fn())
