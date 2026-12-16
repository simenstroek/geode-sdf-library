"""Japanese tile roofs: hongawara eave section, onigawara ridge end, shachihoko finial.
    python tools/designs/roof_hongawara.py roof_hongawara|roof_ridge_onigawara|roof_shachihoko   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from render import ROOT
from hand_batch4 import cube, rod, ball, layer

TILE, TILE2, TILE3, CUT = "#8f979f", "#9ca3aa", "#a9b0b6", "#646b74"
W1, W2, W3 = "#9a7048", "#ad8258", "#c0986a"
GOLD, GOLD2, GOLD3, GCUT = "#d2a548", "#e0b95c", "#edcd7a", "#96712c"


def r4(v):
    return [round(x, 4) for x in v]


def box(n, at, size, c, **k):
    return cube(n, r4(at), r4(size), c, round=k.pop("round", 0), blend=0, **k)


def cyl(n, a, b, r, c, **k):
    return rod(n, r4(a), r4(b), r, c, round=k.pop("round", 0), blend=0, **k)


def orb(n, at, d, c, **k):
    return ball(n, r4(at), d, c, blend=0, **k)


def group(n, kids, at=(0, 0, 0), **k):
    return {"name": n, "at": r4(at), "blend": 0, **k, "children": kids}


def cone(n, at, r, h, c, **k):
    return {"name": n, "brush": "lathe", "at": r4(at), "color": c, "blend": 0, "profile": [[r, -h / 2], [r * 0.7, 0], [0, h / 2]], **k}


def scaled(o, k):
    """Every length in a spec times k (angles, round fractions and colours untouched)."""
    mul = lambda v: [mul(x) for x in v] if isinstance(v, list) else round(v * k, 4)
    if isinstance(o, list):
        return [scaled(x, k) for x in o]
    if isinstance(o, dict):
        return {key: mul(v) if key in ("at", "size", "from", "to", "radius", "points", "profile") else scaled(v, k) for key, v in o.items()}
    return o


def roof_hongawara():
    a = math.radians(30)
    C, S = math.cos(a), math.sin(a)
    L, H, Z = 3.46, 1.82, -1.5
    W = lambda x, y, z: [x, H + y * C - z * S, Z + y * S + z * C]  # slope frame -> world
    frame = lambda n, kids: group(n, kids, at=[0, H, Z], rotate=[30, 0, 0])
    P, N = 0.375, 7
    e = L / N
    tiles = [box("bed", [0, -0.035, L / 2], [3.0, 0.07, L], CUT)]
    for i in range(8):  # concave pan tiles, each course lifted at its lower end
        x = -1.5 + P * (i + 0.5)
        for k in range(N):
            tiles.append(group(f"pan{i}_{k}", [box("s", [0, 0, 0], [P - 0.07, 0.07, e + 0.035], TILE if (i + k) % 2 else TILE2),
                                              cyl("d", [0, 0.31, -e], [0, 0.31, e], 0.3, TILE, mode="sub")],
                               at=[x, 0.012, (k + 0.5) * e], rotate=[-2.2, 0, 0]))
    for i in range(9):  # convex cover tiles
        x = -1.5 + P * i
        for k in range(N):
            z0, z1 = k * e, min((k + 1) * e + 0.012, L)
            tiles.append(cyl(f"cov{i}_{k}", [x, 0.05, z0], [x, 0.074, z1 - 0.018], 0.09, TILE3 if k % 2 else TILE2, round=0.08))
            tiles.append(cyl(f"neck{i}_{k}", [x, 0.052, z1 - 0.035], [x, 0.052, min(z1 + 0.02, L)], 0.068, CUT))
    out = [frame("slope", tiles)]
    ey, ez = H - L * S, Z + L * C
    cy = ey + 0.07
    for i in range(9):  # round eave caps: rim, sunk ring, boss
        x = -1.5 + P * i
        out += [cyl(f"cap{i}", [x, cy, ez - 0.09], [x, cy, ez + 0.06], 0.115, TILE2, round=0.08),
                group(f"ring{i}", [cyl("o", [x, cy, ez + 0.03], [x, cy, ez + 0.2], 0.082, CUT),
                                   cyl("i", [x, cy, ez], [x, cy, ez + 0.3], 0.048, CUT, mode="sub")], mode="sub"),
                orb(f"boss{i}", [x, cy, ez + 0.055], [0.07, 0.07, 0.055], TILE3)]
    for i in range(8):  # drooping flat eave tiles between the caps
        x = -1.5 + P * (i + 0.5)
        def cres(n, top, bot, z0, z1, hw, c):
            return group(n, [cyl("lo", [x, ey + bot + 0.34, z0], [x, ey + bot + 0.34, z1], 0.34, c),
                             cyl("hi", [x, ey + top + 0.34, z0 - 0.3], [x, ey + top + 0.34, z1 + 0.3], 0.34, c, mode="sub"),
                             box("w", [x, ey, (z0 + z1) / 2], [2 * hw, 0.6, 1], c, mode="intersect")])
        out.append(cres(f"lip{i}", 0.045, -0.085, ez - 0.07, ez + 0.035, 0.15, TILE2))
        out.append({**cres(f"groove{i}", 0.012, -0.05, ez + 0.01, ez + 0.1, 0.105, CUT), "mode": "sub"})
    out.append(box("clip", [0, 2, 0], [3.0, 8, 8], TILE, mode="intersect"))

    wood = [frame("deckf", [box("deck", [0, -0.095, (L - 0.05) / 2], [3.0, 0.07, L - 0.05], W1),
                            *[box(f"seam{k}", [0, -0.13, 0.3 * k], [3.1, 0.02, 0.016], W1, mode="sub") for k in range(1, 11)],
                            box("kayaoi", [0, -0.135, L - 0.1], [3.0, 0.09, 0.11], W2),
                            box("kioi", [0, -0.235, L - 0.62], [3.0, 0.09, 0.11], W2)])]
    kids = []
    for i in range(12):
        x = -1.375 + 0.25 * i
        kids += [box(f"fly{i}", [x, -0.18, (0.05 + L - 0.07) / 2], [0.11, 0.11, L - 0.12], W3, round=0.01),
                 box(f"raf{i}", [x, -0.29, (0.05 + L - 0.55) / 2], [0.11, 0.12, L - 0.6], W2, round=0.01)]
    kids += [box(f"purlin{k}", [0, -0.415, z], [3.0, 0.15, 0.15], W1, round=0.02) for k, z in enumerate((0.25, 1.95))]
    wood += [frame("rafters", kids), box("clip", [0, 2, 0], [3.0, 8, 8], W1, mode="intersect")]
    return {"layers": [layer("Tile", out, 0.6), layer("Wood", wood, 0.8)]}


def roof_ridge_onigawara():
    s = []
    z0, z1 = -0.75, 0.5
    y = 0.0
    for k, w in enumerate((0.6, 0.53, 0.5, 0.47, 0.44)):  # stacked flat ridge tiles
        s.append(box(f"core{k}", [0, y + 0.045, (z0 + z1) / 2], [w - 0.1, 0.1, z1 - z0], CUT))
        s.append(box(f"noshi{k}", [0, y + 0.047, (z0 + z1) / 2], [w, 0.07, z1 - z0], TILE if k % 2 else TILE2, round=0.012))
        for j in range(3):
            z = z0 + 0.22 + 0.4 * j + (0.2 if k % 2 else 0)
            if z < z1:
                s.append(box(f"jt{k}_{j}", [w / 2, y + 0.047, z], [0.06, 0.08, 0.022], CUT, mode="sub", mirror="x"))
        y += 0.09
    s.append(cyl("cap", [0, y + 0.04, z0], [0, y + 0.04, z1], 0.12, TILE3))
    for j in range(4):
        z = z0 + 0.04 + 0.3 * j
        s.append(cyl(f"collar{j}", [0, y + 0.04, z - 0.04], [0, y + 0.04, z + 0.04], 0.142, TILE2, round=0.08))

    # oni plate: arched shield with a raised rim
    def shield(n, w, top, a, b, c, **k):
        return group(n, [box("lo", [0, (top - w) / 2, (a + b) / 2], [2 * w, top - w, b - a], c),
                         cyl("hi", [0, top - w, a], [0, top - w, b], w, c)], **k)
    f = 0.62  # face plane
    s += [shield("plate", 0.42, 1.0, 0.45, f + 0.05, TILE2),
          shield("field", 0.35, 0.93, f - 0.01, 0.9, CUT, mode="sub"),
          cyl("foot", [0.41, 0.15, 0.455], [0.41, 0.15, f + 0.045], 0.15, TILE2, mirror="x", round=0.05),
          group("curl", [cyl("o", [0.43, 0.15, f + 0.01], [0.43, 0.15, f + 0.3], 0.095, CUT),
                         cyl("i", [0.43, 0.15, f - 0.02], [0.43, 0.15, f + 0.4], 0.05, CUT, mode="sub")], mode="sub", mirror="x"),
          box("footcut", [0, -0.5, 0], [3, 1.0, 3], CUT, mode="sub")]
    face = f - 0.02
    s += [box("brow", [0.155, 0.68, face + 0.06], [0.33, 0.11, 0.17], TILE3, rotate=[0, 0, 22], mirror="x", round=0.02),
          box("forehead", [0, 0.76, face + 0.02], [0.13, 0.17, 0.09], TILE3, rotate=[0, 0, 45]),
          orb("eye", [0.16, 0.55, face + 0.02], [0.2, 0.17, 0.16], TILE3, mirror="x"),
          cyl("pupil", [0.145, 0.54, face + 0.065], [0.145, 0.54, face + 0.3], 0.038, CUT, mirror="x", mode="sub"),
          orb("cheek", [0.245, 0.4, face + 0.01], [0.19, 0.13, 0.15], TILE, rotate=[0, 0, 28], mirror="x"),
          box("bridge", [0, 0.51, face + 0.05], [0.09, 0.22, 0.13], TILE3, round=0.15),
          orb("nose", [0, 0.42, face + 0.09], [0.19, 0.14, 0.17], TILE3),
          orb("ala", [0.085, 0.4, face + 0.07], [0.11, 0.1, 0.12], TILE3, mirror="x"),
          orb("nostril", [0.065, 0.385, face + 0.155], [0.055, 0.045, 0.09], CUT, mirror="x", mode="sub"),
          box("lips", [0, 0.22, face + 0.025], [0.52, 0.25, 0.11], TILE3, round=0.25),
          box("maw", [0, 0.22, face + 0.1], [0.4, 0.14, 0.2], CUT, mode="sub", round=0.15)]
    for i, x in enumerate((-0.09, -0.03, 0.03, 0.09)):
        s.append(box(f"tooth{i}", [x, 0.265, face + 0.015], [0.052, 0.06, 0.07], TILE3, round=0.1))
    s += [cone("fang_up", [0.15, 0.228, face + 0.045], 0.037, 0.13, TILE3, rotate=[180, 0, 0], mirror="x"),
          cone("fang_dn", [0.11, 0.2, face + 0.045], 0.032, 0.11, TILE3, mirror="x"),
          {"name": "horn", "points": [[0.2, 0.83, 0.64, 0.09], [0.37, 0.93, 0.66, 0.072], [0.45, 1.08, 0.67, 0.045], [0.42, 1.23, 0.68, 0.006]],
           "curvature": 1, "spline_behavior": "smooth", "color": TILE3, "mirror": "x", "blend": 0},
          cyl("hornbase", [0.17, 0.815, 0.64], [0.27, 0.87, 0.648], 0.108, TILE, mirror="x", round=0.05),
          group("backpanel", [shield("o", 0.34, 0.91, 0.3, 0.485, CUT), shield("i", 0.28, 0.85, 0.2, 0.6, CUT, mode="sub")], mode="sub")]
    return {"layers": [layer("Tile", s, 0.6)]}


def roof_shachihoko():
    # saddle: two ridge-tile courses and a round cap
    t = []
    for k, (w, y) in enumerate(((0.62, 0.0), (0.52, 0.09))):
        t += [box(f"core{k}", [0, y + 0.045, 0.05], [w - 0.1, 0.1, 1.0], CUT),
              box(f"noshi{k}", [0, y + 0.047, 0.05], [w, 0.07, 1.0], TILE if k else TILE2, round=0.012)]
        for j in range(3):
            t.append(box(f"jt{k}_{j}", [w / 2, y + 0.047, -0.27 + 0.32 * j + 0.16 * k], [0.06, 0.08, 0.022], CUT, mode="sub", mirror="x"))
    t.append(cyl("cap", [0, 0.17, -0.45], [0, 0.17, 0.55], 0.14, TILE3))
    for j, z in enumerate((-0.4, -0.08, 0.24, 0.5)):
        t.append(cyl(f"collar{j}", [0, 0.17, z - 0.035], [0, 0.17, z + 0.035], 0.165, TILE2, round=0.08))

    cy, cz = 0.87, 0.17  # arc centre of the body
    R, r = 0.6, 0.23
    pt = lambda rad, deg: (cy + rad * math.sin(math.radians(deg)), cz - rad * math.cos(math.radians(deg)))  # -90 bottom, 0 back, 90 top

    def disc(n, x, y, z, rad, c, **k):
        return cyl(n, [-x, y, z], [x, y, z], rad, c, **k)

    def arc(n, x, ro, ri, c, **k):
        return group(n, [disc("o", x, cy, cz, ro, c, round=k.pop("rnd", 0)), disc("i", 0.5, cy, cz, ri, c, mode="sub"),
                         box("half", [0, cy, cz - 0.5 + 0.02], [1, 2, 1], c, mode="intersect")], **k)

    m = [arc("body", 0.18, R, r, GOLD, rnd=0.25)]
    m.append(arc("belly", 0.12, r + 0.07, r - 0.04, GOLD3))
    for j, d in enumerate(range(-65, 90, 22)):  # belly plate grooves
        y, z = pt(r - 0.01, d)
        m.append(box(f"belly{j}", [0, y, z], [0.3, 0.02, 0.12], GCUT, rotate=[-d, 0, 0], mode="sub"))
    for row, (rad, off) in enumerate(((0.34, 0), (0.48, 11))):  # big crescent scales cut into both flanks
        for j, d in enumerate(range(-62 + off, 80, 23)):
            y, z = pt(rad, d)
            ty, tz = math.cos(math.radians(d)), math.sin(math.radians(d))  # toward the tail
            m.append(group(f"sc{row}_{j}", [cyl("o", [0.145, y, z], [0.4, y, z], 0.078, GCUT),
                                            cyl("i", [0.1, y + 0.036 * ty, z + 0.036 * tz], [0.45, y + 0.036 * ty, z + 0.036 * tz], 0.076, GCUT, mode="sub")],
                           mode="sub", mirror="x"))
    m.append(group("taper", [box("cut", [0.27, 0, 0], [0.2, 0.55, 0.9], GOLD, rotate=[0, -13, 0], mirror="x", round=0)], at=[0, 1.3, 0.06], mode="sub"))
    fin = [disc("o", 0.05, cy, cz, R + 0.13, GOLD2), disc("i", 0.5, cy, cz, R - 0.04, GOLD2, mode="sub"),
           box("half", [0, cy, cz - 0.5], [1, 2, 1], GOLD2, mode="intersect")]
    for j, d in enumerate(range(-62, 70, 21)):  # saw teeth
        y, z = pt(R + 0.14, d)
        fin.append(cyl(f"n{j}", [-0.2, y, z], [0.2, y, z], 0.078, GCUT, mode="sub"))
    m.append(group("dorsal", fin))

    def lobe(n, c1, r1, c2, r2, x=0.075, rays=()):  # pointed blade: overlap of two discs (y, z)
        kids = [disc("a", x, c1[0], c1[1], r1, GOLD2), disc("b", 0.5, c2[0], c2[1], r2, GOLD2, mode="intersect")]
        for i, (p, q) in enumerate(rays):
            kids.append(cyl(f"ray{i}", [x, p[0], p[1]], [x, q[0], q[1]], 0.022, GCUT, mode="sub", mirror="x"))
        return group(n, kids)

    def blade(n, a, b, w, bow, x=0.075):  # from root a to tip b (y, z), half width w, bowed toward its left
        dy, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dy, dz)
        ny, nz = -dz / ln, dy / ln
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        cs, rs = [], []
        for sag in (bow + w, bow - w):  # arcs through a and b
            rad = (ln * ln / 4 + sag * sag) / (2 * abs(sag))
            off = sag - math.copysign(rad, sag)
            cs.append((mid[0] + ny * off, mid[1] + nz * off))
            rs.append(rad)
        kids = [disc("a", x, *cs[0], rs[0], GOLD2), disc("b", 0.5, *cs[1], rs[1], GOLD2, mode="sub" if bow - w > 0 else "intersect")]
        for i, k in enumerate((-0.45, 0.45)):
            s = bow + k * w
            p = (a[0] + dy * 0.3 + ny * s * 0.84, a[1] + dz * 0.3 + nz * s * 0.84)
            q = (a[0] + dy * 0.8 + ny * s * 0.64, a[1] + dz * 0.8 + nz * s * 0.64)
            kids.append(cyl(f"ray{i}", [x, p[0], p[1]], [x, q[0], q[1]], 0.02, GCUT, mode="sub", mirror="x"))
        return group(n, kids)

    root = (1.27, 0.13)
    m += [blade("tail_f", root, (1.43, 0.68), 0.15, 0.09, x=0.07),
          blade("tail_b", root, (1.73, 0.27), 0.16, 0.1, x=0.07),
          disc("peduncle", 0.1, 1.28, 0.17, 0.14, GOLD, round=0.3)]

    # tiger head facing +Z
    m += [box("skull", [0, 0.47, 0.29], [0.46, 0.38, 0.34], GOLD, round=0.2),
          box("muzzle", [0, 0.47, 0.5], [0.38, 0.22, 0.24], GOLD2, round=0.2),
          box("jaw", [0, 0.29, 0.44], [0.36, 0.11, 0.34], GOLD, round=0.15),
          box("maw", [0, 0.37, 0.62], [0.5, 0.1, 0.34], GCUT, mode="sub", round=0.1),
          box("brow", [0.135, 0.66, 0.43], [0.23, 0.09, 0.16], GOLD3, rotate=[0, 0, 24], mirror="x", round=0.15),
          orb("socket", [0.17, 0.57, 0.47], [0.2, 0.15, 0.16], GCUT, mirror="x", mode="sub"),
          orb("eye", [0.15, 0.565, 0.445], [0.14, 0.12, 0.13], GOLD3, mirror="x"),
          cyl("pupil", [0.17, 0.565, 0.49], [0.21, 0.565, 0.6], 0.028, GCUT, mirror="x", mode="sub"),
          box("nose", [0, 0.56, 0.62], [0.16, 0.09, 0.1], GOLD3, round=0.35),
          orb("nostril", [0.05, 0.55, 0.675], [0.045, 0.04, 0.06], GCUT, mirror="x", mode="sub"),
          box("cheek", [0.22, 0.42, 0.36], [0.11, 0.17, 0.2], GOLD2, rotate=[20, 0, 0], mirror="x", round=0.35),
          cone("ear", [0.19, 0.72, 0.27], 0.07, 0.19, GOLD3, rotate=[-25, 0, -30], mirror="x")]
    for i, x in enumerate((-0.07, 0, 0.07)):
        m.append(box(f"tooth{i}", [x, 0.405, 0.59], [0.055, 0.06, 0.035], GOLD3, round=0.1))
    m += [cone("fang_up", [0.14, 0.375, 0.585], 0.036, 0.13, GOLD3, rotate=[180, 0, 0], mirror="x"),
          cone("fang_dn", [0.11, 0.37, 0.57], 0.03, 0.11, GOLD3, mirror="x")]
    # pectoral fins sweeping up and back off the cheeks
    pf = blade("blade", (0, 0), (0.42, -0.25), 0.15, -0.07, x=0.045)
    m.append(group("pec", [pf], at=[0.23, 0.36, 0.33], rotate=[0, 0, -34], mirror="x"))
    return scaled({"layers": [layer("Metal", m, 0.35), layer("Tile", t, 0.6)]}, 0.845)


if __name__ == "__main__":
    name = sys.argv[1]
    d = ROOT / "japanese" / "architecture/roofs" / name / "candidates"
    json.dump(globals()[name](), open(d / "c01.json", "w"), indent=1)
