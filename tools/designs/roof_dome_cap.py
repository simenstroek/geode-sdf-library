"""Space opera roofs: observatory dome cap, citadel spire crown, parapet corner. python tools/designs/roof_dome_cap.py [dome spire parapet]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "space_opera/architecture/roofs"
PEARL, CHROME, BRASS, BLUE, GLOW, REC = "#f8f6ef", "#c8ccd2", "#c9a24a", "#1f3f8f", "#9fecff", "#cfd5df"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
    return _cube(n, [round(v, 4) for v in at], [round(v, 4) for v in size], col, **k)


def rod(n, y0, y1, r, col, x=0, z=0, **k):
    k.setdefault("round", 0)
    return _rod(n, [x, round(y0, 4), z], [x, round(y1, 4), z], round(r, 4), col, **k)


def lathe(n, y0, pts, col, x=0, z=0, **k):
    h0, h1 = pts[0][1], pts[-1][1]
    mid = (h0 + h1) / 2
    return {"name": n, "brush": "lathe", "at": [x, round(y0 + mid, 4), z], "color": col,
            "profile": [[round(r, 4), round(h - mid, 4)] for r, h in pts], **k}


def rad(n, r, ang, y, size, col, **k):
    t = math.radians(ang)
    return c(n, [r * math.cos(t), y, r * math.sin(t)], size, col, rotate=[0, round(-ang, 3), 0], **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(P, C, B, A, G, box):
    (x0, x1), (y0, y1), (z0, z1) = box
    out = []
    for name, rough, met, shapes in (("Pearl", 0.5, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)):
        shapes = shapes + [c("clip", [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


# ============================================================ observatory dome cap (4.4 m)
def dome():
    P, C, B, A, G = [], [], [], [], []
    PS = []  # pearl cuts, applied after the adds
    # stepped base
    P.append(rod("b1", 0, 0.14, 2.2, PEARL, round=0.01))
    B.append(rod("b1b", 0.14, 0.19, 2.15, BRASS))
    P.append(rod("b2", 0.14, 0.3, 2.08, PEARL, round=0.01))
    for i in range(24):
        a = 7.5 + 15 * i
        PS.append(rad(f"bs{i}", 2.08, a, 0.22, [0.1, 0.06, 0.16], REC, mode="sub", round=0))
        G.append(rad(f"bsg{i}", 2.045, a, 0.22, [0.03, 0.03, 0.12], GLOW, round=0))
    C.append(rod("ring", 0.3, 0.4, 2.04, CHROME, round=0.01))
    C.append(rod("ringc", 0.28, 0.42, 1.7, CHROME, mode="sub"))  # cut below; refilled below
    C.append(rod("ringf", 0.3, 0.4, 1.7, CHROME))
    # drum
    P.append(rod("drum", 0.4, 0.95, 1.95, PEARL, round=0.01))
    B.append(rod("drumb", 0.55, 0.59, 1.97, BRASS))
    for i in range(24):
        a = 15 * i
        PS.append(rad(f"fl{i}", 1.95, a, 0.77, [0.16, 0.3, 0.14], REC, mode="sub", round=0))
        A.append(rad(f"fla{i}", 1.885, a, 0.77, [0.025, 0.28, 0.12], BLUE, round=0))
        G.append(rad(f"flg{i}", 1.9, a, 0.77, [0.02, 0.2, 0.04], GLOW, round=0))
    # cornice at the top of the drum
    P.append(rod("cor", 0.95, 1.05, 2.05, PEARL, round=0.01))
    B.append(rod("corb", 1.0, 1.04, 2.07, BRASS))
    C.append(rod("cors", 1.05, 1.1, 1.9, CHROME, round=0.01))
    for i in range(12):
        PS.append(rad(f"cd{i}", 2.05, 15 + 30 * i, 0.99, [0.12, 0.04, 0.2], REC, mode="sub", round=0))
        G.append(rad(f"cdg{i}", 2.0, 15 + 30 * i, 0.99, [0.03, 0.02, 0.15], GLOW, round=0))
    # dome
    H = 1.3
    prof = [(1.8 * math.cos(t), H * math.sin(t)) for t in [math.radians(a) for a in (0, 10, 20, 32, 45, 58, 70, 78)]]
    prof = prof + [(0.5, H), (0.0, H + 0.0005)]
    Y0 = 1.1
    P.append(lathe("dome", Y0, prof, PEARL))
    # chrome ribs: dome shell clipped to thin wedges
    ribp = [(r + 0.04, h) for r, h in prof[:-2]] + [(0.5, H + 0.04)]
    for k in range(6):
        ang = 15 + 30 * k
        kids = [lathe(f"rs{k}", Y0, [(r + 0.04, h) for r, h in prof[:-2]] + [(0.5, H + 0.04), (0.0, H + 0.0405)], CHROME),
                c(f"rw{k}", [0, Y0 + 0.7, 0], [4.8, 3, 0.15], "#888888", mode="intersect", round=0, rotate=[0, ang, 0])]
        C.append({"name": f"rib{k}", "at": [0, 0, 0], "children": kids})
    # blue collar at the dome foot
    A.append(rod("col", 1.1, 1.16, 1.83, BLUE))
    # oculus
    PS.append(rod("ocs", 2.3, 2.45, 0.34, REC, mode="sub"))
    G.append(rod("ocg", 2.3, 2.355, 0.3, GLOW))
    C.append(rod("ocr", 2.36, 2.44, 0.5, CHROME, round=0.01))
    C.append(rod("ocrs", 2.3, 2.5, 0.36, CHROME, mode="sub"))
    B.append(rod("ocb", 2.44, 2.47, 0.5, BRASS))
    B.append(rod("ocbs", 2.4, 2.5, 0.4, BRASS, mode="sub"))
    # shutter slot, +Z side: flat-backed channel with blue panel and glow strips
    PS.append(c("slot", [0, 2.0, 1.65], [0.6, 1.5, 1.4], REC, mode="sub", round=0))
    A.append(c("slota", [0, 1.55, 0.965], [0.5, 1.0, 0.03], BLUE, round=0))
    A.append(c("slotb", [0, 1.0, 0.965], [0.5, 0.2, 0.03], BLUE, round=0))
    for s in (-1, 1):
        G.append(c(f"slg{s}", [s * 0.2, 1.55, 0.99], [0.04, 0.9, 0.025], GLOW, round=0))
    # underside: recessed ring
    PS.append(rod("under", -0.01, 0.06, 1.9, REC, mode="sub"))
    P.append(rod("underf", 0.0, 0.06, 1.55, PEARL))
    C.append(rod("underc", 0.0, 0.07, 1.7, CHROME))
    C.append(rod("undercs", -0.01, 0.1, 1.62, CHROME, mode="sub"))
    return module(P + PS, C, B, A, G, ((-2.25, 2.25), (0, 2.5), (-2.25, 2.25)))


# ============================================================ citadel spire crown (5 m)
def spire():
    P, C, B, A, G = [], [], [], [], []
    PS = []
    # plinth: 2 m cube-ish with stepped top and a chrome sill
    P.append(c("pl", [0, 0.15, 0], [2.0, 0.3, 2.0], PEARL, round=0.01))
    C.append(c("sill", [0, 0.3, 0], [2.06, 0.05, 2.06], CHROME, round=0.01))
    B.append(c("plb", [0, 0.1, 0], [2.04, 0.04, 2.04], BRASS, round=0.004))
    for s in (-1, 1):
        for ax in range(2):
            at = [s * 1.0, 0.2, 0] if ax == 0 else [0, 0.2, s * 1.0]
            sz = [0.08, 0.09, 1.2] if ax == 0 else [1.2, 0.09, 0.08]
            PS.append(c(f"pls{s}{ax}", at, sz, REC, mode="sub", round=0))
            at2 = [s * 0.975, 0.2, 0] if ax == 0 else [0, 0.2, s * 0.975]
            sz2 = [0.03, 0.05, 1.1] if ax == 0 else [1.1, 0.05, 0.03]
            G.append(c(f"plg{s}{ax}", at2, sz2, GLOW, round=0))
    # chamfered pedestal
    P.append(c("ped", [0, 0.7, 0], [1.6, 0.8, 1.6], PEARL, round=0.01))
    for sx in (-1, 1):
        for sz in (-1, 1):
            PS.append(c(f"pc{sx}{sz}", [sx * 0.8, 0.7, sz * 0.8], [0.4, 1.0, 0.4], REC, mode="sub", round=0, rotate=[0, 45, 0]))
    for s in (-1, 1):
        for ax in range(2):
            at = [s * 0.8, 0.7, 0] if ax == 0 else [0, 0.7, s * 0.8]
            sz = [0.12, 0.5, 0.7] if ax == 0 else [0.7, 0.5, 0.12]
            PS.append(c(f"pp{s}{ax}", at, sz, REC, mode="sub", round=0))
            at2 = [s * 0.766, 0.7, 0] if ax == 0 else [0, 0.7, s * 0.766]
            sz2 = [0.03, 0.44, 0.64] if ax == 0 else [0.64, 0.44, 0.03]
            A.append(c(f"ppa{s}{ax}", at2, sz2, BLUE, round=0))
            at3 = [s * 0.75, 0.7, 0] if ax == 0 else [0, 0.7, s * 0.75]
            sz3 = [0.03, 0.3, 0.06] if ax == 0 else [0.06, 0.3, 0.03]
            G.append(c(f"ppg{s}{ax}", at3, sz3, GLOW, round=0))
    C.append(c("pedcap", [0, 1.13, 0], [1.76, 0.06, 1.76], CHROME, round=0.01))
    B.append(c("pedb", [0, 1.18, 0], [1.1, 0.04, 1.1], BRASS, round=0.004))

    def collar(y, r, nm):
        C.append(rod(nm + "a", y, y + 0.1, r, CHROME, round=0.01))
        B.append(rod(nm + "b", y + 0.1, y + 0.15, r + 0.02, BRASS))
        C.append(rod(nm + "c", y + 0.15, y + 0.25, r, CHROME, round=0.01))
        return y + 0.25

    def tier(nm, y0, y1, r0, r1, nfl, rf):
        P.append(_rod(nm, [0, y0, 0], [0, y1, 0], r0, PEARL, round=0.01) | {"to": [0, y1, 0]})
        # frustum via lathe instead of straight rod
        P[-1] = lathe(nm, y0, [(r0, 0), (r1, y1 - y0)], PEARL)
        for i in range(nfl):
            t = math.radians(360 * i / nfl + 180 / nfl)
            d = (y1 - y0)
            fa = [round(r0 * math.cos(t), 4), y0 + 0.12, round(r0 * math.sin(t), 4)]
            fb = [round(r1 * math.cos(t), 4), y1 - 0.12, round(r1 * math.sin(t), 4)]
            fa[0] = round((r0 - (r0 - r1) * 0.12 / d) * math.cos(t), 4); fa[2] = round((r0 - (r0 - r1) * 0.12 / d) * math.sin(t), 4)
            fb[0] = round((r1 + (r0 - r1) * 0.12 / d) * math.cos(t), 4); fb[2] = round((r1 + (r0 - r1) * 0.12 / d) * math.sin(t), 4)
            PS.append(_rod(f"{nm}f{i}", fa, fb, rf, REC, mode="sub", round=0))
    # tier A
    tier("tA", 1.22, 2.3, 0.7, 0.58, 12, 0.055)
    for i in range(12):
        t = math.radians(360 * i / 12 + 15)
    y = collar(2.3, 0.66, "k1")
    tier("tB", y, 3.55, 0.56, 0.44, 10, 0.045)
    y = collar(3.55, 0.52, "k2")
    # glow ring recessed in tier A: a groove at its foot
    PS.append(rod("ga", 1.22, 1.3, 0.72, REC, mode="sub"))
    G.append(rod("gag", 1.23, 1.27, 0.69, GLOW))
    PS.append(rod("gas", 1.2, 1.32, 0.64, REC, mode="sub"))
    P.append(rod("gaf", 1.22, 1.3, 0.62, PEARL))
    # onion tier with blue band
    P.append(lathe("onion", 3.8, [(0.4, 0), (0.5, 0.15), (0.52, 0.3), (0.44, 0.5), (0.3, 0.7), (0.22, 0.85), (0.2, 0.9)], PEARL))
    A.append(rod("onb", 3.8, 3.85, 0.42, BLUE))
    B.append(rod("onbr", 4.0, 4.05, 0.535, BRASS))
    # beacon on a brass seat
    B.append(rod("seat", 4.7, 4.78, 0.3, BRASS, round=0.01))
    C.append(rod("seat2", 4.69, 4.72, 0.34, CHROME))
    A.append({"name": "beacon", "brush": "sphere", "at": [0, 4.88, 0], "size": [0.4, 0.4, 0.4], "color": BLUE})
    G.append(rod("beg", 4.86, 4.9, 0.205, GLOW))
    B.append(lathe("tip", 4.97, [(0.15, 0), (0.1, 0.03)], BRASS))
    return module(P + PS, C, B, A, G, ((-1.05, 1.05), (0, 5.05), (-1.05, 1.05)))


# ============================================================ parapet corner (3 m, corner at +x +z)
def parapet():
    P, C, B, A, G = [], [], [], [], []
    PS = []
    ZC = 1.15

    def bx(L, nm, u0, u1, v, th, y0, y1, col, arm, **k):
        uc, ul = (u0 + u1) / 2, u1 - u0
        at = [uc, (y0 + y1) / 2, v] if arm == 0 else [v, (y0 + y1) / 2, uc]
        sz = [ul, y1 - y0, th] if arm == 0 else [th, y1 - y0, ul]
        L.append(c(nm, at, sz, col, **k))

    def pan(L, nm, u, ln, v, th, y, h, col, arm, **k):
        bx(L, nm, u - ln / 2, u + ln / 2, v, th, y - h / 2, y + h / 2, col, arm, **k)

    for arm in (0, 1):
        n = f"a{arm}"
        bx(P, n + "ft", -1.5, 0.8, ZC, 0.6, 0, 0.14, PEARL, arm, round=0.01)
        bx(B, n + "fb", -1.5, 0.8, ZC, 0.62, 0.14, 0.18, BRASS, arm, round=0.004)
        bx(P, n + "wl", -1.5, 0.8, ZC, 0.46, 0.18, 0.95, PEARL, arm, round=0.008)
        for s in (-1, 1):
            f = ZC + s * 0.23
            for j, u in enumerate((-0.95, 0.1)):
                pan(PS, f"{n}pn{s}{j}", u, 0.9, f, 0.1, 0.55, 0.5, REC, arm, mode="sub", round=0)
                pan(A, f"{n}pa{s}{j}", u, 0.84, ZC + s * 0.1925, 0.025, 0.55, 0.44, BLUE, arm, round=0)
                pan(G, f"{n}pg{s}{j}", u, 0.6, ZC + s * 0.2125, 0.02, 0.55, 0.05, GLOW, arm, round=0)
            # cornice: pearl step with a glow groove, brass band, stepped chrome coping
            bx(P, f"{n}co{s}", -1.5, 0.8, ZC, 0.66, 0.95, 1.07, PEARL, arm, round=0.01) if s == 1 else None
            pan(PS, f"{n}cg{s}", -0.45, 2.1, ZC + s * 0.33, 0.1, 1.02, 0.04, REC, arm, mode="sub", round=0)
            pan(G, f"{n}cgl{s}", -0.45, 2.1, ZC + s * 0.315, 0.03, 1.02, 0.025, GLOW, arm, round=0)
        bx(B, n + "cb", -1.5, 0.8, ZC, 0.68, 1.07, 1.11, BRASS, arm, round=0.003)
        bx(P, n + "st", -1.5, 0.8, ZC, 0.56, 1.11, 1.18, PEARL, arm, round=0.008)
        bx(C, n + "cap", -1.5, 0.8, ZC, 0.5, 1.18, 1.27, CHROME, arm, round=0.02)
        # underside channel and a slot in the coping
        bx(PS, n + "un", -1.4, 0.6, ZC, 0.3, -0.01, 0.05, REC, arm, mode="sub", round=0)
        pan(C, n + "cs", -0.25, 2.0, ZC, 0.1, 1.27, 0.0, CHROME, arm) if False else None
    # corner pier
    PC = 1.1
    P.append(c("pf", [1.05, 0.07, 1.05], [0.9, 0.14, 0.9], PEARL, round=0.01))
    B.append(c("pfb", [1.07, 0.16, 1.07], [0.9, 0.04, 0.9], BRASS, round=0.004))
    P.append(c("pier", [PC, 0.7, PC], [0.8, 1.4, 0.8], PEARL, round=0.008))
    PS.append(c("pch", [1.5, 0.7, 1.5], [0.2, 2, 0.2], REC, mode="sub", round=0, rotate=[0, 45, 0]))
    A.append(c("pcha", [1.46, 0.65, 1.46], [0.03, 1.0, 0.03], BLUE, round=0, rotate=[0, 45, 0]))
    for ax in range(2):
        for s in (-1, 1):
            at = ([1.1 + s * 0.4, 0.75, 1.1]) if ax == 0 else ([1.1, 0.75, 1.1 + s * 0.4])
            if (ax == 0 and s == 1) or (ax == 1 and s == 1):
                pass
            sz = [0.12, 0.8, 0.5] if ax == 0 else [0.5, 0.8, 0.12]
            PS.append(c(f"pp{ax}{s}", at, sz, REC, mode="sub", round=0))
            d = s * 0.4 - s * 0.06 + s * 0.0125
            at2 = ([1.1 + d, 0.75, 1.1]) if ax == 0 else ([1.1, 0.75, 1.1 + d])
            sz2 = [0.025, 0.74, 0.44] if ax == 0 else [0.44, 0.74, 0.025]
            A.append(c(f"ppa{ax}{s}", at2, sz2, BLUE, round=0))
            d2 = s * 0.4 - s * 0.045
            at3 = ([1.1 + d2, 0.75, 1.1]) if ax == 0 else ([1.1, 0.75, 1.1 + d2])
            sz3 = [0.02, 0.6, 0.06] if ax == 0 else [0.06, 0.6, 0.02]
            G.append(c(f"ppg{ax}{s}", at3, sz3, GLOW, round=0))
    # pier caps and finial
    P.append(c("pcor", [1.07, 1.33, 1.07], [0.86, 0.1, 0.86], PEARL, round=0.01))
    B.append(c("pcb", [1.07, 1.28, 1.07], [0.9, 0.04, 0.9], BRASS, round=0.004))
    C.append(c("pcap", [1.07, 1.43, 1.07], [0.9, 0.1, 0.9], CHROME, round=0.02))
    C.append(c("fb", [1.07, 1.54, 1.07], [0.56, 0.12, 0.56], CHROME, round=0.015))
    for ax in range(2):
        for s in (-1, 1):
            at = ([1.07 + s * 0.28, 1.54, 1.07]) if ax == 0 else ([1.07, 1.54, 1.07 + s * 0.28])
            sz = [0.06, 0.05, 0.3] if ax == 0 else [0.3, 0.05, 0.06]
            C.append(c(f"fbs{ax}{s}", at, sz, CHROME, mode="sub", round=0))
            at2 = ([1.07 + s * 0.275, 1.54, 1.07]) if ax == 0 else ([1.07, 1.54, 1.07 + s * 0.275])
            sz2 = [0.02, 0.03, 0.26] if ax == 0 else [0.26, 0.03, 0.02]
            G.append(c(f"fbg{ax}{s}", at2, sz2, GLOW, round=0))
    P.append(lathe("vase", 1.6, [(0.2, 0), (0.27, 0.08), (0.28, 0.18), (0.2, 0.3), (0.14, 0.38), (0.17, 0.42)], PEARL, x=1.07, z=1.07))
    B.append(rod("fcol", 2.0, 2.06, 0.2, BRASS, x=1.07, z=1.07, round=0.005))
    A.append({"name": "fball", "brush": "sphere", "at": [1.07, 2.22, 1.07], "size": [0.34, 0.34, 0.34], "color": BLUE})
    G.append(rod("fg", 2.2, 2.24, 0.175, GLOW, x=1.07, z=1.07))
    B.append(lathe("ftip", 2.38, [(0.07, 0), (0.04, 0.1)], BRASS, x=1.07, z=1.07))
    return module(P + PS, C, B, A, G, ((-1.5, 1.52), (0, 2.5), (-1.5, 1.52)))


T = {"dome": ("roof_dome_cap", dome), "spire": ("roof_spire_crown", spire), "parapet": ("roof_parapet_corner", parapet)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c01.json"  # overwrite: single design
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
