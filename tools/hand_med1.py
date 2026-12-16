"""Medieval batch 1: round tower, gatehouse, spiral stair, buttressed wall, ruined wall, corbelled turret."""
import math
from med_lib import *


def tower():
    w = [{"name": "batter", "brush": "lathe", "at": [0, 1.0, 0], "color": ST, "profile": [[3.05, -1.0], [2.75, -0.4], [2.55, 0.3], [2.5, 1.0]]},
         rod("drum", [0, 1.9, 0], [0, 6.9, 0], 2.5, ST, round=0.005), ring("plinth", 0.0, 0.28, 3.16, 2.8, ST2),
         *round_courses("c", 2.5, 2.0, 6.8, ST),
         ring("string", 4.35, 4.55, 2.66, 2.4, ST3)]
    for i, a, p in around(4, 2.5, 3.2):
        a += 45
        for y, k in ((3.2, "lo"), (5.5, "hi")):
            w += [cube(f"frame_{k}{i}", around_point(2.47, a, y), [0.52, 1.2, 0.2], ST2, rotate=[0, a, 0], round=0.12),
                  cube(f"slit_{k}{i}", around_point(2.55, a, y), [0.11, 0.85, 0.5], "#2e2b26", rotate=[0, a, 0], mode="sub", round=0),
                  cube(f"cross_{k}{i}", around_point(2.55, a, y + 0.12), [0.34, 0.11, 0.5], "#2e2b26", rotate=[0, a, 0], mode="sub", round=0),
                  cube(f"sill_{k}{i}", around_point(2.52, a, y - 0.68), [0.66, 0.16, 0.32], ST3, rotate=[0, a, 0], round=0.25)]
    for i, a, p in around(20, 2.6, 6.75):  # machicolation corbels, two stepped stones each
        w += [cube(f"corb_lo{i}", around_point(2.55, a, 6.62), [0.24, 0.3, 0.3], DK, rotate=[0, a, 0], round=0.25),
              cube(f"corb_hi{i}", around_point(2.66, a, 6.9), [0.26, 0.3, 0.48], ST2, rotate=[0, a, 0], round=0.2)]
    w += [ring("deck", 7.02, 7.3, 2.95, 0.001, ST), parapet("par", 2.96, 7.25, 1.1, 0.42, ST, 10), ring("par_base", 7.2, 7.4, 3.04, 2.55, ST3)]
    for i, a, p in around(10, 2.75, 8.36):
        w.append(cube(f"cope{i}", around_point(2.75, a + 18, 8.38), [0.86, 0.14, 0.56], ST3, rotate=[0, a + 18, 0], round=0.35))
    return {"layers": [layer("Stone", w, 0.9)]}


def gatehouse():
    w = [cube("block", [0, 3.6, -0.4], [7.0, 7.2, 3.8], ST, round=0.005), *ashlar("f", -2.1, 2.1, 0, 7.0, 1.5, ST, 0.5, 1.1),
         pointed_void("pass", 0, -0.3, 2.9, 1.5, -4, 4, ST),
         pointed_ring("vous", 0, 2.9, 1.5, 0.5, 1.52, 0.26, ST2, 6),
         pointed_ring("hood", 0, 2.9, 2.0, 0.2, 1.57, 0.22, ST3, 1),
         cube("slot", [0, 3.5, 1.25], [3.0, 6.0, 0.16], DK, mode="sub", round=0)]
    for x in (-1.0, -0.5, 0.0, 0.5, 1.0):  # raised portcullis showing under the arch
        w.append(cube(f"bar{int(x * 10)}", [x, 4.1, 1.25], [0.11, 1.9, 0.11], OAK3, round=0.2))
        w.append({"name": f"spike{int(x * 10)}", "brush": "lathe", "at": [x, 3.0, 1.25], "color": "#4a4a4e", "profile": [[0.0, -0.18], [0.085, 0.05], [0.055, 0.18]]})
    for y in (3.45, 4.1, 4.75):
        w.append(cube(f"crossbar{int(y * 100)}", [0, y, 1.25], [2.5, 0.1, 0.09], OAK3, round=0.2))
    for i in range(7):
        x = -1.95 + 0.65 * i
        w += [cube(f"mc_lo{i}", [x, 5.95, 1.62], [0.26, 0.34, 0.34], DK, round=0.25), cube(f"mc_hi{i}", [x, 6.28, 1.75], [0.28, 0.34, 0.6], ST2, round=0.2)]
    w += [cube("box", [0, 6.95, 1.85], [4.4, 1.0, 0.45], ST, round=0.02), cube("box_cap", [0, 7.5, 1.85], [4.5, 0.16, 0.6], ST3, round=0.3)]
    for x in (-1.45, 0, 1.45):
        w.append(cube(f"merlon{int(x * 100)}", [x, 7.95, 1.85], [0.8, 0.75, 0.45], ST, round=0.04))
        w.append(cube(f"merlon_cap{int(x * 100)}", [x, 8.38, 1.85], [0.92, 0.14, 0.56], ST3, round=0.35))
    for side in (-1, 1):
        k = "r" if side > 0 else "l"
        t = [{"name": "batter" + k, "brush": "lathe", "at": [0, 0.8, 0], "color": ST, "profile": [[2.05, -0.8], [1.8, -0.2], [1.7, 0.8]]},
             rod("drum" + k, [0, 1.5, 0], [0, 7.6, 0], 1.7, ST), ring("plinth" + k, 0, 0.3, 2.12, 1.85, ST2),
             *round_courses("t" + k, 1.7, 1.6, 7.4, ST, 0.48, 10), ring("str" + k, 4.9, 5.1, 1.85, 1.6, ST3),
             ring("top" + k, 7.45, 7.75, 2.0, 0.001, ST2), parapet("par" + k, 1.98, 7.7, 1.0, 0.34, ST, 7), ring("parb" + k, 7.66, 7.84, 2.06, 1.66, ST3)]
        for i, a in enumerate((-40, 25)):
            for y in (2.9, 6.0):
                n = f"{k}{i}{int(y)}"
                aa = a * side
                t += [cube("fr" + n, around_point(1.68, aa, y), [0.46, 1.1, 0.18], ST2, rotate=[0, aa, 0], round=0.12),
                      cube("sl" + n, around_point(1.75, aa, y), [0.1, 0.8, 0.45], "#2e2b26", rotate=[0, aa, 0], mode="sub", round=0),
                      cube("sx" + n, around_point(1.75, aa, y + 0.1), [0.3, 0.1, 0.45], "#2e2b26", rotate=[0, aa, 0], mode="sub", round=0)]
        w.append(group("tower" + k, t, at=[side * 3.45, 0, 0.55]))
    return {"layers": [layer("Stone", w, 0.9)]}


def stair():
    s = [rod("base", [0, 0, 0], [0, 0.16, 0], 1.3, ST, round=0.3), rod("newel", [0, 0, 0], [0, 3.45, 0], 0.17, ST2, round=0.02),
         rod("newel_base", [0, 0.16, 0], [0, 0.34, 0], 0.24, ST3, round=0.5), rod("newel_cap", [0, 3.4, 0], [0, 3.52, 0], 0.23, ST3, round=0.5),
         ball("knob", [0, 3.62, 0], [0.26, 0.24, 0.26], ST3)]
    for i in range(16):
        y = 0.16 + 0.19 * (i + 1)
        yaw = 22.5 * i
        half = math.radians(13)
        # a wedge: disc clipped by two half-planes through the axis
        kids = [rod(f"disc{i}", [0, y - 0.19, 0], [0, y, 0], 1.22, ST2 if i % 2 else ST3, round=0.04)]
        for side in (-1, 1):
            a = side * half
            nx, nz = math.cos(a) * side, -math.sin(a) * side  # outward normal of each edge
            kids.append(cube(f"cut{i}{int(side > 0)}", [round(2 * nx, 4), y - 0.1, round(2 * nz, 4)], [4, 1, 6], ST, mode="sub", rotate=[0, round(math.degrees(math.atan2(-nz, nx)), 3), 0], round=0))
        kids.append(cube(f"front{i}", [0, y - 0.1, -2], [6, 1, 4], ST, mode="sub", round=0))
        s.append(group(f"step{i}", kids, rotate=[0, yaw, 0]))
        s.append(rod(f"drum{i}", [0, y - 0.24, 0], [0, y - 0.05, 0], 0.22, ST, round=0.3))
        s.append(cube(f"riser_lip{i}", around_point(0.72, yaw, round(y - 0.03, 3)), [0.2, 0.07, 1.04], ST3, rotate=[0, yaw, 0], round=0.45) if False else
                 rod(f"nose{i}", around_point(0.2, yaw + 13, round(y - 0.04, 3)), around_point(1.19, yaw + 13, round(y - 0.04, 3)), 0.04, ST3))
    return {"layers": [layer("Stone", s, 0.9)]}


def buttressed():
    w = [cube("wall", [0, 3.0, -0.3], [4.0, 6.0, 0.7], ST, round=0.005), *ashlar("f", -2, 2, 0.7, 5.6, 0.05, ST, 0.42, 0.95),
         cube("plinth", [0, 0.3, -0.22], [4.0, 0.6, 0.96], ST2, round=0.05), cube("plinth_w", [0, 0.66, -0.25], [4.0, 0.14, 0.86], ST3, round=0.5),
         pointed_void("win", 0, 2.0, 3.9, 0.55, -2, 2, ST), pointed_ring("vous", 0, 3.9, 0.55, 0.28, 0.07, 0.16, ST3, 4),
         pointed_ring("hood", 0, 3.9, 0.83, 0.12, 0.11, 0.16, ST2, 1),
         cube("sill", [0, 1.93, 0.08], [1.5, 0.18, 0.42], ST3, round=0.3), cube("mullion", [0, 3.0, -0.3], [0.12, 2.3, 0.18], ST2, round=0.2),
         cube("transom", [0, 3.55, -0.3], [1.14, 0.1, 0.14], ST2, round=0.2),
         cube("string", [0, 1.7, 0.08], [4.0, 0.14, 0.24], ST3, round=0.45),
         cube("table", [0, 5.88, -0.02], [4.0, 0.14, 0.62], ST3, round=0.25), cube("coping", [0, 6.1, -0.2], [4.0, 0.3, 1.1], ST2, round=0.15)]
    for i in range(9):
        w.append(cube(f"corbel{i}", [round(-1.6 + 0.4 * i, 2), 5.68, 0.14], [0.18, 0.26, 0.3], DK, round=0.35))
    b = []
    for i, (y0, y1, d) in enumerate(((0.0, 2.1, 1.15), (2.1, 3.9, 0.82), (3.9, 5.3, 0.52))):
        b += [cube(f"stage{i}", [1.62, (y0 + y1) / 2, d / 2 - 0.05], [0.66, y1 - y0, d], ST, round=0.02),
              cube(f"weather{i}", [1.62, y1 - 0.01, d / 2 - 0.02], [0.76, 0.14, d + 0.1], ST3, round=0.3),
              cube(f"slope{i}", [1.62, y1 + 0.11, d / 2 - 0.17], [0.66, 0.2, d - 0.14], ST2, rotate=[22, 0, 0], round=0.15)]
        yk = y0 + 0.45
        while yk < y1 - 0.2:
            b.append(cube(f"bj{i}_{int(yk * 100)}", [1.62, round(yk, 3), d - 0.05], [0.7, 0.025, 0.05], ST, mode="sub", round=0))
            yk += 0.45
    b.append(cube("foot", [1.62, 0.3, 0.57], [0.82, 0.6, 1.34], ST2, round=0.06))
    w.append(group("buttress", b, mirror="x"))
    return {"layers": [layer("Stone", w, 0.9)]}


def ruin():
    heights = [3.3, 3.5, 3.1, 2.7, 2.7, 2.3, 1.9, 1.5, 1.5, 1.9, 2.3, 2.7, 3.1, 2.3, 1.9, 1.1]
    face, core, rubble = [cube("facing", [0, 1.8, 0], [4, 3.6, 1.1], ST, round=0.005), *ashlar("f", -2, 2, 0, 3.6, 0.55, ST, 0.4, 0.8), *ashlar("b", -2, 2, 0, 3.6, -0.55, ST, 0.4, 0.8)], [], []
    for i, h in enumerate(heights):
        x = round(-1.875 + 0.25 * i, 3)
        face.append(cube(f"break{i}", [x, h + 1.5, 0], [0.252, 3.0, 1.4], ST, mode="sub", round=0))
        top = h + (0.16, 0.05, 0.22, 0.1)[i % 4]
        core.append(cube(f"core{i}", [round(x * 0.98, 3), top / 2, 0], [0.33, top, 0.7], DK, round=0.25, blend=0.05))
        for j, z in enumerate((-0.22, 0.04, 0.25)):
            core.append(ball(f"lump{i}_{j}", [round(x * 0.98 + 0.04 * (j - 1), 3), round(top - 0.02 - 0.05 * ((i + j) % 3), 3), z], [0.22, 0.17, 0.2], "#8a8373" if (i + j) % 2 else DK, blend=0.02))
    face += [pointed_void("win", -0.75, 1.1, 2.1, 0.38, -2, 2, ST),
             pointed_ring("vous", -0.75, 2.1, 0.38, 0.24, 0.55, 0.14, ST3, 3),
             cube("sill", [-0.75, 1.02, 0.55], [1.1, 0.16, 0.34], ST3, round=0.3),
             cube("plinth", [0, 0.2, 0], [4, 0.4, 1.3], ST2, round=0.08)]
    for i, (x, z, s, a) in enumerate(((0.3, 0.78, 0.42, 25), (0.8, 0.9, 0.3, -30), (1.45, 0.8, 0.36, 55), (1.9, 0.72, 0.24, 10), (0.55, -0.8, 0.34, 40), (-0.2, 0.74, 0.22, -15))):
        rubble.append(cube(f"block{i}", [x, s * 0.26, z], [s, s * 0.55, s * 0.72], ST2 if i % 2 else ST, rotate=[0, a, 0], round=0.12))
    rubble += [ball("heap", [0.9, 0.02, 0.66], [1.6, 0.34, 0.5], DK), ball("heap2", [0.3, 0.02, -0.66], [1.1, 0.26, 0.44], DK)]
    return {"layers": [layer("Stone", face + core + rubble, 0.95)]}


def turret():
    w = []
    for i, (y, r) in enumerate(((0.15, 0.3), (0.42, 0.46), (0.69, 0.62), (0.96, 0.8), (1.23, 0.98))):
        w.append({"name": f"corbel{i}", "brush": "lathe", "at": [0, y, 0], "color": ST2 if i % 2 else ST, "profile": [[r - 0.14, -0.15], [r - 0.03, -0.06], [r + 0.04, 0.04], [r, 0.15]]})
    w += [ball("pendant", [0, -0.02, 0], [0.3, 0.34, 0.3], ST3), rod("sill_ring", [0, 1.36, 0], [0, 1.56, 0], 1.14, ST3, round=0.35),
          rod("drum", [0, 1.5, 0], [0, 3.5, 0], 1.0, ST, round=0.005), *round_courses("c", 1.0, 1.56, 3.44, ST, 0.31, 9)]
    for i, a in enumerate((0, 90, 200)):
        w += [cube(f"frame{i}", around_point(0.98, a, 2.5), [0.34, 0.8, 0.14], ST3, rotate=[0, a, 0], round=0.15),
              cube(f"slit{i}", around_point(1.03, a, 2.5), [0.1, 0.55, 0.4], "#2e2b26", rotate=[0, a, 0], mode="sub", round=0),
              cube(f"sill{i}", around_point(1.03, a, 2.06), [0.46, 0.11, 0.22], ST3, rotate=[0, a, 0], round=0.3)]
    for i, a, p in around(16, 1.06, 3.42):
        w.append(cube(f"eave_corbel{i}", p, [0.14, 0.18, 0.24], DK, rotate=[0, a, 0], round=0.3))
    w.append(rod("eave", [0, 3.5, 0], [0, 3.66, 0], 1.2, ST3, round=0.3))
    roof = []
    for i in range(9):  # overlapping conical tile courses
        y, r = 3.66 + 0.15 * i, 1.34 - 0.14 * i
        roof.append({"name": f"tiles{i}", "brush": "lathe", "at": [0, y + 0.15, 0], "color": "#8e4a33" if i % 2 else "#a0573b", "profile": [[r, -0.15], [r - 0.07, -0.02], [max(r - 0.2, 0.03), 0.17]]})
    roof += [{"name": "finial", "brush": "lathe", "at": [0, 5.34, 0], "color": "#7c3f2c", "profile": [[0.12, -0.22], [0.16, -0.08], [0.06, 0.02], [0.11, 0.12], [0.0, 0.3]]}]
    return {"layers": [layer("Stone", w, 0.9), layer("Tile", roof, 0.7)]}


if __name__ == "__main__":
    run({"architecture/towers/tower_round": tower, "architecture/towers/gatehouse": gatehouse, "architecture/towers/stair_spiral": stair,
         "architecture/walls/wall_buttressed": buttressed, "architecture/walls/wall_rubble_ruin": ruin, "architecture/towers/turret_corbelled": turret})
