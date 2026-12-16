"""Hand-made c11 candidates for batch 13: insula street front and impluvium."""
import math
from hand_batch4 import cube, rod, ball, layer
from hand_batch5 import courses
from hand_batch6 import arch_ring, opening
from hand_batch10 import run


def insula():
    br, br2, br3, st = "#94482e", "#ab5c3d", "#7c3823", "#9b9283"
    wd, wd2, wd3 = "#66431f", "#7d562c", "#4f3216"
    w = [cube("wall", [0, 4.0, 0], [4, 8.0, 0.4], br, round=0.005), *courses(4, 8, 0.2, br, step=0.2, brick=0.5)]
    w += opening("shop", 0, -0.2, 1.9, 1.0, br)
    for x in (-1.0, 1.0):
        w += [cube(f"win{int(x > 0)}", [x, 5.45, 0], [0.56, 0.9, 1], br, mode="sub", round=0.02),
              rod(f"winarc{int(x > 0)}", [x, 5.9, -0.5], [x, 5.9, 0.5], 0.28, br, mode="sub")]
    w += arch_ring("shoparch", 0, 1.9, 0.19, 1.0, 0.34, 0.08, 11, br2, br2)
    for x in (-1.0, 1.0):
        w += arch_ring(f"winarch{int(x > 0)}", x, 5.9, 0.19, 0.28, 0.22, 0.08, 7, br2, br2)
    w += [cube("sill", [1.0, 4.95, 0.22], [0.8, 0.12, 0.16], st, mirror="x", round=0.2),
          cube("pier", [1.82, 3.9, 0.2], [0.36, 7.8, 0.12], br3, mirror="x", round=0.02),
          cube("pier_base", [1.82, 0.25, 0.22], [0.46, 0.5, 0.2], st, mirror="x", round=0.1),
          cube("threshold", [0, 0.08, 0.08], [2.1, 0.16, 0.62], st, round=0.2),
          cube("jamb_cap", [1.16, 1.9, 0.2], [0.42, 0.14, 0.14], st, mirror="x", round=0.2),
          cube("string", [0, 6.85, 0.2], [4, 0.14, 0.16], br2, round=0.3),
          cube("cornice_bed", [0, 7.82, 0.04], [4.06, 0.12, 0.52], br3, round=0.2), cube("cornice", [0, 7.99, 0.07], [4.14, 0.22, 0.64], br2, round=0.15)]
    for i in range(10):
        w.append(cube(f"corbel{i}", [round(-1.8 + 0.4 * i, 2), 7.68, 0.27], [0.18, 0.18, 0.22], br2, round=0.2))
    wood = [cube("deck", [0, 3.62, 0.8], [4.0, 0.1, 1.24], wd2, round=0.15), cube("front_beam", [0, 3.48, 1.3], [4.04, 0.2, 0.18], wd, round=0.15),
            cube("ledger", [0, 3.48, 0.24], [4.0, 0.2, 0.14], wd3, round=0.1), cube("top_rail", [0, 4.5, 1.34], [4.06, 0.12, 0.14], wd2, round=0.4),
            cube("bottom_rail", [0, 3.76, 1.34], [3.96, 0.09, 0.09], wd, round=0.2)]
    for i in range(5):
        x = round(-1.9 + 0.95 * i, 3)
        wood += [cube(f"joist{i}", [x, 3.5, 0.82], [0.14, 0.16, 1.3], wd3, round=0.15), cube(f"rpost{i}", [x, 4.08, 1.34], [0.12, 0.92, 0.12], wd, round=0.15),
                 ball(f"knob{i}", [x, 4.62, 1.34], [0.14, 0.14, 0.14], wd3)]
    for i in range(4):
        x = round(-1.425 + 0.95 * i, 3)
        for s in (-1, 1):
            wood.append(rod(f"cross{i}{int(s > 0)}", [round(x - 0.42, 3), 3.78 if s > 0 else 4.46, 1.34], [round(x + 0.42, 3), 4.46 if s > 0 else 3.78, 1.34], 0.035, wd2))
    for i, x in enumerate((-1.85, 0.0, 1.85)):
        if x:  # outer posts stand on the ground; the shop front stays clear
            wood += [cube(f"post{i}", [x, 1.72, 1.3], [0.18, 3.36, 0.18], wd, round=0.1), cube(f"postbase{i}", [x, 0.12, 1.3], [0.3, 0.24, 0.3], wd3, round=0.2)]
            for s in (-1, 1):
                if abs(x + 0.5 * s) < 2:
                    wood.append(rod(f"brace{i}{int(s > 0)}", [x, 2.85, 1.3], [round(x + 0.55 * s, 3), 3.42, 1.3], 0.055, wd2))
            wood.append(cube(f"corbelcap{i}", [x, 3.33, 1.3], [0.34, 0.12, 0.26], wd3, round=0.3))
        else:
            wood.append(rod("midbrace", [0, 2.95, 0.2], [0, 3.46, 0.95], 0.07, wd))
    for x in (-1.0, 1.0):
        k = int(x > 0)
        wood += [cube(f"lintel{k}", [x, 5.89, 0.12], [0.6, 0.1, 0.12], wd, round=0.2), cube(f"mullion{k}", [x, 5.4, 0.06], [0.07, 0.96, 0.08], wd, round=0.2),
                 cube(f"shutter{k}", [x + math.copysign(0.47, x), 5.45, 0.25], [0.3, 0.92, 0.07], wd2, round=0.15),
                 cube(f"batten_lo{k}", [x + math.copysign(0.47, x), 5.18, 0.29], [0.3, 0.09, 0.05], wd3, round=0.3),
                 cube(f"batten_hi{k}", [x + math.copysign(0.47, x), 5.72, 0.29], [0.3, 0.09, 0.05], wd3, round=0.3)]
    wood.append(cube("back_panel", [0, 1.45, -0.12], [2.06, 2.9, 0.08], wd3, round=0.01))
    for i in range(6):
        wood.append(cube(f"plank{i}", [round(-0.825 + 0.33 * i, 3), 1.3, -0.06], [0.3, 2.5, 0.06], wd if i % 2 else wd2, round=0.2))
    wood.append(cube("counter", [0.55, 0.95, 0.05], [0.9, 0.12, 0.45], wd2, round=0.2))
    return {"layers": [layer("Brick", w, 0.9), layer("Wood", wood, 0.7)]}


def impluvium():
    s, s2, s3, m, m2 = "#a89e8a", "#bcb29d", "#938a78", "#e3dfd4", "#d0cbbf"
    stone = [cube("slab", [0, 0.2, 0], [5.0, 0.4, 4.0], s3, round=0.02), cube("basin_cut", [0, 0.4, 0], [3.1, 0.7, 2.1], s3, mode="sub", round=0.01)]
    for ix in range(-4, 5):
        for iz in range(-3, 4):
            x, z = ix * 0.54, iz * 0.54
            if abs(x) > 1.75 or abs(z) > 1.2:
                if abs(x) < 2.3 and abs(z) < 1.8:
                    stone.append(cube(f"tile{ix}_{iz}", [round(x, 3), 0.4, round(z, 3)], [0.5, 0.05, 0.5], s if (ix + iz) % 2 else s2, round=0.2))
    stone += [cube("border_x", [0, 0.41, 1.9], [5.0, 0.09, 0.2], s2, mirror="z", round=0.3), cube("border_z", [2.4, 0.41, 0], [0.2, 0.09, 4.0], s2, mirror="x", round=0.3),
              cube("step", [0, 0.07, 0], [5.14, 0.14, 4.14], s2, round=0.2)]
    marble = [cube("basin", [0, 0.24, 0], [3.14, 0.36, 2.14], m2, round=0.01), cube("rim", [0, 0.47, 0], [3.3, 0.14, 2.3], m, round=0.4),
              cube("rim_in", [0, 0.44, 0], [3.0, 0.5, 2.0], m, mode="sub", round=0.03),
              cube("floor_dish", [0, 0.19, 0], [2.6, 0.08, 1.6], m2, mode="sub", round=0.3),
              rod("drain", [0, 0.1, 0], [0, 0.19, 0], 0.14, m), rod("drain_hole", [0, 0.14, 0], [0, 0.4, 0], 0.07, m2, mode="sub")]
    for x in (-2.05, 2.05):
        for z in (-1.55, 1.55):
            k = f"{int(x > 0)}{int(z > 0)}"
            marble += [cube("base" + k, [x, 0.5, z], [0.52, 0.16, 0.52], m2, round=0.1), cube("torus" + k, [x, 0.61, z], [0.44, 0.09, 0.44], m, round=0.5),
                       cube("shaft" + k, [x, 1.65, z], [0.3, 2.1, 0.3], m, round=0.08),
                       cube("neck" + k, [x, 2.58, z], [0.38, 0.07, 0.38], m, round=0.5), cube("capital" + k, [x, 2.76, z], [0.44, 0.14, 0.44], m2, round=0.25),
                       cube("abacus" + k, [x, 2.88, z], [0.52, 0.11, 0.52], m, round=0.1)]
            for axis, at, size in (("x", [x + math.copysign(0.16, x), 1.65, z], [0.05, 1.7, 0.14]), ("z", [x, 1.65, z + math.copysign(0.16, z)], [0.14, 1.7, 0.05])):
                marble.append(cube(f"flat{axis}{k}", at, size, m2, mode="sub", round=0.4))
    for name, y, h, over, c, r in (("arch", 3.06, 0.26, 0.0, m, 0.05), ("taenia", 3.22, 0.06, 0.08, m2, 0.4), ("frieze", 3.33, 0.18, -0.04, m, 0.02), ("cornice", 3.48, 0.13, 0.22, m2, 0.3), ("sima", 3.58, 0.08, 0.14, m, 0.45)):
        marble += [cube(name + "_x", [0, y, 1.55], [4.5 + over, h, 0.4 + over], c, mirror="z", round=r), cube(name + "_z", [2.05, y, 0], [0.4 + over, h, 3.5 + over], c, mirror="x", round=r)]
    for i in range(15):
        marble.append(cube(f"dx{i}", [round(-1.75 + 0.25 * i, 3), 3.33, 1.75], [0.13, 0.12, 0.13], m2, mirror="z", round=0.15))
    for i in range(11):
        marble.append(cube(f"dz{i}", [2.25, 3.33, round(-1.25 + 0.25 * i, 3)], [0.13, 0.12, 0.13], m2, mirror="x", round=0.15))
    return {"layers": [layer("Stone", stone, 0.85), layer("Marble", marble, 0.3)]}


if __name__ == "__main__":
    run({"architecture/town/insula_wall": insula, "architecture/town/impluvium": impluvium})
