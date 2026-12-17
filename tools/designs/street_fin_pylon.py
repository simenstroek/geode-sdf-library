"""Classic futurism: tailfin pylon, pneumatic station, fair arch. python tools/designs/street_fin_pylon.py [fin|pneu|arch ...]"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
ROOT = here.parents[2]
WHITE, CREAM, CHROME, DCHR = "#f6f6f2", "#ebe9df", "#d4dde4", "#8d9aa4"
TURQ, DTURQ, CORAL, SUN = "#27c4c0", "#139a9a", "#ff6f5e", "#ffd23a"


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


def disc(n, cx, cy, R, z, col, mode="add"):
    return cyl(n, [cx, cy, -z / 2], [cx, cy, z / 2], R, col, mode=mode)


def region(n, circles, z, col, mode="add"):
    """intersection of discs (each (cx,cy,R,sign): sign -1 = outside that disc)"""
    ch = []
    for i, (cx, cy, R, sg) in enumerate(circles):
        ch.append(disc(f"{n}d{i}", cx, cy, R, z, col, "add" if i == 0 else ("intersect" if sg > 0 else "sub")))
    return grp(n, ch, mode=mode)


def clipbox(y0, y1, x=6, z=3):
    return cube("clip", [0, (y0 + y1) / 2, 0], [x, y1 - y0, z], "#888888", round=0, mode="intersect")


# ------------------------------------------------------------------ fin pylon
FA, FB = (-3.7, 3.4, 4.8), (10.0, 0.6, 11.0)
YT = 4.5


def fr(n, z, col, dA=0, dB=0, mode="add"):
    return region(n, [(FA[0], FA[1], FA[2] + dA, 1), (FB[0], FB[1], FB[2] + dB, 1)], z, col, mode)


def fclip(col, band=None):
    out = [clipbox(0.55, YT, 2.2, 1.0)]
    if band:
        out.append(cube("band", [0, (band[0] + band[1]) / 2, 0], [4, band[1] - band[0], 1.2], col, 0, mode="intersect"))
    return out


def pylon():
    C, M, A = [], [], []
    C += [cube("pl1", [0.1, 0.12, 0], [3.0, 0.24, 1.9], WHITE, 0.02),
          cube("pl2", [0.1, 0.34, 0], [2.5, 0.2, 1.5], CREAM, 0.02),
          cube("pl3", [0.1, 0.5, 0], [2.0, 0.14, 1.15], WHITE, 0.02)]
    for i in range(5):
        C.append(cube(f"fl{i}", [-0.9 + 0.5 * i, 0.12, 0], [0.12, 0.14, 2.0], DCHR, 0, mode="sub"))
    A += [cube("pstripe", [0.1, 0.27, 0], [2.52, 0.05, 1.56], TURQ, 0.004)]
    M += [cube("fb", [0.1, 0.43, 0], [2.52, 0.04, 1.52], CHROME, 0.004)]
    C.append(grp("finbody", [fr("fin", 0.7, WHITE)] + fclip(WHITE)))
    # chrome leading edge (rim of disc A) and rear edge (rim of disc B), proud
    M.append(grp("edgeF", [fr("e", 0.82, CHROME), region("ec", [(FA[0], FA[1], FA[2] - 0.2, 1)], 1.0, CHROME, "sub")] + fclip(CHROME)))
    M.append(grp("edgeR", [fr("r", 0.82, CHROME), region("rc", [(FB[0], FB[1], FB[2] + 0.2, 1)], 1.0, CHROME, "sub")] + fclip(CHROME)))
    A.append(grp("stripeC", [fr("c", 0.76, CORAL)] + fclip(CORAL, (1.45, 1.8))))
    A.append(grp("stripeY", [fr("y", 0.78, SUN)] + fclip(SUN, (3.95, 4.1))))
    for i, (y, r) in enumerate(((2.35, 0.3), (3.25, 0.24))):
        x = -0.1 - 0.05 * i
        C.append(cyl(f"ph{i}", [x, y, -0.4], [x, y, 0.4], r, TURQ, mode="sub"))
        M.append(grp(f"rg{i}", [cyl(f"ring{i}", [x, y, -0.375], [x, y, 0.375], r + 0.07, CHROME),
                                cyl(f"ringc{i}", [x, y, -0.5], [x, y, 0.5], r, CHROME, mode="sub")]))
        A.append(cyl(f"lens{i}", [x, y, -0.3], [x, y, 0.3], r * 0.8, TURQ))
    M += [cyl("collar", [0.1, 4.4, 0], [0.1, 4.75, 0], 0.36, CHROME), cyl("collar2", [0.1, 4.7, 0], [0.1, 4.83, 0], 0.26, DCHR)]
    A += [ball("beacon", [0.1, 5.0, 0], 0.62, SUN)]
    return {"layers": [layer("Concrete", C, 0.35, 0.0), layer("Metal", M, 0.2, 0.9), layer("Accent", A, 0.4, 0.1)]}


# ------------------------------------------------------------------ pneumatic kiosk
def kiosk():
    P, M, G, A = [], [], [], []
    # plinth in two steps
    P += [cube("pl1", [0, 0.1, 0], [3.0, 0.2, 2.5], CREAM, 0.02), cube("pl2", [0, 0.28, 0], [2.7, 0.16, 2.2], WHITE, 0.02)]
    A += [cube("plst", [0, 0.2, 0], [2.72, 0.05, 2.22], TURQ, 0.004)]
    # body
    P += [cube("body", [0, 1.28, 0], [2.4, 1.8, 2.0], WHITE, 0.12)]
    # dome: half ellipsoid clipped, with drum under
    P += [S("dome", "sphere", at=[0, 2.18, 0], size=[2.6, 1.3, 2.2], color=WHITE, round=0),
          cube("domeclip", [0, 2.18 + 1.5, 0], [4, 3, 4], WHITE, 0, mode="intersect")][:1]
    P += [cube("domecut", [0, 1.5, 0], [4, 1.8, 4], WHITE, 0, mode="sub")] if False else []
    # fluted ribs on body sides (sub) and eave band
    for sx in (-1, 1):
        for i in range(3):
            P.append(cube(f"fl{sx}{i}", [sx * 1.2, 1.1, -0.55 + 0.55 * i], [0.12, 1.1, 0.12], DTURQ, 0, mode="sub"))
    M += [cube("eave", [0, 2.2, 0], [2.7, 0.18, 2.3], CHROME, 0.05), cube("eave2", [0, 2.34, 0], [2.5, 0.1, 2.1], DCHR, 0.03)]
    for sx in (-1, 1):  # tube openings with chrome collars on the two end faces
        M += [cyl(f"col{sx}", [sx * 1.15, 1.35, 0], [sx * 1.5, 1.35, 0], 0.62, CHROME, round=0.0),
              cyl(f"colr{sx}", [sx * 1.2, 1.35, 0], [sx * 1.43, 1.35, 0], 0.7, DCHR),
              cyl(f"bore{sx}", [sx * 1.3, 1.35, 0], [sx * 1.6, 1.35, 0], 0.42, TURQ, mode="sub")]
        A += [cyl(f"plug{sx}", [sx * 1.3, 1.35, 0], [sx * 1.4, 1.35, 0], 0.42, TURQ),
              cyl(f"hub{sx}", [sx * 1.3, 1.35, 0], [sx * 1.46, 1.35, 0], 0.16, SUN)]
    # front ticket window, counter, canopy
    P += [cube("wrec", [0, 1.5, 1.0], [1.3, 0.8, 0.24], DTURQ, 0, mode="sub")]
    G += [cube("pane", [0, 1.5, 0.93], [1.1, 0.62, 0.05], "#b8f2f4", 0.004)]
    M += [cube("counter", [0, 1.02, 1.12], [1.6, 0.1, 0.34], CHROME, 0.03),
          cube("fr", [0, 1.5, 1.02], [1.34, 0.84, 0.02], CHROME, 0.004)]
    A += [cube("sill", [0, 0.94, 1.12], [1.62, 0.06, 0.36], CORAL, 0.01),
          cube("canopy", [0, 2.0, 1.18], [1.9, 0.12, 0.5], CORAL, 0.05)]
    for i in range(3):
        P.append(cube(f"pstripe{i}", [-0.5 + 0.5 * i, 0.72, 1.0], [0.18, 0.4, 0.06], DTURQ, 0, mode="sub"))
    # back face: panel sockets
    for i in range(2):
        P.append(cube(f"bk{i}", [-0.5 + i, 1.3, -1.0], [0.8, 0.9, 0.06], TURQ, 0, mode="sub"))
    # roof finial: stout collar, lathe spire, sun ball
    M += [cyl("fcol", [0, 2.78, 0], [0, 2.9, 0], 0.32, CHROME), cyl("fcol2", [0, 2.88, 0], [0, 2.94, 0], 0.2, DCHR)]
    A += [ball("fball", [0, 2.98, 0], 0.34, SUN)]
    return {"layers": [layer("Plastic", P, 0.3, 0.0), layer("Metal", M, 0.2, 0.9), layer("Glass", G, 0.05, 0.0), layer("Accent", A, 0.4, 0.1)]}


# ------------------------------------------------------------------ fair arch
Y0 = 0.7


def arch_lens(w, h):
    R = (w * w + h * h) / (2 * w)
    return R, R - w


def lens(n, w, h, z, col, mode="add", y0=Y0):
    R, xc = arch_lens(w, h)
    return grp(n, [disc(n + "a", xc, y0, R, z, col), disc(n + "b", -xc, y0, R, z, col, "intersect")], mode=mode)


def arch():
    C, M, A = [], [], []
    # stepped piers, both sides
    for sx in (-1, 1):
        C += [cube(f"s1{sx}", [sx * 2.25, 0.2, 0], [1.9, 0.4, 1.8], CREAM, 0.02),
              cube(f"s2{sx}", [sx * 2.25, 0.55, 0], [1.7, 0.3, 1.5], WHITE, 0.02)]
        A += [cube(f"sst{sx}", [sx * 2.25, 0.4, 0], [1.72, 0.05, 1.52], TURQ, 0.004)]
    # arch ring: outer pointed lens minus opening; opening faces painted turquoise
    C += [grp("ring", [lens("out", 3.0, 5.2, 1.2, WHITE), lens("inn", 1.4, 3.7, 1.4, TURQ, "sub"), clipbox(Y0, 5.0, 7, 3)])]
    # chrome bands crossing both piers (proud) at two heights and under the apex
    for k, (ya, yb) in enumerate(((1.15, 1.45), (2.65, 2.85))):
        M += [grp(f"band{k}", [lens(f"bo{k}", 3.0, 5.2, 1.34, CHROME), lens(f"bi{k}", 1.4, 3.7, 1.6, CHROME, "sub"),
              cube(f"bc{k}", [0, (ya + yb) / 2, 0], [8, yb - ya, 3], CHROME, 0, mode="intersect")])]
    M += [cyl("saddle", [0, 4.95, 0], [0, 5.25, 0], 0.7, CHROME), cyl("saddle2", [0, 5.23, 0], [0, 5.37, 0], 0.5, DCHR)]
    # coral stripe following the arch, proud of the face on both sides
    A += [grp("coral", [lens("co", 2.55, 4.85, 1.26, CORAL), lens("ci", 2.3, 4.6, 1.5, CORAL, "sub"), clipbox(Y0, 5.0, 7, 3)])]
    A += [grp("sun", [lens("yo", 1.8, 4.05, 1.26, SUN), lens("yi", 1.65, 3.9, 1.5, SUN, "sub"), clipbox(Y0, 5.0, 7, 3)])]
    A += [ball("orb", [0, 5.8, 0], 0.9, SUN)]
    M += [grp("ringg", [cyl("ring", [0, 5.73, 0], [0, 5.87, 0], 0.8, CHROME), cyl("ringc", [0, 5.65, 0], [0, 5.95, 0], 0.58, CHROME, mode="sub")])]
    return {"layers": [layer("Concrete", C, 0.35, 0.0), layer("Metal", M, 0.2, 0.9), layer("Accent", A, 0.4, 0.1)]}


T = {"fin": ("street_fin_pylon", pylon), "pneu": ("street_pneumatic_station", kiosk), "arch": ("street_fair_arch", arch)}
for k in sys.argv[1:]:
    tid, fn = T[k]
    d = ROOT / "classic_futurism/architecture/street" / tid / "candidates"
    d.mkdir(exist_ok=True)
    nxt = "c01.json"
    json.dump(fn(), open(d / nxt, "w"))
    print(tid, nxt)
