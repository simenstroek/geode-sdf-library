"""Cyberpunk utilities: exhaust stack, cable gantry, drain cover.
python tools/designs/util_exhaust_stack.py util_exhaust_stack util_cable_gantry util_drain_cover"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "cyberpunk/architecture/utilities"
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK, CON = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214", "#c4bfb0"
SOOT, PLY = "#4a4540", "#d9bd8a"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [round(v, 4) for v in a], [round(v, 4) for v in b], r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.3)
    return o


def module(layers, clip=None):
    out = []
    for name, rough, met, shapes in layers:
        if clip:
            shapes = shapes + [c("clip", *clip, "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def bolt(n, p, d, col=STEEL, r=0.02, h=0.025):
    return rod(n, p, [p[i] + d[i] * h for i in range(3)], r, col)


def rep(n, at, size, col, nx, dx, **k):
    return c(n, [at[0] - dx * (nx - 1) / 2, at[1], at[2]], size, col, repeat={"linear": [nx, 1, 1], "steps": [dx, 0, 0]}, **k)


def hazard(n, face, at, count, pitch, sw=0.03, L=0.12, depth=0.03, ax="x"):
    """diagonal stripes recessed into a face (+z -z +x -x, +y); at = centre on the face.
    returns (cuts, fills): cuts go in the face's layer, fills in Accent."""
    cuts, fills = [], []
    for i in range(count):
        o = (i - (count - 1) / 2) * pitch
        if face[1] == "y":
            p = [at[0] + o, at[1], at[2]] if ax == "x" else [at[0], at[1], at[2] + o]
            cut = c(f"{n}c{i}", p, [sw, 2 * depth, L], DK, mode="sub", round=0, rotate=[0, 45, 0])
            fil = c(f"{n}a{i}", [p[0], p[1] - 0.0225, p[2]], [sw, 0.025, L], ORG, round=0, rotate=[0, 45, 0])
        elif face[1] == "z":
            s = 1 if face[0] == "+" else -1
            p = [at[0] + o, at[1], at[2]]
            cut = c(f"{n}c{i}", p, [sw, L, 2 * depth], DK, mode="sub", round=0, rotate=[0, 0, 45])
            fil = c(f"{n}a{i}", [p[0], p[1], p[2] - s * 0.0225], [sw, L, 0.025], ORG, round=0, rotate=[0, 0, 45])
        else:
            s = 1 if face[0] == "+" else -1
            p = [at[0], at[1], at[2] + o]
            cut = c(f"{n}c{i}", p, [2 * depth, L, sw], DK, mode="sub", round=0, rotate=[45, 0, 0])
            fil = c(f"{n}a{i}", [p[0] - s * 0.0225, p[1], p[2]], [0.025, L, sw], ORG, round=0, rotate=[45, 0, 0])
        cuts.append(cut)
        fills.append(fil)
    return cuts, fills


def pol(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def radial(n, r, deg, y, size, col, **k):
    x, z = pol(r, deg)
    return c(n, [x, y, z], size, col, rotate=[0, -deg, 0], **k)


# ------------------------------------------------------------------ exhaust stack
def stack():
    M, C, P, A = [], [], [], []
    PT = 0.4
    C += [c("plinth", [0, PT / 2, 0], [1.7, PT, 1.7], CON, round=0.01),
          c("pstep", [0, 0.03, 0], [1.76, 0.06, 1.76], "#a9a496", round=0.01),
          c("sump", [0, PT, 0], [1.2, 0.02, 1.2], "#a9a496", mode="sub", round=0)]
    for s in (-1, 1):
        for nm, at, sz in (("pz", [0, 0.24, 0.85 * s], [1.0, 0.18, 0.04]), ("px", [0.85 * s, 0.24, 0], [0.04, 0.18, 1.0])):
            C.append(c(nm + str(s), at, sz, "#8f8a7c", mode="sub", round=0))
    # anchor-bolt nut pockets in plinth top
    for k in range(4):
        C.append(c(f"ap{k}", [0.72 * (1 if k % 2 else -1), PT, 0.72 * (1 if k > 1 else -1)], [0.16, 0.05, 0.16], "#8f8a7c", mode="sub", round=0))
    for nm, face, at in (("hzf", "+z", [0, 0.2, 0.85]), ("hzr", "-z", [0, 0.2, -0.85]), ("hzx", "+x", [0.85, 0.2, 0]), ("hzw", "-x", [-0.85, 0.2, 0])):
        cu, fi = hazard(nm, face, at, 6 if face[1] == "z" else 5, 0.12, sw=0.05, L=0.2)
        C += cu
        A += fi
    # flange, taper, shaft, collars, rivets
    M += [rod("fl", [0, PT - 0.01, 0], [0, 0.52, 0], 0.68, DSTEEL, round=0.02)]
    for k in range(12):
        x, z = pol(0.6, k * 30 + 15)
        M.append(bolt(f"fb{k}", [x, 0.52, z], [0, 1, 0], STEEL, 0.035, 0.05))
    M += [{"name": "skirt", "brush": "lathe", "at": [0, 0.8, 0], "color": STEEL, "profile": [[0.62, -0.28], [0.58, -0.1], [0.5, 0.28]]}]
    M += [rod("sh1", [0, 0.52, 0], [0, 1.9, 0], 0.5, STEEL),
          rod("sh2", [0, 1.9, 0], [0, 3.3, 0], 0.5, "#8fc9c6"),
          rod("sh3", [0, 3.3, 0], [0, 4.7, 0], 0.5, STEEL)]
    for k, y in enumerate((1.9, 3.3)):
        M.append(rod(f"col{k}", [0, y - 0.1, 0], [0, y + 0.1, 0], 0.57, SOOT, round=0.01))
        M += [rod(f"cr{k}{j}", [0, y - 0.13, 0], [0, y - 0.1, 0], 0.585, DSTEEL) for j in (0,)]
        for j in range(14):
            x, z = pol(0.57, j * (360 / 14))
            M.append(bolt(f"cb{k}{j}", [x, y, z], [x / 0.57, 0, z / 0.57], DSTEEL, 0.028, 0.03))
        for dy in (-0.2, 0.2):
            for j in range(16):
                x, z = pol(0.5, j * 22.5 + 11)
                M.append(bolt(f"rv{k}{j}{int(dy*10)}", [x, y + dy, z], [x / 0.5, 0, z / 0.5], STEEL, 0.018, 0.02))
    # vertical weld seams (cut grooves) on the sections, off-axis angles
    for k, (y0, y1) in enumerate(((0.9, 1.7), (2.1, 3.1), (3.5, 4.5))):
        for a in (35, 215):
            x, z = pol(0.5, a + k * 25)
            M.append(c(f"wd{k}{a}", [x, (y0 + y1) / 2, z], [0.03, y1 - y0, 0.03], DSTEEL, mode="sub", round=0, rotate=[0, -(a + k * 25), 0]))
    M.append(rod("lip", [0, 4.62, 0], [0, 4.76, 0], 0.56, DSTEEL, round=0.01))
    M += [bolt(f"lb{j}", [pol(0.55, j * 30)[0], 4.76, pol(0.55, j * 30)[1]], [0, 1, 0], STEEL, 0.02, 0.02) for j in range(12) if False]
    # side inlet duct towards -x, with flange, support leg
    M += [rod("pipe", [-0.4, 1.25, 0], [-1.02, 1.25, 0], 0.27, TEAL, round=0.01),
          rod("pfl", [-0.98, 1.25, 0], [-1.04, 1.25, 0], 0.4, DSTEEL, round=0.01)]
    for j in range(8):
        a = j * 45 + 22.5
        M.append(bolt(f"pb{j}", [-1.04, 1.25 + 0.33 * math.sin(math.radians(a)), 0.33 * math.cos(math.radians(a))], [-1, 0, 0], STEEL, 0.03, 0.03))
    M += [c("lg", [-0.7, 0.72, 0], [0.14, 0.64, 0.5], DTEAL, round=0.006),
          c("lgp", [-0.7, 0.42, 0], [0.34, 0.04, 0.6], DSTEEL, round=0.004)]
    # bores (open top, open inlet)
    M += [rod("bore", [0, 0.64, 0], [0, 5.2, 0], 0.42, SOOT, mode="sub"),
          rod("pbore", [-0.2, 1.25, 0], [-1.2, 1.25, 0], 0.2, SOOT, mode="sub"),
          c("lgs", [-0.7, 0.72, 0], [0.06, 0.4, 0.3], DK, mode="sub", round=0)]
    # clean-out hatch on +z
    M += [c("hop", [0, 1.05, 0.5], [0.24, 0.3, 0.2], DK, mode="sub", round=0),
          c("hpl", [0, 1.05, 0.52], [0.4, 0.46, 0.08], DSTEEL, round=0.006)]
    M += [c(f"hsl{k}", [0, 1.05 + (k - 1.5) * 0.095, 0.52], [0.26, 0.04, 0.2], DK, mode="sub", round=0) for k in range(4)]
    M += [bolt(f"hb{k}", [0.15 * sx, 1.05 + 0.18 * sy, 0.56], [0, 0, 1], STEEL, 0.022, 0.025) for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    # guy lugs
    for k, a in enumerate((20, 110, 200, 290)):
        M.append(radial(f"lug{k}", 0.62, a, 3.75, [0.3, 0.06, 0.22], DTEAL, round=0.004))
        M.append(radial(f"lgs{k}", 0.55, a, 3.65, [0.2, 0.16, 0.05], DTEAL, round=0.004))
        x, z = pol(0.72, a)
        M.append(rod(f"lh{k}", [x, 3.7, z], [x, 3.8, z], 0.05, DK, mode="sub"))
    # rain cap on posts
    for k in range(4):
        x, z = pol(0.47, 45 + 90 * k)
        M.append(c(f"post{k}", [x, 4.89, z], [0.08, 0.26, 0.08], DSTEEL, round=0.004, rotate=[0, -(45 + 90 * k), 0]))
    M += [{"name": "cap", "brush": "lathe", "at": [0, 5.1, 0], "color": DTEAL, "profile": [[0.7, -0.11], [0.72, -0.07], [0.5, 0.0], [0.22, 0.07], [0.0, 0.11]]},
          rod("capu", [0, 4.99, 0], [0, 5.05, 0], 0.4, DK, mode="sub"),
          rod("capr", [0, 5.17, 0], [0, 5.24, 0], 0.05, STEEL)]
    # rear: conduit on clamps, junction box (plastic), orange cap band
    M += [rod("cond", [0, 0.9, -0.58], [0, 3.5, -0.58], 0.055, ORG, round=0.01)] if False else []
    A += [rod("cond", [0, 0.82, -0.585], [0, 3.5, -0.585], 0.06, ORG)]
    for k, y in enumerate((1.1, 1.8, 2.5, 3.2)):
        M.append(c(f"cl{k}", [0, y, -0.545], [0.17, 0.09, 0.1], DSTEEL, round=0.004))
        M.append(c(f"cc{k}", [0, y, -0.585], [0.16, 0.03, 0.2], STEEL, round=0.004) if False else bolt(f"cbn{k}", [0.09, y, -0.545], [1, 0, 0], STEEL, 0.02, 0.025))
    P += [c("jb", [0.0, 0.7, -0.68], [0.5, 0.5, 0.3], CREAM, round=0.01),
          c("jbl", [0.0, 0.7, -0.84], [0.4, 0.38, 0.04], "#b9ae8e", mode="sub", round=0),
          c("jbp", [0.0, 0.7, -0.83], [0.34, 0.32, 0.02], "#b9ae8e", round=0)]
    P += [c(f"jbs{k}", [0.17 * sx, 0.7 + 0.14 * sy, -0.845], [0.03, 0.03, 0.02], DSTEEL, round=0) for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    M += [rod("jbg", [0.25, 0.7, -0.68], [0.36, 0.7, -0.68], 0.05, DSTEEL), rod("jbg2", [-0.25, 0.7, -0.68], [-0.36, 0.7, -0.68], 0.05, DSTEEL),
          rod("jbgb", [0.25, 0.7, -0.68], [0.36, 0.7, -0.68], 0.025, DK, mode="sub")]
    A += [c("jbmk", [0, 0.88, -0.836], [0.32, 0.05, 0.012], ORG, round=0)]
    return module([("Metal", 0.5, 0.85, M), ("Concrete", 0.95, 0, C), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


# ------------------------------------------------------------------ cable gantry
def gantry():
    M, P, A = [], [], []
    L = 3.0
    xs_win = [-1.25 + 0.5 * i for i in range(6)]
    # tray: slotted base, side rails with web windows, rolled lips
    M += [c("base", [0, 0.63, 0], [L, 0.06, 0.8], STEEL, round=0.004),
          rep("bsl", [0, 0.63, -0.17], [0.34, 0.2, 0.09], DK, 6, 0.5, mode="sub", round=0.1),
          rep("bsr", [0, 0.63, 0.17], [0.34, 0.2, 0.09], DK, 6, 0.5, mode="sub", round=0.1)]
    for s in (-1, 1):
        M += [c(f"rl{s}", [0, 0.79, 0.37 * s], [L, 0.38, 0.06], TEAL, round=0.004),
              c(f"lp{s}", [0, 0.955, 0.33 * s], [L, 0.04, 0.12], DTEAL, round=0.004),
              rep(f"wn{s}", [0, 0.76, 0.37 * s], [0.34, 0.2, 0.2], DK, 6, 0.5, mode="sub", round=0)]
    # tray cut-through stiffener ribs outside rails between windows (flat plates, bolted)
    for s in (-1, 1):
        M += [bolt(f"rb{s}{k}", [x + 0.17 * 0 + 0.25, 0.68, 0.40 * s], [0, 0, s], STEEL, 0.022, 0.02) for k, x in enumerate(xs_win[:-1])]
    # portal supports at x = +-0.9
    for sx in (-0.9, 0.9):
        for sz in (-0.33, 0.33):
            M += [c(f"lg{sx}{sz}", [sx, 0.3, sz], [0.1, 0.62, 0.1], DTEAL, round=0.004),
                  c(f"fp{sx}{sz}", [sx, 0.015, sz], [0.26, 0.03, 0.26], DSTEEL, round=0.004),
                  bolt(f"fa{sx}{sz}", [sx - 0.08, 0.03, sz - 0.08], [0, 1, 0], STEEL, 0.022, 0.03),
                  bolt(f"fb{sx}{sz}", [sx + 0.08, 0.03, sz + 0.08], [0, 1, 0], STEEL, 0.022, 0.03)]
        M += [c(f"bm{sx}", [sx, 0.55, 0], [0.12, 0.1, 0.82], TEAL, round=0.004),
              rod(f"br{sx}a", [sx, 0.28, 0.31], [sx, 0.5, 0.2], 0.03, DSTEEL),
              rod(f"br{sx}b", [sx, 0.28, -0.31], [sx, 0.5, -0.2], 0.03, DSTEEL),
              c(f"bmh{sx}", [sx, 0.55, 0], [0.04, 0.12, 0.2], DK, mode="sub", round=0)]
    # cross bars clamped over the cable bundle, bolted to the lips
    for x in (-1.3, -0.65, 0.0, 0.65, 1.3):
        M += [c(f"xb{x}", [x, 0.985, 0], [0.12, 0.05, 0.84], DSTEEL if x else TEAL, round=0.004),
              c(f"xs{x}", [x, 0.985, 0.0], [0.04, 0.08, 0.3], DK, mode="sub", round=0)]
        M += [bolt(f"xt{x}{s}", [x, 1.01, 0.36 * s], [0, 1, 0], STEEL, 0.025, 0.02) for s in (-1, 1)]
    # junction box on the rear (-z) with glands
    P += [c("jb", [0.15, 0.76, -0.52], [0.66, 0.42, 0.28], CREAM, round=0.012),
          c("jbl", [0.15, 0.76, -0.66], [0.52, 0.3, 0.04], "#b9ae8e", mode="sub", round=0),
          c("jbp", [0.15, 0.76, -0.65], [0.46, 0.26, 0.02], "#b9ae8e", round=0)]
    P += [c(f"jbs{k}", [0.15 + 0.2 * sx, 0.76 + 0.1 * sy, -0.665], [0.03, 0.03, 0.02], DSTEEL, round=0) for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    cu, fi = hazard("jh", "-z", [0.15, 0.9, -0.66], 8, 0.04, sw=0.02, L=0.1, depth=0.015)
    for k, shape in enumerate(cu):
        shape["name"] = shape["name"]
    P += cu
    A += fi
    M += [rod("gl1", [0.48, 0.7, -0.52], [0.7, 0.7, -0.52], 0.05, DSTEEL), rod("gl1b", [0.4, 0.7, -0.52], [0.72, 0.7, -0.52], 0.028, DK, mode="sub"),
          rod("gl2", [-0.18, 0.7, -0.52], [-0.3, 0.7, -0.52], 0.05, DSTEEL)]
    M += [c("jbb", [0.15, 0.76, -0.4], [0.5, 0.1, 0.08], DSTEEL, round=0.004)]
    M += [c(f"jbr{k}", [0.15 + 0.24 * s, 0.76, -0.4], [0.06, 0.34, 0.08], DSTEEL, round=0.004) for k, s in enumerate((-1, 1))]
    # cables: three tiers, flush at both ends (clip)
    cols = ["#1c1e20", CREAM, ORG, "#2a2e33", TEAL, "#d8d2c0", "#1c1e20"]
    for i, z in enumerate((-0.26, -0.13, 0.0, 0.13, 0.26)):
        P.append(rod(f"cA{i}", [-1.6, 0.705, z], [1.6, 0.705, z], 0.055, cols[i]))
    for i, z in enumerate((-0.195, -0.065, 0.065, 0.195)):
        P.append(rod(f"cB{i}", [-1.6, 0.795, z], [1.6, 0.795, z], 0.05, cols[(i + 2) % 7]))
    for i, z in enumerate((-0.13, 0.0, 0.13)):
        P.append(rod(f"cC{i}", [-1.6, 0.875, z], [1.6, 0.875, z], 0.045, cols[(i + 4) % 7]))
    # tie bands on the bundle
    for k, x in enumerate((-1.05, -0.33, 0.33, 1.05)):
        P.append(c(f"tb{k}", [x, 0.8, 0], [0.05, 0.27, 0.66], "#101214", round=0.004))
    A += [rep("hzf", [0, 0.62, 0.405], [0.1, 0.05, 0.012], ORG, 6, 0.5, round=0)]
    return module([("Metal", 0.5, 0.85, M), ("Plastic", 0.5, 0, P), ("Accent", 0.6, 0.1, A)], clip=([0, 0, 0], [L, 20, 20]))


# ------------------------------------------------------------------ drain cover
def drain():
    M, C, A = [], [], []
    KC, KD = "#d6cfb9", "#3a3a38"
    C += [c("kerb", [0, 0.06, 0], [1.0, 0.12, 1.0], KC, round=0.006),
          c("pock", [0, 0.12, 0], [0.78, 0.11, 0.78], "#a9a496", mode="sub", round=0),
          c("pit", [0, 0.04, 0], [0.66, 0.3, 0.66], KD, mode="sub", round=0),
          c("sump", [0, 0.015, 0], [0.72, 0.03, 0.72], KD, round=0),
          c("pry1", [0, 0.115, 0.41], [0.12, 0.06, 0.07], DK, mode="sub", round=0),
          c("pry2", [0, 0.115, -0.41], [0.12, 0.06, 0.07], DK, mode="sub", round=0)]
    for s in (-1, 1):
        for nm, at, sz in (("cz", [0.3 * s, 0.065, 0.5 * s], [0.2, 0.05, 0.04]), ("cx", [0.5 * s, 0.065, -0.3 * s], [0.04, 0.05, 0.2])):
            C.append(c(nm + str(s), at, sz, "#8f8a7c", mode="sub", round=0))
    for nm, at in (("hza", [0, 0.12, 0.445]), ("hzb", [0, 0.12, -0.445])):
        cu, fi = hazard(nm, "+y", at, 9, 0.075, sw=0.035, L=0.1)
        C += cu
        A += fi
    for nm, at in (("hzc", [0.445, 0.12, 0]), ("hzd", [-0.445, 0.12, 0])):
        cu, fi = hazard(nm, "+y", at, 9, 0.075, sw=0.035, L=0.1, ax="z")
        C += cu
        A += fi
    # grate
    TH = 0.05
    M += [c("gr", [0, 0.087, 0], [0.76, TH, 0.76], TEAL, round=0.004)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            M += [rod(f"bc{sx}{sz}", [0.3 * sx, 0.095, 0.3 * sz], [0.3 * sx, 0.14, 0.3 * sz], 0.04, DK, mode="sub")]
    # slots (two runs split by a centre rib)
    for sz in (-1, 1):
        M.append(c(f"sl{sz}", [0, 0.09, 0.165 * sz], [0.08, 0.2, 0.27], DK, mode="sub", round=0.1,
                   repeat={"linear": [4, 1, 1], "steps": [0.15, 0, 0]}))
    # bolt heads in the counterbores
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(rod(f"bh{sx}{sz}", [0.3 * sx, 0.096, 0.3 * sz], [0.3 * sx, 0.11, 0.3 * sz], 0.026, STEEL))
    # raised ring (accent) with the slots cut through it too
    A += [rod("ring", [0, 0.105, 0], [0, 0.135, 0], 0.3, ORG, round=0.02),
          rod("ringc", [0, 0.1, 0], [0, 0.14, 0], 0.22, DK, mode="sub")]
    for sz in (-1, 1):
        A.append(c(f"asl{sz}", [0, 0.12, 0.165 * sz], [0.08, 0.2, 0.27], DK, mode="sub", round=0.1, repeat={"linear": [4, 1, 1], "steps": [0.15, 0, 0]}))
    # raised centre disc keeps the cast look; short ribs between slots under the ring are bars already.
    return module([("Concrete", 0.95, 0, C), ("Metal", 0.5, 0.85, M), ("Accent", 0.6, 0.1, A)])


T = {"util_exhaust_stack": stack, "util_cable_gantry": gantry, "util_drain_cover": drain}
if __name__ == "__main__":
    for name in sys.argv[1:]:
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
