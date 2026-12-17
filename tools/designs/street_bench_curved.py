"""Classic futurism street: curved bench, cone planter, rocket fountain.
python tools/designs/street_bench_curved.py [ids]"""
import json, pathlib, sys, math
ROOT = pathlib.Path(__file__).resolve().parents[2] / "classic_futurism" / "props" / "street"
W, CH, TQ, CO, YE, GL, MINT = "#fbfbf6", "#e4eaf0", "#2fc7c0", "#ff6f61", "#ffd23f", "#8fe6ea", "#8fe0c4"
R = lambda v: round(v, 4)


def c(n, at, size, col, rd=0.01, **k):
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "round": rd, "blend": 0, **k}


def cyl(n, x, z, y0, y1, r, col, rd=0.01, **k):
    return {"name": n, "brush": "cylinder", "from": [x, y0, z], "to": [x, y1, z], "radius": r, "color": col, "round": rd, "blend": 0, **k}


def lathe(n, at, prof, col):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": col, "round": 0, "blend": 0}


def module(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers if s]}


# ---------------- bench: crescent about C=(0,ZC)
ZC = 2.0


def Pa(r, th):
    return r * math.sin(th), ZC - r * math.cos(th)


def arc(n, r0, r1, y0, y1, xl, col, rd=0.003):
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": [
        cyl("o", 0, ZC, y0, y1, r1, col, rd),
        cyl("i", 0, ZC, y0 - 0.1, y1 + 0.1, r0, col, 0, mode="sub"),
        c("cl", [0, (y0 + y1) / 2, ZC - (r1 + math.sqrt(r0 * r0 - xl * xl)) / 2], [2 * xl, y1 - y0 + 0.01, r1 - math.sqrt(r0 * r0 - xl * xl) + 0.1], col, 0, mode="intersect")]}


def cT(n, r, deg, y, tw, h, rdp, col, rd=0.03, **k):
    th = math.radians(deg)
    x, z = Pa(r, th)
    return c(n, [x, y, z], [tw, h, rdp], col, rd, rotate=[0, R(-deg), 0], **k)


def bench():
    P, M, A = [], [], []
    XL = 0.94
    P.append(arc("plinth", 1.88, 2.13, 0.0, 0.4, 0.86, W, 0.002))
    P.append(arc("seat", 1.72, 2.22, 0.4, 0.5, XL, W, 0.003))
    P.append(arc("back", 2.05, 2.24, 0.5, 0.82, XL - 0.04, W, 0.003))
    M.append(arc("edge", 2.22, 2.27, 0.38, 0.52, XL, CH, 0.002))
    M.append(arc("backcap", 2.05, 2.26, 0.82, 0.88, XL - 0.04, CH, 0.002))
    A.append(arc("stripe", 2.13, 2.15, 0.12, 0.22, 0.86, TQ, 0))
    A.append(arc("inlay", 1.85, 1.9, 0.5, 0.52, XL - 0.1, YE, 0))
    for s in (1, -1):
        d = 20 * s
        P.append(cT(f"py{s}", 2.0, d, 0.2, 0.38, 0.4, 0.62, W, 0.1))
        P.append(cT(f"pyfoot{s}", 2.0, d, 0.05, 0.46, 0.1, 0.7, W, 0.04))
        M.append(cT(f"pycap{s}", 2.0, d, 0.405, 0.4, 0.03, 0.66, CH, 0.02))
        A.append(cT(f"pyr{s}", 2.0, d, 0.2, 0.395, 0.1, 0.645, CO, 0.01))
        A.append(cT(f"pyt{s}", 2.0, d, 0.3, 0.395, 0.05, 0.645, TQ, 0.01))
    return module([("Concrete", 0.35, 0, P), ("Metal", 0.15, 1, M), ("Accent", 0.5, 0.1, A)])


# ---------------- planter
def ring(n, x, z, y0, y1, r1, r0, col, rd=0.003):
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": [cyl("o", x, z, y0, y1, r1, col, rd), cyl("i", x, z, y0 - 0.05, y1 + 0.05, r0, col, 0, mode="sub")]}


def planter():
    P, M, A = [], [], []
    P.append(cyl("foot", 0, 0, 0, 0.1, 0.42, W, 0.1))
    P.append(cyl("step", 0, 0, 0.1, 0.18, 0.32, W, 0.08))
    P.append(lathe("stem", [0, 0.3, 0], [[0, -0.12], [0.16, -0.11], [0.12, -0.02], [0.14, 0.05], [0.18, 0.1], [0.0, 0.12]], W))
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        P.append(c(f"but{i}", [0.3 * math.cos(a), 0.14, -0.3 * math.sin(a)], [0.16, 0.2, 0.12], W, 0.03, rotate=[0, R(math.degrees(a)), 0]))
        A.append(c(f"bt{i}", [0.372 * math.cos(a), 0.15, -0.372 * math.sin(a)], [0.02, 0.1, 0.06], TQ, 0, rotate=[0, R(math.degrees(a)), 0]))
    M.append(cyl("collar", 0, 0, 0.28, 0.36, 0.24, CH, 0.1))
    P.append(lathe("cone", [0, 0.56, 0], [[0, -0.2], [0.13, -0.19], [0.17, -0.13], [0.28, -0.04], [0.42, 0.07], [0.5, 0.15], [0.5, 0.2], [0.0, 0.21]], W))
    A.append(lathe("lowband", [0, 0.5, 0], [[0, -0.03], [0.236, -0.02], [0.3, 0.0], [0.0, 0.03]], TQ))
    A.append(cyl("coral", 0, 0, 0.66, 0.74, 0.512, CO, 0.04))
    M.append(ring("rim", 0, 0, 0.74, 0.8, 0.55, 0.43, CH, 0.04))
    A.append(lathe("mound", [0, 0.82, 0], [[0, -0.08], [0.43, -0.07], [0.4, -0.02], [0.3, 0.04], [0.15, 0.13], [0.0, 0.16]], MINT))
    for i in range(10):
        a = math.radians(36 * i)
        P.append(c(f"fl{i}", [0.5 * math.cos(a), 0.62, -0.5 * math.sin(a)], [0.1, 0.1, 0.08], YE, 0, rotate=[0, R(math.degrees(a)), 0], mode="sub"))
    return module([("Concrete", 0.35, 0, P), ("Metal", 0.15, 1, M), ("Accent", 0.5, 0.1, A)])


# ---------------- fountain
def fountain():
    P, M, A, G = [], [], [], []
    P.append(cyl("t1", 0, 0, 0, 0.36, 1.7, W, 0.03))
    P.append(cyl("t2", 0, 0, 0.36, 0.74, 1.45, W, 0.02))
    P.append(cyl("basin", 0, 0, 0.64, 0.9, 1.3, W, 0, mode="sub"))
    for i in range(14):
        a = math.radians(360 / 14 * i)
        P.append(c(f"p1_{i}", [1.7 * math.cos(a), 0.18, -1.7 * math.sin(a)], [0.5, 0.2, 0.1], TQ, 0, rotate=[0, R(math.degrees(a)), 0], mode="sub"))
        P.append(c(f"p2_{i}", [1.45 * math.cos(a + 0.22), 0.55, -1.45 * math.sin(a + 0.22)], [0.4, 0.18, 0.1], CO, 0, rotate=[0, R(math.degrees(a + 0.22)), 0], mode="sub"))
    P.append(cyl("ped", 0, 0, 0.6, 1.1, 0.7, W, 0.05))
    M.append(ring("rim", 0, 0, 0.74, 0.82, 1.5, 1.3, CH, 0.02))
    M.append(cyl("collar", 0, 0, 1.05, 1.3, 0.82, CH, 0.06))
    A.append(cyl("padband", 0, 0, 0.82, 0.9, 0.715, CO, 0.04))
    G.append(cyl("water", 0, 0, 0.5, 0.7, 1.29, GL, 0.01))
    G.append(lathe("dome", [0, 0.82, 0], [[0, -0.12], [1.1, -0.11], [1.0, -0.06], [0.82, 0.0], [0.6, 0.06], [0.0, 0.12]], GL))
    P.append(lathe("body", [0, 2.1, 0], [[0, -0.8], [0.3, -0.79], [0.4, -0.55], [0.38, -0.2], [0.3, 0.2], [0.2, 0.45], [0.17, 0.5], [0.0, 0.51]], W))
    A.append(lathe("nose", [0, 2.8, 0], [[0, -0.3], [0.2, -0.29], [0.19, -0.24], [0.13, -0.05], [0.07, 0.1], [0.0, 0.2]], CO))
    M.append(cyl("belt1", 0, 0, 1.55, 1.63, 0.43, CH, 0.1))
    M.append(cyl("belt2", 0, 0, 2.2, 2.26, 0.34, CH, 0.1))
    G.append(cyl("port1", 0, 0, 1.85, 1.95, 0.405, GL, 0.1))
    A.append(cyl("tealband", 0, 0, 2.38, 2.44, 0.285, TQ, 0.1))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        ca, sa = math.cos(a), -math.sin(a)
        rot = [0, R(math.degrees(a)), 0]
        A.append(c(f"fin{k}", [0.55 * ca, 1.55, 0.55 * sa], [0.4, 0.9, 0.14], TQ, 0.02, rotate=rot))
        A.append(c(f"fout{k}", [0.9 * ca, 1.06, 0.9 * sa], [0.3, 0.9, 0.16], TQ, 0.02, rotate=rot))
        A.append(c(f"fstripe{k}", [0.55 * ca, 1.55, 0.55 * sa], [0.2, 0.3, 0.15], YE, 0.01, rotate=rot))
        A.append(c(f"ftip{k}", [0.9 * ca, 1.56, 0.9 * sa], [0.3, 0.08, 0.18], CO, 0.01, rotate=rot))
    return module([("Concrete", 0.35, 0, P), ("Metal", 0.15, 1, M), ("Accent", 0.5, 0.1, A), ("Glass", 0.1, 0, G)])


T_ = {"street_bench_curved": bench, "street_planter_cone": planter, "street_rocket_fountain": fountain}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        d = ROOT / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T_[name](), open(d / nxt, "w"))
        print(name, nxt)
