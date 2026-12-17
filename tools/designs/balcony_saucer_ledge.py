"""Classic futurism: saucer balcony, skybridge, lift pod. python tools/designs/balcony_saucer_ledge.py [balcony skybridge lift]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = ROOT / "classic_futurism/architecture/stairs_balconies"
WHITE, CHROME, TURQ, CORAL, SUN, GLASS = "#f6f4ee", "#d3d8de", "#3fc7bd", "#ff7a63", "#ffd84a", "#bfe9f2"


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


def lathe(n, at, prof, col, **k):
    return sh({"name": n, "brush": "lathe", "at": at, "profile": prof, "color": col, **k})


def layer(n, shapes, rough, met):
    return {"name": n, "roughness": rough, "metallic": met, "shapes": shapes}


def pol(r, phi, y):  # plan angle phi (deg) from +x toward +z
    return [r * math.cos(math.radians(phi)), y, r * math.sin(math.radians(phi))]


def balcony():
    C, M, A = [], [], []
    FRONT = cube("front", [0, 1.5, 2], [6, 3, 4], "#888888", mode="intersect", round=0)
    # concrete: stepped saucer slab, parapet ring with portholes and flutes
    C += [cyl("s3", [0, 0], 1.55, 0.44, 0.52, WHITE), cyl("s2", [0, 0], 1.85, 0.52, 0.62, WHITE), cyl("s1", [0, 0], 2.0, 0.62, 0.76, WHITE, round=0.02),
          cyl("par", [0, 0], 2.0, 0.76, 1.08, WHITE), cyl("parin", [0, 0], 1.78, 0.77, 1.2, "#888888", mode="sub", round=0)]
    for phi in (15, 45, 75, 105, 135, 165):
        x, _, z = pol(2.0, phi, 0)
        C.append(cyl(f"fl{phi}", [x, z], 0.1, 0.82, 1.02, WHITE, mode="sub", round=0.3))
    for phi in (30, 60, 90, 120, 150):
        C.append(rod(f"ph{phi}", pol(1.7, phi, 0.92), pol(2.15, phi, 0.92), 0.1, WHITE, mode="sub"))
    C.append(cube("cutback", [0, 0.8, -1.5], [6, 2.4, 3], "#888888", mode="sub", round=0))
    C += [cube("plate", [0, 0.75, -0.07], [3.3, 0.8, 0.16], WHITE, round=0.02),
          cube("plateT", [0, 0.75, -0.145], [2.9, 0.5, 0.02], TURQ, round=0),
          lathe("pylon", [0, 0.36, 0.75], [[0.26, -0.26], [0.30, -0.1], [0.36, 0.1], [0.5, 0.26]], WHITE),
          cyl("pad", [0, 0.75], 0.68, 0, 0.08, WHITE, round=0.03), cyl("pad2", [0, 0.75], 0.5, 0.08, 0.14, WHITE)]
    # chrome: cap rail, newels, pylon collars, bolts
    M += [cyl("rail", [0, 0], 2.05, 1.08, 1.17, CHROME, round=0.03), cyl("railin", [0, 0], 1.76, 1.0, 1.2, "#888888", mode="sub", round=0), FRONT,
          cube("newelL", [-1.9, 0.96, 0.12], [0.22, 0.42, 0.24], CHROME), cube("newelR", [1.9, 0.96, 0.12], [0.22, 0.42, 0.24], CHROME),
          cyl("col1", [0, 0.75], 0.35, 0.1, 0.19, CHROME, round=0.04), cyl("col2", [0, 0.75], 0.54, 0.57, 0.62, CHROME, round=0.03)]
    for sx in (-1, 1):
        for y in (0.5, 1.0):
            M.append(rod(f"bolt{sx}{y}", [sx * 1.5, y, -0.15], [sx * 1.5, y, -0.19], 0.06, CHROME))
    # accent: yellow edge band, turquoise step band, coral porthole rims, coral underside boss
    A += [cyl("band", [0, 0], 2.03, 0.65, 0.73, SUN), cyl("bandin", [0, 0], 1.9, 0.6, 0.8, "#888888", mode="sub", round=0),
          cyl("band2", [0, 0], 1.87, 0.55, 0.6, TURQ), cyl("band2in", [0, 0], 1.6, 0.5, 0.65, "#888888", mode="sub", round=0), FRONT]
    for phi in (30, 60, 90, 120, 150):
        A.append(rod(f"rim{phi}", pol(1.97, phi, 0.92), pol(2.035, phi, 0.92), 0.16, CORAL))
        A.append(rod(f"rimh{phi}", pol(1.7, phi, 0.92), pol(2.15, phi, 0.92), 0.1, CORAL, mode="sub"))
    A.append(cube("backcut", [0, 0.8, -1.5], [6, 2.4, 3], "#888888", mode="sub", round=0))
    A += [cyl("deck", [0, 0], 1.55, 0.74, 0.79, TURQ, round=0), cyl("deckin", [0, 0], 1.2, 0.7, 0.85, WHITE, mode="sub", round=0),
          cube("deckcut", [0, 0.8, -1.5], [6, 2.4, 3], "#888888", mode="sub", round=0),
          cyl("boss", [0, 0.75], 0.2, 0.44, 0.47, CORAL, round=0.1), cube("sign", [0, 0.9, -0.16], [0.7, 0.2, 0.02], SUN, round=0)]
    return {"layers": [layer("Concrete", C, 0.5, 0.05), layer("Metal", M, 0.2, 0.95), layer("Accent", A, 0.4, 0.1)]}


def ell(n, x0, x1, hy, hz, cy, col, **k):
    """elliptical tube along x: height 2*hy, width 2*hz, centre height cy"""
    return sh({"name": n, "brush": "cylinder", "at": [(x0 + x1) / 2, cy, 0], "size": [2 * hy, x1 - x0, 2 * hz], "rotate": [0, 0, 90], "color": col, "round": k.pop("round", 0.0), **k})


def skybridge():
    CY, HY, HZ = 0.78, 0.42, 1.0
    M, G, P = [], [], []
    clip = lambda: cube("clip", [0, 0.75, 0], [4, 1.6, 2.4], "#888888", mode="intersect", round=0)
    # plastic bands first (intersect only clips these)
    P += [ell("bandC", -1.72, 1.72, HY + 0.02, HZ + 0.025, CY, CORAL), cube("bandcut", [0, CY - 0.05, 0], [4, 0.1, 3], "#888888", mode="intersect", round=0)]
    P += [cube("roofkeel", [0, 1.215, 0], [3.0, 0.07, 0.34], SUN, round=0.02)]
    for sx in (-1, 1):
        P.append(ell(f"endcap{sx}", sx * 1.73, sx * 1.79, 0.3, 0.72, CY, SUN) if sx > 0 else ell("endcapL", -1.79, -1.73, 0.3, 0.72, CY, SUN))
    P += [ell("lamp", -0.15, 0.15, 0.04, 0.12, 1.2, TURQ)]
    for sx in (-1, 1):
        P.append(cyl(f"pylcol{sx}", [sx * 1.3, 0], 0.55, 0.42, 0.5, TURQ, round=0.03))
    # metal: tube body, ribs, pylons, window bezels
    M += [ell("tube", -1.75, 1.75, HY, HZ, CY, WHITE)]
    for x in (-1.45, -0.5, 0.5, 1.45):
        M.append(ell(f"rib{x}", x - 0.07, x + 0.07, HY + 0.035, HZ + 0.04, CY, CHROME))
    for sx in (-1, 1):
        for x in (-1.0, 0.0, 1.0):
            M.append(rod(f"cut{sx}{x}", [x, 0.8, sx * 0.85], [x, 0.8, sx * 1.2], 0.2, WHITE, mode="sub"))
        M.append(ell(f"fwd{sx}", sx * 1.69, sx * 1.77, 0.34, 0.74, CY, CHROME))
        M.append(ell(f"fwdin{sx}", sx * 1.6, sx * 1.8, 0.28, 0.68, CY, WHITE, mode="sub"))
    # re-add end bulkhead plates inside the end rings so they are not hollow
    for sx in (-1, 1):
        M.append(ell(f"bulk{sx}", sx * 1.64, sx * 1.74, 0.29, 0.69, CY, WHITE))
        M.append(cyl(f"pyl{sx}", [sx * 1.3, 0], 0.5, 0.0, 0.46, WHITE, round=0.03))
        M.append(lathe(f"pyl2{sx}", [sx * 1.3, 0.22, 0], [[0.42, -0.22], [0.48, 0.0], [0.62, 0.22]], WHITE))
        M.append(cyl(f"foot{sx}", [sx * 1.3, 0], 0.62, 0.0, 0.07, CHROME, round=0.03))
    for sx in (-1, 1):
        for x in (-1.0, 0.0, 1.0):
            M.append(rod(f"bez{sx}{x}", [x, 0.8, sx * 0.96], [x, 0.8, sx * 1.04], 0.29, CHROME))
            M.append(rod(f"bezh{sx}{x}", [x, 0.8, sx * 0.9], [x, 0.8, sx * 1.1], 0.2, CHROME, mode="sub"))
    # glass fills the porthole sockets, recessed
    for sx in (-1, 1):
        for x in (-1.0, 0.0, 1.0):
            G.append(rod(f"gl{sx}{x}", [x, 0.8, sx * 0.9], [x, 0.8, sx * 0.99], 0.2, GLASS))
    return {"layers": [layer("Metal", M, 0.2, 0.9), layer("Glass", G, 0.1, 0.0), layer("Plastic", P, 0.4, 0.05)]}


def lift():
    M, G, A = [], [], []
    # chrome and white metal: pad, skirt, ribs, hoops, roof collar and dome
    M += [cyl("pad", [0, 0], 1.25, 0, 0.08, WHITE, round=0.03), cyl("pad2", [0, 0], 1.12, 0.08, 0.16, CHROME, round=0.03),
          lathe("skirt", [0, 0.32, 0], [[0.9, -0.16], [1.0, -0.06], [1.08, 0.08], [1.0, 0.16]], WHITE),
          cyl("floorring", [0, 0], 1.02, 0.36, 0.46, CHROME, round=0.03),
          cyl("hoop1", [0, 0], 1.0, 0.95, 1.05, CHROME, round=0.03), cyl("hoop2", [0, 0], 1.0, 1.6, 1.7, CHROME, round=0.03),
          cyl("roofring", [0, 0], 1.06, 2.14, 2.3, WHITE, round=0.04), cyl("roofchr", [0, 0], 1.0, 2.3, 2.36, CHROME, round=0.03),
          lathe("dome", [0, 2.5, 0], [[0.92, -0.14], [0.86, -0.06], [0.66, 0.06], [0.36, 0.12], [0.0, 0.14]], WHITE)]
    for i in range(8):
        a = 22.5 + 45 * i
        x, z = 0.93 * math.sin(math.radians(a)), 0.93 * math.cos(math.radians(a))
        M.append(cube(f"rib{i}", [x, 1.3, z], [0.17, 1.76, 0.16], CHROME, rotate=[0, a, 0], round=0.02))
    # glass drum (door gap in front is filled by the accent door)
    G += [cyl("drum", [0, 0], 0.9, 0.4, 2.2, GLASS, round=0)]
    # accent: door, pad ring, floor band, roof band, lamp
    A += [cube("door", [0, 1.25, 0.9], [0.62, 1.6, 0.05], TURQ, round=0.01),
          cube("doorframe", [0, 1.25, 0.88], [0.78, 1.72, 0.03], CHROME, round=0.01),
          cyl("padring", [0, 0], 1.18, 0.08, 0.11, TURQ, round=0.0), cyl("padin", [0, 0], 1.08, 0.07, 0.12, "#888888", mode="sub", round=0),
          cyl("floorband", [0, 0], 1.04, 0.36, 0.4, CORAL, round=0.0),
          cyl("roofband", [0, 0], 1.085, 2.2, 2.25, SUN, round=0.0),
          cyl("lamp", [0, 0], 0.18, 2.58, 2.68, CORAL, round=0.4)]
    A.append(cube("doorknob", [0.2, 1.2, 0.95], [0.05, 0.3, 0.05], SUN, round=0.01))
    return {"layers": [layer("Metal", M, 0.2, 0.9), layer("Glass", G, 0.1, 0.0), layer("Accent", A, 0.4, 0.1)]}


T = {"balcony": ("balcony_saucer_ledge", balcony), "skybridge": ("walkway_skybridge", skybridge), "lift": ("lift_tube_pod", lift)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % int(__import__("os").environ.get("CN", "1"))
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
