"""Space opera walls: citadel panel, ribbed bulkhead, council arcade.
    python tools/designs/wall_citadel_panel.py -> writes the next candidates/cNN.json for each"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod, layer
from render import ROOT
BASE = ROOT / "space_opera/architecture/walls"
PEARL, CHROME, BRASS, BLUE, RED, CYAN, AMBER = "#efe9da", "#b9c2cc", "#c9a24a", "#1e3a7a", "#8a1a2a", "#a8ecff", "#ffc060"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.004)
    return _cube(n, at, size, col, **k)


def sub(n, at, size, **k):
    return c(n, at, size, "#222222", mode="sub", round=0, **k)


def group(n, kids, **k):
    return {"name": n, "at": [0, 0, 0], **k, "children": kids}


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(W, H, layers):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H + 1, 8], "#888888", mode="intersect", round=0)]
        base = shapes[0]["color"]
        for s in shapes:
            if s.get("mode") == "sub":
                s["color"] = base  # a cut paints its colour on the faces it carves
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def pointed_void(n, x, base, spring, w, z0, z1, col, mode="sub"):
    lancet = group(n + "a", [rod(n + "l", [x - w, spring, z0], [x - w, spring, z1], 2 * w, col),
                             rod(n + "r", [x + w, spring, z0], [x + w, spring, z1], 2 * w, col, mode="intersect"),
                             c(n + "h", [x, spring + w, (z0 + z1) / 2], [2 * w, 2 * w, abs(z1 - z0) + 0.2], col, mode="intersect", round=0)])
    jamb = c(n + "j", [x, (base + spring) / 2 + 0.005, (z0 + z1) / 2], [2 * w, spring - base + 0.01, abs(z1 - z0)], col, round=0)
    return group(n, [jamb, lancet], mode=mode)


def inlay(tag, s, x, y, w, h, zface, depth, col, P, A):
    """Groove in the pearl face (sub) plus a fill in layer list A, 5 mm proud."""
    P.append(sub(f"g{tag}", [x, y, s * zface], [w, h, 2 * depth]))
    A.append(c(f"i{tag}", [x, y, s * (zface - depth / 2 + 0.0025)], [w - 0.01 if w < 0.2 else w, h - 0.01, depth + 0.005], col, round=0.002))


# ---------------------------------------------------------------- citadel panel
def citadel():
    W, H = 3.0, 3.5
    P, Pc, C, Cs, B, A, G = [], [], [], [], [], [], []
    P += [c("body", [0, 1.75, 0], [W, H, 0.3], PEARL, round=0), c("plinth", [0, 0.175, 0], [W, 0.35, 0.4], PEARL),
          c("cornice", [0, 3.31, 0], [W, 0.26, 0.44], PEARL)]
    C += [c("capline", [0, 3.47, 0], [W, 0.06, 0.48], CHROME), c("plline", [0, 0.36, 0], [W, 0.04, 0.44], CHROME)]
    for sx in (-1, 1):
        P.append(c(f"pil{sx}", [sx * 1.4, 1.765, 0], [0.2, 2.83, 0.4], PEARL))
        C += [c(f"pbase{sx}", [sx * 1.4, 0.4, 0], [0.2, 0.1, 0.46], CHROME), c(f"pcap{sx}", [sx * 1.4, 3.13, 0], [0.2, 0.1, 0.46], CHROME)]
        B.append(c(f"pcol{sx}", [sx * 1.4, 2.0, 0], [0.2, 0.04, 0.45], BRASS))
    for s in (1, -1):
        for sx in (-1, 1):
            for fx in (1.4, 1.5):
                Pc.append(sub(f"fl{s}{sx}{fx}", [sx * fx, 1.7, s * 0.2], [0.04, 2.5, 0.06]))
        panels = [(0, 2.0)] if s == 1 else [(-0.55, 0.8), (0.55, 0.8)]
        for i, (xc, w) in enumerate(panels):
            t = f"{s}{i}"
            Pc.append(sub(f"rec{t}", [xc, 1.775, s * 0.15], [w, 2.35, 0.12]))
            for e in (-1, 1):
                C.append(c(f"fs{t}{e}", [xc + e * (w / 2 + 0.045), 1.775, s * 0.16], [0.07, 2.47, 0.04], CHROME))
            C += [c(f"ft{t}", [xc, 2.975, s * 0.16], [w + 0.16, 0.07, 0.04], CHROME), c(f"fb{t}", [xc, 0.575, s * 0.16], [w + 0.16, 0.07, 0.04], CHROME)]
            gx = [-0.65, 0.65] if s == 1 else [-0.3, 0.3]
            for e, x in enumerate(gx):
                Pc.append(sub(f"ch{t}{e}", [xc + x if s == -1 else x, 1.775, s * 0.09], [0.07, 1.65, 0.08]))
                G.append(c(f"gl{t}{e}", [xc + x if s == -1 else x, 1.775, s * 0.075], [0.04, 1.6, 0.06], CYAN, round=0.002))
            if s == 1:
                C.append(group("ring", [rod("ro", [0, 1.775, s * 0.09], [0, 1.775, s * 0.14], 0.42, CHROME), rod("ri", [0, 1.775, s * 0.08], [0, 1.775, s * 0.15], 0.34, CHROME, mode="sub")]))
                B.append(group("disc", [rod("bd", [0, 1.775, s * 0.085], [0, 1.775, s * 0.125], 0.3, BRASS), rod("bg", [0, 1.775, s * 0.11], [0, 1.775, s * 0.13], 0.25, BRASS, mode="sub"),
                                        rod("bk", [0, 1.775, s * 0.11], [0, 1.775, s * 0.13], 0.22, BRASS)]))
                A.append(rod("core", [0, 1.775, s * 0.115], [0, 1.775, s * 0.145], 0.14, BLUE))
            else:
                B += [c(f"bh{t}", [xc, 1.775, s * 0.1], [0.36, 0.04, 0.03], BRASS), c(f"bv{t}", [xc, 1.775, s * 0.1], [0.04, 0.36, 0.03], BRASS)]
                A.append(c(f"ad{t}", [xc, 1.775, s * 0.11], [0.1, 0.1, 0.04], BLUE, rotate=[0, 0, 45]))
        # bands: accent frieze, brass rail, plinth inlay, cornice bead + glow, dentils
        Pc += [sub(f"gf{s}", [0, 3.09, s * 0.15], [2.6, 0.05, 0.06]), sub(f"gr{s}", [0, 0.5, s * 0.15], [2.6, 0.025, 0.06]),
               sub(f"gp{s}", [0, 0.17, s * 0.2], [W, 0.06, 0.06]), sub(f"gb{s}", [0, 3.31, s * 0.22], [W, 0.03, 0.06]),
               sub(f"gg{s}", [0, 3.385, s * 0.22], [W, 0.04, 0.06]),
               sub(f"dent{s}", [0, 3.215, s * 0.22], [0.06, 0.06, 0.06], repeat={"linear": [25, 1, 1], "steps": [0.12, 0, 0]})]
        A += [c(f"af{s}", [0, 3.09, s * 0.14], [2.6, 0.05, 0.04], BLUE, round=0.002), c(f"ap{s}", [0, 0.17, s * 0.19], [W, 0.05, 0.04], BLUE, round=0.002)]
        B += [c(f"br{s}", [0, 0.5, s * 0.14], [2.6, 0.02, 0.04], BRASS, round=0.002), c(f"bb{s}", [0, 3.31, s * 0.235], [W, 0.02, 0.04], BRASS, round=0.002)]
        G.append(c(f"gc{s}", [0, 3.385, s * 0.2], [W, 0.02, 0.035], CYAN, round=0.002))
    return module(W, H, [("Pearl", 0.5, 0, P + Pc), ("Chrome", 0.2, 1, C + Cs), ("Brass", 0.3, 1, B), ("Accent", 0.5, 0, A), ("Glow", 0.2, 0, G)])


# ---------------------------------------------------------------- ribbed bulkhead
def bulkhead():
    W, H = 3.0, 3.2
    P, Pc, C, Cs, B, A, G = [], [], [], [], [], [], []
    P += [c("core", [0, 1.6, 0], [W, H, 0.26], PEARL, round=0), c("cornice", [0, 3.0, 0], [W, 0.28, 0.5], PEARL)]
    C += [c("plinth", [0, 0.15, 0], [W, 0.3, 0.5], CHROME), c("plstep", [0, 0.325, 0], [W, 0.05, 0.54], CHROME), c("cap", [0, 3.17, 0], [W, 0.06, 0.54], CHROME)]
    ribs = [-1.5 + 0.5 * i for i in range(7)]
    for x in ribs:
        P.append(c(f"rib{x}", [x, 1.6, 0], [0.2, 2.6, 0.5], PEARL, round=0.006))
        C += [c(f"cl{x}a", [x, 0.45, 0], [0.24, 0.07, 0.54], CHROME), c(f"cl{x}b", [x, 2.78, 0], [0.24, 0.07, 0.54], CHROME)]
    bays = [-1.25, -0.75, -0.25, 0.25, 0.75, 1.25]
    for s in (1, -1):
        for x in ribs:
            Pc.append(sub(f"fl{s}{x}", [x, 1.6, s * 0.25], [0.04, 2.0, 0.06]))
            B.append(c(f"bl{s}{x}", [x, 1.6, s * 0.235], [0.02, 1.98, 0.04], BRASS, round=0.002))
        for x in bays:
            C += [c(f"tb{s}{x}a", [x, 0.75, s * 0.175], [0.34, 0.07, 0.13], CHROME), c(f"tb{s}{x}b", [x, 2.6, s * 0.175], [0.34, 0.07, 0.13], CHROME)]
            if abs(abs(x) - 0.75) < 0.01:
                Pc.append(sub(f"ch{s}{x}", [x, 1.65, s * 0.13], [0.08, 1.7, 0.12]))
                G.append(c(f"gl{s}{x}", [x, 1.65, s * 0.1], [0.05, 1.62, 0.08], AMBER, round=0.002))
            else:
                Pc.append(sub(f"sl{s}{x}", [x, 1.65, 0], [0.22, 0.05, 0.5], repeat={"linear": [1, 8, 1], "steps": [0, 0.2, 0]}))
                if s == 1:
                    Cs.append(sub(f"lv{x}", [x, 0.16, 0.25], [0.24, 0.025, 0.08], repeat={"linear": [1, 3, 1], "steps": [0, 0.06, 0]}))
        Pc += [sub(f"gc{s}", [0, 2.965, s * 0.25], [W, 0.07, 0.06]), sub(f"gb{s}", [0, 3.06, s * 0.25], [W, 0.03, 0.06])]
        A.append(c(f"ac{s}", [0, 2.965, s * 0.235], [W, 0.06, 0.04], RED, round=0.002))
        B.append(c(f"bd{s}", [0, 3.06, s * 0.235], [W, 0.02, 0.04], BRASS, round=0.002))
        for x in bays:
            Cs.append(sub(f"lvb{s}{x}", [x, 0.16, s * 0.25], [0.24, 0.025, 0.08], repeat={"linear": [1, 3, 1], "steps": [0, 0.06, 0]}))
    return module(W, H, [("Pearl", 0.5, 0, P + Pc), ("Chrome", 0.2, 1, C + Cs), ("Brass", 0.3, 1, B), ("Accent", 0.5, 0, A), ("Glow", 0.2, 0, G)])


# ---------------------------------------------------------------- council arcade
def arcade():
    W, H = 4.0, 4.5
    w, spring, base = 0.35, 3.0, 1.1
    P, Pc, C, Cs, B, A, G = [], [], [], [], [], [], []
    P += [c("block", [0, 2.25, 0], [W, H, 0.8], PEARL, round=0), c("plinth", [0, 0.15, 0], [W, 0.3, 0.9], PEARL),
          c("string", [0, 1.05, 0], [W, 0.1, 0.86], PEARL), c("cornice", [0, 4.325, 0], [W, 0.25, 0.96], PEARL)]
    C += [c("cap", [0, 4.475, 0], [W, 0.05, 1.0], CHROME), c("plline", [0, 0.32, 0], [W, 0.04, 0.94], CHROME)]
    bays = [-1.5, -0.5, 0.5, 1.5]
    for x in bays:
        Pc.append(pointed_void(f"v{x}", x, base, spring, w, -0.5, 0.5, PEARL))
        C.append(c(f"sill{x}", [x, 1.085, 0], [0.74, 0.07, 0.78], CHROME))
        C.append(group(f"rib{x}", [pointed_void(f"ro{x}", x, base, spring, w + 0.02, -0.05, 0.05, CHROME, mode="add"),
                                   pointed_void(f"ri{x}", x, base - 0.2, spring, w - 0.05, -0.2, 0.2, CHROME)]))
    for s in (1, -1):
        for x in bays:
            C.append(group(f"arc{s}{x}", [pointed_void(f"ao{s}{x}", x, base, spring, w + 0.06, s * 0.39, s * 0.44, CHROME, mode="add"),
                                          pointed_void(f"ai{s}{x}", x, base - 0.2, spring, w + 0.01, s * 0.3, s * 0.5, CHROME)]))
            B.append(rod(f"boss{s}{x}", [x, 3.85, s * 0.39], [x, 3.85, s * 0.46], 0.065, BRASS))
            A.append(rod(f"bcore{s}{x}", [x, 3.85, s * 0.45], [x, 3.85, s * 0.475], 0.03, BLUE))
            Pc.append(sub(f"pan{s}{x}", [x, 0.7, s * 0.4], [0.6, 0.5, 0.1]))
            A.append(c(f"plate{s}{x}", [x, 0.7, s * 0.36], [0.4, 0.36, 0.03], BLUE, round=0.003))
            for e in (-1, 1):
                G.append(c(f"pg{s}{x}{e}", [x + e * 0.26, 0.7, s * 0.35], [0.03, 0.36, 0.03], CYAN, round=0.002))
        for x in (-2, -1, 0, 1, 2):
            C.append(rod(f"col{s}{x}", [x, 0.35, s * 0.4], [x, 3.55, s * 0.4], 0.1, CHROME, round=0))
            for yy, nm in ((0.3, "a"), (3.5, "b"), (1.75, "c")):
                B.append(rod(f"ring{s}{x}{nm}", [x, yy, s * 0.4], [x, yy + (0.1 if nm != "c" else 0.05), s * 0.4], 0.14 if nm != "c" else 0.12, BRASS, round=0))
            for th in (-35, 0, 35):
                a = math.radians(th)
                Cs.append(sub(f"flu{s}{x}{th}", [round(x + 0.1 * math.sin(a), 4), 1.95, round(s * (0.4 + 0.1 * math.cos(a)), 4)], [0.025, 3.0, 0.05], rotate=[0, th, 0]))
        Pc += [sub(f"gf{s}", [0, 4.0, s * 0.4], [W, 0.1, 0.06]), sub(f"gg{s}", [0, 4.12, s * 0.4], [W, 0.04, 0.06]), sub(f"gp{s}", [0, 0.15, s * 0.45], [W, 0.06, 0.06]),
               sub(f"dent{s}", [0, 4.24, s * 0.48], [0.08, 0.07, 0.06], repeat={"linear": [25, 1, 1], "steps": [0.16, 0, 0]})]
        A += [c(f"af{s}", [0, 4.0, s * 0.39], [W, 0.1, 0.04], BLUE, round=0.002), c(f"ap{s}", [0, 0.15, s * 0.44], [W, 0.05, 0.04], BLUE, round=0.002)]
        G.append(c(f"gc{s}", [0, 4.12, s * 0.385], [W, 0.02, 0.035], CYAN, round=0.002))
    return module(W, H, [("Pearl", 0.5, 0, P + Pc), ("Chrome", 0.2, 1, C + Cs), ("Brass", 0.3, 1, B), ("Accent", 0.5, 0, A), ("Glow", 0.2, 0, G)])


if __name__ == "__main__":
    for name, fn in (("wall_citadel_panel", citadel), ("wall_ribbed_bulkhead", bulkhead), ("wall_council_arcade", arcade)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
