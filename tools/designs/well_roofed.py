"""Medieval batch 9: roofed village well, coopered barrel, stave bucket.
    python tools/designs/well_roofed.py well_roofed|barrel|bucket   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ST, ST2, ST3, DK, ROOT_M, group, ring, around, around_point, round_courses
from hand_batch4 import cube, rod, ball, layer

OAK, OAK2 = "#9c744a", "#b08858"  # lighter than med_lib: the user dislikes very dark layers
IRON, IRON2, ROPE, SHINGLE, SHINGLE2 = "#8b8f96", "#a2a6ad", "#cfb887", "#a96c49", "#bd8158"


def lathe(n, fn, y0, y1, off, c, pts=9, **k):
    """Turned body whose radius at height y is fn(y) + off."""
    mid = (y0 + y1) / 2
    prof = [[round(fn(y0 + (y1 - y0) * i / (pts - 1)) + off, 4), round(y0 + (y1 - y0) * i / (pts - 1) - mid, 4)] for i in range(pts)]
    return {"name": n, "brush": "lathe", "at": [0, round(mid, 4), 0], "color": c, "profile": prof, **k}


def joints(n, fn, y0, y1, count, depth, c):
    """Stave joints of even depth on a turned body: radial plates kept only near the surface."""
    plates = []
    for i, a, p in around(count, fn((y0 + y1) / 2), round((y0 + y1) / 2, 4)):
        plates.append(cube(f"{n}p{i}", p, [0.009, round(y1 - y0, 4), 0.14], c, rotate=[0, a, 0], round=0))
    return group(n, [lathe(n + "o", fn, y0, y1, 0.03, c), lathe(n + "i", fn, y0 - 0.05, y1 + 0.05, -depth, c, mode="sub"),
                     group(n + "r", plates, mode="intersect")], mode="sub")


def sharp(o):
    """Geode defaults to blend 0.02 and round 0.1, which melts small props."""
    o["blend"] = 0
    if "brush" in o and o["brush"] != "lathe":
        o["round"] = min(o.get("round", 0), 0.05)
    for k in o.get("children", []):
        sharp(k)
    return o


def barrel():
    R = lambda y: 0.375 - 0.07 * ((y - 0.5) / 0.5) ** 2
    w = [lathe("body", R, 0, 1.0, 0, OAK2),
         joints("st", R, -0.02, 1.02, 18, 0.012, OAK),
         rod("top", [0, 0.955, 0], [0, 1.1, 0], 0.27, OAK, mode="sub", round=0),
         rod("bot", [0, -0.1, 0], [0, 0.045, 0], 0.27, OAK, mode="sub", round=0)]
    for i, x in enumerate((-0.13, 0.0, 0.13)):  # head boards
        w.append(cube(f"seam{i}" if x else "seam1", [x + 0.065, 0.955, 0], [0.009, 0.024, 0.56], OAK, mode="sub", round=0))
    zb = R(0.5)
    w += [rod("bung_boss", [0, 0.5, zb - 0.05], [0, 0.5, zb + 0.012], 0.055, OAK, round=0.1),
          rod("bung_gap", [0, 0.5, zb - 0.01], [0, 0.5, zb + 0.1], 0.041, "#6e5034", mode="sub"),
          rod("bung", [0, 0.5, zb - 0.04], [0, 0.5, zb + 0.035], 0.033, "#a57c4e", round=0.15)]
    m = []
    for i, (y0, y1) in enumerate(((0.04, 0.11), (0.25, 0.3), (0.7, 0.75), (0.89, 0.96))):
        m.append(group(f"hoop{i}", [lathe(f"ho{i}", R, y0, y1, 0.014, IRON, 3), lathe(f"hi{i}", R, y0 - 0.05, y1 + 0.05, -0.02, IRON, 5, mode="sub")]))
        ym = (y0 + y1) / 2
        for k, a in enumerate((18, 138, 258)):  # rivets at the hoop lap
            m.append(ball(f"riv{i}_{k}", around_point(R(ym) + 0.014, a + 7 * i, round(ym, 3)), 0.024, IRON2))
    return {"layers": [layer("Wood", w, 0.75), {"name": "Metal", "roughness": 0.5, "metallic": 1, "shapes": m}]}


def bucket():
    R = lambda y: 0.14 + 0.035 * y / 0.3
    w = [lathe("body", R, 0, 0.41, 0, OAK2, 3),
         group("rim", [rod("above", [0, 0.3, 0], [0, 0.6, 0], 0.4, OAK, round=0),
                       cube("keep", [0, 0.45, 0], [0.8, 0.4, 0.09], OAK, mode="sub", round=0)], mode="sub"),
         joints("st", R, -0.02, 0.43, 14, 0.008, OAK),
         lathe("hollow", R, 0.035, 0.5, -0.028, OAK, 3, mode="sub"),
         joints("in", lambda y: R(y) - 0.05, 0.036, 0.43, 14, 0.008, OAK),
         *[cube(f"floor{i}", [0, 0.035, z], [0.4, 0.012, 0.007], OAK, mode="sub", round=0) for i, z in enumerate((-0.04, 0.045))],
         rod("base_recess", [0, -0.1, 0], [0, 0.018, 0], 0.11, OAK, mode="sub", round=0),
         # round the ear tops
         group("earcut", [cube("ec", [0, 0.43, 0], [0.6, 0.12, 0.2], OAK),
                          rod("ek", [-0.4, 0.365, 0], [0.4, 0.365, 0], 0.05, OAK, mode="sub", round=0)], mode="sub"),
         rod("eyes", [-0.3, 0.365, 0], [0.3, 0.365, 0], 0.017, OAK, mode="sub"),
         rod("bar", [-0.21, 0.365, 0], [0.21, 0.365, 0], 0.019, OAK, round=0.15),
         rod("grip", [-0.05, 0.365, 0], [0.05, 0.365, 0], 0.028, OAK, round=0.3),
         rod("rope_hole", [0, 0.3, 0], [0, 0.45, 0], 0.011, "#6e5034", mode="sub")]
    for x in (-1, 1):
        w.append(rod(f"collar{x + 1}", [x * 0.181, 0.365, 0], [x * 0.2, 0.365, 0], 0.028, OAK, round=0.2))
    m = []
    for i, (y0, y1) in enumerate(((0.035, 0.07), (0.23, 0.265))):
        m.append(group(f"hoop{i}", [lathe(f"ho{i}", R, y0, y1, 0.004, IRON, 3), lathe(f"hi{i}", R, y0 - 0.03, y1 + 0.03, -0.012, IRON, 3, mode="sub")]))
        for k, a in enumerate((20, 150, 265)):
            m.append(ball(f"riv{i}_{k}", around_point(R((y0 + y1) / 2) + 0.003, a, round((y0 + y1) / 2, 4)), 0.012, IRON2))
    w, m = [sharp(o) for o in w], [sharp(o) for o in m]
    return {"layers": [layer("Wood", w, 0.75), {"name": "Metal", "roughness": 0.5, "metallic": 1, "shapes": m}]}


def well_roofed():
    s = [rod("step", [0, 0, 0], [0, 0.14, 0], 1.12, ST2, round=0.15),
         rod("drum", [0, 0.1, 0], [0, 0.84, 0], 0.92, ST, round=0),
         *round_courses("c", 0.92, 0.14, 0.82, ST, 0.23, 11),
         ring("coping", 0.82, 0.97, 1.01, 0.6, ST3),
         rod("bore", [0, 0.2, 0], [0, 1.2, 0], 0.66, DK, mode="sub")]
    s += [ring(f"inbed{i}", y, y + 0.025, 0.69, 0.6, DK, mode="sub") for i, y in enumerate((0.36, 0.59))]
    for i, a, p in around(12, 0.83, 0.97):
        s.append(cube(f"copej{i}", around_point(0.84, a + 15, 0.9), [0.022, 0.2, 0.5], ST, rotate=[0, a + 15, 0], mode="sub", round=0))
    for i, a, p in around(8, 1.04, 0.14):
        s.append(cube(f"stepj{i}", around_point(1.05, a + 22, 0.09), [0.022, 0.14, 0.22], ST, rotate=[0, a + 22, 0], mode="sub", round=0))

    w, m, t = [], [], []
    for x in (-1, 1):
        k = "r" if x > 0 else "l"
        w += [cube("post" + k, [x * 0.82, 1.55, 0], [0.17, 1.35, 0.17], OAK, round=0.08),
              cube("shoe" + k, [x * 0.82, 1.02, 0], [0.24, 0.14, 0.24], OAK2, round=0.08),
              cube("tie" + k, [x * 0.82, 2.22, 0], [0.14, 0.17, 1.36], OAK2, round=0.06),
              cube("king" + k, [x * 0.82, 2.46, 0], [0.11, 0.48, 0.11], OAK, round=0.05)]
        for z in (-1, 1):  # knee braces to the tie beam
            w.append(rod(f"brace{k}{z + 1}", [x * 0.82, 1.85, z * 0.03], [x * 0.82, 2.18, z * 0.4], 0.045, OAK2, round=0.1))
    for z in (-1, 1):
        w.append(cube(f"plate{z + 1}", [0, 2.29, z * 0.58], [2.0, 0.22, 0.11], OAK, round=0.06))
    w.append(cube("ridge", [0, 2.68, 0], [2.04, 0.12, 0.12], OAK, round=0.06))

    # windlass: drum with end flanges, axle through both posts, rope wound on it
    y = 1.5
    w += [rod("axle", [-0.98, y, 0], [1.08, y, 0], 0.05, OAK2, round=0.1),
          rod("wdrum", [-0.6, y, 0], [0.6, y, 0], 0.13, OAK2, round=0.05)]
    for i, a, p in around(10, 1, 0):
        w.append(cube(f"drumj{i}", [0, round(y + 0.135 * math.cos(math.radians(a)), 4), round(0.135 * math.sin(math.radians(a)), 4)],
                      [1.3, 0.022, 0.012], OAK, rotate=[a, 0, 0], mode="sub", round=0))
    for x in (-1, 1):
        w.append(rod(f"flange{x + 1}", [x * 0.58, y, 0], [x * 0.66, y, 0], 0.17, OAK, round=0.1))
        m.append(rod(f"bearing{x + 1}", [x * 0.715, y, 0], [x * 0.745, y, 0], 0.085, IRON, round=0.1))  # proud bearing plate on the post
        m.append(rod(f"outer{x + 1}", [x * 0.9, y, 0], [x * 0.93, y, 0], 0.085, IRON, round=0.1))
        m.append(rod(f"washer{x + 1}", [x * 0.66, y, 0], [x * 0.69, y, 0], 0.062, IRON2, round=0.1))  # seam between drum and bearing
    for i in range(8):
        x0 = -0.3 + 0.062 * i
        w.append(rod(f"coil{i}", [x0, y, 0], [x0 + 0.056, y, 0], 0.158, ROPE, round=0.45))
    w += [rod("fall", [0.19, y, 0.14], [0.19, 1.04, 0.14], 0.025, ROPE),
          rod("knot", [0.19, 1.0, 0.14], [0.19, 1.1, 0.14], 0.045, ROPE, round=0.6)]
    # bucket ring on the rope end, resting on the coping inside edge
    m += [rod("hub", [1.04, y, 0], [1.11, y, 0], 0.075, IRON, round=0.15),
          cube("arm", [1.09, y - 0.15, 0], [0.05, 0.36, 0.07], IRON, round=0.15),
          rod("handle", [1.08, y - 0.3, 0], [1.33, y - 0.3, 0], 0.028, IRON2, round=0.2)]
    w.append(rod("grip", [1.14, y - 0.3, 0], [1.31, y - 0.3, 0], 0.045, OAK, round=0.3))

    # shingle roof: boarded deck plus overlapping courses on both slopes
    ry, ey, ez = 2.78, 2.22, 0.82
    pitch = math.degrees(math.atan2(ry - ey, ez))
    length = math.hypot(ry - ey, ez)
    c, sn = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    for z in (-1, 1):
        k = "f" if z > 0 else "b"

        def at(d, up):  # d down the slope from the ridge, up along the roof normal
            return [0, round(ry - d * sn + up * c, 4), round(z * (d * c + up * sn), 4)]
        t.append(cube("deck" + k, at(length / 2, 0), [2.2, 0.05, round(length, 4)], SHINGLE, rotate=[z * pitch, 0, 0], round=0))
        n = 5
        for i in range(n):
            step = length / n
            kids = [cube(f"sh{k}{i}", [0, 0, 0], [2.26, 0.04, round(step + 0.05, 4)], SHINGLE2 if i % 2 else SHINGLE, round=0.1)]
            x = -1.13 + (0.2 if i % 2 else 0.1)
            j = 0
            while x < 1.1:
                kids.append(cube(f"g{k}{i}_{j}", [round(x, 3), 0, 0.03], [0.018, 0.1, round(step, 4)], SHINGLE, mode="sub", round=0))
                x, j = x + 0.2, j + 1
            t.append(group(f"course{k}{i}", kids, at=at((i + 0.5) * step + 0.01, 0.045), rotate=[z * (pitch - 5), 0, 0]))
        for x in (-1, 1):
            p = at(length / 2, -0.03)
            w.append(cube(f"barge{k}{x + 1}", [x * 1.09, p[1], p[2]], [0.08, 0.12, round(length, 4)], OAK2, rotate=[z * pitch, 0, 0], round=0.1))
    t.append(cube("cap", [0, ry + 0.075, 0], [2.3, 0.11, 0.11], "#7c4a32", rotate=[45, 0, 0], round=0.1))
    return {"layers": [layer("Stone", s, 0.9), layer("Wood", w, 0.75), layer("Tile", t, 0.7),
                       {"name": "Metal", "roughness": 0.5, "metallic": 1, "shapes": m}]}


DIRS = {"well_roofed": "architecture/village/well_roofed", "barrel": "props/containers/barrel", "bucket": "props/containers/bucket"}

if __name__ == "__main__":
    n = sys.argv[1]
    json.dump(globals()[n](), open(ROOT_M / DIRS[n] / "candidates" / "c01.json", "w"), indent=1)
