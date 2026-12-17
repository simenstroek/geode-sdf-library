"""Classic futurism: tube hatch, bubble window, cantilever bay. python tools/designs/door_tube_hatch.py door_tube_hatch ..."""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, ball as _ball, layer
from render import ROOT
BASE = ROOT / "classic_futurism/architecture/doors_windows"
WHITE, CHROME, TEAL, CORAL, SUN, GLASS, PALE = "#f4f1ea", "#d6dde2", "#2fbfb8", "#f2745f", "#ffd23c", "#a8e6ee", "#cfeee9"
CUT = "#c4ccd2"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.01)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, a, b, r, col, **k)


def ball(n, at, d, col, **k):
    return _ball(n, at, d, col, **k)


def grp(n, kids, **k):
    return {"name": n, "at": k.pop("at", [0, 0, 0]), **k, "children": kids}


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.15)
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


def star(n, x, y, z, arm, th, col, d=0.03, k=4):
    s = [c(f"{n}r{i}", [x, y, z], [arm, th, d], col, rotate=[0, 0, 180 * i / k], round=0.4) for i in range(k)]
    return s + [ball(n + "h", [x, y, z], th * 1.8, col)]


def arch(n, cx, R, cy, yb, z0, z1, col, **k):
    """Arched prism: straight sides from yb up to cy, half circle of radius R above."""
    zc, zl = (z0 + z1) / 2, z1 - z0
    r = k.pop("round", 0)
    return grp(n, [c(n + "b", [cx, (yb + cy) / 2, zc], [2 * R, cy - yb, zl], col, round=r),
                   rod(n + "t", [cx, cy, z0], [cx, cy, z1], R, col, round=r)], **k)


# ------------------------------------------------------------------ tube hatch
def tube_hatch():
    cy, W, H = 1.3, 1.4, 2.0
    pl, me = [], []
    pl += [arch("frame", 0, 0.7, cy, 0, -0.3, 0.24, WHITE, round=0.02),
           arch("recess", 0, 0.55, cy, 0.12, 0.0, 0.5, CUT, mode="sub")]
    # side grooves and plinth steps on both flanks, panel seams on top and back
    for sx in (-1, 1):
        for i, y in enumerate((0.25, 0.45, 0.65, 0.85)):
            pl.append(c(f"sg{sx}{i}", [sx * 0.7, y, -0.03], [0.05, 0.05, 0.4], CUT, mode="sub", round=0))
        pl.append(c(f"sb{sx}", [sx * 0.7, 0.07, 0], [0.12, 0.14, 0.7], CUT, mode="sub", round=0))
    pl.append(arch("bk", 0, 0.55, cy, 0.12, -0.31, -0.22, CUT, mode="sub"))
    pl += [c("bkplate", [0, 0.9, -0.225], [0.6, 0.5, 0.02], CORAL, round=0.3),
           c("bkplate2", [0, 1.55, -0.225], [0.5, 0.2, 0.02], TEAL, round=0.3)]
    pl += star("bks", 0, 0.9, -0.205, 0.46, 0.07, SUN, 0.03)
    # leaf
    pl += [arch("leaf", 0, 0.42, cy, 0.23, 0.0, 0.15, PALE, round=0.05),
           arch("leafband", 0, 0.42, cy, 0.23, 0.14, 0.16, CORAL, round=0.05)]
    pl += [arch("leafin", 0, 0.34, cy, 0.31, 0.14, 0.2, WHITE, round=0.05)]
    pl += [c("lblcut", [0, 0.55, 0.19], [0.5, 0.14, 0.05], CUT, mode="sub", round=0),
           c("lbl", [0, 0.55, 0.16], [0.46, 0.1, 0.04], TEAL, round=0.1)]
    pl += star("ls", 0, 1.4, 0.2, 0.34, 0.07, SUN, 0.03, 4)
    # chrome: front ring, seal ring, wheel, studs
    me += [grp("fr", [arch("fro", 0, 0.63, cy, 0.05, 0.2, 0.3, CHROME, round=0.15),
                      arch("fri", 0, 0.55, cy, 0.12, 0.0, 0.5, CHROME, mode="sub")]),
           grp("seal", [arch("so", 0, 0.52, cy, 0.14, 0.0, 0.22, CHROME, round=0.1),
                        arch("si", 0, 0.43, cy, 0.24, -0.1, 0.5, CHROME, mode="sub")])]
    me += [grp("whl", [rod("wo", [0, 0.95, 0.15], [0, 0.95, 0.24], 0.22, CHROME, round=0.1),
                       rod("wi", [0, 0.95, 0.0], [0, 0.95, 0.5], 0.15, CHROME, mode="sub")])]
    me += [c(f"sp{i}", [0, 0.95, 0.19], [0.4, 0.05, 0.06], CHROME, rotate=[0, 0, a], round=0.3) for i, a in enumerate((0, 60, 120))]
    me += [ball("hub", [0, 0.95, 0.22], 0.12, CHROME)]
    for sx in (-1, 1):
        me += [ball(f"st{sx}{i}", [sx * 0.67, y, 0.24], 0.045, CHROME) for i, y in enumerate((0.2, 0.6, 1.0, 1.3))]
        me += [ball(f"bst{sx}{i}", [sx * 0.62, y, -0.215], 0.04, CHROME) for i, y in enumerate((0.3, 0.7, 1.1))]
    me += [ball(f"stt{i}", [0.67 * math.sin(math.radians(a)), cy + 0.67 * math.cos(math.radians(a)), 0.24], 0.045, CHROME) for i, a in enumerate((-45, 0, 45))]
    me += [arch("bkr", 0, 0.5, cy, 0.18, -0.29, -0.2, CHROME, round=0.1) and grp("bkr", [arch("bro", 0, 0.5, cy, 0.18, -0.29, -0.21, CHROME, round=0.1),
           arch("bri", 0, 0.4, cy, 0.26, -0.4, 0.0, CHROME, mode="sub")])]
    return module(W, H, 0.6, [("Plastic", 0.25, 0.1, pl), ("Metal", 0.15, 0.95, me)])


# ------------------------------------------------------------------ bubble window
def bubble():
    cy = 1.0
    pl, me, gl = [], [], []
    pl += [c("wall", [0, cy, -0.2], [2.0, 2.0, 0.4], PALE, round=0.03),
           c("step", [0, cy, -0.02], [1.76, 1.76, 0.04], WHITE, round=0.05),
           rod("hole", [0, cy, -0.5], [0, cy, 0.5], 0.5, CUT, mode="sub")]
    # corner bosses, grooves around the edge, bolt pads
    for sx in (-1, 1):
        for sy in (-1, 1):
            pl += [c(f"cb{sx}{sy}", [sx * 0.82, cy + sy * 0.82, 0.03], [0.26, 0.26, 0.04], CORAL, round=0.4)]
        for i in range(3):
            pl.append(c(f"sg{sx}{i}", [sx * 1.0, 0.45 + i * 0.55, -0.1], [0.06, 0.06, 0.5], CUT, mode="sub", round=0))
            pl.append(c(f"tg{sx}{i}", [sx * 0.5 + (i - 1) * 0.0, 0.0 if False else (0.02 if i == 0 else 1.98), -0.1], [0.5, 0.05, 0.5], CUT, mode="sub", round=0)) if i < 2 else None
    pl += [c("bkgv", [0, cy, -0.4], [1.8, 0.04, 0.05], CUT, mode="sub", round=0), c("bkgh", [0, cy, -0.4], [0.04, 1.8, 0.05], CUT, mode="sub", round=0)]
    pl += [rod("bkrg", [0, cy, -0.43], [0, cy, -0.3], 0.75, CUT, mode="sub"), rod("bkrg2", [0, cy, -0.5], [0, cy, -0.35], 0.62, PALE),
           rod("bkhole", [0, cy, -0.5], [0, cy, 0.5], 0.5, CUT, mode="sub")]
    pl += [rod("bkdisc", [0, cy, -0.36], [0, cy, -0.3], 0.7, TEAL, round=0.1), rod("bkhole2", [0, cy, -0.5], [0, cy, 0.5], 0.5, CUT, mode="sub")]
    # starburst rays on front step: long on diagonals
    for i in range(8):
        a = math.radians(45 * i)
        L, r = (0.24, 0.87) if i % 2 == 0 and False else ((0.3, 0.8) if i % 2 else (0.2, 0.84))
        # diagonals sit at 45 deg (odd i) and can be longer
        pl.append(c(f"ray{i}", [r * math.cos(a), cy + r * math.sin(a), 0.04], [L, 0.07, 0.03], SUN, rotate=[0, 0, 45 * i], round=0.4))
    # chrome rim: stout stepped collar
    me += [grp("rim1", [rod("r1o", [0, cy, -0.05], [0, cy, 0.14], 0.72, CHROME, round=0.1), rod("r1i", [0, cy, -0.5], [0, cy, 0.5], 0.45, CHROME, mode="sub")]),
           grp("rim2", [rod("r2o", [0, cy, 0.14], [0, cy, 0.26], 0.6, CHROME, round=0.2), rod("r2i", [0, cy, -0.5], [0, cy, 0.5], 0.48, CHROME, mode="sub")])]
    me += [ball(f"bolt{i}", [0.66 * math.cos(math.radians(30 * i + 15)), cy + 0.66 * math.sin(math.radians(30 * i + 15)), 0.16], 0.07, CHROME) for i in range(12)]
    me += [grp("brim", [rod("bro", [0, cy, -0.4], [0, cy, -0.3], 0.62, CHROME, round=0.1), rod("bri", [0, cy, -0.5], [0, cy, 0.5], 0.48, CHROME, mode="sub")])]
    gl += [ball("dome", [0, cy, 0.05], [1.06, 1.06, 0.7], GLASS, round=1)]
    return module(2.0, 2.0, 0.8, [("Plastic", 0.25, 0.1, pl), ("Metal", 0.15, 0.95, me), ("Glass", 0.03, 0, gl)])


# ------------------------------------------------------------------ cantilever bay
def bay():
    W, H = 2.7, 2.6
    zw0, zw1 = -0.4, -0.1          # wall slab
    zf = 0.42                      # front pane plane
    xf, xe = 0.6, 1.0              # front pane half width, wall end of side panes
    y0, y1 = 0.95, 2.05            # glazing
    d = (xe - xf, zw1 - zf)
    L = math.hypot(*d)
    a = math.degrees(math.atan2(-d[1], d[0]))      # rotate y: local +X toward -Z
    dn = (d[0] / L, d[1] / L)
    nn = (-dn[1], dn[0]) if (-dn[1]) > 0 else (dn[1], -dn[0])
    mid = ((xf + xe) / 2, (zf + zw1) / 2)
    co, me, gl = [], [], []

    def plan(n, ya, yb, col, p, hw=1.1, zb=-0.4, zfr=0.5, **k):
        shapes = [c(n + "c", [0, (ya + yb) / 2, (zb + zfr) / 2], [2 * hw, yb - ya, zfr - zb], col, round=0.12)]
        for s in (-1, 1):
            cx = s * (mid[0] + nn[0] * (p + 0.5))
            cz = mid[1] + nn[1] * (p + 0.5)
            shapes.append(c(f"{n}x{s}", [cx, (ya + yb) / 2, cz], [3.0, (yb - ya) + 0.2, 1.0], CUT, mode="sub", rotate=[0, s * a, 0], round=0))
        return grp(n, shapes, **k)
    # wall slab with opening, groove bands
    co += [c("wall", [0, H / 2, (zw0 + zw1) / 2], [W, H, zw1 - zw0], WHITE, round=0.02),
           c("opening", [0, (y0 + y1) / 2, -0.25], [1.84, y1 - y0, 0.6], CUT, mode="sub", round=0.03)]
    for i, yy in enumerate((0.2, 0.4, 0.6)):
        co.append(c(f"wg{i}", [0, yy, zw1], [W + 0.1, 0.04, 0.06], CUT, mode="sub", round=0))
    co += [c("cap", [0, 2.5, -0.2], [W, 0.2, 0.34], WHITE, round=0.2), c("capg", [0, 2.5, zw1], [W + 0.1, 0.03, 0.06], CUT, mode="sub", round=0)]
    co += [c("band", [0, 2.35, zw1 + 0.015], [W, 0.1, 0.03], TEAL, round=0.2)]
    for s in (-1, 1):
        co += [c(f"pil{s}", [s * 1.22, 1.5, zw1 + 0.01], [0.3, 1.5, 0.03], CORAL, round=0.3)]
        co += star(f"st{s}", s * 1.22, 1.5, zw1 + 0.03, 0.34, 0.07, SUN, 0.03)
        co += [c(f"fg{s}{i}", [s * 1.35, 0.4 + i * 0.5, -0.25], [0.06, 0.06, 0.4], CUT, mode="sub", round=0) for i in range(4)]
    # back: surround band and groove
    co += [c("bkband", [0, 0.55, zw0 + 0.01], [W, 0.12, 0.03], TEAL, round=0.3), c("bkband2", [0, 2.2, zw0 + 0.01], [W, 0.12, 0.03], CORAL, round=0.3)]
    co += [c("bkopen", [0, (y0 + y1) / 2, -0.25], [1.84, y1 - y0, 0.6], CUT, mode="sub", round=0.03)]
    # sill, roof, soffit, roof ribs
    co += [plan("sill", 0.75, 0.95, TEAL, 0.08), plan("sillb", 0.55, 0.75, WHITE, 0.0, hw=1.0, zfr=0.42)]
    co += [plan("roof", 2.05, 2.3, WHITE, 0.08), plan("soff", 2.0, 2.07, CORAL, 0.0, hw=1.0),
           plan("rtop", 2.3, 2.36, TEAL, 0.22, hw=0.9, zfr=0.4, zb=-0.3)]
    # chrome frames
    def frame(n, cx, cz, rot, w):
        return grp(n, [c(n + "o", [0, 0, 0], [w, y1 - y0, 0.14], CHROME, round=0.1), c(n + "i", [0, 0, 0], [w - 0.18, y1 - y0 - 0.18, 0.4], CHROME, mode="sub", round=0),
                       ], at=[cx, (y0 + y1) / 2, cz], rotate=[0, rot, 0])
    me += [frame("ff", 0, zf, 0, 2 * xf + 0.14)]
    gl += [c("gf", [0, (y0 + y1) / 2, zf], [2 * xf - 0.04, y1 - y0 - 0.14, 0.04], GLASS, round=0.2)]
    for s in (-1, 1):
        me += [frame(f"fs{s}", s * mid[0], mid[1], s * a, L + 0.1)]
        gl += [c(f"gs{s}", [s * mid[0], (y0 + y1) / 2, mid[1]], [L - 0.14, y1 - y0 - 0.14, 0.04], GLASS, round=0.2, rotate=[0, s * a, 0])]
        me += [rod(f"post{s}", [s * xf, y0 - 0.2, zf], [s * xf, y1 + 0.12, zf], 0.075, CHROME, round=0.2),
               rod(f"pe{s}", [s * xe, y0 - 0.05, zw1], [s * xe, y1 + 0.05, zw1], 0.07, CHROME),
               ball(f"pc{s}", [s * xf, y1 + 0.12, zf], 0.17, CHROME), ball(f"pb{s}", [s * xf, y0 - 0.2, zf], 0.15, CHROME)]
    me += [c("mid", [0, (y0 + y1) / 2, zf], [2 * xf - 0.05, 0.05, 0.1], CHROME, round=0.3)]
    for s in (-1, 1):
        me += [c(f"bfr{s}", [s * 0.93, (y0 + y1) / 2, zw0 + 0.01], [0.08, y1 - y0 + 0.2, 0.03], CHROME, round=0.3)]
    me += [c("bfr", [0, (y0 + y1) / 2 + 0.55, zw0 + 0.01], [1.9, 0.08, 0.03], CHROME, round=0.3), c("bfr2", [0, (y0 + y1) / 2 - 0.55, zw0 + 0.01], [1.9, 0.08, 0.03], CHROME, round=0.3)]
    return module(W, H, 1.2, [("Concrete", 0.4, 0, co), ("Metal", 0.15, 0.95, me), ("Glass", 0.03, 0, gl)]) | {"_z": 0}


FN = {"door_tube_hatch": ("door_tube_hatch", tube_hatch), "window_bubble_dome": ("window_bubble_dome", bubble), "window_cantilever_bay": ("window_cantilever_bay", bay)}
if __name__ == "__main__":
    for name in sys.argv[1:]:
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c01.json"  # overwrite while iterating
        s = FN[name][1]()
        s.pop("_z", None)
        json.dump(s, open(d / nxt, "w"))
        print(name, nxt)
