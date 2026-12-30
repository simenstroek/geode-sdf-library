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
    a, b = R + r * .55, R + r
    return grp(n, [lathe("ring", [0, 0, 0], [[0, -r], [a, -r * .999], [b, -r * .5], [b, r * .5], [a, r * .999], [0, r]], c),
                   cyl("bore", [0, 0, 0], R - r, 4 * r, c, mode="sub", round=0)] if R - r < r * 1.2 else
               [lathe("ring", [0, 0, 0], [[0, -r], [a, -r * .999], [b, -r * .5], [b, r * .5], [a, r * .999], [0, r]], c),
                lathe("bore", [0, 0, 0], [[R - r * .55, -r * 1.01], [R - r, -r * .5], [R - r, r * .5], [R - r * .55, r * 1.01]], c, mode="sub")], at=r4(at), **k)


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
    body = [rbox("corner", [0, .016, 0], [.40, .032, .40], OR, .004),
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
    G, G2, DK = "#1f6e45", "#2b7d51", "#154a30"
    body = [lathe("drum", [0, 11.5, 0], [[9.6, -11.5], [10.2, -10.8], [10.0, -9.5], [10.0, 9], [10.2, 10.3], [9.7, 11.5]], G),
            lathe("dome", [0, 24, 0], [[9.8, -1.2], [9.3, .6], [7.4, 2.4], [4, 3.4], [0, 3.7]], G),
            lathe("inside", [0, 13.5, 0], [[8.8, -12], [9.2, -10], [9.2, 9], [8.6, 11], [6, 13]], DK, mode="sub"),
            cyl("mouth", [4.6, 27, 0], 4.6, 8, G2, mode="sub", round=.05),
            torus("band_low", [0, 3.2, 0], 10.0, .45, G2), torus("band_high", [0, 18.6, 0], 10.0, .45, G2), torus("shoulder", [0, 23, 0], 9.75, .5, G2)]
    spout = [rod("spout", [-8, 5.5, 0], [-21.5, 21.5, 0], 2.7, G, cone=.45, round=.05),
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
    G, G2, BK, RB = "#1f6b40", "#27784b", "#1b1c1e", "#252628"
    def tub(n, y, w, h, d, c, cone, **k):
        return box(n, [0, y, 0], [w, d, h], c, round=k.pop("round", .28), bevel=0, cone=cone, rotate=[-90, 0, 0], **k)
    def shell(n, w, d, h, c, k2=.3, **k):
        return grp(n, [box("o", [0, 0, 0], [w, d, h], c, cone=k2, rotate=[90, 0, 0], round=.3)], **k)
    tray = grp("tray", [shell("outer", .66, .92, .44, G),
                        grp("inner", [box("i", [0, .03, 0], [.615, .875, .44], G2, cone=.31, rotate=[90, 0, 0], round=.3)], mode="sub"),
                        box("top", [0, .44, 0], [1.4, .6, 1.4], G2, mode="sub"),
                        box("bottom", [0, -.42, 0], [1.4, .56, 1.4], G, mode="sub")], at=[0, .52, .02])
    lip = grp("rim", [grp("o", [box("o", [0, 0, 0], [.665, .925, .5], G2, cone=0, rotate=[90, 0, 0], round=.3)])], at=[0, 0, 0])
    frame = [grp("side", [spl("rail", [[.27, .70, -.78, .017], [.245, .57, -.52, .017], [.205, .375, -.22, .017], [.165, .31, .12, .017], [.125, .23, .40, .017], [.095, .2, .52, .017]], G, blend=0),
                          spl("bumper", [[.19, .33, .10, .016], [.21, .235, .46, .016], [.19, .21, .66, .016], [.11, .21, .76, .016], [0, .21, .78, .016]], G),
                          spl("leg", [[.215, .42, -.30, .016], [.235, .05, -.34, .016], [.235, .022, -.46, .016], [.235, .06, -.52, .016], [.22, .45, -.40, .016]], G),
                          rod("strut", [.12, .23, .40], [.21, .46, .30], .013, G),
                          rod("strut2", [.165, .31, .12], [.2, .42, .06], .013, G)], mirror="x"),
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
          t, [L("Steel", [tray] + frame, .4, .5), L("Rubber", grips, .8), L("Rubber_wheel", tyre, .85), L("Steel_wheel", rim, .45, .5)])


# ------------------------------------------------------------------ whiteboard
def whiteboard():
    AL, AL2, WH, BK, GY = "#c9ced2", "#a9afb4", "#eef1f2", "#222426", "#6d7277"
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


ALL = {f.__name__: f for f in (traffic_cone, trowel, watering_can, wheelbarrow, whiteboard)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL: ALL[n]()
