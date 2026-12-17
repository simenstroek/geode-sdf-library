"""Cyberpunk walls v2: corrugated patch, barrier shutter, arcology buttress.
    python tools/designs/wall_corrugated_patch.py -> writes candidates/c01.json for all three"""
import json, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "cyberpunk/architecture/walls"
BOLT, DARK = "#9a9aa4", "#101214"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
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


def module(W, H, layers):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H + 1, 8], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def bolt(tag, x, y, z, s, col=BOLT, r=0.015, h=0.025):
    return rod(tag, [x, y, s * z], [x, y, s * (z + h)], r, col, round=0)


def brow(tag, xs, ys, z, s, **k):
    return [bolt(f"{tag}{i}_{j}", x, y, z, s, **k) for i, x in enumerate(xs) for j, y in enumerate(ys)]


def rng(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


# ---------------------------------------------------------------- corrugated patch wall
def corrugated():
    W, H = 3.0, 3.0
    ST, ST2, ST3 = "#6d747a", "#7a5a3c", "#58606a"   # steel, rusty sheet, dark sheet
    met, wood, pla = [], [], []
    # frame: half posts at the ends, rails; the inner plate ties everything together
    met += [c("plate", [0, 1.45, 0], [W, 2.78, 0.12], "#3a4046", round=0),
            c("railB", [0, 0.06, 0], [W, 0.12, 0.3], "#454c52"),
            c("railT", [0, 2.84, 0], [W, 0.12, 0.3], "#454c52"),
            c("railM", [0, 1.5, 0], [W, 0.1, 0.3], "#454c52")]
    for sx in (-1, 1):
        met += [c(f"post{sx}", [sx * 1.5, 1.45, 0], [0.24, 2.9, 0.3], "#3d4349"),
                c(f"postcut{sx}", [sx * 1.5, 1.45, 0.15], [0.05, 2.6, 0.02], DARK, mode="sub", round=0)]
        for s in (1, -1):
            met += brow(f"pb{sx}{s}", [sx * 1.44], rng(0.3, 2.6, 7), 0.15, s, r=0.02, h=0.02)
    pieces = []  # (x0,x1,y0,y1,vertical ridges?, color)
    for s in (1, -1):
        m = lambda x0, x1: (x0, x1) if s == 1 else (-x1, -x0)
        sheets = [(*m(-1.38, 0.1), 0.12, 2.78, True, ST), (*m(0.1, 1.38), 0.12, 1.45, False, ST2), (*m(0.1, 1.38), 1.55, 2.78, True, ST3)]
        for i, (x0, x1, y0, y1, vert, col) in enumerate(sheets):
            xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
            met.append(c(f"sh{s}{i}", [xc, yc, s * 0.075], [x1 - x0, y1 - y0, 0.03], col, round=0.004))
            if vert:
                n = int((x1 - x0) / 0.1)
                met.append(c(f"rib{s}{i}", [xc, yc, s * 0.105], [0.05, y1 - y0 - 0.04, 0.03], col, round=0.004, repeat={"linear": [n, 1, 1], "steps": [0.1, 0, 0]}))
                xs = [xc + (k - (n - 1) / 2) * 0.1 for k in range(0, n, 2)]
                met += brow(f"bv{s}{i}", xs, [y0 + 0.08, y1 - 0.08], 0.12, s)
            else:
                n = int((y1 - y0) / 0.1)
                met.append(c(f"rib{s}{i}", [xc, yc, s * 0.105], [x1 - x0 - 0.04, 0.05, 0.03], col, round=0.004, repeat={"linear": [1, n, 1], "steps": [0, 0.1, 0]}))
                ys = [yc + (k - (n - 1) / 2) * 0.1 for k in range(1, n, 2)]
                met += brow(f"bh{s}{i}", [x0 + 0.08, x1 - 0.08], ys, 0.12, s)
        # joint strap over the seam, with a rubber tyre strip under the bolts
        sx = 0.1 * s
        pla += [c(f"strip{s}", [sx, 1.45, s * 0.14], [0.1, 2.66, 0.04], "#1c1c1e", round=0.006)]
        for k in range(26):
            pla.append(c(f"tread{s}{k}", [sx, 0.17 + 0.1 * k, s * 0.162], [0.12, 0.03, 0.02], "#1c1c1e", mode="sub", round=0))
        met += brow(f"sb{s}", [sx], rng(0.25, 2.65, 9), 0.16, s, r=0.018, h=0.025)
        # tyre-rubber cap on the top rail with tread notches
        pla += [c(f"cap{s}", [0, 2.95, 0], [W, 0.1, 0.34], "#1c1c1e", round=0.01)] if s == 1 else []
        for k in range(30):
            pla.append(c(f"ctread{s}{k}", [-1.45 + 0.1 * k, 2.96, s * 0.17], [0.045, 0.08, 0.05], "#1c1c1e", mode="sub", round=0))
        # bolted brace on the lower sheet with gusset plates
        a, b = ([0.22, 0.26], [1.28, 1.36]) if s == 1 else ([-0.22, 1.36], [-1.28, 0.26])
        met.append(rod(f"brace{s}", [a[0], a[1], s * 0.165], [b[0], b[1], s * 0.165], 0.026, "#4a5258", round=0))
        for e, (px, py) in enumerate((a, b)):
            met.append(c(f"gus{s}{e}", [px, py, s * 0.135], [0.2, 0.2, 0.03], "#4a5258", round=0.004))
            met += brow(f"gb{s}{e}", [px - 0.07, px + 0.07], [py - 0.07, py + 0.07], 0.15, s, r=0.017, h=0.03)
        # plywood patches: plank seam, screws
        for j, (px, py, w, h) in enumerate(((-0.7 * s, 0.85, 0.8, 0.9), (0.85 * s, 2.15, 0.7, 0.5) if s == 1 else (-0.85, 1.95, 0.7, 0.5))):
            if s == -1 and j == 1:
                px = 0.85 * s
            wood += [c(f"ply{s}{j}", [px, py, s * 0.14], [w, h, 0.04], "#8a6a44", round=0.005),
                     c(f"plyseam{s}{j}", [px, py + h * 0.12, s * 0.162], [w, 0.014, 0.02], "#2a1c10", mode="sub", round=0),
                     c(f"plycut{s}{j}", [px + w / 2, py + h / 2, s * 0.14], [0.14, 0.14, 0.1], "#2a1c10", mode="sub", round=0, rotate=[0, 0, 45])]
            met += brow(f"scr{s}{j}", [px - w / 2 + 0.06, px + w / 2 - 0.06], [py - h / 2 + 0.06, py + h * 0.12 - 0.05], 0.16, s, r=0.011, h=0.02) \
                + brow(f"scrt{s}{j}", [px - w / 2 + 0.06, px + w / 2 - 0.06], [py + h * 0.12 + 0.05], 0.16, s, r=0.011, h=0.02)
    # louvre vent through the left sheet, with a weather hood
    for k in range(5):
        met.append(c(f"vent{k}", [-0.9, 2.3 + 0.07 * k, 0], [0.5, 0.04, 0.6], DARK, mode="sub", round=0))
    met += [c("hood", [-0.9, 2.67, 0.17], [0.62, 0.035, 0.14], "#4a5258", round=0.004),
            c("hoodL", [-1.18, 2.48, 0.17], [0.035, 0.4, 0.14], "#4a5258", round=0.004),
            c("hoodR", [-0.62, 2.48, 0.17], [0.035, 0.4, 0.14], "#4a5258", round=0.004)]
    return module(W, H, [("Metal", 0.6, 0.8, met), ("Wood", 0.85, 0, wood), ("Plastic", 0.9, 0, pla)])


# ---------------------------------------------------------------- roller shutter
def shutter():
    W, H = 3.0, 3.2
    CON, MET, MET2 = "#8c8b86", "#555d64", "#3a4046"
    con, met = [], []
    for sx in (-1, 1):
        con += [c(f"pier{sx}", [sx * 1.5, 1.6, 0], [0.5, 3.2, 0.5], CON, round=0.004),
                c(f"plinth{sx}", [sx * 1.5, 0.15, 0], [0.62, 0.3, 0.56], "#9a9992", round=0.004),
                c(f"slope{sx}", [sx * 1.5, 0.33, 0.27], [0.62, 0.06, 0.1], "#9a9992", round=0.004, rotate=[25, 0, 0]),
                c(f"slopeb{sx}", [sx * 1.5, 0.33, -0.27], [0.62, 0.06, 0.1], "#9a9992", round=0.004, rotate=[-25, 0, 0])]
    con += [c("lintel", [0, 2.97, 0], [W, 0.45, 0.5], CON, round=0.004),
            c("corn", [0, 3.13, 0], [W, 0.14, 0.58], "#9a9992", round=0.004),
            c("curb", [0, 0.06, 0], [W, 0.12, 0.5], "#7c7b76", round=0.004),
            c("back", [0, 1.4, -0.2], [W, 2.8, 0.1], "#85847f", round=0.004)]
    for z in (0.25, -0.25):
        con += [c(f"drip{z}", [0, 2.99, z], [W, 0.03, 0.04], DARK, mode="sub", round=0)]
        for y in (0.9, 1.8):
            con.append(c(f"seam{y}{z}", [0, y, z], [W, 0.022, 0.04], "#5e5d58", mode="sub", round=0))
        for sx in (-1, 1):
            con.append(c(f"panel{sx}{z}", [sx * 1.4, 1.35, z], [0.12, 1.9, 0.04], "#5e5d58", mode="sub", round=0))
            for y in (0.55, 1.35, 2.15):
                con.append(rod(f"tie{sx}{y}{z}", [sx * 1.4, y, z - 0.015 * (1 if z > 0 else -1)], [sx * 1.4, y, z + 0.015 * (1 if z > 0 else -1)], 0.022, "#222222", mode="sub", round=0))
        con.append(c(f"bseam{z}", [0, 1.4, -0.25], [0.02, 2.8, 0.03], "#5e5d58", mode="sub", round=0)) if z < 0 else None
    # drainage scupper through the curb lip
    con.append(rod("bore", [-0.85, 0.08, -0.05], [-0.85, 0.08, 0.4], 0.045, DARK, mode="sub", round=0))
    con.append(rod("bore2", [-0.85, 0.08, -0.05], [-0.85, 0.08, 0.4], 0.045, DARK, mode="sub", round=0)) if False else None
    met += [rod("spout", [-0.85, 0.08, 0.2], [-0.85, 0.08, 0.38], 0.068, MET2, round=0),
            rod("spoutbore", [-0.85, 0.08, 0.2], [-0.85, 0.08, 0.4], 0.042, DARK, mode="sub", round=0)]
    met += brow("spb", [-0.93, -0.77], [0.0, 0.16], 0.25, 1, r=0.012, h=0.02) if False else []
    # housing box with vents, hatch, bolt rows
    met += [c("house", [0, 2.515, 0.1], [2.5, 0.47, 0.4], MET, round=0.006),
            c("hstep", [0, 2.34, 0.31], [2.5, 0.08, 0.04], MET2, round=0.004),
            c("hstep2", [0, 2.69, 0.31], [2.5, 0.06, 0.04], MET2, round=0.004),
            c("hatch", [0.72, 2.52, 0.315], [0.56, 0.26, 0.02], MET2, round=0.004),
            c("hatchgr", [0.72, 2.52, 0.325], [0.46, 0.016, 0.01], DARK, mode="sub", round=0),
            c("hhandle", [0.98, 2.52, 0.35], [0.03, 0.12, 0.05], "#8a949c", round=0.004)]
    met.append(c("hvent", [-0.5, 2.52, 0.3], [0.05, 0.2, 0.08], DARK, mode="sub", round=0, repeat={"linear": [9, 1, 1], "steps": [0.1, 0, 0]}))
    met += brow("hb", rng(-1.15, 1.15, 13), [2.34, 2.69], 0.33, 1, r=0.014, h=0.025)
    met += brow("hbh", [0.5, 0.94], [2.43, 2.61], 0.325, 1, r=0.011, h=0.02)
    # guide rails (channels) and curtain
    for sx in (-1, 1):
        met += [c(f"gweb{sx}", [sx * 1.215, 1.25, 0.05], [0.04, 2.1, 0.3], MET2, round=0.004),
                c(f"gfl{sx}", [sx * 1.17, 1.25, 0.185], [0.1, 2.1, 0.03], MET2, round=0.004),
                c(f"gfb{sx}", [sx * 1.17, 1.25, -0.085], [0.1, 2.1, 0.03], MET2, round=0.004)]
        met += brow(f"gb{sx}", [sx * 1.15], rng(0.45, 2.1, 6), 0.2, 1, r=0.014, h=0.02)
    met += [c("core", [0, 1.3, 0.03], [2.36, 2.2, 0.03], "#4a5258", round=0.002),
            c("slats", [0, 1.26, 0.045], [2.34, 0.066, 0.035], "#6c747a", round=0.004, repeat={"linear": [1, 24, 1], "steps": [0, 0.08, 0]}),
            c("slots", [-0.3, 1.14, 0.05], [0.03, 0.04, 0.2], DARK, mode="sub", round=0, repeat={"linear": [6, 8, 1], "steps": [0.1, 0.16, 0]}),
            c("bar", [0, 0.2, 0.04], [2.4, 0.18, 0.1], MET2, round=0.006),
            c("barlip", [0, 0.115, 0.04], [2.4, 0.03, 0.12], "#2a2f33", round=0.004)]
    for sx in (-1, 1):
        met += [c(f"lift{sx}", [sx * 0.8, 0.2, 0.09], [0.2, 0.05, 0.06], DARK, mode="sub", round=0)]
    # hasp, padlock (machined U shackle), staple on the curb
    met += [c("hasp", [0, 0.2, 0.096], [0.12, 0.16, 0.02], "#2a2f33", round=0.004),
            c("haspgr", [0, 0.2, 0.108], [0.03, 0.08, 0.01], DARK, mode="sub", round=0),
            c("lock", [0, 0.17, 0.15], [0.1, 0.1, 0.07], "#b8942a", round=0.008),
            c("shL", [-0.032, 0.245, 0.15], [0.018, 0.06, 0.022], "#8a949c", round=0),
            c("shR", [0.032, 0.245, 0.15], [0.018, 0.06, 0.022], "#8a949c", round=0),
            c("shT", [0, 0.28, 0.15], [0.082, 0.02, 0.022], "#8a949c", round=0),
            c("keyhole", [0, 0.15, 0.188], [0.014, 0.03, 0.01], DARK, mode="sub", round=0)]
    met += brow("hsp", [-0.04, 0.04], [0.14, 0.26], 0.105, 1, r=0.01, h=0.012)
    return module(W, H, [("Concrete", 0.95, 0, con), ("Metal", 0.55, 0.8, met)])


# ---------------------------------------------------------------- arcology buttress
def buttress():
    W, H = 3.0, 6.0
    CON, CON2, MET, MET2 = "#8b8a85", "#9a9992", "#4d555c", "#6c747a"
    con, met = [], []
    con += [c("wall", [0, 3.0, -0.375], [W, 6.0, 0.35], CON, round=0.004),
            c("plinth", [0, 0.2, 0.0], [W, 0.4, 1.2], CON2, round=0.004),
            c("cornice", [0, 5.88, 0.0], [W, 0.24, 1.2], CON2, round=0.004),
            c("belt", [0, 2.4, -0.02], [W, 0.1, 1.0], CON2, round=0.004)]
    # centre pier in three set-backs with sloped weathering caps
    tiers = [(0.4, 2.4, 1.0, 0.5), (2.4, 4.4, 0.84, 0.38), (4.4, 5.76, 0.7, 0.26)]
    for i, (y0, y1, w, fz) in enumerate(tiers):
        zc = (fz - 0.2) / 2 + (-0.2)
        con.append(c(f"pier{i}", [0, (y0 + y1) / 2, (fz - 0.2) / 2], [w, y1 - y0, fz + 0.2], CON, round=0.004))
        con.append(c(f"flute{i}", [0, (y0 + y1) / 2, fz], [0.03, y1 - y0 - 0.3, 0.06], DARK, mode="sub", round=0, repeat={"linear": [int(w / 0.16), 1, 1], "steps": [0.16, 0, 0]}))
        if i < 2:
            nz = tiers[i + 1][3]
            con.append(c(f"cap{i}", [0, y1 + 0.01, (fz + nz) / 2 + 0.02], [w + 0.1, 0.1, fz - nz + 0.18], CON2, round=0.004, rotate=[14, 0, 0]))
            con.append(c(f"drip{i}", [0, y1 + 0.0, fz + 0.04], [w + 0.1, 0.025, 0.03], DARK, mode="sub", round=0))
        con.append(c(f"pseam{i}", [0, (y0 + y1) / 2, fz], [w, 0.022, 0.04], "#5e5d58", mode="sub", round=0))
    # half ribs at the ends so bays tile
    for sx in (-1, 1):
        con += [c(f"rib{sx}a", [sx * 1.5, 1.7, 0.1], [0.8, 2.6, 0.6], CON, round=0.004) if False else
                c(f"rib{sx}a", [sx * 1.5, 1.7, 0.125], [0.8, 2.6, 0.65], CON, round=0.004),
                c(f"rib{sx}b", [sx * 1.5, 4.0, 0.055], [0.7, 2.4, 0.51], CON, round=0.004),
                c(f"ribcap{sx}", [sx * 1.5, 3.0, 0.36], [0.82, 0.1, 0.4], CON2, round=0.004, rotate=[14, 0, 0]),
                c(f"ribdrip{sx}", [sx * 1.5, 3.0, 0.43], [0.84, 0.025, 0.03], DARK, mode="sub", round=0),
                c(f"ribfl{sx}", [sx * 1.5, 1.7, 0.45], [0.03, 2.2, 0.06], DARK, mode="sub", round=0, repeat={"linear": [4, 1, 1], "steps": [0.18, 0, 0]})]
        # recessed service hatch cavities in the bay wall and in the pier face
        for y in (1.2, 3.6):
            con.append(c(f"cav{sx}{y}", [sx * 0.8, y, -0.2], [0.42, 0.62, 0.18], DARK, mode="sub", round=0))
            met += [c(f"door{sx}{y}", [sx * 0.8, y, -0.17], [0.38, 0.58, 0.04], MET, round=0.004),
                    c(f"dgr{sx}{y}", [sx * 0.8, y, -0.145], [0.3, 0.5, 0.01], DARK, mode="sub", round=0),
                    c(f"hinge{sx}{y}", [sx * 0.8 - 0.2 * sx, y, -0.14], [0.03, 0.5, 0.03], MET2, round=0.004),
                    c(f"hand{sx}{y}", [sx * 0.8 + 0.12 * sx, y, -0.13], [0.04, 0.16, 0.04], "#a89030", round=0.004)]
            met += brow(f"db{sx}{y}", [sx * 0.8 - 0.14, sx * 0.8 + 0.14], [y - 0.22, y + 0.22], -0.15, 1, r=0.012, h=0.015)
    con.append(c("pcav", [0, 1.4, 0.5], [0.56, 0.7, 0.2], DARK, mode="sub", round=0))
    met += [c("pdoor", [0, 1.4, 0.43], [0.5, 0.64, 0.04], MET, round=0.004),
            c("pdgr", [0, 1.4, 0.452], [0.4, 0.54, 0.01], DARK, mode="sub", round=0),
            c("pwheel", [0, 1.4, 0.48], [0.04, 0.2, 0.04], "#a89030", round=0.004),
            c("pwheel2", [0, 1.4, 0.48], [0.2, 0.04, 0.04], "#a89030", round=0.004)]
    met += brow("pdb", [-0.2, 0.2], [1.12, 1.68], 0.45, 1, r=0.013, h=0.02)
    # formwork seams and tie holes in the bays (front wall face) and the whole back
    for y in (0.8, 1.9, 3.0, 4.2, 5.2):
        con.append(c(f"wseam{y}", [0, y, -0.2], [W, 0.022, 0.04], "#5e5d58", mode="sub", round=0))
    for x in (-0.8, 0.8):
        for y in (0.6, 1.5, 2.2, 3.3, 4.8):
            con.append(rod(f"wtie{x}{y}", [x, y, -0.215], [x, y, -0.185], 0.02, "#222222", mode="sub", round=0))
    con += [c("bk1", [0, 1.9, -0.57], [W, 0.18, 0.06], CON2, round=0.004),
            c("bk2", [0, 4.0, -0.57], [W, 0.18, 0.06], CON2, round=0.004),
            c("bkpanel", [0, 3.0, -0.555], [1.1, 1.4, 0.03], "#5e5d58", mode="sub", round=0),
            c("bkpanel2", [-1.0, 5.0, -0.555], [0.5, 1.2, 0.03], "#5e5d58", mode="sub", round=0),
            c("bkpanel3", [1.0, 0.95, -0.555], [0.5, 0.8, 0.03], "#5e5d58", mode="sub", round=0)]
    for x in (-1.2, -0.4, 0.4, 1.2):
        for y in (0.8, 2.9, 4.9):
            con.append(rod(f"bt{x}{y}", [x, y, -0.545], [x, y, -0.515], 0.022, "#222222", mode="sub", round=0))
    met += [c("anchor", [0, 0.55, -0.58], [W, 0.18, 0.03], MET, round=0.004),
            c("strap", [0, 3.0, -0.58], [W, 0.1, 0.03], MET, round=0.004)]
    met += brow("anb", rng(-1.4, 1.4, 15), [0.55], 0.595, -1, r=0.015, h=0.02) + brow("stb", rng(-1.4, 1.4, 15), [3.0], 0.595, -1, r=0.013, h=0.02)
    # rivet-banded steel collars on the pier and the end ribs
    def collar(tag, x, y, w, fz, h=0.2):
        out = [c(f"{tag}f", [x, y, fz + 0.015], [w + 0.06, h, 0.03], MET, round=0.004)]
        if abs(x) < 0.1:
            out += [c(f"{tag}s{s}", [x + s * (w / 2 + 0.015), y, (fz - 0.2) / 2 + 0.0], [0.03, h, fz + 0.2], MET, round=0.004) for s in (-1, 1)]
        out += [c(f"{tag}g", [x, y, fz + 0.03], [w - 0.1, 0.012, 0.01], DARK, mode="sub", round=0)]
        out += brow(f"{tag}r", rng(x - w / 2 + 0.05, x + w / 2 - 0.05, max(3, int(w / 0.08))), [y - h / 2 + 0.035, y + h / 2 - 0.035], fz + 0.03, 1, r=0.013, h=0.018)
        return out
    met += collar("c0", 0, 1.0, 1.0, 0.5) + collar("c0b", 0, 2.0, 1.0, 0.5)
    met += collar("c1", 0, 3.4, 0.84, 0.38) + collar("c2", 0, 5.1, 0.7, 0.26)
    for sx in (-1, 1):
        met += collar(f"e{sx}", sx * 1.5, 1.3, 0.8, 0.45) + collar(f"f{sx}", sx * 1.5, 4.0, 0.7, 0.31)
    return module(W, H, [("Concrete", 0.95, 0, con), ("Metal", 0.55, 0.8, met)])


for name, fn in (("wall_corrugated_patch", corrugated), ("wall_barrier_shutter", shutter), ("wall_arcology_buttress", buttress)):
    d = BASE / name / "candidates"
    d.mkdir(exist_ok=True)
    nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
    json.dump(fn(), open(d / nxt, "w"))
    print(name, nxt)
