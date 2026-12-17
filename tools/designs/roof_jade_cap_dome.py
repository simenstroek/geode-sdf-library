"""Art deco: jade cap dome, sunburst gate, pylon fin. python tools/designs/roof_jade_cap_dome.py [dome gate pylon]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME = "#ece0bf", "#d6c391", "#3b3d4a", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc"
R = lambda v: round(v, 4)


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}
    if rot:
        o["rotate"] = rot
    return o


def lathe(n, y0, pts, col, x=0, z=0, **k):
    mid = (pts[0][1] + pts[-1][1]) / 2
    return {"name": n, "brush": "lathe", "at": [x, R(y0 + mid), z], "color": col, "blend": 0, "round": 0,
            "profile": [[R(r), R(h - mid)] for r, h in pts], **k}


def poly(n, at, d, h, col, sides=8, **k):
    return {"name": n, "brush": "polygon", "at": [R(v) for v in at], "size": [d, h, d], "points": sides, "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def ring(pre, kids, n, off=0):
    return [{"name": f"{pre}{k}", "at": [0, 0, 0], "rotate": [0, R(360 / n * k + off), 0], "blend": 0, "children": kids} for k in range(n)]


def dome():
    ST, MB, MT, AC = [], [], [], []
    MB.append(poly("plinth", [0, 0.1, 0], 3.1, 0.2, MARB, 8))
    ST.append(poly("ring", [0, 0.4, 0], 2.9, 0.4, CREAM, 8))
    MT.append(poly("rb", [0, 0.64, 0], 2.97, 0.07, BRASS, 8, round=0.004))
    ST.append(poly("drum1", [0, 0.99, 0], 2.55, 0.63, CREAM2, 8))
    ST.append(poly("drum2", [0, 1.4, 0], 2.4, 0.2, CREAM, 8))
    # jade panels and chunky pilasters on every drum face
    ap = 1.2 * math.cos(math.radians(22.5))  # apothem of 2.55 octagon ~1.18
    face = [c("pan", [0, 0.99, 1.18 + 0.015], [0.62, 0.42, 0.03], JADE, round=0),
            c("pl", [-0.5, 0.99, 1.18 + 0.03], [0.2, 0.55, 0.06], CREAM, round=0.015),
            c("pr", [0.5, 0.99, 1.18 + 0.03], [0.2, 0.55, 0.06], CREAM, round=0.015)]
    ST += ring("df", [face[1], face[2]], 8, 22.5)
    AC += ring("dj", [face[0]], 8, 22.5)
    MT.append(poly("rb2", [0, 1.52, 0], 2.5, 0.07, BRASS, 8, round=0.004))
    # dome: jade lathe from drum top
    y0 = 1.555
    prof = [(r, R(h * 0.85)) for r, h in [(1.15, 0), (1.17, 0.12), (1.1, 0.4), (0.95, 0.75), (0.72, 1.05), (0.42, 1.3), (0.2, 1.42), (0.0, 1.46)]]
    AC.append(lathe("dm", y0, prof, JADE))
    # brass ribs: chunky segments following the profile, on 8 meridians
    segs = []
    for (r0, h0), (r1, h1) in zip(prof[1:-2], prof[2:-1]):
        dx, dy = r1 - r0, h1 - h0
        ln = math.hypot(dx, dy)
        tilt = math.degrees(math.atan2(dx, dy))  # lean toward the axis
        mr, mh = (r0 + r1) / 2 + 0.03, (h0 + h1) / 2
        segs.append(c(f"s{len(segs)}", [0, y0 + mh, mr], [0.13, ln + 0.04, 0.1], BRASS, rot=[R(tilt), 0, 0], round=0.01))
    MT += ring("rib", segs, 8)
    # stepped crown, red lacquer bead and brass finial
    MT.append(lathe("col", y0 + 1.22, [(0.3, 0), (0.3, 0.1)], BRASS))
    AC.append(lathe("bead", y0 + 1.3, [(0.2, 0), (0.24, 0.08), (0.2, 0.16)], RED))
    MT.append(lathe("fin", y0 + 1.46, [(0.2, 0), (0.14, 0.12), (0.0, 0.26)], BRASS))
    return {"layers": [L("Stone", ST, 0.75), L("Marble", MB, 0.2), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


def fan(zf, cy, n, span, r0, r1, wd, th, col, pre, dz=1):
    out = []
    for k in range(n):
        a = (k - (n - 1) / 2) * span / (n - 1)
        r = math.radians(a)
        m = (r0 + r1) / 2
        out.append(c(f"{pre}{k}", [-math.sin(r) * m, cy + math.cos(r) * m, zf], [wd, r1 - r0, th], col, rot=[0, 0, R(a)], round=0.01))
    return out


def gate():
    ST, MB, MT = [], [], []
    MB.append(c("step", [0, 0.07, 0.05], [4.2, 0.14, 0.9], MARB, round=0.01))
    for s in (-1, 1):
        x = s * 1.65
        ST.append(c(f"pier{s}", [x, 1.72, 0], [0.9, 3.15, 0.5], CREAM, round=0.01))
        MB.append(c(f"foot{s}", [x, 0.3, 0], [1.0, 0.3, 0.6], MARB, round=0.01))
        MT.append(c(f"cap{s}", [x, 3.36, 0], [1.0, 0.1, 0.6], BRASS, round=0.006))
        ST.append(c(f"crown{s}", [x, 3.5, 0], [0.8, 0.14, 0.45], CREAM2, round=0.01))
        # brass faces both sides, with stone flutes on top
        for z in (-1, 1):
            MT.append(c(f"bf{s}{z}", [x, 1.7, z * 0.255], [0.7, 2.6, 0.03], BRASS, round=0.004))
            for f in (-0.22, 0, 0.22):
                ST.append(c(f"fl{s}{z}{f}", [x + f, 1.7, z * 0.285], [0.12, 2.3, 0.05], CREAM2, round=0.015))
        MT.append(c(f"inner{s}", [s * 1.17, 1.5, 0], [0.06, 2.6, 0.54], BRASS, round=0.006))
    # lintel (the opening below y=2.3 is clear), stepped
    ST.append(c("lintel", [0, 2.72, 0], [2.4, 0.84, 0.5], CREAM, round=0.01))
    MB.append(c("lbase", [0, 2.28, 0], [2.4, 0.08, 0.56], MARB, round=0.006))
    ST.append(c("lcrown", [0, 3.25, 0], [2.2, 0.2, 0.42], CREAM2, round=0.01))
    for z in (-1, 1):
        MT += [{**sh, "name": sh["name"] + str(z)} for sh in fan(z * 0.28, 2.38, 9, 150, 0.2, 0.82, 0.2, 0.07, BRASS, "ray")]
        MT.append({"name": f"hub{z}", "brush": "cylinder", "from": [0, 2.38, z * 0.25], "to": [0, 2.38, z * 0.32], "radius": 0.22, "color": BRASS, "blend": 0, "round": 0.004})
    return {"layers": [L("Stone", ST, 0.75), L("Marble", MB, 0.2), L("Metal", MT, 0.3, 0.9)]}


def pylon():
    ST, MT = [], []
    MARBL = []
    ST.append(c("base", [0, 0.2, 0], [1.4, 0.4, 1.0], MARB, round=0.01))
    tiers = [(1.1, 0.8, 1.6), (0.95, 0.68, 1.5), (0.8, 0.56, 1.4), (0.65, 0.46, 1.2), (0.5, 0.36, 0.8)]
    y = 0.4
    for i, (w, d, h) in enumerate(tiers):
        ST.append(c(f"t{i}", [0, y + h / 2, 0], [w, h, d], CREAM, round=0.01))
        for sx in (-1, 1):
            for sz in (-1, 1):
                MT.append(c(f"ch{i}{sx}{sz}", [sx * (w / 2 - 0.01), y + h / 2, sz * (d / 2 - 0.01)], [0.1, h - 0.1, 0.1], CHROME, round=0.01))
        MT.append(c(f"bd{i}", [0, y + h + 0.03, 0], [w + 0.1, 0.1, d + 0.1], BRASS, round=0.004))
        # speed-line grooves: 3 per face on front and back, cut deep into stone
        for z in (-1, 1):
            for g in range(3):
                gy = y + 0.3 + g * 0.2 if h > 1 else y + 0.2 + g * 0.2
                if gy + 0.08 < y + h - 0.2:
                    ST.append(c(f"gv{i}{z}{g}", [0, gy, z * (d / 2 - 0.01)], [w - 0.3, 0.1, 0.06], RED, mode="sub", round=0))
        y += h + 0.06
    MT.append(lathe("tip", y, [(0.3, 0), (0.3, 0.1), (0.2, 0.25), (0.0, 0.45)], BRASS))
    return {"layers": [L("Stone", ST, 0.75), L("Metal", MT, 0.3, 0.9)]}


T = {"dome": ("architecture/roofs/roof_jade_cap_dome", dome), "gate": ("architecture/street/street_sunburst_gate", gate), "pylon": ("architecture/street/street_pylon_fin", pylon)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = ROOT / "art_deco" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
