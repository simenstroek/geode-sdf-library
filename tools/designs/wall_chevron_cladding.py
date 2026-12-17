"""Art deco walls: chevron cladding, frieze panel, black marble lobby.
    python tools/designs/wall_chevron_cladding.py -> writes the next candidates/cNN.json for each"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, layer, rod
from render import ROOT
BASE = ROOT / "art_deco/architecture/walls"
CREAM, BLACK, BRASS, JADE, RED, CHROME = "#efe2c0", "#17171b", "#d6a936", "#2f8f6a", "#a3191f", "#cfd6dc"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.004)
    return _cube(n, at, size, col, **k)


def sub(n, at, size, col="#222222", **k):
    return c(n, at, size, col, mode="sub", round=0, **k)


def grp(n, kids, col):
    for k in kids:
        k["blend"] = 0
        if k.get("mode") in ("sub", "intersect"):
            k["color"] = col
    return {"name": n, "at": [0, 0, 0], "children": kids, "blend": 0}


def module(W, H, layers):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H + 1, 8], "#888888", mode="intersect", round=0)]
        base = next(s["color"] for s in shapes if "color" in s and s.get("mode") not in ("sub", "intersect"))
        for s in shapes:
            s["blend"] = 0
            if s.get("mode") in ("sub", "intersect"):
                s["color"] = base
        d = layer(name, shapes, rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def chevron():
    W, H, T = 3.0, 3.5, 0.18
    ta = math.tan(math.radians(30))
    S = [c("body", [0, H / 2, 0], [W, H, 2 * T], CREAM, round=0),
         c("plinth", [0, 0.15, 0], [W, 0.3, 0.56], CREAM), c("plinth2", [0, 0.36, 0], [W, 0.12, 0.46], CREAM),
         c("cor1", [0, 3.17, 0], [W, 0.12, 0.44], CREAM), c("cor2", [0, 3.29, 0], [W, 0.12, 0.54], CREAM),
         c("cor3", [0, 3.43, 0], [W, 0.14, 0.64], CREAM)]
    A, B = [], []
    # chevron bands: through-bars (both faces alike), right half and left half clipped at the apex
    for side, ang in ((1, -30), (-1, 30)):
        bars, jb = [], []
        for r in range(5):
            yc = 0.78 + 0.5 * r
            bars.append(c(f"b{r}", [side * 0.8, round(yc - side * 0 - ta * 0.8, 4), 0], [2.0, 0.2, 0.6], CREAM, rotate=[0, 0, ang], round=0.004))
        for r in range(6):
            yc = 0.53 + 0.5 * r
            jb.append(c(f"j{r}", [side * 0.8, round(yc - ta * 0.8, 4), 0], [2.0, 0.19, 0.4], JADE, rotate=[0, 0, ang], round=0.003))
        for kids, col, lst in ((bars, CREAM, S), (jb, JADE, A)):
            kids.append(c("hx", [side * 0.8, 1.75, 0], [1.6, 2.4, 2], "#888", mode="intersect", round=0))
            kids.append(c("hy", [0, 1.75, 0], [4, 2.5, 2], "#888", mode="intersect", round=0))
            lst.append(grp(f"chev{side}", kids, col))
    for yy, n in ((0.43, "lo"), (3.1, "hi")):
        B.append(c(f"band{n}", [0, yy, 0], [W, 0.07, 0.66], BRASS, round=0.003))
    B.append(c("capline", [0, 3.37, 0], [W, 0.03, 0.57], BRASS, round=0.002))
    for s in (1, -1):
        for x in (-1.0, 0, 1.0):
            A.append(c(f"stud{s}{int(x)}", [x, 3.225, s * 0.275], [0.12, 0.06, 0.03], RED, rotate=[0, 0, 45], round=0.003))
            A.append(c(f"pl{s}{int(x)}", [x, 0.2, s * 0.285], [0.3, 0.1, 0.02], JADE, round=0.003))
            S.append(sub(f"gr{s}{int(x)}", [x, 0.2, s * 0.285], [0.3, 0.1, 0.02], CREAM))
    return module(W, H, [("Stone", 0.8, 0, S), ("Accent", 0.4, 0, A), ("Metal", 0.3, 1, B)])


def frieze():
    W, H, T = 3.0, 1.5, 0.1
    S = [c("body", [0, H / 2, 0], [W, H, 2 * T], CREAM, round=0),
         c("top1", [0, 1.41, 0], [W, 0.18, 0.4], CREAM), c("top2", [0, 1.29, 0], [W, 0.06, 0.3], CREAM),
         c("bot1", [0, 0.09, 0], [W, 0.18, 0.4], CREAM), c("bot2", [0, 0.21, 0], [W, 0.06, 0.3], CREAM)]
    B = [c("tline", [0, 1.325, 0], [W, 0.04, 0.34], BRASS, round=0.002), c("bline", [0, 0.175, 0], [W, 0.04, 0.34], BRASS, round=0.002)]
    # waves: brass scallops, ring clipped to its upper half, 6 across
    for i, x in enumerate((-1.25, -0.75, -0.25, 0.25, 0.75, 1.25)):
        kids = [rod("o", [x, 0.3, -0.2], [x, 0.3, 0.2], 0.26, BRASS, round=0), rod("i", [x, 0.3, -0.3], [x, 0.3, 0.3], 0.14, BRASS, mode="sub", round=0),
                c("h", [x, 0.6, 0], [1, 0.6, 1], "#888", mode="intersect", round=0)]
        B.append(grp(f"wave{i}", kids, BRASS))
    # zigzag bars in cream stone, right (mirrored left), clipped to a band
    for side in (1, -1):
        kids = []
        for k in range(4):
            up = k % 2 == 0
            x = side * (0.8 + 0.2 * k)
            ang = 54 if up else -54
            kids.append(c(f"z{k}", [x, 0.8, 0], [0.5, 0.18, 0.4], BRASS, rotate=[0, 0, ang * side], round=0.004))
        kids.append(c("zc", [side * 1.1, 0.8, 0], [0.8, 0.46, 1], "#888", mode="intersect", round=0))
        B.append(grp(f"zig{side}", kids, BRASS))
    # rising sun: brass half disc, stone-capped rays
    kids = [rod("d", [0, 0.58, -0.2], [0, 0.58, 0.2], 0.3, BRASS, round=0), c("h", [0, 0.88, 0], [1, 0.6, 1], "#888", mode="intersect", round=0)]
    B.append(grp("sun", kids, BRASS))
    for k, a in enumerate((15, 40, 65, 90, 115, 140, 165)):
        r = 0.5
        x, y = r * math.cos(math.radians(a)), 0.58 + r * math.sin(math.radians(a))
        B.append(c(f"ray{k}", [round(x, 4), round(y, 4), 0], [0.42, 0.15, 0.4], BRASS, rotate=[0, 0, a], round=0.004))
    for s in (1, -1):
        S.append(c(f"sh{s}", [0, 0.58, s * 0.205], [0.3, 0.04, 0.02], CREAM, round=0.002)) if False else None
    S = [x for x in S if x]
    return module(W, H, [("Stone", 0.8, 0, S), ("Metal", 0.3, 1, B)])


def lobby():
    W, H = 4.0, 4.0
    M = [c("body", [0, 1.95, 0], [W, 3.9, 0.4], BLACK, round=0), c("skirt", [0, 0.15, 0], [W, 0.3, 0.52], BLACK)]
    S = [c("cor1", [0, 3.62, 0], [W, 0.24, 0.5], CREAM), c("cor2", [0, 3.79, 0], [W, 0.12, 0.62], CREAM),
         c("cor3", [0, 3.91, 0], [W, 0.12, 0.74], CREAM), c("cor4", [0, 3.98, 0], [W, 0.04, 0.8], CREAM)]
    B = [c("cap", [0, 0.32, 0], [W, 0.04, 0.56], CHROME, round=0.002)]
    for x in (-2, -1, 0, 1, 2):
        B.append(c(f"vb{x}", [x, 1.9, 0], [0.16, 3.1, 0.52], BRASS, round=0.004))
    for yy, n in ((0.42, "a"), (3.4, "b")):
        B.append(c(f"hb{n}", [0, yy, 0], [W, 0.12, 0.5], BRASS, round=0.004))
    B.append(c("cline", [0, 3.78, 0], [W, 0.03, 0.66], BRASS, round=0.002))
    for s in (1, -1):
        for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
            M.append(c(f"pn{s}{i}", [x, 1.9, s * 0.2], [0.7, 2.8, 0.2], "#1f6b53", mode="sub", round=0))
            S.append(c(f"lz{s}{i}", [x, 1.9, s * 0.115], [0.34, 0.9, 0.05], CREAM, rotate=[0, 0, 0], round=0.004))
            S.append(c(f"lzs{s}{i}", [x, 1.9, s * 0.15], [0.2, 0.55, 0.05], CREAM, round=0.004))
            B.append(c(f"ld{s}{i}", [x, 1.9, s * 0.185], [0.12, 0.12, 0.04], BRASS, rotate=[0, 0, 45], round=0.003))
            for yy, n in ((2.95, "u"), (0.85, "d")):
                S.append(c(f"st{s}{i}{n}", [x, yy, s * 0.115], [0.22, 0.22, 0.04], CREAM, rotate=[0, 0, 45], round=0.004))
    return module(W, H, [("Marble", 0.15, 0, M), ("Metal", 0.3, 1, B), ("Stone", 0.8, 0, S)])


if __name__ == "__main__":
    for name, fn in (("wall_chevron_cladding", chevron), ("wall_frieze_panel", frieze), ("wall_marble_lobby", lobby)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
