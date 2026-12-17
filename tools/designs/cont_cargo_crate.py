"""Space opera containers: cargo crate, supply pod, cryo canister.
python tools/designs/cont_cargo_crate.py [id ...]   -> writes next free candidates/cNN.json"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
PEARL, CHROME, BRASS, BLUE, CRIM, GLOW, AMB, GLASS = "#f8f6ef", "#cfd6de", "#c9a24a", "#2f62c4", "#b8243a", "#bff4ff", "#ffd27a", "#9fd8e8"
DK, REC = "#7d8794", "#dcd8cc"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [R(v) for v in a], [R(v) for v in b], r, col, **k)


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": [R(v) for v in at], "profile": prof, "color": col, "round": 0, **k}


def sharp(o):
    o["blend"] = 0
    if o.get("mode") == "sub" and o.get("brush") == "cube" and sorted(o["size"])[1] >= 0.1:
        o["color"] = REC
    for ch in o.get("children", []):
        sharp(ch)
    return o


def module(layers):
    out = []
    for name, rough, met, shapes in layers:
        if shapes:
            d = layer(name, [sharp(s) for s in shapes], rough)
            d["metallic"] = met
            out.append(d)
    return {"layers": out}


STD = lambda P, M, B, A, G, GL: module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G), ("Glass", 0.05, 0, GL)])


def crate():
    P, M, B, A, G, GL = [], [], [], [], [], []
    X, Z = 0.73, 0.58  # body faces
    # base with fork slots, body, lid
    P += [c("base", [0, 0.07, 0], [1.5, 0.14, 1.2], PEARL), c("body", [0, 0.66, 0], [1.46, 1.04, 1.16], PEARL, round=0.004),
          c("lid", [0, 1.135, 0], [1.5, 0.07, 1.2], PEARL), c("lid2", [0, 1.185, 0], [1.28, 0.03, 0.98], PEARL, round=0.004)]
    for x in (-0.4, 0.4):
        P.append(c(f"fork{x}", [x, 0.06, 0], [0.28, 0.1, 1.3], PEARL, mode="sub", round=0))
    # lid seam and stacking pockets
    for s in (-1, 1):
        P.append(c(f"seamf{s}", [0, 1.1, s * Z], [1.2, 0.02, 0.04], DK, mode="sub", round=0))
        P.append(c(f"seams{s}", [s * X, 1.1, 0], [0.04, 0.02, 0.9], DK, mode="sub", round=0))
    P.append(c("lidpan", [0, 1.2, 0], [0.7, 0.04, 0.5], PEARL, mode="sub", round=0))
    A.append(c("lidblue", [0, 1.19, 0], [0.62, 0.02, 0.42], BLUE, round=0.002))
    for k in range(4):
        A.append(c(f"lidslot{k}", [-0.21 + 0.14 * k, 1.2, 0], [0.05, 0.04, 0.3], PEARL, mode="sub", round=0))
    # corner guards: post, brass caps, wing plates
    for sx in (-1, 1):
        for sz in (-1, 1):
            n = f"g{sx}{sz}"
            M.append(c(n + "post", [sx * 0.7, 0.67, sz * 0.55], [0.1, 1.06, 0.1], CHROME, round=0.012))
            M.append(c(n + "wf", [sx * 0.6, 0.67, sz * 0.6], [0.3, 1.0, 0.04], CHROME, round=0.006))
            M.append(c(n + "ws", [sx * 0.74, 0.67, sz * 0.45], [0.04, 1.0, 0.3], CHROME, round=0.006))
            M.append(c(n + "foot", [sx * 0.7, 0.18, sz * 0.55], [0.14, 0.08, 0.14], CHROME, round=0.01))
            B.append(c(n + "cap", [sx * 0.7, 1.225, sz * 0.55], [0.12, 0.05, 0.12], BRASS, round=0.01))
            B.append(c(n + "rf", [sx * 0.6, 0.67, sz * 0.62], [0.2, 0.8, 0.012], BRASS, round=0.002))  # inset brass rib on the wing
            for y in (0.32, 1.02):
                M.append(rod(n + f"bolt{y}", [sx * 0.7, y, sz * 0.61], [sx * 0.7, y, sz * 0.635], 0.022, BRASS if y > 0.5 else CHROME))
    # front (+Z): stencil panel recess, latches, glow strip
    P.append(c("stencil", [0, 0.6, Z], [0.7, 0.44, 0.04], PEARL, mode="sub", round=0))
    A.append(c("stblue", [0, 0.6, Z - 0.015], [0.62, 0.36, 0.02], BLUE, round=0.002))
    for k, w in enumerate((0.4, 0.28, 0.16)):
        A.append(c(f"stbar{k}", [-0.2 + w / 2 - 0.2 + 0.2, 0.69 - 0.1 * k, Z - 0.004], [w, 0.04, 0.02], PEARL, mode="sub", round=0))
    A.append(c("stcrim", [0.22, 0.51, Z - 0.004], [0.14, 0.1, 0.02], CRIM, round=0.004))
    for s in (-1, 1):
        P.append(c(f"latchrec{s}", [s * 0.42, 0.97, Z], [0.24, 0.14, 0.05], PEARL, mode="sub", round=0))
        B.append(c(f"latch{s}", [s * 0.42, 0.97, Z - 0.015], [0.2, 0.09, 0.02], BRASS, round=0.004))
        M.append(rod(f"latchpin{s}", [s * 0.42, 0.97, Z - 0.005], [s * 0.42, 0.97, Z + 0.03], 0.024, CHROME))
        P.append(c(f"vent{s}", [s * 0.4, 0.28, Z], [0.3, 0.1, 0.04], PEARL, mode="sub", round=0))
        for k in range(3):
            G.append(c(f"vg{s}{k}", [s * 0.4, 0.25 + 0.03 * k, Z - 0.012], [0.26, 0.012, 0.012], GLOW, round=0))
    G.append(c("fstrip", [0, 0.2, Z + 0.003], [0.34, 0.025, 0.012], GLOW, round=0))
    # ends (+-X): handle recess, side panels, light strip
    for s in (-1, 1):
        P.append(c(f"hrec{s}", [s * X, 0.62, 0], [0.1, 0.16, 0.46], PEARL, mode="sub", round=0))
        M.append(rod(f"handle{s}", [s * 0.69, 0.62, -0.22], [s * 0.69, 0.62, 0.22], 0.024, CHROME))
        for z in (-0.3, 0.3):
            pass
        P.append(c(f"epan{s}", [s * X, 0.62, 0], [0.04, 0.6, 0.82], PEARL, mode="sub", round=0))
        P.append(c(f"epanmid{s}", [s * (X - 0.03), 0.62, 0], [0.03, 0.6, 0.82], PEARL, round=0.004))  # restores a stepped panel face
        A.append(c(f"eblue{s}", [s * (X + 0.003), 0.3, 0], [0.012, 0.05, 0.6], BLUE, round=0.002))
        G.append(c(f"eglow{s}", [s * (X + 0.003), 0.93, 0], [0.012, 0.025, 0.46], AMB, round=0))
    # back (-Z): grille and a data plate
    for k in range(6):
        P.append(c(f"grille{k}", [-0.25 + 0.1 * k, 0.6, -Z], [0.05, 0.4, 0.05], PEARL, mode="sub", round=0))
    B.append(c("plate", [0, 0.97, -Z - 0.005], [0.3, 0.12, 0.014], BRASS, round=0.003))
    A.append(c("bback", [0, 0.25, -Z - 0.004], [0.8, 0.05, 0.012], BLUE, round=0.002))
    return STD(P, M, B, A, G, GL)


def pod():
    P, M, B, A, G, GL = [], [], [], [], [], []
    cy = 0.62
    # cradle first (so the saddle troughs cut only the cradle)
    P += [c("cbase", [0, 0.06, 0], [1.9, 0.12, 1.1], PEARL), c("cbase2", [0, 0.14, 0], [1.7, 0.04, 0.9], PEARL, round=0.004)]
    for x in (-0.55, 0.55):
        P.append(c(f"sad{x}", [x, 0.36, 0], [0.26, 0.4, 0.86], PEARL, round=0.01))
        P.append(rod(f"trough{x}", [x - 0.2, cy, 0], [x + 0.2, cy, 0], 0.465, DK, mode="sub"))
        M.append(c(f"sadcap{x}", [x, 0.17, 0], [0.3, 0.05, 0.94], CHROME, round=0.006))
        for z in (-0.38, 0.38):
            B.append(rod(f"sbolt{x}{z}", [x, 0.37, z * 1.13], [x, 0.37, z * 1.13 + 0.01 * (1 if z > 0 else -1)], 0.03, BRASS))
    for x in (-0.82, 0.82):
        for z in (-0.5, 0.5):
            M.append(c(f"foot{x}{z}", [x, 0.03, z], [0.16, 0.06, 0.1], CHROME, round=0.01))
    for s in (-1, 1):
        P.append(c(f"cvent{s}", [s * 0.0, 0.07, s * 0.55], [0.8, 0.06, 0.04], PEARL, mode="sub", round=0))
        A.append(c(f"cstripe{s}", [0, 0.09, s * 0.556], [1.2, 0.03, 0.012], BLUE, round=0.002))
    G.append(c("cglow", [0, 0.115, 0.455], [0.7, 0.016, 0.012], GLOW, round=0))
    G.append(c("cglow2", [0, 0.115, -0.455], [0.7, 0.016, 0.012], GLOW, round=0))
    # pod: barrel + lathe domes
    P.append(rod("barrel", [-0.78, cy, 0], [0.78, cy, 0], 0.45, PEARL))
    dome = [[0.45, 0.0], [0.444, 0.07], [0.41, 0.13], [0.33, 0.18], [0.2, 0.205], [0.0, 0.215]]
    P.append(lathe("domeR", [0.78, cy, 0], dome, PEARL, rotate=[0, 0, -90]))
    P.append(lathe("domeL", [-0.78, cy, 0], dome, PEARL, rotate=[0, 0, 90]))
    for s in (-1, 1):
        M.append(rod(f"collar{s}", [s * 0.78, cy, 0], [s * 0.84, cy, 0], 0.462, CHROME))
        A.append(rod(f"aband{s}", [s * 0.86, cy, 0], [s * 0.9, cy, 0], 0.425, BLUE))
        B.append(rod(f"nub{s}", [s * 0.97, cy, 0], [s * 1.0, cy, 0], 0.07, BRASS, round=0.2))
        G.append(rod(f"nubg{s}", [s * 0.985, cy, 0], [s * 1.003, cy, 0], 0.045, GLOW))
        # clamp bands over the saddles with buckles
        M.append(rod(f"band{s}", [s * 0.55 - 0.07, cy, 0], [s * 0.55 + 0.07, cy, 0], 0.485, CHROME))
        A.append(rod(f"bandb{s}", [s * 0.55 - 0.02, cy, 0], [s * 0.55 + 0.02, cy, 0], 0.492, BLUE))
        B.append(c(f"buckle{s}", [s * 0.55, cy + 0.5, 0], [0.16, 0.06, 0.16], BRASS, round=0.01))
        B.append(c(f"buckleb{s}", [s * 0.55, cy + 0.5, 0.0], [0.16, 0.06, 0.16], BRASS, round=0.01))
        for z in (-0.04, 0.04):
            M.append(rod(f"bkpin{s}{z}", [s * 0.55, cy + 0.53, z], [s * 0.55, cy + 0.56, z], 0.02, CHROME))
        for z in (-1, 1):  # strap lugs low on each side
            B.append(c(f"lug{s}{z}", [s * 0.55, 0.29, z * 0.49], [0.14, 0.12, 0.04], BRASS, round=0.006))
    # hatch on +Z
    M.append(rod("hring", [0, cy, 0.36], [0, cy, 0.5], 0.25, CHROME))
    M.append(rod("hrsub", [0, cy, 0.44], [0, cy, 0.52], 0.2, DK, mode="sub"))
    P.append(rod("hdisc", [0, cy, 0.4], [0, cy, 0.465], 0.195, PEARL, round=0.01))
    P.append(c("hwin", [0, cy + 0.08, 0.46], [0.16, 0.09, 0.05], PEARL, mode="sub", round=0))
    GL.append(c("hglass", [0, cy + 0.08, 0.452], [0.15, 0.08, 0.03], GLASS, round=0.004))
    B.append(c("hbar", [0, cy - 0.07, 0.48], [0.22, 0.045, 0.03], BRASS, round=0.008))
    M.append(rod("hhub", [0, cy - 0.07, 0.47], [0, cy - 0.07, 0.505], 0.035, CHROME))
    for a in range(8):
        t = math.radians(a * 45 + 22.5)
        G.append(c(f"hl{a}", [0.225 * math.cos(t), cy + 0.225 * math.sin(t), 0.5], [0.03, 0.03, 0.012], GLOW if a % 2 else AMB, round=0, rotate=[0, 0, R(math.degrees(t))]))
    # back: panel with glow slots
    P.append(c("bpan", [0, cy, -0.4], [0.6, 0.3, 0.06], PEARL, mode="sub", round=0))
    A.append(c("bpanb", [0, cy, -0.37], [0.54, 0.24, 0.02], CRIM, round=0.003))
    for k in range(4):
        G.append(c(f"bsl{k}", [-0.18 + 0.12 * k, cy, -0.385], [0.05, 0.16, 0.012], GLOW, round=0))
    return STD(P, M, B, A, G, GL)


def canister():
    P, M, B, A, G, GL = [], [], [], [], [], []
    # solid stepped foot with notches
    M.append(rod("f0", [0, 0, 0], [0, 0.1, 0], 0.5, CHROME, round=0.01))
    P.append(rod("f1", [0, 0.1, 0], [0, 0.22, 0], 0.46, PEARL, round=0.01))
    A.append(rod("fband", [0, 0.16, 0], [0, 0.19, 0], 0.465, BLUE))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        M.append(c(f"fnotch{k}", [0.5 * math.cos(a), 0.05, 0.5 * math.sin(a)], [0.16, 0.06, 0.1], DK, mode="sub", round=0, rotate=[0, R(-math.degrees(a)), 0]))
        B.append(rod(f"fbolt{k}", [0.4 * math.cos(a), 0.1, 0.4 * math.sin(a)], [0.4 * math.cos(a), 0.115, 0.4 * math.sin(a)], 0.03, BRASS))
    # body, domed cap
    P.append(rod("body", [0, 0.22, 0], [0, 1.72, 0], 0.4, PEARL, round=0.005))
    P.append(lathe("cap", [0, 1.72, 0], [[0.4, 0.0], [0.395, 0.04], [0.36, 0.09], [0.28, 0.14], [0.16, 0.17], [0.0, 0.18]], PEARL))
    # window slot (front, +Z) with brass frame and glass
    P.append(c("win", [0, 1.1, 0.4], [0.24, 0.96, 0.14], PEARL, mode="sub", round=0))
    GL.append(c("glass", [0, 1.1, 0.352], [0.22, 0.92, 0.03], GLASS, round=0.004))
    for s in (-1, 1):
        B.append(c(f"wf{s}", [s * 0.13, 1.1, 0.385], [0.03, 1.0, 0.07], BRASS, round=0.004))
        G.append(c(f"wglow{s}", [s * 0.225, 1.1, 0.36], [0.03, 0.74, 0.04], GLOW, round=0))
    for y in (0.6, 1.6):
        B.append(c(f"wcap{y}", [0, y, 0.385], [0.29, 0.04, 0.07], BRASS, round=0.004))
    # ribs: chrome rings with blue bands between
    for y in (0.34, 0.5, 1.42, 1.6):
        M.append(rod(f"rib{y}", [0, y - 0.025, 0], [0, y + 0.025, 0], 0.425, CHROME, round=0.2))
    for y in (0.42, 1.51):
        A.append(rod(f"rb{y}", [0, y - 0.03, 0], [0, y + 0.03, 0], 0.412, BLUE))
    # side nozzle with collar (+X), panel recess and vents
    M.append(rod("nozz", [0.36, 0.7, 0], [0.54, 0.7, 0], 0.055, CHROME))
    B.append(rod("nozc", [0.5, 0.7, 0], [0.56, 0.7, 0], 0.075, BRASS, round=0.1))
    G.append(rod("nozg", [0.558, 0.7, 0], [0.57, 0.7, 0], 0.04, GLOW))
    P.append(c("spanel", [0, 1.1, -0.4], [0.5, 0.7, 0.05], PEARL, mode="sub", round=0))
    A.append(c("spb", [0, 1.1, -0.385], [0.44, 0.6, 0.02], CRIM, round=0.003))
    for k in range(5):
        P.append(c(f"sv{k}", [-0.18, 1.3 - 0.1 * k, -0.4], [0.2, 0.04, 0.05], PEARL, mode="sub", round=0))
        G.append(c(f"svg{k}", [0.15, 1.3 - 0.1 * k, -0.388], [0.1, 0.03, 0.012], AMB if k % 2 else GLOW, round=0))
    P.append(c("lpan", [-0.4, 1.0, 0], [0.05, 0.6, 0.3], PEARL, mode="sub", round=0))
    A.append(c("lpb", [-0.386, 1.0, 0], [0.02, 0.5, 0.24], BLUE, round=0.003))
    # top: chrome ring, brass valve with glow
    M.append(rod("topring", [0, 1.86, 0], [0, 1.9, 0], 0.2, CHROME, round=0.1))
    B.append(rod("valve", [0, 1.9, 0], [0, 1.96, 0], 0.09, BRASS, round=0.1))
    B.append(rod("valve2", [0, 1.96, 0], [0, 2.0, 0], 0.045, BRASS, round=0.1))
    G.append(rod("tg", [0, 1.895, 0], [0, 1.91, 0], 0.17, GLOW))
    M.append(c("valvebar", [0, 1.98, 0], [0.26, 0.04, 0.05], CHROME, round=0.01))
    return STD(P, M, B, A, G, GL)


T_ = {"cont_cargo_crate": crate, "cont_supply_pod": pod, "cont_cryo_canister": canister}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        d = ROOT / "space_opera" / "props" / "containers" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T_[name](), open(d / nxt, "w"))
        print(name, nxt)
