"""Japanese: ishigaki wall, ishigaki corner, myojin torii.
    python tools/designs/wall_ishigaki.py   -> writes candidates/c01.json for all three
"""
import json, math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from hand_batch4 import cube, rod, layer
from render import ROOT

H, ZB, BATTER, TOPY = 5.0, 1.25, 1.1, 4.45
RAD = (H * H + BATTER * BATTER) / (2 * BATTER)     # fan curve: vertical at the top, sloping at the foot
ZT = ZB - BATTER
STONES, BLOCK, CORE = ["#9d988c", "#aba596", "#8e8a80", "#a39b8a"], "#b9b3a3", "#8a857a"
GAP = 0.025                                        # half joint width


def face(y):
    return ZT + RAD - math.sqrt(RAD * RAD - (y - H) ** 2)


def fan(n, back, c):
    """Everything in front of the curved face, pushed back by `back`."""
    return rod(n, [-5, H, ZT + RAD - back], [5, H, ZT + RAD - back], round(RAD, 3), c, mode="sub", round=0)


def clip(poly, nx, ny, t):
    """Keep the part of the polygon with n.p <= t; edges made here are tagged True (a joint)."""
    out = []
    for i, (x, y, tag) in enumerate(poly):
        x2, y2, _ = poly[(i + 1) % len(poly)]
        a, b = nx * x + ny * y - t, nx * x2 + ny * y2 - t
        if a <= 0:
            out.append((x, y, tag))
        if (a <= 0) != (b <= 0):
            s = a / (a - b)
            out.append((x + (x2 - x) * s, y + (y2 - y) * s, True if a <= 0 else tag))
    return out


def cells(seeds, x0, x1, y0, y1):
    """Power diagram of (x, y, weight) seeds inside a rectangle: irregular fitted stones."""
    for i, (x, y, w) in enumerate(seeds):
        poly = [(x0, y0, False), (x1, y0, False), (x1, y1, y1 >= TOPY), (x0, y1, False)]
        for j, (a, b, v) in enumerate(seeds):
            d = math.hypot(a - x, b - y)
            if j != i and d and poly:
                nx, ny = (a - x) / d, (b - y) / d
                poly = clip(poly, nx, ny, nx * x + ny * y + (d * d + w - v) / (2 * d))
        if len(poly) > 2:
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            if max(xs) - min(xs) > 0.12 and max(ys) - min(ys) > 0.12:
                yield i, poly


def stone(n, poly, c, proud, bevel, cuts=()):
    """One fitted stone: a polygon prism back from the curved face, joints shrunk in, edges knocked off.
    bevel: one value per seed edge so halves split by a module end stay identical."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    xa, xb, ya, yb = min(xs), max(xs), min(ys), max(ys)
    zf, zk = face(ya), face(yb) - 0.55
    kids = [cube(n, [(xa + xb) / 2, (ya + yb) / 2, (zf + zk) / 2 + 0.05], [xb - xa, yb - ya, zf - zk + 0.1], c, round=0)]
    for i, (x, y, joint) in enumerate(poly):
        x2, y2, _ = poly[(i + 1) % len(poly)]
        L = math.hypot(x2 - x, y2 - y)
        if not joint or L < 0.02:
            continue
        nx, ny = (y2 - y) / L, (x - x2) / L                    # outward, polygon is counterclockwise
        ang = round(math.degrees(math.atan2(ny, nx)), 2)
        mx, my = (x + x2) / 2, (y + y2) / 2
        kids.append(cube(f"{n}j{i}", [mx + nx * (0.5 - GAP), my + ny * (0.5 - GAP), ZB - 1], [1.0, L + 0.3, 4], c,
                         rotate=[0, 0, ang], mode="sub", round=0))
        if L > 0.08:                                           # boulder chamfer: tilted plane in the edge's own frame
            tilt = -math.degrees(math.atan((face(my) - face(my + 0.01)) / 0.01))
            b, a = bevel
            s, k = math.sin(math.radians(a)), math.cos(math.radians(a))
            kids.append({"name": f"{n}b{i}", "at": [mx, my, face(my) + proud], "rotate": [round(tilt, 2), 0, 0], "mode": "sub", "children": [
                {"name": f"{n}g{i}", "at": [0, 0, 0], "rotate": [0, 0, ang], "children": [
                    cube(f"{n}c{i}", [-b + 0.5 * s, 0, 0.5 * k], [1.6, L, 1.0], c, rotate=[0, a, 0], round=0)]}]})
    kids += [fan(n + "f", -proud, c), *cuts]
    return {"name": n + "s", "children": kids}


def style(rng):
    return (STONES[rng.randrange(4)], rng.uniform(-0.04, 0.05),
            (rng.uniform(0.1, 0.17), rng.uniform(28, 42)))


def boulders(rng, x0, x1, period=0):
    """Jittered seeds, bigger stones low down, a few small wedge stones between."""
    seeds, y = [], 0.35
    for row, h in enumerate((1.0, 0.9, 0.85, 0.8, 0.75, 0.7)):
        if y > TOPY:
            break
        n = max(1, round((x1 - x0) / (h * 1.2)))
        w = (x1 - x0) / n
        for i in range(n):
            seeds.append((x0 + w * (i + 0.5 * (row % 2) + rng.uniform(0.1, 0.6)), y + rng.uniform(-0.3, 0.3), rng.uniform(-0.06, 0.12)))
        y += h * 0.82
    seeds += [(rng.uniform(x0, x1), rng.uniform(0.3, TOPY - 0.2), -0.12) for _ in range(round((x1 - x0) * 2.2))]
    looks = [style(rng) for _ in seeds]
    if period:
        looks = looks * 3
        seeds = [(x + k, y, w) for k in (0, -period, period) for x, y, w in seeds]
    return seeds, looks


def wall():
    rng = random.Random(7)
    core = [cube("core", [0, H / 2, 0], [4, H, 2 * ZB], CORE, round=0), fan("corecut", 0.16, CORE)]
    parts = [{"name": "core", "children": core}]
    seeds, looks = boulders(rng, -2, 2, 4)
    for i, poly in cells(seeds, -2, 2, 0, TOPY):
        parts.append(stone(f"s{i}", poly, *looks[i]))
    # level top course of long stones, joint positions wrap across the ends
    ends = [-1.6, -0.45, 0.45, 1.55, 2.4]
    for i, (a, b) in enumerate(zip(ends, ends[1:])):
        look = style(rng)
        for k in (0, -4):
            xa, xb = max(a + k, -2), min(b + k, 2)
            if xb - xa > 0.05:
                poly = [(xa, TOPY, True), (xb, TOPY, b + k <= 2), (xb, H, False), (xa, H, a + k >= -2)]
                parts.append(stone(f"t{i}{'w' if k else ''}", poly, look[0], 0.04, (0.08, 35)))
    return {"layers": [layer("Stone", parts, 0.95)]}


LONG, SHORT, END = 1.08, 0.52, 1.25


def corner():
    rng = random.Random(11)
    core = [cube("core", [0, H / 2, 0], [2 * END, H, 2 * END], CORE, round=0), fan("cz", 0.16, CORE),
            {"name": "cx", "at": [0, 0, 0], "rotate": [0, 90, 0], "mode": "sub", "children": [fan("cxf", 0.16, CORE) | {"mode": "add"}]}]
    parts = [{"name": "core", "children": core}]
    rows = [0, 0.72, 1.36, 2.04, 2.62, 3.25, 3.83, TOPY, H]        # uneven quoin heights
    lengths = [((LONG + d, SHORT - d / 2) if k % 2 == 0 else (SHORT + d / 2, LONG - d))
               for k, d in enumerate((0.05, -0.06, -0.12, 0.02, 0.0, -0.1, -0.08, -0.02))]     # (along the +Z face, along the +X face)
    for k, (lz, lx) in enumerate(lengths):
        ya, yb = rows[k] + GAP, rows[k + 1] - (GAP if k < 7 else 0)
        x0, z0 = max(-END, face(ya) - lz), max(-END, face(ya) - lx)
        front = fan(f"k{k}z", -0.05, BLOCK)
        side = {"name": f"k{k}x", "at": [0, 0, 0], "rotate": [0, 90, 0], "mode": "sub", "children": [fan(f"k{k}xf", -0.05, BLOCK) | {"mode": "add"}]}
        parts.append({"name": f"quoin{k}", "children": [
            cube(f"q{k}", [(x0 + 1.4) / 2, (ya + yb) / 2, (z0 + 1.4) / 2], [1.4 - x0, yb - ya, 1.4 - z0], STONES[1] if k % 3 == 1 else BLOCK, round=0.06), front, side]})
    for f, (turn, m) in enumerate(((0, 1), (90, -1))):     # +Z face, then +X face (local x = -u)
        seeds, looks = boulders(rng, -END, 0.6)
        stones = list(cells(seeds, -END, END, 0, TOPY))
        tops = [(END * -1, -0.3), (-0.3, END)]
        stones += [(len(looks) + i, [(a, TOPY, True), (b, TOPY, True), (b, H, False), (a, H, a > -END)]) for i, (a, b) in enumerate(tops)]
        looks += [(STONES[1], 0.02, (0.08, 35)), (STONES[3], 0.02, (0.08, 35))]
        kids = []
        for i, poly in stones:
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            cuts = []
            for k in range(8):
                edge = face(rows[k] + GAP) - lengths[k][f] - 2 * GAP
                lo, hi = rows[k] - GAP, rows[k + 1] + GAP
                if max(xs) > edge and min(ys) < hi and max(ys) > lo:
                    cuts.append(cube(f"f{f}s{i}k{k}", [m * (edge + 1.5), (lo + hi) / 2, 0], [3, hi - lo, 6], looks[i][0], mode="sub", round=0))
            if all(min(xs) > face(rows[k]) - lengths[k][f] - 0.15 for k in range(8) if max(ys) > rows[k] and min(ys) < rows[k + 1]):
                continue
            poly = [(x, y, t or (x < -END + 0.001 and poly[(j + 1) % len(poly)][0] < -END + 0.001)) for j, (x, y, t) in enumerate(poly)]
            if m < 0:                                       # reflect and reverse; each tag stays with its edge
                q = len(poly)
                poly = [(-poly[j][0], poly[j][1], poly[j - 1][2]) for j in range(q - 1, -1, -1)]
            kids.append(stone(f"f{f}s{i}", poly, *looks[i], cuts=cuts))
        parts.append({"name": f"face{f}", "at": [0, 0, 0], "rotate": [0, turn, 0], "children": kids})
    return {"layers": [layer("Stone", parts, 0.95)]}


def torii():
    red, dk, st = "#b9432f", "#6c6864", "#a8a294"
    wood, stone_, acc = [], [], []

    def px(y):                                   # leaning pillar axis
        return 1.62 - 0.16 * y / 3.4

    def along(n, y0, y1, r, c, **k):
        return rod(n, [px(y0), y0, 0], [px(y1), y1, 0], r, c, mirror="x", **k)

    wood.append(along("pillar", 0.2, 3.5, 0.23, red, round=0.01))
    acc.append(along("nemaki", 0.32, 0.85, 0.265, dk, round=0.02))
    acc.append(along("nemaki_band", 0.85, 0.94, 0.285, dk, round=0.05))
    wood.append(rod("daiwa", [px(3.32), 3.32, 0], [px(3.42), 3.42, 0], 0.32, red, mirror="x", round=0.1))
    stone_ += [rod("base_sq", [1.62, 0, 0], [1.62, 0.16, 0], 0.46, st, mirror="x", round=0.1),
               {"name": "kamebara", "brush": "lathe", "at": [1.62, 0.29, 0], "color": "#b7b1a2", "mirror": "x",
                "profile": [[0.42, -0.14], [0.4, -0.02], [0.33, 0.09], [0.26, 0.14]]}]
    wood.append(cube("nuki", [0, 2.62, 0], [4.1, 0.3, 0.17], red, round=0.02))
    for side, x in (("o", px(2.82) + 0.27), ("i", px(2.82) - 0.27)):      # wedges driven beside each pillar
        lean = 16 if side == "o" else -16
        wood.append(cube("wedge" + side, [x, 2.82, 0], [0.13, 0.13, 0.23], red, mirror="x", round=0.02))
        wood.append(cube("wedgecut" + side, [x + (0.11 if side == "o" else -0.11), 2.88, 0], [0.13, 0.22, 0.3], red,
                         mirror="x", rotate=[0, 0, lean], mode="sub", round=0))
    wood.append(cube("gakuzuka", [0, 3.08, 0], [0.34, 0.7, 0.13], red, round=0.02))
    acc += [cube("frame", [0, 3.08, 0], [0.56, 0.6, 0.23], dk, round=0.03),
            cube("field", [0, 3.08, 0.13], [0.38, 0.42, 0.1], "#c9a24a", mode="sub", round=0),
            cube("field_b", [0, 3.08, -0.13], [0.38, 0.42, 0.1], "#c9a24a", mode="sub", round=0)]

    def sweep(n, ybot, h, half, depth, c, R=11.0):
        """Upswept lintel: a ring segment with ends sawn on the slant."""
        cy = ybot + R
        slant = [cube(n + "e", [half + 0.2, ybot + 0.3, 0], [0.4, 0.9, 0.8], c, mirror="x", rotate=[0, 0, -18], mode="sub", round=0)]
        return {"name": n, "children": [rod(n + "o", [0, cy, -depth / 2], [0, cy, depth / 2], R, c, round=0),
                                        rod(n + "i", [0, cy, -1], [0, cy, 1], R - h, c, mode="sub", round=0),
                                        cube(n + "c", [0, ybot + 0.27, 0], [2 * half + 0.06, 0.7, 0.8], c, mode="intersect", round=0), *slant]}

    # rod radius is measured from the centre above, so `ybot` is the underside at mid span
    wood.append(sweep("shimaki", 3.40, 0.24, 2.12, 0.34, red))
    wood.append(sweep("kasagi", 3.63, 0.17, 2.22, 0.42, red, 10.99 - 0.23))
    acc.append(sweep("cap", 3.78, 0.13, 2.27, 0.52, dk, 10.99 - 0.38))
    return {"layers": [layer("Wood", wood, 0.6), layer("Stone", stone_, 0.9), layer("Accent", acc, 0.5)]}


if __name__ == "__main__":
    for t, f in (("walls/wall_ishigaki", wall), ("walls/wall_ishigaki_corner", corner), ("gates/gate_torii_myojin", torii)):
        out = ROOT / "japanese/architecture" / t / "candidates/c01.json"
        json.dump(f(), open(out, "w"), indent=1)
        print(out)
