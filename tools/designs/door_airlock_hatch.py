"""Space opera: airlock hatch, porthole bank, slit wall. python tools/designs/door_airlock_hatch.py"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "space_opera/architecture/doors_windows"
PEARL, CHROME, BRASS, BLUE, CYAN, GLASS, DK = "#f1ead8", "#c8ccd2", "#c9a24a", "#1f3f8f", "#8fe8ff", "#7fb8d8", "#222222"
S = (1, -1)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.01)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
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


def ringz(n, x, y, z0, z1, ro, ri, col, **k):
    return grp(n, [rod(n + "o", [x, y, z0], [x, y, z1], ro, col), rod(n + "i", [x, y, z0 - 1], [x, y, z1 + 1], ri, col, mode="sub")], **k)


def rrect(n, x, y, z0, z1, w, h, r, col, **k):  # rounded-rect slab
    return c(n, [x, y, (z0 + z1) / 2], [w, h, z1 - z0], col, round=r, **k)


def rring(n, x, y, z0, z1, w, h, t, r, col):
    return grp(n, [rrect(n + "o", x, y, z0, z1, w, h, r, col), rrect(n + "i", x, y, z0 - 1, z1 + 1, w - 2 * t, h - 2 * t, max(r - 0.05, 0.02), col, mode="sub")])


# ---------------------------------------------------------------- airlock hatch
def hatch():
    W, H, D = 1.6, 2.2, 0.7
    cx, cy, ow, oh = 0, 1.1, 1.0, 1.7
    zf, zb = 0.05, -0.22  # frame body z range
    P, CH, BR, AC, GL, GS = [], [], [], [], [], []
    P += [rrect("body", 0, 1.1, zb, zf, 1.6, 2.2, 0.0, PEARL),
          c("plinth", [0, 0.1, -0.085], [1.6, 0.2, 0.4], PEARL, round=0.01),
          rrect("open", cx, cy, zb - 1, zf + 1, ow, oh, 0.2, DK, mode="sub")]
    for s, (za, zb2) in ((1, (zf - 0.1, zf + 0.0)), (-1, (zb, zb + 0.1))):
        pass
    # raised stepped surround on both faces (pearl), deep chrome collar proud
    for s, z0, z1, zp in ((1, zf - 0.02, zf + 0.03, zf + 0.03), (-1, zb - 0.05, zb + 0.02, zb - 0.05)):
        P.append(grp(f"step{s}", [rrect("o", cx, cy, min(z0, z1), max(z0, z1), 1.4, 2.0, 0.22, PEARL), rrect("i", cx, cy, -2, 2, ow, oh, 0.2, DK, mode="sub")]))
    CH += [rring("colF", cx, cy, zf, zf + 0.13, 1.2, 1.9, 0.12, 0.26, CHROME),
           rring("colB", cx, cy, zb - 0.1, zb, 1.2, 1.9, 0.12, 0.26, CHROME),
           rring("liner", cx, cy, zb - 0.1, zf + 0.13, ow + 0.04, oh + 0.04, 0.03, 0.2, CHROME)]
    AC += [rring("seal", cx, cy, zf + 0.0, zf + 0.04, ow + 0.1, oh + 0.1, 0.05, 0.22, BLUE),
           c("band", [0, 0.1, zf - 0.0], [1.5, 0.08, 0.05], BLUE, round=0)]
    P.append(c("bandr", [0, 0.1, zf - 0.0], [1.5, 0.1, 0.05], DK, mode="sub", round=0))
    GL += [c("glowB", [0, 0.1, -0.225], [1.2, 0.05, 0.03], CYAN, round=0)]
    P.append(c("glowBr", [0, 0.1, -0.225], [1.3, 0.08, 0.05], DK, mode="sub", round=0))
    # wheel lugs: 10 brass lug blocks around the collar, both faces
    pts = []
    for i in range(14):
        a = math.radians(360 / 14 * i + 360 / 28)
        pts.append((0.66 * math.cos(a), cy + 1.0 * math.sin(a), a))
    for i, (x, y, a) in enumerate(pts):
        BR.append(c(f"lugF{i}", [x, y, zf + 0.17], [0.13, 0.13, 0.08], BRASS, round=0.02))
        BR.append(c(f"lugB{i}", [x, y, zb - 0.14], [0.13, 0.13, 0.08], BRASS, round=0.02))
    # hinge housings (left) and latch housings (right) on the frame, chunky
    for k, y in enumerate((0.45, 1.1, 1.75)):
        CH.append(c(f"hing{k}", [-0.61, y, zf + 0.09], [0.16, 0.26, 0.2], CHROME, round=0.03))
        BR.append(rod(f"hpin{k}", [-0.61, y - 0.1, zf + 0.18], [-0.61, y + 0.1, zf + 0.18], 0.03, BRASS))
        CH.append(c(f"hingB{k}", [-0.61, y, zb - 0.07], [0.16, 0.26, 0.14], CHROME, round=0.03))
        CH.append(c(f"latch{k}", [0.62, y, zf + 0.09], [0.14, 0.3, 0.2], CHROME, round=0.03))
        BR.append(c(f"lcap{k}", [0.62, y, zf + 0.2], [0.08, 0.2, 0.03], BRASS, round=0.01))
        BR.append(c(f"lcapB{k}", [0.62, y, zb - 0.1], [0.08, 0.2, 0.06], BRASS, round=0.01))
    # leaf: group hinged at x=-0.52, ajar 18 degrees toward +Z
    hx, ang = -0.52, -14

    def leaf(kids, n):
        return grp(n, kids, at=[hx, 0, 0], rotate=[0, ang, 0])
    lw, lh = ow + 0.02, oh + 0.02
    LP = [rrect("lf", 0.52, cy, -0.07, 0.07, lw, lh, 0.18, PEARL),
          grp("lfr", [rrect("o", 0.52, cy, 0.0, 0.1, 0.8, 1.5, 0.12, PEARL), rrect("i", 0.52, cy, -1, 1, 0.66, 1.36, 0.08, DK, mode="sub")]),
          rrect("lfpanelF", 0.52, cy + 0.0, 0.05, 0.12, 0.7, 1.4, 0.1, PEARL),
          rrect("lfpanelB", 0.52, cy, -0.12, -0.05, 0.7, 1.4, 0.1, PEARL),
          rod("pwF", [0.52, cy + 0.45, 0.0], [0.52, cy + 0.45, 1], 0.2, DK, mode="sub"),
          rod("pwB", [0.52, cy + 0.45, 0.0], [0.52, cy + 0.45, -1], 0.2, DK, mode="sub")]
    LC = [ringz("pbF", 0.52, cy + 0.45, 0.05, 0.16, 0.25, 0.2, CHROME), ringz("pbB", 0.52, cy + 0.45, -0.16, -0.05, 0.25, 0.2, CHROME),
          ringz("wheelF", 0.52, cy - 0.3, 0.12, 0.2, 0.2, 0.15, CHROME), c("sp1", [0.52, cy - 0.3, 0.16], [0.4, 0.045, 0.06], CHROME, round=0), c("sp2", [0.52, cy - 0.3, 0.16], [0.045, 0.4, 0.06], CHROME, round=0)]
    LB = [rod("hub", [0.52, cy - 0.3, 0.12], [0.52, cy - 0.3, 0.24], 0.06, BRASS), rod("hubB", [0.52, cy - 0.3, -0.12], [0.52, cy - 0.3, -0.2], 0.1, BRASS),
          ringz("hubBr", 0.52, cy - 0.3, -0.2, -0.14, 0.14, 0.08, BRASS)]
    for sx in S:
        for sy in S:
            LB.append(c(f"kn{sx}{sy}", [0.52 + sx * 0.2, cy - 0.3 + sy * 0.2, 0.19], [0.05, 0.05, 0.05], BRASS, round=0.01))
        LB.append(c(f"edge{sx}", [0.52 + sx * 0.42, cy, 0.0], [0.04, 1.2, 0.18], BRASS, round=0.01))
    LG = [rod("glass", [0.52, cy + 0.45, -0.04], [0.52, cy + 0.45, 0.04], 0.2, GLASS)]
    LA = [rring("lfa", 0.52, cy - 0.05, 0.12, 0.14, 0.62, 1.28, 0.05, 0.06, BLUE)]
    LGL = [c("lglow", [0.52, cy - 0.78, 0.13], [0.5, 0.04, 0.03], CYAN, round=0)]
    P.append(leaf(LP, "leafP"))
    CH.append(leaf(LC, "leafC"))
    BR.append(leaf(LB, "leafB"))
    GS.append(leaf(LG, "leafG"))
    AC.append(leaf(LA, "leafA"))
    GL.append(leaf(LGL, "leafL"))
    return module(W, H, D, [("Pearl", 0.5, 0.0, P), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Accent", 0.6, 0, AC), ("Glass", 0.1, 0, GS), ("Glow", 0.2, 0, GL)])


# ---------------------------------------------------------------- porthole bank
def portholes():
    W, H, D = 3.0, 1.5, 0.5
    cy = 0.78
    xs = (-1.08, -0.36, 0.36, 1.08)
    P, CH, BR, AC, GL, GS = [], [], [], [], [], []
    P += [c("body", [0, 0.75, 0], [3.0, 1.5, 0.34], PEARL, round=0),
          c("plinth", [0, 0.14, 0], [3.0, 0.28, 0.46], PEARL, round=0),
          c("cornice", [0, 1.37, 0], [3.0, 0.26, 0.5], PEARL, round=0),
          c("cornice2", [0, 1.22, 0], [3.0, 0.1, 0.42], PEARL, round=0)]
    for s in S:
        P += [c(f"band{s}", [0, 0.14, s * 0.2], [3.0, 0.1, 0.06], DK, mode="sub", round=0),
              c(f"gro{s}", [0, 1.37, s * 0.24], [3.0, 0.06, 0.06], DK, mode="sub", round=0),
              c(f"seam{s}", [0, 0.29, s * 0.2], [3.0, 0.02, 0.05], DK, mode="sub", round=0)]
        AC += [c(f"ab{s}", [0, 0.14, s * 0.185], [3.0, 0.07, 0.04], BLUE, round=0)]
        GL += [c(f"gl{s}", [0, 1.37, s * 0.225], [3.0, 0.035, 0.03], CYAN, round=0)]
        # raised panel frames between portholes
        for k, x in enumerate((-1.44, -0.72, 0, 0.72, 1.44)):
            w = 0.24 if abs(x) > 1.4 else 0.2
            P.append(c(f"pil{s}{k}", [x, cy, s * 0.2], [w + 0.1, 0.9, 0.06], PEARL, round=0.01))
            P.append(c(f"pr{s}{k}", [x, cy, s * 0.235], [w - 0.02, 0.7, 0.04], DK, mode="sub", round=0))
            AC.append(c(f"pa{s}{k}", [x, cy, s * 0.215], [w - 0.06, 0.62, 0.03], BLUE, round=0))
            BR.append(c(f"pk{s}{k}", [x, cy + 0.38, s * 0.235], [0.07, 0.07, 0.04], BRASS, rotate=[0, 0, 45], round=0))
            BR.append(c(f"pk2{s}{k}", [x, cy - 0.38, s * 0.235], [0.07, 0.07, 0.04], BRASS, rotate=[0, 0, 45], round=0))
    for i, x in enumerate(xs):
        P.append(rod(f"hole{i}", [x, cy, -1], [x, cy, 1], 0.27, DK, mode="sub"))
        for s in S:
            CH.append(ringz(f"fl{i}{s}", x, cy, s * 0.17, s * 0.235, 0.35, 0.25, CHROME))
            CH.append(ringz(f"fl2{i}{s}", x, cy, s * 0.2, s * 0.25, 0.30, 0.22, CHROME))
            BR.append(ringz(f"lip{i}{s}", x, cy, s * 0.14, s * 0.2, 0.26, 0.225, BRASS))
            for j in range(8):
                a = math.radians(45 * j + 22.5)
                px, py = x + 0.325 * math.cos(a), cy + 0.325 * math.sin(a)
                BR.append(rod(f"bo{i}{s}{j}", [px, py, s * 0.23], [px, py, s * 0.25], 0.026, BRASS))
        CH.append(ringz(f"sl{i}", x, cy, -0.25, 0.25, 0.27, 0.22, CHROME))
        GS.append(rod(f"gl{i}", [x, cy, -0.03], [x, cy, 0.03], 0.235, GLASS))
    return module(W, H, D, [("Pearl", 0.5, 0.0, P), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Accent", 0.6, 0, AC), ("Glass", 0.1, 0, GS), ("Glow", 0.2, 0, GL)])


# ---------------------------------------------------------------- slit wall
def slits():
    W, H, D = 2.0, 3.0, 0.6
    xs = (-0.62, 0, 0.62)
    y0, y1 = 0.75, 2.45
    ym, yh = (y0 + y1) / 2, y1 - y0
    P, CH, BR, AC, GL, GS = [], [], [], [], [], []
    P += [c("body", [0, 1.5, 0], [2.0, 3.0, 0.44], PEARL, round=0),
          c("plinth", [0, 0.2, 0], [2.0, 0.4, 0.56], PEARL, round=0),
          c("plinth2", [0, 0.45, 0], [2.0, 0.1, 0.5], PEARL, round=0),
          c("lintel1", [0, 2.62, 0], [2.0, 0.16, 0.52], PEARL, round=0),
          c("lintel2", [0, 2.8, 0], [2.0, 0.2, 0.6], PEARL, round=0),
          c("lintel3", [0, 2.95, 0], [2.0, 0.1, 0.56], PEARL, round=0)]
    for s in S:
        P += [c(f"pg{s}", [0, 0.2, s * 0.29], [2.0, 0.1, 0.04], DK, mode="sub", round=0),
              c(f"lg{s}", [0, 2.7, s * 0.31], [2.0, 0.05, 0.05], DK, mode="sub", round=0)]
        AC.append(c(f"pb{s}", [0, 0.2, s * 0.265], [2.0, 0.07, 0.04], BLUE, round=0))
        GL.append(c(f"lgl{s}", [0, 2.7, s * 0.295], [2.0, 0.03, 0.03], CYAN, round=0))
        # horizontal reveal lines on piers (courses)
        for y in (0.85, 1.25, 1.65, 2.05, 2.4):
            for x in (-0.93, -0.31, 0.31, 0.93):
                P.append(c(f"j{s}{x}{y}", [x, y, s * 0.215], [0.2, 0.02, 0.03], DK, mode="sub", round=0))
    # slits: splayed reveal by chamfer (rotated cubes) plus steps. Front wide, rear narrower step.
    for i, x in enumerate(xs):
        P.append(c(f"bore{i}", [x, ym, 0], [0.13, yh, 2], DK, mode="sub", round=0))
        for s in S:
            # chamfer: two cubes rotated about y cut a V on each side
            wo, wi, dep = (0.5, 0.13, 0.2) if s == 1 else (0.38, 0.13, 0.12)
            for k, (w, z0, z1) in enumerate(((wo, 0.22, 0.22 - dep * 0.4), ((wo + wi) / 2, 0.22 - dep * 0.4, 0.22 - dep * 0.75), (wi + 0.04, 0.22 - dep * 0.75, 0))):
                P.append(c(f"stp{i}{s}{k}", [x, ym, s * (z0 + z1) / 2], [w, yh, abs(z0 - z1) + 0.02], DK, mode="sub", round=0))
        # proud chrome frame around the slit, front and rear
        for s in S:
            wo = 0.5 if s == 1 else 0.38
            hf = 0.1
            for sx in S:
                CH.append(c(f"rail{i}{s}{sx}", [x + sx * (wo / 2 + 0.07), ym, s * 0.2], [0.14, yh + 0.3, 0.1], CHROME, round=0.015))
            CH.append(c(f"cap{i}{s}", [x, y1 + 0.15, s * 0.2], [wo + 0.28, 0.14, 0.1], CHROME, round=0.015))
            CH.append(c(f"sil{i}{s}", [x, y0 - 0.15, s * 0.2], [wo + 0.28, 0.14, 0.1], CHROME, round=0.015))
            BR.append(c(f"bc{i}{s}", [x, y1 + 0.15, s * 0.265], [0.2, 0.08, 0.03], BRASS, rotate=[0, 0, 0], round=0.01))
            BR.append(c(f"bs{i}{s}", [x, y0 - 0.15, s * 0.265], [0.2, 0.08, 0.03], BRASS, round=0.01))
            AC.append(c(f"ac{i}{s}", [x, y1 + 0.15, s * 0.255], [wo + 0.08, 0.05, 0.02], BLUE, round=0))
            for sy in S:
                BR.append(rod(f"bolt{i}{s}{sy}", [x + 0.2 * 0, ym + sy * (yh / 2 + 0.15), s * 0.25], [x, ym + sy * (yh / 2 + 0.15), s * 0.28], 0.0, BRASS)) if False else None
        GS.append(c(f"glass{i}", [x, ym, 0], [0.16, yh + 0.02, 0.04], GLASS, round=0))
        GL.append(c(f"slg{i}", [x, 0.6, 0.225], [0.18, 0.05, 0.03], CYAN, round=0))
        P.append(c(f"slgr{i}", [x, 0.6, 0.235], [0.22, 0.09, 0.06], DK, mode="sub", round=0))
        GL.append(c(f"slgB{i}", [x, 0.6, -0.225], [0.18, 0.05, 0.03], CYAN, round=0))
        P.append(c(f"slgrB{i}", [x, 0.6, -0.235], [0.22, 0.09, 0.06], DK, mode="sub", round=0))
    return module(W, H, D, [("Pearl", 0.5, 0.0, P), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Accent", 0.6, 0, AC), ("Glass", 0.1, 0, GS), ("Glow", 0.2, 0, GL)])


if __name__ == "__main__":
    for name, fn in (("door_airlock_hatch", hatch), ("window_porthole_bank", portholes), ("window_slit_wall", slits)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        json.dump(fn(), open(d / "c01.json", "w"))
        print(name, "c01")
