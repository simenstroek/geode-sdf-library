"""Space opera walls: viewport bay, hangar gate frame, fluted curve.
    python tools/designs/wall_viewport_bay.py -> writes the next candidates/cNN.json for each"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod, layer
from render import ROOT
BASE = ROOT / "space_opera/architecture/walls"
PEARL, CHROME, BRASS, BLUE, RED, CYAN, AMBER, GLASS = "#efe9da", "#b9c2cc", "#c9a24a", "#1e3a7a", "#8a1a2a", "#a8ecff", "#ffc060", "#a9c8dc"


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


def module(clip_at, clip_size, layers):
    out = []
    for name, rough, met, shapes in layers:
        if not shapes:
            continue
        shapes = shapes + [c("clip", clip_at, clip_size, "#888888", mode="intersect", round=0)]
        base = shapes[0]["color"]
        for s in shapes:
            if s.get("mode") == "sub":
                s["color"] = base  # a cut paints its colour on the faces it carves
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def box_module(W, H, D, layers):
    return module([0, H / 2, 0], [W, H + 1, D], layers)


# ---------------------------------------------------------------- viewport bay
def viewport():
    W, H = 4.0, 3.5
    P, C, B, A, G, GL = [], [], [], [], [], []
    P += [c("body", [0, 1.75, 0], [W, H, 0.6], PEARL, round=0), sub("open", [0, 2.05, 0], [3.28, 2.18, 2]),
          c("plinth", [0, 0.15, 0], [W, 0.3, 0.7], PEARL), c("cornice", [0, 3.375, 0], [W, 0.25, 0.72], PEARL)]
    # deep chrome frame: sleeves lining the opening, mullions, flange rails, glass
    C += [c("slL", [-1.58, 2.05, 0], [0.16, 2.22, 0.6], CHROME, round=0), c("slR", [1.58, 2.05, 0], [0.16, 2.22, 0.6], CHROME, round=0),
          c("slT", [0, 3.08, 0], [3.32, 0.16, 0.6], CHROME, round=0), c("slB", [0, 1.02, 0], [3.32, 0.16, 0.6], CHROME, round=0),
          c("capline", [0, 3.47, 0], [W, 0.06, 0.76], CHROME), c("plline", [0, 0.31, 0], [W, 0.03, 0.74], CHROME)]
    GL.append(c("glass", [0, 2.05, 0], [3.04, 1.94, 0.08], GLASS, round=0))
    for x in (-0.5, 0.5):
        C.append(c(f"mul{x}", [x, 2.05, 0], [0.14, 1.94, 0.3], CHROME, round=0.006))
    for sx in (-1, 1):
        C += [c(f"cb{sx}", [sx * 1.82, 1.26, 0], [0.4, 0.08, 0.68], CHROME), c(f"ct{sx}", [sx * 1.82, 3.18, 0], [0.4, 0.08, 0.68], CHROME)]
    for s in (1, -1):
        for sx in (-1, 1):
            C.append(c(f"fl{s}{sx}", [sx * 1.67, 2.05, s * 0.32], [0.1, 2.2, 0.05], CHROME))
            for fx in (1.76, 1.84, 1.92):
                P.append(sub(f"fu{s}{sx}{fx}", [0, 0, 0], [0.01, 0.01, 0.01]) if False else rod(f"fu{s}{sx}{fx}", [sx * fx, 1.34, s * 0.34], [sx * fx, 3.1, s * 0.34], 0.045, "#222222", mode="sub", round=0))
            B.append(c(f"bcol{s}{sx}", [sx * 1.82, 2.2, s * 0.307], [0.3, 0.04, 0.02], BRASS, round=0.002))
        C.append(c(f"ftop{s}", [0, 3.19, s * 0.32], [3.44, 0.1, 0.05], CHROME))
        for x in (-0.5, 0.5):
            B.append(c(f"mb{s}{x}", [x, 2.05, s * 0.155], [0.04, 1.9, 0.02], BRASS, round=0.002))
        # cornice bands
        P += [sub(f"gg{s}", [0, 3.3, s * 0.36], [W, 0.04, 0.06]), sub(f"ga{s}", [0, 3.4, s * 0.36], [W, 0.06, 0.06]),
              sub(f"gp{s}", [0, 0.15, s * 0.35], [W, 0.07, 0.06])]
        G.append(c(f"gc{s}", [0, 3.3, s * 0.345], [W, 0.025, 0.04], CYAN if s == 1 else AMBER, round=0.002))
        A += [c(f"ac{s}", [0, 3.4, s * 0.345], [W, 0.05, 0.04], BLUE if s == 1 else RED, round=0.002), c(f"ap{s}", [0, 0.15, s * 0.345], [W, 0.05, 0.04], BLUE, round=0.002)]
        P.append(sub(f"dent{s}", [0, 3.26, s * 0.36], [0.06, 0.04, 0.06], repeat={"linear": [31, 1, 1], "steps": [0.125, 0, 0]}))
    # front: console with recessed panels; rear: ledge, tall recesses, vent
    P.append(c("console", [0, 0.62, 0.45], [3.6, 0.64, 0.35], PEARL))
    C += [c("cplate", [0, 0.97, 0.47], [3.7, 0.06, 0.45], CHROME), c("cskirt", [0, 0.33, 0.45], [3.6, 0.05, 0.37], CHROME)]
    for x in (-1.15, 0, 1.15):
        P.append(sub(f"cp{x}", [x, 0.62, 0.625], [0.9, 0.4, 0.1]))
        A.append(c(f"cpl{x}", [x, 0.62, 0.595], [0.5, 0.2, 0.04], BLUE, round=0.003))
        for e in (-1, 1):
            G.append(c(f"cg{x}{e}", [x + e * 0.34, 0.62, 0.58], [0.04, 0.3, 0.04], CYAN, round=0.002))
            B.append(rod(f"cs{x}{e}", [x + e * 0.2, 0.62, 0.58], [x + e * 0.2, 0.62, 0.61], 0.025, BRASS, round=0))
    C.append(c("rledge", [0, 1.0, -0.37], [3.5, 0.08, 0.14], CHROME))
    for x in (-0.85, 0.85):
        P.append(sub(f"rp{x}", [x, 0.62, -0.3], [1.3, 0.5, 0.1]))
        A.append(c(f"rpl{x}", [x, 0.62, -0.275], [0.9, 0.3, 0.04], BLUE, round=0.003))
        G.append(c(f"rg{x}", [x, 0.5, -0.265], [0.9, 0.025, 0.04], AMBER, round=0.002))
    P.append(sub("vent", [0, 0.62, -0.3], [0.5, 0.025, 0.1], repeat={"linear": [1, 9, 1], "steps": [0, 0.045, 0]}))
    B.append(c("rbrass", [0, 0.93, -0.3], [3.5, 0.02, 0.04], BRASS, round=0.002))
    return box_module(W, H, 1.6, [("Pearl", 0.5, 0, P), ("Chrome", 0.2, 1, C), ("Brass", 0.3, 1, B), ("Accent", 0.5, 0, A), ("Glow", 0.2, 0, G), ("Glass", 0.05, 0, GL)])


# ---------------------------------------------------------------- hangar gate frame
def gate():
    W, H = 6.0, 6.0
    P, C, B, A, G = [], [], [], [], []
    P += [c("body", [0, 3, 0], [W, H, 1.0], PEARL, round=0), sub("open", [0, 2.1, 0], [3.6, 4.4, 2.2]),
          c("cornice", [0, 5.85, 0], [W, 0.3, 1.24], PEARL), c("lintel", [0, 4.85, 0], [4.4, 0.9, 1.16], PEARL)]
    C += [c("capline", [0, 5.97, 0], [W, 0.06, 1.28], CHROME), c("lrail", [0, 5.35, 0], [4.6, 0.06, 1.24], CHROME)]
    for sx in (-1, 1):
        C.append(c(f"sl{sx}", [sx * 1.76, 2.16, 0], [0.12, 4.32, 1.0], CHROME, round=0))
        P.append(c(f"plinth{sx}", [sx * 2.4, 0.2, 0], [1.2, 0.4, 1.16], PEARL))
        P.append(c(f"pil{sx}", [sx * 2.825, 3.05, 0], [0.35, 5.3, 1.12], PEARL))
        C.append(c(f"hcb{sx}", [sx * 2.3, 0.42, 0], [0.56, 0.08, 1.2], CHROME))
        C.append(c(f"hct{sx}", [sx * 2.3, 4.18, 0], [0.56, 0.08, 1.2], CHROME))
        C.append(c(f"pb{sx}", [sx * 2.825, 0.45, 0], [0.43, 0.1, 1.16], CHROME))
        C.append(c(f"pc{sx}", [sx * 2.825, 5.62, 0], [0.43, 0.1, 1.16], CHROME))
        for y in (0.9, 5.3):
            B.append(c(f"col{sx}{y}", [sx * 2.825, y, 0], [0.38, 0.04, 1.14], BRASS, round=0.002))
    C.append(c("slT", [0, 4.26, 0], [3.64, 0.12, 1.0], CHROME, round=0))
    for s in (1, -1):
        for sx in (-1, 1):
            C.append(c(f"fs{s}{sx}", [sx * 1.88, 2.16, s * 0.515], [0.12, 4.32, 0.05], CHROME))
            B.append(c(f"bs{s}{sx}", [sx * 1.965, 2.2, s * 0.505], [0.03, 4.4, 0.02], BRASS, round=0.002))
            P.append(c(f"hs{s}{sx}", [sx * 2.3, 2.3, s * 0.59], [0.5, 3.7, 0.24], PEARL))
            for fx in (2.74, 2.825, 2.91):
                P.append(rod(f"fu{s}{sx}{fx}", [sx * fx, 0.7, s * 0.6], [sx * fx, 5.1, s * 0.6], 0.045, "#222222", mode="sub", round=0))
            if s == 1:  # track housing: slot, glow, studs
                P.append(sub(f"tk{sx}", [sx * 2.3, 2.3, 0.72], [0.14, 3.3, 0.06]))
                G.append(c(f"tg{sx}", [sx * 2.3, 2.3, 0.7], [0.07, 3.2, 0.04], CYAN, round=0.002))
                for y in (0.85, 1.75, 2.85, 3.75):
                    B.append(rod(f"st{sx}{y}", [sx * 2.12, y, 0.7], [sx * 2.12, y, 0.745], 0.035, BRASS, round=0))
                    B.append(rod(f"su{sx}{y}", [sx * 2.48, y, 0.7], [sx * 2.48, y, 0.745], 0.035, BRASS, round=0))
            else:  # rear housing: three stacked recesses
                for y in (1.0, 2.3, 3.6):
                    P.append(sub(f"rr{sx}{y}", [sx * 2.3, y, -0.72], [0.34, 0.9, 0.1]))
                    A.append(c(f"rb{sx}{y}", [sx * 2.3, y, -0.695], [0.2, 0.5, 0.04], BLUE, round=0.003))
                    B.append(rod(f"rs{sx}{y}", [sx * 2.3, y + 0.34, -0.69], [sx * 2.3, y + 0.34, -0.72], 0.04, BRASS, round=0))
        C.append(c(f"ftop{s}", [0, 4.36, s * 0.515], [3.88, 0.08, 0.05], CHROME))
        # lintel: inset glow strip, blue bands, brass bosses (front); coffers (rear)
        P += [sub(f"b1{s}", [0, 4.62, s * 0.58], [4.4, 0.07, 0.08]), sub(f"b2{s}", [0, 5.1, s * 0.58], [4.4, 0.07, 0.08])]
        A += [c(f"ba{s}", [0, 4.62, s * 0.565], [4.4, 0.05, 0.05], BLUE, round=0.002), c(f"bb{s}", [0, 5.1, s * 0.565], [4.4, 0.05, 0.05], BLUE, round=0.002)]
        if s == 1:
            P.append(sub("lg", [0, 4.86, 0.58], [3.4, 0.12, 0.08]))
            G.append(c("lgl", [0, 4.86, 0.565], [3.4, 0.1, 0.06], CYAN, round=0.002))
            for sx in (-1, 1):
                B.append(rod(f"bo{sx}", [sx * 1.95, 4.86, 0.58], [sx * 1.95, 4.86, 0.64], 0.09, BRASS, round=0))
        else:
            for x in (-1.3, 0, 1.3):
                P.append(sub(f"lc{x}", [x, 4.86, -0.58], [1.0, 0.3, 0.1]))
                A.append(c(f"lcp{x}", [x, 4.86, -0.555], [0.7, 0.14, 0.04], RED, round=0.003))
                G.append(c(f"lcg{x}", [x, 4.73, -0.55], [0.8, 0.02, 0.04], AMBER, round=0.002))
        P += [sub(f"gg{s}", [0, 5.85, s * 0.62], [W, 0.05, 0.06]), sub(f"bn{s}", [0, 5.5, s * 0.5], [W, 0.07, 0.06]),
              sub(f"dent{s}", [0, 5.76, s * 0.62], [0.07, 0.08, 0.06], repeat={"linear": [47, 1, 1], "steps": [0.12, 0, 0]}),
              *[sub(f"gp{s}{sx}", [sx * 2.4, 0.2, s * 0.58], [1.2, 0.07, 0.06]) for sx in (-1, 1)]]
        G.append(c(f"gc{s}", [0, 5.85, s * 0.605], [W, 0.03, 0.04], CYAN if s == 1 else AMBER, round=0.002))
        A += [c(f"an{s}", [0, 5.5, s * 0.485], [W, 0.05, 0.04], BLUE if s == 1 else RED, round=0.002), *[c(f"ap{s}{sx}", [sx * 2.4, 0.2, s * 0.565], [1.2, 0.05, 0.04], BLUE, round=0.002) for sx in (-1, 1)]]
    return box_module(W, H, 2.0, [("Pearl", 0.5, 0, P), ("Chrome", 0.2, 1, C), ("Brass", 0.3, 1, B), ("Accent", 0.5, 0, A), ("Glow", 0.2, 0, G)])


# ---------------------------------------------------------------- fluted curve (quarter arc)
CX = CZ = -1.5
R, RIN = 3.0, 2.6


def pol(r, phi, y):
    a = math.radians(phi)
    return [round(CX + r * math.cos(a), 4), y, round(CZ + r * math.sin(a), 4)]


def rb(n, r, phi, y, size, col, **k):
    """box with local X radial, Z tangential, at polar (r, phi degrees, y)"""
    return c(n, pol(r, phi, y), size, col, rotate=[0, -phi, 0], **k)


def ring(n, ro, ri, y0, y1, col, mode="add"):
    return group(n, [rod(n + "o", [CX, y0, CZ], [CX, y1, CZ], ro, col, round=0), rod(n + "i", [CX, y0 - 0.01, CZ], [CX, y1 + 0.01, CZ], ri, col, mode="sub", round=0)], mode=mode, color=col)


def curve():
    H = 3.58
    P, C, B, A, G = [], [], [], [], []
    P += [ring("body", R, RIN, 0, 3.5, PEARL), ring("plinth", R + 0.08, RIN - 0.08, 0, 0.4, PEARL), ring("cornice", R + 0.1, RIN - 0.1, 3.15, 3.5, PEARL)]
    C += [ring("capl", R + 0.105, RIN - 0.105, 3.44, 3.5, CHROME), ring("plt", R + 0.085, RIN - 0.085, 0.4, 0.44, CHROME)]
    B += [ring("rail", R + 0.13, RIN - 0.13, 3.5, 3.58, BRASS), ring("co1", R + 0.03, R - 0.1, 0.44, 0.5, BRASS), ring("co2", R + 0.03, R - 0.1, 3.05, 3.11, BRASS)]
    # outer face: true half-round flutes, blue plinth inlay, glow + blue cornice bands, dentils
    for i in range(17):
        phi = 2.5 + 5 * i
        a = pol(R + 0.01, phi, 0.5)
        b = pol(R + 0.01, phi, 3.05)
        P.append(rod(f"fl{i}", a, b, 0.06, "#222222", mode="sub", round=0))
    for i in range(30):
        P.append(rb(f"dn{i}", R + 0.1, 1.5 + 3 * i, 3.19, [0.14, 0.07, 0.07], "#222222", mode="sub", round=0))
    P += [ring("gpo", R + 0.2, R + 0.05, 0.15, 0.25, PEARL, "sub"), ring("ggo", R + 0.2, R + 0.04, 3.24, 3.29, PEARL, "sub"), ring("gbo", R + 0.2, R + 0.04, 3.33, 3.4, PEARL, "sub"),
          ring("gpi", RIN - 0.05, RIN - 0.2, 0.15, 0.25, PEARL, "sub"), ring("ggi", RIN - 0.04, RIN - 0.2, 3.24, 3.29, PEARL, "sub"), ring("gbi", RIN - 0.04, RIN - 0.2, 3.33, 3.4, PEARL, "sub")]
    A += [ring("apo", R + 0.075, R + 0.04, 0.16, 0.24, BLUE), ring("api", RIN - 0.04, RIN - 0.075, 0.16, 0.24, BLUE),
          ring("abo", R + 0.095, R + 0.03, 3.34, 3.39, BLUE), ring("abi", RIN - 0.03, RIN - 0.095, 3.34, 3.39, RED)]
    G += [ring("go", R + 0.085, R + 0.035, 3.245, 3.285, CYAN), ring("gi", RIN - 0.035, RIN - 0.095, 3.245, 3.285, AMBER)]
    # inner face (the chamber side): ribs with chrome caps, coffered bays with plates and glow strips
    for phi in (0, 30, 60, 90):
        P.append(rb(f"rib{phi}", RIN, phi, 1.78, [0.16, 2.76, 0.26], PEARL))
        C += [rb(f"rc{phi}a", RIN, phi, 0.46, [0.2, 0.08, 0.34], CHROME), rb(f"rc{phi}b", RIN, phi, 3.08, [0.2, 0.08, 0.34], CHROME)]
        B.append(rb(f"rbr{phi}", RIN - 0.03, phi, 1.78, [0.02, 2.0, 0.04], BRASS, round=0.002))
    for phi in (15, 45, 75):
        P.append(rb(f"bay{phi}", RIN, phi, 1.78, [0.2, 1.9, 0.95], PEARL, mode="sub", round=0))
        A.append(rb(f"pl{phi}", RIN + 0.075, phi, 1.78, [0.07, 1.4, 0.55], BLUE, round=0.003))
        for e in (-1, 1):
            d = e * 0.38 / RIN * 180 / math.pi
            G.append(rb(f"gs{phi}{e}", RIN + 0.085, phi + d, 1.78, [0.03, 1.7, 0.05], CYAN, round=0.002))
        B.append(rb(f"bm{phi}", RIN + 0.04, phi, 1.78, [0.02, 0.02, 0.5], BRASS, round=0.002))
    ct = [CX + 1.7, H / 2, CZ + 1.7]
    return module(ct, [3.4, H + 1, 3.4], [("Pearl", 0.5, 0, P), ("Chrome", 0.2, 1, C), ("Brass", 0.3, 1, B), ("Accent", 0.5, 0, A), ("Glow", 0.2, 0, G)])


if __name__ == "__main__":
    for name, fn in (("wall_viewport_bay", viewport), ("wall_hangar_gate_frame", gate), ("wall_fluted_curve", curve)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
