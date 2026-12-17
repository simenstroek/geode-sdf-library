"""Space opera doors: iris frame, sliding blast door, council double door. python tools/designs/door_iris_frame.py"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "space_opera/architecture/doors_windows"
PEARL, LEAF, CHROME, BRASS, BLUE, CYAN = "#f1ead8", "#e6dcc2", "#c8ccd2", "#c9a24a", "#1f3f8f", "#8fe8ff"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.01)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    return _rod(n, a, b, r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.1)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(W, H, D, layers):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H, D], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def grp(n, kids, **k):
    return {"name": n, "at": [0, 0, 0], "children": kids, **k}


def ringz(n, y, z0, z1, ro, ri, col, x=0, **k):
    return grp(n, [rod(n + "o", [x, y, z0], [x, y, z1], ro, col, round=0), rod(n + "i", [x, y, z0 - 1], [x, y, z1 + 1], ri, col, mode="sub", round=0)], **k)


# ------------------------------------------------------------ iris frame
def iris():
    W, H, D, cy = 2.6, 3.0, 0.8, 1.5
    P, CH, BR, AC, GL = [], [], [], [], []
    P += [c("body", [0, 1.5, 0], [2.6, 3.0, 0.6], PEARL, round=0),
          c("plinth", [0, 0.15, 0], [2.6, 0.3, 0.68], PEARL, round=0),
          c("corn1", [0, 2.78, 0], [2.6, 0.12, 0.72], PEARL, round=0),
          c("corn2", [0, 2.92, 0], [2.6, 0.16, 0.8], PEARL, round=0),
          rod("bore", [0, cy, -0.5], [0, cy, 0.5], 0.85, "#222222", mode="sub", round=0)]
    for s in (1, -1):
        P += [rod(f"st1{s}", [0, cy, s * 0.2], [0, cy, s * 0.5], 1.16, "#222222", mode="sub", round=0),
              rod(f"st2{s}", [0, cy, s * 0.12], [0, cy, s * 0.5], 1.03, "#222222", mode="sub", round=0),
              ringz(f"gr{s}", cy, s * 0.15, s * 0.5, 1.12, 1.07, "#222222", mode="sub"),
              c(f"cband{s}", [0, 2.78, s * 0.36], [2.2, 0.07, 0.06], "#222222", mode="sub", round=0),
              c(f"pband{s}", [0, 0.15, s * 0.34], [2.2, 0.1, 0.06], "#222222", mode="sub", round=0)]
        GL.append(ringz(f"glr{s}", cy, s * 0.15, s * 0.185, 1.12, 1.07, CYAN))
        AC += [c(f"cbp{s}", [0, 2.78, s * 0.345], [2.2, 0.05, 0.04], BLUE, round=0),
               c(f"pbp{s}", [0, 0.15, s * 0.325], [2.2, 0.07, 0.04], BLUE, round=0)]
        BR += [c(f"rib{s}", [0, 2.855, s * 0.355], [2.6, 0.03, 0.04], BRASS, round=0),
               ringz(f"brr{s}", cy, s * 0.255, s * 0.285, 0.95, 0.88, BRASS)]
        for sx in (1, -1):
            for sy, y in ((1, 0.62), (-1, 2.38)):
                x = sx * 1.08
                P.append(c(f"cr{s}{sx}{sy}", [x, y, s * 0.3], [0.34, 0.34, 0.12], "#222222", mode="sub", round=0))
                AC.append(c(f"cp{s}{sx}{sy}", [x, y, s * 0.255], [0.3, 0.3, 0.04], BLUE, round=0))
                BR.append(c(f"cd{s}{sx}{sy}", [x, y, s * 0.272], [0.14, 0.14, 0.03], BRASS, rotate=[0, 0, 45], round=0))
        for i in range(12):
            a = math.radians(30 * i + 15)
            BR.append(rod(f"bo{s}{i}", [0.915 * math.cos(a), cy + 0.915 * math.sin(a), s * 0.25], [0.915 * math.cos(a), cy + 0.915 * math.sin(a), s * 0.3], 0.022, BRASS, round=0))
        CH.append(ringz(f"col{s}", cy, s * 0.1, s * 0.26, 1.03, 0.85, CHROME))
    CH.append(ringz("sleeve", cy, -0.3, 0.3, 0.9, 0.8, CHROME))
    for i in range(10):
        t = 36 * i
        a = math.radians(t)
        r = 0.6
        zc = 0.03 if i % 2 else -0.03
        CH.append(c(f"leaf{i}", [r * math.cos(a), cy + r * math.sin(a), zc], [0.44, 0.5, 0.1], CHROME, rotate=[0, 0, t - 90 + 22], round=0.1))
        pa = math.radians(t + 13)
        BR.append(rod(f"piv{i}", [0.72 * math.cos(pa), cy + 0.72 * math.sin(pa), -0.11], [0.72 * math.cos(pa), cy + 0.72 * math.sin(pa), 0.11], 0.03, BRASS, round=0))
    return module(W, H, D, [("Pearl", 0.5, 0.0, P), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Accent", 0.6, 0, AC), ("Glow", 0.2, 0, GL)])


# ------------------------------------------------------------ sliding blast
def blast():
    W, H, D = 3.0, 3.4, 0.7
    P, CH, BR, AC, GL = [], [], [], [], []
    P += [c("wall", [0, 1.7, 0], [3.0, 3.4, 0.4], PEARL, round=0),
          c("plinth", [0, 0.16, 0], [3.0, 0.32, 0.52], PEARL, round=0),
          c("cap", [0, 3.34, 0], [3.0, 0.12, 0.6], PEARL, round=0),
          c("open", [0, 1.325, 0], [2.2, 2.65, 0.8], "#222222", mode="sub", round=0)]
    for s in (1, -1):
        P += [c(f"reb{s}", [0, 1.35, s * 0.2], [2.5, 2.7, 0.14], "#222222", mode="sub", round=0),
              c(f"pb{s}", [0, 0.16, s * 0.26], [2.5, 0.1, 0.06], "#222222", mode="sub", round=0)]
        AC.append(c(f"pbp{s}", [0, 0.16, s * 0.237], [2.5, 0.07, 0.04], BLUE, round=0))
        for sx in (1, -1):
            P.append(c(f"slot{s}{sx}", [sx * 1.375, 1.3, s * 0.2], [0.12, 1.9, 0.12], "#222222", mode="sub", round=0))
            AC.append(c(f"slp{s}{sx}", [sx * 1.375, 1.3, s * 0.162], [0.1, 1.86, 0.04], BLUE, round=0))
            GL.append(c(f"slg{s}{sx}", [sx * 1.375, 1.3, s * 0.185], [0.03, 1.7, 0.04], CYAN, round=0))
            BR += [c(f"slb{s}{sx}{k}", [sx * 1.375, y, s * 0.2], [0.14, 0.1, 0.07], BRASS, round=0.02) for k, y in enumerate((0.3, 2.3))]
            CH.append(c(f"rail{s}{sx}", [sx * 1.175, 1.35, s * 0.165], [0.15, 2.7, 0.1], CHROME, round=0.02))
        # track housing on the header
        for i in range(-6, 7):
            if i:
                CH.append(c(f"rib{s}{i}", [i * 0.22, 3.0, s * 0.31], [0.035, 0.5, 0.05], "#222222", mode="sub", round=0))
        CH.append(c(f"hband{s}", [0, 3.0, s * 0.31], [2.6, 0.08, 0.06], "#222222", mode="sub", round=0))
        AC.append(c(f"hbp{s}", [0, 3.0, s * 0.288], [2.6, 0.06, 0.04], BLUE, round=0))
        BR += [c(f"hcap{s}{k}", [x, 3.0, s * 0.318], [0.2, 0.62, 0.05], BRASS, round=0.02) for k, x in enumerate((-1.3, -0.5, 0.5, 1.3))]
        BR.append(c(f"hlip{s}", [0, 2.68, s * 0.27], [3.0, 0.04, 0.07], BRASS, round=0))
        GL.append(c(f"hgl{s}", [0, 2.6, s * 0.2], [2.0, 0.03, 0.05], CYAN, round=0))
        P.append(c(f"hgr{s}", [0, 2.6, s * 0.2], [2.0, 0.06, 0.06], "#222222", mode="sub", round=0))
    CH += [c("sill", [0, 0.05, 0], [2.5, 0.1, 0.34], CHROME, round=0.02), c("hous", [0, 3.0, 0], [3.0, 0.6, 0.62], CHROME, round=0.02)]
    for sx in (1, -1):
        cx = sx * 0.8
        CH.append(c(f"leaf{sx}", [cx, 1.325, 0], [1.0, 2.45, 0.18], CHROME, round=0.01))
        BR += [c(f"hang{sx}{k}", [cx + dx, 2.66, 0], [0.16, 0.3, 0.1], BRASS, round=0.03) for k, dx in enumerate((-0.28, 0.28))]
        BR.append(c(f"edge{sx}", [sx * 0.345, 1.325, 0], [0.09, 2.45, 0.24], BRASS, round=0.02))
        GL.append(c(f"edgl{sx}", [sx * 0.345, 1.325, 0], [0.03, 2.1, 0.26], CYAN, round=0))
        for s in (1, -1):
            CH += [c(f"mr{sx}{s}", [cx, 1.57, s * 0.1], [0.66, 1.7, 0.12], "#222222", mode="sub", round=0),
                   c(f"kr{sx}{s}", [cx, 0.38, s * 0.1], [0.66, 0.4, 0.12], "#222222", mode="sub", round=0)]
            AC += [c(f"mp{sx}{s}", [cx, 1.57, s * 0.052], [0.62, 1.66, 0.03], BLUE, round=0),
                   c(f"kp{sx}{s}", [cx, 0.38, s * 0.052], [0.62, 0.36, 0.03], BLUE, round=0)]
            for k, y in enumerate((0.9, 1.55, 2.2)):
                for dx, rot in ((-0.15, 30), (0.15, -30)):
                    BR.append(c(f"chv{sx}{s}{k}{dx}", [cx + dx, y - 0.085, s * 0.07], [0.36, 0.07, 0.055], BRASS, rotate=[0, 0, rot], round=0.02))
            for dx in (-0.2, 0.2):
                BR.append(rod(f"kb{sx}{s}{dx}", [cx + dx, 0.38, s * 0.05], [cx + dx, 0.38, s * 0.1], 0.03, BRASS, round=0))
    return module(W, H, D, [("Pearl", 0.5, 0.0, P), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Accent", 0.6, 0, AC), ("Glow", 0.2, 0, GL)])


# ------------------------------------------------------------ council double
def archcut(n, r, z0, z1, col="#222222"):
    return grp(n, [rod(n + "c", [0, 2.5, z0], [0, 2.5, z1], r, col, round=0), c(n + "b", [0, 1.25, (z0 + z1) / 2], [2 * r, 2.5, abs(z1 - z0)], col, round=0)], mode="sub")


def council():
    W, H, D = 3.0, 4.0, 0.8
    P, LF, CH, BR, AC, GL = [], [], [], [], [], []
    P += [c("body", [0, 2.0, 0], [3.0, 4.0, 0.5], PEARL, round=0),
          c("plinth", [0, 0.2, 0], [3.0, 0.4, 0.62], PEARL, round=0),
          c("band1", [0, 3.75, 0], [3.0, 0.1, 0.62], PEARL, round=0),
          c("band2", [0, 3.9, 0], [3.0, 0.2, 0.7], PEARL, round=0),
          grp("open", [rod("oc", [0, 2.5, -0.5], [0, 2.5, 0.5], 0.85, "#222222", round=0), c("ob", [0, 1.25, 0], [1.7, 2.5, 1.0], "#222222", round=0)], mode="sub")]
    BR.append(c("trim", [0, 3.8, 0], [3.0, 0.04, 0.66], BRASS, round=0))
    for s in (1, -1):
        P += [archcut(f"sa{s}", 1.15, s * 0.19, s * 0.5), archcut(f"sb{s}", 1.0, s * 0.13, s * 0.5),
              c(f"ban{s}", [0, 3.9, s * 0.35], [2.6, 0.08, 0.06], "#222222", mode="sub", round=0)]
        AC.append(c(f"bap{s}", [0, 3.9, s * 0.335], [2.6, 0.06, 0.04], BLUE, round=0))
        for z0, z1, md, col, nm in ((0.15, 0.5, "sub", "#222222", "gp"), (0.15, 0.185, "add", CYAN, "gg")):
            kids = [rod("o", [0, 2.5, s * z0], [0, 2.5, s * z1], 1.12, col, round=0), rod("i", [0, 2.5, s * z0 - 1], [0, 2.5, s * z1 + 1], 1.07, col, mode="sub", round=0),
                    c("cl", [0, 3.5, 0], [4, 2, 4], col, mode="intersect", round=0)]
            kids += [c("j", [1.095, 1.45, s * (z0 + z1) / 2], [0.05, 2.1, abs(z1 - z0)], col, round=0, mirror="x")]
            (P if md == "sub" else GL).append(grp(f"{nm}{s}", kids, **({"mode": "sub"} if md == "sub" else {})))
        # archivolt: chrome ring and jamb bars, brass keystone
        CH.append(grp(f"arv{s}", [rod("o", [0, 2.5, s * 0.12], [0, 2.5, s * 0.22], 1.0, CHROME, round=0), c("b", [0, 1.25, s * 0.17], [2.0, 2.5, 0.1], CHROME, round=0),
                                  rod("i", [0, 2.5, s * 0.12 - 1], [0, 2.5, s * 0.22 + 1], 0.86, CHROME, mode="sub", round=0),
                                  c("ib", [0, 1.25, 0], [1.72, 2.5, 1], CHROME, mode="sub", round=0)]))
        BR += [c(f"key{s}", [0, 3.43, s * 0.2], [0.26, 0.36, 0.14], BRASS, round=0.02),
               c(f"spr{s}", [0.93, 2.5, s * 0.2], [0.18, 0.2, 0.14], BRASS, round=0.02, mirror="x")]
        for sx in (1, -1):
            for k, (y, h) in enumerate(((1.0, 0.8), (1.95, 0.8))):
                P.append(c(f"jp{s}{sx}{k}", [sx * 1.33, y + 0.2, s * 0.25], [0.2, h, 0.1], "#222222", mode="sub", round=0))
                AC.append(c(f"jpa{s}{sx}{k}", [sx * 1.33, y + 0.2, s * 0.212], [0.17, h - 0.04, 0.04], BLUE, round=0))
                BR.append(c(f"jpb{s}{sx}{k}", [sx * 1.33, y + 0.2, s * 0.235], [0.1, 0.1, 0.04], BRASS, rotate=[0, 0, 45], round=0))
            P.append(c(f"sp{s}{sx}", [sx * 1.33, 3.1, s * 0.25], [0.2, 0.9, 0.1], "#222222", mode="sub", round=0))
            AC.append(c(f"spa{s}{sx}", [sx * 1.33, 3.1, s * 0.212], [0.17, 0.86, 0.04], BLUE, round=0))
            P.append(c(f"plr{s}{sx}", [sx * 1.33, 0.2, s * 0.31], [0.2, 0.2, 0.06], "#222222", mode="sub", round=0))
            AC.append(c(f"plp{s}{sx}", [sx * 1.33, 0.2, s * 0.29], [0.17, 0.17, 0.04], BLUE, round=0))
    # leaves
    for sx in (1,):
        kids = [c("lo", [0.4325, 1.25, 0], [0.835, 2.5, 0.2], LEAF, round=0), rod("lc", [0, 2.5, -0.1], [0, 2.5, 0.1], 0.85, LEAF, round=0),
                c("lk", [0.4575, 1.75, 0], [0.885, 3.5, 1], LEAF, mode="intersect", round=0)]
        LF.append(grp("leaf", kids, mirror="x"))
    for s in (1, -1):
        mx = {"mirror": "x"}
        for k, (y0, y1) in enumerate(((0.25, 1.0), (1.15, 1.95))):
            y, h = (y0 + y1) / 2, y1 - y0
            LF.append(c(f"pr{s}{k}", [0.43, y, s * 0.1], [0.6, h, 0.12], "#222222", mode="sub", round=0, **mx))
            AC.append(c(f"pa{s}{k}", [0.43, y, s * 0.05], [0.56, h - 0.04, 0.03], BLUE, round=0, **mx))
            if k == 0:
                BR.append(grp(f"dia{s}", [c("o", [0.43, y, s * 0.075], [0.4, 0.4, 0.05], BRASS, rotate=[0, 0, 45], round=0), c("i", [0.43, y, s * 0.075], [0.28, 0.28, 0.2], BRASS, rotate=[0, 0, 45], mode="sub", round=0)], **mx))
                BR.append(rod(f"boss{s}", [0.43, y, s * 0.05], [0.43, y, s * 0.095], 0.05, BRASS, round=0, **mx))
            else:
                BR += [c(f"fl{s}{i}", [0.43 + dx, y, s * 0.075], [0.06, h - 0.1, 0.05], BRASS, round=0.01, **mx) for i, dx in enumerate((-0.17, 0, 0.17))]
        LF.append(rod(f"mr{s}", [0.43, 2.7, s * 0.04], [0.43, 2.7, s * 0.2], 0.28, "#222222", mode="sub", round=0, **mx))
        LF.append(rod(f"mf{s}", [0.43, 2.7, s * 0.0], [0.43, 2.7, s * 0.045], 0.27, LEAF, round=0, **mx))
        AC.append(rod(f"ma{s}", [0.43, 2.7, s * 0.04], [0.43, 2.7, s * 0.065], 0.26, BLUE, round=0, **mx))
        BR.append(ringz(f"mrg{s}", 2.7, s * 0.06, s * 0.1, 0.26, 0.17, BRASS, x=0.43, **mx))
        BR.append(rod(f"mb{s}", [0.43, 2.7, s * 0.06], [0.43, 2.7, s * 0.105], 0.07, BRASS, round=0, **mx))
        BR += [rod(f"hd{s}", [0.12, 1.0, s * 0.2], [0.12, 1.9, s * 0.2], 0.03, BRASS, round=0, **mx)] + \
              [c(f"hb{s}{k}", [0.12, y, s * 0.145], [0.06, 0.08, 0.11], BRASS, round=0, **mx) for k, y in enumerate((1.05, 1.85))]
    return module(W, H, D, [("Pearl", 0.5, 0.0, P), ("Leaf", 0.5, 0.0, LF), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Accent", 0.6, 0, AC), ("Glow", 0.2, 0, GL)])


if __name__ == "__main__":
    for name, fn in (("door_iris_frame", iris), ("door_sliding_blast", blast), ("door_council_double", council)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
