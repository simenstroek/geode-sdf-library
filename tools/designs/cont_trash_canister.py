"""Classic futurism containers: trash canister, cargo capsule, pneumatic canister.
python tools/designs/cont_trash_canister.py [id ...] -> writes next free candidates/cNN.json"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
W, CH, TU, CO, YE = "#fbfbf6", "#e3e9f0", "#1fbdb4", "#ff6f5e", "#ffd23c"
DK = "#c9d3da"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [R(a_) for a_ in a], [R(b_) for b_ in b], R(r), col, **k)


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": [R(v) for v in at], "profile": prof, "color": col, "round": 0, **k}


def sharp(o):
    o["blend"] = 0
    for ch in o.get("children", []):
        sharp(ch)
    return o


def module(P, M, A):
    out = []
    for name, rough, met, shapes in (("Plastic", 0.3, 0, P), ("Metal", 0.15, 1, M), ("Accent", 0.4, 0, A)):
        if shapes:
            d = layer(name, [sharp(s) for s in shapes], rough)
            d["metallic"] = met
            out.append(d)
    return {"layers": out}


def trash():
    P, M, A = [], [], []
    M.append(rod("foot", [0, 0, 0], [0, 0.08, 0], 0.34, CH, round=0.01))
    P.append(lathe("flare", [0, 0.14, 0], [[0.35, -0.06], [0.35, -0.03], [0.31, 0.06]], W))
    P.append(lathe("body", [0, 0.49, 0], [[0.31, -0.29], [0.33, -0.1], [0.335, 0.1], [0.33, 0.29]], W))
    M.append(rod("ring1", [0, 0.20, 0], [0, 0.25, 0], 0.34, CH, round=0.1))
    A.append(rod("tq", [0, 0.26, 0], [0, 0.30, 0], 0.336, TU))
    A.append(rod("ye", [0, 0.69, 0], [0, 0.73, 0], 0.337, YE))
    M.append(rod("ring2", [0, 0.73, 0], [0, 0.78, 0], 0.345, CH, round=0.1))
    P.append(lathe("lid", [0, 0.78, 0], [[0.36, 0.0], [0.36, 0.03], [0.33, 0.08], [0.25, 0.15], [0.12, 0.2], [0, 0.22]], W))
    M.append(lathe("knob", [0, 1.0, 0], [[0.06, 0.0], [0.06, 0.03], [0.04, 0.06], [0, 0.07]], CH))
    M.append(rod("lidbase", [0, 0.995, 0], [0, 1.01, 0], 0.11, CH))
    A.append(rod("lidring", [0, 0.88, 0], [0, 0.9, 0], 0.337, CO))
    # flap recess on +Z
    P.append(c("flaprec", [0, 0.52, 0.335], [0.32, 0.22, 0.1], W, mode="sub", round=0))
    A.append(c("flap", [0, 0.51, 0.3], [0.28, 0.17, 0.04], CO, round=0.01))
    M.append(rod("hinge", [-0.15, 0.62, 0.3], [0.15, 0.62, 0.3], 0.017, CH))
    M.append(c("handle", [0, 0.51, 0.325], [0.1, 0.03, 0.025], CH, round=0.008))
    # grooves around the body, front kept clear
    for k in range(10):
        t = math.radians(60 + 36 * k)
        P.append(c(f"gr{k}", [0.335 * math.cos(t), 0.47, -0.335 * math.sin(t)], [0.04, 0.36, 0.05], W, mode="sub", round=0, rotate=[0, R(math.degrees(t)), 0]))
    # back plaque
    P.append(c("bpl", [0, 0.5, -0.335], [0.22, 0.2, 0.06], W, mode="sub", round=0))
    A.append(c("bplq", [0, 0.5, -0.31], [0.18, 0.16, 0.04], TU, round=0.006))
    return module(P, M, A)


def capsule():
    P, M, A = [], [], []
    cy, r = 0.6, 0.48
    # cradle
    P.append(c("base", [0, 0.05, 0], [1.5, 0.1, 1.1], W, round=0.01))
    P.append(c("base2", [0, 0.11, 0], [1.3, 0.04, 0.92], W, round=0.006))
    for s in (-1, 1):
        x = s * 0.5
        P.append(c(f"sad{s}", [x, 0.27, 0], [0.3, 0.3, 0.9], W, round=0.01))
        P.append(rod(f"tr{s}", [x - 0.2, cy, 0], [x + 0.2, cy, 0], r + 0.01, DK, mode="sub"))
        M.append(c(f"scap{s}", [x, 0.125, 0], [0.34, 0.05, 0.98], CH, round=0.006))
        A.append(c(f"sst{s}", [x, 0.2, 0.452], [0.2, 0.05, 0.012], YE, round=0.002))
        A.append(c(f"sst2{s}", [x, 0.2, -0.452], [0.2, 0.05, 0.012], YE, round=0.002))
        for z in (-1, 1):
            M.append(rod(f"bolt{s}{z}", [x, 0.3, z * 0.45], [x, 0.3, z * 0.47], 0.035, CH))
            M.append(c(f"foot{s}{z}", [s * 0.62, 0.0, z * 0.47], [0.2, 0.05, 0.14], CH, round=0.01))
    for s in (-1, 1):
        P.append(c(f"slot{s}", [s * 0.0, 0.05, s * 0.56], [0.7, 0.05, 0.05], W, mode="sub", round=0))
    # capsule: barrel + nose + tail
    P.append(rod("barrel", [-0.6, cy, 0], [0.45, cy, 0], r, W))
    P.append(lathe("nose", [0.45, cy, 0], [[r, 0], [0.46, 0.1], [0.39, 0.23], [0.27, 0.36], [0.12, 0.47], [0, 0.52]], W, rotate=[0, 0, -90]))
    P.append(lathe("tail", [-0.6, cy, 0], [[r, 0], [0.465, 0.07], [0.4, 0.15], [0.3, 0.22], [0.17, 0.26], [0, 0.28]], W, rotate=[0, 0, 90]))
    M.append(lathe("noz", [-0.86, cy, 0], [[0.15, 0], [0.15, 0.05], [0.12, 0.1], [0.0, 0.11]], CH, rotate=[0, 0, 90]))
    M.append(rod("nozc", [-0.84, cy, 0], [-0.88, cy, 0], 0.17, CH))
    A.append(rod("nozt", [-0.89, cy, 0], [-0.93, cy, 0], 0.1, CO))
    M.append(rod("tip", [0.93, cy, 0], [0.99, cy, 0], 0.04, CH, round=0.5))
    # chrome bands with turquoise / yellow beside
    for x, w in ((-0.3, 0.08), (0.28, 0.08), (0.58, 0.06)):
        M.append(rod(f"band{x}", [x - w / 2, cy, 0], [x + w / 2, cy, 0], r + 0.015, CH, round=0.05))
    A.append(rod("tq1", [-0.255, cy, 0], [-0.2, cy, 0], r + 0.008, TU))
    A.append(rod("tq2", [0.325, cy, 0], [0.38, cy, 0], r + 0.008, TU))
    A.append(rod("ye1", [-0.4, cy, 0], [-0.345, cy, 0], r + 0.008, YE))
    A.append(rod("co1", [0.2, cy, 0], [0.245, cy, 0], r + 0.008, CO))
    # hatch ring on +Z
    M.append(rod("hring", [0, cy, 0.38], [0, cy, 0.5], 0.26, CH))
    M.append(rod("hsub", [0, cy, 0.43], [0, cy, 0.52], 0.2, DK, mode="sub"))
    P.append(rod("hdisc", [0, cy, 0.4], [0, cy, 0.475], 0.195, W, round=0.01))
    A.append(rod("hwin", [0, cy + 0.06, 0.47], [0, cy + 0.06, 0.495], 0.08, TU))
    M.append(c("hbar", [0, cy - 0.08, 0.49], [0.3, 0.05, 0.03], CH, round=0.01))
    M.append(rod("hhub", [0, cy - 0.08, 0.48], [0, cy - 0.08, 0.52], 0.04, CH))
    for a in range(8):
        t = math.radians(a * 45 + 22.5)
        A.append(c(f"hl{a}", [0.23 * math.cos(t), cy + 0.23 * math.sin(t), 0.5], [0.04, 0.04, 0.012], YE if a % 2 else CO, round=0, rotate=[0, 0, R(math.degrees(t))]))
    # top lifting lug
    M.append(c("lug", [0.0, cy + r + 0.03, 0], [0.34, 0.1, 0.16], CH, round=0.02))
    P.append(c("lugh", [0, cy + r + 0.04, 0], [0.12, 0.06, 0.2], W, mode="sub", round=0))
    # back (-Z): recessed vent panel
    M.append(c("bpm", [0, cy, -0.46], [0.6, 0.34, 0.08], CH, mode="sub", round=0))
    A.append(c("bpt", [0, cy, -0.43], [0.54, 0.28, 0.03], TU, round=0.004))
    for k in range(5):
        P.append(c(f"vs{k}", [-0.2 + 0.1 * k, cy, -0.42], [0.04, 0.2, 0.04], W, mode="sub", round=0))
    A.append(c("bco", [0.0, cy + 0.2, -0.485], [0.2, 0.05, 0.02], CO, round=0.003))
    return module(P, M, A)


def pneu():
    P, M, A = [], [], []
    cy, r = 0.43, 0.2
    # stand
    P.append(c("base", [0, 0.05, 0], [0.9, 0.1, 0.5], W, round=0.012))
    P.append(c("base2", [0, 0.115, 0], [0.76, 0.04, 0.4], W, round=0.006))
    M.append(c("rail", [0, 0.015, 0], [0.96, 0.03, 0.56], CH, round=0.006))
    for s in (-1, 1):
        x = s * 0.28
        P.append(c(f"sad{s}", [x, 0.2, 0], [0.18, 0.17, 0.36], W, round=0.01))
        P.append(rod(f"tr{s}", [x - 0.15, cy, 0], [x + 0.15, cy, 0], r + 0.01, DK, mode="sub"))
        A.append(c(f"sst{s}", [x, 0.16, 0.181], [0.1, 0.04, 0.012], YE, round=0.002))
        A.append(c(f"sst2{s}", [x, 0.16, -0.181], [0.1, 0.04, 0.012], CO, round=0.002))
    # body
    P.append(rod("body", [-0.38, cy, 0], [0.38, cy, 0], r, W))
    for s in (-1, 1):
        M.append(rod(f"col{s}", [s * 0.38, cy, 0], [s * 0.43, cy, 0], r + 0.012, CH, round=0.05))
        M.append(lathe(f"dome{s}", [s * 0.43, cy, 0], [[0.205, 0], [0.19, 0.05], [0.15, 0.1], [0.08, 0.14], [0, 0.155]], CH, rotate=[0, 0, -90 * s]))
        A.append(rod(f"ering{s}", [s * 0.32, cy, 0], [s * 0.36, cy, 0], r + 0.006, TU))
        M.append(rod(f"tipb{s}", [s * 0.56, cy, 0], [s * 0.6, cy, 0], 0.045, CH, round=0.5))
        A.append(rod(f"yring{s}", [s * 0.24, cy, 0], [s * 0.27, cy, 0], r + 0.006, YE))
    # latch band
    M.append(rod("lband", [-0.06, cy, 0], [0.06, cy, 0], r + 0.02, CH, round=0.05))
    A.append(rod("lbc", [0.06, cy, 0], [0.09, cy, 0], r + 0.008, CO))
    A.append(rod("lbc2", [-0.09, cy, 0], [-0.06, cy, 0], r + 0.008, CO))
    M.append(c("latch", [0, cy + r + 0.035, 0], [0.12, 0.07, 0.1], CH, round=0.012))
    A.append(c("latchb", [0, cy + r + 0.085, 0], [0.09, 0.03, 0.07], CO, round=0.008))
    M.append(c("hingeb", [0, cy, -r - 0.025], [0.1, 0.09, 0.05], CH, round=0.01))
    # side window and vent
    P.append(c("win", [0.17, cy, r], [0.18, 0.1, 0.06], W, mode="sub", round=0))
    A.append(c("wint", [0.17, cy, r - 0.025], [0.16, 0.08, 0.03], TU, round=0.004))
    for k in range(3):
        P.append(c(f"vn{k}", [-0.2 + 0.05 * k, cy, -r], [0.025, 0.1, 0.06], W, mode="sub", round=0))
        P.append(c(f"vm{k}", [-0.2 + 0.05 * k, cy, r], [0.025, 0.1, 0.06], W, mode="sub", round=0))
    A.append(c("bt", [0.18, cy, -r + 0.01], [0.16, 0.07, 0.03], YE, round=0.004))
    for s in (-1, 1):
        for z in (-1, 1):
            M.append(rod(f"rv{s}{z}", [s * 0.36, cy + 0.0, z * 0.2], [s * 0.36, cy, z * 0.215], 0.016, CH))
    return module(P, M, A)


T_ = {"cont_trash_canister": trash, "cont_cargo_capsule": capsule, "cont_pneumatic_canister": pneu}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        d = ROOT / "classic_futurism" / "props" / "containers" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T_[name](), open(d / nxt, "w"))
        print(name, nxt)
