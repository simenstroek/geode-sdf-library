"""Space opera street props: landing bollard pair, plaza fountain basin, trader stall.
python tools/designs/street_bollard_pair.py [id ...]   -> writes next free candidates/cNN.json"""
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


def lathe(n, at, prof, col):
    return {"name": n, "brush": "lathe", "at": [R(v) for v in at], "profile": prof, "color": col, "round": 0}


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


def bollard():
    P, M, B, A, G, GL = [], [], [], [], [], []
    # shared stepped plinth
    P += [c("pl0", [0, 0.05, 0], [1.0, 0.1, 0.56], PEARL, round=0.02), c("pl1", [0, 0.12, 0], [0.92, 0.05, 0.48], PEARL, round=0.01)]
    for s in (-1, 1):
        P.append(c(f"plslot{s}", [s * 0.485, 0.05, 0], [0.04, 0.05, 0.3], DK, mode="sub", round=0))
        for z in (-0.2, 0.2):
            M.append(rod(f"bolt{s}{z}", [s * 0.43, 0.145, z], [s * 0.43, 0.165, z], 0.025, CHROME))
    for k in range(5):  # front face vents
        P.append(c(f"pv{k}", [-0.32 + 0.16 * k, 0.05, 0.285], [0.1, 0.04, 0.03], DK, mode="sub", round=0))
    A.append(c("plfront", [0, 0.1, 0.28], [0.9, 0.02, 0.02], BLUE, round=0.002))
    for x in (-0.26, 0.26):
        n = f"b{x}"
        B.append(rod(n + "col", [x, 0.145, 0], [x, 0.2, 0], 0.235, BRASS))
        P.append(rod(n + "body", [x, 0.2, 0], [x, 0.98, 0], 0.2, PEARL, round=0.005))
        P.append(rod(n + "sh", [x, 0.2, 0], [x, 0.4, 0], 0.215, PEARL))
        for k in range(8):  # flutes: vertical grooves
            a = k * math.pi / 4 + math.pi / 8
            P.append(c(n + f"fl{k}", [x + 0.2 * math.cos(a), 0.55, 0.2 * math.sin(a)], [0.05, 0.3, 0.05], DK, mode="sub", round=0, rotate=[0, R(-math.degrees(a)), 0]))
        B += [rod(n + "r1", [x, 0.7, 0], [x, 0.73, 0], 0.222, BRASS), rod(n + "r2", [x, 0.83, 0], [x, 0.86, 0], 0.222, BRASS)]
        G.append(rod(n + "gl", [x, 0.735, 0], [x, 0.825, 0], 0.213, GLOW))
        A.append(rod(n + "ab", [x, 0.2, 0], [x, 0.26, 0], 0.222, BLUE))
        P.append(rod(n + "hd", [x, 0.86, 0], [x, 1.0, 0], 0.215, PEARL, round=0.01))
        M.append(lathe(n + "dome", [x, 1.07, 0], [[0.0, -0.07], [0.17, -0.069], [0.2, -0.04], [0.16, 0.0], [0.09, 0.05], [0.0, 0.07]], CHROME))
        G.append(rod(n + "tg", [x, 1.0, 0], [x, 1.012, 0], 0.19, GLOW))
        B.append(rod(n + "fin", [x, 1.13, 0], [x, 1.17, 0], 0.045, BRASS, round=0.01))
    # chrome crossbar with brass end blocks and a glow strip
    M.append(rod("bar", [-0.26, 0.5, 0], [0.26, 0.5, 0], 0.035, CHROME))
    G.append(c("barg", [0, 0.5, 0.04], [0.3, 0.015, 0.012], GLOW, round=0))
    A.append(c("cap", [0, 0.17, 0.2], [0.14, 0.05, 0.1], CRIM, round=0.004))
    return module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)])


def fountain():
    P, M, B, A, G, GL = [], [], [], [], [], []
    # stepped foot
    P += [rod("s0", [0, 0, 0], [0, 0.14, 0], 1.5, PEARL, round=0.01), rod("s1", [0, 0.14, 0], [0, 0.3, 0], 1.38, PEARL, round=0.01)]
    A.append(rod("sband", [0, 0.14, 0], [0, 0.17, 0], 1.505, BLUE))
    B.append(rod("sbrass", [0, 0.3, 0], [0, 0.33, 0], 1.4, BRASS))
    # wall with water well, plus rim lip
    P += [rod("wall", [0, 0.33, 0], [0, 1.0, 0], 1.3, PEARL, round=0.01),
          rod("well", [0, 0.55, 0], [0, 1.05, 0], 1.08, DK, mode="sub"),
          rod("lip", [0, 1.0, 0], [0, 1.14, 0], 1.38, PEARL, round=0.01),
          rod("lipwell", [0, 1.0, 0], [0, 1.2, 0], 1.08, DK, mode="sub"),
          rod("lipgrv", [0, 1.1, 0], [0, 1.2, 0], 1.2, DK, mode="sub")]
    GL.append(rod("water", [0, 0.9, 0], [0, 0.96, 0], 1.08, GLASS))
    G.append(rod("rimglow", [0, 1.08, 0], [0, 1.12, 0], 1.18, GLOW))
    B += [rod("rimb", [0, 1.14, 0], [0, 1.2, 0], 1.38, BRASS), rod("rimbh", [0, 1.13, 0], [0, 1.21, 0], 1.28, DK, mode="sub")]
    M.append(rod("rimch", [0, 1.14, 0], [0, 1.17, 0], 1.3, CHROME))
    for k in range(16):  # fluted wall and rim notches
        a = k * 2 * math.pi / 16
        x, z = 1.31 * math.cos(a), 1.31 * math.sin(a)
        P.append(c(f"fl{k}", [x, 0.66, z], [0.08, 0.5, 0.2], DK, mode="sub", round=0, rotate=[0, R(-math.degrees(a)), 0]))
        a2 = a + math.pi / 16
        A.append(c(f"ac{k}", [1.395 * math.cos(a2), 1.0, 1.395 * math.sin(a2)], [0.03, 0.1, 0.12], BLUE if k % 2 else CRIM, round=0.003, rotate=[0, R(-math.degrees(a2)), 0]))
    for k in range(8):  # deep niches with glow strips
        a = k * math.pi / 4
        x, z = 1.3 * math.cos(a), 1.3 * math.sin(a)
        P.append(c(f"ni{k}", [x, 0.62, z], [0.14, 0.34, 0.5], DK, mode="sub", round=0, rotate=[0, R(-math.degrees(a)), 0]))
        G.append(c(f"ng{k}", [1.255 * math.cos(a), 0.62, 1.255 * math.sin(a)], [0.02, 0.26, 0.4], GLOW, round=0, rotate=[0, R(-math.degrees(a)), 0]))
    # central column: block pedestal, collars, lathe spout bowl and dome
    P += [rod("c0", [0, 0.9, 0], [0, 1.25, 0], 0.42, PEARL, round=0.01), rod("c1", [0, 1.25, 0], [0, 1.9, 0], 0.27, PEARL, round=0.008)]
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        P.append(c(f"cf{k}", [0.27 * math.cos(a), 1.6, 0.27 * math.sin(a)], [0.05, 0.45, 0.05], DK, mode="sub", round=0, rotate=[0, R(-math.degrees(a)), 0]))
        G.append(c(f"cg{k}", [0.425 * math.cos(a), 1.08, 0.425 * math.sin(a)], [0.02, 0.2, 0.06], GLOW, round=0, rotate=[0, R(-math.degrees(a)), 0]))
    B += [rod("cb0", [0, 1.25, 0], [0, 1.29, 0], 0.45, BRASS), rod("cb1", [0, 1.45, 0], [0, 1.49, 0], 0.31, BRASS), rod("cb2", [0, 1.9, 0], [0, 1.94, 0], 0.31, BRASS)]
    A.append(rod("cb", [0, 1.29, 0], [0, 1.33, 0], 0.44, BLUE))
    M.append(lathe("bowl", [0, 2.02, 0], [[0.0, -0.08], [0.1, -0.079], [0.3, -0.04], [0.5, 0.0], [0.54, 0.05], [0.46, 0.1]], CHROME))
    M.append(lathe("spout", [0, 2.19, 0], [[0.0, -0.1], [0.14, -0.099], [0.2, -0.04], [0.16, 0.04], [0.09, 0.09], [0.0, 0.1]], CHROME))
    GL.append(lathe("jet", [0, 2.42, 0], [[0.0, -0.12], [0.05, -0.1], [0.07, 0.0], [0.04, 0.1], [0.0, 0.16]], GLASS))
    G.append(rod("bowlg", [0, 2.05, 0], [0, 2.075, 0], 0.4, GLOW))
    return module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G), ("Glass", 0.05, 0, GL)])


def stall():
    P, M, B, A, G, GL = [], [], [], [], [], []
    ZF, ZB = 0.7, -0.7
    # base plinth
    P += [c("base", [0, 0.06, 0], [2.4, 0.12, 1.6], PEARL, round=0.015), c("base2", [0, 0.14, 0], [2.3, 0.04, 1.5], PEARL, round=0.01)]
    for x in (-1.0, -0.5, 0.0, 0.5, 1.0):
        P.append(c(f"bv{x}", [x, 0.06, ZF + 0.105], [0.2, 0.05, 0.03], DK, mode="sub", round=0))
    # four stout posts with brass collars and chrome caps
    for x in (-1.1, 1.1):
        for z, nm in ((ZF - 0.05, "f"), (ZB + 0.05, "b")):
            n = f"p{x}{nm}"
            P += [c(n, [x, 1.2, z], [0.2, 2.1, 0.2], PEARL, round=0.01), c(n + "f", [x, 0.28, z], [0.3, 0.28, 0.3], PEARL, round=0.01)]
            B += [c(n + "c1", [x, 0.46, z], [0.26, 0.05, 0.26], BRASS, round=0.004), c(n + "c2", [x, 2.1, z], [0.26, 0.05, 0.26], BRASS, round=0.004)]
            P.append(c(n + "sl", [x, 1.3, z + (0.1 if nm == "f" else -0.1)], [0.08, 0.9, 0.04], DK, mode="sub", round=0))
            G.append(c(n + "gl", [x, 1.3, z + (0.098 if nm == "f" else -0.098)], [0.03, 0.8, 0.012], GLOW, round=0))
    # counter: pearl front with plank slots, chrome top, brass edge
    P.append(c("front", [0, 0.58, ZF + 0.02], [2.0, 0.84, 0.12], PEARL, round=0.01))
    for k in range(6):
        P.append(c(f"plank{k}", [0, 0.24 + 0.13 * k, ZF + 0.08], [1.8, 0.05, 0.06], DK, mode="sub", round=0))
    A.append(c("faceband", [0, 0.97, ZF + 0.085], [2.0, 0.07, 0.03], BLUE, round=0.004))
    M.append(c("ctop", [0, 1.04, ZF + 0.05], [2.2, 0.06, 0.4], CHROME, round=0.01))
    B.append(c("cedge", [0, 1.01, ZF + 0.26], [2.2, 0.03, 0.03], BRASS, round=0.003))
    for x in (-0.9, 0.9):
        B.append(c(f"corb{x}", [x, 0.8, ZF + 0.12], [0.18, 0.3, 0.1], BRASS, round=0.006))
    # side walls with cut windows, back wall with shelves
    for s in (-1, 1):
        P.append(c(f"side{s}", [s * 1.12, 0.62, 0], [0.06, 0.9, 1.1], PEARL, round=0.005))
        P.append(c(f"sw{s}", [s * 1.12, 0.62, 0], [0.12, 0.45, 0.6], DK, mode="sub", round=0))
        G.append(c(f"sg{s}", [s * 1.15, 0.38, 0], [0.012, 0.025, 0.6], GLOW, round=0))
    P.append(c("back", [0, 1.2, ZB + 0.02], [2.2, 2.0, 0.06], PEARL, round=0.005))
    for x in (-0.6, 0.6):
        P.append(c(f"bw{x}", [x, 1.35, ZB], [0.8, 0.5, 0.12], DK, mode="sub", round=0))
        M.append(c(f"sh{x}", [x, 1.5, ZB + 0.15], [0.8, 0.04, 0.24], CHROME, round=0.005))
        GL.append(c(f"gp{x}", [x, 1.35, ZB + 0.03], [0.74, 0.44, 0.02], GLASS, round=0))
    A.append(c("backsign", [0, 1.9, ZB + 0.06], [1.6, 0.18, 0.03], CRIM, round=0.004))
    # canopy: stepped slab, brass trim, blue fascia, vents, lathe finial
    P += [c("roof0", [0, 2.22, 0], [2.5, 0.1, 1.7], PEARL, round=0.012), c("roof1", [0, 2.3, 0], [2.3, 0.07, 1.5], PEARL, round=0.01), c("roof2", [0, 2.36, 0], [1.4, 0.05, 0.9], PEARL, round=0.01)]
    for k in range(6):
        P.append(c(f"rv{k}", [-0.5 + 0.2 * k, 2.38, 0], [0.1, 0.06, 0.6], DK, mode="sub", round=0))
    B.append(c("rtrim", [0, 2.165, 0], [2.52, 0.03, 1.72], BRASS, round=0.004))
    A += [c("fascia", [0, 2.18, 0.86], [2.5, 0.2, 0.04], BLUE, round=0.004)]
    for s in (-1, 1):
        A.append(c(f"sfas{s}", [s * 1.26, 2.2, 0], [0.04, 0.16, 1.7], BLUE, round=0.004))
    G.append(c("under", [0, 2.12, 0.5], [2.0, 0.02, 0.1], AMB, round=0))
    G.append(c("under2", [0, 2.12, -0.4], [2.0, 0.02, 0.1], AMB, round=0))
    M.append(lathe("fin", [0, 2.5, 0], [[0.0, -0.06], [0.14, -0.059], [0.14, -0.03], [0.09, 0.02], [0.04, 0.1], [0.0, 0.14]], CHROME))
    B.append(rod("finc", [0, 2.4, 0], [0, 2.43, 0], 0.17, BRASS))
    return module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G), ("Glass", 0.05, 0, GL)])


T_ = {"street_bollard_pair": bollard, "street_fountain_basin": fountain, "street_market_stall": stall}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        d = ROOT / "space_opera" / "props" / "street" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T_[name](), open(d / nxt, "w"))
        print(name, nxt)
