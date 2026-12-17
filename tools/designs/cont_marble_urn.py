"""Art deco: marble urn, deposit box wall, hat box stack. python tools/designs/cont_marble_urn.py [urn safe hats]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, LIGHT, BRASS, BRASS2 = "#ece0bf", "#d6c391", "#fbf3d8", "#d4a43a", "#ecc860"
JADE, JADE2, RED, SLATE, SLATE2, CHROME = "#2f9a73", "#3b7f68", "#b8281e", "#4d6a78", "#7f9aa6", "#dfe5e8"
R = lambda v: round(v, 4)


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}
    if rot:
        o["rotate"] = rot
    return o


def cyl(n, a, b, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": [R(v) for v in a], "to": [R(v) for v in b], "radius": r, "color": col, "blend": 0, "round": k.pop("round", 0.004), **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def chev(n, x0, y, z, col, arm=0.12, w=0.035, dx=0.05, ang=32, d=0.04):
    return [c(f"{n}{i}", [x0 + i * dx, y, z], [arm, w, d], col, rot=[0, 0, -i * ang], mode="sub", round=0) for i in (-1, 1)]


def radial(n, cx, cz, rad, y, size, col, count, a0=0, **k):
    """Cubes whose local Z points radially, centred rad from the axis."""
    out = []
    for i in range(count):
        a = a0 + 360.0 * i / count
        r = math.radians(a)
        out.append(c(f"{n}{i}", [cx + rad * math.sin(r), y, cz + rad * math.cos(r)], size, col, rot=[0, a, 0], **k))
    return out


def ring(n, cx, cy, z0, z1, ro, ri, col, keep, **k):
    """Machined arc: ring axis z clipped by an intersect cube."""
    ch = [cyl(n + "o", [cx, cy, z0], [cx, cy, z1], ro, col, round=0), cyl(n + "i", [cx, cy, z0 - 0.02], [cx, cy, z1 + 0.02], ri, col, mode="sub", round=0), keep]
    return {"name": n, "blend": 0, "children": ch}


def urn():
    MB, MT, AC = [], [], []
    # stepped base (slate lower, cream upper) with grooves on every face
    MB.append(c("plinth", [0, 0.04, 0], [0.64, 0.08, 0.64], SLATE))
    MB.append(c("step2", [0, 0.105, 0], [0.54, 0.05, 0.54], CREAM))
    MB.append(c("step3", [0, 0.14, 0], [0.46, 0.04, 0.46], SLATE))
    for s in (-1, 1):
        for i in (-1, 1):
            MB.append(c(f"pgf{s}{i}", [i * 0.18, 0.04, s * 0.32], [0.18, 0.03, 0.04], LIGHT, mode="sub", round=0))
            MB.append(c(f"pgs{s}{i}", [s * 0.32, 0.04, i * 0.18], [0.04, 0.03, 0.18], LIGHT, mode="sub", round=0))
        MB.append(c(f"sgf{s}", [0, 0.105, s * 0.27], [0.34, 0.025, 0.04], LIGHT if False else SLATE2, mode="sub", round=0))
        MB.append(c(f"sgs{s}", [s * 0.27, 0.105, 0], [0.04, 0.025, 0.34], SLATE2, mode="sub", round=0))
    MB.append(c("ug1", [0, 0.0, 0], [0.5, 0.025, 0.05], LIGHT, mode="sub", round=0))
    MB.append(c("ug2", [0, 0.0, 0], [0.05, 0.025, 0.5], LIGHT, mode="sub", round=0))
    # turned body, true curve
    MB.append({"name": "body", "brush": "lathe", "at": [0, 0.6, 0], "profile": [[0.16, -0.44], [0.21, -0.38], [0.28, -0.22], [0.315, 0.0], [0.30, 0.15], [0.22, 0.3], [0.17, 0.38], [0.19, 0.42]], "color": JADE2, "blend": 0, "round": 0})
    MB += radial("fl", 0, 0, 0.292, 0.54, [0.052, 0.36, 0.06], LIGHT, 14, 0, mode="sub", round=0)
    MB.append({"name": "lid", "brush": "lathe", "at": [0, 1.14, 0], "profile": [[0.27, -0.08], [0.28, -0.04], [0.24, 0.03], [0.15, 0.09], [0.0, 0.13]], "color": CREAM, "blend": 0, "round": 0})
    MB += radial("lf", 0, 0, 0.275, 1.1, [0.05, 0.07, 0.03], BRASS2, 14, 0, mode="sub", round=0)
    # brass mouldings and finial
    MT.append(cyl("foot", [0, 0.16, 0], [0, 0.2, 0], 0.18, BRASS))
    MT.append(cyl("collar", [0, 1.0, 0], [0, 1.06, 0], 0.25, BRASS))
    MT.append(cyl("bandm", [0, 0.86, 0], [0, 0.9, 0], 0.255, BRASS))
    MT.append(cyl("belt", [0, 0.28, 0], [0, 0.32, 0], 0.3, BRASS))
    MT.append(cyl("fin1", [0, 1.26, 0], [0, 1.3, 0], 0.07, BRASS))
    MT.append({"name": "fin2", "brush": "sphere", "at": [0, 1.34, 0], "size": [0.12, 0.12, 0.12], "color": BRASS2, "blend": 0, "round": 0})
    for sx in (-1, 1):
        cx = sx * 0.30
        keep = c(f"keep{sx}", [sx * 0.38, 0.82, 0], [0.2, 0.4, 0.2], BRASS, mode="intersect", round=0)
        MT.append(ring(f"hnd{sx}", cx, 0.78, -0.045, 0.045, 0.15, 0.075, BRASS, keep))
        MT.append(c(f"hj{sx}", [sx * 0.285, 0.9, 0], [0.07, 0.07, 0.1], BRASS2, round=0.004))
        MT.append(c(f"hl{sx}", [sx * 0.285, 0.66, 0], [0.07, 0.07, 0.1], BRASS2, round=0.004))
    AC.append(cyl("jade", [0, 0.2, 0], [0, 0.21, 0], 0.16, JADE))
    return {"layers": [L("Marble", MB, 0.25), L("Metal", MT, 0.2, 1), L("Accent", AC, 0.3)]}


def safe():
    ST, MT = [], []
    W, D = 1.5, 0.5
    ST.append(c("plinth", [0, 0.05, 0], [1.58, 0.1, 0.58], CREAM))
    ST.append(c("body", [0, 0.95, 0], [W, 1.7, D], JADE2))
    for k, (w, d, y, col) in enumerate(((1.58, 0.58, 1.84, CREAM), (1.3, 0.46, 1.94, SLATE), (1.0, 0.36, 2.04, CREAM))):
        ST.append(c(f"top{k}", [0, y, 0], [w, 0.1, d], col))
        ST += chev(f"tc{k}", 0, y, d / 2, LIGHT, arm=0.13, w=0.03, dx=0.06, d=0.03)
        ST += chev(f"tb{k}", 0, y, -d / 2, LIGHT, arm=0.13, w=0.03, dx=0.06, d=0.03)
        for s in (-1, 1):
            ST.append(c(f"ts{k}{s}", [s * w / 2, y, 0], [0.03, 0.04, d - 0.14], LIGHT, mode="sub", round=0))
    ST.append(c("ug1", [0, 0.0, 0], [1.2, 0.03, 0.06], LIGHT, mode="sub", round=0))
    ST.append(c("ug2", [0, 0.0, 0], [0.06, 0.03, 0.4], LIGHT, mode="sub", round=0))
    for z in (0.29, -0.29):
        ST.append(c(f"pg{z}", [0, 0.05, z], [1.3, 0.025, 0.04], LIGHT, mode="sub", round=0))
    for s in (-1, 1):
        ST.append(c(f"pgs{s}", [s * 0.79, 0.05, 0], [0.04, 0.025, 0.4], LIGHT, mode="sub", round=0))
        # sides: stacked horizontal speed-line grooves
        for y in (0.4, 0.55, 0.7, 0.85, 1.0, 1.15, 1.3, 1.45, 1.6):
            ST.append(c(f"sl{s}{y}", [s * 0.75, y, 0], [0.04, 0.035, 0.34], LIGHT, mode="sub", round=0))
        for y in (0.3, 1.7):
            ST.append(c(f"slc{s}{y}", [s * 0.75, y, 0], [0.04, 0.05, 0.4], SLATE2, mode="sub", round=0))
    xs, ys = (-0.45, 0, 0.45), (0.44, 0.815, 1.19, 1.565)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            ST.append(c(f"pk{i}{j}", [x, y, 0.25], [0.4, 0.32, 0.08], SLATE2, mode="sub", round=0))
            ST.append(c(f"bk{i}{j}", [x, y, -0.25], [0.38, 0.3, 0.05], LIGHT, mode="sub", round=0))
            ST += chev(f"bc{i}{j}", x, y, -0.25, SLATE2, arm=0.1, w=0.03, dx=0.05, d=0.03)
            dc = BRASS
            MT.append(c(f"dr{i}{j}", [x, y, 0.235], [0.37, 0.29, 0.06], dc, round=0.006))
            MT.append(c(f"pn{i}{j}", [x, y, 0.268], [0.32, 0.24, 0.012], BRASS2, round=0.004))
            MT.append(cyl(f"dl{i}{j}", [x - 0.08, y, 0.27], [x - 0.08, y, 0.3], 0.065, CHROME))
            MT.append(cyl(f"dj{i}{j}", [x - 0.08, y, 0.3], [x - 0.08, y, 0.315], 0.032, [JADE, RED, SLATE][(i + j) % 3]))
            MT.append(c(f"hd{i}{j}", [x + 0.1, y, 0.29], [0.1, 0.05, 0.05], CHROME, round=0.008))
            MT.append(c(f"hs{i}{j}", [x + 0.075, y, 0.28], [0.03, 0.06, 0.04], BRASS2, round=0.004))
    for y in (0.255, 0.63, 1.005, 1.38, 1.755):
        MT.append(c(f"hb{y}", [0, y, 0.255], [1.4, 0.04, 0.03], CHROME, round=0.004))
    for x in (-0.675, -0.225, 0.225, 0.675):
        MT.append(c(f"vb{x}", [x, 1.005, 0.255], [0.04, 1.5, 0.03], CHROME, round=0.004))
    return {"layers": [L("Stone", ST, 0.35), L("Metal", MT, 0.2, 1)]}


def hats():
    AC, MT = [], []
    spec = [(0.0, 0.28, 0.25, 0.07, RED, SLATE), (0.32, 0.25, 0.22, 0.06, CREAM, JADE), (0.62, 0.22, 0.2, 0.06, JADE, RED)]
    for k, (y0, r, bh, lh, col, lcol) in enumerate(spec):
        AC.append(cyl(f"b{k}", [0, y0, 0], [0, y0 + bh, 0], r, col, round=0.004))
        AC.append(cyl(f"l{k}", [0, y0 + bh, 0], [0, y0 + bh + lh, 0], r + 0.012, lcol, round=0.004))
        gc = LIGHT if col != CREAM else JADE
        AC += radial(f"g{k}_", 0, 0, r, y0 + bh * 0.5, [0.045, bh * 0.5, 0.05], gc, 12, 0, mode="sub", round=0)
        # lid grooves dropped: read as holes
        # AC += radial(f"lg{k}_", 0, 0, r + 0.012, y0 + bh + lh / 2, [0.04, lh * 0.5, 0.05], LIGHT, 12, 15, mode="sub", round=0)
        MT.append(cyl(f"bb{k}", [0, y0, 0], [0, y0 + 0.04, 0], r + 0.012, BRASS))
        MT.append(cyl(f"tb{k}", [0, y0 + bh - 0.04, 0], [0, y0 + bh, 0], r + 0.012, BRASS))
        MT.append(cyl(f"sb{k}", [0, y0 + bh + lh - 0.034, 0], [0, y0 + bh + lh - 0.004, 0], r + 0.02, BRASS))
        # brass clasps on the front and back, and plates
        for z in (1, -1):
            MT.append(c(f"cl{k}{z}", [0, y0 + bh, z * (r + 0.01)], [0.07, 0.1, 0.04], BRASS2, round=0.004))
        # lid top: brass sunburst
        ty = y0 + bh + lh
        if k < 2:
            for i in range(4):
                MT.append(c(f"ray{k}{i}", [0, ty + 0.004, 0], [r * 1.5, 0.014, 0.035], BRASS2, rot=[0, i * 45, 0], round=0.003))
    ty = 0.62 + 0.2 + 0.06
    MT.append(cyl("hub", [0, ty, 0], [0, ty + 0.012, 0], 0.07, BRASS))
    keep = c("keeph", [0, ty + 0.1, 0], [0.4, 0.2, 0.2], BRASS, mode="intersect", round=0)
    MT.append(ring("hnd", 0, ty + 0.012, -0.03, 0.03, 0.13, 0.07, BRASS, keep))
    for sx in (-1, 1):
        MT.append(c(f"hf{sx}", [sx * 0.1, ty + 0.03, 0], [0.06, 0.06, 0.06], BRASS2, round=0.004))
    AC.append(cyl("btm", [0, -0.0, 0], [0, 0.012, 0], 0.2, SLATE))
    return {"layers": [L("Accent", AC, 0.3), L("Metal", MT, 0.2, 1)]}


BASE = ROOT / "art_deco" / "props" / "containers"
T = {"urn": ("cont_marble_urn", urn), "safe": ("cont_safe_deposit", safe), "hats": ("cont_hat_box_stack", hats)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
