"""Hand-made c11 candidates for batch 12: dining couch, curule chair, paving strip."""
import math
from hand_batch4 import cube, rod, ball, layer
from hand_batch10 import run


def spline(n, pts, c, **k):
    return {"name": n, "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": c, **k}


def couch():
    w, w2, w3, a, a2 = "#6e4526", "#83532f", "#553319", "#8c2f2b", "#a8433a"
    wood = [cube("frame", [0, 0.39, 0], [1.9, 0.14, 0.9], w, round=0.12), cube("lip_top", [0, 0.465, 0], [1.94, 0.04, 0.94], w2, round=0.45),
            cube("lip_low", [0, 0.315, 0], [1.92, 0.035, 0.92], w3, round=0.45)]
    for i, x in enumerate((-0.48, 0, 0.48)):
        wood.append(cube(f"panel{i}", [x, 0.39, 0.45], [0.4, 0.07, 0.05], w, mode="sub", mirror="z", round=0.3))
        wood.append(cube(f"inlay{i}", [x, 0.39, 0.425], [0.26, 0.035, 0.03], w2, mirror="z", round=0.4))
    for x in (-0.84, 0.84):
        for z in (-0.36, 0.36):
            k = f"{int(x > 0)}{int(z > 0)}"
            wood += [{"name": "leg" + k, "brush": "lathe", "at": [x, 0.17, z], "color": w2, "profile": [[0.05, -0.17], [0.062, -0.13], [0.03, -0.09], [0.04, -0.03], [0.072, 0.03], [0.045, 0.09], [0.06, 0.17]]},
                     cube("block" + k, [x, 0.39, z], [0.17, 0.2, 0.17], w3, round=0.15), ball("stud" + k, [x, 0.39, z + math.copysign(0.09, z)], [0.08, 0.08, 0.05], w2)]
    wood += [rod("stretcher", [-0.84, 0.14, 0], [0.84, 0.14, 0], 0.028, w3), rod("end_bar0", [-0.84, 0.14, -0.36], [-0.84, 0.14, 0.36], 0.028, w3), rod("end_bar1", [0.84, 0.14, -0.36], [0.84, 0.14, 0.36], 0.028, w3)]
    for z in (-0.4, 0.4):  # fulcrum: the S-curved headrest sides
        k = int(z > 0)
        wood.append(spline(f"fulcrum{k}", [[-0.66, 0.46, z, 0.045], [-0.82, 0.5, z, 0.05], [-0.89, 0.6, z, 0.045], [-0.91, 0.7, z, 0.042], [-0.97, 0.76, z, 0.045]], w2, blend=0.02))
        wood.append(spline(f"brace{k}", [[-0.93, 0.44, z, 0.04], [-0.92, 0.58, z, 0.035], [-0.93, 0.68, z, 0.035]], w, blend=0.02))
        wood.append(ball(f"finial{k}", [-0.98, 0.77, z], [0.11, 0.11, 0.1], w3))
    wood += [cube("head_board", [-0.905, 0.57, 0], [0.06, 0.24, 0.78], w, rotate=[0, 0, 8], round=0.3),
             rod("head_rail", [-0.94, 0.71, -0.4], [-0.94, 0.71, 0.4], 0.032, w2),
             cube("foot_board", [0.93, 0.52, 0], [0.07, 0.14, 0.86], w, round=0.3), rod("foot_rail", [0.93, 0.6, -0.43], [0.93, 0.6, 0.43], 0.032, w2)]
    cloth = [cube("mattress", [0.02, 0.555, 0], [1.76, 0.15, 0.82], a, round=0.5),
             cube("piping", [0.02, 0.555, 0.41], [1.66, 0.022, 0.025], a2, mirror="z", round=0.5),
             rod("bolster", [-0.74, 0.69, -0.33], [-0.74, 0.69, 0.33], 0.095, a2, round=0.3),
             rod("bolster_band", [-0.74, 0.69, 0.2], [-0.74, 0.69, 0.24], 0.103, a, mirror="z")]
    for i, x in enumerate((-0.35, 0.05, 0.45)):
        for z in (-0.19, 0.19):
            cloth.append(ball(f"tuft{i}{int(z > 0)}", [x, 0.65, z], [0.09, 0.06, 0.09], a, mode="sub"))
    return {"layers": [layer("Wood", wood, 0.6), layer("Accent", cloth, 0.95)]}


def chair():
    w, w2, m, m2 = "#6a3f22", "#81522e", "#9a7b45", "#b59457"
    seat = [cube("seat", [0, 0.49, 0], [0.56, 0.07, 0.44], w, round=0.2), cube("seat_rim", [0, 0.525, 0], [0.58, 0.035, 0.46], w2, round=0.45),
            cube("seat_dish", [0, 0.56, 0], [0.46, 0.06, 0.34], w, mode="sub", round=0.3), cube("pad", [0, 0.525, 0], [0.42, 0.035, 0.3], w2, round=0.45),
            cube("apron", [0, 0.445, 0], [0.5, 0.05, 0.38], w, round=0.3)]
    metal = []
    for z in (-0.17, 0.17):
        k = int(z > 0)
        for s in (-1, 1):
            n = f"{k}{int(s > 0)}"
            pts = [[s * 0.25, 0.05, z, 0.034], [s * 0.16, 0.1, z, 0.028], [s * 0.06, 0.19, z, 0.032], [-s * 0.03, 0.29, z, 0.034], [-s * 0.13, 0.37, z, 0.03], [-s * 0.21, 0.45, z, 0.038]]
            metal.append(spline("leg" + n, pts, m, blend=0.015))
            metal.append(rod("foot" + n, [s * 0.255, 0, z], [s * 0.255, 0.05, z], 0.048, m2, round=0.4))
            metal.append(rod("ankle" + n, [s * 0.235, 0.05, z], [s * 0.225, 0.085, z], 0.04, m2, round=0.6))
            metal.append(cube("shoe" + n, [-s * 0.215, 0.45, z], [0.09, 0.05, 0.085], m2, round=0.3))
        metal.append(rod(f"boss{k}", [0, 0.245, z - 0.045], [0, 0.245, z + 0.045], 0.052, m2, round=0.3))
        metal.append(ball(f"knob{k}", [0, 0.245, z + math.copysign(0.05, z)], [0.05, 0.05, 0.04], m))
    metal += [rod("pivot", [0, 0.245, -0.17], [0, 0.245, 0.17], 0.022, m), rod("pivot_collar", [0, 0.245, -0.05], [0, 0.245, 0.05], 0.032, m2, round=0.5)]
    return {"layers": [layer("Wood", seat, 0.55), layer("Metal", metal, 0.35)]}


def paving():
    basalt = ("#3d4046", "#45484e", "#383b41", "#414449")
    polys = [[(-1, -0.8), (-0.2, -0.8), (-0.35, -0.15), (-1, 0.05)],
             [(-0.2, -0.8), (0.95, -0.8), (0.95, 0.0), (0.25, 0.15), (-0.35, -0.15)],
             [(-1, 0.05), (-0.35, -0.15), (0.25, 0.15), (0.05, 0.8), (-1, 0.8)],
             [(0.25, 0.15), (0.95, 0.0), (0.95, 0.8), (0.05, 0.8)]]
    stone = []
    for i, p in enumerate(polys):
        c = basalt[i]
        xs, zs = [v[0] for v in p], [v[1] for v in p]
        cx, cz = sum(xs) / len(p), sum(zs) / len(p)
        kids = [cube(f"box{i}", [round((min(xs) + max(xs)) / 2, 3), 0.15, round((min(zs) + max(zs)) / 2, 3)], [round(max(xs) - min(xs), 3), 0.2, round(max(zs) - min(zs), 3)], c, round=0.02),
                ball(f"crown{i}", [round(cx, 3), round(0.27 + (i % 2) * 0.006 - 3.0, 3), round(cz, 3)], 6.0, c, mode="intersect")]
        for j, (a, b) in enumerate(zip(p, p[1:] + p[:1])):
            nx, nz = b[1] - a[1], -(b[0] - a[0])  # outward for this winding
            length = math.hypot(nx, nz)
            nx, nz = nx / length, nz / length
            mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            kids.append(cube(f"edge{i}_{j}", [round(mx + nx * 2.488, 4), 0.2, round(mz + nz * 2.488, 4)], [5, 1, 5], c, mode="sub", rotate=[0, round(math.degrees(math.atan2(-nz, nx)), 3), 0], round=0))
        stone.append({"name": f"slab{i}", "at": [0, 0, 0], "children": kids})
    for i, (z, d, h) in enumerate(((-0.55, 0.49, 0.36), (-0.02, 0.55, 0.38), (0.54, 0.52, 0.35))):
        stone.append(cube(f"kerb{i}", [1.1, h / 2, z], [0.26, h, d], "#8d877a" if i % 2 else "#979183", round=0.12))
    ground = [cube("bed", [0.125, 0.045, 0], [2.3, 0.09, 1.68], "#6b5a44", round=0.1)]
    for i, (x, z, s) in enumerate(((-1.0, -0.5, 0.1), (-0.99, 0.35, 0.08), (-0.4, 0.82, 0.09), (0.5, -0.81, 0.11), (0.7, 0.82, 0.07), (-0.6, -0.82, 0.07), (-0.34, -0.14, 0.06), (0.26, 0.15, 0.06))):
        ground.append(ball(f"gravel{i}", [x, 0.09, z], [s, s * 0.6, s], "#7d6b52"))
    return {"layers": [layer("Stone", stone, 0.8), layer("Ground", ground, 0.95)]}


if __name__ == "__main__":
    run({"props/furniture/couch_kline": couch, "props/furniture/sella_curulis": chair, "architecture/town/paving_slab": paving})
