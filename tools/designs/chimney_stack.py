"""Medieval roofs: tiled gable section, dormer, chimney stack.
    python tools/designs/chimney_stack.py roof_gable|dormer|chimney_stack   -> writes candidates/c01.json (gable also c02)
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ST, ST2, ST3, DK, ROOT_M, group
from hand_batch4 import cube, rod, layer

WOOD, WOOD2, WOOD3 = "#8a6440", "#a07850", "#73512f"
TILE, TILES, UNDER = "#b0583a", ["#b0583a", "#bc6642", "#a65238", "#b86040"], "#8a4a36"
GLASS = "#8fb4c4"
P = 50
C, S, TAN = math.cos(math.radians(P)), math.sin(math.radians(P)), math.tan(math.radians(P))


def r4(v):
    return [round(x, 4) for x in v]


def box(n, at, size, c, **k):
    return cube(n, r4(at), r4(size), c, round=k.pop("round", 0), **k)


def cut(n, at, size, c, **k):
    return box(n, at, size, c, mode="sub", **k)


def tiles(n, L, a, b, w, e):
    """Lapped tile courses on a slope frame: x along the run a..b, z down the slope 0..L, y out of the deck (top at 0).
    Tile joints sit on a grid from `a`, staggered by half a tile, so runs of a whole number of tiles repeat."""
    out = [box(n + "u", [(a + b) / 2, -0.01, L / 2], [b - a, 0.04, L], UNDER)]
    rows = round(L / e)
    e = L / rows
    for k in range(rows):
        x, i = a - (w / 2 if k % 2 else 0), 0
        while x < b - 0.02:
            x0, x1 = max(a, x + 0.008), min(b, x + w - 0.008)
            if x1 - x0 > 0.04:
                out.append(box(f"{n}t{k}_{i}", [(x0 + x1) / 2, 0.033, (k + 0.5) * e + 0.02], [x1 - x0, 0.045, e + 0.05],
                               TILES[(k * 3 + i % round((b - a) / w)) % 4], rotate=[-9, 0, 0], round=0.04))
            x, i = x + w, i + 1
    return out


def slope(n, H, kids):
    """The +Z slope: origin on the ridge line at height H."""
    return group(n, kids, at=[0, H, 0], rotate=[P, 0, 0])


def roof_gable(boards=True):
    H, L = 2.5, 3.11
    zl = lambda y: (H - y) / TAN  # z of the outer plane at height y
    both = lambda o: [o, {**o, "name": o["name"] + "m", "mirror": "z"}]
    tl = both(slope("front", H, tiles("f", L, -1.5, 1.5, 0.3, 0.26)))
    tl[1] = group("back", tiles("b", L, -1.5, 1.5, 0.3, 0.26), at=[0, H, 0], rotate=[-P, 180, 0])
    del tl[1]
    tl.append({**tl[0], "name": "back", "mirror": "z"})
    # ridge tiles with collars
    ridge = [rod("rdg", [-1.5, H + 0.0, 0], [1.5, H + 0.0, 0], 0.13, "#9c4a32")]
    for i in range(7):
        ridge.append(rod(f"col{i}", [-1.5 + 0.5 * i - 0.04, H, 0], [-1.5 + 0.5 * i + 0.04, H, 0], 0.16, TILE, round=0.05))
    tl += ridge
    tl.append(box("clip", [0, 2, 0], [3.0, 8, 8], TILE, mode="intersect"))

    deck = slope("deck", H, [box("d", [0, -0.07, L / 2], [3.0, 0.09, L], WOOD)]
                 + [box(f"raf{i}", [-1.2 + 0.6 * i, -0.15, L / 2], [0.1, 0.1, L - 0.06], WOOD3) for i in range(5)])
    wd = [deck, {**deck, "name": "deckb", "mirror": "z"},
          box("ridgebeam", [0, H - 0.31, 0], [3.0, 0.2, 0.14], WOOD2),
          box("plate", [0, 0.09, 1.78], [3.0, 0.18, 0.2], WOOD2, mirror="z")]
    for k, y in enumerate((1.05,)):
        wd.append(box(f"purlin{k}", [0, y, zl(y) - 0.3], [3.0, 0.16, 0.16], WOOD2, mirror="z"))
    if boards:
        # gable truss at both ends
        x = 1.36
        wd += [box("tie", [x, 0.09, 0], [0.12, 0.16, 3.7], WOOD2, mirror="x"),
               box("king", [x, (H - 0.3) / 2 + 0.05, 0], [0.11, H - 0.3, 0.16], WOOD2, mirror="x"),
               box("collar", [x, 1.05, 0], [0.1, 0.16, 2 * zl(1.05) - 0.3], WOOD2, mirror="x")]
        for side in (1, -1):
            wd.append(box(f"strut{side + 1}", [x, 0.6, side * 0.42], [0.09, 0.12, 1.15], WOOD, rotate=[-side * 50, 0, 0], mirror="x"))
        bb = slope("barge", H, [box("bb", [1.44, -0.03, (L + 0.04) / 2], [0.1, 0.26, L + 0.04], WOOD, mirror="x"),
                                cut("bbg", [1.5, -0.07, L / 2], [0.03, 0.03, L + 0.3], WOOD3, mirror="x")]
                   + [cut(f"bbs{i}", [1.44, -0.17, 0.3 + 0.3 * i], [0.14, 0.1, 0.1], WOOD3, rotate=[45, 0, 0], mirror="x") for i in range(10)])
        wd += [bb, {**bb, "name": "bargeb", "mirror": "z"},
               box("finial", [1.44, H + 0.08, 0], [0.11, 0.5, 0.12], WOOD2, mirror="x"),
               box("fincap", [1.43, H + 0.36, 0], [0.13, 0.09, 0.17], WOOD, mirror="x", round=0.3)]
    wd.append(box("floor", [0, 2, 0], [2.99, 4, 8], WOOD, mode="intersect"))
    return {"layers": [layer("Tile", tl, 0.75), layer("Wood", wd, 0.7)]}


def dormer():
    zf, hw, eave = 0.7, 0.66, 1.15
    top = eave + hw * TAN                 # wall apex
    H = top + 0.1 / C                     # outer deck ridge
    over = 0.82 / C                       # slope length to the eave overhang
    zmin = zf - H / TAN - 0.05
    zfront = zf + 0.16
    zc, run = (zfront + zmin) / 2, zfront - zmin

    def above(n, c):
        """Keep only what is above the main roof plane y = (zf - z) tan P."""
        m = [1.0, zf - 1.0 / TAN]
        return box(n, [0, m[0] + 4 * C, m[1] + 4 * S], [8, 8, 12], c, rotate=[P, 0, 0], mode="intersect")

    def roofed(n, side, kids):
        # local x = run (toward -Z for side +1), local z = down the slope
        return group(n, [group(n + "s", kids, rotate=[P, 0, 0])], at=[0, H, zc], rotate=[0, side * 90, 0])

    tl = [roofed("r" + str(i), s, tiles(f"r{i}", over, -run / 2, run / 2, run / 9, 0.18)) for i, s in enumerate((1, -1))]
    tl.append(rod("ridge", [0, H + 0.01, zmin], [0, H + 0.01, zfront], 0.085, "#9c4a32"))
    for i in range(5):
        z = zfront - 0.05 - 0.34 * i
        tl.append(rod(f"rc{i}", [0, H + 0.01, z], [0, H + 0.01, z - 0.07], 0.105, TILE))
    tl.append(above("clipT", TILE))

    zb = zmin
    body = [box("walls", [0, H / 2, (zf + zb) / 2], [2 * hw, H, zf - zb], WOOD)]
    for side in (1, -1):  # cut to the gable
        body.append(cut(f"gab{side + 1}", [side * 1.5 * C, H + 1.5 * S - 0.1, 0], [3, 3, 6], WOOD, rotate=[0, 0, -side * P]))
    # window recess
    wx, y0, y1 = 0.43, 0.34, 1.05
    body.append(cut("hole", [0, (y0 + y1) / 2, zf], [2 * wx, y1 - y0, 0.26], WOOD3))
    # cheek framing and grooves
    for k, y in enumerate((0.55, 0.75, 0.95)):
        body.append(cut(f"plank{k}", [hw, y, -0.2], [0.04, 0.022, 2.4], WOOD3, mirror="x"))
    tim = [box("post", [hw - 0.055, 0.65, zf - 0.01], [0.13, 1.2, 0.08], WOOD2, mirror="x"),
           box("cheekpost", [hw, 0.85, -0.1], [0.05, 0.9, 0.1], WOOD2, mirror="x"),
           box("cheekplate", [hw, eave - 0.04, (zf + zb) / 2], [0.06, 0.1, zf - zb], WOOD2, mirror="x"),
           box("tie", [0, eave, zf + 0.015], [1.4, 0.13, 0.1], WOOD2),
           box("king", [0, (eave + top) / 2 + 0.02, zf], [0.09, top - eave - 0.04, 0.07], WOOD2)]
    for side in (1, -1):
        tim.append(box(f"brace{side + 1}", [side * 0.22, eave + 0.24, zf], [0.07, 0.56, 0.055], WOOD3, rotate=[0, 0, side * 42]))
    # window frame, mullions, sill, hood
    tim += [box("jamb", [wx - 0.02, (y0 + y1) / 2, zf], [0.07, y1 - y0 + 0.04, 0.09], WOOD2, mirror="x"),
            box("head", [0, y1, zf], [2 * wx, 0.07, 0.09], WOOD2),
            box("mull", [0.14, (y0 + y1) / 2, zf - 0.04], [0.05, y1 - y0, 0.07], WOOD2, mirror="x"),
            box("transom", [0, 0.82, zf - 0.045], [2 * wx, 0.045, 0.06], WOOD2),
            box("sill", [0, y0 - 0.03, zf + 0.05], [1.04, 0.09, 0.17], WOOD2, round=0.15),
            box("sill2", [0, y0 - 0.095, zf + 0.025], [0.94, 0.05, 0.11], WOOD3),
            box("hood", [0, y1 + 0.07, zf + 0.03], [1.0, 0.05, 0.12], WOOD3, round=0.2)]
    bars = []
    for side, s in enumerate((1, -1)):
        barge = [box("bg", [s * (-run / 2 + 0.07), -0.04, over / 2], [0.09, 0.17, over], WOOD2),
                 cut("bgg", [s * (-run / 2 + 0.02), -0.06, over / 2], [0.03, 0.025, over + 0.3], WOOD3)]
        deck = [box("deck", [0, -0.065, over / 2 - 0.02], [run - 0.12, 0.075, over - 0.04], WOOD3)]
        bars.append(roofed(f"wr{side}", s, barge + deck))
    fin = [box("finial", [0, H + 0.1, zfront - 0.07], [0.08, 0.34, 0.08], WOOD2),
           box("fincap", [0, H + 0.29, zfront - 0.07], [0.11, 0.08, 0.11], WOOD3, round=0.35)]
    wd = [group("body", body), group("timber", tim)] + bars + fin + [above("clipW", WOOD)]
    # flashing boards along the cut: the underside is the main roof's slope, open below
    d = eave / S + 0.1  # length along the slope, from the front foot until the eaves cover it
    flash = [box("flash", [hw, d / 2 * S + 0.04 * C, zf - d / 2 * C + 0.04 * S], [0.1, 0.08, d], WOOD2, rotate=[P, 0, 0], mirror="x")]
    apron = box("apron", [0, 0.05, zf], [2 * hw + 0.1, 0.1, 0.14], WOOD2)
    wd.insert(wd.index(next(o for o in wd if o["name"] == "clipW")), group("flashing", flash + [apron]))
    glass = [box("pane", [0, (y0 + y1) / 2, zf - 0.09], [2 * wx + 0.04, y1 - y0 + 0.04, 0.035], GLASS)]
    def lift(o):  # the dormer's sides face away from the light: brighten so the detail reads
        if "color" in o:
            o = {**o, "color": "#" + "".join(f"{min(255, int(int(o['color'][i:i + 2], 16) * 1.22)):02x}" for i in (1, 3, 5))}
        return {**o, "children": [lift(c) for c in o["children"]]} if "children" in o else o

    wd, tl = [lift(o) for o in wd], [lift(o) for o in tl]
    return {"layers": [layer("Wood", wd, 0.7), layer("Tile", tl, 0.75), layer("Glass", glass, 0.15)]}


def chimney_stack():
    s = []

    def course(n, y0, y1, w, d, c=ST, r=0.02):
        s.append(box(n, [0, (y0 + y1) / 2, 0], [w, y1 - y0, d], c, round=r))

    def joints(n, y0, y1, w, d, rows):
        step = (y1 - y0) / rows
        for k in range(rows):
            y = y0 + (k + 0.5) * step
            if k:
                s.append(cut(f"{n}b{k}f", [0, y0 + k * step, d / 2], [w + 0.1, 0.022, 0.05], DK, mirror="z"))
                s.append(cut(f"{n}b{k}s", [w / 2, y0 + k * step, 0], [0.05, 0.022, d + 0.1], DK, mirror="x"))
            o = 0.13 if k % 2 else -0.08
            s.append(cut(f"{n}h{k}f", [o, y, d / 2], [0.022, step, 0.05], DK))
            s.append(cut(f"{n}h{k}b", [-o, y, -d / 2], [0.022, step, 0.05], DK))
            s.append(cut(f"{n}h{k}r", [w / 2, y, -o * 0.8], [0.05, step, 0.022], DK))
            s.append(cut(f"{n}h{k}l", [-w / 2, y, o * 0.8], [0.05, step, 0.022], DK))

    # base: plinth, die with sunk panels, weathered offset
    course("plinth", 0, 0.14, 1.0, 0.82, ST2)
    course("die", 0.13, 0.56, 0.9, 0.72)
    s.append(cut("pan", [0, 0.345, 0.36], [0.56, 0.25, 0.07], ST2, mirror="z"))
    s.append(cut("pans", [0.45, 0.345, 0], [0.07, 0.25, 0.4], ST2, mirror="x"))
    course("m1", 0.55, 0.62, 0.98, 0.8, ST3, 0.3)
    course("w1", 0.61, 0.68, 0.84, 0.66, ST2)
    course("w2", 0.67, 0.73, 0.76, 0.58, ST2)
    # shaft
    course("shaft", 0.72, 1.68, 0.68, 0.5, ST, 0)
    joints("sh", 0.72, 1.68, 0.68, 0.5, 4)
    # string and corbelled cap
    course("neck", 1.67, 1.73, 0.76, 0.58, ST3, 0.25)
    course("fr", 1.72, 1.84, 0.68, 0.5, ST)
    course("c1", 1.83, 1.91, 0.78, 0.6, ST2)
    course("c2", 1.90, 1.99, 0.9, 0.72, ST2)
    course("c3", 1.98, 2.09, 1.02, 0.84, ST3)
    for i, x in enumerate((-0.24, -0.08, 0.08, 0.24)):
        s.append(box(f"dent{i}", [x, 1.795, 0.27], [0.08, 0.09, 0.08], ST3, mirror="z"))
    for i, z in enumerate((-0.14, 0.02, 0.18)):
        s.append(box(f"dents{i}", [0.36, 1.795, z - 0.02], [0.08, 0.09, 0.08], ST3, mirror="x"))
    s.append(cut("drip", [0, 2.035, 0.42], [1.2, 0.022, 0.04], DK, mirror="z"))
    s.append(cut("drips", [0.51, 2.035, 0], [0.04, 0.022, 1.0], DK, mirror="x"))
    course("top", 2.08, 2.14, 0.86, 0.68, ST2)
    s.append(box("flaunch", [0.21, 2.16, 0], [0.32, 0.08, 0.36], ST, mirror="x", round=0.3))
    s.append(rod("flue", [0.21, 1.9, 0], [0.21, 2.4, 0], 0.085, "#4a423a", mode="sub", mirror="x"))
    pots = []
    for i, x in enumerate((-0.21, 0.21)):
        pots.append({"name": f"pot{i}", "brush": "lathe", "at": [x, 2.34, 0], "color": TILE,
                     "profile": [[0.0, -0.17], [0.15, -0.165], [0.155, -0.1], [0.12, -0.06], [0.105, 0.07], [0.115, 0.11], [0.15, 0.125], [0.145, 0.17], [0.0, 0.175]]})
        pots.append(rod(f"band{i}", [x, 2.34, 0], [x, 2.38, 0], 0.13, "#9c4a32"))
        pots.append(rod(f"bore{i}", [x, 2.2, 0], [x, 2.7, 0], 0.085, "#5a3428", mode="sub"))
    return {"layers": [layer("Stone", s, 0.9), layer("Terracotta", pots, 0.7)]}


if __name__ == "__main__":
    t = sys.argv[1]
    d = ROOT_M / "architecture/roofs" / t / "candidates"
    json.dump(globals()[t](), open(d / "c01.json", "w"), indent=1)
    if t == "roof_gable":  # mid-run piece: no truss or bargeboards
        json.dump(roof_gable(False), open(d / "c02.json", "w"), indent=1)
    print(d)
