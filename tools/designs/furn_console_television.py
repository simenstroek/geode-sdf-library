"""Classic futurism: console TV, soda fountain stand, boomerang bus shelter.
python tools/designs/furn_console_television.py [tv|ice|bus ...]"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
WHITE, CREAM, CHROME, DCHR = "#f8f8f4", "#eeece2", "#d8e0e6", "#98a4ae"
TURQ, DTURQ, CORAL, SUN, GLASS = "#2cc9c4", "#17a0a0", "#ff705e", "#ffd83c", "#bff3f5"


def S(n, brush, **k):
    k.setdefault("blend", 0)
    return {"name": n, "brush": brush, **k}


def cube(n, at, size, col, round=0.01, **k):
    return S(n, "cube", at=at, size=size, color=col, round=round, **k)


def cyl(n, a, b, r, col, round=0.0, **k):
    return S(n, "cylinder", **{"from": a, "to": b}, radius=r, color=col, round=round, **k)


def ball(n, at, d, col, **k):
    return S(n, "sphere", at=at, size=[d] * 3, color=col, round=0, **k)


def lathe(n, at, prof, col, **k):
    return S(n, "lathe", at=at, profile=prof, color=col, round=0, **k)


def grp(n, ch, **k):
    return {"name": n, "children": ch, "blend": 0, **k}


def layer(n, shapes, rough, met):
    return {"name": n, "roughness": rough, "metallic": met, "shapes": shapes}


# ------------------------------------------------------------------ console TV
def tv():
    P, M, G, A = [], [], [], []
    W, D, y0, y1 = 1.34, 0.56, 0.32, 0.93
    for sx in (-1, 1):
        for sz in (-1, 1):  # tapered solid legs (lathe, wide at top)
            P.append(lathe(f"leg{sx}{sz}", [sx * 0.56, 0.17, sz * 0.2], [[0.035, -0.17], [0.06, 0.0], [0.075, 0.17]], WHITE))
            M.append(cyl(f"foot{sx}{sz}", [sx * 0.56, 0.0, sz * 0.2], [sx * 0.56, 0.03, sz * 0.2], 0.05, CHROME))
    P.append(cube("body", [0, (y0 + y1) / 2, 0], [W, y1 - y0, D], WHITE, 0.06))
    P.append(cube("cap", [0, y1 + 0.02, 0], [1.4, 0.05, 0.62], CREAM, 0.03))
    P.append(cube("skirt", [0, y0 + 0.03, 0], [1.4, 0.06, 0.6], CREAM, 0.03))
    M += [cube("capedge", [0, y1 - 0.005, 0], [1.4, 0.015, 0.62], CHROME, 0.0),
          cube("skirtedge", [0, y0 + 0.065, 0], [1.4, 0.014, 0.6], CHROME, 0.0)]
    # screen: recess in plastic, glass in it, chrome bezel ring proud
    sx0, sy = -0.2, 0.66
    P.append(cube("srec", [sx0, sy, 0.24], [0.72, 0.46, 0.12], CREAM, 0.12, mode="sub"))
    G.append(cube("pane", [sx0, sy, 0.235], [0.72, 0.46, 0.06], GLASS, 0.12))
    M.append(grp("bezel", [cube("bo", [sx0, sy, 0.285], [0.86, 0.6, 0.035], CHROME, 0.12),
                           cube("bi", [sx0, sy, 0.285], [0.7, 0.44, 0.1], CHROME, 0.12, mode="sub")]))
    A.append(grp("bezelst", [cube("so", [sx0, sy, 0.287], [0.8, 0.54, 0.04], TURQ, 0.12),
                             cube("si", [sx0, sy, 0.287], [0.74, 0.48, 0.1], TURQ, 0.12, mode="sub")]))
    # speaker grille block on the right: chrome frame, vertical slots
    gx = 0.47
    P.append(cube("grec", [gx, 0.62, 0.24], [0.34, 0.5, 0.12], CREAM, 0.03, mode="sub"))
    A.append(cube("gback", [gx, 0.62, 0.2], [0.34, 0.5, 0.04], CORAL, 0.03))
    for i in range(5):
        M.append(cube(f"bar{i}", [gx - 0.12 + 0.06 * i, 0.62, 0.27], [0.035, 0.46, 0.06], CHROME, 0.004))
    M.append(grp("gframe", [cube("go", [gx, 0.62, 0.285], [0.42, 0.58, 0.035], CHROME, 0.04),
                            cube("gi", [gx, 0.62, 0.285], [0.34, 0.5, 0.1], CHROME, 0.04, mode="sub")]))
    # knobs and a sun badge below
    for i, c in enumerate((CORAL, SUN, CORAL)):
        A.append(cyl(f"knob{i}", [-0.46 + 0.26 * i, 0.4, 0.28], [-0.46 + 0.26 * i, 0.4, 0.34], 0.05, c))
        M.append(cyl(f"kring{i}", [-0.46 + 0.26 * i, 0.4, 0.28], [-0.46 + 0.26 * i, 0.4, 0.31], 0.07, CHROME))
    A.append(cube("strip", [0.47, 0.4, 0.283], [0.34, 0.05, 0.01], SUN, 0.004))
    # sides: recessed turquoise panel + chrome strip; back: recessed panels and slots
    for sx in (-1, 1):
        P.append(cube(f"sp{sx}", [sx * 0.67, 0.62, 0.0], [0.06, 0.4, 0.36], TURQ, 0.04, mode="sub"))
        M.append(cube(f"ss{sx}", [sx * 0.675, 0.62, 0.0], [0.02, 0.5, 0.05], CHROME, 0.004))
    for i in range(2):
        P.append(cube(f"bk{i}", [-0.33 + 0.66 * i, 0.62, -0.28], [0.56, 0.4, 0.06], TURQ, 0.04, mode="sub"))
    for i in range(6):
        P.append(cube(f"vent{i}", [-0.5 + 0.2 * i, 0.4, -0.285], [0.06, 0.05, 0.06], DTURQ, 0.0, mode="sub"))
    # top: stepped chrome plinth with a lathe dome and yellow finial
    M.append(cube("tstep", [0, y1 + 0.065, 0], [0.9, 0.04, 0.4], CHROME, 0.01))
    P.append(lathe("dome", [0, y1 + 0.085, 0], [[0, 0], [0.2, 0.005], [0.19, 0.02], [0.12, 0.05], [0.0, 0.07]], CREAM))
    A += [cyl("rim", [0, y1 + 0.083, 0], [0, y1 + 0.093, 0], 0.22, TURQ)]
    return {"layers": [layer("Plastic", P, 0.3, 0.0), layer("Metal", M, 0.2, 0.9), layer("Glass", G, 0.05, 0.0), layer("Accent", A, 0.4, 0.1)]}


# ------------------------------------------------------------------ soda fountain stand
def ice():
    M, P, A = [], [], []
    P += [cube("pl", [0, 0.07, 0], [2.4, 0.14, 1.5], CREAM, 0.02)]
    A += [cube("plst", [0, 0.12, 0], [2.42, 0.04, 1.52], TURQ, 0.004)]
    M += [cube("kick", [0, 0.26, 0.5], [2.1, 0.2, 0.06], CHROME, 0.01)]
    P += [cube("body", [0, 0.64, 0.0], [2.1, 0.9, 1.0], WHITE, 0.08)]
    # fluted front (cuts painted turquoise), rounded corners
    for i in range(9):
        P.append(cube(f"fl{i}", [-0.8 + 0.2 * i, 0.72, 0.5], [0.07, 0.58, 0.08], TURQ, 0.0, mode="sub"))
    A += [cube("fstripe", [0, 1.0, 0.505], [2.0, 0.07, 0.02], CORAL, 0.004)]
    for sx in (-1, 1):
        P.append(cube(f"side{sx}", [sx * 1.05, 0.66, 0.0], [0.06, 0.5, 0.64], TURQ, 0.06, mode="sub"))
        M.append(cube(f"sbar{sx}", [sx * 1.06, 0.66, 0.0], [0.02, 0.06, 0.8], CHROME, 0.004))
    for i in range(3):
        P.append(cube(f"back{i}", [-0.65 + 0.65 * i, 0.64, -0.5], [0.5, 0.5, 0.06], TURQ, 0.05, mode="sub"))
    # counter top slab overhanging the front, chrome nosing
    M += [cube("top", [0, 1.12, 0.1], [2.3, 0.08, 1.3], CHROME, 0.02)]
    A += [cube("topst", [0, 1.17, 0.1], [2.0, 0.02, 1.0], SUN, 0.004)]
    # chunky posts and back wall
    for sx in (-1, 1):
        for sz, z in ((1, 0.6), (-1, -0.5)):
            M += [cyl(f"post{sx}{sz}", [sx * 1.05, 1.15, z], [sx * 1.05, 2.1, z], 0.09, CHROME),
                  cyl(f"pbase{sx}{sz}", [sx * 1.05, 1.15, z], [sx * 1.05, 1.3, z], 0.14, DCHR),
                  cyl(f"pcap{sx}{sz}", [sx * 1.05, 1.98, z], [sx * 1.05, 2.1, z], 0.13, DCHR)]
    P += [cube("wall", [0, 1.62, -0.5], [2.0, 0.9, 0.12], WHITE, 0.03)]
    for i in range(2):
        P.append(cube(f"wp{i}", [-0.5 + i, 1.62, -0.46], [0.8, 0.6, 0.06], CORAL, 0.04, mode="sub"))
    M += [cube("shelf", [0, 1.4, -0.27], [1.9, 0.05, 0.34], CHROME, 0.01)]
    for sx in (-1, 1):  # side rail panels
        P.append(cube(f"rail{sx}", [sx * 1.05, 1.4, 0.05], [0.08, 0.5, 1.0], WHITE, 0.02))
        A.append(cube(f"railw{sx}", [sx * 1.05, 1.4, 0.05], [0.1, 0.16, 0.55], TURQ, 0.03))
    # canopy: slab with scalloped coral front, chrome underside plate
    P += [cube("canopy", [0, 2.2, 0], [2.5, 0.2, 1.3], WHITE, 0.03)]
    M += [cube("cunder", [0, 2.08, 0], [2.3, 0.04, 1.1], CHROME, 0.01)]
    for i in range(5):
        A.append(cyl(f"sc{i}", [-1.0 + 0.5 * i, 2.1, 0.6], [-1.0 + 0.5 * i, 2.3, 0.6], 0.27, CORAL))
    A += [cube("cstripe", [0, 2.2, -0.64], [2.5, 0.12, 0.03], CORAL, 0.004)]
    # sign: chrome collar, sphere with chrome equator, yellow cap
    M += [cyl("col", [0, 2.3, 0], [0, 2.4, 0], 0.26, CHROME), cyl("col2", [0, 2.4, 0], [0, 2.44, 0], 0.2, DCHR),
          cyl("eq", [0, 2.6, 0], [0, 2.7, 0], 0.325, CHROME)]
    A += [ball("sign", [0, 2.64, 0], 0.62, SUN), cyl("cap", [0, 2.6, 0], [0, 2.7, 0], 0.32, SUN)][:1]
    return {"layers": [layer("Metal", M, 0.2, 0.9), layer("Plastic", P, 0.3, 0.0), layer("Accent", A, 0.4, 0.1)]}


# ------------------------------------------------------------------ boomerang bus shelter
def chev(n, y0, y1, w, col, ang=15, mode="add", clipz=0.58, clipx=1.525, grow=0.0, cz=0.0):
    h = y1 - y0
    arms = [cube(f"{n}a{s}", [s * 0.95, (y0 + y1) / 2, -0.12 + cz], [2.2 + grow, h, w], col, 0.02, rotate=[0, s * ang, 0]) for s in (-1, 1)]
    return grp(n, arms + [cube(n + "c", [0, (y0 + y1) / 2, 0], [2 * clipx, h + 0.2, 2 * clipz], col, 0, mode="intersect")], mode=mode)


def bus():
    C, M, P, A = [], [], [], []
    RY0, RY1 = 2.48, 2.7
    C.append(chev("roof", RY0, RY1, 0.95, WHITE, grow=0.4))
    M.append(chev("under", RY0 - 0.05, RY0 + 0.01, 0.55, CHROME, clipx=1.45, clipz=0.5))
    A.append(chev("rst", RY1 - 0.01, RY1 + 0.02, 0.28, CORAL, clipx=1.5, clipz=0.55, grow=0.0))
    M += [cyl("fcol", [0, RY1, -0.05], [0, RY1 + 0.1, -0.05], 0.22, CHROME), cyl("fcol2", [0, RY1 + 0.07, -0.05], [0, RY1 + 0.11, -0.05], 0.15, DCHR)]
    A += [ball("orb", [0, RY1 + 0.2, -0.05], 0.26, SUN)]
    for sx in (-1, 1):
        base = [cube("foot", [sx * 1.2, 0.15, 0], [0.6, 0.3, 1.0], CREAM, 0.02)]
        C += base
        A.append(cube(f"fst{sx}", [sx * 1.2, 0.22, 0], [0.62, 0.04, 1.02], TURQ, 0.004))
        pier = grp(f"pier{sx}", [cube("p", [0, 0, 0], [0.32, 2.3, 0.9], WHITE, 0.02),
                                  cube("pg1", [0.0, 0.0, 0.45], [0.18, 1.6, 0.06], TURQ, 0.0, mode="sub"),
                                  cube("pg2", [0.0, 0.0, -0.45], [0.18, 1.6, 0.06], TURQ, 0.0, mode="sub"),
                                  cube("pg3", [sx * 0.16, 0.0, 0.0], [0.06, 1.5, 0.6], TURQ, 0.0, mode="sub")],
                   at=[sx * 1.18, 1.4, 0], rotate=[0, 0, sx * 5.0])
        C.append(pier)
        M.append(grp(f"pstrip{sx}", [cube("s", [0, 0.2, 0.46], [0.1, 1.8, 0.03], CHROME, 0.004)], at=[sx * 1.18, 1.4, 0], rotate=[0, 0, sx * 5.0]))
        M.append(cube(f"head{sx}", [sx * 1.05, 2.4, 0], [0.5, 0.14, 1.0], CHROME, 0.02))
        A.append(cube(f"hst{sx}", [sx * 1.05, 2.34, 0], [0.52, 0.04, 1.02], SUN, 0.004))
    # back wall with map recess
    P += [cube("wall", [0, 1.35, -0.45], [2.2, 2.2, 0.14], WHITE, 0.02)]
    P += [cube("map", [0, 1.55, -0.38], [1.4, 1.0, 0.08], CREAM, 0.03, mode="sub")]
    P += [cube("lowp", [0, 0.8, -0.38], [1.4, 0.3, 0.08], TURQ, 0.03, mode="sub")]
    for i in range(2):
        P.append(cube(f"bw{i}", [-0.55 + 1.1 * i, 1.4, -0.52], [0.8, 1.5, 0.06], TURQ, 0.04, mode="sub"))
    P.append(cube("bw2", [0, 0.6, -0.52], [1.9, 0.3, 0.06], CORAL, 0.03, mode="sub"))
    M += [grp("mframe", [cube("mo", [0, 1.55, -0.375], [1.56, 1.16, 0.04], CHROME, 0.02),
                         cube("mi", [0, 1.55, -0.375], [1.4, 1.0, 0.1], CHROME, 0.02, mode="sub")])]
    A += [cube("mappane", [0, 1.55, -0.42], [1.4, 1.0, 0.04], SUN, 0.03)]
    for i, c in enumerate((CORAL, TURQ, CORAL, TURQ)):
        A.append(cube(f"route{i}", [-0.45 + 0.3 * i, 1.55, -0.395], [0.14, 0.7, 0.02], c, 0.004))
    # solid bench
    P += [cube("bench", [0, 0.3, -0.18], [1.8, 0.6, 0.4], WHITE, 0.03)]
    P += [cube("bsl", [0, 0.3, 0.0], [1.4, 0.3, 0.1], TURQ, 0.03, mode="sub")]
    A += [cube("seat", [0, 0.62, -0.17], [1.84, 0.1, 0.46], CORAL, 0.03)]
    M += [cube("bedge", [0, 0.56, -0.17], [1.86, 0.03, 0.48], CHROME, 0.0)]
    return {"layers": [layer("Concrete", C + P, 0.35, 0.0), layer("Metal", M, 0.2, 0.9), layer("Plastic", [], 0.3, 0.0), layer("Accent", A, 0.4, 0.1)][:2] + [layer("Accent", A, 0.4, 0.1)]}


T = {"tv": ("props/furniture/furn_console_television", tv), "ice": ("props/street/street_ice_cream_stand", ice), "bus": ("props/street/street_bus_shelter", bus)}
if __name__ == "__main__":
    for k in sys.argv[1:] or T:
        p, fn = T[k]
        d = ROOT / "classic_futurism" / p / "candidates"
        d.mkdir(exist_ok=True)
        json.dump(fn(), open(d / "c01.json", "w"))
        print(p)
