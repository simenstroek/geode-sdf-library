"""Art deco walls: fluted pilaster, ziggurat parapet, sunburst relief.
    python tools/designs/wall_fluted_pilaster.py -> writes the next candidates/cNN.json for each"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, layer
from render import ROOT
BASE = ROOT / "art_deco/architecture/walls"
CREAM, BLACK, BRASS, JADE, RED = "#efe2c0", "#17171b", "#d6a936", "#2f8f6a", "#a3191f"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.004)
    return _cube(n, at, size, col, **k)


def sub(n, at, size, **k):
    return c(n, at, size, "#222222", mode="sub", round=0, **k)


def module(W, H, layers):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H + 1, 8], "#888888", mode="intersect", round=0)]
        base = shapes[0]["color"]
        for s in shapes:
            s["blend"] = 0
            if s.get("mode") == "sub":
                s["color"] = base
        d = layer(name, shapes, rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def inset(S, M, tag, s, x, y, w, h, zf, depth, fill, extra=0.01):
    """Recess in layer S, filled by an inlay in layer M standing `extra` proud of face zf."""
    S.append(sub(f"r{tag}", [x, y, s * zf], [w, h, 2 * depth]))
    M.append(c(f"f{tag}", [x, y, s * (zf + (extra - depth - 0.01) / 2)], [w - 0.002, h - 0.002, depth + extra + 0.01], fill, round=0.003))


def pilaster():
    W, H = 3.0, 4.0
    S, M, B = [], [], []
    S += [c("body", [0, 2.05, 0], [W, 3.1, 0.5], CREAM, round=0),
          c("cor1", [0, 3.675, 0], [W, 0.15, 0.62], CREAM), c("cor2", [0, 3.825, 0], [W, 0.15, 0.72], CREAM),
          c("cor3", [0, 3.95, 0], [W, 0.1, 0.8], CREAM)]
    M.append(c("plinth", [0, 0.25, 0], [W, 0.5, 0.7], BLACK))
    M.append(c("plinthcap", [0, 0.53, 0], [W, 0.06, 0.62], BLACK))
    for s in (1, -1):
        for i, x in enumerate((-1.05, 0, 1.05)):
            S += [c(f"pil{s}{i}", [x, 1.975, s * 0.175], [0.6, 2.95, 0.35], CREAM, round=0.004),
                  c(f"pb{s}{i}", [x, 0.64, s * 0.29], [0.72, 0.16, 0.18], CREAM),
                  c(f"pc1{s}{i}", [x, 3.5, s * 0.3], [0.72, 0.1, 0.2], CREAM), c(f"pc2{s}{i}", [x, 3.58, s * 0.3], [0.8, 0.06, 0.24], CREAM)]
            for k in (-2, -1, 0, 1, 2):
                S.append(sub(f"fl{s}{i}{k}", [x + 0.1 * k, 2.0, s * 0.35], [0.06, 2.4, 0.08]))
            for yy, nm in ((0.77, "a"), (3.38, "b")):
                B.append(c(f"br{nm}{s}{i}", [x, yy, s * 0.275], [0.62, 0.06, 0.2], BRASS, round=0.003))
        for sx in (-1, 1):
            inset(S, M, f"p{s}{sx}", s, sx * 0.525, 2.1, 0.37, 2.4, 0.25, 0.05, BLACK, 0.01)
            B.append(c(f"dia{s}{sx}", [sx * 0.525, 2.1, s * 0.265], [0.2, 0.2, 0.03], BRASS, rotate=[0, 0, 45], round=0.003))
            B.append(c(f"dsm{s}{sx}", [sx * 0.525, 3.12, s * 0.265], [0.2, 0.05, 0.03], BRASS, round=0.003))
        S.append(c(f"ledge{s}", [0, 3.62, s * 0.0], [W, 0.04, 0.5], CREAM, round=0))
        B.append(c(f"cband{s}", [0, 3.755, s * 0.33], [W, 0.04, 0.03], BRASS, round=0.002))
        B.append(c(f"cband2{s}", [0, 3.995, s * 0.405], [W, 0.02, 0.03], BRASS, round=0.002))
    return module(W, H, [("Stone", 0.8, 0, S), ("Marble", 0.2, 0, M), ("Metal", 0.3, 1, B)])


def ziggurat():
    W, H = 3.0, 2.06
    S, M, B = [], [], []
    M.append(c("base", [0, 0.15, 0], [W, 0.3, 0.68], BLACK))
    tiers = ((1.5, 0.3, 1.0, 0.6), (1.0, 1.0, 1.5, 0.54), (0.5, 1.5, 2.0, 0.46))
    for i, (hw, y0, y1, d) in enumerate(tiers):
        S.append(c(f"t{i}", [0, (y0 + y1) / 2, 0], [2 * hw, y1 - y0, d], CREAM, round=0.003))
        B.append(c(f"cop{i}", [0, y1 + 0.03, 0], [2 * hw, 0.06, d + 0.06], BRASS, round=0.004))
        B.append(c(f"lip{i}", [0, y1 - 0.02, 0], [2 * hw, 0.04, d + 0.03], BRASS, round=0.003)) if False else None
    S.append(c("capstep", [0, 1.03, 0], [W, 0.06, 0.6], CREAM, round=0))
    for s in (1, -1):
        for sx in (-1, 1):
            inset(S, M, f"a{s}{sx}", s, sx * 1.25, 0.65, 0.3, 0.45, 0.3, 0.05, BLACK)
            B.append(c(f"ac{s}{sx}", [sx * 1.25, 0.65, s * 0.325], [0.14, 0.14, 0.03], BRASS, rotate=[0, 0, 45], round=0.003))
            inset(S, M, f"b{s}{sx}", s, sx * 0.75, 1.28, 0.3, 0.3, 0.27, 0.05, BLACK)
            B.append(c(f"bc{s}{sx}", [sx * 0.75, 1.28, s * 0.295], [0.1, 0.1, 0.03], BRASS, rotate=[0, 0, 45], round=0.003))
        inset(S, M, f"m{s}", s, 0, 1.28, 0.3, 0.3, 0.27, 0.05, BLACK)
        B.append(c(f"mc{s}", [0, 1.28, s * 0.295], [0.1, 0.1, 0.03], BRASS, rotate=[0, 0, 45], round=0.003))
        inset(S, M, f"c{s}", s, 0, 1.75, 0.42, 0.42, 0.23, 0.05, BLACK)
        B.append(c(f"cd{s}", [0, 1.75, s * 0.25], [0.26, 0.26, 0.03], BRASS, rotate=[0, 0, 45], round=0.003))
        B.append(c(f"cj{s}", [0, 1.75, s * 0.27], [0.1, 0.1, 0.03], "#2f8f6a", rotate=[0, 0, 45], round=0.003))
        B.append(c(f"bandc{s}", [0, 0.31, s * 0.0], [W, 0.02, 0.6 + 0.0], BRASS, round=0)) if False else None
        S.append(c(f"hl{s}", [0, 0.31, s * 0.31], [W, 0.02, 0.02], CREAM, round=0))
    B = [b for b in B if b]
    return module(W, H, [("Stone", 0.8, 0, S), ("Marble", 0.2, 0, M), ("Metal", 0.3, 1, B)])


def sunburst():
    W, H = 3.0, 3.5
    cx, cy = 0.0, 1.95
    Mb, B, S = [], [], []
    Mb.append(c("body", [0, 1.8, 0], [W, 3.0, 0.4], BLACK, round=0))
    S += [c("plinth", [0, 0.15, 0], [W, 0.3, 0.52], CREAM), c("plsh", [0, 0.31, 0], [W, 0.04, 0.46], CREAM),
          c("cor1", [0, 3.34, 0], [W, 0.12, 0.46], CREAM), c("cor2", [0, 3.4, 0], [W, 0.2, 0.54], CREAM), c("cor3", [0, 3.47, 0], [W, 0.06, 0.58], CREAM)]
    for s in (1, -1):
        B.append(c(f"dline{s}", [0, 1.23, s * 0.19], [W, 0.06, 0.05], BRASS, round=0.003))
        B.append(c(f"tline{s}", [0, 3.28, s * 0.21], [W, 0.04, 0.05], BRASS, round=0.003))
        for x in (-0.95, 0, 0.95):
            inset(Mb, S, f"d{s}{int(x*10)}", s, x, 0.75, 0.7, 0.6, 0.2, 0.04, JADE, 0.01)
            S.append(c(f"dcore{s}{int(x*10)}", [x, 0.75, s * 0.215], [0.34, 0.26, 0.03], RED, round=0.003))
        for k in range(9):
            a = 10 + 20 * k
            r, ln = 0.9, 0.8
            B.append(c(f"ray{s}{k}", [round(cx + r * math.cos(math.radians(a)), 4), round(cy + r * math.sin(math.radians(a)), 4), s * 0.225], [ln, 0.1, 0.07], BRASS, rotate=[0, 0, a], round=0.004))
        for k in range(8):
            a = 20 + 20 * k
            r, ln = 0.84, 0.4
            S.append(c(f"sray{s}{k}", [round(cx + r * math.cos(math.radians(a)), 4), round(cy + r * math.sin(math.radians(a)), 4), s * 0.222], [ln, 0.07, 0.064], CREAM, rotate=[0, 0, a], round=0.004))
        B.append({"name": f"sun{s}", "brush": "cylinder", "from": [cx, cy, s * 0.19], "to": [cx, cy, s * 0.26], "radius": 0.42, "color": BRASS, "round": 0.0})
        S.append({"name": f"eye{s}", "brush": "cylinder", "from": [cx, cy, s * 0.19], "to": [cx, cy, s * 0.285], "radius": 0.25, "color": JADE, "round": 0.0})
    return module(W, H, [("Marble", 0.2, 0, Mb), ("Metal", 0.3, 1, B), ("Stone", 0.8, 0, S)])


if __name__ == "__main__":
    for name, fn in (("wall_fluted_pilaster", pilaster), ("wall_ziggurat_parapet", ziggurat), ("wall_sunburst_relief", sunburst)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
