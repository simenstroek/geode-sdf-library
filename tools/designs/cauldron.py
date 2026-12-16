"""Medieval batch 10: iron cauldron, iron-strapped coffer, slatted crate.
    python tools/designs/cauldron.py   -> writes candidates/c01.json and c02.json for all three
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ROOT_M, group, ring, around, around_point
from hand_batch4 import cube, rod, ball, layer
from well_roofed import lathe, sharp, OAK, OAK2, IRON, IRON2

OAK3 = "#c29a68"


def metal(m):
    return {"name": "Metal", "roughness": 0.5, "metallic": 1, "shapes": [sharp(o) for o in m]}


def arc(n, at, r_out, r_in, depth, c, axis="z"):
    """Upper half of a flat ring standing in the plane normal to axis."""
    x, y, z = at
    d = (lambda t: ([x, y, z - t], [x, y, z + t])) if axis == "z" else (lambda t: ([x - t, y, z], [x + t, y, z]))
    return group(n, [rod(n + "o", *d(depth / 2), r_out, c), rod(n + "i", *d(depth), r_in, c, mode="sub"),
                     cube(n + "k", [x, y + r_out, z], [3 * r_out, 2 * r_out, 3 * r_out], c, mode="intersect")])


def cauldron():
    pts = [(0.0, 0.15), (0.2, 0.17), (0.31, 0.23), (0.37, 0.34), (0.355, 0.44), (0.31, 0.53), (0.305, 0.57), (0.34, 0.62)]
    body = {"name": "body", "brush": "lathe", "at": [0, 0.385, 0], "color": IRON,
            "profile": [[r, round(y - 0.385, 3)] for r, y in pts]}
    hollow = {"name": "hollow", "brush": "lathe", "at": [0, 0.45, 0], "color": IRON, "mode": "sub",
              "profile": [[0.0, -0.245], [0.2, -0.22], [0.305, -0.13], [0.32, -0.03], [0.265, 0.09], [0.27, 0.14], [0.315, 0.25]]}
    m = [body, hollow, ring("rim", 0.6, 0.65, 0.362, 0.292, IRON2),
         # casting seams: two raised bands on the belly
         ring("band", 0.405, 0.43, 0.367, 0.33, IRON2)]
    for i, a, p in around(3, 1, 0):
        a += 0  # one leg at the front
        m.append(rod(f"leg{i}", around_point(0.29, a, 0.045), around_point(0.23, a, 0.25), 0.05, IRON))
        m.append(rod(f"foot{i}", around_point(0.295, a, 0.0), around_point(0.295, a, 0.055), 0.066, IRON2, round=0.05))
    for x in (-1, 1):
        k = "r" if x > 0 else "l"
        m.append(cube("lug" + k, [x * 0.35, 0.605, 0], [0.07, 0.07, 0.21], IRON, round=0.05))
        m.append(arc("ear" + k, [x * 0.335, 0.635, 0], 0.095, 0.055, 0.045, IRON2, axis="x"))
        for z in (-1, 1):
            m.append(ball(f"riv{k}{z + 1}", [x * 0.385, 0.605, z * 0.07], 0.028, IRON2))
    return {"layers": [metal(m)]}


def chest_iron(bands=(-0.27, 0.27)):
    W, D, top, lid0, lid1 = 1.08, 0.58, 0.49, 0.518, 0.64
    w = [cube("body", [0, (0.05 + top) / 2, 0], [W, top - 0.05, D], OAK2, round=0.01),
         cube("gap", [0, 0.504, 0], [W - 0.07, 0.04, D - 0.07], OAK, round=0),
         cube("lid", [0, (lid0 + lid1) / 2, 0], [W + 0.06, lid1 - lid0, D + 0.06], OAK3, round=0.01)]
    for x in (-0.4, 0.4):
        w.append(cube(f"skid{x}", [x, 0.03, 0], [0.13, 0.06, D + 0.02], OAK, round=0.02))
    for k, y in enumerate((0.2, 0.35)):
        w.append(cube(f"plz{k}", [0, y, D / 2], [W + 0.1, 0.012, 0.024], OAK, mode="sub", mirror="z", round=0))
        w.append(cube(f"plx{k}", [W / 2, y, 0], [0.024, 0.012, D + 0.1], OAK, mode="sub", mirror="x", round=0))
    for k, z in enumerate((-0.1, 0.1)):
        w.append(cube(f"lidplank{k}", [0, lid1, z], [W + 0.1, 0.024, 0.012], OAK, mode="sub", round=0))

    m = []

    def rivet(n, at):
        m.append(ball(n, [round(v, 4) for v in at], 0.028, IRON2))

    fz, lz = D / 2, D / 2 + 0.03  # body and lid faces
    for i, x in enumerate(bands):
        for s in (-1, 1):
            k = f"{i}{'f' if s > 0 else 'b'}"
            m.append(cube("bs" + k, [x, 0.27, s * fz], [0.07, 0.44, 0.024], IRON, round=0))
            m.append(cube("ls" + k, [x, (lid0 + lid1) / 2, s * lz], [0.07, lid1 - lid0, 0.024], IRON, round=0))
            for j, y in enumerate((0.09, 0.27, 0.46)):
                rivet(f"rb{k}{j}", [x, y, s * (fz + 0.012)])
            rivet("rl" + k, [x, 0.575, s * (lz + 0.012)])
        m.append(cube(f"ts{i}", [x, lid1, 0], [0.07, 0.024, 2 * lz + 0.024], IRON, round=0))
        for j, z in enumerate((-0.2, 0, 0.2)):
            rivet(f"rt{i}{j}", [x, lid1 + 0.012, z])
        # hinge at the back of the strap: two body knuckles round a lid knuckle, on one pin
        hz = -lz - 0.012
        for j, (a, b) in enumerate(((-0.07, -0.028), (-0.022, 0.022), (0.028, 0.07))):
            m.append(rod(f"hinge{i}{j}", [x + a, 0.504, hz], [x + b, 0.504, hz], 0.03, IRON2 if j == 1 else IRON, round=0.05))
        m.append(rod(f"pin{i}", [x - 0.085, 0.504, hz], [x + 0.085, 0.504, hz], 0.013, IRON2))
    for x in (-1, 1):  # L-shaped corner straps, split at the lid seam
        for z in (-1, 1):
            k = f"{x + 1}{z + 1}"
            for n, hw, y0, y1 in (("c", W / 2, 0.05, top), ("l", W / 2 + 0.03, lid0, lid1)):
                hd = hw - W / 2 + D / 2
                m.append(cube(f"{n}f{k}", [x * (hw - 0.03), (y0 + y1) / 2, z * hd], [0.085, y1 - y0, 0.024], IRON, round=0))
                m.append(cube(f"{n}s{k}", [x * hw, (y0 + y1) / 2, z * (hd - 0.03)], [0.024, y1 - y0, 0.085], IRON, round=0))
            for j, y in enumerate((0.1, 0.27, 0.45, 0.578)):
                e = 0.03 if y > top else 0
                rivet(f"cr{k}{j}", [x * (W / 2 + e - 0.04), y, z * (D / 2 + e + 0.012)])
                rivet(f"cs{k}{j}", [x * (W / 2 + e + 0.012), y, z * (D / 2 + e - 0.04)])
    # lock: plate on the body, hasp hanging from the lid over the seam, staple and keyhole
    m += [cube("lockplate", [0, 0.39, fz + 0.006], [0.2, 0.18, 0.028], IRON, round=0.02),
          cube("hasp", [0, 0.51, lz + 0.012], [0.065, 0.19, 0.022], IRON2, round=0.02),
          rod("haspknuckle", [-0.05, 0.605, lz + 0.014], [0.05, 0.605, lz + 0.014], 0.02, IRON),
          rod("staple", [0, 0.44, lz], [0, 0.44, lz + 0.045], 0.018, IRON),
          rod("keyh", [0, 0.362, 0.2], [0, 0.362, 0.5], 0.017, IRON, mode="sub"),
          cube("keyslot", [0, 0.34, fz + 0.02], [0.014, 0.045, 0.06], IRON, mode="sub", round=0)]
    for j, (x, y) in enumerate(((-0.075, 0.325), (0.075, 0.325), (-0.075, 0.455), (0.075, 0.455))):
        rivet(f"lr{j}", [x, y, fz + 0.02])
    for x in (-1, 1):  # ring handles on the ends
        k = "r" if x > 0 else "l"
        px = x * (W / 2 + 0.006)
        m.append(cube("hplate" + k, [px, 0.36, 0], [0.028, 0.1, 0.16], IRON, round=0.02))
        m.append(rod("eye" + k, [x * 0.55, 0.36, -0.045], [x * 0.55, 0.36, 0.045], 0.022, IRON2))
        hx = x * (W / 2 + 0.036)
        m.append(group("hring" + k, [rod("o" + k, [hx - 0.014, 0.28, 0], [hx + 0.014, 0.28, 0], 0.095, IRON2),
                                     rod("i" + k, [hx - 0.1, 0.28, 0], [hx + 0.1, 0.28, 0], 0.062, IRON2, mode="sub")]))
    return {"layers": [layer("Wood", [sharp(o) for o in w], 0.75), metal(m)]}


def crate_slatted(W=0.8, H=0.6, D=0.6, slats=3, lid=True):
    w, t = [], 0.07
    hw, hd = W / 2, D / 2
    for x in (-1, 1):
        for z in (-1, 1):
            w.append(cube(f"post{x}{z}", [x * (hw - t / 2), H / 2, z * (hd - t / 2)], [t, H, t], OAK, round=0.04))
    w.append(cube("floor", [0, 0.055, 0], [W - 0.05, 0.035, D - 0.05], OAK2, round=0))
    y0, y1, rail = 0.02, H - 0.02, 0.07
    pitch = (y1 - y0) / slats
    for axis, half, span in (("z", hd, W), ("x", hw, D)):
        for s in (-1, 1):
            k = f"{axis}{s + 1}"

            def box(n, u, y, v, du, dy, dv, c, **kw):  # u along the face, v = distance out from the centre
                at, size = ([u, y, s * v], [du, dy, dv]) if axis == "z" else ([s * v, y, u], [dv, dy, du])
                return cube(n, [round(a, 4) for a in at], [round(a, 4) for a in size], c, **kw)
            for i in range(slats):
                y = y0 + pitch * (i + 0.5)
                w.append(box(f"slat{k}{i}", 0, y, half - 0.045, span - 0.06, pitch - 0.035, 0.028, OAK3 if i % 2 else OAK2, round=0.03))
                for u in (-1, 1):
                    w.append(box(f"nail{k}{i}{u}", u * (span / 2 - t / 2), y, half + 0.001, 0.02, 0.02, 0.012, OAK2, round=0))
            for n, y in (("bot", y0 + rail / 2), ("top", y1 - rail / 2)):
                w.append(box(n + k, 0, y, half - 0.022, span - t, rail, 0.032, OAK, round=0.04))
            ow, oh = span - 2 * t, y1 - y0 - 2 * rail
            ang = math.degrees(math.atan2(oh, ow)) * s * (1 if axis == "z" else -1)
            rot = [0, 0, round(ang, 2)] if axis == "z" else [round(-ang, 2), 0, 0]
            L = math.hypot(ow, oh) + 0.1
            w.append(group("brace" + k, [box("bar" + k, 0, H / 2, half - 0.024, L if axis == "z" else L, 0.075, 0.028, OAK, rotate=rot, round=0),
                                         box("clip" + k, 0, H / 2, half - 0.024, ow + 0.02, oh + 0.02, 0.1, OAK, mode="intersect", round=0)]))
    if lid:
        n = 4
        step = (D - 0.02) / n
        for i in range(n):
            w.append(cube(f"lid{i}", [0, round(H + 0.012, 4), round(-hd + 0.01 + step * (i + 0.5), 4)], [W - 0.01, 0.03, round(step - 0.02, 4)], OAK3 if i % 2 else OAK2, round=0.03))
        for x in (-1, 1):
            w.append(cube(f"batten{x}", [x * (hw - 0.09), H + 0.038, 0], [0.08, 0.028, D - 0.01], OAK, round=0.04))
            for i in range(n):
                w.append(cube(f"lnail{x}{i}", [x * (hw - 0.09), H + 0.053, round(-hd + 0.01 + step * (i + 0.5), 4)], [0.02, 0.012, 0.02], OAK2, round=0))
    return {"layers": [layer("Wood", [sharp(o) for o in w], 0.8)]}


if __name__ == "__main__":
    for n, specs in (("cauldron", (cauldron(),)),
                     ("chest_iron", (chest_iron(), chest_iron(bands=(-0.3, -0.15, 0.15, 0.3)))),
                     ("crate_slatted", (crate_slatted(), crate_slatted(H=0.5, W=0.9, slats=2, lid=False)))):
        for i, s in enumerate(specs):
            json.dump(s, open(ROOT_M / "props/containers" / n / "candidates" / f"c0{i + 1}.json", "w"), indent=1)
