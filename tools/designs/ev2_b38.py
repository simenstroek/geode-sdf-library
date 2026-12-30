"""ev2 batch b38: nine vehicles, real size, in metres, front to +Z. python tools/designs/ev2_b38.py [id ...]  (writes candidates/c01.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

VEH = ROOT / "vehicles/props/vehicles"
r4 = lambda v: [round(float(q), 4) for q in v]


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r4(a), "to": r4(b), "radius": round(r, 4), "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, **k):
    return {"name": n, "points": [r4(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def rbox(n, at, size, c, r=.02, **k):
    return box(n, r4(at), r4(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def span(n, x, y0, y1, z0, z1, c, r=.02, **k):
    "box from y0..y1, z0..z1, total width x"
    return rbox(n, [k.pop("cx", 0), (y0 + y1) / 2, (z0 + z1) / 2], [x, y1 - y0, z1 - z0], c, r, **k)


def cut_line(n, p1, p2, c, above=True, x=8, T=3, ext=3, **k):
    "cutter whose face runs along the side-view line p1->p2 (z, y); removes what is above (or below) it"
    (z1, y1), (z2, y2) = sorted([p1, p2]); dz, dy = z2 - z1, y2 - y1; l = math.hypot(dz, dy); s = 1 if above else -1
    at = [0, (y1 + y2) / 2 + s * dz / l * T / 2, (z1 + z2) / 2 - s * dy / l * T / 2]
    return box(n, r4(at), [x, T, l + ext], c, rotate=[round(-math.degrees(math.atan2(dy, dz)), 3), 0, 0], mode=k.pop("mode", "sub"), **k)


def part(layers, joint, pivot=None, axis=None, on=None):
    p = {"layers": layers, "joint": joint}
    if pivot: p["pivot"] = r4(pivot)
    if axis: p["axis"] = axis
    if on: p["on"] = on
    return p


def make(t, about, aka, mats, layers, parts=None, setting=("road",), mount="ground", style=None, extra=None, **k):
    d = VEH / t; p = d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    lay = {}
    for l in layers:
        m = mats[l["name"]]; lay[l["name"]] = dict(m) if isinstance(m, dict) else {"material": m}
    tg = {"schema": 1, "is": k.pop("is_", t), "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if style: tg["style"] = style
    if parts: tg["parts"] = parts
    tg.update(extra or {})
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / "c01.json", "w"), indent=1)
    print(t, "written")


def PAINT(m, **k): return {"material": m, "finish": ["painted"], **k}


def wheel(i, x, y, z, R, w, rim, hub, holes=5, rr=.62, layers=None):
    "one wheel at (x,y,z), axle along x: rubber tyre layer and metal rim layer; returns (layers, tags part, names)"
    s = 1 if x > 0 else -1; rn, sn = f"Rubber_wheel_{i}", f"Steel_wheel_{i}"
    tyre = [cyl("tyre", [x, y, z], R, w, "#26262a", axis="x", round=.42), cyl("bore", [x, y, z], R * rr, w + .2, "#1c1c20", axis="x", mode="sub"),
            cyl("tread", [x + s * w * .17, y, z], R * 1.2, w * .07, "#161619", axis="x", mode="seam", blend=R * .035),
            cyl("tread2", [x - s * w * .17, y, z], R * 1.2, w * .07, "#161619", axis="x", mode="seam", blend=R * .035)]
    metal = [cyl("drum", [x - s * w * .05, y, z], R * rr * 1.05, w * .66, rim, axis="x", round=.1),
             cyl("dish", [x + s * w * .34, y, z], R * rr * .78, w * .3, rim, axis="x", mode="sub"),
             cyl("hub", [x + s * w * .22, y, z], R * .2, w * .36, hub, axis="x", round=.5),
             grp("nuts", [ball("nut", [0, 0, 0], R * .1, "#3a3c40")], at=[x + s * w * .2, y, z], repeat=rad(holes, R * rr * .52, "x"))]
    return [L(rn, tyre, .9), L(sn, metal, .35, .6)], part([rn, sn], "spin", [x, y, z], [1, 0, 0]), {rn: "rubber", sn: "steel"}


def wheels(spots, R, w, rim, hub, **k):
    ls, parts, mats = [], {}, {}
    for i, (x, y, z) in enumerate(spots, 1):
        a, b, c = wheel(i, x, y, z, R, w, rim, hub, **k); ls += a; parts[f"wheel_{i}"] = b; mats.update(c)
    return ls, parts, mats


# ------------------------------------------------------------------ camper van
def camper_van():
    cr, cr2, teal, teal2, tan, gl, grey, dk = "#ede6cf", "#dcd3b8", "#3f8785", "#2f6c6c", "#c08a4a", "#29343a", "#565a5e", "#2b2d30"
    R, FA, RA = .37, 2.22, -1.62
    arches = lambda xx=3: [cyl("arch_f", [0, R, FA], R + .08, xx, dk, axis="x", mode="sub"), cyl("arch_r", [0, R, RA], R + .08, xx, dk, axis="x", mode="sub")]
    # living box with the alcove over the cab
    house = grp("house", [span("box", 2.30, .50, 2.86, -3.00, 1.10, cr, .10),
                          grp("alcove", [span("a", 2.30, 2.10, 2.86, .60, 2.30, cr, .22), cut_line("nose", (2.34, 2.34), (1.98, 2.88), cr),
                                         cut_line("chin", (1.6, 2.08), (2.32, 2.30), cr, above=False)]),
                          span("skirt", 2.318, .50, .98, -3.02, 1.10, teal, .03), *arches(),
                          cyl("flare_cut", [0, R, RA], R + .14, 3, grey, axis="x", mode="seam", blend=.03)])
    stripes = []
    for n, y, z0, z1, h, c, a in (("s1", 1.05, -3.0, .10, .05, teal2, 0), ("s2", 1.15, -3.0, -.5, .035, tan, 0),
                                  ("s3", 1.27, -2.0, -.2, .04, teal, -13), ("s4", 1.38, -1.6, -.55, .035, tan, -17)):
        stripes.append(box(n, [0, y, (z0 + z1) / 2], [2.312, h, z1 - z0], c, rotate=[a, 0, 0], round=.3))
    ledge = [span("belt", 2.325, .97, 1.0, -3.02, 1.10, cr2, .012), span("eave", 2.335, 2.74, 2.78, -3.0, 1.2, cr2, .015)]
    # cab: one shell, windscreen and bonnet cut as two slopes
    cab = grp("cab", [span("shell", 2.08, .45, 2.14, .80, 3.02, cr, .16),
                      cut_line("screen", (2.46, 1.38), (1.86, 2.16), cr), cut_line("bonnet", (2.46, 1.38), (3.04, 1.06), cr),
                      cyl("plan_nose", [0, 1.2, 1.00], 2.08, 3, cr, mode="intersect", round=.05),
                      span("cab_skirt", 2.096, .45, .72, .80, 3.04, grey, .03),
                      cyl("arch", [0, R, FA], R + .08, 3, dk, axis="x", mode="sub"),
                      cyl("flare", [0, R, FA], R + .15, 3, grey, axis="x", mode="seam", blend=.035),
                      box("hood_line", [0, 1.22, 2.9], [1.5, .5, .8], cr2, mode="seam", blend=.016)])
    nose = [rbox("bumper", [0, .62, 2.93], [1.98, .30, .24], grey, .09), rbox("grille", [0, .93, 3.0], [.92, .22, .08], dk, .04),
            rbox("slat", [0, .93, 3.035], [.86, .035, .03], "#9aa0a4", .012, repeat=lin(1, 3, 1, 0, .065, 0)),
            rbox("plate", [0, .62, 3.052], [.44, .12, .02], "#e8e8e2", .01)]
    lamps = [grp("head", [rbox("lamp", [.68, .99, 3.0], [.36, .17, .12], "#e8eef0", .06), rbox("blink", [.89, .99, 2.945], [.12, .15, .1], "#e89a38", .04)], mirror="x"),
             grp("tail", [rbox("lamp", [.98, 1.10, -3.01], [.14, .42, .05], "#b83028", .025), rbox("amber", [.98, 1.38, -3.01], [.14, .12, .05], "#e89a38", .025)], mirror="x"),
             rbox("marker", [.9, 2.76, -3.015], [.12, .06, .04], "#b83028", .015, mirror="x")]
    roof = [rbox("aircon", [0, 2.96, .35], [.85, .24, 1.05], "#f4f2ea", .10), span("ac_slot", .87, 2.91, 2.945, .02, .68, grey, .008),
            rbox("vent", [0, 2.88, -1.5], [.6, .09, .6], "#dcdcd4", .035),
            grp("rack", [rod("rail", (.98, 3.0, -2.8), (.98, 3.0, -.5), .028, "#b8bcc0"), cyl("post", [.98, 2.91, -1.65], .025, .18, "#b8bcc0", repeat=lin(1, 1, 3, 0, 0, 1.05))], mirror="x")]
    rear = [rod("ladder", (-.72, .65, -3.07), (-.72, 2.98, -3.07), .022, "#b8bcc0"), rod("ladder2", (-.40, .65, -3.07), (-.40, 2.98, -3.07), .022, "#b8bcc0"),
            rod("rung", (-.72, .8, -3.07), (-.40, .8, -3.07), .02, "#b8bcc0", repeat=lin(1, 7, 1, 0, 0, 0)) if False else
            grp("rungs", [rod("r", (-.72, 0, -3.07), (-.40, 0, -3.07), .02, "#b8bcc0")], at=[0, 1.75, 0], repeat=lin(1, 7, 1, 0, .34, 0)),
            grp("stand", [rod("s", (-.56, .85, -2.98), (-.56, .85, -3.07), .02, grey), rod("s2", (-.56, 2.6, -2.98), (-.56, 2.6, -3.07), .02, grey),
                          rod("x", (-.72, .85, -3.07), (-.40, .85, -3.07), .018, grey), rod("x2", (-.72, 2.6, -3.07), (-.40, 2.6, -3.07), .018, grey)]),
            span("rbumper", 2.26, .46, .66, -3.12, -2.94, grey, .07)]
    awning = [rod("awning", (1.19, 2.56, -2.55), (1.19, 2.56, .15), .065, "#f4f2ea", round=.5)]
    body = [grp("House", [house, *stripes, *ledge]), cab, *nose, *roof, *rear, *awning,
            rod("axle_f", (-.95, R, FA), (.95, R, FA), .07, dk), rod("axle_r", (-.95, R, RA), (.95, R, RA), .07, dk),
            span("chassis", 1.3, .38, .62, -2.7, 2.6, dk, .05)]
    # windows: a cream frame in the body, dark glass proud of it
    frames, glass = [], []
    def win(n, x, y, z, w, h, side):
        if side == "x":
            frames.append(rbox("f_" + n, [x, y, z], [.04, h + .09, w + .09], cr2, .018))
            glass.append(rbox(n, [x + (.022 if x > 0 else -.022), y, z], [.03, h, w], gl, .012))
        else:
            frames.append(rbox("f_" + n, [x, y, z], [w + .09, h + .09, .04], cr2, .018))
            glass.append(rbox(n, [x, y, z - .022], [w, h, .03], gl, .012))
    for sx in (1.15, -1.15):
        t = "l" if sx > 0 else "r"
        win("big" + t, sx, 1.82, -2.35, .70, .56, "x"); win("alc" + t, sx, 2.46, 1.55, .66, .30, "x")
    win("small", 1.15, 1.82, -1.42, .42, .42, "x"); win("mid_r", -1.15, 1.82, -.4, .8, .5, "x")
    win("back", .38, 2.0, -3.0, .7, .46, "z")
    scr = lambda n, x, y, z, w, h, a: rbox(n, [x, y, z], [w, h, .04], gl, .02, rotate=[a, 0, 0])
    a = -math.degrees(math.atan2(.60, .78))
    glass.append(scr("windscreen", 0, 1.775, 2.16, 1.76, .82, a))
    front_a = -math.degrees(math.atan2(.36, .54))
    glass.append(rbox("front_alcove", [0, 2.585, 2.185], [.9, .30, .04], gl, .02, rotate=[front_a, 0, 0]))
    body += frames
    # cab doors
    doors = {}
    door_layers = []
    for sg, t in ((1, "l"), (-1, "r")):
        x = sg * 1.045
        dshell = grp("door", [rbox("leaf", [x, 1.30, 1.55], [.045, 1.62, .84], cr, .02), cut_line("slope", (2.30, 1.36), (1.72, 2.12), cr)])
        dg = grp("win", [rbox("pane", [x + sg * .02, 1.74, 1.58], [.03, .56, .72], gl, .015), cut_line("slope", (2.20, 1.42), (1.70, 2.07), gl)])
        door_layers += [L(f"Steel_door_{t}", [dshell, rbox("handle", [x + sg * .03, 1.33, 1.27], [.035, .05, .16], dk, .015),
                                                rod("arm", (x, 1.52, 2.02), (sg * 1.19, 1.55, 2.06), .022, dk), rbox("mirror", [sg * 1.21, 1.66, 2.07], [.10, .34, .18], dk, .045)], .35, .3),
                        L(f"Clear_glass_door_{t}", [dg], .08, .1)]
        doors[f"door_{t}"] = part([f"Steel_door_{t}", f"Clear_glass_door_{t}"], "hinge", [x, 1.3, 1.97], [0, sg, 0])
    # living-area door
    leaf = [rbox("leaf", [1.162, 1.54, .28], [.045, 1.92, .66], cr, .03), rbox("groove", [1.19, 1.54, .28], [.03, 1.78, .54], cr2, .03, mode="seam", blend=.014),
            rbox("handle", [1.19, 1.42, .06], [.035, .06, .13], grey, .015)]
    dwin = rbox("dwin", [1.188, 2.05, .28], [.03, .46, .34], gl, .05)
    frames.clear()
    step = span("step", .3, .34, .44, -.02, .58, grey, .03, cx=1.05)
    body.append(step)
    wl, wp, wm = wheels([(.93, R, FA), (-.93, R, FA), (.93, R, RA), (-.93, R, RA)], R, .26, "#c9ccd0", "#8c9094", holes=6)
    layers = [L("Steel", body, .35, .25), L("Clear_glass", glass, .08, .1), L("Plastic_lamps", lamps, .25), L("Steel_door_house", leaf, .35, .25), L("Clear_glass_door_house", [dwin], .08, .1), *door_layers, *wl]
    mats = {"Steel": PAINT("steel", hollow=True), "Clear_glass": "clear_glass", "Plastic_lamps": "plastic", "Steel_door_house": PAINT("steel"), "Clear_glass_door_house": "clear_glass",
            "Steel_door_l": PAINT("steel"), "Steel_door_r": PAINT("steel"), "Clear_glass_door_l": "clear_glass", "Clear_glass_door_r": "clear_glass", **wm}
    make("camper_van", "Coach-built camper van: cream living box with teal skirt and sweeping stripes, bed alcove over a sloped cab, awning roll, roof air unit and rails, rear ladder.",
         ["camper", "rv", "motorhome", "caravan"], mats, layers,
         {**wp, **doors, "door_house": part(["Steel_door_house", "Clear_glass_door_house"], "hinge", [1.16, 1.5, .61], [0, 1, 0])}, setting=("road", "camp"))


# ------------------------------------------------------------------ boats: plan almond x round section x sheer curve
def plan(c, a, b, t=0, z0=0, h=4, y=0):
    "pointed-oval prism standing up: half length a, half beam b, moved in (t<0) or out (t>0)"
    R = (a * a + b * b) / (2 * b)
    return [cyl("plan_l", [-(R - b), y, z0], R + t, h, c), cyl("plan_r", [R - b, y, z0], R + t, h, c, mode="intersect")]


class Hull:
    def __init__(s, a, b, yc, ex, ey, ez, sheer, end_rise, z0=0, stern=None, stem=0):
        s.a, s.b, s.yc, s.ex, s.ey, s.ez, s.z0, s.stern, s.stem = a, b, yc, ex, ey, ez, z0, stern, stem
        s.y = sheer; s.R = (a * a + end_rise ** 2) / (2 * end_rise)

    def body(s, n, c, t=0, aft=0):
        kids = [*plan(c, s.a, s.b, t, s.z0), ball("section", [0, s.yc, s.z0], [2 * (s.ex + t), 2 * (s.ey + t), 2 * (s.ez + t)], c, mode="intersect")]
        kids.append(box("bounds", [0, 1, s.z0], [2 * s.b + .2, 6, 2 * s.a + .16], c, mode="intersect", round=0))
        if s.stem:
            r = s.stem + t; e = s.a - s.stem
            kids.append(grp("stems", [box("mid", [0, 1, s.z0], [3, 6, 2 * e], c), box("upper", [0, s.stem + 3, s.z0], [3, 6, 2 * s.a + .2], c),
                                      cyl("round_f", [0, s.stem, s.z0 + e], r, 3, c, axis="x"), cyl("round_a", [0, s.stem, s.z0 - e], r, 3, c, axis="x")], mode="intersect"))
        if s.stern is not None: kids.append(box("transom", [0, 1, s.stern - t + aft + 5], [8, 6, 10], c, mode="intersect", round=0))
        return grp(n, kids)

    def top(s, c, dy=0):
        "cutter: everything above the sheer line moved by dy"
        return cyl("sheer", [0, s.y + s.R, s.z0], s.R - dy, 6, c, axis="x", mode="sub")

    def shell(s, n, out, inside, t):
        inner = s.body("hollow", inside, -t); inner["mode"] = "sub"
        return grp(n, [s.body("outer", out), inner, s.top(inside, -.01)])

    def rail(s, n, c, t, h=.05, lip=.012, dy=0):
        "gunwale: a band under the sheer standing proud of both skins"
        inner = s.body("hollow", c, -t - lip); inner["mode"] = "sub"
        return grp(n, [s.body("outer", c, lip), inner, cyl("under", [0, s.y + s.R, s.z0], s.R + h, 6, c, axis="x", mode="intersect"), s.top(c, dy)])

    def sheer_at(s, z): return s.y + s.R - math.sqrt(s.R ** 2 - (z - s.z0) ** 2)

    def half(s, y, z, t=0):
        "half width of the hull at height y, station z"
        R = (s.a ** 2 + s.b ** 2) / (2 * s.b); u = z - s.z0
        p = math.sqrt(max(0, (R + t) ** 2 - u * u)) - (R - s.b)
        q = 1 - ((y - s.yc) / (s.ey + t)) ** 2 - (u / (s.ez + t)) ** 2
        return max(0, min(p, (s.ex + t) * math.sqrt(max(0, q))))


def paddle(n, grip, throat, tip, w, c, c2, r=.03):
    "shaft from grip to throat, flat blade from throat to tip"
    a, b = grip, tip; d = [q - p for p, q in zip(throat, tip)]; l = math.hypot(*d)
    mid = [(p + q) / 2 for p, q in zip(throat, tip)]
    yaw = math.degrees(math.atan2(d[0], d[2])); pitch = -math.degrees(math.asin(d[1] / l))
    return grp(n, [rod("shaft", grip, [p + q * .15 for p, q in zip(throat, d)], r, c),
                   S("cylinder", "blade", r4(mid), [w, .05, l * 1.06], c2, round=.6, rotate=[round(pitch, 2), round(yaw, 2), 0]),
                   rod("knob", [grip[0] - .06 * d[2] / l, grip[1], grip[2] + .06 * d[0] / l], [grip[0] + .06 * d[2] / l, grip[1], grip[2] - .06 * d[0] / l], r * 1.1, c, round=1)])


# ------------------------------------------------------------------ canoe
def canoe():
    red, inside, wood, pale, dk = "#d2332e", "#b98a52", "#8a5a30", "#d9ae70", "#3a2a1e"
    H = Hull(2.45, .48, .60, .54, .60, 3.3, .45, .30, stem=.46); t = .042
    hull = [H.shell("hull", red, inside, t), H.rail("gunwale", dk, t, .06, .018)]
    wood_ = []
    def cross(n, z, w, dy, c, th=.03):
        y = H.sheer_at(z) - dy; x = H.half(y, z, -t) + .012
        wood_.append(rbox(n, [0, y, z], [2 * x, th, w], c, .012))
        return y, x
    for n, z, w in (("seat_stern", -1.45, .24), ("seat_bow", 1.35, .22)):
        cross(n, z, w, .12, pale)
    for i, z in enumerate((-.62, .12, .78)):
        cross(f"thwart{i}", z, .075, .045, pale)
    for i, s in enumerate((1, -1)):
        z = s * 2.16; y = H.sheer_at(z) - .03
        wood_.append(rbox(f"deck{i}", [0, y, z], [2 * H.half(y, z, -t) + .02, .028, .28], dk, .01))
    g = H.sheer_at(.35) + .008
    oar = paddle("paddle", (-.50, g, .02), (.62, g + .0, .62), (1.06, g - .30, .88), .23, pale, pale, .032)
    layers = [L("Wood", hull, .35), L("Wood_fittings", wood_, .55), L("Wood_paddle", [oar], .5)]
    make("canoe", "Open canoe: thin red round-bottomed shell pointed at both ends with rising sheer, dark gunwales, two seats, three thwarts, end decks and a loose paddle lying across.",
         ["kayak", "river boat", "paddle boat"], {"Wood": PAINT("lumber"), "Wood_fittings": "lumber", "Wood_paddle": "lumber"}, layers,
         {"paddle": part(["Wood_paddle"], "loose")}, setting=("harbour", "camp", "forest"), mount="water")


# ------------------------------------------------------------------ rowboat
def rowboat():
    w1, w2, w3, dk, iron = "#a86c36", "#c18a4c", "#6e431f", "#4a2c16", "#55585c"
    H = Hull(2.25, .73, .76, .76, .75, 2.9, .50, .22, z0=-.38, stern=-1.72); t = .055
    shell = H.shell("hull", w1, w2, t)
    for i, dy in enumerate((.095, .19, .285, .375)):
        shell["children"].append(cyl(f"plank{i}", [0, H.y + H.R, H.z0], H.R + dy, 5, dk, axis="x", mode="seam", blend=.016))
    tr = grp("transom", [H.body("back", w3, -t / 2), H.top(w3), box("thin", [0, .5, -1.69], [3, 2, .07], w3, mode="intersect", round=.01)])
    hull = [shell, tr, H.rail("gunwale", w3, t, .06, .022),
            rod("stem", (0, .30, 1.67), (0, H.sheer_at(1.86) + .06, 1.87), .035, w3),
            rbox("keel", [0, .03, -.25], [.06, .07, 2.6], w3, .02)]
    seats = []
    for n, z, wd in (("stern_bench", -1.45, .42), ("mid_thwart", -.55, .24), ("rower", .2, .24), ("bow_bench", .95, .22)):
        y = H.sheer_at(z) - .17; x = H.half(y, z, -t) + .015
        seats += [rbox(n, [0, y, z], [2 * x, .045, wd], w2, .012), rbox(n + "_post", [0, y / 2 + .02, z], [.07, y - .04, .07], w3, .01)]
    seats.append(rbox("sole", [0, .085, -.3], [.62, .03, 2.0], w3, .01))
    seats.append(rbox("rib", [0, .11, -.3], [.80, .04, .05], w3, .01, repeat=lin(1, 1, 5, 0, 0, .42)))
    locks, oars = [], []
    for s, n in ((1, "l"), (-1, "r")):
        z = -.25; y = H.sheer_at(z); x = H.half(y, z) - .02
        locks += [cyl("pin", [s * x, y + .045, z], .018, .13, iron), grp("fork", [cyl("ring", [0, 0, 0], .06, .035, iron, axis="z"), cyl("gap", [0, 0, 0], .034, .1, iron, axis="z", mode="sub"),
                                                                           box("open", [0, .06, 0], [.06, .08, .1], iron, mode="sub")], at=[s * x, y + .11, z])]
        # one oar lies diagonally across the gunwales, blade out to the front; the other rests inside
        o = paddle("oar_l", (-.48, H.sheer_at(-.3) + .02, -.34), (.98, H.sheer_at(.6) + .0, .62), (1.34, y - .2, .86), .17, w2, w2, .032) if s > 0 else \
            paddle("oar_r", (-.20, H.sheer_at(.95) - .14, .96), (-.40, H.sheer_at(-1.0) + .0, -1.02), (-.50, H.sheer_at(-1.0) + .1, -1.62), .17, w2, w2, .032)
        oars.append(L(f"Wood_oar_{n}", [o], .5))
    layers = [L("Wood", hull, .5), L("Wood_seats", seats, .6), L("Iron_locks", locks, .5, .5), *oars]
    make("rowboat", "Clinker-built wooden rowing boat: overlapping plank lines, pointed stem, flat transom, keel, thick gunwale, benches, iron rowlocks and two oars.",
         ["boat", "row boat", "dinghy", "wooden boat"], {"Wood": {"material": "oak"}, "Wood_seats": "oak", "Iron_locks": "iron", "Wood_oar_l": "lumber", "Wood_oar_r": "lumber"}, layers,
         {"oar_l": part(["Wood_oar_l"], "loose"), "oar_r": part(["Wood_oar_r"], "loose")}, setting=("harbour", "village"), mount="water")


# ------------------------------------------------------------------ raft
def raft():
    yl, yl2, gr, gr2, dk, met = "#f2c11e", "#d9a712", "#8d9296", "#74797e", "#2e3032", "#b9bec2"
    loop = [(0, .50, 1.56), (.40, .45, 1.45), (.66, .36, 1.05), (.72, .34, .30), (.72, .34, -.55), (.66, .35, -1.15), (.42, .38, -1.45), (0, .39, -1.52)]
    full = loop + [(-x, y, z) for x, y, z in loop[-2:0:-1]] + [loop[0], loop[1]]
    tube = [grp("tube", [spl("ring", [(x, y, z, .235) for x, y, z in full], yl)])]
    under = [spl("keel_ring", [(x * .99, y - .17, z * .975, .17) for x, y, z in full], gr)]
    stripe = [spl("rubbing", [(x * 1.305 if abs(x) > .5 else x * 1.30, y - .055, z * 1.135, .035) for x, y, z in full], dk)]
    stripe[0]["points"] = [r4([x + (0 if not x else math.copysign(.225 * abs(x) / .72, x)), y - .07, z + math.copysign(.225 * min(1, abs(z) / 1.4), z), .033]) for x, y, z in full]
    floor = [rbox("floor", [0, .16, -.02], [1.15, .09, 2.55], gr2, .04), rbox("nose_floor", [0, .25, 1.18], [.75, .09, .55], gr2, .04, rotate=[-20, 0, 0])]
    thwarts = []
    for i, z in enumerate((-.72, -.02, .68)):
        thwarts += [cyl(f"thwart{i}", [0, .355, z], .15, 1.10, gr, axis="x", round=.15)]
    rope = [spl("line", [(x + (math.copysign(.15 * min(1, abs(x) / .6), x) if x else 0), y + .205, z + math.copysign(.15 * min(1, abs(z) / 1.4), z), .026) for x, y, z in full], "#3c4043")]
    rings = []
    for x, y, z in (loop[2], loop[3], loop[4], loop[5]):
        rings.append(rbox("patch", [x + .14, y + .19, z], [.12, .06, .16], dk, .025, rotate=[0, 0, -30], mirror="x"))
    valves = [cyl("valve", [.3, .42, -1.71], .045, .07, dk, axis="z", round=.3), cyl("valve2", [-.72, .57, -.15], .045, .05, dk, round=.3)]
    oars = []
    o1 = paddle("oar_l", (.14, .68, -.30), (1.02, .60, .28), (1.45, .24, .60), .24, met, yl, .033)
    o2 = paddle("oar_r", (-.45, .60, .85), (-.90, .60, -.05), (-1.08, .55, -.55), .2, met, dk, .03)
    layers = [L("Rubber", tube + [floor[0], floor[1]] + thwarts, .5), L("Rubber_hull", under + stripe, .6), L("Rope", rope + rings + valves, .8),
              L("Aluminium_oar_l", [o1], .4, .4), L("Aluminium_oar_r", [o2], .4, .4)]
    make("raft", "Inflatable river raft: fat yellow tube loop with raised bow over a grey lower tube, black rubbing strake, three grey inflated thwarts, grab line with patches, two paddles.",
         ["inflatable raft", "rubber boat", "dinghy", "whitewater raft"], {"Rubber": "rubber", "Rubber_hull": "rubber", "Rope": "rope", "Aluminium_oar_l": "aluminium", "Aluminium_oar_r": "aluminium"}, layers,
         {"oar_l": part(["Aluminium_oar_l"], "loose"), "oar_r": part(["Aluminium_oar_r"], "loose")}, setting=("harbour", "camp"), mount="water")


# ------------------------------------------------------------------ speedboat
def speedboat():
    wh, wh2, blue, gr, dk, glc, ch, cush = "#f3f4f2", "#d9dcda", "#1d5fa8", "#5b636b", "#22262a", "#8fc3d6", "#c9ced3", "#e9e2d2"
    A_, B_ = 3.55, 1.16
    def hull(n, c, t=0, keel=True):
        kids = [*plan(c, A_, B_, t, z0=-.55, y=1), box("stern", [0, 1, -.05], [4, 5, 6.3 + 2 * t], c, mode="intersect", round=0),
                # rocker: the keel sweeps up into the bow, the V bottom flares out to the chines
                cyl("rocker", [0, 9.0, -1.6], 9.0 + t, 5, c, axis="x", mode="intersect"),
                box("vee_l", [0, 0, 0], [6, 6, 12], c, rotate=[0, 0, 0], mode="intersect", round=0)]
        kids[-1] = grp("vee", [box("slab", [0, 3 - t, 0], [6, 6, 12], c, rotate=[0, 0, 13])], mode="intersect")
        kids.append(grp("vee2", [box("slab", [0, 3 - t, 0], [6, 6, 12], c, rotate=[0, 0, -13])], mode="intersect"))
        return grp(n, kids)
    sheer = lambda n, c, dy=0, **k: cyl(n, [0, 1.05 + dy - 14, -3.1], 14, 4, c, axis="x", **k)     # deck line, high end cut away below
    top = lambda c, y0, dy=0: cyl("sheer", [0, y0 + dy + 14, -1.0], 14, 4, c, axis="x", mode="sub")
    cockpit = lambda c: rbox("cockpit", [0, 1.15, -1.35], [1.72, 1.2, 2.35], c, .30, mode="sub")
    well = lambda c: rbox("well", [0, 1.35, -3.12], [.9, .9, .72], c, .12, mode="sub")
    Y = 1.16
    main = grp("hull", [hull("outer", wh), top(wh2, Y), cockpit(wh2), well(wh2)])
    def band(n, c, y0, y1, grow):
        inner = hull("core", c, -.05); inner["mode"] = "sub"
        return grp(n, [hull("skin", c, grow), inner, top(c, y1), cyl("under", [0, y0 + 14, -1.0], 14, 4, c, axis="x", mode="intersect"), cockpit(c), well(c)])
    bands = [band("stripe", blue, .72, .94, .012), band("pin", blue, .60, .65, .010), band("rubrail", gr, 1.11, 1.175, .028)]
    deck = [rbox("fore_hatch", [0, 1.215, 1.15], [.55, .05, .55], wh2, .02, rotate=[1, 0, 0]), rbox("hatch_glass", [0, 1.245, 1.15], [.4, .025, .36], dk, .01, rotate=[1, 0, 0]),
            rbox("platform", [0, .62, -3.42], [1.9, .12, .52], wh2, .05), rbox("brace", [0, .5, -3.2], [1.2, .2, .2], wh, .05)]
    seats = []
    for sx in (.48, -.48):
        seats += [rbox("seat", [sx, .72, -.95], [.55, .24, .55], cush, .09), rbox("back", [sx, 1.02, -1.24], [.55, .55, .18], cush, .08, rotate=[-10, 0, 0]),
                  rbox("base", [sx, .56, -.98], [.35, .2, .35], gr, .03)]
    seats += [rbox("bench", [0, .76, -2.3], [1.6, .28, .52], cush, .10), rbox("bench_back", [0, 1.03, -2.58], [1.66, .5, .2], cush, .09)]
    dash = [rbox("dash", [0, 1.12, -.30], [1.74, .28, .30], wh, .08), rbox("dash_face", [.46, 1.14, -.455], [.55, .16, .04], dk, .02)]
    wheel_ = [grp("steer", [cyl("rim", [0, 0, 0], .19, .04, dk, axis="z", round=.6), cyl("hole", [0, 0, 0], .145, .1, dk, axis="z", mode="sub"),
                            box("spoke", [0, 0, 0], [.32, .035, .025], dk), box("spoke2", [0, -.08, 0], [.035, .16, .025], dk), cyl("boss", [0, 0, 0], .05, .06, ch, axis="z", round=.3)],
                  at=[.46, 1.17, -.55], rotate=[-20, 0, 0]), rod("column", (.46, 1.16, -.54), (.46, 1.11, -.40), .03, dk)]
    # windscreen: three raked panes in a chrome frame
    glass, frame = [], []
    def pane(n, a, b, c_, d):     # bottom a->b, top d->c
        mid = [(p + q + r + s) / 4 for p, q, r, s in zip(a, b, c_, d)]
        w = math.dist(a, b); h = math.dist(a, d); yaw = math.degrees(math.atan2(-(b[2] - a[2]), b[0] - a[0]))
        up = [(q + r) / 2 - (p + s) / 2 for p, s, q, r in zip(a, b, d, c_)]
        fwd = up[0] * math.sin(math.radians(yaw)) + up[2] * math.cos(math.radians(yaw))
        tilt = math.degrees(math.atan2(fwd, up[1]))
        glass.append(grp(n, [rbox("g", [0, 0, 0], [w, h, .028], glc, .006, rotate=[round(tilt, 2), 0, 0])], at=r4(mid), rotate=[0, round(yaw, 2), 0]))
        for i, (p, q) in enumerate(((a, b), (d, c_), (a, d), (b, c_))):
            frame.append(rod(f"{n}f{i}", p, q, .03, ch, round=1))
    fl, fr, tl, tr_ = (-.50, 1.19, .12), (.50, 1.19, .12), (-.46, 1.66, -.28), (.46, 1.66, -.28)
    pane("front", fl, fr, tr_, tl)
    for sx in (1, -1):
        a, b, c_, d = (sx * .50, 1.19, .12), (sx * .93, 1.19, -.55), (sx * .86, 1.60, -.82), (sx * .46, 1.66, -.28)
        if sx < 0: a, b, c_, d = b, a, d, c_
        pane("side_l" if sx > 0 else "side_r", a, b, c_, d)
        frame.append(rod("tail", (sx * .93, 1.19, -.55), (sx * 1.0, 1.19, -1.45), .03, ch, round=1))
        frame.append(rod("tail_top", (sx * .86, 1.60, -.82), (sx * 1.0, 1.19, -1.45), .03, ch, round=1))
    # bow rail
    rail = []
    for sx in (1, -1):
        rail += [spl("rail", [(0, 1.50, 2.86, .028), (sx * .42, 1.52, 2.35, .028), (sx * .82, 1.53, 1.45, .028), (sx * 1.02, 1.50, .45, .028)], ch),
                 rod("end", (sx * 1.02, 1.50, .45), (sx * 1.04, 1.14, .25), .028, ch)]
        for x, y, z in ((.42, 1.52, 2.35), (.82, 1.53, 1.45), (1.02, 1.50, .45)):
            rail.append(rod("post", (sx * x, y, z), (sx * x * .93, 1.14, z - .03), .022, ch))
    rail += [rod("bow_post", (0, 1.50, 2.86), (0, 1.14, 2.74), .025, ch), cyl("cleat", [.95, 1.2, -2.6], .03, .28, ch, axis="z", round=1, mirror="x")]
    # outboard: cowl, leg, propeller
    Z = -3.72
    motor = [rbox("cowl", [0, 1.42, Z - .02], [.50, .52, .72], "#4a525b", .22), rbox("cowl_seam", [0, 1.31, Z - .02], [.53, .05, .75], dk, .02), rbox("apron", [0, 1.10, Z + .02], [.36, .22, .5], dk, .09),
             rbox("leg", [0, .68, Z - .02], [.15, .82, .28], "#3a4048", .06), rbox("plate", [0, .50, Z - .08], [.42, .045, .46], dk, .02),
             cyl("gearcase", [0, .27, Z - .03], .10, .46, dk, axis="z", round=1), rbox("skeg", [0, .12, Z + .02], [.035, .2, .18], dk, .015),
             rbox("bracket", [0, .98, -3.53], [.3, .34, .30], dk, .04)]
    prop = [cyl("hub", [0, .27, Z - .30], .055, .14, ch, axis="z", round=.6),
            grp("blades", [ball("blade", [0, .095, 0], [.11, .17, .035], ch, rotate=[0, 30, 0])], at=[0, .27, Z - .31], repeat=rad(3, 0, "z"))]
    layers = [L("Plastic", [main, *bands, *deck], .25), L("Cloth_seats", seats, .8), L("Plastic_dash", dash, .4), L("Clear_glass", glass, .08, .1), L("Aluminium", frame + rail, .25, .7),
              L("Plastic_wheel", wheel_, .4), L("Plastic_motor", motor, .3), L("Aluminium_prop", prop, .3, .7)]
    make("speedboat", "Bowrider motorboat: white deep-V hull with blue stripes and grey rub rail, raked wraparound windscreen, chrome bow rail, cockpit seats, swim platform and a grey outboard motor.",
         ["motorboat", "boat", "powerboat", "motor boat"], {"Plastic": {"material": "plastic", "hollow": True}, "Cloth_seats": "cloth", "Plastic_dash": "plastic", "Clear_glass": "clear_glass",
          "Aluminium": "aluminium", "Plastic_wheel": "plastic", "Plastic_motor": {"material": "plastic", "hollow": True}, "Aluminium_prop": "aluminium"}, layers,
         {"steering_wheel": part(["Plastic_wheel"], "spin", [.46, 1.17, -.55], [0, -.342, .94]), "motor": part(["Plastic_motor"], "hinge", [0, .98, -3.55], [0, 1, 0]),
          "propeller": part(["Aluminium_prop"], "spin", [0, .27, Z - .31], [0, 0, 1], on="motor")}, setting=("harbour",), mount="water")


ORDER = "camper_van canoe excavator golf_cart jet_ski raft rowboat speedboat tank_toy".split()

if __name__ == "__main__":
    for t in (sys.argv[1:] or [n for n in ORDER if n in globals()]):
        globals()[t]()
