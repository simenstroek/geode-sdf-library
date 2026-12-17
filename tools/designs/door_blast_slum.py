"""Cyberpunk doors: blast door (slum), shop grille, sliding airlock. python tools/designs/door_blast_slum.py"""
import json, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "cyberpunk/architecture/doors_windows"
BOLT, DARK, YEL = "#9a9aa4", "#101214", "#d8b020"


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


def module(W, H, D, layers):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H, D], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def brow(tag, xs, ys, z, s, r=0.014, h=0.022, col=BOLT):
    return [rod(f"{tag}{i}_{j}", [x, y, s * z], [x, y, s * (z + h)], r, col, round=0) for i, x in enumerate(xs) for j, y in enumerate(ys)]


def rng(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def hazard(tag, x, y, z, s, w, h, metal, acc, depth=0.03):
    """recess in metal (sub) with a yellow accent plate and black stripes cut into it"""
    zf = s * z
    metal.append(c(f"{tag}rec", [x, y, zf], [w, h, depth * 2], "#222222", mode="sub", round=0))
    acc.append(c(f"{tag}pl", [x, y, zf - s * (depth - 0.01)], [w - 0.004, h - 0.004, 0.02], YEL, round=0))
    n = int(w / 0.08)
    acc.append(c(f"{tag}st", [x - (n - 1) * 0.04, y, zf - s * (depth - 0.01) + s * 0.006], [0.035, h * 1.5, 0.02], "#1a1a1a", mode="sub", round=0,
                 rotate=[0, 0, 45], repeat={"linear": [n, 1, 1], "steps": [0.08, 0, 0]}))


# ---------------------------------------------------------------- blast door
def blast():
    W, H, D = 1.9, 2.8, 0.4
    con, met, acc = [], [], []
    CON, ST, ST2, ST3 = "#85847f", "#4d555c", "#5d6670", "#7a5a3c"
    con += [c("wall", [0, 1.4, 0], [W, H, D], CON, round=0.004),
            c("open", [0, 1.25, 0], [1.4, 2.4, 0.6], DARK, mode="sub", round=0)]
    for s in (1, -1):
        con += [c(f"rebate{s}", [0, 1.26, s * 0.15], [1.56, 2.56, 0.1], DARK, mode="sub", round=0),
                c(f"seam{s}", [0, 2.55, s * 0.2], [W, 0.022, 0.04], "#5e5d58", mode="sub", round=0),
                c(f"seamb{s}", [0, 0.6, s * 0.2], [W, 0.022, 0.04], "#5e5d58", mode="sub", round=0),
                c(f"jbox{s}", [-0.82, 2.2, s * 0.215], [0.16, 0.2, 0.03], "#3a4046", round=0.004)]
        for x in (-0.85, 0.85):
            for y in (0.3, 1.5, 2.7):
                con.append(rod(f"tie{s}{x}{y}", [x, y, s * 0.185], [x, y, s * 0.215], 0.02, "#222222", mode="sub", round=0))
        # conduit run from the junction box
        con.append(rod(f"cond{s}", [-0.82, 2.3, s * 0.22], [-0.82, 2.8, s * 0.22], 0.025, "#3a4046", round=0))
    # sill: threshold plate across the opening
    met.append(c("sill", [0, 0.045, 0], [1.46, 0.09, 0.4], "#3a4046", round=0.004))
    # leaf
    met.append(c("leaf", [0, 1.26, 0], [1.36, 2.34, 0.2], ST, round=0.004))
    for s in (1, -1):
        z = 0.1
        # panel seams
        met += [c(f"gx{s}", [0, 1.26, s * z], [1.36, 0.02, 0.03], DARK, mode="sub", round=0),
                c(f"gy{s}", [0.3 * s * -1, 1.26, s * z], [0.02, 2.34, 0.03], DARK, mode="sub", round=0)]
        # raised edge frame plates
        met += [c(f"edgeL{s}", [-0.6, 1.26, s * (z + 0.008)], [0.12, 2.26, 0.016], ST2),
                c(f"edgeR{s}", [0.6, 1.26, s * (z + 0.008)], [0.12, 2.26, 0.016], ST2),
                c(f"edgeT{s}", [0, 2.3, s * (z + 0.008)], [1.1, 0.12, 0.016], ST2)]
        met += brow(f"eb{s}", [-0.6, 0.6], rng(0.25, 2.25, 9), z + 0.016, s, r=0.014, h=0.02)
        met += brow(f"et{s}", rng(-0.4, 0.4, 5), [2.3], z + 0.016, s, r=0.014, h=0.02)
        # welded patch plate, offset, with weld bead
        px, py = (0.3, 0.55) if s == 1 else (-0.25, 1.9)
        met += [c(f"patch{s}", [px, py, s * (z + 0.012)], [0.46, 0.36, 0.024], ST3, round=0.004),
                c(f"weld{s}", [px, py, s * (z + 0.026)], [0.38, 0.28, 0.01], DARK, mode="sub", round=0)]
        met += brow(f"pb{s}", [px - 0.18, px + 0.18], [py - 0.13, py + 0.13], z + 0.024, s, r=0.012, h=0.016)
        # vent slots near the top
        met.append(c(f"vent{s}", [-0.25, 2.04, s * z], [0.3, 0.025, 0.08], DARK, mode="sub", round=0, repeat={"linear": [1, 4, 1], "steps": [0, 0.045, 0]}))
        # hazard bands as cut recesses in Accent
        hazard(f"hz{s}", 0, 0.28, z, s, 1.1, 0.12, met, acc)
        # lock: key box and bolt-indicator
        met += [c(f"lockbox{s}", [0.45, 1.2, s * (z + 0.03)], [0.2, 0.26, 0.06], "#2a2f33"),
                c(f"keyh{s}", [0.45, 1.16, s * (z + 0.062)], [0.02, 0.05, 0.02], DARK, mode="sub", round=0)]
        acc.append(rod(f"lamp{s}", [0.45, 1.27, s * (z + 0.06)], [0.45, 1.27, s * (z + 0.075)], 0.014, "#d03020", round=0))
    # front wheel-lock hub: ring, spokes, boss, handles
    zf = 0.12
    met += [rod("hubring", [-0.1, 1.26, zf], [-0.1, 1.26, zf + 0.05], 0.3, "#3a4046", round=0),
            rod("hubcut", [-0.1, 1.26, zf + 0.03], [-0.1, 1.26, zf + 0.06], 0.25, DARK, mode="sub", round=0),
            rod("hubfl", [-0.1, 1.26, zf], [-0.1, 1.26, zf + 0.07], 0.1, "#6c747a", round=0),
            rod("hubbore", [-0.1, 1.26, zf + 0.06], [-0.1, 1.26, zf + 0.08], 0.03, DARK, mode="sub", round=0)]
    for i, a in enumerate((0, 60, 120)):
        met.append(c(f"spoke{i}", [-0.1, 1.26, zf + 0.04], [0.52, 0.04, 0.03], "#8a949c", rotate=[0, 0, a], round=0.004))
        met.append(rod(f"hnd{i}", [-0.1, 1.26 + 0, zf + 0.04], [-0.1, 1.26, zf + 0.04], 0.001, "#8a949c", round=0)) if False else None
    for i in range(8):
        import math
        a = math.radians(45 * i)
        met.append(rod(f"hb{i}", [-0.1 + 0.2 * math.cos(a), 1.26 + 0.2 * math.sin(a), zf + 0.05], [-0.1 + 0.2 * math.cos(a), 1.26 + 0.2 * math.sin(a), zf + 0.07], 0.014, BOLT, round=0))
    # back: flush hub cap with recess
    met += [rod("bhub", [-0.1, 1.26, -0.1], [-0.1, 1.26, -0.15], 0.14, "#3a4046", round=0),
            c("bhubslot", [-0.1, 1.26, -0.15], [0.16, 0.025, 0.04], DARK, mode="sub", round=0)]
    # hinge barrels and plates bridge the gap on the left, bolt bars on the right
    for y in (0.4, 1.26, 2.1):
        met += [rod(f"hbar{y}", [-0.7, y - 0.13, 0], [-0.7, y + 0.13, 0], 0.055, "#3a4046", round=0)]
        for s in (1, -1):
            met += [c(f"hpl{s}{y}", [-0.62, y, s * 0.113], [0.34, 0.2, 0.026], "#3a4046", round=0.004)]
            met += brow(f"hpb{s}{y}", [-0.54, -0.7, -0.78], [y - 0.06, y + 0.06], 0.126, s, r=0.012, h=0.016) if False else brow(f"hpb{s}{y}", [-0.55, -0.7], [y - 0.06, y + 0.06], 0.126, s, r=0.012, h=0.016)
        # lock bolts on the opposite side
        met.append(c(f"bolt{y}", [0.7, y, 0], [0.2, 0.07, 0.07], "#8a949c", round=0.004))
    acc.append(c("stencil", [0.0, 2.03, 0.122], [0.4, 0.06, 0.012], YEL, round=0))
    return module(W, H, D, [("Concrete", 0.95, 0, con), ("Metal", 0.55, 0.8, met), ("Accent", 0.7, 0, acc)])


# ---------------------------------------------------------------- shop grille entrance
def shop():
    W, H, D = 1.8, 2.8, 0.5
    met, gl, pla = [], [], []
    M, M2, M3 = "#4d555c", "#6c747a", "#3a4046"
    # outer frame: end posts, header, sill, divider post (open between them)
    for x, w in ((-0.84, 0.12), (0.84, 0.12), (0.1, 0.1)):
        met += [c(f"post{x}", [x, 1.4, 0], [w, 2.8, 0.5], M),
                c(f"postg{x}", [x, 1.4, 0.2], [0.03, 2.4, 0.12], DARK, mode="sub", round=0)]
    met += [c("sill", [0, 0.07, 0], [W, 0.14, 0.5], M3),
            c("header", [0, 2.55, 0], [W, 0.5, 0.5], M),
            c("hdrcut", [0, 2.28, 0.25], [W - 0.2, 0.03, 0.04], DARK, mode="sub", round=0)]
    for s in (1, -1):
        met += brow(f"hdb{s}", rng(-0.78, 0.78, 14), [2.38, 2.72], 0.25, s, r=0.014, h=0.02)
        met.append(c(f"hdv{s}", [0.7, 2.55, s * 0.25], [0.3, 0.025, 0.04], DARK, mode="sub", round=0, repeat={"linear": [1, 5, 1], "steps": [0, 0.07, 0]}))
    # glazed door leaf in the left bay: x -0.78..0.04
    lx, lw = -0.37, 0.74
    met += [c("stileL", [lx - lw / 2 + 0.04, 1.2, 0.02], [0.08, 2.1, 0.08], M2),
            c("stileR", [lx + lw / 2 - 0.04, 1.2, 0.02], [0.08, 2.1, 0.08], M2),
            c("rail", [lx, 0.2, 0.02], [lw, 0.3, 0.1], M2),
            c("railT", [lx, 2.2, 0.02], [lw, 0.1, 0.08], M2),
            c("kick", [lx, 0.2, 0.075], [0.62, 0.22, 0.02], "#2a2f33")]
    met += brow("kb", [lx - 0.27, lx + 0.27], [0.12, 0.28], 0.085, 1, r=0.012, h=0.015)
    gl.append(c("pane", [lx, 1.25, 0.02], [lw - 0.12, 1.9, 0.025], "#9fc4d0", round=0.002))
    # guard bars over the glass (front), handle and lock
    for i in range(5):
        met.append(rod(f"gbar{i}", [lx - 0.25 + 0.125 * i, 0.45, 0.075], [lx - 0.25 + 0.125 * i, 2.15, 0.075], 0.011, M3, round=0))
    met += [c("gbarT", [lx, 1.3, 0.075], [0.6, 0.02, 0.02], M3, round=0)]
    met += [rod("pull", [0.0, 0.9, 0.11], [0.0, 1.5, 0.11], 0.02, "#b0b0b8", round=0),
            rod("pullA", [0.0, 0.95, 0.07], [0.0, 0.95, 0.11], 0.015, "#b0b0b8", round=0),
            rod("pullB", [0.0, 1.45, 0.07], [0.0, 1.45, 0.11], 0.015, "#b0b0b8", round=0),
            c("lockbx", [0.0, 1.1, -0.06], [0.06, 0.22, 0.04], "#2a2f33")]
    # steel mullion bridging the door to the frame: hinge barrels on the left
    for y in (0.45, 1.25, 2.05):
        met.append(rod(f"hing{y}", [-0.775, y - 0.1, 0.0], [-0.775, y + 0.1, 0.0], 0.03, M3, round=0))
    # fold-away security grille slab on the right bay: x 0.16..0.78
    gx, gw = 0.47, 0.62
    met += [c("gtop", [gx, 2.2, 0.13], [gw + 0.04, 0.1, 0.1], M3),
            c("gbot", [gx, 0.2, 0.13], [gw + 0.04, 0.08, 0.1], M3),
            c("gplate", [gx, 1.2, 0.13], [gw, 1.92, 0.03], M2)]
    met.append(c("gdia", [gx - 0.2, 1.2, 0.13], [0.07, 0.1, 0.08], DARK, mode="sub", round=0,
                 repeat={"linear": [5, 12, 1], "steps": [0.105, 0.15, 0]}))
    met.append(c("gdia2", [gx - 0.15, 1.12, 0.13], [0.07, 0.1, 0.08], DARK, mode="sub", round=0,
                 repeat={"linear": [4, 11, 1], "steps": [0.105, 0.15, 0]}))
    met += [c("fold", [gx, 1.2, 0.17], [0.03, 1.9, 0.04], M3, repeat={"linear": [3, 1, 1], "steps": [0.2, 0, 0]}) if False else
            c("foldr", [gx - 0.2, 1.2, 0.165], [0.03, 1.92, 0.04], M3),
            c("foldr2", [gx + 0.2, 1.2, 0.165], [0.03, 1.92, 0.04], M3)]
    met += brow("gb", [gx - 0.2, gx + 0.2], rng(0.35, 2.05, 6), 0.18, 1, r=0.013, h=0.02)
    met += [c("gtrk", [gx, 2.12, 0.13], [gw, 0.04, 0.07], DARK, mode="sub", round=0),
            c("gpad", [gx + 0.25, 0.4, 0.17], [0.07, 0.05, 0.04], "#b8942a")]
    # intercom box on the divider post side (Plastic) and sign bracket on lintel
    pla += [c("icom", [0.85, 1.3, 0.285], [0.14, 0.3, 0.06], "#2a2e32", round=0.008),
            c("icgrill", [0.85, 1.38, 0.32], [0.08, 0.012, 0.02], DARK, mode="sub", round=0, repeat={"linear": [1, 4, 1], "steps": [0, 0.022, 0]}),
            c("icbtn", [0.85, 1.2, 0.32], [0.05, 0.04, 0.012], "#d03020", round=0.004),
            c("icscr", [0.85, 1.28, 0.32], [0.08, 0.04, 0.012], "#40a0b0", round=0.004)]
    met += [c("arm", [0, 2.9, 0.1], [0.05, 0.06, 0.1], M3) if False else
            c("brkplate", [-0.5, 2.55, 0.265], [0.4, 0.3, 0.03], M3),
            c("brkarm", [-0.5, 2.72, 0.42], [0.04, 0.04, 0.3], M3),
            c("brkarm2", [-0.5, 2.38, 0.42], [0.04, 0.04, 0.3], M3),
            c("brkpost", [-0.5, 2.55, 0.57], [0.04, 0.38, 0.04], M3),
            c("brkgus", [-0.5, 2.55, 0.35], [0.025, 0.28, 0.2], M2)]
    met += brow("bkb", [-0.65, -0.35], [2.42, 2.68], 0.28, 1, r=0.013, h=0.02)
    return module(W, H, D, [("Metal", 0.55, 0.8, met), ("Glass", 0.1, 0, gl), ("Plastic", 0.85, 0, pla)])


# ---------------------------------------------------------------- sliding airlock
def airlock():
    W, H, D = 1.6, 2.5, 0.3
    met, gl, acc = [], [], []
    M, M2, M3 = "#5d6670", "#7a838a", "#3a4046"
    # frame: posts, rail housing, floor track; the opening is open
    for s in (-1, 1):
        met += [c(f"post{s}", [s * 0.74, 1.25, 0], [0.12, 2.5, 0.3], M),
                c(f"postg{s}", [s * 0.74, 1.2, 0.15], [0.03, 2.0, 0.04], DARK, mode="sub", round=0),
                c(f"postb{s}", [s * 0.74, 1.2, -0.15], [0.03, 2.0, 0.04], DARK, mode="sub", round=0)]
    met += [c("housing", [0, 2.3, 0], [W, 0.4, 0.3], M3),
            c("cover", [0, 2.3, 0.16], [W - 0.12, 0.3, 0.03], M2),
            c("coverg", [0, 2.3, 0.18], [W - 0.4, 0.014, 0.01], DARK, mode="sub", round=0),
            c("track", [0, 0.05, 0], [W, 0.1, 0.3], M3),
            c("trkslot", [0, 0.11, 0.05], [1.3, 0.025, 0.06], DARK, mode="sub", round=0)]
    for s in (1, -1):
        met += brow(f"cb{s}", rng(-0.66, 0.66, 12), [2.38, 2.22], 0.175, 1, r=0.012, h=0.018) if s == 1 else []
        met.append(c(f"hv{s}", [0.5, 2.3, s * 0.15], [0.03, 0.24, 0.04], DARK, mode="sub", round=0, repeat={"linear": [5, 1, 1], "steps": [-0.06, 0, 0]}))
        met += brow(f"tb{s}", rng(-0.65, 0.65, 10), [0.05], 0.15, s, r=0.012, h=0.016)
    # door slab, slid left: x -0.68..0.12, front half of depth
    sx, sw = -0.3, 0.76
    sz = 0.03
    met += [c("slab", [sx, 1.1, sz], [sw, 2.0, 0.1], M, round=0.004),
            c("hang1", [sx - 0.25, 2.14, sz], [0.1, 0.12, 0.06], M3),
            c("hang2", [sx + 0.25, 2.14, sz], [0.1, 0.12, 0.06], M3),
            c("seal", [sx + sw / 2 - 0.01, 1.1, sz], [0.04, 2.0, 0.12], "#2a2f33"),
            c("foot", [sx, 0.12, sz], [0.3, 0.1, 0.06], M3)]
    for s in (1, -1):
        zf = sz + 0.05
        face = s * 0.05 + sz if s == 1 else sz - 0.05
        z = 0.05
        # reinforcing ribs and push plate
        met += [c(f"rib{s}", [sx, 1.1, sz + s * (z + 0.006)], [sw - 0.1, 0.03, 0.012], M2),
                c(f"rib2{s}", [sx - 0.3, 1.1, sz + s * (z + 0.006)], [0.03, 1.8, 0.012], M2) if s == 1 else
                c(f"rib2{s}", [sx + 0.3, 1.1, sz + s * (z + 0.006)], [0.03, 1.8, 0.012], M2),
                c(f"push{s}", [sx + 0.28, 1.05, sz + s * (z + 0.012)], [0.2, 0.28, 0.024], "#2a2f33"),
                c(f"pushg{s}", [sx + 0.28, 1.05, sz + s * (z + 0.026)], [0.14, 0.012, 0.01], DARK, mode="sub", round=0),
                c(f"pushb{s}", [sx + 0.28, 1.1, sz + s * (z + 0.026)], [0.1, 0.1, 0.012], "#40a0b0", round=0.004) if False else
                c(f"pushg2{s}", [sx + 0.28, 0.97, sz + s * (z + 0.026)], [0.14, 0.012, 0.01], DARK, mode="sub", round=0)]
        met += brow(f"pbt{s}", [sx + 0.2, sx + 0.36], [0.95, 1.15], sz * 0 + 0.05 + sz * 0 + 0.024 + sz * 0, s, r=0.011, h=0.014) if False else []
        for x in (sx + 0.2, sx + 0.36):
            for y in (0.95, 1.15):
                met.append(rod(f"pbt{s}{x}{y}", [x, y, sz + s * (z + 0.024)], [x, y, sz + s * (z + 0.04)], 0.011, BOLT, round=0))
        for x in rng(sx - 0.33, sx + 0.33, 5):
            for y in (0.28, 1.95):
                met.append(rod(f"sb{s}{x}{y}", [x, y, sz + s * z], [x, y, sz + s * (z + 0.016)], 0.012, BOLT, round=0))
        # hazard bands near floor and at head, cut recesses with accent plates
        hazard(f"hzl{s}", sx, 0.5, 0.0, s, sw - 0.1, 0.1, met, acc) if False else None
    # hazard bands as recesses in the slab faces (positions relative to slab centre)
    for s in (1, -1):
        zc = sz + s * 0.05
        met.append(c(f"hrec{s}", [sx, 0.5, zc], [sw - 0.1, 0.1, 0.03], "#222222", mode="sub", round=0))
        acc.append(c(f"hpl{s}", [sx, 0.5, zc - s * 0.008], [sw - 0.104, 0.096, 0.018], YEL, round=0))
        n = int((sw - 0.1) / 0.08)
        acc.append(c(f"hst{s}", [sx - (n - 1) * 0.04, 0.5, zc - s * 0.002], [0.035, 0.16, 0.022], "#1a1a1a", mode="sub", round=0,
                     rotate=[0, 0, 45], repeat={"linear": [n, 1, 1], "steps": [0.08, 0, 0]}))
    # posts get hazard bands too (accent, recessed)
    for s in (-1, 1):
        met.append(c(f"prec{s}", [s * 0.74, 0.45, 0.15], [0.1, 0.5, 0.03], "#222222", mode="sub", round=0))
        acc.append(c(f"ppl{s}", [s * 0.74, 0.45, 0.143], [0.096, 0.496, 0.018], YEL, round=0))
        acc.append(c(f"pst{s}", [s * 0.74 - 0.12, 0.45, 0.152], [0.03, 0.3, 0.02], "#1a1a1a", mode="sub", round=0, rotate=[0, 0, 45],
                     repeat={"linear": [9, 1, 1], "steps": [0.05, 0, 0]}))
    # viewport: porthole through the slab, glass inside a bolted ring
    for s in (1, -1):
        met.append(rod(f"vring{s}", [sx - 0.1, 1.6, sz + s * 0.05], [sx - 0.1, 1.6, sz + s * 0.075], 0.15, M3, round=0))
        met.append(rod(f"vhole{s}", [sx - 0.1, 1.6, sz + s * 0.04], [sx - 0.1, 1.6, sz + s * 0.09], 0.1, DARK, mode="sub", round=0))
        for i in range(6):
            import math
            a = math.radians(60 * i)
            x, y = sx - 0.1 + 0.125 * math.cos(a), 1.6 + 0.125 * math.sin(a)
            met.append(rod(f"vb{s}{i}", [x, y, sz + s * 0.075], [x, y, sz + s * 0.09], 0.011, BOLT, round=0))
    gl.append(rod("vglass", [sx - 0.1, 1.6, sz - 0.03], [sx - 0.1, 1.6, sz + 0.03], 0.095, "#7fb0c4", round=0))
    # status lamp strip on the housing (accent)
    acc += [c("lampbar", [0.55, 2.3, 0.18], [0.14, 0.05, 0.02], "#d03020", round=0.004)]
    return module(W, H, D, [("Metal", 0.55, 0.8, met), ("Glass", 0.1, 0, gl), ("Accent", 0.7, 0, acc)])


for name, fn in (("door_blast_slum", blast), ("door_shop_grille", shop), ("door_sliding_airlock", airlock)):
    d = BASE / name / "candidates"
    d.mkdir(exist_ok=True)
    nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
    json.dump(fn(), open(d / nxt, "w"))
    print(name, nxt)
