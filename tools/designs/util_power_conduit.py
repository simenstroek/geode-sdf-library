"""Space opera batch 64: util_power_conduit, util_coolant_tank, util_reactor_housing. python tools/designs/util_power_conduit.py [conduit tank reactor]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent)]
from roof_vent_stack import c, rod, lathe, rad, module, groove, PEARL, CHROME, BRASS, BLUE, GLOW, REC  # helpers only; its main is guarded
from hand_batch4 import rod as _rod
from render import ROOT


def zrod(n, x, y, z0, z1, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [x, y, z0], [x, y, z1], r, col, **k)


def xrod(n, x0, x1, y, z, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [x0, y, z], [x1, y, z], r, col, **k)


def inset(PS, A, G, n, axis, s, face, c1, y, w, h, gw, gh):
    """recess (cut in the pearl) with blue inlay on its floor and a glow strip; face = signed face coordinate, s = outward sign"""
    def pos(f, t):
        return [c1, y, f] if axis == "z" else [f, y, c1]

    def sz(a, b, d):
        return [a, b, d] if axis == "z" else [d, b, a]
    PS.append(c(n + "s", pos(face, 0), sz(w, h, 0.1), REC, mode="sub", round=0))
    A.append(c(n + "a", pos(face - s * 0.0375, 0), sz(w - 0.04, h - 0.04, 0.025), BLUE, round=0))
    G.append(c(n + "g", pos(face - s * 0.0175, 0), sz(gw, gh, 0.02), GLOW, round=0))


# ============================================================ power conduit run
def conduit():
    P, C, B, A, G, PS = [], [], [], [], [], []
    P.append(c("plate", [0, 0.5, 0], [3.0, 1.0, 0.14], PEARL, round=0.008))
    C.append(c("foot", [0, 0.04, 0], [3.06, 0.08, 0.26], CHROME, round=0.01))
    B.append(c("footb", [0, 0.09, 0], [3.08, 0.02, 0.28], BRASS, round=0.004))
    C.append(c("cap", [0, 1.03, 0], [3.06, 0.06, 0.26], CHROME, round=0.01))
    B.append(c("capb", [0, 0.995, 0], [3.08, 0.02, 0.28], BRASS, round=0.004))
    PS.append(c("footu", [0, 0, 0], [2.6, 0.08, 0.12], REC, mode="sub", round=0))
    # blue light band along the plate face
    inset(PS, A, G, "band", "z", 1, 0.07, 0, 0.72, 2.8, 0.1, 2.7, 0.035)
    # rear panels and bolts
    for i, x in enumerate((-1.0, 0, 1.0)):
        inset(PS, A, G, f"rp{i}", "z", -1, -0.07, x, 0.5, 0.8, 0.6, 0.5, 0.04)
        for sx in (-1, 1):
            for yy in (0.15, 0.85):
                B.append(zrod(f"rb{i}{sx}{yy}", x + sx * 0.45, yy, -0.1, -0.07, 0.03, BRASS))
    # tubes
    for s in (-1, 1):
        for n, y, z, r, xe, cr in (("m", 0.5, 0.21, 0.14, 1.45, 0.18), ("u", 0.9, 0.16, 0.09, 1.42, 0.13), ("l", 0.11, 0.16, 0.09, 1.30, 0.13)):
            P.append(xrod(f"t{n}{s}", 0, s * xe, y, z, r, PEARL, round=0.004))
            a, b = sorted((s * (xe - 0.14), s * xe))
            C.append(xrod(f"co{n}{s}", a, b, y, z, cr, CHROME, round=0.005))
            a, b = sorted((s * (xe - 0.2), s * (xe - 0.14)))
            B.append(xrod(f"br{n}{s}", a, b, y, z, cr + 0.01, BRASS))
        # clamps with brass bolt heads on each run
        for n, y, z, r, cr in (("m", 0.5, 0.21, 0.14, 0.18), ("u", 0.9, 0.16, 0.09, 0.13), ("l", 0.11, 0.16, 0.09, 0.13)):
            a, b = sorted((s * 0.8, s * 0.92))
            C.append(xrod(f"cl{n}{s}", a, b, y, z, cr, CHROME, round=0.005))
            B.append(c(f"clb{n}{s}", [s * 0.86, y + cr + 0.012, z], [0.07, 0.03, 0.07], BRASS, round=0.004))
        # bundle strap, bridge blocks, bolts
        x = s * 1.15
        C.append(c(f"strap{s}", [x, 0.5, 0.375], [0.14, 0.96, 0.06], CHROME, round=0.006))
        for n, y in (("u", 0.9), ("l", 0.11)):
            C.append(c(f"brg{n}{s}", [x, y, 0.3], [0.12, 0.2, 0.12], CHROME, round=0.006))
        for yy in (0.2, 0.5, 0.8):
            B.append(zrod(f"sb{s}{yy}", x, yy, 0.405, 0.44, 0.03, BRASS))
        # junction entry collars
        a, b = sorted((s * 0.45, s * 0.6))
        C.append(xrod(f"ec{s}", a, b, 0.5, 0.21, 0.19, CHROME, round=0.005))
        a, b = sorted((s * 0.6, s * 0.66))
        B.append(xrod(f"eb{s}", a, b, 0.5, 0.21, 0.2, BRASS))
    # junction box
    P.append(c("jb", [0, 0.5, 0.27], [0.9, 0.56, 0.4], PEARL, round=0.008))
    C.append(c("jh", [0, 0.8, 0.27], [0.96, 0.05, 0.46], CHROME, round=0.008))
    for i, z in enumerate((0.15, 0.27, 0.39)):
        C.append(c(f"vs{i}", [0, 0.8, z], [0.6, 0.1, 0.06], REC, mode="sub", round=0))
        G.append(c(f"vg{i}", [0, 0.79, z], [0.56, 0.02, 0.04], GLOW, round=0))
    C.append(c("jf", [0, 0.5, 0.485], [0.94, 0.6, 0.04], CHROME, round=0.006))
    C.append(c("jfo", [0, 0.5, 0.5], [0.76, 0.42, 0.1], REC, mode="sub", round=0))
    inset(PS, A, G, "jp", "z", 1, 0.47, 0, 0.5, 0.64, 0.3, 0.04, 0.2)
    for dx in (-0.2, 0.2):
        G.append(c(f"jg{dx}", [dx, 0.5, 0.4525], [0.04, 0.2, 0.02], GLOW, round=0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.append(zrod(f"jbo{sx}{sy}", sx * 0.425, 0.5 + sy * 0.255, 0.505, 0.535, 0.03, BRASS))
    return module(P + PS, C, B, A, G, ((-1.56, 1.56), (0, 1.1), (-0.2, 0.55)))


# ============================================================ coolant tank
def tank():
    P, C, B, A, G, PS = [], [], [], [], [], []
    R = 0.8
    # skid
    P.append(c("skid", [0, 0.14, 0], [2.0, 0.28, 2.0], PEARL, round=0.01))
    B.append(c("skb", [0, 0.265, 0], [2.02, 0.03, 2.02], BRASS, round=0.004))
    PS.append(c("sku", [0, 0.0, 0], [1.5, 0.2, 1.5], REC, mode="sub", round=0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            C.append(c(f"cc{sx}{sz}", [sx * 0.88, 0.14, sz * 0.88], [0.28, 0.3, 0.28], CHROME, round=0.012))
    for s in (-1, 1):
        for t in (-0.47, 0.47):
            inset(PS, A, G, f"pz{s}{t}", "z", s, s * 1.0, t, 0.14, 0.52, 0.14, 0.34, 0.025)
            inset(PS, A, G, f"px{s}{t}", "x", s, s * 1.0, t, 0.14, 0.52, 0.14, 0.34, 0.025)
    # plinth and body
    C.append(rod("pl", 0.28, 0.4, 0.93, CHROME, round=0.01))
    B.append(rod("plb", 0.4, 0.43, 0.94, BRASS))
    P.append(rod("body", 0.43, 2.32, R, PEARL, round=0.01))
    bands = (0.95, 1.55, 2.05)
    for i, y in enumerate(bands):
        C.append(rod(f"ba{i}", y, y + 0.12, R + 0.05, CHROME, round=0.008))
        A.append(rod(f"bb{i}", y + 0.12, y + 0.15, R + 0.055, BLUE))
        B.append(rod(f"bc{i}", y + 0.15, y + 0.18, R + 0.06, BRASS))
        C.append(rod(f"bd{i}", y - 0.03, y, R + 0.06, CHROME, round=0.004))
    groove(PS, G, "gt", 2.25, 2.31, R + 0.01, R - 0.06)
    # fluting between the bands
    for sec, (y0, y1, skip) in enumerate(((0.5, 0.88, True), (1.15, 1.48, True), (1.73, 2.0, False))):
        for k in range(24):
            ang = 15 * k
            if skip and abs((ang - 90 + 180) % 360 - 180) < 28:
                continue
            PS.append(rad(f"fl{sec}_{k}", R, ang, (y0 + y1) / 2, [0.1, y1 - y0, 0.13], REC, mode="sub", round=0))
    # hatch (front, low)
    yh = 0.66
    PS.append(zrod("hc", 0, yh, 0.70, 0.9, 0.23, REC, mode="sub"))
    C.append(zrod("hr", 0, yh, 0.72, 0.86, 0.235, CHROME, round=0.005))
    C.append(zrod("hi", 0, yh, 0.8, 0.9, 0.185, REC, mode="sub"))
    C.append(zrod("hg0", 0, yh, 0.77, 0.82, 0.15, REC, mode="sub"))
    C.append(zrod("hd", 0, yh, 0.77, 0.8, 0.1, CHROME))
    G.append(zrod("hgr", 0, yh, 0.775, 0.795, 0.148, GLOW))
    G.append(zrod("hgi", 0, yh, 0.77, 0.8, 0.102, GLOW, mode="sub"))
    B.append(c("hh", [0, yh, 0.83], [0.2, 0.05, 0.06], BRASS, round=0.006))
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        B.append(zrod(f"hb{k}", 0.21 * math.cos(a), yh + 0.21 * math.sin(a), 0.86, 0.89, 0.03, BRASS))
    for s in (-1, 1):
        B.append(c(f"hn{s}", [s * 0.29, yh, 0.76], [0.06, 0.2, 0.1], BRASS, round=0.006))
    # gauge (front, middle)
    yg = 1.315
    PS.append(zrod("gc", 0, yg, 0.70, 0.9, 0.175, REC, mode="sub"))
    C.append(zrod("gr", 0, yg, 0.72, 0.86, 0.18, CHROME, round=0.005))
    C.append(zrod("gi", 0, yg, 0.75, 0.9, 0.13, REC, mode="sub"))
    G.append(zrod("gl", 0, yg, 0.74, 0.79, 0.128, GLOW))
    A.append(c("gn", [0.03, yg + 0.03, 0.805], [0.025, 0.1, 0.03], BLUE, rotate=[0, 0, -30], round=0))
    B.append(zrod("gh", 0, yg, 0.79, 0.82, 0.03, BRASS))
    for k in range(5):
        a = math.radians(30 + 30 * k)
        B.append(zrod(f"gt{k}", 0.155 * math.cos(a), yg + 0.155 * math.sin(a), 0.86, 0.885, 0.025, BRASS))
    # side and rear pipes with flanges
    C.append(xrod("sp", 0.7, 0.96, 1.31, 0, 0.11, CHROME, round=0.005))
    B.append(xrod("spf", 0.95, 0.99, 1.31, 0, 0.17, BRASS))
    A.append({"name": "spv", "brush": "sphere", "at": [0.88, 1.31, 0], "size": [0.2, 0.2, 0.2], "color": BLUE})
    C.append(xrod("sq", -0.96, -0.7, 0.69, 0, 0.11, CHROME, round=0.005))
    B.append(xrod("sqf", -0.99, -0.95, 0.69, 0, 0.17, BRASS))
    for y in (0.69, 1.31):
        C.append(zrod(f"rp{y}", 0, y, -0.96, -0.7, 0.11, CHROME, round=0.005))
        B.append(zrod(f"rf{y}", 0, y, -0.99, -0.95, 0.17, BRASS))
    G.append(zrod("rg", 0, 1.31, -0.995, -0.97, 0.1, GLOW))
    # dome and filler
    C.append(lathe("dome", 2.32, [(R + 0.04, 0), (R + 0.06, 0.03), (0.8, 0.12), (0.62, 0.24), (0.3, 0.32), (0.0, 0.34)], CHROME))
    for k in range(8):
        a = 45 * k + 22.5
        C.append(rad(f"ds{k}", 0.79, a, 2.42, [0.1, 0.05, 0.13], REC, mode="sub", round=0))
        G.append(rad(f"dg{k}", 0.755, a, 2.42, [0.025, 0.03, 0.09], GLOW, round=0))
    C.append(rod("fc", 2.6, 2.72, 0.16, CHROME, round=0.006))
    B.append(rod("fb", 2.72, 2.77, 0.19, BRASS, round=0.004))
    A.append({"name": "fbead", "brush": "sphere", "at": [0, 2.83, 0], "size": [0.14, 0.14, 0.14], "color": BLUE})
    return module(P + PS, C, B, A, G, ((-1.1, 1.1), (0, 3.0), (-1.1, 1.1)))


# ============================================================ reactor housing
def reactor():
    P, C, B, A, G, PS = [], [], [], [], [], []
    P.append(c("pl", [0, 0.08, 0], [2.3, 0.16, 1.9], PEARL, round=0.008))
    B.append(c("plb", [0, 0.18, 0], [2.32, 0.04, 1.92], BRASS, round=0.004))
    C.append(c("st", [0, 0.26, 0], [2.14, 0.12, 1.74], CHROME, round=0.01))
    PS.append(c("plu", [0, 0, 0], [1.9, 0.2, 1.5], REC, mode="sub", round=0))
    P.append(c("body", [0, 1.25, 0], [2.0, 1.9, 1.6], PEARL, round=0.01))
    C.append(c("corn", [0, 2.25, 0], [2.12, 0.1, 1.72], CHROME, round=0.01))
    B.append(c("cornb", [0, 2.315, 0], [2.14, 0.03, 1.74], BRASS, round=0.004))
    P.append(c("cap", [0, 2.4, 0], [1.7, 0.14, 1.3], PEARL, round=0.01))
    for i, x in enumerate((-0.36, -0.12, 0.12, 0.36)):
        PS.append(c(f"ts{i}", [x, 2.47, 0], [0.12, 0.1, 0.9], REC, mode="sub", round=0))
        G.append(c(f"tg{i}", [x, 2.44, 0], [0.06, 0.02, 0.8], GLOW, round=0))
    for s in (-1, 1):
        C.append(lathe(f"stk{s}", 2.47, [(0.26, 0), (0.28, 0.03), (0.28, 0.06), (0.2, 0.09), (0.0, 0.1)], CHROME, x=s * 0.65))
        B.append(rod(f"stb{s}", 2.45, 2.48, 0.3, BRASS, x=s * 0.65))
    # round window with core
    yw = 1.4
    PS.append(zrod("wc", 0, yw, -0.15, 0.95, 0.5, REC, mode="sub"))
    C.append(zrod("wr", 0, yw, 0.74, 0.85, 0.64, CHROME, round=0.005))
    C.append(zrod("wo", 0, yw, 0.7, 0.9, 0.5, REC, mode="sub"))
    B.append(zrod("wb", 0, yw, 0.85, 0.87, 0.56, BRASS))
    B.append(zrod("wbo", 0, yw, 0.8, 0.9, 0.5, REC, mode="sub"))
    for k in range(12):
        a = math.radians(30 * k + 15)
        B.append(zrod(f"wbl{k}", 0.6 * math.cos(a), yw + 0.6 * math.sin(a), 0.85, 0.88, 0.03, BRASS))
    for i, x in enumerate((-0.32, -0.16, 0, 0.16, 0.32)):
        h = 2 * math.sqrt(0.6 ** 2 - x ** 2)
        C.append(c(f"gb{i}", [x, yw, 0.8], [0.05, h, 0.06], CHROME, round=0.004))
    C.append(zrod("bk", 0, yw, -0.16, -0.05, 0.49, CHROME, round=0.005))
    G.append(zrod("bkg", 0, yw, -0.06, -0.04, 0.4, GLOW))
    G.append(zrod("bki", 0, yw, -0.07, -0.03, 0.3, GLOW, mode="sub"))
    G.append(rod("col", yw - 0.54, yw + 0.54, 0.09, GLOW, z=0.15))
    G.append({"name": "core", "brush": "sphere", "at": [0, yw, 0.15], "size": [0.5, 0.5, 0.5], "color": GLOW})
    # front: hatches and glow columns
    for s in (-1, 1):
        x = s * 0.55
        PS.append(c(f"hs{s}", [x, 0.62, 0.8], [0.5, 0.34, 0.12], REC, mode="sub", round=0))
        C.append(c(f"hd{s}", [x, 0.62, 0.78], [0.46, 0.3, 0.07], CHROME, round=0.006))
        C.append(c(f"hsl{s}", [x, 0.62, 0.815], [0.3, 0.04, 0.04], REC, mode="sub", round=0))
        G.append(c(f"hg{s}", [x, 0.62, 0.81], [0.28, 0.025, 0.03], GLOW, round=0))
        B.append(c(f"hh{s}", [x - s * 0.1, 0.62, 0.84], [0.05, 0.14, 0.05], BRASS, round=0.005))
        for sx in (-1, 1):
            for sy in (-1, 1):
                B.append(zrod(f"hb{s}{sx}{sy}", x + sx * 0.18, 0.62 + sy * 0.11, 0.815, 0.845, 0.03, BRASS))
        inset(PS, A, G, f"cs{s}", "z", 1, 0.8, s * 0.88, 1.25, 0.12, 1.5, 0.03, 1.3)
    # sides: recessed fin panels
    for s in (-1, 1):
        inset(PS, A, G, f"sd{s}", "x", s, s * 1.0, 0, 1.25, 1.1, 1.5, 0.03, 1.3)
        for i in range(7):
            C.append(c(f"fn{s}{i}", [s * 1.0, 0.7 + 0.2 * i, 0], [0.14, 0.09, 1.0], CHROME, round=0.006))
    # rear hatches
    for s in (-1, 1):
        x = s * 0.5
        PS.append(c(f"rs{s}", [x, 1.25, -0.8], [0.7, 0.9, 0.12], REC, mode="sub", round=0))
        C.append(c(f"rd{s}", [x, 1.25, -0.78], [0.64, 0.84, 0.07], CHROME, round=0.006))
        C.append(c(f"rsl{s}", [x, 1.25, -0.815], [0.04, 0.6, 0.04], REC, mode="sub", round=0))
        G.append(c(f"rg{s}", [x, 1.25, -0.81], [0.025, 0.56, 0.03], GLOW, round=0))
        for sx in (-1, 1):
            for yy in (0.9, 1.25, 1.6):
                B.append(zrod(f"rb{s}{sx}{yy}", x + sx * 0.26, yy, -0.845, -0.815, 0.03, BRASS))
    return module(P + PS, C, B, A, G, ((-1.2, 1.2), (0, 2.7), (-1.0, 1.0)))


T = {"conduit": ("architecture/utilities/util_power_conduit", conduit), "tank": ("architecture/utilities/util_coolant_tank", tank), "reactor": ("architecture/utilities/util_reactor_housing", reactor)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = ROOT / "space_opera" / name / "candidates"
        d.mkdir(exist_ok=True)
        json.dump(fn(), open(d / "c01.json", "w"))
        print(name, "c01.json")
