"""Medieval batch 11: glazed pitcher, grain sacks, canopy bed.
    python tools/designs/jug_pitcher.py   -> writes candidates/c01.json for all three
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ROOT_M, group, ring, around, around_point
from hand_batch4 import cube, rod, ball, layer
from well_roofed import sharp


def turned(n, prof, c, y=0.0, **k):
    """Lathe from [radius, absolute height] points."""
    mid = (prof[0][1] + prof[-1][1]) / 2
    return {"name": n, "brush": "lathe", "at": k.pop("at", [0, round(y + mid, 4), 0]), "color": c,
            "profile": [[r, round(h - mid, 4)] for r, h in prof], **k}


def pitcher():
    C, G, D = "#bd7248", "#8f9448", "#a5613d"
    body = [[0.082, 0.02], [0.108, 0.055], [0.137, 0.1], [0.147, 0.14], [0.14, 0.18], [0.115, 0.22], [0.08, 0.26],
            [0.063, 0.295], [0.062, 0.33], [0.07, 0.365], [0.082, 0.39], [0.082, 0.4]]
    s = [turned("body", body, C),
         rod("foot", [0, 0, 0], [0, 0.03, 0], 0.1, D, round=0.02)]
    for i, a, p in around(14, 0.103, 0.004):  # thumbed base
        s.append(ball(f"thumb{i}", p, [0.028, 0.035, 0.028], D, mode="sub"))
    for k, (y, r) in enumerate(((0.185, 0.139), (0.212, 0.122))):
        s.append(ring(f"incise{k}", y - 0.005, y + 0.005, 0.2, r - 0.005, "#6f7438", mode="sub"))
    s += [ring("lip", 0.383, 0.402, 0.089, 0.06, G), ring("collar", 0.288, 0.306, 0.072, 0.05, G),
          {"name": "spout", "points": [[0, 0.345, 0.045, 0.03], [0, 0.375, 0.085, 0.028], [0, 0.392, 0.125, 0.016]], "curvature": 1, "spline_behavior": "smooth", "color": G},
          cube("lipcut", [0, 0.452, 0.1], [0.3, 0.1, 0.2], G, mode="sub", round=0),
          group("handle", [rod("ho", [-0.023, 0.262, -0.092], [0.023, 0.262, -0.092], 0.112, G, round=0.06),
                           rod("hi", [-0.1, 0.262, -0.092], [0.1, 0.262, -0.092], 0.084, G, mode="sub", round=0),
                           cube("hk", [0, 0.262, -0.2], [0.2, 0.3, 0.3], G, mode="intersect", round=0)]),
          turned("hollow", [[0.0, 0.045], [0.085, 0.07], [0.128, 0.14], [0.1, 0.21], [0.05, 0.28], [0.048, 0.33], [0.064, 0.39], [0.07, 0.43]], D, mode="sub"),
          rod("channel", [0, 0.408, 0.03], [0, 0.408, 0.16], 0.022, D, mode="sub")]
    s = [sharp(o) for o in s]
    return {"layers": [layer("Terracotta", s, 0.45)]}


def sack(n, at, c, fold, tie, rotate=(0, 0, 0)):
    """Standing sack: plump body, gathered neck, flat tie band, loose ruffled cloth above."""
    k = [turned("bag" + n, [[0.14, 0.0], [0.19, 0.035], [0.215, 0.13], [0.207, 0.25], [0.175, 0.36], [0.12, 0.43], [0.07, 0.475], [0.055, 0.51], [0.05, 0.54]], c)]
    for i in range(8):  # folds running down from the tie
        q = math.radians(45 * i + 10)
        sn, cs = math.sin(q), math.cos(q)
        k.append(rod(f"pleat{n}{i}", [0.155 * sn, 0.405, 0.155 * cs], [0.062 * sn, 0.5, 0.062 * cs], 0.014, fold, mode="sub", round=1))
    for i in range(6):  # ruffle: flat lobes splaying out above the band, uneven on purpose
        lobe = ball(f"lobe{n}{i}", [0, 0.585 + 0.012 * (i % 2), 0.048], [0.125, 0.13 - 0.02 * (i % 3), 0.038], fold if i % 2 else c,
                    rotate=[34 + 9 * (i % 3), 0, 0])
        k.append(group(f"ruf{n}{i}", [lobe], rotate=[0, 60 * i, 0]))
    k += [ball("heart" + n, [0, 0.555, 0], [0.09, 0.08, 0.09], fold),
          rod("tie" + n, [0, 0.5, 0], [0, 0.535, 0], 0.068, tie, round=0.1),
          rod("tail" + n, [0.02, 0.52, 0.068], [0.045, 0.45, 0.115], 0.012, tie, round=1),
          cube("seam" + n, [0.215, 0.18, 0], [0.024, 0.3, 0.012], fold, mode="sub", round=0)]
    for o in k:
        sharp(o)
        if o["name"].startswith(("ruf", "heart")):  # soft joins: one crumpled piece of cloth, not petals
            for q in o.get("children", [o]):
                q["blend"] = 0.012
    return group("sack" + n, k, at=at, rotate=list(rotate))


def sacks():
    s = [sack("a", [-0.215, -0.015, -0.08], "#c6ab7c", "#b0946a", "#80552f", rotate=(0, -25, 0)),
         sack("b", [0.215, -0.015, -0.11], "#b99c6c", "#a38a5e", "#80552f", rotate=(0, 40, 0)),
         sack("c", [0.02, -0.02, 0.24], "#d4bd90", "#bba478", "#80552f", rotate=(-17, 8, 0)),
         cube("floor", [0, -0.2, 0], [2, 0.4, 2], "#b99c6c", mode="sub", round=0)]
    s[-1]["blend"] = 0
    return {"layers": [layer("Accent", s, 0.95)]}


def bed():
    O, O2, O3 = "#8f6640", "#a77c50", "#c29a68"
    X, Z, w, a = 1.0, 0.66, [], []
    for i, (sx, sz) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        p = [sx * X, 0, sz * Z]
        def box(n, y0, y1, d, c=O, n_=i, p=p):
            return cube(f"{n}{n_}", [p[0], round((y0 + y1) / 2, 3), p[2]], [d, round(y1 - y0, 3), d], c, round=0.015)
        def disc(n, y, r, t=0.035, n_=i, p=p):
            return rod(f"{n}{n_}", [p[0], y - t / 2, p[2]], [p[0], y + t / 2, p[2]], r, O3, round=0.02)
        w += [box("foot", 0, 0.14, 0.18), box("railblk", 0.14, 0.7, 0.145),
              turned(f"shaft{i}", [[0.05, 0.69], [0.078, 0.77], [0.085, 0.86], [0.06, 0.98], [0.048, 1.08], [0.066, 1.3], [0.062, 1.5], [0.045, 1.72], [0.072, 1.82], [0.055, 1.89]], O2, at=[p[0], 1.29, p[2]]),
              disc("r0", 0.715, 0.082), disc("r1", 1.08, 0.064), disc("r2", 1.87, 0.075),
              box("head", 1.885, 2.04, 0.145)]
    # side and end rails with sunk panels
    for s in (-1, 1):
        w.append(cube(f"side{s}", [0, 0.43, s * Z], [1.9, 0.3, 0.09], O, round=0.015))
        for k, x in enumerate((-0.62, 0, 0.62)):
            w.append(cube(f"sp{s}{k}", [x, 0.43, s * (Z + 0.045)], [0.52, 0.17, 0.05], O2, mode="sub", round=0.02))
        for x in (-X, X):
            for y in (0.36, 0.5):
                w.append(rod(f"peg{s}{x}{y}", [x, y, s * (Z + 0.06)], [x, y, s * (Z + 0.095)], 0.022, O3, round=0.02))
    w += [cube("footrail", [X, 0.43, 0], [0.09, 0.3, 1.24], O, round=0.015),
          cube("footpanel", [X + 0.045, 0.43, 0], [0.05, 0.17, 1.0], O2, mode="sub", round=0.02),
          cube("deck", [0, 0.34, 0], [1.94, 0.06, 1.26], O, round=0),
          cube("headboard", [-X, 0.93, 0], [0.08, 0.86, 1.22], O, round=0.015),
          cube("crest", [-X, 1.39, 0], [0.13, 0.09, 1.22], O3, round=0.02)]
    for k, z in enumerate((-0.38, 0, 0.38)):
        w += [cube(f"hb{k}", [-X + 0.04, 1.03, z], [0.05, 0.52, 0.3], O2, mode="sub", round=0.02),
              cube(f"hbr{k}", [-X + 0.015, 1.03, z], [0.04, 0.4, 0.18], O3, round=0.03)]
    # tester: frame, stepped cornice, coffered ceiling, fascia with scalloped lower edge
    w += [cube("tester", [0, 2.08, 0], [2.14, 0.09, 1.46], O, round=0.01),
          cube("corn1", [0, 2.14, 0], [2.22, 0.05, 1.54], O3, round=0.01),
          cube("corn2", [0, 2.18, 0], [2.14, 0.05, 1.46], O2, round=0.01)]
    for x in (-0.66, 0, 0.66):
        for z in (-0.32, 0.32):
            w.append(cube(f"coffer{x}{z}", [x, 2.035, z], [0.54, 0.07, 0.5], O2, mode="sub", round=0.02))
            w.append(cube(f"roofp{x}{z}", [x, 2.205, z], [0.54, 0.04, 0.5], O, mode="sub", round=0.02))
    for s in (-1, 1):
        fz, fx = s * (Z + 0.03), s * (X + 0.03)
        kids = [cube(f"fas{s}", [0, 1.975, fz], [1.9, 0.13, 0.06], O2, round=0)]
        kids += [rod(f"sc{s}{k}", [-0.8 + 0.2 * k, 1.9, fz - 0.1], [-0.8 + 0.2 * k, 1.9, fz + 0.1], 0.075, O2, mode="sub", round=0) for k in range(9)]
        w.append(group(f"fz{s}", kids))
        kids = [cube(f"fasx{s}", [fx, 1.975, 0], [0.06, 0.13, 1.2], O2, round=0)]
        kids += [rod(f"scx{s}{k}", [fx - 0.1, 1.9, -0.48 + 0.192 * k], [fx + 0.1, 1.9, -0.48 + 0.192 * k], 0.072, O2, mode="sub", round=0) for k in range(6)]
        w.append(group(f"fx{s}", kids))
    a += [cube("mattress", [0.0, 0.53, 0], [1.9, 0.3, 1.22], "#ddd0b4", round=0.25),
          cube("cover", [0.27, 0.62, 0], [1.34, 0.17, 1.27], "#a8473a", round=0.2),
          cube("fold", [-0.38, 0.69, 0], [0.22, 0.09, 1.25], "#e8ddc2", round=0.6),
          cube("pillow", [-0.73, 0.73, 0.3], [0.34, 0.17, 0.52], "#efe7d2", round=0.75, mirror="z")]
    return {"layers": [layer("Wood", [sharp(o) for o in w], 0.75), layer("Accent", a, 0.95)]}


if __name__ == "__main__":
    for d, f in (("containers/jug_pitcher", pitcher), ("containers/sack_grain", sacks), ("furniture/bed_canopy", bed)):
        json.dump(f(), open(ROOT_M / "props" / d / "candidates" / "c01.json", "w"), indent=1)
