"""Art deco street: station canopy, cinema marquee, tiered fountain. python tools/designs/street_station_canopy.py [canopy marquee fountain]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
BASE = ROOT / "art_deco/architecture/street"
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME, GLASS = "#ece0bf", "#d6c391", "#3b3d4a", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc", "#fff3c4"


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [round(v, 4) for v in at], "size": [round(v, 4) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}
    if rot:
        o["rotate"] = rot
    return o


def cyl(n, a, b, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": col, "blend": 0, "round": k.pop("round", 0.006), **k}


def ball(n, at, r, col):
    return {"name": n, "brush": "sphere", "at": [round(v, 4) for v in at], "size": [2 * r] * 3, "color": col, "blend": 0, "round": 0}


def lathe(n, y0, pts, col, **k):
    mid = (pts[0][1] + pts[-1][1]) / 2
    return {"name": n, "brush": "lathe", "at": [0, round(y0 + mid, 4), 0], "color": col, "blend": 0, "round": 0,
            "profile": [[round(r, 4), round(h - mid, 4)] for r, h in pts], **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def fan(n, cx, cy, z, k, ang, d, ln, wd, th, col=BRASS):
    """solid sunburst: k thick rays on a +z face, plus caller adds a hub"""
    out = []
    for i in range(k):
        a = (i - (k - 1) / 2) * ang
        r = math.radians(a)
        out.append(c(f"{n}{i}", [cx - math.sin(r) * d, cy + math.cos(r) * d, z], [wd, ln, th], col, rot=[0, 0, a], round=0.01))
    return out


def chevrons(n, cx, y0, w, cnt, gap, bar, th, z, col=BRASS):
    out = []
    for i in range(cnt):
        for s in (-1, 1):
            ln = w / 2 / math.cos(math.radians(30)) + 0.02
            out.append(c(f"{n}{i}{s}", [cx + s * w / 4, y0 + i * gap + w / 4 * math.tan(math.radians(30)), z], [ln, bar, th], col, rot=[0, 0, -30 * s], round=0.01))
    return out


def fluted_column(n, x, z, y0, y1, w, ST, MB, MT, AC):
    MB.append(c(n + "pl", [x, y0 + 0.15, z], [w + 0.35, 0.3, w + 0.35], MARB, round=0.01))
    MT.append(c(n + "pb", [x, y0 + 0.33, z], [w + 0.2, 0.06, w + 0.2], BRASS))
    ST.append(c(n + "sh", [x, (y0 + y1) / 2, z], [w, y1 - y0 - 0.7, w], CREAM, round=0.01))
    yc = (y0 + 0.36 + y1 - 0.34) / 2
    hh = y1 - y0 - 0.9
    for i in range(3):  # three raised ribs per face
        o = (i - 1) * w * 0.3
        for s in (-1, 1):
            ST.append(c(f"{n}rz{i}{s}", [x + o, yc, z + s * (w / 2 + 0.03)], [0.13, hh, 0.07], CREAM2, round=0.02))
            ST.append(c(f"{n}rx{i}{s}", [x + s * (w / 2 + 0.03), yc, z + o], [0.07, hh, 0.13], CREAM2, round=0.02))
    MT.append(c(n + "cl", [x, y1 - 0.38, z], [w + 0.1, 0.07, w + 0.1], BRASS))
    ST.append(c(n + "c1", [x, y1 - 0.24, z], [w + 0.2, 0.2, w + 0.2], CREAM))
    MB.append(c(n + "c2", [x, y1 - 0.07, z], [w + 0.4, 0.14, w + 0.4], MARB, round=0.008))
    AC.append(c(n + "jd", [x, y1 - 0.24, z + w / 2 + 0.13], [0.12, 0.12, 0.03], JADE, rot=[0, 0, 45], round=0))


def canopy():
    ST, MT, AC, MB = [], [], [], []
    ST.append(c("floor", [0, 0.06, 0], [5.0, 0.12, 3.0], CREAM2, round=0.01))
    MB.append(c("step", [0, 0.14, 1.35], [4.2, 0.04, 0.3], MARB, round=0.004))
    # back wall with pilasters, sunburst panel
    ST.append(c("wall", [0, 1.62, -1.25], [5.0, 3.0, 0.5], CREAM, round=0.01))
    for i in range(-2, 3):
        ST.append(c(f"pil{i}", [i * 0.95, 1.55, -0.94], [0.4, 2.7, 0.14], CREAM2, round=0.015))
        MB.append(c(f"pilb{i}", [i * 0.95, 0.26, -0.92], [0.5, 0.28, 0.2], MARB))
        MT.append(c(f"pilc{i}", [i * 0.95, 2.93, -0.92], [0.5, 0.08, 0.2], BRASS))
    AC.append(c("ban", [0, 1.55, -0.9], [1.5, 2.0, 0.05], JADE, round=0.01))
    MT.append(c("banf", [0, 1.55, -0.87], [1.62, 2.12, 0.02], BRASS, round=0.004))
    AC.append(c("ban2", [0, 1.55, -0.85], [1.4, 1.9, 0.04], JADE, round=0.01))
    MT += fan("bf", 0, 0.75, -0.8, 9, 20, 0.35, 0.95, 0.16, 0.08)
    AC.append(cyl("bh", [0, 0.75, -0.84], [0, 0.75, -0.7], 0.2, RED))
    MT.append(cyl("bh2", [0, 0.75, -0.7], [0, 0.75, -0.66], 0.12, BRASS))
    # two fluted front columns
    for s, nm in ((-1, "L"), (1, "R")):
        fluted_column(nm, s * 2.0, 1.1, 0.12, 2.9, 0.62, ST, MB, MT, AC)
    # roof: beam, stepped slab, chevron fascia, brass sign band
    ST.append(c("beam", [0, 2.68, 1.1], [4.0, 0.44, 0.62], CREAM, round=0.01))
    MT.append(c("band", [0, 2.68, 1.46], [3.2, 0.34, 0.1], BRASS, round=0.006))
    for i in range(5):
        AC.append(c(f"bd{i}", [(i - 2) * 0.62, 2.68, 1.53], [0.2, 0.2, 0.05], JADE, rot=[0, 0, 45], round=0))
    ST.append(c("slab", [0, 3.07, 0], [5.0, 0.34, 3.0], CREAM, round=0.012))
    MB.append(c("slabk", [0, 2.93, 0], [5.1, 0.06, 3.1], MARB, round=0.006))
    ST.append(c("slab2", [0, 3.35, 0], [4.5, 0.22, 2.5], CREAM, round=0.012))
    MT.append(c("kerb", [0, 3.48, 0], [4.7, 0.05, 2.7], BRASS, round=0.004))
    AC.append(c("rof", [0, 3.52, 0], [3.8, 0.04, 1.8], JADE, round=0.004))
    ST.append(c("rofb", [0, 3.54, 0], [2.0, 0.08, 1.0], CREAM2, round=0.01))
    # chevrons on front and both sides, red lacquer inset strip
    AC.append(c("rs", [0, 3.07, 1.51], [4.7, 0.12, 0.03], RED, round=0))
    MT += chevrons("cf", -1.8, 2.97, 0.7, 1, 0, 0.08, 0.04, 1.51)
    for i in range(7):
        MT += chevrons(f"cv{i}", -2.1 + i * 0.7, 3.0, 0.62, 1, 0, 0.07, 0.035, 1.52)
    for sx in (-1, 1):
        for i in range(4):
            MT += [dict(o, at=[sx * 2.52, o["at"][1], o["at"][2]], rotate=[0, 90, o["rotate"][2]] if False else o["rotate"]) for o in []]
        AC.append(c(f"sid{sx}", [sx * 2.51, 3.07, 0], [0.03, 0.12, 2.7], RED, round=0))
        for i in range(5):
            MT.append(c(f"sd{sx}{i}", [sx * 2.52, 3.07, -1.1 + i * 0.55], [0.04, 0.2, 0.2], BRASS, rot=[45, 0, 0], round=0))
    # underside coffer: brass frame, jade panels, red hub, sunburst
    MT.append(c("uf", [0, 2.88, 0], [4.2, 0.05, 2.4], BRASS, round=0.004))
    AC.append(c("uj", [0, 2.86, 0], [3.9, 0.04, 2.1], JADE, round=0))
    ST.append(c("ur", [0, 2.84, 0], [2.8, 0.05, 1.3], CREAM2, round=0.006))
    AC.append(c("ured", [0, 2.82, 0], [1.4, 0.05, 0.7], RED, round=0.004))
    MT.append(c("ub", [0, 2.8, 0], [0.6, 0.05, 0.3], BRASS, round=0.004))
    # roof sunburst fan at the front of the top
    MT += fan("rf", 0, 3.56, 0.9, 9, 20, 0.0, 0.55, 0.2, 0.1)
    AC.append(cyl("rfh", [0, 3.58, 0.88], [0, 3.58, 0.98], 0.17, RED))
    return {"layers": [L("Stone", ST + MB, 0.7), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


def marquee():
    ST, MT, AC, PL = [], [], [], []
    ST.append(c("plate", [0, 0.75, -0.65], [4.0, 1.5, 0.2], CREAM, round=0.01))
    ST.append(c("body", [0, 0.62, 0.1], [3.8, 0.9, 1.3], CREAM, round=0.01))
    MT.append(c("belt", [0, 0.2, 0.1], [3.9, 0.06, 1.4], BRASS, round=0.004))
    ST.append(c("t1", [0, 1.2, 0.1], [3.9, 0.14, 1.4], CREAM2, round=0.01))
    ST.append(c("t2", [0, 1.34, 0.1], [3.5, 0.14, 1.2], CREAM, round=0.01))
    ST.append(c("t3", [0, 1.46, 0.1], [3.0, 0.1, 1.0], CREAM2, round=0.01))
    MT.append(c("tk", [0, 1.28, 0.1], [3.96, 0.04, 1.46], BRASS, round=0.004))
    # front sign
    zf = 0.75
    MT.append(c("fr", [0, 0.68, zf], [3.0, 0.72, 0.06], BRASS, round=0.008))
    AC.append(c("rp", [0, 0.68, zf + 0.04], [2.8, 0.54, 0.05], RED, round=0.006))
    ST.append(c("rpd", [0, 0.68, zf + 0.075], [1.6, 0.12, 0.03], CREAM, round=0))
    for k in range(5):  # abstract diamond marks on the red panel
        AC.append(c(f"dm{k}", [(k - 2) * 0.5, 0.68, zf + 0.1], [0.14, 0.14, 0.03], JADE if k % 2 == 0 else BRASS, rot=[0, 0, 45], round=0) if False else
                  c(f"dm{k}", [(k - 2) * 0.5, 0.68, zf + 0.1], [0.14, 0.14, 0.03], BRASS, rot=[0, 0, 45], round=0))
    for sx in (-1, 1):  # brass sunburst ends on jade hubs
        cx = sx * 1.7
        AC.append(c(f"eb{sx}", [cx, 0.68, zf - 0.02], [0.78, 0.78, 0.1], JADE, round=0.01))
        MT += fan(f"ef{sx}", cx, 0.68, zf + 0.08, 7, 24, 0.12, 0.3, 0.1, 0.07)
        MT.append(cyl(f"eh{sx}", [cx, 0.68, zf + 0.04], [cx, 0.68, zf + 0.12], 0.13, BRASS))
        AC.append(cyl(f"ej{sx}", [cx, 0.68, zf + 0.12], [cx, 0.68, zf + 0.16], 0.07, RED))
        # side faces: sunburst on cream
        for i in range(5):
            MT.append(c(f"sf{sx}{i}", [sx * 1.93, 0.62, -0.2 + i * 0.0], [0.05, 0.12, 0.12], BRASS, round=0) if False else
                      c(f"sf{sx}{i}", [sx * 1.93, 0.5 + 0.0, 0.1 + (i - 2) * 0.24], [0.06, 0.7 if i != 2 else 0.8, 0.14], BRASS, round=0.01))
        AC.append(c(f"sj{sx}", [sx * 1.93, 0.72, 0.1], [0.07, 0.22, 0.5], JADE, round=0.01))
    # bulb bosses along frame edges
    for k in range(13):
        x = (k - 6) * 0.215
        PL.append(ball(f"bt{k}", [x, 1.07, zf + 0.04], 0.06, GLASS))
        PL.append(ball(f"bb{k}", [x, 0.29, zf + 0.04], 0.06, GLASS))
    for k in range(7):  # bulbs on the top step front
        PL.append(ball(f"bs{k}", [(k - 3) * 0.5, 1.27, 0.84], 0.06, GLASS))
    # underside: brass frame, jade, red hub, plastic bulbs
    MT.append(c("uf", [0, 0.14, 0.1], [3.6, 0.05, 1.2], BRASS, round=0.004))
    AC.append(c("uj", [0, 0.12, 0.1], [3.3, 0.04, 0.95], JADE, round=0))
    AC.append(c("ur", [0, 0.1, 0.1], [1.4, 0.04, 0.5], RED, round=0))
    for k in range(5):
        PL.append(ball(f"ub{k}", [(k - 2) * 0.5, 0.09, 0.1], 0.07, GLASS))
    # top: jade inset and brass fan
    AC.append(c("tj", [0, 1.52, 0.1], [2.2, 0.04, 0.6], JADE, round=0))
    MT += fan("tf", 0, 1.52, 0.1, 7, 22, 0.0, 0.3, 0.12, 0.1) if False else []
    return {"layers": [L("Stone", ST, 0.7), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4), L("Plastic", PL, 0.1)]}


def fountain():
    MB, ST, AC = [], [], []
    MB.append(lathe("foot", 0, [(1.75, 0), (1.75, 0.18), (1.7, 0.2)], MARB))
    rim = {"name": "rim", "at": [0, 0, 0], "blend": 0, "children": [
        cyl("ro", [0, 0.18, 0], [0, 0.72, 0], 1.7, MARB), cyl("ri", [0, 0.3, 0], [0, 0.9, 0], 1.38, MARB, mode="sub")]}
    MB.append(rim)
    MT0 = [cyl("bandb", [0, 0.4, 0], [0, 0.46, 0], 1.73, BRASS, round=0.004), cyl("bandj", [0, 0.2, 0], [0, 0.26, 0], 1.76, JADE, round=0.004)]
    for i in range(16):
        a = math.radians(22.5 * i + 11.25)
        ST.append(c(f"pn{i}", [math.sin(a) * 1.72, 0.32, math.cos(a) * 1.72], [0.36, 0.3, 0.1], CREAM, rot=[0, math.degrees(a), 0], round=0.01))
        MT0.append(c(f"pd{i}", [math.sin(a) * 1.76, 0.32, math.cos(a) * 1.76], [0.1, 0.18, 0.04], BRASS, rot=[0, math.degrees(a), 45], round=0))
    ST += MT0
    ST.append(cyl("cap", [0, 0.72, 0], [0, 0.78, 0], 1.62, CREAM2))
    ST.append(cyl("cap2", [0, 0.78, 0], [0, 0.82, 0], 1.55, CREAM) if False else cyl("cap2", [0, 0.7, 0], [0, 0.74, 0], 1.74, CREAM))
    AC.append(lathe("water", 0.3, [(1.4, 0), (1.4, 0.38), (1.1, 0.5), (0.5, 0.6), (0.0, 0.64)], JADE))
    # scalloped rim bumps (solid, big)
    for i in range(16):
        a = math.radians(22.5 * i)
        ST.append(ball(f"sc{i}", [math.sin(a) * 1.55, 0.78, math.cos(a) * 1.55], 0.15, CREAM))
    # fluted pedestal
    ST.append(cyl("pd", [0, 0.6, 0], [0, 1.15, 0], 0.4, CREAM, round=0.01))
    for i in range(8):
        a = math.radians(45 * i)
        ST.append(cyl(f"pr{i}", [math.sin(a) * 0.41, 0.7, math.cos(a) * 0.41], [math.sin(a) * 0.41, 1.1, math.cos(a) * 0.41], 0.07, CREAM2, round=0.01))
    MB.append(cyl("pb", [0, 0.62, 0], [0, 0.72, 0], 0.55, MARB))
    # tier 1 bowl
    ST.append(lathe("b1", 1.1, [(0.4, 0), (0.95, 0.05), (1.1, 0.14), (1.1, 0.24), (0.95, 0.3)], CREAM, round=0))
    AC.append(lathe("w1", 1.3, [(0.95, 0), (0.9, 0.08), (0.5, 0.17), (0.0, 0.2)], JADE))
    MT = [cyl("b1k", [0, 1.22, 0], [0, 1.27, 0], 1.15, BRASS)]
    for i in range(12):
        a = math.radians(30 * i)
        ST.append(ball(f"s1{i}", [math.sin(a) * 1.0, 1.32, math.cos(a) * 1.0], 0.12, CREAM2))
    # pedestal 2, tier 2
    ST.append(cyl("pd2", [0, 1.4, 0], [0, 1.78, 0], 0.22, CREAM))
    MB.append(cyl("pb2", [0, 1.44, 0], [0, 1.52, 0], 0.32, MARB))
    ST.append(lathe("b2", 1.75, [(0.22, 0), (0.55, 0.04), (0.65, 0.12), (0.65, 0.2), (0.55, 0.24)], CREAM, round=0))
    AC.append(lathe("w2", 1.92, [(0.55, 0), (0.5, 0.06), (0.25, 0.12), (0.0, 0.14)], JADE))
    for i in range(8):
        a = math.radians(45 * i)
        ST.append(ball(f"s2{i}", [math.sin(a) * 0.58, 1.98, math.cos(a) * 0.58], 0.1, CREAM2))
    # finial
    ST.append(cyl("pd3", [0, 1.95, 0], [0, 2.2, 0], 0.13, CREAM))
    MT.append(cyl("fc", [0, 2.18, 0], [0, 2.24, 0], 0.2, BRASS))
    MT.append(lathe("fin", 2.24, [(0.17, 0), (0.15, 0.12), (0.08, 0.28), (0.0, 0.4)], BRASS))
    AC.append(ball("fj", [0, 2.3, 0], 0.1, RED))
    return {"layers": [L("Marble", MB, 0.2), L("Stone", ST + MT, 0.6), L("Accent", AC, 0.4)]}


T = {"canopy": ("street_station_canopy", canopy), "marquee": ("street_cinema_marquee", marquee), "fountain": ("street_tiered_fountain", fountain)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
