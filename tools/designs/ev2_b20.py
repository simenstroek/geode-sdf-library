"""EV2 b20: kitchen and household things, real size, in metres.
Usage: python tools/designs/ev2_b20.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

KIT = ROOT / "everyday/props/kitchen"
HOU = ROOT / "everyday/props/household"
r5 = lambda v: [round(float(q), 5) for q in v]


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r5(a), "to": r5(b), "radius": r, "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, **k):
    """pts: (x, y, z, radius)."""
    return {"name": n, "points": [r5(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def up(x, f):
    """The same shapes at f times the size."""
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
    """Small things drawn f times larger (splines are never thinner than 1 cm)."""
    return grp(n, up(shapes, f), size=round(1 / f, 6), **k)


def torus(n, at, major, minor, c, axis="y", **k):
    return {"preset": "torus", "name": n, "at": r5(at), "major": major, "minor": minor, "axis": axis, "color": c, **k}


def rbox(n, at, size, c, r=.004, **k):
    """Box with an edge radius r in metres."""
    return box(n, r5(at), r5(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def rrect(n, at, w, h, t, R, c, plane="xz", e=0, **k):
    """Rounded rectangle prism: w along x, h along the plane's other axis, thickness t; corner radius R, edge radius e."""
    R = min(R, w / 2, h / 2)
    if plane == "xy": k["rotate"] = [90, 0, 0]
    return box(n, r5(at), r5([w, t, h]), c, bevel=round(min(1, 2 * R / min(w, h)), 3), round=round(min(1, 2 * e / min(w, h, t)), 3) if e else 0, **k)


def tags(is_, aka, mats, mount="surface", setting=("home",), hollow=(), parts=None, sockets=None):
    lay = {n: ({"material": m} if isinstance(m, str) else dict(m)) for n, m in mats.items()}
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


def loose(*layers): return {"layers": list(layers), "joint": "loose"}
def hinge(pivot, axis, *layers, on=None): return {"layers": list(layers), "joint": "hinge", "pivot": pivot, "axis": axis, **({"on": on} if on else {})}


STEEL, STEEL_D, BLACK = "#c3c7cb", "#8f959b", "#222326"


# ------------------------------------------------------------------ table knife
def table_knife():
    T = .0085
    # handle: a turned teardrop along x, pressed flat between two rounded faces
    prof = [[0, 0], [.0075, .0015], [.0108, .006], [.0113, .012], [.0095, .024], [.0072, .045], [.0068, .065], [.0078, .09], [.0083, .104], [.0058, .112]]
    handle = grp("Handle", [lathe("turned", [-.0575, 0, 0], [[r, h - .056] for r, h in prof], STEEL, rotate=[0, 0, -90]),
                            rbox("faces", [-.055, 0, 0], [.14, T, .04], STEEL, .004, mode="intersect")], at=[0, T / 2, 0])
    seam = grp("Seam", [cyl("collar", [.001, T / 2, .0003], .0062, .0035, STEEL_D, axis="x", round=.4)])
    # blade: straight spine, round nose, a belly that swells towards the tip
    bt = .0036
    BL = "#d7dadd"
    blade = grp("Blade", [
        grp("outline", [box("strip", [.0655, 0, .002], [.063, bt, .02], BL),
                        cyl("belly", [.060, 0, -.0925], .1045, bt * 3, BL, mode="intersect")]),
        cyl("nose", [.0968, 0, -.0011], .0069, bt, BL),
        rbox("neck", [.019, 0, .0006], [.042, .0062, .0118], BL, .0029),
        cyl("heel", [.0372, 0, .0012], .0074, bt, BL)], at=[0, T / 2, 0])
    write(KIT / "table_knife", "Table knife lying flat: a teardrop handle pressed flat, a collar, and a thin blade with a round nose and a swelling belly.",
          tags("knife", ["table knife", "butter knife", "cutlery", "dinner knife"], {"Steel": "stainless_steel"}, mount="held", setting=["home", "kitchen"]),
          [L("Steel", [handle, seam, blade], .28, 1)])


# ------------------------------------------------------------------ teapot
def teapot():
    C, C2 = "#ece2cc", "#ddd0b6"
    body = [cyl("foot", [0, .006, 0], .047, .012, C2, round=.3),
            grp("belly", [ball("globe", [0, .066, 0], [.158, .13, .158], C),
                          box("trim", [0, .162, 0], [.2, .08, .2], C, mode="sub"), box("base", [0, -.035, 0], [.2, .08, .2], C, mode="sub")]),
            cyl("collar", [0, .1185, 0], .0475, .011, C, round=.35),
            cyl("well", [0, .12, 0], .040, .03, C2, mode="sub"),
            ball("inside", [0, .066, 0], [.142, .112, .142], C2, mode="sub")]
    spout = fine("Spout", [spl("tube", [(-.062, .046, 0, .023), (-.092, .058, 0, .0165), (-.103, .093, 0, .0115), (-.126, .120, 0, .0095)], C, blend=0),
                           cyl("lip_cut", [-.125, .139, 0], .03, .03, C2, mode="sub"),
                           rod("mouth", [-.118, .112, 0], [-.134, .130, 0], .0055, "#b9aa8c", mode="sub", round=0)], 4)
    handle = fine("Handle", [spl("grip", [(.058, .097, 0, .0115), (.098, .112, 0, .0105), (.123, .091, 0, .0105), (.116, .055, 0, .0105), (.092, .038, 0, .0105), (.058, .036, 0, .0115)], C)], 4)
    lid = [lathe("dome", [0, .1335, 0], [[.043, -.0095], [.045, -.006], [.041, -.002], [.030, .006], [.016, .0105], [0, .012]], C),
           cyl("flange", [0, .119, 0], .037, .012, C2),
           cyl("stem", [0, .149, 0], .0065, .012, C),
           ball("knob", [0, .1615, 0], [.026, .023, .026], C)]
    write(KIT / "teapot", "Round cream stoneware teapot on a foot ring: curved tapering spout, C handle, lift-off lid with a ball knob; hollow inside.",
          tags("teapot", ["tea pot", "pot of tea", "china teapot"], {"Ceramic": {"material": "porcelain", "finish": ["glazed"]}, "Ceramic_lid": {"material": "porcelain", "finish": ["glazed"]}},
               setting=["home", "kitchen"], parts={"lid": loose("Ceramic_lid")}, sockets={"tea": {"for": "water", "at": [0, .098, 0], "size": .11}}),
          [L("Ceramic", [*body, spout, handle], .18), L("Ceramic_lid", lid, .18)])


# ------------------------------------------------------------------ waffle iron
def waffle_iron():
    SI, SD, BK, BK2, IR = "#c9ccce", "#a5a9ad", "#26272a", "#37393d", "#4a4c50"
    W, D = .25, .23
    base = [rrect("tray", [0, .037, -.01], W, D, .046, .035, SI, e=.012),
            rrect("cavity", [0, .062, -.01], .21, .19, .016, .025, SD, mode="sub")]
    base_p = [rrect("band", [0, .064, -.01], W + .004, D + .004, .012, .036, BK, e=.004),
              rrect("cavity", [0, .064, -.01], .21, .19, .05, .025, BK2, mode="sub"),
              cyl("foot", [.09, .0095, .065], .016, .019, BK, round=.3), cyl("foot_b", [.09, .0095, -.082], .016, .019, BK, round=.3),
              cyl("foot2", [-.09, .0095, .065], .016, .019, BK, round=.3), cyl("foot2_b", [-.09, .0095, -.082], .016, .019, BK, round=.3),
              grp("panel", [rbox("face", [0, .040, .110], [.15, .052, .034], BK, .007),
                            box("slope", [0, .075, .133], [.2, .03, .04], BK, mode="sub", rotate=[40, 0, 0])]),
              cyl("knob", [-.022, .038, .129], .013, .016, BK2, axis="z", round=.25), box("mark", [-.022, .045, .1375], [.0035, .010, .002], SI),
              cyl("lamp_ring", [.028, .038, .128], .009, .006, SD, axis="z", round=.2), ball("lamp", [.028, .038, .1315], [.01, .01, .006], "#7a8086"),
              rbox("hinge_base", [0, .048, -.135], [.14, .05, .032], BK, .008)]
    grid = lambda y, n: [box("cuts_x", [0, y, 0], [.0085, .008, .2], "#34363a", mode="sub", repeat=lin(5, 1, 1, .040)),
                         box("cuts_z", [0, y, 0], [.22, .008, .0085], "#34363a", mode="sub", repeat=lin(1, 1, 4, 0, 0, .046))]
    plate = [grp("plate", [rrect("slab", [0, .060, 0], .212, .192, .012, .025, IR), *grid(.066, "b")], at=[0, 0, -.01])]
    plate_l = [grp("plate", [rrect("slab", [0, .072, 0], .212, .192, .012, .025, IR), *grid(.066, "t")], at=[0, 0, -.01])]
    lid = [rrect("shell", [0, .0955, -.01], W, D, .043, .035, SI, e=.018),
           rrect("cavity", [0, .074, -.01], .21, .19, .016, .025, SD, mode="sub"),
           rrect("top", [0, .1165, -.012], .19, .165, .007, .03, "#d5d8da", e=.003)]
    lid_p = [rrect("band", [0, .076, -.01], W + .004, D + .004, .011, .036, BK, e=.004),
             rrect("cavity", [0, .076, -.01], .21, .19, .05, .025, BK2, mode="sub"),
             grp("grip", [rrect("loop", [0, .092, .122], .15, .085, .02, .02, BK, e=.006),
                          rrect("hole", [0, .092, .131], .108, .038, .05, .014, BK2, mode="sub"),
                          box("back", [0, .092, .05], [.3, .1, .09], BK, mode="sub")]),
             rbox("arm", [0, .090, .102], [.13, .022, .02], BK, .006),
             rbox("hinge", [0, .094, -.134], [.12, .034, .034], BK, .009)]
    piv = [0, .072, -.135]
    write(KIT / "waffle_iron", "Square waffle iron, closed: steel base and lid with black bands, loop handle, control panel with dial and lamp, hinge block behind; gridded iron plates inside.",
          tags("waffle_iron", ["waffle maker", "waffle machine"], {"Steel": "stainless_steel", "Plastic": "bakelite", "Iron": "cast_iron", "Steel_lid": "stainless_steel", "Plastic_lid": "bakelite", "Iron_lid": "cast_iron"},
               setting=["home", "kitchen"], hollow=["Steel", "Steel_lid"], parts={"lid": hinge(piv, [1, 0, 0], "Steel_lid", "Plastic_lid", "Iron_lid")}),
          [L("Steel", base, .3, 1), L("Plastic", base_p, .45), L("Iron", plate, .5, .7), L("Steel_lid", lid, .3, 1), L("Plastic_lid", lid_p, .45), L("Iron_lid", plate_l, .5, .7)])


# ------------------------------------------------------------------ water bottle
def water_bottle():
    SI = "#bfc3c6"
    body = [lathe("can", [0, .097, 0], [[.040, -.097], [.0445, -.092], [.0455, -.080], [.0455, .052], [.043, .067], [.036, .079], [.029, .086], [.0265, .097]], SI),
            torus("crimp", [0, .024, 0], .0465, .0016, "#8d9298", mode="sub"),
            cyl("neck", [0, .200, 0], .0262, .024, SI), torus("bead", [0, .1975, 0], .0285, .0032, "#d3d6d9"),
            cyl("bore", [0, .20, 0], .021, .05, "#6f747a", mode="sub")]
    cap = [cyl("cap", [0, .222, 0], .0315, .03, BLACK, round=.18), torus("groove", [0, .231, 0], .0325, .0013, "#111214", mode="sub"),
           cyl("top", [0, .2375, 0], .027, .004, "#2e3034", round=.4),
           cyl("boss", [.031, .221, 0], .0065, .007, BLACK, axis="x", round=.3), cyl("boss2", [-.031, .221, 0], .0065, .007, BLACK, axis="x", round=.3)]
    loop = [fine("loop", [spl("wire", [(-.033, .221, 0, .0028), (-.040, .241, 0, .0028), (-.026, .262, 0, .0028), (0, .269, 0, .0028), (.026, .262, 0, .0028), (.040, .241, 0, .0028), (.033, .221, 0, .0028)], STEEL)], 5),
            cyl("pin", [.0355, .221, 0], .0042, .004, STEEL_D, axis="x", round=.4), cyl("pin2", [-.0355, .221, 0], .0042, .004, STEEL_D, axis="x", round=.4)]
    write(KIT / "water_bottle", "Brushed steel drinking bottle with a rounded shoulder and necked top, black screw cap and a swinging wire loop.",
          tags("water_bottle", ["bottle", "drinking bottle", "flask", "canteen"], {"Steel": "stainless_steel", "Plastic_cap": "plastic", "Steel_loop": "stainless_steel"},
               setting=["home", "camp", "school"], hollow=["Steel"], mount="surface",
               parts={"cap": loose("Plastic_cap"), "loop": hinge([0, .221, 0], [1, 0, 0], "Steel_loop", on="cap")}, sockets={"water": {"for": "water", "at": [0, .17, 0], "size": .07}}),
          [L("Steel", body, .34, 1), L("Plastic_cap", cap, .45), L("Steel_loop", loop, .3, 1)])


# ------------------------------------------------------------------ water cooler
def water_cooler():
    WH, WH2, GR, BLUE, RED = "#e9ebec", "#d6d9dc", "#9aa0a6", "#6fa8dc", "#c9363c"
    W = .31
    cab = [rbox("cabinet", [0, .49, 0], [W, .94, .31], WH, .022),
           rbox("alcove", [0, .70, .16], [.235, .30, .17], WH2, .018, mode="sub"),
           box("door_line", [0, .29, .156], [.262, .47, .006], GR, mode="sub"),
           rbox("door", [0, .29, .150], [.254, .462, .008], WH, .004),
           box("panel_line", [0, .895, .156], [.262, .004, .005], GR, mode="sub"),
           box("side_line", [.156, .875, 0], [.005, .004, .34], GR, mode="sub", mirror="x"),
           rbox("plinth", [0, .022, 0], [.29, .044, .29], WH2, .008),
           cyl("collar", [0, .970, 0], .10, .026, WH2, round=.35),
           cyl("seat", [0, .99, 0], .052, .04, GR, mode="sub"),
           rbox("badge", [0, .915, .155], [.055, .016, .006], GR, .002),
           box("vent", [0, .40, -.155], [.20, .012, .012], GR, mode="sub", repeat=lin(1, 8, 1, 0, .032)),
           cyl("socket", [.08, .13, -.156], .014, .012, GR, axis="z")]
    tap = lambda x, cap, n: [rbox(f"tap_body{n}", [x, .775, .100], [.034, .045, .075], WH, .010), cyl(f"tap_top{n}", [x, .805, .122], .015, .022, cap, round=.4),
                             cyl(f"tap_nose{n}", [x, .750, .128], .009, .03, WH2, round=.3), rbox(f"tap_paddle{n}", [x, .760, .143], [.026, .016, .016], cap, .005)]
    taps = [grp("tap_a", tap(0, RED, "a"), at=[-.048, -.2905, -.04], size=1.0), grp("tap_b", tap(0, RED, "b"), at=[.048, -.2905, -.04])]
    taps = [grp(f"big{n}", up(tap(0, RED, n), 1.3), at=[x, .775 - .775 * 1.3, .100 - .100 * 1.3 + .004], size=1.0) for n, x in (("a", -.05), ("b", .05))]
    tray = [rbox("tray", [0, .565, .118], [.226, .044, .085], BLUE, .012),
            rbox("hollow", [0, .592, .122], [.205, .02, .064], "#5a8fc0", .006, mode="sub"),
            box("grille", [0, .584, .122], [.008, .01, .064], "#8fc0ec", repeat=lin(9, 1, 1, .022))]
    B, BD = "#a9d2ee", "#8cbfe4"
    jug = [lathe("bottle", [0, 1.155, 0], [[.035, -.205], [.038, -.175], [.070, -.155], [.122, -.128], [.135, -.105], [.135, .150], [.128, .175], [.108, .188], [.06, .192]], B),
           torus("rib1", [0, 1.12, 0], .1385, .008, BD), torus("rib2", [0, 1.22, 0], .1385, .008, BD), torus("rib3", [0, 1.285, 0], .136, .006, BD),
           torus("waist", [0, 1.07, 0], .1385, .006, BD, mode="sub"),
           torus("neck_ring", [0, .985, 0], .036, .006, BD),
           lathe("inside", [0, 1.155, 0], [[.028, -.20], [.064, -.153], [.129, -.104], [.129, .148], [.11, .178], [.05, .186]], B, mode="sub")]
    write(KIT / "water_cooler", "Floor water dispenser: white cabinet with a tap alcove, two red taps, blue drip tray, door line and back vents, and a ribbed blue bottle upside down on top.",
          tags("water_cooler", ["water dispenser", "cooler", "office water"], {"Plastic": "plastic", "Plastic_taps": "plastic", "Plastic_tray": "plastic", "Plastic_jug": "plastic"},
               mount="ground", setting=["office", "school"], hollow=["Plastic", "Plastic_jug"], parts={"jug": loose("Plastic_jug")},
               sockets={"water": {"for": "water", "at": [0, 1.25, 0], "size": .24}}),
          [L("Plastic", cab, .38), L("Plastic_taps", taps, .35), L("Plastic_tray", tray, .35), {**L("Plastic_jug", jug, .08), "transparency": .55, "ior": 1.3}])


# ------------------------------------------------------------------ whisk
def whisk():
    tilt = 7.9
    r = .0029
    loop = [(0, 0, .004, r), (.028, 0, .014, r), (.072, 0, .037, r), (.115, 0, .048, r), (.150, 0, .035, r), (.162, 0, 0, r),
            (.150, 0, -.035, r), (.115, 0, -.048, r), (.072, 0, -.037, r), (.028, 0, -.014, r), (0, 0, -.004, r)]
    wires = [grp(f"loop{i}", [fine("w", [spl("wire", loop, "#cdd1d5")], 5)], rotate=[i * 36 + 18, 0, 0]) for i in range(5)]
    handle = [cyl("tube", [-.068, 0, 0], .0125, .128, STEEL, axis="x", round=.12),
              cyl("ferrule", [-.002, 0, 0], .0115, .020, STEEL_D, axis="x", round=.25), torus("band", [-.015, 0, 0], .0132, .0018, "#d9dcdf", axis="x"),
              torus("groove", [-.118, 0, 0], .0130, .0012, STEEL_D, axis="x", mode="sub"),
              cyl("cap", [-.136, 0, 0], .0095, .012, STEEL_D, axis="x", round=.5),
              torus("hang", [-.152, 0, 0], .0125, .0028, STEEL, axis="z")]
    wrap = lambda kids: [grp("Whisk", kids, at=[0, .0352, 0], rotate=[0, 0, tilt])]
    write(KIT / "whisk", "Balloon whisk lying on its wires: five wire loops in a steel ferrule, a smooth tube handle with a hanging ring.",
          tags("whisk", ["egg beater", "balloon whisk", "egg whisk"], {"Steel": "stainless_steel"}, mount="held", setting=["home", "kitchen"]),
          [L("Steel", wrap([*wires, *handle]), .25, 1)])


# ------------------------------------------------------------------ bath mat
def bath_mat():
    G, GL, GD = "#b5b3b2", "#bdbbba", "#adabaa"
    W, D = .72, .48
    base = [rrect("hem", [0, .007, 0], W, D, .014, .055, GD, e=.006),
            rrect("pile", [0, .0125, 0], W - .032, D - .032, .019, .045, G, e=.009)]
    def marble(n, c, blobs, h):
        kids = [cyl(f"b{i}", [x, .0, z], 1, .1, c) for i, (x, z, a, b, t) in enumerate(blobs)]
        kids = [{**k, "size": [a, .1, b], "rotate": [0, t, 0]} for k, (x, z, a, b, t) in zip(kids, blobs)]
        return grp(n, [*kids, rrect("skin", [0, h - .005, 0], W - .085, D - .085, .01, .03, c, mode="intersect")])
    pale = marble("Pale", GL, [(-.20, -.08, .17, .11, 25), (-.11, -.02, .12, .14, -30), (.02, .09, .22, .10, 12), (.21, -.07, .15, .17, 40), (.26, .02, .12, .09, -10), (-.25, .12, .10, .08, 0), (.0, -.13, .13, .06, -18)], .0229)
    dark = marble("Dark", GD, [(-.27, -.01, .08, .15, 20), (-.03, -.07, .15, .08, 35), (.13, .03, .09, .14, -35), (.17, .14, .16, .06, 8), (-.14, .13, .12, .07, -25)], .0233)
    write(HOU / "bath_mat", "Soft grey bath mat: rounded hem, thick pile with calm paler and darker clouds.",
          tags("bath_mat", ["bathmat", "bathroom rug", "shower mat"], {"Cloth": "cotton"}, mount="ground", setting=["bath", "home"]),
          [L("Cloth", [*base, pale, dark], .97)])


# ------------------------------------------------------------------ bathroom scale
def bathroom_scale():
    SI, SD, SL = "#cfd2d5", "#9a9fa5", "#dfe2e4"
    a = .118
    glass = [rrect("plate", [0, .0335, 0], .30, .30, .009, .018, "#a9d6cc", e=.002)]
    feet, caps = [], []
    for i, (x, z) in enumerate([(-a, -a), (a, -a), (-a, a), (a, a)]):
        feet += [cyl(f"foot{i}", [x, .0165, z], .027, .025, SI, round=.25), cyl(f"pad{i}", [x, .003, z], .022, .006, "#55585d", round=.3),
                 cyl(f"cap{i}", [x, .0415, z], .029, .008, SL, round=.35), cyl(f"cap_top{i}", [x, .046, z], .019, .002, SI, round=.5)]
    feet += [rod(f"rail{i}", [x, .0395, -a], [x, .0395, a], .0042, SI, round=1) for i, x in enumerate((-a, a))]
    housing = [grp("head", [rrect("plate", [0, .041, -.118], .19, .052, .008, .014, SI, e=.003),
                            grp("chin", [cyl("arc", [0, .041, -.128], 1, .008, SI)], at=[0, 0, 0]) if False else
                            {**cyl("chin", [0, .041, -.100], 1, .008, SI, round=.2), "size": [.13, .008, .05]},
                            rrect("bezel", [0, .0452, -.114], .104, .042, .003, .006, SD),
                            box("neck", [0, .041, -.118], [.22, .006, .022], SI)])]
    screen = [rrect("lcd", [0, .047, -.114], .092, .032, .002, .003, "#7f8f84")]
    write(HOU / "bathroom_scale", "Glass bathroom scale on four round steel feet with caps, two side rails and a silver display head with a small screen.",
          tags("bathroom_scale", ["scale", "scales", "weighing scale"], {"Glass": "clear_glass", "Steel": "stainless_steel", "Plastic_screen": "plastic"}, mount="ground", setting=["bath", "home"]),
          [{**L("Glass", glass, .06), "transparency": .6, "ior": 1.45}, L("Steel", [*feet, *housing], .3, 1), L("Plastic_screen", screen, .15)])


# ------------------------------------------------------------------ bucket
def bucket():
    B, BI, BR = "#2886d6", "#1f70ba", "#3592de"
    body = [lathe("pail", [0, .128, 0], [[.096, -.128], [.102, -.120], [.133, .122], [.134, .128]], B),
            torus("foot_line", [0, .020, 0], .1065, .0025, BI, mode="sub"),
            cyl("lip", [0, .2545, 0], .1425, .017, BR, round=.55),
            cyl("skirt", [0, .232, 0], .1345, .006, BR, round=.6),
            lathe("inside", [0, .14, 0], [[.092, -.130], [.097, -.122], [.129, .112], [.130, .150]], BI, mode="sub"),
            grp("ear", [rbox("tab", [.138, .234, 0], [.014, .032, .034], B, .005)], mirror="x"),
            grp("eye", [cyl("hole", [.14, .232, 0], .0048, .03, BI, axis="x", mode="sub")], mirror="x")]
    # the wire bail hangs forward and down
    px, py, drop, fwd = .1475, .232, .108, .150
    def P(u):
        a = math.radians(u)
        return (px * math.cos(a), py - drop * math.sin(a), fwd * math.sin(a) ** .8 if u not in (0, 180) else 0)
    wire = [(*P(u), .0036) for u in (0, 12, 30, 52, 75, 90, 105, 128, 150, 168, 180)]
    bail = [fine("bail", [spl("wire", wire, "#c6cacd"), rod("end", [px + .002, py, 0], [px - .014, py, 0], .0036, "#c6cacd", round=1),
                          rod("end2", [-px - .002, py, 0], [-px + .014, py, 0], .0036, "#c6cacd", round=1)], 4)]
    grip = [cyl("grip", [0, py - drop, fwd], .0112, .086, BLACK, axis="x", round=.35), cyl("end_a", [.043, py - drop, fwd], .0125, .006, "#3a3c40", axis="x", round=.4),
            cyl("end_b", [-.043, py - drop, fwd], .0125, .006, "#3a3c40", axis="x", round=.4)]
    write(HOU / "bucket", "Blue plastic pail with a rolled rim, two ears and a wire bail with a black grip hanging in front.",
          tags("bucket", ["pail", "plastic bucket", "mop bucket"], {"Plastic": "plastic", "Steel_handle": "steel", "Plastic_grip": "plastic"},
               setting=["home", "farm", "garden"], mount="ground", parts={"handle": hinge([0, py, 0], [1, 0, 0], "Steel_handle", "Plastic_grip")},
               sockets={"water": {"for": "water", "at": [0, .215, 0], "size": .25}}),
          [L("Plastic", body, .25), L("Steel_handle", bail, .3, 1), L("Plastic_grip", grip, .5)])


# ------------------------------------------------------------------ candle
def candle():
    WX, WX2, CR, CR2 = "#f1e9d2", "#e9dfc2", "#ded5c4", "#cbc0ac"
    dish = [lathe("saucer", [0, .013, 0], [[.058, -.013], [.064, -.008], [.078, .002], [.0835, .010], [.082, .013]], CR),
            lathe("well", [0, .018, 0], [[.055, -.010], [.068, -.005], [.0765, .004], [.080, .016]], CR2, mode="sub"),
            torus("rim", [0, .0232, 0], .0806, .003, CR)]
    wax = [cyl("pillar", [0, .072, 0], .049, .128, WX, round=.10),
           {**ball("melt", [0, .139, 0], [.078, .022, .078], WX2, mode="sub")},
           ball("pool", [0, .128, 0], [.05, .006, .05], WX2),
           fine("wick", [spl("thread", [(0, .127, 0, .0022), (.0004, .140, 0, .0020), (.0035, .149, .001, .0019)], "#2b2622")], 6)]
    write(HOU / "candle", "Ivory pillar candle with a melted hollow and a bent black wick on a shallow stoneware dish; unlit.",
          tags("candle", ["wax candle", "pillar candle", "candlestick"], {"Wax": "wax", "Ceramic": {"material": "stoneware", "finish": ["glazed"]}},
               setting=["home", "church"], sockets={"flame": {"for": "fire", "at": [.0035, .150, .001], "size": .02}}),
          [L("Ceramic", dish, .25), L("Wax", wax, .45)])


# ------------------------------------------------------------------ comb
def comb():
    K, K2 = "#232427", "#2c2e32"
    T = .0058
    spine = [rrect("back", [0, 0, -.0135], .196, .0145, T, .0068, K, e=.0022),
             {**cyl("crown", [0, 0, -.0145], 1, T, K, round=.3), "size": [.186, T, .0178]},
             rbox("rib", [0, T / 2, -.013], [.165, .0016, .004], K2, .0008)]
    tooth = lambda n, x, w, num, p: box(n, [x, 0, .0055], [w, T * .72, .031], K2, round=.7, repeat=lin(num, 1, 1, p))
    teeth = [tooth("fine", -.0462, .0019, 24, .0033), tooth("coarse", .042, .0030, 15, .0056),
             rrect("end_l", [-.0915, 0, .0015], .011, .040, T, .0045, K, e=.0022), rrect("end_r", [.0915, 0, .0015], .011, .040, T, .0045, K, e=.0022)]
    write(HOU / "comb", "Black pocket comb lying flat: curved spine, fine teeth on one half, coarse on the other, thick end guards.",
          tags("comb", ["hair comb", "hairbrush", "barber comb"], {"Plastic": "plastic"}, mount="held", setting=["home", "bath"]),
          [L("Plastic", [grp("Comb", [*spine, *teeth], at=[0, T / 2, 0])], .3)])


# ------------------------------------------------------------------ doorbell
def doorbell():
    W, W2 = "#ecebe6", "#d9d8d2"
    plate = [rrect("back", [0, .065, .005], .064, .130, .010, .009, W, plane="xy", e=.002),
             rrect("front", [0, .065, .0115], .058, .124, .009, .009, W, plane="xy", e=.0035),
             torus("collar", [0, .062, .0165], .0208, .0036, W, axis="z"),
             cyl("seat", [0, .062, .017], .018, .012, W2, axis="z", mode="sub"),
             cyl("sink", [0, .108, .016], .0062, .006, W2, axis="z", mode="sub"), cyl("sink2", [0, .022, .016], .0062, .006, W2, axis="z", mode="sub")]
    button = [cyl("push", [0, .062, .0175], .0158, .013, "#f6f5f0", axis="z", round=.32)]
    screw = lambda n, y, a: grp(n, [cyl("head", [0, 0, 0], .0049, .004, "#8d8f90", axis="z", round=.4), box("slot", [0, 0, .0022], [.0075, .0013, .002], "#4a4c4e", mode="sub"),
                                    box("slot2", [0, 0, .0022], [.0013, .0075, .002], "#4a4c4e", mode="sub")], at=[0, y, .0145], rotate=[0, 0, a])
    write(HOU / "doorbell", "White wall doorbell: rounded two-step plate, a round push button in a collar, two cross-head screws.",
          tags("doorbell", ["door bell", "bell button", "buzzer"], {"Plastic": "plastic", "Plastic_button": "plastic", "Steel": "steel"}, mount="wall", setting=["home", "street"],
               parts={"button": {"layers": ["Plastic_button"], "joint": "slide", "pivot": [0, .062, .0175], "axis": [0, 0, -1]}}),
          [L("Plastic", plate, .3), L("Plastic_button", button, .25), L("Steel", [screw("top", .108, 20), screw("bottom", .022, -35)], .35, 1)])


# ------------------------------------------------------------------ doorknob
def doorknob():
    NI, ND, WD, WD2 = "#c4bcae", "#9c9486", "#a9774a", "#8f613b"
    door = [rbox("slab", [0, .068, -.040], [.106, .136, .028], WD, .004),
            box("panel_groove", [-.036, .068, -.026], [.004, .15, .004], WD2, mode="sub"),
            box("grain", [.014, .068, -.0262], [.002, .134, .0012], WD2, repeat=lin(3, 1, 1, .014)),
            box("grain_b", [-.018, .068, -.0538], [.002, .134, .0012], WD2, repeat=lin(3, 1, 1, .03))]
    rose = [lathe("rose", [.005, .068, -.020], [[.036, -.006], [.0362, -.001], [.033, .004], [.024, .006], [.018, .0062]], NI, rotate=[90, 0, 0]),
            torus("rose_line", [.005, .068, -.0145], .027, .0014, ND, axis="z", mode="sub")]
    knob = [lathe("neck", [.005, .068, -.004], [[.0165, -.011], [.0122, -.003], [.0118, .006], [.016, .012]], NI, rotate=[90, 0, 0]),
            lathe("ball", [.005, .068, .028], [[.0145, -.022], [.0245, -.016], [.0298, -.005], [.0296, .006], [.0255, .015], [.019, .019], [.0, .0205]], NI, rotate=[90, 0, 0]),
            torus("face_line", [.005, .068, .0475], .0155, .0013, ND, axis="z", mode="sub"),
            cyl("lock", [.005, .068, .0472], .0095, .006, NI, axis="z", round=.2),
            box("key_slot", [.005, .068, .051], [.0028, .0125, .006], "#4b463e", mode="sub")]
    write(HOU / "doorknob", "Satin nickel round knob with a keyway on a stepped round rose, mounted on a short piece of wooden door.",
          tags("doorknob", ["door knob", "door handle", "knob"], {"Wood": "lumber", "Nickel": {"material": "steel", "finish": ["plated"]}, "Nickel_knob": {"material": "steel", "finish": ["plated"]}},
               mount="wall", setting=["home"], hollow=["Nickel_knob"],
               parts={"knob": {"layers": ["Nickel_knob"], "joint": "spin", "pivot": [.005, .068, -.012], "axis": [0, 0, 1]}}),
          [L("Wood", door, .6), L("Nickel", rose, .3, 1), L("Nickel_knob", knob, .28, 1)])


# ------------------------------------------------------------------ dustpan
def dustpan():
    B, BI, BD, BL = "#3a88da", "#2f78c6", "#2767ac", "#5c5f66"
    # plan: back at -z, open mouth at +z
    outer = lambda: [rrect("o", [0, .034, -.035], .25, .15, .068, .065, B), box("o_front", [0, .034, .045], [.25, .068, .11], B)]
    # the walls run down to the floor towards the mouth
    slope = math.degrees(math.atan2(.064, .14))
    pan = [grp("shell", [*outer(),
                         rrect("in", [0, .042, -.033], .232, .134, .076, .057, BI, mode="sub"),
                         box("in_front", [0, .042, .07], [.232, .076, .17], BI, mode="sub"),
                         box("slope", [0, .108, .03], [.4, .10, .30], B, mode="sub", rotate=[slope, 0, 0])]),
           rrect("floor", [0, .004, -.028], .245, .145, .007, .062, BI), box("floor_front", [0, .0038, .058], [.25, .007, .09], BI),
           box("step", [0, .0072, .035], [.19, .003, .004], BD),
           box("ridge", [0, .0072, -.015], [.004, .0026, .07], BD, repeat=lin(5, 1, 1, .034))]
    lip = [grp("lip", [box("strip", [0, .0035, .108], [.254, .007, .022], BL, round=.2), box("bevel", [0, .011, .121], [.3, .008, .022], BL, mode="sub", rotate=[24, 0, 0])])]
    # the brush lies across the pan, its handle up over the back wall
    body = [rrect("head", [0, .066, .0], .042, .125, .022, .021, B, e=.009),
            fine("handle", [spl("grip", [(0, .067, -.045, .0125), (0, .078, -.078, .0105), (0, .092, -.112, .0105), (0, .098, -.146, .0118)], B)], 3),
            rrect("tab", [0, .0985, -.160], .03, .042, .011, .0145, B, e=.004),
            cyl("hang", [0, .0985, -.168], .0062, .04, BD, mode="sub")]
    br = []
    for i in range(7):
        z = -.048 + i * .016
        for j in range(3):
            x = (j - 1) * .0115
            c = ("#8d9299", "#7c8188", "#9ba0a6")[(i + j) % 3]
            br.append(rod(f"tuft{i}_{j}", [x * .9, .060, z], [x * 1.9 + (.002 if (i + j) % 2 else -.002), .0105, z * 1.16 + .002 * (j - 1)], .0074, c, round=.3))
    place = lambda n, k: [grp(n, k, at=[.012, 0, .002], rotate=[0, -38, 0])]
    write(HOU / "dustpan", "Blue dustpan with sloping side walls, ridged floor and grey rubber lip, with a hand brush lying in it, handle over the back.",
          tags("dustpan", ["dustpan and brush", "dust pan", "hand brush"], {"Plastic": "plastic", "Rubber": "rubber", "Plastic_brush": "plastic", "Plastic_bristles": "plastic"},
               mount="ground", setting=["home"], parts={"brush": loose("Plastic_brush", "Plastic_bristles")}),
          [L("Plastic", pan, .32), L("Rubber", lip, .75), L("Plastic_brush", place("Brush", body), .3), L("Plastic_bristles", place("Bristles", br), .6)])


# ------------------------------------------------------------------ extension cord
def extension_cord():
    O, O2, O3, DK = "#e8621f", "#d95716", "#f06d28", "#4a2413"
    r = .0064
    loops = [(0, r, 0, .128, 0), (.003, r, -.002, .1145, 0), (-.004, .0168, .002, .123, .8), (.005, .0172, -.001, .1345, -.6),
             (.002, .0272, .001, .117, -1.0), (-.003, .028, -.002, .130, 1.1), (.001, .038, .0, .1225, -.8)]
    coil = [grp(f"turn{i}", [torus("loop", [0, 0, 0], R, r, (O, O2, O3)[i % 3])], at=[x, y, z - .03], rotate=[t, 0, t * .7]) for i, (x, y, z, R, t) in enumerate(loops)]
    leads = [fine("lead_a", [spl("cable", [(-.118, .030, -.012, r), (-.128, .012, .045, r), (-.108, .009, .100, r), (-.076, .012, .132, r), (-.060, .014, .150, r)], O)], 4),
             fine("lead_b", [spl("cable", [(.121, .030, -.01, r), (.130, .012, .050, r), (.108, .012, .100, r), (.086, .016, .128, r), (.078, .017, .146, r)], O3)], 4)]
    plug = grp("Plug", [fine("boot", [spl("sleeve", [(0, 0, -.016, .0085), (0, 0, .004, .0125)], O)], 2),
                        *[torus(f"rib{i}", [0, 0, -.012 + i * .007], .0095 + i * .0012, .0022, O2, axis="z") for i in range(3)],
                        rbox("body", [0, 0, .023], [.038, .028, .040], O, .007),
                        rbox("face", [0, 0, .044], [.034, .026, .006], O2, .002)], at=[-.054, .0142, .160], rotate=[0, 28, 0])
    pins = grp("Pins", [box("blade", [.0085, 0, .056], [.0035, .012, .024], "#d8b25a", round=.3, mirror="x"),
                        cyl("earth", [0, -.008, .056], .0035, .024, "#d8b25a", axis="z", round=.8)], at=[-.054, .0142, .160], rotate=[0, 28, 0])
    sock = grp("Socket", [fine("boot", [spl("sleeve", [(0, 0, -.018, .0085), (0, 0, .004, .013)], O)], 2),
                          *[torus(f"rib{i}", [0, 0, -.012 + i * .007], .0098 + i * .0012, .0022, O2, axis="z") for i in range(3)],
                          rbox("body", [0, .001, .033], [.052, .034, .062], O, .008),
                          *[box(f"slot{i}{j}", [sx + dx, .018, z], [.0028, .006, .011], DK, mode="sub") for i, z in enumerate((.020, .047)) for j, (sx, dx) in enumerate(((-.012, -.004), (-.012, .004), (.012, -.004), (.012, .004)))],
                          box("front_a", [-.010, .003, .065], [.003, .011, .008], DK, mode="sub"), box("front_b", [.010, .003, .065], [.003, .011, .008], DK, mode="sub"),
                          cyl("front_c", [0, -.007, .065], .0033, .008, DK, axis="z", mode="sub")], at=[.074, .0175, .150], rotate=[0, -24, 0])
    write(HOU / "extension_cord", "Orange extension cord coiled in a stack of loops, with a three-pin plug on one end and a socket block on the other.",
          tags("extension_cord", ["extension lead", "cable", "power cord", "cord"], {"Rubber": "rubber", "Brass": "brass"}, mount="ground", setting=["home", "workshop", "garden"]),
          [L("Rubber", [*coil, *leads, plug, sock], .42), L("Brass", [pins], .3, 1)])


# ------------------------------------------------------------------ fire extinguisher
def fire_extinguisher():
    RED, RD, K, K2, SI, SD = "#c8141b", "#a80f16", "#1d1e21", "#2c2e31", "#c4c8cc", "#8e9399"
    tank = [lathe("tank", [0, .192, 0], [[.064, -.192], [.074, -.186], [.076, -.170], [.076, .118], [.072, .142], [.060, .162], [.040, .176], [.021, .183]], RED),
            torus("seam", [0, .045, 0], .0772, .0018, RD, mode="sub"),
            cyl("neck", [0, .381, 0], .022, .022, RED, round=.2)]
    band = [cyl("band", [0, .172, 0], .0782, .019, K, round=.15), cyl("bore", [0, .172, 0], .0755, .05, K, mode="sub"),
            rbox("strap_clip", [-.082, .172, 0], [.018, .026, .026], K, .004)]
    valve = [cyl("collar", [0, .397, 0], .024, .016, SD, round=.2), rbox("block", [0, .422, 0], [.042, .040, .036], SI, .008),
             cyl("stem", [0, .446, 0], .009, .018, SD), cyl("outlet", [-.030, .424, 0], .0125, .026, SI, axis="x", round=.15),
             torus("nut", [-.040, .424, 0], .0125, .0022, SD, axis="x"),
             cyl("gauge", [.002, .418, .024], .0205, .016, SI, axis="z", round=.25), cyl("face", [.002, .418, .033], .0158, .003, "#eceae2", axis="z"),
             cyl("zone", [.002, .418, .0338], .011, .0022, "#4a9a55", axis="z"), box("cover", [.002, .406, .034], [.03, .02, .004], "#eceae2"),
             box("needle", [.006, .423, .0352], [.0028, .014, .0022], "#b1262c", rotate=[0, 0, -40])]
    lever = [rbox("yoke", [.004, .458, 0], [.030, .024, .022], K, .005),
             rbox("carry", [.040, .436, 0], [.072, .011, .021], K, .005, rotate=[0, 0, -8]),
             rbox("carry_tip", [.085, .424, 0], [.036, .010, .021], K, .0048, rotate=[0, 0, -30]),
             rbox("squeeze", [.030, .475, 0], [.064, .010, .020], K2, .0048, rotate=[0, 0, 14]),
             rbox("squeeze_tip", [.075, .4885, 0], [.04, .010, .020], K2, .0048, rotate=[0, 0, 22]),
             rbox("tail", [-.014, .466, 0], [.022, .012, .018], K, .004, rotate=[0, 0, -18])]
    hose = [spl("hose", [(-.040, .424, 0, .0112), (-.075, .418, .0, .0112), (-.097, .380, 0, .0112), (-.099, .300, 0, .0112), (-.093, .215, 0, .0112), (-.092, .175, 0, .0112)], K),
            cyl("nozzle", [-.092, .120, 0], .0122, .10, K, round=.2), cyl("nozzle_tip", [-.092, .072, 0], .0145, .022, K2, round=.2),
            cyl("tip_hole", [-.092, .062, 0], .008, .012, "#000000", mode="sub")]
    ferr = [cyl("ferrule", [-.092, .173, 0], .0135, .022, SI, round=.25)]
    pin = [torus("ring", [-.006, .457, .025], .0115, .0028, "#d9b13b", axis="z"), rod("shaft", [.004, .459, .022], [.004, .459, -.012], .0028, "#d9b13b")]
    write(HOU / "fire_extinguisher", "Red extinguisher with a domed tank and black band, silver valve with a gauge, black carry and squeeze levers, pull pin, and a hose with nozzle down the side.",
          tags("fire_extinguisher", ["extinguisher", "fire safety"], {"Steel_tank": {"material": "steel", "finish": ["painted"]}, "Rubber": "rubber", "Steel": "steel", "Steel_lever": {"material": "steel", "finish": ["painted"]}, "Brass_pin": "brass"},
               mount="ground", setting=["office", "school", "factory", "home"], hollow=["Steel_tank"],
               parts={"lever": hinge([-.004, .465, 0], [0, 0, 1], "Steel_lever"), "pin": loose("Brass_pin")}),
          [L("Steel_tank", tank, .2, .2), L("Rubber", [*band, *hose], .5), L("Steel", [*valve, *ferr], .28, 1), L("Steel_lever", lever, .4, .4), L("Brass_pin", pin, .3, 1)])


# ------------------------------------------------------------------ first aid kit
def first_aid_kit():
    W, W2, G, GR = "#eceeee", "#d8dbdc", "#35a264", "#a9aeb1"
    base = [rrect("tub", [0, .0325, 0], .262, .180, .065, .028, W, e=.007),
            rrect("cavity", [0, .055, 0], .244, .162, .07, .022, W2, mode="sub"),
            rbox("strike", [0, .051, .092], [.036, .016, .008], W2, .002),
            rbox("knuckle", [.07, .060, -.092], [.04, .014, .012], W2, .004), rbox("knuckle2", [-.07, .060, -.092], [.04, .014, .012], W2, .004)]
    lid = [rrect("cover", [0, .0805, 0], .272, .190, .031, .033, W, e=.008),
           rrect("cavity", [0, .060, 0], .244, .162, .03, .022, W2, mode="sub"),
           rrect("lip", [0, .0665, 0], .2735, .1915, .005, .034, W2, e=.002),
           rrect("lip_in", [0, .0665, 0], .258, .176, .01, .028, W2, mode="sub")]
    heart = grp("Heart", [cyl("lobe_l", [-.0166, 0, -.0166], .0235, .003, G), cyl("lobe_r", [.0166, 0, -.0166], .0235, .003, G),
                          box("point", [0, 0, 0], [.047, .003, .047], G, rotate=[0, 45, 0])], at=[0, .0962, .008])
    latch = [rbox("plate", [0, .066, .0985], [.038, .034, .009], W, .003), rbox("tab", [0, .050, .1012], [.028, .010, .008], W, .002),
             box("groove", [0, .072, .104], [.040, .0022, .004], GR, mode="sub"), rbox("hasp", [0, .083, .097], [.030, .008, .006], W2, .002)]
    write(HOU / "first_aid_kit", "White first aid box with rounded corners, a lid with a seam and lip, a green heart on top, a snap latch in front and hinges behind.",
          tags("first_aid_kit", ["first aid box", "medical kit", "medkit", "plasters"], {"Plastic": "plastic", "Plastic_lid": "plastic", "Plastic_latch": "plastic"},
               setting=["home", "hospital", "school", "camp"], hollow=["Plastic", "Plastic_lid"],
               parts={"lid": hinge([0, .065, -.092], [1, 0, 0], "Plastic_lid"), "latch": hinge([0, .082, .096], [1, 0, 0], "Plastic_latch", on="lid")}),
          [L("Plastic", base, .35), L("Plastic_lid", [*lid, heart], .35), L("Plastic_latch", latch, .35)])


# ------------------------------------------------------------------ hot water bottle
def hot_water_bottle():
    R, R2, R3, RD = "#d6524b", "#c8473f", "#de5d55", "#a93931"
    flange = [rrect("rim", [0, .130, 0], .196, .260, .013, .058, R, plane="xy", e=.005),
              {**cyl("scallop", [0, -.0012, 0], 1, .03, R, axis="z", mode="sub"), "size": [.10, .03, .014]}]
    pouch = [rrect("belly", [0, .132, 0], .170, .232, .048, .050, R3, plane="xy", e=.022),
             grp("neck", [lathe("turned", [0, .272, 0], [[.048, -.030], [.038, -.018], [.031, -.004], [.028, .014], [.029, .034]], R3),
                          rbox("flat", [0, .272, 0], [.12, .09, .046], R3, .018, mode="intersect")]),
             cyl("collar", [0, .3075, 0], .0325, .010, R2, round=.45)]
    funnel = [lathe("flare", [0, .331, 0], [[.028, -.022], [.031, -.008], [.039, .008], [.045, .020]], R),
              rrect("tab", [0, .360, 0], .046, .042, .010, .019, R, plane="xy", e=.003),
              cyl("hang", [0, .368, 0], .007, .05, RD, axis="z", mode="sub")]
    panel = lambda n, z: grp(n, [rrect("pad", [0, .124, 0], .134, .176, .010, .034, R2, plane="xy"),
                                 cyl("wave", [0, -.104, 0], .158, .04, R2, axis="z", mode="sub"),
                                 grp("ribs", [box("groove", [0, 0, 0], [.0042, .34, .0045], RD, repeat=lin(21, 1, 1, .0115))], at=[0, .12, .005 if z > 0 else -.005], rotate=[0, 0, -42], mode="sub")], at=[0, 0, z])
    button = [torus("ring", [0, .022, .0085], .0105, .0022, R2, axis="z"), cyl("dot", [0, .022, .0075], .0075, .006, R3, axis="z", round=.4)]
    write(HOU / "hot_water_bottle", "Red rubber hot water bottle standing up: flat welded rim, soft puffed pouch with diagonally ribbed panels, ringed neck, flared funnel and hanging tab.",
          tags("hot_water_bottle", ["hot water bag", "bed warmer"], {"Rubber": "rubber"}, setting=["home", "bedroom"], hollow=["Rubber"]),
          [L("Rubber", [*flange, *pouch, *funnel, panel("front", .0205), panel("back", -.0205), *button], .48)])


# ------------------------------------------------------------------ key
def key():
    G, G2, GD = "#d4ab55", "#c49a45", "#9c7a32"
    T = .0026
    bow = [cyl("disc", [-.0185, 0, 0], .0128, T, G), torus("rim", [-.0185, T / 2 - .0002, 0], .0118, .0009, G),
           torus("rim_b", [-.0185, -T / 2 + .0002, 0], .0118, .0009, G),
           cyl("hole", [-.0245, 0, 0], .0033, .02, G2, mode="sub"), torus("hole_rim", [-.0245, T / 2, 0], .0040, .0007, G)]
    neck = [rbox("shoulder", [-.0058, 0, 0], [.0055, T * 1.25, .0135], G, .0008), box("stem", [-.003, 0, 0], [.008, T, .0085], G)]
    blade = [grp("blade", [box("bar", [.0145, 0, -.0002], [.036, T, .0088], G),
                           *[box(f"tooth{i}", [x, 0, .0044 + d], [s, .02, s], GD, rotate=[0, 45, 0], mode="sub") for i, (x, s, d) in enumerate([(.006, .0028, .0004), (.0112, .0038, .0000), (.0168, .0026, .0006), (.0222, .0042, -.0002), (.0274, .003, .0004)])],
                           box("tip_a", [.033, 0, .0058], [.009, .02, .006], G2, rotate=[0, 45, 0], mode="sub"),
                           box("tip_b", [.0336, 0, -.0062], [.007, .02, .006], G2, rotate=[0, -45, 0], mode="sub"),
                           box("groove", [.016, T / 2, -.0014], [.034, .0012, .0017], GD, mode="sub"),
                           box("groove_b", [.016, -T / 2, .0004], [.034, .0012, .0017], GD, mode="sub")])]
    write(HOU / "key", "Brass cylinder-lock key lying flat: round bow with rim and ring hole, shoulder stop, grooved blade with cut teeth and a pointed tip.",
          tags("key", ["door key", "house key", "brass key"], {"Brass": "brass"}, mount="held"),
          [L("Brass", [grp("Key", [*bow, *neck, *blade], at=[0, .0018, 0])], .35, 1)])


# ------------------------------------------------------------------ light bulb
def light_bulb():
    BR, BR2, GL = "#cfa63f", "#a9842c", "#dbe7ec"
    base = [lathe("thread", [0, .021, 0], [[.0095, -.015], [.0128, -.012], [.0140, -.0095], [.0122, -.0067], [.0141, -.0038], [.0122, -.0009], [.0141, .002], [.0122, .0049], [.0141, .0078], [.0129, .0100], [.0143, .0115], [.0143, .0155]], BR),
            cyl("collar", [0, .0365, 0], .0146, .004, BR2, round=.4)]
    tip = [lathe("insulator", [0, .0045, 0], [[.005, -.0025], [.0085, 0], [.0098, .0025]], "#26211f"), ball("contact", [0, .0025, 0], [.0085, .005, .0085], "#77726a")]
    glass = [ball("globe", [0, .0885, 0], [.0604, .060, .0604], GL),
             lathe("throat", [0, .055, 0], [[.0135, -.018], [.0142, -.009], [.0178, .001], [.0238, .012], [.02835, .023]], GL),
             ball("inside", [0, .0885, 0], [.0574, .057, .0574], GL, mode="sub"),
             lathe("inside_throat", [0, .055, 0], [[.012, -.020], [.0127, -.009], [.0163, .001], [.0223, .012], [.02685, .023]], GL, mode="sub")]
    stem = [lathe("flare", [0, .046, 0], [[.0115, -.008], [.006, -.002], [.0035, .008], [.0028, .020]], "#c4d8e0"), ball("bead", [0, .0665, 0], [.007, .006, .007], "#c4d8e0")]
    wires = [rod("lead", [.002, .060, 0], [.0125, .0855, 0], .0007, "#6f6a62"), rod("lead2", [-.002, .060, 0], [-.0125, .0855, 0], .0007, "#6f6a62"),
             rod("post", [0, .066, 0], [0, .075, 0], .0008, "#6f6a62"),
             *[rod(f"coil{i}", [-.0125 + i * .005, .0855 + (.0022 if i % 2 else 0), 0], [-.0075 + i * .005, .0855 + (0 if i % 2 else .0022), 0], .0008, "#d98c3a", round=1) for i in range(5)]]
    write(HOU / "light_bulb", "Clear incandescent bulb standing on its base: pear-shaped glass shell, brass screw thread, black insulator and contact, glass stem with leads and a zigzag filament.",
          tags("light_bulb", ["lightbulb", "bulb", "lamp bulb"], {"Glass": "clear_glass", "Brass": "brass", "Plastic": "bakelite", "Steel": "steel"}, setting=["home", "workshop"], hollow=[]),
          [{**L("Glass", [*glass, *stem], .03), "transparency": .72, "ior": 1.45}, L("Brass", base, .25, 1), L("Plastic", tip, .4), L("Steel", wires, .35, 1)])


ALL = [table_knife, teapot, waffle_iron, water_bottle, water_cooler, whisk, bath_mat, bathroom_scale, bucket, candle, comb, doorbell,
       doorknob, dustpan, extension_cord, fire_extinguisher, first_aid_kit, hot_water_bottle, key, light_bulb]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
