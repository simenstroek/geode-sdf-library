"""Classic futurism batch 92: computer bank, telescope dome, jukebox.
    python tools/designs/tech_computer_bank.py [bank|dome|juke] [cNN]   -> writes candidates/cNN.json
"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2] / "classic_futurism" / "props" / "tech"
WH, TQ, CO, YE, CH, CH2, GL = "#f7f6f0", "#2fc4c0", "#ff6f5e", "#ffd23f", "#eef2f4", "#d6dde1", "#8fe3f0"


def cube(n, at, size, c, **k):
    return {"name": n, "brush": "cube", "at": at, "size": size, "color": c, "round": k.pop("round", 0.02), "blend": 0, **k}


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, "round": k.pop("round", 0.02), "blend": 0, **k}


def ball(n, at, d, c, **k):
    return {"name": n, "brush": "sphere", "at": at, "size": d, "color": c, "blend": 0, **k}


def lathe(n, at, prof, c, **k):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": c, "blend": 0, **k}


def group(n, kids, **k):
    return {"name": n, "at": k.pop("at", [0, 0, 0]), **k, "children": kids}


def layer(n, s, rough=0.4, metal=0.0):
    return {"name": n, "roughness": rough, "metallic": metal, "shapes": s}


def zrod(n, x, y, z0, z1, r, c, **k):
    return rod(n, [x, y, z0], [x, y, z1], r, c, **k)


def reel(P, M, A, tag, x, y, zf, r=0.25):
    """Round tape-reel recess in the front face at z=zf, filled with a chrome spoked reel."""
    P.append(zrod(f"rec{tag}", x, y, zf - 0.05, zf + 0.05, r, WH, mode="sub", round=0))
    M.append(zrod(f"reel{tag}", x, y, zf - 0.06, zf - 0.01, r - 0.04, CH, round=0.05))
    M.append(group(f"ring{tag}", [zrod("o", x, y, zf - 0.01, zf + 0.012, r + 0.05, CH),
                                  zrod("i", x, y, zf - 0.05, zf + 0.05, r, CH, mode="sub", round=0)]))
    for i in range(5):
        a = math.radians(72 * i)
        M.append(zrod(f"hole{tag}{i}", x + 0.14 * math.sin(a), y + 0.14 * math.cos(a), zf - 0.1, zf + 0.05, 0.045, CH, mode="sub", round=0))
    A.append(zrod(f"hub{tag}", x, y, zf - 0.02, zf + 0.015, 0.065, CO))


def bank():
    P, M, G, A = [], [], [], []
    A.append(cube("plinth", [0, 0.1, 0], [2.4, 0.2, 0.9], TQ, round=0.1))
    M.append(cube("kick", [0, 0.1, 0.455], [2.3, 0.06, 0.012], CH, round=0.05))
    for cx in (-0.8, 0, 0.8):
        h = 0.84 if cx > 0.5 else 1.42
        P.append(cube(f"cab{cx}", [cx, 0.2 + h / 2, 0], [0.76, h, 0.8], WH, round=0.1))
        A.append(cube(f"band{cx}", [cx, 1.56, 0], [0.78, 0.05, 0.82], YE if cx else CO, round=0.05))
        # back: recessed louvre panel in chrome
        P.append(cube(f"bk{cx}", [cx, 0.9, -0.4], [0.58, 1.0, 0.08], WH, mode="sub", round=0))
        M.append(cube(f"bkp{cx}", [cx, 0.9, -0.375], [0.56, 0.98, 0.03], CH2, round=0.05))
        for k in range(11):
            M.append(cube(f"bkv{cx}{k}", [cx, 0.5 + 0.08 * k, -0.38], [0.46, 0.03, 0.06], CH2, mode="sub", round=0))
        A.append(cube(f"bkstripe{cx}", [cx, 0.36, -0.405], [0.62, 0.05, 0.012], TQ, round=0.1))
    # cabinet 1: two reels, vent slots
    reel(P, M, A, "a", -0.8, 1.2, 0.4)
    reel(P, M, A, "b", -0.8, 0.7, 0.4)
    for k in range(3):
        P.append(cube(f"c1s{k}", [-0.8, 0.27 + 0.05 * k, 0.4], [0.5, 0.025, 0.07], WH, mode="sub", round=0))
    # cabinet 2: window + button bay
    P.append(cube("bay", [0, 0.82, 0.4], [0.64, 0.8, 0.1], WH, mode="sub", round=0))
    cols = (CO, YE, TQ, WH)
    for i in range(4):
        for j in range(6):
            A.append(zrod(f"btn{i}{j}", -0.21 + 0.14 * i, 0.5 + 0.13 * j, 0.33, 0.402, 0.04, cols[(i + j) % 4], round=0.1))
    P.append(cube("win", [0, 1.4, 0.4], [0.6, 0.15, 0.1], WH, mode="sub", round=0))
    G.append(cube("glass", [0, 1.4, 0.375], [0.58, 0.13, 0.07], GL, round=0.1))
    for k in range(3):
        P.append(cube(f"c2s{k}", [0, 0.27 + 0.05 * k, 0.4], [0.5, 0.025, 0.07], WH, mode="sub", round=0))
    # cabinet 3: big reel, sloped console, hood with lamps
    reel(P, M, A, "c", 0.8, 0.58, 0.4, 0.23)
    A.append(cube("c3stripe", [0.8, 0.93, 0.4], [0.7, 0.05, 0.012], YE, round=0.1))
    P.append(cube("hood", [0.8, 1.33, -0.2], [0.76, 0.58, 0.4], WH, round=0.1))
    P.append(cube("wedge", [0.8, 1.09, 0.125], [0.76, 0.1, 0.25], WH, round=0.05))
    for i in (-1, 0, 1):
        A.append(zrod(f"lamp{i}", 0.8 + 0.2 * i, 1.46, -0.03, 0.04, 0.05, (CO, YE, TQ)[i + 1], round=0.1))
    panel = [cube("pn", [0, 0, 0], [0.7, 0.08, 0.6], WH, round=0.1),
             cube("scr", [0, 0.04, -0.1], [0.4, 0.06, 0.2], WH, mode="sub", round=0)]
    pm = [cube("lip", [0, 0.0, 0.3], [0.72, 0.06, 0.03], CH, round=0.2)]
    pg = [cube("scrg", [0, 0.025, -0.1], [0.38, 0.04, 0.18], GL, round=0.1)]
    pa = [rod(f"sw{i}", [-0.24 + 0.12 * i, 0.03, 0.14], [-0.24 + 0.12 * i, 0.09, 0.14], 0.035, (CO, YE, TQ, CO, YE)[i], round=0.15) for i in range(5)]
    pa += [rod(f"sw2{i}", [-0.24 + 0.12 * i, 0.03, 0.22], [-0.24 + 0.12 * i, 0.07, 0.22], 0.03, (YE, TQ, CO, YE, TQ)[i], round=0.15) for i in range(5)]
    fr = dict(at=[0.8, 1.2, 0.18], rotate=[35, 0, 0])
    P.append(group("slopeP", panel, **fr)); M.append(group("slopeM", pm, **fr))
    G.append(group("slopeG", pg, **fr)); A.append(group("slopeA", pa, **fr))
    # sides: vents and inlay panels
    for s in (-1, 1):
        x = 1.18 * s
        for k in range(6):
            P.append(cube(f"sv{s}{k}", [x, 0.32 + 0.1 * k, 0.05], [0.06, 0.035, 0.5], WH, mode="sub", round=0))
        P.append(cube(f"sp{s}", [x, 1.12, 0.0], [0.06, 0.5, 0.56], WH, mode="sub", round=0))
        A.append(cube(f"spf{s}", [x, 1.12, 0.0], [0.04, 0.46, 0.52], TQ if s < 0 else CO, round=0.1))
        M.append(cube(f"spm{s}", [x + 0.015 * s, 1.12, 0.0], [0.03, 0.2, 0.3], CH, round=0.2))
    # cap, collar, beacon
    P.append(cube("cap", [0, 1.67, 0], [2.4, 0.1, 0.88], WH, round=0.1))
    P.append(cube("cap2", [0, 1.755, 0], [2.3, 0.08, 0.74], WH, round=0.1))
    A.append(cube("capstripe", [0, 1.7, 0], [2.42, 0.03, 0.9], TQ, round=0.05))
    M.append(rod("collar", [0, 1.79, 0], [0, 1.83, 0], 0.25, CH, round=0.1))
    A.append(lathe("beacon", [0, 1.9, 0], [[0.21, -0.07], [0.21, -0.02], [0.15, 0.04], [0.0, 0.08]], CO))
    return {"layers": [layer("Metal", M, 0.2, 0.7), layer("Plastic", P, 0.3), layer("Glass", G, 0.1), layer("Accent", A, 0.3)]}


def dome():
    P, M = [], []
    P.append(rod("base", [0, 0, 0], [0, 0.32, 0], 0.78, WH, round=0.1))
    for i in range(12):
        a = 30 * i
        P.append(cube(f"notch{i}", [0.78 * math.sin(math.radians(a)), 0.16, 0.78 * math.cos(math.radians(a))], [0.14, 0.12, 0.1], WH, rotate=[0, a, 0], mode="sub", round=0))
        P.append(cube(f"nplug{i}", [0.755 * math.sin(math.radians(a)), 0.16, 0.755 * math.cos(math.radians(a))], [0.1, 0.08, 0.06], (CO, YE, TQ)[i % 3], rotate=[0, a, 0], round=0.1))
    P.append(rod("step", [0, 0.32, 0], [0, 0.42, 0], 0.72, TQ, round=0.1))
    M.append(rod("collar", [0, 0.42, 0], [0, 0.53, 0], 0.7, CH, round=0.1))
    for i in range(16):
        a = math.radians(22.5 * i + 11)
        M.append(rod(f"bolt{i}", [0.71 * math.sin(a), 0.43, 0.71 * math.cos(a)], [0.71 * math.sin(a), 0.52, 0.71 * math.cos(a)], 0.035, CH2, round=0.1)) if False else None
    P.append(rod("drum", [0, 0.53, 0], [0, 0.7, 0], 0.7, WH, round=0.05))
    P.append(rod("drumband", [0, 0.7, 0], [0, 0.77, 0], 0.715, CO, round=0.1))
    prof = [[0.69 * math.sqrt(1 - (t / 0.63) ** 2) if t < 0.63 else 0, t] for t in (0, 0.12, 0.24, 0.36, 0.48, 0.56, 0.63)]
    prof = [[round(r, 3), round(t - 0.315, 3)] for r, t in prof]
    P.append(lathe("dome", [0, 0.77 + 0.315, 0], prof, WH))
    # chrome meridian ribs, a little proud of the dome
    prof2 = [[round(r + 0.025, 3), h] for r, h in prof[:-1]] + [[0, prof[-1][1] + 0.025]]
    for k in range(12):
        a = 30 * k + 15
        M.append(group(f"rib{k}", [lathe("sh", [0, 0.77 + 0.315, 0], prof2, CH),
                                   cube("sl", [0, 0.77 + 0.315, 0.5], [0.07, 1.3, 1.0], CH, mode="intersect", round=0)], rotate=[0, a, 0]))
    P.append(cube("slot", [0, 1.4, 0], [0.38, 0.8, 2.0], WH, mode="sub", round=0))
    M.append(cube("slotm", [0, 1.4, 0], [0.38, 0.8, 2.0], CH, mode="sub", round=0))
    # telescope in the slot
    M.append(cube("cradle", [0, 1.0, 0.0], [0.3, 0.12, 0.34], CH, round=0.1))
    M.append(rod("barrel", [0, 1.08, -0.22], [0, 1.24, 0.42], 0.115, CH, round=0.05))
    P.append(rod("band1", [0, 1.1, -0.12], [0, 1.13, -0.06], 0.14, CO, round=0.1))
    P.append(rod("band2", [0, 1.18, 0.18], [0, 1.2, 0.23], 0.14, TQ, round=0.1))
    P.append(rod("cap", [0, 1.24, 0.4], [0, 1.25, 0.46], 0.14, YE, round=0.15))
    M.append(rod("tail", [0, 1.05, -0.25], [0, 1.09, -0.3], 0.14, CH, round=0.1))
    # door on the back of the drum
    return {"layers": [layer("Metal", [m for m in M if m], 0.2, 0.7), layer("Plastic", P, 0.3)]}


def juke():
    P, M, G, A = [], [], [], []
    A.append(cube("plinth", [0, 0.1, 0], [1.16, 0.2, 0.76], TQ, round=0.1))
    M.append(cube("kick", [0, 0.1, 0.385], [1.0, 0.06, 0.012], CH, round=0.05))
    P.append(cube("body", [0, 0.7, 0], [1.1, 1.0, 0.7], WH, round=0.08))
    P.append(zrod("arch", 0, 1.15, -0.35, 0.35, 0.55, WH, round=0.05))
    # arched glass window, chrome frame, record platter behind
    P.append(cube("wsubc", [0, 1.0, 0.35], [0.7, 0.3, 0.2], WH, mode="sub", round=0))
    P.append(cube("wsubl", [0, 1.15, 0.35], [0.7, 0.6, 0.2], WH, mode="sub", round=0)) if False else None
    P.append(cube("wsub", [0, 1.0, 0.35], [0.7, 0.3, 0.2], WH, mode="sub", round=0))
    P.append(zrod("wsubr", 0, 1.15, 0.25, 0.45, 0.35, WH, mode="sub", round=0))
    P.append(cube("wsubb", [0, 1.0, 0.35], [0.7, 0.3, 0.2], WH, mode="sub", round=0)) if False else None
    G.append(cube("glass0", [0, 1.0, 0.32], [0.68, 0.3, 0.04], GL, round=0.05))
    G.append(group("glass1", [zrod("g", 0, 1.15, 0.30, 0.34, 0.34, GL, round=0.05)]))
    M.append(zrod("platter", 0, 1.17, 0.22, 0.28, 0.24, CH2, round=0.1))
    A.append(zrod("label", 0, 1.17, 0.24, 0.29, 0.09, CO, round=0.1))
    M.append(group("frame", [zrod("fo", 0, 1.15, 0.35, 0.385, 0.43, CH), cube("fb", [0, 0.99, 0.367], [0.86, 0.3, 0.035], CH, round=0.02),
                             zrod("fi", 0, 1.15, 0.25, 0.45, 0.35, CH, mode="sub", round=0),
                             cube("fib", [0, 1.0, 0.367], [0.7, 0.3, 0.2], CH, mode="sub", round=0)]))
    # control strip: buttons and coin slot
    for i in range(5):
        A.append(zrod(f"btn{i}", -0.32 + 0.16 * i, 0.77, 0.34, 0.375, 0.04, (CO, YE, TQ, CO, YE)[i], round=0.1))
    A.append(cube("coin", [0.0, 0.7, 0.355], [0.3, 0.025, 0.02], YE, round=0.3)) if False else None
    # speaker grille
    P.append(cube("gsub", [0, 0.48, 0.35], [0.84, 0.4, 0.1], WH, mode="sub", round=0))
    M.append(cube("grille", [0, 0.48, 0.33], [0.82, 0.38, 0.06], CH2, round=0.05))
    for k in range(7):
        M.append(cube(f"gs{k}", [0, 0.32 + 0.053 * k, 0.34], [0.7, 0.03, 0.09], CH2, mode="sub", round=0))
    A.append(cube("gstripe", [0, 0.7, 0.355], [0.9, 0.04, 0.012], CO, round=0.2)) if False else None
    # chrome ribs on the arch
    M.append(group("archrib", [zrod("ro", 0, 1.15, 0.35, 0.37, 0.52, CH), zrod("ri", 0, 1.15, 0.3, 0.4, 0.47, CH, mode="sub", round=0),
                               cube("cut", [0, 0.9, 0.36], [1.2, 0.5, 0.2], CH, mode="intersect", round=0) if False else cube("c2", [0, 0.6, 0.36], [1.2, 1.0, 0.2], CH, mode="sub", round=0)]))
    # sides: chrome ribs, panel inlays
    for s in (-1, 1):
        x = 0.55 * s
        for k in range(3):
            M.append(cube(f"sr{s}{k}", [x, 0.4 + 0.2 * k, 0], [0.025, 0.07, 0.62], CH, round=0.2))
        P.append(cube(f"sp{s}", [x, 1.02, 0], [0.06, 0.4, 0.46], WH, mode="sub", round=0))
        A.append(cube(f"spf{s}", [x, 1.02, 0], [0.04, 0.36, 0.42], TQ if s < 0 else CO, round=0.1))
    A.append(cube("sband", [0, 0.2, 0], [1.12, 0.05, 0.72], YE, round=0.1)) if False else None
    # back: louvre panel
    P.append(cube("bk", [0, 0.8, -0.35], [0.8, 0.9, 0.08], WH, mode="sub", round=0))
    M.append(cube("bkp", [0, 0.8, -0.325], [0.78, 0.88, 0.03], CH2, round=0.05))
    for k in range(9):
        M.append(cube(f"bkv{k}", [0, 0.45 + 0.09 * k, -0.34], [0.64, 0.035, 0.06], CH2, mode="sub", round=0))
    A.append(cube("bkstripe", [0, 1.3, -0.355], [0.8, 0.06, 0.012], CO, round=0.2))
    # crown and top
    A.append(zrod("crown", 0, 1.69, -0.2, 0.2, 0.11, CO, round=0.2))
    M.append(zrod("crownc", 0, 1.69, 0.2, 0.25, 0.08, CH, round=0.2))
    A.append(cube("bodyband", [0, 0.62, 0], [1.12, 0.05, 0.72], YE, round=0.1))
    return {"layers": [layer("Plastic", P, 0.3), layer("Metal", [m for m in M if m], 0.2, 0.7), layer("Glass", G, 0.1), layer("Accent", A, 0.3)]}


T = {"bank": ("tech_computer_bank", bank), "dome": ("tech_telescope_dome", dome), "juke": ("tech_jukebox", juke)}
if __name__ == "__main__":
    which = sys.argv[1:2] or list(T)
    name = sys.argv[2] if len(sys.argv) > 2 else "c01"
    for w in which:
        tid, f = T[w]
        p = ROOT / tid / "candidates"
        p.mkdir(exist_ok=True)
        json.dump(f(), open(p / f"{name}.json", "w"), indent=1)
        print("wrote", p / f"{name}.json")
