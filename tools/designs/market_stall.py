"""Medieval: timber market stall, palisade section, wayside cross shrine.
    python tools/designs/market_stall.py [id ...]   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from med_lib import ST, ST2, ST3, DK, ROOT_M, group, pointed_void, pointed_ring
from hand_batch4 import cube, rod, ball, layer

W1, W2, W3, W4 = "#a67c52", "#b98f62", "#8f6a46", "#caa274"  # light to mid oak, so detail shows


def stall():
    s = []
    for x in (-1.05, 1.05):
        s.append(cube(f"sill{x}", [x, 0.08, 0], [0.22, 0.16, 1.5], W3))
        for z, h in ((0.55, 2.2), (-0.55, 2.65)):
            n = f"{x}_{z}"
            s += [cube("post" + n, [x, h / 2, z], [0.16, h, 0.16], W1, round=0.08),
                  cube("foot" + n, [x, 0.23, z], [0.22, 0.14, 0.22], W3, round=0.1),
                  rod("peg" + n, [x, 1.92, z - 0.11], [x, 1.92, z + 0.11], 0.028, W4)]
            sx = 1 if x < 0 else -1
            s.append(rod("brace" + n, [x, h - 0.6, z], [x + sx * 0.42, h - 0.15, z], 0.055, W3))
        s.append(cube(f"side_rail{x}", [x, 0.5, 0], [0.1, 0.14, 1.1], W3))
        s.append(cube(f"side_top{x}", [x, 1.98, 0], [0.11, 0.13, 1.1], W3))
    for z, h in ((0.55, 2.2), (-0.55, 2.65)):
        s.append(cube(f"beam{z}", [0, h - 0.08, z], [2.4, 0.16, 0.14], W3))
    # counter: thick planks on a rail, boarded front with battens, a shelf behind
    for i, z in enumerate((0.36, 0.56, 0.76)):
        s.append(cube(f"counter{i}", [0, 1.02, z], [2.42, 0.1, 0.19], (W4, W2, W4)[i], round=0.08))
    s += [cube("counter_rail", [0, 0.91, 0.6], [2.1, 0.14, 0.12], W3),
          cube("low_rail", [0, 0.24, 0.6], [2.1, 0.14, 0.12], W3),
          cube("shelf", [0, 0.5, 0.05], [2.14, 0.08, 1.0], W2)]
    for i in range(9):
        x = -0.876 + 0.219 * i
        s.append(cube(f"front{i}", [round(x, 3), 0.575, 0.59], [0.207, 0.62, 0.07], W2 if i % 2 else W1, round=0.06))
    s.append(cube("front_back", [0, 0.575, 0.565], [1.99, 0.62, 0.03], W3, round=0))
    for x in (-0.6, 0.6):
        s.append(cube(f"corbel{x}", [x, 0.84, 0.72], [0.1, 0.2, 0.16], W3, round=0.1))
        for y in (0.3, 0.86):
            s.append(ball(f"nail{x}_{y}", [x, y if y < 0.5 else 0.91, 0.66], 0.06, W4))
    # plank pent roof, falling toward the front
    slope = math.degrees(math.atan2(0.45, 1.1))
    r = []
    for i in range(10):
        x = -1.17 + 0.26 * i
        r.append(cube(f"board{i}", [round(x, 3), 0, 0], [0.245, 0.08, 1.7 - 0.05 * (i % 3 == 1)], W1 if i % 2 else W2, round=0.08))
    r.append(cube("under", [0, -0.035, 0], [2.5, 0.03, 1.5], W3, round=0))
    for i in range(9):
        r.append(cube(f"batten{i}", [round(-1.04 + 0.26 * i, 3), 0.055, 0], [0.075, 0.05, 1.68], W4, round=0.15))
    for x in (-1.05, 0, 1.05):
        r.append(cube(f"rafter{x}", [x, -0.09, 0], [0.12, 0.12, 1.6], W3))
    r.append(cube("ledger", [0, 0.09, -0.62], [2.56, 0.09, 0.14], W3))
    s.append(group("roof", r, at=[0, 2.52, 0], rotate=[slope, 0, 0]))
    return {"layers": [layer("Wood", s, 0.8)]}


def palisade():
    s = []
    heights = (2.98, 2.86, 3.02, 2.9, 2.96, 2.84, 3.0, 2.88, 2.94, 2.82)
    for i, h in enumerate(heights):
        x = round(-1.35 + 0.3 * i, 3)
        r = 0.148
        log = [rod(f"log{i}", [x, 0, 0], [x, h, 0], r, (W1, W2, W3)[i % 3], round=0.02)]
        for k, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):  # four axe cuts to a point
            t = math.radians(32)
            c = [round(x + dx * math.cos(t) * 0.25, 4), round(h + math.sin(t) * 0.25, 4), round(dz * math.cos(t) * 0.25, 4)]
            rot = [0, 0, dx * 32] if dx else [-dz * 32, 0, 0]
            log.append(cube(f"axe{i}_{k}", c, [0.5, 1.2, 0.5], W4, rotate=rot, mode="sub", round=0))
        s.append(group(f"stake{i}", log))
        for y, z in ((1.0, 0.16), (2.3, -0.16)):  # peg lashing each log to the rails
            s.append(cube(f"lash{i}_{y}", [x, y, z * 1.12], [0.09, 0.24, 0.12], "#d2b98a", round=0.3))
    s += [cube("rail_in", [0, 1.0, 0.16], [3.2, 0.16, 0.12], W3, round=0),
          cube("rail_out", [0, 2.3, -0.16], [3.2, 0.16, 0.12], W3, round=0)]
    # walkway behind (toward the viewer), deck 1 m below the tips
    for k, z in enumerate((0.27, 0.49, 0.71, 0.93)):
        s.append(cube(f"plank{k}", [0, 1.82, z], [3.2, 0.09, 0.205], W4 if k % 2 else W2, round=0))
    s.append(cube("ledger", [0, 1.71, 0.19], [3.2, 0.14, 0.14], W3, round=0))
    for x in (-0.75, 0.75):
        s += [cube(f"post{x}", [x, 0.9, 0.9], [0.18, 1.8, 0.18], W1, round=0.08),
              cube(f"pad{x}", [x, 0.07, 0.9], [0.3, 0.14, 0.3], W3, round=0.1),
              cube(f"joist{x}", [x, 1.7, 0.55], [0.15, 0.15, 0.98], W3),
              rod(f"brace{x}", [x, 1.05, 0.9], [x, 1.66, 0.3], 0.065, W3),
              rod(f"peg{x}", [x - 0.12, 1.7, 0.9], [x + 0.12, 1.7, 0.9], 0.03, W4)]
    s.append(cube("trim", [0, 2, 0], [3.0, 6, 4], W4, mode="intersect", round=0))  # clean ends so it tiles
    return {"layers": [layer("Wood", s, 0.85)]}


def shrine():
    s = []
    for i, (y0, y1, w) in enumerate(((0.0, 0.2, 1.3), (0.2, 0.38, 1.02), (0.38, 0.54, 0.76))):
        ym = (y0 + y1) / 2
        step = [cube(f"step{i}", [0, ym, 0], [w, y1 - y0, w], (ST, ST2, ST)[i], round=0.04)]
        for j, o in enumerate((-w / 4, w / 4) if i != 1 else (-w / 6, w / 6)):
            for side in (-1, 1):
                step += [cube(f"jz{i}_{j}_{side}", [o, ym, side * w / 2], [0.022, y1 - y0 + 0.02, 0.05], DK, mode="sub", round=0),
                         cube(f"jx{i}_{j}_{side}", [side * w / 2, ym, o], [0.05, y1 - y0 + 0.02, 0.022], DK, mode="sub", round=0)]
        s.append(group(f"tier{i}", step))
    # shrine block with a pointed niche in front and sunk panels on the other faces
    block = [cube("die", [0, 0.98, 0], [0.58, 0.88, 0.5], ST2, round=0.03),
             pointed_void("niche", 0, 0.76, 1.06, 0.17, 0.07, 0.4, DK),
             cube("panel_s", [0.29, 0.98, 0], [0.08, 0.62, 0.3], ST, mode="sub", round=0),
             cube("panel_s2", [-0.29, 0.98, 0], [0.08, 0.62, 0.3], ST, mode="sub", round=0),
             cube("panel_b", [0, 0.98, -0.25], [0.36, 0.62, 0.08], ST, mode="sub", round=0)]
    s.append(group("socket", block))
    s += [pointed_ring("arch", 0, 1.06, 0.17, 0.07, 0.255, 0.05, ST3, 2),
          cube("niche_sill", [0, 0.74, 0.27], [0.46, 0.07, 0.12], ST3, round=0.2),
          cube("lamp", [0, 0.81, 0.17], [0.13, 0.07, 0.11], ST3, round=0.3),
          ball("flame", [0, 0.875, 0.17], [0.06, 0.1, 0.06], ST3),
          cube("base_mould", [0, 0.58, 0], [0.68, 0.08, 0.6], ST3, round=0.15),
          cube("cornice", [0, 1.45, 0], [0.72, 0.09, 0.64], ST3, round=0.1)]
    cap = [cube("capb", [0, 1.63, 0], [0.62, 0.28, 0.54], ST, round=0)]
    for side in (-1, 1):
        cap += [cube(f"cx{side}", [side * 0.42, 1.80, 0], [0.44, 0.44, 0.8], ST, rotate=[0, 0, 45], mode="sub", round=0),
                cube(f"cz{side}", [0, 1.80, side * 0.38], [0.8, 0.44, 0.44], ST, rotate=[45, 0, 0], mode="sub", round=0)]
    s.append(group("cap", cap))
    s += [cube("collar", [0, 1.77, 0], [0.24, 0.12, 0.22], ST3, round=0.15),
          cube("shaft", [0, 2.11, 0], [0.14, 0.78, 0.13], ST2, round=0.12),
          cube("arm", [0, 2.22, 0], [0.62, 0.13, 0.12], ST2, round=0.05),
          rod("ring_boss", [0, 2.22, -0.085], [0, 2.22, 0.085], 0.085, ST3, round=0.15)]
    s.append(group("wheel", [rod("wo", [0, 2.22, -0.045], [0, 2.22, 0.045], 0.22, ST),
                             rod("wi", [0, 2.22, -0.1], [0, 2.22, 0.1], 0.155, ST, mode="sub")]))
    for n, at, size in (("end_t", [0, 2.49, 0], [0.19, 0.07, 0.16]), ("end_l", [-0.31, 2.22, 0], [0.07, 0.19, 0.16]), ("end_r", [0.31, 2.22, 0], [0.07, 0.19, 0.16])):
        s.append(cube(n, at, size, ST3, round=0.15))
    return {"layers": [layer("Stone", s, 0.9)]}


if __name__ == "__main__":
    for i, f in (("market_stall", stall), ("palisade", palisade), ("wayside_shrine", shrine)):
        if len(sys.argv) > 1 and i not in sys.argv[1:]:
            continue
        (ROOT_M / "architecture/village" / i / "candidates/c01.json").write_text(json.dumps(f(), indent=1))
