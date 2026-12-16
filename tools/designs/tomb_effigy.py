"""Medieval batch 15: chest tomb with effigy, ox cart wheel, anvil on stump.
    python tools/designs/tomb_effigy.py   -> writes candidates/c01.json for all three
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ROOT_M, group, around, around_point, pointed_void, ring
from hand_batch4 import cube, rod, ball, layer
from well_roofed import sharp, IRON, IRON2
from cauldron import metal

ST, ST2, ST3, STF = "#bab3a2", "#c9c2b0", "#d8d1be", "#e8e2d0"
OAK, OAK2, OAK3 = "#ad8456", "#bf9765", "#cfab78"  # lighter: the user dislikes very dark layers


def tomb():
    # chest 2.1 x 0.86, lid top at 0.89
    w = [cube("plinth", [0, 0.07, 0], [2.24, 0.14, 1.0], ST2, round=0),
         cube("plinth_step", [0, 0.17, 0], [2.16, 0.08, 0.92], ST3, round=0.04),
         cube("chest", [0, 0.48, 0], [2.04, 0.58, 0.8], ST, round=0)]
    # arcades: five niches a long side, two an end, with a little colonnette ridge left between
    for i in range(5):
        x = round(-0.76 + 0.38 * i, 2)
        w.append(pointed_void(f"n{i}", x, 0.26, 0.48, 0.135, 0.32, 0.5, ST))
        w[-1]["mirror"] = "z"
    for i, x in enumerate((-0.19, 0.19)):
        v = pointed_void(f"e{i}", x, 0.26, 0.48, 0.135, 0.94, 1.12, ST)
        w.append(group(f"end{i}", [dict(v, mode="add")], rotate=[0, 90, 0], mode="sub"))
        v2 = pointed_void(f"f{i}", x, 0.26, 0.48, 0.135, -1.12, -0.94, ST)
        w.append(group(f"endb{i}", [dict(v2, mode="add")], rotate=[0, 90, 0], mode="sub"))
    for i in range(5):  # shield boss in each niche
        x = round(-0.76 + 0.38 * i, 2)
        w.append(cube(f"shield{i}", [x, 0.45, 0.325], [0.12, 0.14, 0.05], ST3, round=0.02, mirror="z"))
        w.append(cube(f"shieldpt{i}", [x, 0.38, 0.325], [0.085, 0.085, 0.049], ST3, round=0, rotate=[0, 0, 45], mirror="z"))
    w += [cube("neck_mould", [0, 0.755, 0], [2.1, 0.05, 0.86], ST2, round=0),
          cube("lid", [0, 0.835, 0], [2.24, 0.11, 1.0], ST3, round=0),
          cube("lid_groove", [0, 0.835, 0.5], [2.3, 0.03, 0.05], ST2, mode="sub", round=0, mirror="z"),
          cube("lid_groove_e", [1.12, 0.835, 0], [0.05, 0.03, 1.06], ST2, mode="sub", round=0, mirror="x"),
          cube("bed", [0, 0.905, 0], [2.04, 0.04, 0.78], ST2, round=0)]
    # the effigy, head toward -X
    b = 0.92
    robe = group("robe", [
        {"name": "gown", "brush": "lathe", "at": [0.24, b + 0.02, 0], "color": STF, "rotate": [0, 0, -90],
         "profile": [[0.17, -0.4], [0.185, -0.25], [0.14, 0.12], [0.15, 0.27], [0.19, 0.42]]},
        cube("flat", [0.24, b - 0.2, 0], [1.2, 0.4, 0.6], STF, mode="sub"),
        *[rod(f"fold{k}{j}", [x0, b + 0.02 + r0, k * r0 * 0.4], [x1, b + 0.02 + r1, k * r1 * 0.4], 0.022, STF, mode="sub")
          for k in (-1, 0, 1) for j, (x0, r0, x1, r1) in enumerate(((-0.03, 0.184, 0.36, 0.14), (0.36, 0.14, 0.69, 0.192)))]])
    chest = group("chest", [
        {"name": "trunk", "brush": "lathe", "at": [-0.33, b + 0.02, 0], "color": STF, "rotate": [0, 0, -90],
         "profile": [[0.15, -0.23], [0.21, -0.14], [0.21, -0.02], [0.165, 0.2]]},
        cube("flat2", [-0.33, b - 0.2, 0], [0.7, 0.4, 0.6], STF, mode="sub")])
    w += [cube("pillow2", [-0.78, b + 0.025, 0], [0.36, 0.07, 0.56], ST3, round=0.04),
          cube("pillow", [-0.78, b + 0.075, 0], [0.29, 0.06, 0.46], ST2, round=0.05),
          ball("veil", [-0.76, b + 0.17, 0], [0.24, 0.17, 0.32], ST2),
          ball("head", [-0.72, b + 0.19, 0], [0.24, 0.19, 0.2], STF),
          rod("circlet", [-0.79, b + 0.19, 0], [-0.755, b + 0.19, 0], 0.11, ST3),
          rod("neck", [-0.66, b + 0.13, 0], [-0.52, b + 0.11, 0], 0.065, STF),
          chest, robe,
          rod("belt", [-0.14, b + 0.02, 0], [-0.085, b + 0.02, 0], 0.175, ST2)]
    for s in (-1, 1):
        k = "r" if s > 0 else "l"
        w += [ball("shoulder" + k, [-0.47, b + 0.08, s * 0.19], [0.17, 0.17, 0.15], STF),
              rod("arm" + k, [-0.46, b + 0.08, s * 0.215], [-0.19, b + 0.07, s * 0.2], 0.058, ST3),
              rod("fore" + k, [-0.19, b + 0.08, s * 0.2], [-0.33, b + 0.22, s * 0.045], 0.047, ST3),
              cube("foot" + k, [0.69, b + 0.11, s * 0.07], [0.1, 0.23, 0.11], STF, round=0.05, rotate=[0, 0, -10])]
    w += [{"name": "hands", "brush": "lathe", "at": [-0.37, b + 0.265, 0], "color": STF, "rotate": [0, 0, 35],
           "profile": [[0.052, -0.07], [0.045, 0.01], [0.0, 0.085]]},
          # the dog at the feet, lying across
          rod("dog_body", [0.87, b + 0.055, -0.19], [0.87, b + 0.055, 0.13], 0.075, ST2),
          ball("dog_haunch", [0.87, b + 0.065, -0.17], [0.18, 0.17, 0.18], ST2),
          ball("dog_head", [0.86, b + 0.13, 0.19], [0.15, 0.14, 0.14], ST2),
          rod("dog_snout", [0.86, b + 0.11, 0.21], [0.86, b + 0.09, 0.31], 0.035, ST2),
          cube("dog_ears", [0.86, b + 0.2, 0.17], [0.17, 0.05, 0.035], ST2, round=0.02)]
    return {"layers": [layer("Stone", [sharp(o) for o in w], 0.85)]}


def disc(n, z0, z1, r, c, y=0.65, **k):
    return rod(n, [0, y, z0], [0, y, z1], r, c, **k)


def wheel():
    Y, R, RI = 0.65, 0.63, 0.505  # felloe outer / inner radius; tyre takes it to 0.65
    fel = [disc("o", -0.065, 0.065, R, OAK), disc("i", -0.2, 0.2, RI, OAK, mode="sub")]
    for i in range(6):  # felloe joints, between pairs of spokes
        a = math.radians(60 * i)
        fel.append(cube(f"j{i}", [round(0.57 * math.sin(a), 4), round(Y + 0.57 * math.cos(a), 4), 0], [0.018, 0.16, 0.3], OAK, rotate=[0, 0, -60 * i], mode="sub"))
    w = [group("felloe", fel)]
    for i in range(12):
        a = math.radians(30 * i + 15)
        at = lambda r, z=0: [round(r * math.sin(a), 4), round(Y + r * math.cos(a), 4), z]
        w += [cube(f"spoke{i}", at(0.335), [0.078, 0.37, 0.06], OAK2 if i % 2 else OAK3, rotate=[0, 0, -(30 * i + 15)]),
              cube(f"tenon{i}", at(0.49), [0.1, 0.05, 0.085], OAK2, rotate=[0, 0, -(30 * i + 15)])]
    nave = [(0.115, -0.2), (0.15, -0.15), (0.185, -0.07), (0.19, 0.0), (0.185, 0.07), (0.15, 0.15), (0.115, 0.2)]
    w.append({"name": "nave", "brush": "lathe", "at": [0, Y, 0], "color": OAK, "profile": [list(p) for p in nave], "rotate": [90, 0, 0]})
    w.append(disc("bore", -0.5, 0.5, 0.062, OAK3, mode="sub"))
    m = [group("tyre", [disc("to", -0.075, 0.075, 0.65, IRON), disc("ti", -0.2, 0.2, R - 0.012, IRON, mode="sub")])]
    for s in (-1, 1):
        k = "f" if s > 0 else "b"
        for n, z, r in (("end", 0.17, 0.143), ("mid", 0.085, 0.192)):
            m.append(group(n + k, [disc(n + "o" + k, s * z - 0.022, s * z + 0.022, r, IRON2), disc(n + "i" + k, -0.5, 0.5, r - 0.03, IRON2, mode="sub")]))
        m.append(group("box" + k, [disc("bo" + k, s * 0.17, s * 0.212, 0.09, IRON), disc("bi" + k, -0.5, 0.5, 0.056, IRON, mode="sub")]))
    for i in range(12):  # strake nails on both rim faces
        a = math.radians(30 * i)
        for s in (-1, 1):
            m.append(ball(f"nail{i}{s + 1}", [round(0.57 * math.sin(a + 0.13), 4), round(Y + 0.57 * math.cos(a + 0.13), 4), s * 0.066], 0.036, IRON2))
    return {"layers": [layer("Wood", [sharp(o) for o in w], 0.75), metal(m)]}


def anvil():
    H = 0.55  # stump top
    w = [{"name": "stump", "brush": "lathe", "at": [0, H / 2, 0], "color": OAK, "profile": [[0.285, -0.275], [0.262, -0.19], [0.255, 0.0], [0.248, 0.275]]}]
    for i, a, p in around(13, 0.27, 0.27):  # bark furrows
        w.append(rod(f"bark{i}", around_point(0.266 + 0.006 * (i % 3), a, 0.11), around_point(0.26 + 0.006 * (i % 2), a + 6, 0.7), 0.024, OAK, mode="sub"))
    for i, a in enumerate((20, 150, 265)):  # drying checks
        w.append(cube(f"check{i}", around_point(0.23, a, H - 0.05), [0.018, 0.22, 0.14], OAK2, rotate=[0, a, 0], mode="sub"))
    w.append(ring("growth", H - 0.012, H + 0.1, 0.215, 0.195, OAK2, mode="sub"))
    w.append(rod("heart", [0, H - 0.02, 0], [0, H + 0.002, 0], 0.19, OAK3))
    m = []
    for n, y, r in (("lo", 0.11, 0.282), ("hi", 0.43, 0.268)):
        m.append(group("band" + n, [rod(n + "o", [0, y - 0.035, 0], [0, y + 0.035, 0], r, IRON), rod(n + "i", [0, -1, 0], [0, 2, 0], r - 0.04, IRON, mode="sub")]))
        for i, a, p in around(8, r, y):
            m.append(ball(f"{n}nail{i}", p, 0.034, IRON2))
    base = group("foot", [cube("fb", [0, H + 0.045, 0], [0.34, 0.11, 0.24], IRON),
                          rod("scx", [-0.5, H - 0.04, 0], [0.5, H - 0.04, 0], 0.06, IRON, mode="sub"),
                          rod("scz", [0, H - 0.05, -0.5], [0, H - 0.05, 0.5], 0.08, IRON, mode="sub")])
    waist = group("waist", [cube("wb", [0, H + 0.16, 0], [0.3, 0.15, 0.17], IRON),
                            rod("wx0", [-0.19, H + 0.16, -0.5], [-0.19, H + 0.16, 0.5], 0.08, IRON, mode="sub"),
                            rod("wx1", [0.19, H + 0.16, -0.5], [0.19, H + 0.16, 0.5], 0.08, IRON, mode="sub"),
                            rod("wz0", [-0.5, H + 0.16, 0.125], [0.5, H + 0.16, 0.125], 0.07, IRON, mode="sub"),
                            rod("wz1", [-0.5, H + 0.16, -0.125], [0.5, H + 0.16, -0.125], 0.07, IRON, mode="sub")])
    T = H + 0.35  # face top
    m += [base, waist,
          cube("body", [-0.03, T - 0.075, 0], [0.42, 0.13, 0.19], IRON),
          cube("face", [-0.05, T - 0.012, 0], [0.4, 0.024, 0.2], IRON2),
          cube("step", [0.2, T - 0.085, 0], [0.07, 0.11, 0.17], IRON),
          {"name": "horn", "brush": "lathe", "at": [0.36, T - 0.09, 0], "color": IRON2, "rotate": [0, 0, -90],
           "profile": [[0.082, -0.14], [0.07, -0.05], [0.042, 0.05], [0.0, 0.16]]},
          cube("horn_cut", [0.38, T + 0.07, 0], [0.34, 0.2, 0.3], IRON2, mode="sub"),
          cube("hardy", [-0.19, T, 0], [0.042, 0.11, 0.042], IRON, mode="sub"),
          rod("pritchel", [-0.11, T - 0.08, 0], [-0.11, T + 0.08, 0], 0.017, IRON, mode="sub"),
          cube("heel_under", [-0.27, T - 0.16, 0], [0.12, 0.09, 0.3], IRON, mode="sub", rotate=[0, 0, -28])]
    return {"layers": [layer("Wood", [sharp(o) for o in w], 0.75), metal(m)]}


if __name__ == "__main__":
    for t, f in (("props/religious/tomb_effigy", tomb), ("props/transport/cart_wheel_spoked", wheel), ("props/workshop/anvil_stump", anvil)):
        json.dump(f(), open(ROOT_M / t / "candidates" / "c01.json", "w"), indent=1)
