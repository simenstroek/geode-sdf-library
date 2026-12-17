"""Classic futurism roofs: geodesic dome, saucer canopy, butterfly wing. python tools/designs/roof_geodesic_dome.py [dome saucer butterfly]  (CN=2 for c02)"""
import json, math, pathlib, sys, os
ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = ROOT / "classic_futurism/architecture/roofs"
WHITE, CHROME, TURQ, CORAL, SUN, GLASS = "#fbfaf5", "#e4e8ec", "#3fd0c4", "#ff7a63", "#ffd84a", "#bfeaf4"
G = "#888888"


def sh(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0.01), 0.02)
    return o


def cube(n, at, size, col, **k):
    return sh({"name": n, "brush": "cube", "at": at, "size": size, "color": col, "round": k.pop("round", 0.01), **k})


def cyl(n, at, r, y0, y1, col, **k):
    return sh({"name": n, "brush": "cylinder", "at": [at[0], (y0 + y1) / 2, at[1]], "size": [2 * r, y1 - y0, 2 * r], "color": col, "round": k.pop("round", 0.01), **k})


def rod(n, a, b, r, col, **k):
    return sh({"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": col, "round": 0, **k})


def ball(n, at, d, col, **k):
    return sh({"name": n, "brush": "sphere", "at": at, "size": [d, d, d] if not isinstance(d, list) else d, "color": col, "round": 0, **k})


def lathe(n, at, prof, col, **k):
    return sh({"name": n, "brush": "lathe", "at": at, "profile": prof, "color": col, **k})


def layer(n, shapes, rough, met):
    return {"name": n, "roughness": rough, "metallic": met, "shapes": shapes}


def pol(r, phi, y):
    return [r * math.cos(math.radians(phi)), y, r * math.sin(math.radians(phi))]


def geo():
    # frequency-2 icosphere, 5-fold axis up: hemisphere vertices at y>=0
    p = (1 + 5 ** 0.5) / 2
    V = [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    nrm = lambda v: tuple(c / math.sqrt(sum(x * x for x in v)) for c in v)
    # rotate so vertex 0 is up
    a = nrm(V[0]); ang = math.acos(a[1]); ax = nrm((a[2], 0, -a[0])) if abs(a[0]) + abs(a[2]) > 1e-9 else (1, 0, 0)

    def rot(v):
        c, s = math.cos(-ang), math.sin(-ang); k = ax; d = sum(k[i] * v[i] for i in range(3))
        cr = (k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0])
        return tuple(v[i] * c + cr[i] * s + k[i] * d * (1 - c) for i in range(3))
    V = [rot(nrm(v)) for v in V]
    pts, idx = list(V), {}

    def mid(i, j):
        key = (min(i, j), max(i, j))
        if key not in idx:
            pts.append(nrm(tuple((pts[i][c] + pts[j][c]) / 2 for c in range(3)))); idx[key] = len(pts) - 1
        return idx[key]
    T = []
    for a_, b_, c_ in F:
        ab, bc, ca = mid(a_, b_), mid(b_, c_), mid(c_, a_)
        T += [(a_, ab, ca), (b_, bc, ab), (c_, ca, bc), (ab, bc, ca)]
    return pts, T


def dome():
    M, GL, P = [], [], []
    pts, T = geo()
    CY, R = 0.4, 1.66
    hemi = [t for t in T if all(pts[i][1] > -1e-6 for i in t)]
    edges = {tuple(sorted((t[i], t[(i + 1) % 3]))) for t in hemi for i in range(3)}
    used = {i for e in edges for i in e}
    P3 = lambda v, r: [r * v[0], CY + r * v[1], r * v[2]]
    GL += [ball("glass", [0, CY, 0], 2 * R, GLASS), cube("floor", [0, CY - 1, 0], [4.4, 2, 4.4], G, mode="intersect", round=0)]
    # intersect cube must keep only y>=CY: use a cube from CY up
    GL[1] = cube("keep", [0, CY + 1.5, 0], [4.4, 3, 4.4], G, mode="intersect", round=0)
    for i, j in edges:
        M.append(rod(f"rib{i}_{j}", P3(pts[i], 1.76), P3(pts[j], 1.76), 0.075, CHROME))
    for i in used:
        M.append(ball(f"hub{i}", P3(pts[i], 1.76), 0.3 if pts[i][1] > 0.99 else 0.24, CHROME))
    cols = [TURQ, CORAL, SUN]
    for n, t in enumerate(hemi):
        cx = [sum(pts[i][c] for i in t) / 3 for c in range(3)]
        l = math.sqrt(sum(x * x for x in cx)); cx = [x / l for x in cx]
        if cx[1] < 0.1:
            continue
        P.append(ball(f"bos{n}", P3(cx, 1.68), 0.34, cols[n % 3]))
    P += [cyl("foot", [0, 0], 1.88, 0, 0.14, TURQ, round=0.02), cyl("par", [0, 0], 1.88, 0.14, 0.48, WHITE, round=0.02),
          cyl("band", [0, 0], 1.87, 0.5, 0.6, SUN, round=0.02)]
    # parapet buttress blocks and coral studs, drum steps
    for k in range(12):
        phi = 15 + 30 * k
        x, _, z = pol(1.76, phi, 0)
        P.append(ball(f"but{k}", [x, 0.31, z], 0.24, CORAL))
    # glass fills behind ribs only above y>=0.4; collar chrome
    M += [cyl("collar", [0, 0], 1.84, 0.58, 0.76, CHROME, round=0.03), cyl("collar2", [0, 0], 1.7, 0.76, 0.86, CHROME, round=0.03),
          ball("finial", [0, CY + 1.97, 0], 0.4, CHROME), cyl("fin2", [0, 0], 0.16, CY + 1.9, CY + 2.15, SUN, round=0.05)]
    P.append(cyl("hole", [0, 0], 0.5, 0.0, 0.0001, WHITE, round=0))
    P.pop()
    return {"layers": [layer("Metal", M, 0.15, 0.95), layer("Glass", GL, 0.05, 0.0), layer("Plastic", P, 0.35, 0.05)]}


def saucer():
    P, M, GL = [], [], []
    Y = 1.2
    P += [cyl("foot", [0, 0], 1.0, 0, 0.1, WHITE, round=0.02), cyl("foot2", [0, 0], 0.78, 0.1, 0.2, TURQ, round=0.02),
          cyl("stem", [0, 0], 0.38, 0.2, 1.1, WHITE, round=0.03),
          lathe("saucer", [0, Y, 0], [[0, -0.28], [0.6, -0.27], [1.2, -0.23], [1.7, -0.15], [1.95, -0.06], [2.06, 0.0], [1.95, 0.07], [1.7, 0.15], [1.2, 0.23], [0.6, 0.27], [0, 0.29]], WHITE),
          cyl("uc", [0, 0], 1.4, Y - 0.3, Y - 0.18, CORAL, round=0.02), cyl("uc2", [0, 0], 0.95, Y - 0.35, Y - 0.2, TURQ, round=0.02),
          cyl("tc", [0, 0], 1.55, Y + 0.17, Y + 0.25, SUN, round=0.02), cyl("tc2", [0, 0], 1.15, Y + 0.25, Y + 0.32, TURQ, round=0.02),
          cyl("tc3", [0, 0], 0.85, Y + 0.32, Y + 0.38, WHITE, round=0.02)]
    for k in range(12):
        x, _, z = pol(1.0, 15 + 30 * k, 0)
        P.append(cube(f"fin{k}", [x * 1.0, 0.65, z * 1.0], [0.3, 0.9, 0.12], WHITE, rotate=[0, -(15 + 30 * k), 0]) if False else cube(f"f{k}", [0, 0, 0], [0.01, 0.01, 0.01], WHITE))
        P.pop()
    for k in range(12):
        ph = 15 + 30 * k
        x, _, z = pol(1.85, ph, 0)
        P.append(ball(f"lamp{k}", [x, Y + 0.12, z], 0.2, SUN if k % 2 else CORAL))
        x, _, z = pol(1.3, ph, 0)
        P.append(ball(f"ulamp{k}", [x, Y - 0.27, z], 0.17, TURQ))
    M += [cyl("rim", [0, 0], 2.1, Y - 0.1, Y + 0.1, CHROME, round=0.05), cyl("rimin", [0, 0], 2.0, Y - 0.2, Y + 0.2, G, mode="sub", round=0),
          cyl("sc1", [0, 0], 0.52, 0.2, 0.34, CHROME, round=0.03), cyl("sc2", [0, 0], 0.52, 0.84, 0.98, CHROME, round=0.03),
          cyl("coll", [0, 0], 0.72, Y + 0.28, Y + 0.45, CHROME, round=0.03), cyl("coll2", [0, 0], 0.62, Y + 0.45, Y + 0.55, SUN, round=0.03),
          ball("fin", [0, Y + 1.0, 0], 0.22, CHROME), cyl("mast", [0, 0], 0.06, Y + 0.85, Y + 0.95, CHROME, round=0)]
    M[-1] = rod("mast", [0, Y + 0.7, 0], [0, Y + 1.0, 0], 0.07, CHROME)
    # ring seam over the rim: bolt heads on the chrome ring (rim shows between the lamps)
    GL += [ball("bubble", [0, Y + 0.55, 0], [1.4, 1.0, 1.4], GLASS), cube("keep", [0, Y + 0.55 + 1, 0], [3, 2, 3], G, mode="intersect", round=0)]
    return {"layers": [layer("Plastic", P, 0.3, 0.05), layer("Metal", M, 0.15, 0.95), layer("Glass", GL, 0.05, 0.0)]}


def butterfly():
    C, M, A = [], [], []
    ANG = 17
    ca, sa = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
    CX, CY = 0.86, 1.3

    def w(s, dx, dy, dz=0):  # point in wing frame -> world, wing s=+1 (right) / -1
        return [s * (CX + dx * ca - dy * sa), CY + dx * sa + dy * ca, dz]

    for s in (1, -1):
        rz = [0, 0, s * ANG]
        C += [cube(f"wing{s}", w(s, 0, 0), [1.9, 0.3, 3.0], WHITE, rotate=rz, round=0.02)]
        for k, z in enumerate((-0.95, 0, 0.95)):
            C.append(cube(f"rib{s}{k}", w(s, -0.1, -0.27, z), [1.5, 0.26, 0.3], WHITE, rotate=rz))
        A += [cube(f"under{s}", w(s, 0, -0.145), [1.8, 0.04, 2.8], CORAL, rotate=rz, round=0),
              cube(f"tstripe{s}", w(s, 0.12, 0.155), [0.9, 0.02, 0.14], TURQ, rotate=rz, round=0),
              cube(f"tstripeb{s}", w(s, 0.12, 0.155, 0.6), [0.9, 0.02, 0.14], TURQ, rotate=rz, round=0),
              cube(f"tstripec{s}", w(s, 0.12, 0.155, -0.6), [0.9, 0.02, 0.14], TURQ, rotate=rz, round=0),
              cube(f"sun{s}", w(s, 0.8, 0.155), [0.18, 0.02, 2.5], SUN, rotate=rz, round=0)]
        M += [cube(f"trimF{s}", w(s, 0, 0, 1.5), [1.94, 0.34, 0.08], CHROME, rotate=rz, round=0.01),
              cube(f"trimB{s}", w(s, 0, 0, -1.5), [1.94, 0.34, 0.08], CHROME, rotate=rz, round=0.01),
              cube(f"lip{s}", w(s, 0.98, 0.06), [0.1, 0.46, 3.08], CHROME, rotate=rz, round=0.01),
              cube(f"inner{s}", w(s, -0.97, 0), [0.06, 0.32, 3.0], CHROME, rotate=rz, round=0.01)]
    C += [cube("pier", [0, 0.58, 0], [0.9, 1.16, 2.2], WHITE, round=0.02), cube("plinth", [0, 0.1, 0], [1.4, 0.2, 2.6], WHITE, round=0.02),
          cube("plinth2", [0, 0.24, 0], [1.1, 0.1, 2.4], WHITE, round=0.01)]
    for z in (-0.55, 0, 0.55):  # grooves on pier ends
        C.append(cube(f"gr{z}", [0, 0.6, z], [1.0, 0.5, 0.05], G, mode="sub", round=0))
    A += [cube("pband", [0, 0.17, 0], [1.46, 0.06, 2.66], TURQ, round=0), cube("pband2", [0, 0.95, 0], [0.96, 0.1, 2.26], SUN, round=0),
          cube("pcoral", [0, 0.55, 0], [0.96, 0.2, 2.26], CORAL, round=0)]
    M += [cube("pcap", [0, 1.02, 0], [1.0, 0.08, 2.3], CHROME, round=0.01), cube("pcol", [0, 0.2, 1.31], [0.5, 0.1, 0.04], CHROME, round=0)]
    return {"layers": [layer("Concrete", C, 0.55, 0.0), layer("Metal", M, 0.15, 0.95), layer("Accent", A, 0.4, 0.1)]}


T = {"dome": ("roof_geodesic_dome", dome), "saucer": ("roof_saucer_canopy", saucer), "butterfly": ("roof_butterfly_wing", butterfly)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % int(os.environ.get("CN", "1"))
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
