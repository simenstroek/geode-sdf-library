"""Art deco roofs: stepped crown, spire finial, setback corner. python tools/designs/roof_stepped_crown.py [crown spire corner]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
BASE = ROOT / "art_deco/architecture/roofs"
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME = "#ece0bf", "#d6c391", "#3b3d4a", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc"


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [round(v, 4) for v in at], "size": [round(v, 4) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}
    if rot:
        o["rotate"] = rot
    return o


def lathe(n, y0, pts, col, x=0, z=0, **k):
    mid = (pts[0][1] + pts[-1][1]) / 2
    return {"name": n, "brush": "lathe", "at": [x, round(y0 + mid, 4), z], "color": col, "blend": 0, "round": 0,
            "profile": [[round(r, 4), round(h - mid, 4)] for r, h in pts], **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def faces(pre, kids):
    """kids drawn for the +z face; repeat on all four faces"""
    return [{"name": f"{pre}{k}", "at": [0, 0, 0], "rotate": [0, 90 * k, 0], "blend": 0, "children": kids} for k in range(4)]


def sunburst(zf, cx, cy, n, ang, d, ln, wd, th, pre):
    out = []
    for k in range(n):
        a = (k - (n - 1) / 2) * ang
        r = math.radians(a)
        out.append(c(f"{pre}{k}", [cx - math.sin(r) * d, cy + math.cos(r) * d, zf], [wd, ln, th], BRASS, rot=[0, 0, a], round=0.004))
    return out


def chevrons(zf, cx, y0, w, n, gap, bar, th, col, pre):
    """n nested V chevrons (apex up) of half-width w/2 on a +z face at z=zf"""
    out = []
    for i in range(n):
        for s in (-1, 1):
            a = 35 * s
            ln = w / 2 / math.cos(math.radians(35)) + 0.02
            out.append(c(f"{pre}{i}{s}", [cx + s * w / 4, y0 + i * gap + w / 4 * math.tan(math.radians(35)), zf], [ln, bar, th], col, rot=[0, 0, -a], round=0.004))
    return out


def crown():
    ST, MB, MT, AC = [], [], [], []
    MB.append(c("plinth", [0, 0.15, 0], [4.0, 0.3, 4.0], MARB, round=0.01))
    tiers = [(3.8, 1.3), (3.0, 1.1), (2.2, 0.95), (1.4, 0.7)]
    y = 0.3
    for i, (w, h) in enumerate(tiers):
        ST.append(c(f"t{i}", [0, y + h / 2, 0], [w, h, w], CREAM, round=0.01))
        MB.append(c(f"cp{i}", [0, y + h + 0.03, 0], [w + 0.1, 0.07, w + 0.1], MARB, round=0.006))
        MT.append(c(f"bb{i}", [0, y + h - 0.12, 0], [w + 0.07, 0.06, w + 0.07], BRASS, round=0.004))
        # fluting: raised ribs on every face + black marble corner piers
        nr = max(3, int(w / 0.5))
        ribs = []
        for r in range(nr):
            x = (r - (nr - 1) / 2) * (w - 0.7) / max(nr - 1, 1)
            ribs.append(c(f"rb{i}_{r}", [x, y + h / 2 - 0.05, w / 2 + 0.03], [0.14, h - 0.35, 0.07], CREAM2, round=0.02))
        ST += faces(f"fl{i}_", ribs)
        for sx in (-1, 1):
            for sz in (-1, 1):
                MB.append(c(f"pi{i}{sx}{sz}", [sx * (w / 2 - 0.1), y + h / 2 - 0.05, sz * (w / 2 - 0.1)], [0.24, h - 0.15, 0.24], MARB, round=0.01))
        y += h
    # sunburst on the base tier faces
    MT += faces("sb", sunburst(1.9 + 0.02, 0, 0.55, 7, 24, 0.3, 0.55, 0.12, 0.06, "r"))
    AC += faces("sh", [{"name": "hub", "brush": "cylinder", "from": [0, 0.55, 1.9], "to": [0, 0.55, 1.98], "radius": 0.22, "color": JADE, "blend": 0, "round": 0.004}])
    # jade roof slab, brass kerb, red lacquer block, chrome ball
    AC.append(c("slab", [0, y + 0.12, 0], [1.7, 0.24, 1.7], JADE, round=0.01))
    MT.append(c("kerb", [0, y + 0.27, 0], [1.5, 0.06, 1.5], BRASS, round=0.004))
    AC.append(c("lac", [0, y + 0.38, 0], [0.9, 0.18, 0.9], RED, round=0.01))
    MT.append(lathe("fin", y + 0.47, [(0.28, 0), (0.22, 0.12), (0.12, 0.35), (0.0, 0.5)], BRASS))
    return {"layers": [L("Marble", MB, 0.2), L("Stone", ST, 0.75), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


def spire():
    ST, MT, AC = [], [], []
    y = 0
    for i, (w, h) in enumerate([(1.5, 0.35), (1.2, 0.3), (0.95, 0.3)]):
        ST.append(c(f"st{i}", [0, y + h / 2, 0], [w, h, w], CREAM, round=0.008))
        MT.append(c(f"sb{i}", [0, y + h - 0.03, 0], [w + 0.05, 0.05, w + 0.05], BRASS, round=0.004))
        y += h
    AC.append(c("jd", [0, 0.12, 0.76], [0.6, 0.14, 0.03], JADE, round=0)); 
    for k in range(1, 4):
        pass
    # shaft: lathe, tapering, with raised flutes (rods) around it
    ST.append(lathe("shaft", y, [(0.42, 0), (0.4, 0.5), (0.34, 1.6), (0.26, 2.7), (0.2, 3.3)], CREAM, round=0))
    flutes = []
    for k in range(8):
        a = math.radians(45 * k)
        for z0, z1, r0, r1 in ((0.25, 1.35, 0.4, 0.34), (1.75, 2.75, 0.32, 0.25)):
            pass
    for k in range(8):
        a = 45 * k
        ln = 1.0
        for j, (z0, rr) in enumerate(((0.2, 0.405), (1.3, 0.34), (2.1, 0.28))):
            ST.append({"name": f"fl{k}{j}", "brush": "cube", "at": [round(math.sin(math.radians(a)) * rr, 4), round(y + z0 + 0.45, 4), round(math.cos(math.radians(a)) * rr, 4)],
                       "size": [0.1, 0.9 if j < 2 else 0.8, 0.07], "rotate": [0, a, 0], "color": CREAM2, "blend": 0, "round": 0.02})
    # collars and sunburst fins at the middle
    ym = y + 1.55
    MT.append(lathe("cm", ym - 0.08, [(0.42, 0), (0.46, 0.08), (0.46, 0.16), (0.4, 0.24)], BRASS))
    for k in range(8):
        a = 45 * k + 22.5
        r = math.radians(a)
        MT.append({"name": f"fin{k}", "brush": "cube", "at": [round(math.sin(r) * 0.62, 4), round(ym + 0.08, 4), round(math.cos(r) * 0.62, 4)],
                   "size": [0.1, 0.55, 0.5], "rotate": [0, a, 0], "color": BRASS, "blend": 0, "round": 0.01})
    AC.append(lathe("jr", ym - 0.1, [(0.44, 0), (0.48, 0.05), (0.48, 0.1), (0.44, 0.15)], JADE))
    yt = y + 3.3
    MT.append(lathe("cap", yt, [(0.3, 0), (0.3, 0.1), (0.2, 0.2)], BRASS))
    AC.append(lathe("rg", yt + 0.2, [(0.2, 0), (0.24, 0.1), (0.2, 0.2)], RED))
    MT.append(lathe("point", yt + 0.4, [(0.2, 0), (0.17, 0.3), (0.1, 0.7), (0.0, 1.0)], CHROME))
    return {"layers": [L("Metal", MT, 0.15, 1.0), L("Stone", ST, 0.75), L("Accent", AC, 0.4)]}


def corner():
    ST, MB, MT, AC = [], [], [], []
    MB.append(c("base", [0, 0.1, 0], [3.0, 0.2, 3.0], MARB, round=0.01))
    ST.append(c("b1", [0, 0.2 + 0.4, 0], [2.9, 0.8, 2.9], CREAM, round=0.01))
    MT.append(c("bb1", [0, 0.95, 0], [2.96, 0.06, 2.96], BRASS, round=0.004))
    ST.append(c("b2", [0, 1.0 + 0.25, 0], [2.4, 0.5, 2.4], CREAM, round=0.01))
    MB.append(c("cp", [0, 1.53, 0], [2.5, 0.06, 2.5], MARB, round=0.006))
    # chevron reliefs and ribs on all four faces of both steps
    ch = chevrons(1.45 + 0.02, 0, 0.3, 1.6, 3, 0.2, 0.09, 0.05, BRASS, "c")
    MT += faces("ch", ch)
    ST += faces("pr", [c(f"p{s}", [s * 0.95, 1.25, 1.2 + 0.02], [0.18, 0.4, 0.05], CREAM2, round=0.015) for s in (-1, 0, 1)])
    AC += faces("ja", [c("jb", [0, 0.62, 1.45 + 0.015], [0.5, 0.1, 0.03], JADE, round=0)])
    # tall corner pier on +x +z
    px, pz = 0.95, 0.95
    ST.append(c("pier", [px, 1.1 + 0.4, pz], [0.8, 0.8, 0.8], CREAM, round=0.01)) if False else None
    ST.append(c("pier", [px, 1.5 + 0.0, pz], [0.8, 1.0, 0.8], CREAM, round=0.01))
    MB.append(c("pcap", [px, 2.03, pz], [0.9, 0.07, 0.9], MARB, round=0.006))
    MT.append(c("pband", [px, 1.9, pz], [0.86, 0.06, 0.86], BRASS, round=0.004))
    AC.append(c("pj", [px + 0.0, 1.5, pz + 0.41], [0.3, 0.5, 0.03], JADE, round=0))
    AC.append(c("pj2", [px + 0.41, 1.5, pz], [0.03, 0.5, 0.3], JADE, round=0))
    # solid brass sunburst finial
    MT.append(lathe("fin", 2.07, [(0.22, 0), (0.18, 0.05), (0.1, 0.2), (0.0, 0.35)], BRASS, x=px, z=pz))
    for k in range(8):
        a = 45 * k
        r = math.radians(a)
        MT.append({"name": f"ray{k}", "brush": "cube", "at": [round(px + math.sin(r) * 0.2, 4), 2.13, round(pz + math.cos(r) * 0.2, 4)],
                   "size": [0.08, 0.1, 0.22], "rotate": [0, a, 0], "color": BRASS, "blend": 0, "round": 0.01})
    # parapet corner caps: red lacquer studs on the other three corners
    for sx, sz in ((-1, -1), (-1, 1), (1, -1)):
        AC.append(c(f"st{sx}{sz}", [sx * 0.95, 1.6, sz * 0.95], [0.4, 0.14, 0.4], RED, round=0.01))
    return {"layers": [L("Stone", ST, 0.75), L("Marble", MB, 0.2), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


T = {"crown": ("roof_stepped_crown", crown), "spire": ("roof_spire_finial", spire), "corner": ("roof_setback_corner", corner)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
