"""Medieval: packhorse bridge span, cushion capital, foliate capital.
    python tools/designs/bridge_stone.py   -> writes candidates/cNN.json for all three
"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from med_lib import ST, ST2, ST3, DK, ROOT_M, ashlar, group
from hand_batch4 import cube, rod, ball, layer
from hand_batch11 import around_point


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": at, "color": col, "profile": prof, **k}


def disc(n, y, r, col, z0, z1, **k):
    return rod(n, [0, y, z0], [0, y, z1], r, col, **k)


def shell(n, y, r0, r1, z0, z1, col, x=3.0, joints=(), **k):
    """Arc band around a z-axis centre at height y, clipped to |x| <= x, with radial joints (degrees from vertical)."""
    kids = [disc(n + "o", y, r1, col, z0, z1), disc(n + "i", y, r0, col, z0 - 0.3, z1 + 0.3, mode="sub"),
            cube(n + "c", [0, 2.5, (z0 + z1) / 2], [2 * x, 5, z1 - z0 + 0.2], col, mode="intersect", round=0)]
    for i, a in enumerate(joints):
        s, c, m = math.sin(math.radians(a)), math.cos(math.radians(a)), (r0 + r1) / 2
        kids.append(cube(f"{n}j{i}", [round(m * s, 4), round(y + m * c, 4), (z0 + z1) / 2], [0.028, r1 - r0 + 0.04, z1 - z0 + 0.1], col,
                         rotate=[0, 0, round(-a, 3)], mode="sub", round=0))
    return group(n, kids, **k)


# ---------------------------------------------------------------- packhorse bridge
def bridge_stone():
    R, cy = 2.225, -0.625          # segmental arch: crown 1.6
    H, hy = 6.025, -3.875          # humped road: ends 1.35, crown 2.15
    body = [cube("mass", [0, 1.2, 0], [6, 2.4, 1.6], ST, round=0), disc("hump", hy, H, ST, -1, 1, mode="intersect"),
            *ashlar("f", -3, 3, 0, 2.1, 0.8, ST, 0.3, 0.6), *ashlar("b", -3, 3, 0, 2.1, -0.8, ST, 0.3, 0.6),
            disc("void", cy, R, ST, -1.2, 1.2, mode="sub")]
    for i in range(-57, 58, 3):  # setts: cross joints over the deck, staggered half to half
        for side, z in enumerate((-0.28, 0.28)):
            a = math.radians((i + 1.5 * side) / 2)
            body.append(cube(f"sett{i}_{side}", [round(H * math.sin(a), 4), round(hy + H * math.cos(a), 4), z], [0.028, 0.05, 0.56], DK,
                             rotate=[0, 0, round(-math.degrees(a), 3)], mode="sub", round=0))
    body.append(group("seam", [disc("so", hy, H + 0.1, DK, -0.013, 0.013), disc("si", hy, H - 0.022, DK, -0.1, 0.1, mode="sub")], mode="sub"))
    ring = shell("vous", cy, R, R + 0.32, -0.815, 0.815, ST2, joints=[s * (7.5 + 10 * i) for s in (-1, 1) for i in range(7)])
    for z in (-0.27, 0.27):  # soffit joints
        ring["children"].append(group(f"soffit{int(z > 0)}", [disc("so", cy, R + 0.03, DK, z - 0.012, z + 0.012),
                                                                disc("si", cy, R - 0.1, DK, z - 0.1, z + 0.1, mode="sub")], mode="sub"))
    w = [group("body", body), ring,
         cube("key", [0, 1.85, 0], [0.6, 0.62, 1.72], ST3, round=0.08),
         cube("keyboss", [0, 1.85, 0], [0.22, 0.3, 1.78], ST2, round=0.3)]
    jo = [a / 2 for a in range(-55, 56, 10)]
    for s, k in ((1, "f"), (-1, "b")):
        sz = lambda a, b: sorted([s * a, s * b])
        w += [shell("string" + k, hy, H - 0.08, H + 0.04, *sz(0.7, 0.86), ST3, joints=jo[1:-1:2]),
              shell("para" + k, hy, H + 0.02, H + 0.56, *sz(0.57, 0.8), ST, joints=jo),
              shell("cope" + k, hy, H + 0.54, H + 0.7, *sz(0.53, 0.85), ST3, joints=[a + 2.5 for a in jo])]
        for x in (-2.55, 2.55):  # cutwaters: diamond plan, pyramid cap
            n = f"{k}{int(x > 0)}"
            w += [cube("cw" + n, [x, 0.45, s * 0.8], [0.58, 0.9, 0.58], ST, rotate=[0, 45, 0], round=0.02),
                  cube("cwband" + n, [x, 0.92, s * 0.8], [0.61, 0.1, 0.61], ST3, rotate=[0, 45, 0], round=0.05),
                  cube("cwcap" + n, [x, 1.14, s * 0.8], [0.58, 0.36, 0.58], ST2, rotate=[0, 45, 0], cone=0.9, round=0),
                  *[cube(f"cwj{n}{i}", [x, y, s * 1.1], [1.0, 0.026, 0.62], ST, mode="sub", round=0) for i, y in enumerate((0.3, 0.6))]]
    w += [cube("foot", [x, 0.07, 0], [0.82, 0.14, 1.7], ST2, round=0.04) for x in (-2.59, 2.59)]
    for i, s in enumerate(w[-2:]):
        s["name"] = f"foot{i}"
    return {"layers": [layer("Stone", w, 0.9)]}


# ---------------------------------------------------------------- cushion capital
def capital_cushion(scallops=2):
    y0, top, h = 0.52, 0.97, 0.34
    w = [rod("shaft", [0, 0, 0], [0, 0.44, 0], 0.25, ST, round=0.02),
         lathe("neck", [0, 0.48, 0], [[0.25, -0.045], [0.31, -0.02], [0.32, 0.0], [0.31, 0.02], [0.27, 0.045]], ST3),
         group("cushion", [cube("block", [0, (y0 + top) / 2, 0], [2 * h, top - y0, 2 * h], ST2, round=0),
                           ball("dome", [0, top, 0], [1.08, 1.08, 1.08], ST2, mode="intersect")])]
    r = h / scallops
    for f in range(4):  # carve one face, turned into place
        cuts = []
        for i in range(scallops):
            x = -h + r * (2 * i + 1)
            for n, rr, z, depth, mode, col in (("rec", r - 0.03, h, 0.06, "sub", ST), ("boss", r - 0.08, h - 0.028, 0.044, "add", ST3)):
                cuts.append((f"{n}{f}_{i}", mode, [rod("d", [x, top - 0.035, z - depth / 2], [x, top - 0.035, z + depth / 2], rr, col),
                                                   cube("low", [x, top - 0.035 - rr, z], [2 * rr, 2 * rr, depth + 0.1], col, mode="intersect", round=0)]))
        for i in range(scallops - 1):  # tapering groove between the shields
            cuts.append((f"v{f}_{i}", "sub", [ball("v", [-h + 2 * r * (i + 1), top - 0.29, h], [0.05, 0.36, 0.08], DK)]))
        w += [group(n, kids, rotate=[0, 90 * f, 0], mode=mode) for n, mode, kids in cuts]
    w += [cube("necking", [0, top + 0.02, 0], [0.66, 0.05, 0.66], ST, round=0),
          cube("chamfer", [0, top + 0.075, 0], [0.77, 0.07, 0.77], ST3, round=0.02),
          cube("abacus", [0, top + 0.14, 0], [0.83, 0.07, 0.83], ST2, round=0.02)]
    return {"layers": [layer("Stone", w, 0.9)]}


# ---------------------------------------------------------------- foliate capital
BELL = [[0.17, 0.29], [0.175, 0.38], [0.19, 0.48], [0.215, 0.57], [0.25, 0.65], [0.29, 0.74]]


def skin(n, t, col, y0, y1, flare=0, top=None, **k):
    """The bell grown by t, between y0 and y1: leaves are cut from this so they lie on the bell."""
    ys = [y0 + (y1 - y0) * i / 6 for i in range(7)]
    def r(y):
        for (r0, a), (r1, b) in zip(BELL, BELL[1:]):
            if y <= b:
                return r0 + (r1 - r0) * (y - a) / (b - a)
        return BELL[-1][0]
    a, b = top or (y0, y1)
    out = lambda y: flare * min(max((y - a) / (b - a), 0), 1) ** 3
    return lathe(n, [0, 0, 0], [[round(r(y) + t + out(y), 4), round(y, 4)] for y in ys], col, **k)


def leaf(n, yaw, y0, y1, hw, t, col, flare=0):
    yc, hh = (y0 + y1) / 2, (y1 - y0) / 2
    R = (hh * hh + hw * hw) / (2 * hw)  # vesica: two circles meeting in points at y0 and y1
    d = R - hw
    kids = [skin("skin", t, col, y0, y1, flare)]
    for i, x in enumerate((-d, d)):
        kids.append(rod(f"ves{i}", [x, yc, 0], [x, yc, 0.6], R, col, mode="intersect"))
    for i, u in enumerate((-0.3, 0.3)):  # bites leave pointed lobes
        y = yc + u * hh
        x = math.sqrt(R * R - (y - yc) ** 2) - d
        for s in (-1, 1):
            kids.append(rod(f"lobe{i}{s + 1}", [s * (x + 0.008), y - 0.004, 0], [s * (x + 0.008), y - 0.004, 0.6], 0.017 if u < 0 else 0.014, col, mode="sub"))
    cuts = [cube("mid", [0, yc - 0.01, 0.3], [0.009, 1.5 * hh, 0.6], DK, round=0)]
    for i, u in enumerate((-0.45, 0.05)):
        for s in (-1, 1):
            a, ln = 45, hw * 0.75
            cuts.append(cube(f"v{i}{s + 1}", [round(s * ln * 0.36, 4), round(yc + u * hh + ln * 0.36, 4), 0.3], [ln, 0.007, 0.6], DK,
                             rotate=[0, 0, s * a], round=0))
    kids.append(group("veins", [skin("vo", t + 0.04, DK, y0, y1, flare),
                                skin("vi", t - 0.008, DK, y0 - 0.02, y1 + 0.02, flare, (y0, y1), mode="sub"),
                                group("vc", cuts, mode="intersect")], mode="sub"))
    return group(n, kids, rotate=[0, yaw, 0])


def curl(n, yaw, y, r, size, col):
    """Crocket head: a rolled three-lobed bud sitting on the leaf tip."""
    w, q = size, size * 0.42
    kids = [rod("roll", [-w / 2, y, r], [w / 2, y, r], q, col, round=0.45),
            rod("eye", [-w / 2 - 0.008, y, r], [w / 2 + 0.008, y, r], q * 0.4, ST3, round=0.3)]
    for i, x in enumerate((-w / 6, w / 6)):
        kids.append(cube(f"split{i}", [x, y, r + q * 0.7], [0.011, 3 * q, 1.3 * q], DK, mode="sub", round=0))
    kids.append(rod("under", [-w, y - q * 0.95, r + q * 0.55], [w, y - q * 0.95, r + q * 0.55], q * 0.4, DK, mode="sub"))
    return group(n, kids, rotate=[0, yaw, 0])


def capital_foliate(upper_top=0.72):
    w = [rod("shaft", [0, 0, 0], [0, 0.25, 0], 0.16, ST, round=0.02),
         lathe("neck", [0, 0.27, 0], [[0.16, -0.04], [0.205, -0.015], [0.21, 0.0], [0.2, 0.018], [0.17, 0.035]], ST3),
         skin("bell", 0, ST, 0.29, 0.74)]
    for i in range(8):
        a = 45 * i
        w += [leaf(f"up{i}", a, 0.36, upper_top, 0.08, 0.026, ST2), curl(f"cu{i}", a, 0.695, 0.29, 0.105, ST2),
              leaf(f"lo{i}", a + 22.5, 0.29, 0.55, 0.072, 0.042, ST3, flare=0.042)]
    w += [{"name": n, "brush": "polygon", "points": 8, "at": [0, y, 0], "size": [d, t, d], "color": c, "round": 0.02}
          for n, y, d, t, c in (("ab_low", 0.75, 0.62, 0.05, ST2), ("ab_neck", 0.785, 0.58, 0.03, DK),
                                ("ab_mid", 0.825, 0.7, 0.06, ST3), ("ab_top", 0.875, 0.66, 0.045, ST2))]
    return {"layers": [layer("Stone", w, 0.9)]}


if __name__ == "__main__":
    for d, c, spec in (("arches/bridge_stone", "c01", bridge_stone()), ("columns/capital_cushion", "c01", capital_cushion()),
                       ("columns/capital_cushion", "c02", capital_cushion(1)), ("columns/capital_foliate", "c01", capital_foliate())):
        json.dump(spec, open(ROOT_M / "architecture" / d / "candidates" / f"{c}.json", "w"), indent=1)
