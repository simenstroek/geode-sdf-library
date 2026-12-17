"""Japanese interior: ranma transom, tokonoma, kaidan-dansu.
    python tools/designs/ranma_panel.py   -> writes candidates/c01.json for all three"""
import json, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from floor_engawa import sharp, module
from hand_batch4 import cube, rod, layer
from render import ROOT


def group(n, children, **k):
    return {"name": n, "at": [0, 0, 0], **k, "children": children}


def box(n, x0, x1, y0, y1, z0, z1, c, **k):
    r = lambda v: round(v, 4)
    return cube(n, [r((x0 + x1) / 2), r((y0 + y1) / 2), r((z0 + z1) / 2)], [r(x1 - x0), r(y1 - y0), r(z1 - z0)], c, round=0, **k)


def disc(n, x, y, r, z0, z1, c, **k):
    return rod(n, [round(x, 4), round(y, 4), z0], [round(x, 4), round(y, 4), z1], r, c, **k)


def ranma():
    FR, CLOUD, WAVE, CUT = "#8a5f3c", "#c29463", "#ab7a4c", "#946640"
    s = [box("board", -0.91, 0.91, 0, 0.5, -0.05, 0.05, FR),
         box("window", -0.85, 0.85, 0.065, 0.435, -0.1, 0.1, CUT, mode="sub"),
         box("rebate", -0.875, 0.875, 0.04, 0.46, 0.034, 0.1, CUT, mode="sub", mirror="z")]
    for i in range(6):  # seigaiha waves: pierced concentric crests standing on the bottom rail
        x = -0.708 + 0.2833 * i
        d = 0.038 if i % 2 else 0.033
        kids = [disc("o", x, 0.065, 0.153, -d, d, WAVE)]
        for j, (r, add) in enumerate(((0.118, False), (0.087, True), (0.053, False), (0.028, True))):
            kids.append(disc(f"r{j}", x, 0.065, r, -d if add else -0.1, d if add else 0.1, WAVE, **({} if add else {"mode": "sub"})))
        kids.append(box("clip", x - 0.2, x + 0.2, 0.05, 0.4, -0.1, 0.1, WAVE, mode="intersect"))
        s.append(group(f"wave{i}", kids))
    # mist bar tying the clouds to both stiles
    s.append(box("mist", -0.87, 0.87, 0.268, 0.308, -0.024, 0.024, CLOUD))
    for i, (cx, f) in enumerate(((-0.55, 1), (0.02, -1), (0.57, 1))):
        lobes = ((0, 0.362, 0.09), (-0.11 * f, 0.33, 0.066), (0.115 * f, 0.335, 0.062), (0.185 * f, 0.31, 0.04))
        kids = [disc(f"l{j}", cx + dx, y, r, -0.038, 0.038, CLOUD) for j, (dx, y, r) in enumerate(lobes)]
        kids.append(box("base", cx - 0.19, cx + 0.19, 0.268, 0.33, -0.038, 0.038, CLOUD))
        kids.append(box("clip", cx - 0.3, cx + 0.3, 0.268, 0.46, -0.1, 0.1, CLOUD, mode="intersect"))
        s.append(group(f"cloud{i}", kids))
        # carved curls on both faces, and a pierced eye in each large one
        for j, (dx, y, r) in enumerate(lobes[:3]):
            x = cx + dx
            s.append(group(f"curl{i}{j}", [
                disc("o", x, y, r * 0.7, 0.02, 0.07, CUT),
                disc("i", x, y, r * 0.7 - 0.014, 0, 0.1, CUT, mode="sub"),
                box("gap", x, x + f * 0.2, y - 0.2, y, 0, 0.1, CUT, mode="sub")], mode="sub", mirror="z"))
            s.append(disc(f"eye{i}{j}", x, y, r * 0.24, -0.1, 0.1, CUT, mode="sub"))
    return module([("Wood", 0.55, FR, s)])


def tokonoma():
    W, W2, W3, POLE = "#96704a", "#ab8458", "#7d5a3b", "#b89064"
    E, E2, LAC, LAC2, MAT = "#cbb58c", "#bfa87e", "#8a4130", "#a0563d", "#b9a96a"
    P = 0.22  # tokobashira
    w = [box("endpost_l", -0.91, -0.82, 0, 2.4, 0.24, 0.33, W),
         box("endpost_r", 0.82, 0.91, 0, 2.4, 0.24, 0.33, W),
         box("corner_l", -0.865, -0.805, 0, 2.4, -0.31, -0.25, W),
         box("corner_r", 0.805, 0.865, 0, 2.4, -0.31, -0.25, W),
         box("head", -0.91, 0.91, 2.29, 2.4, 0.25, 0.345, W2),
         box("headline", -0.92, 0.92, 2.325, 2.337, 0.335, 0.4, W3, mode="sub"),
         {"name": "tokobashira", "brush": "lathe", "at": [P, 1.2, 0.28], "color": POLE,
          "profile": [[0.076, -1.2], [0.067, -1.05], [0.064, -0.62], [0.07, -0.45], [0.061, -0.3], [0.06, 0.15],
                      [0.066, 0.33], [0.056, 0.48], [0.057, 0.95], [0.053, 1.2]]},
         # otoshigake under the hanging wall
         box("otoshigake", -0.83, P, 1.96, 2.025, 0.255, 0.325, W2),
         box("toko_ita", -0.84, P, 0.095, 0.14, -0.3, 0.265, W2),
         box("waki_ita", P, 0.84, 0, 0.045, -0.3, 0.3, W2),
         box("waki_lip", P, 0.84, 0, 0.065, 0.27, 0.315, W),
         # chigaidana: upper shelf from the post side, lower from the end wall, joined by the ebizuka
         box("shelf_hi", P - 0.01, 0.62, 0.93, 0.962, -0.3, 0.06, W3),
         box("shelf_lo", 0.43, 0.84, 0.71, 0.742, -0.3, 0.06, W3),
         box("ebizuka", 0.508, 0.542, 0.735, 0.94, -0.005, 0.029, W),
         box("fudegaeshi", 0.59, 0.62, 0.95, 0.99, -0.3, 0.06, W),
         disc("fude_roll", 0.6, 0.99, 0.02, -0.3, 0.06, W),
         # tenbukuro: hanging cupboard at the top of the shelf bay
         box("ten_floor", P, 0.84, 1.72, 1.755, -0.3, 0.2, W),
         box("ten_top", P, 0.84, 2.255, 2.3, -0.3, 0.26, W),
         box("ten_body", P, 0.83, 1.75, 2.26, -0.3, 0.13, W3),
         box("ten_jamb_l", P, 0.27, 1.75, 2.26, 0.1, 0.19, W),
         box("ten_jamb_r", 0.79, 0.84, 1.75, 2.26, 0.1, 0.19, W),
         # window frame in the dividing wall
         box("mado_top", P - 0.042, P + 0.042, 0.52, 0.555, -0.17, 0.12, W),
         box("mado_bot", P - 0.042, P + 0.042, 0.2, 0.235, -0.17, 0.12, W),
         box("nageshi_back", -0.84, 0.84, 2.29, 2.36, -0.3, -0.275, W),
         box("zokin", -0.84, P, 0.14, 0.2, -0.3, -0.28, W3)]
    for i, x in enumerate((-0.5, -0.17)):
        w.append(box(f"ita_seam{i}", x - 0.004, x + 0.004, 0.133, 0.15, -0.29, 0.25, W3, mode="sub"))
    for i, z in enumerate((-0.08, 0.04)):
        w.append(rod(f"bar{i}", [P, 0.22, z], [P, 0.53, z], 0.018, POLE))
    # ceiling board, and the exposed frame (shinkabe) on the back and ends
    w.append(box("ceiling", -0.85, 0.85, 2.36, 2.395, -0.3, 0.26, W2))
    for i, x in enumerate((-0.87, P, 0.87)):
        w.append(box(f"bstud{i}", x - 0.04, x + 0.04, 0, 2.4, -0.368, -0.34, W))
    for i, y in enumerate((0.0, 0.82, 1.62, 2.31)):
        w.append(box(f"brail{i}", -0.91, 0.91, y, y + 0.09, -0.362, -0.34, W2))
        for k, (x0, x1) in enumerate(((-0.903, -0.88), (0.88, 0.903))):
            w.append(box(f"srail{i}{k}", x0, x1, y, y + 0.09, -0.35, 0.25, W2))
    p = [box("back", -0.89, 0.89, 0, 2.39, -0.35, -0.29, E),
         box("side_l", -0.89, -0.83, 0, 2.39, -0.3, 0.26, E),
         box("side_r", 0.83, 0.89, 0, 2.39, -0.3, 0.26, E),
         box("divide", P - 0.028, P + 0.028, 0, 2.39, -0.3, 0.27, E2),
         box("mado", P - 0.1, P + 0.1, 0.22, 0.54, -0.155, 0.105, E2, mode="sub"),
         box("hanging", -0.84, P, 2.015, 2.3, 0.255, 0.3, E)]
    a = [box("gamachi", -0.83, P - 0.05, 0, 0.14, 0.24, 0.335, LAC),
         box("gamachi_line", -0.9, 0.3, 0.035, 0.047, 0.325, 0.4, LAC2, mode="sub")]
    for i, (x0, x1, z) in enumerate(((0.265, 0.545, 0.165), (0.515, 0.795, 0.148))):
        a.append(box(f"door{i}", x0, x1, 1.752, 2.258, 0.12, z, "#cdb98c"))
        a.append(box(f"door_l{i}", x0, x0 + 0.018, 1.75, 2.26, 0.12, z + 0.006, LAC))
        a.append(box(f"door_r{i}", x1 - 0.018, x1, 1.75, 2.26, 0.12, z + 0.006, LAC))
        hx = x1 - 0.06 if i == 0 else x0 + 0.06
        a.append(disc(f"hiki{i}", hx, 1.96, 0.028, z - 0.004, z + 0.008, LAC))
        a.append(disc(f"hiki_cut{i}", hx, 1.96, 0.016, z, z + 0.05, LAC2, mode="sub"))
    return module([("Wood", 0.5, W, w), ("Plaster", 0.95, E, p), ("Accent", 0.3, LAC, a)])


def tansu():
    W, FACE, TREAD, SEAM, IRON, IRON2 = "#8e603c", "#ac7a4d", "#bd8f60", "#6d4a30", "#6c6863", "#85807a"
    S, RISE, F = 1 / 3, 0.4, 0.4
    w, m = [], []
    for i in range(6):
        x = -1 + S * i
        top = RISE * (i + 1)
        w.append(box(f"col{i}", x, x + S + 0.002, 0, top - 0.02, -0.39, F - 0.01, W))
        w.append(box(f"tread{i}", x - (0.015 if i else 0), x + S + 0.002, top - 0.048, top, -0.4, F + 0.012, TREAD))
        m.append(box(f"nose{i}", x - (0.02 if i else 0.005), x + 0.05, top - 0.055, top + 0.005, F - 0.05, F + 0.018, IRON))
        m[-1] = group(f"nose{i}", [m[-1], box("in", x + 0.008, x + 0.2, top - 0.043, top - 0.006, F - 0.2, F + 0.008, IRON, mode="sub")])

    def pull(n, x, y, z, big=True):
        r = 0.05 if big else 0.036
        m.append(box(f"plate{n}", x - r * 1.25, x + r * 1.25, y - 0.022, y + 0.032, z - 0.006, z + 0.007, IRON))
        m.append(group(f"ring{n}", [disc("o", x, y + 0.008, r, z + 0.004, z + 0.026, IRON2),
                                    disc("i", x, y + 0.008, r - 0.018, z - 0.05, z + 0.08, IRON2, mode="sub"),
                                    box("low", x - 0.1, x + 0.1, y - 0.1, y + 0.012, z - 0.05, z + 0.08, IRON2, mode="intersect")]))
        m.append(disc(f"eyeL{n}", x - r + 0.009, y + 0.012, 0.014, z, z + 0.028, IRON))
        m.append(disc(f"eyeR{n}", x + r - 0.009, y + 0.012, 0.014, z, z + 0.028, IRON))

    def opening(n, x0, x1, y0, y1):  # the hole in the carcass, inside the frame members
        w.append(box(f"open{n}", x0 + 0.028, x1 - 0.028, y0 + 0.028, y1 - 0.065, F - 0.07, F + 0.1, SEAM, mode="sub"))
        return x0 + 0.028, x1 - 0.028, y0 + 0.028, y1 - 0.065

    def drawer(n, x0, x1, y0, y1, lock=False, corners=False):
        a, b, c, d = opening(n, x0, x1, y0, y1)
        w.append(box(f"dr{n}", a + 0.01, b - 0.01, c + 0.008, d - 0.01, F - 0.09, F - 0.012, FACE))
        z, cx, cy = F - 0.012, (a + b) / 2, (c + d) / 2
        if b - a > 0.45:
            for k, px in enumerate((a + (b - a) * 0.22, b - (b - a) * 0.22)):
                pull(f"{n}_{k}", px, cy - 0.01, z)
        else:
            pull(f"{n}", cx, cy - (0.045 if lock else 0.01), z, big=False)
        if lock:
            m.append(box(f"lock{n}", cx - 0.035, cx + 0.035, d - 0.085, d - 0.015, z - 0.006, z + 0.008, IRON))
            m.append(disc(f"key{n}", cx, d - 0.044, 0.01, z, z + 0.05, IRON, mode="sub"))
            m.append(box(f"slot{n}", cx - 0.004, cx + 0.004, d - 0.072, d - 0.044, z, z + 0.05, IRON, mode="sub"))
        if corners:
            for sx, ex in ((1, a + 0.01), (-1, b - 0.01)):
                for sy, ey in ((1, c + 0.008), (-1, d - 0.01)):
                    k = f"{n}{sx + 1}{sy + 1}"
                    m.append(box(f"ch{k}", *sorted((ex, ex + sx * 0.085)), *sorted((ey, ey + sy * 0.028)), z - 0.006, z + 0.006, IRON))
                    m.append(box(f"cv{k}", *sorted((ex, ex + sx * 0.028)), *sorted((ey, ey + sy * 0.085)), z - 0.006, z + 0.006, IRON))

    def sliding(n, x0, x1, y0, y1):
        a, b, c, d = opening(n, x0, x1, y0, y1)
        mid = (a + b) / 2
        for k, (p0, p1, z) in enumerate(((a, mid + 0.02, F - 0.038), (mid - 0.02, b, F - 0.012))):
            w.append(box(f"door{n}{k}", p0, p1, c - 0.004, d + 0.004, F - 0.09, z, FACE))
            w.append(box(f"field{n}{k}", p0 + 0.045, p1 - 0.045, c + 0.045, d - 0.045, z - 0.012, z + 0.05, "#9a6b43", mode="sub"))
            hx = p0 + 0.024 if k == 0 else p1 - 0.024
            hy = (c + d) / 2
            m.append(disc(f"cup{n}{k}", hx, hy, 0.034, z - 0.006, z + 0.008, IRON2))
            m.append(disc(f"cupc{n}{k}", hx, hy, 0.019, z - 0.002, z + 0.05, IRON, mode="sub"))

    drawer("a", -1, -S, 0, 0.4, corners=True)
    drawer("b", -S, S, 0, 0.4, lock=True)
    drawer("c", S, 1, 0, 0.4, corners=True)
    drawer("d", -2 * S, 0, 0.4, 0.8, corners=True)
    drawer("e", 0, S, 0.4, 0.8, lock=True)
    sliding("f", S, 1, 0.4, 1.2)
    drawer("g", -S, S, 0.8, 1.035)
    drawer("h", -S, S, 0.97, 1.2)
    drawer("i", 0, S, 1.2, 1.6, lock=True)
    drawer("j", S, 1, 1.2, 1.6, corners=True)
    drawer("k", S, 2 * S, 1.6, 2.0, lock=True)
    sliding("l", 2 * S, 1, 1.6, 2.4)
    # the chest is two stacked halves: a shadow joint all round
    w.append(group("split", [box("s", -1.1, 1.1, 1.193, 1.207, -0.5, 0.5, SEAM),
                             box("core", -1.1, 0.982, 1.1, 1.3, -0.372, 0.382, SEAM, mode="sub")], mode="sub"))
    # back: board joints between the step boxes; end: framed panel and carrying irons
    for i in range(1, 6):
        x = -1 + S * i
        w.append(box(f"bseam{i}", x - 0.006, x + 0.006, -0.1, RISE * i - 0.02, -0.45, -0.378, SEAM, mode="sub"))
    for i in range(1, 6):
        x = -1 + S * i
        w.append(box(f"brail{i}", x, 1.002, RISE * i - 0.075, RISE * i - 0.063, -0.45, -0.38, SEAM, mode="sub"))
    for k, (y0, y1) in enumerate(((0.07, 1.13), (1.27, 2.31))):
        w.append(box(f"end{k}", 0.99, 1.1, y0, y1, -0.32, 0.32, "#9a6b43", mode="sub"))
        hy = y1 - 0.28
        m.append(box(f"hplate{k}", 0.982, 0.999, hy - 0.035, hy + 0.035, -0.14, 0.14, IRON))
        m.append(group(f"handle{k}", [
            box("bar", 0.995, 1.022, hy - 0.11, hy - 0.085, -0.11, 0.11, IRON2),
            box("armf", 0.99, 1.022, hy - 0.11, hy + 0.012, 0.085, 0.11, IRON2),
            box("armb", 0.99, 1.022, hy - 0.11, hy + 0.012, -0.11, -0.085, IRON2)]))
    for k, z in enumerate((F - 0.012, -0.378)):
        m.append(box(f"foot{k}", 0.94, 1.008, -0.0, 0.07, z - 0.04, z + 0.018, IRON))
    return {"layers": [layer("Wood", [sharp(s) for s in w], 0.45), layer("Metal", [sharp(s) for s in m], 0.4)]}


if __name__ == "__main__":
    for name, make in (("ranma_panel", ranma), ("tokonoma", tokonoma), ("stair_tansu", tansu)):
        (ROOT / "japanese/architecture/interior" / name / "candidates/c01.json").write_text(json.dumps(make(), indent=1))
