"""Art deco stairs: grand flight, curved lobby stairs, ziggurat plinth. python tools/designs/stairs_grand_deco.py [grand curved zig]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
BASE = ROOT / "art_deco/architecture/stairs_balconies"
CREAM, CREAM2, MARB, BRASS, JADE, RED = "#ece0bf", "#dccb9c", "#3b3d4a", "#d4a43a", "#2f9a73", "#b8281e"
SX = {"x": 0, "y": 1, "z": 2}


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [round(v, 4) for v in at], "size": [round(v, 4) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}
    if rot:
        o["rotate"] = rot
    return o


def cyl(n, at, r, h, col, **k):
    return {"name": n, "brush": "cylinder", "at": [round(v, 4) for v in at], "size": [2 * r, h, 2 * r], "color": col, "blend": 0, "round": k.pop("round", 0.01), **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def fan_x(s, cx_face, cy, cz, n, ang, d, ln, wd, th, col, pre):
    """rays on a face whose normal is the x axis (x=cx_face), fan opening upward"""
    out = []
    for k in range(n):
        a = (k - (n - 1) / 2) * ang
        r = math.radians(a)
        out.append(c(f"{pre}{k}", [cx_face, cy + math.cos(r) * d, cz + math.sin(r) * d], [th, ln, wd], col, rot=[a, 0, 0], round=0.004))
    return out


def fan_z(zf, cx, cy, n, ang, d, ln, wd, th, col, pre):
    out = []
    for k in range(n):
        a = (k - (n - 1) / 2) * ang
        r = math.radians(a)
        out.append(c(f"{pre}{k}", [cx - math.sin(r) * d, cy + math.cos(r) * d, zf], [wd, ln, th], col, rot=[0, 0, a], round=0.004))
    return out


def lamp(pre, x, z, y0, S, ST, MT, AC, w=0.5):
    """chunky newel finial from y0: stepped stone, brass collar, jade lamp block, brass cap, stone tip"""
    ST += [c(pre + "s1", [x, y0 + 0.07, z], [w * 0.7, 0.14, w * 0.7], CREAM)]
    MT += [c(pre + "m1", [x, y0 + 0.165, z], [w * 0.84, 0.05, w * 0.84], BRASS)]
    AC += [c(pre + "j", [x, y0 + 0.29, z], [w * 0.5, 0.2, w * 0.5], JADE, round=0.012)]
    MT += [c(pre + "m2", [x, y0 + 0.43, z], [w * 0.7, 0.08, w * 0.7], BRASS)]
    ST += [c(pre + "s2", [x, y0 + 0.52, z], [w * 0.36, 0.1, w * 0.36], CREAM)]
    MT += [c(pre + "m3", [x, y0 + 0.59, z], [w * 0.2, 0.05, w * 0.2], BRASS)]


# ------------------------------------------------------------ grand flight
def grand():
    N, R, T, HW, CW = 10, 0.15, 0.3, 1.1, 1.5
    zf = 1.5
    ST, MB, MT, AC = [], [], [], []
    for i in range(N):
        yt, z0 = (i + 1) * R, zf - i * T
        ST.append(c(f"blk{i}", [0, (yt - 0.03) / 2, (z0 - 1.5) / 2 - 0.0 - 0.0 + 0.0], [2 * HW, yt - 0.03, z0 + 1.5 - 0.04], CREAM, round=0))
        MB.append(c(f"tr{i}", [0, yt - 0.02, z0 - T / 2 + 0.01], [2 * HW + 0.04, 0.04, T + 0.02], MARB, round=0.004))
        MT.append(c(f"ns{i}", [0, yt - 0.005, z0 - 0.03], [2 * HW + 0.06, 0.035, 0.07], BRASS, round=0.004))
        AC.append(c(f"jr{i}", [0, yt + 0.002, z0 - T / 2 - 0.02], [0.44, 0.012, T - 0.12], JADE, round=0))
        for s in (-1, 1):
            top = yt + 0.3
            xm = s * (HW + CW) / 2
            ST.append(c(f"ch{s}{i}", [xm, top / 2, z0 - T / 2], [CW - HW, top, T], CREAM, round=0.006))
            MB.append(c(f"cp{s}{i}", [s * (HW + CW) / 2, top + 0.025, z0 - T / 2], [CW - HW + 0.08, 0.07, T + 0.0], MARB, round=0.006))
            MT.append(c(f"cb{s}{i}", [s * (CW + 0.012), top - 0.1, z0 - T / 2], [0.03, 0.05, T], BRASS, round=0))
    for s in (-1, 1):
        xf = s * CW
        # sunburst fan in a recess on each outer cheek
        ST.append(c(f"rc{s}", [xf, 0.55, 0], [0.1, 0.62, 1.1], CREAM2, mode="sub", round=0))
        MT += fan_x(s, xf, 0.28, 0, 5, 36, 0.27, 0.5, 0.08, 0.075, BRASS, f"fn{s}")
        AC.append(cyl(f"fh{s}", [xf, 0.28, 0], 0.15, 0.09, JADE, axis="x", round=0.004) if False else {"name": f"fh{s}", "brush": "cylinder", "from": [xf - 0.05, 0.28, 0], "to": [xf + 0.03, 0.28, 0], "radius": 0.15, "color": JADE, "blend": 0, "round": 0.004})
        # newels: foot and head
        for nm, z, y0, hgt in (("f", 1.28, 0, 1.0), ("h", -1.28, 1.8 + 0.06, 0.4)):
            x = s * 1.3
            ST.append(c(f"nw{nm}{s}", [x, y0 + hgt / 2, z], [0.5, hgt, 0.5], CREAM, round=0.01))
            MT.append(c(f"nb{nm}{s}", [x, y0 + hgt * 0.5, z], [0.57, 0.05, 0.57], BRASS))
            MT.append(c(f"nc{nm}{s}", [x, y0 + hgt + 0.03, z], [0.6, 0.06, 0.6], BRASS))
            lamp(f"nl{nm}{s}", x, z, y0 + hgt + 0.06, 0, ST, MT, AC)
            AC.append(c(f"nj{nm}{s}", [x - s * 0.2 if False else x, y0 + hgt * 0.25, z + (0.255 if z > 0 else -0.255)], [0.18, hgt * 0.3, 0.03], JADE, round=0))
        # side pilaster ribs
        for zz in (0.9, -0.9):
            ST.append(c(f"pl{s}{zz}", [xf + s * 0.04, 0.5, zz], [0.08, 0.4, 0.22], CREAM, round=0.004)) if False else None
    # back: recess with big sunburst, flanking pilasters
    ST.append(c("bk", [0, 0.8, -1.5], [1.9, 1.1, 0.1], CREAM2, mode="sub", round=0))
    MT += fan_z(-1.5, 0, 0.3, 7, 25, 0.45, 0.6, 0.1, 0.075, BRASS, "bf")
    AC.append({"name": "bfh", "brush": "cylinder", "from": [0, 0.3, -1.54], "to": [0, 0.3, -1.45], "radius": 0.2, "color": JADE, "blend": 0, "round": 0.004})
    for s in (-1, 1):
        ST.append(c(f"bp{s}", [s * 1.15, 0.9, -1.55], [0.26, 1.8, 0.1], CREAM, round=0.006))
        MT.append(c(f"bq{s}", [s * 1.15, 1.83, -1.55], [0.32, 0.06, 0.16], BRASS))
        AC.append(c(f"bj{s}", [s * 1.15, 0.9, -1.61], [0.1, 1.2, 0.03], JADE, round=0))
    return {"layers": [L("Marble", MB, 0.2), L("Stone", ST, 0.75), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


# ------------------------------------------------------------ curved lobby stairs
CX, CZ = -1.7, -1.7


def sector(n, a0, a1, r0, r1, y0, y1, col, **k):
    """annular wedge of angle a0..a1 (deg, 0 = +Z, rising toward +X) around the hub"""
    da = a1 - a0
    rd = math.radians(da)
    h = y1 - y0
    kids = [
        {"name": n + "o", "brush": "cylinder", "at": [0, (y0 + y1) / 2, 0], "size": [2 * r1, h, 2 * r1], "color": col, "blend": 0, "round": 0},
        {"name": n + "i", "brush": "cylinder", "at": [0, (y0 + y1) / 2, 0], "size": [2 * r0, h + 0.2, 2 * r0], "color": col, "blend": 0, "round": 0, "mode": "sub"},
        c(n + "h1", [5, 0, 5], [10, 20, 10], col, mode="intersect", round=0),
        c(n + "h2", [-5 * math.cos(rd), 0, 5 * math.sin(rd)], [10, 20, 10], col, rot=[0, da, 0], mode="intersect", round=0),
    ]
    return {"name": n, "at": [CX, 0, CZ], "rotate": [0, a0, 0], "blend": 0, "children": kids}


def curved():
    N, R = 12, 0.15
    da = 90 / N
    r0, r1 = 0.5, 3.95
    ST, MB, MT, AC = [], [], [], []
    for i in range(N):
        a0, a1 = i * da, (i + 1) * da
        yt = (i + 1) * R
        ST.append(sector(f"st{i}", a0, a1, r0, 3.5, 0, yt - 0.03, CREAM))
        MB.append(sector(f"mt{i}", a0, a1, r0, 3.5, yt - 0.04, yt - 0.0, MARB))
        MT.append(sector(f"nz{i}", a0 - 0.0, a0 + da * 0.2, r0 + 0.02, 3.5, yt - 0.03, yt + 0.012, BRASS))
        # balustrade block: thick, stone, marble cap
        top = yt + 0.4
        ST.append(sector(f"bal{i}", a0, a1, 3.45, 3.9, 0, top, CREAM))
        MB.append(sector(f"bc{i}", a0, a1, 3.4, 3.95, top - 0.01, top + 0.07, MARB))
        MT.append(sector(f"bb{i}", a0, a1, 3.455, 3.915, top - 0.17, top - 0.1, BRASS))
        if i % 2 == 0:
            ST.append(sector(f"pil{i}", a0 + da * 0.2, a1 - da * 0.2, 3.9, 3.98, 0, top - 0.04, CREAM))
            AC.append(sector(f"pj{i}", a0 + da * 0.35, a1 - da * 0.35, 3.97, 4.0, 0.12, top - 0.2, JADE))
    # hub newel: round post with brass rings, stepped finial
    top = 2.6
    ST.append(cyl("hub", [CX, top / 2, CZ], 0.5, top, CREAM, round=0.01))
    for k, y in enumerate((0.02, 1.0, 2.3)):
        MT.append(cyl(f"hr{k}", [CX, y + 0.04, CZ], 0.54, 0.08, BRASS, round=0.005))
    AC.append(cyl("hj", [CX, 1.6, CZ], 0.52, 0.5, JADE, round=0.008))
    MT.append(cyl("hc", [CX, top + 0.04, CZ], 0.55, 0.08, BRASS, round=0.005))
    ST.append(cyl("hs", [CX, top + 0.15, CZ], 0.38, 0.14, CREAM, round=0.005))
    MT.append(cyl("hm", [CX, top + 0.25, CZ], 0.46, 0.06, BRASS, round=0.004))
    AC.append({"name": "hl", "brush": "sphere", "at": [CX, top + 0.45, CZ], "size": [0.44, 0.44, 0.44], "color": JADE, "blend": 0})
    MT.append(cyl("ht", [CX, top + 0.72, CZ], 0.12, 0.08, BRASS, round=0.004))
    # end faces: top end (z = CZ plane, facing -Z) and foot end (x = CX plane, facing -X)
    ST.append(c("be", [CX + 2.0, 0.85, CZ - 0.04], [2.2, 1.2, 0.1], CREAM, round=0.004)) if False else None
    ST.append(c("er", [CX + 2.0, 0.9, CZ], [2.4, 1.1, 0.1], CREAM2, mode="sub", round=0))
    MT += fan_z(CZ - 0.0, CX + 2.0, 0.28, 7, 24, 0.4, 0.55, 0.1, 0.07, BRASS, "ef")
    AC.append({"name": "efh", "brush": "cylinder", "from": [CX + 2.0, 0.28, CZ - 0.04], "to": [CX + 2.0, 0.28, CZ + 0.04], "radius": 0.18, "color": JADE, "blend": 0, "round": 0.004})
    for lst in (ST, MB, MT, AC):
        lst.append(c("clip", [-0.025, 1.7, -0.025], [4.45, 3.6, 4.45], "#888888", mode="intersect", round=0))
    return {"layers": [L("Stone", ST, 0.75), L("Marble", MB, 0.2), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


# ------------------------------------------------------------ ziggurat plinth
def zig():
    ST, MB, MT, AC = [], [], [], []
    W = [4.0, 3.2, 2.4, 1.6]
    H = 0.3
    for i, w in enumerate(W):
        y1 = (i + 1) * H
        top = y1 - (0.04 if i == 3 else 0)
        ST.append(c(f"t{i}", [0, top / 2, 0], [w, top, w], CREAM, round=0.01))
        # corner buttress blocks with brass caps and chunky relief on every side
        if i < 3:
            nw = (w - W[i + 1]) / 2 + 0.0
            ww = w - 0.1
            # brass inlay frame on the tread, 0.18 in from the edge
            e = w / 2 - 0.2
            iw = 2 * e
            for s in (-1, 1):
                MT.append(c(f"in{i}x{s}", [0, y1 + 0.0, s * e], [iw + 0.08, 0.02, 0.05], BRASS, round=0))
                MT.append(c(f"in{i}z{s}", [s * e, y1 + 0.0, 0], [0.05, 0.02, iw - 0.08], BRASS, round=0))
            for sx in (-1, 1):
                for sz in (-1, 1):
                    q = w / 2 - 0.2
                    ST.append(c(f"cb{i}{sx}{sz}", [sx * q, y1 + 0.045, sz * q], [0.3, 0.09, 0.3], CREAM, round=0.008))
                    MT.append(c(f"cbc{i}{sx}{sz}", [sx * q, y1 + 0.095, sz * q], [0.2, 0.02, 0.2], BRASS, round=0))
        # jade raised panel centred on each riser, on all four sides
        pw = 0.9 if i else 1.1
        for s in (-1, 1):
            AC.append(c(f"rj{i}z{s}", [0, H * i + H / 2 - 0.02 if i else H / 2, s * (w / 2 + 0.012)], [pw, H - 0.1, 0.03], JADE, round=0.004))
            AC.append(c(f"rj{i}x{s}", [s * (w / 2 + 0.012), H * i + H / 2 - 0.02 if i else H / 2, 0], [0.03, H - 0.1, pw], JADE, round=0.004))
            # brass cap line along the riser top
        for s in (-1, 1):
            MT.append(c(f"rb{i}z{s}", [0, y1 - 0.05, s * (w / 2 + 0.01)], [w - 0.1, 0.045, 0.03], BRASS, round=0))
            MT.append(c(f"rb{i}x{s}", [s * (w / 2 + 0.01), y1 - 0.05, 0], [0.03, 0.045, w - 0.1], BRASS, round=0))
    # black marble slab on top with brass sunburst
    yt = 4 * H
    MB.append(c("slab", [0, yt - 0.02, 0], [1.6, 0.04, 1.6], MARB, round=0.004))
    for k in range(8):
        a = k * 45 + 22.5
        r = math.radians(a)
        MT.append(c(f"ray{k}", [math.sin(r) * 0.46, yt + 0.008, math.cos(r) * 0.46], [0.09, 0.016, 0.5], BRASS, rot=[0, a, 0] if False else [0, a - 90 + 90, 0], round=0))
    AC.append(cyl("jd", [0, yt + 0.01, 0], 0.23, 0.03, JADE, round=0.003))
    MT.append({"name": "ring", "at": [0, 0, 0], "blend": 0, "children": [cyl("ro", [0, yt + 0.008, 0], 0.27, 0.018, BRASS, round=0), cyl("ri", [0, yt + 0.008, 0], 0.235, 0.1, BRASS, round=0, mode="sub")]})
    for sx in (-1, 1):
        for sz in (-1, 1):
            AC.append(c(f"cj{sx}{sz}", [sx * 0.63, yt + 0.008, sz * 0.63], [0.2, 0.016, 0.2], RED, round=0))
    # stepped back and sides: recessed notch bands
    for i, w in enumerate(W):
        for s in (-1, 1):
            ST.append(c(f"nb{i}z{s}", [0, 0.06 + i * H, s * w / 2], [w * 0.7, 0.04, 0.05], CREAM2, mode="sub", round=0))
            ST.append(c(f"nb{i}x{s}", [s * w / 2, 0.06 + i * H, 0], [0.05, 0.04, w * 0.7], CREAM2, mode="sub", round=0))
    return {"layers": [L("Stone", ST, 0.75), L("Marble", MB, 0.2), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


T = {"grand": ("stairs_grand_deco", grand), "curved": ("stairs_curved_lobby", curved), "zig": ("stairs_ziggurat_plinth", zig)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
