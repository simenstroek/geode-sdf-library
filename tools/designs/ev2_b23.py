"""EV2 b23: garden tools, instruments and tech, real size. Usage: python tools/designs/ev2_b23.py [type ...]
Small things are written in centimetres inside a group with size .01."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

PR = ROOT / "everyday/props"
TOOL, INS, TECH = PR / "tools", PR / "instruments", PR / "tech"
r4 = lambda v: [round(float(q), 4) for q in v]


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r4(a), "to": r4(b), "radius": round(r, 4), "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, radius=None, **k):
    return {"name": n, "points": [r4([*p[:3], p[3] if len(p) > 3 else radius]) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def rbox(n, at, size, c, r=.008, **k):
    return box(n, r4(at), r4(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def torus(n, at, R, r, c, **k):
    """Ring (axis y; axis="z"/"x" turns it) of radius R and tube radius r."""
    ax = k.pop("axis", "y")
    if ax == "z": k["rotate"] = [90, 0, 0]
    if ax == "x": k["rotate"] = [0, 0, 90]
    return grp(n, [cyl("ring", [0, 0, 0], round(R + r, 4), round(2 * r, 4), c, round=1),
                   cyl("bore", [0, 0, 0], round(R - r, 4), round(5 * r, 4), c, mode="sub", round=0, blend=round(min(r * .9, (R - r) * .5), 4))], at=r4(at), **k)


def rrect(n, at, w, h, d, rc, c, **k):
    """Upright slab of a rounded rectangle (w x d, corner radius rc), height h."""
    return grp(n, [box("x", [0, 0, 0], r4([w, h, d - 2 * rc]), c), box("z", [0, 0, 0], r4([w - 2 * rc, h, d]), c),
                   cyl("corner", r4([w / 2 - rc, 0, d / 2 - rc]), rc, h, c, mirror="xz")], at=r4(at), **k)


def cm(shapes, at=(0, 0, 0)):
    return [grp("cm", shapes, at=at, size=.01)]


def tags(is_, aka, mats, mount="ground", setting=("home",), hollow=(), parts=None, sockets=None):
    lay = {n: {"material": m} for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    return t


def write(d, about, tg, layers, cand="c01"):
    p = d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(d.name, cand, "written")


def part(layers, joint, pivot=None, axis=None, **k):
    p = {"layers": layers, "joint": joint, **k}
    if pivot: p["pivot"] = r4(pivot)
    if axis: p["axis"] = axis
    return p


# ------------------------------------------------------------------ traffic cone
def traffic_cone():
    OR, OR2, WH = "#f2581c", "#e04c14", "#e4e4e2"
    rb, rt, y0, y1 = .138, .033, .032, .70
    R = lambda y: rb + (rt - rb) * (y - .07) / (y1 - .07)
    def band(n, a, b, c, g):
        return lathe(n, [0, (a + b) / 2, 0], [[R(a) + g, (a - b) / 2], [R(b) + g, (b - a) / 2]], c)
    body = [rrect("foot", [0, .016, 0], .40, .032, .40, .035, OR),
            cyl("flange", [0, .036, 0], .166, .016, OR, round=.7),
            lathe("cone", [0, .37, 0], [[.158, -.338], [.142, -.318], [R(.07), -.30], [rt, .322], [rt * .94, .33]], OR),
            band("white_low", .215, .335, WH, .0022), band("white_high", .43, .555, WH, .0022),
            cyl("hole", [0, y1, 0], .022, .09, "#8c2c0c", mode="sub", round=.05)]
    t = tags("traffic_cone", ["cone", "road cone", "safety cone", "pylon"], {"Plastic": "plastic"}, setting=("road", "street"), hollow=["Plastic"])
    write(TOOL / "traffic_cone", "Orange road cone on a square foot plate, round flange, two white reflective bands, open top.", t, [L("Plastic", body, .45)])


# ------------------------------------------------------------------ trowel
def trowel():
    ST, ST2, WD, WD2 = "#b6babd", "#9ea3a8", "#c08a52", "#a97440"
    R = 8.5
    blade = grp("blade", [grp("outline", [lathe("o", [0, 0, 8], [[4.1, -8], [4.9, -6], [4.85, -2], [4.1, 2], [2.5, 5.4], [1.1, 7.2], [0, 8.2]], ST, rotate=[90, 0, 0])]),
                          grp("dish", [cyl("o", [0, R + .2, 8], R + .2, 20, ST, axis="z", round=0), cyl("i", [0, R + .2, 8], R - .45, 22, ST2, axis="z", round=0, mode="sub"),
                                       box("low", [0, 0, 8], [14, 6, 20], ST, mode="intersect")], mode="intersect")])
    neck = [spl("tang", [[0, .35, 6.5, .55], [0, .6, 1.5, .8], [0, 2.2, -1.6, .75], [0, 3.1, -3.6, .75]], ST, blend=.4),
            spl("rib", [[0, .25, 9, .25], [0, .45, 4, .7]], ST, blend=.6),
            rod("ferrule", [0, 3.05, -3.2], [0, 2.85, -5.4], 1.55, "#cdd1d4", round=.2),
            rod("lip", [0, 2.88, -5.1], [0, 2.85, -5.5], 1.72, "#cdd1d4", round=.5)]
    wood = [grp("handle", [lathe("grip", [0, 0, 0], [[1.3, -6.2], [1.45, -4.5], [1.25, -2.0], [1.6, 2], [1.85, 4.2], [1.6, 5.7], [0, 6.4]], WD),
                           cyl("hole", [0, 4.1, 0], .65, 6, WD2, axis="z", mode="sub", round=0)], at=[0, 2.35, -11.4], rotate=[-94.5, 0, 0])]
    t = tags("trowel", ["hand trowel", "garden trowel", "spade", "gardening tool"], {"Steel": "stainless_steel", "Wood": "lumber"}, mount="surface", setting=("garden",))
    write(TOOL / "trowel", "Hand trowel lying flat: pointed dished steel blade with a rib, bent tang, steel ferrule, turned wooden grip with a hanging hole.",
          t, [L("Steel", cm(blade and [blade, *neck]), .35, .8), L("Wood", cm(wood), .6)])


# ------------------------------------------------------------------ watering can
def watering_can():
    G, G2, DK = "#27855a", "#339466", "#1a5a3b"
    body = [lathe("drum", [0, 11.5, 0], [[9.6, -11.5], [10.2, -10.8], [10.0, -9.5], [10.0, 9], [10.2, 10.3], [9.7, 11.5]], G),
            lathe("dome", [0, 24, 0], [[9.8, -1.2], [9.3, .6], [7.4, 2.4], [4, 3.4], [0, 3.7]], G),
            lathe("inside", [0, 13.5, 0], [[8.8, -12], [9.2, -10], [9.2, 9], [8.6, 11], [6, 13]], DK, mode="sub"),
            cyl("mouth", [4.6, 27, 0], 4.6, 8, G2, mode="sub", round=.05),
            torus("band_low", [0, 3.2, 0], 10.0, .45, G2), torus("band_high", [0, 18.6, 0], 10.0, .45, G2), torus("shoulder", [0, 23, 0], 9.75, .5, G2)]
    spout = [spl("spout", [[-8.6, 6.2, 0, 2.9], [-21.5, 21.5, 0, 1.45]], G, 1.0),
             rod("brace", [-9.5, 18.3, 0], [-17, 16.6, 0], .75, G),
             rod("rose_neck", [-21, 20.9, 0], [-23.2, 23.5, 0], 1.6, G, round=.2),
             grp("rose", [lathe("cup", [0, 0, 0], [[1.6, -1.8], [4.7, .7], [4.8, 1.5]], G),
                          cyl("face", [0, 1.55, 0], 4.3, .5, "#3d8c62", round=.3),
                          grp("holes", [cyl("h", [0, 1.9, 0], .28, .8, DK, mode="sub", round=0)], repeat=rad(6, 1.4), mode="sub"),
                          grp("holes2", [cyl("h", [0, 1.9, 0], .28, .8, DK, mode="sub", round=0)], repeat=rad(11, 2.9), mode="sub")], at=[-23.9, 24.3, 0], rotate=[0, 0, 40])]
    handles = [spl("arch", [[6.5, 25, 0], [6, 31.5, 0], [1, 35, 0], [-4.5, 32.5, 0], [-6.5, 25.5, 0]], G, 1.35),
               spl("back", [[8, 23.8, 0], [12.5, 25.5, 0], [15.5, 21, 0], [14, 13, 0], [9.2, 7.5, 0]], G, 1.3)]
    t = tags("watering_can", ["watering pot", "water can", "sprinkling can"], {"Plastic": "plastic"}, setting=("garden",), hollow=["Plastic"],
             sockets={"water": {"for": "water", "at": [0, .18, 0], "size": .18}, "rose": {"for": "water", "at": [-.251, .255, 0], "dir": [-.64, .77, 0], "size": .085}})
    write(TOOL / "watering_can", "Green watering can: ribbed drum with a domed shoulder and an open filling hole, long tapering spout with a brace and a pierced rose, arched top handle and looped back handle.",
          t, [L("Plastic", cm(body + spout + handles), .38)])


# ------------------------------------------------------------------ wheelbarrow
def wheelbarrow():
    G, G2, BK, RB = "#24814e", "#2e915a", "#1b1c1e", "#252628"
    def tub(n, y, w, h, d, c, **k):
        return box(n, [0, y, 0], [w, h, d], c, cone=.3, rotate=[180, 0, 0], round=.45, **k)
    front = lambda n, off, c, **k: box(n, [0, r4([-.156 + .1414 * 0])[0] - off * -.707, .461 - off * .707], [1.2, .4, 1.0], c, rotate=[135, 0, 0], **k)
    tray = [grp("tray", [tub("outer", 0, .68, .30, .94, G),
                         front("nose", 0, G, mode="sub"),
                         grp("inner", [tub("i", .035, .63, .30, .89, G2), front("nose_in", .035, G2, mode="sub")], mode="sub"),
                         box("top", [0, .45, 0], [1.4, .6, 1.4], G2, mode="sub")], at=[0, .50, .02]),
            grp("rim", [rrect("o", [0, 0, 0], .71, .028, .97, .13, G2), rrect("i", [0, 0, 0], .63, .1, .89, .10, G2, mode="sub")], at=[0, .652, .02])]
    frame = [grp("side", [spl("rail", [[.27, .70, -.78, .017], [.25, .545, -.52, .017], [.228, .375, -.35, .017], [.205, .34, -.22, .017], [.165, .30, .12, .017], [.125, .23, .40, .017], [.095, .2, .52, .017]], G, blend=0),
                          spl("bumper", [[.19, .32, .10, .016], [.21, .235, .46, .016], [.19, .21, .66, .016], [.11, .21, .76, .016], [0, .21, .78, .016]], G),
                          spl("leg", [[.215, .35, -.29, .016], [.235, .05, -.34, .016], [.235, .022, -.46, .016], [.235, .06, -.52, .016], [.222, .435, -.39, .016]], G),
                          rod("strut", [.12, .23, .40], [.17, .385, .23], .013, G),
                          rod("strut2", [.165, .31, .12], [.19, .368, .05], .013, G)], mirror="x"),
             rod("cross_back", [-.235, .04, -.40], [.235, .04, -.40], .014, G), rod("cross_mid", [-.19, .345, -.08], [.19, .345, -.08], .016, G),
             rod("axle", [-.11, .2, .50], [.11, .2, .50], .012, "#9aa0a4")]
    grips = [rod("grip", [.268, .698, -.775], [.295, .755, -.90], .024, BK, round=.5, mirror="x")]
    tyre = [grp("tyre", [torus("t", [0, 0, 0], .145, .055, RB, axis="x"),
                         grp("tread", [box("cut", [0, .2, 0], [.14, .02, .022], "#161718", rotate=[0, 25, 0])], repeat=rad(20, 0, "x"), mode="sub")], at=[0, .2, .50])]
    rim = [grp("rim", [torus("lip", [0, 0, 0], .095, .014, G2, axis="x"), cyl("disc", [0, 0, 0], .095, .035, G, axis="x", round=.2),
                       cyl("hub", [0, 0, 0], .035, .10, "#2f8456", axis="x", round=.3),
                       grp("holes", [cyl("h", [0, .064, 0], .019, .2, "#123d26", axis="x", mode="sub")], repeat=rad(6, 0, "x"), mode="sub")], at=[0, .2, .50])]
    w = {"wheel": part(["Rubber_wheel", "Steel_wheel"], "spin", [0, .2, .50], [1, 0, 0])}
    t = tags("wheelbarrow", ["barrow", "garden cart", "hand cart"], {"Steel": "steel", "Rubber": "rubber", "Rubber_wheel": "rubber", "Steel_wheel": "steel"},
             setting=("garden", "farm", "workshop"), hollow=["Steel"], parts=w)
    write(TOOL / "wheelbarrow", "Green wheelbarrow: deep tapered steel tray with a rolled rim on a bent tube frame with a front bumper hoop, two U legs, black grips and a treaded pneumatic wheel.",
          t, [L("Steel", tray + frame, .4, .5), L("Rubber", grips, .8), L("Rubber_wheel", tyre, .85), L("Steel_wheel", rim, .45, .5)])


# ------------------------------------------------------------------ whiteboard
def whiteboard():
    AL, AL2, WH, BK, GY = "#d3d8dc", "#b3b9be", "#ffffff", "#222426", "#6d7277"
    yb, H, W = .84, 1.02, 1.5
    yc = yb + H / 2
    panel = [rbox("panel", [0, yc, 0], [W - .03, H - .03, .018], WH, .003)]
    frame = [grp("frame", [rbox("top", [0, yc + H / 2 - .016, 0], [W, .032, .034], AL, .006), rbox("bot", [0, yc - H / 2 + .016, 0], [W, .032, .034], AL, .006),
                           rbox("side", [W / 2 - .016, yc, 0], [.032, H, .034], AL, .006, mirror="x"),
                           grp("corner", [rbox("c", [W / 2 - .025, H / 2 - .025, 0], [.056, .056, .04], GY, .012)], at=[0, yc, 0], mirror="x"),
                           grp("corner2", [rbox("c", [W / 2 - .025, -H / 2 + .025, 0], [.056, .056, .04], GY, .012)], at=[0, yc, 0], mirror="x")])]
    stand = [grp("side", [rbox("post", [W / 2 + .045, .70, 0], [.042, 1.20, .042], AL, .006),
                          rbox("foot", [W / 2 + .045, .11, 0], [.055, .04, .62], AL, .012),
                          rod("pivot", [W / 2 - .002, 1.26, 0], [W / 2 + .045, 1.26, 0], .013, AL2)], mirror="x"),
             rbox("cross", [0, .30, 0], [W + .09, .045, .025], AL, .006),
             grp("tray", [rbox("shelf", [0, .765, .025], [W + .09, .016, .085], AL, .004), rbox("lip", [0, .778, .067], [W + .09, .026, .010], AL2, .003),
                          rbox("back", [0, .755, -.012], [W + .09, .06, .022], AL, .004)])]
    black = [grp("caster", [grp("wheel", [cyl("w", [0, .033, .02], .033, .026, BK, axis="x", round=.4), cyl("hub", [0, .033, .02], .012, .032, GY, axis="x")], at=[0, 0, 0]),
                            rbox("fork", [0, .064, .005], [.038, .03, .05], BK, .01), rod("stem", [0, .07, 0], [0, .095, 0], .011, GY)], at=[W / 2 + .045, 0, .0], mirror="x")]
    casters = grp("casters", [grp("c", [cyl("w", [0, .033, .018], .033, .026, BK, axis="x", round=.4), cyl("hub", [0, .033, .018], .012, .032, GY, axis="x"),
                                        rbox("fork", [0, .064, .004], [.036, .03, .048], BK, .01), rod("stem", [0, .07, 0], [0, .095, 0], .011, GY)], at=[W / 2 + .045, 0, .275]),
                             grp("c2", [cyl("w", [0, .033, .018], .033, .026, BK, axis="x", round=.4), cyl("hub", [0, .033, .018], .012, .032, GY, axis="x"),
                                        rbox("fork", [0, .064, .004], [.036, .03, .048], BK, .01), rod("stem", [0, .07, 0], [0, .095, 0], .011, GY)], at=[W / 2 + .045, 0, -.275])], mirror="x")
    knobs = [rod("knob", [W / 2 + .06, 1.26, 0], [W / 2 + .10, 1.26, 0], .028, BK, mirror="x", round=.35)]
    t = tags("whiteboard", ["white board", "dry erase board", "presentation board", "marker board"],
             {"Aluminium": "aluminium", "Plastic": "plastic", "Aluminium_board": "aluminium", "Plastic_board": "plastic"}, setting=("office", "school"),
             parts={"board": part(["Aluminium_board", "Plastic_board"], "hinge", [0, 1.26, 0], [1, 0, 0])})
    write(TOOL / "whiteboard", "Rolling whiteboard: white panel in an aluminium frame that turns on two pivots, post stand with a crossbar, an empty marker tray and four swivel casters.",
          t, [L("Aluminium", stand, .35, .7), L("Plastic", [casters] + knobs, .55), L("Aluminium_board", frame, .35, .7), L("Plastic_board", panel, .25)])


# ------------------------------------------------------------------ acoustic guitar
def acoustic_guitar():
    TOP, BACK, CREAM, NECK, FB, DK, ST, IV = "#efb660", "#7a3b1f", "#efe0bc", "#8e4c28", "#3a2218", "#1c120d", "#c9cdd0", "#eee6d0"
    P = [[0, 0], [10.5, .7], [15.6, 3.4], [18.4, 9], [18.5, 13], [16.6, 18.5], [12.6, 24], [11.4, 28], [12.6, 32], [14.1, 37.5], [13.4, 42.5], [10, 46.5], [5, 48.3], [0, 49]]
    def plate(n, c, shrink, z0, z1, **k):
        pr = [[max(0, r - shrink) if r else 0, y] for r, y in P]
        pr[0][1] += shrink; pr[-1][1] -= shrink
        return grp(n, [lathe("outline", [0, 0, 0], pr, c), box("slab", [0, 24.5, (z0 + z1) / 2], [44, 56, z1 - z0], c, mode="intersect")], **k)
    hole_y, f = 33, 5.0
    body = [plate("sides", BACK, 0, -5, 4.4), plate("binding", CREAM, 0, 4.1, 4.9), plate("top", TOP, .55, 4.4, 5.15),
            cyl("soundhole", [0, hole_y, 5], 4.7, 3.2, DK, axis="z", mode="sub"),
            torus("rosette", [0, hole_y, 5.05], 5.6, .3, FB, axis="z"), torus("rosette2", [0, hole_y, 5.05], 6.5, .16, FB, axis="z")]
    guard = grp("guard", [ball("leaf", [5.9, 27.6, 5.05], [7.6, 12, .9], "#7c2d20", rotate=[0, 0, 22]), cyl("keep", [0, hole_y, 5], 6.7, 6, "#7c2d20", axis="z", mode="sub")])
    bridge = [rbox("bridge", [0, 13.5, 5.6], [15, 3, 1.2], FB, .5), rbox("saddle", [0, 14, 6.3], [8, .7, .8], IV, .2),
              grp("pins", [ball("pin", [0, 12.8, 6.25], [.8, .8, .8], IV)], repeat=lin(6, 1, 1, 1.15, 0, 0))]
    neck = [rbox("heel", [0, 47, 1.5], [5.6, 6, 7], NECK, 1.6),
            box("neck", [0, 62, 4.9], [5.4, 32, 2.4], NECK, cone=.14, round=.45),
            box("fingerboard", [0, 58.5, 6.2], [5.6, 39.6, .8], FB, cone=.16, round=.1),
            grp("frets", [box("fret", [0, 0, 6.6], [4.9, .28, .3], ST)], at=[0, 61.5, 0], repeat=lin(1, 14, 1, 0, 2.4, 0))]
    head = grp("head", [rbox("plate", [0, 9, 0], [8, 18, 2.2], NECK, .9), rbox("face", [0, 9, 1.0], [7.4, 17.4, .5], FB, .2),
                        box("slot", [1.9, 8.8, 0], [1.3, 11, 4], DK, mode="sub", round=.5, mirror="x"),
                        grp("tuners", [rod("post", [3.6, 0, -.2], [5.6, 0, -.2], .45, ST), ball("button", [6.1, 0, -.2], [1.3, 2, 1.1], IV),
                                       rbox("plate", [4.0, 0, -.4], [.6, 2.2, 1.4], ST, .2)], at=[0, 8.8, 0], repeat=lin(1, 3, 1, 0, 4.4, 0), mirror="x")],
               at=[0, 77.5, 4.6], rotate=[-9, 0, 0])
    strings = [rod(f"string{i}", [-2.9 + i * 1.16, 14, 6.9], [-1.75 + i * .7, 78.3, 6.85], .13, ST, round=0) for i in range(6)]
    t = tags("acoustic_guitar", ["guitar", "classical guitar", "folk guitar"], {"Wood": "lumber", "Steel": "steel", "Plastic": "plastic"}, mount="held", setting=("home", "theatre"), hollow=["Wood"])
    write(INS / "acoustic_guitar", "Acoustic guitar standing upright: figure-eight body with a honey spruce top, cream binding and dark sides and back, sound hole with rosette, pickguard, bridge, fretted neck, slotted head with six tuners and six strings.",
          t, [L("Wood", cm(body + neck + [head, rbox("bridge", [0, 13.5, 5.6], [15, 3, 1.2], FB, .5)]), .4), L("Plastic", cm([guard] + bridge[1:]), .4), L("Steel", cm(strings), .25, .9)])


# ------------------------------------------------------------------ bagpipes
def bagpipes():
    RED, GRN, YEL, BK, IV, CORD = "#c42429", "#26352c", "#e0bc55", "#201a18", "#ead9a8", "#c0262c"
    B = [[-22, 32, 0, 3.8], [-15, 31.5, 0, 7.5], [-3, 24, 0, 10.6], [12, 21.5, 0, 9.8], [25, 25, 0, 6.6]]
    bag = lambda n, g, c: spl(n, [[x, y, z, r + g] for x, y, z, r in B], c)
    def stripes(n, c, g, w, off):
        return grp(n, [bag("cover", g, c), grp("bands", [box("v", [off, 25, 0], [w, 60, 40], c, rotate=[0, 0, 14], repeat=lin(9, 1, 1, 7.6, 0, 0)),
                                                         grp("h", [box("h", [0, 0, 0], [80, w, 40], c)], at=[0, 25 + off, 0], rotate=[0, 0, 14], repeat=lin(1, 6, 1, 0, 7.6, 0))], mode="intersect")])
    cloth = [bag("bag", 0, RED), stripes("dark", GRN, .12, 1.15, 0), stripes("gold", YEL, .2, .4, 3.1)]
    def pipe(n, a, b, r, marks, end=True):
        a, b = list(a), list(b); v = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(x * x for x in v))
        at = lambda t: [p + q * t for p, q in zip(a, v)]
        wood, ivory = [rod(n, a, b, r, BK, round=.15)], []
        for i, t in enumerate(marks):
            ivory.append(rod(f"{n}_ring{i}", at(t - .6 / l), at(t + .6 / l), r + .55, IV, round=.4))
            wood.append(rod(f"{n}_swell{i}", at(t - 2.3 / l), at(t - .5 / l), r + .35, BK, round=.5))
        if end: ivory.append(rod(f"{n}_cap", at(1 - .5 / l), at(1 + 1.0 / l), r + 1.0, IV, round=.6))
        return wood, ivory
    pipes = [pipe("drone_tall", (-3, 32, 0), (13.8, 88, 0), 1.15, [.14, .42, .68, .93]),
             pipe("drone_mid", (5, 29, -1), (23, 66, -1), 1.15, [.24, .55, .9]),
             pipe("drone_low", (11.5, 27, 1), (35, 54, 1), 1.15, [.22, .54, .9]),
             pipe("blow", (-9, 34, 0), (-13.6, 59, 0), 1.1, [.3]),
             pipe("chanter", (-22, 32, 0), (-27.6, 1.2, 0), 1.15, [.09], end=False)]
    wood = [x for w, _ in pipes for x in w] + [lathe("sole", [-27.6, 2.2, 0], [[2.0, -1.6], [1.2, 1.6]], BK),
                                               rod("stock", [-22, 32, 0], [-23.2, 25.5, 0], 2.4, BK, round=.3)]
    ivory = [x for _, i in pipes for x in i] + [cyl("sole_ring", [-27.6, .7, 0], 2.7, 1.4, IV, round=.6)]
    cords = [spl("cord_a", [[13, 85, 0], [14.5, 71, 0], [22.5, 64, -1]], CORD, .42), spl("cord_b", [[22.5, 64, -1], [26, 55, .5], [34, 53, 1]], CORD, .42),
             spl("cord_c", [[13, 85, 0], [10, 66, 0], [9, 44, 0]], CORD, .42), spl("drop", [[34, 53, 1], [35, 47, 1.5], [34.5, 42, 1.5]], CORD, .42),
             ball("knot", [34.5, 41.5, 1.5], [2.4, 2.4, 2.4], CORD), lathe("tassel", [34.5, 37, 1.5], [[2.2, -4], [1.6, 0], [.5, 4]], CORD)]
    t = tags("bagpipes", ["bagpipe", "highland pipes", "pipes"], {"Cloth": "cloth", "Wood": "ebony", "Ivory": "plastic", "Cloth_cord": "cloth"}, mount="held", setting=("festival", "castle"), hollow=["Cloth"])
    t["layers"] = {"Cloth": {"material": "cloth", "hollow": True}, "Wood": {"material": "ebony"}, "Plastic": {"material": "plastic"}, "Rope": {"material": "rope"}}
    write(INS / "bagpipes", "Highland bagpipes: red tartan bag, three drones with ivory mounts tied by a red cord with a tassel, blowpipe and a long chanter with a flared sole.",
          t, [L("Cloth", cm(cloth), .95), L("Wood", cm(wood), .35), L("Plastic", cm(ivory), .4), L("Rope", cm(cords), .9)])


# ------------------------------------------------------------------ drum
def drum():
    WD, WD2, CH, CH2, SKIN, STK = "#a04f22", "#8a421c", "#d0d4d8", "#a4aab0", "#eee8d8", "#dcae6e"
    R = 18
    shell = [lathe("shell", [0, 9.5, 0], [[R - .6, -7.5], [R - .6, 7.5]], WD)]
    head = [cyl("head", [0, 17.0, 0], R - .25, 1.6, SKIN, round=.3), cyl("head_under", [0, 2.0, 0], R - .25, 1.6, SKIN, round=.3)]
    def hoop(n, y, h=2.0):
        return grp(n, [lathe("h", [0, y, 0], [[R + .2, -h / 2], [R + .9, -h / 2 + .3], [R + .9, h / 2 - .3], [R + .2, h / 2]], CH),
                       cyl("bore", [0, y, 0], R - .7, h + 2, CH2, mode="sub", round=0)])
    metal = [hoop("top", 17.4), hoop("bottom", 1.0), torus("bead_low", [0, 3.2, 0], R - .35, .5, CH), torus("bead_high", [0, 15.8, 0], R - .35, .5, CH),
             grp("lugs", [grp("lug", [rbox("body", [R + .25, 9.5, 0], [1.9, 7.4, 2.3], CH, .8), rbox("ridge", [R + 1.2, 9.5, 0], [.8, 5, 1], CH2, .35),
                                      rod("tension", [R + .75, 9.5, 0], [R + .75, 17, 0], .36, CH2), rod("tension_low", [R + .75, 1.5, 0], [R + .75, 9.5, 0], .36, CH2),
                                      rbox("claw", [R + .7, 18.2, 0], [1.3, 1.0, 1.7], CH, .3), rbox("claw_low", [R + .7, .5, 0], [1.3, 1.0, 1.7], CH, .3)])],
                 repeat=rad(8, 0))]
    def stick(n, a, b):
        v = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(x * x for x in v)); at = lambda t: [p + q * t for p, q in zip(a, v)]
        return [rod(n, at(.16), b, .75, STK, round=.9), rod(n + "_taper", a, at(.22), .75, STK, round=.5, cone=0),
                ball(n + "_tip", a, [1.7, 1.5, 1.7], STK)]
    sticks = stick("stick_a", [-6, 18.55, 9], [23, 21.0, -10]) + stick("stick_b", [-3.5, 18.55, 12.5], [28, 21.0, -1])
    t = tags("drum", ["snare drum", "snare", "percussion"], {"Wood": "lumber", "Leather": "rawhide", "Steel": "steel", "Wood_sticks": "lumber"}, mount="surface", setting=("theatre", "festival"), hollow=["Wood", "Steel"],
             parts={"sticks": part(["Wood_sticks"], "loose")})
    write(INS / "drum", "Snare drum: red-brown wooden shell, cream heads, chrome hoops, eight lugs with tension rods, two drumsticks lying on the head.",
          t, [L("Wood", cm(shell), .35), L("Leather", cm(head), .8), L("Steel", cm(metal), .22, .9), L("Wood_sticks", cm(sticks), .5)])


def up_r(shapes, f):
    """The same shapes with every cross-section (y, z and radii, not x) f times as thick."""
    out = []
    for x in shapes:
        y = dict(x)
        if "children" in y: y["children"] = up_r(y["children"], f)
        for k in ("at", "from", "to"):
            if k in y: y[k] = r4([y[k][0], y[k][1] * f, y[k][2] * f])
        if "radius" in y: y["radius"] = round(y["radius"] * f, 4)
        if "size" in y:
            ax = y.get("axis")
            y["size"] = r4([y["size"][0] * f, y["size"][1], y["size"][2] * f] if ax == "x" else [y["size"][0], y["size"][1] * f, y["size"][2] * f])
        out.append(y)
    return out


# ------------------------------------------------------------------ flute
def flute():
    SV, SV2, SV3, DK, ST = "#d7dadd", "#eef0f2", "#a9adb2", "#2a2d30", "#8f949b"
    ang = 17.0; c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    cx, cy = 0, 17.5
    pos = lambda u, v=0: [cx + u * c - v * sn, cy + u * sn + v * c]
    # the flute, built along x (u), then turned
    fl = [rod("body", [-33, 0, 0], [33, 0, 0], .95, SV, round=.1),
          cyl("bore", [-32.5, 0, 0], .65, 4, DK, axis="x", mode="sub"),
          grp("joints", [cyl("ring", [u, 0, 0], 1.2, .9, SV2, axis="x", round=.4) for u in (-32.6, -20.5, -19.3, 17.5, 19.0)] + [cyl("crown", [33.3, 0, 0], 1.15, 1.6, SV3, axis="x", round=.5)]),
          rbox("lip_plate", [26, .85, .1], [4.6, .9, 2.4], SV2, .45),
          cyl("blow_hole", [26, 1.6, .1], .55, 1.4, DK, mode="sub"),
          rod("key_rod", [-31, .9, -.9], [13, .9, -.9], .3, SV3),
          grp("posts", [rod("post", [u, .3, -.6], [u, 1.1, -.9], .34, SV3) for u in (-31, -22, -12, -2, 6, 13)])]
    for i, u in enumerate((-17.5, -14.6, -11.7, -8.8, -5.3, -2.4, .5, 4.4, 8.3, 11.6)):
        fl += [cyl(f"key{i}", [u, 1.15, .1], 1.12 if i % 4 else 1.3, .65, SV2, round=.45), rod(f"arm{i}", [u, 1.2, -.9], [u, 1.25, 0], .24, SV3)]
    for i, (u, w) in enumerate(((-28.5, 2.6), (-24.5, 3.2), (-21.8, 1.5))):
        fl.append(rbox(f"foot_key{i}", [u, .7, 1.05], [w, .55, 1.0], SV2, .25))
    fl.append(rod("foot_rod", [-30, .5, .9], [-22, .5, .9], .28, SV3))
    flute_g = grp("turned", [grp("fat", up_r(fl, 1.45))], at=[cx, cy, 0], rotate=[0, 0, ang])
    stand = [rbox("base", [2, .9, 0], [30, 1.8, 9], ST, .5)]
    for i, u in enumerate((-8, 13)):
        x, y = pos(u, -2.0)
        stand += [rod(f"post{i}", [x, 1.2, 0], [x, y - .2, 0], .85, ST), cyl(f"collar{i}", [x, 2.1, 0], 1.5, 1.2, ST, round=.4),
                  grp(f"cradle{i}", [rbox("seat", [0, -1.45, 0], [2.6, 1.2, 2.6], ST, .4), rbox("cheek", [0, -.3, 1.25], [2.2, 2.0, .65], ST, .3), rbox("cheek_back", [0, -.3, -1.25], [2.2, 2.0, .65], ST, .3)],
                      at=[*pos(u), 0], rotate=[0, 0, ang])]
    t = tags("flute", ["concert flute", "silver flute", "pipe"], {"Silver": "silver", "Plastic": "plastic"}, mount="surface", setting=("theatre", "school"), hollow=["Silver"],
             parts={"flute": part(["Silver"], "loose")})
    write(INS / "flute", "Silver concert flute with lip plate, joint rings, key cups and key rods, resting slanted on a small grey display stand with two cradles.",
          t, [L("Silver", cm([flute_g]), .22, .9), L("Plastic", cm(stand), .5)])


# ------------------------------------------------------------------ french horn
def french_horn():
    BR, BR2, BR3, SV = "#d8b04a", "#e8c766", "#b58e32", "#cfd3d6"
    CX, CY = 10, 19
    z = lambda n, x, y, R, r, c=BR, zz=0: torus(n, [x, y, zz], R, r, c, axis="z")
    coil = [z("coil_outer", CX, CY, 17.4, 1.15), z("coil_mid", CX - .6, CY + .5, 15.2, .8, BR2, 1.9), z("coil_back", CX + .3, CY - .4, 16.2, .9, BR3, -2.2),
            z("coil_inner", CX - 3.2, CY + 2.4, 10.6, .75, BR, 1.0)]
    def loop(n, x0, x1, y, h, zz, r=.75, c=BR2):
        "A U-turn of tubing: two straight runs and a half ring at the left end."
        return grp(n, [rod("top", [x0, y + h, zz], [x1, y + h, zz], r, c), rod("low", [x0, y - h, zz], [x1, y - h, zz], r, c),
                       grp("bend", [z("ring", x0, y, h, r, c, zz), box("half", [x0 - h - r, y, zz], [2 * (h + r), 3 * (h + r), 4], c, mode="intersect")])])
    loops = [loop("loop_a", 6, 17, 24.5, 2.3, 3.0), loop("loop_b", 4, 17, 17, 3.1, 3.4, c=SV), loop("loop_c", 9, 18, 10.5, 2.4, 2.6),
             rod("cross_a", [17, 26.8, 3], [20, 22, 3], .75, BR2), rod("cross_b", [17, 13.9, 3.4], [21.5, 16, 1], .75, BR),
             rod("stay_a", [CX, CY - 17, 0], [CX - 1, CY - 8, 2], .55, BR3), rod("stay_b", [CX + 3, CY + 8, 2], [CX + 5, CY + 16.8, 0], .55, BR3),
             rod("stay_c", [CX - 16.8, CY, 0], [CX - 10, CY + 1, 1], .55, BR3), rod("stay_d", [CX + 8, CY - 1, 2.8], [CX + 17, CY - 2, 0], .7, BR3)]
    valves = []
    for i, y in enumerate((23.5, 19.0, 14.5)):
        valves += [cyl(f"valve{i}", [17.5, y, 2.6], 2.0, 6.6, SV, axis="z", round=.2), cyl(f"cap{i}", [17.5, y, 6.3], 1.25, 1.0, BR2, axis="z", round=.5),
                   rod(f"key{i}", [17.5, y + .6, 6.5], [24, y + 2.0, 6.5], .42, SV), ball(f"pad{i}", [24.6, y + 2.1, 6.5], [2.6, 1.6, 1.4], SV, rotate=[0, 0, 12])]
    pipe = [spl("leadpipe", [[18, 25, 3], [25.5, 21, 2], [27.8, 27, 1], [25.6, 37, .5], [24.6, 42.5, .5]], BR, .85)]
    mouth = [lathe("mouthpiece", [24.4, 44.3, .5], [[.75, -2.2], [.7, -.4], [1.0, .6], [1.9, 2.0], [1.8, 2.4]], SV, rotate=[0, 0, 7])]
    tail = [spl("tail", [[-7.5, 10, 2.6], [-2, 5.2, 2], [3.5, 2.6, .8], [9.5, CY - 17.4, 0]], BR, 1.0)]
    tail[0]["points"] = [[-7.5, 10, 2.6, 2.3], [-2, 5.2, 2, 1.8], [3.5, 2.6, .8, 1.4], [9.5, 1.6, 0, 1.15]]
    prof = [[2.3, 0], [2.9, 5], [4.1, 10], [6.2, 14.5], [9.3, 17.7], [14.2, 20.4]]
    inner = [[1.7, -.2], [2.3, 5], [3.5, 10], [5.5, 14.3], [8.6, 17.3], [13.4, 20.2], [14.4, 21.4]]
    bell = grp("bell", [grp("cone", [lathe("o", [0, 0, 0], prof, BR2), lathe("i", [0, 0, 0], inner, BR3, mode="sub"),
                                     torus("rim", [0, 20.3, 0], 13.9, .5, BR)], rotate=[0, 0, 66])], at=[-7.2, 9.8, 2.6], rotate=[0, 28, 0])
    t = tags("french_horn", ["horn", "brass horn", "orchestral horn"], {"Brass": "brass", "Steel": "steel"}, mount="held", setting=("theatre",), hollow=["Brass", "Steel"])
    write(INS / "french_horn", "French horn standing on its coil: round wrapped tubing with inner crooks, three rotary valves with paddle keys, lead pipe with mouthpiece and a wide flared bell turned to the front left.",
          t, [L("Brass", cm(coil + loops + pipe + tail + [bell]), .24, .9), L("Steel", cm(valves + mouth), .24, .9)])


# ------------------------------------------------------------------ harp
def harp():
    RW, RW2, RW3, LT, GOLD, IN = "#8a3c1e", "#6c2c15", "#a04d27", "#d9a564", "#cfa348", "#e3c27c"
    colx = -.29
    a0, a1 = (-.09, .17), (.425, 1.27)                                   # soundboard line
    base = [rbox("plinth", [-.10, .035, 0], [.60, .07, .40], RW2, .018), rbox("step", [-.11, .115, 0], [.52, .10, .33], RW, .014),
            rbox("cap", [-.11, .17, 0], [.55, .025, .36], RW3, .008), box("panel", [-.11, .113, .165], [.30, .055, .012], RW2, mode="sub"),
            grp("feet", [ball("foot", [.17, .015, .17], [.07, .04, .07], RW2)], at=[-.11, 0, 0], mirror="xz")]
    column = [lathe("shaft", [colx, .92, 0], [[.042, -.73], [.036, .66]], RW),
              lathe("foot", [colx, .25, 0], [[.075, -.07], [.072, -.04], [.05, .0], [.043, .07]], RW3),
              lathe("capital", [colx, 1.66, 0], [[.037, -.08], [.052, -.04], [.045, -.015], [.066, .03], [.07, .055]], RW3),
              cyl("crown", [colx, 1.73, 0], .075, .035, RW2, round=.6),
              grp("rings", [torus("r", [0, 0, 0], .042, .014, GOLD)], at=[colx, .36, 0]), torus("r2", [colx, 1.12, 0], .042, .014, RW3), torus("r3", [colx, 1.17, 0], .042, .012, RW3)]
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]; ang = -math.degrees(math.atan2(dx, dy)); ln = math.hypot(dx, dy)
    mid = [(a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2, 0]
    h = ln / 2 + .02
    sbox = grp("soundbox", [grp("back", [lathe("shell", [0, 0, 0], [[.17, -h], [.135, -h * .4], [.092, h * .4], [.062, h]], "#e6ad68"),
                                         box("half", [.2, 0, 0], [.4, 2.4, .5], "#e6ad68", mode="intersect")]),
                            box("board", [-.004, 0, 0], [.022, ln + .02, .31], "#ffdda2", cone=.63),
                            box("strip", [-.017, 0, 0], [.012, ln - .02, .045], RW3, cone=.4),
                            grp("edge", [rod("e", [.0, -h, .166], [.0, h, .062], .014, RW2)], mirror="z"),
                            rod("spine", [.17, -h, 0], [.062, h, 0], .016, RW)], at=mid, rotate=[0, 0, ang])
    N = [[colx, 1.675, .062], [-.18, 1.64, .06], [-.04, 1.47, .05], [.14, 1.36, .044], [.29, 1.335, .046], [.40, 1.385, .052], [.47, 1.34, .048], [.445, 1.25, .05]]
    def neck_shape(n, c, shrink, depth):
        return grp(n, [spl("curve", [[x, y, 0, r - shrink] for x, y, r in N], c), box("slab", [.08, 1.48, 0], [1.2, .8, depth], c, mode="intersect")])
    neck = [neck_shape("neck", RW, 0, .062), neck_shape("inlay", "#e0bd62", .011, .074),
            grp("scroll", [cyl("eye", [.455, 1.355, 0], .028, .084, GOLD, axis="z", round=.5), cyl("eye2", [.455, 1.355, 0], .012, .10, RW2, axis="z", round=.5)])]
    def neck_y(x):
        low = [(px, py - r) for px, py, r in N[:6]]
        for (x0, y0), (x1, y1) in zip(low, low[1:]):
            if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return low[-1][1]
    strings, pins = [], []
    for i in range(19):
        x = -.215 + i * .0335
        yb = a0[1] + (x - a0[0]) * dy / dx if x > a0[0] else .17
        yt = neck_y(x) + .025
        col = "#a3261e" if i % 7 == 2 else ("#2c2a33" if i % 7 == 5 else "#ddd6c4")
        strings.append(rod(f"s{i}", [x, yb - .01, 0], [x, yt, 0], .0032, col, round=0))
        pins.append(rod(f"pin{i}", [x, yt + .018, -.05], [x, yt + .018, .05], .0065, GOLD))
    pedals = grp("pedals", [grp("p", [rod("lever", [0, .045, .18], [0, .03, .26], .009, GOLD), rbox("pad", [0, .03, .262], [.026, .016, .035], GOLD, .006)], repeat=lin(3, 1, 1, .075, 0, 0))], at=[-.10, 0, 0])
    t = tags("harp", ["concert harp", "pedal harp", "lyre"], {"Wood": "mahogany", "Brass": "brass", "Steel": "steel"}, setting=("palace", "theatre"), hollow=["Wood"])
    write(INS / "harp", "Concert harp: fluted-looking round column with mouldings and capital, a swan curved neck with gilt inlay and tuning pins, a half round soundbox with a light soundboard, strings and a stepped base with pedals.",
          t, [L("Wood", base + column + [sbox, neck[0]], .35), L("Brass", neck[1:] + pins + [pedals], .3, .8), L("Steel", strings, .35, .3)])


# ------------------------------------------------------------------ maracas
def maracas():
    WD, RED, YEL, GRN, BLU = "#d3a366", "#cf2a22", "#f2c148", "#2f9046", "#2356a8"
    HP = [[.9, -6.2], [1.8, -5.7], [2.7, -4.8], [3.8, -3.1], [4.5, -1.3], [4.8, .6], [4.65, 2.4], [4.0, 4.1], [3.0, 5.2], [1.8, 5.9], [.9, 6.15], [0, 6.25]]
    def one(n, top, bot, z):
        tx, ty = top; bx, by = bot; L_ = math.hypot(tx - bx, ty - by); ang = -math.degrees(math.atan2(tx - bx, ty - by))
        head_c = L_ - 6.0
        bands = []
        for i, (lo, hi, c) in enumerate(((-6.4, -2.4, BLU), (-2.4, .2, GRN), (.2, 2.9, YEL), (2.9, 6.4, RED))):
            bands.append(grp(f"band{i}", [lathe("skin", [0, 0, 0], HP, c), box("slice", [0, (lo + hi) / 2, 0], [12, hi - lo, 12], c, mode="intersect")]))
        handle = lathe("handle", [0, 0, 0], [[0, 0], [1.1, .25], [1.55, .9], [1.72, 1.9], [1.35, 4.5], [1.05, 9], [1.05, head_c - 8], [1.35, head_c - 5.6]], WD)
        return grp(n, [handle, grp("head", bands, at=[0, head_c, 0])], at=[bx, by, z], rotate=[0, 0, ang])
    a = one("left", (-9.0, 27.5), (5.0, .5), 1.0)
    b = one("right", (9.0, 27.0), (-5.0, .5), -1.0)
    t = tags("maracas", ["maraca", "shakers", "rumba shakers"], {"Wood": "lumber", "Wood_second": "lumber"}, mount="held", setting=("festival", "party"), hollow=["Wood", "Wood_second"],
             parts={"second": part(["Wood_second"], "loose")})
    write(INS / "maracas", "A pair of crossed maracas: egg shaped heads painted in blue, green, yellow and red bands on turned pale wooden handles.",
          t, [L("Wood", cm([a]), .3), L("Wood_second", cm([b]), .3)])


# ------------------------------------------------------------------ triangle
def triangle():
    SV, SV2, BK = "#c6cacf", "#e0e3e6", "#6d7075"
    R = 5.6
    A, B, C = (-95, 45), (0, 210), (95, 62)          # bottom left, top, right end (mm)
    def toward(p, q, d):
        l = math.dist(p, q); return (p[0] + (q[0] - p[0]) * d / l, p[1] + (q[1] - p[1]) * d / l)
    end = (62, 45)
    P = lambda p: [p[0], p[1], 0]
    def bend(n, corner, p, q, d):
        u, v = toward(corner, p, d), toward(corner, q, d)
        m = (corner[0] * .5 + (u[0] + v[0]) * .25, corner[1] * .5 + (u[1] + v[1]) * .25)
        return spl(n, [P(u), P(toward(u, corner, d * .42)), P(m), P(toward(v, corner, d * .42)), P(v)], SV, R)
    d = 17
    bars = [rod("base", P(end), P(toward(A, end, d - 1)), R, SV, round=1),
            bend("bend_low", A, end, B, d),
            rod("left", P(toward(A, B, d - 1)), P(toward(B, A, d - 1)), R, SV, round=1),
            bend("bend_top", B, A, C, d),
            rod("right", P(toward(B, C, d - 1)), P(C), R, SV, round=1)]
    loop = [spl("loop", [[0, 196, 6], [-10, 212, 7], [-11, 232, 2], [0, 243, 0], [11, 232, -2], [10, 212, -7], [0, 196, -6], [-4, 194, 0]], BK, 3.4),
            spl("knot", [[-4, 194, 0], [0, 196, 6]], BK, 3.4)]
    beater = [rod("beater", [-2, 122, 10.2], [95, 6, 10.2], 5.0, SV2, round=1), rod("grip", [83, 20.4, 10.2], [96, 4.8, 10.2], 5.8, "#d9d2c4", round=.8)]
    g = lambda s: [grp("mm", s, size=.001)]
    t = tags("triangle", ["triangle instrument", "musical triangle", "percussion triangle"], {"Steel": "steel", "Steel_beater": "steel", "Rope": "rope"}, mount="held", setting=("school", "theatre"),
             parts={"beater": part(["Steel_beater"], "loose")})
    write(INS / "triangle", "Orchestra triangle: one bent steel rod open at a lower corner, a cord loop to hold it by and a steel beater leaning across the base.",
          t, [L("Steel", g(bars), .2, .95), L("Rope", g(loop), .8), L("Steel_beater", g(beater), .2, .95)])


# ------------------------------------------------------------------ arcade machine
def arcade_machine():
    BK, BK2, DG, RED, PAN, ST = "#37383f", "#222329", "#4a4c55", "#c23428", "#6e8fb0", "#b9bec3"
    # front outline (z, y), bottom to top
    F = [(.30, 0), (.30, .80), (.43, .87), (.43, .95), (.22, 1.04), (.10, 1.52), (.33, 1.57), (.29, 1.82)]
    back = -.38
    def profile(n, x0, x1, c, inset):
        w = x1 - x0; xm = (x0 + x1) / 2
        kids = []
        for i, ((z0, y0), (z1, y1)) in enumerate(zip(F, F[1:])):
            z0, z1 = z0 - inset, z1 - inset
            lo = min(z0, z1) - .001
            a = math.degrees(math.atan2(z1 - z0, y1 - y0)); l = math.hypot(z1 - z0, y1 - y0)
            slab = [box("fill", [xm, (y0 + y1) / 2, (back + max(z0, z1)) / 2], r4([w, y1 - y0 + .001, max(z0, z1) - back]), c)]
            if abs(z1 - z0) > .001:
                nz, ny = (y1 - y0) / l, -(z1 - z0) / l
                slab.append(box("face", r4([xm, (y0 + y1) / 2 - ny * .5, (z0 + z1) / 2 - nz * .5]), [w + .1, 1.6, 1.0], c, rotate=r4([a, 0, 0]), mode="intersect"))
            kids.append(grp(f"s{i}", slab))
        return grp(n, kids)
    sides = grp("sides", [profile("side", .30, .34, BK, 0)], mirror="x")
    body = profile("core", -.305, .305, BK, .025)
    trim = grp("trim", [rod(f"t{i}", [.325, max(y0, .012), z0], [.325, y1, z1], .017, RED, round=1) for i, ((z0, y0), (z1, y1)) in enumerate(zip(F, F[1:]))], mirror="x")
    top = [rbox("lid", [0, 1.805, (back + .27) / 2], [.64, .03, .27 - back], BK2, .006)]
    # screen, on the slope (z .22,y 1.04) - (.10, 1.52)
    ang = math.degrees(math.atan2(-.12, .48))
    def onscreen(n, kids, lift=0): return grp(n, kids, at=[0, 1.28, .16 - .025 + lift], rotate=r4([ang, 0, 0]))
    bezel = onscreen("bezel", [rbox("b", [0, 0, .004], [.60, .47, .024], BK2, .006), box("win", [0, .005, .02], [.50, .37, .02], BK2, mode="sub")])
    scr = onscreen("screen", [box("sky", [0, .005, .009], [.505, .375, .012], "#3d63b8"),
                              box("ground", [0, -.11, .0165], [.50, .13, .004], "#4fae45"), box("line", [0, -.095, .019], [.50, .008, .004], "#e8f0d8"),
                              ball("ufo", [0, .085, .0155], [.19, .06, .012], "#cfd6e4"), ball("dome", [0, .11, .016], [.08, .06, .012], "#7fe0ee"),
                              box("beam", [0, .012, .0155], [.035, .09, .004], "#f4ee9a"),
                              grp("stars", [box("s", [0, 0, .0155], [.014, .014, .004], "#ffffff")], at=[0, .14, 0], repeat=lin(4, 1, 1, .12, 0, 0)),
                              box("hero", [-.11, -.08, .02], [.035, .055, .004], "#e8553a"), box("foe", [.12, -.085, .02], [.045, .04, .004], "#8a3fb0")])
    marquee = [rbox("m", [0, 1.685, .285], [.57, .16, .02], "#3553a8", .004),
               *[rbox(f"art{i}", [x, 1.685 + dy, .296], [w, h, .008], c, .002) for i, (x, dy, w, h, c) in enumerate((
                   (-.225, -.01, .07, .10, "#e8a13a"), (-.135, .02, .08, .07, "#d9443a"), (-.04, -.015, .075, .09, "#6fc3e0"), (.07, .01, .11, .06, "#f2d94e"), (.18, -.02, .07, .09, "#8ad05a"), (.245, .025, .035, .06, "#e06aa0")))]]
    frame = [rbox("mt", [0, 1.775, .29], [.60, .028, .035], BK2, .006), rbox("mb", [0, 1.595, .30], [.60, .028, .035], BK2, .006)]
    # control panel: the slope (z .43,y .95) - (.22,1.04)
    cang = math.degrees(math.atan2(.09, .21))
    def onpanel(n, kids): return grp(n, kids, at=[0, .995, .315], rotate=r4([cang, 0, 0]))
    deck = onpanel("deck", [rbox("plate", [0, .002, .0], [.60, .014, .20], PAN, .004)])
    front = [rbox("lip", [0, .91, .418], [.60, .075, .022], DG, .006)]
    stick = lambda n, x, c: grp(n, [cyl("base", [x, .012, .01], .034, .012, BK2), rod("stick", [x, .01, .01], [x, .08, .01], .009, ST), ball("knob", [x, .09, .01], [.042, .042, .042], c)])
    btn = [cyl(f"b{i}", [x, .016, z], .019, .022, c, round=.4) for i, (x, z, c) in enumerate(((-.065, .02, "#e8c33a"), (-.015, -.01, "#d9352c"), (.035, -.02, "#3d8ee0"), (.19, .03, "#d9352c"), (.23, -.005, "#3fae52"), (.255, -.05, "#e8c33a")))]
    ctrl = onpanel("controls", [stick("p1", -.19, "#d9352c"), stick("p2", .11, "#2f6fd0"), *btn])
    coin = [rbox("door", [0, .46, .285], [.22, .30, .018], DG, .006), box("groove", [0, .46, .295], [.19, .27, .006], BK2, mode="sub"),
            rbox("slot_plate", [-.02, .54, .288], [.09, .055, .02], BK2, .004), box("slot_light", [-.02, .54, .30], [.055, .03, .006], "#e8433a"), box("slot", [-.02, .54, .303], [.008, .024, .01], BK2),
            cyl("lock", [.055, .42, .29], .017, .016, ST, axis="z", round=.3), rbox("return", [-.02, .37, .292], [.075, .045, .018], BK2, .006)]
    kick = [rbox("kick", [0, .05, .285], [.60, .09, .02], BK2, .004)]
    t = tags("arcade_machine", ["arcade cabinet", "arcade game", "video game machine"], {"Wood": "plywood", "Plastic": "plastic", "Steel": "steel", "Lamp": "lamp"}, setting=("shop", "party"), hollow=["Wood"])
    rear = [rbox("hatch_gap", [0, .46, back], [.53, .59, .008], "#0c0d10", .002), rbox("hatch", [0, .46, back - .005], [.50, .56, .012], DG, .004),
            cyl("latch", [0, .66, back - .012], .016, .008, ST, axis="z", round=.3),
            grp("vents", [rbox("slot", [0, 1.45, back - .001], [.36, .02, .012], DG, .004)], repeat=lin(1, 5, 1, 0, .05, 0))]
    write(TECH / "arcade_machine", "Upright arcade cabinet: black side boards with red edge moulding, lit marquee, tilted screen with a game picture, control deck with two joysticks and buttons, coin door.",
          t, [L("Wood", [sides, body, *top, *kick, grp("rear", rear)], .6), L("Plastic", [trim, bezel, *frame, deck, *front, ctrl], .4), L("Steel", coin, .4, .6), L("Lamp", [scr, *marquee], .5)])


# ------------------------------------------------------------------ binoculars
def binoculars():
    BK, BK2, BK3, LENS = "#41444b", "#2c2e33", "#565a62", "#4a80b0"
    X, Y = 5.7, 3.9
    def along(n, x, y, z, prof, c, **k): return lathe(n, [x, y, z], prof, c, rotate=[90, 0, 0], **k)
    body = grp("barrels", [along("objective", X, Y, 3.6, [[3.0, -4.4], [3.25, -2.0], [3.75, .2], [3.9, 1.0], [3.9, 4.8]], BK),
                           along("bore", X, Y, 3.6, [[1.8, -.5], [3.05, 1.6], [3.3, 5.6]], BK2, mode="sub"),
                           torus("grip_ring", [X, Y, 4.6], 3.85, .28, BK3, axis="z"), torus("neck_ring", [X, Y, .3], 3.3, .3, BK3, axis="z"),
                           rbox("prism", [X - .5, Y + .1, -2.2], [5.6, 5.8, 5.2], BK, 2.2),
                           along("ocular", X - 1.7, Y + .4, -6.2, [[2.55, -2.2], [2.5, -.8], [2.0, -.3], [2.0, 2.4]], BK),
                           along("cup", X - 1.7, Y + .4, -8.7, [[2.2, -.9], [2.6, -.3], [2.55, .9]], BK2),
                           along("eye_hole", X - 1.7, Y + .4, -9.4, [[1.7, -.8], [1.5, .9]], "#10131a", mode="sub"),
                           torus("diopter", [X - 1.7, Y + .4, -6.0], 2.4, .3, BK3, axis="z"),
                           rbox("lug", [X + 2.5, Y + .3, -2.4], [1.1, 1.4, 1.6], BK3, .4)], mirror="x")
    bridge = [rbox("plate_front", [0, Y + 1.9, -.4], [7.4, 1.0, 2.2], BK3, .45), rbox("plate_back", [0, Y + 2.1, -4.6], [6.2, 1.0, 1.8], BK3, .45),
              rod("hinge", [0, Y + 2.1, -5.8], [0, Y + 2.1, 1.0], 1.05, BK),
              grp("focus", [cyl("wheel", [0, 0, 0], 1.65, 2.2, BK2, axis="z", round=.3), grp("ridge", [box("r", [0, 1.65, 0], [.3, .35, 2.0], BK3)], repeat=rad(16, 0, "z"))], at=[0, Y + 2.3, -2.6]),
              cyl("cap", [0, Y + 2.1, 1.2], .75, .6, BK3, axis="z", round=.5)]
    lens = grp("lenses", [ball("glass", [X, Y, 5.4], [6.0, 6.0, 1.6], LENS), ball("eye_glass", [X - 1.7, Y + .4, -8.7], [3.4, 3.4, .8], LENS)], mirror="x")
    strap = [spl("strap", [[8.6, 4.2, -2.4], [11.4, 3.2, -3.6], [12.4, 1.2, -1.0], [11.8, .6, 3.0], [10.0, .7, 4.8], [9.8, 1.8, 3.6]], BK2, .55)]
    strap.append(rod("strap_end", [9.8, 1.8, 3.6], [8.3, 3.0, 2.8], .55, BK2, round=1))
    t = tags("binoculars", ["binocular", "field glasses", "spyglasses"], {"Plastic": "plastic", "Glass": "clear_glass", "Leather": "leather"}, mount="surface", setting=("camp", "battlefield"), hollow=["Plastic"])
    write(TECH / "binoculars", "Black binoculars lying level: wide objective barrels with blue lenses, rounded prism housings, eyecups, hinge bridge with a ridged focus wheel and a wrist strap.",
          t, [L("Plastic", [grp("cm", [body] + bridge, size=.0093)], .5), L("Glass", [grp("cm", [lens], size=.0093)], .08, .3), L("Leather", [grp("cm", strap, size=.0093)], .7)])


# ------------------------------------------------------------------ compass
def compass():
    BR, BR2, BR3, CREAM, INK, TAN, RED, WH = "#c99a45", "#e0b862", "#9c752f", "#fbeec6", "#3b3128", "#a88a52", "#d0261f", "#ffffff"
    R, cy = 32, 32
    case = [cyl("case", [0, cy, -1], R, 14, BR, axis="z", round=.6),
            cyl("well", [0, cy, 9], R - 4.5, 14, CREAM, axis="z", round=0, mode="sub"),
            torus("bezel", [0, cy, 5.6], R - 2.6, 2.4, BR2, axis="z"),
            cyl("stem", [0, cy + R + 2, -1], 4, 6, BR, round=.3), ball("knob", [0, cy + R + 6, -1], [9, 8, 9], BR2),
            torus("bow", [0, cy + R + 16, -1], 9, 2.1, BR2, axis="z"),
            rod("hinge", [-R - .5, cy - 9, -1], [-R - .5, cy + 9, -1], 2.6, BR3)]
    dial = [cyl("dial", [0, cy, 1.6], R - 4.2, 1.4, CREAM, axis="z", round=0),
            torus("ring_ink", [0, cy, 2.2], R - 7, .35, TAN, axis="z"), torus("ring_ink2", [0, cy, 2.2], R - 12, .35, TAN, axis="z"),
            grp("ticks", [box("t", [0, R - 9.5, 0], [.8, 4, .5], INK)], at=[0, cy, 2.3], repeat=rad(24, 0, "z")),
            grp("cardinal", [box("c", [0, R - 10.5, 0], [2.2, 6, .6], INK)], at=[0, cy, 2.3], repeat=rad(4, 0, "z")),
            S("polygon", "rose_big", [0, cy, 2.35], [34, .5, 34], TAN, points=4, star=.78, axis="z"),
            S("polygon", "rose_small", [0, cy, 2.5], [26, .5, 26], BR3, points=4, star=.75, rotate=[0, 0, 45]) if False else
            grp("rose_small", [S("polygon", "r", [0, 0, 0], [26, .5, 26], BR3, points=4, star=.75, axis="z")], at=[0, cy, 2.5], rotate=[0, 0, 45])]
    def point(n, c, turn):
        return grp(n, [box("bar", [0, 11.5, 0], [7.2, 23, 2], c), box("side", [6.74, 12.27, 0], [10, 40, 6], c, rotate=[0, 0, 8.9], mode="sub", mirror="x"),
                       box("half", [0, 14, 0], [20, 28, 8], c, mode="intersect")], rotate=[0, 0, turn])
    needle = [grp("needle", [point("north", RED, 0), point("south", WH, 180)], at=[0, cy, 4.4], rotate=[0, 0, -28])]
    needle += [cyl("pin", [0, cy, 4.8], 3.2, 2.6, "#c9cdd2", axis="z", round=.5), cyl("post", [0, cy, 3.2], 1.6, 3, BR3, axis="z")]
    lid_g = grp("lid", [cyl("shell", [R, 0, 3.5], R - .5, 7, BR, axis="z", round=.55),
                        cyl("inside", [R, 0, -2.5], R - 4.5, 9, BR2, axis="z", round=.1, mode="sub"),
                        torus("lip", [R, 0, .8], R - 2.8, 1.5, BR2, axis="z"),
                        rbox("thumb", [2 * R - .5, 0, 2], [4, 9, 3], BR3, 1)], at=[-R - .5, cy, 2], rotate=[0, -125, 0])
    g = lambda s: [grp("mm", s, size=.001)]
    t = tags("compass", ["pocket compass", "magnetic compass", "navigation compass"], {"Brass": "brass", "Paper": "paper", "Brass_lid": "brass", "Steel_needle": "steel"}, mount="held", setting=("camp", "ship"), hollow=["Brass"],
             parts={"lid": part(["Brass_lid"], "hinge", [-(R + .5) / 1000, cy / 1000, .002], [0, 1, 0]), "needle": part(["Steel_needle"], "spin", [0, cy / 1000, .0044], [0, 0, 1])})
    write(TECH / "compass", "Brass pocket compass standing on its rim with the lid swung open: cream dial with tick marks and a star rose, red and white needle, bow ring on top. No letters.",
          t, [L("Brass", g(case), .28, .9), L("Paper", g(dial), .8), L("Brass_lid", g([lid_g]), .28, .9), L("Steel_needle", g(needle), .3, .3)])


# ------------------------------------------------------------------ computer
def computer():
    AL, AL2, BK, KEY, WH, DG = "#cbd0d5", "#aeb3b9", "#111214", "#f2f3f4", "#eef0f2", "#8d9298"
    W, yb, H, z = .57, .125, .42, -.03
    body = [rrect_z("case", [0, yb + H / 2, z], W, H, .030, .016, AL),
            rbox("back_bulge", [0, yb + H / 2 + .02, z - .018], [W * .7, H * .6, .034], AL, .016),
            grp("neck", [box("plate", [0, .095, 0], [.20, .18, .016], AL, round=.25), cyl("curve", [.242, .11, 0], .18, .1, AL, axis="z", mode="sub", mirror="x")], at=[0, 0, z - .055], rotate=[9, 0, 0]),
            rbox("hinge", [0, .175, z - .03], [.12, .05, .04], AL2, .012),
            rbox("foot", [0, .006, z - .01], [.20, .012, .19], AL, .005)]
    front = z + .015
    top = yb + H
    bh = H - .085
    bezel = [rrect_z("glass_black", [0, top - bh / 2 - .002, front], W - .004, bh, .006, .012, BK)]
    sh, sw, sy = bh - .05, W - .052, top - bh / 2 - .002
    def hill(n, x, y, r, c, zz):
        return grp(n, [cyl("c", [x, y, zz], r, .003, c, axis="z", round=0), box("clip", [0, sy, zz], [sw, sh, .02], c, mode="intersect")])
    screen = [box("sky", [0, sy, front + .003], [sw, sh, .002], "#cdeeff"), box("haze", [0, sy - .04, front + .0035], [sw, .10, .002], "#f6fdf6"),
              hill("far_l", -.14, sy - .42, .37, "#bfe6a4", front + .004), hill("far_r", .17, sy - .40, .345, "#acd98e", front + .0045),
              hill("near_l", -.19, sy - .52, .43, "#85c860", front + .005), hill("near_r", .15, sy - .57, .46, "#6db24c", front + .0055)]
    logo = [ball("dot", [0, yb + .042, z + .0145], [.022, .022, .006], DG)]
    kz = .053 + .058
    kb = [rbox("plate", [-.045, .006, kz], [.37, .012, .116], AL, .005)]
    keys = []
    for i, n in enumerate((14, 13, 12, 12)):
        zz = kz - .040 + i * .0205 - .0
        pitch = .351 / (n + (i > 0) * 0)
        keys.append(grp(f"row{i}", [rbox("k", [0, 0, 0], [pitch - .0035, .006, .0165], KEY, .002)], at=[-.045, .0138, zz], repeat=lin(n, 1, 1, pitch, 0, 0)))
    keys += [rbox("space", [-.06, .0138, kz + .0425], [.13, .006, .0165], KEY, .002),
             grp("mods", [rbox("k", [.107, 0, 0], [.026, .006, .0165], KEY, .002), rbox("k2", [.138, 0, 0], [.026, .006, .0165], KEY, .002)], at=[-.045, .0138, kz + .0425], mirror="x")]
    mouse = [grp("mouse", [ball("shell", [0, .0, 0], [.062, .058, .112], WH), box("flat", [0, .03, 0], [.1, .06, .2], WH, mode="intersect"),
                           box("line", [0, .025, -.04], [.0015, .03, .05], DG, mode="seam", blend=.001)], at=[.168, 0, kz + .002])]
    t = tags("computer", ["desktop computer", "pc", "all in one computer"], {"Aluminium": "aluminium", "Glass": "clear_glass", "Lamp": "lamp", "Plastic": "plastic", "Plastic_keyboard": "plastic", "Plastic_mouse": "plastic"},
             mount="surface", setting=("office", "home", "school"), hollow=["Aluminium"],
             parts={"keyboard": part(["Plastic_keyboard"], "loose"), "mouse": part(["Plastic_mouse"], "loose")})
    write(TECH / "computer", "All in one desktop computer: thin silver case with a black framed screen showing green hills under a pale sky, silver chin, curved stand, white keyboard and mouse. No logo.",
          t, [L("Aluminium", body, .35, .7), L("Glass", bezel, .1), L("Lamp", screen, .4), L("Plastic", logo, .5), L("Plastic_keyboard", kb + keys, .45), L("Plastic_mouse", mouse, .3)])


def rrect_z(n, at, w, h, d, rc, c, **k):
    """Upright plate facing +Z: width w, height h, thickness d, corner radius rc."""
    return grp(n, [box("x", [0, 0, 0], r4([w, h - 2 * rc, d]), c), box("y", [0, 0, 0], r4([w - 2 * rc, h, d]), c),
                   grp("corners", [cyl("corner", r4([w / 2 - rc, h / 2 - rc, 0]), rc, d, c, axis="z")], mirror="x"),
                   grp("corners_low", [cyl("corner", r4([w / 2 - rc, -(h / 2 - rc), 0]), rc, d, c, axis="z")], mirror="x")], at=r4(at), **k)


# ------------------------------------------------------------------ computer mouse
def computer_mouse():
    BK, BK2, SIDE, GY, RB = "#585c65", "#17181b", "#2a2c30", "#6a6e76", "#222327"
    shell = [grp("body", [ball("main", [0, .2, .2], [6.3, 7.2, 11.6], BK),
                          ball("hump", [0, .2, 1.6], [6.7, 8.0, 7.8], BK, blend=1.6),
                          ball("nose", [0, .2, -3.4], [5.5, 5.0, 4.8], BK, blend=1.5),
                          ball("waist", [4.6, 2.0, -.5], [3.0, 3.6, 6.5], BK, mode="sub", blend=1.2, mirror="x"),
                          box("floor", [0, 5.2, 0], [20, 10, 24], BK2, mode="intersect", round=.04),
                          box("split", [0, 3.5, -3.6], [.16, 3.5, 5.4], BK2, mode="seam", blend=.2),
                          grp("across", [cyl("arc", [0, 0, -6.6], 7.0, 10, BK2, round=0)], mode="seam", blend=.2),
                          box("waistline", [0, 0, 0], [14, 2.4, 22], BK2, mode="seam", blend=.18),
                          box("slot", [0, 3.5, -2.9], [.95, 2.6, 2.5], BK2, mode="sub", round=.4)])]
    wheel = [grp("wheel", [cyl("tyre", [0, 0, 0], 1.05, .72, GY, axis="x", round=.45),
                           grp("grip", [box("g", [0, 1.05, 0], [.8, .16, .14], BK2)], repeat=rad(16, 0, "x"), mode="sub")], at=[0, 2.85, -2.9]),
             cyl("axle", [0, 2.6, -2.9], .25, 1.2, BK2, axis="x")]
    side = [ball("button_a", [-2.58, 2.0, -1.2], [.7, .8, 2.0], GY, rotate=[0, -5, 0]), ball("button_b", [-2.72, 2.0, .9], [.7, .8, 1.9], GY)]
    cable = [spl("cable", [[0, 1.5, -5.4], [0, 1.1, -6.6], [-.4, .4, -7.4], [-1.4, .4, -8.0]], BK2, .32)]
    g = lambda s: [grp("cm", s, size=.01)]
    t = tags("computer_mouse", ["mouse", "pc mouse", "wired mouse"], {"Plastic": "plastic", "Rubber_wheel": "rubber", "Rubber": "rubber"}, mount="surface", setting=("office", "home"), hollow=["Plastic"],
             parts={"wheel": part(["Rubber_wheel"], "spin", [0, .0285, -.029], [1, 0, 0])})
    write(TECH / "computer_mouse", "Black wired computer mouse: smooth waisted shell with split buttons, ridged scroll wheel, two thumb buttons and a short cable.",
          t, [L("Plastic", g(shell + side), .4), L("Rubber_wheel", g(wheel), .8), L("Rubber", g(cable), .7)])


# ------------------------------------------------------------------ game controller
def game_controller():
    GY, GY2, DK, BK, ST = "#636976", "#4a4f59", "#24262b", "#17181b", "#8b9098"
    body = [grp("shell", [rbox("middle", [0, 2.1, -1.4], [10.4, 3.2, 5.8], GY, 1.5),
                          grp("horns", [ball("shoulder", [4.7, 2.0, -1.3], [6.4, 3.8, 6.4], GY, blend=1.0),
                                        spl("grip", [[4.9, 2.0, -.8, 2.25], [6.0, 1.9, 1.6, 2.05], [6.7, 1.7, 3.6, 1.75], [6.7, 1.65, 4.9, 1.4]], GY, blend=1.0)], mirror="x"),
                          box("deck", [0, -1.2, 0], [30, 9.6, 24], GY, mode="intersect", round=.12),
                          box("notch", [0, 4.6, -4.6], [6.0, 3, 2.2], GY2, mode="sub", round=.5)])]
    bumpers = [grp("bumpers", [rbox("lb", [4.7, 2.5, -4.1], [4.0, 1.5, 1.5], DK, .65, rotate=[0, -10, 0]), rbox("trigger", [4.7, 1.3, -4.2], [3.0, 1.7, 1.4], BK, .6, rotate=[0, -10, 0])], mirror="x")]
    def stick(n, x, z):
        return grp(n, [torus("collar", [0, 3.55, 0], 1.45, .28, BK), cyl("stalk", [0, 3.9, 0], .65, 1.1, BK),
                       cyl("cap", [0, 4.6, 0], 1.15, .65, DK, round=.55), torus("cap_rim", [0, 4.88, 0], .92, .22, GY2)], at=[x, 0, z])
    pad = [cyl("dish", [-2.4, 3.55, 1.2], 1.75, .2, GY2, round=.3), box("cross_x", [-2.4, 3.8, 1.2], [2.8, .55, .9], BK, round=.3), box("cross_z", [-2.4, 3.8, 1.2], [.9, .55, 2.8], BK, round=.3)]
    mid = [rbox("select", [-1.2, 3.72, -2.0], [.85, .35, .7], BK, .15), rbox("start", [1.2, 3.72, -2.0], [.85, .35, .7], BK, .15), cyl("home", [0, 3.72, -.4], .48, .35, ST, round=.4)]
    btn = [cyl("b_base", [4.9, 3.6, -1.4], 2.1, .2, GY2, round=.3)] + [cyl(f"b{i}", [4.9 + dx, 3.85, -1.4 + dz], .6, .6, c, round=.55)
           for i, (dx, dz, c) in enumerate(((0, -1.25, "#e3b32b"), (-1.25, 0, "#2f7fd8"), (1.25, 0, "#d33a2f"), (0, 1.25, "#37a447")))]
    sticks = [stick("stick_left", -5.0, -1.5), stick("stick_right", 2.4, 1.1)]
    g = lambda s: [grp("cm", s, size=.01)]
    t = tags("game_controller", ["gamepad", "controller", "joypad", "video game controller"], {"Plastic": "plastic", "Rubber": "rubber"}, mount="surface", setting=("home", "bedroom"), hollow=["Plastic"])
    write(TECH / "game_controller", "Grey wireless game controller lying face up: two grips, two thumb sticks, a cross pad, four coloured buttons, small middle buttons and shoulder buttons.",
          t, [L("Plastic", g(body + bumpers + pad + mid + btn), .45), L("Rubber", g(sticks), .8)])


# ------------------------------------------------------------------ keyboard
def keyboard():
    CASE, KEY, DK, LED = "#5a5e66", "#373a41", "#1b1c20", "#9aa0a8"
    U = 1.9
    X0 = -21.6
    ZR = [-5.0, -2.55, -.65, 1.25, 3.15, 5.05]
    def keys(n, x, row, count, w=1, d=1):
        """count keys of w units from column x (units from the left edge)."""
        cx = X0 + (x + w * count / 2) * U
        z = ZR[row] + (d - 1) * U / 2
        k = box("k", [0, 0, 0], [w * U - .28, .8, d * U - .28], KEY, round=.35, cone=.1)
        if count == 1: k["at"] = r4([cx, 2.25, z]); k["name"] = n; return k
        return grp(n, [k], at=r4([cx, 2.25, z]), repeat=lin(count, 1, 1, w * U, 0, 0))
    ks = [keys("esc", 0, 0, 1), keys("f1", 1.6, 0, 4), keys("f5", 6.0, 0, 4), keys("f9", 10.4, 0, 4)]
    ks += [keys("r1", 0, 1, 13), keys("backspace", 13, 1, 1, 2),
           keys("tab", 0, 2, 1, 1.5), keys("r2", 1.5, 2, 12), keys("slash", 13.5, 2, 1, 1.5),
           keys("caps", 0, 3, 1, 1.8), keys("r3", 1.8, 3, 11), keys("enter", 12.8, 3, 1, 2.2),
           keys("lshift", 0, 4, 1, 2.3), keys("r4", 2.3, 4, 10), keys("rshift", 12.3, 4, 1, 2.7),
           keys("mods_left", 0, 5, 3, 1.3), keys("space", 3.9, 5, 1, 6.0), keys("mods_right", 9.9, 5, 4, 1.275)]
    nav = 15.35
    ks += [keys("print", nav, 0, 3), keys("nav1", nav, 1, 3), keys("nav2", nav, 2, 3), keys("up", nav + 1, 4, 1), keys("arrows", nav, 5, 3)]
    num = 18.7
    ks += [keys("num1", num, 1, 4), keys("num2", num, 2, 3), keys("plus", num + 3, 2, 1, 1, 2), keys("num3", num, 3, 3),
           keys("num4", num, 4, 3), keys("num_enter", num + 3, 4, 1, 1, 2), keys("zero", num, 5, 1, 2), keys("dot", num + 2, 5, 1)]
    case = [rbox("case", [0, 1.15, 0], [44.6, 1.8, 14.2], CASE, .6), box("tray", [-6.9, 2.3, 1.25], [29.0, .7, 9.7], DK, mode="sub", round=.1)]
    leds = [grp("leds", [rbox("led", [0, 0, 0], [.9, .25, .45], LED, .1)], at=[18.3, 2.07, -5.0], repeat=lin(3, 1, 1, 1.7, 0, 0))]
    feet = [grp("feet", [rbox("flip", [19, .45, -6.0], [3, .9, 1.2], DK, .3)], mirror="x"), grp("pads", [rbox("pad", [19, .2, 5.8], [3, .4, 1.2], DK, .15)], mirror="x")]
    def tilted(s, n):
        return [grp("cm", [grp(n, s, at=[0, .55, 0], rotate=[3.5, 0, 0])], size=.01)]
    t = tags("keyboard", ["computer keyboard", "pc keyboard"], {"Plastic": "plastic", "Plastic_keys": "plastic", "Rubber": "rubber"}, mount="surface", setting=("office", "home", "school"), hollow=["Plastic"])
    write(TECH / "keyboard", "Full size black computer keyboard: function row, main block with wide keys, navigation and arrow keys, number pad, three lights, slightly tilted on fold-out feet. No letters.",
          t, [L("Plastic", tilted(case + leds, "case"), .5), L("Plastic_keys", tilted(ks, "keys"), .4), L("Rubber", tilted(feet, "feet"), .8)])


ALL = {f.__name__: f for f in (traffic_cone, trowel, watering_can, wheelbarrow, whiteboard, acoustic_guitar, bagpipes, drum, flute, french_horn,
                               harp, maracas, triangle, arcade_machine, binoculars, compass, computer, computer_mouse, game_controller, keyboard)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL: ALL[n]()
