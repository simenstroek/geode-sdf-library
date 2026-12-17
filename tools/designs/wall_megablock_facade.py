"""Cyberpunk walls: megablock facade, conduit slab, container stack.
    python tools/designs/wall_megablock_facade.py -> writes candidates/c01.json for all three"""
import json, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "cyberpunk/architecture/walls"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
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
    """Clip each layer flush at both x ends (and y 0..H) so copies tile."""
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H, 8], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def bolts(tag, pts, z, col, r=0.016, h=0.03):
    return [rod(f"{tag}{i}", [x, y, z], [x, y, z + h], r, col, round=0) for i, (x, y) in enumerate(pts)]


def megablock():
    W, H = 4.0, 3.5
    CON, MET, PLA, GLA = "#8d8c86", "#566068", "#2e3a48", "#4fa8c0"
    xs, bw, bh = (-1.2, -0.15, 0.9), 0.8, 0.9
    con = [c("slab", [0, 1.75, -0.15], [W, H, 0.5], CON, round=0.005)]
    met, pla, gla = [], [], []
    for k in range(2):
        by = 1.05 + 1.75 * k
        for i, x in enumerate(xs):
            con += [c(f"sur{k}{i}", [x, by, 0.12], [bw + 0.12, bh + 0.12, 0.04], "#a09f98"),
                    c(f"sill{k}{i}", [x, by - bh / 2 - 0.08, 0.16], [bw + 0.34, 0.07, 0.12], "#a09f98")]
    for k in range(2):  # form-work seams on both faces
        for y in (1.75 * k + 0.0, ):
            pass
    for z in (0.1, -0.4):
        s = 1 if z > 0 else -1
        for y in (0.9, 1.75, 2.65):
            con.append(c(f"seam{y}_{s}", [0, y, z], [W, 0.025, 0.05], "#6e6d68", mode="sub", round=0))
        for x in (-1.5, 1.0):
            con.append(c(f"vseam{x}_{s}", [x, 1.75, z], [0.025, H, 0.05], "#6e6d68", mode="sub", round=0))
    for k in range(2):
        by = 1.05 + 1.75 * k
        for i, x in enumerate(xs):
            con.append(c(f"bay{k}{i}", [x, by, 0.025], [bw, bh, 0.6], "#222a30", mode="sub", round=0))
            fr = [c("fT", [x, by + bh / 2 - 0.03, -0.2], [bw + 0.04, 0.1, 0.1], MET, round=0),
                  c("fB", [x, by - bh / 2 + 0.03, -0.2], [bw + 0.04, 0.1, 0.1], MET, round=0),
                  c("fL", [x - bw / 2 + 0.03, by, -0.2], [0.1, bh + 0.04, 0.1], MET, round=0),
                  c("fR", [x + bw / 2 - 0.03, by, -0.2], [0.1, bh + 0.04, 0.1], MET, round=0),
                  c("mv", [x, by, -0.2], [0.035, bh, 0.06], MET, round=0),
                  c("mh", [x, by + 0.1, -0.2], [bw, 0.035, 0.06], MET, round=0)]
            met += [dict(f, name=f"{f['name']}{k}{i}") for f in fr]
            gla.append(c(f"pane{k}{i}", [x, by, -0.22], [bw - 0.04, bh - 0.04, 0.03], GLA, round=0))
            # AC unit on brackets
            b = by - bh / 2 - 0.5
            met += [c(f"ac{k}{i}", [x, b + 0.21, 0.3], [0.8, 0.42, 0.4], "#6c747a", round=0.01),
                    c(f"acrim{k}{i}", [x, b + 0.43, 0.3], [0.84, 0.03, 0.44], "#4a5258", round=0)]
            for sx in (-0.3, 0.3):
                met += [c(f"br{k}{i}{sx}", [x + sx, b - 0.005, 0.25], [0.05, 0.04, 0.3], MET, round=0),
                        rod(f"brc{k}{i}{sx}", [x + sx, b, 0.4], [x + sx, b - 0.2, 0.1], 0.015, MET, round=0)]
            pla.append(c(f"acf{k}{i}", [x - 0.08, b + 0.21, 0.505], [0.56, 0.36, 0.02], PLA, round=0))
            pla.append(c(f"acs{k}{i}", [x + 0.3, b + 0.21, 0.505], [0.12, 0.36, 0.02], "#242d38", round=0))
            for j in range(5):
                pla.append(c(f"slit{k}{i}{j}", [x + 0.3, b + 0.07 + 0.065 * j, 0.51], [0.09, 0.02, 0.03], "#111111", mode="sub", round=0))
            pla.append(rod(f"fan{k}{i}", [x - 0.08, b + 0.21, 0.49], [x - 0.08, b + 0.21, 0.52], 0.15, "#111111", mode="sub", round=0))
            met += [c(f"gv{k}{i}", [x - 0.08, b + 0.21, 0.495], [0.01, 0.3, 0.015], "#8a949c", round=0),
                    c(f"gh{k}{i}", [x - 0.08, b + 0.21, 0.495], [0.3, 0.01, 0.015], "#8a949c", round=0),
                    rod(f"hub{k}{i}", [x - 0.08, b + 0.21, 0.49], [x - 0.08, b + 0.21, 0.52], 0.03, "#8a949c", round=0)]
            met += bolts(f"bt{k}{i}", [(x - 0.36, b + 0.04), (x + 0.36, b + 0.04), (x - 0.36, b + 0.38), (x + 0.36, b + 0.38)], 0.515, "#9999aa", 0.014, 0.02)
            for z in (0.1,):
                met += bolts(f"sb{k}{i}", [(x - bw / 2 - 0.12, by + bh / 2 + 0.06), (x + bw / 2 + 0.12, by + bh / 2 + 0.06)], 0.14, "#9999aa", 0.014, 0.03)
    # conduit bundle up the right side
    for j, (px, m, col, r) in enumerate(((1.45, MET, MET, 0.07), (1.62, MET, "#6c747a", 0.07), (1.79, PLA, "#d8b020", 0.065))):
        (met if m == MET else pla).append(rod(f"pipe{j}", [px, -0.1, 0.15], [px, H + 0.1, 0.15], r, col, round=0))
    for j, y in enumerate((0.35, 1.05, 1.75, 2.45, 3.15)):
        met += [c(f"strap{j}", [1.62, y, 0.225], [0.54, 0.05, 0.04], "#3a4046", round=0),
                c(f"legL{j}", [1.37, y, 0.15], [0.04, 0.05, 0.12], "#3a4046", round=0),
                c(f"legR{j}", [1.87, y, 0.15], [0.04, 0.05, 0.12], "#3a4046", round=0)]
        met += bolts(f"sbt{j}", [(1.5, y), (1.74, y)], 0.245, "#9999aa", 0.012, 0.02)
    # horizontal cable run between floors and a service box
    pla.append(rod("run", [-2.1, 1.66, 0.13], [1.3, 1.66, 0.13], 0.035, "#c9a21a", round=0))
    for j, x in enumerate((-1.7, -0.7, 0.3, 1.2)):
        met.append(c(f"runclamp{j}", [x, 1.66, 0.18], [0.07, 0.1, 0.05], "#3a4046", round=0))
    pla += [c("box", [-1.82, 2.4, 0.15], [0.2, 0.3, 0.1], "#d8b020", round=0.01),
            c("boxlid", [-1.82, 2.4, 0.2], [0.14, 0.24, 0.02], "#b89418", round=0)]
    return module(W, H, [("Concrete", 0.9, 0, con), ("Metal", 0.55, 0.8, met), ("Glass", 0.1, 0, gla), ("Plastic", 0.5, 0, pla)])


def slab():
    W, H = 3.0, 3.0
    CON, MET, PLA = "#8a8984", "#505860", "#d8b020"
    con = [c("slab", [0, 1.44, 0], [W, 2.88, 0.4], CON, round=0.005),
           c("ledge", [0, 2.94, 0], [W, 0.12, 0.56], "#9a9992", round=0.01)]
    for z in (0.2, -0.2):
        for y in (0.9, 1.9):
            con.append(c(f"seam{y}{z}", [0, y, z], [W, 0.025, 0.04], "#6c6b66", mode="sub", round=0))
        for x in (-1.2, -0.45, 0.45, 1.2):
            for y in (0.45, 1.4, 2.4):
                con.append(rod(f"tie{x}{y}{z}", [x, y, z - 0.02 * (1 if z > 0 else -1)], [x, y, z + 0.02 * (1 if z > 0 else -1)], 0.025, "#222222", mode="sub", round=0))
        con.append(c(f"drip{z}", [0, 2.885, z * 1.15], [W, 0.02, 0.03], "#222222", mode="sub", round=0))
    for i, (x, h, w) in enumerate(((-1.2, 0.8, 0.12), (-0.3, 0.55, 0.08), (0.5, 1.0, 0.1), (1.25, 0.6, 0.14))):
        con.append(c(f"stain{i}", [x, 2.88 - h / 2, 0.2], [w, h, 0.04], "#5a4e3c", mode="paint", round=0))
    met, pla = [], []
    for j, y in enumerate((0.55, 0.8)):
        met.append(rod(f"hpipe{j}", [-1.6, y, 0.25], [1.6, y, 0.25], 0.065, MET, round=0))
    met.append(rod("vpipe", [-0.9, 0.55, 0.28], [-0.9, 2.7, 0.28], 0.09, "#6a7078", round=0))
    for j, y in enumerate((1.2, 1.9, 2.45)):
        met.append(rod(f"flange{j}", [-0.9, y - 0.03, 0.28], [-0.9, y + 0.03, 0.28], 0.13, "#3a4046", round=0))
        for a in range(4):
            bx, bz = (-0.9 + (0.1 if a % 2 else -0.1) * (a < 2), 0.28 + (0.1 if a % 2 else -0.1) * (a >= 2))
            met.append(rod(f"fb{j}{a}", [bx, y + 0.03, bz], [bx, y + 0.06, bz], 0.014, "#9999aa", round=0))
    for j, y in enumerate((0.3, 1.5, 2.1)):
        met += [c(f"vclamp{j}", [-0.9, y + 0.0, 0.28], [0.22, 0.05, 0.22], "#3a4046", round=0)] if False else []
        met.append(c(f"vstrap{j}", [-0.9, y, 0.25], [0.26, 0.05, 0.28], "#3a4046", round=0) if False else c(f"vleg{j}", [-0.9, y, 0.22], [0.26, 0.05, 0.06], "#3a4046", round=0))
    met += [c("tray_back", [0, 1.65, 0.21], [W, 0.18, 0.02], "#6a7078", round=0),
            c("tray_top", [0, 1.74, 0.255], [W, 0.02, 0.1], "#6a7078", round=0),
            c("tray_bot", [0, 1.56, 0.255], [W, 0.02, 0.1], "#6a7078", round=0)]
    for j in range(7):
        met.append(c(f"rung{j}", [-1.35 + 0.45 * j, 1.65, 0.235], [0.03, 0.16, 0.05], "#3a4046", round=0))
    for j, y in enumerate((1.6, 1.65, 1.7)):
        pla.append(rod(f"cable{j}", [-1.6, y, 0.235], [1.6, y, 0.235], 0.017, ("#d8b020", "#222222", "#b03030")[j], round=0))
    pla.append(rod("ppipe", [0.7, 0.9, 0.24], [0.7, 2.2, 0.24], 0.05, PLA, round=0))
    for j, (bx, by, w, h, col) in enumerate(((0.7, 2.32, 0.34, 0.26, PLA), (1.2, 1.0, 0.28, 0.22, "#2e3a48"))):
        pla += [c(f"box{j}", [bx, by, 0.25], [w, h, 0.12], col, round=0.01),
                c(f"lidgroove{j}", [bx, by, 0.31], [w - 0.06, h - 0.06, 0.012], "#111111", mode="sub", round=0)]
        pla += bolts(f"scr{j}", [(bx - w / 2 + 0.03, by - h / 2 + 0.03), (bx + w / 2 - 0.03, by - h / 2 + 0.03), (bx - w / 2 + 0.03, by + h / 2 - 0.03), (bx + w / 2 - 0.03, by + h / 2 - 0.03)], 0.31, "#555555", 0.012, 0.015)
    met += [c("mbox", [-0.9, 2.78, 0.27], [0.36, 0.26, 0.16], "#6a7078", round=0.01),
            c("mlid", [-0.9, 2.78, 0.355], [0.28, 0.2, 0.012], "#3a4046", round=0)]
    met += bolts("mscr", [(-1.04, 2.68), (-0.76, 2.68), (-1.04, 2.88), (-0.76, 2.88)], 0.35, "#9999aa", 0.012, 0.02)
    pla.append(rod("stub", [1.2, 1.11, 0.24], [1.2, 1.25, 0.24], 0.03, "#2e3a48", round=0) if False else rod("stub", [1.2, 0.5, 0.24], [1.2, 0.89, 0.24], 0.04, "#2e3a48", round=0))
    return module(W, H, [("Concrete", 0.95, 0, con), ("Metal", 0.5, 0.8, met), ("Plastic", 0.5, 0, pla)])


def stack():
    W, D, CH = 6.0, 2.4, 2.6
    RUST, MET = ("#7a4a34", "#5b6068", "#6a5a46"), "#464c52"
    ACC = ("#2f8f8a", "#c8641e")
    metal, acc, gla = [], [], []
    openings = [  # (container, x, y(abs), w, h, face)
        (0, -1.1, 1.1, 1.7, 2.0, 1), (0, 1.5, 1.2, 0.9, 0.7, -1),
        (1, 0.9, 3.9, 1.3, 0.9, 1), (1, -1.4, 3.7, 1.0, 2.0, -1),
        (2, -1.3, 6.5, 1.5, 2.0, 1), (2, 1.6, 6.6, 1.0, 0.8, -1)]
    for k in range(3):
        y0 = CH * k
        lay = metal if k == 0 else acc
        col = RUST[0] if k == 0 else ACC[k - 1]
        metal.append(c(f"core{k}", [0, y0 + CH / 2, 0], [W, CH, D - 0.08], "#3c4248" if k == 0 else "#2a2f33", round=0.005))
        for s in (1, -1):
            lay.append(c(f"rib{k}{s}", [0, y0 + CH / 2, s * (D / 2 - 0.02)], [0.065, CH - 0.3, 0.04], col, round=0.004,
                         repeat={"linear": [47, 1, 1], "steps": [0.12, 0, 0]}))
    for s in (1, -1):  # cut-in openings through ribs and into the core
        for (k, x, y, w, h, f) in openings:
            if f == s:
                for L in (metal, acc):
                    L.append(c(f"cut{k}{x}", [x, y, s * (D / 2 - 0.3)], [w, h, 0.7], "#15181a", mode="sub", round=0))
    for k in range(3):
        y0 = CH * k
        for s in (1, -1):
            zc = s * (D / 2 - 0.075)
            metal += [c(f"railT{k}{s}", [0, y0 + CH - 0.075, zc], [W, 0.15, 0.15], MET, round=0.004),
                      c(f"railB{k}{s}", [0, y0 + 0.075, zc], [W, 0.15, 0.15], MET, round=0.004)]
            for sx in (-1, 1):
                metal.append(c(f"post{k}{s}{sx}", [sx * (W / 2 - 0.075), y0 + CH / 2, zc], [0.15, CH, 0.15], "#3a4046", round=0.004))
                metal.append(c(f"castS{k}{s}{sx}", [sx * (W / 2 - 0.09), y0 + CH - 0.09, s * (D / 2 - 0.09)], [0.18, 0.18, 0.18], "#2c3136", round=0.01))
                metal.append(c(f"castH{k}{s}{sx}", [sx * (W / 2 - 0.09), y0 + CH - 0.09, s * (D / 2 + 0.0)], [0.08, 0.08, 0.02], "#111111", mode="sub", round=0))
        metal.append(c(f"joint{k}", [0, y0, 0], [W, 0.02, D + 0.1], "#111111", mode="sub", round=0)) if k else None
    # patched frames and plates around the openings
    for i, (k, x, y, w, h, f) in enumerate(openings):
        zf = f * (D / 2 + 0.02)
        t = 0.12
        fr = [c(f"ft{i}", [x, y + h / 2 + t / 2, zf], [w + 2 * t, t, 0.1], "#33383d", round=0),
              c(f"fb{i}", [x, y - h / 2 - t / 2, zf], [w + 2 * t, t, 0.1], "#33383d", round=0),
              c(f"fl{i}", [x - w / 2 - t / 2, y, zf], [t, h, 0.1], "#33383d", round=0),
              c(f"fr{i}", [x + w / 2 + t / 2, y, zf], [t, h, 0.1], "#33383d", round=0)]
        metal += fr
        metal += bolts(f"fbo{i}", [(x - w / 2 - t / 2, y + h / 2 + t / 2), (x + w / 2 + t / 2, y + h / 2 + t / 2),
                                   (x - w / 2 - t / 2, y - h / 2 - t / 2), (x + w / 2 + t / 2, y - h / 2 - t / 2)] if f > 0 else [], 0, "#9999aa") if False else []
        for (px, py, pw, ph) in ((x + w / 2 + 0.3, y + h / 2 - 0.2, 0.5, 0.4), (x - w / 2 - 0.25, y - h / 2 + 0.3, 0.4, 0.5)):
            pc = ACC[0] if k != 1 else ACC[1]
            acc.append(c(f"patch{i}{px:.1f}", [px, py, f * (D / 2 + 0.012)], [pw, ph, 0.032], pc, round=0.004))
            for bx in (-1, 1):
                for by in (-1, 1):
                    acc.append(rod(f"pb{i}{px:.1f}{bx}{by}", [px + bx * (pw / 2 - 0.05), py + by * (ph / 2 - 0.05), f * (D / 2 + 0.02)],
                                   [px + bx * (pw / 2 - 0.05), py + by * (ph / 2 - 0.05), f * (D / 2 + 0.045)], 0.014, "#c8c8c0", round=0))
        if h > 1.5:  # door leaf inside the opening, with handle bar
            acc.append(c(f"leaf{i}", [x, y, f * (D / 2 - 0.55)], [w - 0.1, h - 0.1, 0.06], ACC[1] if k == 2 else ACC[0], round=0.004))
            acc.append(c(f"leafdoor{i}", [x + w / 4 + 0.1, y, f * (D / 2 - 0.5)], [0.02, h - 0.2, 0.05], "#222222", mode="sub", round=0))
        else:
            gla.append(c(f"glass{i}", [x, y, f * (D / 2 - 0.5)], [w - 0.06, h - 0.06, 0.03], "#4fa8c0", round=0))
            metal.append(c(f"mull{i}", [x, y, f * (D / 2 - 0.5)], [0.03, h - 0.06, 0.05], "#33383d", round=0))
    # leaf needs support: tie it to the cut floor with a sill bar
    for i, (k, x, y, w, h, f) in enumerate(openings):
        if h > 1.5:
            metal.append(c(f"sill{i}", [x, y - h / 2 + 0.03, f * (D / 2 - 0.45)], [w - 0.06, 0.06, 0.6], "#33383d", round=0))
    return module(W, 3 * CH, [("Metal", 0.6, 0.8, metal), ("Accent", 0.6, 0.4, acc), ("Glass", 0.1, 0, gla)])


for name, fn in (("wall_megablock_facade", megablock), ("wall_slab_conduits", slab), ("wall_container_stack", stack)):
    d = BASE / name / "candidates"
    d.mkdir(exist_ok=True)
    json.dump(fn(), open(d / "c01.json", "w"))
    print(name)
