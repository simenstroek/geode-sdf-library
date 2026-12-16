"""Medieval interior: great hall fireplace, flagstone floor module, timber stair flight.
    python tools/designs/fireplace.py fireplace|floor_flagstone|stair_timber   -> writes candidates/c01.json
"""
import json, math, pathlib, random, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ST, ST2, ST3, DK, OAK, OAK2, OAK3, ROOT_M, group
from hand_batch4 import cube, rod, layer


def cut(n, at, size, c, **k):
    return cube(n, [round(v, 4) for v in at], [round(v, 4) for v in size], c, mode="sub", round=0, **k)


def fireplace():
    s = []
    # chimney back wall and hearth
    s.append(cube("back", [0, 1.4, -0.44], [2.9, 2.8, 0.22], ST, round=0))
    for k in range(1, 8):
        y = 0.35 * k
        s.append(cut(f"bbed{k}", [0, y, -0.55], [2.92, 0.028, 0.04], DK))
        for i in range(-3, 4):
            x = i * 0.55 + (0.27 if k % 2 else 0)
            if abs(x) < 1.4:
                s.append(cut(f"bhd{k}_{i + 3}", [x, y - 0.175, -0.55], [0.028, 0.35, 0.04], DK))
    s.append(cube("hearth", [0, 0.07, 0.15], [3.0, 0.14, 1.0], ST2, round=0.08))
    for i, x in enumerate((-0.9, -0.3, 0.3, 0.9)):
        s.append(cut(f"hj{i}", [x, 0.14, 0.15], [0.026, 0.05, 1.1], DK))
    s.append(cut("hfront", [0, 0.07, 0.65], [2.9, 0.028, 0.04], DK))
    # jambs: stone pier, two rolls and a hollow on the front corner, base and capital
    pier = [cube("pier", [1.15, 0.83, -0.08], [0.5, 1.4, 0.6], ST, round=0),
            cut("pj1", [1.15, 0.62, -0.08], [0.56, 0.028, 0.66], DK),
            cut("pj2", [1.15, 1.08, -0.08], [0.56, 0.028, 0.66], DK),
            cut("panel", [1.19, 0.86, 0.22], [0.22, 0.9, 0.08], DK),
            cut("side", [1.4, 0.86, -0.08], [0.07, 0.9, 0.3], DK),
            cut("notch", [0.9, 0.905, 0.22], [0.2, 1.03, 0.2], DK),
            rod("roll", [0.95, 0.2, 0.17], [0.95, 1.5, 0.17], 0.055, ST3),
            rod("roll2", [0.915, 0.2, 0.09], [0.915, 1.5, 0.09], 0.032, ST2),
            cube("base1", [1.15, 0.22, -0.05], [0.56, 0.16, 0.68], ST2, round=0.04),
            cube("base2", [1.15, 0.34, -0.06], [0.54, 0.09, 0.65], ST3, round=0.35),
            cube("neck", [1.15, 1.45, -0.06], [0.54, 0.07, 0.65], ST3, round=0.3),
            # corbels stepping out to carry the hood
            cube("corb1", [1.12, 1.6, -0.03], [0.48, 0.16, 0.72], ST2, round=0.04),
            cube("corb2", [1.12, 1.76, 0.02], [0.5, 0.17, 0.82], ST2, round=0.04),
            {"name": "corbcut", "brush": "cylinder", "from": [0.7, 1.5, 0.45], "to": [1.6, 1.5, 0.45], "radius": 0.14, "color": DK, "mode": "sub"}]
    for o in pier:
        o["mirror"] = "x"
    s += pier
    # joggled flat lintel with a taller, proud keystone
    y0, y1 = 1.84, 2.18
    s.append(cube("lintel", [0, (y0 + y1) / 2, 0.02], [2.76, y1 - y0, 0.82], ST, round=0))
    for i, x in enumerate((0.3, 0.66, 1.02)):
        lean = -round(8 + 5 * i, 1)
        for side in (1, -1):
            s.append(cut(f"v{i}{side + 1}", [side * x, 2.01, 0.43], [0.028, 0.45, 0.06], DK, rotate=[0, 0, side * lean]))
    s.append(cube("lintel_low", [0, y0 + 0.035, 0.45], [2.76, 0.07, 0.06], ST3, round=0.3))
    keyo = [cube("key", [0, 2.02, 0.42], [0.46, 0.42, 0.12], ST3, round=0.02)]
    for side in (1, -1):
        keyo.append(cut(f"kc{side + 1}", [side * 0.3, 2.02, 0.42], [0.16, 0.6, 0.3], ST3, rotate=[0, 0, -side * 9]))
    s.append(group("keystone", keyo))
    s += [cube("shield", [0, 2.02, 0.49], [0.17, 0.2, 0.05], ST2, round=0.05),
          cut("shin", [0, 2.02, 0.52], [0.09, 0.11, 0.04], DK)]
    # cornice
    s += [cube("cor1", [0, 2.215, 0.03], [2.86, 0.07, 0.88], ST2, round=0.05),
          cube("cor2", [0, 2.29, 0.05], [3.0, 0.08, 0.96], ST3, round=0.3)]
    # sloped hood: front face runs from z=0.44 at y=2.33 to z=0.0 at y=2.72
    a, b = (2.33, 0.44), (2.72, 0.02)
    ang = math.degrees(math.atan2(a[1] - b[1], b[0] - a[0]))  # lean from vertical
    z_at = lambda y: a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0])
    n = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))  # outward normal (z, y)
    hood = [cube("hb", [0, 2.52, -0.03], [2.6, 0.4, 0.96], ST, round=0),
            cube("hslope", [0, (a[0] + b[0]) / 2 + 0.5 * n[1], (a[1] + b[1]) / 2 + 0.5 * n[0]], [3.0, 1.4, 1.0], ST,
                 rotate=[-ang, 0, 0], mode="sub", round=0)]
    for k, y in enumerate((2.46, 2.59)):
        hood.append(cut(f"hbed{k}", [0, y, z_at(y)], [2.7, 0.028, 0.07], DK))
        hood.append(cut(f"hside{k}", [1.3, y, -0.05], [0.05, 0.028, 1.1], DK, mirror="x"))
    for k, (x, y) in enumerate(((-0.65, 2.395), (0.0, 2.395), (0.65, 2.395), (-0.32, 2.525), (0.32, 2.525), (-0.97, 2.525), (0.97, 2.525), (-0.65, 2.655), (0.0, 2.655), (0.65, 2.655))):
        hood.append(cut(f"hhd{k}", [x, y, z_at(y)], [0.028, 0.13, 0.08], DK))
    s.append(group("hood", hood))
    s += [cube("cap", [0, 2.75, -0.24], [2.74, 0.1, 0.62], ST3, round=0.2),
          # firebox throat: flue cut up through lintel underside, cornice and hood
          cut("flue", [0, 2.2, -0.19], [1.5, 1.6, 0.26], "#3a3430")]
    # soot-dark brick fireback, herringbone joints
    br, mortar = "#8a4a36", "#4a352c"
    back = [cube("bk", [0, 0.99, -0.32], [1.9, 1.74, 0.07], br, round=0)]
    for i in range(1, 17):
        y = 0.14 + i * 0.105
        back.append(cut(f"bb{i}", [0, y, -0.285], [1.95, 0.018, 0.03], mortar))
        for j in range(-5, 5):
            x = j * 0.23 + (0.115 if i % 2 else 0) + 0.06
            back.append(cut(f"bv{i}_{j + 5}", [x, y - 0.0525, -0.285], [0.018, 0.105, 0.03], mortar))
    return {"layers": [layer("Stone", s, 0.9), layer("Brick", back, 0.85)]}


def floor_flagstone():
    rnd = random.Random(7)
    gap, W = 0.024, 3.0
    cols = [ST, ST2, "#98917f", "#aea690"]
    stones, z = [], -1.5
    for r, depth in enumerate((0.72, 0.55, 0.66, 0.5, 0.57)):
        while True:
            ls = [rnd.uniform(0.5, 1.1) for _ in range(rnd.choice((3, 4)))]
            ls = [v * W / sum(ls) for v in ls]
            if min(ls) > 0.5:
                break
        x = -1.5 + rnd.uniform(0, 0.8)
        for i, ln in enumerate(ls):
            stones.append((f"s{r}_{i}", x + ln / 2, z + depth / 2, ln - gap, depth - gap))
            x += ln
        z += depth
    kids = []
    for n, x, z, sx, sz in stones:
        top = 0.2 - rnd.uniform(0, 0.012)
        c = rnd.choice(cols)
        g = [cube(n + "b", [0, (0.1 + top) / 2, 0], [round(sx, 4), round(top - 0.1, 4), round(sz, 4)], c, round=0.18)]
        for k, (ex, ez) in enumerate(rnd.sample([(1, 1), (1, -1), (-1, 1), (-1, -1)], rnd.choice((1, 2, 2, 3)))):
            d = rnd.uniform(0.07, 0.17)
            g.append(cut(f"{n}c{k}", [ex * sx / 2, 0.2, ez * sz / 2], [d, 0.2, d * rnd.uniform(0.7, 1.4)], DK, rotate=[0, rnd.uniform(30, 60), 0]))
        for k, e in enumerate((-1, 1)):  # hand-dressed: edges run out of true
            yaw = round(rnd.uniform(1.2, 3.5) * rnd.choice((-1, 1)), 1)
            g.append(cut(f"{n}ex{k}", [e * (sx / 2 + 0.1 - rnd.uniform(0.004, 0.022)), 0.2, 0], [0.2, 0.2, sz + 0.2], DK, rotate=[0, yaw, 0]))
            yaw = round(rnd.uniform(0.8, 2.5) * rnd.choice((-1, 1)), 1)
            g.append(cut(f"{n}ez{k}", [0, 0.2, e * (sz / 2 + 0.1 - rnd.uniform(0.004, 0.022))], [sx + 0.2, 0.2, 0.2], DK, rotate=[0, yaw, 0]))
        if n in ("s0_1", "s2_1", "s3_2"):  # kinked crack from edge to edge
            x0, z_ = rnd.uniform(-0.15, 0.15) * sx, -sz / 2 - 0.03
            j = [rnd.uniform(-0.09, 0.11) for _ in range(3)]
            pts = [(x0, z_), (x0 + j[0], -sz * rnd.uniform(0.05, 0.25)), (x0 + j[1], sz * rnd.uniform(0.02, 0.25)), (x0 + j[2], sz / 2 + 0.03)]
            for k, (p0, p1) in enumerate(zip(pts, pts[1:])):
                dx_, dz_ = p1[0] - p0[0], p1[1] - p0[1]
                g.append(cut(f"{n}k{k}", [(p0[0] + p1[0]) / 2, top, (p0[1] + p1[1]) / 2], [math.hypot(dx_, dz_) + 0.008, 0.04, 0.01], DK,
                             rotate=[0, round(math.degrees(math.atan2(-dz_, dx_)), 1), 0]))
        for dx in (-3, 0, 3):
            for dz in (-3, 0, 3):
                if abs(x + dx) - sx / 2 < 1.5 and abs(z + dz) - sz / 2 < 1.5:
                    kids.append(group(f"{n}_{dx + 3}{dz + 3}", [{**o, "name": f"{o['name']}_{dx + 3}{dz + 3}"} for o in g],
                                      at=[round(x + dx, 4), 0, round(z + dz, 4)]))
    kids.append(cube("clip", [0, 0.25, 0], [3, 0.5, 3], ST, mode="intersect", round=0))
    return {"layers": [layer("Stone", [cube("bed", [0, 0.07, 0], [3, 0.14, 3], DK, round=0), group("flags", kids)], 0.85)]}


def stair_timber():
    n, H, going, W = 13, 2.5, 0.25, 1.2
    rise = H / n
    ang = math.degrees(math.atan2(rise, going))
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    run = n * going
    z0 = run / 2                      # foot (front)
    zt = z0 - run                     # top (back)
    line = lambda z: (z0 - z) * rise / going   # nosing line height
    s = []
    mid_z, mid_y = 0, H / 2
    L = math.hypot(run, H) + 1.0
    off = -0.05                       # string centre relative to nosing line, vertical
    for side, nm in ((1, "R"), (-1, "L")):
        x = side * 0.53
        st = [cube("sb" + nm, [x, mid_y + off, mid_z], [0.1, 0.34, round(L, 3)], OAK3, rotate=[round(ang, 3), 0, 0], round=0),
              cube("sc" + nm, [x, H / 2, 0], [0.3, H, round(run, 3)], OAK3, mode="intersect", round=0),
              # moulded groove along the outer face
              cube("sg" + nm, [x + side * 0.055, mid_y + off - 0.07, mid_z], [0.03, 0.028, round(L, 3)], OAK3, rotate=[round(ang, 3), 0, 0], mode="sub", round=0)]
        s.append(group("string" + nm, st))
    for k in range(1, n):
        y, zc = k * rise, z0 - (k - 0.5) * going - 0.01
        s.append(cube(f"tr{k}", [0, round(y - 0.035, 4), round(zc, 4)], [1.0, 0.07, going + 0.04], OAK2 if k % 2 else OAK, round=0.12))
        # tusk tenon through each string, locked by a wedge
        zt_ = zc - 0.02
        s.append(cube(f"tn{k}", [0.6, round(y - 0.035, 4), round(zt_, 4)], [0.09, 0.042, 0.09], OAK2, mirror="x", round=0.05))
        s.append(cube(f"wd{k}", [0.62, round(y - 0.03, 4), round(zt_, 4)], [0.028, 0.11, 0.035], OAK, mirror="x", round=0.05))
    # newel posts, floor to above the handrail, chamfered shaft and pyramidal cap
    hr = 0.92
    for nm, z, base in (("b", z0 - 0.04, 0.0), ("t", zt + 0.07, H)):
        top = base + hr + 0.18 if nm == "b" else H + hr + 0.12
        post = [cube("p" + nm, [0.53, top / 2, z], [0.14, round(top, 3), 0.14], OAK, round=0.02)]
        for i, (dx, dz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
            y1, y2 = 0.3 if nm == "b" else H + 0.1, top - 0.3
            post.append(cut(f"ch{nm}{i}", [0.53 + dx * 0.07, (y1 + y2) / 2, z + dz * 0.07], [0.04, y2 - y1, 0.04], OAK3, rotate=[0, 45, 0]))
        post.append(cut(f"nk{nm}", [0.53, top - 0.1, z + 0.07], [0.2, 0.028, 0.03], OAK3))
        post.append(cut(f"nk2{nm}", [0.6, top - 0.1, z], [0.03, 0.028, 0.2], OAK3))
        post.append(cut(f"nk3{nm}", [0.53, top - 0.1, z - 0.07], [0.2, 0.028, 0.03], OAK3))
        post.append(cut(f"nk4{nm}", [0.46, top - 0.1, z], [0.03, 0.028, 0.2], OAK3))
        for o in post:
            o["mirror"] = "x"
        s += post
        s += [cube(f"cap{nm}", [0.53, round(top + 0.02, 3), z], [0.17, 0.05, 0.17], OAK2, mirror="x", round=0.1),
              cube(f"knob{nm}", [0.53, round(top + 0.07, 3), z], [0.1, 0.07, 0.1], OAK2, mirror="x", round=0.45)]
    # handrail between the posts, parallel to the pitch
    za, zb = z0 - 0.04, zt + 0.07
    zm, ln = (za + zb) / 2, math.hypot(za - zb, (za - zb) * rise / going)
    ym = line(zm) + hr
    for nm, dy, sx, sy, c in (("rail", 0, 0.09, 0.1, OAK2), ("cap", 0.06, 0.11, 0.035, OAK), ("mid", -0.45, 0.06, 0.09, OAK3)):
        s.append(cube("h" + nm, [0.53, round(ym + dy, 4), round(zm, 4)], [sx, sy, round(ln, 3)], c, rotate=[round(ang, 3), 0, 0], mirror="x", round=0.25))
    for k in (3, 6, 9):               # square balusters between the string and the rail
        z = z0 - k * going
        y1, y2 = line(z) + 0.05, line(z) + hr
        s.append(cube(f"bal{k}", [0.53, round((y1 + y2) / 2, 4), round(z, 4)], [0.07, round(y2 - y1, 4), 0.07], OAK, mirror="x", round=0.05))
    return {"layers": [layer("Wood", s, 0.7)]}


if __name__ == "__main__":
    t = sys.argv[1]
    out = ROOT_M / "architecture/interior" / t / "candidates" / "c01.json"
    json.dump(globals()[t](), open(out, "w"), indent=1)
    print(out)
