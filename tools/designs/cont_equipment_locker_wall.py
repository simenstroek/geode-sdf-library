"""Space opera containers: locker bank, fuel drums, shipping case.
python tools/designs/cont_equipment_locker_wall.py [id ...] -> writes next free candidates/cNN.json"""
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


def locker():
    P, M, B, A, G, GL = [], [], [], [], [], []
    Z = 0.3
    P += [c("plinth", [0, 0.06, 0], [2.4, 0.12, 0.6], PEARL), c("body", [0, 1.11, 0], [2.32, 1.98, 0.56], PEARL, round=0.004),
          c("cornice", [0, 2.14, 0], [2.4, 0.08, 0.6], PEARL), c("crown", [0, 2.19, -0.02], [2.3, 0.04, 0.5], PEARL, round=0.004)]
    M.append(c("kick", [0, 0.1, Z + 0.004], [2.3, 0.04, 0.012], CHROME, round=0.002))
    for s in (-1, 1):  # plinth vents, front and back
        for z in (-1, 1):
            P.append(c(f"pv{s}{z}", [s * 0.9, 0.055, z * 0.3], [0.7, 0.05, 0.04], PEARL, mode="sub", round=0))
    xs = [-1.0 + 0.4 * i for i in range(6)]  # door centres, pitch 0.4
    for i, x in enumerate(xs):
        # door gaps and recessed door panel
        P.append(c(f"gap{i}", [x + 0.2, 1.1, Z], [0.016, 1.9, 0.04], DK, mode="sub", round=0))
        P.append(c(f"dpan{i}", [x, 1.02, Z], [0.33, 1.5, 0.05], PEARL, mode="sub", round=0))
        P.append(c(f"dstep{i}", [x, 1.02, Z - 0.034], [0.29, 1.46, 0.03], PEARL, round=0.003))
        # louvre vents upper
        for k in range(4):
            P.append(c(f"lv{i}{k}", [x, 1.72 - 0.05 * k, Z - 0.02], [0.2, 0.022, 0.05], PEARL, mode="sub", round=0))
        # recessed handle pocket + chrome grip
        side = 1 if i % 2 == 0 else -1
        P.append(c(f"hp{i}", [x + side * 0.1, 1.05, Z - 0.02], [0.05, 0.34, 0.06], PEARL, mode="sub", round=0))
        M.append(rod(f"hg{i}", [x + side * 0.1, 0.9, Z - 0.03], [x + side * 0.1, 1.2, Z - 0.03], 0.012, CHROME))
        # blue strip at door foot and brass number plate, status light
        A.append(c(f"bl{i}", [x, 0.42, Z - 0.005], [0.22, 0.03, 0.014], BLUE, round=0.002))
        B.append(c(f"np{i}", [x, 1.9, Z - 0.01], [0.14, 0.06, 0.016], BRASS, round=0.003))
        G.append(c(f"st{i}", [x - side * 0.1, 1.36, Z - 0.016], [0.035, 0.035, 0.012], GLOW if i % 3 else AMB, round=0))
        # chrome hinge knuckles on the hinge side
        for y in (0.5, 1.1, 1.7):
            M.append(c(f"hn{i}{y}", [x - side * 0.17, y, Z - 0.02], [0.02, 0.08, 0.03], CHROME, round=0.004))
    for k in range(7):  # chrome pilasters at every pair of doors
        if k in (0, 2, 4, 6):
            M.append(c(f"pil{k}", [-1.2 + 0.4 * k, 1.11, Z - 0.012], [0.05, 1.96, 0.036], CHROME, round=0.005))
    G.append(c("glowrail", [0, 2.065, Z + 0.003], [2.1, 0.022, 0.012], GLOW, round=0))
    A.append(c("bluecor", [0, 2.1, Z + 0.004], [2.3, 0.025, 0.012], BLUE, round=0.002))
    # sides
    for s in (-1, 1):
        P.append(c(f"sp{s}", [s * 1.16, 1.1, 0], [0.05, 1.5, 0.44], PEARL, mode="sub", round=0))
        P.append(c(f"sps{s}", [s * 1.145, 1.1, 0], [0.03, 1.44, 0.4], PEARL, round=0.004))
        for k in range(5):
            P.append(c(f"sl{s}{k}", [s * 1.16, 1.5 - 0.1 * k, 0], [0.06, 0.035, 0.26], PEARL, mode="sub", round=0))
        A.append(c(f"sb{s}", [s * 1.162, 0.5, 0], [0.012, 0.05, 0.4], BLUE, round=0.002))
        G.append(c(f"sg{s}", [s * 1.162, 1.85, 0], [0.012, 0.03, 0.36], AMB, round=0))
        B.append(c(f"sbr{s}", [s * 1.16, 0.28, 0], [0.016, 0.1, 0.2], BRASS, round=0.003))
    # back: grille, plate
    for k in range(10):
        P.append(c(f"gr{k}", [-0.9 + 0.2 * k, 1.1, -0.3], [0.08, 1.4, 0.05], PEARL, mode="sub", round=0))
    for x in (-1.05, 1.05):
        B.append(c(f"bpl{x}", [x, 1.95, -0.305], [0.26, 0.1, 0.014], BRASS, round=0.003))
    A.append(c("bback", [0, 0.3, -0.304], [2.0, 0.05, 0.012], BLUE, round=0.002))
    return STD(P, M, B, A, G, GL)


def drums():
    P, M, B, A, G, GL = [], [], [], [], [], []
    # pallet
    P.append(c("deck", [0, 0.15, 0], [1.2, 0.04, 0.72], PEARL, round=0.004))
    for k in range(5):
        P.append(c(f"dslot{k}", [-0.48 + 0.24 * k, 0.15, 0], [0.04, 0.06, 0.5], PEARL, mode="sub", round=0))
    for x in (-0.54, 0, 0.54):
        P.append(c(f"str{x}", [x, 0.07, 0], [0.12, 0.14, 0.7], PEARL, round=0.004))
    for z in (-1, 1):
        P.append(c(f"skid{z}", [0, 0.015, z * 0.3], [1.16, 0.03, 0.1], PEARL, round=0.004))
        M.append(c(f"rail{z}", [0, 0.12, z * 0.372], [1.2, 0.08, 0.02], CHROME, round=0.004))
        for x in (-0.57, 0, 0.57):
            B.append(rod(f"rv{x}{z}", [x, 0.12, z * 0.382], [x, 0.12, z * 0.395], 0.016, BRASS))
    for x in (-1, 1):
        M.append(c(f"endr{x}", [x * 0.612, 0.1, 0], [0.02, 0.12, 0.56], CHROME, round=0.004))
    for s in (-1, 1):
        P.append(c(f"fk{s}", [s * 0.3, 0.07, 0.4], [0.22, 0.1, 0.1], PEARL, mode="sub", round=0))
        P.append(c(f"fkb{s}", [s * 0.3, 0.07, -0.4], [0.22, 0.1, 0.1], PEARL, mode="sub", round=0))
    # two drums
    for i, x in enumerate((-0.3, 0.3)):
        y0 = 0.17
        P.append(rod(f"body{i}", [x, y0, 0], [x, y0 + 1.0, 0], 0.255, PEARL, round=0.004))
        M.append(rod(f"foot{i}", [x, y0, 0], [x, y0 + 0.04, 0], 0.27, CHROME))
        for k, y in enumerate((0.3, 0.52, 0.74, 0.96)):  # raised rolling ribs
            M.append(rod(f"rib{i}{k}", [x, y, 0], [x, y + 0.05, 0], 0.27, CHROME, round=0.2))
        A.append(rod(f"band{i}", [x, 0.6, 0], [x, 0.7, 0], 0.263, BLUE))
        M.append(rod(f"bandh{i}", [x, 0.585, 0], [x, 0.6, 0], 0.27, CHROME))
        M.append(rod(f"bandh2{i}", [x, 0.7, 0], [x, 0.715, 0], 0.27, CHROME))
        P.append(lathe(f"dome{i}", [x, y0 + 1.0, 0], [[0.255, 0.0], [0.25, 0.03], [0.22, 0.06], [0.15, 0.085], [0.0, 0.1]], PEARL))
        M.append(rod(f"lidring{i}", [x, y0 + 0.99, 0], [x, y0 + 1.03, 0], 0.27, CHROME, round=0.2))
        # top fittings: bung, vent cap, glow ring
        B.append(rod(f"bung{i}", [x - 0.08, y0 + 1.08, 0], [x - 0.08, y0 + 1.15, 0], 0.07, BRASS, round=0.15))
        G.append(rod(f"bungg{i}", [x - 0.08, y0 + 1.145, 0], [x - 0.08, y0 + 1.16, 0], 0.045, GLOW))
        M.append(rod(f"vent{i}", [x + 0.1, y0 + 1.07, 0], [x + 0.1, y0 + 1.2, 0], 0.04, CHROME, round=0.1))
        B.append(rod(f"ventc{i}", [x + 0.1, y0 + 1.2, 0], [x + 0.1, y0 + 1.23, 0], 0.055, BRASS, round=0.2))
        # stencil label recess facing +Z and back plate
        P.append(c(f"lab{i}", [x, 0.42, 0.25], [0.2, 0.2, 0.05], PEARL, mode="sub", round=0))
        A.append(c(f"labb{i}", [x, 0.42, 0.236], [0.17, 0.17, 0.02], CRIM if i else BLUE, round=0.003))
        G.append(c(f"labg{i}", [x, 0.83, 0.262], [0.14, 0.02, 0.012], AMB if i else GLOW, round=0))
        B.append(c(f"back{i}", [x, 0.55, -0.26], [0.16, 0.1, 0.02], BRASS, round=0.004))
    # shared strap buckle bridging drums
    B.append(c("buckle", [0, 0.65, 0], [0.12, 0.1, 0.34], BRASS, round=0.008))
    M.append(c("bucklec", [0, 0.72, 0], [0.07, 0.03, 0.2], CHROME, round=0.005))
    A.append(c("strapf", [0, 0.64, 0.245], [0.6, 0.06, 0.012], BLUE, round=0.002))
    return STD(P, M, B, A, G, GL)


def case():
    P, M, B, A, G, GL = [], [], [], [], [], []
    X, Z = 0.9, 0.4
    P += [c("tub", [0, 0.22, 0], [1.76, 0.36, 0.78], PEARL, round=0.012), c("lid", [0, 0.6, 0], [1.76, 0.34, 0.78], PEARL, round=0.012),
          c("lidtop", [0, 0.775, 0], [1.5, 0.03, 0.58], PEARL, round=0.004)]
    P.append(c("seam", [0, 0.405, 0], [1.8, 0.02, 0.82], DK, mode="sub", round=0))
    P.append(c("seamfill", [0, 0.405, 0], [1.74, 0.02, 0.76], PEARL, round=0.002))
    for s in (-1, 1):
        M.append(c(f"foot{s}", [s * 0.62, 0.025, 0], [0.3, 0.05, 0.7], CHROME, round=0.008))
    # raised ribs on front/back faces, lid and tub
    for z in (-1, 1):
        for k in range(5):
            P.append(c(f"rib{z}{k}", [-0.6 + 0.3 * k, 0.6, z * (Z + 0.012)], [0.07, 0.26, 0.026], PEARL, round=0.004))
            P.append(c(f"trib{z}{k}", [-0.6 + 0.3 * k, 0.2, z * (Z + 0.012)], [0.07, 0.24, 0.026], PEARL, round=0.004))
    # lid top: grooves, stacking lugs, blue inlay, glow
    for k in range(7):
        P.append(c(f"tg{k}", [-0.6 + 0.2 * k, 0.775, 0], [0.04, 0.03, 0.4], PEARL, mode="sub", round=0))
    A.append(c("inlay", [0, 0.79, 0], [1.1, 0.01, 0.1], BLUE, round=0.002))
    G.append(c("lglow", [0, 0.795, 0], [0.9, 0.006, 0.03], GLOW, round=0))
    for x in (-0.6, 0.6):
        for z in (-0.2, 0.2):
            M.append(c(f"lug{x}{z}", [x, 0.8, z], [0.14, 0.04, 0.1], CHROME, round=0.01))
    # corner caps and edge bars
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(c(f"cc{sx}{sz}", [sx * 0.86, 0.4, sz * 0.36], [0.1, 0.78, 0.1], CHROME, round=0.014))
            B.append(c(f"ccb{sx}{sz}", [sx * 0.86, 0.79, sz * 0.36], [0.11, 0.03, 0.11], BRASS, round=0.006))
    # latches front: brass catch on lid, chrome hasp on tub, hinge back
    for x in (-0.6, 0, 0.6):
        P.append(c(f"lrec{x}", [x, 0.4, Z], [0.2, 0.2, 0.05], PEARL, mode="sub", round=0))
        B.append(c(f"latch{x}", [x, 0.43, Z - 0.012], [0.16, 0.1, 0.03], BRASS, round=0.006))
        M.append(c(f"hasp{x}", [x, 0.33, Z - 0.012], [0.12, 0.08, 0.03], CHROME, round=0.006))
        M.append(rod(f"latchp{x}", [x, 0.38, Z - 0.005], [x, 0.38, Z + 0.035], 0.022, CHROME))
        G.append(c(f"ll{x}", [x, 0.485, Z - 0.012], [0.1, 0.012, 0.01], GLOW if x else AMB, round=0))
        M.append(c(f"hinge{x}", [x, 0.4, -Z - 0.015], [0.2, 0.22, 0.04], CHROME, round=0.006))
        B.append(rod(f"hpin{x}", [x - 0.09, 0.4, -Z - 0.04], [x + 0.09, 0.4, -Z - 0.04], 0.022, BRASS))
    # front: pressure valve and label plate
    M.append(rod("valve", [0.3, 0.2, Z], [0.3, 0.2, Z + 0.06], 0.035, CHROME, rotate=None) if False else rod("valve", [0.3, 0.2, Z], [0.3, 0.2, Z + 0.001], 0.001, CHROME))
    P.append(c("plr", [-0.3, 0.2, Z], [0.34, 0.14, 0.05], PEARL, mode="sub", round=0))
    A.append(c("plb", [-0.3, 0.2, Z - 0.03], [0.3, 0.1, 0.02], CRIM, round=0.003))
    B.append(rod("vbase", [0.3, 0.2, Z], [0.3, 0.2, Z + 0.04], 0.04, BRASS, round=0.1))
    # ends: recessed carry pad with chrome bar and blue grip, vent slots
    for s in (-1, 1):
        P.append(c(f"hrec{s}", [s * X, 0.4, 0], [0.1, 0.34, 0.5], PEARL, mode="sub", round=0))
        A.append(c(f"pad{s}", [s * (X - 0.03), 0.4, 0], [0.03, 0.22, 0.4], BLUE, round=0.01))
        M.append(rod(f"bar{s}", [s * (X - 0.01), 0.4, -0.22], [s * (X - 0.01), 0.4, 0.22], 0.024, CHROME))
        for k in range(4):
            P.append(c(f"ev{s}{k}", [s * X, 0.65, -0.15 + 0.1 * k], [0.06, 0.1, 0.04], PEARL, mode="sub", round=0))
        G.append(c(f"eg{s}", [s * (X + 0.004), 0.14, 0], [0.012, 0.03, 0.5], GLOW if s > 0 else AMB, round=0))
        B.append(c(f"ep{s}", [s * (X + 0.004), 0.7, 0.28], [0.012, 0.1, 0.1], BRASS, round=0.003))
    # back: stencil recess + bands
    P.append(c("bst", [0, 0.4, -Z], [0.7, 0.3, 0.05], PEARL, mode="sub", round=0))
    A.append(c("bstb", [0, 0.4, -Z + 0.015], [0.64, 0.24, 0.02], BLUE, round=0.003))
    return STD(P, M, B, A, G, GL)


T_ = {"cont_equipment_locker_wall": locker, "cont_fuel_drum": drums, "cont_shipping_case": case}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        d = ROOT / "space_opera" / "props" / "containers" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T_[name](), open(d / nxt, "w"))
        print(name, nxt)
