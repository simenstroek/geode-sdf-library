"""Hand-made c11 candidates for batch 11: mausoleum drum, peristyle bay, fountain basin."""
import json, math
from hand_batch4 import cube, rod, ball, layer
from hand_batch10 import run


def around(n, r, y):
    """n points on a circle of radius r at height y, with the yaw in degrees that faces outward."""
    for i in range(n):
        a = 360 * i / n
        yield i, a, [round(r * math.sin(math.radians(a)), 4), y, round(r * math.cos(math.radians(a)), 4)]


def ring(n, y0, y1, r_out, r_in, c, **k):
    return {"name": n, "at": [0, 0, 0], **k, "children": [rod(n + "_o", [0, y0, 0], [0, y1, 0], r_out, c), rod(n + "_i", [0, y0 - 1, 0], [0, y1 + 1, 0], r_in, c, mode="sub")]}


def mausoleum():
    s, t, u, co = "#c2b7a0", "#d3c9b3", "#e0d8c4", "#9a9384"
    w = [cube("base", [0, 1.0, 0], [8, 2.0, 8], s, round=0.005)]
    for k in range(1, 4):
        y = 0.5 * k
        for side, at, size in (("z", [0, y, 4.0], [8.2, 0.04, 0.08]), ("x", [4.0, y, 0], [0.08, 0.04, 8.2])):
            w.append(cube(f"bed{side}{k}", at, size, s, mode="sub", mirror=side, round=0))
    for k in range(4):
        y = 0.25 + 0.5 * k
        for j in range(8):
            v = -3.5 + j + (0.5 if k % 2 else 0)
            if abs(v) < 3.6:
                w.append(cube(f"hz{k}_{j}", [v, y, 4.0], [0.04, 0.5, 0.08], s, mode="sub", mirror="z", round=0))
                w.append(cube(f"hx{k}_{j}", [4.0, y, v], [0.08, 0.5, 0.04], s, mode="sub", mirror="x", round=0))
    w += [cube("plinth", [0, 0.16, 0], [8.4, 0.32, 8.4], t, round=0.08),
          cube("base_bed", [0, 1.9, 0], [8.2, 0.14, 8.2], t, round=0.3), cube("base_cornice", [0, 2.06, 0], [8.5, 0.22, 8.5], u, round=0.12)]
    for x in (-3.85, 3.85):
        for z in (-3.85, 3.85):
            w.append(cube(f"quoin{int(x > 0)}{int(z > 0)}", [x, 1.05, z], [0.55, 1.75, 0.55], t, round=0.05))
    w += [rod("drum", [0, 2.0, 0], [0, 5.0, 0], 3.0, s, round=0.01), rod("drum_base", [0, 2.15, 0], [0, 2.45, 0], 3.14, t, round=0.2),
          rod("drum_torus", [0, 2.45, 0], [0, 2.62, 0], 3.09, u, round=0.8)]
    for k, y in enumerate((3.0, 3.45, 3.9)):
        w.append(ring(f"course{k}", y - 0.02, y + 0.02, 3.2, 2.955, s, mode="sub"))
        for i, a, p in around(20, 3.0, y - 0.225):
            if i % 2 == k % 2:
                w.append(cube(f"joint{k}_{i}", p, [0.04, 0.45, 0.1], s, rotate=[0, a, 0], mode="sub", round=0))
    w += [ring("frieze_bed", 4.3, 4.42, 3.1, 2.9, u), ring("frieze_top", 4.82, 4.92, 3.1, 2.9, u)]
    for i, a, p in around(16, 3.03, 4.62):  # garland swags: boss and pendant drops
        w.append(ball(f"boss{i}", p, [0.22, 0.22, 0.22], t))
        b = math.radians(a + 11.25)
        pts = []
        for j, (da, dy) in enumerate(((0, 0.04), (5, -0.09), (11.25, -0.14), (17.5, -0.09), (22.5, 0.04))):
            r = math.radians(a + da)
            pts.append([round(3.03 * math.sin(r), 4), round(4.64 + dy, 4), round(3.03 * math.cos(r), 4), 0.055 if j in (0, 4) else 0.08])
        w.append({"name": f"swag{i}", "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": t})
    for i, a, p in around(48, 3.12, 5.02):
        w.append(cube(f"dentil{i}", p, [0.2, 0.18, 0.26], t, rotate=[0, a, 0], round=0.1))
    w += [rod("corn_bed", [0, 4.92, 0], [0, 5.02, 0], 3.08, u, round=0.2), rod("cornice", [0, 5.1, 0], [0, 5.36, 0], 3.34, u, round=0.15),
          rod("sima", [0, 5.34, 0], [0, 5.44, 0], 3.24, t, round=0.4), rod("attic", [0, 5.4, 0], [0, 5.75, 0], 2.85, s, round=0.05)]
    parapet = [rod("par_o", [0, 5.68, 0], [0, 6.22, 0], 2.86, t, round=0.05), rod("par_i", [0, 5.0, 0], [0, 7.0, 0], 2.55, t, mode="sub")]
    parapet += [cube(f"crenel{i}", at, [0.34, 0.34, 0.8], t, rotate=[0, a, 0], mode="sub", round=0.05) for i, a, at in around(14, 2.7, 6.22)]
    w.append({"name": "parapet", "at": [0, 0, 0], "children": parapet})
    door = [cube("door_frame", [0, 3.05, 2.96], [1.5, 2.1, 0.34], t, round=0.05), cube("door_hole", [0, 2.95, 3.0], [0.9, 1.7, 0.7], co, mode="sub", round=0.01),
            cube("door_back", [0, 2.95, 2.66], [0.95, 1.75, 0.1], "#6f695d", round=0.02), cube("lintel", [0, 4.14, 3.02], [1.8, 0.2, 0.42], u, round=0.2),
            cube("sill", [0, 2.08, 3.2], [1.6, 0.16, 0.7], u, round=0.2)]
    cone = [{"name": "cone", "brush": "lathe", "at": [0, 6.35, 0], "color": co, "profile": [[2.65, -0.65], [2.0, -0.28], [1.1, 0.15], [0.35, 0.5], [0.22, 0.65]]},
            rod("finial_base", [0, 6.9, 0], [0, 7.15, 0], 0.4, co, round=0.2), ball("finial", [0, 7.3, 0], [0.5, 0.5, 0.5], co)]
    for i, (r, y) in enumerate(((2.3, 5.9), (1.55, 6.3), (0.8, 6.7))):
        cone.append(ring(f"band{i}", y - 0.06, y + 0.06, r + 0.06, r - 0.3, "#a59e8f"))
    return {"layers": [layer("Stone", w + door, 0.85), layer("Concrete", cone, 0.95)]}


def peristyle():
    s, t, m, n = "#b4a892", "#c9bea7", "#e2ded3", "#d2cdc0"
    w = [cube("wall", [0, 0.25, 0], [2.6, 0.4, 0.5], s, round=0.01), cube("plinth", [0, 0.06, 0], [2.7, 0.12, 0.64], t, round=0.15),
         cube("coping", [0, 0.46, 0], [2.68, 0.09, 0.62], t, round=0.35)]
    for x in (-0.65, 0, 0.65):
        w.append(cube(f"panel{int(x * 100)}", [x, 0.26, 0.25], [0.52, 0.22, 0.08], s, mode="sub", mirror="z", round=0.1))
        w.append(cube(f"lozenge{int(x * 100)}", [x, 0.26, 0.22], [0.11, 0.11, 0.05], t, rotate=[0, 0, 45], mirror="z", round=0.15))
    marble = [rod("base_block", [-1, 0.5, 0], [-1, 0.53, 0], 0.01, m, mirror="x"),
              cube("base_sq", [1, 0.54, 0], [0.46, 0.09, 0.46], n, mirror="x", round=0.1),
              rod("torus_low", [1, 0.58, 0], [1, 0.66, 0], 0.21, m, mirror="x", round=0.8),
              rod("torus_up", [1, 0.67, 0], [1, 0.73, 0], 0.18, m, mirror="x", round=0.8),
              {"name": "shaft", "brush": "lathe", "at": [1, 1.95, 0], "color": m, "mirror": "x", "profile": [[0.15, -1.25], [0.149, -0.4], [0.14, 0.45], [0.125, 1.25]]}]
    flutes = {"name": "flutes", "at": [0, 0, 0], "mirror": "x", "mode": "sub", "children": []}
    for i in range(12):
        a = math.radians(30 * i)
        flutes["children"].append(rod(f"fl{i}", [round(1 + 0.166 * math.sin(a), 4), 0.86, round(0.166 * math.cos(a), 4)], [round(1 + 0.142 * math.sin(a), 4), 3.1, round(0.142 * math.cos(a), 4)], 0.028, n, round=1))
    marble += [flutes, rod("astragal", [1, 3.16, 0], [1, 3.22, 0], 0.155, m, mirror="x", round=0.8),
               {"name": "cap", "brush": "lathe", "at": [1, 3.32, 0], "color": m, "mirror": "x", "profile": [[0.13, -0.11], [0.14, -0.04], [0.21, 0.04], [0.2, 0.09]]},
               cube("abacus", [1, 3.45, 0], [0.46, 0.09, 0.46], n, mirror="x", round=0.1),
               cube("architrave", [0, 3.62, 0], [2.6, 0.26, 0.36], m, round=0.04), cube("fascia", [0, 3.66, 0], [2.6, 0.12, 0.4], n, round=0.1),
               cube("taenia", [0, 3.78, 0], [2.6, 0.06, 0.44], m, round=0.3),
               cube("cornice", [0, 3.95, 0], [2.6, 0.1, 0.56], m, round=0.25), cube("sima", [0, 4.04, 0], [2.6, 0.09, 0.5], n, round=0.45),
               cube("frieze", [0, 3.86, 0], [2.6, 0.12, 0.34], n, round=0.02)]
    for i in range(13):
        marble.append(cube(f"dentil{i}", [round(-1.2 + 0.2 * i, 3), 3.86, 0.19], [0.1, 0.09, 0.12], m, mirror="z", round=0.1))
    marble = [x for x in marble if x.get("name") != "base_block"]
    return {"layers": [layer("Stone", w, 0.85), layer("Marble", marble, 0.35)]}


def fountain():
    m, n, k = "#e1ddd2", "#d0cbbe", "#bfbaae"
    w = [rod("step", [0, 0, 0], [0, 0.14, 0], 1.72, n, round=0.3), rod("foot", [0, 0.14, 0], [0, 0.26, 0], 1.6, m, round=0.5),
         rod("drum", [0, 0.2, 0], [0, 0.8, 0], 1.5, m, round=0.01),
         rod("rim_bed", [0, 0.72, 0], [0, 0.8, 0], 1.57, n, round=0.4), rod("rim", [0, 0.8, 0], [0, 0.94, 0], 1.66, m, round=0.45),
         rod("basin", [0, 0.34, 0], [0, 1.6, 0], 1.34, n, mode="sub"), ring("inner_step", 0.34, 0.5, 1.35, 1.14, n)]
    for i, a, p in around(10, 1.5, 0.49):
        w.append(cube(f"panel{i}", p, [0.66, 0.34, 0.12], m, rotate=[0, a, 0], mode="sub", round=0.15))
        w.append(ball(f"boss{i}", around_point(1.43, a, 0.49), [0.17, 0.17, 0.12], n, rotate=[0, a, 0]))
        w.append(cube(f"pilaster{i}", around_point(1.5, a + 18, 0.49), [0.14, 0.46, 0.12], n, rotate=[0, a + 18, 0], round=0.2))
    w += [cube("ped_base", [0, 0.44, 0], [0.62, 0.2, 0.62], n, round=0.15), rod("ped_torus", [0, 0.52, 0], [0, 0.66, 0], 0.29, m, round=0.8),
          {"name": "stem", "brush": "lathe", "at": [0, 1.1, 0], "color": m, "profile": [[0.24, -0.48], [0.15, -0.2], [0.13, 0.1], [0.17, 0.36], [0.24, 0.48]]},
          rod("knop", [0, 1.02, 0], [0, 1.14, 0], 0.21, n, round=0.8),
          {"name": "bowl", "brush": "lathe", "at": [0, 1.72, 0], "color": m, "profile": [[0.2, -0.17], [0.45, -0.08], [0.62, 0.04], [0.68, 0.12]]},
          ring("lip", 1.82, 1.9, 0.72, 0.58, n),
          {"name": "dish", "brush": "lathe", "at": [0, 1.84, 0], "color": n, "mode": "sub", "profile": [[0.0, -0.11], [0.35, -0.07], [0.57, 0.04], [0.6, 0.14]]}]
    for i, a, p in around(16, 0.5, 1.68):
        w.append({"name": f"gadroon{i}", "points": [around_point(0.2, a, 1.57) + [0.03], around_point(0.47, a, 1.66) + [0.055], around_point(0.64, a, 1.79) + [0.04]], "curvature": 1, "spline_behavior": "smooth", "color": m})
    w += [rod("fin_base", [0, 1.7, 0], [0, 1.86, 0], 0.16, m, round=0.3),
          {"name": "finial", "brush": "lathe", "at": [0, 2.06, 0], "color": m, "profile": [[0.07, -0.22], [0.14, -0.08], [0.11, 0.04], [0.05, 0.1], [0.09, 0.17], [0.0, 0.26]]}]
    return {"layers": [layer("Marble", w, 0.35)]}


def around_point(r, a, y):
    return [round(r * math.sin(math.radians(a)), 4), y, round(r * math.cos(math.radians(a)), 4)]


if __name__ == "__main__":
    run({"props/tombs/mausoleum_drum": mausoleum, "architecture/town/peristyle_bay": peristyle, "architecture/town/fountain_basin": fountain})
