"""Hand-made c11 candidates for the last five Roman types: millstone, temple bay, city gate, nymphaeum, well-head."""
import math
from hand_batch4 import cube, rod, ball, layer
from hand_batch5 import courses
from hand_batch6 import arch_ring, opening
from hand_batch10 import run
from hand_batch11 import around, around_point, ring


def lathe(n, y, profile, c, **k):
    return {"name": n, "brush": "lathe", "at": [0, y, 0], "color": c, "profile": profile, **k}


def mill():
    s, t, d = "#77726a", "#8b867c", "#655f56"
    w = [rod("bed", [0, 0, 0], [0, 0.16, 0], 0.82, d, round=0.3), rod("trough", [0, 0.16, 0], [0, 0.34, 0], 0.76, s, round=0.15),
         ring("trough_cut", 0.24, 0.5, 0.68, 0.56, d, mode="sub"),
         lathe("meta", 0.62, [[0.54, -0.32], [0.47, -0.05], [0.34, 0.2], [0.2, 0.38]], s),
         lathe("catillus", 1.3, [[0.56, -0.5], [0.46, -0.3], [0.31, -0.05], [0.29, 0.02], [0.33, 0.12], [0.48, 0.36], [0.56, 0.5]], t),
         lathe("hopper", 1.66, [[0.1, -0.24], [0.2, -0.08], [0.46, 0.14], [0.5, 0.2]], d, mode="sub"),
         ring("lip", 1.74, 1.84, 0.6, 0.48, s), ring("skirt", 0.79, 0.9, 0.6, 0.45, s), ring("waist", 1.22, 1.38, 0.37, 0.24, d),
         rod("spindle", [0, 1.3, 0], [0, 1.9, 0], 0.055, "#4f4a43"), ball("spindle_cap", [0, 1.91, 0], [0.16, 0.1, 0.16], d)]
    for side in (-1, 1):  # beam sockets in raised lugs at the waist
        k = int(side > 0)
        w += [cube(f"lug{k}", [side * 0.38, 1.3, 0], [0.24, 0.34, 0.4], t, round=0.15), cube(f"socket{k}", [side * 0.5, 1.3, 0], [0.24, 0.16, 0.18], d, mode="sub", round=0.05),
              cube(f"lug_f{k}", [0, 1.3, side * 0.34], [0.26, 0.26, 0.14], t, round=0.25), cube(f"socket_f{k}", [0, 1.3, side * 0.42], [0.09, 0.09, 0.14], d, mode="sub", round=0.1)]
    for i, a, p in around(12, 0.76, 0.25):
        w.append(cube(f"notch{i}", p, [0.14, 0.1, 0.1], d, rotate=[0, a, 0], mode="sub", round=0.2))
    return {"layers": [layer("Stone", w, 0.95)]}


def temple():
    s, t, m, n = "#b4a892", "#c9bea7", "#e2ded3", "#d1ccbf"
    stone = [cube("step0", [0, 0.11, 0], [4.4, 0.22, 2.2], s, round=0.06), cube("step1", [0, 0.31, -0.08], [4.1, 0.2, 1.9], t, round=0.06),
             cube("step2", [0, 0.5, -0.16], [3.8, 0.2, 1.6], s, round=0.06)]
    for x in (-1.1, 0, 1.1):
        stone.append(cube(f"joint{int(x * 10)}", [x, 0.45, 0], [0.025, 0.7, 3], s, mode="sub", round=0))
    z, x0 = -0.16, 1.4
    marble = [cube("base_sq", [x0, 0.68, z], [0.82, 0.16, 0.82], n, mirror="x", round=0.08),
              rod("torus_low", [x0, 0.75, z], [x0, 0.9, z], 0.39, m, mirror="x", round=0.85), rod("scotia", [x0, 0.88, z], [x0, 0.96, z], 0.31, n, mirror="x"),
              rod("torus_up", [x0, 0.94, z], [x0, 1.05, z], 0.35, m, mirror="x", round=0.85),
              {"name": "shaft", "brush": "lathe", "at": [x0, 2.9, z], "color": m, "mirror": "x", "profile": [[0.3, -1.88], [0.297, -0.7], [0.275, 0.6], [0.245, 1.88]]}]
    flutes = {"name": "flutes", "at": [0, 0, 0], "mirror": "x", "mode": "sub", "children": []}
    for i in range(18):
        a = math.radians(20 * i)
        p = lambda r, y: [round(x0 + r * math.sin(a), 4), y, round(z + r * math.cos(a), 4)]
        flutes["children"].append(rod(f"fl{i}", p(0.325, 1.2), p(0.272, 4.6), 0.04, n, round=1))
    marble += [flutes, rod("astragal", [x0, 4.76, z], [x0, 4.85, z], 0.29, m, mirror="x", round=0.8),
               {"name": "bell", "brush": "lathe", "at": [x0, 5.12, z], "color": n, "mirror": "x", "profile": [[0.245, -0.3], [0.255, 0.0], [0.33, 0.24]]}]
    leaves = {"name": "leaves", "at": [x0, 0, z], "mirror": "x", "children": []}  # acanthus: two rows of curled tongues
    for row, (y0, h, count, off) in enumerate(((4.85, 0.26, 10, 0), (4.95, 0.38, 10, 18))):
        for i in range(count):
            a = 360 * i / count + off
            leaves["children"].append({"name": f"leaf{row}_{i}", "points": [around_point(0.255, a, y0) + [0.045], around_point(0.3, a, y0 + h * 0.6) + [0.05], around_point(0.37, a, y0 + h) + [0.038], around_point(0.41, a, y0 + h - 0.07) + [0.022]], "curvature": 1, "spline_behavior": "smooth", "color": m, "blend": 0.02})
    for sx in (-1, 1):
        for sz in (-1, 1):
            pts = [[sx * 0.14, 5.14, sz * 0.14, 0.035], [sx * 0.27, 5.32, sz * 0.27, 0.042], [sx * 0.34, 5.34, sz * 0.34, 0.038], [sx * 0.35, 5.26, sz * 0.35, 0.03], [sx * 0.3, 5.25, sz * 0.3, 0.025]]
            leaves["children"].append({"name": f"volute{sx}{sz}", "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": m})
    marble += [leaves, cube("abacus", [x0, 5.42, z], [0.82, 0.12, 0.82], m, mirror="x", round=0.1),
               cube("architrave", [0, 5.66, z], [3.8, 0.36, 0.6], m, round=0.03), cube("fascia", [0, 5.72, z], [3.8, 0.14, 0.66], n, round=0.1),
               cube("taenia", [0, 5.87, z], [3.84, 0.08, 0.72], m, round=0.3), cube("frieze", [0, 6.07, z], [3.8, 0.34, 0.56], n, round=0.02),
               cube("bed", [0, 6.27, z], [3.88, 0.08, 0.76], m, round=0.3), cube("corona", [0, 6.47, z], [4.1, 0.16, 1.0], m, round=0.15),
               cube("sima", [0, 6.6, z], [4.04, 0.11, 0.94], n, round=0.45)]
    for i in range(19):
        marble.append(cube(f"dentil{i}", [round(-1.8 + 0.2 * i, 2), 6.36, z], [0.11, 0.12, 0.88], m, round=0.1))
    for i in range(5):  # rosettes on the frieze
        x = round(-1.4 + 0.7 * i, 2)
        marble.append(rod(f"rosette{i}", [x, 6.07, z + 0.27], [x, 6.07, z + 0.31], 0.12, m, round=0.4))
        marble.append(ball(f"rosette_c{i}", [x, 6.07, z + 0.32], [0.09, 0.09, 0.06], n))
    return {"layers": [layer("Stone", stone, 0.85), layer("Marble", marble, 0.35)]}


def gate():
    s, t, u = "#b7ac94", "#c8bea6", "#d8cfba"
    w = [cube("tower", [4, 4.0, 0], [4, 8.0, 5], s, mirror="x", round=0.005), cube("curtain", [0, 3.6, -0.2], [4.2, 7.2, 3.8], s, round=0.005)]
    w += [c for c in courses(12, 7.2, 2.5, s, step=0.6, brick=1.3) if c["name"].startswith("bed")]
    w += [cube("bed_c", [0, y, 1.7], [4.2, 0.03, 0.06], s, mode="sub", round=0) for y in (0.6, 1.2, 1.8, 2.4, 3.0)]
    for k in range(12):
        for j in range(10):
            x = -5.6 + 1.2 * j + (0.6 if k % 2 else 0)
            if 2.1 < abs(x) < 5.8:
                w.append(cube(f"head{k}_{j}", [round(x, 2), 0.3 + 0.6 * k, 2.5], [0.03, 0.6, 0.06], s, mode="sub", round=0))
    w += opening("pass", 0, -0.2, 3.25, 1.75, s)
    w += arch_ring("vous", 0, 3.25, 1.7, 1.75, 0.55, 0.3, 13, t, u)
    w += [cube("impost", [2.0, 3.24, 1.62], [0.8, 0.22, 0.42], u, mirror="x", round=0.2),
          cube("tplinth", [4, 0.3, 0], [4.3, 0.6, 5.3], t, mirror="x", round=0.04), cube("tplinth_cap", [4, 0.65, 0], [4.18, 0.12, 5.18], u, mirror="x", round=0.3),
          cube("tstring", [4, 4.95, 0], [4.24, 0.22, 5.24], u, mirror="x", round=0.2),
          cube("tcorn_bed", [4, 7.8, 0], [4.24, 0.16, 5.24], t, mirror="x", round=0.3), cube("tcorn", [4, 8.0, 0], [4.5, 0.26, 5.5], u, mirror="x", round=0.12),
          cube("wcorn", [0, 7.15, -0.1], [4.0, 0.22, 4.3], u, round=0.15), cube("wstring", [0, 5.9, 1.72], [4.0, 0.18, 0.22], t, round=0.2),
          cube("parapet", [0, 7.6, 1.6], [4.0, 0.7, 0.35], s, round=0.02)]
    for x in (-1.2, 0, 1.2):
        w.append(cube(f"wmerlon{int(x * 10)}", [x, 8.2, 1.6], [0.7, 0.55, 0.42], t, round=0.08))
    for x in (2.55, 4.0, 5.45):
        for z in (2.3, -2.3):
            w.append(cube(f"merlon{int(x * 100)}{int(z > 0)}", [x, 8.45, z], [0.8, 0.65, 0.5], t, mirror="x", round=0.08))
    for z in (-0.75, 0.75):
        w.append(cube(f"merlon_side{int(z > 0)}", [5.8, 8.45, z], [0.5, 0.65, 0.8], t, mirror="x", round=0.08))
    for y in (3.2, 6.35):  # arched windows in the towers
        k = int(y * 10)
        for x in (3.3, 4.7):
            n = f"{k}_{int(x * 10)}"
            w += [cube("win" + n, [x, y, 2.5], [0.55, 0.8, 0.9], "#8a8170", mirror="x", mode="sub", round=0.02),
                  rod("wina" + n, [x, y + 0.4, 2.05], [x, y + 0.4, 3.0], 0.275, "#8a8170", mirror="x", mode="sub"),
                  cube("winsill" + n, [x, y - 0.46, 2.52], [0.82, 0.14, 0.24], u, mirror="x", round=0.2)]
            for side in (-1, 1):
                ringw = arch_ring(f"wr{n}{int(side > 0)}", side * x, y + 0.4, 2.48, 0.275, 0.2, 0.12, 5, t, u)
                w += ringw
    return {"layers": [layer("Stone", w, 0.85)]}


def nymphaeum():
    br, br2, m, n = "#94482e", "#a9593b", "#e2ded3", "#d1ccbf"
    brick = [cube("wall", [0, 2.0, -0.55], [4.0, 4.0, 1.1], br, round=0.005), *courses(4, 4, 0.0, br, step=0.2, brick=0.5)]
    niche = [cube("niche", [0, 1.75, 0], [2.0, 1.9, 1.7], br, mode="sub", round=0), ]
    cut = {"name": "apse", "at": [0, 0, 0], "mode": "sub", "children": [
        rod("apse_cyl", [0, 0.8, 0], [0, 2.7, 0], 1.0, "#7f3a25"), ball("apse_dome", [0, 2.7, 0], 2.0, "#7f3a25")]}
    brick.append(cut)
    marble = [{"name": "shell", "at": [0, 0, 0], "children": [
        ball("sh_o", [0, 2.7, 0], 2.04, n), ball("sh_i", [0, 2.7, 0], 1.84, n, mode="sub"),
        cube("sh_keep", [0, 3.3, -0.62], [2.2, 1.2, 1.2], n, mode="intersect", round=0)]}]
    for i in range(9):  # scallop flutes radiating from the springing
        a = math.radians(10 + 20 * i)
        marble.append({"name": f"flute{i}", "points": [[0, 2.72, -0.95, 0.03], [round(0.55 * math.cos(a), 3), round(2.7 + 0.55 * math.sin(a), 3), -0.76, 0.055], [round(0.93 * math.cos(a), 3), round(2.7 + 0.93 * math.sin(a), 3), -0.25, 0.04]], "curvature": 1, "spline_behavior": "smooth", "color": m, "blend": 0.03})
    marble += arch_ring("frame", 0, 2.7, 0.02, 1.0, 0.24, 0.14, 11, m, n)
    marble += [cube("impost", [1.16, 2.68, 0.08], [0.42, 0.14, 0.24], m, mirror="x", round=0.3),
               cube("jamb", [1.1, 1.75, 0.03], [0.2, 1.8, 0.14], n, mirror="x", round=0.15),
               cube("niche_sill", [0, 0.82, 0.06], [2.5, 0.16, 0.34], m, round=0.25),
               cube("ped", [1.55, 0.5, 0.3], [0.5, 1.0, 0.5], n, mirror="x", round=0.04),
               cube("ped_cap", [1.55, 1.04, 0.3], [0.62, 0.12, 0.62], m, mirror="x", round=0.3),
               rod("torus", [1.55, 1.08, 0.3], [1.55, 1.22, 0.3], 0.22, m, mirror="x", round=0.8),
               {"name": "column", "brush": "lathe", "at": [1.55, 2.2, 0.3], "color": m, "mirror": "x", "profile": [[0.16, -1.02], [0.158, -0.3], [0.145, 0.4], [0.128, 1.02]]},
               rod("neck", [1.55, 3.18, 0.3], [1.55, 3.24, 0.3], 0.16, m, mirror="x", round=0.8),
               {"name": "cap", "brush": "lathe", "at": [1.55, 3.34, 0.3], "color": n, "mirror": "x", "profile": [[0.135, -0.1], [0.15, -0.03], [0.24, 0.05], [0.23, 0.09]]},
               cube("abacus", [1.55, 3.48, 0.3], [0.52, 0.1, 0.52], m, mirror="x", round=0.1),
               cube("arch_block", [1.55, 3.64, 0.22], [0.46, 0.22, 0.56], n, mirror="x", round=0.04),
               cube("entab", [0, 3.82, 0.08], [4.1, 0.16, 0.34], m, round=0.1), cube("cornice", [0, 3.99, 0.15], [4.2, 0.18, 0.6], n, round=0.15),
               cube("sima", [0, 4.11, 0.1], [4.14, 0.08, 0.5], m, round=0.45),
               cube("tank", [0, 0.3, 0.5], [2.3, 0.6, 1.0], n, round=0.05), cube("tank_rim", [0, 0.62, 0.5], [2.46, 0.12, 1.14], m, round=0.4),
               cube("tank_cut", [0, 0.65, 0.5], [2.05, 0.6, 0.76], n, mode="sub", round=0.05),
               cube("tank_foot", [0, 0.08, 0.5], [2.46, 0.16, 1.14], m, round=0.25)]
    for x in (-0.6, 0, 0.6):
        marble.append(cube(f"tpanel{int(x * 10)}", [x, 0.33, 1.0], [0.46, 0.26, 0.07], m, mode="sub", round=0.15))
    marble += [rod("spout_disc", [0, 1.25, -1.0], [0, 1.25, -0.9], 0.19, m, round=0.3), rod("spout", [0, 1.22, -0.95], [0, 1.18, -0.74], 0.06, n, round=0.4)]
    for i in range(16):
        marble.append(cube(f"dentil{i}", [round(-1.875 + 0.25 * i, 3), 3.9, 0.27], [0.12, 0.1, 0.14], m, round=0.1))
    return {"layers": [layer("Brick", brick, 0.9), layer("Marble", marble, 0.35)]}


def puteal():
    s, t, u = "#c2b7a0", "#d4cbb5", "#e0d8c5"
    w = [rod("step", [0, 0, 0], [0, 0.09, 0], 0.6, s, round=0.3), rod("base", [0, 0.09, 0], [0, 0.17, 0], 0.54, t, round=0.6),
         rod("drum", [0, 0.12, 0], [0, 0.86, 0], 0.43, s, round=0.005),
         rod("low_bead", [0, 0.17, 0], [0, 0.23, 0], 0.475, u, round=0.8), rod("high_bead", [0, 0.71, 0], [0, 0.76, 0], 0.465, u, round=0.8),
         rod("rim_bed", [0, 0.77, 0], [0, 0.82, 0], 0.48, t, round=0.3), rod("rim", [0, 0.82, 0], [0, 0.93, 0], 0.51, u, round=0.3)]
    for i, a, p in around(14, 0.445, 0.47):  # fluted drum
        w.append({"name": f"flute{i}", "brush": "cylinder", "from": around_point(0.46, a, 0.3), "to": around_point(0.46, a, 0.64), "radius": 0.06, "color": t, "mode": "sub", "round": 1})
    for i, a, p in around(14, 0.49, 0.77):
        w.append(cube(f"dentil{i}", p, [0.1, 0.06, 0.08], u, rotate=[0, a, 0], round=0.2))
    w.append(rod("shaft", [0, 0.05, 0], [0, 1.2, 0], 0.32, "#6f6758", mode="sub"))
    w.append(ring("rim_mould", 0.91, 0.96, 0.43, 0.37, t))
    for i, a in enumerate((25, 62, 205)):  # rope wear
        w.append({"name": f"groove{i}", "brush": "cylinder", "from": around_point(0.26, a, 0.95), "to": around_point(0.56, a, 0.92), "radius": 0.028, "color": s, "mode": "sub", "round": 1})
    return {"layers": [layer("Stone", w, 0.8)]}


if __name__ == "__main__":
    run({"props/town/millstone_mola": mill, "architecture/temple/temple_bay": temple, "architecture/town/city_gate": gate,
         "architecture/town/nymphaeum_niche": nymphaeum, "props/town/puteal": puteal})
