"""Japanese karahafu gable, gassho thatch slope and tatami floor.
    python tools/designs/roof_karahafu.py roof_karahafu|roof_kayabuki|floor_tatami   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from render import ROOT
from roof_hongawara import r4, box, cyl, group
from hand_batch4 import layer

W1, W2, W3, WCUT = "#9a7048", "#ad8258", "#c0986a", "#77553a"
TILE, TILE2, TILE3, CUT = "#8f979f", "#9ca3aa", "#a9b0b6", "#646b74"
GOLD, GOLD3, GCUT = "#d2a548", "#edcd7a", "#96712c"


def hexa(n, at, r, depth, c):
    return {"name": n, "brush": "polygon", "points": 6, "at": r4(at), "size": [2 * r, depth, 2 * r], "rotate": [90, 0, 0],
            "color": c, "blend": 0, "round": 0}


def roof_karahafu():
    X, YE, H = 1.5, 0.64, 0.54  # half width, top of board at the eave, rise
    R1 = R2 = (X * X + H * H) / (4 * H)
    C1 = YE + H - R1           # centre of the middle (convex) arc
    C2 = YE + R2               # centres of the side (concave) arcs, at x = +-X
    xi = X * R1 / (R1 + R2)    # inflection

    def top(x):  # top edge of the profile
        x = abs(x)
        return C1 + math.sqrt(R1 * R1 - x * x) if x < xi else C2 - math.sqrt(R2 * R2 - (X - x) ** 2)

    def band(n, ot, ob, z0, z1, c, **k):
        """Slab following the profile, from offset ob up to ot, between z0 and z1."""
        z, d = (z0 + z1) / 2, z1 - z0
        mid = group(n + "m", [cyl("o", [0, C1, z0], [0, C1, z1], R1 + ot, c), cyl("i", [0, C1, z0 - 0.1], [0, C1, z1 + 0.1], R1 + ob, c, mode="sub"),
                              box("c", [0, C1 + 2, z], [2 * xi + 0.004, 4, d], c, mode="intersect")])
        side = group(n + "s", [cyl("o", [X, C2, z0], [X, C2, z1], R2 - ob, c), cyl("i", [X, C2, z0 - 0.1], [X, C2, z1 + 0.1], R2 - ot, c, mode="sub"),
                               box("c", [(X + xi) / 2, C2 - 2, z], [X - xi, 4, d], c, mode="intersect")], mirror="x")
        return group(n, [mid, side], **k)

    fine = [(X * i / 300, top(X * i / 300)) for i in range(301)]
    arc = [0]
    for (x0, y0), (x1, y1) in zip(fine, fine[1:]):
        arc.append(arc[-1] + math.hypot(x1 - x0, y1 - y0))

    def at(d, off):  # point at arc length d from the apex, off above the deck line
        i = next((k for k, a in enumerate(arc) if a >= d), 300)
        i = min(max(i, 1), 299)
        dx, dy = fine[i + 1][0] - fine[i - 1][0], fine[i + 1][1] - fine[i - 1][1]
        ln = math.hypot(dx, dy)
        return fine[i][0] - dy / ln * off, fine[i][1] + dx / ln * off

    N = 8
    e = arc[-1] / N
    tile = [band("deck", 0.055, -0.012, -0.4, 0.37, TILE)]
    zs = (-0.32, -0.16, 0.0, 0.16, 0.32)
    for i, z in enumerate(zs):
        for k in range(N):  # each tile laps the one below; its lower end has a lip
            a, b, c = at(k * e, 0.06), at((k + 1) * e - 0.014, 0.06), at((k + 1) * e - 0.055, 0.06)
            tile += [cyl(f"t{i}_{k}", [a[0], a[1], z], [b[0], b[1], z], 0.052, TILE3 if k % 2 else TILE2, mirror="x", round=0.06),
                     cyl(f"l{i}_{k}", [c[0], c[1], z], [b[0], b[1], z], 0.061, TILE3, mirror="x", round=0.06)]
        tile += [cyl(f"cap{i}", [X - 0.03, YE + 0.06, z], [X + 0.06, YE + 0.06, z], 0.068, TILE2, mirror="x", round=0.06),
                 cyl(f"ring{i}", [X + 0.045, YE + 0.06, z], [X + 0.1, YE + 0.06, z], 0.042, CUT, mirror="x", mode="sub"),
                 cyl(f"boss{i}", [X + 0.02, YE + 0.06, z], [X + 0.062, YE + 0.06, z], 0.026, TILE3, mirror="x")]
    for k in range(1, N):  # pan tile joints between the cover rows
        x, y = at(k * e + 0.03, 0.055)
        x1, y1 = at(k * e + 0.04, 0.055)
        x0, y0 = at(k * e + 0.02, 0.055)
        for i, z in enumerate((-0.24, -0.08, 0.08, 0.24)):
            tile.append(box(f"pj{k}_{i}", [x, y, z], [0.016, 0.03, 0.07], CUT, mirror="x", mode="sub") |
                        {"rotate": [0, 0, round(math.degrees(math.atan2(y1 - y0, x1 - x0)), 2)]})
    # eave edge: a tile lip under the row ends, with a shadow groove
    tile += [box("eave", [X - 0.01, YE - 0.01, -0.015], [0.09, 0.09, 0.77], TILE3, mirror="x", round=0.015),
             box("eavegroove", [X + 0.035, YE - 0.012, -0.015], [0.03, 0.022, 0.8], CUT, mirror="x", mode="sub")]
    ya = YE + H
    tile += [cyl("ridge", [0, ya + 0.12, -0.4], [0, ya + 0.12, 0.35], 0.085, TILE),
             *[cyl(f"collar{k}", [0, ya + 0.12, z], [0, ya + 0.12, z + 0.06], 0.1, TILE2, round=0.08) for k, z in enumerate((-0.4, -0.15, 0.08, 0.3))]]

    wood = [band("roofboard", 0.0, -0.075, -0.4, 0.3, W1),
            band("hafu", 0.025, -0.2, 0.27, 0.39, W2),
            band("hafugroove", -0.145, -0.165, 0.375, 0.45, WCUT, mode="sub"),
            band("hafulip", -0.02, -0.04, 0.375, 0.45, WCUT, mode="sub")]
    for k, z in enumerate((-0.3, -0.1, 0.1)):  # curved rafters seen from below
        wood.append(band(f"raf{k}", -0.06, -0.13, z - 0.035, z + 0.035, W3))
    # gable board set back under the bargeboard, carried by the rainbow beam
    wood.append(group("gable", [box("p", [0, 0.7, 0.15], [2.6, 1.1, 0.08], W1),
                                band("g", -0.19, -1.14, 0.0, 0.3, W1, mode="intersect"),
                                box("lo", [0, 0, 0.15], [3, 0.36, 1], W1, mode="sub"),
                                *[box(f"s{i}", [0.2 * i - 1.1, 0.7, 0.19], [0.018, 1.2, 0.02], WCUT, mode="sub") for i in range(12)]]))
    wood += [group("beam", [box("b", [0, 0.11, 0.2], [2.96, 0.22, 0.24], W2, round=0.015),
                            cyl("arch", [0, -2.62, 0], [0, -2.62, 0.6], 2.68, WCUT, mode="sub"),
                            box("g", [0, 0.155, 0.32], [2.3, 0.022, 0.03], WCUT, mode="sub"),
                            *[cyl(f"eyebrow{i}", [x, 0.08, 0.3], [x, 0.08, 0.4], 0.09, WCUT, mode="sub") for i, x in enumerate((-1.08, 1.08))]]),
             box("daito", [1.36, 0.27, 0.2], [0.18, 0.12, 0.3], W3, mirror="x", round=0.015),
             box("hijiki", [1.34, 0.36, 0.2], [0.3, 0.08, 0.26], W2, mirror="x", round=0.01),
             box("keta", [1.36, 0.47, -0.05], [0.16, 0.16, 0.7], W1, mirror="x", round=0.015)]
    # frog-leg strut (kaerumata) under the apex
    ky = 0.21
    wood += [group("kaerumata", [cyl("o", [0, ky - 0.05, 0.18], [0, ky - 0.05, 0.25], 0.46, W3),
                                 cyl("i", [0, ky - 0.19, 0.0], [0, ky - 0.19, 0.4], 0.42, W3, mode="sub"),
                                 box("c", [0, ky + 1, 0.2], [0.84, 2.02, 0.4], W3, mode="intersect")]),
             box("kmblock", [0, ky + 0.45, 0.22], [0.2, 0.1, 0.12], W2, round=0.01),
             box("kmpost", [0, ky + 0.62, 0.21], [0.11, 0.3, 0.09], W2)]
    # gegyo pendant hung from the apex
    gy = ya - 0.27
    wood.append(group("gegyo", [box("neck", [0, gy + 0.05, 0.39], [0.2, 0.2, 0.07], W3),
                                cyl("lobe", [0.13, gy - 0.05, 0.355], [0.13, gy - 0.05, 0.425], 0.11, W3, mirror="x"),
                                cyl("drop", [0, gy - 0.12, 0.355], [0, gy - 0.12, 0.425], 0.11, W3),
                                cyl("eye", [0.14, gy - 0.05, 0.3], [0.14, gy - 0.05, 0.6], 0.045, WCUT, mirror="x", mode="sub"),
                                cyl("bite", [0.27, gy + 0.05, 0.3], [0.27, gy + 0.05, 0.6], 0.08, WCUT, mirror="x", mode="sub"),
                                box("vein", [0, gy - 0.17, 0.43], [0.022, 0.14, 0.03], WCUT, mode="sub")]))

    metal = [hexa("rosette", [0, gy + 0.02, 0.435], 0.075, 0.04, GOLD), hexa("pin", [0, gy + 0.02, 0.465], 0.035, 0.035, GOLD3)]
    for i, x in enumerate((0.34, 0.75, 1.14)):
        metal.append({**hexa(f"nail{i}", [x, top(x) - 0.085, 0.395], 0.042, 0.035, GOLD), "mirror": "x"})
    metal += [group("shoe", [band("b", 0.033, -0.208, 0.262, 0.398, GOLD), box("c", [1.45, 0.6, 0.33], [0.17, 0.6, 0.3], GOLD, mode="intersect"),
                             box("g", [1.42, 0.6, 0.4], [0.02, 0.6, 0.03], GCUT, mode="sub")], mirror="x"),
              box("beamshoe", [1.44, 0.11, 0.2], [0.11, 0.24, 0.26], GOLD, mirror="x", round=0.012),
              hexa("beamnail", [1.44, 0.11, 0.335], 0.035, 0.03, GOLD3) | {"mirror": "x"},
              cyl("ridgeend", [0, ya + 0.12, 0.33], [0, ya + 0.12, 0.4], 0.11, GOLD, round=0.05),
              cyl("ridgeboss", [0, ya + 0.12, 0.39], [0, ya + 0.12, 0.425], 0.05, GOLD3)]
    return {"layers": [layer("Tile", tile, 0.6), layer("Wood", wood, 0.8), layer("Metal", metal, 0.35)]}


def roof_kayabuki():
    A = 55
    ca, sa = math.cos(math.radians(A)), math.sin(math.radians(A))
    L, T, B, Y = 4.0, 0.65, 0.95, 3.65  # front slope length, thickness, back stub length, ridge height
    STRAW, STRAW2, SCUT, ROPE = "#c2ad74", "#b7a268", "#927f50", "#a58d62"

    def front(n, kids, **k):  # local: y outward from the thatch face, z down the slope
        return group(n, kids, at=[0, Y, 0], rotate=[A, 0, 0], **k)

    def back(n, kids, **k):  # same with z negative down the slope
        return group(n, kids, at=[0, Y, 0], rotate=[-A, 0, 0], **k)

    def halves(n, make, c):  # front and back parts, each cut at the ridge plane
        return [group(n + s, [frame(n, make(sign)), box("half", [0, 3, sign * 2.99], [3, 9, 6], c, mode="intersect")])
                for s, frame, sign in (("f", front, 1), ("b", back, -1))]

    ragged = (0.17, 0.09, 0.13, 0.07, 0.2, 0.11, 0.08, 0.16, 0.1, 0.19, 0.07, 0.14, 0.12, 0.18, 0.09)

    def course(n, a, b, c, seed, depth=0.26):  # wedge lifted to its lower end, rounded lip, torn edge
        ang = math.degrees(math.atan2(0.15, b - a))
        kids = [box("w", [0, -0.135, (a + b) / 2 - 0.05], [3.0, 0.24, b - a - 0.1], c, round=0.03) | {"rotate": [round(-ang, 3), 0, 0]},
                cyl("lip", [-1.5, -0.055, b - 0.115], [1.5, -0.055, b - 0.115], 0.115, c)]
        for i in range(16):  # period 15 x 0.2 m, so both cut sides match
            d = ragged[(i + seed) % 15]
            for j, (x, k) in enumerate(((-1.5 + 0.2 * i, d), (-1.4 + 0.2 * i, ragged[(i + seed + 7) % 15] * 0.5))):
                kids.append(box(f"r{i}_{j}", [x, 0.0, b + 0.015], [k, depth, k], SCUT, mode="sub") | {"rotate": [0, 45, 0]})
        kids.append(box("side", [0, 0, (a + b) / 2], [3.0, 3, b - a + 1], c, mode="intersect"))
        return group(n, kids)

    zc = L - 0.36
    thatch = halves("base", lambda s: [box("s", [0, -(T + 0.1) / 2, s * (zc if s > 0 else B) / 2], [3.0, T - 0.1, zc if s > 0 else B], STRAW2)], STRAW2)
    thatch.append(front("eave", [cyl("roll", [-1.5, -0.31, zc], [1.5, -0.31, zc], 0.34, STRAW2)]))
    thatch += [front("c1", [course("k1", 0.1, 1.75, STRAW, 0)]),
               front("c2", [course("k2", 1.45, 2.9, STRAW2, 5)]),
               front("c3", [course("k3", 2.6, L + 0.02, STRAW, 10, 0.34)])]
    thatch.append(back("cb", [box("s", [0, -0.12, -(B + 0.16) / 2], [3.0, 0.14, B - 0.16], STRAW, round=0.04)]))
    cuts = []
    for j, y in enumerate((-0.27, -0.45)):  # layer lines on the cut sides
        cuts.append(box(f"sl{j}", [1.5, y, L / 2], [0.05, 0.022, L - 0.5], SCUT, mode="add", mirror="x"))
    thatch = [group("thatch", thatch + [front("cuts", cuts, mode="sub")])]

    wood, rope = [], []
    # ridge cover: planks lapping each face, a log on the apex, hold-down poles
    planks = lambda s: [box(f"p{i}", [-1.25 + 0.5 * i, -0.045, s * 0.42], [0.485, 0.11, 0.9], W1 if i % 2 else W2, round=0.012) for i in range(6)] + \
        [box("edge", [0, -0.005, s * 0.87], [3.0, 0.12, 0.11], W3, round=0.015),
         cyl("hold", [-1.5, 0.05, s * 0.55], [1.5, 0.05, s * 0.55], 0.065, W3)]
    wood += halves("cover", planks, W1)
    wood.append(cyl("munagi", [-1.5, Y + 0.14, 0], [1.5, Y + 0.14, 0], 0.15, W2))
    # crossed billets
    for k, x in enumerate((-1.0, 0.0, 1.0)):
        for s, frame, sign, dx in (("f", front, 1, -0.075), ("b", back, -1, 0.075)):
            wood.append(frame(f"x{k}{s}", [cyl("log", [x + dx, 0.075, -sign * 0.6], [x + dx, 0.075, sign * 0.8], 0.078, W3, round=0.04),
                                           cyl("ring", [x + dx, 0.075, -sign * 0.56], [x + dx, 0.075, -sign * 0.52], 0.09, WCUT, mode="sub"),
                                           cyl("core", [x + dx, 0.075, -sign * 0.58], [x + dx, 0.075, -sign * 0.52], 0.05, W3)]))
        rope.append(box(f"tie{k}", [x, Y + 0.3, 0], [0.34, 0.08, 0.17], ROPE, round=0.3))
    # pole frame under the thatch: horizontal poles lashed to principal rafters
    for k, x in enumerate((-1.0, 0.0, 1.0)):
        wood += halves(f"sasu{k}", lambda s: [cyl("p", [x, -T - 0.14, -s * 0.9], [x, -T - 0.14, s * (L - 0.25 if s > 0 else B)], 0.1, W1, round=0.02)], W1)
    for i in range(7):
        z = 0.75 + 0.48 * i
        wood.append(front(f"pole{i}", [cyl("p", [-1.5, -T - 0.02, z], [1.5, -T - 0.02, z], 0.06, W2)]))
        for k, x in enumerate((-1.0, 0.0, 1.0)):
            rope.append(front(f"lash{i}_{k}", [box("r", [x, -T - 0.06, z], [0.15, 0.13, 0.06], ROPE, round=0.3) | {"rotate": [0, 35, 0]}]))
    wood.append(back("bpole", [cyl("p", [-1.5, -T - 0.02, -0.75], [1.5, -T - 0.02, -0.75], 0.06, W2)]))
    wood.append(cyl("under", [-1.5, Y - 1.35, 0], [1.5, Y - 1.35, 0], 0.12, W2))
    for k, x in enumerate((-1.0, 0.0, 1.0)):
        wood.append(box(f"king{k}", [x, Y - 1.32, 0], [0.14, 0.2, 0.4], W1, round=0.02))
    return {"layers": [layer("Accent", thatch + rope, 0.95), layer("Wood", wood, 0.8)]}


def floor_tatami():
    S, B = 1.82, 0.045        # module, half a timber strip (neighbours make the full one)
    I = S - 2 * B             # mat pocket
    MW, HERI = I / 2, 0.034
    MAT, WEAVE, CLOTH, CCUT = "#c3bd80", "#a39d66", "#587479", "#41585c"
    acc = []
    for k, x in enumerate((-MW / 2, MW / 2)):
        acc.append(box(f"mat{k}", [x, 0.05, 0], [MW - 0.006, 0.06, I - 0.004], MAT, round=0.004))
        acc.append(box(f"weave{k}", [x, 0.08, 0], [MW - 2 * HERI, 0.012, 0.012], WEAVE, mode="sub") |
                   {"repeat": {"linear": [1, 1, 38], "steps": [0, 0, 0.045]}})
        for j, s in enumerate((-1, 1)):
            hx = x + s * (MW / 2 - HERI / 2 - 0.003)
            acc.append(box(f"heri{k}{j}", [hx, 0.058, 0], [HERI, 0.052, I - 0.004], CLOTH, round=0.006))
            acc.append(box(f"stitch{k}{j}", [hx - s * 0.008, 0.084, 0], [0.005, 0.006, I], CCUT, mode="sub"))
    wood = [box("base", [0, 0.012, 0], [S, 0.024, S], W1)]
    c = S / 2 - B / 2
    frame = [box("outer", [0, 0.0375, 0], [S, 0.075, S], W2),
             box("pocket", [0, 0.05, 0], [I, 0.1, I], W2, mode="sub")]
    for k, (x, z, a) in enumerate(((c, c, -45), (-c, c, 45), (c, -c, 45), (-c, -c, -45))):
        frame.append(box(f"mitre{k}", [x, 0.075, z], [0.14, 0.012, 0.005], WCUT, mode="sub") | {"rotate": [0, a, 0]})
    for k, (dx, dz) in enumerate(((1, 0), (0, 1))):
        frame.append(box(f"groove{k}", [dx * (S / 2 - 0.027), 0.075, dz * (S / 2 - 0.027)], [0.006 if dx else S - 0.14, 0.008, S - 0.14 if dx else 0.006],
                         WCUT, mode="sub", mirror="x" if dx else "z"))
    wood.append(group("frame", frame))
    return {"layers": [layer("Accent", acc, 0.9), layer("Wood", wood, 0.7)]}


if __name__ == "__main__":
    name = sys.argv[1]
    cat = "interior" if name == "floor_tatami" else "roofs"
    d = ROOT / "japanese/architecture" / cat / name / "candidates"
    json.dump(globals()[name](), open(d / "c01.json", "w"), indent=1)
