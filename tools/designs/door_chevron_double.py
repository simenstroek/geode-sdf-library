"""Art deco doors: chevron double door, lift with sunburst, revolving housing. python tools/designs/door_chevron_double.py"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "art_deco/architecture/doors_windows"
CREAM, CREAM2, BLACK, BRASS, GOLD, JADE, RED, CHROME, GLASS = "#efe3c4", "#e2d3ad", "#16161a", "#b98a2e", "#e9c04e", "#1f8a6b", "#b3171f", "#d5dade", "#9fe0d2"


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


def grp(n, kids, **k):
    return {"name": n, "at": [0, 0, 0], "children": kids, **k}


def module(W, H, D, layers, yc=None):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W + 0.04, H + 0.04, D], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def ray(n, cx, cy, ang, r0, r1, w, d, z, col, **k):
    a = math.radians(ang)
    m = (r0 + r1) / 2
    return c(n, [round(cx + m * math.cos(a), 4), round(cy + m * math.sin(a), 4), z], [r1 - r0, w, d], col, rotate=[0, 0, ang], round=0.005, **k)


def sunburst(n, cx, cy, r0, r1, z, d, col, n_rays=16, sector=(0, 360), w=0.07, **k):
    out = []
    a0, a1 = sector
    step = (a1 - a0) / n_rays
    for i in range(n_rays):
        ang = a0 + step * (i + 0.5)
        out.append(ray(f"{n}{i}", cx, cy, ang, r0, r1 if i % 2 == 0 else r1 * 0.78, w, d, z, col, **k))
    return out


# ------------------------------------------------------------ chevron double door
def chevron():
    W, H, D = 2.6, 3.6, 0.8
    ST, WD, MT, AC = [], [], [], []
    OW, OH = 1.6, 2.4
    # stepped stone surround, built front and back
    ST += [c("wall", [0, H / 2 - 0.05, 0], [2.6, 3.5, 0.3], CREAM, round=0),
           c("stepB", [0, 1.65, 0], [2.3, 3.3, 0.38], CREAM2, round=0),
           c("stepC", [0, 1.55, 0], [2.04, 3.1, 0.46], CREAM, round=0),
           c("cornice", [0, 3.54, 0], [2.6, 0.12, 0.58], CREAM2, round=0),
           c("cornice2", [0, 3.43, 0], [2.4, 0.1, 0.5], CREAM, round=0),
           grp("open", [c("o", [0, OH / 2 - 0.05, 0], [OW, OH + 0.1, 1.2], "#222222", round=0)], mode="sub")]
    for s in (1, -1):
        # pilaster flutes on the jambs, filled with jade
        for sx in (1, -1):
            for i, dx in enumerate((0.84, 0.92, 1.0)):
                ST.append(c(f"fl{s}{sx}{i}", [sx * dx, 1.2, s * 0.215], [0.045, 2.2, 0.06], "#222222", mode="sub", round=0))
                AC.append(c(f"flj{s}{sx}{i}", [sx * dx, 1.2, s * 0.195], [0.04, 2.2, 0.03], JADE, round=0))
        # sunburst fanlight: round recess filled with jade, thick gold rays
        ST.append(rod(f"fan{s}", [0, 2.95, s * 0.2], [0, 2.95, s * 0.5], 0.5, "#222222", mode="sub"))
        AC.append(rod(f"fanj{s}", [0, 2.95, s * 0.185], [0, 2.95, s * 0.2], 0.5, JADE))
        MT += sunburst(f"ray{s}", 0, 2.95, 0.14, 0.48, s * 0.215, 0.06, GOLD, n_rays=16, w=0.075)
        MT.append(rod(f"hub{s}", [0, 2.95, s * 0.2], [0, 2.95, s * 0.25], 0.13, BRASS))
        # stepped lintel panels
        for sx in (1, -1):
            ST.append(c(f"lp{s}{sx}", [sx * 0.78, 2.7, s * 0.25], [0.5, 0.3, 0.1], "#222222", mode="sub", round=0))
            AC.append(c(f"lpa{s}{sx}", [sx * 0.78, 2.7, s * 0.22], [0.46, 0.26, 0.04], RED, round=0))
            MT.append(c(f"lpb{s}{sx}", [sx * 0.78, 2.7, s * 0.245], [0.08, 0.08, 0.06], GOLD, rotate=[0, 0, 45], round=0))
    # black marble plinth blocks at the jambs with brass cap
    for sx in (1, -1):
        AC.append(c(f"plin{sx}", [sx * 1.0, 0.22, 0], [0.45, 0.44, 0.56], BLACK, round=0))
        MT.append(c(f"plcap{sx}", [sx * 1.0, 0.46, 0], [0.5, 0.05, 0.6], BRASS, round=0))
    # leaves, swung open 28 degrees
    th = 28
    for s in (1, -1):  # s: hinge side
        hx = s * 0.8
        lc = -s * 0.395
        kids = [c("lf", [lc, 1.2, 0], [0.79, 2.38, 0.14], RED, round=0.01)]
        mk = [c("kick", [lc, 0.14, 0], [0.79, 0.28, 0.2], BRASS, round=0.01),
              c("top", [lc, 2.3, 0], [0.79, 0.12, 0.2], BRASS, round=0.01),
              rod("pull", [lc - s * 0.3 * -1, 1.0, 0.11], [lc - s * 0.3 * -1, 1.5, 0.11], 0.035, GOLD)]
        for z in (1, -1):
            for k, y in enumerate((0.62, 1.02, 1.42, 1.82)):
                for sg in (1, -1):
                    mk.append(c(f"ch{z}{k}{sg}", [lc + sg * 0.19, y + 0.12, z * 0.085], [0.46, 0.085, 0.05], GOLD, rotate=[0, 0, -sg * 33], round=0.005))
        rot = [0, s * th, 0]
        WD.append(grp(f"leaf{s}", kids, at=[hx, 0, 0], rotate=rot))
        MT.append(grp(f"leafm{s}", mk, at=[hx, 0, 0], rotate=rot))
    # hinge pins
    for sx in (1, -1):
        MT.append(rod(f"pin{sx}", [sx * 0.8, 0.3, 0], [sx * 0.8, 2.1, 0], 0.04, BRASS))
    return module(W + 0.1, H + 0.02, D, [("Stone", 0.5, 0.0, ST), ("Wood", 0.3, 0.0, WD), ("Metal", 0.3, 0.9, MT), ("Accent", 0.45, 0.1, AC)]) | {}


# ------------------------------------------------------------ lift with sunburst
def lift():
    W, H, D = 2.0, 3.0, 0.5
    MB, MT, GL = [], [], []
    ow, oh = 1.2, 2.2
    MB += [c("slab", [0, 1.5, 0], [2.0, 3.0, 0.3], BLACK, round=0),
           c("stepB", [0, 1.4, 0], [1.76, 2.8, 0.4], "#4a4d55", round=0),
           c("stepC", [0, 1.3, 0], [1.5, 2.6, 0.46], BLACK, round=0),
           c("plinth", [0, 0.1, 0], [2.0, 0.2, 0.5], "#5a5d66", round=0),
           c("dial", [0, 2.62, 0], [1.1, 0.7, 0.5], BLACK, round=0),
           c("dcap", [0, 2.98, 0], [1.4, 0.07, 0.5], "#5a5d66", round=0),
           grp("open", [c("o", [0, oh / 2, 0], [ow, oh, 1.2], "#222222", round=0)], mode="sub")]
    for s in (1, -1):
        MB.append(rod(f"dr{s}", [0, 2.62, s * 0.2], [0, 2.62, s * 0.5], 0.28, "#222222", mode="sub"))
        GL.append(rod(f"dg{s}", [0, 2.62, s * 0.2], [0, 2.62, s * 0.215], 0.28, GLASS))
        MT.append(rod(f"dring{s}", [0, 2.62, s * 0.235], [0, 2.62, s * 0.26], 0.3, GOLD))
        MT.append(rod(f"dring_i{s}", [0, 2.62, s * 0.2], [0, 2.62, s * 0.3], 0.27, "#222222", mode="sub"))
        MT.append(rod(f"dg_fill{s}", [0, 2.62, s * 0.2], [0, 2.62, s * 0.215], 0.0, GOLD))
        MT.append(c(f"ptr{s}", [0.07, 2.66, s * 0.235], [0.16, 0.045, 0.03], BRASS, rotate=[0, 0, 40], round=0))
        MT.append(rod(f"hubd{s}", [0, 2.62, s * 0.22], [0, 2.62, s * 0.25], 0.045, GOLD))
        for i in range(7):
            a = math.radians(20 + 25 * i)
            MT.append(rod(f"tk{s}{i}", [0.22 * math.cos(a), 2.62 + 0.22 * math.sin(a), s * 0.215], [0.22 * math.cos(a), 2.62 + 0.22 * math.sin(a), s * 0.25], 0.025, GOLD))
        # jade jamb inlays
        for sx in (1, -1):
            MB.append(c(f"ji{s}{sx}", [sx * 0.68, 1.3, s * 0.25], [0.1, 1.7, 0.1], "#222222", mode="sub", round=0))
            GL.append(c(f"jig{s}{sx}", [sx * 0.68, 1.3, s * 0.225], [0.08, 1.66, 0.04], JADE, round=0))
            MT.append(c(f"jb{s}{sx}", [sx * 0.68, 1.3, s * 0.255], [0.04, 1.2, 0.03], GOLD, round=0))
        MT.append(c(f"sillg{s}", [0, 0.02, s * 0.1], [1.2, 0.04, 0.3], BRASS, round=0))
    # brass leaves, slid open by 0.1, with raised sunburst fan
    for s in (1, -1):
        lx = s * 0.35
        MT.append(c(f"leaf{s}", [lx, 1.1, 0], [0.5, 2.14, 0.12], "#8f6a22", round=0.01))
        MT.append(c(f"frame{s}", [s * 0.58, 1.1, 0], [0.04, 2.14, 0.16], GOLD, round=0))
        for z in (1, -1):
            fan = sunburst(f"f{s}{z}", 0, 0.75, 0.12, 1.15, z * 0.09, 0.05, GOLD, n_rays=18, sector=(0, 180), w=0.1)
            clipx = c("lim", [lx, 1.1, z * 0.09], [0.5, 2.1, 0.2], "#888888", mode="intersect", round=0)
            MT.append(grp(f"fanl{s}{z}", fan + [clipx]))
            MT.append(c(f"hand{s}{z}", [s * 0.16, 1.0, z * 0.095], [0.04, 0.5, 0.05], CHROME, round=0.01))
            MT.append(c(f"band{s}{z}", [lx, 0.35, z * 0.08], [0.46, 0.4, 0.03], BRASS, round=0))
            MT.append(c(f"top{s}{z}", [lx, 2.0, z * 0.08], [0.46, 0.1, 0.03], BRASS, round=0))
    return module(W, H, D, [("Marble", 0.2, 0.1, MB), ("Metal", 0.3, 0.9, MT), ("Glass", 0.1, 0.0, GL)])


# ------------------------------------------------------------ revolving housing
def ringy(n, y0, y1, ro, ri, col, **k):
    return grp(n, [rod(n + "o", [0, y0, 0], [0, y1, 0], ro, col), rod(n + "i", [0, y0 - 1, 0], [0, y1 + 1, 0], ri, col, mode="sub")], **k)


def revolving():
    R = 1.22
    W, H = 2.5, 2.9
    MT, GL, MB = [], [], []
    # shell
    MT += [ringy("shell", 0.15, 2.6, 1.15, 1.0, CHROME),
           ringy("bandlo", 0.15, 0.3, 1.2, 1.0, BRASS), ringy("bandhi", 2.35, 2.5, 1.2, 1.0, BRASS)]
    # cap: stepped drum with radial ribs
    MT += [rod("cap1", [0, 2.5, 0], [0, 2.64, 0], 1.24, GOLD), rod("cap2", [0, 2.64, 0], [0, 2.76, 0], 1.04, BRASS),
           rod("cap3", [0, 2.76, 0], [0, 2.9, 0], 0.8, GOLD)]
    for i in range(16):
        a = math.radians(22.5 * i)
        MT.append(c(f"rib{i}", [0.92 * math.cos(a), 2.64, 0.92 * math.sin(a)], [0.3, 0.1, 0.1], BRASS, rotate=[0, -22.5 * i, 0], round=0.005))
    # posts around the shell, clear of the entrances (+-z) and windows (+-x)
    for i in range(16):
        a = math.radians(11.25 + 22.5 * i)
        x, z = 1.17 * math.cos(a), 1.17 * math.sin(a)
        if abs(x) < 0.75 or abs(z) < 0.55:
            continue
        MT.append(rod(f"post{i}", [x, 0.3, z], [x, 2.35, z], 0.06, BRASS))
    # inner wings: thick glass slabs with chrome edging, on a central post
    MT.append(rod("axis", [0, 0.15, 0], [0, 2.5, 0], 0.13, CHROME))
    for i in range(4):
        ang = 45 + 90 * i
        a = math.radians(ang)
        r = 0.55
        pos = lambda rr, y: [round(rr * math.cos(a), 4), y, round(rr * math.sin(a), 4)]
        GL.append(c(f"wing{i}", pos(r, 1.3), [0.9, 1.9, 0.13], GLASS, rotate=[0, -ang, 0], round=0.01))
        MT.append(c(f"wrail{i}", pos(r, 0.3), [0.95, 0.12, 0.17], CHROME, rotate=[0, -ang, 0], round=0.01))
        MT.append(c(f"wtop{i}", pos(r, 2.3), [0.95, 0.12, 0.17], CHROME, rotate=[0, -ang, 0], round=0.01))
        MT.append(c(f"wout{i}", pos(1.0, 1.3), [0.07, 2.1, 0.17], BRASS, rotate=[0, -ang, 0], round=0.01))
    # cuts through the shell: entrances (+-z) and thick glass windows (+-x)
    MT.append(c("entr", [0, 1.22, 0], [1.2, 2.15, 3], "#222222", mode="sub", round=0))
    MT.append(c("wind", [0, 1.3, 0], [3, 1.9, 0.9], "#222222", mode="sub", round=0))
    GL.append(grp("pane", [ringy("p", 0.35, 2.25, 1.12, 1.02, GLASS), c("pb", [0, 1.3, 0], [3, 1.9, 0.88], "#888888", mode="intersect", round=0)]))
    # marble threshold disc and ring
    MB += [rod("floor", [0, 0, 0], [0, 0.15, 0], 1.26, BLACK), ringy("rg", 0.15, 0.19, 1.26, 1.18, GOLD) if False else rod("inl", [0, 0.15, 0], [0, 0.18, 0], 1.18, "#2d2d33")]
    MB.append(rod("jadecore", [0, 0.18, 0], [0, 0.19, 0], 0.9, "#14151a"))
    return module(W, H, 2.5, [("Metal", 0.25, 0.9, MT), ("Glass", 0.1, 0.0, GL), ("Marble", 0.2, 0.1, MB)])


if __name__ == "__main__":
    for name, fn in (("door_chevron_double", chevron), ("door_lift_sunburst", lift), ("door_revolving_frame", revolving)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
