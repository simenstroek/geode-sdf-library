"""Japanese batch: igeta well, kosatsu notice board, tansu chest.
    python tools/designs/well_igeta.py well_igeta|kosatsu_board|tansu_chest   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import group, ROOT
from hand_batch4 import cube, rod, ball, layer

W1, W2, W3 = "#a07a4c", "#8a643c", "#b58c5a"
ST, ST2 = "#a39c8c", "#b7b09e"
TL, TL2 = "#5d6670", "#6c7680"
IRON, IRON2 = "#6f747c", "#8a8f97"


def c0(*a, **k):
    k.setdefault("round", 0.005)
    return cube(*a, **k)


def well_igeta():
    w, s = [], []
    for i in range(4):
        yc = round(0.12 + 0.2 * i + 0.1, 3)
        up = i % 2  # which beam family keeps the upper half at the corners
        for sg in (-1, 1):
            for ax in "xz":
                at = lambda a, b: [a, yc, b] if ax == "x" else [b, yc, a]
                sz = [1.64, 0.2, 0.2] if ax == "x" else [0.2, 0.2, 1.64]
                keep_top = (ax == "x") == bool(up)
                ny = yc - 0.05 if keep_top else yc + 0.05  # notch removes the half the other beam fills
                kids = [c0(f"b{i}{ax}{sg}", at(0, sg * 0.55), sz, W1 if i % 2 else W2, round=0.012)]
                for e in (-1, 1):
                    n = at(e * 0.55, sg * 0.55)
                    n[1] = ny
                    kids.append(c0(f"n{i}{ax}{sg}{e}", n, [0.2, 0.1, 0.22] if ax == "x" else [0.22, 0.1, 0.2], W1, mode="sub", round=0))
                    # end-grain relief: a shallow cut across each projecting end
                    g = at(e * 0.815, sg * 0.55)
                    kids.append(c0(f"e{i}{ax}{sg}{e}", g, [0.012, 0.12, 0.12] if ax == "x" else [0.12, 0.12, 0.012], W3, mode="sub", round=0))
                o = at(0, sg * 0.65)
                kids.append(c0(f"g{i}{ax}{sg}", o, [0.9, 0.012, 0.03] if ax == "x" else [0.03, 0.012, 0.9], W3, mode="sub", round=0))
                w.append(group(f"beam{i}{ax}{sg}", kids))
    for h in (-1, 1):  # plank cover halves
        x = h * 0.255
        kids = [c0(f"cv{h}", [x, 0.93, 0], [0.49, 0.04, 1.0], W3, round=0.01),
                c0(f"seam{h}", [x, 0.945, 0], [0.01, 0.03, 1.02], W3, mode="sub", round=0)]
        for z in (-0.12, 0.12):
            kids.append(c0(f"post{h}{z}", [x, 0.965, z], [0.04, 0.05, 0.04], W2))
        kids.append(c0(f"bar{h}", [x, 1.0, 0], [0.04, 0.03, 0.28], W2, round=0.01))
        w.append(group(f"cover{h}", kids))
    s += [c0("apron", [0, 0.03, 0], [1.8, 0.06, 1.8], ST, round=0.01),
          c0("step", [0, 0.09, 0], [1.7, 0.06, 1.7], ST2, round=0.01),
          c0("hole", [0, 0.06, 0], [0.9, 0.3, 0.9], ST, mode="sub", round=0)]
    for k in (-1, 1):
        for j in (-0.55, 0.0, 0.55):  # joints in the apron band, all four sides
            s.append(c0(f"ja{k}{j}", [j, 0.06, k * 0.86], [0.014, 0.03, 0.09], ST, mode="sub", round=0))
            s.append(c0(f"jb{k}{j}", [k * 0.86, 0.06, j], [0.09, 0.03, 0.014], ST, mode="sub", round=0))
        s.append(c0(f"jc{k}", [0, 0.12, k * 0.835], [1.6, 0.012, 0.014], ST, mode="sub", round=0))
        s.append(c0(f"jd{k}", [k * 0.835, 0.12, 0], [0.014, 0.012, 1.6], ST, mode="sub", round=0))
    return {"layers": [layer("Stone", s, 0.9), layer("Wood", w, 0.75)]}


def kosatsu_board():
    s, w, t = [], [], []
    s += [c0("plinth", [0, 0.1, 0], [2.4, 0.2, 1.3], ST, round=0.01), c0("kerb", [0, 0.28, 0.55], [2.4, 0.16, 0.14], ST2, round=0.01)]
    for i in range(4):
        x = -0.9 + 0.6 * i
        s.append(c0(f"kj{i}", [x, 0.28, 0.63], [0.014, 0.14, 0.03], ST, mode="sub", round=0))
        s.append(c0(f"pj{i}", [-0.9 + 0.6 * i + 0.3, 0.1, 0.65], [0.014, 0.18, 0.03], ST, mode="sub", round=0))
        s.append(c0(f"pb{i}", [x + 0.3, 0.1, -0.65], [0.014, 0.18, 0.03], ST, mode="sub", round=0))
    for sg in (-1, 1):
        s.append(c0(f"foot{sg}", [sg * 0.9, 0.25, 0], [0.34, 0.1, 0.34], ST2, round=0.01))
        s.append(c0(f"sj{sg}", [sg * 1.2, 0.1, 0], [0.03, 0.18, 0.014], ST, mode="sub", round=0))
        w.append(c0(f"post{sg}", [sg * 0.9, 1.35, 0], [0.18, 2.1, 0.18], W2, round=0.01))
        w.append(c0(f"tie{sg}", [sg * 0.9, 2.4, 0], [0.12, 0.12, 1.0], W2, round=0.01))
        w.append(c0(f"king{sg}", [sg * 0.9, 2.5, 0], [0.1, 0.2, 0.1], W2))
        w.append(c0(f"purl{sg}f", [sg * 0.0, 2.41, 0.55], [2.3, 0.08, 0.08], W2))
        w.append(c0(f"purl{sg}b", [sg * 0.0, 2.41, -0.55], [2.3, 0.08, 0.08], W2))
    w.append(c0("head", [0, 2.33, 0], [1.9, 0.14, 0.14], W1, round=0.01))
    w.append(c0("ridgeb", [0, 2.62, 0], [2.3, 0.1, 0.1], W2))
    for y in (1.0, 1.57, 2.12):  # rails, both faces share them
        w.append(c0(f"rail{y}", [0, y, 0], [1.62, 0.08, 0.1], W2, round=0.008))
    n = 0
    for y, h in ((1.285, 0.45), (1.845, 0.43)):
        for xc in (-0.4, 0.4):
            for sg in (-1, 1):
                kids = [c0(f"bd{n}", [xc, y, sg * 0.075], [0.7, h, 0.04], W3 if n % 2 else W1, round=0.006)]
                for q in (-0.17, 0.0, 0.17):
                    kids.append(c0(f"pl{n}_{q}", [xc + q, y, sg * 0.095], [0.008, h + 0.02, 0.016], W2, mode="sub", round=0))
                for ax in (-1, 1):
                    for ay in (-1, 1):
                        kids.append(ball(f"nl{n}_{ax}{ay}", [xc + ax * 0.31, y + ay * (h / 2 - 0.04), sg * 0.097], 0.03, IRON))
                w.append(group(f"board{n}_{sg}", kids))
            n += 1
    # roof of grooved tiles: two decks meeting at the ridge
    pitch, ry, length = 25, 2.72, 0.717
    c, sn = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    for z in (-1, 1):
        k = "f" if z > 0 else "b"

        def at(d, up):
            return [0, round(ry - d * sn + up * c, 4), round(z * (d * c + up * sn), 4)]
        t.append(c0("deck" + k, at(length / 2, 0), [2.5, 0.04, length], TL2, rotate=[z * pitch, 0, 0], round=0))
        for i in range(5):
            step = length / 5
            kids = [c0(f"sh{k}{i}", [0, 0, 0], [2.52, 0.04, round(step + 0.04, 4)], TL2 if i % 2 else TL, round=0.05)]
            x, j = -1.2 + (0.2 if i % 2 else 0.1), 0
            while x < 1.2:
                kids.append(c0(f"g{k}{i}_{j}", [round(x, 3), 0, 0.03], [0.018, 0.1, round(step, 4)], TL, mode="sub", round=0))
                x, j = x + 0.2, j + 1
            t.append(group(f"course{k}{i}", kids, at=at((i + 0.5) * step + 0.01, 0.04), rotate=[z * (pitch - 4), 0, 0]))
        for x in (-1, 1):
            p = at(length / 2, -0.03)
            w.append(c0(f"barge{k}{x}", [x * 1.24, p[1], p[2]], [0.07, 0.11, length], W1, rotate=[z * pitch, 0, 0], round=0.01))
    t.append(c0("cap", [0, ry + 0.06, 0], [2.54, 0.1, 0.1], "#4b535c", rotate=[45, 0, 0], round=0.01))
    return {"layers": [layer("Stone", s, 0.9), layer("Wood", w, 0.75), layer("Tile", t, 0.7)]}


def tansu_chest():
    w, m = [], []
    w += [c0("base", [0, 0.03, 0], [1.04, 0.06, 0.41], W2, round=0.008),
          c0("low", [0, 0.28, 0], [1.1, 0.44, 0.45], W1, round=0.01),
          c0("core", [0, 0.51, 0], [1.0, 0.06, 0.38], W2, round=0),
          c0("up", [0, 0.75, 0], [1.08, 0.46, 0.43], W1, round=0.01),
          c0("lid", [0, 0.995, 0], [1.1, 0.03, 0.45], W3, round=0.008),
          c0("lidp", [0, 1.0, 0], [0.9, 0.012, 0.3], W3, mode="sub", round=0)]

    def frame(n, cx, cy, wd, ht, zf, d=0.008):
        return [c0(n + "t", [cx, cy + ht / 2, zf], [wd, d, 0.02], W2, mode="sub", round=0),
                c0(n + "b", [cx, cy - ht / 2, zf], [wd, d, 0.02], W2, mode="sub", round=0),
                c0(n + "l", [cx - wd / 2, cy, zf], [d, ht, 0.02], W2, mode="sub", round=0),
                c0(n + "r", [cx + wd / 2, cy, zf], [d, ht, 0.02], W2, mode="sub", round=0)]
    for zs in (1, -1):  # front and back faces
        for i, cy in enumerate((0.17, 0.39)):
            w += frame(f"dl{zs}{i}", 0, cy, 0.98, 0.19, zs * 0.225)
        w += frame(f"door{zs}", -0.29, 0.75, 0.4, 0.42, zs * 0.215)
        w += frame(f"doorp{zs}", -0.29, 0.75, 0.28, 0.3, zs * 0.215, 0.006)
        for i, cy in enumerate((0.6, 0.75, 0.9)):
            w += frame(f"du{zs}{i}", 0.27, cy, 0.48, 0.135, zs * 0.215)
    for xs in (-1, 1):  # side panels, both halves
        w += [c0(f"sp{xs}{i}", [xs * 0.55, cy, 0], [0.02, 0.008, 0.3], W2, mode="sub", round=0) for i, cy in ((0, 0.12), (1, 0.44))]
        w += [c0(f"sq{xs}{i}", [xs * 0.55, 0.28, z], [0.02, 0.3, 0.008], W2, mode="sub", round=0) for i, z in ((0, -0.15), (1, 0.15))]
        w += [c0(f"su{xs}{i}", [xs * 0.54, cy, 0], [0.02, 0.008, 0.3], W2, mode="sub", round=0) for i, cy in ((0, 0.6), (1, 0.9))]
        w += [c0(f"sv{xs}{i}", [xs * 0.54, 0.75, z], [0.02, 0.3, 0.008], W2, mode="sub", round=0) for i, z in ((0, -0.15), (1, 0.15))]

    def plate(n, at, size, holes):
        kids = [c0(n, at, size, IRON, round=0.003)]
        for i, (dx, dy, dz) in enumerate(holes):
            kids.append(c0(f"{n}h{i}", [at[0] + dx, at[1] + dy, at[2] + dz], [0.02, 0.02, 0.02] if size[2] < 0.05 else [0.03, 0.02, 0.02], IRON, mode="sub", round=0))
        return group(n + "g", kids)
    for half, (yb, yt, hx, hz) in {"l": (0.1, 0.46, 0.55, 0.225), "u": (0.56, 0.94, 0.54, 0.215)}.items():
        for yi, y in enumerate((yb, yt)):
            n = f"cp{half}{yi}"
            m.append(plate(n + "f", [hx - 0.06, y, hz + 0.003], [0.12, 0.12, 0.012], [(-0.02, -0.02, 0), (0.02, -0.02, 0), (0.0, 0.025, 0)]) | {"mirror": "xz"})
            m.append(plate(n + "s", [hx + 0.003, y, hz - 0.06], [0.012, 0.12, 0.12], [(0, -0.02, -0.02), (0, -0.02, 0.02), (0, 0.025, 0)]) | {"mirror": "xz"})
            m.append(ball(n + "r", [hx - 0.1, y + (0.04 if yi == 0 else -0.04), hz + 0.011], 0.02, IRON2, mirror="xz"))
        m.append(plate(f"ld{half}", [hx + 0.003, 0.28 if half == "l" else 0.75, 0], [0.012, 0.09, 0.09], []) | {"mirror": "x"})
        m.append(group(f"ring{half}", [rod(f"ro{half}", [hx + 0.003, 0.27 if half == "l" else 0.74, 0], [hx + 0.03, 0.27 if half == "l" else 0.74, 0], 0.036, IRON2, round=0),
                                       rod(f"ri{half}", [hx - 0.01, 0.27 if half == "l" else 0.74, 0], [hx + 0.05, 0.27 if half == "l" else 0.74, 0], 0.024, IRON2, mode="sub", round=0)], mirror="x"))
    for zs in (1,):
        for cx, cy, zf in [(0.0, 0.17, 0.225), (0.0, 0.39, 0.225)] + [(0.27, y, 0.215) for y in (0.6, 0.75, 0.9)]:
            n = f"hd{cx}{cy}"
            m.append(c0(n + "p", [cx, cy + 0.02, zf + 0.004], [0.06, 0.04, 0.012], IRON, round=0.003))
            m.append(group(n + "r", [rod(n + "o", [cx, cy - 0.006, zf + 0.008], [cx, cy - 0.006, zf + 0.026], 0.03, IRON2, round=0),
                                     rod(n + "i", [cx, cy - 0.006, zf + 0.0], [cx, cy - 0.006, zf + 0.04], 0.019, IRON2, mode="sub", round=0)]))
        m.append(plate("lock", [-0.12, 0.75, 0.215 + 0.004], [0.07, 0.14, 0.012], [(0, 0.02, 0.0)]))
        for i, y in enumerate((0.64, 0.86)):  # door straps
            m.append(c0(f"strap{i}", [-0.4, y, 0.215 + 0.004], [0.2, 0.03, 0.012], IRON, round=0.003))
            m.append(ball(f"sr{i}", [-0.48, y, 0.226], 0.02, IRON2))
    return {"layers": [layer("Wood", w, 0.75), {"name": "Metal", "roughness": 0.5, "metallic": 1, "shapes": m}]}


DIRS = {"well_igeta": "architecture/village/well_igeta", "kosatsu_board": "architecture/village/kosatsu_board", "tansu_chest": "props/furniture/tansu_chest"}

if __name__ == "__main__":
    n = sys.argv[1]
    json.dump(globals()[n](), open(ROOT / "japanese" / DIRS[n] / "candidates" / "c01.json", "w"), indent=1)
