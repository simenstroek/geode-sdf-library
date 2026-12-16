"""Medieval: traceried window, ribbed groin vault bay, cloister arcade bay.
    python tools/designs/window_tracery.py window_tracery|vault_rib|arcade_cloister   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from arch_pointed import arch, void, radial, lathe
from med_lib import ST, ST2, ST3, DK, ROOT_M, ashlar, group
from hand_batch4 import cube, rod, layer


def band(n, c, w0, w1, spring, z0, z1, col, **k):
    """Concentric arch ring (arch_pointed.band drops the inner arc by 0.2, which thickens the crown)."""
    return group(n, [arch(n + "o", c, w1, spring, z0, z1, col), void(n + "i", c, w0, spring, z0 - 0.2, z1 + 0.2, col, base=spring - 0.2)], **k)


def disc(n, x, y, r, z0, z1, col, **k):
    return rod(n, [round(x, 4), round(y, 4), z0], [round(x, 4), round(y, 4), z1], round(r, 4), col, **k)


def tangent_circle(c, R, sub_x, sub_c, sub_R, sp):
    """Circle on x=0 inside the main arch (centres at +-c, radius R) resting on two arches centred at +-sub_x."""
    lo, hi = 0.05, R - c
    for _ in range(50):
        r = (lo + hi) / 2
        y_top = math.sqrt((R - r) ** 2 - c * c)                       # touching the main arch
        cx = sub_x + sub_c                                            # centre of the flank facing x=0
        y_bot = math.sqrt(max((sub_R + r) ** 2 - cx * cx, 0))         # resting on the sub-arch
        lo, hi = (r, hi) if y_top > y_bot else (lo, r)
    return r, sp + y_top


def quatrefoil(n, x, y, r, z0, z1, col):
    """Cuts: four foils inside a circle of radius r, leaving cusps."""
    a = r * 0.47
    out = [disc(f"{n}f{i}", x + (r - a) * dx, y + (r - a) * dy, a, z0, z1, col, mode="sub")
           for i, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1)))]
    return out + [disc(n + "m", x, y, r * 0.36, z0, z1, col, mode="sub")]


# ---------------------------------------------------------------- traceried window
def window_tracery():
    W = c = 1.2                      # equilateral main light
    base, sp = 0.8, 2.35
    mul = 0.14
    sw = (2 * W - 3 * mul) / 4       # half-width of each lancet
    sx = sw + mul / 2
    sc = sw * 0.8
    w = [cube("wall", [0, 2.65, 0], [3.8, 5.3, 0.56], ST, round=0.004),
         *ashlar("f", -1.9, 1.9, 0.42, 5.2, 0.28, ST, 0.37, 0.62), *ashlar("b", -1.9, 1.9, 0.42, 5.2, -0.28, ST, 0.37, 0.62),
         void("light", c, W, sp, -1, 1, base=base)]
    for s, k in ((1, "f"), (-1, "b")):   # two-step splay each side of the tracery
        for i, (z, hw) in enumerate(((0.12, W + 0.07), (0.2, W + 0.14))):
            z0, z1 = sorted([s * z, s * 0.6])
            w.append(void(f"splay{k}{i}", c, hw, sp, z0, z1, ST2 if i else ST3, base=base - 0.03 * i))
    w += radial("vj", c, sp, W + 0.14, W + 0.46, 0, 0.8, 7)
    # tracery plate fills the light, then the lights are cut out of it
    plate = [group("fill", [cube("fj", [0, (base + sp) / 2, 0], [2 * W + 0.04, sp - base + 0.02, 0.16], ST3, round=0),
                            arch("fa", c, W + 0.02, sp, -0.08, 0.08, ST3)])]
    for i, x in enumerate((-sx, sx)):
        v = void(f"lan{i}", sc, sw, sp, -0.3, 0.3, ST2, base=base + 0.1)
        move = lambda s: s.update(**({"at": [x, 0, 0]}))
        move(v)
        for side in (-1, 1):   # cusps: stone left standing in the light (trefoil head)
            v["children"].append(disc(f"cu{i}{int(side > 0)}", side * sw, sp + 0.1, 0.13, -0.5, 0.5, ST2, mode="sub"))
        plate.append(v)
    r, oy = tangent_circle(c, c + W, sx, sc, sc + sw + mul * 0.55, sp)
    ro = r - 0.07
    plate.append(disc("oc", 0, oy, ro, -0.3, 0.3, ST2, mode="sub"))
    ring_ = [disc("qd", 0, oy, ro + 0.01, -0.06, 0.06, ST2), *quatrefoil("qf", 0, oy, ro - 0.05, -0.2, 0.2, ST3)]
    plate.append(group("quat", ring_))
    # spandrel daggers between the oculus and the main arch
    for i, x in enumerate((-1, 1)):
        plate.append(disc(f"eye{i}", x * (r + 0.13), oy - r * 0.72, 0.1, -0.3, 0.3, ST2, mode="sub"))
    plate.append(disc("eyem", 0, oy - r - 0.16, 0.075, -0.3, 0.3, ST2, mode="sub"))
    w.append(group("tracery", plate))
    # mouldings on both faces
    for s, k in ((1, "f"), (-1, "b")):
        z = s * 0.3
        w += [band("hood" + k, c, W + 0.46, W + 0.57, sp, z - 0.07, z + 0.07, ST3),
              band("fil" + k, c, W + 0.51, W + 0.6, sp, z - 0.04, z + 0.04, ST2),
              cube("label" + k, [W + 0.51, sp - 0.08, z], [0.18, 0.18, 0.15], ST2, mirror="x", round=0.15),
              cube("boss" + k, [W + 0.51, sp - 0.08, s * 0.38], [0.09, 0.09, 0.05], ST3, mirror="x", rotate=[0, 0, 45], round=0.1),
              rod("colon" + k, [W + 0.07, base + 0.14, s * 0.17], [W + 0.07, sp - 0.14, s * 0.17], 0.055, ST2, mirror="x"),
              lathe("cbase" + k, [W + 0.07, base + 0.14, s * 0.17], [[0.09, -0.08], [0.09, -0.03], [0.062, 0.0], [0.072, 0.03], [0.055, 0.07]], ST3),
              lathe("cap" + k, [W + 0.07, sp - 0.1, s * 0.17], [[0.055, -0.1], [0.07, -0.085], [0.058, -0.06], [0.068, 0.0], [0.1, 0.08]], ST3),
              cube("abac" + k, [W + 0.09, sp + 0.01, s * 0.18], [0.21, 0.08, 0.2], ST2, mirror="x", round=0.06)]
        for o in w[-4:-1]:
            o["mirror"] = "x"
    w += [group("sill", [cube("sillblock", [0, base - 0.13, 0], [2.9, 0.26, 0.72], ST2, round=0.04),
                         cube("sillslopef", [0, base + 0.09, 0.36], [3.2, 0.2, 0.46], ST2, rotate=[24, 0, 0], mode="sub", round=0),
                         cube("sillslopeb", [0, base + 0.09, -0.36], [3.2, 0.2, 0.46], ST2, rotate=[-24, 0, 0], mode="sub", round=0),
                         cube("drip", [0, base - 0.25, 0.34], [3.2, 0.05, 0.08], ST2, mode="sub", mirror="z", round=0)]),
          cube("plinth", [0, 0.17, 0], [3.8, 0.34, 0.72], ST2, round=0.04),
          cube("plinth_top", [0, 0.37, 0], [3.8, 0.08, 0.64], ST3, round=0.35),
          cube("cope", [0, 5.34, 0], [3.8, 0.16, 0.76], ST3, round=0.2)]
    glass = group("g", [cube("gj", [0, (base + sp) / 2, 0], [2 * W + 0.06, sp - base + 0.06, 0.04], "#6f8f9e", round=0),
                        arch("ga", c, W + 0.03, sp, -0.02, 0.02, "#6f8f9e")])
    lead = "#3b3f45"
    pane = [glass]
    for i in range(-10, 22):
        for a in (55, -55):
            pane.append(cube(f"q{i}_{int(a > 0)}", [0, round(base + i * 0.24, 3), 0], [3.4, 0.03, 0.02], lead, rotate=[0, 0, a], mode="sub", repeat={"linear": [1, 1, 2], "steps": [0, 0, 0.04]}, round=0))
    return {"layers": [layer("Stone", w, 0.9), layer("Glass", pane, 0.2)]}


# ---------------------------------------------------------------- ribbed groin vault bay
def tunnels(n, R, spring, col, **k):
    """Union of two crossing pointed tunnels (arc radius R, centres +-1), springing at `spring`."""
    a = arch(n + "a", 1.0, R - 1.0, spring, -3, 3, col)
    b = arch(n + "b", 1.0, R - 1.0, spring, -3, 3, col)
    return group(n, [a, group(n + "bt", [b], rotate=[0, 90, 0])], **k)


def vault_rib():
    sp, R = 2.4, 3.0                  # half-span 2, crown sp + sqrt(8), same as the diagonal half-span
    top = sp + math.sqrt(R * R - 1)
    w = []
    # webs: thin shell over the tunnels, cut to the square bay
    web = [tunnels("wo", R + 0.16, sp, ST),
           cube("wclip", [0, sp + 2, 0], [4, 4, 4], ST, mode="intersect", round=0),
           tunnels("wi", R, sp - 0.01, ST2, mode="sub")]
    for k in range(1, 8):             # course joints along each web, seen from above and below
        y = round(sp + 0.36 * k, 3)
        web.append(cube(f"wj{k}", [0, y, 0], [4.2, 0.022, 4.2], DK, mode="sub", round=0))
    w.append(group("web", web))

    def rib(n, slab, depth, col):
        return group(n, [tunnels(n + "o", R + 0.01, sp, col), slab, tunnels(n + "i", R - depth, sp - 0.02, col, mode="sub")])

    for i, a in enumerate((45, -45)):   # diagonal ribs: two orders
        w.append(rib(f"diag{i}", cube(f"ds{i}", [0, sp + 2, 0], [0.26, 4, 5.66], ST3, rotate=[0, a, 0], mode="intersect", round=0), 0.16, ST3))
        w.append(rib(f"diagr{i}", cube(f"dr{i}", [0, sp + 2, 0], [0.11, 4, 5.66], ST2, rotate=[0, a, 0], mode="intersect", round=0), 0.25, ST2))
    for i, (x, z, sx, sz) in enumerate(((0, 1.89, 4, 0.22), (0, -1.89, 4, 0.22), (1.89, 0, 0.22, 4), (-1.89, 0, 0.22, 4))):
        # wall arch: the pointed face of the bay, built directly in its plane
        kids = band(f"wall{i}", 1.0, 1.72, 2.16, sp, -0.11, 0.11, ST3)
        clip = group(f"wc{i}", [kids, cube(f"wcl{i}", [0, sp + 2, 0], [4, 4, 1], ST3, mode="intersect", round=0)],
                     at=[x, 0, z], rotate=[0, 90 if sx < 1 else 0, 0])
        w.append(clip)
        w.append(group(f"wm{i}", [band(f"wmb{i}", 1.0, 1.82, 1.9, sp, -0.14, 0.14, ST2)], at=[x, 0, z], rotate=[0, 90 if sx < 1 else 0, 0]))
    # boss at the crossing
    w += [lathe("boss", [0, top - 0.24, 0], [[0.0, -0.17], [0.1, -0.14], [0.13, -0.08], [0.3, -0.03], [0.3, 0.06], [0.22, 0.2]], ST2),
          group("bossring", [rod("bro", [0, top - 0.3, 0], [0, top - 0.22, 0], 0.24, ST3),
                             rod("bri", [0, top - 1, 0], [0, top + 1, 0], 0.17, ST3, mode="sub")]),
          cube("bosssq", [0, top - 0.4, 0], [0.13, 0.06, 0.13], ST3, rotate=[0, 45, 0], round=0.1)]
    # corner piers: base, shaft cluster, capital, abacus, springer
    p, d = 1.82, 0.7071
    pier = [cube("plinth", [p, 0.15, p], [0.52, 0.3, 0.52], ST2, round=0.04),
            cube("plinth2", [p, 0.35, p], [0.44, 0.1, 0.44], ST3, round=0.3),
            lathe("base", [p, 0.5, p], [[0.21, -0.1], [0.215, -0.05], [0.15, -0.01], [0.18, 0.04], [0.14, 0.1]], ST3),
            rod("shaft", [p, 0.55, p], [p, sp - 0.3, p], 0.14, ST),
            lathe("neck", [p, sp - 0.46, p], [[0.135, -0.05], [0.19, 0.0], [0.135, 0.05]], ST3),
            lathe("bell", [p, sp - 0.24, p], [[0.14, -0.14], [0.155, -0.08], [0.18, 0.02], [0.25, 0.1]], ST2),
            cube("abacus", [p, sp - 0.09, p], [0.54, 0.1, 0.54], ST3, round=0.05),
            cube("abacus2", [p, sp - 0.01, p], [0.46, 0.08, 0.46], ST2, round=0.05),
            cube("springer", [1.87, sp + 0.2, 1.87], [0.38, 0.42, 0.38], ST, round=0.03)]
    for k, (x, z) in enumerate(((p - 0.15, p), (p, p - 0.15))):
        pier += [rod(f"col{k}", [x, 0.55, z], [x, sp - 0.3, z], 0.07, ST3),
                 lathe(f"cb{k}", [x, 0.5, z], [[0.1, -0.1], [0.095, -0.03], [0.075, 0.1]], ST2),
                 lathe(f"cc{k}", [x, sp - 0.24, z], [[0.07, -0.1], [0.085, 0.0], [0.12, 0.1]], ST2)]
    for o in pier:
        o["mirror"] = "xz"
    w += pier
    return {"layers": [layer("Stone", w, 0.9)]}


# ---------------------------------------------------------------- cloister arcade bay
def arcade_cloister():
    wall_h, sp = 0.7, 1.75
    R_o, half = 1.32, 0.66            # relieving arch half-width, sub-arch centres at +-half
    RC = 0.1
    sw, sc = 0.56, 0.28               # sub-arches: half-width and arc offset (slightly pointed)
    w = [cube("upper", [0, (sp + 3.4) / 2, 0], [3.0, 3.4 - sp, 0.46], ST, round=0.004),
         *ashlar("f", -1.5, 1.5, sp, 3.33, 0.23, ST, 0.35, 0.55), *ashlar("b", -1.5, 1.5, sp, 3.33, -0.23, ST, 0.35, 0.55)]
    # relieving arch: recessed tympanum on both faces
    for s, k in ((1, "f"), (-1, "b")):
        z0, z1 = sorted([s * 0.12, s * 0.5])
        w.append(void("tym" + k, RC, R_o, sp, z0, z1, ST2, base=sp - 0.3))
    plain = [cube("t", [0, (sp + 3.2) / 2, 0], [2.7, 3.2 - sp, 0.24], ST2, round=0), arch("ta", RC, R_o, sp, -0.12, 0.12, ST2)]
    plain[1]["mode"] = "intersect"
    w.append(group("tymfill", plain))
    for i, x in enumerate((-half, half)):
        v = void(f"sub{i}", sc, sw, sp, -1, 1, ST3, base=sp - 0.4)
        v["at"] = [x, 0, 0]
        w.append(v)
    r, oy = tangent_circle(RC, R_o + RC, half, sc, sc + sw + 0.14, sp)
    r, oy = r - 0.04, oy
    w += [disc("oc", 0, oy, r, -0.5, 0.5, ST3, mode="sub"),
          group("quat", [disc("qd", 0, oy, r + 0.01, -0.07, 0.07, ST3), *quatrefoil("qf", 0, oy, r - 0.045, -0.2, 0.2, ST2)])]
    for s, k in ((1, "f"), (-1, "b")):
        z = s * 0.23
        w.append(band("rel" + k, RC, R_o, R_o + 0.13, sp, z - 0.07, z + 0.07, ST3))
        w.append(group("relf" + k, [band("relfb" + k, RC, R_o + 0.04, R_o + 0.085, sp, s * 0.33 - 0.05, s * 0.33 + 0.05, ST)], mode="sub"))
        w.append(group("ocr" + k, [disc("oro" + k, 0, oy, r + 0.08, min(s * 0.1, s * 0.17), max(s * 0.1, s * 0.17), ST3),
                                   disc("ori" + k, 0, oy, r, -1, 1, ST3, mode="sub")]))
        for i, x in enumerate((-half, half)):
            b = band(f"sm{k}{i}", sc, sw, sw + 0.09, sp, s * 0.14 - 0.05, s * 0.14 + 0.05, ST3)
            b["at"] = [x, 0, 0]
            w.append(b)
    w.append(cube("cope", [0, 3.46, 0], [3.0, 0.14, 0.62], ST3, round=0.2))
    w.append(cube("copetop", [0, 3.54, 0], [3.0, 0.06, 0.5], ST2, round=0.2))
    # low wall with coping and recessed panels
    w += [cube("plinth", [0, 0.09, 0], [3.0, 0.18, 0.66], ST2, round=0.04),
          group("dado", [cube("dw", [0, 0.39, 0], [3.0, 0.46, 0.52], ST, round=0.004),
                         *[cube(f"pan{i}", [x, 0.39, 0.26], [0.56, 0.28, 0.1], DK, mode="sub", mirror="z", round=0.03)
                           for i, x in enumerate((-1.08, -0.36, 0.36, 1.08))]]),
          cube("seat", [0, wall_h - 0.02, 0], [3.0, 0.14, 0.64], ST3, round=0.3)]

    def column(n, x, z, col):
        return [cube(f"sock{n}", [x, wall_h + 0.09, z], [0.22, 0.08, 0.22], ST2, round=0.08),
                lathe(f"base{n}", [x, wall_h + 0.18, z], [[0.11, -0.06], [0.112, -0.025], [0.078, 0.0], [0.092, 0.03], [0.07, 0.07]], ST3),
                rod(f"shaft{n}", [x, wall_h + 0.22, z], [x, sp - 0.3, z], 0.07, col),
                lathe(f"neck{n}", [x, sp - 0.34, z], [[0.068, -0.03], [0.095, 0.0], [0.068, 0.03]], ST2),
                lathe(f"bell{n}", [x, sp - 0.23, z], [[0.07, -0.11], [0.078, -0.04], [0.1, 0.03], [0.135, 0.09]], ST3)]

    for j, z in enumerate((-0.14, 0.14)):
        w += column(f"c{j}", 0, z, ST3)
        e = column(f"e{j}", 1.34, z, ST2)
        for o in e:
            o["mirror"] = "x"
        w += e
    w += [cube("abacus", [0, sp - 0.1, 0], [0.34, 0.09, 0.56], ST2, round=0.05),
          cube("impost", [0, sp - 0.02, 0], [0.42, 0.08, 0.6], ST3, round=0.1),
          cube("eabacus", [1.33, sp - 0.1, 0], [0.34, 0.09, 0.56], ST2, mirror="x", round=0.05),
          cube("eimpost", [1.32, sp - 0.02, 0], [0.36, 0.08, 0.6], ST3, mirror="x", round=0.1),
          # half piers closing the bay so bays tile
          cube("pier", [1.44, (wall_h + sp) / 2, 0], [0.12, sp - wall_h, 0.46], ST, mirror="x", round=0.01)]
    return {"layers": [layer("Stone", w, 0.9)]}


if __name__ == "__main__":
    t = sys.argv[1]
    out = ROOT_M / "architecture/arches" / t / "candidates" / "c01.json"
    json.dump(globals()[t](), open(out, "w"), indent=1)
    print(out)
