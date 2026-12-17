"""Space opera: cable gantry, command chair, holo table. python tools/designs/util_cable_gantry.py"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
PEARL, CHROME, BRASS, BLUE, CYAN, DK, GLASS = "#f8f6ef", "#c8ccd2", "#c9a24a", "#1f3f8f", "#8fe8ff", "#20242c", "#9fd8ee"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.012)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0.004)
    return _rod(n, [R(v) for v in a], [R(v) for v in b], R(r), col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.1)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(layers):
    out = []
    for name, rough, met, shapes in layers:
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def ring(n, y0, y1, ro, ri, col, x=0, z=0, **k):
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": [
        rod(n + "o", [x, y0, z], [x, y1, z], ro, col, round=0), rod(n + "i", [x, y0 - 1, z], [x, y1 + 1, z], ri, col, mode="sub", round=0)], **k}


def pol(r, a):
    return r * math.sin(math.radians(a)), r * math.cos(math.radians(a))


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": col, **k}


# ============================================================ cable gantry
def gantry():
    P, CH, BR, AC, GL = [], [], [], [], []
    L, Y0, Y1, D = 3.2, 0.62, 1.0, 0.56
    P.append(c("trough", [0, (Y0 + Y1) / 2, 0], [L, Y1 - Y0, D], PEARL, round=0.02))
    # stepped lid with seams
    P.append(c("lid", [0, 1.03, 0], [L + 0.04, 0.06, D + 0.08], PEARL, round=0.015))
    P.append(c("lid2", [0, 1.08, 0], [L - 0.5, 0.05, 0.4], PEARL, round=0.012))
    P.append(c("lid3", [0, 1.12, 0], [L - 1.2, 0.04, 0.26], PEARL, round=0.01))
    for k in range(-3, 4):
        if k == 0:
            continue
        x = 0.4 * k
        P.append(c(f"sm{k}", [x, 1.07, 0], [0.014, 0.1, D + 0.2], DK, mode="sub", round=0))
        P.append(c(f"sm2{k}", [x, 1.1, 0], [0.012, 0.06, 0.6], DK, mode="sub", round=0)) if abs(x) < 1.3 else None
    # lengthwise lid groove with glow strip
    P.append(c("lg", [0, 1.055, 0.255], [2.8, 0.02, 0.02], DK, mode="sub", round=0))
    GL.append(c("lgg", [0, 1.055, 0.258], [2.76, 0.012, 0.012], CYAN, round=0))
    # front face: recessed panels between ribs, glow strip, blue inlay
    for k in range(-3, 4):
        x = 0.4 * k
        P.append(c(f"fp{k}", [x, 0.82, D / 2], [0.3, 0.2, 0.05], DK, mode="sub", round=0.004))
        AC.append(c(f"fa{k}", [x, 0.82, D / 2 - 0.012], [0.26, 0.16, 0.012], BLUE, round=0.004))
        P.append(c(f"bp{k}", [x, 0.82, -D / 2], [0.3, 0.2, 0.05], DK, mode="sub", round=0.004))
        AC.append(c(f"ba{k}", [x, 0.82, -D / 2 + 0.012], [0.26, 0.16, 0.012], BLUE, round=0.004))
    P.append(c("gs", [0, 0.68, D / 2], [2.9, 0.04, 0.04], DK, mode="sub", round=0))
    GL.append(c("gsg", [0, 0.68, D / 2 - 0.004], [2.86, 0.02, 0.02], CYAN, round=0))
    # chrome end collars with cable ports
    for s in (-1, 1):
        x = 1.57 * s
        CH.append(c(f"ec{s}", [x, 0.81, 0], [0.12, 0.42, D + 0.1], CHROME, round=0.012))
        CH.append(c(f"ecs{s}", [x, 0.81, 0], [0.16, 0.34, D - 0.06], DK, mode="sub", round=0) if False else c(f"ecp{s}", [x + 0.03 * s, 0.81, 0], [0.12, 0.2, 0.34], DK, mode="sub", round=0))
        P.append(c(f"epp{s}", [x + 0.03 * s, 0.81, 0], [0.12, 0.2, 0.34], DK, mode="sub", round=0))
        BR.append(c(f"epb{s}", [x + 0.02 * s, 0.81, 0], [0.04, 0.12, 0.26], BRASS, round=0.006))
        for dz in (-1, 1):
            for dy in (-1, 1):
                BR.append(rod(f"eb{s}{dz}{dy}", [x + 0.06 * s, 0.81 + 0.15 * dy, 0.25 * dz + 0.0], [x + 0.08 * s, 0.81 + 0.15 * dy, 0.25 * dz], 0.022, BRASS, round=0.004) if False else
                          rod(f"eb{s}{dz}{dy}", [x + 0.06 * s, 0.81 + 0.15 * dy, 0.28 * dz], [x + 0.085 * s, 0.81 + 0.15 * dy, 0.28 * dz], 0.022, BRASS))
        # chrome clamp bands over the trough at the ends of the lid
        CH.append(c(f"cb{s}", [1.2 * s, 0.81, 0], [0.1, 0.44, D + 0.04], CHROME, round=0.01))
        for dz in (-1, 1):
            BR.append(c(f"cbr{s}{dz}", [1.2 * s, 0.9, (D / 2 + 0.03) * dz], [0.05, 0.06, 0.02], BRASS, round=0.004))
    # posts: flange, stout drum, collars, glow ring, blue band
    for s in (-1, 1):
        x = 1.0 * s
        CH.append(rod(f"pf{s}", [x, 0, 0], [x, 0.06, 0], 0.36, CHROME, round=0.01))
        P.append(rod(f"pf2{s}", [x, 0.06, 0], [x, 0.12, 0], 0.3, PEARL, round=0.006))
        P.append(rod(f"pd{s}", [x, 0.12, 0], [x, 0.58, 0], 0.19, PEARL, round=0.006))
        CH.append(ring(f"pc{s}", 0.12, 0.2, 0.24, 0.0, CHROME, x=x))
        BR.append(ring(f"pbr{s}", 0.5, 0.56, 0.215, 0.0, BRASS, x=x))
        AC.append(rod(f"pbl{s}", [x, 0.3, 0], [x, 0.36, 0], 0.2, BLUE, round=0))
        GL.append(rod(f"pg{s}", [x, 0.4, 0], [x, 0.42, 0], 0.2, CYAN, round=0))
        for k in range(12):
            a = 30 * k + 15
            px, pz = pol(0.19, a)
            P.append(c(f"fl{s}{k}", [x + px, 0.45, pz], [0.035, 0.12, 0.035], DK, mode="sub", rotate=[0, a, 0], round=0))
            bx, bz = pol(0.31, a)
            BR.append(rod(f"bo{s}{k}", [x + bx, 0.12, bz], [x + bx, 0.14, bz], 0.02, BRASS, round=0))
        for k in range(12):
            a = 30 * k
            px, pz = pol(0.19, a)
            P.append(c(f"fm{s}{k}", [x + px, 0.24, pz], [0.04, 0.1, 0.04], DK, mode="sub", rotate=[0, a, 0], round=0)) if k % 3 == 0 else None
        # saddle under the trough, stepped
        CH.append(c(f"sd{s}", [x, 0.585, 0], [0.62, 0.05, 0.68], CHROME, round=0.01))
        CH.append(c(f"sd2{s}", [x, 0.545, 0], [0.5, 0.04, 0.6], CHROME, round=0.01))
        for dx in (-1, 1):
            for dz in (-1, 1):
                BR.append(rod(f"sb{s}{dx}{dz}", [x + 0.25 * dx, 0.61, 0.3 * dz], [x + 0.25 * dx, 0.635, 0.3 * dz], 0.022, BRASS))
        # knee braces front and back
        for dz in (-1, 1):
            CH.append(c(f"kn{s}{dz}", [x, 0.4, 0.2 * dz], [0.07, 0.3, 0.07], CHROME, rotate=[18 * dz, 0, 0], round=0.006) if False else
                      c(f"kn{s}{dz}", [x, 0.52, 0.2 * dz], [0.06, 0.1, 0.06], CHROME, round=0.004))
    # lid dome junction box
    P.append(lathe("dome", [0, 1.2, 0], [[0.22, -0.04], [0.21, 0.0], [0.17, 0.05], [0.1, 0.08], [0.0, 0.1]], PEARL))
    BR.append(ring("domer", 1.14, 1.17, 0.26, 0.2, BRASS))
    CH.append(ring("domec", 1.14, 1.15, 0.31, 0.26, CHROME))
    GL.append(rod("domeg", [0, 1.24, 0], [0, 1.31, 0], 0.045, CYAN, round=0.01))
    P.append(rod("domeg0", [0, 1.22, 0], [0, 1.25, 0], 0.07, PEARL, round=0.004) if False else rod("domes", [0, 1.17, 0], [0, 1.2, 0], 0.18, PEARL, round=0))
    for k in range(8):
        a = 45 * k
        px, pz = pol(0.2, a)
        BR.append(rod(f"dbo{k}", [px, 1.17, pz], [px, 1.19, pz], 0.012, BRASS, round=0)) if False else None
    return module([("Pearl", 0.5, 0.0, P), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Accent", 0.6, 0, AC), ("Glow", 0.2, 0, GL)])


# ============================================================ command chair
def chair():
    P, CH, BR, AC, GL = [], [], [], [], []
    # drum base
    CH.append(rod("bf", [0, 0, 0], [0, 0.05, 0], 0.4, CHROME, round=0.008))
    P.append(rod("bd", [0, 0.05, 0], [0, 0.3, 0], 0.34, PEARL, round=0.006))
    for k in range(16):
        a = 22.5 * k + 11
        px, pz = pol(0.34, a)
        P.append(c(f"fl{k}", [px, 0.2, pz], [0.04, 0.14, 0.04], DK, mode="sub", rotate=[0, a, 0], round=0))
    GL.append(rod("bg", [0, 0.12, 0], [0, 0.14, 0], 0.345, CYAN, round=0))
    BR.append(ring("bb", 0.28, 0.33, 0.37, 0.0, BRASS))
    CH.append(rod("nk", [0, 0.33, 0], [0, 0.4, 0], 0.26, CHROME, round=0.006))
    for k in range(8):
        a = 45 * k
        px, pz = pol(0.38, a)
        CH.append(rod(f"bh{k}", [px, 0.05, pz], [px, 0.07, pz], 0.0, CHROME, round=0)) if False else None
    # seat shell on base
    P.append(c("seat", [0, 0.47, 0.05], [0.66, 0.14, 0.64], PEARL, round=0.025))
    CH.append(c("seatr", [0, 0.405, 0.05], [0.7, 0.03, 0.68], CHROME, round=0.01))
    P.append(c("seatg", [0, 0.44, 0.38], [0.3, 0.05, 0.03], DK, mode="sub", round=0))
    AC.append(c("seatp", [0, 0.575, 0.06], [0.5, 0.07, 0.52], BLUE, round=0.025))
    for k in (-1, 0, 1):
        AC.append(c(f"stg{k}", [0.17 * k, 0.6, 0.06], [0.01, 0.02, 0.4], DK, mode="sub", round=0))
    CH.append(c("seatf", [0, 0.54, 0.34], [0.52, 0.02, 0.025], CHROME, round=0.004) if False else c("seatf", [0, 0.495, 0.375], [0.5, 0.05, 0.03], CHROME, round=0.006))
    # back: group tipped about the seat's rear edge
    B, BC, BB, BA, BG = [], [], [], [], []
    B.append(c("bk", [0, 0.45, 0], [0.66, 0.88, 0.14], PEARL, round=0.02))
    B.append(c("bkc", [0, 0.9, 0], [0.5, 0.1, 0.14], PEARL, round=0.01) if False else c("bkcr", [0, 0.9, 0], [0.5, 0.14, 0.16], PEARL, round=0.015))
    B.append(c("bkin", [0, 0.42, 0.07], [0.36, 0.6, 0.05], DK, mode="sub", round=0.01))
    BA.append(c("bka", [0, 0.42, 0.055], [0.32, 0.56, 0.02], BLUE, round=0.01))
    BG.append(c("bkg", [0, 0.2, 0.072], [0.26, 0.03, 0.01], CYAN, round=0))
    BG.append(c("bkg2", [0, 0.64, 0.072], [0.26, 0.03, 0.01], CYAN, round=0))
    for sx in (-1, 1):
        BC.append(c(f"wing{sx}", [0.35 * sx, 0.55, 0.04], [0.06, 0.62, 0.22], CHROME, round=0.01))
        BC.append(c(f"wnt{sx}", [0.35 * sx, 0.86, 0.04], [0.07, 0.1, 0.24], CHROME, round=0.008))
        B.append(c(f"wsl{sx}", [0.33 * sx, 0.55, 0.06], [0.1, 0.4, 0.04], DK, mode="sub", round=0))
        BB.append(c(f"wbr{sx}", [0.36 * sx, 0.7, 0.155], [0.03, 0.03, 0.02], BRASS, round=0.004))
    BB.append(rod("crest", [0, 0.9, 0.08], [0, 0.9, 0.105], 0.07, BRASS, round=0.004, axis="z") if False else
              {"name": "crest", "brush": "cylinder", "at": [0, 0.97, 0.1], "axis": "z", "radius": 0.07, "size": [0.14, 0.03, 0.14], "color": BRASS, "round": 0.01})
    BC.append(c("crb", [0, 1.0, 0], [0.42, 0.06, 0.12], CHROME, round=0.01) if False else c("crb", [0, 0.99, -0.03], [0.4, 0.05, 0.12], CHROME, round=0.01))
    BG.append(c("crg", [0, 0.95, 0.092], [0.16, 0.012, 0.02], CYAN, round=0))
    piv = [0, 0.4, -0.25]
    for nm, lst, col in (("Pearl", B, 0), ("Chrome", BC, 1), ("Brass", BB, 2), ("Accent", BA, 3), ("Glow", BG, 4)):
        g = {"name": "back" + nm, "at": piv, "rotate": [-9, 0, 0], "children": lst}
        (P, CH, BR, AC, GL)[col].append(g)
    # arms: pedestal, wide pad with control recess, brass knob
    for sx in (-1, 1):
        x = 0.405 * sx
        P.append(c(f"asup{sx}", [x, 0.6, 0.05], [0.14, 0.26, 0.4], PEARL, round=0.015))
        CH.append(c(f"asf{sx}", [x, 0.47, 0.05], [0.17, 0.05, 0.44], CHROME, round=0.008))
        P.append(c(f"arm{sx}", [x, 0.755, 0.05], [0.18, 0.09, 0.62], PEARL, round=0.02))
        CH.append(c(f"armc{sx}", [x, 0.81, 0.05], [0.18, 0.02, 0.6], CHROME, round=0.006) if False else c(f"armc{sx}", [x + 0.0, 0.806, 0.05], [0.185, 0.03, 0.2], CHROME, round=0.006))
        P.append(c(f"armr{sx}", [x, 0.8, 0.18], [0.12, 0.03, 0.26], DK, mode="sub", round=0.004))
        AC.append(c(f"armp{sx}", [x, 0.79, 0.18], [0.1, 0.02, 0.24], BLUE, round=0.004))
        for k in range(3):
            GL.append(c(f"btn{sx}{k}", [x + 0.025 * (k - 1), 0.806, 0.14 + 0.0], [0.018, 0.012, 0.05], CYAN, round=0.003))
        BR.append(rod(f"dial{sx}", [x, 0.8, 0.24], [x, 0.825, 0.24], 0.025, BRASS, round=0.004))
        BR.append({"name": f"knob{sx}", "brush": "cylinder", "at": [x, 0.755, 0.375], "axis": "z", "radius": 0.05, "size": [0.1, 0.05, 0.1], "color": BRASS, "round": 0.008})
        CH.append(c(f"aend{sx}", [x, 0.755, 0.355], [0.19, 0.1, 0.03], CHROME, round=0.008))
        P.append(c(f"asl{sx}", [x + 0.09 * sx, 0.74, 0.0], [0.02, 0.04, 0.3], DK, mode="sub", round=0))
        BR.append(c(f"aj{sx}", [x, 0.755, -0.265], [0.19, 0.1, 0.03], BRASS, round=0.008))
    return module([("Pearl", 0.5, 0.0, P), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Accent", 0.6, 0, AC), ("Glow", 0.2, 0, GL)])


# ============================================================ holo table
def table():
    P, CH, BR, AC, GL, GS = [], [], [], [], [], []
    CH.append(rod("pl", [0, 0, 0], [0, 0.06, 0], 0.86, CHROME, round=0.008))
    P.append(rod("pl2", [0, 0.06, 0], [0, 0.12, 0], 0.76, PEARL, round=0.006))
    P.append(lathe("ped", [0, 0.5, 0], [[0.72, -0.38], [0.6, -0.3], [0.52, -0.15], [0.5, 0.0], [0.52, 0.15], [0.6, 0.3], [0.72, 0.38]], PEARL))
    for k in range(16):
        a = 22.5 * k
        px, pz = pol(0.5, a)
        P.append(c(f"fl{k}", [px, 0.5, pz], [0.05, 0.36, 0.05], DK, mode="sub", rotate=[0, a, 0], round=0))
    for k in range(8):
        a = 45 * k + 22.5
        px, pz = pol(0.5, a)
        P.append(c(f"ws{k}", [px, 0.5, pz], [0.1, 0.34, 0.07], DK, mode="sub", rotate=[0, a, 0], round=0))
        px, pz = pol(0.49, a)
        GL.append(c(f"wg{k}", [px, 0.5, pz], [0.06, 0.28, 0.03], CYAN, rotate=[0, a, 0], round=0))
        bx, bz = pol(0.68, a)
        BR.append(rod(f"bo{k}", [bx, 0.12, bz], [bx, 0.14, bz], 0.025, BRASS, round=0.003))
    BR.append(ring("cl1", 0.12, 0.2, 0.76, 0.0, BRASS)) if False else BR.append(ring("cl1", 0.12, 0.19, 0.75, 0.0, BRASS))
    AC.append(rod("ab", [0, 0.44, 0], [0, 0.5, 0], 0.51, BLUE, round=0)) if False else AC.append(ring("ab", 0.2, 0.25, 0.7, 0.64, BLUE))
    CH.append(rod("cl2", [0, 0.82, 0], [0, 0.88, 0], 0.66, CHROME, round=0.004))
    # underskirt and top
    CH.append(rod("sk", [0, 0.88, 0], [0, 0.93, 0], 0.88, CHROME, round=0.006))
    P.append(rod("tp", [0, 0.93, 0], [0, 1.1, 0], 1.0, PEARL, round=0.01))
    BR.append(ring("tb", 0.97, 1.0, 1.015, 0.0, BRASS)) if False else BR.append(ring("tb", 0.97, 1.0, 1.015, 0.0, BRASS))
    AC.append(ring("ta", 1.0, 1.04, 1.017, 0.0, BLUE)) if False else None
    for k in range(24):
        a = 15 * k
        px, pz = pol(0.99, a)
        P.append(c(f"nt{k}", [px, 1.1, pz], [0.12, 0.05, 0.05], DK, mode="sub", rotate=[0, a, 0], round=0))
    # dish cut, chrome lip, glass floor, glow rings, emitter
    P.append(rod("dc", [0, 1.0, 0], [0, 1.3, 0], 0.7, DK, mode="sub", round=0))
    CH.append(ring("lip", 1.1, 1.13, 0.77, 0.7, CHROME))
    BR.append(ring("lip2", 1.1, 1.12, 0.82, 0.77, BRASS))
    GS.append(rod("gl", [0, 0.99, 0], [0, 1.03, 0], 0.7, GLASS, round=0))
    GL.append(ring("gr1", 1.03, 1.045, 0.62, 0.58, CYAN))
    GL.append(ring("gr2", 1.03, 1.045, 0.46, 0.43, CYAN))
    GL.append(ring("gr3", 1.03, 1.045, 0.3, 0.27, CYAN))
    CH.append(lathe("em", [0, 1.1, 0], [[0.19, -0.06], [0.17, -0.02], [0.12, 0.0], [0.07, 0.03], [0.0, 0.05]], CHROME))
    GL.append(rod("emg", [0, 1.13, 0], [0, 1.17, 0], 0.05, CYAN, round=0.01))
    for k in range(12):
        a = 30 * k + 15
        px, pz = pol(0.88, a)
        P.append(c(f"cp{k}", [px, 1.1, pz], [0.1, 0.03, 0.07], DK, mode="sub", rotate=[0, a, 0], round=0.004))
        px, pz = pol(0.88, a)
        (GL if k % 2 else AC).append(c(f"cc{k}", [px, 1.088, pz], [0.08, 0.012, 0.05], CYAN if k % 2 else BLUE, rotate=[0, a, 0], round=0.003))
    return module([("Pearl", 0.5, 0.0, P), ("Chrome", 0.25, 0.9, CH), ("Brass", 0.3, 0.9, BR), ("Glass", 0.1, 0.0, GS), ("Accent", 0.6, 0, AC), ("Glow", 0.2, 0, GL)])


T = {"architecture/utilities/util_cable_gantry": gantry, "props/furniture/furn_command_chair": chair, "props/furniture/furn_holo_table": table}
if __name__ == "__main__":
    for p, fn in T.items():
        d = ROOT / "space_opera" / p / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(p, nxt)
